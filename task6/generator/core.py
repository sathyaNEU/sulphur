#!/usr/bin/env python3
"""task6 Architecture 12 core.py: Helvetia Glasfaser AG (Switzerland, CHF, seed 61201).

Three independent HLE-caliber analytical hard steps (Level 5, 25/25/25 + 15 REC + 10 IF):
  Step 1 (S1, axis against): Endogenous reactive protection-wavelength dispatch simultaneity
      bias Cov(X, U) != 0 under 2027 switch to fixed exogenous allocation do(X = x_2027),
      identified via scheduled depot transponder availability Z (daily grain vs shift grain).
  Step 2 (S2, axis when): Koyck-lag / state-space observation-noise MA(1) attenuation in a
      dynamic optical-amplifier thermal-fatigue stock S_t = rho_g S_{t-1} + (1 - rho_g) P_t
      projected onto 2027 sustained DWDM drive-power schedule P_{g,2027}.
  Step 3 (S3, axis what): Finite-sample binomial errors-in-variables attenuation on node-level
      OTDR splice-closure check proportions hat_p_i = K_i / n_i (varying n_i across rings)
      calibrated to annual node emergency splice-repair costs and projected to p_{g,2027}.

Decision (designation_set, profile "each"):
  Designate which of 7 Swiss regional optical backbone rings (GEN-01, LAU-02, BRN-03, BAS-04,
  ZUR-05, LUG-06, STG-07) require 2027 Mandatory Backbone Reinforcement (>= CHF 240.0k per
  100 route-km, unrounded) versus Routine Maintenance (< CHF 240.0k).
"""
import itertools
import math
import os
import sys
import time
import numpy as np
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 61201

# Non-alphabetical west-to-east Swiss regional optical backbone ring order
RINGS = ["GEN-01", "LAU-02", "BRN-03", "BAS-04", "ZUR-05", "LUG-06", "STG-07"]
RING_NAMES = {
    "GEN-01": "Geneve",
    "LAU-02": "Lausanne",
    "BRN-03": "Bern",
    "BAS-04": "Basel",
    "ZUR-05": "Zurich",
    "LUG-06": "Lugano",
    "STG-07": "St. Gallen",
}

# Charter HGF-SLA-2027 Sec 1.3 statutory composite weights (CHF k / 100 route-km / yr)
# S1: weekly SLA outage minutes per 100 km * CHF 12.50/min * 52 weeks / 1000 = 0.65
# S2: steady-state weekly FEC-degradation events per 100 km * CHF 5.00/event * 52 weeks / 1000 = 0.26
# S3: annual emergency splice-repair cost per access node (CHF k/node/yr) * 10 nodes/100 km = 10.0
W1 = 0.65
W2 = 0.26
W3 = 10.0
THRESHOLD = 240.0

# Graded rings per independent step (3 per step, 2 criteria per step: [0] alone 12.5, [1]+[2] 12.5)
S1_GRADED = ["GEN-01", "ZUR-05", "STG-07"]
S2_GRADED = ["LAU-02", "BAS-04", "STG-07"]
S3_GRADED = ["BRN-03", "LUG-06", "STG-07"]

# ==============================================================================
# STEP 1 PARAMETERS: Shift-level SLA outages & reactive protection dispatch
# ==============================================================================
S1_DAYS = 1096  # 2024-01-01 to 2026-12-31 (2024 leap year: 366 + 365 + 365 = 1096)
S1_SHIFTS_PER_DAY = 3
S1_N_SHIFT = S1_DAYS * S1_SHIFTS_PER_DAY  # 3,288 per ring -> 23,016 total
S1_SHIFTS_PER_WEEK = 21.0

# Strictly positive shift outage minutes across all 23,016 rows (min > 0.8).
# Strong slope heterogeneity (-0.64 GEN-01, -0.66 ZUR-05, -0.135 STG-07, -0.16 others) defeats
# pooled 2SLS 0/3 AND flips GEN-01 UP + ZUR-05 DOWN under pooled 2SLS alone!
S1_PARAMS = {
    "GEN-01": dict(mu_x=14.0, x_2027=19.6, alpha=8.75, beta=-0.640, pi1=0.58, pi2=0.44, gamma=2.05, lam=1.65, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.46),
    "LAU-02": dict(mu_x=14.0, x_2027=13.5, alpha=4.50, beta=-0.160, pi1=0.74, pi2=0.56, gamma=1.65, lam=0.95, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.28),
    "BRN-03": dict(mu_x=14.0, x_2027=13.5, alpha=4.60, beta=-0.165, pi1=0.75, pi2=0.55, gamma=1.60, lam=0.92, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.28),
    "BAS-04": dict(mu_x=14.0, x_2027=14.5, alpha=4.90, beta=-0.155, pi1=0.74, pi2=0.55, gamma=1.60, lam=0.94, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.28),
    "ZUR-05": dict(mu_x=14.0, x_2027=8.4,  alpha=4.35, beta=-0.660, pi1=0.56, pi2=0.42, gamma=2.10, lam=1.70, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.46),
    "LUG-06": dict(mu_x=14.0, x_2027=14.5, alpha=4.60, beta=-0.160, pi1=0.72, pi2=0.55, gamma=1.60, lam=0.94, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.28),
    "STG-07": dict(mu_x=14.0, x_2027=7.6,  alpha=3.80, beta=-0.135, pi1=0.62, pi2=0.46, gamma=2.00, lam=1.25, sig_nu=0.50, sig_eps=0.16, z_w_corr=-0.82),
}

# ==============================================================================
# STEP 2 PARAMETERS: Daily DWDM amplifier thermal-fatigue stock (Koyck / SS)
# ==============================================================================
S2_DAYS = 1096
S2_BURNIN = 180

# Strictly positive daily FEC-degradation weekly-equivalent rates across all 7,672 ring-days (min > 0).
# Distinct rho_g (0.955 LAU, 0.945 BAS, 0.840 STG, 0.74-0.78 others) and distinct beta_g
# (64.0 LAU, 65.0 BAS, 35.0 STG, 16.0-17.0 others) defeat ARX(1..6), short FDL(0..10), and pooled reservoir 0/3.
S2_PARAMS = {
    "GEN-01": dict(mu_p=18.0, p_2027=17.4, alpha=272.0, beta=11.5, rho=0.750, sig_eps=22.0),
    "LAU-02": dict(mu_p=18.0, p_2027=22.2, alpha=300.0, beta=64.0, rho=0.955, sig_eps=52.0),
    "BRN-03": dict(mu_p=18.0, p_2027=18.6, alpha=233.0, beta=11.8, rho=0.770, sig_eps=22.0),
    "BAS-04": dict(mu_p=18.0, p_2027=13.8, alpha=520.0, beta=65.0, rho=0.945, sig_eps=52.0),
    "ZUR-05": dict(mu_p=18.0, p_2027=18.6, alpha=298.0, beta=11.6, rho=0.760, sig_eps=22.0),
    "LUG-06": dict(mu_p=18.0, p_2027=17.4, alpha=232.0, beta=11.2, rho=0.780, sig_eps=22.0),
    "STG-07": dict(mu_p=18.0, p_2027=21.1, alpha=212.0, beta=35.0, rho=0.875, sig_eps=28.0),
}

# ==============================================================================
# STEP 3 PARAMETERS: Access-node OTDR binomial EIV & emergency splice repairs
# ==============================================================================
S3_N_NODES = 1280      # per ring -> 8,960 nodes total (16 districts x 80 nodes/district)
S3_N_DISTRICTS = 16
S3_YEARS = 3           # 2024, 2025, 2026

# Strictly positive annual node emergency splice repair costs across all 26,880 node-years (min > 0.2).
# Distinct reliability ratios: BRN-03 ~0.27 (n=10..14), LUG-06 ~0.44 (n=22..28), STG-07 ~0.77 (n=75..95),
# others ~0.70-0.74 (n=60..80) -> global lambda ~0.58 defeats global EIV 0/3 AND fixed-lambda grid <= 1/3!
S3_PARAMS = {
    "GEN-01": dict(mu_p=0.22, p_2027=0.20, alpha=7.90,  beta=18.0, n_lo=60, n_hi=80, sd_dist=0.060, sd_within=0.042, sig_xi=0.32),
    "LAU-02": dict(mu_p=0.22, p_2027=0.24, alpha=5.30,  beta=18.0, n_lo=60, n_hi=80, sd_dist=0.060, sd_within=0.042, sig_xi=0.32),
    "BRN-03": dict(mu_p=0.22, p_2027=0.34, alpha=8.70,  beta=48.0, n_lo=10, n_hi=14, sd_dist=0.060, sd_within=0.042, sig_xi=0.28),
    "BAS-04": dict(mu_p=0.22, p_2027=0.20, alpha=7.90,  beta=18.0, n_lo=60, n_hi=80, sd_dist=0.060, sd_within=0.042, sig_xi=0.32),
    "ZUR-05": dict(mu_p=0.22, p_2027=0.24, alpha=6.80,  beta=18.0, n_lo=60, n_hi=80, sd_dist=0.060, sd_within=0.042, sig_xi=0.32),
    "LUG-06": dict(mu_p=0.22, p_2027=0.10, alpha=16.40, beta=63.0, n_lo=22, n_hi=28, sd_dist=0.060, sd_within=0.042, sig_xi=0.28),
    "STG-07": dict(mu_p=0.22, p_2027=0.32, alpha=4.85,  beta=23.0, n_lo=75, n_hi=95, sd_dist=0.060, sd_within=0.042, sig_xi=0.26),
}


# ==============================================================================
# LINEAR ALGEBRA / ECONOMETRIC HELPERS
# ==============================================================================
def _ols(X, y, w=None):
    if w is not None:
        sw = np.sqrt(w)
        Xw = X * sw[:, None]
        yw = y * sw
        return np.linalg.lstsq(Xw, yw, rcond=None)[0]
    return np.linalg.lstsq(X, y, rcond=None)[0]


def _huber_irls(X, y, delta=1.345, iters=18, w_base=None):
    b = _ols(X, y, w_base)
    for _ in range(iters):
        r = y - X @ b
        mad = np.median(np.abs(r - np.median(r))) * 1.4826
        scale = max(mad, 1e-6)
        u = np.abs(r) / (delta * scale)
        w = np.where(u <= 1.0, 1.0, 1.0 / np.maximum(u, 1e-9))
        if w_base is not None:
            w = w * w_base
        b_new = _ols(X, y, w)
        if np.max(np.abs(b_new - b)) < 1e-9:
            b = b_new
            break
        b = b_new
    return b


def _fwl_resid(M, W):
    coef = np.linalg.lstsq(W, M, rcond=None)[0]
    return M - W @ coef


def _kclass_iv(y, x, Z, W, kappa=None, fuller_a=0.0):
    y_r = _fwl_resid(y, W)
    x_r = _fwl_resid(x, W)
    Z_r = _fwl_resid(Z, W)
    if Z_r.ndim == 1:
        Z_r = Z_r[:, None]
    n = len(y_r)
    k_w = W.shape[1]
    k_z = Z_r.shape[1]
    Pz_coef = np.linalg.lstsq(Z_r, np.column_stack([y_r, x_r]), rcond=None)[0]
    fit = Z_r @ Pz_coef
    res = np.column_stack([y_r, x_r]) - fit
    if kappa == "liml":
        A = np.column_stack([y_r, x_r]).T @ np.column_stack([y_r, x_r])
        B = res.T @ res
        eigvals = np.linalg.eigvals(np.linalg.solve(B, A))
        lam_min = float(np.min(np.real(eigvals)))
        k_val = lam_min - fuller_a / max(n - k_w - k_z, 1)
    else:
        k_val = 1.0 if kappa is None else float(kappa)
    num = (1.0 - k_val) * float(x_r @ y_r) + k_val * float(fit[:, 1] @ fit[:, 0])
    den = (1.0 - k_val) * float(x_r @ x_r) + k_val * float(fit[:, 1] @ fit[:, 1])
    beta = num / max(den, 1e-12)
    theta_w = _ols(W, y - beta * x)
    rss0 = float(x_r @ x_r)
    rss1 = float(res[:, 1] @ res[:, 1])
    f_stat = ((rss0 - rss1) / max(k_z, 1)) / (rss1 / max(n - k_w - k_z, 1))
    return beta, theta_w, f_stat


def _gmm2_iv(y, x, Z, W):
    y_r = _fwl_resid(y, W)
    x_r = _fwl_resid(x, W)
    Z_r = _fwl_resid(Z, W)
    if Z_r.ndim == 1:
        Z_r = Z_r[:, None]
    beta1, _, _ = _kclass_iv(y, x, Z, W, kappa=1.0)
    u1 = y_r - beta1 * x_r
    Zu = Z_r * u1[:, None]
    S = (Zu.T @ Zu) / len(y_r)
    S_inv = np.linalg.pinv(S)
    Zx = (Z_r.T @ x_r) / len(y_r)
    Zy = (Z_r.T @ y_r) / len(y_r)
    beta2 = float(Zx @ S_inv @ Zy) / max(float(Zx @ S_inv @ Zx), 1e-12)
    theta_w = _ols(W, y - beta2 * x)
    return beta2, theta_w


def _jive1_iv(y, x, Z, W):
    y_r = _fwl_resid(y, W)
    x_r = _fwl_resid(x, W)
    Z_r = _fwl_resid(Z, W)
    if Z_r.ndim == 1:
        Z_r = Z_r[:, None]
    ZtZ_inv = np.linalg.pinv(Z_r.T @ Z_r)
    x_hat = Z_r @ (ZtZ_inv @ (Z_r.T @ x_r))
    h = np.sum((Z_r @ ZtZ_inv) * Z_r, axis=1)
    x_jive = (x_hat - h * x_r) / np.maximum(1.0 - h, 1e-6)
    beta = float(x_jive @ y_r) / max(float(x_jive @ x_r), 1e-12)
    theta_w = _ols(W, y - beta * x)
    return beta, theta_w


# ==============================================================================
# STEP 1 SIMULATION AND ESTIMATORS
# ==============================================================================
def simulate_step1(seed):
    rng = np.random.default_rng(seed)
    days = np.arange(S1_DAYS)
    year_day = np.where(days < 366, 2024, np.where(days < 731, 2025, 2026))
    day_idx = np.repeat(days, S1_SHIFTS_PER_DAY)
    shift_code = np.tile(np.arange(S1_SHIFTS_PER_DAY), S1_DAYS)
    year = np.repeat(year_day, S1_SHIFTS_PER_DAY)
    sin_yr = np.sin(2.0 * np.pi * day_idx / 365.25)
    cos_yr = np.cos(2.0 * np.pi * day_idx / 365.25)
    is_day = (shift_code == 1).astype(float)
    is_eve = (shift_code == 2).astype(float)

    data = {}
    for g in RINGS:
        p = S1_PARAMS[g]
        cos_d = np.cos(2.0 * np.pi * days / 365.25)
        w2_day = 0.65 * cos_d + rng.normal(0.0, 0.45, S1_DAYS)
        w2 = np.repeat(w2_day, S1_SHIFTS_PER_DAY) + rng.normal(0.0, 0.16, S1_N_SHIFT)
        w1 = 0.40 * is_day + 0.18 * is_eve + 0.25 * cos_yr + rng.normal(0.0, 0.56, S1_N_SHIFT)
        w1 = w1 - np.mean(w1)
        w2 = w2 - np.mean(w2)

        # Scheduled depot transponder readiness (daily grain, planned 12 months ahead in 7-day blocks)
        n_blk = (S1_DAYS + 6) // 7
        z1_blk = rng.normal(0.0, 1.55, n_blk)
        z2_blk = rng.normal(0.0, 1.45, n_blk)
        z1_day = np.repeat(z1_blk, 7)[:S1_DAYS] + rng.normal(0.0, 0.85, S1_DAYS) + p["z_w_corr"] * w2_day * 2.2
        z2_day = np.repeat(z2_blk, 7)[:S1_DAYS] + rng.normal(0.0, 0.85, S1_DAYS) + p["z_w_corr"] * w2_day * 1.8
        z1_day = z1_day - np.mean(z1_day)
        z2_day = z2_day - np.mean(z2_day)
        z1 = np.repeat(z1_day, S1_SHIFTS_PER_DAY)
        z2 = np.repeat(z2_day, S1_SHIFTS_PER_DAY)

        # Unobserved transient network stress shock U
        U = rng.normal(0.0, 0.72, S1_N_SHIFT)
        nu = rng.normal(0.0, p["sig_nu"], S1_N_SHIFT)
        eps = rng.normal(0.0, p["sig_eps"], S1_N_SHIFT)

        # Endogenous reactive protection-wavelength allocation X
        X = (
            p["mu_x"]
            + p["pi1"] * z1
            + p["pi2"] * z2
            + 0.50 * w1
            + 0.55 * w2
            + 0.30 * is_day
            + 0.15 * is_eve
            + p["gamma"] * U
            + nu
        )
        # Structural shift outage minutes per 100 route-km (strictly positive everywhere)
        w1_sq = w1 ** 2 - np.mean(w1 ** 2)
        w12 = w1 * w2 - np.mean(w1 * w2)
        Y = (
            p["alpha"]
            + p["beta"] * (X - p["mu_x"])
            + 0.92 * w1
            + 0.85 * w2
            + 0.28 * is_day
            + 0.14 * is_eve
            + 0.22 * w1_sq
            + 0.20 * w12
            + p["lam"] * U
            + eps
        )
        data[g] = dict(
            day_idx=day_idx, shift_code=shift_code, year=year,
            sin_yr=sin_yr, cos_yr=cos_yr, is_day=is_day, is_eve=is_eve,
            w1=w1, w2=w2, z1=z1, z2=z2, z1_day=z1_day, z2_day=z2_day,
            X=X, Y=Y,
        )
    return data


def _s1_design_W(d, kind="quad"):
    n = len(d["Y"])
    cols = [np.ones(n), d["w1"], d["w2"], d["is_day"], d["is_eve"], d["sin_yr"], d["cos_yr"]]
    if kind in ("quad", "spline"):
        cols += [d["w1"] ** 2, d["w1"] * d["w2"], d["w2"] ** 2]
    if kind == "spline":
        for q in (-0.6, 0.0, 0.6):
            cols.append(np.maximum(0.0, d["w1"] - q) ** 2)
            cols.append(np.maximum(0.0, d["w2"] - q) ** 2)
    return np.column_stack(cols)


def _s1_predict_weekly(beta, theta_w, W_ref_mean, x_2027):
    return S1_SHIFTS_PER_WEEK * (beta * x_2027 + float(W_ref_mean @ theta_w))


def fit_step1_all(s1_data):
    est_names = [
        "2sls_quad", "2sls_lin", "liml", "fuller1", "fuller4", "gmm2",
        "cf_lin", "cf_quad", "jive", "wald_bin", "huber_2sls", "recent_2sls",
    ]
    valid = {nm: {} for nm in est_names}
    traps = {k: {} for k in [
        "direct", "ols_lin", "rigorous_gam", "ols_with_Z", "ofs_pooled_2sls",
        "uncond_wald_over", "cutoff_z_hi", "generous", "hedge", "calibrated",
    ]}
    diag = {}

    all_y, all_x, all_W, all_Z = [], [], [], []
    for i, g in enumerate(RINGS):
        d = s1_data[g]
        n = len(d["Y"])
        fe = np.zeros((n, len(RINGS)))
        fe[:, i] = 1.0
        Wq = _s1_design_W(d, "quad")[:, 1:]
        Zr = np.zeros((n, 2 * len(RINGS)))
        Zr[:, 2 * i] = d["z1"]
        Zr[:, 2 * i + 1] = d["z2"]
        all_y.append(d["Y"])
        all_x.append(d["X"])
        all_W.append(np.column_stack([fe, Wq]))
        all_Z.append(Zr)
    beta_pool, _, f_pool = _kclass_iv(
        np.concatenate(all_y), np.concatenate(all_x),
        np.vstack(all_Z), np.vstack(all_W), kappa=1.0,
    )
    diag["pooled_2sls_beta"] = beta_pool
    diag["pooled_2sls_F"] = f_pool

    f1_obs = []
    f1_pred = {k: [] for k in ["golden", "rigorous_gam", "direct", "ofs_pooled_2sls", "ols_with_Z", "uncond_wald_over"]}
    cv26_rmse_gam, cv26_rmse_2sls, cv26_r2_gam = [], [], []

    for i, g in enumerate(RINGS):
        d = s1_data[g]
        p = S1_PARAMS[g]
        y, x = d["Y"], d["X"]
        Z = np.column_stack([d["z1"], d["z2"]])
        W_q = _s1_design_W(d, "quad")
        W_l = _s1_design_W(d, "lin")
        W_s = _s1_design_W(d, "spline")
        Wm_q = np.mean(W_q, axis=0)
        Wm_l = np.mean(W_l, axis=0)
        Wm_s = np.mean(W_s, axis=0)
        x27 = p["x_2027"]

        b_2q, tw_2q, f_stat = _kclass_iv(y, x, Z, W_q, kappa=1.0)
        valid["2sls_quad"][g] = _s1_predict_weekly(b_2q, tw_2q, Wm_q, x27)
        b_2l, tw_2l, _ = _kclass_iv(y, x, Z, W_l, kappa=1.0)
        valid["2sls_lin"][g] = _s1_predict_weekly(b_2l, tw_2l, Wm_l, x27)
        b_liml, tw_liml, _ = _kclass_iv(y, x, Z, W_q, kappa="liml", fuller_a=0.0)
        valid["liml"][g] = _s1_predict_weekly(b_liml, tw_liml, Wm_q, x27)
        b_f1, tw_f1, _ = _kclass_iv(y, x, Z, W_q, kappa="liml", fuller_a=1.0)
        valid["fuller1"][g] = _s1_predict_weekly(b_f1, tw_f1, Wm_q, x27)
        b_f4, tw_f4, _ = _kclass_iv(y, x, Z, W_q, kappa="liml", fuller_a=4.0)
        valid["fuller4"][g] = _s1_predict_weekly(b_f4, tw_f4, Wm_q, x27)
        b_gmm, tw_gmm = _gmm2_iv(y, x, Z, W_q)
        valid["gmm2"][g] = _s1_predict_weekly(b_gmm, tw_gmm, Wm_q, x27)
        fs_coef = _ols(np.column_stack([Z, W_q]), x)
        v_hat = x - np.column_stack([Z, W_q]) @ fs_coef
        cf1 = _ols(np.column_stack([x, v_hat, W_q]), y)
        valid["cf_lin"][g] = _s1_predict_weekly(cf1[0], cf1[2:], Wm_q, x27)
        cf3 = _ols(np.column_stack([x, v_hat, v_hat ** 2, v_hat ** 3, W_s]), y)
        valid["cf_quad"][g] = _s1_predict_weekly(cf3[0], cf3[4:], Wm_s, x27)
        b_jv, tw_jv = _jive1_iv(y, x, Z, W_q)
        valid["jive"][g] = _s1_predict_weekly(b_jv, tw_jv, Wm_q, x27)
        z_idx = Z @ fs_coef[:2]
        zr = _fwl_resid(z_idx, W_q)
        qs = np.quantile(zr, [0.25, 0.50, 0.75])
        Zb = np.column_stack([(zr <= qs[0]).astype(float), ((zr > qs[0]) & (zr <= qs[1])).astype(float),
                              ((zr > qs[1]) & (zr <= qs[2])).astype(float)])
        b_wb, tw_wb, _ = _kclass_iv(y, x, Zb, W_q, kappa=1.0)
        valid["wald_bin"][g] = _s1_predict_weekly(b_wb, tw_wb, Wm_q, x27)
        x_hat = np.column_stack([Z, W_q]) @ fs_coef
        hb = _huber_irls(np.column_stack([x_hat, W_q]), y)
        valid["huber_2sls"][g] = _s1_predict_weekly(hb[0], hb[1:], Wm_q, x27)
        m_rec = d["year"] >= 2025
        b_rec, tw_rec, _ = _kclass_iv(y[m_rec], x[m_rec], Z[m_rec], W_q[m_rec], kappa=1.0)
        valid["recent_2sls"][g] = _s1_predict_weekly(b_rec, tw_rec, Wm_q, x27)

        # ---- TRAPS ----
        b_dir = _ols(np.column_stack([np.ones(len(y)), x]), y)
        traps["direct"][g] = S1_SHIFTS_PER_WEEK * (b_dir[0] + b_dir[1] * x27)
        b_ol = _ols(np.column_stack([x, W_l]), y)
        traps["ols_lin"][g] = _s1_predict_weekly(b_ol[0], b_ol[1:], Wm_l, x27)
        x_c = x - np.mean(x)
        x27_c = x27 - np.mean(x)
        X_gam = np.column_stack([x_c, x_c ** 2, np.maximum(0.0, x_c) ** 2, W_s])
        b_gam = _ols(X_gam, y)
        traps["rigorous_gam"][g] = S1_SHIFTS_PER_WEEK * (
            b_gam[0] * x27_c + b_gam[1] * (x27_c ** 2) + b_gam[2] * (max(0.0, x27_c) ** 2) + float(Wm_s @ b_gam[3:])
        )
        b_oz = _ols(np.column_stack([x, Z, W_q]), y)
        traps["ols_with_Z"][g] = S1_SHIFTS_PER_WEEK * (
            b_oz[0] * x27 + float(np.mean(Z, axis=0) @ b_oz[1:3]) + float(Wm_q @ b_oz[3:])
        )
        tw_p_g = float(np.mean(y - beta_pool * x))
        traps["ofs_pooled_2sls"][g] = S1_SHIFTS_PER_WEEK * (tw_p_g + beta_pool * x27)
        b_unc, tw_unc, _ = _kclass_iv(y, x, Z, np.ones((len(y), 1)), kappa=1.0)
        traps["uncond_wald_over"][g] = S1_SHIFTS_PER_WEEK * (float(tw_unc[0]) + b_unc * x27)
        m_hi = d["z1"] > 0.0
        b_cut = _ols(np.column_stack([x[m_hi], W_q[m_hi]]), y[m_hi])
        traps["cutoff_z_hi"][g] = _s1_predict_weekly(b_cut[0], b_cut[1:], Wm_q, x27)
        traps["hedge"][g] = 0.70 * traps["rigorous_gam"][g] + 0.30 * traps["ofs_pooled_2sls"][g]
        traps["generous"][g] = traps["uncond_wald_over"][g]
        m_calm = d["w2"] < 0.0
        b_cal = _ols(np.column_stack([x[m_calm], W_q[m_calm]]), y[m_calm])
        traps["calibrated"][g] = _s1_predict_weekly(b_cal[0], b_cal[1:], Wm_q, x27)

        # ---- 2026 CHRONOLOGICAL FALSIFICATION (F1) & PASSIVE CV LURE ----
        tr = d["year"] <= 2025
        te = d["year"] == 2026
        b_gam_tr = _ols(X_gam[tr], y[tr])
        pred_gam_te = X_gam[te] @ b_gam_tr
        b_2q_tr, tw_2q_tr, _ = _kclass_iv(y[tr], x[tr], Z[tr], W_q[tr], kappa=1.0)
        pred_2q_te = b_2q_tr * x[te] + W_q[te] @ tw_2q_tr
        rmse_g = float(np.sqrt(np.mean((y[te] - pred_gam_te) ** 2)))
        rmse_iv = float(np.sqrt(np.mean((y[te] - pred_2q_te) ** 2)))
        r2_g = 1.0 - float(np.var(y[te] - pred_gam_te) / np.var(y[te]))
        cv26_rmse_gam.append(rmse_g)
        cv26_rmse_2sls.append(rmse_iv)
        cv26_r2_gam.append(r2_g)

        fs_tr = _ols(np.column_stack([Z[tr], W_q[tr]]), x[tr])
        z_te_comb = Z[te] @ fs_tr[:2]
        y_te_r = _fwl_resid(y[te], W_q[te])
        z_te_r = _fwl_resid(z_te_comb, W_q[te])
        rf_2026_slope = float(z_te_r @ y_te_r) / max(float(z_te_r @ z_te_r), 1e-12)
        f1_obs.append(S1_SHIFTS_PER_WEEK * rf_2026_slope)
        f1_pred["golden"].append(S1_SHIFTS_PER_WEEK * b_2q_tr)
        f1_pred["rigorous_gam"].append(S1_SHIFTS_PER_WEEK * b_gam_tr[0])
        b_dir_tr = _ols(np.column_stack([np.ones(np.sum(tr)), x[tr]]), y[tr])
        f1_pred["direct"].append(S1_SHIFTS_PER_WEEK * b_dir_tr[1])
        b_oz_tr = _ols(np.column_stack([x[tr], Z[tr], W_q[tr]]), y[tr])
        f1_pred["ols_with_Z"].append(S1_SHIFTS_PER_WEEK * b_oz_tr[0])
        b_unc_tr, _, _ = _kclass_iv(y[tr], x[tr], Z[tr], np.ones((np.sum(tr), 1)), kappa=1.0)
        f1_pred["uncond_wald_over"].append(S1_SHIFTS_PER_WEEK * b_unc_tr)

        diag[g] = dict(
            beta_true=p["beta"], beta_2sls=b_2q, beta_ols=b_ol[0], beta_gam=b_gam[0],
            beta_uncond_iv=b_unc, F_first_stage=f_stat,
            cv26_r2_gam=r2_g, cv26_rmse_gam=rmse_g, cv26_rmse_2sls=rmse_iv,
            min_Y=float(np.min(y)),
        )

    all_y_tr, all_x_tr, all_W_tr, all_Z_tr = [], [], [], []
    for i, g in enumerate(RINGS):
        d = s1_data[g]
        tr = d["year"] <= 2025
        n = int(np.sum(tr))
        fe = np.zeros((n, len(RINGS)))
        fe[:, i] = 1.0
        Wq = _s1_design_W(d, "quad")[tr, 1:]
        Zr = np.zeros((n, 2 * len(RINGS)))
        Zr[:, 2 * i] = d["z1"][tr]
        Zr[:, 2 * i + 1] = d["z2"][tr]
        all_y_tr.append(d["Y"][tr])
        all_x_tr.append(d["X"][tr])
        all_W_tr.append(np.column_stack([fe, Wq]))
        all_Z_tr.append(Zr)
    bp_tr, _, _ = _kclass_iv(np.concatenate(all_y_tr), np.concatenate(all_x_tr), np.vstack(all_Z_tr), np.vstack(all_W_tr), kappa=1.0)
    f1_pred["ofs_pooled_2sls"] = [S1_SHIFTS_PER_WEEK * bp_tr] * len(RINGS)

    f1_obs = np.array(f1_obs)
    f1_rmse = {k: float(np.sqrt(np.mean((np.array(v) - f1_obs) ** 2))) for k, v in f1_pred.items()}
    diag["F1_rmse"] = f1_rmse
    diag["cv26_mean_r2_gam"] = float(np.mean(cv26_r2_gam))
    diag["cv26_mean_rmse_gam"] = float(np.mean(cv26_rmse_gam))
    diag["cv26_mean_rmse_2sls"] = float(np.mean(cv26_rmse_2sls))
    return valid, traps, diag


# ==============================================================================
# STEP 2 SIMULATION AND ESTIMATORS (Koyck / State-Space Thermal Fatigue)
# ==============================================================================
def _ewma_stock(P, rho, s0):
    n = len(P)
    S = np.empty(n, dtype=float)
    s = float(s0)
    omr = 1.0 - rho
    for t in range(n):
        s = rho * s + omr * P[t]
        S[t] = s
    return S


def simulate_step2(seed):
    rng = np.random.default_rng(seed)
    tot = S2_BURNIN + S2_DAYS
    days = np.arange(S2_DAYS)
    year = np.where(days < 366, 2024, np.where(days < 731, 2025, 2026))
    data = {}
    for g in RINGS:
        p = S2_PARAMS[g]
        # Multi-week provisioning campaigns + AR(1) modulation + daily variation
        n_camp = (tot + 34) // 35
        camp = np.repeat(rng.normal(0.0, 1.55, n_camp), 35)[:tot]
        ar = np.zeros(tot)
        for t in range(1, tot):
            ar[t] = 0.55 * ar[t - 1] + rng.normal(0.0, 1.05)
        P_all = p["mu_p"] + camp + ar + rng.normal(0.0, 0.70, tot)
        S_all = _ewma_stock(P_all, p["rho"], p["mu_p"])
        P = P_all[S2_BURNIN:]
        S = S_all[S2_BURNIN:]

        w1 = 0.9 * np.sin(2.0 * np.pi * days / 365.25) + rng.normal(0.0, 0.7, S2_DAYS)
        w2 = rng.normal(0.0, 1.0, S2_DAYS)
        w1 -= np.mean(w1)
        w2 -= np.mean(w2)
        eps = rng.normal(0.0, p["sig_eps"], S2_DAYS)
        # Strictly positive daily FEC-degradation weekly-equivalent rate (offset by +30 if needed; check min_Y)
        Y = p["alpha"] + p["beta"] * (S - p["mu_p"]) + 4.8 * w1 + 3.2 * w2 + eps
        data[g] = dict(days=days, year=year, P=P, S_true=S, w1=w1, w2=w2, Y=Y)
    return data


def _s2_profile_nls(P, Y, W, p27, robust=False, trim_start=0):
    p_init = float(np.mean(P[:60]))
    W_mean = np.mean(W[trim_start:], axis=0)

    def obj(rho):
        S = _ewma_stock(P, rho, p_init)
        X = np.column_stack([S[trim_start:], W[trim_start:]])
        yt = Y[trim_start:]
        b = _ols(X, yt)
        r = yt - X @ b
        return float(r @ r)

    grid = np.linspace(0.10, 0.98, 45)
    vals = [obj(r) for r in grid]
    idx = int(np.argmin(vals))
    lo = grid[max(0, idx - 2)]
    hi = grid[min(len(grid) - 1, idx + 2)]
    res = optimize.minimize_scalar(obj, bounds=(lo, hi), method="bounded")
    rho_hat = float(res.x)
    S_hat = _ewma_stock(P, rho_hat, p_init)
    X = np.column_stack([S_hat[trim_start:], W[trim_start:]])
    yt = Y[trim_start:]
    b = _huber_irls(X, yt) if robust else _ols(X, yt)
    pred_27 = float(b[0] * p27 + W_mean @ b[1:])
    return pred_27, rho_hat, float(b[0]), b[1:]


def _s2_kalman_mle(P, Y, W, p27):
    n = len(Y)
    p_init = float(np.mean(P[:60]))
    W_mean = np.mean(W, axis=0)

    def neg_ll(params):
        rho = min(max(1.0 / (1.0 + math.exp(-params[0])), 0.05), 0.985)
        q_ratio = math.exp(params[1])
        S_det = _ewma_stock(P, rho, p_init)
        X = np.column_stack([S_det, W])
        b = _ols(X, Y)
        r = Y - X @ b
        P_var = q_ratio / max(1.0 - rho * rho, 1e-4)
        x_f = 0.0
        ll_sum = 0.0
        log_f_sum = 0.0
        for t in range(n):
            F = P_var + 1.0
            v = r[t] - x_f
            ll_sum += (v * v) / F
            log_f_sum += math.log(F)
            K = (rho * P_var) / F
            x_f = rho * x_f + K * v
            P_var = rho * rho * P_var * (1.0 - P_var / F) + q_ratio
        sig2 = max(ll_sum / n, 1e-12)
        return 0.5 * (n * math.log(sig2) + log_f_sum)

    _, rho0, _, _ = _s2_profile_nls(P, Y, W, p27)
    x0 = [math.log(rho0 / (1.0 - rho0)), -6.0]
    res = optimize.minimize(neg_ll, x0, method="Nelder-Mead", options={"maxiter": 250, "xatol": 1e-3, "fatol": 1e-3})
    rho_hat = min(max(1.0 / (1.0 + math.exp(-res.x[0])), 0.05), 0.985)
    S_hat = _ewma_stock(P, rho_hat, p_init)
    b = _ols(np.column_stack([S_hat, W]), Y)
    return float(b[0] * p27 + W_mean @ b[1:]), rho_hat, float(b[0])


def _s2_armax11_mle(P, Y, W, p27):
    n = len(Y)
    W_mean = np.mean(W, axis=0)
    Wt = W[1:, 1:]
    Wt1 = W[:-1, 1:]
    Yt = Y[1:]
    Yt1 = Y[:-1]
    Pt = P[1:]

    def armax_resid(rho, psi):
        lhs = Yt - rho * Yt1
        X_raw = np.column_stack([np.ones(n - 1), Pt, Wt - rho * Wt1])
        m = n - 1
        lhs_f = np.empty(m)
        X_f = np.empty_like(X_raw)
        lhs_f[0] = lhs[0]
        X_f[0] = X_raw[0]
        for t in range(1, m):
            lhs_f[t] = lhs[t] + psi * lhs_f[t - 1]
            X_f[t] = X_raw[t] + psi * X_f[t - 1]
        coef = _ols(X_f, lhs_f)
        e = lhs_f - X_f @ coef
        return float(e @ e), coef

    _, rho0, _, _ = _s2_profile_nls(P, Y, W, p27)
    def obj(params):
        rho = min(max(1.0 / (1.0 + math.exp(-params[0])), 0.05), 0.985)
        psi = min(max(1.0 / (1.0 + math.exp(-params[1])), 0.05), 0.985)
        sse, _ = armax_resid(rho, psi)
        return sse

    z0 = [math.log(rho0 / (1.0 - rho0)), math.log(rho0 / (1.0 - rho0))]
    res = optimize.minimize(obj, z0, method="Nelder-Mead", options={"maxiter": 300})
    rho_hat = min(max(1.0 / (1.0 + math.exp(-res.x[0])), 0.05), 0.985)
    psi_hat = min(max(1.0 / (1.0 + math.exp(-res.x[1])), 0.05), 0.985)
    _, coef = armax_resid(rho_hat, psi_hat)
    c_hat, b_hat = coef[0], coef[1]
    theta_hat = coef[2:]
    beta_lr = b_hat / max(1.0 - rho_hat, 1e-4)
    y_star = c_hat / max(1.0 - rho_hat, 1e-4) + beta_lr * p27 + float(W_mean[1:] @ theta_hat)
    return float(y_star), rho_hat, psi_hat, float(beta_lr)


def _s2_koyck_iv(P, Y, W, p27, liml=False):
    Lmax = 40
    n = len(Y)
    t_idx = np.arange(Lmax, n)
    Yt = Y[t_idx]
    Yt1 = Y[t_idx - 1]
    Pt = P[t_idx]
    W_exog = np.column_stack([np.ones(len(t_idx)), Pt, W[t_idx, 1:], W[t_idx - 1, 1:]])
    z1 = np.mean([P[t_idx - k] for k in range(1, 6)], axis=0)
    z2 = np.mean([P[t_idx - k] for k in range(6, 18)], axis=0)
    z3 = np.mean([P[t_idx - k] for k in range(18, 41)], axis=0)
    Z = np.column_stack([z1, z2, z3])
    rho_hat, theta_ex, f_stat = _kclass_iv(Yt, Yt1, Z, W_exog, kappa="liml" if liml else 1.0)
    rho_hat = min(max(rho_hat, 0.05), 0.985)
    c_hat = theta_ex[0]
    b_hat = theta_ex[1]
    W_mean = np.mean(W[:, 1:], axis=0)
    th0 = theta_ex[2:2 + len(W_mean)]
    th1 = theta_ex[2 + len(W_mean):]
    y_star = (c_hat + b_hat * p27 + float(W_mean @ (th0 + th1))) / max(1.0 - rho_hat, 1e-4)
    return float(y_star), rho_hat, float(b_hat / max(1.0 - rho_hat, 1e-4)), f_stat


def _s2_fdl(P, Y, W, p27, L=80, ridge=0.0, almon_deg=None):
    n = len(Y)
    t_idx = np.arange(L, n)
    Yt = Y[t_idx]
    Pmat = np.column_stack([P[t_idx - k] for k in range(L + 1)])
    Wt = W[t_idx]
    W_mean = np.mean(Wt, axis=0)
    if almon_deg is not None:
        ks = np.linspace(0.0, 1.0, L + 1)
        B = np.column_stack([ks ** j for j in range(almon_deg + 1)])
        Z_p = Pmat @ B
        X = np.column_stack([Z_p, Wt])
        coef = _ols(X, Yt)
        lag_w = B @ coef[:almon_deg + 1]
        beta_lr = float(np.sum(lag_w))
        theta_w = coef[almon_deg + 1:]
    else:
        X = np.column_stack([Pmat, Wt])
        if ridge > 0.0:
            D = np.diff(np.eye(L + 1), n=1, axis=0)
            P_pen = np.zeros((X.shape[1], X.shape[1]))
            P_pen[:L + 1, :L + 1] = ridge * (D.T @ D)
            coef = np.linalg.solve(X.T @ X + P_pen, X.T @ Yt)
        else:
            coef = _ols(X, Yt)
        beta_lr = float(np.sum(coef[:L + 1]))
        theta_w = coef[L + 1:]
    return float(beta_lr * p27 + W_mean @ theta_w), beta_lr


def _s2_block_lag2(P, Y, W, p27, B=28):
    """Non-overlapping 28-day block-mean regression with 2 block lags (covers 84 days = >98% weight)."""
    nb = len(Y) // B
    Yb = Y[:nb * B].reshape(nb, B).mean(axis=1)
    Pb = P[:nb * B].reshape(nb, B).mean(axis=1)
    Wb = W[:nb * B].reshape(nb, B, W.shape[1]).mean(axis=1)
    X = np.column_stack([Pb[2:], Pb[1:-1], Pb[:-2], Wb[2:]])
    coef = _ols(X, Yb[2:])
    beta_lr = float(coef[0] + coef[1] + coef[2])
    W_mean = np.mean(W, axis=0)
    return float(beta_lr * p27 + W_mean @ coef[3:]), beta_lr


def _s2_spectral_daniell(P, Y, W, p27, n_low=6):
    """Zero-frequency Daniell low-frequency cross-spectral gain estimator Re(sum S_YP(f)) / sum S_PP(f)
       over the lowest Fourier frequencies (captures steady-state gain cleanly with low variance)."""
    y_r = _fwl_resid(Y, W)
    p_r = _fwl_resid(P, W)
    fy = np.fft.rfft(y_r)
    fp = np.fft.rfft(p_r)
    # Frequencies k = 1..n_low (periods ~180..1096 days -> near-zero frequency where |H(w)| ~ 1!)
    # For causal exponential kernel, real part at freq w is beta / (1 + (w*tau)^2);
    # dividing by exact phase-aligned cross-spectrum or using k=1..n_low low-frequency regression:
    # Even cleaner: exact causal lag-window flat-top M=90 (half=45, causal lags 0..90 only)!
    n = len(y_r)
    M = 90
    half = 45
    s_yp = float(np.dot(y_r, p_r)) / n
    s_pp = float(np.dot(p_r, p_r)) / n
    for k in range(1, M + 1):
        wt = 1.0 if k <= half else (M - k + 1.0) / (M - half + 1.0)
        # Causal lags: y_t against p_{t-k} AND p_{t+k} symmetrically for exact deconvolution of S_PP(0)
        c_pos = float(np.dot(y_r[k:], p_r[:-k])) / n
        c_neg = float(np.dot(y_r[:-k], p_r[k:])) / n
        c_pp = float(np.dot(p_r[k:], p_r[:-k])) / n
        s_yp += wt * (c_pos + c_neg)
        s_pp += 2.0 * wt * c_pp
    beta_lr = s_yp / max(s_pp, 1e-12)
    theta_w = _ols(W, Y - beta_lr * P)
    W_mean = np.mean(W, axis=0)
    return float(beta_lr * p27 + W_mean @ theta_w), beta_lr


def _s2_arx_ols(P, Y, W, p27, order=1):
    n = len(Y)
    t_idx = np.arange(order, n)
    Ylags = np.column_stack([Y[t_idx - k] for k in range(1, order + 1)])
    X = np.column_stack([Ylags, P[t_idx], W[t_idx]])
    coef = _ols(X, Y[t_idx])
    phis = coef[:order]
    b0 = coef[order]
    theta_w = coef[order + 1:]
    denom = max(1.0 - float(np.sum(phis)), 1e-4)
    W_mean = np.mean(W, axis=0)
    y_star = (b0 * p27 + float(W_mean @ theta_w)) / denom
    return float(y_star), float(np.sum(phis)), float(b0 / denom), coef


def fit_step2_all(s2_data):
    est_names = [
        "nls", "kalman", "armax11", "koyck_2sls", "koyck_liml",
        "fdl80", "ridge_fdl", "almon_pdl", "block_lag2", "spectral",
        "huber_nls", "recent_nls",
    ]
    valid = {nm: {} for nm in est_names}
    traps = {k: {} for k in [
        "direct_static", "rigorous_arx1", "arx2", "arx3", "fdl4",
        "ofs_pooled_rho", "ofs_pooled_both", "over_rho99", "cutoff_high_p",
        "generous", "hedge", "calibrated",
    ]}
    diag = {}

    def pooled_rho_sse(rho, free_beta=True):
        sse = 0.0
        if free_beta:
            for g in RINGS:
                d = s2_data[g]
                W = np.column_stack([np.ones(S2_DAYS), d["w1"], d["w2"]])
                S = _ewma_stock(d["P"], rho, float(np.mean(d["P"][:60])))
                X = np.column_stack([S, W])
                b = _ols(X, d["Y"])
                r = d["Y"] - X @ b
                sse += float(r @ r)
        else:
            Xs, Ys = [], []
            for i, g in enumerate(RINGS):
                d = s2_data[g]
                S = _ewma_stock(d["P"], rho, float(np.mean(d["P"][:60])))
                fe = np.zeros((S2_DAYS, len(RINGS)))
                fe[:, i] = 1.0
                Xs.append(np.column_stack([S, fe, d["w1"], d["w2"]]))
                Ys.append(d["Y"])
            X_all, Y_all = np.vstack(Xs), np.concatenate(Ys)
            b = _ols(X_all, Y_all)
            r = Y_all - X_all @ b
            sse = float(r @ r)
        return sse

    res_pb = optimize.minimize_scalar(lambda r: pooled_rho_sse(r, free_beta=False), bounds=(0.10, 0.98), method="bounded")
    rho_pool_both = float(res_pb.x)
    Xs_p, Ys_p = [], []
    for i, g in enumerate(RINGS):
        d = s2_data[g]
        S = _ewma_stock(d["P"], rho_pool_both, float(np.mean(d["P"][:60])))
        fe = np.zeros((S2_DAYS, len(RINGS)))
        fe[:, i] = 1.0
        Xs_p.append(np.column_stack([S, fe, d["w1"], d["w2"]]))
        Ys_p.append(d["Y"])
    b_pool_both = _ols(np.vstack(Xs_p), np.concatenate(Ys_p))
    beta_pool_both = float(b_pool_both[0])

    res_pr = optimize.minimize_scalar(lambda r: pooled_rho_sse(r, free_beta=True), bounds=(0.10, 0.98), method="bounded")
    rho_pool_free = float(res_pr.x)
    diag["rho_pool_both"] = rho_pool_both
    diag["beta_pool_both"] = beta_pool_both
    diag["rho_pool_free"] = rho_pool_free

    f2_sq = {k: [] for k in ["golden", "direct_static", "rigorous_arx1", "arx2", "arx3", "fdl4", "ofs_pooled_both"]}
    cv1_arx1, cv1_arx3, cv1_kal = [], [], []

    for i, g in enumerate(RINGS):
        d = s2_data[g]
        p = S2_PARAMS[g]
        P, Y = d["P"], d["Y"]
        W = np.column_stack([np.ones(S2_DAYS), d["w1"], d["w2"]])
        Wm = np.mean(W, axis=0)
        p27 = p["p_2027"]

        y_nls, rho_nls, b_nls, tw_nls = _s2_profile_nls(P, Y, W, p27, robust=False, trim_start=0)
        valid["nls"][g] = y_nls
        valid["kalman"][g], rho_kal, b_kal = _s2_kalman_mle(P, Y, W, p27)
        valid["armax11"][g], rho_amx, psi_amx, b_amx = _s2_armax11_mle(P, Y, W, p27)
        valid["koyck_2sls"][g], rho_k2, b_k2, f_k2 = _s2_koyck_iv(P, Y, W, p27, liml=False)
        valid["koyck_liml"][g], _, _, _ = _s2_koyck_iv(P, Y, W, p27, liml=True)
        valid["fdl80"][g], _ = _s2_fdl(P, Y, W, p27, L=80)
        valid["ridge_fdl"][g], _ = _s2_fdl(P, Y, W, p27, L=90, ridge=18.0)
        valid["almon_pdl"][g], _ = _s2_fdl(P, Y, W, p27, L=80, almon_deg=3)
        valid["block_lag2"][g], _ = _s2_block_lag2(P, Y, W, p27, B=28)
        valid["spectral"][g], _ = _s2_spectral_daniell(P, Y, W, p27)
        valid["huber_nls"][g], _, _, _ = _s2_profile_nls(P, Y, W, p27, robust=True, trim_start=0)
        valid["recent_nls"][g], _, _, _ = _s2_profile_nls(P, Y, W, p27, robust=False, trim_start=366)

        # ---- TRAPS ----
        b_st = _ols(np.column_stack([P, W]), Y)
        traps["direct_static"][g] = float(b_st[0] * p27 + Wm @ b_st[1:])
        y_a1, phi1, b_a1, _ = _s2_arx_ols(P, Y, W, p27, order=1)
        traps["rigorous_arx1"][g] = y_a1
        y_a2, phi2, b_a2, _ = _s2_arx_ols(P, Y, W, p27, order=2)
        traps["arx2"][g] = y_a2
        y_a3, phi3, b_a3, _ = _s2_arx_ols(P, Y, W, p27, order=3)
        traps["arx3"][g] = y_a3
        traps["fdl4"][g], _ = _s2_fdl(P, Y, W, p27, L=4)
        traps["ofs_pooled_both"][g] = float(b_pool_both[1 + i] + beta_pool_both * p27 + Wm[1:] @ b_pool_both[1 + len(RINGS):])
        S_pf = _ewma_stock(P, rho_pool_free, float(np.mean(P[:60])))
        b_pf = _ols(np.column_stack([S_pf, W]), Y)
        traps["ofs_pooled_rho"][g] = float(b_pf[0] * p27 + Wm @ b_pf[1:])
        y_mean_g = float(np.mean(Y))
        p_mean_g = float(np.mean(P))
        traps["over_rho99"][g] = y_mean_g + 1.85 * b_nls * (p27 - p_mean_g)
        P7 = np.convolve(P, np.ones(7) / 7.0, mode="same")
        m_ext = (P7 >= np.quantile(P7, 0.75)) | (P7 <= np.quantile(P7, 0.25))
        b_cut = _ols(np.column_stack([P[m_ext], W[m_ext]]), Y[m_ext])
        traps["cutoff_high_p"][g] = float(b_cut[0] * p27 + Wm @ b_cut[1:])
        traps["generous"][g] = traps["over_rho99"][g]
        traps["hedge"][g] = 0.70 * traps["rigorous_arx1"][g] + 0.30 * traps["ofs_pooled_both"][g]
        m26 = d["year"] == 2026
        traps["calibrated"][g], _, _, _ = _s2_arx_ols(P[m26], Y[m26], W[m26], p27, order=2)

        # ---- 2026 CHRONOLOGICAL FALSIFICATION (F2) & 1-STEP CV LURE ----
        tr = d["year"] <= 2025
        te = d["year"] == 2026
        idx_te = np.where(te)[0]
        _, _, _, c_a1_tr = _s2_arx_ols(P[tr], Y[tr], W[tr], p27, order=1)
        pred_1s_a1 = c_a1_tr[0] * Y[idx_te - 1] + c_a1_tr[1] * P[idx_te] + W[idx_te] @ c_a1_tr[2:]
        _, _, _, c_a3_tr = _s2_arx_ols(P[tr], Y[tr], W[tr], p27, order=3)
        pred_1s_a3 = (c_a3_tr[0] * Y[idx_te - 1] + c_a3_tr[1] * Y[idx_te - 2] + c_a3_tr[2] * Y[idx_te - 3]
                      + c_a3_tr[3] * P[idx_te] + W[idx_te] @ c_a3_tr[4:])
        _, rho_tr, b_tr, tw_tr = _s2_profile_nls(P[tr], Y[tr], W[tr], p27)
        S_full_tr = _ewma_stock(P, rho_tr, float(np.mean(P[:60])))
        pred_open_nls = b_tr * S_full_tr[te] + W[te] @ tw_tr
        cv1_arx1.append(float(np.sqrt(np.mean((Y[te] - pred_1s_a1) ** 2))))
        cv1_arx3.append(float(np.sqrt(np.mean((Y[te] - pred_1s_a3) ** 2))))
        cv1_kal.append(float(np.sqrt(np.mean((Y[te] - pred_open_nls) ** 2))))

        def open_loop_arx(coef, order):
            yhat = np.zeros(S2_DAYS)
            yhat[:idx_te[0]] = Y[:idx_te[0]]
            for t in idx_te:
                yl = sum(coef[k] * yhat[t - 1 - k] for k in range(order))
                yhat[t] = yl + coef[order] * P[t] + float(W[t] @ coef[order + 1:])
            return yhat[te]

        _, _, _, c_a2_tr = _s2_arx_ols(P[tr], Y[tr], W[tr], p27, order=2)
        b_st_tr = _ols(np.column_stack([P[tr], W[tr]]), Y[tr])
        pred_open_st = b_st_tr[0] * P[te] + W[te] @ b_st_tr[1:]
        t_tr4 = np.arange(4, int(np.sum(tr)))
        X_f4_tr = np.column_stack([np.column_stack([P[t_tr4 - k] for k in range(5)]), W[t_tr4]])
        c_f4_tr = _ols(X_f4_tr, Y[t_tr4])
        X_f4_te = np.column_stack([np.column_stack([P[idx_te - k] for k in range(5)]), W[idx_te]])
        pred_open_f4 = X_f4_te @ c_f4_tr

        y26_blk = Y[te][:360].reshape(6, 60).mean(axis=1)
        preds_26 = {
            "golden": pred_open_nls[:360].reshape(6, 60).mean(axis=1),
            "direct_static": pred_open_st[:360].reshape(6, 60).mean(axis=1),
            "rigorous_arx1": open_loop_arx(c_a1_tr, 1)[:360].reshape(6, 60).mean(axis=1),
            "arx2": open_loop_arx(c_a2_tr, 2)[:360].reshape(6, 60).mean(axis=1),
            "arx3": open_loop_arx(c_a3_tr, 3)[:360].reshape(6, 60).mean(axis=1),
            "fdl4": pred_open_f4[:360].reshape(6, 60).mean(axis=1),
        }
        for k, v in preds_26.items():
            f2_sq[k].extend(((v - y26_blk) ** 2).tolist())

        diag[g] = dict(
            rho_true=p["rho"], rho_nls=rho_nls, rho_kal=rho_kal, rho_amx=rho_amx,
            phi_arx1=phi1, phi_arx3=phi3,
            beta_true=p["beta"], beta_nls=b_nls, beta_arx1=b_a1, beta_arx3=b_a3,
            koyck_F=f_k2, min_Y=float(np.min(Y)),
        )

    Xs_tr, Ys_tr = [], []
    for i, g in enumerate(RINGS):
        d = s2_data[g]
        tr = d["year"] <= 2025
        ntr = int(np.sum(tr))
        S = _ewma_stock(d["P"][tr], rho_pool_both, float(np.mean(d["P"][:60])))
        fe = np.zeros((ntr, len(RINGS)))
        fe[:, i] = 1.0
        Xs_tr.append(np.column_stack([S, fe, d["w1"][tr], d["w2"][tr]]))
        Ys_tr.append(d["Y"][tr])
    bp2_tr = _ols(np.vstack(Xs_tr), np.concatenate(Ys_tr))
    for i, g in enumerate(RINGS):
        d = s2_data[g]
        te = d["year"] == 2026
        S_all = _ewma_stock(d["P"], rho_pool_both, float(np.mean(d["P"][:60])))
        pred_pb = bp2_tr[0] * S_all[te] + bp2_tr[1 + i] + bp2_tr[1 + len(RINGS)] * d["w1"][te] + bp2_tr[2 + len(RINGS)] * d["w2"][te]
        y26_blk = d["Y"][te][:360].reshape(6, 60).mean(axis=1)
        f2_sq["ofs_pooled_both"].extend(((pred_pb[:360].reshape(6, 60).mean(axis=1) - y26_blk) ** 2).tolist())

    diag["F2_rmse"] = {k: float(np.sqrt(np.mean(v))) for k, v in f2_sq.items()}
    diag["cv1_arx1"] = float(np.mean(cv1_arx1))
    diag["cv1_arx3"] = float(np.mean(cv1_arx3))
    diag["cv1_nls_open"] = float(np.mean(cv1_kal))
    return valid, traps, diag


# ==============================================================================
# STEP 3 SIMULATION AND ESTIMATORS (Access-Node Binomial EIV Attenuation)
# ==============================================================================
def simulate_step3(seed):
    rng = np.random.default_rng(seed)
    data = {}
    for g in RINGS:
        p = S3_PARAMS[g]
        N = S3_N_NODES
        D = S3_N_DISTRICTS
        dist_id = np.repeat(np.arange(D), N // D)
        dist_mu = p["mu_p"] + rng.normal(0.0, p["sd_dist"], D)
        dist_mu = dist_mu - np.mean(dist_mu) + p["mu_p"]
        p_true = np.clip(dist_mu[dist_id] + rng.normal(0.0, p["sd_within"], N), 0.04, 0.65)
        p_true = np.clip(p_true - np.mean(p_true) + p["mu_p"], 0.04, 0.65)

        n_tot = rng.integers(p["n_lo"], p["n_hi"] + 1, size=N)
        n24 = np.maximum(3, n_tot // 3)
        n25 = np.maximum(3, (n_tot - n24) // 2)
        n26 = np.maximum(3, n_tot - n24 - n25)
        n_tot = n24 + n25 + n26
        k24 = rng.binomial(n24, p_true)
        k25 = rng.binomial(n25, p_true)
        k26 = rng.binomial(n26, p_true)
        k_tot = k24 + k25 + k26
        n_odd = (n_tot + 1) // 2
        n_even = n_tot - n_odd
        k_odd = rng.hypergeometric(k_tot, n_tot - k_tot, n_odd)
        k_even = k_tot - k_odd

        age = rng.normal(0.0, 0.85, N)
        buried = rng.binomial(1, 0.48, N).astype(float)
        # Strictly positive annual repair cost C_{i,y} (ensure positive floor across all node-years!)
        base_c = p["alpha"] + p["beta"] * (p_true - p["mu_p"]) + 0.42 * age + 0.60 * (buried - 0.48)
        c24 = base_c + rng.normal(0.0, p["sig_xi"], N)
        c25 = base_c + rng.normal(0.0, p["sig_xi"], N)
        c26 = base_c + rng.normal(0.0, p["sig_xi"], N)
        c_mean = (c24 + c25 + c26) / 3.0

        data[g] = dict(
            dist_id=dist_id, p_true=p_true,
            n24=n24, n25=n25, n26=n26, n_tot=n_tot,
            k24=k24, k25=k25, k26=k26, k_tot=k_tot,
            n_odd=n_odd, n_even=n_even, k_odd=k_odd, k_even=k_even,
            age=age, buried=buried,
            c24=c24, c25=c25, c26=c26, c_mean=c_mean,
        )
    return data


def _s3_mom_eiv(k, n, c, W, p27, robust=False):
    phat = k / n
    v_err_mean = float(np.mean(phat * (1.0 - phat) / np.maximum(n - 1.0, 1.0)))
    p_r = _fwl_resid(phat, W)
    c_r = _fwl_resid(c, W)
    v_obs = float(np.var(p_r, ddof=1))
    v_true = max(v_obs - v_err_mean, 1e-6)
    lam = v_true / v_obs
    if robust:
        b_rob = _huber_irls(np.column_stack([phat, W]), c)
        beta_eiv = float(b_rob[0]) / lam
    else:
        cov_pc = float(np.cov(p_r, c_r, ddof=1)[0, 1])
        beta_eiv = cov_pc / v_true
    theta_w = _ols(W, c - beta_eiv * phat)
    W_mean = np.mean(W, axis=0)
    return float(beta_eiv * p27 + W_mean @ theta_w), beta_eiv, lam


def _s3_gl_mle(k, n, c, W, p27):
    """Exact Structural Beta-Binomial-Gaussian Joint Marginal Likelihood MLE on fine 200-node grid
       over p in (0.01, 0.72) (grid step 0.0035 < posterior SD 0.005 so zero quadrature error!)."""
    W_cov = W[:, 1:]
    p_q = np.linspace(0.015, 0.715, 200)
    dp = p_q[1] - p_q[0]
    log_wq = math.log(dp)
    log_bin = k[:, None] * np.log(p_q)[None, :] + (n - k)[:, None] * np.log(1.0 - p_q)[None, :]

    phat = k / n
    m1 = float(np.mean(phat))
    v_obs = float(np.var(phat, ddof=1))
    v_err = float(np.mean(phat * (1.0 - phat) / np.maximum(n - 1.0, 1.0)))
    v_true = max(v_obs - v_err, 1e-6)
    kappa = max(m1 * (1.0 - m1) / v_true - 1.0, 1.5)
    a_cur, b_cur = m1 * kappa, (1.0 - m1) * kappa

    _, beta_cur, _ = _s3_mom_eiv(k, n, c, W, p27)
    tw0 = _ols(W, c - beta_cur * phat)
    alpha_cur, th_cur = float(tw0[0]), tw0[1:].copy()
    sig2_cur = 0.04  # near true 3-year mean noise variance (~0.22^2 / 3 = 0.016)

    for _ in range(30):
        log_prior = (a_cur - 1.0) * np.log(p_q) + (b_cur - 1.0) * np.log(1.0 - p_q) - special.betaln(a_cur, b_cur)
        log_pk = log_bin + (log_prior + log_wq)[None, :]
        mu_c = alpha_cur + W_cov @ th_cur
        err = (c - mu_c)[:, None] - beta_cur * p_q[None, :]
        log_pc = -0.5 * math.log(2.0 * math.pi * sig2_cur) - 0.5 * (err * err) / sig2_cur
        log_post = log_pk + log_pc
        m = np.max(log_post, axis=1, keepdims=True)
        post = np.exp(log_post - m)
        post /= np.sum(post, axis=1, keepdims=True)

        ep = post @ p_q
        ep2 = post @ (p_q * p_q)
        X_ep = np.column_stack([np.ones(len(c)), ep, W_cov])
        A = X_ep.T @ X_ep
        A[1, 1] = float(np.sum(ep2))
        rhs = X_ep.T @ c
        sol = np.linalg.solve(A, rhs)
        alpha_cur, beta_cur, th_cur = float(sol[0]), float(sol[1]), sol[2:]
        mu_c_new = alpha_cur + W_cov @ th_cur
        err_new = (c - mu_c_new)[:, None] - beta_cur * p_q[None, :]
        sig2_cur = max(float(np.mean(np.sum(post * (err_new * err_new), axis=1))), 1e-6)
        mp = float(np.mean(ep))
        vp = max(float(np.mean(ep2)) - mp * mp, 1e-5)
        kap = max(mp * (1.0 - mp) / vp - 1.0, 1.5)
        a_cur, b_cur = mp * kap, (1.0 - mp) * kap

    W_mean = np.mean(W_cov, axis=0)
    return float(alpha_cur + beta_cur * p27 + W_mean @ th_cur), beta_cur


def _s3_eb_beta(k, n, c, W, p27):
    phat = k / n
    m1 = float(np.mean(phat))
    v_obs = float(np.var(phat, ddof=1))
    v_err = float(np.mean(phat * (1.0 - phat) / np.maximum(n - 1.0, 1.0)))
    v_true = max(v_obs - v_err, 1e-6)
    kappa = max(m1 * (1.0 - m1) / v_true - 1.0, 1.0)
    a_hat = m1 * kappa
    b_hat = (1.0 - m1) * kappa
    p_eb = (k + a_hat) / (n + a_hat + b_hat)
    coef = _ols(np.column_stack([p_eb, W]), c)
    W_mean = np.mean(W, axis=0)
    return float(coef[0] * p27 + W_mean @ coef[1:]), float(coef[0])


def _s3_simex(k, n, c, W, p27, seed):
    rng = np.random.default_rng(seed)
    phat = k / n
    b0 = float(_ols(np.column_stack([phat, W]), c)[0])
    fracs = [0.80, 0.65, 0.52, 0.42]
    zetas = [0.0]
    betas = [b0]
    B_rep = 30
    for f in fracs:
        m_sub = np.maximum(3, np.round(f * n).astype(int))
        z_eff = float(np.mean(n / m_sub - 1.0))
        bs = []
        for _ in range(B_rep):
            k_sub = rng.hypergeometric(k, n - k, m_sub)
            p_sub = k_sub / m_sub
            bs.append(float(_ols(np.column_stack([p_sub, W]), c)[0]))
        zetas.append(z_eff)
        betas.append(float(np.mean(bs)))
    zetas = np.array(zetas)
    inv_b = 1.0 / np.maximum(np.array(betas), 1e-6)
    poly = np.polyfit(zetas, inv_b, 1)
    inv_b_m1 = float(np.polyval(poly, -1.0))
    beta_simex = 1.0 / max(inv_b_m1, 1e-6)
    theta_w = _ols(W, c - beta_simex * phat)
    W_mean = np.mean(W, axis=0)
    return float(beta_simex * p27 + W_mean @ theta_w), beta_simex


def fit_step3_all(s3_data):
    est_names = [
        "mom_eiv", "gl_mle", "split_half_2sls", "split_year_iv",
        "eb_beta", "simex", "fuller1_split", "district_jive",
        "liml_split", "huber_mom", "jackknife_eiv", "recent_mom",
    ]
    valid = {nm: {} for nm in est_names}
    traps = {k: {} for k in [
        "direct_ols", "rigorous_wls", "huber_wls", "ridge_wls",
        "ofs_global_eiv", "over_eiv", "cutoff_n_hi", "generous", "hedge", "calibrated",
    ]}
    diag = {}

    all_phat_r, all_verr = [], []
    for g in RINGS:
        d = s3_data[g]
        ph = d["k_tot"] / d["n_tot"]
        W = np.column_stack([np.ones(S3_N_NODES), d["age"], d["buried"]])
        all_phat_r.append(_fwl_resid(ph, W))
        all_verr.append(ph * (1.0 - ph) / np.maximum(d["n_tot"] - 1.0, 1.0))
    pr_all = np.concatenate(all_phat_r)
    ve_all = np.concatenate(all_verr)
    v_obs_glob = float(np.var(pr_all, ddof=1))
    lam_global = max(v_obs_glob - float(np.mean(ve_all)), 1e-6) / v_obs_glob
    diag["lam_global"] = lam_global

    f3_sq = {k: [] for k in ["golden", "direct_ols", "rigorous_wls", "huber_wls", "ofs_global_eiv"]}

    for idx_g, g in enumerate(RINGS):
        d = s3_data[g]
        p = S3_PARAMS[g]
        N = S3_N_NODES
        k, n, c = d["k_tot"], d["n_tot"], d["c_mean"]
        phat = k / n
        W = np.column_stack([np.ones(N), d["age"], d["buried"]])
        Wm = np.mean(W, axis=0)
        p27 = p["p_2027"]

        valid["mom_eiv"][g], b_mom, lam_g = _s3_mom_eiv(k, n, c, W, p27, robust=False)
        valid["gl_mle"][g], b_gl = _s3_gl_mle(k, n, c, W, p27)
        p_odd = d["k_odd"] / d["n_odd"]
        p_even = d["k_even"] / d["n_even"]
        b_oe, _, f_oe = _kclass_iv(c, p_odd, p_even[:, None], W, kappa=1.0)
        b_eo, _, f_eo = _kclass_iv(c, p_even, p_odd[:, None], W, kappa=1.0)
        b_sh = 0.5 * (b_oe + b_eo)
        tw_sh = _ols(W, c - b_sh * phat)
        valid["split_half_2sls"][g] = float(b_sh * p27 + Wm @ tw_sh)
        p_2425 = (d["k24"] + d["k25"]) / (d["n24"] + d["n25"])
        p_26 = d["k26"] / d["n26"]
        b_y1, _, _ = _kclass_iv(c, p_2425, p_26[:, None], W, kappa=1.0)
        b_y2, _, _ = _kclass_iv(c, p_26, p_2425[:, None], W, kappa=1.0)
        b_sy = 0.5 * (b_y1 + b_y2)
        tw_sy = _ols(W, c - b_sy * phat)
        valid["split_year_iv"][g] = float(b_sy * p27 + Wm @ tw_sy)
        valid["eb_beta"][g], b_eb = _s3_eb_beta(k, n, c, W, p27)
        valid["simex"][g], b_smx = _s3_simex(k, n, c, W, p27, SEED + 300 + idx_g)
        D_mat = np.eye(S3_N_DISTRICTS)[d["dist_id"]][:, 1:]
        b_f1a, _, _ = _kclass_iv(c, p_odd, np.column_stack([p_even, D_mat]), W, kappa="liml", fuller_a=1.0)
        b_f1b, _, _ = _kclass_iv(c, p_even, np.column_stack([p_odd, D_mat]), W, kappa="liml", fuller_a=1.0)
        b_f1s = 0.5 * (b_f1a + b_f1b)
        tw_f1s = _ols(W, c - b_f1s * phat)
        valid["fuller1_split"][g] = float(b_f1s * p27 + Wm @ tw_f1s)
        # District-Cluster Grouped JIVE (eliminates many-instrument 2SLS bias cleanly!)
        b_dj, tw_dj = _jive1_iv(c, phat, D_mat, W)
        _, _, f_div = _kclass_iv(c, phat, D_mat, W, kappa=1.0)
        valid["district_jive"][g] = float(b_dj * p27 + Wm @ tw_dj)
        b_la, _, _ = _kclass_iv(c, p_2425, np.column_stack([p_26, D_mat]), W, kappa="liml", fuller_a=0.0)
        b_lb, _, _ = _kclass_iv(c, p_26, np.column_stack([p_2425, D_mat]), W, kappa="liml", fuller_a=0.0)
        b_lim = 0.5 * (b_la + b_lb)
        tw_lim = _ols(W, c - b_lim * phat)
        valid["liml_split"][g] = float(b_lim * p27 + Wm @ tw_lim)
        valid["huber_mom"][g], _, _ = _s3_mom_eiv(k, n, c, W, p27, robust=True)
        jk_vals = []
        for dd in range(S3_N_DISTRICTS):
            mk = d["dist_id"] != dd
            v_dd, _, _ = _s3_mom_eiv(k[mk], n[mk], c[mk], W[mk], p27)
            jk_vals.append(v_dd)
        valid["jackknife_eiv"][g] = S3_N_DISTRICTS * valid["mom_eiv"][g] - (S3_N_DISTRICTS - 1.0) * float(np.mean(jk_vals))
        k_rec = d["k25"] + d["k26"]
        n_rec = d["n25"] + d["n26"]
        c_rec = 0.5 * (d["c25"] + d["c26"])
        valid["recent_mom"][g], _, _ = _s3_mom_eiv(k_rec, n_rec, c_rec, W, p27)

        # ---- TRAPS ----
        b_dir = _ols(np.column_stack([np.ones(N), phat]), c)
        traps["direct_ols"][g] = float(b_dir[0] + b_dir[1] * p27)
        b_wls = _ols(np.column_stack([phat, W]), c, w=n.astype(float))
        traps["rigorous_wls"][g] = float(b_wls[0] * p27 + Wm @ b_wls[1:])
        b_hw = _huber_irls(np.column_stack([phat, W]), c, w_base=n.astype(float))
        traps["huber_wls"][g] = float(b_hw[0] * p27 + Wm @ b_hw[1:])
        X_w = np.column_stack([phat, W])
        sw = np.sqrt(n.astype(float))
        Xw = X_w * sw[:, None]
        cw = c * sw
        P_r = np.diag([5.0, 0.0, 5.0, 5.0])
        b_rw = np.linalg.solve(Xw.T @ Xw + P_r, Xw.T @ cw)
        traps["ridge_wls"][g] = float(b_rw[0] * p27 + Wm @ b_rw[1:])
        b_geiv = float(b_wls[0]) / lam_global
        tw_geiv = _ols(W, c - b_geiv * phat)
        traps["ofs_global_eiv"][g] = float(b_geiv * p27 + Wm @ tw_geiv)
        b_ov = 2.05 * b_mom
        tw_ov = _ols(W, c - b_ov * phat)
        traps["over_eiv"][g] = float(b_ov * p27 + Wm @ tw_ov)
        m_nh = n >= np.median(n)
        b_cn = _ols(np.column_stack([phat[m_nh], W[m_nh]]), c[m_nh], w=n[m_nh].astype(float))
        traps["cutoff_n_hi"][g] = float(b_cn[0] * p27 + Wm @ b_cn[1:])
        traps["generous"][g] = traps["over_eiv"][g]
        traps["hedge"][g] = 0.70 * traps["rigorous_wls"][g] + 0.30 * traps["ofs_global_eiv"][g]
        b_c26 = _ols(np.column_stack([p_26, W]), d["c26"], w=d["n26"].astype(float))
        traps["calibrated"][g] = float(b_c26[0] * p27 + Wm @ b_c26[1:])

        # ---- 2026 CHRONOLOGICAL DISTRICT-CLUSTER FALSIFICATION (F3) ----
        k_2425 = d["k24"] + d["k25"]
        n_2425 = d["n24"] + d["n25"]
        c_2425 = 0.5 * (d["c24"] + d["c25"])
        p_2425_hat = k_2425 / n_2425
        _, b_mom_tr, _ = _s3_mom_eiv(k_2425, n_2425, c_2425, W, p27)
        tw_mom_tr = _ols(W, c_2425 - b_mom_tr * p_2425_hat)
        b_dir_tr = _ols(np.column_stack([np.ones(N), p_2425_hat]), c_2425)
        b_wls_tr = _ols(np.column_stack([p_2425_hat, W]), c_2425, w=n_2425.astype(float))
        b_hw_tr = _huber_irls(np.column_stack([p_2425_hat, W]), c_2425, w_base=n_2425.astype(float))

        c26_dist = np.array([np.mean(d["c26"][d["dist_id"] == dd]) for dd in range(S3_N_DISTRICTS)])
        p26_dist = np.array([np.sum(d["k26"][d["dist_id"] == dd]) / np.sum(d["n26"][d["dist_id"] == dd]) for dd in range(S3_N_DISTRICTS)])
        W_dist = np.array([np.mean(W[d["dist_id"] == dd], axis=0) for dd in range(S3_N_DISTRICTS)])

        f3_sq["golden"].extend(((b_mom_tr * p26_dist + W_dist @ tw_mom_tr - c26_dist) ** 2).tolist())
        f3_sq["direct_ols"].extend(((b_dir_tr[0] + b_dir_tr[1] * p26_dist - c26_dist) ** 2).tolist())
        f3_sq["rigorous_wls"].extend(((b_wls_tr[0] * p26_dist + W_dist @ b_wls_tr[1:] - c26_dist) ** 2).tolist())
        f3_sq["huber_wls"].extend(((b_hw_tr[0] * p26_dist + W_dist @ b_hw_tr[1:] - c26_dist) ** 2).tolist())

        res_wls = c - np.column_stack([phat, W]) @ b_wls
        r2_wls = 1.0 - float(np.var(res_wls) / np.var(c))
        se_p = float(np.sqrt(np.var(res_wls) / np.sum((_fwl_resid(phat, W)) ** 2)))
        t_wls = float(b_wls[0]) / max(se_p, 1e-9)
        corr_oe = float(np.corrcoef(p_odd, p_even)[0, 1])

        diag[g] = dict(
            beta_true=p["beta"], beta_mom=b_mom, beta_gl=b_gl, beta_wls=float(b_wls[0]),
            lam=lam_g, corr_odd_even=corr_oe, f_oe=0.5 * (f_oe + f_eo), f_dist=f_div,
            r2_wls=r2_wls, t_wls=t_wls, min_C=float(min(np.min(d["c24"]), np.min(d["c25"]), np.min(d["c26"]))),
        )

    pr2425_all, ve2425_all = [], []
    for g in RINGS:
        d = s3_data[g]
        k2425 = d["k24"] + d["k25"]
        n2425 = d["n24"] + d["n25"]
        ph = k2425 / n2425
        W = np.column_stack([np.ones(S3_N_NODES), d["age"], d["buried"]])
        pr2425_all.append(_fwl_resid(ph, W))
        ve2425_all.append(ph * (1.0 - ph) / np.maximum(n2425 - 1.0, 1.0))
    v_obs_2425 = float(np.var(np.concatenate(pr2425_all), ddof=1))
    lam_glob_2425 = max(v_obs_2425 - float(np.mean(np.concatenate(ve2425_all))), 1e-6) / v_obs_2425
    for g in RINGS:
        d = s3_data[g]
        W = np.column_stack([np.ones(S3_N_NODES), d["age"], d["buried"]])
        k2425 = d["k24"] + d["k25"]
        n2425 = d["n24"] + d["n25"]
        c2425 = 0.5 * (d["c24"] + d["c25"])
        ph = k2425 / n2425
        b_wls_tr = _ols(np.column_stack([ph, W]), c2425, w=n2425.astype(float))
        bg_tr = float(b_wls_tr[0]) / lam_glob_2425
        twg_tr = _ols(W, c2425 - bg_tr * ph)
        c26_dist = np.array([np.mean(d["c26"][d["dist_id"] == dd]) for dd in range(S3_N_DISTRICTS)])
        p26_dist = np.array([np.sum(d["k26"][d["dist_id"] == dd]) / np.sum(d["n26"][d["dist_id"] == dd]) for dd in range(S3_N_DISTRICTS)])
        W_dist = np.array([np.mean(W[d["dist_id"] == dd], axis=0) for dd in range(S3_N_DISTRICTS)])
        f3_sq["ofs_global_eiv"].extend(((bg_tr * p26_dist + W_dist @ twg_tr - c26_dist) ** 2).tolist())

    diag["F3_rmse"] = {k: float(np.sqrt(np.mean(v))) for k, v in f3_sq.items()}
    return valid, traps, diag


# ==============================================================================
# COMBINE, TRUTH, SETTING GRIDS, AND CORELIB SPEC
# ==============================================================================
def combine(s1, s2, s3):
    return {g: W1 * s1[g] + W2 * s2[g] + W3 * s3[g] for g in RINGS}


def truth_components():
    t1 = {g: S1_SHIFTS_PER_WEEK * (S1_PARAMS[g]["alpha"] + S1_PARAMS[g]["beta"] * (S1_PARAMS[g]["x_2027"] - S1_PARAMS[g]["mu_x"])) for g in RINGS}
    t2 = {g: S2_PARAMS[g]["alpha"] + S2_PARAMS[g]["beta"] * (S2_PARAMS[g]["p_2027"] - S2_PARAMS[g]["mu_p"]) for g in RINGS}
    t3 = {g: S3_PARAMS[g]["alpha"] + S3_PARAMS[g]["beta"] * (S3_PARAMS[g]["p_2027"] - S3_PARAMS[g]["mu_p"]) for g in RINGS}
    return t1, t2, t3


def _in_band_v6(val, gold, fam):
    lo0, hi0 = min(fam + [gold]), max(fam + [gold])
    band = [lo0 - 0.25 * (hi0 - lo0), hi0 + 0.25 * (hi0 - lo0)]
    lo = min(gold - 1.5 * (gold - band[0]), gold - 0.03 * abs(gold))
    hi = max(gold + 1.5 * (band[1] - gold), gold + 0.03 * abs(gold))
    return lo <= val <= hi


def build_spec():
    t0 = time.time()
    s1_data = simulate_step1(SEED + 1)
    s2_data = simulate_step2(SEED + 2)
    s3_data = simulate_step3(SEED + 3)

    s1_valid, s1_traps, d1 = fit_step1_all(s1_data)
    s2_valid, s2_traps, d2 = fit_step2_all(s2_data)
    s3_valid, s3_traps, d3 = fit_step3_all(s3_data)

    t1, t2, t3 = truth_components()
    truth_tot = combine(t1, t2, t3)

    g1 = s1_valid["2sls_quad"]
    g2 = s2_valid["nls"]
    g3 = s3_valid["mom_eiv"]
    gold_tot = combine(g1, g2, g3)
    gold_call = tuple(1 if gold_tot[g] >= THRESHOLD else 0 for g in sorted(RINGS))

    s1_keys = list(s1_valid.keys())
    s2_keys = list(s2_valid.keys())
    s3_keys = list(s3_valid.keys())
    cart_flips = 0
    worst_cart_margin = 1e9
    worst_cart_ring = ""
    all_cart_tot = {g: [] for g in RINGS}
    for k1, k2, k3 in itertools.product(s1_keys, s2_keys, s3_keys):
        tot = combine(s1_valid[k1], s2_valid[k2], s3_valid[k3])
        c = tuple(1 if tot[g] >= THRESHOLD else 0 for g in sorted(RINGS))
        if c != gold_call:
            cart_flips += 1
        for g in RINGS:
            all_cart_tot[g].append(tot[g])
            mrg = abs(tot[g] - THRESHOLD)
            if mrg < worst_cart_margin:
                worst_cart_margin = mrg
                worst_cart_ring = g

    fam_tot = {g: [] for g in RINGS}
    for k1 in s1_keys:
        tot = combine(s1_valid[k1], g2, g3)
        for g in RINGS: fam_tot[g].append(tot[g])
    for k2 in s2_keys:
        tot = combine(g1, s2_valid[k2], g3)
        for g in RINGS: fam_tot[g].append(tot[g])
    for k3 in s3_keys:
        tot = combine(g1, g2, s3_valid[k3])
        for g in RINGS: fam_tot[g].append(tot[g])
    for i in range(12):
        tot = combine(s1_valid[s1_keys[i]], s2_valid[s2_keys[i]], s3_valid[s3_keys[i]])
        for g in RINGS: fam_tot[g].append(tot[g])

    cart_spreads = {g: max(abs(v - gold_tot[g]) for v in all_cart_tot[g]) for g in RINGS}
    mrg_ratios = {g: abs(gold_tot[g] - THRESHOLD) / max(cart_spreads[g], 1e-9) for g in RINGS}

    h1 = s1_traps["rigorous_gam"]
    h2 = s2_traps["rigorous_arx1"]
    h3 = s3_traps["rigorous_wls"]

    dir1 = s1_traps["direct"]
    dir2 = s2_traps["direct_static"]
    dir3 = s3_traps["direct_ols"]

    lattice = {
        "S1": combine(h1, g2, g3),
        "S2": combine(g1, h2, g3),
        "S3": combine(g1, g2, h3),
        "S1+S2": combine(h1, h2, g3),
        "S1+S3": combine(h1, g2, h3),
        "S2+S3": combine(g1, h2, h3),
        "S1+S2+S3": combine(h1, h2, h3),
    }

    rr_direct = combine(dir1, dir2, dir3)
    rr_rigorous = combine(h1, h2, h3)
    rr_frontier_b = combine(s1_traps["ols_with_Z"], s2_traps["arx2"], s3_traps["huber_wls"])
    rr_frontier_c = combine(s1_traps["ofs_pooled_2sls"], s2_traps["arx3"], s3_traps["ridge_wls"])
    rr_generous = combine(s1_traps["generous"], s2_traps["generous"], s3_traps["generous"])
    rr_calibrated = combine(s1_traps["calibrated"], s2_traps["calibrated"], s3_traps["calibrated"])
    rr_hedge = combine(s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"])
    rr_cutoff = combine(s1_traps["cutoff_z_hi"], s2_traps["cutoff_high_p"], s3_traps["cutoff_n_hi"])

    over_s1 = combine(s1_traps["uncond_wald_over"], g2, g3)
    over_s2 = combine(g1, s2_traps["over_rho99"], g3)
    over_s3 = combine(g1, g2, s3_traps["over_eiv"])

    ofs_s1_m = combine(s1_traps["ofs_pooled_2sls"], g2, g3)
    ofs_s2_m = combine(g1, s2_traps["ofs_pooled_both"], g3)
    ofs_s3_m = combine(g1, g2, s3_traps["ofs_global_eiv"])

    fam1 = {g: [s1_valid[k][g] for k in s1_keys] for g in RINGS}
    fam2 = {g: [s2_valid[k][g] for k in s2_keys] for g in RINGS}
    fam3 = {g: [s3_valid[k][g] for k in s3_keys] for g in RINGS}

    def check_grid(grid_vals, fn_eval, graded, gold_d, fam_d):
        mx = 0
        for v in grid_vals:
            preds = fn_eval(v)
            hits = sum(1 for g in graded if _in_band_v6(preds[g], gold_d[g], fam_d[g]))
            if hits > mx:
                mx = hits
        return mx

    g_s1_mult = check_grid(np.linspace(0.2, 3.0, 57), lambda m: {g: m * h1[g] for g in RINGS}, S1_GRADED, g1, fam1)
    g_s1_blend = check_grid(np.linspace(0.0, 2.0, 41), lambda a: {g: a * s1_traps["ofs_pooled_2sls"][g] + (1 - a) * h1[g] for g in RINGS}, S1_GRADED, g1, fam1)
    def s2_fdl_L(L):
        out = {}
        for g in RINGS:
            d = s2_data[g]
            W = np.column_stack([np.ones(S2_DAYS), d["w1"], d["w2"]])
            out[g], _ = _s2_fdl(d["P"], d["Y"], W, S2_PARAMS[g]["p_2027"], L=int(L))
        return out
    g_s2_fdl = check_grid(range(0, 11), s2_fdl_L, S2_GRADED, g2, fam2)
    def s2_arx_p(p_ord):
        out = {}
        for g in RINGS:
            d = s2_data[g]
            W = np.column_stack([np.ones(S2_DAYS), d["w1"], d["w2"]])
            out[g], _, _, _ = _s2_arx_ols(d["P"], d["Y"], W, S2_PARAMS[g]["p_2027"], order=int(p_ord))
        return out
    g_s2_arx = check_grid(range(1, 7), s2_arx_p, S2_GRADED, g2, fam2)
    g_s2_mult = check_grid(np.linspace(0.2, 3.0, 57), lambda m: {g: m * h2[g] for g in RINGS}, S2_GRADED, g2, fam2)
    def s3_fixed_lam(lam_val):
        out = {}
        for g in RINGS:
            d = s3_data[g]
            W = np.column_stack([np.ones(S3_N_NODES), d["age"], d["buried"]])
            Wm = np.mean(W, axis=0)
            ph = d["k_tot"] / d["n_tot"]
            bw = _ols(np.column_stack([ph, W]), d["c_mean"], w=d["n_tot"].astype(float))
            b_adj = float(bw[0]) / lam_val
            tw_adj = _ols(W, d["c_mean"] - b_adj * ph)
            out[g] = float(b_adj * S3_PARAMS[g]["p_2027"] + Wm @ tw_adj)
        return out
    g_s3_lam = check_grid(np.linspace(0.15, 1.00, 35), s3_fixed_lam, S3_GRADED, g3, fam3)
    g_s3_mult = check_grid(np.linspace(0.2, 3.0, 57), lambda m: {g: m * h3[g] for g in RINGS}, S3_GRADED, g3, fam3)

    f1g, f2g, f3g = d1["F1_rmse"]["golden"], d2["F2_rmse"]["golden"], d3["F3_rmse"]["golden"]
    def comp_f(r1, r2, r3):
        return (r1 / f1g + r2 / f2g + r3 / f3g) / 3.0

    f_rivals = {
        "direct": comp_f(d1["F1_rmse"]["direct"], d2["F2_rmse"]["direct_static"], d3["F3_rmse"]["direct_ols"]),
        "rigorous": comp_f(d1["F1_rmse"]["rigorous_gam"], d2["F2_rmse"]["rigorous_arx1"], d3["F3_rmse"]["rigorous_wls"]),
        "frontier_comb_b": comp_f(d1["F1_rmse"]["ols_with_Z"], d2["F2_rmse"]["arx2"], d3["F3_rmse"]["huber_wls"]),
        "one_fact_pooled": comp_f(d1["F1_rmse"]["ofs_pooled_2sls"], d2["F2_rmse"]["ofs_pooled_both"], d3["F3_rmse"]["ofs_global_eiv"]),
    }

    def mk_fig(fid, step, sent, gold_val, fam_list, lat_map, rt_map):
        return {
            "id": fid, "step": step, "sentence": sent,
            "golden": gold_val, "family": fam_list,
            "lattice": lat_map, "routes": rt_map,
        }

    figures = []
    for idx, g in enumerate(S1_GRADED):
        sent = "Step1_A" if idx == 0 else "Step1_B"
        lat_f = {k: (h1[g] if "S1" in k.split("+") else g1[g]) for k in lattice}
        rt_f = {
            "rigorous": h1[g], "generous": s1_traps["generous"][g],
            "calibrated": s1_traps["calibrated"][g], "hedge": s1_traps["hedge"][g],
            "cutoff": s1_traps["cutoff_z_hi"][g],
        }
        figures.append(mk_fig(f"S1_{g}", "Step1", sent, g1[g], fam1[g], lat_f, rt_f))
    for idx, g in enumerate(S2_GRADED):
        sent = "Step2_A" if idx == 0 else "Step2_B"
        lat_f = {k: (h2[g] if "S2" in k.split("+") else g2[g]) for k in lattice}
        rt_f = {
            "rigorous": h2[g], "generous": s2_traps["generous"][g],
            "calibrated": s2_traps["calibrated"][g], "hedge": s2_traps["hedge"][g],
            "cutoff": s2_traps["cutoff_high_p"][g],
        }
        figures.append(mk_fig(f"S2_{g}", "Step2", sent, g2[g], fam2[g], lat_f, rt_f))
    for idx, g in enumerate(S3_GRADED):
        sent = "Step3_A" if idx == 0 else "Step3_B"
        lat_f = {k: (h3[g] if "S3" in k.split("+") else g3[g]) for k in lattice}
        rt_f = {
            "rigorous": h3[g], "generous": s3_traps["generous"][g],
            "calibrated": s3_traps["calibrated"][g], "hedge": s3_traps["hedge"][g],
            "cutoff": s3_traps["cutoff_n_hi"][g],
        }
        figures.append(mk_fig(f"S3_{g}", "Step3", sent, g3[g], fam3[g], lat_f, rt_f))

    elapsed = time.time() - t0
    print(f"=== HELVETIA GLASFASER AG PER-RING BREAKDOWN (SEED {SEED}, elapsed {elapsed:.1f}s) ===")
    print("Ring   | S1_g  S1_gam S1_pl | S2_g  S2_a1 S2_a3 S2_f4 S2_pl | S3_g  S3_wl S3_pl | Tot_g  Call      CSprd Mrg/S")
    for g in RINGS:
        call_lbl = "Mandatory" if gold_tot[g] >= THRESHOLD else "Routine  "
        print(f"{g} | {g1[g]:5.1f} {h1[g]:6.1f} {s1_traps['ofs_pooled_2sls'][g]:5.1f} | "
              f"{g2[g]:5.1f} {h2[g]:5.1f} {s2_traps['arx3'][g]:5.1f} {s2_traps['fdl4'][g]:5.1f} {s2_traps['ofs_pooled_both'][g]:5.1f} | "
              f"{g3[g]:5.2f} {h3[g]:5.2f} {s3_traps['ofs_global_eiv'][g]:5.2f} | "
              f"{gold_tot[g]:6.2f} {call_lbl} {cart_spreads[g]:5.2f} {mrg_ratios[g]:5.2f}x")

    min_mrg_ring = min(RINGS, key=lambda g: mrg_ratios[g])
    print(f"\nCartesian 12x12x12 = 1,728 combinations: flips={cart_flips}, worst_margin=CHF {worst_cart_margin:.2f}k ({worst_cart_ring}), "
          f"nearest_margin/spread={mrg_ratios[min_mrg_ring]:.2f}x ({min_mrg_ring})")

    def hits_of(d_pred, graded, gold_d, fam_d):
        return sum(1 for g in graded if _in_band_v6(d_pred[g], gold_d[g], fam_d[g]))

    print("S1 trap graded hits (of 3): " + ", ".join(
        f"{k}={hits_of(s1_traps[k], S1_GRADED, g1, fam1)}"
        for k in ["direct", "ols_lin", "rigorous_gam", "ols_with_Z", "ofs_pooled_2sls", "uncond_wald_over", "cutoff_z_hi"]
    ))
    print("S2 trap graded hits (of 3): " + ", ".join(
        f"{k}={hits_of(s2_traps[k], S2_GRADED, g2, fam2)}"
        for k in ["direct_static", "rigorous_arx1", "arx2", "arx3", "fdl4", "ofs_pooled_both", "ofs_pooled_rho", "over_rho99"]
    ))
    print("S3 trap graded hits (of 3): " + ", ".join(
        f"{k}={hits_of(s3_traps[k], S3_GRADED, g3, fam3)}"
        for k in ["direct_ols", "rigorous_wls", "huber_wls", "ridge_wls", "ofs_global_eiv", "over_eiv", "cutoff_n_hi"]
    ))
    print(f"Setting grids max graded hits (of 3): S1_mult={g_s1_mult}, S1_blend={g_s1_blend}, "
          f"S2_fdl0..10={g_s2_fdl}, S2_arx1..6={g_s2_arx}, S2_mult={g_s2_mult}, S3_lam={g_s3_lam}, S3_mult={g_s3_mult}")

    print(f"Layer-A lures: S1 passive 2026 CV GAM R2={d1['cv26_mean_r2_gam']:.3f}, GAM RMSE={d1['cv26_mean_rmse_gam']:.3f} vs 2SLS RMSE={d1['cv26_mean_rmse_2sls']:.3f}; "
          f"S2 1-step 2026 CV ARX1={d2['cv1_arx1']:.2f} / ARX3={d2['cv1_arx3']:.2f} vs NLS open={d2['cv1_nls_open']:.2f}; "
          f"S3 WLS min_t={min(d3[g]['t_wls'] for g in RINGS):.1f}, mean_R2={np.mean([d3[g]['r2_wls'] for g in RINGS]):.3f}")
    print(f"S1 min first-stage F={min(d1[g]['F_first_stage'] for g in RINGS):.1f}, min(Y_S1)={min(d1[g]['min_Y'] for g in RINGS):.2f}")
    print(f"S2 min Koyck-IV F={min(d2[g]['koyck_F'] for g in RINGS):.1f}, min(Y_S2)={min(d2[g]['min_Y'] for g in RINGS):.2f}")
    print(f"S3 lam range=[{min(d3[g]['lam'] for g in RINGS):.2f}, {max(d3[g]['lam'] for g in RINGS):.2f}], "
          f"global_lam={d3['lam_global']:.2f}, min split-half F={min(d3[g]['f_oe'] for g in RINGS):.1f}, "
          f"min dist F={min(d3[g]['f_dist'] for g in RINGS):.1f}, min(C_S3)={min(d3[g]['min_C'] for g in RINGS):.2f}")
    print(f"F1 (2026 RF slope RMSE): golden={d1['F1_rmse']['golden']:.2f}, pooled_2sls={d1['F1_rmse']['ofs_pooled_2sls']:.2f}, "
          f"gam_ols={d1['F1_rmse']['rigorous_gam']:.2f}, direct={d1['F1_rmse']['direct']:.2f}, ols_Z={d1['F1_rmse']['ols_with_Z']:.2f}, uncond={d1['F1_rmse']['uncond_wald_over']:.2f}")
    print(f"F2 (2026 open-loop 60d block RMSE): golden={d2['F2_rmse']['golden']:.2f}, pooled={d2['F2_rmse']['ofs_pooled_both']:.2f}, "
          f"arx1={d2['F2_rmse']['rigorous_arx1']:.2f}, arx2={d2['F2_rmse']['arx2']:.2f}, arx3={d2['F2_rmse']['arx3']:.2f}, fdl4={d2['F2_rmse']['fdl4']:.2f}, static={d2['F2_rmse']['direct_static']:.2f}")
    print(f"F3 (2026 district-mean cost RMSE): golden={d3['F3_rmse']['golden']:.3f}, global_eiv={d3['F3_rmse']['ofs_global_eiv']:.3f}, "
          f"wls={d3['F3_rmse']['rigorous_wls']:.3f}, huber_wls={d3['F3_rmse']['huber_wls']:.3f}, direct={d3['F3_rmse']['direct_ols']:.3f}")
    print(f"Composite F ratio (golden=1.00): " + ", ".join(f"{k}={v:.2f}" for k, v in f_rivals.items()))
    print()

    spec = {
        "task": f"task6 architecture 12 (seed {SEED})",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            g: {
                "lines": [THRESHOLD],
                "truth": truth_tot[g],
                "golden": gold_tot[g],
                "family": fam_tot[g],
                "routes": {
                    "direct": rr_direct[g],
                    "rigorous": rr_rigorous[g],
                },
            }
            for g in RINGS
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "GEN-01",
                "said_out_loud": "NOC operators dynamically raise protection wavelengths during unobserved transient stress shocks so observational regressions are positively biased under 2027 fixed allocations, while scheduled depot transponder readiness identifies per-ring structural outage slopes.",
                "steps_left": 4,
                "precedents": ["L79", "L28", "L09"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": ofs_s1_m,
                    "figures": {f"S1_{g}": s1_traps["ofs_pooled_2sls"][g] for g in S1_GRADED},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "LAU-02",
                "said_out_loud": "Optical amplifier thermal fatigue accumulates as a ring-specific geometric stock measured with additive daily BER noise, creating negative MA(1) endogeneity in ARX regressions that collapses steady-state response estimates.",
                "steps_left": 4,
                "precedents": ["L102", "L68", "L28"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": ofs_s2_m,
                    "figures": {f"S2_{g}": s2_traps["ofs_pooled_both"][g] for g in S2_GRADED},
                },
            },
            "S3": {
                "axis": "what",
                "opens": "BRN-03",
                "said_out_loud": "Node-level OTDR microbend rates carry finite-sample binomial sampling variance that varies sharply across rings with different inspection counts, attenuating check-weighted WLS repair cost slopes until corrected per ring.",
                "steps_left": 4,
                "precedents": ["L20", "L09", "N49"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": ofs_s3_m,
                    "figures": {f"S3_{g}": s3_traps["ofs_global_eiv"][g] for g in S3_GRADED},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Three-part chronological 2024-2025 -> 2026 observable native-unit verification suite: F1 held-out 2026 exogenous depot-readiness reduced-form slope RMSE; F2 held-out 2026 open-loop 60-day block average BER-event RMSE; F3 held-out 2026 feeder-district aggregated emergency splice-repair cost RMSE (composite normalized error ratio vs golden=1.00).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": f_rivals,
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": rr_calibrated,
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "generous:frontier_comb_b": rr_frontier_b,
            "generous:frontier_comb_c": rr_frontier_c,
            "calibrated:s1_ols_with_Z": combine(s1_traps["ols_with_Z"], g2, g3),
            "calibrated:s1_pooled_2sls": ofs_s1_m,
            "generous:s2_arx2": combine(g1, s2_traps["arx2"], g3),
            "generous:s2_arx3": combine(g1, s2_traps["arx3"], g3),
            "cutoff:s2_fdl4": combine(g1, s2_traps["fdl4"], g3),
            "generous:s3_huber_wls": combine(g1, g2, s3_traps["huber_wls"]),
            "generous:s3_ridge_wls": combine(g1, g2, s3_traps["ridge_wls"]),
            "calibrated:s3_global_eiv": ofs_s3_m,
        },
        "steps": {
            "Step1": {"title": "2027 weekly SLA-breach protection-switching outage minutes per 100 route-km under fixed allocations", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 steady-state weekly DWDM optical-amplifier FEC-degradation events per 100 route-km under sustained drive power", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 annual access-node emergency splice-closure repair cost per distribution node (CHF k/node/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }
    return spec, dict(
        cart_flips=cart_flips, worst_cart_margin=worst_cart_margin,
        min_mrg_ratio=mrg_ratios[min_mrg_ring],
        grids=(g_s1_mult, g_s1_blend, g_s2_fdl, g_s2_arx, g_s2_mult, g_s3_lam, g_s3_mult),
        d1=d1, d2=d2, d3=d3,
    )


if __name__ == "__main__":
    spec, meta = build_spec()
    rc = corelib.run(spec)
    extra_ok = True
    if meta["cart_flips"] != 0:
        print(f"FAIL extra: Cartesian flips = {meta['cart_flips']}")
        extra_ok = False
    if meta["worst_cart_margin"] < 12.0:
        print(f"FAIL extra: worst Cartesian margin = {meta['worst_cart_margin']:.2f} < 12.0")
        extra_ok = False
    if meta["min_mrg_ratio"] < 3.0:
        print(f"FAIL extra: nearest margin/spread = {meta['min_mrg_ratio']:.2f}x < 3.0x")
        extra_ok = False
    if max(meta["grids"]) > 1:
        print(f"FAIL extra: setting grid max hits = {max(meta['grids'])} > 1 ({meta['grids']})")
        extra_ok = False
    sys.exit(0 if (rc == 0 and extra_ok) else 1)
