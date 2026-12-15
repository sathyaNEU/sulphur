#!/usr/bin/env python3
"""task4 Architecture 15: Aldercrest Statistical Systems Inc. (Toronto, ON)
General Statistics & Data Science -- Forecasting & Predictive Modeling.

Proves the Level-5 core on the world's own simulated arrays before any pack exists:
  Step 1 (S1, axis when): Non-causal (anticipative) MAR(1,1)-t_nu 72-hour surge tail
                          forecasting via exact non-Gaussian MLE + Gourieroux-Jasiak SIR.
  Step 2 (S2, axis unit): High-dimensional spiked-covariance RMT / BBP spectral
                          deconvolution across p=595 sub-models over n=700 windows (c=0.85).
  Step 3 (S3, axis against): Panel fractional long-memory ARFIMA(0,d,0) cumulative
                             multi-horizon drift scaling across J=120 streams x T=180 days.

Non-additive combination (multi_period_trajectory_or_timing):
  E_h = (1 + delta_h * Q95_72h / 10.0) * sqrt(w_h^2 * Lambda3_pop + s_h^2 * sigma_cum(H_h)^2)
evaluated across four forward SLA review checkpoints (H1_2027, H2_2027, H1_2028, H2_2028)
against each checkpoint's SLA Reserve Governance Ceiling C_h.
"""
import os
import sys
import math
import numpy as np
from scipy import stats, optimize, special, linalg
from sklearn.covariance import LedoitWolf, OAS

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

# ---------------------------------------------------------------------------
# Frozen World Parameters (Seeded, Pure Process Simulation)
# ---------------------------------------------------------------------------
WORLD_SEED = 41502026
SIR_SEED = 415099

# Step 1: 6-hourly Surge Index, 2023-01-01 00:00 UTC to 2026-12-31 18:00 UTC (T1=5844)
T1 = 5844
PHI_TRUE = 0.22
PSI_TRUE = 0.78
NU_TRUE = 3.40
SC1_TRUE = 1.00
H_SURGE = 12          # 72 hours = 12 six-hour windows
ESC_THRESH = 12.5     # filed escalation trigger threshold (index points)

# Step 2: Wide Calibration Residual Panel (n2=700 calibration runs x p2=595 sub-models)
N2 = 700
P2 = 595
C2 = P2 / float(N2)   # 0.85
SIG2_BULK_TRUE = 4.00
ELLS_TRUE = np.array([2.40, 1.85, 1.45])  # all well above sqrt(0.85)=0.9220

# Step 3: Baseline Drift Calibration Panel (J3=120 independent streams x T3=180 days = 21,600 rows)
J3 = 120
T3 = 180
D_TRUE = 0.34
SIG_XI_TRUE = 1.00

# Forward Checkpoint Schedule (filed in PRG-2027.pdf & horizon_exposure_schedule_2027_2028.xlsx)
# H_h: cumulative drift horizon in operating days; delta_h: near-term surge coupling;
# w_h: cross-sectional common-mode exposure weight; s_h: baseline drift scale factor;
# C_h: SLA Reserve Governance Ceiling (SRU).
CHECKPOINTS = {
    "H1_2027": {"H": 180, "delta": 1.35, "w": 8.0,  "s": 0.45, "C": 195.0},
    "H2_2027": {"H": 365, "delta": 0.45, "w": 36.0, "s": 0.70, "C": 418.0},
    "H1_2028": {"H": 545, "delta": 0.45, "w": 28.0, "s": 0.75, "C": 470.0},
    "H2_2028": {"H": 730, "delta": 0.10, "w": 6.0,  "s": 1.05, "C": 300.0},
}
CHECKPOINT_ORDER = ["H1_2027", "H2_2027", "H1_2028", "H2_2028"]


# ---------------------------------------------------------------------------
# Exact Process Simulation
# ---------------------------------------------------------------------------
def arfima0d0_acov(d, sig2, max_lag):
    g = np.empty(max_lag + 1, dtype=float)
    g[0] = sig2 * special.gamma(1.0 - 2.0 * d) / (special.gamma(1.0 - d) ** 2)
    for k in range(1, max_lag + 1):
        g[k] = g[k - 1] * (k - 1.0 + d) / (k - d)
    return g


def cum_sd_from_acov(g, H):
    ks = np.arange(1, H, dtype=float)
    var_h = H * g[0] + 2.0 * float(np.sum((H - ks) * g[1:H]))
    return float(np.sqrt(max(var_h, 1e-12)))


def simulate_world(seed=WORLD_SEED):
    rng = np.random.default_rng(seed)

    # 1. Stationary MAR(1,1)-t_nu trajectory, sliced cleanly at an organic elevated surge onset
    burn = 600
    extra = 4000
    N_tot = T1 + 2 * burn + extra
    eps1 = stats.t.rvs(df=NU_TRUE, scale=SC1_TRUE, size=N_tot, random_state=rng)
    u1 = np.zeros(N_tot)
    for t in range(N_tot - 2, -1, -1):
        u1[t] = PSI_TRUE * u1[t + 1] + eps1[t]
    X_long = np.zeros(N_tot)
    for t in range(1, N_tot):
        X_long[t] = PHI_TRUE * X_long[t - 1] + u1[t]

    # Pick an organic elevated surge onset inside the stationary interior (no synthetic gluing)
    cand_start = burn + T1
    cand_end = burn + T1 + extra - 20
    best_t = None
    best_score = 1e9
    for idx in range(cand_start, cand_end):
        x_cur = X_long[idx]
        x_prev = X_long[idx - 1]
        if 8.8 <= x_cur <= 10.4 and 0.68 * x_cur <= x_prev <= 0.88 * x_cur:
            sc = abs(x_cur - 9.5) + abs(x_prev / x_cur - 0.78) * 5.0
            if sc < best_score:
                best_score = sc
                best_t = idx
    assert best_t is not None, "No organic surge onset found in MAR simulation"
    X1 = X_long[best_t - T1 + 1: best_t + 1].copy()

    # 2. High-dimensional spiked covariance panel (N2 x P2)
    Q_orth, _ = np.linalg.qr(rng.standard_normal((P2, len(ELLS_TRUE))))
    Sigma2 = SIG2_BULK_TRUE * (
        np.eye(P2) + sum(l * np.outer(Q_orth[:, i], Q_orth[:, i]) for i, l in enumerate(ELLS_TRUE))
    )
    L2 = linalg.cholesky(Sigma2, lower=True)
    X2 = (L2 @ rng.standard_normal((P2, N2))).T  # shape (N2, P2)

    # 3. Multi-stream fractional long-memory panel (J3 x T3)
    g3_sim = arfima0d0_acov(D_TRUE, SIG_XI_TRUE ** 2, T3)
    L3 = linalg.cholesky(linalg.toeplitz(g3_sim[:T3]), lower=True)
    E3 = (L3 @ rng.standard_normal((T3, J3))).T  # shape (J3, T3)

    return {
        "X1": X1,
        "X2": X2,
        "E3": E3,
        "Sigma2_true": Sigma2,
        "lam_true": SIG2_BULK_TRUE * (1.0 + ELLS_TRUE),
    }


# ---------------------------------------------------------------------------
# Step 1 Estimators: Non-Causal MAR(1,1)-t vs Causal AR / GARCH / Analog
# ---------------------------------------------------------------------------
def ljung_box(r, lags=10):
    n = len(r)
    r0 = r - np.mean(r)
    c0 = float(np.dot(r0, r0)) / n
    Q = 0.0
    for k in range(1, lags + 1):
        rk = float(np.dot(r0[k:], r0[:-k])) / (n * c0)
        Q += (rk ** 2) / (n - k)
    Q *= n * (n + 2)
    return float(Q), float(1.0 - stats.chi2.cdf(Q, df=lags))


def fit_mar11_t(x, demean=False, trim=0):
    xx = x[trim: len(x) - trim] if trim > 0 else x
    mu = float(np.mean(xx)) if demean else 0.0
    xc = xx - mu

    def nll(p):
        phi, psi, log_sc, log_nu = p
        if abs(phi) >= 0.97 or abs(psi) >= 0.97:
            return 1e12
        sc = math.exp(log_sc)
        nu = 2.05 + math.exp(log_nu)
        r = (1.0 + phi * psi) * xc[1:-1] - phi * xc[:-2] - psi * xc[2:]
        return float(-np.sum(stats.t.logpdf(r, df=nu, scale=sc)))

    res = optimize.minimize(nll, [0.20, 0.78, 0.0, math.log(1.4)], method="Nelder-Mead",
                            options={"maxiter": 6000, "xatol": 1e-6, "fatol": 1e-6})
    phi, psi = float(res.x[0]), float(res.x[1])
    sc, nu = float(math.exp(res.x[2])), float(2.05 + math.exp(res.x[3]))
    r_hat = (1.0 + phi * psi) * xc[1:-1] - phi * xc[:-2] - psi * xc[2:]
    return {"phi": phi, "psi": psi, "sc": sc, "nu": nu, "mu": mu, "ll": float(-res.fun), "res": r_hat}


def fit_mar21_t(x):
    def nll(p):
        phi1, phi2, psi, log_sc, log_nu = p
        if abs(psi) >= 0.97 or abs(phi2) >= 0.95 or abs(phi1) + phi2 >= 0.97 or phi2 - abs(phi1) >= 0.97:
            return 1e12
        sc, nu = math.exp(log_sc), 2.05 + math.exp(log_nu)
        # (1 - phi1 B - phi2 B^2)(x_t - psi x_{t+1}) for t=2..T-2
        u = x[:-1] - psi * x[1:]  # length T-1, index t corresponds to u_t
        r = u[2:] - phi1 * u[1:-1] - phi2 * u[:-2]
        return float(-np.sum(stats.t.logpdf(r, df=nu, scale=sc)))

    res = optimize.minimize(nll, [0.22, 0.0, 0.78, 0.0, math.log(1.4)], method="Nelder-Mead",
                            options={"maxiter": 6000})
    return {"phi1": float(res.x[0]), "phi2": float(res.x[1]), "psi": float(res.x[2]),
            "sc": float(math.exp(res.x[3])), "nu": float(2.05 + math.exp(res.x[4])), "ll": float(-res.fun)}


def fit_mar12_t(x):
    def nll(p):
        phi, psi1, psi2, log_sc, log_nu = p
        if abs(phi) >= 0.97 or abs(psi2) >= 0.95 or abs(psi1) + psi2 >= 0.97 or psi2 - abs(psi1) >= 0.97:
            return 1e12
        sc, nu = math.exp(log_sc), 2.05 + math.exp(log_nu)
        # w_t = x_t - phi x_{t-1} for t=1..T-1; eps_t = w_t - psi1 w_{t+1} - psi2 w_{t+2}
        w = x[1:] - phi * x[:-1]
        r = w[:-2] - psi1 * w[1:-1] - psi2 * w[2:]
        return float(-np.sum(stats.t.logpdf(r, df=nu, scale=sc)))

    res = optimize.minimize(nll, [0.22, 0.78, 0.0, 0.0, math.log(1.4)], method="Nelder-Mead",
                            options={"maxiter": 6000})
    return {"phi": float(res.x[0]), "psi1": float(res.x[1]), "psi2": float(res.x[2]),
            "sc": float(math.exp(res.x[3])), "nu": float(2.05 + math.exp(res.x[4])), "ll": float(-res.fun)}


def fit_mar11_skewt(x):
    """Fernandez-Steel asymmetric Student-t MAR(1,1) MLE (valid distributional variant)."""
    def logpdf_st(r, nu, sc, gamma):
        # f(r) = (2/(gamma + 1/gamma)) * (1/sc) * t_nu(r/(sc*gamma)) if r>=0 else t_nu(r*gamma/sc)
        z = np.where(r >= 0.0, r / (sc * gamma), r * gamma / sc)
        return math.log(2.0 / (gamma + 1.0 / gamma)) + stats.t.logpdf(z, df=nu) - math.log(sc)

    def nll(p):
        phi, psi, log_sc, log_nu, log_gam = p
        if abs(phi) >= 0.97 or abs(psi) >= 0.97 or abs(log_gam) > 0.6:
            return 1e12
        sc, nu, gam = math.exp(log_sc), 2.05 + math.exp(log_nu), math.exp(log_gam)
        r = (1.0 + phi * psi) * x[1:-1] - phi * x[:-2] - psi * x[2:]
        return float(-np.sum(logpdf_st(r, nu, sc, gam)))

    res = optimize.minimize(nll, [0.22, 0.78, 0.0, math.log(1.4), 0.0], method="Nelder-Mead",
                            options={"maxiter": 7000})
    return {"phi": float(res.x[0]), "psi": float(res.x[1]), "sc": float(math.exp(res.x[2])),
            "nu": float(2.05 + math.exp(res.x[3])), "gamma": float(math.exp(res.x[4])), "ll": float(-res.fun)}


def mar11_sir_forecast(x_T, x_Tm1, phi, psi, nu, sc, mu=0.0, H=H_SURGE, M_sim=1000000, seed=SIR_SEED,
                       phi2=0.0, x_Tm2=None, psi2=0.0, gamma=1.0):
    """Exact Gourieroux-Jasiak (2016) Sampling-Importance-Resampling predictive peak distribution."""
    rr = np.random.default_rng(seed)
    xc_T = x_T - mu
    xc_Tm1 = x_Tm1 - mu
    xc_Tm2 = (x_Tm2 - mu) if x_Tm2 is not None else xc_Tm1
    u_T = xc_T - phi * xc_Tm1 - phi2 * xc_Tm2

    K = 50
    if abs(gamma - 1.0) < 1e-6:
        eps_b = rr.standard_t(df=nu, size=(M_sim, K + H)) * sc
    else:
        # Draw from Fernandez-Steel skew-t: p(>=0) = gamma^2 / (1 + gamma^2)
        p_pos = (gamma ** 2) / (1.0 + gamma ** 2)
        sgn = np.where(rr.random((M_sim, K + H)) < p_pos, 1.0, -1.0)
        mag = np.abs(rr.standard_t(df=nu, size=(M_sim, K + H)) * sc)
        eps_b = np.where(sgn > 0, mag * gamma, -mag / gamma)

    if abs(psi2) < 1e-6:
        u_curr = eps_b[:, :K] @ (psi ** np.arange(K))
        u_p = np.empty((M_sim, H))
        u_p[:, H - 1] = u_curr
        for h in range(H - 2, -1, -1):
            u_p[:, h] = psi * u_p[:, h + 1] + eps_b[:, K + h]
        err0 = u_T - psi * u_p[:, 0]
    else:
        # Backward AR(2) filter u_t = psi * u_{t+1} + psi2 * u_{t+2} + eps_t
        u_full = np.zeros((M_sim, K + H))
        for j in range(K + H - 3, -1, -1):
            u_full[:, j] = psi * u_full[:, j + 1] + psi2 * u_full[:, j + 2] + eps_b[:, j]
        u_p = u_full[:, :H]
        err0 = u_T - psi * u_p[:, 0] - psi2 * u_p[:, 1]

    if abs(gamma - 1.0) < 1e-6:
        lw = stats.t.logpdf(err0, df=nu, scale=sc)
    else:
        z = np.where(err0 >= 0.0, err0 / (sc * gamma), err0 * gamma / sc)
        lw = stats.t.logpdf(z, df=nu)
    lw -= np.max(lw)
    w = np.exp(lw)
    w /= np.sum(w)
    ess = float(1.0 / np.sum(w ** 2))

    x_p = np.empty((M_sim, H))
    prev1 = np.full(M_sim, xc_T)
    prev2 = np.full(M_sim, xc_Tm1)
    for h in range(H):
        x_p[:, h] = phi * prev1 + phi2 * prev2 + u_p[:, h]
        prev2, prev1 = prev1, x_p[:, h]
    peaks = x_p.max(axis=1) + mu
    idx = np.argsort(peaks)
    cw = np.cumsum(w[idx])
    q95 = float(peaks[idx[np.searchsorted(cw, 0.95)]])
    p_esc = float(100.0 * np.sum(w * (peaks > ESC_THRESH)))
    return {"q95": q95, "p_esc": p_esc, "ess": ess}


def fit_causal_ar2_t(x):
    Z = np.column_stack([x[1:-1], x[:-2]])
    b_ols = np.linalg.lstsq(Z, x[2:], rcond=None)[0]
    r_ols = x[2:] - Z @ b_ols

    def nll(p):
        p1, p2, log_sc, log_nu = p
        if abs(p2) >= 0.98 or abs(p1) + p2 >= 0.99 or p2 - abs(p1) >= 0.99:
            return 1e12
        sc, nu = math.exp(log_sc), 2.05 + math.exp(log_nu)
        r = x[2:] - p1 * x[1:-1] - p2 * x[:-2]
        return float(-np.sum(stats.t.logpdf(r, df=nu, scale=sc)))

    res = optimize.minimize(nll, [b_ols[0], b_ols[1], math.log(np.std(r_ols)), math.log(2.0)],
                            method="Nelder-Mead", options={"maxiter": 6000})
    p1, p2 = float(res.x[0]), float(res.x[1])
    sc, nu = float(math.exp(res.x[2])), float(2.05 + math.exp(res.x[3]))
    return {"p1": p1, "p2": p2, "sc": sc, "nu": nu, "ll": float(-res.fun),
            "b_ols": b_ols, "r_ols": r_ols}


def fit_causal_ar2_garch_t(x, b_ols, r_ols):
    def nll(p):
        p1, p2, log_om, la, lb, log_nu = p
        om = math.exp(log_om)
        a = 0.45 / (1.0 + math.exp(-la))
        b = (0.985 - a) / (1.0 + math.exp(-lb))
        nu = 2.1 + math.exp(log_nu)
        r = x[2:] - p1 * x[1:-1] - p2 * x[:-2]
        h = np.empty_like(r)
        h[0] = float(np.var(r))
        for t in range(1, len(r)):
            h[t] = om + a * (r[t - 1] ** 2) + b * h[t - 1]
        sc = np.sqrt(h * (nu - 2.0) / nu)
        return float(-np.sum(stats.t.logpdf(r, df=nu, scale=sc)))

    res = optimize.minimize(nll, [b_ols[0], b_ols[1], math.log(0.25), -1.0, 1.5, math.log(2.0)],
                            method="Nelder-Mead", options={"maxiter": 7000})
    p1, p2 = float(res.x[0]), float(res.x[1])
    om = float(math.exp(res.x[2]))
    a = float(0.45 / (1.0 + math.exp(-res.x[3])))
    b = float((0.985 - a) / (1.0 + math.exp(-res.x[4])))
    nu = float(2.1 + math.exp(res.x[5]))
    r = x[2:] - p1 * x[1:-1] - p2 * x[:-2]
    h = np.empty_like(r)
    h[0] = float(np.var(r))
    for t in range(1, len(r)):
        h[t] = om + a * (r[t - 1] ** 2) + b * h[t - 1]
    return {"p1": p1, "p2": p2, "om": om, "a": a, "b": b, "nu": nu,
            "h_last": float(h[-1]), "r_last": float(r[-1]), "ll": float(-res.fun)}


def causal_ar2_forecast(x_T, x_Tm1, p1, p2, sc, nu=None, H=H_SURGE, M_sim=120000, seed=SIR_SEED):
    rr = np.random.default_rng(seed)
    eps = rr.normal(0.0, sc, size=(M_sim, H)) if nu is None else stats.t.rvs(df=nu, scale=sc, size=(M_sim, H), random_state=rr)
    x_p = np.empty((M_sim, H))
    prev1 = np.full(M_sim, x_T)
    prev2 = np.full(M_sim, x_Tm1)
    for h in range(H):
        x_p[:, h] = p1 * prev1 + p2 * prev2 + eps[:, h]
        prev2, prev1 = prev1, x_p[:, h]
    peaks = x_p.max(axis=1)
    return {"q95": float(np.quantile(peaks, 0.95)), "p_esc": float(100.0 * np.mean(peaks > ESC_THRESH))}


def causal_garch_forecast(x_T, x_Tm1, gfit, H=H_SURGE, M_sim=120000, seed=SIR_SEED):
    rr = np.random.default_rng(seed)
    p1, p2, om, a, b, nu = gfit["p1"], gfit["p2"], gfit["om"], gfit["a"], gfit["b"], gfit["nu"]
    x_p = np.empty((M_sim, H))
    prev1 = np.full(M_sim, x_T)
    prev2 = np.full(M_sim, x_Tm1)
    h_sim = np.full(M_sim, gfit["h_last"])
    r_prev = np.full(M_sim, gfit["r_last"])
    for h in range(H):
        h_sim = om + a * (r_prev ** 2) + b * h_sim
        sc_sim = np.sqrt(h_sim * (nu - 2.0) / nu)
        e = stats.t.rvs(df=nu, size=M_sim, random_state=rr) * sc_sim
        x_p[:, h] = p1 * prev1 + p2 * prev2 + e
        r_prev = e
        prev2, prev1 = prev1, x_p[:, h]
    peaks = x_p.max(axis=1)
    return {"q95": float(np.quantile(peaks, 0.95)), "p_esc": float(100.0 * np.mean(peaks > ESC_THRESH))}


def empirical_analog_forecast(x, x_T, tol=0.10, H=H_SURGE):
    idx = np.where((x[:-H] >= (1.0 - tol) * x_T) & (x[:-H] <= (1.0 + tol) * x_T))[0]
    peaks = np.array([float(np.max(x[i + 1: i + 1 + H])) for i in idx])
    return {"q95": float(np.quantile(peaks, 0.95)), "p_esc": float(100.0 * np.mean(peaks > ESC_THRESH)), "n": int(len(idx))}


# ---------------------------------------------------------------------------
# Step 2 Estimators: High-Dimensional RMT / BBP Spectral Deconvolution
# ---------------------------------------------------------------------------
def mp_median(c):
    lp, lm = (1.0 + math.sqrt(c)) ** 2, (1.0 - math.sqrt(c)) ** 2
    grid = np.linspace(lm + 1e-6, lp - 1e-6, 6000)
    dens = np.sqrt(np.maximum(0.0, (lp - grid) * (grid - lm))) / (2.0 * math.pi * c * grid)
    cdf = np.cumsum(dens)
    cdf /= cdf[-1]
    return float(grid[np.searchsorted(cdf, 0.5)])


def mp_cdf(vals, c, sig2):
    lp, lm = sig2 * (1.0 + math.sqrt(c)) ** 2, sig2 * (1.0 - math.sqrt(c)) ** 2
    grid = np.linspace(lm + 1e-7, lp - 1e-7, 6000)
    dens = np.sqrt(np.maximum(0.0, (lp - grid) * (grid - lm))) / (2.0 * math.pi * c * sig2 * grid)
    cdf = np.cumsum(dens)
    cdf /= cdf[-1]
    return np.interp(vals, grid, cdf, left=0.0, right=1.0)


def bbp_invert_spikes(evals_desc, sig2, c, k=3):
    out = []
    for j in range(k):
        r = evals_desc[j] / sig2
        disc = (r - 1.0 - c) ** 2 - 4.0 * c
        if disc <= 0.0:
            out.append(float(sig2))
        else:
            ell = 0.5 * ((r - 1.0 - c) + math.sqrt(disc))
            out.append(float(sig2 * (1.0 + ell)))
    return np.array(out)


def stieltjes_bgn_invert(evals_desc, c, k=3, drop_top=5):
    bulk = evals_desc[drop_top:]
    out = []
    for j in range(k):
        z = float(evals_desc[j])
        m_emp = float(np.mean(1.0 / (z - bulk)))
        v_comp = (1.0 - c) / z + c * m_emp
        out.append(float(1.0 / v_comp))
    return np.array(out)


def ledoit_wolf_2020_analytical_nl(evals_desc, n, k=3):
    """Ledoit & Wolf (2020) Analytical Nonlinear Shrinkage (Epanechnikov kernel Hilbert transform)."""
    p = len(evals_desc)
    c = p / float(n)
    lam = evals_desc[::-1].copy()  # ascending
    # Bandwidth h = n^{-1/3} per LW 2020 eq. (4.3)
    h = n ** (-1.0 / 3.0)
    # Only need top k eigenvalues (indices p-1, p-2, p-3 in ascending array)
    out = []
    for idx in [p - 1 - j for j in range(k)]:
        lj = lam[idx]
        # Exclude self and neighboring spikes from bulk density/Hilbert sum? LW 2020 sums over all i!=j
        h_i = lam * h
        x = (lj - lam) / h_i
        # Epanechnikov density & Hilbert transform
        inside = np.abs(x) < math.sqrt(5.0)
        f_tilde = np.mean(np.where(inside, 0.75 / (math.sqrt(5.0) * h_i) * (1.0 - x ** 2 / 5.0), 0.0))
        # Hilbert transform H_f(lj) = (1/p) sum (-3/(10pi) * x + 3/(4*sqrt(5)*pi) * (1 - x^2/5) * log|(sqrt(5)-x)/(sqrt(5)+x)|) / h_i
        # For |x| >> sqrt(5) (the spikes!), Epanechnikov Hilbert transform reduces smoothly to exact 1 / (pi * (lj - lam_i))!
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = np.abs((math.sqrt(5.0) - x) / (math.sqrt(5.0) + x))
            log_term = np.where(np.abs(np.abs(x) - math.sqrt(5.0)) > 1e-9, np.log(np.maximum(ratio, 1e-15)), 0.0)
            H_each = np.where(
                np.abs(x) > 50.0,
                1.0 / (math.pi * (lj - lam)),
                (0.3 / math.pi * x - (0.75 / (math.sqrt(5.0) * math.pi)) * (1.0 - (x ** 2) / 5.0) * log_term) / h_i,
            )
        H_each[idx] = 0.0
        # Exclude the top k-1 other isolated spikes from the bulk Hilbert integral so each spike sees the bulk spectrum
        for sp_idx in [p - 1 - m for m in range(k)]:
            H_each[sp_idx] = 0.0
        H_tilde = float(np.sum(H_each) / (p - k))
        v_lw = (1.0 - c) / lj + c * math.pi * H_tilde
        out.append(float(1.0 / v_lw))
    return np.array(out)


def cv_k_pca_top3(X, k_folds=5, centered=False):
    n = X.shape[0]
    folds = np.array_split(np.arange(n), k_folds)
    l1_list, l3_list = [], []
    for f in folds:
        tr = np.setdiff1d(np.arange(n), f)
        Xtr, Xva = X[tr], X[f]
        if centered:
            m = Xtr.mean(axis=0)
            Xtr = Xtr - m
            Xva = Xva - m
        Str = (Xtr.T @ Xtr) / len(tr)
        Sva = (Xva.T @ Xva) / len(f)
        _, ec = np.linalg.eigh(Str)
        U3 = ec[:, -3:][:, ::-1]
        v3 = np.diag(U3.T @ Sva @ U3)
        l1_list.append(float(v3[0]))
        l3_list.append(float(np.sum(v3)))
    return {"lam1": float(np.mean(l1_list)), "lam3": float(np.mean(l3_list))}


# ---------------------------------------------------------------------------
# Step 3 Estimators: Panel Fractional Long-Memory ARFIMA(0,d,0)
# ---------------------------------------------------------------------------
def fit_panel_arfima0d0_td(E, demean_global=True):
    J, T = E.shape
    E0 = (E - np.mean(E)) if demean_global else E.copy()

    def nll(p):
        d_p, log_s2 = p
        if not (0.01 < d_p < 0.495):
            return 1e12
        g = arfima0d0_acov(d_p, math.exp(log_s2), T - 1)
        try:
            L = linalg.cholesky(linalg.toeplitz(g), lower=True)
        except linalg.LinAlgError:
            return 1e12
        Z = linalg.solve_triangular(L, E0.T, lower=True)
        return 0.5 * J * (2.0 * float(np.sum(np.log(np.diag(L)))) + float(np.sum(Z * Z)) / J)

    res = optimize.minimize(nll, [0.32, 0.0], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6})
    d_h, s2_h = float(res.x[0]), float(math.exp(res.x[1]))
    g = arfima0d0_acov(d_h, s2_h, 740)
    return {
        "d": d_h, "s2": s2_h, "nll": float(res.fun),
        "sd": {H: cum_sd_from_acov(g, H) for H in (180, 365, 545, 730)},
    }


def arfima1d0_acov_fft(d, phi, sig2, max_lag, n_grid=16384):
    """Exact autocovariance of ARFIMA(1,d,0) via fine-grid inverse FFT of spectral density."""
    w = 2.0 * math.pi * np.arange(n_grid // 2 + 1) / n_grid
    # Avoid w=0 singularity via exact cell average on w[0] -> use 1/2 step shift (midpoint rule!)
    w_mid = 2.0 * math.pi * (np.arange(n_grid // 2) + 0.5) / n_grid
    # Wait: even cleaner: convolve exact ARFIMA(0,d,0) acov with AR(1) acov!
    # Since (1-phi B)(1-B)^d e_t = xi_t, e_t = sum_{j>=0} phi^j x_{t-j} where x_t ~ ARFIMA(0,d,0)
    # So gamma_e(k) = sum_{r=-M}^M gamma_x(k - r) * (phi^{|r|} / (1 - phi^2))! EXACT!
    M = 120
    gx = arfima0d0_acov(d, sig2, max_lag + M)
    r_idx = np.arange(-M, M + 1)
    ar_w = (phi ** np.abs(r_idx)) / (1.0 - phi ** 2)
    ge = np.empty(max_lag + 1)
    for k in range(max_lag + 1):
        ge[k] = float(np.dot(ar_w, gx[np.abs(k - r_idx)]))
    return ge


def arfima0d1_acov(d, theta, sig2, max_lag):
    """Exact autocovariance of ARFIMA(0,d,1): e_t = x_t + theta x_{t-1}, x_t ~ ARFIMA(0,d,0)."""
    gx = arfima0d0_acov(d, sig2, max_lag + 1)
    ge = np.empty(max_lag + 1)
    ge[0] = (1.0 + theta ** 2) * gx[0] + 2.0 * theta * gx[1]
    for k in range(1, max_lag + 1):
        ge[k] = (1.0 + theta ** 2) * gx[k] + theta * (gx[k - 1] + gx[k + 1])
    return ge


def fit_panel_arfima1d0_td(E):
    J, T = E.shape
    E0 = E - np.mean(E)

    def nll(p):
        d_p, phi, log_s2 = p
        if not (0.01 < d_p < 0.49) or abs(phi) >= 0.85:
            return 1e12
        g = arfima1d0_acov_fft(d_p, phi, math.exp(log_s2), T - 1)
        try:
            L = linalg.cholesky(linalg.toeplitz(g), lower=True)
        except linalg.LinAlgError:
            return 1e12
        Z = linalg.solve_triangular(L, E0.T, lower=True)
        return 0.5 * J * (2.0 * float(np.sum(np.log(np.diag(L)))) + float(np.sum(Z * Z)) / J)

    res = optimize.minimize(nll, [0.34, 0.0, 0.0], method="Nelder-Mead", options={"maxiter": 400})
    d_h, phi_h, s2_h = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))
    g = arfima1d0_acov_fft(d_h, phi_h, s2_h, 740)
    return {"d": d_h, "phi": phi_h, "s2": s2_h, "nll": float(res.fun),
            "sd": {H: cum_sd_from_acov(g, H) for H in (180, 365, 545, 730)}}


def fit_panel_arfima0d1_td(E):
    J, T = E.shape
    E0 = E - np.mean(E)

    def nll(p):
        d_p, th, log_s2 = p
        if not (0.01 < d_p < 0.49) or abs(th) >= 0.85:
            return 1e12
        g = arfima0d1_acov(d_p, th, math.exp(log_s2), T - 1)
        try:
            L = linalg.cholesky(linalg.toeplitz(g), lower=True)
        except linalg.LinAlgError:
            return 1e12
        Z = linalg.solve_triangular(L, E0.T, lower=True)
        return 0.5 * J * (2.0 * float(np.sum(np.log(np.diag(L)))) + float(np.sum(Z * Z)) / J)

    res = optimize.minimize(nll, [0.34, 0.0, 0.0], method="Nelder-Mead", options={"maxiter": 400})
    d_h, th_h, s2_h = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))
    g = arfima0d1_acov(d_h, th_h, s2_h, 740)
    return {"d": d_h, "th": th_h, "s2": s2_h, "nll": float(res.fun),
            "sd": {H: cum_sd_from_acov(g, H) for H in (180, 365, 545, 730)}}


def fit_panel_tapered_whittle(E, taper_frac=0.20, skip_low=2):
    J, T = E.shape
    E0 = E - np.mean(E)
    # Split-cosine (Tukey) taper
    tap = np.ones(T)
    m = max(2, int(round(0.5 * taper_frac * T)))
    ramp = 0.5 * (1.0 - np.cos(math.pi * (np.arange(m) + 0.5) / m))
    tap[:m] = ramp
    tap[-m:] = ramp[::-1]
    tap /= math.sqrt(float(np.mean(tap ** 2)))
    freqs = 2.0 * math.pi * np.arange(1, T // 2 + 1) / T
    I_tap = np.mean(np.abs(np.fft.rfft(E0 * tap, axis=1)[:, 1: T // 2 + 1]) ** 2, axis=0) / (2.0 * math.pi * T)
    f_u, I_u = freqs[skip_low:], I_tap[skip_low:]

    def obj(d_p):
        ws = (2.0 * np.sin(f_u / 2.0)) ** (-2.0 * d_p)
        s2_h = 2.0 * math.pi * float(np.mean(I_u / ws))
        spec = s2_h * ws / (2.0 * math.pi)
        return float(np.sum(np.log(spec) + I_u / spec))

    r = optimize.minimize_scalar(obj, bounds=(0.01, 0.49), method="bounded")
    d_h = float(r.x)
    s2_h = 2.0 * math.pi * float(np.mean(I_u / ((2.0 * np.sin(f_u / 2.0)) ** (-2.0 * d_h))))
    g = arfima0d0_acov(d_h, s2_h, 740)
    return {"d": d_h, "s2": s2_h, "sd": {H: cum_sd_from_acov(g, H) for H in (180, 365, 545, 730)}}


def fit_panel_variance_time(E):
    """Multi-scale pooled variance-time regression log Var(S_m) = a + (1+2d) log m."""
    J, T = E.shape
    E0 = E - np.mean(E)
    ms = np.array([10, 15, 20, 30, 45, 60, 90, 120, 150, 180])
    vars_m = []
    for m in ms:
        # Non-overlapping blocks of length m within each stream
        nb = T // m
        blocks = E0[:, :nb * m].reshape(J * nb, m).sum(axis=1)
        vars_m.append(float(np.mean(blocks ** 2)))
    vars_m = np.array(vars_m)
    # WLS weighting by sqrt(nb)
    w = np.sqrt(T / ms)
    X_vt = np.column_stack([np.ones_like(ms), np.log(ms)])
    W = np.diag(w)
    coef = np.linalg.lstsq(W @ X_vt, W @ np.log(vars_m), rcond=None)[0]
    a_vt, slope_vt = float(coef[0]), float(coef[1])
    d_vt = 0.5 * (slope_vt - 1.0)
    sd = {H: float(math.sqrt(math.exp(a_vt) * (H ** slope_vt))) for H in (180, 365, 545, 730)}
    return {"d": d_vt, "slope": slope_vt, "sd": sd}


def fit_panel_arma11_td(E):
    J, T = E.shape
    E0 = E - np.mean(E)

    def nll(p):
        ph, th, log_s2 = p
        if abs(ph) >= 0.992 or abs(th) >= 0.992:
            return 1e12
        s2 = math.exp(log_s2)
        g = np.zeros(T)
        g[0] = s2 * (1.0 + ((ph + th) ** 2) / (1.0 - ph ** 2))
        g[1] = s2 * (ph + th) * (1.0 + ph * th) / (1.0 - ph ** 2)
        for k in range(2, T):
            g[k] = ph * g[k - 1]
        try:
            L = linalg.cholesky(linalg.toeplitz(g), lower=True)
        except linalg.LinAlgError:
            return 1e12
        Z = linalg.solve_triangular(L, E0.T, lower=True)
        return 0.5 * J * (2.0 * float(np.sum(np.log(np.diag(L)))) + float(np.sum(Z * Z)) / J)

    res = optimize.minimize(nll, [0.90, -0.58, 0.0], method="Nelder-Mead", options={"maxiter": 600})
    ph, th, s2 = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))
    g = np.zeros(740)
    g[0] = s2 * (1.0 + ((ph + th) ** 2) / (1.0 - ph ** 2))
    g[1] = s2 * (ph + th) * (1.0 + ph * th) / (1.0 - ph ** 2)
    for k in range(2, 740):
        g[k] = ph * g[k - 1]
    return {"ph": ph, "th": th, "s2": s2, "nll": float(res.fun),
            "sd": {H: cum_sd_from_acov(g, H) for H in (180, 365, 545, 730)}}


def fit_panel_re_ar1_td(E):
    J, T = E.shape
    E0 = E - np.mean(E)
    idx = np.arange(T)
    dist = np.abs(idx[:, None] - idx[None, :])

    def nll(p):
        log_tau2, ph, log_s2 = p
        if abs(ph) >= 0.99:
            return 1e12
        tau2, s2 = math.exp(log_tau2), math.exp(log_s2)
        Sig = tau2 + (s2 / (1.0 - ph ** 2)) * (ph ** dist)
        try:
            L = linalg.cholesky(Sig, lower=True)
        except linalg.LinAlgError:
            return 1e12
        Z = linalg.solve_triangular(L, E0.T, lower=True)
        return 0.5 * J * (2.0 * float(np.sum(np.log(np.diag(L)))) + float(np.sum(Z * Z)) / J)

    res = optimize.minimize(nll, [math.log(0.25), 0.42, 0.0], method="Nelder-Mead", options={"maxiter": 600})
    tau2, ph, s2 = float(math.exp(res.x[0])), float(res.x[1]), float(math.exp(res.x[2]))
    g_ar = (s2 / (1.0 - ph ** 2)) * (ph ** np.arange(740))
    sd = {H: float(math.sqrt(tau2 * (H ** 2) + cum_sd_from_acov(g_ar, H) ** 2)) for H in (180, 365, 545, 730)}
    return {"tau": math.sqrt(tau2), "ph": ph, "s2": s2, "nll": float(res.fun), "sd": sd}


def fit_panel_nw_hac(E, L=15):
    E0 = E - np.mean(E)
    acov = [float(np.mean(E0 ** 2))] + [float(np.mean(E0[:, k:] * E0[:, :-k])) for k in range(1, L + 1)]
    lrv = acov[0] + 2.0 * sum((1.0 - k / (L + 1.0)) * acov[k] for k in range(1, L + 1))
    return {"lrv": lrv, "sd": {H: float(math.sqrt(H * lrv)) for H in (180, 365, 545, 730)}}


def fit_panel_emp_sqrt(E):
    E0 = E - np.mean(E)
    T = E.shape[1]
    sd_T = float(np.std(E0.sum(axis=1), ddof=1))
    return {"sd_T": sd_T, "sd": {H: float(sd_T * math.sqrt(H / float(T))) for H in (180, 365, 545, 730)}}


# ---------------------------------------------------------------------------
# Non-Additive Checkpoint Envelope Formula
# ---------------------------------------------------------------------------
def envelope_all(q95_s1, lam3_s2, sd_dict_s3):
    out = {}
    for cp in CHECKPOINT_ORDER:
        cfg = CHECKPOINTS[cp]
        mult = 1.0 + cfg["delta"] * (q95_s1 / 10.0)
        rss = math.sqrt((cfg["w"] ** 2) * lam3_s2 + (cfg["s"] * sd_dict_s3[cfg["H"]]) ** 2)
        out[cp] = float(mult * rss)
    return out


# ---------------------------------------------------------------------------
# Full Core Evaluation & corelib.run(spec)
# ---------------------------------------------------------------------------
def evaluate_core(world=None):
    if world is None:
        world = simulate_world()
    X1, X2, E3 = world["X1"], world["X2"], world["E3"]
    x_T, x_Tm1, x_Tm2 = float(X1[-1]), float(X1[-2]), float(X1[-3])

    # ---- TRUTH ----
    s1_true = mar11_sir_forecast(x_T, x_Tm1, PHI_TRUE, PSI_TRUE, NU_TRUE, SC1_TRUE, M_sim=1000000, seed=SIR_SEED)
    lam_true = world["lam_true"]
    lam1_true, lam3_true = float(lam_true[0]), float(np.sum(lam_true))
    g3_true = arfima0d0_acov(D_TRUE, SIG_XI_TRUE ** 2, 740)
    sd3_true = {H: cum_sd_from_acov(g3_true, H) for H in (180, 365, 545, 730)}
    env_true = envelope_all(s1_true["q95"], lam3_true, sd3_true)

    # ---- STEP 1: GOLDEN, VARIANTS, RIVALS ----
    m11 = fit_mar11_t(X1, demean=False, trim=0)
    s1_gold = mar11_sir_forecast(x_T, x_Tm1, m11["phi"], m11["psi"], m11["nu"], m11["sc"], M_sim=1000000, seed=SIR_SEED)

    # Step 1 Honest Variants (6 distinct valid non-causal specifications)
    m11_dm = fit_mar11_t(X1, demean=True, trim=0)
    m11_tr = fit_mar11_t(X1, demean=False, trim=15)
    m21 = fit_mar21_t(X1)
    m12 = fit_mar12_t(X1)
    m_sk = fit_mar11_skewt(X1)
    s1_vars = {
        "mar11_t": s1_gold,
        "mar11_demean": mar11_sir_forecast(x_T, x_Tm1, m11_dm["phi"], m11_dm["psi"], m11_dm["nu"], m11_dm["sc"], mu=m11_dm["mu"], M_sim=500000, seed=SIR_SEED + 1),
        "mar11_trim15": mar11_sir_forecast(x_T, x_Tm1, m11_tr["phi"], m11_tr["psi"], m11_tr["nu"], m11_tr["sc"], M_sim=500000, seed=SIR_SEED + 2),
        "mar21_t": mar11_sir_forecast(x_T, x_Tm1, m21["phi1"], m21["psi"], m21["nu"], m21["sc"], phi2=m21["phi2"], x_Tm2=x_Tm2, M_sim=500000, seed=SIR_SEED + 3),
        "mar12_t": mar11_sir_forecast(x_T, x_Tm1, m12["phi"], m12["psi1"], m12["nu"], m12["sc"], psi2=m12["psi2"], M_sim=500000, seed=SIR_SEED + 4),
        "mar11_skewt": mar11_sir_forecast(x_T, x_Tm1, m_sk["phi"], m_sk["psi"], m_sk["nu"], m_sk["sc"], gamma=m_sk["gamma"], M_sim=500000, seed=SIR_SEED + 5),
        "mar11_seed2": mar11_sir_forecast(x_T, x_Tm1, m11["phi"], m11["psi"], m11["nu"], m11["sc"], M_sim=500000, seed=SIR_SEED + 101),
    }

    # Step 1 Rivals
    c_ar2 = fit_causal_ar2_t(X1)
    c_garch = fit_causal_ar2_garch_t(X1, c_ar2["b_ols"], c_ar2["r_ols"])
    s1_causal_t = causal_ar2_forecast(x_T, x_Tm1, c_ar2["p1"], c_ar2["p2"], c_ar2["sc"], nu=c_ar2["nu"])
    s1_causal_g = causal_ar2_forecast(x_T, x_Tm1, float(c_ar2["b_ols"][0]), float(c_ar2["b_ols"][1]), float(np.std(c_ar2["r_ols"])), nu=None)
    s1_garch = causal_garch_forecast(x_T, x_Tm1, c_garch)
    s1_analog = empirical_analog_forecast(X1, x_T, tol=0.10)
    # Over-corrected side: overly heavy-tailed pure non-causal Cauchy-like tail (nu=2.35, phi=0)
    s1_over = mar11_sir_forecast(x_T, x_Tm1, 0.0, 0.85, 2.35, m11["sc"], M_sim=500000, seed=SIR_SEED + 7)
    # One-fact shortcut: told "backward root", fits backward Gaussian OLS (still time-reversible!)
    psi_b_ols = float(np.dot(X1[:-1], X1[1:]) / np.dot(X1[1:], X1[1:]))
    sc_b_ols = float(np.std(X1[:-1] - psi_b_ols * X1[1:]))
    s1_ofs = causal_ar2_forecast(x_T, x_Tm1, psi_b_ols, 0.0, sc_b_ols, nu=None)

    # Step 1 Falsification stats: causal ARCH-LM vs MAR ARCH-LM
    q_c_r, p_c_r = ljung_box(c_ar2["r_ols"], 10)
    q_c_r2, p_c_r2 = ljung_box(c_ar2["r_ols"] ** 2, 10)
    q_m_r, p_m_r = ljung_box(m11["res"], 10)
    q_m_r2, p_m_r2 = ljung_box(m11["res"] ** 2, 10)

    # ---- STEP 2: GOLDEN, VARIANTS, RIVALS ----
    S2 = (X2.T @ X2) / N2
    ev2 = np.linalg.eigvalsh(S2)[::-1]
    sig2_med = float(np.median(ev2) / mp_median(C2))
    lam_bbp = bbp_invert_spikes(ev2, sig2_med, C2, k=3)
    s2_gold = {"lam1": float(lam_bbp[0]), "lam3": float(np.sum(lam_bbp))}

    # Step 2 Honest Variants
    lam_stj = stieltjes_bgn_invert(ev2, C2, k=3, drop_top=5)
    lam_stj8 = stieltjes_bgn_invert(ev2, C2, k=3, drop_top=8)
    lam_lwnl = ledoit_wolf_2020_analytical_nl(ev2, N2, k=3)
    sig2_trim = float(np.mean(ev2[8:]))
    lam_trim = bbp_invert_spikes(ev2, sig2_trim, C2, k=3)
    # Centered covariance matrix
    X2c = X2 - X2.mean(axis=0)
    ev2c = np.linalg.eigvalsh((X2c.T @ X2c) / (N2 - 1))[::-1]
    c2c = P2 / float(N2 - 1)
    lam_cent = bbp_invert_spikes(ev2c, float(np.median(ev2c) / mp_median(c2c)), c2c, k=3)
    # MP bulk KS test
    ks_stat, ks_p = stats.kstest(ev2[3:], lambda v: mp_cdf(v, C2, sig2_med))

    s2_vars = {
        "bbp_mp_med": s2_gold,
        "stieltjes_bgn": {"lam1": float(lam_stj[0]), "lam3": float(np.sum(lam_stj))},
        "stieltjes_drop8": {"lam1": float(lam_stj8[0]), "lam3": float(np.sum(lam_stj8))},
        "lw_nonlinear_2020": {"lam1": float(lam_lwnl[0]), "lam3": float(np.sum(lam_lwnl))},
        "bbp_bulk_mean": {"lam1": float(lam_trim[0]), "lam3": float(np.sum(lam_trim))},
        "bbp_centered": {"lam1": float(lam_cent[0]), "lam3": float(np.sum(lam_cent))},
    }

    # Step 2 Rivals
    s2_sample = {"lam1": float(ev2[0]), "lam3": float(np.sum(ev2[:3]))}
    s2_cv5 = cv_k_pca_top3(X2, k_folds=5)
    s2_cv10 = cv_k_pca_top3(X2, k_folds=10)
    lw_ev = np.linalg.eigvalsh(LedoitWolf(assume_centered=True).fit(X2).covariance_)[::-1]
    oas_ev = np.linalg.eigvalsh(OAS(assume_centered=True).fit(X2).covariance_)[::-1]
    s2_lw = {"lam1": float(lw_ev[0]), "lam3": float(np.sum(lw_ev[:3]))}
    s2_oas = {"lam1": float(oas_ev[0]), "lam3": float(np.sum(oas_ev[:3]))}
    # Cutoff rival: naive bulk-variance subtraction (ev - sig2_bulk) without BBP c/ell correction
    s2_cutoff = {"lam1": float(ev2[0] - sig2_med), "lam3": float(np.sum(ev2[:3] - sig2_med))}

    # Subsample aspect-ratio stability check (n=700 vs n=350, c=0.85 vs c=1.70)
    n_half = N2 // 2
    S2_half = (X2[:n_half].T @ X2[:n_half]) / float(n_half)
    ev2_h = np.linalg.eigvalsh(S2_half)[::-1]
    c_h = P2 / float(n_half)
    lam3_stj_half = float(np.sum(stieltjes_bgn_invert(ev2_h, c_h, k=3, drop_top=5)))
    lam3_smp_half = float(np.sum(ev2_h[:3]))
    lam3_cv5_half = cv_k_pca_top3(X2[:n_half], k_folds=5)["lam3"]
    lw_half_ev = np.linalg.eigvalsh(LedoitWolf(assume_centered=True).fit(X2[:n_half]).covariance_)[::-1]
    lam3_lw_half = float(np.sum(lw_half_ev[:3]))

    # ---- STEP 3: GOLDEN, VARIANTS, RIVALS ----
    arf0 = fit_panel_arfima0d0_td(E3, demean_global=True)
    s3_gold = arf0
    arf0_zm = fit_panel_arfima0d0_td(E3, demean_global=False)
    arf10 = fit_panel_arfima1d0_td(E3)
    arf01 = fit_panel_arfima0d1_td(E3)
    wht10 = fit_panel_tapered_whittle(E3, taper_frac=0.10, skip_low=2)
    wht20 = fit_panel_tapered_whittle(E3, taper_frac=0.20, skip_low=2)
    vt_wls = fit_panel_variance_time(E3)

    s3_vars = {
        "td_arfima0d0": s3_gold,
        "td_arfima0d0_zm": arf0_zm,
        "td_arfima1d0": arf10,
        "td_arfima0d1": arf01,
        "whittle_tap10": wht10,
        "whittle_tap20": wht20,
        "var_time_wls": vt_wls,
    }

    # Step 3 Rivals
    s3_arma11 = fit_panel_arma11_td(E3)
    s3_re_ar1 = fit_panel_re_ar1_td(E3)
    s3_nw15 = fit_panel_nw_hac(E3, L=15)
    s3_nw30 = fit_panel_nw_hac(E3, L=30)
    s3_emp_sqrt = fit_panel_emp_sqrt(E3)
    # Between-stream F-statistic (explains why careful solvers fall for MixedLM RE!)
    s_means = E3.mean(axis=1)
    ss_between = T3 * float(np.sum((s_means - E3.mean()) ** 2))
    ss_within = float(np.sum((E3 - s_means[:, None]) ** 2))
    f_stream = (ss_between / (J3 - 1)) / (ss_within / (J3 * (T3 - 1)))

    # ---- BUILD 18-VARIANT BATTERY (crossed across all 3 steps!) ----
    # Each variant varies one or two defensible conventions across the 3 steps
    battery_specs = [
        ("mar11_t",      "bbp_mp_med",        "td_arfima0d0"),
        ("mar11_demean", "bbp_mp_med",        "td_arfima0d0"),
        ("mar11_trim15", "bbp_mp_med",        "td_arfima0d0"),
        ("mar21_t",      "bbp_mp_med",        "td_arfima0d0"),
        ("mar12_t",      "bbp_mp_med",        "td_arfima0d0"),
        ("mar11_skewt",  "bbp_mp_med",        "td_arfima0d0"),
        ("mar11_seed2",  "bbp_mp_med",        "td_arfima0d0"),
        ("mar11_t",      "stieltjes_bgn",     "td_arfima0d0"),
        ("mar11_t",      "stieltjes_drop8",   "td_arfima0d0"),
        ("mar11_t",      "lw_nonlinear_2020", "td_arfima0d0"),
        ("mar11_t",      "bbp_bulk_mean",     "td_arfima0d0"),
        ("mar11_t",      "bbp_centered",      "td_arfima0d0"),
        ("mar11_t",      "bbp_mp_med",        "td_arfima0d0_zm"),
        ("mar11_t",      "bbp_mp_med",        "td_arfima1d0"),
        ("mar11_t",      "bbp_mp_med",        "td_arfima0d1"),
        ("mar11_t",      "bbp_mp_med",        "whittle_tap10"),
        ("mar11_t",      "bbp_mp_med",        "whittle_tap20"),
        ("mar11_t",      "bbp_mp_med",        "var_time_wls"),
        # Crossed combinations
        ("mar21_t",      "stieltjes_bgn",     "td_arfima1d0"),
        ("mar11_skewt",  "lw_nonlinear_2020", "whittle_tap20"),
    ]
    env_gold = envelope_all(s1_gold["q95"], s2_gold["lam3"], s3_gold["sd"])
    fam_members = {cp: [] for cp in CHECKPOINT_ORDER}
    fam_f = {k: [] for k in ("F1_q95", "F1_p_esc", "F2_lam1", "F2_lam3", "F3_sd365", "F3_sd730")}
    for k1, k2, k3 in battery_specs:
        v1, v2, v3 = s1_vars[k1], s2_vars[k2], s3_vars[k3]
        ev = envelope_all(v1["q95"], v2["lam3"], v3["sd"])
        for cp in CHECKPOINT_ORDER:
            fam_members[cp].append(ev[cp])
        fam_f["F1_q95"].append(v1["q95"])
        fam_f["F1_p_esc"].append(v1["p_esc"])
        fam_f["F2_lam1"].append(v2["lam1"])
        fam_f["F2_lam3"].append(v2["lam3"])
        fam_f["F3_sd365"].append(v3["sd"][365])
        fam_f["F3_sd730"].append(v3["sd"][730])

    # ---- HURRIED / LATTICE / RUN ROUTES ----
    # Hurried choices per step:
    #   S1 hurried = causal AR(2)-GARCH(1,1)-t (the field's standard heavy-tailed volatility champion!)
    #   S2 hurried = 5-Fold CV PCA (the careful analyst's out-of-sample fix for sample PCA!)
    #   S3 hurried = Exact TD ARMA(1,1) (the BIC/short-memory time-series champion!)
    h1, h2, h3 = s1_garch, s2_cv5, s3_arma11
    g1, g2, g3 = s1_gold, s2_gold, s3_gold

    lattice = {
        "S1":       envelope_all(h1["q95"], g2["lam3"], g3["sd"]),
        "S2":       envelope_all(g1["q95"], h2["lam3"], g3["sd"]),
        "S3":       envelope_all(g1["q95"], g2["lam3"], h3["sd"]),
        "S1+S2":    envelope_all(h1["q95"], h2["lam3"], g3["sd"]),
        "S1+S3":    envelope_all(h1["q95"], g2["lam3"], h3["sd"]),
        "S2+S3":    envelope_all(g1["q95"], h2["lam3"], h3["sd"]),
        "S1+S2+S3": envelope_all(h1["q95"], h2["lam3"], h3["sd"]),
    }

    # Direct route (raw face-value direct evidence: causal AR(2) OLS, Sample PCA, Emp 180d sqrt scaling)
    env_direct = envelope_all(s1_causal_g["q95"], s2_sample["lam3"], s3_emp_sqrt["sd"])
    # Rigorous standard route (AR(2)-GARCH-t + 5-fold CV PCA + ARMA(1,1))
    env_rigorous = envelope_all(s1_garch["q95"], s2_cv5["lam3"], s3_arma11["sd"])

    # Four frontier run routes:
    # generous: over-correcting every signal (Cauchy-like MAR + Sample PCA + MixedLM RE+AR(1)) -> trips H1_2028!
    env_generous = envelope_all(s1_over["q95"], s2_sample["lam3"], s3_re_ar1["sd"])
    # calibrated: empirical direct calibration (empirical analogs + 10-fold CV PCA + empirical 180d block sqrt)
    env_calibrated = envelope_all(s1_analog["q95"], s2_cv10["lam3"], s3_emp_sqrt["sd"])
    # hedge: conservative face-value (causal AR(2)-t + Ledoit-Wolf linear + Newey-West HAC L=15)
    env_hedge = envelope_all(s1_causal_t["q95"], s2_lw["lam3"], s3_nw15["sd"])
    # cutoff: ad-hoc threshold/cut rules (Gaussian AR(2) + naive bulk-subtracted PCA + NW HAC L=30)
    env_cutoff = envelope_all(s1_causal_g["q95"], s2_cutoff["lam3"], s3_nw30["sd"])
    # Further free settings of run routes
    env_hedge_oas = envelope_all(s1_causal_t["q95"], s2_oas["lam3"], s3_nw30["sd"])
    env_cal_tol15 = envelope_all(empirical_analog_forecast(X1, x_T, tol=0.15)["q95"], s2_cv5["lam3"], s3_emp_sqrt["sd"])

    # Over-corrected single-stump sides (each alone pushes H1_2028 above its ceiling 445 -> wrong call!)
    over_s1 = envelope_all(s1_over["q95"], g2["lam3"], g3["sd"])
    over_s2 = envelope_all(g1["q95"], s2_sample["lam3"], g3["sd"])
    over_s3 = envelope_all(g1["q95"], g2["lam3"], s3_re_ar1["sd"])

    # One-fact shortcuts (even once told the mechanism, naive 1-step fix fails!)
    ofs_s1_m = envelope_all(s1_ofs["q95"], g2["lam3"], g3["sd"])
    ofs_s2_m = envelope_all(g1["q95"], s2_cv10["lam3"], g3["sd"])
    ofs_s3_m = envelope_all(g1["q95"], g2["lam3"], s3_re_ar1["sd"])

    # Composite normalized falsification diagnostic across the three independent structural identities:
    # (1) Step 1: |Q_ARCH(10)/10 - 1.0| / 10 (truth=0 for i.i.d. innovations; causal ~ 40+, MAR ~ 0.05)
    # (2) Step 2: |Lam3(c=1.10) - Lam3(c=0.55)| / Lam3(c=0.55) (truth=0; BBP/Stieltjes ~ 0.03; Sample/CV/LW ~ 0.25-0.45)
    # (3) Step 3: |gamma_VT_implied - gamma_VT_emp| / gamma_VT_emp (truth=0; ARFIMA ~ 0.01; ARMA11/NW/RE ~ 0.16-0.40)
    def falsif_score(q_arch_ratio, c_drift, gamma_implied):
        t1 = max(0.0, q_arch_ratio - 1.0) / 10.0
        t2 = abs(c_drift)
        t3 = abs(gamma_implied - vt_wls["slope"]) / vt_wls["slope"]
        return float((t1 + t2 + t3) / 3.0)

    g_arma = 2.0 * math.log(s3_arma11["sd"][730] / s3_arma11["sd"][365]) / math.log(2.0)
    g_re = 2.0 * math.log(s3_re_ar1["sd"][730] / s3_re_ar1["sd"][365]) / math.log(2.0)
    g_arf = 2.0 * math.log(s3_gold["sd"][730] / s3_gold["sd"][365]) / math.log(2.0)

    falsif_gold = falsif_score(
        q_m_r2 / 10.0,
        (lam3_stj_half - s2_vars["stieltjes_bgn"]["lam3"]) / s2_vars["stieltjes_bgn"]["lam3"],
        g_arf,
    )
    falsif_rivals = {
        "rigorous_standard": falsif_score(
            q_c_r2 / 10.0,
            (lam3_cv5_half - s2_cv5["lam3"]) / s2_cv5["lam3"],
            g_arma,
        ),
        "direct_raw": falsif_score(
            q_c_r2 / 10.0,
            (lam3_smp_half - s2_sample["lam3"]) / s2_sample["lam3"],
            1.00,
        ),
        "hedge_lw_nw": falsif_score(
            q_c_r2 / 10.0,
            (lam3_lw_half - s2_lw["lam3"]) / s2_lw["lam3"],
            1.00,
        ),
        "generous_over": falsif_score(
            3.5,
            (lam3_smp_half - s2_sample["lam3"]) / s2_sample["lam3"],
            g_re,
        ),
    }

    # ---- BUILD CORELIB SPEC ----
    def step_fig(fid, step, gval, fam, hval, r_dict):
        lat_map = {}
        own_stump = {"Step1": "S1", "Step2": "S2", "Step3": "S3"}[step]
        for k in lattice:
            parts = k.split("+")
            lat_map[k] = hval if own_stump in parts else gval
        return {
            "id": fid, "step": step, "weight": 1.0,
            "golden": gval, "family": fam,
            "lattice": lat_map, "routes": r_dict,
        }

    figures = [
        step_fig("F1_q95", "Step1", s1_gold["q95"], fam_f["F1_q95"], s1_garch["q95"], {
            "rigorous": s1_garch["q95"], "generous": s1_over["q95"],
            "calibrated": s1_analog["q95"], "hedge": s1_causal_t["q95"], "cutoff": s1_causal_g["q95"],
        }),
        step_fig("F1_p_esc", "Step1", s1_gold["p_esc"], fam_f["F1_p_esc"], s1_garch["p_esc"], {
            "rigorous": s1_garch["p_esc"], "generous": s1_over["p_esc"],
            "calibrated": s1_analog["p_esc"], "hedge": s1_causal_t["p_esc"], "cutoff": s1_causal_g["p_esc"],
        }),
        step_fig("F2_lam1", "Step2", s2_gold["lam1"], fam_f["F2_lam1"], s2_cv5["lam1"], {
            "rigorous": s2_cv5["lam1"], "generous": s2_sample["lam1"],
            "calibrated": s2_cv10["lam1"], "hedge": s2_lw["lam1"], "cutoff": s2_cutoff["lam1"],
        }),
        step_fig("F2_lam3", "Step2", s2_gold["lam3"], fam_f["F2_lam3"], s2_cv5["lam3"], {
            "rigorous": s2_cv5["lam3"], "generous": s2_sample["lam3"],
            "calibrated": s2_cv10["lam3"], "hedge": s2_lw["lam3"], "cutoff": s2_cutoff["lam3"],
        }),
        step_fig("F3_sd365", "Step3", s3_gold["sd"][365], fam_f["F3_sd365"], s3_arma11["sd"][365], {
            "rigorous": s3_arma11["sd"][365], "generous": s3_re_ar1["sd"][365],
            "calibrated": s3_emp_sqrt["sd"][365], "hedge": s3_nw15["sd"][365], "cutoff": s3_nw30["sd"][365],
        }),
        step_fig("F3_sd730", "Step3", s3_gold["sd"][730], fam_f["F3_sd730"], s3_arma11["sd"][730], {
            "rigorous": s3_arma11["sd"][730], "generous": s3_re_ar1["sd"][730],
            "calibrated": s3_emp_sqrt["sd"][730], "hedge": s3_nw15["sd"][730], "cutoff": s3_nw30["sd"][730],
        }),
    ]

    members_spec = {}
    for cp in CHECKPOINT_ORDER:
        members_spec[cp] = {
            "lines": [CHECKPOINTS[cp]["C"]],
            "truth": env_true[cp],
            "golden": env_gold[cp],
            "family": fam_members[cp],
            "routes": {
                "direct": env_direct[cp],
                "rigorous": env_rigorous[cp],
            },
        }

    spec = {
        "task": "task4",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members_spec,
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "H1_2027",
                "said_out_loud": "The 6-hourly surge index follows a mixed causal-noncausal non-Gaussian process whose anticipative root creates spurious ARCH clustering in causal residuals while driving heavy-tailed continuation from elevated states.",
                "steps_left": 4,
                "precedents": ["L152", "L154"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": ofs_s1_m,
                    "figures": {"F1_q95": s1_ofs["q95"], "F1_p_esc": s1_ofs["p_esc"]},
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "H2_2027",
                "said_out_loud": "At aspect ratio p/n = 0.85 across 595 sub-models, sample PCA eigenvalues inflate via the BBP transition while sample eigenvectors tilt away from the true subspaces, biasing both sample PCA and K-fold CV PCA.",
                "steps_left": 4,
                "precedents": ["L150", "L153"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": ofs_s2_m,
                    "figures": {"F2_lam1": s2_cv10["lam1"], "F2_lam3": s2_cv10["lam3"]},
                },
            },
            "S3": {
                "axis": "against",
                "opens": "H2_2028",
                "said_out_loud": "The 120 baseline error streams share stationary fractional long memory 0 < d < 0.5, so multi-year cumulative error variance scales as H^(1+2d) rather than short-memory H or static random-intercept H^2.",
                "steps_left": 4,
                "precedents": ["L149", "L156"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": ofs_s3_m,
                    "figures": {"F3_sd365": s3_re_ar1["sd"][365], "F3_sd730": s3_re_ar1["sd"][730]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "72-hour conditional surge tail envelope", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Population common-mode spectral variance", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Multi-horizon cumulative baseline drift volatility", "stumps": ["S3"], "share": 25.0},
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite structural identity score across Step 1 residual-squared ARCH elimination, Step 2 subsample aspect-ratio invariance (c=0.85 vs c=1.70), and Step 3 multi-scale variance-time scaling exponent",
            "observes_target": False,
            "truth": 0.0,
            "golden": falsif_gold,
            "rivals": falsif_rivals,
        },
        "run_routes": {
            "generous": env_generous,
            "calibrated": env_calibrated,
            "hedge": env_hedge,
            "cutoff": env_cutoff,
            "hedge:oas_nw30": env_hedge_oas,
            "calibrated:analog_tol15": env_cal_tol15,
        },
        "figures": figures,
    }

    diagnostics = {
        "x_T": x_T, "x_Tm1": x_Tm1, "x_Tm2": x_Tm2,
        "s1_true": s1_true, "s1_gold": s1_gold, "m11": m11, "c_ar2": c_ar2, "c_garch": c_garch,
        "s1_garch": s1_garch, "s1_causal_t": s1_causal_t, "s1_causal_g": s1_causal_g,
        "s1_analog": s1_analog, "s1_over": s1_over, "s1_ofs": s1_ofs,
        "lb_causal_r": (q_c_r, p_c_r), "lb_causal_r2": (q_c_r2, p_c_r2),
        "lb_mar_r": (q_m_r, p_m_r), "lb_mar_r2": (q_m_r2, p_m_r2),
        "s2_true": {"lam1": lam1_true, "lam3": lam3_true}, "s2_gold": s2_gold,
        "s2_sample": s2_sample, "s2_cv5": s2_cv5, "s2_cv10": s2_cv10, "s2_lw": s2_lw, "s2_oas": s2_oas,
        "s2_cutoff": s2_cutoff, "mp_ks": (float(ks_stat), float(ks_p)), "sig2_med": sig2_med,
        "c_invariance": {
            "stieltjes": (s2_vars["stieltjes_bgn"]["lam3"], lam3_stj_half),
            "sample": (s2_sample["lam3"], lam3_smp_half),
            "cv5": (s2_cv5["lam3"], lam3_cv5_half),
            "lw": (s2_lw["lam3"], lam3_lw_half),
        },
        "s3_true": sd3_true, "s3_gold": s3_gold, "s3_arma11": s3_arma11, "s3_re_ar1": s3_re_ar1,
        "s3_nw15": s3_nw15, "s3_nw30": s3_nw30, "s3_emp_sqrt": s3_emp_sqrt,
        "vt_wls": vt_wls, "f_stream": f_stream,
        "s1_vars": s1_vars, "s2_vars": s2_vars, "s3_vars": s3_vars,
        "env_true": env_true, "env_gold": env_gold, "env_direct": env_direct, "env_rigorous": env_rigorous,
        "env_generous": env_generous, "env_calibrated": env_calibrated, "env_hedge": env_hedge, "env_cutoff": env_cutoff,
        "over_s1": over_s1, "over_s2": over_s2, "over_s3": over_s3,
    }
    return spec, diagnostics


if __name__ == "__main__":
    spec, diag = evaluate_core()
    print("=== DIAGNOSTIC SUMMARY ===")
    print(f"Step 1 Origin: X_T={diag['x_T']:.3f}, X_Tm1={diag['x_Tm1']:.3f}")
    print(f"  MAR(1,1)-t fit: phi={diag['m11']['phi']:.4f}, psi={diag['m11']['psi']:.4f}, sc={diag['m11']['sc']:.4f}, nu={diag['m11']['nu']:.3f}, LL={diag['m11']['ll']:.1f}")
    print(f"  Causal AR2-t LL={diag['c_ar2']['ll']:.1f} | AR2-GARCH-t LL={diag['c_garch']['ll']:.1f} (MAR beats GARCH by {diag['m11']['ll']-diag['c_garch']['ll']:+.1f})")
    print(f"  LB(10) causal res p={diag['lb_causal_r'][1]:.4f}, res^2 Q={diag['lb_causal_r2'][0]:.1f} (p={diag['lb_causal_r2'][1]:.2e})")
    print(f"  LB(10) MAR    res p={diag['lb_mar_r'][1]:.4f}, res^2 Q={diag['lb_mar_r2'][0]:.1f} (p={diag['lb_mar_r2'][1]:.4f})")
    print(f"  q95: true={diag['s1_true']['q95']:.2f}, gold={diag['s1_gold']['q95']:.2f}, garch={diag['s1_garch']['q95']:.2f}, analog={diag['s1_analog']['q95']:.2f} (n={diag['s1_analog']['n']}), over={diag['s1_over']['q95']:.2f}")
    print(f"  p_esc(%): true={diag['s1_true']['p_esc']:.2f}, gold={diag['s1_gold']['p_esc']:.2f}, garch={diag['s1_garch']['p_esc']:.2f}")
    print(f"Step 2 RMT/BBP (c={C2:.2f}): MP KS stat={diag['mp_ks'][0]:.4f} (p={diag['mp_ks'][1]:.4f}), sig2_hat={diag['sig2_med']:.3f}")
    print(f"  lam1: true={diag['s2_true']['lam1']:.2f}, gold={diag['s2_gold']['lam1']:.2f}, sample={diag['s2_sample']['lam1']:.2f}, cv5={diag['s2_cv5']['lam1']:.2f}, lw={diag['s2_lw']['lam1']:.2f}")
    print(f"  lam3: true={diag['s2_true']['lam3']:.2f}, gold={diag['s2_gold']['lam3']:.2f}, sample={diag['s2_sample']['lam3']:.2f}, cv5={diag['s2_cv5']['lam3']:.2f}, lw={diag['s2_lw']['lam3']:.2f}")
    print(f"  c-invariance (c=0.85 -> c=1.70): Stieltjes {diag['c_invariance']['stieltjes'][0]:.2f}->{diag['c_invariance']['stieltjes'][1]:.2f} | Sample {diag['c_invariance']['sample'][0]:.2f}->{diag['c_invariance']['sample'][1]:.2f} | CV5 {diag['c_invariance']['cv5'][0]:.2f}->{diag['c_invariance']['cv5'][1]:.2f}")
    print(f"Step 3 Panel ARFIMA (J={J3}xT={T3}): d_hat={diag['s3_gold']['d']:.4f}, F_stream={diag['f_stream']:.1f}, VT_slope={diag['vt_wls']['slope']:.3f}")
    print(f"  NLL: ARFIMA={diag['s3_gold']['nll']:.1f} | ARMA11={diag['s3_arma11']['nll']:.1f} (dLL={diag['s3_arma11']['nll']-diag['s3_gold']['nll']:+.1f}) | RE+AR1={diag['s3_re_ar1']['nll']:.1f} (dLL={diag['s3_re_ar1']['nll']-diag['s3_gold']['nll']:+.1f})")
    print(f"  sd(365): true={diag['s3_true'][365]:.2f}, gold={diag['s3_gold']['sd'][365]:.2f}, arma11={diag['s3_arma11']['sd'][365]:.2f}, re_ar1={diag['s3_re_ar1']['sd'][365]:.2f}, nw15={diag['s3_nw15']['sd'][365]:.2f}")
    print(f"  sd(730): true={diag['s3_true'][730]:.2f}, gold={diag['s3_gold']['sd'][730]:.2f}, arma11={diag['s3_arma11']['sd'][730]:.2f}, re_ar1={diag['s3_re_ar1']['sd'][730]:.2f}, emp_sqrt={diag['s3_emp_sqrt']['sd'][730]:.2f}")
    print("  Over-corrected envelopes:")
    print("    over_S1:", {k: round(v, 1) for k, v in diag["over_s1"].items()})
    print("    over_S2:", {k: round(v, 1) for k, v in diag["over_s2"].items()})
    print("    over_S3:", {k: round(v, 1) for k, v in diag["over_s3"].items()})
    print()
    sys.exit(corelib.run(spec))
