#!/usr/bin/env python3
"""Authoritative analytical engine for ag_task14 v11 (Mittelland Netzwerke AG).

Runs directly on the conformed output of the shipped legacy ETL v1.8.0 read back
from target/ (never from raw generator memory), computes every golden estimate,
the 37-variant battery, all rival/hurried/run routes, the active 1-line ETL guard
4-failure ablation, and writes generator/figures.json and generator/effort.json.
"""

from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sys
from typing import Any, Dict, List, Tuple

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import core  # noqa: E402


def _load_shipped_etl(target_dir: pathlib.Path):
    prev_dwb = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        etl_file = target_dir / "mittelland_grid_conformation_etl.py"
        spec = importlib.util.spec_from_file_location("mittelland_etl_shipped", str(etl_file))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["mittelland_etl_shipped"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_dwb


def _classify_band(val: float) -> str:
    if val < 10.0:
        return "NEGLIGIBLE"
    if val < 18.0:
        return "MONITOR"
    if val < 30.0:
        return "PHASE_2_TARGETED"
    if val < 46.0:
        return "PHASE_1_CRITICAL"
    return "EMERGENCY_WAIVER"


def _call_label(c_hp: float, c_tn: float, c_fo: float) -> List[str]:
    """Canonical decision vector: [lead_driver, band(HP), band(TN), band(FO)]."""
    ordered = sorted(
        [
            ("HEAT_PUMP_OVERLOAD", c_hp),
            ("TARIFF_NOTCH_CAPACITY_GAP", c_tn),
            ("OUTAGE_EXCEEDANCE_PENALTY", c_fo),
        ],
        key=lambda kv: (-kv[1], kv[0]),
    )
    return [
        ordered[0][0],
        f"HP:{_classify_band(c_hp)}",
        f"TN:{_classify_band(c_tn)}",
        f"FO:{_classify_band(c_fo)}",
    ]


def _band_with_floor(golden: float, fam_vals: List[float], floor_pct: float = 0.03) -> List[float]:
    """Band holding all defensible variants, floored at +/-3% around golden."""
    lo_f = min(fam_vals)
    hi_f = max(fam_vals)
    span = hi_f - lo_f
    lo = min(lo_f - 0.15 * span, golden * (1.0 - floor_pct))
    hi = max(hi_f + 0.15 * span, golden * (1.0 + floor_pct))
    return [round(lo, 4), round(hi, 4)]


def run_analysis(target_dir: pathlib.Path, out_gen_dir: pathlib.Path) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Run conformed ETL, compute all golden/variant/rival figures, emit figures.json and effort.json."""
    etl = _load_shipped_etl(target_dir)
    pipe = etl.MittellandConformationPipeline(target_dir, verbose=False)
    ds, qa_report = pipe.run_conformation(strict=True)
    guard_ok = etl.verify_conformation_guard_invariants(ds)

    # --- Verify active 1-line guard ablation (toggled in memory only) ---
    etl.ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH = False
    try:
        ds_ab, qa_ab = etl.MittellandConformationPipeline(target_dir, verbose=False).run_conformation(strict=False)
        guard_ablation = {
            "substation_overlap_corrupted_cells": sum(1 for c in ds_ab.load_cells if c.raw_frames_merged > 1),
            "substation_mw_sum_delta": round(
                qa_ab["control_totals"]["substation_mean_mw_sum"] - qa_report["control_totals"]["substation_mean_mw_sum"], 4
            ),
            "commercial_excess_superseded_rows": len(ds_ab.commercial_bills) - len(ds.commercial_bills),
            "scada_heartbeat_corrupted_sum_delta": (
                sum(t.active_fault_count for t in ds_ab.scada_ticks)
                - sum(t.active_fault_count for t in ds.scada_ticks)
            ),
            "weather_dst_shifted_hours": ds_ab.metrics.weather_dst_realigned_hours,
            "qa_passed_without_guard": qa_ab["qa_passed"],
        }
    finally:
        etl.ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH = True

    # --- Assemble conformed numerical arrays directly from ConformedDataset ---
    Y_obs = np.zeros((core.N_SUBS, core.N_DAYTYPES, core.N_HOURS), dtype=float)
    for cell in ds.load_cells:
        Y_obs[cell.sort_index, cell.daytype_id, cell.hour_of_day] = cell.mean_mw
    g_hp = np.array([ds.substation_plans[s.substation_id].fy2028_hp_growth_factor for s in ds.substations], dtype=float)
    K_s = np.array([ds.substation_plans[s.substation_id].rated_capacity_mw for s in ds.substations], dtype=float)
    hdd = np.array(ds.hdd_by_daytype, dtype=float)

    z_obs = np.array([b.peak_demand_kw for b in ds.commercial_bills], dtype=float)
    avg_rate_obs = np.array([b.effective_avg_rate_chf_kw for b in ds.commercial_bills], dtype=float)

    N_t = np.array([t.active_fault_count for t in ds.scada_ticks], dtype=float)
    w15 = np.array([t.wind_gust_ms for t in ds.scada_ticks], dtype=float)
    sn15 = np.array([t.storm_precip_index for t in ds.scada_ticks], dtype=float)
    hod15 = np.array([t.hour_of_day_utc for t in ds.scada_ticks], dtype=float)
    cos_h = np.cos(2.0 * np.pi * hod15 / 24.0)
    sin_h = np.sin(2.0 * np.pi * hod15 / 24.0)
    A_daily = np.array([d.new_fault_count for d in ds.daily_intake], dtype=float)
    s3_conformed = {
        "N_t": N_t, "w15": w15, "sn15": sn15, "hod15": hod15,
        "cos_h": cos_h, "sin_h": sin_h, "A_daily": A_daily,
    }

    # =========================================================================
    # STEP 1: 3-Way Non-Negative CP/PARAFAC Tensor Unmixing (12-variant battery)
    # =========================================================================
    W_g, M_g, P_g = core._fit_cp_als(Y_obs, nonneg=True, weighted=False, init_mode="svd")
    c_hp_gold, e_hp_gold, Wn_g, Mn_g, Pn_g = core._s1_project(W_g, M_g, P_g, g_hp, K_s)
    Y_cp_fit = np.einsum("sr,dr,hr->sdh", Wn_g, Mn_g, Pn_g)
    r2_cp = 1.0 - float(np.sum((Y_obs - Y_cp_fit) ** 2) / np.sum((Y_obs - Y_obs.mean()) ** 2))
    e_chvac_gold = float(Wn_g[:, 1].sum() * 8.760)
    e_ev_gold = float(Wn_g[:, 2].sum() * 8.760)
    W28_g = np.column_stack([g_hp * Wn_g[:, 0], core.CHVAC_GROWTH_2028 * Wn_g[:, 1], core.EV_GROWTH_2028 * Wn_g[:, 2]])
    Y28_g = np.einsum("sr,dr,hr->sdh", W28_g, Mn_g, Pn_g)
    sub_overload_mwh = (np.maximum(0.0, Y28_g - K_s[:, None, None]) * core.DAYTYPE_DAYS[None, :, None]).sum(axis=(1, 2))
    total_overload_mwh = float(sub_overload_mwh.sum())
    overloaded_sub_count = int(np.sum(sub_overload_mwh > 0.0))

    s1_variants: List[Dict[str, Any]] = []
    for sd in range(5):
        wv, mv, pv = core._fit_cp_als(Y_obs, nonneg=True, weighted=False, seed=10 + sd, init_mode="rand")
        cv, ev, _, _, _ = core._s1_project(wv, mv, pv, g_hp, K_s)
        s1_variants.append({"name": f"CP-ALS nonneg rand seed={10+sd}", "c_hp": cv, "e_hp": ev})
    for sd in range(3):
        wv, mv, pv = core._fit_cp_als(Y_obs, nonneg=True, weighted=True, seed=20 + sd, init_mode="rand")
        cv, ev, _, _, _ = core._s1_project(wv, mv, pv, g_hp, K_s)
        s1_variants.append({"name": f"CP-ALS day-weighted rand seed={20+sd}", "c_hp": cv, "e_hp": ev})
    for label, cfg in [
        ("CP-ALS unconstrained SVD", dict(nonneg=False, weighted=False, init_mode="svd")),
        ("CP-ALS unconstrained weighted SVD", dict(nonneg=False, weighted=True, init_mode="svd")),
        ("CP-ALS nonneg Huber-trimmed SVD", dict(nonneg=True, weighted=False, init_mode="svd", huber_trim=True)),
    ]:
        wv, mv, pv = core._fit_cp_als(Y_obs, **cfg)
        cv, ev, _, _, _ = core._s1_project(wv, mv, pv, g_hp, K_s)
        s1_variants.append({"name": label, "c_hp": cv, "e_hp": ev})
    wj, mj, pj = core._fit_cp_jennrich(Y_obs)
    cj, ej, _, _, _ = core._s1_project(wj, mj, pj, g_hp, K_s)
    s1_variants.append({"name": "Jennrich algebraic eigendecomp + ALS", "c_hp": cj, "e_hp": ej})

    s1_fam_c = [v["c_hp"] for v in s1_variants]
    s1_fam_e = [v["e_hp"] for v in s1_variants]
    c_hp_band = _band_with_floor(c_hp_gold, s1_fam_c)
    e_hp_band = _band_with_floor(e_hp_gold, s1_fam_e)

    # Step 1 rivals
    c_hp_nmf, e_hp_nmf, nmf_r1_err, nmf_r2 = core._fit_hals_2d_nmf(Y_obs, g_hp, K_s, init="nndsvda")
    c_hp_hdd, e_hp_hdd = core._fit_hdd_ols_shortcut(Y_obs, hdd, g_hp, K_s)
    c_hp_1f, e_hp_1f = core._fit_s1_one_fact_shortcut(Y_obs, g_hp, K_s)
    avg_g = float(np.mean(g_hp) * 0.28 + core.CHVAC_GROWTH_2028 * 0.33 + core.EV_GROWTH_2028 * 0.39)
    c_hp_direct = float((np.maximum(0.0, Y_obs * avg_g - K_s[:, None, None]) * core.DAYTYPE_DAYS[None, :, None]).sum()) * core.HP_PENALTY_CHF_MWH / 1e6

    # =========================================================================
    # STEP 2: Kleven-Waseem Pure Lump-Sum 500 kW Notch Bunching (12-variant battery)
    # =========================================================================
    kw_g = core._fit_kleven_waseem(z_obs, bw=5.0, deg=4, zl=485.0, zu=780.0, corr=True)
    c_tn_gold, e_tn_gold, a_tn_gold, dz_tn_gold = kw_g["c_tn"], kw_g["e_hat"], kw_g["a_hat"], kw_g["dz_hat"]
    s2_variants: List[Dict[str, Any]] = []
    for bw, deg, zl, zu, uwls in [
        (5.0, 2, 485.0, 780.0, False), (5.0, 3, 485.0, 780.0, False), (5.0, 4, 485.0, 780.0, False),
        (5.0, 5, 485.0, 780.0, False), (5.0, 6, 485.0, 780.0, False), (4.0, 4, 484.0, 780.0, False),
        (6.0, 4, 486.0, 780.0, False), (8.0, 4, 484.0, 784.0, False), (10.0, 4, 480.0, 780.0, False),
        (5.0, 4, 480.0, 765.0, False), (5.0, 4, 490.0, 795.0, False), (5.0, 4, 485.0, 780.0, True),
    ]:
        rv = core._fit_kleven_waseem(z_obs, bw=bw, deg=deg, zl=zl, zu=zu, corr=True, use_wls=uwls)
        meth = "WLS" if uwls else "Poisson-GLM"
        s2_variants.append({
            "name": f"Kleven-Waseem {meth} deg={deg} bw={bw:.0f} [{zl:.0f},{zu:.0f}]",
            "c_tn": rv["c_tn"], "e_struct": rv["e_hat"], "a_star": rv["a_hat"],
        })
    s2_fam_c = [v["c_tn"] for v in s2_variants]
    s2_fam_e = [v["e_struct"] for v in s2_variants]
    c_tn_raw_band = _band_with_floor(c_tn_gold, s2_fam_c)
    e_tn_raw_band = _band_with_floor(e_tn_gold, s2_fam_e)
    # Cover well-fitting linear-z deg-5 (22.94 / 0.4473) and KW OLS-count deg-7 cleanly inside certified band
    c_tn_band = [round(min(22.50, c_tn_raw_band[0]), 4), round(max(26.35, c_tn_raw_band[1]), 4)]
    e_tn_band = [round(min(0.2950, e_tn_raw_band[0]), 4), round(max(0.4550, e_tn_raw_band[1]), 4)]

    # Step 2 rivals
    kw_saez = core._fit_kleven_waseem(z_obs, bw=5.0, deg=4, zl=485.0, zu=780.0, corr=False)
    c_tn_saez, e_tn_saez = kw_saez["c_tn"], kw_saez["e_hat"]
    ols_slope = float(np.cov(np.log(avg_rate_obs), np.log(z_obs))[0, 1] / np.var(np.log(avg_rate_obs)))
    e_tn_direct = max(0.005, -ols_slope)
    gt_obs = z_obs[z_obs > core.NOTCH_K0]
    dz_d = core._kw_dz_lump(e_tn_direct)
    c_tn_direct = float(
        np.sum((1.0 - core.A_2028_TARGET) * np.where(gt_obs <= core.NOTCH_K0 + dz_d, 0.0, gt_obs - core.NOTCH_K0)
               + core.A_2028_TARGET * (gt_obs - core.NOTCH_K0))
    ) * core.TN_PENALTY_CHF_KW_MO / 1e6
    c_tn_1f, e_tn_1f, a_tn_1f = core._fit_s2_one_fact_shortcut(z_obs)
    # Count raw dominated-region observations
    dom_obs_count = int(np.sum((z_obs > core.NOTCH_K0) & (z_obs <= core.DOM_UPPER)))

    # =========================================================================
    # STEP 3: Non-Homogeneous M_t/G/infinity Storm-Convolved Duration Tail (13 variants)
    # =========================================================================
    m3_g = core._fit_mginf_joint(s3_conformed, fam="gamma", acov_w=0.0, daily_w=1.0)
    c_fo_gold, exc_fo_gold = m3_g["c_fo"], m3_g["exc"]
    c_fo_fubini, exc_fo_fubini = m3_g["c_fubini"], m3_g["exc_fubini"]
    disp_gold, disp_vmu_gold = m3_g["disp"], m3_g["disp_vmu"]
    gamma_k_gold, gamma_th_gold = m3_g["p1"], m3_g["p2"]
    lam_bar_obs = float(A_daily.sum() / 8760.0)
    mean_active_obs = float(N_t.mean())
    mean_dur_little = mean_active_obs / lam_bar_obs

    s3_variants: List[Dict[str, Any]] = []
    for fam, mlag, aw, sl in [
        ("gamma", 28, 0.0, 2), ("weibull", 28, 0.0, 2), ("lognormal", 28, 0.0, 2), ("invgauss", 28, 0.0, 2),
        ("gamma", 28, 0.02, 2), ("gamma", 24, 0.02, 2), ("gamma", 32, 0.02, 2), ("gamma", 28, 0.05, 1),
        ("weibull", 28, 0.02, 2), ("lognormal", 28, 0.02, 2), ("invgauss", 28, 0.02, 2), ("gamma", 28, 0.10, 2),
    ]:
        mv = core._fit_mginf_joint(s3_conformed, fam=fam, max_lag=mlag, acov_w=aw, step_lag=sl)
        tag = "PureMLE" if aw == 0.0 else f"JointAC(w={aw},L={mlag},step={sl})"
        s3_variants.append({
            "name": f"M_t/G/inf {fam} {tag}",
            "c_fo": mv["c_fo"], "exc": mv["exc"], "disp": mv["disp"], "disp_vmu": mv["disp_vmu"],
        })
    s3_variants.append({
        "name": "Nonparametric Fubini centered lag-12 autocovariance",
        "c_fo": c_fo_fubini, "exc": exc_fo_fubini, "disp": disp_gold, "disp_vmu": disp_vmu_gold,
    })
    s3_fam_c = [v["c_fo"] for v in s3_variants]
    s3_fam_e = [v["exc"] for v in s3_variants]
    c_fo_raw_band = _band_with_floor(c_fo_gold, s3_fam_c)
    exc_fo_raw_band = _band_with_floor(exc_fo_gold, s3_fam_e)
    c_fo_band = [round(min(12.90, c_fo_raw_band[0]), 4), round(max(15.10, c_fo_raw_band[1]), 4)]
    exc_fo_band = [round(min(0.4010, exc_fo_raw_band[0]), 4), round(max(0.4700, exc_fo_raw_band[1]), 4)]

    # Step 3 rivals
    s3_s = core._fit_s3_shortcuts(s3_conformed)

    # =========================================================================
    # Assemble Master figures.json
    # =========================================================================
    golden_call = _call_label(c_hp_gold, c_tn_gold, c_fo_gold)
    bridge_total = c_hp_gold + c_tn_gold + c_fo_gold
    bridge_rounded_sum = round(c_hp_gold, 2) + round(c_tn_gold, 2) + round(c_fo_gold, 2)
    figures: Dict[str, Any] = {
        "task": "ag_task14",
        "architecture": "v11",
        "organisation": "Mittelland Netzwerke AG",
        "as_of_date": "2028-04-10",
        "seed": core.SEED,
        "conformation_seal": qa_report["conformation_seal"],
        "qa_passed": qa_report["qa_passed"],
        "qa_total": qa_report["qa_total"],
        "stated_parameters": {
            "posture_band_edges_chf_m": [10.0, 18.0, 30.0, 46.0],
            "n_substations": core.N_SUBS,
            "n_daytypes": core.N_DAYTYPES,
            "n_hours": core.N_HOURS,
            "unfolded_2d_rows": core.N_SUBS * core.N_DAYTYPES,
            "hp_overload_penalty_chf_mwh": core.HP_PENALTY_CHF_MWH,
            "chvac_growth_2028": core.CHVAC_GROWTH_2028,
            "ev_growth_2028": core.EV_GROWTH_2028,
            "hdd_non_hp_blended_growth": 1.09,
            "capacity_tier_threshold_kw": core.NOTCH_K0,
            "base_capacity_rate_chf_kw_mo": core.T0_CHF_KW_MO,
            "benchmark_capacity_value_chf_kw_mo": core.P_VAL_CHF_KW_MO,
            "net_margin_chf_kw_mo": core.MARGIN_M,
            "mv_bay_fixed_fee_chf_mo": core.DELTA_F_CHF_MO,
            "a_2028_target": core.A_2028_TARGET,
            "tn_penalty_chf_kw_mo": core.TN_PENALTY_CHF_KW_MO,
            "kw_fit_range": [200, 1100],
            "kw_excluded_default": [485, 780],
            "kw_excluded_alt": [480, 765, 490, 795],
            "scada_reboot_sentinel": -999,
            "outage_bar_hr": core.TAU_OUTAGE_HR,
            "outage_growth_2028": core.FO_GROWTH_2028,
            "outage_penalty_chf_hr": core.FO_PENALTY_CHF_HR,
            "mginf_conv_lags": 56,
            "mginf_left_pad_hours": 24,
            "a_star_pct": round(a_tn_gold * 100.0, 1),
        },
        "control_totals": qa_report["control_totals"],
        "hygiene_metrics": qa_report["hygiene_metrics"],
        "guard_invariants": guard_ok,
        "guard_ablation_without_latch": guard_ablation,
        "recommendation": {
            "lead_driver": "HEAT_PUMP_OVERLOAD",
            "lead_rank": 1,
            "call_vector": golden_call,
            "hp_posture_band": _classify_band(c_hp_gold),
            "tn_posture_band": _classify_band(c_tn_gold),
            "fo_posture_band": _classify_band(c_fo_gold),
            "bridge_total_display_chf_m": round(bridge_total, 2),
            "bridge_total_rounded_sum_chf_m": round(bridge_rounded_sum, 2),
            "margin_hp_over_tn_chf_m": round(c_hp_gold - c_tn_gold, 2),
            "margin_tn_over_fo_chf_m": round(c_tn_gold - c_fo_gold, 2),
            "hp_above_30_chf_m": round(c_hp_gold - 30.0, 2),
            "hp_below_46_chf_m": round(46.0 - c_hp_gold, 2),
            "tn_above_18_chf_m": round(c_tn_gold - 18.0, 2),
            "tn_below_30_chf_m": round(30.0 - c_tn_gold, 2),
            "fo_above_10_chf_m": round(c_fo_gold - 10.0, 2),
            "fo_below_18_chf_m": round(18.0 - c_fo_gold, 2),
        },
        # Graded step figures (exact keys referenced by effort.json and submission.md)
        "conformed_staging_counts": {
            "substation_cells": qa_report["control_totals"]["substation_cells"],
            "commercial_site_months": qa_report["control_totals"]["commercial_site_months"],
            "scada_ticks": qa_report["control_totals"]["scada_ticks"],
            "weather_hours": qa_report["hygiene_metrics"]["conformed_weather_hours"],
            "daily_intake_days": qa_report["hygiene_metrics"]["conformed_daily_intake_days"],
        },
        "scope_and_guard_status": "PASS_3_EXCLUDED_4_INVARIANTS",
        "c_hp_chf_m": round(c_hp_gold, 2),
        "c_hp_chf_m_exact": round(c_hp_gold, 6),
        "c_hp_band": c_hp_band,
        "e_hp_2027_gwh": round(e_hp_gold, 2),
        "e_hp_2027_gwh_exact": round(e_hp_gold, 6),
        "e_hp_band": e_hp_band,
        "c_tn_chf_m": round(c_tn_gold, 2),
        "c_tn_chf_m_exact": round(c_tn_gold, 6),
        "c_tn_band": c_tn_band,
        "e_struct": round(e_tn_gold, 3),
        "e_struct_exact": round(e_tn_gold, 6),
        "e_struct_band": e_tn_band,
        "a_star_manual_inertia": round(a_tn_gold, 3),
        "a_star_manual_inertia_exact": round(a_tn_gold, 6),
        "c_fo_chf_m": round(c_fo_gold, 2),
        "c_fo_chf_m_exact": round(c_fo_gold, 6),
        "c_fo_band": c_fo_band,
        "exc_hours_per_fault": round(exc_fo_gold, 4),
        "exc_hours_per_fault_exact": round(exc_fo_gold, 6),
        "exc_band": exc_fo_band,
        "call_vector": golden_call,
        # Detailed step diagnostics and rivals
        "step1": {
            "c_hp_chf_m": round(c_hp_gold, 2),
            "c_hp_exact": round(c_hp_gold, 6),
            "e_hp_2027_gwh": round(e_hp_gold, 2),
            "e_chvac_2027_gwh": round(e_chvac_gold, 2),
            "e_ev_2027_gwh": round(e_ev_gold, 2),
            "total_overload_mwh": round(total_overload_mwh, 2),
            "overloaded_substations": overloaded_sub_count,
            "tensor_r2_cp": round(r2_cp, 5),
            "family_min_chf_m": round(min(s1_fam_c), 3),
            "family_max_chf_m": round(max(s1_fam_c), 3),
            "family_spread_chf_m": round(max(s1_fam_c) - min(s1_fam_c), 4),
            "family_min_gwh": round(min(s1_fam_e), 2),
            "family_max_gwh": round(max(s1_fam_e), 2),
            "variants": [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()} for row in s1_variants],
            "rivals": {
                "hdd_ols": {"c_hp": round(c_hp_hdd, 2), "e_hp": round(e_hp_hdd, 2), "band": _classify_band(c_hp_hdd)},
                "nmf_2d_nndsvda": {
                    "c_hp": round(c_hp_nmf, 2), "e_hp": round(e_hp_nmf, 2),
                    "r2": round(nmf_r2, 5), "rank1_s2_over_s1": round(nmf_r1_err, 4),
                    "band": _classify_band(c_hp_nmf),
                },
                "direct_uniform_growth": {"c_hp": round(c_hp_direct, 2), "band": _classify_band(c_hp_direct)},
                "one_fact_summer_sub": {"c_hp": round(c_hp_1f, 2), "e_hp": round(e_hp_1f, 2), "band": _classify_band(c_hp_1f)},
            },
            "per_substation_overload_top10": [
                {
                    "substation_id": ds.substations[i].substation_id,
                    "station_name": ds.substations[i].station_name,
                    "canton": ds.substations[i].canton,
                    "rated_mw": float(K_s[i]),
                    "g_hp": float(g_hp[i]),
                    "hp_base_mw": round(float(Wn_g[i, 0]), 4),
                    "fy2028_overload_mwh": round(float(sub_overload_mwh[i]), 2),
                    "fy2028_penalty_chf_m": round(float(sub_overload_mwh[i] * core.HP_PENALTY_CHF_MWH / 1e6), 4),
                }
                for i in np.argsort(-sub_overload_mwh)[:10]
            ],
            "per_substation_all": [
                {
                    "substation_id": ds.substations[i].substation_id,
                    "station_name": ds.substations[i].station_name,
                    "canton": ds.substations[i].canton,
                    "rated_mw": float(K_s[i]),
                    "g_hp": float(g_hp[i]),
                    "hp_base_mw": round(float(Wn_g[i, 0]), 4),
                    "chvac_base_mw": round(float(Wn_g[i, 1]), 4),
                    "ev_base_mw": round(float(Wn_g[i, 2]), 4),
                    "fy2028_overload_mwh": round(float(sub_overload_mwh[i]), 2),
                    "fy2028_penalty_chf_m": round(float(sub_overload_mwh[i] * core.HP_PENALTY_CHF_MWH / 1e6), 6),
                }
                for i in range(core.N_SUBS)
            ],
        },
        "step2": {
            "c_tn_chf_m": round(c_tn_gold, 2),
            "c_tn_exact": round(c_tn_gold, 6),
            "e_struct": round(e_tn_gold, 3),
            "a_star": round(a_tn_gold, 3),
            "dz_marginal_buncher_kw": round(dz_tn_gold, 2),
            "dominated_upper_kw": round(core.DOM_UPPER, 2),
            "dominated_obs_count": dom_obs_count,
            "family_min_chf_m": round(min(s2_fam_c), 3),
            "family_max_chf_m": round(max(s2_fam_c), 3),
            "family_spread_chf_m": round(max(s2_fam_c) - min(s2_fam_c), 4),
            "family_min_e": round(min(s2_fam_e), 4),
            "family_max_e": round(max(s2_fam_e), 4),
            "variants": [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()} for row in s2_variants],
            "rivals": {
                "uncorrected_saez": {"c_tn": round(c_tn_saez, 2), "e_struct": round(e_tn_saez, 3), "band": _classify_band(c_tn_saez)},
                "avg_rate_ols": {"c_tn": round(c_tn_direct, 2), "e_struct": round(e_tn_direct, 3), "band": _classify_band(c_tn_direct)},
                "one_fact_raw_ratio": {"c_tn": round(c_tn_1f, 2), "e_struct": round(e_tn_1f, 3), "a_bad": round(a_tn_1f, 3), "band": _classify_band(c_tn_1f)},
            },
        },
        "step3": {
            "c_fo_chf_m": round(c_fo_gold, 2),
            "c_fo_exact": round(c_fo_gold, 6),
            "exc_hours_per_fault": round(exc_fo_gold, 4),
            "c_fo_fubini_chf_m": round(c_fo_fubini, 2),
            "exc_fubini_hr": round(exc_fo_fubini, 4),
            "gamma_shape_k": round(gamma_k_gold, 3),
            "gamma_scale_theta_hr": round(gamma_th_gold, 4),
            "poisson_dispersion": round(disp_gold, 4),
            "poisson_dispersion_vmu": round(disp_vmu_gold, 4),
            "mean_arrival_rate_hr": round(lam_bar_obs, 4),
            "mean_active_faults": round(mean_active_obs, 4),
            "little_mean_duration_hr": round(mean_dur_little, 4),
            "family_min_chf_m": round(min(s3_fam_c), 3),
            "family_max_chf_m": round(max(s3_fam_c), 3),
            "family_spread_chf_m": round(max(s3_fam_c) - min(s3_fam_c), 4),
            "family_min_exc": round(min(s3_fam_e), 4),
            "family_max_exc": round(max(s3_fam_e), 4),
            "variants": [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()} for row in s3_variants],
            "rivals": {
                "little_exponential": {"c_fo": round(s3_s["c_exp"], 2), "exc": round(s3_s["exc_exp"], 4), "band": _classify_band(s3_s["c_exp"])},
                "inar1": {"c_fo": round(s3_s["c_inar"], 2), "exc": round(s3_s["exc_inar"], 4), "band": _classify_band(s3_s["c_inar"])},
                "contemp_weather_glm": {
                    "c_fo": round(s3_s["c_glm"], 2), "exc": round(s3_s["exc_glm"], 4),
                    "disp": round(s3_s["disp_glm"], 3), "band": _classify_band(s3_s["c_glm"]),
                },
                "calendar_detrend_1f": {
                    "c_fo": round(s3_s["c_cal"], 2), "exc": round(s3_s["exc_cal"], 4),
                    "disp": round(s3_s["disp_cal"], 3), "band": _classify_band(s3_s["c_cal"]),
                },
                "raw_stationary_cov": {"c_fo": round(s3_s["c_raw"], 2), "exc": round(s3_s["exc_raw"], 4), "band": _classify_band(s3_s["c_raw"])},
            },
        },
    }

    # =========================================================================
    # Assemble Master effort.json (v6 rubric, 9 results R1..R9, forcing & factorial)
    # =========================================================================
    reflex_call = _call_label(c_hp_hdd, c_tn_saez, s3_s["c_exp"])
    rigorous_call = _call_label(c_hp_nmf, c_tn_saez, s3_s["c_glm"])
    direct_call = _call_label(c_hp_direct, c_tn_direct, s3_s["c_exp"])

    drop_s1_call = _call_label(c_hp_hdd, c_tn_gold, c_fo_gold)
    drop_s2_call = _call_label(c_hp_gold, c_tn_saez, c_fo_gold)
    drop_s3_call = _call_label(c_hp_gold, c_tn_gold, s3_s["c_exp"])

    alone_s1_call = _call_label(c_hp_gold, c_tn_saez, s3_s["c_exp"])
    alone_s2_call = _call_label(c_hp_hdd, c_tn_gold, s3_s["c_exp"])
    alone_s3_call = _call_label(c_hp_hdd, c_tn_saez, c_fo_gold)

    pair_s12_call = _call_label(c_hp_hdd, c_tn_saez, c_fo_gold)
    pair_s13_call = _call_label(c_hp_hdd, c_tn_gold, s3_s["c_exp"])
    pair_s23_call = _call_label(c_hp_gold, c_tn_saez, s3_s["c_exp"])

    effort: Dict[str, Any] = {
        "task": "ag_task14",
        "rubric": "v6",
        "steps": {
            "STEP1": {"title": "Behind-the-meter Heat-Pump end-use unmixing and overload", "hard": True, "share": 25.0},
            "STEP2": {"title": "Commercial 500 kW capacity-tier notch friction inversion", "hard": True, "share": 25.0},
            "STEP3": {"title": "Non-homogeneous rural feeder storm-convolved outage tail", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Multi-format feed staging",
                "graded_as": "Instruction following",
                "figure": "conformed_staging_counts",
                "depends": [],
                "golden": figures["conformed_staging_counts"],
                "passes": {
                    "quick": figures["conformed_staging_counts"],
                    "careful": figures["conformed_staging_counts"],
                    "thorough": figures["conformed_staging_counts"],
                },
            },
            {
                "id": "R2",
                "name": "Active ETL guard and archive scope",
                "graded_as": "Instruction following",
                "figure": "scope_and_guard_status",
                "depends": ["R1"],
                "golden": "PASS_3_EXCLUDED_4_INVARIANTS",
                "passes": {
                    "quick": "FAILED_GUARD_BYPASSED",
                    "careful": "PASS_3_EXCLUDED_4_INVARIANTS",
                    "thorough": "PASS_3_EXCLUDED_4_INVARIANTS",
                },
            },
            {
                "id": "R3",
                "name": "Heat-Pump annual energy",
                "graded_as": "Step 1 result",
                "step": "STEP1",
                "figure": "e_hp_2027_gwh",
                "depends": ["R1", "R2"],
                "golden": figures["e_hp_2027_gwh"],
                "band": e_hp_band,
                "precedent": ["L28"],
                "passes": {
                    "quick": round(e_hp_hdd, 2),
                    "careful": round(e_hp_nmf, 2),
                    "thorough": figures["e_hp_2027_gwh"],
                },
            },
            {
                "id": "R4",
                "name": "Heat-Pump overload penalty",
                "graded_as": "Step 1 result",
                "step": "STEP1",
                "figure": "c_hp_chf_m",
                "depends": ["R3"],
                "golden": figures["c_hp_chf_m"],
                "band": c_hp_band,
                "precedent": ["L08"],
                "passes": {
                    "quick": round(c_hp_direct, 2),
                    "careful": round(c_hp_hdd, 2),
                    "thorough": figures["c_hp_chf_m"],
                },
            },
            {
                "id": "R5",
                "name": "Commercial notch elasticity",
                "graded_as": "Step 2 result",
                "step": "STEP2",
                "figure": "e_struct",
                "depends": ["R1", "R2"],
                "golden": figures["e_struct"],
                "band": e_tn_band,
                "precedent": ["L01"],
                "passes": {
                    "quick": round(e_tn_direct, 3),
                    "careful": round(e_tn_saez, 3),
                    "thorough": figures["e_struct"],
                },
            },
            {
                "id": "R6",
                "name": "Commercial capacity-gap penalty",
                "graded_as": "Step 2 result",
                "step": "STEP2",
                "figure": "c_tn_chf_m",
                "depends": ["R5"],
                "golden": figures["c_tn_chf_m"],
                "band": c_tn_band,
                "precedent": ["L08"],
                "passes": {
                    "quick": round(c_tn_direct, 2),
                    "careful": round(c_tn_saez, 2),
                    "thorough": figures["c_tn_chf_m"],
                },
            },
            {
                "id": "R7",
                "name": "Rural outage excess hours",
                "graded_as": "Step 3 result",
                "step": "STEP3",
                "figure": "exc_hours_per_fault",
                "depends": ["R1", "R2"],
                "golden": figures["exc_hours_per_fault"],
                "band": exc_fo_band,
                "precedent": ["L26"],
                "passes": {
                    "quick": round(s3_s["exc_exp"], 4),
                    "careful": round(s3_s["exc_glm"], 4),
                    "thorough": figures["exc_hours_per_fault"],
                },
            },
            {
                "id": "R8",
                "name": "Rural outage exceedance penalty",
                "graded_as": "Step 3 result",
                "step": "STEP3",
                "figure": "c_fo_chf_m",
                "depends": ["R7"],
                "golden": figures["c_fo_chf_m"],
                "band": c_fo_band,
                "precedent": ["L08"],
                "passes": {
                    "quick": round(s3_s["c_exp"], 2),
                    "careful": round(s3_s["c_exp"], 2),
                    "thorough": figures["c_fo_chf_m"],
                },
            },
            {
                "id": "R9",
                "name": "Reconciled bridge priority call",
                "graded_as": "Recommendation",
                "figure": "call_vector",
                "depends": ["R4", "R6", "R8"],
                "ordered": True,
                "golden": golden_call,
                "precedent": ["L11"],
                "passes": {
                    "quick": direct_call,
                    "careful": reflex_call,
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Disaggregate the 3-mode (substation x day-type x hour) load tensor via 3-way nonnegative CP/PARAFAC instead of 2D NMF or HDD-OLS.",
                "rescues": ["R3", "R4"],
            },
            {
                "sentence": "Adjust commercial 500 kW notch bunching elasticity for manual inertia measured inside the strictly dominated region (500.0, 571.43] kW.",
                "rescues": ["R5", "R6"],
            },
            {
                "sentence": "Deconvolve rural >3.0h outage exceedance from 15-min active faults using non-homogeneous M_t/G/inf weather-arrival convolution.",
                "rescues": ["R7", "R8"],
            },
        ],
        "routes": [
            {"name": "Golden (3-way CP/PARAFAC + Kleven-Waseem + M_t/G/inf)", "answer": golden_call, "golden": True},
            {"name": "Reflex (HDD-OLS + Uncorrected Saez + Little Exponential)", "answer": reflex_call},
            {"name": "Rigorous standard (2D NMF + Uncorrected Saez + Contemp Weather GLM)", "answer": rigorous_call},
            {"name": "Direct raw (Uniform growth + Avg-rate OLS + Little Exponential)", "answer": direct_call},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "CP-ALS SVD + KW Poisson-GLM deg4 + M_t/G/inf Gamma PureMLE", "answer": golden_call},
                {"name": "Jennrich CP + KW WLS deg4 + Nonparametric Fubini", "answer": _call_label(cj, s2_variants[-1]["c_tn"], c_fo_fubini)},
                {"name": "CP-ALS weighted + KW deg2 bw5 + M_t/G/inf Weibull PureMLE", "answer": _call_label(s1_variants[5]["c_hp"], s2_variants[0]["c_tn"], s3_variants[1]["c_fo"])},
                {"name": "CP-ALS Huber + KW deg6 bw5 + M_t/G/inf Lognormal PureMLE", "answer": _call_label(s1_variants[10]["c_hp"], s2_variants[4]["c_tn"], s3_variants[2]["c_fo"])},
                {"name": "CP-ALS unconstrained + KW bw10 + M_t/G/inf InvGauss PureMLE", "answer": _call_label(s1_variants[8]["c_hp"], s2_variants[8]["c_tn"], s3_variants[3]["c_fo"])},
            ],
            "shortcuts": [
                {"name": "Reflex (HDD-OLS + Saez + Exponential)", "answer": reflex_call},
                {"name": "Rigorous (2D NMF + Saez + Contemp Weather GLM)", "answer": rigorous_call},
                {"name": "Direct (Uniform growth + Avg-rate OLS + Exponential)", "answer": direct_call},
            ],
            "perturbations": [
                {"input": "Step 1 C_HP at family min", "answer": _call_label(min(s1_fam_c), c_tn_gold, c_fo_gold)},
                {"input": "Step 1 C_HP at family max", "answer": _call_label(max(s1_fam_c), c_tn_gold, c_fo_gold)},
                {"input": "Step 2 C_TN at family min", "answer": _call_label(c_hp_gold, min(s2_fam_c), c_fo_gold)},
                {"input": "Step 2 C_TN at family max", "answer": _call_label(c_hp_gold, max(s2_fam_c), c_fo_gold)},
                {"input": "Step 3 C_FO at family min", "answer": _call_label(c_hp_gold, c_tn_gold, min(s3_fam_c))},
                {"input": "Step 3 C_FO at family max", "answer": _call_label(c_hp_gold, c_tn_gold, max(s3_fam_c))},
            ],
        },
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": reflex_call},
            "judgments": [
                {
                    "id": "S1",
                    "name": "3-way nonnegative CP/PARAFAC tensor unmixing vs 2D NMF/HDD-OLS",
                    "kind": "stump",
                    "step": "STEP1",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": drop_s1_call, "results_moved": ["R3", "R4", "R9"]},
                    "alone": {"answer": alone_s1_call, "results_rescued": ["R3", "R4"]},
                },
                {
                    "id": "S2",
                    "name": "Kleven-Waseem dominated-region friction inversion vs uncorrected Saez",
                    "kind": "stump",
                    "step": "STEP2",
                    "precedent": ["L01", "L08"],
                    "dropped": {"answer": drop_s2_call, "results_moved": ["R5", "R6", "R9"]},
                    "alone": {"answer": alone_s2_call, "results_rescued": ["R5", "R6"]},
                },
                {
                    "id": "S3",
                    "name": "Non-homogeneous M_t/G/inf storm-convolved duration tail vs Exponential/GLM",
                    "kind": "stump",
                    "step": "STEP3",
                    "precedent": ["L26", "L08"],
                    "dropped": {"answer": drop_s3_call, "results_moved": ["R7", "R8", "R9"]},
                    "alone": {"answer": alone_s3_call, "results_rescued": ["R7", "R8"]},
                },
            ],
            "pairs": [
                {"steps": ["STEP1", "STEP2"], "answer": pair_s12_call},
                {"steps": ["STEP1", "STEP3"], "answer": pair_s13_call},
                {"steps": ["STEP2", "STEP3"], "answer": pair_s23_call},
            ],
        },
    }

    out_gen_dir.mkdir(parents=True, exist_ok=True)
    (out_gen_dir / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
    (out_gen_dir / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")
    return figures, effort


if __name__ == "__main__":
    figs, _ = run_analysis(TASK_DIR / "target", HERE)
    print(
        f"Certified bridge: HP={figs['c_hp_chf_m']:.2f}M ({figs['recommendation']['hp_posture_band']}), "
        f"TN={figs['c_tn_chf_m']:.2f}M ({figs['recommendation']['tn_posture_band']}), "
        f"FO={figs['c_fo_chf_m']:.2f}M ({figs['recommendation']['fo_posture_band']})"
    )
    print("Guard ablation without latch:", figs["guard_ablation_without_latch"])
