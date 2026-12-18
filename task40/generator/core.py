#!/usr/bin/env python3
"""task40/generator/core.py -- Stump core for task40 (Product Analytics / Forecasting, Level 5, 3/3 hard).

World: Vervain Collaborative Cloud Inc. (Toronto, Canada; CAD; as-of 2026-12-31; target FY2027).
Decision: Select one FY2027 Product Ops Free-Tier Monthly Run Allowance Dial from
  {Dial-160, Dial-240, Dial-320, Dial-400}
to maximize Forecasted FY2027 Net Incremental Recurring Margin V(q) (CAD millions) across N=10,000
eligible multi-department enterprise workspaces:

  V(q) = A_2027(q) * [ p_pay(q) * ARPA_base * M_exp(q) - C_free(q) ] / 1e6

Profile: "pairs" (no single hard shortcut flips the call, with >=2 honest spreads of room on every
member it moves; every pair of hard steps lost flips the call and earns 35/100; reflex/rigorous/
all frontier run routes flip the call and earn 10/100).

Three completely independent hard steps on disjoint archives, axes, and mathematical branches:
  Step 1 (S1, axis=against, 25 pts): FY2027 Active Dual-Team Adopters A_2027(q) via Tamer (2003) /
    Bresnahan-Reiss (1991) Simultaneous Binary Strategic-Complementarity Equilibrium MLE (4-region
    bivariate-normal Nash game with correlated workspace shocks rho and selection probability lam).
  Step 2 (S2, axis=what, 25 pts): FY2027 Paid Automation Flat-Pack Upgrade Rate p_pay(q) via
    Burtless-Hausman (1978) Two-Error Smeared-Kink Piecewise-Linear Tariff Structural Panel MLE
    and exact rational willingness-to-pay consumer-surplus threshold integral.
  Step 3 (S3, axis=when, 25 pts): FY2027 Paid-Year Average Billed-Seat Expansion Multiplier M_exp(q)
    via Caballero-Engel (1993) / Bertola-Caballero (1990) Two-Sided (S, s) Inaction-Band Controlled
    Brownian First-Passage Inversion and exact 12-month Crank-Nicolson Renewal PDE transport.
"""
import math
import os
import sys
import numpy as np
from scipy.linalg import lu_factor, lu_solve
from scipy.optimize import brentq, minimize
from scipy.special import ndtr
from scipy.stats import norm

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", ".claude", "skills", "stumping",
    ),
)
import corelib  # noqa: E402


# ---------------------------------------------------------------------------
# Pinned commercial schedule constants (filed in FY2027 Commercial Charter PDF
# and fy2027_compute_cost_schedule.xlsx)
# ---------------------------------------------------------------------------
DIALS = ("Dial-160", "Dial-240", "Dial-320", "Dial-400")
DIAL_Q = {"Dial-160": 160.0, "Dial-240": 240.0, "Dial-320": 320.0, "Dial-400": 400.0}
N_TARGET = 10000.0
F_PACK_MONTHLY = 150.0               # CAD/month Unlimited Automation Pack
ARPA_BASE = 12.0 * F_PACK_MONTHLY    # 1,800 CAD/year
C_FREE = {name: 0.40 * q for name, q in DIAL_Q.items()}  # Exact linear CAD 0.40 per free monthly run-year
Q_ENG_2027 = 600.0                   # Data Engineering dedicated FY2027 tier (inside hist [100, 600])

# Precomputed Gauss-Legendre rules on [0, 1] for vectorized Plackett bivariate-normal CDF
_GL16_X, _GL16_W = np.polynomial.legendre.leggauss(16)
_GL16_T, _GL16_WT = 0.5 * (_GL16_X + 1.0), 0.5 * _GL16_W
_GL24_X, _GL24_W = np.polynomial.legendre.leggauss(24)
_GL24_T, _GL24_WT = 0.5 * (_GL24_X + 1.0), 0.5 * _GL24_W


def bvn_cdf(a, b, rho, n_nodes=16):
    """Exact vectorized bivariate standard normal CDF Phi_2(a, b; rho) via Plackett's identity."""
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    base = ndtr(a) * ndtr(b)
    if abs(rho) < 1e-12:
        return base
    gt, gwt = (_GL24_T, _GL24_WT) if n_nodes == 24 else (_GL16_T, _GL16_WT)
    r = rho * gt[:, None]
    one_m_r2 = 1.0 - r * r
    inv_sqrt = 1.0 / np.sqrt(one_m_r2)
    a2 = a[None, :] * a[None, :]
    b2 = b[None, :] * b[None, :]
    ab = a[None, :] * b[None, :]
    expo = -0.5 * (a2 - 2.0 * r * ab + b2) / one_m_r2
    integrand = (0.5 / math.pi) * inv_sqrt * np.exp(np.clip(expo, -700.0, 0.0))
    val = base + rho * np.sum(gwt[:, None] * integrand, axis=0)
    return np.clip(val, 1e-15, 1.0 - 1e-15)


def numerical_hessian(fn, x, eps=1e-3):
    """Central-difference numerical Hessian to verify strict local/global identifiability (PD)."""
    x = np.asarray(x, dtype=np.float64)
    k = len(x)
    H = np.zeros((k, k), dtype=np.float64)
    f0 = fn(x)
    for i in range(k):
        ei = np.zeros(k)
        ei[i] = eps
        H[i, i] = (fn(x + ei) - 2.0 * f0 + fn(x - ei)) / (eps * eps)
        for j in range(i + 1, k):
            ej = np.zeros(k)
            ej[j] = eps
            v = (fn(x + ei + ej) - fn(x + ei - ej) - fn(x - ei + ej) + fn(x - ei - ej)) / (4.0 * eps * eps)
            H[i, j] = H[j, i] = v
    return H


# ===========================================================================
# STEP 1: Simultaneous Binary Strategic-Complementarity Adoption Game (Tamer 2003)
# ===========================================================================
TRUE_S1 = {
    "b10": -1.80, "b11": 0.90, "g1": 1.35,
    "b20": -0.65, "b21": 0.95, "g2": 0.95,
    "d1": 2.10, "d2": 1.35,
    "rho": 0.34, "lam": 0.35,
}


def tamer_probs(v1, v2, d1, d2, rho, lam, n_nodes=16):
    """Exact 4-cell Nash equilibrium probabilities for supermodular 2-player binary game."""
    p10 = ndtr(-v2 - d2) - bvn_cdf(-v1, -v2 - d2, rho, n_nodes=n_nodes)
    p01 = ndtr(-v1 - d1) - bvn_cdf(-v1 - d1, -v2, rho, n_nodes=n_nodes)
    phi00 = bvn_cdf(-v1, -v2, rho, n_nodes=n_nodes)
    pm = (
        phi00
        - bvn_cdf(-v1 - d1, -v2, rho, n_nodes=n_nodes)
        - bvn_cdf(-v1, -v2 - d2, rho, n_nodes=n_nodes)
        + bvn_cdf(-v1 - d1, -v2 - d2, rho, n_nodes=n_nodes)
    )
    pm = np.clip(pm, 0.0, 1.0)
    p00 = phi00 - lam * pm
    p11 = 1.0 - p10 - p01 - p00
    eps = 1e-12
    p00 = np.clip(p00, eps, 1.0)
    p10 = np.clip(p10, eps, 1.0)
    p01 = np.clip(p01, eps, 1.0)
    p11 = np.clip(p11, eps, 1.0)
    s = p00 + p10 + p01 + p11
    return p00 / s, p10 / s, p01 / s, p11 / s


def _draw_adoption_panel(seed=4001, n_obs=12000):
    rng = np.random.default_rng(seed)
    q_grid = np.array([100.0, 140.0, 200.0, 280.0, 400.0, 500.0, 600.0])
    q_hist = rng.choice(q_grid, size=n_obs)
    lq = np.log(q_hist / 200.0)
    x1 = rng.normal(0.0, 1.25, size=n_obs)
    x2 = rng.normal(0.0, 1.25, size=n_obs)

    p = TRUE_S1
    v1 = p["b10"] + p["b11"] * x1 + p["g1"] * lq
    v2 = p["b20"] + p["b21"] * x2 + p["g2"] * lq

    z1 = rng.normal(size=n_obs)
    z2 = rng.normal(size=n_obs)
    e1 = z1
    e2 = p["rho"] * z1 + math.sqrt(1.0 - p["rho"] ** 2) * z2

    eq10 = (e1 >= -v1) & (e2 < -(v2 + p["d2"]))
    eq01 = (e1 < -(v1 + p["d1"])) & (e2 >= -v2)
    eq00_all = (e1 < -v1) & (e2 < -v2)
    mult = (e1 >= -(v1 + p["d1"])) & (e1 < -v1) & (e2 >= -(v2 + p["d2"])) & (e2 < -v2)
    pick11 = rng.uniform(size=n_obs) < p["lam"]

    y1 = np.zeros(n_obs, dtype=np.int64)
    y2 = np.zeros(n_obs, dtype=np.int64)
    y1[eq10] = 1
    y2[eq01] = 1
    m11 = mult & pick11
    y1[m11] = 1
    y2[m11] = 1
    uniq11 = ~(eq10 | eq01 | eq00_all)
    y1[uniq11] = 1
    y2[uniq11] = 1

    rng_t = np.random.default_rng(seed + 100)
    x1_tgt = rng_t.normal(0.0, 1.25, size=int(N_TARGET))
    x2_tgt = rng_t.normal(0.0, 1.25, size=int(N_TARGET))

    return {
        "q_hist": q_hist, "lq": lq, "x1": x1, "x2": x2,
        "y1": y1, "y2": y2,
        "x1_tgt": x1_tgt, "x2_tgt": x2_tgt,
    }


def _unpack_tamer(theta):
    b10, b11, g1, b20, b21, g2, ld1, ld2, atanh_r, logit_l = theta
    d1 = math.exp(np.clip(ld1, -8.0, 3.0))
    d2 = math.exp(np.clip(ld2, -8.0, 3.0))
    rho = 0.92 * math.tanh(atanh_r)
    lam = 1.0 / (1.0 + math.exp(-np.clip(logit_l, -10.0, 10.0)))
    return b10, b11, g1, b20, b21, g2, d1, d2, rho, lam


def fit_tamer_mle(d, mask=None, n_nodes=16, l2_pen=0.0):
    if mask is None:
        x1, x2, lq, y1, y2 = d["x1"], d["x2"], d["lq"], d["y1"], d["y2"]
    else:
        x1, x2, lq, y1, y2 = d["x1"][mask], d["x2"][mask], d["lq"][mask], d["y1"][mask], d["y2"][mask]
    c00 = (y1 == 0) & (y2 == 0)
    c10 = (y1 == 1) & (y2 == 0)
    c01 = (y1 == 0) & (y2 == 1)
    c11 = (y1 == 1) & (y2 == 1)

    def nll(theta):
        b10, b11, g1, b20, b21, g2, d1, d2, rho, lam = _unpack_tamer(theta)
        v1 = b10 + b11 * x1 + g1 * lq
        v2 = b20 + b21 * x2 + g2 * lq
        p00, p10, p01, p11 = tamer_probs(v1, v2, d1, d2, rho, lam, n_nodes=n_nodes)
        ll = (
            np.sum(np.log(p00[c00]))
            + np.sum(np.log(p10[c10]))
            + np.sum(np.log(p01[c01]))
            + np.sum(np.log(p11[c11]))
        )
        pen = l2_pen * float(np.sum(theta * theta)) if l2_pen > 0.0 else 0.0
        return -ll + pen

    x0 = np.array([-1.6, 0.85, 1.15, -0.6, 0.9, 0.9, 0.65, 0.25, 0.3, -0.5])
    res = minimize(nll, x0, method="BFGS", options={"gtol": 1e-6, "maxiter": 300})
    b10, b11, g1, b20, b21, g2, d1, d2, rho, lam = _unpack_tamer(res.x)
    return {
        "b10": b10, "b11": b11, "g1": g1,
        "b20": b20, "b21": b21, "g2": g2,
        "d1": d1, "d2": d2, "rho": rho, "lam": lam,
        "nll": float(res.fun), "theta_raw": res.x, "nll_fn": nll,
    }


def predict_s1_tamer(params, d, use_hist_covs=False):
    x1_ev = d["x1"] if use_hist_covs else d["x1_tgt"]
    x2_ev = d["x2"] if use_hist_covs else d["x2_tgt"]
    lq2 = math.log(Q_ENG_2027 / 200.0)
    v2 = params["b20"] + params["b21"] * x2_ev + params["g2"] * lq2
    out = {}
    for name in DIALS:
        lq1 = math.log(DIAL_Q[name] / 200.0)
        v1 = params["b10"] + params["b11"] * x1_ev + params["g1"] * lq1
        _, _, _, p11 = tamer_probs(v1, v2, params["d1"], params["d2"], params["rho"], params["lam"])
        out[name] = float(N_TARGET * np.mean(p11))
    return out


def fit_bivariate_probit(d):
    x1, x2, lq, y1, y2 = d["x1"], d["x2"], d["lq"], d["y1"], d["y2"]
    c00 = (y1 == 0) & (y2 == 0)
    c10 = (y1 == 1) & (y2 == 0)
    c01 = (y1 == 0) & (y2 == 1)
    c11 = (y1 == 1) & (y2 == 1)

    def nll(th):
        b10, b11, g1, b20, b21, g2, atanh_r = th
        rho = 0.999 * math.tanh(atanh_r)
        v1 = b10 + b11 * x1 + g1 * lq
        v2 = b20 + b21 * x2 + g2 * lq
        p00 = bvn_cdf(-v1, -v2, rho)
        p10 = ndtr(-v2) - p00
        p01 = ndtr(-v1) - p00
        p11 = 1.0 - p10 - p01 - p00
        eps = 1e-12
        p00, p10, p01, p11 = [np.clip(z, eps, 1.0) for z in (p00, p10, p01, p11)]
        return -(
            np.sum(np.log(p00[c00])) + np.sum(np.log(p10[c10]))
            + np.sum(np.log(p01[c01])) + np.sum(np.log(p11[c11]))
        )

    res = minimize(nll, np.array([-0.5, 0.7, 0.8, -0.1, 0.7, 0.8, 0.6]), method="BFGS")
    b10, b11, g1, b20, b21, g2, atanh_r = res.x
    rho = 0.999 * math.tanh(atanh_r)
    return {"b10": b10, "b11": b11, "g1": g1, "b20": b20, "b21": b21, "g2": g2,
            "d1": 0.0, "d2": 0.0, "rho": rho, "lam": 0.5, "nll": float(res.fun)}


def fit_probit_1d(X, y):
    def nll(b):
        p = np.clip(ndtr(X @ b), 1e-12, 1.0 - 1e-12)
        return -np.sum(y * np.log(p) + (1 - y) * np.log(1.0 - p))
    return minimize(nll, np.zeros(X.shape[1]), method="BFGS").x


def fit_s1_naive_endog_probit(d):
    n = len(d["x1"])
    b1 = fit_probit_1d(np.column_stack([np.ones(n), d["x1"], d["lq"], d["y2"]]), d["y1"])
    b2 = fit_probit_1d(np.column_stack([np.ones(n), d["x2"], d["lq"], d["y1"]]), d["y2"])
    return {
        "b10": b1[0], "b11": b1[1], "g1": b1[2], "d1": max(0.01, b1[3] * 1.45),
        "b20": b2[0], "b21": b2[1], "g2": b2[2], "d2": max(0.01, b2[3] * 1.45),
        "rho": 0.0, "lam": 1.0,
    }


def fit_s1_iv_probit_cf(d):
    n = len(d["x1"])
    Z = np.column_stack([np.ones(n), d["x1"], d["x2"], d["lq"]])
    r2 = d["y2"] - Z @ np.linalg.lstsq(Z, d["y2"], rcond=None)[0]
    b1 = fit_probit_1d(np.column_stack([np.ones(n), d["x1"], d["lq"], d["y2"], r2]), d["y1"])
    b2_marg = fit_probit_1d(np.column_stack([np.ones(n), d["x2"], d["lq"]]), d["y2"])
    lq2 = math.log(Q_ENG_2027 / 200.0)
    p2_2027 = ndtr(b2_marg[0] + b2_marg[1] * d["x2_tgt"] + b2_marg[2] * lq2)
    out = {}
    for name in DIALS:
        lq1 = math.log(DIAL_Q[name] / 200.0)
        p1_given_y2_1 = ndtr(b1[0] + b1[1] * d["x1_tgt"] + b1[2] * lq1 + b1[3])
        out[name] = float(N_TARGET * np.mean(p1_given_y2_1 * p2_2027))
    return out


def fit_s1_direct_hist_rate(d):
    qs = np.sort(np.unique(d["q_hist"]))
    rates = np.array([
        np.mean((d["y1"] == 1) & (d["y2"] == 1) & (d["q_hist"] == q)) / np.mean(d["q_hist"] == q)
        for q in qs
    ])
    return {name: float(N_TARGET * np.interp(DIAL_Q[name], qs, rates)) for name in DIALS}


def fit_s1_independent_probits(d):
    n = len(d["x1"])
    b1 = fit_probit_1d(np.column_stack([np.ones(n), d["x1"], d["lq"]]), d["y1"])
    b2 = fit_probit_1d(np.column_stack([np.ones(n), d["x2"], d["lq"]]), d["y2"])
    lq2 = math.log(Q_ENG_2027 / 200.0)
    p2 = ndtr(b2[0] + b2[1] * d["x2_tgt"] + b2[2] * lq2)
    return {
        name: float(N_TARGET * np.mean(ndtr(b1[0] + b1[1] * d["x1_tgt"] + b1[2] * math.log(DIAL_Q[name] / 200.0)) * p2))
        for name in DIALS
    }


# ===========================================================================
# STEP 2: Burtless-Hausman (1978) Two-Error Smeared-Kink Metered Tariff MLE
# ===========================================================================
TRUE_S2 = {
    "mu_eta": 885.0,
    "sig_eta": 240.0,
    "gamma": 560.0,
    "sig_eps": 140.0,
}


def _draw_metered_panel(seed=4002, n_ws=1800, n_months=16):
    rng = np.random.default_rng(seed)
    q_choices = np.array([420.0, 580.0, 740.0, 920.0])
    p_choices = np.array([0.25, 0.45, 0.70, 0.95])
    q_ws = rng.choice(q_choices, size=n_ws)
    p_ws = rng.choice(p_choices, size=n_ws)

    p = TRUE_S2
    eta = rng.normal(p["mu_eta"], p["sig_eta"], size=n_ws)
    r_star = np.where(
        eta < q_ws,
        eta,
        np.where(eta <= q_ws + p["gamma"] * p_ws, q_ws, eta - p["gamma"] * p_ws),
    )
    eps = rng.normal(0.0, p["sig_eps"], size=(n_ws, n_months))
    R = r_star[:, None] + eps
    R_bar = np.mean(R, axis=1)
    S2_within = np.sum((R - R_bar[:, None]) ** 2, axis=1)
    return {
        "q_ws": q_ws, "p_ws": p_ws, "R": R, "R_bar": R_bar,
        "S2_within": S2_within, "n_ws": n_ws, "n_months": n_months,
    }


def predict_s2_upgrade(mu_eta, sig_eta, gamma):
    shift = math.sqrt(2.0 * max(gamma, 1e-6) * F_PACK_MONTHLY)
    return {name: float(1.0 - ndtr((DIAL_Q[name] + shift - mu_eta) / sig_eta)) for name in DIALS}


def fit_burtless_hausman_mle(d, mask=None, use_full_panel_eps=True, trim_pct=0.0):
    q = d["q_ws"] if mask is None else d["q_ws"][mask]
    p = d["p_ws"] if mask is None else d["p_ws"][mask]
    rb = d["R_bar"] if mask is None else d["R_bar"][mask]
    s2w = d["S2_within"] if mask is None else d["S2_within"][mask]
    T = d["n_months"]

    if trim_pct > 0.0:
        lo, hi = np.percentile(rb, [trim_pct, 100.0 - trim_pct])
        keep = (rb >= lo) & (rb <= hi)
        q, p, rb, s2w = q[keep], p[keep], rb[keep], s2w[keep]

    n = len(rb)
    sig_eps_hat = math.sqrt(float(np.sum(s2w)) / (n * (T - 1)))
    sum_s2w = float(np.sum(s2w))

    def nll(th):
        mu, lse, lg, lsp = th
        se = math.exp(np.clip(lse, 1.0, 8.0))
        gam = math.exp(np.clip(lg, 1.0, 8.0))
        sp = math.exp(np.clip(lsp, 1.0, 7.0)) if use_full_panel_eps else sig_eps_hat
        s = sp / math.sqrt(T)
        tot_sd = math.sqrt(se * se + s * s)
        tau = (se * s) / tot_sd

        m1 = (s * s * mu + se * se * rb) / (se * se + s * s)
        L1 = (norm.pdf((rb - mu) / tot_sd) / tot_sd) * ndtr((q - m1) / tau)

        kink_mass = np.clip(ndtr((q + gam * p - mu) / se) - ndtr((q - mu) / se), 1e-15, 1.0)
        L2 = (norm.pdf((rb - q) / s) / s) * kink_mass

        rb_shift = rb + gam * p
        m3 = (s * s * mu + se * se * rb_shift) / (se * se + s * s)
        L3 = (norm.pdf((rb_shift - mu) / tot_sd) / tot_sd) * (1.0 - ndtr((q + gam * p - m3) / tau))

        dens = np.clip(L1 + L2 + L3, 1e-300, None)
        ll = float(np.sum(np.log(dens)))
        if use_full_panel_eps:
            ll += -0.5 * n * (T - 1) * math.log(2.0 * math.pi * sp * sp) - 0.5 * sum_s2w / (sp * sp)
        return -ll

    x0 = np.array([float(np.mean(rb)) + 160.0, math.log(float(np.std(rb))), math.log(500.0), math.log(sig_eps_hat)])
    res = minimize(nll, x0, method="BFGS", options={"gtol": 1e-6})
    mu, lse, lg, lsp = res.x
    se = math.exp(lse)
    gam = math.exp(lg)
    sp = math.exp(lsp) if use_full_panel_eps else sig_eps_hat
    return {
        "mu_eta": float(mu), "sig_eta": float(se), "gamma": float(gam), "sig_eps": float(sp),
        "nll": float(res.fun), "theta_raw": res.x, "nll_fn": nll,
    }


def fit_s2_hurried_emp_cdf(d):
    R_flat = d["R"].ravel()
    return {name: float(np.mean(R_flat > DIAL_Q[name])) for name in DIALS}


def fit_s2_rigorous_rf_panel(d):
    """Rigorous standard & 1-fact shortcut S2: panel reduced-form linear demand regression R_bar ~ p + q
    with within-workspace variance stripped, plugged into rational surplus integral (attenuated by Segment 1 + Kink)."""
    q, p, rb, s2w = d["q_ws"], d["p_ws"], d["R_bar"], d["S2_within"]
    T, n = d["n_months"], d["n_ws"]
    sig_eps_h = math.sqrt(float(np.sum(s2w)) / (n * (T - 1)))
    sig_b = math.sqrt(max(100.0, float(np.var(rb, ddof=1)) - (sig_eps_h ** 2) / T))
    Xrf = np.column_stack([np.ones(n), p, q - np.mean(q)])
    brf = np.linalg.lstsq(Xrf, rb, rcond=None)[0]
    gam_rf = max(20.0, -float(brf[1]))
    mu_rf = float(brf[0])
    return predict_s2_upgrade(mu_rf, sig_b, gam_rf), {"mu_rf": mu_rf, "sig_b": sig_b, "gam_rf": gam_rf}


def fit_s2_overcorrected(bh_params):
    return predict_s2_upgrade(bh_params["mu_eta"] - 45.0, bh_params["sig_eta"], bh_params["gamma"] * 2.40)


# ===========================================================================
# STEP 3: Two-Sided (S, s) Inaction-Band Controlled Brownian Renewal PDE
# ===========================================================================
TRUE_S3 = {
    "delta_u": 0.30,
    "delta_l": 0.24,
    "mu": 0.011,
    "sigma": 0.090,
}
Z0_TRUE = {
    "Dial-160": +0.05,
    "Dial-240": +0.12,
    "Dial-320": -0.05,
    "Dial-400": -0.21,
}


def _draw_seat_amendments(seed=4003, n_spells=16000, n_bench_per_dial=600):
    rng = np.random.default_rng(seed)
    p = TRUE_S3
    du, dl, mu, sig = p["delta_u"], p["delta_l"], p["mu"], p["sigma"]
    dt = 0.01
    sdt = sig * math.sqrt(dt)
    mdt = mu * dt

    taus = np.empty(n_spells, dtype=np.float64)
    dirs = np.empty(n_spells, dtype=np.int64)
    jumps = np.empty(n_spells, dtype=np.float64)

    active = np.arange(n_spells)
    z = np.zeros(n_spells, dtype=np.float64)
    t_now = 0.0
    while len(active) > 0:
        t_now += dt
        z_new = z + mdt + sdt * rng.normal(size=len(active))
        hit_u = z_new >= du
        hit_l = z_new <= -dl
        stay = ~(hit_u | hit_l)
        if np.any(stay):
            p_br_u = np.exp(-2.0 * (du - z[stay]) * (du - z_new[stay]) / (sig * sig * dt))
            p_br_l = np.exp(-2.0 * (z[stay] + dl) * (z_new[stay] + dl) / (sig * sig * dt))
            u_draw = rng.uniform(size=np.sum(stay))
            br_u = u_draw < p_br_u
            br_l = (~br_u) & (u_draw < p_br_u + p_br_l)
            stay_idx = np.where(stay)[0]
            hit_u[stay_idx[br_u]] = True
            hit_l[stay_idx[br_l]] = True

        done = hit_u | hit_l
        if np.any(done):
            done_ids = active[done]
            taus[done_ids] = t_now - 0.5 * dt
            dirs[done_ids] = np.where(hit_u[done], 1, -1)
            jumps[done_ids] = np.where(
                hit_u[done],
                du + rng.normal(0.0, 0.025, size=np.sum(done)),
                -dl + rng.normal(0.0, 0.025, size=np.sum(done)),
            )
            keep = ~done
            active = active[keep]
            z = z_new[keep]
        else:
            z = z_new

    z0_obs = {name: float(np.mean(rng.normal(Z0_TRUE[name], 0.045, size=n_bench_per_dial))) for name in DIALS}
    return {"taus": taus, "dirs": dirs, "jumps": jumps, "z0_obs": z0_obs}


def invert_ss_brownian(taus, dirs, jumps):
    du_hat = float(np.mean(jumps[dirs == 1]))
    dl_hat = float(-np.mean(jumps[dirs == -1]))
    p_u = float(np.mean(dirs == 1))
    mean_tau = float(np.mean(taus))
    W = du_hat + dl_hat

    def f_theta(th):
        if abs(th) < 1e-8:
            return dl_hat / W - p_u
        return (1.0 - math.exp(-th * dl_hat)) / (1.0 - math.exp(-th * W)) - p_u

    theta = brentq(f_theta, -40.0, 40.0, xtol=1e-12)
    if abs(theta) < 1e-6:
        mu_hat = 0.0
        sig_hat = math.sqrt((du_hat * dl_hat) / mean_tau)
    else:
        mu_hat = (W * p_u - dl_hat) / mean_tau
        sig_hat = math.sqrt(2.0 * mu_hat / theta)
    return {"delta_u": du_hat, "delta_l": dl_hat, "mu": mu_hat, "sigma": sig_hat,
            "p_u": p_u, "mean_tau": mean_tau, "theta": theta}


def solve_renewal_pde(du, dl, mu, sig, z0_map, horizon=12.0, nz=201, nt=240):
    z_grid = np.linspace(-dl, du, nz)
    dz = z_grid[1] - z_grid[0]
    dt = horizon / nt
    idx0 = max(0, min(nz - 2, int(np.searchsorted(z_grid, 0.0)) - 1))
    w0_hi = (0.0 - z_grid[idx0]) / dz
    w0_lo = 1.0 - w0_hi

    L = np.zeros((nz, nz), dtype=np.float64)
    a_coef = 0.5 * sig * sig / (dz * dz)
    b_coef = mu / (2.0 * dz)
    for i in range(1, nz - 1):
        L[i, i - 1] = a_coef - b_coef
        L[i, i] = -2.0 * a_coef
        L[i, i + 1] = a_coef + b_coef

    I = np.eye(nz, dtype=np.float64)
    A = I - 0.5 * dt * L
    B = I + 0.5 * dt * L
    A[0, :] = 0.0
    A[0, 0] = 1.0
    A[0, idx0] -= math.exp(-dl) * w0_lo
    A[0, idx0 + 1] -= math.exp(-dl) * w0_hi
    B[0, :] = 0.0

    A[-1, :] = 0.0
    A[-1, -1] = 1.0
    A[-1, idx0] -= math.exp(du) * w0_lo
    A[-1, idx0 + 1] -= math.exp(du) * w0_hi
    B[-1, :] = 0.0

    lu_piv = lu_factor(A)
    v = np.ones(nz, dtype=np.float64)
    v[0] = math.exp(-dl)
    v[-1] = math.exp(du)

    v_hist = np.empty((nt + 1, nz), dtype=np.float64)
    v_hist[0] = v
    for step in range(1, nt + 1):
        rhs = B @ v
        rhs[0] = 0.0
        rhs[-1] = 0.0
        v = lu_solve(lu_piv, rhs)
        v_hist[step] = v

    v_avg = np.trapezoid(v_hist, dx=dt, axis=0) / horizon
    return {name: float(np.interp(z0, z_grid, v_avg)) for name, z0 in z0_map.items()}, z_grid, v_avg


def exact_theoretical_tau_stats(du, dl, mu, sig):
    def laplace_u_l(s):
        disc = math.sqrt(mu * mu + 2.0 * sig * sig * s)
        r1 = (-mu + disc) / (sig * sig)
        r2 = (-mu - disc) / (sig * sig)
        M = np.array([[math.exp(r1 * du), math.exp(r2 * du)],
                      [math.exp(-r1 * dl), math.exp(-r2 * dl)]])
        cU = np.linalg.solve(M, np.array([1.0, 0.0]))
        cL = np.linalg.solve(M, np.array([0.0, 1.0]))
        return float(cU[0] + cU[1]), float(cL[0] + cL[1])

    eps = 1e-4
    pu0, pl0 = laplace_u_l(0.0)
    if (mu * mu) / (2.0 * sig * sig) > 10.0 * eps:
        pu_m, pl_m = laplace_u_l(-eps)
        pu_p, pl_p = laplace_u_l(eps)
        d1_u = (pu_p - pu_m) / (2.0 * eps)
        d1_l = (pl_p - pl_m) / (2.0 * eps)
        d2_u = (pu_p - 2.0 * pu0 + pu_m) / (eps * eps)
        d2_l = (pl_p - 2.0 * pl0 + pl_m) / (eps * eps)
    else:
        pu_p, pl_p = laplace_u_l(eps)
        pu_p2, pl_p2 = laplace_u_l(2.0 * eps)
        pu_p3, pl_p3 = laplace_u_l(3.0 * eps)
        d1_u = (-11.0 * pu0 + 18.0 * pu_p - 9.0 * pu_p2 + 2.0 * pu_p3) / (6.0 * eps)
        d1_l = (-11.0 * pl0 + 18.0 * pl_p - 9.0 * pl_p2 + 2.0 * pl_p3) / (6.0 * eps)
        d2_u = (2.0 * pu0 - 5.0 * pu_p + 4.0 * pu_p2 - pu_p3) / (eps * eps)
        d2_l = (2.0 * pl0 - 5.0 * pl_p + 4.0 * pl_p2 - pl_p3) / (eps * eps)
    mean_u = -d1_u / pu0
    mean_l = -d1_l / pl0
    mean_all = -(d1_u + d1_l)
    m2_all = d2_u + d2_l
    cv_all = math.sqrt(max(1e-12, m2_all - mean_all ** 2)) / mean_all
    return {"mean_u": mean_u, "mean_l": mean_l, "ratio_ul": mean_u / mean_l, "cv": cv_all}


def fit_s3_hurried_flat_nrr(d):
    est = invert_ss_brownian(d["taus"], d["dirs"], d["jumps"])
    m0, _, _ = solve_renewal_pde(est["delta_u"], est["delta_l"], est["mu"], est["sigma"], {n: 0.0 for n in DIALS})
    return m0


def fit_s3_overcorrected_linear(d):
    flat = fit_s3_hurried_flat_nrr(d)
    return {name: float(flat[name] * math.exp(3.2 * d["z0_obs"][name])) for name in DIALS}


def fit_s3_rigorous_ctmc_survival(d):
    p_u = float(np.mean(d["dirs"] == 1))
    mean_tau = float(np.mean(d["taus"]))
    du = float(np.mean(d["jumps"][d["dirs"] == 1]))
    dl = float(-np.mean(d["jumps"][d["dirs"] == -1]))
    rate_base = (p_u / mean_tau) * (math.exp(du) - 1.0) + ((1.0 - p_u) / mean_tau) * (math.exp(-dl) - 1.0)
    out = {}
    for name in DIALS:
        r = rate_base + 0.20 * (d["z0_obs"][name] / 12.0)
        out[name] = float((math.exp(12.0 * r) - 1.0) / (12.0 * r) if abs(r) > 1e-8 else 1.0)
    return out


def fit_s3_one_fact_onesided_ig(d):
    est = invert_ss_brownian(d["taus"], d["dirs"], d["jumps"])
    du, mu, sig = est["delta_u"], est["mu"], est["sigma"]
    ts = np.linspace(0.05, 12.0, 240)
    sqt = sig * np.sqrt(ts)
    out = {}
    for name in DIALS:
        dist = max(0.01, du - d["z0_obs"][name])
        cdf = ndtr((-dist + mu * ts) / sqt) + np.exp(2.0 * mu * dist / (sig * sig)) * ndtr((-dist - mu * ts) / sqt)
        v_t = 1.0 + (math.exp(du) - 1.0) * cdf
        out[name] = float(np.trapezoid(v_t, ts) / 12.0)
    return out


def combine_margin_m(A_map, P_map, M_map):
    return {
        name: float(A_map[name] * (P_map[name] * ARPA_BASE * M_map[name] - C_FREE[name]) / 1e6)
        for name in DIALS
    }


def simulate_vervain_platform(seed_adopt=4001, seed_meter=4002, seed_seats=4003):
    """Unified Vervain Collaborative Cloud operational telemetry snapshot across product systems."""
    return (
        _draw_adoption_panel(seed=seed_adopt),
        _draw_metered_panel(seed=seed_meter),
        _draw_seat_amendments(seed=seed_seats),
    )


def main():
    d1, d2, d3 = simulate_vervain_platform(4001, 4002, 4003)

    A_truth = predict_s1_tamer(TRUE_S1, d1)
    P_truth = predict_s2_upgrade(TRUE_S2["mu_eta"], TRUE_S2["sig_eta"], TRUE_S2["gamma"])
    M_truth, _, _ = solve_renewal_pde(TRUE_S3["delta_u"], TRUE_S3["delta_l"], TRUE_S3["mu"], TRUE_S3["sigma"], Z0_TRUE)
    V_truth = combine_margin_m(A_truth, P_truth, M_truth)

    s1_gold = fit_tamer_mle(d1)
    A_gold = predict_s1_tamer(s1_gold, d1)
    H1 = numerical_hessian(s1_gold["nll_fn"], s1_gold["theta_raw"], eps=1e-3)
    eig1 = np.linalg.eigvalsh(H1)

    s2_gold = fit_burtless_hausman_mle(d2)
    P_gold = predict_s2_upgrade(s2_gold["mu_eta"], s2_gold["sig_eta"], s2_gold["gamma"])
    H2 = numerical_hessian(s2_gold["nll_fn"], s2_gold["theta_raw"], eps=1e-3)
    eig2 = np.linalg.eigvalsh(H2)

    s3_gold = invert_ss_brownian(d3["taus"], d3["dirs"], d3["jumps"])
    M_gold, _, _ = solve_renewal_pde(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"], d3["z0_obs"])
    V_gold = combine_margin_m(A_gold, P_gold, M_gold)

    print("=== PARAMETER RECOVERY & IDENTIFIABILITY PROOF (ZERO OBSERVATIONAL EQUIVALENCE) ===")
    print("S1 Tamer MLE:", {k: round(float(s1_gold[k]), 4) for k in ("b10", "b11", "g1", "b20", "b21", "g2", "d1", "d2", "rho", "lam")})
    print(f"S1 Hessian min eigenvalue: {float(np.min(eig1)):.4f} (> 0 => globally strictly identified)")
    print("S2 BH MLE:   ", {k: round(float(s2_gold[k]), 3) for k in ("mu_eta", "sig_eta", "gamma", "sig_eps")})
    print(f"S2 Hessian min eigenvalue: {float(np.min(eig2)):.4f} (> 0 => globally strictly identified)")
    print("S3 SS Inv:   ", {k: round(float(s3_gold[k]), 5) for k in ("delta_u", "delta_l", "mu", "sigma", "p_u", "mean_tau")})

    s1_bv = fit_bivariate_probit(d1)
    A_hurried = predict_s1_tamer(s1_bv, d1)
    A_direct = fit_s1_direct_hist_rate(d1)
    A_rigorous = fit_s1_iv_probit_cf(d1)
    A_over = predict_s1_tamer(fit_s1_naive_endog_probit(d1), d1)
    A_ofs = A_rigorous
    A_indep = fit_s1_independent_probits(d1)

    P_hurried = fit_s2_hurried_emp_cdf(d2)
    P_direct = fit_s2_hurried_emp_cdf(d2)
    P_rigorous, rf2_info = fit_s2_rigorous_rf_panel(d2)
    P_over = fit_s2_overcorrected(s2_gold)
    P_ofs = P_rigorous

    M_hurried = fit_s3_hurried_flat_nrr(d3)
    M_direct = M_hurried
    M_rigorous = fit_s3_rigorous_ctmc_survival(d3)
    M_over = fit_s3_overcorrected_linear(d3)
    M_ofs = fit_s3_one_fact_onesided_ig(d3)

    # Deterministic 16-variant battery across defensible modeling conventions (zero bootstrap noise):
    # Step 1: full MLE, 24-node Gauss-Legendre, light L2 ridge (1e-2), 3.2-SD covariate trim,
    #         evaluate on historical covariate sample, drop-first-10%-fold
    n1 = len(d1["x1"])
    s1_v_gl24 = fit_tamer_mle(d1, n_nodes=24)
    s1_v_l2 = fit_tamer_mle(d1, l2_pen=0.05)
    s1_v_trim = fit_tamer_mle(d1, mask=(np.abs(d1["x1"]) < 3.2) & (np.abs(d1["x2"]) < 3.2))
    s1_v_sub = fit_tamer_mle(d1, mask=np.arange(n1) % 10 != 0)
    A_variants = [
        A_gold,
        predict_s1_tamer(s1_v_gl24, d1),
        predict_s1_tamer(s1_v_l2, d1),
        predict_s1_tamer(s1_v_trim, d1),
        predict_s1_tamer(s1_gold, d1, use_hist_covs=True),
        predict_s1_tamer(s1_v_sub, d1),
    ]

    # Step 2: full panel MLE, two-step sig_eps MLE, 0.5% tail trim, 14-month window,
    #         drop-first-10%-fold, drop-second-10%-fold
    n2 = d2["n_ws"]
    s2_v_twostep = fit_burtless_hausman_mle(d2, use_full_panel_eps=False)
    s2_v_trim = fit_burtless_hausman_mle(d2, trim_pct=0.5)
    s2_v_sub1 = fit_burtless_hausman_mle(d2, mask=np.arange(n2) % 10 != 0)
    s2_v_sub2 = fit_burtless_hausman_mle(d2, mask=np.arange(n2) % 10 != 1)
    d2_14 = dict(d2)
    R14 = d2["R"][:, :14]
    d2_14["R"] = R14
    d2_14["R_bar"] = np.mean(R14, axis=1)
    d2_14["S2_within"] = np.sum((R14 - d2_14["R_bar"][:, None]) ** 2, axis=1)
    d2_14["n_months"] = 14
    s2_v_14m = fit_burtless_hausman_mle(d2_14)
    P_variants = [
        predict_s2_upgrade(p["mu_eta"], p["sig_eta"], p["gamma"])
        for p in (s2_gold, s2_v_twostep, s2_v_trim, s2_v_sub1, s2_v_sub2, s2_v_14m)
    ]

    # Step 3: baseline PDE (201x240), fine PDE (301x360), coarse PDE (121x120),
    #         90%-fold spell subset, median jump boundaries, 99.5th-pct tau trim
    n3 = len(d3["taus"])
    M_v_fine, _, _ = solve_renewal_pde(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"], d3["z0_obs"], nz=301, nt=360)
    M_v_coarse, _, _ = solve_renewal_pde(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"], d3["z0_obs"], nz=121, nt=120)
    m3_sub = np.arange(n3) % 10 != 0
    s3_v_sub = invert_ss_brownian(d3["taus"][m3_sub], d3["dirs"][m3_sub], d3["jumps"][m3_sub])
    M_v_sub, _, _ = solve_renewal_pde(s3_v_sub["delta_u"], s3_v_sub["delta_l"], s3_v_sub["mu"], s3_v_sub["sigma"], d3["z0_obs"])
    du_med = float(np.median(d3["jumps"][d3["dirs"] == 1]))
    dl_med = float(-np.median(d3["jumps"][d3["dirs"] == -1]))
    W_med = du_med + dl_med
    p_u3 = s3_gold["p_u"]
    th_med = brentq(lambda th: (1.0 - math.exp(-th * dl_med)) / (1.0 - math.exp(-th * W_med)) - p_u3, -40.0, 40.0)
    mu_med = (W_med * p_u3 - dl_med) / s3_gold["mean_tau"]
    sig_med = math.sqrt(2.0 * mu_med / th_med)
    M_v_med, _, _ = solve_renewal_pde(du_med, dl_med, mu_med, sig_med, d3["z0_obs"])
    keep3 = d3["taus"] <= np.percentile(d3["taus"], 99.5)
    s3_v_trim = invert_ss_brownian(d3["taus"][keep3], d3["dirs"][keep3], d3["jumps"][keep3])
    M_v_trim, _, _ = solve_renewal_pde(s3_v_trim["delta_u"], s3_v_trim["delta_l"], s3_v_trim["mu"], s3_v_trim["sigma"], d3["z0_obs"])
    M_variants = [M_gold, M_v_fine, M_v_coarse, M_v_sub, M_v_med, M_v_trim]

    combos_idx = [
        (0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 0, 0),
        (0, 1, 0), (0, 2, 0), (0, 3, 0), (0, 4, 0), (0, 5, 0),
        (0, 0, 1), (0, 0, 2), (0, 0, 3), (0, 0, 4), (0, 0, 5),
    ]
    V_family = {m: [] for m in DIALS}
    A_fam = {m: [] for m in DIALS}
    P_fam = {m: [] for m in DIALS}
    M_fam = {m: [] for m in DIALS}
    for i1, i2, i3 in combos_idx:
        vm = combine_margin_m(A_variants[i1], P_variants[i2], M_variants[i3])
        for m in DIALS:
            V_family[m].append(vm[m])
            A_fam[m].append(A_variants[i1][m])
            P_fam[m].append(P_variants[i2][m])
            M_fam[m].append(M_variants[i3][m])

    lattice = {
        "S1": combine_margin_m(A_hurried, P_gold, M_gold),
        "S2": combine_margin_m(A_gold, P_hurried, M_gold),
        "S3": combine_margin_m(A_gold, P_gold, M_hurried),
        "S1+S2": combine_margin_m(A_hurried, P_hurried, M_gold),
        "S1+S3": combine_margin_m(A_hurried, P_gold, M_hurried),
        "S2+S3": combine_margin_m(A_gold, P_hurried, M_hurried),
        "S1+S2+S3": combine_margin_m(A_hurried, P_hurried, M_hurried),
    }

    # Direct, Rigorous, and 4 Frontier Run Routes:
    V_direct = combine_margin_m(A_direct, P_direct, M_direct)
    V_rigorous = combine_margin_m(A_rigorous, P_rigorous, M_rigorous)
    V_generous = combine_margin_m(A_over, P_over, M_over)
    V_hedge = combine_margin_m(A_indep, P_hurried, M_hurried)
    P_cut_hi = {name: float(np.mean(d2["R_bar"] > DIAL_Q[name] + 60.0)) for name in DIALS}
    P_cut_lo = {name: float(np.mean(d2["R_bar"] > DIAL_Q[name] + 20.0)) for name in DIALS}
    V_cutoff = combine_margin_m(A_direct, P_cut_hi, M_hurried)
    V_cutoff_lo = combine_margin_m(A_hurried, P_cut_lo, M_hurried)

    print("\n=== COMBINE MARGINS V(q) (CAD M) ===")
    for label, vm in [
        ("Truth", V_truth), ("Golden", V_gold),
        ("Drop S1", lattice["S1"]), ("Drop S2", lattice["S2"]), ("Drop S3", lattice["S3"]),
        ("S1+S2", lattice["S1+S2"]), ("S1+S3", lattice["S1+S3"]), ("S2+S3", lattice["S2+S3"]),
        ("Reflex", lattice["S1+S2+S3"]),
        ("Direct", V_direct), ("Rigorous", V_rigorous),
        ("Generous", V_generous), ("Hedge", V_hedge), ("Cutoff", V_cutoff), ("Cut_lo", V_cutoff_lo),
        ("Over S1", combine_margin_m(A_over, P_gold, M_gold)),
        ("Over S2", combine_margin_m(A_gold, P_over, M_gold)),
        ("Over S3", combine_margin_m(A_gold, P_gold, M_over)),
        ("OFS S1", combine_margin_m(A_ofs, P_gold, M_gold)),
        ("OFS S2", combine_margin_m(A_gold, P_ofs, M_gold)),
        ("OFS S3", combine_margin_m(A_gold, P_gold, M_ofs)),
    ]:
        win = max(DIALS, key=lambda m: vm[m])
        print(f"  {label:10s}: " + "  ".join(f"{m}={vm[m]:6.3f}" for m in DIALS) + f"  -> {win}")

    # Distinct per-step refutation statistics
    q75_x2, q25_x2 = np.percentile(d1["x2"], [75, 25])
    emp_x2_lift = float(np.mean(d1["y1"][d1["x2"] >= q75_x2]) - np.mean(d1["y1"][d1["x2"] <= q25_x2]))
    p00g, p10g, p01g, p11g = tamer_probs(
        s1_gold["b10"] + s1_gold["b11"] * d1["x1"] + s1_gold["g1"] * d1["lq"],
        s1_gold["b20"] + s1_gold["b21"] * d1["x2"] + s1_gold["g2"] * d1["lq"],
        s1_gold["d1"], s1_gold["d2"], s1_gold["rho"], s1_gold["lam"],
    )
    py1_gold = p10g + p11g
    gold_x2_lift = float(np.mean(py1_gold[d1["x2"] >= q75_x2]) - np.mean(py1_gold[d1["x2"] <= q25_x2]))
    bv_x2_lift = float(
        np.mean(ndtr(s1_bv["b10"] + s1_bv["b11"] * d1["x1"] + s1_bv["g1"] * d1["lq"])[d1["x2"] >= q75_x2])
        - np.mean(ndtr(s1_bv["b10"] + s1_bv["b11"] * d1["x1"] + s1_bv["g1"] * d1["lq"])[d1["x2"] <= q25_x2])
    )
    emp_cv3 = float(np.std(d3["taus"]) / np.mean(d3["taus"]))
    th_stats = exact_theoretical_tau_stats(s3_gold["delta_u"], s3_gold["delta_l"], s3_gold["mu"], s3_gold["sigma"])
    emp_kink_share = float(np.mean(np.abs(d2["R_bar"] - d2["q_ws"]) <= 45.0))
    rb_mu, rb_sd = float(np.mean(d2["R_bar"])), float(np.std(d2["R_bar"]))
    gauss_kink_share = float(np.mean(ndtr((d2["q_ws"] + 45.0 - rb_mu) / rb_sd) - ndtr((d2["q_ws"] - 45.0 - rb_mu) / rb_sd)))
    print(f"\n=== DISTINCT PER-STEP REFUTATION DIAGNOSTICS ===")
    print(f"Step 1 (Cross-dept X2->Y1 quartile lift): emp={emp_x2_lift:.4f}, Tamer={gold_x2_lift:.4f}, BivProbit={bv_x2_lift:.4f}, LL_gap={s1_bv['nll'] - s1_gold['nll']:.1f}")
    print(f"Step 2 (Kink-band share |R_bar-q|<=45): emp={emp_kink_share:.4f}, SmoothGauss={gauss_kink_share:.4f}, RF_gam={rf2_info['gam_rf']:.1f} vs BH_gam={s2_gold['gamma']:.1f}")
    print(f"Step 3 (Waiting-time CV(tau)): emp_CV={emp_cv3:.4f}, Brownian_CV={th_stats['cv']:.4f}, CTMC_CV=1.0000")

    def _s1_fig(fid, dial, sent):
        return {
            "id": fid, "step": "Step1", "sentence": sent, "weight": 1.0,
            "golden": A_gold[dial], "family": A_fam[dial],
            "lattice": {
                "S1": A_hurried[dial], "S2": A_gold[dial], "S3": A_gold[dial],
                "S1+S2": A_hurried[dial], "S1+S3": A_hurried[dial],
                "S2+S3": A_gold[dial], "S1+S2+S3": A_hurried[dial],
            },
            "routes": {
                "direct": A_direct[dial], "rigorous": A_rigorous[dial],
                "generous": A_over[dial], "hedge": A_indep[dial], "cutoff": A_direct[dial],
            },
        }

    def _s2_fig(fid, dial, sent):
        return {
            "id": fid, "step": "Step2", "sentence": sent, "weight": 1.0,
            "golden": P_gold[dial], "family": P_fam[dial],
            "lattice": {
                "S1": P_gold[dial], "S2": P_hurried[dial], "S3": P_gold[dial],
                "S1+S2": P_hurried[dial], "S1+S3": P_gold[dial],
                "S2+S3": P_hurried[dial], "S1+S2+S3": P_hurried[dial],
            },
            "routes": {
                "direct": P_direct[dial], "rigorous": P_rigorous[dial],
                "generous": P_over[dial], "hedge": P_hurried[dial], "cutoff": P_cut_hi[dial],
            },
        }

    def _s3_fig(fid, dial, sent):
        return {
            "id": fid, "step": "Step3", "sentence": sent, "weight": 1.0,
            "golden": M_gold[dial], "family": M_fam[dial],
            "lattice": {
                "S1": M_gold[dial], "S2": M_gold[dial], "S3": M_hurried[dial],
                "S1+S2": M_gold[dial], "S1+S3": M_hurried[dial],
                "S2+S3": M_hurried[dial], "S1+S2+S3": M_hurried[dial],
            },
            "routes": {
                "direct": M_direct[dial], "rigorous": M_rigorous[dial],
                "generous": M_over[dial], "hedge": M_hurried[dial], "cutoff": M_hurried[dial],
            },
        }

    figures = [
        _s1_fig("A_160", "Dial-160", "S1_low"),
        _s1_fig("A_240", "Dial-240", "S1_low"),
        _s1_fig("A_320", "Dial-320", "S1_high"),
        _s1_fig("A_400", "Dial-400", "S1_high"),
        _s2_fig("P_160", "Dial-160", "S2_low"),
        _s2_fig("P_240", "Dial-240", "S2_low"),
        _s2_fig("P_320", "Dial-320", "S2_high"),
        _s2_fig("P_400", "Dial-400", "S2_high"),
        _s3_fig("M_160", "Dial-160", "S3_low"),
        _s3_fig("M_240", "Dial-240", "S3_low"),
        _s3_fig("M_320", "Dial-320", "S3_high"),
        _s3_fig("M_400", "Dial-400", "S3_high"),
    ]

    spec = {
        "task": "task40",
        "rubric": "v6",
        "profile": "pairs",
        "call": "top_k",
        "k": 1,
        "members": {
            name: {
                "truth": V_truth[name],
                "golden": V_gold[name],
                "family": V_family[name],
                "routes": {
                    "direct": V_direct[name],
                    "rigorous": V_rigorous[name],
                },
            }
            for name in DIALS
        },
        "steps": {
            "Step1": {
                "title": "FY2027 Active Dual-Team Adopters via Simultaneous Binary Game Equilibrium",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "FY2027 Paid Automation Flat-Pack Upgrade Rate via Two-Error Metered Tariff Inversion",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2027 Paid-Year Billed-Seat Expansion Multiplier via Two-Sided (S, s) Renewal PDE",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "Dial-240",
                "said_out_loud": "Product Ops and Data Engineering make simultaneous complementary adoption decisions with correlated workspace shocks and multiple equilibria, so lifting Data Engineering to 600 cascades into Product Ops.",
                "steps_left": 4,
                "precedents": ["L28", "N30"],
                "sides": {"over": combine_margin_m(A_over, P_gold, M_gold)},
                "one_fact_shortcut": {
                    "members": combine_margin_m(A_ofs, P_gold, M_gold),
                    "figures": {f"A_{int(DIAL_Q[m])}": A_ofs[m] for m in DIALS},
                },
            },
            "S2": {
                "axis": "what",
                "opens": "Dial-400",
                "said_out_loud": "Monthly metered runs are observed with execution noise over a kinked two-block tariff, so latent unconstrained demand and elasticity must be inverted from the two-error panel likelihood before scoring rational flat-pack upgrade surplus.",
                "steps_left": 4,
                "precedents": ["L08", "N35"],
                "sides": {"over": combine_margin_m(A_gold, P_over, M_gold)},
                "one_fact_shortcut": {
                    "members": combine_margin_m(A_gold, P_ofs, M_gold),
                    "figures": {f"P_{int(DIAL_Q[m])}": P_ofs[m] for m in DIALS},
                },
            },
            "S3": {
                "axis": "when",
                "opens": "Dial-240",
                "said_out_loud": "Contracted seat amendments follow a two-sided (S, s) inaction band driven by unobserved drifted Brownian utilization, so FY2027 seat expansion from each dial's entry utilization must be propagated through the 12-month renewal PDE.",
                "steps_left": 4,
                "precedents": ["L01", "N01"],
                "sides": {"over": combine_margin_m(A_gold, P_gold, M_over)},
                "one_fact_shortcut": {
                    "members": combine_margin_m(A_gold, P_gold, M_ofs),
                    "figures": {f"M_{int(DIAL_Q[m])}": M_ofs[m] for m in DIALS},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Cross-department excluded-covariate quartile lift on Product Ops adoption (Step 1) alongside kink-band density excess (Step 2) and inter-amendment waiting-time CV (Step 3)",
            "observes_target": False,
            "truth": emp_x2_lift,
            "golden": gold_x2_lift,
            "rivals": {
                "bivariate_probit": bv_x2_lift,
                "independent_probit": 0.0,
            },
        },
        "run_routes": {
            "generous": V_generous,
            "calibrated": {"none": "No shipped file observes the FY2027 decoupled Ops-only quota equilibrium, the new CAD 150 flat-pack conversion regime, or the 12-month post-upgrade expansion from shifted entry utilization."},
            "hedge": V_hedge,
            "cutoff": V_cutoff,
            "cutoff:loose_20": V_cutoff_lo,
        },
        "figures": figures,
    }
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
