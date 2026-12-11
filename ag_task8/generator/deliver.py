#!/usr/bin/env python3
"""Build ag_task8 v2 golden deliverables: linked Excel workbook + CSV register + 6-slide PPTX deck + golden.zip."""
from __future__ import annotations

import csv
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
XLSX_NAME = "drpdn_2027_nonpersistence_model.xlsx"
CSV_NAME = "drpdn_2027_regional_interventions.csv"
PPTX_NAME = "drpdn_2027_safety_board_deck.pptx"
ORG = "Danish Regional Pharmacovigilance and Dispensing Network"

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


def _write_csv_reg(fig: dict) -> str:
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    csv_path = os.path.join(GOLDEN_DIR, CSV_NAME)
    order = fig["ranked_regions"]
    rg = fig["regions"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "rank", "region_code", "region_name", "f1_multi_cycle_adverse_rate",
            "f2_outreach_routine_lapsing_rate", "f3_formulary_conversion_rate",
            "combined_nonpersistence_rate_2027", "intervention_threshold_rate",
            "margin_vs_threshold", "classification_2027",
        ])
        for r in order:
            rec = rg[r]
            w.writerow([
                rec["rank"], r, rec["region_name"],
                f"{rec['s1_adverse_f1']:.2f}", f"{rec['s2_lapsing_f2']:.2f}", f"{rec['s3_formulary_f3']:.2f}",
                f"{rec['total_nonpersistence_rate']:.2f}", f"{fig['line_rate']:.1f}",
                f"{rec['margin_vs_160']:+.2f}", rec["classification"],
            ])
    return csv_path


def _write_xlsx(fig: dict) -> str:
    wb = openpyxl.Workbook()
    order = fig["ranked_regions"]
    rg = fig["regions"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    int_list = fig["call_intervention"]
    std_list = fig["call_standard"]
    th_k = fig["step1_theta_k"]

    zebra_fill = PatternFill("solid", fgColor=ZEBRA)
    ice_fill = PatternFill("solid", fgColor=ICE)
    red_fill = PatternFill("solid", fgColor=RED_BG)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)

    # SHEET 1: 00_Intervention_Summary
    ws1 = wb.active
    ws1.title = "00_Intervention_Summary"
    _setup_sheet(
        ws1,
        f"2027 Adherence Intervention Review: Mandate Intervention in {', '.join(int_list)}",
        f"Standard DRPDN-ADH-2027 (inclusive >= {fig['line_rate']} per 1,000 py): "
        f"Intervention = {', '.join(int_list)} | Standard = {', '.join(std_list)} | 0/{fig['cartesian']['n_combos']:,} Cartesian flips",
    )
    _write_header(ws1, 5, [
        "Rank", "Region Code", "Regional Pharmacy Network", "2027 Enrolled (k)",
        "F1 Multi-Cycle Adverse", "F2 Routine Lapsing", "F3 Formulary Conversion",
        "Combined 2027 Rate", "Intervention Line", "Margin vs 160",
        "2027 Classification", "Primary Channel Driver",
    ])
    drivers = {
        "AARH-MID": f"Elevated across all three channels (F1 {rg['AARH-MID']['s1_adverse_f1']:.2f}, F2 {rg['AARH-MID']['s2_lapsing_f2']:.2f}, full biosimilar F3 {rg['AARH-MID']['s3_formulary_f3']:.2f})",
        "KOBE-HOV": f"Cohort aging into cycles 5-6 ({rg['KOBE-HOV']['mix_2027_c56_pct']:.1f}%) lifts F1 to {rg['KOBE-HOV']['s1_adverse_f1']:.2f}",
        "ESBJ-VES": f"Renewal-anniversary ramp ({rg['ESBJ-VES']['share_2027_pct']:.1f}% in 2027 vs {fp['s3']['esbj_h2_2026_share_pct']:.1f}% H2-26) lifts F3 to {rg['ESBJ-VES']['s3_formulary_f3']:.2f}",
        "ODEN-SYD": f"Panel expansion to {rg['ODEN-SYD']['plan_enr_k']:.1f}k on 1 team dilutes outreach protection (F2 {rg['ODEN-SYD']['s2_lapsing_f2']:.2f})",
        "ROSK-SJA": f"Flat tolerance across cycles 3-4 keeps F1 at {rg['ROSK-SJA']['s1_adverse_f1']:.2f} vs linear {rg['ROSK-SJA']['hist_rigorous_s1']:.2f}",
        "AALB-NOR": f"Two outreach teams on {rg['AALB-NOR']['plan_enr_k']:.1f}k panel (F2 {rg['AALB-NOR']['s2_lapsing_f2']:.2f}) plus partial Apr-27 biosimilar ramp ({rg['AALB-NOR']['share_2027_pct']:.1f}%)",
    }
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        is_int = rec["classification"] == "INTERVENTION_REQUIRED"
        vals = [
            idx + 1, r, rec["region_name"], rec["plan_enr_k"],
            f"='01_Step1_Cycle_Adverse'!K{row_i}",
            f"='02_Step2_Outreach_Lapsing'!G{row_i}",
            f"='03_Step3_Formulary_Renewal'!F{row_i}",
            f"=E{row_i}+F{row_i}+G{row_i}",
            "='06_Data_Controls'!$C$4",
            f"=H{row_i}-I{row_i}",
            f'=IF(H{row_i}>=I{row_i},"INTERVENTION_REQUIRED","STANDARD_MONITORING")',
            drivers[r],
        ]
        fmts = ["0", None, None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.0", "+0.00;-0.00;0.00", None, None]
        for ci, v in enumerate(vals, start=1):
            c = ws1.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8, 11)), color=(RED_FG if is_int else GREEN_FG) if ci == 11 else "111827")
            c.border = BOX
            if ci == 11:
                c.fill = red_fill if is_int else green_fill
            elif idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 11) else ("left" if ci in (3, 12) else "right")), vertical="center")
        ws1.row_dimensions[row_i].height = 21

    r_tot = 12
    ws1.cell(row=r_tot, column=2, value="MEAN / SUM")
    ws1.cell(row=r_tot, column=3, value="Six-Region Unweighted Mean / Total Panel")
    ws1.cell(row=r_tot, column=4, value="=SUM(D6:D11)")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (8, "H"), (10, "J")]:
        ws1.cell(row=r_tot, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
    ws1.cell(row=r_tot, column=9, value="='06_Data_Controls'!$C$4")
    ws1.cell(row=r_tot, column=11, value='=COUNTIF(K6:K11,"INTERVENTION_REQUIRED")&" FLAGGED"')
    ws1.cell(row=r_tot, column=12, value="Four regions flagged (>= 160); two remain Standard Monitoring (< 160)")
    for ci in range(1, 13):
        c = ws1.cell(row=r_tot, column=ci)
        c.fill = ice_fill
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = TOT_BORDER
        if ci in (4, 5, 6, 7, 8):
            c.number_format = "0.00"
        elif ci == 9:
            c.number_format = "0.0"
        elif ci == 10:
            c.number_format = "+0.00;-0.00;0.00"
        c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 11) else ("left" if ci in (3, 12) else "right")), vertical="center")
    ws1.row_dimensions[r_tot].height = 22

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "2027 Combined Chronic Non-Persistence Rate vs Mandatory Intervention Line (160)"
    chart.y_axis.title = "Expected Discontinuations / 1,000 Patient-Years"
    chart.x_axis.title = "Danish Regional Pharmacy Network"
    chart.add_data(Reference(ws1, min_col=8, max_col=9, min_row=5, max_row=11), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=2, min_row=6, max_row=11))
    chart.width = 21
    chart.height = 11
    chart.legend.position = "b"
    ws1.add_chart(chart, "B14")
    _set_widths(ws1, [6, 13, 28, 16, 19, 18, 20, 18, 15, 14, 23, 56])
    ws1.freeze_panes = "D6"

    # SHEET 2: 01_Step1_Cycle_Adverse
    ws2 = wb.create_sheet("01_Step1_Cycle_Adverse")
    _setup_sheet(
        ws2,
        "Independent Step 1: Multi-Cycle Adverse Discontinuation Rate (F1)",
        "Additive Poisson cycle-indicator model (cycles 1-6) weighted by approved 2027 regional cohort mixes",
    )
    _write_header(ws2, 5, [
        "Rank", "Region Code", "Region Offset", "Share C1", "Share C2", "Share C3",
        "Share C4", "Share C5", "Share C6", "Mix Check", "F1 Adverse Rate",
        "Band Low", "Band High", "Linear Shortcut", "Raw Historical",
    ])
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        mp = rec["mix_2027"]
        lo, hi = rec["s1_band"]
        vals = [
            idx + 1, r, rec["s1_alpha_offset"],
            mp[0], mp[1], mp[2], mp[3], mp[4], mp[5],
            f"=SUM(D{row_i}:I{row_i})",
            f"=SUMPRODUCT(D{row_i}:I{row_i},$D$16:$I$16)+C{row_i}",
            lo, hi, rec["hist_rigorous_s1"], rec["hist_direct_s1"],
        ]
        fmts = ["0", None, "+0.00;-0.00;0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 11)))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws2.row_dimensions[row_i].height = 20
    ws2.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(11, "K"), (14, "N"), (15, "O")]:
        c = ws2.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws2.cell(row=12, column=12, value=fig["step_bands"]["S1"]["MEAN_6_REGIONS"][0]).number_format = "0.00"
    ws2.cell(row=12, column=13, value=fig["step_bands"]["S1"]["MEAN_6_REGIONS"][1]).number_format = "0.00"
    for ci in range(1, 16):
        c = ws2.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws2, 15, ["Fitted Reference Cycle Rate (per 1,000 py)", "Cycle 1", "Cycle 2", "Cycle 3", "Cycle 4", "Cycle 5", "Cycle 6"], start_col=3)
    ws2.cell(row=16, column=3, value="KOBE-HOV Reference Basis (theta_k)").font = _font(9.5, bold=True)
    ws2.cell(row=16, column=3).border = BOX
    for ki, tv in enumerate(th_k):
        c = ws2.cell(row=16, column=4 + ki, value=tv)
        c.number_format = "0.0000"
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = BOX
        c.alignment = Alignment(horizontal="right", vertical="center")
    _set_widths(ws2, [6, 13, 30, 10, 10, 10, 10, 10, 10, 11, 15, 11, 11, 15, 15])

    # SHEET 3: 02_Step2_Outreach_Lapsing
    ws3 = wb.create_sheet("02_Step2_Outreach_Lapsing")
    _setup_sheet(
        ws3,
        "Independent Step 2: Outreach-Adjusted Routine Lapsing Rate (F2)",
        "Seasonal Poisson MLE separating regional gross lapsing from fixed per-team outreach resolution (theta / enrolled_k)",
    )
    _write_header(ws3, 5, [
        "Rank", "Region Code", "Gross Baseline (alpha_r)", "2027 Enrolled (k)",
        "2027 Teams", "Outreach Offset (/1k)", "F2 Routine Lapsing",
        "Band Low", "Band High", "Prop Team Shortcut", "2026 Raw Rate",
    ])
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        lo, hi = rec["s2_band"]
        vals = [
            idx + 1, r, rec["s2_alpha_base"], rec["plan_enr_k"], rec["plan_teams"],
            f"=$C$16*(E{row_i}/D{row_i})", f"=C{row_i}-F{row_i}",
            lo, hi, rec["hist_rigorous_s2"], rec["hist_direct_s2"],
        ]
        fmts = ["0", None, "0.00", "0.00", "0", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws3.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 7)))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws3.row_dimensions[row_i].height = 20
    ws3.cell(row=12, column=2, value="MEAN")
    ws3.cell(row=12, column=4, value="=SUM(D6:D11)").number_format = "0.00"
    ws3.cell(row=12, column=5, value="=SUM(E6:E11)").number_format = "0"
    for ci, col_l in [(3, "C"), (6, "F"), (7, "G"), (10, "J"), (11, "K")]:
        c = ws3.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.00"
    ws3.cell(row=12, column=8, value=fig["step_bands"]["S2"]["MEAN_6_REGIONS"][0]).number_format = "0.00"
    ws3.cell(row=12, column=9, value=fig["step_bands"]["S2"]["MEAN_6_REGIONS"][1]).number_format = "0.00"
    for ci in range(1, 12):
        c = ws3.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws3, 15, ["Step 2 Fixed-Capacity Parameter", "Value", "Notes"], start_col=2)
    p2 = fp["s2"]
    for i, (k, v, n) in enumerate([
        ("Fixed Outreach Resolution Capacity (theta, Poisson MLE)", p2["theta_pois_mle"], "Averted lapses per clinical outreach team-year"),
        ("Exposure-Weighted WLS Capacity Estimate (theta_wls)", p2["theta_wls"], "Confirms fixed-count mechanism across 216 region-months"),
        ("Direct Monthly Count OLS Capacity Estimate", p2["theta_count_ols"], "Matches 2026 weekly outreach desk closures (~140/team-yr)"),
        ("F2 2026 Out-of-Time RMSE (Golden vs Prop Team)", fal["f2"]["golden"], f"Proportional team={fal['f2']['rigorous']:.2f}, 2025 raw={fal['f2']['direct']:.2f}"),
    ]):
        rr = 16 + i
        ws3.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws3.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws3.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4):
            ws3.cell(row=rr, column=ci).border = BOX
    _set_widths(ws3, [6, 40, 20, 16, 13, 18, 17, 11, 11, 18, 15])

    # SHEET 4: 03_Step3_Formulary_Renewal
    ws4 = wb.create_sheet("03_Step3_Formulary_Renewal")
    _setup_sheet(
        ws4,
        "Independent Step 3: Formulary Conversion Discontinuation Rate (F3)",
        "Additive Poisson rate model integrated over exact 2027 monthly renewal-anniversary biosimilar exposure shares",
    )
    _write_header(ws4, 5, [
        "Rank", "Region Code", "Policy Effective Date", "Legacy Rate (alpha_r)",
        "2027 Biosimilar Share", "F3 Formulary Rate", "Band Low", "Band High",
        "H2-2026 Shortcut", "2026 Raw Rate", "Instant 100% Over-Corr",
    ])
    for idx, r in enumerate(order):
        row_i = 6 + idx
        rec = rg[r]
        lo, hi = rec["s3_band"]
        vals = [
            idx + 1, r, rec["policy_date"], rec["s3_alpha_leg"],
            rec["share_2027"], f"=D{row_i}+E{row_i}*$C$16",
            lo, hi, rec["hist_rigorous_s3"], rec["hist_direct_s3"], rec["hist_over_s3"],
        ]
        fmts = ["0", None, None, "0.00", "0.0%", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws4.cell(row=row_i, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 6)))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 3 else "right"), vertical="center")
        ws4.row_dimensions[row_i].height = 20
    ws4.cell(row=12, column=2, value="MEAN")
    for ci, col_l in [(4, "D"), (5, "E"), (6, "F"), (9, "I"), (10, "J"), (11, "K")]:
        c = ws4.cell(row=12, column=ci, value=f"=AVERAGE({col_l}6:{col_l}11)")
        c.number_format = "0.0%" if ci == 5 else "0.00"
    ws4.cell(row=12, column=7, value=fig["step_bands"]["S3"]["MEAN_6_REGIONS"][0]).number_format = "0.00"
    ws4.cell(row=12, column=8, value=fig["step_bands"]["S3"]["MEAN_6_REGIONS"][1]).number_format = "0.00"
    for ci in range(1, 12):
        c = ws4.cell(row=12, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws4, 15, ["Step 3 Formulary Parameter", "Value", "Notes"], start_col=2)
    p3 = fp["s3"]
    for i, (k, v, n) in enumerate([
        ("Steady-State Biosimilar Conversion Excess (delta_bio)", p3["delta_pois_add"], "Additional discontinuations per 1,000 py once converted"),
        ("Cell WLS Conversion Excess (delta_wls_cell)", p3["delta_wls_cell"], "Independent cell-rate check across 36,000 clean rows"),
        ("Within-Region DiD Conversion Excess (delta_did)", p3["delta_did_2way"], "Confirms conversion jump across ROSK-SJA, AARH-MID, ESBJ-VES"),
        ("F3 2026 Half-Year Holdout RMSE (Golden)", fal["f3"]["golden"], f"H2-25={fal['f3']['rigorous']:.2f}, Raw={fal['f3']['direct']:.2f}, Instant={fal['f3']['over']:.2f}"),
    ]):
        rr = 16 + i
        ws4.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws4.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws4.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4):
            ws4.cell(row=rr, column=ci).border = BOX
    _set_widths(ws4, [6, 38, 20, 18, 20, 17, 11, 11, 16, 15, 19])

    # SHEET 5: 04_Sensitivity_42_Variants
    ws5 = wb.create_sheet(f"04_Sensitivity_{fig['n_step_variants']}_Variants")
    _setup_sheet(
        ws5,
        f"Cross-Specification Sensitivity Battery ({fig['n_step_variants']} Blind Variants + Joint Robust)",
        f"Cartesian grid ({fig['cartesian']['n_combos']:,} combinations): {fig['cartesian']['n_flips']} flips | min Cartesian margin = {fig['cartesian']['min_margin']:.2f}",
    )
    _write_header(ws5, 5, ["Step", "Variant Name", "AARH-MID", "KOBE-HOV", "ESBJ-VES", "ODEN-SYD", "ROSK-SJA", "AALB-NOR", "Min Margin", "Call Match"])
    for idx, (vn, vv) in enumerate(fig["variants"].items()):
        row_i = 6 + idx
        vals = [
            vv["step"], vn,
            vv["tot"]["AARH-MID"], vv["tot"]["KOBE-HOV"], vv["tot"]["ESBJ-VES"],
            vv["tot"]["ODEN-SYD"], vv["tot"]["ROSK-SJA"], vv["tot"]["AALB-NOR"],
            vv["min_clearance"],
            f'=IF(AND(C{row_i}>=160,D{row_i}>=160,E{row_i}>=160,F{row_i}>=160,G{row_i}<160,H{row_i}<160),"MATCH","FLIP")',
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws5.cell(row=row_i, column=ci, value=val)
            c.font = _font(9.0, bold=(ci in (2, 10)), color=(GREEN_FG if ci == 10 else "111827"))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if 3 <= ci <= 9:
                c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci <= 2 else ("center" if ci == 10 else "right")), vertical="center")
        ws5.row_dimensions[row_i].height = 18
    _set_widths(ws5, [10, 26, 12, 12, 12, 12, 12, 12, 13, 12])
    ws5.freeze_panes = "C6"

    # SHEET 6: 05_Falsification_F1_F3
    ws6 = wb.create_sheet("05_Falsification_F1_F3")
    _setup_sheet(
        ws6,
        "Native-Unit Historical Out-of-Time Falsification (F1-F3)",
        "F1: 2026 cycle-level RMSE | F2: 2026 enrollment-shift regional RMSE | F3: 2026 H1/H2 converting-region RMSE",
    )
    _write_header(ws6, 5, ["Route", "F1 (2026 Cycles)", "F2 (2026 Panel)", "F3 (2026 H1/H2)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio"])
    for idx, (rk, lbl) in enumerate([
        ("golden", "Golden (Discrete Cycles + Fixed Team + Renewal Share)"),
        ("rigorous", "Rigorous Standard (Linear Cycle + Prop Team + H2 Run-Rate)"),
        ("direct", "Direct Naive (Raw Means Carried Forward)"),
        ("ofs", "Single-Fact Shortcuts (Binary Cycle + Log Team + Naive Step)"),
        ("over", "Over-Corrections (Peak C3+ + No Outreach + Instant 100%)"),
    ]):
        row_i = 6 + idx
        vals = [
            lbl, fal["f1"][rk], fal["f2"][rk], fal["f3"][rk],
            f"=B{row_i}/$B$6", f"=C{row_i}/$C$6", f"=D{row_i}/$D$6", f"=AVERAGE(E{row_i}:G{row_i})",
        ]
        for ci, val in enumerate(vals, start=1):
            c = ws6.cell(row=row_i, column=ci, value=val)
            c.font = _font(9.5, bold=(idx == 0 or ci == 8), color=(GREEN_FG if idx == 0 else "111827"))
            c.border = BOX
            if idx == 0:
                c.fill = green_fill
            elif idx % 2 == 1:
                c.fill = zebra_fill
            if 2 <= ci <= 4:
                c.number_format = "0.000"
            elif 5 <= ci <= 8:
                c.number_format = '0.00"x"'
            c.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[row_i].height = 20
    _set_widths(ws6, [48, 16, 16, 16, 12, 12, 12, 15])

    # SHEET 7: 06_Data_Controls
    ws7 = wb.create_sheet("06_Data_Controls")
    _setup_sheet(
        ws7,
        "Statutory Thresholds, Archive Controls, and Data Hygiene Audit",
        "As-of 31 December 2026 | DRPDN-ADH-2027 & DRPDN-REG-2026 reconciliation controls",
    )
    _write_header(ws7, 3, ["Control Parameter", "Code", "Value", "Source / Verification"])
    ctrl_rows = [
        ("Mandatory Adherence Intervention Line (inclusive, /1k py)", "LINE_RATE", fig["line_rate"], "DRPDN_Adherence_Intervention_Standard_2027.pdf Sec 1.1"),
        ("Active Danish Regional Networks (ACTIVE_2027)", "N_ACTIVE", ctrl["active_regions"], f"Dropped {ctrl['drafts_dropped_total']} DRAFT_2026 rows across 4 planning workbooks"),
        ("Clean Titration Cycle Adverse Records (2024-2026)", "S1_CLEAN", ctrl["s1_clean_rows"], f"Dropped {ctrl['s1_dups_dropped']} dups; parsed {ctrl['s1_slash_dates']:,} slash dates; mapped {ctrl['s1_legacy_mapped']:,} DK codes"),
        ("Clean Monthly Outreach Lapsing Rows (2024-2026)", "S2_CLEAN", ctrl["s2_clean_rows"], f"Dropped {ctrl['s2_dups_dropped']} dups; parsed {ctrl['s2_slash_dates']:,} slash dates; mapped {ctrl['s2_legacy_mapped']:,} DK codes"),
        ("Clean Formulary Renewal Records (2024-2026)", "S3_CLEAN", ctrl["s3_clean_rows"], f"Dropped {ctrl['s3_dups_dropped']} dups; parsed {ctrl['s3_slash_dates']:,} slash dates; mapped {ctrl['s3_legacy_mapped']:,} DK codes"),
    ]
    for idx, (k, sym, v, src) in enumerate(ctrl_rows):
        row_i = 4 + idx
        for ci, val in enumerate([k, sym, v, src], start=1):
            c = ws7.cell(row=row_i, column=ci, value=val)
            c.font = _font(9.5, bold=(ci == 3))
            c.border = BOX
            if idx % 2 == 1:
                c.fill = zebra_fill
            if ci == 3:
                c.number_format = "#,##0"
            c.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[row_i].height = 19
    _set_widths(ws7, [50, 14, 14, 62])

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    _inject_calc_cached_values(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Herdis Andreasen",
        last_by="Klara Poulsen",
        created="2026-12-31T10:25:00Z",
        modified="2026-12-31T13:50:00Z",
        title="DRPDN 2027 Chronic Therapy Non-Persistence Model",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def _write_pptx(fig: dict) -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    order = fig["ranked_regions"]
    rg = fig["regions"]
    int_list = fig["call_intervention"]
    std_list = fig["call_standard"]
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
        p.font.name, p.font.size, p.font.bold, p.font.color.rgb = "Calibri", Pt(19), True, c_navy

        sub = sl.shapes.add_textbox(Inches(0.55), Inches(0.88), Inches(12.2), Inches(0.38))
        sp = sub.text_frame.paragraphs[0]
        sp.text = subtitle_text
        sp.font.name, sp.font.size, sp.font.italic, sp.font.color.rgb = "Calibri", Pt(12), True, c_slate

        foot = sl.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.30))
        fp_p = foot.text_frame.paragraphs[0]
        fp_p.text = f"{ORG} | 2027 Adherence Intervention Review (As of 31 December 2026)"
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

    # SLIDE 1: Headline Decision & 6-Region Channel Table
    sl1 = _add_slide(
        f"Mandate 2027 Adherence Intervention in {', '.join(int_list)}",
        f"Four Danish regions clear the inclusive 160/1k py line (mean {fig['intervention_mean_rate']:.2f}); "
        f"{', '.join(std_list)} remain Standard Monitoring",
    )
    tbl = sl1.shapes.add_table(7, 7, Inches(0.55), Inches(1.45), Inches(12.2), Inches(3.9)).table
    for ci, cw in enumerate([1.30, 2.35, 1.45, 1.45, 1.45, 1.65, 2.55]):
        tbl.columns[ci].width = Inches(cw)
    hdrs = ["Region", "Network", "F1 Adverse", "F2 Lapsing", "F3 Formulary", "Combined Rate", "2027 Classification"]
    for ci, h in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.text = h; p.font.name = "Calibri"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = c_white
        p.alignment = PP_ALIGN.CENTER
    for idx, r in enumerate(order, start=1):
        rec = rg[r]
        is_int = rec["classification"] == "INTERVENTION_REQUIRED"
        vals = [
            r, rec["region_name"], f"{rec['s1_adverse_f1']:.2f}", f"{rec['s2_lapsing_f2']:.2f}",
            f"{rec['s3_formulary_f3']:.2f}", f"{rec['total_nonpersistence_rate']:.2f}",
            f"INTERVENTION ({rec['margin_vs_160']:+.2f})" if is_int else f"STANDARD ({rec['margin_vs_160']:+.2f})",
        ]
        for ci, val in enumerate(vals):
            cell = tbl.cell(idx, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = (c_red_bg if is_int else c_green_bg) if ci == 6 else (c_ice if idx % 2 == 0 else c_white)
            p = cell.text_frame.paragraphs[0]
            p.text = val; p.font.name = "Calibri"; p.font.size = Pt(11)
            p.font.bold = (ci in (0, 5, 6))
            p.font.color.rgb = (c_red if is_int else c_green) if ci == 6 else c_dark
            p.alignment = PP_ALIGN.CENTER if ci in (0, 6) else (PP_ALIGN.LEFT if ci == 1 else PP_ALIGN.RIGHT)
    _add_bullets(sl1, 0.55, 5.55, 12.2, 1.35, [
        f"DRPDN-ADH-2027: inclusive 160.0 discontinuations per 1,000 patient-years across F1 + F2 + F3; minimum clearance is {fig['min_clearance']:.2f} ({int_list[-1]} {rg[int_list[-1]]['total_nonpersistence_rate']:.2f}).",
        "Standard linear/proportional shortcuts wrongly flag ROSK-SJA while wrongly clearing ODEN-SYD (and ESBJ-VES once formulary renewal ramp is ignored).",
    ], font_sz=12)

    # SLIDE 2: Visual Comparison Against 160 Threshold
    sl2 = _add_slide(
        "2027 Combined Non-Persistence Rate vs Mandatory Intervention Line (160)",
        f"Wide separation: lowest flagged region clears by {rg[int_list[-1]]['margin_vs_160']:+.2f}; highest standard region sits {rg[std_list[0]]['margin_vs_160']:+.2f} below line",
    )
    cd = CategoryChartData()
    cd.categories = order
    cd.add_series("Combined Rate (/1,000 py)", [round(rg[r]["total_nonpersistence_rate"], 2) for r in order])
    cd.add_series("Intervention Line (160)", [160.0] * len(order))
    ch = sl2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.55), Inches(1.45), Inches(8.1), Inches(5.3), cd).chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.font.name, ch.legend.font.size = "Calibri", Pt(10)
    _add_bullets(sl2, 8.90, 1.55, 3.85, 5.2, [
        f"AARH-MID ({rg['AARH-MID']['total_nonpersistence_rate']:.2f}): Broad elevation across F1, F2, and full biosimilar F3 ({rg['AARH-MID']['s3_formulary_f3']:.2f}).",
        f"KOBE-HOV ({rg['KOBE-HOV']['total_nonpersistence_rate']:.2f}): Driven by F1 ({rg['KOBE-HOV']['s1_adverse_f1']:.2f}) as cohorts age into cycles 5-6.",
        f"ESBJ-VES ({rg['ESBJ-VES']['total_nonpersistence_rate']:.2f}): Driven by 2027 renewal-cohort biosimilar ramp (F3 {rg['ESBJ-VES']['s3_formulary_f3']:.2f}).",
        f"ODEN-SYD ({rg['ODEN-SYD']['total_nonpersistence_rate']:.2f}): Driven by outreach dilution across 10.5k patients (F2 {rg['ODEN-SYD']['s2_lapsing_f2']:.2f}).",
        f"Standard (< 160): ROSK-SJA ({rg['ROSK-SJA']['total_nonpersistence_rate']:.2f}), AALB-NOR ({rg['AALB-NOR']['total_nonpersistence_rate']:.2f}).",
    ], font_sz=11.5)

    # SLIDE 3: Step 1 Multi-Cycle Toxicity Buildup
    sl3 = _add_slide(
        "Step 1 (F1): Nonlinear Multi-Cycle Adverse Discontinuation Curve",
        "36,000 clean patient-cycle records: flat tolerance across cycles 1-4 followed by sharp cycles 5-6 jump",
    )
    _add_bullets(sl3, 0.60, 1.50, 12.0, 5.2, [
        f"Non-Linear Cycle Profile: Pooled adverse discontinuation sits near {fp['s1']['cycle_1']:.1f}-{fp['s1']['cycle_4']:.1f}/1k py in cycles 1-4 before jumping to {fp['s1']['cycle_5']:.1f} (cycle 5) and {fp['s1']['cycle_6']:.1f} (cycle 6).",
        f"ROSK-SJA Protection: With 82% of 2027 patient-years in flat middle cycles 3-4, discrete modeling gives F1 = {rg['ROSK-SJA']['s1_adverse_f1']:.2f} versus {rt['rigorous']['s1']['ROSK-SJA']:.2f} under linear-in-cycle WLS (pushing ROSK-SJA to {fig['rosk_s1_only_linear_tot']:.2f} alone, or {rt['rigorous']['tot']['ROSK-SJA']:.2f} under the combined standard shortcut workflow).",
        f"KOBE-HOV Aging Risk: Moving to {rg['KOBE-HOV']['mix_2027_c56_pct']:.1f}% in cycles 5-6 raises KOBE-HOV from raw historical {rg['KOBE-HOV']['hist_direct_s1']:.2f} to F1 = {rg['KOBE-HOV']['s1_adverse_f1']:.2f}.",
        f"Out-of-Time Falsification F1 (2026 cycle holdout): Discrete RMSE {fal['f1']['golden']:.2f} vs {fal['f1']['rigorous']:.2f} linear, {fal['f1']['direct']:.2f} raw, and {fal['f1']['ofs']:.2f} binary split.",
    ], font_sz=13)

    # SLIDE 4: Step 2 Fixed-Capacity Outreach Dilution
    sl4 = _add_slide(
        "Step 2 (F2): Fixed-Count Clinical Pharmacist Outreach Capacity",
        "216 region-months + 520 weekly team case logs: fixed averted lapses per team-year diluted by panel growth",
    )
    _add_bullets(sl4, 0.60, 1.50, 12.0, 5.2, [
        f"Fixed Absolute Resolution Capacity: Seasonal Poisson MLE recovers theta = {fp['s2']['theta_pois_mle']:.1f} averted lapses per team-year (WLS {fp['s2']['theta_wls']:.1f}, count OLS {fp['s2']['theta_count_ols']:.1f}, activity-log {fp['s2']['theta_actlog']:.1f}).",
        f"ODEN-SYD Panel Dilution: Expanding from ~4.0k to {rg['ODEN-SYD']['plan_enr_k']:.1f}k patients on 1 outreach team raises F2 to {rg['ODEN-SYD']['s2_lapsing_f2']:.2f} (versus proportional team-count {rt['rigorous']['s2']['ODEN-SYD']:.2f} that wrongly clears ODEN-SYD).",
        f"AALB-NOR Concentration Benefit: Two teams serving {rg['AALB-NOR']['plan_enr_k']:.1f}k patients lowers F2 to {rg['AALB-NOR']['s2_lapsing_f2']:.2f} (versus {rt['rigorous']['s2']['AALB-NOR']:.2f} proportional and {rt['over_S2']['s2']['AALB-NOR']:.2f} without outreach).",
        f"Out-of-Time Falsification F2 (2026 enrollment shifts): Fixed-count RMSE {fal['f2']['golden']:.2f} vs {fal['f2']['rigorous']:.2f} proportional team, {fal['f2']['direct']:.2f} 2025 raw, and {fal['f2']['ofs']:.2f} log-proportional.",
    ], font_sz=13)

    # SLIDE 5: Step 3 Renewal-Anniversary Formulary Conversion
    sl5 = _add_slide(
        "Step 3 (F3): Renewal-Anniversary Staggered Biosimilar Conversion",
        "36,000 patient renewal records: existing patients transition strictly on annual prescription renewal month",
    )
    _add_bullets(sl5, 0.60, 1.50, 12.0, 5.2, [
        f"Steady-State Conversion Hazard: Additive Poisson MLE recovers delta_bio = +{fp['s3']['delta_pois_add']:.2f} discontinuations/1k py upon biosimilar conversion (cell WLS {fp['s3']['delta_wls_cell']:.2f}, DiD {fp['s3']['delta_did_2way']:.2f}).",
        f"ESBJ-VES Ramp Exposure: Effective 2026-07-01 exposed only {fp['s3']['esbj_h2_2026_share_pct']:.1f}% of H2-2026 patient-days versus {fp['s3']['esbj_2027_share_pct']:.1f}% across 2027, lifting F3 from H2-2026 {rt['rigorous']['s3']['ESBJ-VES']:.2f} to {rg['ESBJ-VES']['s3_formulary_f3']:.2f}.",
        f"AALB-NOR Partial 2027 Rollout: Effective 2027-04-01 yields {fp['s3']['aalb_2027_share_pct']:.1f}% 2027 exposure (F3 = {rg['AALB-NOR']['s3_formulary_f3']:.2f}, avoiding instant-100% over-projection {rt['over_S3']['s3']['AALB-NOR']:.2f}).",
        f"Out-of-Time Falsification F3 (2026 H1/H2 converting regions): Renewal-share RMSE {fal['f3']['golden']:.2f} vs {fal['f3']['rigorous']:.2f} H2-25, {fal['f3']['direct']:.2f} 2025 raw, and {fal['f3']['over']:.2f} instant step.",
    ], font_sz=13)

    # SLIDE 6: Robustness & Archive Audit
    sl6 = _add_slide(
        "Cross-Specification Robustness & Registry Hygiene Controls",
        f"Zero classification flips across all {cart['n_combos']:,} blind estimator combinations and all +/-5% stress tests",
    )
    _add_bullets(sl6, 0.60, 1.50, 12.0, 5.2, [
        f"{fig['n_step_variants']}-Variant Blind Battery ({fig['n_s1_variants']} S1 x {fig['n_s2_variants']} S2 x {fig['n_s3_variants']} S3): Every combination of cycle-Poisson/WLS/spline/EB, fixed-count Poisson/WLS/Huber/activity-log MLE, and renewal Poisson/WLS/DiD/cohort-share files identical classifications ({cart['n_flips']}/{cart['n_combos']:,} flips; worst-case margin {cart['min_margin']:.2f}).",
        f"Stress Testing: Shifting the intervention line between 155 and 165 or scaling any channel +/-5% yields {fig['n_flips_perturbations']}/{len(fig['perturbations'])} classification flips.",
        f"Composite Falsification Ratio (F1-F3): Golden 1.00x versus {fal['composite']['rigorous']:.2f}x rigorous standard workflow, {fal['composite']['direct']:.2f}x direct naive, {fal['composite']['ofs']:.2f}x single-fact shortcuts, and {fal['composite']['over']:.2f}x over-corrections.",
        f"Registry Hygiene: Deduplicated {fig['controls']['s1_dups_dropped'] + fig['controls']['s2_dups_dropped'] + fig['controls']['s3_dups_dropped']} exact sync replays, standardized ISO and DD/MM/YYYY dates, mapped pre-2025 DK-R1..R6 codes, dropped {fig['controls']['drafts_dropped_total']} DRAFT_2026 rows, and excluded 3 non-clinical support files.",
    ], font_sz=13)

    pptx_path = os.path.join(GOLDEN_DIR, PPTX_NAME)
    prs.save(pptx_path)
    postprocess.normalize_pptx(
        pptx_path,
        creator="Herdis Andreasen",
        last_by="Klara Poulsen",
        created="2026-12-31T11:15:00Z",
        modified="2026-12-31T14:25:00Z",
        title="DRPDN 2027 Chronic Therapy Adherence Intervention Deck",
        company=ORG,
        revision=3,
        total_time=62,
    )
    return pptx_path


def _inject_calc_cached_values(xlsx_path: str) -> None:
    """Evaluate every live formula via LibreOffice Calc and inject exact <v> cached values into the openpyxl XML."""
    import subprocess
    import tempfile
    import zipfile
    from lxml import etree as ET

    with tempfile.TemporaryDirectory(prefix="cache_ag8_") as tmp:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        eval_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(eval_path, data_only=True)
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        sheet_vals = {}
        for idx, sn in enumerate(wb_f.sheetnames, start=1):
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            cv = {}
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_v[cell.coordinate].value
                        if val is not None:
                            cv[cell.coordinate] = val
            sheet_vals[f"xl/worksheets/sheet{idx}.xml"] = cv

        NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{NS}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{NS}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{NS}}}v")
                            if isinstance(val, bool):
                                c_el.attrib["t"] = "b"
                                v_el.text = "1" if val else "0"
                            elif isinstance(val, (int, float)):
                                c_el.attrib.pop("t", None)
                                v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
                            else:
                                c_el.attrib["t"] = "str"
                                v_el.text = str(val)
                    raw = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, raw)
        shutil.copyfile(tmp_out, xlsx_path)


def build_golden():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    _write_csv_reg(fig)
    _write_xlsx(fig)
    _write_pptx(fig)
    import datetime as dt
    postprocess.own_mtimes(GOLDEN_DIR, {CSV_NAME: dt.datetime(2026, 12, 31, 14, 2, 15, tzinfo=dt.timezone.utc)})
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Copenhagen")
    print(f"Built golden deliverables (xlsx with Calc cache, csv, pptx) in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
