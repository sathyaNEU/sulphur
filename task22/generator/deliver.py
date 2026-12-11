#!/usr/bin/env python3
"""task22/generator/deliver.py (Architecture 6): Build both golden deliverables in task22/golden/
strictly from task22/generator/figures.json:
  1. commercial_loss_cover_2027.csv          (one row per supply district, tender format)
  2. sjd_2027_commercial_loss_cover.xlsx     (live Excel formulas, Adriatic navy palette,
                                              embedded stacked bar chart, shared strings,
                                              normalized via postprocess.py)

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

DIST = WD.DIST

# Adriatic maritime navy and slate palette (golden-realism compliant, zero stock openpyxl blue)
NAVY = "143652"
SLATE_SUB = "E3ECF2"
ZEBRA = "F6F9FB"
TOT_BG = "D7E4EE"
ACCENT_BG = "EBF5EF"
ACCENT_FG = "13533A"
WARN_BG = "FDF1E7"
WARN_FG = "8A3B12"
BORDER_C = "B9C7D1"
DARK_C = "1A242D"
MUTED_C = "4D606F"

F_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=DARK_C)
F_SUB = Font(name="Calibri", size=10, italic=True, color=MUTED_C)
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_DATA = Font(name="Calibri", size=10, color=DARK_C)
F_BOLD = Font(name="Calibri", size=10, bold=True, color=DARK_C)
F_GOOD = Font(name="Calibri", size=10, bold=True, color=ACCENT_FG)
F_WARN = Font(name="Calibri", size=10, bold=True, color=WARN_FG)
F_NOTE = Font(name="Calibri", size=9.5, color=MUTED_C)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUB = PatternFill("solid", fgColor=SLATE_SUB)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_TOT = PatternFill("solid", fgColor=TOT_BG)
FILL_GOOD = PatternFill("solid", fgColor=ACCENT_BG)
FILL_WARN = PatternFill("solid", fgColor=WARN_BG)

THIN_SIDE = Side(style="thin", color=BORDER_C)
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_BOT = Side(style="double", color=NAVY)

B_CELL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
B_HDR = Border(left=THIN_SIDE, right=THIN_SIDE, top=MED_NAVY, bottom=MED_NAVY)
B_TOT = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=DOUBLE_BOT)

AL_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
AL_RIGHT = Alignment(horizontal="right", vertical="center")
AL_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def call_sentence(fig):
    D = fig["districts"]
    parts = ", ".join(f"{d} {D[d]['lots']}" for d in DIST)
    ref = fig["routes"]["reflex"]
    ref_parts = ", ".join(str(ref["lots"][d]) for d in DIST)
    return (
        f"Buy {fig['total_lots']} half-megawatt 2027 baseload lots ({fig['total_mw']:.1f} MW) for "
        f"Sjeverojadranska Distribucija d.o.o. commercial-loss cover ({parts}), rejecting both the "
        f"{ref['total_lots']} lots ({ref_parts}) implied by carrying 2026 recorded levels flat and the "
        f"{fig['routes']['rigorous']['total_lots']} lots implied by standard unadjusted fits."
    )


def setup_sheet(ws, title, subtitle, freeze="A7"):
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
    ws.row_dimensions[2].height = 19
    if freeze:
        ws.freeze_panes = freeze


def style_header_row(ws, row_idx, headers):
    ws.row_dimensions[row_idx].height = 28
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=row_idx, column=ci, value=h)
        c.font = F_HDR
        c.fill = FILL_HDR
        c.border = B_HDR
        c.alignment = AL_CENTER


def set_widths(ws, widths):
    for ci, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def write_table(ws, start_row, headers, rows, fmts=None, aligns=None, total_last=False):
    style_header_row(ws, start_row, headers)
    for r_off, row in enumerate(rows, 1):
        r_idx = start_row + r_off
        is_tot = total_last and (r_off == len(rows))
        ws.row_dimensions[r_idx].height = 20
        for ci, val in enumerate(row, 1):
            c = ws.cell(row=r_idx, column=ci, value=val)
            c.font = F_BOLD if is_tot else F_DATA
            c.border = B_TOT if is_tot else B_CELL
            if is_tot:
                c.fill = FILL_TOT
            elif r_off % 2 == 0:
                c.fill = FILL_ZEBRA
            if fmts and ci - 1 < len(fmts) and fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            if aligns and ci - 1 < len(aligns) and aligns[ci - 1]:
                c.alignment = aligns[ci - 1]
            else:
                c.alignment = AL_LEFT if ci == 1 else AL_RIGHT
    return start_row + len(rows) + 2


def write_golden_csv(fig, out_path):
    """One row per supply district carrying the three commercial-loss lines (GWh), the district
    total (GWh), and its whole 0.5 MW baseload lots, matching prompt.txt literally.
    """
    D = fig["districts"]
    headers = [
        "district",
        "no_contract_gwh",
        "watchlist_bypass_gwh",
        "lantern_excess_gwh",
        "total_commercial_loss_gwh",
        "baseload_lots",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        for d in DIST:
            rec = D[d]
            w.writerow([
                d,
                f"{rec['s1_golden']:.2f}",
                f"{rec['s2_golden']:.2f}",
                f"{rec['s3_golden']:.2f}",
                f"{rec['total_gwh']:.2f}",
                rec["lots"],
            ])


def build_workbook(fig, out_path):
    wb = Workbook()
    D = fig["districts"]
    C = fig["cleaning"]
    M = fig["models"]
    FAL = fig["falsification"]
    RT = fig["routes"]

    # -------------------------------------------------------------------------
    # Sheet 1: Lot_Allocation_2027 (opens on the call + live formula schedule + chart)
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Lot_Allocation_2027"
    setup_sheet(
        ws1,
        "Sjeverojadranska Distribucija d.o.o. - 2027 Commercial-Loss Cover Procurement",
        f"Loss Cover Procedure LC-27  |  As-of Date: {fig['as_of']}  |  Procurement Lot: 0.5 MW x 8,760 h = 4.38 GWh",
        freeze="A9",
    )
    ws1.merge_cells("A4:J4")
    ws1["A4"] = call_sentence(fig)
    ws1["A4"].font = F_CALL
    ws1["A4"].fill = FILL_GOOD
    ws1["A4"].alignment = AL_LEFT
    ws1.row_dimensions[4].height = 34

    # Parameters block (rows 6-7) referenced by live formulas
    ws1["A6"] = "Lot Size (MW)"
    ws1["B6"] = 0.5
    ws1["B6"].number_format = "0.0"
    ws1["C6"] = "Hours in 2027"
    ws1["D6"] = 8760
    ws1["D6"].number_format = "#,##0"
    ws1["E6"] = "Lot Energy (GWh)"
    ws1["F6"] = "=B6*D6/1000"
    ws1["F6"].number_format = "0.00"
    for col in ("A", "C", "E"):
        ws1[f"{col}6"].font = F_BOLD
        ws1[f"{col}6"].fill = FILL_SUB
    for col in ("B", "D", "F"):
        ws1[f"{col}6"].font = F_BOLD
        ws1[f"{col}6"].alignment = AL_RIGHT
    ws1.row_dimensions[6].height = 20

    hdr1 = [
        "Supply District",
        "Line 1: No-Contract (GWh)",
        "Line 2: Watch-List Bypass (GWh)",
        "Line 3: Lantern Excess (GWh)",
        "Expected 2027 Total (GWh)",
        "2027 Baseload Lots (0.5 MW)",
        "Contracted Power (MW)",
        "Contracted Energy (GWh)",
        "Distance to Nearest Lot Line (GWh)",
        "Family Spread (GWh)",
    ]
    style_header_row(ws1, 8, hdr1)
    for idx, d in enumerate(DIST):
        r = 9 + idx
        rec = D[d]
        ws1.row_dimensions[r].height = 21
        vals = [
            d,
            rec["s1_golden_3dp"],
            rec["s2_golden_3dp"],
            rec["s3_golden_3dp"],
            f"=SUM(B{r}:D{r})",
            f"=INT(E{r}/$F$6)",
            f"=F{r}*$B$6",
            f"=F{r}*$F$6",
            f"=MIN(MOD(E{r},$F$6),$F$6-MOD(E{r},$F$6))",
            rec["spread_gwh"],
        ]
        fmts = [None, "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0", "0.0", "#,##0.00", "0.00", "0.00"]
        for ci, val in enumerate(vals, 1):
            c = ws1.cell(row=r, column=ci, value=val)
            c.font = F_GOOD if ci == 6 else F_DATA
            c.border = B_CELL
            if ci == 6:
                c.fill = FILL_GOOD
            elif idx % 2 == 1:
                c.fill = FILL_ZEBRA
            if fmts[ci - 1]:
                c.number_format = fmts[ci - 1]
            c.alignment = AL_LEFT if ci == 1 else (AL_CENTER if ci == 6 else AL_RIGHT)

    # Total row (row 15)
    r_tot = 15
    ws1.row_dimensions[r_tot].height = 22
    tot_vals = [
        "SJD Total",
        "=SUM(B9:B14)",
        "=SUM(C9:C14)",
        "=SUM(D9:D14)",
        "=SUM(E9:E14)",
        "=SUM(F9:F14)",
        "=SUM(G9:G14)",
        "=SUM(H9:H14)",
        "=MIN(I9:I14)",
        "=MAX(J9:J14)",
    ]
    tot_fmts = [None, "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0", "0.0", "#,##0.00", "0.00", "0.00"]
    for ci, val in enumerate(tot_vals, 1):
        c = ws1.cell(row=r_tot, column=ci, value=val)
        c.font = F_BOLD
        c.fill = FILL_TOT
        c.border = B_TOT
        if tot_fmts[ci - 1]:
            c.number_format = tot_fmts[ci - 1]
        c.alignment = AL_LEFT if ci == 1 else (AL_CENTER if ci == 6 else AL_RIGHT)

    ws1["A17"] = (
        "Note: District totals and whole 4.38 GWh baseload lots are computed from unrounded GWh line "
        "estimates (displayed to 2 decimals; individual rounded lines may differ from displayed sums by "
        "0.01 GWh). Across all 1,728 valid modeling combinations (12 x 12 x 12) and the SF16 day-by-day "
        f"burn-hour check, 0 districts flip lot counts (worst Cartesian margin {fig['worst_cartesian_margin_gwh']:.2f} "
        f"GWh on {fig['worst_cartesian_dist']})."
    )
    ws1["A17"].font = F_NOTE
    ws1.merge_cells("A17:J17")
    ws1["A17"].alignment = AL_LEFT
    ws1.row_dimensions[17].height = 28

    # Stacked bar chart of the three lines by district
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.overlap = 100
    chart.title = "Expected 2027 Commercial Loss by Supply District and Line (GWh)"
    chart.y_axis.title = "Expected 2027 Loss (GWh)"
    chart.x_axis.title = "Supply District"
    chart.style = 10
    data_ref = Reference(ws1, min_col=2, max_col=4, min_row=8, max_row=14)
    cats_ref = Reference(ws1, min_col=1, min_row=9, max_row=14)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 21
    chart.height = 11
    ws1.add_chart(chart, "A19")
    set_widths(ws1, [16, 16, 18, 16, 16, 15, 14, 15, 18, 14])

    # -------------------------------------------------------------------------
    # Sheet 2: Line1_No_Contract
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Line1_No_Contract")
    setup_sheet(
        ws2,
        "Independent Step 1: 2027 No-Contract Supply Energy (GWh)",
        "Censored sign-up survival under withdrawn disconnection round + 2027 stock/flow replay (LC-27 Section 3)",
        freeze="A6",
    )
    ws2["A4"] = (
        f"Billing register conformance: {C['spells_raw_rows']:,} raw rows -> {C['spells_legacy_remapped']:,} legacy IDs "
        f"bridged ({C['crosswalk_pairs']:,} crosswalk pairs), {C['spells_admin_reopen_dropped']:,} admin_reopen rows excluded, "
        f"{C['spells_dups_snapshots_dropped']:,} re-export/migration duplicates collapsed -> {C['spells_clean_rows']:,} clean spells "
        f"({C['spells_sign_up']:,} sign-ups, {C['spells_round_disc']:,} round disconnections, {C['spells_open_total']:,} open on 1 Jan 2027)."
    )
    ws2["A4"].font = F_NOTE
    ws2.merge_cells("A4:K4")
    ws2["A4"].alignment = AL_LEFT
    ws2.row_dimensions[4].height = 26

    rows_l1 = []
    for d in DIST:
        rec = D[d]
        rows_l1.append([
            d, rec["s1_open_spells"], rec["s1_share_round_pct"] / 100.0,
            rec["s1_golden"], rec["s1_band"][0], rec["s1_band"][1],
            rec["s1_hurried"], rec["s1_rigorous"], rec["s1_cutoff"], rec["s1_onefact"], rec["s1_over"],
        ])
    rows_l1.append([
        "SJD Total",
        sum(D[d]["s1_open_spells"] for d in DIST),
        None,
        fig["total_s1_gwh"],
        None, None,
        round(sum(D[d]["s1_hurried"] for d in DIST), 2),
        round(sum(D[d]["s1_rigorous"] for d in DIST), 2),
        round(sum(D[d]["s1_cutoff"] for d in DIST), 2),
        round(sum(D[d]["s1_onefact"] for d in DIST), 2),
        round(sum(D[d]["s1_over"] for d in DIST), 2),
    ])
    nxt = write_table(
        ws2, 6,
        ["District", "Open 1 Jan 2027", "Round Exit Share", "Golden (GWh)", "Band Low", "Band High",
         "Hurried 2026 Flat", "Any-Exit Rigorous", "Round Rows Dropped", "Stationary Mean (OFS)", "Whole Stock (Over)"],
        rows_l1,
        fmts=[None, "#,##0", "0.0%", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00"],
        total_last=True,
    )

    ws2.cell(row=nxt, column=1, value="Fitted Daily Consumption Rates by Premise Class and Calendar Month (kWh/day)").font = F_SEC
    m_hdr = ["Premise Class", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Annual Mean"]
    m_rows = []
    for cls in WD.PREMISE_CLASSES:
        vals = M["line_a_daily_kwh_by_class_month"][cls]
        m_rows.append([cls] + vals + [M["line_a_daily_kwh_annual_mean"][cls]])
    write_table(
        ws2, nxt + 1, m_hdr, m_rows,
        fmts=[None] + ["0.00"] * 13,
    )
    set_widths(ws2, [15, 14, 14, 13, 11, 11, 15, 15, 16, 17, 15, 9, 9, 13])

    # -------------------------------------------------------------------------
    # Sheet 3: Line2_Watch_List
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Line2_Watch_List")
    setup_sheet(
        ws3,
        "Independent Step 2: 2027 Watch-List Bypass Energy (GWh)",
        "Pooled score-and-visit-history logit GLM + 2027 queue replay under 24-month rest rule (LC-27 Section 4, Order NN-2024/118)",
        freeze="A6",
    )
    ws3["A4"] = (
        f"Revenue assurance conformance: {C['ledger_raw_rows']:,} raw ledger rows -> {C['ledger_dups_dropped']:,} "
        f"duplicate re-exports dropped -> {C['ledger_clean_rows']:,} clean visits across {C['watchlist_rows']:,} "
        f"December 2026 watch-list supplies. Assessed annual bypass quantities (Order Article 6): 6.0 / 14.0 / 32.0 MWh."
    )
    ws3["A4"].font = F_NOTE
    ws3.merge_cells("A4:L4")
    ws3["A4"].alignment = AL_LEFT
    ws3.row_dimensions[4].height = 24

    rows_l2 = []
    for d in DIST:
        rec = D[d]
        rows_l2.append([
            d, rec["s2_list_size"], C["watchlist_never_visited_pct"][d] / 100.0,
            rec["s2_planned_2027_visits"], rec["s2_ledger_hit_rate_pct"] / 100.0,
            rec["s2_golden"], rec["s2_band"][0], rec["s2_band"][1],
            rec["s2_hurried"], rec["s2_rigorous"], rec["s2_onefact"], rec["s2_over"],
        ])
    rows_l2.append([
        "SJD Total",
        sum(D[d]["s2_list_size"] for d in DIST), None,
        sum(D[d]["s2_planned_2027_visits"] for d in DIST), None,
        fig["total_s2_gwh"], None, None,
        round(sum(D[d]["s2_hurried"] for d in DIST), 2),
        round(sum(D[d]["s2_rigorous"] for d in DIST), 2),
        round(sum(D[d]["s2_onefact"] for d in DIST), 2),
        round(sum(D[d]["s2_over"] for d in DIST), 2),
    ])
    nxt2 = write_table(
        ws3, 6,
        ["District", "Watch List N", "Never Visited %", "2027 Planned Visits", "Ledger Hit Rate",
         "Golden (GWh)", "Band Low", "Band High", "Hurried Rate x List", "Score+Dist No Hist",
         "Hist Only (OFS)", "Unvisited Only (Over)"],
        rows_l2,
        fmts=[None, "#,##0", "0.0%", "#,##0", "0.0%", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00"],
        total_last=True,
    )

    beta = M["line_b_glm_beta"]
    ws3.cell(row=nxt2, column=1, value="Pooled Logit GLM Coefficients (2024 to 2026 Inspection Ledger)").font = F_SEC
    write_table(
        ws3, nxt2 + 1,
        ["Term", "Fitted Log-Odds Coefficient", "Economic Interpretation"],
        [
            ["Intercept", beta["intercept"], "Baseline log-odds at risk score 0 for a never-visited supply"],
            ["Risk score (0 to 1)", beta["risk_score"], "Positive lift in bypass prevalence with watch-list score"],
            ["Prior outcome = cleared", beta["prior_cleared"], "Worked-over pool reduction after prior cleared inspection"],
            ["Prior outcome = bypass_confirmed", beta["prior_regularised"], "Post-regularisation reduction after prior confirmed bypass"],
        ],
        fmts=[None, "0.0000", None],
        aligns=[AL_LEFT, AL_RIGHT, AL_LEFT],
    )
    set_widths(ws3, [26, 15, 15, 16, 14, 13, 11, 11, 16, 16, 14, 16])

    # -------------------------------------------------------------------------
    # Sheet 4: Line3_Street_Lanterns
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Line3_Street_Lanterns")
    setup_sheet(
        ws4,
        "Independent Step 3: 2027 Street-Lantern Day-Burn Excess Energy (GWh)",
        "Joint photocell onset and burn-hour Weibull lamp-life MLE + per-lantern 2027 replay (LC-27 Section 5)",
        freeze="A6",
    )
    lc = M["line_c_fit"]
    ws4["A4"] = (
        f"Public lighting conformance: {C['visits_raw_rows']:,} raw rows -> {C['visits_cancelled_excluded']:,} cancelled, "
        f"{C['visits_test_excluded']:,} test, {C['visits_resync_dups_dropped']:,} handheld duplicates removed -> "
        f"{C['visits_clean_completed']:,} completed visits ({C['visits_closed_intervals']:,} closed intervals, "
        f"{C['visits_open_intervals']:,} open spells across {C['lantern_register_rows']:,} lanterns). "
        f"Joint Weibull burn-hour lamp life: shape {lc['lamp_weibull_shape']:.2f}, scale {lc['lamp_weibull_scale_hours']:,.1f} h "
        f"(lognormal rejected: delta log-likelihood {lc['ll_diff_vs_golden']['lognormal life']:,.1f}). "
        f"2027 expectation evaluated via exact daily renewal DP (empirical fault lag {C['fault_lag_mean_days']:.2f} d; verified against MC seed {WD.SEED}, stream 4, seeds 0 to 3)."
    )
    ws4["A4"].font = F_NOTE
    ws4.merge_cells("A4:L4")
    ws4["A4"].alignment = AL_LEFT
    ws4.row_dimensions[4].height = 36

    rows_l3 = []
    for d in DIST:
        rec = D[d]
        rows_l3.append([
            d, rec["s3_lanterns"], rec["s3_converted_routes"], rec["s3_mttf_years"],
            rec["s3_golden"], rec["s3_band"][0], rec["s3_band"][1],
            rec["s3_sf16_day_by_day"], rec["s3_hurried"], rec["s3_rigorous"], rec["s3_onefact"], rec["s3_noconv"],
        ])
    rows_l3.append([
        "SJD Total",
        sum(D[d]["s3_lanterns"] for d in DIST),
        sum(D[d]["s3_converted_routes"] for d in DIST),
        None,
        fig["total_s3_gwh"], None, None,
        round(sum(D[d]["s3_sf16_day_by_day"] for d in DIST), 2),
        round(sum(D[d]["s3_hurried"] for d in DIST), 2),
        round(sum(D[d]["s3_rigorous"] for d in DIST), 2),
        round(sum(D[d]["s3_onefact"] for d in DIST), 2),
        round(sum(D[d]["s3_noconv"] for d in DIST), 2),
    ])
    nxt3 = write_table(
        ws4, 6,
        ["District", "Lanterns", "2027 LED Routes", "Cell MTTF (yr)",
         "Golden (GWh)", "Band Low", "Band High", "SF16 Day-by-Day",
         "Hurried Half-Span", "Current-Status All", "Rounds Only (OFS)", "No LED Conv"],
        rows_l3,
        fmts=[None, "#,##0", "#,##0", "0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00", "#,##0.00"],
        total_last=True,
    )

    ws4.cell(row=nxt3, column=1, value="Photocell MTTF (Years): Joint Burn-Hour Fit vs Biased Current-Status Readings").font = F_SEC
    cs_rows = []
    for d in DIST:
        cs_rows.append([
            d, lc["mttf_years_by_dist"][d], lc["cs_all_mttf_years"][d],
            lc["cs_round_mttf_years"][d], lc["cs_fault_mttf_years"][d],
        ])
    write_table(
        ws4, nxt3 + 1,
        ["District", "Joint Burn-Hour Fit (yr)", "Current Status: All Visits (yr)",
         "Current Status: Rounds Only (yr)", "Current Status: Fault Visits Only (yr)"],
        cs_rows,
        fmts=[None, "0.00", "0.00", "0.00", "0.00"],
    )
    set_widths(ws4, [15, 13, 15, 15, 13, 11, 11, 15, 16, 17, 16, 14])

    # -------------------------------------------------------------------------
    # Sheet 5: Routes_and_Checks
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("Routes_and_Checks")
    setup_sheet(
        ws5,
        "Comparison of Analytical Routes and Historical Record Falsification Checks",
        "Golden call (29 lots) vs shortcuts, single-step drops, one-fact fixes, over-corrections, and 2026 record checks",
        freeze="A5",
    )
    route_order = [
        ("golden", "Golden (all 3 steps)"),
        ("sf16_day_by_day", "SF16 day-by-day lighting table clock"),
        ("reflex", "Reflex (2026 flat carry on all 3 lines)"),
        ("rigorous", "Rigorous standard (any-exit + score/dist + current-status)"),
        ("generous", "Generous run route"),
        ("hedge", "Hedge run route"),
        ("cutoff", "Cutoff run route (drop rounds / cut 0.70 / rounds only)"),
        ("drop_S1", "Drop Step 1 alone (S1 hurried)"),
        ("drop_S2", "Drop Step 2 alone (S2 hurried)"),
        ("drop_S3", "Drop Step 3 alone (S3 hurried)"),
        ("ofs_S1", "Step 1 one-fact shortcut (stationary mean)"),
        ("ofs_S2", "Step 2 one-fact shortcut (history rates only)"),
        ("ofs_S3", "Step 3 one-fact shortcut (rounds-only current status)"),
        ("over_S1", "Step 1 over-correction (whole open stock)"),
        ("over_S2", "Step 2 over-correction (unvisited only)"),
        ("over_S3", "Step 3 over-correction (fault-visit current status)"),
        ("near", "Near miss (over S1 + hist no-replay + no LED conv)"),
    ]
    r_rows = []
    for key, label in route_order:
        r = RT[key]
        same = "Matches golden" if r["call"] == fig["call_answer"] else "Wrong call"
        r_rows.append(
            [label]
            + [r["total"][d] for d in DIST]
            + [r["lots"][d] for d in DIST]
            + [r["total_lots"], same]
        )
    nxt4 = write_table(
        ws5, 4,
        ["Route"]
        + [f"{d} (GWh)" for d in DIST]
        + [f"{d} Lots" for d in DIST]
        + ["Total Lots", "Call Match"],
        r_rows,
        fmts=[None] + ["#,##0.00"] * 6 + ["#,##0"] * 7 + [None],
        aligns=[AL_LEFT] + [AL_RIGHT] * 6 + [AL_CENTER] * 7 + [AL_CENTER],
    )

    ws5.cell(row=nxt4, column=1, value="Three Historical Record Falsification Checks (Zero Target Observation)").font = F_SEC
    f_rows = [
        [
            "Line 1: 2026 sign-ups among spells open on 1 Jan 2026",
            f"{FAL['a_signups_2026_obs']:,.1f}",
            f"{FAL['a_signups_2026_golden']:,.1f}",
            f"Any-exit rigorous: {FAL['a_signups_2026_rigorous']:,.1f}; Round rows deleted: {FAL['a_signups_2026_cutoff']:,.1f}",
        ],
        [
            "Line 2: 2026 hit rate on return visits to previously cleared supplies",
            f"{FAL['b_return_hit_obs']:.4f}",
            f"{FAL['b_return_hit_golden']:.4f}",
            f"Score+dist no history: {FAL['b_return_hit_rigorous']:.4f}; Score only: {FAL['b_return_hit_score_only']:.4f}; District rate: {FAL['b_return_hit_district_rate']:.4f}",
        ],
        [
            "Line 3: Fault-visit cell-failed share (<600 days minus >=900 days)",
            f"{FAL['c_fault_contrast_obs']:+.4f}",
            f"{FAL['c_fault_contrast_golden']:+.4f}",
            f"CS all visits: {FAL['c_fault_contrast_rigorous']:+.4f}; CS rounds only: {FAL['c_fault_contrast_round_only']:+.4f}; CS fault visits: {FAL['c_fault_contrast_fault_only']:+.4f}",
        ],
    ]
    write_table(
        ws5, nxt4 + 1,
        ["Historical Record Check", "Observed", "Golden Implied", "Refuted Rivals"],
        f_rows,
        aligns=[AL_LEFT, AL_RIGHT, AL_RIGHT, AL_LEFT],
    )
    set_widths(ws5, [38, 12, 12, 12, 12, 12, 12, 10, 10, 10, 10, 10, 10, 11, 15])

    # -------------------------------------------------------------------------
    # Sheet 6: Variant_Battery
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("Variant_Battery")
    setup_sheet(
        ws6,
        "Defensible Variant Battery (14 Aligned/Corner Joint Sweeps & 1,728 Cartesian Combos)",
        f"0 flips across all 14 aligned/corner variants and all 1,728 Cartesian combinations (worst margin {fig['worst_cartesian_margin_gwh']:.2f} GWh on {fig['worst_cartesian_dist']})",
        freeze="A5",
    )
    vj_rows = []
    for v in fig["variants_joint"]:
        vj_rows.append(
            [v["name"]]
            + [v["total"][d] for d in DIST]
            + [v["lots"][d] for d in DIST]
            + [v["total_lots"]]
        )
    nxt5 = write_table(
        ws6, 4,
        ["Joint Variant"] + [f"{d} (GWh)" for d in DIST] + [f"{d} Lots" for d in DIST] + ["Total Lots"],
        vj_rows,
        fmts=[None] + ["#,##0.00"] * 6 + ["#,##0"] * 7,
        aligns=[AL_LEFT] + [AL_RIGHT] * 6 + [AL_CENTER] * 7,
    )

    s2_all_variants = dict(fig["variants_s2"])
    s2_all_variants.update(fig.get("variants_s2_extended", {}))
    for title_s, vdict in [
        ("Step 1 Variant Family (12 Rebuilds, GWh)", fig["variants_s1"]),
        ("Step 2 Variant Family (14 Rebuilds incl. Per-District Logit & Panel GLMM, GWh)", s2_all_variants),
        ("Step 3 Variant Family (12 Rebuilds, GWh)", fig["variants_s3"]),
    ]:
        ws6.cell(row=nxt5, column=1, value=title_s).font = F_SEC
        rows_v = [[vn] + [vm[d] for d in DIST] for vn, vm in vdict.items()]
        nxt5 = write_table(ws6, nxt5 + 1, ["Variant"] + DIST, rows_v, fmts=[None] + ["#,##0.00"] * 6)
    set_widths(ws6, [26, 12, 12, 12, 12, 12, 12, 10, 10, 10, 10, 10, 10, 11])

    # -------------------------------------------------------------------------
    # Sheet 7: Methodology_Notes
    # -------------------------------------------------------------------------
    ws7 = wb.create_sheet("Methodology_Notes")
    setup_sheet(
        ws7,
        "Definitions, Governance Citations, and Operational Exclusions",
        f"As-of date: {fig['as_of']}  |  Prepared by {WD.PEOPLE['procurement']} ({WD.ORG})",
        freeze="A5",
    )
    notes_rows = [
        ["Governing standard", "Loss Cover Procedure LC-27 (approved 18 November 2026); 2027 Field Services Operations Plan (3 December 2026); Order NN-2024/118 on Assessed Unauthorised Consumption (18 September 2024)."],
        ["Scope and lot rule", "Six Croatian supply districts (Karlovac, Pula, Rijeka, Sisak, Varazdin, Zadar). Technical losses sit outside LC-27. One baseload lot = 0.5 MW x 8,760 h = 4.38 GWh; each district buys floor(expected commercial loss / 4.38)."],
        ["Rounding convention", "District totals and lot allocations are calculated from unrounded GWh line estimates; displayed 2-decimal figures may differ from printed sums by 0.01 GWh."],
        ["Line 1 exclusions", f"Bridged {C['spells_legacy_remapped']:,} legacy billing IDs via supply_id_crosswalk_2024.csv, collapsed {C['spells_dups_snapshots_dropped']:,} re-export/pre-migration duplicates retaining latest extract_date, and excluded {C['spells_admin_reopen_dropped']:,} same-day admin_reopen reversals."],
        ["Line 2 exclusions", f"Deduplicated {C['ledger_dups_dropped']:,} re-export rows on visit_id retaining latest extract_date; prior visit history rebuilt chronologically per supply_id. Assessed bypass energy uses Article 6 quantities (6.0 / 14.0 / 32.0 MWh) with mid-month visit cut-off."],
        ["Line 3 exclusions & replay", f"Excluded {C['visits_cancelled_excluded']:,} cancelled and {C['visits_test_excluded']:,} test work orders plus {C['visits_resync_dups_dropped']:,} handheld re-sync duplicates. Excess hours use lighting_up_table_2027.csv ({C['unlit_hours_2027_sum']:,.2f} unlit h) and circuit_w. Expected 2027 day-burn is computed via exact daily renewal dynamic programming (empirical fault lag {C['fault_lag_mean_days']:.2f} d) and verified against Monte Carlo replay with NumPy default_rng([22601, 4, di, 0]), seeds 1 to 3, and shuffled lantern ordering."],
    ]
    write_table(ws7, 4, ["Item", "Specification"], notes_rows, aligns=[AL_LEFT, AL_LEFT])
    set_widths(ws7, [24, 110])

    wb.save(out_path)


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    csv_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_CSV)
    xlsx_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_XLSX)
    write_golden_csv(fig, csv_path)
    build_workbook(fig, xlsx_path)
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
    print("Wrote", csv_path)
    print("Wrote", xlsx_path)


if __name__ == "__main__":
    main()
