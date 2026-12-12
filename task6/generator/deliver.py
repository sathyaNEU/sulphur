#!/usr/bin/env python3
"""task6/generator/deliver.py (Architecture 15): Build the two requested golden deliverables
under task6/golden/ strictly from generator/figures.json:
  1. danube_fy2028_reliability_model.xlsx (7 domain-native formula-linked tabs + chart, via postprocess.normalize_ooxml)
  2. danube_fy2028_committee_briefing.pptx (4 executive slides + 2 matplotlib charts Software=None, via postprocess.normalize_pptx)
Zero house-template Step1/2/3 tab names, zero em/en dashes, distinct post-as_of container stamps.
"""
import io
import json
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402

CLASSES = WD.CLASSES

# Palette (custom Danube Mutual: deep navy, slate blue, muted teal, amber, crimson)
HEX_NAVY = "1A334E"
HEX_SLATE = "335675"
HEX_PALE = "EBF1F6"
HEX_ZEBRA = "F7FAFC"
HEX_BORDER = "C7D3DF"
HEX_CEDE_BG = "FBEAE9"
HEX_CO_BG = "FEF6E4"
HEX_RET_BG = "EAF5EE"

THIN = Side(border_style="thin", color=HEX_BORDER)
MED_NAVY = Side(border_style="medium", color=HEX_NAVY)
B_CELL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
B_HDR = Border(left=THIN, right=THIN, top=MED_NAVY, bottom=MED_NAVY)

F_TITLE = Font(name="Calibri", size=14, bold=True, color=HEX_NAVY)
F_SUB = Font(name="Calibri", size=10, italic=True, color="4A5D70")
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=HEX_NAVY)
F_SEC = Font(name="Calibri", size=11, bold=True, color=HEX_SLATE)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=10, color="1F2933")
F_BOLD = Font(name="Calibri", size=10, bold=True, color="1F2933")
F_NOTE = Font(name="Calibri", size=9, italic=True, color="52606D")

FILL_HDR = PatternFill("solid", fgColor=HEX_NAVY)
FILL_PALE = PatternFill("solid", fgColor=HEX_PALE)
FILL_ZEBRA = PatternFill("solid", fgColor=HEX_ZEBRA)
FILL_CEDE = PatternFill("solid", fgColor=HEX_CEDE_BG)
FILL_CO = PatternFill("solid", fgColor=HEX_CO_BG)
FILL_RET = PatternFill("solid", fgColor=HEX_RET_BG)


def _style_header(ws, row_idx, ncols):
    ws.row_dimensions[row_idx].height = 24
    for c in range(1, ncols + 1):
        cell = ws.cell(row_idx, c)
        cell.font = F_HDR
        cell.fill = FILL_HDR
        cell.border = B_HDR
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_data_row(ws, row_idx, ncols, fmts=None, fill=None, bold=False):
    ws.row_dimensions[row_idx].height = 19
    for c in range(1, ncols + 1):
        cell = ws.cell(row_idx, c)
        cell.font = F_BOLD if bold else F_BODY
        cell.border = B_CELL
        if fill is not None:
            cell.fill = fill
        elif row_idx % 2 == 1:
            cell.fill = FILL_ZEBRA
        if fmts and c in fmts:
            cell.number_format = fmts[c]
            cell.alignment = Alignment(horizontal="right", vertical="center")
        elif isinstance(cell.value, (int, float)):
            cell.alignment = Alignment(horizontal="right", vertical="center")
        else:
            cell.alignment = Alignment(horizontal="left", vertical="center")


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _call_sentence(fig):
    cede = ", ".join(fig["cede_ordered"])
    co = ", ".join(fig["coinsure_ordered"])
    ret = ", ".join(fig["retain_ordered"])
    return (
        f"For FY2028 under the {WD.BASIS_NAME}, assign {cede} to Cede (Full Reinsurance), "
        f"assign {co} to Co-Insure (50% Quota Share), and assign {ret} to Retain (Self-Insure)."
    )


def build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    C_MAP = fig["classes"]
    CL = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    PHYS = fig["s3_fitted_physics"]
    ordered = sorted(CLASSES, key=lambda c: -C_MAP[c]["total_burden_unrounded"])

    # -------------------------------------------------------------------------
    # TAB 1: Underwriting Call (formula-linked to Tabs 2, 3, 4)
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Underwriting Call"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Danube Industrial Systems Mutual GmbH - FY2028 Process-Equipment Treaty Placement"
    ws1["A1"].font = F_TITLE
    ws1["A2"] = f"Underwriting Basis: {WD.BASIS_NAME} | Archive Close: 31 December 2026 | As-Of: {WD.AS_OF} | Units: EUR thousands per 1,000 unit-years"
    ws1["A2"].font = F_SUB
    ws1["A4"] = _call_sentence(fig)
    ws1["A4"].font = F_CALL
    ws1["A4"].fill = FILL_PALE
    ws1.merge_cells("A4:N4")
    ws1.row_dimensions[4].height = 24

    # Policy parameters block (rows 6-7) referenced by live formulas
    ws1["A6"] = "Weight R1 (EUR k)"
    ws1["B6"] = fig["w1_eur_k"]
    ws1["C6"] = "Weight R2 (EUR k)"
    ws1["D6"] = fig["w2_eur_k"]
    ws1["E6"] = "Weight R3 (EUR k)"
    ws1["F6"] = fig["w3_eur_k"]
    ws1["G6"] = "Retain Line (EUR k)"
    ws1["H6"] = fig["line_retain_eur_k"]
    ws1["I6"] = "Cede Line (EUR k)"
    ws1["J6"] = fig["line_cede_eur_k"]
    for col_i in (1, 3, 5, 7, 9):
        ws1.cell(6, col_i).font = F_BOLD
        ws1.cell(6, col_i).fill = FILL_PALE
    for col_i in (2, 4, 6, 8, 10):
        ws1.cell(6, col_i).font = F_BOLD
        ws1.cell(6, col_i).number_format = "0.00"
        ws1.cell(6, col_i).border = B_CELL

    # Row index lookup in Tabs 2, 3, 4 (all use canonical CLASSES order starting at row 6)
    cls_row = {c: 6 + i for i, c in enumerate(CLASSES)}

    hdr1 = [
        "Rank", "Equipment Class", "R1 Occupancy (/1,000 unit-days)", "R2 Severe Tail (/1,000 claims)",
        "R3 FY2028 SLA (excess hrs/yr)", "R1 Burden (0.55 x R1)", "R2 Burden (1.05 x R2)",
        "R3 Burden (0.60 x R3)", "Composite L_g (EUR k)", "Margin vs 265k", "Margin vs 365k",
        "1,728-Model Min", "1,728-Model Max", "FY2028 Treaty Tier",
    ]
    ws1.append([])  # row 7 blank
    for c_i, h in enumerate(hdr1, 1):
        ws1.cell(8, c_i, h)
    _style_header(ws1, 8, len(hdr1))

    fmts1 = {1: "0", 3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00",
             8: "#,##0.00", 9: "#,##0.00", 10: "+#,##0.00;-#,##0.00;0.00", 11: "+#,##0.00;-#,##0.00;0.00",
             12: "#,##0.00", 13: "#,##0.00"}
    for idx, cls in enumerate(ordered):
        r = 9 + idx
        src_r = cls_row[cls]
        rec = C_MAP[cls]
        ws1.cell(r, 1, idx + 1)
        ws1.cell(r, 2, cls)
        ws1.cell(r, 3, f"='Inspection Occupancy'!I{src_r}")
        ws1.cell(r, 4, f"='Appraisal Severity'!I{src_r}")
        ws1.cell(r, 5, f"='Cycle Load Carryover'!F{src_r}")
        ws1.cell(r, 6, f"=$B$6*C{r}")
        ws1.cell(r, 7, f"=$D$6*D{r}")
        ws1.cell(r, 8, f"=$F$6*E{r}")
        ws1.cell(r, 9, f"=SUM(F{r}:H{r})")
        ws1.cell(r, 10, f"=I{r}-$H$6")
        ws1.cell(r, 11, f"=I{r}-$J$6")
        ws1.cell(r, 12, rec["cart_min_eur_k"])
        ws1.cell(r, 13, rec["cart_max_eur_k"])
        ws1.cell(r, 14, f'=IF(I{r}>=$J$6,"Cede (Full Reinsurance)",IF(I{r}>=$H$6,"Co-Insure (50% Quota Share)","Retain (Self-Insure)"))')
        fill = FILL_CEDE if rec["tier"] == "Cede" else (FILL_CO if rec["tier"] == "Co-Insure" else FILL_RET)
        _style_data_row(ws1, r, len(hdr1), fmts=fmts1, fill=fill, bold=(rec["tier"] == "Cede"))

    # Summary counts row (row 17)
    ws1.cell(17, 2, "Tier Counts (Live Formulas)").font = F_BOLD
    ws1.cell(17, 3, "Cede:")
    ws1.cell(17, 4, '=COUNTIF(N9:N15,"Cede*")')
    ws1.cell(17, 5, "Co-Insure:")
    ws1.cell(17, 6, '=COUNTIF(N9:N15,"Co-Insure*")')
    ws1.cell(17, 7, "Retain:")
    ws1.cell(17, 8, '=COUNTIF(N9:N15,"Retain*")')
    ws1.cell(17, 9, "=AVERAGE(I9:I15)")
    ws1.cell(17, 9).number_format = "#,##0.00"
    for c_i in (3, 4, 5, 6, 7, 8, 9):
        ws1.cell(17, c_i).font = F_BOLD
        ws1.cell(17, c_i).border = B_CELL
        ws1.cell(17, c_i).fill = FILL_PALE
    ws1.cell(19, 1, "Note: All tier designations evaluate unrounded L_g against EUR 265.0k and EUR 365.0k lines. Zero flips occur across all 1,728 Cartesian crosses of the 12 valid models per stream.").font = F_NOTE

    # Native stacked bar chart on Underwriting Call (rows 21-38)
    chart = BarChart()
    chart.type = "bar"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "FY2028 Composite Reliability Loss Burden by Component (EUR k / 1,000 unit-years)"
    chart.x_axis.title = "Equipment Class"
    chart.y_axis.title = "EUR thousands per 1,000 unit-years"
    data_ref = Reference(ws1, min_col=6, max_col=8, min_row=8, max_row=15)
    cats_ref = Reference(ws1, min_col=2, min_row=9, max_row=15)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 22
    chart.height = 11
    ws1.add_chart(chart, "A21")
    ws1.freeze_panes = "C9"
    _set_widths(ws1, [7, 22, 16, 16, 16, 14, 14, 14, 15, 14, 14, 14, 14, 27])

    # -------------------------------------------------------------------------
    # TAB 2: Inspection Occupancy (Step 1)
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Inspection Occupancy")
    ws2["A1"] = "Field Inspection Degraded-State Occupancy (2-State MMPP MLE)"
    ws2["A1"].font = F_TITLE
    ws2["A2"] = "Source: installed_unit_register.csv (5,464 active units, including zero-visit units) + field_diagnostic_inspections_2024_2026.csv (deduplicated on visit_id)"
    ws2["A2"].font = F_SUB
    hdr2 = [
        "Equipment Class", "Active Units", "Zero-Visit Units", "Clean Visits",
        "q01 (/day)", "q10 (/day)", "nu0 (/day)", "nu1 (/day)",
        "R1 Occupancy (/1,000 unit-days)", "Band Low", "Band High", "nu1 / nu0",
        "Raw Visit Share", "Voronoi Half-Int", "LOCF", "Non-Inf CTMC", "Pooled-Ratio MMPP",
    ]
    for c_i, h in enumerate(hdr2, 1):
        ws2.cell(5, c_i, h)
    _style_header(ws2, 5, len(hdr2))
    fmts2 = {2: "#,##0", 3: "#,##0", 4: "#,##0", 5: "0.00000", 6: "0.00000", 7: "0.00000", 8: "0.00000",
             9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "0.00", 13: "#,##0.00", 14: "#,##0.00",
             15: "#,##0.00", 16: "#,##0.00", 17: "#,##0.00"}
    for i, cls in enumerate(CLASSES):
        r = 6 + i
        rec = C_MAP[cls]
        ws2.cell(r, 1, cls)
        ws2.cell(r, 2, rec["active_units"])
        ws2.cell(r, 3, rec["zero_visit_units"])
        ws2.cell(r, 4, rec["clean_visits"])
        ws2.cell(r, 5, rec["s1_q01"])
        ws2.cell(r, 6, rec["s1_q10"])
        ws2.cell(r, 7, rec["s1_nu0"])
        ws2.cell(r, 8, rec["s1_nu1"])
        ws2.cell(r, 9, rec["s1_unrounded"])
        ws2.cell(r, 10, rec["s1_band"][0])
        ws2.cell(r, 11, rec["s1_band"][1])
        ws2.cell(r, 12, f"=H{r}/G{r}")
        ws2.cell(r, 13, rec["s1_direct"])
        ws2.cell(r, 14, rec["s1_voronoi"])
        ws2.cell(r, 15, rec["s1_locf"])
        ws2.cell(r, 16, rec["s1_ctmc_noninf"])
        ws2.cell(r, 17, rec["s1_pooled_ratio"])
        _style_data_row(ws2, r, len(hdr2), fmts=fmts2)
    ws2.cell(14, 1, "Totals").font = F_BOLD
    for col_i in (2, 3, 4):
        col_l = get_column_letter(col_i)
        ws2.cell(14, col_i, f"=SUM({col_l}6:{col_l}12)")
    _style_data_row(ws2, 14, len(hdr2), fmts=fmts2, fill=FILL_PALE, bold=True)
    ws2.cell(16, 1, "Note: Column I stores exact BFGS MMPP MLE stationary occupancy 1,000 * q01 / (q01 + q10). Opposite-signed visit ratios (0.20x Hydraulic Actuators vs 4.65x Switchgear Breakers) explain why Voronoi, LOCF, and non-informative CTMC invert both classes.").font = F_NOTE
    ws2.freeze_panes = "B6"
    _set_widths(ws2, [22, 12, 14, 12, 11, 11, 11, 11, 16, 11, 11, 10, 14, 14, 11, 14, 16])

    # -------------------------------------------------------------------------
    # TAB 3: Appraisal Severity
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Appraisal Severity")
    ws3["A1"] = "Severe Repair-Claim Tail Exceedance (> EUR 85.0k per 1,000 Claims)"
    ws3["A1"].font = F_TITLE
    ws3["A2"] = f"Source: field_appraisal_brackets_2024_2026.csv ({CL['appr_clean_rows']:,} deduplicated claims) + intake_worksheet_assignments.csv + worksheet_reference_schedule.csv (WS_1=16k, WS_2=42k, WS_3=126k)"
    ws3["A2"].font = F_SUB
    hdr3 = [
        "Equipment Class", "Clean Claims", "Obs >85k WS_1", "Obs >85k WS_2", "Obs >85k WS_3",
        "Fitted mu_log", "Fitted sig_log", "Fitted gamma",
        "R2 Tail Rate (/1,000 claims)", "Band Low", "Band High",
        "Empirical >85k", "Pooled IC MLE", "Mid Edition WS_2", "Arm-FE Only", "Location-Only", "Pooled Gamma",
    ]
    for c_i, h in enumerate(hdr3, 1):
        ws3.cell(5, c_i, h)
    _style_header(ws3, 5, len(hdr3))
    fmts3 = {2: "#,##0", 3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "0.0000", 7: "0.0000", 8: "0.0000",
             9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00",
             14: "#,##0.00", 15: "#,##0.00", 16: "#,##0.00", 17: "#,##0.00"}
    for i, cls in enumerate(CLASSES):
        r = 6 + i
        rec = C_MAP[cls]
        ws3.cell(r, 1, cls)
        ws3.cell(r, 2, rec["clean_claims"])
        ws3.cell(r, 3, rec["s2_arm_obs_tail"][0])
        ws3.cell(r, 4, rec["s2_arm_obs_tail"][1])
        ws3.cell(r, 5, rec["s2_arm_obs_tail"][2])
        ws3.cell(r, 6, rec["s2_mu"])
        ws3.cell(r, 7, rec["s2_sig"])
        ws3.cell(r, 8, rec["s2_gam"])
        ws3.cell(r, 9, rec["s2_unrounded"])
        ws3.cell(r, 10, rec["s2_band"][0])
        ws3.cell(r, 11, rec["s2_band"][1])
        ws3.cell(r, 12, rec["s2_direct"])
        ws3.cell(r, 13, rec["s2_pooled_ic"])
        ws3.cell(r, 14, rec["s2_mid_arm"])
        ws3.cell(r, 15, rec["s2_arm_fe"])
        ws3.cell(r, 16, rec["s2_mean_only"])
        ws3.cell(r, 17, rec["s2_pooled_gamma"])
        _style_data_row(ws3, r, len(hdr3), fmts=fmts3)
    ws3.cell(14, 1, "Total Claims")
    ws3.cell(14, 2, "=SUM(B6:B12)")
    _style_data_row(ws3, 14, len(hdr3), fmts=fmts3, fill=FILL_PALE, bold=True)
    ws3.cell(16, 1, f"Randomization check: Edition assignment across classes chi2 = {CL['s2_balance_chi2_cls']:.2f} (p = {CL['s2_balance_p_cls']:.4f}); across adjuster desks chi2 = {CL['s2_balance_chi2_desk']:.2f} (p = {CL['s2_balance_p_desk']:.4f}). Pooled national gamma = {FAL['s2_pooled_gamma_val']:.4f}.").font = F_NOTE
    ws3.freeze_panes = "B6"
    _set_widths(ws3, [22, 13, 13, 13, 13, 12, 12, 12, 15, 11, 11, 13, 13, 15, 12, 13, 13])

    # -------------------------------------------------------------------------
    # TAB 4: Cycle Load Carryover
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Cycle Load Carryover")
    ws4["A1"] = "FY2028 Expected Annual SLA-Breach Excess Disruption Hours (> 2.0 h/day)"
    ws4["A1"].font = F_TITLE
    ws4["A2"] = "Source: daily_load_exceedances_2024_2026.csv + unit_disruption_events_2024_2026.csv + service_batch_log_2024_2026.csv + fy2028_servicing_timetable.csv (ratified 2026-12-10)"
    ws4["A2"].font = F_SUB
    hdr4 = [
        "Equipment Class", "FY2028 Batches", "Hist Main q", "FY2028 Plan q", "Shift (q_28 - q_h)",
        "R3 FY2028 SLA (excess hrs/yr)", "Band Low", "Band High",
        "Hist Empirical SLA", "Class Load Spline", "Pooled Load", "Calendar EMA", "Superseded 09-18",
    ]
    for c_i, h in enumerate(hdr4, 1):
        ws4.cell(5, c_i, h)
    _style_header(ws4, 5, len(hdr4))
    fmts4 = {2: "0", 3: "0.00", 4: "0.00", 5: "+0.00;-0.00;0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00",
             9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00"}
    for i, cls in enumerate(CLASSES):
        r = 6 + i
        rec = C_MAP[cls]
        ws4.cell(r, 1, cls)
        ws4.cell(r, 2, rec["fy28_batches"])
        ws4.cell(r, 3, rec["hist_main_clearance_ratio"])
        ws4.cell(r, 4, rec["fy28_clearance_ratio"])
        ws4.cell(r, 5, f"=D{r}-C{r}")
        ws4.cell(r, 6, rec["s3_unrounded"])
        ws4.cell(r, 7, rec["s3_band"][0])
        ws4.cell(r, 8, rec["s3_band"][1])
        ws4.cell(r, 9, rec["s3_direct_hist"])
        ws4.cell(r, 10, rec["s3_class_gam"])
        ws4.cell(r, 11, rec["s3_pooled_load"])
        ws4.cell(r, 12, rec["s3_calendar_ema"])
        ws4.cell(r, 13, rec["s3_superseded"])
        _style_data_row(ws4, r, len(hdr4), fmts=fmts4)

    # Fitted physical parameters table below
    ws4["A15"] = "Fitted Shared Physical Parameters (2024 to 2026 Full Archive, Exp Release OLS)"
    ws4["A15"].font = F_SEC
    p_hdr = ["Parameter", "Fitted Value", "Operational Meaning"]
    for c_i, h in enumerate(p_hdr, 1):
        ws4.cell(16, c_i, h)
    _style_header(ws4, 16, 3)
    p_rows = [
        ("alpha_in", PHYS["alpha_in"], "In-window disruption intercept (hours)"),
        ("beta_in",  PHYS["beta_in"],  "In-window disruption slope on clearance_ratio (hours per unit q)"),
        ("c_dep",    PHYS["c_dep"],    "Dormant cycle backlog deposition per unit clearance deficit (hours)"),
        ("q_ref",    PHYS["q_ref"],    "Full-clearance reference ratio threshold"),
        ("l_crit",   PHYS["l_crit"],   "High-load surge activation threshold (load index)"),
        ("r_rel",    PHYS["r_rel"],    "Surge-day depletion release rate parameter"),
        ("base_a0",  PHYS["base_a0"],  "Non-service baseline disruption constant (hours)"),
        ("base_a1",  PHYS["base_a1"],  "Non-service linear load coefficient (L / 50)"),
        ("base_a2",  PHYS["base_a2"],  "Non-service quadratic load coefficient ((L / 50)^2)"),
        ("sig_in",   PHYS["sig_in"],   "In-window residual standard deviation (hours)"),
        ("sig_non",  PHYS["sig_non"],  "Non-service residual standard deviation (hours)"),
    ]
    for idx_p, (pn, pv, desc) in enumerate(p_rows):
        rr = 17 + idx_p
        ws4.cell(rr, 1, pn)
        ws4.cell(rr, 2, pv)
        ws4.cell(rr, 3, desc)
        _style_data_row(ws4, rr, 3, fmts={2: "0.000"})
    ws4.freeze_panes = "B6"
    _set_widths(ws4, [22, 14, 48, 13, 15, 16, 11, 11, 15, 15, 13, 13, 15])

    # -------------------------------------------------------------------------
    # TAB 5: 2026 Archive Backtest
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("2026 Archive Backtest")
    ws5["A1"] = "Chronological Verification: Trained 2024 to 2025, Scored on Observable 2026 Archive Slices"
    ws5["A1"].font = F_TITLE
    ws5["A2"] = "Evaluates each statistical model against native observable 2026 archive diagnostics without observing FY2028 targets."
    ws5["A2"].font = F_SUB

    hdr5 = ["Model / Route", "F1: 2026 90-Day Next-Visit Contrast RMSE (pp)", "F2: 2026 WS_3 6-Bracket Proportion RMSE (pp)",
            "F3: 2026 Surge-Day Disruption RMSE (h/day)", "Composite Normalized Error Ratio (Golden = 1.00)"]
    for c_i, h in enumerate(hdr5, 1):
        ws5.cell(5, c_i, h)
    _style_header(ws5, 5, 5)
    bt_rows = [
        ("Primary Deconvolved Models (Golden)", FAL["f1_golden"], FAL["f2_golden"], FAL["f3_golden"]),
        ("Direct Empirical Defaults",           FAL["f1_direct"], FAL["f2_direct"], FAL["f3_direct"]),
        ("Rigorous Standard Shortcuts (Voronoi / Pooled IC / Load Spline)", FAL["f1_rigorous"], FAL["f2_rigorous"], FAL["f3_rigorous"]),
        ("One-Fact Partial Repairs (Pooled Ratio / Pooled Gamma / EMA)", FAL["f1_pooled_ratio"], FAL["f2_pooled_gamma"], FAL["f3_calendar_ema"]),
    ]
    for i, (lbl, v1, v2, v3) in enumerate(bt_rows):
        r = 6 + i
        ws5.cell(r, 1, lbl)
        ws5.cell(r, 2, v1)
        ws5.cell(r, 3, v2)
        ws5.cell(r, 4, v3)
        ws5.cell(r, 5, f"=(B{r}/$B$6 + C{r}/$C$6 + D{r}/$D$6)/3")
        _style_data_row(ws5, r, 5, fmts={2: "0.00", 3: "0.00", 4: "0.000", 5: "0.00\"x\""}, fill=(FILL_RET if i == 0 else None), bold=(i == 0))

    # Per-class F1 90-day next-visit contrast obs vs pred
    ws5["A13"] = "Per-Class 2026 Held-Out 90-Day Next-Visit Contrast: P(visit <= 90d | DEGRADED) - P(visit <= 90d | NORMAL) (pp)"
    ws5["A13"].font = F_SEC
    for c_i, h in enumerate(["Equipment Class", "2026 Observed Contrast (pp)", "2024-25 MMPP Predicted (pp)", "Error (Pred - Obs)", "Non-Informative Pred (pp)"], 1):
        ws5.cell(14, c_i, h)
    _style_header(ws5, 14, 5)
    for i, cls in enumerate(CLASSES):
        r = 15 + i
        rec = C_MAP[cls]
        ws5.cell(r, 1, cls)
        ws5.cell(r, 2, rec["f1_2026_obs_pp"])
        ws5.cell(r, 3, rec["f1_2026_pred_pp"])
        ws5.cell(r, 4, f"=C{r}-B{r}")
        ws5.cell(r, 5, 0.0)
        _style_data_row(ws5, r, 5, fmts={2: "+0.00;-0.00;0.00", 3: "+0.00;-0.00;0.00", 4: "+0.00;-0.00;0.00", 5: "0.00"})
    ws5.freeze_panes = "B6"
    _set_widths(ws5, [52, 24, 24, 24, 24])

    # -------------------------------------------------------------------------
    # TAB 6: Model Sensitivity (36 valid variants + route tier audit)
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("Model Sensitivity")
    ws6["A1"] = "Specification Sensitivity: 36 Valid Single-Step Variants and Shortcut Route Audit"
    ws6["A1"].font = F_TITLE
    ws6["A2"] = f"1,728 Cartesian crosses (12 x 12 x 12): {fig['cartesian_flips']} flips; worst margin EUR {fig['worst_cartesian_margin_eur_k']:.2f}k ({fig['worst_cartesian_class']})."
    ws6["A2"].font = F_SUB

    hdr6 = ["Stream / Variant"] + CLASSES
    for c_i, h in enumerate(hdr6, 1):
        ws6.cell(5, c_i, h)
    _style_header(ws6, 5, len(hdr6))
    row_cur = 6
    for prefix, vdict in [("R1:", fig["variants_s1"]), ("R2:", fig["variants_s2"]), ("R3:", fig["variants_s3"])]:
        for vn, vals in vdict.items():
            ws6.cell(row_cur, 1, f"{prefix} {vn}")
            for j, c in enumerate(CLASSES, 2):
                ws6.cell(row_cur, j, vals[c])
            _style_data_row(ws6, row_cur, len(hdr6), fmts={j: "#,##0.00" for j in range(2, len(hdr6) + 1)})
            row_cur += 1

    # Route tier comparison below
    row_cur += 1
    ws6.cell(row_cur, 1, "Composite Burden & Treaty Call Comparison Across Alternative Routes").font = F_SEC
    row_cur += 1
    rhdr = ["Route", "Matches Golden"] + CLASSES
    for c_i, h in enumerate(rhdr, 1):
        ws6.cell(row_cur, c_i, h)
    _style_header(ws6, row_cur, len(rhdr))
    row_cur += 1
    route_labels = [
        ("Golden (Primary)", "golden"),
        ("Drop Step 1 Only (Voronoi)", "drop_S1"),
        ("Drop Step 2 Only (Pooled IC)", "drop_S2"),
        ("Drop Step 3 Only (Load Spline)", "drop_S3"),
        ("Rigorous Standard Shortcuts (All 3)", "rigorous"),
        ("Direct Empirical Defaults (All 3)", "direct"),
        ("One-Fact Step 1 (Pooled Ratio)", "ofs_S1"),
        ("One-Fact Step 2 (Location-Only)", "ofs_S2"),
        ("One-Fact Step 2 (Pooled Gamma)", "ofs_S2_pg"),
        ("One-Fact Step 3 (Calendar EMA)", "ofs_S3"),
        ("Superseded 2026-09-18 Timetable", "s3_superseded"),
    ]
    for lbl, rk in route_labels:
        rdat = RT[rk]
        ws6.cell(row_cur, 1, lbl)
        ws6.cell(row_cur, 2, "YES" if rdat["matches_golden"] else "NO")
        for j, c in enumerate(CLASSES, 3):
            ws6.cell(row_cur, j, f"{rdat['totals'][c]:.1f} ({rdat['tiers'][c]})")
        _style_data_row(ws6, row_cur, len(rhdr), fill=(FILL_RET if rk == "golden" else None), bold=(rk == "golden"))
        row_cur += 1
    ws6.freeze_panes = "B6"
    _set_widths(ws6, [34, 15] + [19] * len(CLASSES))

    # -------------------------------------------------------------------------
    # TAB 7: Archive Reconciliation
    # -------------------------------------------------------------------------
    ws7 = wb.create_sheet("Archive Reconciliation")
    ws7["A1"] = "2024 to 2026 Closed Archive Conformance and File Disposition"
    ws7["A1"].font = F_TITLE
    ws7["A2"] = f"Archive Freeze: 31 December 2026 | Zero synthetic imputation | Unit-event to daily-load max diff: {CL['ev_recon_max_diff']:.6f} hours"
    ws7["A2"].font = F_SUB
    hdr7 = ["Archive File", "Raw Rows", "Clean / Used Rows", "Dropped / Excluded", "Disposition and Conformance Rule"]
    for c_i, h in enumerate(hdr7, 1):
        ws7.cell(5, c_i, h)
    _style_header(ws7, 5, 5)
    rec_rows = [
        (WD.FILES["basis_pdf"],     "2 pages", "2 pages", 0, "Governing FY2028 underwriting basis, weights, retention boundaries, and provenance."),
        (WD.FILES["briefing_docx"], "1 note",  "1 note",  0, "Trustees briefing confirming 2026-12-10 timetable ratification and operational administration."),
        (WD.FILES["unit_reg"],      CL["units_total"], CL["units_total"], 0, f"Active registered units across 7 classes ({CL['units_zero_visit_total']:,} with zero visits kept in scope)."),
        (WD.FILES["inspections"],   CL["insp_raw_rows"], CL["insp_clean_rows"], CL["insp_dups_dropped"], f"Deduplicated once on visit_id; {CL['insp_trimmed_class_rows']:,} trailing class-name spaces trimmed."),
        (WD.FILES["appraisals"],    CL["appr_raw_rows"], CL["appr_clean_rows"], CL["appr_dups_dropped"], "UTF-8 BOM stripped; deduplicated once on claim_id; 6 fixed EUR appraisal brackets."),
        (WD.FILES["ws_assign"],     CL["ws_assign_rows"], CL["ws_assign_rows"], 0, f"Joined 1-to-1 on claim_id; {CL['ws_assign_dmy_rows']:,} DD.MM.YYYY Lower Austria/Styria dates parsed."),
        (WD.FILES["ws_sched"],      3, 3, 0, "Opening printed reference amounts: WS_1 EUR 16k, WS_2 EUR 42k, WS_3 EUR 126k."),
        (WD.FILES["daily_load"],    CL["daily_rows"], CL["daily_rows"], 0, "7 classes x 1,096 days; reconciles exactly to POSTED unit disruption events."),
        (WD.FILES["unit_events"],   CL["ev_raw_rows"], CL["ev_clean_rows"], CL["ev_void_dropped"], "Excluded VOID_DUP tickets; POSTED durations sum to daily_load_exceedances within 1e-6 h."),
        (WD.FILES["service_log"],   CL["batch_rows"], CL["batch_rows"], 0, "Scheduled servicing batches joined on (service_date, equipment_class); clearance_ratio verified."),
        (WD.FILES["timetable"],     CL["tt_ratified_rows"] + CL["tt_superseded_rows"], CL["tt_ratified_rows"], CL["tt_superseded_rows"], "Retained ratified revision_date = 2026-12-10; excluded superseded 2026-09-18 draft."),
        (WD.FILES["dist_wages"],    96, 0, 96, "Not used: quarterly wage index does not enter L_g under the Underwriting Basis."),
        (WD.FILES["dist_office"],   72, 0, 72, "Not used: Vienna and Linz office lease/power expenses do not enter L_g."),
        (WD.FILES["dist_customs"],  126, 0, 126, "Not used: spare-parts customs duty schedule does not enter L_g."),
    ]
    for i, rvals in enumerate(rec_rows):
        r = 6 + i
        for c_i, val in enumerate(rvals, 1):
            ws7.cell(r, c_i, val)
        _style_data_row(ws7, r, 5, fmts={2: "#,##0", 3: "#,##0", 4: "#,##0"})
    ws7.freeze_panes = "B6"
    _set_widths(ws7, [42, 14, 16, 16, 68])

    wb.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_XLSX_STAMP
    PP.normalize_ooxml(
        out_path,
        excel=True,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        company=WD.ORG,
        title="Danube Industrial Systems Mutual - FY2028 Process-Equipment Reliability Loss Model",
    )
    return out_path


def _make_burden_chart_png(fig):
    C_MAP = fig["classes"]
    ordered = sorted(CLASSES, key=lambda c: C_MAP[c]["total_burden_unrounded"])
    y = np.arange(len(ordered))
    w1 = np.array([C_MAP[c]["w1_loss_eur_k"] for c in ordered])
    w2 = np.array([C_MAP[c]["w2_loss_eur_k"] for c in ordered])
    w3 = np.array([C_MAP[c]["w3_loss_eur_k"] for c in ordered])
    tot = np.array([C_MAP[c]["total_burden_eur_k"] for c in ordered])
    lo = np.array([C_MAP[c]["cart_min_eur_k"] for c in ordered])
    hi = np.array([C_MAP[c]["cart_max_eur_k"] for c in ordered])

    fig_plt, ax = plt.subplots(figsize=(10.5, 4.7), dpi=180)
    ax.barh(y, w1, color="#1A334E", label="R1 Occupancy (0.55 x R1)", height=0.58)
    ax.barh(y, w2, left=w1, color="#3A7CA5", label="R2 Severe Claim Tail (1.05 x R2)", height=0.58)
    ax.barh(y, w3, left=w1 + w2, color="#D97706", label="R3 FY2028 SLA Excess (0.60 x R3)", height=0.58)
    ax.errorbar(tot, y, xerr=[tot - lo, hi - tot], fmt="o", color="#111827", ecolor="#111827", elinewidth=1.4, capsize=3.5, markersize=3.5, label="1,728-Model Range")
    ax.axvline(265.0, color="#15803D", linestyle="--", linewidth=1.6, label="Retain / Co-Insure Line (EUR 265.0k)")
    ax.axvline(365.0, color="#B91C1C", linestyle="--", linewidth=1.6, label="Co-Insure / Cede Line (EUR 365.0k)")

    for yi, tval, c in zip(y, tot, ordered):
        ax.text(hi[yi] + 6.0, yi, f"EUR {tval:.1f}k ({C_MAP[c]['tier']})", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#1A334E")

    ax.set_yticks(y)
    ax.set_yticklabels(ordered, fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Expected FY2028 Composite Loss Burden (EUR thousands per 1,000 unit-years)", fontsize=9.5)
    ax.set_xlim(0, 565)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", fontsize=8.0, frameon=True, facecolor="white", framealpha=0.92)
    plt.tight_layout()
    buf = io.BytesIO()
    fig_plt.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(fig_plt)
    buf.seek(0)
    return buf


def _make_reversal_chart_png(fig):
    C_MAP = fig["classes"]
    fig_plt, axes = plt.subplots(1, 3, figsize=(11.2, 4.1), dpi=180)
    panels = [
        ("R1: Occupancy (/1,000 unit-days)", ["Hydraulic Actuators", "Pressure Manifolds", "Switchgear Breakers"], "s1_golden", "s1_voronoi", "MMPP MLE", "Voronoi Shortcut"),
        ("R2: Severe Tail (/1,000 claims)",  ["Cryogenic Valves", "Pressure Manifolds", "Optical Encoders"],    "s2_golden", "s2_pooled_ic", "Anchoring MLE", "Pooled IC MLE"),
        ("R3: FY2028 SLA Excess (hrs/yr)",   ["Centrifugal Pumps", "Pressure Manifolds", "Compressor Trains"],   "s3_golden", "s3_class_gam", "Surge Backlog", "Load Spline"),
    ]
    for ax, (title, clist, gk, sk, glbl, slbl) in zip(axes, panels):
        x = np.arange(len(clist))
        w = 0.35
        gv = [C_MAP[c][gk] for c in clist]
        sv = [C_MAP[c][sk] for c in clist]
        ax.bar(x - w / 2, gv, width=w, color="#1A334E", label=glbl)
        ax.bar(x + w / 2, sv, width=w, color="#B91C1C", alpha=0.78, label=slbl)
        for xi, g, s in zip(x, gv, sv):
            ax.text(xi - w / 2, g + 8, f"{g:.1f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#1A334E")
            ax.text(xi + w / 2, s + 8, f"{s:.1f}", ha="center", va="bottom", fontsize=7.5, color="#991B1B")
        ax.set_title(title, fontsize=9.5, fontweight="bold", color="#1A334E")
        ax.set_xticks(x)
        ax.set_xticklabels([c.replace(" ", "\n") for c in clist], fontsize=8.0)
        ax.set_ylim(0, max(gv + sv) * 1.22)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(fontsize=7.5, loc="upper right")
    plt.tight_layout()
    buf = io.BytesIO()
    fig_plt.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(fig_plt)
    buf.seek(0)
    return buf


def build_deck(fig, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1A, 0x33, 0x4E)
    SLATE = RGBColor(0x33, 0x56, 0x75)
    TEXT = RGBColor(0x1F, 0x29, 0x33)
    MUTED = RGBColor(0x52, 0x60, 0x6D)
    PALE = RGBColor(0xEB, 0xF1, 0xF6)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    CEDE_BG = RGBColor(0xFB, 0xEA, 0xE9)
    CO_BG = RGBColor(0xFE, 0xF6, 0xE4)
    RET_BG = RGBColor(0xEA, 0xF5, 0xEE)

    C_MAP = fig["classes"]
    FAL = fig["falsification"]
    ordered = sorted(CLASSES, key=lambda c: -C_MAP[c]["total_burden_unrounded"])

    def add_chrome(slide, title_txt, sub_txt, page_no):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
        bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(12.2), Inches(0.62))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.text = title_txt; p.font.name = "Calibri"; p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = NAVY
        tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.84), Inches(12.2), Inches(0.32))
        tf2 = tb2.text_frame; tf2.word_wrap = True
        p2 = tf2.paragraphs[0]; p2.text = sub_txt; p2.font.name = "Calibri"; p2.font.size = Pt(11); p2.font.color.rgb = MUTED
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.26))
        pft = ft.text_frame.paragraphs[0]
        pft.text = f"Danube Industrial Systems Mutual GmbH  |  {WD.BASIS_NAME}  |  Archives Closed 31 Dec 2026  |  Slide {page_no} of 4"
        pft.font.name = "Calibri"; pft.font.size = Pt(9); pft.font.color.rgb = MUTED

    # Slide 1: Call & Placement Table
    s1 = prs.slides.add_slide(blank)
    add_chrome(
        s1,
        "FY2028 Placement Call: Cede Three Classes, Co-Insure Pressure Manifolds, Retain Three",
        "Unrounded FY2028 expected reliability loss burdens (EUR thousands per 1,000 unit-years) against EUR 265.0k and EUR 365.0k lines",
        1,
    )
    box = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.24), Inches(12.23), Inches(0.72))
    box.fill.solid(); box.fill.fore_color.rgb = PALE; box.line.color.rgb = SLATE
    tfb = box.text_frame; tfb.word_wrap = True; tfb.margin_left = Inches(0.14); tfb.margin_top = Inches(0.10)
    pb = tfb.paragraphs[0]; pb.text = _call_sentence(fig)
    pb.font.name = "Calibri"; pb.font.size = Pt(12.5); pb.font.bold = True; pb.font.color.rgb = NAVY

    tbl_sh = s1.shapes.add_table(8, 8, Inches(0.55), Inches(2.14), Inches(12.23), Inches(3.95))
    tbl = tbl_sh.table
    col_w = [2.35, 1.25, 1.25, 1.25, 1.35, 1.35, 1.38, 2.05]
    for i, w in enumerate(col_w):
        tbl.columns[i].width = Inches(w)
    thdr = ["Equipment Class", "R1 Occup.", "R2 Severe", "R3 SLA Hrs", "L_g (EUR k)", "1,728 Min", "1,728 Max", "FY2028 Treaty Tier"]
    for j, h in enumerate(thdr):
        cell = tbl.cell(0, j); cell.text = h; cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10); p.font.bold = True; p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
    for idx, cls in enumerate(ordered):
        rec = C_MAP[cls]
        rvals = [
            cls, f"{rec['s1_golden']:.2f}", f"{rec['s2_golden']:.2f}", f"{rec['s3_golden']:.2f}",
            f"{rec['total_burden_eur_k']:.2f}", f"{rec['cart_min_eur_k']:.2f}", f"{rec['cart_max_eur_k']:.2f}",
            rec["tier_label"],
        ]
        bg = CEDE_BG if rec["tier"] == "Cede" else (CO_BG if rec["tier"] == "Co-Insure" else RET_BG)
        for j, val in enumerate(rvals):
            cell = tbl.cell(idx + 1, j); cell.text = val; cell.fill.solid(); cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10); p.font.bold = (j in (0, 4, 7)); p.font.color.rgb = TEXT
            p.alignment = PP_ALIGN.LEFT if j in (0, 7) else PP_ALIGN.RIGHT

    note1 = s1.shapes.add_textbox(Inches(0.55), Inches(6.28), Inches(12.23), Inches(0.65))
    pn1 = note1.text_frame.paragraphs[0]; note1.text_frame.word_wrap = True
    pn1.text = (
        f"Composite exposure basis: L_g = 0.55*R1 + 1.05*R2 + 0.60*R3. Every one of the 1,728 Cartesian crosses across 12 valid models per stream "
        f"produces the identical seven-class placement (0 flips; thinnest margin EUR {fig['worst_cartesian_margin_eur_k']:.2f}k on {fig['worst_cartesian_class']})."
    )
    pn1.font.name = "Calibri"; pn1.font.size = Pt(10); pn1.font.color.rgb = MUTED

    # Slide 2: Composite Burden Chart
    s2 = prs.slides.add_slide(blank)
    add_chrome(
        s2,
        "All Seven Equipment Classes Clear Their Retention Boundaries With Wide Model-Family Margins",
        "Stacked component contributions and 1,728-model Cartesian min-max spans vs EUR 265.0k and EUR 365.0k treaty lines",
        2,
    )
    s2.shapes.add_picture(_make_burden_chart_png(fig), Inches(0.65), Inches(1.25), width=Inches(12.0))

    # Slide 3: Three-Stream Deconvolution vs Default Shortcuts
    s3 = prs.slides.add_slide(blank)
    add_chrome(
        s3,
        "Standard Shortcuts Invert Six of Seven Classes Across Three Independent Mechanisms",
        "Primary deconvolved estimates vs textbook Voronoi half-intervals (R1), pooled interval MLE (R2), and per-class load splines (R3)",
        3,
    )
    s3.shapes.add_picture(_make_reversal_chart_png(fig), Inches(0.55), Inches(1.30), width=Inches(12.2))
    note3 = s3.shapes.add_textbox(Inches(0.55), Inches(5.95), Inches(12.23), Inches(1.0))
    note3.text_frame.word_wrap = True
    pn3 = note3.text_frame.paragraphs[0]
    pn3.text = (
        f"Key reversals: ignoring state-dependent inspection arrivals drops Hydraulic Actuators from {C_MAP['Hydraulic Actuators']['s1_golden']:.1f} to {C_MAP['Hydraulic Actuators']['s1_voronoi']:.1f} "
        f"while lifting Switchgear Breakers from {C_MAP['Switchgear Breakers']['s1_golden']:.1f} to {C_MAP['Switchgear Breakers']['s1_voronoi']:.1f}; "
        f"pooled interval MLE cuts Cryogenic Valves from {C_MAP['Cryogenic Valves']['s2_golden']:.1f} to {C_MAP['Cryogenic Valves']['s2_pooled_ic']:.1f} while lifting Optical Encoders from {C_MAP['Optical Encoders']['s2_golden']:.1f} to {C_MAP['Optical Encoders']['s2_pooled_ic']:.1f}; "
        f"per-class load splines cut Centrifugal Pumps from {C_MAP['Centrifugal Pumps']['s3_golden']:.1f} to {C_MAP['Centrifugal Pumps']['s3_class_gam']:.1f} while inflating Compressor Trains from {C_MAP['Compressor Trains']['s3_golden']:.1f} to {C_MAP['Compressor Trains']['s3_class_gam']:.1f}."
    )
    pn3.font.name = "Calibri"; pn3.font.size = Pt(10); pn3.font.color.rgb = TEXT

    # Slide 4: 2026 Chronological Verification Scorecard
    s4 = prs.slides.add_slide(blank)
    add_chrome(
        s4,
        f"Chronological 2026 Verification Confirms All Three Deconvolved Models by {FAL['comp_one_fact']:.1f}x to {FAL['comp_direct']:.1f}x",
        "2024 to 2025 trained models scored strictly on held-out 2026 observable archive slices (zero FY2028 targets observed)",
        4,
    )
    t4_sh = s4.shapes.add_table(5, 5, Inches(0.55), Inches(1.42), Inches(12.23), Inches(2.85))
    t4 = t4_sh.table
    for i, w in enumerate([4.63, 1.9, 1.9, 1.9, 1.9]):
        t4.columns[i].width = Inches(w)
    for j, h in enumerate(["Modeling Approach", "F1 90d Contrast\nRMSE (pp)", "F2 WS_3 6-Brk\nRMSE (pp)", "F3 Surge-Day\nRMSE (h/day)", "Composite\nError Ratio"]):
        c = t4.cell(0, j); c.text = h; c.fill.solid(); c.fill.fore_color.rgb = NAVY
        p = c.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10); p.font.bold = True; p.font.color.rgb = WHITE; p.alignment = PP_ALIGN.CENTER
    s4_rows = [
        ("Primary Deconvolved Models (Golden)", f"{FAL['f1_golden']:.2f}", f"{FAL['f2_golden']:.2f}", f"{FAL['f3_golden']:.3f}", "1.00x"),
        ("Direct Empirical Defaults",           f"{FAL['f1_direct']:.2f}", f"{FAL['f2_direct']:.2f}", f"{FAL['f3_direct']:.3f}", f"{FAL['comp_direct']:.2f}x"),
        ("Rigorous Standard Shortcuts (Voronoi / Pooled IC / Load Spline)", f"{FAL['f1_rigorous']:.2f}", f"{FAL['f2_rigorous']:.2f}", f"{FAL['f3_rigorous']:.3f}", f"{FAL['comp_rigorous']:.2f}x"),
        ("One-Fact Partial Repairs (Pooled Ratio / Pooled Gamma / EMA)",    f"{FAL['f1_pooled_ratio']:.2f}", f"{FAL['f2_pooled_gamma']:.2f}", f"{FAL['f3_calendar_ema']:.3f}", f"{FAL['comp_one_fact']:.2f}x"),
    ]
    for i, rv in enumerate(s4_rows):
        bg = RET_BG if i == 0 else (PALE if i % 2 == 0 else WHITE)
        for j, val in enumerate(rv):
            c = t4.cell(i + 1, j); c.text = val; c.fill.solid(); c.fill.fore_color.rgb = bg
            p = c.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = Pt(10); p.font.bold = (i == 0 or j == 4); p.font.color.rgb = TEXT
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT

    b4 = s4.shapes.add_textbox(Inches(0.55), Inches(4.85), Inches(12.23), Inches(1.95))
    tf4 = b4.text_frame; tf4.word_wrap = True
    for idx_b, line in enumerate([
        f"Archive Integrity: {fig['cleaning']['units_total']:,} registered active units (including {fig['cleaning']['units_zero_visit_total']:,} unvisited), {fig['cleaning']['insp_clean_rows']:,} clean visits, {fig['cleaning']['appr_clean_rows']:,} clean appraisals, and {fig['cleaning']['daily_rows']:,} class-days reconciled to {fig['cleaning']['ev_clean_rows']:,} POSTED disruption tickets.",
        f"Timetable Governance: Uses ratified 2026-12-10 FY2028 timetable exclusively (superseded 2026-09-18 revision excluded; retaining 2026-09-18 reverses Centrifugal Pumps and Compressor Trains).",
        "Treaty Vote Readiness: Full formula-linked calculations, 36 valid specification variants, and archive reconciliation controls sit in danube_fy2028_reliability_model.xlsx.",
    ]):
        p = tf4.paragraphs[0] if idx_b == 0 else tf4.add_paragraph()
        p.text = "- " + line
        p.font.name = "Calibri"; p.font.size = Pt(10.5); p.font.color.rgb = TEXT; p.space_after = Pt(6)

    prs.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_PPTX_STAMP
    PP.normalize_pptx(
        out_path,
        creator=creator,
        last_by=last_by,
        created=created,
        modified=modified,
        title="Danube Industrial Systems Mutual - FY2028 Treaty Committee Briefing",
        company=WD.ORG,
        revision=5,
        total_time=78,
    )
    return out_path


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    x_path = build_workbook(fig, os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"]))
    p_path = build_deck(fig, os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["pptx"]))
    PP.own_mtimes(GOLDEN_DIR, WD.GOLDEN_MTIMES)
    print(f"Built goldens:\n  {x_path}\n  {p_path}")


if __name__ == "__main__":
    main()
