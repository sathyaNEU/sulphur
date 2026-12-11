#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 14): Reads ONLY shipped task6/target/ files,
runs all 36 valid estimators (1,728 Cartesian crosses), all shortcuts, run routes, DRAFT_2026
sensitivity, calendar-day scaling invariance check, and chronological 2024-2025 -> 2026
falsification checks (F1, F2, F3), asserts near-zero drift vs frozen core.py, and emits
generator/figures.json and generator/effort.json.
"""
import csv
import datetime as dt
import itertools
import json
import math
import os
import sys

import numpy as np
import openpyxl
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
NETWORKS = WD.NETWORKS  # station-ID order AKL, WLG, CHC, HLZ, TRG, DUD, NPE


def _floor2(x):
    return math.floor(float(x) * 100.0) / 100.0


def _ceil2(x):
    return math.ceil(float(x) * 100.0) / 100.0


def _r2(x):
    return round(float(x), 2)


def _r3(x):
    return round(float(x), 3)


def _r4(x):
    return round(float(x), 4)


def _band_rounded(gold, fam):
    lo0, hi0 = min(list(fam) + [gold]), max(list(fam) + [gold])
    pad = 0.05 * (hi0 - lo0)
    lo = max(0.0, min(lo0 - pad, gold * 0.97))
    hi = max(hi0 + pad, gold * 1.03)
    return [_floor2(lo), _ceil2(hi)]


def _parse_mixed_date(s):
    if "/" in s:
        dd, mm, yy = s.split("/")
        return f"{yy}-{mm}-{dd}"
    return s


def _call_label_list(tot_dict):
    """Return ordered list representing Top-3 priority networks + runner-up for set/list triage."""
    above = sorted([g for g in NETWORKS if tot_dict[g] >= WD.SCREEN_NZD_K], key=lambda g: (-tot_dict[g], g))
    top3 = above[:3]
    runner = above[3] if len(above) >= 4 else "NONE"
    return {
        "top3_ordered": top3,
        "top3_sorted": sorted(top3),
        "runner_up": runner,
        "deferred_ordered": [g for g in sorted(NETWORKS, key=lambda g: (-tot_dict[g], g)) if g not in top3 and g != runner],
        "call_tokens": sorted(top3) + [f"RUNNER_UP:{runner}"],
    }


def _load_target_data(target_dir=TARGET):
    # 1. Crosswalk
    legacy = {}
    with open(os.path.join(target_dir, F["crosswalk"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["network_code"]

    # 2. Calibration plan workbook (APPROVED_2027 and DRAFT_2026)
    wb = openpyxl.load_workbook(os.path.join(target_dir, F["plan_xlsx"]), data_only=True)
    def _read_plan(sheet):
        ws = wb[sheet]
        hdr = [c.value for c in ws[1]]
        out = {}
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            rec = dict(zip(hdr, row))
            out[rec["network_code"]] = rec
        return out
    plan_app = _read_plan("APPROVED_2027")
    plan_drf = _read_plan("DRAFT_2026")
    wb.close()

    # 3. Step 1: dispatch + brackets
    arm_map_val = {20.0: 0, 52.0: 1, 155.0: 2}
    brk_map = {lbl: i for i, lbl in enumerate(WD.S1_BRACKET_LABELS)}
    dsp_arm = {}
    dsp_raw = 0
    dsp_legacy = 0
    dsp_dmy = 0
    with open(os.path.join(target_dir, F["dispatch_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            dsp_raw += 1
            if r["network_code"] in legacy:
                dsp_legacy += 1
            if "/" in r["dispatch_date"]:
                dsp_dmy += 1
            _ = _parse_mixed_date(r["dispatch_date"])
            dsp_arm[r["assessment_id"]] = arm_map_val[round(float(r["opening_reference_nzd_k"]), 1)]

    brk_raw = 0
    brk_dups = 0
    brk_legacy = 0
    seen_s1 = set()
    counts_all = {g: np.zeros((3, 6), dtype=float) for g in NETWORKS}
    counts_2425 = {g: np.zeros((3, 6), dtype=float) for g in NETWORKS}
    counts_2526 = {g: np.zeros((3, 6), dtype=float) for g in NETWORKS}
    counts_26 = {g: np.zeros((3, 6), dtype=float) for g in NETWORKS}
    with open(os.path.join(target_dir, F["brackets_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            brk_raw += 1
            aid = r["assessment_id"]
            if aid in seen_s1:
                brk_dups += 1
                continue
            seen_s1.add(aid)
            nc = r["network_code"]
            if nc in legacy:
                brk_legacy += 1
                nc = legacy[nc]
            yr = int(r["incident_date"][:4])
            a_i = dsp_arm[aid]
            b_i = brk_map[r["severity_bracket_nzd"]]
            counts_all[nc][a_i, b_i] += 1.0
            if yr < 2026:
                counts_2425[nc][a_i, b_i] += 1.0
            if yr >= 2025:
                counts_2526[nc][a_i, b_i] += 1.0
            if yr == 2026:
                counts_26[nc][a_i, b_i] += 1.0
    s1_data = dict(counts_all=counts_all, counts_2425=counts_2425, counts_2526=counts_2526, counts_26=counts_26)

    # 4. Step 2: daily rig telemetry + calibration reset log
    tel_raw = 0
    tel_dups = 0
    tel_legacy = 0
    seen_s2 = set()
    obs_dates_set = set()
    rigs_by_net = {g: set() for g in NETWORKS}
    tel_records = []
    with open(os.path.join(target_dir, F["telemetry_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            tel_raw += 1
            tid = r["telemetry_id"]
            if tid in seen_s2:
                tel_dups += 1
                continue
            seen_s2.add(tid)
            nc = r["network_code"]
            if nc in legacy:
                tel_legacy += 1
                nc = legacy[nc]
            d_iso = r["obs_date"]
            rid = r["rig_id"]
            obs_dates_set.add(d_iso)
            rigs_by_net[nc].add(rid)
            tel_records.append((nc, rid, d_iso, float(r["sensor_reading_mv"])))

    op_dates_sorted = sorted(obs_dates_set)
    date_to_idx = {d_iso: i for i, d_iso in enumerate(op_dates_sorted)}
    T = len(op_dates_sorted)
    cal_days_arr = np.array([(dt.date.fromisoformat(d_iso) - dt.date.fromisoformat(op_dates_sorted[0])).days for d_iso in op_dates_sorted], dtype=float)

    rig_lists = {g: sorted(rigs_by_net[g]) for g in NETWORKS}
    rig_to_idx = {g: {rid: i for i, rid in enumerate(rig_lists[g])} for g in NETWORKS}
    Y_by_net = {g: np.zeros((len(rig_lists[g]), T), dtype=float) for g in NETWORKS}
    for nc, rid, d_iso, mv in tel_records:
        Y_by_net[nc][rig_to_idx[nc][rid], date_to_idx[d_iso]] = mv

    rst_raw = 0
    rst_legacy = 0
    reset_by_net = {g: np.zeros((len(rig_lists[g]), T), dtype=bool) for g in NETWORKS}
    with open(os.path.join(target_dir, F["resets_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rst_raw += 1
            nc = r["network_code"]
            if nc in legacy:
                rst_legacy += 1
                nc = legacy[nc]
            rid = r["rig_id"]
            d_iso = r["reset_date"]
            reset_by_net[nc][rig_to_idx[nc][rid], date_to_idx[d_iso]] = True

    s2_data = {}
    for g in NETWORKS:
        M = len(rig_lists[g])
        rmask = reset_by_net[g]
        tau_mat = np.full((M, T), np.nan, dtype=float)
        for i in range(M):
            age = np.nan
            for d in range(T):
                if rmask[i, d]:
                    age = 0.0
                elif not np.isnan(age):
                    age += 1.0
                tau_mat[i, d] = age
        s2_data[g] = dict(
            Y=Y_by_net[g], reset_mask=rmask, tau_mat=tau_mat,
            op_dates=op_dates_sorted, cal_days=cal_days_arr,
        )

    # 5. Step 3: commissioning verification + outreach contact attempts
    out_raw = 0
    out_legacy = 0
    z_map = {}
    with open(os.path.join(target_dir, F["outreach_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out_raw += 1
            if r["network_code"] in legacy:
                out_legacy += 1
            z_map[r["module_id"]] = float(int(r["scheduled_retry_rounds"]) - 1)

    ver_raw = 0
    ver_dups = 0
    ver_legacy = 0
    seen_s3 = set()
    s3_buf = {g: [] for g in NETWORKS}
    with open(os.path.join(target_dir, F["verif_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ver_raw += 1
            mid = r["module_id"]
            if mid in seen_s3:
                ver_dups += 1
                continue
            seen_s3.add(mid)
            nc = r["network_code"]
            if nc in legacy:
                ver_legacy += 1
                nc = legacy[nc]
            yr = int(r["commission_date"][:4])
            x_v = (float(r["baseline_risk_index"]) - WD.RISK_IDX_BASE) / WD.RISK_IDX_SCALE
            z_v = z_map[mid]
            r_v = 1.0 if r["verification_status"] == "COMPLETED" else 0.0
            y_v = 1.0 if r["audit_outcome"] == "SEVERE_FAULT" else 0.0
            s3_buf[nc].append((yr, x_v, z_v, r_v, y_v))

    s3_data = {}
    for g in NETWORKS:
        arr = np.array(s3_buf[g], dtype=float)
        s3_data[g] = dict(
            years=arr[:, 0].astype(int), X=arr[:, 1], Z=arr[:, 2], R=arr[:, 3], Y=arr[:, 4],
        )

    cleaning = dict(
        brackets_raw_rows=brk_raw, brackets_clean_rows=len(seen_s1), brackets_dups_dropped=brk_dups,
        brackets_legacy_remapped=brk_legacy, dispatch_rows=dsp_raw, dispatch_legacy_remapped=dsp_legacy,
        dispatch_dmy_parsed=dsp_dmy,
        telemetry_raw_rows=tel_raw, telemetry_clean_rows=len(seen_s2), telemetry_dups_dropped=tel_dups,
        telemetry_legacy_remapped=tel_legacy, resets_rows=rst_raw, resets_legacy_remapped=rst_legacy,
        verif_raw_rows=ver_raw, verif_clean_rows=len(seen_s3), verif_dups_dropped=ver_dups,
        verif_legacy_remapped=ver_legacy, outreach_rows=out_raw, outreach_legacy_remapped=out_legacy,
        operating_days=T, total_rigs=sum(len(rig_lists[g]) for g in NETWORKS),
    )
    return s1_data, s2_data, s3_data, plan_app, plan_drf, cleaning


def _estimate_step1(s1_data):
    ll_scale = math.pi / math.sqrt(3.0)
    t12_scale = math.sqrt(12.0 / 10.0)
    t20_scale = math.sqrt(20.0 / 18.0)
    cdf_ln = special.ndtr
    cdf_ll = lambda z: special.expit(np.clip(z * ll_scale, -35.0, 35.0))
    cdf_t12 = lambda z: stats.t.cdf(z * t12_scale, df=12)
    cdf_t20 = lambda z: stats.t.cdf(z * t20_scale, df=20)
    edges_5 = np.array([-np.inf, math.log(45.0), math.log(70.0), math.log(100.0), math.log(145.0), np.inf])

    valid_keys = [
        "ln_joint_mle", "ll_joint_mle", "t12_joint_mle", "t20_joint_mle",
        "min_chi2_ln", "wls_prop_ln", "two_step_arm_inv", "outer_arms_ln",
        "ln_5brk_collapse", "ln_2025_2026", "t20_2025_2026", "ln_2024_2025",
    ]
    valid = {k: {} for k in valid_keys}
    traps = {k: {} for k in [
        "direct_raw_tail", "pooled_interval_mle", "rigorous_arm_fe",
        "mid_arm_only", "ofs_mean_only", "ofs_pooled_gamma",
        "calibrated_2026_raw", "hedge", "generous", "over_max_gamma",
    ]}
    fits_ln = {}
    arm_fe_params = {}
    arm_obs_tail = {}

    for g in NETWORKS:
        C = s1_data["counts_all"][g]
        C2425 = s1_data["counts_2425"][g]
        C2526 = s1_data["counts_2526"][g]
        C26 = s1_data["counts_26"][g]
        arm_obs_tail[g] = [1000.0 * float(C[a, 4:].sum() / C[a].sum()) for a in range(3)]

        f_ln = core._fit_s1_anchor_cdf(C, cdf_ln)
        f_ll = core._fit_s1_anchor_cdf(C, cdf_ll)
        f_t12 = core._fit_s1_anchor_cdf(C, cdf_t12)
        f_t20 = core._fit_s1_anchor_cdf(C, cdf_t20)
        f_out = core._fit_s1_anchor_cdf(C, cdf_ln, arm_indices=(0, 2))
        f_2526 = core._fit_s1_anchor_cdf(C2526, cdf_ln)
        f_t20_2526 = core._fit_s1_anchor_cdf(C2526, cdf_t20)
        f_2425 = core._fit_s1_anchor_cdf(C2425, cdf_ln)
        C5 = np.column_stack([C[:, 0] + C[:, 1], C[:, 2:]])
        f_5brk = core._fit_s1_anchor_cdf(C5, cdf_ln, edges_log=edges_5)
        fits_ln[g] = f_ln

        p_emp = C / C.sum(axis=1, keepdims=True)
        n_arm = C.sum(axis=1)
        def chi2_obj(th):
            m, log_s, logit_g = th
            s = math.exp(np.clip(log_s, -4.0, 1.5))
            g_v = 1.0 / (1.0 + math.exp(-np.clip(logit_g, -10.0, 10.0)))
            if g_v > 0.90 or s < 0.04:
                return 1e12
            val = 0.0
            for a in range(3):
                pr = core._s1_arm_probs(m, s, g_v, a, cdf_ln)
                val += float(n_arm[a] * np.sum(((p_emp[a] - pr) ** 2) / np.maximum(pr, 1e-4)))
            return val
        r_chi = optimize.minimize(chi2_obj, [f_ln["mu"], math.log(f_ln["sigma"]), 0.0], method="BFGS")
        t_chi = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - r_chi.x[0]) / math.exp(r_chi.x[1])))

        def wls_obj(th):
            m, log_s, logit_g = th
            s = math.exp(np.clip(log_s, -4.0, 1.5))
            g_v = 1.0 / (1.0 + math.exp(-np.clip(logit_g, -10.0, 10.0)))
            if g_v > 0.90 or s < 0.04:
                return 1e12
            val = 0.0
            for a in range(3):
                pr = core._s1_arm_probs(m, s, g_v, a, cdf_ln)
                val += float(np.sum((p_emp[a] - pr) ** 2))
            return val
        r_wls = optimize.minimize(wls_obj, [f_ln["mu"], math.log(f_ln["sigma"]), 0.0], method="BFGS")
        t_wls = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - r_wls.x[0]) / math.exp(r_wls.x[1])))

        m_arms = np.zeros(3)
        s_arms = np.zeros(3)
        for a in range(3):
            m_arms[a], s_arms[a] = core._fit_s1_single_arm_ln(C[a])
        x_a = core.S1_LOG_ARMS - core.S1_LOG_ARMS.mean()
        g_2s = float(np.clip(np.sum(x_a * (m_arms - m_arms.mean())) / np.sum(x_a * x_a), 0.01, 0.90))
        mu_2s = float((m_arms.mean() - g_2s * core.S1_LOG_ARMS.mean()) / (1.0 - g_2s))
        sig_2s = float(s_arms.mean() / (1.0 - g_2s))
        t_2s = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - mu_2s) / sig_2s))

        valid["ln_joint_mle"][g] = f_ln["tail"]
        valid["ll_joint_mle"][g] = f_ll["tail"]
        valid["t12_joint_mle"][g] = f_t12["tail"]
        valid["t20_joint_mle"][g] = f_t20["tail"]
        valid["min_chi2_ln"][g] = t_chi
        valid["wls_prop_ln"][g] = t_wls
        valid["two_step_arm_inv"][g] = t_2s
        valid["outer_arms_ln"][g] = f_out["tail"]
        valid["ln_5brk_collapse"][g] = f_5brk["tail"]
        valid["ln_2025_2026"][g] = f_2526["tail"]
        valid["t20_2025_2026"][g] = f_t20_2526["tail"]
        valid["ln_2024_2025"][g] = f_2425["tail"]

        # Shortcuts
        traps["direct_raw_tail"][g] = 1000.0 * float(C[:, 4:].sum() / C.sum())
        traps["mid_arm_only"][g] = 1000.0 * float(C[1, 4:].sum() / C[1].sum())
        traps["calibrated_2026_raw"][g] = 1000.0 * float(C26[:, 4:].sum() / C26.sum())

        mp, sp = core._fit_s1_single_arm_ln(C.sum(axis=0))
        traps["pooled_interval_mle"][g] = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - mp) / sp))

        def nll_fe(th):
            m0, m1, m2, log_sa = th
            sa = math.exp(np.clip(log_sa, -4.0, 1.5))
            tot = 0.0
            for a, ma in enumerate((m0, m1, m2)):
                cdfs = np.empty(7)
                cdfs[0] = 0.0
                cdfs[1:6] = cdf_ln((core.S1_LOG_EDGES[1:-1] - ma) / sa)
                cdfs[6] = 1.0
                probs = np.clip(np.diff(cdfs), 1e-12, 1.0)
                tot -= float(np.sum(C[a] * np.log(probs)))
            return tot
        rfe = optimize.minimize(nll_fe, [3.9, 4.1, 4.4, math.log(0.30)], method="BFGS")
        m_avg_fe = float(np.mean(rfe.x[:3]))
        sa_fe = float(math.exp(rfe.x[3]))
        arm_fe_params[g] = (rfe.x[:3].copy(), sa_fe)
        traps["rigorous_arm_fe"][g] = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - m_avg_fe) / sa_fe))
        traps["ofs_mean_only"][g] = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - f_ln["mu"]) / sa_fe))
        traps["hedge"][g] = 0.5 * traps["pooled_interval_mle"][g] + 0.5 * traps["rigorous_arm_fe"][g]
        traps["generous"][g] = float(np.mean(1000.0 * (C[:, 4:].sum(axis=1) / C.sum(axis=1))))

    # Pooled single national gamma (use core.NETWORKS order for exact BFGS invariance)
    def nll_pool_g(th):
        g_sh = 1.0 / (1.0 + math.exp(-np.clip(th[0], -10.0, 10.0)))
        if g_sh > 0.90:
            return 1e12
        tot = 0.0
        for idx, g in enumerate(WD.NETWORKS_CORE):
            m = th[1 + 2 * idx]
            s = math.exp(np.clip(th[2 + 2 * idx], -4.0, 1.5))
            for a in range(3):
                pr = core._s1_arm_probs(m, s, g_sh, a, cdf_ln)
                tot -= float(np.sum(s1_data["counts_all"][g][a] * np.log(pr)))
        return tot
    x0_pg = [0.0] + [v for g in WD.NETWORKS_CORE for v in (fits_ln[g]["mu"], math.log(fits_ln[g]["sigma"]))]
    rpg = optimize.minimize(nll_pool_g, x0_pg, method="BFGS")
    g_pooled = 1.0 / (1.0 + math.exp(-float(np.clip(rpg.x[0], -10.0, 10.0))))
    for idx, g in enumerate(WD.NETWORKS_CORE):
        traps["ofs_pooled_gamma"][g] = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - rpg.x[1 + 2 * idx]) / math.exp(rpg.x[2 + 2 * idx])))

    g_over = 0.66
    for g in NETWORKS:
        m_fe_vec, sa_fe = arm_fe_params[g]
        mu_ov = (float(np.mean(m_fe_vec)) - g_over * float(core.S1_LOG_ARMS.mean())) / (1.0 - g_over)
        sig_ov = sa_fe / (1.0 - g_over)
        traps["over_max_gamma"][g] = 1000.0 * float(1.0 - cdf_ln((core.S1_LOG_TAU - mu_ov) / sig_ov))

    # Model-free fixed-point verification: binary probit of I(cost > 100k) on log(A) evaluated at A = 100k (inside [52, 155])
    probit_at_100 = {}
    for g in NETWORKS:
        C = s1_data["counts_all"][g]
        n_a = C.sum(axis=1)
        k_a = C[:, 4:].sum(axis=1)
        la = core.S1_LOG_ARMS
        def nll_p100(th):
            pr = np.clip(cdf_ln(th[0] + th[1] * la), 1e-12, 1.0 - 1e-12)
            return -float(np.sum(k_a * np.log(pr) + (n_a - k_a) * np.log(1.0 - pr)))
        rp = optimize.minimize(nll_p100, [-1.0, 1.0], method="BFGS")
        probit_at_100[g] = 1000.0 * float(cdf_ln(rp.x[0] + rp.x[1] * core.S1_LOG_TAU))

    # F1: Arms 0+1 (2024-2025) -> held-out Arm 2 (2026) 6-bracket RMSE (pp)
    f1_sq = {k: [] for k in ["golden", "direct_raw_tail", "pooled_interval_mle", "rigorous_arm_fe", "ofs_pooled_gamma", "over_max_gamma"]}
    f1_net_golden = {}
    for g in NETWORKS:
        C_tr = s1_data["counts_2425"][g]
        obs_h26 = s1_data["counts_26"][g][2] / s1_data["counts_26"][g][2].sum()
        fg = core._fit_s1_anchor_cdf(C_tr, cdf_ln, arm_indices=(0, 1))
        e_g = np.mean((obs_h26 - core._s1_arm_probs(fg["mu"], fg["sigma"], fg["gamma"], 2, cdf_ln)) ** 2)
        f1_sq["golden"].append(e_g)
        f1_net_golden[g] = 100.0 * math.sqrt(float(e_g))
        f1_sq["direct_raw_tail"].append(np.mean((obs_h26 - C_tr[:2].sum(axis=0) / C_tr[:2].sum()) ** 2))
        mp01, sp01 = core._fit_s1_single_arm_ln(C_tr[:2].sum(axis=0))
        f1_sq["pooled_interval_mle"].append(np.mean((obs_h26 - core._s1_arm_probs(mp01, sp01, 0.0, 2, cdf_ln)) ** 2))
        m0, s0 = core._fit_s1_single_arm_ln(C_tr[0])
        m1, s1 = core._fit_s1_single_arm_ln(C_tr[1])
        f1_sq["rigorous_arm_fe"].append(np.mean((obs_h26 - core._s1_arm_probs(0.5 * (m0 + m1), 0.5 * (s0 + s1), 0.0, 2, cdf_ln)) ** 2))
        mu_ov01 = (0.5 * (m0 + m1) - g_over * 0.5 * (core.S1_LOG_ARMS[0] + core.S1_LOG_ARMS[1])) / (1.0 - g_over)
        sig_ov01 = 0.5 * (s0 + s1) / (1.0 - g_over)
        f1_sq["over_max_gamma"].append(np.mean((obs_h26 - core._s1_arm_probs(mu_ov01, sig_ov01, g_over, 2, cdf_ln)) ** 2))

    # Coherent pooled-national-gamma fit on 2024-2025 Arms L & M -> 2026 Arm H RMSE
    def nll_pg01(th):
        g_sh = 1.0 / (1.0 + math.exp(-np.clip(th[0], -10.0, 10.0)))
        if g_sh > 0.90:
            return 1e12
        tot = 0.0
        for idx, g in enumerate(WD.NETWORKS_CORE):
            m = th[1 + 2 * idx]
            s = math.exp(np.clip(th[2 + 2 * idx], -4.0, 1.5))
            for a in (0, 1):
                pr = core._s1_arm_probs(m, s, g_sh, a, cdf_ln)
                tot -= float(np.sum(s1_data["counts_2425"][g][a] * np.log(pr)))
        return tot
    x0_pg01 = [0.0] + [v for _ in WD.NETWORKS_CORE for v in (4.15, math.log(0.45))]
    rpg01 = optimize.minimize(nll_pg01, x0_pg01, method="BFGS")
    g_sh01 = 1.0 / (1.0 + math.exp(-float(np.clip(rpg01.x[0], -10.0, 10.0))))
    for idx, g in enumerate(WD.NETWORKS_CORE):
        obs_h26 = s1_data["counts_26"][g][2] / s1_data["counts_26"][g][2].sum()
        pr_pg = core._s1_arm_probs(rpg01.x[1 + 2 * idx], math.exp(rpg01.x[2 + 2 * idx]), g_sh01, 2, cdf_ln)
        f1_sq["ofs_pooled_gamma"].append(np.mean((obs_h26 - pr_pg) ** 2))

    f1_rmse = {k: 100.0 * math.sqrt(float(np.mean(v))) for k, v in f1_sq.items()}
    return valid, traps, dict(fits_ln=fits_ln, g_pooled=g_pooled, arm_obs_tail=arm_obs_tail, probit_at_100=probit_at_100, F1_rmse=f1_rmse, f1_net=f1_net_golden)


def _estimate_step2(s2_data, plan_app, plan_drf):
    valid_keys = [
        "cycle_eb_ols", "cycle_reml_mle", "mom_tau2_wls", "reset_jump_var",
        "cycle_pm_eb", "cycle_unw_eb", "cycle_eb_min12", "cycle_reml_min12",
        "cycle_eb_min18", "reml_2025_2026", "eb_2025_2026", "mom_tau2_2526",
    ]
    valid = {k: {} for k in valid_keys}
    traps = {k: {} for k in [
        "direct_raw_dev", "rigorous_twfe_mean", "rigorous_per_rig_reml",
        "ofs_unshrunk_cycle", "calibrated_2026_raw", "cutoff_late_cycle",
        "hedge", "generous", "over_max_drift",
    ]}
    draft_s2 = {}
    cal_day_scaled_s2 = {}
    diag = {
        "F2_rmse": {}, "corr_y_tau": {}, "twfe_mu": {}, "cycle_counts": {},
        "fits_eb": {}, "sig_eps_hat": {}, "hist_cycle_range": {}, "f2_obs": {},
    }
    f2_obs = {}
    f2_pred = {k: {} for k in ["golden", "direct_raw_dev", "rigorous_twfe_mean",
                               "rigorous_per_rig_reml", "ofs_unshrunk_cycle", "over_max_drift"]}

    for g in NETWORKS:
        d = s2_data[g]
        Y = d["Y"]
        rmask = d["reset_mask"]
        tau_mat = d["tau_mat"]
        cal_days = d["cal_days"]
        M, T = Y.shape
        c_2027 = float(plan_app[g]["cadence_operating_days_2027"])
        c_draft = float(plan_drf[g]["cadence_operating_days_2027"])

        valid_m = ~np.isnan(tau_mat)
        diag["corr_y_tau"][g] = float(np.corrcoef(Y[valid_m], tau_mat[valid_m])[0, 1])

        r = Y - Y.mean(axis=0, keepdims=True)
        nr_mask = ~rmask[:, 1:]
        adj_diff = r[:, 1:] - r[:, :-1]
        nr_var = float(np.mean(adj_diff[nr_mask] ** 2))
        sig_eps2_hat = 0.5 * nr_var
        diag["sig_eps_hat"][g] = math.sqrt(sig_eps2_hat)

        c_records = []
        cal_records = []
        all_lens = []
        c_d2_all, c_t2_all, c_d2_25, c_t2_25 = [], [], [], []
        diff2_raw_all = []
        jumps5_all, jtaus5_all, jumps_26, jtaus_26 = [], [], [], []

        for i in range(M):
            res_days = np.where(rmask[i])[0]
            for k_idx, d0 in enumerate(res_days):
                d1 = int(res_days[k_idx + 1]) if k_idx + 1 < len(res_days) else T
                L_cyc = d1 - d0
                if k_idx + 1 < len(res_days):
                    all_lens.append(L_cyc)
                if L_cyc >= 12:
                    x = tau_mat[i, d0:d1]
                    y = r[i, d0:d1]
                    xc = x - x.mean()
                    yc = y - y.mean()
                    sxx = float(np.sum(xc * xc))
                    b = float(np.sum(xc * yc) / sxx)
                    res_v = yc - b * xc
                    s2 = float(np.sum(res_v * res_v) / (L_cyc - 2))
                    c_records.append((int(d0), int(d1), int(L_cyc), b, s2 / sxx))
                    c_d2_all.append(yc * yc)
                    c_t2_all.append(xc * xc)
                    if d0 >= 250:
                        c_d2_25.append(yc * yc)
                        c_t2_25.append(xc * xc)
                    if L_cyc >= 15:
                        xcal = cal_days[d0:d1] - cal_days[d0]
                        xcalc = xcal - xcal.mean()
                        sxx_c = float(np.sum(xcalc * xcalc))
                        bc = float(np.sum(xcalc * yc) / sxx_c)
                        rvc = yc - bc * xcalc
                        s2c = float(np.sum(rvc * rvc) / (L_cyc - 2))
                        cal_records.append((bc, s2c / sxx_c))
                if L_cyc >= 2:
                    diff2_raw_all.append((r[i, d0 + 1:d1] - r[i, d0]) ** 2)
                if k_idx + 1 < len(res_days) and L_cyc >= 15 and d1 + 5 <= T:
                    next_len = (int(res_days[k_idx + 2]) if k_idx + 2 < len(res_days) else T) - d1
                    if next_len >= 5:
                        w_pre = float(np.mean(r[i, d1 - 5:d1]))
                        w_post = float(np.mean(r[i, d1:d1 + 5]))
                        t_pre = float(np.mean(tau_mat[i, d1 - 5:d1]))
                        jumps5_all.append(w_pre - w_post)
                        jtaus5_all.append(t_pre)
                if k_idx + 1 < len(res_days) and L_cyc >= 15 and d1 >= 500:
                    jumps_26.append(float(r[i, d1 - 1] - r[i, d1]))
                    jtaus_26.append(float(tau_mat[i, d1 - 1]))

        diag["hist_cycle_range"][g] = [int(min(all_lens)), int(max(all_lens))]

        def _extract(min_L=15, d0_min=0, d1_max=T):
            sub = [c for c in c_records if c[2] >= min_L and c[0] >= d0_min and c[1] <= d1_max]
            return np.array([c[3] for c in sub]), np.array([c[4] for c in sub])

        d_hats, se2s = _extract(15, 0, T)
        diag["cycle_counts"][g] = len(d_hats)

        mu_eb, sig_eb = core._fit_cycle_dl(d_hats, se2s)
        diag["fits_eb"][g] = (mu_eb, sig_eb)
        valid["cycle_eb_ols"][g] = core.s2_oos_rate(mu_eb, sig_eb, c_2027)
        draft_s2[g] = core.s2_oos_rate(mu_eb, sig_eb, c_draft)

        # Calendar-day scaled invariance check (slope per calendar day x calendar-equivalent C_2027)
        dc_arr = np.array([c[0] for c in cal_records])
        sc_arr = np.array([c[1] for c in cal_records])
        mu_cal, sig_cal = core._fit_cycle_dl(dc_arr, sc_arr)
        cal_ratio = (cal_days[-1] - cal_days[0]) / float(T - 1)
        cal_day_scaled_s2[g] = core.s2_oos_rate(mu_cal, sig_cal, c_2027 * cal_ratio)

        valid["cycle_reml_mle"][g] = core.s2_oos_rate(*core._fit_cycle_reml(d_hats, se2s), c_2027)
        valid["cycle_pm_eb"][g] = core.s2_oos_rate(*core._fit_cycle_pm(d_hats, se2s), c_2027)
        sig_unw = math.sqrt(max(float(np.var(d_hats, ddof=1) - np.mean(se2s)), 1e-8))
        valid["cycle_unw_eb"][g] = core.s2_oos_rate(float(np.mean(d_hats)), sig_unw, c_2027)

        d12, s12 = _extract(12, 0, T)
        valid["cycle_eb_min12"][g] = core.s2_oos_rate(*core._fit_cycle_dl(d12, s12), c_2027)
        valid["cycle_reml_min12"][g] = core.s2_oos_rate(*core._fit_cycle_reml(d12, s12), c_2027)
        d18, s18 = _extract(18, 0, T)
        valid["cycle_eb_min18"][g] = core.s2_oos_rate(*core._fit_cycle_dl(d18, s18), c_2027)
        d25, s25 = _extract(15, 250, T)
        valid["reml_2025_2026"][g] = core.s2_oos_rate(*core._fit_cycle_reml(d25, s25), c_2027)
        valid["eb_2025_2026"][g] = core.s2_oos_rate(*core._fit_cycle_dl(d25, s25), c_2027)

        d2_vec = np.concatenate(c_d2_all)
        t2_vec = np.concatenate(c_t2_all)
        cm = np.linalg.lstsq(np.column_stack([np.ones_like(t2_vec), t2_vec]), d2_vec, rcond=None)[0]
        valid["mom_tau2_wls"][g] = core.s2_oos_rate(mu_eb, math.sqrt(max(float(cm[1]) - mu_eb ** 2, 1e-8)), c_2027)

        d2_25 = np.concatenate(c_d2_25)
        t2_25 = np.concatenate(c_t2_25)
        cm25 = np.linalg.lstsq(np.column_stack([np.ones_like(t2_25), t2_25]), d2_25, rcond=None)[0]
        valid["mom_tau2_2526"][g] = core.s2_oos_rate(mu_eb, math.sqrt(max(float(cm25[1]) - mu_eb ** 2, 1e-8)), c_2027)

        ja = np.array(jumps5_all)
        jta = np.array(jtaus5_all)
        noise_5d = 2.0 * sig_eps2_hat / 5.0
        msq_jmp = max(float(np.sum(ja ** 2 - noise_5d) / np.sum(jta ** 2 + 4.0)), 1e-8)
        mu_jmp = float(np.sum(ja * jta) / np.sum(jta ** 2))
        valid["reset_jump_var"][g] = core.s2_oos_rate(mu_jmp, math.sqrt(max(msq_jmp - mu_jmp ** 2, 1e-8)), c_2027)

        # Shortcuts (use observed post-first-reset days for tau-based shortcuts)
        r_dm_rig = r - r.mean(axis=1, keepdims=True)
        traps["direct_raw_dev"][g] = 1000.0 * float(np.mean(np.abs(r_dm_rig) > WD.S2_TOL_MV))
        traps["calibrated_2026_raw"][g] = 1000.0 * float(np.mean(np.abs(r_dm_rig[:, 500:]) > WD.S2_TOL_MV))
        traps["cutoff_late_cycle"][g] = 1000.0 * float(np.mean(np.abs(r_dm_rig[valid_m & (tau_mat >= 22)]) > WD.S2_TOL_MV))

        # TWFE and per-rig REML on valid post-first-reset operating days
        tau_fill = np.where(valid_m, tau_mat, np.nan)
        cnt_col = np.sum(valid_m, axis=0, keepdims=True)
        t_col_mean = np.where(cnt_col > 0, np.nansum(tau_fill, axis=0, keepdims=True) / np.maximum(cnt_col, 1), np.nan)
        tau_dm = tau_fill - t_col_mean
        t_row_mean = np.nanmean(tau_dm, axis=1, keepdims=True)
        tau_dd = tau_dm - t_row_mean
        mu_twfe = float(np.nansum(tau_dd * r_dm_rig) / np.nansum(tau_dd ** 2))
        diag["twfe_mu"][g] = mu_twfe
        traps["rigorous_twfe_mean"][g] = core.s2_oos_rate(mu_twfe, 1e-6, c_2027)

        b_rig, se2_rig = np.zeros(M), np.zeros(M)
        for i in range(M):
            mi = valid_m[i]
            xr, yr = tau_dd[i, mi], r_dm_rig[i, mi]
            sxx = float(np.sum(xr * xr))
            br = float(np.sum(xr * yr) / sxx)
            res_r = yr - br * xr
            b_rig[i] = br
            se2_rig[i] = float(np.sum(res_r * res_r) / (int(np.sum(mi)) - 2)) / sxx
        mu_rig_re, sig_rig_re = core._fit_cycle_reml(b_rig, se2_rig)
        traps["rigorous_per_rig_reml"][g] = core.s2_oos_rate(mu_rig_re, sig_rig_re, c_2027)
        traps["ofs_unshrunk_cycle"][g] = core.s2_oos_rate(float(np.mean(d12)), float(np.std(d12, ddof=1)), c_2027)
        traps["hedge"][g] = 0.5 * traps["direct_raw_dev"][g] + 0.5 * traps["rigorous_per_rig_reml"][g]
        traps["generous"][g] = 1000.0 * float(np.mean(np.sqrt(np.concatenate(diff2_raw_all)) > WD.S2_TOL_MV))

        # F2: 2024-2025 train -> 2026 reset-day peer-adjusted excess RMS jump (mV)
        nr_var_26 = float(np.mean((r[:, 501:] - r[:, 500:-1])[~rmask[:, 501:]] ** 2))
        j26 = np.array(jumps_26)
        jt26 = np.array(jtaus_26)
        f2_obs[g] = math.sqrt(max(float(np.mean(j26 ** 2)) - nr_var_26, 0.0))
        rms_tau26 = math.sqrt(float(np.mean(jt26 ** 2)))
        d24, s24 = _extract(12, 0, 500)
        mu24, sig24 = core._fit_cycle_reml(d24, s24)
        f2_pred["golden"][g] = math.sqrt(mu24 ** 2 + sig24 ** 2) * rms_tau26
        f2_pred["direct_raw_dev"][g] = float(np.std(r_dm_rig[:, :500]))
        f2_pred["rigorous_twfe_mean"][g] = abs(mu_twfe) * rms_tau26
        f2_pred["rigorous_per_rig_reml"][g] = math.sqrt(mu_rig_re ** 2 + sig_rig_re ** 2) * rms_tau26
        f2_pred["ofs_unshrunk_cycle"][g] = math.sqrt(float(np.mean(d24)) ** 2 + float(np.var(d24, ddof=1))) * rms_tau26

    sig_ov = diag["fits_eb"]["WLG-02"][1]
    for g in NETWORKS:
        c27 = float(plan_app[g]["cadence_operating_days_2027"])
        traps["over_max_drift"][g] = core.s2_oos_rate(0.002, sig_ov, c27)
        f2_pred["over_max_drift"][g] = sig_ov * core.S2_PARAMS[g]["c_hist"]

    for k in f2_pred:
        diag["F2_rmse"][k] = math.sqrt(float(np.mean([(f2_pred[k][g] - f2_obs[g]) ** 2 for g in NETWORKS])))
    diag["f2_obs"] = f2_obs
    diag["f2_pred_golden"] = f2_pred["golden"]
    return valid, traps, draft_s2, cal_day_scaled_s2, diag


def _estimate_step3(s3_data):
    valid_keys = [
        "bvn_probit_mle", "logistic_mnar_mle", "probit_mnar_mle", "bvn_flex_mle",
        "bvn_cat_z_mle", "bvn_quad_x_mle", "logistic_cat_z", "probit_cat_z",
        "heckit_cf_scaled", "bvn_gl16_mle", "bvn_2025_2026_mle", "bvn_2024_2025_mle",
    ]
    valid = {k: {} for k in valid_keys}
    traps = {k: {} for k in [
        "direct_complete_case", "rigorous_aipw_x", "rigorous_aipw_xz",
        "ipw_xz", "cutoff_tier4_only", "ofs_pooled_rho",
        "calibrated_2026_cc", "hedge", "generous", "over_neg_rho_all",
    ]}
    fits_bvn = {}
    return_rates = {}
    tier_obs_rates = {}
    all_X, all_Z, all_R, all_Y, all_G = [], [], [], [], []

    for g_idx, g in enumerate(WD.NETWORKS_CORE):
        d = s3_data[g]
        X, Z, R, Y, yrs = d["X"], d["Z"], d["R"], d["Y"], d["years"]
        N = len(X)
        return_rates[g] = float(np.mean(R))
        tier_obs_rates[g] = [1000.0 * float(np.mean(Y[(R == 1) & (Z == t)])) for t in range(4)]

        all_X.append(X); all_Z.append(Z); all_R.append(R); all_Y.append(Y)
        all_G.append(np.full(N, g_idx, dtype=int))

        X1 = np.column_stack([np.ones(N), X])
        Xq = np.column_stack([np.ones(N), X, X * X])
        XZ1 = np.column_stack([np.ones(N), X, Z])
        XZc = np.column_stack([np.ones(N), X, (Z == 1.0).astype(float), (Z == 2.0).astype(float), (Z == 3.0).astype(float)])

        fb = core._fit_bvn_mle(X, Z, R, Y)
        fits_bvn[g] = fb
        valid["bvn_probit_mle"][g] = fb["prev"]
        valid["bvn_gl16_mle"][g] = core._fit_bvn_mle(X, Z, R, Y, core._GL16_U, core._GL16_WU)["prev"]
        valid["bvn_flex_mle"][g] = core._fit_bvn_design(Xq, XZc, R, Y, np.array([-0.75, 0.50, 0.0, -0.85, 0.35, 0.58, 1.16, 1.74, 0.0]))
        valid["bvn_cat_z_mle"][g] = core._fit_bvn_design(X1, XZc, R, Y, np.array([-0.75, 0.50, -0.85, 0.35, 0.58, 1.16, 1.74, 0.0]))
        valid["bvn_quad_x_mle"][g] = core._fit_bvn_design(Xq, XZ1, R, Y, np.array([-0.75, 0.50, 0.0, -0.85, 0.35, 0.58, 0.0]))
        valid["logistic_mnar_mle"][g] = core._fit_mnar_link(X1, XZ1, R, Y, special.expit, np.array([-1.2, 0.85, -1.3, 0.55, 0.95, 0.0]))
        valid["probit_mnar_mle"][g] = core._fit_mnar_link(X1, XZ1, R, Y, special.ndtr, np.array([-0.75, 0.50, -0.85, 0.35, 0.58, 0.0]))
        valid["logistic_cat_z"][g] = core._fit_mnar_link(X1, XZc, R, Y, special.expit, np.array([-1.2, 0.85, -1.3, 0.55, 0.95, 1.9, 2.85, 0.0]))
        valid["probit_cat_z"][g] = core._fit_mnar_link(X1, XZc, R, Y, special.ndtr, np.array([-0.75, 0.50, -0.85, 0.35, 0.58, 1.16, 1.74, 0.0]))
        valid["heckit_cf_scaled"][g] = core._fit_heckit_cf(X, Z, R, Y)
        m2526 = yrs >= 2025
        m2425 = yrs < 2026
        valid["bvn_2025_2026_mle"][g] = core._fit_bvn_mle(X[m2526], Z[m2526], R[m2526], Y[m2526])["prev"]
        valid["bvn_2024_2025_mle"][g] = core._fit_bvn_mle(X[m2425], Z[m2425], R[m2425], Y[m2425])["prev"]

        traps["direct_complete_case"][g] = 1000.0 * float(np.mean(Y[R == 1]))
        traps["calibrated_2026_cc"][g] = 1000.0 * float(np.mean(Y[(R == 1) & (yrs == 2026)]))
        traps["cutoff_tier4_only"][g] = 1000.0 * float(np.mean(Y[(R == 1) & (Z == 3.0)]))

        wpsx = core._fit_logit(X1, R)
        psx = np.clip(special.expit(X1 @ wpsx), 0.02, 0.99)
        womx = core._fit_logit(X1[R == 1], Y[R == 1])
        omx = special.expit(X1 @ womx)
        traps["rigorous_aipw_x"][g] = 1000.0 * float(np.mean(omx + (R / psx) * (Y - omx)))

        wpsxz = core._fit_logit(XZ1, R)
        psxz = np.clip(special.expit(XZ1 @ wpsxz), 0.02, 0.99)
        womxz = core._fit_logit(XZ1[R == 1], Y[R == 1])
        omxz = special.expit(XZ1 @ womxz)
        traps["ipw_xz"][g] = 1000.0 * float(np.sum((R / psxz) * Y) / np.sum(R / psxz))
        traps["rigorous_aipw_xz"][g] = 1000.0 * float(np.mean(omxz + (R / psxz) * (Y - omxz)))
        traps["hedge"][g] = 0.5 * traps["direct_complete_case"][g] + 0.5 * traps["rigorous_aipw_x"][g]
        traps["generous"][g] = 0.5 * traps["rigorous_aipw_x"][g] + 0.5 * traps["cutoff_tier4_only"][g]

    X_all = np.concatenate(all_X); Z_all = np.concatenate(all_Z)
    R_all = np.concatenate(all_R); Y_all = np.concatenate(all_Y); G_all = np.concatenate(all_G)
    m_r1 = R_all == 1
    nat_r_yz = float(np.corrcoef(Y_all[m_r1], Z_all[m_r1])[0, 1])

    def obj_pool_rho(th):
        c0s = th[:7]
        c1, g0, g1, g2, atanh_r = th[7:]
        ar = float(np.clip(atanh_r, -2.2, 2.2))
        rho_h = math.tanh(ar)
        nll, g_ey, g_er, g_ar = core._bvn_nll_and_grad(c0s[G_all] + c1 * X_all, g0 + g1 * X_all + g2 * Z_all, rho_h, R_all, Y_all, 1.0 - rho_h * rho_h)
        grad = np.zeros(12)
        for j in range(7):
            grad[j] = float(np.sum(g_ey[G_all == j]))
        grad[7] = float(np.sum(g_ey * X_all)); grad[8] = float(np.sum(g_er))
        grad[9] = float(np.sum(g_er * X_all)); grad[10] = float(np.sum(g_er * Z_all)); grad[11] = g_ar
        return nll, grad
    x0_pr = [fits_bvn[g]["c0"] for g in WD.NETWORKS_CORE] + [0.52, -0.86, 0.36, 0.58, 0.0]
    rpr = optimize.minimize(obj_pool_rho, x0_pr, method="BFGS", jac=True, options={"gtol": 1e-3})
    rho_pooled = math.tanh(float(np.clip(rpr.x[11], -2.2, 2.2)))
    for g_idx, g in enumerate(WD.NETWORKS_CORE):
        traps["ofs_pooled_rho"][g] = 1000.0 * float(np.mean(special.ndtr(rpr.x[g_idx] + rpr.x[7] * s3_data[g]["X"])))

    rho_ov = -0.78
    for g in WD.NETWORKS_CORE:
        d = s3_data[g]
        def obj_fix_rho(th):
            c0, c1, g0, g1, g2 = th
            nll, g_ey, g_er, _ = core._bvn_nll_and_grad(c0 + c1 * d["X"], g0 + g1 * d["X"] + g2 * d["Z"], rho_ov, d["R"], d["Y"], 0.0)
            return nll, np.array([float(np.sum(g_ey)), float(np.sum(g_ey * d["X"])),
                                  float(np.sum(g_er)), float(np.sum(g_er * d["X"])), float(np.sum(g_er * d["Z"]))])
        rov = optimize.minimize(obj_fix_rho, [-0.7, 0.5, -0.85, 0.35, 0.58], method="BFGS", jac=True, options={"gtol": 1e-4})
        traps["over_neg_rho_all"][g] = 1000.0 * float(np.mean(special.ndtr(rov.x[0] + rov.x[1] * d["X"])))

    f3_obs = {}
    f3_pred = {k: {} for k in ["golden", "direct_complete_case", "rigorous_aipw_x", "ofs_pooled_rho", "over_neg_rho_all"]}
    for g_idx, g in enumerate(WD.NETWORKS_CORE):
        d = s3_data[g]
        m24, m26 = d["years"] < 2026, d["years"] == 2026
        f3_obs[g] = 100.0 * (float(np.mean(d["Y"][m26 & (d["R"] == 1) & (d["Z"] == 3.0)])) -
                             float(np.mean(d["Y"][m26 & (d["R"] == 1) & (d["Z"] == 0.0)])))
        fb24 = core._fit_bvn_mle(d["X"][m24], d["Z"][m24], d["R"][m24], d["Y"][m24])
        X26 = d["X"][m26]
        _, p11_3, p10_3 = core._bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 3.0, fb24["rho"])
        _, p11_0, p10_0 = core._bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 0.0, fb24["rho"])
        f3_pred["golden"][g] = 100.0 * (float(np.mean(p11_3) / np.mean(p11_3 + p10_3)) - float(np.mean(p11_0) / np.mean(p11_0 + p10_0)))
        f3_pred["direct_complete_case"][g] = 0.0
        f3_pred["rigorous_aipw_x"][g] = 0.0
        _, pp11_3, pp10_3 = core._bvn_probs(rpr.x[g_idx] + rpr.x[7] * X26, rpr.x[8] + rpr.x[9] * X26 + rpr.x[10] * 3.0, rho_pooled)
        _, pp11_0, pp10_0 = core._bvn_probs(rpr.x[g_idx] + rpr.x[7] * X26, rpr.x[8] + rpr.x[9] * X26 + rpr.x[10] * 0.0, rho_pooled)
        f3_pred["ofs_pooled_rho"][g] = 100.0 * (float(np.mean(pp11_3) / np.mean(pp11_3 + pp10_3)) - float(np.mean(pp11_0) / np.mean(pp11_0 + pp10_0)))
        _, po11_3, po10_3 = core._bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 3.0, rho_ov)
        _, po11_0, po10_0 = core._bvn_probs(fb24["c0"] + fb24["c1"] * X26, fb24["g0"] + fb24["g1"] * X26 + fb24["g2"] * 0.0, rho_ov)
        f3_pred["over_neg_rho_all"][g] = 100.0 * (float(np.mean(po11_3) / np.mean(po11_3 + po10_3)) - float(np.mean(po11_0) / np.mean(po11_0 + po10_0)))

    f3_rmse = {k: math.sqrt(float(np.mean([(f3_pred[k][g] - f3_obs[g]) ** 2 for g in NETWORKS]))) for k in f3_pred}
    return valid, traps, dict(
        fits_bvn=fits_bvn, nat_r_yz=nat_r_yz, rho_pooled=rho_pooled,
        return_rates=return_rates, tier_obs_rates=tier_obs_rates,
        F3_rmse=f3_rmse, f3_obs=f3_obs, f3_pred_golden=f3_pred["golden"],
    )


def compute_all(target_dir=TARGET, write_outputs=True):
    s1_data, s2_data, s3_data, plan_app, plan_drf, cleaning = _load_target_data(target_dir)

    s1_valid, s1_traps, d1 = _estimate_step1(s1_data)
    s2_valid, s2_traps, draft_s2, cal_day_s2, d2 = _estimate_step2(s2_data, plan_app, plan_drf)
    s3_valid, s3_traps, d3 = _estimate_step3(s3_data)

    g1 = s1_valid["ln_joint_mle"]
    g2 = s2_valid["cycle_eb_ols"]
    g3 = s3_valid["bvn_probit_mle"]

    # Assert near-zero drift vs frozen core.py!
    _, c_v1, _, _, _ = core.run_step1(WD.SEED)
    _, c_v2, _, _, _ = core.run_step2(WD.SEED)
    _, c_v3, _, _, _ = core.run_step3(WD.SEED)
    max_drift_s1 = max(abs(g1[g] - c_v1["ln_joint_mle"][g]) for g in NETWORKS)
    max_drift_s2 = max(abs(g2[g] - c_v2["cycle_eb_ols"][g]) for g in NETWORKS)
    max_drift_s3 = max(abs(g3[g] - c_v3["bvn_probit_mle"][g]) for g in NETWORKS)
    assert max_drift_s1 < 0.02, f"Step 1 drift vs core.py: {max_drift_s1}"
    assert max_drift_s2 < 0.05, f"Step 2 drift vs core.py: {max_drift_s2}"
    assert max_drift_s3 < 0.05, f"Step 3 drift vs core.py: {max_drift_s3}"

    gold_tot = core.combine(g1, g2, g3)
    gold_call_info = _call_label_list(gold_tot)
    gold_call = gold_call_info["call_tokens"]

    # Bands across 12 valid variants per step (H29 floor/ceil)
    s1_keys = list(s1_valid.keys())
    s2_keys = list(s2_valid.keys())
    s3_keys = list(s3_valid.keys())
    bands = {
        "step1": {g: _band_rounded(g1[g], [s1_valid[k][g] for k in s1_keys]) for g in NETWORKS},
        "step2": {g: _band_rounded(g2[g], [s2_valid[k][g] for k in s2_keys]) for g in NETWORKS},
        "step3": {g: _band_rounded(g3[g], [s3_valid[k][g] for k in s3_keys]) for g in NETWORKS},
    }

    # Verify calendar-day scaled Step 2 sits inside Step 2 bands
    for g in NETWORKS:
        lo2, hi2 = bands["step2"][g]
        assert lo2 <= cal_day_s2[g] <= hi2, f"cal_day_s2 out of band on {g}: {cal_day_s2[g]:.2f} vs [{lo2}, {hi2}]"

    # Full 1,728 Cartesian crosses
    fam_tot = {g: [] for g in NETWORKS}
    cart_flips = 0
    worst_gap34 = 1e9
    worst_gap45 = 1e9
    for k1, k2, k3 in itertools.product(s1_keys, s2_keys, s3_keys):
        ct = core.combine(s1_valid[k1], s2_valid[k2], s3_valid[k3])
        for g in NETWORKS:
            fam_tot[g].append(ct[g])
        if _call_label_list(ct)["call_tokens"] != gold_call:
            cart_flips += 1
        sv = sorted(ct.values(), reverse=True)
        worst_gap34 = min(worst_gap34, sv[2] - sv[3])
        worst_gap45 = min(worst_gap45, sv[3] - sv[4])

    cart_max_dev = {g: max(abs(v - gold_tot[g]) for v in fam_tot[g]) for g in NETWORKS}
    mrg_ratios = {}
    for g in NETWORKS:
        others = sorted((gold_tot[h] for h in NETWORKS if h != g), reverse=True)
        mrg_ratios[g] = abs(gold_tot[g] - others[2]) / max(cart_max_dev[g], 1e-9)
    min_mrg_net = min(NETWORKS, key=lambda g: mrg_ratios[g])

    # Default reflex/rigorous shortcut components
    h1 = s1_traps["pooled_interval_mle"]
    h2 = s2_traps["direct_raw_dev"]
    h3 = s3_traps["rigorous_aipw_xz"]

    # Build named routes
    route_defs = {
        "golden": (g1, g2, g3),
        "direct": (s1_traps["direct_raw_tail"], s2_traps["direct_raw_dev"], s3_traps["direct_complete_case"]),
        "rigorous": (h1, h2, h3),
        "armfe_perrig_aipwx": (s1_traps["rigorous_arm_fe"], s2_traps["rigorous_per_rig_reml"], s3_traps["rigorous_aipw_x"]),
        "pool_twfe_aipwx": (s1_traps["pooled_interval_mle"], s2_traps["rigorous_twfe_mean"], s3_traps["rigorous_aipw_x"]),
        "drop_S1": (h1, g2, g3),
        "drop_S2": (g1, h2, g3),
        "drop_S3": (g1, g2, h3),
        "drop_S1_armfe": (s1_traps["rigorous_arm_fe"], g2, g3),
        "drop_S2_perrig": (g1, s2_traps["rigorous_per_rig_reml"], g3),
        "drop_S2_twfe": (g1, s2_traps["rigorous_twfe_mean"], g3),
        "drop_S1_S2": (h1, h2, g3),
        "drop_S1_S3": (h1, g2, h3),
        "drop_S2_S3": (g1, h2, h3),
        "ofs_S1": (s1_traps["ofs_mean_only"], g2, g3),
        "ofs_S2": (g1, s2_traps["ofs_unshrunk_cycle"], g3),
        "ofs_S3": (g1, g2, s3_traps["ofs_pooled_rho"]),
        "over_S1": (s1_traps["over_max_gamma"], g2, g3),
        "over_S2": (g1, s2_traps["over_max_drift"], g3),
        "over_S3": (g1, g2, s3_traps["over_neg_rho_all"]),
        "calibrated": (s1_traps["calibrated_2026_raw"], s2_traps["calibrated_2026_raw"], s3_traps["calibrated_2026_cc"]),
        "cutoff": (s1_traps["mid_arm_only"], s2_traps["cutoff_late_cycle"], s3_traps["cutoff_tier4_only"]),
        "generous": (s1_traps["generous"], s2_traps["generous"], s3_traps["generous"]),
        "hedge": (s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"]),
        "draft_2026": (g1, draft_s2, g3),
    }
    routes_out = {}
    for nm, (c1, c2, c3) in route_defs.items():
        ct = core.combine(c1, c2, c3)
        ci = _call_label_list(ct)
        routes_out[nm] = {
            "top3_ordered": ci["top3_ordered"],
            "runner_up": ci["runner_up"],
            "call_tokens": ci["call_tokens"],
            "totals": {g: _r2(ct[g]) for g in NETWORKS},
        }

    # Live +/- 15-20% forcing perturbations on weights & screen (for effort.py forcing gate)
    perturbations = []
    for pname, (pw1, pw2, pw3, pscr) in [
        ("W1_plus_15pct", (WD.W1 * 1.15, WD.W2, WD.W3, WD.SCREEN_NZD_K)),
        ("W1_minus_15pct", (WD.W1 * 0.85, WD.W2, WD.W3, WD.SCREEN_NZD_K)),
        ("W2_plus_15pct", (WD.W1, WD.W2 * 1.15, WD.W3, WD.SCREEN_NZD_K)),
        ("W2_minus_15pct", (WD.W1, WD.W2 * 0.85, WD.W3, WD.SCREEN_NZD_K)),
        ("W3_plus_15pct", (WD.W1, WD.W2, WD.W3 * 1.15, WD.SCREEN_NZD_K)),
        ("W3_minus_15pct", (WD.W1, WD.W2, WD.W3 * 0.85, WD.SCREEN_NZD_K)),
        ("Screen_plus_20k", (WD.W1, WD.W2, WD.W3, WD.SCREEN_NZD_K + 20.0)),
        ("Screen_minus_20k", (WD.W1, WD.W2, WD.W3, WD.SCREEN_NZD_K - 20.0)),
        ("Calendar_day_scaled_S2", (WD.W1, WD.W2, WD.W3, WD.SCREEN_NZD_K)),
    ]:
        if pname == "Calendar_day_scaled_S2":
            pt = {g: pw1 * g1[g] + pw2 * cal_day_s2[g] + pw3 * g3[g] for g in NETWORKS}
        else:
            pt = {g: pw1 * g1[g] + pw2 * g2[g] + pw3 * g3[g] for g in NETWORKS}
        above = sorted([g for g in NETWORKS if pt[g] >= pscr], key=lambda g: (-pt[g], g))
        ans = sorted(above[:3]) + [f"RUNNER_UP:{above[3] if len(above) >= 4 else 'NONE'}"]
        perturbations.append({"name": pname, "answer": ans})

    # Falsification metrics (all 100% coherent held-out 2026 benchmarks)
    f1g, f2g, f3g = d1["F1_rmse"]["golden"], d2["F2_rmse"]["golden"], d3["F3_rmse"]["golden"]
    def _comp(r1, r2, r3):
        return (r1 / f1g + r2 / f2g + r3 / f3g) / 3.0

    falsification = {
        "f1_golden": _r2(f1g),
        "f1_direct": _r2(d1["F1_rmse"]["direct_raw_tail"]),
        "f1_pooled_mle": _r2(d1["F1_rmse"]["pooled_interval_mle"]),
        "f1_arm_fe": _r2(d1["F1_rmse"]["rigorous_arm_fe"]),
        "f1_ofs_pooled_gamma": _r2(d1["F1_rmse"]["ofs_pooled_gamma"]),
        "f1_over_gamma": _r2(d1["F1_rmse"]["over_max_gamma"]),
        "f2_golden": _r3(f2g),
        "f2_direct": _r3(d2["F2_rmse"]["direct_raw_dev"]),
        "f2_twfe_mean": _r3(d2["F2_rmse"]["rigorous_twfe_mean"]),
        "f2_per_rig_reml": _r3(d2["F2_rmse"]["rigorous_per_rig_reml"]),
        "f2_ofs_unshrunk": _r3(d2["F2_rmse"]["ofs_unshrunk_cycle"]),
        "f2_over_drift": _r3(d2["F2_rmse"]["over_max_drift"]),
        "f3_golden": _r2(f3g),
        "f3_complete_case": _r2(d3["F3_rmse"]["direct_complete_case"]),
        "f3_mar_aipw": _r2(d3["F3_rmse"]["rigorous_aipw_x"]),
        "f3_ofs_pooled_rho": _r2(d3["F3_rmse"]["ofs_pooled_rho"]),
        "f3_over_neg_rho": _r2(d3["F3_rmse"]["over_neg_rho_all"]),
        "comp_direct": _r2(_comp(d1["F1_rmse"]["direct_raw_tail"], d2["F2_rmse"]["direct_raw_dev"], d3["F3_rmse"]["direct_complete_case"])),
        "comp_rigorous": _r2(_comp(d1["F1_rmse"]["pooled_interval_mle"], d2["F2_rmse"]["direct_raw_dev"], d3["F3_rmse"]["rigorous_aipw_x"])),
        "comp_armfe_perrig_mar": _r2(_comp(d1["F1_rmse"]["rigorous_arm_fe"], d2["F2_rmse"]["rigorous_per_rig_reml"], d3["F3_rmse"]["rigorous_aipw_x"])),
        "comp_pool_twfe_mar": _r2(_comp(d1["F1_rmse"]["pooled_interval_mle"], d2["F2_rmse"]["rigorous_twfe_mean"], d3["F3_rmse"]["rigorous_aipw_x"])),
        "comp_ofs_all": _r2(_comp(d1["F1_rmse"]["ofs_pooled_gamma"], d2["F2_rmse"]["ofs_unshrunk_cycle"], d3["F3_rmse"]["ofs_pooled_rho"])),
        "comp_over_all": _r2(_comp(d1["F1_rmse"]["over_max_gamma"], d2["F2_rmse"]["over_max_drift"], d3["F3_rmse"]["over_neg_rho_all"])),
        "s2_max_abs_corr_y_tau": _r4(max(abs(v) for v in d2["corr_y_tau"].values())),
        "s2_max_abs_twfe_mu": _r4(max(abs(v) for v in d2["twfe_mu"].values())),
        "s3_nat_pooled_corr_yz": _r4(d3["nat_r_yz"]),
        "s3_pooled_rho": _r4(d3["rho_pooled"]),
        "s1_pooled_gamma": _r4(d1["g_pooled"]),
    }

    # Support-capped Step 2 diagnostic: capping TRG-05 at max 50d and NPE-07 at max 60d
    s2_cap_npe = core.s2_oos_rate(d2["fits_eb"]["NPE-07"][0], d2["fits_eb"]["NPE-07"][1], float(d2["hist_cycle_range"]["NPE-07"][1]))
    s2_cap_npe_tot = WD.W1 * g1["NPE-07"] + WD.W2 * s2_cap_npe + WD.W3 * g3["NPE-07"]
    min_npe_cart_margin = min(v - WD.SCREEN_NZD_K for v in fam_tot["NPE-07"])
    npe_screen_ratio = (gold_tot["NPE-07"] - WD.SCREEN_NZD_K) / max(cart_max_dev["NPE-07"], 1e-9)

    # Build per-network summary ranked descending by unrounded gold_tot
    ranked_nets = sorted(NETWORKS, key=lambda g: (-gold_tot[g], g))
    rank_of = {g: i + 1 for i, g in enumerate(ranked_nets)}
    networks_out = {}
    triage_table = []
    for g in NETWORKS:
        m = WD.NETWORK_META[g]
        tot_g = gold_tot[g]
        rk = rank_of[g]
        clears = tot_g >= WD.SCREEN_NZD_K
        if clears and rk <= 3:
            desig = "Priority Intervention (2027)"
        elif clears and rk == 4:
            desig = "Next-in-Line Runner-Up"
        else:
            desig = "Routine Monitoring"
        rec = {
            "network_code": g,
            "network_name": m["name"],
            "island": m["island"],
            "active_rigs_2027": m["active_rigs"],
            "cadence_operating_days_2027": int(plan_app[g]["cadence_operating_days_2027"]),
            "draft_cadence_operating_days_2027": int(plan_drf[g]["cadence_operating_days_2027"]),
            "hist_cycle_min_days": d2["hist_cycle_range"][g][0],
            "hist_cycle_max_days": d2["hist_cycle_range"][g][1],
            "rank_2027": rk,
            "clears_340k_screen": "YES" if clears else "NO",
            "triage_designation": desig,
            "s1_golden": _r2(g1[g]),
            "s1_unrounded": float(g1[g]),
            "s1_band": bands["step1"][g],
            "s1_probit_at_100": _r2(d1["probit_at_100"][g]),
            "s1_mu": _r4(d1["fits_ln"][g]["mu"]),
            "s1_sigma": _r4(d1["fits_ln"][g]["sigma"]),
            "s1_gamma": _r4(d1["fits_ln"][g]["gamma"]),
            "s1_arm_obs_tail": [_r2(v) for v in d1["arm_obs_tail"][g]],
            "s1_direct": _r2(s1_traps["direct_raw_tail"][g]),
            "s1_pooled_mle": _r2(s1_traps["pooled_interval_mle"][g]),
            "s1_arm_fe": _r2(s1_traps["rigorous_arm_fe"][g]),
            "s1_mid_arm": _r2(s1_traps["mid_arm_only"][g]),
            "s1_ofs_mean_only": _r2(s1_traps["ofs_mean_only"][g]),
            "s1_ofs_pooled_gamma": _r2(s1_traps["ofs_pooled_gamma"][g]),
            "s1_over": _r2(s1_traps["over_max_gamma"][g]),
            "s2_golden": _r2(g2[g]),
            "s2_unrounded": float(g2[g]),
            "s2_band": bands["step2"][g],
            "s2_mu_eb": _r4(d2["fits_eb"][g][0]),
            "s2_sig_eb": _r4(d2["fits_eb"][g][1]),
            "s2_sig_eps": _r3(d2["sig_eps_hat"][g]),
            "s2_cycles_n": int(d2["cycle_counts"][g]),
            "s2_corr_y_tau": _r4(d2["corr_y_tau"][g]),
            "s2_twfe_mu": _r4(d2["twfe_mu"][g]),
            "s2_cal_day_scaled": _r2(cal_day_s2[g]),
            "s2_draft_2026": _r2(draft_s2[g]),
            "s2_direct": _r2(s2_traps["direct_raw_dev"][g]),
            "s2_twfe": _r2(s2_traps["rigorous_twfe_mean"][g]),
            "s2_per_rig_reml": _r2(s2_traps["rigorous_per_rig_reml"][g]),
            "s2_ofs_unshrunk": _r2(s2_traps["ofs_unshrunk_cycle"][g]),
            "s2_over": _r2(s2_traps["over_max_drift"][g]),
            "s3_golden": _r2(g3[g]),
            "s3_unrounded": float(g3[g]),
            "s3_band": bands["step3"][g],
            "s3_c0": _r4(d3["fits_bvn"][g]["c0"]),
            "s3_c1": _r4(d3["fits_bvn"][g]["c1"]),
            "s3_rho": _r4(d3["fits_bvn"][g]["rho"]),
            "s3_return_rate": _r4(d3["return_rates"][g]),
            "s3_tier_obs_rates": [_r2(v) for v in d3["tier_obs_rates"][g]],
            "s3_direct_cc": _r2(s3_traps["direct_complete_case"][g]),
            "s3_aipw_x": _r2(s3_traps["rigorous_aipw_x"][g]),
            "s3_aipw_xz": _r2(s3_traps["rigorous_aipw_xz"][g]),
            "s3_ipw_xz": _r2(s3_traps["ipw_xz"][g]),
            "s3_tier4_only": _r2(s3_traps["cutoff_tier4_only"][g]),
            "s3_ofs_pooled_rho": _r2(s3_traps["ofs_pooled_rho"][g]),
            "s3_over": _r2(s3_traps["over_neg_rho_all"][g]),
            "w1_loss_nzd_k": _r2(WD.W1 * g1[g]),
            "w2_loss_nzd_k": _r2(WD.W2 * g2[g]),
            "w3_loss_nzd_k": _r2(WD.W3 * g3[g]),
            "total_loss_nzd_k": _r2(tot_g),
            "total_loss_unrounded": float(tot_g),
            "margin_vs_screen_nzd_k": _r2(tot_g - WD.SCREEN_NZD_K),
            "cart_max_dev": _r2(cart_max_dev[g]),
            "f1_2026_rmse_pp": _r2(d1["f1_net"][g]),
            "f2_2026_obs_mv": _r3(d2["f2_obs"][g]),
            "f2_2026_pred_mv": _r3(d2["f2_pred_golden"][g]),
            "f3_2026_obs_pp": _r2(d3["f3_obs"][g]),
            "f3_2026_pred_pp": _r2(d3["f3_pred_golden"][g]),
        }
        networks_out[g] = rec

    for g in ranked_nets:
        triage_table.append(networks_out[g])

    g_sorted_vals = [gold_tot[g] for g in ranked_nets]
    figures = {
        "task": "task6",
        "architecture": 14,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "standard_id": WD.STANDARD_ID,
        "screen_nzd_k": WD.SCREEN_NZD_K,
        "w1_nzd_k": WD.W1,
        "w2_nzd_k": WD.W2,
        "w3_nzd_k": WD.W3,
        "top3_ordered": gold_call_info["top3_ordered"],
        "runner_up": gold_call_info["runner_up"],
        "deferred_ordered": gold_call_info["deferred_ordered"],
        "call_answer_list": gold_call,
        "golden_gap34_nzd_k": _r2(g_sorted_vals[2] - g_sorted_vals[3]),
        "golden_gap45_nzd_k": _r2(g_sorted_vals[3] - g_sorted_vals[4]),
        "golden_npe_vs_screen_nzd_k": _r2(gold_tot["NPE-07"] - WD.SCREEN_NZD_K),
        "min_cart_npe_vs_screen_nzd_k": _r2(min_npe_cart_margin),
        "npe_screen_margin_ratio": _r2(npe_screen_ratio),
        "s2_support_capped_npe_loss_nzd_k": _r2(s2_cap_npe_tot),
        "cartesian_combos": 1728,
        "cartesian_flips": cart_flips,
        "worst_cartesian_gap34": _r2(worst_gap34),
        "worst_cartesian_gap45": _r2(worst_gap45),
        "nearest_margin_terminal": min_mrg_net,
        "nearest_margin_ratio_maxdev": _r2(mrg_ratios[min_mrg_net]),
        "core_drift": {
            "max_s1": _r4(max_drift_s1),
            "max_s2": _r4(max_drift_s2),
            "max_s3": _r4(max_drift_s3),
        },
        "cleaning": cleaning,
        "r1_controls": {
            "brackets_clean_rows": cleaning["brackets_clean_rows"],
            "telemetry_clean_rows": cleaning["telemetry_clean_rows"],
            "verif_clean_rows": cleaning["verif_clean_rows"],
            "approved_wlg_cadence": int(plan_app["WLG-02"]["cadence_operating_days_2027"]),
        },
        "step1_graded": {g: _r2(g1[g]) for g in core.S1_GRADED},
        "step2_graded": {g: _r2(g2[g]) for g in core.S2_GRADED},
        "step3_graded": {g: _r2(g3[g]) for g in core.S3_GRADED},
        "r5_verification": {
            "f1_rmse": falsification["f1_golden"],
            "f2_rmse": falsification["f2_golden"],
            "f3_rmse": falsification["f3_golden"],
        },
        "bands": bands,
        "networks": networks_out,
        "triage_table": triage_table,
        "variants_s1": {k: {g: _r2(v[g]) for g in NETWORKS} for k, v in s1_valid.items()},
        "variants_s2": {k: {g: _r2(v[g]) for g in NETWORKS} for k, v in s2_valid.items()},
        "variants_s3": {k: {g: _r2(v[g]) for g in NETWORKS} for k, v in s3_valid.items()},
        "routes": routes_out,
        "falsification": falsification,
        "constants": {
            "total_active_rigs": sum(WD.NETWORK_META[g]["active_rigs"] for g in NETWORKS),
            "scale_per_1000": 1000,
            "single_step_variants": 36,
            "s1_edges": [0, 25, 45, 70, 100, 145],
            "s1_arms": list(WD.S1_ARM_VALUES),
            "s1_tau_nzd_k": WD.S1_TAU_NZD_K,
            "s2_tol_mv": WD.S2_TOL_MV,
            "s2_min_cycle_days": 15,
            "s2_fleet_cycle_min": min(v[0] for v in d2["hist_cycle_range"].values()),
            "s2_fleet_cycle_max": max(v[1] for v in d2["hist_cycle_range"].values()),
            "s2_op_days_per_yr": WD.S2_OP_DAYS_PER_YR,
            "s3_overall_return_pct": _r2(100.0 * float(np.mean(list(d3["return_rates"].values())))),
            "s3_overall_missing_pct": _r2(100.0 * (1.0 - float(np.mean(list(d3["return_rates"].values()))))),
            "g_over_s1": 0.66,
            "rho_over_s3": -0.78,
            "gl_nodes_bvn": 12,
            "gl_nodes_s2": 40,
        },
    }

    # effort.json matching DESIGN_NOTE.md exact hurried classes & valid precedents.json IDs
    effort = {
        "task": "task6",
        "architecture": 14,
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2024-2026 TPI archives and APPROVED_2027 cadences",
                "graded_as": "Instruction following",
                "figure": "r1_controls",
                "depends": [],
                "independent": "network_code_crosswalk.csv, network_calibration_plan_2027.xlsx",
                "golden": figures["r1_controls"],
                "bands": {
                    "brackets_clean_rows": [42000, 42000],
                    "telemetry_clean_rows": [231000, 231000],
                    "verif_clean_rows": [84000, 84000],
                    "approved_wlg_cadence": [88, 88],
                },
                "precedent": ["R01", "R02"],
                "passes": {
                    "quick": {
                        "brackets_clean_rows": cleaning["brackets_raw_rows"],
                        "telemetry_clean_rows": cleaning["telemetry_raw_rows"],
                        "verif_clean_rows": cleaning["verif_raw_rows"],
                        "approved_wlg_cadence": int(plan_drf["WLG-02"]["cadence_operating_days_2027"]),
                    },
                    "careful": figures["r1_controls"],
                    "thorough": figures["r1_controls"],
                },
            },
            {
                "id": "R2",
                "name": "Step 1 estimated 2027 major repair-severity tail rate (> NZD 100k per 1,000 incidents)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "field_severity_brackets_2024_2026.csv, field_assessment_dispatch_2024_2026.csv",
                "golden": figures["step1_graded"],
                "bands": {g: bands["step1"][g] for g in core.S1_GRADED},
                "precedent": ["L102", "L90", "L09"],
                "passes": {
                    "quick": {g: _r2(s1_traps["direct_raw_tail"][g]) for g in core.S1_GRADED},
                    "careful": {g: _r2(h1[g]) for g in core.S1_GRADED},
                    "thorough": figures["step1_graded"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 estimated 2027 between-calibration out-of-tolerance rate (> +/- 4.0 mV per 1,000 rig-days)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "daily_rig_telemetry_2024_2026.csv, calibration_reset_log_2024_2026.csv, network_calibration_plan_2027.xlsx",
                "golden": figures["step2_graded"],
                "bands": {g: bands["step2"][g] for g in core.S2_GRADED},
                "precedent": ["L127", "L28"],
                "passes": {
                    "quick": {g: _r2(s2_traps["direct_raw_dev"][g]) for g in core.S2_GRADED},
                    "careful": {g: _r2(h2[g]) for g in core.S2_GRADED},
                    "thorough": figures["step2_graded"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 estimated 2027 post-commissioning severe-fault prevalence (per 1,000 modules)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "commissioning_verification_2024_2026.csv, outreach_contact_attempts_2024_2026.csv",
                "golden": figures["step3_graded"],
                "bands": {g: bands["step3"][g] for g in core.S3_GRADED},
                "precedent": ["L120", "L124"],
                "passes": {
                    "quick": {g: _r2(s3_traps["direct_complete_case"][g]) for g in core.S3_GRADED},
                    "careful": {g: _r2(h3[g]) for g in core.S3_GRADED},
                    "thorough": figures["step3_graded"],
                },
            },
            {
                "id": "R5",
                "name": "Chronological 2024-2025 -> 2026 archive verification metrics F1, F2, F3",
                "graded_as": "Step-by-Step only",
                "figure": "r5_verification",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": figures["r5_verification"],
                "bands": {"f1_rmse": [0.0, 5.0], "f2_rmse": [0.0, 1.0], "f3_rmse": [0.0, 6.0]},
                "precedent": ["L120", "L01"],
                "passes": {
                    "quick": {"f1_rmse": falsification["f1_direct"], "f2_rmse": falsification["f2_direct"], "f3_rmse": falsification["f3_complete_case"]},
                    "careful": {"f1_rmse": falsification["f1_pooled_mle"], "f2_rmse": falsification["f2_direct"], "f3_rmse": falsification["f3_mar_aipw"]},
                    "thorough": figures["r5_verification"],
                },
            },
            {
                "id": "R6",
                "name": "2027 Priority Top-3 networks clearing NZD 340.0k screen plus #4 runner-up",
                "graded_as": "Recommendation",
                "figure": "call_answer_list",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_call,
                "precedent": ["L11", "L76"],
                "passes": {
                    "quick": routes_out["direct"]["call_tokens"],
                    "careful": routes_out["rigorous"]["call_tokens"],
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Field repair assessments recorded in six fixed brackets under randomized opening reference bands are pulled toward the opening band and have within-arm log dispersion compressed by one minus the anchoring pull.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Daily rig telemetry mixes shared regional daily load, permanent rig baselines, and zero-mean per-cycle random drift rates that reset on calibration dates logged without as-found errors.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Post-commissioning verification records are nearly half unobserved with opposite-signed outcome-dependent selection across regional networks, identified by an exogenous four-tier outreach retry schedule.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": nm, "answer": info["call_tokens"], **({"golden": True} if nm == "golden" else {})}
            for nm, info in routes_out.items()
            if nm != "draft_2026"
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": gold_call,
            "golden_family": [
                {"name": "Golden (LogNormal Anchoring MLE + Per-Cycle DL-EB + Per-Network BVN Probit MLE)", "answer": gold_call},
                {"name": "Student-t(12) Anchoring MLE + Per-Cycle REML + Logistic MNAR MLE", "answer": _call_label_list(core.combine(s1_valid["t12_joint_mle"], s2_valid["cycle_reml_mle"], s3_valid["logistic_mnar_mle"]))["call_tokens"]},
                {"name": "Log-Logistic Anchoring MLE + Cycle-Centered MoM + Probit MNAR MLE", "answer": _call_label_list(core.combine(s1_valid["ll_joint_mle"], s2_valid["mom_tau2_wls"], s3_valid["probit_mnar_mle"]))["call_tokens"]},
                {"name": "Two-Step Arm Inversion + 5-Day Reset Jump Var + Heteroskedastic Heckit CF", "answer": _call_label_list(core.combine(s1_valid["two_step_arm_inv"], s2_valid["reset_jump_var"], s3_valid["heckit_cf_scaled"]))["call_tokens"]},
                {"name": "Minimum-Chi2 Anchoring + Paule-Mandel EB + Flexible BVN(X^2, cat-Z)", "answer": _call_label_list(core.combine(s1_valid["min_chi2_ln"], s2_valid["cycle_pm_eb"], s3_valid["bvn_flex_mle"]))["call_tokens"]},
            ],
            "shortcuts": [
                {"name": "Direct raw defaults (raw >100k bracket + raw peer dev + complete-case)", "answer": routes_out["direct"]["call_tokens"]},
                {"name": "Rigorous standard (pooled interval MLE + raw peer dev + MAR AIPW(X,Z))", "answer": routes_out["rigorous"]["call_tokens"]},
                {"name": "Frontier Comb B (arm-FE interval MLE + per-rig REML + MAR AIPW(X))", "answer": routes_out["armfe_perrig_aipwx"]["call_tokens"]},
                {"name": "Frontier Comb C (pooled interval MLE + TWFE mean + MAR AIPW(X))", "answer": routes_out["pool_twfe_aipwx"]["call_tokens"]},
            ],
            "perturbations": perturbations,
            "nearest_margin": _r2(worst_gap34),
            "nearest_margin_ratio": _r2(mrg_ratios[min_mrg_net]),
        },
        "factorial": {
            "golden_answer": gold_call,
            "reflex_route": {"answer": routes_out["rigorous"]["call_tokens"]},
            "judgments": [
                {
                    "id": "S1", "kind": "stump", "step": "step1",
                    "name": "Per-network joint 3-arm starting-point anchoring mean-and-SD decompression",
                    "precedent": ["L102", "L90", "L09"],
                    "dropped": {"answer": routes_out["drop_S1"]["call_tokens"], "results_moved": ["R2"]},
                    "alone": {"answer": routes_out["drop_S2_S3"]["call_tokens"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2", "kind": "stump", "step": "step2",
                    "name": "Per-cycle calibration-reset random-slope variance-components deconvolution",
                    "precedent": ["L127", "L28"],
                    "dropped": {"answer": routes_out["drop_S2"]["call_tokens"], "results_moved": ["R3"]},
                    "alone": {"answer": routes_out["drop_S1_S3"]["call_tokens"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3", "kind": "stump", "step": "step3",
                    "name": "Per-network MNAR selection MLE identified via exogenous 4-tier outreach retries",
                    "precedent": ["L120", "L124"],
                    "dropped": {"answer": routes_out["drop_S3"]["call_tokens"], "results_moved": ["R4"]},
                    "alone": {"answer": routes_out["drop_S1_S2"]["call_tokens"], "results_rescued": ["R4"]},
                },
                {
                    "id": "R1", "kind": "reflex",
                    "name": "Legacy Q1 2024 depot crosswalk, primary-key deduplication, and APPROVED_2027 filter",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    if write_outputs:
        fig_path = os.path.join(HERE, "figures.json")
        eff_path = os.path.join(HERE, "effort.json")
        with open(fig_path, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(eff_path, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
        print(f"Wrote {fig_path} and {eff_path}")
        print(
            f"Top-3: {figures['top3_ordered']}, Runner-up: {figures['runner_up']} | "
            f"gap34={figures['golden_gap34_nzd_k']:.2f}k, gap45={figures['golden_gap45_nzd_k']:.2f}k | "
            f"worst_cart34={figures['worst_cartesian_gap34']:.2f}k, min_mrg/dev={figures['nearest_margin_ratio_maxdev']:.2f}x ({min_mrg_net}) | "
            f"core_drift=({max_drift_s1:.4f}, {max_drift_s2:.4f}, {max_drift_s3:.4f})"
        )
    return figures, effort


if __name__ == "__main__":
    compute_all()
