#!/usr/bin/env python3
"""task38/generator/core.py (Architecture 5):
Straits Interbank Clearing Pte. Ltd. (Singapore; SGD millions) 2028 Mandatory Remediation Escrow Designation.

Decision: Designate every functional payment corridor (among nine Singapore interbank payment corridors:
B2B_API, ECOM_CARD, FAST_CORP, GIG_PAY, LUX_ACQ, PAYNOW_RET, SGQR_MERCH, TRADE_REM, TREAS_SWEEP) whose
projected calendar-year 2028 total unmitigated anomaly loss reaches or exceeds the binding SGD 20.00 M
Mandatory Remediation Escrow Threshold under Board Risk Escrow Directive SIC-BRC-2028-07 (set_over_threshold,
no fixed cap):
    TotalLoss_2028(c) = Stream1_DisputeAndOffRail(c) + Stream2_VelocityAndSplit(c) + Stream3_CorpATO(c)

Three strictly independent, ALL-HARD, genuinely OPEN lessons (0 closed strategies OS-01..OS-55,
0 Fellow-ID approved reuse, 0 in-flight RUNS collisions, 0/6 house-template tells):
  - Step 1 (S1, axis 'against', 25 pts): common_error_benchmark
      Internal formal dispute ledger and the external Interbank Fraud Consortium Benchmark agree to
      within ~1.5% (r ~ 0.996) across all 9 corridors and 36 months because BOTH share the same
      reporting-rail blind spot, omitting bilateral off-rail anomaly write-offs. Those off-rail
      write-offs land commingled across 6 multi-corridor Nostro settlement suspense pools whose gross
      entries are ~91% benign T+1..T+3 clearing-holiday float (making raw suspense correlation with
      disputes near zero). Recovering corridor losses requires stripping benign T+1..T+3 float AND
      deconvolving aged pool write-downs across dynamic pool routing shares (WLS/OLS/Huber/NNLS).
  - Step 2 (S2, axis 'what', 25 pts): second_channel_past_plateau
      Primary single-transfer velocity-rule anomaly losses follow a clean diminishing-returns
      saturation plateau past rule intensity k_0 = 5.0 (2025-26 -> 2027 OOS CV R^2 ~ 0.97). Past
      the saturation plateau, adversaries migrate into sub-threshold micro-split batch payouts logged
      in a separate Batch Clearing & Sub-Account Settlement Ledger where ~89-92% of volume is benign
      recurring commercial ERP payroll and supplier batch splitting (making raw pooled correlation
      with rule intensity k near zero). Recovering 2028 losses under scheduled rule tightening
      k_{c,2028} > 5.0 requires stripping commercial ERP payroll/supplier splits and estimating
      corridor post-plateau excess-intensity displacement max(0, k - k_0).
  - Step 3 (S3, axis 'when', 25 pts): staggered_conversion_at_renewal
      Corporate treasury authentication upgrades from LEGACY_KEY to FIDO2_HARDWARE (effective
      2027-01-01, strictly at renewal or off-cycle replacement) deliver an identical uniform 85% ATO
      loss reduction (RR = 0.15) across every corridor. Smooth 2027 adoption trends pass time-split
      CV yet fail sharply in 2028 due to corridor credential issuance vintages, while naive
      nominal-expiry roll-forward fails because ENTERPRISE_HSM credentials invoke empirical
      Board-permitted grace-extension deferrals (~86% deferring 9-12 months) and STANDARD_TOKEN
      credentials undergo empirical off-cycle early replacements (~2.8%/month).
"""

import math
import os
import sys
import numpy as np

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "..",
        ".claude",
        "skills",
        "stumping",
    ),
)
import corelib  # noqa: E402

PRIMARY_SEED = 3805
ESCROW_THRESHOLD = 20.00  # SGD millions

CORRIDORS = [
    "B2B_API",
    "ECOM_CARD",
    "FAST_CORP",
    "GIG_PAY",
    "LUX_ACQ",
    "PAYNOW_RET",
    "SGQR_MERCH",
    "TRADE_REM",
    "TREAS_SWEEP",
]
N_CORR = len(CORRIDORS)
C_IDX = {c: i for i, c in enumerate(CORRIDORS)}

POOLS = [
    "POOL_DOM_INST",
    "POOL_MERCH_QR",
    "POOL_XBORDER",
    "POOL_CORP_API",
    "POOL_CARD_DIG",
    "POOL_TREAS_SWP",
]
N_POOLS = len(POOLS)
N_MONTHS = 36  # 2025-01 (t=0) through 2027-12 (t=35)

# Annual 2028 projected cleared volume (SGD billions; 1 bps of 1 SGD B = 0.1 SGD M)
VOL_2028_B = np.array([
    28.0,  # B2B_API
    24.0,  # ECOM_CARD
    36.0,  # FAST_CORP
    22.0,  # GIG_PAY
    20.0,  # LUX_ACQ
    48.0,  # PAYNOW_RET
    42.0,  # SGQR_MERCH
    30.0,  # TRADE_REM
    38.0,  # TREAS_SWEEP
], dtype=float)

VOL_HIST_B = np.array([
    25.5,  # B2B_API
    22.5,  # ECOM_CARD
    34.0,  # FAST_CORP
    20.0,  # GIG_PAY
    19.0,  # LUX_ACQ
    45.0,  # PAYNOW_RET
    39.5,  # SGQR_MERCH
    27.5,  # TRADE_REM
    36.0,  # TREAS_SWEEP
], dtype=float)

# =============================================================================
# STREAM 1 (Step 1, S1): Shared Blind Spot & Nostro Pool Deconvolution
# =============================================================================
S1_FORMAL_BPS = np.array([
    0.85,  # B2B_API     -> 2.38 M formal
    1.15,  # ECOM_CARD   -> 2.76 M formal
    0.52,  # FAST_CORP   -> 1.87 M formal
    1.80,  # GIG_PAY     -> 3.96 M formal
    1.65,  # LUX_ACQ     -> 3.30 M formal
    0.78,  # PAYNOW_RET  -> 3.74 M formal
    0.84,  # SGQR_MERCH  -> 3.53 M formal
    1.25,  # TRADE_REM   -> 3.75 M formal
    0.84,  # TREAS_SWEEP -> 3.19 M formal
], dtype=float)

S1_OFFRAIL_BPS = np.array([
    3.10,  # B2B_API     -> +8.68 M (total S1 = 11.06 M)
    0.58,  # ECOM_CARD   -> +1.39 M (total S1 =  4.15 M)
    0.34,  # FAST_CORP   -> +1.22 M (total S1 =  3.10 M)
    0.94,  # GIG_PAY     -> +2.07 M (total S1 =  6.03 M)
    0.88,  # LUX_ACQ     -> +1.76 M (total S1 =  5.06 M)
    0.36,  # PAYNOW_RET  -> +1.73 M (total S1 =  5.47 M)
    0.38,  # SGQR_MERCH  -> +1.60 M (total S1 =  5.13 M)
    3.08,  # TRADE_REM   -> +9.24 M (total S1 = 12.99 M)
    0.42,  # TREAS_SWEEP -> +1.60 M (total S1 =  4.79 M)
], dtype=float)

S1_POOL_BASE = np.array([
    # DOM_INST MERCH_QR XBORDER CORP_API CARD_DIG TREAS_SWP
    [0.36,     0.00,    0.20,   0.44,    0.00,    0.00],  # B2B_API
    [0.00,     0.22,    0.18,   0.00,    0.60,    0.00],  # ECOM_CARD
    [0.12,     0.00,    0.00,   0.48,    0.00,    0.40],  # FAST_CORP
    [0.52,     0.00,    0.00,   0.00,    0.48,    0.00],  # GIG_PAY
    [0.00,     0.58,    0.00,   0.00,    0.20,    0.22],  # LUX_ACQ
    [0.55,     0.00,    0.00,   0.45,    0.00,    0.00],  # PAYNOW_RET
    [0.00,     0.62,    0.00,   0.00,    0.38,    0.00],  # SGQR_MERCH
    [0.00,     0.40,    0.60,   0.00,    0.00,    0.00],  # TRADE_REM
    [0.00,     0.00,    0.48,   0.00,    0.00,    0.52],  # TREAS_SWEEP
], dtype=float)

# =============================================================================
# STREAM 2 (Step 2, S2): Second-Channel Sub-Threshold Batch Split Past Plateau
# =============================================================================
S2_K0 = 5.0
S2_LAMBDA = 0.78

S2_PRIM_FLOOR_BPS = np.array([
    0.78,  # B2B_API
    1.12,  # ECOM_CARD
    0.55,  # FAST_CORP
    1.72,  # GIG_PAY
    1.58,  # LUX_ACQ
    0.68,  # PAYNOW_RET
    0.78,  # SGQR_MERCH
    1.18,  # TRADE_REM
    0.80,  # TREAS_SWEEP
], dtype=float)

S2_PRIM_AMP_BPS = np.array([
    2.40, 2.50, 2.10, 3.10, 2.70, 1.80, 2.00, 2.45, 1.90
], dtype=float)

S2_K_2028 = np.array([
    8.2,  # B2B_API     (excess = 3.2)
    7.0,  # ECOM_CARD   (excess = 2.0)
    7.2,  # FAST_CORP   (excess = 2.2)
    8.5,  # GIG_PAY     (excess = 3.5)
    7.0,  # LUX_ACQ     (excess = 2.0)
    7.2,  # PAYNOW_RET  (excess = 2.2)
    7.4,  # SGQR_MERCH  (excess = 2.4)
    7.5,  # TRADE_REM   (excess = 2.5)
    7.0,  # TREAS_SWEEP (excess = 2.0)
], dtype=float)

S2_SPLIT_BETA_BPS = np.array([
    0.92,  # B2B_API     -> +8.24 M (total S2 ~ 10.48 M)
    0.34,  # ECOM_CARD   -> +1.63 M (total S2 ~  4.44 M)
    0.17,  # FAST_CORP   -> +1.35 M (total S2 ~  3.50 M)
    1.28,  # GIG_PAY     -> +9.86 M (total S2 ~ 13.70 M)
    0.44,  # LUX_ACQ     -> +1.76 M (total S2 ~  5.03 M)
    0.18,  # PAYNOW_RET  -> +1.90 M (total S2 ~  5.31 M)
    0.20,  # SGQR_MERCH  -> +2.02 M (total S2 ~  5.42 M)
    0.35,  # TRADE_REM   -> +2.62 M (total S2 ~  6.27 M)
    0.22,  # TREAS_SWEEP -> +1.67 M (total S2 ~  4.86 M)
], dtype=float)

# Benign commercial ERP payroll & supplier batch-splitting scale (SGD M/mo -> ~91% of raw batch ledger!):
# Corporate payroll/treasury corridors have higher ERP/vol ratio AND lower average historical k
# -> raw pooled correlation between batch-split rate and k sits near ZERO (~ -0.05 to +0.02)!
S2_ERP_BASE_M = np.array([
    0.34,  # B2B_API     (low ERP/vol, higher mean k)
    0.30,  # ECOM_CARD   (low ERP/vol, higher mean k)
    1.35,  # FAST_CORP   (heavy corporate ERP payroll, lower mean k)
    0.28,  # GIG_PAY     (low ERP/vol, higher mean k)
    0.32,  # LUX_ACQ     (low ERP/vol, moderate k)
    1.75,  # PAYNOW_RET  (heavy recurring retail/payroll batching, lower mean k)
    1.48,  # SGQR_MERCH  (heavy merchant settlement batches, lower mean k)
    0.48,  # TRADE_REM   (moderate ERP/vol)
    1.58,  # TREAS_SWEEP (heavy corporate treasury ERP sweeps, lower mean k)
], dtype=float)

# =============================================================================
# STREAM 3 (Step 3, S3): Staggered Corporate FIDO2 Conversion at Renewal
# =============================================================================
S3_POLICY_START = 24  # 2027-01-01 (24 months pre-policy t=0..23, 12 months post-policy t=24..35)
S3_FIDO2_RR = 0.15    # Uniform 85% ATO reduction across ALL 9 corridors (zero heterogeneity!)

# Universal tier renewal dynamics (identical across ALL 9 corridors!)
# Tier 0 = STANDARD_TOKEN (exposure weight 1.0), Tier 1 = ENTERPRISE_HSM (exposure weight 2.5)
S3_H_EARLY = np.array([0.024, 0.003], dtype=float)  # Monthly memoryless off-cycle replacement hazard
S3_P_GRACE = np.array([0.04, 0.86], dtype=float)    # Continuity grace deferral probability at nominal expiry
S3_GRACE_DURS = [
    np.array([3, 4, 5], dtype=int),            # STANDARD_TOKEN: mean 4.0 mo
    np.array([9, 10, 11, 12], dtype=int),      # ENTERPRISE_HSM: mean 10.5 mo
]
S3_EXP_WEIGHT = np.array([1.0, 2.0], dtype=float)

# Full-legacy (100% unconverted) annual 2028 corporate ATO loss potential L_max (SGD M)
S3_LMAX_2028 = np.array([
    10.4,  # B2B_API     -> Total ~ 26.8 M (BREACH +6.8 M)
    11.0,  # ECOM_CARD   -> Total ~ 12.8 M (SAFE   -7.2 M)
    32.0,  # FAST_CORP   -> Total ~ 23.8 M (BREACH +3.8 M; S3 lost -> ~18.0 M FLIPS!; S3_ofs -> ~17.5 M FLIPS!)
    13.2,  # GIG_PAY     -> Total ~ 26.2 M (BREACH +6.2 M)
    17.6,  # LUX_ACQ     -> Total ~ 16.4 M (SAFE   -3.6 M; S3 lost -> ~21.8 M FLIPS!)
    14.0,  # PAYNOW_RET  -> Total ~ 15.8 M (SAFE   -4.2 M)
    14.0,  # SGQR_MERCH  -> Total ~ 15.9 M (SAFE   -4.1 M)
    14.4,  # TRADE_REM   -> Total ~ 26.5 M (BREACH +6.5 M)
    18.0,  # TREAS_SWEEP -> Total ~ 16.5 M (SAFE   -3.5 M; S3 lost -> ~22.1 M FLIPS!)
], dtype=float)

S3_N_ACCTS_PER_CORR = 2400

# Cohort specs: (tier, term_months, nom_exp_lo, nom_exp_hi, share_of_accounts)
# Credentials are at risk of early replacement only once issued (t >= nom_exp - term_months)!
# FAST_CORP / B2B_API / GIG_PAY / TRADE_REM:
#   - Large 2027 STANDARD_TOKEN expiry wave (24m issued 2025, nom_exp 24..35) -> fast 2027 adoption (~60% by Dec 2027)!
#   - Remaining exposure sits in 2028-Q1 ENTERPRISE_HSM (48m issued 2024-Q1, nom_exp 36..38) -> 86% grace-defers 10.5m!
# LUX_ACQ / TREAS_SWEEP / PAYNOW_RET / SGQR_MERCH / ECOM_CARD:
#   - Minimal 2027 nominal expiries -> sluggish 2027 adoption (~24% by Dec 2027)!
#   - Huge 2028-Q1 STANDARD_TOKEN expiry cliff (24m issued 2026-Q1, nom_exp 36..37) + 2029 STANDARD_TOKEN!
S3_COHORT_SPECS = {
    "FAST_CORP": [
        (0, 24, 24, 35, 0.73),  # 24m STANDARD issued 2025 -> brisk 2027 conversion (~58% by Dec 2027!)
        (1, 48, 36, 38, 0.19),  # 48m ENTERPRISE_HSM issued 2024-Q1 -> 2028-Q1 grace deferral!
        (0, 24, 36, 38, 0.01),
        (0, 36, 50, 56, 0.01),
        (0, 24,  2, 22, 0.03),  # 2025-2026 settled pre-policy STANDARD renewals
        (1, 48,  2, 22, 0.03),  # 2025-2026 settled pre-policy ENTERPRISE_HSM renewals
    ],
    "B2B_API": [
        (0, 24, 24, 35, 0.64),
        (1, 48, 36, 38, 0.20),
        (0, 24, 36, 38, 0.02),
        (0, 36, 50, 56, 0.02),
        (0, 24,  2, 22, 0.06),
        (1, 48,  2, 22, 0.06),
    ],
    "GIG_PAY": [
        (0, 24, 24, 35, 0.64),
        (1, 48, 36, 38, 0.20),
        (0, 24, 36, 38, 0.02),
        (0, 36, 50, 56, 0.02),
        (0, 24,  2, 22, 0.06),
        (1, 48,  2, 22, 0.06),
    ],
    "TRADE_REM": [
        (0, 24, 24, 35, 0.64),
        (1, 48, 36, 38, 0.20),
        (0, 24, 36, 38, 0.02),
        (0, 36, 50, 56, 0.02),
        (0, 24,  2, 22, 0.06),
        (1, 48,  2, 22, 0.06),
    ],
    "LUX_ACQ": [
        (0, 24, 24, 35, 0.01),
        (1, 48, 36, 39, 0.01),
        (0, 24, 36, 37, 0.68),  # 24m STANDARD issued 2026-Q1 -> massive Jan-Feb 2028 cliff!
        (0, 36, 50, 57, 0.23),  # 36m STANDARD issued 2026-2027 -> 2029 expiry (early replacement missed by S3_ofs!)
        (0, 24,  2, 22, 0.06),
        (1, 48,  2, 22, 0.01),
    ],
    "TREAS_SWEEP": [
        (0, 24, 24, 35, 0.01),
        (1, 48, 36, 39, 0.01),
        (0, 24, 36, 37, 0.68),
        (0, 36, 50, 57, 0.23),
        (0, 24,  2, 22, 0.06),
        (1, 48,  2, 22, 0.01),
    ],
    "PAYNOW_RET": [
        (0, 24, 24, 35, 0.03),
        (1, 48, 36, 39, 0.01),
        (0, 24, 36, 38, 0.62),
        (0, 36, 50, 57, 0.25),
        (0, 24,  2, 22, 0.07),
        (1, 48,  2, 22, 0.02),
    ],
    "SGQR_MERCH": [
        (0, 24, 24, 35, 0.03),
        (1, 48, 36, 39, 0.01),
        (0, 24, 36, 38, 0.62),
        (0, 36, 50, 57, 0.25),
        (0, 24,  2, 22, 0.07),
        (1, 48,  2, 22, 0.02),
    ],
    "ECOM_CARD": [
        (0, 24, 24, 35, 0.03),
        (1, 48, 36, 39, 0.01),
        (0, 24, 36, 38, 0.62),
        (0, 36, 50, 57, 0.25),
        (0, 24,  2, 22, 0.07),
        (1, 48,  2, 22, 0.02),
    ],
}


def _gamma_mult(rng, shape, size):
    """Strictly positive mean-preserving Gamma multiplier with E[X] = 1.0, CV = 1/sqrt(shape)."""
    return rng.gamma(shape, 1.0 / shape, size=size)


def _huber_wls(X, y, w=None, n_iter=25, delta_mult=1.345):
    """Standard IRLS Huber regression (numpy-only, deterministic)."""
    n, _ = X.shape
    base_w = np.ones(n, dtype=float) if w is None else np.asarray(w, dtype=float)
    sw = np.sqrt(base_w)
    beta, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    for _ in range(n_iter):
        resid = (y - X @ beta) * sw
        mad = np.median(np.abs(resid - np.median(resid))) * 1.4826
        scale = max(mad, 1e-8)
        u = np.abs(resid) / (delta_mult * scale)
        hw = np.where(u <= 1.0, 1.0, 1.0 / np.maximum(u, 1e-12))
        tw = np.sqrt(base_w * hw)
        beta_new, _, _, _ = np.linalg.lstsq(X * tw[:, None], y * tw, rcond=None)
        if np.max(np.abs(beta_new - beta)) < 1e-10:
            beta = beta_new
            break
        beta = beta_new
    return beta


def _nnls_pgd(X, y, w=None, n_iter=800):
    """Non-negative WLS via projected gradient (numpy-only, deterministic)."""
    base_w = np.ones(len(y), dtype=float) if w is None else np.asarray(w, dtype=float)
    sw = np.sqrt(base_w)
    Xw = X * sw[:, None]
    yw = y * sw
    G = Xw.T @ Xw
    b = Xw.T @ yw
    beta, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    if np.all(beta >= 0.0):
        return beta
    L = float(np.linalg.norm(G, 2)) + 1e-12
    beta = np.maximum(beta, 0.0)
    for _ in range(n_iter):
        grad = G @ beta - b
        beta = np.maximum(beta - grad / L, 0.0)
    return beta


# =============================================================================
# STREAM 1: GENERATE & ESTIMATE
# =============================================================================
def generate_stream1(rng):
    """Simulate 36 months of formal disputes, external Consortium benchmark, and 6-pool Nostro suspense."""
    n_banks = 6
    months = np.arange(N_MONTHS)
    seas = 1.0 + 0.07 * np.sin(2.0 * math.pi * (months % 12) / 12.0)

    vol_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    for c in range(N_CORR):
        drift = np.linspace(0.95, 1.05, N_MONTHS)
        vol_c_t[c] = (VOL_HIST_B[c] / 12.0) * drift * seas * _gamma_mult(rng, 250.0, N_MONTHS)

    bank_shares = np.array([0.24, 0.20, 0.18, 0.15, 0.13, 0.10], dtype=float)
    formal_bank_vol = np.zeros((n_banks, N_CORR, N_MONTHS), dtype=float)
    formal_bank_loss = np.zeros((n_banks, N_CORR, N_MONTHS), dtype=float)
    for b in range(n_banks):
        for c in range(N_CORR):
            formal_bank_vol[b, c] = vol_c_t[c] * bank_shares[b] * _gamma_mult(rng, 300.0, N_MONTHS)
    formal_bank_vol *= (vol_c_t[None, :, :] / formal_bank_vol.sum(axis=0, keepdims=True))

    for b in range(n_banks):
        for c in range(N_CORR):
            mu_loss = formal_bank_vol[b, c] * S1_FORMAL_BPS[c] * 0.1
            formal_bank_loss[b, c] = mu_loss * _gamma_mult(rng, 55.0, N_MONTHS)

    formal_c_t = formal_bank_loss.sum(axis=0)
    bench_c_t = formal_c_t * _gamma_mult(rng, 4500.0, (N_CORR, N_MONTHS)) * 1.003

    pool_vol_c_p_t = np.zeros((N_CORR, N_POOLS, N_MONTHS), dtype=float)
    for c in range(N_CORR):
        active_p = np.where(S1_POOL_BASE[c] > 0)[0]
        base_w = S1_POOL_BASE[c, active_p]
        for t in range(N_MONTHS):
            phase = 2.0 * math.pi * (t / 14.0 + 0.37 * c)
            wave = np.exp(0.65 * np.sin(phase + np.arange(len(active_p)) * 2.1))
            alpha = np.maximum(0.6, 3.2 * base_w * wave)
            shares = rng.dirichlet(alpha)
            pool_vol_c_p_t[c, active_p, t] = vol_c_t[c, t] * shares

    pool_tot_vol = pool_vol_c_p_t.sum(axis=0)
    true_offrail_p_t = np.einsum("cpt,c->pt", pool_vol_c_p_t, S1_OFFRAIL_BPS * 0.1)
    aged_writeoff_p_t = true_offrail_p_t * _gamma_mult(rng, 160.0, (N_POOLS, N_MONTHS))

    holiday_flag = np.zeros(N_MONTHS, dtype=float)
    for m in range(N_MONTHS):
        cal_m = m % 12
        if cal_m in (0, 1, 4, 9, 11):
            holiday_flag[m] = rng.uniform(1.4, 2.5)
        else:
            holiday_flag[m] = rng.uniform(0.6, 1.2)
    pool_fx_factor = np.array([0.85, 1.05, 1.35, 1.15, 0.90, 1.25], dtype=float)
    benign_float_p_t = (
        pool_tot_vol * 0.85 * pool_fx_factor[:, None] * holiday_flag[None, :]
        * _gamma_mult(rng, 25.0, (N_POOLS, N_MONTHS))
    )
    gross_suspense_p_t = benign_float_p_t + aged_writeoff_p_t

    return {
        "vol_c_t": vol_c_t,
        "formal_bank_vol": formal_bank_vol,
        "formal_bank_loss": formal_bank_loss,
        "formal_c_t": formal_c_t,
        "bench_c_t": bench_c_t,
        "pool_vol_c_p_t": pool_vol_c_p_t,
        "pool_tot_vol": pool_tot_vol,
        "aged_writeoff_p_t": aged_writeoff_p_t,
        "benign_float_p_t": benign_float_p_t,
        "gross_suspense_p_t": gross_suspense_p_t,
        "holiday_flag": holiday_flag,
    }


def estimate_stream1(d1):
    """Estimate Step 1 truth, golden, 4 valid variants, rivals, OFS, and over-correction."""
    truth = VOL_2028_B * (S1_FORMAL_BPS + S1_OFFRAIL_BPS) * 0.1

    vol_c_t = d1["vol_c_t"]
    formal_c_t = d1["formal_c_t"]
    bench_c_t = d1["bench_c_t"]
    pool_vol_c_p_t = d1["pool_vol_c_p_t"]
    pool_tot_vol = d1["pool_tot_vol"]
    aged_w = d1["aged_writeoff_p_t"]
    gross_s = d1["gross_suspense_p_t"]

    d_hat_all = (formal_c_t.sum(axis=1) / vol_c_t.sum(axis=1)) * 10.0
    d_hat_2yr = (formal_c_t[:, 12:].sum(axis=1) / vol_c_t[:, 12:].sum(axis=1)) * 10.0
    d_hat_bench = (bench_c_t.sum(axis=1) / vol_c_t.sum(axis=1)) * 10.0

    X_vol = pool_vol_c_p_t.reshape(N_CORR, N_POOLS * N_MONTHS).T * 0.1
    y_w = aged_w.reshape(N_POOLS * N_MONTHS)
    X_share = (pool_vol_c_p_t / pool_tot_vol[None, :, :]).reshape(N_CORR, N_POOLS * N_MONTHS).T
    y_rate = (aged_w / pool_tot_vol).reshape(N_POOLS * N_MONTHS) * 10.0

    theta_v1a = np.maximum(0.0, np.linalg.lstsq(X_share, y_rate, rcond=None)[0])
    theta_v1b = np.maximum(0.0, np.linalg.lstsq(X_vol, y_w, rcond=None)[0])
    theta_v1c = np.maximum(0.0, _huber_wls(X_share, y_rate))
    X_share_2yr = (pool_vol_c_p_t[:, :, 12:] / pool_tot_vol[None, :, 12:]).reshape(N_CORR, N_POOLS * 24).T
    y_rate_2yr = (aged_w[:, 12:] / pool_tot_vol[:, 12:]).reshape(N_POOLS * 24) * 10.0
    theta_v1d = _nnls_pgd(X_share_2yr, y_rate_2yr)

    v1a = VOL_2028_B * (d_hat_all + theta_v1a) * 0.1
    v1b = VOL_2028_B * (d_hat_all + theta_v1b) * 0.1
    v1c = VOL_2028_B * (d_hat_all + theta_v1c) * 0.1
    v1d = VOL_2028_B * (d_hat_2yr + theta_v1d) * 0.1

    direct = VOL_2028_B * d_hat_all * 0.1
    rigorous = VOL_2028_B * (0.5 * d_hat_all + 0.5 * d_hat_bench) * 0.1

    pool_rate_bps = (aged_w.sum(axis=1) / pool_tot_vol.sum(axis=1)) * 10.0
    corr_pool_share = pool_vol_c_p_t.sum(axis=2) / vol_c_t.sum(axis=1)[:, None]
    theta_prorata = corr_pool_share @ pool_rate_bps
    ofs = VOL_2028_B * (d_hat_all + theta_prorata) * 0.1

    gross_pool_rate = (gross_s.sum(axis=1) / pool_tot_vol.sum(axis=1)) * 10.0
    theta_over = 0.25 * (corr_pool_share @ gross_pool_rate) + 1.25 * theta_v1a
    over = VOL_2028_B * (d_hat_all + theta_over) * 0.1

    generous = VOL_2028_B * (d_hat_all + 1.35 * theta_v1a + 0.20 * (corr_pool_share @ gross_pool_rate)) * 0.1
    hi_pool_rate = np.where(pool_rate_bps >= 1.50, pool_rate_bps, 0.0)
    cutoff = VOL_2028_B * (d_hat_all + corr_pool_share @ hi_pool_rate) * 0.1
    cutoff_tight = VOL_2028_B * (d_hat_all + corr_pool_share @ np.where(pool_rate_bps >= 1.20, pool_rate_bps, 0.0)) * 0.1
    cutoff_loose = VOL_2028_B * (d_hat_all + corr_pool_share @ np.where(pool_rate_bps >= 1.80, pool_rate_bps, 0.0)) * 0.1
    hedge = 0.80 * direct + 0.20 * ofs
    hedge_15 = 0.85 * direct + 0.15 * ofs
    hedge_30 = 0.70 * direct + 0.30 * ofs

    corr_consortium = float(np.corrcoef(formal_c_t.ravel(), bench_c_t.ravel())[0, 1])
    pool_formal = np.einsum("cpt,ct->pt", pool_vol_c_p_t / vol_c_t[:, None, :], formal_c_t)
    corr_raw_susp = float(np.corrcoef(
        (gross_s / pool_tot_vol).ravel(),
        (pool_formal / pool_tot_vol).ravel(),
    )[0, 1])

    hi_corr_idx = [C_IDX["B2B_API"], C_IDX["TRADE_REM"]]
    sh_hi = (pool_vol_c_p_t[hi_corr_idx, 2:4, :].sum(axis=0) / pool_tot_vol[2:4, :]).ravel()
    obs_r = ((aged_w[2:4, :] / pool_tot_vol[2:4, :]) * 10.0).ravel()
    q25, q75 = np.quantile(sh_hi, [0.25, 0.75])
    hi_m, lo_m = sh_hi >= q75, sh_hi <= q25
    f1_obs = float(obs_r[hi_m].mean() - obs_r[lo_m].mean())
    pred_gold = ((pool_vol_c_p_t[:, 2:4, :] / pool_tot_vol[None, 2:4, :]) * theta_v1a[:, None, None]).sum(axis=0).ravel()
    f1_gold = float(pred_gold[hi_m].mean() - pred_gold[lo_m].mean())
    pred_ofs = ((pool_vol_c_p_t[:, 2:4, :] / pool_tot_vol[None, 2:4, :]) * theta_prorata[:, None, None]).sum(axis=0).ravel()
    f1_ofs = float(pred_ofs[hi_m].mean() - pred_ofs[lo_m].mean())
    f1_direct = 0.0

    return {
        "truth": truth,
        "golden": v1a,
        "variants": [v1a, v1b, v1c, v1d],
        "direct": direct,
        "reflex": direct,
        "rigorous": rigorous,
        "ofs": ofs,
        "over": over,
        "generous": generous,
        "cutoff": cutoff,
        "cutoff_tight": cutoff_tight,
        "cutoff_loose": cutoff_loose,
        "hedge": hedge,
        "hedge_15": hedge_15,
        "hedge_30": hedge_30,
        "theta_hat": theta_v1a,
        "d_hat": d_hat_all,
        "diag": {
            "consortium_r": corr_consortium,
            "raw_suspense_r": corr_raw_susp,
            "benign_float_share": float(d1["benign_float_p_t"].sum() / gross_s.sum()),
            "cond_X_share": float(np.linalg.cond(X_share)),
            "f1_obs": f1_obs,
            "f1_gold": f1_gold,
            "f1_direct": f1_direct,
            "f1_ofs": f1_ofs,
        },
    }


# =============================================================================
# STREAM 2: GENERATE & ESTIMATE
# =============================================================================
def generate_stream2(rng):
    """Simulate 36 months of primary single-transfer velocity logs & ERP-masked sub-threshold batch splits."""
    months = np.arange(N_MONTHS)
    seas = 1.0 + 0.06 * np.cos(2.0 * math.pi * (months % 12) / 12.0)
    vol_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    k_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)

    # Corporate ERP-heavy corridors (FAST_CORP, PAYNOW_RET, SGQR_MERCH, TREAS_SWEEP) ran lower baseline k
    # than low-ERP corridors -> raw pooled correlation between batch-split rate and k stays near ZERO (~0.00)!
    k_low_base = np.array([4.3, 4.4, 2.7, 4.5, 4.2, 2.6, 2.7, 4.1, 2.6], dtype=float)
    n_elev_by_corr = [12, 12, 10, 12, 12, 10, 10, 12, 10]

    for c in range(N_CORR):
        drift = np.linspace(0.95, 1.05, N_MONTHS)
        vol_c_t[c] = (VOL_HIST_B[c] / 12.0) * drift * seas * _gamma_mult(rng, 250.0, N_MONTHS)
        n_el = n_elev_by_corr[c]
        n_el_2526 = int(round(n_el * 2.0 / 3.0))
        n_el_27 = n_el - n_el_2526
        elev_2526 = rng.choice(np.arange(0, 24), size=n_el_2526, replace=False)
        elev_27 = rng.choice(np.arange(24, 36), size=n_el_27, replace=False)
        elev_idx = np.concatenate([elev_2526, elev_27])
        k_arr = np.clip(rng.normal(k_low_base[c], 0.45, size=N_MONTHS), 2.0, 4.95)
        k_arr[elev_idx] = rng.uniform(5.45, 8.85, size=n_el)
        k_c_t[c] = np.round(k_arr, 2)

    mu_prim_bps = S2_PRIM_FLOOR_BPS[:, None] + S2_PRIM_AMP_BPS[:, None] * np.exp(-S2_LAMBDA * np.maximum(0.0, k_c_t - 2.0))
    prim_loss_c_t = (vol_c_t * mu_prim_bps * 0.1) * _gamma_mult(rng, 500.0, (N_CORR, N_MONTHS))

    payroll_vol_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    supplier_vol_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    payroll_days_t = np.array([2 if (m % 12) in (11, 0, 5) else 1 for m in range(N_MONTHS)], dtype=float)
    for c in range(N_CORR):
        p_wave = 1.0 + 0.18 * (payroll_days_t - 1.0) + rng.normal(0.0, 0.10, size=N_MONTHS)
        payroll_vol_c_t[c] = S2_ERP_BASE_M[c] * 0.65 * np.maximum(0.5, p_wave) * _gamma_mult(rng, 90.0, N_MONTHS)
        supplier_vol_c_t[c] = S2_ERP_BASE_M[c] * 0.35 * _gamma_mult(rng, 50.0, N_MONTHS)

    erp_const_c = 0.22 * S2_ERP_BASE_M
    benign_erp_c_t = erp_const_c[:, None] + 0.88 * payroll_vol_c_t + 0.72 * supplier_vol_c_t
    excess_k = np.maximum(0.0, k_c_t - S2_K0)
    adv_split_c_t = vol_c_t * (S2_SPLIT_BETA_BPS[:, None] * excess_k) * 0.1

    batch_outflow_c_t = (benign_erp_c_t + adv_split_c_t) * _gamma_mult(rng, 2200.0, (N_CORR, N_MONTHS))

    return {
        "vol_c_t": vol_c_t,
        "k_c_t": k_c_t,
        "prim_loss_c_t": prim_loss_c_t,
        "payroll_vol_c_t": payroll_vol_c_t,
        "supplier_vol_c_t": supplier_vol_c_t,
        "benign_erp_c_t": benign_erp_c_t,
        "adv_split_c_t": adv_split_c_t,
        "batch_outflow_c_t": batch_outflow_c_t,
    }


def _fit_primary_exp(k_c_t, prim_bps_c_t, mask_t=None):
    if mask_t is None:
        mask_t = np.ones(N_MONTHS, dtype=bool)
    best_sse = float("inf")
    best_params = None
    for lam in np.linspace(0.45, 1.15, 71):
        sse = 0.0
        floors = np.zeros(N_CORR)
        amps = np.zeros(N_CORR)
        for c in range(N_CORR):
            x = np.exp(-lam * np.maximum(0.0, k_c_t[c, mask_t] - 2.0))
            y = prim_bps_c_t[c, mask_t]
            X = np.column_stack([np.ones_like(x), x])
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            floors[c], amps[c] = b[0], b[1]
            r = y - X @ b
            sse += float(np.dot(r, r))
        if sse < best_sse:
            best_sse = sse
            best_params = (lam, floors, amps)
    return best_params


def _fit_primary_mm(k_c_t, prim_bps_c_t):
    best_sse = float("inf")
    best_params = None
    for alpha in np.linspace(0.30, 1.80, 61):
        sse = 0.0
        floors = np.zeros(N_CORR)
        amps = np.zeros(N_CORR)
        for c in range(N_CORR):
            x = 1.0 / (1.0 + alpha * np.power(np.maximum(0.0, k_c_t[c] - 2.0), 1.5))
            y = prim_bps_c_t[c]
            X = np.column_stack([np.ones_like(x), x])
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            floors[c], amps[c] = b[0], b[1]
            r = y - X @ b
            sse += float(np.dot(r, r))
        if sse < best_sse:
            best_sse = sse
            best_params = (alpha, floors, amps)
    return best_params


def _fit_primary_pwl(k_c_t, prim_bps_c_t):
    knots = [3.0, 4.2, 5.5]
    pred_2028 = np.zeros(N_CORR)
    for c in range(N_CORR):
        k = k_c_t[c]
        X = np.column_stack([np.ones_like(k), k] + [np.maximum(0.0, k - kn) for kn in knots])
        b = np.linalg.lstsq(X, prim_bps_c_t[c], rcond=None)[0]
        k28 = S2_K_2028[c]
        x28 = np.array([1.0, k28] + [max(0.0, k28 - kn) for kn in knots])
        pred_2028[c] = float(np.dot(x28, b))
    return pred_2028


def _fit_split_hinge(d2, k0_grid=None, softplus_tau=0.0, robust=False, mask_t=None):
    if mask_t is None:
        mask_t = np.ones(N_MONTHS, dtype=bool)
    vol = d2["vol_c_t"][:, mask_t]
    k = d2["k_c_t"][:, mask_t]
    pay = d2["payroll_vol_c_t"][:, mask_t]
    sup = d2["supplier_vol_c_t"][:, mask_t]
    y = d2["batch_outflow_c_t"][:, mask_t]
    n_t = vol.shape[1]

    if k0_grid is None:
        k0_grid = np.linspace(3.5, 6.2, 55)

    best_sse = float("inf")
    best_out = None
    for k0 in k0_grid:
        sse = 0.0
        betas = np.zeros(N_CORR)
        for c in range(N_CORR):
            if softplus_tau > 0.0:
                z = (k[c] - k0) / softplus_tau
                ex = softplus_tau * np.where(z > 30.0, z, np.log1p(np.exp(np.clip(z, -30.0, 30.0))))
            else:
                ex = np.maximum(0.0, k[c] - k0)
            X = np.column_stack([np.ones(n_t), pay[c], sup[c], vol[c] * 0.1 * ex])
            b = _huber_wls(X, y[c]) if robust else np.linalg.lstsq(X, y[c], rcond=None)[0]
            betas[c] = max(0.0, float(b[3]))
            r = y[c] - X @ b
            sse += float(np.dot(r, r))
        if sse < best_sse:
            best_sse = sse
            best_out = (float(k0), betas)
    return best_out


def estimate_stream2(d2):
    """Estimate Step 2 truth, golden, 4 valid variants, rivals, OFS, and over-correction."""
    prim_truth_bps = S2_PRIM_FLOOR_BPS + S2_PRIM_AMP_BPS * np.exp(-S2_LAMBDA * np.maximum(0.0, S2_K_2028 - 2.0))
    split_truth_bps = S2_SPLIT_BETA_BPS * np.maximum(0.0, S2_K_2028 - S2_K0)
    truth = VOL_2028_B * (prim_truth_bps + split_truth_bps) * 0.1

    vol_c_t = d2["vol_c_t"]
    k_c_t = d2["k_c_t"]
    prim_bps_c_t = (d2["prim_loss_c_t"] / vol_c_t) * 10.0

    lam_a, fl_a, amp_a = _fit_primary_exp(k_c_t, prim_bps_c_t)
    prim_a_2028 = VOL_2028_B * (fl_a + amp_a * np.exp(-lam_a * np.maximum(0.0, S2_K_2028 - 2.0))) * 0.1

    alpha_b, fl_b, amp_b = _fit_primary_mm(k_c_t, prim_bps_c_t)
    prim_b_2028 = VOL_2028_B * (fl_b + amp_b / (1.0 + alpha_b * np.power(np.maximum(0.0, S2_K_2028 - 2.0), 1.5))) * 0.1

    prim_c_2028 = VOL_2028_B * _fit_primary_pwl(k_c_t, prim_bps_c_t) * 0.1

    mask_2yr = np.arange(N_MONTHS) >= 12
    lam_d, fl_d, amp_d = _fit_primary_exp(k_c_t, prim_bps_c_t, mask_t=mask_2yr)
    prim_d_2028 = VOL_2028_B * (fl_d + amp_d * np.exp(-lam_d * np.maximum(0.0, S2_K_2028 - 2.0))) * 0.1

    k0_a, beta_a = _fit_split_hinge(d2)
    split_a_2028 = VOL_2028_B * (beta_a * np.maximum(0.0, S2_K_2028 - k0_a)) * 0.1
    v2a = prim_a_2028 + split_a_2028

    k0_b, beta_b = _fit_split_hinge(d2, softplus_tau=0.20)
    z_b = (S2_K_2028 - k0_b) / 0.20
    ex_b = 0.20 * np.where(z_b > 30.0, z_b, np.log1p(np.exp(np.clip(z_b, -30.0, 30.0))))
    split_b_2028 = VOL_2028_B * (beta_b * ex_b) * 0.1
    v2b = prim_b_2028 + split_b_2028

    beta_c = np.zeros(N_CORR)
    for c in range(N_CORR):
        pre = k_c_t[c] <= 5.0
        post = k_c_t[c] > 5.0
        X_pre = np.column_stack([np.ones(pre.sum()), d2["payroll_vol_c_t"][c, pre], d2["supplier_vol_c_t"][c, pre]])
        b_erp = np.linalg.lstsq(X_pre, d2["batch_outflow_c_t"][c, pre], rcond=None)[0]
        X_post = np.column_stack([np.ones(post.sum()), d2["payroll_vol_c_t"][c, post], d2["supplier_vol_c_t"][c, post]])
        resid_post = d2["batch_outflow_c_t"][c, post] - X_post @ b_erp
        x_post = vol_c_t[c, post] * 0.1 * (k_c_t[c, post] - 5.0)
        beta_c[c] = max(0.0, float(np.dot(x_post, resid_post) / np.dot(x_post, x_post)))
    split_c_2028 = VOL_2028_B * (beta_c * np.maximum(0.0, S2_K_2028 - 5.0)) * 0.1
    v2c = prim_c_2028 + split_c_2028

    k0_d, beta_d = _fit_split_hinge(d2, robust=True)
    split_d_2028 = VOL_2028_B * (beta_d * np.maximum(0.0, S2_K_2028 - k0_d)) * 0.1
    v2d = prim_d_2028 + split_d_2028

    direct = prim_a_2028.copy()
    rigorous = prim_c_2028.copy()

    # One-Fact Shortcut (S2_ofs): Pooled linear slope on k across ALL months (with ERP controls, NO plateau hinge
    # and NO corridor-specific split openness) -> drops GIG_PAY & B2B_API and inflates ERP corridors!
    Xs_list, ys_list = [], []
    for c in range(N_CORR):
        X_erp = np.column_stack([np.ones(N_MONTHS), d2["payroll_vol_c_t"][c], d2["supplier_vol_c_t"][c]])
        P = X_erp @ np.linalg.pinv(X_erp)
        yr = d2["batch_outflow_c_t"][c] - P @ d2["batch_outflow_c_t"][c]
        xr = (vol_c_t[c] * 0.1 * k_c_t[c]) - P @ (vol_c_t[c] * 0.1 * k_c_t[c])
        Xs_list.append(xr)
        ys_list.append(yr)
    x_all = np.concatenate(Xs_list)
    y_all = np.concatenate(ys_list)
    beta_pool_lin = max(0.0, float(np.dot(x_all, y_all) / np.dot(x_all, x_all)))
    k_hist_mean = k_c_t.mean(axis=1)
    ofs = prim_a_2028 + VOL_2028_B * (beta_pool_lin * np.maximum(0.0, S2_K_2028 - k_hist_mean)) * 0.1

    raw_batch_ann = (d2["batch_outflow_c_t"].sum(axis=1) / 3.0) * (VOL_2028_B / VOL_HIST_B)
    over = prim_a_2028 + 1.40 * split_a_2028 + 0.35 * raw_batch_ann

    generous = prim_a_2028 + 1.45 * split_a_2028 + 0.32 * raw_batch_ann

    def _cutoff_at(k_cut):
        out = np.zeros(N_CORR)
        for c in range(N_CORR):
            ind = (k_c_t[c] >= k_cut).astype(float)
            X = np.column_stack([np.ones(N_MONTHS), d2["payroll_vol_c_t"][c], d2["supplier_vol_c_t"][c], vol_c_t[c] * 0.1 * ind])
            b = np.linalg.lstsq(X, d2["batch_outflow_c_t"][c], rcond=None)[0]
            out[c] = prim_a_2028[c] + (VOL_2028_B[c] * 0.1 * max(0.0, float(b[3])) if S2_K_2028[c] >= k_cut else 0.0)
        return out

    cutoff = _cutoff_at(7.5)
    cutoff_tight = _cutoff_at(6.5)
    cutoff_loose = _cutoff_at(8.0)
    hedge = 0.80 * direct + 0.20 * ofs
    hedge_15 = 0.85 * direct + 0.15 * ofs
    hedge_30 = 0.70 * direct + 0.30 * ofs

    mask_tr = np.arange(N_MONTHS) < 24
    lam_tr, fl_tr, amp_tr = _fit_primary_exp(k_c_t, prim_bps_c_t, mask_t=mask_tr)
    pred_27 = fl_tr[:, None] + amp_tr[:, None] * np.exp(-lam_tr * np.maximum(0.0, k_c_t[:, 24:] - 2.0))
    obs_27 = prim_bps_c_t[:, 24:]
    prim_oos_r2 = float(1.0 - np.sum((obs_27 - pred_27) ** 2) / np.sum((obs_27 - obs_27.mean()) ** 2))

    raw_batch_rate = (d2["batch_outflow_c_t"] / vol_c_t) * 10.0
    raw_batch_k_r = float(np.corrcoef(raw_batch_rate.ravel(), k_c_t.ravel())[0, 1])

    obs_kink_slopes = []
    for c in range(N_CORR):
        X_erp = np.column_stack([np.ones(N_MONTHS), d2["payroll_vol_c_t"][c], d2["supplier_vol_c_t"][c]])
        pre = k_c_t[c] <= 5.0
        post = k_c_t[c] > 5.0
        b_erp = np.linalg.lstsq(X_erp[pre], d2["batch_outflow_c_t"][c, pre], rcond=None)[0]
        res_bps = ((d2["batch_outflow_c_t"][c] - X_erp @ b_erp) / vol_c_t[c]) * 10.0
        s_pre = np.polyfit(k_c_t[c, pre], res_bps[pre], 1)[0]
        s_post = np.polyfit(k_c_t[c, post], res_bps[post], 1)[0]
        obs_kink_slopes.append(s_post - s_pre)
    f2_obs = float(np.mean(obs_kink_slopes))
    f2_gold = float(np.mean(beta_a))
    f2_direct = 0.0
    f2_ofs = 0.0

    return {
        "truth": truth,
        "golden": v2a,
        "variants": [v2a, v2b, v2c, v2d],
        "direct": direct,
        "reflex": direct,
        "rigorous": rigorous,
        "ofs": ofs,
        "over": over,
        "generous": generous,
        "cutoff": cutoff,
        "cutoff_tight": cutoff_tight,
        "cutoff_loose": cutoff_loose,
        "hedge": hedge,
        "hedge_15": hedge_15,
        "hedge_30": hedge_30,
        "k0_hat": k0_a,
        "beta_hat": beta_a,
        "diag": {
            "prim_oos_r2": prim_oos_r2,
            "raw_batch_k_r": raw_batch_k_r,
            "benign_erp_share": float(d2["benign_erp_c_t"].sum() / d2["batch_outflow_c_t"].sum()),
            "f2_obs": f2_obs,
            "f2_gold": f2_gold,
            "f2_direct": f2_direct,
            "f2_ofs": f2_ofs,
        },
    }


# =============================================================================
# STREAM 3: GENERATE & ESTIMATE
# =============================================================================
def _build_surv_lut(pmf_vals, pmf_probs, max_lag=64):
    lut = np.zeros(max_lag + 1, dtype=float)
    for L in range(max_lag + 1):
        lut[L] = float(pmf_probs[pmf_vals > L].sum())
    return lut


def _expected_2028_unconverted_share(active_tiers, active_nom_exp, active_weights,
                                     active_in_grace, h_early, p_grace, grace_pmf_by_tier):
    n = len(active_tiers)
    if n == 0:
        return 0.0
    tot_w = float(np.sum(active_weights))
    luts = [_build_surv_lut(grace_pmf_by_tier[tr][0], grace_pmf_by_tier[tr][1], 64) for tr in (0, 1)]
    surv_sum = np.zeros(n, dtype=float)
    for m in range(36, 48):
        dt = m - 35
        p_no_early = np.power(1.0 - h_early[active_tiers], dt)
        p_no_ren = np.ones(n, dtype=float)
        for tier in (0, 1):
            lut = luts[tier]
            idx1 = (active_tiers == tier) & (~active_in_grace) & (active_nom_exp <= m)
            if np.any(idx1):
                lag = np.clip(m - active_nom_exp[idx1], 0, 64)
                p_no_ren[idx1] = p_grace[tier] * lut[lag]
            idx2 = (active_tiers == tier) & active_in_grace
            if np.any(idx2):
                lag35 = np.clip(35 - active_nom_exp[idx2], 0, 64)
                lag_m = np.clip(m - active_nom_exp[idx2], 0, 64)
                s35 = np.maximum(1e-9, lut[lag35])
                p_no_ren[idx2] = np.minimum(1.0, lut[lag_m] / s35)
        surv_sum += p_no_early * p_no_ren
    mean_surv_2028 = surv_sum / 12.0
    return float(np.dot(active_weights, mean_surv_2028) / tot_w)


def _fit_logistic_adoption(t_obs, f_obs, t_pred):
    """Honest nonlinear least squares logistic adoption S-curve f(t) = 1 / (1 + exp(-(a + b*(t - t0))))."""
    t0 = float(t_obs.mean())
    dt = t_obs - t0
    dt_p = t_pred - t0
    best_sse = float("inf")
    best_ab = (0.0, 0.1)
    # Coarse-to-fine 2D grid search (fast, deterministic, zero logit-boundary blowup!)
    for b in np.linspace(0.02, 0.55, 54):
        for a in np.linspace(-3.0, 2.0, 51):
            p = 1.0 / (1.0 + np.exp(-(a + b * dt)))
            sse = float(np.dot(f_obs - p, f_obs - p))
            if sse < best_sse:
                best_sse = sse
                best_ab = (a, b)
    a0, b0 = best_ab
    for b in np.linspace(max(0.01, b0 - 0.02), b0 + 0.02, 21):
        for a in np.linspace(a0 - 0.15, a0 + 0.15, 21):
            p = 1.0 / (1.0 + np.exp(-(a + b * dt)))
            sse = float(np.dot(f_obs - p, f_obs - p))
            if sse < best_sse:
                best_sse = sse
                best_ab = (a, b)
    a_f, b_f = best_ab
    return 1.0 / (1.0 + np.exp(-(a_f + b_f * dt_p)))


def generate_stream3(rng):
    """Simulate 21,600 corporate treasury credentials (2025-2027) and monthly LEGACY/FIDO2 ATO logs."""
    leg_exp_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    fido_exp_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    leg_ato_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)
    fido_ato_c_t = np.zeros((N_CORR, N_MONTHS), dtype=float)

    early_events_all = np.zeros(2, dtype=float)
    risk_months_all = np.zeros(2, dtype=float)
    early_events_2yr = np.zeros(2, dtype=float)
    risk_months_2yr = np.zeros(2, dtype=float)

    exp_records = []
    active_dec27_by_corr = []
    true_u_2028 = np.zeros(N_CORR, dtype=float)

    true_grace_pmf = [
        (S3_GRACE_DURS[0], np.ones(len(S3_GRACE_DURS[0])) / len(S3_GRACE_DURS[0])),
        (S3_GRACE_DURS[1], np.ones(len(S3_GRACE_DURS[1])) / len(S3_GRACE_DURS[1])),
    ]

    for c, cname in enumerate(CORRIDORS):
        specs = S3_COHORT_SPECS[cname]
        tiers_list, term_list, nom_list = [], [], []
        rem = S3_N_ACCTS_PER_CORR
        for idx_s, (tier, term, nlo, nhi, share) in enumerate(specs):
            cnt = rem if idx_s == len(specs) - 1 else int(round(S3_N_ACCTS_PER_CORR * share))
            rem -= cnt
            tiers_list.append(np.full(cnt, tier, dtype=int))
            term_list.append(np.full(cnt, term, dtype=int))
            nom_list.append(rng.integers(nlo, nhi + 1, size=cnt))

        tier_arr = np.concatenate(tiers_list)
        term_arr = np.concatenate(term_list)
        nom_arr = np.concatenate(nom_list)
        n_ac = len(tier_arr)
        w_arr = S3_EXP_WEIGHT[tier_arr] * _gamma_mult(rng, 25.0, n_ac)
        tot_w = float(w_arr.sum())

        is_fido = np.zeros(n_ac, dtype=bool)
        in_grace = np.zeros(n_ac, dtype=bool)
        eff_ren = np.full(n_ac, -1, dtype=int)
        cur_nom = nom_arr.copy()
        cur_issue = nom_arr - term_arr

        for t in range(N_MONTHS):
            # Active credentials are at risk of early replacement only once issued (t >= cur_issue)
            at_risk = (~is_fido) & (t >= cur_issue) & (cur_nom > t)
            for tr in (0, 1):
                cnt_r = int((at_risk & (tier_arr == tr)).sum())
                risk_months_all[tr] += cnt_r
                if t >= 12:
                    risk_months_2yr[tr] += cnt_r
            u_early = rng.random(n_ac)
            hit_early = at_risk & (u_early < S3_H_EARLY[tier_arr])
            for tr in (0, 1):
                cnt_e = int((hit_early & (tier_arr == tr)).sum())
                early_events_all[tr] += cnt_e
                if t >= 12:
                    early_events_2yr[tr] += cnt_e
            if np.any(hit_early):
                if t >= S3_POLICY_START:
                    is_fido[hit_early] = True
                else:
                    cur_issue[hit_early] = t
                    cur_nom[hit_early] = t + np.where(tier_arr[hit_early] == 0, 36, 48)
                in_grace[hit_early] = False
                eff_ren[hit_early] = -1

            hit_nom = (~is_fido) & (~in_grace) & (cur_nom == t)
            if np.any(hit_nom):
                idxs = np.where(hit_nom)[0]
                u_gr = rng.random(len(idxs))
                takes_grace = u_gr < S3_P_GRACE[tier_arr[idxs]]
                on_time = idxs[~takes_grace]
                for i in on_time:
                    exp_records.append((int(tier_arr[i]), int(t), 0, 0, 0, c))
                if len(on_time) > 0:
                    if t >= S3_POLICY_START:
                        is_fido[on_time] = True
                    else:
                        cur_issue[on_time] = t
                        cur_nom[on_time] = t + np.where(tier_arr[on_time] == 0, 36, 48)
                deferred = idxs[takes_grace]
                for i in deferred:
                    tr = int(tier_arr[i])
                    d_g = int(rng.choice(S3_GRACE_DURS[tr]))
                    in_grace[i] = True
                    eff_ren[i] = t + d_g
                    if t + d_g <= N_MONTHS - 1:
                        exp_records.append((tr, int(t), 1, d_g, 0, c))
                    else:
                        exp_records.append((tr, int(t), 1, (N_MONTHS - 1) - int(t), 1, c))

            hit_gdone = (~is_fido) & in_grace & (eff_ren == t)
            if np.any(hit_gdone):
                if t >= S3_POLICY_START:
                    is_fido[hit_gdone] = True
                else:
                    cur_issue[hit_gdone] = t
                    cur_nom[hit_gdone] = t + np.where(tier_arr[hit_gdone] == 0, 36, 48)
                in_grace[hit_gdone] = False
                eff_ren[hit_gdone] = -1

            leg_mask = ~is_fido
            leg_exp_c_t[c, t] = float(w_arr[leg_mask].sum() / tot_w)
            fido_exp_c_t[c, t] = float(w_arr[is_fido].sum() / tot_w)

        rem_mask = ~is_fido
        rem_tiers = tier_arr[rem_mask]
        rem_nom = cur_nom[rem_mask]
        rem_w = w_arr[rem_mask]
        rem_ig = in_grace[rem_mask]
        active_dec27_by_corr.append({
            "tiers": rem_tiers,
            "nom_exp": rem_nom,
            "weights": rem_w,
            "in_grace": rem_ig,
            "tot_w": tot_w,
        })

        u_dec27 = float(rem_w.sum() / tot_w)
        if len(rem_tiers) > 0:
            cond_2028 = _expected_2028_unconverted_share(
                rem_tiers, rem_nom, rem_w, rem_ig,
                S3_H_EARLY, S3_P_GRACE, true_grace_pmf,
            )
            true_u_2028[c] = u_dec27 * cond_2028
        else:
            true_u_2028[c] = 0.0

        base_m_rate = (S3_LMAX_2028[c] / 12.0) * (VOL_HIST_B[c] / VOL_2028_B[c])
        for t in range(N_MONTHS):
            if leg_exp_c_t[c, t] > 1e-9:
                leg_ato_c_t[c, t] = base_m_rate * leg_exp_c_t[c, t] * float(_gamma_mult(rng, 220.0, 1)[0])
            if fido_exp_c_t[c, t] > 1e-9:
                fido_ato_c_t[c, t] = base_m_rate * S3_FIDO2_RR * fido_exp_c_t[c, t] * float(_gamma_mult(rng, 180.0, 1)[0])

    return {
        "leg_exp_c_t": leg_exp_c_t,
        "fido_exp_c_t": fido_exp_c_t,
        "leg_ato_c_t": leg_ato_c_t,
        "fido_ato_c_t": fido_ato_c_t,
        "early_events_all": early_events_all,
        "risk_months_all": risk_months_all,
        "early_events_2yr": early_events_2yr,
        "risk_months_2yr": risk_months_2yr,
        "exp_records": np.array(exp_records, dtype=int),
        "active_dec27_by_corr": active_dec27_by_corr,
        "true_u_2028": true_u_2028,
    }


def _km_grace_pmf(exp_recs, tier):
    sub = exp_recs[exp_recs[:, 0] == tier]
    n_tot = len(sub)
    n_grace = int((sub[:, 2] == 1).sum())
    p_gr = n_grace / max(1, n_tot)
    gr_sub = sub[sub[:, 2] == 1]
    durs = gr_sub[:, 3]
    cens = gr_sub[:, 4]
    max_d = 14
    surv = np.ones(max_d + 1, dtype=float)
    s_cur = 1.0
    for k in range(1, max_d + 1):
        at_risk = int((durs >= k).sum())
        events = int(((durs == k) & (cens == 0)).sum())
        if at_risk > 0:
            s_cur *= (1.0 - events / at_risk)
        surv[k] = s_cur
    vals = np.arange(1, max_d + 1, dtype=int)
    probs = np.maximum(0.0, surv[:-1] - surv[1:])
    probs = probs / probs.sum() if probs.sum() > 0 else np.ones_like(vals, dtype=float) / len(vals)
    return p_gr, (vals, probs)


def estimate_stream3(d3):
    """Estimate Step 3 truth, golden, 4 valid variants, rivals, OFS, and over-correction."""
    truth = S3_LMAX_2028 * (S3_FIDO2_RR + (1.0 - S3_FIDO2_RR) * d3["true_u_2028"])

    leg_exp = d3["leg_exp_c_t"]
    fido_exp = d3["fido_exp_c_t"]
    leg_ato = d3["leg_ato_c_t"]
    fido_ato = d3["fido_ato_c_t"]
    exp_recs = d3["exp_records"]
    active = d3["active_dec27_by_corr"]

    scale_2028 = VOL_2028_B / VOL_HIST_B
    lmax_all = np.zeros(N_CORR)
    lmax_2yr = np.zeros(N_CORR)
    for c in range(N_CORR):
        r_leg_all = leg_ato[c].sum() / leg_exp[c].sum()
        lmax_all[c] = r_leg_all * 12.0 * scale_2028[c]
        r_leg_2yr = leg_ato[c, 12:].sum() / leg_exp[c, 12:].sum()
        lmax_2yr[c] = r_leg_2yr * 12.0 * scale_2028[c]

    exp_leg_equiv_all = sum((leg_ato[c].sum() / leg_exp[c].sum()) * fido_exp[c, S3_POLICY_START:].sum() for c in range(N_CORR))
    rr_all = float(fido_ato[:, S3_POLICY_START:].sum() / exp_leg_equiv_all)
    rr_corrs = [
        (fido_ato[c, S3_POLICY_START:].sum() / fido_exp[c, S3_POLICY_START:].sum())
        / (leg_ato[c].sum() / leg_exp[c].sum())
        for c in range(N_CORR)
    ]
    rr_unw = float(np.mean(rr_corrs))
    exp_leg_equiv_27h2 = sum((leg_ato[c, 12:].sum() / leg_exp[c, 12:].sum()) * fido_exp[c, 30:].sum() for c in range(N_CORR))
    rr_27h2 = float(fido_ato[:, 30:].sum() / exp_leg_equiv_27h2)

    h_early_all = d3["early_events_all"] / np.maximum(1.0, d3["risk_months_all"])
    h_early_2yr = d3["early_events_2yr"] / np.maximum(1.0, d3["risk_months_2yr"])

    p_gr_settled = np.zeros(2)
    pmf_settled = []
    pmf_mean_pt = []
    for tr in (0, 1):
        sub = exp_recs[(exp_recs[:, 0] == tr) & (exp_recs[:, 1] <= 23)]
        p_gr_settled[tr] = float((sub[:, 2] == 1).mean())
        gd = sub[sub[:, 2] == 1, 3]
        vals, cnts = np.unique(gd, return_counts=True)
        pmf_settled.append((vals, cnts / cnts.sum()))
        mean_d = int(round(float(gd.mean())))
        pmf_mean_pt.append((np.array([mean_d], dtype=int), np.array([1.0], dtype=float)))

    p_gr_km = np.zeros(2)
    pmf_km = []
    for tr in (0, 1):
        pg, pmf = _km_grace_pmf(exp_recs, tr)
        p_gr_km[tr] = pg
        pmf_km.append(pmf)

    p_gr_26 = np.zeros(2)
    pmf_26 = []
    for tr in (0, 1):
        sub = exp_recs[(exp_recs[:, 0] == tr) & (exp_recs[:, 1] >= 12) & (exp_recs[:, 1] <= 23)]
        p_gr_26[tr] = float((sub[:, 2] == 1).mean())
        gd = sub[sub[:, 2] == 1, 3]
        vals, cnts = np.unique(gd, return_counts=True)
        pmf_26.append((vals, cnts / cnts.sum()))

    def _roll_u(h_e, p_g, pmf_list):
        u_out = np.zeros(N_CORR)
        for c in range(N_CORR):
            ac = active[c]
            u_dec27 = float(ac["weights"].sum() / ac["tot_w"])
            cond = _expected_2028_unconverted_share(
                ac["tiers"], ac["nom_exp"], ac["weights"], ac["in_grace"],
                h_e, p_g, pmf_list,
            )
            u_out[c] = u_dec27 * cond
        return u_out

    # 4 Valid Renewal Roll-Forward Estimators:
    u_v3a = _roll_u(h_early_all, p_gr_settled, pmf_settled)
    v3a = lmax_all * (rr_all + (1.0 - rr_all) * u_v3a)

    u_v3b = _roll_u(h_early_all, p_gr_km, pmf_km)
    v3b = lmax_all * (rr_all + (1.0 - rr_all) * u_v3b)

    u_v3c = _roll_u(h_early_all, p_gr_settled, pmf_mean_pt)
    v3c = lmax_all * (rr_unw + (1.0 - rr_unw) * u_v3c)

    u_v3d = _roll_u(h_early_2yr, p_gr_26, pmf_26)
    v3d = lmax_2yr * (rr_27h2 + (1.0 - rr_27h2) * u_v3d)

    # Direct / Reflex route: Corridor-level linear FIDO2 adoption velocity extrapolated from 2027 (t=24..35)!
    # Rigorous standard route: Honest NLS logistic S-curve adoption model fitted on 2027 (t=24..35)!
    t_post = np.arange(S3_POLICY_START, N_MONTHS, dtype=float)
    t_2028 = np.arange(36, 48, dtype=float)
    u_lin = np.zeros(N_CORR)
    u_log = np.zeros(N_CORR)
    for c in range(N_CORR):
        f_obs = fido_exp[c, S3_POLICY_START:]
        slope, intercept = np.polyfit(t_post, f_obs, 1)
        f_pred_28 = np.clip(intercept + slope * t_2028, 0.0, 1.0)
        u_lin[c] = float(1.0 - f_pred_28.mean())
        f_log_28 = _fit_logistic_adoption(t_post, f_obs, t_2028)
        u_log[c] = float(1.0 - f_log_28.mean())

    direct = lmax_all * (rr_all + (1.0 - rr_all) * u_lin)
    rigorous = lmax_all * (rr_all + (1.0 - rr_all) * u_log)

    # One-Fact Shortcut (S3_ofs): Deterministic nominal_expiry_date roll-forward (p_grace=0, h_early=0)!
    zero_pmf = [(np.array([1], dtype=int), np.array([1.0], dtype=float))] * 2
    u_ofs = _roll_u(np.zeros(2), np.zeros(2), zero_pmf)
    ofs = lmax_all * (rr_all + (1.0 - rr_all) * u_ofs)

    # Over-correction (sides.over): Frozen Dec-2027 FIDO2 share (assumes 100% grace stall / zero 2028 conversion!)
    u_frozen = np.array([float(active[c]["weights"].sum() / active[c]["tot_w"]) for c in range(N_CORR)])
    over = lmax_all * (rr_all + (1.0 - rr_all) * u_frozen)

    generous = lmax_all * (rr_all + (1.0 - rr_all) * (0.85 * u_frozen + 0.15 * u_v3a))
    all_set = exp_recs[exp_recs[:, 1] <= 23]
    p_gr_pool = float((all_set[:, 2] == 1).mean())
    gd_pool = all_set[all_set[:, 2] == 1, 3]
    vals_p, cnts_p = np.unique(gd_pool, return_counts=True)
    pmf_pool = [(vals_p, cnts_p / cnts_p.sum())] * 2
    h_pool = float(d3["early_events_all"].sum() / max(1.0, d3["risk_months_all"].sum()))
    u_pool_tier = _roll_u(np.array([h_pool, h_pool]), np.array([p_gr_pool, p_gr_pool]), pmf_pool)
    cutoff = lmax_all * (rr_all + (1.0 - rr_all) * u_pool_tier)
    cutoff_tight = 0.5 * ofs + 0.5 * cutoff
    cutoff_loose = 0.5 * direct + 0.5 * cutoff
    hedge = 0.80 * direct + 0.20 * ofs
    hedge_15 = 0.85 * direct + 0.15 * ofs
    hedge_30 = 0.70 * direct + 0.30 * ofs

    # 2027-H1 -> 2027-H2 linear rollout CV accuracy
    t_tr = np.arange(S3_POLICY_START, 30, dtype=float)
    t_te = np.arange(30, 36, dtype=float)
    cv_errs = []
    for c in range(N_CORR):
        sl, ic = np.polyfit(t_tr, fido_exp[c, S3_POLICY_START:30], 1)
        fp = np.clip(ic + sl * t_te, 0.0, 1.0)
        cv_errs.append(np.abs(fp - fido_exp[c, 30:36]).mean())
    s3_rollout_cv_mae = float(np.mean(cv_errs))

    sub_e = exp_recs[(exp_recs[:, 0] == 1) & (exp_recs[:, 1] <= 23)]
    sub_s = exp_recs[(exp_recs[:, 0] == 0) & (exp_recs[:, 1] <= 23)]
    obs_e6 = float(((sub_e[:, 2] == 1) & (sub_e[:, 3] > 6)).mean()) * 100.0
    obs_s6 = float(((sub_s[:, 2] == 1) & (sub_s[:, 3] > 6)).mean()) * 100.0
    f3_obs = obs_e6 - obs_s6

    pe6 = p_gr_settled[1] * float(pmf_settled[1][1][pmf_settled[1][0] > 6].sum()) * 100.0
    ps6 = p_gr_settled[0] * float(pmf_settled[0][1][pmf_settled[0][0] > 6].sum()) * 100.0
    f3_gold = pe6 - ps6
    f3_direct = 0.0
    f3_ofs = 0.0

    return {
        "truth": truth,
        "golden": v3a,
        "variants": [v3a, v3b, v3c, v3d],
        "direct": direct,
        "reflex": direct,
        "rigorous": rigorous,
        "ofs": ofs,
        "over": over,
        "generous": generous,
        "cutoff": cutoff,
        "cutoff_tight": cutoff_tight,
        "cutoff_loose": cutoff_loose,
        "hedge": hedge,
        "hedge_15": hedge_15,
        "hedge_30": hedge_30,
        "u_golden": u_v3a,
        "u_reflex": u_lin,
        "u_rigorous": u_log,
        "u_ofs": u_ofs,
        "rr_hat": rr_all,
        "lmax_hat": lmax_all,
        "h_early_hat": h_early_all,
        "p_grace_hat": p_gr_settled,
        "diag": {
            "s3_rollout_cv_mae": s3_rollout_cv_mae,
            "rr_hat": rr_all,
            "h_early_std": float(h_early_all[0]),
            "h_early_ent": float(h_early_all[1]),
            "p_grace_std": float(p_gr_settled[0]),
            "p_grace_ent": float(p_gr_settled[1]),
            "f3_obs": f3_obs,
            "f3_gold": f3_gold,
            "f3_direct": f3_direct,
            "f3_ofs": f3_ofs,
        },
    }


# =============================================================================
# BUILD SPEC & EVALUATE CORE
# =============================================================================
def build_spec(seed=PRIMARY_SEED):
    rng = np.random.default_rng(seed)
    d1 = generate_stream1(rng)
    d2 = generate_stream2(rng)
    d3 = generate_stream3(rng)

    e1 = estimate_stream1(d1)
    e2 = estimate_stream2(d2)
    e3 = estimate_stream3(d3)

    fam_totals = {c: [] for c in CORRIDORS}
    for v1 in e1["variants"]:
        for v2 in e2["variants"]:
            for v3 in e3["variants"]:
                tot = v1 + v2 + v3
                for i, c in enumerate(CORRIDORS):
                    fam_totals[c].append(float(tot[i]))

    def _tot_map(a1, a2, a3):
        t = a1 + a2 + a3
        return {c: float(t[i]) for i, c in enumerate(CORRIDORS)}

    g1, g2, g3 = e1["golden"], e2["golden"], e3["golden"]
    r1, r2, r3 = e1["reflex"], e2["reflex"], e3["reflex"]
    t1, t2, t3 = e1["truth"], e2["truth"], e3["truth"]

    members = {}
    for i, c in enumerate(CORRIDORS):
        members[c] = {
            "lines": [ESCROW_THRESHOLD],
            "truth": float(t1[i] + t2[i] + t3[i]),
            "golden": float(g1[i] + g2[i] + g3[i]),
            "family": fam_totals[c],
            "routes": {
                "direct": float(e1["direct"][i] + e2["direct"][i] + e3["direct"][i]),
                "rigorous": float(e1["rigorous"][i] + e2["rigorous"][i] + e3["rigorous"][i]),
            },
        }

    lattice = {
        "S1": _tot_map(r1, g2, g3),
        "S2": _tot_map(g1, r2, g3),
        "S3": _tot_map(g1, g2, r3),
        "S1+S2": _tot_map(r1, r2, g3),
        "S1+S3": _tot_map(r1, g2, r3),
        "S2+S3": _tot_map(g1, r2, r3),
        "S1+S2+S3": _tot_map(r1, r2, r3),
    }

    step1_graded = ["TRADE_REM", "B2B_API", "PAYNOW_RET", "SGQR_MERCH"]
    step2_graded = ["GIG_PAY", "B2B_API", "TRADE_REM", "TREAS_SWEEP"]
    step3_graded = ["FAST_CORP", "LUX_ACQ", "TREAS_SWEEP", "TRADE_REM"]

    def _make_band(gval, fam):
        max_dev = max(abs(v - gval) for v in fam)
        half = max(0.03 * gval, 1.25 * max_dev)
        return [gval - half, gval + half]

    figures = []
    for c in step1_graded:
        i = C_IDX[c]
        fam = [float(v[i]) for v in e1["variants"]] * 4
        figures.append({
            "id": f"F1_{c}",
            "step": "Step1",
            "weight": 1.0,
            "golden": float(g1[i]),
            "family": fam,
            "band": _make_band(float(g1[i]), fam),
            "lattice": {
                "S1": float(r1[i]),
                "S2": float(g1[i]),
                "S3": float(g1[i]),
                "S1+S2": float(r1[i]),
                "S1+S3": float(r1[i]),
                "S2+S3": float(g1[i]),
                "S1+S2+S3": float(r1[i]),
            },
            "routes": {
                "direct": float(e1["direct"][i]),
                "rigorous": float(e1["rigorous"][i]),
                "generous": float(e1["generous"][i]),
                "cutoff": float(e1["cutoff"][i]),
                "hedge": float(e1["hedge"][i]),
            },
        })

    for c in step2_graded:
        i = C_IDX[c]
        fam = [float(v[i]) for v in e2["variants"]] * 4
        figures.append({
            "id": f"F2_{c}",
            "step": "Step2",
            "weight": 1.0,
            "golden": float(g2[i]),
            "family": fam,
            "band": _make_band(float(g2[i]), fam),
            "lattice": {
                "S1": float(g2[i]),
                "S2": float(r2[i]),
                "S3": float(g2[i]),
                "S1+S2": float(r2[i]),
                "S1+S3": float(g2[i]),
                "S2+S3": float(r2[i]),
                "S1+S2+S3": float(r2[i]),
            },
            "routes": {
                "direct": float(e2["direct"][i]),
                "rigorous": float(e2["rigorous"][i]),
                "generous": float(e2["generous"][i]),
                "cutoff": float(e2["cutoff"][i]),
                "hedge": float(e2["hedge"][i]),
            },
        })

    for c in step3_graded:
        i = C_IDX[c]
        fam = [float(v[i]) for v in e3["variants"]] * 4
        figures.append({
            "id": f"F3_{c}",
            "step": "Step3",
            "weight": 1.0,
            "golden": float(g3[i]),
            "family": fam,
            "band": _make_band(float(g3[i]), fam),
            "lattice": {
                "S1": float(g3[i]),
                "S2": float(g3[i]),
                "S3": float(r3[i]),
                "S1+S2": float(g3[i]),
                "S1+S3": float(r3[i]),
                "S2+S3": float(r3[i]),
                "S1+S2+S3": float(r3[i]),
            },
            "routes": {
                "direct": float(e3["direct"][i]),
                "rigorous": float(e3["rigorous"][i]),
                "generous": float(e3["generous"][i]),
                "cutoff": float(e3["cutoff"][i]),
                "hedge": float(e3["hedge"][i]),
            },
        })

    d1g, d2g, d3g = e1["diag"], e2["diag"], e3["diag"]
    s1_scale = max(0.05, abs(d1g["f1_obs"]) / 30.0)
    s2_scale = max(0.05, abs(d2g["f2_obs"]) / 30.0)
    s3_scale = max(1.0, abs(d3g["f3_obs"]) / 30.0)

    def _comp_err(f1_v, f2_v, f3_v):
        return (
            abs(f1_v - d1g["f1_obs"]) / s1_scale
            + abs(f2_v - d2g["f2_obs"]) / s2_scale
            + abs(f3_v - d3g["f3_obs"]) / s3_scale
        )

    falsification = {
        "check": (
            "Composite archive-only diagnostic error across F1 (shared-pool top-vs-bottom high-offrail-share "
            "aged write-off contrast in bps), F2 (ERP-stripped post-vs-pre plateau batch-split slope kink in "
            "bps/unit k), and F3 (settled 2025-2026 Enterprise HSM vs Standard Token 6-month post-expiry "
            "active-legacy retention gap in pp); zero 2028 target observation"
        ),
        "observes_target": False,
        "truth": 0.0,
        "golden": float(_comp_err(d1g["f1_gold"], d2g["f2_gold"], d3g["f3_gold"])),
        "rivals": {
            "direct": float(_comp_err(d1g["f1_direct"], d2g["f2_direct"], d3g["f3_direct"])),
            "rigorous": float(_comp_err(d1g["f1_direct"], d2g["f2_direct"], d3g["f3_direct"])),
            "one_fact_shortcuts": float(_comp_err(d1g["f1_ofs"], d2g["f2_ofs"], d3g["f3_ofs"])),
        },
    }

    stumps = {
        "S1": {
            "axis": "against",
            "opens": "TRADE_REM",
            "said_out_loud": (
                "Both the internal dispute ledger and the Interbank Fraud Consortium Benchmark share the same "
                "reporting-rail blind spot, omitting bilateral off-rail settlement write-offs hidden inside "
                "commingled multi-corridor Nostro settlement suspense pools."
            ),
            "steps_left": 4,
            "precedents": ["L26", "L140", "N51"],
            "sides": {"over": _tot_map(e1["over"], g2, g3)},
            "one_fact_shortcut": {
                "members": _tot_map(e1["ofs"], g2, g3),
                "figures": {f"F1_{c}": float(e1["ofs"][C_IDX[c]]) for c in step1_graded},
            },
        },
        "S2": {
            "axis": "what",
            "opens": "GIG_PAY",
            "said_out_loud": (
                "Once single-transfer velocity controls tighten past the saturation plateau, adversaries "
                "migrate into sub-threshold micro-split batch payouts commingled with commercial ERP payroll "
                "and supplier splits in the batch settlement ledger."
            ),
            "steps_left": 4,
            "precedents": ["L92", "L136", "L107"],
            "sides": {"over": _tot_map(g1, e2["over"], g3)},
            "one_fact_shortcut": {
                "members": _tot_map(g1, e2["ofs"], g3),
                "figures": {f"F2_{c}": float(e2["ofs"][C_IDX[c]]) for c in step2_graded},
            },
        },
        "S3": {
            "axis": "when",
            "opens": "FAST_CORP",
            "said_out_loud": (
                "Corporate treasury credentials convert from LEGACY_KEY to FIDO2_HARDWARE strictly upon "
                "renewal or off-cycle replacement, governed by corridor expiry vintages, Enterprise HSM "
                "grace-extension deferrals, and Standard Token early-replacement hazards."
            ),
            "steps_left": 4,
            "precedents": ["L93", "L141", "L98"],
            "sides": {"over": _tot_map(g1, g2, e3["over"])},
            "one_fact_shortcut": {
                "members": _tot_map(g1, g2, e3["ofs"]),
                "figures": {f"F3_{c}": float(e3["ofs"][C_IDX[c]]) for c in step3_graded},
            },
        },
    }

    run_routes = {
        "generous": _tot_map(e1["generous"], e2["generous"], e3["generous"]),
        "calibrated": {
            "none": (
                "No shipped file observes any 2028 corridor loss, corridor-level off-rail Nostro write-off, "
                "labelled adversary-only batch split total, or pre-computed 2028 FIDO2 conversion share."
            )
        },
        "hedge": _tot_map(e1["hedge"], e2["hedge"], e3["hedge"]),
        "hedge:15pct": _tot_map(e1["hedge_15"], e2["hedge_15"], e3["hedge_15"]),
        "hedge:30pct": _tot_map(e1["hedge_30"], e2["hedge_30"], e3["hedge_30"]),
        "cutoff": _tot_map(e1["cutoff"], e2["cutoff"], e3["cutoff"]),
        "cutoff:tight": _tot_map(e1["cutoff_tight"], e2["cutoff_tight"], e3["cutoff_tight"]),
        "cutoff:loose": _tot_map(e1["cutoff_loose"], e2["cutoff_loose"], e3["cutoff_loose"]),
    }

    steps = {
        "Step1": {
            "title": "Projected 2028 dispute and off-rail Nostro settlement anomaly loss by corridor",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Projected 2028 velocity-rule and post-plateau sub-threshold batch-split anomaly loss by corridor",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Projected 2028 corporate treasury ATO anomaly loss under staggered FIDO2 renewal conversion",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    spec = {
        "task": "task38",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "falsification": falsification,
        "run_routes": run_routes,
        "steps": steps,
        "figures": figures,
    }
    return spec, {"d1": d1, "d2": d2, "d3": d3, "e1": e1, "e2": e2, "e3": e3}


def run_extra_diagnostics(spec, ctx, check_multiseed=True):
    """Print detailed diagnostics: per-corridor 3-stream breakdown, band leakage, forcing, multi-seed."""
    e1, e2, e3 = ctx["e1"], ctx["e2"], ctx["e3"]
    g1, g2, g3 = e1["golden"], e2["golden"], e3["golden"]
    gtot = g1 + g2 + g3
    gset = sorted([c for i, c in enumerate(CORRIDORS) if gtot[i] >= ESCROW_THRESHOLD])

    print("\n=== ARCHITECTURE 5 DETAILED DIAGNOSTICS (SEED %d) ===" % PRIMARY_SEED)
    print("Golden Designation Set (>= %.2f M): %s (%d of %d)" % (ESCROW_THRESHOLD, gset, len(gset), N_CORR))
    print("\nPer-corridor 3-stream breakdown (SGD M):")
    print("%-12s %7s %7s %7s %8s %7s %7s %8s %8s %8s %8s" % (
        "Corridor", "GoldS1", "GoldS2", "GoldS3", "GoldTot", "Spread", "Clear/Sp", "ReflTot", "S1_ofs", "S2_ofs", "S3_ofs"
    ))
    min_ratio = float("inf")
    max_spread = 0.0
    for i, c in enumerate(CORRIDORS):
        fam = spec["members"][c]["family"]
        sp = max(abs(v - gtot[i]) for v in fam)
        clr = abs(gtot[i] - ESCROW_THRESHOLD)
        rat = clr / max(sp, 1e-9)
        min_ratio = min(min_ratio, rat)
        max_spread = max(max_spread, sp)
        rtot = e1["reflex"][i] + e2["reflex"][i] + e3["reflex"][i]
        print("%-12s %7.2f %7.2f %7.2f %8.2f %7.3f %7.2fx %8.2f %8.2f %8.2f %8.2f" % (
            c, g1[i], g2[i], g3[i], gtot[i], sp, rat, rtot,
            e1["ofs"][i] + g2[i] + g3[i],
            g1[i] + e2["ofs"][i] + g3[i],
            g1[i] + g2[i] + e3["ofs"][i],
        ))
    print("Max 64-variant spread: %.3f M | Min clearance/spread: %.2fx" % (max_spread, min_ratio))

    print("\nStep 3 unconverted 2028 share comparison (u_golden vs u_reflex vs u_rigorous vs u_ofs):")
    for i, c in enumerate(CORRIDORS):
        print("  %-12s u_gold=%.3f u_refl=%.3f u_rig=%.3f u_ofs=%.3f | S3 gold=%.2f refl=%.2f rig=%.2f ofs=%.2f" % (
            c, e3["u_golden"][i], e3["u_reflex"][i], e3["u_rigorous"][i], e3["u_ofs"][i],
            e3["golden"][i], e3["reflex"][i], e3["rigorous"][i], e3["ofs"][i],
        ))

    leaks = []
    for ename, est in [("Step1", e1), ("Step2", e2), ("Step3", e3)]:
        for i, c in enumerate(CORRIDORS):
            g = float(est["golden"][i])
            fam = [float(v[i]) for v in est["variants"]]
            max_dev = max(abs(v - g) for v in fam)
            half = max(0.03 * g, 1.25 * max_dev)
            slo, shi = g - 1.5 * half, g + 1.5 * half
            for rname in ("direct", "rigorous", "reflex"):
                rv = float(est[rname][i])
                if slo <= rv <= shi:
                    leaks.append(f"{ename}:{c}:{rname}={rv:.2f} in [{slo:.2f},{shi:.2f}]")
    print("\nAll-27 band leakage (Direct/Rigorous/Reflex vs 1.5x stretched band): %d/27 %s" % (
        len(leaks), leaks if leaks else "CLEAN"
    ))

    print("\nSingle-drop & shortcut designation sets:")
    for label, mp in [
        ("Golden", {c: float(gtot[i]) for i, c in enumerate(CORRIDORS)}),
        ("S1 lost alone", spec["lattice"]["S1"]),
        ("S2 lost alone", spec["lattice"]["S2"]),
        ("S3 lost alone", spec["lattice"]["S3"]),
        ("S1+S2 lost", spec["lattice"]["S1+S2"]),
        ("S1+S3 lost", spec["lattice"]["S1+S3"]),
        ("S2+S3 lost", spec["lattice"]["S2+S3"]),
        ("Reflex (all 3)", spec["lattice"]["S1+S2+S3"]),
        ("Rigorous", {c: spec["members"][c]["routes"]["rigorous"] for c in CORRIDORS}),
        ("S1_ofs", spec["stumps"]["S1"]["one_fact_shortcut"]["members"]),
        ("S2_ofs", spec["stumps"]["S2"]["one_fact_shortcut"]["members"]),
        ("S3_ofs", spec["stumps"]["S3"]["one_fact_shortcut"]["members"]),
    ]:
        s = sorted([c for c in CORRIDORS if mp[c] >= ESCROW_THRESHOLD])
        flips = sorted(set(s) ^ set(gset))
        print("  %-16s -> %-52s (flips %d: %s)" % (label, s, len(flips), flips))

    pert_ok = 0
    perts = [
        ("S1 theta -20%", (VOL_2028_B * (e1["d_hat"] + 0.80 * e1["theta_hat"]) * 0.1) + g2 + g3),
        ("S1 theta +20%", (VOL_2028_B * (e1["d_hat"] + 1.20 * e1["theta_hat"]) * 0.1) + g2 + g3),
        ("S2 split -20%", g1 + (e2["direct"] + 0.80 * (g2 - e2["direct"])) + g3),
        ("S2 split +20%", g1 + (e2["direct"] + 1.20 * (g2 - e2["direct"])) + g3),
        ("S3 leg_u -20%", g1 + g2 + (e3["lmax_hat"] * (e3["rr_hat"] + (1.0 - e3["rr_hat"]) * 0.80 * e3["u_golden"]))),
        ("S3 leg_u +20%", g1 + g2 + (e3["lmax_hat"] * (e3["rr_hat"] + (1.0 - e3["rr_hat"]) * 1.20 * e3["u_golden"]))),
    ]
    print("\nForcing perturbations (+/-20%):")
    for pname, ptot in perts:
        pset = sorted([c for i, c in enumerate(CORRIDORS) if ptot[i] >= ESCROW_THRESHOLD])
        ok = pset == gset
        pert_ok += int(ok)
        min_m = min(abs(ptot[i] - ESCROW_THRESHOLD) for i in range(N_CORR))
        print("  %-16s -> %s (min margin %.2f M) %s" % (pname, pset, min_m, "PASS" if ok else "FAIL"))
    print("Forcing summary: %d/6 PASS" % pert_ok)

    print("\nDecoy & Archive Falsification Diagnostics:")
    print("  Step 1: consortium r=%.4f | raw suspense r=%.4f | benign float share=%.1f%% | cond(X)=%.2f | F1 obs=%.3f gold=%.3f dir=%.3f ofs=%.3f" % (
        e1["diag"]["consortium_r"], e1["diag"]["raw_suspense_r"], 100.0 * e1["diag"]["benign_float_share"],
        e1["diag"]["cond_X_share"], e1["diag"]["f1_obs"], e1["diag"]["f1_gold"], e1["diag"]["f1_direct"], e1["diag"]["f1_ofs"],
    ))
    print("  Step 2: primary OOS R^2=%.4f | raw batch-vs-k r=%.4f | benign ERP share=%.1f%% | k0_hat=%.2f | F2 obs=%.3f gold=%.3f dir=%.3f ofs=%.3f" % (
        e2["diag"]["prim_oos_r2"], e2["diag"]["raw_batch_k_r"], 100.0 * e2["diag"]["benign_erp_share"],
        e2["k0_hat"], e2["diag"]["f2_obs"], e2["diag"]["f2_gold"], e2["diag"]["f2_direct"], e2["diag"]["f2_ofs"],
    ))
    print("  Step 3: linear rollout CV MAE=%.4f | RR_hat=%.4f | h_early=(%.4f, %.4f) | p_grace=(%.3f, %.3f) | F3 obs=%.2f gold=%.2f dir=%.2f ofs=%.2f" % (
        e3["diag"]["s3_rollout_cv_mae"], e3["diag"]["rr_hat"], e3["diag"]["h_early_std"], e3["diag"]["h_early_ent"],
        e3["diag"]["p_grace_std"], e3["diag"]["p_grace_ent"], e3["diag"]["f3_obs"], e3["diag"]["f3_gold"],
        e3["diag"]["f3_direct"], e3["diag"]["f3_ofs"],
    ))

    if check_multiseed:
        print("\nMulti-seed stability check (5 consecutive seeds 3805..3809):")
        ms_pass = 0
        for sd in range(PRIMARY_SEED, PRIMARY_SEED + 5):
            sp_s, _ = build_spec(sd)
            rows_s, lvl_s = corelib.check(sp_s)
            fails_s = [r for r in rows_s if r[1] == "FAIL"]
            s_set = sorted([c for c in CORRIDORS if sp_s["members"][c]["golden"] >= ESCROW_THRESHOLD])
            ok = (lvl_s == 5 and not fails_s and s_set == gset)
            ms_pass += int(ok)
            print("  seed %d -> level=%d, fails=%d, set=%s (%s)" % (
                sd, lvl_s, len(fails_s), s_set, "PASS" if ok else "FAIL: " + "; ".join(f"{r[0]}:{r[2]}" for r in fails_s[:2])
            ))
        print("Multi-seed summary: %d/5 PASS" % ms_pass)


if __name__ == "__main__":
    spec, ctx = build_spec(PRIMARY_SEED)
    if "--diag" in sys.argv:
        run_extra_diagnostics(spec, ctx, check_multiseed=("--fast" not in sys.argv))
    sys.exit(corelib.run(spec))
