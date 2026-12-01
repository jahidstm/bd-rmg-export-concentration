# Raw findings (not final wording)

Every number below is printed by `notebooks/analysis.ipynb` or saved by `scripts/04_run_queries.py`.
Data: BGMEA Export Performance, fetched 2026-12-01. Values are nominal USD; only shares and rates are shown.

Strength labels: **strong** (long series or large, clear gap), **moderate**, **weak**, **uncertain**
(too few years or depends on how items are grouped). These are descriptions of national totals, not causes.

## 1. Bangladesh depends on RMG

- RMG was 80.62% of all exports in FY2025-26. It has been at or above 80% in 13 of 43 years: every
  year since FY2013-14. Peak 84.21% in FY2018-19; 3.89% in FY1983-84.
- **Strong.** Long series, and the figure matches RMG / total in every row.

## 2. Growth has slowed and swings a lot

- CAGR, RMG total: 18.45% over 42 years, but 4.23% over the last five (FY2020-21 to FY2025-26).
- The five-year figure starts from FY2020-21, which followed the Covid fall (-18.12% in FY2019-20).
- Year-on-year growth in the last eight years ranged from -18.12% to +35.47%, with three of the last four
  years negative (FY2022-23 -10.49%, FY2023-24 -5.22%, FY2025-26 -1.64%).
- **Strong** that recent growth is far below the long-run rate; **uncertain** as a forecast.

## 3. Knit has overtaken woven

- Knit share of RMG: 14.2% (FY1992-93) to 53.3% (FY2025-26). Knit has been above woven every year since
  FY2020-21. It first passed woven in FY2007-08, then woven led again from FY2011-12 to FY2019-20.
- Full-period CAGR: knit 15.00%, woven 8.46%. Last five years: woven 4.51%, knit 3.99%.
- **Strong** for the long-run shift; **weak** for the last five years (the gap is small).

## 4. Two products carry more than half of RMG

- Trousers 33.16% and T-shirts/knitted shirts 21.04% of RMG export in FY2025-26: 54.20% together,
  down from 60.72% in FY2015-16.
- "Other RMG" (everything outside the five listed products) rose from 12.82% to 19.78%.
- Product HHI fell from 2342 to 2194 (lowest 2164 in FY2023-24).
- **Moderate.** The direction is clear over 11 years, but the HHI depends on BGMEA's five product groups;
  "Other RMG" mixes many products into one item.

## 5. Two market groups take about 69% of RMG

- FY2025-26: EU 49.25%, USA 20.01%, together 69.26%. Adding UK (11.34%) and Canada (3.47%): 84.07%.
- Top 5 single markets: 57.59% (USA, UK, Germany, Spain, Netherlands).
- Market HHI: 889 with each country counted separately, 3220 with the EU as one market.
  The second view fits trade risk better, because EU trade rules apply to all members together.
- "Other Countries" (2.40%) is many countries in one row. Splitting it would lower the HHI by at most
  5.8 points, so it does not change the result.
- **Strong** for the current level; **uncertain** for any trend (three years only).

## 6. Non-traditional markets are not gaining share

- Non-traditional share: 16.86%, 16.36%, 15.93% (FY2023-24 to FY2025-26).
- Growth over those two years (nominal USD): USA 16.79%, Canada 15.66%, EU 5.49%, UK 4.62%,
  non-traditional 1.12%.
- Inside the group, 12 of 16 markets grew: for example Brazil 42.36%, Saudi Arabia 25.21%, China 21.18%,
  Turkey 11.93%. Falls: Russia -37.09%, Korea -16.46%, New Zealand -12.91%, Australia -7.69%.
- The largest non-traditional market, Japan, is 2.93% of RMG export.
- **Moderate** for "not gaining share" (three falling values in a row, but only three years);
  **weak** for single-country growth (small bases, two-year change).

## 7. Exposure check

- EU = 49.25% of RMG export, and RMG = 80.62% of all exports, so EU-bound RMG is 39.71% of all exports.
- A 10% fall in EU RMG demand equals 4.92% of RMG export, or 3.97% of all exports, if nothing else changes.
- USA: 20.01% of RMG, 16.13% of all exports; a 10% fall equals 2.00% of RMG export.
- This is arithmetic on shares, not a forecast.

## Not answered by this data

- Why shares change (prices, trade preferences, buyer decisions): no price or volume data.
- Product mix by market: the page has no product-by-market table.
- Anything about a single company: these are national totals.
- Long-run market trends: market data starts in FY2023-24.
