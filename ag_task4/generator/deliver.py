#!/usr/bin/env python3
"""Build golden deliverables for ag_task4 v2:
  1. mbmtic_2027_capital_slate_model.xlsx (linked 7-tab formula workbook + chart)
  2. mbmtic_2027_capital_slate_deck.pptx (6-slide widescreen board deck + native chart)
Normalized via postprocess.py with distinct Australia/Brisbane timestamps <= 2026-12-31.
"""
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

ORG = "Moreton Bay Metropolitan Transport and Infrastructure Commission"
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "mbmtic_2027_capital_slate_model.xlsx"
PPTX_NAME = "mbmtic_2027_capital_slate_deck.pptx"

NAVY = "1A365D"
SLATE = "334E68"
ICE = "EBF2F7"
ZEBRA = "F8FAFC"
GREEN_BG = "E6F4EA"
GREEN_FG = "137333"
AMBER_BG = "FEF3C7"
AMBER_FG = "92400E"
BORDER_CLR = "CBD5E1"

THIN = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOT_BORDER = Border(top=THIN, bottom=MED_NAVY, left=THIN, right=THIN)


def _font(size=10, bold=False, italic=False, color="111827"):
    return Font(name="Calibri", size=size, bold=bold, italic=italic, color=color)


def _setup_sheet(ws, title, subtitle):
    ws.views.sheetView[0].showGridLines = True
    ws["A1"] = title
    ws["A1"].font = _font(13, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = _font(9.5, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 22
    ws.row_dimensions[2].height = 17
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def _write_header(ws, row_idx, headers, bg=NAVY, start_col=1):
    fill = PatternFill("solid", fgColor=bg)
    for off, h in enumerate(headers):
        c = ws.cell(row=row_idx, column=start_col + off, value=h)
        c.fill = fill
        c.font = _font(9.5, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[row_idx].height = 28


def _style_merged(ws, row_idx, c1, c2, value, font, fill=None, align=None, border=BOX, num_fmt=None):
    if c2 > c1:
        ws.merge_cells(start_row=row_idx, start_column=c1, end_row=row_idx, end_column=c2)
    for col in range(c1, c2 + 1):
        cell = ws.cell(row=row_idx, column=col)
        if fill is not None:
            cell.fill = fill
        cell.border = border
    top = ws.cell(row=row_idx, column=c1, value=value)
    top.font = font
    if align is not None:
        top.alignment = align
    if num_fmt is not None:
        top.number_format = num_fmt
    return top


def _set_widths(ws, widths):
    for ci, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def _write_xlsx(fig):
    wb = openpyxl.Workbook()
    order = fig["ranked_precincts"]
    pcs = fig["precincts"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    rt = fig["routes"]
    lat = fig["lattice"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    fnd_r = fig["call_funded_ranked"]
    dfd = fig["call_deferred"]
    ice_fill = PatternFill("solid", fgColor=ICE)
    green_fill = PatternFill("solid", fgColor=GREEN_BG)
    amber_fill = PatternFill("solid", fgColor=AMBER_BG)
    zebra_fill = PatternFill("solid", fgColor=ZEBRA)

    # ==========================================================================
    # SHEET 1: Capital_Slate_Summary
    # ==========================================================================
    ws1 = wb.active
    ws1.title = "Capital_Slate_Summary"
    _setup_sheet(
        ws1,
        "MBMTIC 2027 Corridor Upgrade Capital Slate Recommendation",
        "As of 31 December 2026 | Policy MBMTIC-CAP-2027 | Hard Cap AUD 190.0M | Inclusive Floor AUD 17.00M/yr",
    )
    _style_merged(
        ws1, 4, 1, 13,
        f"BOARD CALL: FUND {', '.join(fnd_r)} (AUD {fig['funded_total_capex_m']:.1f}M of AUD {fig['cap_budget_aud_m']:.1f}M cap; "
        f"Combined Net Value AUD {fig['funded_total_net_m']:.2f}M/yr)  |  DEFER {', '.join(dfd)} (all below AUD {fig['min_net_floor_aud_m']:.2f}M/yr floor)",
        _font(10.5, bold=True, color=GREEN_FG), fill=green_fill, align=Alignment(horizontal="left", vertical="center"),
    )
    ws1.row_dimensions[4].height = 24

    headers1 = [
        "Rank", "Precinct Code", "Corridor Package Name", "Capex (AUD M)",
        "Step 1: Net Corridor Relief (AUD M/yr)", "Step 2: Net Rebate Value (AUD M/yr)",
        "Step 3: Drainage Renewal Cost (AUD M/yr)", "Net Annualized Value (AUD M/yr)",
        "Hurdle (AUD M/yr)", "Margin vs Hurdle (AUD M/yr)", "Cumulative Eligible Capex (AUD M)",
        "2027 Funding Call", "Decision Driver",
    ]
    _write_header(ws1, 6, headers1)

    drivers = {
        "REDC-PEN": "High arterial savings + wide spare feeders (V/C 0.40->0.53); clears floor by +8.75M",
        "SPRI-GRW": "Strong arterial relief + post-2021 inland sandstone culverts keep renewal low",
        "WYNN-PRT": "Targeted AUD 400 rebate captures high-MTE commercial shifters (+9.87M)",
        "LOGA-HUB": "High AUD 1,760 rebate draws inframarginal takers (-0.21M net); below floor",
        "IPSW-COR": "Diverted traffic pushes saturated feeders past V/C 1.08; net relief drops to +6.76M",
        "CABA-INT": "Pre-2021 coastal sulfate culverts drive AUD 24.22M/yr expected renewal cost",
    }

    for idx, p in enumerate(order):
        r = 7 + idx
        rec = pcs[p]
        is_f = rec["funding_call"] == "FUND_2027"
        row_fill = zebra_fill if idx % 2 == 1 else PatternFill(fill_type=None)
        ws1.cell(row=r, column=1, value=idx + 1)
        ws1.cell(row=r, column=2, value=p)
        ws1.cell(row=r, column=3, value=rec["corridor_name"])
        ws1.cell(row=r, column=4, value=f"=Data_Controls_and_Inputs!C{r + 7}")
        ws1.cell(row=r, column=5, value=f"=Step1_Corridor_Relief!G{r}")
        ws1.cell(row=r, column=6, value=f"=Step2_Rebate_Value!H{r}")
        ws1.cell(row=r, column=7, value=f"=Step3_Drainage_Renewal!G{r}")
        ws1.cell(row=r, column=8, value=f"=E{r}+F{r}-G{r}")
        ws1.cell(row=r, column=9, value="=Data_Controls_and_Inputs!$C$5")
        ws1.cell(row=r, column=10, value=f"=H{r}-I{r}")
        if idx == 0:
            ws1.cell(row=r, column=11, value=f"=IF(H{r}>=I{r},D{r},0)")
        else:
            ws1.cell(row=r, column=11, value=f"=K{r-1}+IF(H{r}>=I{r},D{r},0)")
        ws1.cell(row=r, column=12, value=f'=IF(AND(H{r}>=I{r},K{r}<=Data_Controls_and_Inputs!$C$4),"FUND_2027","DEFER")')
        ws1.cell(row=r, column=13, value=drivers[p])

        fmts = ["0", None, None, "0.0", "0.00", "+0.00;-0.00;0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", "0.0", None, None]
        for ci in range(1, 14):
            c = ws1.cell(row=r, column=ci)
            c.font = _font(9.5, bold=(ci in (2, 8, 12)))
            c.border = BOX
            if row_fill.fill_type:
                c.fill = row_fill
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 12) else ("left" if ci in (3, 13) else "right")), vertical="center")
        c_call = ws1.cell(row=r, column=12)
        c_call.fill = green_fill if is_f else amber_fill
        c_call.font = _font(9.5, bold=True, color=GREEN_FG if is_f else AMBER_FG)
        ws1.row_dimensions[r].height = 22

    # Portfolio Total & Funded Slate Subtotal rows
    r_tot = 13
    ws1.cell(row=r_tot, column=1, value="ALL")
    ws1.cell(row=r_tot, column=2, value="PORTFOLIO")
    ws1.cell(row=r_tot, column=3, value="All Six Proposed 2027 Corridor Packages")
    ws1.cell(row=r_tot, column=4, value="=SUM(D7:D12)")
    ws1.cell(row=r_tot, column=5, value="=SUM(E7:E12)")
    ws1.cell(row=r_tot, column=6, value="=SUM(F7:F12)")
    ws1.cell(row=r_tot, column=7, value="=SUM(G7:G12)")
    ws1.cell(row=r_tot, column=8, value="=SUM(H7:H12)")
    ws1.cell(row=r_tot, column=9, value="")
    ws1.cell(row=r_tot, column=10, value="")
    ws1.cell(row=r_tot, column=11, value="")
    ws1.cell(row=r_tot, column=12, value='=COUNTIF(L7:L12,"FUND_2027")&" Funded"')
    ws1.cell(row=r_tot, column=13, value="Six-package totals reconciled from independent step tabs")
    for ci in range(1, 14):
        c = ws1.cell(row=r_tot, column=ci)
        c.fill = ice_fill
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = TOT_BORDER
        if ci == 4: c.number_format = "0.0"
        elif ci in (5, 6, 7, 8): c.number_format = "0.00"
        c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 12) else ("left" if ci in (3, 13) else "right")), vertical="center")
    ws1.row_dimensions[r_tot].height = 22

    r_fnd = 14
    ws1.cell(row=r_fnd, column=1, value="SLATE")
    ws1.cell(row=r_fnd, column=2, value="FUNDED")
    ws1.cell(row=r_fnd, column=3, value="Approved 2027 Funded Slate (Cap AUD 190.0M)")
    ws1.cell(row=r_fnd, column=4, value='=SUMIF(L7:L12,"FUND_2027",D7:D12)')
    ws1.cell(row=r_fnd, column=5, value='=SUMIF(L7:L12,"FUND_2027",E7:E12)')
    ws1.cell(row=r_fnd, column=6, value='=SUMIF(L7:L12,"FUND_2027",F7:F12)')
    ws1.cell(row=r_fnd, column=7, value='=SUMIF(L7:L12,"FUND_2027",G7:G12)')
    ws1.cell(row=r_fnd, column=8, value='=SUMIF(L7:L12,"FUND_2027",H7:H12)')
    ws1.cell(row=r_fnd, column=9, value="=Data_Controls_and_Inputs!$C$4-D14")
    ws1.cell(row=r_fnd, column=10, value="")
    ws1.cell(row=r_fnd, column=11, value="=D14")
    ws1.cell(row=r_fnd, column=12, value="WITHIN_CAP")
    ws1.cell(row=r_fnd, column=13, value="Col I shows remaining unspent capital headroom (AUD 4.0M)")
    for ci in range(1, 14):
        c = ws1.cell(row=r_fnd, column=ci)
        c.fill = green_fill
        c.font = _font(9.5, bold=True, color=GREEN_FG)
        c.border = TOT_BORDER
        if ci in (4, 9, 11): c.number_format = "0.0"
        elif ci in (5, 6, 7, 8): c.number_format = "0.00"
        c.alignment = Alignment(horizontal=("center" if ci in (1, 2, 12) else ("left" if ci in (3, 13) else "right")), vertical="center")
    ws1.row_dimensions[r_fnd].height = 22

    # Comparison Bar Chart (Net Value vs Hurdle)
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Projected 2027 Net Annualized Economic Value vs AUD 17.00M Hurdle"
    chart.y_axis.title = "AUD Millions / Year"
    chart.x_axis.title = "Corridor Upgrade Package"
    data_ref = Reference(ws1, min_col=8, max_col=9, min_row=6, max_row=12)
    cats_ref = Reference(ws1, min_col=2, min_row=7, max_row=12)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 11
    chart.legend.position = "b"
    ws1.add_chart(chart, "B16")

    _set_widths(ws1, [7, 13, 35, 13, 17, 17, 17, 17, 14, 15, 17, 14, 48])
    ws1.freeze_panes = "D7"

    # ==========================================================================
    # SHEET 2: Step1_Corridor_Relief
    # ==========================================================================
    ws2 = wb.create_sheet("Step1_Corridor_Relief")
    _setup_sheet(
        ws2,
        "Independent Step 1: Projected 2027 Net Corridor & Adjacent Feeder Travel-Time Relief",
        "SUTVA-clean DiD vs distant monitor controls + two-way FE convex BPR local feeder spillover (AUD 32/hr, 500 peak hrs/yr, 1.24 occ)",
    )
    _write_header(ws2, 6, [
        "Rank", "Precinct Code", "2027 Feeder Pre V/C", "2027 Feeder Post V/C",
        "Gross Arterial Relief (AUD M/yr)", "Adjacent Feeder BPR Delay (AUD M/yr)",
        "Net Corridor Relief (AUD M/yr)", "Band Low", "Band High",
        "Arterial-Only Naive (AUD M/yr)", "Linear Spillover (AUD M/yr)", "Flat 36% Haircut (AUD M/yr)",
    ])
    for idx, p in enumerate(order):
        r = 7 + idx
        rec = pcs[p]
        lo, hi = rec["s1_band"]
        vals = [
            idx + 1, p, rec["s1_vc_pre"], rec["s1_vc_post"],
            rec["s1_art_gross_m"], rec["s1_feeder_penalty_m"], f"=E{r}-F{r}",
            lo, hi, rec["hist_direct_s1_m"], rec["hist_rigorous_s1_m"], rec["hist_ofs_s1_m"],
        ]
        fmts = ["0", None, "0.000", "0.000", "0.000", "0.000", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 7)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws2.row_dimensions[r].height = 20

    ws2.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(5, "E"), (6, "F"), (7, "G"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws2.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        c.number_format = "0.00"
    ws2.cell(row=13, column=8, value=fig["step_bands"]["S1"]["PORTFOLIO_TOTAL"][0]).number_format = "0.00"
    ws2.cell(row=13, column=9, value=fig["step_bands"]["S1"]["PORTFOLIO_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 13):
        c = ws2.cell(row=13, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws2, 16, ["Estimated Step 1 Parameter", "Value", "Notes"], start_col=2)
    p1 = fp["s1"]
    p1_rows = [
        ("Arterial Transit-Priority Time Saving (min/km, distant controls)", p1["art_save_min_km"], "SUTVA-clean two-way FE DiD vs DISTANT_ART"),
        ("Diversion Share from Arterial to Paired Feeder (theta)", p1["theta_divert"], "Two-way FE volume displacement onto ADJACENT_FEEDER"),
        ("Convex BPR Congestion Scale (alpha)", p1["bpr_alpha"], "Nonlinear least squares on feeder panel (link + week FE)"),
        ("Convex BPR Congestion Exponent (gamma)", p1["bpr_gamma"], "Drives steep delay cliff past V/C = 0.90 on IPSW-COR"),
        ("F1 Out-of-Time MAE: Golden BPR vs Linear vs Zero-Spill (min/km)", fal["f1"]["golden"], f"Linear={fal['f1']['rigorous']:.3f}, Zero-Spill={fal['f1']['direct']:.3f}"),
    ]
    for i, (k, v, n) in enumerate(p1_rows):
        rr = 17 + i
        ws2.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws2.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws2.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws2.cell(row=rr, column=ci).border = BOX
    _set_widths(ws2, [7, 36, 16, 16, 18, 18, 17, 12, 12, 17, 17, 17])

    # ==========================================================================
    # SHEET 3: Step2_Rebate_Value
    # ==========================================================================
    ws3 = wb.create_sheet("Step2_Rebate_Value")
    _setup_sheet(
        ws3,
        "Independent Step 2: Projected 2027 Voluntary Commercial Mobility Rebate Economic Value",
        "Randomized 6-tier municipal rebate trial Local-IV / MTE estimator (AUD 24.00/causal peak trip avoided minus rebate outlay)",
    )
    _write_header(ws3, 6, [
        "Rank", "Precinct Code", "2027 Rebate (AUD/emp)", "2027 Planned FTE",
        "Modeled Opt-In (%)", "Gross Causal Trip Value (AUD M/yr)", "Rebate Outlay (AUD M/yr)",
        "Net Rebate Value (AUD M/yr)", "Band Low", "Band High",
        "Covariate OLS (AUD M/yr)", "Linear 2SLS (AUD M/yr)",
    ])
    for idx, p in enumerate(order):
        r = 7 + idx
        rec = pcs[p]
        lo, hi = rec["s2_band"]
        vals = [
            idx + 1, p, rec["rebate_2027_aud"], rec["planned_2027_fte"],
            rec["s2_takeup_pct"] / 100.0, rec["s2_gross_trip_val_m"], rec["s2_rebate_outlay_m"],
            f"=F{r}-G{r}", lo, hi, rec["hist_rigorous_s2_m"], rec["hist_over_s2_m"],
        ]
        fmts = ["0", None, "#,##0", "#,##0", "0.0%", "0.000", "0.000", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws3.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 8)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws3.row_dimensions[r].height = 20

    ws3.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(4, "D"), (6, "F"), (7, "G"), (8, "H"), (11, "K"), (12, "L")]:
        c = ws3.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        c.number_format = "#,##0" if ci == 4 else "0.00"
    ws3.cell(row=13, column=9, value=fig["step_bands"]["S2"]["PORTFOLIO_TOTAL"][0]).number_format = "0.00"
    ws3.cell(row=13, column=10, value=fig["step_bands"]["S2"]["PORTFOLIO_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 13):
        c = ws3.cell(row=13, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws3, 16, ["Estimated Step 2 Parameter", "Value", "Notes"], start_col=2)
    p2 = fp["s2"]
    p2_rows = [
        ("Local-IV Quadratic K(p) Linear Coef b1 (trips/emp)", p2["poly2_b1"], "High initial MTE among elastic low-U compliers"),
        ("Local-IV Quadratic K(p) Curvature Coef b2 (trips/emp)", p2["poly2_b2"], "Steep negative slope: declining MTE across take-up"),
        ("Observational Covariate OLS Effect (biased, trips/emp)", p2["obs_ols_eff"], "Severely inflated by positive selection on unobserved car-dependence"),
        ("Constant-Effect Linear 2SLS LATE (trips/emp)", p2["linear_2sls_late"], "Understates elastic WYNN-PRT and overstates saturated LOGA-HUB"),
        ("F2 Out-of-Time 2026 Tier-ITT MAE (trips/emp)", fal["f2"]["golden"], f"OLS={fal['f2']['rigorous']:.2f}, Linear 2SLS={fal['f2']['over']:.2f}"),
    ]
    for i, (k, v, n) in enumerate(p2_rows):
        rr = 17 + i
        ws3.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws3.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws3.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws3.cell(row=rr, column=ci).border = BOX
    _set_widths(ws3, [7, 36, 16, 15, 14, 18, 16, 17, 12, 12, 17, 17])

    # ==========================================================================
    # SHEET 4: Step3_Drainage_Renewal
    # ==========================================================================
    ws4 = wb.create_sheet("Step3_Drainage_Renewal")
    _setup_sheet(
        ws4,
        "Independent Step 3: Expected 2027 Subsurface Stormwater Culvert Renewal Cost",
        "2021 tri-council CMMS left-truncated + CCTV interval-censored soil-stratified Weibull AFT survival",
    )
    _write_header(ws4, 6, [
        "Rank", "Precinct Code", "Active Intact Culverts (Dec 2026)", "Mean Physical Age (yrs)",
        "Expected 2027 Collapse Failures", "Implied 2027 Failure Rate (%)",
        "Expected 2027 Renewal Cost (AUD M/yr)", "Band Low", "Band High",
        "RC Weibull No-LT (AUD M/yr)", "Pooled Soil LT (AUD M/yr)", "CMMS-Entry Age (AUD M/yr)",
    ])
    for idx, p in enumerate(order):
        r = 7 + idx
        rec = pcs[p]
        lo, hi = rec["s3_band"]
        vals = [
            idx + 1, p, rec["active_intact_culverts"], rec["mean_culvert_age_2027"],
            rec["expected_2027_culvert_failures"], f"=E{r}/C{r}",
            rec["s3_renewal_m"], lo, hi,
            rec["hist_rigorous_s3_m"], rec["hist_ofs_s3_m"], rec["hist_direct_s3_m"],
        ]
        fmts = ["0", None, "#,##0", "0.00", "0.00", "0.00%", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]
        for ci, v in enumerate(vals, start=1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.font = _font(9.5, bold=(ci in (2, 7)))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if fmts[ci - 1]: c.number_format = fmts[ci - 1]
            c.alignment = Alignment(horizontal=("center" if ci <= 2 else "right"), vertical="center")
        ws4.row_dimensions[r].height = 20

    ws4.cell(row=13, column=2, value="TOTAL")
    for ci, col_l in [(3, "C"), (5, "E"), (7, "G"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws4.cell(row=13, column=ci, value=f"=SUM({col_l}7:{col_l}12)")
        c.number_format = "#,##0" if ci == 3 else "0.00"
    ws4.cell(row=13, column=6, value="=E13/C13").number_format = "0.00%"
    ws4.cell(row=13, column=8, value=fig["step_bands"]["S3"]["PORTFOLIO_TOTAL"][0]).number_format = "0.00"
    ws4.cell(row=13, column=9, value=fig["step_bands"]["S3"]["PORTFOLIO_TOTAL"][1]).number_format = "0.00"
    for ci in range(1, 13):
        c = ws4.cell(row=13, column=ci)
        c.fill = ice_fill; c.font = _font(9.5, bold=True, color=NAVY); c.border = TOT_BORDER

    _write_header(ws4, 16, ["Estimated Step 3 Parameter", "Value", "Notes"], start_col=2)
    p3 = fp["s3"]
    p3_rows = [
        ("Weibull Wear-Out Shape Parameter (k, LT+IC AFT)", p3["weib_k"], "Increasing hazard with age (k > 2)"),
        ("COASTAL_SULFATE Scale Parameter (eta, years)", p3["eta_coastal"], "Aggressive marine sulfate corrosion (CABA-INT 90% coastal)"),
        ("ALLUVIAL_CLAY Scale Parameter (eta, years)", p3["eta_clay"], "Moderate alluvial corrosion profile"),
        ("INLAND_SANDSTONE Scale Parameter (eta, years)", p3["eta_inland"], "Post-2021 greenfield inland growth stock (SPRI-GRW)"),
        ("Biased RC-Weibull COASTAL_SULFATE Scale (no LT)", p3["rc_eta_coastal"], "Omitted S(A_entry) inflates coastal life and cuts CABA cost 40%"),
        ("F3 Out-of-Time 2025-2026 Soil-by-Age MAE (pp)", fal["f3"]["golden"], f"RC-NoLT={fal['f3']['rigorous']:.2f} pp, Pooled={fal['f3']['ofs']:.2f} pp"),
    ]
    for i, (k, v, n) in enumerate(p3_rows):
        rr = 17 + i
        ws4.cell(row=rr, column=2, value=k).font = _font(9.5, bold=True)
        ws4.cell(row=rr, column=3, value=v).number_format = "0.0000"
        ws4.cell(row=rr, column=4, value=n).font = _font(9.0, italic=True, color=SLATE)
        for ci in (2, 3, 4): ws4.cell(row=rr, column=ci).border = BOX
    _set_widths(ws4, [7, 36, 18, 16, 18, 16, 18, 12, 12, 16, 16, 16])

    # ==========================================================================
    # SHEET 5: Variant_Battery
    # ==========================================================================
    ws5 = wb.create_sheet("Variant_Battery")
    _setup_sheet(
        ws5,
        f"Cross-Specification Variant Battery ({len(vr)} Step Variants; {cart['n_combos']:,} Cartesian Combos, {cart['n_flips']} Flips)",
        f"Every blind variant across Steps 1-3 funds {', '.join(fnd_r)} with minimum Cartesian margin {cart['min_margin_m']:.2f} AUD M/yr",
    )
    _write_header(ws5, 5, [
        "Step", "Variant Name", "REDC-PEN Net", "SPRI-GRW Net", "WYNN-PRT Net",
        "LOGA-HUB Net", "IPSW-COR Net", "CABA-INT Net", "Min Clearance (M)", "Funded Slate",
    ])
    for ri, (vn, vv) in enumerate(vr.items(), start=6):
        nm = vv["net"]
        vals = [
            vv["step"], vn,
            nm["REDC-PEN"], nm["SPRI-GRW"], nm["WYNN-PRT"],
            nm["LOGA-HUB"], nm["IPSW-COR"], nm["CABA-INT"],
            vv["min_clearance_m"], ", ".join(vv["funded_ranked"]),
        ]
        for ci, v in enumerate(vals, start=1):
            c = ws5.cell(row=ri, column=ci, value=v)
            c.font = _font(9.0, bold=(vn == "V_JOINT_robust"))
            c.border = BOX
            if ri % 2 == 1: c.fill = zebra_fill
            if 3 <= ci <= 9: c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci in (1, 2, 10) else "right"), vertical="center")
        ws5.row_dimensions[ri].height = 18
    _set_widths(ws5, [9, 25, 13, 13, 13, 13, 13, 13, 16, 28])
    ws5.freeze_panes = "C6"

    # ==========================================================================
    # SHEET 6: Falsification_and_Routes
    # ==========================================================================
    ws6 = wb.create_sheet("Falsification_and_Routes")
    _setup_sheet(
        ws6,
        "Out-of-Time Historical Falsification (F1-F3), Wrong Routes, and Stump Lattice",
        "Native-unit out-of-time checks reject every hurried or over-simplified rival by 9.19x to 13.3x",
    )
    _write_header(ws6, 5, [
        "Estimator Family", "F1 High-Load Feeder (min/km)", "F2 Rebate Tier ITT (trips/emp)",
        "F3 Soil-Age Failure (pp)", "F1 Ratio", "F2 Ratio", "F3 Ratio", "Composite Ratio",
    ])
    for idx, (lbl, k) in enumerate([
        ("Golden (BPR + Local-IV MTE + Soil LT+IC)", "golden"),
        ("Standard Rigorous (Linear Spill + OLS + RC No-LT)", "rigorous"),
        ("Direct Naive (Arterial-Only + Raw Diff + CMMS Age)", "direct"),
        ("One-Fact Shortcuts (Flat 36% + Pos-Z 2SLS + Pooled LT)", "ofs"),
        ("Over-Corrections (Flat 56% + Linear 2SLS + Coastal All)", "over"),
    ]):
        r = 6 + idx
        ws6.cell(row=r, column=1, value=lbl)
        ws6.cell(row=r, column=2, value=fal["f1"][k])
        ws6.cell(row=r, column=3, value=fal["f2"][k])
        ws6.cell(row=r, column=4, value=fal["f3"][k])
        ws6.cell(row=r, column=5, value=f"=B{r}/$B$6")
        ws6.cell(row=r, column=6, value=f"=C{r}/$C$6")
        ws6.cell(row=r, column=7, value=f"=D{r}/$D$6")
        ws6.cell(row=r, column=8, value=f"=AVERAGE(E{r}:G{r})")
        for ci in range(1, 9):
            c = ws6.cell(row=r, column=ci)
            c.font = _font(9.5, bold=(idx == 0 or ci == 8))
            c.border = BOX
            if idx == 0: c.fill = green_fill
            elif idx % 2 == 1: c.fill = zebra_fill
            if ci in (2, 3, 4): c.number_format = "0.000"
            elif ci >= 5: c.number_format = '0.00"x"'
            c.alignment = Alignment(horizontal=("left" if ci == 1 else "right"), vertical="center")
        ws6.row_dimensions[r].height = 20

    _write_header(ws6, 13, ["Stump Lattice Drop", "REDC", "SPRI", "WYNN", "LOGA", "IPSW", "CABA", "Funded Slate"])
    for idx, (lk, lv) in enumerate(lat.items()):
        r = 14 + idx
        nm = lv["net"]
        vals = [lk, nm["REDC-PEN"], nm["SPRI-GRW"], nm["WYNN-PRT"], nm["LOGA-HUB"], nm["IPSW-COR"], nm["CABA-INT"], ", ".join(lv["funded_ranked"])]
        for ci, v in enumerate(vals, start=1):
            c = ws6.cell(row=r, column=ci, value=v)
            c.font = _font(9.0, bold=(lk == "none"))
            c.border = BOX
            if lk == "none": c.fill = green_fill
            elif idx % 2 == 1: c.fill = zebra_fill
            if 2 <= ci <= 7: c.number_format = "0.00"
            c.alignment = Alignment(horizontal=("left" if ci in (1, 8) else "right"), vertical="center")
        ws6.row_dimensions[r].height = 19
    _set_widths(ws6, [44, 14, 14, 14, 11, 11, 11, 28])

    # ==========================================================================
    # SHEET 7: Data_Controls_and_Inputs
    # ==========================================================================
    ws7 = wb.create_sheet("Data_Controls_and_Inputs")
    _setup_sheet(
        ws7,
        "Policy Parameters, Capital Inputs, and Data Reconciliation Controls",
        "All inputs read directly from target/ workbooks and operational logs as of 31 December 2026",
    )
    _write_header(ws7, 3, ["Policy / Control Parameter", "Symbol", "Value", "Source Document"])
    pol_rows = [
        ("Hard 2027 Capital Budget Envelope (AUD M)", "CAP_BUDGET", fig["cap_budget_aud_m"], "MBMTIC_Capital_Appraisal_Standard_2027.pdf Sec 1.1"),
        ("Inclusive Net Annualized Value Floor (AUD M/yr)", "HURDLE_FLOOR", fig["min_net_floor_aud_m"], "MBMTIC_Capital_Appraisal_Standard_2027.pdf Sec 1.1"),
        ("Standardized Value of Time (AUD/person-hr)", "VOT_AUD", fig["vot_aud_per_hr"], "MBMTIC_Capital_Appraisal_Standard_2027.pdf Sec 2.1"),
        ("Annual Weekday Peak Hours", "PEAK_HRS", fig["peak_hrs_per_yr"], "MBMTIC_Capital_Appraisal_Standard_2027.pdf Sec 2.1"),
        ("Adjacent Local Feeder Vehicle Occupancy", "FEED_OCC", fig["feeder_occupancy"], "MBMTIC_Capital_Appraisal_Standard_2027.pdf Sec 2.1"),
        ("Social Value per Peak Car Trip Avoided (AUD)", "TRIP_VAL", fig["trip_social_val_aud"], "MBMTIC_Capital_Appraisal_Standard_2027.pdf Sec 2.2"),
        ("Active PROPOSED_2027 Packages (DRAFT_2026 dropped)", "N_PKG", ctrl["active_precincts"], f"Dropped {ctrl['drafts_dropped_proposals']} proposal drafts + {ctrl['drafts_dropped_rebates']} rebate drafts"),
        ("Step 1 Clean Link-Week Observations (Dups Dropped)", "S1_N", ctrl["s1_clean_rows"], f"Dropped {ctrl['s1_dups_dropped']} dups; mapped {ctrl['s1_legacy_mapped']:,} legacy SEQ codes"),
        ("Step 2 Clean Parcel-Wave Observations (Dups Dropped)", "S2_N", ctrl["s2_clean_rows"], f"Dropped {ctrl['s2_dups_dropped']} dups; mapped {ctrl['s2_legacy_mapped']:,} legacy SEQ codes"),
        ("Step 3 Clean CCTV Inspections / Active Intact Culverts", "S3_N", ctrl["s3_cctv_clean_rows"], f"Dropped {ctrl['s3_cctv_dups_dropped']} dups; {ctrl['s3_active_intact']:,} intact of {ctrl['s3_culverts']:,} culverts"),
    ]
    for idx, (k, sym, v, src) in enumerate(pol_rows):
        r = 4 + idx
        for ci, val in enumerate([k, sym, v, src], start=1):
            c = ws7.cell(row=r, column=ci, value=val)
            c.font = _font(9.5, bold=(ci == 3))
            c.border = BOX
            if idx % 2 == 1: c.fill = zebra_fill
            if ci == 3 and isinstance(val, float): c.number_format = "0.00"
            elif ci == 3 and isinstance(val, int): c.number_format = "#,##0"
            c.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[r].height = 19

    # Package capex lookup rows 14-19 (referenced by Sheet 1 rows 7-12 via C{r+7})
    _write_header(ws7, 13, ["Precinct Code", "Proposal ID", "Capital Cost (AUD M)", "Corridor Name"])
    for idx, p in enumerate(order):
        r = 14 + idx
        rec = pcs[p]
        for ci, val in enumerate([p, rec["proposal_id"], rec["capex_m"], rec["corridor_name"]], start=1):
            c = ws7.cell(row=r, column=ci, value=val)
            c.font = _font(9.5)
            c.border = BOX
            if ci == 3: c.number_format = "0.0"
            c.alignment = Alignment(horizontal=("right" if ci == 3 else "left"), vertical="center")
        ws7.row_dimensions[r].height = 19
    _set_widths(ws7, [44, 16, 16, 52])

    os.makedirs(GOLDEN_DIR, exist_ok=True)
    xlsx_path = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Tim Steele",
        last_by="Lydia Davis",
        created="2026-12-31T02:18:00Z",
        modified="2026-12-31T05:12:00Z",
        excel=True,
        company=ORG,
    )
    return xlsx_path


def _write_pptx(fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    order = fig["ranked_precincts"]
    pcs = fig["precincts"]
    fnd_r = fig["call_funded_ranked"]
    dfd = fig["call_deferred"]
    fal = fig["falsification"]
    fp = fig["fitted_params"]
    rt = fig["routes"]
    cart = fig["cartesian"]

    c_navy = RGBColor(0x1A, 0x36, 0x5D)
    c_slate = RGBColor(0x33, 0x4E, 0x68)
    c_dark = RGBColor(0x11, 0x18, 0x27)
    c_green = RGBColor(0x13, 0x73, 0x33)
    c_amber = RGBColor(0x92, 0x40, 0x0E)
    c_ice = RGBColor(0xEB, 0xF2, 0xF7)
    c_white = RGBColor(0xFF, 0xFF, 0xFF)
    c_green_bg = RGBColor(0xE6, 0xF4, 0xEA)
    c_amber_bg = RGBColor(0xFE, 0xF3, 0xC7)

    def _add_slide(title_text, subtitle_text):
        sl = prs.slides.add_slide(prs.slide_layouts[5])  # Title Only layout -> real title placeholder!
        t = sl.shapes.title
        t.left = Inches(0.55)
        t.top = Inches(0.28)
        t.width = Inches(12.2)
        t.height = Inches(0.62)
        tf = t.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = c_navy

        sub = sl.shapes.add_textbox(Inches(0.55), Inches(0.90), Inches(12.2), Inches(0.38))
        sp = sub.text_frame.paragraphs[0]
        sp.text = subtitle_text
        sp.font.name = "Calibri"
        sp.font.size = Pt(12)
        sp.font.italic = True
        sp.font.color.rgb = c_slate

        foot = sl.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.30))
        fp_p = foot.text_frame.paragraphs[0]
        fp_p.text = "Moreton Bay Metropolitan Transport and Infrastructure Commission | 2027 Capital Slate Review (As of 31 December 2026)"
        fp_p.font.name = "Calibri"
        fp_p.font.size = Pt(9)
        fp_p.font.color.rgb = c_slate
        return sl

    def _add_bullets(sl, left, top, width, height, items, font_sz=13):
        box = sl.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = box.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name = "Calibri"
            p.font.size = Pt(font_sz)
            p.font.color.rgb = c_dark
            p.space_after = Pt(8)

    # SLIDE 1: Recommendation & Full 6-Package Annual Component Table
    s1 = _add_slide(
        "2027 Corridor Capital Slate: Fund REDC-PEN, SPRI-GRW, and WYNN-PRT",
        f"Approved 3-package slate commits AUD {fig['funded_total_capex_m']:.1f}M of the AUD 190.0M cap "
        f"(AUD {fig['funded_total_net_m']:.2f}M/yr combined net economic value); defer {', '.join(dfd)}",
    )
    rows_t = 7
    cols_t = 7
    tbl_shape = s1.shapes.add_table(rows_t, cols_t, Inches(0.55), Inches(1.45), Inches(12.2), Inches(4.0))
    tbl = tbl_shape.table
    col_ws = [1.45, 1.10, 1.85, 1.85, 1.85, 1.85, 2.25]
    for ci, cw in enumerate(col_ws):
        tbl.columns[ci].width = Inches(cw)
    hdrs = ["Precinct", "Capex (M)", "Step 1 Relief (M/yr)", "Step 2 Rebate (M/yr)",
            "Step 3 Renewal (M/yr)", "Net Value (M/yr)", "2027 Funding Call"]
    for ci, h in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = c_navy
        p = cell.text_frame.paragraphs[0]
        p.text = h; p.font.name = "Calibri"; p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = c_white
        p.alignment = PP_ALIGN.CENTER
    for idx, pc in enumerate(order, start=1):
        rec = pcs[pc]
        is_f = rec["funding_call"] == "FUND_2027"
        vals = [
            pc, f"{rec['capex_m']:.1f}", f"{rec['s1_relief_m']:.2f}", f"{rec['s2_rebate_m']:+.2f}",
            f"{rec['s3_renewal_m']:.2f}", f"{rec['net_value_m']:.2f}",
            f"FUND #{rec['rank']} ({rec['margin_vs_hurdle_m']:+.2f}M)" if is_f else f"DEFER ({rec['margin_vs_hurdle_m']:+.2f}M)",
        ]
        for ci, val in enumerate(vals):
            cell = tbl.cell(idx, ci)
            cell.fill.solid()
            if ci == 6:
                cell.fill.fore_color.rgb = c_green_bg if is_f else c_amber_bg
            else:
                cell.fill.fore_color.rgb = c_ice if idx % 2 == 0 else c_white
            p = cell.text_frame.paragraphs[0]
            p.text = val; p.font.name = "Calibri"; p.font.size = Pt(11)
            p.font.bold = (ci in (0, 5, 6))
            p.font.color.rgb = (c_green if is_f else c_amber) if ci == 6 else c_dark
            p.alignment = PP_ALIGN.CENTER if ci in (0, 6) else PP_ALIGN.RIGHT

    _add_bullets(s1, 0.55, 5.60, 12.2, 1.35, [
        f"Policy MBMTIC-CAP-2027: inclusive AUD 17.00M/yr net value floor ranked descending inside AUD 190.0M hard budget cap (AUD {fig['funded_remaining_cap_m']:.1f}M unspent headroom).",
        f"All 3 deferred packages sit >= {fig['min_defer_clearance_m']:.2f}M below floor once traffic displacement, rebate selection, and CMMS left-truncation are estimated.",
    ], font_sz=12)

    # SLIDE 2: Net Annualized Economic Value Chart
    s2 = _add_slide(
        "Capital Slate Ranking Against the AUD 17.00M/yr Hurdle",
        "Clean separation: lowest funded package clears by +3.76M/yr; highest deferred sits -5.49M/yr below floor",
    )
    cd = CategoryChartData()
    cd.categories = order
    cd.add_series("Net Annualized Economic Value (AUD M/yr)", [round(pcs[p]["net_value_m"], 2) for p in order])
    cd.add_series("Policy Viability Floor (AUD 17.00M/yr)", [17.0] * len(order))
    ch_shape = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.60), Inches(1.45), Inches(8.1), Inches(5.3), cd)
    ch = ch_shape.chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.font.name = "Calibri"
    ch.legend.font.size = Pt(10)
    _add_bullets(s2, 8.95, 1.65, 3.85, 5.0, [
        f"1. REDC-PEN: AUD {pcs['REDC-PEN']['net_value_m']:.2f}M/yr (Capex 62.0M). Strong arterial relief on wide spare feeders.",
        f"2. SPRI-GRW: AUD {pcs['SPRI-GRW']['net_value_m']:.2f}M/yr (Capex 60.0M). Solid relief paired with young inland sandstone culverts.",
        f"3. WYNN-PRT: AUD {pcs['WYNN-PRT']['net_value_m']:.2f}M/yr (Capex 64.0M). High-elasticity AUD 400 commercial rebate drives +9.87M/yr.",
        f"Deferred (below 17.0M): LOGA-HUB ({pcs['LOGA-HUB']['net_value_m']:.2f}M), IPSW-COR ({pcs['IPSW-COR']['net_value_m']:.2f}M), CABA-INT ({pcs['CABA-INT']['net_value_m']:.2f}M).",
    ], font_sz=12)

    # SLIDE 3: Step 1 Traffic & Adjacent Feeder Displacement
    s3 = _add_slide(
        "Step 1: Arterial Relief vs Convex Adjacent Feeder Spillover",
        f"29,952 link-weeks across 144 links: ~{100.0 * fp['s1']['theta_divert']:.1f}% arterial diversion creates a nonlinear congestion cliff on saturated feeders",
    )
    _add_bullets(s3, 0.60, 1.50, 12.0, 5.3, [
        f"SUTVA-Clean Identification: Two-way FE DiD against distant non-adjacent monitor links estimates {fp['s1']['art_save_min_km']:.3f} min/km arterial saving and {100.0 * fp['s1']['theta_divert']:.1f}% volume diversion onto paired local feeders.",
        f"Nonlinear BPR Spillover: Feeder travel-time estimation yields alpha = {fp['s1']['bpr_alpha']:.3f} and exponent gamma = {fp['s1']['bpr_gamma']:.2f} across dense historical V/C support (0.35 to 1.18).",
        f"IPSW-COR Reversal: Diverted vehicles push IPSW-COR local feeders from V/C {pcs['IPSW-COR']['s1_vc_pre']:.2f} to {pcs['IPSW-COR']['s1_vc_post']:.2f}, erasing AUD {pcs['IPSW-COR']['s1_feeder_penalty_m']:.2f}M of AUD {pcs['IPSW-COR']['s1_art_gross_m']:.2f}M arterial relief (Net S1 = AUD {pcs['IPSW-COR']['s1_relief_m']:.2f}M/yr vs {rt['rigorous']['s1']['IPSW-COR']:.2f}M linear spillover).",
        f"REDC-PEN Preservation: Spare parallel capacity (V/C {pcs['REDC-PEN']['s1_vc_pre']:.2f} -> {pcs['REDC-PEN']['s1_vc_post']:.2f}) restricts delay penalty to AUD {pcs['REDC-PEN']['s1_feeder_penalty_m']:.2f}M, retaining AUD {pcs['REDC-PEN']['s1_relief_m']:.2f}M/yr (total 6-precinct S1 = AUD {fig['step1_total_m']:.2f}M/yr).",
        f"Out-of-Time Falsification F1 (2026 high-load feeders V/C >= 0.86): BPR achieves {fal['f1']['golden']:.3f} min/km MAE vs {fal['f1']['rigorous']:.3f} linear and {fal['f1']['direct']:.3f} arterial-only.",
    ], font_sz=13)

    # SLIDE 4: Step 2 Voluntary Commercial Mobility Rebates
    s4 = _add_slide(
        "Step 2: Voluntary Commercial Rebate Selection & Marginal Treatment Effects",
        "36,000 commercial parcel-waves across 6 randomized rebate tiers (AUD 0 to AUD 1,900/emp/yr)",
    )
    _add_bullets(s4, 0.60, 1.50, 12.0, 5.3, [
        f"Unobserved Positive Selection: Employers with lower baseline car dependence opt into rebates first; covariate-adjusted OLS yields an inflated {fp['s2']['obs_ols_eff']:.1f} trips/emp/yr, projecting LOGA-HUB at +AUD {rt['rigorous']['s2']['LOGA-HUB']:.2f}M/yr.",
        f"Declining Marginal Treatment Effect: Probit Local-IV estimation across randomized tiers fits K(p) = {fp['s2']['poly2_b1']:.1f}*p {fp['s2']['poly2_b2']:+.1f}*p^2, proving steep diminishing returns as take-up expands.",
        f"LOGA-HUB Over-Subsidy: At AUD 1,760/emp ({pcs['LOGA-HUB']['s2_takeup_pct']:.1f}% take-up), municipal rebate outlays (AUD {pcs['LOGA-HUB']['s2_rebate_outlay_m']:.2f}M) exceed causal trip value (AUD {pcs['LOGA-HUB']['s2_gross_trip_val_m']:.2f}M), yielding AUD {pcs['LOGA-HUB']['s2_rebate_m']:+.2f}M/yr.",
        f"WYNN-PRT Sweet Spot: Targeted AUD 400/emp ({pcs['WYNN-PRT']['s2_takeup_pct']:.1f}% take-up on 26,500 FTE) captures high-MTE compliers for AUD {pcs['WYNN-PRT']['s2_rebate_m']:+.2f}M/yr vs only +{rt['over_S2']['s2']['WYNN-PRT']:.2f}M under constant-effect linear 2SLS (6-precinct total = AUD {fig['step2_total_m']:.2f}M/yr).",
        f"Out-of-Time Falsification F2 (2026 tier ITT drops): Local-IV MAE {fal['f2']['golden']:.2f} trips/emp vs {fal['f2']['rigorous']:.2f} OLS and {fal['f2']['over']:.2f} linear 2SLS.",
    ], font_sz=13)

    # SLIDE 5: Step 3 Stormwater Culvert Left-Truncation & Soil Survival
    s5 = _add_slide(
        "Step 3: Pre-2021 CMMS Left-Truncation & Soil-Zone Culvert Renewal",
        f"{fig['controls']['s3_culverts']:,} culverts ({fig['controls']['s3_active_intact']:,} active intact at Dec 2026) linked to 1997-2026 cadastral install dates & 2021-2026 CCTV logs",
    )
    _add_bullets(s5, 0.60, 1.50, 12.0, 5.3, [
        f"Tri-Council CMMS Left-Truncation: Pre-2021 culverts entered the 1 Jan 2021 digital CMMS only conditional on surviving intact to 2021; conditioning on S(A_entry) and CCTV intervals (A_L, A_R] yields Weibull wear-out k = {fp['s3']['weib_k']:.2f}.",
        f"Soil Corrosion Heterogeneity: Characteristic life eta is {fp['s3']['eta_coastal']:.1f} yrs in COASTAL_SULFATE vs {fp['s3']['eta_clay']:.1f} yrs in ALLUVIAL_CLAY and {fp['s3']['eta_inland']:.1f} yrs in INLAND_SANDSTONE.",
        f"CABA-INT Renewal Exposure: Aging coastal sulfate trunks (mean age {pcs['CABA-INT']['mean_culvert_age_2027']:.1f} yrs) generate {pcs['CABA-INT']['expected_2027_culvert_failures']:.1f} expected 2027 failures costing AUD {pcs['CABA-INT']['s3_renewal_m']:.2f}M/yr (vs only {rt['rigorous']['s3']['CABA-INT']:.2f}M without left-truncation and {rt['ofs_S3']['s3']['CABA-INT']:.2f}M pooled soil).",
        f"SPRI-GRW Resilience: Post-2021 greenfield inland sandstone culverts (mean age {pcs['SPRI-GRW']['mean_culvert_age_2027']:.1f} yrs) require only AUD {pcs['SPRI-GRW']['s3_renewal_m']:.2f}M/yr (6-precinct total = AUD {fig['step3_total_m']:.2f}M/yr).",
        f"Out-of-Time Falsification F3 (2025-2026 soil-by-age failure rates): LT+IC achieves {fal['f3']['golden']:.2f} pp MAE vs {fal['f3']['rigorous']:.2f} pp right-censored without LT and {fal['f3']['ofs']:.2f} pp pooled soil.",
    ], font_sz=13)

    # SLIDE 6: Stability, Sensitivity & Governance Controls
    s6 = _add_slide(
        "Cross-Specification Robustness & Governance Audit Controls",
        f"Zero slate flips across all {cart['n_combos']:,} blind estimator combinations and all +/-10% unit-valuation stress tests",
    )
    _add_bullets(s6, 0.60, 1.50, 12.0, 5.3, [
        f"44 Blind Cross-Specification Variants: 14 Step 1 (BPR/Huber/poly/spline/exp/sub-windows), 16 Step 2 (Local-IV/Heckman/exp-MTE/tier-ITT), and 14 Step 3 (Weibull/Gamma/piecewise-hazard) estimators yield {cart['n_flips']}/{cart['n_combos']:,} flips (min Cartesian margin AUD {cart['min_margin_m']:.2f}M/yr).",
        f"Unit-Valuation Stress Tests: +/-10% shifts in VOT, feeder occupancy, peak trip value, and culvert replacement cost produce {fig['n_flips_perturbations']}/{len(fig['perturbations'])} slate flips.",
        f"Composite Out-of-Time Validation: Golden composite error ratio 1.00x vs {fal['composite']['rigorous']:.2f}x standard rigorous workflow, {fal['composite']['direct']:.2f}x direct naive, {fal['composite']['ofs']:.2f}x one-fact shortcuts, and {fal['composite']['over']:.2f}x over-corrections.",
        f"Archive Hygiene: Deduplicated {fig['controls']['s1_dups_dropped'] + fig['controls']['s2_dups_dropped'] + fig['controls']['s3_cctv_dups_dropped']} exact batch replays, standardized mixed ISO and DD/MM/YYYY dates, mapped pre-2025 SEQ-P1..P6 codes, dropped 4 superseded DRAFT_2026 schedule rows, and excluded 3 municipal overhead files.",
    ], font_sz=13)

    pptx_path = os.path.join(GOLDEN_DIR, PPTX_NAME)
    prs.save(pptx_path)
    postprocess.normalize_pptx(
        pptx_path,
        creator="Tim Steele",
        last_by="Lydia Davis",
        created="2026-12-31T03:05:00Z",
        modified="2026-12-31T05:44:00Z",
        title="MBMTIC 2027 Corridor Capital Slate Recommendation",
        company=ORG,
        revision=5,
        total_time=74,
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
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Australia/Brisbane")
    print(f"Built golden deliverables in {GOLDEN_DIR} and {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
