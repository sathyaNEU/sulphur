#!/usr/bin/env python3
"""
task22/generator/goldens.py -- Architecture 12
Emits the two golden deliverables under task22/golden/ strictly from
generator/figures.json (zero hand-typed figures, zero boilerplate scaffold tabs):
  1. stnb_2028_monthly_utilization_timeline.csv (12 monthly rows, 2028-01..2028-12)
  2. stnb_2028_mobilization_schedule_model.xlsx (6 domain-native tabs opening on
     Mobilization Timeline with live linked formulas, LibreOffice Calc cached
     formula verification, native Excel bar chart, and normalized Excel dialect)
and cuts task22/golden.zip via postprocess.zip_folder.
"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import postprocess  # noqa: E402

ORG = "Steiermark Netzbetrieb GmbH"
NAVY = "102A43"
SLATE = "243B53"
ICE = "F0F4F8"
AMBER_BG = "FEF3C7"
AMBER_FG = "92400E"
GREEN_BG = "DCFCE7"
GREEN_FG = "166534"
BORDER_C = "CBD5E1"


def _thin_border():
    s = Side(style="thin", color=BORDER_C)
    return Border(left=s, right=s, top=s, bottom=s)


def _header_style(cell):
    cell.fill = PatternFill("solid", fgColor=NAVY)
    cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = _thin_border()


def _subhdr_style(cell):
    cell.fill = PatternFill("solid", fgColor=SLATE)
    cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal="left", vertical="center")


def _title_banner(ws, max_col, title, subtitle):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c1 = ws.cell(1, 1, title)
    c1.fill = PatternFill("solid", fgColor=NAVY)
    c1.font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    c2 = ws.cell(2, 1, subtitle)
    c2.fill = PatternFill("solid", fgColor=ICE)
    c2.font = Font(name="Calibri", size=10, italic=False, bold=True, color=NAVY)
    c2.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 34


def write_golden_csv(out_path, figs):
    fieldnames = [
        "month",
        "mobilization_call",
        "capacity_load_pct",
        "margin_vs_85_pct",
        "required_crew_hours",
        "available_crew_hours",
        "alpine_faults",
        "valley_faults",
        "urban_faults",
        "total_faults",
        "first_breach_month",
        "portfolio_recommendation",
    ]
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for row in figs["monthly_schedule"]:
            w.writerow({
                "month": row["month"],
                "mobilization_call": row["mobilization_call"],
                "capacity_load_pct": f"{row['capacity_load_pct']:.2f}",
                "margin_vs_85_pct": f"{row['margin_vs_85_pct']:+.2f}",
                "required_crew_hours": f"{row['required_crew_hours']:.2f}",
                "available_crew_hours": f"{row['available_crew_hours']:.2f}",
                "alpine_faults": f"{row['alpine_faults']:.2f}",
                "valley_faults": f"{row['valley_faults']:.2f}",
                "urban_faults": f"{row['urban_faults']:.2f}",
                "total_faults": f"{row['total_faults']:.2f}",
                "first_breach_month": figs["first_breach_month"],
                "portfolio_recommendation": figs["call_sentence"],
            })


def write_golden_xlsx(out_path, figs):
    wb = openpyxl.Workbook()
    bd = _thin_border()
    body_font = Font(name="Calibri", size=10, color="1F2937")
    bold_font = Font(name="Calibri", size=10, bold=True, color=NAVY)
    note_font = Font(name="Calibri", size=9.5, italic=True, color="475569")

    # ==================================================================
    # TAB 1 (ACTIVE): Mobilization Timeline
    # ==================================================================
    ws1 = wb.active
    ws1.title = "Mobilization Timeline"
    ws1.views.sheetView[0].showGridLines = True
    _title_banner(
        ws1, 10,
        "Steiermark Netzbetrieb GmbH | 2028 Mutual-Aid Emergency Restoration Crew Mobilization Schedule",
        figs["call_sentence"],
    )

    # KPI callout strip (rows 4-5)
    kpis = [
        ("First Breach Month", figs["first_breach_month"]),
        ("Breaching Months (2028)", ", ".join(figs["breaching_months"])),
        ("Months Triggering Mutual Aid", "=COUNTIF(B8:B19,\"MOBILIZE_MUTUAL_AID\")"),
        ("Statutory Ceiling (%)", "='Operating Plan Inputs'!B4"),
        ("Peak Monthly Load (%)", "=MAX(C8:C19)"),
    ]
    for idx, (lbl, val) in enumerate(kpis):
        col = idx * 2 + 1
        ws1.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col + 1)
        ws1.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
        cl = ws1.cell(4, col, lbl)
        cl.fill = PatternFill("solid", fgColor=SLATE)
        cl.font = Font(name="Calibri", size=9, bold=True, color="FFFFFF")
        cl.alignment = Alignment(horizontal="center", vertical="center")
        cv = ws1.cell(5, col, val)
        cv.fill = PatternFill("solid", fgColor="FFFFFF")
        cv.font = Font(name="Calibri", size=11, bold=True, color=NAVY)
        cv.alignment = Alignment(horizontal="center", vertical="center")
        if "%" in lbl:
            cv.number_format = "0.00"
        elif "Months Triggering" in lbl:
            cv.number_format = "0"
        for cc in (col, col + 1):
            ws1.cell(4, cc).border = bd
            ws1.cell(5, cc).border = bd
    ws1.row_dimensions[4].height = 20
    ws1.row_dimensions[5].height = 24

    headers1 = [
        "Calendar Month", "Mobilization Disposition", "Capacity Load (%)", "Margin vs 85.0% (pp)",
        "Required Crew-Hours", "Available Crew-Hours", "Alpine Faults", "Valley Faults",
        "Urban Faults", "Total Faults",
    ]
    for c, h in enumerate(headers1, start=1):
        _header_style(ws1.cell(7, c, h))
    ws1.row_dimensions[7].height = 26

    for i, row in enumerate(figs["monthly_schedule"]):
        r = 8 + i
        src_r = 7 + i  # row in Substation Fault Conservation & Lineworker Capacity Plan
        ws1.cell(r, 1, row["month"]).alignment = Alignment(horizontal="center")
        ws1.cell(r, 2, f'=IF(C{r}>=\'Operating Plan Inputs\'!$B$4,"MOBILIZE_MUTUAL_AID","BASELINE_CREWS_ONLY")')
        ws1.cell(r, 3, f"=E{r}/F{r}*100")
        ws1.cell(r, 4, f"=C{r}-'Operating Plan Inputs'!$B$4")
        ws1.cell(r, 5, f"=G{r}*'RFI-Kit Wave Analysis'!$D$6+H{r}*'RFI-Kit Wave Analysis'!$D$7+I{r}*'RFI-Kit Wave Analysis'!$D$8")
        ws1.cell(r, 6, f"='Lineworker Capacity Plan'!I{src_r}")
        ws1.cell(r, 7, f"='Substation Fault Conservation'!E{src_r}")
        ws1.cell(r, 8, f"='Substation Fault Conservation'!F{src_r}")
        ws1.cell(r, 9, f"='Substation Fault Conservation'!G{src_r}")
        ws1.cell(r, 10, f"=SUM(G{r}:I{r})")

        is_breach = row["mobilization_call"] == "MOBILIZE_MUTUAL_AID"
        for c in range(1, 11):
            cell = ws1.cell(r, c)
            cell.font = bold_font if (is_breach and c in (1, 2, 3)) else body_font
            cell.border = bd
            if is_breach:
                cell.fill = PatternFill("solid", fgColor=AMBER_BG)
                if c in (2, 3):
                    cell.font = Font(name="Calibri", size=10, bold=True, color=AMBER_FG)
            elif i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor="F8FAFC")
        ws1.cell(r, 2).alignment = Alignment(horizontal="center")
        ws1.cell(r, 3).number_format = "0.00"
        ws1.cell(r, 4).number_format = "+0.00;-0.00;0.00"
        ws1.cell(r, 5).number_format = "#,##0.0"
        ws1.cell(r, 6).number_format = "#,##0.0"
        for c in (7, 8, 9, 10):
            ws1.cell(r, c).number_format = "#,##0.0"
        ws1.row_dimensions[r].height = 20

    # Summary row (row 20)
    ws1.cell(20, 1, "2028 Total / Peak").font = bold_font
    ws1.cell(20, 2, '=COUNTIF(B8:B19,"MOBILIZE_MUTUAL_AID")&" breaching months"').alignment = Alignment(horizontal="center")
    ws1.cell(20, 3, "=MAX(C8:C19)")
    ws1.cell(20, 4, "=MAX(D8:D19)")
    ws1.cell(20, 5, "=SUM(E8:E19)")
    ws1.cell(20, 6, "=SUM(F8:F19)")
    ws1.cell(20, 7, "=SUM(G8:G19)")
    ws1.cell(20, 8, "=SUM(H8:H19)")
    ws1.cell(20, 9, "=SUM(I8:I19)")
    ws1.cell(20, 10, "=SUM(J8:J19)")
    for c in range(1, 11):
        cell = ws1.cell(20, c)
        cell.fill = PatternFill("solid", fgColor=ICE)
        cell.font = bold_font
        cell.border = bd
    ws1.cell(20, 3).number_format = "0.00"
    ws1.cell(20, 4).number_format = "+0.00;-0.00;0.00"
    for c in (5, 6, 7, 8, 9, 10):
        ws1.cell(20, c).number_format = "#,##0.0"
    ws1.row_dimensions[20].height = 22

    ws1.cell(22, 1, "Source: Conformed 2022-2026 Steiermark Netzbetrieb operational archives evaluated as of 2027-06-18 under STNB-OPS-2028-MA. All figures linked unrounded across tabs.").font = note_font
    ws1.freeze_panes = "A8"

    # Native Excel BarChart showing 2028 monthly capacity load %
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Steiermark Netzbetrieb 2028 Monthly Restoration Load Share (%) vs 85.0% Ceiling"
    chart.y_axis.title = "Capacity Load (%)"
    chart.x_axis.title = "2028 Calendar Month"
    chart.legend = None
    data_ref = Reference(ws1, min_col=3, min_row=7, max_row=19)
    cats_ref = Reference(ws1, min_col=1, min_row=8, max_row=19)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 22
    chart.height = 10.5
    ws1.add_chart(chart, "A24")

    for col_i, width in enumerate([16, 24, 17, 19, 20, 20, 14, 14, 14, 14], start=1):
        ws1.column_dimensions[get_column_letter(col_i)].width = width

    # ==================================================================
    # TAB 2: Substation Fault Conservation (Step 1)
    # ==================================================================
    ws2 = wb.create_sheet("Substation Fault Conservation")
    _title_banner(
        ws2, 8,
        "Projected 2028 Monthly Sustained Fault Arrivals by Feeder Class",
        "Cross-substation SCADA conservation across 32 mixed-class Styrian substations (2022-2026 closed archive; Poisson-variance WLS).",
    )
    ws2.cell(4, 1, "Planned 2028 Circuit-km (100-km units):").font = bold_font
    ws2.cell(4, 2, "='Operating Plan Inputs'!B7/100").number_format = "0.000"
    ws2.cell(4, 3, "='Operating Plan Inputs'!B8/100").number_format = "0.000"
    ws2.cell(4, 4, "='Operating Plan Inputs'!B9/100").number_format = "0.000"
    ws2.cell(4, 5, "Alpine Overhead").font = note_font
    ws2.cell(4, 6, "Valley Overhead").font = note_font
    ws2.cell(4, 7, "Urban Cable").font = note_font

    hdrs2 = [
        "Calendar Month", "Alpine Rate / 100km", "Valley Rate / 100km", "Urban Rate / 100km",
        "2028 Alpine Faults", "2028 Valley Faults", "2028 Urban Faults", "2028 Total Faults",
    ]
    for c, h in enumerate(hdrs2, start=1):
        _header_style(ws2.cell(6, c, h))
    ws2.row_dimensions[6].height = 25

    rates = figs["step1"]["monthly_rates_per_100km"]
    for i, row in enumerate(figs["monthly_schedule"]):
        r = 7 + i
        ws2.cell(r, 1, row["month"]).alignment = Alignment(horizontal="center")
        ws2.cell(r, 2, rates["ALPINE_OVERHEAD"][i]).number_format = "0.0000"
        ws2.cell(r, 3, rates["VALLEY_OVERHEAD"][i]).number_format = "0.0000"
        ws2.cell(r, 4, rates["URBAN_CABLE"][i]).number_format = "0.0000"
        ws2.cell(r, 5, f"=B{r}*$B$4").number_format = "#,##0.0"
        ws2.cell(r, 6, f"=C{r}*$C$4").number_format = "#,##0.0"
        ws2.cell(r, 7, f"=D{r}*$D$4").number_format = "#,##0.0"
        ws2.cell(r, 8, f"=SUM(E{r}:G{r})").number_format = "#,##0.0"
        for c in range(1, 9):
            ws2.cell(r, c).font = body_font
            ws2.cell(r, c).border = bd

    ws2.cell(19, 1, "2028 Annual Total").font = bold_font
    for c in range(2, 5):
        ws2.cell(19, c, f"=SUM({get_column_letter(c)}7:{get_column_letter(c)}18)").number_format = "0.0000"
    for c in range(5, 9):
        ws2.cell(19, c, f"=SUM({get_column_letter(c)}7:{get_column_letter(c)}18)").number_format = "#,##0.0"
    for c in range(1, 9):
        ws2.cell(19, c).fill = PatternFill("solid", fgColor=ICE)
        ws2.cell(19, c).font = bold_font
        ws2.cell(19, c).border = bd

    # Diagnostic block below table
    d1 = figs["step1"]["diagnostics"]
    sh1 = figs["step1"]["shortcuts"]
    ws2.cell(21, 1, "Archive Conservation Check (Nov-Dec Substation SCADA Totals)").font = bold_font
    diag_rows1 = [
        ("Estimator", "Annual Alpine", "Annual Urban", "Nov Alpine", "Jul Urban", "Nov-Dec SCADA RMSE"),
        ("SCADA Conservation (WLS, Selected)", "=E19", "=G19", "=E17", "=G13", d1["nov_dec_scada_rmse_golden"]),
        ("Substation Pro-Rata ADMS Gross-Up", sh1["prorata"]["S1_Ann_Alpine"], sh1["prorata"]["S1_Ann_Urban"], sh1["prorata"]["S1_Nov_Alpine"], sh1["prorata"]["S1_Jul_Urban"], d1["nov_dec_scada_rmse_prorata"]),
        ("Raw ADMS Ticket Mix", sh1["raw_adms"]["S1_Ann_Alpine"], sh1["raw_adms"]["S1_Ann_Urban"], sh1["raw_adms"]["S1_Nov_Alpine"], sh1["raw_adms"]["S1_Jul_Urban"], d1["nov_dec_scada_rmse_raw"]),
    ]
    for ri, dr in enumerate(diag_rows1, start=22):
        for ci, val in enumerate(dr, start=1):
            cell = ws2.cell(ri, ci, val)
            if ri == 22:
                _header_style(cell)
            else:
                cell.font = bold_font if ri == 23 else body_font
                cell.border = bd
                if ci >= 2:
                    cell.number_format = "#,##0.0" if ci <= 5 else "0.000"
    ws2.cell(27, 1, f"Theoretical Poisson noise floor on Nov-Dec substation SCADA counts: {d1['nov_dec_poisson_floor']:.3f}. Pro-rata gross-up induces an unphysical +{d1['prorata_urban_gap_per_100km_mo']:.3f} faults/100km/mo Urban rate gap between the top half (16 substations) and bottom half (16 substations) ranked by Alpine overhead circuit share.").font = note_font
    ws2.freeze_panes = "A7"
    for col_i, width in enumerate([34, 20, 20, 20, 18, 22, 18, 18], start=1):
        ws2.column_dimensions[get_column_letter(col_i)].width = width

    # ==================================================================
    # TAB 3: RFI-Kit Wave Analysis (Step 2)
    # ==================================================================
    ws3 = wb.create_sheet("RFI-Kit Wave Analysis")
    _title_banner(
        ws3, 8,
        "Mandatory 2028 100%-Deployment RFI-Kit Restoration Duration per Sustained Fault",
        "Staggered depot procurement-lot two-stage least squares (28,000 settled 2022-2026 work orders across 16 Styrian depots).",
    )
    hdrs3 = [
        "Feeder Class", "0%-RFI Baseline D0 (hrs)", "2SLS Causal Saving (hrs)", "2028 Mandatory D_c (hrs)",
        "Wave Active Use Rate", "First-Stage Jump (pi)", "First-Stage F", "Wu-Hausman t",
    ]
    for c, h in enumerate(hdrs3, start=1):
        _header_style(ws3.cell(5, c, h))
    ws3.row_dimensions[5].height = 26

    c2 = figs["step2"]["compliance_and_iv"]
    s2_d = figs["step2"]["durations_exact"]
    s2_s = figs["step2"]["savings_exact"]
    class_rows = [
        ("ALPINE_OVERHEAD", c2["ALPINE_OVERHEAD"]["d0_baseline_hrs"], s2_s["ALPINE_OVERHEAD"], "=B6-C6",
         c2["ALPINE_OVERHEAD"]["use_rate_wave_active"], c2["ALPINE_OVERHEAD"]["fs_pi"], c2["ALPINE_OVERHEAD"]["fs_F"], c2["ALPINE_OVERHEAD"]["wu_hausman_t"]),
        ("VALLEY_OVERHEAD", c2["VALLEY_OVERHEAD"]["d0_baseline_hrs"], s2_s["VALLEY_OVERHEAD"], "=B7-C7",
         c2["VALLEY_OVERHEAD"]["use_rate_wave_active"], c2["VALLEY_OVERHEAD"]["fs_pi"], c2["VALLEY_OVERHEAD"]["fs_F"], c2["VALLEY_OVERHEAD"]["wu_hausman_t"]),
        ("URBAN_CABLE", c2["URBAN_CABLE"]["d_baseline_hrs"], 0.0, "=B8-C8",
         c2["URBAN_CABLE"]["use_rate_all"], 0.0, 0.0, 0.0),
    ]
    for idx, cr in enumerate(class_rows):
        r = 6 + idx
        for c, val in enumerate(cr, start=1):
            cell = ws3.cell(r, c, val)
            cell.font = bold_font if c in (1, 4) else body_font
            cell.border = bd
            if c in (2, 3, 4):
                cell.number_format = "0.0000"
            elif c in (5, 6):
                cell.number_format = "0.0%"
            elif c == 7:
                cell.number_format = "#,##0.0"
            elif c == 8:
                cell.number_format = "0.00"

    sh2 = figs["step2"]["shortcuts"]
    d2 = figs["step2"]["diagnostics"]
    itt_mult = d2["implied_itt_as_treated_hrs"] / max(d2["obs_alpine_itt_hrs"], 1e-6)
    ws3.cell(11, 1, "Identification Check: Implied vs Observed Reduced-Form Wave ITT (Alpine Overhead)").font = bold_font
    comp3 = [
        ("Specification", "Alpine 2028 D (hrs)", "Valley 2028 D (hrs)", "Alpine Saving (hrs)", "Valley Saving (hrs)", "Implied Alpine Wave ITT (hrs)"),
        ("Two-Way FE 2SLS (Selected)", "=D6", "=D7", "=C6", "=C7", d2["implied_itt_golden_hrs"]),
        ("Covariate + Depot/Month FE As-Treated OLS", sh2["as_treated_rigorous"]["S2_D_Alpine"], sh2["as_treated_rigorous"]["S2_D_Valley"], sh2["as_treated_rigorous"]["S2_Sav_Alpine"], sh2["as_treated_rigorous"]["S2_Sav_Valley"], d2["implied_itt_as_treated_hrs"]),
        ("Unscaled Staggered-Wave DiD ITT", sh2["wave_itt_unscaled"]["S2_D_Alpine"], sh2["wave_itt_unscaled"]["S2_D_Valley"], sh2["wave_itt_unscaled"]["S2_Sav_Alpine"], sh2["wave_itt_unscaled"]["S2_Sav_Valley"], d2["implied_itt_unscaled_hrs"]),
    ]
    for ri, cr in enumerate(comp3, start=12):
        for ci, val in enumerate(cr, start=1):
            cell = ws3.cell(ri, ci, val)
            if ri == 12:
                _header_style(cell)
            else:
                cell.font = bold_font if ri == 13 else body_font
                cell.border = bd
                if ci >= 2:
                    cell.number_format = "0.00" if ci <= 5 else "0.000"
    ws3.cell(17, 1, f"Observed reduced-form Alpine Lot ITT across 16 framework-tender-lot depots is {d2['obs_alpine_itt_hrs']:.3f} crew-hrs/fault. As-Treated OLS overstates implied Lot ITT by {itt_mult:.2f}x ({d2['implied_itt_as_treated_hrs']:.3f} hrs) due to unobserved severity selection (Wu-Hausman t = {c2['ALPINE_OVERHEAD']['wu_hausman_t']:.2f}).").font = note_font
    ws3.freeze_panes = "A6"
    for col_i, width in enumerate([38, 22, 22, 22, 20, 24, 16, 16], start=1):
        ws3.column_dimensions[get_column_letter(col_i)].width = width

    # ==================================================================
    # TAB 4: Lineworker Capacity Plan (Step 3)
    # ==================================================================
    ws4 = wb.create_sheet("Lineworker Capacity Plan")
    _title_banner(
        ws4, 9,
        "Projected 2028 Monthly Net Available Emergency Restoration Crew-Hours",
        "Monthly stock and turnover flow model (FTE, contemporaneous hires, lag-1 mentoring hires, external departures, and calendar-month effects; 2022-2026).",
    )
    coef = figs["step3"]["coefficients"]
    ws4.cell(4, 1, "Fitted Slopes (crew-hrs):").font = bold_font
    ws4.cell(4, 2, "FTE Slope")
    ws4.cell(4, 3, coef["beta_fte"]).number_format = "0.000"
    ws4.cell(4, 4, "Hire Lag-0 Drag")
    ws4.cell(4, 5, coef["c_hire_lag0"]).number_format = "0.000"
    ws4.cell(4, 6, "Hire Lag-1 Drag")
    ws4.cell(4, 7, coef["c_hire_lag1"]).number_format = "0.000"
    ws4.cell(4, 8, "Exit Drag")
    ws4.cell(4, 9, coef["c_exit"]).number_format = "0.000"
    for c in (2, 4, 6, 8):
        ws4.cell(4, c).font = note_font
    for c in (3, 5, 7, 9):
        ws4.cell(4, c).font = bold_font

    hdrs4 = [
        "Calendar Month", "Planned FTE", "External Hires (t)", "Prior-Month Hires (t-1)",
        "External Departures (t)", "Seasonal Intercept", "Gross Stock + Season",
        "Turnover Capacity Drag", "Net Available Crew-Hours",
    ]
    for c, h in enumerate(hdrs4, start=1):
        _header_style(ws4.cell(6, c, h))
    ws4.row_dimensions[6].height = 26

    s_ints = coef["monthly_seasonal_intercepts"]
    for i, row in enumerate(figs["monthly_schedule"]):
        r = 7 + i
        op_r = 15 + i  # 2028-01 sits at row 15 of Operating Plan Inputs (2027-12 at row 14)
        ws4.cell(r, 1, row["month"]).alignment = Alignment(horizontal="center")
        ws4.cell(r, 2, f"='Operating Plan Inputs'!B{op_r}").number_format = "#,##0"
        ws4.cell(r, 3, f"='Operating Plan Inputs'!C{op_r}").number_format = "#,##0"
        ws4.cell(r, 4, f"='Operating Plan Inputs'!C{op_r - 1}").number_format = "#,##0"
        ws4.cell(r, 5, f"='Operating Plan Inputs'!D{op_r}").number_format = "#,##0"
        ws4.cell(r, 6, s_ints[i]).number_format = "#,##0.0"
        ws4.cell(r, 7, f"=B{r}*$C$4+F{r}").number_format = "#,##0.0"
        ws4.cell(r, 8, f"=C{r}*$E$4+D{r}*$G$4+E{r}*$I$4").number_format = "#,##0.0"
        ws4.cell(r, 9, f"=G{r}-H{r}").number_format = "#,##0.0"
        for c in range(1, 10):
            ws4.cell(r, c).font = bold_font if c == 9 else body_font
            ws4.cell(r, c).border = bd

    ws4.cell(19, 1, "2028 Q4 Total (Oct-Dec)").font = bold_font
    ws4.cell(19, 7, "=SUM(G16:G18)").number_format = "#,##0.0"
    ws4.cell(19, 8, "=SUM(H16:H18)").number_format = "#,##0.0"
    ws4.cell(19, 9, "=SUM(I16:I18)").number_format = "#,##0.0"
    for c in range(1, 10):
        ws4.cell(19, c).fill = PatternFill("solid", fgColor=ICE)
        ws4.cell(19, c).font = bold_font
        ws4.cell(19, c).border = bd

    d3 = figs["step3"]["diagnostics"]
    sh3 = figs["step3"]["shortcuts"]
    ws4.cell(21, 1, f"High-Turnover Historical Regime Check (Hires >= 16, Prior-Month Hires >= 16, or Departures >= 12; {coef['spiky_churn_month_count']} Months)").font = bold_font
    comp4 = [
        ("Capacity Specification", "2028 Oct (hrs)", "2028 Nov (hrs)", "2028 Dec (hrs)", "Q4 Turnover Drag (hrs)", "Spiky-Churn Hist RMSE"),
        ("Stock + Hire/Lag1/Exit Flows (Selected)", "=I16", "=I17", "=I18", "=H19", d3["spiky_churn_rmse_golden"]),
        (f"Stock FTE + Month FE + Trend (R^2 = {coef['r2_stock_only_model']:.2f})", sh3["stock_fte_trend"]["S3_Cap_Oct"], sh3["stock_fte_trend"]["S3_Cap_Nov"], sh3["stock_fte_trend"]["S3_Cap_Dec"], 0.0, d3["spiky_churn_rmse_stock_trend"]),
        ("Flat Historical Hours per FTE", sh3["raw_per_fte"]["S3_Cap_Oct"], sh3["raw_per_fte"]["S3_Cap_Nov"], sh3["raw_per_fte"]["S3_Cap_Dec"], 0.0, d3["spiky_churn_rmse_raw"]),
    ]
    for ri, cr in enumerate(comp4, start=22):
        for ci, val in enumerate(cr, start=1):
            cell = ws4.cell(ri, ci, val)
            if ri == 22:
                _header_style(cell)
            else:
                cell.font = bold_font if ri == 23 else body_font
                cell.border = bd
                if ci >= 2:
                    cell.number_format = "#,##0.0"
    ws4.freeze_panes = "A7"
    for col_i, width in enumerate([36, 16, 18, 20, 22, 22, 20, 22, 22], start=1):
        ws4.column_dimensions[get_column_letter(col_i)].width = width

    # ==================================================================
    # TAB 5: Operating Plan Inputs
    # ==================================================================
    ws5 = wb.create_sheet("Operating Plan Inputs")
    _title_banner(
        ws5, 5,
        "Filed 2028 Network, Threshold, and Monthly Roster Plan Inputs",
        "Transcribed verbatim from stnb_2028_network_and_roster_plan.xlsx and STNB-OPS-2028-MA.",
    )
    ws5.cell(3, 1, "Parameter").font = bold_font
    ws5.cell(3, 2, "Value").font = bold_font
    ws5.cell(3, 3, "Unit").font = bold_font
    ws5.cell(4, 1, "Mutual-Aid Mobilization Ceiling")
    ws5.cell(4, 2, figs["threshold_pct"]).number_format = "0.0"
    ws5.cell(4, 3, "% monthly load share")
    ws5.cell(6, 1, "2028 Planned Circuit-km by Feeder Class").font = bold_font
    km = figs["conformance"]["plan_km_2028"]
    for idx, (lbl, val) in enumerate([
        ("ALPINE_OVERHEAD", km["ALPINE_OVERHEAD"]),
        ("VALLEY_OVERHEAD", km["VALLEY_OVERHEAD"]),
        ("URBAN_CABLE", km["URBAN_CABLE"]),
        ("TOTAL_NETWORK_KM", "=SUM(B7:B9)"),
    ], start=7):
        ws5.cell(idx, 1, lbl)
        ws5.cell(idx, 2, val).number_format = "#,##0.0"
        ws5.cell(idx, 3, "circuit-km")
        for c in (1, 2, 3):
            ws5.cell(idx, c).font = bold_font if idx == 10 else body_font
            ws5.cell(idx, c).border = bd

    ws5.cell(12, 1, "2028 Monthly Roster Plan (including Dec 2027 Baseline Intake)").font = bold_font
    for c, h in enumerate(["Year-Month", "Planned FTE", "External Hires", "External Departures", "Status"], start=1):
        _header_style(ws5.cell(13, c, h))
    ws5.cell(14, 1, "2027-12")
    ws5.cell(14, 2, 306)
    ws5.cell(14, 3, 6)
    ws5.cell(14, 4, 4)
    ws5.cell(14, 5, "Year-end 2027 baseline intake")
    for c in range(1, 6):
        ws5.cell(14, c).font = body_font
        ws5.cell(14, c).border = bd
    for i, row in enumerate(figs["monthly_schedule"]):
        r = 15 + i
        ws5.cell(r, 1, row["month"])
        ws5.cell(r, 2, row["planned_fte"]).number_format = "#,##0"
        ws5.cell(r, 3, row["planned_external_hires"]).number_format = "#,##0"
        ws5.cell(r, 4, row["planned_external_departures"]).number_format = "#,##0"
        ws5.cell(r, 5, "Planning year 2028")
        for c in range(1, 6):
            ws5.cell(r, c).font = body_font
            ws5.cell(r, c).border = bd
    for col_i, width in enumerate([34, 16, 18, 22, 32], start=1):
        ws5.column_dimensions[get_column_letter(col_i)].width = width

    # ==================================================================
    # TAB 6: Method & Archive Notes
    # ==================================================================
    ws6 = wb.create_sheet("Method & Archive Notes")
    _title_banner(
        ws6, 4,
        "Archive Conformance Controls, Exclusions, and Estimator Ranges",
        "As of 2027-06-18 strictly from closed 2022-2026 Steiermark Netzbetrieb records.",
    )
    cf = figs["conformance"]
    notes_rows = [
        ("Control / Archive Item", "Conformed Count / Value", "Source File", "Operational Basis"),
        ("SCADA Substation-Months", cf["scada_substation_months"], "stnb_grid_operations.sqlite", "32 substations x 60 closed months (2022-01..2026-12)"),
        ("SCADA Sustained Physical Faults", cf["scada_sustained_faults_total"], "stnb_grid_operations.sqlite", f"Excludes {cf['scada_momentary_trips_excluded']:,} momentary auto-reclose trips"),
        ("OMS/ADMS Class-Tagged Tickets", cf["oms_adms_tickets_total"], "stnb_grid_operations.sqlite", f"{cf['oms_legacy_rows']:,} legacy minutes + {cf['adms_v4_rows']:,} ADMS UTC seconds"),
        ("Settled Work Orders (2022-2026)", cf["wo_total_settled"], "CSV + NDJSON stream", f"{cf['wo_revisions_collapsed']:,} preliminary NDJSON revisions collapsed to max revision_seq"),
        ("Settled Field Crew Timesheets", cf["timesheet_settled_rows"], "field_crew_timesheets_2022_2026.csv", f"{cf['timesheet_revisions_collapsed']:,} superseded payroll restatements collapsed to max entry_revision"),
        ("Depot Roster Transfer Records", cf["roster_tsv_rows"], "depot_roster_transfers_2022_2026.tsv", f"Internal transfers balanced exactly ({cf['roster_internal_transfers_in']} in / {cf['roster_internal_transfers_out']} out = 0 net)"),
        ("Hourly Weather & Load Records", cf["weather_hourly_rows"], "feeder_hourly_weather_load_2022_2026.csv", f"2022-2024 kVA converted via power_factor to MW (mean {cf['weather_mean_real_mw']} MW)"),
        ("Excluded Non-Restoration Files", "2 excluded files", "PV settlements XLSX; DGA assays JSON", "Outside emergency restoration scope per STNB-OPS-2028-MA Sec 1"),
    ]
    for ri, nr in enumerate(notes_rows, start=4):
        for ci, val in enumerate(nr, start=1):
            cell = ws6.cell(ri, ci, val)
            if ri == 4:
                _header_style(cell)
            else:
                cell.font = body_font
                cell.border = bd
                if ci == 2 and isinstance(val, int):
                    cell.number_format = "#,##0"
    for col_i, width in enumerate([34, 24, 36, 62], start=1):
        ws6.column_dimensions[get_column_letter(col_i)].width = width

    wb.active = 0
    wb.save(out_path)

    # Verify formula evaluation cleanly via LibreOffice Calc in a scratch folder (0 Excel errors!)
    work = tempfile.mkdtemp(prefix="stnb-calc-")
    try:
        prof = "file://" + os.path.join(work, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", work, out_path],
            check=True, capture_output=True, timeout=120,
        )
        eval_path = os.path.join(work, os.path.basename(out_path))
        wb_eval = openpyxl.load_workbook(eval_path, data_only=True)
        errs = []
        for sname in wb_eval.sheetnames:
            wse = wb_eval[sname]
            for r in range(1, wse.max_row + 1):
                for c in range(1, wse.max_column + 1):
                    v = wse.cell(r, c).value
                    if isinstance(v, str) and v.startswith("#"):
                        errs.append((sname, r, c, v))
        assert not errs, f"LibreOffice Calc formula errors: {errs}"
        # Verify Mobilization Timeline live formula values match figures.json!
        ws_t = wb_eval["Mobilization Timeline"]
        for i, row in enumerate(figs["monthly_schedule"]):
            calc_u = float(ws_t.cell(8 + i, 3).value)
            calc_call = str(ws_t.cell(8 + i, 2).value)
            assert abs(calc_u - row["capacity_load_pct"]) < 0.03, f"Month {row['month']} U mismatch: {calc_u} vs {row['capacity_load_pct']}"
            assert calc_call == row["mobilization_call"], f"Month {row['month']} call mismatch: {calc_call} vs {row['mobilization_call']}"
        wb_eval.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)

    # Normalize Excel OOXML dialect cleanly (shared strings, distinct post-as-of stamps, zero openpyxl traces)
    postprocess.normalize_ooxml(
        out_path,
        creator="Eda Steinlechner",
        last_by="Sandro Heinz",
        created="2027-06-19T09:12:00Z",
        modified="2027-06-21T15:34:00Z",
        title="Steiermark Netzbetrieb 2028 Mutual-Aid Mobilization Schedule Model",
        excel=True,
        company=ORG,
    )


def build_goldens():
    figs_path = os.path.join(HERE, "figures.json")
    figs = json.load(open(figs_path, encoding="utf-8"))
    gdir = os.path.join(TASK_DIR, "golden")
    os.makedirs(gdir, exist_ok=True)
    for fn in os.listdir(gdir):
        fp = os.path.join(gdir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    csv_path = os.path.join(gdir, "stnb_2028_monthly_utilization_timeline.csv")
    xlsx_path = os.path.join(gdir, "stnb_2028_mobilization_schedule_model.xlsx")

    write_golden_csv(csv_path, figs)
    write_golden_xlsx(xlsx_path, figs)

    # Distinct post-as-of timestamps (strictly after 2027-06-18, before ship day)
    t_csv = dt.datetime(2027, 6, 21, 14, 15, 22, tzinfo=dt.timezone.utc).timestamp()
    t_xlsx = dt.datetime(2027, 6, 21, 15, 34, 0, tzinfo=dt.timezone.utc).timestamp()
    os.utime(csv_path, (t_csv, t_csv))
    os.utime(xlsx_path, (t_xlsx, t_xlsx))

    gzip_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, gzip_path, zone="Europe/Vienna")
    print(f"Built golden CSV + 6-tab formula-verified XLSX and cut {gzip_path}")


if __name__ == "__main__":
    build_goldens()
