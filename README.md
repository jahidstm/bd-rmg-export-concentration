# How concentrated is Bangladesh's garment export?

Garments make up about four fifths of what Bangladesh sells abroad. I wanted to know how much of that rests
on a few buyers and a few products, because that is where the risk sits for a garment company.

I used Python, PostgreSQL, Excel and Power BI.

![Market concentration page](images/pbi_4_markets.png)

## The question

I framed this as a request from the Business Development Head of a garment group:

- How much of our industry's export depends on the EU and the USA, and on trousers and T-shirts?
- Are newer markets (outside the EU, USA, UK and Canada) taking a bigger share?
- What happens if EU demand falls?

## What I found

Figures are for FY2025-26 unless a period is given.

**The EU and the USA take 69% of garment export.** The EU alone takes 49.25% and the USA 20.01%. If every
country is counted separately, concentration looks low (HHI 889). I don't think that view is right, because EU
trade rules apply to all members together. Counted as one market, the HHI is 3,220.

**Newer markets are not gaining ground yet.** Their share was 16.86%, 16.36% and 15.93% over the last three
years. In USD they grew 1.12% over two years, while the USA grew 16.79% and the EU 5.49%. Brazil (42.36%),
Saudi Arabia (25.21%) and China (21.18%) grew quickly, but each is still under 1% of the total. Russia fell
37.09% and Korea 16.46%.

**Two products still carry more than half, though less than before.** Trousers and T-shirts were 54.20% of
garment export, down from 60.72% in FY2015-16. The growth has been outside BGMEA's five named products, which
went from 12.82% to 19.78%.

**Growth has slowed.** Since FY1983-84 garment export grew 18.45% a year, mostly from a very small start. Over
the last five years it grew 4.23% a year, and three of the last four years were negative.

**Knit has passed woven.** Knit was 14.2% of garment export in FY1992-93 and is 53.3% now.

**A 10% fall in EU demand** would remove about 4.92% of garment export, or 3.97% of all national exports,
if nothing else changed. This is simple arithmetic on shares, not a forecast.

## What I would suggest

1. Treat the EU as a single risk and size it with the scenario sheet before it is needed.
2. Choose new markets on size and growth together. Japan is the largest of them at 2.93%. A fast growth rate
   on a very small base needs more years of evidence.
3. Watch the products outside trousers and T-shirts, since that is where share has been moving.
4. Repeat the market analysis every year. Three years of market data is not enough to call a trend.

## Data and its limits

Source: [BGMEA Export Performance](https://www.bgmea.com.bd/page/Export_Performance), which compiles Export
Promotion Bureau data. I downloaded the page on 1 December 2026. Values are in million USD.

The page is marked "Copyright BGMEA", so I have not included the source tables here. The repository has the
code that fetches them, and only results derived from them: shares, concentration indices and growth rates.

- Total and garment export go back to FY1983-84, woven and knit to FY1992-93, products to FY2015-16.
- Market detail covers only FY2023-24 to FY2025-26.
- These are national totals. They say nothing about any one company.
- Growth is in nominal USD, not adjusted for inflation.
- FY2026-27 is left out because only four months are published.
- The data shows what changed, not why.

## Cleaning

Before using the numbers I checked that they add up: countries to their market groups, and the groups to the
garment total, all within 0.07 million USD. The main choices I made were to add an "Other RMG" product group
so shares are measured against the full total, to drop subtotal and percentage rows, and to leave out the
part year. All of them, with reasons, are in [decision_log.md](decision_log.md).

## How it was built

| Step | Where |
|---|---|
| Download, profile and clean | `scripts/00_fetch.py`, `01_profile.py`, `02_clean.py` |
| SQL: shares with `SUM() OVER`, HHI, CAGR, year-on-year change with `LAG()` | `sql/`, `scripts/03_load_db.py`, `04_run_queries.py` |
| Analysis and charts | `notebooks/analysis.ipynb` |
| Excel model with HHI, CAGR and a demand scenario | `excel/RMG_Concentration_Model.xlsx` |
| Power BI report, four pages | `powerbi/M2_Export.pbip` |

HHI (Herfindahl-Hirschman Index) is the sum of squared percentage shares. The higher it is, the more the total
depends on a few items; 10,000 means a single item. I checked the Power BI measures against the pandas results.

## Dashboard

| | |
|---|---|
| ![Export trend](images/pbi_1_trend.png) | ![Woven and knit](images/pbi_2_woven_knit.png) |
| ![Product mix](images/pbi_3_products.png) | ![Markets](images/pbi_4_markets.png) |

The Excel scenario with EU demand down 20%:

![Excel scenario](images/excel_scenario.png)

## Run it yourself

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python scripts/00_fetch.py
python scripts/01_profile.py
python scripts/02_clean.py
```

For the SQL steps, create an empty PostgreSQL database called `rmg_export_db`. The scripts connect as
`postgres` on localhost and take the password from `pgpass.conf`.

```
python scripts/03_load_db.py
python scripts/04_run_queries.py
python scripts/05_build_excel.py
python scripts/06_export_powerbi.py
```

Then run the notebook. To open the dashboard, open `powerbi/M2_Export.pbip`, point the data paths in Transform
data to your own `powerbi/data` folder and refresh (details in [powerbi/layout_spec.md](powerbi/layout_spec.md)).
Please don't publish it to the web, as that would share the BGMEA tables.

BGMEA updates the page, so a fresh download may give slightly different numbers.
