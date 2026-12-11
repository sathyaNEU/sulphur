#!/usr/bin/env python3
"""task34/generator/results.py: Deterministic estimation engine reading ONLY task34/target/
via reader.py (never importing core.world_* streams).

Computes all golden 2027 PDs and risk-adjusted net credit spreads, all 13x13x13 = 2,197
Cartesian multi-family variants, all rival/run routes (direct, reflex, rigorous, calibrated,
cutoff, generous, hedge, one-fact shortcuts, single/pair lattice drops, two-sided
over-corrections), 6 forcing perturbations, SF12 asymmetric-vs-symmetric emission test, and
F1-F3 closed-archive falsification diagnostics.

Emits:
  - task34/generator/figures.json
  - task34/generator/effort.json
"""
import itertools
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402  (estimator math helpers only; never core.world_*)
import reader  # noqa: E402
import world as WD  # noqa: E402

REGIONS = WD.REGIONS


def _band_from_family(golden_val, fam_vals):
    lo_raw = min(fam_vals + [golden_val])
    hi_raw = max(fam_vals + [golden_val])
    w = hi_raw - lo_raw
    lo = min(lo_raw - 0.25 * w, golden_val * 0.97)
    hi = max(hi_raw + 0.25 * w, golden_val * 1.03)
    return [math.floor(lo * 1000.0) / 1000.0, math.ceil(hi * 1000.0) / 1000.0]


def _net_spread(margins, params, pd1, pd2, pd3):
    f1 = 100.0 * params["w_wc"] * params["lgd_wc"]
    f2 = 100.0 * params["w_tl"] * params["lgd_tl"]
    f3 = 100.0 * params["w_cre"] * params["lgd_cre"]
    return {
        reg: float(margins[reg] - (f1 * pd1[reg] + f2 * pd2[reg] + f3 * pd3[reg]))
        for reg in REGIONS
    }


def _top_k_call(ns_map, hurdle=WD.HURDLE_BPS, top_k=WD.TOP_K):
    eligible = [r for r in REGIONS if ns_map[r] >= hurdle]
    ranked = sorted(eligible, key=lambda r: (-ns_map[r], r))
    return sorted(ranked[:top_k])


def _ranked_order(ns_map):
    return sorted(REGIONS, key=lambda r: (-ns_map[r], r))


def solve_wc_from_pack(w1):
    """Run all Step 1 (WC) golden, 13-variant battery, shortcuts, run routes, and F1 diagnostic."""
    golden, beta_g, f1_golden = core.fit_wc_golden(w1, link="probit", q_form="probit_q", start_yr=2022)
    f1_obs = core._wc_f1_stat(w1["y"].astype(float), w1["yr"], w1["tier_idx"], w1["q_wave"])

    variants = [
        ("probit_probit_22_26", golden),
        ("logit_probit_22_26", core.fit_wc_golden(w1, link="logit", q_form="probit_q")[0]),
        ("cloglog_probit_22_26", core.fit_wc_golden(w1, link="cloglog", q_form="probit_q")[0]),
        ("probit_logitq_22_26", core.fit_wc_golden(w1, link="probit", q_form="logit_q")[0]),
        ("logit_logitq_22_26", core.fit_wc_golden(w1, link="logit", q_form="logit_q")[0]),
        ("probit_splineq_22_26", core.fit_wc_golden(w1, link="probit", q_form="spline_q")[0]),
        ("probit_quadq_22_26", core.fit_wc_golden(w1, link="probit", q_form="quad_q")[0]),
        ("probit_probit_regFE", core.fit_wc_golden(w1, link="probit", q_form="probit_q", include_reg=True)[0]),
        ("probit_tierslope", core.fit_wc_golden(w1, link="probit", q_form="probit_q", tier_slope=True)[0]),
        ("probit_firmq", core.fit_wc_golden(w1, link="probit", q_form="probit_q", use_wave_q=False)[0]),
        ("probit_23_26", core.fit_wc_golden(w1, link="probit", q_form="probit_q", start_yr=2023)[0]),
        ("logit_23_26", core.fit_wc_golden(w1, link="logit", q_form="probit_q", start_yr=2023)[0]),
        ("probit_quad4", core.fit_wc_golden(w1, link="probit", q_form="probit_q", n_quad=4)[0]),
    ]

    direct = {reg: 100.0 * float(w1["y"][w1["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    p_dir = np.array([direct[REGIONS[ri]] / 100.0 for ri in w1["reg_idx"]])
    f1_direct = core._wc_f1_stat(p_dir, w1["yr"], w1["tier_idx"], w1["q_wave"])

    # Reflex: standard Basel IRB pooled scorecard without pool penetration
    X_ref = core._wc_design(w1["tier_idx"], w1["uc"], w1["eq"], w1["macro"], w1["q_wave"], q_form="none", include_reg=False)
    b_ref = core._fit_glm_binary(X_ref, w1["y"], link="logit")
    reflex = {}
    for reg in REGIONS:
        td, tn = 0.0, 0.0
        for ti in range(3):
            cs = w1["cell_state"][(reg, ti)]
            uc_s, eq_s = cs["uc_rem"], cs["eq_rem"]
            ns = len(uc_s)
            Xq = core._wc_design(
                np.full(ns, ti, dtype=int), uc_s, eq_s, np.full(ns, w1["macro_by_yr"][2027]),
                np.full(ns, 0.5), q_form="none", include_reg=False,
            )
            td += cs["n_27"] * float(core._predict_binary(Xq, b_ref, link="logit").mean())
            tn += cs["n_27"]
        reflex[reg] = 100.0 * td / tn
    p_ref_all = core._predict_binary(X_ref, b_ref, link="logit")
    f1_reflex = core._wc_f1_stat(p_ref_all, w1["yr"], w1["tier_idx"], w1["q_wave"])

    # Rigorous standard route: region FE + per-region calendar-year vintage slopes
    X_rfe = core._wc_design(
        w1["tier_idx"], w1["uc"], w1["eq"], w1["macro"], w1["q_wave"],
        q_form="none", reg_idx=w1["reg_idx"], include_reg=True,
    )
    yr_c = (w1["yr"] - 2024.0) / 2.0
    reg_yr_cols = [yr_c * (w1["reg_idx"] == ri).astype(float) for ri in range(len(REGIONS))]
    X_rig = np.column_stack([X_rfe] + reg_yr_cols)
    b_rig = core._fit_glm_binary(X_rig, w1["y"], link="logit")
    rigorous = {}
    yr27_c = (2027.0 - 2024.0) / 2.0
    for ri, reg in enumerate(REGIONS):
        td, tn = 0.0, 0.0
        for ti in range(3):
            cs = w1["cell_state"][(reg, ti)]
            uc_s, eq_s = cs["uc_rem"], cs["eq_rem"]
            ns = len(uc_s)
            base = core._wc_design(
                np.full(ns, ti, dtype=int), uc_s, eq_s, np.full(ns, w1["macro_by_yr"][2027]),
                np.full(ns, 0.5), q_form="none", reg_idx=np.full(ns, ri, dtype=int), include_reg=True,
            )
            rcols = [np.full(ns, yr27_c if rj == ri else 0.0) for rj in range(len(REGIONS))]
            Xq = np.column_stack([base] + rcols)
            td += cs["n_27"] * float(core._predict_binary(Xq, b_rig, link="logit").mean())
            tn += cs["n_27"]
        rigorous[reg] = 100.0 * td / tn
    p_rig_all = core._predict_binary(X_rig, b_rig, link="logit")
    f1_rigorous = core._wc_f1_stat(p_rig_all, w1["yr"], w1["tier_idx"], w1["q_wave"])

    # One-fact shortcut: wave-only penetration omitting pre-2022 legacy banked SMEs
    q_only22 = np.zeros(len(w1["y"]), dtype=float)
    for ri, reg in enumerate(REGIONS):
        for ti in range(3):
            cs = w1["cell_state"][(reg, ti)]
            pre_sh = cs["n_pre22"] / cs["U"]
            m_rt = (w1["reg_idx"] == ri) & (w1["tier_idx"] == ti)
            q_only22[m_rt] = np.clip(w1["q_wave"][m_rt] - pre_sh, 0.005, 0.995)
    X_of = core._wc_design(w1["tier_idx"], w1["uc"], w1["eq"], w1["macro"], q_only22, q_form="probit_q")
    b_of = core._fit_glm_binary(X_of, w1["y"], link="probit")
    one_fact = {}
    for reg in REGIONS:
        td, tn = 0.0, 0.0
        for ti in range(3):
            cs = w1["cell_state"][(reg, ti)]
            pre_sh = cs["n_pre22"] / cs["U"]
            q_mid_only = np.clip(0.5 * (cs["q_lo"] + cs["q_hi"]) - pre_sh, 0.005, 0.995)
            uc_s, eq_s = cs["uc_rem"], cs["eq_rem"]
            ns = len(uc_s)
            Xq = core._wc_design(
                np.full(ns, ti, dtype=int), uc_s, eq_s, np.full(ns, w1["macro_by_yr"][2027]),
                np.full(ns, q_mid_only), q_form="probit_q",
            )
            td += cs["n_27"] * float(core._predict_binary(Xq, b_of, link="probit").mean())
            tn += cs["n_27"]
        one_fact[reg] = 100.0 * td / tn
    p_of_all = core._predict_binary(X_of, b_of, link="probit")
    f1_one_fact = core._wc_f1_stat(p_of_all, w1["yr"], w1["tier_idx"], w1["q_wave"])

    # Calibrated close-out routes
    m26 = w1["yr"] == 2026
    calibrated, cal_2526 = {}, {}
    for ri, reg in enumerate(REGIONS):
        r26 = 100.0 * float(w1["y"][(w1["reg_idx"] == ri) & m26].mean())
        r2526 = 100.0 * float(w1["y"][(w1["reg_idx"] == ri) & (w1["yr"] >= 2025)].mean())
        p26_hat = 100.0 * float(p_ref_all[(w1["reg_idx"] == ri) & m26].mean())
        p2526_hat = 100.0 * float(p_ref_all[(w1["reg_idx"] == ri) & (w1["yr"] >= 2025)].mean())
        calibrated[reg] = reflex[reg] * (r26 / max(p26_hat, 0.1))
        cal_2526[reg] = reflex[reg] * (r2526 / max(p2526_hat, 0.1))

    over, _, f1_over = core.fit_wc_golden(w1, link="probit", q_form="probit_q", start_yr=2022, gamma_mult=3.50)

    def make_cutoff(thresh, bump):
        out = {}
        for reg in REGIONS:
            u_tot = sum(w1["cell_state"][(reg, ti)]["U"] for ti in range(3))
            q_r = sum(w1["cell_state"][(reg, ti)]["n_orig_26"] for ti in range(3)) / u_tot
            out[reg] = reflex[reg] + (bump if q_r >= thresh else 0.0)
        return out

    cutoff, cutoff_tight, cutoff_loose = make_cutoff(0.55, 1.35), make_cutoff(0.45, 0.95), make_cutoff(0.65, 1.85)
    hedge = dict(reflex)
    hedge_25 = {r: 0.75 * reflex[r] + 0.25 * one_fact[r] for r in REGIONS}
    hedge_45 = {r: 0.55 * reflex[r] + 0.45 * one_fact[r] for r in REGIONS}

    # Regional penetration diagnostics
    pen_summary = {}
    for reg in REGIONS:
        u_tot = sum(w1["cell_state"][(reg, ti)]["U"] for ti in range(3))
        pre_tot = sum(w1["cell_state"][(reg, ti)]["n_pre22"] for ti in range(3))
        orig26_tot = sum(w1["cell_state"][(reg, ti)]["n_orig_26"] for ti in range(3))
        n27_tot = sum(w1["cell_state"][(reg, ti)]["n_27"] for ti in range(3))
        pen_summary[reg] = {
            "eligible_u": int(u_tot),
            "pre22_banked": int(pre_tot),
            "banked_end26": int(orig26_tot),
            "planned_n27": int(n27_tot),
            "q_pre22": round(pre_tot / u_tot, 4),
            "q_end26": round(orig26_tot / u_tot, 4),
            "q_end27": round((orig26_tot + n27_tot) / u_tot, 4),
            "q_pre22_pct": round(100.0 * pre_tot / u_tot, 1),
            "q_end26_pct": round(100.0 * orig26_tot / u_tot, 1),
            "q_end27_pct": round(100.0 * (orig26_tot + n27_tot) / u_tot, 1),
        }

    extra_band_variants = [
        ("probit_linearq_22_26", core.fit_wc_golden(w1, link="probit", q_form="linear_q")[0]),
    ]

    return {
        "golden": golden, "beta_golden": [round(float(x), 4) for x in beta_g],
        "variants": variants, "extra_band_variants": extra_band_variants,
        "direct": direct, "reflex": reflex, "rigorous": rigorous,
        "one_fact": one_fact, "over": over, "calibrated": calibrated, "calibrated:2526": cal_2526,
        "cutoff": cutoff, "cutoff:tight": cutoff_tight, "cutoff:loose": cutoff_loose,
        "hedge": hedge, "hedge:w25": hedge_25, "hedge:w45": hedge_45,
        "f1": {
            "obs": f1_obs, "golden": f1_golden, "direct": f1_direct, "reflex": f1_reflex,
            "rigorous": f1_rigorous, "one_fact": f1_one_fact, "generous": f1_over,
        },
        "pen_summary": pen_summary,
    }


def _sf12_asymmetric_gaussian_ll_diff(w2, T4_g):
    """SF12 check: compare row-equal symmetric ordinal emission vs symmetric Gaussian-binned
    boundary emission on 2026 books. Returns (3-desk high-noise delta_LL, 7-desk total delta_LL, per_reg dict).
    """
    def asym_gauss_M(sig):
        # Ordinal cutpoints [-inf, -1, 0, +1, +inf] around latent centers [-1.5, -0.5, +0.5, +1.5]
        s = max(float(sig), 0.05)
        centers = np.array([-1.5, -0.5, 0.5, 1.5])
        cuts = np.array([-1.0, 0.0, 1.0])
        M = np.zeros((4, 4), dtype=float)
        for z in range(4):
            cdfs = core.norm_cdf((cuts - centers[z]) / s)
            M[z, 0] = cdfs[0]
            M[z, 1] = cdfs[1] - cdfs[0]
            M[z, 2] = cdfs[2] - cdfs[1]
            M[z, 3] = 1.0 - cdfs[2]
        return np.clip(M, 1e-12, 1.0)

    total_top3_dll = 0.0
    total_all7_dll = 0.0
    per_reg = {}
    for reg in REGIONS:
        c_f = w2["c2026"][reg].astype(float)

        def nll_sym(th):
            pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            eps = float(expit(th[3])) * 0.72
            dec = 0.08 + float(expit(th[4])) * 0.85
            p_path, _ = core._hmm_path_probs_and_z4_post(pi1, T4_g, core.emission_symmetric(eps, dec))
            return float(-np.sum(c_f * np.log(p_path)))

        best_s = min((minimize(nll_sym, np.array([-0.2, -0.8, -0.8, ep0, 0.0]), method="BFGS") for ep0 in (-2.5, -0.5, 0.4)), key=lambda r: r.fun)

        def nll_asym(th):
            pl = np.concatenate([[0.0], th[:3]]); pl -= pl.max()
            pi1 = np.exp(pl); pi1 /= pi1.sum()
            sig = 0.15 + 3.0 * float(expit(th[3]))
            p_path, _ = core._hmm_path_probs_and_z4_post(pi1, T4_g, asym_gauss_M(sig))
            return float(-np.sum(c_f * np.log(p_path)))

        best_a = min((minimize(nll_asym, np.array([-0.2, -0.8, -0.8, s0]), method="BFGS") for s0 in (-2.5, -1.0, 0.3)), key=lambda r: r.fun)
        dll = float(best_a.fun - best_s.fun)
        per_reg[reg] = round(dll, 2)
        total_all7_dll += dll
        if reg in ("LNK", "JNK", "UME"):
            total_top3_dll += dll
    return round(total_top3_dll, 2), round(total_all7_dll, 2), per_reg


def _p1_diag_retention_pct(counts_256):
    c = np.asarray(counts_256, dtype=float)
    P1 = np.zeros((4, 4), dtype=float)
    for pa, pb in ((core._P0, core._P1), (core._P1, core._P2), (core._P2, core._P3)):
        for i in range(4):
            for j in range(4):
                P1[i, j] += float(c[(pa == i) & (pb == j)].sum())
    P1 /= np.clip(P1.sum(axis=1, keepdims=True), 1e-12, None)
    return 100.0 * float(np.mean(np.diag(P1)))


def solve_tl_from_pack(w2):
    """Run all Step 2 (TL) golden, 13-variant HMM battery, shortcuts, run routes, SF12, and F2 diagnostic."""
    T4_g, dlat_g, dec_g = core.fit_tl_hmm_hist(w2, start_yr=2022, free_decay=True)
    golden, golden_marg, ck_golden, ck_obs, p1_diag, eps_hats, dec_hats = {}, {}, {}, {}, {}, {}, {}
    for reg in REGIONS:
        pd_p, pd_m, ck_p, eh, dh = core.fit_tl_2026_region(w2["c2026"][reg], T4_g, dlat_g, mode="joint_decay")
        golden[reg], golden_marg[reg], ck_golden[reg] = pd_p, pd_m, ck_p
        ck_obs[reg] = core._ck_excess_diag(w2["c2026"][reg])
        p1_diag[reg] = _p1_diag_retention_pct(w2["c2026"][reg])
        eps_hats[reg], dec_hats[reg] = eh, dh

    variants = [
        ("hmm_joint_4q_post", golden),
        ("hmm_joint_4q_marg", golden_marg),
        ("hmm_joint_3q_post", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="joint_decay", use_3q=True)[0] for r in REGIONS}),
        ("hmm_joint_3q_marg", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="joint_decay", use_3q=True)[1] for r in REGIONS}),
        ("hmm_freesym_post", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="free_sym_3p")[0] for r in REGIONS}),
        ("hmm_freesym_marg", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="free_sym_3p")[1] for r in REGIONS}),
        ("hmm_histdec_post", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=dec_g)[0] for r in REGIONS}),
        ("hmm_dec40_post", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.40)[0] for r in REGIONS}),
        ("hmm_dec60_post", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.60)[0] for r in REGIONS}),
        ("hmm_dec40_marg", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.40)[1] for r in REGIONS}),
        ("hmm_dec60_marg", {r: core.fit_tl_2026_region(w2["c2026"][r], T4_g, dlat_g, mode="fixed_decay", decay_fixed=0.60)[1] for r in REGIONS}),
    ]
    for sy in (2023, 2024):
        T_s, d_s, _ = core.fit_tl_hmm_hist(w2, start_yr=sy, free_decay=True)
        variants.append((f"hmm_joint_{sy}_25", {r: core.fit_tl_2026_region(w2["c2026"][r], T_s, d_s, mode="joint_decay")[0] for r in REGIONS}))

    hist_c_all = sum(w2["hist_counts"][(yr, r)] for yr in (2022, 2023, 2024, 2025) for r in REGIONS)
    hist_d_all = sum(w2["hist_defs"][(yr, r)] for yr in (2022, 2023, 2024, 2025) for r in REGIONS)
    emp_pd_q4 = np.array([float(hist_d_all[core._P3 == g].sum()) / max(float(hist_c_all[core._P3 == g].sum()), 1.0) for g in range(4)])

    reflex = {
        reg: 100.0 * float(np.array([w2["c2026"][reg][core._P3 == g].sum() for g in range(4)]) @ emp_pd_q4) / float(w2["c2026"][reg].sum())
        for reg in REGIONS
    }
    direct = {
        reg: 100.0 * float(sum(w2["hist_defs"][(yr, reg)] for yr in (2022, 2023, 2024, 2025)).sum())
             / float(sum(w2["hist_counts"][(yr, reg)] for yr in (2022, 2023, 2024, 2025)).sum())
        for reg in REGIONS
    }

    X_path = np.zeros((256, 13), dtype=float)
    X_path[:, 0] = 1.0
    for qi, pcol in enumerate((core._P0, core._P1, core._P2, core._P3)):
        for g in (1, 2, 3):
            X_path[:, 1 + qi * 3 + (g - 1)] = (pcol == g).astype(float)

    def nll_lag(beta):
        p = np.clip(expit(np.clip(X_path @ beta, -10.0, 10.0)), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(hist_d_all * np.log(p) + (hist_c_all - hist_d_all) * np.log(1.0 - p)) + 1e-3 * np.sum(beta[1:] ** 2))

    b_lag = minimize(nll_lag, np.zeros(13), method="BFGS").x
    p_lag_256 = expit(np.clip(X_path @ b_lag, -10.0, 10.0))
    rigorous = {reg: 100.0 * float(w2["c2026"][reg] @ p_lag_256) / float(w2["c2026"][reg].sum()) for reg in REGIONS}

    med_grade = np.round(np.median(core._PATHS, axis=1)).astype(int)
    one_fact = {reg: 100.0 * float(w2["c2026"][reg] @ emp_pd_q4[med_grade]) / float(w2["c2026"][reg].sum()) for reg in REGIONS}

    def f2_stat(d):
        return 0.5 * (d["LNK"] + d["JNK"])

    f2_obs, f2_golden = f2_stat(ck_obs), f2_stat(ck_golden)

    over, ck_over = {}, {}
    M_over_uni = core.emission_symmetric(0.66, decay=0.50)
    for reg in REGIONS:
        c_f = w2["c2026"][reg].astype(float)
        q4_obs = np.array([c_f[core._P3 == g].sum() for g in range(4)]) / c_f.sum()
        pi4_over = np.clip(np.linalg.solve(M_over_uni.T, q4_obs), 0.0, 1.0)
        pi4_over /= pi4_over.sum()
        over[reg] = 100.0 * float(pi4_over @ dlat_g)
        pp, _ = core._hmm_path_probs_and_z4_post(pi4_over, T4_g, M_over_uni)
        ck_over[reg] = core._ck_excess_diag(pp * float(np.sum(c_f)))
    f2_over = f2_stat(ck_over)

    calibrated = {reg: 100.0 * float(w2["hist_defs"][(2025, reg)].sum()) / float(w2["hist_counts"][(2025, reg)].sum()) for reg in REGIONS}
    cal_2425 = {
        reg: 100.0 * float((w2["hist_defs"][(2024, reg)] + w2["hist_defs"][(2025, reg)]).sum())
             / float((w2["hist_counts"][(2024, reg)] + w2["hist_counts"][(2025, reg)]).sum())
        for reg in REGIONS
    }

    def make_cutoff_tl(min_q):
        eff_g = core._P3.copy()
        for idx_p in range(256):
            seq = core._PATHS[idx_p]
            if seq[3] == 3 and np.sum(seq[-min_q:] == 3) < min_q:
                eff_g[idx_p] = 2
            elif seq[3] == 2 and np.sum(seq[-min_q:] >= 2) < min_q:
                eff_g[idx_p] = 1
        return {reg: 100.0 * float(w2["c2026"][reg] @ emp_pd_q4[eff_g]) / float(w2["c2026"][reg].sum()) for reg in REGIONS}

    cutoff, cutoff_tight, cutoff_loose = make_cutoff_tl(2), make_cutoff_tl(3), make_cutoff_tl(4)
    hedge = dict(reflex)
    hedge_25 = {r: 0.75 * reflex[r] + 0.25 * one_fact[r] for r in REGIONS}
    hedge_45 = {r: 0.55 * reflex[r] + 0.45 * one_fact[r] for r in REGIONS}

    sf12_top3_dll, sf12_all7_dll, sf12_per_reg = _sf12_asymmetric_gaussian_ll_diff(w2, T4_g)

    return {
        "golden": golden, "variants": variants, "extra_band_variants": [],
        "direct": direct, "reflex": reflex,
        "rigorous": rigorous, "one_fact": one_fact, "over": over,
        "calibrated": calibrated, "calibrated:2526": cal_2425,
        "cutoff": cutoff, "cutoff:tight": cutoff_tight, "cutoff:loose": cutoff_loose,
        "hedge": hedge, "hedge:w25": hedge_25, "hedge:w45": hedge_45,
        "f2": {
            "obs": f2_obs, "golden": f2_golden, "direct": 0.0, "reflex": 0.0,
            "rigorous": 0.0, "one_fact": 0.0, "generous": f2_over,
        },
        "ck_obs": {r: round(float(v), 3) for r, v in ck_obs.items()},
        "ck_golden": {r: round(float(v), 3) for r, v in ck_golden.items()},
        "p1_diag_pct": {r: round(float(v), 1) for r, v in p1_diag.items()},
        "eps_hats": {r: round(float(v), 4) for r, v in eps_hats.items()},
        "dec_hats": {r: round(float(v), 4) for r, v in dec_hats.items()},
        "d_latent_pct": [round(100.0 * float(x), 3) for x in dlat_g],
        "emp_pd_q4_pct": [round(100.0 * float(x), 3) for x in emp_pd_q4],
        "sf12_delta_ll_total": sf12_top3_dll,
        "sf12_delta_ll_all7": sf12_all7_dll,
        "sf12_delta_ll_per_reg": sf12_per_reg,
    }


def solve_cre_from_pack(w3):
    """Run all Step 3 (CRE) golden, 13-variant battery, shortcuts, run routes, and F3 diagnostic."""
    golden, f3_golden = core.fit_cre_golden(w3, form="kernel_mle", link="logit", start_yr=2022)
    h, b27 = w3["hist"], w3["book27"]
    g_next = np.maximum(0.0, h["mat_r"][:, 4:7].sum(axis=1) - h["cap_r"])
    g_curr = np.maximum(0.0, h["mat_r"][:, 0:2].sum(axis=1) - h["cap_r"])
    m_next, m_curr = (g_next >= 0.12) & (g_curr < 0.05), (g_curr >= 0.12) & (g_next < 0.05)
    f3_obs = 100.0 * (float(h["y"][m_next].mean()) - float(h["y"][m_curr].mean()))

    variants = [
        ("cre_kernel_logit_22_25", golden),
        ("cre_kernel_probit_22_25", core.fit_cre_golden(w3, form="kernel_mle", link="probit")[0]),
        ("cre_kernel_regFE", core.fit_cre_golden(w3, form="kernel_mle", link="logit", include_reg=True)[0]),
        ("cre_kernel_23_25", core.fit_cre_golden(w3, form="kernel_mle", link="logit", start_yr=2023)[0]),
        ("cre_buckets4_logit", core.fit_cre_golden(w3, form="buckets_4", link="logit")[0]),
        ("cre_buckets4_probit", core.fit_cre_golden(w3, form="buckets_4", link="probit")[0]),
        ("cre_buckets4_cloglog", core.fit_cre_golden(w3, form="buckets_4", link="cloglog")[0]),
        ("cre_buckets4_regFE", core.fit_cre_golden(w3, form="buckets_4", link="logit", include_reg=True)[0]),
        ("cre_buckets4_23_25", core.fit_cre_golden(w3, form="buckets_4", link="logit", start_yr=2023)[0]),
        ("cre_buckets8_logit", core.fit_cre_golden(w3, form="buckets_8", link="logit")[0]),
        ("cre_win_q4_q7_logit", core.fit_cre_golden(w3, form="win_q4_q7", link="logit")[0]),
        ("cre_win_q3_q7_logit", core.fit_cre_golden(w3, form="win_q3_q7", link="logit")[0]),
        ("cre_buckets_quad", core.fit_cre_golden(w3, form="buckets_quad", link="logit")[0]),
    ]
    extra_band_variants = [
        ("cre_kernel_sumsf_logit", core.fit_cre_golden(w3, form="kernel_sumsf", link="logit")[0]),
    ]

    # Compute exact kernel_mle vs kernel_sumsf negative log-likelihoods for audit documentation
    Xb_h = np.column_stack([np.ones(len(h["ltv"])), h["ltv"], h["dscr"], h["own_mat"]])
    q_grid = np.arange(1.0, 9.0)
    sf_h = np.maximum(0.0, h["mat_r"] - h["cap_r"][:, None])

    def _fit_knll(use_sumsf):
        def _nll(th):
            b, bg = th[:4], th[4]
            mu_q, sig_q = 1.0 + 7.0 * expit(th[5]), 0.4 + 3.0 * expit(th[6])
            kw = np.exp(-0.5 * ((q_grid - mu_q) / sig_q) ** 2)
            gp = (sf_h @ kw) if use_sumsf else np.maximum(0.0, h["mat_r"] @ kw - h["cap_r"])
            mu = np.clip(expit(np.clip(Xb_h @ b + bg * gp, -12.0, 12.0)), 1e-12, 1.0 - 1e-12)
            return float(-np.sum(h["y"] * np.log(mu) + (1.0 - h["y"]) * np.log(1.0 - mu)) + 1e-4 * np.sum(th ** 2))
        res = minimize(_nll, np.array([-4.0, 0.0, 0.0, 0.0, 5.0, 0.4, -0.3]), method="BFGS", options={"gtol": 1e-5, "maxiter": 250})
        return round(float(res.fun - 1e-4 * np.sum(res.x ** 2)), 2)

    kernel_mle_nll = _fit_knll(False)
    kernel_sumsf_nll = _fit_knll(True)

    direct = {reg: 100.0 * float(h["y"][h["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    p_h_dir = np.array([direct[REGIONS[ri]] / 100.0 for ri in h["reg_idx"]])
    f3_direct = 100.0 * (float(p_h_dir[m_next].mean()) - float(p_h_dir[m_curr].mean()))

    def spv_X(d):
        cols = [np.ones(len(d["ltv"])), d["ltv"], d["dscr"], d["own_mat"]]
        for ri in range(1, len(REGIONS)):
            cols.append((d["reg_idx"] == ri).astype(float))
        return np.column_stack(cols)

    X_ref_h, X_ref_27 = spv_X(h), spv_X(b27)
    b_ref = core._fit_glm_binary(X_ref_h, h["y"], link="logit")
    p_ref_h, p_ref_27 = core._predict_binary(X_ref_h, b_ref, "logit"), core._predict_binary(X_ref_27, b_ref, "logit")
    reflex = {reg: 100.0 * float(p_ref_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f3_reflex = 100.0 * (float(p_ref_h[m_next].mean()) - float(p_ref_h[m_curr].mean()))

    gap_same_h = np.maximum(0.0, h["mat_r"][:, 0:4].sum(axis=1) - h["cap_r"])
    gap_same_27 = np.maximum(0.0, b27["mat_r"][:, 0:4].sum(axis=1) - b27["cap_r"])
    X_rig_h, X_rig_27 = np.column_stack([X_ref_h, gap_same_h]), np.column_stack([X_ref_27, gap_same_27])
    b_rig = core._fit_glm_binary(X_rig_h, h["y"], link="logit")
    p_rig_h, p_rig_27 = core._predict_binary(X_rig_h, b_rig, "logit"), core._predict_binary(X_rig_27, b_rig, "logit")
    rigorous = {reg: 100.0 * float(p_rig_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f3_rigorous = 100.0 * (float(p_rig_h[m_next].mean()) - float(p_rig_h[m_curr].mean()))

    tot24_h, tot24_27 = h["mat_r"][:, 0:8].sum(axis=1), b27["mat_r"][:, 0:8].sum(axis=1)
    X_of_h, X_of_27 = np.column_stack([X_ref_h, tot24_h]), np.column_stack([X_ref_27, tot24_27])
    b_of = core._fit_glm_binary(X_of_h, h["y"], link="logit")
    p_of_h, p_of_27 = core._predict_binary(X_of_h, b_of, "logit"), core._predict_binary(X_of_27, b_of, "logit")
    one_fact = {reg: 100.0 * float(p_of_27[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}
    f3_one_fact = 100.0 * (float(p_of_h[m_next].mean()) - float(p_of_h[m_curr].mean()))

    over, f3_over = core.fit_cre_golden(w3, form="kernel_mle", link="logit", start_yr=2022, gap_mult=2.20)
    calibrated = {reg: 100.0 * float(h["y"][(h["reg_idx"] == ri) & (h["yr"] == 2025)].mean()) for ri, reg in enumerate(REGIONS)}
    cal_2425 = {reg: 100.0 * float(h["y"][(h["reg_idx"] == ri) & (h["yr"] >= 2024)].mean()) for ri, reg in enumerate(REGIONS)}

    def make_cutoff_cre(thresh, bump):
        flag = (tot24_27 >= thresh).astype(float)
        return {reg: reflex[reg] + bump * float(flag[b27["reg_idx"] == ri].mean()) for ri, reg in enumerate(REGIONS)}

    cutoff, cutoff_tight, cutoff_loose = make_cutoff_cre(0.45, 2.2), make_cutoff_cre(0.35, 1.6), make_cutoff_cre(0.55, 2.8)
    hedge = dict(reflex)
    hedge_25 = {r: 0.75 * reflex[r] + 0.25 * rigorous[r] for r in REGIONS}
    hedge_45 = {r: 0.55 * reflex[r] + 0.45 * one_fact[r] for r in REGIONS}

    # Regional 2027 wall diagnostics
    wall_summary = {}
    for ri, reg in enumerate(REGIONS):
        m = b27["reg_idx"] == ri
        g_q12 = np.maximum(0.0, b27["mat_r"][m, 0:2].sum(axis=1) - b27["cap_r"][m])
        g_q57 = np.maximum(0.0, b27["mat_r"][m, 4:7].sum(axis=1) - b27["cap_r"][m])
        wall_summary[reg] = {
            "n_spv_2026q4": int(np.sum(m)),
            "share_q12_2027_shortfall_pct": round(100.0 * float((g_q12 >= 0.12).mean()), 1),
            "share_q1_q3_2028_shortfall_pct": round(100.0 * float((g_q57 >= 0.12).mean()), 1),
            "mean_q1_q3_2028_gap": round(float(g_q57.mean()), 4),
        }

    return {
        "golden": golden, "variants": variants, "extra_band_variants": extra_band_variants,
        "direct": direct, "reflex": reflex,
        "rigorous": rigorous, "one_fact": one_fact, "over": over,
        "calibrated": calibrated, "calibrated:2526": cal_2425,
        "cutoff": cutoff, "cutoff:tight": cutoff_tight, "cutoff:loose": cutoff_loose,
        "hedge": hedge, "hedge:w25": hedge_25, "hedge:w45": hedge_45,
        "f3": {
            "obs": f3_obs, "golden": f3_golden, "direct": f3_direct, "reflex": f3_reflex,
            "rigorous": f3_rigorous, "one_fact": f3_one_fact, "generous": f3_over,
        },
        "wall_summary": wall_summary,
        "hist_next_q1q3_obs_pd_pct": round(100.0 * float(h["y"][m_next].mean()), 2),
        "hist_curr_q1q2_obs_pd_pct": round(100.0 * float(h["y"][m_curr].mean()), 2),
        "kernel_mle_nll": kernel_mle_nll,
        "kernel_sumsf_nll": kernel_sumsf_nll,
    }


def run_all(target_dir=WD.TARGET_DIR, write_files=True):
    policy, w1, w2, w3, archive_meta = reader.load_all(target_dir)
    margins = policy["margins"]
    params = policy["params"]

    r1 = solve_wc_from_pack(w1)
    r2 = solve_tl_from_pack(w2)
    r3 = solve_cre_from_pack(w3)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    ns_golden = _net_spread(margins, params, g1, g2, g3)
    call_top3 = _top_k_call(ns_golden, params["hurdle_bps"], params["top_k"])
    ranked_golden = _ranked_order(ns_golden)
    runner_up = ranked_golden[params["top_k"]]

    # Channel bands across all 7 regions (admitting linear_q on S1 and per-quarter sumsf kernel on S3)
    step1_bands = {reg: _band_from_family(g1[reg], [v[reg] for _, v in (r1["variants"] + r1["extra_band_variants"])]) for reg in REGIONS}
    step2_bands = {reg: _band_from_family(g2[reg], [v[reg] for _, v in r2["variants"]]) for reg in REGIONS}
    step3_bands = {reg: _band_from_family(g3[reg], [v[reg] for _, v in (r3["variants"] + r3["extra_band_variants"])]) for reg in REGIONS}

    # 52-member combined family (13+13+13+13 matching core.py) & full 13x13x13 = 2,197 Cartesian sweep
    f1_list = [v for _, v in r1["variants"]]
    f2_list = [v for _, v in r2["variants"]]
    f3_list = [v for _, v in r3["variants"]]

    member_family_52 = {reg: [] for reg in REGIONS}
    for v1 in f1_list:
        ns = _net_spread(margins, params, v1, g2, g3)
        for reg in REGIONS:
            member_family_52[reg].append(ns[reg])
    for v2 in f2_list:
        ns = _net_spread(margins, params, g1, v2, g3)
        for reg in REGIONS:
            member_family_52[reg].append(ns[reg])
    for v3 in f3_list:
        ns = _net_spread(margins, params, g1, g2, v3)
        for reg in REGIONS:
            member_family_52[reg].append(ns[reg])
    for i in range(13):
        ns = _net_spread(margins, params, f1_list[i], f2_list[i], f3_list[i])
        for reg in REGIONS:
            member_family_52[reg].append(ns[reg])

    cart_flips = 0
    min_gap_cart = float("inf")
    n_cart = len(f1_list) * len(f2_list) * len(f3_list)
    for v1 in f1_list:
        for v2 in f2_list:
            for v3 in f3_list:
                ns = _net_spread(margins, params, v1, v2, v3)
                ord_r = _ranked_order(ns)
                if _top_k_call(ns, params["hurdle_bps"], params["top_k"]) != call_top3:
                    cart_flips += 1
                gap = ns[ord_r[params["top_k"] - 1]] - ns[ord_r[params["top_k"]]]
                if gap < min_gap_cart:
                    min_gap_cart = gap

    cutoff_hi = ns_golden[ranked_golden[params["top_k"] - 1]]
    cutoff_lo = ns_golden[ranked_golden[params["top_k"]]]
    golden_top3_gap = cutoff_hi - cutoff_lo

    # Build route dictionary
    def pack_route(p1, p2, p3):
        ns = _net_spread(margins, params, p1, p2, p3)
        call = _top_k_call(ns, params["hurdle_bps"], params["top_k"])
        # v6 score check on 6 graded figures + REC
        s_pts = 10.0
        if call == call_top3:
            s_pts += 15.0
        checks = [
            (p1["UPP"], step1_bands["UPP"]),
            (p1["ORB"], step1_bands["ORB"]),
            (p2["LNK"], step2_bands["LNK"]),
            (p2["JNK"], step2_bands["JNK"]),
            (p3["MLM"], step3_bands["MLM"]),
            (p3["KRL"], step3_bands["KRL"]),
        ]
        for val, bnd in checks:
            if bnd[0] <= val <= bnd[1]:
                s_pts += 12.5
        return {
            "wc": {r: round(float(p1[r]), 3) for r in REGIONS},
            "tl": {r: round(float(p2[r]), 3) for r in REGIONS},
            "cre": {r: round(float(p3[r]), 3) for r in REGIONS},
            "net_spread_bps": {r: round(float(ns[r]), 2) for r in REGIONS},
            "call": call,
            "ranked": _ranked_order(ns),
            "v6_score": round(s_pts, 1),
        }

    routes = {
        "golden": pack_route(g1, g2, g3),
        "direct": pack_route(r1["direct"], r2["direct"], r3["direct"]),
        "reflex": pack_route(r1["reflex"], r2["reflex"], r3["reflex"]),
        "rigorous": pack_route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "calibrated": pack_route(r1["calibrated"], r2["calibrated"], r3["calibrated"]),
        "calibrated:2526": pack_route(r1["calibrated:2526"], r2["calibrated:2526"], r3["calibrated:2526"]),
        "cutoff": pack_route(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff:tight": pack_route(r1["cutoff:tight"], r2["cutoff:tight"], r3["cutoff:tight"]),
        "cutoff:loose": pack_route(r1["cutoff:loose"], r2["cutoff:loose"], r3["cutoff:loose"]),
        "generous": pack_route(r1["over"], r2["over"], r3["over"]),
        "hedge": pack_route(r1["hedge"], r2["hedge"], r3["hedge"]),
        "hedge:w25": pack_route(r1["hedge:w25"], r2["hedge:w25"], r3["hedge:w25"]),
        "hedge:w45": pack_route(r1["hedge:w45"], r2["hedge:w45"], r3["hedge:w45"]),
        "S1_dropped": pack_route(r1["reflex"], g2, g3),
        "S2_dropped": pack_route(g1, r2["reflex"], g3),
        "S3_dropped": pack_route(g1, g2, r3["reflex"]),
        "S1+S2_dropped": pack_route(r1["reflex"], r2["reflex"], g3),
        "S1+S3_dropped": pack_route(r1["reflex"], g2, r3["reflex"]),
        "S2+S3_dropped": pack_route(g1, r2["reflex"], r3["reflex"]),
        "S1_only_fixed": pack_route(g1, r2["reflex"], r3["reflex"]),
        "S2_only_fixed": pack_route(r1["reflex"], g2, r3["reflex"]),
        "S3_only_fixed": pack_route(r1["reflex"], r2["reflex"], g3),
        "ofs_S1": pack_route(r1["one_fact"], g2, g3),
        "ofs_S2": pack_route(g1, r2["one_fact"], g3),
        "ofs_S3": pack_route(g1, g2, r3["one_fact"]),
        "over_S1": pack_route(r1["over"], g2, g3),
        "over_S2": pack_route(g1, r2["over"], g3),
        "over_S3": pack_route(g1, g2, r3["over"]),
    }

    # Forcing perturbations (+/-10% on each fitted channel PD across all 7 regions)
    perturbations = []
    for lbl, m1, m2, m3 in [
        ("WC_PD_minus_10pct", 0.90, 1.00, 1.00),
        ("WC_PD_plus_10pct", 1.10, 1.00, 1.00),
        ("TL_PD_minus_10pct", 1.00, 0.90, 1.00),
        ("TL_PD_plus_10pct", 1.00, 1.10, 1.00),
        ("CRE_PD_minus_10pct", 1.00, 1.00, 0.90),
        ("CRE_PD_plus_10pct", 1.00, 1.00, 1.10),
    ]:
        p1 = {r: g1[r] * m1 for r in REGIONS}
        p2 = {r: g2[r] * m2 for r in REGIONS}
        p3 = {r: g3[r] * m3 for r in REGIONS}
        ns = _net_spread(margins, params, p1, p2, p3)
        ord_r = _ranked_order(ns)
        perturbations.append({
            "input": lbl,
            "answer": _top_k_call(ns, params["hurdle_bps"], params["top_k"]),
            "top3_gap_bps": round(float(ns[ord_r[2]] - ns[ord_r[3]]), 2),
        })

    # Falsification diagnostics (F1, F2, F3, composite MAE)
    def _ferr(d, k):
        return abs(float(d[k]) - float(d["obs"]))

    fal_keys = ("golden", "direct", "reflex", "rigorous", "one_fact", "generous")
    fal_comp = {
        k: round((_ferr(r1["f1"], k) + _ferr(r2["f2"], k) + _ferr(r3["f3"], k)) / 3.0, 3)
        for k in fal_keys
    }
    falsification = {
        "F1_wc_penetration_gap_pp": {k: round(float(v), 3) for k, v in r1["f1"].items()},
        "F2_tl_ck_excess_diag_pp": {k: round(float(v), 3) for k, v in r2["f2"].items()},
        "F3_cre_premat_gap_pp": {k: round(float(v), 3) for k, v in r3["f3"].items()},
        "F1_err_pp": {k: round(_ferr(r1["f1"], k), 3) for k in fal_keys},
        "F2_err_pp": {k: round(_ferr(r2["f2"], k), 3) for k in fal_keys},
        "F3_err_pp": {k: round(_ferr(r3["f3"], k), 3) for k in fal_keys},
        "composite_mae_pp": fal_comp,
    }

    # Regional decision table sorted descending by 2027 Net Credit Spread
    region_table = []
    min_ratio = float("inf")
    for rank_i, reg in enumerate(ranked_golden, start=1):
        fam_vals = member_family_52[reg]
        fam_spread = max(abs(v - ns_golden[reg]) for v in fam_vals)
        margin_to_line = (ns_golden[reg] - cutoff_lo) if reg in call_top3 else (cutoff_hi - ns_golden[reg])
        ratio = margin_to_line / max(fam_spread, 1e-6)
        min_ratio = min(min_ratio, ratio)
        status = "FUND" if reg in call_top3 else ("RUNNER_UP" if reg == runner_up else "DECLINE")
        sleeve = params["sleeve_sekm"] if reg in call_top3 else 0.0
        el_wc = 100.0 * params["w_wc"] * params["lgd_wc"] * g1[reg]
        el_tl = 100.0 * params["w_tl"] * params["lgd_tl"] * g2[reg]
        el_cre = 100.0 * params["w_cre"] * params["lgd_cre"] * g3[reg]
        region_table.append({
            "rank": rank_i,
            "region_code": reg,
            "region_name": WD.REGION_NAMES[reg],
            "margin_2027_bps": round(float(margins[reg]), 1),
            "wc_pd_2027_pct": round(float(g1[reg]), 3),
            "wc_band_pct": step1_bands[reg],
            "tl_pd_2027_pct": round(float(g2[reg]), 3),
            "tl_band_pct": step2_bands[reg],
            "cre_pd_2027_pct": round(float(g3[reg]), 3),
            "cre_band_pct": step3_bands[reg],
            "el_wc_bps": round(float(el_wc), 2),
            "el_tl_bps": round(float(el_tl), 2),
            "el_cre_bps": round(float(el_cre), 2),
            "total_el_bps": round(float(el_wc + el_tl + el_cre), 2),
            "net_spread_2027_bps": round(float(ns_golden[reg]), 2),
            "family_spread_bps": round(float(fam_spread), 2),
            "margin_to_line_bps": round(float(margin_to_line), 2),
            "margin_to_spread_ratio": round(float(ratio), 2),
            "clears_200bps_hurdle": bool(ns_golden[reg] >= params["hurdle_bps"]),
            "funding_decision": status,
            "allocated_sleeve_sekm": round(float(sleeve), 1),
        })

    # Single-step variants list for workbook & checks (13 core + extra band-coverage variants)
    single_step_variants = []
    for st_name, robj in (("step1", r1), ("step2", r2), ("step3", r3)):
        for vname, vmap in robj["variants"] + robj["extra_band_variants"]:
            single_step_variants.append({
                "step": st_name,
                "name": vname,
                "values": {r: round(float(vmap[r]), 3) for r in REGIONS},
            })

    figures = {
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "books_close": WD.BOOKS_CLOSE,
        "standard_code": WD.STANDARD_CODE,
        "budget_sekm": params["budget_sekm"],
        "sleeve_sekm": params["sleeve_sekm"],
        "top_k": params["top_k"],
        "hurdle_bps": params["hurdle_bps"],
        "weights": {"wc": params["w_wc"], "tl": params["w_tl"], "cre": params["w_cre"]},
        "lgds": {"wc": params["lgd_wc"], "tl": params["lgd_tl"], "cre": params["lgd_cre"]},
        "el_factors_bps_per_pct": {
            "wc": round(100.0 * params["w_wc"] * params["lgd_wc"], 2),
            "tl": round(100.0 * params["w_tl"] * params["lgd_tl"], 2),
            "cre": round(100.0 * params["w_cre"] * params["lgd_cre"], 2),
        },
        "margins_bps": margins,
        "call_top3": call_top3,
        "call_ranked": ranked_golden[:params["top_k"]],
        "runner_up": runner_up,
        "declined_desks": ranked_golden[params["top_k"]:],
        "golden_top3_gap_bps": round(float(golden_top3_gap), 2),
        "cartesian_variant_count": n_cart,
        "cartesian_flips": cart_flips,
        "cartesian_min_top3_gap_bps": round(float(min_gap_cart), 2),
        "min_margin_to_spread_ratio": round(float(min_ratio), 2),
        # Exact 6 graded figure keys tied directly to effort.json
        "F1_UPP": round(float(g1["UPP"]), 3),
        "F1_ORB": round(float(g1["ORB"]), 3),
        "F2_LNK": round(float(g2["LNK"]), 3),
        "F2_JNK": round(float(g2["JNK"]), 3),
        "F3_MLM": round(float(g3["MLM"]), 3),
        "F3_KRL": round(float(g3["KRL"]), 3),
        "step1_golden": {r: round(float(g1[r]), 3) for r in REGIONS},
        "step2_golden": {r: round(float(g2[r]), 3) for r in REGIONS},
        "step3_golden": {r: round(float(g3[r]), 3) for r in REGIONS},
        "step1_bands": step1_bands,
        "step2_bands": step2_bands,
        "step3_bands": step3_bands,
        "region_table": region_table,
        "routes": routes,
        "single_step_variants": single_step_variants,
        "perturbations": perturbations,
        "falsification": falsification,
        "step1_diag": {
            "beta_golden": r1["beta_golden"],
            "pen_summary": r1["pen_summary"],
        },
        "step2_diag": {
            "tl_hist_years": [2022, 2023, 2024, 2025],
            "tl_path_state_count": 256,
            "ck_obs_pp": r2["ck_obs"],
            "ck_golden_pp": r2["ck_golden"],
            "p1_diag_pct": r2["p1_diag_pct"],
            "eps_2026_hats": r2["eps_hats"],
            "decay_2026_hats": r2["dec_hats"],
            "d_latent_pct": r2["d_latent_pct"],
            "emp_pd_q4_pct": r2["emp_pd_q4_pct"],
            "sf12_delta_ll_total": r2["sf12_delta_ll_total"],
            "sf12_delta_ll_all7": r2["sf12_delta_ll_all7"],
            "sf12_delta_ll_per_reg": r2["sf12_delta_ll_per_reg"],
        },
        "step3_diag": {
            "wall_summary": r3["wall_summary"],
            "hist_next_q1q3_obs_pd_pct": r3["hist_next_q1q3_obs_pd_pct"],
            "hist_curr_q1q2_obs_pd_pct": r3["hist_curr_q1q2_obs_pd_pct"],
            "kernel_mle_nll": r3["kernel_mle_nll"],
            "kernel_sumsf_nll": r3["kernel_sumsf_nll"],
        },
        "model_constants": {
            "macro_2027": 0.0,
            "f3_hi_thresh_pct": 12.0,
            "f3_lo_thresh_pct": 5.0,
            "over_s1_mult": 3.5,
            "over_s2_eps": 0.66,
            "over_s3_mult": 2.2,
        },
        "archive_meta": archive_meta,
    }

    # Build effort.json directly from the exact cut-pack objects above (v6 rubric, class-matched precedents)
    golden_family_eff = []
    for st_name, robj, idx_s in (("S1", r1, 0), ("S2", r2, 1), ("S3", r3, 2)):
        for vname, vmap in robj["variants"]:
            p1 = vmap if idx_s == 0 else g1
            p2 = vmap if idx_s == 1 else g2
            p3 = vmap if idx_s == 2 else g3
            ns = _net_spread(margins, params, p1, p2, p3)
            ord_r = _ranked_order(ns)
            golden_family_eff.append({
                "name": f"{st_name}:{vname}",
                "answer": _top_k_call(ns, params["hurdle_bps"], params["top_k"]),
                "top3_gap_bps": round(float(ns[ord_r[2]] - ns[ord_r[3]]), 2),
            })

    shortcut_keys = [
        "direct", "reflex", "rigorous", "calibrated", "calibrated:2526",
        "cutoff", "cutoff:tight", "cutoff:loose", "generous", "hedge", "hedge:w25", "hedge:w45",
        "S1_dropped", "S2_dropped", "S3_dropped",
        "ofs_S1", "ofs_S2", "ofs_S3", "over_S1", "over_S2", "over_S3",
    ]
    effort = {
        "rubric": "v6",
        "steps": {
            "step1": {
                "title": "Working-capital expansion 2027 PD under finite-pool depletion (S1)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "Active SME term-loan 2027 PD under diverging 2026 rating noise (S2)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "Commercial real estate SPV 2027 PD under parent pre-maturity walls (S3)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1a",
                "name": "Uppsala 2027 WC expansion PD (%)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "F1_UPP",
                "depends": [],
                "independent": "Archive 1 WC originations, deposit universe, unbanked pool, and 2027 plan",
                "golden": figures["F1_UPP"],
                "band": step1_bands["UPP"],
                "precedent": ["L81", "L14"],
                "passes": {
                    "quick": routes["reflex"]["wc"]["UPP"],
                    "careful": routes["rigorous"]["wc"]["UPP"],
                    "thorough": figures["F1_UPP"],
                },
            },
            {
                "id": "R1b",
                "name": "Orebro 2027 WC expansion PD (%)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "F1_ORB",
                "depends": [],
                "independent": "Archive 1 WC originations, deposit universe, unbanked pool, and 2027 plan",
                "golden": figures["F1_ORB"],
                "band": step1_bands["ORB"],
                "precedent": ["L93", "L28"],
                "passes": {
                    "quick": routes["reflex"]["wc"]["ORB"],
                    "careful": routes["rigorous"]["wc"]["ORB"],
                    "thorough": figures["F1_ORB"],
                },
            },
            {
                "id": "R2a",
                "name": "Linkoping 2027 TL portfolio PD (%)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "F2_LNK",
                "depends": [],
                "independent": "Archive 2 2022-2025 labelled TL panel and 2026Q1-Q4 rating panel",
                "golden": figures["F2_LNK"],
                "band": step2_bands["LNK"],
                "precedent": ["L86", "L97"],
                "passes": {
                    "quick": routes["reflex"]["tl"]["LNK"],
                    "careful": routes["rigorous"]["tl"]["LNK"],
                    "thorough": figures["F2_LNK"],
                },
            },
            {
                "id": "R2b",
                "name": "Jonkoping 2027 TL portfolio PD (%)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "F2_JNK",
                "depends": [],
                "independent": "Archive 2 2022-2025 labelled TL panel and 2026Q1-Q4 rating panel",
                "golden": figures["F2_JNK"],
                "band": step2_bands["JNK"],
                "precedent": ["L01", "L07"],
                "passes": {
                    "quick": routes["reflex"]["tl"]["JNK"],
                    "careful": routes["rigorous"]["tl"]["JNK"],
                    "thorough": figures["F2_JNK"],
                },
            },
            {
                "id": "R3a",
                "name": "Malmo 2027 CRE SPV PD (%)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "F3_MLM",
                "depends": [],
                "independent": "Archive 3 CRE SPV history, active book, parent register, and Nordic maturity schedule",
                "golden": figures["F3_MLM"],
                "band": step3_bands["MLM"],
                "precedent": ["L91", "L99"],
                "passes": {
                    "quick": routes["reflex"]["cre"]["MLM"],
                    "careful": routes["rigorous"]["cre"]["MLM"],
                    "thorough": figures["F3_MLM"],
                },
            },
            {
                "id": "R3b",
                "name": "Karlstad 2027 CRE SPV PD (%)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "F3_KRL",
                "depends": [],
                "independent": "Archive 3 CRE SPV history, active book, parent register, and Nordic maturity schedule",
                "golden": figures["F3_KRL"],
                "band": step3_bands["KRL"],
                "precedent": ["L11", "L32"],
                "passes": {
                    "quick": routes["reflex"]["cre"]["KRL"],
                    "careful": routes["rigorous"]["cre"]["KRL"],
                    "thorough": figures["F3_KRL"],
                },
            },
            {
                "id": "R7",
                "name": "2027 SEK 900M Top-3 regional allocation slate",
                "graded_as": "Recommendation",
                "figure": "call_top3",
                "depends": ["R1a", "R1b", "R2a", "R2b", "R3a", "R3b"],
                "independent": "",
                "ordered": False,
                "golden": call_top3,
                "precedent": ["L107", "N25"],
                "passes": {
                    "quick": routes["reflex"]["call"],
                    "careful": routes["rigorous"]["call"],
                    "thorough": call_top3,
                },
            },
        ],
        "hints": [
            {
                "sentence": "The eligible regional SME deposit pool depletes in unobserved credit quality as prior origination waves penetrate it, including pre-2022 legacy banked firms.",
                "rescues": ["R1b"],
            },
            {
                "sentence": "2026 quarterly internal term-loan ratings carry diverging symmetric ordinal misclassification noise across regions, distorting boundary grades G1 and G4.",
                "rescues": ["R2a", "R2b"],
            },
            {
                "sentence": "Commercial property SPVs default when their parent holding group faces an unrefinanced debt maturity wall 3 to 15 months ahead rather than on standalone SPV metrics or same-year maturities.",
                "rescues": ["R3a", "R3b"],
            },
        ],
        "routes": [{"name": "golden", "answer": call_top3, "golden": True}] + [
            {"name": k, "answer": routes[k]["call"]} for k in shortcut_keys
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": call_top3,
            "golden_family": golden_family_eff,
            "shortcuts": [{"name": k, "answer": routes[k]["call"]} for k in shortcut_keys],
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": call_top3,
            "reflex_route": {"answer": routes["reflex"]["call"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "finite-pool SME deposit cream-skimming depletion integrated over forward 2027 penetration",
                    "precedent": ["L81", "L14", "L93"],
                    "dropped": {
                        "answer": routes["S1_dropped"]["call"],
                        "results_moved": ["R1a", "R1b"],
                    },
                    "alone": {
                        "answer": routes["S1_only_fixed"]["call"],
                        "results_rescued": ["R1a", "R1b"],
                    },
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "4-state HMM deconvolution of diverging 2026 symmetric ordinal rating misclassification noise",
                    "precedent": ["L86", "L97", "L01"],
                    "dropped": {
                        "answer": routes["S2_dropped"]["call"],
                        "results_moved": ["R2a", "R2b"],
                    },
                    "alone": {
                        "answer": routes["S2_only_fixed"]["call"],
                        "results_rescued": ["R2a", "R2b"],
                    },
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "CRE SPV parent-group cross-default pre-maturity refinancing shortfall peaking 3 to 15 months ahead",
                    "precedent": ["L105", "L115", "L91"],
                    "dropped": {
                        "answer": routes["S3_dropped"]["call"],
                        "results_moved": ["R3a", "R3b"],
                    },
                    "alone": {
                        "answer": routes["S3_only_fixed"]["call"],
                        "results_rescued": ["R3a", "R3b"],
                    },
                },
                {
                    "id": "R0",
                    "kind": "reflex",
                    "name": "APPROVED_2027 supersession, regional crosswalk mapping, mixed date normalization, and exact batch dedup",
                    "precedent": ["R01", "R06"],
                },
            ],
        },
    }

    if write_files:
        fig_path = os.path.join(HERE, "figures.json")
        eff_path = os.path.join(HERE, "effort.json")
        with open(fig_path, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(eff_path, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
        print(f"Wrote {fig_path} and {eff_path}")

    return figures, effort


if __name__ == "__main__":
    figs, _ = run_all(write_files=True)
    print(f"Golden Call: {figs['call_ranked']} (runner-up {figs['runner_up']}), top3_gap={figs['golden_top3_gap_bps']} bps, "
          f"Cartesian {figs['cartesian_variant_count']} flips={figs['cartesian_flips']}, min_gap={figs['cartesian_min_top3_gap_bps']} bps")
    print(f"Graded 6: F1_UPP={figs['F1_UPP']} F1_ORB={figs['F1_ORB']} F2_LNK={figs['F2_LNK']} "
          f"F2_JNK={figs['F2_JNK']} F3_MLM={figs['F3_MLM']} F3_KRL={figs['F3_KRL']}")
