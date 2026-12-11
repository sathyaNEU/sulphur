#!/usr/bin/env python3
"""Build golden deliverables for ag_task1 v2:
  1. nsc_sleeve_deployment_review_2027.xlsx (linked 7-tab formula workbook + chart)
  2. nsc_sleeve_deployment_manifest_2027.json (OMS deployment manifest)
Normalized via postprocess.py with distinct post-as-of Europe/Copenhagen timestamps.
"""
import datetime as dt
import json
import os
import shutil
import sys
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

ORG = "Nordhavn Systematic Capital A/S"
CPH = ZoneInfo("Europe/Copenhagen")
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "nsc_sleeve_deployment_review_2027.xlsx"
JSON_NAME = "nsc_sleeve_deployment_manifest_2027.json"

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


def _setup_sheet(ws, title, subtitle, landscape=True):
    ws.views.sheetView[0].showGridLines = True
    ws["A1"] = title
    ws["A1"].font = _font(13, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = _font(9.5, italic=True, color=SLATE)
    ws.row_dimensions[1].height = 22
    ws.row_dimensions[2].height = 17
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE if landscape else ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def _write_header_row(ws, row_idx, headers, bg=NAVY, start_col=1):
    fill = PatternFill("solid", fgColor=bg)
    for offset, h in enumerate(headers):
        c = ws.cell(row=row_idx, column=start_col + offset, value=h)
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
    order = fig["ranked_sleeves"]
    sls = fig["sleeves"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    rt = fig["routes"]
    lat = fig["lattice"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    app_r = fig["call_approved_ranked"]
    held = fig["call_held"]
    slate_fill = PatternFill("solid", fgColor=SLATE)
    ice_fill = PatternFill("solid", fgColor=ICE)

    # ==========================================================================
    # SHEET 1: Deployment_Summary
    # ==========================================================================
    ws1 = wb.active
    ws1.title = "Deployment_Summary"
    _setup_sheet(
        ws1,
        "Nordhavn Systematic Capital A/S: 2027 Equity Sleeve Live-Deployment Review",
        "As of 31 December 2026 | EUR 250.0M Dollar-Neutral Capital per Sleeve | Inclusive 4.50% Annual Net Active Return Hurdle (NSC-DEPLOY-2027)",
    )
    _style_merged(
        ws1, 4, 1, 11,
        f"DECISION: APPROVE {', '.join(app_r)} FOR 2027 LIVE DEPLOYMENT; HOLD {', '.join(held)} IN RESEARCH (0/{cart['n_combos']:,} Cartesian Flips; Min Margin {fig['min_clearance_pp']:.2f} pp)",
        _font(10.5, bold=True, color=GREEN_FG),
        fill=PatternFill("solid", fgColor=GREEN_BG),
        align=Alignment(horizontal="left", vertical="center"),
    )
    ws1.row_dimensions[4].height = 24

    hdr1 = [
        "Rank", "Sleeve ID", "Strategy Name", "Target Capital (EUR M)", "2027 Turnover (2-Way)",
        "Step 1: Gross Alpha (%/yr)", "Step 2: Execution Cost (%/yr)", "Step 3: Short Financing (%/yr)",
        "Net Active Return (%/yr)", "Margin vs 4.50% (pp)", "2027 Deployment Call",
    ]
    _write_header_row(ws1, 6, hdr1)

    for idx, sl in enumerate(order):
        r = 7 + idx
        rec = sls[sl]
        is_app = rec["deployment_call"] == "APPROVE_LIVE_2027"
        row_bg = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            rec["rank"], sl, rec["sleeve_name"], rec["target_aum_eur_m"], rec["turnover_2027"],
            f"=Step1_Alpha_Selection!C{r - 1}",
            f"=Step2_Execution_Impact!C{r - 1}",
            f"=Step3_Short_Financing!C{r - 1}",
            f"=F{r}-G{r}-H{r}",
            f"=I{r}-4.5",
            f'=IF(I{r}>=4.5,"APPROVE_LIVE_2027","HOLD_IN_RESEARCH")',
        ]
        fmts = ["0", "@", "@", "0.0", "0.0", "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", "@"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws1.cell(row=r, column=ci, value=v)
            c.border = BOX
            c.number_format = nf
            if ci == 11:
                c.fill = PatternFill("solid", fgColor=GREEN_BG if is_app else AMBER_BG)
                c.font = _font(9.5, bold=True, color=GREEN_FG if is_app else AMBER_FG)
                c.alignment = Alignment(horizontal="center", vertical="center")
            else:
                c.fill = row_bg
                c.font = _font(9.5, bold=(ci in (2, 9)))
                c.alignment = Alignment(horizontal="center" if ci in (1, 2) else ("left" if ci == 3 else "right"), vertical="center")
        ws1.row_dimensions[r].height = 20

    # Summary average row (row 13)
    ws1.cell(row=13, column=1, value="-").alignment = Alignment(horizontal="center")
    ws1.cell(row=13, column=2, value="MEAN (6)").alignment = Alignment(horizontal="center")
    ws1.cell(row=13, column=3, value="Equal-Weight 6-Sleeve Average").alignment = Alignment(horizontal="left")
    ws1.cell(row=13, column=4, value="=SUM(D7:D12)").number_format = "#,##0.0"
    ws1.cell(row=13, column=5, value="=AVERAGE(E7:E12)").number_format = "0.00"
    ws1.cell(row=13, column=6, value="=AVERAGE(F7:F12)").number_format = "0.00"
    ws1.cell(row=13, column=7, value="=AVERAGE(G7:G12)").number_format = "0.00"
    ws1.cell(row=13, column=8, value="=AVERAGE(H7:H12)").number_format = "0.00"
    ws1.cell(row=13, column=9, value="=AVERAGE(I7:I12)").number_format = "0.00"
    ws1.cell(row=13, column=10, value="=I13-4.5").number_format = "+0.00;-0.00;0.00"
    ws1.cell(row=13, column=11, value='=COUNTIF(K7:K12,"APPROVE_LIVE_2027")&" Approve / "&COUNTIF(K7:K12,"HOLD_IN_RESEARCH")&" Hold"')
    for ci in range(1, 12):
        c = ws1.cell(row=13, column=ci)
        c.fill = ice_fill
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = TOT_BORDER
        if ci >= 4 and ci <= 10:
            c.alignment = Alignment(horizontal="right", vertical="center")
        elif ci == 11:
            c.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[13].height = 22

    # Chart comparison table (rows 15-22, cols A-D) for Golden vs Rigorous vs Hurdle bar chart
    ws1["A15"] = "Comparison vs Standard Rigorous Route (Net Active Return %, Hurdle 4.50%)"
    ws1["A15"].font = _font(10.5, bold=True, color=NAVY)
    _write_header_row(ws1, 16, ["Sleeve ID", "Golden Net (%)", "Rigorous Standard Net (%)", "Launch Hurdle (%)"], bg=SLATE)
    for idx, sl in enumerate(order):
        r = 17 + idx
        ws1.cell(row=r, column=1, value=sl).alignment = Alignment(horizontal="center")
        ws1.cell(row=r, column=2, value=f"=I{7 + idx}").number_format = "0.00"
        ws1.cell(row=r, column=3, value=rt["rigorous"]["net"][sl]).number_format = "0.00"
        ws1.cell(row=r, column=4, value=4.50).number_format = "0.00"
        for ci in range(1, 5):
            c = ws1.cell(row=r, column=ci)
            c.font = _font(9.5, bold=(ci == 1))
            c.border = BOX
            if ci > 1:
                c.alignment = Alignment(horizontal="right")
        ws1.row_dimensions[r].height = 19

    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "2027 Projected Net Active Return (%): Golden vs Standard Rigorous"
    chart.y_axis.title = "Net Active Return (%/yr)"
    chart.x_axis.title = "Equity Sleeve"
    chart.style = 10
    data_ref = Reference(ws1, min_col=2, max_col=4, min_row=16, max_row=22)
    cats_ref = Reference(ws1, min_col=1, min_row=17, max_row=22)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16.5
    chart.height = 9.0
    ws1.add_chart(chart, "F15")

    ws1.freeze_panes = "D7"
    _set_widths(ws1, [8, 12, 30, 16, 16, 17, 17, 17, 17, 15, 22])

    # ==========================================================================
    # SHEET 2: Step1_Alpha_Selection
    # ==========================================================================
    ws2 = wb.create_sheet("Step1_Alpha_Selection")
    _setup_sheet(
        ws2,
        "Independent Step 1: Selection-Adjusted 2027 Expected Gross Active Return (%)",
        "Sources: research_backtest_trials_2017_2026.csv (55,920 trial-months across 466 configurations) + sleeve_champion_registry_2026.csv",
    )
    hdr2 = [
        "Sleeve ID", "Strategy Name", "Golden Alpha (%/yr)", "Band Low (%)", "Band High (%)",
        "Trial Count M", "Mean Trial Corr (rho)", "Shrinkage B", "Raw Champion (%/yr)",
        "Selection Inflation (pp)", "Winsorized Champion (%)", "Raw-M Indep DSR (%)",
    ]
    _write_header_row(ws2, 5, hdr2)
    for idx, sl in enumerate(order):
        r = 6 + idx
        rec = sls[sl]
        p1 = fp["s1"][sl]
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            sl, rec["sleeve_name"], rec["s1_alpha_pct"], rec["s1_band"][0], rec["s1_band"][1],
            p1["n_trials"], p1["rho_hat"], p1["shrinkage_B"], p1["raw_champ"],
            f"=I{r}-C{r}", rec["hist_wins_s1_alpha_pct"], rec["hist_indep_dsr_s1_alpha_pct"],
        ]
        fmts = ["@", "@", "0.00", "0.00", "0.00", "#,##0", "0.000", "0.000", "0.00", "+0.00;-0.00;0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws2.cell(row=r, column=ci, value=v)
            c.fill = fill
            c.border = BOX
            c.font = _font(9.5, bold=(ci in (1, 3)))
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if ci == 1 else ("left" if ci == 2 else "right"))
        ws2.row_dimensions[r].height = 20

    ws2["A14"] = "F1 Out-of-Sample Falsification (5-Block OOS Selected-Champion Excess over Sleeve Mean)"
    ws2["A14"].font = _font(10.5, bold=True, color=NAVY)
    _style_merged(ws2, 15, 1, 3, "Estimator", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    ws2.cell(row=15, column=4, value="F1 MAE (pp)").fill = slate_fill
    ws2.cell(row=15, column=4).font = _font(9.5, bold=True, color="FFFFFF")
    ws2.cell(row=15, column=4).alignment = Alignment(horizontal="center")
    ws2.cell(row=15, column=4).border = BOX
    ws2.cell(row=15, column=5, value="Ratio vs Golden").fill = slate_fill
    ws2.cell(row=15, column=5).font = _font(9.5, bold=True, color="FFFFFF")
    ws2.cell(row=15, column=5).alignment = Alignment(horizontal="center")
    ws2.cell(row=15, column=5).border = BOX
    ws2.row_dimensions[15].height = 22
    f1_rows = [
        ("Golden Covariance-Aware Empirical Bayes", fal["f1"]["golden"]),
        ("Cutoff Top-5 Trial Average", fal["f1"]["cutoff"]),
        ("Direct Raw Champion 2017-2026 Mean", fal["f1"]["direct"]),
        ("Rigorous Winsorized Champion Mean", fal["f1"]["rigorous"]),
        ("One-Step Raw-M Independent DSR (0.8x)", fal["f1"]["ofs"]),
        ("Over-Correction Full Raw-M Independent DSR", fal["f1"]["over"]),
    ]
    for i, (nm, val) in enumerate(f1_rows, start=16):
        g_bg = PatternFill("solid", fgColor=GREEN_BG) if i == 16 else None
        g_fn = _font(9.5, bold=(i == 16), color=GREEN_FG if i == 16 else "111827")
        _style_merged(ws2, i, 1, 3, nm, g_fn, fill=g_bg, align=Alignment(horizontal="left", vertical="center"))
        cv = ws2.cell(row=i, column=4, value=val)
        cv.font, cv.number_format, cv.alignment, cv.border = g_fn, "0.000", Alignment(horizontal="right"), BOX
        cr = ws2.cell(row=i, column=5, value=f"=D{i}/$D$16")
        cr.font, cr.number_format, cr.alignment, cr.border = g_fn, '0.00"x"', Alignment(horizontal="right"), BOX
        if g_bg:
            cv.fill, cr.fill = g_bg, g_bg
        ws2.row_dimensions[i].height = 19
    ws2.freeze_panes = "C6"
    _set_widths(ws2, [12, 30, 15, 13, 13, 13, 16, 13, 16, 17, 17, 16])

    # ==========================================================================
    # SHEET 3: Step2_Execution_Impact
    # ==========================================================================
    ws3 = wb.create_sheet("Step2_Execution_Impact")
    _setup_sheet(
        ws3,
        "Independent Step 2: Causal EUR 250M 2027 Execution and Market-Impact Cost (%)",
        "Sources: execution_parent_orders_2024_2026.csv (33,600 clean orders) + fund_capital_flows_2024_2026.csv (756 daily flow rows) + sleeve_deployment_plan_2027.xlsx",
    )
    hdr3 = [
        "Sleeve ID", "Strategy Name", "Golden Exec Cost (%/yr)", "Band Low (%)", "Band High (%)",
        "Pilot AUM (EUR M)", "Scale Ratio (250/Pilot)", "2027 Turnover (2-Way)", "Mean 2027 POV (%)",
        "Pilot Carry Drag (%)", "Observational OLS Drag (%)", "Linear-in-POV IV Drag (%)",
    ]
    _write_header_row(ws3, 5, hdr3)
    for idx, sl in enumerate(order):
        r = 6 + idx
        rec = sls[sl]
        p2s = fp["s2"]["by_sleeve"][sl]
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            sl, rec["sleeve_name"], rec["s2_exec_pct"], rec["s2_band"][0], rec["s2_band"][1],
            p2s["pilot_aum_m"], f"=250/F{r}", p2s["turnover_2027"], p2s["mean_pov_2027_pct"],
            rec["hist_pilot_s2_exec_pct"], rec["hist_ols_s2_exec_pct"], rec["hist_liniv_s2_exec_pct"],
        ]
        fmts = ["@", "@", "0.00", "0.00", "0.00", "0.0", '0.00"x"', "0.0", "0.00", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws3.cell(row=r, column=ci, value=v)
            c.fill = fill
            c.border = BOX
            c.font = _font(9.5, bold=(ci in (1, 3)))
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if ci == 1 else ("left" if ci == 2 else "right"))
        ws3.row_dimensions[r].height = 20

    ws3["A14"] = "Structural Market-Impact Parameters (LP-Flow Control Function vs Observational OLS)"
    ws3["A14"].font = _font(10.5, bold=True, color=NAVY)
    _write_header_row(ws3, 15, ["Specification", "Half-Spread c0", "Impact Coeff Y", "Concavity delta", "F2 2026 LP-Flow MAE (bps)", "Ratio vs Golden"], bg=SLATE)
    f2_rows = [
        ("Golden LP-Flow Control Function", fp["s2"]["c0_cf"], fp["s2"]["Y_cf"], fp["s2"]["delta_cf"], fal["f2"]["golden"]),
        ("Linear-in-POV IV (2SLS Over-Correction)", fp["s2"]["c0_liniv"], fp["s2"]["Y_liniv"], 1.000, fal["f2"]["over"]),
        ("Linear-in-POV GMM (One-Step Shortcut)", fp["s2"]["c0_liniv"], fp["s2"]["Y_liniv"], 1.000, fal["f2"]["ofs"]),
        ("Cutoff Equal-Weight Observational NLS", fp["s2"]["c0_ols"], fp["s2"]["Y_ols"], fp["s2"]["delta_ols"], fal["f2"]["cutoff"]),
        ("Rigorous Observational Square-Root NLS", fp["s2"]["c0_ols"], fp["s2"]["Y_ols"], fp["s2"]["delta_ols"], fal["f2"]["rigorous"]),
        ("Direct 2024-2026 Pilot Carry Mean", None, None, None, fal["f2"]["direct"]),
    ]
    for i, (nm, c0, Y, dl, mae) in enumerate(f2_rows, start=16):
        g_bg = PatternFill("solid", fgColor=GREEN_BG) if i == 16 else None
        g_fn = _font(9.5, bold=(i == 16), color=GREEN_FG if i == 16 else "111827")
        row_v = [nm, c0 if c0 is not None else "-", Y if Y is not None else "-", dl if dl is not None else "-", mae, f"=E{i}/$E$16"]
        row_f = ["@", "0.000", "0.000", "0.000", "0.000", '0.00"x"']
        for ci, (v, nf) in enumerate(zip(row_v, row_f), start=1):
            c = ws3.cell(row=i, column=ci, value=v)
            c.font, c.border = g_fn, BOX
            if isinstance(v, (int, float)) or (isinstance(v, str) and v.startswith("=")):
                c.number_format = nf
                c.alignment = Alignment(horizontal="right")
            else:
                c.alignment = Alignment(horizontal="left" if ci == 1 else "center")
            if g_bg:
                c.fill = g_bg
        ws3.row_dimensions[i].height = 19
    ws3.freeze_panes = "C6"
    _set_widths(ws3, [34, 28, 16, 14, 18, 16, 16, 16, 15, 15, 18, 18])

    # ==========================================================================
    # SHEET 4: Step3_Short_Financing
    # ==========================================================================
    ws4 = wb.create_sheet("Step3_Short_Financing")
    _setup_sheet(
        ws4,
        "Independent Step 3: Post-Footprint 2027 Short-Leg Borrow and Mandatory Recall Cost (%)",
        "Sources: prime_broker_borrow_invoices_2024_2026.csv (21,600 clean rows) + prime_broker_recall_notices_2024_2026.csv + stock_loan_availability_2026.csv + target_short_baskets_2027.csv",
    )
    hdr4 = [
        "Sleeve ID", "Strategy Name", "Golden Short Cost (%/yr)", "Band Low (%)", "Band High (%)",
        "Ongoing Borrow Fee (%)", "Recall Buy-In Drag (%)", "Pilot Util (%)", "2027 Post-Footprint Util (%)",
        "Pilot Carry (%)", "Invoice-Only Spline (%)", "Linear Util Fit (%)",
    ]
    _write_header_row(ws4, 5, hdr4)
    for idx, sl in enumerate(order):
        r = 6 + idx
        rec = sls[sl]
        p3s = fp["s3"]["by_sleeve"][sl]
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            sl, rec["sleeve_name"], f"=F{r}+G{r}", rec["s3_band"][0], rec["s3_band"][1],
            round(p3s["ongoing_inv_2027_pct"], 4), round(p3s["recall_buyin_2027_pct"], 4),
            round(p3s["wmean_u_pilot_pct"], 2), round(p3s["wmean_u_2027_pct"], 2),
            rec["hist_pilot_s3_borrow_pct"], rec["hist_invonly_s3_borrow_pct"], rec["hist_linear_s3_borrow_pct"],
        ]
        fmts = ["@", "@", "0.00", "0.00", "0.00", "0.00", "0.00", "0.0", "0.0", "0.00", "0.00", "0.00"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws4.cell(row=r, column=ci, value=v)
            c.fill = fill
            c.border = BOX
            c.font = _font(9.5, bold=(ci in (1, 3)))
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if ci == 1 else ("left" if ci == 2 else "right"))
        ws4.row_dimensions[r].height = 20

    # 6-sleeve mean row (row 12)
    ws4.cell(row=12, column=1, value="MEAN (6)").alignment = Alignment(horizontal="center")
    ws4.cell(row=12, column=2, value="Equal-Weight 6-Sleeve Short Financing Mean").alignment = Alignment(horizontal="left")
    ws4.cell(row=12, column=3, value="=AVERAGE(C6:C11)").number_format = "0.00"
    ws4.cell(row=12, column=4, value=fig["step3_port_avg_band"][0]).number_format = "0.00"
    ws4.cell(row=12, column=5, value=fig["step3_port_avg_band"][1]).number_format = "0.00"
    for ci, col_ltr in [(6, "F"), (7, "G"), (8, "H"), (9, "I"), (10, "J"), (11, "K"), (12, "L")]:
        c = ws4.cell(row=12, column=ci, value=f"=AVERAGE({col_ltr}6:{col_ltr}11)")
        c.number_format = "0.0" if ci in (8, 9) else "0.00"
    for ci in range(1, 13):
        c = ws4.cell(row=12, column=ci)
        c.fill = ice_fill
        c.font = _font(9.5, bold=True, color=NAVY)
        c.border = TOT_BORDER
        if ci >= 3:
            c.alignment = Alignment(horizontal="right")
    ws4.row_dimensions[12].height = 22

    ws4["A15"] = "F3 Out-of-Time Falsification (Held-Out 2026 High-Utilization Total Borrow + Recall Bins, u >= 75%)"
    ws4["A15"].font = _font(10.5, bold=True, color=NAVY)
    _style_merged(ws4, 16, 1, 3, "Estimator", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    ws4.cell(row=16, column=4, value="F3 MAE (pp)").fill = slate_fill
    ws4.cell(row=16, column=4).font = _font(9.5, bold=True, color="FFFFFF")
    ws4.cell(row=16, column=4).alignment = Alignment(horizontal="center")
    ws4.cell(row=16, column=4).border = BOX
    ws4.cell(row=16, column=5, value="Ratio vs Golden").fill = slate_fill
    ws4.cell(row=16, column=5).font = _font(9.5, bold=True, color="FFFFFF")
    ws4.cell(row=16, column=5).alignment = Alignment(horizontal="center")
    ws4.cell(row=16, column=5).border = BOX
    ws4.row_dimensions[16].height = 22
    f3_rows = [
        ("Golden Two-Part Spline Fee + Logit Recall Hazard", fal["f3"]["golden"]),
        ("Cutoff Linear Utilization OLS on Total Cost", fal["f3"]["cutoff"]),
        ("One-Step Invoice Spline + Flat Pilot Recall", fal["f3"]["ofs"]),
        ("Rigorous Post-Footprint Invoice-Only Spline", fal["f3"]["rigorous"]),
        ("Direct Pilot GC Carry Mean", fal["f3"]["direct"]),
        ("Over-Correction Early Cliff (u = 55%)", fal["f3"]["over"]),
    ]
    for i, (nm, val) in enumerate(f3_rows, start=17):
        g_bg = PatternFill("solid", fgColor=GREEN_BG) if i == 17 else None
        g_fn = _font(9.5, bold=(i == 17), color=GREEN_FG if i == 17 else "111827")
        _style_merged(ws4, i, 1, 3, nm, g_fn, fill=g_bg, align=Alignment(horizontal="left", vertical="center"))
        cv = ws4.cell(row=i, column=4, value=val)
        cv.font, cv.number_format, cv.alignment, cv.border = g_fn, "0.000", Alignment(horizontal="right"), BOX
        cr = ws4.cell(row=i, column=5, value=f"=D{i}/$D$17")
        cr.font, cr.number_format, cr.alignment, cr.border = g_fn, '0.00"x"', Alignment(horizontal="right"), BOX
        if g_bg:
            cv.fill, cr.fill = g_bg, g_bg
        ws4.row_dimensions[i].height = 19
    ws4.freeze_panes = "C6"
    _set_widths(ws4, [12, 30, 16, 13, 13, 16, 16, 13, 18, 14, 17, 15])

    # ==========================================================================
    # SHEET 5: Sensitivity_and_Variants
    # ==========================================================================
    ws5 = wb.create_sheet("Sensitivity_and_Variants")
    _setup_sheet(
        ws5,
        "Blind Cross-Specification Variant Battery (46 Variants; 3,360 Cartesian Combinations)",
        f"Full Cartesian flips: {cart['n_flips']} / {cart['n_combos']:,} | Worst-case Cartesian margin to 4.50%: {cart['min_margin_pp']:.3f} pp | +/-10% perturbation flips: {fig['n_flips_perturbations']} / {len(fig['perturbations'])}",
    )
    hdr5 = ["Step", "Variant Name"] + [f"{sl} Net (%)" for sl in order] + ["Approved Count", "Min Clearance (pp)", "Same Call?"]
    _write_header_row(ws5, 5, hdr5)
    for idx, (vn, vv) in enumerate(vr.items()):
        r = 6 + idx
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        same = vv["approved"] == fig["call_approved"]
        vals = [vv["step"], vn] + [vv["net"][sl] for sl in order] + [vv["count"], vv["min_clearance_pp"], "YES" if same else "NO"]
        fmts = ["@", "@"] + ["0.00"] * 6 + ["0", "0.00", "@"]
        for ci, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws5.cell(row=r, column=ci, value=v)
            c.fill = fill
            c.border = BOX
            c.font = _font(9.0, bold=(ci == 11 and same), color=GREEN_FG if (ci == 11 and same) else "111827")
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if ci in (1, 9, 11) else ("left" if ci == 2 else "right"))
        ws5.row_dimensions[r].height = 18
    last_v = 5 + len(vr)
    ws5.cell(row=last_v + 2, column=1, value="TOTAL").font = _font(9.5, bold=True, color=NAVY)
    ws5.cell(row=last_v + 2, column=2, value="Variants Holding Exact Golden Launch Set").font = _font(9.5, bold=True, color=NAVY)
    ws5.cell(row=last_v + 2, column=11, value=f'=COUNTIF(K6:K{last_v},"YES")&"/"&COUNTA(K6:K{last_v})').font = _font(9.5, bold=True, color=GREEN_FG)
    ws5.cell(row=last_v + 2, column=11).alignment = Alignment(horizontal="center")
    ws5.freeze_panes = "C6"
    _set_widths(ws5, [10, 26] + [13] * 6 + [14, 16, 12])

    # ==========================================================================
    # SHEET 6: Rival_Routes_and_Lattice
    # ==========================================================================
    ws6 = wb.create_sheet("Rival_Routes_and_Lattice")
    _setup_sheet(
        ws6,
        "Rival Shortcut Routes, Over-Corrections, and Step-Drop Independence Lattice",
        "Demonstrates two-sided failure modes and strict step independence across all three hard estimation steps",
    )
    hdr6 = ["Route / Lattice Key"] + [f"{sl} Net (%)" for sl in order] + ["Approved Count", "Approved Set"]
    _write_header_row(ws6, 5, hdr6)
    row_i = 6
    for rname, rv in rt.items():
        vals = [f"Route: {rname}"] + [rv["net"][sl] for sl in order] + [rv["count"], ", ".join(rv["approved"]) or "NONE"]
        for ci, v in enumerate(vals, start=1):
            c = ws6.cell(row=row_i, column=ci, value=v)
            c.border = BOX
            c.font = _font(9.2, bold=(ci == 1))
            if 2 <= ci <= 7:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")
            else:
                c.alignment = Alignment(horizontal="center" if ci == 8 else "left")
        ws6.row_dimensions[row_i].height = 19
        row_i += 1
    for lkey, lv in lat.items():
        vals = [f"Lattice: {lkey}"] + [lv["net"][sl] for sl in order] + [lv["count"], ", ".join(lv["approved"]) or "NONE"]
        for ci, v in enumerate(vals, start=1):
            c = ws6.cell(row=row_i, column=ci, value=v)
            c.border = BOX
            c.font = _font(9.2, bold=(ci == 1), color=GREEN_FG if lkey == "none" else "111827")
            if lkey == "none":
                c.fill = PatternFill("solid", fgColor=GREEN_BG)
            if 2 <= ci <= 7:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")
            else:
                c.alignment = Alignment(horizontal="center" if ci == 8 else "left")
        ws6.row_dimensions[row_i].height = 19
        row_i += 1
    ws6.freeze_panes = "B6"
    _set_widths(ws6, [28] + [13] * 6 + [14, 42])

    # ==========================================================================
    # SHEET 7: Methodology_and_Controls
    # ==========================================================================
    ws7 = wb.create_sheet("Methodology_and_Controls")
    _setup_sheet(
        ws7,
        "Data Conformance Controls, Exclusions, and Modeling Notes",
        "Nordhavn Systematic Capital A/S | Quantitative Trading Operations Archive Reconciliation as of 31 December 2026",
    )
    _write_header_row(ws7, 5, ["Control / Policy Item", "Observed Count / Value", "Governance Basis & Notes"])
    ctrl_rows = [
        ("In-scope PROPOSED_2027 equity sleeves", ctrl["active_sleeves"], "Filter status = PROPOSED_2027 in sleeve_deployment_plan_2027.xlsx (NSC-DEPLOY-2027 Sec 1.1)"),
        ("Excluded superseded DRAFT_2026 rows", ctrl["drafts_dropped"], "Preliminary September 2026 drafts excluded per NSC-DEPLOY-2027 Sec 1.1"),
        ("Research backtest trial-months (2017-2026)", ctrl["s1_trial_rows"], f"{ctrl['s1_total_models']} candidate configurations across 120 monthly observations; {ctrl['s1_legacy_mapped']:,} legacy NSC-S1..S6 codes mapped"),
        ("Deduplicated parent execution orders (2024-2026)", ctrl["s2_clean_orders"], f"{ctrl['s2_raw_orders']:,} raw rows minus {ctrl['s2_dups_dropped']:,} exact order_id replays; {ctrl['s2_slash_dates']:,} DD/MM/YYYY dates standardized; {ctrl['s2_legacy_mapped']:,} legacy codes mapped"),
        ("Daily commingled fund LP flow rows (2024-2026)", ctrl["s2_flow_days"], "Linked 1-to-1 by standardized trade_date to isolate exogenous order-size variation"),
        ("Deduplicated prime-broker borrow invoices (2024-2026)", ctrl["s3_inv_clean"], f"{ctrl['s3_inv_raw']:,} raw rows minus {ctrl['s3_inv_dups_dropped']:,} exact invoice_id replays; {ctrl['s3_inv_legacy_mapped']:,} legacy codes mapped"),
        ("Mandatory prime-broker recall buy-in notices", ctrl["s3_recall_notices"], "Joined 1-to-1 on invoice_id to compute uncensored total short-leg financing cost"),
        ("2027 target short-basket positions", ctrl["s3_basket_stocks"], "30 shortable Nordic/European equities per sleeve summing to EUR 250.0M short gross exposure"),
        ("Excluded firm-wide overhead files", 3, "office_facilities_sustainability_2026.pdf, copenhagen_vendor_market_data_invoices_2026.csv, research_compute_cluster_usage_2026.xlsx (Policy Sec 1.2)"),
        ("Composite F1-F3 out-of-time falsification", "1.00x (Golden)", f"Direct {fal['composite']['direct']:.2f}x, Rigorous {fal['composite']['rigorous']:.2f}x, Cutoff {fal['composite']['cutoff']:.2f}x, Over {fal['composite']['over']:.2f}x, One-Step {fal['composite']['ofs']:.2f}x"),
    ]
    for idx, (k, v, note) in enumerate(ctrl_rows):
        r = 6 + idx
        c1 = ws7.cell(row=r, column=1, value=k)
        c2 = ws7.cell(row=r, column=2, value=v)
        c3 = ws7.cell(row=r, column=3, value=note)
        for ci, c in enumerate((c1, c2, c3), start=1):
            c.border = BOX
            c.font = _font(9.5, bold=(ci == 1))
            c.alignment = Alignment(horizontal="right" if (ci == 2 and isinstance(v, int)) else "left", vertical="center", wrap_text=True)
            if ci == 2 and isinstance(v, int):
                c.number_format = "#,##0"
        ws7.row_dimensions[r].height = 24
    _set_widths(ws7, [42, 22, 84])

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)
    return out_xlsx


def _write_json_manifest(fig):
    out_json = os.path.join(GOLDEN_DIR, JSON_NAME)
    order = fig["ranked_sleeves"]
    sls = fig["sleeves"]
    payload = {
        "schema_version": "nsc-oms-deployment-manifest-2027.1",
        "organization": fig["organization"],
        "policy_reference": "NSC-DEPLOY-2027",
        "as_of_date": fig["as_of"],
        "deployment_year": 2027,
        "target_aum_per_sleeve_eur_m": fig["target_aum_eur_m"],
        "hurdle_net_active_return_pct": fig["hurdle_net_pct"],
        "approved_sleeves": fig["call_approved_ranked"],
        "held_sleeves": fig["call_held"],
        "sleeves": [
            {
                "rank": sls[sl]["rank"],
                "proposal_id": sls[sl]["proposal_id"],
                "sleeve_id": sl,
                "sleeve_name": sls[sl]["sleeve_name"],
                "approval_status": sls[sl]["deployment_call"],
                "expected_2027_gross_active_return_pct": round(sls[sl]["s1_alpha_pct"], 2),
                "expected_2027_gross_active_return_band_pct": [round(sls[sl]["s1_band"][0], 2), round(sls[sl]["s1_band"][1], 2)],
                "expected_2027_execution_cost_pct": round(sls[sl]["s2_exec_pct"], 2),
                "expected_2027_execution_cost_band_pct": [round(sls[sl]["s2_band"][0], 2), round(sls[sl]["s2_band"][1], 2)],
                "expected_2027_short_financing_cost_pct": round(sls[sl]["s3_borrow_pct"], 2),
                "expected_2027_short_financing_cost_band_pct": [round(sls[sl]["s3_band"][0], 2), round(sls[sl]["s3_band"][1], 2)],
                "net_expected_2027_active_return_pct": round(sls[sl]["net_active_return_pct"], 2),
                "margin_vs_hurdle_pp": round(sls[sl]["margin_vs_hurdle_pp"], 2),
            }
            for sl in order
        ],
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    return out_json


def build_golden():
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))

    out_xlsx = _write_xlsx(fig)
    _write_json_manifest(fig)

    postprocess.normalize_ooxml(
        out_xlsx,
        creator="Tine Bech",
        last_by="Gert Schultz",
        created="2027-01-04T09:16:00Z",
        modified="2027-01-05T15:28:12Z",
        excel=True,
        company=ORG,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        JSON_NAME: dt.datetime(2027, 1, 5, 16, 42, 18, tzinfo=CPH),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Copenhagen")
    print(f"Built {XLSX_NAME} and {JSON_NAME} in {GOLDEN_DIR} and zipped {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
