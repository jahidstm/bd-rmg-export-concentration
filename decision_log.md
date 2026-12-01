# Cleaning decision log

Source: BGMEA Export Performance, https://www.bgmea.com.bd/page/Export_Performance, fetched 2026-12-01
by `scripts/00_fetch.py`. The page says "Data Source Export Promotion Bureau Compiled by BGMEA" and gives
values in million USD. It is marked "Copyright (c) BGMEA", so the saved page and the cleaned tables stay
out of the repository. Counts below come from `scripts/01_profile.py` and `scripts/02_clean.py`.

## What the page contains

| Table | Content | Period | Used |
|---|---|---|---|
| 0 | RMG export, total export, RMG share | FY1983-84 to FY2025-26 (43 years) | Yes |
| 1 | Woven, knit, total RMG (fiscal year) | FY1992-93 to FY2025-26 (34 years) | Yes |
| 2 | Woven, knit, total RMG (calendar year) | 1994 to 2025 | No |
| 3 | Five main products | FY2015-16 to FY2025-26 (11 years) | Yes |
| 4 | Woven, knit, total by market | FY2023-24 to FY2025-26 (3 years) | Yes |
| 5 | Market table for July to October only | FY2025-26 and FY2026-27 | No |
| 6 | Monthly RMG export, current year | FY2026-27, 4 of 12 months filled | No |
| 7 | Monthly RMG export, last year | FY2025-26, all 12 months filled | Check only |

## Checks (all pass)

- RMG share in table 0 matches RMG / total within 0.005 points in all 43 rows.
- Woven + knit equals total RMG in table 1 (maximum difference 0.0), and table 1 matches table 0 within 0.01.
- Markets: the 27 EU countries add up to the EU sub-total, the 16 non-traditional rows to their sub-total, and
  EU + USA + UK + Canada + non-traditional to the grand total, each within 0.07 million USD.
- The market grand total matches RMG export in table 0 for all three years (for example 38701.2 vs 38701.15).

## Issues found

- FY2022-23 and FY2023-24 carry a "®" mark in tables 0, 1 and 3. The page does not explain it
  (possibly revised figures).
- Fiscal years are written two ways: `2024-25` (tables 0, 3) and `2024-2025` (table 1).
- Table 3 lists only five products. In FY2025-26 they make up 80.2% of RMG export (87.2% in FY2015-16).
- Table 4 mixes value rows with percentage and growth rows, and has one label-only row ("Non-Traditional Markets:").
- "Other Countries" is one row that groups many countries.
- The UK is listed apart from the EU.
- The current year, FY2026-27, has only 4 months of data.

## Decisions

| # | What | Why | Rows affected | Alternative considered |
|---|------|-----|---------------|------------------------|
| 1 | Write every fiscal year as `YYYY-YY` and add `fy_start` (the first calendar year) | One join key across tables | 43 + 34 + 66 + 138 | Keep each table's own format |
| 2 | Remove the "®" mark from the label and keep it as a flag `marked_r` | The values are still the published ones; the mark's meaning is unknown | 2 years in 3 tables | Drop those years |
| 3 | Use the fiscal-year woven/knit table, not the calendar-year one | Every other table is by fiscal year | 32 calendar rows unused | Use calendar years |
| 4 | Add "Other RMG" = RMG export minus the five listed products | Shares need the full RMG total, otherwise the five products always add to 100% | 11 rows added | Leave the five products alone |
| 5 | Keep only market value rows; drop sub-totals, percentage rows and growth rows | They can be recomputed and would double count | 138 rows kept (46 markets x 3 years) | Keep BGMEA's percentages |
| 6 | Group markets as EU, USA, UK, Canada, Non-traditional, as BGMEA does | The business question uses these groups | 138 | Group by continent |
| 7 | Keep "Other Countries" as one market, flagged `is_aggregate` | Its parts are not published. Counted as one market it raises the HHI by at most its squared share (5.8 points in FY2025-26). Dropping it would raise the HHI more (889 to 927), because the other shares grow | 3 | Drop it from the HHI |
| 8 | Leave out FY2026-27 (July to October only) | A part year is not comparable with full years | Tables 5 and 6 | Annualise it |
| 9 | Keep values in million USD, not adjusted for inflation | Shares and HHI do not depend on the price level; growth rates are nominal and are labelled so | All | Deflate with a US price index |

## Limits to remember

- Market data covers only three fiscal years, so it can describe concentration but not a long trend.
- Products are only five named groups plus "Other RMG", so product HHI depends on this grouping.
- These are national totals, not one company's sales.
- Growth rates are in nominal USD.
