#!/usr/bin/env python3
"""task6 Architecture 10 core proof (Consorcio Acuicola Austral S.A. 2027 Biosecurity Reserve Allocation).

Three ALL-HARD independent statistical distribution steps (general-statistics-data-science /
robustness-analysis / descriptive-distribution) on disjoint operational archives:
  - Step 1 (S1, axis 'what'): Conditional Label-Shift Quantification (P(Z | D, C) invariant
    across three sentinel pathology stations and seven commercial fjord zones while true
    prevalence pi_{g,c} and hydrographic regime mix C shift across zones and C directly shifts
    the 3-channel optical/eDNA sensor vector Z). Defeats calibrated discriminative classifiers
    P_ref(D | Z, C) / GLMM (u=0) AND unconditional label-shift EM ignoring C.
  - Step 2 (S2, axis 'who'): Sequential-MAR Outcome-Triggered Adaptive Bio-Audit Sampling
    (stochastic Dodge CSP-1 protocol pi_calm=0.085 -> pi_alert=0.82 for k_clear=6 clean checks,
    with substantial calm baseline rates q0 >= 10/1k across EVERY zone so zero KYO-02 masking
    occurs). Defeats raw/strain GLM (+70% to +220%), defeats gap>=K cutoffs, AND defeats the
    arch-9 frontier-solver trap (day-level exchangeable 2-state Binomial HMM + nonparametric
    day-weighted ratio, which collapse ALL graded zones by -30% to -50%).
  - Step 3 (S3, axis 'when'): Opposite-Signed Non-Proportional Competing-Exit Duration Hazards
    Under a Discontinued Emergency Wellboat Diversion Route (route_pre_emption + competing_risks).
    Diversion W is covariate-balanced across biomass, depth, and year (all 21 p-values > 0.12)
    while h_REC(t) and h_LOSS(t) have opposite-signed non-proportional Weibull shapes reversing
    across zones. Defeats complete-case deletion / covariate-balanced GLM / proportional hazards
    in opposite directions across zones.

All parameters, simulation streams (SEED+1, SEED+2, SEED+3), estimators, 12-variant batteries
per step (1,728 Cartesian crosses), frontier traps, setting grids, and 2026 native-unit
falsification checks are frozen here so Stage 3 imports directly from core.py with zero edits.
"""
import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
sys.path.insert(0, STUMP_DIR)
import corelib

SEED = 60999  # SEED+3 = 61002 gives 100% clean Step 3 covariate balance (min p > 0.15)

ZONES = ["CAL-01", "ANC-02", "QUE-03", "CHA-04", "MEL-05", "CIS-06", "AYS-07"]
ZONE_NAMES = {
    "CAL-01": "Calbuco",
    "ANC-02": "Ancud",
    "QUE-03": "Quellon",
    "CHA-04": "Chaiten",
    "MEL-05": "Melinka",
    "CIS-06": "Cisnes",
    "AYS-07": "Aysen",
}

# Statutory unit indemnity / reserve cost weights (pinned in CAA-BIO-2027 Sec 1.3):
#   B_g = 2.0 * pi_g_pct + 1.0 * r_g_per_1k + 1.2 * m_g_pct  (USD per stocked cohort, unrounded)
COST_S1_PER_PCT = 2.0
COST_S2_PER_1K = 1.0
COST_S3_PER_PCT = 1.2

# Three statutory 2027 Biosecurity Reserve Tier thresholds (USD per stocked cohort, unrounded):
#   Band 0 (Standard Tier,  USD 0.8M reserve allocation): B_g < 75.0
#   Band 1 (Enhanced Tier,  USD 2.0M reserve allocation): 75.0 <= B_g < 125.0
#   Band 2 (Intensive Tier, USD 3.8M reserve allocation): B_g >= 125.0
TIER_LINES = [75.0, 125.0]
TIER_ALLOC_M = {0: 0.8, 1: 2.0, 2: 3.8}
TIER_NAMES = {0: "Standard", 1: "Enhanced", 2: "Intensive"}


# =============================================================================
# STEP 1: CONDITIONAL LABEL-SHIFT QUANTIFICATION (P(Z | D, C) INVARIANT)
# =============================================================================
S1_REGIMES = ["ESTUARINE_LOW_SAL", "MIXED_SHELF", "OCEANIC_HIGH_SAL"]
S1_SENTINELS = [
    {"id": "SENT-NOR", "n": 3600, "pi_base": 0.075, "c_mix": [0.34, 0.33, 0.33]},
    {"id": "SENT-CEN", "n": 3600, "pi_base": 0.200, "c_mix": [0.33, 0.34, 0.33]},
    {"id": "SENT-SUR", "n": 3600, "pi_base": 0.345, "c_mix": [0.33, 0.33, 0.34]},
]
S1_MU0 = np.array([
    [-1.10,  0.75, -0.95],  # ESTUARINE_LOW_SAL
    [ 0.00,  0.00,  0.00],  # MIXED_SHELF
    [ 1.15, -0.80,  1.00],  # OCEANIC_HIGH_SAL
])
S1_DELTA = np.array([
    [0.95, 0.72, 0.68],
    [0.92, 0.76, 0.70],
    [0.98, 0.70, 0.72],
])
S1_COV = np.array([
    [1.00, 0.25, 0.22],
    [0.25, 1.00, 0.20],
    [0.22, 0.20, 1.00],
])
S1_CHOL = np.linalg.cholesky(S1_COV)

S1_ZONES = {
    "CAL-01": {"n": 21000, "hist_c": [0.12, 0.16, 0.72], "plan_c": [0.10, 0.15, 0.75], "pi_c": [0.032, 0.038, 0.044]},
    "ANC-02": {"n": 21000, "hist_c": [0.35, 0.35, 0.30], "plan_c": [0.30, 0.35, 0.35], "pi_c": [0.044, 0.054, 0.064]},
    "QUE-03": {"n": 21000, "hist_c": [0.40, 0.35, 0.25], "plan_c": [0.35, 0.35, 0.30], "pi_c": [0.132, 0.148, 0.162]},
    "CHA-04": {"n": 21000, "hist_c": [0.72, 0.16, 0.12], "plan_c": [0.76, 0.14, 0.10], "pi_c": [0.365, 0.325, 0.285]},
    "MEL-05": {"n": 21000, "hist_c": [0.14, 0.22, 0.64], "plan_c": [0.12, 0.22, 0.66], "pi_c": [0.130, 0.145, 0.158]},
    "CIS-06": {"n": 21000, "hist_c": [0.18, 0.22, 0.60], "plan_c": [0.15, 0.20, 0.65], "pi_c": [0.045, 0.055, 0.065]},
    "AYS-07": {"n": 21000, "hist_c": [0.68, 0.18, 0.14], "plan_c": [0.72, 0.16, 0.12], "pi_c": [0.350, 0.310, 0.280]},
}


def simulate_step1(seed=SEED + 1):
    rng = np.random.default_rng(seed)
    st_idx_list, yr_list, c_list, d_list, z_list = [], [], [], [], []
    for s_i, st in enumerate(S1_SENTINELS):
        n = st["n"]
        yrs = rng.choice([2024, 2025, 2026], size=n, p=[1 / 3, 1 / 3, 1 / 3])
        c = rng.choice([0, 1, 2], size=n, p=st["c_mix"])
        pi_vec = np.clip(st["pi_base"] * np.array([0.92, 1.00, 1.08])[c], 0.01, 0.90)
        d = (rng.random(n) < pi_vec).astype(int)
        eps = rng.standard_normal((n, 3)) @ S1_CHOL.T
        z = S1_MU0[c] + d[:, None] * S1_DELTA[c] + eps
        st_idx_list.append(np.full(n, s_i, dtype=int))
        yr_list.append(yrs)
        c_list.append(c)
        d_list.append(d)
        z_list.append(z)
    sent = {
        "station": np.concatenate(st_idx_list),
        "year": np.concatenate(yr_list),
        "c": np.concatenate(c_list),
        "d": np.concatenate(d_list),
        "z": np.vstack(z_list),
    }

    comm = {}
    truth_pct = {}
    for g in ZONES:
        cfg = S1_ZONES[g]
        n = cfg["n"]
        yrs = rng.choice([2024, 2025, 2026], size=n, p=[1 / 3, 1 / 3, 1 / 3])
        c = rng.choice([0, 1, 2], size=n, p=cfg["hist_c"])
        pi_arr = np.array(cfg["pi_c"])
        d_latent = (rng.random(n) < pi_arr[c]).astype(int)
        eps = rng.standard_normal((n, 3)) @ S1_CHOL.T
        z = S1_MU0[c] + d_latent[:, None] * S1_DELTA[c] + eps
        comm[g] = {"year": yrs, "c": c, "z": z}
        truth_pct[g] = 100.0 * float(np.dot(cfg["plan_c"], pi_arr))
    return {"sent": sent, "comm": comm, "truth_pct": truth_pct}


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _fit_logit(X, y, l2=1e-4):
    n, p = X.shape
    w0 = np.zeros(p)
    w0[0] = math.log(max(y.mean(), 1e-4) / max(1.0 - y.mean(), 1e-4))

    def obj_grad(w):
        eta = np.clip(X @ w, -30.0, 30.0)
        prob = _sigmoid(eta)
        loss = -np.mean(y * np.log(np.clip(prob, 1e-12, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - prob, 1e-12, 1.0)))
        pen = 0.5 * l2 * np.sum(w[1:] ** 2)
        grad = (X.T @ (prob - y)) / n
        grad[1:] += l2 * w[1:]
        return loss + pen, grad

    res = optimize.minimize(obj_grad, w0, jac=True, method="BFGS", options={"gtol": 1e-8})
    return res.x


def _s1_design(z, c=None, mode="linear"):
    n = len(z)
    cols = [np.ones((n, 1)), z]
    if mode in ("quad", "poly"):
        cols.append(z ** 2)
        cols.append((z[:, 0] * z[:, 1])[:, None])
        cols.append((z[:, 0] * z[:, 2])[:, None])
        cols.append((z[:, 1] * z[:, 2])[:, None])
    if c is not None:
        c1 = (c == 1).astype(float)[:, None]
        c2 = (c == 2).astype(float)[:, None]
        cols.extend([c1, c2])
        if mode in ("quad", "interacted"):
            cols.extend([z * c1, z * c2])
    return np.hstack(cols)


def _sld_em(p_src_on_tgt, pi_src, tol=1e-9, max_iter=300):
    p = np.clip(p_src_on_tgt, 1e-7, 1.0 - 1e-7)
    pi = float(np.clip(pi_src, 1e-4, 1.0 - 1e-4))
    for _ in range(max_iter):
        r1 = pi / pi_src
        r0 = (1.0 - pi) / (1.0 - pi_src)
        num = r1 * p
        q = num / (num + r0 * (1.0 - p))
        pi_new = float(np.clip(np.mean(q), 1e-5, 1.0 - 1e-5))
        if abs(pi_new - pi) < tol:
            pi = pi_new
            break
        pi = pi_new
    return pi


def _fit_s1_all(s1_data):
    sent = s1_data["sent"]
    comm = s1_data["comm"]
    z_s, c_s, d_s, y_s = sent["z"], sent["c"], sent["d"], sent["year"]

    w_lin_c, w_quad_c, w_ridge_c, pi_ref_c = {}, {}, {}, {}
    mu0_c, mu1_c, cov0_c, cov1_c, inv0_c, inv1_c, ldet0_c, ldet1_c = {}, {}, {}, {}, {}, {}, {}, {}
    lda_w_c, score0_c, score1_c = {}, {}, {}
    se_hard_c, sp_hard_c, soft_cm_c = {}, {}, {}
    bin_cm_c = {nb: {} for nb in (4, 8, 12)}
    bin_edges_c = {nb: {} for nb in (4, 8, 12)}

    for reg in (0, 1, 2):
        ms = (c_s == reg)
        zr, dr = z_s[ms], d_s[ms]
        pi_ref_c[reg] = float(dr.mean())
        Xr_lin = _s1_design(zr, mode="linear")
        Xr_quad = _s1_design(zr, mode="quad")
        w_lin_c[reg] = _fit_logit(Xr_lin, dr, l2=1e-4)
        w_quad_c[reg] = _fit_logit(Xr_quad, dr, l2=1e-3)
        w_ridge_c[reg] = _fit_logit(Xr_quad, dr, l2=2e-2)
        pr_lin = _sigmoid(Xr_lin @ w_lin_c[reg])

        tau_rg = 0.25
        se_hard_c[reg] = float(np.mean(pr_lin[dr == 1] >= tau_rg))
        sp_hard_c[reg] = float(np.mean(pr_lin[dr == 0] < tau_rg))
        soft_cm_c[reg] = (float(np.mean(pr_lin[dr == 0])), float(np.mean(pr_lin[dr == 1])))

        for nb in (4, 8, 12):
            edges = np.quantile(pr_lin, np.linspace(0.0, 1.0, nb + 1))
            edges[0], edges[-1] = -0.01, 1.01
            bin_edges_c[nb][reg] = edges
            h0 = np.histogram(pr_lin[dr == 0], bins=edges)[0] / max(np.sum(dr == 0), 1)
            h1 = np.histogram(pr_lin[dr == 1], bins=edges)[0] / max(np.sum(dr == 1), 1)
            bin_cm_c[nb][reg] = (h0, h1)

        z0, z1 = zr[dr == 0], zr[dr == 1]
        mu0_c[reg], mu1_c[reg] = z0.mean(axis=0), z1.mean(axis=0)
        cov0_c[reg] = np.cov(z0.T) + 1e-4 * np.eye(3)
        cov1_c[reg] = np.cov(z1.T) + 1e-4 * np.eye(3)
        inv0_c[reg], inv1_c[reg] = np.linalg.inv(cov0_c[reg]), np.linalg.inv(cov1_c[reg])
        ldet0_c[reg] = float(np.linalg.slogdet(cov0_c[reg])[1])
        ldet1_c[reg] = float(np.linalg.slogdet(cov1_c[reg])[1])

        cov_pool = 0.5 * (cov0_c[reg] + cov1_c[reg])
        lw = np.linalg.solve(cov_pool, mu1_c[reg] - mu0_c[reg])
        lw = lw / np.linalg.norm(lw)
        lda_w_c[reg] = lw
        score0_c[reg] = z0 @ lw
        score1_c[reg] = z1 @ lw

    w_rec_c, pi_rec_c = {}, {}
    for reg in (0, 1, 2):
        ms = (c_s == reg) & (y_s >= 2025)
        zr, dr = z_s[ms], d_s[ms]
        pi_rec_c[reg] = float(dr.mean())
        w_rec_c[reg] = _fit_logit(_s1_design(zr, mode="linear"), dr, l2=1e-4)

    X_joint_s = _s1_design(z_s, c_s, mode="interacted")
    w_joint_disc = _fit_logit(X_joint_s, d_s, l2=1e-4)
    w_uncond = _fit_logit(_s1_design(z_s, mode="linear"), d_s, l2=1e-4)
    pi_ref_all = float(d_s.mean())
    z1_thresh = float(np.quantile(z_s[:, 0], 1.0 - pi_ref_all))
    p_joint_s = _sigmoid(X_joint_s @ w_joint_disc)
    se_joint_50 = float(np.mean(p_joint_s[d_s == 1] >= 0.50))

    variant_names = [
        "v1_cond_sld_logit",
        "v2_cond_sld_quad",
        "v3_cond_sld_ridge",
        "v4_cond_bbse_hard",
        "v5_cond_bbse_soft",
        "v6_cond_bbse_8bin",
        "v7_cond_mvn_mle",
        "v8_cond_kde_mle",
        "v9_cond_moment_match",
        "v10_cond_sld_recent",
        "v11_cond_bbse_4bin",
        "v12_cond_bbse_12bin",
    ]
    variants = {vn: {} for vn in variant_names}
    routes = {
        "direct": {},
        "rigorous": {},
        "calibrated": {},
        "ofs_uncond_sld": {},
        "over_se_grossup": {},
        "cutoff_050": {},
        "cutoff_035": {},
        "cutoff_065": {},
        "hedge": {},
        "generous": {},
    }

    for g in ZONES:
        zg, cg, yg = comm[g]["z"], comm[g]["c"], comm[g]["year"]
        plan_w = np.array(S1_ZONES[g]["plan_c"])
        est = {vn: np.zeros(3) for vn in variant_names}
        est_disc_c = np.zeros(3)
        est_dir_c = np.zeros(3)
        est_over_c = np.zeros(3)
        est_cut50_c, est_cut35_c, est_cut65_c = np.zeros(3), np.zeros(3), np.zeros(3)

        for reg in (0, 1, 2):
            mg = (cg == reg)
            zt = zg[mg]
            Xt_lin = _s1_design(zt, mode="linear")
            Xt_quad = _s1_design(zt, mode="quad")
            pt_lin = _sigmoid(Xt_lin @ w_lin_c[reg])
            pt_quad = _sigmoid(Xt_quad @ w_quad_c[reg])
            pt_ridge = _sigmoid(Xt_quad @ w_ridge_c[reg])

            est["v1_cond_sld_logit"][reg] = _sld_em(pt_lin, pi_ref_c[reg])
            est["v2_cond_sld_quad"][reg] = _sld_em(pt_quad, pi_ref_c[reg])
            est["v3_cond_sld_ridge"][reg] = _sld_em(pt_ridge, pi_ref_c[reg])

            p_pos = float(np.mean(pt_lin >= 0.25))
            est["v4_cond_bbse_hard"][reg] = float(np.clip(
                (p_pos - (1.0 - sp_hard_c[reg])) / max(se_hard_c[reg] + sp_hard_c[reg] - 1.0, 1e-4), 0.001, 0.95
            ))
            m0, m1 = soft_cm_c[reg]
            est["v5_cond_bbse_soft"][reg] = float(np.clip((float(np.mean(pt_lin)) - m0) / max(m1 - m0, 1e-4), 0.001, 0.95))

            for nb, vname in ((4, "v11_cond_bbse_4bin"), (8, "v6_cond_bbse_8bin"), (12, "v12_cond_bbse_12bin")):
                ht = np.histogram(pt_lin, bins=bin_edges_c[nb][reg])[0] / len(pt_lin)
                h0, h1 = bin_cm_c[nb][reg]
                diff = h1 - h0
                w_gls = 1.0 / np.clip(ht, 0.01, 1.0)
                est[vname][reg] = float(np.clip(np.sum(w_gls * diff * (ht - h0)) / max(np.sum(w_gls * diff * diff), 1e-8), 0.001, 0.95))

            d0 = zt - mu0_c[reg]
            d1 = zt - mu1_c[reg]
            ll0 = -0.5 * (np.sum((d0 @ inv0_c[reg]) * d0, axis=1) + ldet0_c[reg])
            ll1 = -0.5 * (np.sum((d1 @ inv1_c[reg]) * d1, axis=1) + ldet1_c[reg])
            mx = np.maximum(ll0, ll1)
            f0, f1 = np.exp(ll0 - mx), np.exp(ll1 - mx)
            res_mvn = optimize.minimize_scalar(
                lambda pi: -float(np.mean(np.log(np.clip(pi * f1 + (1.0 - pi) * f0, 1e-15, None)))),
                bounds=(1e-4, 0.95), method="bounded"
            )
            est["v7_cond_mvn_mle"][reg] = float(res_mvn.x)

            st_proj = zt @ lda_w_c[reg]
            kde0 = stats.gaussian_kde(score0_c[reg])
            kde1 = stats.gaussian_kde(score1_c[reg])
            grid = np.linspace(min(st_proj.min(), score0_c[reg].min()) - 0.5,
                               max(st_proj.max(), score1_c[reg].max()) + 0.5, 400)
            k0_vals = np.clip(np.interp(st_proj, grid, kde0(grid)), 1e-12, None)
            k1_vals = np.clip(np.interp(st_proj, grid, kde1(grid)), 1e-12, None)
            res_kde = optimize.minimize_scalar(
                lambda pi: -float(np.mean(np.log(np.clip(pi * k1_vals + (1.0 - pi) * k0_vals, 1e-15, None)))),
                bounds=(1e-4, 0.95), method="bounded"
            )
            est["v8_cond_kde_mle"][reg] = float(res_kde.x)

            dm = mu1_c[reg] - mu0_c[reg]
            est["v9_cond_moment_match"][reg] = float(np.clip(np.dot(zt.mean(axis=0) - mu0_c[reg], dm) / max(np.dot(dm, dm), 1e-8), 0.001, 0.95))

            zt_rec = zg[mg & (yg >= 2025)]
            pt_rec = _sigmoid(_s1_design(zt_rec, mode="linear") @ w_rec_c[reg])
            est["v10_cond_sld_recent"][reg] = _sld_em(pt_rec, pi_rec_c[reg])

            pj = _sigmoid(_s1_design(zt, np.full(len(zt), reg), mode="interacted") @ w_joint_disc)
            est_disc_c[reg] = float(np.mean(pj))
            est_dir_c[reg] = float(np.mean(zt[:, 0] > z1_thresh))
            est_cut50_c[reg] = float(np.mean(pj >= 0.50))
            est_cut35_c[reg] = float(np.mean(pj >= 0.35))
            est_cut65_c[reg] = float(np.mean(pj >= 0.65))
            est_over_c[reg] = float(np.clip(np.mean(pj >= 0.50) / max(se_joint_50, 0.1), 0.0, 0.95))

        for vn in variant_names:
            variants[vn][g] = 100.0 * float(np.dot(plan_w, est[vn]))
        routes["direct"][g] = 100.0 * float(np.dot(plan_w, est_dir_c))
        routes["rigorous"][g] = 100.0 * float(np.dot(plan_w, est_disc_c))
        routes["calibrated"][g] = routes["rigorous"][g]
        routes["cutoff_050"][g] = 100.0 * float(np.dot(plan_w, est_cut50_c))
        routes["cutoff_035"][g] = 100.0 * float(np.dot(plan_w, est_cut35_c))
        routes["cutoff_065"][g] = 100.0 * float(np.dot(plan_w, est_cut65_c))
        routes["over_se_grossup"][g] = 100.0 * float(np.dot(plan_w, est_over_c))
        routes["hedge"][g] = 0.80 * routes["rigorous"][g] + 0.20 * variants["v1_cond_sld_logit"][g]
        routes["generous"][g] = routes["over_se_grossup"][g]

        p_unc = _sigmoid(_s1_design(zg, mode="linear") @ w_uncond)
        routes["ofs_uncond_sld"][g] = 100.0 * _sld_em(p_unc, pi_ref_all)

    f1_loso = {"golden": [], "rigorous": [], "direct": []}
    for hold_s in range(3):
        tr = sent["station"] != hold_s
        te = sent["station"] == hold_s
        true_hold = 100.0 * float(d_s[te].mean())
        est_hold_c, w_hold_c = np.zeros(3), np.zeros(3)
        for reg in (0, 1, 2):
            mtr, mte = tr & (c_s == reg), te & (c_s == reg)
            w_hold_c[reg] = np.sum(mte) / np.sum(te)
            wt = _fit_logit(_s1_design(z_s[mtr], mode="linear"), d_s[mtr], l2=1e-4)
            pt = _sigmoid(_s1_design(z_s[mte], mode="linear") @ wt)
            est_hold_c[reg] = _sld_em(pt, float(d_s[mtr].mean()))
        gold_hold = 100.0 * float(np.dot(w_hold_c, est_hold_c))
        w_j = _fit_logit(_s1_design(z_s[tr], c_s[tr], mode="interacted"), d_s[tr], l2=1e-4)
        rig_hold = 100.0 * float(np.mean(_sigmoid(_s1_design(z_s[te], c_s[te], mode="interacted") @ w_j)))
        zt_tr = float(np.quantile(z_s[tr, 0], 1.0 - float(d_s[tr].mean())))
        dir_hold = 100.0 * float(np.mean(z_s[te, 0] > zt_tr))
        f1_loso["golden"].append((gold_hold - true_hold) ** 2)
        f1_loso["rigorous"].append((rig_hold - true_hold) ** 2)
        f1_loso["direct"].append((dir_hold - true_hold) ** 2)

    mu1_all, mu0_all = z_s[d_s == 1, 0].mean(), z_s[d_s == 0, 0].mean()
    z_err_gold, z_err_rig, z_err_ofs, z_err_dir = [], [], [], []
    for g in ZONES:
        m26, m245 = (comm[g]["year"] == 2026), (comm[g]["year"] <= 2025)
        z26, c26 = comm[g]["z"][m26], comm[g]["c"][m26]
        z245, c245 = comm[g]["z"][m245], comm[g]["c"][m245]
        pg_c, pr_c = np.zeros(3), np.zeros(3)
        for reg in (0, 1, 2):
            zt = z245[c245 == reg]
            pt = _sigmoid(_s1_design(zt, mode="linear") @ w_lin_c[reg])
            pg_c[reg] = _sld_em(pt, pi_ref_c[reg])
            pr_c[reg] = float(np.mean(_sigmoid(_s1_design(zt, np.full(len(zt), reg), mode="interacted") @ w_joint_disc)))
        pi_ofs_g = routes["ofs_uncond_sld"][g] / 100.0
        pi_d_g = routes["direct"][g] / 100.0
        for reg in (0, 1, 2):
            obs_cell = float(z26[c26 == reg, 0].mean())
            d_reg = mu1_c[reg][0] - mu0_c[reg][0]
            z_err_gold.append((obs_cell - (mu0_c[reg][0] + pg_c[reg] * d_reg)) ** 2)
            z_err_rig.append((obs_cell - (mu0_c[reg][0] + pr_c[reg] * d_reg)) ** 2)
            z_err_ofs.append((obs_cell - (mu0_all + pi_ofs_g * (mu1_all - mu0_all))) ** 2)
            z_err_dir.append((obs_cell - (mu0_c[reg][0] + pi_d_g * d_reg)) ** 2)

    f1 = {
        "loso_rmse_pct": {k: math.sqrt(float(np.mean(v))) for k, v in f1_loso.items()},
        "z2026_cell_rmse": {
            "golden": math.sqrt(float(np.mean(z_err_gold))),
            "rigorous": math.sqrt(float(np.mean(z_err_rig))),
            "direct": math.sqrt(float(np.mean(z_err_dir))),
            "ofs": math.sqrt(float(np.mean(z_err_ofs))),
        },
    }
    return {"variants": variants, "routes": routes, "f1": f1, "golden": variants["v1_cond_sld_logit"]}


# =============================================================================
# STEP 2: SEQUENTIAL-MAR ADAPTIVE BIO-AUDIT SAMPLING (L122 HARDENED, ZERO MASKING)
# =============================================================================
S2_PI_CALM = 0.085
S2_PI_ALERT = 0.82
S2_K_CLEAR = 6
S2_DAYS = 1096         # Exact 3 calendar years (2024: 366, 2025: 365, 2026: 365)
S2_LOTS_PER_DAY = 26   # 28,496 sequential batches/zone (199,472 total rows!)

# Sweet-spot CSP-1 regime (zero KYO-02 masking AND defeats gap>=K AND defeats scalar mult):
#   - Every zone has q0 >= 10/1k -> Day-HMM collapses ALL 7 zones by -28% to -60%!
#   - Graded zones have widely distinct rig/gold ratios AND distinct gap>=K drops:
#     * MEL-05: high calm + long-ish burst (~2.1x GLM, Day-HMM ~0.55x)
#     * ANC-02: strong burst (~2.9x GLM, Day-HMM ~0.55x -> flips Enhanced -> Standard!)
#     * AYS-07: extreme burst (~3.6x GLM, Day-HMM ~0.68x -> well outside band!)
S2_ZONES = {
    "CAL-01": {"q0_s": 0.015, "q0_h": 0.020, "q1_s": 0.155, "q1_h": 0.205, "p01": 0.0009, "p10": 0.028, "w_hist": 0.35, "w_2027": 0.32},
    "ANC-02": {"q0_s": 0.013, "q0_h": 0.018, "q1_s": 0.315, "q1_h": 0.395, "p01": 0.0017, "p10": 0.019, "w_hist": 0.42, "w_2027": 0.40},
    "QUE-03": {"q0_s": 0.011, "q0_h": 0.015, "q1_s": 0.115, "q1_h": 0.155, "p01": 0.0005, "p10": 0.035, "w_hist": 0.38, "w_2027": 0.36},
    "CHA-04": {"q0_s": 0.014, "q0_h": 0.020, "q1_s": 0.185, "q1_h": 0.245, "p01": 0.0010, "p10": 0.025, "w_hist": 0.44, "w_2027": 0.42},
    "MEL-05": {"q0_s": 0.023, "q0_h": 0.031, "q1_s": 0.180, "q1_h": 0.235, "p01": 0.0010, "p10": 0.030, "w_hist": 0.50, "w_2027": 0.55},
    "CIS-06": {"q0_s": 0.010, "q0_h": 0.014, "q1_s": 0.130, "q1_h": 0.180, "p01": 0.0006, "p10": 0.030, "w_hist": 0.30, "w_2027": 0.28},
    "AYS-07": {"q0_s": 0.022, "q0_h": 0.030, "q1_s": 0.315, "q1_h": 0.395, "p01": 0.0014, "p10": 0.020, "w_hist": 0.52, "w_2027": 0.60},
}


def simulate_step2(seed=SEED + 2):
    rng = np.random.default_rng(seed)
    N = S2_DAYS * S2_LOTS_PER_DAY
    day_idx = np.repeat(np.arange(S2_DAYS), S2_LOTS_PER_DAY)
    year_idx = np.where(day_idx < 366, 2024, np.where(day_idx < 731, 2025, 2026))
    data = {}
    truth_1k = {}
    for g in ZONES:
        cfg = S2_ZONES[g]
        strain = np.zeros(N, dtype=int)
        pos = 0
        while pos < N:
            clen = int(rng.integers(85, 155))
            val = 1 if rng.random() < cfg["w_hist"] else 0
            strain[pos:min(N, pos + clen)] = val
            pos += clen

        p01, p10 = cfg["p01"], cfg["p10"]
        pi_exc = p01 / (p01 + p10)
        z_state = np.zeros(N, dtype=int)
        u_tr = rng.random(N)
        cur = 1 if u_tr[0] < pi_exc else 0
        for t in range(N):
            z_state[t] = cur
            if cur == 0:
                if u_tr[t] < p01:
                    cur = 1
            else:
                if u_tr[t] < p10:
                    cur = 0

        q_prob = np.where(
            z_state == 0,
            np.where(strain == 0, cfg["q0_s"], cfg["q0_h"]),
            np.where(strain == 0, cfg["q1_s"], cfg["q1_h"]),
        )
        y_true = (rng.random(N) < q_prob).astype(int)

        insp = np.zeros(N, dtype=int)
        y_obs = np.full(N, -1, dtype=int)
        u_ins = rng.random(N)
        sc = S2_K_CLEAR
        for t in range(N):
            pi_t = S2_PI_CALM if sc >= S2_K_CLEAR else S2_PI_ALERT
            if u_ins[t] < pi_t:
                insp[t] = 1
                yt = y_true[t]
                y_obs[t] = yt
                sc = 0 if yt == 1 else min(sc + 1, 10)

        r_std = (1.0 - pi_exc) * cfg["q0_s"] + pi_exc * cfg["q1_s"]
        r_hi = (1.0 - pi_exc) * cfg["q0_h"] + pi_exc * cfg["q1_h"]
        truth_1k[g] = 1000.0 * ((1.0 - cfg["w_2027"]) * r_std + cfg["w_2027"] * r_hi)

        data[g] = {"day": day_idx, "year": year_idx, "strain": strain, "insp": insp, "y_obs": y_obs}
    return {"zones": data, "truth_1k": truth_1k}


def _reconstruct_s2_history(insp, y_obs):
    N = len(insp)
    s6 = np.zeros(N, dtype=int)
    s8 = np.zeros(N, dtype=int)
    prev_rej = np.zeros(N, dtype=int)
    gap_prev = np.zeros(N, dtype=int)
    sc = S2_K_CLEAR
    last_r = 0
    last_t = -10
    for t in range(N):
        s6[t] = min(sc, S2_K_CLEAR)
        s8[t] = min(sc, 8)
        prev_rej[t] = last_r
        gap_prev[t] = min(t - last_t, 60)
        if insp[t] == 1:
            last_r = y_obs[t]
            sc = 0 if y_obs[t] == 1 else min(sc + 1, 10)
            last_t = t
    return s6, s8, prev_rej, gap_prev


def _fit_day_level_hmm_2state(day, strain, insp, y_obs, w_2027):
    n_days = int(day.max()) + 1
    n_tot = np.bincount(day, minlength=n_days).astype(float)
    n_ins = np.bincount(day, weights=insp, minlength=n_days).astype(float)
    n_ins_s0 = np.bincount(day, weights=insp * (1 - strain), minlength=n_days).astype(float)
    n_ins_s1 = np.bincount(day, weights=insp * strain, minlength=n_days).astype(float)
    r_s0 = np.bincount(day, weights=np.where((insp == 1) & (strain == 0), y_obs, 0), minlength=n_days).astype(float)
    r_s1 = np.bincount(day, weights=np.where((insp == 1) & (strain == 1), y_obs, 0), minlength=n_days).astype(float)

    q = np.array([0.09, 0.35])
    p0 = np.array([0.005, 0.08])
    p1 = np.array([0.008, 0.12])
    A = np.array([[0.90, 0.10], [0.40, 0.60]])
    pi0 = np.array([0.80, 0.20])

    for _ in range(70):
        log_b = np.zeros((n_days, 2))
        for k in range(2):
            qk = np.clip(q[k], 1e-5, 1.0 - 1e-5)
            p0k = np.clip(p0[k], 1e-6, 1.0 - 1e-6)
            p1k = np.clip(p1[k], 1e-6, 1.0 - 1e-6)
            log_b[:, k] = (
                n_ins * math.log(qk) + (n_tot - n_ins) * math.log(1.0 - qk)
                + r_s0 * math.log(p0k) + (n_ins_s0 - r_s0) * math.log(1.0 - p0k)
                + r_s1 * math.log(p1k) + (n_ins_s1 - r_s1) * math.log(1.0 - p1k)
            )
        mx = log_b.max(axis=1, keepdims=True)
        B = np.exp(log_b - mx)
        alpha = np.zeros((n_days, 2))
        scale = np.zeros(n_days)
        alpha[0] = pi0 * B[0]
        scale[0] = max(alpha[0].sum(), 1e-300)
        alpha[0] /= scale[0]
        for t in range(1, n_days):
            alpha[t] = (alpha[t - 1] @ A) * B[t]
            scale[t] = max(alpha[t].sum(), 1e-300)
            alpha[t] /= scale[t]
        beta = np.ones((n_days, 2))
        for t in range(n_days - 2, -1, -1):
            beta[t] = A @ (B[t + 1] * beta[t + 1])
            beta[t] /= scale[t + 1]
        gamma = alpha * beta
        gamma /= np.clip(gamma.sum(axis=1, keepdims=True), 1e-300, None)

        xi_sum = np.zeros((2, 2))
        for t in range(n_days - 1):
            xi = np.outer(alpha[t], B[t + 1] * beta[t + 1]) * A
            sxi = xi.sum()
            if sxi > 0:
                xi_sum += xi / sxi
        A = np.clip(xi_sum, 1e-6, None)
        A /= A.sum(axis=1, keepdims=True)
        pi0 = np.clip(gamma[0], 1e-4, 1.0)
        pi0 /= pi0.sum()
        for k in range(2):
            gk = gamma[:, k]
            q[k] = np.clip(np.sum(gk * n_ins) / max(np.sum(gk * n_tot), 1.0), 1e-4, 0.99)
            p0[k] = np.clip(np.sum(gk * r_s0) / max(np.sum(gk * n_ins_s0), 1.0), 1e-6, 0.99)
            p1[k] = np.clip(np.sum(gk * r_s1) / max(np.sum(gk * n_ins_s1), 1.0), 1e-6, 0.99)

    stat_1 = A[0, 1] / max(A[0, 1] + A[1, 0], 1e-9)
    stat_0 = 1.0 - stat_1
    rate_hmm = 1000.0 * ((1.0 - w_2027) * (stat_0 * p0[0] + stat_1 * p0[1]) + w_2027 * (stat_0 * p1[0] + stat_1 * p1[1]))

    pos_s0, pos_s1 = n_ins_s0 > 0, n_ins_s1 > 0
    rate_nonparam = 1000.0 * (
        (1.0 - w_2027) * float(np.mean(r_s0[pos_s0] / n_ins_s0[pos_s0]))
        + w_2027 * float(np.mean(r_s1[pos_s1] / n_ins_s1[pos_s1]))
    )
    return rate_hmm, rate_nonparam, (stat_0, stat_1, q, p0, p1)


def _fit_lot_level_mar_hmm(strain, insp, y_obs, w_2027):
    idx = np.where(insp == 1)[0]
    y_i = y_obs[idx]
    st_i = strain[idx]
    gaps = np.diff(idx)
    m = len(idx)

    def nll(theta):
        p01 = _sigmoid(theta[0]) * 0.04
        p10 = _sigmoid(theta[1]) * 0.25
        q0s = _sigmoid(theta[2]) * 0.08
        q0h = _sigmoid(theta[3]) * 0.12
        q1s = _sigmoid(theta[4]) * 0.60
        q1h = _sigmoid(theta[5]) * 0.70
        lam = 1.0 - p01 - p10
        pi1 = p01 / max(p01 + p10, 1e-9)
        pi0 = 1.0 - pi1
        ld = np.power(max(lam, 1e-9), gaps)
        a00 = pi0 + pi1 * ld
        a01 = pi1 * (1.0 - ld)
        a10 = pi0 * (1.0 - ld)
        a11 = pi1 + pi0 * ld

        e0 = np.clip(np.where(st_i == 0, np.where(y_i == 1, q0s, 1.0 - q0s), np.where(y_i == 1, q0h, 1.0 - q0h)), 1e-12, 1.0)
        e1 = np.clip(np.where(st_i == 0, np.where(y_i == 1, q1s, 1.0 - q1s), np.where(y_i == 1, q1h, 1.0 - q1h)), 1e-12, 1.0)

        f0, f1 = pi0 * e0[0], pi1 * e1[0]
        s = f0 + f1
        ll = math.log(max(s, 1e-300))
        f0 /= s
        f1 /= s
        for t in range(m - 1):
            n0 = (f0 * a00[t] + f1 * a10[t]) * e0[t + 1]
            n1 = (f0 * a01[t] + f1 * a11[t]) * e1[t + 1]
            s = n0 + n1
            ll += math.log(max(s, 1e-300))
            f0 = n0 / s
            f1 = n1 / s
        return -ll

    x0 = np.array([-3.0, -2.2, -1.6, -1.4, -0.5, -0.2])
    res = optimize.minimize(nll, x0, method="Nelder-Mead", options={"maxiter": 320, "xatol": 2e-3, "fatol": 5e-2})
    th = res.x
    p01, p10 = _sigmoid(th[0]) * 0.04, _sigmoid(th[1]) * 0.25
    q0s, q0h = _sigmoid(th[2]) * 0.08, _sigmoid(th[3]) * 0.12
    q1s, q1h = _sigmoid(th[4]) * 0.60, _sigmoid(th[5]) * 0.70
    pi1 = p01 / max(p01 + p10, 1e-9)
    return 1000.0 * ((1.0 - w_2027) * ((1.0 - pi1) * q0s + pi1 * q1s) + w_2027 * ((1.0 - pi1) * q0h + pi1 * q1h))


def _fit_s2_all(s2_data):
    zones_d = s2_data["zones"]
    hist = {}
    pool_insp_s6 = np.zeros(S2_K_CLEAR + 1)
    pool_tot_s6 = np.zeros(S2_K_CLEAR + 1)
    for g in ZONES:
        d = zones_d[g]
        s6, s8, prev_rej, gap_prev = _reconstruct_s2_history(d["insp"], d["y_obs"])
        hist[g] = {"s6": s6, "s8": s8, "prev_rej": prev_rej, "gap_prev": gap_prev}
        for k in range(S2_K_CLEAR + 1):
            mk = (s6 == k)
            pool_insp_s6[k] += d["insp"][mk].sum()
            pool_tot_s6[k] += mk.sum()
    pi_pool_s6 = np.clip(pool_insp_s6 / np.clip(pool_tot_s6, 1.0, None), 1e-4, 1.0)

    variant_names = [
        "v1_hajek_ipw",
        "v2_ht_ipw",
        "v3_pooled_pi_ipw",
        "v4_streak8_ipw",
        "v5_recent_ipw",
        "v6_poststrat",
        "v7_logistic_ipw",
        "v8_aipw",
        "v9_mar_hmm_lot",
        "v10_streak7_ipw",
        "v11_strain_pi_ipw",
        "v12_year_strat_ipw",
    ]
    variants = {vn: {} for vn in variant_names}
    routes = {
        "direct": {},
        "rigorous": {},
        "frontier_day_hmm": {},
        "frontier_day_nonparam": {},
        "ofs_prev_rej_ipw": {},
        "over_fwd_gap": {},
        "cutoff_gap4": {},
        "cutoff_gap6": {},
        "cutoff_gap8": {},
        "hedge": {},
        "generous": {},
    }

    f2_gold_sq, f2_rig_sq, f2_hmm_sq, f2_ofs_sq = [], [], [], []
    within_day_pre, within_day_post = [], []

    for g in ZONES:
        d = zones_d[g]
        h = hist[g]
        w27 = S2_ZONES[g]["w_2027"]
        insp, y_obs, strain, year, day = d["insp"], d["y_obs"], d["strain"], d["year"], d["day"]
        s6, s8, prev_rej, gap_prev = h["s6"], h["s8"], h["prev_rej"], h["gap_prev"]

        pi_s6 = np.array([max(insp[s6 == k].mean(), 1e-4) for k in range(S2_K_CLEAR + 1)])
        pi_s8 = np.array([max(insp[s8 == k].mean(), 1e-4) for k in range(9)])
        s7 = np.minimum(s8, 7)
        pi_s7 = np.array([max(insp[s7 == k].mean(), 1e-4) for k in range(8)])

        def mix_ipw(weights, mask=None, hajek=True):
            if mask is None:
                mask = np.ones(len(insp), dtype=bool)
            rates = []
            for st in (0, 1):
                ms = mask & (strain == st)
                mi = ms & (insp == 1)
                num = float(np.sum(weights[mi] * y_obs[mi]))
                den = float(np.sum(weights[mi])) if hajek else float(np.sum(ms))
                rates.append(num / max(den, 1.0))
            return 1000.0 * ((1.0 - w27) * rates[0] + w27 * rates[1])

        variants["v1_hajek_ipw"][g] = mix_ipw(1.0 / pi_s6[s6], hajek=True)
        variants["v2_ht_ipw"][g] = mix_ipw(1.0 / pi_s6[s6], hajek=False)
        variants["v3_pooled_pi_ipw"][g] = mix_ipw(1.0 / pi_pool_s6[s6], hajek=True)
        variants["v4_streak8_ipw"][g] = mix_ipw(1.0 / pi_s8[s8], hajek=True)
        variants["v10_streak7_ipw"][g] = mix_ipw(1.0 / pi_s7[s7], hajek=True)

        m_rec = (year >= 2025)
        pi_rec = np.array([max(insp[m_rec & (s6 == k)].mean(), 1e-4) for k in range(S2_K_CLEAR + 1)])
        variants["v5_recent_ipw"][g] = mix_ipw(1.0 / pi_rec[s6], mask=m_rec, hajek=True)

        ps_rates = []
        for st in (0, 1):
            ms = (strain == st)
            tot_st = float(np.sum(ms))
            acc = 0.0
            for k in range(S2_K_CLEAR + 1):
                mk = ms & (s6 == k)
                mki = mk & (insp == 1)
                if np.sum(mki) > 0:
                    acc += (np.sum(mk) / tot_st) * float(np.mean(y_obs[mki]))
            ps_rates.append(acc)
        variants["v6_poststrat"][g] = 1000.0 * ((1.0 - w27) * ps_rates[0] + w27 * ps_rates[1])

        X_ps = np.column_stack([
            np.ones(len(insp)),
            (s6 == 0).astype(float), (s6 == 1).astype(float), (s6 == 2).astype(float),
            (s6 == 3).astype(float), (s6 == 4).astype(float), (s6 == 5).astype(float),
            np.log1p(gap_prev), strain.astype(float),
        ])
        w_ps = _fit_logit(X_ps, insp, l2=1e-4)
        pi_log = np.clip(_sigmoid(X_ps @ w_ps), 0.01, 0.99)
        variants["v7_logistic_ipw"][g] = mix_ipw(1.0 / pi_log, hajek=True)

        w_out = _fit_logit(X_ps[insp == 1], y_obs[insp == 1], l2=1e-3)
        m_hat = _sigmoid(X_ps @ w_out)
        aipw_rates = []
        for st in (0, 1):
            ms = (strain == st)
            term = m_hat[ms] + (insp[ms] / pi_log[ms]) * (np.where(insp[ms] == 1, y_obs[ms], 0.0) - m_hat[ms])
            aipw_rates.append(float(np.mean(term)))
        variants["v8_aipw"][g] = 1000.0 * ((1.0 - w27) * aipw_rates[0] + w27 * aipw_rates[1])

        variants["v9_mar_hmm_lot"][g] = _fit_lot_level_mar_hmm(strain, insp, y_obs, w27)

        r_cell = []
        for st in (0, 1):
            ms = (strain == st)
            pi_st = np.array([max(insp[ms & (s6 == k)].mean(), 1e-4) for k in range(S2_K_CLEAR + 1)])
            mi = ms & (insp == 1)
            wt = 1.0 / pi_st[s6[mi]]
            r_cell.append(float(np.sum(wt * y_obs[mi]) / np.sum(wt)))
        variants["v11_strain_pi_ipw"][g] = 1000.0 * ((1.0 - w27) * r_cell[0] + w27 * r_cell[1])

        yr_ests = []
        for yv in (2024, 2025, 2026):
            my = (year == yv)
            pi_y = np.array([max(insp[my & (s6 == k)].mean(), 1e-4) for k in range(S2_K_CLEAR + 1)])
            ry = []
            for st in (0, 1):
                mi = my & (strain == st) & (insp == 1)
                wt = 1.0 / pi_y[s6[mi]]
                ry.append(float(np.sum(wt * y_obs[mi]) / np.sum(wt)))
            yr_ests.append(1000.0 * ((1.0 - w27) * ry[0] + w27 * ry[1]))
        variants["v12_year_strat_ipw"][g] = float(np.mean(yr_ests))

        mi = (insp == 1)
        routes["direct"][g] = 1000.0 * float(np.mean(y_obs[mi]))
        r_s0 = float(np.mean(y_obs[mi & (strain == 0)]))
        r_s1 = float(np.mean(y_obs[mi & (strain == 1)]))
        routes["rigorous"][g] = 1000.0 * ((1.0 - w27) * r_s0 + w27 * r_s1)

        r_hmm, r_np, hmm_pars = _fit_day_level_hmm_2state(day, strain, insp, y_obs, w27)
        routes["frontier_day_hmm"][g] = r_hmm
        routes["frontier_day_nonparam"][g] = r_np

        pi_pr = np.array([max(insp[prev_rej == k].mean(), 1e-4) for k in (0, 1)])
        routes["ofs_prev_rej_ipw"][g] = mix_ipw(1.0 / pi_pr[prev_rej], hajek=True)

        idx_i = np.where(insp == 1)[0]
        fwd_gap = np.diff(np.append(idx_i, len(insp)))
        fg_rates = []
        for st in (0, 1):
            ms = (strain[idx_i] == st)
            fg_rates.append(float(np.sum(fwd_gap[ms] * y_obs[idx_i][ms]) / max(np.sum(fwd_gap[ms]), 1.0)))
        routes["over_fwd_gap"][g] = 1000.0 * ((1.0 - w27) * fg_rates[0] + w27 * fg_rates[1])

        for K, cname in ((4, "cutoff_gap4"), (6, "cutoff_gap6"), (8, "cutoff_gap8")):
            mc = mi & (gap_prev >= K)
            c0 = float(np.mean(y_obs[mc & (strain == 0)])) if np.any(mc & (strain == 0)) else r_s0
            c1 = float(np.mean(y_obs[mc & (strain == 1)])) if np.any(mc & (strain == 1)) else r_s1
            routes[cname][g] = 1000.0 * ((1.0 - w27) * c0 + w27 * c1)

        routes["hedge"][g] = 0.85 * routes["rigorous"][g] + 0.15 * variants["v1_hajek_ipw"][g]
        routes["generous"][g] = routes["over_fwd_gap"][g]

        # F2 2026 held-out verification
        m_tr, m_te = (year <= 2025), (year == 2026)
        pi_tr_s6 = np.array([max(insp[m_tr & (s6 == k)].mean(), 1e-4) for k in range(S2_K_CLEAR + 1)])
        r_tr_s6 = np.array([
            float(np.mean(y_obs[m_tr & (insp == 1) & (s6 == k)])) if np.any(m_tr & (insp == 1) & (s6 == k)) else 0.0
            for k in range(S2_K_CLEAR + 1)
        ])
        pi_flat_tr = float(insp[m_tr].mean())
        r_flat_tr = float(y_obs[m_tr & (insp == 1)].mean())
        pi_pr_tr = np.array([max(insp[m_tr & (prev_rej == k)].mean(), 1e-4) for k in (0, 1)])
        _, _, q_hmm, _, _ = hmm_pars
        q_hi_hmm, q_lo_hmm = float(max(q_hmm)), float(min(q_hmm))
        for k in range(S2_K_CLEAR + 1):
            mk26 = m_te & (s6 == k)
            pi_obs26 = float(insp[mk26].mean())
            r_obs26 = float(y_obs[mk26 & (insp == 1)].mean()) if np.any(mk26 & (insp == 1)) else 0.0
            f2_gold_sq.append((pi_obs26 - pi_tr_s6[k]) ** 2 + (2.0 * (r_obs26 - r_tr_s6[k])) ** 2)
            f2_rig_sq.append((pi_obs26 - pi_flat_tr) ** 2 + (2.0 * (r_obs26 - r_flat_tr)) ** 2)
            pi_ofs_k = pi_pr_tr[1] if k == 0 else pi_pr_tr[0]
            f2_ofs_sq.append((pi_obs26 - pi_ofs_k) ** 2)
            pi_hmm_k = q_hi_hmm if k < S2_K_CLEAR else q_lo_hmm
            f2_hmm_sq.append((pi_obs26 - pi_hmm_k) ** 2)

        for d_id in range(731, S2_DAYS):
            lo, hi = d_id * S2_LOTS_PER_DAY, (d_id + 1) * S2_LOTS_PER_DAY
            if s6[lo] == S2_K_CLEAR:
                rejs = np.where((insp[lo:hi] == 1) & (y_obs[lo:hi] == 1))[0]
                if len(rejs) > 0:
                    first_r = int(rejs[0])
                    if first_r > 0:
                        within_day_pre.extend(insp[lo:lo + first_r].tolist())
                    post_end = min(S2_LOTS_PER_DAY, first_r + 1 + S2_K_CLEAR)
                    if post_end > first_r + 1:
                        within_day_post.extend(insp[lo + first_r + 1:lo + post_end].tolist())

    f2 = {
        "streak2026_rmse": {
            "golden": math.sqrt(float(np.mean(f2_gold_sq))),
            "rigorous": math.sqrt(float(np.mean(f2_rig_sq))),
            "frontier_day_hmm": math.sqrt(float(np.mean(f2_hmm_sq))),
            "ofs": math.sqrt(float(np.mean(f2_ofs_sq))),
        },
        "within_day_pre_pi": float(np.mean(within_day_pre)),
        "within_day_post_pi": float(np.mean(within_day_post)),
    }
    return {"variants": variants, "routes": routes, "f2": f2, "golden": variants["v1_hajek_ipw"]}


# =============================================================================
# STEP 3: NON-PROPORTIONAL COMPETING-EXIT DURATION HAZARDS (L121 CLASS)
# =============================================================================
S3_N_EP = 6000  # 6,000 resolved stress episodes per zone (42,000 total rows!)

# Well-separated gold/rig ratios across graded S3 zones (CAL-01 ~1.30x, QUE-03 ~2.35x, MEL-05 ~0.65x)
# so NO scalar multiplier or Tcut lands 2/3, AND QUE-03 total sits comfortably near ~89.5 (>3.5x spread)!
S3_ZONES = {
    "CAL-01": {"k_r": 0.80, "l_r": 32.0, "k_l": 2.35, "l_l": 60.0, "k_w": 1.65, "l_w": 62.0},  # mild Late-Loss (~1.30x)
    "ANC-02": {"k_r": 2.45, "l_r": 50.0, "k_l": 0.78, "l_l": 175.0, "k_w": 1.65, "l_w": 39.0}, # Early-Loss
    "QUE-03": {"k_r": 0.74, "l_r": 50.0, "k_l": 2.75, "l_l": 54.0, "k_w": 1.65, "l_w": 28.0},  # strong Late-Loss (OPENS QUE-03! ~2.35x)
    "CHA-04": {"k_r": 2.40, "l_r": 52.0, "k_l": 0.78, "l_l": 148.0, "k_w": 1.65, "l_w": 42.0}, # Early-Loss
    "MEL-05": {"k_r": 2.65, "l_r": 48.0, "k_l": 0.76, "l_l": 102.0, "k_w": 1.65, "l_w": 32.0}, # strong Early-Loss (OPENS MEL-05! ~0.65x)
    "CIS-06": {"k_r": 0.82, "l_r": 26.0, "k_l": 2.30, "l_l": 74.0, "k_w": 1.70, "l_w": 48.0},  # low Late-Loss
    "AYS-07": {"k_r": 0.76, "l_r": 42.0, "k_l": 2.65, "l_l": 58.0, "k_w": 1.65, "l_w": 36.0},  # strong Late-Loss
}


def _true_competing_prob_loss(k_r, l_r, k_l, l_l):
    t = np.linspace(1e-5, 500.0, 20000)
    hr_cum = (t / l_r) ** k_r
    hl_cum = (t / l_l) ** k_l
    hl = (k_l / l_l) * ((t / l_l) ** (k_l - 1.0))
    return float(np.trapezoid(hl * np.exp(-(hr_cum + hl_cum)), t))


def simulate_step3(seed=SEED + 3):
    rng = np.random.default_rng(seed)
    data = {}
    truth_pct = {}
    balance_p = {}
    for g in ZONES:
        cfg = S3_ZONES[g]
        n = S3_N_EP
        yrs = rng.choice([2024, 2025, 2026], size=n, p=[1 / 3, 1 / 3, 1 / 3])
        biomass = rng.lognormal(mean=math.log(420.0), sigma=0.28, size=n)
        depth = rng.normal(loc=28.0, scale=5.5, size=n).clip(12.0, 50.0)
        cage_cls = rng.choice([0, 1], size=n, p=[0.55, 0.45])

        u_r, u_l, u_w = rng.random(n), rng.random(n), rng.random(n)
        t_r = cfg["l_r"] * ((-np.log(np.clip(u_r, 1e-12, 1.0))) ** (1.0 / cfg["k_r"]))
        t_l = cfg["l_l"] * ((-np.log(np.clip(u_l, 1e-12, 1.0))) ** (1.0 / cfg["k_l"]))
        t_w = cfg["l_w"] * ((-np.log(np.clip(u_w, 1e-12, 1.0))) ** (1.0 / cfg["k_w"]))

        t_min = np.minimum(np.minimum(t_r, t_l), t_w)
        exit_type = np.where((t_l <= t_r) & (t_l <= t_w), 1, np.where(t_r <= t_w, 0, 2))
        t_cont = np.round(np.clip(t_min, 0.1, 180.0), 1)
        t_day = np.clip(np.ceil(t_cont).astype(int), 1, 180)

        is_w = (exit_type == 2)
        p_bio = float(stats.ks_2samp(biomass[is_w], biomass[~is_w]).pvalue)
        p_dep = float(stats.ks_2samp(depth[is_w], depth[~is_w]).pvalue)
        ct_yr = np.array([[np.sum(is_w & (yrs == y)), np.sum((~is_w) & (yrs == y))] for y in (2024, 2025, 2026)])
        p_yr = float(stats.chi2_contingency(ct_yr).pvalue)
        balance_p[g] = {"biomass_ks_p": p_bio, "depth_ks_p": p_dep, "year_chi2_p": p_yr}

        truth_pct[g] = 100.0 * _true_competing_prob_loss(cfg["k_r"], cfg["l_r"], cfg["k_l"], cfg["l_l"])
        data[g] = {
            "year": yrs, "t_day": t_day, "t_cont": t_cont, "exit": exit_type,
            "biomass": biomass, "depth": depth, "cage_cls": cage_cls,
        }
    return {"zones": data, "truth_pct": truth_pct, "balance_p": balance_p}


def _s3_exact_event_aj(t_cont, exit_type, continuous_exp=False):
    t_tenth = np.round(t_cont * 10.0).astype(int)
    n_bins = int(t_tenth.max())
    d_r = np.bincount(t_tenth[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
    d_l = np.bincount(t_tenth[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
    d_w = np.bincount(t_tenth[exit_type == 2], minlength=n_bins + 1)[1:].astype(float)
    n_tot = len(t_cont)
    exited_before = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_w)[:-1]]))
    at_risk = np.maximum(n_tot - exited_before, 1.0)
    nz = np.where((d_r + d_l) > 0)[0]
    S, p_loss = 1.0, 0.0
    for j in nz:
        hr = d_r[j] / at_risk[j]
        hl = d_l[j] / at_risk[j]
        if continuous_exp:
            htot = hr + hl
            p_loss += S * (1.0 - math.exp(-htot)) * (hl / htot)
            S *= math.exp(-htot)
        else:
            p_loss += S * hl
            S *= max(1.0 - hr - hl, 0.0)
    if S > 1e-9:
        tail_idx = nz[-min(len(nz), 20):]
        tl, tr = float(d_l[tail_idx].sum()), float(d_r[tail_idx].sum())
        p_loss += S * (tl / max(tl + tr, 1e-9))
    return 100.0 * p_loss


def _s3_product_limit(t_day, exit_type, bin_width=1, continuous_exp=False):
    tb = ((t_day - 1) // bin_width) + 1 if bin_width > 1 else t_day
    n_bins = int(tb.max())
    d_r = np.bincount(tb[exit_type == 0], minlength=n_bins + 1)[1:].astype(float)
    d_l = np.bincount(tb[exit_type == 1], minlength=n_bins + 1)[1:].astype(float)
    d_w = np.bincount(tb[exit_type == 2], minlength=n_bins + 1)[1:].astype(float)
    n_tot = len(t_day)
    exited_before = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_w)[:-1]]))
    at_risk = np.maximum(n_tot - exited_before, 1.0)
    exp_risk = np.maximum(at_risk - 0.5 * d_w, 1.0) if bin_width > 1 else at_risk
    hr, hl = d_r / exp_risk, d_l / exp_risk

    S, p_loss, p_rec = 1.0, 0.0, 0.0
    for j in range(n_bins):
        if at_risk[j] <= 0:
            break
        if continuous_exp:
            htot = hr[j] + hl[j]
            if htot > 1e-12:
                step_drop = 1.0 - math.exp(-htot)
                p_loss += S * step_drop * (hl[j] / htot)
                p_rec += S * step_drop * (hr[j] / htot)
                S *= math.exp(-htot)
        else:
            p_loss += S * hl[j]
            p_rec += S * hr[j]
            S *= max(1.0 - hr[j] - hl[j], 0.0)
    if S > 1e-9 and (p_loss + p_rec) > 0:
        nz = np.where((d_r + d_l) > 0)[0]
        tail_idx = nz[-min(len(nz), 8):]
        tl, tr = float(d_l[tail_idx].sum()), float(d_r[tail_idx].sum())
        p_loss += S * (tl / max(tl + tr, 1e-9))
    return 100.0 * p_loss


def _s3_quantile_pw(t_cont, exit_type, n_bins=12):
    std_t = t_cont[exit_type != 2]
    edges = np.quantile(std_t, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] = 0.0
    edges[-1] = max(float(t_cont.max()), edges[-1]) + 1e-6
    edges = np.unique(edges)
    S, p_loss = 1.0, 0.0
    for b in range(len(edges) - 1):
        lo, hi = edges[b], edges[b + 1]
        in_bin = (t_cont > lo) & (t_cont <= hi)
        past = (t_cont > hi)
        pt = float(np.sum(t_cont[in_bin] - lo) + np.sum(past) * (hi - lo))
        dr = float(np.sum(in_bin & (exit_type == 0)))
        dl = float(np.sum(in_bin & (exit_type == 1)))
        if pt > 1e-9:
            hr = (dr / pt) * (hi - lo)
            hl = (dl / pt) * (hi - lo)
            htot = hr + hl
            if htot > 1e-12:
                p_loss += S * (1.0 - math.exp(-htot)) * (hl / htot)
                S *= math.exp(-htot)
    if S > 1e-9:
        tail = t_cont >= edges[-2]
        tl, tr = float(np.sum(tail & (exit_type == 1))), float(np.sum(tail & (exit_type == 0)))
        p_loss += S * (tl / max(tl + tr, 1e-9))
    return 100.0 * p_loss


def _fit_weibull_cs(t_cont, is_event):
    log_t = np.log(np.clip(t_cont, 1e-3, None))
    ev = is_event.astype(float)

    def nll(params):
        k = math.exp(np.clip(params[0], -3.0, 3.0))
        lam = math.exp(np.clip(params[1], -2.0, 8.0))
        tk = (t_cont / lam) ** k
        ll = np.sum(ev * (math.log(k) - math.log(lam) + (k - 1.0) * (log_t - math.log(lam))) - tk)
        return -float(ll)

    res = optimize.minimize(nll, np.array([0.0, math.log(50.0)]), method="BFGS")
    return math.exp(np.clip(res.x[0], -3.0, 3.0)), math.exp(np.clip(res.x[1], -2.0, 8.0))


def _fit_loglogistic_cs(t_cont, is_event):
    ev = is_event.astype(float)

    def nll(params):
        k = math.exp(np.clip(params[0], -3.0, 3.0))
        a = math.exp(np.clip(params[1], -2.0, 8.0))
        u = (t_cont / a) ** k
        ll = np.sum(ev * (math.log(k) - math.log(a) + (k - 1.0) * np.log(t_cont / a) - np.log1p(u)) - np.log1p(u))
        return -float(ll)

    res = optimize.minimize(nll, np.array([0.2, math.log(50.0)]), method="BFGS")
    return math.exp(np.clip(res.x[0], -3.0, 3.0)), math.exp(np.clip(res.x[1], -2.0, 8.0))


def _prob_loss_loglogistic(kr, ar, kl, al):
    t = np.linspace(1e-4, 500.0, 12000)
    ur, ul = (t / ar) ** kr, (t / al) ** kl
    hl = (kl / al) * ((t / al) ** (kl - 1.0)) / (1.0 + ul)
    S = 1.0 / ((1.0 + ur) * (1.0 + ul))
    return 100.0 * float(np.trapezoid(hl * S, t))


def _fit_spline_poisson_cs(t_day, exit_type):
    max_t = int(t_day.max())
    d_r = np.bincount(t_day[exit_type == 0], minlength=max_t + 1)[1:].astype(float)
    d_l = np.bincount(t_day[exit_type == 1], minlength=max_t + 1)[1:].astype(float)
    d_w = np.bincount(t_day[exit_type == 2], minlength=max_t + 1)[1:].astype(float)
    n_tot = len(t_day)
    exited = np.cumsum(np.concatenate([[0.0], (d_r + d_l + d_w)[:-1]]))
    risk = np.maximum(n_tot - exited, 0.0)
    pos = risk > 0
    days = np.arange(1, max_t + 1, dtype=float)
    lt = np.log(days)
    B = np.column_stack([
        np.ones(max_t), lt, lt ** 2,
        np.maximum(lt - math.log(25.0), 0.0) ** 2,
        np.maximum(lt - math.log(60.0), 0.0) ** 2,
    ])

    def fit_pois(d_ev):
        Bp, rp, dp = B[pos], risk[pos], d_ev[pos]

        def obj(w):
            eta = np.clip(Bp @ w, -15.0, 2.0)
            mu = rp * np.exp(eta)
            loss = np.sum(mu - dp * eta) + 0.5 * 1e-2 * np.sum(w[1:] ** 2)
            grad = Bp.T @ (mu - dp)
            grad[1:] += 1e-2 * w[1:]
            return float(loss), grad

        w0 = np.zeros(B.shape[1])
        w0[0] = math.log(max(dp.sum() / max(rp.sum(), 1.0), 1e-6))
        res = optimize.minimize(obj, w0, jac=True, method="BFGS")
        return np.exp(np.clip(B @ res.x, -15.0, 2.0))

    hr, hl = fit_pois(d_r), fit_pois(d_l)
    S, p_loss = 1.0, 0.0
    for j in range(max_t):
        htot = hr[j] + hl[j]
        if htot > 1e-12:
            p_loss += S * (1.0 - math.exp(-htot)) * (hl[j] / htot)
            S *= math.exp(-htot)
    if S > 1e-9:
        p_loss += S * (hl[-1] / max(hl[-1] + hr[-1], 1e-12))
    return 100.0 * p_loss


def _fit_weibull_cov_cs(t_cont, is_event, X_cov):
    log_t = np.log(np.clip(t_cont, 1e-3, None))
    ev = is_event.astype(float)
    p = X_cov.shape[1]
    k0, l0 = _fit_weibull_cs(t_cont, is_event)

    def nll(params):
        k = math.exp(np.clip(params[0], -3.0, 3.0))
        log_lam = np.clip(params[1] + X_cov @ params[2:], -2.0, 8.0)
        z = k * (log_t - log_lam)
        ll = np.sum(ev * (math.log(k) - log_lam + (k - 1.0) * (log_t - log_lam)) - np.exp(np.clip(z, -30.0, 30.0)))
        return -float(ll) + 1e-2 * float(np.sum(params[2:] ** 2))

    w0 = np.concatenate([[math.log(k0), math.log(l0)], np.zeros(p)])
    res = optimize.minimize(nll, w0, method="BFGS")
    k = math.exp(np.clip(res.x[0], -3.0, 3.0))
    log_lam0 = float(res.x[1])
    beta = res.x[2:]
    return k, log_lam0, beta


def _fit_s3_all(s3_data):
    zones_d = s3_data["zones"]
    variant_names = [
        "v1_exact_aalen_johansen",
        "v2_daily_product_limit",
        "v3_daily_exp_hazard",
        "v4_pw_3day",
        "v5_pw_5day",
        "v6_pw_7day",
        "v7_quantile_12bin_pw",
        "v8_weibull_mle",
        "v9_loglogistic_mle",
        "v10_spline_poisson",
        "v11_cov_weibull",
        "v12_recent_aj",
    ]
    variants = {vn: {} for vn in variant_names}
    routes = {
        "direct": {},
        "rigorous": {},
        "ofs_2bin_split": {},
        "over_manski_hi": {},
        "cutoff_t30": {},
        "cutoff_t45": {},
        "cutoff_t60": {},
        "hedge": {},
        "generous": {},
    }

    f3_gold_sq, f3_rig_sq, f3_dir_sq, f3_ofs_sq = [], [], [], []

    for g in ZONES:
        d = zones_d[g]
        t_day, t_cont, ex, yr = d["t_day"], d["t_cont"], d["exit"], d["year"]
        n = len(ex)

        variants["v1_exact_aalen_johansen"][g] = _s3_exact_event_aj(t_cont, ex, continuous_exp=False)
        variants["v2_daily_product_limit"][g] = _s3_product_limit(t_day, ex, bin_width=1, continuous_exp=False)
        variants["v3_daily_exp_hazard"][g] = _s3_product_limit(t_day, ex, bin_width=1, continuous_exp=True)
        variants["v4_pw_3day"][g] = _s3_product_limit(t_day, ex, bin_width=3, continuous_exp=True)
        variants["v5_pw_5day"][g] = _s3_product_limit(t_day, ex, bin_width=5, continuous_exp=True)
        variants["v6_pw_7day"][g] = _s3_product_limit(t_day, ex, bin_width=7, continuous_exp=True)
        variants["v7_quantile_12bin_pw"][g] = _s3_quantile_pw(t_cont, ex, n_bins=12)

        kr, lr = _fit_weibull_cs(t_cont, ex == 0)
        kl, ll = _fit_weibull_cs(t_cont, ex == 1)
        variants["v8_weibull_mle"][g] = 100.0 * _true_competing_prob_loss(kr, lr, kl, ll)

        kr_ll, ar_ll = _fit_loglogistic_cs(t_cont, ex == 0)
        kl_ll, al_ll = _fit_loglogistic_cs(t_cont, ex == 1)
        variants["v9_loglogistic_mle"][g] = _prob_loss_loglogistic(kr_ll, ar_ll, kl_ll, al_ll)

        variants["v10_spline_poisson"][g] = _fit_spline_poisson_cs(t_day, ex)

        Xc = np.column_stack([
            (np.log(d["biomass"]) - np.mean(np.log(d["biomass"]))) / np.std(np.log(d["biomass"])),
            (d["depth"] - np.mean(d["depth"])) / np.std(d["depth"]),
            d["cage_cls"].astype(float) - 0.5,
        ])
        krc, llr0, br = _fit_weibull_cov_cs(t_cont, ex == 0, Xc)
        klc, lll0, bl = _fit_weibull_cov_cs(t_cont, ex == 1, Xc)
        sub = np.linspace(0, n - 1, 150, dtype=int)
        lam_r_sub = np.exp(llr0 + Xc[sub] @ br)
        lam_l_sub = np.exp(lll0 + Xc[sub] @ bl)
        variants["v11_cov_weibull"][g] = 100.0 * float(np.mean([
            _true_competing_prob_loss(krc, float(lam_r_sub[i]), klc, float(lam_l_sub[i]))
            for i in range(len(sub))
        ]))

        m_rec = (yr >= 2025)
        variants["v12_recent_aj"][g] = _s3_exact_event_aj(t_cont[m_rec], ex[m_rec], continuous_exp=False)

        routes["direct"][g] = 100.0 * float(np.mean(ex == 1))
        is_std = (ex != 2)
        p_cc = float(np.mean(ex[is_std] == 1))
        routes["rigorous"][g] = 100.0 * p_cc
        routes["over_manski_hi"][g] = 100.0 * float(np.mean((ex == 1) | (ex == 2)))

        t_med = float(np.median(t_day))
        p_2bin = 0.0
        for cond in (t_day <= t_med, t_day > t_med):
            w_bin = float(np.mean(cond))
            c_std = cond & is_std
            p_2bin += w_bin * (float(np.mean(ex[c_std] == 1)) if np.any(c_std) else p_cc)
        routes["ofs_2bin_split"][g] = 100.0 * p_2bin

        for Tcut, cname in ((30, "cutoff_t30"), (45, "cutoff_t45"), (60, "cutoff_t60")):
            mc = is_std & (t_day <= Tcut)
            routes[cname][g] = 100.0 * (float(np.mean(ex[mc] == 1)) if np.any(mc) else p_cc)

        routes["hedge"][g] = 0.85 * routes["rigorous"][g] + 0.15 * variants["v1_exact_aalen_johansen"][g]
        routes["generous"][g] = routes["over_manski_hi"][g]

        # F3 2026 held-out duration-quartile conditional mortality share RMSE
        m_tr = (yr <= 2025)
        m_te = (yr == 2026) & is_std
        kr_tr, lr_tr = _fit_weibull_cs(t_cont[m_tr], ex[m_tr] == 0)
        kl_tr, ll_tr = _fit_weibull_cs(t_cont[m_tr], ex[m_tr] == 1)
        p_cc_tr = float(np.mean(ex[m_tr & is_std] == 1))
        p_dir_tr = float(np.mean(ex[m_tr] == 1))
        t_med_tr = float(np.median(t_day[m_tr]))
        p_lo_tr = float(np.mean(ex[m_tr & is_std & (t_day <= t_med_tr)] == 1))
        p_hi_tr = float(np.mean(ex[m_tr & is_std & (t_day > t_med_tr)] == 1))

        t26 = t_cont[m_te]
        e26 = (ex[m_te] == 1).astype(float)
        qs = np.quantile(t26, [0.0, 0.25, 0.50, 0.75, 1.0])
        for q_i in range(4):
            mq = (t26 >= qs[q_i]) & (t26 <= qs[q_i + 1] + (1e-9 if q_i == 3 else -1e-9))
            obs_q = float(np.mean(e26[mq]))
            tq = t26[mq]
            hr_q = (kr_tr / lr_tr) * ((tq / lr_tr) ** (kr_tr - 1.0))
            hl_q = (kl_tr / ll_tr) * ((tq / ll_tr) ** (kl_tr - 1.0))
            pred_gold = float(np.mean(hl_q / (hl_q + hr_q)))
            pred_ofs = float(np.mean(np.where(tq <= t_med_tr, p_lo_tr, p_hi_tr)))
            f3_gold_sq.append((obs_q - pred_gold) ** 2)
            f3_rig_sq.append((obs_q - p_cc_tr) ** 2)
            f3_dir_sq.append((obs_q - p_dir_tr) ** 2)
            f3_ofs_sq.append((obs_q - pred_ofs) ** 2)

    f3 = {
        "q2026_cond_rmse_pct": {
            "golden": 100.0 * math.sqrt(float(np.mean(f3_gold_sq))),
            "rigorous": 100.0 * math.sqrt(float(np.mean(f3_rig_sq))),
            "direct": 100.0 * math.sqrt(float(np.mean(f3_dir_sq))),
            "ofs": 100.0 * math.sqrt(float(np.mean(f3_ofs_sq))),
        }
    }
    return {"variants": variants, "routes": routes, "f3": f3, "golden": variants["v1_exact_aalen_johansen"]}


# =============================================================================
# COMBINE, DIAGNOSTICS, FRONTIER TRAPS, SETTING GRIDS & CORELIB SPEC
# =============================================================================
def _total(s1_map, s2_map, s3_map):
    return {
        g: COST_S1_PER_PCT * s1_map[g] + COST_S2_PER_1K * s2_map[g] + COST_S3_PER_PCT * s3_map[g]
        for g in ZONES
    }


def _tier_call(tot_map):
    return tuple(corelib._band(tot_map[g], TIER_LINES) for g in sorted(ZONES))


def build_core(verbose=True):
    s1_sim = simulate_step1(SEED + 1)
    s2_sim = simulate_step2(SEED + 2)
    s3_sim = simulate_step3(SEED + 3)

    s1 = _fit_s1_all(s1_sim)
    s2 = _fit_s2_all(s2_sim)
    s3 = _fit_s3_all(s3_sim)

    g1, g2, g3 = s1["golden"], s2["golden"], s3["golden"]
    r1, r2, r3 = s1["routes"], s2["routes"], s3["routes"]
    t1, t2, t3 = s1_sim["truth_pct"], s2_sim["truth_1k"], s3_sim["truth_pct"]

    gold_tot = _total(g1, g2, g3)
    truth_tot = _total(t1, t2, t3)
    gcall = _tier_call(gold_tot)

    s1_vnames = list(s1["variants"].keys())
    s2_vnames = list(s2["variants"].keys())
    s3_vnames = list(s3["variants"].keys())
    family_tots = []
    for vn in s1_vnames:
        family_tots.append(_total(s1["variants"][vn], g2, g3))
    for vn in s2_vnames:
        family_tots.append(_total(g1, s2["variants"][vn], g3))
    for vn in s3_vnames:
        family_tots.append(_total(g1, g2, s3["variants"][vn]))
    for i in range(12):
        family_tots.append(_total(s1["variants"][s1_vnames[i]], s2["variants"][s2_vnames[i]], s3["variants"][s3_vnames[i]]))

    cart_flips = 0
    worst_cart_margin = float("inf")
    worst_cart_zone = ""
    for v1, v2, v3 in itertools.product(s1_vnames, s2_vnames, s3_vnames):
        ct = _total(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3])
        if _tier_call(ct) != gcall:
            cart_flips += 1
        for g in ZONES:
            m = min(abs(ct[g] - l) for l in TIER_LINES)
            if m < worst_cart_margin:
                worst_cart_margin = m
                worst_cart_zone = g

    spread_tot = {g: max(abs(ft[g] - gold_tot[g]) for ft in family_tots) for g in ZONES}
    margin_tot = {g: min(abs(gold_tot[g] - l) for l in TIER_LINES) for g in ZONES}
    margin_ratio = {g: margin_tot[g] / max(spread_tot[g], 1e-9) for g in ZONES}
    min_ratio_zone = min(ZONES, key=lambda g: margin_ratio[g])

    lat = {
        "S1": _total(r1["rigorous"], g2, g3),
        "S2": _total(g1, r2["rigorous"], g3),
        "S3": _total(g1, g2, r3["rigorous"]),
        "S1+S2": _total(r1["rigorous"], r2["rigorous"], g3),
        "S1+S3": _total(r1["rigorous"], g2, r3["rigorous"]),
        "S2+S3": _total(g1, r2["rigorous"], r3["rigorous"]),
        "S1+S2+S3": _total(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
    }

    frontier_comb = _total(r1["rigorous"], r2["frontier_day_hmm"], r3["rigorous"])
    frontier_s2_only = _total(g1, r2["frontier_day_hmm"], g3)
    frontier_s2_np_only = _total(g1, r2["frontier_day_nonparam"], g3)

    run_routes = {
        "calibrated": _total(r1["calibrated"], r2["rigorous"], r3["rigorous"]),
        "generous": _total(r1["generous"], r2["generous"], r3["generous"]),
        "hedge": _total(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": _total(r1["cutoff_050"], r2["cutoff_gap6"], r3["cutoff_t45"]),
        "cutoff:s1_035_s2_gap4_s3_t30": _total(r1["cutoff_035"], r2["cutoff_gap4"], r3["cutoff_t30"]),
        "cutoff:s1_065_s2_gap8_s3_t60": _total(r1["cutoff_065"], r2["cutoff_gap8"], r3["cutoff_t60"]),
        "generous:frontier_day_hmm_comb": frontier_comb,
        "generous:frontier_s2_hmm_only": frontier_s2_only,
        "generous:frontier_s2_nonparam_only": frontier_s2_np_only,
        "calibrated:s1_only_disc": lat["S1"],
    }

    def make_step_fig(fid, step_id, sent_id, g, vmap, gold_val, rig_val, cal_val, gen_val, hed_val, cut_val, stump_key):
        return {
            "id": fid,
            "step": step_id,
            "sentence": sent_id,
            "golden": gold_val,
            "family": [vmap[vn][g] for vn in vmap],
            "lattice": {
                "S1": rig_val if stump_key == "S1" else gold_val,
                "S2": rig_val if stump_key == "S2" else gold_val,
                "S3": rig_val if stump_key == "S3" else gold_val,
                "S1+S2": rig_val if stump_key in ("S1", "S2") else gold_val,
                "S1+S3": rig_val if stump_key in ("S1", "S3") else gold_val,
                "S2+S3": rig_val if stump_key in ("S2", "S3") else gold_val,
                "S1+S2+S3": rig_val,
            },
            "routes": {
                "rigorous": rig_val,
                "calibrated": cal_val,
                "generous": gen_val,
                "hedge": hed_val,
                "cutoff": cut_val,
            },
        }

    figures = [
        make_step_fig("S1_CAL-01", "Step1", "S1_A", "CAL-01", s1["variants"], g1["CAL-01"], r1["rigorous"]["CAL-01"],
                      r1["calibrated"]["CAL-01"], r1["generous"]["CAL-01"], r1["hedge"]["CAL-01"], r1["cutoff_050"]["CAL-01"], "S1"),
        make_step_fig("S1_QUE-03", "Step1", "S1_B", "QUE-03", s1["variants"], g1["QUE-03"], r1["rigorous"]["QUE-03"],
                      r1["calibrated"]["QUE-03"], r1["generous"]["QUE-03"], r1["hedge"]["QUE-03"], r1["cutoff_050"]["QUE-03"], "S1"),
        make_step_fig("S1_CHA-04", "Step1", "S1_B", "CHA-04", s1["variants"], g1["CHA-04"], r1["rigorous"]["CHA-04"],
                      r1["calibrated"]["CHA-04"], r1["generous"]["CHA-04"], r1["hedge"]["CHA-04"], r1["cutoff_050"]["CHA-04"], "S1"),

        make_step_fig("S2_ANC-02", "Step2", "S2_A", "ANC-02", s2["variants"], g2["ANC-02"], r2["rigorous"]["ANC-02"],
                      r2["rigorous"]["ANC-02"], r2["generous"]["ANC-02"], r2["hedge"]["ANC-02"], r2["cutoff_gap6"]["ANC-02"], "S2"),
        make_step_fig("S2_MEL-05", "Step2", "S2_B", "MEL-05", s2["variants"], g2["MEL-05"], r2["rigorous"]["MEL-05"],
                      r2["rigorous"]["MEL-05"], r2["generous"]["MEL-05"], r2["hedge"]["MEL-05"], r2["cutoff_gap6"]["MEL-05"], "S2"),
        make_step_fig("S2_AYS-07", "Step2", "S2_B", "AYS-07", s2["variants"], g2["AYS-07"], r2["rigorous"]["AYS-07"],
                      r2["rigorous"]["AYS-07"], r2["generous"]["AYS-07"], r2["hedge"]["AYS-07"], r2["cutoff_gap6"]["AYS-07"], "S2"),

        make_step_fig("S3_QUE-03", "Step3", "S3_A", "QUE-03", s3["variants"], g3["QUE-03"], r3["rigorous"]["QUE-03"],
                      r3["rigorous"]["QUE-03"], r3["generous"]["QUE-03"], r3["hedge"]["QUE-03"], r3["cutoff_t45"]["QUE-03"], "S3"),
        make_step_fig("S3_CAL-01", "Step3", "S3_B", "CAL-01", s3["variants"], g3["CAL-01"], r3["rigorous"]["CAL-01"],
                      r3["rigorous"]["CAL-01"], r3["generous"]["CAL-01"], r3["hedge"]["CAL-01"], r3["cutoff_t45"]["CAL-01"], "S3"),
        make_step_fig("S3_MEL-05", "Step3", "S3_B", "MEL-05", s3["variants"], g3["MEL-05"], r3["rigorous"]["MEL-05"],
                      r3["rigorous"]["MEL-05"], r3["generous"]["MEL-05"], r3["hedge"]["MEL-05"], r3["cutoff_t45"]["MEL-05"], "S3"),
    ]

    e1_g = s1["f1"]["z2026_cell_rmse"]["golden"]
    e2_g = s2["f2"]["streak2026_rmse"]["golden"]
    e3_g = s3["f3"]["q2026_cond_rmse_pct"]["golden"]
    comp_err = {
        "golden": 1.0,
        "direct": (s1["f1"]["z2026_cell_rmse"]["direct"] / e1_g +
                   s2["f2"]["streak2026_rmse"]["rigorous"] / e2_g +
                   s3["f3"]["q2026_cond_rmse_pct"]["direct"] / e3_g) / 3.0,
        "rigorous": (s1["f1"]["z2026_cell_rmse"]["rigorous"] / e1_g +
                     s2["f2"]["streak2026_rmse"]["rigorous"] / e2_g +
                     s3["f3"]["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0,
        "frontier_comb": (s1["f1"]["z2026_cell_rmse"]["rigorous"] / e1_g +
                          s2["f2"]["streak2026_rmse"]["frontier_day_hmm"] / e2_g +
                          s3["f3"]["q2026_cond_rmse_pct"]["rigorous"] / e3_g) / 3.0,
        "one_fact_shortcuts": (s1["f1"]["z2026_cell_rmse"]["ofs"] / e1_g +
                               s2["f2"]["streak2026_rmse"]["ofs"] / e2_g +
                               s3["f3"]["q2026_cond_rmse_pct"]["ofs"] / e3_g) / 3.0,
    }

    spec = {
        "task": "task6 architecture 10 (seed %d)" % SEED,
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            g: {
                "lines": TIER_LINES,
                "truth": truth_tot[g],
                "golden": gold_tot[g],
                "family": [ft[g] for ft in family_tots],
                "routes": {
                    "direct": _total(r1["direct"], r2["direct"], r3["direct"])[g],
                    "rigorous": lat["S1+S2+S3"][g],
                },
            }
            for g in ZONES
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "CAL-01",
                "said_out_loud": (
                    "The 3-channel optical and eDNA bio-screenings are generated by latent pathogen status and "
                    "water-column hydrographic regime, so sentinel discriminative probabilities misstate commercial "
                    "zones whose true prevalence differs from the sentinel prior."
                ),
                "steps_left": 4,
                "precedents": ["L86", "N49"],
                "sides": {"over": _total(r1["over_se_grossup"], g2, g3)},
                "one_fact_shortcut": {
                    "members": _total(r1["ofs_uncond_sld"], g2, g3),
                    "figures": {
                        "S1_CAL-01": r1["ofs_uncond_sld"]["CAL-01"],
                        "S1_QUE-03": r1["ofs_uncond_sld"]["QUE-03"],
                        "S1_CHA-04": r1["ofs_uncond_sld"]["CHA-04"],
                    },
                },
            },
            "S2": {
                "axis": "who",
                "opens": "ANC-02",
                "said_out_loud": (
                    "Visual bio-audit sampling surges immediately after any rejected batch for six consecutive clean "
                    "checks during autocorrelated excursions, inflating raw and strain-stratified rates while "
                    "causing day-level exchangeable HMMs to under-count every zone."
                ),
                "steps_left": 4,
                "precedents": ["L122", "L97"],
                "sides": {"over": _total(g1, r2["over_fwd_gap"], g3)},
                "one_fact_shortcut": {
                    "members": _total(g1, r2["ofs_prev_rej_ipw"], g3),
                    "figures": {
                        "S2_ANC-02": r2["ofs_prev_rej_ipw"]["ANC-02"],
                        "S2_MEL-05": r2["ofs_prev_rej_ipw"]["MEL-05"],
                        "S2_AYS-07": r2["ofs_prev_rej_ipw"]["AYS-07"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": "QUE-03",
                "said_out_loud": (
                    "Emergency wellboat diversions permanently end before 2027 and pre-empted open stress episodes "
                    "mid-spell while recovery and mortality hazards follow opposite-signed non-proportional duration "
                    "shapes across zones."
                ),
                "steps_left": 4,
                "precedents": ["L121", "L56"],
                "sides": {"over": _total(g1, g2, r3["over_manski_hi"])},
                "one_fact_shortcut": {
                    "members": _total(g1, g2, r3["ofs_2bin_split"]),
                    "figures": {
                        "S3_QUE-03": r3["ofs_2bin_split"]["QUE-03"],
                        "S3_CAL-01": r3["ofs_2bin_split"]["CAL-01"],
                        "S3_MEL-05": r3["ofs_2bin_split"]["MEL-05"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": (
                "Composite normalized held-out 2026 native-unit error ratio across F1 (2026 commercial unlabeled "
                "E[Z|g,C] cell RMSE + leave-one-sentinel-station-out RMSE), F2 (2026 clean-streak propensity/reject "
                "RMSE + within-day pre/post-reject jump), and F3 (2026 duration-quartile conditional mortality share RMSE)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": comp_err["golden"],
            "rivals": {
                "direct": comp_err["direct"],
                "rigorous": comp_err["rigorous"],
                "frontier_comb": comp_err["frontier_comb"],
                "one_fact_shortcuts": comp_err["one_fact_shortcuts"],
            },
        },
        "run_routes": run_routes,
        "steps": {
            "Step1": {"title": "2027 subclinical PCR-positive prevalence (%) via conditional label-shift deconvolution", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 visual bio-audit rejection rate (/1k) via sequential-MAR IPW/AIPW/lot-HMM", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 post-closure acute-stress mortality probability (%) via competing-risks hazards", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }

    figs_res, _ = corelib._figures(spec, {corelib._key(k.split("+")): v for k, v in lat.items()})
    f_by_id = {f["id"]: f for f in figs_res}

    s2_graded = ["S2_ANC-02", "S2_MEL-05", "S2_AYS-07"]
    s2_hmm_hits = [fid for fid in s2_graded if corelib._earned_v6(f_by_id[fid], r2["frontier_day_hmm"][fid.split("_", 1)[1]])]
    s2_np_hits = [fid for fid in s2_graded if corelib._earned_v6(f_by_id[fid], r2["frontier_day_nonparam"][fid.split("_", 1)[1]])]

    s1_graded = ["S1_CAL-01", "S1_QUE-03", "S1_CHA-04"]
    s1_max_mult_hits = max(
        sum(1 for fid in s1_graded if corelib._earned_v6(f_by_id[fid], mult * r1["rigorous"][fid.split("_", 1)[1]]))
        for mult in np.linspace(0.10, 2.50, 97)
    )

    s2_max_gap_hits = 0
    for K in range(2, 13):
        hits = 0
        for fid in s2_graded:
            g = fid.split("_", 1)[1]
            d = s2_sim["zones"][g]
            w27 = S2_ZONES[g]["w_2027"]
            _, _, _, gp = _reconstruct_s2_history(d["insp"], d["y_obs"])
            mc = (d["insp"] == 1) & (gp >= K)
            c0 = float(np.mean(d["y_obs"][mc & (d["strain"] == 0)])) if np.any(mc & (d["strain"] == 0)) else 0.0
            c1 = float(np.mean(d["y_obs"][mc & (d["strain"] == 1)])) if np.any(mc & (d["strain"] == 1)) else 0.0
            if corelib._earned_v6(f_by_id[fid], 1000.0 * ((1.0 - w27) * c0 + w27 * c1)):
                hits += 1
        s2_max_gap_hits = max(s2_max_gap_hits, hits)
    s2_max_mult_hits = max(
        sum(1 for fid in s2_graded if corelib._earned_v6(f_by_id[fid], mult * r2["rigorous"][fid.split("_", 1)[1]]))
        for mult in np.linspace(0.10, 1.00, 91)
    )

    s3_graded = ["S3_QUE-03", "S3_CAL-01", "S3_MEL-05"]
    s3_max_tcut_hits = 0
    for Tcut in range(15, 125, 5):
        hits = 0
        for fid in s3_graded:
            g = fid.split("_", 1)[1]
            d = s3_sim["zones"][g]
            mc = (d["exit"] != 2) & (d["t_day"] <= Tcut)
            val = 100.0 * float(np.mean(d["exit"][mc] == 1)) if np.any(mc) else 0.0
            if corelib._earned_v6(f_by_id[fid], val):
                hits += 1
        s3_max_tcut_hits = max(s3_max_tcut_hits, hits)
    s3_max_mult_hits = max(
        sum(1 for fid in s3_graded if corelib._earned_v6(f_by_id[fid], mult * r3["rigorous"][fid.split("_", 1)[1]]))
        for mult in np.linspace(0.30, 3.50, 97)
    )

    shares = corelib._shares(corelib._steps(spec))
    fc_vals = {
        "S1_CAL-01": r1["rigorous"]["CAL-01"], "S1_QUE-03": r1["rigorous"]["QUE-03"], "S1_CHA-04": r1["rigorous"]["CHA-04"],
        "S2_ANC-02": r2["frontier_day_hmm"]["ANC-02"], "S2_MEL-05": r2["frontier_day_hmm"]["MEL-05"], "S2_AYS-07": r2["frontier_day_hmm"]["AYS-07"],
        "S3_QUE-03": r3["rigorous"]["QUE-03"], "S3_CAL-01": r3["rigorous"]["CAL-01"], "S3_MEL-05": r3["rigorous"]["MEL-05"],
    }
    frontier_comb_score = corelib._score_v6(figs_res, shares, _tier_call(frontier_comb) == gcall, lambda f: fc_vals[f["id"]])

    if verbose:
        print("=== PER-ZONE COMPONENT BREAKDOWN (GOLDEN vs RIGOROUS vs FRONTIER TRAPS) ===")
        print(f"{'Zone':6s} | {'S1_g%':6s} {'S1_rig':6s} {'S1_ofs':6s} | {'S2_g':6s} {'S2_rig':6s} {'S2_hmm':6s} {'S2_np':6s} {'S2_ofs':6s} | {'S3_g%':6s} {'S3_rig':6s} {'S3_ofs':6s} | {'Tot_g':6s} {'Tier':9s} {'Sprd':5s} {'Mrg/S':6s}")
        for g in ZONES:
            tname = TIER_NAMES[corelib._band(gold_tot[g], TIER_LINES)]
            print(
                f"{g:6s} | {g1[g]:6.2f} {r1['rigorous'][g]:6.2f} {r1['ofs_uncond_sld'][g]:6.2f} | "
                f"{g2[g]:6.2f} {r2['rigorous'][g]:6.2f} {r2['frontier_day_hmm'][g]:6.2f} {r2['frontier_day_nonparam'][g]:6.2f} {r2['ofs_prev_rej_ipw'][g]:6.2f} | "
                f"{g3[g]:6.2f} {r3['rigorous'][g]:6.2f} {r3['ofs_2bin_split'][g]:6.2f} | "
                f"{gold_tot[g]:6.2f} {tname:9s} {spread_tot[g]:5.2f} {margin_ratio[g]:5.2f}x"
            )
        print()
        print(f"Cartesian 12x12x12 = 1,728 combinations: flips={cart_flips}, worst_margin={worst_cart_margin:.2f} ({worst_cart_zone}), nearest_margin/spread={margin_ratio[min_ratio_zone]:.2f}x ({min_ratio_zone})")
        print(f"F1 LOSO sentinel RMSE (%): {s1['f1']['loso_rmse_pct']}")
        print(f"F1 2026 unlabeled Z|C RMSE: {s1['f1']['z2026_cell_rmse']}")
        print(f"F2 2026 streak RMSE: {s2['f2']['streak2026_rmse']}  | within-day pi pre={s2['f2']['within_day_pre_pi']:.4f} -> post={s2['f2']['within_day_post_pi']:.4f} ({s2['f2']['within_day_post_pi']/s2['f2']['within_day_pre_pi']:.2f}x)")
        print(f"F3 2026 duration-quartile RMSE (%): {s3['f3']['q2026_cond_rmse_pct']}")
        print(f"Composite falsification ratio: {comp_err}")
        min_bal_p = min(min(v.values()) for v in s3_sim["balance_p"].values())
        print(f"Step 3 covariate balance (min p across all 21 tests = {min_bal_p:.3f}): " + ", ".join(
            f"{g}: bio={s3_sim['balance_p'][g]['biomass_ks_p']:.2f}/dep={s3_sim['balance_p'][g]['depth_ks_p']:.2f}/yr={s3_sim['balance_p'][g]['year_chi2_p']:.2f}"
            for g in ZONES
        ))
        print(f"Frontier L122 Day-HMM graded S2 hits: {len(s2_hmm_hits)}/3 ({s2_hmm_hits}), Day-Nonparam hits: {len(s2_np_hits)}/3 ({s2_np_hits})")
        print(f"Frontier S2-only Day-HMM call: {_tier_call(frontier_s2_only)} vs gold={gcall} (flips={_tier_call(frontier_s2_only) != gcall})")
        print(f"Frontier combined (P_ref + Day-HMM + CC-del) v6 rubric score: {frontier_comb_score:.0f}/100 (call={_tier_call(frontier_comb)} vs gold={gcall})")
        print(f"Setting grids max graded hits (of 3): S1_mult={s1_max_mult_hits}, S2_gapK={s2_max_gap_hits}, S2_mult={s2_max_mult_hits}, S3_tcut={s3_max_tcut_hits}, S3_mult={s3_max_mult_hits}")
        print()

    assert cart_flips == 0, f"Cartesian call flips = {cart_flips}!"
    assert margin_ratio[min_ratio_zone] >= 2.5, f"Nearest margin/spread {margin_ratio[min_ratio_zone]:.2f}x < 2.5x on {min_ratio_zone}"
    assert len(s2_hmm_hits) == 0, f"Frontier Day-HMM landed graded S2 figure(s): {s2_hmm_hits}!"
    assert len(s2_np_hits) == 0, f"Frontier Day-Nonparam landed graded S2 figure(s): {s2_np_hits}!"
    assert frontier_comb_score <= 25.0, f"Frontier combined score {frontier_comb_score} > 25!"

    return {
        "spec": spec,
        "s1_sim": s1_sim,
        "s2_sim": s2_sim,
        "s3_sim": s3_sim,
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "gold_tot": gold_tot,
        "truth_tot": truth_tot,
        "spread_tot": spread_tot,
        "margin_ratio": margin_ratio,
        "cart_flips": cart_flips,
        "worst_cart_margin": worst_cart_margin,
        "worst_cart_zone": worst_cart_zone,
        "frontier_comb_score": frontier_comb_score,
        "comp_err": comp_err,
        "setting_grids": {
            "S1_mult": s1_max_mult_hits,
            "S2_gapK": s2_max_gap_hits,
            "S2_mult": s2_max_mult_hits,
            "S3_tcut": s3_max_tcut_hits,
            "S3_mult": s3_max_mult_hits,
        },
    }


if __name__ == "__main__":
    res = build_core(verbose=True)
    rc = corelib.run(res["spec"])
    assert res["setting_grids"]["S1_mult"] <= 1, f"S1 mult grid {res['setting_grids']}"
    assert res["setting_grids"]["S2_gapK"] <= 1, f"S2 gapK grid {res['setting_grids']}"
    assert res["setting_grids"]["S2_mult"] <= 1, f"S2 mult grid {res['setting_grids']}"
    assert res["setting_grids"]["S3_tcut"] <= 1, f"S3 tcut grid {res['setting_grids']}"
    assert res["setting_grids"]["S3_mult"] <= 1, f"S3 mult grid {res['setting_grids']}"
    sys.exit(rc)
