#!/usr/bin/env python3
"""
analysis.py -- Reads ONLY from target/ (conformed strictly per SAP-2027),
runs all Architecture 19 golden estimators, variant batteries, shortcuts, and
falsification checks, and writes generator/figures.json and generator/effort.json
from the exact same computed objects.
"""
import csv
import json
import sqlite3
from pathlib import Path

import numpy as np
import openpyxl

import core


def load_ratified_tracks(target_dir):
    wb = openpyxl.load_workbook(Path(target_dir) / "deployment_tracks_2027.xlsx", data_only=True)
    ws = wb["Ratified_Nov2026"]
    compute_lines = [float(ws["D6"].value), float(ws["D7"].value)]
    reserve_lines = [float(ws["D13"].value), float(ws["D14"].value)]
    annual_windows = int(ws["B20"].value)
    unit_penalty_m = float(ws["B21"].value)
    exposure_mult_m = float(ws["B22"].value)
    c_risk = float(ws["B23"].value)
    c_burst = float(ws["B24"].value)
    return {
        "compute_lines": compute_lines,
        "reserve_lines": reserve_lines,
        "tier1_fund_m": float(ws["E13"].value),
        "tier2_fund_m": float(ws["E14"].value),
        "annual_windows": annual_windows,
        "unit_penalty_m": unit_penalty_m,
        "exposure_mult_m": exposure_mult_m,
        "c_risk": c_risk,
        "c_burst": c_burst,
    }


def load_step1_conformed(target_dir):
    reg_path = Path(target_dir) / "pipeline_registry_2026.tsv"
    prof_path = Path(target_dir) / "pipeline_cycle_profiles_2026.csv"

    raw_reg = []
    with reg_path.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            raw_reg.append(r)

    latest = {}
    for r in raw_reg:
        rid = r["run_id"]
        rev = int(r["run_revision"])
        if rid not in latest or rev > int(latest[rid]["run_revision"]):
            latest[rid] = r

    completed = {rid: r for rid, r in latest.items() if r["run_status"] == "COMPLETED"}
    aborted_n = sum(1 for r in latest.values() if r["run_status"] == "ABORTED")
    superseded_n = len(raw_reg) - len(latest)

    run_order = sorted(completed.keys())
    idx_map = {rid: i for i, rid in enumerate(run_order)}
    N1, T1 = len(run_order), 60
    Y_obs = np.full((N1, T1), np.nan, dtype=float)
    Y_total = np.full((N1, T1), np.nan, dtype=float)
    t_grid = np.zeros(T1, dtype=float)
    raw_prof_rows = 0
    kept_prof_rows = 0

    with prof_path.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_prof_rows += 1
            rid = r["run_id"]
            if rid not in completed:
                continue
            if int(r["run_revision"]) != int(completed[rid]["run_revision"]):
                continue
            i = idx_map[rid]
            t = int(r["step_idx"])
            tot = float(r["total_cu"])
            sb = float(completed[rid]["standby_cu"])
            Y_total[i, t] = tot
            Y_obs[i, t] = tot - sb
            t_grid[t] = float(r["cycle_frac"])
            kept_prof_rows += 1

    assert not np.any(np.isnan(Y_obs)), "Missing active_cu cells in conformed Step 1 matrix"
    s_dense = np.linspace(0.0, 1.0, 1001)
    obs_mean = float(np.mean(Y_obs))
    return {
        "Y_obs": Y_obs,
        "Y_total": Y_total,
        "t_grid": t_grid,
        "s_dense": s_dense,
        "obs_mean": obs_mean,
        "counts": {
            "raw_registry_rows": len(raw_reg),
            "unique_runs": len(latest),
            "completed_runs": N1,
            "aborted_runs": aborted_n,
            "superseded_revisions": superseded_n,
            "raw_profile_rows": raw_prof_rows,
            "conformed_profile_rows": kept_prof_rows,
        },
    }


def load_step2_conformed(target_dir, tracks):
    reg_doc = json.loads((Path(target_dir) / "clearing_stream_registry_2026.json").read_text(encoding="utf-8"))
    all_streams = reg_doc["streams"]
    active_map = {s["stream_id"]: s for s in all_streams if s["stream_status"] == "ACTIVE_PRODUCTION"}
    excluded_streams = len(all_streams) - len(active_map)
    T_hor = float(reg_doc["monitoring_window_hours"])
    c_thr = float(tracks["c_risk"])

    dedup = {}
    raw_rows = 0
    excl_stream_rows = 0
    dup_dropped = 0
    with (Path(target_dir) / "adaptive_risk_monitor_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_rows += 1
            sid = r["stream_id"]
            if sid not in active_map:
                excl_stream_rows += 1
                continue
            key = (sid, int(r["event_seq"]))
            ing = r["ingest_utc"]
            if key in dedup:
                dup_dropped += 1
                if ing > dedup[key][2]:
                    dedup[key] = (float(r["obs_hour"]), float(r["risk_index"]), ing)
            else:
                dedup[key] = (float(r["obs_hour"]), float(r["risk_index"]), ing)

    by_stream = {sid: [] for sid in active_map}
    for (sid, seq), (oh, rx, _) in dedup.items():
        by_stream[sid].append((seq, oh, rx))

    all_x, all_xp, all_dt = [], [], []
    first_x, first_t, last_x, last_rem = [], [], [], []
    zero_obs_streams = 0
    stream_rates, stream_exc = [], []
    locf_p_num = locf_ex_num = locf_den = 0.0
    trap_p_num = trap_ex_num = trap_den = 0.0
    grid_vals = []

    for sid in sorted(active_map.keys()):
        recs = sorted(by_stream[sid], key=lambda x: x[0])
        if not recs:
            zero_obs_streams += 1
            continue
        ts = np.array([x[1] for x in recs], dtype=float)
        vals = np.array([x[2] for x in recs], dtype=float)
        first_t.append(ts[0])
        first_x.append(vals[0])
        last_x.append(vals[-1])
        last_rem.append(T_hor - ts[-1])
        stream_rates.append(float(np.mean(vals > c_thr)))
        stream_exc.append(float(np.mean(np.maximum(0.0, vals - c_thr))))
        if len(recs) >= 2:
            dts = np.diff(ts)
            ind_p = (vals[:-1] > c_thr).astype(float)
            ind_c = (vals[1:] > c_thr).astype(float)
            exc_p = np.maximum(0.0, vals[:-1] - c_thr)
            exc_c = np.maximum(0.0, vals[1:] - c_thr)
            locf_p_num += float(np.sum(dts * ind_p))
            locf_ex_num += float(np.sum(dts * exc_p))
            locf_den += float(np.sum(dts))
            trap_p_num += float(np.sum(dts * 0.5 * (ind_p + ind_c)))
            trap_ex_num += float(np.sum(dts * 0.5 * (exc_p + exc_c)))
            trap_den += float(np.sum(dts))
            t_u = np.arange(np.ceil(ts[0]), np.floor(ts[-1]) + 1e-9, 1.0)
            if len(t_u) > 0:
                grid_vals.append(np.interp(t_u, ts, vals))
            all_x.append(vals[1:])
            all_xp.append(vals[:-1])
            all_dt.append(dts)

    all_x = np.concatenate(all_x)
    all_xp = np.concatenate(all_xp)
    all_dt = np.concatenate(all_dt)
    first_x = np.array(first_x)
    first_t = np.array(first_t)
    last_x = np.array(last_x)
    last_rem = np.array(last_rem)
    obs_all = np.concatenate([first_x, all_x])
    grid_all = np.concatenate(grid_vals)

    return {
        "M_streams": len(active_map),
        "T_horizon": T_hor,
        "all_x": all_x,
        "all_xp": all_xp,
        "all_dt": all_dt,
        "first_x": first_x,
        "first_t": first_t,
        "last_x": last_x,
        "last_rem": last_rem,
        "obs_all": obs_all,
        "zero_obs_streams": zero_obs_streams,
        "rivals_pre": {
            "raw_emp": (float(np.mean(obs_all > c_thr)), float(np.mean(np.maximum(0.0, obs_all - c_thr)))),
            "stream_mean": (float(np.mean(stream_rates)), float(np.mean(stream_exc))),
            "locf_gap": (locf_p_num / locf_den, locf_ex_num / locf_den),
            "trapezoid": (trap_p_num / trap_den, trap_ex_num / trap_den),
            "hourly_interp": (float(np.mean(grid_all > c_thr)), float(np.mean(np.maximum(0.0, grid_all - c_thr)))),
        },
        "counts": {
            "total_registry_streams": len(all_streams),
            "active_production_streams": len(active_map),
            "excluded_streams": excluded_streams,
            "zero_event_active_streams": zero_obs_streams,
            "raw_monitor_rows": raw_rows,
            "excluded_stream_rows": excl_stream_rows,
            "duplicate_retransmissions_dropped": dup_dropped,
            "conformed_active_events": len(obs_all),
            "conformed_transitions": len(all_dt),
        },
    }


def load_step3_conformed(target_dir, tracks):
    # Read SQLite restatements first (keep latest FINALIZED audit_version per interval_idx)
    db_path = Path(target_dir) / "clearing_buffer_audit_2026.sqlite"
    conn = sqlite3.connect(str(db_path))
    aud_rows = conn.execute(
        "SELECT interval_idx, audit_version, settled_buffered_load_cu, audit_status FROM interval_load_restatements;"
    ).fetchall()
    conn.close()

    latest_aud = {}
    for idx, ver, val_cu, st in aud_rows:
        if idx not in latest_aud or ver > latest_aud[idx][0]:
            latest_aud[idx] = (ver, float(val_cu), st)
    final_restatements = {idx: v[1] for idx, v in latest_aud.items() if v[2] == "FINALIZED"}
    superseded_aud = len(aud_rows) - len(final_restatements)

    cutover_iso = "2026-08-01T00:00:00Z"
    prod_map = {}
    raw_rows = 0
    shadow_dropped = 0
    pre_aug_scaled = 0
    with (Path(target_dir) / "buffered_settlement_load_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_rows += 1
            if r["record_channel"] != "PRODUCTION":
                shadow_dropped += 1
                continue
            idx = int(r["interval_idx"])
            val = float(r["buffered_load"])
            if r["interval_utc"] < cutover_iso:
                val /= 10.0
                pre_aug_scaled += 1
            prod_map[idx] = val

    T = len(prod_map)
    Y = np.array([prod_map[i] for i in range(T)], dtype=float)
    restated_applied = 0
    for idx, val_cu in final_restatements.items():
        if 0 <= idx < T:
            Y[idx] = val_cu
            restated_applied += 1

    Yc = Y - np.mean(Y)
    v0 = float(np.dot(Yc, Yc) / T)
    acfs = {f"lag_{k}": float(np.dot(Yc[: T - k], Yc[k:]) / (T * v0)) for k in range(1, 6)}

    return {
        "Y": Y,
        "T": T,
        "acfs": acfs,
        "counts": {
            "raw_load_rows": raw_rows,
            "shadow_replay_dropped": shadow_dropped,
            "production_intervals": T,
            "pre_aug_decicu_normalized": pre_aug_scaled,
            "raw_audit_rows": len(aud_rows),
            "superseded_prelim_audits": superseded_aud,
            "restated_intervals_applied": restated_applied,
        },
    }


def classify_mandate(kappa, exposure_m, tracks):
    c_lo, c_hi = tracks["compute_lines"]
    r_lo, r_hi = tracks["reserve_lines"]
    if kappa < c_lo:
        posture, p_code = "Standard Compute", "CP-0"
    elif kappa < c_hi:
        posture, p_code = "Burst-Elastic Compute", "CP-1"
    else:
        posture, p_code = "Dedicated-Peak Compute", "CP-2"

    if exposure_m < r_lo:
        reserve, r_code, fund_m, status = "Tier-1 Standard Reserve", "RT-1", tracks["tier1_fund_m"], "AUTHORIZED"
    elif exposure_m < r_hi:
        reserve, r_code, fund_m, status = "Tier-2 Elevated SLA Reserve", "RT-2", tracks["tier2_fund_m"], "AUTHORIZED"
    else:
        reserve, r_code, fund_m, status = "Tier-3 Containment / Hold", "RT-3", 0.0, "HELD_IN_CONTAINMENT"

    return {
        "rollout_status": status,
        "compute_posture_code": p_code,
        "compute_posture": posture,
        "reserve_tier_code": r_code,
        "reserve_tier": reserve,
        "funded_reserve_aud_m": fund_m,
        "call_label": f"{status} | {posture} | {reserve}",
    }


def _band_like_corelib(val, fam_vals, floor_frac=0.03):
    fmin, fmax = float(min(fam_vals)), float(max(fam_vals))
    pad = 0.25 * (fmax - fmin)
    lo = min(fmin - pad, val * (1.0 - floor_frac))
    hi = max(fmax + pad, val * (1.0 + floor_frac))
    return [float(lo), float(hi)]


def run_analysis(task_dir):
    task_dir = Path(task_dir)
    target_dir = task_dir / "target"
    tracks = load_ratified_tracks(target_dir)

    w1 = load_step1_conformed(target_dir)
    w2 = load_step2_conformed(target_dir, tracks)
    w3 = load_step3_conformed(target_dir, tracks)

    # ---------------- STEP 1 (16 honest variants + rivals) ----------------
    s1_primary = core.fit_warped_fpca_em(
        w1["Y_obs"], w1["t_grid"], w1["s_dense"],
        basis_kind="rbf", n_basis=26, pen=0.30, n_la=31, n_c=11, n_iter=45,
    )
    s1_variants = [("rbf26_pen03", s1_primary["peak"], s1_primary["kappa"])]
    for label, kw in [
        ("rbf22_pen03", dict(basis_kind="rbf", n_basis=22, pen=0.30, n_iter=45)),
        ("rbf30_pen03", dict(basis_kind="rbf", n_basis=30, pen=0.30, n_iter=45)),
        ("rbf26_pen06", dict(basis_kind="rbf", n_basis=26, pen=0.60, n_iter=45)),
        ("rbf26_pen015", dict(basis_kind="rbf", n_basis=26, pen=0.15, n_iter=45)),
        ("rbf26_grid37x13", dict(basis_kind="rbf", n_basis=26, pen=0.30, n_la=37, n_c=13, n_iter=40)),
        ("rbf26_grid25x9", dict(basis_kind="rbf", n_basis=26, pen=0.30, n_la=25, n_c=9, n_iter=45)),
        ("rbf26_corr", dict(basis_kind="rbf", n_basis=26, pen=0.30, allow_corr=True, n_iter=45)),
        ("bspline20", dict(basis_kind="bspline", n_basis=20, pen=0.30, n_iter=45)),
        ("bspline16", dict(basis_kind="bspline", n_basis=16, pen=0.30, n_iter=45)),
        ("cosine22", dict(basis_kind="cosine", n_basis=22, pen=1.0, n_iter=45)),
        ("power_wide", dict(basis_kind="rbf", n_basis=26, pen=0.30, warp_family="power_wide", n_iter=45)),
        ("npmle_free_prior", dict(basis_kind="rbf", n_basis=26, pen=0.30, free_prior=True, n_iter=45)),
        ("rbf26_extended", dict(basis_kind="rbf", n_basis=26, pen=0.30, extended_rbf=True, n_iter=45)),
        ("logit_warp", dict(basis_kind="rbf", n_basis=26, pen=0.30, warp_family="logit", n_iter=45)),
    ]:
        r = core.fit_warped_fpca_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"], **kw)
        s1_variants.append((label, r["peak"], r["kappa"]))
    r_param = core.fit_parametric_2bump_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"])
    s1_variants.append(("param_2bump", r_param["peak"], r_param["kappa"]))

    s1_rivals = core.fit_step1_rivals(w1)
    agg_resid_sd = float(np.sqrt(np.mean((w1["Y_obs"] - np.mean(w1["Y_obs"], axis=0, keepdims=True)) ** 2)))

    # ---------------- STEP 2 (13 FK Killed-OU variants + rivals) ----------------
    s2 = core.fit_step2_all(w2)

    # ---------------- STEP 3 (16 NMP buffer deconvolution variants + rivals) ----------------
    s3 = core.fit_step3_all(w3)

    # ---------------- COMBINE & BANDS ----------------
    p1_g, k1_g = float(s1_primary["peak"]), float(s1_primary["kappa"])
    p2_g, ex2_g = float(s2["golden"]["p_stat"]), float(s2["golden"]["ex_stat"])
    p3_g, ex3_g = float(s3["golden"]["p_emp"]), float(s3["golden"]["ex_emp"])

    def sla_exp(p_stat, ex_burst):
        return float(tracks["exposure_mult_m"] * p_stat * ex_burst)

    exp_g = sla_exp(p2_g, ex3_g)
    mandate_g = classify_mandate(k1_g, exp_g, tracks)

    fam_p1 = [float(v[1]) for v in s1_variants]
    fam_k1 = [float(v[2]) for v in s1_variants]
    fam_p2 = [float(v[1]) for v in s2["variants"]]
    fam_ex2 = [float(v[2]) for v in s2["variants"]]
    fam_p3 = [float(v[1]) for v in s3["variants"]]
    fam_ex3 = [float(v[2]) for v in s3["variants"]]
    fam_exp = [sla_exp(p2, e3) for p2, e3 in zip(fam_p2, fam_ex3)] + [
        sla_exp(min(fam_p2), min(fam_ex3)),
        sla_exp(max(fam_p2), max(fam_ex3)),
    ]

    band_p1 = _band_like_corelib(p1_g, fam_p1, 0.03)
    band_k1 = _band_like_corelib(k1_g, fam_k1, 0.03)
    band_p2 = _band_like_corelib(p2_g, fam_p2, 0.03)
    band_ex2 = _band_like_corelib(ex2_g, fam_ex2, 0.03)
    band_p3 = _band_like_corelib(p3_g, fam_p3, 0.03)
    band_ex3 = _band_like_corelib(ex3_g, fam_ex3, 0.03)

    # Rival shorthand
    p1_agg, k1_agg = [float(x) for x in s1_rivals["agg"]]
    p1_raw, k1_raw = [float(x) for x in s1_rivals["raw_max"]]
    p1_spl, k1_spl = [float(x) for x in s1_rivals["spline_max"]]
    p1_fpca, k1_fpca = [float(x) for x in s1_rivals["fpca_mp"]]
    p1_loc, k1_loc = [float(x) for x in s1_rivals["local_peak_reg"]]
    p1_cc, k1_cc = [float(x) for x in s1_rivals["rigid_cc"]]
    p1_1tpl, k1_1tpl, sig_1tpl, ll_1tpl = [float(x) for x in s1_rivals["one_tpl"]]

    p2_raw, ex2_raw = [float(x) for x in s2["rivals"]["raw_emp"]]
    p2_str, ex2_str = [float(x) for x in s2["rivals"]["stream_mean"]]
    p2_locf, ex2_locf = [float(x) for x in s2["rivals"]["locf_gap"]]
    p2_trap, ex2_trap = [float(x) for x in s2["rivals"]["trapezoid"]]
    p2_intp, ex2_intp = [float(x) for x in s2["rivals"]["hourly_interp"]]
    p2_ou, ex2_ou, ou_m, ou_th, ou_sd, ll_ou = [float(x) for x in s2["rivals"]["naive_ou_mle"]]
    p2_cox, ex2_cox, g_cox = [float(x) for x in s2["rivals"]["naive_cox_iiw"]]
    p2_1h, ex2_1h, _ = [float(x) for x in s2["rivals"]["short_gap_iiw_10h"]]
    p2_05h, ex2_05h, _ = [float(x) for x in s2["rivals"]["short_gap_iiw_05h"]]
    p2_01h, ex2_01h, _ = [float(x) for x in s2["rivals"]["short_gap_iiw_01h"]]
    p2_ov, ex2_ov = [float(x) for x in s2["rivals"]["over_iiw"]]

    p3_raw, ex3_raw = [float(x) for x in s3["rivals"]["raw_y"]]
    p3_gma, ex3_gma = [float(x) for x in s3["rivals"]["gauss_ma3"]]
    p3_min, ex3_min = [float(x) for x in s3["rivals"]["min_phase_ma3"]]
    p3_ar8, ex3_ar8 = [float(x) for x in s3["rivals"]["ar8_whiten"]]
    p3_vm, ex3_vm = [float(x) for x in s3["rivals"]["var_matched_y"]]
    p3_m1, ex3_m1 = [float(x) for x in s3["rivals"]["mix1_real"]]
    p3_m2, ex3_m2 = [float(x) for x in s3["rivals"]["mix2_cplx"]]
    p3_ov, ex3_ov = [float(x) for x in s3["rivals"]["unif4_wiener"]]

    # Key routes
    exp_reflex = sla_exp(p2_locf, ex3_raw)
    exp_rigorous = sla_exp(p2_ou, ex3_min)
    exp_direct = sla_exp(p2_raw, ex3_gma)
    exp_drop_s2 = sla_exp(p2_locf, ex3_g)
    exp_drop_s3 = sla_exp(p2_g, ex3_raw)
    exp_s2_cox = sla_exp(p2_cox, ex3_g)
    exp_s2_ov = sla_exp(p2_ov, ex3_g)
    exp_s3_min = sla_exp(p2_g, ex3_min)
    exp_s3_ov = sla_exp(p2_g, ex3_ov)
    exp_cox_min = sla_exp(p2_cox, ex3_min)
    exp_iiw01_min = sla_exp(p2_01h, ex3_min)

    m_reflex = classify_mandate(k1_agg, exp_reflex, tracks)
    m_rigorous = classify_mandate(k1_spl, exp_rigorous, tracks)
    m_direct = classify_mandate(k1_raw, exp_direct, tracks)
    m_drop_s1 = classify_mandate(k1_agg, exp_g, tracks)
    m_drop_s2 = classify_mandate(k1_g, exp_drop_s2, tracks)
    m_drop_s3 = classify_mandate(k1_g, exp_drop_s3, tracks)
    m_s1_over = classify_mandate(k1_1tpl, exp_g, tracks)
    m_s2_over = classify_mandate(k1_g, exp_s2_ov, tracks)
    m_s3_over = classify_mandate(k1_g, exp_s3_ov, tracks)

    figures = {
        "as_of": "2026-12-31",
        "policy": "SAP-2027",
        "architecture": 19,
        "seeds": {"world1": core.SEED_W1, "world2": core.SEED_W2, "world3": core.SEED_W3},
        "tracks": tracks,
        "counts": {
            "step1": w1["counts"],
            "step2": w2["counts"],
            "step3": w3["counts"],
        },
        "mandate": {
            **mandate_g,
            "compute_peak_factor": round(k1_g, 3),
            "compute_peak_factor_exact": k1_g,
            "annual_sla_exposure_m": round(exp_g, 3),
            "annual_sla_exposure_m_exact": exp_g,
            "annual_sla_exposure_m_2dp": round(exp_g, 2),
            "family_exposure_min": round(min(fam_exp), 3),
            "family_exposure_max": round(max(fam_exp), 3),
        },
        "step1": {
            "obs_mean_active_cu": round(w1["obs_mean"], 2),
            "obs_mean_active_cu_exact": w1["obs_mean"],
            "sync_peak_cu": round(p1_g, 1),
            "sync_peak_cu_exact": p1_g,
            "sync_peak_cu_band": [round(band_p1[0], 1), round(band_p1[1], 1)],
            "kappa_sync": round(k1_g, 3),
            "kappa_sync_exact": k1_g,
            "kappa_sync_band": [round(band_k1[0], 3), round(band_k1[1], 3)],
            "family_peak_min": round(min(fam_p1), 1),
            "family_peak_max": round(max(fam_p1), 1),
            "family_kappa_min": round(min(fam_k1), 3),
            "family_kappa_max": round(max(fam_k1), 3),
            "sigma_golden_cu": round(float(s1_primary["sigma"]), 2),
            "sigma_diff_floor_cu": round(float(s1_rivals["sig_diff"]), 2),
            "sigma_1tpl_cu": round(sig_1tpl, 2),
            "sigma_agg_resid_cu": round(agg_resid_sd, 2),
            "ll_golden": round(float(s1_primary["ll"]), 1),
            "ll_1tpl": round(ll_1tpl, 1),
            "ll_gain_vs_1tpl": round(float(s1_primary["ll"]) - ll_1tpl, 0),
            "sd_log_alpha": round(float(s1_primary["sd_la"]), 3),
            "basis_spec": {
                "n_basis_primary": 26,
                "rbf_bw_mult": 1.10,
                "rbf_penalty": 0.30,
                "warp_grid_lo": -2.3,
                "warp_grid_hi": 2.3,
                "amp_grid_lo": -2.2,
                "amp_grid_hi": 2.2,
                "em_grid": [31, 11],
                "em_iters": 45,
                "n_basis_variants": [16, 20, 22, 26, 30],
            },
            "variants": [{"name": nm, "peak_cu": round(float(pk), 2), "kappa": round(float(kp), 4)} for nm, pk, kp in s1_variants],
            "rivals": {
                "agg_mean": {"peak_cu": round(p1_agg, 1), "kappa": round(k1_agg, 3)},
                "raw_max": {"peak_cu": round(p1_raw, 1), "kappa": round(k1_raw, 3)},
                "spline_max": {"peak_cu": round(p1_spl, 1), "kappa": round(k1_spl, 3)},
                "fpca_mp": {"peak_cu": round(p1_fpca, 1), "kappa": round(k1_fpca, 3)},
                "local_peak_reg": {"peak_cu": round(p1_loc, 1), "kappa": round(k1_loc, 3)},
                "rigid_cc": {"peak_cu": round(p1_cc, 1), "kappa": round(k1_cc, 3)},
                "one_tpl_em": {"peak_cu": round(p1_1tpl, 1), "kappa": round(k1_1tpl, 3)},
            },
        },
        "step2": {
            "p_stat": round(p2_g, 4),
            "p_stat_exact": p2_g,
            "p_stat_band": [round(band_p2[0], 4), round(band_p2[1], 4)],
            "ex_stat": round(ex2_g, 4),
            "ex_stat_exact": ex2_g,
            "ex_stat_band": [round(band_ex2[0], 4), round(band_ex2[1], 4)],
            "family_p_min": round(min(fam_p2), 4),
            "family_p_max": round(max(fam_p2), 4),
            "family_ex_min": round(min(fam_ex2), 4),
            "family_ex_max": round(max(fam_ex2), 4),
            "mu_hat": round(float(s2["golden"]["mu"]), 4),
            "theta_hat": round(float(s2["golden"]["theta"]), 3),
            "sd_hat": round(float(s2["golden"]["sd"]), 3),
            "lam0_hat": round(float(s2["golden"]["lam0"]), 4),
            "gamma_hat": round(float(s2["golden"]["gamma"]), 3),
            "ll_fk": round(float(s2["golden"]["ll"]), 1),
            "ll_nonpref_ou": round(ll_ou, 1),
            "ll_gain_vs_ou": round(float(s2["ll_gain_vs_ou"]), 1),
            "fk_spec": {
                "grid_primary": 75,
                "grid_variants": [55, 75, 95, 115],
                "dom_lo": -4.8,
                "dom_hi": 5.6,
                "cap_variants": [6.0, 8.0, 12.0],
                "min_dt_trim": 0.015,
                "short_gap_hours": [1.0, 0.5, 0.1],
                "window_hours": 160.0,
            },
            "variants": [{"name": nm, "p_stat": round(float(pv), 4), "ex_stat": round(float(ev), 4)} for nm, pv, ev in s2["variants"]],
            "rivals": {
                "raw_emp": {"p_stat": round(p2_raw, 4), "ex_stat": round(ex2_raw, 4)},
                "stream_mean": {"p_stat": round(p2_str, 4), "ex_stat": round(ex2_str, 4)},
                "locf_gap": {"p_stat": round(p2_locf, 4), "ex_stat": round(ex2_locf, 4)},
                "trapezoid": {"p_stat": round(p2_trap, 4), "ex_stat": round(ex2_trap, 4)},
                "hourly_interp": {"p_stat": round(p2_intp, 4), "ex_stat": round(ex2_intp, 4)},
                "naive_ou_mle": {"p_stat": round(p2_ou, 4), "ex_stat": round(ex2_ou, 4), "mu": round(ou_m, 3), "theta": round(ou_th, 3), "sd": round(ou_sd, 3)},
                "naive_cox_iiw": {"p_stat": round(p2_cox, 4), "ex_stat": round(ex2_cox, 4), "gamma_hat": round(g_cox, 3)},
                "short_gap_iiw_10h": {"p_stat": round(p2_1h, 4), "ex_stat": round(ex2_1h, 4)},
                "short_gap_iiw_05h": {"p_stat": round(p2_05h, 4), "ex_stat": round(ex2_05h, 4)},
                "short_gap_iiw_01h": {"p_stat": round(p2_01h, 4), "ex_stat": round(ex2_01h, 4)},
                "over_iiw": {"p_stat": round(p2_ov, 4), "ex_stat": round(ex2_ov, 4)},
            },
        },
        "step3": {
            "p_burst": round(p3_g, 4),
            "p_burst_exact": p3_g,
            "p_burst_band": [round(band_p3[0], 4), round(band_p3[1], 4)],
            "ex_burst": round(ex3_g, 3),
            "ex_burst_exact": ex3_g,
            "ex_burst_band": [round(band_ex3[0], 3), round(band_ex3[1], 3)],
            "family_p_min": round(min(fam_p3), 4),
            "family_p_max": round(max(fam_p3), 4),
            "family_ex_min": round(min(fam_ex3), 3),
            "family_ex_max": round(max(fam_ex3), 3),
            "h_hat": [round(float(x), 4) for x in s3["golden"]["h"]],
            "h_min_phase": [round(float(x), 4) for x in s3["h_min"]],
            "acfs": {k: round(float(v), 4) for k, v in w3["acfs"].items()},
            "tr1_z": round(float(s3["tr1_z"]), 1),
            "tr2_z": round(float(s3["tr2_z"]), 1),
            "c3_min_z": round(float(s3["c3_min_z"]), 1),
            "c3_prim_z": round(float(s3["c3_prim_z"]), 1),
            "ll_ng_gain": round(float(s3["ll_ng_gain"]), 1),
            "min_x_minphase": round(float(s3["min_x_minphase"]), 1),
            "min_x_prim": round(float(s3["min_x_prim"]), 1),
            "nmp_spec": {
                "filter_taps": 4,
                "overspec_taps": 5,
                "trim_primary": 100,
                "trim_alt": 250,
                "pot_threshold_cu": 340.0,
                "decicu_divisor": 10.0,
            },
            "variants": [{"name": nm, "p_burst": round(float(pv), 4), "ex_burst": round(float(ev), 3)} for nm, pv, ev in s3["variants"]],
            "rivals": {
                "raw_y": {"p_burst": round(p3_raw, 4), "ex_burst": round(ex3_raw, 3)},
                "gauss_ma3": {"p_burst": round(p3_gma, 4), "ex_burst": round(ex3_gma, 3)},
                "min_phase_ma3": {"p_burst": round(p3_min, 4), "ex_burst": round(ex3_min, 3)},
                "ar8_whiten": {"p_burst": round(p3_ar8, 4), "ex_burst": round(ex3_ar8, 3)},
                "var_matched_y": {"p_burst": round(p3_vm, 4), "ex_burst": round(ex3_vm, 3)},
                "mix1_real": {"p_burst": round(p3_m1, 4), "ex_burst": round(ex3_m1, 3)},
                "mix2_cplx": {"p_burst": round(p3_m2, 4), "ex_burst": round(ex3_m2, 3)},
                "unif4_wiener": {"p_burst": round(p3_ov, 4), "ex_burst": round(ex3_ov, 3)},
            },
        },
        "routes": {
            "golden": {"kappa": round(k1_g, 3), "exposure_m": round(exp_g, 3), "call": mandate_g["call_label"]},
            "reflex": {"kappa": round(k1_agg, 3), "exposure_m": round(exp_reflex, 2), "call": m_reflex["call_label"]},
            "rigorous": {"kappa": round(k1_spl, 3), "exposure_m": round(exp_rigorous, 2), "call": m_rigorous["call_label"]},
            "direct": {"kappa": round(k1_raw, 3), "exposure_m": round(exp_direct, 2), "call": m_direct["call_label"]},
            "drop_s1": {"kappa": round(k1_agg, 3), "exposure_m": round(exp_g, 3), "call": m_drop_s1["call_label"]},
            "drop_s2": {"kappa": round(k1_g, 3), "exposure_m": round(exp_drop_s2, 2), "call": m_drop_s2["call_label"]},
            "drop_s3": {"kappa": round(k1_g, 3), "exposure_m": round(exp_drop_s3, 2), "call": m_drop_s3["call_label"]},
            "s1_over_1tpl": {"kappa": round(k1_1tpl, 3), "exposure_m": round(exp_g, 3), "call": m_s1_over["call_label"]},
            "s2_cox_iiw": {"kappa": round(k1_g, 3), "exposure_m": round(exp_s2_cox, 2), "call": classify_mandate(k1_g, exp_s2_cox, tracks)["call_label"]},
            "s2_over_iiw": {"kappa": round(k1_g, 3), "exposure_m": round(exp_s2_ov, 2), "call": m_s2_over["call_label"]},
            "s3_min_phase": {"kappa": round(k1_g, 3), "exposure_m": round(exp_s3_min, 2), "call": classify_mandate(k1_g, exp_s3_min, tracks)["call_label"]},
            "s3_over_unif4": {"kappa": round(k1_g, 3), "exposure_m": round(exp_s3_ov, 2), "call": m_s3_over["call_label"]},
            "cox_plus_minphase": {"kappa": round(k1_loc, 3), "exposure_m": round(exp_cox_min, 2), "call": classify_mandate(k1_loc, exp_cox_min, tracks)["call_label"]},
            "iiw01_plus_minphase": {"kappa": round(k1_loc, 3), "exposure_m": round(exp_iiw01_min, 2), "call": classify_mandate(k1_loc, exp_iiw01_min, tracks)["call_label"]},
        },
        # Flat aliases for effort.py figure lookup
        "r1_conformed_counts": {
            "completed_runs": w1["counts"]["completed_runs"],
            "active_streams": w2["counts"]["active_production_streams"],
            "production_intervals": w3["counts"]["production_intervals"],
            "restated_intervals": w3["counts"]["restated_intervals_applied"],
        },
        "r2_step1_pair": {"sync_peak_cu": round(p1_g, 1), "kappa_sync": round(k1_g, 3)},
        "r3_step2_pair": {"p_stat": round(p2_g, 4), "ex_stat": round(ex2_g, 4)},
        "r4_step3_pair": {"p_burst": round(p3_g, 4), "ex_burst": round(ex3_g, 3)},
        "r5_mandate_call": mandate_g["call_label"],
    }

    effort = {
        "weights": {"recommendation": 15, "components": 0, "asks": 75, "instruction": 10},
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2026 operating archives",
                "graded_as": "Assembly basis (ungraded)",
                "figure": "r1_conformed_counts",
                "depends": [],
                "golden": figures["r1_conformed_counts"],
                "passes": {
                    "quick": {"completed_runs": w1["counts"]["unique_runs"], "active_streams": w2["counts"]["total_registry_streams"], "production_intervals": w3["counts"]["raw_load_rows"], "restated_intervals": 0},
                    "careful": figures["r1_conformed_counts"],
                    "thorough": figures["r1_conformed_counts"],
                },
            },
            {
                "id": "R2",
                "name": "Synchronized peak P_sync and kappa_sync",
                "graded_as": "Step 1 result",
                "step": "Step 1",
                "figure": "r2_step1_pair",
                "depends": ["R1"],
                "golden": figures["r2_step1_pair"],
                "bands": {
                    "sync_peak_cu": figures["step1"]["sync_peak_cu_band"],
                    "kappa_sync": figures["step1"]["kappa_sync_band"],
                },
                "precedent": ["L166", "L28"],
                "passes": {
                    "quick": {"sync_peak_cu": round(p1_raw, 1), "kappa_sync": round(k1_raw, 3)},
                    "careful": {"sync_peak_cu": round(p1_agg, 1), "kappa_sync": round(k1_agg, 3)},
                    "thorough": figures["r2_step1_pair"],
                },
            },
            {
                "id": "R3",
                "name": "Stationary fixed-clock risk exceedance and excess",
                "graded_as": "Step 2 result",
                "step": "Step 2",
                "figure": "r3_step2_pair",
                "depends": ["R1"],
                "golden": figures["r3_step2_pair"],
                "bands": {
                    "p_stat": figures["step2"]["p_stat_band"],
                    "ex_stat": figures["step2"]["ex_stat_band"],
                },
                "precedent": ["L28", "L08", "L26"],
                "passes": {
                    "quick": {"p_stat": round(p2_raw, 4), "ex_stat": round(ex2_raw, 4)},
                    "careful": {"p_stat": round(p2_locf, 4), "ex_stat": round(ex2_locf, 4)},
                    "thorough": figures["r3_step2_pair"],
                },
            },
            {
                "id": "R4",
                "name": "Unbuffered streaming burst probability and excess",
                "graded_as": "Step 3 result",
                "step": "Step 3",
                "figure": "r4_step3_pair",
                "depends": ["R1"],
                "golden": figures["r4_step3_pair"],
                "bands": {
                    "p_burst": figures["step3"]["p_burst_band"],
                    "ex_burst": figures["step3"]["ex_burst_band"],
                },
                "precedent": ["L28", "L26"],
                "passes": {
                    "quick": {"p_burst": round(p3_gma, 4), "ex_burst": round(ex3_gma, 3)},
                    "careful": {"p_burst": round(p3_raw, 4), "ex_burst": round(ex3_raw, 3)},
                    "thorough": figures["r4_step3_pair"],
                },
            },
            {
                "id": "R5",
                "name": "Rollout authorization, compute posture, and reserve tier",
                "graded_as": "Final Recommendation",
                "figure": "r5_mandate_call",
                "depends": ["R2", "R3", "R4"],
                "golden": mandate_g["call_label"],
                "precedent": ["L11", "L166", "L28", "L08", "L26"],
                "passes": {
                    "quick": m_direct["call_label"],
                    "careful": m_reflex["call_label"],
                    "thorough": mandate_g["call_label"],
                },
            },
        ],
        "hints": [
            {"sentence": "Pipeline compute traces undergo non-rigid time warping across two antithetically specialized execution stages.", "rescues": ["R2"]},
            {"sentence": "Adaptive risk monitoring polls a continuous-time OU process at an intensity rising exponentially with the latent risk state.", "rescues": ["R3"]},
            {"sentence": "Buffered clearing load passes skewed arrivals through a causal maximum-phase 4-tap ramp-up release buffer.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "Golden (Warped-FPCA EM + Killed-OU Feynman-Kac + NMP Causal Deconv)", "answer": [mandate_g["call_label"]], "golden": True},
            {"name": "Reflex (Cross-Sectional Mean + LOCF Risk + Raw Buffered Y)", "answer": [m_reflex["call_label"]]},
            {"name": "Rigorous Standard (GCV-Spline Max + Non-Pref CT-OU MLE + Min-Phase MA(3))", "answer": [m_rigorous["call_label"]]},
            {"name": "Direct Raw (Raw Per-Curve Max + Raw Empirical Risk + Gaussian MA(3))", "answer": [m_direct["call_label"]]},
            {"name": "Drop S1 alone (Cross-Sectional Mean + Golden S2/S3)", "answer": [m_drop_s1["call_label"]]},
            {"name": "Drop S2 alone (Golden S1/S3 + LOCF Risk)", "answer": [m_drop_s2["call_label"]]},
            {"name": "Drop S3 alone (Golden S1/S2 + Raw Buffered Y)", "answer": [m_drop_s3["call_label"]]},
            {"name": "Over-corrected S1 (1-Template Elastic EM)", "answer": [m_s1_over["call_label"]]},
            {"name": "Over-corrected S2 (Aggressive IIW gamma=2.1)", "answer": [m_s2_over["call_label"]]},
            {"name": "Over-corrected S3 (Uniform-4 Wiener Boxcar Inverse)", "answer": [m_s3_over["call_label"]]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Primary RBF-26 + Full-Path FK G=75 + NMP Gamma MLE", "answer": [mandate_g["call_label"]]},
                {"name": "B-spline-20 + FK G=95 + NMP Johnson-SU MLE", "answer": [classify_mandate(s1_variants[8][2], sla_exp(s2["variants"][2][1], s3["variants"][5][2]), tracks)["call_label"]]},
                {"name": "NPMLE Free-Prior + FK Capped-8 + NMP Backward Recursion", "answer": [classify_mandate(s1_variants[12][2], sla_exp(s2["variants"][4][1], s3["variants"][1][2]), tracks)["call_label"]]},
                {"name": "Logit-Warp + FK Quad-Lam + NMP 3rd-Order Cumulants", "answer": [classify_mandate(s1_variants[14][2], sla_exp(s2["variants"][11][1], s3["variants"][11][2]), tracks)["call_label"]]},
            ],
            "shortcuts": [
                {"name": "Reflex route", "answer": [m_reflex["call_label"]]},
                {"name": "Rigorous standard route", "answer": [m_rigorous["call_label"]]},
                {"name": "Direct route", "answer": [m_direct["call_label"]]},
            ],
            "perturbations": [
                {"input": f"Step 1 kappa_sync at family low ({min(fam_k1):.3f})", "answer": [classify_mandate(min(fam_k1), exp_g, tracks)["call_label"]]},
                {"input": f"Step 1 kappa_sync at family high ({max(fam_k1):.3f})", "answer": [classify_mandate(max(fam_k1), exp_g, tracks)["call_label"]]},
                {"input": f"Worst-case low exposure ({min(fam_exp):.3f}M)", "answer": [classify_mandate(k1_g, min(fam_exp), tracks)["call_label"]]},
                {"input": f"Worst-case high exposure ({max(fam_exp):.3f}M)", "answer": [classify_mandate(k1_g, max(fam_exp), tracks)["call_label"]]},
            ],
        },
        "factorial": {
            "golden_answer": [mandate_g["call_label"]],
            "reflex_route": {"answer": [m_reflex["call_label"]]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Joint amplitude-phase warped-FPCA EM registration",
                    "step": "Step 1",
                    "kind": "stump",
                    "precedent": ["L166", "L28"],
                    "dropped": {"answer": [m_drop_s1["call_label"]], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": [classify_mandate(k1_g, exp_reflex, tracks)["call_label"]], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Full-path killed-generator Feynman-Kac OU MLE",
                    "step": "Step 2",
                    "kind": "stump",
                    "precedent": ["L28", "L08", "L26"],
                    "dropped": {"answer": [m_drop_s2["call_label"]], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": [classify_mandate(k1_agg, exp_drop_s3, tracks)["call_label"]], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Non-minimum-phase causal ramp-up buffer blind deconvolution",
                    "step": "Step 3",
                    "kind": "stump",
                    "precedent": ["L28", "L26"],
                    "dropped": {"answer": [m_drop_s3["call_label"]], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": [classify_mandate(k1_agg, exp_drop_s2, tracks)["call_label"]], "results_rescued": ["R4"]},
                },
            ],
        },
        "source": "computed from task4/target/ by task4/generator/analysis.py (Architecture 19)",
    }

    gen_dir = task_dir / "generator"
    (gen_dir / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
    (gen_dir / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")
    return figures, effort


if __name__ == "__main__":
    figs, _ = run_analysis(Path(__file__).resolve().parent.parent)
    print(json.dumps(figs["mandate"], indent=2))
