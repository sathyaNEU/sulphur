#!/usr/bin/env python3
"""
Architecture 18 core proof for task4 (General Statistics & Data Science /
Bayesian Modeling & Posterior Inference / Forecasting).

World: Yarra Predictive Systems Pty Ltd (Melbourne, Australia, AUD)
2027 MERIDIAN-9 Automated Settlement Screening Rollout & Reserve Mandate
under Statistical Assurance Policy SAP-2027.

Three completely independent, genuinely virgin statistical pillars:
  S1 (Step 1, axis=when, 25 pts):
     Joint Amplitude-Phase Warped-FPCA EM Registration on 1,600 noisy
     non-rigidly warped two-stage pipeline compute profiles (T=60).
  S2 (Step 2, axis=against, 25 pts):
     Partial-Information Probit Covariance Reconstruction across 33,600
     rotating 3-model shadow evaluations of 9 calibrated risk models
     (6 redundant core + 3 orthogonal specialists; no row observes all 9).
  S3 (Step 3, axis=unit, 25 pts):
     Hierarchical Gauss-Hermite Marginal-Likelihood Learning from Label
     Proportions (LLP) on 600 privacy-aggregated historical batches
     (36,000+ rows spanning convex and concave regimes with identical
     marginal feature SDs and varying within-batch feature correlations)
     predicting 200 scheduled 2027 co-moving stress batches.

Decision (non-additive 2-axis Operating Mandate, 15 pts):
  - Compute_Peak_Factor (kappa_sync vs [2.00, 2.95]): Band 1 = Burst-Elastic
  - Annual_SLA_Exposure_M ((1 - C_9) * E[N_breach] * AUD 0.25M vs [5.40, 7.75]):
    Band 1 = Tier-2 Elevated SLA Reserve (AUD 7.5M)
"""
import json
import os
import sys
from itertools import combinations

import numpy as np
from scipy import optimize, special, stats
from scipy.interpolate import BSpline, UnivariateSpline

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 18604
UNIT_PENALTY_M = 0.25  # AUD 250k per unmitigated SLA-breaching stress batch
COMPUTE_LINES = [2.00, 2.95]  # <2.00 Standard, [2.00, 2.95) Burst-Elastic, >=2.95 Dedicated-Peak
RESERVE_LINES = [5.40, 7.75]  # <5.40 Tier-1 (5.0M), [5.40, 7.75) Tier-2 (7.5M), >=7.75 Tier-3 Containment


# ==============================================================================
# STEP 1 WORLD & ESTIMATORS: Joint Amplitude-Phase Warped-FPCA Registration
# ==============================================================================
def simulate_world1(seed=SEED + 1):
    rng = np.random.default_rng(seed)
    N1, T1 = 1600, 60
    t_grid = np.linspace(0.0, 1.0, T1)
    s_dense = np.linspace(0.0, 1.0, 1001)

    def g0(s):
        return np.full_like(s, 48.0)

    def g1(s):
        return np.exp(-0.5 * ((s - 0.25) / 0.045) ** 2)

    def g2(s):
        return np.exp(-0.5 * ((s - 0.75) / 0.045) ** 2)

    z_mix = rng.normal(0.0, 1.0, size=N1)
    B_i = 325.0 * np.exp(rng.normal(0.0, 0.12, size=N1))
    # Balanced antithetic stage specialization: mean(w_i) ~ 0.48 -> Stage-1 & Stage-2 near-equal
    w_i = special.expit(2.9 * z_mix - 0.08)
    A1_i = B_i * w_i
    A2_i = B_i * (1.0 - w_i)
    alpha_i = np.exp(rng.normal(0.0, 0.78, size=N1))
    sigma_eps = 26.0

    S_w = np.power(t_grid[None, :], alpha_i[:, None])
    Y_clean = g0(S_w) + A1_i[:, None] * g1(S_w) + A2_i[:, None] * g2(S_w)
    Y_obs = Y_clean + rng.normal(0.0, sigma_eps, size=(N1, T1))

    sync_true = g0(s_dense) + np.mean(A1_i) * g1(s_dense) + np.mean(A2_i) * g2(s_dense)
    true_peak = float(np.max(sync_true))
    obs_mean = float(np.mean(Y_obs))
    true_kappa = true_peak / obs_mean

    return {
        "Y_obs": Y_obs,
        "t_grid": t_grid,
        "s_dense": s_dense,
        "obs_mean": obs_mean,
        "true_peak": true_peak,
        "true_kappa": true_kappa,
        "true_sigma": sigma_eps,
        "A1": A1_i,
        "A2": A2_i,
        "alpha": alpha_i,
    }


def _make_rbf_basis(n_basis, bw_mult=1.10):
    knots = np.linspace(0.0, 1.0, n_basis)
    bw = (1.0 / (n_basis - 1)) * bw_mult
    D2 = np.diff(np.eye(n_basis), n=2, axis=0)
    pen_mat = D2.T @ D2

    def eval_fn(s):
        return np.exp(-0.5 * ((s[..., None] - knots) / bw) ** 2)

    return eval_fn, pen_mat


def _make_bspline_basis(n_internal=20):
    t_int = np.linspace(0.0, 1.0, n_internal + 2)[1:-1]
    knots = np.concatenate([[0.0] * 4, t_int, [1.0] * 4])
    n_basis = len(knots) - 4
    D2 = np.diff(np.eye(n_basis), n=2, axis=0)
    pen_mat = D2.T @ D2

    def eval_fn(s):
        s_flat = np.clip(s.ravel(), 0.0, 1.0)
        B = BSpline.design_matrix(s_flat, knots, 3).toarray()
        return B.reshape(s.shape + (n_basis,))

    return eval_fn, pen_mat


def _make_cosine_basis(K_f=22):
    ks = np.arange(K_f)
    pen_mat = np.diag((ks ** 4) * 1.5e-4)

    def eval_fn(s):
        return np.cos(np.pi * s[..., None] * ks)

    return eval_fn, pen_mat


def fit_warped_fpca_em(
    Y_obs,
    t_grid,
    s_dense,
    basis_kind="rbf",
    n_basis=26,
    pen=0.30,
    n_la=31,
    n_c=11,
    n_iter=45,
    allow_corr=False,
    warp_family="power",
):
    N1, T1 = Y_obs.shape
    d2 = Y_obs[:, 2:] - 2.0 * Y_obs[:, 1:-1] + Y_obs[:, :-2]
    sig_diff = float(np.sqrt(np.mean(d2 ** 2) / 6.0))

    if basis_kind == "rbf":
        eval_b, P_mat = _make_rbf_basis(n_basis)
    elif basis_kind == "bspline":
        eval_b, P_mat = _make_bspline_basis(n_basis)
    elif basis_kind == "cosine":
        eval_b, P_mat = _make_cosine_basis(n_basis)
    else:
        raise ValueError(basis_kind)

    la_g = np.linspace(-2.3, 2.3, n_la)
    c_g = np.linspace(-2.2, 2.2, n_c)
    LA_m, C_m = np.meshgrid(la_g, c_g, indexing="ij")
    la_f = LA_m.ravel()
    c_f = C_m.ravel()
    pts = np.column_stack([la_f, c_f])

    if warp_family == "power":
        S_grid = np.power(t_grid[None, :], np.exp(la_f)[:, None])
    elif warp_family == "power_wide":
        la_g = np.linspace(-2.6, 2.6, n_la)
        LA_m, C_m = np.meshgrid(la_g, c_g, indexing="ij")
        la_f = LA_m.ravel()
        c_f = C_m.ravel()
        pts = np.column_stack([la_f, c_f])
        S_grid = np.power(t_grid[None, :], np.exp(la_f)[:, None])
    else:
        raise ValueError(warp_family)

    Phi = eval_b(S_grid)  # (M, T1, B)
    nb = Phi.shape[2]

    init_mu_fn = 55.0 + 145.0 * np.exp(-0.5 * ((s_dense - 0.25) / 0.06) ** 2) + 155.0 * np.exp(-0.5 * ((s_dense - 0.75) / 0.06) ** 2)
    init_psi_fn = 105.0 * np.exp(-0.5 * ((s_dense - 0.25) / 0.06) ** 2) - 105.0 * np.exp(-0.5 * ((s_dense - 0.75) / 0.06) ** 2)
    B_d = eval_b(s_dense)
    BtB = B_d.T @ B_d + 1e-3 * np.eye(nb)
    th_mu = np.linalg.solve(BtB, B_d.T @ init_mu_fn)
    th_psi = np.linalg.solve(BtB, B_d.T @ init_psi_fn)

    sig2 = sig_diff ** 2
    pm = np.array([0.0, 0.0])
    pc = np.array([[0.75 ** 2, 0.0], [0.0, 1.0]])
    yn = np.sum(Y_obs ** 2, axis=1, keepdims=True)
    ll_tot = -1e18

    for _ in range(n_iter):
        Gp = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        gn = np.sum(Gp ** 2, axis=1)[None, :]
        ll = -0.5 * (yn + gn - 2.0 * (Y_obs @ Gp.T)) / sig2
        df = pts - pm
        inv_pc = np.linalg.inv(pc)
        lp = -0.5 * np.einsum("mi,ij,mj->m", df, inv_pc, df)
        lp -= special.logsumexp(lp)
        lpo = ll + lp[None, :]
        ll_tot = float(np.sum(special.logsumexp(lpo, axis=1)) - 0.5 * N1 * T1 * np.log(2.0 * np.pi * sig2))
        lpo -= special.logsumexp(lpo, axis=1, keepdims=True)
        W = np.exp(lpo)
        wm = np.mean(W, axis=0)
        pm = np.array([0.0, 0.0])
        df2 = pts - pm
        pc_new = (df2.T * wm) @ df2 + 1e-4 * np.eye(2)
        if not allow_corr:
            pc_new[0, 1] = pc_new[1, 0] = 0.0
        pc_new[1, 1] = 1.0
        pc = pc_new

        Ws = np.sum(W, axis=0)
        WY = W.T @ Y_obs
        H00 = np.einsum("m,mtb,mtc->bc", Ws, Phi, Phi) + pen * P_mat
        H01 = np.einsum("m,mtb,mtc->bc", Ws * c_f, Phi, Phi)
        H11 = np.einsum("m,mtb,mtc->bc", Ws * (c_f ** 2), Phi, Phi) + pen * P_mat
        r0 = np.einsum("mt,mtb->b", WY, Phi)
        r1 = np.einsum("mt,mtb->b", WY * c_f[:, None], Phi)
        sol = np.linalg.solve(np.block([[H00, H01], [H01.T, H11]]), np.concatenate([r0, r1]))
        th_mu, th_psi = sol[:nb], sol[nb:]

        Gp2 = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        sig2 = float(np.sum(W * (yn + np.sum(Gp2 ** 2, axis=1)[None, :] - 2.0 * (Y_obs @ Gp2.T))) / (N1 * T1))

    c_bar = float(wm @ c_f)
    sync_curve = B_d @ (th_mu + c_bar * th_psi)
    peak = float(np.max(sync_curve))
    return {"peak": peak, "kappa": peak / float(np.mean(Y_obs)), "sigma": float(np.sqrt(sig2)), "ll": ll_tot, "sd_la": float(np.sqrt(pc[0, 0]))}


def fit_parametric_2bump_em(Y_obs, t_grid, s_dense):
    """Defensible parametric 2-Gaussian-bump warped EM rival."""
    N1, T1 = Y_obs.shape
    la_g = np.linspace(-2.3, 2.3, 31)
    c_g = np.linspace(-2.2, 2.2, 11)
    LA_m, C_m = np.meshgrid(la_g, c_g, indexing="ij")
    la_f = LA_m.ravel()
    c_f = C_m.ravel()
    S_grid = np.power(t_grid[None, :], np.exp(la_f)[:, None])
    yn = np.sum(Y_obs ** 2, axis=1, keepdims=True)
    s1, w1, s2, w2 = 0.25, 0.045, 0.75, 0.045

    def eval_design(S, p_s1, p_w1, p_s2, p_w2):
        return np.stack([np.ones_like(S), np.exp(-0.5 * ((S - p_s1) / p_w1) ** 2), np.exp(-0.5 * ((S - p_s2) / p_w2) ** 2)], axis=-1)

    Phi = eval_design(S_grid, s1, w1, s2, w2)
    th_mu = np.array([50.0, 150.0, 165.0])
    th_psi = np.array([0.0, 105.0, -105.0])
    sig2 = 28.0 ** 2
    sd_la = 0.75
    for _ in range(35):
        Gp = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        gn = np.sum(Gp ** 2, axis=1)[None, :]
        ll = -0.5 * (yn + gn - 2.0 * (Y_obs @ Gp.T)) / sig2
        lp = -0.5 * (la_f / sd_la) ** 2 - 0.5 * (c_f ** 2)
        lp -= special.logsumexp(lp)
        lpo = ll + lp[None, :]
        lpo -= special.logsumexp(lpo, axis=1, keepdims=True)
        W = np.exp(lpo)
        wm = np.mean(W, axis=0)
        sd_la = float(np.sqrt(np.sum(wm * la_f ** 2) + 1e-4))
        Ws = np.sum(W, axis=0)
        WY = W.T @ Y_obs
        H00 = np.einsum("m,mtb,mtc->bc", Ws, Phi, Phi) + 1e-4 * np.eye(3)
        H01 = np.einsum("m,mtb,mtc->bc", Ws * c_f, Phi, Phi)
        H11 = np.einsum("m,mtb,mtc->bc", Ws * (c_f ** 2), Phi, Phi) + 1e-4 * np.eye(3)
        sol = np.linalg.solve(
            np.block([[H00, H01], [H01.T, H11]]),
            np.concatenate([np.einsum("mt,mtb->b", WY, Phi), np.einsum("mt,mtb->b", WY * c_f[:, None], Phi)]),
        )
        th_mu, th_psi = sol[:3], sol[3:]
        Gp2 = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        sig2 = float(np.sum(W * (yn + np.sum(Gp2 ** 2, axis=1)[None, :] - 2.0 * (Y_obs @ Gp2.T))) / (N1 * T1))

    B_d = eval_design(s_dense, s1, w1, s2, w2)
    peak = float(np.max(B_d @ (th_mu + float(wm @ c_f) * th_psi)))
    return {"peak": peak, "kappa": peak / float(np.mean(Y_obs)), "sigma": float(np.sqrt(sig2))}


def fit_step1_rivals(w1):
    Y_obs, t_grid, s_dense, obs_mean = w1["Y_obs"], w1["t_grid"], w1["s_dense"], w1["obs_mean"]
    N1, T1 = Y_obs.shape
    d2 = Y_obs[:, 2:] - 2.0 * Y_obs[:, 1:-1] + Y_obs[:, :-2]
    sig_diff = float(np.sqrt(np.mean(d2 ** 2) / 6.0))

    agg_peak = float(np.max(np.mean(Y_obs, axis=0)))
    raw_max = float(np.mean(np.max(Y_obs, axis=1)))
    sp_max = float(np.mean([np.max(UnivariateSpline(t_grid, Y_obs[i], s=T1 * sig_diff ** 2)(t_grid)) for i in range(N1)]))
    Yc = Y_obs - np.mean(Y_obs, axis=0, keepdims=True)
    U, sv, Vt = np.linalg.svd(Yc, full_matrices=False)
    k_mp = int(np.sum(sv > sig_diff * (np.sqrt(N1) + np.sqrt(T1))))
    fpca_mp = float(np.mean(np.max(np.mean(Y_obs, axis=0, keepdims=True) + (U[:, :k_mp] * sv[:k_mp]) @ Vt[:k_mp, :], axis=1)))

    # Iterative rigid cross-correlation shift alignment (seeded on mean peak -> slides both stages onto center!)
    tpl_cc = np.exp(-0.5 * ((t_grid - 0.50) / 0.05) ** 2) * 200.0 + 48.0
    shifts = np.arange(-25, 26)
    for _ in range(6):
        scores = np.zeros((N1, len(shifts)))
        for idx_s, sh in enumerate(shifts):
            scores[:, idx_s] = Y_obs[:, : T1 - sh] @ tpl_cc[sh:] if sh >= 0 else Y_obs[:, -sh:] @ tpl_cc[: T1 + sh]
        best_sh = shifts[np.argmax(scores, axis=1)]
        aligned = np.full((N1, T1), np.nan)
        for i in range(N1):
            sh = best_sh[i]
            if sh >= 0:
                aligned[i, sh:] = Y_obs[i, : T1 - sh]
            else:
                aligned[i, : T1 + sh] = Y_obs[i, -sh:]
        tpl_cc = np.nanmean(aligned, axis=0)
    cc_peak = float(np.nanmax(tpl_cc))

    eval_b, P_mat = _make_rbf_basis(26)
    la_2 = np.linspace(-2.3, 2.3, 31)
    Phi_a = eval_b(np.power(t_grid[None, :], np.exp(la_2)[:, None]))
    th1 = np.ones(26) * 80.0
    th1[int(0.25 * 26)] = 190.0
    th1[int(0.75 * 26)] = 210.0
    s2_1 = sig_diff ** 2
    sd_la = 0.75
    yn = np.sum(Y_obs ** 2, axis=1, keepdims=True)
    ll_1tpl = -1e18
    for _ in range(40):
        Gp1 = np.einsum("mtb,b->mt", Phi_a, th1)
        gn = np.sum(Gp1 ** 2, axis=1)[None, :]
        ll = -0.5 * (yn + gn - 2.0 * (Y_obs @ Gp1.T)) / s2_1
        lp = -0.5 * (la_2 / sd_la) ** 2
        lp -= special.logsumexp(lp)
        lpo = ll + lp[None, :]
        ll_1tpl = float(np.sum(special.logsumexp(lpo, axis=1)) - 0.5 * N1 * T1 * np.log(2.0 * np.pi * s2_1))
        lpo -= special.logsumexp(lpo, axis=1, keepdims=True)
        W1 = np.exp(lpo)
        sd_la = float(np.sqrt(np.sum(np.mean(W1, axis=0) * la_2 ** 2) + 1e-4))
        th1 = np.linalg.solve(
            np.einsum("m,mtb,mtc->bc", np.sum(W1, axis=0), Phi_a, Phi_a) + 0.30 * P_mat,
            np.einsum("mt,mtb->b", W1.T @ Y_obs, Phi_a),
        )
        Gp1n = np.einsum("mtb,b->mt", Phi_a, th1)
        s2_1 = float(np.sum(W1 * (yn + np.sum(Gp1n ** 2, axis=1)[None, :] - 2.0 * (Y_obs @ Gp1n.T))) / (N1 * T1))
    peak_1tpl = float(np.max(eval_b(s_dense) @ th1))

    curve_sd = np.std(Y_obs, axis=1)
    cut_peaks = {}
    for q_cut in (0.50, 0.75, 0.90):
        sub = Y_obs[curve_sd >= np.quantile(curve_sd, q_cut)]
        cut_peaks[f"q{int(q_cut*100)}"] = float(np.max(np.mean(sub, axis=0)))

    return {
        "agg": (agg_peak, agg_peak / obs_mean),
        "raw_max": (raw_max, raw_max / obs_mean),
        "spline_max": (sp_max, sp_max / obs_mean),
        "fpca_mp": (fpca_mp, fpca_mp / obs_mean),
        "rigid_cc": (cc_peak, cc_peak / obs_mean),
        "one_tpl": (peak_1tpl, peak_1tpl / obs_mean, float(np.sqrt(s2_1)), ll_1tpl),
        "cut_peaks": {k: (v, v / obs_mean) for k, v in cut_peaks.items()},
        "sig_diff": sig_diff,
    }


# ==============================================================================
# STEP 2 WORLD & ESTIMATORS: Partial-Information Probit Covariance Reconstruction
# ==============================================================================
TAU_Y = float(stats.norm.ppf(0.90))
PI_0 = 0.10


def top10_capture_probit(V):
    rho = float(np.sqrt(np.clip(V, 1e-9, 0.999999)))
    u = np.linspace(TAU_Y, 8.0, 4000)
    return float(np.trapezoid(stats.norm.cdf((rho * u - TAU_Y) / np.sqrt(1.0 - rho ** 2)) * stats.norm.pdf(u), u) / PI_0)


def brier_skill_probit(V):
    v = float(np.clip(V, 1e-9, 0.999999))
    u = np.linspace(-7.0, 7.0, 4000)
    p = stats.norm.cdf((np.sqrt(v) * u - TAU_Y) / np.sqrt(1.0 - v))
    bs = float(np.trapezoid(p * (1.0 - p) * stats.norm.pdf(u), u))
    return 1.0 - bs / (PI_0 * (1.0 - PI_0))


def simulate_world2(seed=SEED + 2):
    rng = np.random.default_rng(seed)
    M = 9
    R_load = np.zeros((M, 6))
    priv_var = np.zeros(M)
    for m in range(6):
        R_load[m, 0] = 1.0
        R_load[m, 5] = 0.16
        priv_var[m] = 0.020 + 0.005 * m
    for j, m in enumerate([6, 7, 8]):
        R_load[m, 1 + j] = 1.0
        R_load[m, 0] = 0.12
        priv_var[m] = 0.020 + 0.005 * j
    f_vars = np.array([0.42, 0.10, 0.10, 0.10, 0.28, 0.06])
    cov_r = (R_load * f_vars) @ R_load.T + np.diag(priv_var)
    cov_zr = R_load[:, :5] @ f_vars[:5]
    scale = cov_zr / np.diag(cov_r)
    Sigma_true = np.outer(scale, scale) * cov_r
    v_true = np.diag(Sigma_true)
    V9_true = float(v_true @ np.linalg.solve(Sigma_true, v_true))

    N2 = 33600
    full_cov = np.zeros((10, 10))
    full_cov[0, 0] = 1.0
    full_cov[0, 1:] = v_true
    full_cov[1:, 0] = v_true
    full_cov[1:, 1:] = Sigma_true
    ZS = rng.multivariate_normal(np.zeros(10), full_cov, size=N2)
    Z_sim = ZS[:, 0]
    Y_sim = (Z_sim > TAU_Y).astype(int)
    S_sim = ZS[:, 1:]
    P_sim = stats.norm.cdf((S_sim - TAU_Y) / np.sqrt(1.0 - v_true)[None, :])

    triples = list(combinations(range(M), 3))
    obs_mask = np.zeros((N2, M), dtype=bool)
    for i in range(N2):
        obs_mask[i, list(triples[i % len(triples)])] = True

    P_obs = np.where(obs_mask, P_sim, np.nan)
    return {
        "P_obs": P_obs,
        "obs_mask": obs_mask,
        "Y_sim": Y_sim,
        "triples": triples,
        "M": M,
        "N2": N2,
        "v_true": v_true,
        "Sigma_true": Sigma_true,
        "V9_true": V9_true,
        "C9_true": top10_capture_probit(V9_true),
        "BSS9_true": brier_skill_probit(V9_true),
    }


def _reconstruct_probit_cov(P_obs, obs_mask, ddof=1, shrink=0.0, trim=0.0, corr_mode="pearson", v_mode="marginal", Y_sim=None):
    M = P_obs.shape[1]
    Q_obs = np.where(obs_mask, stats.norm.ppf(np.clip(P_obs, 1e-7, 1.0 - 1e-7)), np.nan)
    if trim > 0.0:
        for m in range(M):
            idx = obs_mask[:, m]
            lo, hi = np.quantile(Q_obs[idx, m], [trim, 1.0 - trim])
            Q_obs[idx, m] = np.clip(Q_obs[idx, m], lo, hi)
    if corr_mode == "pit_rank":
        Q_use = np.full_like(Q_obs, np.nan)
        for m in range(M):
            idx = obs_mask[:, m]
            rk = stats.rankdata(P_obs[idx, m]) / (np.sum(idx) + 1.0)
            Q_use[idx, m] = stats.norm.ppf(rk) * np.std(Q_obs[idx, m], ddof=ddof) + np.mean(Q_obs[idx, m])
    else:
        Q_use = Q_obs

    v_hat = np.zeros(M)
    for m in range(M):
        idx = obs_mask[:, m]
        q_m = Q_obs[idx, m]
        if v_mode == "y_probit" and Y_sim is not None:
            y_m = Y_sim[idx]
            res = optimize.minimize(
                lambda par: -float(np.sum(y_m * stats.norm.logcdf(par[0] + par[1] * q_m) + (1 - y_m) * stats.norm.logsf(par[0] + par[1] * q_m))),
                np.array([0.0, 1.0]),
                method="BFGS",
            )
            var_lp = float(np.var(res.x[0] + res.x[1] * q_m, ddof=ddof))
            v_hat[m] = var_lp / (1.0 + var_lp)
        else:
            var_q = float(np.var(q_m, ddof=ddof))
            v_hat[m] = var_q / (1.0 + var_q)

    Sigma = np.zeros((M, M))
    for a in range(M):
        Sigma[a, a] = v_hat[a]
        for b in range(a + 1, M):
            both = obs_mask[:, a] & obs_mask[:, b]
            qa, qb = Q_use[both, a], Q_use[both, b]
            if corr_mode == "spearman":
                r = 2.0 * np.sin(np.pi * stats.spearmanr(qa, qb).statistic / 6.0)
                s_ab = np.sqrt(v_hat[a] * v_hat[b]) * r
            elif corr_mode == "kendall":
                r = np.sin(np.pi * stats.kendalltau(qa, qb).statistic / 2.0)
                s_ab = np.sqrt(v_hat[a] * v_hat[b]) * r
            elif v_mode == "y_probit":
                # Keep correlation consistent with y-anchored v_hat
                r = float(np.corrcoef(qa, qb)[0, 1])
                s_ab = np.sqrt(v_hat[a] * v_hat[b]) * r
            else:
                cov_q = float(np.cov(qa, qb, ddof=ddof)[0, 1])
                s_ab = np.sqrt((1.0 - v_hat[a]) * (1.0 - v_hat[b])) * cov_q
            Sigma[a, b] = Sigma[b, a] = s_ab

    if shrink > 0.0:
        Sigma = (1.0 - shrink) * Sigma + shrink * np.diag(np.diag(Sigma))
    eigvals, eigvecs = np.linalg.eigh(Sigma)
    eigvals = np.maximum(eigvals, 1e-4)
    Sigma = (eigvecs * eigvals) @ eigvecs.T
    V9 = float(v_hat @ np.linalg.solve(Sigma, v_hat))
    return v_hat, Sigma, V9, top10_capture_probit(V9), brier_skill_probit(V9)


def fit_step2_all(w2):
    P_obs, obs_mask, Y_sim, triples, M = w2["P_obs"], w2["obs_mask"], w2["Y_sim"], w2["triples"], w2["M"]
    v_hat, Sigma_hat, V9, C9, BSS9 = _reconstruct_probit_cov(P_obs, obs_mask, ddof=1)

    variants = [("primary_probit", C9, BSS9, V9)]
    for label, kw in [
        ("mle_ddof0", dict(ddof=0)),
        ("shrink_0.5pct", dict(shrink=0.005)),
        ("shrink_1.0pct", dict(shrink=0.010)),
        ("shrink_1.5pct", dict(shrink=0.015)),
        ("y_probit_v", dict(v_mode="y_probit", Y_sim=Y_sim)),
        ("spearman_corr", dict(corr_mode="spearman")),
        ("kendall_corr", dict(corr_mode="kendall")),
        ("trim_0.5pct", dict(trim=0.005)),
        ("trim_1.0pct", dict(trim=0.010)),
        ("pit_rank_copula", dict(corr_mode="pit_rank")),
    ]:
        _, _, vv, cc, bb = _reconstruct_probit_cov(P_obs, obs_mask, **kw)
        variants.append((label, cc, bb, vv))

    rng_mc = np.random.default_rng(SEED + 202)
    full_c = np.zeros((10, 10))
    full_c[0, 0] = 1.0
    full_c[0, 1:] = v_hat
    full_c[1:, 0] = v_hat
    full_c[1:, 1:] = Sigma_hat
    ev, ec = np.linalg.eigh(full_c)
    full_c = (ec * np.maximum(ev, 1e-6)) @ ec.T
    ZS_mc = rng_mc.multivariate_normal(np.zeros(10), full_c, size=400000)
    Z_mc, S_mc = ZS_mc[:, 0], ZS_mc[:, 1:]
    Y_mc = (Z_mc > TAU_Y).astype(float)
    w_opt = np.linalg.solve(Sigma_hat, v_hat)
    p_opt_mc = stats.norm.cdf((S_mc @ w_opt - TAU_Y) / np.sqrt(max(1e-6, 1.0 - V9)))
    thr_mc = np.quantile(p_opt_mc, 0.90)
    c9_mc = float(np.mean(Y_mc[p_opt_mc >= thr_mc]) * (np.mean(p_opt_mc >= thr_mc) / np.mean(Y_mc)))
    bss_mc = float(1.0 - np.mean((Y_mc - p_opt_mc) ** 2) / (np.mean(Y_mc) * (1.0 - np.mean(Y_mc))))
    variants.append(("mc_400k", c9_mc, bss_mc, V9))

    P_mc = stats.norm.cdf((S_mc - TAU_Y) / np.sqrt(1.0 - v_hat)[None, :])
    p_lin = np.mean(P_mc, axis=1)
    c9_lin = float(np.mean(p_lin[p_lin >= np.quantile(p_lin, 0.90)]))
    bss_lin = float(1.0 - np.mean(p_lin * (1.0 - p_lin)) / (PI_0 * (1.0 - PI_0)))
    lo_mc = special.logit(np.clip(P_mc, 1e-7, 1.0 - 1e-7))
    p_alo = special.expit(np.mean(lo_mc, axis=1))
    c9_alo = float(np.mean(p_alo[p_alo >= np.quantile(p_alo, 0.90)]))
    bss_alo = float(1.0 - np.mean(p_alo * (1.0 - p_alo)) / (PI_0 * (1.0 - PI_0)))
    w_acc = v_hat / np.sum(v_hat)
    V_acc = float((w_acc @ v_hat) ** 2 / (w_acc @ Sigma_hat @ w_acc))
    c9_acc, bss_acc = top10_capture_probit(V_acc), brier_skill_probit(V_acc)
    V_eq = float((np.mean(v_hat) ** 2) / np.mean(Sigma_hat))
    c9_eq, bss_eq = top10_capture_probit(V_eq), brier_skill_probit(V_eq)
    V3s = [float(v_hat[list(tr)] @ np.linalg.solve(Sigma_hat[np.ix_(tr, tr)], v_hat[list(tr)])) for tr in triples]
    c9_3m = float(np.mean([top10_capture_probit(v3) for v3 in V3s]))
    bss_3m = float(np.mean([brier_skill_probit(v3) for v3 in V3s]))
    P_ind = float(np.sum(v_hat / (1.0 - v_hat)))
    V_nb = P_ind / (1.0 + P_ind)
    c9_nb, bss_nb = top10_capture_probit(V_nb), brier_skill_probit(V_nb)
    order = np.argsort(-v_hat)
    cut_rivals = {}
    for k_keep in (3, 5, 6):
        sub = order[:k_keep]
        Vk = float(v_hat[sub] @ np.linalg.solve(Sigma_hat[np.ix_(sub, sub)], v_hat[sub]))
        cut_rivals[f"top{k_keep}"] = (top10_capture_probit(Vk), brier_skill_probit(Vk))

    Q_obs = np.where(obs_mask, stats.norm.ppf(np.clip(P_obs, 1e-7, 1.0 - 1e-7)), np.nan)
    emp_bs_list, pred_bs_opt, pred_bs_lin, pred_bs_nb = [], [], [], []
    for idx_t, tr in enumerate(triples):
        rows = np.arange(idx_t, w2["N2"], len(triples))
        tr_l = list(tr)
        y_r = Y_sim[rows].astype(float)
        P_r = P_obs[rows][:, tr_l]
        Q_r = Q_obs[rows][:, tr_l]
        S_r = Q_r * np.sqrt(1.0 - v_hat[tr_l])[None, :] + TAU_Y
        w3 = np.linalg.solve(Sigma_hat[np.ix_(tr_l, tr_l)], v_hat[tr_l])
        V3 = float(v_hat[tr_l] @ w3)
        p3_opt = stats.norm.cdf((S_r @ w3 - TAU_Y) / np.sqrt(1.0 - V3))
        p3_lin = np.mean(P_r, axis=1)
        lo3 = special.logit(np.clip(P_r, 1e-7, 1.0 - 1e-7))
        p3_nb = special.expit(np.sum(lo3, axis=1) - 2.0 * special.logit(PI_0))
        emp_bs_list.append(float(np.mean((y_r - p3_opt) ** 2)))
        pred_bs_opt.append(float(np.mean(p3_opt * (1.0 - p3_opt))))
        pred_bs_lin.append(float(np.mean((y_r - p3_lin) ** 2)))
        pred_bs_nb.append(float(np.mean((y_r - p3_nb) ** 2)))

    f2_check = {
        "emp_opt_brier": float(np.mean(emp_bs_list)),
        "pred_opt_brier": float(np.mean(pred_bs_opt)),
        "lin_brier": float(np.mean(pred_bs_lin)),
        "nb_brier": float(np.mean(pred_bs_nb)),
    }

    return {
        "golden": (C9, BSS9, V9),
        "v_hat": v_hat,
        "Sigma_hat": Sigma_hat,
        "variants": variants,
        "rivals": {
            "linear_pool": (c9_lin, bss_lin),
            "avg_log_odds": (c9_alo, bss_alo),
            "acc_wt_probit": (c9_acc, bss_acc),
            "equal_wt_probit": (c9_eq, bss_eq),
            "three_mod_mean": (c9_3m, bss_3m),
            "naive_bayes_indep": (c9_nb, bss_nb),
            "cut_rivals": cut_rivals,
        },
        "f2_check": f2_check,
    }


# ==============================================================================
# STEP 3 WORLD & ESTIMATORS: Hierarchical LLP with Latent Batch Dispersion
# ==============================================================================
def _make_cov(d, rho, sd_m=1.15):
    C = np.full((d, d), rho)
    np.fill_diagonal(C, 1.0)
    return (sd_m ** 2) * C


def _make_pair_cov(d, pair, rho_pair, rho_bg=0.0, sd_m=1.15):
    C = np.full((d, d), rho_bg)
    np.fill_diagonal(C, 1.0)
    i, j = pair
    C[i, j] = C[j, i] = rho_pair
    eigv, eigc = np.linalg.eigh(C)
    eigv = np.maximum(eigv, 0.08)
    C = (eigc * eigv) @ eigc.T
    # Rescale exact diagonal to sd_m^2 so EVERY batch has IDENTICAL marginal SD = 1.15!
    inv_sd = 1.0 / np.sqrt(np.diag(C))
    C = np.outer(inv_sd, inv_sd) * C
    return (sd_m ** 2) * C


def simulate_world3(seed=SEED + 3):
    rng = np.random.default_rng(seed)
    B_hist = 600
    d = 4
    beta_true = np.array([-3.80, 1.50, 1.40, 1.30, 1.20])
    tau_true = 1.65
    all_pairs = list(combinations(range(d), 2))

    # Historical batches: balanced across z<0 and z>0; each batch has IDENTICAL marginal SD=1.15,
    # with EITHER negative equicorrelation OR one strongly correlated pair (+0.78) at a time
    # (every pair reaches +0.78 in history, yet NO historical subset matches simultaneous 4-factor co-movement!)
    X_list, K_list, n_list = [], [], []
    Xbar_l, Xsd_l, Xcov_l = [], [], []
    for b in range(B_hist):
        nb = int(rng.integers(50, 71))
        mu_b = rng.normal(+0.70, 0.85, size=d)
        if b % 3 == 0:
            rho_b = float(rng.uniform(-0.24, 0.05))
            C_b = _make_cov(d, rho_b)
        else:
            pr = all_pairs[b % len(all_pairs)]
            rho_p = float(rng.uniform(0.55, 0.82))
            rho_bg = float(rng.uniform(-0.12, 0.22))
            C_b = _make_pair_cov(d, pr, rho_p, rho_bg=rho_bg)
        Xb = mu_b + rng.normal(0.0, 1.0, size=(nb, d)) @ np.linalg.cholesky(C_b).T
        ub = rng.normal(0.0, tau_true)
        Kb = int(np.sum(rng.random(nb) < special.expit(beta_true[0] + Xb @ beta_true[1:] + ub)))
        X_list.append(Xb)
        K_list.append(Kb)
        n_list.append(nb)
        Xbar_l.append(np.mean(Xb, axis=0))
        Xsd_l.append(np.std(Xb, axis=0))
        cm = np.cov(Xb, rowvar=False)
        Xcov_l.append(np.array([cm[i, j] for i in range(d) for j in range(i + 1, d)]))

    K_arr = np.array(K_list, dtype=float)
    n_arr = np.array(n_list, dtype=float)
    Xbar = np.array(Xbar_l)
    Xsd = np.array(Xsd_l)
    Xcov = np.array(Xcov_l)
    max_n = int(np.max(n_arr))
    X_pad = np.zeros((B_hist, max_n, d))
    M_pad = np.zeros((B_hist, max_n))
    for b in range(B_hist):
        X_pad[b, : int(n_arr[b])] = X_list[b]
        M_pad[b, : int(n_arr[b])] = 1.0

    # 200 scheduled 2027 simultaneous-stress batches (n=60, rho in [0.72, 0.84], SLA breach >= 75% = 45/60)
    B_27, n27, k_cut = 200, 60, 45
    X27 = np.zeros((B_27, n27, d))
    Xcov27 = np.zeros((B_27, 6))
    for b in range(B_27):
        mu_b = rng.normal(+1.18, 0.35, size=d)
        rho_b = float(rng.uniform(0.72, 0.84))
        X27[b] = mu_b + rng.normal(0.0, 1.0, size=(n27, d)) @ np.linalg.cholesky(_make_cov(d, rho_b)).T
        cm = np.cov(X27[b], rowvar=False)
        Xcov27[b] = np.array([cm[i, j] for i in range(d) for j in range(i + 1, d)])
    Xbar27 = np.mean(X27, axis=1)
    Xsd27 = np.std(X27, axis=1)

    true_br, true_exc = predict_llp_breaches(beta_true, tau_true, X27, k_cut=k_cut)
    return {
        "X_list": X_list,
        "X_pad": X_pad,
        "M_pad": M_pad,
        "K_arr": K_arr,
        "n_arr": n_arr,
        "Xbar": Xbar,
        "Xsd": Xsd,
        "Xcov": Xcov,
        "X27": X27,
        "Xbar27": Xbar27,
        "Xsd27": Xsd27,
        "Xcov27": Xcov27,
        "B_27": B_27,
        "n27": n27,
        "k_cut": k_cut,
        "beta_true": beta_true,
        "tau_true": tau_true,
        "true_breach": true_br,
        "true_excess": true_exc,
    }


def _gh_nodes(n_nodes=25, dist="normal", df_t=12):
    if dist == "normal":
        gx, gw = np.polynomial.hermite.hermgauss(n_nodes)
        return np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)
    u = (np.arange(n_nodes) + 0.5) / n_nodes
    z = stats.t.ppf(u, df=df_t) * np.sqrt((df_t - 2.0) / df_t)
    w = np.full(n_nodes, 1.0 / n_nodes)
    return z, w


def predict_llp_breaches(beta, tau, X_3d, k_cut=45, link="logit", n_nodes=25, dist="normal", df_t=12, forward_mode="exact_pb"):
    B_, nb_, _ = X_3d.shape
    gz, gp = _gh_nodes(n_nodes, dist=dist, df_t=df_t)
    eta = beta[0] + np.einsum("bnd,d->bn", X_3d, beta[1:])
    tot_br = 0.0
    tot_exc = 0.0
    ks = np.arange(nb_ + 1)
    exc_w = np.maximum(0.0, ks - (k_cut - 1))
    for b in range(B_):
        lin = eta[b, :, None] + tau * gz[None, :]
        pu = stats.norm.cdf(lin) if link == "probit" else special.expit(lin)
        if forward_mode == "binom_mean":
            pbar = np.clip(np.mean(pu, axis=0), 1e-12, 1.0 - 1e-12)
            pmf = stats.binom.pmf(ks[:, None], nb_, pbar[None, :])
            tot_br += float(np.sum(pmf[k_cut:, :], axis=0) @ gp)
            tot_exc += float((exc_w @ pmf) @ gp)
        else:
            for g in range(len(gz)):
                ps = pu[:, g]
                dp = np.zeros(nb_ + 1)
                dp[0] = 1.0
                for pi in ps:
                    dp[1:] = dp[1:] * (1.0 - pi) + dp[:-1] * pi
                    dp[0] *= 1.0 - pi
                tot_br += gp[g] * float(np.sum(dp[k_cut:]))
                tot_exc += gp[g] * float(dp @ exc_w)
    return tot_br, tot_exc


def fit_hllp(w3, link="logit", n_nodes=25, dist="normal", df_t=12, lik_mode="binom_mean", ridge=0.0):
    X_pad, M_pad, K_arr, n_arr = w3["X_pad"], w3["M_pad"], w3["K_arr"], w3["n_arr"]
    d = X_pad.shape[2]
    gz, gp = _gh_nodes(n_nodes, dist=dist, df_t=df_t)
    log_gp = np.log(gp)
    lcomb = special.gammaln(n_arr + 1) - special.gammaln(K_arr + 1) - special.gammaln(n_arr - K_arr + 1)

    def nll(params):
        b0 = params[0]
        b = params[1 : 1 + d]
        tau = np.exp(np.clip(params[1 + d], -5.0, 2.5))
        lin = (b0 + np.einsum("bnd,d->bn", X_pad, b))[:, :, None] + tau * gz[None, None, :]
        p = (stats.norm.cdf(lin) if link == "probit" else special.expit(lin)) * M_pad[:, :, None]
        if lik_mode == "pb_normal":
            mu = np.sum(p, axis=1)
            var = np.maximum(np.sum(p * (1.0 - p) * M_pad[:, :, None], axis=1), 0.25)
            lpmf = -0.5 * np.log(2.0 * np.pi * var) - 0.5 * ((K_arr[:, None] - mu) ** 2) / var
        else:
            pbar = np.clip(np.sum(p, axis=1) / n_arr[:, None], 1e-12, 1.0 - 1e-12)
            lpmf = lcomb[:, None] + K_arr[:, None] * np.log(pbar) + (n_arr - K_arr)[:, None] * np.log(1.0 - pbar)
        pen = ridge * float(np.sum(b ** 2))
        return -float(np.sum(special.logsumexp(lpmf + log_gp[None, :], axis=1))) + pen

    init = np.array([-2.2, 0.7, 0.7, 0.7, 0.7, 0.0]) if link == "probit" else np.array([-3.5, 1.2, 1.2, 1.2, 1.2, 0.3])
    res = optimize.minimize(nll, init, method="BFGS")
    beta = res.x[: 1 + d]
    tau = float(np.exp(res.x[1 + d]))
    return beta, tau, float(-res.fun)


def fit_step3_all(w3):
    X_pad, M_pad, K_arr, n_arr = w3["X_pad"], w3["M_pad"], w3["K_arr"], w3["n_arr"]
    Xbar, Xsd, Xcov = w3["Xbar"], w3["Xsd"], w3["Xcov"]
    X27, Xbar27, Xsd27, Xcov27 = w3["X27"], w3["Xbar27"], w3["Xsd27"], w3["Xcov27"]
    n27, k_cut = w3["n27"], w3["k_cut"]
    d = X_pad.shape[2]
    gz25, gp25 = _gh_nodes(25)
    log_gp25 = np.log(gp25)
    lcomb = special.gammaln(n_arr + 1) - special.gammaln(K_arr + 1) - special.gammaln(n_arr - K_arr + 1)
    ks27 = np.arange(n27 + 1)
    exc_w27 = np.maximum(0.0, ks27 - (k_cut - 1))

    b_p, t_p, ll_p = fit_hllp(w3, link="logit", n_nodes=25, lik_mode="binom_mean")
    br_p, ex_p = predict_llp_breaches(b_p, t_p, X27, k_cut=k_cut)

    variants = [("primary_logit_gh25", br_p, ex_p)]
    for label, fkw, pkw in [
        ("logit_gh15", dict(link="logit", n_nodes=15), dict(n_nodes=15)),
        ("logit_gh35", dict(link="logit", n_nodes=35), dict(n_nodes=35)),
        ("logit_pb_normal", dict(link="logit", n_nodes=25, lik_mode="pb_normal"), dict(n_nodes=25)),
        ("logit_pb_gh35", dict(link="logit", n_nodes=35, lik_mode="pb_normal"), dict(n_nodes=35)),
        ("probit_gh25", dict(link="probit", n_nodes=25), dict(link="probit", n_nodes=25)),
        ("probit_pb_normal", dict(link="probit", n_nodes=25, lik_mode="pb_normal"), dict(link="probit", n_nodes=25)),
        ("logit_t12_re", dict(link="logit", n_nodes=31, dist="t", df_t=12), dict(n_nodes=31, dist="t", df_t=12)),
        ("logit_t20_re", dict(link="logit", n_nodes=31, dist="t", df_t=20), dict(n_nodes=31, dist="t", df_t=20)),
        ("logit_ridge1e4", dict(link="logit", n_nodes=25, ridge=1e-4), dict(n_nodes=25)),
        ("logit_ridge5e4", dict(link="logit", n_nodes=25, ridge=5e-4), dict(n_nodes=25)),
    ]:
        bv, tv, _ = fit_hllp(w3, **fkw)
        brv, exv = predict_llp_breaches(bv, tv, X27, k_cut=k_cut, **pkw)
        variants.append((label, brv, exv))
    br_bm, ex_bm = predict_llp_breaches(b_p, t_p, X27, k_cut=k_cut, forward_mode="binom_mean")
    variants.append(("logit_binom_fwd", br_bm, ex_bm))

    def eval_batch_glmm(Z_tr, Z_te):
        q = Z_tr.shape[1]

        def nll(params):
            p = np.clip(special.expit((params[0] + Z_tr @ params[1 : 1 + q])[:, None] + np.exp(np.clip(params[1 + q], -5, 2.5)) * gz25[None, :]), 1e-12, 1.0 - 1e-12)
            lpmf = lcomb[:, None] + K_arr[:, None] * np.log(p) + (n_arr - K_arr)[:, None] * np.log(1.0 - p)
            return -float(np.sum(special.logsumexp(lpmf + log_gp25[None, :], axis=1)))

        res = optimize.minimize(nll, np.zeros(2 + q), method="BFGS")
        p27 = special.expit((res.x[0] + Z_te @ res.x[1 : 1 + q])[:, None] + np.exp(res.x[1 + q]) * gz25[None, :])
        br, exc = 0.0, 0.0
        for b in range(len(Z_te)):
            pmf = stats.binom.pmf(ks27[:, None], n27, p27[b : b + 1, :])
            br += float(np.sum(pmf[k_cut:, :], axis=0) @ gp25)
            exc += float((exc_w27 @ pmf) @ gp25)
        return br, exc, float(-res.fun)

    br_bg, ex_bg, ll_bg = eval_batch_glmm(Xbar, Xbar27)
    br_b14, ex_b14, ll_b14 = eval_batch_glmm(np.hstack([Xbar, Xsd, Xcov]), np.hstack([Xbar27, Xsd27, Xcov27]))

    res_glm = optimize.minimize(
        lambda p: -float(np.sum(K_arr * np.log(np.clip(special.expit(p[0] + Xbar @ p[1:]), 1e-12, 1 - 1e-12)) + (n_arr - K_arr) * np.log(np.clip(1 - special.expit(p[0] + Xbar @ p[1:]), 1e-12, 1 - 1e-12)))),
        np.zeros(1 + d),
        method="BFGS",
    )
    p27_glm = special.expit(res_glm.x[0] + Xbar27 @ res_glm.x[1:])
    pmf_glm = stats.binom.pmf(ks27[:, None], n27, p27_glm[None, :])
    br_glm = float(np.sum(pmf_glm[k_cut:, :]))
    ex_glm = float(np.sum(exc_w27[:, None] * pmf_glm))

    res_pl = optimize.minimize(
        lambda p: -float(np.sum(K_arr * np.log(np.clip(np.sum(special.expit(p[0] + np.einsum("bnd,d->bn", X_pad, p[1:])) * M_pad, axis=1) / n_arr, 1e-12, 1 - 1e-12)) + (n_arr - K_arr) * np.log(np.clip(1 - np.sum(special.expit(p[0] + np.einsum("bnd,d->bn", X_pad, p[1:])) * M_pad, axis=1) / n_arr, 1e-12, 1 - 1e-12)))),
        np.zeros(1 + d),
        method="BFGS",
    )
    br_pl, ex_pl = predict_llp_breaches(res_pl.x, 0.0, X27, k_cut=k_cut)
    pbar_pl = np.clip(np.sum(special.expit(res_pl.x[0] + np.einsum("bnd,d->bn", X_pad, res_pl.x[1:])) * M_pad, axis=1) / n_arr, 1e-12, 1 - 1e-12)
    ll_pl = float(np.sum(lcomb + K_arr * np.log(pbar_pl) + (n_arr - K_arr) * np.log(1.0 - pbar_pl)))

    X_all = np.vstack(w3["X_list"])
    y_all = np.concatenate([np.full(int(n_arr[i]), K_arr[i] / n_arr[i]) for i in range(len(n_arr))])
    res_jl = optimize.minimize(
        lambda p: -float(np.sum(y_all * np.log(np.clip(special.expit(p[0] + X_all @ p[1:]), 1e-12, 1 - 1e-12)) + (1 - y_all) * np.log(np.clip(1 - special.expit(p[0] + X_all @ p[1:]), 1e-12, 1 - 1e-12)))),
        np.zeros(1 + d),
        method="BFGS",
    )
    br_jl, ex_jl = predict_llp_breaches(res_jl.x, 0.0, X27, k_cut=k_cut)

    mean_cov = np.mean(Xcov, axis=1)
    cut_rivals = {}
    for q_c in (0.50, 0.70):
        idx_c = mean_cov >= np.quantile(mean_cov, q_c)

        def nll_c(params):
            p = np.clip(special.expit((params[0] + Xbar[idx_c] @ params[1 : 1 + d])[:, None] + np.exp(np.clip(params[1 + d], -5, 2.5)) * gz25[None, :]), 1e-12, 1.0 - 1e-12)
            lpmf = lcomb[idx_c, None] + K_arr[idx_c, None] * np.log(p) + (n_arr[idx_c] - K_arr[idx_c])[:, None] * np.log(1.0 - p)
            return -float(np.sum(special.logsumexp(lpmf + log_gp25[None, :], axis=1)))

        rc = optimize.minimize(nll_c, np.zeros(2 + d), method="BFGS")
        p27_c = special.expit((rc.x[0] + Xbar27 @ rc.x[1 : 1 + d])[:, None] + np.exp(rc.x[1 + d]) * gz25[None, :])
        brc, exc_c = 0.0, 0.0
        for b in range(len(Xbar27)):
            pmf = stats.binom.pmf(ks27[:, None], n27, p27_c[b : b + 1, :])
            brc += float(np.sum(pmf[k_cut:, :], axis=0) @ gp25)
            exc_c += float((exc_w27 @ pmf) @ gp25)
        cut_rivals[f"cov_q{int(q_c*100)}"] = (brc, exc_c)

    return {
        "golden": (br_p, ex_p, b_p, t_p, ll_p),
        "variants": variants,
        "rivals": {
            "batch_glm": (br_glm, ex_glm),
            "joined_logit": (br_jl, ex_jl),
            "batch_glmm": (br_bg, ex_bg, ll_bg),
            "batch_14feat_glmm": (br_b14, ex_b14, ll_b14),
            "plain_llp_tau0": (br_pl, ex_pl, ll_pl),
            "cut_rivals": cut_rivals,
        },
    }


def main():
    w1 = simulate_world1()
    w2 = simulate_world2()
    w3 = simulate_world3()

    s1_primary = fit_warped_fpca_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"], basis_kind="rbf", n_basis=26, pen=0.30, n_la=31, n_c=11, n_iter=45)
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
    ]:
        r = fit_warped_fpca_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"], **kw)
        s1_variants.append((label, r["peak"], r["kappa"]))
    r_param = fit_parametric_2bump_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"])
    s1_variants.append(("param_2bump", r_param["peak"], r_param["kappa"]))

    s1_rivals = fit_step1_rivals(w1)
    s2 = fit_step2_all(w2)
    s3 = fit_step3_all(w3)

    p_g, k_g = s1_primary["peak"], s1_primary["kappa"]
    c9_g, bss_g, v9_g = s2["golden"]
    br_g, ex_g, b3_g, t3_g, ll3_g = s3["golden"]

    def sla_exp(c9, br):
        return (1.0 - c9) * br * UNIT_PENALTY_M

    exp_g = sla_exp(c9_g, br_g)
    exp_truth = sla_exp(w2["C9_true"], w3["true_breach"])

    fam_k = [v[2] for v in s1_variants]
    fam_p = [v[1] for v in s1_variants]
    fam_c9 = [v[1] for v in s2["variants"]]
    fam_bss = [v[2] for v in s2["variants"]]
    fam_br = [v[1] for v in s3["variants"]]
    fam_ex = [v[2] for v in s3["variants"]]
    fam_exp = [sla_exp(c, b) for c, b in zip(fam_c9, fam_br)] + [
        sla_exp(min(fam_c9), max(fam_br)),
        sla_exp(max(fam_c9), min(fam_br)),
    ]

    # Hurried (reflex) values per step:
    # S1 hurried: Aggregate cross-sectional mean
    p_h, k_h = s1_rivals["agg"]
    # S2 hurried: Linear probability pool (Ranjan-Gneiting)
    c9_h, bss_h = s2["rivals"]["linear_pool"]
    # S3 hurried: Batch-mean Binomial GLMM (standard overdispersed batch model on Xbar)
    br_h, ex_h, ll_bg = s3["rivals"]["batch_glmm"]

    # Direct values per step:
    p_d, k_d = s1_rivals["raw_max"]
    c9_d, bss_d = s2["rivals"]["three_mod_mean"]
    br_d, ex_d = s3["rivals"]["joined_logit"]

    # Rigorous standard values per step:
    p_r, k_r = s1_rivals["spline_max"]
    c9_r, bss_r = s2["rivals"]["acc_wt_probit"]
    br_r, ex_r, ll_b14 = s3["rivals"]["batch_14feat_glmm"]

    # One-fact shortcuts:
    p_1f, k_1f, sig_1tpl, ll_1tpl = s1_rivals["one_tpl"]
    c9_1f, bss_1f = s2["rivals"]["equal_wt_probit"]
    br_1f, ex_1f, ll_pl = s3["rivals"]["plain_llp_tau0"]

    # Over-corrected sides:
    c9_ov, bss_ov = s2["rivals"]["naive_bayes_indep"]
    br_glm, ex_glm = s3["rivals"]["batch_glm"]

    def m_vec(k, c9, br):
        return {"Compute_Peak_Factor": float(k), "Annual_SLA_Exposure_M": float(sla_exp(c9, br))}

    lattice = {
        "S1": m_vec(k_h, c9_g, br_g),
        "S2": m_vec(k_g, c9_h, br_g),
        "S3": m_vec(k_g, c9_g, br_h),
        "S1+S2": m_vec(k_h, c9_h, br_g),
        "S1+S3": m_vec(k_h, c9_g, br_h),
        "S2+S3": m_vec(k_g, c9_h, br_h),
        "S1+S2+S3": m_vec(k_h, c9_h, br_h),
    }

    p_gen, k_gen = s1_rivals["fpca_mp"]
    c9_gen, bss_gen = s2["rivals"]["naive_bayes_indep"]
    br_gen, ex_gen = br_h, ex_h

    p_hdg, k_hdg = s1_rivals["agg"]
    c9_hdg, bss_hdg = s2["rivals"]["avg_log_odds"]
    br_hdg, ex_hdg = br_glm, ex_glm

    p_cut, k_cut = s1_rivals["cut_peaks"]["q75"]
    c9_cut, bss_cut = s2["rivals"]["cut_rivals"]["top6"]
    br_cut, ex_cut = s3["rivals"]["cut_rivals"]["cov_q70"]

    run_routes = {
        "generous": m_vec(k_gen, c9_gen, br_gen),
        "calibrated": {"none": "no shipped archive observes synchronized 2027 peaks, 9-model co-occurring rows, or individual-row settlement labels"},
        "hedge": m_vec(k_hdg, c9_hdg, br_hdg),
        "cutoff": m_vec(k_cut, c9_cut, br_cut),
        "cutoff:q50_top5_q50": m_vec(s1_rivals["cut_peaks"]["q50"][1], s2["rivals"]["cut_rivals"]["top5"][0], s3["rivals"]["cut_rivals"]["cov_q50"][0]),
        "cutoff:q90_top3_q70": m_vec(s1_rivals["cut_peaks"]["q90"][1], s2["rivals"]["cut_rivals"]["top3"][0], s3["rivals"]["cut_rivals"]["cov_q70"][0]),
        "generous:rigid_cc": m_vec(s1_rivals["rigid_cc"][1], c9_r, br_r),
    }

    agg_resid_sd = float(np.sqrt(np.mean((w1["Y_obs"] - np.mean(w1["Y_obs"], axis=0, keepdims=True)) ** 2)))
    falsification = {
        "check": "In-archive cross-grain structural falsification: (1) Step 1 pipeline residual SD vs 2nd-difference noise floor; (2) Step 2 3-model shadow-triple Brier score; (3) Step 3 historical batch marginal log-likelihood",
        "observes_target": False,
        "truth": float(s1_rivals["sig_diff"]),
        "golden": float(s1_primary["sigma"]),
        "rivals": {
            "agg_mean": agg_resid_sd,
            "one_tpl_warping_em": float(sig_1tpl),
        },
    }

    def fl(step_idx, g_val, h_val):
        out = {}
        for k in lattice:
            parts = k.split("+")
            out[k] = float(h_val if f"S{step_idx}" in parts else g_val)
        return out

    print("\n================ ARCH 18 DIAGNOSTIC SUMMARY ================")
    print(f"Step 1 (Warped-FPCA EM): truth={w1['true_peak']:.2f} ({w1['true_kappa']:.3f}x), golden={p_g:.2f} ({k_g:.3f}x), family kappa=[{min(fam_k):.3f}, {max(fam_k):.3f}]")
    print(f"   rivals kappa: agg={k_h:.3f}, spline={k_r:.3f}, fpca_mp={k_gen:.3f}, rigid_cc={s1_rivals['rigid_cc'][1]:.3f}, 1tpl={k_1f:.3f}, raw={k_d:.3f}")
    print(f"   LL gain vs 1-template EM: +{s1_primary['ll'] - ll_1tpl:.0f} nats; sigma golden={s1_primary['sigma']:.2f} vs 1tpl={sig_1tpl:.2f} vs diff_floor={s1_rivals['sig_diff']:.2f}")
    print(f"Step 2 (Partial-Info Probit): truth C9={w2['C9_true']:.4f} (BSS={w2['BSS9_true']:.4f}), golden C9={c9_g:.4f} (BSS={bss_g:.4f}), family C9=[{min(fam_c9):.4f}, {max(fam_c9):.4f}]")
    print(f"   rivals C9: lin={c9_h:.4f}, avg_lo={c9_hdg:.4f}, acc_wt={c9_r:.4f}, eq_wt={c9_1f:.4f}, 3mod={c9_d:.4f}, nb={c9_ov:.4f}")
    print(f"   3-model triple Brier check: emp_opt={s2['f2_check']['emp_opt_brier']:.5f}, pred_opt={s2['f2_check']['pred_opt_brier']:.5f}, lin={s2['f2_check']['lin_brier']:.5f}, nb={s2['f2_check']['nb_brier']:.5f}")
    print(f"Step 3 (Hierarchical LLP): truth br={w3['true_breach']:.2f} (exc={w3['true_excess']:.1f}), golden br={br_g:.2f} (exc={ex_g:.1f}, tau={t3_g:.3f}), family br=[{min(fam_br):.2f}, {max(fam_br):.2f}]")
    print(f"   rivals br: glmm={br_h:.2f} (exc={ex_h:.1f}), 14feat={br_r:.2f} (exc={ex_r:.1f}), glm={br_glm:.2f} (exc={ex_glm:.1f}), cut70={br_cut:.2f}, plain_llp={br_1f:.2f} (exc={ex_1f:.1f}), joined={br_d:.2f}")
    print(f"   LL gain H-LLP vs Batch-Mean GLMM: +{ll3_g - ll_bg:.1f} nats; vs 14-Feat GLMM: +{ll3_g - ll_b14:.1f}; vs Plain LLP: +{ll3_g - ll_pl:.1f}")
    print(f"Combine SLA Exposure (AUD M): truth={exp_truth:.3f}M, golden={exp_g:.3f}M, family=[{min(fam_exp):.3f}, {max(fam_exp):.3f}], lines={RESERVE_LINES}")
    print("============================================================\n")

    spec = {
        "task": "task4",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            "Compute_Peak_Factor": {
                "lines": COMPUTE_LINES,
                "truth": float(w1["true_kappa"]),
                "golden": float(k_g),
                "family": [float(x) for x in fam_k],
                "routes": {
                    "direct": float(k_d),
                    "rigorous": float(k_r),
                    "fpca_mp": float(k_gen),
                    "rigid_cc": float(s1_rivals["rigid_cc"][1]),
                    "one_tpl_em": float(k_1f),
                },
            },
            "Annual_SLA_Exposure_M": {
                "lines": RESERVE_LINES,
                "truth": float(exp_truth),
                "golden": float(exp_g),
                "family": [float(x) for x in fam_exp],
                "routes": {
                    "direct": float(sla_exp(c9_d, br_d)),
                    "rigorous": float(sla_exp(c9_r, br_r)),
                    "linear_plus_glmm": float(sla_exp(c9_h, br_h)),
                    "equal_plus_plain_llp": float(sla_exp(c9_1f, br_1f)),
                },
            },
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Compute_Peak_Factor",
                "said_out_loud": "Pipeline execution profiles experience non-rigid boundary-preserving time warping across two negatively correlated execution stages, so cross-sectional averaging smears the peak while per-curve maxima and single-template alignment stack both stages together.",
                "steps_left": 4,
                "precedents": ["L28", "L08"],
                "sides": {"over": m_vec(k_1f, c9_g, br_g)},
                "one_fact_shortcut": {
                    "members": m_vec(k_1f, c9_g, br_g),
                    "figures": {"F1a_sync_peak_cu": float(p_1f), "F1b_kappa_sync": float(k_1f)},
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Annual_SLA_Exposure_M",
                "said_out_loud": "Nine individually calibrated scoring models with a six-model correlated cluster and three orthogonal specialists were only evaluated in rotating three-model triples, so linear and log-odds averages under-extremize while naive Bayes double-counts shared variance.",
                "steps_left": 4,
                "precedents": ["L08", "L26"],
                "sides": {"over": m_vec(k_g, c9_ov, br_g)},
                "one_fact_shortcut": {
                    "members": m_vec(k_g, c9_1f, br_g),
                    "figures": {"F2a_c9_capture": float(c9_1f), "F2b_bss9_skill": float(bss_1f)},
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "Annual_SLA_Exposure_M",
                "said_out_loud": "Historical settlement batches release only aggregate exception totals alongside individual features with varying within-batch cross-feature correlations across both convex and concave regimes plus latent batch shocks.",
                "steps_left": 4,
                "precedents": ["L28", "L26"],
                "sides": {"over": m_vec(k_g, c9_g, br_1f)},
                "one_fact_shortcut": {
                    "members": m_vec(k_g, c9_g, br_1f),
                    "figures": {"F3a_expected_breaches": float(br_1f), "F3b_expected_excess": float(ex_1f)},
                },
            },
        },
        "lattice": lattice,
        "falsification": falsification,
        "run_routes": run_routes,
        "steps": {
            "Step1": {"title": "Synchronized 2027 peak compute profile via joint amplitude-phase warped FPCA", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Unified 9-model ensemble capture via partial-information probit covariance", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 stress-batch SLA breaches via hierarchical label-proportion MLE", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            {
                "id": "F1a_sync_peak_cu",
                "step": "Step1",
                "weight": 1.0,
                "golden": float(p_g),
                "family": [float(x) for x in fam_p],
                "lattice": fl(1, p_g, p_h),
                "routes": {
                    "direct": float(p_d),
                    "rigorous": float(p_r),
                    "generous": float(p_gen),
                    "hedge": float(p_hdg),
                    "cutoff": float(p_cut),
                    "cutoff:q50_top5_q50": float(s1_rivals["cut_peaks"]["q50"][0]),
                    "cutoff:q90_top3_q70": float(s1_rivals["cut_peaks"]["q90"][0]),
                    "generous:rigid_cc": float(s1_rivals["rigid_cc"][0]),
                },
            },
            {
                "id": "F1b_kappa_sync",
                "step": "Step1",
                "weight": 1.0,
                "member": "Compute_Peak_Factor",
                "routes": {
                    "direct": float(k_d),
                    "rigorous": float(k_r),
                    "generous": float(k_gen),
                    "hedge": float(k_hdg),
                    "cutoff": float(k_cut),
                    "cutoff:q50_top5_q50": float(s1_rivals["cut_peaks"]["q50"][1]),
                    "cutoff:q90_top3_q70": float(s1_rivals["cut_peaks"]["q90"][1]),
                    "generous:rigid_cc": float(s1_rivals["rigid_cc"][1]),
                },
            },
            {
                "id": "F2a_c9_capture",
                "step": "Step2",
                "weight": 1.0,
                "golden": float(c9_g),
                "family": [float(x) for x in fam_c9],
                "lattice": fl(2, c9_g, c9_h),
                "routes": {
                    "direct": float(c9_d),
                    "rigorous": float(c9_r),
                    "generous": float(c9_gen),
                    "hedge": float(c9_hdg),
                    "cutoff": float(c9_cut),
                    "cutoff:q50_top5_q50": float(s2["rivals"]["cut_rivals"]["top5"][0]),
                    "cutoff:q90_top3_q70": float(s2["rivals"]["cut_rivals"]["top3"][0]),
                    "generous:rigid_cc": float(c9_r),
                },
            },
            {
                "id": "F2b_bss9_skill",
                "step": "Step2",
                "weight": 1.0,
                "golden": float(bss_g),
                "family": [float(x) for x in fam_bss],
                "lattice": fl(2, bss_g, bss_h),
                "routes": {
                    "direct": float(bss_d),
                    "rigorous": float(bss_r),
                    "generous": float(bss_gen),
                    "hedge": float(bss_hdg),
                    "cutoff": float(bss_cut),
                    "cutoff:q50_top5_q50": float(s2["rivals"]["cut_rivals"]["top5"][1]),
                    "cutoff:q90_top3_q70": float(s2["rivals"]["cut_rivals"]["top3"][1]),
                    "generous:rigid_cc": float(bss_r),
                },
            },
            {
                "id": "F3a_expected_breaches",
                "step": "Step3",
                "weight": 1.0,
                "golden": float(br_g),
                "family": [float(x) for x in fam_br],
                "lattice": fl(3, br_g, br_h),
                "routes": {
                    "direct": float(br_d),
                    "rigorous": float(br_r),
                    "generous": float(br_gen),
                    "hedge": float(br_hdg),
                    "cutoff": float(br_cut),
                    "cutoff:q50_top5_q50": float(s3["rivals"]["cut_rivals"]["cov_q50"][0]),
                    "cutoff:q90_top3_q70": float(s3["rivals"]["cut_rivals"]["cov_q70"][0]),
                    "generous:rigid_cc": float(br_r),
                },
            },
            {
                "id": "F3b_expected_excess",
                "step": "Step3",
                "weight": 1.0,
                "golden": float(ex_g),
                "family": [float(x) for x in fam_ex],
                "lattice": fl(3, ex_g, ex_h),
                "routes": {
                    "direct": float(ex_d),
                    "rigorous": float(ex_r),
                    "generous": float(ex_gen),
                    "hedge": float(ex_hdg),
                    "cutoff": float(ex_cut),
                    "cutoff:q50_top5_q50": float(s3["rivals"]["cut_rivals"]["cov_q50"][1]),
                    "cutoff:q90_top3_q70": float(s3["rivals"]["cut_rivals"]["cov_q70"][1]),
                    "generous:rigid_cc": float(ex_r),
                },
            },
        ],
    }

    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
