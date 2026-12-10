#!/usr/bin/env python3
"""Build realistic analyst-grade golden workbook lpa_ergonomic_redesign_2027.xlsx and golden.zip for ag_task5 v5."""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

CET = ZoneInfo("Europe/Stockholm")
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_XLSX = os.path.join(GOLDEN_DIR, "lpa_ergonomic_redesign_2027.xlsx")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

NAVY = "1B365D"
SOFT_BG = "EEF2F7"
WHITE = "FFFFFF"
INK = "102A43"
MUTED = "486581"
RED_BG = "FBE9E7"
RED_FG = "8E2424"
GRN_BG = "E3F4EA"
GRN_FG = "155E37"
BORDER_HEX = "CBD5E1"

THIN_SIDE = Side(style="thin", color=BORDER_HEX)
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(top=Side(style="thin", color=NAVY), bottom=Side(style="double", color=NAVY), left=THIN_SIDE, right=THIN_SIDE)


def _hdr_style(ws, row_idx, n_cols):
    fill = PatternFill("solid", fgColor=NAVY)
    font = Font(name="Calibri", size=10, bold=True, color=WHITE)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center" if c > 2 else "left", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
    ws.row_dimensions[row_idx].height = 26


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w


def _page_setup(ws, freeze_cell="A6"):
    ws.freeze_panes = freeze_cell
    ws.sheet_view.showGridLines = True
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _banner(ws, title, subtitle):
    ws["A1"] = title
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color=MUTED)
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18


def _style_data_row(ws, row_idx, n_cols, num_fmts=None, is_total=False, left_cols=None):
    fill = PatternFill("solid", fgColor=SOFT_BG if (is_total or row_idx % 2 == 1) else WHITE)
    font = Font(name="Calibri", size=10, bold=is_total, color=INK)
    border = TOTAL_BORDER if is_total else GRID_BORDER
    lcols = set(left_cols or (1, 2))
    for col_i in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=col_i)
        cell.fill = fill
        cell.font = font
        cell.border = border
        cell.alignment = Alignment(horizontal="left" if col_i in lcols else "right", vertical="center")
        if num_fmts and col_i in num_fmts:
            cell.number_format = num_fmts[col_i]


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    cells = fig["cells"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    red_list = fig["redesign_cells"]
    mon_list = fig["monitoring_cells"]
    red_txt = ", ".join(red_list[:-1]) + f", and {red_list[-1]}"
    mon_txt = ", ".join(mon_list[:-1]) + f", and {mon_list[-1]}"

    msd_red = [c for c in red_list if cells[c]["primary_channel"] == "Musculoskeletal Overexertion"]
    tool_red = [c for c in red_list if cells[c]["primary_channel"] == "Hand-Arm Tooling"]
    cog_red = [c for c in red_list if cells[c]["primary_channel"] == "Cognitive Assembly Error"]
    ch_mix_txt = f"{len(msd_red)} MSD / {len(tool_red)} Tooling / {len(cog_red)} Cognitive"

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    wb = openpyxl.Workbook()

    # =========================================================================
    # Sheet 1: Executive_Summary
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    _banner(
        ws1,
        f"Designate {red_txt} for Mandatory Workstation Redesign",
        "Lindholmen Precision Assembly AB | 2027 Gothenburg Workplace Ergonomics Review (Standard LPA-ERG-2027)",
    )
    ws1["A3"] = (
        f"Recommendation: Designate {red_txt} for Mandatory Workstation Redesign (>= 20.00 events per 1,000 planned "
        f"2027 operator-hours; primary risk channels Musculoskeletal Overexertion on {' and '.join(msd_red)}, "
        f"Hand-Arm Tooling on {', '.join(tool_red)}, and Cognitive Assembly Error on {', '.join(cog_red)}) "
        f"and retain {mon_txt} on Routine Ergonomic Monitoring."
    )
    ws1["A3"].font = Font(name="Calibri", size=10, bold=True, color=INK)

    ws1["A4"] = "Redesign Threshold (per 1,000 hrs)"
    ws1["B4"] = float(fig["threshold_rate"])
    ws1["B4"].number_format = "0.00"
    ws1["C4"] = "Redesign Cells"
    ws1["D4"] = '=COUNTIF(I7:I13,"Mandatory Workstation Redesign")'
    ws1["E4"] = "Monitoring Cells"
    ws1["F4"] = '=COUNTIF(I7:I13,"Routine Ergonomic Monitoring")'
    ws1["G4"] = "Total Planned 2027 Hrs"
    ws1["H4"] = "=SUM(Cell_Designations_2027!C6:C12)"
    ws1["H4"].number_format = "#,##0"
    for col_l in ("A", "C", "E", "G"):
        ws1[f"{col_l}4"].font = Font(name="Calibri", size=9, bold=True, color=MUTED)
    for col_l in ("B", "D", "F", "H"):
        ws1[f"{col_l}4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)

    hdr1 = [
        "Cell ID", "Assembly Cell Name", "MSD Overexertion (Step 1)", "Cognitive Error (Step 2)",
        "Tooling Vibration (Step 3)", "Total Risk Rate (2027)", "Redesign Line",
        "Margin vs Line", "2027 Designation", "Primary Risk Channel", "Expected 2027 Events",
    ]
    for ci, htxt in enumerate(hdr1, 1):
        ws1.cell(row=6, column=ci, value=htxt)
    _hdr_style(ws1, 6, len(hdr1))

    for i, c in enumerate(order):
        r = 7 + i
        src_r = 6 + i
        ws1.cell(row=r, column=1, value=f"=Cell_Designations_2027!A{src_r}")
        ws1.cell(row=r, column=2, value=f"=Cell_Designations_2027!B{src_r}")
        ws1.cell(row=r, column=3, value=f"=Cell_Designations_2027!D{src_r}")
        ws1.cell(row=r, column=4, value=f"=Cell_Designations_2027!E{src_r}")
        ws1.cell(row=r, column=5, value=f"=Cell_Designations_2027!F{src_r}")
        ws1.cell(row=r, column=6, value=f"=SUM(C{r}:E{r})")
        ws1.cell(row=r, column=7, value="=$B$4")
        ws1.cell(row=r, column=8, value=f"=F{r}-G{r}")
        ws1.cell(row=r, column=9, value=f'=IF(F{r}>=G{r},"Mandatory Workstation Redesign","Routine Ergonomic Monitoring")')
        ws1.cell(
            row=r, column=10,
            value=f'=IF(I{r}="Mandatory Workstation Redesign",IF(AND(C{r}>=D{r},C{r}>=E{r}),"Musculoskeletal Overexertion",IF(D{r}>=E{r},"Cognitive Assembly Error","Hand-Arm Tooling")),"Not Applicable")',
        )
        ws1.cell(row=r, column=11, value=f"=F{r}*Cell_Designations_2027!C{src_r}/1000")
        _style_data_row(ws1, r, len(hdr1), {3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "+0.00;-0.00;0.00", 11: "#,##0.0"}, left_cols=(1, 2, 10))
        des_cell = ws1.cell(row=r, column=9)
        is_red = cells[c]["designation"] == "Mandatory Workstation Redesign"
        des_cell.fill = PatternFill("solid", fgColor=RED_BG if is_red else GRN_BG)
        des_cell.font = Font(name="Calibri", size=10, bold=True, color=RED_FG if is_red else GRN_FG)
        des_cell.alignment = Alignment(horizontal="center", vertical="center")

    r_tot = 14
    ws1.cell(row=r_tot, column=1, value="PLANT-ALL")
    ws1.cell(row=r_tot, column=2, value="Gothenburg Plant Hours-Weighted Average / Total")
    ws1.cell(row=r_tot, column=3, value="=SUMPRODUCT(C7:C13,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws1.cell(row=r_tot, column=4, value="=SUMPRODUCT(D7:D13,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws1.cell(row=r_tot, column=5, value="=SUMPRODUCT(E7:E13,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws1.cell(row=r_tot, column=6, value=f"=SUM(C{r_tot}:E{r_tot})")
    ws1.cell(row=r_tot, column=7, value="=$B$4")
    ws1.cell(row=r_tot, column=8, value=f"=F{r_tot}-G{r_tot}")
    ws1.cell(row=r_tot, column=9, value='=D4&" Redesign / "&F4&" Monitoring"')
    ws1.cell(row=r_tot, column=10, value=ch_mix_txt)
    ws1.cell(row=r_tot, column=11, value="=SUM(K7:K13)")
    _style_data_row(ws1, r_tot, len(hdr1), {3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "+0.00;-0.00;0.00", 11: "#,##0.0"}, is_total=True, left_cols=(1, 2, 10))

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Projected 2027 Ergonomic Risk Rate by Cell and Channel (per 1,000 Operator-Hours)"
    chart.y_axis.title = "Events per 1,000 Planned 2027 Operator-Hours"
    chart.x_axis.title = "Assembly Cell"
    data_ref = Reference(ws1, min_col=3, max_col=5, min_row=6, max_row=13)
    cats_ref = Reference(ws1, min_col=1, min_row=7, max_row=13)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 23
    chart.height = 11
    ws1.add_chart(chart, "A16")
    _set_widths(ws1, [14, 32, 16, 16, 16, 16, 14, 15, 30, 28, 18])
    _page_setup(ws1, "A7")

    # =========================================================================
    # Sheet 2: Cell_Designations_2027
    # =========================================================================
    ws2 = wb.create_sheet("Cell_Designations_2027")
    _banner(
        ws2,
        "2027 Gothenburg Assembly Cell Ergonomic Risk Reconciliation and Uncertainty Bands",
        "All rates linked live to independent step sheets S1_MSD_Capture_Recap, S2_Cognitive_Attrition, and S3_Tooling_A8_Tail",
    )
    hdr2 = [
        "Cell ID", "Assembly Cell Name", "Planned 2027 Operator-Hours",
        "MSD Rate (S1)", "Cognitive Error (S2)", "Tooling Vib (S3)",
        "Total Risk Rate (2027)", "Band Low (Total)", "Band High (Total)",
        "Margin vs 20.00", "2027 Designation", "Primary Risk Channel",
        "Direct Route Total", "Rigorous Route Total",
    ]
    for ci, htxt in enumerate(hdr2, 1):
        ws2.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws2, 5, len(hdr2))

    for i, c in enumerate(order):
        r = 6 + i
        rec = cells[c]
        ws2.cell(row=r, column=1, value=c)
        ws2.cell(row=r, column=2, value=rec["cell_name"])
        ws2.cell(row=r, column=3, value=rec["planned_hours_2027"])
        ws2.cell(row=r, column=4, value=f"=S1_MSD_Capture_Recap!G{r}")
        ws2.cell(row=r, column=5, value=f"=S2_Cognitive_Attrition!G{r}")
        ws2.cell(row=r, column=6, value=f"=S3_Tooling_A8_Tail!J{r}")
        ws2.cell(row=r, column=7, value=f"=SUM(D{r}:F{r})")
        ws2.cell(row=r, column=8, value=rec["total_band"][0])
        ws2.cell(row=r, column=9, value=rec["total_band"][1])
        ws2.cell(row=r, column=10, value=f"=G{r}-Executive_Summary!$B$4")
        ws2.cell(row=r, column=11, value=f'=IF(G{r}>=Executive_Summary!$B$4,"Mandatory Workstation Redesign","Routine Ergonomic Monitoring")')
        ws2.cell(
            row=r, column=12,
            value=f'=IF(K{r}="Mandatory Workstation Redesign",IF(AND(D{r}>=E{r},D{r}>=F{r}),"Musculoskeletal Overexertion",IF(E{r}>=F{r},"Cognitive Assembly Error","Hand-Arm Tooling")),"Not Applicable")',
        )
        ws2.cell(row=r, column=13, value=rec["direct_total"])
        ws2.cell(row=r, column=14, value=rec["rigorous_total"])
        _style_data_row(ws2, r, len(hdr2), {
            3: "#,##0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00",
            8: "0.00", 9: "0.00", 10: "+0.00;-0.00;0.00", 13: "0.00", 14: "0.00",
        }, left_cols=(1, 2, 11, 12))
    r_t2 = 13
    ws2.cell(row=r_t2, column=1, value="TOTAL / WTD")
    ws2.cell(row=r_t2, column=2, value="All 7 Gothenburg Cells")
    ws2.cell(row=r_t2, column=3, value="=SUM(C6:C12)")
    ws2.cell(row=r_t2, column=4, value="=SUMPRODUCT(D6:D12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=5, value="=SUMPRODUCT(E6:E12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=6, value="=SUMPRODUCT(F6:F12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=7, value="=SUM(D13:F13)")
    ws2.cell(row=r_t2, column=8, value="=SUMPRODUCT(H6:H12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=9, value="=SUMPRODUCT(I6:I12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=10, value="=G13-Executive_Summary!$B$4")
    ws2.cell(row=r_t2, column=11, value='=COUNTIF(K6:K12,"Mandatory Workstation Redesign")&" Redesign"')
    ws2.cell(row=r_t2, column=12, value=ch_mix_txt)
    ws2.cell(row=r_t2, column=13, value="=SUMPRODUCT(M6:M12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=14, value="=SUMPRODUCT(N6:N12,C6:C12)/C13")
    _style_data_row(ws2, r_t2, len(hdr2), {
        3: "#,##0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00",
        8: "0.00", 9: "0.00", 10: "+0.00;-0.00;0.00", 13: "0.00", 14: "0.00",
    }, is_total=True, left_cols=(1, 2, 11, 12))
    _set_widths(ws2, [13, 30, 16, 13, 14, 13, 14, 12, 12, 14, 29, 28, 14, 14])
    _page_setup(ws2, "A6")

    # =========================================================================
    # Sheet 3: S1_MSD_Capture_Recap (live =EXP(E{r}+$B$4*F{r}) in col G!)
    # =========================================================================
    ws3 = wb.create_sheet("S1_MSD_Capture_Recap")
    _banner(
        ws3,
        "Independent Step 1: 2027 MSD Overexertion Rate via Doubly-Confounded EHS x Clinic Capture-Recapture",
        f"Calibrated on {ctrl['mes_clean_rows']:,} clean MES batch runs, {ctrl['ehs_incident_rows']:,} EHS intake records, and {ctrl['clinic_acute_msd_rows']:,} acute MSD clinic visits across {ctrl['officers_count']} officers and {ctrl['safety_calendar_rows']} quarterly lock dates",
    )
    ws3["A4"] = "Heavy-Housing Elasticity (beta_H)"
    ws3["B4"] = fp["s1"]["beta_h"]
    ws3["C4"] = "Clinic First-Aid Capture"
    ws3["D4"] = fp["s1"]["p_cl_fa"]
    ws3["E4"] = "Lock-Week (0-7d) Mult"
    ws3["F4"] = fp["s1"]["m_lock"][0]
    ws3["G4"] = "Strict vs Std Officer Capture"
    ws3["H4"] = f"{fp['s1']['p_off_strict_mean']:.2f} vs {fp['s1']['p_off_std_mean']:.2f}"
    for col_l, nf in (("B", "0.0000"), ("D", "0.0%"), ("F", "0.0%")):
        ws3[f"{col_l}4"].number_format = nf
        ws3[f"{col_l}4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    ws3["H4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for col_l in ("A", "C", "E", "G"):
        ws3[f"{col_l}4"].font = Font(name="Calibri", size=9, bold=True, color=MUTED)

    hdr3 = [
        "Cell ID", "Assembly Cell Name", "2026 Raw EHS Rate", "2026 Heavy-Housing Share",
        "Fitted Cell Log-Base (alpha_c)", "Approved 2027 Heavy Share", "Projected 2027 MSD Rate",
        "Band Low", "Band High", "Naive Raw EHS Poisson", "Expected 2027 MSD Events",
    ]
    for ci, htxt in enumerate(hdr3, 1):
        ws3.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws3, 5, len(hdr3))

    for i, c in enumerate(order):
        r = 6 + i
        rec = cells[c]
        ws3.cell(row=r, column=1, value=c)
        ws3.cell(row=r, column=2, value=rec["cell_name"])
        ws3.cell(row=r, column=3, value=rec["s1_obs26"])
        ws3.cell(row=r, column=4, value=rec["s1_h26"])
        ws3.cell(row=r, column=5, value=rec["s1_alpha_exact"])
        ws3.cell(row=r, column=6, value=rec["s1_h27"])
        ws3.cell(row=r, column=7, value=f"=EXP(E{r}+$B$4*F{r})")
        ws3.cell(row=r, column=8, value=rec["s1_band"][0])
        ws3.cell(row=r, column=9, value=rec["s1_band"][1])
        ws3.cell(row=r, column=10, value=rec["rigorous_s1"])
        ws3.cell(row=r, column=11, value=f"=G{r}*Cell_Designations_2027!C{r}/1000")
        _style_data_row(ws3, r, len(hdr3), {
            3: "0.00", 4: "0.0%", 5: "0.0000", 6: "0.0%", 7: "0.00",
            8: "0.00", 9: "0.00", 10: "0.00", 11: "#,##0.0",
        }, left_cols=(1, 2))
    ws3.cell(row=13, column=1, value="TOTAL / WTD")
    ws3.cell(row=13, column=2, value="Gothenburg Plant")
    ws3.cell(row=13, column=7, value="=SUMPRODUCT(G6:G12,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws3.cell(row=13, column=11, value="=SUM(K6:K12)")
    _style_data_row(ws3, 13, len(hdr3), {7: "0.00", 11: "#,##0.0"}, is_total=True)

    # Cross-Estimator Capture-Recapture Convergence Block
    ws3["A15"] = "Cross-Estimator Dual-System Convergence (Valid Capture-Recapture & Severe-Invariance Families vs Biased Shortcuts)"
    ws3["A15"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    cr_hdr = ["Estimator Family", "Classification", "2027 PUMP-02 MSD", "2027 VALV-01 MSD", "2027 GEAR-04 MSD", "2027 SEAL-07 MSD"]
    for ci, htxt in enumerate(cr_hdr, 1):
        ws3.cell(row=16, column=ci, value=htxt)
    _hdr_style(ws3, 16, len(cr_hdr))

    vmap = fig["variants"]
    rmap = fig["routes"]
    cr_rows = [
        ("Joint Dual-System Capture-Recapture MLE (Primary)", "Valid CR Family", vmap["V_S1_gold_joint_cr"]["s1"]),
        ("Separate First-Aid / Severe Union-Offset MLE", "Valid CR Family", vmap["V_S1_sep_union"]["s1"]),
        ("Chapman Small-Sample Dual-System CR MLE", "Valid CR Family", vmap["V_S1_chapman_cr"]["s1"]),
        ("Logistic-Link Officer x Lock-Band CR MLE", "Valid CR Family", vmap["V_S1_logit_cap"]["s1"]),
        ("Clinic-Anchored Poisson Incidence Scaling", "Valid CR Family", vmap["V_S1_clinic_anchored"]["s1"]),
        ("Horvitz-Thompson Cell-Week Reconstructed Poisson", "Valid CR Family", vmap["V_S1_ht_weighted"]["s1"]),
        ("Severe-Tier Invariance Scaling (EHS Severe Anchor)", "Valid CR Family", vmap["V_S1_sev_invariance"]["s1"]),
        ("Linear Additive Batch-Mix CR with Lock Calendar", "Valid CR Family", vmap["V_S1_linear_mix_cr"]["s1"]),
        ("Officer-Only CR Omitting Lock Calendar (Biased)", "Rejected (Biased)", rmap["officer_only_nolock"]["s1"]),
        ("Naive Deduplicated EHS U Clinic Union (No Missed-by-Both)", "Rejected (Biased)", rmap["ofs_S1"]["s1"]),
        ("Naive Raw EHS Cell-FE Poisson (Ignores Suppression)", "Rejected (Biased)", rmap["rigorous"]["s1"]),
        ("Trailing 2026 Raw EHS Rate Carried Flat", "Rejected (Biased)", rmap["direct"]["s1"]),
    ]
    for idx_e, (ename, eclass, s1d) in enumerate(cr_rows):
        rr = 17 + idx_e
        ws3.cell(row=rr, column=1, value=ename)
        ws3.cell(row=rr, column=2, value=eclass)
        ws3.cell(row=rr, column=3, value=s1d["PUMP-02"])
        ws3.cell(row=rr, column=4, value=s1d["VALV-01"])
        ws3.cell(row=rr, column=5, value=s1d["GEAR-04"])
        ws3.cell(row=rr, column=6, value=s1d["SEAL-07"])
        _style_data_row(ws3, rr, len(cr_hdr), {3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00"}, is_total=(idx_e == 0), left_cols=(1, 2))
    _set_widths(ws3, [46, 28, 16, 18, 20, 18, 16, 12, 12, 16, 16])
    _page_setup(ws3, "A6")

    # =========================================================================
    # Sheet 4: S2_Cognitive_Attrition (4-for-4 undefeated structure!)
    # =========================================================================
    ws4 = wb.create_sheet("S2_Cognitive_Attrition")
    _banner(
        ws4,
        "Independent Step 2: 2027 Cognitive Assembly Error Rate via Survivor-Cohort Attrition and Learning Curve",
        f"Fitted on {ctrl['badge_clean_rows']:,} clean badge shifts, {ctrl['cert_count']} certifications, and {ctrl['qa_defect_rows']:,} QA assembly defects",
    )
    ws4["A4"] = "Veteran Floor (err_asym)"
    ws4["B4"] = fp["s2"]["err_asym"]
    ws4["C4"] = "Novice Excess (err_nov)"
    ws4["D4"] = fp["s2"]["err_nov"]
    ws4["E4"] = "Scale tau (shifts)"
    ws4["F4"] = fp["s2"]["tau_shifts"]
    ws4["G4"] = "Pooled Plant Attrition"
    ws4["H4"] = fp["s2"]["q_pool_pct"] / 100.0
    for col_l, nf in (("B", "0.0000"), ("D", "0.0000"), ("F", "0.00"), ("H", "0.0%")):
        ws4[f"{col_l}4"].number_format = nf
        ws4[f"{col_l}4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for col_l in ("A", "C", "E", "G"):
        ws4[f"{col_l}4"].font = Font(name="Calibri", size=9, bold=True, color=MUTED)

    hdr4 = [
        "Cell ID", "Assembly Cell Name", "Dec-2026 Active Seats", "Planned 2027 Seats",
        "Net Seat Expansion", "Fitted Annual Attrition (q_c)", "Projected 2027 Cog Error Rate",
        "Band Low", "Band High", "Trailing 2026 QA Rate", "Zero-Attrition Aging (Rigorous)",
        "Expected 2027 QA Defects",
    ]
    for ci, htxt in enumerate(hdr4, 1):
        ws4.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws4, 5, len(hdr4))

    for i, c in enumerate(order):
        r = 6 + i
        rec = cells[c]
        ws4.cell(row=r, column=1, value=c)
        ws4.cell(row=r, column=2, value=rec["cell_name"])
        ws4.cell(row=r, column=3, value=rec["active_seats_dec_2026"])
        ws4.cell(row=r, column=4, value=rec["planned_seats_2027"])
        ws4.cell(row=r, column=5, value=f"=D{r}-C{r}")
        ws4.cell(row=r, column=6, value=rec["s2_attrition_pct"] / 100.0)
        ws4.cell(row=r, column=7, value=rec["s2_cog_exact"])
        ws4.cell(row=r, column=8, value=rec["s2_band"][0])
        ws4.cell(row=r, column=9, value=rec["s2_band"][1])
        ws4.cell(row=r, column=10, value=rec["direct_s2"])
        ws4.cell(row=r, column=11, value=rec["rigorous_s2"])
        ws4.cell(row=r, column=12, value=f"=G{r}*Cell_Designations_2027!C{r}/1000")
        _style_data_row(ws4, r, len(hdr4), {
            3: "#,##0", 4: "#,##0", 5: "+#,##0;-#,##0;0", 6: "0.0%",
            7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "#,##0.0",
        })
    ws4.cell(row=13, column=1, value="TOTAL / WTD")
    ws4.cell(row=13, column=2, value="Gothenburg Plant")
    ws4.cell(row=13, column=3, value="=SUM(C6:C12)")
    ws4.cell(row=13, column=4, value="=SUM(D6:D12)")
    ws4.cell(row=13, column=5, value="=SUM(E6:E12)")
    ws4.cell(row=13, column=7, value="=SUMPRODUCT(G6:G12,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws4.cell(row=13, column=12, value="=SUM(L6:L12)")
    _style_data_row(ws4, 13, len(hdr4), {3: "#,##0", 4: "#,##0", 5: "+#,##0;-#,##0;0", 7: "0.00", 12: "#,##0.0"}, is_total=True)
    _set_widths(ws4, [13, 30, 13, 13, 12, 15, 15, 11, 11, 14, 15, 15])
    _page_setup(ws4, "A6")

    # =========================================================================
    # Sheet 5: S3_Tooling_A8_Tail (LIVE 52-week Excel A(8) calculation in rows 18-381!)
    # =========================================================================
    ws5 = wb.create_sheet("S3_Tooling_A8_Tail")
    _banner(
        ws5,
        "Independent Step 3: 2027 Hand-Arm Tooling Rate via Debiased Bearing Wear and Convex A(8) Campaign Tail",
        f"Fitted on {ctrl['spot_check_rows']:,} spot-checks linked to {ctrl['maint_wo_overhaul_rows']:,} PREVENTIVE_OVERHAUL orders ({fp['s3']['frac_sc_post18_pct']:.1f}% within 18d post-overhaul; R^2={fp['s3']['r2_wear_ov']:.3f}) and {ctrl['vib_incident_rows']:,} vibration incidents ({ctrl['draft_projects_dropped']} DRAFT_2026 plans dropped)",
    )
    ws5["A4"] = "Wear a0 / c_wear / p_wear"
    ws5["B4"] = fp["s3"]["a0"]
    ws5["C4"] = fp["s3"]["c_wear"]
    ws5["D4"] = fp["s3"]["p_wear"]
    ws5["E4"] = "Dose r_base / k_dose"
    ws5["F4"] = fp["s3"]["r_base"]
    ws5["G4"] = fp["s3"]["k_dose"]
    ws5["H4"] = "A(8) Thresh / p_dose"
    ws5["I4"] = fp["s3"]["a8_thresh"]
    ws5["J4"] = fp["s3"]["p_dose"]
    for col_l in ("B", "C", "D", "F", "G", "I", "J"):
        ws5[f"{col_l}4"].number_format = "0.0000"
        ws5[f"{col_l}4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for col_l in ("A", "E", "H"):
        ws5[f"{col_l}4"].font = Font(name="Calibri", size=9, bold=True, color=MUTED)

    hdr5 = [
        "Cell ID", "Assembly Cell Name", "Approved Plan ID", "2027 Overhaul Int (d)",
        "Raw Spot-Check Mean", "2027 Mean Trigger (h)", "2027 Peak Trigger (h)",
        "2027 Mean A(8)", "2027 Peak A(8)", "Projected 2027 Tool Vib Rate",
        "Band Low", "Band High", "Mean-A(8) Plug-In (OFS)", "Linear Hours (Rigorous)",
        "Expected 2027 Vib Events",
    ]
    for ci, htxt in enumerate(hdr5, 1):
        ws5.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws5, 5, len(hdr5))

    # Populate 52-week live approved schedule block first (rows 18..381) so summary col J uses live =AVERAGE()!
    ws5["A16"] = "Approved 2027 52-Week Live Bearing-Wear & ISO 5349 A(8) Dose-Response Schedule (364 Cell-Weeks)"
    ws5["A16"].font = Font(name="Calibri", size=11, bold=True, color=NAVY)
    wk_hdr = [
        "Cell ID", "Week", "Overhaul Week", "Tool Age u (days)", "Fitted a_hv (m/s^2)",
        "Planned Trigger T (h/shift)", "Daily Dose A(8) (m/s^2)", "Excess A(8)", "Weekly Vib Rate (/1k hrs)",
    ]
    for ci, htxt in enumerate(wk_hdr, 1):
        ws5.cell(row=17, column=ci, value=htxt)
    _hdr_style(ws5, 17, len(wk_hdr))

    sched_27 = fig["s3_2027_sched"]
    cell_wk_ranges = {}
    cur_r = 18
    for c in order:
        r_start = cur_r
        sc = sched_27[c]
        for w_i in range(52):
            ws5.cell(row=cur_r, column=1, value=c)
            ws5.cell(row=cur_r, column=2, value=w_i + 1)
            ws5.cell(row=cur_r, column=3, value="YES" if sc["overhaul_wk"][w_i] else "NO")
            ws5.cell(row=cur_r, column=4, value=sc["u_wk"][w_i])
            ws5.cell(row=cur_r, column=5, value=f"=$B$4+$C$4*((D{cur_r}/180)^$D$4)")
            ws5.cell(row=cur_r, column=6, value=sc["t_wk"][w_i])
            ws5.cell(row=cur_r, column=7, value=f"=E{cur_r}*SQRT(F{cur_r}/8)")
            ws5.cell(row=cur_r, column=8, value=f"=MAX(G{cur_r}-$I$4,0)")
            ws5.cell(row=cur_r, column=9, value=f"=$F$4+$G$4*(H{cur_r}^$J$4)")
            _style_data_row(ws5, cur_r, len(wk_hdr), {
                2: "0", 4: "0.0", 5: "0.000", 6: "0.000", 7: "0.000", 8: "0.000", 9: "0.00",
            }, left_cols=(1, 3))
            cur_r += 1
        cell_wk_ranges[c] = (r_start, cur_r - 1)

    for i, c in enumerate(order):
        r = 6 + i
        rec = cells[c]
        rs, re_ = cell_wk_ranges[c]
        ws5.cell(row=r, column=1, value=c)
        ws5.cell(row=r, column=2, value=rec["cell_name"])
        ws5.cell(row=r, column=3, value=rec["s3_plan_id"])
        ws5.cell(row=r, column=4, value=rec["s3_overhaul_int_2027"])
        ws5.cell(row=r, column=5, value=rec["s3_raw_sc_mean"])
        ws5.cell(row=r, column=6, value=f"=AVERAGE(F{rs}:F{re_})")
        ws5.cell(row=r, column=7, value=f"=MAX(F{rs}:F{re_})")
        ws5.cell(row=r, column=8, value=f"=AVERAGE(G{rs}:G{re_})")
        ws5.cell(row=r, column=9, value=f"=MAX(G{rs}:G{re_})")
        ws5.cell(row=r, column=10, value=f"=AVERAGE(I{rs}:I{re_})")
        ws5.cell(row=r, column=11, value=rec["s3_band"][0])
        ws5.cell(row=r, column=12, value=rec["s3_band"][1])
        ws5.cell(row=r, column=13, value=rmap["ofs_S3"]["s3"][c])
        ws5.cell(row=r, column=14, value=rec["rigorous_s3"])
        ws5.cell(row=r, column=15, value=f"=J{r}*Cell_Designations_2027!C{r}/1000")
        _style_data_row(ws5, r, len(hdr5), {
            4: "0", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00", 9: "0.00",
            10: "0.00", 11: "0.00", 12: "0.00", 13: "0.00", 14: "0.00", 15: "#,##0.0",
        }, left_cols=(1, 2, 3))
    ws5.cell(row=13, column=1, value="TOTAL / WTD")
    ws5.cell(row=13, column=2, value="Gothenburg Plant")
    ws5.cell(row=13, column=10, value="=SUMPRODUCT(J6:J12,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws5.cell(row=13, column=15, value="=SUM(O6:O12)")
    _style_data_row(ws5, 13, len(hdr5), {10: "0.00", 15: "#,##0.0"}, is_total=True)
    _set_widths(ws5, [18, 30, 18, 16, 16, 16, 16, 14, 15, 16, 11, 11, 16, 16, 16])
    _page_setup(ws5, "A6")

    # =========================================================================
    # Sheet 6: Falsification_2026
    # =========================================================================
    ws6 = wb.create_sheet("Falsification_2026")
    _banner(
        ws6,
        "Native-Unit 2026 Held-Out Falsification Diagnostics (Zero 2027 Outcomes Observed)",
        "Models trained strictly through 2025-12-31 evaluated out-of-time on 2026 Gothenburg actuals (proper-scoring MSE/Brier & linear MAE/RMSE)",
    )
    hdr6 = [
        "Model / Route", "F1: 2026 Cell-Band MSD MSE", "F2: 2026 Badge-Exit Brier MSE",
        "F3: 2026 Cell-Month Vib MSE", "Composite Error Ratio (vs Golden)",
        "F1 MSD MAE (/1k hrs)", "F2 Exit MAE", "F3 Vib RMSE (/1k hrs)", "Model Selection Verdict",
    ]
    for ci, htxt in enumerate(hdr6, 1):
        ws6.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws6, 5, len(hdr6))

    route_labels = [
        ("golden", "Golden Dual-System CR + Survivor Attrition + Debiased Wear & Convex A(8) Tail"),
        ("ofs", "Single-Fact Shortcuts (Naive EHS U Clinic Union + Pooled Attrition + Mean-A(8) Plug-In)"),
        ("rigorous", "Rigorous Standard Route (Raw EHS FE-Poisson + Zero-Attrition Aging + Linear Tool-Hours)"),
        ("over", "Over-Corrected Generous Route (Worst-Stratum Inflated Capture + High Attrition + Over-Vib)"),
        ("cutoff", "Cutoff Route (Heavy-Share Step Cut + Binary Novice Cut + Trigger-Hour Step Cut)"),
        ("direct", "Direct Trailing Route (2025/2026 Trailing EHS/QA/Vibration Rates)"),
    ]
    for i, (rk, rlab) in enumerate(route_labels):
        r = 6 + i
        ws6.cell(row=r, column=1, value=rlab)
        ws6.cell(row=r, column=2, value=fal["f1_mse"][rk])
        ws6.cell(row=r, column=3, value=fal["f2_mse"][rk])
        ws6.cell(row=r, column=4, value=fal["f3_mse"][rk])
        ws6.cell(row=r, column=5, value=f"=((B{r}/$B$6)+(C{r}/$C$6)+(D{r}/$D$6))/3")
        ws6.cell(row=r, column=6, value=fal["f1_mae"][rk])
        ws6.cell(row=r, column=7, value=fal["f2_mae"][rk])
        ws6.cell(row=r, column=8, value=fal["f3_rmse"][rk])
        ws6.cell(row=r, column=9, value=f'=IF(E{r}<=1.8,"Selected - Passes All 3 Checks","Rejected - Fails Held-Out 2026 Checks")')
        _style_data_row(ws6, r, len(hdr6), {
            2: "0.000", 3: "0.0000", 4: "0.000", 5: '0.00"x"',
            6: "0.000", 7: "0.000", 8: "0.000",
        }, is_total=(rk == "golden"), left_cols=(1, 9))
    _set_widths(ws6, [66, 18, 18, 18, 18, 16, 14, 16, 34])
    _page_setup(ws6, "A6")

    # =========================================================================
    # Sheet 7: Sensitivity_Variants
    # =========================================================================
    ws7 = wb.create_sheet("Sensitivity_Variants")
    _banner(
        ws7,
        f"Blind Cross-Specification Variant Battery ({fig['n_variants']} Named Variants; {fig['cartesian']['n_flips']}/{fig['cartesian']['n_combos']:,} Cartesian Call Flips; {fig['cartesian']['n_channel_flips']} Primary-Channel Flips)",
        "Every valid specification across all 3 steps preserves the exact 4 Redesign / 3 Monitoring designation slate and all 4 primary risk channels",
    )
    hdr7 = ["Variant ID"] + [f"{c} Total" for c in order] + ["Redesign Count", "Call Match vs Golden"]
    for ci, htxt in enumerate(hdr7, 1):
        ws7.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws7, 5, len(hdr7))

    ws7.cell(row=6, column=1, value="GOLDEN_BASE")
    for j, c in enumerate(order, 2):
        ws7.cell(row=6, column=j, value=f"=Cell_Designations_2027!G{4+j}")
    ws7.cell(row=6, column=9, value='=COUNTIF(B6:H6,">="&Executive_Summary!$B$4)')
    ws7.cell(row=6, column=10, value="REFERENCE")
    _style_data_row(ws7, 6, len(hdr7), {j: "0.00" for j in range(2, 9)} | {9: "0"}, is_total=True, left_cols=(1, 10))

    for i, (vk, vv) in enumerate(fig["variants"].items()):
        r = 7 + i
        ws7.cell(row=r, column=1, value=vk)
        for j, c in enumerate(order, 2):
            ws7.cell(row=r, column=j, value=vv["tot"][c])
        ws7.cell(row=r, column=9, value=f'=COUNTIF(B{r}:H{r},">="&Executive_Summary!$B$4)')
        ws7.cell(
            row=r, column=10,
            value=f'=IF(AND(B{r}>=20,C{r}>=20,D{r}>=20,E{r}>=20,F{r}<20,G{r}<20,H{r}<20),"EXACT MATCH","FLIP")',
        )
        _style_data_row(ws7, r, len(hdr7), {j: "0.00" for j in range(2, 9)} | {9: "0"}, left_cols=(1, 10))
    _set_widths(ws7, [26] + [13] * 7 + [15, 18])
    _page_setup(ws7, "A7")

    wb.save(GOLDEN_XLSX)
    postprocess.normalize_ooxml(
        GOLDEN_XLSX,
        creator="Maria Berglund",
        last_by="Maria Berglund",
        company="Lindholmen Precision Assembly AB",
        created="2026-12-30T09:15:00Z",
        modified="2026-12-30T14:40:00Z",
        excel=True,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        "lpa_ergonomic_redesign_2027.xlsx": dt.datetime(2026, 12, 30, 15, 40, 18, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Stockholm")
    print(f"Built {GOLDEN_XLSX} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
