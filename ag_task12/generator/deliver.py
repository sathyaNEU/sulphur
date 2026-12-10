#!/usr/bin/env python3
"""Build golden deliverables for ag_task12 v5 (valois_mandate_conversion_2027.xlsx + valois_conversion_schedule_2027.csv)
purely from generator/figures.json, normalized through postprocess.py with distinct post-as-of Europe/Paris timestamps.
"""
import csv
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

ORG = "Valois Credit Recouvrement SAS"
PARIS = ZoneInfo("Europe/Paris")
FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
XLSX_NAME = "valois_mandate_conversion_2027.xlsx"
CSV_NAME = "valois_conversion_schedule_2027.csv"

NAVY = "1B365D"
SLATE = "334E68"
ICE = "EBF2F7"
ZEBRA = "F8FAFC"
GREEN_BG = "E6F4EA"
GREEN_FG = "137333"
GRAY_FG = "475569"
BORDER_CLR = "CBD5E1"

THIN = Side(style="thin", color=BORDER_CLR)
MED_NAVY = Side(style="medium", color=NAVY)
BOX_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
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
        cell = ws.cell(row=row_idx, column=start_col + offset, value=h)
        cell.fill = fill
        cell.font = _font(9.5, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX_BORDER
    ws.row_dimensions[row_idx].height = 28


def _style_merged(ws, row_idx, c1, c2, value, font, fill=None, align=None, border=BOX_BORDER, num_fmt=None):
    if c2 > c1:
        ws.merge_cells(start_row=row_idx, start_column=c1, end_row=row_idx, end_column=c2)
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=row_idx, column=c)
        if fill is not None:
            cell.fill = fill
        cell.border = border
    top_c = ws.cell(row=row_idx, column=c1, value=value)
    top_c.font = font
    if align is not None:
        top_c.alignment = align
    if num_fmt is not None:
        top_c.number_format = num_fmt
    return top_c


def _set_widths(ws, widths):
    for col_idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = w


def _write_xlsx(fig):
    wb = openpyxl.Workbook()
    order = fig["ranked_regions"]
    regs = fig["regions"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    ctrl = fig["controls"]
    rt = fig["routes"]
    lat = fig["lattice"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    qual = fig["call_qualifying_ranked"]
    ret = fig["call_retained"]

    # ==========================================================================
    # SHEET 1: Conversion_Recommendation
    # ==========================================================================
    ws1 = wb.active
    ws1.title = "Conversion_Recommendation"
    _setup_sheet(
        ws1,
        "Valois Credit Recouvrement SAS: 2027 Regional SME Workout Mandate Conversion Decision",
        "Valuation As-Of: 2026-12-31 CET | Authority: Charter VCR-MC-2027 & Operations Manual VCR-OPS-2026 | Currency: EUR",
    )

    _style_merged(
        ws1, 4, 1, 17,
        f"Recommendation: Convert {len(qual)} regional SME default portfolios ({qual[0]}, {qual[1]}, and {qual[2]}) "
        f"to Valois in-house workout servicing for FY 2027 under the EUR 1.80M net hurdle and 3-region cap, "
        f"retaining external DCA servicing on {ret[0]}, {ret[1]}, and {ret[2]}.",
        font=_font(10.5, bold=True, color=GREEN_FG),
        fill=PatternFill("solid", fgColor=GREEN_BG),
        align=Alignment(horizontal="left", vertical="center", wrap_text=True),
    )
    ws1.row_dimensions[4].height = 28

    ice_fill = PatternFill("solid", fgColor=ICE)
    kpi_specs = [
        (1, 2, "Annual Surplus Hurdle (EUR M)", 3, fig["hurdle_eur_m"], "0.00"),
        (5, 6, "2027 Onboarding Cap (Regions)", 7, fig["cap_regions"], "0"),
        (9, 10, "Qualifying Conversions", 11, '=COUNTIF(Q10:Q15,"CONVERT_IN_HOUSE")', "0"),
        (13, 14, "Converted Surplus (EUR M)", 15, '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",N10:N15)', "+#,##0.000;(#,##0.000);0.000"),
    ]
    for lc1, lc2, ltxt, vc, vval, vfmt in kpi_specs:
        _style_merged(ws1, 6, lc1, lc2, ltxt, _font(9.5, bold=True, color=SLATE), ice_fill, Alignment(horizontal="left", vertical="center"))
        c_val = ws1.cell(row=6, column=vc, value=vval)
        c_val.font = _font(11, bold=True, color=NAVY)
        c_val.fill = ice_fill
        c_val.border = BOX_BORDER
        c_val.number_format = vfmt
        c_val.alignment = Alignment(horizontal="right", vertical="center")
    ws1.row_dimensions[6].height = 22

    hdr1 = [
        "Region", "Jurisdiction", "Mandate ID",
        "Flow Vol (EUR M)", "S1 Lift (pp)",
        "Plan Vol (EUR M)", "S2 Yield (%)", "DCA Bench (%)",
        "Enf Vol (EUR M)", "S3 Cost (%)",
        "S1 Flow Value (EUR M)", "S2 Plan Excess (EUR M)", "S3 Enf Cost (EUR M)",
        "Net Surplus (EUR M)", "Margin vs Hurdle (EUR M)", "Rank", "2027 Conversion Call",
    ]
    _write_header_row(ws1, 9, hdr1)

    for idx, rc in enumerate(order):
        r = 10 + idx
        rec = regs[rc]
        row_bg = GREEN_BG if rec["conversion_call"] == "CONVERT_IN_HOUSE" else (ZEBRA if idx % 2 else "FFFFFF")
        fill = PatternFill("solid", fgColor=row_bg)

        vals = [
            rc,
            rec["jurisdiction_name"],
            rec["mandate_id"],
            rec["w1_flow_m"],
            f"=Step1_Restructuring_Lift!C{6 + idx}",
            rec["w2_plan_m"],
            f"=Step2_Plan_Yield!C{6 + idx}",
            rec["dca_bench_pct"],
            rec["w3_enf_m"],
            f"=Step3_Enforcement_Cost!C{6 + idx}",
            f"=D{r}*E{r}/100",
            f"=F{r}*(G{r}-H{r})/100",
            f"=I{r}*J{r}/100",
            f"=K{r}+L{r}-M{r}",
            f"=N{r}-$C$6",
            f"=RANK(N{r},$N$10:$N$15,0)",
            f'=IF(AND(N{r}>=$C$6,P{r}<=$G$6),"CONVERT_IN_HOUSE","RETAIN_EXTERNAL_DCA")',
        ]
        fmts = [
            "@", "@", "@",
            "#,##0.0", "0.00",
            "#,##0.0", "0.00", "0.00",
            "#,##0.0", "0.00",
            "+#,##0.000;(#,##0.000);0.000", "+#,##0.000;(#,##0.000);0.000", "#,##0.000",
            "+#,##0.000;(#,##0.000);0.000", "+#,##0.000;(#,##0.000);0.000", "0", "@",
        ]
        for c_i, (v, nf) in enumerate(zip(vals, fmts), start=1):
            cell = ws1.cell(row=r, column=c_i, value=v)
            cell.fill = fill
            cell.border = BOX_BORDER
            cell.number_format = nf
            if c_i == 17:
                cell.font = _font(9.5, bold=True, color=GREEN_FG if rec["conversion_call"] == "CONVERT_IN_HOUSE" else GRAY_FG)
                cell.alignment = Alignment(horizontal="center")
            elif c_i in (1, 3, 16):
                cell.font = _font(9.5, bold=(c_i == 1))
                cell.alignment = Alignment(horizontal="center")
            elif c_i == 2:
                cell.font = _font(9.5)
                cell.alignment = Alignment(horizontal="left")
            else:
                cell.font = _font(9.5, bold=(c_i == 14))
                cell.alignment = Alignment(horizontal="right")
        ws1.row_dimensions[r].height = 20

    ws1.cell(row=16, column=1, value="CONVERTED").font = _font(9.5, bold=True, color=NAVY)
    ws1.cell(row=16, column=2, value="Total Converted Portfolios (Top 3 >= EUR 1.80M)").font = _font(9.5, bold=True, color=NAVY)
    tot_formulas = {
        4: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",D10:D15)',
        6: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",F10:F15)',
        9: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",I10:I15)',
        11: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",K10:K15)',
        12: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",L10:L15)',
        13: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",M10:M15)',
        14: '=SUMIF(Q10:Q15,"CONVERT_IN_HOUSE",N10:N15)',
        15: '=N16-($C$6*K6)',
        17: '=K6&" of 6 Converted"',
    }
    for c_i in range(1, 18):
        cell = ws1.cell(row=16, column=c_i)
        cell.fill = ice_fill
        cell.border = TOT_BORDER
        if c_i in tot_formulas:
            cell.value = tot_formulas[c_i]
            cell.font = _font(9.5, bold=True, color=NAVY)
            if c_i in (4, 6, 9):
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c_i in (11, 12, 14, 15):
                cell.number_format = "+#,##0.000;(#,##0.000);0.000"
                cell.alignment = Alignment(horizontal="right")
            elif c_i == 13:
                cell.number_format = "#,##0.000"
                cell.alignment = Alignment(horizontal="right")
            else:
                cell.alignment = Alignment(horizontal="center")
    ws1.row_dimensions[16].height = 22

    ws1["A18"] = (
        f"Notes: All regional rates link live from Step1_Restructuring_Lift, Step2_Plan_Yield, and Step3_Enforcement_Cost. "
        f"Worst-case hurdle clearance across all {cart['total_combos']:,} blind cross-specification combinations is EUR {cart['min_clearance_eur_m']:.3f}M (0 flips). "
        f"Superseded DRAFT_2026 schedule rows ({ctrl['drafts_dropped']}) and corporate HQ/macro/call-center files are excluded per Charter VCR-MC-2027 Sec 1.2-1.3."
    )
    ws1["A18"].font = _font(8.5, italic=True, color=SLATE)

    chart1 = BarChart()
    chart1.type = "col"
    chart1.style = 10
    chart1.title = "Projected 2027 Net Conversion Surplus by Region (EUR M vs EUR 1.80M Hurdle)"
    chart1.y_axis.title = "Net Conversion Surplus (EUR M)"
    chart1.x_axis.title = "Regional Jurisdiction"
    chart1.x_axis.tickLblPos = "low"
    data_ref1 = Reference(ws1, min_col=14, min_row=9, max_row=15)
    cats_ref1 = Reference(ws1, min_col=1, min_row=10, max_row=15)
    chart1.add_data(data_ref1, titles_from_data=True)
    chart1.set_categories(cats_ref1)
    chart1.legend = None
    chart1.width = 22.0
    chart1.height = 10.5
    ws1.add_chart(chart1, "A20")

    ws1.freeze_panes = "D10"
    _set_widths(ws1, [12, 28, 13, 12, 11, 12, 11, 12, 12, 11, 14, 15, 13, 14, 16, 7, 23])

    # ==========================================================================
    # SHEET 2: Step1_Restructuring_Lift
    # ==========================================================================
    ws2 = wb.create_sheet("Step1_Restructuring_Lift")
    _setup_sheet(
        ws2,
        "Independent Step 1: 2027 Consensual Restructuring 24-Month Recovery Lift",
        "Sources: sme_workout_outcomes_2021_2026.csv (27,000 deduplicated accounts) + restructuring_committee_dockets_2021_2026.csv (14,099 approved dockets)",
    )
    hdr2 = [
        "Region", "Jurisdiction", "Golden Lift (pp)", "Band Low (pp)", "Band High (pp)",
        "Cure HR (exp b_c)", "Write-Off HR (exp b_w)", "Median Approval Lag (m)",
        "Early <4m Cure (%)", "Early <4m Write-Off (%)",
        "Raw Static Lift (pp)", "Static AIPW Lift (pp)", "Static AIPW Bias (pp)",
    ]
    _write_header_row(ws2, 5, hdr2)
    for idx, rc in enumerate(order):
        r = 6 + idx
        rec = regs[rc]
        p1 = fp["s1"][rc]
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            rc, rec["jurisdiction_name"], rec["s1_lift_pp"], rec["s1_band"][0], rec["s1_band"][1],
            p1["hr_cure"], p1["hr_wo"], p1["median_enroll_m"],
            p1["early_cure_share_pct"], p1["early_wo_share_pct"],
            rec["hist_raw_s1_lift_pp"], rec["hist_aipw_s1_lift_pp"], f"=L{r}-C{r}",
        ]
        fmts = ["@", "@", "0.00", "0.00", "0.00", "0.000", "0.000", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00", "+0.00;-0.00;0.00"]
        for c_i, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws2.cell(row=r, column=c_i, value=v)
            c.fill = fill
            c.border = BOX_BORDER
            c.font = _font(9.5, bold=(c_i in (1, 3)))
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if c_i == 1 else ("left" if c_i == 2 else "right"))
        ws2.row_dimensions[r].height = 20

    # Severity Table (cols A-G merged cleanly, zero clipping)
    slate_fill = PatternFill("solid", fgColor=SLATE)
    ws2["A14"] = "Empirical 24-Month Conditional Recovery Severities (Pooled Sample)"
    ws2["A14"].font = _font(10.5, bold=True, color=NAVY)
    _style_merged(ws2, 15, 1, 2, "Outcome Class", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    _style_merged(ws2, 15, 3, 4, "Baseline Severity (% Principal)", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    _style_merged(ws2, 15, 5, 8, "Operational Basis", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    ws2.row_dimensions[15].height = 22
    sev1 = fp["s1_sev"]
    for i, (lbl, val, note) in enumerate([
        ("Cured Account (CURED)", sev1["cure_base_pct"], f"Collateral slope +{sev1['coll_slope_cure']:.2f} pp per SD"),
        ("Written-Off Account (WRITTEN_OFF)", sev1["wo_base_pct"], "Realized gross recovery on post-default write-off"),
        ("Unresolved at Month 24 (OPEN >= 24m)", sev1["open_24m_base_pct"], "Cumulative recovery realized by month 24 per Charter Sec 2.1"),
    ], start=16):
        _style_merged(ws2, i, 1, 2, lbl, _font(9.5), align=Alignment(horizontal="left", vertical="center"))
        _style_merged(ws2, i, 3, 4, val, _font(9.5, bold=True), align=Alignment(horizontal="right", vertical="center"), num_fmt="0.00")
        _style_merged(ws2, i, 5, 8, note, _font(9.5), align=Alignment(horizontal="left", vertical="center"))
        ws2.row_dimensions[i].height = 19

    # F1 Diagnostic stacked cleanly below (rows 20-27, cols A-E merged for wide labels)
    ws2["A20"] = "F1 Out-of-Time Falsification (Held-Out 2024-2025 Active-Risk-Set Exits, Months 2-18)"
    ws2["A20"].font = _font(10.5, bold=True, color=NAVY)
    _style_merged(ws2, 21, 1, 3, "Estimator", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    ws2.cell(row=21, column=4, value="F1 MAE (pp)").fill = slate_fill
    ws2.cell(row=21, column=4).font = _font(9.5, bold=True, color="FFFFFF")
    ws2.cell(row=21, column=4).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(row=21, column=4).border = BOX_BORDER
    ws2.cell(row=21, column=5, value="Ratio vs Golden").fill = slate_fill
    ws2.cell(row=21, column=5).font = _font(9.5, bold=True, color="FFFFFF")
    ws2.cell(row=21, column=5).alignment = Alignment(horizontal="center", vertical="center")
    ws2.cell(row=21, column=5).border = BOX_BORDER
    ws2.row_dimensions[21].height = 22
    f1_rows = [
        ("Golden Time-Varying PWE (1m)", fal["f1"]["golden"]),
        ("Cutoff Static AIPW (Drop <4m)", fal["f1"]["cutoff"]),
        ("Rigorous Static AIPW (All Matured)", fal["f1"]["rigorous"]),
        ("One-Step Drop (<3m Raw Contrast)", fal["f1"]["ofs"]),
        ("Direct Raw Static Contrast", fal["f1"]["direct"]),
        ("Over-Correction (Drop Unrestructured Early Cures)", fal["f1"]["over"]),
    ]
    for i, (nm, v) in enumerate(f1_rows, start=22):
        g_bg = PatternFill("solid", fgColor=GREEN_BG) if i == 22 else None
        g_fn = _font(9.5, bold=(i == 22), color=GREEN_FG if i == 22 else "111827")
        _style_merged(ws2, i, 1, 3, nm, g_fn, fill=g_bg, align=Alignment(horizontal="left", vertical="center"))
        cv = ws2.cell(row=i, column=4, value=v)
        cv.font, cv.number_format, cv.alignment, cv.border = g_fn, "0.000", Alignment(horizontal="right"), BOX_BORDER
        cr = ws2.cell(row=i, column=5, value=f"=D{i}/$D$22")
        cr.font, cr.number_format, cr.alignment, cr.border = g_fn, '0.00"x"', Alignment(horizontal="right"), BOX_BORDER
        if g_bg:
            cv.fill = g_bg
            cr.fill = g_bg
        ws2.row_dimensions[i].height = 19

    ws2.freeze_panes = "C6"
    _set_widths(ws2, [12, 28, 14, 14, 14, 14, 15, 16, 14, 15, 14, 14, 15])

    # ==========================================================================
    # SHEET 3: Step2_Plan_Yield
    # ==========================================================================
    ws3 = wb.create_sheet("Step2_Plan_Yield")
    _setup_sheet(
        ws3,
        "Independent Step 2: 2027 Active Payment-Plan Realizable Collection Yield",
        "Sources: arrangement_origination_register_2021_2026.csv (15,000 plans) + active_arrangement_payments_2024_2026.csv (108,386 deduplicated monthly receipts)",
    )
    hdr3 = [
        "Region", "Jurisdiction", "Golden Yield (%)", "Band Low (%)", "Band High (%)",
        "Weibull Shape k", "Weibull Scale (m)", "Unmatured Plans", "Naturally Matured",
        "Active Dec-2026", "Unmatured Survival (%)", "Raw Active / All (%)",
        "Zero-Breakage Yield (%)", "Zero-Breakage Bias (pp)",
    ]
    _write_header_row(ws3, 5, hdr3)
    for idx, rc in enumerate(order):
        r = 6 + idx
        rec = regs[rc]
        p2 = fp["s2"][rc]
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            rc, rec["jurisdiction_name"], rec["s2_yield_pct"], rec["s2_band"][0], rec["s2_band"][1],
            p2["weibull_k"], p2["weibull_lam_m"], p2["unmatured_n"], p2["matured_n"],
            p2["active_dec26_n"], p2["unmatured_survival_pct"], p2["raw_active_over_all_pct"],
            rec["hist_zero_break_s2_yield_pct"], f"=M{r}-C{r}",
        ]
        fmts = ["@", "@", "0.00", "0.00", "0.00", "0.000", "0.00", "#,##0", "#,##0", "#,##0", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00"]
        for c_i, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws3.cell(row=r, column=c_i, value=v)
            c.fill = fill
            c.border = BOX_BORDER
            c.font = _font(9.5, bold=(c_i in (1, 3)))
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if c_i == 1 else ("left" if c_i == 2 else "right"))
        ws3.row_dimensions[r].height = 20

    ws3["A14"] = "F2 Out-of-Time Falsification (Held-Out Even-Month Unmatured Originations Across 4 Age Bins)"
    ws3["A14"].font = _font(10.5, bold=True, color=NAVY)
    _style_merged(ws3, 15, 1, 3, "Estimator", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    _style_merged(ws3, 15, 4, 5, "F2 Age-Bin Survival MAE (pp)", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    ws3.cell(row=15, column=6, value="Ratio vs Golden").fill = slate_fill
    ws3.cell(row=15, column=6).font = _font(9.5, bold=True, color="FFFFFF")
    ws3.cell(row=15, column=6).alignment = Alignment(horizontal="center", vertical="center")
    ws3.cell(row=15, column=6).border = BOX_BORDER
    ws3.row_dimensions[15].height = 22
    f2_rows = [
        ("Golden Regional Tier-Specific Weibull Current-Status", fal["f2"]["golden"]),
        ("Cutoff Pooled National Breakage Curve", fal["f2"]["cutoff"]),
        ("Rigorous Zero-Breakage Live-Tape Curve", fal["f2"]["rigorous"]),
        ("Direct Live-Tape Raw Mean", fal["f2"]["direct"]),
        ("One-Step Raw Active / All Originated (Includes Matured)", fal["f2"]["ofs"]),
        ("Over-Correction Accelerated Raw Active / All", fal["f2"]["over"]),
    ]
    for i, (nm, v) in enumerate(f2_rows, start=16):
        g_bg = PatternFill("solid", fgColor=GREEN_BG) if i == 16 else None
        g_fn = _font(9.5, bold=(i == 16), color=GREEN_FG if i == 16 else "111827")
        _style_merged(ws3, i, 1, 3, nm, g_fn, fill=g_bg, align=Alignment(horizontal="left", vertical="center"))
        _style_merged(ws3, i, 4, 5, v, g_fn, fill=g_bg, align=Alignment(horizontal="right", vertical="center"), num_fmt="0.000")
        cr = ws3.cell(row=i, column=6, value=f"=D{i}/$D$16")
        cr.font, cr.number_format, cr.alignment, cr.border = g_fn, '0.00"x"', Alignment(horizontal="right"), BOX_BORDER
        if g_bg:
            cr.fill = g_bg
        ws3.row_dimensions[i].height = 19

    ws3.freeze_panes = "C6"
    _set_widths(ws3, [12, 28, 14, 13, 13, 14, 15, 14, 15, 14, 16, 15, 16, 16])

    # ==========================================================================
    # SHEET 4: Step3_Enforcement_Cost
    # ==========================================================================
    ws4 = wb.create_sheet("Step3_Enforcement_Cost")
    _setup_sheet(
        ws4,
        "Independent Step 3: 2027 Direct Judicial & Bailiff Enforcement Cost Rate",
        "Sources: judicial_enforcement_costs_2021_2026.csv (21,600 cases), regional_court_registry_log_2021_2026.csv (54 notices), target_2027_enforcement_roster.csv (3,600 cases)",
    )
    hdr4 = [
        "Region", "Jurisdiction", "Golden Cost (%)", "Band Low (%)", "Band High (%)",
        "Reform Effective Date", "Fitted Post-Reform Multiplier", "Raw 2021-2026 Closed (%)",
        "Pooled Gamma GLM (%)", "2026 Closed-Year (%)", "Unstratified Post-Reform (%)", "Pooled GLM Bias (pp)",
    ]
    _write_header_row(ws4, 5, hdr4)
    for idx, rc in enumerate(order):
        r = 6 + idx
        rec = regs[rc]
        fill = PatternFill("solid", fgColor=ZEBRA if idx % 2 else "FFFFFF")
        vals = [
            rc, rec["jurisdiction_name"], rec["s3_cost_pct"], rec["s3_band"][0], rec["s3_band"][1],
            rec["reform_date"], fp["s3"]["post_multipliers"][rc], rec["hist_raw_s3_cost_pct"],
            rec["hist_pooled_glm_s3_cost_pct"], rt["ofs_S3"]["s3"][rc], rt["cutoff_s3_only"]["s3"][rc], f"=I{r}-C{r}",
        ]
        fmts = ["@", "@", "0.00", "0.00", "0.00", "@", '0.000"x"', "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00;0.00"]
        for c_i, (v, nf) in enumerate(zip(vals, fmts), start=1):
            c = ws4.cell(row=r, column=c_i, value=v)
            c.fill = fill
            c.border = BOX_BORDER
            c.font = _font(9.5, bold=(c_i in (1, 3)))
            c.number_format = nf
            c.alignment = Alignment(horizontal="center" if c_i in (1, 6) else ("left" if c_i == 2 else "right"))
        ws4.row_dimensions[r].height = 20

    ws4["A14"] = "Raw Closed Cost Rate (%) by Filing Year (Censoring & Opposite-Sign Camouflage)"
    ws4["A14"].font = _font(10.5, bold=True, color=NAVY)
    _write_header_row(ws4, 15, ["Filing Year", "National Closed (%)", "NANT-PDL Closed (%)", "TOUL-OCC Closed (%)"], bg=SLATE)
    for i, yr in enumerate(range(2021, 2027), start=16):
        ws4.cell(row=i, column=1, value=yr).alignment = Alignment(horizontal="center")
        ws4.cell(row=i, column=1).border = BOX_BORDER
        for c_i, key in [(2, "nat_by_fy"), (3, "nant_by_fy"), (4, "toul_by_fy")]:
            c = ws4.cell(row=i, column=c_i, value=fp["s3"][key][str(yr)])
            c.number_format = "0.00"
            c.alignment = Alignment(horizontal="right")
            c.border = BOX_BORDER
        ws4.row_dimensions[i].height = 19

    # F3 Diagnostic using wide merged cols F:H (width ~50) for Estimator, I for MAE, J for Ratio
    ws4["F14"] = "F3 Out-of-Time Falsification (Held-Out 2026 Closed Filings by Region x Case Type)"
    ws4["F14"].font = _font(10.5, bold=True, color=NAVY)
    _style_merged(ws4, 15, 6, 8, "Estimator", _font(9.5, bold=True, color="FFFFFF"), slate_fill, Alignment(horizontal="center", vertical="center"))
    for c_i, h in [(9, "F3 MAE (pp)"), (10, "Ratio vs Golden")]:
        cell = ws4.cell(row=15, column=c_i, value=h)
        cell.fill = slate_fill
        cell.font = _font(9.5, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BOX_BORDER
    f3_rows = [
        ("Golden Post-Reform Stratified Gamma GLM", fal["f3"]["golden"]),
        ("Rigorous Pooled 2021-2026 Gamma GLM + Year FE", fal["f3"]["rigorous"]),
        ("Direct Raw 2021-2026 Closed Mean", fal["f3"]["direct"]),
        ("One-Step 2026 Closed-Year Mean", fal["f3"]["ofs"]),
        ("Cutoff Unstratified Post-Reform Closed Mean", fal["f3"]["cutoff"]),
        ("Over-Correction Contested-Court Ceiling", fal["f3"]["over"]),
    ]
    for i, (nm, v) in enumerate(f3_rows, start=16):
        g_bg = PatternFill("solid", fgColor=GREEN_BG) if i == 16 else None
        g_fn = _font(9.5, bold=(i == 16), color=GREEN_FG if i == 16 else "111827")
        _style_merged(ws4, i, 6, 8, nm, g_fn, fill=g_bg, align=Alignment(horizontal="left", vertical="center"))
        cv = ws4.cell(row=i, column=9, value=v)
        cv.font, cv.number_format, cv.alignment, cv.border = g_fn, "0.000", Alignment(horizontal="right"), BOX_BORDER
        cr = ws4.cell(row=i, column=10, value=f"=I{i}/$I$16")
        cr.font, cr.number_format, cr.alignment, cr.border = g_fn, '0.00"x"', Alignment(horizontal="right"), BOX_BORDER
        if g_bg:
            cv.fill = g_bg
            cr.fill = g_bg

    ws4.freeze_panes = "C6"
    _set_widths(ws4, [12, 28, 14, 13, 13, 18, 16, 16, 16, 16, 17, 15])

    # ==========================================================================
    # SHEET 5: Sensitivity_and_Variants
    # ==========================================================================
    ws5 = wb.create_sheet("Sensitivity_and_Variants")
    _setup_sheet(
        ws5,
        "Defensible Estimator Family (43 Specifications) & Perturbation Stability",
        f"Full Cartesian cross-product: {cart['total_combos']:,} combinations (14 x 14 x 14), {cart['flips']} call flips, worst-case hurdle clearance EUR {cart['min_clearance_eur_m']:.3f}M",
    )
    hdr5 = ["Step", "Variant Specification", "Count", "Qualifying Regions", "Min Clearance (EUR M)"] + [f"{r} (EUR M)" for r in order]
    _write_header_row(ws5, 5, hdr5)
    row_i = 6
    for vn, vv in vr.items():
        fill = PatternFill("solid", fgColor=ZEBRA if row_i % 2 else "FFFFFF")
        vals = [vv["step"], vn, vv["count"], ", ".join(vv["qualifying"]), vv["min_clearance_eur_m"]] + [vv["surplus"][r] for r in order]
        for c_i, v in enumerate(vals, start=1):
            c = ws5.cell(row=row_i, column=c_i, value=v)
            c.fill = fill
            c.border = BOX_BORDER
            c.font = _font(9)
            if c_i in (1, 3):
                c.alignment = Alignment(horizontal="center")
            elif c_i in (2, 4):
                c.alignment = Alignment(horizontal="left")
            else:
                c.number_format = "+#,##0.000;(#,##0.000);0.000" if c_i >= 6 else "0.000"
                c.alignment = Alignment(horizontal="right")
        ws5.row_dimensions[row_i].height = 18
        row_i += 1

    # Perturbation block aligned directly under matching wide columns (B=Perturbation, C=Count, D=Qualifying, E=Clearance, F=Flipped?)
    p_start = row_i + 2
    ws5.cell(row=p_start, column=1, value="Single-Stream +/-10% Sensitivity Perturbations").font = _font(10.5, bold=True, color=NAVY)
    _write_header_row(ws5, p_start + 1, ["Scope", "Perturbation", "Count", "Qualifying Regions", "Min Clearance (EUR M)", "Flipped?"], bg=SLATE)
    for k_i, (pk, pv) in enumerate(fig["perturbations"].items(), start=p_start + 2):
        step_tag = pk.split("_")[0]
        for c_i, val, al, nf in [
            (1, step_tag, "center", "@"),
            (2, pk, "left", "@"),
            (3, pv["count"], "center", "0"),
            (4, ", ".join(pv["qualifying"]), "left", "@"),
            (5, pv["min_clearance_m"], "right", "0.000"),
            (6, "YES" if pv["flipped"] else "NO", "center", "@"),
        ]:
            c = ws5.cell(row=k_i, column=c_i, value=val)
            c.font = _font(9.5)
            c.alignment = Alignment(horizontal=al)
            c.number_format = nf
            c.border = BOX_BORDER
        ws5.row_dimensions[k_i].height = 19

    ws5.freeze_panes = "C6"
    _set_widths(ws5, [10, 28, 8, 30, 16, 13, 13, 13, 13, 13, 13])

    # ==========================================================================
    # SHEET 6: Routes_and_Independence
    # ==========================================================================
    ws6 = wb.create_sheet("Routes_and_Independence")
    _setup_sheet(
        ws6,
        "Shortcut Routes & Step-Drop Independence Lattice",
        "Shows why omitting any single analytical adjustment flips the conversion decision across regions.",
    )
    hdr6 = ["Route / Lattice Key", "Count", "Qualifying Set (Capped at 3)"] + [f"{r} (EUR M)" for r in order]
    _write_header_row(ws6, 5, hdr6)
    route_display = [
        ("Golden (All 3 Steps Adjusted)", len(qual), qual, {r: regs[r]["net_surplus_eur_m"] for r in order}),
        ("Rigorous Standard (Static AIPW + Zero Breakage + Pooled GLM)", rt["rigorous"]["count"], rt["rigorous"]["qualifying"], rt["rigorous"]["surplus"]),
        ("Direct Raw (Raw Averages Across All 3 Archives)", rt["direct"]["count"], rt["direct"]["qualifying"], rt["direct"]["surplus"]),
        ("Cutoff Combined (Drop <4m + Pooled Breakage + Unstratified Post)", rt["cutoff"]["count"], rt["cutoff"]["qualifying"], rt["cutoff"]["surplus"]),
        ("Hedge 70/30 Blend (70% Raw + 30% Golden)", rt["hedge"]["count"], rt["hedge"]["qualifying"], rt["hedge"]["surplus"]),
        ("Generous Over-Correction (All 3 Over-Corrected)", rt["generous"]["count"], rt["generous"]["qualifying"], rt["generous"]["surplus"]),
        ("One-Step Shortcut S1 Only (Drop <3m Raw)", rt["ofs_S1"]["count"], rt["ofs_S1"]["qualifying"], rt["ofs_S1"]["surplus"]),
        ("One-Step Shortcut S2 Only (Raw Active / All Originated)", rt["ofs_S2"]["count"], rt["ofs_S2"]["qualifying"], rt["ofs_S2"]["surplus"]),
        ("One-Step Shortcut S3 Only (2026 Closed-Year Mean)", rt["ofs_S3"]["count"], rt["ofs_S3"]["qualifying"], rt["ofs_S3"]["surplus"]),
        ("Lattice Drop S1 Alone (Step 1 Hurried)", lat["S1"]["count"], lat["S1"]["qualifying"], lat["S1"]["surplus"]),
        ("Lattice Drop S2 Alone (Step 2 Hurried)", lat["S2"]["count"], lat["S2"]["qualifying"], lat["S2"]["surplus"]),
        ("Lattice Drop S3 Alone (Step 3 Hurried)", lat["S3"]["count"], lat["S3"]["qualifying"], lat["S3"]["surplus"]),
        ("Lattice Drop S1 + S2 (Only Step 3 Fixed)", lat["S1+S2"]["count"], lat["S1+S2"]["qualifying"], lat["S1+S2"]["surplus"]),
        ("Lattice Drop S1 + S3 (Only Step 2 Fixed)", lat["S1+S3"]["count"], lat["S1+S3"]["qualifying"], lat["S1+S3"]["surplus"]),
        ("Lattice Drop S2 + S3 (Only Step 1 Fixed)", lat["S2+S3"]["count"], lat["S2+S3"]["qualifying"], lat["S2+S3"]["surplus"]),
    ]
    for i, (lbl, cnt, qset, smap) in enumerate(route_display, start=6):
        is_gold = (i == 6)
        fill = PatternFill("solid", fgColor=GREEN_BG if is_gold else (ZEBRA if i % 2 else "FFFFFF"))
        vals = [lbl, cnt, ", ".join(qset) if qset else "NONE"] + [smap[r] for r in order]
        for c_i, v in enumerate(vals, start=1):
            c = ws6.cell(row=i, column=c_i, value=v)
            c.fill = fill
            c.border = BOX_BORDER
            c.font = _font(9.2, bold=is_gold, color=GREEN_FG if is_gold else "111827")
            if c_i == 2:
                c.alignment = Alignment(horizontal="center")
            elif c_i in (1, 3):
                c.alignment = Alignment(horizontal="left")
            else:
                c.number_format = "+#,##0.000;(#,##0.000);0.000"
                c.alignment = Alignment(horizontal="right")
        ws6.row_dimensions[i].height = 19

    # Helper comparison table placed in wide cols A (Region), C (Golden EUR M), D (Rigorous Standard EUR M) -> zero clipping!
    ws6["A23"] = "Region"
    ws6["C23"] = "Golden (EUR M)"
    ws6["D23"] = "Rigorous Standard (EUR M)"
    for c_i in (1, 3, 4):
        cell = ws6.cell(row=23, column=c_i)
        cell.font = _font(9.2, bold=True, color="FFFFFF")
        cell.fill = slate_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BOX_BORDER
    ws6.row_dimensions[23].height = 24
    for idx, rc in enumerate(order):
        rr = 24 + idx
        col_let = get_column_letter(4 + idx)
        ca = ws6.cell(row=rr, column=1, value=rc)
        ca.font, ca.border, ca.alignment = _font(9.2, bold=True), BOX_BORDER, Alignment(horizontal="left")
        cg = ws6.cell(row=rr, column=3, value=f"={col_let}6")
        cg.font, cg.number_format, cg.border, cg.alignment = _font(9.2), "+#,##0.000;(#,##0.000);0.000", BOX_BORDER, Alignment(horizontal="right")
        cr = ws6.cell(row=rr, column=4, value=f"={col_let}7")
        cr.font, cr.number_format, cr.border, cr.alignment = _font(9.2), "+#,##0.000;(#,##0.000);0.000", BOX_BORDER, Alignment(horizontal="right")
        ws6.row_dimensions[rr].height = 19

    chart2 = BarChart()
    chart2.type = "col"
    chart2.style = 10
    chart2.title = "Regional Net Conversion Surplus: Golden vs Rigorous Standard (EUR M)"
    chart2.y_axis.title = "Net Conversion Surplus (EUR M)"
    chart2.x_axis.tickLblPos = "low"
    data_ref2 = Reference(ws6, min_col=3, max_col=4, min_row=23, max_row=29)
    cats_ref2 = Reference(ws6, min_col=1, min_row=24, max_row=29)
    chart2.add_data(data_ref2, titles_from_data=True)
    chart2.set_categories(cats_ref2)
    chart2.width = 19.5
    chart2.height = 10.0
    ws6.add_chart(chart2, "F23")

    ws6.freeze_panes = "D6"
    _set_widths(ws6, [54, 8, 30, 18, 14, 14, 14, 14, 14])

    # ==========================================================================
    # SHEET 7: Scope_and_Notes
    # ==========================================================================
    ws7 = wb.create_sheet("Scope_and_Notes")
    _setup_sheet(
        ws7,
        "Data Reconciliation Controls, Governance Scope, and Exclusions",
        "Audit trail reconciling raw operational extracts under target/ to modeled populations.",
    )
    _write_header_row(ws7, 5, ["Control Item", "Value", "Source / Authority"])
    note_rows = [
        ("Valuation As-Of Date", "2026-12-31 (CET)", "Charter VCR-MC-2027 Sec 1.1", 22),
        ("Annual Net Surplus Hurdle & Capacity Cap", "EUR 1.80M inclusive; max 3 regions", "Charter VCR-MC-2027 Sec 1.1", 22),
        ("Eligible Mandate Schedule Rows", f"{ctrl['active_regions']} BINDING_2027 rows ({ctrl['drafts_dropped']} DRAFT_2026 excluded)", "mandate_conversion_schedule_2027.xlsx", 22),
        ("Archive 1 Workout Outcomes (Deduplicated)", f"{ctrl['s1_clean_rows']:,} unique accounts ({ctrl['s1_dups_dropped']:,} duplicates removed; {ctrl['s1_legacy_mapped']:,} legacy VCR-R* mapped)", "sme_workout_outcomes_2021_2026.csv", 26),
        ("Archive 1 Committee Dockets", f"{ctrl['s1_dockets_approved']:,} APPROVED matched 1-to-1; {ctrl['s1_dockets_nonapproved']:,} REJECTED/WITHDRAWN excluded; {ctrl['s1_dockets_dups']:,} duplicates removed", "restructuring_committee_dockets_2021_2026.csv", 32),
        ("Archive 2 Permanent Origination Register", f"{ctrl['s2_orig_clean']:,} unique plans ({ctrl['s2_orig_dups']:,} duplicates removed; {ctrl['s2_unmatured']:,} unmatured, {ctrl['s2_matured']:,} naturally matured)", "arrangement_origination_register_2021_2026.csv", 26),
        ("Archive 2 Active Dec-2026 Payment Tape", f"{ctrl['s2_pay_clean']:,} monthly receipts across {ctrl['s2_active_dec26']:,} active plans ({ctrl['s2_pay_dups']:,} duplicates removed)", "active_arrangement_payments_2024_2026.csv", 26),
        ("Archive 3 Judicial Enforcement Ledger", f"{ctrl['s3_clean_rows']:,} unique cases ({ctrl['s3_dups_dropped']:,} duplicates removed; {ctrl['s3_closed']:,} CLOSED, {ctrl['s3_open']:,} IN_LITIGATION)", "judicial_enforcement_costs_2021_2026.csv", 26),
        ("Archive 3 Tribunal Registry & 2027 Roster", f"{ctrl['s3_registry_notices']} tribunal notices (6 late-2025 tariff circulars); {ctrl['s3_target_cases']:,} target 2027 cases", "regional_court_registry_log_2021_2026.csv; target_2027_enforcement_roster.csv", 32),
        ("Excluded Out-of-Scope Corporate & Context Files", "paris_headquarters_it_licensing_budget_2027.xlsx; france_banque_sme_insolvency_index_2019_2026.csv; external_dca_call_center_sla_2024_2026.csv", "Charter VCR-MC-2027 Sec 1.3", 46),
        ("Rounding Convention", "Rates displayed to 2 decimals; EUR M surpluses to 3 decimals; live formulas compute from full precision", "Valois Commercial Risk Reporting standard", 30),
    ]
    for i, (k, v, s, rh) in enumerate(note_rows, start=6):
        fill = PatternFill("solid", fgColor=ZEBRA if i % 2 else "FFFFFF")
        for c_i, val in enumerate((k, v, s), start=1):
            c = ws7.cell(row=i, column=c_i, value=val)
            c.fill = fill
            c.border = BOX_BORDER
            c.font = _font(9.5, bold=(c_i == 1))
            c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws7.row_dimensions[i].height = rh

    ws7.freeze_panes = "A6"
    _set_widths(ws7, [40, 76, 48])

    out_xlsx = os.path.join(GOLDEN_DIR, XLSX_NAME)
    wb.save(out_xlsx)
    return out_xlsx


def _write_csv_schedule(fig):
    order = fig["ranked_regions"]
    regs = fig["regions"]
    out_csv = os.path.join(GOLDEN_DIR, CSV_NAME)
    fieldnames = [
        "rank",
        "mandate_id",
        "region_code",
        "jurisdiction_name",
        "conversion_call",
        "restructuring_lift_pp",
        "restructuring_lift_band_low_pp",
        "restructuring_lift_band_high_pp",
        "active_plan_yield_pct",
        "active_plan_yield_band_low_pct",
        "active_plan_yield_band_high_pct",
        "dca_benchmark_yield_pct",
        "enforcement_cost_rate_pct",
        "enforcement_cost_band_low_pct",
        "enforcement_cost_band_high_pct",
        "net_conversion_surplus_eur_m",
        "margin_vs_hurdle_eur_m",
    ]
    rows = []
    for rc in order:
        rec = regs[rc]
        rows.append({
            "rank": rec["rank"],
            "mandate_id": rec["mandate_id"],
            "region_code": rc,
            "jurisdiction_name": rec["jurisdiction_name"],
            "conversion_call": rec["conversion_call"],
            "restructuring_lift_pp": f"{rec['s1_lift_pp']:.2f}",
            "restructuring_lift_band_low_pp": f"{rec['s1_band'][0]:.2f}",
            "restructuring_lift_band_high_pp": f"{rec['s1_band'][1]:.2f}",
            "active_plan_yield_pct": f"{rec['s2_yield_pct']:.2f}",
            "active_plan_yield_band_low_pct": f"{rec['s2_band'][0]:.2f}",
            "active_plan_yield_band_high_pct": f"{rec['s2_band'][1]:.2f}",
            "dca_benchmark_yield_pct": f"{rec['dca_bench_pct']:.2f}",
            "enforcement_cost_rate_pct": f"{rec['s3_cost_pct']:.2f}",
            "enforcement_cost_band_low_pct": f"{rec['s3_band'][0]:.2f}",
            "enforcement_cost_band_high_pct": f"{rec['s3_band'][1]:.2f}",
            "net_conversion_surplus_eur_m": f"{rec['net_surplus_eur_m']:.3f}",
            "margin_vs_hurdle_eur_m": f"{rec['margin_vs_hurdle_eur_m']:.3f}",
        })
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return out_csv


def build_golden():
    if os.path.exists(GOLDEN_DIR):
        shutil.rmtree(GOLDEN_DIR)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))

    out_xlsx = _write_xlsx(fig)
    _write_csv_schedule(fig)

    postprocess.normalize_ooxml(
        out_xlsx,
        creator="Sylvie Morin",
        last_by="Louis Guilbert",
        created="2027-01-04T09:18:00Z",
        modified="2027-01-05T14:24:18Z",
        excel=True,
        company=ORG,
    )
    postprocess.own_mtimes(GOLDEN_DIR, {
        CSV_NAME: dt.datetime(2027, 1, 5, 16, 12, 44, tzinfo=PARIS),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Paris")
    print(f"Built {XLSX_NAME} and {CSV_NAME} in {GOLDEN_DIR} and zipped {GOLDEN_ZIP}.")


if __name__ == "__main__":
    build_golden()
