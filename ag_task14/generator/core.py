#!/usr/bin/env python3
"""ag_task14 (v11): Mittelland Netzwerke AG FY2028/29 Grid Reliability & Settlement Bridge.

Core proof (Stage 1/2) run through corelib.py before any input pack is cut.
Three completely independent, mathematically identified, virgin non-AutoML ETL stumps:
  - Step 1 (S1, axis=unit): Three-way nonnegative CP/PARAFAC tensor unmixing
    (Kruskal 1977) of behind-the-meter Heat-Pump, Commercial HVAC, and Night-EV
    loads across 60 substations x 24 day-types x 24 hours, defeating rotationally
    non-unique 2D NMF / PCA / HDD-OLS.
  - Step 2 (S2, axis=who): Kleven-Waseem (2013) commercial 500 kW capacity-tier
    notch bunching with strictly-dominated-region optimization friction recovery,
    defeating tariff-tier OLS / DiD and standard uncorrected Saez bunching.
  - Step 3 (S3, axis=when): Non-homogeneous M_t/G/infinity storm-convolved
    duration-tail deconvolution (Eick-Massey-Whitt 1993 / Hall-Park 2004) on
    15-minute concurrent open-fault SCADA counts, hourly weather, and daily fault
    intake counts, defeating Little's-Law M/M/inf Exponential, INAR(1), raw
    stationary M/G/inf autocovariance, calendar-only detrending, and
    contemporaneous weather GLMs.
"""
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 141128

# Common FY2028/29 Materiality & Remediation Posture Bands (CHF M/yr):
#   Band 0: < 10.0          NEGLIGIBLE
#   Band 1: [10.0, 18.0)    MONITOR
#   Band 2: [18.0, 30.0)    PHASE_2_TARGETED
#   Band 3: [30.0, 46.0)    PHASE_1_CRITICAL
#   Band 4: >= 46.0         EMERGENCY_WAIVER
BAND_LINES = [10.0, 18.0, 30.0, 46.0]

# Step 1 constants (60 substations x 24 day-types x 24 hours = 34,560 conformed cells)
N_SUBS = 60
N_DAYTYPES = 24
N_HOURS = 24
HP_PENALTY_CHF_MWH = 100.0
CHVAC_GROWTH_2028 = 1.05
EV_GROWTH_2028 = 1.12
MONTH_WD_WE_2027 = [
    (21, 10), (20, 8), (23, 8), (22, 8), (21, 10), (22, 8),
    (22, 9), (22, 9), (22, 8), (21, 10), (22, 8), (23, 8),
]
DAYTYPE_DAYS = np.array([d for pair in MONTH_WD_WE_2027 for d in pair], dtype=float)
assert int(DAYTYPE_DAYS.sum()) == 365
W_DAYS = DAYTYPE_DAYS / DAYTYPE_DAYS.sum()

# Step 2 constants (4,000 commercial sites x 12 months = 48,000 conformed site-months)
N_SITES = 4000
N_MONTHS = 12
NOTCH_K0 = 500.0
T0_CHF_KW_MO = 14.00
P_VAL_CHF_KW_MO = 42.00
MARGIN_M = P_VAL_CHF_KW_MO - T0_CHF_KW_MO  # 28.00 CHF/kW-mo
DELTA_F_CHF_MO = 2000.0  # Fixed monthly MV-tier grid bay step-up fee above 500 kW
TAU_F = DELTA_F_CHF_MO / (MARGIN_M * NOTCH_K0)  # 1/7 exact
DOM_UPPER = NOTCH_K0 * (1.0 + TAU_F)  # 571.428571... kW exact
A_2028_TARGET = 0.10
TN_PENALTY_CHF_KW_MO = 9.40  # CHF/kW-mo capacity-reinforcement charge on unabated >500 kW peak

# Step 3 constants (35,040 15-min SCADA ticks = 8,760 h + 8,760 hourly weather + 365 daily intake)
N_TICKS_15M = 35040
DT_HR = 0.25
TAU_OUTAGE_HR = 3.0
TAU_LAGS = int(round(TAU_OUTAGE_HR / DT_HR))  # 12 ticks
FO_GROWTH_2028 = 1.10
FO_PENALTY_CHF_HR = 385.0  # CHF per excess feeder-hour above 3.0 h statutory bar


# =============================================================================
# STEP 1: 3-Way Non-Negative CP/PARAFAC Tensor End-Use Unmixing
# =============================================================================

def _generate_step1(rng):
    h = np.arange(N_HOURS, dtype=float)
    # Strictly positive, well-conditioned, overlapping diurnal shapes (no zero hours!)
    p_hp = 0.35 + 1.25 * np.exp(-0.5 * ((h - 7.5) / 1.8) ** 2) + 1.55 * np.exp(-0.5 * ((h - 19.0) / 2.0) ** 2)
    p_ch = 0.35 + 1.65 * np.exp(-0.5 * ((h - 13.5) / 2.8) ** 2)
    h_night = np.minimum(np.abs(h - 1.5), 24.0 - np.abs(h - 1.5))
    p_ev = 0.45 + 1.45 * np.exp(-0.5 * (h_night / 2.6) ** 2)
    P_true = np.column_stack([p_hp, p_ch, p_ev])
    P_true /= P_true.mean(axis=0, keepdims=True)

    months = np.repeat(np.arange(12), 2)
    is_we = np.tile([0.0, 1.0], 12)
    win = np.cos(2.0 * np.pi * (months - 0.1) / 12.0)
    spr = np.sin(2.0 * np.pi * (months - 0.1) / 12.0)
    m_hp = np.clip(1.05 + 0.85 * win, 0.20, 2.30) * (1.0 + 0.08 * is_we)
    m_ch = np.clip(1.05 - 0.65 * win, 0.35, 2.00) * np.where(is_we > 0.5, 0.55, 1.22)
    m_ev = (1.0 + 0.25 * spr + 0.12 * np.cos(4.0 * np.pi * months / 12.0)) * np.where(is_we > 0.5, 1.18, 0.92)
    M_true = np.column_stack([m_hp, m_ch, m_ev])
    M_true /= (W_DAYS[:, None] * M_true).sum(axis=0, keepdims=True)

    z1 = rng.normal(0.0, 1.0, N_SUBS)
    z2 = rng.normal(0.0, 1.0, N_SUBS)
    z3 = rng.normal(0.0, 1.0, N_SUBS)
    W_true = np.column_stack([
        np.clip(3.80 * np.exp(0.35 * z1), 1.60, 8.20),
        np.clip(4.20 * np.exp(-0.12 * z1 + 0.34 * z2), 1.80, 8.50),
        np.clip(4.40 * np.exp(0.10 * z2 + 0.34 * z3), 2.00, 8.80),
    ])

    Y_clean = np.einsum("sr,dr,hr->sdh", W_true, M_true, P_true)
    sigma_eps = 0.32  # Realistic SCADA measurement/weather noise (~R^2 = 0.994, zero noiseless tell)
    Y_obs = np.maximum(0.05, Y_clean + rng.normal(0.0, sigma_eps, Y_clean.shape))

    g_hp = np.round(2.40 + 0.22 * np.tanh(0.6 * z1), 3)
    K_s = np.round(Y_clean.max(axis=(1, 2)) * 1.16, 2)
    hdd = np.maximum(0.0, 10.5 + 9.8 * win + rng.normal(0.0, 0.45, N_DAYTYPES))
    return {
        "W_true": W_true, "M_true": M_true, "P_true": P_true,
        "Y_clean": Y_clean, "Y_obs": Y_obs, "g_hp": g_hp, "K_s": K_s,
        "hdd": hdd, "months": months, "is_we": is_we,
    }


def _s1_project(W, M, P, g_hp, K_s):
    ms = (W_DAYS[:, None] * M).sum(axis=0)
    ps = P.mean(axis=0)
    Mn = M / ms[None, :]
    Pn = P / ps[None, :]
    Wn = W * (ms * ps)[None, :]
    win_i = [0, 1, 2, 3, 20, 21, 22, 23]
    sum_i = [10, 11, 12, 13, 14, 15]
    hp = int(np.argmax(Mn[win_i].mean(axis=0) / np.maximum(1e-6, Mn[sum_i].mean(axis=0))))
    rem = [c for c in range(3) if c != hp]
    ch = max(rem, key=lambda c: Mn[0::2, c].mean() / np.maximum(1e-6, Mn[1::2, c].mean()))
    ev = [c for c in rem if c != ch][0]
    ord_ = [hp, ch, ev]
    Wn, Mn, Pn = Wn[:, ord_], Mn[:, ord_], Pn[:, ord_]
    W28 = np.column_stack([g_hp * Wn[:, 0], CHVAC_GROWTH_2028 * Wn[:, 1], EV_GROWTH_2028 * Wn[:, 2]])
    Y28 = np.einsum("sr,dr,hr->sdh", W28, Mn, Pn)
    c_hp = float((np.maximum(0.0, Y28 - K_s[:, None, None]) * DAYTYPE_DAYS[None, :, None]).sum()) * HP_PENALTY_CHF_MWH / 1e6
    e_hp = float(Wn[:, 0].sum() * 8.760)
    return c_hp, e_hp, Wn, Mn, Pn


def _kr(A, B):
    return np.einsum("ir,jr->ijr", A, B).reshape(A.shape[0] * B.shape[0], A.shape[1])


def _fit_cp_als(Y, nonneg=False, weighted=False, max_iter=350, seed=0, init_mode="rand", huber_trim=False):
    S, D, H = Y.shape
    dw = np.sqrt(DAYTYPE_DAYS / DAYTYPE_DAYS.mean()) if weighted else np.ones(D)
    Yw = Y * dw[None, :, None]
    if huber_trim:
        # Mild winsorization of extreme 0.5% noise tails to verify robustness
        med = np.median(Yw, axis=0, keepdims=True)
        Yw = np.clip(Yw, 0.05, med * 3.5)
    Y0 = Yw.reshape(S, D * H)
    Y1 = Yw.transpose(1, 0, 2).reshape(D, S * H)
    Y2 = Yw.transpose(2, 0, 1).reshape(H, S * D)
    r0 = np.random.default_rng(seed)
    if init_mode == "svd":
        u0, _, _ = np.linalg.svd(Y0, full_matrices=False)
        u1, _, _ = np.linalg.svd(Y1, full_matrices=False)
        u2, _, _ = np.linalg.svd(Y2, full_matrices=False)
        W, Mw, P = np.abs(u0[:, :3]) + 0.1, np.abs(u1[:, :3]) + 0.1, np.abs(u2[:, :3]) + 0.1
    else:
        W = r0.uniform(0.5, 1.5, (S, 3))
        Mw = r0.uniform(0.5, 1.5, (D, 3))
        P = r0.uniform(0.5, 1.5, (H, 3))

    def _solve_rows(X, B):
        A = np.linalg.lstsq(X, B.T, rcond=None)[0].T
        if not nonneg:
            return A
        G = X.T @ X + 1e-10 * np.eye(3)
        RHS = B @ X
        A = np.maximum(1e-7, A)
        for _ in range(10):
            for k in range(3):
                A[:, k] = np.maximum(1e-7, (RHS[:, k] - A @ G[:, k] + A[:, k] * G[k, k]) / G[k, k])
        return A

    prev = 1e30
    for _ in range(max_iter):
        W = _solve_rows(_kr(Mw, P), Y0)
        W /= np.linalg.norm(W, axis=0, keepdims=True) + 1e-12
        Mw = _solve_rows(_kr(W, P), Y1)
        Mw /= np.linalg.norm(Mw, axis=0, keepdims=True) + 1e-12
        P = _solve_rows(_kr(W, Mw), Y2)
        err = float(np.mean((Yw - np.einsum("sr,dr,hr->sdh", W, Mw, P)) ** 2))
        if abs(prev - err) / max(1e-12, prev) < 1e-11:
            break
        prev = err
    M = Mw / dw[:, None]
    for k in range(3):
        if W[:, k].mean() < 0:
            W[:, k] *= -1.0; P[:, k] *= -1.0
        if M[:, k].mean() < 0:
            M[:, k] *= -1.0; P[:, k] *= -1.0
    return np.maximum(1e-6, W), np.maximum(1e-6, M), np.maximum(1e-6, P)


def _fit_cp_jennrich(Y):
    """Exact algebraic Jennrich simultaneous generalized eigendecomposition + ALS polish."""
    S, D, H = Y.shape
    Y0 = Y.reshape(S, D * H)
    U0, _, _ = np.linalg.svd(Y0, full_matrices=False)
    U0 = U0[:, :3]
    G = np.tensordot(U0.T, Y, axes=([1], [0]))  # (3, D, H)
    U1, _, _ = np.linalg.svd(G.transpose(1, 0, 2).reshape(D, 3 * H), full_matrices=False)
    U1 = U1[:, :3]
    C = np.tensordot(G, U1, axes=([1], [0])).transpose(0, 2, 1)  # (3, 3, H)
    # Use deterministic real slice combinations yielding real eigenvalues
    a = np.cos(np.arange(H) * 0.25)
    b = np.sin(np.arange(H) * 0.25)
    T1 = np.tensordot(C, a, axes=([2], [0]))
    T2 = np.tensordot(C, b, axes=([2], [0]))
    _, V = np.linalg.eig(T1 @ np.linalg.inv(T2))
    W = np.abs(np.real(U0 @ V)) + 1e-3
    M = np.abs(np.real(U1 @ np.linalg.inv(V).T)) + 1e-3
    Y1 = Y.transpose(1, 0, 2).reshape(D, S * H)
    Y2 = Y.transpose(2, 0, 1).reshape(H, S * D)
    P = np.linalg.lstsq(_kr(W, M), Y2.T, rcond=None)[0].T
    prev = 1e30
    for _ in range(350):
        W = np.linalg.lstsq(_kr(M, P), Y0.T, rcond=None)[0].T; W /= np.linalg.norm(W, axis=0, keepdims=True) + 1e-12
        M = np.linalg.lstsq(_kr(W, P), Y1.T, rcond=None)[0].T; M /= np.linalg.norm(M, axis=0, keepdims=True) + 1e-12
        P = np.linalg.lstsq(_kr(W, M), Y2.T, rcond=None)[0].T
        err = float(np.mean((Y - np.einsum("sr,dr,hr->sdh", W, M, P)) ** 2))
        if abs(prev - err) / max(1e-12, prev) < 1e-11:
            break
        prev = err
    for k in range(3):
        if W[:, k].mean() < 0:
            W[:, k] *= -1.0; P[:, k] *= -1.0
        if M[:, k].mean() < 0:
            M[:, k] *= -1.0; P[:, k] *= -1.0
    return np.maximum(1e-6, W), np.maximum(1e-6, M), np.maximum(1e-6, P)


def _fit_hals_2d_nmf(Y, g_hp, K_s, init="nndsvda", seed=42):
    """Standard 2D HALS NMF (equivalent to sklearn NMF solver='cd') on (S*D) x H."""
    S, D, H = Y.shape
    X = Y.reshape(S * D, H)
    k = 3
    if init == "nndsvda":
        u, s, vt = np.linalg.svd(X, full_matrices=False)
        U = np.zeros((X.shape[0], k))
        V = np.zeros((X.shape[1], k))
        U[:, 0] = np.sqrt(s[0]) * np.abs(u[:, 0])
        V[:, 0] = np.sqrt(s[0]) * np.abs(vt[0, :])
        for j in range(1, k):
            up, un = np.maximum(u[:, j], 0.0), np.maximum(-u[:, j], 0.0)
            vp, vn = np.maximum(vt[j, :], 0.0), np.maximum(-vt[j, :], 0.0)
            np_, nn_ = np.linalg.norm(up) * np.linalg.norm(vp), np.linalg.norm(un) * np.linalg.norm(vn)
            if np_ >= nn_:
                U[:, j] = np.sqrt(s[j] * np_) * up / (np.linalg.norm(up) + 1e-12)
                V[:, j] = np.sqrt(s[j] * np_) * vp / (np.linalg.norm(vp) + 1e-12)
            else:
                U[:, j] = np.sqrt(s[j] * nn_) * un / (np.linalg.norm(un) + 1e-12)
                V[:, j] = np.sqrt(s[j] * nn_) * vn / (np.linalg.norm(vn) + 1e-12)
        U[U == 0] = X.mean() * 0.01
        V[V == 0] = X.mean() * 0.01
    else:
        rn = np.random.default_rng(seed)
        sc = np.sqrt(X.mean() / k)
        U = rn.uniform(0.5 * sc, 1.5 * sc, (X.shape[0], k))
        V = rn.uniform(0.5 * sc, 1.5 * sc, (X.shape[1], k))
    for _ in range(600):
        VtV = V.T @ V; XV = X @ V
        for j in range(k):
            U[:, j] = np.maximum(1e-9, (XV[:, j] - U @ VtV[:, j] + U[:, j] * VtV[j, j]) / (VtV[j, j] + 1e-12))
        UtU = U.T @ U; XtU = X.T @ U
        for j in range(k):
            V[:, j] = np.maximum(1e-9, (XtU[:, j] - V @ UtU[:, j] + V[:, j] * UtU[j, j]) / (UtU[j, j] + 1e-12))
    r2 = 1.0 - float(np.sum((X - U @ V.T) ** 2) / np.sum((X - X.mean()) ** 2))
    vs = V.mean(axis=0)
    V /= vs[None, :]
    U *= vs[None, :]
    U3 = U.reshape(S, D, 3)
    win_i = [0, 1, 2, 3, 20, 21, 22, 23]
    sum_i = [10, 11, 12, 13, 14, 15]
    hp = int(np.argmax(U3[:, win_i, :].mean(axis=(0, 1)) / np.maximum(1e-6, U3[:, sum_i, :].mean(axis=(0, 1)))))
    rem = [c for c in range(3) if c != hp]
    ch = max(rem, key=lambda c: U3[:, 0::2, c].mean() / np.maximum(1e-6, U3[:, 1::2, c].mean()))
    ev = [c for c in rem if c != ch][0]
    ord_ = [hp, ch, ev]
    U3 = U3[:, :, ord_]
    V = V[:, ord_]
    s21 = []
    for r in range(3):
        sv = np.linalg.svd(U3[:, :, r], compute_uv=False)
        s21.append(float(sv[1] / sv[0]))
    Y28 = (
        np.einsum("sd,h->sdh", g_hp[:, None] * U3[:, :, 0], V[:, 0])
        + np.einsum("sd,h->sdh", CHVAC_GROWTH_2028 * U3[:, :, 1], V[:, 1])
        + np.einsum("sd,h->sdh", EV_GROWTH_2028 * U3[:, :, 2], V[:, 2])
    )
    c_hp = float((np.maximum(0.0, Y28 - K_s[:, None, None]) * DAYTYPE_DAYS[None, :, None]).sum()) * HP_PENALTY_CHF_MWH / 1e6
    e_hp = float((U3[:, :, 0] * W_DAYS[None, :]).sum() * 8.760)
    return c_hp, e_hp, float(np.mean(s21)), r2


def _fit_hdd_ols_shortcut(Y, hdd, g_hp, K_s):
    x = hdd - hdd.mean()
    b = np.einsum("sdh,d->sh", Y - Y.mean(axis=1, keepdims=True), x) / float(np.sum(x ** 2))
    hp_est = np.maximum(0.0, b[:, None, :] * hdd[None, :, None])
    non_hp = np.maximum(0.0, Y - hp_est)
    Y28 = g_hp[:, None, None] * hp_est + 1.09 * non_hp
    c_hp = float((np.maximum(0.0, Y28 - K_s[:, None, None]) * DAYTYPE_DAYS[None, :, None]).sum()) * HP_PENALTY_CHF_MWH / 1e6
    e_hp = float((hp_est * W_DAYS[None, :, None]).mean(axis=2).sum() * 8.760)
    return c_hp, e_hp


def _fit_s1_one_fact_shortcut(Y, g_hp, K_s):
    summer_base = Y[:, [12, 13, 14, 15], :].mean(axis=1, keepdims=True)
    hp_est = np.maximum(0.0, Y - summer_base)
    non_hp = Y - hp_est
    Y28 = g_hp[:, None, None] * hp_est + 1.09 * non_hp
    c_hp = float((np.maximum(0.0, Y28 - K_s[:, None, None]) * DAYTYPE_DAYS[None, :, None]).sum()) * HP_PENALTY_CHF_MWH / 1e6
    e_hp = float((hp_est * W_DAYS[None, :, None]).mean(axis=2).sum() * 8.760)
    return c_hp, e_hp


# =============================================================================
# STEP 2: Kleven-Waseem Pure Lump-Sum 500 kW Notch Bunching + Friction
# =============================================================================

def _kw_dz_lump(e, k0=NOTCH_K0, tf=TAU_F):
    if e <= 1e-6:
        return k0 * tf
    def f(u):
        return (1.0 + tf) * u - (1.0 / (1.0 + 1.0 / e)) * (u ** (1.0 + 1.0 / e)) - 1.0 / (1.0 + e)
    u_lo = max(1e-5, 1.0 / (1.0 + tf) - 0.5)
    while f(u_lo) > 0:
        u_lo *= 0.5
    u = optimize.brentq(f, u_lo, 1.0 - 1e-10)
    return k0 * (1.0 / u - 1.0)


def _kw_inv_e_lump(dz, k0=NOTCH_K0, tf=TAU_F):
    if dz <= k0 * tf + 1e-3:
        return 0.005
    return optimize.brentq(lambda e: _kw_dz_lump(e, k0, tf) - dz, 1e-4, 6.0)


def _tn_cost_exact(e_hat, n_gt500):
    dz = _kw_dz_lump(e_hat)
    exc_act = np.where(n_gt500 <= NOTCH_K0 + dz, 0.0, n_gt500 - NOTCH_K0)
    exc_in = n_gt500 - NOTCH_K0
    return float(np.sum((1.0 - A_2028_TARGET) * exc_act + A_2028_TARGET * exc_in)) * TN_PENALTY_CHF_KW_MO / 1e6


def _generate_step2(rng):
    N = N_SITES * N_MONTHS
    n_base = np.clip(rng.lognormal(np.log(495.0), 0.34, N), 130.0, 1300.0)
    e_true = 0.42
    a_true = 0.65
    dz_true = _kw_dz_lump(e_true)  # ~224.6 kW -> K0+dz ~ 724.6 kW
    inert = rng.random(N) < a_true
    z_obs = n_base.copy()
    bmask = (~inert) & (n_base > NOTCH_K0) & (n_base <= NOTCH_K0 + dz_true)
    z_obs[bmask] = NOTCH_K0 - np.abs(rng.normal(0.0, 2.0, int(bmask.sum())))
    # Monthly total bill paid (for naive average-rate tariff OLS rival!)
    bill_obs = T0_CHF_KW_MO * z_obs + np.where(z_obs > NOTCH_K0, DELTA_F_CHF_MO, 0.0)
    avg_rate_obs = bill_obs / z_obs
    n_gt500 = n_base[n_base > NOTCH_K0]
    return {
        "z_obs": z_obs, "n_base": n_base, "n_gt500": n_gt500, "avg_rate_obs": avg_rate_obs,
        "e_true": e_true, "a_true": a_true, "dz_true": dz_true,
    }


def _fit_kleven_waseem(z_obs, bw=5.0, deg=4, zl=485.0, zu=780.0, fit_lo=200.0, fit_hi=1100.0,
                       corr=True, use_wls=False):
    edges = np.arange(fit_lo, fit_hi + bw * 0.5, bw)
    cnt, _ = np.histogram(z_obs, bins=edges)
    ctr = 0.5 * (edges[:-1] + edges[1:])
    keep = ~((ctr >= zl) & (ctr <= zu))
    lx = np.log(ctr / NOTCH_K0)
    X = np.column_stack([lx ** k for k in range(deg + 1)])
    w_keep = cnt[keep].astype(float)
    b0 = np.linalg.lstsq(X[keep], np.log(np.maximum(1.0, w_keep)), rcond=None)[0]
    if use_wls:
        wt = np.sqrt(np.maximum(1.0, w_keep))
        b = np.linalg.lstsq(X[keep] * wt[:, None], np.log(np.maximum(1.0, w_keep)) * wt, rcond=None)[0]
    else:
        def nll(beta):
            eta = np.clip(X[keep] @ beta, -5.0, 12.0)
            return float(np.sum(np.exp(eta) - w_keep * eta))
        b = optimize.minimize(nll, b0, method="BFGS").x
    h0 = np.exp(X @ b)
    bm = (ctr >= zl) & (ctr <= NOTCH_K0)
    B = float(np.sum(cnt[bm] - h0[bm]))
    dm = (ctr > NOTCH_K0) & (ctr <= DOM_UPPER)
    a_hat = float(np.clip(np.sum(cnt[dm]) / np.sum(h0[dm]), 0.02, 0.96))
    tmass = B / max(0.05, 1.0 - a_hat) if corr else B
    rb = ctr > NOTCH_K0
    r_h0 = h0[rb]
    cum = np.cumsum(r_h0)
    idx = int(np.searchsorted(cum, tmass))
    if idx == 0:
        dz_h = bw * (tmass / max(1.0, r_h0[0]))
    elif idx >= len(r_h0):
        dz_h = float(ctr[rb][-1] - NOTCH_K0)
    else:
        dz_h = idx * bw + bw * (tmass - cum[idx - 1]) / max(1.0, r_h0[idx])
    e_h = _kw_inv_e_lump(dz_h)
    c_gt = ctr[rb]
    exc_b = float(np.sum(r_h0 * ((1.0 - A_2028_TARGET) * np.where(c_gt <= NOTCH_K0 + dz_h, 0.0, c_gt - NOTCH_K0)
                                 + A_2028_TARGET * (c_gt - NOTCH_K0))))
    tail = z_obs[z_obs > fit_hi]
    exc_t = float(np.sum(tail - NOTCH_K0))
    c_tn = (exc_b + exc_t) * TN_PENALTY_CHF_KW_MO / 1e6
    obs_dom = float(np.sum(cnt[dm]) / np.sum(h0[dm]))
    pred_dom = a_hat if corr else 0.0
    return {"c_tn": c_tn, "e_hat": e_h, "a_hat": a_hat, "dz_hat": dz_h, "obs_dom": obs_dom, "pred_dom": pred_dom}


def _fit_s2_one_fact_shortcut(z_obs):
    """One-fact shortcut: raw count ratio (500..571)/(429..500) without counterfactual h0."""
    c_dom = float(np.sum((z_obs > NOTCH_K0) & (z_obs <= DOM_UPPER)))
    c_below = float(np.sum((z_obs >= NOTCH_K0 - (DOM_UPPER - NOTCH_K0)) & (z_obs <= NOTCH_K0)))
    a_bad = float(np.clip(c_dom / max(1.0, c_below), 0.05, 0.95))
    res_unc = _fit_kleven_waseem(z_obs, corr=False)
    dz_bad = res_unc["dz_hat"] / max(0.05, 1.0 - a_bad)
    e_bad = _kw_inv_e_lump(dz_bad)
    gt = z_obs[z_obs > NOTCH_K0]
    dz_e = _kw_dz_lump(e_bad)
    c_tn = float(np.sum((1.0 - A_2028_TARGET) * np.where(gt <= NOTCH_K0 + dz_e, 0.0, gt - NOTCH_K0)
                        + A_2028_TARGET * (gt - NOTCH_K0))) * TN_PENALTY_CHF_KW_MO / 1e6
    return c_tn, e_bad, a_bad


# =============================================================================
# STEP 3: Non-Homogeneous M_t/G/infinity Storm-Convolved Duration-Tail Deconvolution
# =============================================================================

def _generate_step3(rng):
    H_yr = 8760
    t_hr = np.arange(H_yr, dtype=float)
    season = np.cos(2.0 * np.pi * (t_hr / H_yr - 0.05))
    w_lat = np.zeros(H_yr)
    s_lat = np.zeros(H_yr)
    ew = rng.normal(0.0, 1.0, H_yr)
    es = rng.normal(0.0, 1.0, H_yr)
    for t in range(1, H_yr):
        w_lat[t] = 0.72 * w_lat[t - 1] + math.sqrt(1.0 - 0.72 ** 2) * ew[t]
        s_lat[t] = 0.75 * s_lat[t - 1] + math.sqrt(1.0 - 0.75 ** 2) * es[t]
    wind_ms = np.clip(7.0 + 4.2 * w_lat + 1.4 * season, 0.5, 28.0)
    snow_idx = np.maximum(0.0, 0.6 * season + 0.85 * s_lat - 0.15)
    w15 = np.repeat(wind_ms, 4)
    sn15 = np.repeat(snow_idx, 4)
    hod15 = (np.arange(N_TICKS_15M) % 96) * 0.25
    cos_h = np.cos(2.0 * np.pi * hod15 / 24.0)
    sin_h = np.sin(2.0 * np.pi * hod15 / 24.0)

    b0, bw, bs, bc, bsn = 1.05, 0.115, 0.42, -0.22, -0.15
    lam15 = np.exp(b0 + bw * w15 + bs * sn15 + bc * cos_h + bsn * sin_h)

    k_t, th_t = 7.5, 0.40  # mean 3.00 h, SD 1.095 h
    exc_t = float(k_t * th_t * (1.0 - stats.gamma.cdf(TAU_OUTAGE_HR, a=k_t + 1.0, scale=th_t))
                  - TAU_OUTAGE_HR * (1.0 - stats.gamma.cdf(TAU_OUTAGE_HR, a=k_t, scale=th_t)))
    burn = 192
    lam_full = np.concatenate([lam15[:burn], lam15])
    arr_full = rng.poisson(lam_full * DT_HR)
    tot = int(arr_full.sum())
    t_arr = (np.repeat(np.arange(len(lam_full)), arr_full) + rng.random(tot)) * DT_HR
    dur = rng.gamma(k_t, th_t, size=tot)
    # Exact interval-end SCADA polling: every arrival inside tick k has exact mean age 0.5*DT at t_grid[k]
    t_grid = (np.arange(burn, burn + N_TICKS_15M) + 1.0) * DT_HR
    diff = np.zeros(N_TICKS_15M + 1, dtype=np.int64)
    np.add.at(diff, np.clip(np.searchsorted(t_grid, t_arr, side="left"), 0, N_TICKS_15M), 1)
    np.add.at(diff, np.clip(np.searchsorted(t_grid, t_arr + dur, side="left"), 0, N_TICKS_15M), -1)
    N_t = np.cumsum(diff[:-1]).astype(float)
    A_daily = arr_full[burn:].reshape(365, 96).sum(axis=1).astype(float)
    lam_bar_true = float(lam15.mean())
    c_fo_true = FO_PENALTY_CHF_HR * FO_GROWTH_2028 * 8760.0 * lam_bar_true * exc_t / 1e6
    return {
        "N_t": N_t, "wind_ms": wind_ms, "snow_idx": snow_idx,
        "w15": w15, "sn15": sn15, "hod15": hod15, "cos_h": cos_h, "sin_h": sin_h,
        "A_daily": A_daily, "lam_bar_true": lam_bar_true, "exc_true": exc_t, "c_fo_true": c_fo_true,
    }


def _fit_mginf_joint(s3, fam="gamma", max_lag=28, acov_w=0.0, step_lag=2, daily_w=1.0):
    N_t, w15, sn15, cos_h, sin_h, A_d = s3["N_t"], s3["w15"], s3["sn15"], s3["cos_h"], s3["sin_h"], s3["A_daily"]
    lam_bar = float(A_d.sum() / 8760.0)
    pen_mult = FO_PENALTY_CHF_HR * FO_GROWTH_2028 * 8760.0 / 1e6
    L = 56
    u_conv = (np.arange(L) + 0.5) * DT_HR
    u_edge = np.arange(L + 1, dtype=float) * DT_HR
    lags = np.arange(0, max_lag + 1, step_lag)

    def surv(u, p1, p2):
        if fam == "gamma":
            return 1.0 - stats.gamma.cdf(u, a=p1, scale=p2)
        if fam == "weibull":
            return np.exp(-((np.maximum(0.0, u) / p2) ** p1))
        if fam == "lognormal":
            return 1.0 - stats.norm.cdf((np.log(np.maximum(1e-9, u)) - p1) / p2)
        return 1.0 - stats.invgauss.cdf(u / p2, mu=p1 / p2)

    def conv_causal(lam, S_u):
        pad = np.concatenate([np.full(L - 1, lam[:96].mean()), lam])
        return np.convolve(pad, S_u, mode="valid") * DT_HR

    def nll(th):
        b0_, bw_, bs_, bc_, bsn_, lp1, lp2 = th
        p1 = lp1 if fam == "lognormal" else math.exp(lp1)
        p2 = math.exp(lp2)
        if (fam != "lognormal" and (p1 < 0.3 or p1 > 30.0)) or p2 < 0.05 or p2 > 35.0:
            return 1e12
        eta = np.clip(b0_ + bw_ * w15 + bs_ * sn15 + bc_ * cos_h + bsn_ * sin_h, -8.0, 6.0)
        lam = np.exp(eta)
        mu_d = lam.reshape(365, 96).sum(axis=1) * DT_HR
        ll_d = float(np.sum(mu_d - A_d * np.log(np.maximum(1e-12, mu_d))))
        S_conv = surv(u_conv, p1, p2)
        mu = np.maximum(1e-6, conv_causal(lam, S_conv))
        ll_n = float(np.sum(mu - N_t * np.log(mu)))
        loss = (ll_n + daily_w * ll_d) / float(N_TICKS_15M)
        if acov_w > 0.0:
            res = N_t - mu
            S_ed = surv(u_edge, p1, p2)
            seg = 0.5 * (S_ed[:-1] + S_ed[1:]) * DT_HR
            tail_exact = np.concatenate([np.cumsum(seg[::-1])[::-1], [0.0]])
            g_th = float(lam.mean()) * tail_exact[lags]
            g_em = np.array([float(np.mean(res[:N_TICKS_15M - k] * res[k:])) if k > 0 else float(np.mean(res ** 2)) for k in lags])
            loss += acov_w * float(np.mean((g_em - g_th) ** 2))
        return loss

    init = [1.05, 0.115, 0.42, -0.22, -0.15, math.log(7.0), math.log(0.43)]
    bounds = [(-4.0, 5.0), (-0.5, 1.0), (-1.0, 2.0), (-2.0, 2.0), (-2.0, 2.0), (math.log(0.5), math.log(25.0)), (math.log(0.06), math.log(25.0))]
    if fam == "weibull":
        init[5:] = [math.log(2.8), math.log(3.3)]
    elif fam == "lognormal":
        init[5:] = [math.log(2.9), math.log(0.36)]
        bounds[5] = (-1.0, 3.0)
    elif fam == "invgauss":
        init[5:] = [math.log(3.0), math.log(22.0)]
    opt = optimize.minimize(nll, init, method="L-BFGS-B", bounds=bounds, options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 600})
    b0_, bw_, bs_, bc_, bsn_, lp1, lp2 = opt.x
    p1 = lp1 if fam == "lognormal" else math.exp(lp1)
    p2 = math.exp(lp2)
    lam = np.exp(b0_ + bw_ * w15 + bs_ * sn15 + bc_ * cos_h + bsn_ * sin_h)
    S_conv = surv(u_conv, p1, p2)
    mu = conv_causal(lam, S_conv)
    res = N_t - mu
    ug = np.linspace(TAU_OUTAGE_HR, 35.0, 2000)
    exc = float(np.trapezoid(surv(ug, p1, p2), ug))
    g_tau = float(np.mean(res[:-TAU_LAGS] * res[TAU_LAGS:]))
    disp_pear = float(np.mean((res ** 2) / np.maximum(0.5, mu)))
    disp_vmu = float(np.var(res) / max(0.5, float(np.mean(mu))))
    return {
        "c_fo": pen_mult * lam_bar * exc,
        "exc": exc,
        "c_fubini": pen_mult * max(0.0, g_tau),
        "exc_fubini": max(0.0, g_tau / lam_bar),
        "disp": disp_pear,
        "disp_vmu": disp_vmu,
        "p1": p1,
        "p2": p2,
    }


def _fit_s3_shortcuts(s3):
    N_t, w15, sn15, cos_h, sin_h, A_d = s3["N_t"], s3["w15"], s3["sn15"], s3["cos_h"], s3["sin_h"], s3["A_daily"]
    lam_bar = float(A_d.sum() / 8760.0)
    pen_mult = FO_PENALTY_CHF_HR * FO_GROWTH_2028 * 8760.0 / 1e6
    mean_s = float(N_t.mean() / lam_bar)
    exc_exp = mean_s * math.exp(-TAU_OUTAGE_HR / mean_s)
    c_exp = pen_mult * lam_bar * exc_exp

    Nc = N_t - N_t.mean()
    r1 = float(np.mean(Nc[:-1] * Nc[1:]) / np.var(Nc))
    mu_inar = -DT_HR / math.log(max(1e-6, min(0.999, r1)))
    exc_inar = mu_inar * math.exp(-TAU_OUTAGE_HR / mu_inar)
    c_inar = pen_mult * lam_bar * exc_inar

    cov_raw = float(np.mean(Nc[:-TAU_LAGS] * Nc[TAU_LAGS:]))
    c_raw = pen_mult * cov_raw
    exc_raw = cov_raw / lam_bar

    hod_i = (np.arange(N_TICKS_15M) % 96) // 4
    mon_i = np.clip((np.arange(N_TICKS_15M) * 12) // N_TICKS_15M, 0, 11)
    cell = mon_i * 24 + hod_i
    mu_c = np.zeros_like(N_t)
    for cc in range(288):
        m = cell == cc
        mu_c[m] = N_t[m].mean()
    rc = N_t - mu_c
    cov_cal = float(np.mean(rc[:-TAU_LAGS] * rc[TAU_LAGS:]))
    c_cal = pen_mult * cov_cal
    exc_cal = cov_cal / lam_bar
    disp_cal = float(np.mean((rc ** 2) / np.maximum(0.5, mu_c)))

    X = np.column_stack([np.ones(N_TICKS_15M), w15, sn15, cos_h, sin_h])
    bg = optimize.minimize(lambda b: float(np.mean(np.exp(np.clip(X @ b, -5, 6)) - N_t * np.clip(X @ b, -5, 6))),
                           [2.5, 0.1, 0.3, 0.0, 0.0], method="BFGS").x
    mu_g = np.exp(X @ bg)
    rg = N_t - mu_g
    cov_glm = float(np.mean(rg[:-TAU_LAGS] * rg[TAU_LAGS:]))
    c_glm = pen_mult * cov_glm
    exc_glm = cov_glm / lam_bar
    disp_glm = float(np.mean((rg ** 2) / np.maximum(0.5, mu_g)))
    return {
        "c_exp": c_exp, "exc_exp": exc_exp,
        "c_inar": c_inar, "exc_inar": exc_inar,
        "c_raw": c_raw, "exc_raw": exc_raw,
        "c_cal": c_cal, "exc_cal": exc_cal, "disp_cal": disp_cal,
        "c_glm": c_glm, "exc_glm": exc_glm, "disp_glm": disp_glm,
    }


def build_core():
    rng = np.random.default_rng(SEED)

    # --- STEP 1 ---
    s1 = _generate_step1(rng)
    c_hp_truth, e_hp_truth, _, _, _ = _s1_project(s1["W_true"], s1["M_true"], s1["P_true"], s1["g_hp"], s1["K_s"])
    W_g, M_g, P_g = _fit_cp_als(s1["Y_obs"], nonneg=True, weighted=False, init_mode="svd")
    c_hp_gold, e_hp_gold, _, _, _ = _s1_project(W_g, M_g, P_g, s1["g_hp"], s1["K_s"])
    s1_fam_c, s1_fam_e = [], []
    for sd in range(5):
        wv, mv, pv = _fit_cp_als(s1["Y_obs"], nonneg=True, weighted=False, seed=10 + sd, init_mode="rand")
        cv, ev, _, _, _ = _s1_project(wv, mv, pv, s1["g_hp"], s1["K_s"])
        s1_fam_c.append(cv); s1_fam_e.append(ev)
    for sd in range(3):
        wv, mv, pv = _fit_cp_als(s1["Y_obs"], nonneg=True, weighted=True, seed=20 + sd, init_mode="rand")
        cv, ev, _, _, _ = _s1_project(wv, mv, pv, s1["g_hp"], s1["K_s"])
        s1_fam_c.append(cv); s1_fam_e.append(ev)
    for cfg in [
        dict(nonneg=False, weighted=False, init_mode="svd"),
        dict(nonneg=False, weighted=True, init_mode="svd"),
        dict(nonneg=True, weighted=False, init_mode="svd", huber_trim=True),
    ]:
        wv, mv, pv = _fit_cp_als(s1["Y_obs"], **cfg)
        cv, ev, _, _, _ = _s1_project(wv, mv, pv, s1["g_hp"], s1["K_s"])
        s1_fam_c.append(cv); s1_fam_e.append(ev)
    wj, mj, pj = _fit_cp_jennrich(s1["Y_obs"])
    cv, ev, _, _, _ = _s1_project(wj, mj, pj, s1["g_hp"], s1["K_s"])
    s1_fam_c.append(cv); s1_fam_e.append(ev)

    c_hp_nmf, e_hp_nmf, nmf_r1_err, nmf_r2 = _fit_hals_2d_nmf(s1["Y_obs"], s1["g_hp"], s1["K_s"], init="nndsvda")
    c_hp_hdd, e_hp_hdd = _fit_hdd_ols_shortcut(s1["Y_obs"], s1["hdd"], s1["g_hp"], s1["K_s"])
    c_hp_1f, e_hp_1f = _fit_s1_one_fact_shortcut(s1["Y_obs"], s1["g_hp"], s1["K_s"])
    avg_g = float(np.mean(s1["g_hp"]) * 0.28 + CHVAC_GROWTH_2028 * 0.33 + EV_GROWTH_2028 * 0.39)
    c_hp_direct = float((np.maximum(0.0, s1["Y_obs"] * avg_g - s1["K_s"][:, None, None]) * DAYTYPE_DAYS[None, :, None]).sum()) * HP_PENALTY_CHF_MWH / 1e6
    c_hp_over = c_hp_nmf  # 2D NMF nndsvda over-attributes winter load to HP (~74 M > 46 M EMERGENCY_WAIVER!)

    # --- STEP 2 ---
    s2 = _generate_step2(rng)
    c_tn_truth = _tn_cost_exact(s2["e_true"], s2["n_gt500"])
    kw_g = _fit_kleven_waseem(s2["z_obs"], bw=5.0, deg=4, zl=485.0, zu=780.0, corr=True)
    c_tn_gold, e_tn_gold, a_tn_gold = kw_g["c_tn"], kw_g["e_hat"], kw_g["a_hat"]
    s2_fam_c, s2_fam_e = [], []
    for bw, deg, zl, zu, uwls in [
        (5.0, 2, 485.0, 780.0, False), (5.0, 3, 485.0, 780.0, False), (5.0, 4, 485.0, 780.0, False),
        (5.0, 5, 485.0, 780.0, False), (5.0, 6, 485.0, 780.0, False), (4.0, 4, 484.0, 780.0, False),
        (6.0, 4, 486.0, 780.0, False), (8.0, 4, 484.0, 784.0, False), (10.0, 4, 480.0, 780.0, False),
        (5.0, 4, 480.0, 765.0, False), (5.0, 4, 490.0, 795.0, False), (5.0, 4, 485.0, 780.0, True),
    ]:
        rv = _fit_kleven_waseem(s2["z_obs"], bw=bw, deg=deg, zl=zl, zu=zu, corr=True, use_wls=uwls)
        s2_fam_c.append(rv["c_tn"]); s2_fam_e.append(rv["e_hat"])

    kw_saez = _fit_kleven_waseem(s2["z_obs"], bw=5.0, deg=4, zl=485.0, zu=780.0, corr=False)
    c_tn_saez, e_tn_saez = kw_saez["c_tn"], kw_saez["e_hat"]
    ols_slope = float(np.cov(np.log(s2["avg_rate_obs"]), np.log(s2["z_obs"]))[0, 1] / np.var(np.log(s2["avg_rate_obs"])))
    e_tn_direct = max(0.005, -ols_slope)
    gt_obs = s2["z_obs"][s2["z_obs"] > NOTCH_K0]
    dz_d = _kw_dz_lump(e_tn_direct)
    c_tn_direct = float(np.sum((1.0 - A_2028_TARGET) * np.where(gt_obs <= NOTCH_K0 + dz_d, 0.0, gt_obs - NOTCH_K0)
                               + A_2028_TARGET * (gt_obs - NOTCH_K0))) * TN_PENALTY_CHF_KW_MO / 1e6
    c_tn_1f, e_tn_1f, _ = _fit_s2_one_fact_shortcut(s2["z_obs"])
    # Over-correction: assuming friction a_over = 0.84 -> high structural elasticity e_over -> C_TN < 18 M
    e_tn_over = _kw_inv_e_lump(kw_saez["dz_hat"] / (1.0 - 0.84))
    c_tn_over = _tn_cost_exact(e_tn_over, s2["n_gt500"])

    # --- STEP 3 ---
    s3 = _generate_step3(rng)
    c_fo_truth, exc_fo_truth = s3["c_fo_true"], s3["exc_true"]
    m3_g = _fit_mginf_joint(s3, fam="gamma", acov_w=0.0, daily_w=1.0)
    c_fo_gold, exc_fo_gold = m3_g["c_fo"], m3_g["exc"]
    s3_fam_c, s3_fam_e = [], []
    for fam, mlag, aw, sl in [
        ("gamma", 28, 0.0, 2), ("weibull", 28, 0.0, 2), ("lognormal", 28, 0.0, 2), ("invgauss", 28, 0.0, 2),
        ("gamma", 28, 0.02, 2), ("gamma", 24, 0.02, 2), ("gamma", 32, 0.02, 2), ("gamma", 28, 0.05, 1),
        ("weibull", 28, 0.02, 2), ("lognormal", 28, 0.02, 2), ("invgauss", 28, 0.02, 2), ("gamma", 28, 0.10, 2),
    ]:
        mv = _fit_mginf_joint(s3, fam=fam, max_lag=mlag, acov_w=aw, step_lag=sl)
        s3_fam_c.append(mv["c_fo"]); s3_fam_e.append(mv["exc"])
    # 13th variant: Nonparametric Fubini centered empirical autocovariance directly!
    s3_fam_c.append(m3_g["c_fubini"]); s3_fam_e.append(m3_g["exc_fubini"])

    s3_s = _fit_s3_shortcuts(s3)
    c_fo_exp, exc_fo_exp = s3_s["c_exp"], s3_s["exc_exp"]
    c_fo_inar, exc_fo_inar = s3_s["c_inar"], s3_s["exc_inar"]
    c_fo_raw, exc_fo_raw = s3_s["c_raw"], s3_s["exc_raw"]
    c_fo_1f, exc_fo_1f = s3_s["c_cal"], s3_s["exc_cal"]
    c_fo_glm, exc_fo_glm = s3_s["c_glm"], s3_s["exc_glm"]
    c_fo_over = 0.0

    print("=== V11 DIAGNOSTIC SUMMARY ===")
    print(f"Step 1 (HP): truth={c_hp_truth:.3f} gold={c_hp_gold:.3f} fam=[{min(s1_fam_c):.3f}, {max(s1_fam_c):.3f}] | "
          f"HDD={c_hp_hdd:.3f} direct={c_hp_direct:.3f} 2D-NMF={c_hp_nmf:.3f}(R2={nmf_r2:.5f},r1={nmf_r1_err:.4f}) 1f={c_hp_1f:.3f}")
    print(f"Step 1 E_HP: truth={e_hp_truth:.2f} gold={e_hp_gold:.2f} fam=[{min(s1_fam_e):.2f}, {max(s1_fam_e):.2f}] | "
          f"HDD={e_hp_hdd:.2f} 2D-NMF={e_hp_nmf:.2f} 1f={e_hp_1f:.2f}")
    print(f"Step 2 (TN): truth={c_tn_truth:.3f} gold={c_tn_gold:.3f} fam=[{min(s2_fam_c):.3f}, {max(s2_fam_c):.3f}] | "
          f"Saez={c_tn_saez:.3f} direct={c_tn_direct:.3f} 1f={c_tn_1f:.3f} over={c_tn_over:.3f}")
    print(f"Step 2 e/a*: e_t={s2['e_true']:.3f} e_g={e_tn_gold:.3f} fam=[{min(s2_fam_e):.3f}, {max(s2_fam_e):.3f}] a_g={a_tn_gold:.3f} | "
          f"e_saez={e_tn_saez:.3f} e_dir={e_tn_direct:.3f} e_1f={e_tn_1f:.3f}")
    print(f"Step 3 (FO): truth={c_fo_truth:.3f} gold={c_fo_gold:.3f} fubini={m3_g['c_fubini']:.3f} fam=[{min(s3_fam_c):.3f}, {max(s3_fam_c):.3f}] | "
          f"Exp={c_fo_exp:.3f} GLM={c_fo_glm:.3f}(d={s3_s['disp_glm']:.3f}) Cal1f={c_fo_1f:.3f} Raw={c_fo_raw:.3f} over={c_fo_over:.3f}")
    print(f"Step 3 exc:  truth={exc_fo_truth:.4f} gold={exc_fo_gold:.4f} fam=[{min(s3_fam_e):.4f}, {max(s3_fam_e):.4f}] disp_g={m3_g['disp']:.4f}")

    # Hurried routes per stump (each crosses a band AND flips the #1 bridge leader!):
    #   S1 hurried = HDD-OLS (drops HP below 30.0 M -> loses #1 to TN!)
    #   S2 hurried = Standard Uncorrected Saez bunching (lifts TN above 30.0 M & steals #1!)
    #   S3 hurried = Little's Law M/M/inf Exponential (lifts FO above 30.0 M!)
    # Rigorous standard route = 2D-NMF (R^2=0.994!) + Uncorrected Saez + Contemporaneous Weather GLM
    g_map = {"HEAT_PUMP_OVERLOAD": c_hp_gold, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_gold, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_gold}
    h_map = {"HEAT_PUMP_OVERLOAD": c_hp_hdd, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_saez, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_exp}

    def _lat(dropped):
        return {
            "HEAT_PUMP_OVERLOAD": h_map["HEAT_PUMP_OVERLOAD"] if "S1" in dropped else g_map["HEAT_PUMP_OVERLOAD"],
            "TARIFF_NOTCH_CAPACITY_GAP": h_map["TARIFF_NOTCH_CAPACITY_GAP"] if "S2" in dropped else g_map["TARIFF_NOTCH_CAPACITY_GAP"],
            "OUTAGE_EXCEEDANCE_PENALTY": h_map["OUTAGE_EXCEEDANCE_PENALTY"] if "S3" in dropped else g_map["OUTAGE_EXCEEDANCE_PENALTY"],
        }

    lattice = {
        "S1": _lat({"S1"}), "S2": _lat({"S2"}), "S3": _lat({"S3"}),
        "S1+S2": _lat({"S1", "S2"}), "S1+S3": _lat({"S1", "S3"}), "S2+S3": _lat({"S2", "S3"}),
        "S1+S2+S3": _lat({"S1", "S2", "S3"}),
    }

    gen_map = {"HEAT_PUMP_OVERLOAD": c_hp_over, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_over, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_raw}
    hedge_map = {"HEAT_PUMP_OVERLOAD": c_hp_direct, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_direct, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_exp}
    cutoff_map = {"HEAT_PUMP_OVERLOAD": c_hp_1f, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_1f, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_1f}
    cutoff_alt = {"HEAT_PUMP_OVERLOAD": c_hp_hdd, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_saez, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_inar}

    fal_gold = abs(m3_g["disp"] - 1.0)
    fal_nmf = nmf_r1_err + abs(m3_g["disp"] - 1.0)
    fal_saez = abs(kw_saez["obs_dom"] - kw_saez["pred_dom"]) + abs(m3_g["disp"] - 1.0)
    fal_glm = abs(s3_s["disp_glm"] - 1.0)
    fal_cal = abs(s3_s["disp_cal"] - 1.0)

    spec = {
        "task": "ag_task14 v11 (Mittelland Netzwerke AG FY2028/29 Reliability Bridge)",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            "HEAT_PUMP_OVERLOAD": {
                "lines": BAND_LINES,
                "truth": c_hp_truth,
                "golden": c_hp_gold,
                "family": s1_fam_c,
                "routes": {"direct": c_hp_direct, "rigorous": c_hp_nmf, "hdd_ols": c_hp_hdd},
            },
            "TARIFF_NOTCH_CAPACITY_GAP": {
                "lines": BAND_LINES,
                "truth": c_tn_truth,
                "golden": c_tn_gold,
                "family": s2_fam_c,
                "routes": {"direct": c_tn_direct, "rigorous": c_tn_saez},
            },
            "OUTAGE_EXCEEDANCE_PENALTY": {
                "lines": BAND_LINES,
                "truth": c_fo_truth,
                "golden": c_fo_gold,
                "family": s3_fam_c,
                "routes": {"direct": c_fo_exp, "rigorous": c_fo_glm, "inar1": c_fo_inar, "raw_cov": c_fo_raw},
            },
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "HEAT_PUMP_OVERLOAD",
                "said_out_loud": "Disaggregate the 3-mode (substation x day-type x hour) load tensor into three behind-the-meter end-use classes without 2D rotational mixing before projecting FY2028/29 thermal overloads.",
                "steps_left": 4,
                "precedents": ["L28", "L08"],
                "sides": {"over": {"HEAT_PUMP_OVERLOAD": c_hp_over, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_gold, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_gold}},
                "one_fact_shortcut": {
                    "members": {"HEAT_PUMP_OVERLOAD": c_hp_1f, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_gold, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_gold},
                    "figures": {"F1_HP_COST": c_hp_1f, "F2_HP_GWH": e_hp_1f, "F3_TN_COST": c_tn_gold, "F4_TN_ELAST": e_tn_gold, "F5_FO_COST": c_fo_gold, "F6_FO_EXC": exc_fo_gold},
                },
            },
            "S2": {
                "axis": "who",
                "opens": "TARIFF_NOTCH_CAPACITY_GAP",
                "said_out_loud": "Estimate frictionless commercial peak-demand elasticity at the 500 kW capacity tariff notch after measuring manual optimization inertia inside the strictly dominated region.",
                "steps_left": 4,
                "precedents": ["L11", "N01"],
                "sides": {"over": {"HEAT_PUMP_OVERLOAD": c_hp_gold, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_over, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_gold}},
                "one_fact_shortcut": {
                    "members": {"HEAT_PUMP_OVERLOAD": c_hp_gold, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_1f, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_gold},
                    "figures": {"F1_HP_COST": c_hp_gold, "F2_HP_GWH": e_hp_gold, "F3_TN_COST": c_tn_1f, "F4_TN_ELAST": e_tn_1f, "F5_FO_COST": c_fo_gold, "F6_FO_EXC": exc_fo_gold},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "OUTAGE_EXCEEDANCE_PENALTY",
                "said_out_loud": "Recover individual rural outage duration exceedance above 3.0 hours from concurrent open-fault counts after removing the lagged weather-arrival convolution.",
                "steps_left": 4,
                "precedents": ["L28", "L08"],
                "sides": {"over": {"HEAT_PUMP_OVERLOAD": c_hp_gold, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_gold, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_over}},
                "one_fact_shortcut": {
                    "members": {"HEAT_PUMP_OVERLOAD": c_hp_gold, "TARIFF_NOTCH_CAPACITY_GAP": c_tn_gold, "OUTAGE_EXCEEDANCE_PENALTY": c_fo_1f},
                    "figures": {"F1_HP_COST": c_hp_gold, "F2_HP_GWH": e_hp_gold, "F3_TN_COST": c_tn_gold, "F4_TN_ELAST": e_tn_gold, "F5_FO_COST": c_fo_1f, "F6_FO_EXC": exc_fo_1f},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Joint structural-invariant diagnostic (S1 rank-1 loading violation + S2 dominated-region mass mismatch + S3 M_t/G/inf Poisson dispersion excess |disp - 1|)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_gold,
            "rivals": {
                "s1_2d_nmf": fal_nmf,
                "s2_uncorrected_saez": fal_saez,
                "s3_contemp_weather_glm": fal_glm,
                "s3_calendar_detrend": fal_cal,
            },
        },
        "run_routes": {
            "generous": gen_map,
            "calibrated": {"none": "No validation slice or benchmark archive in the pack observes FY2028/29 behind-the-meter class volumes, frictionless BEMS demand elasticity, or individual rural outage durations."},
            "hedge": hedge_map,
            "cutoff": cutoff_map,
            "cutoff:alt_thresholds": cutoff_alt,
        },
        "steps": {
            "STEP1": {"title": "Behind-the-meter Heat-Pump overload (3-way CP/PARAFAC)", "stumps": ["S1"], "share": 25.0},
            "STEP2": {"title": "Commercial 500 kW notch capacity gap (Kleven-Waseem)", "stumps": ["S2"], "share": 25.0},
            "STEP3": {"title": "Rural >3h outage exceedance penalty (M_t/G/inf)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            {"id": "F1_HP_COST", "step": "STEP1", "weight": 1.0, "member": "HEAT_PUMP_OVERLOAD",
             "routes": {"generous": c_hp_over, "hedge": c_hp_direct, "cutoff": c_hp_1f, "cutoff:alt_thresholds": c_hp_hdd}},
            {"id": "F2_HP_GWH", "step": "STEP1", "weight": 1.0, "golden": e_hp_gold, "family": s1_fam_e,
             "lattice": {k: (e_hp_hdd if "S1" in k.split("+") else e_hp_gold) for k in lattice},
             "routes": {"rigorous": e_hp_nmf, "direct": e_hp_hdd, "generous": e_hp_nmf, "hedge": e_hp_hdd, "cutoff": e_hp_1f, "cutoff:alt_thresholds": e_hp_hdd}},

            {"id": "F3_TN_COST", "step": "STEP2", "weight": 1.0, "member": "TARIFF_NOTCH_CAPACITY_GAP",
             "routes": {"generous": c_tn_over, "hedge": c_tn_direct, "cutoff": c_tn_1f, "cutoff:alt_thresholds": c_tn_saez}},
            {"id": "F4_TN_ELAST", "step": "STEP2", "weight": 1.0, "golden": e_tn_gold, "family": s2_fam_e,
             "lattice": {k: (e_tn_saez if "S2" in k.split("+") else e_tn_gold) for k in lattice},
             "routes": {"rigorous": e_tn_saez, "direct": e_tn_direct, "generous": e_tn_over, "hedge": e_tn_direct, "cutoff": e_tn_1f, "cutoff:alt_thresholds": e_tn_saez}},

            {"id": "F5_FO_COST", "step": "STEP3", "weight": 1.0, "member": "OUTAGE_EXCEEDANCE_PENALTY",
             "routes": {"generous": c_fo_raw, "hedge": c_fo_exp, "cutoff": c_fo_1f, "cutoff:alt_thresholds": c_fo_inar}},
            {"id": "F6_FO_EXC", "step": "STEP3", "weight": 1.0, "golden": exc_fo_gold, "family": s3_fam_e,
             "lattice": {k: (exc_fo_exp if "S3" in k.split("+") else exc_fo_gold) for k in lattice},
             "routes": {"rigorous": exc_fo_glm, "direct": exc_fo_exp, "generous": exc_fo_raw, "hedge": exc_fo_exp, "cutoff": exc_fo_1f, "cutoff:alt_thresholds": exc_fo_inar}},
        ],
    }
    return spec


if __name__ == "__main__":
    spec = build_core()
    sys.exit(corelib.run(spec))
