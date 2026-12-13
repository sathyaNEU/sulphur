#!/usr/bin/env python3
"""Run the shipped staging ETL on target/, recompute all Step 1-3 & tier figures,
and emit generator/figures.json and generator/effort.json for ag_task13 v2.
"""
import csv
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
sys.path.insert(0, HERE)

import core  # noqa: E402


def run_shipped_etl(target_dir: str, staged_dir: str) -> dict:
    etl_path = os.path.join(target_dir, "bow_valley_scada_historian_etl.py")
    cmd = [
        sys.executable,
        etl_path,
        "--input-dir",
        target_dir,
        "--output-dir",
        staged_dir,
        "--verify-staging",
        "--checksum-manifest",
        "--profile-quality",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Shipped ETL failed (rc={res.returncode}):\n{res.stdout}\n{res.stderr}")
    with open(os.path.join(staged_dir, "staging_pipeline_health.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_world_from_bundle(target_dir: str, staged_dir: str) -> dict:
    """Reconstruct exact analysis tables strictly from staged CSVs + 2028 target planning files."""
    # 1) Staged commissioning tests
    s1_rows = []
    with open(os.path.join(staged_dir, "staged_commissioning_tests.csv"), "r", encoding="utf-8", newline="") as fh:
        for idx, r in enumerate(csv.DictReader(fh)):
            pmu = None if r["pmu_audit_mw"] == "" else float(r["pmu_audit_mw"])
            s1_rows.append((
                r["bank_id"],
                r["module_id"],
                idx,
                float(r["nominal_mw"]),
                float(r["verified_mw"]),
                pmu,
            ))

    # 2) Staged historical AESO clearing (26,280 hrs)
    s2_hist_lists = {tr: {"load_z": [], "base": [], "rm": [], "spread": []} for tr in core.TRANCHES}
    with open(os.path.join(staged_dir, "staged_aeso_clearing.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            tr = r["wind_tranche"]
            s2_hist_lists[tr]["load_z"].append(float(r["load_index_z"]))
            s2_hist_lists[tr]["base"].append(float(r["base_pool_cad_mwh"]))
            s2_hist_lists[tr]["rm"].append(float(r["reserve_margin_mw"]))
            s2_hist_lists[tr]["spread"].append(float(r["ffr_spread_cad_mwh"]))
    s2_hist = {
        tr: {k: np.array(v, dtype=float) for k, v in d.items()}
        for tr, d in s2_hist_lists.items()
    }

    # 3) Clean 2028 AESO outlook (8,760 hrs directly from target/)
    s2_plan_lists = {tr: {"load_z": [], "base": [], "rm": []} for tr in core.TRANCHES}
    with open(os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            tr = r["wind_tranche"]
            s2_plan_lists[tr]["load_z"].append(float(r["load_index_z"]))
            s2_plan_lists[tr]["base"].append(float(r["base_pool_cad_mwh"]))
            s2_plan_lists[tr]["rm"].append(float(r["reserve_margin_mw"]))
    s2_plan = {
        tr: {k: np.array(v, dtype=float) for k, v in d.items()}
        for tr, d in s2_plan_lists.items()
    }

    # 4) Staged Process Historian pressure (26,280 hrs)
    n_hrs = 26280
    diff_p = np.zeros(n_hrs, dtype=float)
    grid_thd = np.zeros(n_hrs, dtype=float)
    amb_temp = np.zeros(n_hrs, dtype=float)
    seen_hrs = 0
    with open(os.path.join(staged_dir, "staged_historian_pressure.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            diff_p[hi] = float(r["stack_diff_pressure_bar"])
            grid_thd[hi] = float(r["grid_thd_pct"])
            amb_temp[hi] = float(r["ambient_temp_c"])
            seen_hrs += 1
    assert seen_hrs == n_hrs, f"Expected {n_hrs} historian rows, got {seen_hrs}"

    # 5) Staged DCS trips joined to Process Historian pressure on hour_index
    trip_events = []
    with open(os.path.join(staged_dir, "staged_dcs_trips.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            trip_events.append((
                hi,
                float(r["curtailment_mwh"]),
                float(r["duration_min"]),
                float(r["grid_thd_pct"]),
                float(r["ambient_temp_c"]),
                float(diff_p[hi]),
            ))

    # 6) Read 2028 dispatch envelope and module inventory from target XLSX
    wb = openpyxl.load_workbook(os.path.join(target_dir, "plant_dispatch_envelope_2028.xlsx"), data_only=False)
    ws_env = wb["Dispatch_Envelope_2028"]
    w_high_p_xlsx = {}
    tier_mw_xlsx = {}
    for row in ws_env.iter_rows(min_row=2, values_only=True):
        if row[0] in core.TIERS:
            tier_mw_xlsx[row[0]] = float(row[1])
            w_high_p_xlsx[row[0]] = float(row[2])
    assert w_high_p_xlsx == core.W_HIGH_P, f"XLSX W_HIGH_P mismatch: {w_high_p_xlsx}"
    assert tier_mw_xlsx == core.TIER_MW, f"XLSX TIER_MW mismatch: {tier_mw_xlsx}"

    ws_mod = wb["Module_Inventory"]
    mod_count = sum(1 for row in ws_mod.iter_rows(min_row=2, max_row=25, values_only=True) if row[0])
    assert mod_count == 24, f"Expected 24 modules in Module_Inventory, got {mod_count}"

    return {
        "s1_rows": s1_rows,
        "s2_hist": s2_hist,
        "s2_plan": s2_plan,
        "s3_hours": {"diff_p": diff_p, "grid_thd": grid_thd, "amb_temp": amb_temp, "n_hrs": n_hrs},
        "s3_events": trip_events,
    }


def analyze_bundle(target_dir: str = TARGET_DIR) -> dict:
    with tempfile.TemporaryDirectory() as td:
        health = run_shipped_etl(target_dir, td)
        world = load_world_from_bundle(target_dir, td)

    # Fit golden, hurried, rigorous, one_fact, over and all variants strictly on staged bundle data
    s1_g = core.fit_step1(world, "golden")
    s1_h = core.fit_step1(world, "hurried")
    s1_r = core.fit_step1(world, "rigorous")
    s1_1 = core.fit_step1(world, "one_fact")
    s1_o = core.fit_step1(world, "over")

    s2_g = core.fit_step2(world, "golden")
    s2_h = core.fit_step2(world, "hurried")
    s2_r = core.fit_step2(world, "rigorous")
    s2_1 = core.fit_step2(world, "one_fact")
    s2_o = core.fit_step2(world, "over")

    s3_g = core.fit_step3(world, "golden")
    s3_h = core.fit_step3(world, "hurried")
    s3_r = core.fit_step3(world, "rigorous")
    s3_1 = core.fit_step3(world, "one_fact")
    s3_o = core.fit_step3(world, "over")

    diag = core.compute_diagnostics(world)

    s1_vmodes = ["golden", "v_fwd_row", "v_fwd_int", "v_mod_int", "v_median_mod", "v_eiv_deming", "v_trim_10"]
    s2_vmodes = ["golden", "v_per_tranche_add", "v_excess_over_base", "v_huber_add", "v_quad_below", "v_bin_10mw"]
    s3_vmodes = ["golden", "v_tight_safe_135", "v_high_190", "v_high_175", "v_dur_mixture", "v_trimmed_sev"]

    s1_vars = {m: core.fit_step1(world, m) for m in s1_vmodes}
    s2_vars = {m: core.fit_step2(world, m) for m in s2_vmodes}
    s3_vars = {m: core.fit_step3(world, m) for m in s3_vmodes}

    # Recompute exact bands using same formula as core.py
    def make_band(val_g, fam_vals):
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        hw = max(0.035 * abs(val_g), 1.25 * max(val_g - lo, hi - val_g))
        return [round(val_g - hw, 4), round(val_g + hw, 4)]

    bands = {
        "S1_BankA_MW": make_band(s1_g["Bank_A"], [v["Bank_A"] for v in s1_vars.values()]),
        "S1_BankB_MW": make_band(s1_g["Bank_B"], [v["Bank_B"] for v in s1_vars.values()]),
        "S1_Ceff_MW": make_band(s1_g["c_eff"], [v["c_eff"] for v in s1_vars.values()]),
        "S2_LowWind_CAD": make_band(s2_g["Low_Wind"], [v["Low_Wind"] for v in s2_vars.values()]),
        "S2_ModWind_CAD": make_band(s2_g["Moderate_Wind"], [v["Moderate_Wind"] for v in s2_vars.values()]),
        "S2_Rnet_kMWyr": make_band(s2_g["r_net"], [v["r_net"] for v in s2_vars.values()]),
        "S3_LamG_per1k": make_band(s3_g["lam_g"], [v["lam_g"] for v in s3_vars.values()]),
        "S3_LamP_per1k": make_band(s3_g["lam_p"], [v["lam_p"] for v in s3_vars.values()]),
        "S3_Etrip120_MWh": make_band(s3_g["e_trip_120"], [v["e_trip_120"] for v in s3_vars.values()]),
    }

    def val_from(a, b, c):
        return core.evaluate_tiers(a["c_eff"], b["r_net"], c["lam_g"], c["d_g"], c["lam_p"], c["d_p"])

    # Detailed breakdown for every tier under golden estimates
    tier_details = {}
    for t in core.TIERS:
        k = core.TIER_MW[t]
        gross_m = k * s2_g["r_net"] / 1000.0
        exp_short_mw = core.expected_cap_shortfall_mw(k, s1_g["c_eff"])
        cap_short_mwh = core.N_CALLS_HR * exp_short_mw
        trip_mwh = 8.760 * (s3_g["lam_g"] * s3_g["d_g"] + core.W_HIGH_P[t] * s3_g["lam_p"] * s3_g["d_p"])
        cap_pen_m = core.P_PEN_M * cap_short_mwh
        trip_pen_m = core.P_PEN_M * core.F_COINC * trip_mwh
        tot_pen_m = cap_pen_m + trip_pen_m
        net_m = gross_m - tot_pen_m
        tier_details[t] = {
            "commitment_mw": k,
            "w_high_p": core.W_HIGH_P[t],
            "gross_revenue_cad_m": round(gross_m, 4),
            "expected_shortfall_mw": round(exp_short_mw, 4),
            "expected_shortfall_mwh": round(cap_short_mwh, 2),
            "expected_trip_curtailment_mwh": round(trip_mwh, 2),
            "shortfall_penalty_cad_m": round(cap_pen_m, 4),
            "trip_penalty_cad_m": round(trip_pen_m, 4),
            "total_penalty_cad_m": round(tot_pen_m, 4),
            "net_value_cad_m": round(net_m, 4),
        }

    g_tiers = val_from(s1_g, s2_g, s3_g)
    best_tier = max(core.TIERS, key=lambda t: g_tiers[t])

    # Cross-check exact match with core.build_spec(core.SEED)
    _, _, _, core_info = core.build_spec(core.SEED)
    assert abs(s1_g["c_eff"] - core_info["s1"][0]["c_eff"]) < 1e-3, "Step 1 bundle vs core mismatch!"
    assert abs(s2_g["r_net"] - core_info["s2"][0]["r_net"]) < 1e-2, "Step 2 bundle vs core mismatch!"
    assert abs(s3_g["e_trip_120"] - core_info["s3"][0]["e_trip_120"]) < 1.0, "Step 3 bundle vs core mismatch!"
    assert best_tier == core_info["g_best"] == "T100", f"Optimal tier mismatch: {best_tier}"

    # Alternative routes / lattice evaluations
    routes = {
        "golden": {"tiers": {t: round(v, 4) for t, v in g_tiers.items()}, "call": best_tier},
        "hurried": {"tiers": {t: round(v, 4) for t, v in val_from(s1_h, s2_h, s3_h).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_h, s2_h, s3_h)[t])},
        "rigorous": {"tiers": {t: round(v, 4) for t, v in val_from(s1_r, s2_r, s3_r).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_r, s2_r, s3_r)[t])},
        "drop_s1": {"tiers": {t: round(v, 4) for t, v in val_from(s1_h, s2_g, s3_g).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_h, s2_g, s3_g)[t])},
        "drop_s2": {"tiers": {t: round(v, 4) for t, v in val_from(s1_g, s2_h, s3_g).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_g, s2_h, s3_g)[t])},
        "drop_s3": {"tiers": {t: round(v, 4) for t, v in val_from(s1_g, s2_g, s3_h).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_g, s2_g, s3_h)[t])},
        "fix_s1_only": {"tiers": {t: round(v, 4) for t, v in val_from(s1_g, s2_h, s3_h).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_g, s2_h, s3_h)[t])},
        "fix_s2_only": {"tiers": {t: round(v, 4) for t, v in val_from(s1_h, s2_g, s3_h).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_h, s2_g, s3_h)[t])},
        "fix_s3_only": {"tiers": {t: round(v, 4) for t, v in val_from(s1_h, s2_h, s3_g).items()}, "call": max(core.TIERS, key=lambda t: val_from(s1_h, s2_h, s3_g)[t])},
    }

    # Step 2 pooled additive regression parameters for transparent reporting
    all_base = np.concatenate([world["s2_hist"][tr]["base"] for tr in core.TRANCHES])
    all_rm = np.concatenate([world["s2_hist"][tr]["rm"] for tr in core.TRANCHES])
    all_sp = np.concatenate([world["s2_hist"][tr]["spread"] for tr in core.TRANCHES])
    all_cross = (all_rm < core.CROSSING_RM_MW).astype(float)
    all_below = np.maximum(0.0, core.CROSSING_RM_MW - all_rm)
    tr_dummies = np.column_stack([
        np.concatenate([np.ones(len(world["s2_hist"][t]["base"])) if t == tr else np.zeros(len(world["s2_hist"][t]["base"])) for t in core.TRANCHES])
        for tr in core.TRANCHES
    ])
    X2 = np.column_stack([tr_dummies, all_base, all_cross, all_below])
    beta2 = np.linalg.lstsq(X2, all_sp, rcond=None)[0]

    # Step 3 historical hour breakdown (clean 2-regime break at 1.80 bar)
    dp = world["s3_hours"]["diff_p"]
    n_safe = int(np.sum(dp < core.PRESSURE_PURGE_BAR))
    n_high = int(np.sum(dp >= core.PRESSURE_PURGE_BAR))
    ev_safe = [e for e in world["s3_events"] if e[5] < core.PRESSURE_PURGE_BAR]
    ev_high = [e for e in world["s3_events"] if e[5] >= core.PRESSURE_PURGE_BAR]
    n_trips_staged = health["stage_metrics"]["dcs_trips"]["staged_rows_written"]
    raw_comm_kw = health["schema_audits"]["commissioning"]["kw_unit_rows"]
    raw_trips_total = health["stage_metrics"]["dcs_trips"]["raw_rows_read"]
    raw_comm_total = health["stage_metrics"]["commissioning"]["raw_rows_read"]
    raw_aeso_total = health["stage_metrics"]["aeso_clearing"]["raw_rows_read"]
    raw_hist_total = health["stage_metrics"]["historian_pressure"]["raw_rows_read"]
    retained_kw_count = sum(
        1
        for r in csv.DictReader(open(os.path.join(target_dir, "commissioning_ramp_tests_2025_2027.csv"), encoding="utf-8"))
        if r["test_status"] == "VALID" and r["reading_unit"].strip().upper() == "KW"
    )

    # Assemble figures.json (covers EVERY number used in submission.md and golden files!)
    figures = {
        "task": "ag_task13",
        "seed": core.SEED,
        "recommended_tier": best_tier,
        "recommended_mw": int(core.TIER_MW[best_tier]),
        "rejected_tiers_mw": [40, 60, 80, 120, 140],
        # Exact keys referenced by effort.json
        "R1_staged_rows": {
            "commissioning": health["stage_metrics"]["commissioning"]["staged_rows_written"],
            "aeso_clearing": health["stage_metrics"]["aeso_clearing"]["staged_rows_written"],
            "dcs_trips": n_trips_staged,
            "historian_pressure": health["stage_metrics"]["historian_pressure"]["staged_rows_written"],
        },
        "R2_ramp_headroom_mw": {
            "Bank_A": round(s1_g["Bank_A"], 2),
            "Bank_B": round(s1_g["Bank_B"], 2),
            "Facility_Ceff": round(s1_g["c_eff"], 2),
        },
        "R3_clearing_margin": {
            "Low_Wind_CAD_MWh": round(s2_g["Low_Wind"], 1),
            "Moderate_Wind_CAD_MWh": round(s2_g["Moderate_Wind"], 1),
            "R_net_CAD_k_MWyr": round(s2_g["r_net"], 1),
        },
        "R4_curtailment_risk": {
            "lam_G_per_1000hr": round(s3_g["lam_g"], 2),
            "lam_P_per_1000hr": round(s3_g["lam_p"], 2),
            "E_trip_120_MWh_yr": round(s3_g["e_trip_120"], 0),
        },
        "R5_recommended_tier": [best_tier],
        # Detailed step outputs
        "step1": {
            "Bank_A_mw": round(s1_g["Bank_A"], 2),
            "Bank_B_mw": round(s1_g["Bank_B"], 2),
            "Bank_C_mw": round(s1_g["Bank_C"], 2),
            "C_eff_mw": round(s1_g["c_eff"], 2),
            "nominal_per_module_mw": core.NOMINAL_MW_PER_MOD,
            "nominal_per_bank_mw": core.N_MOD_PER_BANK * core.NOMINAL_MW_PER_MOD,
            "nominal_facility_mw": 3 * core.N_MOD_PER_BANK * core.NOMINAL_MW_PER_MOD,
            "modules_per_bank": core.N_MOD_PER_BANK,
            "total_modules": 3 * core.N_MOD_PER_BANK,
            "tests_per_module": core.N_TESTS_PER_MOD,
            "pilot_dual_rows": 320,
            "k_hat": round(s1_g["k_hat"], 3),
            "b_rev_slope": round(s1_g["b_rev_slope"], 3),
            "inv_k_hat": round(1.0 / s1_g["k_hat"], 2),
            "pilot_reliability": round(diag["s1_pilot_reliability"], 2),
            "z_shift_a": round(diag["s1_z_shift_a"], 1),
            "z_shift_b": round(diag["s1_z_shift_b"], 1),
            "hurried_Bank_A_mw": round(s1_h["Bank_A"], 2),
            "hurried_Bank_B_mw": round(s1_h["Bank_B"], 2),
            "hurried_C_eff_mw": round(s1_h["c_eff"], 2),
            "rigorous_Bank_A_mw": round(s1_r["Bank_A"], 2),
            "rigorous_Bank_B_mw": round(s1_r["Bank_B"], 2),
            "rigorous_C_eff_mw": round(s1_r["c_eff"], 2),
            "one_fact_C_eff_mw": round(s1_1["c_eff"], 2),
            "variants_C_eff_mw": {k: round(v["c_eff"], 2) for k, v in s1_vars.items()},
            "bands": {
                "Bank_A_mw": [round(bands["S1_BankA_MW"][0], 2), round(bands["S1_BankA_MW"][1], 2)],
                "Bank_B_mw": [round(bands["S1_BankB_MW"][0], 2), round(bands["S1_BankB_MW"][1], 2)],
                "C_eff_mw": [round(bands["S1_Ceff_MW"][0], 2), round(bands["S1_Ceff_MW"][1], 2)],
                "C_eff_mw_1dp": [round(bands["S1_Ceff_MW"][0], 1), round(bands["S1_Ceff_MW"][1], 1)],
            },
        },
        "step2": {
            "Low_Wind_cad_mwh": round(s2_g["Low_Wind"], 1),
            "Moderate_Wind_cad_mwh": round(s2_g["Moderate_Wind"], 1),
            "High_Wind_cad_mwh": round(s2_g["High_Wind"], 1),
            "R_net_cad_k_mw_yr": round(s2_g["r_net"], 1),
            "R_net_cad_k_mw_yr_2dp": round(s2_g["r_net"], 2),
            "avg_2028_spread_cad_mwh": round(s2_g["r_net"] / (8.760 * core.SETTLE_SHARE), 2),
            "crossing_threshold_mw": core.CROSSING_RM_MW,
            "crossing_diag_lo_mw": core.CROSSING_RM_MW - 60.0,
            "est_jump_cad_mwh": round(float(beta2[4]), 2),
            "est_below_slope_cad_per_mw": round(float(beta2[5]), 3),
            "cad_jumps_q1_q4": [round(x, 2) for x in diag["s2_cad_jumps"]],
            "log_jumps_q1_q4": [round(x, 2) for x in diag["s2_log_jumps"]],
            "cad_q_spread": round(diag["s2_cad_q_spread"], 2),
            "log_q_ratio": round(diag["s2_log_q_ratio"], 2),
            "hurried_pooled_spread_cad_mwh": round(s2_h["Low_Wind"], 2),
            "hurried_R_net_cad_k_mw_yr": round(s2_h["r_net"], 2),
            "rigorous_Low_Wind_cad_mwh": round(s2_r["Low_Wind"], 1),
            "rigorous_Mod_Wind_cad_mwh": round(s2_r["Moderate_Wind"], 1),
            "rigorous_High_Wind_cad_mwh": round(s2_r["High_Wind"], 1),
            "rigorous_R_net_cad_k_mw_yr": round(s2_r["r_net"], 2),
            "one_fact_R_net_cad_k_mw_yr": round(s2_1["r_net"], 2),
            "variants_R_net": {k: round(v["r_net"], 1) for k, v in s2_vars.items()},
            "plan_2028_hours": core.PLAN_2028_H,
            "hist_hours": core.HIST_TRANCHE_H,
            "bands": {
                "Low_Wind_cad_mwh": [round(bands["S2_LowWind_CAD"][0], 1), round(bands["S2_LowWind_CAD"][1], 1)],
                "Moderate_Wind_cad_mwh": [round(bands["S2_ModWind_CAD"][0], 1), round(bands["S2_ModWind_CAD"][1], 1)],
                "R_net_cad_k_mw_yr": [round(bands["S2_Rnet_kMWyr"][0], 1), round(bands["S2_Rnet_kMWyr"][1], 1)],
            },
        },
        "step3": {
            "lam_G_per_1000hr": round(s3_g["lam_g"], 2),
            "d_G_mwh": round(s3_g["d_g"], 2),
            "lam_P_per_1000hr": round(s3_g["lam_p"], 2),
            "d_P_mwh": round(s3_g["d_p"], 2),
            "E_trip_120_mwh_yr": round(s3_g["e_trip_120"], 0),
            "E_trip_100_mwh_yr": round(tier_details["T100"]["expected_trip_curtailment_mwh"], 0),
            "safe_pressure_bar": core.PRESSURE_SAFE_BAR,
            "purge_pressure_bar": core.PRESSURE_PURGE_BAR,
            "diag_mid_bar": 1.20,
            "n_hours_safe": n_safe,
            "n_hours_high": n_high,
            "n_events_total": len(world["s3_events"]),
            "n_events_safe": len(ev_safe),
            "n_events_high": len(ev_high),
            "rate_below_12bar": round(diag["s3_rate_below_1bar"], 1),
            "rate_12_to_18bar": round(diag["s3_rate_1_to_15bar"], 1),
            "rate_high_bar": round(diag["s3_rate_high_bar"], 1),
            "high_to_safe_rate_ratio": round(diag["s3_rate_high_bar"] / s3_g["lam_g"], 1),
            "dur_safe_min": round(diag["s3_dur_safe_min"], 1),
            "dur_high_min": round(diag["s3_dur_high_min"], 1),
            "hurried_pooled_rate": round(s3_h["lam_g"], 2),
            "hurried_E_trip_120_mwh_yr": round(s3_h["e_trip_120"], 0),
            "rigorous_E_trip_120_mwh_yr": round(s3_r["e_trip_120"], 0),
            "one_fact_E_trip_120_mwh_yr": round(s3_1["e_trip_120"], 0),
            "variants_lam_P": {k: round(v["lam_p"], 2) for k, v in s3_vars.items()},
            "variants_E_trip_120": {k: round(v["e_trip_120"], 0) for k, v in s3_vars.items()},
            "bands": {
                "lam_G_per_1000hr": [round(bands["S3_LamG_per1k"][0], 2), round(bands["S3_LamG_per1k"][1], 2)],
                "lam_P_per_1000hr": [round(bands["S3_LamP_per1k"][0], 2), round(bands["S3_LamP_per1k"][1], 2)],
                "E_trip_120_mwh_yr": [round(bands["S3_Etrip120_MWh"][0], 0), round(bands["S3_Etrip120_MWh"][1], 0)],
            },
        },
        "valuation": {
            "tiers": tier_details,
            "tiers_net_2dp": {t: round(tier_details[t]["net_value_cad_m"], 2) for t in core.TIERS},
            "margin_over_T120_cad_m": round(tier_details["T100"]["net_value_cad_m"] - tier_details["T120"]["net_value_cad_m"], 2),
            "margin_over_T080_cad_m": round(tier_details["T100"]["net_value_cad_m"] - tier_details["T080"]["net_value_cad_m"], 2),
            "margin_over_T140_cad_m": round(tier_details["T100"]["net_value_cad_m"] - tier_details["T140"]["net_value_cad_m"], 2),
            "routes": routes,
            "routes_2dp": {
                rk: {"call": rv["call"], "tiers": {t: round(val, 2) for t, val in rv["tiers"].items()}}
                for rk, rv in routes.items()
            },
        },
        "constants": {
            "P_pen_cad_per_mwh": core.P_PEN_CAD_PER_MWH,
            "N_calls_hr": core.N_CALLS_HR,
            "sigma_op_mw": core.SIGMA_OP_MW,
            "f_coinc": core.F_COINC,
            "settle_share": core.SETTLE_SHARE,
            "k_eq_hr_per_yr": round(8.760 * core.SETTLE_SHARE, 2),
            "hours_per_year": 8760,
            "k_hours_per_year": 8.760,
            "archive_hours": 26280,
            "W_HIGH_P": core.W_HIGH_P,
            "band_min_pct": 3.5,
            "step3_band_pct": 6.0,
            "one_thousand": 1000,
            "diag_mid_bar": 1.20,
            "tight_safe_bar": 1.50,
            "tight_high_bar": 1.90,
            "crossing_diag_lo_mw": 390,
            "dur_mixture_cutoff_min": 32,
        },
        "etl_health": {
            "raw_rows": {k: v["raw_rows_read"] for k, v in health["stage_metrics"].items()},
            "staged_rows": {k: v["staged_rows_written"] for k, v in health["stage_metrics"].items()},
            "aborts_quarantined": {k: v["quarantined_aborts"] for k, v in health["stage_metrics"].items()},
            "duplicates_superseded": {k: v["duplicate_frames_superseded"] for k, v in health["stage_metrics"].items()},
            "raw_kw_packets": raw_comm_kw,
            "retained_kw_packets": retained_kw_count,
            "unit_conversions": health["stage_metrics"]["commissioning"]["unit_conversions_applied"],
        },
    }

    # Build effort.json matching .claude/skills/stumping/effort.py (v6 rubric)
    effort = {
        "rubric": "v6",
        "steps": {
            "1": {"title": "Effective continuous fast-ramp headroom (MW)", "share": 25.0},
            "2": {"title": "Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)", "share": 25.0},
            "3": {"title": "State-dependent forced curtailment risk envelope (trips per thousand hours and MWh/yr)", "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2025-2027 commissioning, AESO clearing, DCS trip, and Process Historian staging tables",
                "graded_as": "Instruction following",
                "figure": "R1_staged_rows",
                "depends": [],
                "independent": "raw historical CSV exports",
                "golden": figures["R1_staged_rows"],
                "bands": {
                    "commissioning": [960, 960],
                    "aeso_clearing": [26280, 26280],
                    "dcs_trips": [n_trips_staged, n_trips_staged],
                    "historian_pressure": [26280, 26280],
                },
                "passes": {
                    "quick": {
                        "commissioning": raw_comm_total,
                        "aeso_clearing": raw_aeso_total,
                        "dcs_trips": raw_trips_total,
                        "historian_pressure": raw_hist_total,
                    },
                    "careful": figures["R1_staged_rows"],
                    "thorough": figures["R1_staged_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Effective continuous fast-ramp headroom for Bank A, Bank B, and Facility C_eff (MW)",
                "graded_as": "Ask 1",
                "step": "1",
                "figure": "R2_ramp_headroom_mw",
                "depends": ["R1"],
                "independent": "staged_commissioning_tests.csv",
                "precedent": ["L143"],
                "golden": figures["R2_ramp_headroom_mw"],
                "bands": {
                    "Bank_A": figures["step1"]["bands"]["Bank_A_mw"],
                    "Bank_B": figures["step1"]["bands"]["Bank_B_mw"],
                    "Facility_Ceff": figures["step1"]["bands"]["C_eff_mw"],
                },
                "passes": {
                    "quick": {
                        "Bank_A": round(s1_h["Bank_A"], 2),
                        "Bank_B": round(s1_h["Bank_B"], 2),
                        "Facility_Ceff": round(s1_h["c_eff"], 2),
                    },
                    "careful": {
                        "Bank_A": round(s1_r["Bank_A"], 2),
                        "Bank_B": round(s1_r["Bank_B"], 2),
                        "Facility_Ceff": round(s1_r["c_eff"], 2),
                    },
                    "thorough": figures["R2_ramp_headroom_mw"],
                },
            },
            {
                "id": "R3",
                "name": "Projected 2028 AESO wind-tranche clearing spreads and annual net margin R_net (CAD k/MW-yr)",
                "graded_as": "Ask 2",
                "step": "2",
                "figure": "R3_clearing_margin",
                "depends": ["R1"],
                "independent": "staged_aeso_clearing.csv and aeso_2028_wind_reserve_outlook.csv",
                "precedent": ["L142"],
                "golden": figures["R3_clearing_margin"],
                "bands": {
                    "Low_Wind_CAD_MWh": figures["step2"]["bands"]["Low_Wind_cad_mwh"],
                    "Moderate_Wind_CAD_MWh": figures["step2"]["bands"]["Moderate_Wind_cad_mwh"],
                    "R_net_CAD_k_MWyr": figures["step2"]["bands"]["R_net_cad_k_mw_yr"],
                },
                "passes": {
                    "quick": {
                        "Low_Wind_CAD_MWh": round(s2_h["Low_Wind"], 1),
                        "Moderate_Wind_CAD_MWh": round(s2_h["Moderate_Wind"], 1),
                        "R_net_CAD_k_MWyr": round(s2_h["r_net"], 1),
                    },
                    "careful": {
                        "Low_Wind_CAD_MWh": round(s2_r["Low_Wind"], 1),
                        "Moderate_Wind_CAD_MWh": round(s2_r["Moderate_Wind"], 1),
                        "R_net_CAD_k_MWyr": round(s2_r["r_net"], 1),
                    },
                    "thorough": figures["R3_clearing_margin"],
                },
            },
            {
                "id": "R4",
                "name": "Grid-harmonic trip rate, high-pressure purge trip rate, and 120 MW standby curtailment exposure",
                "graded_as": "Ask 3",
                "step": "3",
                "figure": "R4_curtailment_risk",
                "depends": ["R1"],
                "independent": "staged_dcs_trips.csv and staged_historian_pressure.csv",
                "precedent": ["L137"],
                "golden": figures["R4_curtailment_risk"],
                "bands": {
                    "lam_G_per_1000hr": figures["step3"]["bands"]["lam_G_per_1000hr"],
                    "lam_P_per_1000hr": figures["step3"]["bands"]["lam_P_per_1000hr"],
                    "E_trip_120_MWh_yr": figures["step3"]["bands"]["E_trip_120_mwh_yr"],
                },
                "passes": {
                    "quick": {
                        "lam_G_per_1000hr": round(s3_h["lam_g"], 2),
                        "lam_P_per_1000hr": round(s3_h["lam_p"], 2),
                        "E_trip_120_MWh_yr": round(s3_h["e_trip_120"], 0),
                    },
                    "careful": {
                        "lam_G_per_1000hr": round(s3_r["lam_g"], 2),
                        "lam_P_per_1000hr": round(s3_r["lam_p"], 2),
                        "E_trip_120_MWh_yr": round(s3_r["e_trip_120"], 0),
                    },
                    "thorough": figures["R4_curtailment_risk"],
                },
            },
            {
                "id": "R5",
                "name": "Optimal 2028 AESO Firm FFR bid tier (T100, 100 MW)",
                "graded_as": "Recommendation",
                "figure": "R5_recommended_tier",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "precedent": ["L147"],
                "golden": [best_tier],
                "passes": {
                    "quick": [routes["hurried"]["call"]],
                    "careful": [routes["rigorous"]["call"]],
                    "thorough": [best_tier],
                },
            },
        ],
        "weights": {"recommendation": 15, "components": 0, "asks": 75, "instruction": 10},
        "routes": [
            {"name": "Golden (structural forward anchoring + additive CAD crossing + Process Historian purge separation)", "answer": [best_tier], "golden": True},
            {"name": "Hurried face-value / pooled historical", "answer": [routes["hurried"]["call"]]},
            {"name": "Rigorous pilot inverse OLS + log-price crossing + SCADA-only THD GLM", "answer": [routes["rigorous"]["call"]]},
            {"name": "Drop Step 1 anchoring only", "answer": [routes["drop_s1"]["call"]]},
            {"name": "Drop Step 2 additive crossing only", "answer": [routes["drop_s2"]["call"]]},
            {"name": "Drop Step 3 purge state separation only", "answer": [routes["drop_s3"]["call"]]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden primary estimator", "answer": [best_tier]},
                {"name": "Row-level forward anchoring OLS (S1)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_vars["v_fwd_row"], s2_g, s3_g)[t])]},
                {"name": "Deming EIV forward slope (S1)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_vars["v_eiv_deming"], s2_g, s3_g)[t])]},
                {"name": "Per-tranche additive crossing OLS (S2)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_vars["v_per_tranche_add"], s3_g)[t])]},
                {"name": "Huber IRLS additive crossing (S2)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_vars["v_huber_add"], s3_g)[t])]},
                {"name": "Duration-mixture purge split >32 min (S3)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_g, s3_vars["v_dur_mixture"])[t])]},
            ],
            "shortcuts": [
                {"name": "Face-value + pooled historical + pooled DCS", "answer": [routes["hurried"]["call"]]},
                {"name": "Pilot inverse OLS + log crossing + THD GLM", "answer": [routes["rigorous"]["call"]]},
                {"name": "Drop S1 anchoring", "answer": [routes["drop_s1"]["call"]]},
                {"name": "Drop S2 additive crossing", "answer": [routes["drop_s2"]["call"]]},
                {"name": "Drop S3 pressure-state purge", "answer": [routes["drop_s3"]["call"]]},
            ],
            "perturbations": [
                {"input": "Step 1 C_eff +3.5% upper band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(bands["S1_Ceff_MW"][1], s2_g["r_net"], s3_g["lam_g"], s3_g["d_g"], s3_g["lam_p"], s3_g["d_p"])[t])]},
                {"input": "Step 1 C_eff -3.5% lower band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(bands["S1_Ceff_MW"][0], s2_g["r_net"], s3_g["lam_g"], s3_g["d_g"], s3_g["lam_p"], s3_g["d_p"])[t])]},
                {"input": "Step 2 R_net +3.5% upper band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], bands["S2_Rnet_kMWyr"][1], s3_g["lam_g"], s3_g["d_g"], s3_g["lam_p"], s3_g["d_p"])[t])]},
                {"input": "Step 2 R_net -3.5% lower band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], bands["S2_Rnet_kMWyr"][0], s3_g["lam_g"], s3_g["d_g"], s3_g["lam_p"], s3_g["d_p"])[t])]},
                {"input": "Step 3 lam_P +6% upper band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], s2_g["r_net"], s3_g["lam_g"], s3_g["d_g"], bands["S3_LamP_per1k"][1], s3_g["d_p"])[t])]},
                {"input": "Step 3 lam_P -6% lower band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], s2_g["r_net"], s3_g["lam_g"], s3_g["d_g"], bands["S3_LamP_per1k"][0], s3_g["d_p"])[t])]},
            ],
        },
        "factorial": {
            "golden_answer": [best_tier],
            "reflex_route": {"answer": [routes["rigorous"]["call"]]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Invert HMI-anchored Bank A/B ramp commissioning via structural forward Bank C EIV slope under legacy prior shift",
                    "kind": "stump",
                    "step": "1",
                    "precedent": ["L143"],
                    "dropped": {"answer": [routes["drop_s1"]["call"]], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": [routes["fix_s1_only"]["call"]], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Project 2028 AESO FFR clearing spreads on additive CAD/MWh scarcity scale across the 450 MW reserve crossing",
                    "kind": "stump",
                    "step": "2",
                    "precedent": ["L142"],
                    "dropped": {"answer": [routes["drop_s2"]["call"]], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": [routes["fix_s2_only"]["call"]], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Separate Process Historian high-pressure electrolyzer purge interlocks from state-invariant DCS grid-harmonic trips",
                    "kind": "stump",
                    "step": "3",
                    "precedent": ["L137"],
                    "dropped": {"answer": [routes["drop_s3"]["call"]], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": [routes["fix_s3_only"]["call"]], "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Conform raw 2025-2027 SCADA/Historian exports via staging ETL (exclude DRY_RUN_ABORT, resolve replays, kW->MW, MST/MDT)",
                    "kind": "reflex",
                    "precedent": ["R01", "R14"],
                },
            ],
        },
        "hints": [
            {
                "sentence": "Commissioning workbench readings anchor toward pre-populated nominal ratings; invert Bank A and B degradation via Bank C forward EIV regression rather than pilot inverse OLS.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Below 450 MW system reserve margin, AESO FFR clearing spreads jump additively in CAD/MWh across all baseline price quartiles rather than multiplicatively in log space.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Generic DCS FAST_TRIP_CURTAIL logs mix state-invariant grid trips below 1.50 bar with high-pressure electrolyzer purge trips surging at or above 1.80 bar in Process Historian.",
                "rescues": ["R4"],
            },
        ],
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(figures, fh, indent=2, sort_keys=True)
        fh.write("\n")

    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")

    return {"figures": figures, "effort": effort, "health": health, "world": world,
            "s1_vars": s1_vars, "s2_vars": s2_vars, "s3_vars": s3_vars}


if __name__ == "__main__":
    out = analyze_bundle()
    f = out["figures"]
    print(f"Wrote generator/figures.json and generator/effort.json | Call={f['recommended_tier']} ({f['recommended_mw']} MW)")
    print(f"  S1: BankA={f['step1']['Bank_A_mw']} BankB={f['step1']['Bank_B_mw']} BankC={f['step1']['Bank_C_mw']} C_eff={f['step1']['C_eff_mw']} MW")
    print(f"  S2: Low={f['step2']['Low_Wind_cad_mwh']} Mod={f['step2']['Moderate_Wind_cad_mwh']} High={f['step2']['High_Wind_cad_mwh']} R_net={f['step2']['R_net_cad_k_mw_yr']} CAD k/MW-yr")
    print(f"  S3: lam_G={f['step3']['lam_G_per_1000hr']} lam_P={f['step3']['lam_P_per_1000hr']} E120={f['step3']['E_trip_120_mwh_yr']:.0f} MWh/yr")
    print(f"  Tiers (CAD M): {f['valuation']['tiers_net_2dp']}")
