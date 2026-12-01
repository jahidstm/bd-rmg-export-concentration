# Run the SQL files, save derived results (shares and rates only), and cross-check against pandas.
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"
engine = create_engine("postgresql+psycopg2://postgres@localhost:5432/rmg_export_db")

results = {}
for sql in sorted((ROOT / "sql").glob("0[1-9]_*.sql")):
    df = pd.read_sql(sql.read_text(), engine)
    # these files are committed, so no source USD column may reach them
    assert not {"value", "total", "rmg", "woven", "knit", "total_export"} & set(df.columns)
    df.to_csv(OUT / f"sql_{sql.stem}.csv", index=False)
    results[sql.stem] = df
    print(f"{sql.name}: {len(df)} rows")

print("\n-- HHI\n" + results["02_hhi"].to_string(index=False))
print("\n-- CAGR\n" + results["03_cagr"].to_string(index=False))
mix = results["04_mix_shift"]
print("\n-- market blocks\n" + mix[mix.kind == "block"].to_string(index=False))
print("\n-- products, latest year\n" + mix[(mix.kind == "product") & (mix.fy == mix.fy.max())].to_string(index=False))

# cross-checks
markets = pd.read_csv(OUT / "clean_markets.csv")
last = markets[markets.fy == markets.fy.max()]
hhi = ((100 * last.total / last.total.sum()) ** 2).sum()
sql_hhi = results["02_hhi"].set_index(["measure", "fy"]).hhi.loc[("market (each country)", markets.fy.max())]
assert abs(hhi - float(sql_hhi)) <= 0.5
rmg = pd.read_csv(OUT / "clean_rmg_vs_total.csv").sort_values("fy_start")
years = rmg.fy_start.iloc[-1] - rmg.fy_start.iloc[0]
cagr = 100 * ((rmg.rmg.iloc[-1] / rmg.rmg.iloc[0]) ** (1 / years) - 1)
row = results["03_cagr"].query("series == 'RMG total' and period == 'full period'")
assert abs(cagr - float(row.cagr_pct.iloc[0])) <= 0.005
print(f"\ncross-check ok: market HHI {hhi:.1f}, RMG CAGR {cagr:.2f}% over {years} years")
