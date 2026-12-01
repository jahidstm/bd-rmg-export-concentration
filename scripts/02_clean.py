# Raw BGMEA page -> tidy tables in data/processed/ (gitignored: they hold the source USD values).
# All values are million USD. Rules are explained in decision_log.md.
from io import StringIO
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
page = sorted((ROOT / "data" / "raw").glob("export_performance_*.html"))[-1]
tables = pd.read_html(StringIO(page.read_text(encoding="utf-8", errors="replace")))


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", "").str.replace("%", "").str.strip(), errors="raise")


def fiscal_year(s):
    # "2022-23 ®" and "1992-1993" both become "2022-23" / "1992-93"
    s = s.astype(str).str.extract(r"(\d{4})-(\d{2,4})")
    return s[0] + "-" + s[1].str[-2:]


def with_flags(df, labels):
    df.insert(1, "fy_start", df.fy.str[:4].astype(int))
    df["marked_r"] = labels.astype(str).str.contains("®|�", regex=True).values  # meaning not stated on the page
    return df


# ---- RMG vs total exports, FY1983-84 onward
t0 = tables[0].iloc[1:]
rmg = with_flags(pd.DataFrame({"fy": fiscal_year(t0[0]), "rmg": num(t0[1]), "total_export": num(t0[2])}), t0[0])
assert (100 * rmg.rmg / rmg.total_export - num(t0[3]).values).abs().max() < 0.01

# ---- woven and knit, FY1992-93 onward (fiscal year table; the calendar year table is not used)
t1 = tables[1].iloc[1:]
wk = with_flags(pd.DataFrame({"fy": fiscal_year(t1[0]), "woven": num(t1[1]), "knit": num(t1[2]),
                              "rmg": num(t1[3])}), t1[0])
assert (wk.woven + wk.knit - wk.rmg).abs().max() < 0.05
check = wk.merge(rmg, on="fy", suffixes=("", "_t0"))
assert len(check) == len(wk) and (check.rmg - check.rmg_t0).abs().max() < 0.05

# ---- five main products, FY2015-16 onward, plus the rest of RMG as "Other RMG"
t3 = tables[3]
names = list(t3.iloc[0, 1:])
prod = t3.iloc[1:].copy()
prod.columns = ["label"] + names
prod["fy"] = fiscal_year(prod.label)
prod = prod.melt(id_vars=["label", "fy"], value_vars=names, var_name="product", value_name="value")
prod["value"] = num(prod.value)
other = prod.groupby(["fy", "label"], as_index=False).value.sum().merge(rmg[["fy", "rmg"]], on="fy")
assert len(other) == prod.fy.nunique() and (other.rmg > other.value).all()
other = other.assign(product="Other RMG", value=other.rmg - other.value)[["label", "fy", "product", "value"]]
prod = pd.concat([prod, other], ignore_index=True)
prod = with_flags(prod[["fy", "product", "value"]].copy(), prod.label)
prod = prod.sort_values(["fy", "product"]).reset_index(drop=True)

# ---- markets: three full fiscal years (2023-24 to 2025-26); percentage and subtotal rows are dropped
t4 = tables[4]
years = list(t4.iloc[1, 1:4])
body = t4.iloc[2:].reset_index(drop=True)
label = body[0].astype(str).str.strip()
pos = {n: i for i, n in enumerate(label)}
blocks = [("EU", range(0, pos["Sub-Total (EU)"])), ("USA", [pos["USA"]]), ("UK", [pos["U.K."]]),
          ("Canada", [pos["Canada"]]),
          ("Non-traditional", range(pos["Non-Traditional Markets:"] + 1, pos["Sub-Total (Non-Trad.)"]))]
rows = []
for block, idx in blocks:
    for i in idx:
        for k, fy in enumerate(years):
            rows.append({"fy": fy, "market": label[i], "block": block,
                         "woven": body.iloc[i, 1 + k], "knit": body.iloc[i, 4 + k], "total": body.iloc[i, 7 + k]})
mk = pd.DataFrame(rows)
for c in ["woven", "knit", "total"]:
    mk[c] = num(mk[c])
mk["market"] = mk.market.replace({"U.K.": "UK"})
mk["is_aggregate"] = mk.market.eq("Other Countries")  # many countries in one row
mk.insert(1, "fy_start", mk.fy.str[:4].astype(int))
grand = num(body.iloc[pos["GRAND TOTAL"], 7:10]).values
assert (mk.groupby("fy").total.sum().loc[years].values - grand).__abs__().max() < 0.1
assert (mk.woven + mk.knit - mk.total).abs().max() < 0.05
assert mk.market.nunique() == 27 + 3 + 16  # EU countries, USA/UK/Canada, non-traditional rows

for name, df in [("rmg_vs_total", rmg), ("woven_knit", wk), ("products", prod), ("markets", mk)]:
    df.to_csv(OUT / f"clean_{name}.csv", index=False)
    print(f"clean_{name}.csv: {len(df)} rows | {df.fy.min()} to {df.fy.max()}")
print("source page:", page.name)
