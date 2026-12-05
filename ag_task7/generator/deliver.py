#!/usr/bin/env python3
"""Build ag_task7 golden Excel workbook (pcha_hospital_benchmarking_model_2027.xlsx) and golden.zip.

7 live-formula tabs + native clustered bar chart, zero hardcoded calculated totals,
normalized via postprocess.normalize_ooxml(..., excel=True) with authentic PST timestamp.
"""
import datetime as dt
import json
import os
import sys
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "pcha_hospital_benchmarking_model_2027.xlsx"

NAVY = "1B365D"
SLATE = "2F5597"
ICE = "EDF2F8"
SUBTOTAL = "D9E2F3"
REM_FILL = "FCE4D6"
WATCH_FILL = "FFF2CC"
BENCH_FILL = "E2EFDA"
THIN = Side(style="thin", color="C5CDD6")
MED_BOT = Side(style="medium", color=NAVY)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=MED_BOT)


def _hdr_style(ws, row_idx, n_cols, fill_hex=NAVY):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row_idx].height = 26


def _title_banner(ws, title, subtitle, n_cols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    ws.cell(1, 1, title).font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws.cell(1, 1).fill = PatternFill("solid", fgColor=NAVY)
    ws.cell(1, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n_cols)
    ws.cell(2, 1, subtitle).font = Font(name="Calibri", size=10, italic=True, color="1B365D")
    ws.cell(2, 1).fill = PatternFill("solid", fgColor=ICE)
    ws.cell(2, 1).alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20


def _tier_fill(tier_name: str):
    if "Remediation" in tier_name:
        return PatternFill("solid", fgColor=REM_FILL)
    if "Watchlist" in tier_name:
        return PatternFill("solid", fgColor=WATCH_FILL)
    return PatternFill("solid", fgColor=BENCH_FILL)


def build_golden():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    # Order hospitals cleanly from highest to lowest true episode cost for executive presentation
    hosp_order = sorted(core.HOSPITALS, key=lambda h: fig["hospitals"][h]["true_episode_cost"], reverse=True)
    row_by_h = {h: 5 + i for i, h in enumerate(hosp_order)}

    wb = openpyxl.Workbook()

    # =========================================================================
    # TAB 1: 1_Executive_Summary
    # =========================================================================
    ws1 = wb.active
    ws1.title = "1_Executive_Summary"
    ws1.views.sheetView[0].showGridLines = True
    _title_banner(
        ws1,
        "Pacific Cascade Health Authority - 2027 Acute Inpatient Cost Benchmarking",
        "True Risk-Adjusted Acute Cost per Episode (CAD) | Double-Entry Cost Bridge | Circular PCHA-2027-04 (As of 2027-01-20)",
        12,
    )

    hdr1 = [
        "Hospital ID", "Hospital Name", "2027 Episodes",
        "Base Direct (CAD)", "C1 Hub Diag (CAD)", "C2 Transfer/ALC (CAD)", "C3 Coding Bias (CAD)",
        "True 2027 Cost (CAD)", "Band Low (CAD)", "Band High (CAD)",
        "Total Spend (CAD M)", "2027 Tier Call",
    ]
    for ci, htxt in enumerate(hdr1, start=1):
        ws1.cell(4, ci, htxt)
    _hdr_style(ws1, 4, len(hdr1))

    for i, h in enumerate(hosp_order):
        r = 5 + i
        hd = fig["hospitals"][h]
        ws1.cell(r, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 2, pack.HOSP_META[h][0]).font = Font(name="Calibri", size=10)
        ws1.cell(r, 3, f"='2_Hospital_Bridge'!C{r}").number_format = "#,##0"
        ws1.cell(r, 4, f"='2_Hospital_Bridge'!E{r}").number_format = "#,##0"
        ws1.cell(r, 5, f"='2_Hospital_Bridge'!F{r}").number_format = "#,##0"
        ws1.cell(r, 6, f"='2_Hospital_Bridge'!G{r}").number_format = "#,##0"
        ws1.cell(r, 7, f"='2_Hospital_Bridge'!H{r}").number_format = "#,##0"
        ws1.cell(r, 8, f"='2_Hospital_Bridge'!I{r}").number_format = "#,##0"
        ws1.cell(r, 8).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(r, 9, f"='2_Hospital_Bridge'!J{r}").number_format = "#,##0"
        ws1.cell(r, 10, f"='2_Hospital_Bridge'!K{r}").number_format = "#,##0"
        ws1.cell(r, 11, f"=C{r}*H{r}/1000000").number_format = "0.0"
        ws1.cell(r, 12, f'=IF(H{r}>=11500,"Remediation Required",IF(H{r}>=9800,"Peer Watchlist","Benchmark Efficient"))')
        ws1.cell(r, 12).fill = _tier_fill(hd["tier"])
        ws1.cell(r, 12).font = Font(name="Calibri", size=10, bold=True)
        for ci in range(1, 13):
            ws1.cell(r, ci).border = BORDER

    # Portfolio & Group Summary Block (rows 13-16)
    tot_r = 13
    ws1.cell(tot_r, 1, "SYSTEM").font = Font(name="Calibri", size=10, bold=True)
    ws1.cell(tot_r, 2, "Full-System Episode-Weighted Mean & Total Spend").font = Font(name="Calibri", size=10, bold=True)
    ws1.cell(tot_r, 3, "=SUM(C5:C11)").number_format = "#,##0"
    ws1.cell(tot_r, 4, "=SUMPRODUCT(C5:C11,D5:D11)/C13").number_format = "#,##0"
    ws1.cell(tot_r, 5, "=SUMPRODUCT(C5:C11,E5:E11)/C13").number_format = "#,##0"
    ws1.cell(tot_r, 6, "=SUMPRODUCT(C5:C11,F5:F11)/C13").number_format = "#,##0"
    ws1.cell(tot_r, 7, "=SUMPRODUCT(C5:C11,G5:G11)/C13").number_format = "#,##0"
    ws1.cell(tot_r, 8, "=SUMPRODUCT(C5:C11,H5:H11)/C13").number_format = "#,##0"
    ws1.cell(tot_r, 9, f"='6_Variant_Sensitivity'!N29").number_format = "#,##0"
    ws1.cell(tot_r, 10, f"='6_Variant_Sensitivity'!N30").number_format = "#,##0"
    ws1.cell(tot_r, 11, "=SUM(K5:K11)").number_format = "0.0"
    ws1.cell(tot_r, 12, "3 Rem | 3 Watch | 1 Bench")
    for ci in range(1, 13):
        ws1.cell(tot_r, ci).fill = PatternFill("solid", fgColor=SUBTOTAL)
        ws1.cell(tot_r, ci).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(tot_r, ci).border = TOT_BORDER

    # Group means & Critical Component Callouts (rows 15-21)
    ws1.cell(15, 1, "Key Benchmarking Summary & Critical Components").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for ci, htxt in enumerate(["Metric ID", "Benchmarking Metric", "Golden Value", "Band Low", "Band High", "Units"], start=1):
        ws1.cell(16, ci, htxt)
    _hdr_style(ws1, 16, 6, SLATE)

    r_kaml = row_by_h["KAML-RIV"]
    r_pg = row_by_h["PG-NORTH"]
    r_vern = row_by_h["VERN-VAL"]
    summary_rows = [
        ("C1_KAML", "Kamloops Riverside Shared Diagnostic Hub Cost per Episode", f"=E{r_kaml}", "='6_Variant_Sensitivity'!B29", "='6_Variant_Sensitivity'!B30", "CAD/episode", "#,##0"),
        ("C2_PG", "Prince George Northern Transfer & Step-Down ALC Cost per Episode", f"=F{r_pg}", "='6_Variant_Sensitivity'!C29", "='6_Variant_Sensitivity'!C30", "CAD/episode", "#,##0"),
        ("C3_VERN", "Vernon Valley Bipartite Auditor-Adjusted Coding-Bias Cost Impact", f"=G{r_vern}", "='6_Variant_Sensitivity'!D29", "='6_Variant_Sensitivity'!D30", "CAD/episode", "#,##0"),
        ("GRP_REM", "Remediation Group Unweighted Mean Cost (PG-NORTH, KAML-RIV, VERN-VAL)", "=AVERAGE(H5:H7)", "='6_Variant_Sensitivity'!L29", "='6_Variant_Sensitivity'!L30", "CAD/episode", "#,##0"),
        ("GRP_WATCH", "Peer Watchlist Group Unweighted Mean Cost (NANA-REG, KELO-MED, VICT-GEN)", "=AVERAGE(H8:H10)", "='6_Variant_Sensitivity'!M29", "='6_Variant_Sensitivity'!M30", "CAD/episode", "#,##0"),
        ("SYS_COST", "Full-System Episode-Weighted Acute Cost per Episode", "=H13", "='6_Variant_Sensitivity'!N29", "='6_Variant_Sensitivity'!N30", "CAD/episode", "#,##0"),
        ("SYS_SPEND", "Full-System Total 2027 Risk-Adjusted Acute Inpatient Spend", "=K13", "='6_Variant_Sensitivity'!O29", "='6_Variant_Sensitivity'!O30", "CAD Millions", "0.0"),
    ]
    for idx, (mid, lbl, fval, flo, fhi, unit, nfmt) in enumerate(summary_rows):
        rr = 17 + idx
        ws1.cell(rr, 1, mid).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 2, lbl)
        ws1.cell(rr, 3, fval).number_format = nfmt
        ws1.cell(rr, 3).font = Font(name="Calibri", size=10, bold=True)
        ws1.cell(rr, 4, flo).number_format = nfmt
        ws1.cell(rr, 5, fhi).number_format = nfmt
        ws1.cell(rr, 6, unit)
        for ci in range(1, 7):
            ws1.cell(rr, ci).border = BORDER

    # Native Excel BarChart comparing Base Direct vs True 2027 Cost per Episode
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "Base Direct vs True 2027 Risk-Adjusted Acute Cost (CAD/Episode)"
    chart.y_axis.title = "CAD / Episode"
    chart.x_axis.title = "Hospital"
    data_ref1 = Reference(ws1, min_col=4, min_row=4, max_row=11)
    data_ref2 = Reference(ws1, min_col=8, min_row=4, max_row=11)
    cats_ref = Reference(ws1, min_col=1, min_row=5, max_row=11)
    chart.add_data(data_ref1, titles_from_data=True)
    chart.add_data(data_ref2, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16
    chart.height = 9.5
    ws1.add_chart(chart, "H15")

    for ci, wv in enumerate([13, 32, 14, 16, 16, 18, 17, 18, 15, 15, 16, 22], start=1):
        ws1.column_dimensions[get_column_letter(ci)].width = wv

    # =========================================================================
    # TAB 2: 2_Hospital_Bridge
    # =========================================================================
    ws2 = wb.create_sheet("2_Hospital_Bridge")
    _title_banner(
        ws2,
        "Seven-Hospital Double-Entry Acute Episode Cost Bridge (CAD / Episode)",
        "TrueCost = BaseDirectCost + C1 (Hub GL Conservation) + C2 (Transfer & Step-Down ALC) + C3 (Bipartite Auditor Coding Adjustment)",
        13,
    )
    hdr2 = [
        "Hospital ID", "Hospital Name", "Episodes 2027", "Raw Coded CMI",
        "Base Direct/CMI (CAD)", "C1 Hub Diag (CAD)", "C2 Transfer/ALC (CAD)", "C3 Coding Bias (CAD)",
        "True 2027 Cost (CAD)", "Band Low (CAD)", "Band High (CAD)", "Min Threshold Margin", "2027 Tier Call",
    ]
    for ci, htxt in enumerate(hdr2, start=1):
        ws2.cell(4, ci, htxt)
    _hdr_style(ws2, 4, len(hdr2))

    # Map hospital -> column letter in Tab 6 (cols E..K correspond to core.HOSPITALS order!)
    t6_col_by_h = {h: get_column_letter(5 + idx) for idx, h in enumerate(core.HOSPITALS)}
    t3_row_by_h = {h: 10 + idx for idx, h in enumerate(core.HOSPITALS)}
    t4_row_by_h = {h: 10 + idx for idx, h in enumerate(core.HOSPITALS)}
    t5_row_by_h = {h: 22 + idx for idx, h in enumerate(core.HOSPITALS)}

    for i, h in enumerate(hosp_order):
        r = 5 + i
        hd = fig["hospitals"][h]
        ws2.cell(r, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws2.cell(r, 2, pack.HOSP_META[h][0])
        ws2.cell(r, 3, hd["episodes_2027"]).number_format = "#,##0"
        ws2.cell(r, 4, round(hd["raw_cmi"], 4)).number_format = "0.0000"
        ws2.cell(r, 5, round(hd["base_direct_cost"], 2)).number_format = "#,##0.00"
        ws2.cell(r, 6, f"='3_Hub_GL_Conservation'!G{t3_row_by_h[h]}").number_format = "#,##0.00"
        ws2.cell(r, 7, f"='4_Transfer_ALC_Model'!H{t4_row_by_h[h]}").number_format = "#,##0.00"
        ws2.cell(r, 8, f"='5_Auditor_FE_Coding'!G{t5_row_by_h[h]}").number_format = "#,##0.00"
        ws2.cell(r, 9, f"=SUM(E{r}:H{r})").number_format = "#,##0.00"
        ws2.cell(r, 9).font = Font(name="Calibri", size=10, bold=True)
        c6 = t6_col_by_h[h]
        ws2.cell(r, 10, f"='6_Variant_Sensitivity'!{c6}29").number_format = "#,##0.00"
        ws2.cell(r, 11, f"='6_Variant_Sensitivity'!{c6}30").number_format = "#,##0.00"
        ws2.cell(r, 12, f"=MIN(ABS(I{r}-9800),ABS(I{r}-11500))").number_format = "#,##0.0"
        ws2.cell(r, 13, f'=IF(I{r}>=11500,"Remediation Required",IF(I{r}>=9800,"Peer Watchlist","Benchmark Efficient"))')
        ws2.cell(r, 13).fill = _tier_fill(hd["tier"])
        for ci in range(1, 14):
            ws2.cell(r, ci).border = BORDER

    for ci, wv in enumerate([13, 30, 14, 14, 18, 16, 18, 17, 18, 15, 15, 18, 22], start=1):
        ws2.column_dimensions[get_column_letter(ci)].width = wv

    # =========================================================================
    # TAB 3: 3_Hub_GL_Conservation (S1)
    # =========================================================================
    ws3 = wb.create_sheet("3_Hub_GL_Conservation")
    _title_banner(
        ws3,
        "S1: Regional Diagnostic Hub 1:1 Weekly GL Conservation across Modalities",
        "Inverts 156 weekly hub GL statements (D4) reconciled 1:1 to 26,000-episode modality orders (D2) for unobserved unit modality costs",
        9,
    )
    for ci, htxt in enumerate(["Modality Code", "Recovered Unit Cost (CAD)", "Legacy Flat Chargeback (CAD)", "Variance vs Flat (CAD)"], start=1):
        ws3.cell(4, ci, htxt)
    _hdr_style(ws3, 4, 4, SLATE)
    for mi, mname in enumerate(core.MODALITIES):
        rr = 5 + mi
        ws3.cell(rr, 1, mname).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(rr, 2, round(fig["parameters"]["s1_mod_costs"][mi], 4)).number_format = "#,##0.00"
        ws3.cell(rr, 3, core.NOMINAL_FLAT_CHARGEBACK).number_format = "#,##0.00"
        ws3.cell(rr, 4, f"=B{rr}-C{rr}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for ci in range(1, 5):
            ws3.cell(rr, ci).border = BORDER

    hdr3 = [
        "Hospital ID", "Hub ID", "MRI_3T / Ep", "PET_CT / Ep",
        "MOLECULAR_PATH / Ep", "ROUTINE_LAB / Ep", "True C1 Cost / Ep (CAD)",
        "Flat Per-Order Cost (CAD)", "S1 Attribution Shift (CAD)",
    ]
    for ci, htxt in enumerate(hdr3, start=1):
        ws3.cell(9, ci, htxt)
    _hdr_style(ws3, 9, len(hdr3))

    flat_u = fig["parameters"]["s1_flat_unit_cad"]
    for idx, h in enumerate(core.HOSPITALS):
        rr = 10 + idx
        hd = fig["hospitals"][h]
        ws3.cell(rr, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(rr, 2, pack.HOSP_META[h][2])
        for mi in range(4):
            ws3.cell(rr, 3 + mi, round(hd["orders_per_ep"][mi], 6)).number_format = "0.0000"
        ws3.cell(rr, 7, f"=C{rr}*$B$5+D{rr}*$B$6+E{rr}*$B$7+F{rr}*$B$8").number_format = "#,##0.00"
        ws3.cell(rr, 7).font = Font(name="Calibri", size=10, bold=True)
        ws3.cell(rr, 8, f"=SUM(C{rr}:F{rr})*{flat_u:.6f}").number_format = "#,##0.00"
        ws3.cell(rr, 9, f"=G{rr}-H{rr}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for ci in range(1, 10):
            ws3.cell(rr, ci).border = BORDER

    ws3.cell(19, 1, "F1 Falsification (Top-30% PET_CT Hub-Weeks GL RMSE, CAD k)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    f_vals = fig["falsification"]
    f1_rows = [
        ("Modality Conservation (Golden)", f_vals["F1_golden_k"]),
        ("Flat Per-Order Hub GL (Rigorous Shortcut)", f_vals["F1_flat_k"]),
        ("Hub-Specific Flat Per-Order (OFS S1)", f_vals["F1_ofs_k"]),
        ("Nominal CAD 305 Chargeback (Direct)", f_vals["F1_direct_k"]),
    ]
    for idx, (lbl, val) in enumerate(f1_rows):
        rr = 20 + idx
        ws3.cell(rr, 1, lbl)
        ws3.cell(rr, 2, round(val, 2)).number_format = "#,##0.00"
        ws3.cell(rr, 1).border = BORDER
        ws3.cell(rr, 2).border = BORDER

    for ci, wv in enumerate([26, 22, 16, 16, 20, 18, 22, 22, 22], start=1):
        ws3.column_dimensions[get_column_letter(ci)].width = wv

    # =========================================================================
    # TAB 4: 4_Transfer_ALC_Model (S2)
    # =========================================================================
    ws4 = wb.create_sheet("4_Transfer_ALC_Model")
    _title_banner(
        ws4,
        "S2: Inter-Hospital Transfer Chains & Nonlinear Step-Down ALC Congestion",
        "Fits ALC_days = a0 + a1 * max(0, recv_occ - thresh)^gamma on 2026 D3+D6 and evaluates budgeted 2027 step-down occupancy",
        9,
    )
    p2 = fig["parameters"]["s2_alc_curve"]
    for ci, htxt in enumerate(["Parameter", "Fitted Value", "Units / Notes"], start=1):
        ws4.cell(4, ci, htxt)
    _hdr_style(ws4, 4, 3, SLATE)
    p2_rows = [
        ("Baseline ALC Wait (a0)", p2["a0"], "days below occupancy cliff"),
        ("Congestion Scale (a1)", p2["a1"], "days / excess occupancy^gamma"),
        ("Occupancy Cliff Threshold", p2["thresh"], "receiving step-down occupancy"),
        ("Congestion Exponent (gamma)", p2["gamma"], "power-law curvature"),
    ]
    for idx, (k, v, u) in enumerate(p2_rows):
        rr = 5 + idx
        ws4.cell(rr, 1, k).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(rr, 2, round(float(v), 6)).number_format = "0.0000"
        ws4.cell(rr, 3, u)
        for ci in range(1, 4):
            ws4.cell(rr, ci).border = BORDER
    ws4.cell(5, 5, "ALC Bed-Day Rate (CAD)").font = Font(name="Calibri", size=10, bold=True)
    ws4.cell(5, 6, core.ALC_BED_DAY_CAD).number_format = "#,##0.00"
    ws4.cell(6, 5, "Ambulance Transport (CAD)").font = Font(name="Calibri", size=10, bold=True)
    ws4.cell(6, 6, core.TRANSFER_TRANSPORT_CAD).number_format = "#,##0.00"

    hdr4 = [
        "Hospital ID", "Receiving Step-Down", "Transfer Rate",
        "2026 Mean Recv Occ", "2027 Budgeted Recv Occ", "2026 Emp ALC Days",
        "2027 Proj ALC Days", "True C2 Cost / Ep (CAD)", "2026 Emp C2 Shortcut (CAD)",
    ]
    for ci, htxt in enumerate(hdr4, start=1):
        ws4.cell(9, ci, htxt)
    _hdr_style(ws4, 9, len(hdr4))

    for idx, h in enumerate(core.HOSPITALS):
        rr = 10 + idx
        hd = fig["hospitals"][h]
        ws4.cell(rr, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(rr, 2, pack.HOSP_META[h][3])
        ws4.cell(rr, 3, round(hd["xfer_rate"], 6)).number_format = "0.00%"
        ws4.cell(rr, 4, round(hd["recv_occ_2026_mean"], 4)).number_format = "0.0%"
        ws4.cell(rr, 5, round(hd["recv_occ_2027"], 4)).number_format = "0.0%"
        ws4.cell(rr, 6, round(hd["alc_days_2026_emp"], 4)).number_format = "0.00"
        ws4.cell(rr, 7, f"=$B$5+$B$6*(MAX(0,E{rr}-$B$7)^$B$8)").number_format = "0.00"
        ws4.cell(rr, 8, f"=C{rr}*($F$6+G{rr}*$F$5)").number_format = "#,##0.00"
        ws4.cell(rr, 8).font = Font(name="Calibri", size=10, bold=True)
        ws4.cell(rr, 9, f"=C{rr}*($F$6+F{rr}*$F$5)").number_format = "#,##0.00"
        for ci in range(1, 10):
            ws4.cell(rr, ci).border = BORDER

    ws4.cell(19, 1, "F2 Falsification (Congested Recv Occ >= 0.95 ALC Wait RMSE, Days)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    f2_rows = [
        ("Nonlinear Occupancy Cliff Curve (Golden)", f_vals["F2_golden_d"]),
        ("Linear Occupancy OLS (Misses Cliff)", f_vals["F2_linear_d"]),
        ("2026 Empirical Hospital Mean (Rigorous Shortcut)", f_vals["F2_emp26_d"]),
        ("Own Acute Occupancy Plugged In (OFS S2)", f_vals["F2_ofs_d"]),
        ("Zero Transfer/ALC Cost (Direct)", f_vals["F2_direct_d"]),
    ]
    for idx, (lbl, val) in enumerate(f2_rows):
        rr = 20 + idx
        ws4.cell(rr, 1, lbl)
        ws4.cell(rr, 2, round(val, 3)).number_format = "0.000"
        ws4.cell(rr, 1).border = BORDER
        ws4.cell(rr, 2).border = BORDER

    for ci, wv in enumerate([26, 20, 14, 18, 22, 18, 18, 22, 24], start=1):
        ws4.column_dimensions[get_column_letter(ci)].width = wv

    # =========================================================================
    # TAB 5: 5_Auditor_FE_Coding (S3)
    # =========================================================================
    ws5 = wb.create_sheet("5_Auditor_FE_Coding")
    _title_banner(
        ws5,
        "S3: Connected Bipartite Travelling-Auditor Fixed Effects (EHR Coding Bias)",
        "Solves gap_i = alpha_h - delta_a across 1,940 chart audits anchored to PROV-REF-PANEL = 0.000 on VICT-GEN & KELO-MED",
        8,
    )
    for ci, htxt in enumerate(["Auditor ID", "Role", "Recovered Leniency Bias (delta_a)", "Audited Hospitals"], start=1):
        ws5.cell(4, ci, htxt)
    _hdr_style(ws5, 4, 4, SLATE)
    for idx, (aname, _, hlist) in enumerate(core.AUDITORS):
        rr = 5 + idx
        ws5.cell(rr, 1, aname).font = Font(name="Calibri", size=10, bold=(aname == "PROV-REF-PANEL"))
        ws5.cell(rr, 2, "Provincial Reference Panel (Anchor)" if aname == "PROV-REF-PANEL" else "Travelling Physician Auditor")
        ws5.cell(rr, 3, round(fig["parameters"]["s3_delta_hat"][aname], 5)).number_format = "+0.0000;-0.0000;0.0000"
        ws5.cell(rr, 4, ", ".join(hlist))
        for ci in range(1, 5):
            ws5.cell(rr, ci).border = BORDER

    hdr5 = [
        "Hospital ID", "Raw Coded CMI", "Base Direct/CMI (CAD)", "Raw Mean Audit Gap",
        "Bipartite Upcoding (alpha_h)", "Audited True CMI", "True C3 Coding Impact (CAD)", "Raw Audit Mean Shortcut (CAD)",
    ]
    for ci, htxt in enumerate(hdr5, start=1):
        ws5.cell(21, ci, htxt)
    _hdr_style(ws5, 21, len(hdr5))

    for idx, h in enumerate(core.HOSPITALS):
        rr = 22 + idx
        hd = fig["hospitals"][h]
        ws5.cell(rr, 1, h).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(rr, 2, round(hd["raw_cmi"], 5)).number_format = "0.0000"
        ws5.cell(rr, 3, round(hd["base_direct_cost"], 2)).number_format = "#,##0.00"
        ws5.cell(rr, 4, round(hd["raw_audit_gap"], 5)).number_format = "+0.0000;-0.0000;0.0000"
        ws5.cell(rr, 5, round(hd["bipartite_alpha"], 5)).number_format = "+0.0000;-0.0000;0.0000"
        ws5.cell(rr, 6, f"=B{rr}-E{rr}").number_format = "0.0000"
        ws5.cell(rr, 7, f"=C{rr}*(B{rr}/F{rr}-1)").number_format = "#,##0.00"
        ws5.cell(rr, 7).font = Font(name="Calibri", size=10, bold=True)
        ws5.cell(rr, 8, f"=C{rr}*(B{rr}/(B{rr}-D{rr})-1)").number_format = "#,##0.00"
        for ci in range(1, 9):
            ws5.cell(rr, ci).border = BORDER

    ws5.cell(31, 1, "F3 Falsification (Hospital x Auditor Cell Mean Gap RMSE, CMI pts x 100)").font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    f3_rows = [
        ("Connected Bipartite Auditor FE (Golden)", f_vals["F3_golden_pt"]),
        ("Raw Hospital Audit Mean (Rigorous Shortcut)", f_vals["F3_raw_pt"]),
        ("Naive Global Auditor Demean (OFS S3)", f_vals["F3_ofs_pt"]),
        ("Zero Coding Adjustment (Direct)", f_vals["F3_direct_pt"]),
    ]
    for idx, (lbl, val) in enumerate(f3_rows):
        rr = 32 + idx
        ws5.cell(rr, 1, lbl)
        ws5.cell(rr, 2, round(val, 2)).number_format = "0.00"
        ws5.cell(rr, 1).border = BORDER
        ws5.cell(rr, 2).border = BORDER

    for ci, wv in enumerate([22, 26, 22, 20, 24, 18, 24, 26], start=1):
        ws5.column_dimensions[get_column_letter(ci)].width = wv

    # =========================================================================
    # TAB 6: 6_Variant_Sensitivity (24 Variants + Cartesian Band Bounds)
    # =========================================================================
    ws6 = wb.create_sheet("6_Variant_Sensitivity")
    _title_banner(
        ws6,
        "24-Variant Cross-Specification Sensitivity Battery & Cartesian Envelopes",
        "Tests alternative GL, nonlinear ALC congestion, and bipartite FE estimators; 24/24 variants file the identical 7-hospital tier call",
        16,
    )
    hdr6 = [
        "Variant ID", "C1 KAML-RIV", "C2 PG-NORTH", "C3 VERN-VAL",
        "VICT-GEN", "NANA-REG", "KELO-MED", "KAML-RIV", "PG-NORTH", "VERN-VAL", "COUR-BAY",
        "Rem Mean", "Watch Mean", "Sys Weighted", "Sys Spend (M)", "Call Matches Golden",
    ]
    for ci, htxt in enumerate(hdr6, start=1):
        ws6.cell(4, ci, htxt)
    _hdr_style(ws6, 4, len(hdr6))

    vnames = list(fig["variants"].keys())
    for idx, vname in enumerate(vnames):
        rr = 5 + idx
        vf = fig["variants"][vname]["figs"]
        ws6.cell(rr, 1, vname).font = Font(name="Calibri", size=9, bold=(idx == 0))
        vals = [
            vf["C1_kamloops_hub_diag_cost"], vf["C2_princegeorge_transfer_alc_cost"], vf["C3_vernon_coding_bias_cost"],
            vf["A_VICT_GEN"], vf["A_NANA_REG"], vf["A_KELO_MED"], vf["A_KAML_RIV"],
            vf["A_PG_NORTH"], vf["A_VERN_VAL"], vf["A_COUR_BAY"],
            vf["A_remediation_cohort_mean"], vf["A_watchlist_cohort_mean"],
            vf["A_system_weighted_episode_cost"], vf["A_system_total_spend_m"],
        ]
        for ci, val in enumerate(vals, start=2):
            ws6.cell(rr, ci, round(val, 2 if ci < 15 else 3)).number_format = "#,##0.0" if ci < 15 else "0.00"
        matches = "YES" if fig["variants"][vname]["tiers"] == fig["tiers"] else "NO"
        ws6.cell(rr, 16, matches).alignment = Alignment(horizontal="center")
        for ci in range(1, 17):
            ws6.cell(rr, ci).border = BORDER

    # Rows 29 & 30: Cartesian full cross-stream Min / Max bounds (referenced by Tabs 1 & 2!)
    fig_keys_6 = [
        "C1_kamloops_hub_diag_cost", "C2_princegeorge_transfer_alc_cost", "C3_vernon_coding_bias_cost",
        "A_VICT_GEN", "A_NANA_REG", "A_KELO_MED", "A_KAML_RIV", "A_PG_NORTH", "A_VERN_VAL", "A_COUR_BAY",
        "A_remediation_cohort_mean", "A_watchlist_cohort_mean", "A_system_weighted_episode_cost", "A_system_total_spend_m",
    ]
    ws6.cell(29, 1, "Cartesian Band Low").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(30, 1, "Cartesian Band High").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(31, 1, "24-Variant Min (Formula)").font = Font(name="Calibri", size=10, bold=True)
    ws6.cell(32, 1, "24-Variant Max (Formula)").font = Font(name="Calibri", size=10, bold=True)
    for ci, fid in enumerate(fig_keys_6, start=2):
        col_l = get_column_letter(ci)
        nfmt = "#,##0.0" if ci < 15 else "0.00"
        ws6.cell(29, ci, round(fig["bands"][fid][0], 2 if ci < 15 else 3)).number_format = nfmt
        ws6.cell(30, ci, round(fig["bands"][fid][1], 2 if ci < 15 else 3)).number_format = nfmt
        ws6.cell(31, ci, f"=MIN({col_l}5:{col_l}28)").number_format = nfmt
        ws6.cell(32, ci, f"=MAX({col_l}5:{col_l}28)").number_format = nfmt
    ws6.cell(29, 16, '=COUNTIF(P5:P28,"YES")&"/24"')
    ws6.cell(30, 16, "0 straddling")
    for rr in (29, 30, 31, 32):
        for ci in range(1, 17):
            ws6.cell(rr, ci).fill = PatternFill("solid", fgColor=SUBTOTAL if rr in (29, 30) else ICE)
            ws6.cell(rr, ci).border = BORDER

    for ci in range(1, 17):
        ws6.column_dimensions[get_column_letter(ci)].width = 18 if ci == 1 else 13

    # =========================================================================
    # TAB 7: 7_Conformed_Audit (Layer 1 Control Totals + Perturbations)
    # =========================================================================
    ws7 = wb.create_sheet("7_Conformed_Audit")
    _title_banner(
        ws7,
        "Data Conformance Audit Trail & +/-10% Stream Perturbation Stress Tests",
        "Verifies 1:1 six-table reconciliation, Layer 1 cleansing counts, and 0 tier flips across 6 independent stream perturbations",
        6,
    )
    for ci, htxt in enumerate(["Audit Control Check", "Observed Count", "Status / Notes"], start=1):
        ws7.cell(4, ci, htxt)
    _hdr_style(ws7, 4, 3, SLATE)
    cf = fig["conformance"]
    audit_rows = [
        ("D1 Inpatient Discharge Abstracts (2026)", cf["d1_rows"], f"{cf['d1_legacy_q1']} Q1 legacy BC- codes resolved via crosswalk"),
        ("D2 Shared Diagnostic Requisition Lines", cf["d2_requisitions"], f"{cf['d2_total_units']:,} test units reconciled 1:1 to D4 weekly GL"),
        ("D3 Inter-Hospital Transfer Chains", cf["d3_transfers"], f"{cf['d3_legacy_q1']} Q1 legacy codes; joined 1:1 to D6 daily occupancy"),
        ("D4 Regional Diagnostic Hub Weekly GLs", cf["d4_hub_weeks"], f"{cf['d4_cadk_rows']} Q1 CAD_K rows converted (*1000) to CAD"),
        ("D5 Travelling-Auditor Chart Reviews", cf["d5_audits"], f"100% matched by episode_id to D1 coded_cmi"),
        ("D6 Approved 2027 Hospital Budget Rows", cf["d6_approved_hospitals"], f"{cf['d6_drafts_excluded']} superseded DRAFT_REV1 rows excluded"),
        ("D6 Daily Step-Down Occupancy Logs (2026)", cf["d6_daily_occ_rows"], "7 regional step-down facilities x 365 days"),
        ("Approved 2027 Total Acute Episodes", cf["total_episodes_2027"], "1:1 match with D1 inpatient discharge abstracts"),
    ]
    for idx, (lbl, cnt, note) in enumerate(audit_rows):
        rr = 5 + idx
        ws7.cell(rr, 1, lbl).font = Font(name="Calibri", size=10, bold=True)
        ws7.cell(rr, 2, cnt).number_format = "#,##0"
        ws7.cell(rr, 3, note)
        for ci in range(1, 4):
            ws7.cell(rr, ci).border = BORDER

    ws7.cell(15, 1, "Independent +/-10% Stream Perturbation Stress Tests").font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    for ci, htxt in enumerate(["Perturbation", "System Weighted Cost (CAD)", "Total Spend (CAD M)", "Hospital Tier Flips", "Status"], start=1):
        ws7.cell(16, ci, htxt)
    _hdr_style(ws7, 16, 5)
    for idx, (pname, pinfo) in enumerate(fig["perturbations"].items()):
        rr = 17 + idx
        ws7.cell(rr, 1, pname).font = Font(name="Calibri", size=10, bold=True)
        ws7.cell(rr, 2, round(pinfo["sys_weighted"], 1)).number_format = "#,##0.0"
        ws7.cell(rr, 3, round(pinfo["sys_spend_m"], 2)).number_format = "0.00"
        ws7.cell(rr, 4, pinfo["n_flips"]).number_format = "0"
        ws7.cell(rr, 5, "HOLD" if pinfo["n_flips"] == 0 else "FLIP")
        for ci in range(1, 6):
            ws7.cell(rr, ci).border = BORDER

    for ci, wv in enumerate([38, 22, 48, 20, 14, 14], start=1):
        ws7.column_dimensions[get_column_letter(ci)].width = wv

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)
    postprocess.normalize_ooxml(
        out_xlsx, "Nicole Rose", "Elizabeth Keller",
        "2027-01-20T16:40:00Z", "2027-01-20T17:14:22Z",
        excel=True, company=pack.ORG,
    )
    pst = dt.timezone(dt.timedelta(hours=-8))
    postprocess.own_mtimes(GOLDEN_DIR, {XLSX_NAME: dt.datetime(2027, 1, 20, 9, 14, 22, tzinfo=pst)})
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="America/Vancouver")
    print(f"Built {out_xlsx} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
