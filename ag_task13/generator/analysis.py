#!/usr/bin/env python3
"""Run the shipped staging ETL on target/, recompute all v5 Step 1-3 and tier figures,
and emit generator/figures.json and generator/effort.json for ag_task13 v5.
"""
import csv
import json
import os
import sqlite3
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

CORRIDORS = ("BC_500KV_TIE", "MATL_230KV_TIE", "SASK_HVDC_TIE")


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
    """Reconstruct exact analysis tables strictly from staged CSVs + NDJSON + SQLite + 2028 target files."""
    n_hrs = core.S1_N_HRS

    # 1) Staged 3-bank bidirectional revenue power metering (78,840 bank-hours) + NDJSON glycol calorimeter telemetry
    s1_banks = {
        b: {
            "p_net": np.zeros(n_hrs, dtype=float),
            "h_cool": np.zeros(n_hrs, dtype=float),
        }
        for b in core.BANK_NAMES
    }
    seen_bpm = 0
    with open(os.path.join(staged_dir, "staged_bank_power_metering.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            b = r["bank_id"]
            s1_banks[b]["p_net"][hi] = float(r["net_export_mw"])
            seen_bpm += 1
    assert seen_bpm == n_hrs * 3, f"Expected {n_hrs * 3} bank_power_metering rows, got {seen_bpm}"

    seen_cool = 0
    s1_zero_checks = []
    with open(os.path.join(target_dir, "cooling_manifold_telemetry_2025_2027.jsonl"), "r", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            rtype = rec["record_type"]
            if rtype == "OPERATING":
                s1_banks[rec["bank_id"]]["h_cool"][int(rec["hour_index"])] = float(rec["heat_rejection_mwth"])
                seen_cool += 1
            elif rtype == "ZERO_LOAD_CHECK":
                chk_num = int(rec["check_id"].split("-")[-1])
                s1_zero_checks.append((
                    rec["bank_id"],
                    chk_num,
                    float(rec["net_export_mw"]),
                    float(rec["heat_rejection_mwth"]),
                ))
    assert seen_cool == n_hrs * 3, f"Expected {n_hrs * 3} OPERATING calorimeter rows, got {seen_cool}"
    assert len(s1_zero_checks) == 3 * core.S1_N_ZERO_CHECKS, f"Expected 36 zero-load checks, got {len(s1_zero_checks)}"

    # 2) Staged historical AESO clearing (26,280 hrs)
    tr_map = {t: i for i, t in enumerate(core.TRANCHES)}
    tr_ids_hist = np.zeros(n_hrs, dtype=int)
    load_z_hist = np.zeros(n_hrs, dtype=float)
    s_comp_hist = np.zeros(n_hrs, dtype=float)
    p_ffr_hist = np.zeros(n_hrs, dtype=float)
    seen_aeso = 0
    with open(os.path.join(staged_dir, "staged_aeso_clearing.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            tr_ids_hist[hi] = tr_map[r["wind_tranche"]]
            load_z_hist[hi] = float(r["load_index_z"])
            s_comp_hist[hi] = float(r["competing_ffr_supply_mw"])
            p_ffr_hist[hi] = float(r["ffr_clearing_cad_mwh"])
            seen_aeso += 1
    assert seen_aeso == n_hrs, f"Expected {n_hrs} AESO clearing rows, got {seen_aeso}"

    # 3) Scheduled multi-day HVDC intertie maintenance derates
    corr_map = {c: i for i, c in enumerate(CORRIDORS)}
    z_by_corr = np.zeros((n_hrs, 3), dtype=float)
    outage_blocks = []
    with open(os.path.join(target_dir, "aeso_intertie_maintenance_2025_2027.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            st_h = int(r["start_hour_idx"])
            en_h = int(r["end_hour_idx"])
            c_idx = corr_map[r["corridor"]]
            derate = float(r["planned_derate_mw"])
            z_by_corr[st_h:en_h, c_idx] = derate
            outage_blocks.append({
                "outage_id": r["outage_id"],
                "corridor": r["corridor"],
                "start_hour": st_h,
                "end_hour": en_h,
                "planned_derate_mw": derate,
                "approval_lead_days": int(r["approval_lead_days"]),
            })
    z_total = np.sum(z_by_corr, axis=1)

    # 4) Clean 2028 AESO outlook (8,760 hrs directly from target/)
    n_plan = 8760
    tr_ids_28 = np.zeros(n_plan, dtype=int)
    load_z_28 = np.zeros(n_plan, dtype=float)
    s_comp_28 = np.zeros(n_plan, dtype=float)
    seen_plan = 0
    with open(os.path.join(target_dir, "aeso_2028_wind_reserve_outlook.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["contract_hour_idx"])
            tr_ids_28[hi] = tr_map[r["wind_tranche"]]
            load_z_28[hi] = float(r["load_index_z"])
            s_comp_28[hi] = float(r["projected_competing_ffr_supply_mw"])
            seen_plan += 1
    assert seen_plan == n_plan, f"Expected {n_plan} 2028 outlook rows, got {seen_plan}"

    # 5) Staged hourly DCS forced curtailment (26,280 hrs) and plant dispatch telemetry (26,280 hrs)
    curt_mwh = np.zeros(n_hrs, dtype=float)
    seen_curt = 0
    with open(os.path.join(staged_dir, "staged_dcs_curtailment.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            curt_mwh[hi] = float(r["curtailment_mwh"])
            seen_curt += 1
    assert seen_curt == n_hrs, f"Expected {n_hrs} DCS curtailment rows, got {seen_curt}"

    load_mw = np.zeros(n_hrs, dtype=float)
    grid_thd_pct = np.zeros(n_hrs, dtype=float)
    amb_temp = np.zeros(n_hrs, dtype=float)
    seen_pd = 0
    with open(os.path.join(staged_dir, "staged_plant_dispatch.csv"), "r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            hi = int(r["hour_index"])
            load_mw[hi] = float(r["plant_dispatch_mw"])
            grid_thd_pct[hi] = float(r["grid_thd_pct"])
            amb_temp[hi] = float(r["ambient_temp_c"])
            seen_pd += 1
    assert seen_pd == n_hrs, f"Expected {n_hrs} plant dispatch rows, got {seen_pd}"

    # 6) SQLite EMS proportional governor firmware mode schedule
    mode_map = {m: i for i, m in enumerate(core.S3_MODES)}
    mode_ids = np.full(n_hrs, -1, dtype=int)
    gov_blocks = []
    conn = sqlite3.connect(os.path.join(target_dir, "ems_governor_modes.db"))
    try:
        cur = conn.execute(
            "SELECT block_id, mode_code, start_hour, end_hour, firmware_rev "
            "FROM governor_schedule_blocks ORDER BY start_hour"
        )
        for bid, mcode, st_h, en_h, fw in cur.fetchall():
            mi = mode_map[mcode]
            mode_ids[int(st_h):int(en_h)] = mi
            gov_blocks.append({
                "block_id": bid,
                "mode_code": mcode,
                "mode_idx": mi,
                "start_hour": int(st_h),
                "end_hour": int(en_h),
                "firmware_rev": fw,
            })
    finally:
        conn.close()
    assert int(np.sum(mode_ids < 0)) == 0, "Unassigned hour_index in ems_governor_modes.db"

    # 7) Verify 2028 plant metering register and 6-tier schedule workbook
    wb = openpyxl.load_workbook(os.path.join(target_dir, "plant_dispatch_envelope_2028.xlsx"), data_only=False)
    ws_reg = wb["Bank_Metering_Register"]
    reg_banks = [row[0] for row in ws_reg.iter_rows(min_row=2, values_only=True) if row[0]]
    assert reg_banks == list(core.BANK_NAMES), f"Unexpected banks in Bank_Metering_Register: {reg_banks}"

    ws_tier = wb["Bid_Tier_Schedule_2028"]
    tier_mw_xlsx = {}
    for row in ws_tier.iter_rows(min_row=2, values_only=True):
        if row[0] in core.TIERS:
            tier_mw_xlsx[row[0]] = float(row[1])
            assert int(row[2]) == 8760, f"Unexpected contract hours for {row[0]}: {row[2]}"
    assert tier_mw_xlsx == core.TIER_MW, f"XLSX TIER_MW mismatch: {tier_mw_xlsx}"

    return {
        "s1_banks": s1_banks,
        "s1_zero_checks": s1_zero_checks,
        "s2_hist": {
            "tranche_id": tr_ids_hist,
            "load_z": load_z_hist,
            "s_comp": s_comp_hist,
            "p_ffr": p_ffr_hist,
            "z_total": z_total,
            "z_by_corr": z_by_corr,
            "outage_blocks": outage_blocks,
        },
        "s2_plan": {
            "tranche_id": tr_ids_28,
            "load_z": load_z_28,
            "s_comp": s_comp_28,
        },
        "s3_ops": {
            "load_mw": load_mw,
            "curt_mwh": curt_mwh,
            "grid_thd_pct": grid_thd_pct,
            "amb_temp": amb_temp,
            "mode_ids": mode_ids,
            "gov_blocks": gov_blocks,
        },
    }


def _per_bank_sobi_details(world: dict) -> dict:
    """Compute exact per-bank SOBI thermal slopes, persistence eigenvalues, and means for workbook live formulas."""
    out = {}
    for b in core.BANK_NAMES:
        P = world["s1_banks"][b]["p_net"]
        H = world["s1_banks"][b]["h_cool"]
        X = np.column_stack([P, H])
        Xc = X - X.mean(axis=0)
        R0 = core._lag_cov(Xc, 0)
        R1 = core._lag_cov(Xc, 1)
        vals, vecs = np.linalg.eig(R1 @ np.linalg.inv(R0))
        k1, k2 = core._extract_k1_k2_from_vecs(vecs)
        slopes = [float(vecs[1, j].real / vecs[0, j].real) for j in range(2)]
        if slopes[0] >= slopes[1]:
            phi1, phi2 = float(vals[0].real), float(vals[1].real)
        else:
            phi1, phi2 = float(vals[1].real), float(vals[0].real)
        mean_p = float(np.mean(P))
        mean_h = float(np.mean(H))
        s_ffr = (k2 * mean_p + mean_h) / (k1 + k2)
        s_aux = s_ffr - mean_p
        out[b] = {
            "mean_p_net_mw": mean_p,
            "mean_h_cool_mwth": mean_h,
            "k1_ffr": k1,
            "k2_aux": k2,
            "phi1_ffr": phi1,
            "phi2_aux": phi2,
            "s_ffr_mw": s_ffr,
            "s_aux_mw": s_aux,
            "ols_slope": float(R0[0, 1] / R0[0, 0]),
            "ols_r2": float((R0[0, 1] ** 2) / (R0[0, 0] * R0[1, 1])),
        }
    return out


def _per_mode_s3_details(world: dict) -> list[dict]:
    """Compute per-mode closed-loop empirical means, variances, covariances, and OLS slopes for workbook."""
    ops = world["s3_ops"]
    x = ops["load_mw"] / 100.0
    Y = ops["curt_mwh"]
    w = ops["grid_thd_pct"] - float(np.mean(ops["grid_thd_pct"]))
    mids = ops["mode_ids"]
    s3_g = core.fit_step3(world, "golden")
    covs = core._mode_covs_fwl(x, Y, w, mids, "within")
    rows = []
    for m, mcode in enumerate(core.S3_MODES):
        mk = mids == m
        nm, cm = covs[m]
        rows.append({
            "mode_code": mcode,
            "hours": int(nm),
            "mean_load_mw": float(np.mean(ops["load_mw"][mk])),
            "mean_curt_mwh": float(np.mean(Y[mk])),
            "var_x": float(cm[0, 0]),
            "var_y": float(cm[1, 1]),
            "cov_xy": float(cm[0, 1]),
            "mode_ols_slope": float(cm[0, 1] / cm[0, 0]),
            "k_hat_ljung": float(s3_g["k_hat"][m]),
        })
    return rows


def analyze_bundle(target_dir: str = TARGET_DIR) -> dict:
    with tempfile.TemporaryDirectory() as td:
        health = run_shipped_etl(target_dir, td)
        world = load_world_from_bundle(target_dir, td)

    # Fit golden, hurried, direct, rigorous, one_fact, over strictly on staged bundle data
    s1_g = core.fit_step1(world, "golden")
    s1_h = core.fit_step1(world, "hurried")
    s1_d = core.fit_step1(world, "direct")
    s1_r = core.fit_step1(world, "rigorous")
    s1_1 = core.fit_step1(world, "one_fact")
    s1_o = core.fit_step1(world, "over")

    s2_g = core.fit_step2(world, "golden")
    s2_h = core.fit_step2(world, "hurried")
    s2_d = core.fit_step2(world, "direct")
    s2_r = core.fit_step2(world, "rigorous")
    s2_1 = core.fit_step2(world, "one_fact")
    s2_o = core.fit_step2(world, "over")
    s2_quad = core.fit_step2(world, "v_quad_2sls")

    s3_g = core.fit_step3(world, "golden")
    s3_h = core.fit_step3(world, "hurried")
    s3_d = core.fit_step3(world, "direct")
    s3_r = core.fit_step3(world, "rigorous")
    s3_1 = core.fit_step3(world, "one_fact")
    s3_o = core.fit_step3(world, "over")

    s1_vmodes = list(core.S1_VMODES)
    s2_vmodes = list(core.S2_VMODES)
    s3_vmodes = list(core.S3_VMODES)

    s1_vars = {m: core.fit_step1(world, m) for m in s1_vmodes}
    s2_vars = {m: core.fit_step2(world, m) for m in s2_vmodes}
    s3_vars = {m: core.fit_step3(world, m) for m in s3_vmodes}

    def make_band(val_g, fam_vals, min_pct=0.035, side_aware=False):
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        if side_aware:
            lhw = max(min_pct * abs(val_g), 1.25 * (val_g - lo))
            hhw = max(min_pct * abs(val_g), 1.25 * (hi - val_g))
            return [round(val_g - lhw, 4), round(val_g + hhw, 4)]
        hw = max(min_pct * abs(val_g), 1.25 * max(val_g - lo, hi - val_g))
        return [round(val_g - hw, 4), round(val_g + hw, 4)]

    bands = {
        "S1_BankA_MW": make_band(s1_g["Bank_A"], [v["Bank_A"] for v in s1_vars.values()], min_pct=0.035),
        "S1_BankB_MW": make_band(s1_g["Bank_B"], [v["Bank_B"] for v in s1_vars.values()], min_pct=0.035),
        "S1_BankC_MW": make_band(s1_g["Bank_C"], [v["Bank_C"] for v in s1_vars.values()], min_pct=0.035),
        "S1_Ceff_MW": make_band(s1_g["c_eff"], [v["c_eff"] for v in s1_vars.values()], min_pct=0.035),
        "S2_LowWind_CAD": make_band(s2_g["Low_Wind"], [v["Low_Wind"] for v in s2_vars.values()], min_pct=0.035),
        "S2_ModWind_CAD": make_band(s2_g["Moderate_Wind"], [v["Moderate_Wind"] for v in s2_vars.values()], min_pct=0.035),
        "S2_HighWind_CAD": make_band(s2_g["High_Wind"], [v["High_Wind"] for v in s2_vars.values()], min_pct=0.035, side_aware=True),
        "S2_Rnet_kMWyr": make_band(s2_g["r_net"], [v["r_net"] for v in s2_vars.values()], min_pct=0.035),
        "S3_Etrip025_MWh": make_band(s3_g["e_trip_025"], [v["e_trip_025"] for v in s3_vars.values()], min_pct=0.045, side_aware=True),
        "S3_Etrip100_MWh": make_band(s3_g["e_trip_100"], [v["e_trip_100"] for v in s3_vars.values()], min_pct=0.045, side_aware=True),
        "S3_Etrip125_MWh": make_band(s3_g["e_trip_125"], [v["e_trip_125"] for v in s3_vars.values()], min_pct=0.045, side_aware=True),
    }

    def val_from(a, b, c):
        return core.evaluate_tiers(a["c_eff"], b["r_net"], c["e_trip"])

    # Detailed 6-tier valuation breakdown under golden estimates
    tier_details = {}
    for t in core.TIERS:
        k = core.TIER_MW[t]
        gross_m = k * s2_g["r_net"] / 1000.0
        exp_short_mw = core.expected_cap_shortfall_mw(k, s1_g["c_eff"])
        cap_short_mwh = core.N_CALLS_HR * exp_short_mw
        trip_mwh = s3_g["e_trip"][t]
        cap_pen_m = core.P_PEN_M * cap_short_mwh
        trip_pen_m = core.P_PEN_M * core.F_COINC * trip_mwh
        tot_pen_m = cap_pen_m + trip_pen_m
        net_m = gross_m - tot_pen_m
        tier_details[t] = {
            "commitment_mw": k,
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

    # Cross-check exact alignment with core.build_spec(core.SEED)
    _, _, core_info = core.build_spec(core.SEED)
    assert abs(s1_g["c_eff"] - core_info["s1"][0]["c_eff"]) < 1e-2, f"S1 mismatch: {s1_g['c_eff']} vs {core_info['s1'][0]['c_eff']}"
    assert abs(s2_g["r_net"] - core_info["s2"][0]["r_net"]) < 5e-2, f"S2 mismatch: {s2_g['r_net']} vs {core_info['s2'][0]['r_net']}"
    assert abs(s3_g["e_trip_125"] - core_info["s3"][0]["e_trip_125"]) < 5.0, f"S3 mismatch: {s3_g['e_trip_125']} vs {core_info['s3'][0]['e_trip_125']}"
    assert best_tier == core_info["g_best"] == "T100", f"Optimal tier mismatch: {best_tier}"

    def _route(x1, x2, x3):
        vt = val_from(x1, x2, x3)
        return {"tiers": {t: round(v, 4) for t, v in vt.items()}, "call": max(core.TIERS, key=lambda t: vt[t])}

    routes = {
        "golden": _route(s1_g, s2_g, s3_g),
        "hurried": _route(s1_h, s2_h, s3_h),
        "direct": _route(s1_d, s2_r, s3_d),
        "rigorous": _route(s1_r, s2_r, s3_r),
        "drop_s1": _route(s1_r, s2_g, s3_g),
        "drop_s1_raw": _route(s1_h, s2_g, s3_g),
        "drop_s1_one_fact": _route(s1_1, s2_g, s3_g),
        "drop_s2": _route(s1_g, s2_r, s3_g),
        "drop_s3": _route(s1_g, s2_g, s3_r),
        "drop_s3_hurried": _route(s1_g, s2_g, s3_h),
        "drop_s3_direct": _route(s1_g, s2_g, s3_d),
        "drop_s3_mode0": _route(s1_g, s2_g, s3_1),
        "drop_s3_rigobon": _route(s1_g, s2_g, s3_o),
        "quad_2sls": _route(s1_g, s2_quad, s3_g),
        "quad_s3_ext": _route(s1_g, s2_g, s3_vars["v_quad_ext"]),
        "fix_s1_only": _route(s1_g, s2_r, s3_r),
        "fix_s2_only": _route(s1_r, s2_g, s3_r),
        "fix_s3_only": _route(s1_r, s2_r, s3_g),
    }

    # Flip headroom where V(T125) == V(T100) under golden S2 and S3
    lo_f, hi_f = 110.0, 155.0
    for _ in range(60):
        mid_f = 0.5 * (lo_f + hi_f)
        vm_f = core.evaluate_tiers(mid_f, s2_g["r_net"], s3_g["e_trip"])
        if vm_f["T125"] > vm_f["T100"]:
            hi_f = mid_f
        else:
            lo_f = mid_f
    c_flip_mw = 0.5 * (lo_f + hi_f)

    # Exact staged / raw ETL counters
    n_bpm_staged = health["stage_metrics"]["bank_power_metering"]["staged_rows_written"]
    n_aeso_staged = health["stage_metrics"]["aeso_clearing"]["staged_rows_written"]
    n_curt_staged = health["stage_metrics"]["dcs_curtailment"]["staged_rows_written"]
    n_pd_staged = health["stage_metrics"]["plant_dispatch"]["staged_rows_written"]

    raw_bpm_total = health["stage_metrics"]["bank_power_metering"]["raw_rows_read"]
    raw_aeso_total = health["stage_metrics"]["aeso_clearing"]["raw_rows_read"]
    raw_curt_total = health["stage_metrics"]["dcs_curtailment"]["raw_rows_read"]
    raw_pd_total = health["stage_metrics"]["plant_dispatch"]["raw_rows_read"]
    raw_bpm_kw = health["schema_audits"]["bank_power_metering"]["kw_unit_rows"]
    retained_kw_count = sum(
        1
        for r in csv.DictReader(open(os.path.join(target_dir, "bank_power_metering_2025_2027.csv"), encoding="utf-8"))
        if r["meter_status"] == "VALID" and r["reading_unit"].strip().upper() == "KW"
    )

    n_outage_blocks = len(world["s2_hist"]["outage_blocks"])
    n_outage_hours = int(np.sum(world["s2_hist"]["z_total"] > 0.0))
    mean_hist_supply = float(np.mean(world["s2_hist"]["s_comp"]))
    mean_2028_supply = float(np.mean(world["s2_plan"]["s_comp"]))
    mean_hist_price = float(np.mean(world["s2_hist"]["p_ffr"]))

    per_bank = _per_bank_sobi_details(world)
    per_mode = _per_mode_s3_details(world)

    s1_alt_vals = [round(v["c_eff"], 2) for v in s1_vars.values()]
    s2_alt_vals = [round(v["r_net"], 2) for v in s2_vars.values()]
    s3_lomo_vals = [round(s3_vars[m]["e_trip_125"], 0) for m in ("v_drop_m0", "v_drop_m1", "v_drop_m2", "v_drop_m3")]
    s3_all_vals = [round(v["e_trip_125"], 0) for v in s3_vars.values()]

    figures = {
        "task": "ag_task13",
        "version": "v5",
        "seed": core.SEED,
        "recommended_tier": best_tier,
        "recommended_mw": int(core.TIER_MW[best_tier]),
        "rejected_tiers_mw": [25, 50, 75, 125, 150],
        # Exact graded keys referenced by effort.json (zero free-point sub-asks!)
        "R1_staged_rows": {
            "bank_power_metering": n_bpm_staged,
            "aeso_clearing": n_aeso_staged,
            "dcs_curtailment": n_curt_staged,
            "plant_dispatch": n_pd_staged,
        },
        "R2_ramp_headroom_mw": {
            "Bank_A": round(s1_g["Bank_A"], 2),
            "Bank_B": round(s1_g["Bank_B"], 2),
            "Bank_C": round(s1_g["Bank_C"], 2),
            "Facility_Ceff": round(s1_g["c_eff"], 2),
        },
        "R3_clearing_margin": {
            "Low_Wind_CAD_MWh": round(s2_g["Low_Wind"], 1),
            "Moderate_Wind_CAD_MWh": round(s2_g["Moderate_Wind"], 1),
            "R_net_CAD_k_MWyr": round(s2_g["r_net"], 1),
        },
        "R4_curtailment_risk": {
            "E_trip_025_MWh_yr": round(s3_g["e_trip_025"], 0),
            "E_trip_100_MWh_yr": round(s3_g["e_trip_100"], 0),
            "E_trip_125_MWh_yr": round(s3_g["e_trip_125"], 0),
        },
        "R5_recommended_tier": [best_tier],
        "step1": {
            "Bank_A_mw": round(s1_g["Bank_A"], 2),
            "Bank_B_mw": round(s1_g["Bank_B"], 2),
            "Bank_C_mw": round(s1_g["Bank_C"], 2),
            "C_eff_mw": round(s1_g["c_eff"], 2),
            "Bank_A_exact": s1_g["Bank_A"],
            "Bank_B_exact": s1_g["Bank_B"],
            "Bank_C_exact": s1_g["Bank_C"],
            "C_eff_exact": s1_g["c_eff"],
            "per_bank": per_bank,
            "k1_mean": round(s1_g["k1_mean"], 4),
            "k2_mean": round(s1_g["k2_mean"], 4),
            "phi_gap_min": round(s1_g["phi_gap_min"], 3),
            "ols_slope_mean": round(s1_g["ols_slope_mean"], 4),
            "ols_r2_mean": round(s1_g["ols_r2_mean"], 3),
            "sym_err_max": round(s1_g["sym_err_max"], 4),
            "zero_mean_h": round(s1_g["zero_mean_h"], 4),
            "n_zero_checks": len(world["s1_zero_checks"]),
            "hurried_Bank_A_mw": round(s1_h["Bank_A"], 2),
            "hurried_Bank_B_mw": round(s1_h["Bank_B"], 2),
            "hurried_Bank_C_mw": round(s1_h["Bank_C"], 2),
            "hurried_C_eff_mw": round(s1_h["c_eff"], 2),
            "rigorous_Bank_A_mw": round(s1_r["Bank_A"], 2),
            "rigorous_Bank_B_mw": round(s1_r["Bank_B"], 2),
            "rigorous_Bank_C_mw": round(s1_r["Bank_C"], 2),
            "rigorous_C_eff_mw": round(s1_r["c_eff"], 2),
            "one_fact_C_eff_mw": round(s1_1["c_eff"], 2),
            "variants_C_eff_mw": {k: round(v["c_eff"], 2) for k, v in s1_vars.items()},
            "v1_range_mw": [min(s1_alt_vals), max(s1_alt_vals)],
            "bands": {
                "Bank_A_mw": [round(bands["S1_BankA_MW"][0], 2), round(bands["S1_BankA_MW"][1], 2)],
                "Bank_B_mw": [round(bands["S1_BankB_MW"][0], 2), round(bands["S1_BankB_MW"][1], 2)],
                "Bank_C_mw": [round(bands["S1_BankC_MW"][0], 2), round(bands["S1_BankC_MW"][1], 2)],
                "C_eff_mw": [round(bands["S1_Ceff_MW"][0], 2), round(bands["S1_Ceff_MW"][1], 2)],
            },
        },
        "step2": {
            "Low_Wind_cad_mwh": round(s2_g["Low_Wind"], 1),
            "Moderate_Wind_cad_mwh": round(s2_g["Moderate_Wind"], 1),
            "High_Wind_cad_mwh": round(s2_g["High_Wind"], 1),
            "Low_Wind_exact": s2_g["Low_Wind"],
            "Moderate_Wind_exact": s2_g["Moderate_Wind"],
            "High_Wind_exact": s2_g["High_Wind"],
            "R_net_cad_k_mw_yr": round(s2_g["r_net"], 1),
            "R_net_cad_k_mw_yr_2dp": round(s2_g["r_net"], 2),
            "R_net_exact": s2_g["r_net"],
            "avg_2028_price_cad_mwh": round(s2_g["r_net"] / (8.760 * core.SETTLE_SHARE), 2),
            "beta_iv": round(s2_g["beta_iv"], 4),
            "beta_iv_abs": round(abs(s2_g["beta_iv"]), 4),
            "beta_ols": round(s2_g["beta_ols"], 4),
            "beta_ols_abs": round(abs(s2_g["beta_ols"]), 4),
            "fs_slope": round(s2_g["fs_slope"], 4),
            "rf_slope": round(s2_g["rf_slope"], 4),
            "fs_f": round(s2_g["fs_f"], 1),
            "wh_t": round(s2_g["wh_t"], 1),
            "r2_ols": round(s2_g["r2_ols"], 3),
            "outage_blocks": n_outage_blocks,
            "outage_hours": n_outage_hours,
            "mean_hist_supply_mw": round(mean_hist_supply, 1),
            "mean_2028_supply_mw": round(mean_2028_supply, 1),
            "supply_addition_mw": round(mean_2028_supply - mean_hist_supply, 1),
            "mean_hist_price_cad_mwh": round(mean_hist_price, 1),
            "hurried_Low_Wind_cad_mwh": round(s2_h["Low_Wind"], 1),
            "hurried_Mod_Wind_cad_mwh": round(s2_h["Moderate_Wind"], 1),
            "hurried_R_net_cad_k_mw_yr": round(s2_h["r_net"], 1),
            "rigorous_Low_Wind_cad_mwh": round(s2_r["Low_Wind"], 1),
            "rigorous_Mod_Wind_cad_mwh": round(s2_r["Moderate_Wind"], 1),
            "rigorous_High_Wind_cad_mwh": round(s2_r["High_Wind"], 1),
            "rigorous_R_net_cad_k_mw_yr": round(s2_r["r_net"], 1),
            "one_fact_R_net_cad_k_mw_yr": round(s2_1["r_net"], 1),
            "quad_2sls_R_net_cad_k_mw_yr": round(s2_quad["r_net"], 1),
            "variants_R_net": {k: round(v["r_net"], 1) for k, v in s2_vars.items()},
            "variants_R_net_2dp": {k: round(v["r_net"], 2) for k, v in s2_vars.items()},
            "v2_range_2dp": [min(s2_alt_vals), max(s2_alt_vals)],
            "plan_2028_hours": core.PLAN_2028_H,
            "hist_hours": core.HIST_TRANCHE_H,
            "bands": {
                "Low_Wind_cad_mwh": [round(bands["S2_LowWind_CAD"][0], 1), round(bands["S2_LowWind_CAD"][1], 1)],
                "Moderate_Wind_cad_mwh": [round(bands["S2_ModWind_CAD"][0], 1), round(bands["S2_ModWind_CAD"][1], 1)],
                "High_Wind_cad_mwh": [round(bands["S2_HighWind_CAD"][0], 1), round(bands["S2_HighWind_CAD"][1], 1)],
                "R_net_cad_k_mw_yr": [round(bands["S2_Rnet_kMWyr"][0], 1), round(bands["S2_Rnet_kMWyr"][1], 1)],
            },
        },
        "step3": {
            "alpha_exact": s3_g["alpha"],
            "beta_exact": s3_g["beta"],
            "alpha_hr": round(s3_g["alpha"], 4),
            "beta_per_100mw": round(s3_g["beta"], 3),
            "beta_ols_per_100mw": round(s3_g["beta_ols"], 3),
            "beta_mode0_per_100mw": round(s3_1["beta"], 3),
            "beta_rigobon_per_100mw": round(s3_g["beta_rig"], 2),
            "k_hat": [round(x, 4) for x in s3_g["k_hat"]],
            "per_mode": per_mode,
            "n_gov_blocks": len(world["s3_ops"]["gov_blocks"]),
            "r2_ols": round(s3_g["r2_ols"], 3),
            "f_mode_2sls": round(s3_g["f_mode_2sls"], 2),
            "lrt_oid": round(s3_g["lrt_oid"], 2),
            "lrt_rig": round(s3_g["lrt_rig"], 1),
            "lrt_dual": round(s3_g["lrt_dual"], 1),
            "hrs_ge_100": s3_g["hrs_ge_100"],
            "hrs_ge_125": s3_g["hrs_ge_125"],
            "mean_load_mw": round(float(np.mean(world["s3_ops"]["load_mw"])), 2),
            "mean_curt_mwh": round(float(np.mean(world["s3_ops"]["curt_mwh"])), 4),
            "E_trip_025_mwh_yr": round(s3_g["e_trip_025"], 0),
            "E_trip_100_mwh_yr": round(s3_g["e_trip_100"], 0),
            "E_trip_125_mwh_yr": round(s3_g["e_trip_125"], 0),
            "e_trip_by_tier": {t: round(s3_g["e_trip"][t], 0) for t in core.TIERS},
            "hurried_E_trip_025_mwh_yr": round(s3_h["e_trip_025"], 0),
            "hurried_E_trip_100_mwh_yr": round(s3_h["e_trip_100"], 0),
            "hurried_E_trip_125_mwh_yr": round(s3_h["e_trip_125"], 0),
            "direct_E_trip_125_mwh_yr": round(s3_d["e_trip_125"], 0),
            "rigorous_E_trip_025_mwh_yr": round(s3_r["e_trip_025"], 0),
            "rigorous_E_trip_100_mwh_yr": round(s3_r["e_trip_100"], 0),
            "rigorous_E_trip_125_mwh_yr": round(s3_r["e_trip_125"], 0),
            "one_fact_E_trip_125_mwh_yr": round(s3_1["e_trip_125"], 0),
            "quad_ext_E_trip_025_mwh_yr": round(s3_vars["v_quad_ext"]["e_trip_025"], 0),
            "quad_ext_E_trip_100_mwh_yr": round(s3_vars["v_quad_ext"]["e_trip_100"], 0),
            "quad_ext_E_trip_125_mwh_yr": round(s3_vars["v_quad_ext"]["e_trip_125"], 0),
            "variants_E_trip_125": {k: round(v["e_trip_125"], 0) for k, v in s3_vars.items()},
            "lomo_range_125": [min(s3_lomo_vals), max(s3_lomo_vals)],
            "v3_range_125": [min(s3_all_vals), max(s3_all_vals)],
            "bands": {
                "E_trip_025_mwh_yr": [round(bands["S3_Etrip025_MWh"][0], 0), round(bands["S3_Etrip025_MWh"][1], 0)],
                "E_trip_100_mwh_yr": [round(bands["S3_Etrip100_MWh"][0], 0), round(bands["S3_Etrip100_MWh"][1], 0)],
                "E_trip_125_mwh_yr": [round(bands["S3_Etrip125_MWh"][0], 0), round(bands["S3_Etrip125_MWh"][1], 0)],
            },
        },
        "valuation": {
            "tiers": tier_details,
            "tiers_net_2dp": {t: round(tier_details[t]["net_value_cad_m"], 2) for t in core.TIERS},
            "margin_over_T075_cad_m": round(tier_details["T100"]["net_value_cad_m"] - tier_details["T075"]["net_value_cad_m"], 2),
            "margin_over_T125_cad_m": round(tier_details["T100"]["net_value_cad_m"] - tier_details["T125"]["net_value_cad_m"], 2),
            "margin_over_T150_cad_m": round(tier_details["T100"]["net_value_cad_m"] - tier_details["T150"]["net_value_cad_m"], 2),
            "c_flip_mw": round(c_flip_mw, 2),
            "c_flip_gap_mw": round(c_flip_mw - s1_g["c_eff"], 2),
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
            "plan_bess_add_mw": core.S2_PLAN_ADD_MW,
            "corridor_count": 3,
            "bank_count": 3,
            "mode_count": 4,
            "band_min_pct": 3.5,
            "s3_band_min_pct": 4.5,
        },
        "etl_health": {
            "raw_rows": {k: v["raw_rows_read"] for k, v in health["stage_metrics"].items()},
            "staged_rows": {k: v["staged_rows_written"] for k, v in health["stage_metrics"].items()},
            "aborts_quarantined": {k: v["quarantined_aborts"] for k, v in health["stage_metrics"].items()},
            "duplicates_superseded": {k: v["duplicate_frames_superseded"] for k, v in health["stage_metrics"].items()},
            "raw_kw_packets": raw_bpm_kw,
            "retained_kw_packets": retained_kw_count,
            "unit_conversions": health["stage_metrics"]["bank_power_metering"]["unit_conversions_applied"],
        },
    }

    # Perturbation checks for effort.json across empirical variant spreads
    et_hi = {t: v * 1.03 for t, v in s3_g["e_trip"].items()}
    et_lo = {t: v * 0.97 for t, v in s3_g["e_trip"].items()}

    effort = {
        "rubric": "v6",
        "steps": {
            "1": {"title": "Effective continuous fast-ramp headroom (MW)", "share": 25.0},
            "2": {"title": "Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)", "share": 25.0},
            "3": {"title": "Open-loop annual forced curtailment exposure (MWh/yr)", "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2025-2027 bank power metering, AESO clearing, DCS hourly curtailment, and plant dispatch staging tables",
                "graded_as": "Instruction following",
                "figure": "R1_staged_rows",
                "depends": [],
                "independent": "raw historical CSV exports",
                "golden": figures["R1_staged_rows"],
                "bands": {
                    "bank_power_metering": [n_bpm_staged, n_bpm_staged],
                    "aeso_clearing": [n_aeso_staged, n_aeso_staged],
                    "dcs_curtailment": [n_curt_staged, n_curt_staged],
                    "plant_dispatch": [n_pd_staged, n_pd_staged],
                },
                "passes": {
                    "quick": {
                        "bank_power_metering": raw_bpm_total,
                        "aeso_clearing": raw_aeso_total,
                        "dcs_curtailment": raw_curt_total,
                        "plant_dispatch": raw_pd_total,
                    },
                    "careful": figures["R1_staged_rows"],
                    "thorough": figures["R1_staged_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Effective continuous fast-ramp headroom for Bank A, Bank B, Bank C, and Facility C_eff (MW)",
                "graded_as": "Ask 1",
                "step": "1",
                "figure": "R2_ramp_headroom_mw",
                "depends": ["R1"],
                "independent": "staged_bank_power_metering.csv and cooling_manifold_telemetry_2025_2027.jsonl",
                "precedent": ["L143"],
                "golden": figures["R2_ramp_headroom_mw"],
                "bands": {
                    "Bank_A": figures["step1"]["bands"]["Bank_A_mw"],
                    "Bank_B": figures["step1"]["bands"]["Bank_B_mw"],
                    "Bank_C": figures["step1"]["bands"]["Bank_C_mw"],
                    "Facility_Ceff": figures["step1"]["bands"]["C_eff_mw"],
                },
                "passes": {
                    "quick": {
                        "Bank_A": round(s1_h["Bank_A"], 2),
                        "Bank_B": round(s1_h["Bank_B"], 2),
                        "Bank_C": round(s1_h["Bank_C"], 2),
                        "Facility_Ceff": round(s1_h["c_eff"], 2),
                    },
                    "careful": {
                        "Bank_A": round(s1_r["Bank_A"], 2),
                        "Bank_B": round(s1_r["Bank_B"], 2),
                        "Bank_C": round(s1_r["Bank_C"], 2),
                        "Facility_Ceff": round(s1_r["c_eff"], 2),
                    },
                    "thorough": figures["R2_ramp_headroom_mw"],
                },
            },
            {
                "id": "R3",
                "name": "Projected 2028 Low-Wind and Moderate-Wind clearing prices and annual net margin R_net (CAD k/MW-yr)",
                "graded_as": "Ask 2",
                "step": "2",
                "figure": "R3_clearing_margin",
                "depends": ["R1"],
                "independent": "staged_aeso_clearing.csv, aeso_intertie_maintenance_2025_2027.csv, and aeso_2028_wind_reserve_outlook.csv",
                "precedent": ["L147"],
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
                "name": "Open-loop annual forced curtailment exposure at T025, T100, and T125 (MWh/yr)",
                "graded_as": "Ask 3",
                "step": "3",
                "figure": "R4_curtailment_risk",
                "depends": ["R1"],
                "independent": "staged_dcs_curtailment.csv, staged_plant_dispatch.csv, and ems_governor_modes.db",
                "precedent": ["L147"],
                "golden": figures["R4_curtailment_risk"],
                "bands": {
                    "E_trip_025_MWh_yr": figures["step3"]["bands"]["E_trip_025_mwh_yr"],
                    "E_trip_100_MWh_yr": figures["step3"]["bands"]["E_trip_100_mwh_yr"],
                    "E_trip_125_MWh_yr": figures["step3"]["bands"]["E_trip_125_mwh_yr"],
                },
                "passes": {
                    "quick": {
                        "E_trip_025_MWh_yr": round(s3_h["e_trip_025"], 0),
                        "E_trip_100_MWh_yr": round(s3_h["e_trip_100"], 0),
                        "E_trip_125_MWh_yr": round(s3_h["e_trip_125"], 0),
                    },
                    "careful": {
                        "E_trip_025_MWh_yr": round(s3_r["e_trip_025"], 0),
                        "E_trip_100_MWh_yr": round(s3_r["e_trip_100"], 0),
                        "E_trip_125_MWh_yr": round(s3_r["e_trip_125"], 0),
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
                "precedent": ["L63"],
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
            {"name": "Golden (Gaussian temporal SOBI unmixing + 2SLS HVDC intertie IV + Ljung 4-mode closed-loop FIML)", "answer": [best_tier], "golden": True},
            {"name": "Hurried face-value net export / historical tranche means / pooled curtailment mean", "answer": [routes["hurried"]["call"]]},
            {"name": "Rigorous orthogonal PCA + standard OLS supply + flexible spline curtailment", "answer": [routes["rigorous"]["call"]]},
            {"name": "Drop Step 1 SOBI unmixing only", "answer": [routes["drop_s1"]["call"]]},
            {"name": "Drop Step 2 supply IV only", "answer": [routes["drop_s2"]["call"]]},
            {"name": "Drop Step 3 closed-loop Ljung FIML only", "answer": [routes["drop_s3"]["call"]]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Golden primary estimator", "answer": [best_tier]},
                {"name": "Noise-free lag-2/lag-1 SOBI (S1)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_vars["v_lag21"], s2_g, s3_g)[t])]},
                {"name": "Multi-lag Cardoso-Souloumiac JAD (S1)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_vars["v_sobi_jad"], s2_g, s3_g)[t])]},
                {"name": "Frequency-domain Welch PSD SOBI (S1)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_vars["v_spectral_psd"], s2_g, s3_g)[t])]},
                {"name": "2-factor Gaussian Whittle state-space MLE (S1)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_vars["v_whittle_mle"], s2_g, s3_g)[t])]},
                {"name": "Three-corridor 2SLS (S2)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_vars["v_3corr_2sls"], s3_g)[t])]},
                {"name": "Three-corridor Anderson-Rubin LIML (S2)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_vars["v_liml_3corr"], s3_g)[t])]},
                {"name": "Two-step optimal 3-corridor GMM (S2)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_vars["v_gmm_3corr"], s3_g)[t])]},
                {"name": "Two-step optimal 12-moment closed-loop GMM (S3)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_g, s3_vars["v_gmm_opt"])[t])]},
                {"name": "Pooled-FWL Ljung FIML (S3)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_g, s3_vars["v_pfwl_fiml"])[t])]},
                {"name": "Unconditional Ljung FIML (S3)", "answer": [max(core.TIERS, key=lambda t: val_from(s1_g, s2_g, s3_vars["v_uncond_fiml"])[t])]},
                {"name": "Open-loop quadratic extension via Ljung shocks (S3)", "answer": [routes["quad_s3_ext"]["call"]]},
            ],
            "shortcuts": [
                {"name": "Face-value net export + historical tranche means + pooled mean curtailment", "answer": [routes["hurried"]["call"]]},
                {"name": "Orthogonal PCA + OLS supply + flexible spline curtailment", "answer": [routes["rigorous"]["call"]]},
                {"name": "Drop S1 SOBI unmixing (PCA)", "answer": [routes["drop_s1"]["call"]]},
                {"name": "Drop S1 SOBI unmixing (raw net export)", "answer": [routes["drop_s1_raw"]["call"]]},
                {"name": "Drop S1 SOBI unmixing (equal-factor std(H)/std(P))", "answer": [routes["drop_s1_one_fact"]["call"]]},
                {"name": "Drop S2 supply IV (OLS)", "answer": [routes["drop_s2"]["call"]]},
                {"name": "Drop S3 closed-loop FIML (spline/OLS)", "answer": [routes["drop_s3"]["call"]]},
                {"name": "Drop S3 closed-loop FIML (gentlest Mode-0 OLS)", "answer": [routes["drop_s3_mode0"]["call"]]},
                {"name": "Drop S3 closed-loop FIML (constant-gain Rigobon IV)", "answer": [routes["drop_s3_rigobon"]["call"]]},
            ],
            "perturbations": [
                {"input": "Step 1 C_eff max variant (125.05 MW)", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(max(v["c_eff"] for v in s1_vars.values()), s2_g["r_net"], s3_g["e_trip"])[t])]},
                {"input": "Step 1 C_eff min variant (123.90 MW)", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(min(v["c_eff"] for v in s1_vars.values()), s2_g["r_net"], s3_g["e_trip"])[t])]},
                {"input": "Step 2 R_net +3.5% upper band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], bands["S2_Rnet_kMWyr"][1], s3_g["e_trip"])[t])]},
                {"input": "Step 2 R_net -3.5% lower band", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], bands["S2_Rnet_kMWyr"][0], s3_g["e_trip"])[t])]},
                {"input": "Step 3 E_trip +3% stress", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], s2_g["r_net"], et_hi)[t])]},
                {"input": "Step 3 E_trip -3% stress", "answer": [max(core.TIERS, key=lambda t: core.evaluate_tiers(s1_g["c_eff"], s2_g["r_net"], et_lo)[t])]},
            ],
        },
        "factorial": {
            "golden_answer": [best_tier],
            "reflex_route": {"answer": [routes["rigorous"]["call"]]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Unmix gross converter fast-ramp headroom from behind-the-meter liquefaction draw via multi-lag Gaussian SOBI on net export and glycol heat rejection",
                    "kind": "stump",
                    "step": "1",
                    "precedent": ["L143"],
                    "dropped": {"answer": [routes["drop_s1"]["call"]], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": [routes["fix_s1_only"]["call"]], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Estimate structural AESO FFR supply slope via 2SLS instrumented by scheduled HVDC intertie maintenance derates",
                    "kind": "stump",
                    "step": "2",
                    "precedent": ["L147"],
                    "dropped": {"answer": [routes["drop_s2"]["call"]], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": [routes["fix_s2_only"]["call"]], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Identify open-loop forced curtailment sensitivity across four scheduled EMS proportional governor firmware modes via Ljung closed-loop Gaussian FIML",
                    "kind": "stump",
                    "step": "3",
                    "precedent": ["L147"],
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
                "sentence": "Net bank feeder export deducts behind-the-meter liquefaction draw while both subsystems reject positive heat into the glycol loop; unmix the two Gaussian AR(1) subsystems via multi-lag SOBI.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress; instrument supply with scheduled multi-day HVDC intertie maintenance derates via 2SLS.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Historical merchant plant dispatch operated under active proportional EMS load-governor feedback across four scheduled firmware profiles; identify open-loop curtailment sensitivity via Ljung 4-mode closed-loop FIML.",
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

    return {
        "figures": figures,
        "effort": effort,
        "health": health,
        "world": world,
        "s1_vars": s1_vars,
        "s2_vars": s2_vars,
        "s3_vars": s3_vars,
    }


if __name__ == "__main__":
    out = analyze_bundle()
    f = out["figures"]
    print(f"Wrote generator/figures.json and generator/effort.json | Call={f['recommended_tier']} ({f['recommended_mw']} MW)")
    print(f"  S1: BankA={f['step1']['Bank_A_mw']} BankB={f['step1']['Bank_B_mw']} BankC={f['step1']['Bank_C_mw']} C_eff={f['step1']['C_eff_mw']} MW (k1={f['step1']['k1_mean']}, k2={f['step1']['k2_mean']})")
    print(f"  S2: Low={f['step2']['Low_Wind_cad_mwh']} Mod={f['step2']['Moderate_Wind_cad_mwh']} High={f['step2']['High_Wind_cad_mwh']} R_net={f['step2']['R_net_cad_k_mw_yr']} CAD k/MW-yr")
    print(f"  S3: E025={f['step3']['E_trip_025_mwh_yr']:.0f} E100={f['step3']['E_trip_100_mwh_yr']:.0f} E125={f['step3']['E_trip_125_mwh_yr']:.0f} MWh/yr (beta={f['step3']['beta_per_100mw']}, LRT_oid={f['step3']['lrt_oid']})")
    print(f"  Tiers (CAD M): {f['valuation']['tiers_net_2dp']} | C_flip={f['valuation']['c_flip_mw']} MW (+{f['valuation']['c_flip_gap_mw']} MW)")
