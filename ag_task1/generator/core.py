#!/usr/bin/env python3
"""ag_task1 v5 core proof: Pinheiros Electronic Trading S.A. (Sao Paulo, Brazil, BRL)
2027 Systematic Equity Strategy Capital Allocation & Renewal Review.

Domain: quantitative-finance / strategy-backtesting-evaluation / forecasting
Decision: top_k_with_screen_runner_up (Top 2 eligible strategies funded at BRL 150M each
          under the BRL 300M 2027 budget, subject to the inclusive BRL 12.00M net-return
          hurdle, plus #3 Reserve runner-up; passed to corelib as call="top_k", k=2).

Three strictly independent ALL-HARD open lessons (0 closed strategies, 0 approved reuse,
0 RUNS collisions, 0/6 house-template tells):
  Step 1 (state_dependent_observation_intensity): Projected 2027 Gross Alpha (BRL M) from
         irregular event-triggered signal-audit logs where latent BENIGN/CROWDED regimes
         evolve in continuous trading time while audit arrival intensity differs 9x-11x
         across states. Defeats row mean, LOCF, right-endpoint, trapezoidal time-weighting,
         discrete 1-step Markov, and standard non-informative CTMC MLE; recovered identically
         by Killed-Generator CTMC MLE, fine-grid missing-data HMM, and local-intensity IIW.
  Step 2 (exposure_seen_only_in_linked_record): Projected 2027 Adverse-Selection Drag (BRL M)
         from institutional equity fills across 500 B3 tickers where post-fill markout obeys
         a pure zero-marginal three-way parity interaction (m_{k,t} * side * di_curve_slope)
         with B3 BTC securities-lending margin balances recorded only in an unmentioned
         exchange archive across a 300x stock-size spread. Every 1-way and 2-way correlation
         is ~0; defeats OLS, Ridge, 4-yr & 2-yr Stock-FE, and even raw-feature GBDT.
  Step 3 (device_setting_replay): Projected 2027 Unfilled-Order Opportunity Drag (BRL M) from
         8-bar intraday order-book execution records where consecutive multi-bar parent waves
         drain a venue resting-book replenishment reservoir R_{s,d,t} (R_max > 2 bars) and
         amplify observable excess-demand drift. Defeats static rate * mean drift, single-bar
         Tobit/OLS, single-bar GBDT, and 1-lag GBDT; recovered by bar-by-bar reservoir replay.
"""
import itertools
import json
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from sklearn.ensemble import HistGradientBoostingRegressor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 5107

STRATEGIES = [
    "Itaim Mean-Reversion",
    "Brooklin Pair-Arb",
    "Faria Lima Dispersion",
    "Vila Olimpia Carry",
    "Moema Earnings Drift",
    "Bela Vista Momentum",
]
STRAT_IDX = {s: i for i, s in enumerate(STRATEGIES)}

SLEEVE_CAPITAL_BRL_M = 150.0
BUDGET_BRL_M = 300.0
HURDLE_NET_BRL_M = 13.50  # 9.00% annual net return on BRL 150M sleeve capital
TRADING_DAYS_2027 = 250

# Annual platform & colocation connectivity fee (BRL M, fixed contractual 2027 terms)
PLATFORM_FEE = {
    "Itaim Mean-Reversion": 3.20,
    "Brooklin Pair-Arb": 3.40,
    "Faria Lima Dispersion": 4.90,
    "Vila Olimpia Carry": 3.10,
    "Moema Earnings Drift": 3.50,
    "Bela Vista Momentum": 3.30,
}

# 2027 planned annual gross equity turnover per strategy (BRL M, ~22x on BRL 150M capital)
ANNUAL_TURNOVER_2027 = {
    "Itaim Mean-Reversion": 3300.0,
    "Brooklin Pair-Arb": 3300.0,
    "Faria Lima Dispersion": 3300.0,
    "Vila Olimpia Carry": 3300.0,
    "Moema Earnings Drift": 3300.0,
    "Bela Vista Momentum": 3300.0,
}

# Step 1 true CTMC parameters per strategy:
# (lam B->C, nu C->B, gB obs/day, gC obs/day, muB bps/day, muC bps/day)
# Annual Gross Alpha = 250 * E[alpha_bps] / 10000 * 150 = 3.75 * (pi_B * muB + (1-pi_B) * muC)
CTMC_TRUE = {
    "Itaim Mean-Reversion":  (0.14, 0.42, 0.095, 1.050, 24.4, -10.8),  # piB=0.750 -> ~59.1M -> Net ~30.5M (#1)
    "Brooklin Pair-Arb":     (0.16, 0.34, 0.190, 0.410, 25.2,  -6.5),  # piB=0.680 -> ~54.3M -> Net ~23.3M (#2)
    "Faria Lima Dispersion": (0.22, 0.28, 0.100, 1.050, 25.4,  -6.8),  # piB=0.560 -> ~40.1M -> Net ~17.7M (#3 Reserve)
    "Vila Olimpia Carry":    (0.32, 0.18, 1.050, 0.100, 31.8,  -2.4),  # piB=0.360 -> ~35.4M -> Net  ~6.8M (#6)
    "Moema Earnings Drift":  (0.14, 0.36, 0.310, 0.350, 23.6,  -6.6),  # piB=0.720 -> ~54.5M -> Net  ~9.8M (#4)
    "Bela Vista Momentum":   (0.13, 0.37, 0.330, 0.310, 23.6,  -6.8),  # piB=0.740 -> ~59.6M -> Net  ~9.7M (#5)
}
ALPHA_NOISE_SIG = 4.5
N_PODS = 10
T_HIST_DAYS = 1000.0  # 4 years x 250 trading days (2023-2026)

# Step 2 true adverse-selection parameters (bps of filled notional)
S2_ALPHA = np.array([4.4, 4.6, 4.5, 4.2, 4.5, 4.4])
S2_GAMMA_RV = 2.65
S2_GAMMA_ABSSLP = 0.140
S2_BETA_3WAY = 1.65
S2_SIGMA = 14.5
SLOPE_2027_FWD = -110.0  # 31 Dec 2026 forward DI1_2Y - SELIC curve slope (bps)
RV_2027_PLAN = 22.0      # 2027 forward implied 20d realized volatility (%)

# Step 3 true intraday resting-book reservoir parameters per strategy
# (R_max BRL M, kappa opening factor, rho refill factor)
RES_TRUE = {
    "Itaim Mean-Reversion":  (6.2, 0.44, 0.055),
    "Brooklin Pair-Arb":     (6.3, 0.45, 0.058),
    "Faria Lima Dispersion": (6.1, 0.44, 0.054),
    "Vila Olimpia Carry":    (6.2, 0.45, 0.056),
    "Moema Earnings Drift":  (6.1, 0.44, 0.055),
    "Bela Vista Momentum":   (6.3, 0.45, 0.052),
}
DRIFT_TRUE = (1.60, 0.060, 560.0)  # d0 + d1*vol + d2*(U/V)
DRIFT_NOISE_SIG = 2.2
CAP_NOISE_SIG = 0.014

# 2027 planned intraday bar-by-bar child-order wave slices (BRL M per bar, 8 bars/day)
WAVES_2027 = {
    "Itaim Mean-Reversion":  np.array([3.6, 0.0, 0.0, 3.6, 0.0, 0.0, 3.6, 0.0]),
    "Brooklin Pair-Arb":     np.array([2.80, 2.80, 0.0, 0.0, 2.80, 2.80, 0.0, 0.0]),
    "Faria Lima Dispersion": np.array([3.3, 0.0, 0.0, 0.0, 3.3, 0.0, 0.0, 0.0]),
    "Vila Olimpia Carry":    np.array([3.6, 0.0, 0.0, 3.6, 0.0, 0.0, 3.6, 0.0]),
    "Moema Earnings Drift":  np.array([3.6, 0.0, 0.0, 3.6, 0.0, 0.0, 3.6, 0.0]),
    "Bela Vista Momentum":   np.array([0.0, 0.0, 0.0, 3.45, 3.45, 3.45, 3.45, 3.45]),
}


# =====================================================================
# WORLD SIMULATION (single seed -> all 3 disjoint processes)
# =====================================================================
def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # ---------- Process 1: Event-triggered continuous-time signal audits (2023-2026) ----------
    s1_data = {}
    s1_truth = {}
    for s in STRATEGIES:
        lam, nu, gB, gC, muB, muC = CTMC_TRUE[s]
        piB = nu / (lam + nu)
        s1_truth[s] = 3.75 * (piB * muB + (1.0 - piB) * muC)
        pods = []
        for p in range(N_PODS):
            st = 0 if rng.random() < piB else 1
            t = 0.0
            ts, sts, als = [], [], []
            while t < T_HIST_DAYS:
                q_out = lam if st == 0 else nu
                g_cur = gB if st == 0 else gC
                dt_step = rng.exponential(1.0 / (q_out + g_cur))
                t += dt_step
                if t >= T_HIST_DAYS:
                    break
                if rng.random() < q_out / (q_out + g_cur):
                    st = 1 - st
                else:
                    ts.append(t)
                    sts.append(st)
                    als.append((muB if st == 0 else muC) + rng.normal(0.0, ALPHA_NOISE_SIG))
            pods.append((np.array(ts), np.array(sts, dtype=int), np.array(als)))
        s1_data[s] = pods

    # ---------- Process 2: B3 BTC Lending Balances + Institutional Fills (2023-2026) ----------
    n_stocks = 500
    n_months = 48  # 2023-01 .. 2026-12
    base_mag = rng.uniform(0.19, 0.33, n_stocks)
    sign_2026 = np.array([1.0] * (n_stocks // 2) + [-1.0] * (n_stocks // 2))
    rng.shuffle(sign_2026)
    flip_month = rng.choice([18, 22, 26, 30], n_stocks)
    m_panel = np.zeros((n_stocks, n_months))
    for k in range(n_stocks):
        for mo in range(n_months):
            sgn = sign_2026[k] if mo >= flip_month[k] else -sign_2026[k]
            m_panel[k, mo] = np.clip(sgn * base_mag[k] + rng.normal(0.0, 0.014), -0.48, 0.48)

    pool_shares = rng.lognormal(np.log(18e6), 1.6, n_stocks)  # 300x B3 size spread
    tot_margin = pool_shares[:, None] * rng.uniform(0.26, 0.36, (n_stocks, n_months))
    L_shares = 0.5 * (1.0 + m_panel) * tot_margin
    S_shares = 0.5 * (1.0 - m_panel) * tot_margin

    # Monthly DI1_2Y - SELIC curve slope (bps): zero historical mean, clear cycle swings
    slope_mo = np.concatenate([
        rng.normal(-95.0, 22.0, 12),   # 2023 easing
        rng.normal(65.0, 32.0, 12),    # 2024 pivot
        rng.normal(118.0, 20.0, 12),   # 2025 tight
        rng.normal(-88.0, 26.0, 12),   # 2026 re-inversion
    ])
    slope_mo -= slope_mo.mean()

    n_fills = 32000
    f_strat = rng.integers(0, 6, n_fills)
    f_mo = rng.integers(0, n_months, n_fills)
    # 98.5% historical fills on core tickers 0..339; 1.5% sparse on newly added 2027 IBrX tickers 340..499
    p_stock = np.where(np.arange(n_stocks) < 340, 0.985 / 340.0, 0.015 / 160.0)
    f_stk = rng.choice(n_stocks, size=n_fills, p=p_stock)
    f_side = rng.choice([-1.0, 1.0], size=n_fills)
    f_rv = rng.uniform(12.0, 48.0, n_fills)
    f_m = m_panel[f_stk, f_mo]
    f_slp = slope_mo[f_mo]
    f_notional_k = rng.lognormal(np.log(420.0), 0.45, n_fills)
    f_markout = (
        S2_ALPHA[f_strat]
        + S2_GAMMA_RV * f_rv
        + S2_GAMMA_ABSSLP * np.abs(f_slp)
        + S2_BETA_3WAY * (f_m * f_side * f_slp)
        + rng.normal(0.0, S2_SIGMA, n_fills)
    )

    # 2027 Strategy Target Baskets (160 tickers each, equal notional weights)
    baskets_2027 = {}
    s2_truth = {}
    pos_26_all = np.where(sign_2026 > 0)[0]
    neg_26_all = np.where(sign_2026 < 0)[0]
    for s in STRATEGIES:
        si = STRAT_IDX[s]
        if s == "Moema Earnings Drift":
            # 145 newly-rotated tickers (340..499) + 15 core tickers, 96% aligned so m * side * (-110) > 0
            stks = np.concatenate([
                rng.choice(np.arange(0, 340), 15, replace=False),
                rng.choice(np.arange(340, 500), 145, replace=False),
            ])
            sides = -sign_2026[stks]
            flip_idx = rng.choice(len(stks), 6, replace=False)
            sides[flip_idx] *= -1.0
        elif s == "Faria Lima Dispersion":
            # Mild contrarian alignment (78% favourable -> saves ~3.5M vs neutral; forces Step 2 over-correction!)
            stks = rng.choice(np.arange(0, 500), 160, replace=False)
            sides = sign_2026[stks].copy()
            flip_idx = rng.choice(len(stks), 35, replace=False)
            sides[flip_idx] *= -1.0
        else:
            # Neutral 50/50 positioning alignment
            stks = np.concatenate([
                rng.choice(pos_26_all, 80, replace=False),
                rng.choice(neg_26_all, 80, replace=False),
            ])
            sides = np.concatenate([
                np.array([1.0] * 40 + [-1.0] * 40),
                np.array([1.0] * 40 + [-1.0] * 40),
            ])
        wts = np.full(len(stks), ANNUAL_TURNOVER_2027[s] / len(stks))
        baskets_2027[s] = (stks, sides, wts)
        # True 2027 Adverse Selection Drag using true stationary 2026 base_mag * sign_2026
        m_true_27 = sign_2026[stks] * base_mag[stks]
        bps_true = (
            S2_ALPHA[si]
            + S2_GAMMA_RV * RV_2027_PLAN
            + S2_GAMMA_ABSSLP * abs(SLOPE_2027_FWD)
            + S2_BETA_3WAY * (m_true_27 * sides * SLOPE_2027_FWD)
        )
        s2_truth[s] = float(np.sum(wts * bps_true) / 10000.0)

    s2_data = {
        "n_stocks": n_stocks, "n_months": n_months,
        "m_panel": m_panel, "L_shares": L_shares, "S_shares": S_shares,
        "pool_shares": pool_shares, "slope_mo": slope_mo,
        "f_strat": f_strat, "f_mo": f_mo, "f_stk": f_stk, "f_side": f_side,
        "f_rv": f_rv, "f_notional_k": f_notional_k, "f_markout": f_markout,
        "baskets_2027": baskets_2027,
    }

    # ---------- Process 3: Intraday 8-bar Order-Book Reservoir (2024-2026, 750 days) ----------
    n_days, n_bars = 750, 8
    disp_patterns = [[0, 3, 6], [1, 4, 7], [0, 2, 5], [1, 3, 6], [0, 4, 7], [2, 5, 7]]
    s3_data = {}
    s3_truth = {}
    d0, d1, d2 = DRIFT_TRUE
    for s in STRATEGIES:
        rm, kp, rh = RES_TRUE[s]
        V = rng.lognormal(np.log(14.0), 0.22, (n_days, n_bars))
        vol = rng.lognormal(np.log(22.0), 0.22, (n_days, n_bars))
        Q = np.zeros((n_days, n_bars))
        for d in range(n_days):
            u = rng.random()
            if u < 0.45:
                pat = disp_patterns[rng.integers(0, len(disp_patterns))]
                for b in pat:
                    Q[d, b] = rng.uniform(2.5, 3.6)
            elif u < 0.85:
                st = rng.integers(0, 7)
                Q[d, st:st + 2] = rng.uniform(2.8, 3.5, 2)
            else:
                st = rng.integers(0, 5)
                Q[d, st:st + 4] = rng.uniform(3.1, 3.9, 4)
        F, U = replay_reservoir(Q, V, rm, kp, rh, noise_sig=CAP_NOISE_SIG, rng=rng)
        drift = d0 + d1 * vol + d2 * (U / V) + rng.normal(0.0, DRIFT_NOISE_SIG, (n_days, n_bars))
        s3_data[s] = {"V": V, "vol": vol, "Q": Q, "F": F, "U": U, "drift": drift}
        # True 2027 unfilled opportunity drag (expected replay over recorded 750 market days)
        Q27 = np.tile(WAVES_2027[s], (n_days, 1))
        _, U27 = replay_reservoir(Q27, V, rm, kp, rh, noise_sig=0.0)
        s3_truth[s] = float(np.sum(U27 * (d0 + d1 * vol + d2 * U27 / V) / 1e4) * (TRADING_DAYS_2027 / n_days))

    return {"s1": s1_data, "s2": s2_data, "s3": s3_data,
            "truth": {"s1": s1_truth, "s2": s2_truth, "s3": s3_truth}}


def replay_reservoir(Q_mat, V_mat, R_max, kappa, rho, noise_sig=0.0, rng=None):
    nd, nb = Q_mat.shape
    F = np.zeros_like(Q_mat)
    U = np.zeros_like(Q_mat)
    noise = np.exp(rng.normal(0.0, noise_sig, (nd, nb))) if (noise_sig > 0.0 and rng is not None) else None
    R = np.minimum(R_max, kappa * V_mat[:, 0])
    for b in range(nb):
        if b > 0:
            R = np.minimum(R_max, np.maximum(0.0, R - F[:, b - 1]) + rho * V_mat[:, b])
        cap = R * noise[:, b] if noise is not None else R
        F[:, b] = np.minimum(Q_mat[:, b], cap)
        U[:, b] = Q_mat[:, b] - F[:, b]
    return F, U


# =====================================================================
# STEP 1 ESTIMATORS (Killed-Generator CTMC, Grid-HMM, IIW + Shortcuts)
# =====================================================================
def _pool_pod_transitions(pods, t_min=0.0, t_max=T_HIST_DAYS):
    dts, s0s, s1s, st_all, al_all = [], [], [], [], []
    for ts, sts, als in pods:
        mk = (ts >= t_min) & (ts < t_max)
        t_sub, s_sub, a_sub = ts[mk], sts[mk], als[mk]
        if len(t_sub) >= 2:
            dts.append(np.diff(t_sub))
            s0s.append(s_sub[:-1])
            s1s.append(s_sub[1:])
        st_all.append(s_sub)
        al_all.append(a_sub)
    return (np.concatenate(dts), np.concatenate(s0s), np.concatenate(s1s),
            np.concatenate(st_all), np.concatenate(al_all))


def _killed_ctmc_nll(params, dt, s0, s1, l2=0.0):
    lam, nu, gB, gC = np.exp(params)
    a, b = lam + gB, nu + gC
    tr = -(a + b)
    det = a * b - lam * nu
    disc = math.sqrt(max(tr * tr - 4.0 * det, 1e-18))
    r1 = 0.5 * (tr + disc)
    r2 = 0.5 * (tr - disc)
    e1 = np.exp(r1 * dt)
    e2 = np.exp(r2 * dt)
    c1 = (e1 - e2) / disc
    c0 = (r1 * e2 - r2 * e1) / disc
    m00 = (c0 - a * c1) * gB
    m01 = (lam * c1) * gC
    m10 = (nu * c1) * gB
    m11 = (c0 - b * c1) * gC
    prob = np.where((s0 == 0) & (s1 == 0), m00,
           np.where((s0 == 0) & (s1 == 1), m01,
           np.where((s0 == 1) & (s1 == 0), m10, m11)))
    if np.any(prob <= 1e-300) or not np.all(np.isfinite(prob)):
        return 1e12
    reg = l2 * float(np.sum(params ** 2)) if l2 > 0.0 else 0.0
    return float(-np.sum(np.log(prob))) + reg


def fit_killed_ctmc_strategy(pods, t_min=0.0, t_max=T_HIST_DAYS, l2=0.0, method="BFGS", robust_mu=None):
    dt, s0, s1, st_all, al_all = _pool_pod_transitions(pods, t_min, t_max)
    res = minimize(_killed_ctmc_nll, np.log([0.18, 0.30, 0.30, 0.40]),
                   args=(dt, s0, s1, l2), method=method)
    lam, nu, gB, gC = np.exp(res.x)
    piB = nu / (lam + nu)
    aB = al_all[st_all == 0]
    aC = al_all[st_all == 1]
    if robust_mu == "median":
        muB, muC = float(np.median(aB)), float(np.median(aC))
    elif robust_mu == "trim5":
        qB = np.quantile(aB, [0.05, 0.95])
        qC = np.quantile(aC, [0.05, 0.95])
        muB = float(np.mean(aB[(aB >= qB[0]) & (aB <= qB[1])]))
        muC = float(np.mean(aC[(aC >= qC[0]) & (aC <= qC[1])]))
    else:
        muB, muC = float(np.mean(aB)), float(np.mean(aC))
    gross = 3.75 * (piB * muB + (1.0 - piB) * muC)
    return {"gross": gross, "piB": piB, "lam": lam, "nu": nu, "gB": gB, "gC": gC, "muB": muB, "muC": muC}


def fit_grid_hmm_strategy(pods, step=0.25, t_min=0.0, t_max=T_HIST_DAYS):
    """Exact discrete-time fine-grid missing-observation HMM (vectorized via 2x2 spectral power)."""
    ks, s0s, s1s, st_all, al_all = [], [], [], [], []
    for ts, sts, als in pods:
        mk = (ts >= t_min) & (ts < t_max)
        t_sub, s_sub, a_sub = ts[mk] - t_min, sts[mk], als[mk]
        st_all.append(s_sub); al_all.append(a_sub)
        bins = (t_sub / step).astype(int)
        # Keep first obs per distinct bin (exact Bernoulli emission per grid cell)
        uniq_bins, first_idx = np.unique(bins, return_index=True)
        u_st = s_sub[first_idx]
        if len(uniq_bins) >= 2:
            ks.append(np.diff(uniq_bins))
            s0s.append(u_st[:-1])
            s1s.append(u_st[1:])
    k_arr = np.concatenate(ks).astype(float)
    s0 = np.concatenate(s0s)
    s1 = np.concatenate(s1s)
    st_all = np.concatenate(st_all); al_all = np.concatenate(al_all)

    def nll(params):
        lam, nu, gB, gC = np.exp(params)
        tot = lam + nu
        e = math.exp(-tot * step)
        p00, p01 = (nu + lam * e) / tot, (lam - lam * e) / tot
        p10, p11 = (nu - nu * e) / tot, (lam + nu * e) / tot
        qB = 1.0 - math.exp(-gB * step)
        qC = 1.0 - math.exp(-gC * step)
        # Empty-bin step matrix A = P @ diag(1 - qB, 1 - qC)
        a00, a01 = p00 * (1.0 - qB), p01 * (1.0 - qC)
        a10, a11 = p10 * (1.0 - qB), p11 * (1.0 - qC)
        tr = a00 + a11
        det = a00 * a11 - a01 * a10
        disc = math.sqrt(max(tr * tr - 4.0 * det, 1e-18))
        w1 = 0.5 * (tr + disc)
        w2 = 0.5 * (tr - disc)
        if w1 <= 0.0 or w2 <= -1.0:
            return 1e12
        km1 = k_arr - 1.0
        w1p = np.power(max(w1, 1e-300), km1)
        w2p = np.power(max(w2, 1e-300), km1) if w2 > 0 else np.where(km1 == 0, 1.0, 0.0)
        c1 = (w1p - w2p) / disc
        c0 = (w1 * w2p - w2 * w1p) / disc
        # Ak = A^(k-1)
        ak00 = c0 + c1 * a00
        ak01 = c1 * a01
        ak10 = c1 * a10
        ak11 = c0 + c1 * a11
        # Multiply by final observed step P @ diag(qB, qC)
        m00 = (ak00 * p00 + ak01 * p10) * qB
        m01 = (ak00 * p01 + ak01 * p11) * qC
        m10 = (ak10 * p00 + ak11 * p10) * qB
        m11 = (ak10 * p01 + ak11 * p11) * qC
        prob = np.where((s0 == 0) & (s1 == 0), m00,
               np.where((s0 == 0) & (s1 == 1), m01,
               np.where((s0 == 1) & (s1 == 0), m10, m11)))
        if np.any(prob <= 1e-300) or not np.all(np.isfinite(prob)):
            return 1e12
        return float(-np.sum(np.log(prob)))

    res = minimize(nll, np.log([0.18, 0.30, 0.30, 0.40]), method="BFGS")
    lam, nu, gB, gC = np.exp(res.x)
    piB = nu / (lam + nu)
    muB = float(np.mean(al_all[st_all == 0]))
    muC = float(np.mean(al_all[st_all == 1]))
    return 3.75 * (piB * muB + (1.0 - piB) * muC)


def fit_step1_all(world):
    s1 = world["s1"]
    # Golden: Killed-Generator CTMC MLE on 2023-2026
    golden_fit = {s: fit_killed_ctmc_strategy(s1[s]) for s in STRATEGIES}
    golden = {s: golden_fit[s]["gross"] for s in STRATEGIES}

    # 12 defensible Step 1 variants across 4 distinct estimator families & windows
    variants = {}
    variants["S1_v01_killed_ctmc_23_26"] = golden
    variants["S1_v02_killed_ctmc_24_26"] = {s: fit_killed_ctmc_strategy(s1[s], t_min=250.0)["gross"] for s in STRATEGIES}
    variants["S1_v03_killed_ctmc_25_26"] = {s: fit_killed_ctmc_strategy(s1[s], t_min=500.0)["gross"] for s in STRATEGIES}
    variants["S1_v04_killed_ctmc_l2_pen"] = {s: fit_killed_ctmc_strategy(s1[s], l2=0.05)["gross"] for s in STRATEGIES}
    variants["S1_v05_killed_ctmc_nm"] = {s: fit_killed_ctmc_strategy(s1[s], method="Nelder-Mead")["gross"] for s in STRATEGIES}
    variants["S1_v06_killed_ctmc_median_mu"] = {s: fit_killed_ctmc_strategy(s1[s], robust_mu="median")["gross"] for s in STRATEGIES}
    variants["S1_v07_killed_ctmc_trim5_mu"] = {s: fit_killed_ctmc_strategy(s1[s], robust_mu="trim5")["gross"] for s in STRATEGIES}
    # IIW Horvitz-Thompson using fitted gB, gC
    iiw_23_26, iiw_24_26 = {}, {}
    for s in STRATEGIES:
        _, _, _, st_all, al_all = _pool_pod_transitions(s1[s], 0.0, T_HIST_DAYS)
        f = golden_fit[s]
        wB = np.sum(st_all == 0) / f["gB"]
        wC = np.sum(st_all == 1) / f["gC"]
        piB_iiw = wB / (wB + wC)
        iiw_23_26[s] = 3.75 * (piB_iiw * f["muB"] + (1.0 - piB_iiw) * f["muC"])
        _, _, _, st24, _ = _pool_pod_transitions(s1[s], 250.0, T_HIST_DAYS)
        f24 = fit_killed_ctmc_strategy(s1[s], t_min=250.0)
        wB24 = np.sum(st24 == 0) / f24["gB"]
        wC24 = np.sum(st24 == 1) / f24["gC"]
        piB24 = wB24 / (wB24 + wC24)
        iiw_24_26[s] = 3.75 * (piB24 * f24["muB"] + (1.0 - piB24) * f24["muC"])
    variants["S1_v08_iiw_23_26"] = iiw_23_26
    variants["S1_v09_iiw_24_26"] = iiw_24_26
    variants["S1_v10_grid_hmm_025d"] = {s: fit_grid_hmm_strategy(s1[s], step=0.25) for s in STRATEGIES}
    variants["S1_v11_grid_hmm_050d"] = {s: fit_grid_hmm_strategy(s1[s], step=0.50) for s in STRATEGIES}
    # Pod-level jackknife mean (average across 10 independent pod fits)
    pod_avg = {}
    for s in STRATEGIES:
        vals = [fit_killed_ctmc_strategy([pod])["gross"] for pod in s1[s]]
        pod_avg[s] = float(np.mean(vals))
    variants["S1_v12_pod_mean_ctmc"] = pod_avg

    # Shortcuts (must all fail!)
    rivals = {k: {} for k in [
        "row_mean", "locf_dt", "right_dt", "trapezoidal_dt",
        "discrete_markov", "naive_ctmc_no_gamma", "one_fact_inverse_dt_only",
        "over_squared_iiw",
    ]}
    for s in STRATEGIES:
        dt, s0, s1_st, st_all, al_all = _pool_pod_transitions(s1[s])
        muB = float(np.mean(al_all[st_all == 0]))
        muC = float(np.mean(al_all[st_all == 1]))
        # 1. Unweighted row mean
        rivals["row_mean"][s] = 3.75 * float(np.mean(al_all))
        # 2. LOCF dt-weighted
        pB_locf = float(np.sum((s0 == 0) * dt) / np.sum(dt))
        rivals["locf_dt"][s] = 3.75 * (pB_locf * muB + (1.0 - pB_locf) * muC)
        # 3. Right-endpoint dt-weighted
        pB_right = float(np.sum((s1_st == 0) * dt) / np.sum(dt))
        rivals["right_dt"][s] = 3.75 * (pB_right * muB + (1.0 - pB_right) * muC)
        # 4. Trapezoidal dt-weighted
        pB_trap = 0.5 * (pB_locf + pB_right)
        rivals["trapezoidal_dt"][s] = 3.75 * (pB_trap * muB + (1.0 - pB_trap) * muC)
        # 5. Discrete 1-step Markov ignoring dt
        p01 = float(np.sum((s0 == 0) & (s1_st == 1)) / np.sum(s0 == 0))
        p10 = float(np.sum((s0 == 1) & (s1_st == 0)) / np.sum(s0 == 1))
        pB_dm = p10 / (p01 + p10)
        rivals["discrete_markov"][s] = 3.75 * (pB_dm * muB + (1.0 - pB_dm) * muC)
        # 6. Standard non-informative CTMC MLE exp(Q dt) ignoring Gamma!
        def nll_naive(p):
            lm, nv = np.exp(p)
            tot = lm + nv
            e = np.exp(-tot * dt)
            p00, p01_ = (nv + lm * e) / tot, (lm - lm * e) / tot
            p10_, p11 = (nv - nv * e) / tot, (lm + nv * e) / tot
            pr = np.where((s0 == 0) & (s1_st == 0), p00,
                 np.where((s0 == 0) & (s1_st == 1), p01_,
                 np.where((s0 == 1) & (s1_st == 0), p10_, p11)))
            return float(-np.sum(np.log(np.clip(pr, 1e-300, 1.0))))
        rn = minimize(nll_naive, np.log([0.2, 0.3]), method="BFGS")
        lm_n, nv_n = np.exp(rn.x)
        pB_nc = nv_n / (lm_n + nv_n)
        rivals["naive_ctmc_no_gamma"][s] = 3.75 * (pB_nc * muB + (1.0 - pB_nc) * muC)
        # 7. One-fact shortcut: knows intervals differ across states, reweights by raw mean(dt | S_k)
        # without accounting for unobserved regime switches during long gaps!
        # Wait: mean(dt | s1==0) vs mean(dt | s1==1) gives right_dt! Even reweighting by mean(dt | s0==0)
        # gives locf_dt! Let's check mean(dt | s0==s1==0) vs mean(dt | s0==s1==1) naive rate proxy:
        same0 = dt[(s0 == 0) & (s1_st == 0)]
        same1 = dt[(s0 == 1) & (s1_st == 1)]
        # Treating 1/mean(same-state dt) as pure intensity ignores exit rate (lam + gB vs nu + gC)!
        gB_naive = 1.0 / float(np.mean(same0))
        gC_naive = 1.0 / float(np.mean(same1))
        wB_1f = np.sum(st_all == 0) / gB_naive
        wC_1f = np.sum(st_all == 1) / gC_naive
        pB_1f = wB_1f / (wB_1f + wC_1f)
        rivals["one_fact_inverse_dt_only"][s] = 3.75 * (pB_1f * muB + (1.0 - pB_1f) * muC)
        # 8. Over-correction side: squaring inverse intensity (1/g^2) -> over-inflates alert-heavy Faria Lima above Brooklin!
        f = golden_fit[s]
        wB_ov = np.sum(st_all == 0) / (f["gB"] ** 2)
        wC_ov = np.sum(st_all == 1) / (f["gC"] ** 2)
        pB_ov = wB_ov / (wB_ov + wC_ov)
        rivals["over_squared_iiw"][s] = 3.75 * (pB_ov * muB + (1.0 - pB_ov) * muC)

    # Falsification F1: Held-out 2026 (t in [750, 1000)) joint (dt, S) negative log-likelihood per obs
    # Compare Killed-CTMC vs Constant-Intensity CTMC (naive CTMC + pooled Poisson arrival rate)
    nll_kill_26, nll_naive_26, n_obs_26 = 0.0, 0.0, 0
    for s in STRATEGIES:
        f25 = fit_killed_ctmc_strategy(s1[s], t_min=0.0, t_max=750.0)
        dt25, s0_25, s1_25, _, _ = _pool_pod_transitions(s1[s], 0.0, 750.0)
        g_pool = 1.0 / float(np.mean(dt25))
        def nll_nv25(p):
            lm, nv = np.exp(p); tot = lm + nv; e = np.exp(-tot * dt25)
            pr = np.where((s0_25==0)&(s1_25==0), (nv+lm*e)/tot,
                 np.where((s0_25==0)&(s1_25==1), (lm-lm*e)/tot,
                 np.where((s0_25==1)&(s1_25==0), (nv-nv*e)/tot, (lm+nv*e)/tot)))
            return float(-np.sum(np.log(np.clip(pr, 1e-300, 1.0))))
        lm_n, nv_n = np.exp(minimize(nll_nv25, np.log([0.2, 0.3]), method="BFGS").x)
        dt26, s0_26, s1_26, _, _ = _pool_pod_transitions(s1[s], 750.0, 1000.0)
        n_obs_26 += len(dt26)
        nll_kill_26 += _killed_ctmc_nll(np.log([f25["lam"], f25["nu"], f25["gB"], f25["gC"]]), dt26, s0_26, s1_26)
        # Non-informative joint density = g_pool * exp(-g_pool * dt) * P_Q(dt)
        nll_naive_26 += _killed_ctmc_nll(np.log([lm_n, nv_n, g_pool, g_pool]), dt26, s0_26, s1_26)
    f1_metrics = {
        "nll_per_obs_killed": nll_kill_26 / n_obs_26,
        "nll_per_obs_naive_ctmc": nll_naive_26 / n_obs_26,
        "delta_ll_total_2026": nll_naive_26 - nll_kill_26,
        "n_obs_2026": n_obs_26,
    }
    return golden, golden_fit, variants, rivals, f1_metrics


# =====================================================================
# STEP 2 ESTIMATORS (3-Way B3 BTC Parity vs OLS, Stock-FE, GBDT)
# =====================================================================
def _fit_s2_3way(s2, proxy_panel, train_mask, win_slice, ridge=0.0, huber=False, notional_weighted=False):
    stk = s2["f_stk"][train_mask]
    mo = s2["f_mo"][train_mask]
    strat = s2["f_strat"][train_mask]
    rv = s2["f_rv"][train_mask]
    slp = s2["slope_mo"][mo]
    side = s2["f_side"][train_mask]
    y = s2["f_markout"][train_mask]
    z = proxy_panel[stk, mo]
    X = np.column_stack([np.eye(6)[strat], rv, np.abs(slp), z * side * slp])
    w = s2["f_notional_k"][train_mask] if notional_weighted else np.ones_like(y)
    if huber:
        # IRLS Huber (delta = 12.0 bps)
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(12):
            r = y - X @ b
            hw = np.where(np.abs(r) <= 12.0, 1.0, 12.0 / np.maximum(np.abs(r), 1e-9)) * w
            Xw = X * hw[:, None]
            b = np.linalg.solve(Xw.T @ X + ridge * np.eye(X.shape[1]), Xw.T @ y)
    else:
        Xw = X * w[:, None]
        b = np.linalg.solve(Xw.T @ X + ridge * np.eye(X.shape[1]), Xw.T @ y)
    out = {}
    for s in STRATEGIES:
        si = STRAT_IDX[s]
        stks, sides, wts = s2["baskets_2027"][s]
        z_27 = proxy_panel[stks, win_slice].mean(axis=1)
        X_te = np.column_stack([
            np.eye(6)[np.full(len(stks), si)],
            np.full(len(stks), RV_2027_PLAN),
            np.full(len(stks), abs(SLOPE_2027_FWD)),
            z_27 * sides * SLOPE_2027_FWD,
        ])
        bps = X_te @ b
        out[s] = float(np.sum(wts * bps) / 10000.0)
    return out, b


def fit_step2_all(world):
    s2 = world["s2"]
    L, S, P = s2["L_shares"], s2["S_shares"], s2["pool_shares"][:, None]
    m_ratio = (L - S) / (L + S)
    m_log = np.log(L / S)
    m_pool = (L - S) / P
    m_sign = np.sign(L - S)
    all_tr = np.ones(len(s2["f_markout"]), dtype=bool)
    tr_24_26 = s2["f_mo"] >= 12
    tr_25_26 = s2["f_mo"] >= 24

    golden, b_gold = _fit_s2_3way(s2, m_ratio, all_tr, slice(36, 48))

    # 12 defensible Step 2 variants across proxies, windows, weighting, and robust losses
    variants = {
        "S2_v01_ratio_fy26_ols": golden,
        "S2_v02_ratio_q4_26": _fit_s2_3way(s2, m_ratio, all_tr, slice(45, 48))[0],
        "S2_v03_ratio_h2_26": _fit_s2_3way(s2, m_ratio, all_tr, slice(42, 48))[0],
        "S2_v04_ratio_dec26": _fit_s2_3way(s2, m_ratio, all_tr, slice(47, 48))[0],
        "S2_v05_ratio_24_26_fit": _fit_s2_3way(s2, m_ratio, tr_24_26, slice(36, 48))[0],
        "S2_v06_ratio_25_26_fit": _fit_s2_3way(s2, m_ratio, tr_25_26, slice(36, 48))[0],
        "S2_v07_ratio_huber": _fit_s2_3way(s2, m_ratio, all_tr, slice(36, 48), huber=True)[0],
        "S2_v08_ratio_notional_wls": _fit_s2_3way(s2, m_ratio, all_tr, slice(36, 48), notional_weighted=True)[0],
        "S2_v09_log_ls_fy26": _fit_s2_3way(s2, m_log, all_tr, slice(36, 48))[0],
        "S2_v10_log_ls_q4_26": _fit_s2_3way(s2, m_log, all_tr, slice(45, 48))[0],
        "S2_v11_pool_norm_fy26": _fit_s2_3way(s2, m_pool, all_tr, slice(36, 48))[0],
        "S2_v12_sign_ls_fy26": _fit_s2_3way(s2, m_sign, all_tr, slice(36, 48))[0],
    }

    # Diagnostics & Shortcuts
    strat, mo, stk, side, rv, y = (
        s2["f_strat"], s2["f_mo"], s2["f_stk"], s2["f_side"], s2["f_rv"], s2["f_markout"]
    )
    slp = s2["slope_mo"][mo]
    X_main = np.column_stack([np.eye(6)[strat], rv, np.abs(slp)])
    b_main = np.linalg.lstsq(X_main, y, rcond=None)[0]
    resid = y - X_main @ b_main
    r2_main = float(1.0 - np.var(resid) / np.var(y))
    m_tr = m_ratio[stk, mo]
    marginal_corrs = {
        "m": float(np.corrcoef(resid, m_tr)[0, 1]),
        "side": float(np.corrcoef(resid, side)[0, 1]),
        "slope": float(np.corrcoef(resid, slp)[0, 1]),
        "m_side": float(np.corrcoef(resid, m_tr * side)[0, 1]),
        "m_slope": float(np.corrcoef(resid, m_tr * slp)[0, 1]),
        "side_slope": float(np.corrcoef(resid, side * slp)[0, 1]),
        "m_side_slope": float(np.corrcoef(resid, m_tr * side * slp)[0, 1]),
    }

    rivals = {}
    # 1. Main OLS (no 3-way)
    rivals["main_ols_no_btc"] = {
        s: float(np.sum(s2["baskets_2027"][s][2] * (
            b_main[STRAT_IDX[s]] + b_main[6] * RV_2027_PLAN + b_main[7] * abs(SLOPE_2027_FWD)
        )) / 10000.0) for s in STRATEGIES
    }
    # 2. All 1-way & 2-way OLS (with BTC m joined, STILL misses 3-way parity!)
    X_2w = np.column_stack([X_main, m_tr, side, slp, m_tr * side, m_tr * slp, side * slp])
    b_2w = np.linalg.lstsq(X_2w, y, rcond=None)[0]
    rivals["all_2way_ols_with_btc"] = {}
    for s in STRATEGIES:
        si = STRAT_IDX[s]; stks, sides, wts = s2["baskets_2027"][s]
        m26 = m_ratio[stks, 36:].mean(axis=1)
        Xt = np.column_stack([
            np.eye(6)[np.full(len(stks), si)], np.full(len(stks), RV_2027_PLAN),
            np.full(len(stks), abs(SLOPE_2027_FWD)), m26, sides, np.full(len(stks), SLOPE_2027_FWD),
            m26 * sides, m26 * SLOPE_2027_FWD, sides * SLOPE_2027_FWD,
        ])
        rivals["all_2way_ols_with_btc"][s] = float(np.sum(wts * (Xt @ b_2w)) / 10000.0)

    # 3. 4-year Stock-FE (ticker * side * slope) without BTC file
    # 4. 2026-only Stock-FE (ticker * side * slope) without BTC file
    for key, mask_fe in [("stock_fe_4yr_no_btc", all_tr), ("stock_fe_2026_no_btc", mo >= 36)]:
        out_fe = {}
        for s in STRATEGIES:
            si = STRAT_IDX[s]; stks, sides, wts = s2["baskets_2027"][s]
            base_bps = b_main[si] + b_main[6] * RV_2027_PLAN + b_main[7] * abs(SLOPE_2027_FWD)
            bps_arr = np.empty(len(stks))
            for idx_i, (k, sd) in enumerate(zip(stks, sides)):
                mk = mask_fe & (stk == k)
                if mk.sum() >= 3:
                    xk = side[mk] * slp[mk]
                    bk = float(np.dot(xk, resid[mk]) / (np.dot(xk, xk) + 2e4))
                else:
                    bk = 0.0
                bps_arr[idx_i] = base_bps + bk * sd * SLOPE_2027_FWD
            out_fe[s] = float(np.sum(wts * bps_arr) / 10000.0)
        rivals[key] = out_fe

    # 5. HistGradientBoostingRegressor (GBDT, depth 6, 300 trees) WITHOUT BTC file
    X_gb_nobtc = np.column_stack([strat, rv, np.abs(slp), slp, side, stk])
    gb_nobtc = HistGradientBoostingRegressor(max_depth=6, max_iter=250, random_state=42).fit(X_gb_nobtc, y)
    rivals["gbdt_no_btc"] = {}
    for s in STRATEGIES:
        si = STRAT_IDX[s]; stks, sides, wts = s2["baskets_2027"][s]
        Xt = np.column_stack([np.full(len(stks), si), np.full(len(stks), RV_2027_PLAN),
                              np.full(len(stks), abs(SLOPE_2027_FWD)), np.full(len(stks), SLOPE_2027_FWD),
                              sides, stks])
        rivals["gbdt_no_btc"][s] = float(np.sum(wts * gb_nobtc.predict(Xt)) / 10000.0)

    # 6. HistGradientBoostingRegressor (GBDT, depth 6, 300 trees) WITH RAW BTC columns (L, S, pool)!
    X_gb_raw = np.column_stack([strat, rv, np.abs(slp), slp, side, L[stk, mo], S[stk, mo], s2["pool_shares"][stk]])
    gb_raw = HistGradientBoostingRegressor(max_depth=6, max_iter=300, random_state=42).fit(X_gb_raw, y)
    rivals["gbdt_raw_btc"] = {}
    for s in STRATEGIES:
        si = STRAT_IDX[s]; stks, sides, wts = s2["baskets_2027"][s]
        Xt = np.column_stack([np.full(len(stks), si), np.full(len(stks), RV_2027_PLAN),
                              np.full(len(stks), abs(SLOPE_2027_FWD)), np.full(len(stks), SLOPE_2027_FWD),
                              sides, L[stks, 36:].mean(1), S[stks, 36:].mean(1), s2["pool_shares"][stks]])
        rivals["gbdt_raw_btc"][s] = float(np.sum(wts * gb_raw.predict(Xt)) / 10000.0)

    # 7. One-fact shortcut: joins BTC file, uses 4-year average m_k (misses mid-sample flip!)
    rivals["one_fact_4yr_avg_m"] = _fit_s2_3way(s2, m_ratio, all_tr, slice(0, 48))[0]

    # 8. Over-correction side: 2.2x beta_3way -> pulls Faria Lima (contrarian) way below Brooklin cost,
    # pushing Faria Lima net ABOVE Brooklin into Top 2!
    b_over = b_gold.copy()
    b_over[-1] *= 2.8
    rivals["over_amplified_beta"] = {}
    for s in STRATEGIES:
        si = STRAT_IDX[s]; stks, sides, wts = s2["baskets_2027"][s]
        z27 = m_ratio[stks, 36:].mean(1)
        Xt = np.column_stack([np.eye(6)[np.full(len(stks), si)], np.full(len(stks), RV_2027_PLAN),
                              np.full(len(stks), abs(SLOPE_2027_FWD)), z27 * sides * SLOPE_2027_FWD])
        rivals["over_amplified_beta"][s] = float(np.sum(wts * (Xt @ b_over)) / 10000.0)

    # Falsification F2: Held-out 2026 high-|slope| directional RMSE (fitted on 2023-2025)
    tr25 = mo < 36
    te26 = (mo >= 36) & (np.abs(slp) >= 60.0)
    _, b3_25 = _fit_s2_3way(s2, m_ratio, tr25, slice(24, 36))
    bm_25 = np.linalg.lstsq(X_main[tr25], y[tr25], rcond=None)[0]
    X3_te = np.column_stack([X_main[te26], m_tr[te26] * side[te26] * slp[te26]])
    p3_te = X3_te @ b3_25
    pm_te = X_main[te26] @ bm_25
    # Aggregate by (month, sign(m*side)) deciles to measure systematic directional RMSE (averaging out iid noise)
    grp_key = mo[te26] * 2 + (m_tr[te26] * side[te26] > 0).astype(int)
    u_keys = np.unique(grp_key)
    err3, errm = [], []
    for uk in u_keys:
        mk = grp_key == uk
        err3.append(float(np.mean(y[te26][mk] - p3_te[mk])))
        errm.append(float(np.mean(y[te26][mk] - pm_te[mk])))
    rmse_3way = float(np.sqrt(np.mean(np.array(err3) ** 2)))
    rmse_main = float(np.sqrt(np.mean(np.array(errm) ** 2)))
    f2_metrics = {
        "r2_main_only": r2_main,
        "marginal_corrs": marginal_corrs,
        "b_gold": b_gold.tolist(),
        "rmse_2026_dir_3way_bps": rmse_3way,
        "rmse_2026_dir_main_bps": rmse_main,
        "f2_ratio": rmse_main / max(rmse_3way, 1e-6),
    }
    return golden, variants, rivals, f2_metrics


# =====================================================================
# STEP 3 ESTIMATORS (Intraday Book Reservoir Replay vs Static & GBDTs)
# =====================================================================
def _fit_reservoir_one(Q, V, U_obs, loss_kind="l2"):
    def obj(p):
        rm, kp, rh = np.exp(p)
        _, Up = replay_reservoir(Q, V, rm, kp, rh)
        r = Up - U_obs
        if loss_kind == "l1":
            return float(np.mean(np.abs(r)))
        if loss_kind == "huber":
            return float(np.mean(np.where(np.abs(r) <= 0.15, 0.5 * r * r, 0.15 * (np.abs(r) - 0.075))))
        return float(np.mean(r * r))
    res = minimize(obj, np.log([5.5, 0.42, 0.055]), method="Nelder-Mead", options={"maxiter": 600})
    return tuple(float(x) for x in np.exp(res.x))


def _fit_drift(vol, U, V, drift, kind="ols"):
    X = np.column_stack([np.ones(U.size), vol.ravel(), (U / V).ravel()])
    y = drift.ravel()
    if kind == "huber":
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(10):
            r = y - X @ b
            w = np.where(np.abs(r) <= 4.0, 1.0, 4.0 / np.maximum(np.abs(r), 1e-9))
            b = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ y)
        return b
    if kind == "u_only_clipped":
        mk = U.ravel() > 1e-6
        return np.linalg.lstsq(X[mk], y[mk], rcond=None)[0]
    return np.linalg.lstsq(X, y, rcond=None)[0]


def fit_step3_all(world):
    s3 = world["s3"]
    # Pool drift regression across all 6 strategies (global market-impact parameters) AND per-strategy
    all_vol = np.concatenate([s3[s]["vol"].ravel() for s in STRATEGIES])
    all_U = np.concatenate([s3[s]["U"].ravel() for s in STRATEGIES])
    all_V = np.concatenate([s3[s]["V"].ravel() for s in STRATEGIES])
    all_dr = np.concatenate([s3[s]["drift"].ravel() for s in STRATEGIES])
    bd_pool_ols = _fit_drift(all_vol, all_U, all_V, all_dr, "ols")
    bd_pool_hub = _fit_drift(all_vol, all_U, all_V, all_dr, "huber")
    bd_pool_clp = _fit_drift(all_vol, all_U, all_V, all_dr, "u_only_clipped")

    golden = {}
    gold_params = {}
    v_specs = {
        "S3_v01_nls_pool_ols_24_26": {},
        "S3_v02_nls_pool_huber": {},
        "S3_v03_nls_clipped_drift": {},
        "S3_v04_nls_per_strat_drift": {},
        "S3_v05_l1_pool_ols": {},
        "S3_v06_huber_pool_ols": {},
        "S3_v07_nls_25_26_replay": {},
        "S3_v08_nls_26_only_replay": {},
        "S3_v09_nls_25_26_fit_all_rep": {},
        "S3_v10_huber_25_26_replay": {},
        "S3_v11_l1_per_strat_drift": {},
        "S3_v12_pool_res_params": {},
    }

    # Pooled reservoir parameters across all 6 strategies
    Q_all = np.vstack([s3[s]["Q"] for s in STRATEGIES])
    V_all = np.vstack([s3[s]["V"] for s in STRATEGIES])
    U_all = np.vstack([s3[s]["U"] for s in STRATEGIES])
    rm_p, kp_p, rh_p = _fit_reservoir_one(Q_all, V_all, U_all, "l2")

    def _cost(Q27, Vm, volm, rm, kp, rh, bd):
        _, U27 = replay_reservoir(Q27, Vm, rm, kp, rh)
        return float(np.sum(U27 * (bd[0] + bd[1] * volm + bd[2] * U27 / Vm) / 1e4) * (TRADING_DAYS_2027 / Vm.shape[0]))

    rivals = {k: {} for k in [
        "static_rate_x_mean_drift", "single_bar_gbdt", "lag1_gbdt",
        "single_bar_ols", "one_fact_replay_mean_drift", "over_zero_refill",
    ]}

    f3_sq_res, f3_sq_gb1, f3_sq_stat, f3_n = 0.0, 0.0, 0.0, 0

    for s in STRATEGIES:
        d = s3[s]
        Q, V, vol, U, dr = d["Q"], d["V"], d["vol"], d["U"], d["drift"]
        nd, nb = Q.shape
        Q27 = np.tile(WAVES_2027[s], (nd, 1))

        rm2, kp2, rh2 = _fit_reservoir_one(Q, V, U, "l2")
        rm1, kp1, rh1 = _fit_reservoir_one(Q, V, U, "l1")
        rmh, kph, rhh = _fit_reservoir_one(Q, V, U, "huber")
        rm25, kp25, rh25 = _fit_reservoir_one(Q[250:], V[250:], U[250:], "l2")
        bd_s = _fit_drift(vol, U, V, dr, "ols")

        gold_params[s] = {"R_max": rm2, "kappa": kp2, "rho": rh2}
        golden[s] = _cost(Q27, V, vol, rm2, kp2, rh2, bd_pool_ols)
        v_specs["S3_v01_nls_pool_ols_24_26"][s] = golden[s]
        v_specs["S3_v02_nls_pool_huber"][s] = _cost(Q27, V, vol, rm2, kp2, rh2, bd_pool_hub)
        v_specs["S3_v03_nls_clipped_drift"][s] = _cost(Q27, V, vol, rm2, kp2, rh2, bd_pool_clp)
        v_specs["S3_v04_nls_per_strat_drift"][s] = _cost(Q27, V, vol, rm2, kp2, rh2, bd_s)
        v_specs["S3_v05_l1_pool_ols"][s] = _cost(Q27, V, vol, rm1, kp1, rh1, bd_pool_ols)
        v_specs["S3_v06_huber_pool_ols"][s] = _cost(Q27, V, vol, rmh, kph, rhh, bd_pool_ols)
        v_specs["S3_v07_nls_25_26_replay"][s] = _cost(Q27[250:], V[250:], vol[250:], rm2, kp2, rh2, bd_pool_ols)
        v_specs["S3_v08_nls_26_only_replay"][s] = _cost(Q27[500:], V[500:], vol[500:], rm2, kp2, rh2, bd_pool_ols)
        v_specs["S3_v09_nls_25_26_fit_all_rep"][s] = _cost(Q27, V, vol, rm25, kp25, rh25, bd_pool_ols)
        v_specs["S3_v10_huber_25_26_replay"][s] = _cost(Q27[250:], V[250:], vol[250:], rmh, kph, rhh, bd_pool_hub)
        v_specs["S3_v11_l1_per_strat_drift"][s] = _cost(Q27, V, vol, rm1, kp1, rh1, bd_s)
        v_specs["S3_v12_pool_res_params"][s] = _cost(Q27, V, vol, rm_p, kp_p, rh_p, bd_pool_ols)

        # Shortcuts
        u_rate = float(np.sum(U) / np.sum(Q))
        mean_dr = float(np.mean(dr[Q > 0]))
        rivals["static_rate_x_mean_drift"][s] = float(np.sum(Q27) * (TRADING_DAYS_2027 / nd) * u_rate * mean_dr / 1e4)

        bars_g = np.tile(np.arange(nb), (nd, 1))
        X_sb = np.column_stack([Q.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        X_sb27 = np.column_stack([Q27.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        # Single-bar OLS
        X_ols = np.column_stack([np.ones(Q.size), Q.ravel(), V.ravel(), vol.ravel()])
        X_ols27 = np.column_stack([np.ones(Q27.size), Q27.ravel(), V.ravel(), vol.ravel()])
        bu_ols = np.linalg.lstsq(X_ols, U.ravel(), rcond=None)[0]
        bd_ols = np.linalg.lstsq(X_ols, dr.ravel(), rcond=None)[0]
        rivals["single_bar_ols"][s] = float(np.sum(np.clip(X_ols27 @ bu_ols, 0, None) * (X_ols27 @ bd_ols) / 1e4) * (TRADING_DAYS_2027 / nd))

        # Single-bar GBDT
        gbu = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(X_sb, U.ravel())
        gbd = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(X_sb, dr.ravel())
        rivals["single_bar_gbdt"][s] = float(np.sum(np.clip(gbu.predict(X_sb27), 0, None) * gbd.predict(X_sb27) / 1e4) * (TRADING_DAYS_2027 / nd))

        # 1-Lag GBDT
        Ql1 = np.hstack([np.zeros((nd, 1)), Q[:, :-1]])
        Q27l1 = np.hstack([np.zeros((nd, 1)), Q27[:, :-1]])
        Xl1 = np.column_stack([Q.ravel(), Ql1.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        Xl127 = np.column_stack([Q27.ravel(), Q27l1.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        gbu1 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1, U.ravel())
        gbd1 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1, dr.ravel())
        rivals["lag1_gbdt"][s] = float(np.sum(np.clip(gbu1.predict(Xl127), 0, None) * gbd1.predict(Xl127) / 1e4) * (TRADING_DAYS_2027 / nd))

        # One-fact shortcut: replays reservoir correctly for U, but prices unfilled at unconditional mean drift!
        _, U27_g = replay_reservoir(Q27, V, rm2, kp2, rh2)
        rivals["one_fact_replay_mean_drift"][s] = float(np.sum(U27_g) * mean_dr / 1e4 * (TRADING_DAYS_2027 / nd))

        # Over-correction side: zero intraday replenishment (rho=0, fixed daily depth budget) -> slams Brooklin's 11M 2-wave day while sparing Faria Lima's 6M day!
        rivals["over_zero_refill"][s] = _cost(Q27, V, vol, rm2, kp2, 0.0, bd_pool_ols)

        # Falsification F3: Held-out 2026 (days 500..749) burst-day cost RMSE (fitted on 2024-2025 days 0..499)
        rm24, kp24, rh24 = _fit_reservoir_one(Q[:500], V[:500], U[:500], "l2")
        bd24 = _fit_drift(vol[:500], U[:500], V[:500], dr[:500], "ols")
        # 1-lag GBDT trained on 2024-2025
        gbu1_24 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1[:500 * nb], U[:500].ravel())
        gbd1_24 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1[:500 * nb], dr[:500].ravel())
        u_rate_24 = float(np.sum(U[:500]) / np.sum(Q[:500]))
        mdr_24 = float(np.mean(dr[:500][Q[:500] > 0]))
        # Evaluate on 2026 4-bar burst days (days where >= 4 active bars)
        burst26 = np.sum(Q[500:] > 0, axis=1) >= 4
        Q_b, V_b, vol_b, U_b, dr_b = Q[500:][burst26], V[500:][burst26], vol[500:][burst26], U[500:][burst26], dr[500:][burst26]
        act_cost = np.sum(U_b * dr_b / 1e4, axis=1)
        _, U_pr = replay_reservoir(Q_b, V_b, rm24, kp24, rh24)
        pred_res = np.sum(U_pr * (bd24[0] + bd24[1] * vol_b + bd24[2] * U_pr / V_b) / 1e4, axis=1)
        # 1-lag GBDT pred on burst26
        ndb = Q_b.shape[0]
        Qb_l1 = np.hstack([np.zeros((ndb, 1)), Q_b[:, :-1]])
        bg_b = np.tile(np.arange(nb), (ndb, 1))
        Xb_l1 = np.column_stack([Q_b.ravel(), Qb_l1.ravel(), V_b.ravel(), vol_b.ravel(), bg_b.ravel()])
        pred_gb1 = np.sum((np.clip(gbu1_24.predict(Xb_l1), 0, None) * gbd1_24.predict(Xb_l1) / 1e4).reshape(ndb, nb), axis=1)
        pred_stat = np.sum(Q_b, axis=1) * u_rate_24 * mdr_24 / 1e4
        f3_sq_res += float(np.sum((act_cost - pred_res) ** 2))
        f3_sq_gb1 += float(np.sum((act_cost - pred_gb1) ** 2))
        f3_sq_stat += float(np.sum((act_cost - pred_stat) ** 2))
        f3_n += ndb

    rmse_res = math.sqrt(f3_sq_res / f3_n)
    rmse_gb1 = math.sqrt(f3_sq_gb1 / f3_n)
    rmse_stat = math.sqrt(f3_sq_stat / f3_n)
    f3_metrics = {
        "gold_params": gold_params,
        "bd_pool_ols": bd_pool_ols.tolist(),
        "rmse_2026_burst_replay_brl_m": rmse_res,
        "rmse_2026_burst_lag1_gbdt_brl_m": rmse_gb1,
        "rmse_2026_burst_static_brl_m": rmse_stat,
        "f3_ratio_vs_lag1_gbdt": rmse_gb1 / max(rmse_res, 1e-9),
        "f3_ratio_vs_static": rmse_stat / max(rmse_res, 1e-9),
        "n_burst_days_2026": f3_n,
    }
    return golden, v_specs, rivals, f3_metrics


def _net(c1, c2, c3):
    return {s: float(c1[s] - c2[s] - c3[s] - PLATFORM_FEE[s]) for s in STRATEGIES}


def _call_tuple(net_map):
    ordered = sorted(STRATEGIES, key=lambda s: (-net_map[s], s))
    top2 = tuple(sorted(ordered[:2]))
    res3 = ordered[2]
    elig = tuple(sorted(s for s in STRATEGIES if net_map[s] >= HURDLE_NET_BRL_M))
    return top2, res3, elig, ordered


def main():
    world = simulate_world(SEED)
    g1, fit1, v1, riv1, f1 = fit_step1_all(world)
    g2, v2, riv2, f2 = fit_step2_all(world)
    g3, v3, riv3, f3 = fit_step3_all(world)

    truth_net = _net(world["truth"]["s1"], world["truth"]["s2"], world["truth"]["s3"])
    gold_net = _net(g1, g2, g3)
    g_top2, g_res3, g_elig, g_ord = _call_tuple(gold_net)

    print("=== ag_task1 v5 PINHEIROS ELECTRONIC TRADING S.A. (SAO PAULO, BRL) ===")
    print(f"{'Strategy':24s} {'Gross':>7s} {'AdvSel':>7s} {'Unfill':>7s} {'Fee':>5s} {'Net':>7s} {'Truth':>7s}  Call")
    for rank, s in enumerate(g_ord, 1):
        lbl = f"FUNDED #{rank}" if rank <= 2 else ("RESERVE #3" if rank == 3 else f"REJECT #{rank}")
        print(f"{s:24s} {g1[s]:7.2f} {g2[s]:7.2f} {g3[s]:7.2f} {PLATFORM_FEE[s]:5.2f} {gold_net[s]:7.2f} {truth_net[s]:7.2f}  {lbl}")

    # Full 12x12x12 = 1,728 Cartesian defensible variant sweep
    flips_top2, flips_res3, flips_elig = 0, 0, 0
    min_gap_23, min_gap_34, min_hurdle_3, max_hurdle_4 = 1e9, 1e9, 1e9, -1e9
    fam_per_strat = {s: [] for s in STRATEGIES}
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        nm = _net(v1[k1], v2[k2], v3[k3])
        t2, r3, el, od = _call_tuple(nm)
        if t2 != g_top2: flips_top2 += 1
        if r3 != g_res3: flips_res3 += 1
        if el != g_elig: flips_elig += 1
        min_gap_23 = min(min_gap_23, nm[od[1]] - nm[od[2]])
        min_gap_34 = min(min_gap_34, nm[od[2]] - nm[od[3]])
        min_hurdle_3 = min(min_hurdle_3, nm[g_res3] - HURDLE_NET_BRL_M)
        max_hurdle_4 = max(max_hurdle_4, nm[g_ord[3]] - HURDLE_NET_BRL_M)
    # 12 diagonal + orthogonal rebuilds for corelib family list
    for i in range(12):
        nm = _net(v1[k1s[i]], v2[k2s[i]], v3[k3s[i]])
        for s in STRATEGIES:
            fam_per_strat[s].append(nm[s])

    print(f"\n=== 1,728 CARTESIAN DEFENSIBLE VARIANTS ===")
    print(f"  flips_top2={flips_top2}/1728, flips_res3={flips_res3}/1728, flips_elig={flips_elig}/1728")
    print(f"  min(#2-#3)=+{min_gap_23:.3f}M, min(#3-#4)=+{min_gap_34:.3f}M, min(#3-12M)=+{min_hurdle_3:.3f}M, max(#4-12M)={max_hurdle_4:+.3f}M")

    print(f"\n=== FALSIFICATION DIAGNOSTICS (HELD-OUT 2026) ===")
    print(f"  F1 (CTMC 2026 joint NLL/obs): killed={f1['nll_per_obs_killed']:.4f} vs naive_ctmc={f1['nll_per_obs_naive_ctmc']:.4f} (Delta LL = +{f1['delta_ll_total_2026']:.1f} over {f1['n_obs_2026']} obs)")
    print(f"  F2 (Markout 2026 dir RMSE)  : 3way={f2['rmse_2026_dir_3way_bps']:.2f} vs main={f2['rmse_2026_dir_main_bps']:.2f} bps ({f2['f2_ratio']:.2f}x); R2_main={f2['r2_main_only']:.3f}; max|2way_corr|={max(abs(v) for k,v in f2['marginal_corrs'].items() if k!='m_side_slope'):.4f}")
    print(f"  F3 (Burst 2026 cost RMSE)   : replay={f3['rmse_2026_burst_replay_brl_m']:.4f} vs lag1_gbdt={f3['rmse_2026_burst_lag1_gbdt_brl_m']:.4f} ({f3['f3_ratio_vs_lag1_gbdt']:.2f}x) vs static={f3['rmse_2026_burst_static_brl_m']:.4f} ({f3['f3_ratio_vs_static']:.2f}x)")

    # Reflex / Rigorous / Lattice / Run routes
    s1_bad = riv1["row_mean"]
    s2_bad = riv2["main_ols_no_btc"]
    s3_bad = riv3["static_rate_x_mean_drift"]

    s1_rig = riv1["naive_ctmc_no_gamma"]
    s2_rig = riv2["gbdt_raw_btc"]
    s3_rig = riv3["lag1_gbdt"]

    reflex_net = _net(s1_bad, s2_bad, s3_bad)
    rigorous_net = _net(s1_rig, s2_rig, s3_rig)

    # Run routes (corelib 4-route test)
    # generous: most optimistic bound of each component
    generous_net = {s: max(v1[k][s] for k in k1s) - min(v2[k][s] for k in k2s) - min(v3[k][s] for k in k3s) - PLATFORM_FEE[s] for s in STRATEGIES}
    #Wait: generous uses naive/best of shortcuts (the generous run reads the favorable shortcuts)
    generous_run = _net(riv1["locf_dt"], riv2["all_2way_ols_with_btc"], riv3["single_bar_gbdt"])
    hedge_50 = {s: 0.5 * gold_net[s] + 0.5 * reflex_net[s] for s in STRATEGIES}
    cutoff_run = _net(riv1["trapezoidal_dt"], riv2["stock_fe_2026_no_btc"], riv3["lag1_gbdt"])

    # 21-Attack Frontier Adversarial Audit
    attacks = [
        ("A01_S1_row_mean",             riv1["row_mean"],                g2, g3),
        ("A02_S1_locf_dt",              riv1["locf_dt"],                 g2, g3),
        ("A03_S1_right_dt",             riv1["right_dt"],                g2, g3),
        ("A04_S1_trapezoidal_dt",       riv1["trapezoidal_dt"],          g2, g3),
        ("A05_S1_discrete_markov",      riv1["discrete_markov"],         g2, g3),
        ("A06_S1_naive_ctmc_no_gamma",  riv1["naive_ctmc_no_gamma"],     g2, g3),
        ("A07_S1_1fact_inv_same_dt",    riv1["one_fact_inverse_dt_only"],g2, g3),
        ("A08_S1_over_squared_iiw",     riv1["over_squared_iiw"],        g2, g3),
        ("A09_S2_main_ols_no_btc",      g1, riv2["main_ols_no_btc"],     g3),
        ("A10_S2_all_2way_with_btc",    g1, riv2["all_2way_ols_with_btc"], g3),
        ("A11_S2_stock_fe_4yr_no_btc",  g1, riv2["stock_fe_4yr_no_btc"], g3),
        ("A12_S2_stock_fe_26_no_btc",   g1, riv2["stock_fe_2026_no_btc"],g3),
        ("A13_S2_gbdt_no_btc",          g1, riv2["gbdt_no_btc"],         g3),
        ("A14_S2_gbdt_raw_btc",         g1, riv2["gbdt_raw_btc"],        g3),
        ("A15_S2_1fact_4yr_avg_m",      g1, riv2["one_fact_4yr_avg_m"],  g3),
        ("A16_S2_over_amplified_beta",  g1, riv2["over_amplified_beta"], g3),
        ("A17_S3_static_rate_drift",    g1, g2, riv3["static_rate_x_mean_drift"]),
        ("A18_S3_single_bar_ols",       g1, g2, riv3["single_bar_ols"]),
        ("A19_S3_single_bar_gbdt",      g1, g2, riv3["single_bar_gbdt"]),
        ("A20_S3_lag1_gbdt",            g1, g2, riv3["lag1_gbdt"]),
        ("A21_S3_1fact_replay_meandr",  g1, g2, riv3["one_fact_replay_mean_drift"]),
        ("A22_S3_over_zero_refill",     g1, g2, riv3["over_zero_refill"]),
        ("A23_FULL_REFLEX_ALL3",        s1_bad, s2_bad, s3_bad),
        ("A24_RIGOROUS_ML_ALL3",        s1_rig, s2_rig, s3_rig),
    ]
    print("\n=== 24-ATTACK FRONTIER ADVERSARIAL AUDIT (INCL. GBDT & CTMC) ===")
    n_stumped = 0
    for aname, c1, c2, c3 in attacks:
        nm = _net(c1, c2, c3)
        t2, r3, el, od = _call_tuple(nm)
        stumped = (t2 != g_top2)
        n_stumped += int(stumped)
        tag = "STUMPED" if stumped else "CRACKED!!"
        print(f"  {tag:9s} {aname:28s} -> Top2={list(t2)}, Res3={r3}")

    # Build corelib v6 Level 5 spec
    members = {}
    for s in STRATEGIES:
        members[s] = {
            "truth": truth_net[s],
            "golden": gold_net[s],
            "family": fam_per_strat[s],
            "routes": {
                "direct": reflex_net[s],
                "rigorous": rigorous_net[s],
            },
        }

    def _fig_entry(fid, step_name, strat_name, g_map, fam_list, stump_key, bad_val, rig_val, gen_val, hdg_val, cut_val, of_val):
        gv = g_map[strat_name]
        lat_map = {}
        for k_lat in ["S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"]:
            lat_map[k_lat] = bad_val if stump_key in k_lat.split("+") else gv
        return {
            "id": fid,
            "step": step_name,
            "golden": gv,
            "family": fam_list,
            "lattice": lat_map,
            "routes": {
                "direct": bad_val,
                "rigorous": rig_val,
                "generous": gen_val,
                "hedge": hdg_val,
                "cutoff": cut_val,
                "one_fact": of_val,
            },
        }

    figures_spec = [
        _fig_entry("S1_Itaim", "Step1", "Itaim Mean-Reversion", g1, [v1[k]["Itaim Mean-Reversion"] for k in k1s], "S1",
                   s1_bad["Itaim Mean-Reversion"], s1_rig["Itaim Mean-Reversion"],
                   riv1["locf_dt"]["Itaim Mean-Reversion"],
                   0.5 * (s1_bad["Itaim Mean-Reversion"] + g1["Itaim Mean-Reversion"]),
                   riv1["trapezoidal_dt"]["Itaim Mean-Reversion"],
                   riv1["one_fact_inverse_dt_only"]["Itaim Mean-Reversion"]),
        _fig_entry("S1_VilaOlimpia", "Step1", "Vila Olimpia Carry", g1, [v1[k]["Vila Olimpia Carry"] for k in k1s], "S1",
                   s1_bad["Vila Olimpia Carry"], s1_rig["Vila Olimpia Carry"],
                   riv1["locf_dt"]["Vila Olimpia Carry"],
                   0.5 * (s1_bad["Vila Olimpia Carry"] + g1["Vila Olimpia Carry"]),
                   riv1["trapezoidal_dt"]["Vila Olimpia Carry"],
                   riv1["one_fact_inverse_dt_only"]["Vila Olimpia Carry"]),
        _fig_entry("S2_Moema", "Step2", "Moema Earnings Drift", g2, [v2[k]["Moema Earnings Drift"] for k in k2s], "S2",
                   s2_bad["Moema Earnings Drift"], s2_rig["Moema Earnings Drift"],
                   riv2["all_2way_ols_with_btc"]["Moema Earnings Drift"],
                   0.5 * (s2_bad["Moema Earnings Drift"] + g2["Moema Earnings Drift"]),
                   riv2["stock_fe_2026_no_btc"]["Moema Earnings Drift"],
                   riv2["one_fact_4yr_avg_m"]["Moema Earnings Drift"]),
        _fig_entry("S2_FariaLima", "Step2", "Faria Lima Dispersion", g2, [v2[k]["Faria Lima Dispersion"] for k in k2s], "S2",
                   s2_bad["Faria Lima Dispersion"], s2_rig["Faria Lima Dispersion"],
                   riv2["all_2way_ols_with_btc"]["Faria Lima Dispersion"],
                   0.5 * (s2_bad["Faria Lima Dispersion"] + g2["Faria Lima Dispersion"]),
                   riv2["stock_fe_2026_no_btc"]["Faria Lima Dispersion"],
                   riv2["one_fact_4yr_avg_m"]["Faria Lima Dispersion"]),
        _fig_entry("S3_BelaVista", "Step3", "Bela Vista Momentum", g3, [v3[k]["Bela Vista Momentum"] for k in k3s], "S3",
                   s3_bad["Bela Vista Momentum"], s3_rig["Bela Vista Momentum"],
                   riv3["single_bar_gbdt"]["Bela Vista Momentum"],
                   0.5 * (s3_bad["Bela Vista Momentum"] + g3["Bela Vista Momentum"]),
                   riv3["lag1_gbdt"]["Bela Vista Momentum"],
                   riv3["one_fact_replay_mean_drift"]["Bela Vista Momentum"]),
        _fig_entry("S3_Brooklin", "Step3", "Brooklin Pair-Arb", g3, [v3[k]["Brooklin Pair-Arb"] for k in k3s], "S3",
                   s3_bad["Brooklin Pair-Arb"], s3_rig["Brooklin Pair-Arb"],
                   riv3["single_bar_gbdt"]["Brooklin Pair-Arb"],
                   0.5 * (s3_bad["Brooklin Pair-Arb"] + g3["Brooklin Pair-Arb"]),
                   riv3["lag1_gbdt"]["Brooklin Pair-Arb"],
                   riv3["one_fact_replay_mean_drift"]["Brooklin Pair-Arb"]),
    ]

    of_s1_m = _net(riv1["one_fact_inverse_dt_only"], g2, g3)
    of_s2_m = _net(g1, riv2["one_fact_4yr_avg_m"], g3)
    of_s3_m = _net(g1, g2, riv3["one_fact_replay_mean_drift"])

    # Falsification ratios (golden = 1.0, rivals >> 1.0)
    r_f1_nctmc = 1.0 + (f1["delta_ll_total_2026"] / max(f1["n_obs_2026"], 1)) * 20.0
    r_f2_main = float(f2["f2_ratio"])
    r_f3_lag1 = float(f3["f3_ratio_vs_lag1_gbdt"])
    r_f3_stat = float(f3["f3_ratio_vs_static"])

    spec = {
        "rubric": "v6",
        "call": "top_k",
        "k": 2,
        "profile": "each",
        "members": members,
        "steps": {
            "Step1": {
                "title": "Informative-observation CTMC 2027 gross alpha forecast",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "B3 BTC lending-imbalance three-way 2027 adverse-selection drag forecast",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "Intraday resting-book reservoir replay 2027 unfilled-opportunity drag forecast",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Itaim Mean-Reversion",
                "said_out_loud": "Signal-audit timestamps arrive at state-dependent rates across BENIGN and CROWDED regimes.",
                "steps_left": 4,
                "precedents": ["L129", "L122"],
                "sides": {"over": _net(riv1["over_squared_iiw"], g2, g3)},
                "one_fact_shortcut": {
                    "members": of_s1_m,
                    "figures": {
                        "S1_Itaim": riv1["one_fact_inverse_dt_only"]["Itaim Mean-Reversion"],
                        "S1_VilaOlimpia": riv1["one_fact_inverse_dt_only"]["Vila Olimpia Carry"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Moema Earnings Drift",
                "said_out_loud": "Post-fill adverse selection depends on a three-way interaction with stock-level B3 BTC margin balances.",
                "steps_left": 4,
                "precedents": ["L130", "L107"],
                "sides": {"over": _net(g1, riv2["over_amplified_beta"], g3)},
                "one_fact_shortcut": {
                    "members": of_s2_m,
                    "figures": {
                        "S2_Moema": riv2["one_fact_4yr_avg_m"]["Moema Earnings Drift"],
                        "S2_FariaLima": riv2["one_fact_4yr_avg_m"]["Faria Lima Dispersion"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Bela Vista Momentum",
                "said_out_loud": "Consecutive intraday order waves deplete a venue resting-book liquidity reservoir across bars.",
                "steps_left": 4,
                "precedents": ["L122", "L123"],
                "sides": {"over": _net(g1, g2, riv3["over_zero_refill"])},
                "one_fact_shortcut": {
                    "members": of_s3_m,
                    "figures": {
                        "S3_BelaVista": riv3["one_fact_replay_mean_drift"]["Bela Vista Momentum"],
                        "S3_Brooklin": riv3["one_fact_replay_mean_drift"]["Brooklin Pair-Arb"],
                    },
                },
            },
        },
        "lattice": {
            "S1": _net(s1_bad, g2, g3),
            "S2": _net(g1, s2_bad, g3),
            "S3": _net(g1, g2, s3_bad),
            "S1+S2": _net(s1_bad, s2_bad, g3),
            "S1+S3": _net(s1_bad, g2, s3_bad),
            "S2+S3": _net(g1, s2_bad, s3_bad),
            "S1+S2+S3": reflex_net,
        },
        "falsification": {
            "check": "Held-out 2026 out-of-sample validation across F1 (joint (dt, S) CTMC log-likelihood), F2 (high-|slope| directional markout RMSE), and F3 (4-bar burst-day unfilled cost RMSE), normalized to golden = 1.0",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "S1_naive_ctmc": float(r_f1_nctmc),
                "S2_main_ols": float(r_f2_main),
                "S3_lag1_gbdt": float(r_f3_lag1),
                "S3_static": float(r_f3_stat),
            },
        },
        "run_routes": {
            "generous": generous_run,
            "calibrated": {"none": "No historical file observes 2027 combined net strategy return directly; every strategy is a forward 2027 execution and capital-allocation proposal."},
            "hedge": hedge_50,
            "cutoff": cutoff_run,
        },
        "figures": figures_spec,
    }

    audit_ok = (
        flips_top2 == 0 and flips_res3 == 0 and flips_elig == 0
        and min_gap_23 >= 2.0 and min_gap_34 >= 3.0
        and min_hurdle_3 >= 2.0 and max_hurdle_4 <= -1.0
        and n_stumped == len(attacks)
        and f1["delta_ll_total_2026"] >= 500.0
        and f2["f2_ratio"] >= 3.0
        and f3["f3_ratio_vs_lag1_gbdt"] >= 3.0
    )
    print(f"\nAUDIT {'PASS' if audit_ok else 'FAIL'}: flips=({flips_top2},{flips_res3},{flips_elig})/1728, "
          f"stumped={n_stumped}/{len(attacks)}, min_gap23=+{min_gap_23:.2f}, min_gap34=+{min_gap_34:.2f}, "
          f"F1=+{f1['delta_ll_total_2026']:.0f}LL, F2={f2['f2_ratio']:.2f}x, F3={f3['f3_ratio_vs_lag1_gbdt']:.2f}x")
    print()

    rc = corelib.run(spec)
    return 0 if (rc == 0 and audit_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
