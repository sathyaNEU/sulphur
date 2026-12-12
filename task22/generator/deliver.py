#!/usr/bin/env python3
"""Build the two golden deliverables under task22/golden/ from generator/figures.json:
  1. caledonian_winter28_conformed_eue.csv
  2. caledonian_winter28_reliability_pack.xlsx (postprocessed via postprocess.py)
"""

import csv
import json
import os
import sys
import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


# Bespoke corporate Scottish transmission palette (non-default Office theme)
NAVY = "102A43"
SLATE = "243B53"
TEAL = "0F766E"
AMBER = "B45309"
CRIMSON = "9B1C1C"
MUTED = "486581"
TEXT = "1F2933"
ZEBRA = "F7FAFC"
EX_BG = "E6F4F1"
NO_BG = "F1F5F9"
TOT_BG = "E2E8F0"
CALL_BG = "EDF2F7"
BORDER_C = "CBD5E1"

THIN = Side(style="thin", color=BORDER_C)
MED_NAVY = Side(style="medium", color=NAVY)
DOUBLE_NAVY = Side(style="double", color=NAVY)
CELL_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HDR_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=MED_NAVY)
TOT_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=DOUBLE_NAVY)

F_TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)
F_SUB = Font(name="Calibri", size=9.5, italic=True, color=MUTED)
F_SEC = Font(name="Calibri", size=11, bold=True, color=NAVY)
F_CALL = Font(name="Calibri", size=10.5, bold=True, color=NAVY)
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=10, color=TEXT)
F_BOLD = Font(name="Calibri", size=10, bold=True, color=TEXT)
F_EX = Font(name="Calibri", size=10, bold=True, color=TEAL)
F_NO = Font(name="Calibri", size=10, color=MUTED)
F_NOTE = Font(name="Calibri", size=9, italic=True, color=MUTED)

FILL_HDR = PatternFill("solid", fgColor=NAVY)
FILL_SUBHDR = PatternFill("solid", fgColor=SLATE)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_EX = PatternFill("solid", fgColor=EX_BG)
FILL_NO = PatternFill("solid", fgColor=NO_BG)
FILL_TOT = PatternFill("solid", fgColor=TOT_BG)
FILL_CALL = PatternFill("solid", fgColor=CALL_BG)


def _write_table(ws, start_row, headers, rows, fmts, total_row_idx=None, fill_hdr=FILL_HDR):
    for ci, h in enumerate(headers, 1):
        c = ws.cell(start_row, ci, h)
        c.font = F_HDR
        c.fill = fill_hdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = HDR_BORDER
    ws.row_dimensions[start_row].height = 28

    for idx, rdata in enumerate(rows):
        ri = start_row + 1 + idx
        is_tot = (total_row_idx is not None and idx == total_row_idx)
        is_z = (idx % 2 == 1) and not is_tot
        for ci, val in enumerate(rdata, 1):
            c = ws.cell(ri, ci, val)
            c.font = F_BOLD if is_tot else F_BODY
            if is_tot:
                c.fill = FILL_TOT
                c.border = TOT_BORDER
            else:
                if is_z:
                    c.fill = FILL_ZEBRA
                c.border = CELL_BORDER
            fmt = fmts[ci - 1]
            if fmt:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[ri].height = 20
    return start_row + len(rows)


def _set_widths(ws, widths):
    for ci, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def _build_csv(path, fig):
    p_dates = fig["period_dates"]
    e1 = fig["step1_golden"]
    e2 = fig["step2_golden"]
    e3 = fig["step3_golden"]
    net2 = fig["combine"]["net_voll_2dp"]
    sched = set(fig["recommendation_schedule"])
    fee = fig["calloff_fee_gbp_m"]

    rows = []
    for p in WD.PERIODS:
        ex = p in sched
        rows.append([
            p,
            p_dates[p]["start"],
            p_dates[p]["end"],
            f"{e1[p]:.3f}",
            f"{e2[p]:.3f}",
            f"{e3[p]:.3f}",
            f"{net2[p]:.2f}",
            f"{fee:.2f}",
            "EXERCISE" if ex else "NO_EXERCISE",
            f"{fee:.2f}" if ex else "0.00",
        ])
    rows.append([
        "Winter_Total",
        p_dates[WD.PERIODS[0]]["start"],
        p_dates[WD.PERIODS[-1]]["end"],
        f"{fig['step1_total']:.3f}",
        f"{fig['step2_total']:.3f}",
        f"{fig['step3_total']:.3f}",
        f"{fig['combine']['net_voll_total']:.2f}",
        f"{fee * len(WD.PERIODS):.2f}",
        f"{len(sched)}_OF_{len(WD.PERIODS)}_EXERCISED",
        f"{fig['total_commitment_gbp_m']:.2f}",
    ])

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "period", "start_date", "end_date",
            "e1_corridor_voll_gbp_m", "e2_noncorridor_voll_gbp_m", "e3_als_net_relief_gbp_m",
            "net_voll_gbp_m", "calloff_fee_gbp_m", "calloff_decision", "committed_fee_gbp_m",
        ])
        w.writerows(rows)


def _build_xlsx(path, fig):
    wb = openpyxl.Workbook()
    p_dates = fig["period_dates"]
    e1 = fig["step1_golden"]
    e2 = fig["step2_golden"]
    e3 = fig["step3_golden"]
    b1 = fig["step1_bands"]
    b2 = fig["step2_bands"]
    b3 = fig["step3_bands"]
    fee = fig["calloff_fee_gbp_m"]
    sched = set(fig["recommendation_schedule"])

    # =========================================================================
    # SHEET 1: CallOff_Schedule (opens on the executive call!)
    # =========================================================================
    ws1 = wb.active
    ws1.title = "CallOff_Schedule"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "Caledonian Grid Transmission Ltd: Winter 2027/28 Synchronous-Condenser Call-Off Schedule"
    ws1["A1"].font = F_TITLE
    ws1["A2"] = "As-Of Date: 10 May 2027  |  VoLL Basis: GBP 17,000 / MWh (GBP 0.017M / MWh)  |  Option Fee: GBP 12.00M per exercised four-week period"
    ws1["A2"].font = F_SUB

    ws1.merge_cells("A4:L4")
    ws1["A4"] = (
        "RECOMMENDATION: Exercise the GBP 12.00M synchronous-condenser call-off option in P08_Nov, P10_Jan, and P12_Mar "
        "(GBP 36.00M total standby commitment) and leave P09_Dec and P11_Feb uncontracted, rejecting the inverted GBP 12.00M "
        "single-period call (P09_Dec only) produced by unconformed single-table shortcuts."
    )
    ws1["A4"].font = F_CALL
    ws1["A4"].fill = FILL_CALL
    ws1["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws1.row_dimensions[4].height = 42
    for ci in range(1, 13):
        ws1.cell(4, ci).border = Border(left=THIN if ci == 1 else None, right=THIN if ci == 12 else None, top=MED_NAVY, bottom=MED_NAVY)

    ws1["A6"] = "Table 1. Conformed Winter 2027/28 Period Net VoLL Exposure and Call-Off Decisions (GBP Millions, live linked)"
    ws1["A6"].font = F_SEC

    s1_headers = [
        "Period", "Start Date", "End Date",
        "E1 Corridor VoLL (GBP M)", "E2 Non-Corridor VoLL (GBP M)", "E3 Net ALS/FR Relief (GBP M)",
        "Net VoLL = E1+E2-E3 (GBP M)", "Call-Off Fee (GBP M)", "Margin vs Fee (GBP M)",
        "Family Spread (GBP M)", "Call-Off Decision", "Committed Fee (GBP M)",
    ]
    # Data rows sit at rows 8..12; total at row 13
    s1_rows = []
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        s1_rows.append([
            p,
            p_dates[p]["start"],
            p_dates[p]["end"],
            f"=Corridor_Thermal!C{r}",
            f"=Calendar_Outages!C{r}",
            f"=BSP_CoGen_Relief!E{r}",
            f"=D{r}+E{r}-F{r}",
            fee,
            f"=G{r}-H{r}",
            fig["combine"]["family_spread"][p],
            f'=IF(G{r}>=H{r},"EXERCISE","NO_EXERCISE")',
            f"=IF(G{r}>=H{r},H{r},0)",
        ])
    s1_rows.append([
        "Winter_Total",
        p_dates[WD.PERIODS[0]]["start"],
        p_dates[WD.PERIODS[-1]]["end"],
        "=SUM(D8:D12)",
        "=SUM(E8:E12)",
        "=SUM(F8:F12)",
        "=SUM(G8:G12)",
        "=SUM(H8:H12)",
        "=G13-H13",
        "=MAX(J8:J12)",
        '=COUNTIF(K8:K12,"EXERCISE")&" of 5 Exercised"',
        "=SUM(L8:L12)",
    ])
    _write_table(
        ws1, 7, s1_headers, s1_rows,
        [None, None, None, "0.000", "0.000", "0.000", "0.00", "0.00", "+0.00;-0.00;0.00", "0.000", None, "0.00"],
        total_row_idx=5,
    )
    # Highlight EXERCISE vs NO_EXERCISE decision cells cleanly
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        c = ws1.cell(r, 11)
        if p in sched:
            c.font = F_EX
            c.fill = FILL_EX
        else:
            c.font = F_NO
            c.fill = FILL_NO
        c.alignment = Alignment(horizontal="center", vertical="center")

    # Compact comparison table for Chart 1 (Golden Net VoLL vs Threshold vs Reflex Shortcut)
    ws1["A16"] = "Table 2. Decision Comparison: Conformed Golden vs Reflex Shortcut Against GBP 12.00M Call-Off Threshold (GBP M)"
    ws1["A16"].font = F_SEC
    c1_rows = []
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        c1_rows.append([
            p,
            f"=G{r}",
            fee,
            fig["lattice_net_voll"]["S1+S2+S3"][p],
            fig["lattice_net_voll"]["direct"][p],
            fig["combine"]["margin_to_spread_ratio"][p],
        ])
    _write_table(
        ws1, 17,
        ["Period", "Conformed Net VoLL (GBP M)", "Call-Off Line (GBP M)",
         "Reflex Shortcut Net VoLL (GBP M)", "Direct Raw Net VoLL (GBP M)", "Margin / Family Spread"],
        c1_rows,
        [None, "0.00", "0.00", "0.00", "0.00", '0.00"x"'],
        fill_hdr=FILL_SUBHDR,
    )

    # Chart 1 on CallOff_Schedule: Clustered Bar Chart comparing Golden vs Reflex vs GBP 12.00M Line
    ch1 = BarChart()
    ch1.type = "col"
    ch1.grouping = "clustered"
    ch1.style = 10
    ch1.title = "Conformed Net VoLL Exceeds GBP 12.00M in Nov, Jan, Mar (Reflex Inverts Four Periods)"
    ch1.y_axis.title = "GBP Millions (at GBP 17,000 / MWh VoLL)"
    ch1.x_axis.title = "Core Winter 2027/28 Operating Period"
    ch1.y_axis.scaling.min = 0
    ch1.y_axis.scaling.max = 20
    data1 = Reference(ws1, min_col=2, min_row=17, max_col=4, max_row=22)
    cats1 = Reference(ws1, min_col=1, min_row=18, max_row=22)
    ch1.add_data(data1, titles_from_data=True)
    ch1.set_categories(cats1)
    ch1.series[0].graphicalProperties.solidFill = TEAL
    ch1.series[1].graphicalProperties.solidFill = AMBER
    ch1.series[2].graphicalProperties.solidFill = "94A3B8"
    ch1.width = 22
    ch1.height = 11.5
    ws1.add_chart(ch1, "A25")

    ws1.freeze_panes = "A8"
    _set_widths(ws1, [14, 13, 13, 18, 19, 19, 19, 15, 16, 16, 17, 16])

    # =========================================================================
    # SHEET 2: Corridor_Thermal (Step 1 E1)
    # =========================================================================
    ws2 = wb.create_sheet("Corridor_Thermal")
    ws2.views.sheetView[0].showGridLines = True
    ws2["A1"] = "HV Corridor Thermal-Overload VoLL Exposure (E1): Bidirectional SCADA Conformation"
    ws2["A1"].font = F_TITLE
    ws2["A2"] = "420 Scottish 132/275/400 kV circuits (210 net-importing demand corridors, 210 net-exporting wind corridors) conformed to 33,600 weekly sending-bus SCADA records"
    ws2["A2"].font = F_SUB

    ws2["A6"] = "Table 1. Winter 2027/28 Corridor Thermal-Overload VoLL Exposure by Period (GBP M)"
    ws2["A6"].font = F_SEC
    s2_headers = [
        "Period", "Active Circuits", "Conformed E1 (GBP M)", "Band Low (GBP M)", "Band High (GBP M)",
        "14-Variant Min", "14-Variant Max", "Flow-Blind Rigorous (GBP M)", "Direct Raw Mean (GBP M)",
        "Voltage-Tier Proxy (GBP M)", "Conformed Minus Flow-Blind",
    ]
    s2_rows = []
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        s2_rows.append([
            p,
            fig["r1_controls"]["corridors_active"],
            fig["step1_exact"][p],
            b1[p][0],
            b1[p][1],
            fig["step1_family_min"][p],
            fig["step1_family_max"][p],
            fig["step1_routes"]["rigorous"][p],
            fig["step1_routes"]["direct"][p],
            fig["step1_routes"]["onefact"][p],
            f"=C{r}-H{r}",
        ])
    s2_rows.append([
        "Winter_Total", 420, "=SUM(C8:C12)", "=SUM(D8:D12)", "=SUM(E8:E12)",
        "=SUM(F8:F12)", "=SUM(G8:G12)", "=SUM(H8:H12)", "=SUM(I8:I12)", "=SUM(J8:J12)", "=C13-H13",
    ])
    _write_table(
        ws2, 7, s2_headers, s2_rows,
        [None, "#,##0", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "+0.000;-0.000;0.000"],
        total_row_idx=5,
    )

    ws2["A16"] = "Table 2. SCADA Polarity Diagnostics and Out-of-Time Historical Check F1 (FY2025/26-FY2026/27 Held-Out |shift| >= 0.10)"
    ws2["A16"].font = F_SEC
    f1 = fig["falsification"]
    d1 = fig["step1_diagnostics"]
    diag1_rows = [
        ["Net-importing demand corridors (r_c > 0)", fig["r1_controls"]["corridors_importing"], "Mean r_c = +" + f"{d1['mean_r_importing']:.3f}"],
        ["Net-exporting wind corridors (r_c < 0)", fig["r1_controls"]["corridors_exporting"], "Mean r_c = " + f"{d1['mean_r_exporting']:.3f}"],
        ["Pooled flow-blind transfer_shift t-statistic", f1["F1_pooled_delta_t"], "Near zero because opposite-signed regimes cancel"],
        ["Conformed signed-flow slope (kappa on r_c * delta)", d1["kappa_hat"], f"Duan smearing factor = {d1['duan_smearing']:.4f}"],
        ["F1 Observed stressing minus relieving log-EUE gap", f1["F1_obs_gap"], "Held-out FY2025/26-FY2026/27 (zero Winter 2027/28 data)"],
        ["F1 Conformed SCADA-signed model predicted gap", f1["F1_golden_gap"], f"Absolute error = {f1['F1_golden_err']:.4f}"],
        ["F1 Flow-blind rigorous panel predicted gap", f1["F1_rigorous_gap"], f"Absolute error = {f1['F1_rigorous_err']:.4f} ({f1['F1_ratio']:.1f}x worse)"],
    ]
    _write_table(ws2, 17, ["Diagnostic Metric", "Value", "Operational Interpretation"], diag1_rows, [None, "0.0000", None], fill_hdr=FILL_SUBHDR)

    ch2 = BarChart()
    ch2.type = "col"
    ch2.grouping = "clustered"
    ch2.style = 10
    ch2.title = "SCADA-Signed Corridor Exposure E1 vs Flow-Blind Rigorous Shortcut (GBP M)"
    ch2.y_axis.title = "E1 Corridor Thermal VoLL (GBP M)"
    ch2.x_axis.title = "Winter 2027/28 Period"
    ch2.add_data(Reference(ws2, min_col=3, min_row=7, max_col=3, max_row=12), titles_from_data=True)
    ch2.add_data(Reference(ws2, min_col=8, min_row=7, max_col=8, max_row=12), titles_from_data=True)
    ch2.set_categories(Reference(ws2, min_col=1, min_row=8, max_row=12))
    ch2.series[0].graphicalProperties.solidFill = NAVY
    ch2.series[1].graphicalProperties.solidFill = "CBD5E1"
    ch2.width = 19
    ch2.height = 10.5
    ws2.add_chart(ch2, "E16")

    ws2.freeze_panes = "A8"
    _set_widths(ws2, [38, 15, 18, 15, 15, 14, 14, 20, 19, 20, 20])

    # =========================================================================
    # SHEET 3: Calendar_Outages (Step 2 E2)
    # =========================================================================
    ws3 = wb.create_sheet("Calendar_Outages")
    ws3.views.sheetView[0].showGridLines = True
    ws3["A1"] = "Non-Corridor Forced-Outage VoLL Exposure (E2): 52/53-Week Daily Calendar Deconvolution"
    ws3["A1"].font = F_TITLE
    ws3["A2"] = "209 operating weeks (FY2023/24-FY2026/27 incl. 53-week FY2026/27) deconvolved onto calendar dates and evaluated at 30-year Met Office normals incl. 29 Feb 2028"
    ws3["A2"].font = F_SUB

    ws3["A6"] = "Table 1. Winter 2027/28 Non-Corridor Forced-Outage VoLL Exposure by Period (GBP M)"
    ws3["A6"].font = F_SEC
    s3_headers = [
        "Period", "Calendar Days", "Conformed E2 (GBP M)", "Band Low (GBP M)", "Band High (GBP M)",
        "14-Variant Min", "14-Variant Max", "52-Week OpWeek FE (GBP M)", "Direct OpWeek Mean (GBP M)",
        "+1-Week Shift Shortcut (GBP M)", "Conformed Minus OpWeek FE",
    ]
    s3_rows = []
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        s3_rows.append([
            p, 28, fig["step2_exact"][p], b2[p][0], b2[p][1],
            fig["step2_family_min"][p], fig["step2_family_max"][p],
            fig["step2_routes"]["rigorous"][p], fig["step2_routes"]["direct"][p],
            fig["step2_routes"]["onefact"][p], f"=C{r}-H{r}",
        ])
    s3_rows.append([
        "Winter_Total", "=SUM(B8:B12)", "=SUM(C8:C12)", "=SUM(D8:D12)", "=SUM(E8:E12)",
        "=SUM(F8:F12)", "=SUM(G8:G12)", "=SUM(H8:H12)", "=SUM(I8:I12)", "=SUM(J8:J12)", "=C13-H13",
    ])
    _write_table(
        ws3, 7, s3_headers, s3_rows,
        [None, "#,##0", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "+0.000;-0.000;0.000"],
        total_row_idx=5,
    )

    ws3["A16"] = "Table 2. Out-of-Time Historical Check F2: Held-Out FY2026/27 Winter Period Predictions (Train FY23/24-FY25/26, GBP M)"
    ws3["A16"].font = F_SEC
    f2_rows = []
    for idx, p in enumerate(WD.PERIODS):
        r = 18 + idx
        f2_rows.append([
            p,
            f1["F2_fy26_obs"][p],
            f1["F2_fy26_golden"][p],
            f"=ABS(C{r}-B{r})",
            f1["F2_fy26_rigorous"][p],
            f"=ABS(E{r}-B{r})",
        ])
    f2_rows.append([
        "Mean Absolute Error (MAE)", "", "", "=AVERAGE(D18:D22)", "", "=AVERAGE(F18:F22)",
    ])
    _write_table(
        ws3, 17,
        ["FY2026/27 Held-Out Period", "Observed VoLL (GBP M)", "Daily Deconvolution Pred",
         "Deconv |Error|", "52-Week OpWeek FE Pred", "OpWeek FE |Error|"],
        f2_rows,
        [None, "0.000", "0.000", "0.000", "0.000", "0.000"],
        total_row_idx=5,
        fill_hdr=FILL_SUBHDR,
    )

    # 140-day Winter 2027/28 daily profile (sampled every 7 days or full 140 days below row 26)
    ws3["A26"] = "Table 3. Winter 2027/28 Daily Calendar-Deconvolved Non-Corridor Outage Profile (140 Days, 1 Nov 2027 to 19 Mar 2028)"
    ws3["A26"].font = F_SEC
    prof = fig["step2_diagnostics"]["winter_daily_profile"]
    p_rows = [[x["date"], x["period"], x["base_mwh_day"], x["weather_mwh_day"], x["total_mwh_day"], x["voll_gbp_m_day"]] for x in prof]
    _write_table(
        ws3, 27,
        ["Calendar Date", "Period", "Date-Anchored Regime Base (MWh/d)", "30-Yr Weather Component (MWh/d)",
         "Total Expected Outage (MWh/d)", "Daily VoLL Exposure (GBP M/d)"],
        p_rows,
        [None, None, "0.00", "0.00", "0.00", "0.0000"],
        fill_hdr=FILL_SUBHDR,
    )

    ch3 = LineChart()
    ch3.style = 10
    ch3.title = "Deconvolved Daily Scottish Non-Corridor Outage Regime (1 Nov 2027 to 19 Mar 2028)"
    ch3.y_axis.title = "Expected Forced Outage (MWh / Day)"
    ch3.x_axis.title = "Winter 2027/28 Calendar Day"
    ch3.add_data(Reference(ws3, min_col=5, min_row=27, max_col=5, max_row=167), titles_from_data=True)
    ch3.add_data(Reference(ws3, min_col=3, min_row=27, max_col=3, max_row=167), titles_from_data=True)
    ch3.set_categories(Reference(ws3, min_col=1, min_row=28, max_row=167))
    ch3.series[0].graphicalProperties.line.solidFill = TEAL
    ch3.series[1].graphicalProperties.line.solidFill = AMBER
    ch3.width = 21
    ch3.height = 11
    ws3.add_chart(ch3, "H16")

    ws3.freeze_panes = "A8"
    _set_widths(ws3, [26, 15, 22, 18, 18, 18, 16, 22, 22, 22, 22])

    # =========================================================================
    # SHEET 4: BSP_CoGen_Relief (Step 3 E3)
    # =========================================================================
    ws4 = wb.create_sheet("BSP_CoGen_Relief")
    ws4.views.sheetView[0].showGridLines = True
    ws4["A1"] = "Net ALS/FR Interface Reliability Relief (E3): BSP Pilot Coupled with DNO Co-Generator Cascade"
    ws4["A1"].font = F_TITLE
    ws4["A2"] = "28 Bulk Supply Points (2,240 soft-transfer bypass trials) net of live-fault voltage-sag cascade trips across 196 embedded DNO CHP/biomass units (23,828 fault-unit logs)"
    ws4["A2"].font = F_SUB

    ws4["A6"] = "Table 1. Winter 2027/28 Net ALS/FR Reliability Relief Decomposition by Period (GBP M, live linked)"
    ws4["A6"].font = F_SEC
    s4_headers = [
        "Period", "Winter Wind Share", "Gross BSP Pilot Relief (GBP M)", "Reader 2 DNO CoGen Offset (GBP M)",
        "Net Interface Relief E3 (GBP M)", "Band Low (GBP M)", "Band High (GBP M)",
        "14-Variant Min", "14-Variant Max", "Flat Avg Deduction (GBP M)", "G59-Only Cutoff (GBP M)",
    ]
    wind28 = [0.76, 0.17, 0.80, 0.22, 0.78]
    s4_rows = []
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        s4_rows.append([
            p,
            wind28[idx],
            fig["step3_gross_exact"][p],
            fig["step3_cogen_exact"][p],
            f"=C{r}-D{r}",
            b3[p][0],
            b3[p][1],
            fig["step3_family_min"][p],
            fig["step3_family_max"][p],
            fig["step3_routes"]["onefact"][p],
            fig["step3_routes"]["cutoff"][p],
        ])
    s4_rows.append([
        "Winter_Total", "=AVERAGE(B8:B12)", "=SUM(C8:C12)", "=SUM(D8:D12)", "=SUM(E8:E12)",
        "=SUM(F8:F12)", "=SUM(G8:G12)", "=SUM(H8:H12)", "=SUM(I8:I12)", "=SUM(J8:J12)", "=SUM(K8:K12)",
    ])
    _write_table(
        ws4, 7, s4_headers, s4_rows,
        [None, "0.0%", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000"],
        total_row_idx=5,
    )

    ws4["A16"] = "Table 2. Fitted Relay Trip Probability vs Live Bus Voltage Sag Depth (% Trip Probability per Fault)"
    ws4["A16"].font = F_SEC
    curve = fig["step3_diagnostics"]["sag_trip_curve"]
    c_rows = [[x["sag_pu"], x["G59_LEGACY"] / 100.0, x["G99_FAST"] / 100.0, x["G99_RIDE_THROUGH"] / 100.0] for x in curve]
    _write_table(
        ws4, 17,
        ["Bus Voltage Sag (pu)", "G59_LEGACY Trip Prob", "G99_FAST Trip Prob", "G99_RIDE_THROUGH Trip Prob"],
        c_rows,
        ["0.00", "0.0%", "0.0%", "0.0%"],
        fill_hdr=FILL_SUBHDR,
    )

    ch4 = LineChart()
    ch4.style = 10
    ch4.title = "Embedded DNO Co-Generator Trip Probability by Protection Class vs Bus Voltage Sag"
    ch4.y_axis.title = "Relay Trip Probability"
    ch4.x_axis.title = "Transient Bus Voltage Sag Depth (pu)"
    ch4.add_data(Reference(ws4, min_col=2, min_row=17, max_col=4, max_row=32), titles_from_data=True)
    ch4.set_categories(Reference(ws4, min_col=1, min_row=18, max_row=32))
    ch4.series[0].graphicalProperties.line.solidFill = CRIMSON
    ch4.series[1].graphicalProperties.line.solidFill = AMBER
    ch4.series[2].graphicalProperties.line.solidFill = TEAL
    ch4.width = 20
    ch4.height = 11
    ws4.add_chart(ch4, "F16")

    ws4.freeze_panes = "A8"
    _set_widths(ws4, [20, 17, 22, 23, 22, 15, 15, 14, 14, 20, 19])

    # =========================================================================
    # SHEET 5: Historical_Checks (Out-of-time F1/F2/F3 + 3,375 Stability + Lattice)
    # =========================================================================
    ws5 = wb.create_sheet("Historical_Checks")
    ws5.views.sheetView[0].showGridLines = True
    ws5["A1"] = "Historical Out-of-Time Accuracy Verification (F1, F2, F3) and Specification Stability"
    ws5["A1"].font = F_TITLE
    ws5["A2"] = "100% closed FY2023/24-FY2026/27 chronological checks (zero Winter 2027/28 data) plus 3,375 Cartesian specification audit"
    ws5["A2"].font = F_SUB

    ws5["A5"] = "Table 1. Consolidated Out-of-Time Historical Accuracy Checks Across All Three Streams"
    ws5["A5"].font = F_SEC
    hc_rows = [
        ["F1 (Corridor Thermal E1)", "FY25/26-FY26/27 stressing vs relieving log-EUE gap (|delta|>=0.10)",
         f1["F1_obs_gap"], f1["F1_golden_gap"], f1["F1_golden_err"], "Flow-blind FE panel", f1["F1_rigorous_gap"], f1["F1_rigorous_err"]],
        ["F2 (Non-Corridor E2)", "Held-out FY2026/27 P08-P12 MAE (GBP M, train FY23/24-FY25/26)",
         0.000, f1["F2_golden_mae"], f1["F2_golden_mae"], "52-week OpWeek FE", f1["F2_rigorous_mae"], f1["F2_rigorous_mae"]],
        ["F2 (+1-Week Shift)", "Held-out FY2026/27 P08-P12 MAE (GBP M, +1-week offset)",
         0.000, f1["F2_golden_mae"], f1["F2_golden_mae"], "+1-week op-week shift", f1["F2_shift_1wk_mae"], f1["F2_shift_1wk_mae"]],
        ["F3 (Interface Relief E3)", "FY25/26-FY26/27 high-minus-low wind inc. CoGen loss (MWh/fault)",
         f1["F3_obs_gap"], f1["F3_golden_gap"], f1["F3_golden_err"], "BSP pilot only / Flat avg", f1["F3_bsp_only_gap"], f1["F3_bsp_only_err"]],
        ["F3 (G59-Only Cutoff)", "FY25/26-FY26/27 high-minus-low wind inc. CoGen loss (MWh/fault)",
         f1["F3_obs_gap"], f1["F3_golden_gap"], f1["F3_golden_err"], "G59_LEGACY cutoff only", f1["F3_g59_only_gap"], f1["F3_g59_err"]],
        ["F3 (Gross Over-Deduct)", "FY25/26-FY26/27 high-minus-low wind inc. CoGen loss (MWh/fault)",
         f1["F3_obs_gap"], f1["F3_golden_gap"], f1["F3_golden_err"], "Gross AUTO_RECLOSE (no MANUAL net)", f1["F3_gross_gap"], f1["F3_gross_err"]],
    ]
    _write_table(
        ws5, 6,
        ["Check", "Historical Out-of-Time Metric", "Observed Target", "Conformed Pred",
         "Conformed |Error|", "Shortcut Specification", "Shortcut Pred", "Shortcut |Error|"],
        hc_rows,
        [None, None, "0.000", "0.000", "0.000", None, "0.000", "0.000"],
    )

    ws5["A15"] = "Table 2. Step Independence Lattice (Profile = Pairs: Single Drops Hold Call; Every Pair Drop Flips Call)"
    ws5["A15"].font = F_SEC
    lat_keys = [
        ("golden", "Conformed Golden (All 3 Steps)"),
        ("S1", "Drop Step 1 Alone (Flow-Blind E1)"),
        ("S2", "Drop Step 2 Alone (52-Week OpWeek E2)"),
        ("S3", "Drop Step 3 Alone (BSP-Only Pilot E3)"),
        ("S1+S2", "Drop Step 1 + Step 2 Together"),
        ("S1+S3", "Drop Step 1 + Step 3 Together"),
        ("S2+S3", "Drop Step 2 + Step 3 Together"),
        ("S1+S2+S3", "Reflex / Rigorous (All 3 Shortcuts)"),
    ]
    lat_rows = []
    for k, lbl in lat_keys:
        nv = fig["lattice_net_voll"][k]
        sc = ", ".join(fig["lattice_schedules"][k])
        cm = fig["lattice_commitments"][k]
        lat_rows.append([lbl, nv["P08_Nov"], nv["P09_Dec"], nv["P10_Jan"], nv["P11_Feb"], nv["P12_Mar"], sc, cm])
    _write_table(
        ws5, 16,
        ["Lattice Configuration", "P08_Nov", "P09_Dec", "P10_Jan", "P11_Feb", "P12_Mar", "Exercised Periods", "Commitment (GBP M)"],
        lat_rows,
        [None, "0.00", "0.00", "0.00", "0.00", "0.00", None, "0.00"],
        fill_hdr=FILL_SUBHDR,
    )

    ws5["A27"] = "Table 3. Full 3,375 Cartesian Specification Battery and +/-20% Forcing Perturbations"
    ws5["A27"].font = F_SEC
    pert_rows = [
        ["3,375-Combination Cartesian Battery (15 x 15 x 15)", "P08_Nov, P10_Jan, P12_Mar", 36.00, fig["combine"]["min_cartesian_margin_gbp_m"], "0 flips of 3,375"],
    ]
    for p_item in fig["perturbations"]:
        pert_rows.append([
            f"Forcing Perturbation: {p_item['input']}",
            ", ".join(p_item["answer"]),
            len(p_item["answer"]) * fee,
            p_item["min_margin_gbp_m"],
            "Identical call",
        ])
    _write_table(
        ws5, 28,
        ["Stability / Perturbation Test", "Resulting Schedule", "Commitment (GBP M)", "Min Margin vs 12M (GBP M)", "Outcome"],
        pert_rows,
        [None, None, "0.00", "0.00", None],
        fill_hdr=FILL_SUBHDR,
    )

    ws5.freeze_panes = "A7"
    _set_widths(ws5, [36, 48, 16, 16, 16, 26, 22, 18])

    # =========================================================================
    # SHEET 6: Method_Comparison (Valid Routes vs Tempting Wrong Approaches)
    # =========================================================================
    ws6 = wb.create_sheet("Method_Comparison")
    ws6.views.sheetView[0].showGridLines = True
    ws6["A1"] = "Specification Comparison: Five Defensible Estimator Routes vs Five Tempting Wrong Approaches"
    ws6["A1"].font = F_TITLE
    ws6["A2"] = "All five defensible routes stay inside admissible bands and commit GBP 36.00M; all five wrong routes fail historical checks or distort E3/Net VoLL"
    ws6["A2"].font = F_SUB

    mc_rows = []
    # Valid routes
    for nm, info in fig["valid_routes"].items():
        nv = info["Net_VoLL"]
        mc_rows.append([
            "Valid Route", nm,
            nv["P08_Nov"], nv["P09_Dec"], nv["P10_Jan"], nv["P11_Feb"], nv["P12_Mar"],
            ", ".join(info["schedule"]), info["commitment_gbp_m"], "PASS (all bands & F1/F2/F3)",
        ])
    # Tempting wrong approaches (all dynamically tied to figures.json!)
    wa = fig["wrong_approach_diagnostics"]
    wrong_specs = [
        ("Direct Raw Historical Means", fig["lattice_net_voll"]["direct"], fig["lattice_schedules"]["direct"],
         fig["lattice_commitments"]["direct"], "Ruled out by F1, F2, F3 & Brief Sec 2-5"),
        ("Strongest Standard / Reflex Shortcuts", fig["lattice_net_voll"]["S1+S2+S3"], fig["lattice_schedules"]["S1+S2+S3"],
         fig["lattice_commitments"]["S1+S2+S3"],
         f"Ruled out by F1 ({f1['F1_rigorous_gap']:.4f} vs {f1['F1_obs_gap']:.4f}), F2 ({f1['F2_rigorous_mae']:.3f}), F3 (0.000)"),
        ("E1 Flow-Blind + E2 OpWeek FE - E3 G59-Only", wa["joint_g59_shortcut_net_voll"], wa["joint_g59_shortcut_schedule"],
         wa["joint_g59_shortcut_commitment_gbp_m"],
         f"Ruled out by F3 ({f1['F3_g59_only_gap']:.3f} vs {f1['F3_obs_gap']:.3f}) & F1/F2"),
        ("Hedged Averages (Direct/FE blend, 85% pilot)", fig["lattice_net_voll"]["hedge"], fig["lattice_schedules"]["hedge"],
         fig["lattice_commitments"]["hedge"], "Ruled out by F1, F2, F3"),
        ("Gross AUTO_RECLOSE CoGen (No MANUAL Netting)", wa["gross_auto_net_voll"], wa["gross_auto_schedule"],
         wa["gross_auto_commitment_gbp_m"],
         f"E3 out of band on P08/P10/P12; ruled out by F3 ({f1['F3_gross_gap']:.3f} vs {f1['F3_obs_gap']:.3f}) & Sec 5"),
    ]
    for lbl, nv, sched_w, comm_w, reason in wrong_specs:
        mc_rows.append([
            "Wrong Approach", lbl,
            nv["P08_Nov"], nv["P09_Dec"], nv["P10_Jan"], nv["P11_Feb"], nv["P12_Mar"],
            ", ".join(sched_w), comm_w, reason,
        ])
    _write_table(
        ws6, 5,
        ["Category", "Specification", "P08_Nov (GBP M)", "P09_Dec (GBP M)", "P10_Jan (GBP M)",
         "P11_Feb (GBP M)", "P12_Mar (GBP M)", "Schedule", "Commitment (GBP M)", "Verification Status"],
        mc_rows,
        [None, None, "0.00", "0.00", "0.00", "0.00", "0.00", None, "0.00", None],
    )
    ws6.freeze_panes = "A6"
    _set_widths(ws6, [16, 44, 15, 15, 15, 15, 15, 28, 17, 48])

    # =========================================================================
    # SHEET 7: Methodology_Basis (Definitions, As-Of, Exclusions, Rounding)
    # =========================================================================
    ws7 = wb.create_sheet("Methodology_Basis")
    ws7.views.sheetView[0].showGridLines = True
    ws7["A1"] = "Methodology Basis, Scope Definitions, and Archive Governance"
    ws7["A1"].font = F_TITLE
    ws7["A2"] = "Prepared for Caledonian Grid Transmission Ltd Operations Desk review as of 10 May 2027"
    ws7["A2"].font = F_SUB

    basis_rows = [
        ["As-Of Date", "10 May 2027 (immediately after the 4 April 2027 close of the FY2023/24-FY2026/27 RIIO-ET2 archive)"],
        ["Target Evaluation Window", "Winter 2027/28 core periods P08_Nov (W31-34, 1 Nov 2027) through P12_Mar (W47-50, 19 Mar 2028; 140 days incl. 29 Feb 2028)"],
        ["VoLL Conversion Basis", "GBP 17,000 per MWh (GBP 0.017M per MWh) uniform across E1, E2, and E3 (Brief Section 2)"],
        ["Call-Off Exercise Rule", "Exercise GBP 12.00M standby option iff Net_VoLL(p) = E1(p) + E2(p) - E3(p) >= GBP 12.00M; otherwise GBP 0.00M"],
        ["E1 Corridor Scope", "420 Scottish 132/275/400 kV circuits conformed to 33,600 weekly sending-bus SCADA records (210 importing, 210 exporting); log-OLS with Duan smearing"],
        ["E2 Non-Corridor Scope", "209 operating weeks (836 region-weeks, incl. 53-week FY2026/27) mapped via operating calendar and deconvolved with periodic Fourier K=16, ridge 12.0*(k/10)^2, fixed-365 calendar angle (29 Feb at 58.5); evaluated at 30-year unweighted 4-zone Met Office normals"],
        ["E3 Interface Relief Scope", "28 BSPs (2,240 soft-transfer trials; log(rated_load_mw * load_factor) + ALS_FR log-OLS with Duan 1.0236) net of live-fault voltage-sag cascade across 196 embedded DNO CHP/biomass units (3,404 live faults, 23,828 fault-unit logs); two-stage sag OLS + relay logit + 7-point Gauss-Hermite + restart log-OLS"],
        ["Archive Exclusions", "Non-active / non-valid records (cancelled switching, aborted trials, calibration/test entries, sensor faults), exact duplicate batch exports, and unlinked auxiliary depot oil-stock / aerial patrol logs excluded"],
        ["Rounding Convention", "All regressions, integrations, and sums computed in IEEE-754 float64 precision; component streams E1/E2/E3 displayed to 3 decimals (GBP 0.001M) and Net VoLL / fees to 2 decimals (GBP 0.01M)"],
    ]
    _write_table(ws7, 5, ["Governance Item", "Adopted Basis and Scope"], basis_rows, [None, None], fill_hdr=FILL_SUBHDR)
    for ri in range(6, 6 + len(basis_rows)):
        ws7.cell(ri, 2).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws7.row_dimensions[ri].height = 30
    ws7.freeze_panes = "A6"
    _set_widths(ws7, [26, 108])

    for ws in wb.worksheets:
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    wb.save(path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[WD.GOLDEN_FILES["xlsx"]]
    postprocess.normalize_ooxml(
        path,
        creator="Carolyn Edwards",
        last_by="Trevor Carter",
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Caledonian Grid Winter 2027/28 Synchronous-Condenser Reliability Pack",
        excel=True,
        company=WD.ORG,
    )


def build_goldens():
    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, encoding="utf-8") as fh:
        fig = json.load(fh)
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)
    # Remove any stray files so golden/ holds strictly the two requested files
    for existing in os.listdir(WD.GOLDEN_DIR):
        p = os.path.join(WD.GOLDEN_DIR, existing)
        if os.path.isfile(p):
            os.remove(p)

    csv_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"])
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    _build_csv(csv_path, fig)
    _build_xlsx(xlsx_path, fig)

    fallback = {fname: m_dt for fname, (_, m_dt) in WD.GOLDEN_STAMPS.items()}
    postprocess.own_mtimes(WD.GOLDEN_DIR, fallback)
    print(f"Built golden CSV ({os.path.getsize(csv_path):,} bytes) and XLSX ({os.path.getsize(xlsx_path):,} bytes)")


if __name__ == "__main__":
    build_goldens()
