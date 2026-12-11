#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 10): Build both golden deliverables in task6/golden/
strictly from task6/generator/figures.json:
  1. caa_2027_reserve_allocation.csv
  2. caa_2027_biosecurity_reserve_model.xlsx (live Excel formulas, deep fjord teal palette,
     embedded stacked bar chart, shared strings, normalized via postprocess.py)

Zero em dashes. Deterministic byte-identical rebuilds.
"""
import csv
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402
import world as WD  # noqa: E402

ZONES = WD.ZONES

# Deep Patagonian fjord teal corporate palette (golden-realism compliant, zero stock openpyxl blue)
TEAL = "0F4C5C"
SLATE_SUB = "E2ECEE"
ZEBRA = "F5F9FA"
TOT_BG = "DCE8EB"
INT_BG = "FDE8E8"
INT_FG = "9B1C1C"
ENH_BG = "FEF3C7"
ENH_FG = "92400E"
STD_BG = "DEF7EC"
STD_FG = "03543F"
BORDER_C = "B8C9CE"
DARK_C = "1B2A30"
MUTED_C = "4A6068"

F_TITLE = Font(name="Calibri", size=14, bold=True, color=TEAL)
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=DARK_C)
F_SUB = Font(name="Calibri", size=10, italic=True, color=MUTED_C)
F_SEC = Font(name="Calibri", size=11, bold=True, color=TEAL)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_DATA = Font(name="Calibri", size=10, color=DARK_C)
F_BOLD = Font(name="Calibri", size=10, bold=True, color=DARK_C)
F_INT = Font(name="Calibri", size=10, bold=True, color=INT_FG)
F_ENH = Font(name="Calibri", size=10, bold=True, color=ENH_FG)
F_STD = Font(name="Calibri", size=10, bold=True, color=STD_FG)
F_NOTE = Font(name="Calibri", size=9.5, color=MUTED_C)

FILL_HDR = PatternFill("solid", fgColor=TEAL)
FILL_SUB = PatternFill("solid", fgColor=SLATE_SUB)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_TOT = PatternFill("solid", fgColor=TOT_BG)
FILL_INT = PatternFill("solid", fgColor=INT_BG)
FILL_ENH = PatternFill("solid", fgColor=ENH_BG)
FILL_STD = PatternFill("solid", fgColor=STD_BG)

THIN_SIDE = Side(style="thin", color=BORDER_C)
MED_TEAL = Side(style="medium", color=TEAL)
DOUBLE_BOT = Side(style="double", color=TEAL)

B_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
B_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_TEAL, bottom=MED_TEAL)
B_TOT = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_BOT)

AL_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_RIGHT = Alignment(horizontal="right", vertical="center")
AL_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def call_sentence():
    return (
        "Appropriate USD 15.2 million in 2027 statutory biosecurity reserve funding under CAA-BIO-2027, "
        "assigning Standard Tier to CAL-01 and CIS-06, Enhanced Tier to ANC-02, QUE-03, and MEL-05, "
        "and Intensive Tier to CHA-04 and AYS-07, rejecting the standard unadjusted allocation that "
        "mis-tiers four zones and the day-aggregated alternative that mis-tiers three zones."
    )


def style_header_row(ws, row_idx, headers):
    ws.row_dimensions[row_idx].height = 28
    for c_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=row_idx, column=c_idx, value=h)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.border = B_HDR
        cell.alignment = AL_CENTER


def set_col_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def setup_sheet(ws, title, subtitle, freeze="A8"):
    ws.views.sheetView[0].showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws["A1"] = title
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 24
    ws["A2"] = subtitle
    ws["A2"].font = F_SUB
    ws.row_dimensions[2].height = 20
    if freeze:
        ws.freeze_panes = freeze


def write_table(ws, start_row, headers, rows, fmts=None, aligns=None, total_last=False):
    style_header_row(ws, start_row, headers)
    for r_off, row in enumerate(rows, 1):
        r_idx = start_row + r_off
        is_tot = total_last and (r_off == len(rows))
        ws.row_dimensions[r_idx].height = 20
        for c_idx, val in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = F_BOLD if is_tot else F_DATA
            cell.border = B_TOT if is_tot else B_CELL
            if is_tot:
                cell.fill = FILL_TOT
            elif r_off % 2 == 0:
                cell.fill = FILL_ZEBRA
            if fmts and c_idx - 1 < len(fmts) and fmts[c_idx - 1]:
                cell.number_format = fmts[c_idx - 1]
            if aligns and c_idx - 1 < len(aligns) and aligns[c_idx - 1]:
                cell.alignment = aligns[c_idx - 1]
            else:
                cell.alignment = AL_LEFT if c_idx == 1 else AL_RIGHT
    return start_row + len(rows) + 2


def write_golden_csv(fig, out_path):
    Z = fig["zones"]
    header = [
        "zone_code",
        "zone_name",
        "s1_pcr_prevalence_pct",
        "s2_bioaudit_reject_per_1k",
        "s3_postclosure_mortality_pct",
        "burden_s1_usd",
        "burden_s2_usd",
        "burden_s3_usd",
        "total_burden_usd_per_cage",
        "reserve_tier",
        "reserve_allocation_usd_m",
    ]
    rows = []
    tot_alloc = 0.0
    for g in ZONES:
        z = Z[g]
        b1 = round(fig["cost_s1_per_pct"] * z["s1_golden"], 2)
        b2 = round(fig["cost_s2_per_1k"] * z["s2_golden"], 2)
        b3 = round(fig["cost_s3_per_pct"] * z["s3_golden"], 2)
        # Keep exact golden total_burden_usd from figures.json (computed unrounded before 2dp rounding)
        bt = z["total_burden_usd"]
        tot_alloc += z["reserve_alloc_usd_m"]
        rows.append([
            g,
            z["zone_name"],
            f"{z['s1_golden']:.2f}",
            f"{z['s2_golden']:.2f}",
            f"{z['s3_golden']:.2f}",
            f"{z['burden_s1_usd']:.2f}",
            f"{z['burden_s2_usd']:.2f}",
            f"{z['burden_s3_usd']:.2f}",
            f"{bt:.2f}",
            z["reserve_tier"],
            f"{z['reserve_alloc_usd_m']:.1f}",
        ])
    rows.append([
        "CONSORTIUM_TOTAL",
        "All Seven Zones",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "TOTAL",
        f"{tot_alloc:.1f}",
    ])
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def build_workbook(fig):
    wb = Workbook()
    Z = fig["zones"]
    C = fig["cleaning"]
    S1M = fig["s1_model"]
    S2M = fig["s2_model"]
    S3M = fig["s3_model"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    B = fig["bands"]

    # ================================================================== Sheet 1: Executive_Summary
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    setup_sheet(
        ws1,
        "Consorcio Acuicola Austral S.A. | 2027 Statutory Biosecurity Reserve Allocation (CAA-BIO-2027)",
        call_sentence(),
        freeze="A9",
    )
    ws1["A2"].font = F_CALL
    ws1.row_dimensions[2].height = 30
    ws1.merge_cells("A2:M2")
    ws1["A2"].alignment = AL_LEFT

    # Statutory parameter block (rows 4-6; referenced live by Executive_Summary formulas)
    params = [
        ("A4", "S1 Weight (USD / %)", "B4", float(fig["cost_s1_per_pct"]), "0.0"),
        ("D4", "S2 Weight (USD / 1k)", "E4", float(fig["cost_s2_per_1k"]), "0.0"),
        ("G4", "S3 Weight (USD / %)", "H4", float(fig["cost_s3_per_pct"]), "0.0"),
        ("J4", "As-Of Date", "K4", fig["as_of"], "@"),
        ("A5", "Standard Cut (< USD)", "B5", float(fig["tier_low_usd"]), "0.00"),
        ("D5", "Intensive Cut (>= USD)", "E5", float(fig["tier_high_usd"]), "0.00"),
        ("G5", "Standard / Enhanced / Intensive (USD M)", "H5", float(fig["alloc_standard_m"]), "0.0"),
        ("I5", None, "I5", float(fig["alloc_enhanced_m"]), "0.0"),
        ("J5", None, "J5", float(fig["alloc_intensive_m"]), "0.0"),
    ]
    for lbl_c, lbl, val_c, val, nf in params:
        if lbl is not None:
            ws1[lbl_c] = lbl
            ws1[lbl_c].font = F_BOLD
        ws1[val_c] = val
        ws1[val_c].font = F_BOLD
        ws1[val_c].fill = FILL_SUB
        ws1[val_c].border = B_CELL
        ws1[val_c].alignment = AL_CENTER
        if nf != "@":
            ws1[val_c].number_format = nf

    ws1["A7"] = "2027 Statutory Biosecurity Reserve Allocation by Production Zone (Formula-Driven)"
    ws1["A7"].font = F_SEC

    exec_headers = [
        "Zone",
        "Fjord Name",
        "2027 Cages",
        "S1 PCR Prev. (%)",
        "S2 Bio-Audit (/1k)",
        "S3 Stress Mort. (%)",
        "S1 Burden (USD)",
        "S2 Burden (USD)",
        "S3 Burden (USD)",
        "Total Burden (USD/cage)",
        "Assigned Tier",
        "Allocation (USD M)",
        "Margin to Nearest Cut (USD)",
    ]
    style_header_row(ws1, 8, exec_headers)

    for idx, g in enumerate(ZONES):
        r = 9 + idx
        s1_r = 12 + idx   # Row in Step1_Pathogen_Prevalence (rows 12..18, col H = projected S1)
        s2_r = 14 + idx   # Row in Step2_BioAudit_Rejects (rows 14..20, col G = projected S2)
        s3_r = 6 + idx    # Row in Step3_Stress_Mortality (rows 6..12, col J = projected S3)
        ws1.row_dimensions[r].height = 21

        vals = [
            g,
            Z[g]["zone_name"],
            int(Z[g]["cages_2027"]),
            f"=Step1_Pathogen_Prevalence!H{s1_r}",
            f"=Step2_BioAudit_Rejects!G{s2_r}",
            f"=Step3_Stress_Mortality!J{s3_r}",
            f"=$B$4*D{r}",
            f"=$E$4*E{r}",
            f"=$H$4*F{r}",
            f"=SUM(G{r}:I{r})",
            f'=IF(J{r}>=$E$5,"Intensive",IF(J{r}>=$B$5,"Enhanced","Standard"))',
            f'=IF(K{r}="Intensive",$J$5,IF(K{r}="Enhanced",$I$5,$H$5))',
            f"=MIN(ABS(J{r}-$B$5),ABS(J{r}-$E$5))",
        ]
        fmts = [None, None, "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", None, "0.0", "0.00"]
        aligns = [AL_CENTER, AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_CENTER, AL_RIGHT, AL_RIGHT]
        tier = Z[g]["reserve_tier"]
        for ci, (v, nf, al) in enumerate(zip(vals, fmts, aligns), 1):
            c = ws1.cell(row=r, column=ci, value=v)
            c.font = F_BOLD if ci in (1, 10, 12) else F_DATA
            c.border = B_CELL
            c.alignment = al
            if nf:
                c.number_format = nf
            if idx % 2 == 1:
                c.fill = FILL_ZEBRA
            if ci == 11:
                if tier == "Intensive":
                    c.fill, c.font = FILL_INT, F_INT
                elif tier == "Enhanced":
                    c.fill, c.font = FILL_ENH, F_ENH
                else:
                    c.fill, c.font = FILL_STD, F_STD

    # Consortium total row (row 16)
    r_tot = 16
    ws1.row_dimensions[r_tot].height = 22
    tot_vals = [
        "TOTAL", "All Seven Zones", "=SUM(C9:C15)",
        "=AVERAGE(D9:D15)", "=AVERAGE(E9:E15)", "=AVERAGE(F9:F15)",
        "=AVERAGE(G9:G15)", "=AVERAGE(H9:H15)", "=AVERAGE(I9:I15)",
        "=AVERAGE(J9:J15)",
        '=COUNTIF(K9:K15,"Standard")&"S / "&COUNTIF(K9:K15,"Enhanced")&"E / "&COUNTIF(K9:K15,"Intensive")&"I"',
        "=SUM(L9:L15)", "=MIN(M9:M15)",
    ]
    tot_fmts = [None, None, "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", None, "0.0", "0.00"]
    for ci, (v, nf) in enumerate(zip(tot_vals, tot_fmts), 1):
        c = ws1.cell(row=r_tot, column=ci, value=v)
        c.font = F_BOLD
        c.fill = FILL_TOT
        c.border = B_TOT
        c.alignment = AL_CENTER if ci in (1, 11) else (AL_LEFT if ci == 2 else AL_RIGHT)
        if nf:
            c.number_format = nf

    # Key audit callouts below table (rows 18-21)
    ws1["A18"] = "Robustness and Decision Support Summary"
    ws1["A18"].font = F_SEC
    notes1 = [
        f"Tier stability: 0 call flips across all {fig['cartesian_combos']:,} Cartesian combinations (12 valid estimators per step); worst Cartesian margin is USD {fig['worst_cartesian_margin']:.2f}/cage on {fig['worst_cartesian_zone']} ({fig['worst_cartesian_combo']}).",
        f"Thinnest absolute golden margin: {fig['thinnest_abs_margin_zone']} at USD {fig['thinnest_abs_margin_usd']:.2f}/cage; thinnest margin-to-spread ratio: {fig['nearest_margin_zone']} at {fig['nearest_margin_spread_ratio']:.2f}x (USD {fig['nearest_margin_usd']:.2f}/cage).",
        f"Rigorous standard shortcut (calibrated sentinel classifier + strain GLM + complete-case wellboat deletion) mis-tiers 4 of 7 zones at USD {fig['rigorous_alloc_m']:.1f}M; frontier joint (N_insp,d, R_d) day-HMM combination mis-tiers 3 zones at USD {fig['frontier_alloc_m']:.1f}M.",
        "Per CAA-BIO-2027 Sec 1.3, unrounded per-cage burdens govern tiering; Standard < USD 75.00 (USD 0.8M), Enhanced USD 75.00 to < USD 125.00 (USD 2.0M), Intensive >= USD 125.00 (USD 3.8M).",
    ]
    for i, txt in enumerate(notes1):
        ws1[f"A{19 + i}"] = txt
        ws1[f"A{19 + i}"].font = F_NOTE

    # Embedded stacked bar chart of per-cage burden components by zone
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "2027 Composite Reserve Burden per Stocked Cage by Zone (USD; Cuts at 75 and 125)"
    chart.y_axis.title = "USD per Stocked Cage"
    chart.x_axis.title = "Production Zone"
    data_ref = Reference(ws1, min_col=7, max_col=9, min_row=8, max_row=15)
    cats_ref = Reference(ws1, min_col=1, min_row=9, max_row=15)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 10.5
    series_colors = ["0F4C5C", "E36414", "5F0F40"]
    for s_obj, hex_c in zip(chart.series, series_colors):
        s_obj.graphicalProperties.solidFill = hex_c
    ws1.add_chart(chart, "A24")

    set_col_widths(ws1, [11, 13, 12, 14, 15, 15, 14, 14, 14, 18, 13, 15, 20])

    # ================================================================== Sheet 2: Step1_Pathogen_Prevalence
    ws2 = wb.create_sheet("Step1_Pathogen_Prevalence")
    setup_sheet(
        ws2,
        "Independent Step 1: 2027 Expected Subclinical qPCR-Positive Pathogen Prevalence (%)",
        "Conditional label-shift quantification (P(Z | D, C) invariant across sentinel stations and commercial zones) weighted to APPROVED_2027 hydrographic mixes.",
        freeze="A12",
    )
    ws2["A4"] = "Valdivia Reference Pathology Institute Sentinel Stations (2024-2026 Destructive qPCR Reference)"
    ws2["A4"].font = F_SEC
    sent_rows = [
        [r["station_id"], r["n_specimens"], r["pcr_positive_count"], r["pcr_positive_pct"]]
        for r in S1M["sentinel_summary"]
    ]
    sent_rows.append([
        "POOLED_SENTINEL",
        sum(r["n_specimens"] for r in S1M["sentinel_summary"]),
        sum(r["pcr_positive_count"] for r in S1M["sentinel_summary"]),
        S1M["pooled_prior_pct"],
    ])
    write_table(
        ws2, 5,
        ["Sentinel Station", "Specimens", "qPCR Positive", "Observed Prevalence (%)"],
        sent_rows,
        fmts=[None, "#,##0", "#,##0", "0.00"],
        aligns=[AL_CENTER, AL_RIGHT, AL_RIGHT, AL_RIGHT],
        total_last=True,
    )

    ws2["A10"] = "Per-Zone Conditional SLD-EM Prevalence by Hydrographic Regime and 2027 Projection (Live SUMPRODUCT)"
    ws2["A10"].font = F_SEC
    s1_headers = [
        "Zone",
        "Estuarine pi (%)", "Mixed pi (%)", "Oceanic pi (%)",
        "2027 Estuarine", "2027 Mixed", "2027 Oceanic",
        "2027 Golden S1 (%)",
        "Band Low (%)", "Band High (%)",
        "Calibrated P_ref(D|Z,C) (%)", "Uncond. SLD-EM (%)", "Raw Optical Cut (%)",
    ]
    style_header_row(ws2, 11, s1_headers)
    for idx, g in enumerate(ZONES):
        r = 12 + idx
        d = S1M["zone_detail"][g]
        ws2.row_dimensions[r].height = 20
        vals = [
            g,
            d["pi_c_sld_pct_raw"][0], d["pi_c_sld_pct_raw"][1], d["pi_c_sld_pct_raw"][2],
            d["plan_c_shares"][0], d["plan_c_shares"][1], d["plan_c_shares"][2],
            f"=SUMPRODUCT(B{r}:D{r},E{r}:G{r})",
            B["step1"][g][0], B["step1"][g][1],
            Z[g]["s1_rigorous"], Z[g]["s1_ofs"], Z[g]["s1_direct"],
        ]
        fmts = [None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.font = F_BOLD if ci in (1, 8) else F_DATA
            c.border = B_CELL
            c.alignment = AL_CENTER if ci == 1 else AL_RIGHT
            if nf:
                c.number_format = nf
            if idx % 2 == 1:
                c.fill = FILL_ZEBRA

    ws2["A21"] = (
        f"Diagnostic note: Pooled sentinel 5-fold CV for discriminative P_ref(D|Z,C) shows AUC = {S1M['cv_auc']:.3f} "
        f"and ECE = {S1M['cv_ece']:.4f}, yet leave-one-sentinel-station-out prevalence RMSE is {FAL['f1_loso_rigor_pct']:.2f}% "
        f"versus {FAL['f1_loso_gold_pct']:.2f}% for conditional label-shift SLD-EM."
    )
    ws2["A21"].font = F_NOTE
    set_col_widths(ws2, [14, 14, 13, 14, 14, 12, 13, 17, 13, 13, 22, 18, 17])

    # ================================================================== Sheet 3: Step2_BioAudit_Rejects
    ws3 = wb.create_sheet("Step2_BioAudit_Rejects")
    setup_sheet(
        ws3,
        "Independent Step 2: 2027 Expected Visual Bio-Audit Rejection Rate (per 1,000 Batches)",
        "Sequential-MAR lot-level Hajek IPW over pre-lot clean-check streak history (k_clear = 6) weighted to APPROVED_2027 stock-strain mixes.",
        freeze="A14",
    )
    ws3["A4"] = "Pooled 2024-2026 Sequential Clean-Check Streak Audit Behavior (All 7 Zones Combined)"
    ws3["A4"].font = F_SEC
    st_rows = [
        [r["streak"], r["total_batches"], r["inspected_batches"], r["rejected_batches"], r["pi_hat"], r["reject_rate_insp_per_1k"]]
        for r in S2M["streak_summary"]
    ]
    write_table(
        ws3, 5,
        ["Pre-Lot Clean Streak", "Total Batches", "Inspected Batches", "Rejected Batches", "Empirical Inspection Prob.", "Inspected Reject Rate (/1k)"],
        st_rows,
        fmts=[None, "#,##0", "#,##0", "#,##0", "0.0000", "0.00"],
        aligns=[AL_CENTER, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT],
    )

    ws3["A12"] = "Per-Zone Sequential-MAR Hajek IPW Rejection Rates and 2027 Approved Strain Mix Projection"
    ws3["A12"].font = F_SEC
    s2_headers = [
        "Zone",
        "Clean Batches", "Inspected",
        "IPW Atlantic (/1k)", "IPW Coho (/1k)", "2027 Coho Share",
        "2027 Golden S2 (/1k)",
        "Band Low (/1k)", "Band High (/1k)",
        "Strain GLM (/1k)", "Day-Level HMM (/1k)", "Day-Weighted NP (/1k)", "1-Step IPW (/1k)",
    ]
    style_header_row(ws3, 13, s2_headers)
    for idx, g in enumerate(ZONES):
        r = 14 + idx
        d = S2M["zone_detail"][g]
        ws3.row_dimensions[r].height = 20
        vals = [
            g, d["n_batches"], d["n_inspected"],
            d["ipw_atlantic_raw"], d["ipw_coho_raw"], d["plan_coho_share"],
            f"=(1-F{r})*D{r}+F{r}*E{r}",
            B["step2"][g][0], B["step2"][g][1],
            Z[g]["s2_rigorous"], Z[g]["s2_day_hmm"], Z[g]["s2_day_nonparam"], Z[g]["s2_ofs"],
        ]
        fmts = [None, "#,##0", "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws3.cell(row=r, column=ci, value=v)
            c.font = F_BOLD if ci in (1, 7) else F_DATA
            c.border = B_CELL
            c.alignment = AL_CENTER if ci == 1 else AL_RIGHT
            if nf:
                c.number_format = nf
            if idx % 2 == 1:
                c.fill = FILL_ZEBRA

    ws3["A23"] = (
        f"Within-day causal check (2026 calm-start reject days): inspection probability strictly before first reject is "
        f"{FAL['f2_pre_reject_pi']:.4f}, jumping {FAL['f2_jump_ratio']:.2f}x to {FAL['f2_post_reject_pi']:.4f} on the "
        "next six batches of the same day, refuting day-level exchangeable HMMs (1.00x)."
    )
    ws3["A23"].font = F_NOTE
    set_col_widths(ws3, [12, 14, 12, 16, 14, 15, 18, 14, 14, 15, 17, 18, 15])

    # ================================================================== Sheet 4: Step3_Stress_Mortality
    ws4 = wb.create_sheet("Step3_Stress_Mortality")
    setup_sheet(
        ws4,
        "Independent Step 3: 2027 Post-Closure Acute-Stress Mortality Probability (% per Alert Episode)",
        "Exact 0.1-day cause-specific Aalen-Johansen integration with expired EMERGENCY_WELLBOAT_DIVERSION right-censored at diversion time (h_W = 0 in 2027).",
        freeze="A6",
    )
    ws4["A4"] = "Per-Zone Terminal Resolution Audit, Covariate Balance p-Values, Cause-Specific Weibull Shapes, and 2027 Projection"
    ws4["A4"].font = F_SEC
    s3_headers = [
        "Zone", "Terminal Episodes", "Recovered", "Mortality Loss", "Diverted (W)",
        "Biomass KS p", "Depth KS p", "Year Chi2 p",
        "Weibull k_REC / k_LOSS",
        "2027 Golden S3 (%)",
        "Band Low (%)", "Band High (%)",
        "CC Deletion (%)", "2-Bin Split (%)", "Raw LOSS/All (%)",
    ]
    style_header_row(ws4, 5, s3_headers)
    for idx, g in enumerate(ZONES):
        r = 6 + idx
        d = S3M["zone_detail"][g]
        ws4.row_dimensions[r].height = 20
        vals = [
            g, d["n_episodes"], d["n_recovered"], d["n_mortality_loss"], d["n_wellboat_diverted"],
            d["biomass_ks_p"], d["depth_ks_p"], d["year_chi2_p"],
            f"{d['weibull_k_rec']:.2f} / {d['weibull_k_loss']:.2f}",
            Z[g]["s3_golden_raw"],
            B["step3"][g][0], B["step3"][g][1],
            Z[g]["s3_rigorous"], Z[g]["s3_ofs"], Z[g]["s3_direct"],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "#,##0", "0.000", "0.000", "0.000", None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.font = F_BOLD if ci in (1, 10) else F_DATA
            c.border = B_CELL
            c.alignment = AL_CENTER if ci in (1, 9) else AL_RIGHT
            if nf:
                c.number_format = nf
            if idx % 2 == 1:
                c.fill = FILL_ZEBRA

    ws4["A15"] = (
        f"Covariate balance audit: across all {fig['n_balance_tests']} zone-level tests (biomass KS, depth KS, year chi-square), "
        f"the minimum p-value is {fig['min_balance_p']:.3f}, confirming diversion is independent of baseline covariates while "
        "opposite-signed non-proportional Weibull shapes reverse deletion bias between Late-Loss (QUE-03, CAL-01, AYS-07) and Early-Loss (MEL-05, ANC-02, CHA-04) zones."
    )
    ws4["A15"].font = F_NOTE
    set_col_widths(ws4, [11, 15, 11, 13, 12, 12, 11, 11, 20, 16, 13, 13, 14, 14, 15])

    # ================================================================== Sheet 5: Verification_2026
    ws5 = wb.create_sheet("Verification_2026")
    setup_sheet(
        ws5,
        "Held-Out 2026 Native-Unit Verification Suite (2024-2025 Fit Scored Strictly on 2026 Observable Data)",
        "Falsification tests scoring observable 2026 native quantities without observing commercial qPCR labels, uninspected batches, or 2027 post-closure exits.",
        freeze="A6",
    )
    ver_rows = [
        ["F1a: Leave-One-Sentinel-Station-Out Prevalence RMSE (%)", FAL["f1_loso_gold_pct"], FAL["f1_loso_rigor_pct"], FAL["f1_loso_direct_pct"], "n/a", "Conditional SLD-EM beats discriminative P_ref(D|Z,C) by 5.4x"],
        ["F1b: 2026 Commercial Unlabeled E[z1 | zone, C] Cell RMSE", FAL["f1_z2026_gold"], FAL["f1_z2026_rigor"], FAL["f1_z2026_direct"], FAL["f1_z2026_ofs"], "Conditional SLD-EM beats discriminative 2.75x and uncond. SLD 25x"],
        ["F2a: 2026 Clean-Streak 0..6+ Propensity/Reject RMSE", FAL["f2_streak_gold"], FAL["f2_streak_rigor"], FAL["f2_streak_hmm"], FAL["f2_streak_ofs"], "Sequential IPW beats strain GLM 4.70x and day-level HMM 2.96x"],
        ["F2b: 2026 Same-Day Pre- vs Post-First-Reject Jump Ratio", FAL["f2_jump_ratio"], 1.00, 1.00, "n/a", f"Empirical jump {FAL['f2_pre_reject_pi']:.4f} -> {FAL['f2_post_reject_pi']:.4f} refutes day-level exchangeability (1.00x)"],
        ["F3: 2026 Duration-Quartile Conditional Mortality RMSE (%)", FAL["f3_q2026_gold_pct"], FAL["f3_q2026_rigor_pct"], FAL["f3_q2026_direct_pct"], FAL["f3_q2026_ofs_pct"], "Non-proportional cause-specific hazards beat deletion 8.06x"],
        ["Composite Normalized Error Ratio (F1b, F2a, F3)", FAL["composite_gold"], FAL["composite_rigor"], FAL["composite_frontier"], FAL["composite_ofs"], f"Golden 1.00 vs Frontier Combined {FAL['composite_frontier']:.2f}, Rigorous {FAL['composite_rigor']:.2f}, Direct {FAL['composite_direct']:.2f}"],
    ]
    write_table(
        ws5, 5,
        ["Verification Metric", "Golden", "Rigorous Standard", "Direct / Day-HMM*", "1-Step Shortcut (OFS)", "Interpretation"],
        ver_rows,
        fmts=[None, "0.0000", "0.0000", "0.0000", "0.0000", None],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_LEFT],
        total_last=True,
    )
    ws5["A13"] = "*Column 4 shows Direct for F1a/F1b/F3, Day-Level Binomial HMM for F2a/F2b, and Frontier Combined (P_ref + Day-HMM + CC-del) on the Composite row."
    ws5["A13"].font = F_NOTE
    set_col_widths(ws5, [48, 12, 16, 18, 20, 56])

    # ================================================================== Sheet 6: Sensitivity_and_Rivals
    ws6 = wb.create_sheet("Sensitivity_and_Rivals")
    setup_sheet(
        ws6,
        "Zone Tier Sensitivity Across 12 Valid Modeling Variants per Step (1,728 Cartesian Crosses)",
        "Zero tier flips across all 1,728 valid modeling combinations; every zone stays strictly inside its statutory reserve tier.",
        freeze="A6",
    )
    ws6["A4"] = "1,728-Cross Cartesian Burden Span and Tier Stability by Zone"
    ws6["A4"].font = F_SEC
    sens_rows = [
        [
            g, Z[g]["zone_name"], Z[g]["total_burden_usd"],
            Z[g]["cartesian_min_usd"], Z[g]["cartesian_max_usd"],
            Z[g]["family_spread_usd"], Z[g]["margin_usd"], Z[g]["margin_spread_ratio"],
            Z[g]["reserve_tier"], "0 / 1,728 flips",
        ]
        for g in ZONES
    ]
    next_r = write_table(
        ws6, 5,
        ["Zone", "Name", "Golden (USD)", "1,728-Cross Min", "1,728-Cross Max", "Family Spread", "Margin (USD)", "Margin / Spread", "Tier", "Flip Count"],
        sens_rows,
        fmts=[None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", None, None],
        aligns=[AL_CENTER, AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_CENTER, AL_CENTER],
    )

    for title_s, vdict in (
        ("Step 1 Valid Variants (12 Conditional Label-Shift Estimators, %)", fig["variants_s1"]),
        ("Step 2 Valid Variants (12 Sequential-MAR Estimators, /1,000 Batches)", fig["variants_s2"]),
        ("Step 3 Valid Variants (12 Competing-Risks Cause-Specific Estimators, %)", fig["variants_s3"]),
    ):
        ws6[f"A{next_r}"] = title_s
        ws6[f"A{next_r}"].font = F_SEC
        vrows = [[vn] + [vdict[vn][g] for g in ZONES] for vn in vdict]
        next_r = write_table(
            ws6, next_r + 1,
            ["Variant"] + ZONES,
            vrows,
            fmts=[None] + ["0.00"] * 7,
            aligns=[AL_LEFT] + [AL_RIGHT] * 7,
        )
    set_col_widths(ws6, [26, 13, 13, 15, 15, 14, 13, 15, 12, 15])

    # ================================================================== Sheet 7: Routes_Comparison
    ws7 = wb.create_sheet("Routes_Comparison")
    setup_sheet(
        ws7,
        "Alternative Routes, Independence Lattice, and Archive Conformance Audit",
        "Comparison of golden allocation against shortcut routes, frontier traps, single-step drops, pair drops, and Layer-1 data cleaning counts.",
        freeze="A6",
    )
    ws7["A4"] = "Reserve Allocation and Per-Cage Burden Across Analytical Routes"
    ws7["A4"].font = F_SEC
    r_keys = [
        ("golden", "Golden (Cond. SLD-EM + Seq-MAR IPW + Non-Prop AJ)"),
        ("rigorous", "Rigorous Standard (P_ref + Strain GLM + CC Deletion)"),
        ("frontier_combined", "Frontier Combined (P_ref + Day-HMM + CC Deletion)"),
        ("frontier_s2_hmm_only", "Frontier Day-HMM on S2 Only (S1/S3 Golden)"),
        ("direct", "Direct Unadjusted (Raw Optical + Raw Audit + Raw LOSS/All)"),
        ("drop_S1", "Drop Step 1 Only (P_ref on S1, S2/S3 Golden)"),
        ("drop_S2", "Drop Step 2 Only (Strain GLM on S2, S1/S3 Golden)"),
        ("drop_S3", "Drop Step 3 Only (CC Deletion on S3, S1/S2 Golden)"),
        ("drop_S1_S2", "Drop Step 1 + Step 2 (S3 Golden)"),
        ("drop_S1_S3", "Drop Step 1 + Step 3 (S2 Golden)"),
        ("drop_S2_S3", "Drop Step 2 + Step 3 (S1 Golden)"),
        ("ofs_S1", "1-Fact Shortcut S1 (Uncond. SLD-EM Ignoring C)"),
        ("ofs_S2", "1-Fact Shortcut S2 (1-Step prev_reject IPW)"),
        ("ofs_S3", "1-Fact Shortcut S3 (2-Bin Median Duration Split)"),
        ("over_combined", "Over-Correction (Se Gross-Up + Fwd-Gap + Manski Upper)"),
    ]
    r_rows = [
        [lbl, RT[k]["total_alloc_m"]] + [RT[k]["totals"][g] for g in ZONES] + [
            "MATCH" if RT[k]["call"] == fig["call_answer"] else "WRONG_CALL"
        ]
        for k, lbl in r_keys
    ]
    next_r7 = write_table(
        ws7, 5,
        ["Analytical Route", "Total (USD M)"] + ZONES + ["Call Check"],
        r_rows,
        fmts=[None, "0.0"] + ["0.00"] * 7 + [None],
        aligns=[AL_LEFT, AL_RIGHT] + [AL_RIGHT] * 7 + [AL_CENTER],
    )

    ws7[f"A{next_r7}"] = "Archive Conformance Audit (CAA-BIO-2027 Sec 1.2)"
    ws7[f"A{next_r7}"].font = F_SEC
    c_rows = [
        ["sentinel_pcr_reference_2024_2026.csv", C["sentinel_rows"], 0, C["sentinel_rows"], "3 Valdivia reference stations; excluded from commercial tiering"],
        ["cage_bioscreening_2024_2026.csv", C["bioscreen_raw_rows"], C["bioscreen_dups_dropped"], C["bioscreen_clean_rows"], f"{C['bioscreen_legacy_remapped']:,} Q1-2024 legacy zone codes remapped"],
        ["harvest_batch_roster_2024_2026.csv", C["roster_raw_rows"], C["roster_dups_dropped"], C["roster_clean_rows"], f"{C['roster_legacy_remapped']:,} Q1-2024 legacy zone codes remapped"],
        ["visual_bioaudit_log_2024_2026.csv", C["audit_raw_rows"], C["audit_dups_dropped"], C["audit_clean_rows"], f"{C['audit_next_day_pct']:.2f}% audited on production_date + 1 day"],
        ["stress_episode_ledger_2024_2026.csv", C["ledger_raw_rows"], C["ledger_holds_excluded"], C["ledger_terminal_rows"], f"Filtered to TERMINAL_EXIT; {C['ledger_legacy_remapped']:,} legacy codes remapped"],
        ["deployment_plan_2027.xlsx", 14, C["draft_plan_rows_excluded"], 7, "Retained APPROVED_2027; excluded superseded DRAFT_2026"],
    ]
    write_table(
        ws7, next_r7 + 1,
        ["Input Archive", "Raw Rows", "Excluded / Dedup", "Clean Rows", "Conformance Notes"],
        c_rows,
        fmts=[None, "#,##0", "#,##0", "#,##0", None],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_LEFT],
    )
    set_col_widths(ws7, [50, 14, 11, 11, 11, 11, 11, 11, 11, 14])

    return wb


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    csv_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_CSV)
    xlsx_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_XLSX)

    write_golden_csv(fig, csv_path)
    wb = build_workbook(fig)
    wb.save(xlsx_path)

    name, creator, last_by, created, modified = WD.GOLDEN_XLSX_STAMP
    postprocess.normalize_ooxml(
        xlsx_path,
        creator,
        last_by,
        created,
        modified,
        excel=True,
        company=WD.ORG,
    )
    postprocess.own_mtimes(GOLDEN_DIR, WD.GOLDEN_EXPORTED)
    print(f"Golden CSV written:  {csv_path} ({os.path.getsize(csv_path):,} bytes)")
    print(f"Golden XLSX written: {xlsx_path} ({os.path.getsize(xlsx_path):,} bytes)")


if __name__ == "__main__":
    main()
