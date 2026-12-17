#!/usr/bin/env python3
"""Golden deliverables generator for ag_task14 v12 (Warta-Baltyk Sieci S.A.).

Emits all three deliverables in golden/ strictly from generator/figures.json:
  1. warta_baltyk_fy2028_adequacy_filing.json
  2. warta_baltyk_fy2028_adequacy_audit.xlsx (formula-linked, domain-native tabs, scrubbed)
  3. warta_baltyk_capacity_conformation_etl.py (v3.0.0 upgraded standalone pipeline preserving latch)
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any, Dict

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO = TASK_DIR.parent
WRITERS_DIR = REPO / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(WRITERS_DIR) not in sys.path:
    sys.path.insert(0, str(WRITERS_DIR))

import etl_legacy  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Warta-Baltyk Sieci S.A."
UTC_TZ = dt.timezone.utc


def _write_filing_json(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    out_path = golden_dir / "warta_baltyk_fy2028_adequacy_filing.json"
    call = figs["call"]
    s1 = figs["step1_bess"]
    s2 = figs["step2_grid"]
    s3 = figs["step3_thermal"]
    conf = figs["conformation"]

    payload = {
        "schema_version": "WB-CAP-2028-FILING-1.0",
        "organization": figs["organization"],
        "adequacy_zone": figs["adequacy_zone"],
        "standard_reference": figs["standard_reference"],
        "delivery_year": "FY2028/29 (2028-07-01 to 2029-06-30)",
        "as_of_date": figs["as_of_date"],
        "filing_date": "2028-04-14",
        "prepared_by": "Nicole Wojtasiewicz",
        "authorized_by": "Natasza Jop",
        "conformation_seal": figs["conformation_seal"],
        "statutory_escalation_dial": {
            "dial_code": call["dial_code"],
            "dial_mw": call["dial_mw"],
            "tier_vector": {
                "s_A": call["gate_a_tier_idx"],
                "s_B": call["gate_b_tier_idx"],
                "s_C": call["gate_c_tier_idx"],
            },
            "formula": "DIAL_MW = 100 + 55 * s_A + 45 * (2 - s_B) + 20 * (s_C ^ 2)",
            "components_mw": {
                "base_floor_mw": 100,
                "gate_a_wear_term_mw": 55 * call["gate_a_tier_idx"],
                "gate_b_credit_term_mw": 45 * (2 - call["gate_b_tier_idx"]),
                "gate_c_strike_term_mw": 20 * (call["gate_c_tier_idx"] ** 2),
            },
        },
        "adequacy_gates": {
            "GATE_A_BESS_WEAR": {
                "certified_tier_label": s1["tier_label"],
                "certified_tier_index": s1["tier_idx"],
                "mc80_pln_mwh": s1["mc80_pln_mwh"],
                "c1_baseline_pln_mwh": s1["c1_pln_mwh"],
                "c2_crate_slope_pln_mwh": s1["c2_pln_mwh"],
                "c3_soc_holding_pln_mwh_hr": s1["c3_pln_mwh_hr"],
                "evaluated_at": {"discharge_c_rate": 0.80, "soc_fraction": 0.50},
                "estimator_summary": "Pontryagin interior-arc KKT complementary slackness and Keshavarz-Wang-Boyd convex KKT inverse QP",
                "specification_range_mc80_pln_mwh": [s1["family_mc80_min"], s1["family_mc80_max"]],
                "forward_dispatch_replay_r2": s1["referee"]["golden_r2"],
                "interior_arcs_count": s1["n_interior_arcs"],
            },
            "GATE_B_GRID_CREDIT": {
                "certified_tier_label": s2["tier_label"],
                "certified_tier_index": s2["tier_idx"],
                "g_offset_mw": s2["g_offset_mw"],
                "abs_beta_grid_pln_kw_yr": s2["abs_beta_grid"],
                "signed_beta_grid_pln_kw_yr": s2["signed_beta_grid"],
                "fy2028_planned_access_sum": figs["statutory_constants"]["dz_2028_sum"],
                "peaker_avoided_pln_kw_yr": figs["statutory_constants"]["peaker_avoided_pln_kw_yr"],
                "estimator_summary": "Borusyak-Hull counterfactual 18-of-72 multi-hop 220 kV graph-lottery permutation recentering (B=1,500, seed=141248)",
                "specification_range_mw": [s2["family_mw_min"], s2["family_mw_max"]],
                "expected_exposure_balance_t": s2["referee"]["golden_balance_t"],
            },
            "GATE_C_RESERVE_STRIKE": {
                "certified_tier_label": s3["tier_label"],
                "certified_tier_index": s3["tier_idx"],
                "c_res_pln_mwh": s3["c_res_pln_mwh"],
                "hr_phys_mwh_th_per_mwh_el": s3["hr_phys"],
                "ef_tco2_per_mwh_el": s3["ef_tco2_mwh"],
                "vom_at_qref_pln_mwh": s3["vom_at_qref_pln_mwh"],
                "evaluated_at": {"ttf_gas_pln_mwh_th": 108.0, "eu_ets_co2_pln_t": 240.0, "q_ref": 0.75},
                "estimator_summary": "Hortacsu-Puller multi-unit uniform-price wholesale residual-demand kernel slope inversion",
                "specification_range_c_res_pln_mwh": [s3["family_c_min"], s3["family_c_max"]],
                "regime_cost_invariance_gap_pln_mwh": s3["referee"]["golden_gap_pln"],
            },
        },
        "feed_conformation_control_totals": {
            "bess_raw_rows": conf["bess_raw_rows"],
            "bess_conformed_hourly_rows": conf["bess_conformed_rows"],
            "bess_heartbeats_filtered": conf["bess_heartbeats_dropped"],
            "bess_kw_rows_scaled_to_mw": conf["bess_kw_rows_converted"],
            "substations_hv": conf["substations_hv"],
            "base_lines_110kv": conf["base_lines_110kv"],
            "coastal_landing_hubs": conf["coastal_landing_hubs"],
            "candidate_corridors_220kv": conf["candidate_corridors_220kv"],
            "approved_corridors_220kv": conf["approved_corridors_220kv"],
            "deferred_corridors_220kv": conf["deferred_corridors_220kv"],
            "nodal_jsonl_final_legs": conf["nodal_jsonl_final_legs"],
            "nodal_jsonl_provisional_reversed_filtered": conf["nodal_jsonl_reversed_dropped"],
            "wholesale_bids_raw_rows": conf["bids_raw_rows"],
            "wholesale_bids_active_steps": conf["bids_active_rows"],
            "wholesale_bids_superseded_filtered": conf["bids_superseded_dropped"],
            "market_clearing_hours": conf["market_clearing_hours"],
        },
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out_path


def _style_table_header(ws, row_idx: int, n_cols: int) -> None:
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _style_section_banner(ws, row_idx: int, title: str, n_cols: int) -> None:
    ws.cell(row=row_idx, column=1, value=title)
    fill = PatternFill("solid", fgColor="DCE6F1")
    font = Font(name="Calibri", size=11, bold=True, color="1B365D")
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font


def _write_audit_workbook(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    """Build formula-linked domain-native Excel audit workbook scrubbed via postprocess.py."""
    out_path = golden_dir / "warta_baltyk_fy2028_adequacy_audit.xlsx"
    wb = openpyxl.Workbook()

    s1 = figs["step1_bess"]
    s2 = figs["step2_grid"]
    s3 = figs["step3_thermal"]
    conf = figs["conformation"]
    st = figs["statutory_constants"]

    thin = Side(style="thin", color="D9D9D9")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    bold_font = Font(name="Calibri", size=10, bold=True)
    title_font = Font(name="Calibri", size=13, bold=True, color="1B365D")
    call_fill = PatternFill("solid", fgColor="E2EFDA")

    # ---- Tab 1: 00_Adequacy_Filing ----
    ws0 = wb.active
    ws0.title = "00_Adequacy_Filing"
    ws0["A1"] = "Warta-Baltyk Sieci S.A. - FY2028/29 Generation Capacity Adequacy Audit Filing"
    ws0["A1"].font = title_font
    ws0["A2"] = (
        f"Recommendation: Certify {figs['call']['dial_code']} ({figs['call']['dial_mw']} MW) under three-gate profile "
        f"{s1['tier_label']} / {s2['tier_label']} / {s3['tier_label']} for Pomerania and Wielkopolska."
    )
    ws0["A2"].font = Font(name="Calibri", size=11, bold=True, color="1F4E78")
    ws0["A2"].fill = call_fill

    ws0["A4"] = "Standard Reference"
    ws0["B4"] = figs["standard_reference"]
    ws0["C4"] = "As-Of Date"
    ws0["D4"] = figs["as_of_date"]
    ws0["E4"] = "Conformation Seal"
    ws0["F4"] = figs["conformation_seal"]
    for c in ("A4", "C4", "E4"):
        ws0[c].font = bold_font

    ws0.append([])  # row 5
    ws0.append([
        "Adequacy Gate", "Primary Metric", "Unit", "Certified Estimate",
        "Secondary Parameter", "Tier Index (s)", "Certified Tier Label", "Dial Contribution (MW)",
    ])
    _style_table_header(ws0, 6, 8)

    # Row 7: Gate A (linked to 02_BESS_Cycling_Wear)
    ws0.append([
        "GATE_A_BESS_WEAR",
        "BESS marginal wear at 0.80 C (MC80)",
        "PLN/MWh",
        "='02_BESS_Cycling_Wear'!B6",
        "='02_BESS_Cycling_Wear'!B5",
        "=IF(D7<'05_FY2028_Assumptions'!B15,0,IF(D7<'05_FY2028_Assumptions'!C15,1,2))",
        '=IF(F7=0,"TIER_1_LOW_WEAR",IF(F7=1,"TIER_2_MODERATE_WEAR","TIER_3_HIGH_WEAR"))',
        "='05_FY2028_Assumptions'!B20*F7",
    ])
    # Row 8: Gate B (linked to 03_HV_Corridor_Credit)
    ws0.append([
        "GATE_B_GRID_CREDIT",
        "FY2028/29 Grid-Access Offset (G_offset)",
        "MW",
        "='03_HV_Corridor_Credit'!B8",
        "='03_HV_Corridor_Credit'!B4",
        "=IF(D8<'05_FY2028_Assumptions'!B16,0,IF(D8<'05_FY2028_Assumptions'!C16,1,2))",
        '=IF(F8=0,"TIER_1_LOW_CREDIT",IF(F8=1,"TIER_2_MODERATE_CREDIT","TIER_3_HIGH_CREDIT"))',
        "='05_FY2028_Assumptions'!B21*(2-F8)",
    ])
    # Row 9: Gate C (linked to 04_Thermal_Reserve_Cost)
    ws0.append([
        "GATE_C_RESERVE_STRIKE",
        "Strategic Thermal Avoidable Cost (c_res)",
        "PLN/MWh",
        "='04_Thermal_Reserve_Cost'!B8",
        "='04_Thermal_Reserve_Cost'!B4",
        "=IF(D9<'05_FY2028_Assumptions'!B17,0,IF(D9<'05_FY2028_Assumptions'!C17,1,2))",
        '=IF(F9=0,"TIER_1_LOW_STRIKE",IF(F9=1,"TIER_2_STANDARD_STRIKE","TIER_3_HIGH_STRIKE"))',
        "='05_FY2028_Assumptions'!B22*(F9^2)",
    ])
    # Row 10: Base Floor
    ws0.append([
        "BASE_ESCALATION_FLOOR",
        "Statutory Baseline Reserve Floor",
        "MW",
        "='05_FY2028_Assumptions'!B19",
        "",
        "",
        "STATUTORY_BASE",
        "='05_FY2028_Assumptions'!B19",
    ])
    # Row 11: Total Escalation Dial
    ws0.append([
        "FIRM_RESERVE_ESCALATION_DIAL",
        "Total Statutory Escalation Dial",
        "MW",
        "=SUM(H7:H10)",
        "",
        "",
        '="DIAL_"&ROUND(D11,0)&"MW"',
        "=SUM(H7:H10)",
    ])
    for r in range(7, 12):
        for c in range(1, 9):
            ws0.cell(row=r, column=c).border = cell_border
            if r == 11:
                ws0.cell(row=r, column=c).font = bold_font
                ws0.cell(row=r, column=c).fill = call_fill
        ws0.cell(row=r, column=4).number_format = "#,##0.00"
        ws0.cell(row=r, column=5).number_format = "#,##0.000" if r in (8, 9) else "#,##0.00"
        ws0.cell(row=r, column=8).number_format = "#,##0"
    ws0.cell(row=11, column=4).number_format = "#,##0"

    ws0.append([])
    _style_section_banner(ws0, 13, "Engineering Diagnostics Summary (Non-Target Structural Checks)", 8)
    ws0.append(["Gate", "Diagnostic Metric", "Certified Model", "Unadjusted Baseline", "Standard Textbook Benchmark", "Engineering Interpretation", "", ""])
    _style_table_header(ws0, 14, 6)
    ws0.append([
        "GATE_A_BESS_WEAR", "Forward 25-Block Optimal Dispatch Replay R^2",
        s1["referee"]["golden_r2"], s1["referee"]["direct_r2"], s1["referee"]["rigorous_r2"],
        "KKT/KWB reproduces observed hourly dispatch; spread OLS fails replay",
    ])
    ws0.append([
        "GATE_B_GRID_CREDIT", "Expected-Exposure Residual Balance |t|-stat",
        s2["referee"]["golden_balance_t"], s2["referee"]["direct_balance_t"], s2["referee"]["rigorous_balance_t"],
        "Permutation recentering removes multi-hop hub imbalance (|t|=0.00)",
    ])
    ws0.append([
        "GATE_C_RESERVE_STRIKE", "Focal-Block Outage/Wind Cost Invariance Gap (PLN/MWh)",
        s3["referee"]["golden_gap_pln"], s3["referee"]["direct_gap_pln"], s3["referee"]["rigorous_gpv_gap_pln"],
        "Residual-demand inversion holds physical cost invariant across regimes",
    ])
    for col, w in zip("ABCDEFGH", [28, 42, 16, 18, 22, 16, 26, 22]):
        ws0.column_dimensions[col].width = w
    ws0.freeze_panes = "A7"

    # ---- Tab 2: 01_Feed_Conformation ----
    ws1 = wb.create_sheet("01_Feed_Conformation")
    ws1["A1"] = "Calendar-2027 Multi-Format Operational Feed Conformation Audit"
    ws1["A1"].font = title_font
    ws1.append(["Operational Stream", "Source File", "Raw Records", "Filtered / Superseded", "Conformed Records", "Conformation Rule Applied"])
    _style_table_header(ws1, 2, 6)
    ws1.append(["BESS Hourly Dispatch", "bess_storage_dispatch_2027.csv", conf["bess_raw_rows"], conf["bess_heartbeats_dropped"], conf["bess_conformed_rows"], f"Drop HEARTBEAT, scale {conf['bess_kw_rows_converted']} kW rows to MW, CET/CEST UTC index"])
    ws1.append(["HV Nodal Congestion", "nodal_congestion_settlements_2027.jsonl", conf["nodal_jsonl_raw_lines"], conf["nodal_jsonl_reversed_dropped"], conf["nodal_jsonl_final_legs"], "Retain FINAL monthly legs, sum 12 months per substation (360 substations)"])
    ws1.append(["Wholesale Day-Ahead Bids", "wholesale_day_ahead_bids_2027.csv", conf["bids_raw_rows"], conf["bids_superseded_dropped"], conf["bids_active_rows"], "Parse semicolon/comma decimals, keep max submission_rev per (hour, firm, block)"])
    ws1.append(["Hourly Market Clearing", "hourly_market_clearing_2027.tsv", conf["market_clearing_hours"], 0, conf["market_clearing_hours"], "150 peak market days x 8 peak/shoulder hours"])
    ws1.append(["Daily Commodity Indices", "gas_carbon_indices_2027.json", conf["commodity_index_days"], 0, conf["commodity_index_days"], "TTF gas (PLN/MWh_th) and EU-ETS carbon (PLN/tCO2)"])
    ws1.append(["Total Event Records", "All Primary Operational Streams", "=SUM(C3:C7)", "=SUM(D3:D7)", "=SUM(E3:E7)", f"Conformation Seal: {figs['conformation_seal']}"])
    for r in range(3, 9):
        for c in range(1, 7):
            ws1.cell(row=r, column=c).border = cell_border
            if r == 8:
                ws1.cell(row=r, column=c).font = bold_font
        for c in (3, 4, 5):
            ws1.cell(row=r, column=c).number_format = "#,##0"

    ws1.append([])
    _style_section_banner(ws1, 10, "Conformed BESS Fleet Operational Summary (Calendar-2027)", 6)
    ws1.append(["BESS ID", "Site Name", "Nameplate E_max (MWh)", "Total Charge (MWh)", "Total Discharge (MWh)", "Max Balance Residual (MWh)"])
    _style_table_header(ws1, 11, 6)
    bess_ops = figs["descriptive_summaries"]["bess_operations"]
    for bid in sorted(bess_ops):
        bo = bess_ops[bid]
        ws1.append([bid, bo["site_name"], bo["emax_mwh"], bo["total_charge_mwh"], bo["total_discharge_mwh"], bo["max_energy_balance_residual_mwh"]])
    ws1.append(["Portfolio Total", "5 Installations", "=SUM(C12:C16)", "=SUM(D12:D16)", "=SUM(E12:E16)", "=MAX(F12:F16)"])
    ws1.cell(row=17, column=1).font = bold_font
    for col, w in zip("ABCDEF", [26, 38, 18, 22, 20, 56]):
        ws1.column_dimensions[col].width = w
    ws1.freeze_panes = "A3"

    # ---- Tab 3: 02_BESS_Cycling_Wear ----
    ws2 = wb.create_sheet("02_BESS_Cycling_Wear")
    ws2["A1"] = "Gate A: Utility-Scale BESS Marginal Cycling-Degradation Cost Estimation"
    ws2["A1"].font = title_font
    ws2.append(["Parameter / Output", "Value", "Unit", "Basis"])
    _style_table_header(ws2, 2, 4)
    ws2.append(["Baseline linear cycling wear (c1)", s1["c1_pln_mwh"], "PLN/MWh", "Pontryagin interior-arc KKT OLS (h<=24h)"])
    ws2.append(["Quadratic C-rate stress slope (c2)", s1["c2_pln_mwh"], "PLN/MWh per C", "Certified incremental C-rate slope"])
    ws2.append(["Calendar SoC holding stress (c3)", s1["c3_pln_mwh_hr"], "PLN/MWh-hr", "Mid-band SoC co-state drift coefficient"])
    ws2.append(["Certified MC80 at 0.80 C and 50% SoC", "=B3+B4*'05_FY2028_Assumptions'!B4", "PLN/MWh", "c1 + 0.80 * c2"])
    ws2.append(["Strictly interior KKT charge-discharge arcs", s1["n_interior_arcs"], "arcs", "Zero intermediate SoC boundary hits"])
    ws2.append(["SoC boundary-touching arcs excluded", s1["n_boundary_arcs"], "arcs", "Carry nonzero binding SoC scarcity duals"])
    ws2.append(["Forward 25-block optimal dispatch replay R^2", s1["referee"]["golden_r2"], "R^2", "Non-target replay fidelity across 5 BESS sites"])
    ws2.cell(row=6, column=1).font = bold_font
    ws2.cell(row=6, column=2).font = bold_font
    for r in range(3, 10):
        ws2.cell(row=r, column=2).number_format = "#,##0.00" if r not in (7, 8, 9) else ("#,##0" if r in (7, 8) else "0.0000")

    ws2.append([])
    _style_section_banner(ws2, 11, "Specification Sensitivity Across Structural KKT / KWB Estimators and Non-Structural Benchmarks", 4)
    ws2.append(["Specification", "MC80 (PLN/MWh)", "c2 Slope (PLN/MWh)", "Resulting Gate A Tier"])
    _style_table_header(ws2, 12, 4)
    for k, v in s1["variants"].items():
        r_i = ws2.max_row + 1
        ws2.append([f"Structural: {k}", v["mc80"], v["c2"], f'=IF(B{r_i}<145,"TIER_1_LOW_WEAR",IF(B{r_i}<215,"TIER_2_MODERATE_WEAR","TIER_3_HIGH_WEAR"))'])
    for lbl, mc_v, c2_v in [
        ("Benchmark: Realized daily arbitrage spread", s1["rivals"]["direct_daily_spread_mc80"], s1["rivals"]["direct_daily_spread_c2"]),
        ("Benchmark: All-cycle arbitrage spread OLS", s1["rivals"]["all_cycle_ols_mc80"], s1["rivals"]["all_cycle_ols_c2"]),
        ("Benchmark: Interior power only (no SoC boundary/c3)", s1["rivals"]["interior_power_only_mc80"], s1["rivals"]["interior_power_only_c2"]),
        ("Benchmark: 5th-percentile daily spread cutoff", s1["rivals"]["p05_cutoff_mc80"], s1["rivals"]["p05_cutoff_c2"]),
    ]:
        r_i = ws2.max_row + 1
        ws2.append([lbl, mc_v, c2_v, f'=IF(B{r_i}<145,"TIER_1_LOW_WEAR",IF(B{r_i}<215,"TIER_2_MODERATE_WEAR","TIER_3_HIGH_WEAR"))'])
    for col, w in zip("ABCD", [48, 18, 20, 44]):
        ws2.column_dimensions[col].width = w
    ws2.freeze_panes = "A3"

    # ---- Tab 4: 03_HV_Corridor_Credit ----
    ws3 = wb.create_sheet("03_HV_Corridor_Credit")
    ws3["A1"] = "Gate B: Multi-Hop 220 kV Permitting Lottery Congestion Relief and FY2028/29 Peaking Credit"
    ws3["A1"].font = title_font
    ws3.append(["Parameter / Output", "Value", "Unit", "Basis"])
    _style_table_header(ws3, 2, 4)
    ws3.append(["Signed causal congestion relief (beta_grid)", s2["signed_beta_grid"], "PLN/kW-yr / unit", "Borusyak-Hull permutation recentering (B=1,500, seed=141248)"])
    ws3.append(["Causal congestion relief magnitude |beta_grid|", "=ABS(B3)", "PLN/kW-yr / unit", "Certified causal relief per Baltic clean-corridor access unit"])
    ws3.append(["Aggregate FY2028/29 planned access increment", "='05_FY2028_Assumptions'!B8", "access units", "Sum of 360 substations dz_2028 in wb_fy2028_capacity_plan.xlsx"])
    ws3.append(["Avoided peaking-unit fixed annuity (C_peaker)", "='05_FY2028_Assumptions'!B7", "PLN/kW-yr", "Standard WB-CAP-2028 Sec. 2.2"])
    ws3.append(["Structural hub pressure t-statistic (gamma_hub)", s2["referee"]["gamma_hub_t"], "t-stat", "Confirms severe multi-corridor growth correlation with mu_i"])
    ws3.append(["Certified FY2028/29 Peaking-Capacity Offset (G_offset)", "=B4*B5/B6", "MW", "|beta_grid| * sum(dz_2028) / C_peaker"])
    ws3.append(["Residualized expected-exposure balance |t|-stat", s2["referee"]["golden_balance_t"], "t-stat", "Zero residual correlation with counterfactual expected exposure"])
    ws3.cell(row=8, column=1).font = bold_font
    ws3.cell(row=8, column=2).font = bold_font
    ws3.cell(row=3, column=2).number_format = "0.000"
    ws3.cell(row=4, column=2).number_format = "0.000"
    ws3.cell(row=5, column=2).number_format = "#,##0.0"
    ws3.cell(row=6, column=2).number_format = "#,##0.0"
    ws3.cell(row=8, column=2).number_format = "#,##0.00"

    ws3.append([])
    _style_section_banner(ws3, 11, "Specification Sensitivity Across Borusyak-Hull Recentering Estimators and Unrecentered Benchmarks", 4)
    ws3.append(["Specification", "G_offset (MW)", "|beta_grid| (PLN/kW-yr)", "Resulting Gate B Tier"])
    _style_table_header(ws3, 12, 4)
    for k, v in s2["variants"].items():
        r_i = ws3.max_row + 1
        ws3.append([f"Recentered: {k}", v["g_offset_mw"], v["abs_beta"], f'=IF(B{r_i}<110,"TIER_1_LOW_CREDIT",IF(B{r_i}<190,"TIER_2_MODERATE_CREDIT","TIER_3_HIGH_CREDIT"))'])
    for lbl, mw_v, bt_v in [
        ("Benchmark: Exogenous-lottery OLS (unrecentered)", s2["rivals"]["direct_lottery_ols_mw"], s2["rivals"]["direct_lottery_ols_beta"]),
        ("Benchmark: Rich all-graph-feature OLS (R^2=0.845)", s2["rivals"]["rigorous_all_graph_ols_mw"], s2["rivals"]["rigorous_all_graph_ols_beta"]),
        ("Benchmark: Linear endpoint scaling (18/72)*dZ_all72", s2["rivals"]["linear_endpoint_1f_mw"], s2["rivals"]["linear_endpoint_1f_beta"]),
        ("Benchmark: Non-incident substation subsetting", s2["rivals"]["non_incident_cutoff_mw"], s2["rivals"]["non_incident_cutoff_beta"]),
        ("Benchmark: Inverse-odds rescaling (3x)", s2["rivals"]["inverse_odds_over_mw"], s2["rivals"]["inverse_odds_over_beta"]),
    ]:
        r_i = ws3.max_row + 1
        ws3.append([lbl, mw_v, bt_v, f'=IF(B{r_i}<110,"TIER_1_LOW_CREDIT",IF(B{r_i}<190,"TIER_2_MODERATE_CREDIT","TIER_3_HIGH_CREDIT"))'])
    for col, w in zip("ABCD", [50, 18, 22, 48]):
        ws3.column_dimensions[col].width = w
    ws3.freeze_panes = "A3"

    # ---- Tab 5: 04_Thermal_Reserve_Cost ----
    ws4 = wb.create_sheet("04_Thermal_Reserve_Cost")
    ws4["A1"] = "Gate C: Strategic Thermal Reserve Avoidable Marginal Cost and Physical Heat Rate"
    ws4["A1"].font = title_font
    ws4.append(["Parameter / Output", "Value", "Unit", "Basis"])
    _style_table_header(ws4, 2, 4)
    ws4.append(["Strategic fleet scope", "GEN-NORTH & GEN-WEST", "2 operators", "Designated strategic thermal reserve portfolio"])
    ws4.append(["Physical incremental heat rate (HR_phys)", s3["hr_phys"], "MWh_th/MWh_el", "Hortacsu-Puller residual-demand inverted cost regression"])
    ws4.append(["Physical carbon emission factor (EF)", s3["ef_tco2_mwh"], "tCO2/MWh_el", "Inverted physical cost EU-ETS slope"])
    ws4.append(["Variable O&M intercept at Q_REF = 0.75", s3["vom_at_qref_pln_mwh"], "PLN/MWh", "Inverted physical cost intercept at rated dispatch"])
    ws4.append(["Outage/wind physical cost invariance gap", s3["referee"]["golden_gap_pln"], "PLN/MWh", "Versus 117.01 direct OLS and 120.82 single-unit GPV"])
    ws4.append(["Certified FY2028/29 Avoidable Cost (c_res)", "=B6+B4*'05_FY2028_Assumptions'!B11+B5*'05_FY2028_Assumptions'!B12", "PLN/MWh", "VOM + HR_phys * 108.0 + EF * 240.0"])
    ws4.cell(row=8, column=1).font = bold_font
    ws4.cell(row=8, column=2).font = bold_font
    ws4.cell(row=4, column=2).number_format = "0.000"
    ws4.cell(row=5, column=2).number_format = "0.000"
    ws4.cell(row=6, column=2).number_format = "#,##0.00"
    ws4.cell(row=7, column=2).number_format = "#,##0.00"
    ws4.cell(row=8, column=2).number_format = "#,##0.00"

    ws4.append([])
    _style_section_banner(ws4, 10, "Specification Sensitivity Across Hortacsu-Puller Estimators and Uninverted Offer Benchmarks", 4)
    ws4.append(["Specification", "c_res (PLN/MWh)", "HR_phys (MWh_th/MWh_el)", "Resulting Gate C Tier"])
    _style_table_header(ws4, 11, 4)
    for k, v in s3["variants"].items():
        r_i = ws4.max_row + 1
        ws4.append([f"Inverted: {k}", v["c_res"], v["hr_phys"], f'=IF(B{r_i}<295,"TIER_1_LOW_STRIKE",IF(B{r_i}<375,"TIER_2_STANDARD_STRIKE","TIER_3_HIGH_STRIKE"))'])
    for lbl, c_v, hr_v in [
        ("Benchmark: Raw gas/CO2 strategic offer OLS", s3["rivals"]["direct_offer_ols_c"], s3["rivals"]["direct_offer_ols_hr"]),
        ("Benchmark: Single-unit Pay-As-Bid GPV", s3["rivals"]["rigorous_gpv_c"], s3["rivals"]["rigorous_gpv_hr"]),
        ("Benchmark: Sister-unit outage slicing", s3["rivals"]["sister_outage_1f_c"], s3["rivals"]["sister_outage_1f_hr"]),
        ("Benchmark: Linear inframarginal-MW extrapolation", s3["rivals"]["linear_s_cutoff_c"], s3["rivals"]["linear_s_cutoff_hr"]),
        ("Benchmark: Fringe CHP substitution (GEN-RIV3)", s3["rivals"]["fringe_chp_over_c"], s3["rivals"]["fringe_chp_over_hr"]),
    ]:
        r_i = ws4.max_row + 1
        ws4.append([lbl, c_v, hr_v, f'=IF(B{r_i}<295,"TIER_1_LOW_STRIKE",IF(B{r_i}<375,"TIER_2_STANDARD_STRIKE","TIER_3_HIGH_STRIKE"))'])
    for col, w in zip("ABCD", [50, 18, 24, 48]):
        ws4.column_dimensions[col].width = w
    ws4.freeze_panes = "A3"

    # ---- Tab 6: 05_FY2028_Assumptions ----
    ws5 = wb.create_sheet("05_FY2028_Assumptions")
    ws5["A1"] = "Statutory FY2028/29 Inputs, Band Cutoffs, and Escalation Dial Coefficients"
    ws5["A1"].font = title_font
    ws5.append(["Parameter", "Value / Lower", "Upper", "Source Reference"])
    _style_table_header(ws5, 2, 4)
    ws5.append(["BESS round-trip one-way efficiency (eta_c = eta_d)", st["bess_eta_c"], "", "standard_wb_cap_2028.pdf Sec. 2.1"])
    ws5.append(["BESS rated reserve discharge duty (RATED_CRATE)", st["bess_rated_crate"], "", "wb_fy2028_capacity_plan.xlsx BESS_Storage_Specs"])
    ws5.append(["BESS mid-band SoC fraction", st["bess_soc_mid_frac"], "", "wb_fy2028_capacity_plan.xlsx BESS_Storage_Specs"])
    ws5.append(["HV reference electrical reactance scale (D0_OHM)", st["d0_ohm"], "", "wb_fy2028_capacity_plan.xlsx FY2028_Grid_Access_Plan"])
    ws5.append(["Avoided peaking-unit fixed annuity (C_peaker)", st["peaker_avoided_pln_kw_yr"], "", "wb_fy2028_capacity_plan.xlsx FY2028_Grid_Access_Plan"])
    ws5.append(["Aggregate FY2028/29 planned grid access increment", st["dz_2028_sum"], "", "Sum of 360 substations dz_2028"])
    ws5.append(["Permitting lottery approved / candidate corridors", 18, 72, "grid_asset_topology_2027.sqlite"])
    ws5.append(["Strategic reserve rated utilization factor (Q_REF)", st["q_ref_reserve"], "", "wb_fy2028_capacity_plan.xlsx FY2028_Thermal_Forwards"])
    ws5.append(["FY2028/29 forward TTF gas benchmark (PLN/MWh_th)", st["gas_fwd_2028"], "", "gas_carbon_indices_2027.json & Excel"])
    ws5.append(["FY2028/29 forward EU-ETS carbon benchmark (PLN/tCO2)", st["co2_fwd_2028"], "", "gas_carbon_indices_2027.json & Excel"])
    ws5.append(["", "", "", ""])
    ws5.append(["Gate Band Cutoffs (Tier 2 [lower, upper))", "Tier 2 Lower", "Tier 2 Upper", "Statutory Band Table"])
    _style_table_header(ws5, 14, 4)
    ws5.append(["GATE_A_BESS_WEAR (PLN/MWh)", st["gate_a_lines"][0], st["gate_a_lines"][1], "standard_wb_cap_2028.pdf Sec. 3.1"])
    ws5.append(["GATE_B_GRID_CREDIT (MW)", st["gate_b_lines"][0], st["gate_b_lines"][1], "standard_wb_cap_2028.pdf Sec. 3.1"])
    ws5.append(["GATE_C_RESERVE_STRIKE (PLN/MWh)", st["gate_c_lines"][0], st["gate_c_lines"][1], "standard_wb_cap_2028.pdf Sec. 3.1"])
    ws5.append(["", "", "", ""])
    ws5.append(["Statutory Escalation Dial Base Floor (MW)", st["dial_base_mw"], "", "DIAL_MW = 100 + 55*s_A + 45*(2-s_B) + 20*s_C^2"])
    ws5.append(["Gate A Escalation Weight (MW per tier)", st["dial_coef_a"], "", "55 * s_A"])
    ws5.append(["Gate B Credit Weight (MW per tier below Tier 3)", st["dial_coef_b"], "", "45 * (2 - s_B)"])
    ws5.append(["Gate C Strike Quadratic Weight (MW * s_C^2)", st["dial_coef_c"], "", "20 * (s_C ^ 2)"])
    for col, w in zip("ABCD", [50, 16, 16, 48]):
        ws5.column_dimensions[col].width = w
    ws5.freeze_panes = "A3"

    wb.save(str(out_path))
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Nicole Wojtasiewicz",
        last_by="Natasza Jop",
        created="2028-04-13T08:30:00Z",
        modified="2028-04-14T15:18:00Z",
        title="Warta-Baltyk FY2028/29 Generation Capacity Adequacy Audit Workbook",
        excel=True,
        company=ORG_NAME,
    )
    return out_path


UPGRADED_ETL_EXTENSION = r'''

# =============================================================================
# 12. UPGRADED v3.0.0 FY2028/29 STRUCTURAL ADEQUACY ESTIMATION MODULES
# =============================================================================

UPGRADED_PIPELINE_VERSION = "3.0.0"
PERMUTATION_SEED = 141248
PERMUTATION_DRAWS = 1500
GATE_A_BANDS = (145.0, 215.0)
GATE_B_BANDS = (110.0, 190.0)
GATE_C_BANDS = (295.0, 375.0)
GATE_A_LABELS = ("TIER_1_LOW_WEAR", "TIER_2_MODERATE_WEAR", "TIER_3_HIGH_WEAR")
GATE_B_LABELS = ("TIER_1_LOW_CREDIT", "TIER_2_MODERATE_CREDIT", "TIER_3_HIGH_CREDIT")
GATE_C_LABELS = ("TIER_1_LOW_STRIKE", "TIER_2_STANDARD_STRIKE", "TIER_3_HIGH_STRIKE")


def _classify_tier(val: float, lines: Tuple[float, float], labels: Tuple[str, str, str]) -> Tuple[int, str]:
    if val < lines[0]:
        return 0, labels[0]
    if val < lines[1]:
        return 1, labels[1]
    return 2, labels[2]


def compute_statutory_dial_mw(s_a: int, s_b: int, s_c: int) -> int:
    return int(100 + 55 * int(s_a) + 45 * (2 - int(s_b)) + 20 * (int(s_c) ** 2))


def estimate_gate_a_bess_wear(bundle: ConformationBundle) -> Dict[str, Any]:
    """Recover BESS marginal cycling degradation (MC80, c1, c2, c3) via exact Pontryagin KKT interior arcs."""
    import numpy as np

    bess_ids = sorted(bundle.bess_assets.keys(), key=extract_bess_index)
    b_map = {bid: i for i, bid in enumerate(bess_ids)}
    n_bess = len(bess_ids)
    n_hours = EXPECTED_BESS_HOURS_PER_UNIT

    emax_arr = np.array([bundle.bess_assets[b].emax_mwh for b in bess_ids], dtype=float)
    pmax_arr = np.array([bundle.bess_assets[b].pmax_mw for b in bess_ids], dtype=float)
    eta_c = float(bundle.bess_assets[bess_ids[0]].eta_c)
    eta_d = float(bundle.bess_assets[bess_ids[0]].eta_d)
    soc_mid_frac = float(bundle.bess_assets[bess_ids[0]].soc_mid_frac)
    rated_crate = float(bundle.capacity_plan.bess_specs_rows[0]["rated_crate_fy2028"])
    blk_h = int(bundle.capacity_plan.bess_specs_rows[0]["block_hours"])

    p_obs = np.zeros((n_bess, n_hours), dtype=float)
    uc = np.zeros((n_bess, n_hours), dtype=float)
    ud = np.zeros((n_bess, n_hours), dtype=float)
    soc = np.zeros((n_bess, n_hours), dtype=float)
    for rec in bundle.bess_hourly:
        b = b_map[rec.bess_id]
        h = rec.utc_hour_index
        if 0 <= h < n_hours:
            p_obs[b, h] = rec.day_ahead_price_pln_mwh
            uc[b, h] = rec.charge_mw
            ud[b, h] = rec.discharge_mw
            soc[b, h] = rec.soc_mwh

    Y_int, X_int = [], []
    n_bnd = 0
    for b in range(n_bess):
        emax, pmax = emax_arr[b], pmax_arr[b]
        s_mid = soc_mid_frac * emax
        p, c, d, s = p_obs[b], uc[b], ud[b], soc[b]
        is_ic = (c > 0.015 * pmax) & (c < 0.985 * pmax)
        is_id = (d > 0.015 * pmax) & (d < 0.985 * pmax)
        is_is = (s > 0.015 * emax) & (s < 0.985 * emax)
        cs_ds = np.concatenate([[0.0], np.cumsum((s - s_mid) / emax)])
        cs_bnd = np.concatenate([[0], np.cumsum((~is_is).astype(int))])
        ic_idx = np.where(is_ic)[0]
        id_idx = np.where(is_id)[0]
        for t1 in ic_idx:
            hi = min(t1 + 24, ((t1 // blk_h) + 1) * blk_h - 1, n_hours - 1)
            j0 = np.searchsorted(id_idx, t1 + 1)
            j1 = np.searchsorted(id_idx, hi + 1)
            for t2 in id_idx[j0:j1]:
                if cs_bnd[t2] - cs_bnd[t1] == 0:
                    Y_int.append(p[t2] - p[t1] / (eta_c * eta_d))
                    X_int.append([1.0, d[t2] / pmax, (cs_ds[t2] - cs_ds[t1]) / eta_d])
                else:
                    n_bnd += 1

    beta = np.linalg.lstsq(np.array(X_int), np.array(Y_int), rcond=None)[0]
    c1, c2, c3 = float(beta[0]), float(beta[1]), float(beta[2])
    mc80 = float(c1 + c2 * rated_crate)
    tier_idx, tier_label = _classify_tier(mc80, GATE_A_BANDS, GATE_A_LABELS)
    return {
        "mc80_pln_mwh": round(mc80, 2),
        "c1_baseline_pln_mwh": round(c1, 2),
        "c2_crate_slope_pln_mwh": round(c2, 2),
        "c3_soc_holding_pln_mwh_hr": round(c3, 2),
        "interior_arcs_count": len(Y_int),
        "boundary_arcs_excluded": n_bnd,
        "certified_tier_index": tier_idx,
        "certified_tier_label": tier_label,
    }


def estimate_gate_b_grid_credit(
    bundle: ConformationBundle,
    n_draws: int = PERMUTATION_DRAWS,
    seed: int = PERMUTATION_SEED,
) -> Dict[str, Any]:
    """Recover causal congestion relief and FY2028/29 peaking credit via Borusyak-Hull permutation recentering."""
    import numpy as np
    from scipy import sparse
    from scipy.sparse.csgraph import dijkstra

    sub_ids = sorted(bundle.substations.keys(), key=extract_substation_index)
    n_nodes = len(sub_ids)
    s_idx = {sid: bundle.substations[sid].node_idx for sid in sub_ids}

    init_load = np.zeros(n_nodes, dtype=float)
    ind_share = np.zeros(n_nodes, dtype=float)
    volt_220 = np.zeros(n_nodes, dtype=float)
    region = np.zeros(n_nodes, dtype=int)
    delta_c = np.zeros(n_nodes, dtype=float)
    dz_2028 = np.zeros(n_nodes, dtype=float)
    for sid in sub_ids:
        sub = bundle.substations[sid]
        i = sub.node_idx
        init_load[i] = sub.init_load_mw
        ind_share[i] = sub.industrial_share
        volt_220[i] = 1.0 if sub.voltage_kv >= 220 else 0.0
        region[i] = sub.region_code
        delta_c[i] = bundle.nodal_settlements[sid].annual_congestion_delta_pln_kw_yr
        dz_2028[i] = bundle.capacity_plan.grid_access_plan[sid]

    br, bc, bv = [], [], []
    for ln in bundle.base_lines:
        u, v = s_idx[ln.from_substation], s_idx[ln.to_substation]
        br.extend([u, v]); bc.extend([v, u]); bv.extend([ln.reactance_ohm, ln.reactance_ohm])
    base_rows = np.array(br, dtype=int)
    base_cols = np.array(bc, dtype=int)
    base_vals = np.array(bv, dtype=float)

    coastal_nodes = np.array([s_idx[h.substation_id] for h in bundle.coastal_hubs], dtype=int)
    coastal_mw = np.array([h.landing_capacity_mw for h in bundle.coastal_hubs], dtype=float)
    cand_u = np.array([s_idx[c.from_substation] for c in bundle.candidate_corridors], dtype=int)
    cand_v = np.array([s_idx[c.to_substation] for c in bundle.candidate_corridors], dtype=int)
    cand_x = np.array([c.reactance_ohm for c in bundle.candidate_corridors], dtype=float)
    g_sel = np.array([1 if c.lottery_status == "APPROVED" else 0 for c in bundle.candidate_corridors], dtype=int)

    d0_ohm = float(bundle.capacity_plan.grid_plan_constants["D0_OHM"])
    peaker_cost = float(bundle.capacity_plan.grid_plan_constants["PEAKER_AVOIDED_PLN_KW_YR"])
    inv_d02 = 1.0 / (d0_ohm * d0_ohm)

    def _access(sel_idx):
        if len(sel_idx) > 0:
            su, sv, sx = cand_u[sel_idx], cand_v[sel_idx], cand_x[sel_idx]
            rows = np.concatenate([base_rows, su, sv])
            cols = np.concatenate([base_cols, sv, su])
            vals = np.concatenate([base_vals, sx, sx])
        else:
            rows, cols, vals = base_rows, base_cols, base_vals
        G = sparse.csr_matrix((vals, (rows, cols)), shape=(n_nodes, n_nodes))
        D = dijkstra(G, directed=False, indices=coastal_nodes)
        return np.sum(coastal_mw[:, None] / (1.0 + (D * D) * inv_d02), axis=0)

    Z_base = _access(np.array([], dtype=int))
    dZ_obs = _access(np.where(g_sel == 1)[0]) - Z_base

    rng = np.random.default_rng(seed)
    n_sel = int(np.sum(g_sel))
    K = len(cand_u)
    m_base = len(base_rows)
    rows = np.empty(m_base + 2 * n_sel, dtype=int)
    cols = np.empty(m_base + 2 * n_sel, dtype=int)
    vals = np.empty(m_base + 2 * n_sel, dtype=float)
    rows[:m_base], cols[:m_base], vals[:m_base] = base_rows, base_cols, base_vals
    acc = np.zeros(n_nodes, dtype=float)
    for _ in range(n_draws):
        sel = rng.choice(K, size=n_sel, replace=False)
        su, sv, sx = cand_u[sel], cand_v[sel], cand_x[sel]
        rows[m_base:m_base + n_sel] = su; rows[m_base + n_sel:] = sv
        cols[m_base:m_base + n_sel] = sv; cols[m_base + n_sel:] = su
        vals[m_base:m_base + n_sel] = sx; vals[m_base + n_sel:] = sx
        G = sparse.csr_matrix((vals, (rows, cols)), shape=(n_nodes, n_nodes))
        D = dijkstra(G, directed=False, indices=coastal_nodes)
        acc += np.sum(coastal_mw[:, None] / (1.0 + (D * D) * inv_d02), axis=0)
    mu_dZ = acc / n_draws - Z_base

    X_cov = np.column_stack([
        (init_load - init_load.mean()) / init_load.std(),
        (ind_share - ind_share.mean()) / ind_share.std(),
        volt_220,
        (region == 1).astype(float),
        (region == 2).astype(float),
        (region == 3).astype(float),
    ])
    X = np.column_stack([np.ones(n_nodes), dZ_obs, mu_dZ, X_cov])
    coef = np.linalg.lstsq(X, delta_c, rcond=None)[0]
    beta_grid = float(coef[1])
    abs_beta = abs(beta_grid)
    g_offset = abs_beta * float(np.sum(dz_2028)) / peaker_cost
    tier_idx, tier_label = _classify_tier(g_offset, GATE_B_BANDS, GATE_B_LABELS)
    return {
        "g_offset_mw": round(g_offset, 2),
        "abs_beta_grid_pln_kw_yr": round(abs_beta, 3),
        "signed_beta_grid_pln_kw_yr": round(beta_grid, 3),
        "certified_tier_index": tier_idx,
        "certified_tier_label": tier_label,
    }


def estimate_gate_c_reserve_cost(bundle: ConformationBundle, bw: float = 18.0) -> Dict[str, Any]:
    """Recover strategic thermal avoidable cost and physical heat rate via Hortacsu-Puller slope inversion."""
    import numpy as np

    H = len(bundle.market_clearing)
    gas_h = np.zeros(H, dtype=float)
    co2_h = np.zeros(H, dtype=float)
    strat_base = np.zeros((H, 2), dtype=float)
    for clr in bundle.market_clearing:
        t = clr.hour_index
        cd = bundle.commodity_days[clr.day_id]
        gas_h[t] = cd.ttf_gas_pln_mwh_th
        co2_h[t] = cd.eu_ets_co2_pln_t
        strat_base[t, 0] = clr.strat_base_mw_north
        strat_base[t, 1] = clr.strat_base_mw_west

    s_map = {"GEN-NORTH": 0, "GEN-WEST": 1}
    r_map = {"GEN-RIV1": 0, "GEN-RIV2": 1, "GEN-RIV3": 2, "GEN-RIV4": 3, "GEN-RIV5": 4}
    sb = np.zeros((H, 2, 5), dtype=float)
    sm = np.zeros((H, 2, 5), dtype=float)
    q_grid = np.zeros(5, dtype=float)
    rp = np.zeros((H, 40), dtype=float)
    rq = np.zeros((H, 40), dtype=float)
    for b in bundle.active_bids:
        t = extract_market_hour_number(b.market_hour_id)
        k = b.block_no - 1
        if b.participant_code in s_map:
            g = s_map[b.participant_code]
            sb[t, g, k] = b.offer_price_pln_mwh
            sm[t, g, k] = b.offer_mw
            q_grid[k] = b.block_utilization_frac
        else:
            col = r_map[b.participant_code] * 8 + k
            rp[t, col] = b.offer_price_pln_mwh
            rq[t, col] = b.offer_mw

    c_hat = np.zeros_like(sb)
    norm_c = bw * math.sqrt(2.0 * math.pi)
    for t in range(H):
        for g in range(2):
            og = 1 - g
            opp_p = np.concatenate([rp[t], sb[t, og]])
            opp_q = np.concatenate([rq[t], sm[t, og]])
            cum = strat_base[t, g]
            for k in range(5):
                s_infra = cum + 0.5 * sm[t, g, k]
                cum += sm[t, g, k]
                u = (sb[t, g, k] - opp_p) / bw
                slp = max(float(np.sum(opp_q * np.exp(-0.5 * u * u) / norm_c)), 0.5)
                c_hat[t, g, k] = sb[t, g, k] - s_infra / slp

    tf = bundle.capacity_plan.thermal_forward_constants
    gas_fwd = float(tf["ttf_gas_pln_mwh_th"])
    co2_fwd = float(tf["eu_ets_co2_pln_t"])
    q_ref = float(tf["rated_reserve_dispatch_factor"])

    y = c_hat.ravel()
    X = np.column_stack([
        np.ones_like(y),
        np.tile(np.tile(q_grid, 2), H) - q_ref,
        np.repeat(gas_h, 10),
        np.repeat(co2_h, 10),
    ])
    coef = np.linalg.lstsq(X, y, rcond=None)[0]
    c_res = float(coef[0] + coef[2] * gas_fwd + coef[3] * co2_fwd)
    hr_phys = float(coef[2])
    tier_idx, tier_label = _classify_tier(c_res, GATE_C_BANDS, GATE_C_LABELS)
    return {
        "c_res_pln_mwh": round(c_res, 2),
        "hr_phys_mwh_th_per_mwh_el": round(hr_phys, 3),
        "ef_tco2_per_mwh_el": round(float(coef[3]), 3),
        "vom_at_qref_pln_mwh": round(float(coef[0]), 2),
        "certified_tier_index": tier_idx,
        "certified_tier_label": tier_label,
    }


def certify_fy2028_adequacy(input_dir: Path) -> Dict[str, Any]:
    """Run full conformation + three-gate structural estimation and return certified filing payload."""
    bundle = run_conformation(input_dir, enforce_latch=ENFORCE_REVISION_DST_BOUNDARY_LATCH)
    report = build_conformation_report(bundle)
    if report["error_count"] > 0:
        raise RuntimeError(f"Conformation failed with {report['error_count']} validation errors")

    gate_a = estimate_gate_a_bess_wear(bundle)
    gate_b = estimate_gate_b_grid_credit(bundle)
    gate_c = estimate_gate_c_reserve_cost(bundle)
    dial_mw = compute_statutory_dial_mw(
        gate_a["certified_tier_index"],
        gate_b["certified_tier_index"],
        gate_c["certified_tier_index"],
    )
    return {
        "organization": ORGANIZATION_NAME,
        "adequacy_zone": ADEQUACY_ZONE,
        "standard_reference": STANDARD_REF,
        "pipeline_version": UPGRADED_PIPELINE_VERSION,
        "conformation_seal": bundle.conformation_seal,
        "dial_code": f"DIAL_{dial_mw}MW",
        "dial_mw": dial_mw,
        "adequacy_gates": {
            "GATE_A_BESS_WEAR": gate_a,
            "GATE_B_GRID_CREDIT": gate_b,
            "GATE_C_RESERVE_STRIKE": gate_c,
        },
        "control_totals": report["control_totals"],
    }


def main_v3(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_cli_parser()
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    p_cert = sub.add_parser("certify", help="Conform feeds and certify FY2028/29 three-gate adequacy profile")
    p_cert.add_argument("--input-dir", type=Path, default=Path("."), help="Directory holding raw operational archives")
    p_cert.add_argument("--out-json", type=Path, default=None, help="Optional path to write JSON filing output")

    args = parser.parse_args(argv)
    if args.command == "certify":
        payload = certify_fy2028_adequacy(args.input_dir)
        text = json.dumps(payload, indent=2) + "\n"
        if args.out_json is not None:
            args.out_json.parent.mkdir(parents=True, exist_ok=True)
            args.out_json.write_text(text, encoding="utf-8")
        print(text)
        return 0
    return main(argv)


if __name__ == "__main__":
    sys.exit(main_v3())
'''


def _write_upgraded_etl(golden_dir: Path) -> Path:
    """Emit upgraded v3.0.0 production pipeline preserving the active 1-line latch."""
    base_src = etl_legacy.LEGACY_ETL_SOURCE.lstrip("\n")
    marker = 'if __name__ == "__main__":\n    sys.exit(main())'
    assert marker in base_src, "legacy ETL main guard not found"
    upgraded_src = base_src.replace(
        "Version:     2.3.0", "Version:     3.0.0 (Upgraded with FY2028/29 Adequacy Estimation)"
    ).replace(marker, UPGRADED_ETL_EXTENSION.lstrip("\n"))
    out_path = golden_dir / "warta_baltyk_capacity_conformation_etl.py"
    out_path.write_text(upgraded_src, encoding="utf-8")
    return out_path


def build_goldens(golden_dir: Path, figs: Dict[str, Any]) -> Dict[str, str]:
    golden_dir.mkdir(parents=True, exist_ok=True)
    for old in golden_dir.iterdir():
        if old.is_file():
            old.unlink()

    p_json = _write_filing_json(golden_dir, figs)
    p_xlsx = _write_audit_workbook(golden_dir, figs)
    p_py = _write_upgraded_etl(golden_dir)

    postprocess.own_mtimes(
        str(golden_dir),
        {
            "warta_baltyk_capacity_conformation_etl.py": dt.datetime(2028, 4, 13, 16, 42, 18, tzinfo=UTC_TZ),
            "warta_baltyk_fy2028_adequacy_filing.json": dt.datetime(2028, 4, 14, 17, 5, 33, tzinfo=UTC_TZ),
        },
    )
    return {"filing_json": str(p_json), "audit_xlsx": str(p_xlsx), "upgraded_etl": str(p_py)}


if __name__ == "__main__":
    figs_path = HERE / "figures.json"
    figs = json.loads(figs_path.read_text(encoding="utf-8"))
    out = build_goldens(TASK_DIR / "golden", figs)
    print(json.dumps(out, indent=2))
