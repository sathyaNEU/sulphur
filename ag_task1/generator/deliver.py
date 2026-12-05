"""Build publication-grade golden deliverables in ag_task1/golden/ strictly from figures.json:
1. limmat_liquidity_reserve_forecast_2027.csv (exact Policy LCT-LR-2027 Section 5 schema)
2. limmat_facility_renewal_model_2027.xlsx (7 tabs, live Excel formulas, native comparison chart,
   Swiss treasury Navy/Slate palette, zero library defaults)
"""
import csv
import os

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

FILES = {
    "csv": "limmat_liquidity_reserve_forecast_2027.csv",
    "wb": "limmat_facility_renewal_model_2027.xlsx",
}

NAVY = "1B365D"
SLATE = "334E68"
ICE = "EDF2F7"
STRIPE = "F8FAFC"
EXPAND_BG = "FDE8E8"
EXPAND_FG = "9B1C1C"
RENEW_BG = "FEF3C7"
RENEW_FG = "92400E"
STEP_BG = "DEF7EC"
STEP_FG = "03543F"
BORDER_CLR = "CBD5E1"

THIN = Side(border_style="thin", color=BORDER_CLR)
DOUBLE = Side(border_style="double", color=NAVY)
MED = Side(border_style="medium", color=NAVY)
GRID_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOTAL_BORDER = Border(top=THIN, bottom=DOUBLE, left=THIN, right=THIN)


def _style_title(ws, row, text, subtext=None):
    ws.cell(row=row, column=1, value=text).font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    if subtext:
        ws.cell(row=row + 1, column=1, value=subtext).font = Font(name="Calibri", size=10, italic=True, color=SLATE)


def _style_header(ws, row, cols):
    fill = PatternFill("solid", fgColor=NAVY)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
    ws.row_dimensions[row].height = 26


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w


def _tier_style(cell, tier):
    if tier == "Expand Credit Line":
        cell.fill = PatternFill("solid", fgColor=EXPAND_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color=EXPAND_FG)
    elif tier == "Maintain / Renew":
        cell.fill = PatternFill("solid", fgColor=RENEW_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color=RENEW_FG)
    else:
        cell.fill = PatternFill("solid", fgColor=STEP_BG)
        cell.font = Font(name="Calibri", size=10, bold=True, color=STEP_FG)
    cell.alignment = Alignment(horizontal="center", vertical="center")


def _write_csv(out_dir, fig):
    headers = [
        "book_id",
        "gross_intraday_draw_2027_chf_m",
        "effective_offset_2027_pct",
        "net_vm_draw_2027_chf_m",
        "stressed_haircut_gap_2027_chf_m",
        "stress_reserve_2027_chf_m",
        "reserve_band_low_chf_m",
        "reserve_band_high_chf_m",
        "renewal_tier",
    ]
    rows = []
    for r in fig["book_rows"]:
        rows.append([
            r["book_id"],
            f"{r['gross_intraday_draw_2027_chf_m']:.2f}",
            f"{r['effective_offset_2027_pct']:.2f}",
            f"{r['net_vm_draw_2027_chf_m']:.2f}",
            f"{r['stressed_haircut_gap_2027_chf_m']:.2f}",
            f"{r['stress_reserve_2027_chf_m']:.2f}",
            f"{r['reserve_band_low_chf_m']:.2f}",
            f"{r['reserve_band_high_chf_m']:.2f}",
            r["renewal_tier"],
        ])
    with open(os.path.join(out_dir, FILES["csv"]), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _write_workbook(out_dir, fig):
    wb = openpyxl.Workbook()

    # ---- Tab 1: Executive_Summary (live formulas linking Book_Reserves_2027 + comparison BarChart)
    ws = wb.active
    ws.title = "Executive_Summary"
    ws.views.sheetView[0].showGridLines = True
    _style_title(
        ws, 1,
        "Limmat Clearing & Treasury AG - 2027 Stress Liquidity Reserve & Syndicate Renewal Call",
        f"Policy LCT-LR-2027 Filing | As-Of {fig['as_of']} | Expand >= CHF 60.0M | Maintain/Renew CHF 35.0M to < 60.0M | Step Down < CHF 35.0M",
    )

    # KPI Summary block (rows 4-10, all live formulas referencing Book_Reserves_2027!)
    ws.cell(row=4, column=1, value="Pool Key Metric").font = Font(name="Calibri", size=10, bold=True)
    ws.cell(row=4, column=2, value="2027 Forecast").font = Font(name="Calibri", size=10, bold=True)
    ws.cell(row=4, column=3, value="Honest Band Low").font = Font(name="Calibri", size=10, bold=True)
    ws.cell(row=4, column=4, value="Honest Band High").font = Font(name="Calibri", size=10, bold=True)
    ws.cell(row=4, column=5, value="Unit / Scope").font = Font(name="Calibri", size=10, bold=True)
    _style_header(ws, 4, 5)

    kpis = [
        ("Total Pool 2027 Stress Liquidity Reserve", "=Book_Reserves_2027!H11", fig["total_band"][0], fig["total_band"][1], "CHF M (6 clearing books)", "#,##0.00"),
        ("Expand-Tier Books Reserve Subtotal", "=SUMIF(Book_Reserves_2027!K5:K10,\"Expand Credit Line\",Book_Reserves_2027!H5:H10)", fig["expand_band"][0], fig["expand_band"][1], "CHF M (ALPEN-IR, JURA-CM, NORD-EQ)", "#,##0.00"),
        ("Pool Net Intraday VM Draw (C1 net of C3)", "=Book_Reserves_2027!F11", fig["net_vm_band"][0], fig["net_vm_band"][1], "CHF M (post cross-margin offset)", "#,##0.00"),
        ("C1: Pool Gross 5-Day ES95 Intraday VM Draw", "=Book_Reserves_2027!D11", fig["c1_band"][0], fig["c1_band"][1], "CHF M (S1 stock-flow component)", "#,##0.00"),
        ("C2: Pool Stressed Wrong-Way Haircut Gap (V=44)", "=Book_Reserves_2027!G11", fig["c2_band"][0], fig["c2_band"][1], "CHF M (S2 parent-guarantor component)", "#,##0.00"),
        ("C3: Schedule-Weighted Effective Omnibus Offset", "=SUMPRODUCT(Book_Reserves_2027!C5:C10,Book_Reserves_2027!E5:E10)", fig["c3_band"][0] / 100.0, fig["c3_band"][1] / 100.0, "% (S3 delivery-overlap component)", "0.00%"),
    ]
    for idx, (lbl, fml, blo, bhi, unit, fmt) in enumerate(kpis, start=5):
        ws.cell(row=idx, column=1, value=lbl).font = Font(name="Calibri", size=10, bold=(idx <= 6), color="1F2937")
        c_v = ws.cell(row=idx, column=2, value=fml)
        c_l = ws.cell(row=idx, column=3, value=blo)
        c_h = ws.cell(row=idx, column=4, value=bhi)
        ws.cell(row=idx, column=5, value=unit).font = Font(name="Calibri", size=9.5, color=SLATE)
        for c in (c_v, c_l, c_h):
            c.number_format = fmt
            c.font = Font(name="Calibri", size=10, bold=(c is c_v and idx <= 6), color="1F2937")
            c.alignment = Alignment(horizontal="right")
        for col_i in range(1, 6):
            ws.cell(row=idx, column=col_i).border = GRID_BORDER
            if idx % 2 == 1:
                ws.cell(row=idx, column=col_i).fill = PatternFill("solid", fgColor=STRIPE)

    # Book Renewal Summary Table on Executive Summary (rows 13-20, live links to Book_Reserves_2027)
    headers_es = [
        "Book ID", "2026 Line (CHF M)", "2027 Reserve (CHF M)", "Band Low", "Band High",
        "Renewal Tier", "Direct EOD Route", "Rigorous Standard Route",
    ]
    for ci, h in enumerate(headers_es, 1):
        ws.cell(row=13, column=ci, value=h)
    _style_header(ws, 13, len(headers_es))

    for i, r in enumerate(fig["book_rows"]):
        row_i = 14 + i
        src_r = 5 + i
        ws.cell(row=row_i, column=1, value=f"=Book_Reserves_2027!A{src_r}").font = Font(name="Calibri", size=10, bold=True)
        ws.cell(row=row_i, column=2, value=r["existing_facility_2026_chf_m"]).number_format = "#,##0.00"
        ws.cell(row=row_i, column=3, value=f"=Book_Reserves_2027!H{src_r}").number_format = "#,##0.00"
        ws.cell(row=row_i, column=4, value=f"=Book_Reserves_2027!I{src_r}").number_format = "#,##0.00"
        ws.cell(row=row_i, column=5, value=f"=Book_Reserves_2027!J{src_r}").number_format = "#,##0.00"
        tcell = ws.cell(row=row_i, column=6, value=f"=Book_Reserves_2027!K{src_r}")
        _tier_style(tcell, r["renewal_tier"])
        ws.cell(row=row_i, column=7, value=r["direct_reserve_chf_m"]).number_format = "#,##0.00"
        ws.cell(row=row_i, column=8, value=r["rigorous_reserve_chf_m"]).number_format = "#,##0.00"
        for ci in range(1, 9):
            ws.cell(row=row_i, column=ci).border = GRID_BORDER
            if ci != 6:
                ws.cell(row=row_i, column=ci).font = Font(name="Calibri", size=10, bold=(ci in (1, 3)))

    # Total row on Executive Summary (row 20)
    ws.cell(row=20, column=1, value="Pool Total").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for ci, col_l in [(2, "B"), (3, "C"), (7, "G"), (8, "H")]:
        c = ws.cell(row=20, column=ci, value=f"=SUM({col_l}14:{col_l}19)")
        c.number_format = "#,##0.00"
        c.font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws.cell(row=20, column=4, value=fig["total_band"][0]).number_format = "#,##0.00"
    ws.cell(row=20, column=5, value=fig["total_band"][1]).number_format = "#,##0.00"
    ws.cell(row=20, column=6, value="3 Expand / 2 Renew / 1 Step Down").alignment = Alignment(horizontal="center")
    for ci in range(1, 9):
        ws.cell(row=20, column=ci).border = TOTAL_BORDER
        ws.cell(row=20, column=ci).fill = PatternFill("solid", fgColor=ICE)

    # Embedded Clustered Bar Chart comparing Golden 2027 Reserve vs Direct vs Rigorous Standard
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "2027 5-Day ES95 Stress Liquidity Reserve by Book: Validated vs Shortcut Routes (CHF M)"
    chart.y_axis.title = "CHF Millions"
    chart.x_axis.title = "Client Clearing Book"
    chart.style = 10
    chart.width = 22
    chart.height = 11.5
    cats = Reference(ws, min_col=1, min_row=14, max_row=19)
    # Add Golden (col 3), Direct (col 7), Rigorous (col 8) as separate series
    for col_idx in (3, 7, 8):
        data_ref = Reference(ws, min_col=col_idx, min_row=13, max_row=19)
        chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats)
    chart.series[0].graphicalProperties.solidFill = NAVY
    chart.series[1].graphicalProperties.solidFill = "94A3B8"
    chart.series[2].graphicalProperties.solidFill = "D97706"
    ws.add_chart(chart, "A22")
    _set_widths(ws, [42, 18, 20, 16, 16, 22, 18, 22])

    # ---- Tab 2: Book_Reserves_2027 (Master Calculation Sheet with Live Excel Formulas)
    ws2 = wb.create_sheet("Book_Reserves_2027")
    _style_title(
        ws2, 1,
        "2027 Clearing Book Stress Liquidity Reserve Calculation (Policy LCT-LR-2027)",
        "Formula: R_b = D_gross_2027 * (1 - theta_eff_2027) + H_stress_2027 | Live Excel formulas linked to component tabs",
    )
    hdrs2 = [
        "Book ID", "Clearing Mandate", "2027 Schedule Weight", "Gross Intraday Draw D_gross (CHF M)",
        "Effective Omnibus Offset (%)", "Net Intraday VM Draw (CHF M)", "Stressed Haircut Gap H_stress (CHF M)",
        "2027 Stress Reserve R_b (CHF M)", "Band Low (CHF M)", "Band High (CHF M)", "Renewal Tier",
    ]
    for ci, h in enumerate(hdrs2, 1):
        ws2.cell(row=4, column=ci, value=h)
    _style_header(ws2, 4, len(hdrs2))

    # Build weight lookup from clearing schedule order
    import core as C  # safe constant lookup for fixed policy schedule weight
    for i, r in enumerate(fig["book_rows"]):
        row_i = 5 + i
        b = r["book_id"]
        ws2.cell(row=row_i, column=1, value=b).font = Font(name="Calibri", size=10, bold=True)
        ws2.cell(row=row_i, column=2, value=r["book_name"])
        ws2.cell(row=row_i, column=3, value=C.BOOK_PARAMS[b]["sched_weight"]).number_format = "0.00%"
        ws2.cell(row=row_i, column=4, value=r["gross_intraday_draw_2027_chf_m"]).number_format = "#,##0.00"
        ws2.cell(row=row_i, column=5, value=r["effective_offset_2027_pct"] / 100.0).number_format = "0.00%"
        ws2.cell(row=row_i, column=6, value=f"=D{row_i}*(1-E{row_i})").number_format = "#,##0.00"
        ws2.cell(row=row_i, column=7, value=r["stressed_haircut_gap_2027_chf_m"]).number_format = "#,##0.00"
        ws2.cell(row=row_i, column=8, value=f"=F{row_i}+G{row_i}").number_format = "#,##0.00"
        ws2.cell(row=row_i, column=9, value=r["reserve_band_low_chf_m"]).number_format = "#,##0.00"
        ws2.cell(row=row_i, column=10, value=r["reserve_band_high_chf_m"]).number_format = "#,##0.00"
        tcell = ws2.cell(
            row=row_i, column=11,
            value=f'=IF(H{row_i}>=60,"Expand Credit Line",IF(H{row_i}>=35,"Maintain / Renew","Step Down"))',
        )
        _tier_style(tcell, r["renewal_tier"])
        for ci in range(1, 12):
            ws2.cell(row=row_i, column=ci).border = GRID_BORDER
            if ci != 11:
                ws2.cell(row=row_i, column=ci).font = Font(name="Calibri", size=10, bold=(ci in (1, 8)))

    # Total row (row 11)
    ws2.cell(row=11, column=1, value="Pool Total / Weighted Avg").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws2.cell(row=11, column=3, value="=SUM(C5:C10)").number_format = "0.00%"
    ws2.cell(row=11, column=4, value="=SUM(D5:D10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=5, value="=SUMPRODUCT(C5:C10,E5:E10)").number_format = "0.00%"
    ws2.cell(row=11, column=6, value="=SUM(F5:F10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=7, value="=SUM(G5:G10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=8, value="=SUM(H5:H10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=9, value=fig["total_band"][0]).number_format = "#,##0.00"
    ws2.cell(row=11, column=10, value=fig["total_band"][1]).number_format = "#,##0.00"
    ws2.cell(row=11, column=11, value="=COUNTIF(K5:K10,\"Expand Credit Line\")&\" Expand\"").alignment = Alignment(horizontal="center")
    for ci in range(1, 12):
        ws2.cell(row=11, column=ci).border = TOTAL_BORDER
        ws2.cell(row=11, column=ci).fill = PatternFill("solid", fgColor=ICE)
        ws2.cell(row=11, column=ci).font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    _set_widths(ws2, [14, 38, 16, 20, 18, 20, 22, 22, 16, 16, 22])

    # ---- Tab 3: S1_Intraday_StockFlow
    ws3 = wb.create_sheet("S1_Intraday_StockFlow")
    _style_title(
        ws3, 1,
        "S1 Backup: Volatility-Congested Intraday Variation-Margin Stock-Flow Parameters",
        "Fitted blindly via profile NLS on 11:00 and 15:00 CET treasury pool snapshots across 252 trading days",
    )
    hdrs3 = ["Book ID", "Base Clearance alpha0", "Congestion Slope kappa", "Intraday CCP Release gamma", "Fitted Vol Exponent p", "2027 Gross ES95 Draw (CHF M)"]
    for ci, h in enumerate(hdrs3, 1):
        ws3.cell(row=4, column=ci, value=h)
    _style_header(ws3, 4, len(hdrs3))
    for i, r in enumerate(fig["book_rows"]):
        row_i = 5 + i
        b = r["book_id"]
        sp = fig["s1_params"][b]
        ws3.cell(row=row_i, column=1, value=b).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(row=row_i, column=2, value=round(sp["alpha0"], 4)).number_format = "0.0000"
        ws3.cell(row=row_i, column=3, value=round(sp["kappa"], 4)).number_format = "0.0000"
        ws3.cell(row=row_i, column=4, value=round(sp["gamma"], 4)).number_format = "0.0000"
        ws3.cell(row=row_i, column=5, value=round(sp["p"], 3)).number_format = "0.000"
        ws3.cell(row=row_i, column=6, value=r["gross_intraday_draw_2027_chf_m"]).number_format = "#,##0.00"
        for ci in range(1, 7):
            ws3.cell(row=row_i, column=ci).border = GRID_BORDER
    ws3.cell(row=11, column=1, value="Pool C1 Total").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws3.cell(row=11, column=6, value="=SUM(F5:F10)").number_format = "#,##0.00"
    for ci in range(1, 7):
        ws3.cell(row=11, column=ci).border = TOTAL_BORDER
        ws3.cell(row=11, column=ci).fill = PatternFill("solid", fgColor=ICE)
    _set_widths(ws3, [14, 22, 22, 26, 22, 26])

    # ---- Tab 4: S2_WrongWay_Haircuts
    ws4 = wb.create_sheet("S2_WrongWay_Haircuts")
    _style_title(
        ws4, 1,
        "S2 Backup: Multi-Hop Ultimate-Parent Wrong-Way Collateral Haircut Fit (V_stress = 44.0)",
        "Fitted across 288 active ISINs x 52 weeks (14,976 observations) resolved to 24 ultimate parent guarantors as of 2026-12-31",
    )
    hdrs4 = ["Parameter", "Fitted Value", "Interpretation"]
    for ci, h in enumerate(hdrs4, 1):
        ws4.cell(row=4, column=ci, value=h)
    _style_header(ws4, 4, 3)
    s2p = fig["s2_params"]
    s2_rows = [
        ("b_dur (Duration slope)", round(s2p["b_dur"], 4), "Linear duration-by-volatility slope (pp per year)"),
        ("b_lev (Ultimate parent leverage slope)", round(s2p["b_lev"], 4), "Unaligned ultimate-parent leverage convexity coefficient"),
        ("b_ww (Wrong-way alignment x leverage slope)", round(s2p["b_ww"], 4), "Book-to-parent macro factor cosine alignment wrong-way premium"),
        ("q (Volatility convexity exponent)", round(s2p["q"], 4), "Blindly fitted power-law stress convexity exponent"),
        ("v0 (Fitted low-volatility origin)", round(s2p["v0"], 4), "Blindly fitted reference origin for stress convexity"),
        ("C2 Pool Stressed Haircut Gap at V=44 (CHF M)", fig["c2_haircut_gap_2027_chf_m"], "Sum of MV_2027 * (h(V=44) - h_base) / 100 across 288 ISINs"),
    ]
    for i, (k, v, desc) in enumerate(s2_rows, start=5):
        ws4.cell(row=i, column=1, value=k).font = Font(name="Calibri", size=10, bold=(i == 10))
        ws4.cell(row=i, column=2, value=v).number_format = "#,##0.0000" if i < 10 else "#,##0.00"
        ws4.cell(row=i, column=3, value=desc)
        for ci in range(1, 4):
            ws4.cell(row=i, column=ci).border = GRID_BORDER
    _set_widths(ws4, [42, 18, 62])

    # ---- Tab 5: S3_Omnibus_Offset
    ws5 = wb.create_sheet("S3_Omnibus_Offset")
    _style_title(
        ws5, 1,
        "S3 Backup: Omnibus Cross-Margin Delivery-Encumbrance Saturation (2027 Peak Overlap H_avail = CHF 62.0M)",
        "K_pool = CHF 240.0M less 2027 Q3 peak concurrent encumbrance CHF 178.0M (2027-09-15 to 2027-09-16) = CHF 62.0M headroom",
    )
    hdrs5 = ["Book ID", "Unconstrained theta_max", "Contention Sensitivity psi", "2027 Stress VM Demand (CHF M)", "2027 Effective Offset (%)", "2027 Schedule Weight"]
    for ci, h in enumerate(hdrs5, 1):
        ws5.cell(row=4, column=ci, value=h)
    _style_header(ws5, 4, len(hdrs5))
    for i, r in enumerate(fig["book_rows"]):
        row_i = 5 + i
        b = r["book_id"]
        sp3 = fig["s3_params"][b]
        ws5.cell(row=row_i, column=1, value=b).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(row=row_i, column=2, value=round(sp3["theta_max"], 4)).number_format = "0.0000"
        ws5.cell(row=row_i, column=3, value=round(sp3["psi"], 4)).number_format = "0.0000"
        ws5.cell(row=row_i, column=4, value=C.BOOK_PARAMS[b]["l_stress_2027"]).number_format = "#,##0.00"
        ws5.cell(row=row_i, column=5, value=f"=B{row_i}*62/(62+C{row_i}*D{row_i})").number_format = "0.00%"
        ws5.cell(row=row_i, column=6, value=C.BOOK_PARAMS[b]["sched_weight"]).number_format = "0.00%"
        for ci in range(1, 7):
            ws5.cell(row=row_i, column=ci).border = GRID_BORDER
    ws5.cell(row=11, column=1, value="C3 Schedule-Weighted Offset").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws5.cell(row=11, column=5, value="=SUMPRODUCT(E5:E10,F5:F10)").number_format = "0.00%"
    for ci in range(1, 7):
        ws5.cell(row=11, column=ci).border = TOTAL_BORDER
        ws5.cell(row=11, column=ci).fill = PatternFill("solid", fgColor=ICE)
    _set_widths(ws5, [14, 24, 26, 28, 24, 20])

    # ---- Tab 6: Falsification_2026
    ws6 = wb.create_sheet("Falsification_2026")
    _style_title(
        ws6, 1,
        "2026 Native-Unit Out-of-Regime Falsification Checks (F1, F2, F3)",
        "Zero 2027 targets observed: every rival fails native-unit 2026 stress residuals by 7.4x to 25.3x",
    )
    hdrs6 = ["Model Route", "F1 High-Vol 15:00 Snapshot RMSE (CHF M)", "F2 Mini-Stress High-WW Haircut RMSE (pp)", "F3 Tight-Headroom Offset RMSE (pp)", "Composite Residual Ratio (vs Validated)"]
    for ci, h in enumerate(hdrs6, 1):
        ws6.cell(row=4, column=ci, value=h)
    _style_header(ws6, 4, len(hdrs6))
    for i, (rk, rv) in enumerate(fig["falsification"].items(), start=5):
        ws6.cell(row=i, column=1, value=rk).font = Font(name="Calibri", size=10, bold=(rk == "golden"))
        ws6.cell(row=i, column=2, value=rv["f1_chf_m"]).number_format = "0.000"
        ws6.cell(row=i, column=3, value=rv["f2_pp"]).number_format = "0.000"
        ws6.cell(row=i, column=4, value=rv["f3_pp"]).number_format = "0.000"
        ws6.cell(row=i, column=5, value=rv["composite"]).number_format = '0.00"x"'
        for ci in range(1, 6):
            ws6.cell(row=i, column=ci).border = GRID_BORDER
            if rk == "golden":
                ws6.cell(row=i, column=ci).fill = PatternFill("solid", fgColor=STEP_BG)
    _set_widths(ws6, [18, 36, 36, 32, 34])

    # ---- Tab 7: Variants_and_Routes
    ws7 = wb.create_sheet("Variants_and_Routes")
    _style_title(
        ws7, 1,
        "Honest 15-Variant Estimation Battery & Rival Route Comparison",
        "All 15 blind estimation variants land the identical 6-book tier call; every shortcut or over-correction flips tiers",
    )
    hdrs7 = ["Variant / Route", "ALPEN-IR", "JURA-CM", "NORD-EQ", "SUD-CR", "RHEIN-FX", "AARE-HY", "Total Pool (CHF M)", "Matches Call?"]
    for ci, h in enumerate(hdrs7, 1):
        ws7.cell(row=4, column=ci, value=h)
    _style_header(ws7, 4, len(hdrs7))
    order_b = ["ALPEN-IR", "JURA-CM", "NORD-EQ", "SUD-CR", "RHEIN-FX", "AARE-HY"]
    r_idx = 5
    for v in fig["variants"]:
        ws7.cell(row=r_idx, column=1, value=v["name"])
        for bi, b in enumerate(order_b, start=2):
            ws7.cell(row=r_idx, column=bi, value=v["members"][b]).number_format = "#,##0.00"
        ws7.cell(row=r_idx, column=8, value=v["total_reserve"]).number_format = "#,##0.00"
        ws7.cell(row=r_idx, column=9, value="YES" if v["answer"] == fig["tier_call"] else "NO").alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws7.cell(row=r_idx, column=ci).border = GRID_BORDER
        r_idx += 1
    for rk in ("direct", "rigorous", "reflex", "cutoff", "hedge", "generous", "S1_lost", "S2_lost", "S3_lost", "over_S1", "over_S2", "over_S3"):
        rv = fig["routes"][rk]
        ws7.cell(row=r_idx, column=1, value=f"Route: {rk}")
        for bi, b in enumerate(order_b, start=2):
            ws7.cell(row=r_idx, column=bi, value=rv["members"][b]).number_format = "#,##0.00"
        ws7.cell(row=r_idx, column=8, value=rv["total_reserve"]).number_format = "#,##0.00"
        ws7.cell(row=r_idx, column=9, value="YES" if rv["tier_call"] == fig["tier_call"] else "NO").alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws7.cell(row=r_idx, column=ci).border = GRID_BORDER
            ws7.cell(row=r_idx, column=ci).fill = PatternFill("solid", fgColor=EXPAND_BG if rv["tier_call"] != fig["tier_call"] else STRIPE)
        r_idx += 1
    _set_widths(ws7, [26, 12, 12, 12, 12, 12, 12, 18, 14])

    wb.save(os.path.join(out_dir, FILES["wb"]))


def build(out_dir, fig):
    os.makedirs(out_dir, exist_ok=True)
    _write_csv(out_dir, fig)
    _write_workbook(out_dir, fig)
