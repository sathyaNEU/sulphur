#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 11): Build both golden deliverables in task6/golden/
strictly from task6/generator/figures.json:
  1. vap_2027_reserve_allocation.csv
  2. vap_2027_warranty_reserve_model.xlsx (live Excel formulas, deep aerospace navy corporate
     palette, embedded stacked bar chart, shared strings, normalized via postprocess.py)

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

FLEETS = WD.FLEETS

# Aerospace Navy & Steel corporate palette (golden-realism compliant, zero stock openpyxl blue)
NAVY = "1B365D"
STEEL_SUB = "E8EEF5"
ZEBRA = "F6F8FB"
TOT_BG = "D9E4F0"
INT_BG = "FDE8E8"
INT_FG = "9B1C1C"
ENH_BG = "FEF3C7"
ENH_FG = "92400E"
STD_BG = "DEF7EC"
STD_FG = "03543F"
BORDER_C = "B4C2D4"
DARK_C = "1A2433"
MUTED_C = "4B5B70"

F_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=DARK_C)
F_SUB = Font(name="Calibri", size=10, italic=True, color=MUTED_C)
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_DATA = Font(name="Calibri", size=10, color=DARK_C)
F_BOLD = Font(name="Calibri", size=10, bold=True, color=DARK_C)
F_INT = Font(name="Calibri", size=10, bold=True, color=INT_FG)
F_ENH = Font(name="Calibri", size=10, bold=True, color=ENH_FG)
F_STD = Font(name="Calibri", size=10, bold=True, color=STD_FG)
F_NOTE = Font(name="Calibri", size=9.5, color=MUTED_C)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUB = PatternFill("solid", fgColor=STEEL_SUB)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_TOT = PatternFill("solid", fgColor=TOT_BG)
FILL_INT = PatternFill("solid", fgColor=INT_BG)
FILL_ENH = PatternFill("solid", fgColor=ENH_BG)
FILL_STD = PatternFill("solid", fgColor=STD_BG)

THIN_SIDE = Side(style="thin", color=BORDER_C)
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_BOT = Side(style="double", color=NAVY)

B_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
B_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=MED_NAVY)
B_TOT = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_BOT)

AL_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_RIGHT = Alignment(horizontal="right", vertical="center")
AL_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def call_sentence():
    return (
        "Set EUR 19.2 million in total 2027 statutory engine warranty reserves under VAP-WRP-2027, "
        "assigning Standard Tier to TOR-01 and VRN-06, Enhanced Tier to MXP-02, VCE-03, and GOA-05, "
        "and Intensive Tier to BLQ-04 and TRS-07, rejecting the standard unadjusted pipeline that "
        "over-reserves at EUR 25.8 million and the binary/day-HMM/Cox-PH alternatives that mis-tier "
        "multiple fleets."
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
    FL = fig["fleets"]
    header = [
        "fleet_code",
        "fleet_name",
        "s1_crack_prevalence_pct",
        "s2_borescope_reject_per_1k",
        "s3_postexpiry_overhaul_pct",
        "burden_s1_eur_k",
        "burden_s2_eur_k",
        "burden_s3_eur_k",
        "total_burden_eur_k_per_engine",
        "reserve_tier",
        "reserve_allocation_eur_m",
    ]
    rows = []
    tot_alloc = 0.0
    for g in FLEETS:
        z = FL[g]
        tot_alloc += z["reserve_alloc_eur_m"]
        rows.append([
            g,
            z["fleet_name"],
            f"{z['s1_golden']:.2f}",
            f"{z['s2_golden']:.2f}",
            f"{z['s3_golden']:.2f}",
            f"{z['burden_s1_eur_k']:.2f}",
            f"{z['burden_s2_eur_k']:.2f}",
            f"{z['burden_s3_eur_k']:.2f}",
            f"{z['total_burden_eur_k']:.2f}",
            z["reserve_tier"],
            f"{z['reserve_alloc_eur_m']:.1f}",
        ])
    rows.append([
        "POOL_TOTAL",
        "All Seven Fleets",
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
    FL = fig["fleets"]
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
        "Veltro AeroPropulsion S.p.A. | 2027 Statutory Engine Warranty Reserve Allocation (VAP-WRP-2027)",
        call_sentence(),
        freeze="A9",
    )
    ws1["A2"].font = F_CALL
    ws1.row_dimensions[2].height = 30
    ws1.merge_cells("A2:M2")
    ws1["A2"].alignment = AL_LEFT

    params = [
        ("A4", "S1 Weight (EUR k / %)", "B4", float(fig["cost_s1_per_pct"]), "0.0"),
        ("D4", "S2 Weight (EUR k / 1k)", "E4", float(fig["cost_s2_per_1k"]), "0.0"),
        ("G4", "S3 Weight (EUR k / %)", "H4", float(fig["cost_s3_per_pct"]), "0.0"),
        ("J4", "As-Of Date", "K4", fig["as_of"], "@"),
        ("A5", "Standard Cut (< EUR k)", "B5", float(fig["tier_low_eur_k"]), "0.00"),
        ("D5", "Intensive Cut (>= EUR k)", "E5", float(fig["tier_high_eur_k"]), "0.00"),
        ("G5", "Std / Enh / Int (EUR M)", "H5", float(fig["alloc_standard_m"]), "0.0"),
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

    ws1["A7"] = "2027 Statutory Engine Warranty Reserve Allocation by Italian Operator Fleet (Formula-Driven)"
    ws1["A7"].font = F_SEC

    exec_headers = [
        "Fleet",
        "Base City",
        "2027 Engines",
        "S1 Crack Prev. (%)",
        "S2 Borescope (/1k)",
        "S3 Overhaul (%)",
        "S1 Burden (EUR k)",
        "S2 Burden (EUR k)",
        "S3 Burden (EUR k)",
        "Total Burden (EUR k/eng)",
        "Assigned Tier",
        "Allocation (EUR M)",
        "Margin to Cut (EUR k)",
    ]
    style_header_row(ws1, 8, exec_headers)

    for idx, g in enumerate(FLEETS):
        r = 9 + idx
        s1_r = 13 + idx   # Step1_Crack_Prevalence!F13:F19
        s2_r = 14 + idx   # Step2_Borescope_Rejects!G14:G20
        s3_r = 6 + idx    # Step3_AOG_Overhauls!K6:K12
        ws1.row_dimensions[r].height = 21

        vals = [
            g,
            FL[g]["fleet_name"],
            int(FL[g]["engines_2027"]),
            f"=Step1_Crack_Prevalence!F{s1_r}",
            f"=Step2_Borescope_Rejects!G{s2_r}",
            f"=Step3_AOG_Overhauls!K{s3_r}",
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
        tier = FL[g]["reserve_tier"]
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

    r_tot = 16
    ws1.row_dimensions[r_tot].height = 22
    tot_vals = [
        "TOTAL", "All Seven Fleets", "=SUM(C9:C15)",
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

    ws1["A18"] = "Robustness and Decision Support Summary"
    ws1["A18"].font = F_SEC
    notes1 = [
        f"Tier stability: 0 call flips across all {fig['cartesian_combos']:,} Cartesian combinations (12 valid estimators per step); worst Cartesian margin is EUR {fig['worst_cartesian_margin']:.2f}k/engine on {fig['worst_cartesian_fleet']} ({fig['worst_cartesian_combo_label']}).",
        f"Thinnest absolute golden margin and margin-to-half-spread ratio: {fig['nearest_cart_margin_fleet']} at EUR {fig['thinnest_abs_margin_eur_k']:.2f}k/engine ({fig['nearest_cart_margin_ratio']:.2f}x its 1,728-cross half-spread).",
        f"Rigorous standard shortcut files EUR {fig['rigorous_alloc_m']:.1f}M (mis-tiering 4 fleets); Frontier Trap A (Disc + Joint Day-HMM-2s + CC) files EUR {fig['comb_a_alloc_m']:.1f}M; Frontier Trap B (Binary Cond-SLD + Joint Day-HMM-3s + Shared-Baseline Cox PH) files EUR {fig['comb_b_alloc_m']:.1f}M.",
        "Per VAP-WRP-2027 Sec 1.3, unrounded per-engine burdens govern tiering: Standard < EUR 80.0k (EUR 1.2M), Enhanced EUR 80.0k to < EUR 130.0k (EUR 2.6M), Intensive >= EUR 130.0k (EUR 4.5M).",
    ]
    for i, txt in enumerate(notes1):
        ws1[f"A{19 + i}"] = txt
        ws1[f"A{19 + i}"].font = F_NOTE

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "2027 Unit Warranty Reserve Burden by Fleet (EUR k/engine; Tier Cuts at 80 and 130)"
    chart.y_axis.title = "EUR Thousands per Insured Engine"
    chart.x_axis.title = "Operator Fleet"
    data_ref = Reference(ws1, min_col=7, max_col=9, min_row=8, max_row=15)
    cats_ref = Reference(ws1, min_col=1, min_row=9, max_row=15)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 10.5
    for s_obj, hex_c in zip(chart.series, ["1B365D", "C85A17", "7A2840"]):
        s_obj.graphicalProperties.solidFill = hex_c
    ws1.add_chart(chart, "A24")

    set_col_widths(ws1, [11, 17, 13, 16, 16, 15, 16, 16, 16, 20, 14, 16, 18])

    # ================================================================== Sheet 2: Step1_Crack_Prevalence
    ws2 = wb.create_sheet("Step1_Crack_Prevalence")
    setup_sheet(
        ws2,
        "Independent Step 1: 2027 Expected Critical Subsurface Crack Prevalence (%)",
        "3-class conditional label-shift deconvolution (INTACT, COATING_SPALL, SUBSURFACE_CRACK) per duty regime weighted to APPROVED_2027 mixes.",
        freeze="A13",
    )
    ws2["A4"] = "OEM Metallurgical Teardown Reference Cells (2024-2026 Destructive Sectioning Reference)"
    ws2["A4"].font = F_SEC
    cell_rows = [
        [r["lab_cell_id"], r["city"], r["n_teardowns"], r["intact_pct"], r["spall_pct"], r["crack_pct"]]
        for r in S1M["cell_summary"]
    ]
    cell_rows.append([
        "POOLED_OEM",
        "All Three Cells",
        sum(r["n_teardowns"] for r in S1M["cell_summary"]),
        fig["oem_pooled_intact_pct"],
        fig["oem_pooled_spall_pct"],
        fig["oem_pooled_crack_pct"],
    ])
    write_table(
        ws2, 5,
        ["OEM Cell", "City", "Teardowns", "Intact (%)", "Coating Spall (%)", "Subsurface Crack (%)"],
        cell_rows,
        fmts=[None, None, "#,##0", "0.00", "0.00", "0.00"],
        aligns=[AL_CENTER, AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT],
        total_last=True,
    )

    ws2["A11"] = "Per-Fleet 3-Class Conditional SLD-EM Crack Prevalence by Duty Regime and 2027 Projection (Live SUMPRODUCT)"
    ws2["A11"].font = F_SEC
    s1_headers = [
        "Fleet",
        "Cruise Crack (%)", "High-Thermal Crack (%)",
        "2027 Cruise Share", "2027 High-Thermal",
        "2027 Golden S1 (%)",
        "Band Low (%)", "Band High (%)",
        "Calibrated P_ref(D=2|Z,C) (%)", "Binary Cond-SLD (%)", "Uncond. 3c SLD (%)", "Raw Ultrasonic Cut (%)",
    ]
    style_header_row(ws2, 12, s1_headers)
    for idx, g in enumerate(FLEETS):
        r = 13 + idx
        d = S1M["fleet_detail"][g]
        ws2.row_dimensions[r].height = 20
        vals = [
            g,
            d["pi_crack_c_pct_raw"][0], d["pi_crack_c_pct_raw"][1],
            d["plan_c_shares"][0], d["plan_c_shares"][1],
            f"=SUMPRODUCT(B{r}:C{r},D{r}:E{r})",
            B["step1"][g][0], B["step1"][g][1],
            FL[g]["s1_rigorous"], FL[g]["s1_binary_sld"], FL[g]["s1_ofs"], FL[g]["s1_direct"],
        ]
        fmts = [None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.font = F_BOLD if ci in (1, 6) else F_DATA
            c.border = B_CELL
            c.alignment = AL_CENTER if ci == 1 else AL_RIGHT
            if nf:
                c.number_format = nf
            if idx % 2 == 1:
                c.fill = FILL_ZEBRA

    ws2["A22"] = (
        f"Diagnostic note: Pooled 5-fold OEM CV (seed {fig['oem_cv_seed']}) for discriminative P_ref(D=2|Z,C) gives "
        f"AUC = {S1M['cv_auc']:.3f}, ECE = {S1M['cv_ece']:.4f}, yet leave-one-OEM-cell-out RMSE is {FAL['f1_loco_rigor_pct']:.2f}% "
        f"(and {FAL['f1_loco_binary_sld_pct']:.2f}% for binary {{0,1}} vs {{2}} conditional SLD-EM) versus {FAL['f1_loco_gold_pct']:.2f}% for 3-class conditional SLD-EM."
    )
    ws2["A22"].font = F_NOTE
    set_col_widths(ws2, [13, 16, 20, 16, 17, 17, 13, 13, 24, 19, 17, 20])

    # ================================================================== Sheet 3: Step2_Borescope_Rejects
    ws3 = wb.create_sheet("Step2_Borescope_Rejects")
    setup_sheet(
        ws3,
        "Independent Step 2: 2027 Expected Shop Borescope Rejection Rate (per 1,000 Work Orders)",
        "Multi-stage sequential-MAR Hajek IPW over pre-order (clean_streak, r5) audit history weighted to APPROVED_2027 module-class mixes.",
        freeze="A14",
    )
    ws3["A4"] = "Pooled 2024-2026 5-Stage Containment Sequential Audit Behavior (All 7 Fleets Combined)"
    ws3["A4"].font = F_SEC
    st_rows = [
        [r["stage"], r["total_work_orders"], r["audited_work_orders"], r["rejected_work_orders"], r["pi_hat"], r["reject_rate_insp_per_1k"]]
        for r in S2M["stage_summary"]
    ]
    write_table(
        ws3, 5,
        ["Pre-Order Audit History Stage", "Total Work Orders", "Audited Orders", "Rejected Orders", "Empirical Audit Prob.", "Audited Reject Rate (/1k)"],
        st_rows,
        fmts=[None, "#,##0", "#,##0", "#,##0", "0.0000", "0.00"],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT],
    )

    ws3["A12"] = "Per-Fleet Multi-Stage Sequential-MAR Hajek IPW Rejection Rates and 2027 Module-Class Projection"
    ws3["A12"].font = F_SEC
    s2_headers = [
        "Fleet",
        "Clean Work Orders", "Audited",
        "IPW LP-Comp (/1k)", "IPW HP-Turb (/1k)", "2027 HP Share",
        "2027 Golden S2 (/1k)",
        "Band Low (/1k)", "Band High (/1k)",
        "Module GLM (/1k)", "Day-HMM 2s (/1k)", "Day-HMM 3s (/1k)", "Bin CSP-1 K=8 (/1k)",
    ]
    style_header_row(ws3, 13, s2_headers)
    for idx, g in enumerate(FLEETS):
        r = 14 + idx
        d = S2M["fleet_detail"][g]
        ws3.row_dimensions[r].height = 20
        vals = [
            g, d["n_work_orders"], d["n_audited"],
            d["ipw_lp_raw"], d["ipw_hp_raw"], d["plan_hp_share"],
            f"=(1-F{r})*D{r}+F{r}*E{r}",
            B["step2"][g][0], B["step2"][g][1],
            FL[g]["s2_rigorous"], FL[g]["s2_day_hmm_2s"], FL[g]["s2_day_hmm_3s"], FL[g]["s2_bin_csp1_k8"],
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
        f"Within-day causal check (2026 reduced-start reject days): audit probability strictly before first reject is "
        f"{FAL['f2_pre_reject_pi']:.4f}, jumping {FAL['f2_jump_ratio']:.2f}x to {FAL['f2_post_reject_pi']:.4f} on the "
        "immediately following work order, refuting joint (N_insp,d, R_d) day-level exchangeable 2s/3s Binomial HMMs (1.00x)."
    )
    ws3["A23"].font = F_NOTE
    set_col_widths(ws3, [38, 16, 12, 16, 16, 14, 18, 14, 14, 16, 16, 16, 18])

    # ================================================================== Sheet 4: Step3_AOG_Overhauls
    ws4 = wb.create_sheet("Step3_AOG_Overhauls")
    setup_sheet(
        ws4,
        "Independent Step 3: 2027 Post-Expiry Unscheduled AOG Heavy-Overhaul Probability (%)",
        "Exact 0.1-day per-fleet Aalen-Johansen cause-specific integration right-censoring expired OEM_LEASE_SWAP and 31 Dec 2026 OPEN_AT_FREEZE spells (h_W = 0).",
        freeze="A6",
    )
    ws4["A4"] = "Per-Fleet Episode Audit, Baseline Covariate Balance p-Values, Opposite-Signed Weibull Shapes, and 2027 Projection"
    ws4["A4"].font = F_SEC
    s3_headers = [
        "Fleet", "Episodes", "Line Cleared", "Heavy Overhaul", "Lease Swap (W)", "Open Freeze",
        "Cycles KS p", "EGT Margin KS p", "Year Chi2 p",
        "Weibull k_CLR / k_OVH",
        "2027 Golden S3 (%)",
        "Band Low (%)", "Band High (%)",
        "CC Deletion (%)", "Shared Cox PH (%)", "Fine-Gray CIF (%)",
    ]
    style_header_row(ws4, 5, s3_headers)
    for idx, g in enumerate(FLEETS):
        r = 6 + idx
        d = S3M["fleet_detail"][g]
        ws4.row_dimensions[r].height = 20
        vals = [
            g, d["n_episodes"], d["n_line_cleared"], d["n_heavy_overhaul"], d["n_lease_swap"], d["n_open_at_freeze"],
            d["cycles_ks_p"], d["temp_ks_p"], d["install_yr_chi2_p"],
            f"{d['weibull_k_clear']:.2f} / {d['weibull_k_overhaul']:.2f}",
            FL[g]["s3_golden_raw"],
            B["step3"][g][0], B["step3"][g][1],
            FL[g]["s3_rigorous"], FL[g]["s3_cox_ph"], FL[g]["s3_fine_gray"],
        ]
        fmts = [None, "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "0.000", "0.000", "0.000", None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), 1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.font = F_BOLD if ci in (1, 11) else F_DATA
            c.border = B_CELL
            c.alignment = AL_CENTER if ci in (1, 10) else AL_RIGHT
            if nf:
                c.number_format = nf
            if idx % 2 == 1:
                c.fill = FILL_ZEBRA

    pq = FAL["f3_pooled_q_rates_pct"]
    ws4["A15"] = (
        f"Covariate balance & pooled-cancellation audit: across all {fig['n_balance_tests']} fleet-level baseline tests "
        f"(cycles KS, EGT margin KS, install-year chi-square), minimum p = {fig['min_balance_p']:.3f}; pooled P(OVERHAUL | R,L) "
        f"across duration quartiles cancels to {pq[0]:.2f}%, {pq[1]:.2f}%, {pq[2]:.2f}%, {pq[3]:.2f}%, masking sharp "
        "opposite-signed fleet slopes that defeat complete-case deletion, Fine-Gray CIF, and shared-baseline Cause-Specific Cox PH."
    )
    ws4["A15"].font = F_NOTE
    set_col_widths(ws4, [11, 11, 13, 14, 14, 12, 12, 16, 11, 20, 17, 13, 13, 15, 16, 16])

    # ================================================================== Sheet 5: Verification_2026
    ws5 = wb.create_sheet("Verification_2026")
    setup_sheet(
        ws5,
        "Held-Out 2026 Native-Unit Verification Suite (2024-2025 Fit Scored Strictly on 2026 Observable Data)",
        "Falsification tests scoring observable 2026 native quantities without observing commercial blade teardowns, uninspected work orders, or 2027 post-expiry exits.",
        freeze="A6",
    )
    ver_rows = [
        ["F1a: Leave-One-OEM-Cell-Out 3-Class Crack RMSE (%)", FAL["f1_loco_gold_pct"], FAL["f1_loco_rigor_pct"], FAL["f1_loco_binary_sld_pct"], FAL["f1_loco_ofs_pct"], "3-class cond. SLD-EM beats discriminative 16x and binary cond-SLD 11.8x"],
        ["F1b: 2026 Commercial Unlabeled 3-ch Z|(fleet, C) RMSE", FAL["f1_z2026_gold"], FAL["f1_z2026_rigor"], FAL["f1_z2026_binary_sld"], FAL["f1_z2026_ofs"], "3-class cond. SLD-EM beats discriminative 5.5x, binary SLD 7.8x, uncond 40x"],
        ["F2a: 2026 (streak_bin, r5) Propensity Calibration RMSE", FAL["f2_cell_gold"], FAL["f2_cell_rigor"], FAL["f2_cell_hmm3"], FAL["f2_cell_bin8"], "5-stage MAR IPW beats module GLM 4.3x, Day-HMM-3s 2.4x, binary CSP-1 K=8 3.3x"],
        ["F2b: 2026 Same-Day Pre- vs Post-First-Reject Jump Ratio", FAL["f2_jump_ratio"], 1.00, 1.00, "n/a", f"Empirical jump {FAL['f2_pre_reject_pi']:.4f} -> {FAL['f2_post_reject_pi']:.4f} refutes day-level exchangeability (1.00x)"],
        ["F3: 2026 Per-Fleet Duration-Quartile Overhaul RMSE (%)", FAL["f3_q2026_gold_pct"], FAL["f3_q2026_rigor_pct"], FAL["f3_q2026_cox_pct"], FAL["f3_q2026_ofs_pct"], "Per-fleet non-proportional hazards beat deletion 8.8x and shared Cox PH 8.9x"],
        ["Composite Normalized Error Ratio (F1b, F2a, F3)", FAL["composite_gold"], FAL["composite_rigor"], FAL["composite_comb_b"], FAL["composite_ofs"], f"Golden 1.00 vs Trap A {FAL['composite_comb_a']:.2f}, Rigorous {FAL['composite_rigor']:.2f}, Trap B {FAL['composite_comb_b']:.2f}"],
    ]
    write_table(
        ws5, 5,
        ["Verification Metric", "Golden", "Rigorous Standard", "Upgraded Frontier Trap*", "1-Step / Binary Shortcut", "Interpretation"],
        ver_rows,
        fmts=[None, "0.0000", "0.0000", "0.0000", "0.0000", None],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_LEFT],
        total_last=True,
    )
    ws5["A13"] = "*Column 4 shows Binary Cond-SLD for F1a/F1b, Joint Day-HMM-3s for F2a/F2b, Shared-Baseline Cox PH for F3, and Frontier Trap B (Bin-SLD + Day-HMM-3s + Cox PH) on Composite."
    ws5["A13"].font = F_NOTE
    set_col_widths(ws5, [50, 12, 17, 22, 22, 62])

    # ================================================================== Sheet 6: Sensitivity_and_Rivals
    ws6 = wb.create_sheet("Sensitivity_and_Rivals")
    setup_sheet(
        ws6,
        "Fleet Tier Sensitivity Across 12 Valid Modeling Variants per Step (1,728 Cartesian Crosses)",
        "Zero tier flips across all 1,728 valid modeling combinations; every fleet stays strictly inside its statutory reserve tier.",
        freeze="A6",
    )
    ws6["A4"] = "1,728-Cross Cartesian Burden Span and Tier Stability by Operator Fleet"
    ws6["A4"].font = F_SEC
    sens_rows = [
        [
            g, FL[g]["fleet_name"], FL[g]["total_burden_eur_k"],
            FL[g]["cartesian_min_eur_k"], FL[g]["cartesian_max_eur_k"],
            FL[g]["cartesian_half_spread_eur_k"], FL[g]["margin_eur_k"], FL[g]["cartesian_margin_ratio"],
            FL[g]["reserve_tier"], "0 / 1,728 flips",
        ]
        for g in FLEETS
    ]
    next_r = write_table(
        ws6, 5,
        ["Fleet", "Base City", "Golden (EUR k)", "1,728-Cross Min", "1,728-Cross Max", "1,728 Half-Spread", "Margin (EUR k)", "Margin / Half-Spread", "Tier", "Flip Count"],
        sens_rows,
        fmts=[None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", None, None],
        aligns=[AL_CENTER, AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_CENTER, AL_CENTER],
    )

    vlabels = fig["variant_labels"]
    for title_s, vdict in (
        ("Step 1 Valid Variants (12 3-Class Conditional Label-Shift Estimators, %)", fig["variants_s1"]),
        ("Step 2 Valid Variants (12 Multi-Stage Sequential-MAR Estimators, /1,000 Orders)", fig["variants_s2"]),
        ("Step 3 Valid Variants (12 Per-Fleet Non-Proportional Competing-Risks Estimators, %)", fig["variants_s3"]),
    ):
        ws6[f"A{next_r}"] = title_s
        ws6[f"A{next_r}"].font = F_SEC
        vrows = [[vlabels.get(vn, vn)] + [vdict[vn][g] for g in FLEETS] for vn in vdict]
        next_r = write_table(
            ws6, next_r + 1,
            ["Valid Estimator"] + FLEETS,
            vrows,
            fmts=[None] + ["0.00"] * 7,
            aligns=[AL_LEFT] + [AL_RIGHT] * 7,
        )
    set_col_widths(ws6, [44, 17, 15, 15, 15, 18, 14, 20, 12, 15])

    # ================================================================== Sheet 7: Routes_Comparison
    ws7 = wb.create_sheet("Routes_Comparison")
    setup_sheet(
        ws7,
        "Alternative Routes, Upgraded Frontier Traps, Independence Lattice, and Archive Conformance Audit",
        "Comparison of golden reserve allocation against shortcut routes, upgraded frontier traps, single-step drops, pair drops, and Layer-1 archive counts.",
        freeze="A6",
    )
    ws7["A4"] = "Reserve Allocation and Unit Burden Across Analytical Routes (EUR k/engine)"
    ws7["A4"].font = F_SEC
    r_keys = [
        ("golden", "Golden (3c Cond-SLD + 5-Stage MAR IPW + Per-Fleet AJ)"),
        ("rigorous", "Rigorous Standard (P_ref + Module GLM + CC Deletion)"),
        ("frontier_comb_a", "Frontier Trap A (P_ref + Joint Day-HMM-2s + CC Deletion)"),
        ("frontier_comb_b", "Frontier Trap B (Binary Cond-SLD + Day-HMM-3s + Shared Cox PH)"),
        ("frontier_s1_bin_only", "Upgraded S1 Trap Only (Binary Cond-SLD, S2/S3 Golden)"),
        ("frontier_s2_hmm2_only", "Upgraded S2 Trap Only (Joint Day-HMM-2s, S1/S3 Golden)"),
        ("frontier_s2_hmm3_only", "Upgraded S2 Trap Only (Joint Day-HMM-3s, S1/S3 Golden)"),
        ("frontier_s3_cox_only", "Upgraded S3 Trap Only (Shared-Baseline Cox PH, S1/S2 Golden)"),
        ("frontier_s3_fg_only", "Upgraded S3 Trap Only (Fine-Gray CIF, S1/S2 Golden)"),
        ("direct", "Direct Unadjusted (Raw Cut + Raw Audit + Raw OVH/All)"),
        ("drop_S1", "Drop Step 1 Only (P_ref on S1, S2/S3 Golden)"),
        ("drop_S2", "Drop Step 2 Only (Module GLM on S2, S1/S3 Golden)"),
        ("drop_S3", "Drop Step 3 Only (CC Deletion on S3, S1/S2 Golden)"),
        ("drop_S1_S2", "Drop Step 1 + Step 2 (S3 Golden)"),
        ("drop_S1_S3", "Drop Step 1 + Step 3 (S2 Golden)"),
        ("drop_S2_S3", "Drop Step 2 + Step 3 (S1 Golden)"),
        ("ofs_S1", "1-Fact Shortcut S1 (Uncond. 3c SLD-EM Ignoring C)"),
        ("ofs_S2", "1-Fact Shortcut S2 (1-Step prev_reject IPW)"),
        ("ofs_S3", "1-Fact Shortcut S3 (2-Bin Median Duration Split)"),
    ]
    r_rows = [
        [lbl, RT[k]["total_alloc_m"]] + [RT[k]["totals"][g] for g in FLEETS] + [
            "MATCH" if RT[k]["call"] == fig["call_answer"] else "WRONG_CALL"
        ]
        for k, lbl in r_keys
    ]
    next_r7 = write_table(
        ws7, 5,
        ["Analytical Route", "Total (EUR M)"] + FLEETS + ["Call Check"],
        r_rows,
        fmts=[None, "0.0"] + ["0.00"] * 7 + [None],
        aligns=[AL_LEFT, AL_RIGHT] + [AL_RIGHT] * 7 + [AL_CENTER],
    )

    ws7[f"A{next_r7}"] = "Archive Conformance Audit (VAP-WRP-2027 Sec 1.2)"
    ws7[f"A{next_r7}"].font = F_SEC
    c_rows = [
        ["oem_teardown_reference_2024_2026.csv", C["oem_ref_rows"], 0, C["oem_ref_rows"], "3 OEM teardown labs (Bolzano, Modena, Ancona); excluded from commercial tiering"],
        ["blade_ndi_telemetry_2024_2026.csv", C["ndi_raw_rows"], C["ndi_dups_dropped"], C["ndi_clean_rows"], f"{C['ndi_legacy_remapped']:,} Q1-2024 legacy fleet codes remapped"],
        ["borescope_work_orders_2024_2026.csv", C["wo_raw_rows"], C["wo_dups_dropped"], C["wo_clean_rows"], f"{C['wo_legacy_remapped']:,} Q1-2024 legacy fleet codes remapped"],
        ["borescope_audit_results_2024_2026.csv", C["audit_raw_rows"], C["audit_dups_dropped"], C["audit_clean_rows"], f"{C['audit_next_day_pct']:.2f}% audited on shop_date + 1 day"],
        ["aog_fault_resolution_2024_2026.csv", C["ledger_raw_rows"], C["ledger_holds_excluded"], C["ledger_canonical_rows"], f"Retained TERMINAL_EXIT + {C['ledger_open_at_freeze_rows']:,} OPEN_AT_FREEZE ({C['ledger_open_at_freeze_pct']:.2f}%); {C['ledger_legacy_remapped']:,} legacy rows remapped"],
        ["fleet_operating_plan_2027.xlsx", 14, C["draft_plan_rows_excluded"], 7, "Retained APPROVED_2027; excluded superseded DRAFT_2026"],
    ]
    write_table(
        ws7, next_r7 + 1,
        ["Input Archive", "Raw Rows", "Excluded / Dedup", "Clean Rows", "Conformance Notes"],
        c_rows,
        fmts=[None, "#,##0", "#,##0", "#,##0", None],
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_RIGHT, AL_LEFT],
    )
    set_col_widths(ws7, [58, 14, 11, 11, 11, 11, 11, 11, 11, 14])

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
