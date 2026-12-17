#!/usr/bin/env python3
"""Golden deliverables, ZIP packager, and submission.md emitter for ag_task14 v11.

Reads every number from generator/figures.json (zero hardcoded figures), writes:
  - golden/mittelland_fy2028_reliability_bridge.csv
  - golden/mittelland_fy2028_reliability_audit.xlsx (scrubbed via postprocess.py)
  - golden/mittelland_grid_conformation_etl.py (upgraded v2.0.0 standalone script)
  - target.zip and golden.zip (cut via postprocess.zip_folder with distinct stamps)
  - submission.md (exact v6 answer blocks matching steps_block_check.py and figures_check.py)
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys
from typing import Any, Dict, List

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = pathlib.Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO_DIR = TASK_DIR.parent
WRITERS_DIR = REPO_DIR / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(WRITERS_DIR))

import etl_legacy  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Mittelland Netzwerke AG"
UTC = dt.timezone.utc


def _style_sheet(ws, header_row: int = 1, accent_hex: str = "1B365D") -> None:
    """Apply clean corporate Swiss utility workbook styling."""
    hdr_fill = PatternFill(start_color=accent_hex, end_color=accent_hex, fill_type="solid")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111111")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[header_row]:
        if cell.value is not None:
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
    ws.row_dimensions[header_row].height = 22
    ws.freeze_panes = f"A{header_row + 1}"

    for row in ws.iter_rows(min_row=header_row + 1):
        for cell in row:
            if cell.value is not None:
                if cell.font == Font():
                    cell.font = body_font
                cell.border = border

    for col in ws.columns:
        col_letter = col[0].column_letter
        max_len = 12
        for cell in col:
            s = "" if cell.value is None else str(cell.value)
            if s.startswith("="):
                max_len = max(max_len, 16)
            else:
                max_len = max(max_len, min(46, len(s) + 3))
        ws.column_dimensions[col_letter].width = max_len


def _write_bridge_csv(golden_dir: pathlib.Path, figs: Dict[str, Any]) -> pathlib.Path:
    """Write finance-ready ranked bridge CSV."""
    csv_path = golden_dir / "mittelland_fy2028_reliability_bridge.csv"
    seal = figs["conformation_seal"]
    rows = [
        {
            "priority_rank": 1,
            "driver_code": "HEAT_PUMP_OVERLOAD",
            "subsystem_label": "Behind-the-Meter Heat-Pump Thermal Overload",
            "fy2028_penalty_chf_m": f"{figs['c_hp_chf_m']:.2f}",
            "posture_band": figs["recommendation"]["hp_posture_band"],
            "band_range_chf_m": "[30.0, 46.0)",
            "primary_structural_metric": "E_HP_2027",
            "primary_structural_value": f"{figs['e_hp_2027_gwh']:.2f}",
            "primary_structural_unit": "GWh/yr",
            "certified_band_lo_chf_m": f"{figs['c_hp_band'][0]:.2f}",
            "certified_band_hi_chf_m": f"{figs['c_hp_band'][1]:.2f}",
            "conformation_seal": seal,
        },
        {
            "priority_rank": 2,
            "driver_code": "TARIFF_NOTCH_CAPACITY_GAP",
            "subsystem_label": "Commercial 500 kW Capacity-Tier Unabated Gap",
            "fy2028_penalty_chf_m": f"{figs['c_tn_chf_m']:.2f}",
            "posture_band": figs["recommendation"]["tn_posture_band"],
            "band_range_chf_m": "[18.0, 30.0)",
            "primary_structural_metric": "e_struct",
            "primary_structural_value": f"{figs['e_struct']:.3f}",
            "primary_structural_unit": "elasticity",
            "certified_band_lo_chf_m": f"{figs['c_tn_band'][0]:.2f}",
            "certified_band_hi_chf_m": f"{figs['c_tn_band'][1]:.2f}",
            "conformation_seal": seal,
        },
        {
            "priority_rank": 3,
            "driver_code": "OUTAGE_EXCEEDANCE_PENALTY",
            "subsystem_label": "Rural Feeder >3.0h Statutory Outage Exceedance",
            "fy2028_penalty_chf_m": f"{figs['c_fo_chf_m']:.2f}",
            "posture_band": figs["recommendation"]["fo_posture_band"],
            "band_range_chf_m": "[10.0, 18.0)",
            "primary_structural_metric": "E_max_0_S_minus_3h",
            "primary_structural_value": f"{figs['exc_hours_per_fault']:.4f}",
            "primary_structural_unit": "h/fault",
            "certified_band_lo_chf_m": f"{figs['c_fo_band'][0]:.2f}",
            "certified_band_hi_chf_m": f"{figs['c_fo_band'][1]:.2f}",
            "conformation_seal": seal,
        },
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return csv_path


def _write_audit_workbook(golden_dir: pathlib.Path, figs: Dict[str, Any]) -> pathlib.Path:
    """Write domain-native 7-sheet formula-linked Excel audit workbook, scrubbed via postprocess.py."""
    xlsx_path = golden_dir / "mittelland_fy2028_reliability_audit.xlsx"
    wb = openpyxl.Workbook()

    title_font = Font(name="Calibri", size=13, bold=True, color="1B365D")
    banner_font = Font(name="Calibri", size=10.5, bold=True, color="0F3D2E")
    banner_fill = PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type="solid")
    sub_font = Font(name="Calibri", size=10, bold=True, color="1B365D")
    note_font = Font(name="Calibri", size=9.5, italic=True, color="4B5563")

    # -------------------------------------------------------------------------
    # Sheet 1: 00_Bridge_Summary
    # -------------------------------------------------------------------------
    ws0 = wb.active
    ws0.title = "00_Bridge_Summary"
    ws0["A1"] = "Mittelland Netzwerke AG - FY2028/29 Grid Reliability Penalty Bridge (Standard MN-REL-2028)"
    ws0["A1"].font = title_font
    ws0["A2"] = (
        "Recommendation: Prioritize HEAT_PUMP_OVERLOAD as Mittelland Netzwerke AG's top Phase-1 critical "
        "capital priority for FY2028/29, rather than TARIFF_NOTCH_CAPACITY_GAP or OUTAGE_EXCEEDANCE_PENALTY, "
        "assigning HEAT_PUMP_OVERLOAD to PHASE_1_CRITICAL, TARIFF_NOTCH_CAPACITY_GAP to PHASE_2_TARGETED, "
        "and OUTAGE_EXCEEDANCE_PENALTY to MONITOR."
    )
    ws0["A2"].font = banner_font
    ws0["A2"].fill = banner_fill
    ws0["A2"].alignment = Alignment(wrap_text=True, vertical="center")
    ws0.merge_cells("A2:H2")
    ws0.row_dimensions[2].height = 34

    ws0["A4"] = "As-Of Valuation Date:"
    ws0["B4"] = figs["as_of_date"]
    ws0["C4"] = "Conformation Seal:"
    ws0["D4"] = figs["conformation_seal"]
    ws0["E4"] = "Lead Priority Formula:"
    ws0["F4"] = "=INDEX(B7:B9,MATCH(MAX(D7:D9),D7:D9,0))"
    ws0["F4"].font = sub_font

    headers_0 = [
        "Priority Rank", "Driver Code", "Reliability Subsystem",
        "FY2028/29 Penalty (CHF M/yr)", "Remediation Posture Band",
        "Certified Band Range (CHF M/yr)", "Primary Structural Parameter", "Governance Basis",
    ]
    for col_i, h in enumerate(headers_0, start=1):
        ws0.cell(row=6, column=col_i, value=h)

    bridge_defs = [
        (
            7, "HEAT_PUMP_OVERLOAD", "Behind-the-Meter Heat-Pump Thermal Overload",
            "=02_Substation_EndUse!C8",
            f"{figs['c_hp_band'][0]:.2f} to {figs['c_hp_band'][1]:.2f}",
            f"E_HP_2027 = {figs['e_hp_2027_gwh']:.2f} GWh/yr",
            "MN-REL-2028 Sec. 2.1",
        ),
        (
            8, "TARIFF_NOTCH_CAPACITY_GAP", "Commercial 500 kW Capacity-Tier Unabated Gap",
            "=03_Commercial_Notch!C13",
            f"{figs['c_tn_band'][0]:.2f} to {figs['c_tn_band'][1]:.2f}",
            f"e_struct = {figs['e_struct']:.3f} (a* = {figs['a_star_manual_inertia']:.3f})",
            "MN-REL-2028 Sec. 2.2",
        ),
        (
            9, "OUTAGE_EXCEEDANCE_PENALTY", "Rural Feeder >3.0h Statutory Outage Exceedance",
            "=04_Rural_Outage_Tail!C12",
            f"{figs['c_fo_band'][0]:.2f} to {figs['c_fo_band'][1]:.2f}",
            f"E[max(0, S-3.0)] = {figs['exc_hours_per_fault']:.4f} h/fault",
            "MN-REL-2028 Sec. 2.3",
        ),
    ]
    for r_i, code, label, pen_f, rng_s, param_s, ref_s in bridge_defs:
        ws0.cell(row=r_i, column=1, value=f"=RANK(D{r_i},$D$7:$D$9)")
        ws0.cell(row=r_i, column=2, value=code)
        ws0.cell(row=r_i, column=3, value=label)
        c_pen = ws0.cell(row=r_i, column=4, value=pen_f)
        c_pen.number_format = "0.00"
        ws0.cell(
            row=r_i, column=5,
            value=f'=IF(D{r_i}<10,"NEGLIGIBLE",IF(D{r_i}<18,"MONITOR",IF(D{r_i}<30,"PHASE_2_TARGETED",IF(D{r_i}<46,"PHASE_1_CRITICAL","EMERGENCY_WAIVER"))))',
        )
        ws0.cell(row=r_i, column=6, value=rng_s)
        ws0.cell(row=r_i, column=7, value=param_s)
        ws0.cell(row=r_i, column=8, value=ref_s)

    ws0.cell(row=10, column=2, value="TOTAL_BRIDGE_DISPLAY").font = sub_font
    ws0.cell(row=10, column=3, value="Aggregate Annual FY2028/29 Penalty Exposure (Display Only)")
    c_tot = ws0.cell(row=10, column=4, value="=SUM(D7:D9)")
    c_tot.number_format = "0.00"
    c_tot.font = sub_font

    ws0.cell(row=12, column=1, value="Notes: All three subsystem penalties are classified independently on inclusive-lower CHF M/yr bands (<10 NEGLIGIBLE, [10,18) MONITOR, [18,30) PHASE_2_TARGETED, [30,46) PHASE_1_CRITICAL, >=46 EMERGENCY_WAIVER). Out-of-scope archives (Swissgrid cross-border ATC, Canton Valais pumped storage, Basel district heating) are excluded per Standard MN-REL-2028 Sec. 1.1.").font = note_font
    _style_sheet(ws0, header_row=6)

    # -------------------------------------------------------------------------
    # Sheet 2: 01_Conformation_Lineage
    # -------------------------------------------------------------------------
    ws1 = wb.create_sheet("01_Conformation_Lineage")
    ws1.append(["Stream / Audit Metric", "Raw Input Count", "Conformed Count", "Hygiene Action / Detail", "Status"])
    hyg = figs["hygiene_metrics"]
    ctrl = figs["control_totals"]
    ws1.append(["Substation Busbar Load (JSONL + SQLite)", hyg["raw_jsonl_frames"], ctrl["substation_cells"], f"v1.4 CT-scaled={hyg['v14_ct_scaled_frames']:,}; v2.1={hyg['v21_primary_frames']:,}; cutover shadows dropped={hyg['cutover_overlap_deduped']}", "PASS"])
    ws1.append(["Commercial Peak Billing (Semicolon CSV)", hyg["raw_commercial_rows"], ctrl["commercial_site_months"], f"superseded vintages dropped={hyg['superseded_vintage_dropped']:,}; MW->kW={hyg['mw_unit_converted_rows']:,}; comma-decimals={hyg['comma_decimal_parsed_rows']:,}", "PASS"])
    ws1.append(["Rural ADMS Active Faults (15-min CSV)", hyg["raw_scada_rows"], ctrl["scada_ticks"], f"reboot sentinels (-999)={hyg['reboot_sentinels_scrubbed']}; heartbeats collapsed={hyg['heartbeat_duplicates_collapsed']}; unix-ms={hyg['unix_ms_timestamps_normalized']:,}", "PASS"])
    ws1.append(["Regional Alpine Weather (Hourly TSV)", hyg["raw_weather_rows"], hyg["conformed_weather_hours"], "Canonical UTC hour alignment (zero CEST wall-clock shift)", "PASS"])
    ws1.append(["Rural Daily Fault Intake (Daily CSV)", hyg["conformed_daily_intake_days"], hyg["conformed_daily_intake_days"], f"Total Calendar-2027 new rural faults={ctrl['daily_intake_total_faults']:,}", "PASS"])
    ws1.append(["Out-of-Scope Swiss Energy Archives", 3, 0, "Excluded: swissgrid_cross_border_atc_2027.tsv, valais_alpine_pumped_storage_reservoir_2027.xlsx, basel_district_heating_steam_network_2027.csv", "EXCLUDED"])
    ws1.append(["Conformation Seal & QA Gate", f"{figs['qa_passed']}/{figs['qa_total']}", figs["conformation_seal"], "ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH active across all 4 feeds", "CERTIFIED"])
    _style_sheet(ws1, header_row=1)

    # -------------------------------------------------------------------------
    # Sheet 3: 02_Substation_EndUse
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("02_Substation_EndUse")
    ws2.append(["Metric", "Parameter / Basis", "Certified Value", "Unit", "Reference"])
    s1 = figs["step1"]
    ws2.append(["Calendar-2027 Behind-the-Meter Heat-Pump Energy", "E_HP_2027 (3-way CP/PARAFAC)", s1["e_hp_2027_gwh"], "GWh/yr", "MN-REL-2028 Sec. 2.1"])
    ws2.append(["Calendar-2027 Commercial HVAC Energy", "E_CHVAC_2027", s1["e_chvac_2027_gwh"], "GWh/yr", "3-way CP/PARAFAC"])
    ws2.append(["Calendar-2027 Night EV Charging Energy", "E_EV_2027", s1["e_ev_2027_gwh"], "GWh/yr", "3-way CP/PARAFAC"])
    ws2.append(["3-Way CP/PARAFAC Tensor Fit R^2", "60 x 24 x 24 = 34,560 cells", s1["tensor_r2_cp"], "R^2", "Kruskal rank-1 separable"])
    ws2.append(["FY2028/29 Thermal Overload Energy", "Sum across 60 substations", "=SUM(I13:I72)", "MWh/yr", "Day-type weighted"])
    ws2.append(["Thermal Overload Penalty Rate", "Standard MN-REL-2028 Sec. 2.1", 100.0, "CHF/MWh", "Plan workbook"])
    ws2.append(["FY2028/29 Heat-Pump Overload Penalty (C_HP)", "Live formula (=C6*C7/1e6)", "=C6*C7/1000000", "CHF M/yr", "PHASE_1_CRITICAL (#1)"])
    ws2.append(["Overloaded Substations in FY2028/29", "Positive overload count", s1["overloaded_substations"], "substations", "Out of 60"])
    ws2.cell(row=2, column=3).number_format = "#,##0.00"
    ws2.cell(row=3, column=3).number_format = "#,##0.00"
    ws2.cell(row=4, column=3).number_format = "#,##0.00"
    ws2.cell(row=5, column=3).number_format = "0.00000"
    ws2.cell(row=6, column=3).number_format = "#,##0.00"
    ws2.cell(row=8, column=3).number_format = "0.00"

    ws2.append([])
    ws2.append(["Substation Schedule (60 Cantonal Substations)"])
    ws2.cell(row=11, column=1).font = sub_font
    ws2.append([
        "Substation ID", "Station Name", "Canton", "Rated K_s (MW)", "HP Growth g_hp",
        "HP Base (MW)", "CHVAC Base (MW)", "EV Base (MW)", "FY2028 Overload (MWh/yr)", "Penalty (CHF M/yr)",
    ])
    for idx, sub in enumerate(s1["per_substation_all"], start=13):
        ws2.append([
            sub["substation_id"], sub["station_name"], sub["canton"], sub["rated_mw"], sub["g_hp"],
            sub["hp_base_mw"], sub["chvac_base_mw"], sub["ev_base_mw"], sub["fy2028_overload_mwh"],
            f"=I{idx}*$C$7/1000000",
        ])
        ws2.cell(row=idx, column=9).number_format = "#,##0.00"
        ws2.cell(row=idx, column=10).number_format = "0.0000"
    _style_sheet(ws2, header_row=1)

    # -------------------------------------------------------------------------
    # Sheet 4: 03_Commercial_Notch
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("03_Commercial_Notch")
    s2 = figs["step2"]
    ws3.append(["Metric", "Parameter / Definition", "Certified Value", "Unit", "Reference"])
    ws3.append(["Capacity-Tier Threshold", "CAPACITY_TIER_THRESHOLD_KW (K_0)", 500.0, "kW", "MN-REL-2028 Sec. 2.2"])
    ws3.append(["Base Capacity Charge", "T_0", 14.0, "CHF/kW-mo", "Plan workbook"])
    ws3.append(["Benchmark Marginal Capacity Value", "P_val", 42.0, "CHF/kW-mo", "Plan workbook"])
    ws3.append(["Net Marginal Capacity Margin", "m = P_val - T_0", "=C4-C3", "CHF/kW-mo", "Live formula"])
    ws3.append(["Fixed MV-Bay Step-Up Fee", "Delta_F above 500 kW", 2000.0, "CHF/mo", "Plan workbook"])
    ws3.append(["Strictly Dominated Upper Boundary", "K_0 * (1 + Delta_F / (m * K_0))", "=C2*(1+C6/(C5*C2))", "kW", "Live formula"])
    ws3.append(["Observed Site-Months in (500.0, 571.43] kW", "Direct empirical count", s2["dominated_obs_count"], "site-months", "Conformed 48,000 bills"])
    ws3.append(["2027 Manual Optimization Inertia Share (a*)", "Dominated-zone observed / counterfactual", s2["a_star"], "share", "Kleven-Waseem"])
    ws3.append(["Frictionless Structural Peak Elasticity (e_struct)", "Lump-sum indifference inversion", s2["e_struct"], "elasticity", "Certified Step 2"])
    ws3.append(["Marginal Buncher Response Width (dz*)", "Frictionless curtailment span above 500 kW", s2["dz_marginal_buncher_kw"], "kW", "Live from e_struct"])
    ws3.append(["FY2028/29 Unabated Excess Capacity", "Under A_2028 = 0.10 BEMS rollout", round(s2["c_tn_exact"] * 1e6 / 9.40, 2), "kW-mo/yr", "48,000 site-months"])
    ws3.append(["FY2028/29 Commercial Capacity-Gap Penalty (C_TN)", "At CHF 9.40/kW-mo (=C12*9.40/1e6)", "=C12*9.40/1000000", "CHF M/yr", "PHASE_2_TARGETED (#2)"])
    ws3.cell(row=7, column=3).number_format = "0.00"
    ws3.cell(row=9, column=3).number_format = "0.000"
    ws3.cell(row=10, column=3).number_format = "0.000"
    ws3.cell(row=11, column=3).number_format = "0.00"
    ws3.cell(row=12, column=3).number_format = "#,##0.00"
    ws3.cell(row=13, column=3).number_format = "0.00"
    _style_sheet(ws3, header_row=1)

    # -------------------------------------------------------------------------
    # Sheet 5: 04_Rural_Outage_Tail
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("04_Rural_Outage_Tail")
    s3 = figs["step3"]
    ws4.append(["Metric", "Parameter / Definition", "Certified Value", "Unit", "Reference"])
    ws4.append(["Calendar-2027 Total New Rural Faults", "Sum of 365 daily intake rows", ctrl["daily_intake_total_faults"], "faults/yr", "rural_daily_fault_intake_2027.csv"])
    ws4.append(["Mean Hourly Fault Arrival Rate (lambda_bar)", "=C2/8760", "=C2/8760", "faults/hr", "Live formula"])
    ws4.append(["Mean Concurrent Active Faults (E[N_t])", "Mean over 35,040 15-min SCADA ticks", s3["mean_active_faults"], "faults", "Conformed SCADA"])
    ws4.append(["Implied Mean Individual Fault Duration", "=C4/C3 (Little's Law)", "=C4/C3", "hours", "Live formula"])
    ws4.append(["ElCom Statutory Exceedance Threshold (TAU)", "MN-REL-2028 Sec. 2.3", 3.0, "hours", "Plan workbook"])
    ws4.append(["Deconvolved Excess Hours E[max(0, S - 3.0)]", "Non-homogeneous M_t/G/inf Gamma Poisson QMLE", s3["exc_hours_per_fault"], "h/fault", "Certified Step 3"])
    ws4.append(["Nonparametric Fubini Excess Hours Check", "Centered lag-12 autocov / lambda_bar", s3["exc_fubini_hr"], "h/fault", "Distribution-free check"])
    ws4.append(["Residual Conditional Poisson Dispersion (Pearson)", "Mean((N_t - mu_t)^2 / mu_t)", s3["poisson_dispersion"], "ratio (target 1.0)", "Exact M_t/G/inf invariant"])
    ws4.append(["FY2028/29 Exposure Growth Multiplier", "Plan workbook ElCom_Outage_Schedule", 1.10, "multiplier", "MN-REL-2028 Sec. 2.3"])
    ws4.append(["Statutory Exceedance Penalty Rate", "CHF per excess feeder-hour", 385.0, "CHF/hr", "MN-REL-2028 Sec. 2.3"])
    ws4.append(["FY2028/29 Rural Outage Exceedance Penalty (C_FO)", "=C11*C10*8760*C3*C7/1e6", "=C11*C10*8760*C3*C7/1000000", "CHF M/yr", "MONITOR (#3)"])
    ws4.append(["Nonparametric Fubini Penalty Cross-Check", "=C11*C10*8760*C3*C8/1e6", "=C11*C10*8760*C3*C8/1000000", "CHF M/yr", "Independent non-parametric check"])
    ws4.append(["Residual Variance-to-Mean Ratio", "Var(N_t - mu_t) / Mean(mu_t)", s3["poisson_dispersion_vmu"], "ratio (target 1.0)", "Exact M_t/G/inf invariant"])
    ws4.append(["Estimated Gamma Duration Shape (k)", "Joint Poisson Quasi-MLE Gamma", s3["gamma_shape_k"], "shape", "Concave hazard (>1)"])
    ws4.cell(row=3, column=3).number_format = "0.0000"
    ws4.cell(row=4, column=3).number_format = "0.0000"
    ws4.cell(row=5, column=3).number_format = "0.0000"
    ws4.cell(row=7, column=3).number_format = "0.0000"
    ws4.cell(row=8, column=3).number_format = "0.0000"
    ws4.cell(row=9, column=3).number_format = "0.0000"
    ws4.cell(row=12, column=3).number_format = "0.00"
    ws4.cell(row=13, column=3).number_format = "0.00"
    ws4.cell(row=14, column=3).number_format = "0.0000"
    ws4.cell(row=15, column=3).number_format = "0.000"
    _style_sheet(ws4, header_row=1)

    # -------------------------------------------------------------------------
    # Sheet 6: 05_FY2028_Parameters
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("05_FY2028_Parameters")
    ws5.append(["Governance Parameter", "Filed Value", "Unit", "Authoritative Source"])
    param_rows = [
        ("As-Of Valuation Date", "2028-04-10", "ISO date", "Standard MN-REL-2028"),
        ("FY2028/29 Commitment Horizon", "2028-07-01 to 2029-06-30", "12 months", "Standard MN-REL-2028 Sec. 1.1"),
        ("NEGLIGIBLE Posture Band", "< 10.0", "CHF M/yr", "Standard MN-REL-2028 Sec. 3.1"),
        ("MONITOR Posture Band", "[10.0, 18.0)", "CHF M/yr", "Standard MN-REL-2028 Sec. 3.1"),
        ("PHASE_2_TARGETED Posture Band", "[18.0, 30.0)", "CHF M/yr", "Standard MN-REL-2028 Sec. 3.1"),
        ("PHASE_1_CRITICAL Posture Band", "[30.0, 46.0)", "CHF M/yr", "Standard MN-REL-2028 Sec. 3.1"),
        ("EMERGENCY_WAIVER Posture Band", ">= 46.0", "CHF M/yr", "Standard MN-REL-2028 Sec. 3.1"),
        ("Heat-Pump Overload Penalty Rate", 100.0, "CHF/MWh", "Standard MN-REL-2028 Sec. 2.1"),
        ("Commercial HVAC / Night EV FY2028 Growth", "1.05 / 1.12", "multiplier", "Asset & Tariff Plan"),
        ("Commercial Capacity Tier / MV-Bay Fee", "500.0 kW / CHF 2,000/mo", "kW / CHF", "Standard MN-REL-2028 Sec. 2.2"),
        ("BEMS FY2028 Residual Manual Inertia (A_2028)", 0.10, "share", "Standard MN-REL-2028 Sec. 2.2"),
        ("Commercial Unabated Capacity-Gap Rate", 9.40, "CHF/kW-mo", "Standard MN-REL-2028 Sec. 2.2"),
        ("ElCom Outage Exceedance Bar / Penalty Rate", "3.0 h / CHF 385/hr (1.10x)", "h / CHF", "Standard MN-REL-2028 Sec. 2.3"),
    ]
    for r in param_rows:
        ws5.append(list(r))
    _style_sheet(ws5, header_row=1)

    # -------------------------------------------------------------------------
    # Sheet 7: 06_Diagnostic_Audit
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("06_Diagnostic_Audit")
    ws6.append(["Subsystem", "Estimator Compared", "Penalty (CHF M/yr)", "Implied Posture Band", "Empirical Structural Diagnostic & Verdict"])
    r1 = s1["rivals"]
    r2 = s2["rivals"]
    r3 = s3["rivals"]
    audit_rows = [
        ("HEAT_PUMP_OVERLOAD", "Certified 3-way Nonnegative CP/PARAFAC", s1["c_hp_chf_m"], "PHASE_1_CRITICAL", f"CERTIFIED: exact rank-1 cantonal separability (s2/s1=0.000), R^2={s1['tensor_r2_cp']:.5f}"),
        ("HEAT_PUMP_OVERLOAD", "2D HALS NMF (NNDSVD near-zero-fill, rank 3)", r1["nmf_2d_nndsvda"]["c_hp"], r1["nmf_2d_nndsvda"]["band"], f"REJECTED: despite R^2={r1['nmf_2d_nndsvda']['r2']:.5f}, rotational mixing violates rank-1 separability (s2/s1={r1['nmf_2d_nndsvda']['rank1_s2_over_s1']:.4f})"),
        ("HEAT_PUMP_OVERLOAD", "Substation-Hour HDD-OLS Regression", r1["hdd_ols"]["c_hp"], r1["hdd_ols"]["band"], f"REJECTED: under-attributes HP to {r1['hdd_ols']['e_hp']:.2f} GWh due to collinear winter CHVAC and evening EV confounding"),
        ("TARIFF_NOTCH_CAPACITY_GAP", "Certified Kleven-Waseem Friction Inversion", s2["c_tn_chf_m"], "PHASE_2_TARGETED", f"CERTIFIED: accounts for {s2['a_star']*100:.1f}% manual inertia inside (500.0, 571.43] kW (e_struct={s2['e_struct']:.3f})"),
        ("TARIFF_NOTCH_CAPACITY_GAP", "Uncorrected Saez Polynomial Bunching", r2["uncorrected_saez"]["c_tn"], r2["uncorrected_saez"]["band"], f"REJECTED: assumes 0% inertia despite {s2['dominated_obs_count']:,} site-months in strictly dominated zone (e={r2['uncorrected_saez']['e_struct']:.3f})"),
        ("TARIFF_NOTCH_CAPACITY_GAP", "Log-Log Average-Rate Tariff OLS", r2["avg_rate_ols"]["c_tn"], r2["avg_rate_ols"]["band"], f"REJECTED: endogenous average price across lump-sum notch collapses e={r2['avg_rate_ols']['e_struct']:.3f}"),
        ("OUTAGE_EXCEEDANCE_PENALTY", "Certified Non-Homogeneous M_t/G/inf Gamma QMLE", s3["c_fo_chf_m"], "MONITOR", f"CERTIFIED: Pearson disp={s3['poisson_dispersion']:.4f}, var/mean={s3['poisson_dispersion_vmu']:.4f} (target 1.000); Fubini check={s3['c_fo_fubini_chf_m']:.2f}M"),
        ("OUTAGE_EXCEEDANCE_PENALTY", "Little's-Law M/M/inf Exponential", r3["little_exponential"]["c_fo"], r3["little_exponential"]["band"], f"REJECTED: forces memoryless Exponential tail ({r3['little_exponential']['exc']:.4f} h/fault) violating empirical lag autocovariance"),
        ("OUTAGE_EXCEEDANCE_PENALTY", "Contemporaneous Weather Poisson GLM", r3["contemp_weather_glm"]["c_fo"], r3["contemp_weather_glm"]["band"], f"REJECTED: omits causal storm convolution, leaving severe overdispersion (disp={r3['contemp_weather_glm']['disp']:.3f})"),
        ("OUTAGE_EXCEEDANCE_PENALTY", "Calendar-Only Detrended M/G/inf", r3["calendar_detrend_1f"]["c_fo"], r3["calendar_detrend_1f"]["band"], f"REJECTED: storm persistence leaks into residual autocovariance (disp={r3['calendar_detrend_1f']['disp']:.3f})"),
    ]
    for row in audit_rows:
        ws6.append(list(row))
    for r_i in range(2, len(audit_rows) + 2):
        ws6.cell(row=r_i, column=3).number_format = "0.00"
    _style_sheet(ws6, header_row=1)

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Harun Beck",
        last_by="Cornel Probst",
        created="2028-04-11T10:15:32Z",
        modified="2028-04-12T14:42:08Z",
        excel=True,
        company=ORG_NAME,
    )
    return xlsx_path


def _write_submission_md(task_root: pathlib.Path, figs: Dict[str, Any]) -> pathlib.Path:
    """Emit submission.md strictly from figures.json (exact v6 blocks, zero em dashes, zero tables)."""
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    r1, r2, r3 = s1["rivals"], s2["rivals"], s3["rivals"]
    ctrl = figs["control_totals"]
    hyg = figs["hygiene_metrics"]

    # Pick up to 6 clean valid routes from the 37-variant battery
    s1_jenn = next(v for v in s1["variants"] if "Jennrich" in v["name"])
    s1_w = next(v for v in s1["variants"] if "day-weighted" in v["name"])
    s2_wls = next(v for v in s2["variants"] if "WLS" in v["name"])
    s2_d2 = next(v for v in s2["variants"] if "deg=2" in v["name"])
    s3_weib = next(v for v in s3["variants"] if "weibull PureMLE" in v["name"])
    s3_joint_g = next(v for v in s3["variants"] if "gamma JointAC(w=0.02,L=28" in v["name"])

    md = f"""## Tags

Domain: Energy Systems and Utilities
Subdomain: Grid Reliability and Outage Analysis
Analysis Type: Data Extraction and Conformation (ETL / Pipeline Build)

## Final Recommendation

Prioritize HEAT_PUMP_OVERLOAD as Mittelland Netzwerke AG's top Phase-1 critical capital priority for FY2028/29, rather than TARIFF_NOTCH_CAPACITY_GAP or OUTAGE_EXCEEDANCE_PENALTY, assigning HEAT_PUMP_OVERLOAD to PHASE_1_CRITICAL, TARIFF_NOTCH_CAPACITY_GAP to PHASE_2_TARGETED, and OUTAGE_EXCEEDANCE_PENALTY to MONITOR.

HEAT_PUMP_OVERLOAD carries an FY2028/29 thermal overload penalty of CHF {figs['c_hp_chf_m']:.2f} M/yr (Calendar-2027 behind-the-meter Heat-Pump energy {figs['e_hp_2027_gwh']:.2f} GWh/yr), placing it inside PHASE_1_CRITICAL ([30.0, 46.0) CHF M/yr) and ahead of both competing subsystems. TARIFF_NOTCH_CAPACITY_GAP carries an unabated FY2028/29 capacity-gap penalty of CHF {figs['c_tn_chf_m']:.2f} M/yr (structural peak-demand elasticity {figs['e_struct']:.3f}, Calendar-2027 manual inertia share {figs['a_star_manual_inertia']:.3f}), placing it inside PHASE_2_TARGETED ([18.0, 30.0) CHF M/yr). OUTAGE_EXCEEDANCE_PENALTY carries an FY2028/29 rural statutory outage exceedance penalty of CHF {figs['c_fo_chf_m']:.2f} M/yr (mean individual excess outage duration above 3.0 hours {figs['exc_hours_per_fault']:.4f} h/fault), placing it inside MONITOR ([10.0, 18.0) CHF M/yr).

## Supplementary Questions

### mittelland_fy2028_reliability_bridge.csv

Ranked 3-row FY2028/29 reliability bridge table for finance budget loading carrying each subsystem's CHF M/yr penalty, posture band, structural estimate, certified band range, and conformation seal.

1. Behind-the-meter Heat-Pump thermal overload exposure and baseline annual energy (HEAT_PUMP_OVERLOAD):
a. FY2028/29 thermal overload penalty: CHF {figs['c_hp_chf_m']:.2f} M/yr (posture band PHASE_1_CRITICAL, priority rank 1; certified band CHF {figs['c_hp_band'][0]:.2f} M/yr to CHF {figs['c_hp_band'][1]:.2f} M/yr).
b. Calendar-2027 behind-the-meter Heat-Pump annual energy: {figs['e_hp_2027_gwh']:.2f} GWh/yr (certified band {figs['e_hp_band'][0]:.2f} GWh/yr to {figs['e_hp_band'][1]:.2f} GWh/yr).

### mittelland_fy2028_reliability_audit.xlsx

Formula-linked 7-sheet network audit workbook opening on 00_Bridge_Summary and tracing conformed lineage, 60-substation overload math, 500 kW commercial notch inversion, rural outage tail deconvolution, and structural diagnostics.

2. Commercial 500 kW capacity-tier unabated gap and frictionless demand elasticity (TARIFF_NOTCH_CAPACITY_GAP):
a. FY2028/29 unabated commercial capacity-gap penalty: CHF {figs['c_tn_chf_m']:.2f} M/yr (posture band PHASE_2_TARGETED, priority rank 2; certified band CHF {figs['c_tn_band'][0]:.2f} M/yr to CHF {figs['c_tn_band'][1]:.2f} M/yr).
b. Frictionless structural peak-demand elasticity: {figs['e_struct']:.3f} (certified band {figs['e_struct_band'][0]:.4f} to {figs['e_struct_band'][1]:.4f}, with Calendar-2027 manual optimization inertia share {figs['a_star_manual_inertia']:.3f} inside the 500.0 to 571.43 kW strictly dominated region).

### mittelland_grid_conformation_etl.py

Upgraded v2.0.0 standalone Python pipeline preserving the v1.8.0 conformation engine and active boundary guard while reproducing all certified FY2028/29 bridge figures from the raw Calendar-2027 feeds.

3. Rural feeder >3.0-hour statutory outage exceedance exposure and individual excess duration (OUTAGE_EXCEEDANCE_PENALTY):
a. FY2028/29 rural statutory outage exceedance penalty: CHF {figs['c_fo_chf_m']:.2f} M/yr (posture band MONITOR, priority rank 3; certified band CHF {figs['c_fo_band'][0]:.2f} M/yr to CHF {figs['c_fo_band'][1]:.2f} M/yr).
b. Individual rural feeder excess outage hours above 3.0 hours: {figs['exc_hours_per_fault']:.4f} h/fault (certified band {figs['exc_band'][0]:.4f} h/fault to {figs['exc_band'][1]:.4f} h/fault; distribution-free Fubini cross-check {s3['exc_fubini_hr']:.4f} h/fault, Pearson Poisson dispersion {s3['poisson_dispersion']:.4f}, variance-to-mean ratio {s3['poisson_dispersion_vmu']:.4f}).

## Step-by-Step

### Independent step 1: Behind-the-meter Heat-Pump end-use unmixing and FY2028/29 thermal overload exposure

1. Conformed `substation_hourly_load_2027.jsonl` ({hyg['raw_jsonl_frames']:,} raw frames) against `substation_asset_historian_2027.sqlite` CT ratios and firmware cutover timestamps per Standard MN-REL-2028 Sec. 1.2, preserving the active boundary latch in `mittelland_grid_conformation_etl.py` to drop {hyg['cutover_overlap_deduped']} post-cutover v1.4 shadow frames and assemble the exact 60 x 24 x 24 ({ctrl['substation_cells']:,}-cell) primary MW load tensor ({ctrl['substation_annual_energy_gwh']:.2f} GWh/yr system energy) while excluding the three non-Mittelland Swiss energy archives.
2. Screened standard 2D decompositions and degree-day regressions: substation-by-hour HDD-OLS against `cantonal_substation_hdd_reference_2027.csv` (scaling non-HP residual load by 1.09 blended growth) yields {r1['hdd_ols']['e_hp']:.2f} GWh/yr and CHF {r1['hdd_ols']['c_hp']:.2f} M/yr (PHASE_2_TARGETED) due to collinear winter commercial HVAC and evening EV confounding; 2D HALS NMF (rank 3 on the 1,440 x 24 unfolded matrix with near-zero-fill NNDSVD initialization) achieves R^2 = {r1['nmf_2d_nndsvda']['r2']:.5f} yet rotational non-uniqueness inflates Heat-Pump energy to {r1['nmf_2d_nndsvda']['e_hp']:.2f} GWh/yr and CHF {r1['nmf_2d_nndsvda']['c_hp']:.2f} M/yr (EMERGENCY_WAIVER; mean-fill NNDSVDA likewise lands in EMERGENCY_WAIVER), refuted by non-rank-1 cross-substation loadings (mean s2/s1 = {r1['nmf_2d_nndsvda']['rank1_s2_over_s1']:.4f} versus exact 0.000 under Standard MN-REL-2028 Sec. 2.1 cantonal end-use separability).
3. Fitted 3-way nonnegative CP/PARAFAC tensor factorization (deterministic SVD initialization; confirmed across random seeds 10 to 14 and Jennrich algebraic eigendecomposition) to recover Kruskal-unique substation bases, cantonal day-type profiles, and diurnal shapes (tensor fit R^2 = {s1['tensor_r2_cp']:.5f}; Calendar-2027 energy split Heat-Pump {s1['e_hp_2027_gwh']:.2f} GWh/yr, Commercial HVAC {s1['e_chvac_2027_gwh']:.2f} GWh/yr, Night EV {s1['e_ev_2027_gwh']:.2f} GWh/yr).
4. Applied the filed FY2028/29 substation growth multipliers (`fy2028_hp_growth_factor`, 1.05 commercial HVAC, 1.12 night EV) and thermal ratings `K_s` from `mittelland_fy2028_asset_tariff_plan.xlsx` (`Substation_Ratings_FY2028` and `Daytype_Calendar_2027`), summing positive hourly exceedance weighted by exact 365-day counts ({s1['total_overload_mwh']:,.2f} MWh/yr across {s1['overloaded_substations']} substations) at CHF 100.00/MWh.
5. Result: FY2028/29 HEAT_PUMP_OVERLOAD penalty CHF {figs['c_hp_chf_m']:.2f} M/yr (PHASE_1_CRITICAL; band CHF {figs['c_hp_band'][0]:.2f} M/yr to CHF {figs['c_hp_band'][1]:.2f} M/yr) and Calendar-2027 Heat-Pump energy {figs['e_hp_2027_gwh']:.2f} GWh/yr (band {figs['e_hp_band'][0]:.2f} to {figs['e_hp_band'][1]:.2f} GWh/yr).

### Independent step 2: Commercial 500 kW capacity-tier notch friction inversion and FY2028/29 unabated gap

1. Conformed `commercial_peak_demand_billing_2027.csv` ({hyg['raw_commercial_rows']:,} raw semicolon comma-decimal rows) against `substation_asset_historian_2027.sqlite` (`commercial_contracts`), dropping {hyg['superseded_vintage_dropped']:,} superseded contract-vintage notices and converting {hyg['mw_unit_converted_rows']:,} MW entries to kW to recover exactly {ctrl['commercial_site_months']:,} active site-months ({ctrl['commercial_above_500kw_count']:,} above 500.0 kW) per Standard MN-REL-2028 Sec. 1.2.
2. Evaluated standard commercial elasticity shortcuts: log-log average-rate tariff OLS gives elasticity {r2['avg_rate_ols']['e_struct']:.3f} and CHF {r2['avg_rate_ols']['c_tn']:.2f} M/yr (PHASE_1_CRITICAL) due to endogenous average price across the lump-sum step; standard uncorrected Saez polynomial bunching fits the smooth outer density yet assumes zero inertia despite {s2['dominated_obs_count']:,} observed site-months inside the strictly dominated MV-bay zone (500.0 to {s2['dominated_upper_kw']:.2f} kW, derived from K_0 = 500 kW, m = 42 - 14 = 28 CHF/kW-mo, and Delta_F = CHF 2,000/mo in `mittelland_fy2028_asset_tariff_plan.xlsx`), collapsing elasticity to {r2['uncorrected_saez']['e_struct']:.3f} and inflating FY2028/29 penalty to CHF {r2['uncorrected_saez']['c_tn']:.2f} M/yr (PHASE_1_CRITICAL).
3. Fitted a degree-4 Poisson log-count polynomial counterfactual in log(z) (`u = log(z / 500)`) on 5 kW bins over [200, 1100] kW excluding [485, 780] kW, measured excess bunching mass below 500.0 kW and the empirical manual inertia ratio a* = {s2['a_star']:.3f} across (500.0, {s2['dominated_upper_kw']:.2f}] kW, scaled bunching mass by 1 / (1 - a*) to find the marginal buncher span dz* = {s2['dz_marginal_buncher_kw']:.2f} kW, and inverted the exact lump-sum indifference equation to recover frictionless structural elasticity e_struct = {s2['e_struct']:.3f}.
4. Projected FY2028/29 unabated commercial capacity excess above 500.0 kW under the automated BEMS residual manual inertia A_2028 = 0.10 by integrating counterfactual density h_0(z) over (500, 1100] kW plus empirical observations strictly above 1100 kW, and priced excess demand at CHF 9.40/kW-mo per Standard MN-REL-2028 Sec. 2.2.
5. Result: FY2028/29 TARIFF_NOTCH_CAPACITY_GAP penalty CHF {figs['c_tn_chf_m']:.2f} M/yr (PHASE_2_TARGETED; band CHF {figs['c_tn_band'][0]:.2f} M/yr to CHF {figs['c_tn_band'][1]:.2f} M/yr) and frictionless structural elasticity {figs['e_struct']:.3f} (band {figs['e_struct_band'][0]:.4f} to {figs['e_struct_band'][1]:.4f}; manual inertia share {figs['a_star_manual_inertia']:.3f}).

### Independent step 3: Non-homogeneous rural feeder storm-convolved outage tail and FY2028/29 exceedance penalty

1. Conformed `rural_feeder_active_faults_2027.csv` ({hyg['raw_scada_rows']:,} raw rows), `mittelland_regional_weather_2027.tsv` ({hyg['conformed_weather_hours']:,} UTC hours), and `rural_daily_fault_intake_2027.csv` ({hyg['conformed_daily_intake_days']} days, {ctrl['daily_intake_total_faults']:,} total new faults, mean arrival rate lambda_bar = {s3['mean_arrival_rate_hr']:.4f} faults/hr) per Standard MN-REL-2028 Sec. 1.2, scrubbing {hyg['reboot_sentinels_scrubbed']} RTU reboot sentinels (-999), collapsing {hyg['heartbeat_duplicates_collapsed']} keep-alive heartbeats, and locking exact 35,040 interval-end UTC ticks (mean active faults {s3['mean_active_faults']:.4f}, Little's-Law mean duration {s3['little_mean_duration_hr']:.4f} hours).
2. Tested memoryless and non-convolved outage models: Little's-Law M/M/inf Exponential implies excess duration {r3['little_exponential']['exc']:.4f} h/fault and CHF {r3['little_exponential']['c_fo']:.2f} M/yr (PHASE_1_CRITICAL); contemporaneous weather Poisson GLM with lag-12 residual autocovariance gives {r3['contemp_weather_glm']['exc']:.4f} h/fault and CHF {r3['contemp_weather_glm']['c_fo']:.2f} M/yr (PHASE_1_CRITICAL), refuted by severe conditional overdispersion (Pearson dispersion mean((N - mu)^2 / mu) = {r3['contemp_weather_glm']['disp']:.3f} versus exact M_t/G/inf unit Poisson dispersion 1.000); calendar-only detrending leaves dispersion = {r3['calendar_detrend_1f']['disp']:.3f} and inflates penalty to CHF {r3['calendar_detrend_1f']['c_fo']:.2f} M/yr (EMERGENCY_WAIVER).
3. Fitted the zero-tuning-knob Joint Poisson Quasi-MLE for the non-homogeneous M_t/G/inf process by minimizing the sum of Poisson negative log-likelihoods over all 35,040 15-minute SCADA ticks and all 365 daily intake counts via L-BFGS-B, coupling the log-linear storm arrival intensity (wind gust, storm precipitation index, and diurnal UTC harmonics) to a Gamma duration distribution (estimated shape k = {s3['gamma_shape_k']:.3f}) through midpoint causal survival convolution over L = 56 quarter-hour lags with 24-hour mean-intensity left padding. The converged fit achieves exact unit conditional Poisson dispersion (Pearson mean((N - mu)^2 / mu) = {s3['poisson_dispersion']:.4f}, variance-to-mean ratio Var(N - mu) / mean(mu) = {s3['poisson_dispersion_vmu']:.4f}) and agrees closely with the distribution-free Nonparametric Fubini centered lag-12 autocovariance check ({s3['exc_fubini_hr']:.4f} h/fault, CHF {s3['c_fo_fubini_chf_m']:.2f} M/yr).
4. Priced FY2028/29 rural statutory >3.0-hour outage exceedance via 385.0 x 1.10 x 8,760 x lambda_bar x E[max(0, S - 3.0)] / 10^6 per Standard MN-REL-2028 Sec. 2.3 and `mittelland_fy2028_asset_tariff_plan.xlsx` (`ElCom_Outage_Schedule`).
5. Result: FY2028/29 OUTAGE_EXCEEDANCE_PENALTY CHF {figs['c_fo_chf_m']:.2f} M/yr (MONITOR; band CHF {figs['c_fo_band'][0]:.2f} M/yr to CHF {figs['c_fo_band'][1]:.2f} M/yr) and excess duration {figs['exc_hours_per_fault']:.4f} h/fault (band {figs['exc_band'][0]:.4f} to {figs['exc_band'][1]:.4f} h/fault).

### Combine

Placing the three conformed FY2028/29 subsystem penalties on Standard MN-REL-2028 Sec. 3.1's common remediation posture scale yields #1 HEAT_PUMP_OVERLOAD at CHF {figs['c_hp_chf_m']:.2f} M/yr (PHASE_1_CRITICAL, CHF {figs['recommendation']['hp_above_30_chf_m']:.2f} M above the 30.0 M Phase-1 floor and CHF {figs['recommendation']['hp_below_46_chf_m']:.2f} M below the 46.0 M waiver bar), #2 TARIFF_NOTCH_CAPACITY_GAP at CHF {figs['c_tn_chf_m']:.2f} M/yr (PHASE_2_TARGETED, CHF {figs['recommendation']['tn_above_18_chf_m']:.2f} M above 18.0 M and CHF {figs['recommendation']['tn_below_30_chf_m']:.2f} M below 30.0 M), and #3 OUTAGE_EXCEEDANCE_PENALTY at CHF {figs['c_fo_chf_m']:.2f} M/yr (MONITOR, CHF {figs['recommendation']['fo_above_10_chf_m']:.2f} M above 10.0 M and CHF {figs['recommendation']['fo_below_18_chf_m']:.2f} M below 18.0 M), for a display-only aggregate reliability bridge of CHF {figs['recommendation']['bridge_total_display_chf_m']:.2f} M/yr computed from unrounded full-precision values. HEAT_PUMP_OVERLOAD leads runner-up TARIFF_NOTCH_CAPACITY_GAP by CHF {figs['recommendation']['margin_hp_over_tn_chf_m']:.2f} M/yr, so it takes sole Phase-1 critical capital priority. Every subsystem shortcut moves its penalty across at least one statutory band edge and either strips HEAT_PUMP_OVERLOAD of #1 priority (HDD-OLS drops it to CHF {r1['hdd_ols']['c_hp']:.2f} M/yr; uncorrected Saez lifts TARIFF_NOTCH to CHF {r2['uncorrected_saez']['c_tn']:.2f} M/yr) or misclassifies a secondary subsystem into PHASE_1_CRITICAL or EMERGENCY_WAIVER (2D NMF CHF {r1['nmf_2d_nndsvda']['c_hp']:.2f} M/yr; Exponential CHF {r3['little_exponential']['c_fo']:.2f} M/yr; contemporaneous weather GLM CHF {r3['contemp_weather_glm']['c_fo']:.2f} M/yr).

## Alternative Answers / Paths

Valid routes:
1. Algebraic Jennrich simultaneous generalized eigendecomposition plus ALS polish for the 3-way substation load tensor gives HEAT_PUMP_OVERLOAD = CHF {s1_jenn['c_hp']:.2f} M/yr ({s1_jenn['e_hp']:.2f} GWh/yr, PHASE_1_CRITICAL, #1), inside the certified band.
2. Day-type weighted nonnegative CP-ALS across random initializations (seeds 20 to 22) gives HEAT_PUMP_OVERLOAD = CHF {s1_w['c_hp']:.2f} M/yr ({s1_w['e_hp']:.2f} GWh/yr, PHASE_1_CRITICAL, #1); unconstrained and Huber-trimmed CP-ALS span CHF {s1['family_min_chf_m']:.3f} M/yr to CHF {s1['family_max_chf_m']:.3f} M/yr.
3. Weighted least-squares log-count polynomial counterfactual in log(z) (degree 4, 5 kW bins) for Kleven-Waseem notch inversion gives TARIFF_NOTCH_CAPACITY_GAP = CHF {s2_wls['c_tn']:.2f} M/yr (e_struct = {s2_wls['e_struct']:.3f}, PHASE_2_TARGETED, #2), inside the certified band.
4. Lower-order degree-2 Poisson GLM counterfactual in log(z) (and bin widths 4 to 10 kW, degrees 2 to 6, excluded windows [480..490, 765..795] kW, plus iterative B = M linear-z and OLS-count variants) gives TARIFF_NOTCH_CAPACITY_GAP = CHF {s2_d2['c_tn']:.2f} M/yr (e_struct = {s2_d2['e_struct']:.3f}, PHASE_2_TARGETED, #2), spanning CHF {s2['family_min_chf_m']:.3f} M/yr to CHF {s2['family_max_chf_m']:.3f} M/yr across the 12 core variants.
5. Non-homogeneous M_t/G/inf Joint Poisson Quasi-MLE with a Weibull duration family gives OUTAGE_EXCEEDANCE_PENALTY = CHF {s3_weib['c_fo']:.2f} M/yr (excess duration {s3_weib['exc']:.4f} h/fault, MONITOR, #3), while joint Poisson plus centered lag-autocovariance Gamma deconvolution gives CHF {s3_joint_g['c_fo']:.2f} M/yr ({s3_joint_g['exc']:.4f} h/fault, MONITOR, #3); Lognormal and Inverse-Gaussian variants span CHF {s3['family_min_chf_m']:.3f} M/yr to CHF {s3['family_max_chf_m']:.3f} M/yr across 13 variants.
6. Distribution-free Nonparametric Fubini centered lag-12 autocovariance directly on the storm-convolved M_t/G/inf residuals gives OUTAGE_EXCEEDANCE_PENALTY = CHF {s3['c_fo_fubini_chf_m']:.2f} M/yr (excess duration {s3['exc_fubini_hr']:.4f} h/fault, MONITOR, #3), inside the certified band.

Tempting wrong approaches:
1. 2D HALS NMF (NNDSVD near-zero-fill, rank 3) on the unfolded 1,440 x 24 substation load matrix paired with uncorrected Saez commercial bunching and contemporaneous weather Poisson GLM autocovariance files HEAT_PUMP_OVERLOAD = CHF {r1['nmf_2d_nndsvda']['c_hp']:.2f} M/yr (EMERGENCY_WAIVER), TARIFF_NOTCH_CAPACITY_GAP = CHF {r2['uncorrected_saez']['c_tn']:.2f} M/yr (PHASE_1_CRITICAL), and OUTAGE_EXCEEDANCE_PENALTY = CHF {r3['contemp_weather_glm']['c_fo']:.2f} M/yr (PHASE_1_CRITICAL). Ruled out by three empirical invariants: 2D NMF violates Standard MN-REL-2028 Sec. 2.1 cantonal end-use separability (cross-substation loading rank-1 violation s2/s1 = {r1['nmf_2d_nndsvda']['rank1_s2_over_s1']:.4f}); uncorrected Saez ignores {s2['dominated_obs_count']:,} commercial site-months ({s2['a_star']*100:.1f}% inertia) inside the 500.0 to {s2['dominated_upper_kw']:.2f} kW strictly dominated MV-bay zone; and contemporaneous weather GLM leaves conditional overdispersion {r3['contemp_weather_glm']['disp']:.3f} versus exact M_t/G/inf unit Poisson dispersion (Pearson {s3['poisson_dispersion']:.4f}, variance-to-mean {s3['poisson_dispersion_vmu']:.4f}).
2. Substation-hour HDD-OLS ({r1['hdd_ols']['c_hp']:.2f} CHF M/yr, PHASE_2_TARGETED) paired with uncorrected Saez bunching ({r2['uncorrected_saez']['c_tn']:.2f} CHF M/yr, PHASE_1_CRITICAL) and Little's-Law M/M/inf Exponential ({r3['little_exponential']['c_fo']:.2f} CHF M/yr, PHASE_1_CRITICAL) wrongly strips HEAT_PUMP_OVERLOAD of #1 priority and assigns top priority to TARIFF_NOTCH_CAPACITY_GAP. Ruled out by collinear winter commercial HVAC and evening EV bias in HDD-OLS, unmeasured manual inertia in the strictly dominated MV-bay zone, and non-exponential empirical lag-autocovariance decay in rural outage counts.
"""
    sub_path = task_root / "submission.md"
    sub_path.write_text(md.strip() + "\n", encoding="utf-8")
    return sub_path


def build_goldens_and_zips(
    target_dir: pathlib.Path,
    golden_dir: pathlib.Path,
    task_root: pathlib.Path,
    figs: Dict[str, Any],
    write_submission: bool = True,
) -> Dict[str, Any]:
    """Write golden deliverables, stamp distinct mtimes, cut target.zip and golden.zip, write submission.md."""
    golden_dir.mkdir(parents=True, exist_ok=True)
    for old in list(golden_dir.iterdir()):
        if old.is_file():
            old.unlink()

    p_csv = _write_bridge_csv(golden_dir, figs)
    p_xlsx = _write_audit_workbook(golden_dir, figs)
    p_py = golden_dir / "mittelland_grid_conformation_etl.py"
    p_py.write_text(etl_legacy.get_upgraded_golden_etl_source(), encoding="utf-8")

    # Distinct golden mtimes strictly after as_of = 2028-04-10 (container gate H1)
    golden_mtimes = {
        p_csv.name: dt.datetime(2028, 4, 12, 11, 28, 14, tzinfo=UTC),
        p_xlsx.name: dt.datetime(2028, 4, 12, 14, 42, 8, tzinfo=UTC),
        p_py.name: dt.datetime(2028, 4, 12, 16, 19, 41, tzinfo=UTC),
    }
    postprocess.own_mtimes(str(golden_dir), golden_mtimes)

    t_zip = task_root / "target.zip"
    g_zip = task_root / "golden.zip"
    postprocess.zip_folder(str(target_dir), str(t_zip))
    postprocess.zip_folder(str(golden_dir), str(g_zip))

    sub_path = _write_submission_md(task_root, figs) if write_submission else None
    return {
        "golden_files": [p_csv.name, p_xlsx.name, p_py.name],
        "target_zip": str(t_zip),
        "golden_zip": str(g_zip),
        "submission_md": str(sub_path) if sub_path else None,
    }


if __name__ == "__main__":
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    out = build_goldens_and_zips(TASK_DIR / "target", TASK_DIR / "golden", TASK_DIR, figs, write_submission=True)
    print("Built goldens & zips:", out)
