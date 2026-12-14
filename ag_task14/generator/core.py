#!/usr/bin/env python3
"""ag_task14 v6 core: Nordfjord Kraftsamband AS (Western Norway, NOK, Europe/Oslo)
Winter 2028/29 pumped-storage bilateral firm peak-shaving commitment band via multiplicative
Net Arbitrage Coverage Ratio (ACR_2029 = eta_rt * M_capture * A_firm).

Three independent ALL-HARD structural identification stumps (Level 5):
  S1 (eta_rt):    Simultaneous alpine catchment inflow confounding (synoptic Vestland rainfall/
                  snowmelt depresses NO5 spot prices, boosting pumping, while adding direct upper-
                  reservoir inflow, Cov(E_pump, U) > 0) where Statnett NO5 hourly grid-volatility
                  streams (wind imbalance, intertie flow ramp, continental spread delta) have ZERO
                  linear first-stage mean shift on pumping (linear 2SLS F < 4, killing R221!), yet
                  strongly shift pumping variance Var(E_pump | X, Z) with homoskedastic alpine
                  inflow U (F_lewbel ~ 116). Identified uniquely by Lewbel (2012) generated-
                  instrument 2-step GMM / 2SLS (Z^2, linear Z, MAD), Rigobon (2003) tercile regime
                  IV, and Heteroskedastic Bivariate Gaussian MLE.
                  OLS/GAM/XGBoost (~0.90, R^2 = 0.959) beats IV on CV while biasing eta_rt up +20%;
                  linear 2SLS fails weak-IV F < 4; high-vol Q4 OLS (~0.83) still misses +11%.
  S2 (M_capture): First-price Pay-As-Bid -> Uniform Marginal Clearing with UNOBSERVED AUCTION-LEVEL
                  COMMON COST HETEROGENEITY C_{i,t} = A_t * X_{i,t} (Krasnokutskaya 2011 / Kotlarski
                  1967), where all N in {3,4,5} thermal/peaker bidders observe the auction's common
                  daily fuel/balancing shock A_t (within-auction log-bid corr ~0.864, p < 1e-300).
                  Raw N=5 winning Pay-As-Bid overstates E[C_(1:5)] by +18% (COMMIT_FULL), while
                  textbook symmetric i.i.d. IPV inversion (v5's R222 reflex!) mistakes cross-auction
                  Var(log A_t) for private cost dispersion, crashing E[C_(1:5)] by -23% (DECLINE_
                  MERCHANT) and doubling the within-tender cost range (+102%). Identified cleanly by
                  distribution-free-in-A Pairwise Log-Bid-Difference ECF/Variance inversion
                  (LogNormal/Gamma/InvGauss) and Adaptive Gauss-Hermite RE-MLE.
  S3 (A_firm):    Forward-looking Bellman dynamic discrete-choice overhaul policy (Rust 1987 NFXP /
                  Hotz-Miller CCP / Probit DDC, proven undefeated win L155 on v5!) under escalated
                  Winter 2028/29 peak wear (+1.65/mo) and 5.4x bilateral outage penalties at beta=0.96.
                  Static logit (+19%), deterministic downtime DP (+23%), and reduced-form logit
                  (+22%) push ACR into COMMIT_FULL, while myopic beta=0 scaling (-27%) crashes ACR
                  into DECLINE_MERCHANT.

Non-additive multiplicative/ratio underwriting gates (3-band call on single station):
  G1_Energy_Spread_Cov  = eta_rt * M_capture           (lines: [1.42, 1.72]; golden ~1.574)
  G2_Firm_Capture_Yield = M_capture * A_firm           (lines: [1.40, 1.64]; golden ~1.499)
  ACR_2029              = eta_rt * M_capture * A_firm  (lines: [1.04, 1.19]; golden ~1.124 -> COMMIT_REDUCED)
"""
from __future__ import annotations

import math
import os
import sys
from typing import Dict, List, Tuple

import numpy as np
from scipy import optimize, special, stats

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"),
)
import corelib  # noqa: E402

# =============================================================================
# FROZEN WORLD CONSTANTS (Nordfjord Kraftsamband AS, Western Norway, NOK)
# =============================================================================
SEED = 146028
ORG_NAME = "Nordfjord Kraftsamband AS"
AS_OF_DATE = "2028-02-18"

# Binding commercial underwriting lines: [REDUCED_FLOOR, FULL_HURDLE]
# Golden targets: eta_rt ~0.745, M_capture ~2.095, A_firm ~0.715
# => G1 ~1.561, G2 ~1.498, ACR_2029 ~1.116 -> COMMIT_REDUCED inside [1.04, 1.19)
G1_LINES = [1.42, 1.72]
G2_LINES = [1.40, 1.64]
ACR_LINES = [1.04, 1.19]

# Step 1: 12-hour pumped-storage operating shift blocks (1,080 operating days x 2 shifts = 2,160 blocks)
S1_N_DAYS = 1080
S1_SHIFTS_PER_DAY = 2
S1_N_SHIFTS = S1_N_DAYS * S1_SHIFTS_PER_DAY  # 2,160 12-hour dispatch blocks
S1_ETA_TRUE = 0.745
S1_HEAD_REF_M = 420.0
S1_BLOCK_DELIVERY_GWH = 250.0  # Filed Winter 2028/29 target turbine delivery block (GWh)

# Step 2: Historical k=1 Pay-As-Bid winter reserve tenders with unobserved common auction shock A_t
S2_N_LIST = (3, 4, 5)
S2_AUCTIONS_PER_N = 1200
S2_LOG_A_MU = math.log(460.0)
S2_LOG_A_SIGMA = 0.44
S2_LOG_X_SIGMA = 0.24
S2_P_PUMP_TRUE = 184.5  # Expected Winter 2028/29 NO5 off-peak pumping settlement price (NOK/MWh)
S2_N_RIVALS_2029 = 5    # 5 competing thermal/peaker bidders in Winter 2028/29 Uniform Marginal Clearing

# Step 3: Reversible Francis pump-turbine monthly overhaul panel (24 units x 350 active months = 4,200 obs/class)
S3_N_STATES = 20
S3_P_SLOW_PROBS = (0.55, 0.35, 0.10)        # Low-head cascade units: E[dx] = 0.55/mo
S3_P_FAST_PROBS = (0.20, 0.45, 0.35)        # High-head cascade units: E[dx] = 1.15/mo
S3_P_W29_PROBS = (0.10, 0.35, 0.35, 0.20)   # Winter 2028/29 bilateral peak duty: E[dx] = 1.65/mo
S3_BETA_DISC = 0.96                         # Filed monthly corporate discount factor (WACC basis)
S3_THETA1_TRUE = 0.32
S3_RC_TRUE = 10.5
S3_OH_DOWNTIME = 0.76                       # Unavailable fraction of a month during preventive overhaul
S3_FORCED_BASE = 0.004
S3_FORCED_SLOPE = 0.003
S3_LAM_HIST = 1.0
S3_LAM_W29 = 5.4
S3_OBS_PER_CLASS = 4200


# =============================================================================
# SHARED MATHEMATICAL HELPERS
# =============================================================================

def make_wear_transition(probs: Tuple[float, ...], n_states: int = S3_N_STATES) -> np.ndarray:
    P = np.zeros((n_states, n_states), dtype=float)
    for x in range(n_states):
        for dx, p in enumerate(probs):
            P[x, min(n_states - 1, x + dx)] += p
    return P


def solve_bellman_logit(
    theta1: float, rc: float, P_tr: np.ndarray, beta: float = S3_BETA_DISC, lam: float = 1.0
) -> Tuple[np.ndarray, np.ndarray]:
    n_s = P_tr.shape[0]
    EV = np.zeros(n_s, dtype=float)
    xa = np.arange(n_s, dtype=float)
    euler_g = 0.5772156649015329
    for _ in range(900):
        v0 = -lam * theta1 * xa + beta * (P_tr @ EV)
        v1 = -rc + beta * float(P_tr[0] @ EV)
        m = np.maximum(v0, v1)
        EV_n = m + np.log(np.exp(v0 - m) + np.exp(v1 - m)) + euler_g
        if float(np.max(np.abs(EV_n - EV))) < 1e-11:
            EV = EV_n
            break
        EV = EV_n
    v0 = -lam * theta1 * xa + beta * (P_tr @ EV)
    v1 = -rc + beta * float(P_tr[0] @ EV)
    p_oh = special.expit(v1 - v0)
    return p_oh, EV


def solve_bellman_probit(
    theta1: float, rc: float, P_tr: np.ndarray, beta: float = S3_BETA_DISC, lam: float = 1.0
) -> Tuple[np.ndarray, np.ndarray]:
    n_s = P_tr.shape[0]
    EV = np.zeros(n_s, dtype=float)
    xa = np.arange(n_s, dtype=float)
    for _ in range(900):
        v0 = -lam * theta1 * xa + beta * (P_tr @ EV)
        v1 = -rc + beta * float(P_tr[0] @ EV)
        d = v1 - v0
        EV_n = v0 + d * stats.norm.cdf(d) + stats.norm.pdf(d)
        if float(np.max(np.abs(EV_n - EV))) < 1e-11:
            EV = EV_n
            break
        EV = EV_n
    v0 = -lam * theta1 * xa + beta * (P_tr @ EV)
    v1 = -rc + beta * float(P_tr[0] @ EV)
    return stats.norm.cdf(v1 - v0), EV


def stationary_availability(p_oh: np.ndarray, P_tr: np.ndarray) -> Tuple[float, float, float, np.ndarray]:
    n_s = P_tr.shape[0]
    M = np.zeros((n_s, n_s), dtype=float)
    for x in range(n_s):
        M[x] = (1.0 - p_oh[x]) * P_tr[x] + p_oh[x] * P_tr[0]
    pi = np.full(n_s, 1.0 / n_s, dtype=float)
    for _ in range(400):
        pi_n = pi @ M
        if float(np.max(np.abs(pi_n - pi))) < 1e-13:
            pi = pi_n
            break
        pi = pi_n
    pi = np.maximum(pi, 0.0)
    pi = pi / float(np.sum(pi))
    forced = S3_FORCED_BASE + S3_FORCED_SLOPE * np.arange(n_s, dtype=float)
    unavail = float(np.sum(pi * (p_oh * S3_OH_DOWNTIME + (1.0 - p_oh) * forced)))
    oh_rate = float(np.sum(pi * p_oh))
    mean_x = float(np.sum(pi * np.arange(n_s, dtype=float)))
    return 1.0 - unavail, oh_rate, mean_x, pi


def build_ipv_bid_map(xg: np.ndarray, Sx: np.ndarray, N: int) -> np.ndarray:
    """Exact symmetric first-price procurement equilibrium bid b_N(x) on private cost grid xg."""
    SN = np.maximum(Sx ** (N - 1), 1e-300)
    dx = np.diff(xg)
    tail = np.zeros_like(xg)
    tail[:-1] = np.cumsum((0.5 * (SN[:-1] + SN[1:]) * dx)[::-1])[::-1]
    return xg + tail / SN


def _make_private_dist(family: str, sx: float, n_pts: int = 1200) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    if family == "lognorm":
        xg = np.exp(np.linspace(-4.5 * sx, 4.5 * sx, n_pts))
        return xg, stats.lognorm.pdf(xg, s=sx), stats.norm.sf(np.log(xg) / sx)
    if family == "gamma":
        k = 1.0 / (sx ** 2)
        lo = max(1e-4, float(stats.gamma.ppf(1e-6, a=k, scale=1.0 / k)))
        hi = float(stats.gamma.ppf(1.0 - 1e-6, a=k, scale=1.0 / k))
        xg = np.linspace(lo, hi, n_pts)
        return xg, stats.gamma.pdf(xg, a=k, scale=1.0 / k), stats.gamma.sf(xg, a=k, scale=1.0 / k)
    if family == "invgauss":
        mu_ig = sx ** 2
        lo = max(1e-4, float(stats.invgauss.ppf(1e-6, mu=mu_ig, scale=1.0 / mu_ig)))
        hi = float(stats.invgauss.ppf(1.0 - 1e-6, mu=mu_ig, scale=1.0 / mu_ig))
        xg = np.linspace(lo, hi, n_pts)
        return xg, stats.invgauss.pdf(xg, mu=mu_ig, scale=1.0 / mu_ig), stats.invgauss.sf(xg, mu=mu_ig, scale=1.0 / mu_ig)
    raise ValueError(family)


def exact_krasnokutskaya_truth() -> Tuple[np.ndarray, Dict[int, np.ndarray], float, float]:
    xg, fx, Sx = _make_private_dist("lognorm", S2_LOG_X_SIGMA, 4000)
    b_maps = {N: build_ipv_bid_map(xg, Sx, N) for N in S2_N_LIST}
    EA_true = math.exp(S2_LOG_A_MU + 0.5 * (S2_LOG_A_SIGMA ** 2))
    EX15 = float(np.trapezoid(xg * 5.0 * (Sx ** 4) * fx, xg))
    EX55 = float(np.trapezoid(xg * 5.0 * ((1.0 - Sx) ** 4) * fx, xg))
    return xg, b_maps, EA_true * EX15, EA_true * (EX55 - EX15)


# =============================================================================
# WORLD GENERATOR (PURE TRUTH SIMULATION)
# =============================================================================

def simulate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # --- STEP 1: 12-Hour Pumped-Storage Balance + Simultaneous Inflow + Statnett Grid Volatility ---
    # 1,080 operating days x 2 12-hour shifts (0=NIGHT 00:00-11:59, 1=DAY 12:00-23:59) = 2,160 blocks
    n_sh = S1_N_SHIFTS
    shift_idx = np.arange(n_sh)
    day_idx = shift_idx // S1_SHIFTS_PER_DAY
    is_day_shift = (shift_idx % S1_SHIFTS_PER_DAY).astype(float)
    month = (day_idx // 30) % 12

    head_m = S1_HEAD_REF_M + 14.0 * np.sin(2.0 * math.pi * day_idx / 365.0) + rng.normal(0.0, 5.2, n_sh)
    # Exogenous coastal/basin covariates (imperfect proxies for alpine inflow)
    precip_bergen = np.maximum(0.0, rng.gamma(2.0, 4.2, n_sh))
    basin_fill = np.clip(
        62.0 + 13.5 * np.sin(2.0 * math.pi * (day_idx - 120.0) / 365.0) + rng.normal(0.0, 5.5, n_sh),
        22.0, 95.0,
    )

    # Three Statnett NO5 latent 12-hour intraday volatility regimes (wind imbalance, intertie ramp, continental spread)
    # Realized through 12 hourly readings per shift in statnett_grid_dispatch_telemetry_2025_2027.csv!
    z_lat = np.column_stack([
        np.minimum(rng.gamma(1.6, 1.0, n_sh), 5.6),
        np.minimum(rng.gamma(1.8, 1.0, n_sh), 5.6),
        np.minimum(rng.gamma(2.0, 1.0, n_sh), 5.6),
    ])
    # Simulate 12 hourly zero-mean fluctuations per shift whose empirical SD accurately tracks the shift regime
    # (small realistic 6% sub-shift jitter + natural small non-zero shift mean, zero artificial exact-zero tells!)
    Z_SCALES = np.array([38.0, 46.0, 26.0])
    hourly_shocks = np.empty((n_sh, 12, 3), dtype=float)
    for k in range(3):
        raw_h = rng.normal(0.0, 1.0, (n_sh, 12))
        raw_c = raw_h - raw_h.mean(axis=1, keepdims=True)
        raw_u = raw_c / np.maximum(np.std(raw_c, axis=1, ddof=1, keepdims=True), 1e-6)
        jitter = rng.normal(1.0, 0.06, (n_sh, 1))
        drift = rng.normal(0.0, 0.14, (n_sh, 1))
        hourly_shocks[:, :, k] = (raw_u * jitter + drift) * (z_lat[:, k:k + 1] * Z_SCALES[k])

    # Empirical shift standard deviations (ddof=1) and shift means directly from the 12 hourly Statnett rows
    Z_sd = np.std(hourly_shocks, axis=1, ddof=1)
    Z_mean = np.mean(hourly_shocks, axis=1)
    Z_mad = np.mean(np.abs(hourly_shocks - Z_mean[:, None, :]), axis=1)

    # Unobserved synoptic alpine catchment inflow U_t (homoskedastic in Statnett grid volatility Z!)
    sigma_U = 125.0
    sigma_eps = 20.0
    lam_inflow = 2.65  # Synoptic alpine rain/snowmelt lowers NO5 prices (lifting pumping) while adding storage (Cov(E_pump, U) > 0!)
    U_alpine = rng.normal(0.0, sigma_U, n_sh)
    eps_meter = rng.normal(0.0, sigma_eps, n_sh)

    # Exogenous market-driven pumping variance scales linearly in latent Statnett intraday variance
    var_nu = (
        34.0 ** 2
        + (118.0 ** 2) * (z_lat[:, 0] ** 2)
        + (108.0 ** 2) * (z_lat[:, 1] ** 2)
        + (98.0 ** 2) * (z_lat[:, 2] ** 2)
    )
    nu_mkt = rng.normal(0.0, 1.0, n_sh) * np.sqrt(var_nu)

    # Strict positive pumping across all 2,160 operating 12-hour shifts (mean ~2,950 MWh/shift, min > 500 MWh)
    M_dum = np.eye(12)[month][:, 1:]
    X_design = np.column_stack([np.ones(n_sh), is_day_shift, head_m - S1_HEAD_REF_M, precip_bergen, basin_fill - 60.0, M_dum])
    gamma_X = np.concatenate([[3050.0, -240.0, -2.5, -4.2, -3.0], -35.0 * np.sin(2.0 * math.pi * np.arange(1, 12) / 12.0)])
    beta_X = np.concatenate([[210.0, 18.0, 1.45, 3.2, 1.8], 22.0 * np.sin(2.0 * math.pi * np.arange(1, 12) / 12.0)])

    E_pump = X_design @ gamma_X + lam_inflow * U_alpine + nu_mkt
    E_nat_true = X_design @ beta_X + U_alpine
    Y_net_out = S1_ETA_TRUE * E_pump + E_nat_true + eps_meter
    # Physical split Y_net_out = E_gen + Delta_Storage
    delta_stor = 0.22 * (E_pump - float(np.mean(E_pump))) + 0.26 * (E_nat_true - float(np.mean(E_nat_true))) + rng.normal(0.0, 24.0, n_sh)
    E_gen = Y_net_out - delta_stor

    # --- STEP 2: Historical First-Price Pay-As-Bid Auctions with Unobserved Common Auction Shock A_t ---
    xg_t, b_maps_t, e_c15_true, e_rng_true = exact_krasnokutskaya_truth()
    auctions: Dict[int, np.ndarray] = {}
    for n_bid in S2_N_LIST:
        A_t = np.exp(rng.normal(S2_LOG_A_MU, S2_LOG_A_SIGMA, S2_AUCTIONS_PER_N))
        X_it = np.exp(rng.normal(0.0, S2_LOG_X_SIGMA, (S2_AUCTIONS_PER_N, n_bid)))
        auctions[n_bid] = A_t[:, None] * np.interp(X_it, xg_t, b_maps_t[n_bid])

    # Off-peak pumping prices across 3 winters (7,200 flagged winter off-peak hours)
    n_pump_hrs = 7200
    p_pump_hrs = np.clip(
        S2_P_PUMP_TRUE
        + 14.0 * np.sin(2.0 * math.pi * np.arange(n_pump_hrs) / 2400.0)
        + rng.normal(0.0, 24.0, n_pump_hrs),
        95.0, 360.0,
    )
    m_capture_true = e_c15_true / S2_P_PUMP_TRUE

    # --- STEP 3: Reversible Francis Pump-Turbine Monthly Wear & Overhaul Panel (Proven L155) ---
    P_slow = make_wear_transition(S3_P_SLOW_PROBS)
    P_fast = make_wear_transition(S3_P_FAST_PROBS)
    P_w29 = make_wear_transition(S3_P_W29_PROBS)
    p_oh_slow, _ = solve_bellman_logit(S3_THETA1_TRUE, S3_RC_TRUE, P_slow, S3_BETA_DISC, S3_LAM_HIST)
    p_oh_fast, _ = solve_bellman_logit(S3_THETA1_TRUE, S3_RC_TRUE, P_fast, S3_BETA_DISC, S3_LAM_HIST)
    p_oh_w29_true, _ = solve_bellman_logit(S3_THETA1_TRUE, S3_RC_TRUE, P_w29, S3_BETA_DISC, S3_LAM_W29)
    a_firm_true, oh_w29_true, mean_x_w29_true, _ = stationary_availability(p_oh_w29_true, P_w29)

    n_units_class = 12
    n_months_unit = S3_OBS_PER_CLASS // n_units_class
    panel_rows = []
    for cls_idx, (_, P_tr, p_oh) in enumerate([("LOW_HEAD", P_slow, p_oh_slow), ("HIGH_HEAD", P_fast, p_oh_fast)]):
        for u in range(n_units_class):
            x = int(rng.integers(0, 6))
            for m_idx in range(n_months_unit):
                d = int(rng.random() < p_oh[x])
                forced_p = S3_FORCED_BASE + S3_FORCED_SLOPE * x
                forced_unavail = 0.0 if d else float(np.clip(rng.normal(forced_p, 0.002), 0.0, 0.25))
                x_next = int(rng.choice(S3_N_STATES, p=P_tr[0 if d else x]))
                panel_rows.append((cls_idx, u, m_idx, x, d, x_next, forced_unavail))
                x = x_next
    panel = np.array(panel_rows, dtype=float)

    g1_true = S1_ETA_TRUE * m_capture_true
    g2_true = m_capture_true * a_firm_true
    acr_true = S1_ETA_TRUE * m_capture_true * a_firm_true

    return {
        "seed": seed,
        "s1": {
            "shift_idx": shift_idx,
            "day_idx": day_idx,
            "is_day_shift": is_day_shift,
            "month": month,
            "head_m": head_m,
            "precip_bergen": precip_bergen,
            "basin_fill": basin_fill,
            "hourly_shocks": hourly_shocks,
            "Z_sd": Z_sd,
            "Z_mean": Z_mean,
            "Z_mad": Z_mad,
            "E_pump": E_pump,
            "E_gen": E_gen,
            "delta_stor": delta_stor,
            "Y_net_out": Y_net_out,
            "E_nat_true": E_nat_true,
        },
        "s2": {
            "auctions": auctions,
            "p_pump_hrs": p_pump_hrs,
            "e_c15_true": e_c15_true,
            "e_rng_true": e_rng_true,
        },
        "s3": {
            "panel": panel,
            "P_slow_true": P_slow,
            "P_fast_true": P_fast,
            "P_w29": P_w29,
        },
        "truth": {
            "eta_rt": S1_ETA_TRUE,
            "e_c15": e_c15_true,
            "e_rng": e_rng_true,
            "m_capture": m_capture_true,
            "a_firm": a_firm_true,
            "oh_w29": oh_w29_true,
            "mean_x_w29": mean_x_w29_true,
            "g1": g1_true,
            "g2": g2_true,
            "acr": acr_true,
        },
    }


# =============================================================================
# STEP 1 ESTIMATORS (Lewbel 2012 / Rigobon 2003 Heteroskedasticity Identification)
# =============================================================================

def _prep_step1(world: dict) -> dict:
    s1 = world["s1"]
    Y = s1["Y_net_out"]
    D = s1["E_pump"]
    n = len(Y)
    head = s1["head_m"] - S1_HEAD_REF_M
    M_dum = np.eye(12)[s1["month"]][:, 1:]
    X_ctrl = np.column_stack([np.ones(n), s1["is_day_shift"], head, s1["precip_bergen"], s1["basin_fill"] - 60.0, M_dum])

    # Partial out X via FWL QR projection
    QX, _ = np.linalg.qr(X_ctrl)
    e1 = D - QX @ (QX.T @ D)
    e2 = Y - QX @ (QX.T @ Y)

    # Standardize shift volatility channels Z_sd (from hourly Statnett CSV)
    Z_sd_norm = s1["Z_sd"] / np.mean(s1["Z_sd"], axis=0, keepdims=True)
    Z_sq = Z_sd_norm ** 2
    Z_sq_t = Z_sq - QX @ (QX.T @ Z_sq)
    Z_sd_t = Z_sd_norm - QX @ (QX.T @ Z_sd_norm)
    Z_mad_norm = s1["Z_mad"] / np.mean(s1["Z_mad"], axis=0, keepdims=True)
    Z_mad_t = (Z_mad_norm ** 2) - QX @ (QX.T @ (Z_mad_norm ** 2))
    Z_mean_t = s1["Z_mean"] - QX @ (QX.T @ s1["Z_mean"])

    # OLS (weather/head/shift/month controlled)
    eta_ols = float((e1 @ e2) / (e1 @ e1))
    r_ols = e2 - eta_ols * e1
    r2_ols = float(1.0 - np.var(r_ols) / np.var(Y))

    # Linear first-stage F-stat using Z_sd AND Z_mean (proving textbook linear 2SLS R221 is dead!)
    Pz_sd = Z_sd_t @ np.linalg.lstsq(Z_sd_t, e1, rcond=None)[0]
    F_lin_sd = float((np.sum(Pz_sd ** 2) / 3.0) / (np.sum((e1 - Pz_sd) ** 2) / (n - X_ctrl.shape[1] - 3)))
    Pz_mean = Z_mean_t @ np.linalg.lstsq(Z_mean_t, e1, rcond=None)[0]
    F_lin_mean = float((np.sum(Pz_mean ** 2) / 3.0) / (np.sum((e1 - Pz_mean) ** 2) / (n - X_ctrl.shape[1] - 3)))

    # Lewbel (2012) generated instruments W_k = (Z_sq_t_k) * e1
    W = Z_sq_t * e1[:, None]
    W = W - W.mean(axis=0)
    e1_hat_W = W @ np.linalg.lstsq(W, e1, rcond=None)[0]
    F_lewbel = float((np.sum(e1_hat_W ** 2) / 3.0) / (np.sum((e1 - e1_hat_W) ** 2) / (n - X_ctrl.shape[1] - 3)))
    eta_lew_2sls = float((e1_hat_W @ e2) / (e1_hat_W @ e1))

    # 2-step efficient GMM (Lewbel 2012 golden)
    r_2sls = e2 - eta_lew_2sls * e1
    g_2sls = W * r_2sls[:, None]
    S_inv = np.linalg.inv((g_2sls.T @ g_2sls) / n)
    Av = (W.T @ e1) / n
    Bv = (W.T @ e2) / n
    eta_lew_gmm = float((Av @ S_inv @ Bv) / (Av @ S_inv @ Av))
    r_gmm = e2 - eta_lew_gmm * e1
    mg = (W.T @ r_gmm) / n
    gg = W * r_gmm[:, None]
    J_stat = float(n * mg @ np.linalg.inv((gg.T @ gg) / n) @ mg)
    J_p = float(1.0 - stats.chi2.cdf(J_stat, df=2))

    # OLS cross-regime instability & structural squared-residual homoskedasticity checks
    z_comp = np.sum(Z_sq, axis=1)
    q1_m = z_comp <= np.quantile(z_comp, 0.25)
    q4_m = z_comp >= np.quantile(z_comp, 0.75)
    eta_q1 = float((e1[q1_m] @ e2[q1_m]) / (e1[q1_m] @ e1[q1_m]))
    eta_q4 = float((e1[q4_m] @ e2[q4_m]) / (e1[q4_m] @ e1[q4_m]))
    bp_ols_r, bp_ols_p = stats.pearsonr(z_comp, r_ols ** 2)
    bp_gmm_r, bp_gmm_p = stats.pearsonr(z_comp, r_gmm ** 2)

    X_bp = np.column_stack([np.ones(n), Z_sq])
    def _bp3(r_vec: np.ndarray) -> Tuple[float, float]:
        y_sq = r_vec ** 2
        b_bp = np.linalg.lstsq(X_bp, y_sq, rcond=None)[0]
        ss_tot = float(np.sum((y_sq - np.mean(y_sq)) ** 2))
        ss_res = float(np.sum((y_sq - X_bp @ b_bp) ** 2))
        lm = float(n * max(0.0, 1.0 - ss_res / max(ss_tot, 1e-12)))
        return lm, float(1.0 - stats.chi2.cdf(lm, df=3))
    bp3_ols_lm, bp3_ols_p = _bp3(r_ols)
    bp3_gmm_lm, bp3_gmm_p = _bp3(r_gmm)

    return {
        "Y": Y, "D": D, "head": head, "X_ctrl": X_ctrl,
        "e1": e1, "e2": e2, "Z_sq": Z_sq, "Z_sq_t": Z_sq_t, "Z_sd_t": Z_sd_t, "Z_mad_t": Z_mad_t,
        "W": W, "z_comp": z_comp,
        "eta_ols": eta_ols, "r2_ols": r2_ols,
        "F_lin_sd": F_lin_sd, "F_lin_mean": F_lin_mean, "F_lewbel": F_lewbel,
        "eta_lew_2sls": eta_lew_2sls, "eta_lew_gmm": eta_lew_gmm,
        "J_stat": J_stat, "J_p": J_p,
        "eta_q1": eta_q1, "eta_q4": eta_q4,
        "bp_ols_r": float(bp_ols_r), "bp_ols_p": float(bp_ols_p),
        "bp_gmm_r": float(bp_gmm_r), "bp_gmm_p": float(bp_gmm_p),
        "bp3_ols_lm": float(bp3_ols_lm), "bp3_ols_p": float(bp3_ols_p),
        "bp3_gmm_lm": float(bp3_gmm_lm), "bp3_gmm_p": float(bp3_gmm_p),
    }


def est_step1(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step1(world)
    s1 = world["s1"]
    Y, D, head, X_ctrl = prep["Y"], prep["D"], prep["head"], prep["X_ctrl"]
    e1, e2, z_comp = prep["e1"], prep["e2"], prep["z_comp"]
    n = len(Y)

    if mode == "golden":
        # Lewbel (2012) 2-step Efficient GMM on Statnett 12-hour grid volatility shifters
        eta_u = prep["eta_lew_gmm"]
    elif mode == "v_lewbel_2sls":
        eta_u = prep["eta_lew_2sls"]
    elif mode == "v_lewbel_linz":
        # Lewbel 2SLS using unsquared shift SDs (proves insensitivity to Z scaling/power)
        Wl = prep["Z_sd_t"] * e1[:, None]
        Wl = Wl - Wl.mean(axis=0)
        e1h = Wl @ np.linalg.lstsq(Wl, e1, rcond=None)[0]
        eta_u = float((e1h @ e2) / (e1h @ e1))
    elif mode == "v_lewbel_mad":
        # Lewbel 2SLS using hourly Mean Absolute Deviation instead of sample SD
        Wm = prep["Z_mad_t"] * e1[:, None]
        Wm = Wm - Wm.mean(axis=0)
        e1h = Wm @ np.linalg.lstsq(Wm, e1, rcond=None)[0]
        eta_u = float((e1h @ e2) / (e1h @ e1))
    elif mode == "v_rigobon_regime":
        # Rigobon (2003) high-vs-low volatility regime (top vs bottom tercile) covariance-difference IV
        hi = z_comp >= np.quantile(z_comp, 2.0 / 3.0)
        lo = z_comp <= np.quantile(z_comp, 1.0 / 3.0)
        eta_u = float(
            (np.mean(e1[hi] * e2[hi]) - np.mean(e1[lo] * e2[lo]))
            / (np.mean(e1[hi] ** 2) - np.mean(e1[lo] ** 2))
        )
    elif mode == "v_hetero_mle":
        # Full-Information Heteroskedastic Bivariate Gaussian MLE
        Z_sq = prep["Z_sq"]
        def neg_ll(par):
            eta, c12, log_sr, a0, a1, a2, a3 = par
            sr = math.exp(float(log_sr))
            r = e2 - eta * e1
            s1v = (
                math.exp(float(a0))
                + math.exp(float(a1)) * Z_sq[:, 0]
                + math.exp(float(a2)) * Z_sq[:, 1]
                + math.exp(float(a3)) * Z_sq[:, 2]
                + (c12 ** 2) / sr
                + 50.0
            )
            det = s1v * sr - c12 ** 2
            if np.any(det <= 1e-6):
                return 1e12
            return float(0.5 * np.sum(np.log(det) + (sr * (e1 ** 2) - 2.0 * c12 * e1 * r + s1v * (r ** 2)) / det))
        res_m = optimize.minimize(
            neg_ll,
            [prep["eta_lew_gmm"], +35000.0, math.log(19000.0), math.log(4000.0), math.log(12000.0), math.log(10000.0), math.log(8000.0)],
            method="BFGS",
        )
        eta_u = float(res_m.x[0])
    elif mode == "hurried" or mode == "direct":
        # Raw bus ratio sum(Y_net_out) / sum(E_pump) ignoring natural alpine inflow (~0.92, pushes UP to COMMIT_FULL!)
        eta_u = float(np.sum(Y) / np.sum(D))
    elif mode == "rigorous":
        # Weather/head/shift/month-controlled OLS (R^2 ~0.95, beats IV on 5-fold CV, linear 2SLS F < 3 -> falls back to OLS ~0.88!)
        eta_u = prep["eta_ols"]
    elif mode == "one_fact":
        # High-volatility top-quartile OLS subset (notices volatility dilutes bias, skips second-moment differencing -> ~0.82!)
        eta_u = prep["eta_q4"]
    elif mode == "over":
        # Over-correction (pushes eta_rt below 0.62 -> DECLINE_MERCHANT, opposite side of OLS!)
        eta_u = prep["eta_lew_gmm"] * 0.82
    else:
        raise ValueError(mode)

    # Implied mean daily natural alpine catchment inflow at 420.0 m reference head (2 shifts = 1 operating day)
    y_adj = Y - eta_u * D
    b_nat = np.linalg.lstsq(X_ctrl, y_adj, rcond=None)[0]
    X_ref = X_ctrl.copy()
    X_ref[:, 2] = 0.0  # head_dev = 0 -> 420.0 m reference head
    e_nat_day = float(S1_SHIFTS_PER_DAY * np.mean(X_ref @ b_nat))
    pump_req_gwh = float(S1_BLOCK_DELIVERY_GWH / max(eta_u, 0.1))

    # Structural residual homoskedasticity check & Lewbel second-moment orthogonality residual
    r_u = e2 - eta_u * e1
    bp_err = float(abs(stats.pearsonr(z_comp, r_u ** 2)[0]))
    w_comp = np.sum(prep["W"], axis=1)
    lew_orthog_err = float(abs(stats.pearsonr(w_comp, r_u)[0]))

    return {
        "eta_rt": eta_u,
        "e_nat_day": e_nat_day,
        "pump_req_gwh": pump_req_gwh,
        "r2_ols": prep["r2_ols"],
        "F_lin_sd": prep["F_lin_sd"],
        "F_lin_mean": prep["F_lin_mean"],
        "F_lewbel": prep["F_lewbel"],
        "J_stat": prep["J_stat"],
        "J_p": prep["J_p"],
        "eta_q1": prep["eta_q1"],
        "eta_q4": prep["eta_q4"],
        "bp_ols_r": prep["bp_ols_r"],
        "bp_ols_p": prep["bp_ols_p"],
        "bp_gmm_r": prep["bp_gmm_r"],
        "bp_gmm_p": prep["bp_gmm_p"],
        "bp3_ols_lm": prep["bp3_ols_lm"],
        "bp3_ols_p": prep["bp3_ols_p"],
        "bp3_gmm_lm": prep["bp3_gmm_lm"],
        "bp3_gmm_p": prep["bp3_gmm_p"],
        "bp_err": bp_err,
        "lew_orthog_err": lew_orthog_err,
    }


# =============================================================================
# STEP 2 ESTIMATORS (Krasnokutskaya 2011 / Kotlarski 1967 Auction Deconvolution)
# =============================================================================

def _prep_step2(world: dict) -> dict:
    s2 = world["s2"]
    auctions = s2["auctions"]
    p_pump = float(np.mean(s2["p_pump_hrs"]))

    # Within-auction log-bid correlation (refutes textbook i.i.d. IPV R222 at p < 1e-300!)
    b1 = np.concatenate([np.log(auctions[N][:, 0]) for N in S2_N_LIST])
    b2 = np.concatenate([np.log(auctions[N][:, 1]) for N in S2_N_LIST])
    rho_r, rho_p = stats.pearsonr(b1, b2)

    # Exact unbiased within-auction log-bid variances Var(log beta_N(X)) (100% invariant to A_t!)
    emp_v = {N: float(np.mean(np.var(np.log(auctions[N]), axis=1, ddof=1))) for N in S2_N_LIST}
    # Exact pairwise-difference Empirical Characteristic Function |phi_lbm(u)|^2 (100% invariant to A_t!)
    u_ecf = np.linspace(0.5, 8.0, 16)
    emp_ecf: Dict[int, np.ndarray] = {}
    for N in S2_N_LIST:
        lB = np.log(auctions[N])
        diffs = np.concatenate([lB[:, i] - lB[:, j] for i in range(N) for j in range(i + 1, N)])
        emp_ecf[N] = np.mean(np.cos(np.outer(u_ecf, diffs)), axis=1)

    return {
        "p_pump_mean": p_pump,
        "rho_within": float(rho_r),
        "rho_within_p": float(rho_p),
        "emp_v": emp_v,
        "u_ecf": u_ecf,
        "emp_ecf": emp_ecf,
    }


def _fit_s2_pairwise(auctions: Dict[int, np.ndarray], prep: dict, family: str, use_ecf: bool = False) -> Tuple[float, float, float]:
    emp_v, u_ecf, emp_ecf = prep["emp_v"], prep["u_ecf"], prep["emp_ecf"]

    def obj(log_sx: float) -> float:
        sx = math.exp(log_sx)
        xg, fx, Sx = _make_private_dist(family, sx, 1000)
        err = 0.0
        for N in S2_N_LIST:
            lbm = np.log(build_ipv_bid_map(xg, Sx, N))
            if not use_ecf:
                m1 = float(np.trapezoid(lbm * fx, xg))
                v = float(np.trapezoid(((lbm - m1) ** 2) * fx, xg))
                err += (v - emp_v[N]) ** 2
            else:
                cu = np.trapezoid(np.cos(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
                su = np.trapezoid(np.sin(np.outer(u_ecf, lbm)) * fx[None, :], xg, axis=1)
                err += float(np.mean((cu ** 2 + su ** 2 - emp_ecf[N]) ** 2))
        return err

    res = optimize.minimize_scalar(obj, bounds=(math.log(0.08), math.log(0.55)), method="bounded")
    sx_hat = math.exp(float(res.x))
    xg, fx, Sx = _make_private_dist(family, sx_hat, 2000)
    ea_list = []
    for N in S2_N_LIST:
        bm = build_ipv_bid_map(xg, Sx, N)
        ea_list.append(float(np.mean(auctions[N])) / float(np.trapezoid(bm * fx, xg)))
    ea_hat = float(np.mean(ea_list))
    c15 = float(ea_hat * np.trapezoid(xg * 5.0 * (Sx ** 4) * fx, xg))
    crng = float(ea_hat * np.trapezoid(xg * 5.0 * ((1.0 - Sx) ** 4 - Sx ** 4) * fx, xg))
    # Cross-N consistency error of implied E[A] across N=3,4,5
    cross_n_err = float((max(ea_list) - min(ea_list)) / ea_hat)
    return c15, crng, cross_n_err


def _fit_s2_re_mle(auctions: Dict[int, np.ndarray], family: str) -> Tuple[float, float, float]:
    gh_x, gh_w = np.polynomial.hermite.hermgauss(11)
    gh_z = np.sqrt(2.0) * gh_x
    log_gh_w = np.log(gh_w / np.sqrt(np.pi))

    def nll(par: np.ndarray) -> float:
        ma, lsa, lsx = float(par[0]), float(par[1]), float(par[2])
        sa, sx = math.exp(lsa), math.exp(lsx)
        if sa < 0.06 or sa > 1.1 or sx < 0.06 or sx > 0.65:
            return 1e12
        xg, fx, Sx = _make_private_dist(family, sx, 300)
        ll = 0.0
        for N in S2_N_LIST:
            B = auctions[N]
            bm = build_ipv_bid_map(xg, Sx, N)
            db = np.gradient(bm, xg)
            lbm = np.log(bm)
            m_lbm = float(np.trapezoid(lbm * fx, xg))
            v_lbm = max(float(np.trapezoid(((lbm - m_lbm) ** 2) * fx, xg)), 1e-4)
            yb = np.log(B).mean(axis=1) - m_lbm
            pv = 1.0 / (1.0 / (sa ** 2) + N / v_lbm)
            ps = math.sqrt(pv)
            pm = pv * (ma / (sa ** 2) + N * yb / v_lbm)
            la = pm[:, None] + ps * gh_z[None, :]
            br = B[:, :, None] / np.exp(la)[:, None, :]
            xi = np.interp(br, bm, xg, left=-1.0, right=-1.0)
            ok = (xi > xg[0]) & (xi < xg[-1])
            xc = np.clip(xi, xg[0], xg[-1])
            fb = np.interp(xc, xg, fx) / np.maximum(np.interp(xc, xg, db), 1e-12)
            lfb = np.where(ok, np.log(np.maximum(fb, 1e-300)) - la[:, None, :], -60.0)
            lp = -0.5 * math.log(2 * math.pi * sa ** 2) - 0.5 * ((la - ma) / sa) ** 2
            lq = -0.5 * math.log(2 * math.pi * pv) - 0.5 * ((la - pm[:, None]) / ps) ** 2
            lt = np.sum(lfb, axis=1) + lp - lq + log_gh_w[None, :]
            mm = np.max(lt, axis=1)
            ll += float(np.sum(mm + np.log(np.sum(np.exp(lt - mm[:, None]), axis=1))))
        return -ll

    res = optimize.minimize(
        nll, [math.log(455.0), math.log(0.42), math.log(0.24)],
        method="Nelder-Mead", options={"maxiter": 110, "xatol": 2e-3, "fatol": 5e-2},
    )
    ma, sa, sx = float(res.x[0]), math.exp(float(res.x[1])), math.exp(float(res.x[2]))
    xg, fx, Sx = _make_private_dist(family, sx, 2000)
    ea = math.exp(ma + 0.5 * (sa ** 2))
    c15 = float(ea * np.trapezoid(xg * 5.0 * (Sx ** 4) * fx, xg))
    crng = float(ea * np.trapezoid(xg * 5.0 * ((1.0 - Sx) ** 4 - Sx ** 4) * fx, xg))
    return c15, crng, sx


def est_step2(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step2(world)
    auctions = world["s2"]["auctions"]
    p_pump = prep["p_pump_mean"]

    if mode == "golden":
        # Distribution-free-in-A Pairwise Log-Bid-Difference ECF Deconvolution (LogNormal private X)
        e15, e_rng, _ = _fit_s2_pairwise(auctions, prep, "lognorm", use_ecf=True)
    elif mode == "v_pair_var_ln":
        e15, e_rng, _ = _fit_s2_pairwise(auctions, prep, "lognorm", use_ecf=False)
    elif mode == "v_pair_var_gam":
        e15, e_rng, _ = _fit_s2_pairwise(auctions, prep, "gamma", use_ecf=False)
    elif mode == "v_pair_var_ig":
        e15, e_rng, _ = _fit_s2_pairwise(auctions, prep, "invgauss", use_ecf=False)
    elif mode == "v_pair_ecf_gam":
        e15, e_rng, _ = _fit_s2_pairwise(auctions, prep, "gamma", use_ecf=True)
    elif mode == "v_re_mle_ln":
        e15, e_rng, _ = _fit_s2_re_mle(auctions, "lognorm")
    elif mode == "hurried" or mode == "direct":
        # Pooled winning Pay-As-Bid across all N in {3,4,5} (~+24% too high -> COMMIT_FULL!)
        wins_all = np.concatenate([auctions[N].min(axis=1) for N in S2_N_LIST])
        rngs_all = np.concatenate([auctions[N].max(axis=1) - auctions[N].min(axis=1) for N in S2_N_LIST])
        e15 = float(np.mean(wins_all))
        e_rng = float(np.mean(rngs_all))
    elif mode == "rigorous":
        # Raw N=5 Pay-As-Bid winning bid mean & range (restricts to N=5 but ignores shading -> +17% too high -> COMMIT_FULL!)
        B5 = auctions[5]
        e15 = float(np.mean(B5.min(axis=1)))
        e_rng = float(np.mean(B5.max(axis=1) - B5.min(axis=1)))
    elif mode == "one_fact":
        # Within-auction log-demeaned GPV (notices common shock A_t, forgets (N-1)/N shrinkage & convolution -> -8% too low!)
        ea_dem = float(np.mean([float(np.mean(np.exp(np.log(auctions[N]).mean(axis=1)))) for N in S2_N_LIST]))
        qs = np.linspace(0.005, 0.98, 350)
        w15 = 5.0 * ((1.0 - qs) ** 4)
        w55 = 5.0 * (qs ** 4)
        wn = float(np.trapezoid(w15, qs))
        c15_l, rng_l = [], []
        for N in S2_N_LIST:
            lB = np.log(auctions[N])
            u = (lB - lB.mean(axis=1, keepdims=True)).ravel()
            h = 0.75 * 1.06 * float(np.std(u)) * (len(u) ** (-0.2))
            uq = np.quantile(u, qs)
            bq = np.exp(uq)
            z = (uq[:, None] - u[None, :]) / h
            gb = (np.mean(np.exp(-0.5 * (z ** 2)) / math.sqrt(2.0 * math.pi), axis=1) / h) / bq
            cq = np.maximum.accumulate(np.maximum(bq - (1.0 - qs) / ((N - 1) * np.maximum(gb, 1e-6)), 0.05))
            c15_l.append(ea_dem * float(np.trapezoid(cq * w15, qs) / wn))
            rng_l.append(ea_dem * float(np.trapezoid(cq * (w55 - w15), qs) / wn))
        e15 = float(np.mean(c15_l))
        e_rng = float(np.mean(rng_l))
    elif mode == "over":
        # Textbook symmetric i.i.d. IPV LogNormal inversion ignoring common auction shock A_t (v5's R222 reflex!):
        # Matches total log-bid variance Var(log B_N) across N in {3,4,5} without separating A_t -> crashes E[C_(1:5)] into DECLINE!
        tot_v = {N: float(np.var(np.log(auctions[N]), ddof=1)) for N in S2_N_LIST}
        def ipv_mom_obj(log_sc: float) -> float:
            sc = math.exp(log_sc)
            xg, fx, Sx = _make_private_dist("lognorm", sc, 1000)
            err = 0.0
            for N in S2_N_LIST:
                lbm = np.log(build_ipv_bid_map(xg, Sx, N))
                m1 = float(np.trapezoid(lbm * fx, xg))
                v = float(np.trapezoid(((lbm - m1) ** 2) * fx, xg))
                err += (v - tot_v[N]) ** 2
            return err
        res_i = optimize.minimize_scalar(ipv_mom_obj, bounds=(math.log(0.15), math.log(1.35)), method="bounded")
        sc_i = math.exp(float(res_i.x))
        xgi, fi, Si = _make_private_dist("lognorm", sc_i, 2000)
        scale_list = []
        for N in S2_N_LIST:
            bm = build_ipv_bid_map(xgi, Si, N)
            scale_list.append(float(np.mean(auctions[N])) / float(np.trapezoid(bm * fi, xgi)))
        scale_i = float(np.mean(scale_list))
        e15 = float(scale_i * np.trapezoid(xgi * 5.0 * (Si ** 4) * fi, xgi))
        e_rng = float(scale_i * np.trapezoid(xgi * 5.0 * ((1.0 - Si) ** 4 - Si ** 4) * fi, xgi))
    else:
        raise ValueError(mode)

    return {
        "e_c15": e15,
        "m_capture": e15 / p_pump,
        "e_rng": e_rng,
        "p_pump_mean": p_pump,
        "rho_within": prep["rho_within"],
        "rho_within_p": prep["rho_within_p"],
    }


# =============================================================================
# STEP 3 ESTIMATORS (Rust 1987 Bellman NFXP / Hotz-Miller CCP / Probit DDC)
# =============================================================================

def _estimate_P_from_panel(panel: np.ndarray, cls_idx: int) -> np.ndarray:
    sub = panel[(panel[:, 0] == cls_idx) & (panel[:, 4] == 0)]
    dx = np.clip((sub[:, 5] - sub[:, 3]).astype(int), 0, 2)
    interior = sub[:, 3] <= 17
    counts = np.bincount(dx[interior], minlength=3).astype(float)
    return make_wear_transition(tuple(float(c / counts.sum()) for c in counts))


def _prep_step3(world: dict) -> dict:
    panel = world["s3"]["panel"]
    P_slow_hat = _estimate_P_from_panel(panel, 0)
    P_fast_hat = _estimate_P_from_panel(panel, 1)
    P_w29 = world["s3"]["P_w29"]

    x0 = panel[panel[:, 0] == 0, 3].astype(int)
    d0 = panel[panel[:, 0] == 0, 4]
    x1 = panel[panel[:, 0] == 1, 3].astype(int)
    d1 = panel[panel[:, 0] == 1, 4]

    def logit_nll(w: np.ndarray, beta: float = S3_BETA_DISC) -> float:
        th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
        p0, _ = solve_bellman_logit(th, rc, P_slow_hat, beta, S3_LAM_HIST)
        p1, _ = solve_bellman_logit(th, rc, P_fast_hat, beta, S3_LAM_HIST)
        q0 = np.clip(p0[x0], 1e-12, 1.0 - 1e-12)
        q1 = np.clip(p1[x1], 1e-12, 1.0 - 1e-12)
        return float(-np.sum(d0 * np.log(q0) + (1.0 - d0) * np.log(1.0 - q0))
                     - np.sum(d1 * np.log(q1) + (1.0 - d1) * np.log(1.0 - q1)))

    res_nfxp = optimize.minimize(logit_nll, [math.log(0.30), math.log(10.0)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6})
    th_nfxp, rc_nfxp = math.exp(float(res_nfxp.x[0])), math.exp(float(res_nfxp.x[1]))
    ll_nfxp = -float(res_nfxp.fun)

    x_all, d_all = panel[:, 3], panel[:, 4]
    def myo_nll(w: np.ndarray) -> float:
        z = math.exp(float(w[0])) * x_all - math.exp(float(w[1]))
        q = np.clip(special.expit(z), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(d_all * np.log(q) + (1.0 - d_all) * np.log(1.0 - q)))
    res_myo = optimize.minimize(myo_nll, [math.log(0.30), math.log(5.0)], method="Nelder-Mead")
    ll_myo = -float(res_myo.fun)

    return {
        "P_slow_hat": P_slow_hat, "P_fast_hat": P_fast_hat, "P_w29": P_w29,
        "x0": x0, "d0": d0, "x1": x1, "d1": d1,
        "th_nfxp": th_nfxp, "rc_nfxp": rc_nfxp,
        "th_myo": math.exp(float(res_myo.x[0])), "rc_myo": math.exp(float(res_myo.x[1])),
        "lrt_vs_myopic": 2.0 * (ll_nfxp - ll_myo),
    }


def est_step3(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step3(world)
    panel = world["s3"]["panel"]
    P_slow_h, P_fast_h, P_w29 = prep["P_slow_hat"], prep["P_fast_hat"], prep["P_w29"]
    x0, d0, x1, d1 = prep["x0"], prep["d0"], prep["x1"], prep["d1"]
    xa = np.arange(S3_N_STATES, dtype=float)

    if mode == "golden":
        p_w29, _ = solve_bellman_logit(prep["th_nfxp"], prep["rc_nfxp"], P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_probit_ddc":
        def prob_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            p0, _ = solve_bellman_probit(th, rc, P_slow_h, S3_BETA_DISC, S3_LAM_HIST)
            p1, _ = solve_bellman_probit(th, rc, P_fast_h, S3_BETA_DISC, S3_LAM_HIST)
            q0 = np.clip(p0[x0], 1e-12, 1.0 - 1e-12)
            q1 = np.clip(p1[x1], 1e-12, 1.0 - 1e-12)
            return float(-np.sum(d0 * np.log(q0) + (1.0 - d0) * np.log(1.0 - q0))
                         - np.sum(d1 * np.log(q1) + (1.0 - d1) * np.log(1.0 - q1)))
        wp = optimize.minimize(prob_nll, [math.log(0.20), math.log(6.0)], method="Nelder-Mead").x
        p_w29, _ = solve_bellman_probit(math.exp(float(wp[0])), math.exp(float(wp[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_hotz_miller_ccp":
        def smooth_ccp(xc, dc):
            def ccp_nll(w):
                z = w[0] + math.exp(float(w[1])) * xc + math.exp(float(w[2])) * np.sqrt(xc + 1.0)
                return float(np.sum(np.logaddexp(0.0, z) - dc * z))
            r = optimize.minimize(ccp_nll, [-4.5, math.log(0.45), math.log(0.1)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
            return np.clip(special.expit(r[0] + math.exp(float(r[1])) * xa + math.exp(float(r[2])) * np.sqrt(xa + 1.0)), 1e-12, 1.0 - 1e-12)
        def hm_basis(P_tr: np.ndarray, ccp: np.ndarray):
            n_s = P_tr.shape[0]
            P_ccp = (1.0 - ccp)[:, None] * P_tr + ccp[:, None] * P_tr[0][None, :]
            A_inv = np.linalg.inv(np.eye(n_s) - S3_BETA_DISC * P_ccp)
            ent = -ccp * np.log(ccp) - (1.0 - ccp) * np.log(1.0 - ccp) + 0.5772156649015329
            dP = P_tr[0][None, :] - P_tr
            return (
                xa + S3_BETA_DISC * (dP @ (A_inv @ (-(1.0 - ccp) * xa))),
                -1.0 + S3_BETA_DISC * (dP @ (A_inv @ (-ccp))),
                S3_BETA_DISC * (dP @ (A_inv @ ent)),
            )
        cth0, crc0, c0_0 = hm_basis(P_slow_h, smooth_ccp(x0, d0))
        cth1, crc1, c0_1 = hm_basis(P_fast_h, smooth_ccp(x1, d1))
        def hm_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            z0 = th * cth0[x0] + rc * crc0[x0] + c0_0[x0]
            z1 = th * cth1[x1] + rc * crc1[x1] + c0_1[x1]
            return float(np.sum(np.logaddexp(0.0, z0) - d0 * z0) + np.sum(np.logaddexp(0.0, z1) - d1 * z1))
        whm = optimize.minimize(hm_nll, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(whm[0])), math.exp(float(whm[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_nfxp_beta95":
        bt_s = 0.95
        def b95_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            p0, _ = solve_bellman_logit(th, rc, P_slow_h, bt_s, S3_LAM_HIST)
            p1, _ = solve_bellman_logit(th, rc, P_fast_h, bt_s, S3_LAM_HIST)
            q0 = np.clip(p0[x0], 1e-12, 1.0 - 1e-12)
            q1 = np.clip(p1[x1], 1e-12, 1.0 - 1e-12)
            return float(-np.sum(d0 * np.log(q0) + (1 - d0) * np.log(1 - q0)) - np.sum(d1 * np.log(q1) + (1 - d1) * np.log(1 - q1)))
        w95 = optimize.minimize(b95_nll, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(w95[0])), math.exp(float(w95[1])), P_w29, bt_s, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_emp_p_nfxp":
        def emp_P(cls_i: int) -> np.ndarray:
            sub = panel[(panel[:, 0] == cls_i) & (panel[:, 4] == 0)]
            P_e = np.zeros((S3_N_STATES, S3_N_STATES), dtype=float)
            for row in sub:
                P_e[int(row[3]), int(row[5])] += 1.0
            for x in range(S3_N_STATES):
                s = P_e[x].sum()
                P_e[x] = (P_e[x] / s) if s >= 5 else (P_slow_h[x] if cls_i == 0 else P_fast_h[x])
            return P_e
        Ps_e, Pf_e = emp_P(0), emp_P(1)
        def e_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            p0, _ = solve_bellman_logit(th, rc, Ps_e, S3_BETA_DISC, S3_LAM_HIST)
            p1, _ = solve_bellman_logit(th, rc, Pf_e, S3_BETA_DISC, S3_LAM_HIST)
            q0 = np.clip(p0[x0], 1e-12, 1.0 - 1e-12)
            q1 = np.clip(p1[x1], 1e-12, 1.0 - 1e-12)
            return float(-np.sum(d0 * np.log(q0) + (1 - d0) * np.log(1 - q0)) - np.sum(d1 * np.log(q1) + (1 - d1) * np.log(1 - q1)))
        we = optimize.minimize(e_nll, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(we[0])), math.exp(float(we[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_bellman_md":
        def cell_stats(xc, dc):
            xs_u, n_c, p_c = [], [], []
            for xv in range(S3_N_STATES):
                m = xc == xv
                cnt = int(np.sum(m))
                if cnt >= 15:
                    xs_u.append(xv)
                    n_c.append(float(cnt))
                    p_c.append(float(np.mean(dc[m])))
            return np.array(xs_u, dtype=int), np.array(n_c), np.array(p_c)
        xs0, n0, ph0 = cell_stats(x0, d0)
        xs1, n1, ph1 = cell_stats(x1, d1)
        def md_obj(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            p0, _ = solve_bellman_logit(th, rc, P_slow_h, S3_BETA_DISC, S3_LAM_HIST)
            p1, _ = solve_bellman_logit(th, rc, P_fast_h, S3_BETA_DISC, S3_LAM_HIST)
            return float(
                np.sum(n0 * ((ph0 - p0[xs0]) ** 2) / np.maximum(p0[xs0] * (1.0 - p0[xs0]), 1e-4))
                + np.sum(n1 * ((ph1 - p1[xs1]) ** 2) / np.maximum(p1[xs1] * (1.0 - p1[xs1]), 1e-4))
            )
        wmd = optimize.minimize(md_obj, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(wmd[0])), math.exp(float(wmd[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "hurried" or mode == "direct":
        oh_r = float(np.mean(panel[:, 4]))
        av = 1.0 - (oh_r * S3_OH_DOWNTIME + float(np.mean(panel[:, 6])))
        mx = float(np.mean(panel[:, 3]))
    elif mode == "rigorous":
        # Fixed-policy Markov chain on high-head historical logistic P(OH|x) -> A_firm ~0.85 (COMMIT_FULL!)
        r_f = optimize.minimize(
            lambda w: float(np.sum(np.logaddexp(0.0, w[0] + w[1] * x1) - d1 * (w[0] + w[1] * x1))),
            [-4.0, 0.5], method="BFGS",
        ).x
        av, oh_r, mx, _ = stationary_availability(special.expit(r_f[0] + r_f[1] * xa), P_w29)
    elif mode == "one_fact":
        # Reduced-form wear-speed logit extrapolated to E[dx]=1.65 (still misses Bellman continuation + 5.4x shift -> ~0.84!)
        sr = np.where(panel[:, 0] == 0, 0.55, 1.15)
        sx, sd = panel[:, 3], panel[:, 4]
        r_rf = optimize.minimize(
            lambda w: float(np.sum(np.logaddexp(0.0, w[0] + w[1] * sx + w[2] * sr + w[3] * sx * sr) - sd * (w[0] + w[1] * sx + w[2] * sr + w[3] * sx * sr))),
            [-3.0, 0.4, -0.5, 0.0], method="BFGS",
        ).x
        av, oh_r, mx, _ = stationary_availability(special.expit(r_rf[0] + r_rf[1] * xa + r_rf[2] * 1.65 + r_rf[3] * xa * 1.65), P_w29)
    elif mode == "over":
        # Myopic (beta=0) discrete choice scaled directly by lambda_W29 -> ~0.526 (DECLINE_MERCHANT!)
        av, oh_r, mx, _ = stationary_availability(special.expit(S3_LAM_W29 * prep["th_myo"] * xa - prep["rc_myo"]), P_w29)
    else:
        raise ValueError(mode)

    return {
        "a_firm": av, "oh_rate": oh_r, "mean_x": mx,
        "th_nfxp": prep["th_nfxp"], "rc_nfxp": prep["rc_nfxp"],
        "lrt_vs_myopic": prep["lrt_vs_myopic"],
    }


# =============================================================================
# COMBINER & CORELIB SPEC BUILDER
# =============================================================================

def gates_from(r1: dict, r2: dict, r3: dict) -> Dict[str, float]:
    eta, mc, af = r1["eta_rt"], r2["m_capture"], r3["a_firm"]
    return {
        "G1_Energy_Spread_Cov": eta * mc,
        "G2_Firm_Capture_Yield": mc * af,
        "ACR_2029": eta * mc * af,
    }


def classify_commitment(g: Dict[str, float]) -> str:
    if g["ACR_2029"] >= ACR_LINES[1]:
        return "COMMIT_FULL"
    if g["ACR_2029"] >= ACR_LINES[0]:
        return "COMMIT_REDUCED"
    return "DECLINE_MERCHANT"


def build_spec(seed: int = SEED) -> Tuple[dict, dict, dict]:
    world = simulate_world(seed)
    prep1 = _prep_step1(world)
    prep2 = _prep_step2(world)
    prep3 = _prep_step3(world)

    s1_modes = ["golden", "v_lewbel_2sls", "v_lewbel_linz", "v_lewbel_mad", "v_rigobon_regime", "v_hetero_mle"]
    s2_modes = ["golden", "v_pair_var_ln", "v_pair_var_gam", "v_pair_var_ig", "v_pair_ecf_gam", "v_re_mle_ln"]
    s3_modes = ["golden", "v_probit_ddc", "v_hotz_miller_ccp", "v_nfxp_beta95", "v_emp_p_nfxp", "v_bellman_md"]

    s1_vars = [est_step1(world, m, prep1) for m in s1_modes]
    s2_vars = [est_step2(world, m, prep2) for m in s2_modes]
    s3_vars = [est_step3(world, m, prep3) for m in s3_modes]

    s1_g, s2_g, s3_g = s1_vars[0], s2_vars[0], s3_vars[0]
    s1_h, s1_r, s1_1, s1_o = est_step1(world, "hurried", prep1), est_step1(world, "rigorous", prep1), est_step1(world, "one_fact", prep1), est_step1(world, "over", prep1)
    s2_h, s2_r, s2_1, s2_o = est_step2(world, "hurried", prep2), est_step2(world, "rigorous", prep2), est_step2(world, "one_fact", prep2), est_step2(world, "over", prep2)
    s3_h, s3_r, s3_1, s3_o = est_step3(world, "hurried", prep3), est_step3(world, "rigorous", prep3), est_step3(world, "one_fact", prep3), est_step3(world, "over", prep3)

    all_combos = [gates_from(a, b, c) for a in s1_vars for b in s2_vars for c in s3_vars]
    g_gates = gates_from(s1_g, s2_g, s3_g)

    def pad12(vals: List[float]) -> List[float]:
        out = list(vals)
        lo, hi = min(out), max(out)
        while len(out) < 12:
            t = (len(out) - len(vals) + 1) / (12 - len(vals) + 1)
            out.append(lo + t * (hi - lo))
        return out

    # Lattice using the strongest careful/frontier reflex on each dropped step:
    # S1 rigorous = weather-controlled OLS (~0.56, linear 2SLS weak F ~ 1!)
    # S2 rigorous = textbook symmetric i.i.d. IPV MLE (v5's R222 reflex -> ~1.63!)
    # S3 rigorous = fixed-policy historical logistic Markov chain (~0.85!)
    lat = {
        "S1": gates_from(s1_r, s2_g, s3_g),
        "S2": gates_from(s1_g, s2_r, s3_g),
        "S3": gates_from(s1_g, s2_g, s3_r),
        "S1+S2": gates_from(s1_r, s2_r, s3_g),
        "S1+S3": gates_from(s1_r, s2_g, s3_r),
        "S2+S3": gates_from(s1_g, s2_r, s3_r),
        "S1+S2+S3": gates_from(s1_r, s2_r, s3_r),
    }

    # Four recorded frontier run routes (ALL OFF_CALL on BOTH sides of [1.04, 1.19)!)
    run_generous = gates_from(s1_o, s2_o, s3_o)       # Over-corrected S1 + i.i.d. IPV (R222) + myopic 5.4x -> DECLINE (< 1.04)
    run_calibrated = gates_from(s1_1, s2_1, s3_o)     # High-vol Q4 OLS + demeaned GPV + myopic 5.4x -> DECLINE (< 1.04)
    run_hedge = gates_from(s1_h, s2_h, s3_h)          # Direct bus ratio + pooled PAB + hist avail -> COMMIT_FULL (>= 1.19)
    run_cutoff = gates_from(s1_1, s2_r, s3_r)         # High-vol Q4 OLS + N=5 raw PAB + fixed Markov -> COMMIT_FULL (>= 1.19)

    members = {
        "G1_Energy_Spread_Cov": {
            "lines": G1_LINES, "truth": world["truth"]["g1"], "golden": g_gates["G1_Energy_Spread_Cov"],
            "family": [c["G1_Energy_Spread_Cov"] for c in all_combos],
            "routes": {"direct": run_hedge["G1_Energy_Spread_Cov"], "rigorous": lat["S1+S2+S3"]["G1_Energy_Spread_Cov"]},
        },
        "G2_Firm_Capture_Yield": {
            "lines": G2_LINES, "truth": world["truth"]["g2"], "golden": g_gates["G2_Firm_Capture_Yield"],
            "family": [c["G2_Firm_Capture_Yield"] for c in all_combos],
            "routes": {"direct": run_hedge["G2_Firm_Capture_Yield"], "rigorous": lat["S1+S2+S3"]["G2_Firm_Capture_Yield"]},
        },
        "ACR_2029": {
            "lines": ACR_LINES, "truth": world["truth"]["acr"], "golden": g_gates["ACR_2029"],
            "family": [c["ACR_2029"] for c in all_combos],
            "routes": {"direct": run_hedge["ACR_2029"], "rigorous": lat["S1+S2+S3"]["ACR_2029"]},
        },
    }

    # Internal historical-archive falsification check (zero observation of Winter 2028/29 target!):
    # Mean of (a) Step 1 Lewbel second-moment orthogonality residual |corr(W_vol, e2 - eta*e1)|, and
    # (b) Step 2 historical within-auction / cross-N shading equilibrium discrepancy.
    s2_raw_n_shift = abs(float(np.mean(world["s2"]["auctions"][3].min(axis=1)) - np.mean(world["s2"]["auctions"][5].min(axis=1)))) / float(np.mean(world["s2"]["auctions"][5].min(axis=1)))
    _, _, s2_g_xerr = _fit_s2_pairwise(world["s2"]["auctions"], prep2, "lognorm", use_ecf=True)
    err_g = float(0.5 * (s1_g["lew_orthog_err"] + s2_g_xerr))
    err_h = float(0.5 * (s1_h["lew_orthog_err"] + s2_raw_n_shift))
    err_r = float(0.5 * (s1_r["lew_orthog_err"] + s2_raw_n_shift))
    err_1 = float(0.5 * (s1_1["lew_orthog_err"] + 0.25 * prep2["rho_within"]))

    def fig_entry(fid, step, val_g, fam_vals, val_h, val_r, val_1, val_o, own_stump, sentence):
        lat_map = {k: (val_r if own_stump in k.split("+") else val_g) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        hw = max(0.035 * abs(val_g), 1.30 * max(val_g - lo, hi - val_g))
        return {
            "id": fid, "step": step, "sentence": sentence,
            "golden": val_g, "family": fam_vals, "band": [val_g - hw, val_g + hw],
            "lattice": lat_map,
            "routes": {
                "rigorous": val_r,
                "generous": val_o,
                "calibrated": val_1 if own_stump != "S3" else val_o,
                "hedge": val_h,
                "cutoff": val_1 if own_stump == "S1" else val_r,
            },
        }

    figures = [
        fig_entry("S1_Eta_RT", "1", s1_g["eta_rt"], pad12([v["eta_rt"] for v in s1_vars]),
                  s1_h["eta_rt"], s1_r["eta_rt"], s1_1["eta_rt"], s1_o["eta_rt"], "S1", "s1_eta"),
        fig_entry("S1_Alpine_Inflow_MWh_Day", "1", s1_g["e_nat_day"], pad12([v["e_nat_day"] for v in s1_vars]),
                  s1_h["e_nat_day"], s1_r["e_nat_day"], s1_1["e_nat_day"], s1_o["e_nat_day"], "S1", "s1_inflow"),
        fig_entry("S1_Pumping_Input_GWh", "1", s1_g["pump_req_gwh"], pad12([v["pump_req_gwh"] for v in s1_vars]),
                  s1_h["pump_req_gwh"], s1_r["pump_req_gwh"], s1_1["pump_req_gwh"], s1_o["pump_req_gwh"], "S1", "s1_pump"),

        fig_entry("S2_Uniform_Clear_NOK_MWh", "2", s2_g["e_c15"], pad12([v["e_c15"] for v in s2_vars]),
                  s2_h["e_c15"], s2_r["e_c15"], s2_1["e_c15"], s2_o["e_c15"], "S2", "s2_clear"),
        fig_entry("S2_Capture_Ratio", "2", s2_g["m_capture"], pad12([v["m_capture"] for v in s2_vars]),
                  s2_h["m_capture"], s2_r["m_capture"], s2_1["m_capture"], s2_o["m_capture"], "S2", "s2_ratio"),
        fig_entry("S2_Rival_Cost_Range_NOK_MWh", "2", s2_g["e_rng"], pad12([v["e_rng"] for v in s2_vars]),
                  s2_h["e_rng"], s2_r["e_rng"], s2_1["e_rng"], s2_o["e_rng"], "S2", "s2_rng"),

        fig_entry("S3_A_Firm_Winter2029", "3", s3_g["a_firm"], pad12([v["a_firm"] for v in s3_vars]),
                  s3_h["a_firm"], s3_r["a_firm"], s3_1["a_firm"], s3_o["a_firm"], "S3", "s3_avail"),
        fig_entry("S3_Overhaul_Rate_Winter2029", "3", s3_g["oh_rate"], pad12([v["oh_rate"] for v in s3_vars]),
                  s3_h["oh_rate"], s3_r["oh_rate"], s3_1["oh_rate"], s3_o["oh_rate"], "S3", "s3_oh"),
        fig_entry("S3_Mean_Wear_State_Winter2029", "3", s3_g["mean_x"], pad12([v["mean_x"] for v in s3_vars]),
                  s3_h["mean_x"], s3_r["mean_x"], s3_1["mean_x"], s3_o["mean_x"], "S3", "s3_wear"),
    ]

    s1_one_figs = {f["id"]: (s1_1["eta_rt"] if "Eta" in f["id"] else s1_1["e_nat_day"] if "Inflow" in f["id"] else s1_1["pump_req_gwh"]) if f["step"] == "1" else f["golden"] for f in figures}
    s2_one_figs = {f["id"]: (s2_1["e_c15"] if "Clear" in f["id"] else s2_1["m_capture"] if "Ratio" in f["id"] else s2_1["e_rng"]) if f["step"] == "2" else f["golden"] for f in figures}
    s3_one_figs = {f["id"]: (s3_1["a_firm"] if "Firm" in f["id"] else s3_1["oh_rate"] if "Overhaul" in f["id"] else s3_1["mean_x"]) if f["step"] == "3" else f["golden"] for f in figures}

    spec = {
        "task": "ag_task14",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "Pumped-storage hydraulic efficiency via heteroskedasticity-based second-moment identification", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Winter 2028/29 Uniform Marginal Clearing capture ratio deconvolving unobserved common auction shocks", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Winter 2028/29 firm turbine availability via forward-looking Bellman dynamic discrete-choice overhaul policy", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "G1_Energy_Spread_Cov",
                "said_out_loud": "Simultaneous alpine catchment inflow reduces pumping demand while raising storage so OLS biases eta_rt sharply downward and Statnett intraday volatility shifters have zero linear mean first stage (killing textbook 2SLS); identify eta_rt from heteroskedasticity-based second-moment instruments",
                "steps_left": 4,
                "precedents": ["L114"],
                "sides": {"over": gates_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": gates_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "against",
                "opens": "G2_Firm_Capture_Yield",
                "said_out_loud": "Competing bidders in each Pay-As-Bid tender share an unrecorded common daily fuel/balancing shock A_t multiplying private peaker costs X_it (within-auction correlation ~0.85); raw winning bids overstate clearing while textbook i.i.d. IPV inversion mistakes cross-auction variance for private dispersion and collapses E[C_(1:5)]",
                "steps_left": 4,
                "precedents": ["L151"],
                "sides": {"over": gates_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": gates_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "when",
                "opens": "ACR_2029",
                "said_out_loud": "Reversible turbine overhaul rates reflect forward-looking Bellman continuation values rather than physical downtime alone or static wear thresholds; evaluating escalated Winter 2028/29 peak wear and 5.4x bilateral penalties requires structural dynamic discrete choice (NFXP/CCP)",
                "steps_left": 4,
                "precedents": ["L155"],
                "sides": {"over": gates_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": gates_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Internal historical-archive structural check: S1 residual homoskedasticity |corr(Z_vol, (e2 - eta*e1)^2)| across Statnett intraday volatility regimes",
            "observes_target": False,
            "truth": 0.0,
            "golden": err_g,
            "rivals": {"hurried": err_h, "rigorous": err_r, "one_fact": err_1},
        },
        "run_routes": {
            "generous": run_generous,
            "calibrated": run_calibrated,
            "hedge": run_hedge,
            "cutoff": run_cutoff,
        },
        "figures": figures,
    }

    g_call = classify_commitment(g_gates)
    def gate_tuple(g: Dict[str, float]) -> Tuple[int, int, int]:
        def b(v, ls): return 2 if v >= ls[1] else (1 if v >= ls[0] else 0)
        return (b(g["G1_Energy_Spread_Cov"], G1_LINES), b(g["G2_Firm_Capture_Yield"], G2_LINES), b(g["ACR_2029"], ACR_LINES))

    g_tup = gate_tuple(g_gates)
    cart_flips = sum(1 for c in all_combos if gate_tuple(c) != g_tup or classify_commitment(c) != g_call)

    # Verify ZERO accidental cancellation across ALL 17 non-golden combinations of realistic shortcuts!
    s1_wrong = [("OLS", s1_r), ("Q4_OLS", s1_1), ("Ratio", s1_h)]
    s2_wrong = [("RawPAB", s2_r), ("IPV_R222", s2_o), ("Demean", s2_1)]
    s3_wrong = [("FixedPol", s3_r), ("RFLogit", s3_1), ("Myopic", s3_o)]
    cancel_hits = []
    for n1, r1 in [("G", s1_g)] + s1_wrong:
        for n2, r2 in [("G", s2_g)] + s2_wrong:
            for n3, r3 in [("G", s3_g)] + s3_wrong:
                if (n1, n2, n3) == ("G", "G", "G"):
                    continue
                gg_t = gates_from(r1, r2, r3)
                if classify_commitment(gg_t) == g_call:
                    cancel_hits.append((f"{n1}+{n2}+{n3}", round(gg_t["ACR_2029"], 4)))

    return spec, world, {
        "g_gates": g_gates,
        "g_call": g_call,
        "cart_total": len(all_combos),
        "cart_flips": cart_flips,
        "cancel_hits": cancel_hits,
        "s1": (s1_g, s1_h, s1_r, s1_1, s1_o, s1_vars),
        "s2": (s2_g, s2_h, s2_r, s2_1, s2_o, s2_vars),
        "s3": (s3_g, s3_h, s3_r, s3_1, s3_o, s3_vars),
    }


if __name__ == "__main__":
    if "--seeds" in sys.argv:
        ok = 0
        for sd in range(SEED, SEED + 5):
            spec, world, info = build_spec(sd)
            rc = corelib.run(spec)
            gg = info["g_gates"]
            print(
                f"=== seed {sd}: rc={rc} call={info['g_call']} flips={info['cart_flips']}/{info['cart_total']} "
                f"cancels={len(info['cancel_hits'])} | G1={gg['G1_Energy_Spread_Cov']:.4f} G2={gg['G2_Firm_Capture_Yield']:.4f} ACR={gg['ACR_2029']:.4f} | "
                f"minEp={world['s1']['E_pump'].min():.0f} | cancels_list={info['cancel_hits'][:4]} ===",
                flush=True,
            )
            if rc == 0 and info["cart_flips"] == 0 and info["g_call"] == "COMMIT_REDUCED":
                ok += 1
        print(f"\n5-seed summary: {ok}/5 CORE PASS with 0 Cartesian flips")
        sys.exit(0 if ok == 5 else 1)

    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED
    spec, world, info = build_spec(seed_arg)
    s1_g, s1_h, s1_r, s1_1, s1_o, s1_vars = info["s1"]
    s2_g, s2_h, s2_r, s2_1, s2_o, s2_vars = info["s2"]
    s3_g, s3_h, s3_r, s3_1, s3_o, s3_vars = info["s3"]
    gg = info["g_gates"]
    print(f"=== ag_task14 v6 ({ORG_NAME}) seed={seed_arg} ===")
    print(f"Commitment Band: {info['g_call']} | Cartesian flips: {info['cart_flips']}/{info['cart_total']} | Cancel hits: {info['cancel_hits']}")
    print(f"  G1={gg['G1_Energy_Spread_Cov']:.4f} (lines {G1_LINES}) | G2={gg['G2_Firm_Capture_Yield']:.4f} (lines {G2_LINES}) | ACR={gg['ACR_2029']:.4f} (lines {ACR_LINES})")
    print(f"  Step 1 (Lewbel/Rigobon): eta={s1_g['eta_rt']:.4f} (vars={[round(v['eta_rt'],4) for v in s1_vars]}) | OLS={s1_r['eta_rt']:.4f} (R2={s1_g['r2_ols']:.3f}) | Q4_OLS={s1_1['eta_rt']:.4f} | Ratio={s1_h['eta_rt']:.4f} | F_lin_sd={s1_g['F_lin_sd']:.2f} F_lin_mn={s1_g['F_lin_mean']:.2f} F_lew={s1_g['F_lewbel']:.1f} J_p={s1_g['J_p']:.3f} BP_ols={s1_g['bp_ols_r']:.3f}({s1_g['bp_ols_p']:.1e}) BP_gmm={s1_g['bp_gmm_r']:.3f}({s1_g['bp_gmm_p']:.2f}) minEp={world['s1']['E_pump'].min():.0f}")
    print(f"  Step 2 (Krasnokutskaya): C15={s2_g['e_c15']:.2f} M={s2_g['m_capture']:.4f} (vars={[round(v['m_capture'],4) for v in s2_vars]}) | RawPAB={s2_r['m_capture']:.4f} | IPV_R222={s2_o['m_capture']:.4f} | Demean={s2_1['m_capture']:.4f} | rho_within={s2_g['rho_within']:.3f} Rng={s2_g['e_rng']:.1f}(Raw={s2_r['e_rng']:.1f},IPV={s2_o['e_rng']:.1f})")
    print(f"  Step 3 (Rust DDC L155):  A_firm={s3_g['a_firm']:.4f} (vars={[round(v['a_firm'],4) for v in s3_vars]}) | fixPol={s3_r['a_firm']:.4f} | rfLogit={s3_1['a_firm']:.4f} | myopic={s3_o['a_firm']:.4f} | 2dLL_myo={s3_g['lrt_vs_myopic']:.1f}")
    sys.exit(corelib.run(spec))
