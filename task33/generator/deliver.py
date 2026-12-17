#!/usr/bin/env python3
"""task33/generator/deliver.py: Build polished golden deliverables in task33/golden/ from figures.json.

Deliverables:
  1. aurc_watchdog_calibration_workbook.xlsx (5 domain-native metrology tabs, live formulas, native chart)
  2. aurc_watchdog_policy_brief.pptx (6-slide widescreen 16:9 technical review deck with matplotlib visuals)

Both files pass through postprocess.py with distinct post-as_of stamps (audit_containers.py 0 FAIL).
"""
import io
import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

# Cohesive Andean Radiometry palette (deep slate navy, terracotta copper, alpine teal, warm sand)
NAVY_HEX = "1B365D"
TEAL_HEX = "0F766E"
COPPER_HEX = "B45309"
SLATE_HEX = "334155"
MUTED_HEX = "64748B"
ICE_HEX = "EFF6FF"
ALT_HEX = "F8FAFC"
OPT_HEX = "FEF3C7"
SUBTOTAL_HEX = "E2E8F0"
BORDER_HEX = "CBD5E1"
WHITE_HEX = "FFFFFF"

RGB_NAVY = RGBColor(0x1B, 0x36, 0x5D)
RGB_TEAL = RGBColor(0x0F, 0x76, 0x6E)
RGB_COPPER = RGBColor(0xB4, 0x53, 0x09)
RGB_SLATE = RGBColor(0x33, 0x41, 0x55)
RGB_MUTED = RGBColor(0x64, 0x74, 0x8B)
RGB_DARK = RGBColor(0x0F, 0x17, 0x2A)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_ICE = RGBColor(0xEF, 0xF6, 0xFF)
RGB_SAND = RGBColor(0xFE, 0xF3, 0xC7)
RGB_BG = RGBColor(0xF8, 0xFA, 0xFC)
RGB_LINE = RGBColor(0xCB, 0xD5, 0xE1)

THIN = Side(style="thin", color=BORDER_HEX)
MED_NAVY = Side(style="medium", color=NAVY_HEX)
GRID_B = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOTAL_B = Border(left=THIN, right=THIN, top=MED_NAVY, bottom=MED_NAVY)


def _fill(hex_c):
    return PatternFill("solid", fgColor=hex_c)


def _font(size=10, bold=False, color="0F172A", italic=False):
    return Font(name="Calibri", size=size, bold=bold, italic=italic, color=color)


def _apply_header_row(ws, row_idx, n_cols):
    ws.row_dimensions[row_idx].height = 26
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = _fill(NAVY_HEX)
        cell.font = _font(10, True, WHITE_HEX)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_B


def _banner(ws, title, subtitle, max_col):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c1 = ws.cell(row=1, column=1, value=title)
    c1.fill = _fill(NAVY_HEX)
    c1.font = _font(13, True, WHITE_HEX)
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.fill = _fill(ICE_HEX)
    c2.font = _font(9.5, False, SLATE_HEX, italic=True)
    c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20
    ws.views.sheetView[0].showGridLines = True


def _set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w


def build_workbook(figs, P, out_path):
    wb = openpyxl.Workbook()

    # =====================================================================
    # TAB 1: Threshold_Optimization (created first, linked via live formulas)
    # =====================================================================
    ws1 = wb.active
    ws1.title = "Threshold_Optimization"
    _banner(
        ws1,
        "AURC FY2027/28 Automated Radiometry Watchdog Threshold Optimization",
        "Network-wide expected annual QA cost C(tau) across candidate integer thresholds 6 to 16 W/m^2 (CLP millions)",
        11,
    )

    # Executive Summary & Linked Model Inputs (Rows 4-9)
    ws1.cell(row=4, column=1, value="Recommended Threshold").font = _font(10, True, NAVY_HEX)
    ws1.cell(row=4, column=2, value='=INDEX(A13:A23,MATCH(MIN(J13:J23),J13:J23,0))').number_format = '0" W/m^2"'
    ws1.cell(row=4, column=2).font = _font(12, True, COPPER_HEX)
    ws1.cell(row=4, column=2).fill = _fill(OPT_HEX)
    ws1.cell(row=4, column=2).alignment = Alignment(horizontal="center", vertical="center")

    ws1.cell(row=5, column=1, value="Optimal Expected QA Cost").font = _font(10, True, NAVY_HEX)
    ws1.cell(row=5, column=2, value="=MIN(J13:J23)").number_format = '"CLP "#,##0.00" M"'
    ws1.cell(row=5, column=2).font = _font(11, True, TEAL_HEX)
    ws1.cell(row=5, column=2).alignment = Alignment(horizontal="right", vertical="center")

    ws1.cell(row=6, column=1, value="Legacy 15 W/m^2 Cost").font = _font(10, True, SLATE_HEX)
    ws1.cell(row=6, column=2, value="=J22").number_format = '"CLP "#,##0.00" M"'
    ws1.cell(row=6, column=2).alignment = Alignment(horizontal="right", vertical="center")

    ws1.cell(row=7, column=1, value="Annual Cost Saving vs 15 W/m^2").font = _font(10, True, NAVY_HEX)
    ws1.cell(row=7, column=2, value="=B6-B5").number_format = '"CLP "#,##0.00" M"'
    ws1.cell(row=7, column=2).font = _font(11, True, TEAL_HEX)
    ws1.cell(row=7, column=2).fill = _fill(ICE_HEX)
    ws1.cell(row=7, column=2).alignment = Alignment(horizontal="right", vertical="center")

    ws1.cell(row=8, column=1, value="Percentage Cost Reduction").font = _font(10, True, SLATE_HEX)
    ws1.cell(row=8, column=2, value="=B7/B6").number_format = "0.0%"
    ws1.cell(row=8, column=2).alignment = Alignment(horizontal="right", vertical="center")

    # Pinned Cost Rates (Cols D-E)
    ws1.cell(row=4, column=4, value="Pinned Cost Rates (CLP M)").font = _font(10, True, NAVY_HEX)
    ws1.cell(row=5, column=4, value="False-Alarm Dispatch (c_disp)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=5, column=5, value=core.C_DISP_M).number_format = "0.000"
    ws1.cell(row=6, column=4, value="Missed Encl. Drift-Hr (c_encl)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=6, column=5, value=core.C_ENCL_M).number_format = "0.000"
    ws1.cell(row=7, column=4, value="Missed Spectral Fault-Hr (c_spec)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=7, column=5, value=core.C_SPEC_M).number_format = "0.000"

    # Linked Subsystem Exposures (Cols G-H)
    ws1.cell(row=4, column=7, value="Linked FY2027/28 Exposures").font = _font(10, True, NAVY_HEX)
    ws1.cell(row=5, column=7, value="Network Enclosure Drift D_encl (h/yr)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=5, column=8, value="=Enclosure_Thermal_Drift!E11").number_format = "#,##0.00"
    ws1.cell(row=6, column=7, value="Upstream Spectral Faults H_up (h/yr)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=6, column=8, value="=Spectral_Cascade_Ledger!E11").number_format = "#,##0.00"
    ws1.cell(row=7, column=7, value="Downstream Spectral Faults H_down (h/yr)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=7, column=8, value="=Spectral_Cascade_Ledger!E12").number_format = "#,##0.00"
    ws1.cell(row=8, column=7, value="Dispatches at 10 W/m^2 (per yr)").font = _font(9.5, False, SLATE_HEX)
    ws1.cell(row=8, column=8, value="=B17").number_format = "#,##0.00"

    for r in range(4, 9):
        ws1.row_dimensions[r].height = 20
        for c in (1, 2, 4, 5, 7, 8):
            if ws1.cell(row=r, column=c).value is not None:
                ws1.cell(row=r, column=c).border = GRID_B

    # Main 11-row Threshold Cost Optimization Table (Row 12 header, Rows 13..23 data)
    ws1.cell(row=11, column=1, value="Candidate Threshold Cost Curve (FY2027/28 Expected Annual QA Cost, CLP Millions)").font = _font(11, True, NAVY_HEX)
    ws1.row_dimensions[11].height = 22
    headers1 = [
        "Threshold (W/m^2)",
        "False-Alarm Dispatches N_FA",
        "m_encl(tau)",
        "m_up(tau)",
        "m_down(tau)",
        "Dispatch Cost (CLP M)",
        "Missed Encl. Cost (CLP M)",
        "Missed Spectral Cost (CLP M)",
        "Unflagged Total (CLP M)",
        "Total QA Cost C(tau) (CLP M)",
        "Delta vs Optimal / Decision",
    ]
    for c, h in enumerate(headers1, 1):
        ws1.cell(row=12, column=c, value=h)
    _apply_header_row(ws1, 12, len(headers1))

    for idx, tau in enumerate(core.THRESHOLDS):
        r = 13 + idx
        fa_row_tab4 = 16 + idx  # matches Pyranometer_False_Alarms Table B rows 16..26
        ws1.row_dimensions[r].height = 20
        ws1.cell(row=r, column=1, value=int(tau)).number_format = "0"
        ws1.cell(row=r, column=2, value=f"=Pyranometer_False_Alarms!H{fa_row_tab4}").number_format = "#,##0.00"
        ws1.cell(row=r, column=3, value=round(float(P["miss_encl"][tau]), 4)).number_format = "0.0000"
        ws1.cell(row=r, column=4, value=round(float(P["miss_up"][tau]), 4)).number_format = "0.0000"
        ws1.cell(row=r, column=5, value=round(float(P["miss_down"][tau]), 4)).number_format = "0.0000"
        ws1.cell(row=r, column=6, value=f"=$E$5*B{r}").number_format = "#,##0.00"
        ws1.cell(row=r, column=7, value=f"=$E$6*$H$5*C{r}").number_format = "#,##0.00"
        ws1.cell(row=r, column=8, value=f"=$E$7*($H$6*D{r}+$H$7*E{r})").number_format = "#,##0.00"
        ws1.cell(row=r, column=9, value=f"=G{r}+H{r}").number_format = "#,##0.00"
        ws1.cell(row=r, column=10, value=f"=F{r}+I{r}").number_format = "#,##0.00"
        ws1.cell(
            row=r,
            column=11,
            value=f'=IF(J{r}=MIN($J$13:$J$23),"RECOMMENDED (+0.00 M)",IF(A{r}=15,"LEGACY (+"&TEXT(J{r}-MIN($J$13:$J$23),"0.00")&" M)","+"&TEXT(J{r}-MIN($J$13:$J$23),"0.00")&" M"))',
        )

        is_opt = tau == figs["recommended_threshold_wm2"]
        is_leg = tau == 15
        for c in range(1, 12):
            cell = ws1.cell(row=r, column=c)
            cell.border = GRID_B
            if is_opt:
                cell.fill = _fill(OPT_HEX)
                cell.font = _font(10, True, NAVY_HEX)
            elif is_leg:
                cell.fill = _fill(ICE_HEX)
                cell.font = _font(10, True, SLATE_HEX)
            else:
                if idx % 2 == 1:
                    cell.fill = _fill(ALT_HEX)
                cell.font = _font(10, False, "0F172A")
            cell.alignment = Alignment(
                horizontal="center" if c in (1, 11) else "right",
                vertical="center",
            )

    # Native Excel Line Chart of Total QA Cost and Components across 6..16 W/m^2
    chart = LineChart()
    chart.title = "FY2027/28 Expected Annual QA Cost vs Watchdog Threshold"
    chart.style = 10
    chart.y_axis.title = "Expected Annual Cost (CLP Millions)"
    chart.x_axis.title = "Watchdog Threshold (W/m^2)"
    chart.height = 10.5
    chart.width = 21.0
    cats = Reference(ws1, min_col=1, min_row=13, max_row=23)
    for col_i, hex_col in [(10, NAVY_HEX), (6, COPPER_HEX), (9, TEAL_HEX)]:
        data_ref = Reference(ws1, min_col=col_i, min_row=12, max_row=23)
        chart.add_data(data_ref, titles_from_data=True)
        chart.series[-1].graphicalProperties.line.solidFill = hex_col
        chart.series[-1].graphicalProperties.line.width = 28000 if col_i == 10 else 20000
    chart.set_categories(cats)
    ws1.add_chart(chart, "A25")

    _set_widths(ws1, [16, 17, 13, 13, 13, 16, 17, 18, 16, 18, 24])
    ws1.freeze_panes = "A13"

    # =====================================================================
    # TAB 2: Enclosure_Thermal_Drift (Step 1)
    # =====================================================================
    ws2 = wb.create_sheet("Enclosure_Thermal_Drift")
    _banner(
        ws2,
        "Independent Step 1: FY2027/28 Pyrheliometer Enclosure Thermal-Drift Forecast",
        "Directional manifold gauge-pressure interaction Gamma log-link GLM on 120 active enclosures (2022-2026 SQLite archive)",
        9,
    )

    headers2 = [
        "Observatory",
        "Active Enclosures",
        "Positive / Negative Polarity Split",
        "FY27 Purge Shift (%)",
        "Golden Drift Forecast (h/yr)",
        "Accepted Band Low (h/yr)",
        "Accepted Band High (h/yr)",
        "Unadjusted Unsigned GLM (h/yr)",
        "Polarity Correction Delta (h/yr)",
    ]
    for c, h in enumerate(headers2, 1):
        ws2.cell(row=4, column=c, value=h)
    _apply_header_row(ws2, 4, len(headers2))

    for i, obs in enumerate(core.OBSERVATORIES):
        r = 5 + i
        n_pos, n_neg, du27 = core.S1_MANIFEST_2027[obs]
        lo, hi = figs["step1_bands_all"][obs]
        ws2.row_dimensions[r].height = 20
        ws2.cell(row=r, column=1, value=obs)
        ws2.cell(row=r, column=2, value=core.N_ENC_ACTIVE).number_format = "0"
        ws2.cell(row=r, column=3, value=f"{n_pos} pos / {n_neg} neg")
        ws2.cell(row=r, column=4, value=float(du27)).number_format = "+0.0;-0.0;0.0"
        ws2.cell(row=r, column=5, value=figs["step1_golden_by_obs"][obs]).number_format = "#,##0.00"
        ws2.cell(row=r, column=6, value=lo).number_format = "#,##0.00"
        ws2.cell(row=r, column=7, value=hi).number_format = "#,##0.00"
        ws2.cell(row=r, column=8, value=figs["step1_hurried_by_obs"][obs]).number_format = "#,##0.00"
        ws2.cell(row=r, column=9, value=f"=E{r}-H{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        is_graded = obs in ("Elqui Ridge", "Copiapo Mesa")
        for c in range(1, 10):
            cell = ws2.cell(row=r, column=c)
            cell.border = GRID_B
            cell.fill = _fill(OPT_HEX if is_graded else (ALT_HEX if i % 2 == 1 else WHITE_HEX))
            cell.font = _font(10, is_graded, NAVY_HEX if is_graded else "0F172A")
            cell.alignment = Alignment(horizontal="left" if c in (1, 3) else "right", vertical="center")

    # Total row (Row 11)
    ws2.row_dimensions[11].height = 22
    ws2.cell(row=11, column=1, value="Network Total (D_encl)")
    ws2.cell(row=11, column=2, value="=SUM(B5:B10)").number_format = "0"
    ws2.cell(row=11, column=3, value="85 pos / 35 neg")
    ws2.cell(row=11, column=4, value="")
    ws2.cell(row=11, column=5, value="=SUM(E5:E10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=6, value="=SUM(F5:F10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=7, value="=SUM(G5:G10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=8, value="=SUM(H5:H10)").number_format = "#,##0.00"
    ws2.cell(row=11, column=9, value="=E11-H11").number_format = "+#,##0.00;-#,##0.00;0.00"
    for c in range(1, 10):
        cell = ws2.cell(row=11, column=c)
        cell.border = TOTAL_B
        cell.fill = _fill(SUBTOTAL_HEX)
        cell.font = _font(10, True, NAVY_HEX)
        cell.alignment = Alignment(horizontal="left" if c in (1, 3) else "right", vertical="center")

    # Fitted GLM parameter block (Rows 13-22)
    ws2.cell(row=13, column=1, value="Fitted Directional Gamma Log-Link GLM Parameters and Archive Check").font = _font(11, True, NAVY_HEX)
    params2 = [
        ("Unified Weekly Barometry Rows (SQLite legacy + v2)", figs["barometry_total_rows"], "#,##0"),
        ("Ambient Pressure Elevation Span (kPa)", figs["baro_span_kpa"], "0.00"),
        ("Temperature Slope (beta_temp per deg C)", figs["step1_beta_temp"], "0.0000"),
        ("Normalized Dust-Soiling Index Slope (beta_dust)", figs["step1_beta_dust"], "0.0000"),
        ("Enclosure Age Slope (beta_age per yr)", figs["step1_beta_age"], "0.0000"),
        ("Symmetric |Purge Shift| Slope (beta_abs_du)", figs["step1_beta_abs_du"], "0.0000"),
        ("Directional sgn(dP) * Purge Shift Slope (beta_dir_du)", figs["step1_beta_dir_du"], "0.0000"),
        ("In-Sample Log R^2 (Unsigned vs Directional)", f"{figs['step1_hur_log_r2']:.3f} vs {figs['step1_gold_log_r2']:.3f}", "@"),
        ("2025-26 Stressed vs Relieved Log-Mean Contrast (Obs vs Pred)", f"+{figs['diagnostics']['polarity_contrast_obs']:.3f} vs +{figs['diagnostics']['polarity_contrast_golden']:.3f}", "@"),
    ]
    for k, (lbl, val, fmt) in enumerate(params2):
        rr = 14 + k
        ws2.row_dimensions[rr].height = 19
        ws2.cell(row=rr, column=1, value=lbl).font = _font(9.5, False, SLATE_HEX)
        ws2.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=4)
        c_val = ws2.cell(row=rr, column=5, value=val)
        if fmt != "@":
            c_val.number_format = fmt
        c_val.font = _font(9.5, True, NAVY_HEX)
        c_val.alignment = Alignment(horizontal="right", vertical="center")
        for c in range(1, 6):
            ws2.cell(row=rr, column=c).border = GRID_B

    _set_widths(ws2, [18, 16, 22, 16, 19, 17, 17, 20, 20])
    ws2.freeze_panes = "A5"

    # =====================================================================
    # TAB 3: Spectral_Cascade_Ledger (Step 2)
    # =====================================================================
    ws3 = wb.create_sheet("Spectral_Cascade_Ledger")
    _banner(
        ws3,
        "Independent Step 2: FY2027/28 Primary Spectral-Tracker Fault Exposure by Tier",
        "Cross-station synoptic aerosol stripping + quiet own-noise-floor onset dating across 65,700 hourly residuals",
        9,
    )

    headers3 = [
        "Observatory",
        "Network Tier",
        "Quiet Own-Noise Floor (W/m^2)",
        "FY27 Duty Ratio",
        "Golden Primary Faults (h/yr)",
        "Accepted Band Low (h/yr)",
        "Accepted Band High (h/yr)",
        "Raw Alert-Peak Attribution (h/yr)",
        "Reclassification Delta (h/yr)",
    ]
    for c, h in enumerate(headers3, 1):
        ws3.cell(row=4, column=c, value=h)
    _apply_header_row(ws3, 4, len(headers3))

    for i, obs in enumerate(core.OBSERVATORIES):
        r = 5 + i
        lo, hi = figs["step2_bands_all"][obs]
        ws3.row_dimensions[r].height = 20
        ws3.cell(row=r, column=1, value=obs)
        ws3.cell(row=r, column=2, value=WD.STATION_META[obs]["tier"])
        ws3.cell(row=r, column=3, value=figs["step2_quiet_sigma_by_obs"][obs]).number_format = "0.00"
        ws3.cell(row=r, column=4, value=round(float(P["s2"]["duty_2027"][i]), 4)).number_format = "0.0000"
        ws3.cell(row=r, column=5, value=figs["step2_golden_by_obs"][obs]).number_format = "#,##0.00"
        ws3.cell(row=r, column=6, value=lo).number_format = "#,##0.00"
        ws3.cell(row=r, column=7, value=hi).number_format = "#,##0.00"
        ws3.cell(row=r, column=8, value=figs["step2_hurried_by_obs"][obs]).number_format = "#,##0.00"
        ws3.cell(row=r, column=9, value=f"=E{r}-H{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        is_graded = obs in ("Huasco Bench", "Taltal Bluff")
        for c in range(1, 10):
            cell = ws3.cell(row=r, column=c)
            cell.border = GRID_B
            cell.fill = _fill(OPT_HEX if is_graded else (ALT_HEX if i % 2 == 1 else WHITE_HEX))
            cell.font = _font(10, is_graded, NAVY_HEX if is_graded else "0F172A")
            cell.alignment = Alignment(horizontal="left" if c in (1, 2) else "right", vertical="center")

    # Upstream Subtotal (Row 11: rows 5..8), Downstream Subtotal (Row 12: rows 9..10), Total (Row 13)
    for rr, lbl, rng_str in [
        (11, "Upstream Reference Tier (H_up)", "5:8"),
        (12, "Downstream Receiver Tier (H_down)", "9:10"),
        (13, "Network Total Primary Spectral Faults", "11:12"),
    ]:
        ws3.row_dimensions[rr].height = 21
        ws3.cell(row=rr, column=1, value=lbl)
        ws3.cell(row=rr, column=2, value="Subtotal" if rr < 13 else "Total")
        ws3.cell(row=rr, column=3, value="")
        ws3.cell(row=rr, column=4, value="")
        ws3.cell(row=rr, column=5, value=f"=SUM(E{rng_str.split(':')[0]}:E{rng_str.split(':')[1]})").number_format = "#,##0.00"
        ws3.cell(row=rr, column=6, value=f"=SUM(F{rng_str.split(':')[0]}:F{rng_str.split(':')[1]})").number_format = "#,##0.00"
        ws3.cell(row=rr, column=7, value=f"=SUM(G{rng_str.split(':')[0]}:G{rng_str.split(':')[1]})").number_format = "#,##0.00"
        ws3.cell(row=rr, column=8, value=f"=SUM(H{rng_str.split(':')[0]}:H{rng_str.split(':')[1]})").number_format = "#,##0.00"
        ws3.cell(row=rr, column=9, value=f"=E{rr}-H{rr}").number_format = "+#,##0.00;-#,##0.00;0.00"
        for c in range(1, 10):
            cell = ws3.cell(row=rr, column=c)
            cell.border = TOTAL_B if rr == 13 else GRID_B
            cell.fill = _fill(SUBTOTAL_HEX if rr == 13 else ICE_HEX)
            cell.font = _font(10, True, NAVY_HEX)
            cell.alignment = Alignment(horizontal="left" if c in (1, 2) else "right", vertical="center")

    # Summary Diagnostics (Rows 15-21)
    ws3.cell(row=15, column=1, value="Spectral Telemetry Conformance and Directed Propagation Diagnostics").font = _font(11, True, NAVY_HEX)
    params3 = [
        ("Hourly Clear-Sky Spectral Residual Rows (2022-2026)", figs["spectral_residual_rows"], "#,##0"),
        ("Early-2022 mW/cm^2 Rows Harmonized to W/m^2 (x10)", figs["spectral_mw_cm2_rows"], "#,##0"),
        ("Unique Logged Spectral Fault Episodes (Single / Dual Alert)", f"{figs['spectral_unique_episodes']} ({figs['spectral_single_alert_episodes']} single / {figs['spectral_dual_alert_episodes']} dual)", "@"),
        ("Sustained Own-Norm Onset Rule", "|Z| >= 3.5 for 2 consecutive daylight slots in [-9, +10] slot window", "@"),
        ("De-Synopted Huasco -> Taltal Lag-3 Slot Correlation (Fwd vs Rev)", f"r = {figs['diagnostics']['spectral_r_fwd']:.3f} vs {figs['diagnostics']['spectral_r_rev']:.3f} (asym +{figs['diagnostics']['spectral_ccf_asym_obs']:.3f}; {figs['diagnostics']['hb_tb_origin_hb']}/{figs['diagnostics']['hb_tb_dual']} dual eps)", "@"),
    ]
    for k, (lbl, val, fmt) in enumerate(params3):
        rr = 16 + k
        ws3.row_dimensions[rr].height = 19
        ws3.cell(row=rr, column=1, value=lbl).font = _font(9.5, False, SLATE_HEX)
        ws3.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=4)
        c_val = ws3.cell(row=rr, column=5, value=val)
        if fmt != "@":
            c_val.number_format = fmt
        c_val.font = _font(9.5, True, NAVY_HEX)
        c_val.alignment = Alignment(horizontal="right", vertical="center")
        for c in range(1, 6):
            ws3.cell(row=rr, column=c).border = GRID_B

    _set_widths(ws3, [26, 14, 18, 14, 19, 17, 17, 21, 20])
    ws3.freeze_panes = "A5"

    # =====================================================================
    # TAB 4: Pyranometer_False_Alarms (Step 3)
    # =====================================================================
    ws4 = wb.create_sheet("Pyranometer_False_Alarms")
    _banner(
        ws4,
        "Independent Step 3: FY2027/28 Broadband Pyranometer Watchdog False-Alarm Dispatches",
        "Per-unit DC-bus fan-hold crossing model integrated across 36 pyranometers (220 checks/unit/yr) and thresholds 6 to 16 W/m^2",
        11,
    )

    headers4a = [
        "Observatory",
        "Pyranometers",
        "Hist Mean Float (V)",
        "FY27 Shift (V)",
        "Hist Stall Rate (%)",
        "FY27 Stall Rate (%)",
        "Golden Dispatches @ 8 W/m^2",
        "Band Low @ 8 W/m^2",
        "Band High @ 8 W/m^2",
        "Smooth Raw-V Spline @ 8 W/m^2",
        "Crossing Correction Delta",
    ]
    for c, h in enumerate(headers4a, 1):
        ws4.cell(row=4, column=c, value=h)
    _apply_header_row(ws4, 4, len(headers4a))

    for i, obs in enumerate(core.OBSERVATORIES):
        r = 5 + i
        lo, hi = figs["step3_bands_all_t08"][obs]
        ws4.row_dimensions[r].height = 20
        ws4.cell(row=r, column=1, value=obs)
        ws4.cell(row=r, column=2, value=core.N_PYR_PER_OBS).number_format = "0"
        ws4.cell(row=r, column=3, value=round(float(core.S3_VBUS_HIST_MEAN[i]), 2)).number_format = "0.00"
        ws4.cell(row=r, column=4, value=round(float(P["s3"]["vbus_shift_by_obs"][i]), 2)).number_format = "+0.00;-0.00;0.00"
        ws4.cell(row=r, column=5, value=figs["step3_hist_stall_pct"][obs] / 100.0).number_format = "0.0%"
        ws4.cell(row=r, column=6, value=figs["step3_fy27_stall_pct"][obs] / 100.0).number_format = "0.0%"
        ws4.cell(row=r, column=7, value=figs["step3_fa_by_obs_t08_golden"][obs]).number_format = "#,##0.00"
        ws4.cell(row=r, column=8, value=lo).number_format = "#,##0.00"
        ws4.cell(row=r, column=9, value=hi).number_format = "#,##0.00"
        ws4.cell(row=r, column=10, value=figs["step3_fa_by_obs_t08_hurried"][obs]).number_format = "#,##0.00"
        ws4.cell(row=r, column=11, value=f"=G{r}-J{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        is_graded = obs in ("Atacama Crest", "Huasco Bench")
        for c in range(1, 12):
            cell = ws4.cell(row=r, column=c)
            cell.border = GRID_B
            cell.fill = _fill(OPT_HEX if is_graded else (ALT_HEX if i % 2 == 1 else WHITE_HEX))
            cell.font = _font(10, is_graded, NAVY_HEX if is_graded else "0F172A")
            cell.alignment = Alignment(horizontal="left" if c == 1 else "right", vertical="center")

    # Total row for Table A (Row 11)
    ws4.row_dimensions[11].height = 22
    ws4.cell(row=11, column=1, value="Network Total @ 8 W/m^2")
    ws4.cell(row=11, column=2, value="=SUM(B5:B10)").number_format = "0"
    ws4.cell(row=11, column=3, value="=AVERAGE(C5:C10)").number_format = "0.00"
    ws4.cell(row=11, column=4, value="")
    ws4.cell(row=11, column=5, value="=AVERAGE(E5:E10)").number_format = "0.0%"
    ws4.cell(row=11, column=6, value="=AVERAGE(F5:F10)").number_format = "0.0%"
    ws4.cell(row=11, column=7, value="=SUM(G5:G10)").number_format = "#,##0.00"
    ws4.cell(row=11, column=8, value="=SUM(H5:H10)").number_format = "#,##0.00"
    ws4.cell(row=11, column=9, value="=SUM(I5:I10)").number_format = "#,##0.00"
    ws4.cell(row=11, column=10, value="=SUM(J5:J10)").number_format = "#,##0.00"
    ws4.cell(row=11, column=11, value="=G11-J11").number_format = "+#,##0.00;-#,##0.00;0.00"
    for c in range(1, 12):
        cell = ws4.cell(row=11, column=c)
        cell.border = TOTAL_B
        cell.fill = _fill(SUBTOTAL_HEX)
        cell.font = _font(10, True, NAVY_HEX)
        cell.alignment = Alignment(horizontal="left" if c == 1 else "right", vertical="center")

    # Table B: Complete 11-threshold x 6-station dispatch matrix (Row 15 header, Rows 16..26 data)
    ws4.cell(row=14, column=1, value="Full FY2027/28 Expected False-Alarm Dispatch Curve by Station and Threshold (6 to 16 W/m^2)").font = _font(11, True, NAVY_HEX)
    ws4.row_dimensions[14].height = 22
    headers4b = ["Threshold (W/m^2)"] + list(core.OBSERVATORIES) + ["Network N_FA(tau)", "Unadjusted Spline N_FA", "Overstatement Delta"]
    for c, h in enumerate(headers4b, 1):
        ws4.cell(row=15, column=c, value=h)
    _apply_header_row(ws4, 15, len(headers4b))

    for idx, tau in enumerate(core.THRESHOLDS):
        r = 16 + idx
        ws4.row_dimensions[r].height = 19
        ws4.cell(row=r, column=1, value=int(tau)).number_format = "0"
        st_map = figs["step3_station_fa_by_tau"][str(tau)]
        for oi, obs in enumerate(core.OBSERVATORIES):
            ws4.cell(row=r, column=2 + oi, value=st_map[obs]).number_format = "#,##0.00"
        ws4.cell(row=r, column=8, value=f"=SUM(B{r}:G{r})").number_format = "#,##0.00"
        ws4.cell(row=r, column=9, value=figs["step3_fa_by_tau_hurried"][str(tau)]).number_format = "#,##0.00"
        ws4.cell(row=r, column=10, value=f"=I{r}-H{r}").number_format = "+#,##0.00;-#,##0.00;0.00"
        is_opt = tau == figs["recommended_threshold_wm2"]
        for c in range(1, 11):
            cell = ws4.cell(row=r, column=c)
            cell.border = GRID_B
            cell.fill = _fill(OPT_HEX if is_opt else (ALT_HEX if idx % 2 == 1 else WHITE_HEX))
            cell.font = _font(9.5, is_opt or c == 8, NAVY_HEX if (is_opt or c == 8) else "0F172A")
            cell.alignment = Alignment(horizontal="center" if c == 1 else "right", vertical="center")

    # Fitted physical parameters note (Rows 28-32)
    ws4.cell(row=28, column=1, value="Fitted Convective Dome Heating & Baseline Dispersion Parameters").font = _font(10.5, True, NAVY_HEX)
    p4_rows = [
        ("Ventilated Baseline SD (Half-Normal OLS): sigma_0 + sigma_G * GHI", f"{figs['step3_base_sigma0']:.3f} + {figs['step3_base_sigma_g']:.5f} * GHI W/m^2"),
        ("Stalled Convective Heating Mean: gamma_0 + gamma_1 * (GHI/1000)", f"{figs['step3_stall_g0']:.2f} + {figs['step3_stall_g1']:.2f} * (GHI/1000) W/m^2 (SD {figs['step3_stall_sd']:.2f} W/m^2)"),
        ("Observed Step Jump across dV = 0 in [-0.30, +0.30] V & Mixture Log-Lik Gain", f"+{figs['diagnostics']['stall_step_jump_obs_wm2']:.3f} W/m^2 ({figs['diagnostics']['s3_mean_below_30']:.2f} vs {figs['diagnostics']['s3_mean_above_30']:.2f}); Delta LL = +{figs['diagnostics']['s3_mix_delta_ll']:,.1f} (w = {figs['diagnostics']['s3_mix_w_hat']:.4f} V)"),
    ]
    for k, (lbl, val) in enumerate(p4_rows):
        rr = 29 + k
        ws4.row_dimensions[rr].height = 19
        ws4.cell(row=rr, column=1, value=lbl).font = _font(9.5, False, SLATE_HEX)
        ws4.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=5)
        ws4.cell(row=rr, column=6, value=val).font = _font(9.5, True, NAVY_HEX)
        ws4.merge_cells(start_row=rr, start_column=6, end_row=rr, end_column=10)
        for c in range(1, 11):
            ws4.cell(row=rr, column=c).border = GRID_B

    _set_widths(ws4, [18, 14, 15, 14, 15, 15, 18, 16, 16, 18, 18])
    ws4.freeze_panes = "A5"

    # =====================================================================
    # TAB 5: Methodology_Notes
    # =====================================================================
    ws5 = wb.create_sheet("Methodology_Notes")
    _banner(
        ws5,
        "Calibration Methodology, Archive Conformance, and Empirical Verification Notes",
        "Prepared by Calibration Operations Desk, Andean University Radiometry Consortium (January 2027)",
        4,
    )

    notes_rows = [
        ("Topic", "Archive Scope & Specification", "Key Finding / Quantitative Evidence", "Governance Reference"),
        (
            "Archive Conformance",
            "Unified 2022-2026 SQLite barometry (scada_barometry_legacy + v2, 14,040 hPa rows -> kPa), spectral residuals (4,320 mW/cm^2 rows -> W/m^2), UTC-04:00 DC power bus -> UTC, and latest effective-date JSON certificates.",
            f"{figs['conformed_archive_rows']:,} conformed telemetry records across six observatories; upper-air radiosonde and sky-imager archives excluded as atmospheric climatology records.",
            "AURC-CAL-2027-04 Sec 1.2 & 2.3",
        ),
        (
            "Enclosure Polarity",
            "Recovered each enclosure's fixed manifold gauge-pressure sign sgn(supply - baro) after removing the 36.2 kPa enclosure-mean elevation gradient across 260 Mondays; interacted with signed purge shift in Gamma log-link GLM.",
            f"Within-enclosure 2025-26 stressed vs relieved log mean-drift contrast is +{figs['diagnostics']['polarity_contrast_obs']:.3f} observed vs +{figs['diagnostics']['polarity_contrast_golden']:.3f} predicted (+{figs['diagnostics']['polarity_contrast_unsigned_emp']:.3f} unsigned empirical; log R^2 {figs['step1_gold_log_r2']:.3f} vs {figs['step1_hur_log_r2']:.3f}). Elqui Ridge rises to {figs['s1_elqui_ridge_h']:.2f} h while Copiapo Mesa drops to {figs['s1_copiapo_mesa_h']:.2f} h.",
            "AURC-CAL-2027-04 Sec 3.1-3.2 & 5.1",
        ),
        (
            "Spectral Cascade Onset",
            "Removed shared regional synoptic aerosol variation across 65,700 daylight clear-sky slots (6 slots/day), standardized by episode-masked [-10, +22) quiet MAD floors (864 quiet slots), and dated earliest sustained departures (|Z| >= 3.5 for 2 slots in [-9, +10]).",
            f"De-synopted lag-3 slot correlation Huasco -> Taltal is r = {figs['diagnostics']['spectral_r_fwd']:.3f} vs reverse {figs['diagnostics']['spectral_r_rev']:.3f} (asymmetry +{figs['diagnostics']['spectral_ccf_asym_obs']:.3f}; {figs['diagnostics']['hb_tb_origin_hb']}/{figs['diagnostics']['hb_tb_dual']} dual-alert episodes originate at Huasco vs 0/{figs['diagnostics']['hb_tb_dual']} earliest-alert). Upstream tier rises to {figs['step2_upstream_golden_h']:.2f} h/yr.",
            "AURC-CAL-2027-04 Sec 4.1-4.2 & 5.1",
        ),
        (
            "Pyranometer Fan Crossing",
            "Joined UTC-aligned station DC bus voltages to each pyranometer's latest-effective factory fan-hold voltage (V_hold_u) to form dV = V_bus - V_hold_u, separating half-normal OLS ventilated dispersion from stalled convective dome heating.",
            f"Sharp convective heating step across dV = 0 inside [-0.30, +0.30] V is +{figs['diagnostics']['stall_step_jump_obs_wm2']:.3f} W/m^2 ({figs['diagnostics']['s3_mean_below_30']:.2f} vs {figs['diagnostics']['s3_mean_above_30']:.2f} W/m^2); joint logistic-mixture MLE confirms w = {figs['diagnostics']['s3_mix_w_hat']:.4f} V (Delta LL = +{figs['diagnostics']['s3_mix_delta_ll']:,.1f}). At 8 W/m^2, Atacama Crest falls to {figs['s3_atacama_crest_fa_08']:.2f} while Huasco Bench rises to {figs['s3_huasco_bench_fa_08']:.2f}.",
            "AURC-CAL-2027-04 Sec 2.3 & 5.1-5.2",
        ),
        (
            "Estimator Sensitivity",
            "Cross-checked Log-OLS Duan, continuous dP*du and per-station Gamma GLMs, LOO-median/trimmed-IQR/Huber onset variants, and smooth-transition, buffered/unbuffered octile-empirical, joint logistic-mixture MLE, and unbuffered Gaussian MLE crossing models.",
            f"All alternative physical specifications select 10 W/m^2 (minimum clearance >= CLP {figs['min_variant_margin_t11_m']:.2f} M across buffered/mixture variants; >= CLP 32.99 M including unbuffered empirical pooling). Unadjusted pipelines pick 16 W/m^2 and fail all three archive checks.",
            "AURC-CAL-2027-04 Sec 2.1-2.2",
        ),
    ]

    for r_offset, row_vals in enumerate(notes_rows):
        rr = 4 + r_offset
        for c, val in enumerate(row_vals, 1):
            ws5.cell(row=rr, column=c, value=val)
        if r_offset == 0:
            _apply_header_row(ws5, rr, 4)
        else:
            ws5.row_dimensions[rr].height = 68
            for c in range(1, 5):
                cell = ws5.cell(row=rr, column=c)
                cell.border = GRID_B
                cell.fill = _fill(ALT_HEX if r_offset % 2 == 0 else WHITE_HEX)
                cell.font = _font(9.5, c == 1, NAVY_HEX if c == 1 else "0F172A")
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

    _set_widths(ws5, [22, 46, 48, 26])
    ws5.freeze_panes = "A5"

    wb.save(out_path)
    created, modified = WD.CONTAINER_STAMPS["golden_xlsx"]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["lead_metrologist"],
        last_by=WD.PERSONAS["lead_metrologist"],
        created=created,
        modified=modified,
        title="AURC FY2027/28 Watchdog Calibration Workbook",
        excel=True,
        company=WD.ORG_NAME,
    )


# =========================================================================
# MATPLOTLIB CHARTS FOR PPTX (clean PNGs with Software metadata stripped)
# =========================================================================

def _fig_to_png_bytes(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)
    buf.seek(0)
    return buf


def _chart_cost_curve(figs):
    taus = core.THRESHOLDS
    tot = [figs["cost_curve"][str(t)]["total_cost_m"] for t in taus]
    disp = [figs["cost_curve"][str(t)]["cost_dispatch_m"] for t in taus]
    encl = [figs["cost_curve"][str(t)]["cost_encl_m"] for t in taus]
    spec = [figs["cost_curve"][str(t)]["cost_spec_m"] for t in taus]
    unfl = [e + s for e, s in zip(encl, spec)]

    fig, ax = plt.subplots(figsize=(7.6, 4.45))
    ax.plot(taus, tot, marker="o", linewidth=2.8, markersize=7, color="#1B365D", label="Total Expected QA Cost C(tau)")
    ax.plot(taus, disp, marker="s", linewidth=2.0, linestyle="--", markersize=5, color="#B45309", label="False-Alarm Dispatch Cost")
    ax.plot(taus, unfl, marker="^", linewidth=2.0, linestyle="-.", markersize=5, color="#0F766E", label="Unflagged Degradation Cost")

    c10 = figs["cost_optimal_m"]
    c15 = figs["cost_legacy_15_m"]
    ax.scatter([10], [c10], s=140, color="#B45309", zorder=6, edgecolor="#1B365D", linewidth=1.8)
    ax.annotate(
        f"Optimal: 10 W/m^2\nCLP {c10:,.1f} M",
        xy=(10, c10),
        xytext=(9.4, c10 - 520),
        fontsize=9.2,
        fontweight="bold",
        color="#1B365D",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF3C7", edgecolor="#B45309", lw=1.2),
        arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.4),
    )
    ax.annotate(
        f"Legacy 15 W/m^2\nCLP {c15:,.1f} M",
        xy=(15, c15),
        xytext=(13.6, c15 + 310),
        fontsize=8.6,
        color="#334155",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#EFF6FF", edgecolor="#64748B", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#64748B", lw=1.2),
    )

    ax.set_xticks(taus)
    ax.set_xlabel("Automated Watchdog Residual Threshold (W/m^2)", fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_ylabel("Expected FY2027/28 Annual Cost (CLP Millions)", fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_ylim(0, max(tot) * 1.18)
    ax.grid(True, linestyle=":", alpha=0.55, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.48, 1.13), ncol=3,
        frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0,
    )
    fig.tight_layout()
    return _fig_to_png_bytes(fig)


def _chart_step1(figs):
    obs = list(core.OBSERVATORIES)
    g = [figs["step1_golden_by_obs"][o] for o in obs]
    h = [figs["step1_hurried_by_obs"][o] for o in obs]
    y = np.arange(len(obs))
    bar_h = 0.36

    fig, ax = plt.subplots(figsize=(6.8, 4.45))
    ax.barh(y + bar_h / 2, g, height=bar_h, color="#1B365D", label="Directional Gauge-Polarity GLM (Golden)")
    ax.barh(y - bar_h / 2, h, height=bar_h, color="#94A3B8", label="Unsigned |Purge| GLM (Unadjusted)")

    for i, (gv, hv) in enumerate(zip(g, h)):
        ax.text(gv + 8, i + bar_h / 2, f"{gv:.1f} h", va="center", fontsize=8.5, fontweight="bold", color="#1B365D")
        ax.text(hv + 8, i - bar_h / 2, f"{hv:.1f} h", va="center", fontsize=8.0, color="#475569")

    ax.set_yticks(y)
    ax.set_yticklabels(obs, fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.invert_yaxis()
    ax.set_xlabel("FY2027/28 Expected Thermal-Drift Exposure (hours/year)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_xlim(0, max(g) * 1.24)
    ax.grid(axis="x", linestyle=":", alpha=0.55, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.48, 1.12), ncol=2,
        frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.1,
    )
    fig.tight_layout()
    return _fig_to_png_bytes(fig)


def _chart_step2(figs):
    obs = list(core.OBSERVATORIES)
    g = [figs["step2_golden_by_obs"][o] for o in obs]
    h = [figs["step2_hurried_by_obs"][o] for o in obs]
    y = np.arange(len(obs))
    bar_h = 0.36

    fig, ax = plt.subplots(figsize=(6.8, 4.45))
    colors_g = ["#0F766E" if o in core.UPSTREAM_TIER else "#B45309" for o in obs]
    ax.barh(y + bar_h / 2, g, height=bar_h, color=colors_g, label="De-Synopted Own-Norm Onset (Golden)")
    ax.barh(y - bar_h / 2, h, height=bar_h, color="#CBD5E1", edgecolor="#64748B", linewidth=0.6, label="Raw Alert-Peak Attribution (Unadjusted)")
    ax.axhline(3.5, color="#475569", linestyle="--", linewidth=1.0, alpha=0.7)
    ax.text(468, 0.05, "Upstream Reference Tier", fontsize=8.3, fontweight="bold", color="#0F766E", ha="right",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#F0FDFA", edgecolor="#0F766E", lw=0.7))
    ax.text(468, 4.35, "Downstream Receiver Tier", fontsize=8.3, fontweight="bold", color="#B45309", ha="right",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFBEB", edgecolor="#B45309", lw=0.7))

    for i, (gv, hv) in enumerate(zip(g, h)):
        ax.text(gv + 6, i + bar_h / 2, f"{gv:.1f} h", va="center", fontsize=8.5, fontweight="bold", color="#0F172A")
        ax.text(hv + 6, i - bar_h / 2, f"{hv:.1f} h", va="center", fontsize=8.0, color="#475569")

    ax.set_yticks(y)
    ax.set_yticklabels(obs, fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.invert_yaxis()
    ax.set_xlabel("FY2027/28 Primary Spectral-Tracker Fault Hours (hours/year)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_xlim(0, 480)
    ax.grid(axis="x", linestyle=":", alpha=0.55, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.48, 1.12), ncol=2,
        frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0,
    )
    fig.tight_layout()
    return _fig_to_png_bytes(fig)


def _chart_step3(figs, P):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.7, 4.4), gridspec_kw={"width_ratios": [1.15, 1.0]})

    obs = list(core.OBSERVATORIES)
    short_names = ["Atacama", "Copiapo", "Elqui", "Huasco", "Pampa", "Taltal"]
    g = [figs["step3_fa_by_obs_t08_golden"][o] for o in obs]
    h = [figs["step3_fa_by_obs_t08_hurried"][o] for o in obs]
    y = np.arange(len(obs))
    bh = 0.36
    ax1.barh(y + bh / 2, g, height=bh, color="#1B365D", label="Fan-Hold Crossing (Golden)")
    ax1.barh(y - bh / 2, h, height=bh, color="#94A3B8", label="Raw-V Spline (Unadjusted)")
    for i, (gv, hv) in enumerate(zip(g, h)):
        ax1.text(gv + 14, i + bh / 2, f"{gv:.0f}", va="center", fontsize=8.0, fontweight="bold", color="#1B365D")
        ax1.text(hv + 14, i - bh / 2, f"{hv:.0f}", va="center", fontsize=7.6, color="#475569")
    ax1.set_yticks(y)
    ax1.set_yticklabels(short_names, fontsize=8.8, fontweight="bold", color="#1E293B")
    ax1.invert_yaxis()
    ax1.set_xlabel("Dispatches/yr @ 8 W/m^2", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax1.set_title("Station Dispatches @ 8 W/m^2", fontsize=9.8, fontweight="bold", color="#1B365D", pad=36)
    ax1.set_xlim(0, max(g) * 1.24)
    ax1.grid(axis="x", linestyle=":", alpha=0.5, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, 1.10), ncol=2, fontsize=6.9, frameon=True, facecolor="white")

    s3 = P["s3"]
    dv = s3["rows_vbus_log"] - s3["pyr_vhold"][s3["rows_pyr"]]
    res = s3["resid"]
    edges = np.linspace(-0.80, 0.80, 17)
    mids, means = [], []
    for k in range(len(edges) - 1):
        m = (dv >= edges[k]) & (dv < edges[k + 1])
        if np.sum(m) >= 20:
            mids.append(0.5 * (edges[k] + edges[k + 1]))
            means.append(float(np.mean(res[m])))
    ax2.axvline(0.0, color="#B45309", linestyle="--", linewidth=1.5, label="Fan-Hold Crossing (dV = 0)")
    ax2.plot(mids, means, marker="o", linewidth=2.2, markersize=5, color="#0F766E")
    ax2.annotate(
        f"+{figs['diagnostics']['stall_step_jump_obs_wm2']:.1f} W/m^2\nstep jump",
        xy=(-0.05, 9.8),
        xytext=(0.14, 7.2),
        fontsize=8.2,
        fontweight="bold",
        color="#B45309",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF3C7", edgecolor="#B45309"),
        arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.2),
    )
    ax2.set_xlabel("Voltage Margin dV = V_bus - V_hold (V)", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax2.set_ylabel("Mean Watchdog Residual (W/m^2)", fontsize=8.8, fontweight="bold", color="#1E293B")
    ax2.set_title("Convective Heating Step at dV = 0", fontsize=9.8, fontweight="bold", color="#1B365D", pad=36)
    ax2.grid(True, linestyle=":", alpha=0.5, color="#CBD5E1")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.50, 1.10), fontsize=7.3, frameon=True, facecolor="white")

    fig.tight_layout()
    return _fig_to_png_bytes(fig)


# =========================================================================
# PPTX HELPER PRIMITIVES
# =========================================================================

def _add_slide_chrome(slide, title_text, subtitle_text, page_no):
    # Subtle off-white background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = RGB_WHITE

    # Top navy header bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGB_NAVY
    bar.line.fill.background()

    # Accent strip under header
    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.06))
    acc.fill.solid()
    acc.fill.fore_color.rgb = RGB_COPPER
    acc.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.10), Inches(12.2), Inches(0.46))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = RGB_WHITE

    tb2 = slide.shapes.add_textbox(Inches(0.55), Inches(0.56), Inches(12.2), Inches(0.30))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_top = tf2.margin_right = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.text = subtitle_text
    p2.font.name = "Calibri"
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = RGB_ICE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.10), Inches(10.5), Inches(0.28))
    p_ft = ft.text_frame.paragraphs[0]
    p_ft.text = f"Andean University Radiometry Consortium (AURC)  |  FY2027/28 Watchdog Calibration Review  |  {WD.PERSONAS['lead_metrologist']}"
    p_ft.font.name = "Calibri"
    p_ft.font.size = Pt(9)
    p_ft.font.color.rgb = RGB_MUTED

    pg = slide.shapes.add_textbox(Inches(12.1), Inches(7.10), Inches(0.75), Inches(0.28))
    p_pg = pg.text_frame.paragraphs[0]
    p_pg.alignment = PP_ALIGN.RIGHT
    p_pg.text = f"{page_no} / 6"
    p_pg.font.name = "Calibri"
    p_pg.font.size = Pt(9.5)
    p_pg.font.bold = True
    p_pg.font.color.rgb = RGB_NAVY


def _add_card(slide, left, top, width, height, heading, big_val, subtext, bg_rgb=RGB_ICE, accent_rgb=RGB_NAVY):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = bg_rgb
    box.line.color.rgb = RGB_LINE
    box.line.width = Pt(1.0)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = heading
    p1.font.name = "Calibri"
    p1.font.size = Pt(10.5)
    p1.font.bold = True
    p1.font.color.rgb = RGB_SLATE

    p2 = tf.add_paragraph()
    p2.text = big_val
    p2.font.name = "Calibri"
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = accent_rgb
    p2.space_before = Pt(4)
    p2.space_after = Pt(4)

    p3 = tf.add_paragraph()
    p3.text = subtext
    p3.font.name = "Calibri"
    p3.font.size = Pt(10)
    p3.font.color.rgb = RGB_DARK


def _add_bullets_panel(slide, left, top, width, height, heading, items):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = RGB_BG
    box.line.color.rgb = RGB_LINE
    box.line.width = Pt(1.0)

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.18), Inches(width - 0.44), Inches(height - 0.32))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = "Calibri"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = RGB_NAVY
    p0.space_after = Pt(8)

    for lead, body in items:
        p = tf.add_paragraph()
        p.space_after = Pt(9)
        r1 = p.add_run()
        r1.text = f"- {lead}: "
        r1.font.name = "Calibri"
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = RGB_NAVY
        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(11)
        r2.font.color.rgb = RGB_DARK


def build_deck(figs, P, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: Decision Up Front (Executive Recommendation)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s1,
        "Recommendation: Set FY2027/28 Watchdog Alert Threshold to 10 W/m^2",
        "Tightening from the legacy 15 W/m^2 line cuts expected annual quality-assurance cost by CLP 399.49 M (-16.9%)",
        1,
    )

    # Hero Recommendation Callout Banner
    hero = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.25), Inches(12.23), Inches(1.52))
    hero.adjustments[0] = 0.04
    hero.fill.solid()
    hero.fill.fore_color.rgb = RGB_SAND
    hero.line.color.rgb = RGB_COPPER
    hero.line.width = Pt(1.8)

    htb = s1.shapes.add_textbox(Inches(0.82), Inches(1.38), Inches(11.7), Inches(1.28))
    htf = htb.text_frame
    htf.word_wrap = True
    hp1 = htf.paragraphs[0]
    hp1.text = f"ADOPTED FY2027/28 WATCHDOG THRESHOLD: 10 W/m^2   |   EXPECTED ANNUAL QA COST: CLP {figs['cost_optimal_m']:,.2f} M"
    hp1.font.name = "Calibri"
    hp1.font.size = Pt(16.5)
    hp1.font.bold = True
    hp1.font.color.rgb = RGB_NAVY
    hp1.space_after = Pt(6)

    hp2 = htf.add_paragraph()
    hp2.text = (
        f"Tightening from the legacy 15 W/m^2 threshold (CLP {figs['cost_legacy_15_m']:,.2f} M/yr) delivers "
        f"CLP {figs['cost_saving_vs_legacy_m']:,.2f} M/yr in net expected QA savings ({figs['cost_saving_vs_legacy_pct']:.1f}%) "
        f"across all six northern Chilean observatories. Setting 10 W/m^2 clears adjacent thresholds 9 W/m^2 "
        f"(CLP {figs['cost_t09_m']:,.2f} M) by CLP {figs['margin_vs_t09_m']:.2f} M and 11 W/m^2 "
        f"(CLP {figs['cost_t11_m']:,.2f} M) by CLP {figs['margin_vs_t11_m']:.2f} M, while rejecting unadjusted models that pick 16 W/m^2."
    )
    hp2.font.name = "Calibri"
    hp2.font.size = Pt(11.5)
    hp2.font.color.rgb = RGB_DARK

    # 3 KPI Cards (one per independent radiometric subsystem)
    _add_card(
        s1, 0.55, 3.05, 3.88, 1.85,
        "ENCLOSURE THERMAL DRIFT (D_encl)",
        f"{figs['step1_total_golden_h']:,.1f} h/yr",
        f"Elqui Ridge {figs['s1_elqui_ridge_h']:.1f} h vs Copiapo Mesa {figs['s1_copiapo_mesa_h']:.1f} h under gauge-polarity shifts (+50% over unsigned GLM).",
        RGB_ICE, RGB_NAVY,
    )
    _add_card(
        s1, 4.72, 3.05, 3.88, 1.85,
        "UPSTREAM SPECTRAL FAULTS (H_up)",
        f"{figs['step2_upstream_golden_h']:,.1f} h/yr",
        f"Huasco Bench {figs['s2_huasco_bench_h']:.1f} h vs Taltal Bluff {figs['s2_taltal_bluff_h']:.1f} h after de-synopted onset dating (3.0x raw alert share).",
        RGB_ICE, RGB_TEAL,
    )
    _add_card(
        s1, 8.90, 3.05, 3.88, 1.85,
        "FALSE-ALARM DISPATCHES @ 10 W/m^2",
        f"{figs['step3_fa_network_t10']:,.1f} /yr",
        f"Down from {figs['step3_fa_network_t10_hurried']:,.1f}/yr spline estimate as LiFePO4 DC upgrades lift four stations above unit fan-hold thresholds.",
        RGB_ICE, RGB_COPPER,
    )

    # Bottom governance note strip
    _add_bullets_panel(
        s1, 0.55, 5.15, 12.23, 1.72,
        "Why Unadjusted Calibration Pipelines Err Toward 16 W/m^2",
        [
            ("Three compounding biases", "Ignoring enclosure gauge-pressure polarity understates network thermal drift by 712 h/yr; raw NDJSON peak attribution misassigns 563 h/yr from upstream to downstream; and raw-voltage models overstate dispatches at 10 W/m^2 by 733/yr."),
            ("Physical archive confirmation", f"All three subsystem models pass independent 2022-2026 archive checks (enclosure log R^2 {figs['step1_gold_log_r2']:.3f} vs {figs['step1_hur_log_r2']:.3f}; {figs['diagnostics']['hb_tb_origin_hb']}/{figs['diagnostics']['hb_tb_dual']} dual-alert spectral origin reversals; fan-hold mixture Delta LL +{figs['diagnostics']['s3_mix_delta_ll']:,.1f}) and hold 10 W/m^2 across alternative estimators."),
        ],
    )

    # ------------------------------------------------------------------
    # SLIDE 2: Convex QA Cost Curve Across 6..16 W/m^2
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s2,
        "Total Expected QA Cost Reaches a Clean Minimum at 10 W/m^2",
        "Balancing remote field-dispatch expense (CLP 985k/dispatch) against unflagged enclosure drift and upstream spectral faults",
        2,
    )
    s2.shapes.add_picture(_chart_cost_curve(figs), Inches(0.48), Inches(1.22), width=Inches(7.95))

    _add_bullets_panel(
        s2, 8.62, 1.25, 4.18, 5.55,
        "Cost Structure at 10 W/m^2",
        [
            ("Dispatch expense", f"CLP {figs['cost_curve']['10']['cost_dispatch_m']:,.2f} M ({figs['step3_fa_network_t10']:,.1f} dispatches/yr at CLP 0.985 M each; 67.8% of total QA cost)."),
            ("Unflagged enclosure drift", f"CLP {figs['cost_curve']['10']['cost_encl_m']:,.2f} M (24.0% miss rate on {figs['step1_total_golden_h']:,.1f} h/yr at CLP 0.760 M/h)."),
            ("Unflagged spectral faults", f"CLP {figs['cost_curve']['10']['cost_spec_m']:,.2f} M (26.5% upstream miss on {figs['step2_upstream_golden_h']:,.1f} h plus 3.0% downstream on {figs['step2_downstream_golden_h']:,.1f} h)."),
            ("Clearance over neighbors", f"Beats 9 W/m^2 by CLP {figs['margin_vs_t09_m']:.2f} M/yr and 11 W/m^2 by CLP {figs['margin_vs_t11_m']:.2f} M/yr; holds 10 W/m^2 under +/-20% single-channel stress tests."),
        ],
    )

    # ------------------------------------------------------------------
    # SLIDE 3: Independent Step 1 (Enclosure Thermal Drift)
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s3,
        "Enclosure Drift Rises to 2,126.5 h/yr Once Gauge-Pressure Polarity Is Recovered",
        "Subtracting altitude-varying ambient barometry across the 36.2 kPa Andean gradient resolves opposite purge responses",
        3,
    )
    s3.shapes.add_picture(_chart_step1(figs), Inches(0.48), Inches(1.22), width=Inches(7.35))

    _add_bullets_panel(
        s3, 8.05, 1.25, 4.75, 5.55,
        "Physical Mechanism & Empirical Check",
        [
            ("Why unsigned GLM fails", f"Across 216 historical enclosures (exact 108 positive / 108 negative), pooled signed purge slopes cancel to zero while symmetric |purge| turbulence yields log R^2 = {figs['step1_hur_log_r2']:.3f}, hiding the directional effect."),
            ("Unified SQLite barometry", f"Merging legacy and post-July 2024 SCADA tables (56,160 weekly rows, harmonizing 14,040 hPa rows to kPa) and computing supply minus ambient removes the {figs['baro_span_kpa']:.2f} kPa elevation gradient, recovering fixed polarity per housing."),
            ("Bidirectional FY27 reversal", f"Elqui Ridge (18 positive / 2 negative active at +25% purge) climbs to {figs['s1_elqui_ridge_h']:.2f} h/yr (band {figs['bands']['s1_elqui_ridge_h'][0]:.1f}-{figs['bands']['s1_elqui_ridge_h'][1]:.1f}), while Copiapo Mesa (2 positive / 18 negative) drops to {figs['s1_copiapo_mesa_h']:.2f} h/yr."),
            ("Archive check", f"2025-26 stressed vs relieved log mean-drift contrast is +{figs['diagnostics']['polarity_contrast_obs']:.3f} observed vs +{figs['diagnostics']['polarity_contrast_golden']:.3f} predicted (+{figs['diagnostics']['polarity_contrast_unsigned_emp']:.3f} unsigned empirical; log R^2 {figs['step1_gold_log_r2']:.3f})."),
        ],
    )

    # ------------------------------------------------------------------
    # SLIDE 4: Independent Step 2 (Spectral Tracker Cascades)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s4,
        "De-Synopted Onset Dating Triples Upstream Spectral Exposure to 846.5 h/yr",
        "Quiet upstream reference benches initiate 3-slot lagged cascades amplified 2.4x into noisy downstream receivers",
        4,
    )
    s4.shapes.add_picture(_chart_step2(figs), Inches(0.48), Inches(1.22), width=Inches(7.35))

    _add_bullets_panel(
        s4, 8.05, 1.25, 4.75, 5.55,
        "Why Raw Alert Streams Misattribute Cascades",
        [
            ("Shared synoptic aerosol veil", f"Stripping the network-wide synoptic field across 65,700 clear-sky daylight slots (4,320 early-2022 mW/cm^2 rows harmonized x10) uncovers tight upstream quiet MAD floors (0.86-0.96 W/m^2) vs noisy downstream receivers (3.48-3.65 W/m^2)."),
            ("Sub-15 W/m^2 silent precursors", f"In over half of directed cascades, upstream ramps remain below the 15.0 W/m^2 alert line while 2.4x amplified downstream stations breach first, causing raw alert peaks to credit Taltal Bluff with {figs['step2_hurried_by_obs']['Taltal Bluff']:.1f} h."),
            ("Single-origin onset reversal", f"Sustained own-norm onset (|Z| >= 3.5 for 2 daylight slots) moves Huasco Bench from {figs['step2_hurried_by_obs']['Huasco Bench']:.1f} to {figs['s2_huasco_bench_h']:.2f} h/yr (band {figs['bands']['s2_huasco_bench_h'][0]:.1f}-{figs['bands']['s2_huasco_bench_h'][1]:.1f}) and Taltal Bluff down to {figs['s2_taltal_bluff_h']:.2f} h/yr."),
            ("Directed lag-3 confirmation", f"Huasco -> Taltal lag-3 slot correlation is r = {figs['diagnostics']['spectral_r_fwd']:.3f} vs {figs['diagnostics']['spectral_r_rev']:.3f} reverse (asymmetry +{figs['diagnostics']['spectral_ccf_asym_obs']:.3f}; {figs['diagnostics']['hb_tb_origin_hb']}/{figs['diagnostics']['hb_tb_dual']} dual-alert episodes originate at Huasco vs 0/{figs['diagnostics']['hb_tb_dual']} earliest-alert)."),
        ],
    )

    # ------------------------------------------------------------------
    # SLIDE 5: Independent Step 3 (Broadband Pyranometer Crossing)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s5,
        "Fan-Hold Voltage Crossing Reverses Atacama Crest and Huasco Bench Dispatches",
        "Aligning UTC-04:00 DC bus telemetry with latest-effective acceptance certificates captures the +9.3 W/m^2 stall step",
        5,
    )
    s5.shapes.add_picture(_chart_step3(figs, P), Inches(0.45), Inches(1.24), width=Inches(8.15))

    _add_bullets_panel(
        s5, 8.78, 1.25, 4.02, 5.55,
        "Crossing-Point Physics",
        [
            ("Hardware acceptance link", "Each of 36 pyranometers carries its own factory fan-hold voltage (11.65-13.28 V) in the latest effective-date JSON revision; fans stall when V_bus < V_hold_u."),
            ("GHI-coupled convective heating", f"Stalled domes add {figs['step3_stall_g0']:.2f} + {figs['step3_stall_g1']:.2f}*(GHI/1000) W/m^2 offset (observed jump +{figs['diagnostics']['stall_step_jump_obs_wm2']:.2f} W/m^2 at dV = 0; joint mixture Delta LL = +{figs['diagnostics']['s3_mix_delta_ll']:,.1f}, w = {figs['diagnostics']['s3_mix_w_hat']:.4f} V)."),
            ("Opposite station swings", f"At 8 W/m^2, Atacama Crest (+0.80 V upgrade) plunges from {figs['step3_fa_by_obs_t08_direct']['Atacama Crest']:.0f} historical to {figs['s3_atacama_crest_fa_08']:.2f} dispatches/yr (band {figs['bands']['s3_atacama_crest_fa_08'][0]:.1f}-{figs['bands']['s3_atacama_crest_fa_08'][1]:.1f}), while Huasco Bench (-0.70 V eco cut) surges to {figs['s3_huasco_bench_fa_08']:.2f}."),
            ("Non-crossing units retained", f"Elqui Ridge keeps two 13.2 V high-hold units stalled even post-upgrade ({figs['step3_fa_by_obs_t08_golden']['Elqui Ridge']:.1f} dispatches @ 8 W/m^2)."),
        ],
    )

    # ------------------------------------------------------------------
    # SLIDE 6: Decision Matrix & FY2027/28 Operational Rollout
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s6,
        "Threshold Decision Matrix and FY2027/28 Implementation Plan",
        "10 W/m^2 remains optimal across all alternative directional, de-synopting, and fan-crossing estimation specifications",
        6,
    )

    # Styled native PowerPoint table comparing key thresholds (8, 9, 10, 11, 15, 16 W/m^2)
    t_rows = [8, 9, 10, 11, 15, 16]
    tbl_shape = s6.shapes.add_table(len(t_rows) + 1, 7, Inches(0.55), Inches(1.25), Inches(12.23), Inches(3.20))
    tbl = tbl_shape.table
    col_w = [1.45, 1.65, 1.75, 1.85, 1.85, 1.85, 1.83]
    for ci, w in enumerate(col_w):
        tbl.columns[ci].width = Inches(w)

    hdrs = [
        "Threshold",
        "Expected Dispatches",
        "Dispatch Cost (CLP M)",
        "Missed Encl. (CLP M)",
        "Missed Spectral (CLP M)",
        "Total QA Cost (CLP M)",
        "Vs Optimal (CLP M)",
    ]
    for ci, h in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGB_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Calibri"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = RGB_WHITE

    for r_i, tau in enumerate(t_rows, 1):
        row_d = figs["cost_curve"][str(tau)]
        delta = row_d["total_cost_m"] - figs["cost_optimal_m"]
        is_opt = tau == 10
        is_leg = tau == 15
        vals = [
            f"{tau} W/m^2" + (" *" if is_opt else (" (Legacy)" if is_leg else "")),
            f"{row_d['n_fa']:,.1f}",
            f"{row_d['cost_dispatch_m']:,.2f}",
            f"{row_d['cost_encl_m']:,.2f}",
            f"{row_d['cost_spec_m']:,.2f}",
            f"{row_d['total_cost_m']:,.2f}",
            "RECOMMENDED" if is_opt else f"+{delta:,.2f}",
        ]
        for ci, v in enumerate(vals):
            cell = tbl.cell(r_i, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGB_SAND if is_opt else (RGB_ICE if is_leg else (RGB_BG if r_i % 2 == 0 else RGB_WHITE))
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = v
            p.alignment = PP_ALIGN.CENTER if ci in (0, 6) else PP_ALIGN.RIGHT
            p.font.name = "Calibri"
            p.font.size = Pt(10.5)
            p.font.bold = is_opt or ci == 5
            p.font.color.rgb = RGB_NAVY if is_opt else RGB_DARK

    # Bottom 2 side-by-side rollout & sensitivity boxes
    _add_bullets_panel(
        s6, 0.55, 4.70, 5.95, 2.15,
        "FY2027/28 Firmware & Field Rollout Actions",
        [
            ("Watchdog firmware", "Deploy uniform 10 W/m^2 threshold across all six stations ahead of FY2027/28 season opening (budgeting ~1,353 annual verification dispatches)."),
            ("Targeted station watch", "Pre-stage Huasco Bench dispatch capacity for the -0.70 V eco-float window and schedule thermal inspections on positive-pressure enclosures at Elqui Ridge and Atacama Crest."),
        ],
    )
    _add_bullets_panel(
        s6, 6.83, 4.70, 5.95, 2.15,
        "Estimation Robustness Across Specifications",
        [
            ("Alternative estimators", f"Log-OLS Duan, continuous dP*du and per-site GLMs, LOO-median/trimmed-IQR/Huber onset estimators, and smooth/octile/Gaussian-MLE/joint-mixture crossing curves all confirm 10 W/m^2 (clearance >= CLP {figs['min_variant_margin_t11_m']:.2f} M buffered/mixture; >= CLP 32.99 M incl. unbuffered empirical)."),
            ("Stress testing", "10 W/m^2 remains optimal under +/-20% perturbation of any single subsystem exposure (enclosure drift, spectral faults, or false-alarm dispatches)."),
        ],
    )

    prs.save(out_path)
    created, modified = WD.CONTAINER_STAMPS["golden_pptx"]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PERSONAS["lead_metrologist"],
        last_by=WD.PERSONAS["director"],
        created=created,
        modified=modified,
        title="AURC FY2027/28 Automated Watchdog Policy Brief",
        company=WD.ORG_NAME,
    )


def main():
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)
    figs = json.load(open(WD.FIGURES_JSON, encoding="utf-8"))
    P = reader.read_pack(WD.TARGET_DIR)

    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["workbook"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["briefing"])

    build_workbook(figs, P, xlsx_path)
    build_deck(figs, P, pptx_path)
    postprocess.own_mtimes(WD.GOLDEN_DIR, {})
    print("Built golden deliverables:", xlsx_path, pptx_path)


if __name__ == "__main__":
    main()
