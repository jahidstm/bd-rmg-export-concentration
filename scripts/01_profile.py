# Profile the saved BGMEA page: what tables exist, their ranges, and whether the parts add up.
from io import StringIO
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
page = sorted((ROOT / "data" / "raw").glob("export_performance_*.html"))[-1]
tables = pd.read_html(StringIO(page.read_text(encoding="utf-8", errors="replace")))
print("file:", page.name, "| tables:", len(tables))


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", "").str.replace("%", "").str.strip(), errors="coerce")


def section(title):
    print(f"\n========== {title}")


# ---- table 0: RMG vs total exports by fiscal year
t0 = tables[0].iloc[1:].copy()
t0.columns = ["fy", "rmg", "total", "share"]
section("table 0: RMG vs total")
print("header:", list(tables[0].iloc[0]))
print("rows:", len(t0), "| first", t0.fy.iloc[0], "| last", t0.fy.iloc[-1])
for c in ["rmg", "total", "share"]:
    bad = t0[num(t0[c]).isna()]
    print(f"non-numeric {c}:", bad[["fy", c]].values.tolist())
gap = (100 * num(t0.rmg) / num(t0.total) - num(t0.share)).abs()
print("share vs rmg/total: max abs diff", round(gap.max(), 3), "| rows over 0.05:",
      t0.loc[gap > 0.05, "fy"].tolist())

# ---- table 1: woven, knit, total by fiscal year
t1 = tables[1].iloc[1:].copy()
t1.columns = ["fy", "woven", "knit", "total"]
section("table 1: woven vs knit (fiscal year)")
print("rows:", len(t1), "| first", t1.fy.iloc[0], "| last", t1.fy.iloc[-1])
diff = (num(t1.woven) + num(t1.knit) - num(t1.total)).abs()
print("woven + knit vs total: max abs diff", round(diff.max(), 3), "| rows over 0.05:",
      t1.loc[diff > 0.05, "fy"].tolist())
# compare with table 0 RMG for the same fiscal years
fy1 = t1.fy.str.replace(r"^(\d{4})-\d{2}(\d{2})$", r"\1-\2", regex=True)
both = pd.DataFrame({"fy": fy1, "t1": num(t1.total)}).merge(
    pd.DataFrame({"fy": t0.fy, "t0": num(t0.rmg)}), on="fy", how="outer", indicator=True)
print("fiscal years only in one table:", both.loc[both._merge != "both", ["fy", "_merge"]].values.tolist())
d = both.dropna()
d = d.assign(diff=(d.t1 - d.t0).abs())
print("table1 total vs table0 RMG: max abs diff", round(d["diff"].max(), 3),
      "| rows over 0.05:", d.loc[d["diff"] > 0.05, ["fy", "t1", "t0"]].values.tolist())

# ---- table 2: calendar years
t2 = tables[2].iloc[1:].copy()
t2.columns = ["year", "woven", "knit", "total"]
section("table 2: woven vs knit (calendar year)")
print("rows:", len(t2), "| first", t2.year.iloc[0], "| last", t2.year.iloc[-1])
print("year labels that are not plain years:", t2.loc[~t2.year.astype(str).str.fullmatch(r"\d{4}"), "year"].tolist())
diff = (num(t2.woven) + num(t2.knit) - num(t2.total)).abs()
print("woven + knit vs total: max abs diff", round(diff.max(), 3))

# ---- table 3: main products
section("table 3: main products")
print("header:", list(tables[3].iloc[0]))
t3 = tables[3].iloc[1:].copy()
t3.columns = ["fy"] + list(tables[3].iloc[0, 1:])
print("rows:", len(t3), "| first", t3.fy.iloc[0], "| last", t3.fy.iloc[-1])
products = num(t3.iloc[:, 1:].stack()).unstack()
print("non-numeric cells:", int(products.isna().sum().sum()))
m = pd.DataFrame({"fy": t3.fy.values, "five_products": products.sum(axis=1).values}).merge(
    pd.DataFrame({"fy": t0.fy, "rmg": num(t0.rmg)}), on="fy", how="left")
m["share_of_rmg_%"] = (100 * m.five_products / m.rmg).round(1)
print(m.to_string(index=False))

# ---- table 4: destinations, three full fiscal years
section("table 4: markets (full fiscal years)")
t4 = tables[4]
print("header rows:", t4.iloc[0].tolist(), t4.iloc[1].tolist(), sep="\n")
print("first column, every row:")
print(t4[0].tolist())
body = t4.iloc[2:].copy()
nums = body.iloc[:, 1:10].apply(num)
print("non-numeric cells in value columns:", int(nums.isna().sum().sum()))
woven_knit = (nums.iloc[:, 0:3].values + nums.iloc[:, 3:6].values - nums.iloc[:, 6:9].values)
print("woven + knit vs total per row: max abs diff", round(pd.DataFrame(woven_knit).abs().max().max(), 3))

# ---- tables 5 to 7: current fiscal year to date and monthly
for i in (5, 6, 7):
    section(f"table {i}")
    print("shape", tables[i].shape)
    print(tables[i].iloc[:3].to_string(max_colwidth=20))
    print("first column:", tables[i][0].tolist())

# ---- table 4: do the countries add up to the sub-totals and the grand total?
section("table 4: market sums")
body = tables[4].iloc[2:].reset_index(drop=True)
names = body[0].astype(str).str.strip()
total = body.iloc[:, 7:10].apply(num)  # Total 2023-24, 2024-25, 2025-26
total.columns = ["2023-24", "2024-25", "2025-26"]
total.index = names
pos = {n: i for i, n in enumerate(names)}
eu = total.iloc[:pos["Sub-Total (EU)"]]  # the "EU Countries" label is in the header row
nt = total.iloc[pos["Non-Traditional Markets:"] + 1:pos["Sub-Total (Non-Trad.)"]]
print("EU countries:", len(eu), "| non-traditional rows:", len(nt), "(includes 'Other Countries')")
print("sum of EU countries minus Sub-Total (EU):", (eu.sum() - total.loc["Sub-Total (EU)"]).round(2).tolist())
print("sum of non-trad rows minus Sub-Total (Non-Trad.):", (nt.sum() - total.loc["Sub-Total (Non-Trad.)"]).round(2).tolist())
blocks = total.loc[["Sub-Total (EU)", "USA", "U.K.", "Canada", "Sub-Total (Non-Trad.)"]].sum()
print("EU + USA + UK + Canada + non-trad minus GRAND TOTAL:", (blocks - total.loc["GRAND TOTAL"]).round(2).tolist())
print("GRAND TOTAL vs table 0 RMG:", total.loc["GRAND TOTAL"].tolist(), "vs",
      num(t0.set_index(t0.fy.str.replace(r"\s.*", "", regex=True)).rmg).loc[["2023-24", "2024-25", "2025-26"]].tolist())
print("markers in year labels:", sorted({s for s in t0.fy if not s.replace("-", "").isdigit()}))
print("table 7 (last full fiscal year by month) has empty months:", int(tables[7].iloc[4:16, 1:].apply(num).isna().all(axis=1).sum()))
print("table 6 (current fiscal year by month) empty months:", int(tables[6].iloc[4:16, 1:].apply(num).isna().all(axis=1).sum()))
