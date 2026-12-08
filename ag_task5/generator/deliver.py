#!/usr/bin/env python3
"""Build realistic analyst-grade golden workbook lpa_ergonomic_redesign_2027.xlsx and golden.zip for ag_task5 v2."""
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


def _style_data_row(ws, row_idx, n_cols, num_fmts=None, is_total=False):
    fill = PatternFill("solid", fgColor=SOFT_BG if (is_total or row_idx % 2 == 1) else WHITE)
    font = Font(name="Calibri", size=10, bold=is_total, color=INK)
    border = TOTAL_BORDER if is_total else GRID_BORDER
    for col_i in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=col_i)
        cell.fill = fill
        cell.font = font
        cell.border = border
        cell.alignment = Alignment(horizontal="right" if col_i > 2 else "left", vertical="center")
        if num_fmts and col_i in num_fmts:
            cell.number_format = num_fmts[col_i]


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    cells = fig["cells"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    wb = openpyxl.Workbook()

    # =========================================================================
    # Sheet 1: Executive_Summary (decision call + live formulas linked to Cell_Designations_2027 + chart)
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    _banner(
        ws1,
        "Designate PUMP-02, VALV-01, SEAL-07, and ACTU-03 for Mandatory Workstation Redesign",
        "Lindholmen Precision Assembly AB | 2027 Gothenburg Workplace Ergonomics Inspection Filing (Standard LPA-ERG-2027)",
    )
    ws1["A3"] = (
        "Recommendation: Designate PUMP-02, VALV-01, SEAL-07, and ACTU-03 for Mandatory Workstation Redesign (>= 20.00 events "
        "per 1,000 planned 2027 operator-hours) and retain SENS-05, GEAR-04, and HYDR-06 on Routine Ergonomic Monitoring."
    )
    ws1["A3"].font = Font(name="Calibri", size=10, bold=True, color=INK)

    # KPI control row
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
        "Margin vs Line", "2027 Designation", "Expected 2027 Events",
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
        ws1.cell(row=r, column=10, value=f"=F{r}*Cell_Designations_2027!C{src_r}/1000")
        _style_data_row(ws1, r, len(hdr1), {3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "+0.00;-0.00;0.00", 10: "#,##0.0"})
        # Highlight designation cell
        des_cell = ws1.cell(row=r, column=9)
        is_red = cells[c]["designation"] == "Mandatory Workstation Redesign"
        des_cell.fill = PatternFill("solid", fgColor=RED_BG if is_red else GRN_BG)
        des_cell.font = Font(name="Calibri", size=10, bold=True, color=RED_FG if is_red else GRN_FG)
        des_cell.alignment = Alignment(horizontal="center", vertical="center")

    # Plant weighted-average / total row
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
    ws1.cell(row=r_tot, column=10, value="=SUM(J7:J13)")
    _style_data_row(ws1, r_tot, len(hdr1), {3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "+0.00;-0.00;0.00", 10: "#,##0.0"}, is_total=True)

    # Stacked bar chart decomposing 2027 ergonomic risk by independent step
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
    chart.width = 22
    chart.height = 11
    ws1.add_chart(chart, "A16")
    _set_widths(ws1, [14, 32, 16, 16, 16, 16, 14, 15, 30, 18])
    _page_setup(ws1, "A7")

    # =========================================================================
    # Sheet 2: Cell_Designations_2027 (master linked reconciliation across S1, S2, S3)
    # =========================================================================
    ws2 = wb.create_sheet("Cell_Designations_2027")
    _banner(
        ws2,
        "2027 Gothenburg Assembly Cell Ergonomic Risk Reconciliation and Uncertainty Bands",
        "All rates linked live to independent step sheets S1_MSD_Overhead_Torque, S2_Cognitive_Attrition, and S3_Tooling_Slippage",
    )
    hdr2 = [
        "Cell ID", "Assembly Cell Name", "Planned 2027 Operator-Hours",
        "MSD Rate (S1)", "Cognitive Error (S2)", "Tooling Vib (S3)",
        "Total Risk Rate (2027)", "Band Low (Total)", "Band High (Total)",
        "Margin vs 20.00", "2027 Designation", "Direct Route Total", "Rigorous Route Total",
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
        ws2.cell(row=r, column=4, value=f"=S1_MSD_Overhead_Torque!I{r}")
        ws2.cell(row=r, column=5, value=f"=S2_Cognitive_Attrition!G{r}")
        ws2.cell(row=r, column=6, value=f"=S3_Tooling_Slippage!I{r}")
        ws2.cell(row=r, column=7, value=f"=SUM(D{r}:F{r})")
        ws2.cell(row=r, column=8, value=rec["total_band"][0])
        ws2.cell(row=r, column=9, value=rec["total_band"][1])
        ws2.cell(row=r, column=10, value=f"=G{r}-Executive_Summary!$B$4")
        ws2.cell(row=r, column=11, value=f'=IF(G{r}>=Executive_Summary!$B$4,"Mandatory Workstation Redesign","Routine Ergonomic Monitoring")')
        ws2.cell(row=r, column=12, value=rec["direct_total"])
        ws2.cell(row=r, column=13, value=rec["rigorous_total"])
        _style_data_row(ws2, r, len(hdr2), {
            3: "#,##0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00",
            8: "0.00", 9: "0.00", 10: "+0.00;-0.00;0.00", 12: "0.00", 13: "0.00",
        })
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
    ws2.cell(row=r_t2, column=12, value="=SUMPRODUCT(L6:L12,C6:C12)/C13")
    ws2.cell(row=r_t2, column=13, value="=SUMPRODUCT(M6:M12,C6:C12)/C13")
    _style_data_row(ws2, r_t2, len(hdr2), {
        3: "#,##0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00",
        8: "0.00", 9: "0.00", 10: "+0.00;-0.00;0.00", 12: "0.00", 13: "0.00",
    }, is_total=True)
    _set_widths(ws2, [13, 30, 16, 13, 14, 13, 14, 12, 12, 14, 29, 14, 14])
    _page_setup(ws2, "A6")

    # =========================================================================
    # Sheet 3: S1_MSD_Overhead_Torque (Step 1 exact live Poisson hazard formula!)
    # =========================================================================
    ws3 = wb.create_sheet("S1_MSD_Overhead_Torque")
    _banner(
        ws3,
        "Independent Step 1: 2027 Musculoskeletal Overexertion Rate via Individual Operator-SKU Overhead Torque",
        f"Poisson MLE fitted on {ctrl['mes_clean_rows']:,} clean MES work orders and {ctrl['ehs_incident_rows']:,} EHS MSD incidents (2024-2026)",
    )
    ws3["A4"] = "Fitted Base Rate (beta_0)"
    ws3["B4"] = fp["s1"]["beta_0"]
    ws3["C4"] = "Neutral Mass Slope (beta_m)"
    ws3["D4"] = fp["s1"]["beta_m"]
    ws3["E4"] = "Overhead Torque Slope (beta_t)"
    ws3["F4"] = fp["s1"]["beta_t"]
    for col_l in ("B", "D", "F"):
        ws3[f"{col_l}4"].number_format = "0.0000"
        ws3[f"{col_l}4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for col_l in ("A", "C", "E"):
        ws3[f"{col_l}4"].font = Font(name="Calibri", size=9, bold=True, color=MUTED)

    hdr3 = [
        "Cell ID", "Assembly Cell Name", "2027 Fixture Offset (cm)",
        "Mean Eff. Mount Height (cm)", "Mean Operator Shoulder (cm)",
        "Mean Neutral Mass Load", "Mean Paired Overhead Torque",
        "Trailing 2026 MSD Rate", "Projected 2027 MSD Rate",
        "Band Low", "Band High", "Mass-Only GLM (Rigorous)", "Expected 2027 MSD Events",
    ]
    for ci, htxt in enumerate(hdr3, 1):
        ws3.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws3, 5, len(hdr3))

    for i, c in enumerate(order):
        r = 6 + i
        rec = cells[c]
        ws3.cell(row=r, column=1, value=c)
        ws3.cell(row=r, column=2, value=rec["cell_name"])
        ws3.cell(row=r, column=3, value=rec["fixture_offset_2027_cm"])
        ws3.cell(row=r, column=4, value=rec["mean_eff_mount_cm_2027"])
        ws3.cell(row=r, column=5, value=rec["mean_shoulder_cm_2027"])
        ws3.cell(row=r, column=6, value=rec["mean_mass_load_2027"])
        ws3.cell(row=r, column=7, value=rec["mean_ovh_torque_2027"])
        ws3.cell(row=r, column=8, value=rec["direct_s1"])
        # Exact linear expectation of Poisson hazard: b0 + bm * mean(mass_load) + bt * mean(ovh_torque)!
        ws3.cell(row=r, column=9, value=f"=$B$4+$D$4*F{r}+$F$4*G{r}")
        ws3.cell(row=r, column=10, value=rec["s1_band"][0])
        ws3.cell(row=r, column=11, value=rec["s1_band"][1])
        ws3.cell(row=r, column=12, value=rec["rigorous_s1"])
        ws3.cell(row=r, column=13, value=f"=I{r}*Cell_Designations_2027!C{r}/1000")
        _style_data_row(ws3, r, len(hdr3), {
            3: "+0.0;-0.0;0.0", 4: "0.0", 5: "0.0", 6: "0.000", 7: "0.00",
            8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00", 13: "#,##0.0",
        })
    ws3.cell(row=13, column=1, value="TOTAL / WTD")
    ws3.cell(row=13, column=2, value="Gothenburg Plant")
    ws3.cell(row=13, column=9, value="=SUMPRODUCT(I6:I12,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    ws3.cell(row=13, column=13, value="=SUM(M6:M12)")
    _style_data_row(ws3, 13, len(hdr3), {9: "0.00", 13: "#,##0.0"}, is_total=True)
    _set_widths(ws3, [13, 30, 14, 15, 15, 14, 15, 14, 14, 11, 11, 14, 15])
    _page_setup(ws3, "A6")

    # =========================================================================
    # Sheet 4: S2_Cognitive_Attrition (Step 2 attrition + learning curve)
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
    # Sheet 5: S3_Tooling_Slippage (Step 3 exact live commissioning slippage & hazard blend!)
    # =========================================================================
    ws5 = wb.create_sheet("S3_Tooling_Slippage")
    _banner(
        ws5,
        "Independent Step 3: 2027 Hand-Arm Tooling Vibration Rate via Interlock x PLC Commissioning Slippage",
        f"Fitted on {ctrl['retrofit_rows']} completed retrofits (2022-2026) and {ctrl['vib_incident_rows']:,} vibration incidents ({ctrl['draft_projects_dropped']} DRAFT_2026 rows dropped)",
    )
    ws5["A4"] = "Legacy Pneumatic Rate"
    ws5["B4"] = fp["s3"]["r_legacy"]
    ws5["C4"] = "DC Nutrunner Rate"
    ws5["D4"] = fp["s3"]["r_dc"]
    ws5["E4"] = "Slip Intercept / Interlock"
    ws5["F4"] = fp["s3"]["coef_intercept"]
    ws5["G4"] = fp["s3"]["coef_interlock"]
    ws5["H4"] = "PLC / Interlock*PLC"
    ws5["I4"] = fp["s3"]["coef_plc"]
    ws5["J4"] = fp["s3"]["coef_interlock_plc"]
    for col_l, nf in (("B", "0.00"), ("D", "0.00"), ("F", "0.0000"), ("G", "0.0000"), ("I", "0.0000"), ("J", "0.0000")):
        ws5[f"{col_l}4"].number_format = nf
        ws5[f"{col_l}4"].font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    for col_l in ("A", "C", "E", "H"):
        ws5[f"{col_l}4"].font = Font(name="Calibri", size=9, bold=True, color=MUTED)

    hdr5 = [
        "Cell ID", "Assembly Cell Name", "Approved 2027 Work Type", "Safety Interlock",
        "PLC Valid. Steps", "Planned Comm. Date", "Fitted Slip (Months)",
        "2027 Legacy Tool Share", "Projected 2027 Tool Vib Rate",
        "Band Low", "Band High", "Scheduled Date Rate (Direct)", "Plant-Mean Slip Rate (Rigorous)",
    ]
    for ci, htxt in enumerate(hdr5, 1):
        ws5.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws5, 5, len(hdr5))

    for i, c in enumerate(order):
        r = 6 + i
        rec = cells[c]
        is_ret = rec["s3_work_type"] != "NO_TOOL_CHANGE"
        ws5.cell(row=r, column=1, value=c)
        ws5.cell(row=r, column=2, value=rec["cell_name"])
        ws5.cell(row=r, column=3, value=rec["s3_work_type"])
        ws5.cell(row=r, column=4, value=rec["s3_interlock"])
        ws5.cell(row=r, column=5, value=rec["s3_plc_steps"])
        ws5.cell(row=r, column=6, value=rec["s3_planned_date"])
        if is_ret:
            ws5.cell(row=r, column=7, value=f"=$F$4+$G$4*D{r}+$I$4*E{r}+$J$4*D{r}*E{r}")
            # Planned day of year: DATEVALUE(F_r) - DATE(2027,1,1) + 1
            ws5.cell(row=r, column=8, value=f"=MIN(1,MAX(0,(DATEVALUE(F{r})-DATE(2027,1,1)+1+G{r}*30.4375)/365))")
        else:
            ws5.cell(row=r, column=7, value=0.0)
            ws5.cell(row=r, column=8, value=rec["s3_legacy_share_2027"])
        # Exact blended hazard formula!
        ws5.cell(row=r, column=9, value=f"=H{r}*$B$4+(1-H{r})*$D$4")
        ws5.cell(row=r, column=10, value=rec["s3_band"][0])
        ws5.cell(row=r, column=11, value=rec["s3_band"][1])
        ws5.cell(row=r, column=12, value=rec["direct_s3"])
        ws5.cell(row=r, column=13, value=rec["rigorous_s3"])
        _style_data_row(ws5, r, len(hdr5), {
            4: "0", 5: "0", 7: "0.00", 8: "0.0%", 9: "0.00",
            10: "0.00", 11: "0.00", 12: "0.00", 13: "0.00",
        })
    ws5.cell(row=13, column=1, value="TOTAL / WTD")
    ws5.cell(row=13, column=2, value="Gothenburg Plant")
    ws5.cell(row=13, column=9, value="=SUMPRODUCT(I6:I12,Cell_Designations_2027!C6:C12)/SUM(Cell_Designations_2027!C6:C12)")
    _style_data_row(ws5, 13, len(hdr5), {9: "0.00"}, is_total=True)
    _set_widths(ws5, [13, 30, 20, 11, 11, 14, 12, 13, 14, 11, 11, 14, 15])
    _page_setup(ws5, "A6")

    # =========================================================================
    # Sheet 6: Falsification_2026 (native-unit 2026 held-out model selection F1-F3)
    # =========================================================================
    ws6 = wb.create_sheet("Falsification_2026")
    _banner(
        ws6,
        "Native-Unit 2026 Held-Out Falsification Diagnostics (Zero 2027 Outcomes Observed)",
        "Models trained strictly on 2024-2025 (and 2022-2025 retrofits) evaluated out-of-time on 2026 actuals",
    )
    hdr6 = [
        "Model / Route", "F1: 2026 Cell x Stature MSD MAE (/1k hrs)", "F2: 2026 Cell Cog Error MAE (/1k hrs)",
        "F3: 2026 Retrofit Slippage RMSE (mo)", "Composite Error Ratio (vs Golden)", "Model Selection Verdict",
    ]
    for ci, htxt in enumerate(hdr6, 1):
        ws6.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws6, 5, len(hdr6))

    route_labels = [
        ("golden", "Golden Paired-Torque + Survivor-Attrition + Interlock-Slippage"),
        ("cutoff", "Cutoff Route (Heavy-Mass Cutoff + Static Roster + Flat 6-mo Slip)"),
        ("ofs", "Single-Fact Shortcuts (Cell-Avg Overhang + Pooled Attrition + Work-Type Slip)"),
        ("rigorous", "Rigorous Standard Route (Mass-Only GLM + Zero-Attrition Aging + Plant-Mean Slip)"),
        ("direct", "Direct Trailing Route (2026 Trailing EHS/QA Rates + Scheduled 2027 Dates)"),
        ("over", "Over-Corrected Generous Route (Mount>142cm + Max Attrition + No 2027 Retrofit)"),
    ]
    for i, (rk, rlab) in enumerate(route_labels):
        r = 6 + i
        ws6.cell(row=r, column=1, value=rlab)
        ws6.cell(row=r, column=2, value=fal["f1_mae"][rk])
        ws6.cell(row=r, column=3, value=fal["f2_mae"][rk])
        ws6.cell(row=r, column=4, value=fal["f3_rmse_mo"][rk])
        ws6.cell(row=r, column=5, value=f"=((B{r}/$B$6)+(C{r}/$C$6)+(D{r}/$D$6))/3")
        ws6.cell(row=r, column=6, value=f'=IF(E{r}<=1.5,"Selected - Passes All 3 Checks","Rejected - Fails Held-Out 2026 Checks")')
        _style_data_row(ws6, r, len(hdr6), {2: "0.00", 3: "0.00", 4: "0.00", 5: "0.00\"x\""}, is_total=(rk == "golden"))
    _set_widths(ws6, [58, 22, 22, 22, 18, 34])
    _page_setup(ws6, "A6")

    # =========================================================================
    # Sheet 7: Sensitivity_Variants (all blind cross-specification variants -> 0 flips!)
    # =========================================================================
    ws7 = wb.create_sheet("Sensitivity_Variants")
    _banner(
        ws7,
        f"Blind Cross-Specification Variant Battery ({fig['n_variants']} Named Variants; {fig['cartesian']['n_flips']}/{fig['cartesian']['n_combos']:,} Cartesian Call Flips)",
        "Every valid specification preserves the exact 4 Redesign / 3 Monitoring designation slate",
    )
    hdr7 = ["Variant ID"] + [f"{c} Total" for c in order] + ["Redesign Count", "Call Match vs Golden"]
    for ci, htxt in enumerate(hdr7, 1):
        ws7.cell(row=5, column=ci, value=htxt)
    _hdr_style(ws7, 5, len(hdr7))

    # Row 6 = Golden reference
    ws7.cell(row=6, column=1, value="GOLDEN_BASE")
    for j, c in enumerate(order, 2):
        ws7.cell(row=6, column=j, value=f"=Cell_Designations_2027!G{4+j}")
    ws7.cell(row=6, column=9, value='=COUNTIF(B6:H6,">="&Executive_Summary!$B$4)')
    ws7.cell(row=6, column=10, value="REFERENCE")
    _style_data_row(ws7, 6, len(hdr7), {j: "0.00" for j in range(2, 9)} | {9: "0"}, is_total=True)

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
        _style_data_row(ws7, r, len(hdr7), {j: "0.00" for j in range(2, 9)} | {9: "0"})
    _set_widths(ws7, [26] + [13] * 7 + [15, 18])
    _page_setup(ws7, "A7")

    wb.save(GOLDEN_XLSX)
    postprocess.normalize_ooxml(
        GOLDEN_XLSX,
        creator="Maria Berglund",
        last_by="Maria Berglund",
        company="Lindholmen Precision Assembly AB",
        created="2027-01-04T09:15:00Z",
        modified="2027-01-04T14:40:00Z",
        excel=True,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        "lpa_ergonomic_redesign_2027.xlsx": dt.datetime(2027, 1, 4, 15, 40, 18, tzinfo=CET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Stockholm")
    print(f"Built {GOLDEN_XLSX} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
