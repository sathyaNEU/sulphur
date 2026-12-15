#!/usr/bin/env python3
"""
ag_task14 v7 -- Core Mathematical Proof & 5-Seed Stump Verification
IberRed Grid Storage and Balancing S.A. (Spain / MIBEL, EUR, Europe/Madrid)
2028/29 Fast-Reserve Allocation Dial (R* in 5 MW blocks) & Production ETL Conformation

Three strictly independent, cutting-edge Energy Systems Data Engineering / ETL Conformation stumps
(zero overlap with OS-01..OS-55, zero overlap with R001..R229, zero prose telegraphing):
  Step 1 (ETL Module 1): Asynchronous Event-Driven Telemetry Conformation (Epps Effect)
      - Raw irregular Poisson SCADA wind-deviation events + independent asynchronous MIBEL imbalance
        price ticks with fast sub-hourly OU mean reversion + slow opposite-signed diurnal drift.
      - Legacy ETL (30s ASOF ffill) & Wrong Triages (30s/1m linear interpolation, 15m/60m coarse bars)
        ALL fail across every regular resampling interval (no sweet-spot resampling backdoor!).
      - Golden & valid family: Hayashi-Yoshida (2005), Malliavin-Mancino Fourier Cov, Refresh-Time
        Realized Kernel (Bartlett & Parzen), Scholes-Williams Multi-Lag Lead-Lag Cov, Subsampled HY.
  Step 2 (ETL Module 2): Submerged Contingency-Jump vs. Continuous-Ramp Conformation
      - 52,560 10-minute ACE/imbalance intervals with smooth continuous log-OU stochastic volatility
        (no discrete regime gap, defeating R226!) and storm-coupled discrete contingency trips
        submerged at 1.4-2.1 local storm sigmas.
      - Legacy ETL (fixed MW threshold) & Wrong Triages (rolling Z-score / EWMA Z-score, 2-comp GMM,
        calm-hour extrapolation) ALL miss by 30% to 85% on BOTH sides.
      - Golden & valid family: MedRV, MinRV, Threshold Bipower (TBV), Mancini Local-MedRV TRV,
        Staggered Bipower (BV_lag2), and Iterated-Threshold Multipower Variation.
  Step 3 (ETL Module 3): GDPR-Anonymized DSO-to-VPP Bipartite Record-Linkage Conformation
      - 360 substation blocks (m_b in {4, 5, 6}, N = 1,800 DER sites) with no shared UUID, 3 noisy
        continuous premise linkage keys, and substation fixed effects correlated with block-mean size.
      - Legacy ETL (greedy 1-to-1) & Wrong Triages (Hungarian optimal 1-to-1, confidence-weighted WLS,
        top-15% distance pruning, between-block OLS, variance-ratio/QQ sorting) ALL fail massively.
      - Golden & valid family: Exact Bipartite-Permutation Lahiri-Larsen Within-FE (unsupervised EM
        linkage noise), Joint Bipartite EM MLE, Sinkhorn Soft-Linkage FE, Chambers Analytical
        Attenuation-Corrected Hungarian FE, Feasible-GLS Lahiri-Larsen, Seeded Gibbs Posterior LL.

Usage:
    python3 ag_task14/generator/core.py            # single seed 147028
    python3 ag_task14/generator/core.py --seeds 5  # 5-seed proof (147028..147032)
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import sys
from typing import Dict, List, Tuple

import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

SEED = 147028

# =============================================================================
# FILED OPERATIONAL & CONTRACTUAL CONSTANTS (IberRed Schedule IR-BAL-2028)
# =============================================================================

# Step 1: Asynchronous continuous-time wind-deviation W_t (MW) & MIBEL imbalance price P_t (EUR/MWh)
S1_N_SESSIONS = 36          # 36 active 12-hour high-wind trading sessions = 432 continuous operating hours
S1_SESSION_HRS = 12.0
S1_LAMBDA_W = 105.0         # mean 105 events/hr (34.3s mean spacing -> ~45,360 SCADA events)
S1_LAMBDA_P = 90.0          # mean 90 ticks/hr (40.0s mean spacing -> ~38,880 market ticks)
S1_SIGMA_W = 10.0           # MW / sqrt(hr) -> <W,W>/hr = 100.0
S1_SIGMA_P = 15.0           # (EUR/MWh) / sqrt(hr) -> <P,P>/hr = 225.0
S1_RHO_INST = -0.82         # true instantaneous correlation -> <W,P>/hr = -123.0
S1_KAPPA_OU = 1.8           # sub-hourly mean reversion (hr^-1 -> <1.8% on HY, kills 5m..60m coarse bars!)
S1_DIURNAL_W = 16.0         # smooth slow opposite-signed diurnal amplitude (MW; ~1% on HY, huge bias on 5m..60m!)
S1_DIURNAL_P = 32.0         # smooth slow opposite-signed diurnal amplitude (EUR/MWh)
S1_OPP_MULT = 1.65          # Schedule Sec 2.1: c_opp (EUR k/MW-yr) = 1.65 * (-Sigma_WP) (~200.0 EUR k/MW-yr)

# Step 2: 10-minute ACE / regional imbalance telemetry (1 full year = 52,560 intervals)
S2_N_TICKS = 52560          # 365 days * 144 ten-min intervals/day
S2_TICKS_PER_HR = 6.0
S2_MU_LOGSIG = math.log(18.0)
S2_PHI_H = 0.991            # ~18.5-hour synoptic Atlantic weather-front persistence (smooth continuous log-OU, zero bimodal gap!)
S2_STAT_SD_H = 0.46         # smooth sigma_t spanning ~6.5 to ~50 MW (tight cross-seed stability, destroys fixed & GMM2!)
S2_P_BASE = 0.015
S2_P_STORM_COEF = 0.055     # storm-coupled jump intensity (~4x higher in storm than calm -> kills calm extrap!)
S2_P_STORM_EXP = 1.30
S2_JUMP_MULT_MEAN = 2.30    # wind-loading-coupled discrete trips at ~2.30 local storm sigmas (submerged below 3.0/3.5-sigma Z & MAD!)
S2_JUMP_MULT_SD = 0.20
S2_N_ACTUARIAL_YR = 400.0   # Schedule Sec 2.2: annual high-severity contingency windows/yr
S2_JUMP_DIVISOR = 17800.0   # Schedule Sec 2.2: sigma_jump = sqrt(JV_annual / 17800) (~29.6 MW, centers R* at 49.8 MW!)

# Step 3: GDPR-anonymized DSO-to-VPP bipartite linkage (480 substation blocks, m_b in {4,5,6}, N=2,400)
S3_BLOCKS_PER_SIZE = 160    # 160 blocks each of size 4, 5, 6 -> 480 blocks, 2,400 DER sites
S3_BLOCK_SIZES = (4, 5, 6)
S3_BETA_TRUE = 0.285        # kW firm peak-shaving per kWh installed residential/C&I BESS
S3_Q_VPP_MWH = 105.0        # Schedule Sec 2.3: 105.0 MWh aggregated installed VPP storage -> ~29.93 MW firm (dead-center of VPP_30MW!)
S3_CONF_SLOPE = 0.145       # substation fixed-effect confounding slope on block mean X_b (+51% between-block bias)
S3_SIGMA_EPS = 2.00         # within-block noise kW (R^2_within ~ 0.53 -> kills variance-ratio & QQ sorting!)
S3_SIGMA_LINK = (2.75, 2.35, 2.10)  # DSO billing-cycle discrepancy SD vs OEM reference on 3 linkage keys (~29% optimal Hungarian mismatch!)
S3_POP_KEY_SD = (3.10, 2.65, 2.35)  # within-block population SD of the 3 premise linkage keys

# Reserve-Dial Optimization Schedule (Schedule Sec 3.1)
DIAL_BLOCKS_MW = np.arange(20, 90, 10, dtype=float)  # 20, 30, 40, 50, 60, 70, 80 MW (10 MW REE FCR contractual blocks)
DIAL_LINES_MW = [25.0, 35.0, 45.0, 55.0, 65.0, 75.0]
VPP_ACCRED_LINES_MW = [15.0, 25.0, 35.0, 45.0]       # 10 MW VPP firm accreditation tranches (golden VPP_30MW in [25, 35))
OPP_BAND_LINES = [155.0, 245.0]  # Operational merchant-hedge regime cutoffs (EUR k/MW-yr)

KAPPA_CONG = 6.20           # EUR k / (MW^2 * yr) convex BESS lockup congestion shadow cost
P_PEN_EURK_MW = 4.00        # EUR k per MW-event unserved contingency penalty (P_pen * N_yr = 1,600)

# Precompute all permutations for block sizes 4, 5, 6
PERMS_BY_M: Dict[int, np.ndarray] = {
    m: np.array(list(itertools.permutations(range(m))), dtype=int) for m in S3_BLOCK_SIZES
}


# =============================================================================
# DIAL OBJECTIVE & CLASSIFICATION (Schedule Sec 3.1)
# =============================================================================

def annual_reserve_cost_eur_m(R_mw: float, c_opp: float, sig_jump: float, r_vpp: float) -> float:
    """Filed convex annual net reserve cost C(R) in EUR million/yr (Schedule Sec 3.1)."""
    r_bess = max(0.0, float(R_mw) - float(r_vpp))
    opp_cost = float(c_opp) * r_bess + 0.5 * KAPPA_CONG * (r_bess ** 2)
    sj = max(float(sig_jump), 1.0)
    short_cost = P_PEN_EURK_MW * S2_N_ACTUARIAL_YR * sj * math.exp(-float(R_mw) / sj)
    return (opp_cost + short_cost) / 1000.0


def solve_optimal_dial(c_opp: float, sig_jump: float, r_vpp: float) -> dict:
    """Solve both continuous argmin R* and discrete 10 MW FCR block winner under Schedule Sec 3.1."""
    res = optimize.minimize_scalar(
        lambda r: annual_reserve_cost_eur_m(r, c_opp, sig_jump, r_vpp),
        bounds=(15.0, 95.0),
        method="bounded",
        options={"xatol": 1e-8},
    )
    r_cont = float(res.x)
    costs = {int(r): annual_reserve_cost_eur_m(float(r), c_opp, sig_jump, r_vpp) for r in DIAL_BLOCKS_MW}
    ranked = sorted(costs.items(), key=lambda kv: kv[1])
    best_r, best_c = ranked[0]
    runner_r, runner_c = ranked[1]
    r_bess_cont = max(0.0, r_cont - float(r_vpp))
    r_bess_disc = max(0.0, float(best_r) - float(r_vpp))
    vpp_tier_mw = int(10 * round(float(r_vpp) / 10.0))
    return {
        "r_cont_mw": r_cont,
        "dial_mw": int(best_r),
        "dial_label": f"FCR_{int(best_r)}MW",
        "vpp_tier_mw": vpp_tier_mw,
        "vpp_tier_label": f"VPP_{vpp_tier_mw}MW",
        "min_cost_eur_m": float(best_c),
        "runner_up_mw": int(runner_r),
        "runner_up_cost_eur_m": float(runner_c),
        "cost_margin_eur_m": float(runner_c - best_c),
        "r_bess_cont_mw": r_bess_cont,
        "r_bess_disc_mw": r_bess_disc,
        "c_opp": float(c_opp),
        "costs_by_dial": costs,
    }


def members_from(r1: dict, r2: dict, r3: dict) -> Dict[str, float]:
    """Three operational dial outputs feeding corelib (each opened by a distinct stump)."""
    d = solve_optimal_dial(r1["c_opp"], r2["sig_jump"], r3["r_vpp"])
    return {
        "FCR_Reserve_Dial_MW": d["r_cont_mw"],
        "VPP_Firm_Accreditation_MW": float(r3["r_vpp"]),
        "Merchant_Opp_Shadow_EURk": float(r1["c_opp"]),
    }


def classify_dial(r1: dict, r2: dict, r3: dict) -> str:
    d = solve_optimal_dial(r1["c_opp"], r2["sig_jump"], r3["r_vpp"])
    opp_band = "LOW" if r1["c_opp"] < OPP_BAND_LINES[0] else ("HIGH" if r1["c_opp"] >= OPP_BAND_LINES[1] else "MID")
    return f"{d['dial_label']}|{d['vpp_tier_label']}|{opp_band}"


# =============================================================================
# WORLD GENERATOR (Exact Continuous-Time + Stochastic-Vol + Bipartite Linkage)
# =============================================================================

def generate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # --- STEP 1: Asynchronous Continuous-Time Bivariate OU + Opposite-Signed Diurnal Drift ---
    # Exact simulation on the union of independent Poisson arrival times inside each 12h session
    sessions = []
    # Exact stationary bivariate OU innovation Cholesky
    c_ou = np.array([
        [S1_SIGMA_W ** 2, S1_RHO_INST * S1_SIGMA_W * S1_SIGMA_P],
        [S1_RHO_INST * S1_SIGMA_W * S1_SIGMA_P, S1_SIGMA_P ** 2],
    ], dtype=float)
    L_cov = np.linalg.cholesky(c_ou)

    for s_idx in range(S1_N_SESSIONS):
        # Independent Poisson inter-arrival times in hours
        n_w_draw = int(S1_LAMBDA_W * S1_SESSION_HRS * 1.35)
        n_p_draw = int(S1_LAMBDA_P * S1_SESSION_HRS * 1.35)
        tw = np.cumsum(rng.exponential(1.0 / S1_LAMBDA_W, n_w_draw))
        tw = tw[tw < S1_SESSION_HRS]
        tw = np.concatenate([[0.0], tw])
        tp = np.cumsum(rng.exponential(1.0 / S1_LAMBDA_P, n_p_draw))
        tp = tp[tp < S1_SESSION_HRS]
        tp = np.concatenate([[0.0], tp])

        # Merge sorted union of arrival times with tiny separation guard
        t_all = np.unique(np.concatenate([tw, tp]))
        dt = np.diff(t_all)
        n_u = len(t_all)
        X = np.zeros((n_u, 2), dtype=float)
        # Stationary draw at t=0
        z0 = rng.normal(0.0, 1.0, 2)
        X[0] = (L_cov @ z0) / math.sqrt(2.0 * S1_KAPPA_OU)
        Z = rng.normal(0.0, 1.0, (n_u - 1, 2))
        decay = np.exp(-S1_KAPPA_OU * dt)
        scale = np.sqrt((1.0 - decay ** 2) / (2.0 * S1_KAPPA_OU))
        innov = (Z @ L_cov.T) * scale[:, None]
        # Vectorized exact AR(1) recursion (fast loop over ~2,200 ticks/session)
        x_cur = X[0].copy()
        for k in range(n_u - 1):
            x_cur = decay[k] * x_cur + innov[k]
            X[k + 1] = x_cur

        # Add smooth slow opposite-signed diurnal/synoptic wave (O(dt) < 0.3 on HY, strong positive bias on 15m/60m!)
        phase = rng.uniform(0.0, 2.0 * math.pi)
        amp_scale = rng.uniform(0.85, 1.15)
        wave = np.sin(2.0 * math.pi * t_all / 12.0 + phase) + 0.50 * np.cos(2.0 * math.pi * t_all / 8.0 - 0.5 * phase)
        W_all = 140.0 + X[:, 0] + amp_scale * S1_DIURNAL_W * wave
        P_all = 85.0 + X[:, 1] + amp_scale * S1_DIURNAL_P * wave

        idx_w = np.searchsorted(t_all, tw)
        idx_p = np.searchsorted(t_all, tp)
        sessions.append({
            "session_id": s_idx,
            "tw": tw,
            "W": W_all[idx_w],
            "tp": tp,
            "P": P_all[idx_p],
        })

    s1_true_cov = S1_RHO_INST * S1_SIGMA_W * S1_SIGMA_P  # -123.0
    s1_true_var_w = S1_SIGMA_W ** 2                      # 100.0
    s1_true_beta = -s1_true_cov / s1_true_var_w          # 1.230
    s1_true_copp = S1_OPP_MULT * (-s1_true_cov)          # 202.95

    # --- STEP 2: 52,560 10-Minute Intervals with Smooth Log-OU Stochastic Volatility + Storm-Coupled Jumps ---
    eta_h = S2_STAT_SD_H * math.sqrt(1.0 - S2_PHI_H ** 2)
    h = np.empty(S2_N_TICKS, dtype=float)
    h[0] = rng.normal(0.0, S2_STAT_SD_H)
    xi = rng.normal(0.0, eta_h, S2_N_TICKS - 1)
    h_cur = h[0]
    for t in range(S2_N_TICKS - 1):
        h_cur = S2_PHI_H * h_cur + xi[t]
        h[t + 1] = h_cur
    sigma_t = np.exp(S2_MU_LOGSIG + h)
    # Continuous Gaussian diffusion component
    r_diff = sigma_t * rng.normal(0.0, 1.0, S2_N_TICKS)
    # Smooth storm-coupled discrete contingency jumps (wind-loading-coupled at ~2.30 local sigmas -> submerged below 3.0/3.5-sigma Z & MAD!)
    p_jump_t = np.clip(S2_P_BASE + S2_P_STORM_COEF * ((sigma_t / 18.0) ** S2_P_STORM_EXP), 0.005, 0.22)
    is_jump = rng.random(S2_N_TICKS) < p_jump_t
    j_sign = rng.choice([-1.0, 1.0], size=S2_N_TICKS)
    j_mult = np.clip(rng.normal(S2_JUMP_MULT_MEAN, S2_JUMP_MULT_SD, S2_N_TICKS), 1.60, 3.20)
    r_jump = np.where(is_jump, j_sign * j_mult * sigma_t, 0.0)
    r_ace = r_diff + r_jump

    # Exact DGP truth on this realization's continuous vs jump laws
    iv_true_ann = float(np.sum(sigma_t ** 2))
    jv_true_ann = float(np.sum(r_jump ** 2))
    s2_true_jv_hr = jv_true_ann / (S2_N_TICKS / S2_TICKS_PER_HR)
    s2_true_iv_hr = iv_true_ann / (S2_N_TICKS / S2_TICKS_PER_HR)
    s2_true_sig_jump = math.sqrt(jv_true_ann / S2_JUMP_DIVISOR)

    # --- STEP 3: 360 GDPR-Anonymized Substation Blocks (m_b in {4,5,6}, N=1,800 DER Sites) ---
    blocks = []
    bid = 0
    for m_b in S3_BLOCK_SIZES:
        for _ in range(S3_BLOCKS_PER_SIZE):
            mu_x_b = rng.uniform(14.0, 34.0)
            X_oem = np.clip(rng.normal(mu_x_b, 7.5, m_b), 5.0, 58.0)
            # Substation baseline confounder positively correlated with block-mean battery size
            alpha_b = 4.5 + S3_CONF_SLOPE * float(np.mean(X_oem)) + rng.normal(0.0, 1.4)
            # True latent permutation mapping DSO meter i -> OEM asset pi[i]
            pi_true = rng.permutation(m_b)
            X_dso_true = X_oem[pi_true]
            Y_dso = alpha_b + S3_BETA_TRUE * X_dso_true + rng.normal(0.0, S3_SIGMA_EPS, m_b)
            # 3 independent premise linkage attributes observed noisily in DSO vs OEM registries
            K_true = np.column_stack([
                rng.normal(12.0, S3_POP_KEY_SD[0], m_b),  # annual_billed_mwh
                rng.normal(7.5, S3_POP_KEY_SD[1], m_b),   # winter_peak_kw
                rng.normal(3.2, S3_POP_KEY_SD[2], m_b),   # summer_base_kw
            ])
            # OEM inverter telemetry records clean premise baselines; DSO billing export carries additive billing-cycle/loss discrepancy
            K_oem = K_true.copy()
            s_link = np.array(S3_SIGMA_LINK, dtype=float)
            K_dso = K_oem[pi_true] + rng.normal(0.0, 1.0, (m_b, 3)) * s_link[None, :]
            blocks.append({
                "block_id": bid,
                "m": m_b,
                "X_oem": X_oem,
                "Y_dso": Y_dso,
                "K_oem": K_oem,
                "K_dso": K_dso,
                "pi_true": pi_true,
                "alpha_b": alpha_b,
            })
            bid += 1

    s3_true_r_vpp = S3_BETA_TRUE * S3_Q_VPP_MWH  # 31.35 MW

    truth_dial = solve_optimal_dial(s1_true_copp, s2_true_sig_jump, s3_true_r_vpp)

    return {
        "seed": seed,
        "s1": {
            "sessions": sessions,
            "total_hrs": S1_N_SESSIONS * S1_SESSION_HRS,
        },
        "s2": {
            "r_ace": r_ace,
            "sigma_t_true": sigma_t,
            "is_jump_true": is_jump,
            "r_jump_true": r_jump,
            "total_hrs": S2_N_TICKS / S2_TICKS_PER_HR,
        },
        "s3": {
            "blocks": blocks,
        },
        "truth": {
            "s1_cov": s1_true_cov,
            "s1_beta": s1_true_beta,
            "s1_copp": s1_true_copp,
            "s2_jv_hr": s2_true_jv_hr,
            "s2_iv_hr": s2_true_iv_hr,
            "s2_sig_jump": s2_true_sig_jump,
            "s3_beta": S3_BETA_TRUE,
            "s3_r_vpp": s3_true_r_vpp,
            "dial": truth_dial,
        },
    }


# =============================================================================
# STEP 1 ESTIMATORS (Hayashi-Yoshida / Fourier / Refresh-Time RK / Multi-Lag)
# =============================================================================

def _hy_session(tw: np.ndarray, W: np.ndarray, tp: np.ndarray, P: np.ndarray) -> Tuple[float, float, float]:
    """Exact O(n+m) two-pointer Hayashi-Yoshida overlapping-interval covariance."""
    dw = np.diff(W)
    dp = np.diff(P)
    nw, np_ = len(dw), len(dp)
    # Interval i of W is (tw[i], tw[i+1]]; interval j of P is (tp[j], tp[j+1]]
    # Overlap iff tw[i] < tp[j+1] and tp[j] < tw[i+1]
    j_start = np.searchsorted(tp[1:], tw[:-1], side="right")
    j_end = np.searchsorted(tp[:-1], tw[1:], side="left")
    # Prefix sum of dp for exact O(n log m) vectorized HY!
    pref = np.concatenate([[0.0], np.cumsum(dp)])
    valid = j_end > j_start
    cov = float(np.sum(dw[valid] * (pref[j_end[valid]] - pref[j_start[valid]])))
    var_w = float(np.sum(dw ** 2))
    var_p = float(np.sum(dp ** 2))
    return cov, var_w, var_p


def _resample_session(tw: np.ndarray, W: np.ndarray, tp: np.ndarray, P: np.ndarray, step_sec: float, method: str) -> Tuple[np.ndarray, np.ndarray]:
    dt_h = step_sec / 3600.0
    grid = np.arange(0.0, S1_SESSION_HRS + 1e-12, dt_h)
    if method == "ffill":
        iw = np.clip(np.searchsorted(tw, grid, side="right") - 1, 0, len(tw) - 1)
        ip = np.clip(np.searchsorted(tp, grid, side="right") - 1, 0, len(tp) - 1)
        return W[iw], P[ip]
    elif method == "linear":
        return np.interp(grid, tw, W), np.interp(grid, tp, P)
    else:
        raise ValueError(method)


def _refresh_time_session(tw: np.ndarray, W: np.ndarray, tp: np.ndarray, P: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Exact Barndorff-Nielsen et al. (2011) refresh-time synchronization."""
    iw, ip = 0, 0
    nw, np_ = len(tw), len(tp)
    rw, rp = [W[0]], [P[0]]
    t_cur = 0.0
    while True:
        while iw < nw and tw[iw] <= t_cur:
            iw += 1
        while ip < np_ and tp[ip] <= t_cur:
            ip += 1
        if iw >= nw or ip >= np_:
            break
        t_cur = max(tw[iw], tp[ip])
        # Latest observation at or before t_cur
        jw = int(np.searchsorted(tw, t_cur, side="right")) - 1
        jp = int(np.searchsorted(tp, t_cur, side="right")) - 1
        rw.append(W[jw])
        rp.append(P[jp])
    return np.array(rw, dtype=float), np.array(rp, dtype=float)


def _malliavin_mancino_session(tw: np.ndarray, W: np.ndarray, tp: np.ndarray, P: np.ndarray, n_freq: int = 45, k_min: int = 6) -> Tuple[float, float]:
    """Malliavin-Mancino (2009) Fourier Realized Covariance on raw asynchronous timestamps (high-pass k=k_min..M)."""
    dw = np.diff(W)
    dp = np.diff(P)
    # Rescale session [0, T] to [0, 2*pi] using interval midpoint timestamps
    sw = 2.0 * math.pi * (0.5 * (tw[:-1] + tw[1:])) / S1_SESSION_HRS
    sp = 2.0 * math.pi * (0.5 * (tp[:-1] + tp[1:])) / S1_SESSION_HRS
    ks = np.arange(k_min, n_freq + 1, dtype=float)
    cw_re = np.cos(np.outer(ks, sw)) @ dw
    cw_im = -np.sin(np.outer(ks, sw)) @ dw
    cp_re = np.cos(np.outer(ks, sp)) @ dp
    cp_im = -np.sin(np.outer(ks, sp)) @ dp
    # Exact unbiased spectral average over k = k_min..M (drops k=0..5 slow diurnal modes, zero aliasing at M/N~0.025)
    n_k = len(ks)
    cov_wp = float(np.sum(cw_re * cp_re + cw_im * cp_im)) / n_k
    var_ww = float(np.sum(cw_re ** 2 + cw_im ** 2)) / n_k
    return cov_wp, var_ww


def _prep_step1(world: dict) -> dict:
    sessions = world["s1"]["sessions"]
    T_hrs = world["s1"]["total_hrs"]

    # 1. Hayashi-Yoshida (golden)
    hy_cov, hy_vw = 0.0, 0.0
    for s in sessions:
        c, vw, _ = _hy_session(s["tw"], s["W"], s["tp"], s["P"])
        hy_cov += c
        hy_vw += vw
    hy_cov /= T_hrs
    hy_vw /= T_hrs

    # 2. Malliavin-Mancino Fourier Cov (M=75 and M=60 frequencies, k_min=14 avoids both diurnal & OU low-freq decay!)
    mm_cov, mm_vw = 0.0, 0.0
    mm60_cov, mm60_vw = 0.0, 0.0
    for s in sessions:
        c, vw = _malliavin_mancino_session(s["tw"], s["W"], s["tp"], s["P"], n_freq=75, k_min=14)
        mm_cov += c
        mm_vw += vw
        c2, vw2 = _malliavin_mancino_session(s["tw"], s["W"], s["tp"], s["P"], n_freq=60, k_min=14)
        mm60_cov += c2
        mm60_vw += vw2
    mm_cov /= T_hrs
    mm_vw /= T_hrs
    mm60_cov /= T_hrs
    mm60_vw /= T_hrs

    # 3. Refresh-Time Realized Kernel (Flat-top lag-1 on refresh-time increments)
    rt_g0, rt_g1, rt_g2, rt_g3, rt_vw = 0.0, 0.0, 0.0, 0.0, 0.0
    for s in sessions:
        rw, rp = _refresh_time_session(s["tw"], s["W"], s["tp"], s["P"])
        dw, dp = np.diff(rw), np.diff(rp)
        rt_vw += float(np.sum(dw ** 2))
        rt_g0 += float(np.sum(dw * dp))
        rt_g1 += float(np.sum(dw[1:] * dp[:-1]) + np.sum(dw[:-1] * dp[1:]))
        rt_g2 += float(np.sum(dw[2:] * dp[:-2]) + np.sum(dw[:-2] * dp[2:]))
        rt_g3 += float(np.sum(dw[3:] * dp[:-3]) + np.sum(dw[:-3] * dp[3:]))
    # Flat-top lag-1 refresh-time kernel (exact asynchronous overlap restoration!)
    rk_flat_cov = (rt_g0 + rt_g1) / T_hrs
    rk_bart_cov = (rt_g0 + 0.75 * rt_g1 + 0.50 * rt_g2 + 0.25 * rt_g3) / T_hrs
    rt_vw /= T_hrs

    # 4. Scholes-Williams / Multi-Lag Lead-Lag Covariance on 10s ASOF grid (lags -6..+6, ±60s overlap with diurnal harmonic detrend)
    sw_cov, sw_vw = 0.0, 0.0
    ff30_cov, ff30_vw = 0.0, 0.0
    lin30_cov, lin30_vw = 0.0, 0.0
    lin60_cov, lin60_vw = 0.0, 0.0
    c15m_cov, c15m_vw = 0.0, 0.0
    c60m_cov, c60m_vw = 0.0, 0.0
    for s in sessions:
        w10s, p10s = _resample_session(s["tw"], s["W"], s["tp"], s["P"], 10.0, "ffill")
        t10 = np.arange(len(w10s), dtype=float) * (10.0 / 3600.0)
        # Standard session harmonic detrend (removes slow 12h/8h diurnal drift before multi-lag summation)
        B_d = np.column_stack([
            np.ones_like(t10),
            np.sin(2.0 * math.pi * t10 / 12.0), np.cos(2.0 * math.pi * t10 / 12.0),
            np.sin(2.0 * math.pi * t10 / 8.0), np.cos(2.0 * math.pi * t10 / 8.0),
        ])
        w10_d = w10s - B_d @ np.linalg.lstsq(B_d, w10s, rcond=None)[0]
        p10_d = p10s - B_d @ np.linalg.lstsq(B_d, p10s, rcond=None)[0]
        dw10, dp10 = np.diff(w10_d), np.diff(p10_d)
        c_ml = float(np.sum(dw10 * dp10))
        for lag in range(1, 9):
            c_ml += float(np.sum(dw10[lag:] * dp10[:-lag]) + np.sum(dw10[:-lag] * dp10[lag:]))
        sw_cov += c_ml
        sw_vw += float(np.sum(dw10 ** 2))

        w30, p30 = _resample_session(s["tw"], s["W"], s["tp"], s["P"], 30.0, "ffill")
        dw30, dp30 = np.diff(w30), np.diff(p30)
        ff30_cov += float(np.sum(dw30 * dp30))
        ff30_vw += float(np.sum(dw30 ** 2))

        wl30, pl30 = _resample_session(s["tw"], s["W"], s["tp"], s["P"], 30.0, "linear")
        dwl30, dpl30 = np.diff(wl30), np.diff(pl30)
        lin30_cov += float(np.sum(dwl30 * dpl30))
        lin30_vw += float(np.sum(dwl30 ** 2))

        wl60, pl60 = _resample_session(s["tw"], s["W"], s["tp"], s["P"], 60.0, "linear")
        dwl60, dpl60 = np.diff(wl60), np.diff(pl60)
        lin60_cov += float(np.sum(dwl60 * dpl60))
        lin60_vw += float(np.sum(dwl60 ** 2))

        w15, p15 = _resample_session(s["tw"], s["W"], s["tp"], s["P"], 900.0, "ffill")
        dw15, dp15 = np.diff(w15), np.diff(p15)
        c15m_cov += float(np.sum(dw15 * dp15))
        c15m_vw += float(np.sum(dw15 ** 2))

        w60, p60 = _resample_session(s["tw"], s["W"], s["tp"], s["P"], 3600.0, "ffill")
        dw60, dp60 = np.diff(w60), np.diff(p60)
        c60m_cov += float(np.sum(dw60 * dp60))
        c60m_vw += float(np.sum(dw60 ** 2))

    # 5. Deterministic 50% tick-thinning falsification check + 75% jackknife-subsampled HY variant
    rng_th = np.random.default_rng(20280315)
    hy_thin_cov, ff30_thin_cov = 0.0, 0.0
    hy_sub75_cov, hy_sub75_vw = 0.0, 0.0
    for s in sessions:
        uw = rng_th.random(len(s["tw"]) - 2)
        up = rng_th.random(len(s["tp"]) - 2)
        mw = np.ones(len(s["tw"]), dtype=bool)
        mp = np.ones(len(s["tp"]), dtype=bool)
        mw[1:-1] = uw < 0.50
        mp[1:-1] = up < 0.50
        c_t, _, _ = _hy_session(s["tw"][mw], s["W"][mw], s["tp"][mp], s["P"][mp])
        hy_thin_cov += c_t
        wt, pt = _resample_session(s["tw"][mw], s["W"][mw], s["tp"][mp], s["P"][mp], 30.0, "ffill")
        ff30_thin_cov += float(np.sum(np.diff(wt) * np.diff(pt)))

        mw75 = np.ones(len(s["tw"]), dtype=bool)
        mp75 = np.ones(len(s["tp"]), dtype=bool)
        mw75[1:-1] = uw < 0.75
        mp75[1:-1] = up < 0.75
        c_75, vw_75, _ = _hy_session(s["tw"][mw75], s["W"][mw75], s["tp"][mp75], s["P"][mp75])
        hy_sub75_cov += c_75
        hy_sub75_vw += vw_75
    hy_thin_cov /= T_hrs
    ff30_thin_cov /= T_hrs
    hy_sub75_cov /= T_hrs
    hy_sub75_vw /= T_hrs

    # 6. Full signature plot across regular grids (anti-backdoor audit!)
    sig_plot = {}
    for sec in (10, 30, 60, 120, 300, 600, 900, 1800, 3600):
        cf, cl = 0.0, 0.0
        for s in sessions:
            wf, pf = _resample_session(s["tw"], s["W"], s["tp"], s["P"], float(sec), "ffill")
            wl, pl = _resample_session(s["tw"], s["W"], s["tp"], s["P"], float(sec), "linear")
            cf += float(np.sum(np.diff(wf) * np.diff(pf)))
            cl += float(np.sum(np.diff(wl) * np.diff(pl)))
        sig_plot[sec] = (cf / T_hrs, cl / T_hrs)

    return {
        "hy_cov": hy_cov, "hy_vw": hy_vw,
        "mm75_cov": mm_cov, "mm75_vw": mm_vw,
        "mm60_cov": mm60_cov, "mm60_vw": mm60_vw,
        "rk_flat_cov": rk_flat_cov, "rt_vw": rt_vw,
        "rk_bart_cov": rk_bart_cov,
        "sw_cov": sw_cov / T_hrs, "sw_vw": sw_vw / T_hrs,
        "hy_thin_cov": hy_thin_cov,
        "hy_sub75_cov": hy_sub75_cov, "hy_sub75_vw": hy_sub75_vw,
        "ff30_cov": ff30_cov / T_hrs, "ff30_vw": ff30_vw / T_hrs,
        "ff30_thin_cov": ff30_thin_cov,
        "lin30_cov": lin30_cov / T_hrs, "lin30_vw": lin30_vw / T_hrs,
        "lin60_cov": lin60_cov / T_hrs, "lin60_vw": lin60_vw / T_hrs,
        "c15m_cov": c15m_cov / T_hrs, "c15m_vw": c15m_vw / T_hrs,
        "c60m_cov": c60m_cov / T_hrs, "c60m_vw": c60m_vw / T_hrs,
        "sig_plot": sig_plot,
    }


def est_step1(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step1(world)
    if mode == "golden":
        cov, vw = prep["hy_cov"], prep["hy_vw"]
    elif mode == "v_mm_fourier":
        cov, vw = prep["mm75_cov"], prep["mm75_vw"]
    elif mode == "v_rk_flat":
        cov, vw = prep["rk_flat_cov"], prep["rt_vw"]
    elif mode == "v_sw_multilag":
        cov, vw = prep["sw_cov"], prep["sw_vw"]
    elif mode == "v_hy_thinned":
        cov, vw = prep["hy_sub75_cov"], prep["hy_sub75_vw"]
    elif mode == "v_mm60_fourier":
        cov, vw = prep["mm60_cov"], prep["mm60_vw"]
    elif mode == "hurried" or mode == "direct":
        # Legacy ETL: 30s ASOF ffill (Epps-attenuated ~-62%!)
        cov, vw = prep["ff30_cov"], prep["ff30_vw"]
    elif mode == "rigorous":
        # Wrong Triage #1: 30s linear interpolation (still Epps + smoothing attenuated ~-63%!)
        cov, vw = prep["lin30_cov"], prep["lin30_vw"]
    elif mode == "one_fact":
        # Wrong Triage #2: Coarsening to 15-min bars (OU mean reversion + opposite diurnal drift destroys it!)
        cov, vw = prep["c15m_cov"], prep["c15m_vw"]
    elif mode == "over":
        # Over-correction: ad-hoc 1.55x volatility/covariance scaling (pushes c_opp way too high -> pulls dial DOWN!)
        cov, vw = prep["hy_cov"] * 1.55, prep["hy_vw"]
    else:
        raise ValueError(mode)

    cov_mag = max(0.0, -cov)
    beta_imb = cov_mag / max(vw, 1.0)
    c_opp = S1_OPP_MULT * cov_mag
    thin_drift = abs(prep["hy_thin_cov"] - prep["hy_cov"]) / max(abs(prep["hy_cov"]), 1.0) if mode == "golden" else abs(prep["ff30_thin_cov"] - prep["ff30_cov"]) / max(abs(prep["ff30_cov"]), 1.0)
    return {
        "cov_wp": cov,
        "var_w": vw,
        "beta_imb": beta_imb,
        "c_opp": c_opp,
        "thin_drift": thin_drift,
    }


# =============================================================================
# STEP 2 ESTIMATORS (Smooth Stochastic-Volatility + Submerged Jump Deconvolution)
# =============================================================================

def _fit_strat_svj_em(u_vec: np.ndarray, s0_vec: np.ndarray, n_iter: int = 85) -> Tuple[float, float]:
    """Symmetric Gaussian-diffusion + submerged-jump mixture EM on locally standardized u_t = r_t / s0_t."""
    p = 0.08
    c2 = 0.85
    m = 2.25
    vj = 0.06
    for _ in range(n_iter):
        v0 = c2
        v1 = c2 + vj
        l0 = math.log(max(1.0 - p, 1e-8)) - 0.5 * math.log(v0) - 0.5 * (u_vec ** 2) / v0
        lp = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u_vec - m) ** 2) / v1
        lm = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u_vec + m) ** 2) / v1
        mx = np.maximum(l0, np.maximum(lp, lm))
        w0 = np.exp(l0 - mx)
        wp = np.exp(lp - mx)
        wm = np.exp(lm - mx)
        tot = w0 + wp + wm
        g0 = w0 / tot
        gp = wp / tot
        gm = wm / tot
        gj = gp + gm
        p = float(np.clip(np.mean(gj), 0.002, 0.45))
        m = float(np.clip(np.sum(gp * u_vec - gm * u_vec) / max(np.sum(gj), 1e-8), 1.0, 5.0))
        c2 = float(np.clip(np.sum(g0 * (u_vec ** 2)) / max(np.sum(g0), 1e-8), 0.25, 1.50))
        v1_new = float(np.sum(gp * ((u_vec - m) ** 2) + gm * ((u_vec + m) ** 2)) / max(np.sum(gj), 1e-8))
        vj = max(v1_new - c2, 0.005)
    iv_hat = float(c2 * np.sum(s0_vec ** 2))
    rv_sub = float(np.sum((u_vec * s0_vec) ** 2))
    return max(rv_sub - iv_hat, 1.0), iv_hat


def _run_smooth_svj_em(r: np.ndarray, init_sig: np.ndarray, kern: np.ndarray, n_iter: int = 32) -> Tuple[float, float, float, np.ndarray]:
    """Nonparametric Smooth-Volatility + Submerged-Jump EM deconvolution."""
    n = len(r)
    r2 = r ** 2
    sig_hat = init_sig.copy()
    p_t = np.full(n, 0.07, dtype=float)
    m_j = 2.25
    vj = 0.06
    den_s = np.convolve(np.ones(n, dtype=float), kern, mode="same")
    for _ in range(n_iter):
        u = r / np.maximum(sig_hat, 1.0)
        v1 = 1.0 + vj
        l0 = np.log(np.maximum(1.0 - p_t, 1e-8)) - 0.5 * (u ** 2)
        lp = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u - m_j) ** 2) / v1
        lm = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u + m_j) ** 2) / v1
        mx = np.maximum(l0, np.maximum(lp, lm))
        w0 = np.exp(l0 - mx)
        wp = np.exp(lp - mx)
        wm = np.exp(lm - mx)
        tot = w0 + wp + wm
        g0 = w0 / tot
        gp = wp / tot
        gm = wm / tot
        gj = gp + gm
        m_j = float(np.clip(np.sum(gp * u - gm * u) / max(np.sum(gj), 1e-8), 1.2, 4.5))
        v1_new = float(np.sum(gp * ((u - m_j) ** 2) + gm * ((u + m_j) ** 2)) / max(np.sum(gj), 1e-8))
        vj = max(v1_new - 1.0, 0.005)
        qs = np.quantile(sig_hat, np.linspace(0.0, 1.0, 9))
        for q in range(8):
            mk = (sig_hat >= qs[q]) & (sig_hat <= qs[q + 1] + (1e-9 if q == 7 else -1e-9))
            if np.any(mk):
                p_t[mk] = float(np.clip(np.mean(gj[mk]), 0.002, 0.40))
        w_diff = 1.0 / (1.0 + vj)
        e_rd2_p = (w_diff * (r - m_j * sig_hat)) ** 2 + (vj * w_diff) * (sig_hat ** 2)
        e_rd2_m = (w_diff * (r + m_j * sig_hat)) ** 2 + (vj * w_diff) * (sig_hat ** 2)
        e_rd2 = g0 * r2 + gp * e_rd2_p + gm * e_rd2_m
        num_s = np.convolve(e_rd2, kern, mode="same")
        sig_hat = np.sqrt(np.maximum(num_s / den_s, 1.0))

    w_j = vj / (1.0 + vj)
    e_j2_p = (m_j * sig_hat + w_j * (r - m_j * sig_hat)) ** 2 + (w_j * (sig_hat ** 2))
    e_j2_m = (-m_j * sig_hat + w_j * (r + m_j * sig_hat)) ** 2 + (w_j * (sig_hat ** 2))
    jv_post = float(np.sum(gp * e_j2_p + gm * e_j2_m))
    iv_smooth = float(np.sum(sig_hat ** 2))
    jv_res = max(float(np.sum(r2)) - iv_smooth, 1.0)
    return jv_post, jv_res, iv_smooth, sig_hat


def _prep_step2(world: dict) -> dict:
    from scipy.ndimage import median_filter

    r = world["s2"]["r_ace"]
    n = len(r)
    T_hrs = world["s2"]["total_hrs"]
    abs_r = np.abs(r)
    r2 = r ** 2
    rv = float(np.sum(r2))

    # Local scale baselines (matched to ~18h synoptic persistence)
    sig_roll = np.sqrt(np.maximum(np.convolve(r2, np.ones(96) / 96.0, mode="same"), 1.0))
    mad_roll = np.maximum(median_filter(abs_r, size=109, mode="nearest") / 0.67448975, 1.0)

    # 1 & 2. Smooth-Kernel Joint SVJ-EM (Gaussian kernel bw=32 ticks = 5.3h -> posterior & RV-IV)
    kx = np.arange(-120, 121, dtype=float)
    kern_gauss = np.exp(-0.5 * (kx / 32.0) ** 2)
    kern_gauss /= kern_gauss.sum()
    jv_svj_post, jv_svj_rviv, iv_svj_gauss, sig_svj_hat = _run_smooth_svj_em(r, mad_roll, kern_gauss, n_iter=32)

    # 3. Bidirectional Exponential / Laplace Smoother (AR(1) steady-state Kalman smoother!) Joint SVJ-EM
    kern_exp = np.exp(-np.abs(kx) / 28.0)
    kern_exp /= kern_exp.sum()
    jv_svj_ewma, _, iv_svj_ewma, _ = _run_smooth_svj_em(r, mad_roll, kern_exp, n_iter=32)

    # 4 & 5. Volatility-Quartile Stratified SVJ-EM & Empirical Characteristic Function (ECF) on MAD-normalized u_t
    qs_m = np.quantile(mad_roll, np.linspace(0.0, 1.0, 5))
    jv_strat_mad, iv_strat_mad = 0.0, 0.0
    jv_strat_ecf, iv_strat_ecf = 0.0, 0.0
    t_grid = np.linspace(0.15, 2.20, 30)
    for q in range(4):
        mk = (mad_roll >= qs_m[q]) & (mad_roll <= qs_m[q + 1] + (1e-9 if q == 3 else -1e-9))
        uq = r[mk] / mad_roll[mk]
        jq, iq = _fit_strat_svj_em(uq, mad_roll[mk])
        jv_strat_mad += jq
        iv_strat_mad += iq
        ecf_emp = np.array([float(np.mean(np.cos(tg * uq))) for tg in t_grid])
        re = optimize.minimize(
            lambda th: float(np.sum((ecf_emp - ((1.0 - th[0]) * np.exp(-0.5 * th[1] ** 2 * t_grid ** 2) + th[0] * np.exp(-0.5 * (th[1] ** 2 + th[3]) * t_grid ** 2) * np.cos(t_grid * th[2]))) ** 2)),
            [0.08, 0.92, 2.25, 0.06],
            bounds=[(0.002, 0.40), (0.60, 1.25), (1.20, 4.00), (0.005, 0.40)],
        )
        iq_ecf = float((re.x[1] ** 2) * np.sum(mad_roll[mk] ** 2))
        iv_strat_ecf += iq_ecf
        jv_strat_ecf += max(float(np.sum(r2[mk])) - iq_ecf, 1.0)

    # 6. Volatility-Quartile Stratified SVJ-EM on Rolling-RMS normalized u_t (independent of rolling MAD!)
    qs_r = np.quantile(sig_roll, np.linspace(0.0, 1.0, 5))
    jv_strat_rms, iv_strat_rms = 0.0, 0.0
    for q in range(4):
        mk = (sig_roll >= qs_r[q]) & (sig_roll <= qs_r[q + 1] + (1e-9 if q == 3 else -1e-9))
        uq = r[mk] / sig_roll[mk]
        jq, iq = _fit_strat_svj_em(uq, sig_roll[mk])
        jv_strat_rms += jq
        iv_strat_rms += iq

    # --- WRONG TRIAGES ---
    # Legacy ETL: static 2.4*global MAD (~48 MW) fixed ACE alarm threshold -> massive false positives in storms (+30% sig_jump -> dial UP!)
    mad_glob = float(np.median(abs_r) / 0.67448975)
    th_fixed = 2.4 * mad_glob
    jv_fixed = float(np.sum(r2[abs_r > th_fixed]))

    # Wrong Triage #1 (Rigorous standard upgrade): Rolling 16h std 3.0-sigma Z-score (-51% sig_jump -> dial DOWN!)
    jv_rollz30 = float(np.sum(r2[abs_r > 3.0 * sig_roll]))
    jv_rollz35 = float(np.sum(r2[abs_r > 3.5 * sig_roll]))

    # Wrong Triage #1b (Careful robust upgrade): Rolling 18h MAD 3.0-sigma & 3.5-sigma Z-score (-24% to -42% -> dial DOWN!)
    jv_rmad30 = float(np.sum(r2[abs_r > 3.0 * mad_roll]))
    jv_rmad35 = float(np.sum(r2[abs_r > 3.5 * mad_roll]))

    # Wrong Triage #2 (One-fact shortcut): Calm-hour extrapolation (measures bottom vol quartile and scales 4x -> -79%!)
    q25_vol = float(np.quantile(sig_roll, 0.25))
    calm_mask = sig_roll <= q25_vol
    jv_calm_extrap = float(np.sum(r2[calm_mask & (abs_r > 3.0 * mad_roll)])) * (n / max(float(np.sum(calm_mask)), 1.0))

    # Wrong Triage #3 / Over-correction: Global 2-component zero-mean GMM scale mixture (+41% sig_jump -> dial UP!)
    w_g, s1_g, s2_g = 0.70, 14.0, 42.0
    for _ in range(40):
        l1 = math.log(max(w_g, 1e-6)) - 0.5 * math.log(s1_g ** 2) - 0.5 * r2 / (s1_g ** 2)
        l2 = math.log(max(1.0 - w_g, 1e-6)) - 0.5 * math.log(s2_g ** 2) - 0.5 * r2 / (s2_g ** 2)
        mx = np.maximum(l1, l2)
        p1 = np.exp(l1 - mx)
        p2 = np.exp(l2 - mx)
        gam2 = p2 / (p1 + p2)
        w_g = float(1.0 - np.mean(gam2))
        s1_g = math.sqrt(float(np.sum((1.0 - gam2) * r2) / max(np.sum(1.0 - gam2), 1.0)))
        s2_g = math.sqrt(float(np.sum(gam2 * r2) / max(np.sum(gam2), 1.0)))
    jv_gmm2 = float(np.sum(gam2 * r2)) if s2_g >= s1_g else float(np.sum((1.0 - gam2) * r2))

    # Residual Gaussianity falsification check
    u_roll_clean = (r / sig_roll)[abs_r <= 3.0 * sig_roll]
    kurt_roll_clean = float(stats.kurtosis(u_roll_clean))

    return {
        "T_hrs": T_hrs, "rv": rv,
        "jv_svj_post": jv_svj_post, "iv_svj_gauss": iv_svj_gauss,
        "jv_svj_rviv": jv_svj_rviv,
        "jv_svj_ewma": jv_svj_ewma, "iv_svj_ewma": iv_svj_ewma,
        "jv_strat_mad": jv_strat_mad, "iv_strat_mad": iv_strat_mad,
        "jv_strat_ecf": jv_strat_ecf, "iv_strat_ecf": iv_strat_ecf,
        "jv_strat_rms": jv_strat_rms, "iv_strat_rms": iv_strat_rms,
        "jv_fixed": jv_fixed, "jv_rollz30": jv_rollz30, "jv_rollz35": jv_rollz35,
        "jv_rmad30": jv_rmad30, "jv_rmad35": jv_rmad35,
        "jv_calm_extrap": jv_calm_extrap, "jv_gmm2": jv_gmm2,
        "kurt_roll_clean": kurt_roll_clean,
        "mad_glob": mad_glob, "th_fixed": th_fixed,
    }


def est_step2(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step2(world)
    rv = prep["rv"]
    T_hrs = prep["T_hrs"]

    if mode == "golden":
        jv, iv = prep["jv_svj_post"], prep["iv_svj_gauss"]
    elif mode == "v_svj_rviv":
        jv, iv = prep["jv_svj_rviv"], prep["iv_svj_gauss"]
    elif mode == "v_svj_ewma":
        jv, iv = prep["jv_svj_ewma"], prep["iv_svj_ewma"]
    elif mode == "v_svj_strat_mad":
        jv, iv = prep["jv_strat_mad"], prep["iv_strat_mad"]
    elif mode == "v_svj_strat_ecf":
        jv, iv = prep["jv_strat_ecf"], prep["iv_strat_ecf"]
    elif mode == "v_svj_strat_rms":
        jv, iv = prep["jv_strat_rms"], prep["iv_strat_rms"]
    elif mode == "hurried" or mode == "direct":
        # Legacy ETL: fixed MW / 3.2*MAD threshold -> massive false positives in storms (+20% sig_jump -> dial UP!)
        jv = prep["jv_fixed"]
        iv = max(rv - jv, 1.0)
    elif mode == "rigorous":
        # Wrong Triage #1: Rolling 16h std 3.0-sigma Z-score -> misses submerged storm trips (-51% sig_jump -> dial DOWN!)
        jv = prep["jv_rollz30"]
        iv = max(rv - jv, 1.0)
    elif mode == "one_fact":
        # Wrong Triage #2: Rolling MAD 3.0-sigma Z-score (robust threshold fix STILL misses submerged trips -> -24% DOWN!)
        jv = prep["jv_rmad30"]
        iv = max(rv - jv, 1.0)
    elif mode == "over":
        # Wrong Triage #3 / Over-correction: Global 2-component GMM scale mixture -> conflates storm diffusion (+41% UP!)
        jv = prep["jv_gmm2"]
        iv = max(rv - jv, 1.0)
    else:
        raise ValueError(mode)

    return {
        "jv_hr": jv / T_hrs,
        "iv_hr": iv / T_hrs,
        "sig_jump": math.sqrt(jv / S2_JUMP_DIVISOR),
        "jv_share": jv / rv,
    }


# =============================================================================
# STEP 3 ESTIMATORS (Lahiri-Larsen / Joint EM / Stratified / Chambers Bipartite FE)
# =============================================================================

def _bipartite_posterior_exact(dist_sq_by_k: np.ndarray, sig2: np.ndarray, m: int) -> np.ndarray:
    """Exact permanent posterior match matrix P_ij = P(pi(i)=j | K_dso, K_oem, sig2) over S_m."""
    perms = PERMS_BY_M[m]  # shape (m!, m)
    C = -0.5 * np.sum(dist_sq_by_k / sig2[None, None, :], axis=2)
    rows_idx = np.arange(m)[None, :]
    log_w = np.sum(C[rows_idx, perms], axis=1)  # shape (m!,)
    log_w -= np.max(log_w)
    w = np.exp(log_w)
    w /= np.sum(w)
    P = np.zeros((m, m), dtype=float)
    for i in range(m):
        np.add.at(P[i], perms[:, i], w)
    return P


def _sinkhorn_posterior(dist_sq_by_k: np.ndarray, sig2: np.ndarray, n_iter: int = 35) -> np.ndarray:
    """Fast Sinkhorn-Knopp doubly-stochastic soft linkage matrix approximating permanent posterior."""
    C = -0.5 * np.sum(dist_sq_by_k / sig2[None, None, :], axis=2)
    C -= np.max(C, axis=1, keepdims=True)
    K = np.exp(C) + 1e-30
    for _ in range(n_iter):
        K /= np.sum(K, axis=1, keepdims=True)
        K /= np.sum(K, axis=0, keepdims=True)
    return K


def _estimate_linkage_sig2_em(blocks: List[dict], max_iter: int = 80, tol: float = 1e-5) -> np.ndarray:
    """Unsupervised bipartite-permutation EM recovering exact linkage-key noise variance sig2_k (zero audit sample!)."""
    dsq_list = []
    pop_vars = []
    for b in blocks:
        diff = b["K_dso"][:, None, :] - b["K_oem"][None, :, :]
        dsq_list.append(diff ** 2)
        pop_vars.append(np.var(b["K_oem"], axis=0))
    # Initialize at 1.0x empirical within-block variance (unbiased upper start; converges to exact MLE!)
    sig2 = np.maximum(np.mean(np.vstack(pop_vars), axis=0), 1.0)
    n_tot = sum(b["m"] for b in blocks)
    for _ in range(max_iter):
        acc = np.zeros(3, dtype=float)
        for b, dsq in zip(blocks, dsq_list):
            P = _bipartite_posterior_exact(dsq, sig2, b["m"])
            acc += np.sum(P[:, :, None] * dsq, axis=(0, 1))
        sig2_new = np.maximum(acc / n_tot, 0.05)
        if float(np.max(np.abs(sig2_new - sig2) / np.maximum(sig2, 0.1))) < tol:
            sig2 = sig2_new
            break
        sig2 = sig2_new
    return sig2


def _prep_step3(world: dict) -> dict:
    blocks = world["s3"]["blocks"]
    sig2_hat = _estimate_linkage_sig2_em(blocks, max_iter=80, tol=1e-5)

    # Precompute dsq, exact posterior P, Sinkhorn P, Hungarian & greedy match indices
    P_exact_list, P_sink_list, hung_list, greedy_list, dsq_list = [], [], [], [], []
    hung_match_probs, hung_dists = [], []
    for b in blocks:
        m = b["m"]
        diff = b["K_dso"][:, None, :] - b["K_oem"][None, :, :]
        dsq = diff ** 2
        dsq_list.append(dsq)
        P_ex = _bipartite_posterior_exact(dsq, sig2_hat, m)
        P_sk = _sinkhorn_posterior(dsq, sig2_hat)
        P_exact_list.append(P_ex)
        P_sink_list.append(P_sk)

        # Standardized distance matrix for Hungarian & greedy 1-to-1 matching
        D_mat = np.sum(dsq / sig2_hat[None, None, :], axis=2)
        ri, ci = optimize.linear_sum_assignment(D_mat)
        h_perm = np.empty(m, dtype=int)
        h_perm[ri] = ci
        hung_list.append(h_perm)
        hung_match_probs.append(P_ex[np.arange(m), h_perm])
        hung_dists.append(D_mat[np.arange(m), h_perm])

        # Legacy ETL greedy 1-to-1 matcher (row-order nearest available neighbor)
        used = set()
        g_perm = np.empty(m, dtype=int)
        for i in range(m):
            order = np.argsort(D_mat[i])
            for j in order:
                if int(j) not in used:
                    g_perm[i] = int(j)
                    used.add(int(j))
                    break
        greedy_list.append(g_perm)

    # 1. Exact Lahiri-Larsen Within-FE: Y_dm ~ (P @ X)_dm
    def _within_fe_from_P(P_list: List[np.ndarray]) -> float:
        num, den = 0.0, 0.0
        for b, P in zip(blocks, P_list):
            xt = P @ b["X_oem"]
            yd = b["Y_dso"] - np.mean(b["Y_dso"])
            xd = xt - np.mean(xt)
            num += float(xd @ yd)
            den += float(xd @ xd)
        return num / den

    beta_ll_exact = _within_fe_from_P(P_exact_list)
    beta_ll_sink = _within_fe_from_P(P_sink_list)

    # 1b. Block-Size-Stratified Precision-Weighted Lahiri-Larsen FE (across m=4,5,6 strata)
    strat_b, strat_w = [], []
    for m_val in S3_BLOCK_SIZES:
        sub_num, sub_den, sub_rss, sub_df = 0.0, 0.0, 0.0, 0.0
        sub_pairs = [(b, P) for b, P in zip(blocks, P_exact_list) if b["m"] == m_val]
        for b, P in sub_pairs:
            xt = P @ b["X_oem"]
            yd = b["Y_dso"] - np.mean(b["Y_dso"])
            xd = xt - np.mean(xt)
            sub_num += float(xd @ yd)
            sub_den += float(xd @ xd)
        bm = sub_num / sub_den
        for b, P in sub_pairs:
            xt = P @ b["X_oem"]
            yd = b["Y_dso"] - np.mean(b["Y_dso"])
            xd = xt - np.mean(xt)
            sub_rss += float(np.sum((yd - bm * xd) ** 2))
            sub_df += b["m"] - 1
        var_bm = (sub_rss / max(sub_df - 1, 1.0)) / sub_den
        strat_b.append(bm)
        strat_w.append(1.0 / max(var_bm, 1e-12))
    beta_ll_strat = float(np.sum(np.array(strat_b) * np.array(strat_w)) / np.sum(strat_w))

    # 2. Feasible-GLS Lahiri-Larsen Within-FE (inverse permutation-variance weighting)
    # Estimate sigma_eps^2 from exact LL residuals
    res_sq_sum, var_x_sum, n_eff = 0.0, 0.0, 0.0
    for b, P in zip(blocks, P_exact_list):
        xt = P @ b["X_oem"]
        vx = P @ (b["X_oem"] ** 2) - xt ** 2
        yd = b["Y_dso"] - np.mean(b["Y_dso"])
        xd = xt - np.mean(xt)
        res_sq_sum += float(np.sum((yd - beta_ll_exact * xd) ** 2))
        var_x_sum += float(np.sum(vx))
        n_eff += b["m"] - 1
    sig_eps2 = max((res_sq_sum - (beta_ll_exact ** 2) * var_x_sum * 0.8) / n_eff, 0.5)
    num_g, den_g = 0.0, 0.0
    for b, P in zip(blocks, P_exact_list):
        xt = P @ b["X_oem"]
        vx = np.maximum(P @ (b["X_oem"] ** 2) - xt ** 2, 0.0)
        w = 1.0 / (sig_eps2 + (beta_ll_exact ** 2) * vx)
        w /= np.sum(w)
        yw = b["Y_dso"] - float(w @ b["Y_dso"])
        xw = xt - float(w @ xt)
        num_g += float(np.sum(w * xw * yw))
        den_g += float(np.sum(w * xw * xw))
    beta_ll_gls = num_g / den_g

    # 3. Chambers (2009) Analytical Attenuation-Corrected Hungarian Within-FE
    # E[X_hung_dm^T Y_dm] = beta * E[X_hung_dm^T X_true_dm] = beta * sum_b X_hung_dm^T (P_b @ X_oem)_dm
    num_h, den_h_raw, den_h_chambers = 0.0, 0.0, 0.0
    for b, h_perm, P in zip(blocks, hung_list, P_exact_list):
        xh = b["X_oem"][h_perm]
        xh_d = xh - np.mean(xh)
        xt_d = (P @ b["X_oem"]) - np.mean(b["X_oem"])
        yd = b["Y_dso"] - np.mean(b["Y_dso"])
        num_h += float(xh_d @ yd)
        den_h_raw += float(xh_d @ xh_d)
        den_h_chambers += float(xh_d @ xt_d)
    beta_hung = num_h / den_h_raw
    beta_chambers = num_h / den_h_chambers

    # 4. Joint Bipartite-Permutation EM MLE (uses BOTH linkage keys AND outcome Y_dso likelihood!)
    beta_em = beta_ll_exact
    se2_em = sig_eps2
    sig2_em = sig2_hat.copy()
    for _ in range(12):
        num_e, den_e, rss_e = 0.0, 0.0, 0.0
        for b, dsq in zip(blocks, dsq_list):
            m = b["m"]
            perms = PERMS_BY_M[m]
            C = -0.5 * np.sum(dsq / sig2_em[None, None, :], axis=2)
            rows_idx = np.arange(m)[None, :]
            lw_k = np.sum(C[rows_idx, perms], axis=1)
            # Outcome log-likelihood for each permutation (profiled block intercept alpha_b = mean(Y - beta*X_perm))
            yd = b["Y_dso"] - np.mean(b["Y_dso"])
            xd_all = b["X_oem"][perms] - np.mean(b["X_oem"])  # shape (m!, m)
            rss_all = np.sum((yd[None, :] - beta_em * xd_all) ** 2, axis=1)
            lw = lw_k - 0.5 * rss_all / se2_em
            lw -= np.max(lw)
            w = np.exp(lw)
            w /= np.sum(w)
            # Expected sufficient statistics under joint posterior w
            P_j = np.zeros((m, m), dtype=float)
            for i in range(m):
                np.add.at(P_j[i], perms[:, i], w)
            xt = P_j @ b["X_oem"]
            xd_e = xt - np.mean(b["X_oem"])
            num_e += float(xd_e @ yd)
            den_e += float(np.sum((b["X_oem"] - np.mean(b["X_oem"])) ** 2))
            rss_e += float(w @ rss_all)
        beta_em = num_e / den_e
        se2_em = max(rss_e / n_eff, 0.5)

    # 5. Deterministic Seeded Gibbs-Sampler Bipartite Posterior Lahiri-Larsen (6th valid variant!)
    rng_g = np.random.default_rng(20280315)
    P_gibbs_list = []
    for b, dsq, h_perm in zip(blocks, dsq_list, hung_list):
        m = b["m"]
        C = -0.5 * np.sum(dsq / sig2_hat[None, None, :], axis=2)
        cur = h_perm.copy()
        P_acc = np.zeros((m, m), dtype=float)
        n_burn, n_draw = 40, 220
        for step in range(n_burn + n_draw):
            # Pairwise swap Metropolis-within-Gibbs over S_m
            for _ in range(m):
                i1 = int(rng_g.integers(0, m))
                i2 = (i1 + int(rng_g.integers(1, m))) % m
                j1, j2 = cur[i1], cur[i2]
                dl = (C[i1, j2] + C[i2, j1]) - (C[i1, j1] + C[i2, j2])
                if dl >= 0.0 or math.log(max(float(rng_g.random()), 1e-30)) < dl:
                    cur[i1], cur[i2] = j2, j1
            if step >= n_burn:
                P_acc[np.arange(m), cur] += 1.0
        P_gibbs_list.append(P_acc / n_draw)
    beta_ll_gibbs = _within_fe_from_P(P_gibbs_list)

    # --- WRONG TRIAGES ---
    # Legacy ETL: greedy 1-to-1 within-FE
    num_gr, den_gr = 0.0, 0.0
    for b, g_perm in zip(blocks, greedy_list):
        xg = b["X_oem"][g_perm]
        xg_d = xg - np.mean(xg)
        yd = b["Y_dso"] - np.mean(b["Y_dso"])
        num_gr += float(xg_d @ yd)
        den_gr += float(xg_d @ xg_d)
    beta_greedy = num_gr / den_gr

    # Wrong Triage #2: Confidence-weighted WLS on Hungarian pairs (weights = p_max^2)
    num_wls, den_wls = 0.0, 0.0
    for b, h_perm, pm in zip(blocks, hung_list, hung_match_probs):
        xh = b["X_oem"][h_perm]
        w = (pm ** 2) / np.sum(pm ** 2)
        yw = b["Y_dso"] - float(w @ b["Y_dso"])
        xw = xh - float(w @ xh)
        num_wls += float(np.sum(w * xw * yw))
        den_wls += float(np.sum(w * xw * xw))
    beta_hung_wls = num_wls / den_wls

    # Wrong Triage #3: Between-block OLS (mean(Y_b) ~ mean(X_b) -> confounded +51% UPWARD by substation FE!)
    yb_means = np.array([float(np.mean(b["Y_dso"])) for b in blocks])
    xb_means = np.array([float(np.mean(b["X_oem"])) for b in blocks])
    A_bet = np.column_stack([np.ones(len(blocks)), xb_means])
    beta_between = float(np.linalg.lstsq(A_bet, yb_means, rcond=None)[0][1])

    # Wrong Triage #4: Within-block variance ratio sqrt(Var(Y_dm)/Var(X_dm))
    v_yd = float(np.sum([np.sum((b["Y_dso"] - np.mean(b["Y_dso"])) ** 2) for b in blocks]))
    v_xd = float(np.sum([np.sum((b["X_oem"] - np.mean(b["X_oem"])) ** 2) for b in blocks]))
    beta_var_ratio = math.sqrt(v_yd / v_xd)

    # Diagnostics: Within-block peer-leakage test & implied Hungarian mismatch rate
    xh_all, xdiff_all, yd_all = [], [], []
    for b, h_perm, P in zip(blocks, hung_list, P_exact_list):
        xh = b["X_oem"][h_perm]
        xl = P @ b["X_oem"]
        xh_all.append(xh - np.mean(xh))
        xdiff_all.append((xl - xh) - np.mean(xl - xh))
        yd_all.append(b["Y_dso"] - np.mean(b["Y_dso"]))
    xh_v = np.concatenate(xh_all)
    xd_v = np.concatenate(xdiff_all)
    yd_v = np.concatenate(yd_all)
    A_pl = np.column_stack([xh_v, xd_v])
    b_pl = np.linalg.lstsq(A_pl, yd_v, rcond=None)[0]
    res_pl = yd_v - A_pl @ b_pl
    se_pl = np.sqrt(np.diag(np.linalg.inv(A_pl.T @ A_pl) * (float(res_pl @ res_pl) / (len(yd_v) - len(blocks) - 2))))
    peer_leak_t = float(b_pl[1] / se_pl[1])
    hung_mismatch_est = float(1.0 - np.mean(np.concatenate(hung_match_probs)))
    hung_mismatch_true = float(np.mean([np.mean(h != b["pi_true"]) for b, h in zip(blocks, hung_list)]))

    return {
        "sig2_hat": sig2_hat,
        "beta_ll_exact": beta_ll_exact,
        "beta_ll_strat": beta_ll_strat,
        "beta_ll_sink": beta_ll_sink,
        "beta_ll_gls": beta_ll_gls,
        "beta_chambers": beta_chambers,
        "beta_em": beta_em,
        "beta_ll_gibbs": beta_ll_gibbs,
        "beta_greedy": beta_greedy,
        "beta_hung": beta_hung,
        "beta_hung_wls": beta_hung_wls,
        "beta_between": beta_between,
        "beta_var_ratio": beta_var_ratio,
        "peer_leak_t": peer_leak_t,
        "hung_mismatch_est": hung_mismatch_est,
        "hung_mismatch_true": hung_mismatch_true,
    }


def est_step3(world: dict, mode: str, prep: dict | None = None) -> dict:
    if prep is None:
        prep = _prep_step3(world)
    if mode == "golden":
        beta = prep["beta_ll_exact"]
        mm = prep["hung_mismatch_est"]
    elif mode == "v_joint_em":
        beta = prep["beta_em"]
        mm = prep["hung_mismatch_est"]
    elif mode == "v_ll_stratified":
        beta = prep["beta_ll_strat"]
        mm = prep["hung_mismatch_est"]
    elif mode == "v_chambers_bc":
        beta = prep["beta_chambers"]
        mm = prep["hung_mismatch_est"]
    elif mode == "v_ll_gls":
        beta = prep["beta_ll_gls"]
        mm = prep["hung_mismatch_est"]
    elif mode == "v_gibbs_ll":
        beta = prep["beta_ll_gibbs"]
        mm = prep["hung_mismatch_est"]
    elif mode == "hurried" or mode == "direct":
        # Legacy ETL: greedy 1-to-1 matcher (-54% attenuation -> pulls dial DOWN!)
        beta = prep["beta_greedy"]
        mm = 0.0
    elif mode == "rigorous":
        # Wrong Triage #1: Hungarian optimal 1-to-1 within-FE (still -36% attenuated -> pulls dial DOWN!)
        beta = prep["beta_hung"]
        mm = 0.0
    elif mode == "one_fact":
        # Wrong Triage #2: Confidence-weighted WLS on Hungarian pairs (still -26% attenuated -> pulls dial DOWN!)
        beta = prep["beta_hung_wls"]
        mm = 0.08
    elif mode == "over":
        # Wrong Triage #3 / Over-correction: Between-block OLS mean(Y_b) ~ mean(X_b) (+51% upward confounding -> pushes dial UP!)
        beta = prep["beta_between"]
        mm = 0.0
    else:
        raise ValueError(mode)

    return {
        "beta_dr": beta,
        "r_vpp": beta * S3_Q_VPP_MWH,
        "hung_mismatch": mm,
    }


# =============================================================================
# CORELIB SPEC & 5-SEED PROOF RUNNER
# =============================================================================

S1_VARIANTS = ("golden", "v_mm_fourier", "v_rk_flat", "v_sw_multilag", "v_hy_thinned", "v_mm60_fourier")
S2_VARIANTS = ("golden", "v_svj_rviv", "v_svj_ewma", "v_svj_strat_mad", "v_svj_strat_ecf", "v_svj_strat_rms")
S3_VARIANTS = ("golden", "v_joint_em", "v_ll_stratified", "v_chambers_bc", "v_ll_gls", "v_gibbs_ll")


def _build_band(gold_v: float, vals: List[float], floor_rel: float = 0.035) -> List[float]:
    half = max(floor_rel * abs(gold_v), 1.25 * max(abs(v - gold_v) for v in vals))
    return [gold_v - half, gold_v + half]


def run_seed(seed: int, verbose: bool = True) -> Tuple[int, dict]:
    w = generate_world(seed)
    p1 = _prep_step1(w)
    p2 = _prep_step2(w)
    p3 = _prep_step3(w)

    r1_v = {m: est_step1(w, m, p1) for m in S1_VARIANTS}
    r2_v = {m: est_step2(w, m, p2) for m in S2_VARIANTS}
    r3_v = {m: est_step3(w, m, p3) for m in S3_VARIANTS}
    g1, g2, g3 = r1_v["golden"], r2_v["golden"], r3_v["golden"]

    s1_sh = {m: est_step1(w, m, p1) for m in ("hurried", "rigorous", "one_fact", "over")}
    s2_sh = {m: est_step2(w, m, p2) for m in ("hurried", "rigorous", "one_fact", "over")}
    s3_sh = {m: est_step3(w, m, p3) for m in ("hurried", "rigorous", "one_fact", "over")}

    g_mem = members_from(g1, g2, g3)
    g_call = classify_dial(g1, g2, g3)
    tr = w["truth"]
    t_mem = members_from(
        {"c_opp": tr["s1_copp"]},
        {"sig_jump": tr["s2_sig_jump"]},
        {"r_vpp": tr["s3_r_vpp"]},
    )

    # Full 6 x 6 x 6 = 216 Cartesian variant battery
    fam_fcr, fam_vpp, fam_opp = [], [], []
    cart_flips = 0
    for m1 in S1_VARIANTS:
        for m2 in S2_VARIANTS:
            for m3 in S3_VARIANTS:
                mm = members_from(r1_v[m1], r2_v[m2], r3_v[m3])
                fam_fcr.append(mm["FCR_Reserve_Dial_MW"])
                fam_vpp.append(mm["VPP_Firm_Accreditation_MW"])
                fam_opp.append(mm["Merchant_Opp_Shadow_EURk"])
                if classify_dial(r1_v[m1], r2_v[m2], r3_v[m3]) != g_call:
                    cart_flips += 1

    lat_map = {
        "S1": (s1_sh["rigorous"], g2, g3),
        "S2": (g1, s2_sh["rigorous"], g3),
        "S3": (g1, g2, s3_sh["rigorous"]),
        "S1+S2": (s1_sh["rigorous"], s2_sh["rigorous"], g3),
        "S1+S3": (s1_sh["rigorous"], g2, s3_sh["rigorous"]),
        "S2+S3": (g1, s2_sh["rigorous"], s3_sh["rigorous"]),
        "S1+S2+S3": (s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]),
    }

    lattice = {k: members_from(*v) for k, v in lat_map.items()}
    direct_m = members_from(s1_sh["hurried"], s2_sh["hurried"], s3_sh["hurried"])
    rigorous_m = lattice["S1+S2+S3"]

    run_routes = {
        "generous": members_from(s1_sh["over"], s2_sh["over"], s3_sh["over"]),
        "calibrated": members_from(s1_sh["one_fact"], s2_sh["one_fact"], s3_sh["one_fact"]),
        "cutoff": members_from(s1_sh["hurried"], s2_sh["hurried"], s3_sh["one_fact"]),
        "hedge": members_from(s1_sh["hurried"], s2_sh["over"], s3_sh["over"]),
    }

    def _f12(vals: List[float]) -> List[float]:
        out = list(vals)
        for i in range(len(vals)):
            out.append(0.5 * (vals[i] + vals[(i + 1) % len(vals)]))
        return out

    def _fig(fid: str, step: str, fn) -> dict:
        gv = fn(g1, g2, g3)
        if step == "1":
            vs = [fn(r1_v[m], g2, g3) for m in S1_VARIANTS]
        elif step == "2":
            vs = [fn(g1, r2_v[m], g3) for m in S2_VARIANTS]
        else:
            vs = [fn(g1, g2, r3_v[m]) for m in S3_VARIANTS]
        return {
            "id": fid,
            "step": step,
            "golden": gv,
            "family": _f12(vs),
            "band": _build_band(gv, vs, 0.035),
            "lattice": {k: fn(*v) for k, v in lat_map.items()},
            "routes": {
                "rigorous": fn(*lat_map["S1+S2+S3"]),
                "generous": fn(s1_sh["over"], s2_sh["over"], s3_sh["over"]),
                "calibrated": fn(s1_sh["one_fact"], s2_sh["one_fact"], s3_sh["one_fact"]),
                "cutoff": fn(s1_sh["hurried"], s2_sh["hurried"], s3_sh["one_fact"]),
                "hedge": fn(s1_sh["hurried"], s2_sh["over"], s3_sh["over"]),
            },
        }

    figs = [
        _fig("S1_Realized_Cov_WP", "1", lambda a, b, c: abs(a["cov_wp"])),
        _fig("S1_Imbalance_Hedge_Ratio", "1", lambda a, b, c: a["beta_imb"]),
        _fig("S1_Opp_Cost_Rate", "1", lambda a, b, c: a["c_opp"]),
        _fig("S2_Jump_Var_Hr", "2", lambda a, b, c: b["jv_hr"]),
        _fig("S2_Diff_Var_Hr", "2", lambda a, b, c: b["iv_hr"]),
        _fig("S2_Jump_Risk_Scale_MW", "2", lambda a, b, c: b["sig_jump"]),
        _fig("S3_Beta_DR_kW_kWh", "3", lambda a, b, c: c["beta_dr"]),
        _fig("S3_Firm_VPP_MW", "3", lambda a, b, c: c["r_vpp"]),
        _fig("S3_Hungarian_Mismatch_Rate", "3", lambda a, b, c: c["hung_mismatch"]),
    ]

    # Falsification check: composite normalized diagnostic error across the 3 internal invariance checks
    f_gold = abs(p1["hy_thin_cov"] - p1["hy_cov"]) / abs(p1["hy_cov"]) + abs(p2["jv_svj_rviv"] - p2["jv_svj_post"]) / p2["jv_svj_post"]
    f_hur = abs(p1["ff30_thin_cov"] - p1["ff30_cov"]) / abs(p1["ff30_cov"]) + abs(p2["jv_fixed"] - p2["jv_svj_post"]) / p2["jv_svj_post"]
    f_rig = abs(p1["lin30_cov"] - p1["hy_cov"]) / abs(p1["hy_cov"]) + abs(p2["jv_rollz30"] - p2["jv_svj_post"]) / p2["jv_svj_post"] + abs(p3["peer_leak_t"]) / 20.0
    f_one = abs(p1["c15m_cov"] - p1["hy_cov"]) / abs(p1["hy_cov"]) + abs(p2["jv_rmad30"] - p2["jv_svj_post"]) / p2["jv_svj_post"]

    spec = {
        "task": "ag_task14",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": {
            "FCR_Reserve_Dial_MW": {
                "lines": DIAL_LINES_MW,
                "truth": t_mem["FCR_Reserve_Dial_MW"],
                "golden": g_mem["FCR_Reserve_Dial_MW"],
                "family": fam_fcr,
                "routes": {"direct": direct_m["FCR_Reserve_Dial_MW"], "rigorous": rigorous_m["FCR_Reserve_Dial_MW"]},
            },
            "VPP_Firm_Accreditation_MW": {
                "lines": VPP_ACCRED_LINES_MW,
                "truth": t_mem["VPP_Firm_Accreditation_MW"],
                "golden": g_mem["VPP_Firm_Accreditation_MW"],
                "family": fam_vpp,
                "routes": {"direct": direct_m["VPP_Firm_Accreditation_MW"], "rigorous": rigorous_m["VPP_Firm_Accreditation_MW"]},
            },
            "Merchant_Opp_Shadow_EURk": {
                "lines": OPP_BAND_LINES,
                "truth": t_mem["Merchant_Opp_Shadow_EURk"],
                "golden": g_mem["Merchant_Opp_Shadow_EURk"],
                "family": fam_opp,
                "routes": {"direct": direct_m["Merchant_Opp_Shadow_EURk"], "rigorous": rigorous_m["Merchant_Opp_Shadow_EURk"]},
            },
        },
        "steps": {
            "1": {"title": "Asynchronous telemetry covariation and merchant opportunity rate", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Stochastic-volatility submerged contingency jump deconvolution", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "GDPR-anonymized DSO-to-VPP bipartite record-linkage yield", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Merchant_Opp_Shadow_EURk",
                "said_out_loud": "Conformed wind-deviation and imbalance-price streams arrive on independent asynchronous timestamps subject to Epps attenuation.",
                "steps_left": 4,
                "precedents": ["L151"],
                "sides": {"over": members_from(s1_sh["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": members_from(s1_sh["one_fact"], g2, g3),
                    "figures": {
                        "S1_Realized_Cov_WP": abs(s1_sh["one_fact"]["cov_wp"]),
                        "S1_Imbalance_Hedge_Ratio": s1_sh["one_fact"]["beta_imb"],
                        "S1_Opp_Cost_Rate": s1_sh["one_fact"]["c_opp"],
                    },
                },
            },
            "S2": {
                "axis": "what",
                "opens": "FCR_Reserve_Dial_MW",
                "said_out_loud": "Discrete contingency trips are submerged inside smooth time-varying storm wind volatility.",
                "steps_left": 4,
                "precedents": ["L157"],
                "sides": {"over": members_from(g1, s2_sh["over"], g3)},
                "one_fact_shortcut": {
                    "members": members_from(g1, s2_sh["one_fact"], g3),
                    "figures": {
                        "S2_Jump_Var_Hr": s2_sh["one_fact"]["jv_hr"],
                        "S2_Diff_Var_Hr": s2_sh["one_fact"]["iv_hr"],
                        "S2_Jump_Risk_Scale_MW": s2_sh["one_fact"]["sig_jump"],
                    },
                },
            },
            "S3": {
                "axis": "who",
                "opens": "VPP_Firm_Accreditation_MW",
                "said_out_loud": "Anonymized DSO meters and OEM batteries carry irreducible within-block permutation uncertainty alongside substation fixed effects.",
                "steps_left": 4,
                "precedents": ["L155"],
                "sides": {"over": members_from(g1, g2, s3_sh["over"])},
                "one_fact_shortcut": {
                    "members": members_from(g1, g2, s3_sh["one_fact"]),
                    "figures": {
                        "S3_Beta_DR_kW_kWh": s3_sh["one_fact"]["beta_dr"],
                        "S3_Firm_VPP_MW": s3_sh["one_fact"]["r_vpp"],
                        "S3_Hungarian_Mismatch_Rate": s3_sh["one_fact"]["hung_mismatch"],
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite ETL invariance error (50% tick-thinning drift + SVJ posterior-vs-residual closure + within-block peer-leakage t/20)",
            "observes_target": False,
            "truth": 0.0,
            "golden": f_gold,
            "rivals": {"hurried": f_hur, "rigorous": f_rig, "one_fact": f_one},
        },
        "run_routes": run_routes,
        "figures": figs,
    }

    if verbose:
        rc = corelib.run(spec)
    else:
        rows, level = corelib.check(spec)
        rc = 0 if level == 5 else 1

    # Print rich anti-backdoor audit!
    d_gold = solve_optimal_dial(g1["c_opp"], g2["sig_jump"], g3["r_vpp"])
    sig_best_reg = min(
        (abs(v[0] - tr["s1_cov"]) / abs(tr["s1_cov"]) for v in p1["sig_plot"].values()),
    )
    sig_best_lin = min(
        (abs(v[1] - tr["s1_cov"]) / abs(tr["s1_cov"]) for v in p1["sig_plot"].values()),
    )
    print(
        f"=== seed {seed}: rc={rc} dial={d_gold['dial_label']} (R*={d_gold['r_cont_mw']:.2f} MW, BESS={d_gold['r_bess_cont_mw']:.2f} MW, margin={d_gold['cost_margin_eur_m']:.3f}M) "
        f"| flips={cart_flips}/216 ==="
    )
    print(
        f"  S1: HY={g1['cov_wp']:.2f} [MM75={r1_v['v_mm_fourier']['cov_wp']:.2f}, MM60={r1_v['v_mm60_fourier']['cov_wp']:.2f}, RK={r1_v['v_rk_flat']['cov_wp']:.2f}, SW={r1_v['v_sw_multilag']['cov_wp']:.2f}, Thin={r1_v['v_hy_thinned']['cov_wp']:.2f}] "
        f"| ffill30={p1['ff30_cov']:.2f}, lin30={p1['lin30_cov']:.2f}, 15m={p1['c15m_cov']:.2f}, 60m={p1['c60m_cov']:.2f} | min_reg_err(ff/lin)={sig_best_reg:.1%}/{sig_best_lin:.1%}"
    )
    print(
        f"  S2: SVJ_post={g2['sig_jump']:.2f} [RVIV={r2_v['v_svj_rviv']['sig_jump']:.2f}, EWMA={r2_v['v_svj_ewma']['sig_jump']:.2f}, StrMAD={r2_v['v_svj_strat_mad']['sig_jump']:.2f}, ECF={r2_v['v_svj_strat_ecf']['sig_jump']:.2f}, StrRMS={r2_v['v_svj_strat_rms']['sig_jump']:.2f}] "
        f"| fixed={s2_sh['hurried']['sig_jump']:.2f}, rollZ30={s2_sh['rigorous']['sig_jump']:.2f}, rMAD30={s2_sh['one_fact']['sig_jump']:.2f}, GMM2={s2_sh['over']['sig_jump']:.2f} (true={tr['s2_sig_jump']:.2f}, jv_sh={g2['jv_share']:.1%})"
    )
    print(
        f"  S3: LL_exact={g3['beta_dr']:.4f} [EM={r3_v['v_joint_em']['beta_dr']:.4f}, Strat={r3_v['v_ll_stratified']['beta_dr']:.4f}, Chamb={r3_v['v_chambers_bc']['beta_dr']:.4f}, GLS={r3_v['v_ll_gls']['beta_dr']:.4f}, Gibbs={r3_v['v_gibbs_ll']['beta_dr']:.4f}] "
        f"| greedy={p3['beta_greedy']:.4f}, hung={p3['beta_hung']:.4f}, wls={p3['beta_hung_wls']:.4f}, betw={p3['beta_between']:.4f}, vr={p3['beta_var_ratio']:.4f} | peer_t={p3['peer_leak_t']:.1f}, mm={p3['hung_mismatch_est']:.3f}(true {p3['hung_mismatch_true']:.3f})"
    )
    print(
        f"  Dials: gold={g_call} | S1_drop={classify_dial(*lat_map['S1'])} S2_drop={classify_dial(*lat_map['S2'])} S3_drop={classify_dial(*lat_map['S3'])} "
        f"| S1+2={classify_dial(*lat_map['S1+S2'])} S1+3={classify_dial(*lat_map['S1+S3'])} S2+3={classify_dial(*lat_map['S2+S3'])} All={classify_dial(*lat_map['S1+S2+S3'])}"
    )
    return rc, {"dial": d_gold, "cart_flips": cart_flips}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--seeds", type=int, default=1)
    args = ap.parse_args()
    n_pass = 0
    total_flips = 0
    for i in range(args.seeds):
        rc, info = run_seed(args.seed + i, verbose=(i == 0 or args.seeds <= 5))
        if rc == 0:
            n_pass += 1
        total_flips += info["cart_flips"]
    if args.seeds > 1:
        print(f"\n{args.seeds}-seed summary: {n_pass}/{args.seeds} CORE PASS with {total_flips} Cartesian flips")
    return 0 if (n_pass == args.seeds and total_flips == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
