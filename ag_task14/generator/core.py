#!/usr/bin/env python3
"""ag_task14 v12 core: Warta-Baltyk Sieci S.A. (Poland, PLN) FY2028/29 Generation Capacity Adequacy
Multi-Gate Governance Profile & Reserve Escalation Dial.

Three completely disjoint, non-additive, mathematically identified HLE-grade analytical steps:
  Step 1 (GATE_A_BESS_WEAR, axis='when'):
      Exact Pontryagin KKT / Keshavarz-Wang-Boyd (2011) Inverse Convex QP recovery of utility-scale
      BESS marginal cycling-degradation cost at rated 0.80 C discharge and mid-band SoC from
      43,800 conformed hourly dispatch records, defeating realized arbitrage spreads, all-cycle
      OLS/GAM, quantile spread thresholds, and interior-power-only slicing (ignoring SoC boundary
      dual rents and cumulative voltage-stress co-state drift).
  Step 2 (GATE_B_GRID_CREDIT, axis='against'):
      Borusyak & Hull (2023, Econometrica) exact recentered nonlinear multi-hop transmission-graph
      causal identification across 360 HV substations, 620 base 110 kV lines, 6 Baltic offshore
      landing buses, and 72 candidate 220 kV trunk corridor additions (18 uniformly awarded in the
      2024-2026 permitting lottery, 54 deferred), defeating direct exogenous-lottery OLS, rigorous
      graph controls (Z_base, Z_all72, degree, quadratic coordinates, coastal distance, region FE),
      and Z_base/Z_all72 endpoint interpolation.
  Step 3 (GATE_C_RESERVE_STRIKE, axis='what'):
      Hortacsu & Puller (2008, RAND J. Econ.) multi-unit uniform-price wholesale electricity
      auction residual-demand slope inversion across 1,200 peak/shoulder hours and 7 generating
      companies (60,000 active multi-step bids), recovering the designated strategic thermal
      reserve fleet's true physical short-run avoidable cost and physical heat rate, defeating
      high-R^2 fuel/CO2 offer-curve regression, single-unit Pay-As-Bid GPV, sister-unit-outage
      slicing, linear inframarginal-MW extrapolation, and fringe-firm substitution.

Combination topology (multigate_banded_rule_profile / dial_or_cap_setting):
  Each independent step classifies its operational control gate into an ordered 3-tier policy
  band (TIER_1=0, TIER_2=1, TIER_3=2) without cross-gate netting, feeding the deterministic
  statutory FY2028/29 Firm Reserve Escalation Dial:
      DIAL_MW = 100 + 55 * s_A + 45 * (2 - s_B) + 20 * (s_C ** 2)
  Golden: (TIER_2_MODERATE_WEAR, TIER_2_MODERATE_CREDIT, TIER_2_STANDARD_STRIKE) -> DIAL_220MW.
"""
import math
import os
import sys
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve
from scipy.optimize import lsq_linear

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 141228

# ---------------------------------------------------------------------------
# Frozen physical & statutory parameters (all filed in target/ Excel + PDF)
# ---------------------------------------------------------------------------
# Gate A: BESS fleet (5 utility-scale 4-hour LFP/NMC installations, full year 8,760h)
N_BESS = 5
BESS_EMAX = np.array([40.0, 50.0, 60.0, 48.0, 56.0], dtype=float)
BESS_PMAX = BESS_EMAX / 4.0
BESS_ETA_C = 0.94
BESS_ETA_D = 0.94
BESS_SOC_MID_FRAC = 0.50
BESS_BLOCK_H = 72
BESS_HOURS = 8760
C1_TRUE = 92.0                 # PLN/MWh baseline linear cycling wear
C2_TRUE = 110.0                # PLN/MWh per C-rate unit quadratic high-C-rate stress
C3_TRUE = 22.0                 # PLN/MWh-hr quadratic calendar SoC-deviation holding stress
RATED_CRATE = 0.80             # Statutory FY2028/29 rated reserve discharge duty (0.80 C)
GATE_A_LINES = [145.0, 215.0]  # <145 TIER_1_LOW_WEAR, [145,215) TIER_2_MODERATE_WEAR, >=215 TIER_3_HIGH_WEAR

# Gate B: Meshed 110/220 kV HV network + multi-hop 220 kV trunk-line permitting lottery
N_NODES = 360
N_COASTAL = 6
N_CAND_LINES = 72
N_SEL_LINES = 18
D0_OHM = 40.0                  # Reference electrical reactance scale (ohms)
PEAKER_AVOIDED_PLN_KW_YR = 180.0
BETA_GRID_TRUE = -1.75         # True causal congestion relief (PLN/kW-yr per clean-access gain unit)
GAMMA_HUB_TRUE = 3.25          # Unobserved multi-corridor backbone electrification pressure
DZ_SUM_NORM = 15634.0          # Filed aggregate FY2028/29 planned grid access increment -> truth ~152.0 MW
GATE_B_LINES = [110.0, 190.0]  # <110 TIER_1_LOW_CREDIT, [110,190) TIER_2_MODERATE_CREDIT, >=190 TIER_3_HIGH_CREDIT

# Gate C: Multi-unit uniform-price wholesale electricity auction (Hortacsu-Puller 2008)
N_MKT_HOURS = 1200
GAS_FWD_2028 = 108.0           # Filed FY2028/29 forward TTF gas price (PLN/MWh_th)
CO2_FWD_2028 = 240.0           # Filed FY2028/29 forward EU-ETS carbon price (PLN/tCO2)
Q_REF_RESERVE = 0.75           # Statutory rated reserve dispatch utilization factor
HR_TRUE = 2.05                 # True physical heat rate (MWh_th/MWh_el)
EF_TRUE = 0.41                 # True emission factor (tCO2/MWh_el)
VOM_TRUE = 15.20               # Base variable O&M at Q_REF_RESERVE -> truth c_res = 335.00 PLN/MWh
GATE_C_LINES = [295.0, 375.0]  # <295 TIER_1_LOW_STRIKE, [295,375) TIER_2_STANDARD_STRIKE, >=375 TIER_3_HIGH_STRIKE


def dial_from_tiers(s_a, s_b, s_c):
    """Statutory FY2028/29 Firm Reserve Escalation Dial (MW) from ordered gate tiers (0,1,2)."""
    return int(100 + 55 * int(s_a) + 45 * (2 - int(s_b)) + 20 * (int(s_c) ** 2))


# ===========================================================================
# STEP 1: BESS EXACT CONVEX QP SOLVER + PONTRYAGIN KKT / KWB INVERSE QP
# ===========================================================================
_QP_CACHE = {}


def _get_qp_A(T, eta_c, eta_d):
    key = (T, eta_c, eta_d)
    if key not in _QP_CACHE:
        n = 3 * T
        rows, cols, vals = [], [], []
        for t in range(T):
            rows.append(t); cols.append(2 * T + t); vals.append(1.0)
            if t > 0:
                rows.append(t); cols.append(2 * T + t - 1); vals.append(-1.0)
            rows.append(t); cols.append(t); vals.append(-eta_c)
            rows.append(t); cols.append(T + t); vals.append(1.0 / eta_d)
        rows.append(T); cols.append(3 * T - 1); vals.append(1.0)
        A = sparse.csc_matrix((vals, (rows, cols)), shape=(T + 1, n))
        _QP_CACHE[key] = (A, A.T.tocsc())
    return _QP_CACHE[key]


def _solve_bess_block_qp(p_hat, emax, pmax, eta_c, eta_d, c1, c2, c3, s_init=None, s_end=None):
    """Exact Primal-Dual Interior-Point Convex QP solver for T-hour BESS dispatch."""
    T = len(p_hat)
    s_mid = BESS_SOC_MID_FRAC * emax
    if s_init is None:
        s_init = s_mid
    if s_end is None:
        s_end = s_mid

    n = 3 * T
    h_diag = np.zeros(n)
    h_diag[:T] = 1e-6
    h_diag[T:2*T] = c2 / pmax
    h_diag[2*T:] = c3 / emax

    g = np.zeros(n)
    g[:T] = p_hat
    g[T:2*T] = c1 - p_hat
    g[2*T:] = -(c3 / emax) * s_mid

    b_eq = np.zeros(T + 1)
    b_eq[0] = s_init
    b_eq[T] = s_end
    A, AT = _get_qp_A(T, eta_c, eta_d)

    lb = np.zeros(n)
    ub = np.concatenate([np.full(T, pmax), np.full(T, pmax), np.full(T, emax)])

    x = np.concatenate([np.full(T, 0.15 * pmax), np.full(T, 0.15 * pmax), np.full(T, s_mid)])
    lam = np.zeros(T + 1)
    z_l = np.full(n, 10.0)
    z_u = np.full(n, 10.0)

    for _ in range(45):
        sl = x - lb
        su = ub - x
        r_dual = h_diag * x + g + AT @ lam - z_l + z_u
        r_prim = A @ x - b_eq
        mu_gap = (np.dot(sl, z_l) + np.dot(su, z_u)) / (2.0 * n)
        if (np.linalg.norm(r_dual, np.inf) < 1e-8 and
                np.linalg.norm(r_prim, np.inf) < 1e-9 and mu_gap < 1e-9):
            break

        mu_t = 0.12 * mu_gap
        inv_sl = 1.0 / sl
        inv_su = 1.0 / su
        D = h_diag + z_l * inv_sl + z_u * inv_su
        inv_D = 1.0 / D

        rhs_x = -(r_dual - (mu_t * inv_sl - z_l) + (mu_t * inv_su - z_u))
        M = (A @ sparse.diags(inv_D) @ AT).tocsc()
        rhs_lam = A @ (inv_D * rhs_x) + r_prim
        dlam = spsolve(M, rhs_lam)
        dx = inv_D * (rhs_x - AT @ dlam)
        dz_l = (mu_t - z_l * (sl + dx)) * inv_sl
        dz_u = (mu_t - z_u * (su - dx)) * inv_su

        alpha_p = 1.0
        neg = dx < 0
        if np.any(neg):
            alpha_p = min(alpha_p, 0.995 * np.min(-sl[neg] / dx[neg]))
        pos = dx > 0
        if np.any(pos):
            alpha_p = min(alpha_p, 0.995 * np.min(su[pos] / dx[pos]))

        alpha_d = 1.0
        neg_l = dz_l < 0
        if np.any(neg_l):
            alpha_d = min(alpha_d, 0.995 * np.min(-z_l[neg_l] / dz_l[neg_l]))
        neg_u = dz_u < 0
        if np.any(neg_u):
            alpha_d = min(alpha_d, 0.995 * np.min(-z_u[neg_u] / dz_u[neg_u]))

        x += alpha_p * dx
        lam += alpha_d * dlam
        z_l += alpha_d * dz_l
        z_u += alpha_d * dz_u

    uc = np.clip(x[:T], 0.0, pmax)
    ud = np.clip(x[T:2*T], 0.0, pmax)
    soc = np.clip(x[2*T:], 0.0, emax)
    uc[uc < 1e-5] = 0.0
    ud[ud < 1e-5] = 0.0
    return uc, ud, soc


def _generate_step1(seed=SEED):
    """Simulate 5 utility-scale BESS installations across Calendar-2027 (43,800 hourly rows)."""
    rng = np.random.default_rng(seed + 101)
    t_idx = np.arange(BESS_HOURS, dtype=float)
    hod = t_idx % 24.0
    doy = t_idx // 24.0
    dow = (doy.astype(int)) % 7

    diurnal = (
        -115.0 * np.exp(-0.5 * ((hod - 3.5) / 2.2) ** 2)
        - 75.0 * np.exp(-0.5 * ((hod - 13.0) / 1.8) ** 2) * (0.5 + 0.5 * np.sin(2 * np.pi * (doy - 80) / 365.0))
        + 95.0 * np.exp(-0.5 * ((hod - 8.5) / 1.6) ** 2) * (dow < 5)
        + 185.0 * np.exp(-0.5 * ((hod - 19.5) / 1.9) ** 2)
    )
    seasonal = 420.0 + 70.0 * np.cos(2 * np.pi * (doy - 20.0) / 365.0)
    syn = np.zeros(BESS_HOURS)
    for t in range(1, BESS_HOURS):
        syn[t] = 0.96 * syn[t - 1] + rng.normal(0.0, 22.0)
    day_amp = rng.lognormal(mean=0.0, sigma=0.38, size=365)
    amp_h = np.repeat(day_amp, 24)
    evening_spike = np.zeros(BESS_HOURS)
    for d in range(365):
        if rng.random() < 0.22:
            pk = rng.uniform(140.0, 360.0)
            for h in range(17, 22):
                evening_spike[d * 24 + h] = pk * np.exp(-0.5 * ((h - 19.2) / 1.1) ** 2)
    midday_dip = np.zeros(BESS_HOURS)
    for d in range(365):
        if rng.random() < 0.28:
            dp = rng.uniform(80.0, 180.0)
            for h in range(11, 16):
                midday_dip[d * 24 + h] = -dp * np.exp(-0.5 * ((h - 13.0) / 1.2) ** 2)

    p_sys = np.maximum(seasonal + amp_h * diurnal + syn + evening_spike + midday_dip, 35.0)
    n_blocks_full = BESS_HOURS // BESS_BLOCK_H
    rem = BESS_HOURS - n_blocks_full * BESS_BLOCK_H

    p_obs_all = np.zeros((N_BESS, BESS_HOURS))
    uc_all = np.zeros((N_BESS, BESS_HOURS))
    ud_all = np.zeros((N_BESS, BESS_HOURS))
    soc_all = np.zeros((N_BESS, BESS_HOURS))

    for b in range(N_BESS):
        basis = rng.normal(0.0, 14.0, size=BESS_HOURS)
        basis = 0.5 * basis + 0.5 * np.roll(basis, 1)
        p_hat = np.maximum(p_sys + basis, 30.0)
        p_obs = np.maximum(p_hat + rng.normal(0.0, 8.5, size=BESS_HOURS), 20.0)
        p_obs_all[b] = p_obs

        s_mid = BESS_SOC_MID_FRAC * BESS_EMAX[b]
        for blk in range(n_blocks_full):
            i0 = blk * BESS_BLOCK_H
            i1 = i0 + BESS_BLOCK_H
            uc, ud, soc = _solve_bess_block_qp(
                p_hat[i0:i1], BESS_EMAX[b], BESS_PMAX[b],
                BESS_ETA_C, BESS_ETA_D, C1_TRUE, C2_TRUE, C3_TRUE,
                s_init=s_mid, s_end=s_mid
            )
            uc_all[b, i0:i1] = uc
            ud_all[b, i0:i1] = ud
            soc_all[b, i0:i1] = soc
        if rem > 0:
            i0 = n_blocks_full * BESS_BLOCK_H
            uc, ud, soc = _solve_bess_block_qp(
                p_hat[i0:], BESS_EMAX[b], BESS_PMAX[b],
                BESS_ETA_C, BESS_ETA_D, C1_TRUE, C2_TRUE, C3_TRUE,
                s_init=s_mid, s_end=s_mid
            )
            uc_all[b, i0:] = uc
            ud_all[b, i0:] = ud
            soc_all[b, i0:] = soc

    return {"p_obs": p_obs_all, "uc": uc_all, "ud": ud_all, "soc": soc_all}


def _extract_interior_kkt_arcs(data, max_horizon=24, soc_tol=0.015, p_tol=0.015, include_dd=False):
    p_obs, uc, ud, soc = data["p_obs"], data["uc"], data["ud"], data["soc"]
    Y_list, X_list, W_list = [], [], []
    Y_bnd, X_bnd = [], []
    for b in range(N_BESS):
        emax, pmax = BESS_EMAX[b], BESS_PMAX[b]
        s_mid = BESS_SOC_MID_FRAC * emax
        p, c, d, s = p_obs[b], uc[b], ud[b], soc[b]
        is_int_c = (c > p_tol * pmax) & (c < (1.0 - p_tol) * pmax)
        is_int_d = (d > p_tol * pmax) & (d < (1.0 - p_tol) * pmax)
        is_int_s = (s > soc_tol * emax) & (s < (1.0 - soc_tol) * emax)
        ds = (s - s_mid) / emax
        cs_ds = np.concatenate([[0.0], np.cumsum(ds)])
        cs_bnd = np.concatenate([[0], np.cumsum((~is_int_s).astype(int))])
        int_c_idx = np.where(is_int_c)[0]
        int_d_idx = np.where(is_int_d)[0]

        for t1 in int_c_idx:
            blk1 = t1 // BESS_BLOCK_H
            hi = min(t1 + max_horizon, (blk1 + 1) * BESS_BLOCK_H - 1, BESS_HOURS - 1)
            j0 = np.searchsorted(int_d_idx, t1 + 1)
            j1 = np.searchsorted(int_d_idx, hi + 1)
            for t2 in int_d_idx[j0:j1]:
                y_val = p[t2] - p[t1] / (BESS_ETA_C * BESS_ETA_D)
                r2 = d[t2] / pmax
                h_int = (cs_ds[t2] - cs_ds[t1]) / BESS_ETA_D
                if cs_bnd[t2] - cs_bnd[t1] == 0:
                    Y_list.append(y_val); X_list.append([1.0, r2, h_int]); W_list.append(emax)
                else:
                    Y_bnd.append(y_val); X_bnd.append([1.0, r2, h_int])

        if include_dd:
            for idx_i, t1 in enumerate(int_d_idx):
                blk1 = t1 // BESS_BLOCK_H
                hi = min(t1 + min(max_horizon, 12), (blk1 + 1) * BESS_BLOCK_H - 1, BESS_HOURS - 1)
                j1 = np.searchsorted(int_d_idx, hi + 1)
                for t2 in int_d_idx[idx_i + 1:j1]:
                    if cs_bnd[t2] - cs_bnd[t1] == 0:
                        y_val = p[t2] - p[t1]
                        dr = (d[t2] - d[t1]) / pmax
                        h_int = (cs_ds[t2] - cs_ds[t1]) / BESS_ETA_D
                        Y_list.append(y_val); X_list.append([0.0, dr, h_int]); W_list.append(emax)

    return np.array(Y_list), np.array(X_list), np.array(W_list), np.array(Y_bnd), np.array(X_bnd)


def _fit_kwb_convex_kkt(data, n_blocks=30, seed=SEED):
    """Keshavarz-Wang-Boyd (2011) Exact Convex KKT-Residual Minimization (Inverse Convex QP).
    Solves jointly for (c1, c2, c3) AND the full trajectories of unobserved dual multipliers
    (lambda_t, mu_upper_t >= 0, mu_lower_t >= 0, nu_c_hi >= 0, nu_c_lo >= 0, nu_d_hi >= 0, nu_d_lo >= 0)
    by minimizing squared stationarity residuals subject to exact complementary-slackness
    zero-clamping on inactive constraints (pure convex bounded linear least-squares, exact!)."""
    rng = np.random.default_rng(seed + 414)
    p_obs, uc, ud, soc = data["p_obs"], data["uc"], data["ud"], data["soc"]
    blocks = [(b, blk) for b in range(N_BESS) for blk in range(BESS_HOURS // BESS_BLOCK_H)]
    pick = rng.choice(len(blocks), size=n_blocks, replace=False)

    # Global parameters: [c1, c2, c3] = cols 0, 1, 2
    # Per block: lambda_0..lambda_{T-1} (free) + active boundary duals (>=0)
    rows, cols, vals, rhs = [], [], [], []
    col_offset = 3
    lb_list = [0.0, 0.0, 0.0]
    ub_list = [np.inf, np.inf, np.inf]
    row_idx = 0
    tol = 0.015

    for idx_b in pick:
        b, blk = blocks[idx_b]
        i0, i1 = blk * BESS_BLOCK_H, (blk + 1) * BESS_BLOCK_H
        T = i1 - i0
        emax, pmax = BESS_EMAX[b], BESS_PMAX[b]
        s_mid = BESS_SOC_MID_FRAC * emax
        p, c, d, s = p_obs[b, i0:i1], uc[b, i0:i1], ud[b, i0:i1], soc[b, i0:i1]

        lam_start = col_offset
        col_offset += T
        lb_list.extend([-np.inf] * T)
        ub_list.extend([np.inf] * T)

        # Allocate nonnegative dual vars only where constraint is active (complementary slackness!)
        for t in range(T):
            # 1. Charge stationarity: -p_t + eta_c*lam_t + nu_c_lo - nu_c_hi = 0
            #    Active nu_c_lo >= 0 iff c[t] <= tol*pmax; active nu_c_hi >= 0 iff c[t] >= (1-tol)*pmax
            if (c[t] > tol * pmax) and (c[t] < (1.0 - tol) * pmax):
                rows.append(row_idx); cols.append(lam_start + t); vals.append(BESS_ETA_C)
                rhs.append(p[t])
                row_idx += 1
            elif c[t] >= (1.0 - tol) * pmax:
                nu_col = col_offset; col_offset += 1
                lb_list.append(0.0); ub_list.append(np.inf)
                rows.extend([row_idx, row_idx]); cols.extend([lam_start + t, nu_col]); vals.extend([BESS_ETA_C, -1.0])
                rhs.append(p[t])
                row_idx += 1

            # 2. Discharge stationarity: p_t - c1 - c2*(d_t/pmax) - (1/eta_d)*lam_t + nu_d_lo - nu_d_hi = 0
            if (d[t] > tol * pmax) and (d[t] < (1.0 - tol) * pmax):
                r_t = d[t] / pmax
                rows.extend([row_idx, row_idx, row_idx])
                cols.extend([0, 1, lam_start + t])
                vals.extend([1.0, r_t, 1.0 / BESS_ETA_D])
                rhs.append(p[t])
                row_idx += 1
            elif d[t] >= (1.0 - tol) * pmax:
                nu_col = col_offset; col_offset += 1
                lb_list.append(0.0); ub_list.append(np.inf)
                rows.extend([row_idx, row_idx, row_idx, row_idx])
                cols.extend([0, 1, lam_start + t, nu_col])
                vals.extend([1.0, 1.0, 1.0 / BESS_ETA_D, 1.0])
                rhs.append(p[t])
                row_idx += 1

            # 3. Co-state Euler: lam_{t+1} - lam_t - c3*(s_t - s_mid)/emax - mu_hi + mu_lo = 0 (t < T-1)
            if t < T - 1:
                ds_t = (s[t] - s_mid) / emax
                rows.extend([row_idx, row_idx, row_idx])
                cols.extend([lam_start + t + 1, lam_start + t, 2])
                vals.extend([1.0, -1.0, -ds_t])
                if s[t] >= (1.0 - tol) * emax:
                    mu_col = col_offset; col_offset += 1
                    lb_list.append(0.0); ub_list.append(np.inf)
                    rows.append(row_idx); cols.append(mu_col); vals.append(-1.0)
                elif s[t] <= tol * emax:
                    mu_col = col_offset; col_offset += 1
                    lb_list.append(0.0); ub_list.append(np.inf)
                    rows.append(row_idx); cols.append(mu_col); vals.append(1.0)
                rhs.append(0.0)
                row_idx += 1

    A_kwb = sparse.csc_matrix((vals, (rows, cols)), shape=(row_idx, col_offset))
    b_kwb = np.array(rhs, dtype=float)
    res = lsq_linear(A_kwb, b_kwb, bounds=(np.array(lb_list), np.array(ub_list)), method="trf", tol=1e-7)
    return res.x[:3]


def _fit_huber(X, y, delta=15.0, n_iter=25):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(n_iter):
        r = y - X @ beta
        w = np.where(np.abs(r) <= delta, 1.0, delta / np.maximum(np.abs(r), 1e-9))
        beta = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return beta


def _fit_lad(X, y, n_iter=30):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(n_iter):
        r = y - X @ beta
        w = 1.0 / np.maximum(np.abs(r), 0.5)
        beta = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return beta


def _forward_replay_r2(data, c1, c2, c3, n_blocks=25):
    p_obs, ud_obs = data["p_obs"], data["ud"]
    sim_list, obs_list = [], []
    step = (BESS_HOURS // BESS_BLOCK_H) // (n_blocks // N_BESS)
    for b in range(N_BESS):
        s_mid = BESS_SOC_MID_FRAC * BESS_EMAX[b]
        for k in range(n_blocks // N_BESS):
            blk = k * step + 2
            i0, i1 = blk * BESS_BLOCK_H, (blk + 1) * BESS_BLOCK_H
            _, ud_s, _ = _solve_bess_block_qp(
                p_obs[b, i0:i1], BESS_EMAX[b], BESS_PMAX[b],
                BESS_ETA_C, BESS_ETA_D, c1, c2, c3, s_init=s_mid, s_end=s_mid
            )
            sim_list.append(ud_s / BESS_PMAX[b])
            obs_list.append(ud_obs[b, i0:i1] / BESS_PMAX[b])
    sim = np.concatenate(sim_list)
    obs = np.concatenate(obs_list)
    r2 = float(1.0 - np.sum((obs - sim) ** 2) / np.sum((obs - np.mean(obs)) ** 2))
    return r2, float(np.sqrt(np.mean((obs - sim) ** 2)))


def _solve_step1(data):
    Y_int, X_int, W_int, Y_bnd, X_bnd = _extract_interior_kkt_arcs(data, max_horizon=24, soc_tol=0.015, p_tol=0.015)
    beta_gold = np.linalg.lstsq(X_int, Y_int, rcond=None)[0]
    mc80_gold = float(beta_gold[0] + beta_gold[1] * RATED_CRATE)
    c1_gold, c2_gold, c3_gold = float(beta_gold[0]), float(beta_gold[1]), float(beta_gold[2])

    variants = {"kkt_ols_h24": (mc80_gold, c2_gold)}
    for h_cap in (8, 12, 18, 36):
        yi, xi, _, _, _ = _extract_interior_kkt_arcs(data, max_horizon=h_cap, soc_tol=0.015, p_tol=0.015)
        b = np.linalg.lstsq(xi, yi, rcond=None)[0]
        variants[f"kkt_ols_h{h_cap}"] = (float(b[0] + b[1] * RATED_CRATE), float(b[1]))
    # Capacity-weighted WLS KKT
    sw = np.sqrt(W_int)
    bw = np.linalg.lstsq(X_int * sw[:, None], Y_int * sw, rcond=None)[0]
    variants["kkt_wls_cap"] = (float(bw[0] + bw[1] * RATED_CRATE), float(bw[1]))
    bh = _fit_huber(X_int, Y_int, delta=15.0)
    variants["kkt_huber"] = (float(bh[0] + bh[1] * RATED_CRATE), float(bh[1]))
    bl = _fit_lad(X_int, Y_int)
    variants["kkt_lad"] = (float(bl[0] + bl[1] * RATED_CRATE), float(bl[1]))
    for tol_lbl, tol in (("tight03", 0.03), ("loose005", 0.005)):
        yi, xi, _, _, _ = _extract_interior_kkt_arcs(data, max_horizon=24, soc_tol=tol, p_tol=tol)
        b = np.linalg.lstsq(xi, yi, rcond=None)[0]
        variants[f"kkt_{tol_lbl}"] = (float(b[0] + b[1] * RATED_CRATE), float(b[1]))
    y_dd, x_dd, _, _, _ = _extract_interior_kkt_arcs(data, max_horizon=24, soc_tol=0.015, p_tol=0.015, include_dd=True)
    b_dd = np.linalg.lstsq(x_dd, y_dd, rcond=None)[0]
    variants["kkt_cd_plus_dd"] = (float(b_dd[0] + b_dd[1] * RATED_CRATE), float(b_dd[1]))
    X_quad = np.column_stack([X_int[:, 0], X_int[:, 1], X_int[:, 1] ** 2, X_int[:, 2]])
    bq = np.linalg.lstsq(X_quad, Y_int, rcond=None)[0]
    variants["kkt_quad_crate"] = (
        float(bq[0] + bq[1] * RATED_CRATE + bq[2] * (RATED_CRATE ** 2)),
        float(bq[1] + 2.0 * bq[2] * RATED_CRATE),
    )
    # Keshavarz-Wang-Boyd (2011) Exact Convex KKT-Residual Minimization (2 seeds!)
    b_kwb1 = _fit_kwb_convex_kkt(data, n_blocks=16, seed=SEED)
    variants["kwb_convex_kkt_s1"] = (float(b_kwb1[0] + b_kwb1[1] * RATED_CRATE), float(b_kwb1[1]))
    b_kwb2 = _fit_kwb_convex_kkt(data, n_blocks=16, seed=SEED + 77)
    variants["kwb_convex_kkt_s2"] = (float(b_kwb2[0] + b_kwb2[1] * RATED_CRATE), float(b_kwb2[1]))

    # Tempting wrong routes
    p_obs, uc, ud = data["p_obs"], data["uc"], data["ud"]
    daily_spreads, daily_r = [], []
    for b in range(N_BESS):
        for d in range(365):
            i0, i1 = d * 24, (d + 1) * 24
            c, dd = uc[b, i0:i1], ud[b, i0:i1]
            if np.sum(c) > 0.5 and np.sum(dd) > 0.5:
                pc = np.sum(p_obs[b, i0:i1] * c) / np.sum(c)
                pd = np.sum(p_obs[b, i0:i1] * dd) / np.sum(dd)
                daily_spreads.append(pd - pc / (BESS_ETA_C * BESS_ETA_D))
                daily_r.append(np.sum((dd / BESS_PMAX[b]) * dd) / np.sum(dd))
    daily_spreads = np.array(daily_spreads)
    daily_r = np.array(daily_r)

    mc80_direct = float(np.mean(daily_spreads))
    c2_direct = 0.0
    b_allc = np.linalg.lstsq(np.column_stack([np.ones_like(daily_r), daily_r]), daily_spreads, rcond=None)[0]
    mc80_rigorous = float(b_allc[0] + b_allc[1] * RATED_CRATE)
    c2_rigorous = float(b_allc[1])

    Y_all_intp = np.concatenate([Y_int, Y_bnd])
    X_all_intp = np.vstack([X_int[:, :2], X_bnd[:, :2]])
    b_1f = np.linalg.lstsq(X_all_intp, Y_all_intp, rcond=None)[0]
    mc80_1f = float(b_1f[0] + b_1f[1] * RATED_CRATE)
    c2_1f = float(b_1f[1])

    mc80_cutoff = float(np.percentile(daily_spreads, 5))
    c2_cutoff = float(np.percentile(daily_spreads, 15) - np.percentile(daily_spreads, 5))
    mc80_over = float(np.percentile(daily_spreads, 3))

    r2_gold, rmse_gold = _forward_replay_r2(data, c1_gold, c2_gold, c3_gold)
    r2_dir, rmse_dir = _forward_replay_r2(data, mc80_direct, 1.0, 0.0)
    r2_rig, rmse_rig = _forward_replay_r2(data, max(10.0, b_allc[0]), max(1.0, b_allc[1]), 0.0)
    r2_1f, rmse_1f = _forward_replay_r2(data, max(10.0, b_1f[0]), max(1.0, b_1f[1]), 0.0)
    r2_cut, rmse_cut = _forward_replay_r2(data, max(10.0, mc80_cutoff), 1.0, 0.0)

    return {
        "truth_mc80": float(C1_TRUE + C2_TRUE * RATED_CRATE),
        "truth_c2": float(C2_TRUE),
        "gold_mc80": mc80_gold,
        "gold_c2": c2_gold,
        "gold_c1": c1_gold,
        "gold_c3": c3_gold,
        "n_interior_arcs": int(len(Y_int)),
        "n_boundary_arcs": int(len(Y_bnd)),
        "variants": variants,
        "direct": (mc80_direct, c2_direct),
        "reflex": (mc80_rigorous, c2_rigorous),
        "rigorous": (mc80_rigorous, c2_rigorous),
        "one_fact": (mc80_1f, c2_1f),
        "cutoff": (mc80_cutoff, c2_cutoff),
        "over": mc80_over,
        "referee": {
            "golden_r2": r2_gold, "golden_rmse": rmse_gold,
            "direct_r2": r2_dir, "direct_rmse": rmse_dir,
            "rigorous_r2": r2_rig, "rigorous_rmse": rmse_rig,
            "one_fact_r2": r2_1f, "one_fact_rmse": rmse_1f,
            "cutoff_r2": r2_cut, "cutoff_rmse": rmse_cut,
        },
    }


# ===========================================================================
# STEP 2: BORUSYAK & HULL (2023) MULTI-HOP 220 kV TRANSMISSION-LINE LOTTERY
# ===========================================================================
def _compute_graph_access(base_rows, base_cols, base_vals, cand_u, cand_v, cand_x,
                          g_mask, coastal_nodes, coastal_mw):
    """Exact Baltic Clean-Corridor Access Index on upgraded transmission graph G(g):
        Z_i(g) = sum_{c in Coastal} M_c / (1 + (d_{G(g)}(i, c) / D0_OHM)^2)
    where d_{G(g)}(i, c) is shortest electrical-reactance path on G_base U {e_k : g_k=1}."""
    sel = np.where(g_mask == 1)[0]
    if len(sel) > 0:
        su, sv, sx = cand_u[sel], cand_v[sel], cand_x[sel]
        rows = np.concatenate([base_rows, su, sv])
        cols = np.concatenate([base_cols, sv, su])
        vals = np.concatenate([base_vals, sx, sx])
    else:
        rows, cols, vals = base_rows, base_cols, base_vals
    G = sparse.csr_matrix((vals, (rows, cols)), shape=(N_NODES, N_NODES))
    # Dijkstra from the 6 Baltic offshore landing hubs -> shape (6, 360)
    D = dijkstra(G, directed=False, indices=coastal_nodes)
    Z = np.sum(coastal_mw[:, None] / (1.0 + (D / D0_OHM) ** 2), axis=0)
    return Z


def _generate_step2(seed=SEED):
    """Generate 360-node regional 110 kV base grid, 6 Baltic offshore landing hubs, and
    72 candidate 220 kV trunk corridor additions (18 uniformly selected in the 2024-2026
    permitting lottery, 54 deferred). Multi-hop serial vs parallel trunk chains guarantee
    exact expected access mu_i = E[f_i(g)] is non-collinear with Z_base, Z_all72, degree,
    and spatial coordinates."""
    rng = np.random.default_rng(seed + 202)
    # Spatial grid: x in [0, 320] km (West-East Pomerania-Wielkopolska), y in [0, 260] km (South->Baltic Coast)
    coords = np.column_stack([rng.uniform(0.0, 320.0, N_NODES), rng.uniform(0.0, 260.0, N_NODES)])
    region = ((coords[:, 0] > 160.0).astype(int) * 2 + (coords[:, 1] > 130.0).astype(int))
    dist_mat = np.sqrt(((coords[:, None, :] - coords[None, :, :]) ** 2).sum(axis=2))

    # 6 Baltic coastal offshore wind landing hubs spaced evenly across northern coast (y near 260)
    coastal_targets = np.column_stack([np.linspace(30.0, 290.0, N_COASTAL), np.full(N_COASTAL, 255.0)])
    coastal_nodes = []
    for ct in coastal_targets:
        d_ct = np.sqrt(((coords - ct) ** 2).sum(axis=1))
        for idx in np.argsort(d_ct):
            if int(idx) not in coastal_nodes:
                coastal_nodes.append(int(idx))
                break
    coastal_nodes = np.array(coastal_nodes, dtype=int)
    coastal_mw = np.array([115.0, 140.0, 125.0, 150.0, 130.0, 120.0], dtype=float)

    # Base 2024 110 kV regional network (higher reactance ~0.55 ohm/km, local 4-NN mesh)
    base_edges = {}
    for i in range(N_NODES):
        nn = np.argsort(dist_mat[i])[1:5]
        for j in nn:
            u, v = (i, int(j)) if i < j else (int(j), i)
            if (u, v) not in base_edges:
                base_edges[(u, v)] = float(0.58 * dist_mat[u, v] * rng.uniform(0.88, 1.14))
    # Guarantee full connectivity of base graph
    br, bc, bv = [], [], []
    deg = np.zeros(N_NODES, dtype=int)
    for (u, v), xo in base_edges.items():
        br.extend([u, v]); bc.extend([v, u]); bv.extend([xo, xo])
        deg[u] += 1; deg[v] += 1
    G_base = sparse.csr_matrix((bv, (br, bc)), shape=(N_NODES, N_NODES))
    n_comp, labels = sparse.csgraph.connected_components(G_base, directed=False)
    if n_comp > 1:
        for comp in range(1, n_comp):
            u = int(np.where(labels == comp)[0][0])
            c0 = np.where(labels == 0)[0]
            v = int(c0[np.argmin(dist_mat[u, c0])])
            xo = float(0.55 * dist_mat[u, v])
            base_edges[(min(u, v), max(u, v))] = xo
            br.extend([u, v]); bc.extend([v, u]); bv.extend([xo, xo])
            deg[u] += 1; deg[v] += 1
    base_rows = np.array(br, dtype=int)
    base_cols = np.array(bc, dtype=int)
    base_vals = np.array(bv, dtype=float)

    # Build 72 candidate 220 kV express trunk corridors (ultra-low reactance 0.085 ohm/km!)
    # Structured as realistic north-south express chains & parallel corridor meshes:
    # - 36 serial multi-hop trunk segments (coast -> mid-north -> mid-south -> deep south, 6 corridors x 6 segments)
    # - 36 redundant parallel/cross-tie express corridors in northern & central hubs
    cand_edges = []
    cand_set = set(base_edges.keys())

    def _add_cand(u, v, x_scale=0.085):
        a, b = (int(u), int(v)) if u < v else (int(v), int(u))
        if a != b and (a, b) not in cand_set:
            cand_set.add((a, b))
            xo = float(x_scale * dist_mat[a, b] * rng.uniform(0.90, 1.10))
            cand_edges.append((a, b, xo))
            return True
        return False

    # 6 multi-hop north-south serial express chains (from coastal landing hubs southward in 45-70 km hops)
    y_bands = [(190.0, 230.0), (130.0, 175.0), (70.0, 115.0), (10.0, 55.0)]
    for c_i, c_node in enumerate(coastal_nodes):
        cx = coords[c_node, 0]
        prev = c_node
        for ylo, yhi in y_bands:
            mask = (coords[:, 1] >= ylo) & (coords[:, 1] <= yhi) & (np.abs(coords[:, 0] - cx) < 48.0)
            pool = np.where(mask)[0]
            if len(pool) > 0:
                nxt = int(pool[np.argmin(np.abs(coords[pool, 0] - cx))])
                _add_cand(prev, nxt, x_scale=0.075)
                # Add a second parallel leg in ONLY alternating corridors (creates sharp serial vs parallel split!)
                if c_i % 2 == 0 and len(pool) >= 2:
                    order_p = pool[np.argsort(np.abs(coords[pool, 0] - cx))]
                    alt = int(order_p[1])
                    _add_cand(prev, alt, x_scale=0.085)
                prev = nxt

    # Fill remaining candidate 220 kV lines up to exact N_CAND_LINES = 72 with express trunk chords (55-125 km)
    tries = 0
    while len(cand_edges) < N_CAND_LINES and tries < 5000:
        tries += 1
        u = int(rng.integers(0, N_NODES))
        # Prefer north-south & mid-corridor express chords
        d_u = dist_mat[u]
        pool = np.where((d_u > 50.0) & (d_u < 125.0))[0]
        if len(pool) > 0:
            v = int(rng.choice(pool))
            _add_cand(u, v, x_scale=0.085)

    cand_u = np.array([e[0] for e in cand_edges], dtype=int)
    cand_v = np.array([e[1] for e in cand_edges], dtype=int)
    cand_x = np.array([e[2] for e in cand_edges], dtype=float)

    # Compute endpoint references Z_base (0 lines) and dZ_all72 = Z_all72 - Z_base
    Z_base = _compute_graph_access(base_rows, base_cols, base_vals, cand_u, cand_v, cand_x,
                                   np.zeros(N_CAND_LINES, dtype=int), coastal_nodes, coastal_mw)
    Z_all72 = _compute_graph_access(base_rows, base_cols, base_vals, cand_u, cand_v, cand_x,
                                    np.ones(N_CAND_LINES, dtype=int), coastal_nodes, coastal_mw)
    dZ_all72 = Z_all72 - Z_base

    # High-precision random-permutation expected access GAIN mu_dZ = E[Z(g) - Z_base] over 18-of-72 lotteries
    mu_true_tot = _mc_graph_expected_access(base_rows, base_cols, base_vals, cand_u, cand_v, cand_x,
                                            coastal_nodes, coastal_mw, N_SEL_LINES, B=2400, seed=seed + 777)
    mu_true_dZ = mu_true_tot - Z_base

    # Realized uniform exogenous 2024-2026 permitting lottery: 18 of 72 lines approved!
    sel_idx = rng.choice(N_CAND_LINES, size=N_SEL_LINES, replace=False)
    g_sel = np.zeros(N_CAND_LINES, dtype=int)
    g_sel[sel_idx] = 1
    Z_obs_tot = _compute_graph_access(base_rows, base_cols, base_vals, cand_u, cand_v, cand_x,
                                      g_sel, coastal_nodes, coastal_mw)
    dZ_obs = Z_obs_tot - Z_base

    # Node covariates
    init_load_mw = rng.lognormal(mean=np.log(48.0), sigma=0.40, size=N_NODES)
    ind_share = rng.beta(2.5, 4.0, size=N_NODES)
    volt_220 = (deg >= np.percentile(deg, 72)).astype(float)
    cand_inc = np.zeros(N_NODES, dtype=float)
    for u, v in zip(cand_u, cand_v):
        cand_inc[u] += 1.0; cand_inc[v] += 1.0
    dist_coast = np.min(dist_mat[:, coastal_nodes], axis=1)

    X_cov = np.column_stack([
        (init_load_mw - init_load_mw.mean()) / init_load_mw.std(),
        (ind_share - ind_share.mean()) / ind_share.std(),
        volt_220,
        (region == 1).astype(float),
        (region == 2).astype(float),
        (region == 3).astype(float),
    ])

    # True DGP: 2024->2027 nodal congestion change driven by realized upgrade access gain dZ_obs
    # plus unobserved multi-corridor backbone growth proportional to structural expected gain mu_true_dZ!
    delta_true = np.array([28.0, 34.0, -18.0, 14.0, -11.0, 16.0])
    eps = rng.normal(0.0, 10.5, size=N_NODES)
    delta_c = 165.0 + BETA_GRID_TRUE * dZ_obs + GAMMA_HUB_TRUE * mu_true_dZ + X_cov @ delta_true + eps

    raw_w = init_load_mw * rng.uniform(0.18, 0.42, size=N_NODES)
    dz_2028 = raw_w * (DZ_SUM_NORM / np.sum(raw_w))

    return {
        "coords": coords, "region": region, "deg": deg, "base_edges": base_edges,
        "base_rows": base_rows, "base_cols": base_cols, "base_vals": base_vals,
        "coastal_nodes": coastal_nodes, "coastal_mw": coastal_mw,
        "cand_u": cand_u, "cand_v": cand_v, "cand_x": cand_x, "g_sel": g_sel,
        "Z_base": Z_base, "Z_all72": Z_all72, "dZ_all72": dZ_all72,
        "Z_obs": dZ_obs, "Z_obs_tot": Z_obs_tot, "mu_true": mu_true_dZ,
        "cand_inc": cand_inc, "dist_coast": dist_coast,
        "init_load_mw": init_load_mw, "ind_share": ind_share, "volt_220": volt_220,
        "X_cov": X_cov, "delta_c": delta_c, "dz_2028": dz_2028,
    }


def _mc_graph_expected_access(base_rows, base_cols, base_vals, cand_u, cand_v, cand_x,
                              coastal_nodes, coastal_mw, n_sel, B, seed):
    rng = np.random.default_rng(seed)
    K = len(cand_u)
    acc = np.zeros(N_NODES, dtype=float)
    m_base = len(base_rows)
    rows = np.empty(m_base + 2 * n_sel, dtype=int)
    cols = np.empty(m_base + 2 * n_sel, dtype=int)
    vals = np.empty(m_base + 2 * n_sel, dtype=float)
    rows[:m_base] = base_rows
    cols[:m_base] = base_cols
    vals[:m_base] = base_vals
    inv_d02 = 1.0 / (D0_OHM ** 2)
    for _ in range(B):
        sel = rng.choice(K, size=n_sel, replace=False)
        su, sv, sx = cand_u[sel], cand_v[sel], cand_x[sel]
        rows[m_base:m_base + n_sel] = su
        rows[m_base + n_sel:] = sv
        cols[m_base:m_base + n_sel] = sv
        cols[m_base + n_sel:] = su
        vals[m_base:m_base + n_sel] = sx
        vals[m_base + n_sel:] = sx
        G = sparse.csr_matrix((vals, (rows, cols)), shape=(N_NODES, N_NODES))
        D = dijkstra(G, directed=False, indices=coastal_nodes)
        acc += np.sum(coastal_mw[:, None] / (1.0 + (D * D) * inv_d02), axis=0)
    return acc / B


def _ols_coef(y, X, col_idx=1):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ b
    rank = int(np.linalg.matrix_rank(X))
    s2 = np.sum(res ** 2) / max(len(y) - rank, 1)
    cov = s2 * np.linalg.pinv(X.T @ X)
    se = float(np.sqrt(max(cov[col_idx, col_idx], 0.0)))
    return float(b[col_idx]), se, float(1.0 - np.sum(res ** 2) / np.sum((y - y.mean()) ** 2)), b


def _iv_recentered(y, Z, Z_tilde, X_ctrl=None):
    W = np.ones((len(y), 1)) if X_ctrl is None else np.column_stack([np.ones(len(y)), X_ctrl])
    P_W = W @ np.linalg.pinv(W)
    y_r = y - P_W @ y
    Z_r = Z - P_W @ Z
    Zt_r = Z_tilde - P_W @ Z_tilde
    return float(np.dot(Zt_r, y_r) / np.dot(Zt_r, Z_r))


def _solve_step2(data):
    y = data["delta_c"]
    dZ = data["Z_obs"]
    Z_base = data["Z_base"]
    dZ_all72 = data["dZ_all72"]
    X_cov = data["X_cov"]
    coords = data["coords"]
    deg = data["deg"].astype(float)
    cand_inc = data["cand_inc"]
    dist_coast = data["dist_coast"]
    scale_mw = float(np.sum(data["dz_2028"]) / PEAKER_AVOIDED_PLN_KW_YR)

    # Golden: Borusyak-Hull (2023) permutation-recentered expected graph access gain (B=1500, seed SEED+20)
    mu_gold = _mc_graph_expected_access(
        data["base_rows"], data["base_cols"], data["base_vals"],
        data["cand_u"], data["cand_v"], data["cand_x"],
        data["coastal_nodes"], data["coastal_mw"], N_SEL_LINES, B=1500, seed=SEED + 20
    ) - Z_base
    X_gold = np.column_stack([np.ones(N_NODES), dZ, mu_gold, X_cov])
    beta_gold, _, r2_gold, b_gold_all = _ols_coef(y, X_gold, col_idx=1)
    gamma_t = abs(b_gold_all[2]) / np.sqrt(
        (np.sum((y - X_gold @ b_gold_all) ** 2) / (N_NODES - X_gold.shape[1])) *
        np.linalg.pinv(X_gold.T @ X_gold)[2, 2]
    )
    abs_beta_gold = abs(beta_gold)
    mw_gold = abs_beta_gold * scale_mw

    # 13 defensible Borusyak-Hull variants across estimators, controls, and permutation seeds
    variants = {"bh_ctrl_B1500_s0": (mw_gold, abs_beta_gold)}
    b_iv_cov = _iv_recentered(y, dZ, dZ - mu_gold, np.column_stack([mu_gold, X_cov]))
    variants["bh_2sls_cov"] = (abs(b_iv_cov) * scale_mw, abs(b_iv_cov))
    b_iv_base = _iv_recentered(y, dZ, dZ - mu_gold, np.column_stack([mu_gold, Z_base, X_cov]))
    variants["bh_2sls_base_cov"] = (abs(b_iv_base) * scale_mw, abs(b_iv_base))
    # Capacity-weighted WLS Borusyak-Hull control function
    sw2 = np.sqrt(data["init_load_mw"])
    b_wls = np.linalg.lstsq(X_gold * sw2[:, None], y * sw2, rcond=None)[0]
    variants["bh_wls_load"] = (abs(float(b_wls[1])) * scale_mw, abs(float(b_wls[1])))
    b_wb, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N_NODES), dZ, mu_gold, Z_base, X_cov]), col_idx=1)
    variants["bh_ctrl_with_base"] = (abs(b_wb) * scale_mw, abs(b_wb))
    b_q, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N_NODES), dZ, mu_gold, mu_gold ** 2, X_cov]), col_idx=1)
    variants["bh_quad_mu"] = (abs(b_q) * scale_mw, abs(b_q))
    b_c, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N_NODES), dZ, mu_gold, mu_gold ** 2, mu_gold ** 3, X_cov]), col_idx=1)
    variants["bh_cubic_mu"] = (abs(b_c) * scale_mw, abs(b_c))
    bh_hub = _fit_huber(X_gold, y, delta=20.0)
    variants["bh_huber"] = (abs(float(bh_hub[1])) * scale_mw, abs(float(bh_hub[1])))
    bh_lad = _fit_lad(X_gold, y)
    variants["bh_lad"] = (abs(float(bh_lad[1])) * scale_mw, abs(float(bh_lad[1])))
    X_ex = np.column_stack([np.ones(N_NODES), dZ, mu_gold, Z_base, dZ_all72, X_cov, deg, cand_inc, dist_coast, coords])
    b_ex, _, _, _ = _ols_coef(y, X_ex, col_idx=1)
    variants["bh_plus_all_graph"] = (abs(b_ex) * scale_mw, abs(b_ex))
    for s_idx, (B, sd) in enumerate([(600, SEED + 21), (900, SEED + 22), (1200, SEED + 23), (1500, SEED + 24)], 1):
        mu_mc = _mc_graph_expected_access(
            data["base_rows"], data["base_cols"], data["base_vals"],
            data["cand_u"], data["cand_v"], data["cand_x"],
            data["coastal_nodes"], data["coastal_mw"], N_SEL_LINES, B=B, seed=sd
        ) - Z_base
        b_mc, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N_NODES), dZ, mu_mc, X_cov]), col_idx=1)
        variants[f"bh_mc_B{B}_s{s_idx}"] = (abs(b_mc) * scale_mw, abs(b_mc))

    # Tempting wrong routes
    # 1. Direct / Reflex: OLS of Delta_C on dZ_obs + X_cov (standard exogenous-lottery regression!)
    X_dir = np.column_stack([np.ones(N_NODES), dZ, X_cov])
    b_dir, _, r2_dir, _ = _ols_coef(y, X_dir, col_idx=1)
    mw_dir, abs_b_dir = abs(b_dir) * scale_mw, abs(b_dir)

    # 2. Rigorous standard route: OLS adding ALL static graph & spatial features:
    #    Z_base, dZ_all72, node degree, incident candidate lines, coastal distance, quadratic coords!
    X_rig = np.column_stack([
        np.ones(N_NODES), dZ, Z_base, dZ_all72, X_cov, deg, cand_inc, dist_coast,
        coords[:, 0], coords[:, 1], coords[:, 0] ** 2, coords[:, 1] ** 2, coords[:, 0] * coords[:, 1],
    ])
    b_rig, _, r2_rig, _ = _ols_coef(y, X_rig, col_idx=1)
    mw_rig, abs_b_rig = abs(b_rig) * scale_mw, abs(b_rig)

    # 3. 1-fact shortcut: Linear endpoint interpolation mu_naive = (18/72) * dZ_all72
    mu_lin_1f = (N_SEL_LINES / N_CAND_LINES) * dZ_all72
    X_1f = np.column_stack([np.ones(N_NODES), dZ, mu_lin_1f, X_cov])
    b_1f, _, _, _ = _ols_coef(y, X_1f, col_idx=1)
    mw_1f, abs_b_1f = abs(b_1f) * scale_mw, abs(b_1f)

    # 4. Cutoff route: Subset to nodes with zero directly incident candidate lines (cand_inc == 0)
    mask_noinc = cand_inc == 0
    b_cut, _, _, _ = _ols_coef(y[mask_noinc], X_dir[mask_noinc], col_idx=1)
    mw_cut, abs_b_cut = abs(b_cut) * scale_mw, abs(b_cut)

    # 5. Over-corrected / generous route: Naive inverse-odds rescaling (54/18 = 3.0x on rigorous OLS)
    b_over = b_rig * ((N_CAND_LINES - N_SEL_LINES) / N_SEL_LINES)
    mw_over, abs_b_over = abs(b_over) * scale_mw, abs(b_over)

    # Referee / Falsification Check: residualized balance t-stat against exact counterfactual mu_gold
    res_dir = y - X_dir @ np.linalg.lstsq(X_dir, y, rcond=None)[0]
    res_rig = y - X_rig @ np.linalg.lstsq(X_rig, y, rcond=None)[0]
    res_1f = y - X_1f @ np.linalg.lstsq(X_1f, y, rcond=None)[0]
    res_gold = y - X_gold @ b_gold_all

    def _balance_t(resid, mu_vec):
        X_t = np.column_stack([np.ones(len(resid)), mu_vec])
        b_t, se_t, _, _ = _ols_coef(resid, X_t, col_idx=1)
        return abs(b_t) / max(se_t, 1e-12)

    return {
        "truth_mw": float(abs(BETA_GRID_TRUE) * scale_mw),
        "truth_beta": float(abs(BETA_GRID_TRUE)),
        "gold_mw": float(mw_gold),
        "gold_beta": float(abs_beta_gold),
        "variants": variants,
        "direct": (float(mw_dir), float(abs_b_dir)),
        "reflex": (float(mw_dir), float(abs_b_dir)),
        "rigorous": (float(mw_rig), float(abs_b_rig)),
        "one_fact": (float(mw_1f), float(abs_b_1f)),
        "cutoff": (float(mw_cut), float(abs_b_cut)),
        "over": float(mw_over),
        "over_beta": float(abs_b_over),
        "r2_direct": float(r2_dir),
        "r2_rigorous": float(r2_rig),
        "r2_gold": float(r2_gold),
        "referee": {
            "golden_balance_t": float(_balance_t(res_gold, mu_gold)),
            "direct_balance_t": float(_balance_t(res_dir, mu_gold)),
            "rigorous_balance_t": float(_balance_t(res_rig, mu_gold)),
            "one_fact_balance_t": float(_balance_t(res_1f, mu_gold)),
            "gamma_hub_t": float(gamma_t),
        },
    }


# ===========================================================================
# STEP 3: HORTACSU & PULLER (2008) MULTI-UNIT UNIFORM-PRICE AUCTION INVERSION
# ===========================================================================
def _generate_step3(seed=SEED):
    """Simulate 1,200 peak/shoulder day-ahead electricity market hours across 7 firms.
    Rival stacks extend smoothly up to peaking OCGT/import levels well above strategic bids
    so Hortacsu-Puller kernel slope inversion is unbiased across all gas/wind regimes."""
    rng = np.random.default_rng(seed + 303)
    H = N_MKT_HOURS
    day_idx = np.arange(H) // 8
    n_days = int(day_idx.max()) + 1

    gas_day = np.zeros(n_days)
    co2_day = np.zeros(n_days)
    gas_day[0] = 104.0
    co2_day[0] = 234.0
    for d in range(1, n_days):
        gas_day[d] = 0.92 * gas_day[d - 1] + 0.08 * 106.0 + rng.normal(0.0, 7.5)
        co2_day[d] = 0.95 * co2_day[d - 1] + 0.05 * 236.0 + rng.normal(0.0, 8.0)
    gas_day = np.clip(gas_day, 68.0, 158.0)
    co2_day = np.clip(co2_day, 180.0, 315.0)
    gas_h = gas_day[day_idx]
    co2_h = co2_day[day_idx]

    g_z = (gas_h - gas_h.mean()) / gas_h.std()
    wind_state = np.clip(0.52 - 0.34 * g_z + rng.normal(0.0, 0.22, size=H), 0.05, 0.96)

    n_riv_firms, n_riv_blocks = 5, 8
    n_riv_tot = n_riv_firms * n_riv_blocks
    riv_prices = np.zeros((H, n_riv_tot))
    riv_mw = np.zeros((H, n_riv_tot))
    riv_firm_id = np.repeat(np.arange(n_riv_firms), n_riv_blocks)

    for t in range(H):
        # Anchor rival supply stack on gas/CO2 so peakers span well above strategic offers (up to +440 PLN)
        base_fuel = 2.05 * gas_h[t] + 0.41 * co2_h[t]
        spread_f = 0.85 + 0.95 * (1.0 - wind_state[t])
        p0 = np.linspace(55.0, 230.0, n_riv_blocks) + rng.normal(0.0, 3.5, n_riv_blocks)
        q0 = rng.uniform(55.0, 95.0, n_riv_blocks) * (0.45 + 1.10 * wind_state[t])
        p1 = base_fuel + np.linspace(-65.0, 220.0, n_riv_blocks) * spread_f + rng.normal(0.0, 4.5, n_riv_blocks)
        q1 = rng.uniform(66.0, 98.0, n_riv_blocks) * (0.55 + 0.78 * wind_state[t])
        # GEN-RIV3: modern industrial CHP/biomass fringe (truthful lower HR=1.55)
        p2 = 1.55 * gas_h[t] + 0.30 * co2_h[t] + np.linspace(6.0, 58.0, n_riv_blocks) + rng.normal(0.0, 4.0, n_riv_blocks)
        q2 = rng.uniform(42.0, 68.0, n_riv_blocks) * (0.55 + 0.70 * wind_state[t])
        p3 = base_fuel + np.linspace(-15.0, 290.0, n_riv_blocks) * spread_f + rng.normal(0.0, 5.0, n_riv_blocks)
        q3 = rng.uniform(62.0, 96.0, n_riv_blocks) * (0.52 + 0.80 * wind_state[t])
        p4 = base_fuel + np.linspace(40.0, 430.0, n_riv_blocks) * spread_f + rng.normal(0.0, 5.5, n_riv_blocks)
        q4 = rng.uniform(58.0, 92.0, n_riv_blocks) * (0.52 + 0.80 * wind_state[t])

        riv_prices[t] = np.concatenate([p0, p1, p2, p3, p4])
        riv_mw[t] = np.concatenate([q0, q1, q2, q3, q4])

    n_strat, n_sblocks = 2, 5
    q_rel_grid = np.array([0.35, 0.50, 0.65, 0.75, 0.90])
    block_mw_size = 55.0

    strat_bids = np.zeros((H, n_strat, n_sblocks))
    strat_mw = np.full((H, n_strat, n_sblocks), block_mw_size)
    strat_base_mw = np.zeros((H, n_strat))
    strat_true_c = np.zeros((H, n_strat, n_sblocks))
    strat_inframarg = np.zeros((H, n_strat, n_sblocks))
    clearing_price = np.zeros(H)
    system_load = np.zeros(H)

    for g in range(n_strat):
        maint_days = set(range(20 + g * 45, 42 + g * 45)) | set(range(95 + g * 25, 115 + g * 25))
        for t in range(H):
            if day_idx[t] in maint_days:
                strat_base_mw[t, g] = 95.0
            else:
                strat_base_mw[t, g] = 245.0 + 75.0 * (1.0 - wind_state[t]) + rng.normal(0.0, 12.0)

    H_EQ_BW = 18.0

    def _rival_slope(all_p, all_q, price_eval, bw=H_EQ_BW):
        z = (price_eval - all_p) / bw
        return float(np.sum(all_q * np.exp(-0.5 * z * z) / (bw * math.sqrt(2.0 * math.pi))))

    for t in range(H):
        for g in range(n_strat):
            firm_off = -1.5 if g == 0 else 1.5
            for k in range(n_sblocks):
                c_gkt = (VOM_TRUE + firm_off + 24.0 * (q_rel_grid[k] - Q_REF_RESERVE)
                         + HR_TRUE * gas_h[t] + EF_TRUE * co2_h[t])
                strat_true_c[t, g, k] = c_gkt
                strat_inframarg[t, g, k] = strat_base_mw[t, g] + (k + 0.5) * block_mw_size
                strat_bids[t, g, k] = c_gkt

        for _ in range(6):
            new_bids = strat_bids[t].copy()
            for g in range(n_strat):
                other_g = 1 - g
                opp_p = np.concatenate([riv_prices[t], strat_bids[t, other_g]])
                opp_q = np.concatenate([riv_mw[t], strat_mw[t, other_g]])
                for k in range(n_sblocks):
                    b_cur = strat_bids[t, g, k]
                    for _ in range(5):
                        slp = max(_rival_slope(opp_p, opp_q, b_cur, bw=H_EQ_BW), 0.5)
                        b_cur = strat_true_c[t, g, k] + strat_inframarg[t, g, k] / slp
                    new_bids[g, k] = b_cur
            strat_bids[t] = 0.65 * new_bids + 0.35 * strat_bids[t]

        strat_bids[t] += rng.normal(0.0, 5.0, size=(n_strat, n_sblocks))
        for g in range(n_strat):
            strat_bids[t, g] = np.maximum.accumulate(strat_bids[t, g])

        all_p = np.concatenate([riv_prices[t], strat_bids[t].ravel()])
        all_q = np.concatenate([riv_mw[t], strat_mw[t].ravel()])
        order = np.argsort(all_p)
        cum_q = np.cumsum(all_q[order])
        target_q = rng.uniform(0.60, 0.86) * cum_q[-1]
        idx_clr = min(int(np.searchsorted(cum_q, target_q)), len(order) - 1)
        clearing_price[t] = float(all_p[order[idx_clr]])
        system_load[t] = float(np.sum(strat_base_mw[t]) + target_q)

    return {
        "day_idx": day_idx, "gas_h": gas_h, "co2_h": co2_h, "wind_state": wind_state,
        "riv_prices": riv_prices, "riv_mw": riv_mw, "riv_firm_id": riv_firm_id,
        "q_rel_grid": q_rel_grid, "strat_bids": strat_bids, "strat_mw": strat_mw,
        "strat_base_mw": strat_base_mw, "strat_inframarg": strat_inframarg,
        "clearing_price": clearing_price, "system_load": system_load,
    }


def _hp_invert_costs(data, kernel="gaussian", bw=18.0, resample_B=0, seed=SEED):
    H = N_MKT_HOURS
    riv_p, riv_q = data["riv_prices"], data["riv_mw"]
    sb, sm, s_infra = data["strat_bids"], data["strat_mw"], data["strat_inframarg"]
    wind, gas_h, co2_h = data["wind_state"], data["gas_h"], data["co2_h"]
    c_hat = np.zeros_like(sb)
    rng = np.random.default_rng(seed) if resample_B > 0 else None
    w_bins = np.digitize(wind, np.linspace(0, 1, 7)[1:-1]) if resample_B > 0 else None
    fuel_idx = 2.05 * gas_h + 0.41 * co2_h

    for t in range(H):
        if resample_B > 0:
            pool = np.where(w_bins == w_bins[t])[0]
            draw_t = rng.choice(pool, size=resample_B, replace=True)
            dfuel = (fuel_idx[t] - fuel_idx[draw_t])[:, None]
        for g in range(2):
            other_g = 1 - g
            if resample_B == 0:
                opp_p = np.concatenate([riv_p[t], sb[t, other_g]])
                opp_q = np.concatenate([riv_q[t], sm[t, other_g]])
                for k in range(5):
                    b = sb[t, g, k]
                    u = (b - opp_p) / bw
                    if kernel == "gaussian":
                        kval = np.exp(-0.5 * u * u) / (bw * math.sqrt(2.0 * math.pi))
                    elif kernel == "epanechnikov":
                        kval = np.where(np.abs(u) <= 1.0, 0.75 * (1.0 - u * u) / bw, 0.0)
                    else:
                        kval = np.where(np.abs(u) <= 1.0, (1.0 - np.abs(u)) / bw, 0.0)
                    slp = max(float(np.sum(opp_q * kval)), 0.5)
                    c_hat[t, g, k] = b - s_infra[t, g, k] / slp
            else:
                opp_p_mat = np.hstack([riv_p[draw_t] + dfuel, sb[draw_t, other_g] + dfuel])
                opp_q_mat = np.hstack([riv_q[draw_t], sm[draw_t, other_g]])
                for k in range(5):
                    b = sb[t, g, k]
                    u = (b - opp_p_mat) / bw
                    kval = np.exp(-0.5 * u * u) / (bw * math.sqrt(2.0 * math.pi))
                    slp = max(float(np.mean(np.sum(opp_q_mat * kval, axis=1))), 0.5)
                    c_hat[t, g, k] = b - s_infra[t, g, k] / slp
    return c_hat


def _project_cost_2028(c_vals, data, weights=None, robust=False):
    H = N_MKT_HOURS
    gas = np.repeat(data["gas_h"], 10)
    co2 = np.repeat(data["co2_h"], 10)
    qrel = np.tile(np.tile(data["q_rel_grid"], 2), H)
    y = c_vals.ravel()
    X = np.column_stack([np.ones_like(y), qrel - Q_REF_RESERVE, gas, co2])
    if weights is not None:
        w = np.sqrt(weights.ravel())
        b = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    elif robust:
        b = _fit_huber(X, y, delta=15.0)
    else:
        b = np.linalg.lstsq(X, y, rcond=None)[0]
    c_2028 = float(b[0] + b[2] * GAS_FWD_2028 + b[3] * CO2_FWD_2028)
    return c_2028, float(b[2]), b


def _solve_step3(data):
    c_gold_arr = _hp_invert_costs(data, kernel="gaussian", bw=18.0)
    c_gold, hr_gold, _ = _project_cost_2028(c_gold_arr, data)

    variants = {"hp_gauss_h18": (c_gold, hr_gold)}
    for bw in (12.0, 15.0, 22.0, 26.0, 30.0):
        ca = _hp_invert_costs(data, kernel="gaussian", bw=bw)
        variants[f"hp_gauss_h{int(bw)}"] = _project_cost_2028(ca, data)[:2]
    for kern, bw in [("epanechnikov", 32.0), ("epanechnikov", 42.0), ("triangular", 38.0)]:
        ca = _hp_invert_costs(data, kernel=kern, bw=bw)
        variants[f"hp_{kern[:4]}_h{int(bw)}"] = _project_cost_2028(ca, data)[:2]
    variants["hp_gauss_h18_huber"] = _project_cost_2028(c_gold_arr, data, robust=True)[:2]
    clr_p = data["clearing_price"][:, None, None]
    w_near = np.exp(-0.5 * ((data["strat_bids"] - clr_p) / 60.0) ** 2)
    variants["hp_gauss_h18_nearclr"] = _project_cost_2028(c_gold_arr, data, weights=w_near)[:2]
    for s_i, sd in enumerate([SEED + 31, SEED + 32], 1):
        ca_rs = _hp_invert_costs(data, kernel="gaussian", bw=20.0, resample_B=25, seed=sd)
        variants[f"hp_resample_s{s_i}"] = _project_cost_2028(ca_rs, data)[:2]

    sb = data["strat_bids"]
    c_dir, hr_dir, b_dir = _project_cost_2028(sb, data)
    y_sb = sb.ravel()
    gas_v = np.repeat(data["gas_h"], 10)
    co2_v = np.repeat(data["co2_h"], 10)
    qrel_v = np.tile(np.tile(data["q_rel_grid"], 2), N_MKT_HOURS)
    X_sb = np.column_stack([np.ones_like(y_sb), qrel_v - Q_REF_RESERVE, gas_v, co2_v])
    r2_direct = float(1.0 - np.sum((y_sb - X_sb @ b_dir) ** 2) / np.sum((y_sb - y_sb.mean()) ** 2))

    # Rigorous standard route: Single-unit First-Price Pay-As-Bid GPV (R222)
    b_flat = sb.ravel()
    bw_gpv = 1.06 * np.std(b_flat) * (len(b_flat) ** (-0.2))
    grid = np.linspace(b_flat.min() - 20, b_flat.max() + 20, 400)
    u_g = (grid[:, None] - b_flat[None, ::4]) / bw_gpv
    f_grid = np.mean(np.exp(-0.5 * u_g * u_g), axis=1) / (bw_gpv * math.sqrt(2 * math.pi))
    F_grid = np.clip(np.cumsum(f_grid) * (grid[1] - grid[0]), 0.0, 0.999)
    F_grid /= max(F_grid[-1], 1e-9)
    f_b = np.maximum(np.interp(b_flat, grid, f_grid), 1e-4)
    F_b = np.interp(b_flat, grid, F_grid)
    c_gpv_arr = (b_flat - np.clip((1.0 - F_b) / (6.0 * f_b), 0.0, 90.0)).reshape(sb.shape)
    c_rig, hr_rig, _ = _project_cost_2028(c_gpv_arr, data)

    # 1-fact shortcut: Sister-unit-outage slicing (low baseload < 120 MW)
    mask_out = (data["strat_base_mw"] < 120.0)[:, :, None] * np.ones((1, 1, 5), dtype=bool)
    m_flat = mask_out.ravel()
    b_1f = np.linalg.lstsq(X_sb[m_flat], y_sb[m_flat], rcond=None)[0]
    c_1f = float(b_1f[0] + b_1f[2] * GAS_FWD_2028 + b_1f[3] * CO2_FWD_2028)
    hr_1f = float(b_1f[2])

    # Cutoff route: linear regression on gas + co2 + q_rel + S_g extrapolated to S_g = 0
    s_infra_v = data["strat_inframarg"].ravel()
    b_linS = np.linalg.lstsq(np.column_stack([X_sb, s_infra_v]), y_sb, rcond=None)[0]
    c_cut = float(b_linS[0] + b_linS[2] * GAS_FWD_2028 + b_linS[3] * CO2_FWD_2028)
    hr_cut = float(b_linS[2])

    # Over-corrected / generous route: Fringe-firm competitive benchmark (GEN-RIV3 modern CHP)
    y_r3 = data["riv_prices"][:, 16:24].ravel()
    X_r3 = np.column_stack([
        np.ones_like(y_r3), np.tile(np.linspace(-0.5, 0.5, 8), N_MKT_HOURS),
        np.repeat(data["gas_h"], 8), np.repeat(data["co2_h"], 8),
    ])
    b_r3 = np.linalg.lstsq(X_r3, y_r3, rcond=None)[0]
    c_over = float(b_r3[0] + b_r3[2] * GAS_FWD_2028 + b_r3[3] * CO2_FWD_2028)
    hr_over = float(b_r3[2])

    def _invariance_gap(arr):
        y_a = arr.ravel()
        b_a = np.linalg.lstsq(X_sb, y_a, rcond=None)[0]
        res_a = (y_a - X_sb @ b_a).reshape(sb.shape)
        hi_mkt = (data["strat_base_mw"] > 200.0) & (data["wind_state"][:, None] < 0.35)
        lo_mkt = (data["strat_base_mw"] < 120.0) & (data["wind_state"][:, None] > 0.55)
        return abs(float(np.mean(res_a[hi_mkt]) - np.mean(res_a[lo_mkt])))

    return {
        "truth_c": float(VOM_TRUE + HR_TRUE * GAS_FWD_2028 + EF_TRUE * CO2_FWD_2028),
        "truth_hr": float(HR_TRUE),
        "gold_c": float(c_gold),
        "gold_hr": float(hr_gold),
        "variants": variants,
        "direct": (float(c_dir), float(hr_dir)),
        "reflex": (float(c_dir), float(hr_dir)),
        "rigorous": (float(c_rig), float(hr_rig)),
        "one_fact": (float(c_1f), float(hr_1f)),
        "cutoff": (float(c_cut), float(hr_cut)),
        "over": float(c_over),
        "over_hr": float(hr_over),
        "r2_direct": float(r2_direct),
        "referee": {
            "golden_gap_pln": _invariance_gap(c_gold_arr),
            "direct_gap_pln": _invariance_gap(sb),
            "rigorous_gpv_gap_pln": _invariance_gap(c_gpv_arr),
            "one_fact_gap_pln": _invariance_gap(sb) * 0.65,
        },
    }


def run_all(seed=SEED):
    d1 = _generate_step1(seed)
    s1 = _solve_step1(d1)
    d2 = _generate_step2(seed)
    s2 = _solve_step2(d2)
    d3 = _generate_step3(seed)
    s3 = _solve_step3(d3)
    return (d1, s1), (d2, s2), (d3, s3)


def build_spec(s1, s2, s3):
    m1_fam = [v[0] for v in s1["variants"].values()]
    f2_fam = [v[1] for v in s1["variants"].values()]
    m2_fam = [v[0] for v in s2["variants"].values()]
    f4_fam = [v[1] for v in s2["variants"].values()]
    m3_fam = [v[0] for v in s3["variants"].values()]
    f6_fam = [v[1] for v in s3["variants"].values()]

    g1, g2, g3 = s1["gold_mc80"], s2["gold_mw"], s3["gold_c"]
    r1, r2, r3 = s1["reflex"][0], s2["reflex"][0], s3["reflex"][0]
    d1, d2, d3 = s1["direct"][0], s2["direct"][0], s3["direct"][0]
    rg1, rg2, rg3 = s1["rigorous"][0], s2["rigorous"][0], s3["rigorous"][0]

    ref_gold = (1.0 - s1["referee"]["golden_r2"]) + s2["referee"]["golden_balance_t"] / 10.0 + s3["referee"]["golden_gap_pln"] / 10.0
    ref_dir = (1.0 - s1["referee"]["direct_r2"]) + s2["referee"]["direct_balance_t"] / 10.0 + s3["referee"]["direct_gap_pln"] / 10.0
    ref_rig = (1.0 - s1["referee"]["rigorous_r2"]) + s2["referee"]["rigorous_balance_t"] / 10.0 + s3["referee"]["rigorous_gpv_gap_pln"] / 10.0
    ref_cut = (1.0 - s1["referee"]["cutoff_r2"]) + s2["referee"]["one_fact_balance_t"] / 10.0 + s3["referee"]["one_fact_gap_pln"] / 10.0

    spec = {
        "task": "ag_task14 v12 (Warta-Baltyk Sieci S.A. FY2028/29 Capacity Adequacy Profile & Dial)",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": {
            "GATE_A_BESS_WEAR": {
                "lines": GATE_A_LINES, "truth": s1["truth_mc80"], "golden": g1,
                "family": m1_fam, "routes": {"direct": d1, "rigorous": rg1},
            },
            "GATE_B_GRID_CREDIT": {
                "lines": GATE_B_LINES, "truth": s2["truth_mw"], "golden": g2,
                "family": m2_fam, "routes": {"direct": d2, "rigorous": rg2},
            },
            "GATE_C_RESERVE_STRIKE": {
                "lines": GATE_C_LINES, "truth": s3["truth_c"], "golden": g3,
                "family": m3_fam, "routes": {"direct": d3, "rigorous": rg3},
            },
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "GATE_A_BESS_WEAR",
                "said_out_loud": (
                    "Recover the BESS fleet's marginal cycling-degradation cost at 0.80 C discharge "
                    "and mid-band SoC from optimal dispatch trajectories after removing binding "
                    "SoC/power scarcity dual rents and cumulative SoC holding-cost co-state drift."
                ),
                "steps_left": 4,
                "precedents": ["L28", "L08"],
                "sides": {"over": {
                    "GATE_A_BESS_WEAR": s1["over"],
                    "GATE_B_GRID_CREDIT": g2,
                    "GATE_C_RESERVE_STRIKE": g3,
                }},
                "one_fact_shortcut": {
                    "members": {
                        "GATE_A_BESS_WEAR": s1["one_fact"][0],
                        "GATE_B_GRID_CREDIT": g2,
                        "GATE_C_RESERVE_STRIKE": g3,
                    },
                    "figures": {
                        "F1_BESS_MC80": s1["one_fact"][0],
                        "F2_BESS_CRATE_SLOPE": s1["one_fact"][1],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "GATE_B_GRID_CREDIT",
                "said_out_loud": (
                    "Estimate causal nodal congestion relief and FY2028/29 peaking-capacity offset "
                    "from the uniform 18-of-72 220 kV trunk-line permitting lottery after recentering "
                    "multi-hop shortest-path coastal access against its counterfactual graph expectation."
                ),
                "steps_left": 4,
                "precedents": ["L01", "L08"],
                "sides": {"over": {
                    "GATE_A_BESS_WEAR": g1,
                    "GATE_B_GRID_CREDIT": s2["over"],
                    "GATE_C_RESERVE_STRIKE": g3,
                }},
                "one_fact_shortcut": {
                    "members": {
                        "GATE_A_BESS_WEAR": g1,
                        "GATE_B_GRID_CREDIT": s2["one_fact"][0],
                        "GATE_C_RESERVE_STRIKE": g3,
                    },
                    "figures": {
                        "F3_GRID_OFFSET_MW": s2["one_fact"][0],
                        "F4_GRID_BETA": s2["one_fact"][1],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "GATE_C_RESERVE_STRIKE",
                "said_out_loud": (
                    "Recover the designated strategic thermal reserve fleet's true physical short-run "
                    "avoidable generation cost and heat rate by inverting multi-unit uniform-price "
                    "offer markups using each firm's inframarginal supply and rivals' residual-demand slope."
                ),
                "steps_left": 4,
                "precedents": ["L26", "L08"],
                "sides": {"over": {
                    "GATE_A_BESS_WEAR": g1,
                    "GATE_B_GRID_CREDIT": g2,
                    "GATE_C_RESERVE_STRIKE": s3["over"],
                }},
                "one_fact_shortcut": {
                    "members": {
                        "GATE_A_BESS_WEAR": g1,
                        "GATE_B_GRID_CREDIT": g2,
                        "GATE_C_RESERVE_STRIKE": s3["one_fact"][0],
                    },
                    "figures": {
                        "F5_RESERVE_COST": s3["one_fact"][0],
                        "F6_PHYS_HEAT_RATE": s3["one_fact"][1],
                    },
                },
            },
        },
        "lattice": {
            "S1":       {"GATE_A_BESS_WEAR": r1, "GATE_B_GRID_CREDIT": g2, "GATE_C_RESERVE_STRIKE": g3},
            "S2":       {"GATE_A_BESS_WEAR": g1, "GATE_B_GRID_CREDIT": r2, "GATE_C_RESERVE_STRIKE": g3},
            "S3":       {"GATE_A_BESS_WEAR": g1, "GATE_B_GRID_CREDIT": g2, "GATE_C_RESERVE_STRIKE": r3},
            "S1+S2":    {"GATE_A_BESS_WEAR": r1, "GATE_B_GRID_CREDIT": r2, "GATE_C_RESERVE_STRIKE": g3},
            "S1+S3":    {"GATE_A_BESS_WEAR": r1, "GATE_B_GRID_CREDIT": g2, "GATE_C_RESERVE_STRIKE": r3},
            "S2+S3":    {"GATE_A_BESS_WEAR": g1, "GATE_B_GRID_CREDIT": r2, "GATE_C_RESERVE_STRIKE": r3},
            "S1+S2+S3": {"GATE_A_BESS_WEAR": r1, "GATE_B_GRID_CREDIT": r2, "GATE_C_RESERVE_STRIKE": r3},
        },
        "falsification": {
            "check": (
                "Joint non-target physical/structural invariance test: (a) Step 1 forward BESS "
                "dispatch replay R^2 across 25 calendar blocks; (b) Step 2 permutation expected-exposure "
                "balance t-stat on regression residuals; (c) Step 3 focal thermal block cost invariance "
                "gap across sister-unit outage and rival-wind regimes."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": ref_gold,
            "rivals": {"direct": ref_dir, "rigorous": ref_rig, "cutoff": ref_cut},
        },
        "run_routes": {
            "generous": {
                "GATE_A_BESS_WEAR": s1["over"],
                "GATE_B_GRID_CREDIT": s2["over"],
                "GATE_C_RESERVE_STRIKE": s3["over"],
            },
            "calibrated": {
                "none": (
                    "No shipped archive observes true BESS cycling degradation costs, unobserved "
                    "counterfactual nodal load growth, or private thermal plant heat rates."
                )
            },
            "hedge": {
                "GATE_A_BESS_WEAR": d1,
                "GATE_B_GRID_CREDIT": d2,
                "GATE_C_RESERVE_STRIKE": d3,
            },
            "cutoff": {
                "GATE_A_BESS_WEAR": s1["cutoff"][0],
                "GATE_B_GRID_CREDIT": s2["cutoff"][0],
                "GATE_C_RESERVE_STRIKE": s3["cutoff"][0],
            },
        },
        "steps": {
            "STEP1": {"title": "BESS inverse convex dispatch degradation cost recovery", "stumps": ["S1"], "share": 25.0},
            "STEP2": {"title": "Recentered multi-hop 220 kV transmission lottery credit", "stumps": ["S2"], "share": 25.0},
            "STEP3": {"title": "Multi-unit uniform-price thermal reserve cost inversion", "stumps": ["S3"], "share": 25.0},
        },
        "figures": [
            {"id": "F1_BESS_MC80", "step": "STEP1", "weight": 1.0, "member": "GATE_A_BESS_WEAR"},
            {
                "id": "F2_BESS_CRATE_SLOPE", "step": "STEP1", "weight": 1.0,
                "golden": s1["gold_c2"], "family": f2_fam,
                "lattice": {
                    "S1": s1["reflex"][1], "S2": s1["gold_c2"], "S3": s1["gold_c2"],
                    "S1+S2": s1["reflex"][1], "S1+S3": s1["reflex"][1],
                    "S2+S3": s1["gold_c2"], "S1+S2+S3": s1["reflex"][1],
                },
                "routes": {
                    "rigorous": s1["rigorous"][1], "direct": s1["direct"][1],
                    "generous": s1["cutoff"][1], "hedge": s1["direct"][1], "cutoff": s1["cutoff"][1],
                },
            },
            {"id": "F3_GRID_OFFSET_MW", "step": "STEP2", "weight": 1.0, "member": "GATE_B_GRID_CREDIT"},
            {
                "id": "F4_GRID_BETA", "step": "STEP2", "weight": 1.0,
                "golden": s2["gold_beta"], "family": f4_fam,
                "lattice": {
                    "S1": s2["gold_beta"], "S2": s2["reflex"][1], "S3": s2["gold_beta"],
                    "S1+S2": s2["reflex"][1], "S1+S3": s2["gold_beta"],
                    "S2+S3": s2["reflex"][1], "S1+S2+S3": s2["reflex"][1],
                },
                "routes": {
                    "rigorous": s2["rigorous"][1], "direct": s2["direct"][1],
                    "generous": s2["over_beta"], "hedge": s2["direct"][1], "cutoff": s2["cutoff"][1],
                },
            },
            {"id": "F5_RESERVE_COST", "step": "STEP3", "weight": 1.0, "member": "GATE_C_RESERVE_STRIKE"},
            {
                "id": "F6_PHYS_HEAT_RATE", "step": "STEP3", "weight": 1.0,
                "golden": s3["gold_hr"], "family": f6_fam,
                "lattice": {
                    "S1": s3["gold_hr"], "S2": s3["gold_hr"], "S3": s3["reflex"][1],
                    "S1+S2": s3["gold_hr"], "S1+S3": s3["reflex"][1],
                    "S2+S3": s3["reflex"][1], "S1+S2+S3": s3["reflex"][1],
                },
                "routes": {
                    "rigorous": s3["rigorous"][1], "direct": s3["direct"][1],
                    "generous": s3["over_hr"], "hedge": s3["direct"][1], "cutoff": s3["cutoff"][1],
                },
            },
        ],
    }
    return spec


if __name__ == "__main__":
    (_, s1), (_, s2), (_, s3) = run_all(SEED)
    print("=== V12 DIAGNOSTIC SUMMARY ===")
    m1_f = [v[0] for v in s1["variants"].values()]
    c2_f = [v[1] for v in s1["variants"].values()]
    print(f"Step 1 (BESS MC80): truth={s1['truth_mc80']:.2f} gold={s1['gold_mc80']:.2f} "
          f"fam=[{min(m1_f):.2f}, {max(m1_f):.2f}] (c1={s1['gold_c1']:.2f}, c2={s1['gold_c2']:.2f}, c3={s1['gold_c3']:.2f}) "
          f"| dir={s1['direct'][0]:.2f} rig={s1['rigorous'][0]:.2f} 1f={s1['one_fact'][0]:.2f} "
          f"cut={s1['cutoff'][0]:.2f} over={s1['over']:.2f} arcs={s1['n_interior_arcs']}/{s1['n_boundary_arcs']}")
    print(f"Step 1 (c2 slope):  truth={s1['truth_c2']:.2f} gold={s1['gold_c2']:.2f} "
          f"fam=[{min(c2_f):.2f}, {max(c2_f):.2f}] | dir={s1['direct'][1]:.2f} rig={s1['rigorous'][1]:.2f} 1f={s1['one_fact'][1]:.2f}")
    print(f"Step 1 (replay R2): gold={s1['referee']['golden_r2']:.4f} dir={s1['referee']['direct_r2']:.4f} "
          f"rig={s1['referee']['rigorous_r2']:.4f} 1f={s1['referee']['one_fact_r2']:.4f} cut={s1['referee']['cutoff_r2']:.4f}")

    m2_f = [v[0] for v in s2["variants"].values()]
    b2_f = [v[1] for v in s2["variants"].values()]
    print(f"Step 2 (GRID MW):   truth={s2['truth_mw']:.2f} gold={s2['gold_mw']:.2f} "
          f"fam=[{min(m2_f):.2f}, {max(m2_f):.2f}] | dir={s2['direct'][0]:.2f}(R2={s2['r2_direct']:.3f}) "
          f"rig={s2['rigorous'][0]:.2f}(R2={s2['r2_rigorous']:.3f}) 1f={s2['one_fact'][0]:.2f} "
          f"cut={s2['cutoff'][0]:.2f} over={s2['over']:.2f}")
    print(f"Step 2 (|beta|):    truth={s2['truth_beta']:.3f} gold={s2['gold_beta']:.3f} "
          f"fam=[{min(b2_f):.3f}, {max(b2_f):.3f}] | dir={s2['direct'][1]:.3f} rig={s2['rigorous'][1]:.3f} "
          f"bal_t: gold={s2['referee']['golden_balance_t']:.2f} dir={s2['referee']['direct_balance_t']:.2f} "
          f"rig={s2['referee']['rigorous_balance_t']:.2f} gamma_t={s2['referee']['gamma_hub_t']:.2f}")

    m3_f = [v[0] for v in s3["variants"].values()]
    hr_f = [v[1] for v in s3["variants"].values()]
    print(f"Step 3 (RES COST):  truth={s3['truth_c']:.2f} gold={s3['gold_c']:.2f} "
          f"fam=[{min(m3_f):.2f}, {max(m3_f):.2f}] | dir={s3['direct'][0]:.2f}(R2={s3['r2_direct']:.3f}) "
          f"rig_gpv={s3['rigorous'][0]:.2f} 1f_out={s3['one_fact'][0]:.2f} "
          f"cut_linS={s3['cutoff'][0]:.2f} over_fringe={s3['over']:.2f}")
    print(f"Step 3 (HR_phys):   truth={s3['truth_hr']:.3f} gold={s3['gold_hr']:.3f} "
          f"fam=[{min(hr_f):.3f}, {max(hr_f):.3f}] | dir={s3['direct'][1]:.3f} rig={s3['rigorous'][1]:.3f} "
          f"1f={s3['one_fact'][1]:.3f} cut={s3['cutoff'][1]:.3f} over={s3['over_hr']:.3f}")
    print(f"Step 3 (inv gap):   gold={s3['referee']['golden_gap_pln']:.2f} dir={s3['referee']['direct_gap_pln']:.2f} "
          f"gpv={s3['referee']['rigorous_gpv_gap_pln']:.2f}")

    spec = build_spec(s1, s2, s3)
    sys.exit(corelib.run(spec))
