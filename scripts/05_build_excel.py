# Build the concentration model twice, with the same formula sheets:
#   excel/RMG_Concentration_Model_full.xlsx  BGMEA values + formulas (gitignored, stays local)
#   excel/RMG_Concentration_Model.xlsx       shares and growth rates only (committed)
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
rmg = pd.read_csv(DATA / "clean_rmg_vs_total.csv").sort_values("fy_start").reset_index(drop=True)
wk = pd.read_csv(DATA / "clean_woven_knit.csv").sort_values("fy_start").reset_index(drop=True)
prod = pd.read_csv(DATA / "clean_products.csv")
mk = pd.read_csv(DATA / "clean_markets.csv")
LAST = rmg.fy.iloc[-1]
BLOCKS = ["EU", "USA", "UK", "Canada", "Non-traditional"]

BOLD, TITLE = Font(bold=True), Font(bold=True, size=14)
HEAD, INPUT = PatternFill("solid", fgColor="D9E1F2"), PatternFill("solid", fgColor="FFF2CC")
PCT, HHI = "0.00", "#,##0"


def sheet(wb, name, title, header, widths, note=None):
    ws = wb.create_sheet(name)
    ws["A1"], ws["A1"].font = title, TITLE
    if note:
        ws["A2"] = note
    for col, (text, width) in enumerate(zip(header, widths), 1):
        cell = ws.cell(4, col, text)
        cell.font, cell.fill = BOLD, HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[cell.column_letter].width = width
    ws.freeze_panes = "A5"
    return ws


def share_rows():
    """(kind, fy, item, share in %) for products, single markets and market groups."""
    p = prod.assign(share=100 * prod.value / prod.groupby("fy").value.transform("sum"))
    m = mk.assign(share=100 * mk.total / mk.groupby("fy").total.transform("sum"))
    b = m.groupby(["fy", "block"], as_index=False).share.sum()
    rows = [("product", r.fy, r.product, r.share) for r in p.itertuples()]
    rows += [("market", r.fy, r.market, r.share) for r in m.itertuples()]
    rows += [("block", r.fy, r.block, r.share) for r in b.itertuples()]
    return rows


def build(full):
    wb = Workbook()
    wb.remove(wb.active)

    if full:  # source values, only in the local file
        for name, df in [("Data_RMG", rmg), ("Data_WovenKnit", wk), ("Data_Products", prod), ("Data_Markets", mk)]:
            ws = wb.create_sheet(name)
            ws.append(list(df.columns))
            for rec in df.itertuples(index=False):
                ws.append(list(rec))
            for col in range(1, len(df.columns) + 1):
                ws.column_dimensions[ws.cell(1, col).column_letter].width = 16
        rows_in = {"p": len(prod) + 1, "m": len(mk) + 1}

    # ---------- Shares ----------
    shares = sheet(wb, "Shares", "Share of RMG export (%)", ["Kind", "Fiscal year", "Item", "Share %"], [10, 12, 28, 10])
    for i, (kind, fy, item, value) in enumerate(share_rows(), 5):
        if full:
            if kind == "product":  # Data_Products: fy A, product C, value D
                n = rows_in["p"]
                value = (f'=100*SUMIFS(Data_Products!$D$2:$D${n},Data_Products!$A$2:$A${n},B{i},'
                         f'Data_Products!$C$2:$C${n},C{i})/SUMIFS(Data_Products!$D$2:$D${n},Data_Products!$A$2:$A${n},B{i})')
            else:  # Data_Markets: fy A, market C, block D, total G
                n = rows_in["m"]
                key = "C" if kind == "market" else "D"
                value = (f'=100*SUMIFS(Data_Markets!$G$2:$G${n},Data_Markets!$A$2:$A${n},B{i},'
                         f'Data_Markets!${key}$2:${key}${n},C{i})/SUMIFS(Data_Markets!$G$2:$G${n},Data_Markets!$A$2:$A${n},B{i})')
        for col, v in enumerate([kind, fy, item, value], 1):
            shares.cell(i, col, v)
        shares.cell(i, 4).number_format = PCT
    end = i
    rng = lambda col: f"Shares!${col}$5:${col}${end}"

    # ---------- Growth ----------
    growth = sheet(wb, "Growth", "Year-on-year growth, nominal USD",
                   ["Fiscal year", "RMG %", "Woven %", "Knit %", "RMG factor", "Woven factor", "Knit factor",
                    "RMG % of all exports"], [12, 10, 10, 10, 11, 12, 11, 14],
                   "Factor = 1 + growth. CAGR multiplies the factors between two years.")
    wk_by_fy = wk.set_index("fy")
    first_wk = wk.fy.iloc[0]
    for k, rec in enumerate(rmg.itertuples(index=False)):
        r = 5 + k
        growth.cell(r, 1, rec.fy)
        previous = rmg.fy.iloc[k - 1] if k else None
        values = []
        if full:
            values.append(f"=100*(Data_RMG!C{k + 2}/Data_RMG!C{k + 1}-1)" if k else None)
        else:
            values.append(100 * (rec.rmg / rmg.rmg.iloc[k - 1] - 1) if k else None)
        for name, col in [("woven", "C"), ("knit", "D")]:
            if rec.fy in wk_by_fy.index and rec.fy != first_wk:
                w = wk_by_fy.index.get_loc(rec.fy)
                values.append(f"=100*(Data_WovenKnit!{col}{w + 2}/Data_WovenKnit!{col}{w + 1}-1)" if full
                              else 100 * (wk_by_fy.loc[rec.fy, name] / wk_by_fy.loc[previous, name] - 1))
            else:
                values.append(None)
        for j, v in enumerate(values):
            growth.cell(r, 2 + j, v).number_format = PCT
            if v is not None:
                source = growth.cell(r, 2 + j).coordinate
                growth.cell(r, 5 + j, f"=1+{source}/100").number_format = "0.0000"
        share = f"=100*Data_RMG!C{k + 2}/Data_RMG!D{k + 2}" if full else 100 * rec.rmg / rec.total_export
        growth.cell(r, 8, share).number_format = PCT
    g_end = 4 + len(rmg)

    # ---------- HHI ----------
    hhi = sheet(wb, "HHI", "Concentration by fiscal year",
                ["Fiscal year", "Product HHI", "Market HHI (each country)", "Market HHI (EU as one)",
                 "Trousers + T-shirts %", "EU + USA %", "Non-traditional %"], [12, 12, 15, 15, 14, 11, 14],
                "HHI = sum of squared percentage shares (0 to 10,000). Market data starts in 2023-24.")
    years = sorted(prod.fy.unique())
    for r, fy in enumerate(years, 5):
        hhi.cell(r, 1, fy)

        def squares(kind):
            return f'=SUMPRODUCT(({rng("A")}="{kind}")*({rng("B")}=$A{r})*{rng("D")}^2)'

        def share_of(kind, item):
            return f'SUMIFS({rng("D")},{rng("A")},"{kind}",{rng("B")},$A{r},{rng("C")},"{item}")'

        has_market = fy in set(mk.fy)
        cells = [(squares("product"), HHI),
                 (squares("market") if has_market else "-", HHI),
                 (squares("block") if has_market else "-", HHI),
                 (f'={share_of("product", "Trousers")}+{share_of("product", "T-Shirts & Knitted shirts")}', PCT),
                 (f'={share_of("block", "EU")}+{share_of("block", "USA")}' if has_market else "-", PCT),
                 (f'={share_of("block", "Non-traditional")}' if has_market else "-", PCT)]
        for col, (formula, fmt) in enumerate(cells, 2):
            hhi.cell(r, col, formula).number_format = fmt

    # ---------- CAGR ----------
    cagr = sheet(wb, "CAGR", "Compound annual growth rate",
                 ["Series", "From (pick)", "To (pick)", "Years", "CAGR % per year"], [12, 13, 13, 8, 16],
                 "Yellow cells are inputs. FY2020-21 as a start is a Covid-affected low base.")
    pick = DataValidation(type="list", formula1=f"=Growth!$A$5:$A${g_end}", allow_blank=False)
    cagr.add_data_validation(pick)
    presets = [("RMG", "E", rmg.fy.iloc[0]), ("RMG", "E", rmg.fy.iloc[-6]), ("Woven", "F", first_wk),
               ("Woven", "F", wk.fy.iloc[-6]), ("Knit", "G", first_wk), ("Knit", "G", wk.fy.iloc[-6])]
    for r, (series, col, start) in enumerate(presets, 5):
        cagr.cell(r, 1, series)
        for c, v in [(2, start), (3, LAST)]:
            cell = cagr.cell(r, c, v)
            cell.fill, cell.font = INPUT, BOLD
            pick.add(cell)
        match = lambda ref: f"MATCH({ref},Growth!$A$1:$A${g_end},0)"
        cagr.cell(r, 4, f"={match(f'C{r}')}-{match(f'B{r}')}")
        block = (f"INDEX(Growth!${col}$1:${col}${g_end},{match(f'B{r}')}+1):"
                 f"INDEX(Growth!${col}$1:${col}${g_end},{match(f'C{r}')})")
        cagr.cell(r, 5, f'=IF(D{r}<1,"pick a later end year",IF(COUNT({block})<D{r},"no data for this period",'
                        f"100*(PRODUCT({block})^(1/D{r})-1)))").number_format = PCT

    # ---------- Scenario ----------
    sc = sheet(wb, "Scenario", f"What if demand falls? (shares of FY{LAST})",
               ["Market group", "Share of RMG export %", "Fall in demand % (input)",
                "Loss, % of RMG export", "Loss, % of all exports"], [23, 16, 18, 16, 16],
               "Arithmetic on shares only: it assumes nothing else changes. Not a forecast.")
    for r, block in enumerate(BLOCKS, 5):
        sc.cell(r, 1, block)
        sc.cell(r, 2, f'=SUMIFS({rng("D")},{rng("A")},"block",{rng("B")},"{LAST}",{rng("C")},A{r})').number_format = PCT
        cell = sc.cell(r, 3, 10 if block == "EU" else 0)
        cell.fill, cell.font = INPUT, BOLD
        sc.cell(r, 4, f"=B{r}*C{r}/100").number_format = PCT
        sc.cell(r, 5, f"=D{r}*$B$12/100").number_format = PCT
    sc["A10"], sc["D10"], sc["E10"] = "Total", "=SUM(D5:D9)", "=SUM(E5:E9)"
    for ref in ("A10", "D10", "E10"):
        sc[ref].font = BOLD
    sc["D10"].number_format = sc["E10"].number_format = PCT
    sc["A12"], sc["B12"] = "RMG % of all exports", f"=Growth!H{g_end}"
    sc["B12"].number_format = PCT
    limit = DataValidation(type="decimal", operator="between", formula1="-100", formula2="100")
    sc.add_data_validation(limit)
    limit.add("C5:C9")

    # ---------- Notes ----------
    notes = wb.create_sheet("Notes")
    notes.column_dimensions["A"].width = 105
    for line in [
        "Source: BGMEA Export Performance, https://www.bgmea.com.bd/page/Export_Performance (fetched 2026-12-01).",
        "The page cites Export Promotion Bureau data compiled by BGMEA and is marked Copyright BGMEA.",
        "This file holds the source values: keep it local." if full else
        "This file holds only shares and growth rates, not the source export values.",
        "Growth is in nominal USD (not adjusted for inflation).",
        "Products: five listed by BGMEA plus 'Other RMG' (the rest). 'Other Countries' is many countries in one row.",
        "Cleaning rules: decision_log.md. Yellow cells are inputs.",
    ]:
        notes.append([line])
        notes.cell(notes.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")

    wb.move_sheet("Scenario", offset=-wb.sheetnames.index("Scenario"))  # open on the scenario
    wb.active = 0
    for ws in wb.worksheets:
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    name = "RMG_Concentration_Model_full.xlsx" if full else "RMG_Concentration_Model.xlsx"
    if not full:  # no source value may sit in the committed workbook
        source = set(pd.concat([rmg.rmg, rmg.total_export, wk.woven, wk.knit, prod.value, mk.total]).round(2))
        source.discard(0)
        leaked = [c.coordinate for ws in wb.worksheets for row in ws.iter_rows() for c in row
                  if isinstance(c.value, float) and c.number_format == "General" and round(c.value, 2) in source]
        assert not leaked and not any(n.startswith("Data_") for n in wb.sheetnames), leaked
    wb.save(ROOT / "excel" / name)
    print("saved", name, "| sheets:", ", ".join(wb.sheetnames))


build(full=True)
build(full=False)
