#!/usr/bin/env python3
"""
Architecture 19 core proof for task4 (General Statistics & Data Science /
Bayesian Modeling & Posterior Inference / Forecasting).

World: Yarra Predictive Systems Pty Ltd (Melbourne, Australia, AUD)
2027 MERIDIAN-9 Automated Settlement Screening Rollout & Reserve Mandate
under Statistical Assurance Policy SAP-2027.

Three completely independent, operator-level statistical pillars:
  S1 (Step 1, axis=when, 25 pts -- live-proven L166 from Arch 18):
     Joint Amplitude-Phase Warped-FPCA EM Registration on 1,600 noisy
     non-rigidly warped two-stage pipeline compute profiles (T=60).
  S2 (Step 2, axis=who, 25 pts -- virgin):
     Preferential Continuous-Time Sampling Deconvolution via Exact
     Full-Path Killed-Generator Feynman-Kac OU MLE across 800 adaptive
     telemetry streams (160h window) whose Poisson reporting rate rises
     exponentially with the latent risk state.
  S3 (Step 3, axis=what, 25 pts -- virgin):
     Non-Minimum-Phase Causal Ramp-Up Buffer Blind Deconvolution on
     20,000 consecutive 15-minute buffered clearing intervals produced by
     a load-conserving 4-tap ramp-up release buffer with skewed Gamma
     unbuffered burst arrivals (all 3 MA roots outside the unit circle).

Decision (non-additive 2-axis Operating Mandate, 15 pts):
  - Compute_Peak_Factor (kappa_sync vs [2.00, 2.95]): Band 1 = Burst-Elastic (CP-1)
  - Annual_SLA_Exposure_M (162.0 * P_stat * E_burst_excess vs [5.40, 7.75]):
    Band 1 = Tier-2 Elevated SLA Reserve (RT-2, AUD 7.5M funded) -> AUTHORIZED
"""
import os
import sys

import numpy as np
from scipy import linalg, optimize, special, stats
from scipy.interpolate import BSpline, UnivariateSpline

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED_W1 = 18604  # Preserve exact live-proven Arch 18 Step 1 world (L166)
SEED_W2 = 19301  # Virgin Arch 19 Step 2 preferential CT-OU world
SEED_W3 = 19302  # Virgin Arch 19 Step 3 causal ramp-up NMP world

EXPOSURE_MULT_M = 178.0  # 20,000 annual peak 15-min windows * AUD 8,900 (0.0089M) per excess CU-window
COMPUTE_LINES = [2.00, 2.95]  # <2.00 Standard, [2.00, 2.95) Burst-Elastic, >=2.95 Dedicated-Peak
RESERVE_LINES = [5.40, 7.75]  # <5.40 Tier-1 (5.0M), [5.40, 7.75) Tier-2 (7.5M), >=7.75 Tier-3 Containment


# ==============================================================================
# STEP 1 WORLD & ESTIMATORS: Joint Amplitude-Phase Warped-FPCA Registration
# ==============================================================================
def simulate_world1(seed=SEED_W1 + 1):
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


def _make_rbf_basis(n_basis, bw_mult=1.10, extended=False):
    knots = np.linspace(-0.08, 1.08, n_basis) if extended else np.linspace(0.0, 1.0, n_basis)
    bw = ((knots[-1] - knots[0]) / (n_basis - 1)) * bw_mult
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
    free_prior=False,
    extended_rbf=False,
):
    N1, T1 = Y_obs.shape
    d2 = Y_obs[:, 2:] - 2.0 * Y_obs[:, 1:-1] + Y_obs[:, :-2]
    sig_diff = float(np.sqrt(np.mean(d2 ** 2) / 6.0))

    if basis_kind == "rbf":
        eval_b, P_mat = _make_rbf_basis(n_basis, extended=extended_rbf)
    elif basis_kind == "bspline":
        eval_b, P_mat = _make_bspline_basis(n_basis)
    elif basis_kind == "cosine":
        eval_b, P_mat = _make_cosine_basis(n_basis)
    else:
        raise ValueError(basis_kind)

    c_g = np.linspace(-2.2, 2.2, n_c)
    if warp_family == "power":
        la_g = np.linspace(-2.3, 2.3, n_la)
    elif warp_family == "power_wide":
        la_g = np.linspace(-2.6, 2.6, n_la)
    elif warp_family == "logit":
        la_g = np.linspace(-2.6, 2.6, n_la)
    else:
        raise ValueError(warp_family)

    LA_m, C_m = np.meshgrid(la_g, c_g, indexing="ij")
    la_f = LA_m.ravel()
    c_f = C_m.ravel()
    pts = np.column_stack([la_f, c_f])

    if warp_family in ("power", "power_wide"):
        S_grid = np.power(t_grid[None, :], np.exp(la_f)[:, None])
    else:
        # Boundary-preserving logit-shift warp: s(t) = expit(logit(t) + la) with endpoints pinned
        tc = np.clip(t_grid, 1e-6, 1.0 - 1e-6)
        S_grid = special.expit(special.logit(tc)[None, :] + la_f[:, None])
        S_grid[:, 0] = 0.0
        S_grid[:, -1] = 1.0

    Phi = eval_b(S_grid)
    nb = Phi.shape[2]

    init_mu_fn = (
        55.0
        + 145.0 * np.exp(-0.5 * ((s_dense - 0.25) / 0.06) ** 2)
        + 155.0 * np.exp(-0.5 * ((s_dense - 0.75) / 0.06) ** 2)
    )
    init_psi_fn = (
        105.0 * np.exp(-0.5 * ((s_dense - 0.25) / 0.06) ** 2)
        - 105.0 * np.exp(-0.5 * ((s_dense - 0.75) / 0.06) ** 2)
    )
    B_d = eval_b(s_dense)
    BtB = B_d.T @ B_d + 1e-3 * np.eye(nb)
    th_mu = np.linalg.solve(BtB, B_d.T @ init_mu_fn)
    th_psi = np.linalg.solve(BtB, B_d.T @ init_psi_fn)

    sig2 = sig_diff ** 2
    pm = np.array([0.0, 0.0])
    pc = np.array([[0.75 ** 2, 0.0], [0.0, 1.0]])
    lp_free = -0.5 * (la_f / 0.75) ** 2 - 0.5 * (c_f ** 2)
    lp_free -= special.logsumexp(lp_free)
    yn = np.sum(Y_obs ** 2, axis=1, keepdims=True)
    ll_tot = -1e18

    for _ in range(n_iter):
        Gp = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        gn = np.sum(Gp ** 2, axis=1)[None, :]
        ll = -0.5 * (yn + gn - 2.0 * (Y_obs @ Gp.T)) / sig2
        if free_prior:
            lp = lp_free
        else:
            df = pts - pm
            inv_pc = np.linalg.inv(pc)
            lp = -0.5 * np.einsum("mi,ij,mj->m", df, inv_pc, df)
            lp -= special.logsumexp(lp)
        lpo = ll + lp[None, :]
        ll_tot = float(np.sum(special.logsumexp(lpo, axis=1)) - 0.5 * N1 * T1 * np.log(2.0 * np.pi * sig2))
        lpo -= special.logsumexp(lpo, axis=1, keepdims=True)
        W = np.exp(lpo)
        wm = np.mean(W, axis=0)
        if free_prior:
            lp_free = np.log(np.maximum(wm, 1e-12))
            lp_free -= special.logsumexp(lp_free)
        else:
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
    return {
        "peak": peak,
        "kappa": peak / float(np.mean(Y_obs)),
        "sigma": float(np.sqrt(sig2)),
        "ll": ll_tot,
        "sd_la": float(np.sqrt(pc[0, 0])),
    }


def fit_parametric_2bump_em(Y_obs, t_grid, s_dense):
    N1, T1 = Y_obs.shape
    la_g = np.linspace(-2.3, 2.3, 31)
    c_g = np.linspace(-2.2, 2.2, 11)
    LA_m, C_m = np.meshgrid(la_g, c_g, indexing="ij")
    la_f = LA_m.ravel()
    c_f = C_m.ravel()
    S_grid = np.power(t_grid[None, :], np.exp(la_f)[:, None])
    yn = np.sum(Y_obs ** 2, axis=1, keepdims=True)
    s1, w1, s2, w2 = 0.25, 0.045, 0.75, 0.045

    def eval_design(S):
        return np.stack(
            [
                np.ones_like(S),
                np.exp(-0.5 * ((S - s1) / w1) ** 2),
                np.exp(-0.5 * ((S - s2) / w2) ** 2),
            ],
            axis=-1,
        )

    Phi = eval_design(S_grid)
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

    B_d = eval_design(s_dense)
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
    fpca_mp = float(
        np.mean(np.max(np.mean(Y_obs, axis=0, keepdims=True) + (U[:, :k_mp] * sv[:k_mp]) @ Vt[:k_mp, :], axis=1))
    )

    # Live-observed Response-1 failure mode (L166): local peak-centered alignment around each run's argmax
    steps_arr = np.arange(T1, dtype=float)
    offs = np.arange(-12.0, 12.25, 0.25)
    aligned_loc = []
    for i in range(N1):
        yi = Y_obs[i]
        # Smooth slightly to locate primary peak center accurately
        y_sm = np.convolve(yi, np.array([0.2, 0.6, 0.2]), mode="same")
        k0 = int(np.argmax(y_sm))
        # Quadratic peak refinement around k0
        if 0 < k0 < T1 - 1:
            denom = 2.0 * (y_sm[k0 - 1] - 2.0 * y_sm[k0] + y_sm[k0 + 1])
            c0 = k0 + (y_sm[k0 - 1] - y_sm[k0 + 1]) / denom if abs(denom) > 1e-8 else float(k0)
        else:
            c0 = float(k0)
        if y_sm[k0] - 48.0 > 100.0:
            aligned_loc.append(np.interp(c0 + offs, steps_arr, yi, left=np.nan, right=np.nan))
    local_peak_cu = float(np.nanmax(np.nanmean(np.array(aligned_loc), axis=0)))

    # Iterative rigid cross-correlation shift alignment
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

    # One-template elastic warping EM (one-fact shortcut)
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
        cut_peaks[f"q{int(q_cut * 100)}"] = float(np.max(np.mean(sub, axis=0)))

    return {
        "agg": (agg_peak, agg_peak / obs_mean),
        "raw_max": (raw_max, raw_max / obs_mean),
        "spline_max": (sp_max, sp_max / obs_mean),
        "fpca_mp": (fpca_mp, fpca_mp / obs_mean),
        "local_peak_reg": (local_peak_cu, local_peak_cu / obs_mean),
        "rigid_cc": (cc_peak, cc_peak / obs_mean),
        "one_tpl": (peak_1tpl, peak_1tpl / obs_mean, float(np.sqrt(s2_1)), ll_1tpl),
        "cut_peaks": {k: (v, v / obs_mean) for k, v in cut_peaks.items()},
        "sig_diff": sig_diff,
    }


# ==============================================================================
# STEP 2 WORLD & ESTIMATORS: Preferential Continuous-Time Killed-OU Feynman-Kac
# ==============================================================================
C2_THR = 1.40


def _norm_exceed_and_excess(mu, sd, c=C2_THR):
    z = (c - mu) / sd
    sf = float(stats.norm.sf(z))
    ex = float(sd * (stats.norm.pdf(z) - z * sf))
    return sf, ex


def simulate_world2(seed=SEED_W2):
    rng = np.random.default_rng(seed)
    theta = 1.45  # mean-reversion rate per hour
    mu = 0.0
    sd_stat = 1.0
    lam0 = 0.042  # baseline polling rate at x=0 (per hour)
    gamma = 1.40  # state-dependent polling elasticity
    lam_cap = 8.0  # physical heartbeat ceiling (per hour)
    M_streams = 800
    T_horizon = 160.0
    dt = 0.01
    n_steps = int(T_horizon / dt)
    phi = np.exp(-theta * dt)
    step_sd = sd_stat * np.sqrt(1.0 - phi ** 2)

    p_true, ex_true = _norm_exceed_and_excess(mu, sd_stat, C2_THR)

    stream_ts, stream_xs = [], []
    all_x, all_xp, all_dt = [], [], []
    first_x, first_t, last_x, last_rem = [], [], [], []
    zero_obs_streams = 0
    stream_rates, stream_exc = [], []
    locf_p_num = locf_ex_num = locf_den = 0.0
    trap_p_num = trap_ex_num = trap_den = 0.0
    grid_vals = []

    for b0 in range(0, M_streams, 100):
        B = min(100, M_streams - b0)
        xs = np.empty((B, n_steps))
        x = rng.normal(mu, sd_stat, size=B)
        eps = rng.normal(0.0, step_sd, size=(B, n_steps))
        for k in range(n_steps):
            x = mu + phi * (x - mu) + eps[:, k]
            xs[:, k] = x
        lams = np.minimum(lam_cap, lam0 * np.exp(np.clip(gamma * xs, -20.0, 20.0)))
        fires = rng.random((B, n_steps)) < (1.0 - np.exp(-lams * dt))
        for s in range(B):
            idx = np.where(fires[s])[0]
            if len(idx) == 0:
                zero_obs_streams += 1
                stream_ts.append(np.array([], dtype=float))
                stream_xs.append(np.array([], dtype=float))
                continue
            ts = (idx + 0.5) * dt
            vals = xs[s, idx]
            stream_ts.append(ts)
            stream_xs.append(vals)
            first_t.append(ts[0])
            first_x.append(vals[0])
            last_x.append(vals[-1])
            last_rem.append(T_horizon - ts[-1])
            stream_rates.append(float(np.mean(vals > C2_THR)))
            stream_exc.append(float(np.mean(np.maximum(0.0, vals - C2_THR))))
            if len(idx) >= 2:
                dts = np.diff(ts)
                ind_p = (vals[:-1] > C2_THR).astype(float)
                ind_c = (vals[1:] > C2_THR).astype(float)
                exc_p = np.maximum(0.0, vals[:-1] - C2_THR)
                exc_c = np.maximum(0.0, vals[1:] - C2_THR)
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
        "M_streams": M_streams,
        "T_horizon": T_horizon,
        "stream_ts": stream_ts,
        "stream_xs": stream_xs,
        "all_x": all_x,
        "all_xp": all_xp,
        "all_dt": all_dt,
        "first_x": first_x,
        "first_t": first_t,
        "last_x": last_x,
        "last_rem": last_rem,
        "obs_all": obs_all,
        "zero_obs_streams": zero_obs_streams,
        "p_true": p_true,
        "ex_true": ex_true,
        "true_params": (mu, theta, sd_stat, lam0, gamma, lam_cap),
        "rivals_pre": {
            "raw_emp": (float(np.mean(obs_all > C2_THR)), float(np.mean(np.maximum(0.0, obs_all - C2_THR)))),
            "stream_mean": (float(np.mean(stream_rates)), float(np.mean(stream_exc))),
            "locf_gap": (locf_p_num / locf_den, locf_ex_num / locf_den),
            "trapezoid": (trap_p_num / trap_den, trap_ex_num / trap_den),
            "hourly_interp": (float(np.mean(grid_all > C2_THR)), float(np.mean(np.maximum(0.0, grid_all - C2_THR)))),
        },
    }


def fit_fk_killed_ou(
    w2,
    G=75,
    x_lo=-4.8,
    x_hi=5.6,
    include_boundaries=True,
    cap=None,
    lam_form="exp",
    min_dt=0.0,
    x_init=None,
):
    all_x, all_xp, all_dt = w2["all_x"], w2["all_xp"], w2["all_dt"]
    if min_dt > 0.0:
        keep = all_dt >= min_dt
        all_x, all_xp, all_dt = all_x[keep], all_xp[keep], all_dt[keep]
    first_x, first_t = w2["first_x"], w2["first_t"]
    last_x, last_rem = w2["last_x"], w2["last_rem"]
    zero_obs = w2["zero_obs_streams"]
    T_hor = w2["T_horizon"]

    grid = np.linspace(x_lo, x_hi, G)
    h = grid[1] - grid[0]
    ip = np.clip(np.round((all_xp - x_lo) / h).astype(int), 0, G - 1)
    ic = np.clip(np.round((all_x - x_lo) / h).astype(int), 0, G - 1)
    if0 = np.clip(np.round((first_x - x_lo) / h).astype(int), 0, G - 1)
    ilast = np.clip(np.round((last_x - x_lo) / h).astype(int), 0, G - 1)

    def eval_lam(p_lam):
        if lam_form == "exp":
            l0 = np.exp(p_lam[0])
            g1 = p_lam[1]
            raw = l0 * np.exp(np.clip(g1 * grid, -20.0, 20.0))
            return raw if cap is None else np.minimum(cap, raw)
        elif lam_form == "quad":
            l0 = np.exp(p_lam[0])
            g1, g2 = p_lam[1], p_lam[2]
            raw = l0 * np.exp(np.clip(g1 * grid + g2 * (grid ** 2), -20.0, 12.0))
            return np.minimum(25.0, raw)
        elif lam_form == "softplus":
            l0 = np.exp(p_lam[0])
            g1 = p_lam[1]
            c_s = cap if cap is not None else 10.0
            raw = l0 * np.exp(np.clip(g1 * grid, -20.0, 20.0))
            return c_s * raw / (c_s + raw)
        raise ValueError(lam_form)

    def nll(p):
        m_, lt, ls = p[0], p[1], p[2]
        if abs(m_) > 4.0 or lt < -4.0 or lt > 4.0 or ls < -2.5 or ls > 2.5:
            return 1e12
        th = np.exp(lt)
        sd = np.exp(ls)
        lpi = -0.5 * ((grid - m_) / sd) ** 2
        lpi -= np.max(lpi)
        pi = np.exp(lpi)
        pi /= pi.sum()
        spi = np.sqrt(pi)
        Dr = th * (sd ** 2) / (h ** 2)
        rup = np.exp(0.5 * (lpi[1:] - lpi[:-1]))
        qup = Dr * rup
        qdn = Dr / rup
        dq = np.zeros(G)
        dq[:-1] -= qup
        dq[1:] -= qdn
        lam_g = eval_lam(p[3:])
        ev, evec = linalg.eigh_tridiagonal(dq - lam_g, np.full(G - 1, Dr))
        tot = 0.0
        for st in range(0, len(all_dt), 5000):
            ed = min(len(all_dt), st + 5000)
            ex = np.exp(all_dt[st:ed, None] * ev[None, :])
            kern = np.sum(evec[ip[st:ed]] * evec[ic[st:ed]] * ex, axis=1)
            dens = (spi[ic[st:ed]] / np.maximum(1e-300, spi[ip[st:ed]])) * kern * (lam_g[ic[st:ed]] / h)
            tot -= float(np.sum(np.log(np.maximum(1e-300, dens))))
        if include_boundaries:
            c_pi = spi @ evec
            ex0 = np.exp(first_t[:, None] * ev[None, :])
            k0 = np.sum((c_pi[None, :] * evec[if0]) * ex0, axis=1)
            d0 = spi[if0] * k0 * (lam_g[if0] / h)
            tot -= float(np.sum(np.log(np.maximum(1e-300, d0))))
            exr = np.exp(last_rem[:, None] * ev[None, :])
            kr = np.sum((evec[ilast] * c_pi[None, :]) * exr, axis=1)
            sr = kr / np.maximum(1e-300, spi[ilast])
            tot -= float(np.sum(np.log(np.maximum(1e-300, sr))))
            if zero_obs > 0:
                s_zero = float(np.sum((c_pi ** 2) * np.exp(ev * T_hor)))
                tot -= zero_obs * np.log(max(1e-300, s_zero))
        return tot

    if x_init is None:
        if lam_form == "quad":
            x_init = np.array([0.02, 0.35, 0.0, -3.15, 1.38, 0.0])
        else:
            x_init = np.array([0.02, 0.35, 0.0, -3.15, 1.38])
    res = optimize.minimize(
        nll,
        x_init,
        method="L-BFGS-B",
        options={"ftol": 1e-9, "gtol": 1e-3, "maxiter": 40},
    )
    mf, thf, sdf = float(res.x[0]), float(np.exp(res.x[1])), float(np.exp(res.x[2]))
    pf, exf = _norm_exceed_and_excess(mf, sdf, C2_THR)
    return {
        "mu": mf,
        "theta": thf,
        "sd": sdf,
        "lam0": float(np.exp(res.x[3])),
        "gamma": float(res.x[4]),
        "p_stat": pf,
        "ex_stat": exf,
        "ll": float(-res.fun),
        "x_opt": res.x,
    }


def _eval_nonpref_ou_joint_ll(w2, mf, thf, sdf):
    """Exact full-path joint log-likelihood of non-preferential OU + constant Poisson rate."""
    all_x, all_xp, all_dt = w2["all_x"], w2["all_xp"], w2["all_dt"]
    first_x = w2["first_x"]
    n_obs = len(w2["obs_all"])
    tot_time = w2["M_streams"] * w2["T_horizon"]
    lam_const = n_obs / tot_time
    # Poisson point-process LL = n_obs * log(lam_const) - lam_const * tot_time
    ll_pp = n_obs * np.log(lam_const) - lam_const * tot_time
    # OU initial + transition LL
    ll_x0 = float(np.sum(stats.norm.logpdf(first_x, loc=mf, scale=sdf)))
    phi = np.exp(-thf * all_dt)
    cond_mu = mf + phi * (all_xp - mf)
    cond_sd = sdf * np.sqrt(np.maximum(1e-12, 1.0 - phi ** 2))
    ll_tr = float(np.sum(stats.norm.logpdf(all_x, loc=cond_mu, scale=cond_sd)))
    return float(ll_pp + ll_x0 + ll_tr)


def fit_step2_all(w2):
    # Primary: Uncapped full-path Feynman-Kac Killed-OU MLE (G=75) -- zero polling-cap knowledge needed!
    prim = fit_fk_killed_ou(w2, G=75, include_boundaries=True, cap=None)
    x0 = prim["x_opt"]
    variants = [("fk_full_G75_uncapped", prim["p_stat"], prim["ex_stat"])]

    for label, kw in [
        ("fk_full_G55_uncapped", dict(G=55, include_boundaries=True, cap=None, x_init=x0)),
        ("fk_full_G95_uncapped", dict(G=95, include_boundaries=True, cap=None, x_init=x0)),
        ("fk_full_G115_uncapped", dict(G=115, include_boundaries=True, cap=None, x_init=x0)),
        ("fk_full_cap8", dict(G=75, include_boundaries=True, cap=8.0, x_init=x0)),
        ("fk_full_cap12", dict(G=75, include_boundaries=True, cap=12.0, x_init=x0)),
        ("fk_full_cap6", dict(G=75, include_boundaries=True, cap=6.0, x_init=x0)),
        ("fk_full_wide_dom", dict(G=85, x_lo=-5.5, x_hi=6.5, include_boundaries=True, cap=None, x_init=x0)),
        ("fk_full_narrow_dom", dict(G=65, x_lo=-4.2, x_hi=5.0, include_boundaries=True, cap=None, x_init=x0)),
        ("fk_trans_only_G75", dict(G=75, include_boundaries=False, cap=None, x_init=x0)),
        ("fk_softplus_cap10", dict(G=75, include_boundaries=True, cap=10.0, lam_form="softplus", x_init=x0)),
        ("fk_quad_lam", dict(G=75, include_boundaries=True, cap=None, lam_form="quad", x_init=np.append(x0, 0.0))),
        ("fk_trim_dt015", dict(G=75, include_boundaries=True, cap=None, min_dt=0.015, x_init=x0)),
    ]:
        rv = fit_fk_killed_ou(w2, **kw)
        variants.append((label, rv["p_stat"], rv["ex_stat"]))

    # Rival 1: Standard non-preferential CT-OU exact transition MLE
    all_x, all_xp, all_dt = w2["all_x"], w2["all_xp"], w2["all_dt"]

    def nll_ou(p):
        m_, lt, ls = p
        th, sd = np.exp(lt), np.exp(ls)
        phi = np.exp(-th * all_dt)
        cm = m_ + phi * (all_xp - m_)
        csd = sd * np.sqrt(np.maximum(1e-12, 1.0 - phi ** 2))
        return -float(np.sum(stats.norm.logpdf(all_x, loc=cm, scale=csd)))

    r_ou = optimize.minimize(nll_ou, [1.0, 0.2, 0.0], method="BFGS")
    ou_m, ou_th, ou_sd = float(r_ou.x[0]), float(np.exp(r_ou.x[1])), float(np.exp(r_ou.x[2]))
    ou_p, ou_ex = _norm_exceed_and_excess(ou_m, ou_sd, C2_THR)
    ll_ou_joint = _eval_nonpref_ou_joint_ll(w2, ou_m, ou_th, ou_sd)

    # Rival 2 (One-fact shortcut): Naive Exponential/Cox gap-intensity regression + Inverse-Intensity Weighting (IIW)
    def fit_censored_iiw(tau_c=None):
        if tau_c is None:
            dt_use = all_dt
            ev_use = np.ones_like(all_dt)
        else:
            dt_use = np.minimum(all_dt, tau_c)
            ev_use = (all_dt <= tau_c).astype(float)

        def nll_exp(p):
            lr = p[0] + p[1] * all_xp
            r = np.exp(np.clip(lr, -15.0, 15.0))
            return -float(np.sum(ev_use * lr - r * dt_use))

        re = optimize.minimize(nll_exp, [-1.5, 0.4], method="BFGS")
        g_hat = float(re.x[1])
        obs = w2["obs_all"]
        w = np.exp(-np.clip(g_hat * obs, -12.0, 12.0))
        w /= np.sum(w)
        return float(np.sum(w * (obs > C2_THR))), float(np.sum(w * np.maximum(0.0, obs - C2_THR))), g_hat

    iiw_naive = fit_censored_iiw(None)
    iiw_10h = fit_censored_iiw(1.0)
    iiw_05h = fit_censored_iiw(0.5)
    iiw_01h = fit_censored_iiw(0.1)

    # Cutoff rivals: filtering out rapid-polling bursts (keeping only sparse-gap observations dt >= quantile)
    cut_rivals = {}
    for q in (0.75, 0.85, 0.90):
        thr_dt = float(np.quantile(all_dt, q))
        sub_x = all_x[all_dt >= thr_dt]
        cut_rivals[f"dt_q{int(q * 100)}"] = (
            float(np.mean(sub_x > C2_THR)),
            float(np.mean(np.maximum(0.0, sub_x - C2_THR))),
        )

    # Over-corrected IIW (assuming aggressive quadratic / steep gamma=2.1 inverse weighting)
    obs = w2["obs_all"]
    w_ov = np.exp(-np.clip(2.1 * obs, -15.0, 15.0))
    w_ov /= np.sum(w_ov)
    over_iiw = (float(np.sum(w_ov * (obs > C2_THR))), float(np.sum(w_ov * np.maximum(0.0, obs - C2_THR))))

    rivals = dict(w2["rivals_pre"])
    rivals.update(
        {
            "naive_ou_mle": (ou_p, ou_ex, ou_m, ou_th, ou_sd, ll_ou_joint),
            "naive_cox_iiw": iiw_naive,
            "short_gap_iiw_10h": iiw_10h,
            "short_gap_iiw_05h": iiw_05h,
            "short_gap_iiw_01h": iiw_01h,
            "over_iiw": over_iiw,
            "cut_rivals": cut_rivals,
        }
    )

    return {
        "golden": prim,
        "variants": variants,
        "rivals": rivals,
        "ll_gain_vs_ou": prim["ll"] - ll_ou_joint,
    }


# ==============================================================================
# STEP 3 WORLD & ESTIMATORS: 4-Tap Causal Ramp-Up NMP Buffer Blind Deconvolution
# ==============================================================================
C3_THR = 405.0
BASE3 = 260.0
H3_TRUE = np.array([0.05, 0.14, 0.29, 0.52])


def _gamma_exceed_and_excess(loc, k, scale, c=C3_THR):
    a = max(0.0, c - loc)
    p = float(stats.gamma.sf(a, a=k, scale=scale))
    ex = float(k * scale * stats.gamma.sf(a, a=k + 1.0, scale=scale) - a * p)
    return p, ex


def simulate_world3(seed=SEED_W3):
    rng = np.random.default_rng(seed)
    T = 20000
    h_true = H3_TRUE / H3_TRUE.sum()
    shape_k = 0.50
    scale_th = 45.0
    L = len(h_true)
    X_all = BASE3 + rng.gamma(shape_k, scale_th, size=T + 60)
    Y = np.zeros(T)
    for j in range(L):
        Y += h_true[j] * X_all[L - 1 - j : L - 1 - j + T]
    X_true = X_all[L - 1 : L - 1 + T]

    p_true, ex_true = _gamma_exceed_and_excess(BASE3, shape_k, scale_th, C3_THR)
    return {
        "Y": Y,
        "X_true": X_true,
        "h_true": h_true,
        "T": T,
        "p_true": p_true,
        "ex_true": ex_true,
        "p_emp_true": float(np.mean(X_true > C3_THR)),
        "ex_emp_true": float(np.mean(np.maximum(0.0, X_true - C3_THR))),
    }


def _deconvolve_fft(Y, h, trim=100):
    T = len(Y)
    Hf = np.fft.rfft(h, n=T)
    X = np.fft.irfft(np.fft.rfft(Y) / Hf, n=T)
    return X[trim:-trim] if trim > 0 else X


def _deconvolve_bwd(Y, h, trim=100):
    """Exact backward time-domain recursion for pure maximum-phase causal filter (zero FFT)."""
    # Y_t = h[0]*X_t + h[1]*X_{t-1} + h[2]*X_{t-2} + h[3]*X_{t-3}
    # => X_s = (Y_{s+3} - h[0]*X_{s+3} - h[1]*X_{s+2} - h[2]*X_{s+1}) / h[3]
    T = len(Y)
    L = len(h)
    X = np.full(T, float(np.mean(Y)))
    h_last = h[-1]
    for s in range(T - L, -1, -1):
        acc = Y[s + L - 1]
        for j in range(L - 1):
            acc -= h[j] * X[s + L - 1 - j]
        X[s] = acc / h_last
    return X[trim:-trim] if trim > 0 else X


def _spectral_factors_from_sample_acf(Y, q=3):
    """Factorize sample autocovariance polynomial R(z) into all 4 real unit-sum spectral factors."""
    Yc = Y - np.mean(Y)
    T = len(Y)
    acov = np.array([float(np.dot(Yc[: T - k], Yc[k:]) / T) for k in range(q + 1)])
    # Laurent polynomial P(z) = acov[q]*z^{2q} + ... + acov[0]*z^q + ... + acov[q]
    poly = np.concatenate([acov[:0:-1], acov])
    rts = np.roots(poly)
    # Roots come in reciprocal pairs (r, 1/r); take the q roots strictly inside the unit circle for min-phase!
    inside = [r for r in rts if abs(r) < 1.0]
    inside.sort(key=lambda z: (abs(z.imag), z.real))
    # Group real root and conjugate pair
    real_r = [r.real for r in inside if abs(r.imag) < 1e-6]
    cplx_r = [r for r in inside if abs(r.imag) >= 1e-6]
    # Keep one representative of conjugate pair
    cplx_pair = [cplx_r[0], np.conj(cplx_r[0])] if len(cplx_r) >= 2 else []

    def make_h(roots_list):
        c = np.real(np.poly(roots_list))
        c = c / np.sum(c)
        return c

    h_min = make_h(real_r + cplx_pair)
    h_max = make_h([1.0 / r for r in real_r] + [1.0 / r for r in cplx_pair])
    h_mix1 = make_h([1.0 / r for r in real_r] + cplx_pair)  # real root flipped only
    h_mix2 = make_h(real_r + [1.0 / r for r in cplx_pair])  # complex pair flipped only
    return {"min": h_min, "max": h_max, "mix1": h_mix1, "mix2": h_mix2}


def _fit_free_h_nmp_mle(Y, dist_kind="gamma", L=4, trim=100, h_init=None):
    """Exact frequency-domain Jacobian non-Gaussian MLE over unit-sum causal FIR filters h."""
    T = len(Y)
    Y_fft = np.fft.rfft(Y)
    T_eff = T - 2 * trim
    if h_init is None:
        h_init = np.linspace(0.08, 0.48, L)
        h_init /= h_init.sum()
    u_init = np.log(np.maximum(h_init[1:], 1e-4) / max(h_init[0], 1e-4))

    def unpack_h(u_rest):
        u = np.concatenate([[0.0], u_rest])
        u -= np.max(u)
        h = np.exp(u)
        return h / np.sum(h)

    def log_jac(Hf):
        # Exact stationary Jacobian for circular FFT deconvolution: -T_eff * mean(log |H(w)|)
        # Note: rfft has DC and Nyquist once, interior frequencies twice
        la = np.log(np.maximum(np.abs(Hf), 1e-12))
        if T % 2 == 0:
            mean_la = (la[0] + la[-1] + 2.0 * np.sum(la[1:-1])) / T
        else:
            mean_la = (la[0] + 2.0 * np.sum(la[1:])) / T
        return -T_eff * float(mean_la)

    if dist_kind == "gamma":
        def nll(params):
            h = unpack_h(params[: L - 1])
            Hf = np.fft.rfft(h, n=T)
            if np.min(np.abs(Hf)) < 1e-4:
                return 1e12
            X = np.fft.irfft(Y_fft / Hf, n=T)[trim:-trim]
            loc = params[L - 1]
            k = np.exp(np.clip(params[L], -4.0, 4.0))
            sc = np.exp(np.clip(params[L + 1], -4.0, 6.0))
            z = X - loc
            z_min = float(np.min(z))
            if z_min <= 1e-4:
                return 1e12 + 1e5 * (1e-4 - z_min)
            ll = float(np.sum((k - 1.0) * np.log(z) - z / sc) - T_eff * (k * np.log(sc) + special.gammaln(k))) + log_jac(Hf)
            return -ll

        X0 = _deconvolve_fft(Y, h_init, trim=trim)
        loc0 = float(np.min(X0)) - 2.0
        p0 = np.concatenate([u_init, [loc0, np.log(0.55), np.log(42.0)]])
        r = optimize.minimize(nll, p0, method="Nelder-Mead", options={"maxiter": 600, "xatol": 1e-4, "fatol": 1e-3})
        r = optimize.minimize(nll, r.x, method="L-BFGS-B", options={"ftol": 1e-10, "gtol": 1e-3, "maxiter": 40})
        h_hat = unpack_h(r.x[: L - 1])
        X_hat = _deconvolve_fft(Y, h_hat, trim=trim)
        loc_h, k_h, sc_h = float(r.x[L - 1]), float(np.exp(r.x[L])), float(np.exp(r.x[L + 1]))
        p_par, ex_par = _gamma_exceed_and_excess(loc_h, k_h, sc_h, C3_THR)
        return {
            "h": h_hat,
            "X": X_hat,
            "p_emp": float(np.mean(X_hat > C3_THR)),
            "ex_emp": float(np.mean(np.maximum(0.0, X_hat - C3_THR))),
            "p_param": p_par,
            "ex_param": ex_par,
            "params": (loc_h, k_h, sc_h),
            "ll": float(-r.fun),
        }

    dist_map = {
        "exponnorm": stats.exponnorm,
        "johnsonsu": stats.johnsonsu,
        "weibull": stats.weibull_min,
        "lognorm": stats.lognorm,
        "invgauss": stats.invgauss,
    }
    dist_obj = dist_map[dist_kind]
    X0 = _deconvolve_fft(Y, h_init, trim=trim)
    d0 = dist_obj.fit(X0)

    def nll_alt(u_rest):
        h = unpack_h(u_rest)
        Hf = np.fft.rfft(h, n=T)
        if np.min(np.abs(Hf)) < 1e-4:
            return 1e12
        X = np.fft.irfft(Y_fft / Hf, n=T)[trim:-trim]
        lp = dist_obj.logpdf(X, *d0)
        if not np.all(np.isfinite(lp)):
            return 1e12
        return -(float(np.sum(lp)) + log_jac(Hf))

    r1 = optimize.minimize(nll_alt, u_init, method="Nelder-Mead", options={"maxiter": 220, "xatol": 1e-3, "fatol": 1e-2})
    h1 = unpack_h(r1.x)
    X1 = _deconvolve_fft(Y, h1, trim=trim)
    d1 = dist_obj.fit(X1)

    def nll_alt2(u_rest):
        h = unpack_h(u_rest)
        Hf = np.fft.rfft(h, n=T)
        if np.min(np.abs(Hf)) < 1e-4:
            return 1e12
        X = np.fft.irfft(Y_fft / Hf, n=T)[trim:-trim]
        lp = dist_obj.logpdf(X, *d1)
        if not np.all(np.isfinite(lp)):
            return 1e12
        return -(float(np.sum(lp)) + log_jac(Hf))

    r2 = optimize.minimize(nll_alt2, r1.x, method="Nelder-Mead", options={"maxiter": 180, "xatol": 1e-3, "fatol": 1e-2})
    h_hat = unpack_h(r2.x)
    X_hat = _deconvolve_fft(Y, h_hat, trim=trim)
    return {
        "h": h_hat,
        "X": X_hat,
        "p_emp": float(np.mean(X_hat > C3_THR)),
        "ex_emp": float(np.mean(np.maximum(0.0, X_hat - C3_THR))),
        "ll": float(-r2.fun),
    }


def _fit_cumulant_nmp(Y, L=4, use_4th=False, trim=100):
    """Semi-parametric Lii-Rosenblatt / Giannakis higher-order cumulant matching (zero distributional assumption)."""
    Yc = Y - np.mean(Y)
    T = len(Yc)
    c2_emp = np.array([float(np.mean(Yc[: T - m] * Yc[m:])) for m in range(L)])
    pairs3 = [(m, n) for m in range(L) for n in range(m, L)]
    c3_emp = np.array([float(np.mean(Yc[: T - n] * Yc[m : T - n + m] * Yc[n:])) for m, n in pairs3])
    c4_emp = np.array(
        [float(np.mean((Yc[: T - m] ** 2) * (Yc[m:] ** 2)) - c2_emp[0] ** 2 - 2.0 * c2_emp[m] ** 2) for m in range(L)]
    )

    def obj(u_rest):
        u = np.concatenate([[0.0], u_rest])
        u -= np.max(u)
        h = np.exp(u)
        h /= np.sum(h)
        g2 = np.array([float(np.sum(h[: L - m] * h[m:])) for m in range(L)])
        g3 = np.array([float(np.sum(h[: L - n] * h[m : L - n + m] * h[n:])) for m, n in pairs3])
        r2 = (g2 / g2[0]) - (c2_emp / c2_emp[0])
        r3 = (g3 / g3[0]) - (c3_emp / c3_emp[0])
        loss = float(np.sum(r2 ** 2) + np.sum(r3 ** 2))
        if use_4th:
            g4 = np.array([float(np.sum((h[: L - m] ** 2) * (h[m:] ** 2))) for m in range(L)])
            r4 = (g4 / g4[0]) - (c4_emp / c4_emp[0])
            loss += 0.25 * float(np.sum(r4 ** 2))
        return loss

    sfs = _spectral_factors_from_sample_acf(Y, q=L - 1)
    best_r = None
    for h0 in sfs.values():
        h0c = np.maximum(h0, 1e-3)
        u0 = np.log(h0c[1:] / h0c[0])
        r = optimize.minimize(obj, u0, method="Nelder-Mead", options={"maxiter": 800})
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    u = np.concatenate([[0.0], best_r.x])
    u -= np.max(u)
    h_hat = np.exp(u)
    h_hat /= np.sum(h_hat)
    X_hat = _deconvolve_fft(Y, h_hat, trim=trim)
    return h_hat, float(np.mean(X_hat > C3_THR)), float(np.mean(np.maximum(0.0, X_hat - C3_THR)))


def fit_step3_all(w3):
    Y = w3["Y"]
    T = w3["T"]

    Yc = Y - np.mean(Y)
    tr1 = (Yc[:-1] ** 2) * Yc[1:] - Yc[:-1] * (Yc[1:] ** 2)
    tr2 = (Yc[:-2] ** 2) * Yc[2:] - Yc[:-2] * (Yc[2:] ** 2)
    tr1_z = float(np.mean(tr1) / (np.std(tr1) / np.sqrt(len(tr1))))
    tr2_z = float(np.mean(tr2) / (np.std(tr2) / np.sqrt(len(tr2))))

    sfs = _spectral_factors_from_sample_acf(Y, q=3)
    h_min = sfs["min"]
    h_max = sfs["max"]
    h_mix1 = sfs["mix1"]
    h_mix2 = sfs["mix2"]

    X_min = _deconvolve_fft(Y, h_min, trim=100)
    X_max_fft = _deconvolve_fft(Y, h_max, trim=100)
    X_max_bwd = _deconvolve_bwd(Y, h_max, trim=100)
    X_mix1 = _deconvolve_fft(Y, h_mix1, trim=100)
    X_mix2 = _deconvolve_fft(Y, h_mix2, trim=100)

    # Johnson-SU non-Gaussian log-likelihood across spectral factors (identical Jacobian across all 4 factors!)
    jsu_min = stats.johnsonsu.fit(X_min)
    jsu_max = stats.johnsonsu.fit(X_max_fft)
    ll_jsu_min = float(np.sum(stats.johnsonsu.logpdf(X_min, *jsu_min)))
    ll_jsu_max = float(np.sum(stats.johnsonsu.logpdf(X_max_fft, *jsu_max)))

    best_sf_h = max(sfs.values(), key=lambda hf: float(stats.kurtosis(_deconvolve_fft(Y, hf, trim=100))))
    prim = _fit_free_h_nmp_mle(Y, dist_kind="gamma", L=4, trim=100, h_init=best_sf_h)
    prim_bwd_X = _deconvolve_bwd(Y, prim["h"], trim=100)
    prim_trim250 = _fit_free_h_nmp_mle(Y, dist_kind="gamma", L=4, trim=250, h_init=best_sf_h)
    v_emg = _fit_free_h_nmp_mle(Y, dist_kind="exponnorm", L=4, trim=100, h_init=best_sf_h)
    v_jsu = _fit_free_h_nmp_mle(Y, dist_kind="johnsonsu", L=4, trim=100, h_init=best_sf_h)
    v_weib = _fit_free_h_nmp_mle(Y, dist_kind="weibull", L=4, trim=100, h_init=best_sf_h)
    v_logn = _fit_free_h_nmp_mle(Y, dist_kind="lognorm", L=4, trim=100, h_init=best_sf_h)
    v_invg = _fit_free_h_nmp_mle(Y, dist_kind="invgauss", L=4, trim=100, h_init=best_sf_h)

    h_c3, p_c3, ex_c3 = _fit_cumulant_nmp(Y, L=4, use_4th=False, trim=100)
    h_c234, p_c234, ex_c234 = _fit_cumulant_nmp(Y, L=4, use_4th=True, trim=100)

    X_med = _deconvolve_fft(Y, best_sf_h, trim=100)
    p_med = float(np.mean(X_med > C3_THR))
    ex_med = float(np.mean(np.maximum(0.0, X_med - C3_THR)))

    h5_init = np.concatenate([[0.01], best_sf_h * 0.99])
    v_5tap = _fit_free_h_nmp_mle(Y, dist_kind="gamma", L=5, trim=100, h_init=h5_init)

    # EVT Peaks-Over-Threshold Generalized Pareto tail fitted to exceedances above u=340 CU on deconvolved X
    u_pot = 340.0
    exc_u = prim["X"][prim["X"] > u_pot] - u_pot
    p_u = float(np.mean(prim["X"] > u_pot))
    xi_gpd, _, sc_gpd = stats.genpareto.fit(exc_u, floc=0.0)
    delta_c = C3_THR - u_pot
    p_pot = float(p_u * stats.genpareto.sf(delta_c, xi_gpd, loc=0.0, scale=sc_gpd))
    ex_pot = float(p_pot * (sc_gpd + xi_gpd * delta_c) / max(1e-6, 1.0 - xi_gpd))

    # Method-of-moments Shifted-Gamma parametric tail on primary deconvolved X
    mx, vx, skx = float(np.mean(prim["X"])), float(np.var(prim["X"])), float(stats.skew(prim["X"]))
    k_mom = 4.0 / (skx ** 2)
    sc_mom = np.sqrt(vx / k_mom)
    loc_mom = mx - k_mom * sc_mom
    p_mom_par, ex_mom_par = _gamma_exceed_and_excess(loc_mom, k_mom, sc_mom, C3_THR)

    variants = [
        ("nmp_gamma_mle_emp", prim["p_emp"], prim["ex_emp"]),
        ("nmp_gamma_mle_bwd", float(np.mean(prim_bwd_X > C3_THR)), float(np.mean(np.maximum(0.0, prim_bwd_X - C3_THR)))),
        ("nmp_gamma_mom_param", p_mom_par, ex_mom_par),
        ("nmp_evt_pot_gpd", p_pot, ex_pot),
        ("nmp_emg_mle", v_emg["p_emp"], v_emg["ex_emp"]),
        ("nmp_johnsonsu_mle", v_jsu["p_emp"], v_jsu["ex_emp"]),
        ("nmp_weibull_mle", v_weib["p_emp"], v_weib["ex_emp"]),
        ("nmp_lognorm_mle", v_logn["p_emp"], v_logn["ex_emp"]),
        ("nmp_invgauss_mle", v_invg["p_emp"], v_invg["ex_emp"]),
        ("nmp_spec_max_fft", float(np.mean(X_max_fft > C3_THR)), float(np.mean(np.maximum(0.0, X_max_fft - C3_THR)))),
        ("nmp_spec_max_bwd", float(np.mean(X_max_bwd > C3_THR)), float(np.mean(np.maximum(0.0, X_max_bwd - C3_THR)))),
        ("nmp_cumulant_3rd", p_c3, ex_c3),
        ("nmp_cumulant_234", p_c234, ex_c234),
        ("nmp_donoho_med_spec", p_med, ex_med),
        ("nmp_5tap_overspec", v_5tap["p_emp"], v_5tap["ex_emp"]),
        ("nmp_trim250", prim_trim250["p_emp"], prim_trim250["ex_emp"]),
    ]

    raw_y = (float(np.mean(Y > C3_THR)), float(np.mean(np.maximum(0.0, Y - C3_THR))))
    min_phase = (float(np.mean(X_min > C3_THR)), float(np.mean(np.maximum(0.0, X_min - C3_THR))))
    mix1_r = (float(np.mean(X_mix1 > C3_THR)), float(np.mean(np.maximum(0.0, X_mix1 - C3_THR))))
    mix2_r = (float(np.mean(X_mix2 > C3_THR)), float(np.mean(np.maximum(0.0, X_mix2 - C3_THR))))

    mu_x, sd_x = float(np.mean(X_min)), float(np.std(X_min))
    gauss_ma3 = _norm_exceed_and_excess(mu_x, sd_x, C3_THR)

    p_ar = 8
    X_ar_mat = np.column_stack([Yc[p_ar - 1 - k : T - 1 - k] for k in range(p_ar)])
    phi_ar, _, _, _ = np.linalg.lstsq(X_ar_mat, Yc[p_ar:], rcond=None)
    e_ar = Yc[p_ar:] - X_ar_mat @ phi_ar
    X_ar8 = float(np.mean(Y)) + e_ar / (1.0 - float(np.sum(phi_ar)))
    ar8_r = (float(np.mean(X_ar8 > C3_THR)), float(np.mean(np.maximum(0.0, X_ar8 - C3_THR))))

    X_vm = float(np.mean(Y)) + Yc * (sd_x / float(np.std(Y)))
    var_match_r = (float(np.mean(X_vm > C3_THR)), float(np.mean(np.maximum(0.0, X_vm - C3_THR))))

    cut_rivals = {}
    for wlen in (2, 4, 6):
        bm = np.max(np.lib.stride_tricks.sliding_window_view(Y, wlen), axis=1)
        cut_rivals[f"block_max_{wlen}"] = (float(np.mean(bm > C3_THR)), float(np.mean(np.maximum(0.0, bm - C3_THR))))

    Hu4 = np.fft.rfft(np.full(4, 0.25), n=T)
    X_over = np.fft.irfft(np.fft.rfft(Y) * np.conj(Hu4) / (np.abs(Hu4) ** 2 + 0.002), n=T)[100:-100]
    unif4_wiener = (float(np.mean(X_over > C3_THR)), float(np.mean(np.maximum(0.0, X_over - C3_THR))))

    ec_m = X_min - np.mean(X_min)
    c3_m = (ec_m[:-1] ** 2) * ec_m[1:]
    c3_min_z = float(np.mean(c3_m) / (np.std(c3_m) / np.sqrt(len(c3_m))))
    ec_p = prim["X"] - np.mean(prim["X"])
    c3_p = (ec_p[:-1] ** 2) * ec_p[1:]
    c3_prim_z = float(np.mean(c3_p) / (np.std(c3_p) / np.sqrt(len(c3_p))))

    return {
        "golden": prim,
        "variants": variants,
        "h_min": h_min,
        "h_max": h_max,
        "min_x_minphase": float(np.min(X_min)),
        "min_x_prim": float(np.min(prim["X"])),
        "tr1_z": tr1_z,
        "tr2_z": tr2_z,
        "c3_min_z": c3_min_z,
        "c3_prim_z": c3_prim_z,
        "ll_ng_gain": ll_jsu_max - ll_jsu_min,
        "rivals": {
            "raw_y": raw_y,
            "gauss_ma3": gauss_ma3,
            "min_phase_ma3": min_phase,
            "ar8_whiten": ar8_r,
            "var_matched_y": var_match_r,
            "mix1_real": mix1_r,
            "mix2_cplx": mix2_r,
            "unif4_wiener": unif4_wiener,
            "cut_rivals": cut_rivals,
        },
    }


def main():
    print("[core] Simulating Worlds 1, 2, 3 ...", flush=True)
    w1 = simulate_world1()
    w2 = simulate_world2()
    w3 = simulate_world3()

    print("[core] Fitting Step 1 (16 warped-FPCA EM variants + rivals) ...", flush=True)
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
        ("npmle_free_prior", dict(basis_kind="rbf", n_basis=26, pen=0.30, free_prior=True, n_iter=45)),
        ("rbf26_extended", dict(basis_kind="rbf", n_basis=26, pen=0.30, extended_rbf=True, n_iter=45)),
        ("logit_warp", dict(basis_kind="rbf", n_basis=26, pen=0.30, warp_family="logit", n_iter=45)),
    ]:
        r = fit_warped_fpca_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"], **kw)
        s1_variants.append((label, r["peak"], r["kappa"]))
    r_param = fit_parametric_2bump_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"])
    s1_variants.append(("param_2bump", r_param["peak"], r_param["kappa"]))

    s1_rivals = fit_step1_rivals(w1)
    print("[core] Fitting Step 2 (13 FK Killed-OU variants + rivals) ...", flush=True)
    s2 = fit_step2_all(w2)
    print("[core] Fitting Step 3 (14 NMP buffer deconvolution variants + rivals) ...", flush=True)
    s3 = fit_step3_all(w3)

    p_g, k_g = s1_primary["peak"], s1_primary["kappa"]
    p2_g, ex2_g = s2["golden"]["p_stat"], s2["golden"]["ex_stat"]
    p3_g, ex3_g = s3["golden"]["p_emp"], s3["golden"]["ex_emp"]

    def sla_exp(p_stat, ex_burst):
        return EXPOSURE_MULT_M * p_stat * ex_burst

    exp_g = sla_exp(p2_g, ex3_g)
    exp_truth = sla_exp(w2["p_true"], w3["ex_true"])

    fam_p1 = [v[1] for v in s1_variants]
    fam_k1 = [v[2] for v in s1_variants]
    fam_p2 = [v[1] for v in s2["variants"]]
    fam_ex2 = [v[2] for v in s2["variants"]]
    fam_p3 = [v[1] for v in s3["variants"]]
    fam_ex3 = [v[2] for v in s3["variants"]]
    fam_exp = [sla_exp(p2, e3) for p2, e3 in zip(fam_p2, fam_ex3)] + [
        sla_exp(min(fam_p2), min(fam_ex3)),
        sla_exp(max(fam_p2), max(fam_ex3)),
    ]

    p1_h, k1_h = s1_rivals["agg"]
    p2_h, ex2_h = s2["rivals"]["locf_gap"]
    p3_h, ex3_h = s3["rivals"]["raw_y"]

    p1_d, k1_d = s1_rivals["raw_max"]
    p2_d, ex2_d = s2["rivals"]["raw_emp"]
    p3_d, ex3_d = s3["rivals"]["gauss_ma3"]

    p1_r, k1_r = s1_rivals["spline_max"]
    p2_r, ex2_r = s2["rivals"]["naive_ou_mle"][:2]
    p3_r, ex3_r = s3["rivals"]["min_phase_ma3"]

    p1_1f, k1_1f, sig_1tpl, ll_1tpl = s1_rivals["one_tpl"]
    p2_1f, ex2_1f, g_iiw_naive = s2["rivals"]["naive_cox_iiw"]
    p3_1f, ex3_1f = s3["rivals"]["min_phase_ma3"]

    p2_ov, ex2_ov = s2["rivals"]["over_iiw"]
    p3_ov, ex3_ov = s3["rivals"]["unif4_wiener"]

    p1_gen, k1_gen = s1_rivals["fpca_mp"]
    p2_gen, ex2_gen = s2["rivals"]["short_gap_iiw_05h"][:2]
    p3_gen, ex3_gen = s3["rivals"]["unif4_wiener"]

    p1_hdg, k1_hdg = s1_rivals["agg"]
    p2_hdg, ex2_hdg = s2["rivals"]["trapezoid"]
    p3_hdg, ex3_hdg = s3["rivals"]["raw_y"]

    p1_cut, k1_cut = s1_rivals["cut_peaks"]["q75"]
    p2_cut, ex2_cut = s2["rivals"]["cut_rivals"]["dt_q85"]
    p3_cut, ex3_cut = s3["rivals"]["cut_rivals"]["block_max_4"]

    def m_vec(k, p2, ex3):
        return {"Compute_Peak_Factor": float(k), "Annual_SLA_Exposure_M": float(sla_exp(p2, ex3))}

    lattice = {
        "S1": m_vec(k1_h, p2_g, ex3_g),
        "S2": m_vec(k_g, p2_h, ex3_g),
        "S3": m_vec(k_g, p2_g, ex3_h),
        "S1+S2": m_vec(k1_h, p2_h, ex3_g),
        "S1+S3": m_vec(k1_h, p2_g, ex3_h),
        "S2+S3": m_vec(k_g, p2_h, ex3_h),
        "S1+S2+S3": m_vec(k1_h, p2_h, ex3_h),
    }

    run_routes = {
        "generous": m_vec(k1_gen, p2_gen, ex3_gen),
        "calibrated": {
            "none": "no shipped archive observes synchronized 2027 peaks, fixed-clock unpolled risk states, or unbuffered pre-queue arrivals"
        },
        "hedge": m_vec(k1_hdg, p2_hdg, ex3_hdg),
        "cutoff": m_vec(k1_cut, p2_cut, ex3_cut),
        "cutoff:q50_dt75_bm2": m_vec(
            s1_rivals["cut_peaks"]["q50"][1],
            s2["rivals"]["cut_rivals"]["dt_q75"][0],
            s3["rivals"]["cut_rivals"]["block_max_2"][1],
        ),
        "cutoff:q90_dt90_bm6": m_vec(
            s1_rivals["cut_peaks"]["q90"][1],
            s2["rivals"]["cut_rivals"]["dt_q90"][0],
            s3["rivals"]["cut_rivals"]["block_max_6"][1],
        ),
        "generous:local_peak_iiw01_minph": m_vec(
            s1_rivals["local_peak_reg"][1],
            s2["rivals"]["short_gap_iiw_01h"][0],
            ex3_r,
        ),
        "generous:rigid_cc_cox_minph": m_vec(
            s1_rivals["rigid_cc"][1],
            p2_1f,
            ex3_r,
        ),
    }

    agg_resid_sd = float(np.sqrt(np.mean((w1["Y_obs"] - np.mean(w1["Y_obs"], axis=0, keepdims=True)) ** 2)))
    falsification = {
        "check": (
            "In-archive cross-grain structural falsification: (1) Step 1 pipeline residual SD vs 2nd-difference noise floor; "
            "(2) Step 2 full-path killed-OU joint log-likelihood vs non-preferential OU; "
            "(3) Step 3 direct time-reversibility z-statistic on Y and Skew-t non-Gaussian log-likelihood gain over minimum-phase MA(3)"
        ),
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

    print("\n================ ARCH 19 DIAGNOSTIC SUMMARY ================")
    print(f"Step 1 (Warped-FPCA EM, L166): truth={w1['true_peak']:.2f} ({w1['true_kappa']:.3f}x), golden={p_g:.2f} ({k_g:.3f}x), family=[{min(fam_p1):.2f}, {max(fam_p1):.2f}] ({min(fam_k1):.3f}x..{max(fam_k1):.3f}x)")
    print(f"   rivals kappa: agg={k1_h:.3f}, spline={k1_r:.3f}, fpca_mp={k1_gen:.3f}, local_peak={s1_rivals['local_peak_reg'][1]:.3f}, rigid_cc={s1_rivals['rigid_cc'][1]:.3f}, 1tpl={k1_1f:.3f}, raw={k1_d:.3f}")
    print(f"   LL gain vs 1-template EM: +{s1_primary['ll'] - ll_1tpl:.0f} nats; sigma golden={s1_primary['sigma']:.2f} vs 1tpl={sig_1tpl:.2f} vs diff_floor={s1_rivals['sig_diff']:.2f}")
    print(f"Step 2 (Killed-OU Feynman-Kac MLE): truth P={w2['p_true']:.4f} (Ex={w2['ex_true']:.4f}), golden P={p2_g:.4f} (Ex={ex2_g:.4f}), family P=[{min(fam_p2):.4f}, {max(fam_p2):.4f}], Ex=[{min(fam_ex2):.4f}, {max(fam_ex2):.4f}]")
    print(f"   params: mu={s2['golden']['mu']:+.4f}, th={s2['golden']['theta']:.3f}, sd={s2['golden']['sd']:.3f}, l0={s2['golden']['lam0']:.4f}, g={s2['golden']['gamma']:.3f} | LL gain vs non-pref OU: +{s2['ll_gain_vs_ou']:.1f} nats")
    print(f"   rivals P: raw={p2_d:.4f}, stream={s2['rivals']['stream_mean'][0]:.4f}, locf={p2_h:.4f}, trap={p2_hdg:.4f}, interp={s2['rivals']['hourly_interp'][0]:.4f}, ou_mle={p2_r:.4f}, cox_iiw={p2_1f:.4f} (g={g_iiw_naive:.3f}), iiw1h={s2['rivals']['short_gap_iiw_10h'][0]:.4f}, iiw05h={p2_gen:.4f}, iiw01h={s2['rivals']['short_gap_iiw_01h'][0]:.4f}, dt85={p2_cut:.4f}, over_iiw={p2_ov:.4f}")
    print(f"Step 3 (Causal Ramp-Up NMP Deconv): truth P={w3['p_true']:.4f} (emp {w3['p_emp_true']:.4f}), Ex={w3['ex_true']:.3f} (emp {w3['ex_emp_true']:.3f})")
    print(f"   golden h={np.round(s3['golden']['h'], 4)} | P={p3_g:.4f}, Ex={ex3_g:.3f} | family P=[{min(fam_p3):.4f}, {max(fam_p3):.4f}], Ex=[{min(fam_ex3):.3f}, {max(fam_ex3):.3f}]")
    print(f"   rivals Ex: raw_y={ex3_h:.3f}, gauss={ex3_d:.3f}, min_ph={ex3_r:.3f} (minX={s3['min_x_minphase']:.1f}), ar8={s3['rivals']['ar8_whiten'][1]:.3f}, var_m={s3['rivals']['var_matched_y'][1]:.3f}, mix1={s3['rivals']['mix1_real'][1]:.3f}, mix2={s3['rivals']['mix2_cplx'][1]:.3f}, bm4={ex3_cut:.3f}, unif4_over={ex3_ov:.3f}")
    print(f"   diagnostics: Y time-rev z=(lag1={s3['tr1_z']:+.1f}, lag2={s3['tr2_z']:+.1f}), resid c3z (min={s3['c3_min_z']:+.1f}, prim={s3['c3_prim_z']:+.1f}), Johnson-SU LL gain=+{s3['ll_ng_gain']:.1f} nats")
    print(f"Combine SLA Exposure (AUD M): truth={exp_truth:.3f}M, golden={exp_g:.3f}M, family=[{min(fam_exp):.3f}, {max(fam_exp):.3f}], lines={RESERVE_LINES}")
    print("Cross-product check (S2 rival x S3 min_phase vs [5.40, 7.75]):")
    for nm, pv in [("raw", p2_d), ("locf", p2_h), ("ou_mle", p2_r), ("cox_iiw", p2_1f), ("iiw1h", s2['rivals']['short_gap_iiw_10h'][0]), ("iiw05h", p2_gen), ("iiw01h", s2['rivals']['short_gap_iiw_01h'][0])]:
        print(f"   {nm:8s} ({pv:.4f}) x min_phase ({ex3_r:.3f}) -> AUD {sla_exp(pv, ex3_r):.3f}M")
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
                "family": [float(x) for x in fam_k1],
                "routes": {
                    "direct": float(k1_d),
                    "rigorous": float(k1_r),
                    "fpca_mp": float(k1_gen),
                    "local_peak_reg": float(s1_rivals["local_peak_reg"][1]),
                    "rigid_cc": float(s1_rivals["rigid_cc"][1]),
                    "one_tpl_em": float(k1_1f),
                },
            },
            "Annual_SLA_Exposure_M": {
                "lines": RESERVE_LINES,
                "truth": float(exp_truth),
                "golden": float(exp_g),
                "family": [float(x) for x in fam_exp],
                "routes": {
                    "direct": float(sla_exp(p2_d, ex3_d)),
                    "rigorous": float(sla_exp(p2_r, ex3_r)),
                    "locf_plus_raw_y": float(sla_exp(p2_h, ex3_h)),
                    "cox_iiw_plus_min_phase": float(sla_exp(p2_1f, ex3_r)),
                    "iiw05h_plus_min_phase": float(sla_exp(p2_gen, ex3_r)),
                },
            },
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Compute_Peak_Factor",
                "said_out_loud": "Pipeline execution profiles experience non-rigid boundary-preserving time warping across two negatively correlated execution stages, so cross-sectional averaging smears the peak while per-curve maxima, local peak-centering, and single-template alignment stack both stages together.",
                "steps_left": 4,
                "precedents": ["L166", "L28"],
                "sides": {"over": m_vec(k1_1f, p2_g, ex3_g)},
                "one_fact_shortcut": {
                    "members": m_vec(k1_1f, p2_g, ex3_g),
                    "figures": {"F1a_sync_peak_cu": float(p1_1f), "F1b_kappa_sync": float(k1_1f)},
                },
            },
            "S2": {
                "axis": "who",
                "opens": "Annual_SLA_Exposure_M",
                "said_out_loud": "Adaptive risk telemetry emits continuous-time readings at a Poisson intensity rising exponentially with the latent Ornstein-Uhlenbeck risk state, so naive empirical rates, time-weighted interpolation, standard OU transition MLE, and even gap-intensity inverse weighting severely overstate stationary fixed-clock risk exposure.",
                "steps_left": 4,
                "precedents": ["L08", "L26"],
                "sides": {"over": m_vec(k_g, p2_ov, ex3_g)},
                "one_fact_shortcut": {
                    "members": m_vec(k_g, p2_1f, ex3_g),
                    "figures": {"F2a_p_stat": float(p2_1f), "F2b_ex_stat": float(ex2_1f)},
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Annual_SLA_Exposure_M",
                "said_out_loud": "Buffered clearing load passes skewed unbuffered arrivals through a load-conserving causal ramp-up release buffer whose moving-average zeros lie outside the unit circle, so raw buffered peaks, Gaussian MA models, and standard invertible minimum-phase MA(3) deconvolution collapse the unbuffered tail excess.",
                "steps_left": 4,
                "precedents": ["L28", "L26"],
                "sides": {"over": m_vec(k_g, p2_g, ex3_ov)},
                "one_fact_shortcut": {
                    "members": m_vec(k_g, p2_g, ex3_1f),
                    "figures": {"F3a_p_burst": float(p3_1f), "F3b_ex_burst": float(ex3_1f)},
                },
            },
        },
        "lattice": lattice,
        "falsification": falsification,
        "run_routes": run_routes,
        "steps": {
            "Step1": {"title": "Synchronized 2027 peak compute profile via joint amplitude-phase warped FPCA", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Fixed-clock stationary risk exceedance via killed-generator Feynman-Kac OU MLE", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Unbuffered streaming burst excess via non-minimum-phase causal buffer deconvolution", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            {
                "id": "F1a_sync_peak_cu",
                "step": "Step1",
                "weight": 1.0,
                "golden": float(p_g),
                "family": [float(x) for x in fam_p1],
                "lattice": fl(1, p_g, p1_h),
                "routes": {
                    "direct": float(p1_d),
                    "rigorous": float(p1_r),
                    "generous": float(p1_gen),
                    "hedge": float(p1_hdg),
                    "cutoff": float(p1_cut),
                    "cutoff:q50_dt75_bm2": float(s1_rivals["cut_peaks"]["q50"][0]),
                    "cutoff:q90_dt90_bm6": float(s1_rivals["cut_peaks"]["q90"][0]),
                    "generous:local_peak_iiw01_minph": float(s1_rivals["local_peak_reg"][0]),
                    "generous:rigid_cc_cox_minph": float(s1_rivals["rigid_cc"][0]),
                },
            },
            {
                "id": "F1b_kappa_sync",
                "step": "Step1",
                "weight": 1.0,
                "member": "Compute_Peak_Factor",
                "routes": {
                    "direct": float(k1_d),
                    "rigorous": float(k1_r),
                    "generous": float(k1_gen),
                    "hedge": float(k1_hdg),
                    "cutoff": float(k1_cut),
                    "cutoff:q50_dt75_bm2": float(s1_rivals["cut_peaks"]["q50"][1]),
                    "cutoff:q90_dt90_bm6": float(s1_rivals["cut_peaks"]["q90"][1]),
                    "generous:local_peak_iiw01_minph": float(s1_rivals["local_peak_reg"][1]),
                    "generous:rigid_cc_cox_minph": float(s1_rivals["rigid_cc"][1]),
                },
            },
            {
                "id": "F2a_p_stat",
                "step": "Step2",
                "weight": 1.0,
                "golden": float(p2_g),
                "family": [float(x) for x in fam_p2],
                "lattice": fl(2, p2_g, p2_h),
                "routes": {
                    "direct": float(p2_d),
                    "rigorous": float(p2_r),
                    "generous": float(p2_gen),
                    "hedge": float(p2_hdg),
                    "cutoff": float(p2_cut),
                    "cutoff:q50_dt75_bm2": float(s2["rivals"]["cut_rivals"]["dt_q75"][0]),
                    "cutoff:q90_dt90_bm6": float(s2["rivals"]["cut_rivals"]["dt_q90"][0]),
                    "generous:local_peak_iiw01_minph": float(s2["rivals"]["short_gap_iiw_01h"][0]),
                    "generous:rigid_cc_cox_minph": float(p2_1f),
                },
            },
            {
                "id": "F2b_ex_stat",
                "step": "Step2",
                "weight": 1.0,
                "golden": float(ex2_g),
                "family": [float(x) for x in fam_ex2],
                "lattice": fl(2, ex2_g, ex2_h),
                "routes": {
                    "direct": float(ex2_d),
                    "rigorous": float(ex2_r),
                    "generous": float(ex2_gen),
                    "hedge": float(ex2_hdg),
                    "cutoff": float(ex2_cut),
                    "cutoff:q50_dt75_bm2": float(s2["rivals"]["cut_rivals"]["dt_q75"][1]),
                    "cutoff:q90_dt90_bm6": float(s2["rivals"]["cut_rivals"]["dt_q90"][1]),
                    "generous:local_peak_iiw01_minph": float(s2["rivals"]["short_gap_iiw_01h"][1]),
                    "generous:rigid_cc_cox_minph": float(ex2_1f),
                },
            },
            {
                "id": "F3a_p_burst",
                "step": "Step3",
                "weight": 1.0,
                "golden": float(p3_g),
                "family": [float(x) for x in fam_p3],
                "lattice": fl(3, p3_g, p3_h),
                "routes": {
                    "direct": float(p3_d),
                    "rigorous": float(p3_r),
                    "generous": float(p3_gen),
                    "hedge": float(p3_hdg),
                    "cutoff": float(p3_cut),
                    "cutoff:q50_dt75_bm2": float(s3["rivals"]["cut_rivals"]["block_max_2"][0]),
                    "cutoff:q90_dt90_bm6": float(s3["rivals"]["cut_rivals"]["block_max_6"][0]),
                    "generous:local_peak_iiw01_minph": float(p3_r),
                    "generous:rigid_cc_cox_minph": float(p3_r),
                },
            },
            {
                "id": "F3b_ex_burst",
                "step": "Step3",
                "weight": 1.0,
                "golden": float(ex3_g),
                "family": [float(x) for x in fam_ex3],
                "lattice": fl(3, ex3_g, ex3_h),
                "routes": {
                    "direct": float(ex3_d),
                    "rigorous": float(ex3_r),
                    "generous": float(ex3_gen),
                    "hedge": float(ex3_hdg),
                    "cutoff": float(ex3_cut),
                    "cutoff:q50_dt75_bm2": float(s3["rivals"]["cut_rivals"]["block_max_2"][1]),
                    "cutoff:q90_dt90_bm6": float(s3["rivals"]["cut_rivals"]["block_max_6"][1]),
                    "generous:local_peak_iiw01_minph": float(ex3_r),
                    "generous:rigid_cc_cox_minph": float(ex3_r),
                },
            },
        ],
    }

    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
