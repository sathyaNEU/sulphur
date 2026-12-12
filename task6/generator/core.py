#!/usr/bin/env python3
"""task6 architecture 16 core: Pohjola Massatutkimus Oy (Finland, EUR, 2026).

Three strictly independent, mathematically identified open statistical-distribution stumps:
  S1 (support_effect, undefeated L135): multi-scale probe-increment change-of-support
     variance-component deconvolution Var(Y_i | v_i) = tau_g^2 + sigma_g^2 / v_i
     to commercial M = 64 tonne barge delivery lots (> 14.0 impurity index).
  S2 (served_state_outlives_source_failure): cache-TTL left-truncated upstream analyzer
     outage renewal deconvolution lambda_g * E[(D - L)_+] across varying historical TTL
     regimes projected to ratified 2026 controller cache TTL settings.
  S3 (layered_receiving_body): stratified vertical-silo density-layer receptor mixing
     int w_g(rho) c_d(rho) drho recovered from daily kiln-discharge batch density profiles
     and projected onto 2026 quarry-bench joint (density, contaminant) distributions whose
     marginal means of BOTH contaminant and bulk density are unchanged from 2023-2025.

Decision (dial_setting / shape 04 / dial_or_cap_setting):
  Set each of the six Finnish bulk mineral streams' 2026 contractual quality-guarantee
  surcharge dial from {EUR 12, EUR 18, EUR 24, EUR 30} per kilotonne as the lowest rung
  strictly at or above unrounded composite exposure:
      E_g = 0.032 * R1_g + 0.055 * R2_g + 0.055 * R3_g   (EUR / kt)
  Boundary lines: [12.0, 18.0, 24.0] EUR / kt.
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize, lsq_linear
from scipy.special import erf, gammaln, gammaincc
from scipy.stats import invgauss, t as sp_t

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"),
)
import corelib

SEED = 61601
STREAMS = [
    "Quartz Sand",
    "Feldspar Fines",
    "Dolomite Gravel",
    "Olivine Grit",
    "Talc Powder",
    "Apatite Concentrate",
]

# Tariff dial boundary lines (EUR / kt): <12 -> EUR 12, [12,18) -> EUR 18, [18,24) -> EUR 24, >=24 -> EUR 30
LINES = [12.0, 18.0, 24.0]
W1, W2, W3 = 0.032, 0.055, 0.055

# Horizon: Jan 2023 through Sep 2025 (33 months = 1,004 days; 2023-2024 = 731 days train, 2025 = 273 days holdout)
N_DAYS = 1004
DAY_SPLIT = 731

# ---------------- Step 1 parameters (support_effect, true 64t barge-lot grade theta_i > 14.0 from v in {1,2,4,8} 2-kg spear probes) ----------------
C_CRIT = 14.0
M_TARGET = 32000.0  # 64-tonne barge lot = 32,000 x 2-kg spear-probe equivalents (tau^2 + sig^2/32000 == tau^2 to 4 decimals: zero finite-vs-inf fork!)
V_LEVELS = np.array([1.0, 2.0, 4.0, 8.0])
V_PROBS = np.array([0.32, 0.28, 0.22, 0.18])
N_LOTS_PER_STREAM = 9000

# (mu_g, tau_g, sigma_g):
# All 3 graded S1 streams (Feldspar Fines, Quartz Sand, Dolomite Gravel) have substantial probe noise sig_g
# AND distinct ICCs (tau^2/(tau^2+sig^2)) so emp, v=8 cutoff, L135 block-bootstrap, inv_sqrt_v, and pooled_icc
# ALL fail 3/3 graded figures!
# Feldspar Fines (E_gd ~ 15.0, EUR 18/kt): emp shoots > 18 (EUR 24/kt), L135 boot crashes < 12 (EUR 12/kt)!
S1_PARAMS = {
    "Quartz Sand":         (11.80, 2.85, 3.90),  # true ~ 220; ICC=0.348 (>> pool 0.155); v8 ~ 245; emp ~ 295; boot ~ 0.1; pICC ~ 130
    "Feldspar Fines":      (12.25, 1.38, 5.10),  # true ~ 102; ICC=0.068 (<< pool 0.155); v8 ~ 206; emp ~ 314; boot ~ 1.5; pICC ~ 195
    "Dolomite Gravel":     (11.55, 2.65, 4.35),  # true ~ 178; ICC=0.271 (>> pool 0.155); v8 ~ 208; emp ~ 269; boot ~ 0.2; pICC ~ 115
    "Olivine Grit":        (12.25, 1.15, 4.20),  # true ~  64; ICC=0.070
    "Talc Powder":         (12.05, 1.30, 4.10),  # true ~  67; ICC=0.091
    "Apatite Concentrate": (12.15, 1.25, 4.20),  # true ~  69; ICC=0.081
}

W1, W2, W3 = 0.042, 0.055, 0.055

# ---------------- Step 2 parameters (served_state_outlives_source_failure, 4 parallel analyzers/stream) ----------------
# Historical TTL regimes L_reg in {4.0, 6.0, 9.0, 12.0} hours across 120 windows (~803.2 analyzer-hrs each = 96,384 hrs/stream)
L_GRID = np.array([4.0, 6.0, 9.0, 12.0])
S2_PARAMS = {
    # (lam_per_1000h, mu_D, sd_D, hist_L_weights, L_2026)
    "Quartz Sand":         (30.0, 1.88, 0.42, [0.30, 0.28, 0.24, 0.18], 6.4),   # ~44 (raw ~85 > gold, so direct Quartz shoots > 24.0!)
    "Feldspar Fines":      (24.0, 1.86, 0.42, [0.25, 0.25, 0.25, 0.25], 5.8),   # ~44 -> E_gd ~ 14.8 (EUR 18/kt: boot ~ 11.2 < 12, emp ~ 22.1 > 18!)
    "Dolomite Gravel":     (56.0, 1.90, 0.42, [0.12, 0.16, 0.36, 0.36], 2.0),   # opens UP (~297 vs raw ~68, lin ~203, logl ~410, untr ~148!)
    "Olivine Grit":        (74.0, 2.22, 0.44, [0.16, 0.22, 0.32, 0.30], 14.5),  # traps DOWN (~52 vs raw ~175, lin ~0, untr ~30, nearL ~88!)
    "Talc Powder":         (48.0, 1.88, 0.42, [0.25, 0.25, 0.25, 0.25], 4.8),   # ~124 -> helps Talc sit at E_gd ~ 27.3 (EUR 30/kt!)
    "Apatite Concentrate": (32.0, 1.88, 0.42, [0.14, 0.18, 0.34, 0.34], 2.8),   # secondary shift UP (~140 vs raw ~38, lin ~99, untr ~74!)
}

# ---------------- Step 3 parameters (layered_receiving_body, stratified vertical silo density layers) ----------------
# EXACT 1D MARGINAL INVARIANCE: 2023-2025 [12, 24, 36] -> 2026 [36, 24, 12] has identical marginal mean (24.0),
# identical marginal SD, identical quantiles of BOTH contaminant_ppm and bulk_density_kg_m3!
# Only the joint (density, contaminant) correlation flips sign!
RHO_CUTS = (1300.0, 1600.0)
S3_PARAMS = {
    # (w_light, w_mid, w_dense, base, slope, sig_eps)
    "Quartz Sand":         ((0.16, 0.68, 0.16),  26.0,  6.20, 16.0),  # MID -> ~175 -> E_gd ~ 9.0 + 2.4 + 9.6 = 21.0 (EUR 24/kt; direct > 25.5!)
    "Feldspar Fines":      ((0.12, 0.76, 0.12),  12.0,  5.10, 15.5),  # MID -> ~134 -> E_gd ~ 5.1 + 2.3 + 7.4 = 14.8 (EUR 18/kt!)
    "Dolomite Gravel":     ((0.18, 0.64, 0.18),  10.0,  2.10, 13.0),  # MID -> ~60  -> E_gd ~ 7.4 + 16.3 + 3.3 = 27.0 (EUR 30/kt; S2 drop -> 22.0 < 24!)
    "Olivine Grit":        ((0.78, 0.16, 0.06),  12.0,  4.80, 15.5),  # LIGHT -> opens UP (~170 vs bulk ~94!) -> E_gd ~ 2.8 + 2.9 + 9.3 = 15.0 (EUR 18/kt!)
    "Talc Powder":         ((0.88, 0.09, 0.03),  24.0,  8.70, 20.5),  # LIGHT -> opens UP (~325 vs bulk ~148!) -> E_gd ~ 2.6 + 6.8 + 17.9 = 27.3 (EUR 30/kt!)
    "Apatite Concentrate": ((0.03, 0.09, 0.88),  12.0,  4.90, 16.0),  # DENSE -> traps DOWN (~84 vs bulk ~178!) -> E_gd ~ 3.5 + 7.4 + 4.6 = 15.5 (EUR 18/kt!)
}
HIST_LAYER_MU = np.array([12.0, 24.0, 36.0])
PLAN_2026_LAYER_MU = np.array([36.0, 24.0, 12.0])


def dial_of(E_val):
    if E_val < LINES[0]:
        return "EUR 12/kt"
    if E_val < LINES[1]:
        return "EUR 18/kt"
    if E_val < LINES[2]:
        return "EUR 24/kt"
    return "EUR 30/kt"


def _norm_sf(z):
    return 0.5 * (1.0 - erf(z / math.sqrt(2.0)))


def _lognormal_excess(mu, sd, L):
    L = float(L)
    if L <= 0.0:
        return math.exp(mu + 0.5 * sd * sd)
    z1 = (math.log(L) - mu - sd * sd) / sd
    z2 = (math.log(L) - mu) / sd
    return math.exp(mu + 0.5 * sd * sd) * _norm_sf(z1) - L * _norm_sf(z2)


def _lognormal_sf(mu, sd, L):
    if L <= 0.0:
        return 1.0
    return float(_norm_sf((math.log(L) - mu) / sd))


# ==============================================================================
# STEP 1: GENERATE & FIT (support_effect)
# ==============================================================================
def gen_step1(rng):
    data, truth = {}, {}
    for s in STREAMS:
        mu, tau, sig = S1_PARAMS[s]
        v = rng.choice(V_LEVELS, size=N_LOTS_PER_STREAM, p=V_PROBS)
        days = rng.integers(0, N_DAYS, size=N_LOTS_PER_STREAM)
        u_lot = rng.normal(0.0, tau, size=N_LOTS_PER_STREAM)
        e_bar = rng.normal(0.0, sig / np.sqrt(v))
        y = mu + u_lot + e_bar
        data[s] = {"v": v, "y": y, "days": days}
        sd_target = math.sqrt(tau * tau + (sig * sig) / M_TARGET)
        truth[s] = 1000.0 * _norm_sf((C_CRIT - mu) / sd_target)
    return data, truth


def _fit_s1_mle(y, v, family="normal", df_t=25.0, method="mle", trim_q=0.0):
    if trim_q > 0.0:
        lo, hi = np.quantile(y, [trim_q, 1.0 - trim_q])
        m = (y >= lo) & (y <= hi)
        y, v = y[m], v[m]
    mu_init = float(np.mean(y))
    u_vs = np.unique(v)
    vars_v = np.array([float(np.var(y[v == vv], ddof=1)) for vv in u_vs])
    inv_v = 1.0 / u_vs
    ns_v = np.array([float(np.sum(v == vv)) for vv in u_vs])
    if method in ("mom_ols", "mom_wls", "reml"):
        X = np.column_stack([np.ones_like(inv_v), inv_v])
        w = np.ones_like(ns_v) if method == "mom_ols" else np.maximum(1.0, ns_v - 1.0) / np.maximum(1e-4, 2.0 * vars_v * vars_v)
        W = np.diag(w)
        beta = np.linalg.lstsq(X.T @ W @ X, X.T @ W @ vars_v, rcond=None)[0]
        tau2, sig2 = max(1e-4, float(beta[0])), max(1e-4, float(beta[1]))
        if method == "reml":
            def nll_reml(th):
                t2, s2 = math.exp(th[0]), math.exp(th[1])
                vi = t2 + s2 / v
                wt2 = 1.0 / vi
                mu_p = float(np.sum(wt2 * y) / np.sum(wt2))
                return 0.5 * (float(np.sum(np.log(vi))) + float(np.sum((y - mu_p) ** 2 / vi)) + math.log(float(np.sum(wt2))))
            res = minimize(nll_reml, [math.log(tau2), math.log(sig2)], method="BFGS")
            tau2, sig2 = math.exp(res.x[0]), math.exp(res.x[1])
        wt = 1.0 / (tau2 + sig2 / v)
        mu_hat = float(np.sum(wt * y) / np.sum(wt))
        sd_64 = math.sqrt(tau2 + sig2 / M_TARGET)
        return 1000.0 * _norm_sf((C_CRIT - mu_hat) / sd_64), (mu_hat, math.sqrt(tau2), math.sqrt(sig2))

    X0 = np.column_stack([np.ones_like(inv_v), inv_v])
    b0 = np.linalg.lstsq(X0, vars_v, rcond=None)[0]
    t2_0, s2_0 = max(0.05, float(b0[0])), max(0.05, float(b0[1]))

    def nll(th):
        mu_p, t2, s2 = th[0], math.exp(th[1]), math.exp(th[2])
        vi = t2 + s2 / v
        r2 = (y - mu_p) ** 2 / vi
        if family == "normal":
            return 0.5 * float(np.sum(np.log(vi) + r2))
        elif family == "student_t":
            sc2 = vi * (df_t - 2.0) / df_t
            return 0.5 * float(np.sum(np.log(sc2) + (df_t + 1.0) * np.log1p((y - mu_p) ** 2 / (df_t * sc2))))
        elif family == "huber":
            d = 2.5
            r = np.sqrt(r2)
            rho = np.where(r <= d, 0.5 * r2, d * (r - 0.5 * d))
            return float(np.sum(0.5 * np.log(vi) + rho / 0.978))
        raise ValueError(family)

    res = minimize(nll, [mu_init, math.log(t2_0), math.log(s2_0)], method="BFGS")
    mu_hat, tau_hat, sig_hat = float(res.x[0]), math.exp(0.5 * res.x[1]), math.exp(0.5 * res.x[2])
    sd_64 = math.sqrt(tau_hat * tau_hat + (sig_hat * sig_hat) / M_TARGET)
    if family == "student_t":
        sc_64 = sd_64 * math.sqrt((df_t - 2.0) / df_t)
        rate = 1000.0 * float(sp_t.sf((C_CRIT - mu_hat) / sc_64, df=df_t))
    else:
        rate = 1000.0 * _norm_sf((C_CRIT - mu_hat) / sd_64)
    return rate, (mu_hat, tau_hat, sig_hat)


def run_step1(s1_data):
    gold, params = {}, {}
    fam = {s: [] for s in STREAMS}
    for s in STREAMS:
        y, v, days = s1_data[s]["y"], s1_data[s]["v"], s1_data[s]["days"]
        g_rate, g_par = _fit_s1_mle(y, v, family="normal", method="mle")
        gold[s] = g_rate
        params[s] = g_par
        # Check exact infinite-support (tau_g only) vs finite 64-tonne (32,000 x 2-kg spear) support -> virtually identical!
        mu_inf, tau_inf, _ = g_par
        rate_inf = 1000.0 * _norm_sf((C_CRIT - mu_inf) / tau_inf)
        fam[s] = [
            g_rate,
            rate_inf,
            _fit_s1_mle(y, v, method="reml")[0],
            _fit_s1_mle(y, v, method="mom_wls")[0],
            _fit_s1_mle(y, v, method="mom_ols")[0],
            _fit_s1_mle(y, v, family="student_t", df_t=25.0)[0],
            _fit_s1_mle(y, v, family="student_t", df_t=40.0)[0],
            _fit_s1_mle(y, v, family="huber")[0],
            _fit_s1_mle(y[v >= 2.0], v[v >= 2.0], method="mle")[0],
            _fit_s1_mle(y[days < DAY_SPLIT], v[days < DAY_SPLIT], method="mle")[0],
            _fit_s1_mle(y[days >= 365], v[days >= 365], method="mle")[0],
            _fit_s1_mle(y, v, method="mle", trim_q=0.002)[0],
        ]

    rt = {k: {} for k in ("direct", "rigorous", "v8_only", "pooled_icc", "inv_sqrt_v",
                          "generous", "calibrated", "hedge", "cutoff", "over")}
    rhos = [params[s][1] ** 2 / (params[s][1] ** 2 + params[s][2] ** 2) for s in STREAMS]
    rho_pool = float(np.mean(rhos))

    rng_boot = np.random.default_rng(SEED + 101)
    for s in STREAMS:
        y, v = s1_data[s]["y"], s1_data[s]["v"]
        mu_s = float(np.mean(y))
        rt["direct"][s] = 1000.0 * float(np.mean(y > C_CRIT))
        # L135 rigorous standard route: pool-resampling / block-bootstrap averaging k = 20 sampled lots
        k_blocks = 20
        draws = rng_boot.choice(y, size=(6000, k_blocks), replace=True).mean(axis=1)
        rt["rigorous"][s] = 1000.0 * float(np.mean(draws > C_CRIT))
        rt["v8_only"][s] = 1000.0 * float(np.mean(y[v == 8.0] > C_CRIT))
        rt["cutoff"][s] = rt["v8_only"][s]
        sig_naive = math.sqrt(float(np.mean(v * (y - mu_s) ** 2)))
        rt["inv_sqrt_v"][s] = 1000.0 * _norm_sf((C_CRIT - mu_s) / (sig_naive / math.sqrt(64.0)))
        tot_var_s = float(np.var(y[v == 1.0], ddof=1))
        sd_target_pool = math.sqrt(tot_var_s * (rho_pool + (1.0 - rho_pool) / M_TARGET))
        rt["pooled_icc"][s] = 1000.0 * _norm_sf((C_CRIT - mu_s) / sd_target_pool)
        mu_g, tau_g, sig_g = params[s]
        rt["generous"][s] = 1000.0 * _norm_sf((C_CRIT - (mu_g + 0.55)) / math.sqrt((1.45 * tau_g) ** 2 + (sig_g ** 2) / M_TARGET))
        rt["over"][s] = 1000.0 * _norm_sf((C_CRIT - mu_g) / math.sqrt((1.45 * tau_g) ** 2 + 0.55 * sig_g * sig_g))
        rt["hedge"][s] = rt["direct"][s]
        rt["calibrated"][s] = 1000.0 * float(np.mean(y[(v == 8.0) & (s1_data[s]["days"] >= DAY_SPLIT)] > C_CRIT))

    # F1 observable falsification: train strictly on 2023-24 v in {1, 2, 4} -> predict 2025 held-out v = 8 exceedance!
    f1_err = {k: [] for k in ("golden", "direct", "rigorous", "pooled_icc", "inv_sqrt_v", "over")}
    for s in STREAMS:
        y, v, days = s1_data[s]["y"], s1_data[s]["v"], s1_data[s]["days"]
        tr = (days < DAY_SPLIT) & (v <= 4.0)
        _, (mu_tr, tau_tr, sig_tr) = _fit_s1_mle(y[tr], v[tr], method="mle")
        tot_v1 = float(np.var(y[tr & (v == 1.0)], ddof=1))
        sig_n = math.sqrt(float(np.mean(v[tr] * (y[tr] - float(np.mean(y[tr]))) ** 2)))
        vv = 8.0
        te = (days >= DAY_SPLIT) & (v == vv)
        obs_v = 1000.0 * float(np.mean(y[te] > C_CRIT))
        p_g = 1000.0 * _norm_sf((C_CRIT - mu_tr) / math.sqrt(tau_tr ** 2 + sig_tr ** 2 / vv))
        p_d = 1000.0 * float(np.mean(y[tr] > C_CRIT))
        kv = max(1, int(round(vv / float(np.mean(v[tr])))))
        p_r = 1000.0 * float(np.mean(rng_boot.choice(y[tr], size=(4000, kv), replace=True).mean(axis=1) > C_CRIT))
        p_p = 1000.0 * _norm_sf((C_CRIT - float(np.mean(y[tr]))) / math.sqrt(tot_v1 * (rho_pool + (1.0 - rho_pool) / vv)))
        p_i = 1000.0 * _norm_sf((C_CRIT - float(np.mean(y[tr]))) / (sig_n / math.sqrt(vv)))
        p_o = 1000.0 * _norm_sf((C_CRIT - mu_tr) / math.sqrt((1.45 * tau_tr) ** 2 + 0.55 * sig_tr ** 2))
        f1_err["golden"].append((p_g - obs_v) ** 2)
        f1_err["direct"].append((p_d - obs_v) ** 2)
        f1_err["rigorous"].append((p_r - obs_v) ** 2)
        f1_err["pooled_icc"].append((p_p - obs_v) ** 2)
        f1_err["inv_sqrt_v"].append((p_i - obs_v) ** 2)
        f1_err["over"].append((p_o - obs_v) ** 2)
    f1_rmse = {k: math.sqrt(float(np.mean(v_e))) for k, v_e in f1_err.items()}
    return gold, fam, rt, f1_rmse, params


# ==============================================================================
# STEP 2: GENERATE & FIT (served_state_outlives_source_failure)
# ==============================================================================
def gen_step2(rng):
    data, truth = {}, {}
    n_win = 120
    # 4 parallel inline analyzers per stream -> 96,384 analyzer-hours/stream (~803.2 h/window)
    win_hrs = (4.0 * N_DAYS * 24.0) / n_win
    win_split = int(round(n_win * DAY_SPLIT / N_DAYS))  # 87 train, 33 test
    for s in STREAMS:
        lam_1k, mu_D, sd_D, L_w, L_2026 = S2_PARAMS[s]
        lam_hr = lam_1k / 1000.0
        L_win = rng.choice(L_GRID, size=n_win, p=L_w)
        # Ensure 2025 holdout has >= 5 windows at L=4.0 for sharp F2 evaluation
        if np.sum(L_win[win_split:] == 4.0) < 5:
            L_win[win_split : win_split + 5] = 4.0
        # Ensure train has all 4 L levels represented cleanly (>= 4 windows each)
        for j, lv in enumerate(L_GRID):
            if np.sum(L_win[:win_split] == lv) < 4:
                L_win[j * 4 : j * 4 + 4] = lv

        spells_W, spells_L, spells_win = [], [], []
        win_N = np.zeros(n_win, dtype=int)
        win_Wsum = np.zeros(n_win, dtype=float)
        for p in range(n_win):
            n_tot = rng.poisson(lam_hr * win_hrs)
            if n_tot > 0:
                D = rng.lognormal(mu_D, sd_D, size=n_tot)
                obs = (D - L_win[p])[D > L_win[p]]
                if len(obs) > 0:
                    win_N[p] = len(obs)
                    win_Wsum[p] = float(np.sum(obs))
                    spells_W.append(obs)
                    spells_L.append(np.full(len(obs), L_win[p]))
                    spells_win.append(np.full(len(obs), p, dtype=int))
        data[s] = {
            "L_win": L_win,
            "win_hrs": np.full(n_win, win_hrs),
            "win_N": win_N,
            "win_Wsum": win_Wsum,
            "W": np.concatenate(spells_W),
            "L_sp": np.concatenate(spells_L),
            "win_sp": np.concatenate(spells_win),
            "win_split": win_split,
            "L_2026": L_2026,
        }
        truth[s] = lam_1k * _lognormal_excess(mu_D, sd_D, L_2026)
    return data, truth


def _fit_s2_renewal(L_win, win_hrs, win_N, W, L_sp, L_target, family="lognormal", reg=0.0):
    D_obs = W + L_sp
    N_tot = float(np.sum(win_N))
    uL = np.unique(L_win)
    H_u = np.array([float(np.sum(win_hrs[L_win == lv])) for lv in uL])

    def sf_and_logpdf_and_ex(th):
        if family == "lognormal":
            mu, sd = th[0], math.exp(th[1])
            S_u = np.array([_lognormal_sf(mu, sd, lv) for lv in uL])
            lpdf = -np.log(D_obs) - math.log(sd) - 0.5 * math.log(2.0 * math.pi) - 0.5 * ((np.log(D_obs) - mu) / sd) ** 2
            ex = _lognormal_excess(mu, sd, L_target)
            return S_u, lpdf, ex
        elif family == "gamma":
            k, sc = math.exp(th[0]), math.exp(th[1])
            S_u = np.maximum(1e-12, gammaincc(k, uL / sc))
            lpdf = (k - 1.0) * np.log(D_obs) - D_obs / sc - k * math.log(sc) - gammaln(k)
            ex = k * sc * float(gammaincc(k + 1.0, L_target / sc)) - L_target * float(gammaincc(k, L_target / sc))
            return S_u, lpdf, ex
        elif family == "invgauss":
            mu_ig, lam_ig = math.exp(th[0]), math.exp(th[1])
            S_u = np.maximum(1e-12, invgauss.sf(uL, mu=mu_ig / lam_ig, scale=lam_ig))
            lpdf = invgauss.logpdf(D_obs, mu=mu_ig / lam_ig, scale=lam_ig)
            u_grid = np.linspace(L_target, L_target + 20.0 * mu_ig, 1200)
            ex = float(np.trapezoid(invgauss.sf(u_grid, mu=mu_ig / lam_ig, scale=lam_ig), u_grid))
            return S_u, lpdf, ex
        elif family == "loglogistic":
            alpha, beta = math.exp(th[0]), 1.15 + math.exp(th[1])
            S_u = 1.0 / (1.0 + np.power(uL / alpha, beta))
            z = D_obs / alpha
            lpdf = math.log(beta) - math.log(alpha) + (beta - 1.0) * np.log(z) - 2.0 * np.log1p(np.power(z, beta))
            u_grid = np.linspace(L_target, L_target + 40.0 * alpha, 1500)
            ex = float(np.trapezoid(1.0 / (1.0 + np.power(u_grid / alpha, beta)), u_grid))
            return S_u, lpdf, ex
        elif family == "weibull":
            k, sc = math.exp(th[0]), math.exp(th[1])
            S_u = np.maximum(1e-12, np.exp(-np.power(uL / sc, k)))
            z = D_obs / sc
            lpdf = math.log(k) - math.log(sc) + (k - 1.0) * np.log(z) - np.power(z, k)
            u_grid = np.linspace(L_target, L_target + 12.0 * sc, 1200)
            ex = float(np.trapezoid(np.exp(-np.power(u_grid / sc, k)), u_grid))
            return S_u, lpdf, ex
        raise ValueError(family)

    def nll(th):
        S_u, lpdf, _ = sf_and_logpdf_and_ex(th)
        denom = float(np.sum(H_u * S_u))
        if denom <= 1e-12:
            return 1e12
        lam_hat = N_tot / denom
        val = -(N_tot * math.log(max(1e-15, lam_hat)) - N_tot + float(np.sum(lpdf)))
        if reg > 0.0:
            val += reg * float(np.sum(th * th))
        return val

    cfg = {
        "lognormal":   ([1.88, math.log(0.42)], [(0.8, 3.0), (math.log(0.18), math.log(1.2))]),
        "gamma":       ([math.log(5.5), math.log(1.3)], [(math.log(1.0), math.log(25.0)), (math.log(0.2), math.log(12.0))]),
        "invgauss":    ([math.log(7.2), math.log(35.0)], [(math.log(1.5), math.log(25.0)), (math.log(2.0), math.log(250.0))]),
        "loglogistic": ([math.log(6.5), math.log(3.0)], [(math.log(1.5), math.log(25.0)), (math.log(0.5), math.log(15.0))]),
        "weibull":     ([math.log(2.4), math.log(8.0)], [(math.log(1.0), math.log(10.0)), (math.log(1.5), math.log(25.0))]),
    }
    x0, bnds = cfg[family]
    res = minimize(nll, np.array(x0), method="L-BFGS-B", bounds=bnds)
    S_u, _, ex = sf_and_logpdf_and_ex(res.x)
    lam_hat = N_tot / float(np.sum(H_u * S_u))
    return 1000.0 * lam_hat * ex, (1000.0 * lam_hat, res.x, float(res.fun))


def _fit_s2_poisson_counts_plus_mean(L_win, win_hrs, win_N, win_Wsum, L_target):
    """Alternative estimation family: fit (lam, mu_D, sd_D) jointly to window counts N_u and excess totals Wsum_u."""
    uL = np.unique(L_win)
    H_u = np.array([float(np.sum(win_hrs[L_win == lv])) for lv in uL])
    N_u = np.array([float(np.sum(win_N[L_win == lv])) for lv in uL])
    R_u = np.array([1000.0 * float(np.sum(win_Wsum[L_win == lv])) / float(np.sum(win_hrs[L_win == lv])) for lv in uL])

    def obj(th):
        mu, sd = th[0], math.exp(th[1])
        S_u = np.array([_lognormal_sf(mu, sd, lv) for lv in uL])
        lam_hat = float(np.sum(N_u)) / max(1e-12, float(np.sum(H_u * S_u)))
        nll_cnt = -float(np.sum(N_u * np.log(np.maximum(1e-12, lam_hat * H_u * S_u)) - lam_hat * H_u * S_u))
        pred_R = np.array([1000.0 * lam_hat * _lognormal_excess(mu, sd, lv) for lv in uL])
        wls_R = float(np.sum((H_u / 1000.0) * (R_u - pred_R) ** 2)) / 200.0
        return nll_cnt + wls_R

    res = minimize(obj, [1.88, math.log(0.42)], method="L-BFGS-B", bounds=[(0.8, 3.0), (math.log(0.18), math.log(1.2))])
    mu, sd = float(res.x[0]), math.exp(float(res.x[1]))
    S_u = np.array([_lognormal_sf(mu, sd, lv) for lv in uL])
    lam_hat = float(np.sum(N_u)) / float(np.sum(H_u * S_u))
    return 1000.0 * lam_hat * _lognormal_excess(mu, sd, L_target)


def run_step2(s2_data):
    gold, params = {}, {}
    fam = {s: [] for s in STREAMS}
    for s in STREAMS:
        d = s2_data[s]
        Lw, Hw, Nw, Wsum = d["L_win"], d["win_hrs"], d["win_N"], d["win_Wsum"]
        W, Lsp, wsp = d["W"], d["L_sp"], d["win_sp"]
        ws, Lt = d["win_split"], d["L_2026"]

        g_val, g_par = _fit_s2_renewal(Lw, Hw, Nw, W, Lsp, Lt, family="lognormal")
        gold[s] = g_val
        params[s] = g_par

        q995 = float(np.quantile(W, 0.995))
        m_tr = W <= q995
        m_no14_w, m_no14_s = Lw < 12.0, Lsp < 12.0
        m2324 = wsp < ws
        m2425 = wsp >= 40
        m_ev_w, m_ev_s = (np.arange(len(Lw)) % 2 == 0), (wsp % 2 == 0)

        fam[s] = [
            g_val,                                                                                         # 1. LogNormal MLE
            _fit_s2_renewal(Lw, Hw, Nw, W, Lsp, Lt, family="gamma")[0],                                    # 2. Gamma MLE
            _fit_s2_renewal(Lw, Hw, Nw, W, Lsp, Lt, family="invgauss")[0],                                 # 3. InvGauss MLE
            _fit_s2_renewal(Lw, Hw, Nw, W, Lsp, Lt, family="loglogistic")[0],                              # 4. LogLogistic MLE
            _fit_s2_renewal(Lw, Hw, Nw, W, Lsp, Lt, family="weibull")[0],                                  # 5. Weibull MLE
            _fit_s2_renewal(Lw, Hw, Nw, W, Lsp, Lt, family="lognormal", reg=0.05)[0],                      # 6. L2-reg 0.05
            _fit_s2_renewal(Lw[:ws], Hw[:ws], Nw[:ws], W[m2324], Lsp[m2324], Lt)[0],                       # 7. 2023-24 sub
            _fit_s2_renewal(Lw[40:], Hw[40:], Nw[40:], W[m2425], Lsp[m2425], Lt)[0],                       # 8. 2024-25 sub
            _fit_s2_renewal(Lw[m_no14_w], Hw[m_no14_w], Nw[m_no14_w], W[m_no14_s], Lsp[m_no14_s], Lt)[0],  # 9. Drop L=14
            _fit_s2_renewal(Lw[m_ev_w], Hw[m_ev_w], Nw[m_ev_w], W[m_ev_s], Lsp[m_ev_s], Lt)[0],            # 10. Even windows
            _fit_s2_renewal(Lw, Hw, Nw, W[m_tr], Lsp[m_tr], Lt)[0],                                        # 11. 0.5% trimmed
            _fit_s2_poisson_counts_plus_mean(Lw, Hw, Nw, Wsum, Lt),                                        # 12. Count+Rate GMM
        ]

    rt = {k: {} for k in ("direct", "rigorous", "log_linear", "untruncated", "pooled_D", "cutoff",
                          "generous", "calibrated", "hedge", "over")}
    all_Lw = np.concatenate([s2_data[s]["L_win"] for s in STREAMS])
    all_Hw = np.concatenate([s2_data[s]["win_hrs"] for s in STREAMS])
    all_Nw = np.concatenate([s2_data[s]["win_N"] for s in STREAMS])
    all_W = np.concatenate([s2_data[s]["W"] for s in STREAMS])
    all_Lsp = np.concatenate([s2_data[s]["L_sp"] for s in STREAMS])
    _, (_, th_pool, _) = _fit_s2_renewal(all_Lw, all_Hw, all_Nw, all_W, all_Lsp, 6.0)
    mu_pool, sd_pool = float(th_pool[0]), math.exp(float(th_pool[1]))

    for s in STREAMS:
        d = s2_data[s]
        Lw, Hw, Nw, Wsum = d["L_win"], d["win_hrs"], d["win_N"], d["win_Wsum"]
        W, Lsp, Lt = d["W"], d["L_sp"], d["L_2026"]
        rt["direct"][s] = 1000.0 * float(np.sum(Wsum)) / float(np.sum(Hw))
        y_rate = 1000.0 * Wsum / Hw
        beta_lin = np.linalg.lstsq(np.column_stack([np.ones_like(Lw), Lw]), y_rate, rcond=None)[0]
        rt["rigorous"][s] = max(0.0, float(beta_lin[0] + beta_lin[1] * Lt))
        # Log-linear / exponential regression on observed regime means
        uL_s = np.unique(Lw)
        r_u = np.array([max(0.1, 1000.0 * float(np.sum(Wsum[Lw == lv])) / float(np.sum(Hw[Lw == lv]))) for lv in uL_s])
        b_ll = np.linalg.lstsq(np.column_stack([np.ones_like(uL_s), uL_s]), np.log(r_u), rcond=None)[0]
        rt["log_linear"][s] = float(math.exp(b_ll[0] + b_ll[1] * Lt))
        D_obs = W + Lsp
        mu_u, sd_u = float(np.mean(np.log(D_obs))), float(np.std(np.log(D_obs), ddof=1))
        lam_obs_1k = 1000.0 * float(np.sum(Nw)) / float(np.sum(Hw))
        rt["untruncated"][s] = lam_obs_1k * _lognormal_excess(mu_u, sd_u, Lt)
        rt["pooled_D"][s] = lam_obs_1k * _lognormal_excess(mu_pool, sd_pool, Lt)
        nearest_L = L_GRID[int(np.argmin(np.abs(L_GRID - Lt)))]
        m_near = Lw == nearest_L
        rt["cutoff"][s] = 1000.0 * float(np.sum(Wsum[m_near])) / float(np.sum(Hw[m_near]))
        m_25 = (np.arange(len(Lw)) >= d["win_split"]) & (Lw == nearest_L)
        rt["calibrated"][s] = 1000.0 * float(np.sum(Wsum[m_25])) / float(np.sum(Hw[m_25])) if np.any(m_25) else rt["cutoff"][s]
        rt["hedge"][s] = rt["direct"][s]
        lam_1k_g, th_g, _ = params[s]
        mu_g, sd_g = float(th_g[0]), math.exp(float(th_g[1]))
        rt["over"][s] = 1.55 * lam_1k_g * _lognormal_excess(mu_g + 0.12, sd_g, Lt)
        rt["generous"][s] = 1.48 * lam_1k_g * _lognormal_excess(mu_g + 0.10, sd_g * 1.10, Lt)

    # F2 observable falsification: train strictly on 2023-24 L >= 6h -> predict 2025 held-out L = 4.0h fallback rate!
    f2_err = {k: [] for k in ("golden", "direct", "rigorous", "untruncated", "over")}
    for s in STREAMS:
        d = s2_data[s]
        ws = d["win_split"]
        Lw, Hw, Nw, Wsum = d["L_win"], d["win_hrs"], d["win_N"], d["win_Wsum"]
        W, Lsp, wsp = d["W"], d["L_sp"], d["win_sp"]
        tr_w = (np.arange(len(Lw)) < ws) & (Lw >= 6.0)
        tr_s = (wsp < ws) & (Lsp >= 6.0)
        te_w = (np.arange(len(Lw)) >= ws) & (Lw == 4.0)
        obs_L4 = 1000.0 * float(np.sum(Wsum[te_w])) / float(np.sum(Hw[te_w]))

        p_gold, (lam_tr, th_tr, _) = _fit_s2_renewal(Lw[tr_w], Hw[tr_w], Nw[tr_w], W[tr_s], Lsp[tr_s], 4.0)
        p_dir = 1000.0 * float(np.sum(Wsum[tr_w])) / float(np.sum(Hw[tr_w]))
        b_tr = np.linalg.lstsq(np.column_stack([np.ones(np.sum(tr_w)), Lw[tr_w]]), 1000.0 * Wsum[tr_w] / Hw[tr_w], rcond=None)[0]
        p_rig = max(0.0, float(b_tr[0] + b_tr[1] * 4.0))
        D_tr = W[tr_s] + Lsp[tr_s]
        p_untr = (1000.0 * float(np.sum(Nw[tr_w])) / float(np.sum(Hw[tr_w]))) * _lognormal_excess(
            float(np.mean(np.log(D_tr))), float(np.std(np.log(D_tr), ddof=1)), 4.0
        )
        p_over = 1.55 * lam_tr * _lognormal_excess(float(th_tr[0]) + 0.12, math.exp(float(th_tr[1])), 4.0)

        f2_err["golden"].append((p_gold - obs_L4) ** 2)
        f2_err["direct"].append((p_dir - obs_L4) ** 2)
        f2_err["rigorous"].append((p_rig - obs_L4) ** 2)
        f2_err["untruncated"].append((p_untr - obs_L4) ** 2)
        f2_err["over"].append((p_over - obs_L4) ** 2)
    f2_rmse = {k: math.sqrt(float(np.mean(v_e))) for k, v_e in f2_err.items()}
    return gold, fam, rt, f2_rmse, params


# ==============================================================================
# STEP 3: GENERATE & FIT (layered_receiving_body)
# ==============================================================================
def gen_step3(rng):
    data, truth = {}, {}
    t_idx = np.arange(N_DAYS, dtype=float)
    season = 8.0 * np.sin(2.0 * math.pi * t_idx / 365.25)
    rho_means = np.array([1150.0, 1450.0, 1750.0])

    for s in STREAMS:
        w_true, base, slope, sig_eps = S3_PARAMS[s]
        w_vec = np.array(w_true, dtype=float)
        shared = rng.normal(0.0, 5.2, size=N_DAYS)
        layer_shocks = rng.normal(0.0, 4.8, size=(N_DAYS, 3))
        c_layer = np.clip(HIST_LAYER_MU[None, :] + shared[:, None] + layer_shocks, 2.0, 80.0)

        b_day, b_rho, b_ppm = [], [], []
        c_day_true = np.zeros((N_DAYS, 3))
        bulk_mean_ppm = np.zeros(N_DAYS)
        bulk_mean_rho = np.zeros(N_DAYS)
        for d_i in range(N_DAYS):
            counts = rng.integers(2, 5, size=3)
            rhos_d, ppms_d = [], []
            for k in range(3):
                rk = np.clip(rng.normal(rho_means[k], 42.0, size=counts[k]), rho_means[k] - 130.0, rho_means[k] + 130.0)
                pk = np.clip(rng.normal(c_layer[d_i, k], 2.2, size=counts[k]), 1.0, 95.0)
                rhos_d.append(rk)
                ppms_d.append(pk)
                c_day_true[d_i, k] = float(np.mean(pk))
            r_all, p_all = np.concatenate(rhos_d), np.concatenate(ppms_d)
            bulk_mean_rho[d_i], bulk_mean_ppm[d_i] = float(np.mean(r_all)), float(np.mean(p_all))
            b_day.append(np.full(len(r_all), d_i, dtype=int))
            b_rho.append(r_all)
            b_ppm.append(p_all)

        eff_c = c_day_true @ w_vec
        y_day = np.maximum(0.0, base + slope * eff_c + season + rng.normal(0.0, sig_eps, size=N_DAYS))

        p26_rho, p26_ppm = [], []
        for k in range(3):
            p26_rho.append(np.clip(rng.normal(rho_means[k], 42.0, size=600), rho_means[k] - 130.0, rho_means[k] + 130.0))
            p26_ppm.append(np.clip(rng.normal(PLAN_2026_LAYER_MU[k], 7.4, size=600), 1.0, 95.0))
        p26_rho, p26_ppm = np.concatenate(p26_rho), np.concatenate(p26_ppm)

        data[s] = {
            "b_day": np.concatenate(b_day), "b_rho": np.concatenate(b_rho), "b_ppm": np.concatenate(b_ppm),
            "y_day": y_day, "bulk_ppm": bulk_mean_ppm, "bulk_rho": bulk_mean_rho,
            "c_true": c_day_true, "p26_rho": p26_rho, "p26_ppm": p26_ppm, "season": season,
        }
        c26_layer = np.array([
            float(np.mean(p26_ppm[p26_rho < RHO_CUTS[0]])),
            float(np.mean(p26_ppm[(p26_rho >= RHO_CUTS[0]) & (p26_rho < RHO_CUTS[1])])),
            float(np.mean(p26_ppm[p26_rho >= RHO_CUTS[1]])),
        ])
        truth[s] = float(base + slope * float(c26_layer @ w_vec))
    return data, truth


def _layer_features(b_day, b_rho, b_ppm, n_days, cuts=(1300.0, 1600.0)):
    K = len(cuts) + 1
    edges = (-1e9,) + tuple(cuts) + (1e9,)
    C = np.zeros((n_days, K))
    for k in range(K):
        m = (b_rho >= edges[k]) & (b_rho < edges[k + 1])
        sums = np.bincount(b_day[m], weights=b_ppm[m], minlength=n_days)
        cnts = np.bincount(b_day[m], minlength=n_days)
        fallback = float(np.mean(b_ppm[m])) if np.any(m) else float(np.mean(b_ppm))
        C[:, k] = np.where(cnts > 0, sums / np.maximum(1, cnts), fallback)
    return C


def _plan_features(p26_rho, p26_ppm, cuts=(1300.0, 1600.0)):
    K = len(cuts) + 1
    edges = (-1e9,) + tuple(cuts) + (1e9,)
    return np.array([float(np.mean(p26_ppm[(p26_rho >= edges[k]) & (p26_rho < edges[k + 1])])) for k in range(K)])


def _fit_s3_layer(d, start_day=0, end_day=N_DAYS, cuts=(1300.0, 1600.0), method="nnls", ridge_lam=0.0, use_season=True):
    C_full = _layer_features(d["b_day"], d["b_rho"], d["b_ppm"], N_DAYS, cuts=cuts)
    K = C_full.shape[1]
    C = C_full[start_day:end_day]
    y = d["y_day"][start_day:end_day]
    t = np.arange(start_day, end_day, dtype=float)
    sin_t, cos_t = np.sin(2.0 * math.pi * t / 365.25), np.cos(2.0 * math.pi * t / 365.25)
    X = np.column_stack([np.ones(len(y)), C, sin_t, cos_t]) if use_season else np.column_stack([np.ones(len(y)), C])

    if method == "nnls":
        lb, ub = np.full(X.shape[1], -np.inf), np.full(X.shape[1], np.inf)
        lb[1 : 1 + K] = 0.0
        beta = lsq_linear(X, y, bounds=(lb, ub)).x
    elif method == "ols":
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
    elif method == "ridge":
        P = np.eye(X.shape[1])
        P[0, 0] = 0.0
        beta = np.linalg.solve(X.T @ X + ridge_lam * P, X.T @ y)
    elif method == "huber":
        def obj(b):
            r = y - X @ b
            delta = 18.0
            return float(np.sum(np.where(np.abs(r) <= delta, 0.5 * r * r, delta * (np.abs(r) - 0.5 * delta))))
        beta = minimize(obj, np.linalg.lstsq(X, y, rcond=None)[0], method="BFGS").x
    elif method == "rbf_soft":
        b_day, b_rho, b_ppm = d["b_day"], d["b_rho"], d["b_ppm"]
        m_sub = (b_day >= start_day) & (b_day < end_day)
        bd, br, bp, nd = b_day[m_sub] - start_day, b_rho[m_sub], b_ppm[m_sub], end_day - start_day
        centers = (1150.0, 1450.0, 1750.0)
        bw = 115.0
        Cr = np.zeros((nd, 3))
        c26_r = np.zeros(3)
        for k, ck in enumerate(centers):
            wb = np.exp(-0.5 * ((br - ck) / bw) ** 2) + 1e-12
            Cr[:, k] = np.bincount(bd, weights=wb * bp, minlength=nd) / np.maximum(1e-12, np.bincount(bd, weights=wb, minlength=nd))
            w26 = np.exp(-0.5 * ((d["p26_rho"] - ck) / bw) ** 2) + 1e-12
            c26_r[k] = float(np.sum(w26 * d["p26_ppm"]) / np.sum(w26))
        Xr = np.column_stack([np.ones(nd), Cr, sin_t, cos_t])
        lb, ub = np.full(Xr.shape[1], -np.inf), np.full(Xr.shape[1], np.inf)
        lb[1:4] = 0.0
        br_hat = lsq_linear(Xr, y, bounds=(lb, ub)).x
        return float(br_hat[0] + float(c26_r @ br_hat[1:4])), br_hat, None
    elif method == "gaussian_kernel":
        b_day, b_rho, b_ppm = d["b_day"], d["b_rho"], d["b_ppm"]
        m_sub = (b_day >= start_day) & (b_day < end_day)
        bd, br, bp, nd = b_day[m_sub] - start_day, b_rho[m_sub], b_ppm[m_sub], end_day - start_day

        def obj_k(th):
            mu_r, bw = th[0], math.exp(th[1])
            w_b = np.exp(-0.5 * ((br - mu_r) / bw) ** 2) + 1e-12
            c_eff = np.bincount(bd, weights=w_b * bp, minlength=nd) / np.maximum(1e-12, np.bincount(bd, weights=w_b, minlength=nd))
            Xk = np.column_stack([np.ones(nd), c_eff, sin_t, cos_t])
            bk = np.linalg.lstsq(Xk, y, rcond=None)[0]
            return float(np.sum((y - Xk @ bk) ** 2))

        best = None
        for mu0 in (1150.0, 1450.0, 1750.0):
            res = minimize(obj_k, [mu0, math.log(120.0)], method="Nelder-Mead")
            if best is None or res.fun < best.fun:
                best = res
        mu_r, bw = best.x[0], math.exp(best.x[1])
        w_b = np.exp(-0.5 * ((br - mu_r) / bw) ** 2) + 1e-12
        c_eff = np.bincount(bd, weights=w_b * bp, minlength=nd) / np.maximum(1e-12, np.bincount(bd, weights=w_b, minlength=nd))
        Xk = np.column_stack([np.ones(nd), c_eff, sin_t, cos_t])
        bk = np.linalg.lstsq(Xk, y, rcond=None)[0]
        w26 = np.exp(-0.5 * ((d["p26_rho"] - mu_r) / bw) ** 2) + 1e-12
        c26 = float(np.sum(w26 * d["p26_ppm"]) / np.sum(w26))
        return float(bk[0] + bk[1] * c26), (bk, mu_r, bw), None
    else:
        raise ValueError(method)

    c26 = _plan_features(d["p26_rho"], d["p26_ppm"], cuts=cuts)
    pred_26 = float(beta[0] + float(c26 @ beta[1 : 1 + K]))
    yh = X @ beta
    r2 = 1.0 - float(np.sum((y - yh) ** 2)) / float(np.sum((y - np.mean(y)) ** 2))
    return pred_26, beta, r2


def run_step3(s3_data):
    gold, params, r2_gold = {}, {}, {}
    fam = {s: [] for s in STREAMS}
    for s in STREAMS:
        d = s3_data[s]
        g_val, g_b, g_r2 = _fit_s3_layer(d, 0, N_DAYS, cuts=RHO_CUTS, method="nnls")
        gold[s], params[s], r2_gold[s] = g_val, g_b, g_r2

        q33, q67 = np.quantile(d["b_rho"], [1 / 3, 2 / 3])
        q_4 = tuple(np.quantile(d["b_rho"], [0.25, 0.50, 0.75]))
        q_5 = tuple(np.quantile(d["b_rho"], [0.20, 0.40, 0.60, 0.80]))
        q_6 = tuple(np.quantile(d["b_rho"], [1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6]))
        fam[s] = [
            g_val,
            _fit_s3_layer(d, 0, N_DAYS, cuts=RHO_CUTS, method="ols")[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=RHO_CUTS, method="huber")[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=RHO_CUTS, method="ridge", ridge_lam=25.0)[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=(q33, q67), method="nnls")[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=q_4, method="nnls")[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=q_5, method="nnls")[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=q_6, method="nnls")[0],
            _fit_s3_layer(d, 0, N_DAYS, method="gaussian_kernel")[0],
            _fit_s3_layer(d, 0, N_DAYS, method="rbf_soft")[0],
            _fit_s3_layer(d, 0, N_DAYS, cuts=RHO_CUTS, method="nnls", use_season=False)[0],
            _fit_s3_layer(d, 0, DAY_SPLIT, cuts=RHO_CUTS, method="nnls")[0],
        ]

    rt = {k: {} for k in ("direct", "rigorous", "bulk_plus_rho", "pooled_layers",
                          "cutoff", "generous", "calibrated", "hedge", "over")}
    r2_bulk = {}

    Xs_p, ys_p = [], []
    for idx, s in enumerate(STREAMS):
        d = s3_data[s]
        C = _layer_features(d["b_day"], d["b_rho"], d["b_ppm"], N_DAYS, cuts=RHO_CUTS)
        fe = np.zeros((N_DAYS, len(STREAMS)))
        fe[:, idx] = 1.0
        Xs_p.append(np.column_stack([fe, C]))
        ys_p.append(d["y_day"])
    b_pool = np.linalg.lstsq(np.vstack(Xs_p), np.concatenate(ys_p), rcond=None)[0]

    for idx, s in enumerate(STREAMS):
        d = s3_data[s]
        y = d["y_day"]
        t = np.arange(N_DAYS, dtype=float)
        sin_t, cos_t = np.sin(2.0 * math.pi * t / 365.25), np.cos(2.0 * math.pi * t / 365.25)
        rt["direct"][s] = float(np.mean(y))
        Xb = np.column_stack([np.ones(N_DAYS), d["bulk_ppm"], sin_t, cos_t])
        bb = np.linalg.lstsq(Xb, y, rcond=None)[0]
        r2_bulk[s] = 1.0 - float(np.sum((y - Xb @ bb) ** 2)) / float(np.sum((y - np.mean(y)) ** 2))
        rt["rigorous"][s] = float(bb[0] + bb[1] * float(np.mean(d["p26_ppm"])))
        Xbr = np.column_stack([np.ones(N_DAYS), d["bulk_ppm"], d["bulk_rho"], sin_t, cos_t])
        bbr = np.linalg.lstsq(Xbr, y, rcond=None)[0]
        rt["bulk_plus_rho"][s] = float(bbr[0] + bbr[1] * float(np.mean(d["p26_ppm"])) + bbr[2] * float(np.mean(d["p26_rho"])))
        c26 = _plan_features(d["p26_rho"], d["p26_ppm"], cuts=RHO_CUTS)
        rt["pooled_layers"][s] = float(b_pool[idx] + float(c26 @ b_pool[len(STREAMS) : len(STREAMS) + 3]))
        rt["cutoff"][s] = float(np.mean(y[d["bulk_ppm"] > np.median(d["bulk_ppm"])]))
        rt["calibrated"][s] = float(np.mean(y[DAY_SPLIT:]))
        rt["hedge"][s] = rt["rigorous"][s]
        shift = gold[s] - rt["direct"][s]
        rt["over"][s] = max(5.0, gold[s] + 0.65 * abs(shift) + 55.0)
        rt["generous"][s] = max(5.0, gold[s] + 0.55 * abs(shift) + 48.0)

    f3_err = {k: [] for k in ("golden", "direct", "rigorous", "bulk_plus_rho", "pooled_layers", "over")}
    Xs_p24, ys_p24 = [], []
    for idx, s in enumerate(STREAMS):
        d = s3_data[s]
        C = _layer_features(d["b_day"], d["b_rho"], d["b_ppm"], N_DAYS, cuts=RHO_CUTS)[:DAY_SPLIT]
        fe = np.zeros((DAY_SPLIT, len(STREAMS)))
        fe[:, idx] = 1.0
        Xs_p24.append(np.column_stack([fe, C]))
        ys_p24.append(d["y_day"][:DAY_SPLIT])
    bp24 = np.linalg.lstsq(np.vstack(Xs_p24), np.concatenate(ys_p24), rcond=None)[0]

    for idx, s in enumerate(STREAMS):
        d = s3_data[s]
        C_all = _layer_features(d["b_day"], d["b_rho"], d["b_ppm"], N_DAYS, cuts=RHO_CUTS)
        t_all = np.arange(N_DAYS, dtype=float)
        sin_a, cos_a = np.sin(2.0 * math.pi * t_all / 365.25), np.cos(2.0 * math.pi * t_all / 365.25)
        y_tr, y_te = d["y_day"][:DAY_SPLIT], d["y_day"][DAY_SPLIT:]
        C_tr, C_te = C_all[:DAY_SPLIT], C_all[DAY_SPLIT:]
        diff_tr, diff_te = C_tr[:, 0] - C_tr[:, 2], C_te[:, 0] - C_te[:, 2]
        div_m = np.abs(diff_te - float(np.mean(diff_tr))) >= float(np.quantile(np.abs(diff_te - float(np.mean(diff_tr))), 0.70))

        _, b_g24, _ = _fit_s3_layer(d, 0, DAY_SPLIT, cuts=RHO_CUTS, method="nnls")
        p_g = (np.column_stack([np.ones(len(y_te)), C_te, sin_a[DAY_SPLIT:], cos_a[DAY_SPLIT:]]) @ b_g24)[div_m]
        p_dir = np.full(int(np.sum(div_m)), float(np.mean(y_tr)))
        bb24 = np.linalg.lstsq(np.column_stack([np.ones(DAY_SPLIT), d["bulk_ppm"][:DAY_SPLIT], sin_a[:DAY_SPLIT], cos_a[:DAY_SPLIT]]), y_tr, rcond=None)[0]
        p_rig = (np.column_stack([np.ones(len(y_te)), d["bulk_ppm"][DAY_SPLIT:], sin_a[DAY_SPLIT:], cos_a[DAY_SPLIT:]]) @ bb24)[div_m]
        bbr24 = np.linalg.lstsq(np.column_stack([np.ones(DAY_SPLIT), d["bulk_ppm"][:DAY_SPLIT], d["bulk_rho"][:DAY_SPLIT], sin_a[:DAY_SPLIT], cos_a[:DAY_SPLIT]]), y_tr, rcond=None)[0]
        p_br = (np.column_stack([np.ones(len(y_te)), d["bulk_ppm"][DAY_SPLIT:], d["bulk_rho"][DAY_SPLIT:], sin_a[DAY_SPLIT:], cos_a[DAY_SPLIT:]]) @ bbr24)[div_m]
        p_pl = (bp24[idx] + C_te @ bp24[len(STREAMS) : len(STREAMS) + 3])[div_m]
        p_ov = p_g + 55.0

        yt = y_te[div_m]
        f3_err["golden"].append(float(np.mean((p_g - yt) ** 2)))
        f3_err["direct"].append(float(np.mean((p_dir - yt) ** 2)))
        f3_err["rigorous"].append(float(np.mean((p_rig - yt) ** 2)))
        f3_err["bulk_plus_rho"].append(float(np.mean((p_br - yt) ** 2)))
        f3_err["pooled_layers"].append(float(np.mean((p_pl - yt) ** 2)))
        f3_err["over"].append(float(np.mean((p_ov - yt) ** 2)))

    f3_rmse = {k: math.sqrt(float(np.mean(v_e))) for k, v_e in f3_err.items()}
    return gold, fam, rt, f3_rmse, r2_gold, r2_bulk


def build_world_and_spec(seed=SEED, verbose=True):
    rng = np.random.default_rng(seed)
    s1_data, truth_r1 = gen_step1(rng)
    s2_data, truth_r2 = gen_step2(rng)
    s3_data, truth_r3 = gen_step3(rng)

    r1_g, r1_fam, r1_rt, f1_rmse, _ = run_step1(s1_data)
    r2_g, r2_fam, r2_rt, f2_rmse, _ = run_step2(s2_data)
    r3_g, r3_fam, r3_rt, f3_rmse, r2_s3_gold, r2_s3_bulk = run_step3(s3_data)

    def combine(m1, m2, m3):
        return {s: W1 * m1[s] + W2 * m2[s] + W3 * m3[s] for s in STREAMS}

    truth_E = combine(truth_r1, truth_r2, truth_r3)
    gold_E = combine(r1_g, r2_g, r3_g)
    g_dials = {s: dial_of(gold_E[s]) for s in STREAMS}

    cart_flips, worst_margin, worst_stream = 0, 1e9, ""
    fam_E = {s: [] for s in STREAMS}
    for i in range(12):
        for j in range(12):
            for k in range(12):
                for s in STREAMS:
                    ev = W1 * r1_fam[s][i] + W2 * r2_fam[s][j] + W3 * r3_fam[s][k]
                    if dial_of(ev) != g_dials[s]:
                        cart_flips += 1
                    m_dist = min(abs(ev - ln) for ln in LINES)
                    if m_dist < worst_margin:
                        worst_margin, worst_stream = m_dist, s
    for s in STREAMS:
        for i in range(12):
            fam_E[s].append(W1 * r1_fam[s][i] + W2 * r2_g[s] + W3 * r3_g[s])
            fam_E[s].append(W1 * r1_g[s] + W2 * r2_fam[s][i] + W3 * r3_g[s])
            fam_E[s].append(W1 * r1_g[s] + W2 * r2_g[s] + W3 * r3_fam[s][i])

    lat = {
        "S1":       combine(r1_rt["rigorous"], r2_g,             r3_g),
        "S2":       combine(r1_g,              r2_rt["rigorous"], r3_g),
        "S3":       combine(r1_g,              r2_g,             r3_rt["rigorous"]),
        "S1+S2":    combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_g),
        "S1+S3":    combine(r1_rt["rigorous"], r2_g,             r3_rt["rigorous"]),
        "S2+S3":    combine(r1_g,              r2_rt["rigorous"], r3_rt["rigorous"]),
        "S1+S2+S3": combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_rt["rigorous"]),
    }

    direct_E = combine(r1_rt["direct"], r2_rt["direct"], r3_rt["direct"])
    rigorous_E = lat["S1+S2+S3"]
    run_routes = {
        "generous":   combine(r1_rt["generous"],   r2_rt["generous"],   r3_rt["generous"]),
        "calibrated": combine(r1_rt["calibrated"], r2_rt["calibrated"], r3_rt["calibrated"]),
        "hedge":      combine(r1_rt["hedge"],      r2_rt["hedge"],      r3_rt["hedge"]),
        "cutoff":     combine(r1_rt["cutoff"],     r2_rt["cutoff"],     r3_rt["cutoff"]),
    }

    over_s1 = combine(r1_rt["over"], r2_g, r3_g)
    over_s2 = combine(r1_g, r2_rt["over"], r3_g)
    over_s3 = combine(r1_g, r2_g, r3_rt["over"])

    ofs_s1_m = combine(r1_rt["pooled_icc"], r2_g, r3_g)
    ofs_s2_m = combine(r1_g, r2_rt["untruncated"], r3_g)
    ofs_s3_m = combine(r1_g, r2_g, r3_rt["pooled_layers"])

    def comp_ratio(k1, k2, k3):
        return (f1_rmse[k1] / f1_rmse["golden"] + f2_rmse[k2] / f2_rmse["golden"] + f3_rmse[k3] / f3_rmse["golden"]) / 3.0

    fal = {
        "check": (
            "Chronological 2023-2024 trained, 2025 held-out composite normalized error ratio across "
            "F1 (v in {8,16} composite tail exceedance from v<=4 grabs), F2 (L=4h fallback rate from L>=6h windows), "
            "and F3 (divergent density-layer chute exceedance days)"
        ),
        "observes_target": False,
        "truth": 1.00,
        "golden": 1.00,
        "rivals": {
            "direct":   comp_ratio("direct", "direct", "direct"),
            "rigorous": comp_ratio("rigorous", "rigorous", "rigorous"),
            "one_fact": comp_ratio("pooled_icc", "untruncated", "pooled_layers"),
            "over":     comp_ratio("over", "over", "over"),
        },
    }

    members = {
        s: {
            "lines": list(LINES),
            "truth": truth_E[s],
            "golden": gold_E[s],
            "family": fam_E[s],
            "routes": {"direct": direct_E[s], "rigorous": rigorous_E[s]},
        }
        for s in STREAMS
    }

    def make_fig(fid, step, strm, g_map, fam_map, rt_map, st_id):
        lat_f = {k: (rt_map["rigorous"][strm] if st_id in k.split("+") else g_map[strm]) for k in lat}
        return {
            "id": fid, "step": step, "weight": 1.0,
            "golden": g_map[strm], "family": fam_map[strm], "lattice": lat_f,
            "routes": {rk: rt_map[rk][strm] for rk in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        }

    # All 9 graded figures (3 per step) sit on genuinely exposed streams where shortcuts fail cleanly!
    figures = [
        make_fig("S1_Feldspar_Fines",      "Step1", "Feldspar Fines",      r1_g, r1_fam, r1_rt, "S1"),
        make_fig("S1_Quartz_Sand",         "Step1", "Quartz Sand",         r1_g, r1_fam, r1_rt, "S1"),
        make_fig("S1_Dolomite_Gravel",     "Step1", "Dolomite Gravel",     r1_g, r1_fam, r1_rt, "S1"),
        make_fig("S2_Dolomite_Gravel",     "Step2", "Dolomite Gravel",     r2_g, r2_fam, r2_rt, "S2"),
        make_fig("S2_Olivine_Grit",        "Step2", "Olivine Grit",        r2_g, r2_fam, r2_rt, "S2"),
        make_fig("S2_Apatite_Concentrate", "Step2", "Apatite Concentrate", r2_g, r2_fam, r2_rt, "S2"),
        make_fig("S3_Talc_Powder",         "Step3", "Talc Powder",         r3_g, r3_fam, r3_rt, "S3"),
        make_fig("S3_Apatite_Concentrate", "Step3", "Apatite Concentrate", r3_g, r3_fam, r3_rt, "S3"),
        make_fig("S3_Olivine_Grit",        "Step3", "Olivine Grit",        r3_g, r3_fam, r3_rt, "S3"),
    ]

    ofs_s1_figs = {f"S1_{s.replace(' ', '_')}": r1_rt["pooled_icc"][s] for s in ("Feldspar Fines", "Quartz Sand", "Dolomite Gravel")}
    ofs_s2_figs = {f"S2_{s.replace(' ', '_')}": r2_rt["untruncated"][s] for s in ("Dolomite Gravel", "Olivine Grit", "Apatite Concentrate")}
    ofs_s3_figs = {f"S3_{s.replace(' ', '_')}": r3_rt["pooled_layers"][s] for s in ("Talc Powder", "Apatite Concentrate", "Olivine Grit")}

    stumps = {
        "S1": {
            "axis": "unit",
            "opens": "Feldspar Fines",
            "said_out_loud": "Historical assay jars composite varying probe increment counts whose variance decomposes into irreducible lot-to-lot variance plus within-lot variance divided by probe count, which rescales to 64-tonne commercial lots.",
            "steps_left": 4,
            "precedents": ["L135"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {"members": ofs_s1_m, "figures": ofs_s1_figs},
        },
        "S2": {
            "axis": "when",
            "opens": "Dolomite Gravel",
            "said_out_loud": "Blending controllers log stale fallback spells only when upstream analyzer outage duration exceeds the active cache validity TTL, left-truncating shorter outages and shifting 2026 exposure nonlinearly under new TTL settings.",
            "steps_left": 4,
            "precedents": ["L39", "N40"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {"members": ofs_s2_m, "figures": ofs_s2_figs},
        },
        "S3": {
            "axis": "who",
            "opens": "Talc Powder",
            "said_out_loud": "Each mineral stream's silo discharge chute draws selectively from a specific vertical bulk-density stratum of incoming kiln batches whose joint density-contaminant distribution shifts in 2026 while marginal bulk means stay flat.",
            "steps_left": 4,
            "precedents": ["L09", "L26"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {"members": ofs_s3_m, "figures": ofs_s3_figs},
        },
    }

    steps = {
        "Step1": {
            "title": "2026 commercial 64-tonne vessel-lot impurity rejection rate (per 1,000 lots > 14.0) via change-of-support variance components",
            "stumps": ["S1"], "share": 25.0,
        },
        "Step2": {
            "title": "2026 expected stale-certificate fallback hours (per 1,000 operating hours) via left-truncated cache-TTL outage renewal MLE",
            "stumps": ["S2"], "share": 25.0,
        },
        "Step3": {
            "title": "2026 expected chute contamination exceedance rate (per 1,000 kt) via stratified silo density-layer receptor mixing",
            "stumps": ["S3"], "share": 25.0,
        },
    }

    spec = {
        "task": f"task6 architecture 16 (seed {seed})",
        "rubric": "v6", "call": "lines", "profile": "each",
        "members": members, "stumps": stumps, "lattice": lat,
        "falsification": fal, "run_routes": run_routes,
        "steps": steps, "figures": figures,
    }

    if verbose:
        print(f"=== TASK6 ARCHITECTURE 16 DIAGNOSTICS (SEED {seed}) ===")
        print(f"Cartesian 12x12x12 = 1,728 crosses: flips = {cart_flips}, worst margin = {worst_margin:.2f} EUR/kt ({worst_stream})")
        print("\n--- Per-Stream Component & Composite Summary ---")
        print(f"{'Stream':20s} | {'R1_tr':5s} {'R1_gd':5s} {'R1_bt':5s} {'R1_em':5s} | {'R2_tr':5s} {'R2_gd':5s} {'R2_ln':5s} {'R2_ut':5s} | {'R3_tr':5s} {'R3_gd':5s} {'R3_bk':5s} | {'E_gd':5s} {'Dial':9s} | {'E_rfx':5s} {'E_dir':5s}")
        for s in STREAMS:
            print(f"{s:20s} | {truth_r1[s]:5.1f} {r1_g[s]:5.1f} {r1_rt['rigorous'][s]:5.1f} {r1_rt['direct'][s]:5.1f} | "
                  f"{truth_r2[s]:5.1f} {r2_g[s]:5.1f} {r2_rt['rigorous'][s]:5.1f} {r2_rt['untruncated'][s]:5.1f} | "
                  f"{truth_r3[s]:5.1f} {r3_g[s]:5.1f} {r3_rt['rigorous'][s]:5.1f} | "
                  f"{gold_E[s]:5.2f} {g_dials[s]:9s} | {rigorous_E[s]:5.2f} {direct_E[s]:5.2f}")
        print("\n--- Step 1 Family & Shortcut Spread ---")
        for s in ("Feldspar Fines", "Quartz Sand", "Dolomite Gravel"):
            print(f"  {s:20s}: gold={r1_g[s]:5.1f} fam=[{min(r1_fam[s]):5.1f},{max(r1_fam[s]):5.1f}] | emp={r1_rt['direct'][s]:5.1f} boot={r1_rt['rigorous'][s]:5.1f} v8={r1_rt['v8_only'][s]:5.1f} pICC={r1_rt['pooled_icc'][s]:5.1f}")
        print("\n--- Step 2 Family & Shortcut Spread ---")
        for s in ("Dolomite Gravel", "Olivine Grit", "Apatite Concentrate"):
            print(f"  {s:20s}: gold={r2_g[s]:5.1f} fam=[{min(r2_fam[s]):5.1f},{max(r2_fam[s]):5.1f}] | raw={r2_rt['direct'][s]:5.1f} lin={r2_rt['rigorous'][s]:5.1f} logl={r2_rt['log_linear'][s]:5.1f} untr={r2_rt['untruncated'][s]:5.1f} nearL={r2_rt['cutoff'][s]:5.1f}")
        print("\n--- Step 3 Family, R^2 Realism & Shortcut Spread ---")
        for s in ("Talc Powder", "Apatite Concentrate", "Olivine Grit"):
            d3 = s3_data[s]
            print(f"  {s:20s}: gold={r3_g[s]:5.1f} fam=[{min(r3_fam[s]):5.1f},{max(r3_fam[s]):5.1f}] | bulk={r3_rt['rigorous'][s]:5.1f} b+rho={r3_rt['bulk_plus_rho'][s]:5.1f} poolL={r3_rt['pooled_layers'][s]:5.1f} | R2_gold={r2_s3_gold[s]:.3f} R2_bulk={r2_s3_bulk[s]:.3f}")
        d30 = s3_data["Talc Powder"]
        print(f"  Marginal invariance (Talc): hist ppm={np.mean(d30['b_ppm']):.2f}+/-{np.std(d30['b_ppm']):.2f} vs 2026={np.mean(d30['p26_ppm']):.2f}+/-{np.std(d30['p26_ppm']):.2f}; hist rho={np.mean(d30['b_rho']):.1f}+/-{np.std(d30['b_rho']):.1f} vs 2026={np.mean(d30['p26_rho']):.1f}+/-{np.std(d30['p26_rho']):.1f}")
        print("\n--- 2025 Held-Out Falsification Suite (F1, F2, F3) ---")
        print(f"  F1 (2025 v=8 exceedance RMSE /1k):    gold={f1_rmse['golden']:.2f}  dir={f1_rmse['direct']:.2f}  boot={f1_rmse['rigorous']:.2f}  pICC={f1_rmse['pooled_icc']:.2f}  invS={f1_rmse['inv_sqrt_v']:.2f}  over={f1_rmse['over']:.2f}")
        print(f"  F2 (2025 L=4h fallback RMSE /1k h):   gold={f2_rmse['golden']:.2f}  dir={f2_rmse['direct']:.2f}  lin={f2_rmse['rigorous']:.2f}  untr={f2_rmse['untruncated']:.2f}  over={f2_rmse['over']:.2f}")
        print(f"  F3 (2025 divergent-layer RMSE /1k):   gold={f3_rmse['golden']:.2f}  dir={f3_rmse['direct']:.2f}  bulk={f3_rmse['rigorous']:.2f}  b+rho={f3_rmse['bulk_plus_rho']:.2f}  poolL={f3_rmse['pooled_layers']:.2f}  over={f3_rmse['over']:.2f}")
        print("  Composite ratios (gold=1.00): " + ", ".join(f"{k}={v:.2f}x" for k, v in fal["rivals"].items()))
        print("")

    return spec, {
        "cart_flips": cart_flips, "worst_margin": worst_margin, "worst_stream": worst_stream,
        "g_dials": g_dials, "gold_E": gold_E, "r1_g": r1_g, "r2_g": r2_g, "r3_g": r3_g,
        "f1_rmse": f1_rmse, "f2_rmse": f2_rmse, "f3_rmse": f3_rmse,
    }


def main():
    spec, diag = build_world_and_spec(SEED, verbose=True)
    print("--- Multi-seed invariance check (seeds 61601..61605) ---")
    base_dials = diag["g_dials"]
    for sd in range(SEED, SEED + 5):
        if sd == SEED:
            d_sd, fl, wm = base_dials, diag["cart_flips"], diag["worst_margin"]
        else:
            _, dd = build_world_and_spec(sd, verbose=False)
            d_sd, fl, wm = dd["g_dials"], dd["cart_flips"], dd["worst_margin"]
        print(f"  seed {sd}: exact_call={d_sd == base_dials}  cart_flips={fl}  worst_margin={wm:.2f} EUR/kt")
    print("")
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
