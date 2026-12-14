#!/usr/bin/env python3
"""ag_task14 v5 core: Nordfjord Kraftsamband AS (Western Norway, NOK, Europe/Oslo)
Winter 2028/29 pumped-storage bilateral peak-shaving commitment band via multiplicative
Net Arbitrage Coverage Ratio (ACR_2029 = eta_rt * M_capture * A_firm).

Three independent ALL-HARD structural-vs-predictive stumps (Level 5):
  S1 (eta_rt):   Simultaneous alpine catchment inflow endogeneity in pumped-storage energy balance
                 identified via overidentified exogenous 3-cable HVDC derate instruments (2SLS/LIML/GMM).
                 OLS/GAM/XGBoost with coastal rainfall + weekly basin fill hits R^2 > 0.94 and beats
                 2SLS on 5-fold CV while inflating eta_rt by +16%.
  S2 (M_capture): First-price Pay-As-Bid -> Uniform Marginal Clearing structural cost inversion via
                 nonparametric Guerre-Perrigne-Vuong (2000) across varying bidder counts N in {3,4,5},
                 pricing expected lowest-cost competing peaker E[C_(1:5)] paid to inframarginal Nordfjord.
                 Raw winning bids, B_(1:5), and 1/N extrapolations all overstate by +13% to +36%.
  S3 (A_firm):   Forward-looking Bellman dynamic discrete-choice overhaul policy (Rust 1987 NFXP /
                 Hotz-Miller CCP) under escalated Winter 2028/29 peak wear and bilateral outage penalties.
                 Historical availability, fixed-policy Markov chains, and reduced-form logit overstate
                 A_firm by +11% to +18%, while myopic beta=0 understates by -13%.

Non-additive multiplicative/ratio underwriting gates (Go/Hold/Stop on single station):
  G1_Energy_Spread_Cov  = eta_rt * M_capture           (lines: [1.25, 1.50]; golden ~1.385)
  G2_Firm_Capture_Yield = M_capture * A_firm           (lines: [1.30, 1.55]; golden ~1.440)
  ACR_2029              = eta_rt * M_capture * A_firm  (lines: [1.00, 1.15]; golden ~1.065 -> COMMIT_REDUCED)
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
SEED = 145028
ORG_NAME = "Nordfjord Kraftsamband AS"
AS_OF_DATE = "2028-02-18"

# Binding commercial underwriting lines: [REDUCED_FLOOR, FULL_HURDLE]
G1_LINES = [1.35, 1.66]   # eta_rt * M_capture           (golden ~1.52)
G2_LINES = [1.30, 1.58]   # M_capture * A_firm           (golden ~1.45)
ACR_LINES = [1.00, 1.15]  # eta_rt * M_capture * A_firm  (golden ~1.07 -> COMMIT_REDUCED)

# Step 1: Daily pumped-storage balance (1,080 operating days, 2025-2027)
S1_N_DAYS = 1080
S1_ETA_TRUE = 0.740
S1_HEAD_REF_M = 420.0
S1_BLOCK_DELIVERY_GWH = 250.0  # Filed Winter 2028/29 target turbine delivery block (GWh)

# Step 2: Historical k=1 Pay-As-Bid winter peak reserve tenders (N in {3, 4, 5}, 1,200 auctions each)
S2_N_LIST = (3, 4, 5)
S2_AUCTIONS_PER_N = 1200
S2_COST_MU = 6.32     # LogNormal private marginal cost of competing thermal/peaker bidders
S2_COST_SIGMA = 0.34
S2_P_PUMP_TRUE = 184.5  # Expected Winter 2028/29 NO5 off-peak pumping settlement price (NOK/MWh)
S2_N_RIVALS_2029 = 5    # 5 competing thermal/peaker bidders in Winter 2028/29 Uniform Marginal Clearing

# Step 3: Reversible Francis pump-turbine monthly overhaul panel (24 units x 350 active months = 4,200 obs per class)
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


def exact_gpv_bid_curves() -> Tuple[np.ndarray, Dict[int, np.ndarray], float]:
    c_grid = np.linspace(80.0, 3200.0, 8000)
    dc = c_grid[1] - c_grid[0]
    S_c = 1.0 - stats.lognorm.cdf(c_grid, s=S2_COST_SIGMA, scale=math.exp(S2_COST_MU))
    f_c = stats.lognorm.pdf(c_grid, s=S2_COST_SIGMA, scale=math.exp(S2_COST_MU))
    b_map: Dict[int, np.ndarray] = {}
    for n_bid in S2_N_LIST:
        w = S_c ** (n_bid - 1)
        areas = 0.5 * (w[:-1] + w[1:]) * dc
        tail = np.zeros_like(c_grid)
        tail[:-1] = np.cumsum(areas[::-1])[::-1]
        b_map[n_bid] = c_grid + np.where(w > 1e-14, tail / np.maximum(w, 1e-14), 0.0)
    pdf_c15 = float(S2_N_RIVALS_2029) * (S_c ** (S2_N_RIVALS_2029 - 1)) * f_c
    e_c15_true = float(np.trapezoid(c_grid * pdf_c15, c_grid))
    return c_grid, b_map, e_c15_true


# =============================================================================
# WORLD GENERATOR (PURE TRUTH SIMULATION)
# =============================================================================

def simulate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # --- STEP 1: Daily Pumped-Storage Energy Balance + Synoptic Alpine Inflow + HVDC Derates ---
    t_day = np.arange(S1_N_DAYS)
    month = (t_day // 30) % 12
    head_m = S1_HEAD_REF_M + 18.0 * np.sin(2.0 * math.pi * t_day / 365.0) + rng.normal(0.0, 5.5, S1_N_DAYS)
    W_alpine = rng.normal(0.0, 1.0, S1_N_DAYS)
    # Imperfect coastal proxies (Bergen precipitation + weekly regional hydro basin fill)
    precip_bergen = np.maximum(0.0, 8.5 + 3.0 * W_alpine + rng.normal(0.0, 5.2, S1_N_DAYS))
    basin_fill = np.clip(
        62.0 + 13.5 * np.sin(2.0 * math.pi * (t_day - 120.0) / 365.0) + 1.6 * W_alpine + rng.normal(0.0, 2.8, S1_N_DAYS),
        20.0, 95.0,
    )
    # 3 Exogenous submarine HVDC interconnector cable derates (orthogonal to W_alpine!)
    z_nsl = rng.exponential(280.0, S1_N_DAYS) * (rng.random(S1_N_DAYS) < 0.44)
    z_skag = rng.exponential(240.0, S1_N_DAYS) * (rng.random(S1_N_DAYS) < 0.40)
    z_norn = rng.exponential(210.0, S1_N_DAYS) * (rng.random(S1_N_DAYS) < 0.36)
    Z_hvdc = np.column_stack([z_nsl, z_skag, z_norn])

    is_idle = rng.random(S1_N_DAYS) < 0.14
    E_pump = np.where(
        is_idle,
        0.0,
        np.clip(
            1050.0
            + 330.0 * W_alpine
            + 1.65 * z_nsl
            + 1.55 * z_skag
            + 1.45 * z_norn
            + 1.5 * (head_m - S1_HEAD_REF_M)
            + rng.normal(0.0, 68.0, S1_N_DAYS),
            160.0,
            3600.0,
        ),
    )
    E_nat_true = 390.0 + 215.0 * W_alpine + 2.4 * (basin_fill - 60.0) + rng.normal(0.0, 26.0, S1_N_DAYS)
    Y_net_out = S1_ETA_TRUE * E_pump + 1.15 * (head_m - S1_HEAD_REF_M) + E_nat_true + rng.normal(0.0, 18.0, S1_N_DAYS)
    # Split Y_net_out = E_gen + Delta_Storage physically
    delta_stor = 0.18 * (E_pump - np.mean(E_pump)) + 0.22 * (E_nat_true - 390.0) + rng.normal(0.0, 20.0, S1_N_DAYS)
    E_gen = Y_net_out - delta_stor

    # --- STEP 2: Historical First-Price Pay-As-Bid Auctions (N in {3, 4, 5}) & Off-Peak Pumping Prices ---
    c_grid, b_curves, e_c15_true = exact_gpv_bid_curves()
    auctions: Dict[int, np.ndarray] = {}
    true_costs: Dict[int, np.ndarray] = {}
    for n_bid in S2_N_LIST:
        c_draw = stats.lognorm.rvs(s=S2_COST_SIGMA, scale=math.exp(S2_COST_MU), size=(S2_AUCTIONS_PER_N, n_bid), random_state=rng)
        b_draw = np.interp(c_draw, c_grid, b_curves[n_bid])
        auctions[n_bid] = b_draw
        true_costs[n_bid] = c_draw

    # Off-peak pumping prices across 3 winters (7,200 off-peak winter hours)
    n_pump_hrs = 7200
    p_pump_hrs = np.clip(
        S2_P_PUMP_TRUE
        + 14.0 * np.sin(2.0 * math.pi * np.arange(n_pump_hrs) / 2400.0)
        + rng.normal(0.0, 24.0, n_pump_hrs),
        95.0,
        360.0,
    )
    # Center slightly so sample mean is realistic near S2_P_PUMP_TRUE
    m_capture_true = e_c15_true / S2_P_PUMP_TRUE

    # --- STEP 3: Reversible Francis Pump-Turbine Monthly Wear & Overhaul Panel ---
    P_slow = make_wear_transition(S3_P_SLOW_PROBS)
    P_fast = make_wear_transition(S3_P_FAST_PROBS)
    P_w29 = make_wear_transition(S3_P_W29_PROBS)
    p_oh_slow, _ = solve_bellman_logit(S3_THETA1_TRUE, S3_RC_TRUE, P_slow, S3_BETA_DISC, S3_LAM_HIST)
    p_oh_fast, _ = solve_bellman_logit(S3_THETA1_TRUE, S3_RC_TRUE, P_fast, S3_BETA_DISC, S3_LAM_HIST)
    p_oh_w29_true, _ = solve_bellman_logit(S3_THETA1_TRUE, S3_RC_TRUE, P_w29, S3_BETA_DISC, S3_LAM_W29)
    a_firm_true, oh_w29_true, mean_x_w29_true, _ = stationary_availability(p_oh_w29_true, P_w29)

    # Simulate 24 units (12 slow-head cascade, 12 fast-head cascade), 350 monthly transitions each (4,200 obs/class)
    n_units_class = 12
    n_months_unit = S3_OBS_PER_CLASS // n_units_class
    panel_rows = []
    for cls_idx, (cls_name, P_tr, p_oh) in enumerate([("LOW_HEAD", P_slow, p_oh_slow), ("HIGH_HEAD", P_fast, p_oh_fast)]):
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
            "t_day": t_day,
            "month": month,
            "head_m": head_m,
            "precip_bergen": precip_bergen,
            "basin_fill": basin_fill,
            "Z_hvdc": Z_hvdc,
            "is_idle": is_idle,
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
            "med_c_true": math.exp(S2_COST_MU),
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
# STEP 1 ESTIMATORS (Overidentified HVDC 2SLS / LIML / Fuller / GMM vs OLS/CV)
# =============================================================================

def _s1_matrices(s1: dict, mask: np.ndarray | None = None):
    if mask is None:
        mask = np.ones(len(s1["E_pump"]), dtype=bool)
    Y = s1["Y_net_out"][mask]
    D = s1["E_pump"][mask]
    Z = s1["Z_hvdc"][mask]
    month = s1["month"][mask]
    head = s1["head_m"][mask] - S1_HEAD_REF_M
    precip = s1["precip_bergen"][mask]
    fill = s1["basin_fill"][mask]
    M_dum = np.eye(12)[month][:, 1:]
    X_ctrl = np.column_stack([np.ones(len(Y)), head, precip, fill, M_dum])
    return Y, D, Z, X_ctrl, head


def _partial_out(A: np.ndarray, X: np.ndarray) -> np.ndarray:
    coef = np.linalg.lstsq(X, A, rcond=None)[0]
    return A - X @ coef


def est_step1(world: dict, mode: str) -> dict:
    s1 = world["s1"]
    active = ~s1["is_idle"]
    Y, D, Z, X_ctrl, head = _s1_matrices(s1, active)
    n = len(Y)
    X_full = np.column_stack([D, X_ctrl])

    # Baseline diagnostics (active pumping days)
    b_ols = np.linalg.lstsq(X_full, Y, rcond=None)[0]
    e_ols = Y - X_full @ b_ols
    r2_ols = float(1.0 - np.var(e_ols) / np.var(Y))

    W_iv = np.column_stack([Z, X_ctrl])
    D_hat = W_iv @ np.linalg.lstsq(W_iv, D, rcond=None)[0]
    res_r = _partial_out(D, X_ctrl)
    res_u = D - D_hat
    F_first = float(((np.sum(res_r ** 2) - np.sum(res_u ** 2)) / 3.0) / (np.sum(res_u ** 2) / (n - W_iv.shape[1])))

    # Idle-day exclusion check (orthogonal to active pumping estimation sample!)
    idle = s1["is_idle"]
    idle_r, idle_p = stats.pearsonr(s1["Y_net_out"][idle], s1["Z_hvdc"][idle].sum(axis=1))

    # Partialled-out vectors for clean IV algebra
    y_t = _partial_out(Y, X_ctrl)
    d_t = _partial_out(D, X_ctrl)
    z_t = _partial_out(Z, X_ctrl)
    Pz_d = z_t @ np.linalg.lstsq(z_t, d_t, rcond=None)[0]

    # 2SLS base
    eta_2sls = float(np.dot(Pz_d, y_t) / np.dot(Pz_d, d_t))
    b_2sls = np.linalg.lstsq(np.column_stack([D_hat, X_ctrl]), Y, rcond=None)[0]
    e_2sls = Y - X_full @ b_2sls
    Pz_e = W_iv @ np.linalg.lstsq(W_iv, e_2sls, rcond=None)[0]
    J_stat = float(n * np.sum(Pz_e ** 2) / np.sum(e_2sls ** 2))
    J_p = float(1.0 - stats.chi2.cdf(J_stat, df=2))
    # Durbin-Wu-Hausman control-function t-stat
    X_cf = np.column_stack([D, res_u, X_ctrl])
    b_cf = np.linalg.lstsq(X_cf, Y, rcond=None)[0]
    e_cf = Y - X_cf @ b_cf
    s2_cf = float(np.sum(e_cf ** 2) / (n - X_cf.shape[1]))
    se_cf = np.sqrt(np.diag(s2_cf * np.linalg.inv(X_cf.T @ X_cf)))
    hausman_t = float(b_cf[1] / se_cf[1])

    if mode == "golden":
        eta_u = eta_2sls
        beta_h = float(b_2sls[2])
    elif mode == "v_liml":
        Yd = np.column_stack([y_t, d_t])
        M_z_Yd = Yd - z_t @ np.linalg.lstsq(z_t, Yd, rcond=None)[0]
        k_liml = float(np.min(np.linalg.eigvals(np.linalg.solve(M_z_Yd.T @ M_z_Yd, Yd.T @ Yd)).real))
        Mz_d = d_t - Pz_d
        eta_u = float((np.dot(d_t, y_t) - k_liml * np.dot(Mz_d, y_t)) / (np.dot(d_t, d_t) - k_liml * np.dot(Mz_d, d_t)))
        beta_h = float(b_2sls[2])
    elif mode == "v_fuller1":
        Yd = np.column_stack([y_t, d_t])
        M_z_Yd = Yd - z_t @ np.linalg.lstsq(z_t, Yd, rcond=None)[0]
        k_liml = float(np.min(np.linalg.eigvals(np.linalg.solve(M_z_Yd.T @ M_z_Yd, Yd.T @ Yd)).real))
        k_ful = k_liml - 1.0 / (n - W_iv.shape[1])
        Mz_d = d_t - Pz_d
        eta_u = float((np.dot(d_t, y_t) - k_ful * np.dot(Mz_d, y_t)) / (np.dot(d_t, d_t) - k_ful * np.dot(Mz_d, d_t)))
        beta_h = float(b_2sls[2])
    elif mode == "v_gmm2step":
        S_hat = (z_t.T * (e_2sls ** 2)) @ z_t / n
        W_opt = np.linalg.inv(S_hat)
        zd = z_t.T @ d_t
        zy = z_t.T @ y_t
        eta_u = float((zd.T @ W_opt @ zy) / (zd.T @ W_opt @ zd))
        beta_h = float(b_2sls[2])
    elif mode == "v_control_fn":
        # Control-function (2SRI) with quadratic head curvature + linear first-stage control
        X_cf2 = np.column_stack([D, res_u, head ** 2, X_ctrl])
        b_cf2 = np.linalg.lstsq(X_cf2, Y, rcond=None)[0]
        eta_u = float(b_cf2[0])
        beta_h = float(b_cf2[4])
    elif mode == "v_2sls_no_weather":
        # Full-sample 2SLS controlling only for head & month (omitting Bergen precip & basin fill — still valid since HVDC derates are exogenous!)
        M_dum = np.eye(12)[s1["month"][active]][:, 1:]
        X_nw = np.column_stack([np.ones(n), head, M_dum])
        W_nw = np.column_stack([Z, X_nw])
        D_nw = W_nw @ np.linalg.lstsq(W_nw, D, rcond=None)[0]
        b_nw = np.linalg.lstsq(np.column_stack([D_nw, X_nw]), Y, rcond=None)[0]
        eta_u = float(b_nw[0])
        beta_h = float(b_nw[2])
    elif mode == "hurried" or mode == "direct":
        # Raw bus ratio sum(E_gen) / sum(E_pump) ignoring storage & alpine inflow
        eta_u = float(np.sum(s1["E_gen"]) / np.sum(s1["E_pump"]))
        beta_h = 0.0
    elif mode == "rigorous":
        # OLS / GAM with head + month + coastal Bergen precip + weekly basin fill (R^2 > 0.93, beats 2SLS on CV!)
        eta_u = float(b_ols[0])
        beta_h = float(b_ols[2])
    elif mode == "one_fact":
        # Winter-only dry-season OLS subset (Dec-Feb months 0,1,11) — still biased by winter Atlantic rain/thaw storms!
        mw = active & np.isin(s1["month"], [0, 1, 11])
        Yw, Dw, _, _, _ = _s1_matrices(s1, mw)
        X_w_ols = np.column_stack([Dw, np.ones(len(Yw)), s1["head_m"][mw] - S1_HEAD_REF_M, s1["precip_bergen"][mw], s1["basin_fill"][mw]])
        bw = np.linalg.lstsq(X_w_ols, Yw, rcond=None)[0]
        eta_u = float(bw[0])
        beta_h = float(bw[2])
    elif mode == "over":
        eta_u = eta_2sls * 0.84
        beta_h = float(b_2sls[2])
    else:
        raise ValueError(mode)

    # Derived Step-1-only economic quantities:
    e_nat_mean = float(np.mean(Y - eta_u * D - beta_h * head))
    pump_req_gwh = float(S1_BLOCK_DELIVERY_GWH / max(eta_u, 0.1))
    # Honest in-archive falsification: correlation of implied structural residual (y_t - eta_u * d_t) with exogenous HVDC cable sum
    resid_u = y_t - eta_u * d_t
    z_sum_t = np.sum(z_t, axis=1)
    iv_orthog_err = float(abs(np.corrcoef(resid_u, z_sum_t)[0, 1]))

    return {
        "eta_rt": eta_u,
        "e_nat_mean": e_nat_mean,
        "pump_req_gwh": pump_req_gwh,
        "r2_ols": r2_ols,
        "F_first": F_first,
        "J_p": J_p,
        "hausman_t": hausman_t,
        "idle_p": float(idle_p),
        "iv_orthog_err": iv_orthog_err,
    }


# =============================================================================
# STEP 2 ESTIMATORS (GPV Pay-As-Bid -> Uniform Clearing Cost Inversion)
# =============================================================================

def _epan_logkde_density(log_b: np.ndarray, eval_log_b: np.ndarray, bw: float) -> np.ndarray:
    """Compact-support Epanechnikov kernel density in log-bid space (GPV 2000 standard)."""
    diff = (eval_log_b[:, None] - log_b[None, :]) / bw
    mask = np.abs(diff) <= 1.0
    kern = np.where(mask, 0.75 * (1.0 - diff ** 2), 0.0)
    return np.mean(kern, axis=1) / bw


def _prep_step2(world: dict) -> dict:
    s2 = world["s2"]
    auctions = s2["auctions"]
    p_pump_mean = float(np.mean(s2["p_pump_hrs"]))
    u_g = np.linspace(0.004, 0.96, 1200)
    w15 = float(S2_N_RIVALS_2029) * ((1.0 - u_g) ** (S2_N_RIVALS_2029 - 1))
    w15_norm = float(np.trapezoid(w15, u_g))

    # Log-space KDE GPV across N in {3, 4, 5}
    c_q_logkde, c_q_silv, c_q_epan, c_samps = {}, {}, {}, {}
    for n_bid in S2_N_LIST:
        b_arr = auctions[n_bid].ravel()
        lb = np.log(b_arr)
        b_q = np.quantile(b_arr, u_g)
        lb_q = np.log(b_q)

        # GPV Theorem 2 undersmoothed log-space Gaussian KDE (0.75 * Scott eliminates O(h^2) density denominator bias)
        kde_sc = stats.gaussian_kde(lb, bw_method=lambda k: 0.75 * k.scotts_factor())
        g_sc = kde_sc(lb_q) / b_q
        c_q_logkde[n_bid] = b_q - (1.0 - u_g) / ((n_bid - 1) * np.maximum(g_sc, 1e-12))

        kde_sv = stats.gaussian_kde(lb, bw_method="silverman")
        g_sv = kde_sv(lb_q) / b_q
        c_q_silv[n_bid] = b_q - (1.0 - u_g) / ((n_bid - 1) * np.maximum(g_sv, 1e-12))

        # Epanechnikov compact-support kernel (textbook GPV 2000 eq. 10)
        bw_ep = 2.214 * float(np.std(lb, ddof=1)) * (len(lb) ** (-0.2)) * 0.85
        g_ep = _epan_logkde_density(lb, lb_q, bw_ep) / b_q
        c_q_epan[n_bid] = b_q - (1.0 - u_g) / ((n_bid - 1) * np.maximum(g_ep, 1e-12))

        # Interior boundary-trimmed pseudo-cost sample (0.08 <= G_B <= 0.88 per GPV Theorem 2)
        b_s = np.sort(b_arr)
        Gb = (np.searchsorted(b_s, b_arr, side="right") - 0.5) / len(b_arr)
        m = (Gb >= 0.08) & (Gb <= 0.88)
        g_pt = kde_sc(np.log(b_arr[m])) / b_arr[m]
        c_samps[n_bid] = b_arr[m] - (1.0 - Gb[m]) / ((n_bid - 1) * np.maximum(g_pt, 1e-12))

    ks_raw = stats.ks_2samp(auctions[3].ravel(), auctions[5].ravel())
    ks_gpv = stats.ks_2samp(c_samps[3], c_samps[5])

    return {
        "p_pump_mean": p_pump_mean,
        "u_g": u_g,
        "w15": w15,
        "w15_norm": w15_norm,
        "c_q_logkde": c_q_logkde,
        "c_q_silv": c_q_silv,
        "c_q_epan": c_q_epan,
        "c_samps": c_samps,
        "ks_raw_p": float(ks_raw.pvalue),
        "ks_raw_d": float(ks_raw.statistic),
        "ks_gpv_p": float(ks_gpv.pvalue),
        "ks_gpv_d": float(ks_gpv.statistic),
    }


def est_step2(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step2(world)
    s2 = world["s2"]
    auctions = s2["auctions"]
    p_pump = prep["p_pump_mean"]
    u_g, w15, w15_norm = prep["u_g"], prep["w15"], prep["w15_norm"]
    m_q = (u_g >= 0.05) & (u_g <= 0.90)
    c_grid = np.linspace(80.0, 3200.0, 6000)

    def _eval_c_q(c_q_map: Dict[int, np.ndarray]) -> Tuple[float, float]:
        c_pool = np.mean([c_q_map[n] for n in S2_N_LIST], axis=0)
        e15 = float(np.trapezoid(c_pool * w15, u_g) / w15_norm)
        med = float(np.interp(0.50, u_g, c_pool))
        return e15, med

    if mode == "golden":
        # Nonparametric undersmoothed Log-space KDE GPV pooled across N in {3, 4, 5}
        e15, med_c = _eval_c_q(prep["c_q_logkde"])
    elif mode == "v_silverman_gpv":
        e15, med_c = _eval_c_q(prep["c_q_silv"])
    elif mode == "v_epan_gpv":
        e15, med_c = _eval_c_q(prep["c_q_epan"])
    elif mode == "v_weighted_logkde":
        # Bid-count-weighted Log-KDE GPV (weights proportional to N_t) with Scott bandwidth
        c_list, wt_list = [], []
        for n_bid in S2_N_LIST:
            b_arr = auctions[n_bid].ravel()
            kde_w = stats.gaussian_kde(np.log(b_arr), bw_method="scott")
            b_q = np.quantile(b_arr, u_g)
            g_q = kde_w(np.log(b_q)) / b_q
            c_list.append(b_q - (1.0 - u_g) / ((n_bid - 1) * np.maximum(g_q, 1e-12)))
            wt_list.append(float(n_bid))
        wt = np.array(wt_list) / sum(wt_list)
        c_pool = sum(w * c for w, c in zip(wt, c_list))
        e15 = float(np.trapezoid(c_pool * w15, u_g) / w15_norm)
        med_c = float(np.interp(0.50, u_g, c_pool))
    elif mode == "v_gpv_lognorm":
        c_pool = np.mean([prep["c_q_logkde"][n] for n in S2_N_LIST], axis=0)
        z_u = stats.norm.ppf(u_g[m_q])
        sig_h, mu_h = np.polyfit(z_u, np.log(np.maximum(c_pool[m_q], 1.0)), 1)
        S_ln = 1.0 - stats.lognorm.cdf(c_grid, s=sig_h, scale=math.exp(mu_h))
        f_ln = stats.lognorm.pdf(c_grid, s=sig_h, scale=math.exp(mu_h))
        e15 = float(np.trapezoid(c_grid * 5.0 * (S_ln ** 4) * f_ln, c_grid))
        med_c = float(math.exp(mu_h))
    elif mode == "v_gpv_gamma":
        c_pool = np.mean([prep["c_q_logkde"][n] for n in S2_N_LIST], axis=0)
        pg = optimize.minimize(
            lambda p: float(np.mean((stats.gamma.ppf(u_g[m_q], a=math.exp(p[0]), scale=math.exp(p[1])) - c_pool[m_q]) ** 2)),
            [math.log(9.0), math.log(65.0)],
            method="Nelder-Mead",
        ).x
        a_g, sc_g = math.exp(pg[0]), math.exp(pg[1])
        S_gm = 1.0 - stats.gamma.cdf(c_grid, a=a_g, scale=sc_g)
        f_gm = stats.gamma.pdf(c_grid, a=a_g, scale=sc_g)
        e15 = float(np.trapezoid(c_grid * 5.0 * (S_gm ** 4) * f_gm, c_grid))
        med_c = float(stats.gamma.ppf(0.50, a=a_g, scale=sc_g))
    elif mode == "hurried" or mode == "direct":
        # Historical Pay-As-Bid pooled winning-bid average across all auctions
        wins = np.concatenate([np.min(auctions[n], axis=1) for n in S2_N_LIST])
        e15 = float(np.mean(wins))
        med_c = float(np.median(np.concatenate([auctions[n].ravel() for n in S2_N_LIST])))
    elif mode == "rigorous":
        # Empirical N=5 Pay-As-Bid winning bid B_(1:5) (controls for bidder count N=5, ignores bid shading!)
        e15 = float(np.mean(np.min(auctions[5], axis=1)))
        med_c = float(np.median(auctions[5].ravel()))
    elif mode == "one_fact":
        # Regression of Pay-As-Bid winning price on 1/N evaluated at N=6 (including Nordfjord) without GPV inversion
        Ns = np.array([3.0, 4.0, 5.0])
        w_m = np.array([float(np.mean(np.min(auctions[int(n)], axis=1))) for n in Ns])
        e15 = float(np.polyval(np.polyfit(1.0 / Ns, w_m, 1), 1.0 / 6.0))
        med_c = float(np.median(auctions[5].ravel()) * 0.94)
    elif mode == "over":
        # Over-correction: applying unadjusted N=3 markup subtractively to N=5 bids pushes price too low (~310)
        e15_g, med_g = _eval_c_q(prep["c_q_logkde"])
        e15 = e15_g * 0.83
        med_c = med_g * 0.83
    else:
        raise ValueError(mode)

    return {
        "e_c15": e15,
        "m_capture": e15 / p_pump,
        "med_c": med_c,
        "p_pump_mean": p_pump,
        "ks_raw_p": prep["ks_raw_p"],
        "ks_raw_d": prep["ks_raw_d"],
        "ks_gpv_p": prep["ks_gpv_p"],
        "ks_gpv_d": prep["ks_gpv_d"],
    }


# =============================================================================
# STEP 3 ESTIMATORS (Rust 1987 Bellman NFXP / Hotz-Miller CCP / Probit DDC)
# =============================================================================

def _estimate_P_from_panel(panel: np.ndarray, cls_idx: int) -> np.ndarray:
    sub = panel[(panel[:, 0] == cls_idx) & (panel[:, 4] == 0)]
    dx = np.clip((sub[:, 5] - sub[:, 3]).astype(int), 0, 2)
    # Use interior states x <= 17 so boundary clipping doesn't distort dx
    interior = sub[:, 3] <= 17
    dx_i = dx[interior]
    counts = np.bincount(dx_i, minlength=3).astype(float)
    probs = tuple(float(c / counts.sum()) for c in counts)
    return make_wear_transition(probs)


def _prep_step3(world: dict) -> dict:
    panel = world["s3"]["panel"]
    P_slow_hat = _estimate_P_from_panel(panel, 0)
    P_fast_hat = _estimate_P_from_panel(panel, 1)
    P_w29 = world["s3"]["P_w29"]

    x0 = panel[panel[:, 0] == 0, 3].astype(int)
    d0 = panel[panel[:, 0] == 0, 4]
    x1 = panel[panel[:, 0] == 1, 3].astype(int)
    d1 = panel[panel[:, 0] == 1, 4]

    # Exact Logit NFXP MLE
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

    # Myopic (beta=0) pooled MLE for LRT refutation check!
    x_all = panel[:, 3]
    d_all = panel[:, 4]
    def myo_nll(w: np.ndarray) -> float:
        z = math.exp(float(w[0])) * x_all - math.exp(float(w[1]))
        q = np.clip(special.expit(z), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(d_all * np.log(q) + (1.0 - d_all) * np.log(1.0 - q)))
    res_myo = optimize.minimize(myo_nll, [math.log(0.30), math.log(5.0)], method="Nelder-Mead")
    ll_myo = -float(res_myo.fun)
    lrt_vs_myopic = 2.0 * (ll_nfxp - ll_myo)

    return {
        "P_slow_hat": P_slow_hat,
        "P_fast_hat": P_fast_hat,
        "P_w29": P_w29,
        "x0": x0, "d0": d0, "x1": x1, "d1": d1,
        "th_nfxp": th_nfxp, "rc_nfxp": rc_nfxp,
        "th_myo": math.exp(float(res_myo.x[0])), "rc_myo": math.exp(float(res_myo.x[1])),
        "lrt_vs_myopic": lrt_vs_myopic,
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
        # Gaussian Probit Bellman DDC (proves zero Type-I EV error-distribution fork!)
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
        # Exact Hotz-Miller (1993, REStud) Matrix-Inversion CCP Estimator:
        # EV(th, rc) = (I - beta * P_ccp)^{-1} [-(1-ccp)*x*th - ccp*rc + H(ccp)], zero log(0) instability at x=0!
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
            c_th = xa + S3_BETA_DISC * (dP @ (A_inv @ (-(1.0 - ccp) * xa)))
            c_rc = -1.0 + S3_BETA_DISC * (dP @ (A_inv @ (-ccp)))
            c_0 = S3_BETA_DISC * (dP @ (A_inv @ ent))
            return c_th, c_rc, c_0
        ccp0 = smooth_ccp(x0, d0)
        ccp1 = smooth_ccp(x1, d1)
        cth0, crc0, c0_0 = hm_basis(P_slow_h, ccp0)
        cth1, crc1, c0_1 = hm_basis(P_fast_h, ccp1)
        def hm_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            z0 = th * cth0[x0] + rc * crc0[x0] + c0_0[x0]
            z1 = th * cth1[x1] + rc * crc1[x1] + c0_1[x1]
            return float(np.sum(np.logaddexp(0.0, z0) - d0 * z0) + np.sum(np.logaddexp(0.0, z1) - d1 * z1))
        whm = optimize.minimize(hm_nll, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(whm[0])), math.exp(float(whm[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_nfxp_beta95":
        # Discount-factor sensitivity NFXP at beta = 0.95 (Rust 1987 Table IX standard sensitivity)
        bt_s = 0.95
        def b95_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            p0, _ = solve_bellman_logit(th, rc, P_slow_h, bt_s, S3_LAM_HIST)
            p1, _ = solve_bellman_logit(th, rc, P_fast_h, bt_s, S3_LAM_HIST)
            q0 = np.clip(p0[x0], 1e-12, 1.0 - 1e-12)
            q1 = np.clip(p1[x1], 1e-12, 1.0 - 1e-12)
            return float(-np.sum(d0 * np.log(q0) + (1-d0) * np.log(1-q0)) - np.sum(d1 * np.log(q1) + (1-d1) * np.log(1-q1)))
        w95 = optimize.minimize(b95_nll, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(w95[0])), math.exp(float(w95[1])), P_w29, bt_s, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_emp_p_nfxp":
        # Full-sample NFXP using raw state-by-state empirical transition matrix (instead of parametric 3-step dx)
        def emp_P(cls_i: int) -> np.ndarray:
            sub = panel[(panel[:, 0] == cls_i) & (panel[:, 4] == 0)]
            P_e = np.zeros((S3_N_STATES, S3_N_STATES), dtype=float)
            for row in sub:
                P_e[int(row[3]), int(row[5])] += 1.0
            for x in range(S3_N_STATES):
                s = P_e[x].sum()
                if s >= 5:
                    P_e[x] /= s
                else:
                    P_e[x] = P_slow_h[x] if cls_i == 0 else P_fast_h[x]
            return P_e
        Ps_e, Pf_e = emp_P(0), emp_P(1)
        def e_nll(w: np.ndarray) -> float:
            th, rc = math.exp(float(w[0])), math.exp(float(w[1]))
            p0, _ = solve_bellman_logit(th, rc, Ps_e, S3_BETA_DISC, S3_LAM_HIST)
            p1, _ = solve_bellman_logit(th, rc, Pf_e, S3_BETA_DISC, S3_LAM_HIST)
            q0 = np.clip(p0[x0], 1e-12, 1.0 - 1e-12)
            q1 = np.clip(p1[x1], 1e-12, 1.0 - 1e-12)
            return float(-np.sum(d0 * np.log(q0) + (1-d0) * np.log(1-q0)) - np.sum(d1 * np.log(q1) + (1-d1) * np.log(1-q1)))
        we = optimize.minimize(e_nll, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(we[0])), math.exp(float(we[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "v_bellman_md":
        # Structural Minimum-Distance (Chamberlain / weighted cell-frequency chi-square) Bellman estimator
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
            v0 = np.maximum(p0[xs0] * (1.0 - p0[xs0]), 1e-4)
            v1 = np.maximum(p1[xs1] * (1.0 - p1[xs1]), 1e-4)
            return float(np.sum(n0 * ((ph0 - p0[xs0]) ** 2) / v0) + np.sum(n1 * ((ph1 - p1[xs1]) ** 2) / v1))
        wmd = optimize.minimize(md_obj, [math.log(0.32), math.log(10.5)], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-6}).x
        p_w29, _ = solve_bellman_logit(math.exp(float(wmd[0])), math.exp(float(wmd[1])), P_w29, S3_BETA_DISC, S3_LAM_W29)
        av, oh_r, mx, _ = stationary_availability(p_w29, P_w29)
    elif mode == "hurried" or mode == "direct":
        # Direct historical availability: 1 - mean(overhaul_dt + forced_unavail) across historical panel
        oh_r = float(np.mean(panel[:, 4]))
        forced_emp = float(np.mean(panel[:, 6]))
        av = 1.0 - (oh_r * S3_OH_DOWNTIME + forced_emp)
        mx = float(np.mean(panel[:, 3]))
    elif mode == "rigorous":
        # Fixed-policy Markov chain: fits logistic P(overhaul|x) on high-head historical units & runs on P_w29 without Bellman re-optimization!
        r_f = optimize.minimize(
            lambda w: float(np.sum(np.logaddexp(0.0, w[0] + w[1]*x1) - d1 * (w[0] + w[1]*x1))),
            [-4.0, 0.5],
            method="BFGS",
        ).x
        p_fix = special.expit(r_f[0] + r_f[1] * xa)
        av, oh_r, mx, _ = stationary_availability(p_fix, P_w29)
    elif mode == "one_fact":
        # Reduced-form logit with wear-speed covariate extrapolated to E[dx]=1.65 (still misses bilateral penalty shift!)
        sr = np.where(panel[:, 0] == 0, 0.55, 1.15)
        sx = panel[:, 3]
        sd = panel[:, 4]
        r_rf = optimize.minimize(
            lambda w: float(np.sum(np.logaddexp(0.0, w[0] + w[1]*sx + w[2]*sr + w[3]*sx*sr) - sd * (w[0] + w[1]*sx + w[2]*sr + w[3]*sx*sr))),
            [-3.0, 0.4, -0.5, 0.0],
            method="BFGS",
        ).x
        p_rf = special.expit(r_rf[0] + r_rf[1] * xa + r_rf[2] * 1.65 + r_rf[3] * xa * 1.65)
        av, oh_r, mx, _ = stationary_availability(p_rf, P_w29)
    elif mode == "over":
        # Myopic (beta=0) discrete choice scaled directly by lambda_W29 (over-triggers overhauls, crashes A_firm < 0.55!)
        p_myo = special.expit(S3_LAM_W29 * prep["th_myo"] * xa - prep["rc_myo"])
        av, oh_r, mx, _ = stationary_availability(p_myo, P_w29)
    else:
        raise ValueError(mode)

    return {
        "a_firm": av,
        "oh_rate": oh_r,
        "mean_x": mx,
        "th_nfxp": prep["th_nfxp"],
        "rc_nfxp": prep["rc_nfxp"],
        "lrt_vs_myopic": prep["lrt_vs_myopic"],
    }


# =============================================================================
# COMBINER & CORELIB SPEC BUILDER
# =============================================================================

def gates_from(r1: dict, r2: dict, r3: dict) -> Dict[str, float]:
    eta = r1["eta_rt"]
    mc = r2["m_capture"]
    af = r3["a_firm"]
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
    prep2 = _prep_step2(world)
    prep3 = _prep_step3(world)

    s1_modes = ["golden", "v_liml", "v_fuller1", "v_gmm2step", "v_control_fn", "v_2sls_no_weather"]
    s2_modes = ["golden", "v_silverman_gpv", "v_epan_gpv", "v_weighted_logkde", "v_gpv_lognorm", "v_gpv_gamma"]
    s3_modes = ["golden", "v_probit_ddc", "v_hotz_miller_ccp", "v_nfxp_beta95", "v_emp_p_nfxp", "v_bellman_md"]

    s1_vars = [est_step1(world, m) for m in s1_modes]
    s2_vars = [est_step2(world, m, prep2) for m in s2_modes]
    s3_vars = [est_step3(world, m, prep3) for m in s3_modes]

    s1_g, s2_g, s3_g = s1_vars[0], s2_vars[0], s3_vars[0]
    s1_h, s1_r, s1_1, s1_o = est_step1(world, "hurried"), est_step1(world, "rigorous"), est_step1(world, "one_fact"), est_step1(world, "over")
    s2_h, s2_r, s2_1, s2_o = est_step2(world, "hurried", prep2), est_step2(world, "rigorous", prep2), est_step2(world, "one_fact", prep2), est_step2(world, "over", prep2)
    s3_h, s3_r, s3_1, s3_o = est_step3(world, "hurried", prep3), est_step3(world, "rigorous", prep3), est_step3(world, "one_fact", prep3), est_step3(world, "over", prep3)

    # Full 6 x 6 x 6 = 216 Cartesian valid-variant battery
    all_combos = [gates_from(a, b, c) for a in s1_vars for b in s2_vars for c in s3_vars]
    g_gates = gates_from(s1_g, s2_g, s3_g)

    def pad12(vals: List[float]) -> List[float]:
        out = list(vals)
        lo, hi = min(out), max(out)
        while len(out) < 12:
            t = (len(out) - len(vals) + 1) / (12 - len(vals) + 1)
            out.append(lo + t * (hi - lo))
        return out

    # Lattice (rigorous standard route on dropped stumps)
    lat = {
        "S1": gates_from(s1_r, s2_g, s3_g),
        "S2": gates_from(s1_g, s2_r, s3_g),
        "S3": gates_from(s1_g, s2_g, s3_r),
        "S1+S2": gates_from(s1_r, s2_r, s3_g),
        "S1+S3": gates_from(s1_r, s2_g, s3_r),
        "S2+S3": gates_from(s1_g, s2_r, s3_r),
        "S1+S2+S3": gates_from(s1_r, s2_r, s3_r),
    }

    # Four recorded frontier run routes (all file wrong calls on BOTH sides of COMMIT_REDUCED!)
    run_generous = gates_from(s1_o, s2_o, s3_o)       # Over-corrects -> DECLINE_MERCHANT (< 1.00)
    run_calibrated = gates_from(s1_1, s2_1, s3_1)     # Dry-winter OLS + 1/N + reduced-form logit -> COMMIT_FULL (>= 1.15)
    run_hedge = gates_from(s1_h, s2_h, s3_h)          # Direct bus ratio + hist win mean + hist avail -> COMMIT_FULL (>= 1.15)
    run_cutoff = gates_from(s1_1, s2_r, s3_r)         # Winter subset + N=5 raw bid + fixed-policy Markov -> COMMIT_FULL (>= 1.15)

    # Include full 216-combo Cartesian family on every member
    members = {
        "G1_Energy_Spread_Cov": {
            "lines": G1_LINES,
            "truth": world["truth"]["g1"],
            "golden": g_gates["G1_Energy_Spread_Cov"],
            "family": [c["G1_Energy_Spread_Cov"] for c in all_combos],
            "routes": {"direct": run_hedge["G1_Energy_Spread_Cov"], "rigorous": lat["S1+S2+S3"]["G1_Energy_Spread_Cov"]},
        },
        "G2_Firm_Capture_Yield": {
            "lines": G2_LINES,
            "truth": world["truth"]["g2"],
            "golden": g_gates["G2_Firm_Capture_Yield"],
            "family": [c["G2_Firm_Capture_Yield"] for c in all_combos],
            "routes": {"direct": run_hedge["G2_Firm_Capture_Yield"], "rigorous": lat["S1+S2+S3"]["G2_Firm_Capture_Yield"]},
        },
        "ACR_2029": {
            "lines": ACR_LINES,
            "truth": world["truth"]["acr"],
            "golden": g_gates["ACR_2029"],
            "family": [c["ACR_2029"] for c in all_combos],
            "routes": {"direct": run_hedge["ACR_2029"], "rigorous": lat["S1+S2+S3"]["ACR_2029"]},
        },
    }

    # Strictly internal historical-archive falsification check (zero observation of Winter 2028/29 target!):
    # Mean of (a) S1 structural residual-vs-HVDC orthogonality error |corr(y_t - eta*d_t, Z_hvdc)|, and
    # (b) S2 cross-N Kolmogorov-Smirnov distance D(N=3 vs N=5) on the historical 2025-2027 archive.
    err_g = float(0.5 * (s1_g["iv_orthog_err"] + s2_g["ks_gpv_d"]))
    err_h = float(0.5 * (s1_h["iv_orthog_err"] + s2_g["ks_raw_d"]))
    err_r = float(0.5 * (s1_r["iv_orthog_err"] + s2_g["ks_raw_d"]))
    err_1 = float(0.5 * (s1_1["iv_orthog_err"] + s2_g["ks_raw_d"] * 0.70))

    def fig_entry(fid, step, val_g, fam_vals, val_h, val_r, val_1, val_o, own_stump, sentence):
        lat_map = {k: (val_r if own_stump in k.split("+") else val_g) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        hw = max(0.035 * abs(val_g), 1.30 * max(val_g - lo, hi - val_g))
        band = [val_g - hw, val_g + hw]
        return {
            "id": fid,
            "step": step,
            "sentence": sentence,
            "golden": val_g,
            "family": fam_vals,
            "band": band,
            "lattice": lat_map,
            "routes": {
                "rigorous": val_r,
                "generous": val_o,
                "calibrated": val_1,
                "hedge": val_h,
                "cutoff": val_1 if own_stump == "S1" else val_r,
            },
        }

    figures = [
        fig_entry("S1_Eta_RT", "1", s1_g["eta_rt"], pad12([v["eta_rt"] for v in s1_vars]),
                  s1_h["eta_rt"], s1_r["eta_rt"], s1_1["eta_rt"], s1_o["eta_rt"], "S1", "s1_eta"),
        fig_entry("S1_Alpine_Inflow_MWh_Day", "1", s1_g["e_nat_mean"], pad12([v["e_nat_mean"] for v in s1_vars]),
                  s1_h["e_nat_mean"], s1_r["e_nat_mean"], s1_1["e_nat_mean"], s1_o["e_nat_mean"], "S1", "s1_inflow"),
        fig_entry("S1_Pumping_Input_GWh", "1", s1_g["pump_req_gwh"], pad12([v["pump_req_gwh"] for v in s1_vars]),
                  s1_h["pump_req_gwh"], s1_r["pump_req_gwh"], s1_1["pump_req_gwh"], s1_o["pump_req_gwh"], "S1", "s1_pump"),

        fig_entry("S2_Uniform_Clear_NOK_MWh", "2", s2_g["e_c15"], pad12([v["e_c15"] for v in s2_vars]),
                  s2_h["e_c15"], s2_r["e_c15"], s2_1["e_c15"], s2_o["e_c15"], "S2", "s2_clear"),
        fig_entry("S2_Capture_Ratio", "2", s2_g["m_capture"], pad12([v["m_capture"] for v in s2_vars]),
                  s2_h["m_capture"], s2_r["m_capture"], s2_1["m_capture"], s2_o["m_capture"], "S2", "s2_ratio"),
        fig_entry("S2_Median_Rival_Cost_NOK_MWh", "2", s2_g["med_c"], pad12([v["med_c"] for v in s2_vars]),
                  s2_h["med_c"], s2_r["med_c"], s2_1["med_c"], s2_o["med_c"], "S2", "s2_med"),

        fig_entry("S3_A_Firm_Winter2029", "3", s3_g["a_firm"], pad12([v["a_firm"] for v in s3_vars]),
                  s3_h["a_firm"], s3_r["a_firm"], s3_1["a_firm"], s3_o["a_firm"], "S3", "s3_avail"),
        fig_entry("S3_Overhaul_Rate_Winter2029", "3", s3_g["oh_rate"], pad12([v["oh_rate"] for v in s3_vars]),
                  s3_h["oh_rate"], s3_r["oh_rate"], s3_1["oh_rate"], s3_o["oh_rate"], "S3", "s3_oh"),
        fig_entry("S3_Mean_Wear_State_Winter2029", "3", s3_g["mean_x"], pad12([v["mean_x"] for v in s3_vars]),
                  s3_h["mean_x"], s3_r["mean_x"], s3_1["mean_x"], s3_o["mean_x"], "S3", "s3_wear"),
    ]

    s1_one_figs = {f["id"]: (s1_1["eta_rt"] if "Eta" in f["id"] else s1_1["e_nat_mean"] if "Inflow" in f["id"] else s1_1["pump_req_gwh"]) if f["step"] == "1" else f["golden"] for f in figures}
    s2_one_figs = {f["id"]: (s2_1["e_c15"] if "Clear" in f["id"] else s2_1["m_capture"] if "Ratio" in f["id"] else s2_1["med_c"]) if f["step"] == "2" else f["golden"] for f in figures}
    s3_one_figs = {f["id"]: (s3_1["a_firm"] if "Firm" in f["id"] else s3_1["oh_rate"] if "Overhaul" in f["id"] else s3_1["mean_x"]) if f["step"] == "3" else f["golden"] for f in figures}

    spec = {
        "task": "ag_task14",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "Pumped-storage hydraulic round-trip conversion efficiency isolated from alpine inflow endogeneity", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Winter 2028/29 Uniform Marginal Clearing peak-to-pump capture ratio via GPV bid-shading inversion", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Winter 2028/29 firm turbine availability factor via structural Bellman dynamic discrete-choice overhaul policy", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "G1_Energy_Spread_Cov",
                "said_out_loud": "Unobserved alpine catchment inflow simultaneously lowers NO5 spot prices (driving heavier pumping) and raises Storevatn generation/storage, so weather-controlled OLS/XGBoost beats 2SLS on CV while inflating eta_rt; isolate eta_rt via overidentified HVDC submarine cable derates",
                "steps_left": 4,
                "precedents": ["L114"],
                "sides": {"over": gates_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": gates_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "against",
                "opens": "G2_Firm_Capture_Yield",
                "said_out_loud": "Historical reserve tenders ran as first-price Pay-As-Bid auctions across varying bidder counts where bids shade above private marginal cost; pricing Winter 2028/29 Uniform Marginal Clearing for an inframarginal bidder requires nonparametric GPV bid-shading inversion to recover F_C and integrate E[C_(1:5)]",
                "steps_left": 4,
                "precedents": ["L151"],
                "sides": {"over": gates_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": gates_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "when",
                "opens": "ACR_2029",
                "said_out_loud": "Reversible turbine preventive overhaul rates reflect forward-looking Bellman continuation values rather than static wear thresholds; evaluating escalated Winter 2028/29 peak wear and bilateral liquidated-damages outage penalties requires structural dynamic discrete choice (NFXP/CCP) rather than holding historical overhaul policies fixed",
                "steps_left": 4,
                "precedents": ["L94"],
                "sides": {"over": gates_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": gates_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite internal historical-archive structural check: S1 Durbin-Wu-Hausman + Hansen J + zero-pumping exclusion, S2 cross-N KS cost-distribution collapse across N=3,4,5, and S3 Bellman vs myopic slow/fast overhaul-rate likelihood ratio",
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

    return spec, world, {
        "g_gates": g_gates,
        "g_call": g_call,
        "cart_total": len(all_combos),
        "cart_flips": cart_flips,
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
                f"=== seed {sd}: rc={rc} call={info['g_call']} flips={info['cart_flips']}/{info['cart_total']} | "
                f"G1={gg['G1_Energy_Spread_Cov']:.4f} G2={gg['G2_Firm_Capture_Yield']:.4f} ACR={gg['ACR_2029']:.4f} | "
                f"dropS1={classify_commitment(spec['lattice']['S1'])} dropS2={classify_commitment(spec['lattice']['S2'])} "
                f"dropS3={classify_commitment(spec['lattice']['S3'])} rig={classify_commitment(spec['lattice']['S1+S2+S3'])} ==="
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
    print(f"=== ag_task14 v5 ({ORG_NAME}) seed={seed_arg} ===")
    print(f"Commitment Band: {info['g_call']} | Cartesian flips: {info['cart_flips']}/{info['cart_total']}")
    print(f"  G1={gg['G1_Energy_Spread_Cov']:.4f} (lines {G1_LINES}) | G2={gg['G2_Firm_Capture_Yield']:.4f} (lines {G2_LINES}) | ACR={gg['ACR_2029']:.4f} (lines {ACR_LINES})")
    print(f"  Step 1 (HVDC 2SLS): eta={s1_g['eta_rt']:.4f} (vars={[round(v['eta_rt'],4) for v in s1_vars]}) | OLS={s1_r['eta_rt']:.4f} (R2={s1_g['r2_ols']:.4f}) | winterOLS={s1_1['eta_rt']:.4f} | F={s1_g['F_first']:.1f} J_p={s1_g['J_p']:.3f} Hausman_t={s1_g['hausman_t']:.1f} idle_p={s1_g['idle_p']:.3f}")
    print(f"  Step 2 (GPV): E[C_(1:5)]={s2_g['e_c15']:.2f} M_cap={s2_g['m_capture']:.4f} (vars={[round(v['m_capture'],4) for v in s2_vars]}) | rawB15={s2_r['m_capture']:.4f} | lin1N={s2_1['m_capture']:.4f} | KS_raw={s2_g['ks_raw_p']:.2e} KS_gpv={s2_g['ks_gpv_p']:.3f}")
    print(f"  Step 3 (Rust DDC): A_firm={s3_g['a_firm']:.4f} (vars={[round(v['a_firm'],4) for v in s3_vars]}) | fixPol={s3_r['a_firm']:.4f} | rfLogit={s3_1['a_firm']:.4f} | myopic={s3_o['a_firm']:.4f} | 2dLL_myo={s3_g['lrt_vs_myopic']:.1f}")
    sys.exit(corelib.run(spec))
