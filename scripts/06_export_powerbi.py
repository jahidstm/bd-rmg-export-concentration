# Write the Power BI model tables to powerbi/data/ (gitignored: they hold BGMEA values)
# and print the values the report should show.
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data" / "processed", ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)

rmg = pd.read_csv(DATA / "clean_rmg_vs_total.csv")
wk = pd.read_csv(DATA / "clean_woven_knit.csv")
prod = pd.read_csv(DATA / "clean_products.csv")
mk = pd.read_csv(DATA / "clean_markets.csv")

dim_year = rmg[["fy", "fy_start"]].sort_values("fy_start")
tables = {
    "dim_year": dim_year,
    "fact_rmg": rmg[["fy", "fy_start", "rmg", "total_export"]],
    "fact_woven_knit": wk[["fy", "fy_start", "woven", "knit"]],
    "fact_products": prod[["fy", "fy_start", "product", "value"]],
    "fact_markets": mk[["fy", "fy_start", "market", "block", "total", "is_aggregate"]],
}
for name, df in tables.items():
    assert name == "dim_year" or df.fy.isin(dim_year.fy).all()
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name}.csv: {len(df)} rows")

# values the report must show (latest year unless stated)
last = rmg.fy_start.max()
cagr = lambda s, y: 100 * ((s.iloc[-1] / s.iloc[0]) ** (1 / (y.iloc[-1] - y.iloc[0])) - 1)
r, w = rmg.sort_values("fy_start"), wk.sort_values("fy_start")
p = prod[prod.fy_start == last].set_index("product").value
m = mk[mk.fy_start == last]
share = 100 * m.groupby("block").total.sum() / m.total.sum()
print("\nexpected values")
print(f"RMG % of exports {100 * r.rmg.iloc[-1] / r.total_export.iloc[-1]:.1f} | RMG growth "
      f"{100 * (r.rmg.iloc[-1] / r.rmg.iloc[-2] - 1):.1f} | RMG CAGR all years {cagr(r.rmg, r.fy_start):.2f}")
print(f"knit share {100 * w.knit.iloc[-1] / (w.woven.iloc[-1] + w.knit.iloc[-1]):.1f} | knit CAGR "
      f"{cagr(w.knit, w.fy_start):.2f} | woven CAGR {cagr(w.woven, w.fy_start):.2f}")
print(f"trousers + T-shirts {100 * (p['Trousers'] + p['T-Shirts & Knitted shirts']) / p.sum():.1f} | "
      f"product HHI {((100 * p / p.sum()) ** 2).sum():.0f}")
print(f"EU + USA {share.EU + share.USA:.1f} | non-traditional {share['Non-traditional']:.1f} | "
      f"market HHI {((100 * m.total / m.total.sum()) ** 2).sum():.0f} | EU as one {(share ** 2).sum():.0f}")
