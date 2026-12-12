#!/usr/bin/env python3
"""
task22/generator/goldens.py
===========================
Builds the two golden deliverables for Pohjanmaa Alueverkko Oy under task22/golden/
strictly from task22/generator/figures.json:
  1. pohjanmaa_2028_overhaul_schedule.csv
  2. pohjanmaa_2028_asset_risk_workbook.xlsx

Normalizes the OOXML workbook through house writers/postprocess.py (shared strings,
Excel dialect, distinct timestamps, clean docProps), stamps distinct post-as-of
mtimes, and packages deterministic task22/target.zip and task22/golden.zip using
Europe/Helsinki local clock.
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402

DISTRICTS = ["Kajaani", "Kokkola", "Kuopio", "Oulu", "Rovaniemi", "Vaasa"]

CSV_NAME = "pohjanmaa_2028_overhaul_schedule.csv"
XLSX_NAME = "pohjanmaa_2028_asset_risk_workbook.xlsx"

DISPOSITIONS = {
    "Spring 2028": "Allocate priority Spring 2028 overhaul window with pre-staged spare transformers and rigs.",
    "Autumn 2028": "Schedule standard Autumn 2028 overhaul outage slot and regional mobile crew.",
    "Defer 2029": "Standard preventive upkeep only; defer major substation outage slot to 2029.",
}

# Distinct post-as-of (2027-04-12) golden timestamps (UTC)
XLSX_CREATED = "2027-04-13T09:18:00Z"
XLSX_MODIFIED = "2027-04-14T14:42:00Z"
CSV_MODIFIED_DT = dt.datetime(2027, 4, 14, 14, 51, 12, tzinfo=dt.timezone.utc)


def _styles():
    thin = Side(border_style="thin", color="CBD5E1")
    med_navy = Side(border_style="medium", color="163A5F")
    dbl = Side(border_style="double", color="163A5F")
    return {
        "title": Font(name="Calibri", size=14, bold=True, color="163A5F"),
        "subtitle": Font(name="Calibri", size=10, italic=True, color="475569"),
        "sec": Font(name="Calibri", size=11, bold=True, color="163A5F"),
        "hdr": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "txt": Font(name="Calibri", size=10, color="1E293B"),
        "txt_b": Font(name="Calibri", size=10, bold=True, color="1E293B"),
        "note": Font(name="Calibri", size=9.5, italic=True, color="334155"),
        "fill_hdr": PatternFill("solid", fgColor="163A5F"),
        "fill_sub": PatternFill("solid", fgColor="E2E8F0"),
        "fill_alt": PatternFill("solid", fgColor="F8FAFC"),
        "fill_tot": PatternFill("solid", fgColor="EAF1F8"),
        "fill_spring": PatternFill("solid", fgColor="FDE8E8"),
        "fill_autumn": PatternFill("solid", fgColor="FEF3C7"),
        "fill_defer": PatternFill("solid", fgColor="DCFCE7"),
        "font_spring": Font(name="Calibri", size=10, bold=True, color="991B1B"),
        "font_autumn": Font(name="Calibri", size=10, bold=True, color="92400E"),
        "font_defer": Font(name="Calibri", size=10, bold=True, color="166534"),
        "b_cell": Border(left=thin, right=thin, top=thin, bottom=thin),
        "b_hdr": Border(left=thin, right=thin, top=med_navy, bottom=med_navy),
        "b_tot": Border(left=thin, right=thin, top=thin, bottom=dbl),
        "al_l": Alignment(horizontal="left", vertical="center", wrap_text=True),
        "al_c": Alignment(horizontal="center", vertical="center", wrap_text=True),
        "al_r": Alignment(horizontal="right", vertical="center"),
    }


def _style_header_row(ws, row_idx, headers, st):
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=row_idx, column=ci, value=h)
        c.font = st["hdr"]
        c.fill = st["fill_hdr"]
        c.border = st["b_hdr"]
        c.alignment = st["al_c"]
    ws.row_dimensions[row_idx].height = 26


def _autofit(ws, widths):
    for col_idx, w in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = w
    ws.views.sheetView[0].showGridLines = True


def _write_csv(golden_dir, fig):
    out_path = os.path.join(golden_dir, CSV_NAME)
    hdr = [
        "district", "regional_lead", "overhaul_window_2028",
        "projected_total_mwh_yr", "e1_xfmr_thermal_mwh", "e2_conductor_sag_mwh",
        "e3_breaker_switching_mwh", "e4_cable_joint_mwh",
        "margin_vs_420_mwh", "margin_vs_620_mwh", "dispatch_commitment",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for d in DISTRICTS:
            s = fig["schedule"][d]
            e1 = fig["step1_golden"][d]
            e2 = fig["step2_golden"][d]
            e3 = fig["step3_golden"][d]
            e4 = fig["step4_golden"][d]
            tot = round(e1 + e2 + e3 + e4, 2)
            w.writerow([
                d, s["regional_lead"], s["window"],
                f"{tot:.2f}", f"{e1:.2f}", f"{e2:.2f}", f"{e3:.2f}", f"{e4:.2f}",
                f"{tot - 420.0:.2f}", f"{tot - 620.0:.2f}",
                DISPOSITIONS[s["window"]],
            ])
    return out_path


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    st = _styles()

    # -----------------------------------------------------------------------
    # Sheet 1 (Opening Tab): Overhaul_Schedule
    # -----------------------------------------------------------------------
    ws = wb.active
    ws.title = "Overhaul_Schedule"
    ws["A1"] = "Pohjanmaa Alueverkko Oy: 2028 Regional Substation Overhaul Schedule"
    ws["A1"].font = st["title"]
    ws["A2"] = "Directive PAV-OPS-2028-11 | Closed Archives through 31 December 2026 | Evaluated 12 April 2027"
    ws["A2"].font = st["subtitle"]
    ws["A3"] = (
        "Recommendation: Schedule priority Spring 2028 overhauls for Kokkola, Oulu, and Vaasa; "
        "Autumn 2028 overhauls for Kajaani and Rovaniemi; and Defer Kuopio to 2029."
    )
    ws["A3"].font = st["txt_b"]
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 18
    ws.row_dimensions[3].height = 22

    # Threshold parameters box (cells B5, D5)
    ws["A5"] = "Defer Upper Threshold (MWh/yr)"
    ws["A5"].font = st["txt_b"]
    ws["B5"] = 420.0
    ws["B5"].number_format = "0.0"
    ws["B5"].font = st["txt_b"]
    ws["C5"] = "Spring Priority Floor (MWh/yr)"
    ws["C5"].font = st["txt_b"]
    ws["D5"] = 620.0
    ws["D5"].number_format = "0.0"
    ws["D5"].font = st["txt_b"]

    hdr1 = [
        "District", "Regional Lead", "E1 Transformer Thermal (MWh/yr)",
        "E2 Conductor Sag (MWh/yr)", "E3 Breaker Switching (MWh/yr)",
        "E4 Cable Joint (MWh/yr)", "Projected 2028 Total (MWh/yr)",
        "Margin vs 420.0", "Margin vs 620.0", "2028 Overhaul Window",
        "14^4 Cartesian Range (MWh/yr)", "Operational Dispatch Commitment",
    ]
    _style_header_row(ws, 7, hdr1, st)

    for idx, d in enumerate(DISTRICTS):
        r = 8 + idx
        s = fig["schedule"][d]
        lo_c, hi_c = s["total_cartesian_range"]
        ws.cell(r, 1, d).alignment = st["al_l"]
        ws.cell(r, 2, s["regional_lead"]).alignment = st["al_l"]
        # Live cross-sheet links to each subsystem's calculation row (row 6 + idx on each subsystem tab)
        ws.cell(r, 3, f"=Transformer_Thermal!M{6 + idx}")
        ws.cell(r, 4, f"=Conductor_Sag!G{6 + idx}")
        ws.cell(r, 5, f"=Breaker_Wear!I{6 + idx}")
        ws.cell(r, 6, f"=Cable_Joints!M{6 + idx}")
        ws.cell(r, 7, f"=SUM(C{r}:F{r})")
        ws.cell(r, 8, f"=G{r}-$B$5")
        ws.cell(r, 9, f"=G{r}-$D$5")
        ws.cell(r, 10, f'=IF(G{r}>=$D$5,"Spring 2028",IF(G{r}>=$B$5,"Autumn 2028","Defer 2029"))')
        ws.cell(r, 11, f"{lo_c:.2f} to {hi_c:.2f}")
        ws.cell(r, 12, DISPOSITIONS[s["window"]])

        for ci in range(1, 13):
            c = ws.cell(r, ci)
            c.border = st["b_cell"]
            if ci in (1, 2, 12):
                c.font = st["txt_b"] if ci == 1 else st["txt"]
                c.alignment = st["al_l"]
            elif ci == 11:
                c.font = st["txt"]
                c.alignment = st["al_c"]
            elif ci == 10:
                c.alignment = st["al_c"]
                if s["window"] == "Spring 2028":
                    c.fill = st["fill_spring"]
                    c.font = st["font_spring"]
                elif s["window"] == "Autumn 2028":
                    c.fill = st["fill_autumn"]
                    c.font = st["font_autumn"]
                else:
                    c.fill = st["fill_defer"]
                    c.font = st["font_defer"]
            else:
                c.font = st["txt_b"] if ci == 7 else st["txt"]
                c.alignment = st["al_r"]
                c.number_format = "+#,##0.00;-#,##0.00;0.00" if ci in (8, 9) else "#,##0.00"
            if ci != 10 and idx % 2 == 1:
                c.fill = st["fill_alt"]
        ws.row_dimensions[r].height = 24

    # Portfolio Total Row (row 14)
    rt = 14
    ws.cell(rt, 1, "Network Total")
    ws.cell(rt, 2, "6 Districts")
    for ci, col_l in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        ws.cell(rt, ci, f"=SUM({col_l}8:{col_l}13)")
    ws.cell(rt, 10, "3 Spring / 2 Autumn / 1 Defer")
    ws.cell(rt, 11, f"0 / {fig['cartesian']['total_combinations']:,} flips")
    ws.cell(rt, 12, f"Min Cartesian margin {fig['cartesian']['min_margin_mwh']:.2f} MWh/yr; 0/8 forcing flips")
    for ci in range(1, 13):
        c = ws.cell(rt, ci)
        c.fill = st["fill_tot"]
        c.border = st["b_tot"]
        c.font = st["txt_b"]
        if ci in (3, 4, 5, 6, 7):
            c.alignment = st["al_r"]
            c.number_format = "#,##0.00"
        elif ci in (10, 11):
            c.alignment = st["al_c"]
        else:
            c.alignment = st["al_l"]
    ws.row_dimensions[rt].height = 24

    ws["A16"] = "Decision Stability & Governance Notes"
    ws["A16"].font = st["sec"]
    notes1 = [
        "1. Additive identity: Projected 2028 Total = E1 + E2 + E3 + E4 across mutually exclusive asset subsystems (Directive PAV-OPS-2028-11 Section 1).",
        f"2. Cross-method robustness: Across all {fig['cartesian']['total_combinations']:,} Cartesian combinations of 14 defensible estimators per subsystem, 0 district window assignments change (minimum threshold clearance {fig['cartesian']['min_margin_mwh']:.2f} MWh/yr).",
        "3. Perturbation stability: Shifting each subsystem's analytical adjustment by +/-20% produces 0/8 schedule changes across all six districts.",
        "4. Non-reliability exclusions: Substation perimeter security patrol logs (540 rows) and winter access-road snow clearing invoices (420 rows) are excluded from outage energy accounting.",
    ]
    for j, txt in enumerate(notes1):
        ws.cell(17 + j, 1, txt).font = st["note"]
    _autofit(ws, {1: 15, 2: 18, 3: 18, 4: 18, 5: 18, 6: 18, 7: 19, 8: 15, 9: 15, 10: 18, 11: 22, 12: 46})

    # -----------------------------------------------------------------------
    # Sheet 2: Transformer_Thermal (E1)
    # -----------------------------------------------------------------------
    ws1 = wb.create_sheet("Transformer_Thermal")
    ws1["A1"] = "Step 1 (E1): Power Transformer Thermal-Overload Outage Exposure"
    ws1["A1"].font = st["title"]
    ws1["A2"] = "Structural anchoring decompression of legacy oil-relay reviews using blind fiber-optic pilot slopes (2023-2026 closed archive)"
    ws1["A2"].font = st["subtitle"]
    hdr_s1 = [
        "District", "Episodes", "Pilot Audits", "Legacy Audited", "Pilot Slope k_d",
        "Pilot Resid SD", "Legacy Mean y", "Legacy Var y", "Decomp Mean mu_leg",
        "Decomp SD sig_leg", "Legacy Mult", "Pilot 4yr MWh", "Projected E1 (MWh/yr)",
        "4yr Legacy SCADA MWh", "2028 Load Scale", "Band Low", "Band High",
    ]
    _style_header_row(ws1, 5, hdr_s1, st)
    for idx, d in enumerate(DISTRICTS):
        r = 6 + idx
        p = fig["step1_params"][d]
        b_lo, b_hi = fig["step1_bands"][d]
        ws1.cell(r, 1, d)
        ws1.cell(r, 2, p["n_episodes"])
        ws1.cell(r, 3, p["n_pilot"])
        ws1.cell(r, 4, p["n_leg_audited"])
        ws1.cell(r, 5, p["k_hat"])
        ws1.cell(r, 6, p["sig_rev"])
        ws1.cell(r, 7, p["mu_y_leg"])
        ws1.cell(r, 8, p["var_y_leg"])
        ws1.cell(r, 9, f"=G{r}/E{r}")
        ws1.cell(r, 10, f"=SQRT(MAX((H{r}-F{r}^2)/(E{r}^2),0))")
        ws1.cell(r, 11, f"=EXP(I{r}+0.5*J{r}^2)")
        ws1.cell(r, 12, p["pil_sum_4yr"])
        ws1.cell(r, 13, f"=((L{r}+N{r}*K{r})/4)*O{r}")
        ws1.cell(r, 14, p["leg_scada_4yr"])
        ws1.cell(r, 15, p["scale_2028"])
        ws1.cell(r, 16, b_lo)
        ws1.cell(r, 17, b_hi)
        for ci in range(1, 18):
            c = ws1.cell(r, ci)
            c.border = st["b_cell"]
            c.font = st["txt_b"] if ci in (1, 13) else st["txt"]
            c.alignment = st["al_l"] if ci == 1 else st["al_r"]
            if ci in (2, 3, 4):
                c.number_format = "#,##0"
            elif ci in (5, 6, 7, 8, 9, 10, 11):
                c.number_format = "0.0000"
            elif ci == 15:
                c.number_format = "0.00"
            elif ci >= 12:
                c.number_format = "#,##0.00"
            if idx % 2 == 1:
                c.fill = st["fill_alt"]
    ws1.cell(12, 1, "Total / Pool").font = st["txt_b"]
    ws1.cell(12, 13, "=SUM(M6:M11)").font = st["txt_b"]
    ws1.cell(12, 13).number_format = "#,##0.00"
    ws1.cell(12, 13).fill = st["fill_tot"]
    ws1.cell(12, 13).border = st["b_tot"]

    # Rival comparison block on Sheet 2
    ws1["A14"] = "Step 1 Route Comparison (MWh/yr)"
    ws1["A14"].font = st["sec"]
    _style_header_row(ws1, 15, ["District", "Golden (Structural)", "Raw Engineer Review", "Pilot Inverse OLS", "Pilot Ratio", "Pooled k (No Var)"], st)
    for idx, d in enumerate(DISTRICTS):
        r = 16 + idx
        ws1.cell(r, 1, d).font = st["txt_b"]
        ws1.cell(r, 2, f"=M{6 + idx}")
        ws1.cell(r, 3, fig["step1_routes"]["raw_review"][d])
        ws1.cell(r, 4, fig["step1_routes"]["pilot_inv_ols"][d])
        ws1.cell(r, 5, fig["step1_routes"]["pilot_ratio"][d])
        ws1.cell(r, 6, fig["step1_routes"]["pooled_k_novar"][d])
        for ci in range(1, 7):
            c = ws1.cell(r, ci)
            c.border = st["b_cell"]
            if ci > 1:
                c.font = st["txt"]
                c.alignment = st["al_r"]
                c.number_format = "#,##0.00"
    _autofit(ws1, {i: 15 for i in range(1, 18)})

    # -----------------------------------------------------------------------
    # Sheet 3: Conductor_Sag (E2)
    # -----------------------------------------------------------------------
    ws2 = wb.create_sheet("Conductor_Sag")
    ws2["A1"] = "Step 2 (E2): 110/220 kV Overhead Conductor Thermal-Sag Exposure"
    ws2["A1"].font = st["title"]
    ws2["A2"] = "Log-linear panel with Duan smearing using nominal-tap-centered sending-busbar phase-angle flow polarity (2021-2026)"
    ws2["A2"].font = st["subtitle"]
    hdr_s2 = [
        "District", "Active Spans", "Export Polarity (%)", "Mean Signed (r * Shift)",
        "Mean |2028 Shift| (%)", "District FE (log)", "Projected E2 (MWh/yr)",
        "Band Low", "Band High", "Unsigned Gamma (Wrong)", "Raw Angle Join (Wrong)",
    ]
    _style_header_row(ws2, 5, hdr_s2, st)
    c2 = fig["step2_coefs"]
    for idx, d in enumerate(DISTRICTS):
        r = 6 + idx
        rs = fig["step2_reg_summary"][d]
        b_lo, b_hi = fig["step2_bands"][d]
        ws2.cell(r, 1, d)
        ws2.cell(r, 2, rs["n_spans"])
        ws2.cell(r, 3, rs["pct_export_polarity"] / 100.0)
        ws2.cell(r, 4, rs["mean_r_shift_2028"])
        ws2.cell(r, 5, rs["mean_abs_shift_2028"])
        ws2.cell(r, 6, c2["district_fe"][d])
        ws2.cell(r, 7, fig["step2_golden"][d])
        ws2.cell(r, 8, b_lo)
        ws2.cell(r, 9, b_hi)
        ws2.cell(r, 10, fig["step2_routes"]["unsigned_gamma"][d])
        ws2.cell(r, 11, fig["step2_routes"]["raw_angle_join"][d])
        for ci in range(1, 12):
            c = ws2.cell(r, ci)
            c.border = st["b_cell"]
            c.font = st["txt_b"] if ci in (1, 7) else st["txt"]
            c.alignment = st["al_l"] if ci == 1 else st["al_r"]
            if ci == 2:
                c.number_format = "#,##0"
            elif ci == 3:
                c.number_format = "0.0%"
            elif ci in (4, 5, 6):
                c.number_format = "0.0000"
            elif ci >= 7:
                c.number_format = "#,##0.00"
            if idx % 2 == 1:
                c.fill = st["fill_alt"]
    ws2.cell(12, 1, "Total").font = st["txt_b"]
    ws2.cell(12, 7, "=SUM(G6:G11)").font = st["txt_b"]
    ws2.cell(12, 7).number_format = "#,##0.00"
    ws2.cell(12, 7).fill = st["fill_tot"]
    ws2.cell(12, 7).border = st["b_tot"]

    ws2["A14"] = "Fitted Panel Regression Coefficients (2021-2026, n = 7,200 span-years)"
    ws2["A14"].font = st["sec"]
    _style_header_row(ws2, 15, ["Parameter", "Estimate"], st)
    p2_rows = [
        ("220 kV Voltage Indicator", c2["beta_kv220"]),
        ("Conductor Age (per year)", c2["beta_age"]),
        ("log(Span Length km)", c2["beta_log_len"]),
        ("Signed Flow-Polarity Interaction (r_hat * shift)", c2["beta_signed_r_shift"]),
        ("Unsigned Magnitude |shift|", c2["beta_abs_shift"]),
        ("Duan Smearing Factor", c2["duan_smear"]),
        ("Milliradian Telemetry Rows Converted to Degrees", c2["mrad_rows_converted"]),
    ]
    for j, (lbl, val) in enumerate(p2_rows):
        ws2.cell(16 + j, 1, lbl).border = st["b_cell"]
        c = ws2.cell(16 + j, 2, val)
        c.border = st["b_cell"]
        c.alignment = st["al_r"]
        c.number_format = "#,##0" if isinstance(val, int) else "0.000000"
    _autofit(ws2, {1: 42, 2: 16, 3: 18, 4: 20, 5: 18, 6: 16, 7: 19, 8: 14, 9: 14, 10: 20, 11: 20})

    # -----------------------------------------------------------------------
    # Sheet 4: Breaker_Wear (E3)
    # -----------------------------------------------------------------------
    ws3 = wb.create_sheet("Breaker_Wear")
    ws3["A1"] = "Step 3 (E3): MV Circuit-Breaker Switching-Failure Exposure"
    ws3["A1"].font = st["title"]
    ws3["A2"] = "Quasi-Poisson GLM on transaction-grain post-service contact-dress kA and spring-recharge switching cycle accruals"
    ws3["A2"].font = st["subtitle"]
    hdr_s3 = [
        "District", "Active Breakers", "Mean Depot Snapshot", "Mean Post-Svc Contact (kA)",
        "Mean Post-Svc Spring (cyc)", "Mean Days Since Contact Svc", "Mean Days Since Spring Svc",
        "2028 Duty Scale", "Projected E3 (MWh/yr)", "Band Low", "Band High",
        "Static Annual Agg (Wrong)", "Contact-Only (Wrong)",
    ]
    _style_header_row(ws3, 5, hdr_s3, st)
    for idx, d in enumerate(DISTRICTS):
        r = 6 + idx
        fs = fig["step3_fleet_summary"][d]
        b_lo, b_hi = fig["step3_bands"][d]
        ws3.cell(r, 1, d)
        ws3.cell(r, 2, fs["n_breakers"])
        ws3.cell(r, 3, fs["mean_w_snap"])
        ws3.cell(r, 4, fs["mean_a_contact_ka"])
        ws3.cell(r, 5, fs["mean_a_spring_cyc"])
        ws3.cell(r, 6, fs["mean_elap_c_days"])
        ws3.cell(r, 7, fs["mean_elap_s_days"])
        ws3.cell(r, 8, fs["scale_2028"])
        ws3.cell(r, 9, fig["step3_golden"][d])
        ws3.cell(r, 10, b_lo)
        ws3.cell(r, 11, b_hi)
        ws3.cell(r, 12, fig["step3_routes"]["static_agg"][d])
        ws3.cell(r, 13, fig["step3_routes"]["contact_only"][d])
        for ci in range(1, 14):
            c = ws3.cell(r, ci)
            c.border = st["b_cell"]
            c.font = st["txt_b"] if ci in (1, 9) else st["txt"]
            c.alignment = st["al_l"] if ci == 1 else st["al_r"]
            if ci == 2:
                c.number_format = "#,##0"
            elif ci == 3:
                c.number_format = "0.0000"
            elif ci in (6, 7):
                c.number_format = "0.0"
            elif ci >= 4:
                c.number_format = "#,##0.00"
            if idx % 2 == 1:
                c.fill = st["fill_alt"]
    ws3.cell(12, 1, "Total").font = st["txt_b"]
    ws3.cell(12, 9, "=SUM(I6:I11)").font = st["txt_b"]
    ws3.cell(12, 9).number_format = "#,##0.00"
    ws3.cell(12, 9).fill = st["fill_tot"]
    ws3.cell(12, 9).border = st["b_tot"]

    c3 = fig["step3_coefs"]
    ws3["A14"] = "Fitted Quasi-Poisson GLM Coefficients (2022-2025 Cohorts, n = 9,600 breaker-years)"
    ws3["A14"].font = st["sec"]
    _style_header_row(ws3, 15, ["Parameter", "Estimate"], st)
    p3_rows = [
        ("Depot Wear Snapshot (w_snap)", c3["beta_w_snap"]),
        ("Post-Service Contact-Dress Fault Current (per kA)", c3["beta_a_contact"]),
        ("Post-Service Spring-Recharge Switching Cycles (per cycle)", c3["beta_a_spring"]),
        ("Breaker Age (per year)", c3["beta_age"]),
        ("Heavy-Fault Duty Class Indicator", c3["beta_heavy"]),
    ] + [(f"District FE: {d}", c3["district_fe"][d]) for d in DISTRICTS]
    for j, (lbl, val) in enumerate(p3_rows):
        ws3.cell(16 + j, 1, lbl).border = st["b_cell"]
        c = ws3.cell(16 + j, 2, val)
        c.border = st["b_cell"]
        c.alignment = st["al_r"]
        c.number_format = "0.000000"
    _autofit(ws3, {1: 46, **{i: 17 for i in range(2, 14)}})

    # -----------------------------------------------------------------------
    # Sheet 5: Cable_Joints (E4)
    # -----------------------------------------------------------------------
    ws4 = wb.create_sheet("Cable_Joints")
    ws4["A1"] = "Step 4 (E4): Underground 20 kV Cable-Joint Insulation Exposure"
    ws4["A1"].font = st["title"]
    ws4["A2"] = "4-state quarterly HMM deconvolution of 2026 district-specific symmetric partial-discharge grading noise"
    ws4["A2"].font = st["subtitle"]

    hp = fig["step4_hist_params"]
    # Put latent failure means mu_z_hat in row 3 (H3:K3) so E4 formula uses live SUMPRODUCT!
    ws4["G3"] = "Latent State Failure Rate (MWh/joint/yr):"
    ws4["G3"].font = st["txt_b"]
    for k in range(4):
        c = ws4.cell(3, 8 + k, hp["mu_z_hat"][k])
        c.font = st["txt_b"]
        c.number_format = "0.00000"
        c.fill = st["fill_sub"]
        c.border = st["b_cell"]

    hdr_s4 = [
        "District", "Active Joints", "Est 2026 Noise eps", "Obs Q4 G1", "Obs Q4 G2",
        "Obs Q4 G3", "Obs Q4 G4", "Latent Q4 G1", "Latent Q4 G2", "Latent Q4 G3",
        "Latent Q4 G4", "2028 Exp Scale", "Projected E4 (MWh/yr)",
        "Band Low", "Band High", "Raw Q4 (Wrong)", "Q1-Q4 Traj OLS (Wrong)",
    ]
    _style_header_row(ws4, 5, hdr_s4, st)
    for idx, d in enumerate(DISTRICTS):
        r = 6 + idx
        hs = fig["step4_hmm_summary"][d]
        b_lo, b_hi = fig["step4_bands"][d]
        ws4.cell(r, 1, d)
        ws4.cell(r, 2, hs["n_joints"])
        ws4.cell(r, 3, hs["eps_2026_hat"])
        for k in range(4):
            ws4.cell(r, 4 + k, hs["obs_q4_counts"][k])
            ws4.cell(r, 8 + k, hs["latent_q4_counts"][k])
        ws4.cell(r, 12, hs["scale_2028"])
        ws4.cell(r, 13, f"=SUMPRODUCT(H{r}:K{r},$H$3:$K$3)*L{r}")
        ws4.cell(r, 14, b_lo)
        ws4.cell(r, 15, b_hi)
        ws4.cell(r, 16, fig["step4_routes"]["raw_q4"][d])
        ws4.cell(r, 17, fig["step4_routes"]["rigorous_traj"][d])
        for ci in range(1, 18):
            c = ws4.cell(r, ci)
            c.border = st["b_cell"]
            c.font = st["txt_b"] if ci in (1, 13) else st["txt"]
            c.alignment = st["al_l"] if ci == 1 else st["al_r"]
            if ci in (2, 4, 5, 6, 7):
                c.number_format = "#,##0"
            elif ci == 3:
                c.number_format = "0.0000"
            else:
                c.number_format = "#,##0.00"
            if idx % 2 == 1:
                c.fill = st["fill_alt"]
    ws4.cell(12, 1, "Total").font = st["txt_b"]
    ws4.cell(12, 13, "=SUM(M6:M11)").font = st["txt_b"]
    ws4.cell(12, 13).number_format = "#,##0.00"
    ws4.cell(12, 13).fill = st["fill_tot"]
    ws4.cell(12, 13).border = st["b_tot"]

    # Historical transition matrix P_hat
    ws4["A14"] = f"Estimated Historical Quarterly Transition Matrix P_hat (2022-2025, est. hist noise eps_h = {hp['eps_hist_hat']:.4f})"
    ws4["A14"].font = st["sec"]
    _style_header_row(ws4, 15, ["From \\ To", "G1_HEALTHY", "G2_WATCH", "G3_DEGRADED", "G4_CRITICAL"], st)
    gnames = ["G1_HEALTHY", "G2_WATCH", "G3_DEGRADED", "G4_CRITICAL"]
    for i in range(4):
        ws4.cell(16 + i, 1, gnames[i]).font = st["txt_b"]
        ws4.cell(16 + i, 1).border = st["b_cell"]
        for j in range(4):
            c = ws4.cell(16 + i, 2 + j, hp["P_hat"][i][j])
            c.border = st["b_cell"]
            c.alignment = st["al_r"]
            c.number_format = "0.0000"
    _autofit(ws4, {1: 18, **{i: 15 for i in range(2, 18)}})

    # -----------------------------------------------------------------------
    # Sheet 6: Archive_Controls (R1)
    # -----------------------------------------------------------------------
    ws5 = wb.create_sheet("Archive_Controls")
    ws5["A1"] = "Archive Conformance & Exclusion Reconciliation (Directive Section 5)"
    ws5["A1"].font = st["title"]
    ws5["A2"] = "Exact batch-retry deduplication, TEST/CANCELLED filtering, date and unit normalization, and non-reliability exclusions"
    ws5["A2"].font = st["subtitle"]
    _style_header_row(ws5, 4, ["Source File", "Subsystem Role", "Raw Rows", "After ID Dedup", "Valid Operational Rows", "Duplicates Removed", "Test/Cancelled Excluded"], st)
    aa = fig["archive_audit"]
    ctrl_rows = [
        ("xfmr_scada_provisional_2023_2026.csv", "Step 1 (E1) Transformer SCADA", aa["step1"]["xfmr_scada"]),
        ("xfmr_engineer_postmortem_2023_2026.csv", "Step 1 (E1) Postmortem Reviews", aa["step1"]["xfmr_review"]),
        ("xfmr_fiber_blind_audit_2023_2026.csv", "Step 1 (E1) Blind Fiber Audits", aa["step1"]["xfmr_fiber"]),
        ("conductor_span_register.csv", "Step 2 (E2) Span Register", aa["step2"]["span_reg"]),
        ("conductor_span_panel_2021_2026.csv", "Step 2 (E2) Span Outage Panel", aa["step2"]["span_panel"]),
        ("busbar_angle_telemetry_2021_2026.csv", "Step 2 (E2) Busbar Angle Telemetry", aa["step2"]["bus_angle"]),
        ("breaker_annual_cohorts_2022_2025.csv", "Step 3 (E3) Breaker Cohorts", aa["step3"]["brk_hist"]),
        ("breaker_fleet_2026_12.csv", "Step 3 (E3) Dec 2026 Breaker Fleet", aa["step3"]["brk_fleet"]),
        ("breaker_switching_pulse_log_2022_2026.csv", "Step 3 (E3) Switching Pulse Log", aa["step3"]["brk_pulse"]),
        ("cable_joint_cohorts_2022_2025.csv", "Step 4 (E4) Joint Cohorts", aa["step4"]["jnt_hist"]),
        ("cable_joint_inspections_2026.csv", "Step 4 (E4) 2026 Joint Inspections", aa["step4"]["jnt_2026"]),
    ]
    for idx, (fn, role, dcnt) in enumerate(ctrl_rows):
        r = 5 + idx
        ws5.cell(r, 1, fn)
        ws5.cell(r, 2, role)
        ws5.cell(r, 3, dcnt["raw"])
        ws5.cell(r, 4, dcnt["dedup"])
        ws5.cell(r, 5, dcnt["valid"])
        ws5.cell(r, 6, f"=C{r}-D{r}")
        ws5.cell(r, 7, f"=D{r}-E{r}")
        for ci in range(1, 8):
            c = ws5.cell(r, ci)
            c.border = st["b_cell"]
            c.font = st["txt"]
            c.alignment = st["al_l"] if ci <= 2 else st["al_r"]
            if ci >= 3:
                c.number_format = "#,##0"
            if idx % 2 == 1:
                c.fill = st["fill_alt"]
    ws5.cell(17, 1, "Excluded Non-Reliability Files (Directive Section 1)").font = st["sec"]
    ws5.cell(18, 1, f"substation_perimeter_patrol_2026.csv ({aa['distractors']['perimeter_patrol_rows']} rows): Site perimeter fence/gate security patrols; excluded from failure energy accounting.").font = st["note"]
    ws5.cell(19, 1, f"winter_access_road_clearing_2026.csv ({aa['distractors']['winter_road_rows']} rows): Civil snow plowing and gritting invoices; excluded from failure energy accounting.").font = st["note"]
    ws5.cell(20, 1, f"Unit & calendar normalization: {fig['step2_coefs']['mrad_rows_converted']:,} milliradian busbar rows converted to degrees; Finnish DD.MM.YYYY dates in Kajaani/Kuopio standardized to ISO YYYY-MM-DD.").font = st["note"]
    _autofit(ws5, {1: 42, 2: 34, 3: 14, 4: 16, 5: 20, 6: 18, 7: 22})

    # -----------------------------------------------------------------------
    # Sheet 7: Diagnostic_Checks (R6)
    # -----------------------------------------------------------------------
    ws6 = wb.create_sheet("Diagnostic_Checks")
    ws6["A1"] = "Closed-Archive Out-of-Time & Cross-Subgroup Verification (F1 to F4)"
    ws6["A1"].font = st["title"]
    ws6["A2"] = "Directive Section 6 specification selection evidence across all four independent subsystems"
    ws6["A2"].font = st["subtitle"]
    dg = fig["diagnostics"]
    _style_header_row(ws6, 4, ["Check", "Metric Description", "Observed Closed Truth", "Golden Spec", "Hurried / Raw Rival", "Frontier Trap / Rigorous", "One-Fact Shortcut"], st)
    d_rows = [
        ("F1 (2026)", "Legacy Oulu-Kuopio mean log(rev/SCADA) spread", dg["f1_obs"], dg["f1_golden"], dg["f1_raw"], dg["f1_pilot_inv_ols"], dg["f1_pooled"]),
        ("F2 (2026)", "High vs low signed alignment log(MWh) contrast", dg["f2_obs"], dg["f2_golden"], dg["f2_unsigned"], dg["f2_unsigned"], dg["f2_raw_angle"]),
        ("F3 (2025)", "Top vs bottom post-service phase quartile MWh contrast", dg["f3_obs"], dg["f3_golden"], dg["f3_snap_only"], dg["f3_static_agg"], dg["f3_one_channel"]),
        ("F4 (2026)", "Lag-2 backward PD grade reversal rate (Q3<Q1, Q4<Q2)", dg["f4_obs"], dg["f4_golden"], dg["f4_naive_q4"], dg["f4_naive_q4"], dg["f4_mode_smooth"]),
    ]
    for idx, (ck, desc, obs, g_v, r_v, rg_v, of_v) in enumerate(d_rows):
        r = 5 + idx
        ws6.cell(r, 1, ck)
        ws6.cell(r, 2, desc)
        ws6.cell(r, 3, obs)
        ws6.cell(r, 4, g_v)
        ws6.cell(r, 5, r_v)
        ws6.cell(r, 6, rg_v)
        ws6.cell(r, 7, of_v)
        for ci in range(1, 8):
            c = ws6.cell(r, ci)
            c.border = st["b_cell"]
            c.font = st["txt_b"] if ci in (1, 3, 4) else st["txt"]
            c.alignment = st["al_l"] if ci <= 2 else st["al_r"]
            if ci >= 3:
                c.number_format = "0.0000"
    # Live Excel composite relative-error row
    r_ce = 9
    ws6.cell(r_ce, 1, "Composite")
    ws6.cell(r_ce, 2, "Sum of relative errors across F1 to F4 (lower is better)")
    ws6.cell(r_ce, 3, 0.0)
    for ci, col_l in [(4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        ws6.cell(r_ce, ci, f"=ABS({col_l}5-$C$5)/$C$5+ABS({col_l}6-$C$6)/$C$6+ABS({col_l}7-$C$7)/$C$7+ABS({col_l}8-$C$8)/$C$8")
    for ci in range(1, 8):
        c = ws6.cell(r_ce, ci)
        c.fill = st["fill_tot"]
        c.border = st["b_tot"]
        c.font = st["txt_b"]
        c.alignment = st["al_l"] if ci <= 2 else st["al_r"]
        if ci >= 3:
            c.number_format = "0.0000"

    # Perturbation stability log
    ws6["A11"] = "Forcing Sensitivity (+/-20% Adjustment Perturbations across All Four Subsystems)"
    ws6["A11"].font = st["sec"]
    _style_header_row(ws6, 12, ["Perturbation", "Resulting 2028 Schedule Call", "Min Threshold Margin (MWh/yr)"], st)
    for idx, pt in enumerate(fig["forcing"]["perturbations"]):
        r = 13 + idx
        ws6.cell(r, 1, pt["input"]).border = st["b_cell"]
        ws6.cell(r, 2, pt["answer"]).border = st["b_cell"]
        c = ws6.cell(r, 3, pt["min_threshold_margin_mwh"])
        c.border = st["b_cell"]
        c.alignment = st["al_r"]
        c.number_format = "0.00"
    _autofit(ws6, {1: 18, 2: 52, 3: 20, 4: 18, 5: 18, 6: 20, 7: 18})

    wb.active = 0
    out_path = os.path.join(golden_dir, XLSX_NAME)
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Katriina Harju",
        last_by="Katriina Harju",
        created=XLSX_CREATED,
        modified=XLSX_MODIFIED,
        title="Pohjanmaa Alueverkko 2028 Substation Overhaul Risk Workbook",
        excel=True,
        company="Pohjanmaa Alueverkko Oy",
    )
    return out_path


def build_goldens_and_zips(task_dir=TASK_DIR):
    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "r", encoding="utf-8") as f:
        fig = json.load(f)

    golden_dir = os.path.join(task_dir, "golden")
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    p_csv = _write_csv(golden_dir, fig)
    p_xlsx = _write_xlsx(golden_dir, fig)
    postprocess.own_mtimes(golden_dir, {CSV_NAME: CSV_MODIFIED_DT})

    target_dir = os.path.join(task_dir, "target")
    t_zip = os.path.join(task_dir, "target.zip")
    g_zip = os.path.join(task_dir, "golden.zip")
    postprocess.zip_folder(target_dir, t_zip, zone="Europe/Helsinki")
    postprocess.zip_folder(golden_dir, g_zip, zone="Europe/Helsinki")
    return p_csv, p_xlsx, t_zip, g_zip


if __name__ == "__main__":
    p_csv, p_xlsx, t_zip, g_zip = build_goldens_and_zips(TASK_DIR)
    for p in (p_csv, p_xlsx, t_zip, g_zip):
        print(f"Wrote {os.path.basename(p):46s} ({os.path.getsize(p):10,d} bytes)")
