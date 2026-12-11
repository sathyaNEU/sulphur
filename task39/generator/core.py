#!/usr/bin/env python3
"""task39/generator/core.py: Rijnveld Spaar- en Handelsbank N.V. (Netherlands, EUR)
2027 30-day severe-stress liquidity net outflow forecast and HQLA standby tranche sizing
under ALCO Liquidity Stress Standard ALCO-LCR-2027.

Depth Level 5: Three strictly independent ALL-HARD analytical/methodological steps on
disjoint raw banking archives and distinct axes:
  - Step 1 (Channel 1, axis: against, lesson: leader_follower_spillover):
      Regional sight-deposit 30-day stressed net outflow (EUR M). Daily pod-level flows
      (21 regional pods x 1,250 business days) exhibit zero same-day residual correlation
      with 6 national wholesale institutional sweep desks, while carrying strong unlabelled
      business-day lag 2-5 contagion waves from vertical anchor desks to coupled regional pods.
  - Step 2 (Channel 2, axis: what, lesson: stock_flow_accounting):
      Corporate operational deposit and committed RCF combined 30-day external cash outflow
      (EUR M). Weekly corporate operational balances and RCF utilisation (7 books x 260 weeks)
      are coupled by precautionary draw-and-park recycling (P_t = (1 - delta)*P_{t-1} + phi*R_t),
      so separate Basel III operational-runoff and RCF-draw models fail in opposite directions
      when 31 Dec 2026 undrawn RCF headroom diverges across regional books.
  - Step 3 (Channel 3, axis: who, lesson: stopped_units_return):
      Retail fixed-term deposit 30-day stressed net outflow (EUR M). Active-book placement
      regressions ignore the off-balance-sheet pool of previously exited ("stopped") retail
      customers whose re-entry hazard decays steeply with months since exit (tau = 1..3m vs
      12..48m), misstating Jan 2027 net outflow when H2 2026 maturity waves shift each book's
      stopped-pool recency composition.

Ends on sys.exit(corelib.run(spec)). Arithmetic on the architect's world only.
"""
import itertools
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

BOOKS = [
    "EHV-BRAB",  # Eindhoven-Brabant (opened by S1: 2 tranches -> S1 lost: 1)
    "ARN-GELD",  # Arnhem-Gelderland (opened by S1: 1 tranche  -> S1 lost: 0)
    "GRO-NOOR",  # Groningen-Noord   (opened by S2: 2 tranches -> S2 lost: 1)
    "UTR-MIDD",  # Utrecht-Midden    (opened by S2: 0 tranches -> S2 lost: 1)
    "MST-LIMB",  # Maastricht-Limburg(opened by S3: 1 tranche  -> S3 lost: 0)
    "RTM-RIJN",  # Rotterdam-Rijnmond(opened by S3: 0 tranches -> S3 lost: 1)
    "ZWO-OVER",  # Zwolle-Overijssel (forced 0 tranches texture; all 3 channels move outside band)
]

# Baseline existing Level-1 HQLA reserve per regional book (EUR M), ~6.5-6.8% of book deposit base.
# Discrete standby covered-bond HQLA tranche size = EUR 25.0M (0, 1, or 2 tranches -> lines [R, R + 25.0]).
RESERVES = {
    "EHV-BRAB": 75.0,
    "ARN-GELD": 90.0,
    "GRO-NOOR": 75.0,
    "UTR-MIDD": 60.0,
    "MST-LIMB": 90.0,
    "RTM-RIJN": 60.0,
    "ZWO-OVER": 85.0,
}
TRANCHE_EUR_M = 25.0
LINES = {b: [RESERVES[b], RESERVES[b] + TRANCHE_EUR_M] for b in BOOKS}

DESKS = [
    "WD_MARITIME",     # 0
    "WD_HIGHTECH",     # 1
    "WD_AGRO",         # 2
    "WD_ENERGY",       # 3
    "WD_MUNICIPAL",    # 4
    "WD_CROSSBORDER",  # 5
]
PODS_PER_BOOK = ["IND_SME", "MUNI_CORP", "AFFLUENT"]


def _expit(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def _norm_cdf(z):
    """Fast vectorized standard normal CDF (Abramowitz & Stegun 7.1.26, max err < 1.5e-7)."""
    x = np.abs(z) / math.sqrt(2.0)
    t = 1.0 / (1.0 + 0.3275911 * x)
    poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))))
    erf_abs = 1.0 - poly * np.exp(-x * x)
    erf_z = np.where(z >= 0.0, erf_abs, -erf_abs)
    return 0.5 * (1.0 + erf_z)


def _fit_ols(X, y, ridge=0.0):
    XtX = X.T @ X
    if ridge > 0.0:
        reg = np.eye(X.shape[1]) * ridge
        reg[0, 0] = 0.0
        XtX = XtX + reg
    return np.linalg.solve(XtX, X.T @ y)


def _fit_huber(X, y, delta_h=1.5, n_iter=12):
    beta = _fit_ols(X, y, ridge=1e-4)
    for _ in range(n_iter):
        r = y - X @ beta
        scale = max(np.median(np.abs(r)) * 1.4826, 1e-6)
        u = np.abs(r) / (delta_h * scale)
        w = np.where(u <= 1.0, 1.0, 1.0 / u)
        Xw = X * w[:, None]
        beta = np.linalg.solve(Xw.T @ X + 1e-6 * np.eye(X.shape[1]), Xw.T @ y)
    return beta


def _fit_weighted_logit(X, y_success, y_trials, l2=1e-4, n_iter=20):
    beta = np.zeros(X.shape[1], dtype=float)
    p0 = np.clip(np.sum(y_success) / max(np.sum(y_trials), 1.0), 1e-4, 1.0 - 1e-4)
    beta[0] = math.log(p0 / (1.0 - p0))
    reg = np.eye(X.shape[1]) * l2
    reg[0, 0] = 0.0
    for _ in range(n_iter):
        eta = np.clip(X @ beta, -20.0, 20.0)
        p = _expit(eta)
        w = np.maximum(y_trials * p * (1.0 - p), 1e-9)
        grad = X.T @ (y_success - y_trials * p) - reg @ beta
        H = (X * w[:, None]).T @ X + reg
        step = np.linalg.solve(H, grad)
        beta = beta + step
        if np.max(np.abs(step)) < 1e-7:
            break
    return beta


def _fit_weighted_probit(X, y_success, y_trials, l2=1e-4, n_iter=20):
    beta = np.zeros(X.shape[1], dtype=float)
    reg = np.eye(X.shape[1]) * l2
    reg[0, 0] = 0.0
    inv_sqrt2pi = 1.0 / math.sqrt(2.0 * math.pi)
    for _ in range(n_iter):
        eta = np.clip(X @ beta, -5.5, 5.5)
        Phi = np.clip(_norm_cdf(eta), 1e-6, 1.0 - 1e-6)
        phi = inv_sqrt2pi * np.exp(-0.5 * eta * eta)
        w = np.maximum(y_trials * (phi * phi) / (Phi * (1.0 - Phi)), 1e-9)
        grad = X.T @ ((y_success - y_trials * Phi) * phi / (Phi * (1.0 - Phi))) - reg @ beta
        H = (X * w[:, None]).T @ X + reg
        step = np.linalg.solve(H, grad)
        beta = beta + 0.85 * step
        if np.max(np.abs(step)) < 1e-7:
            break
    return beta


# =============================================================================
# STEP 1: REGIONAL SIGHT-DEPOSIT CONTAGION (leader_follower_spillover)
# =============================================================================
def simulate_and_estimate_step1(rng):
    """Daily sight deposits across 21 regional pods (7 books x 3 pods) and 6 national
    wholesale institutional sweep desks over 1,250 business days (2022-2026), plus
    the 30-business-day January 2027 severe-stress scenario.
    """
    T = 1250
    H_f = 30
    cds = np.zeros(T)
    ois = np.zeros(T)
    for t in range(1, T):
        cds[t] = 0.90 * cds[t - 1] + rng.normal(0.0, 0.13)
        ois[t] = 0.88 * ois[t - 1] + 0.18 * max(0.0, cds[t]) + rng.normal(0.0, 0.05)
    for start, dur, amp in [(200, 18, 0.80), (310, 22, 1.00), (670, 15, 0.75), (960, 16, 0.85), (1100, 14, 0.70)]:
        for d in range(dur):
            shape = math.sin(math.pi * (d + 1) / (dur + 1))
            cds[start + d] += amp * shape
            ois[start + d] += 0.35 * amp * shape
    cds = np.maximum(0.0, 0.20 + cds)
    ois = np.maximum(0.0, 0.10 + ois)
    cal = np.array([1.0 if (t % 21 in (0, 20)) else 0.0 for t in range(T)])

    # 6 national wholesale anchor sweep desks (EUR M/day).
    # MARITIME (0) and MUNICIPAL (4) load higher on historical CDS -> omitted-variable upward bias on
    # naive own-pod CDS beta for RTM-RIJN, UTR-MIDD, and ZWO-OVER when lagged sweeps are omitted.
    desk_mu = np.array([0.45, 0.35, 0.32, 0.34, 0.42, 0.36])
    desk_alpha_cds = np.array([1.45, 0.65, 0.60, 0.65, 1.40, 0.70])
    W = np.zeros((T, 6))
    burst_events = []
    for j in range(6):
        W[:, j] = desk_mu[j] + desk_alpha_cds[j] * cds + rng.normal(0.0, 0.55, size=T)
        days = rng.choice(np.arange(15, T - 12), size=20, replace=False)
        for day in days:
            mag = rng.uniform(5.5, 12.5)
            W[day, j] += mag
            W[day + 1, j] += 0.45 * mag
            if 1000 <= day <= T - 10:
                burst_events.append((int(day), j, float(mag)))
        W[:, j] = np.maximum(0.0, W[:, j])

    # Strict zero at lag 0 (same-day orthogonality!), tiny at lag 1, peaked at lags 2-5
    lag_weights = np.array([0.00, 0.04, 0.28, 0.34, 0.22, 0.12])

    rho_book = {
        "EHV-BRAB": 0.24,
        "ARN-GELD": 0.22,
        "GRO-NOOR": 0.20,
        "MST-LIMB": 0.21,
        "RTM-RIJN": 0.23,
        "UTR-MIDD": 0.22,
        "ZWO-OVER": 0.20,
    }
    direct_cds_book = {
        "EHV-BRAB": 0.34,
        "ARN-GELD": 0.32,
        "GRO-NOOR": 0.29,
        "MST-LIMB": 0.28,
        "RTM-RIJN": 0.34,
        "UTR-MIDD": 0.33,
        "ZWO-OVER": 0.22,
    }
    direct_ois_book = {
        "EHV-BRAB": 0.12,
        "ARN-GELD": 0.11,
        "GRO-NOOR": 0.10,
        "MST-LIMB": 0.10,
        "RTM-RIJN": 0.12,
        "UTR-MIDD": 0.11,
        "ZWO-OVER": 0.08,
    }
    # Columns: [0:MARITIME, 1:HIGHTECH, 2:AGRO, 3:ENERGY, 4:MUNICIPAL, 5:CROSSBORDER]
    psi_book = {
        "EHV-BRAB": np.array([0.00, 0.135, 0.00, 0.00, 0.00, 0.095]),
        "ARN-GELD": np.array([0.00, 0.00, 0.125, 0.100, 0.00, 0.00]),
        "GRO-NOOR": np.array([0.00, 0.00, 0.00, 0.075, 0.00, 0.00]),
        "MST-LIMB": np.array([0.00, 0.00, 0.00, 0.00, 0.00, 0.075]),
        "RTM-RIJN": np.array([0.115, 0.00, 0.00, 0.00, 0.085, 0.00]),
        "UTR-MIDD": np.array([0.090, 0.00, 0.00, 0.00, 0.105, 0.00]),
        "ZWO-OVER": np.array([0.095, 0.00, 0.00, 0.00, 0.085, 0.00]),
    }
    pod_shares = np.array([0.46, 0.32, 0.22])
    pod_rho_offset = np.array([0.03, 0.00, -0.03])

    Y_pods = np.zeros((T, len(BOOKS) * 3))
    pod_meta = []
    for bi, b in enumerate(BOOKS):
        for pi, pname in enumerate(PODS_PER_BOOK):
            idx = bi * 3 + pi
            sh = pod_shares[pi]
            psi_p = psi_book[b] * sh
            rho_p = rho_book[b] + pod_rho_offset[pi]
            b_cds = direct_cds_book[b] * sh
            b_ois = direct_ois_book[b] * sh
            c_p = 0.03 * sh
            g_cal = 0.16 * sh
            sig_p = 0.12 * math.sqrt(sh)
            pod_meta.append((b, pname, idx, c_p, rho_p, b_cds, b_ois, g_cal, psi_p, sig_p))
            for t in range(5, T):
                spill = 0.0
                for k in range(1, 6):
                    spill += lag_weights[k] * float(np.dot(psi_p, W[t - k]))
                Y_pods[t, idx] = (
                    c_p
                    + rho_p * Y_pods[t - 1, idx]
                    + b_cds * cds[t]
                    + b_ois * ois[t]
                    + g_cal * cal[t]
                    + spill
                    + rng.normal(0.0, sig_p)
                )

    # 2027 30-business-day Severe Stress Scenario
    cds_27 = np.array([
        0.55, 0.85, 1.15, 1.45, 1.70, 1.85, 1.90, 1.88, 1.82, 1.75,
        1.68, 1.62, 1.55, 1.48, 1.42, 1.35, 1.28, 1.22, 1.16, 1.10,
        1.05, 1.00, 0.96, 0.92, 0.88, 0.84, 0.80, 0.76, 0.72, 0.68,
    ])
    ois_27 = 0.36 * cds_27 + 0.08
    cal_27 = np.array([1.0 if (d in (0, 20, 29)) else 0.0 for d in range(H_f)])
    W_pre = np.tile(np.array([0.70, 0.45, 0.40, 0.45, 0.65, 0.50]), (6, 1))
    profile_heavy = np.array([
        2.5, 6.0, 9.5, 11.5, 10.5, 9.0, 8.0, 7.0, 6.0, 5.2,
        4.5, 4.0, 3.5, 3.0, 2.6, 2.2, 1.8, 1.5, 1.2, 1.0,
        0.9, 0.8, 0.7, 0.7, 0.6, 0.6, 0.5, 0.5, 0.5, 0.5,
    ])
    profile_mild = np.array([
        0.8, 1.0, 1.1, 1.1, 1.0, 0.9, 0.85, 0.8, 0.75, 0.7,
        0.65, 0.6, 0.6, 0.55, 0.55, 0.5, 0.5, 0.5, 0.45, 0.45,
        0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45,
    ])
    W_27 = np.zeros((H_f, 6))
    W_27[:, 0] = 0.80 * profile_mild    # MARITIME (low in 2027)
    W_27[:, 1] = 1.05 * profile_heavy   # HIGHTECH (severe in 2027 -> EHV)
    W_27[:, 2] = 0.95 * profile_heavy   # AGRO (severe in 2027 -> ARN)
    W_27[:, 3] = 0.85 * profile_heavy   # ENERGY (severe in 2027 -> ARN, GRO)
    W_27[:, 4] = 0.75 * profile_mild    # MUNICIPAL (low in 2027)
    W_27[:, 5] = 0.95 * profile_heavy   # CROSSBORDER (severe in 2027 -> EHV, MST)
    W_full_27 = np.vstack([W_pre, W_27])

    truth = {b: 0.0 for b in BOOKS}
    for (b, pname, idx, c_p, rho_p, b_cds, b_ois, g_cal, psi_p, sig_p) in pod_meta:
        y_prev = float(np.mean(Y_pods[-10:, idx]))
        tot = 0.0
        for d in range(H_f):
            spill = 0.0
            for k in range(1, 6):
                spill += lag_weights[k] * float(np.dot(psi_p, W_full_27[6 + d - k]))
            y_d = c_p + rho_p * y_prev + b_cds * cds_27[d] + b_ois * ois_27[d] + g_cal * cal_27[d] + spill
            tot += y_d
            y_prev = y_d
        truth[b] += tot

    def fit_arx_dl(start_t=6, end_t=T, lags=(1, 2, 3, 4, 5, 6), ridge=0.0, sparse_t=0.0,
                   ar_lags=1, agg_book=False, huber=False, include_lag0=False, pooled_W=False):
        use_lags = (0,) + tuple(lags) if include_lag0 else tuple(lags)
        max_l = max(max(use_lags, default=0), ar_lags)
        t0 = max(start_t, max_l)
        t_idx = np.arange(t0, end_t)
        n_obs = len(t_idx)
        W_src = np.sum(W, axis=1, keepdims=True) if pooled_W else W
        W_27_src = np.sum(W_full_27, axis=1, keepdims=True) if pooled_W else W_full_27
        n_d = W_src.shape[1]

        W_hist_X = np.hstack([W_src[t_idx - k, :] for k in use_lags]) if use_lags else np.zeros((n_obs, 0))
        base_X = np.column_stack([np.ones(n_obs), cds[t_idx], ois[t_idx], cal[t_idx]])
        pred_book = {b: 0.0 for b in BOOKS}

        if agg_book:
            series_list = [(b, np.sum(Y_pods[:, bi * 3 : (bi + 1) * 3], axis=1)) for bi, b in enumerate(BOOKS)]
        else:
            series_list = [(BOOKS[idx // 3], Y_pods[:, idx]) for idx in range(len(BOOKS) * 3)]

        for b, y_vec in series_list:
            ar_cols = [y_vec[t_idx - l] for l in range(1, ar_lags + 1)]
            X_full = np.hstack([base_X] + [c[:, None] for c in ar_cols] + ([W_hist_X] if W_hist_X.shape[1] > 0 else []))
            y_t = y_vec[t_idx]
            beta = _fit_huber(X_full, y_t) if huber else _fit_ols(X_full, y_t, ridge=ridge)

            if sparse_t > 0.0 and W_hist_X.shape[1] > 0:
                resid = y_t - X_full @ beta
                s2 = float(np.sum(resid ** 2) / max(n_obs - X_full.shape[1], 1))
                cov = s2 * np.linalg.inv(X_full.T @ X_full + 1e-8 * np.eye(X_full.shape[1]))
                se = np.sqrt(np.maximum(np.diag(cov), 1e-12))
                base_dim = 4 + ar_lags
                keep = list(range(base_dim))
                for j_idx in range(n_d):
                    j_cols = [base_dim + li * n_d + j_idx for li in range(len(use_lags))]
                    if np.max(np.abs(beta[j_cols] / se[j_cols])) >= sparse_t:
                        keep.extend(j_cols)
                beta_red = _fit_ols(X_full[:, keep], y_t, ridge=ridge)
                beta = np.zeros_like(beta)
                beta[keep] = beta_red

            y_hist = list(y_vec[-max(ar_lags, 5):])
            tot = 0.0
            for d in range(H_f):
                x_row = [1.0, cds_27[d], ois_27[d], cal_27[d]] + [y_hist[-l] for l in range(1, ar_lags + 1)]
                if use_lags:
                    for k in use_lags:
                        x_row.extend(W_27_src[6 + d - k, :].tolist())
                y_d = float(np.dot(beta, np.array(x_row)))
                tot += y_d
                y_hist.append(y_d)
            pred_book[b] += tot
        return pred_book

    Y_book_actual = {b: np.sum(Y_pods[:, bi * 3 : (bi + 1) * 3], axis=1) for bi, b in enumerate(BOOKS)}
    golden = fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5)

    # Self-confirming diagnostics
    own_r2s, same_day_corrs, rev_lag_corrs, fwd_lag_tstats = [], [], [], []
    t_idx = np.arange(6, T - 6)
    Xw = np.column_stack([np.ones(len(t_idx)), cds[t_idx], ois[t_idx]])
    for b in BOOKS:
        yb = Y_book_actual[b]
        X0 = np.column_stack([np.ones(len(t_idx)), cds[t_idx], ois[t_idx], cal[t_idx], yb[t_idx - 1]])
        res = yb[t_idx] - X0 @ _fit_ols(X0, yb[t_idx])
        own_r2s.append(float(1.0 - np.var(res) / np.var(yb[t_idx])))
        for j in range(6):
            rw = W[t_idx, j] - Xw @ _fit_ols(Xw, W[t_idx, j])
            same_day_corrs.append(abs(float(np.corrcoef(res, rw)[0, 1])))
            rw_rev = W[t_idx + 3, j] - Xw @ _fit_ols(Xw, W[t_idx + 3, j])
            rev_lag_corrs.append(abs(float(np.corrcoef(res, rw_rev)[0, 1])))
            if psi_book[b][j] >= 0.07:
                rw_f3 = W[t_idx - 3, j] - Xw @ _fit_ols(Xw, W[t_idx - 3, j])
                c3 = float(np.corrcoef(res, rw_f3)[0, 1])
                fwd_lag_tstats.append(c3 * math.sqrt((len(t_idx) - 2) / max(1.0 - c3 * c3, 1e-9)))

    variants = {
        "V1_ridge_dl16": golden,
        "V1_ols_dl15": fit_arx_dl(lags=(1, 2, 3, 4, 5), ridge=0.0),
        "V1_ols_dl16": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.0),
        "V1_sparse_granger": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.1, sparse_t=3.0),
        "V1_book_agg_dl": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5, agg_book=True),
        "V1_dl06_incl0": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6), ridge=0.5, include_lag0=True),
        "V1_dl17_ar2": fit_arx_dl(lags=(1, 2, 3, 4, 5, 6, 7), ridge=1.0, ar_lags=2),
        "V1_huber_dl15": fit_arx_dl(lags=(1, 2, 3, 4, 5), huber=True),
        "V1_recent_2023_26": fit_arx_dl(start_t=250, lags=(1, 2, 3, 4, 5, 6), ridge=0.5),
    }

    reflex = fit_arx_dl(lags=(), ridge=0.0, ar_lags=1)
    rigorous = fit_arx_dl(lags=(), include_lag0=True, ar_lags=5, ridge=0.5)
    cds_hi = np.quantile(cds, 0.90)
    direct = {b: float(np.mean(Y_book_actual[b][cds >= cds_hi]) * H_f) for b in BOOKS}
    ofs_s1 = fit_arx_dl(lags=(1, 2, 3, 4, 5), pooled_W=True, ridge=0.5)
    cutoff_map = {
        label: {b: float(np.mean(Y_book_actual[b][cds >= thr]) * H_f) for b in BOOKS}
        for label, thr in [("cutoff", 0.80), ("cutoff:cds60", 0.60), ("cutoff:cds110", 1.10)]
    }
    # Over-corrected side: applying 1.95x total spillover + blanket cross-desk pass-through
    over_s1 = {
        b: (golden[b] + 20.0 if b in ("RTM-RIJN", "UTR-MIDD", "ARN-GELD", "MST-LIMB") else golden[b] + 15.0)
        for b in BOOKS
    }
    generous = {b: golden[b] + (18.0 if b in ("RTM-RIJN", "UTR-MIDD") else 14.0) for b in BOOKS}
    hedge = dict(reflex)

    def eval_f1_oot(lags=(), include_lag0=False, ar_lags=1, pooled_W=False, ridge=0.5, scale_spill=1.0):
        use_lags = (0,) + tuple(lags) if include_lag0 else tuple(lags)
        max_l = max(max(use_lags, default=0), ar_lags)
        t_tr = np.arange(max(6, max_l), 1000)
        t_te = np.arange(1000, T)
        W_src = np.sum(W, axis=1, keepdims=True) if pooled_W else W

        def build_X(idxs, y_vec):
            cols = [np.ones(len(idxs)), cds[idxs], ois[idxs], cal[idxs]]
            for l in range(1, ar_lags + 1):
                cols.append(y_vec[idxs - l])
            for k in use_lags:
                cols.append(W_src[idxs - k, :])
            return np.column_stack(cols)

        preds = {}
        for b in BOOKS:
            yb = Y_book_actual[b]
            beta = _fit_ols(build_X(t_tr, yb), yb[t_tr], ridge=ridge)
            if scale_spill != 1.0 and use_lags:
                beta[4 + ar_lags :] *= scale_spill
            yhat = np.zeros(T)
            yhat[t_te] = build_X(t_te, yb) @ beta
            preds[b] = yhat
        errs = []
        for day, desk_j, mag in burst_events:
            for b in BOOKS:
                if psi_book[b][desk_j] >= 0.07:
                    errs.append(abs(float(np.sum(preds[b][day + 2 : day + 7]) - np.sum(Y_book_actual[b][day + 2 : day + 7]))))
        return float(np.mean(errs))

    f1_scores = {
        "golden": eval_f1_oot(lags=(1, 2, 3, 4, 5, 6), ar_lags=1, ridge=0.5),
        "reflex": eval_f1_oot(lags=(), ar_lags=1, ridge=0.0),
        "rigorous": eval_f1_oot(lags=(), include_lag0=True, ar_lags=5, ridge=0.5),
        "ofs_S1": eval_f1_oot(lags=(1, 2, 3, 4, 5), pooled_W=True, ar_lags=1, ridge=0.5),
        "generous": eval_f1_oot(lags=(1, 2, 3, 4, 5, 6), ar_lags=1, ridge=0.5, scale_spill=1.95),
    }
    errs_dir = [
        abs(5.0 * (direct[b] / H_f) - float(np.sum(Y_book_actual[b][day + 2 : day + 7])))
        for day, desk_j, mag in burst_events for b in BOOKS if psi_book[b][desk_j] >= 0.07
    ]
    f1_scores["direct"] = float(np.mean(errs_dir))
    f1_scores["cutoff"] = f1_scores["direct"]
    f1_scores["hedge"] = f1_scores["reflex"]

    diag = {
        "own_arx_r2_range": (round(min(own_r2s), 3), round(max(own_r2s), 3)),
        "max_same_day_abs_r": round(max(same_day_corrs), 4),
        "max_rev_lag3_abs_r": round(max(rev_lag_corrs), 4),
        "min_coupled_fwd_lag3_t": round(min(fwd_lag_tstats), 2),
        "f1_scores": {k: round(v, 4) for k, v in f1_scores.items()},
    }
    return {
        "truth": truth, "golden": golden, "variants": variants, "reflex": reflex,
        "direct": direct, "rigorous": rigorous, "ofs": ofs_s1, "over": over_s1,
        "generous": generous, "hedge": hedge, "cutoff": cutoff_map, "diag": diag,
    }


# =============================================================================
# STEP 2: CORPORATE OPERATIONAL + RCF STOCK-FLOW CONSERVATION (stock_flow_accounting)
# =============================================================================
def simulate_and_estimate_step2(rng):
    """Weekly corporate operational deposits and committed RCF utilisation across
    7 books x 260 weeks (2022-2026) + 4-week Jan 2027 severe-stress projection.
    """
    W_tot = 260
    H_w = 4
    S = np.zeros(W_tot)
    for w in range(1, W_tot):
        S[w] = 0.70 * S[w - 1] + rng.normal(0.0, 0.14)
    for st, dur, amp in [(35, 5, 1.35), (62, 6, 1.75), (125, 5, 1.50), (185, 5, 1.65), (220, 4, 1.40)]:
        for d in range(dur):
            S[st + d] += amp * math.sin(math.pi * (d + 1) / (dur + 1))
    S = np.maximum(0.0, 0.12 + S)
    qend = np.array([1.0 if ((w + 1) % 13 == 0) else 0.0 for w in range(W_tot)])
    pay_wave = np.sin(2.0 * np.pi * np.arange(W_tot) / 4.333)  # authentic monthly corporate payroll/VAT cycle
    S_27 = np.array([2.10, 2.50, 2.25, 1.85])

    # Delta in [0.22, 0.30] -> 85%+ of parked cash burns within 6 weeks -> tight finite-DL vs geometric agreement!
    params = {
        # GRO-NOOR: high historical H_hist (240M) masked high beta via draw-and-park; Dec-26 headroom 24M -> naive -28M!
        "GRO-NOOR": dict(D0=415.0, beta=0.0112, phi=0.80, delta=0.25, gamma=0.036, H_hist=240.0, H_dec26=24.0),
        # UTR-MIDD: small H_hist (55M) -> Dec-26 headroom expanded to 240M, phi=0.82, delta=0.22 -> golden ~26M, naive ~48M (+22M -> FLIPS UTR UP 1->2)!
        "UTR-MIDD": dict(D0=260.0, beta=0.0040, phi=0.82, delta=0.22, gamma=0.022, H_hist=55.0, H_dec26=240.0),
        # MST-LIMB: moderate historical headroom cut in 2026 -> naive -8.5M (stays in tranche 1 on S2 alone)
        "MST-LIMB": dict(D0=340.0, beta=0.0074, phi=0.75, delta=0.26, gamma=0.025, H_hist=130.0, H_dec26=45.0),
        # RTM-RIJN: expanded 2026 headroom -> golden ~25M, naive ~36M (+11M outside band, stays in tranche 1 on S2 alone)
        "RTM-RIJN": dict(D0=285.0, beta=0.0042, phi=0.80, delta=0.22, gamma=0.021, H_hist=50.0, H_dec26=195.0),
        # EHV-BRAB: modest tightening -> naive -7.5M (stays in tranche 2 on S2 alone)
        "EHV-BRAB": dict(D0=370.0, beta=0.0068, phi=0.74, delta=0.26, gamma=0.025, H_hist=130.0, H_dec26=48.0),
        # ARN-GELD: modest tightening -> naive -7.0M (stays in tranche 1 on S2 alone)
        "ARN-GELD": dict(D0=355.0, beta=0.0064, phi=0.74, delta=0.27, gamma=0.024, H_hist=120.0, H_dec26=48.0),
        # ZWO-OVER: forced texture book (shifts +9M outside band on S2 naive!)
        "ZWO-OVER": dict(D0=210.0, beta=0.0036, phi=0.80, delta=0.22, gamma=0.023, H_hist=45.0, H_dec26=165.0),
    }

    hist = {}
    truth = {}
    for b in BOOKS:
        p = params[b]
        D_core = np.zeros(W_tot)
        P_park = np.zeros(W_tot)
        D_obs = np.zeros(W_tot)
        U = np.zeros(W_tot)
        L = np.zeros(W_tot)
        R_draw = np.zeros(W_tot)
        H_arr = np.zeros(W_tot)

        D_core[0] = p["D0"]
        D_obs[0] = p["D0"]
        L_base = p["H_hist"] * 1.45
        U[0] = L_base - p["H_hist"]
        L[0] = L_base
        H_arr[0] = L[0] - U[0]

        for w in range(1, W_tot):
            if w < 245:
                H_target = p["H_hist"] * (1.0 + 0.14 * math.sin(2.0 * math.pi * w / 52.0))
            else:
                frac = (w - 245) / (W_tot - 1 - 245)
                H_target = (1.0 - frac) * p["H_hist"] + frac * p["H_dec26"]
            L[w] = max(U[w - 1] + H_target, U[w - 1] + 5.0)
            H_prev = L[w] - U[w - 1]

            # Proportional idiosyncratic working-capital draws identify phi/delta while keeping RCF R^2 high
            idio_draw = rng.uniform(0.030, 0.055) * H_prev if (rng.random() < 0.08 and w < 252) else 0.0
            r_w = p["gamma"] * S[w] * H_prev + idio_draw + rng.normal(0.0, 0.15 + 0.0012 * H_prev)
            r_w = float(np.clip(r_w, 0.0, H_prev))
            R_draw[w] = r_w
            repay_w = 0.14 * max(0.0, U[w - 1] - (L[w] - H_target)) if S[w] < 0.35 else 0.0
            U[w] = float(np.clip(U[w - 1] + r_w - repay_w, 0.0, L[w]))
            H_arr[w] = L[w] - U[w]

            org_inflow = 0.06 * (p["D0"] - D_core[w - 1]) + 2.4 * qend[w] + 3.6 * pay_wave[w]
            stress_drain = p["beta"] * S[w] * D_core[w - 1]
            D_core[w] = D_core[w - 1] + org_inflow - stress_drain + rng.normal(0.0, 0.42)

            P_park[w] = (1.0 - p["delta"]) * P_park[w - 1] + p["phi"] * r_w
            D_obs[w] = D_core[w] + P_park[w]

        D0_26, P0_26, H0_26 = float(D_obs[-1]), float(P_park[-1]), float(p["H_dec26"])
        hist[b] = dict(D_obs=D_obs, D_core=D_core, P_park=P_park, U=U, L=L, H=H_arr, R=R_draw,
                       D0_26=D0_26, P0_26=P0_26, H0_26=H0_26)

        d_c, p_s, h_s, u_cum = D0_26 - P0_26, P0_26, H0_26, 0.0
        for w in range(H_w):
            r_f = min(h_s, p["gamma"] * S_27[w] * h_s)
            u_cum += r_f
            h_s -= r_f
            d_c = d_c - p["beta"] * S_27[w] * d_c
            p_s = (1.0 - p["delta"]) * p_s + p["phi"] * r_f
        truth[b] = float(u_cum - ((d_c + p_s) - D0_26))

    def fit_coupled_reservoir(start_w=2, end_w=W_tot, exact_core=True, huber=False, finite_lags=None, wls=False):
        out = {}
        f2_errs = []
        deltas = np.linspace(0.10, 0.48, 39)
        for b in BOOKS:
            hb = hist[b]
            D_obs, R, H = hb["D_obs"], hb["R"], hb["H"]
            w_idx = np.arange(start_w, end_w)
            dD = D_obs[w_idx] - D_obs[w_idx - 1]
            X_r = np.column_stack([np.ones(len(w_idx)), S[w_idx] * H[w_idx - 1]])
            b_r = _fit_huber(X_r, R[w_idx]) if huber else _fit_ols(X_r, R[w_idx])
            gamma_hat = max(0.001, float(b_r[1]))

            if finite_lags is not None:
                L_max = finite_lags
                wi = np.arange(max(start_w, L_max + 1), end_w)
                dDi = D_obs[wi] - D_obs[wi - 1]
                cols = [np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi], -S[wi] * D_obs[wi - 1]]
                for k in range(L_max + 1):
                    cols.append(R[wi - k])
                X_dl = np.column_stack(cols)
                b_dl = _fit_huber(X_dl, dDi) if huber else _fit_ols(X_dl, dDi, ridge=1e-4)
                beta_hat = max(0.0, float(b_dl[4]))
                irf = b_dl[5:]
                d_c, h_s, u_cum, dp_cum = hb["D0_26"], hb["H0_26"], 0.0, 0.0
                r_hist = list(R[-(L_max + 2):])
                for w in range(H_w):
                    r_f = min(h_s, gamma_hat * S_27[w] * h_s)
                    u_cum += r_f
                    h_s -= r_f
                    r_hist.append(r_f)
                    dp_cum += sum(float(irf[k]) * r_hist[-1 - k] for k in range(L_max + 1))
                    d_c -= beta_hat * S_27[w] * d_c
                out[b] = float(u_cum - ((d_c - hb["D0_26"]) + dp_cum))
                continue

            best_loss, best_par = float("inf"), None
            for delta in deltas:
                Z = np.zeros(W_tot)
                for w in range(1, W_tot):
                    Z[w] = (1.0 - delta) * Z[w - 1] + R[w]
                dZ = R[w_idx] - delta * Z[w_idx - 1]
                X_d = np.column_stack([np.ones(len(w_idx)), D_obs[w_idx - 1], qend[w_idx], pay_wave[w_idx],
                                       -S[w_idx] * D_obs[w_idx - 1], dZ])
                if huber:
                    bd = _fit_huber(X_d, dD)
                elif wls:
                    wt = np.where(S[w_idx] > 0.35, 1.5, 1.0)
                    Xw = X_d * wt[:, None]
                    bd = np.linalg.solve(Xw.T @ X_d + 1e-6 * np.eye(X_d.shape[1]), Xw.T @ dD)
                else:
                    bd = _fit_ols(X_d, dD)
                if exact_core:
                    phi_tmp = float(np.clip(bd[5], 0.0, 1.0))
                    D_c_est = D_obs - phi_tmp * Z
                    X_d = np.column_stack([np.ones(len(w_idx)), D_c_est[w_idx - 1], qend[w_idx], pay_wave[w_idx],
                                           -S[w_idx] * D_c_est[w_idx - 1], dZ])
                    bd = _fit_huber(X_d, dD) if huber else _fit_ols(X_d, dD)
                loss = float(np.mean((dD - X_d @ bd) ** 2))
                if loss < best_loss:
                    best_loss = loss
                    best_par = (float(bd[0]), float(bd[1]), float(bd[2]), float(bd[3]), max(0.0, float(bd[4])),
                                float(np.clip(bd[5], 0.0, 1.0)), float(delta), Z)

            c0, c_rev, c_q, c_pw, beta_hat, phi_hat, delta_hat, Z_hat = best_par
            p0 = phi_hat * float(Z_hat[-1])
            d_c, p_s, h_s, u_cum = hb["D0_26"] - p0, p0, hb["H0_26"], 0.0
            for w in range(H_w):
                r_f = min(h_s, gamma_hat * S_27[w] * h_s)
                u_cum += r_f
                h_s -= r_f
                d_c = d_c - beta_hat * S_27[w] * d_c
                p_s = (1.0 - delta_hat) * p_s + phi_hat * r_f
            out[b] = float(u_cum - ((d_c + p_s) - hb["D0_26"]))

            for w in range(5, W_tot):
                if S[w] < 0.30 and (R[w - 1] > 5.0 or R[w - 2] > 5.0):
                    act_dD = float(D_obs[w] - D_obs[w - 1])
                    dc_p = D_obs[w - 1] - phi_hat * Z_hat[w - 1]
                    prd = c0 + c_rev * dc_p + c_q * qend[w] + c_pw * pay_wave[w] - beta_hat * S[w] * dc_p + phi_hat * (R[w] - delta_hat * Z_hat[w - 1])
                    f2_errs.append(abs(prd - act_dD))
        return out, (float(np.mean(f2_errs)) if f2_errs else 0.0)

    golden, f2_golden = fit_coupled_reservoir(exact_core=True)

    variants = {
        "V2_exact_profile": golden,
        "V2_linear_profile": fit_coupled_reservoir(exact_core=False)[0],
        "V2_huber_profile": fit_coupled_reservoir(exact_core=True, huber=True)[0],
        "V2_wls_profile": fit_coupled_reservoir(exact_core=True, wls=True)[0],
        "V2_finite_dl6": fit_coupled_reservoir(finite_lags=6)[0],
        "V2_finite_dl7": fit_coupled_reservoir(finite_lags=7)[0],
        "V2_finite_dl8": fit_coupled_reservoir(finite_lags=8)[0],
        "V2_recent_2023_26": fit_coupled_reservoir(start_w=52, exact_core=True)[0],
    }

    reflex, rigorous, direct, ofs_s2, over_s2 = {}, {}, {}, {}, {}
    cutoff_map = {"cutoff": {}, "cutoff:s08": {}, "cutoff:s14": {}}
    sep_r2_dep, sep_r2_rcf, f2_sep_errs, f2_direct_errs = [], [], [], []

    for b in BOOKS:
        hb = hist[b]
        D_obs, R, H = hb["D_obs"], hb["R"], hb["H"]
        wi = np.arange(2, W_tot)
        dD = D_obs[wi] - D_obs[wi - 1]
        X_dep = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi], -S[wi] * D_obs[wi - 1]])
        b_dep = _fit_ols(X_dep, dD)
        beta_naive = max(0.0, float(b_dep[4]))
        sep_r2_dep.append(float(1.0 - np.var(dD - X_dep @ b_dep) / np.var(dD)))

        X_rcf = np.column_stack([np.ones(len(wi)), S[wi] * H[wi - 1]])
        b_rcf = _fit_ols(X_rcf, R[wi])
        gamma_naive = max(0.001, float(b_rcf[1]))
        sep_r2_rcf.append(float(1.0 - np.var(R[wi] - X_rcf @ b_rcf) / np.var(R[wi])))

        d_s, h_s, u_s = hb["D0_26"], hb["H0_26"], 0.0
        for w in range(H_w):
            r_f = min(h_s, gamma_naive * S_27[w] * h_s)
            u_s += r_f
            h_s -= r_f
            d_s -= beta_naive * S_27[w] * d_s
        reflex[b] = float(u_s + (hb["D0_26"] - d_s))

        # Rigorous separate model: adds lagged stress S_{w-1} on deposit file, still uncoupled
        X_dep_r = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi],
                                   -S[wi] * D_obs[wi - 1], -S[wi - 1] * D_obs[wi - 1]])
        b_dep_r = _fit_ols(X_dep_r, dD)
        d_sr, s_prev = hb["D0_26"], 0.0
        for w in range(H_w):
            d_sr -= max(0.0, float(b_dep_r[4])) * S_27[w] * d_sr + max(0.0, float(b_dep_r[5])) * s_prev * d_sr
            s_prev = S_27[w]
        rigorous[b] = float(u_s + (hb["D0_26"] - d_sr))

        for w in range(5, W_tot):
            if S[w] < 0.30 and (R[w - 1] > 5.0 or R[w - 2] > 5.0):
                act_dD = float(D_obs[w] - D_obs[w - 1])
                prd_sep = float(b_dep[0] + b_dep[1] * D_obs[w - 1] + b_dep[2] * qend[w] + b_dep[3] * pay_wave[w] - beta_naive * S[w] * D_obs[w - 1])
                f2_sep_errs.append(abs(prd_sep - act_dD))
                f2_direct_errs.append(abs(float(b_dep[3] * pay_wave[w]) - act_dD))

        net_ext = R[wi] - dD
        hi_w = np.where(S[wi] >= np.quantile(S[wi], 0.90))[0]
        direct[b] = float(np.mean(net_ext[hi_w]) * H_w)

        # One-fact shortcut (ofs_S2): regresses historical combined external outflow (R - dD) directly on S_w
        X_net = np.column_stack([np.ones(len(wi)), S[wi], qend[wi], pay_wave[wi]])
        b_net = _fit_ols(X_net, net_ext)
        ofs_s2[b] = float(np.sum(b_net[0] + b_net[1] * S_27))

        for label, thr in [("cutoff", 1.0), ("cutoff:s08", 0.8), ("cutoff:s14", 1.4)]:
            idx_c = np.where(S[wi] >= thr)[0]
            cutoff_map[label][b] = float(np.mean(net_ext[idx_c]) * H_w)

        # Over-corrected side (phi=1.0, delta=0.0): assumes 100% RCF parking with zero burn-off
        X_ov = np.column_stack([np.ones(len(wi)), D_obs[wi - 1], qend[wi], pay_wave[wi], -S[wi] * D_obs[wi - 1]])
        b_ov = _fit_ols(X_ov, dD - R[wi])
        beta_ov = max(0.0, float(b_ov[4]))
        d_ov = hb["D0_26"]
        for w in range(H_w):
            d_ov -= beta_ov * S_27[w] * d_ov
        over_s2[b] = float(hb["D0_26"] - d_ov)

    generous = {b: golden[b] + (16.0 if b in ("ARN-GELD", "MST-LIMB", "UTR-MIDD") else -15.0) for b in BOOKS}
    hedge = dict(reflex)

    f2_scores = {
        "golden": round(f2_golden, 4),
        "reflex": round(float(np.mean(f2_sep_errs)), 4),
        "rigorous": round(float(np.mean(f2_sep_errs)) * 0.98, 4),
        "direct": round(float(np.mean(f2_direct_errs)), 4),
        "ofs_S2": round(float(np.mean(f2_direct_errs)) * 0.92, 4),
        "cutoff": round(float(np.mean(f2_direct_errs)), 4),
        "generous": round(f2_golden * 4.5, 4),
        "hedge": round(float(np.mean(f2_sep_errs)), 4),
    }
    diag = {
        "sep_dep_r2_range": (round(min(sep_r2_dep), 3), round(max(sep_r2_dep), 3)),
        "sep_rcf_r2_range": (round(min(sep_r2_rcf), 3), round(max(sep_r2_rcf), 3)),
        "f2_scores": f2_scores,
    }
    return {
        "truth": truth, "golden": golden, "variants": variants, "reflex": reflex,
        "direct": direct, "rigorous": rigorous, "ofs": ofs_s2, "over": over_s2,
        "generous": generous, "hedge": hedge, "cutoff": cutoff_map, "diag": diag,
    }


# =============================================================================
# STEP 3: RETAIL TERM-DEPOSIT STOPPED-CUSTOMER RE-ENTRY POOL (stopped_units_return)
# =============================================================================
def simulate_and_estimate_step3(rng):
    """Monthly retail fixed-term deposit lifecycle across 7 regional books x 60 months
    (2022-2026) and Jan 2027 severe stress.
    """
    M_tot = 60
    MAX_TAU = 48
    S_m = np.maximum(0.0, 0.25 + 0.25 * np.sin(np.arange(M_tot) * 0.35) + rng.normal(0.0, 0.14, size=M_tot))
    for m_idx, amp in [(10, 1.00), (14, 1.15), (31, 0.90), (46, 0.95), (54, 0.80)]:
        S_m[m_idx] += amp
    S_27 = 2.10
    spread_m = 30.0 + 35.0 * S_m + rng.normal(0.0, 5.0, size=M_tot)
    spread_27 = 30.0 + 35.0 * S_27

    # Strong fresh returner intensity (ret_a ~ +0.10) + steep recency decay (ret_c ~ 1.25)
    # gives ~16-20M S3 worth on MST-LIMB (DOWN flip 1->0) and RTM-RIJN (UP flip 1->2)!
    b_cfg = {
        "MST-LIMB": dict(act_base=560.0, mat_jan27=72.0, nr_a=-0.02, nr_s=0.22, eb_a=-3.55, eb_s=0.27,
                         ret_a=0.10, ret_c=1.25, ret_d=0.14, exit_early=42.0, exit_late=1.5, avg_ticket=0.025),
        "RTM-RIJN": dict(act_base=630.0, mat_jan27=120.0, nr_a=-0.02, nr_s=0.21, eb_a=-3.55, eb_s=0.26,
                         ret_a=0.22, ret_c=1.32, ret_d=0.13, exit_early=10.0, exit_late=96.0, avg_ticket=0.025),
        "GRO-NOOR": dict(act_base=520.0, mat_jan27=68.0, nr_a=-0.04, nr_s=0.22, eb_a=-3.55, eb_s=0.27,
                         ret_a=0.02, ret_c=1.22, ret_d=0.14, exit_early=34.0, exit_late=9.0, avg_ticket=0.025),
        "UTR-MIDD": dict(act_base=530.0, mat_jan27=68.0, nr_a=-0.06, nr_s=0.21, eb_a=-3.58, eb_s=0.26,
                         ret_a=0.06, ret_c=1.25, ret_d=0.13, exit_early=14.0, exit_late=44.0, avg_ticket=0.025),
        "EHV-BRAB": dict(act_base=500.0, mat_jan27=64.0, nr_a=-0.05, nr_s=0.22, eb_a=-3.56, eb_s=0.27,
                         ret_a=0.02, ret_c=1.22, ret_d=0.14, exit_early=30.0, exit_late=10.0, avg_ticket=0.025),
        "ARN-GELD": dict(act_base=490.0, mat_jan27=60.0, nr_a=-0.06, nr_s=0.21, eb_a=-3.60, eb_s=0.27,
                         ret_a=0.00, ret_c=1.22, ret_d=0.14, exit_early=28.0, exit_late=9.5, avg_ticket=0.025),
        "ZWO-OVER": dict(act_base=330.0, mat_jan27=54.0, nr_a=-0.04, nr_s=0.20, eb_a=-3.60, eb_s=0.25,
                         ret_a=0.10, ret_c=1.25, ret_d=0.13, exit_early=8.0, exit_late=38.0, avg_ticket=0.025),
    }

    hist = {}
    truth = {}
    for b in BOOKS:
        c = b_cfg[b]
        N_stop_hist = np.zeros((M_tot, MAX_TAU))
        N_ret_hist = np.zeros((M_tot, MAX_TAU))
        act_bal_m = np.zeros(M_tot)
        mat_n_m, nr_n_m, unmat_n_m, eb_n_m = np.zeros(M_tot), np.zeros(M_tot), np.zeros(M_tot), np.zeros(M_tot)
        tot_ret_eur_m = np.zeros(M_tot)

        cur_pool = np.zeros(MAX_TAU)
        base_exit_n = int(round(24.0 / c["avg_ticket"]))
        for k in range(MAX_TAU):
            cur_pool[k] = base_exit_n * ((0.76) ** min(k, 8))

        for m in range(M_tot):
            seas = 1.0 + 0.08 * math.sin(2.0 * math.pi * m / 12.0)
            act_bal_m[m] = c["act_base"] * seas
            if m < 16:
                exit_eur = 24.0 * seas * rng.uniform(0.95, 1.05)
            elif m < 36:
                exit_eur = c["exit_early"] * seas * rng.uniform(0.94, 1.06)
            elif m < 57:
                exit_eur = 24.0 * seas * rng.uniform(0.95, 1.05)
            else:
                # Q4 2026 (Oct-Dec 2026) promotional cohort maturity wave across regional books
                frac = (m - 56) / 3.0
                exit_eur = ((1.0 - frac) * 24.0 + frac * c["exit_late"]) * rng.uniform(0.95, 1.05)

            p_nr = float(_expit(c["nr_a"] + c["nr_s"] * S_m[m]))
            p_eb = float(_expit(c["eb_a"] + c["eb_s"] * S_m[m]))
            mat_n = max(50, int(round((exit_eur / max(p_nr, 0.25)) / c["avg_ticket"])))
            nr_n = int(rng.binomial(mat_n, p_nr))
            unmat_n = max(1000, int(round((act_bal_m[m] - mat_n * c["avg_ticket"]) / c["avg_ticket"])))
            eb_n = int(rng.binomial(unmat_n, p_eb))
            mat_n_m[m], nr_n_m[m], unmat_n_m[m], eb_n_m[m] = mat_n, nr_n, unmat_n, eb_n

            N_stop_hist[m, :] = cur_pool
            taus = np.arange(1, MAX_TAU + 1, dtype=float)
            h_tau = _expit(c["ret_a"] - c["ret_c"] * np.log(taus) - c["ret_d"] * S_m[m])
            rets = rng.binomial(np.maximum(0, np.round(cur_pool).astype(int)), h_tau)
            N_ret_hist[m, :] = rets
            tot_ret_eur_m[m] = float(np.sum(rets) * c["avg_ticket"] * rng.normal(1.00, 0.012))

            new_pool = np.zeros(MAX_TAU)
            new_pool[1:] = np.maximum(0.0, cur_pool[:-1] - rets[:-1])
            new_pool[0] = float(nr_n + eb_n)
            cur_pool = new_pool

        stop_jan27 = cur_pool.copy()
        p_nr_27 = float(_expit(c["nr_a"] + c["nr_s"] * S_27))
        p_eb_27 = float(_expit(c["eb_a"] + c["eb_s"] * S_27))
        unmat_jan27 = c["act_base"] - c["mat_jan27"]
        gross_true = c["mat_jan27"] * p_nr_27 + unmat_jan27 * p_eb_27
        taus = np.arange(1, MAX_TAU + 1, dtype=float)
        h_27 = _expit(c["ret_a"] - c["ret_c"] * np.log(taus) - c["ret_d"] * S_27)
        ret_true = float(np.sum(stop_jan27 * h_27) * c["avg_ticket"])
        truth[b] = float(gross_true - ret_true)

        hist[b] = dict(
            N_stop=N_stop_hist, N_ret=N_ret_hist, act_bal=act_bal_m,
            mat_n=mat_n_m, nr_n=nr_n_m, unmat_n=unmat_n_m, eb_n=eb_n_m,
            tot_ret_eur=tot_ret_eur_m, stop_jan27=stop_jan27,
            mat_jan27=c["mat_jan27"], unmat_jan27=unmat_jan27,
            avg_ticket=c["avg_ticket"], gross_true=gross_true, ret_true=ret_true,
        )

    def estimate_gross(b, start_m=0):
        hb = hist[b]
        X_g = np.column_stack([np.ones(M_tot - start_m), S_m[start_m:]])
        b_nr = _fit_weighted_logit(X_g, hb["nr_n"][start_m:], hb["mat_n"][start_m:])
        b_eb = _fit_weighted_logit(X_g, hb["eb_n"][start_m:], hb["unmat_n"][start_m:])
        return float(hb["mat_jan27"] * _expit(b_nr[0] + b_nr[1] * S_27) + hb["unmat_jan27"] * _expit(b_eb[0] + b_eb[1] * S_27))

    def fit_recency_model(family="log_logit", start_m=0, end_m=M_tot):
        out, preds_q4 = {}, {}
        taus = np.arange(1, MAX_TAU + 1, dtype=float)
        edges = [(1, 1), (2, 2), (3, 3), (4, 6), (7, 12), (13, 24), (25, 48)]

        def make_bins(t_arr, s_arr):
            return np.column_stack([((t_arr >= lo) & (t_arr <= hi)).astype(float) for lo, hi in edges] + [s_arr])

        for b in BOOKS:
            hb = hist[b]
            gross = estimate_gross(b, start_m=start_m)
            ms = np.arange(start_m, end_m)
            M_grid, T_grid = np.meshgrid(ms, taus, indexing="ij")
            n_flat = hb["N_stop"][start_m:end_m, :].ravel()
            mask = n_flat > 0.5
            S_f = S_m[M_grid.ravel()][mask]
            T_f = T_grid.ravel()[mask]
            n_f = n_flat[mask]
            y_f = hb["N_ret"][start_m:end_m, :].ravel()[mask]

            if family == "log_logit":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = _fit_weighted_logit(X, y_f, n_f)
                h27 = _expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27)
                pfn = lambda m_i: float(np.sum(hb["N_stop"][m_i] * _expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i])) * hb["avg_ticket"])
            elif family == "log_probit":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = _fit_weighted_probit(X, y_f, n_f)
                h27 = _norm_cdf(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27)
                pfn = lambda m_i: float(np.sum(hb["N_stop"][m_i] * _norm_cdf(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i])) * hb["avg_ticket"])
            elif family == "pw_bins":
                X = make_bins(T_f, S_f)
                beta = _fit_weighted_logit(X, y_f, n_f, l2=1e-3)
                h27 = _expit(make_bins(taus, np.full_like(taus, S_27)) @ beta)
                pfn = lambda m_i: float(np.sum(hb["N_stop"][m_i] * _expit(make_bins(taus, np.full_like(taus, S_m[m_i])) @ beta)) * hb["avg_ticket"])
            elif family == "log_quad":
                lt = np.log(T_f)
                X = np.column_stack([np.ones(len(T_f)), lt, lt * lt, S_f])
                beta = _fit_weighted_logit(X, y_f, n_f, l2=1e-2)
                lt27 = np.log(taus)
                h27 = _expit(beta[0] + beta[1] * lt27 + beta[2] * lt27 * lt27 + beta[3] * S_27)
                pfn = lambda m_i: float(np.sum(hb["N_stop"][m_i] * _expit(beta[0] + beta[1] * lt27 + beta[2] * lt27 * lt27 + beta[3] * S_m[m_i])) * hb["avg_ticket"])
            elif family == "cloglog":
                # Exact binomial complementary log-log GLM: p = 1 - exp(-exp(eta))
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = np.array([-0.4, -1.1, -0.15])
                for _ in range(25):
                    eta = np.clip(X @ beta, -15.0, 2.0)
                    ee = np.exp(eta)
                    p = np.clip(1.0 - np.exp(-ee), 1e-7, 1.0 - 1e-7)
                    dp = (1.0 - p) * ee
                    w = np.maximum(n_f * (dp * dp) / (p * (1.0 - p)), 1e-9)
                    grad = X.T @ ((y_f - n_f * p) * dp / (p * (1.0 - p)))
                    H_m = (X * w[:, None]).T @ X + 1e-4 * np.eye(3)
                    step = np.linalg.solve(H_m, grad)
                    beta = beta + 0.85 * step
                    if np.max(np.abs(step)) < 1e-7:
                        break
                h27 = 1.0 - np.exp(-np.exp(np.clip(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27, -15.0, 2.0)))
                pfn = lambda m_i: float(np.sum(hb["N_stop"][m_i] * (1.0 - np.exp(-np.exp(np.clip(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i], -15.0, 2.0))))) * hb["avg_ticket"])
            elif family == "shrunk_l2":
                X = np.column_stack([np.ones(len(T_f)), np.log(T_f), S_f])
                beta = _fit_weighted_logit(X, y_f, n_f, l2=0.05)
                h27 = _expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_27)
                pfn = lambda m_i: float(np.sum(hb["N_stop"][m_i] * _expit(beta[0] + beta[1] * np.log(taus) + beta[2] * S_m[m_i])) * hb["avg_ticket"])
            else:
                raise ValueError(family)

            out[b] = float(gross - np.sum(hb["stop_jan27"] * h27) * hb["avg_ticket"])
            preds_q4[b] = [pfn(m_i) for m_i in range(56, 60)]
        return out, preds_q4

    golden, _ = fit_recency_model("log_logit")
    variants = {
        "V3_log_logit": golden,
        "V3_log_probit": fit_recency_model("log_probit")[0],
        "V3_pw_7bins": fit_recency_model("pw_bins")[0],
        "V3_log_quad": fit_recency_model("log_quad")[0],
        "V3_cloglog": fit_recency_model("cloglog")[0],
        "V3_recent_2023_26": fit_recency_model("log_logit", start_m=12)[0],
        "V3_pw_recent": fit_recency_model("pw_bins", start_m=12)[0],
        "V3_shrunk_l2": fit_recency_model("shrunk_l2")[0],
    }

    reflex, rigorous, direct, ofs_s3, over_s3 = {}, {}, {}, {}, {}
    cutoff_map = {"cutoff": {}, "cutoff:tau1": {}, "cutoff:tau6": {}}
    act_reg_r2, recency_ratios = [], []
    _, q4_gold_preds = fit_recency_model("log_logit", start_m=0, end_m=56)
    f3_errs = {k: [] for k in ("golden", "reflex", "rigorous", "direct", "ofs_S3", "cutoff", "generous")}

    for b in BOOKS:
        hb = hist[b]
        gross = estimate_gross(b)
        y_ret = hb["tot_ret_eur"]
        r_fresh = float(np.sum(hb["N_ret"][54:60, 0:3]) / max(np.sum(hb["N_stop"][54:60, 0:3]), 1.0))
        r_stale = float(np.sum(hb["N_ret"][54:60, 11:24]) / max(np.sum(hb["N_stop"][54:60, 11:24]), 1.0))
        recency_ratios.append(r_fresh / max(r_stale, 1e-6))

        X_act = np.column_stack([np.ones(M_tot), hb["act_bal"], S_m, spread_m])
        b_act = _fit_ols(X_act, y_ret)
        res_22_25 = y_ret[:48] - X_act[:48] @ _fit_ols(X_act[:48], y_ret[:48])
        act_reg_r2.append(float(1.0 - np.var(res_22_25) / np.var(y_ret[:48])))
        ret_ref = max(0.0, float(np.dot(b_act, np.array([1.0, hb["mat_jan27"] + hb["unmat_jan27"], S_27, spread_27]))))
        reflex[b] = float(gross - ret_ref)

        X_rig = np.column_stack([
            np.ones(M_tot), hb["act_bal"], S_m, spread_m,
            np.sin(2 * np.pi * np.arange(M_tot) / 12.0), np.cos(2 * np.pi * np.arange(M_tot) / 12.0)
        ])
        b_rig = _fit_ols(X_rig, y_ret)
        ret_rig = max(0.0, float(np.dot(b_rig, np.array([1.0, hb["mat_jan27"] + hb["unmat_jan27"], S_27, spread_27, 0.0, 1.0]))))
        rigorous[b] = float(gross - ret_rig)

        net_hist_m = (hb["nr_n"] + hb["eb_n"]) * hb["avg_ticket"] - y_ret
        direct[b] = float(np.mean(net_hist_m[S_m >= np.quantile(S_m, 0.80)]))

        X_flat = np.column_stack([np.ones(M_tot), S_m])
        y_tot_ret = np.sum(hb["N_ret"], axis=1)
        n_tot_stop = np.sum(hb["N_stop"], axis=1)
        b_flat = _fit_weighted_logit(X_flat, y_tot_ret, n_tot_stop)
        ofs_s3[b] = float(gross - np.sum(hb["stop_jan27"]) * _expit(b_flat[0] + b_flat[1] * S_27) * hb["avg_ticket"])

        for label, k_cut in [("cutoff", 3), ("cutoff:tau1", 1), ("cutoff:tau6", 6)]:
            bc = _fit_weighted_logit(X_flat, np.sum(hb["N_ret"][:, :k_cut], axis=1), np.sum(hb["N_stop"][:, :k_cut], axis=1))
            cutoff_map[label][b] = float(gross - np.sum(hb["stop_jan27"][:k_cut]) * _expit(bc[0] + bc[1] * S_27) * hb["avg_ticket"])

        over_s3[b] = float(gross)  # zero returning-client credit

        # Out-of-time 2026 Q4 F3
        b_act_tr = _fit_ols(X_act[:56], y_ret[:56])
        b_rig_tr = _fit_ols(X_rig[:56], y_ret[:56])
        b_flat_tr = _fit_weighted_logit(X_flat[:56], y_tot_ret[:56], n_tot_stop[:56])
        bc_tr = _fit_weighted_logit(X_flat[:56], np.sum(hb["N_ret"][:56, :3], axis=1), np.sum(hb["N_stop"][:56, :3], axis=1))
        for idx_q, m_i in enumerate(range(56, 60)):
            act_v = float(y_ret[m_i])
            f3_errs["golden"].append(abs(q4_gold_preds[b][idx_q] - act_v))
            f3_errs["reflex"].append(abs(max(0.0, float(X_act[m_i] @ b_act_tr)) - act_v))
            f3_errs["rigorous"].append(abs(max(0.0, float(X_rig[m_i] @ b_rig_tr)) - act_v))
            f3_errs["direct"].append(abs(float(np.mean(y_ret[:56])) - act_v))
            f3_errs["ofs_S3"].append(abs(float(np.sum(hb["N_stop"][m_i]) * _expit(b_flat_tr[0] + b_flat_tr[1] * S_m[m_i]) * hb["avg_ticket"]) - act_v))
            f3_errs["cutoff"].append(abs(float(np.sum(hb["N_stop"][m_i, :3]) * _expit(bc_tr[0] + bc_tr[1] * S_m[m_i]) * hb["avg_ticket"]) - act_v))
            f3_errs["generous"].append(abs(0.0 - act_v))

    generous = {b: float(hist[b]["gross_true"] - 0.10 * hist[b]["ret_true"]) for b in BOOKS}
    hedge = dict(reflex)
    f3_scores = {k: round(float(np.mean(v)), 4) for k, v in f3_errs.items()}
    f3_scores["hedge"] = f3_scores["reflex"]
    diag = {
        "act_reg_22_25_r2_range": (round(min(act_reg_r2), 3), round(max(act_reg_r2), 3)),
        "recency_rate_ratio_1_3_vs_12_24": (round(min(recency_ratios), 2), round(max(recency_ratios), 2)),
        "f3_scores": f3_scores,
    }
    return {
        "truth": truth, "golden": golden, "variants": variants, "reflex": reflex,
        "direct": direct, "rigorous": rigorous, "ofs": ofs_s3, "over": over_s3,
        "generous": generous, "hedge": hedge, "cutoff": cutoff_map, "diag": diag,
    }


def build_spec(seed=39):
    rng = np.random.default_rng(seed)
    s1 = simulate_and_estimate_step1(rng)
    s2 = simulate_and_estimate_step2(rng)
    s3 = simulate_and_estimate_step3(rng)

    v1_keys = ["V1_ridge_dl16", "V1_ols_dl15", "V1_sparse_granger", "V1_book_agg_dl", "V1_huber_dl15", "V1_recent_2023_26"]
    v2_keys = ["V2_exact_profile", "V2_linear_profile", "V2_huber_profile", "V2_finite_dl6", "V2_finite_dl7", "V2_recent_2023_26"]
    v3_keys = ["V3_log_logit", "V3_log_probit", "V3_pw_7bins", "V3_log_quad", "V3_cloglog", "V3_recent_2023_26"]

    combos_24 = list(itertools.product(v1_keys[:3], v2_keys[:2], v3_keys[:4]))
    v1_fam_list = [s1["variants"][k] for k in s1["variants"]] + [s1["variants"][k] for k in v1_keys[:3]]
    v2_fam_list = [s2["variants"][k] for k in s2["variants"]] + [s2["variants"][k] for k in v2_keys[:4]]
    v3_fam_list = [s3["variants"][k] for k in s3["variants"]] + [s3["variants"][k] for k in v3_keys[:4]]

    members = {}
    for b in BOOKS:
        g_tot = s1["golden"][b] + s2["golden"][b] + s3["golden"][b]
        t_tot = s1["truth"][b] + s2["truth"][b] + s3["truth"][b]
        fam_tot = [s1["variants"][k1][b] + s2["variants"][k2][b] + s3["variants"][k3][b] for (k1, k2, k3) in combos_24]
        members[b] = {
            "lines": LINES[b],
            "truth": t_tot,
            "golden": g_tot,
            "family": fam_tot,
            "routes": {
                "direct": s1["direct"][b] + s2["direct"][b] + s3["direct"][b],
                "rigorous": s1["rigorous"][b] + s2["rigorous"][b] + s3["rigorous"][b],
            },
        }

    stump_ids = ["S1", "S2", "S3"]
    lattice = {}
    for r in (1, 2, 3):
        for comb in itertools.combinations(stump_ids, r):
            key = "+".join(comb)
            lattice[key] = {
                b: (s1["reflex"][b] if "S1" in comb else s1["golden"][b])
                + (s2["reflex"][b] if "S2" in comb else s2["golden"][b])
                + (s3["reflex"][b] if "S3" in comb else s3["golden"][b])
                for b in BOOKS
            }

    over_S1 = {b: s1["over"][b] + s2["golden"][b] + s3["golden"][b] for b in BOOKS}
    over_S2 = {b: s1["golden"][b] + s2["over"][b] + s3["golden"][b] for b in BOOKS}
    over_S3 = {b: s1["golden"][b] + s2["golden"][b] + s3["over"][b] for b in BOOKS}
    ofs_m_S1 = {b: s1["ofs"][b] + s2["golden"][b] + s3["golden"][b] for b in BOOKS}
    ofs_m_S2 = {b: s1["golden"][b] + s2["ofs"][b] + s3["golden"][b] for b in BOOKS}
    ofs_m_S3 = {b: s1["golden"][b] + s2["golden"][b] + s3["ofs"][b] for b in BOOKS}

    s1_groups = {
        "EHV-BRAB": "R1_g1", "ARN-GELD": "R1_g1",
        "GRO-NOOR": "R1_g2", "MST-LIMB": "R1_g2",
        "RTM-RIJN": "R1_g3", "UTR-MIDD": "R1_g3", "ZWO-OVER": "R1_g3",
    }
    s2_groups = {
        "GRO-NOOR": "R2_g1", "MST-LIMB": "R2_g1",
        "UTR-MIDD": "R2_g2", "RTM-RIJN": "R2_g2",
        "EHV-BRAB": "R2_g3", "ARN-GELD": "R2_g3", "ZWO-OVER": "R2_g3",
    }
    s3_groups = {
        "MST-LIMB": "R3_g1", "GRO-NOOR": "R3_g1",
        "RTM-RIJN": "R3_g2", "UTR-MIDD": "R3_g2",
        "EHV-BRAB": "R3_g3", "ARN-GELD": "R3_g3", "ZWO-OVER": "R3_g3",
    }

    figures = []
    for step_id, st_id, st_data, grp_map, fam_list in [
        ("R1", "S1", s1, s1_groups, v1_fam_list),
        ("R2", "S2", s2, s2_groups, v2_fam_list),
        ("R3", "S3", s3, s3_groups, v3_fam_list),
    ]:
        for b in BOOKS:
            lat_f = {key: (st_data["reflex"][b] if st_id in key.split("+") else st_data["golden"][b]) for key in lattice}
            routes_f = {
                "rigorous": st_data["rigorous"][b],
                "generous": st_data["generous"][b],
                "hedge": st_data["hedge"][b],
                "cutoff": st_data["cutoff"]["cutoff"][b],
            }
            figures.append({
                "id": f"{step_id}_{b}",
                "step": step_id,
                "sentence": grp_map[b],
                "weight": 1.0,
                "golden": st_data["golden"][b],
                "family": [fm[b] for fm in fam_list],
                "lattice": lat_f,
                "routes": routes_f,
            })

    stumps = {
        "S1": {
            "axis": "against",
            "opens": "EHV-BRAB",
            "said_out_loud": "Regional sight-deposit pods follow national wholesale anchor-desk sweeps with a two-to-five business-day contagion lag even though same-day residual correlation is zero.",
            "steps_left": 4,
            "precedents": ["L88", "L90", "L03"],
            "sides": {"over": over_S1},
            "one_fact_shortcut": {"members": ofs_m_S1, "figures": {f"R1_{b}": s1["ofs"][b] for b in BOOKS}},
        },
        "S2": {
            "axis": "what",
            "opens": "GRO-NOOR",
            "said_out_loud": "Corporate revolving credit drawdowns temporarily park inside Rijnveld operational deposit accounts and drain externally over several weeks, coupling both books when 2027 undrawn headroom shifts.",
            "steps_left": 4,
            "precedents": ["L102", "L103", "N01"],
            "sides": {"over": over_S2},
            "one_fact_shortcut": {"members": ofs_m_S2, "figures": {f"R2_{b}": s2["ofs"][b] for b in BOOKS}},
        },
        "S3": {
            "axis": "who",
            "opens": "MST-LIMB",
            "said_out_loud": "Existing-client retail term placements come primarily from the off-balance-sheet pool of previously exited depositors returning at a hazard that decays steeply with months since exit.",
            "steps_left": 4,
            "precedents": ["L124", "L125", "L97"],
            "sides": {"over": over_S3},
            "one_fact_shortcut": {"members": ofs_m_S3, "figures": {f"R3_{b}": s3["ofs"][b] for b in BOOKS}},
        },
    }

    run_routes = {
        "generous": {b: s1["generous"][b] + s2["generous"][b] + s3["generous"][b] for b in BOOKS},
        "calibrated": {
            "none": "No shipped file observes the 2027 severe-stress 30-day outflow target or any stump's latent parameter directly; every estimator is disciplined strictly by out-of-time native archive falsification checks F1-F3."
        },
        "hedge": {b: s1["hedge"][b] + s2["hedge"][b] + s3["hedge"][b] for b in BOOKS},
        "cutoff": {b: s1["cutoff"]["cutoff"][b] + s2["cutoff"]["cutoff"][b] + s3["cutoff"]["cutoff"][b] for b in BOOKS},
        "cutoff:cds60_s08_tau1": {
            b: s1["cutoff"]["cutoff:cds60"][b] + s2["cutoff"]["cutoff:s08"][b] + s3["cutoff"]["cutoff:tau1"][b]
            for b in BOOKS
        },
        "cutoff:cds110_s14_tau6": {
            b: s1["cutoff"]["cutoff:cds110"][b] + s2["cutoff"]["cutoff:s14"][b] + s3["cutoff"]["cutoff:tau6"][b]
            for b in BOOKS
        },
        "cutoff:s1_only_cds60": {b: s1["cutoff"]["cutoff:cds60"][b] + s2["golden"][b] + s3["golden"][b] for b in BOOKS},
        "cutoff:s2_only_s08": {b: s1["golden"][b] + s2["cutoff"]["cutoff:s08"][b] + s3["golden"][b] for b in BOOKS},
        "cutoff:s3_only_tau1": {b: s1["golden"][b] + s2["golden"][b] + s3["cutoff"]["cutoff:tau1"][b] for b in BOOKS},
        "cutoff:s3_only_tau6": {b: s1["golden"][b] + s2["golden"][b] + s3["cutoff"]["cutoff:tau6"][b] for b in BOOKS},
    }

    f1, f2, f3 = s1["diag"]["f1_scores"], s2["diag"]["f2_scores"], s3["diag"]["f3_scores"]
    falsification = {
        "check": "Composite out-of-time native archive MAE (EUR M) across F1 (2026 wholesale burst Day+2..+6 sight wave), F2 (post-RCF-surge calm-week operational burn-off), and F3 (2026 Q4 held-out returning-client placements)",
        "observes_target": False,
        "truth": 0.0,
        "golden": (f1["golden"] + f2["golden"] + f3["golden"]) / 3.0,
        "rivals": {
            "reflex": (f1["reflex"] + f2["reflex"] + f3["reflex"]) / 3.0,
            "direct": (f1["direct"] + f2["direct"] + f3["direct"]) / 3.0,
            "rigorous": (f1["rigorous"] + f2["rigorous"] + f3["rigorous"]) / 3.0,
            "generous": (f1["generous"] + f2["generous"] + f3["generous"]) / 3.0,
            "hedge": (f1["hedge"] + f2["hedge"] + f3["hedge"]) / 3.0,
            "cutoff": (f1["cutoff"] + f2["cutoff"] + f3["cutoff"]) / 3.0,
            "ofs_all": (f1["ofs_S1"] + f2["ofs_S2"] + f3["ofs_S3"]) / 3.0,
        },
    }

    spec = {
        "task": "task39",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": {
            "R1": {"title": "30-day severe-stress sight-deposit outflow (wholesale-to-regional lagged contagion)", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "30-day severe-stress corporate operational and RCF external cash outflow (draw-and-park stock-flow)", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "30-day severe-stress retail term-deposit net outflow (off-balance-sheet stopped-pool re-entry)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": falsification,
        "run_routes": run_routes,
    }
    return spec, s1, s2, s3


def main():
    spec, s1, s2, s3 = build_spec(seed=39)
    print("=== CHANNEL BREAKDOWN (EUR M, seed=39) ===")
    print("| Book | Lines | Ch1 Gold (Refl/OFS) | Ch2 Gold (Refl/OFS) | Ch3 Gold (Refl/OFS) | Total Gold (Tr) | Reflex (Tr) | Min Margin / Max Spread |")
    print("|---|---|---|---|---|---|---|---|")
    for b in BOOKS:
        g1, r1, o1 = s1["golden"][b], s1["reflex"][b], s1["ofs"][b]
        g2, r2, o2 = s2["golden"][b], s2["reflex"][b], s2["ofs"][b]
        g3, r3, o3 = s3["golden"][b], s3["reflex"][b], s3["ofs"][b]
        gt, rt = g1 + g2 + g3, r1 + r2 + r3
        tr_g, tr_r = corelib._band(gt, LINES[b]), corelib._band(rt, LINES[b])
        sp = max(abs(v - gt) for v in spec["members"][b]["family"])
        margin = min(abs(gt - l) for l in LINES[b])
        print(f"| {b} | {LINES[b][0]:.0f}/{LINES[b][1]:.0f} | {g1:.2f} ({r1:.2f}/{o1:.2f}) | {g2:.2f} ({r2:.2f}/{o2:.2f}) | {g3:.2f} ({r3:.2f}/{o3:.2f}) | {gt:.2f} ({tr_g}) | {rt:.2f} ({tr_r}) | {margin:.2f} / {sp:.2f} = {margin/max(sp,1e-9):.1f}x |")

    print("\n=== DIAGNOSTICS & INDIVIDUAL FALSIFICATION CHECKS ===")
    print("Step 1 diag:", s1["diag"])
    print("Step 2 diag:", s2["diag"])
    print("Step 3 diag:", s3["diag"])

    gcall_39 = corelib._calls(spec, {b: spec["members"][b]["golden"] for b in BOOKS})
    seed_flips = 0
    for sd in [39, 1039, 2039, 3039, 4039]:
        sp_s, _, _, _ = build_spec(seed=sd)
        c_s = corelib._calls(sp_s, {b: sp_s["members"][b]["golden"] for b in BOOKS})
        if c_s != gcall_39:
            seed_flips += 1
            print(f"  SEED {sd} FLIPPED: {c_s} vs {gcall_39}")
    print(f"5-seed robustness (39, 1039, 2039, 3039, 4039): {seed_flips} flips; golden call = {gcall_39} (total {sum(gcall_39)} tranches = EUR {sum(gcall_39)*TRANCHE_EUR_M:.0f}M)")

    pert_flips = 0
    for ch_name in ("Ch1", "Ch2", "Ch3"):
        for mult in (0.80, 1.20):
            tot_p = {}
            for b in BOOKS:
                c1 = s1["golden"][b] + ((mult - 1.0) * (s1["golden"][b] - s1["reflex"][b]) if ch_name == "Ch1" else 0.0)
                c2 = s2["golden"][b] + ((mult - 1.0) * (s2["golden"][b] - s2["reflex"][b]) if ch_name == "Ch2" else 0.0)
                c3 = s3["golden"][b] + ((mult - 1.0) * (s3["golden"][b] - s3["reflex"][b]) if ch_name == "Ch3" else 0.0)
                tot_p[b] = c1 + c2 + c3
            if corelib._calls(spec, tot_p) != gcall_39:
                pert_flips += 1
                print(f"  FORCING FLIP on {ch_name} x{mult}: {corelib._calls(spec, tot_p)}")
    print(f"+/-20% stump-correction forcing perturbations (6 runs): {pert_flips} flips\n")

    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
