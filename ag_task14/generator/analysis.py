#!/usr/bin/env python3
"""
ag_task14 v5 -- Cut-Pack Empirical Analysis & Effort Pricing
Reads ONLY the raw files under target/ via the shipped nordfjord_legacy_scada_etl.py,
runs all 3 stages (6 x 6 x 6 = 216 Cartesian variants + shortcuts + run routes + diagnostics),
and writes ag_task14/generator/figures.json and ag_task14/generator/effort.json.
"""

from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy import stats

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import core  # noqa: E402

FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")
EFFORT_PATH = os.path.join(GEN_DIR, "effort.json")

S1_VARIANTS = ("golden", "v_liml", "v_fuller1", "v_gmm2step", "v_control_fn", "v_2sls_no_weather")
S2_VARIANTS = ("golden", "v_silverman_gpv", "v_epan_gpv", "v_weighted_logkde", "v_gpv_lognorm", "v_gpv_gamma")
S3_VARIANTS = ("golden", "v_probit_ddc", "v_hotz_miller_ccp", "v_nfxp_beta95", "v_emp_p_nfxp", "v_bellman_md")


def run_shipped_etl(target_dir: str, staged_dir: str) -> dict:
    """Invoke the shipped nordfjord_legacy_scada_etl.py on raw target_dir."""
    etl_script = os.path.join(target_dir, "nordfjord_legacy_scada_etl.py")
    res = subprocess.run(
        [sys.executable, etl_script, "--input-dir", target_dir, "--output-dir", staged_dir, "--quiet"],
        capture_output=True,
        text=True,
        check=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Shipped ETL failed ({res.returncode}): {res.stderr}")
    with open(os.path.join(staged_dir, "conformation_audit_report.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_conformed_world(staged_dir: str) -> Tuple[dict, dict]:
    """Assemble cut-pack empirical arrays strictly from the 5 conformed CSV tables."""
    s_dir = Path(staged_dir)

    # 1. Load conformed_station_daily.csv (1,080 operating days)
    station_rows = list(csv.DictReader(open(s_dir / "conformed_station_daily.csv", encoding="utf-8")))
    station_rows.sort(key=lambda r: r["operating_date"])
    n_days = len(station_rows)

    # 2. Load conformed_statnett_hourly.csv (26,280 hourly rows) & aggregate daily means by operating_date
    daily_buckets: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(s_dir / "conformed_statnett_hourly.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = r["operating_date"]
            daily_buckets[d]["precip"].append(float(r["precip_bergen_mm"]))
            daily_buckets[d]["basin_fill"].append(float(r["hydro_reservoir_fill_pct"]))
            daily_buckets[d]["nsl"].append(float(r["hvdc_nsl_derate_mw"]))
            daily_buckets[d]["skag"].append(float(r["hvdc_skagerrak_derate_mw"]))
            daily_buckets[d]["norn"].append(float(r["hvdc_norned_derate_mw"]))
            daily_buckets[d]["load"].append(float(r["area_load_mw"]))
            daily_buckets[d]["wind"].append(float(r["wind_no5_mw"]))

    t_day = np.arange(n_days)
    month_cal = np.array([int(r["month"]) - 1 for r in station_rows], dtype=int)
    head_m = np.array([float(r["head_m"]) for r in station_rows], dtype=float)
    E_pump = np.array([float(r["e_pump_mwh"]) for r in station_rows], dtype=float)
    E_gen = np.array([float(r["e_gen_mwh"]) for r in station_rows], dtype=float)
    delta_stor = np.array([float(r["delta_storage_mwh"]) for r in station_rows], dtype=float)
    Y_net_out = np.array([float(r["net_output_mwh"]) for r in station_rows], dtype=float)
    is_idle = np.array([int(r["is_idle_day"]) == 1 for r in station_rows], dtype=bool)

    precip = np.array([float(np.mean(daily_buckets[r["operating_date"]]["precip"])) for r in station_rows], dtype=float)
    basin_fill = np.array([float(np.mean(daily_buckets[r["operating_date"]]["basin_fill"])) for r in station_rows], dtype=float)
    z_nsl = np.array([float(np.mean(daily_buckets[r["operating_date"]]["nsl"])) for r in station_rows], dtype=float)
    z_skag = np.array([float(np.mean(daily_buckets[r["operating_date"]]["skag"])) for r in station_rows], dtype=float)
    z_norn = np.array([float(np.mean(daily_buckets[r["operating_date"]]["norn"])) for r in station_rows], dtype=float)
    Z_hvdc = np.column_stack([z_nsl, z_skag, z_norn])

    # 3. Load conformed_reserve_auctions.csv (14,400 bid lots across 3,600 auctions)
    by_auc: Dict[Tuple[int, str], List[float]] = defaultdict(list)
    with open(s_dir / "conformed_reserve_auctions.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_auc[(int(r["n_competing"]), r["auction_id"])].append(float(r["bid_nok_mwh"]))
    auctions: Dict[int, np.ndarray] = {}
    for n_bid in core.S2_N_LIST:
        rows_n = [vals for (nb, aid), vals in sorted(by_auc.items()) if nb == n_bid]
        auctions[n_bid] = np.array(rows_n, dtype=float)

    # 4. Load conformed_offpeak_prices.csv (26,280 hourly rows, 7,200 winter off-peak)
    p_pump_list: List[float] = []
    with open(s_dir / "conformed_offpeak_prices.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if int(r["is_winter_offpeak"]) == 1:
                p_pump_list.append(float(r["pump_price_nok_mwh"]))
    p_pump_hrs = np.array(p_pump_list, dtype=float)

    # 5. Load conformed_turbine_panel.csv (8,400 unit-months across 24 units)
    panel_list: List[Tuple[float, ...]] = []
    with open(s_dir / "conformed_turbine_panel.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            uid = r["unit_id"]
            u_num = int(uid.split("_")[-1]) - 1
            panel_list.append((
                float(r["class_idx"]),
                float(u_num),
                float(r["month_idx"]),
                float(r["wear_state_x"]),
                float(r["overhaul_decision_d"]),
                float(r["next_wear_state_x"]),
                float(r["forced_unavail_frac"]),
            ))
    panel = np.array(panel_list, dtype=float)

    cut_world = {
        "seed": core.SEED,
        "s1": {
            "t_day": t_day,
            "month": month_cal,
            "head_m": head_m,
            "precip_bergen": precip,
            "basin_fill": basin_fill,
            "Z_hvdc": Z_hvdc,
            "is_idle": is_idle,
            "E_pump": E_pump,
            "E_gen": E_gen,
            "delta_stor": delta_stor,
            "Y_net_out": Y_net_out,
        },
        "s2": {
            "auctions": auctions,
            "p_pump_hrs": p_pump_hrs,
        },
        "s3": {
            "panel": panel,
            "P_w29": core.make_wear_transition(core.S3_P_W29_PROBS),
        },
    }
    meta_counts = {
        "n_operating_days": n_days,
        "n_active_pumping_days": int(np.sum(~is_idle)),
        "n_idle_days": int(np.sum(is_idle)),
        "n_statnett_hours": sum(len(v["nsl"]) for v in daily_buckets.values()),
        "n_auctions_total": sum(len(v) for v in auctions.values()),
        "n_auctions_by_n": {str(n): int(len(auctions[n])) for n in core.S2_N_LIST},
        "n_winter_offpeak_hours": int(len(p_pump_hrs)),
        "n_panel_unit_months": int(len(panel)),
        "n_low_head_obs": int(np.sum(panel[:, 0] == 0)),
        "n_high_head_obs": int(np.sum(panel[:, 0] == 1)),
        "n_low_head_overhauls": int(np.sum(panel[panel[:, 0] == 0, 4])),
        "n_high_head_overhauls": int(np.sum(panel[panel[:, 0] == 1, 4])),
    }
    return cut_world, meta_counts


def _cv_rmse_ols_vs_2sls(cut_world: dict, k_folds: int = 5) -> Tuple[float, float]:
    """5-fold CV RMSE proving why predictive ML favors biased OLS over structural 2SLS."""
    s1 = cut_world["s1"]
    act = ~s1["is_idle"]
    y, d, Z, X, _ = core._s1_matrices(s1, act)
    n = len(y)
    se_ols, se_iv = [], []
    for k in range(k_folds):
        test = (np.arange(n) % k_folds) == k
        train = ~test
        A_tr = np.column_stack([d[train], X[train]])
        A_te = np.column_stack([d[test], X[test]])
        b_ols = np.linalg.lstsq(A_tr, y[train], rcond=None)[0]
        se_ols.append(float(np.mean((y[test] - A_te @ b_ols) ** 2)))
        W_tr = np.column_stack([Z[train], X[train]])
        d_hat_tr = W_tr @ np.linalg.lstsq(W_tr, d[train], rcond=None)[0]
        A2_tr = np.column_stack([d_hat_tr, X[train]])
        b_iv = np.linalg.lstsq(A2_tr, y[train], rcond=None)[0]
        se_iv.append(float(np.mean((y[test] - A_te @ b_iv) ** 2)))
    return math.sqrt(float(np.mean(se_ols))), math.sqrt(float(np.mean(se_iv)))


def _estimate_s3_details(cut_world: dict, prep3: dict) -> dict:
    """Extra Step 3 empirical diagnostics for underwriting tables and verification."""
    panel = cut_world["s3"]["panel"]
    sub0 = panel[(panel[:, 0] == 0) & (panel[:, 4] == 0)]
    sub1 = panel[(panel[:, 0] == 1) & (panel[:, 4] == 0)]
    dx0 = np.clip((sub0[sub0[:, 3] <= 17, 5] - sub0[sub0[:, 3] <= 17, 3]).astype(int), 0, 2)
    dx1 = np.clip((sub1[sub1[:, 3] <= 17, 5] - sub1[sub1[:, 3] <= 17, 3]).astype(int), 0, 2)
    p0 = [float(np.mean(dx0 == k)) for k in range(3)]
    p1 = [float(np.mean(dx1 == k)) for k in range(3)]
    m0 = (panel[:, 0] == 0) & (panel[:, 3] >= 6) & (panel[:, 3] <= 10)
    m1 = (panel[:, 0] == 1) & (panel[:, 3] >= 6) & (panel[:, 3] <= 10)
    oh_low_mid = float(np.mean(panel[m0, 4])) if np.any(m0) else 0.0
    oh_high_mid = float(np.mean(panel[m1, 4])) if np.any(m1) else 0.0
    p_w29, _ = core.solve_bellman_logit(prep3["th_nfxp"], prep3["rc_nfxp"], prep3["P_w29"], core.S3_BETA_DISC, core.S3_LAM_W29)
    av, oh_r, mx, pi = core.stationary_availability(p_w29, prep3["P_w29"])
    xa = np.arange(core.S3_N_STATES, dtype=float)
    forced_w29 = float(np.sum(pi * (1.0 - p_w29) * (core.S3_FORCED_BASE + core.S3_FORCED_SLOPE * xa)))
    planned_dt_w29 = oh_r * core.S3_OH_DOWNTIME
    return {
        "p_slow_hat": [round(v, 6) for v in p0],
        "p_fast_hat": [round(v, 6) for v in p1],
        "mean_dx_slow": round(sum(k * p0[k] for k in range(3)), 4),
        "mean_dx_fast": round(sum(k * p1[k] for k in range(3)), 4),
        "mean_dx_w29": round(sum(k * core.S3_P_W29_PROBS[k] for k in range(4)), 4),
        "oh_rate_low_head_x6_10": round(oh_low_mid, 6),
        "oh_rate_high_head_x6_10": round(oh_high_mid, 6),
        "w29_planned_downtime": round(planned_dt_w29, 6),
        "w29_forced_unavail": round(forced_w29, 6),
        "w29_total_unavail": round(planned_dt_w29 + forced_w29, 6),
    }


def _full_sample_2sls_check(cut_world: dict) -> float:
    """SF5 sensitivity check: 2SLS including zero-pumping idle days."""
    s1 = cut_world["s1"]
    Y, D, Z, X, _ = core._s1_matrices(s1, None)
    W_iv = np.column_stack([Z, X])
    D_hat = W_iv @ np.linalg.lstsq(W_iv, D, rcond=None)[0]
    b = np.linalg.lstsq(np.column_stack([D_hat, X]), Y, rcond=None)[0]
    return float(b[0])


def _compute_bands(golden_val: float, var_vals: List[float], floor_rel: float = 0.035) -> List[float]:
    half = max(floor_rel * abs(golden_val), 1.25 * max(abs(v - golden_val) for v in var_vals))
    return [round(golden_val - half, 6), round(golden_val + half, 6)]


def run_analysis(
    target_dir: str | None = None,
    write_files: bool = True,
    figures_path: str = FIGURES_PATH,
    effort_path: str = EFFORT_PATH,
) -> Tuple[dict, dict]:
    t_dir = target_dir or os.path.join(TASK_DIR, "target")
    with tempfile.TemporaryDirectory(prefix="nk_analysis_staged_") as staged_dir:
        etl_report = run_shipped_etl(t_dir, staged_dir)
        cut_world, counts = load_conformed_world(staged_dir)

    prep2 = core._prep_step2(cut_world)
    prep3 = core._prep_step3(cut_world)

    # Evaluate all 6 variants per stage
    r1_v = {m: core.est_step1(cut_world, m) for m in S1_VARIANTS}
    r2_v = {m: core.est_step2(cut_world, m, prep2) for m in S2_VARIANTS}
    r3_v = {m: core.est_step3(cut_world, m, prep3) for m in S3_VARIANTS}

    g1_d, g2_d, g3_d = r1_v["golden"], r2_v["golden"], r3_v["golden"]
    gates_gold = core.gates_from(g1_d, g2_d, g3_d)
    call_gold = core.classify_commitment(gates_gold)

    # Full 216-variant Cartesian battery
    cart_acr, cart_g1, cart_g2 = [], [], []
    cart_flips = 0
    for m1 in S1_VARIANTS:
        for m2 in S2_VARIANTS:
            for m3 in S3_VARIANTS:
                gt = core.gates_from(r1_v[m1], r2_v[m2], r3_v[m3])
                cart_acr.append(gt["ACR_2029"])
                cart_g1.append(gt["G1_Energy_Spread_Cov"])
                cart_g2.append(gt["G2_Firm_Capture_Yield"])
                if core.classify_commitment(gt) != call_gold:
                    cart_flips += 1

    # Shortcuts & run routes
    s1_sh = {m: core.est_step1(cut_world, m) for m in ("hurried", "rigorous", "one_fact", "over")}
    s2_sh = {m: core.est_step2(cut_world, m, prep2) for m in ("hurried", "rigorous", "one_fact", "over")}
    s3_sh = {m: core.est_step3(cut_world, m, prep3) for m in ("hurried", "rigorous", "one_fact", "over")}

    # Single-drop, pair-drop, single-fix, and run-route combinations
    drop1_g = core.gates_from(s1_sh["rigorous"], g2_d, g3_d)
    drop2_g = core.gates_from(g1_d, s2_sh["rigorous"], g3_d)
    drop3_g = core.gates_from(g1_d, g2_d, s3_sh["rigorous"])
    drop12_g = core.gates_from(s1_sh["rigorous"], s2_sh["rigorous"], g3_d)
    drop13_g = core.gates_from(s1_sh["rigorous"], g2_d, s3_sh["rigorous"])
    drop23_g = core.gates_from(g1_d, s2_sh["rigorous"], s3_sh["rigorous"])
    fix1_g = core.gates_from(g1_d, s2_sh["rigorous"], s3_sh["rigorous"])
    fix2_g = core.gates_from(s1_sh["rigorous"], g2_d, s3_sh["rigorous"])
    fix3_g = core.gates_from(s1_sh["rigorous"], s2_sh["rigorous"], g3_d)

    rig_g = core.gates_from(s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"])
    hur_g = core.gates_from(s1_sh["hurried"], s2_sh["hurried"], s3_sh["hurried"])
    cal_g = core.gates_from(s1_sh["one_fact"], s2_sh["one_fact"], s3_sh["one_fact"])
    cut_g = core.gates_from(s1_sh["one_fact"], s2_sh["rigorous"], s3_sh["rigorous"])
    gen_g = core.gates_from(s1_sh["over"], s2_sh["over"], s3_sh["over"])
    myo3_g = core.gates_from(g1_d, g2_d, s3_sh["over"])

    # Bands matching core.py (3.5% floor or 1.25x max variant diff)
    band_eta = _compute_bands(g1_d["eta_rt"], [r1_v[m]["eta_rt"] for m in S1_VARIANTS])
    band_enat = _compute_bands(g1_d["e_nat_mean"], [r1_v[m]["e_nat_mean"] for m in S1_VARIANTS])
    band_preq = _compute_bands(g1_d["pump_req_gwh"], [r1_v[m]["pump_req_gwh"] for m in S1_VARIANTS])
    band_mcap = _compute_bands(g2_d["m_capture"], [r2_v[m]["m_capture"] for m in S2_VARIANTS])
    band_ec15 = _compute_bands(g2_d["e_c15"], [r2_v[m]["e_c15"] for m in S2_VARIANTS])
    band_medc = _compute_bands(g2_d["med_c"], [r2_v[m]["med_c"] for m in S2_VARIANTS])
    band_afirm = _compute_bands(g3_d["a_firm"], [r3_v[m]["a_firm"] for m in S3_VARIANTS])
    band_ohr = _compute_bands(g3_d["oh_rate"], [r3_v[m]["oh_rate"] for m in S3_VARIANTS])
    band_mx = _compute_bands(g3_d["mean_x"], [r3_v[m]["mean_x"] for m in S3_VARIANTS])

    # Extra diagnostics
    cv_ols_rmse, cv_2sls_rmse = _cv_rmse_ols_vs_2sls(cut_world)
    s3_det = _estimate_s3_details(cut_world, prep3)
    eta_full_sample = _full_sample_2sls_check(cut_world)
    # Bid stats per N
    auc_stats = {}
    for n_bid in core.S2_N_LIST:
        arr = cut_world["s2"]["auctions"][n_bid]
        mins = np.min(arr, axis=1)
        auc_stats[f"n{n_bid}"] = {
            "n_auctions": int(arr.shape[0]),
            "n_bids": int(arr.size),
            "mean_winning_bid_nok_mwh": round(float(np.mean(mins)), 4),
            "mean_all_bids_nok_mwh": round(float(np.mean(arr)), 4),
            "median_all_bids_nok_mwh": round(float(np.median(arr)), 4),
        }

    # Build figures.json (top-level keys directly tied to effort.json + every number in submission.md!)
    figs: Dict[str, Any] = {
        "task_id": "ag_task14",
        "version": "v5",
        "entity": "Nordfjord Kraftsamband AS",
        "as_of": "2028-02-18",
        "commitment_band": call_gold,
        "commitment_block_mw": 200 if call_gold == "COMMIT_REDUCED" else (320 if call_gold == "COMMIT_FULL" else 0),
        "etl_station_daily_rows": counts["n_operating_days"],
        "s1_eta_rt": round(g1_d["eta_rt"], 6),
        "s1_e_nat_mwh_day": round(g1_d["e_nat_mean"], 4),
        "s1_pump_req_gwh": round(g1_d["pump_req_gwh"], 4),
        "s2_m_capture": round(g2_d["m_capture"], 6),
        "s2_e_c15_nok_mwh": round(g2_d["e_c15"], 4),
        "s2_med_rival_cost_nok_mwh": round(g2_d["med_c"], 4),
        "s2_p_pump_offpeak_nok_mwh": round(g2_d["p_pump_mean"], 4),
        "s3_a_firm": round(g3_d["a_firm"], 6),
        "s3_oh_rate_w29": round(g3_d["oh_rate"], 6),
        "s3_mean_wear_w29": round(g3_d["mean_x"], 4),
        "g1_energy_spread_cov": round(gates_gold["G1_Energy_Spread_Cov"], 6),
        "g2_firm_capture_yield": round(gates_gold["G2_Firm_Capture_Yield"], 6),
        "acr_2029": round(gates_gold["ACR_2029"], 6),
        "acr_margin_below_full": round(1.15 - gates_gold["ACR_2029"], 6),
        "acr_margin_above_decline": round(gates_gold["ACR_2029"] - 1.00, 6),
        "g1_margin_below_full": round(1.66 - gates_gold["G1_Energy_Spread_Cov"], 6),
        "g1_margin_above_decline": round(gates_gold["G1_Energy_Spread_Cov"] - 1.35, 6),
        "g2_margin_below_full": round(1.58 - gates_gold["G2_Firm_Capture_Yield"], 6),
        "g2_margin_above_decline": round(gates_gold["G2_Firm_Capture_Yield"] - 1.30, 6),
        "contract_constants": {
            "reference_head_m": core.S1_HEAD_REF_M,
            "target_block_gwh": core.S1_BLOCK_DELIVERY_GWH,
            "n_rivals_2029": core.S2_N_RIVALS_2029,
            "beta_discount": core.S3_BETA_DISC,
            "overhaul_downtime": core.S3_OH_DOWNTIME,
            "forced_outage_base": core.S3_FORCED_BASE,
            "forced_outage_slope": core.S3_FORCED_SLOPE,
            "lambda_hist": core.S3_LAM_HIST,
            "lambda_W29": core.S3_LAM_W29,
            "p_w29_probs": list(core.S3_P_W29_PROBS),
            "acr_lines": list(core.ACR_LINES),
            "g1_lines": list(core.G1_LINES),
            "g2_lines": list(core.G2_LINES),
            "commit_full_mw": 320,
            "commit_reduced_mw": 200,
            "decline_mw": 0,
            "n_units_total": 24,
            "n_units_per_cascade": 12,
            "n_wear_states": 20,
        },
        "bands": {
            "s1_eta_rt": band_eta,
            "s1_e_nat_mwh_day": band_enat,
            "s1_pump_req_gwh": band_preq,
            "s2_m_capture": band_mcap,
            "s2_e_c15_nok_mwh": band_ec15,
            "s2_med_rival_cost_nok_mwh": band_medc,
            "s3_a_firm": band_afirm,
            "s3_oh_rate_w29": band_ohr,
            "s3_mean_wear_w29": band_mx,
        },
        "counts": counts,
        "etl_audit": {
            "pipeline_version": etl_report["pipeline_version"],
            "health_summary": etl_report["health_summary"],
            "clock_stats": etl_report["clock_stats"],
            "control_totals": etl_report["control_totals"],
            "stream_counters": etl_report["stream_counters"],
        },
        "step1_diagnostics": {
            "r2_ols": round(g1_d["r2_ols"], 6),
            "first_stage_f": round(g1_d["F_first"], 2),
            "hansen_j_p": round(g1_d["J_p"], 4),
            "hausman_t": round(g1_d["hausman_t"], 2),
            "idle_day_exclusion_p": round(g1_d["idle_p"], 4),
            "cv5_rmse_ols_mwh": round(cv_ols_rmse, 3),
            "cv5_rmse_2sls_mwh": round(cv_2sls_rmse, 3),
            "full_sample_2sls_eta": round(eta_full_sample, 6),
            "variants": {m: round(r1_v[m]["eta_rt"], 6) for m in S1_VARIANTS},
            "family_min": round(min(r1_v[m]["eta_rt"] for m in S1_VARIANTS), 6),
            "family_max": round(max(r1_v[m]["eta_rt"] for m in S1_VARIANTS), 6),
            "family_spread": round(max(r1_v[m]["eta_rt"] for m in S1_VARIANTS) - min(r1_v[m]["eta_rt"] for m in S1_VARIANTS), 6),
            "shortcuts": {
                "raw_bus_ratio": round(s1_sh["hurried"]["eta_rt"], 6),
                "weather_ols": round(s1_sh["rigorous"]["eta_rt"], 6),
                "dry_winter_ols": round(s1_sh["one_fact"]["eta_rt"], 6),
                "over_corrected": round(s1_sh["over"]["eta_rt"], 6),
            },
        },
        "step2_diagnostics": {
            "gpv_scott_bandwidth_factor": 0.75,
            "gpv_trim_low": 0.08,
            "gpv_trim_high": 0.88,
            "gpv_grid_low": 0.004,
            "gpv_grid_high": 0.96,
            "ks_raw_n3_vs_n5_d": round(g2_d["ks_raw_d"], 4),
            "ks_raw_n3_vs_n5_p": float(f"{g2_d['ks_raw_p']:.3e}"),
            "ks_gpv_n3_vs_n5_d": round(g2_d["ks_gpv_d"], 4),
            "ks_gpv_n3_vs_n5_p": round(g2_d["ks_gpv_p"], 4),
            "auctions_by_n": auc_stats,
            "variants": {m: round(r2_v[m]["m_capture"], 6) for m in S2_VARIANTS},
            "variants_ec15": {m: round(r2_v[m]["e_c15"], 4) for m in S2_VARIANTS},
            "family_min": round(min(r2_v[m]["m_capture"] for m in S2_VARIANTS), 6),
            "family_max": round(max(r2_v[m]["m_capture"] for m in S2_VARIANTS), 6),
            "family_spread": round(max(r2_v[m]["m_capture"] for m in S2_VARIANTS) - min(r2_v[m]["m_capture"] for m in S2_VARIANTS), 6),
            "shortcuts": {
                "pooled_pab_win_mcap": round(s2_sh["hurried"]["m_capture"], 6),
                "pooled_pab_win_price": round(s2_sh["hurried"]["e_c15"], 4),
                "n5_pab_win_mcap": round(s2_sh["rigorous"]["m_capture"], 6),
                "n5_pab_win_price": round(s2_sh["rigorous"]["e_c15"], 4),
                "inv_n_extrap_mcap": round(s2_sh["one_fact"]["m_capture"], 6),
                "inv_n_extrap_price": round(s2_sh["one_fact"]["e_c15"], 4),
                "over_corrected_mcap": round(s2_sh["over"]["m_capture"], 6),
            },
        },
        "step3_diagnostics": {
            "theta1_nfxp": round(g3_d["th_nfxp"], 6),
            "rc_nfxp": round(g3_d["rc_nfxp"], 4),
            "lrt_vs_myopic_2dll": round(g3_d["lrt_vs_myopic"], 2),
            **s3_det,
            "variants": {m: round(r3_v[m]["a_firm"], 6) for m in S3_VARIANTS},
            "family_min": round(min(r3_v[m]["a_firm"] for m in S3_VARIANTS), 6),
            "family_max": round(max(r3_v[m]["a_firm"] for m in S3_VARIANTS), 6),
            "family_spread": round(max(r3_v[m]["a_firm"] for m in S3_VARIANTS) - min(r3_v[m]["a_firm"] for m in S3_VARIANTS), 6),
            "shortcuts": {
                "hist_direct_avail": round(s3_sh["hurried"]["a_firm"], 6),
                "fixed_policy_high_head": round(s3_sh["rigorous"]["a_firm"], 6),
                "reduced_form_wear_logit": round(s3_sh["one_fact"]["a_firm"], 6),
                "myopic_beta0": round(s3_sh["over"]["a_firm"], 6),
            },
        },
        "combined_sensitivity": {
            "n_combinations": len(cart_acr),
            "n_flips": cart_flips,
            "acr_min": round(min(cart_acr), 6),
            "acr_max": round(max(cart_acr), 6),
            "acr_spread": round(max(cart_acr) - min(cart_acr), 6),
            "g1_min": round(min(cart_g1), 6),
            "g1_max": round(max(cart_g1), 6),
            "g2_min": round(min(cart_g2), 6),
            "g2_max": round(max(cart_g2), 6),
            "routes": {
                "rigorous_standard": {"acr": round(rig_g["ACR_2029"], 4), "g1": round(rig_g["G1_Energy_Spread_Cov"], 4), "g2": round(rig_g["G2_Firm_Capture_Yield"], 4), "call": core.classify_commitment(rig_g)},
                "hurried_direct": {"acr": round(hur_g["ACR_2029"], 4), "g1": round(hur_g["G1_Energy_Spread_Cov"], 4), "g2": round(hur_g["G2_Firm_Capture_Yield"], 4), "call": core.classify_commitment(hur_g)},
                "calibrated_shortcuts": {"acr": round(cal_g["ACR_2029"], 4), "g1": round(cal_g["G1_Energy_Spread_Cov"], 4), "g2": round(cal_g["G2_Firm_Capture_Yield"], 4), "call": core.classify_commitment(cal_g)},
                "myopic_step3_only": {"acr": round(myo3_g["ACR_2029"], 4), "g1": round(myo3_g["G1_Energy_Spread_Cov"], 4), "g2": round(myo3_g["G2_Firm_Capture_Yield"], 4), "call": core.classify_commitment(myo3_g)},
                "over_corrected_all": {"acr": round(gen_g["ACR_2029"], 4), "g1": round(gen_g["G1_Energy_Spread_Cov"], 4), "g2": round(gen_g["G2_Firm_Capture_Yield"], 4), "call": core.classify_commitment(gen_g)},
                "s1_ols_only": {"acr": round(drop1_g["ACR_2029"], 4), "g1": round(drop1_g["G1_Energy_Spread_Cov"], 4), "call": core.classify_commitment(drop1_g)},
                "s2_pab_only": {"acr": round(drop2_g["ACR_2029"], 4), "g2": round(drop2_g["G2_Firm_Capture_Yield"], 4), "call": core.classify_commitment(drop2_g)},
                "s3_fixpol_only": {"acr": round(drop3_g["ACR_2029"], 4), "call": core.classify_commitment(drop3_g)},
            },
        },
    }

    # Build effort.json (v6 rubric matching DESIGN_NOTE.md Results chain R1..R5 and Effort test table)
    effort_doc = {
        "rubric": "v6",
        "steps": {
            "S1": {"title": "Hydraulic round-trip conversion efficiency and alpine inflow balance", "hard": True, "share": 25.0},
            "S2": {"title": "Winter 2028/29 Uniform Marginal Clearing price and capture ratio", "hard": True, "share": 25.0},
            "S3": {"title": "Winter 2028/29 firm turbine availability and preventive overhaul equilibrium", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed multi-stream operating tables",
                "graded_as": "Instruction following",
                "figure": "etl_station_daily_rows",
                "depends": [],
                "golden": counts["n_operating_days"],
                "band": [counts["n_operating_days"], counts["n_operating_days"]],
                "passes": {
                    "quick": {"value": counts["n_operating_days"] * 2, "grade": "missed", "why": "Unconformed read double-counts parent collector envelopes"},
                    "careful": counts["n_operating_days"],
                    "thorough": counts["n_operating_days"],
                },
            },
            {
                "id": "R2",
                "name": "Hydraulic round-trip efficiency eta_rt",
                "step": "S1",
                "graded_as": "Step 1 result",
                "figure": "s1_eta_rt",
                "depends": ["R1"],
                "precedent": ["L114"],
                "golden": round(g1_d["eta_rt"], 6),
                "band": band_eta,
                "passes": {
                    "quick": round(s1_sh["hurried"]["eta_rt"], 6),
                    "careful": round(s1_sh["rigorous"]["eta_rt"], 6),
                    "thorough": round(g1_d["eta_rt"], 6),
                },
            },
            {
                "id": "R3",
                "name": "Uniform Marginal Clearing capture ratio M_capture",
                "step": "S2",
                "graded_as": "Step 2 result",
                "figure": "s2_m_capture",
                "depends": ["R1"],
                "precedent": ["L151", "L09"],
                "golden": round(g2_d["m_capture"], 6),
                "band": band_mcap,
                "passes": {
                    "quick": round(s2_sh["hurried"]["m_capture"], 6),
                    "careful": round(s2_sh["rigorous"]["m_capture"], 6),
                    "thorough": round(g2_d["m_capture"], 6),
                },
            },
            {
                "id": "R4",
                "name": "Winter 2028/29 firm turbine availability A_firm",
                "step": "S3",
                "graded_as": "Step 3 result",
                "figure": "s3_a_firm",
                "depends": ["R1"],
                "precedent": ["N25"],
                "golden": round(g3_d["a_firm"], 6),
                "band": band_afirm,
                "passes": {
                    "quick": round(s3_sh["hurried"]["a_firm"], 6),
                    "careful": round(s3_sh["rigorous"]["a_firm"], 6),
                    "thorough": round(g3_d["a_firm"], 6),
                },
            },
            {
                "id": "R5",
                "name": "Winter 2028/29 bilateral peak-shaving commitment band",
                "graded_as": "Recommendation",
                "figure": "commitment_band",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L11"],
                "golden": call_gold,
                "passes": {
                    "quick": core.classify_commitment(hur_g),
                    "careful": core.classify_commitment(rig_g),
                    "thorough": call_gold,
                },
            },
        ],
        "hints": [
            {"sentence": "Isolate hydraulic round-trip efficiency from simultaneous alpine inflow via HVDC interconnector derates", "rescues": ["R2"]},
            {"sentence": "Invert Pay-As-Bid shading across bidder counts to recover underlying thermal marginal costs for Uniform Marginal Clearing", "rescues": ["R3"]},
            {"sentence": "Re-optimize forward-looking preventive overhaul policy under Winter 2028/29 wear and outage penalties", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "Golden (2SLS + GPV LogKDE + Rust Logit NFXP)", "answer": call_gold, "golden": True},
            {"name": "Rigorous standard (Weather OLS + N=5 B_(1:5) + High-head fixed-policy Markov)", "answer": core.classify_commitment(rig_g)},
            {"name": "Calibrated shortcuts (Dry-winter OLS + 1/N linear + Wear-speed logit)", "answer": core.classify_commitment(cal_g)},
            {"name": "Cutoff shortcuts (Dry-winter OLS + N=5 B_(1:5) + High-head Markov)", "answer": core.classify_commitment(cut_g)},
            {"name": "Over-corrected / Myopic (Over-corrected S1/S2 + beta=0 myopic S3)", "answer": core.classify_commitment(gen_g)},
            {"name": "Quick direct (Raw bus ratio + Pooled PAB win + Historical availability)", "answer": core.classify_commitment(hur_g)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "2SLS + LogKDE GPV + Logit NFXP (Golden)", "answer": call_gold},
                {"name": "LIML + Silverman GPV + Probit DDC", "answer": core.classify_commitment(core.gates_from(r1_v["v_liml"], r2_v["v_silverman_gpv"], r3_v["v_probit_ddc"]))},
                {"name": "Fuller-1 + Epanechnikov GPV + Hotz-Miller CCP", "answer": core.classify_commitment(core.gates_from(r1_v["v_fuller1"], r2_v["v_epan_gpv"], r3_v["v_hotz_miller_ccp"]))},
                {"name": "2-Step GMM + Bid-Weighted GPV + Beta-0.95 NFXP", "answer": core.classify_commitment(core.gates_from(r1_v["v_gmm2step"], r2_v["v_weighted_logkde"], r3_v["v_nfxp_beta95"]))},
                {"name": "2SRI Control Function + LogNormal GPV + Empirical-P NFXP", "answer": core.classify_commitment(core.gates_from(r1_v["v_control_fn"], r2_v["v_gpv_lognorm"], r3_v["v_emp_p_nfxp"]))},
                {"name": "No-Weather 2SLS + Gamma GPV + Min-Distance Bellman", "answer": core.classify_commitment(core.gates_from(r1_v["v_2sls_no_weather"], r2_v["v_gpv_gamma"], r3_v["v_bellman_md"]))},
            ],
            "shortcuts": [
                {"name": "Rigorous standard (OLS + N=5 PAB + Fixed-policy Markov)", "answer": core.classify_commitment(rig_g)},
                {"name": "Calibrated shortcuts", "answer": core.classify_commitment(cal_g)},
                {"name": "Direct historical averages", "answer": core.classify_commitment(hur_g)},
                {"name": "Myopic Step 3 overhaul scaling", "answer": core.classify_commitment(myo3_g)},
                {"name": "Over-corrected all stages", "answer": core.classify_commitment(gen_g)},
            ],
            "perturbations": [
                {"input": "eta_rt +3.5%", "answer": core.classify_commitment({"ACR_2029": gates_gold["ACR_2029"] * 1.035})},
                {"input": "eta_rt -3.5%", "answer": core.classify_commitment({"ACR_2029": gates_gold["ACR_2029"] * 0.965})},
                {"input": "M_capture +3.5%", "answer": core.classify_commitment({"ACR_2029": gates_gold["ACR_2029"] * 1.035})},
                {"input": "M_capture -3.5%", "answer": core.classify_commitment({"ACR_2029": gates_gold["ACR_2029"] * 0.965})},
                {"input": "A_firm +3.5%", "answer": core.classify_commitment({"ACR_2029": gates_gold["ACR_2029"] * 1.035})},
                {"input": "A_firm -3.5%", "answer": core.classify_commitment({"ACR_2029": gates_gold["ACR_2029"] * 0.965})},
            ],
        },
        "factorial": {
            "golden_answer": call_gold,
            "reflex_route": {"answer": core.classify_commitment(rig_g)},
            "pairs": [
                {"steps": ["S1", "S2"], "answer": core.classify_commitment(drop12_g)},
                {"steps": ["S1", "S3"], "answer": core.classify_commitment(drop13_g)},
                {"steps": ["S2", "S3"], "answer": core.classify_commitment(drop23_g)},
            ],
            "judgments": [
                {
                    "id": "J1",
                    "name": "Overidentified HVDC 2SLS/GMM for eta_rt",
                    "kind": "stump",
                    "step": "S1",
                    "precedent": ["L114"],
                    "dropped": {"answer": core.classify_commitment(drop1_g), "results_moved": ["R2"]},
                    "alone": {"answer": core.classify_commitment(fix1_g), "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Nonparametric GPV Pay-As-Bid cost inversion for M_capture",
                    "kind": "stump",
                    "step": "S2",
                    "precedent": ["L151", "L09"],
                    "dropped": {"answer": core.classify_commitment(drop2_g), "results_moved": ["R3"]},
                    "alone": {"answer": core.classify_commitment(fix2_g), "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Structural Bellman NFXP/CCP equilibrium for A_firm",
                    "kind": "stump",
                    "step": "S3",
                    "precedent": ["N25"],
                    "dropped": {"answer": core.classify_commitment(drop3_g), "results_moved": ["R4"]},
                    "alone": {"answer": core.classify_commitment(fix3_g), "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Multi-stream nested JSON/FX/DST ETL conformation",
                    "kind": "reflex",
                    "precedent": ["R209", "R211"],
                },
            ],
        },
    }

    if write_files:
        with open(figures_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(figs, fh, indent=2)
            fh.write("\n")
        with open(effort_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(effort_doc, fh, indent=2)
            fh.write("\n")

    print(
        f"  Analysis complete: call={call_gold} | ACR={figs['acr_2029']:.4f} "
        f"(G1={figs['g1_energy_spread_cov']:.4f}, G2={figs['g2_firm_capture_yield']:.4f}) | "
        f"eta={figs['s1_eta_rt']:.4f} M={figs['s2_m_capture']:.4f} A={figs['s3_a_firm']:.4f} | "
        f"flips={cart_flips}/216"
    )
    return figs, effort_doc


if __name__ == "__main__":
    run_analysis()
