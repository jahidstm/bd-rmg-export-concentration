# Power BI report: M2_Export

Open `powerbi/M2_Export.pbip` and press Refresh. The model reads the CSV files written by
`scripts/06_export_powerbi.py` into `powerbi/data/` (not in the repository, because they hold BGMEA values).
The data source paths are absolute: on another computer, change them in Transform data -> Advanced editor.

Do not use "Publish to web": it would share the underlying BGMEA tables. Share screenshots instead.

## Model

`dim_year` (one row per fiscal year, `fy` sorted by `fy_start`) filters four fact tables through `fy`:
`fact_rmg` (RMG and total export), `fact_woven_knit`, `fact_products` (five products + Other RMG),
`fact_markets` (46 markets in five groups). All relationships are many-to-one, single direction.

Share, HHI and "latest year" measures use the latest fiscal year in the current filter, so a card shows
the last year of the slider range and a chart by year shows each year. CAGR uses the first and last year
with data in the range. Growth is in nominal USD.

## Pages

| Page | Question | Visuals |
|---|---|---|
| Export Trend | How much do exports depend on RMG, and is it still growing? | 3 cards, RMG share line, growth columns |
| Woven vs Knit | Which fabric type leads? (FY1992-93 on) | 3 cards, knit and woven share lines |
| Product Mix | How concentrated are products? (FY2015-16 on) | 2 cards, stacked product shares, product HHI |
| Market Concentration | How concentrated are markets? (FY2023-24 on) | 4 cards, group shares, market table, non-traditional growth |

## Check values (from `scripts/06_export_powerbi.py`, FY2025-26, no slicer selected)

| Measure | Value |
|---|---|
| RMG % of Exports | 80.6% |
| RMG Growth | -1.6% |
| RMG CAGR (all years) | 18.45% |
| Knit Share / Knit CAGR / Woven CAGR | 53.3% / 15.00% / 8.46% |
| Trousers + T-shirts Share / Product HHI | 54.2% / 2,194 |
| EU + USA / Non-traditional | 69.3% / 15.9% |
| Market HHI / EU as one | 889 / 3,220 |
