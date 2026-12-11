#!/usr/bin/env python3
"""Build ag_task3 v2 golden deliverables: linked Excel workbook + executive PowerPoint deck + golden.zip."""
from __future__ import annotations

import json
import os
import shutil
import sys

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "irvep_2027_surveillance_triage_model.xlsx"
PPTX_NAME = "irvep_2027_outbreak_alert_deck.pptx"
ORG = "Instituto Regional de Vigilancia Epidemiologica de Portugal"

NAVY = "1B365D"
SLATE = "475569"
ICE = "EDF2F8"
ZEBRA = "F8FAFC"
RED_BG = "FEE2E2"
RED_FG = "991B1B"
GREEN_BG = "DCFCE7"
GREEN_FG = "166534"
BORDER_C = "CBD5E1"
THIN = Side(style="thin", color=BORDER_C)
MED = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(left=THIN, right=THIN, top=MED, bottom=MED)


def _font(sz=10.0, bold=False, italic=False, color="111827"):
    return Font(name="Calibri", size=sz, bold=bold, italic=italic, color=color)


def _setup_sheet(ws, title: str, subtitle: str):
    ws.views.sheetView[0].showGridLines = True
    ws.cell(row=1, column=1, value=ORG.upper()).font = _font(9.0, bold=True, color=SLATE)
    ws.cell(row=2, column=1, value=title).font = _font(14.0, bold=True, color=NAVY)
    ws.cell(row=3, column=1, value=subtitle).font = _font(9.5, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 16
    ws.row_dimensions[2].height = 24
    ws.row_dimensions[3].height = 18


def _write_header(ws, row: int, headers: list[str], start_col: int = 1):
    fill = PatternFill("solid", fgColor=NAVY)
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + i, value=h)
        c.fill = fill
        c.font = _font(9.5, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row].height = 28


def _set_widths(ws, widths: list[int]):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _write_xlsx(fig: dict) -> str:
    wb = openpyxl.Workbook()
    order = fig["ranked_districts"]
    ds = fig["districts"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    s2_list = fig["call_stage2"]
    s1_list = fig["call_stage1"]

    zebra_fill = PatternFill("solid", fgColor=ZEBRA)
    ice_fill = PatternFill("solid", fgColor=ICE)
    red_fill = PatternFill("solid", fgColor=RED_BG)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)

    # SHEET 1: 00_Triage_Decision
    ws1 = wb.active
    ws1.title = "00_Triage_Decision"
    _setup_sheet(
        ws1,
        f"2027 Winter-Spring Surveillance Triage: Activate Stage 2 Response in {', '.join(s2_list)}",
        f"Standard IRVEP-SURV-2027 (inclusive >= {fig['line_alert']} per 100k resident-months): "
        f"Stage 2 = {', '.join(s2_list)} | Stage 1 = {', '.join(s1_list)} | 0/{fig['cartesian']['n_combos']:,} Cartesian flips",
    )
    _write_header(ws1, 5, [
        "Rank", "District Code", "District Name", "Enrolled Pop (100k)",
        "A1 Local Transmission", "A2 36m Washout Incidence", "A3 Sentinel Excess",
        "Combined Anomaly Index", "Stage 2 Line", "Margin vs 90",
        "2027 Designation", "Key Triage Driver",
    ])
    drivers = {
        "BEIR-VIS": f"High 2027 sentinel load ({ds['BEIR-VIS']['outlook_2027']:.2f}) raises A3 to {ds['BEIR-VIS']['s3_sentinel_a3']:.2f} after split-replicate de-attenuation",
        "NORT-POR": f"Primary upstream syndromic transmission origin (A1 {ds['NORT-POR']['s1_local_a1']:.2f}) plus solid A2/A3",
        "CENT-COI": f"Elevated local transmission (A1 {ds['CENT-COI']['s1_local_a1']:.2f}) and 36m washout incidence (A2 {ds['CENT-COI']['s2_washout_a2']:.2f})",
        "ALEN-EVO": f"Moderate A1 ({ds['ALEN-EVO']['s1_local_a1']:.2f}) and A2 ({ds['ALEN-EVO']['s2_washout_a2']:.2f}) keep combined rate {abs(ds['ALEN-EVO']['margin_vs_90']):.2f} below Stage 2 line",
        "ALGA-FAR": f"July 2025 EHR cutover equalisation cuts apparent A2 from {ds['ALGA-FAR']['hist_rigorous_s2']:.2f} to {ds['ALGA-FAR']['s2_washout_a2']:.2f}",
        "LISB-TEJ": f"Stripping 1-2 wk directed wave imports cuts apparent A1 from {ds['LISB-TEJ']['hist_direct_s1']:.2f} to {ds['LISB-TEJ']['s1_local_a1']:.2f}",
    }
    for idx, d in enumerate(order):
        r = 6 + idx
        rec = ds[d]
        is_s2 = rec["designation"] == "STAGE_2_RESPONSE"
        vals = [
            idx + 1, d, rec["district_name"], rec["pop_100k"],
            f"='01_Step1_Spatial_Transmission'!G{r}",
            f"='02_Step2_EHR_Washout'!F{r}",
            f"='03_Step3_Sentinel_EIV'!F{r}",
            f"=E{r}+F{r}+G{r}",
            "='06_Data_Controls'!$C$4",
            f"=H{r}-I{r}",
            f'=IF(H{r}>=I{r},"STAGE_2_RESPONSE","STAGE_1_MONITORING")',
            drivers[d],
        ]
        fmts = ["0", None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", None, None]
        for ci, v in enumerate(vals, start=1):
            c = ws1.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8, 11)), color=(RED_FG if is_s2 else GREEN_FG) if ci == 11 else "111827")
            c.border = BOX
            if ci == 11:
                c.fill = red_fill if is_s2 else green_fill
            elif idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 11) else ("left" if ci in (3, 12) else "right")), vertical="center")
        ws1.row_dimensions[r].height = 21

    # Summary Row 12 (Network Mean & Stage 2 Count)
    r_tot = 12
    ws1.cell(row=r_tot, column=2, value="MEAN / SUM")
    ws1.cell(row=r_tot, column=3, value="Six-District Unweighted Mean / Total Pop")
    ws1.cell(row=r_tot, column=4, value="=SUM(D6:D11)")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (10, "J")]:
        ws1.cell(row=r_tot, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
    ws1.cell(row=r_tot, column=9, value="='06_Data_Controls'!$C$4")
    ws1.cell(row=r_tot, column=11, value='=COUNTIF(K6:K11,"STAGE_2_RESPONSE")&" STAGE_2"')
    ws1.cell(row=r_tot, column=12, value="Three districts activated (>= 90); three remain Stage 1 (< 90)")
    for ci in range(1, 13):
        c = ws1.cell(row=r_tot, column=ci)
        c.fill = ice_fill
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = TOT_BORDER
        if ci in (4, 5, 6, 7, 8, 9):
            c.number_format = "0.00"
        elif ci == 10:
            c.number_format = "+0.00;-0.00;0.00"
        c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 11) else ("left" if ci in (3, 12) else "right")), vertical="center")
    ws1.row_dimensions[r_tot].height = 22

    # Chart: Combined Anomaly Index vs Stage 2 Activation Line
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Winter-Spring 2027 Combined Surveillance Anomaly Index vs Stage 2 Line (90)"
    chart.y_axis.title = "Excess Episodes / 100k Resident-Months"
    chart.x_axis.title = "Regional Health District"
    chart.add_data(Reference(ws1, min_col=8, max_col=9, min_row=5, max_row=11), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=2, min_row=6, max_row=11))
    chart.width = 21
    chart.height = 11
    chart.legend.position = "b"
    ws1.add_chart(chart, "B14")
    _set_widths(ws1, [6, 13, 18, 16, 18, 19, 17, 19, 13, 14, 20, 56])
    ws1.freeze_panes = "D6"

    # SHEET 2: 01_Step1_Spatial_Transmission
    ws2 = wb.create_sheet("01_Step1_Spatial_Transmission")
    _setup_sheet(
        ws2,
        "Independent Step 1: Local-Origin Transmission Anomaly (A1)",
        "156-week directed 2-lag spatial-lag panel with week FE across 144 clinics stripping commuter/referral wave imports",
    )
    _write_header(ws2, 5, [
        "Rank", "District Code", "District Name", "Active Clinics",
        "Raw Weekly Mean (24-26)", "Imported Wave Component", "A1 Local Origin",
        "Band Low", "Band High", "AR(1) Rigorous Shortcut", "1-Lag Only Shortcut", "Symmetric Conn Penalty",
    ])
    for idx, d in enumerate(order):
        r = 6 + idx
        rec = ds[d]
        lo, hi = rec["s1_band"]
        raw_m = rec["hist_direct_s1"]
        imp_m = round(raw_m - rec["s1_local_a1"], 4)
        vals = [
            idx + 1, d, rec["district_name"], rec["clinics"],
            raw_m, imp_m, f"=E{r}-F{r}",
            lo, hi, rec["hist_rigorous_s1"], rec["hist_ofs_s1"], rec["hist_over_s1"],
        ]
        fmts = ["0", None, None, "#,##0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 7)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else ("left" if ci == 3 else "right")), vertical="center")
        ws2.row_dimensions[r].height = 20
    ws2.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws2.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws2.cell(row=12, column=4, value="=SUM(D6:D11)").number_format = "#,##0"
    ws2.cell(row=12, column=8, value=fig["step_bands"]["S1"]["MEAN_6_DISTRICTS"][0]).number_format = "0.00"
    ws2.cell(row=12, column=9, value=fig["step_bands"]["S1"]["MEAN_6_DISTRICTS"][1]).number_format = "0.00"
    for ci in range(1, 13):
        c = ws2.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws2, 15, ["Step 1 Parameter / Diagnostic", "Value", "Notes"], start_col=2)
    p1 = fp["s1"]
    for i, (k, v, n) in enumerate([
        ("Directed 1-Week Spatial-Lag Coefficient (phi_1)", p1["phi_1"], "2-lag spatial-lag panel with week FE across 156 weeks"),
        ("Directed 2-Week Spatial-Lag Coefficient (phi_2)", p1["phi_2"], "Captures secondary 2-week hospital-referral wave arrival"),
        ("1-Lag-Only Spatial Coefficient (ofs shortcut)", p1["phi_1_lag1_only"], "Misses ~40% of LISB-TEJ wave import -> LISB-TEJ stays above 90"),
        ("F1 Holdout 2026 LISB-TEJ Weekly RMSE (Golden)", fal["f1"]["golden"], f"AR(1)={fal['f1']['rigorous']:.2f}, Raw={fal['f1']['direct']:.2f}, 1-Lag={fal['f1']['ofs']:.2f}"),
    ]):
        rr = 16 + i
        ws2.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws2.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws2.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws2.cell(row=rr, column=ci).border = BOX
    _set_widths(ws2, [6, 36, 18, 14, 18, 18, 16, 12, 12, 18, 17, 19])

    # SHEET 3: 02_Step2_EHR_Washout
    ws3 = wb.create_sheet("02_Step2_EHR_Washout")
    _setup_sheet(
        ws3,
        "Independent Step 2: 36-Month Washout Incident Episode Excess (A2)",
        "Tier-stratified empirical survival look-back equalisation adjusting ALGA-FAR July 2025 EHR cutover to statutory 36-month washout",
    )
    _write_header(ws3, 5, [
        "Rank", "District Code", "Cutover Month Idx", "2026 Chronic Share (%)",
        "Enrolled Pop (100k)", "A2 36m Washout Rate", "Band Low", "Band High",
        "Common 6m Shortcut", "First-in-File Raw", "Pooled Ratio (No Tier)", "Uniform Chronic Penalty",
    ])
    for idx, d in enumerate(order):
        r = 6 + idx
        rec = ds[d]
        lo, hi = rec["s2_band"]
        vals = [
            idx + 1, d, rec["cutover_mo"], rec["chronic_share_2026_pct"] / 100.0,
            rec["pop_100k"], rec["s2_washout_a2"], lo, hi,
            rec["hist_rigorous_s2"], rec["hist_direct_s2"], rec["hist_ofs_s2"], rec["hist_over_s2"],
        ]
        fmts = ["0", None, "0", "0.0%", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws3.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 6)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws3.row_dimensions[r].height = 20
    ws3.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(6, "F"), (9, "I"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws3.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws3.cell(row=12, column=5, value="=SUM(E6:E11)").number_format = "0.00"
    ws3.cell(row=12, column=7, value=fig["step_bands"]["S2"]["MEAN_6_DISTRICTS"][0]).number_format = "0.00"
    ws3.cell(row=12, column=8, value=fig["step_bands"]["S2"]["MEAN_6_DISTRICTS"][1]).number_format = "0.00"
    for ci in range(1, 13):
        c = ws3.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws3, 15, ["Step 2 Washout Parameter / Diagnostic", "Value", "Notes"], start_col=2)
    p2 = fp["s2"]
    for i, (k, v, n) in enumerate([
        ("CHRONIC_HIGH 36m / 6m Washout Ratio", p2["s36_s6_chronic"], "Low survival ratio reflects high recurrence between months 7-36"),
        ("GENERAL 36m / 6m Washout Ratio", p2["s36_s6_general"], "High survival ratio among low-recurrence general patients"),
        ("CHRONIC_HIGH 36m / 12m Washout Ratio", p2["s36_s12_chronic"], "Estimated from 5 full-history districts (48-72m look-back)"),
        ("Pooled Unstratified 36m / 12m Ratio (ofs)", p2["s36_s12_pooled"], "Misprices chronic-heavy ALGA-FAR (78% CHRONIC_HIGH)"),
        ("F2 LOO Synthetic July-2025 Truncation RMSE", fal["f2"]["golden"], f"Common-6m={fal['f2']['rigorous']:.2f}, Raw={fal['f2']['direct']:.2f}, Pooled={fal['f2']['ofs']:.2f}"),
    ]):
        rr = 16 + i
        ws3.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws3.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws3.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws3.cell(row=rr, column=ci).border = BOX
    _set_widths(ws3, [6, 36, 17, 18, 16, 18, 12, 12, 18, 17, 18, 19])

    # SHEET 4: 03_Step3_Sentinel_EIV
    ws4 = wb.create_sheet("03_Step3_Sentinel_EIV")
    _setup_sheet(
        ws4,
        "Independent Step 3: Environmental-Sentinel Excess Incidence (A3)",
        "Tier-specific regression calibration de-attenuating portable/lab assay error via 2,400 blinded split-sample replicates",
    )
    _write_header(ws4, 5, [
        "Rank", "District Code", "District Name", "District Baseline (alpha_d)",
        "2027 Sentinel Load Outlook", "A3 Sentinel Excess", "Band Low", "Band High",
        "FE-OLS Shortcut", "Lab-Only OLS Shortcut", "Over-Corrected (Lab/Pool)",
    ])
    for idx, d in enumerate(order):
        r = 6 + idx
        rec = ds[d]
        lo, hi = rec["s3_band"]
        vals = [
            idx + 1, d, rec["district_name"], rec["s3_alpha_baseline"],
            rec["outlook_2027"], f"=D{r}+E{r}*$C$16", lo, hi,
            rec["hist_rigorous_s3"], rec["hist_ofs_s3"], rec["hist_over_s3"],
        ]
        fmts = ["0", None, None, "0.000", "0.000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 6)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else ("left" if ci == 3 else "right")), vertical="center")
        ws4.row_dimensions[r].height = 20
    ws4.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(4, "D"), (5, "E"), (6, "F"), (9, "I"), (10, "J"), (11, "K")]:
        c = ws4.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws4.cell(row=12, column=7, value=fig["step_bands"]["S3"]["MEAN_6_DISTRICTS"][0]).number_format = "0.00"
    ws4.cell(row=12, column=8, value=fig["step_bands"]["S3"]["MEAN_6_DISTRICTS"][1]).number_format = "0.00"
    for ci in range(1, 12):
        c = ws4.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws4, 15, ["Step 3 EIV Parameter / Diagnostic", "Value", "Notes"], start_col=2)
    p3 = fp["s3"]
    for i, (k, v, n) in enumerate([
        ("De-Attenuated Exposure Slope (beta_regcal)", p3["beta_regcal"], "Tier-specific regression calibration across 18,000 main + 2,400 replicate assays"),
        ("Symmetric Split-Sample IV Slope (beta_iv_sym)", p3["beta_iv_sym"], "Cross-aliquot IV (W2 on W1 / W1 on W2) independent validation"),
        ("FIELD_PORTABLE Reliability Ratio (lambda_port)", p3["lam_portable"], f"Replicate error variance = {p3['var_u_portable']:.3f}"),
        ("REGIONAL_LAB Reliability Ratio (lambda_lab)", p3["lam_lab"], f"Replicate error variance = {p3['var_u_lab']:.3f}; pooled = {p3['lam_pool']:.3f}"),
        ("Biased FE-OLS Slope (rigorous shortcut)", p3["beta_fe_ols"], f"Attenuated ~74%; Lab-only OLS = {p3['beta_lab_ols']:.2f}; Over = {p3['beta_over']:.2f}"),
        ("F3 Replicate Quartile Prediction RMSE (Golden)", fal["f3"]["golden"], f"FE-OLS={fal['f3']['rigorous']:.2f}, Lab-OLS={fal['f3']['ofs']:.2f}, Over={fal['f3']['over']:.2f}"),
    ]):
        rr = 16 + i
        ws4.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws4.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws4.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws4.cell(row=rr, column=ci).border = BOX
    _set_widths(ws4, [6, 38, 18, 18, 20, 17, 12, 12, 16, 17, 20])

    # SHEET 5: 04_Sensitivity_45_Variants
    ws5 = wb.create_sheet(f"04_Sensitivity_{fig['n_step_variants']}_Variants")
    _setup_sheet(
        ws5,
        f"Cross-Specification Sensitivity Battery ({fig['n_step_variants']} Blind Variants + Joint Robust)",
        f"Cartesian grid ({fig['cartesian']['n_combos']:,} combinations): {fig['cartesian']['n_flips']} flips | min Cartesian margin = {fig['cartesian']['min_margin']:.2f}",
    )
    _write_header(ws5, 5, ["Step", "Variant Name", "BEIR-VIS", "NORT-POR", "CENT-COI", "ALEN-EVO", "ALGA-FAR", "LISB-TEJ", "Min Margin", "Call Match"])
    v_order = ["BEIR-VIS", "NORT-POR", "CENT-COI", "ALEN-EVO", "ALGA-FAR", "LISB-TEJ"]
    for idx, (vn, vv) in enumerate(fig["variants"].items()):
        r = 6 + idx
        vals = [
            vv["step"], vn,
            vv["tot"]["BEIR-VIS"], vv["tot"]["NORT-POR"], vv["tot"]["CENT-COI"],
            vv["tot"]["ALEN-EVO"], vv["tot"]["ALGA-FAR"], vv["tot"]["LISB-TEJ"],
            vv["min_clearance"],
            f'=IF(AND(C{r}>=90,D{r}>=90,E{r}>=90,F{r}<90,G{r}<90,H{r}<90),"MATCH","FLIP")',
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws5.cell(row=r, column=ci, value=val)
            c.font = _font(9.0, bold=(ci in (2, 10)), color=(GREEN_FG if ci == 10 else "111827"))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if 3 <= ci <= 9: c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci <= 2 else ("center" if ci == 10 else "right")), vertical="center")
        ws5.row_dimensions[r].height = 18
    _set_widths(ws5, [10, 26, 12, 12, 12, 12, 12, 12, 13, 12])
    ws5.freeze_panes = "C6"

    # SHEET 6: 05_Falsification_F1_F3
    ws6 = wb.create_sheet("05_Falsification_F1_F3")
    _setup_sheet(
        ws6,
        "Native-Unit Historical Out-of-Sample Falsification (F1-F3)",
        "F1: 2026 weekly LISB-TEJ RMSE | F2: LOO July-2025 truncation RMSE | F3: Replicate-instrumented quartile RMSE",
    )
    _write_header(ws6, 5, ["Route", "F1 (Weekly LISB)", "F2 (EHR Trunc)", "F3 (Rep Quartile)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio"])
    for idx, (rk, lbl) in enumerate([
        ("golden", "Golden (Spatial 2-Lag + Tier 36m + RegCal EIV)"),
        ("rigorous", "Rigorous Standard (AR(1) + 6m Washout + FE-OLS)"),
        ("direct", "Direct Naive (Raw Mean + First-in-File + OLS)"),
        ("ofs", "One-Fact Shortcuts (1-Lag + Pooled + Lab OLS)"),
        ("over", "Over-Corrections (Sym Sub + Chronic Pen + Lab/Pool)"),
    ]):
        r = 6 + idx
        vals = [
            lbl, fal["f1"][rk], fal["f2"][rk], fal["f3"][rk],
            f"=B{r}/$B$6", f"=C{r}/$C$6", f"=D{r}/$D$6", f"=AVERAGE(E{r}:G{r})",
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws6.cell(row=r, column=ci, value=val)
            c.font = _font(9.5, bold=(idx == 0 or ci == 8), color=(GREEN_FG if idx == 0 else "111827"))
            c.border = BOX
            if idx == 0: c.fill = green_fill
            elif idx % 2 == 1: c.fill = zebra_fill
            if 2 <= ci <= 4: c.number_format = "0.000"
            elif 5 <= ci <= 8: c.number_format = '0.00"x"'
            c.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[r].height = 20
    _set_widths(ws6, [46, 16, 16, 16, 12, 12, 12, 15])

    # SHEET 7: 06_Data_Controls
    ws7 = wb.create_sheet("06_Data_Controls")
    _setup_sheet(
        ws7,
        "Statutory Thresholds, Archive Controls, and Data Hygiene Audit",
        "As-of 31 December 2026 | IRVEP-SURV-2027 & IRVEP-SYS-2026 reconciliation controls",
    )
    _write_header(ws7, 3, ["Control Parameter", "Code", "Value", "Source / Verification"])
    ctrl_rows = [
        ("Stage 2 Outbreak Response Line (inclusive, /100k res-mo)", "LINE_ALERT", fig["line_alert"], "IRVEP_Surveillance_Response_Standard_2027.pdf Sec 1.1"),
        ("Statutory EHR Washout Window (months)", "WASHOUT_M", fig["washout_months"], "IRVEP_Surveillance_Response_Standard_2027.pdf Sec 2.2"),
        ("Active Regional Health Districts (ACTIVE_2027)", "N_ACTIVE", ctrl["active_districts"], f"Dropped {ctrl['drafts_dropped_roster']} roster + {ctrl['drafts_dropped_outlook']} outlook DRAFT_2026 rows"),
        ("Clean Syndromic Clinic-Weeks (2024-2026)", "S1_CLEAN", ctrl["s1_clean_rows"], f"Dropped {ctrl['s1_dups_dropped']} dups; parsed {ctrl['s1_slash_dates']:,} slash dates; mapped {ctrl['s1_legacy_mapped']:,} ARS codes"),
        ("Clean Patient EHR Encounters (2020-2026)", "S2_CLEAN", ctrl["s2_clean_rows"], f"Dropped {ctrl['s2_dups_dropped']} dups; parsed {ctrl['s2_slash_dates']:,} slash dates; mapped {ctrl['s2_legacy_mapped']:,} ARS codes"),
        ("Clean Routine Sentinel Assays (2024-2026)", "S3_CLEAN", ctrl["s3_clean_rows"], f"Dropped {ctrl['s3_dups_dropped']} dups; parsed {ctrl['s3_slash_dates']:,} slash dates; mapped {ctrl['s3_legacy_mapped']:,} ARS codes"),
        ("Clean Blinded Split-Sample Replicates (2025-2026)", "REP_CLEAN", ctrl["rep_clean_rows"], f"Dropped {ctrl['rep_dups_dropped']} dups; parsed {ctrl['rep_slash_dates']:,} slash dates"),
    ]
    for idx, (k, sym, v, src) in enumerate(ctrl_rows):
        r = 4 + idx
        for ci, val in enumerate([k, sym, v, src], start=1):
            c = ws7.cell(row=r, column=ci, value=val)
            c.font = _font(9.5, bold=(ci == 3))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if ci == 3: c.number_format = "#,##0"
            c.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[r].height = 19
    _set_widths(ws7, [48, 14, 14, 62])

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Bernardo Faria",
        last_by="Luana Figueiredo",
        created="2026-12-31T10:15:00Z",
        modified="2026-12-31T13:40:00Z",
        title="IRVEP 2027 Winter-Spring Surveillance Triage Model",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def _write_pptx(fig: dict) -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    order = fig["ranked_districts"]
    ds = fig["districts"]
    s2_list = fig["call_stage2"]
    s1_list = fig["call_stage1"]
    fal = fig["falsification"]
    fp = fig["fitted_params"]
    rt = fig["routes"]
    cart = fig["cartesian"]

    c_navy = RGBColor(0x1B, 0x36, 0x5D)
    c_slate = RGBColor(0x47, 0x55, 0x69)
    c_dark = RGBColor(0x11, 0x18, 0x27)
    c_red = RGBColor(0x99, 0x1B, 0x1B)
    c_green = RGBColor(0x16, 0x65, 0x34)
    c_ice = RGBColor(0xED, 0xF2, 0xF8)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)
    c_red_bg = RGBColor(0xFE, 0xE2, 0xE2)
    c_green_bg = RGBColor(0xDC, 0xFC, 0xE7)

    def _add_slide(title_text: str, subtitle_text: str):
        sl = prs.slides.add_slide(prs.slide_layouts[5])
        t = sl.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.62)
        tf = t.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(20), True, c_navy

        sub = sl.shapes.add_textbox(Inches(0.55), Inches(0.88), Inches(12.2), Inches(0.38))
        sp = sub.text_frame.paragraphs[0]
        sp.text = subtitle_text
        sp.font.name, sp.font.size, sp.font.italic, sp.font.color.rgb = "Calibri", Pt(12), True, c_slate

        foot = sl.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.30))
        fp_p = foot.text_frame.paragraphs[0]
        fp_p.text = f"{ORG} | 2027 Winter-Spring Outbreak Triage Review (As of 31 December 2026)"
        fp_p.font.name, fp_p.font.size, fp_p.font.color.rgb = "Calibri", Pt(9), c_slate
        return sl

    def _add_bullets(sl, left, top, width, height, items, font_sz=13):
        box = sl.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = box.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name, p.font.size, p.font.color.rgb = "Calibri", Pt(font_sz), c_dark
            p.space_after = Pt(8)

    # SLIDE 1: Headline Activation Decision & 6-District Component Breakdown Table
    sl1 = _add_slide(
        f"Activate Stage 2 Outbreak Response in {', '.join(s2_list)}",
        f"Three districts clear the inclusive 90 excess episodes/100k line (mean {fig['stage2_mean_anomaly_index']:.2f}); "
        f"{', '.join(s1_list)} remain Stage 1 Monitoring",
    )
    tbl = sl1.shapes.add_table(7, 7, Inches(0.55), Inches(1.45), Inches(12.2), Inches(3.9)).table
    for ci, cw in enumerate([1.35, 1.85, 1.55, 1.65, 1.55, 1.75, 2.50]):
        tbl.columns[ci].width = Inches(cw)
    hdrs = ["District", "Region", "A1 Local", "A2 36m Washout", "A3 Sentinel", "Combined Index", "2027 Designation"]
    for ci, h in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.text = h; p.font.name = "Calibri"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = c_white
        p.alignment = PP_ALIGN.CENTER
    for idx, d in enumerate(order, start=1):
        rec = ds[d]
        is_s2 = rec["designation"] == "STAGE_2_RESPONSE"
        vals = [
            d, rec["district_name"], f"{rec['s1_local_a1']:.2f}", f"{rec['s2_washout_a2']:.2f}",
            f"{rec['s3_sentinel_a3']:.2f}", f"{rec['total_anomaly_index']:.2f}",
            f"STAGE 2 ({rec['margin_vs_90']:+.2f})" if is_s2 else f"STAGE 1 ({rec['margin_vs_90']:+.2f})",
        ]
        for ci, val in enumerate(vals):
            cell = tbl.cell(idx, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = (c_red_bg if is_s2 else c_green_bg) if ci == 6 else (c_ice if idx % 2 == 0 else c_white)
            p = cell.text_frame.paragraphs[0]
            p.text = val; p.font.name = "Calibri"; p.font.size = Pt(11)
            p.font.bold = (ci in (0, 5, 6))
            p.font.color.rgb = (c_red if is_s2 else c_green) if ci == 6 else c_dark
            p.alignment = PP_ALIGN.CENTER if ci in (0, 6) else (PP_ALIGN.LEFT if ci == 1 else PP_ALIGN.RIGHT)
    _add_bullets(sl1, 0.55, 5.55, 12.2, 1.35, [
        f"IRVEP-SURV-2027: inclusive 90 excess episodes per 100,000 resident-months across A1 + A2 + A3; minimum clearance is {fig['min_clearance']:.2f} ({s1_list[0]} {ds[s1_list[0]]['total_anomaly_index']:.2f}).",
        "Standard unadjusted triage wrongly activates LISB-TEJ (imported waves) and ALGA-FAR (July 2025 EHR cutover) while clearing BEIR-VIS (attenuated sentinel assays).",
    ], font_sz=12)

    # SLIDE 2: Visual Comparison Against Stage 2 Activation Line
    sl2 = _add_slide(
        "Combined Surveillance Anomaly Index vs Stage 2 Activation Line (90)",
        f"Wide threshold gap: lowest Stage 2 district clears by {ds[s2_list[-1]]['margin_vs_90']:+.2f}; highest Stage 1 district sits {ds[s1_list[0]]['margin_vs_90']:+.2f} below line",
    )
    cd = CategoryChartData()
    cd.categories = order
    cd.add_series("Combined Anomaly Index (/100k)", [round(ds[d]["total_anomaly_index"], 2) for d in order])
    cd.add_series("Stage 2 Activation Line (90)", [90.0] * len(order))
    ch = sl2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.45), Inches(8.1), Inches(5.3), cd).chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.font.name, ch.legend.font.size = "Calibri", Pt(10)
    _add_bullets(sl2, 8.90, 1.60, 3.85, 5.1, [
        f"BEIR-VIS ({ds['BEIR-VIS']['total_anomaly_index']:.2f}): Stage 2 driven by A3 sentinel surge ({ds['BEIR-VIS']['s3_sentinel_a3']:.2f}) after replicate de-attenuation.",
        f"CENT-COI ({ds['CENT-COI']['total_anomaly_index']:.2f}): Stage 2 balanced across local A1 ({ds['CENT-COI']['s1_local_a1']:.2f}), A2 ({ds['CENT-COI']['s2_washout_a2']:.2f}), and A3 ({ds['CENT-COI']['s3_sentinel_a3']:.2f}).",
        f"NORT-POR ({ds['NORT-POR']['total_anomaly_index']:.2f}): Stage 2 anchored by top local-origin transmission A1 ({ds['NORT-POR']['s1_local_a1']:.2f}).",
        f"Stage 1 (< 90): ALEN-EVO ({ds['ALEN-EVO']['total_anomaly_index']:.2f}), ALGA-FAR ({ds['ALGA-FAR']['total_anomaly_index']:.2f}), LISB-TEJ ({ds['LISB-TEJ']['total_anomaly_index']:.2f}).",
    ], font_sz=12)

    # SLIDE 3: Step 1 Directed Inter-District Wave Separation
    sl3 = _add_slide(
        "Step 1 (A1): Directed Outbreak Wave Propagation vs Local Origin",
        f"22,464 clean clinic-weeks (144 clinics x 156 weeks): 1-2 week directed referral lags explain LISB-TEJ spikes",
    )
    _add_bullets(sl3, 0.60, 1.50, 12.0, 5.2, [
        f"Directed Spatial-Lag Structure: Fitting 2-lag directed propagation with week FE yields phi_1 = {fp['s1']['phi_1']:.3f} and phi_2 = {fp['s1']['phi_2']:.3f} over the inter-district commuter/referral matrix W.",
        f"Downstream Victim Reversal (LISB-TEJ): Raw weekly mean reads {ds['LISB-TEJ']['hist_direct_s1']:.2f} (and univariate AR(1) reads {rt['rigorous']['s1']['LISB-TEJ']:.2f}), yet stripping 1-2 week wave imports from NORT-POR and CENT-COI reveals local-origin A1 = {ds['LISB-TEJ']['s1_local_a1']:.2f} (1-lag-only leaves {rt['ofs_S1']['s1']['LISB-TEJ']:.2f}).",
        f"Upstream Sources Preserved: True origin hubs NORT-POR ({ds['NORT-POR']['s1_local_a1']:.2f}) and CENT-COI ({ds['CENT-COI']['s1_local_a1']:.2f}) remain elevated (unlike symmetric undirected subtraction that crushes NORT-POR to {rt['over_S1']['s1']['NORT-POR']:.2f}).",
        f"Out-of-Time Falsification F1 (2026 weekly LISB-TEJ holdout): 2-lag spatial model RMSE {fal['f1']['golden']:.2f} vs {fal['f1']['rigorous']:.2f} AR(1), {fal['f1']['direct']:.2f} raw mean, and {fal['f1']['ofs']:.2f} 1-lag only.",
    ], font_sz=13)

    # SLIDE 4: Step 2 Asynchronous EHR Look-Back Equalisation
    sl4 = _add_slide(
        "Step 2 (A2): Asynchronous EHR Cutover & 36-Month Washout Equalisation",
        "ALGA-FAR migrated in July 2025 (6-18m visible history) vs 48-72m across the five reference districts",
    )
    _add_bullets(sl4, 0.60, 1.50, 12.0, 5.2, [
        f"Tier-Stratified Washout Survival: Across the five full-history districts, 36m/6m washout survival is {fp['s2']['s36_s6_chronic']:.3f} for CHRONIC_HIGH patients versus {fp['s2']['s36_s6_general']:.3f} for GENERAL patients.",
        f"ALGA-FAR Correction: With {ds['ALGA-FAR']['chronic_share_2026_pct']:.1f}% CHRONIC_HIGH patient mix and a July 2025 cutover, common 6-month washout reads {rt['rigorous']['s2']['ALGA-FAR']:.2f} and unstratified pooled equalisation reads {rt['ofs_S2']['s2']['ALGA-FAR']:.2f}; tier-stratified equalisation restores true 36m washout incidence A2 = {ds['ALGA-FAR']['s2_washout_a2']:.2f}.",
        f"Reference Districts Verified: Full-history districts report exact observed 36m washout rates (CENT-COI {ds['CENT-COI']['s2_washout_a2']:.2f}, NORT-POR {ds['NORT-POR']['s2_washout_a2']:.2f}, LISB-TEJ {ds['LISB-TEJ']['s2_washout_a2']:.2f}, BEIR-VIS {ds['BEIR-VIS']['s2_washout_a2']:.2f}, ALEN-EVO {ds['ALEN-EVO']['s2_washout_a2']:.2f}).",
        f"Out-of-Sample Falsification F2 (LOO synthetic July-2025 truncation): Tier-stratified RMSE {fal['f2']['golden']:.2f} vs {fal['f2']['rigorous']:.2f} common 6m, {fal['f2']['direct']:.2f} raw first-in-file, and {fal['f2']['ofs']:.2f} pooled ratio.",
    ], font_sz=13)

    # SLIDE 5: Step 3 Split-Sample Replicate Sentinel De-Attenuation
    sl5 = _add_slide(
        "Step 3 (A3): Sentinel Assay Noise & Split-Sample Replicate De-Attenuation",
        "18,000 routine sentinel assays paired with 2,400 blinded split-sample quality assurance replicates",
    )
    _add_bullets(sl5, 0.60, 1.50, 12.0, 5.2, [
        f"Severe Classical Attenuation: Blinded split-sample replicates measure reliability {fp['s3']['lam_portable']:.3f} on FIELD_PORTABLE units and {fp['s3']['lam_lab']:.3f} on REGIONAL_LAB units (pooled {fp['s3']['lam_pool']:.3f}), attenuating FE-OLS slope to {fp['s3']['beta_fe_ols']:.2f} and lab-only OLS to {fp['s3']['beta_lab_ols']:.2f}.",
        f"Consistent De-Attenuation Across Estimators: Tier regression calibration yields slope {fp['s3']['beta_regcal']:.2f} (matching symmetric IV {fp['s3']['beta_iv_sym']:.2f}, tier MoM {fp['s3']['beta_mom_tier']:.2f}, SIMEX, Deming, and structural EIV MLE).",
        f"BEIR-VIS Activation Recovery: At 2027 outlook load {ds['BEIR-VIS']['outlook_2027']:.2f}, BEIR-VIS A3 reaches {ds['BEIR-VIS']['s3_sentinel_a3']:.2f} (Total {ds['BEIR-VIS']['total_anomaly_index']:.2f}, STAGE_2_RESPONSE) versus {rt['rigorous']['s3']['BEIR-VIS']:.2f} under FE-OLS and {rt['ofs_S3']['s3']['BEIR-VIS']:.2f} under lab-only OLS.",
        f"Out-of-Sample Falsification F3 (replicate-instrumented quartiles): RegCal RMSE {fal['f3']['golden']:.2f} vs {fal['f3']['rigorous']:.2f} FE-OLS, {fal['f3']['ofs']:.2f} lab-only OLS, and {fal['f3']['over']:.2f} mixed-tier over-correction.",
    ], font_sz=13)

    # SLIDE 6: Robustness, Cartesian Stability & Governance Controls
    sl6 = _add_slide(
        "Cross-Specification Robustness & Warehouse Audit Controls",
        f"Zero classification flips across all {cart['n_combos']:,} blind estimator combinations and all +/-5% stress tests",
    )
    _add_bullets(sl6, 0.60, 1.50, 12.0, 5.2, [
        f"{fig['n_step_variants']}-Variant Blind Battery ({fig['n_per_step_variants']} S1 x {fig['n_per_step_variants']} S2 x {fig['n_per_step_variants']} S3): Every single combination of spatial-lag/VARX/Huber, empirical/Weibull/lognormal/common-6m washout, and RegCal/MoM/IV/SIMEX/Deming/MLE EIV files identical Stage 2 calls ({cart['n_flips']}/{cart['n_combos']:,} flips; worst-case Cartesian margin {cart['min_margin']:.2f}).",
        f"Stress Testing: Shifting the Stage 2 threshold between 86 and 94 or scaling any component +/-5% yields {fig['n_flips_perturbations']}/{len(fig['perturbations'])} designation flips.",
        f"Composite Falsification Ratio (F1-F3): Golden 1.00x versus {fal['composite']['rigorous']:.2f}x rigorous standard workflow, {fal['composite']['direct']:.2f}x direct naive, {fal['composite']['ofs']:.2f}x one-fact shortcuts, and {fal['composite']['over']:.2f}x over-corrections.",
        f"Archive Hygiene: Deduplicated {fig['controls']['s1_dups_dropped'] + fig['controls']['s2_dups_dropped'] + fig['controls']['s3_dups_dropped'] + fig['controls']['rep_dups_dropped']} exact warehouse replays, standardized ISO and DD/MM/YYYY dates, mapped pre-2025 ARS-01..06 codes, dropped 4 DRAFT_2026 rows, and excluded 3 non-clinical support files.",
    ], font_sz=13)

    pptx_path = os.path.join(GOLDEN_DIR, PPTX_NAME)
    prs.save(pptx_path)
    postprocess.normalize_pptx(
        pptx_path,
        creator="Bernardo Faria",
        last_by="Luana Figueiredo",
        created="2026-12-31T11:05:00Z",
        modified="2026-12-31T14:12:00Z",
        title="IRVEP 2027 Winter-Spring Outbreak Response Triage Deck",
        company=ORG,
        revision=4,
        total_time=68,
    )
    return pptx_path


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    _write_xlsx(fig)
    _write_pptx(fig)
    postprocess.own_mtimes(GOLDEN_DIR, {})
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Lisbon")
    print(f"Built golden deliverables in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
