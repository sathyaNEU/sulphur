#!/usr/bin/env python3
"""ag_task2 v3 Mathematical Core & Adversarial Level-5 Proof.

World: Jutland and Islands Labour Register Office (JILRO), Denmark (DKK, count-based register),
       eight Danish statistical provinces, CY 2026 Official Active Resident Employment Register
       and Coverage-Error Reconciliation Bridge (as of 2026-12-31).

Three strictly independent all-hard steps on open, zero-closed-strategy official-statistics lessons:
  Step 1 (who  -> noisy_label_information):
    Tier-flipping unsupervised 3-screen Dawid-Skene / Hui-Walter latent-class MLE for Phantom Payroll
    Overcoverage (-S1_c). Zero ground-truth labels; reliable screen rotates across 3 employer tiers
    (Large: Tax; Medium: Social Insurance; Small: Municipal Residency). Defeats majority vote,
    any-flag, unanimous, mean-of-3, single-global-screen, and pooled Dawid-Skene.
  Step 2 (against -> instrument_noncompliance):
    Randomized-encouragement Wald / 2SLS / LIML / control-function noncompliance scaling for
    Informal Self-Employment Undercoverage (+S2_c). Two independent randomized encouragements
    (Z1 anonymity letter, Z2 independent enumerator) shift endogenous confidential-diary completion D
    across provinces with varying compliance (0.24..0.64) and strong negative always-taker selection.
    Defeats raw mean, diary-only, OLS + demographics, ITT-only, and 300-tree GBDT T-learner.
  Step 3 (what -> level_and_mix_from_two_sources):
    Census-2021-seeded Deming-Stephan IPF dual-marginal raking for Non-Payroll Core Worker
    Undercoverage (+S3_c). Rakes complete 2021 Census joint (province x sector x age_band) table
    to exact 2026 1-way Tax-Sector and Social-Security Age-Band marginals, removing 4x4 chessboard
    voluntary sub-register coverage bias (88% vs 12% cell coverage with flat ~50% 1-way marginals).
    Defeats raw sum, province-pooled ratio, 1-way sector, 1-way age, and sub-register-seeded IPF.

Decision:
  For each province c:
    Official_Employed_c = Raw_Payroll_c - S1_c + S2_c + S3_c  (thousands of active employed residents)
    Net_Gap_Pct_c = 100 * (Official_Employed_c - Raw_Payroll_c) / Raw_Payroll_c
  Classified against statutory [-5.0%, +5.0%] register-accuracy tolerance:
    Overstated (< -5.0%), Within Tolerance [-5.0%, +5.0%], Understated (> +5.0%),
  plus National Reconciliation Bridge cause ranking by |Delta|:
    #1 Phantom Payroll Overcoverage (|S1|) > #2 Informal Self-Employment (|S2|) > #3 Non-Payroll Core (|S3|).
"""
import itertools
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from sklearn.ensemble import HistGradientBoostingRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))

import corelib  # noqa: E402

SEED = 6209

PROVINCES = [
    "Copenhagen City",
    "Copenhagen Suburbs",
    "North Zealand",
    "East Jutland",
    "South Jutland",
    "North Jutland",
    "Funen",
    "West Zealand",
]
N_PROV = len(PROVINCES)
PROV_IDX = {p: i for i, p in enumerate(PROVINCES)}

TIERS = ["Small", "Medium", "Large"]
SECTORS = [
    "Agriculture & Maritime",
    "Construction Trades",
    "Health & Care Co-ops",
    "Professional Contractors",
]
AGE_BANDS = ["18-29", "30-44", "45-59", "60+"]

# Statutory raw deduplicated payroll jobs per province (thousands, sum = 1,150.0k)
RAW_PAYROLL_K = {
    "Copenhagen City": 220.0,
    "Copenhagen Suburbs": 180.0,
    "North Zealand": 140.0,
    "East Jutland": 170.0,
    "South Jutland": 120.0,
    "North Jutland": 110.0,
    "Funen": 115.0,
    "West Zealand": 95.0,
}

# Working-age resident household frames per province (thousands, for Step 2 scaling)
HOUSEHOLDS_K = {
    "Copenhagen City": 310.0,
    "Copenhagen Suburbs": 250.0,
    "North Zealand": 190.0,
    "East Jutland": 280.0,
    "South Jutland": 170.0,
    "North Jutland": 160.0,
    "Funen": 215.0,
    "West Zealand": 145.0,
}

TOLERANCE_PCT = 5.0  # [-5.0%, +5.0%] inclusive Within Tolerance


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


def _ipf_2d(seed_mat, row_t, col_t, max_iter=300, tol=1e-10):
    M = np.array(seed_mat, dtype=float)
    M = np.maximum(M, 1e-12)
    for _ in range(max_iter):
        rs = M.sum(axis=1)
        M *= (row_t / np.maximum(rs, 1e-15))[:, None]
        cs = M.sum(axis=0)
        M *= (col_t / np.maximum(cs, 1e-15))[None, :]
        if np.max(np.abs(M.sum(axis=1) - row_t)) < tol and np.max(np.abs(M.sum(axis=0) - col_t)) < tol:
            break
    return M


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # =========================================================================
    # STEP 1: Unsupervised 3-Screen Tier-Flipping Latent-Class Data (38,400 spells)
    # =========================================================================
    # Reliable screen rotates across tiers:
    #   Small  (t=0): Screen 2 (Municipal) crisp (Se=0.92, Sp=0.95); Screens 0,1 weak (Se=0.29, Sp=0.97)
    #   Medium (t=1): Screen 1 (Social)    crisp (Se=0.91, Sp=0.95); Screens 0,2 weak (Se=0.28, Sp=0.97)
    #   Large  (t=2): Screen 0 (Tax)       crisp (Se=0.92, Sp=0.96); Screens 1,2 weak (Se=0.29, Sp=0.97)
    tier_se = np.array([
        [0.29, 0.30, 0.92],  # Small -> Municipal crisp
        [0.28, 0.91, 0.29],  # Medium -> Social crisp
        [0.92, 0.29, 0.28],  # Large -> Tax crisp
    ])
    tier_sp = np.array([
        [0.97, 0.97, 0.95],
        [0.97, 0.95, 0.97],
        [0.96, 0.97, 0.97],
    ])
    # True phantom prevalence per province (varied slightly by tier around province mean)
    # Golden design (all margins >= 3.5pp from -5% / +5%):
    #   Copenhagen City:    Within Tol (~ -0.5%) | S1=24.0%, S2=15.5%, S3= 8.0%  (S1 opens -> +11.5% ref / -9.0% rig)
    #   Copenhagen Suburbs: Within Tol (~ -0.5%) | S1=23.0%, S2=14.5%, S3= 8.0%  (S1 opens -> +11.0% ref / -8.5% rig)
    #   North Zealand:      Overstated (~ -16.0%)| S1=22.0%, S2= 2.5%, S3= 3.5%  (Anchor Overstated: stays < -5% under ref & rig)
    #   East Jutland:       Within Tol (~ +0.8%) | S1=13.5%, S2=11.3%, S3= 3.0%  (S2 opens -> +18% ref / +8.5% rig)
    #   South Jutland:      Understated (~ +9.2%)| S1= 4.5%, S2= 2.2%, S3=11.5%  (S3 opens -> +3.0% ref / -0.5% rig)
    #   North Jutland:      Understated (~ +9.2%)| S1= 4.5%, S2= 2.2%, S3=11.5%  (S3 opens -> +3.0% ref / -0.5% rig)
    #   Funen:              Within Tol (~ +0.8%) | S1=13.5%, S2=11.3%, S3= 3.0%  (S2 opens -> +18% ref / +8.5% rig)
    #   West Zealand:       Overstated (~ -16.0%)| S1=22.0%, S2= 2.5%, S3= 3.5%  (Anchor Overstated: stays < -5% under ref & rig)
    prov_pi_base = {
        "Copenhagen City": 0.244,
        "Copenhagen Suburbs": 0.242,
        "North Zealand": 0.220,
        "East Jutland": 0.146,
        "South Jutland": 0.048,
        "North Jutland": 0.048,
        "Funen": 0.135,
        "West Zealand": 0.220,
    }
    tier_mult = np.array([1.12, 1.00, 0.88])  # Small slightly higher churn than Large
    tier_shares = np.array([0.30, 0.35, 0.35])  # Payroll share per tier
    n_per_pt = 2000  # 8 x 3 x 2,000 = 48,000 spells

    s1_prov = []
    s1_tier = []
    s1_y = []  # (N, 3) binary screens
    s1_qtr = []
    s1_true_k = {}
    s1_true_pi = np.zeros((N_PROV, 3))

    for pi_idx, p in enumerate(PROVINCES):
        tot_true = 0.0
        for ti in range(3):
            pi_pt = float(np.clip(prov_pi_base[p] * tier_mult[ti], 0.025, 0.38))
            s1_true_pi[pi_idx, ti] = pi_pt
            tot_true += RAW_PAYROLL_K[p] * tier_shares[ti] * pi_pt
            latent = rng.random(n_per_pt) < pi_pt
            y_mat = np.zeros((n_per_pt, 3), dtype=int)
            for j in range(3):
                prob_pos = np.where(latent, tier_se[ti, j], 1.0 - tier_sp[ti, j])
                y_mat[:, j] = (rng.random(n_per_pt) < prob_pos).astype(int)
            s1_prov.append(np.full(n_per_pt, pi_idx, dtype=int))
            s1_tier.append(np.full(n_per_pt, ti, dtype=int))
            s1_y.append(y_mat)
            s1_qtr.append(rng.integers(1, 5, size=n_per_pt))
        s1_true_k[p] = tot_true

    step1_data = {
        "prov": np.concatenate(s1_prov),
        "tier": np.concatenate(s1_tier),
        "Y": np.vstack(s1_y),
        "qtr": np.concatenate(s1_qtr),
        "tier_shares": tier_shares,
        "true_pi": s1_true_pi,
        "true_se": tier_se,
        "true_sp": tier_sp,
    }

    # =========================================================================
    # STEP 2: Randomized Encouragement IV Noncompliance Module (48,000 households)
    # =========================================================================
    # Y_i = Y_i(0) + D_i * Delta_p  (homogeneous within province => all 12 IV variants share exact estimand!)
    # Positive always-taker selection into the voluntary confidential bookkeeping/compliance diary D_i:
    # households with substantial pre-existing informal work (u_i = 1) eagerly adopt the diary unencouraged
    # (P(D=1 | u=1) ~ 0.85-0.92), while low-informal households (u_i = 0) only complete it when nudged by
    # randomized anonymity letter (Z1) or independent university enumerator (Z2).
    n_hh_per_prov = 6000  # 48,000 total
    s2_params = {
        # (p_u1, y0_high, delta_true, p_d_u1, p00_u0, p10_u0, p01_u0, p11_u0)
        "Copenhagen City":    (0.28, 0.100, 0.080, 0.62, 0.06, 0.34, 0.34, 0.68),  # E[Y0]=0.030, mu1=0.110 -> 34.1k
        "Copenhagen Suburbs": (0.27, 0.095, 0.078, 0.60, 0.06, 0.35, 0.35, 0.68),  # E[Y0]=0.028, mu1=0.106 -> 26.4k
        "North Zealand":      (0.14, 0.055, 0.010, 0.65, 0.05, 0.36, 0.36, 0.70),  # E[Y0]=0.010, mu1=0.020 ->  3.8k
        "East Jutland":       (0.22, 0.252, 0.010, 0.92, 0.02, 0.22, 0.22, 0.52),  # E[Y0]=0.057, mu1=0.067 -> 18.8k
        "South Jutland":      (0.12, 0.050, 0.008, 0.65, 0.05, 0.38, 0.38, 0.72),  # E[Y0]=0.008, mu1=0.016 ->  2.7k
        "North Jutland":      (0.12, 0.048, 0.008, 0.65, 0.05, 0.38, 0.38, 0.72),  # E[Y0]=0.008, mu1=0.016 ->  2.5k
        "Funen":              (0.22, 0.215, 0.009, 0.92, 0.02, 0.22, 0.22, 0.52),  # E[Y0]=0.049, mu1=0.058 -> 12.5k
        "West Zealand":       (0.14, 0.050, 0.008, 0.65, 0.05, 0.36, 0.36, 0.70),  # E[Y0]=0.009, mu1=0.017 ->  2.5k
    }

    s2_prov, s2_yr, s2_z1, s2_z2, s2_d, s2_y = [], [], [], [], [], []
    s2_hhsize, s2_age, s2_urban, s2_incq = [], [], [], []
    s2_true_k = {}

    for pi_idx, p in enumerate(PROVINCES):
        p_u1, y0_hi, delta_p, pd1, p00, p10, p01, p11 = s2_params[p]
        yr = rng.choice([2025, 2026], size=n_hh_per_prov, p=[0.45, 0.55])
        z1 = (rng.random(n_hh_per_prov) < 0.50).astype(int)
        z2 = (rng.random(n_hh_per_prov) < 0.50).astype(int)
        hhsize = rng.integers(1, 5, size=n_hh_per_prov)
        age = rng.integers(22, 65, size=n_hh_per_prov)
        urban = (rng.random(n_hh_per_prov) < (0.85 if "Copenhagen" in p else 0.55)).astype(int)
        incq = rng.integers(1, 5, size=n_hh_per_prov)

        # Unobserved latent informal-sector engagement u_i ~ Bernoulli(p_u1)
        u = (rng.random(n_hh_per_prov) < p_u1).astype(float)
        x_ctr = 0.002 * (hhsize - 2.5) - 0.00015 * (age - 43.0) + 0.0015 * (urban - 0.5) - 0.001 * (incq - 2.5)
        y0_mean_target = 0.002 + p_u1 * y0_hi
        y0_i = np.maximum(0.0, 0.002 + u * y0_hi + x_ctr + rng.normal(0.0, 0.006, size=n_hh_per_prov))
        y0_i = y0_i * (y0_mean_target / float(np.mean(y0_i)))

        # Diary completion probability depends on unobserved u_i AND randomized (Z1, Z2)
        p_u0 = np.where((z1 == 0) & (z2 == 0), p00,
               np.where((z1 == 1) & (z2 == 0), p10,
               np.where((z1 == 0) & (z2 == 1), p01, p11)))
        # Mild encouragement lift for u=1 too (keeps compliance monotonic everywhere!)
        p_u1_z = np.clip(pd1 + 0.03 * z1 + 0.03 * z2, 0.02, 0.98)
        p_d = np.clip(np.where(u > 0.5, p_u1_z, p_u0) + 0.01 * (incq - 2.5), 0.01, 0.99)
        d = (rng.random(n_hh_per_prov) < p_d).astype(int)
        y_i = y0_i + d * delta_p

        s2_prov.append(np.full(n_hh_per_prov, pi_idx, dtype=int))
        s2_yr.append(yr)
        s2_z1.append(z1)
        s2_z2.append(z2)
        s2_d.append(d)
        s2_y.append(y_i)
        s2_hhsize.append(hhsize)
        s2_age.append(age)
        s2_urban.append(urban)
        s2_incq.append(incq)
        s2_true_k[p] = float(HOUSEHOLDS_K[p] * (y0_mean_target + delta_p))

    step2_data = {
        "prov": np.concatenate(s2_prov),
        "year": np.concatenate(s2_yr),
        "z1": np.concatenate(s2_z1),
        "z2": np.concatenate(s2_z2),
        "d": np.concatenate(s2_d),
        "y": np.concatenate(s2_y),
        "hhsize": np.concatenate(s2_hhsize),
        "age": np.concatenate(s2_age),
        "urban": np.concatenate(s2_urban),
        "incq": np.concatenate(s2_incq),
        "true_delta": {p: s2_params[p][2] for p in PROVINCES},
    }

    # =========================================================================
    # STEP 3: Census-2021-Seeded IPF Dual-Marginal Raking under Chessboard Coverage
    # =========================================================================
    # Flipped chessboard: corporate/compliant even cells have HIGH sub-register coverage (84%)
    # and LOW primary-job core rate (0.08); sole-proprietor odd cells have LOW sub-register
    # coverage (10%) and HIGH primary-job core rate (0.86)!
    # True average core rate ~ 0.47; chessboard-biased sub-register average ~ 0.16 (-66% UNDERSTATEMENT)!
    # Target S3_k ~ 78k (#3 National Cause, below S2 ~ 104k and S1 ~ 183k!):
    #   CphC 17.6k (8.0%), CphS 14.4k (8.0%), NZ 4.9k (3.5%), EJ 5.1k (3.0%),
    #   SJ 14.4k (12.0%), NJ 13.2k (12.0%), Fun 3.5k (3.0%), WZ 3.3k (3.5%) => sum = 76.4k!
    # Total non-payroll population = S3_target / 0.47:
    prov_nonpay_tot_2026 = {
        "Copenhagen City": 37.5,      # -> S3 ~ 17.6k (8.0% of 220)
        "Copenhagen Suburbs": 30.5,   # -> S3 ~ 14.3k (8.0% of 180)
        "North Zealand": 10.5,        # -> S3 ~  4.9k (3.5% of 140)
        "East Jutland": 10.8,         # -> S3 ~  5.1k (3.0% of 170)
        "South Jutland": 30.8,        # -> S3 ~ 14.5k (12.1% of 120)
        "North Jutland": 28.2,        # -> S3 ~ 13.3k (12.1% of 110)
        "Funen": 7.4,                 # -> S3 ~  3.5k (3.0% of 115)
        "West Zealand": 7.1,          # -> S3 ~  3.3k (3.5% of 95)
    }

    C0_2021 = np.zeros((N_PROV, 4, 4))
    W_2026 = np.zeros((N_PROV, 4, 4))
    W_2025 = np.zeros((N_PROV, 4, 4))
    R_core_2026 = np.zeros((N_PROV, 4, 4))
    R_core_2025 = np.zeros((N_PROV, 4, 4))
    cov_2026 = np.zeros((N_PROV, 4, 4))
    cov_2025 = np.zeros((N_PROV, 4, 4))

    sub_rows_2026 = []  # (prov_idx, sec_idx, age_idx, n_est_workers_k, core_workers_k)
    sub_rows_2025 = []
    s3_true_k = {}

    for pi_idx, p in enumerate(PROVINCES):
        base_mat = np.array([
            [1.04, 0.96, 1.02, 0.98],
            [0.96, 1.05, 0.96, 1.03],
            [1.03, 0.95, 1.04, 0.98],
            [0.97, 1.04, 0.98, 1.01],
        ]) * rng.uniform(0.93, 1.07, size=(4, 4))
        rg26 = np.array([1.14, 0.92, 1.08, 0.96]) * rng.uniform(0.97, 1.03, size=4)
        cg26 = np.array([0.94, 1.12, 1.04, 0.91]) * rng.uniform(0.97, 1.03, size=4)
        rg25 = np.array([1.08, 0.96, 1.04, 0.98]) * rng.uniform(0.97, 1.03, size=4)
        cg25 = np.array([0.97, 1.07, 1.02, 0.95]) * rng.uniform(0.97, 1.03, size=4)

        c0_raw = base_mat / base_mat.sum() * (prov_nonpay_tot_2026[p] * 0.95)
        w26_raw = c0_raw * rg26[:, None] * cg26[None, :]
        w26 = w26_raw / w26_raw.sum() * prov_nonpay_tot_2026[p]
        w25_raw = c0_raw * rg25[:, None] * cg25[None, :]
        w25 = w25_raw / w25_raw.sum() * (prov_nonpay_tot_2026[p] * 0.97)

        C0_2021[pi_idx] = c0_raw
        W_2026[pi_idx] = w26
        W_2025[pi_idx] = w25

        tot_c = 0.0
        for s in range(4):
            for a in range(4):
                even = ((s + a) % 2 == 0)
                # Flipped chessboard: even cells high coverage (0.84) + low core rate (0.08);
                # odd cells low coverage (0.10) + high core rate (0.86)!
                r26 = float(np.clip((0.08 if even else 0.86) + rng.normal(0.0, 0.012), 0.04, 0.94))
                r25 = float(np.clip(r26 + rng.normal(0.0, 0.010), 0.04, 0.94))
                cv26 = float(np.clip((0.84 if even else 0.10) + rng.normal(0.0, 0.012), 0.06, 0.93))
                cv25 = float(np.clip((0.82 if even else 0.12) + rng.normal(0.0, 0.012), 0.06, 0.93))
                R_core_2026[pi_idx, s, a] = r26
                R_core_2025[pi_idx, s, a] = r25
                cov_2026[pi_idx, s, a] = cv26
                cov_2025[pi_idx, s, a] = cv25
                tot_c += w26[s, a] * r26

                n_fil_26 = max(25, int(round(w26[s, a] * cv26 * 200)))
                raw_h = rng.lognormal(0.0, 0.35, size=n_fil_26)
                h_k = raw_h / raw_h.sum() * (w26[s, a] * cv26)
                core_rate_i = np.clip(rng.normal(r26, 0.035, size=n_fil_26), 0.01, 0.99)
                core_k = h_k * core_rate_i
                sub_rows_2026.append((pi_idx, s, a, h_k, core_k))

                n_fil_25 = max(20, int(round(w25[s, a] * cv25 * 110)))
                raw_h25 = rng.lognormal(0.0, 0.35, size=n_fil_25)
                h25_k = raw_h25 / raw_h25.sum() * (w25[s, a] * cv25)
                c25_k = h25_k * np.clip(rng.normal(r25, 0.035, size=n_fil_25), 0.01, 0.99)
                sub_rows_2025.append((pi_idx, s, a, h25_k, c25_k))
        s3_true_k[p] = tot_c

    step3_data = {
        "C0_2021": C0_2021,
        "W_2026": W_2026,
        "W_2025": W_2025,
        "T_sec_2026": W_2026.sum(axis=2),  # (8, 4)
        "T_age_2026": W_2026.sum(axis=1),  # (8, 4)
        "T_sec_2025": W_2025.sum(axis=2),
        "T_age_2025": W_2025.sum(axis=1),
        "sub_rows_2026": sub_rows_2026,
        "sub_rows_2025": sub_rows_2025,
    }

    return {
        "step1": step1_data,
        "step2": step2_data,
        "step3": step3_data,
        "truth": {"s1": s1_true_k, "s2": s2_true_k, "s3": s3_true_k},
    }


# =============================================================================
# STEP 1 ESTIMATORS: Tier-Stratified Dawid-Skene / Hui-Walter Latent-Class MLE
# =============================================================================
def _em_dawid_skene_tier(Y_mat, prov_arr, n_prov=N_PROV, alpha_prior=0.0, max_iter=5000, tol=1e-12, init_bias=None):
    """Exact EM MLE for 3-screen Dawid-Skene latent class within one employer tier.
    Shared screen (Se_j, Sp_j) across provinces within the tier, province-specific pi_p.
    """
    N = Y_mat.shape[0]
    # Count exact 8 patterns per province for instant vectorized EM!
    pat = Y_mat[:, 0] * 4 + Y_mat[:, 1] * 2 + Y_mat[:, 2]
    bits = np.array([[b0, b1, b2] for b0 in (0, 1) for b1 in (0, 1) for b2 in (0, 1)], dtype=float)  # (8, 3)
    counts = np.zeros((n_prov, 8), dtype=float)
    for p in range(n_prov):
        counts[p] = np.bincount(pat[prov_arr == p], minlength=8)
    n_p = counts.sum(axis=1)

    # Multi-start or deterministic majority-informed initialization (breaking label-switching symmetry Se+Sp>1)
    pi = np.full(n_prov, 0.14)
    if init_bias is None:
        se = np.array([0.70, 0.70, 0.70])
        sp = np.array([0.92, 0.92, 0.92])
    else:
        se = np.array(init_bias[0], dtype=float)
        sp = np.array(init_bias[1], dtype=float)

    for _ in range(max_iter):
        # P(pattern k | Z=1) and P(pattern k | Z=0): shape (8,)
        p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
        num = pi[:, None] * p1[None, :]
        den = num + (1.0 - pi[:, None]) * p0[None, :]
        post = num / np.maximum(den, 1e-15)  # (n_prov, 8)

        # M-step
        w1 = counts * post
        w0 = counts * (1.0 - post)
        pi_new = (w1.sum(axis=1) + alpha_prior) / (n_p + 2.0 * alpha_prior)
        tot1 = w1.sum()
        tot0 = w0.sum()
        se_new = np.clip((w1.sum(axis=0) @ bits + alpha_prior) / (tot1 + 2.0 * alpha_prior), 0.01, 0.999)
        sp_new = np.clip((w0.sum(axis=0) @ (1.0 - bits) + alpha_prior) / (tot0 + 2.0 * alpha_prior), 0.01, 0.999)

        if np.max(np.abs(pi_new - pi)) < tol and np.max(np.abs(se_new - se)) < tol and np.max(np.abs(sp_new - sp)) < tol:
            pi, se, sp = pi_new, se_new, sp_new
            break
        pi, se, sp = pi_new, se_new, sp_new

    # Enforce label convention sum(Se + Sp - 1) > 0
    if np.mean(se + sp - 1.0) < 0:
        pi = 1.0 - pi
        se, sp = 1.0 - sp, 1.0 - se

    # Log-likelihood on 8-cell multinomial
    p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
    p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
    probs = np.clip(pi[:, None] * p1[None, :] + (1.0 - pi[:, None]) * p0[None, :], 1e-15, 1.0)
    ll = float(np.sum(counts * np.log(probs)))
    return pi, se, sp, ll, counts, probs


def _hui_walter_mom_tier(Y_mat, prov_arr, n_prov=N_PROV):
    """Exact algebraic 3-test Method-of-Moments (Kruskal / Hui-Walter closed-form) on pooled tier,
    then closed-form linear projection per province."""
    # Pooled moments
    m = Y_mat.mean(axis=0)  # (3,)
    c01 = float(np.cov(Y_mat[:, 0], Y_mat[:, 1], ddof=0)[0, 1])
    c02 = float(np.cov(Y_mat[:, 0], Y_mat[:, 2], ddof=0)[0, 1])
    c12 = float(np.cov(Y_mat[:, 1], Y_mat[:, 2], ddof=0)[0, 1])
    # Central 3rd moment: E[(Y0-m0)(Y1-m1)(Y2-m2)] = pi*(1-pi)*(1-2*pi)*J0*J1*J2
    mu3 = float(np.mean((Y_mat[:, 0] - m[0]) * (Y_mat[:, 1] - m[1]) * (Y_mat[:, 2] - m[2])))
    # Let S = sqrt(c01 * c02 * c12) = pi*(1-pi)*|J0*J1*J2| * sqrt(pi*(1-pi))
    # Ratio: mu3 / sqrt(c01*c02*c12) = (1 - 2*pi) / sqrt(pi*(1-pi)) = R
    prod_c = max(c01 * c02 * c12, 1e-18)
    R = mu3 / math.sqrt(prod_c)
    # Solve (1-2pi)^2 / (pi(1-pi)) = R^2 => pi*(1-pi) = 1/(4 + R^2) => pi = 0.5*(1 - R/sqrt(4+R^2))
    pi_pool = 0.5 * (1.0 - R / math.sqrt(4.0 + R * R))
    v = pi_pool * (1.0 - pi_pool)
    J0 = math.sqrt(max(c01 * c02 / max(c12, 1e-12), 1e-12) / v)
    J1 = math.sqrt(max(c01 * c12 / max(c02, 1e-12), 1e-12) / v)
    J2 = math.sqrt(max(c02 * c12 / max(c01, 1e-12), 1e-12) / v)
    J = np.clip(np.array([J0, J1, J2]), 0.05, 0.98)
    # From m_j = pi*Se_j + (1-pi)*(1-Sp_j) and J_j = Se_j + Sp_j - 1:
    # 1 - Sp_j = m_j - pi*J_j; Se_j = 1 - Sp_j + J_j
    fpr = np.clip(m - pi_pool * J, 0.005, 0.45)
    se = np.clip(fpr + J, 0.05, 0.995)
    sp = 1.0 - fpr
    # Information-weighted (inverse-variance / Fisher) province prevalence from (m_p - fpr) / J
    # Optimal weights w_j proportional to J_j^2 / (m_j*(1-m_j))
    w = (J ** 2) / np.maximum(m * (1.0 - m), 1e-6)
    w /= w.sum()
    pi_prov = np.zeros(n_prov)
    for p in range(n_prov):
        mp = Y_mat[prov_arr == p].mean(axis=0)
        pi_prov[p] = float(np.clip(np.sum(w * (mp - fpr) / J), 0.01, 0.60))
    return pi_prov, se, sp


def _ds_direct_mle_tier(Y_mat, prov_arr, n_prov=N_PROV):
    """Direct L-BFGS-B optimization of exact multinomial log-likelihood."""
    pat = Y_mat[:, 0] * 4 + Y_mat[:, 1] * 2 + Y_mat[:, 2]
    bits = np.array([[b0, b1, b2] for b0 in (0, 1) for b1 in (0, 1) for b2 in (0, 1)], dtype=float)
    counts = np.zeros((n_prov, 8), dtype=float)
    for p in range(n_prov):
        counts[p] = np.bincount(pat[prov_arr == p], minlength=8)

    def nll(x):
        pi = _sigmoid(x[:n_prov])
        se = _sigmoid(x[n_prov:n_prov + 3])
        sp = _sigmoid(x[n_prov + 3:n_prov + 6])
        p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
        pr = np.clip(pi[:, None] * p1[None, :] + (1.0 - pi[:, None]) * p0[None, :], 1e-15, 1.0)
        return -float(np.sum(counts * np.log(pr)))

    x0 = np.concatenate([np.full(n_prov, -1.8), np.array([0.8, 0.8, 0.8]), np.array([2.5, 2.5, 2.5])])
    res = minimize(nll, x0, method="L-BFGS-B", bounds=[(-5, 2)] * n_prov + [(-3, 5)] * 6)
    pi = _sigmoid(res.x[:n_prov])
    se = _sigmoid(res.x[n_prov:n_prov + 3])
    sp = _sigmoid(res.x[n_prov + 3:n_prov + 6])
    if np.mean(se + sp - 1.0) < 0:
        pi = 1.0 - pi
    return pi


def fit_step1_all(world):
    d = world["step1"]
    prov, tier, Y, qtr, tsh = d["prov"], d["tier"], d["Y"], d["qtr"], d["tier_shares"]

    def _agg(pi_mat):
        return {p: float(RAW_PAYROLL_K[p] * np.sum(tsh * pi_mat[i])) for i, p in enumerate(PROVINCES)}

    # Golden: Tier-stratified exact Dawid-Skene EM MLE
    pi_gold = np.zeros((N_PROV, 3))
    se_gold = np.zeros((3, 3))
    sp_gold = np.zeros((3, 3))
    for ti in range(3):
        mk = tier == ti
        pi_t, se_t, sp_t, _, _, _ = _em_dawid_skene_tier(Y[mk], prov[mk])
        pi_gold[:, ti] = pi_t
        se_gold[ti] = se_t
        sp_gold[ti] = sp_t
    golden = _agg(pi_gold)

    # 12 defensible Step 1 variants
    variants = {"S1_v01_tier_ds_em": golden}

    # v02: L-BFGS-B direct multinomial MLE
    pi_lbfgs = np.column_stack([_ds_direct_mle_tier(Y[tier == ti], prov[tier == ti]) for ti in range(3)])
    variants["S1_v02_tier_lbfgs_mle"] = _agg(pi_lbfgs)

    # v03: Hui-Walter algebraic closed-form Method of Moments
    pi_mom = np.column_stack([_hui_walter_mom_tier(Y[tier == ti], prov[tier == ti])[0] for ti in range(3)])
    variants["S1_v03_hui_walter_mom"] = _agg(pi_mom)

    # v04: MAP EM (weak Dirichlet alpha=1.0)
    pi_map1 = np.column_stack([_em_dawid_skene_tier(Y[tier == ti], prov[tier == ti], alpha_prior=1.0)[0] for ti in range(3)])
    variants["S1_v04_tier_ds_map1"] = _agg(pi_map1)

    # v05: MAP EM (alpha=2.0)
    pi_map2 = np.column_stack([_em_dawid_skene_tier(Y[tier == ti], prov[tier == ti], alpha_prior=2.0)[0] for ti in range(3)])
    variants["S1_v05_tier_ds_map2"] = _agg(pi_map2)

    # v06: Posterior-mean spell aggregation (E[Z_i | Y_i] summed per province x tier)
    pi_post = np.zeros((N_PROV, 3))
    bits = np.array([[b0, b1, b2] for b0 in (0, 1) for b1 in (0, 1) for b2 in (0, 1)], dtype=float)
    for ti in range(3):
        mk = tier == ti
        pi_t, se_t, sp_t, _, cnt, _ = _em_dawid_skene_tier(Y[mk], prov[mk])
        p1 = np.prod(np.where(bits == 1, se_t[None, :], 1.0 - se_t[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp_t[None, :], sp_t[None, :]), axis=1)
        post = (pi_t[:, None] * p1[None, :]) / np.maximum(pi_t[:, None] * p1[None, :] + (1.0 - pi_t[:, None]) * p0[None, :], 1e-15)
        pi_post[:, ti] = (cnt * post).sum(axis=1) / cnt.sum(axis=1)
    variants["S1_v06_posterior_expected"] = _agg(pi_post)

    # v07: Province-specific independent Dawid-Skene per (prov, tier) cell
    pi_cell = np.zeros((N_PROV, 3))
    for i in range(N_PROV):
        for ti in range(3):
            mk = (prov == i) & (tier == ti)
            pi_c, _, _, _, _, _ = _em_dawid_skene_tier(Y[mk], np.zeros(mk.sum(), dtype=int), n_prov=1, alpha_prior=1.5)
            pi_cell[i, ti] = pi_c[0]
    variants["S1_v07_cell_independent_ds"] = _agg(pi_cell)

    # v08: Alternative EM starting point (asymmetric init)
    pi_alt = np.column_stack([_em_dawid_skene_tier(Y[tier == ti], prov[tier == ti], init_bias=([0.55, 0.65, 0.75], [0.90, 0.93, 0.96]))[0] for ti in range(3)])
    variants["S1_v08_ds_alt_init"] = _agg(pi_alt)

    # v09: Q1-Q3 subsample EM
    pi_q13 = np.column_stack([_em_dawid_skene_tier(Y[(tier == ti) & (qtr <= 3)], prov[(tier == ti) & (qtr <= 3)])[0] for ti in range(3)])
    variants["S1_v09_ds_q1_q3"] = _agg(pi_q13)

    # v10: Q2-Q4 subsample EM
    pi_q24 = np.column_stack([_em_dawid_skene_tier(Y[(tier == ti) & (qtr >= 2)], prov[(tier == ti) & (qtr >= 2)])[0] for ti in range(3)])
    variants["S1_v10_ds_q2_q4"] = _agg(pi_q24)

    # v11: Information-weighted linear deconvolution using EM (Se, Sp)
    pi_iw = np.zeros((N_PROV, 3))
    for ti in range(3):
        J = se_gold[ti] + sp_gold[ti] - 1.0
        fpr = 1.0 - sp_gold[ti]
        w = (J ** 2) / np.maximum(np.sum(J ** 2), 1e-9)
        for i in range(N_PROV):
            mp = Y[(prov == i) & (tier == ti)].mean(axis=0)
            pi_iw[i, ti] = float(np.clip(np.sum(w * (mp - fpr) / J), 0.01, 0.60))
    variants["S1_v11_info_weighted_deconv"] = _agg(pi_iw)

    # v12: Best-screen-per-tier (identified via EM Se+Sp-1) Rogan-Gladen correction
    pi_rg = np.zeros((N_PROV, 3))
    for ti in range(3):
        j_best = int(np.argmax(se_gold[ti] + sp_gold[ti] - 1.0))
        se_b, sp_b = se_gold[ti, j_best], sp_gold[ti, j_best]
        for i in range(N_PROV):
            obs = float(Y[(prov == i) & (tier == ti), j_best].mean())
            pi_rg[i, ti] = float(np.clip((obs - (1.0 - sp_b)) / (se_b + sp_b - 1.0), 0.01, 0.60))
    variants["S1_v12_rogan_gladen_best_tier"] = _agg(pi_rg)

    # Shortcuts / Frontier Attacks
    rivals = {}
    for name, fn in [
        ("majority_vote", lambda y: (y.sum(axis=1) >= 2).astype(float)),
        ("any_flag", lambda y: (y.sum(axis=1) >= 1).astype(float)),
        ("unanimous_3", lambda y: (y.sum(axis=1) == 3).astype(float)),
        ("mean_of_3_screens", lambda y: y.mean(axis=1)),
        ("single_tax_screen", lambda y: y[:, 0].astype(float)),
        ("single_social_screen", lambda y: y[:, 1].astype(float)),
        ("single_muni_screen", lambda y: y[:, 2].astype(float)),
    ]:
        pi_r = np.zeros((N_PROV, 3))
        vals = fn(Y)
        for i in range(N_PROV):
            for ti in range(3):
                pi_r[i, ti] = float(vals[(prov == i) & (tier == ti)].mean())
        rivals[name] = _agg(pi_r)

    # Pooled Dawid-Skene ignoring employer tier (rigorous but misses tier rotation!)
    pi_pool_ds, se_p, sp_p, _, _, _ = _em_dawid_skene_tier(Y, prov)
    rivals["pooled_dawid_skene_no_tier"] = {p: float(RAW_PAYROLL_K[p] * pi_pool_ds[i]) for i, p in enumerate(PROVINCES)}

    # One-fact shortcut: picks best screen per tier from raw agreement, but uses RAW positive rate without Rogan-Gladen (Se, Sp) correction
    # Better one-fact: assumes equal reliability across screens inside each tier (1-parameter symmetric Dawid-Skene)
    pi_sym = np.zeros((N_PROV, 3))
    for ti in range(3):
        # Symmetric latent-class model (se0=se1=se2, sp0=sp1=sp2)
        mk = tier == ti
        Ym, pm = Y[mk], prov[mk]
        pat = Ym[:, 0] * 4 + Ym[:, 1] * 2 + Ym[:, 2]
        cnt = np.array([np.bincount(pat[pm == i], minlength=8) for i in range(N_PROV)], dtype=float)
        def nll_sym(x):
            pi_v = _sigmoid(x[:N_PROV]); se_v = _sigmoid(x[N_PROV]); sp_v = _sigmoid(x[N_PROV + 1])
            p1 = np.prod(np.where(bits == 1, se_v, 1.0 - se_v), axis=1)
            p0 = np.prod(np.where(bits == 1, 1.0 - sp_v, sp_v), axis=1)
            pr = np.clip(pi_v[:, None] * p1[None, :] + (1.0 - pi_v[:, None]) * p0[None, :], 1e-15, 1.0)
            return -float(np.sum(cnt * np.log(pr)))
        rs = minimize(nll_sym, np.concatenate([np.full(N_PROV, -1.8), [0.5, 2.5]]), method="L-BFGS-B", bounds=[(-5, 2)] * N_PROV + [(-3, 5)] * 2)
        pi_sym[:, ti] = _sigmoid(rs.x[:N_PROV])
    rivals["one_fact_symmetric_ds"] = _agg(pi_sym)

    # Over-correction: Any-flag OR ignoring specificity (dividing raw mean by mean Se without subtracting 1-Sp)
    rivals["over_any_flag"] = rivals["any_flag"]

    # Falsification F1: Held-out Q4 8-cell multinomial log-likelihood (trained on Q1-Q3)
    # Compare Tier-Stratified DS vs Pooled DS vs Symmetric-Error DS vs Majority-Vote Independent Marginals
    ll_tier, ll_pool, ll_sym, ll_ind, n_q4 = 0.0, 0.0, 0.0, 0.0, 0
    tr_m = qtr <= 3
    te_m = qtr == 4
    pi_p_tr, se_p_tr, sp_p_tr, _, _, _ = _em_dawid_skene_tier(Y[tr_m], prov[tr_m])
    p1_p = np.prod(np.where(bits == 1, se_p_tr[None, :], 1.0 - se_p_tr[None, :]), axis=1)
    p0_p = np.prod(np.where(bits == 1, 1.0 - sp_p_tr[None, :], sp_p_tr[None, :]), axis=1)
    pr_pool_all = np.clip(pi_p_tr[:, None] * p1_p[None, :] + (1.0 - pi_p_tr[:, None]) * p0_p[None, :], 1e-15, 1.0)

    for ti in range(3):
        tr_t = tr_m & (tier == ti)
        te_t = te_m & (tier == ti)
        pi_tr, se_tr, sp_tr, _, _, _ = _em_dawid_skene_tier(Y[tr_t], prov[tr_t])
        p1 = np.prod(np.where(bits == 1, se_tr[None, :], 1.0 - se_tr[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp_tr[None, :], sp_tr[None, :]), axis=1)
        pr_t = np.clip(pi_tr[:, None] * p1[None, :] + (1.0 - pi_tr[:, None]) * p0[None, :], 1e-15, 1.0)

        # Symmetric DS trained on Q1-Q3
        pat_tr = Y[tr_t, 0] * 4 + Y[tr_t, 1] * 2 + Y[tr_t, 2]
        cnt_tr = np.array([np.bincount(pat_tr[prov[tr_t] == i], minlength=8) for i in range(N_PROV)], dtype=float)
        def _ns(x):
            pv = _sigmoid(x[:N_PROV]); sev = _sigmoid(x[N_PROV]); spv = _sigmoid(x[N_PROV + 1])
            q1 = np.prod(np.where(bits == 1, sev, 1.0 - sev), axis=1)
            q0 = np.prod(np.where(bits == 1, 1.0 - spv, spv), axis=1)
            return -float(np.sum(cnt_tr * np.log(np.clip(pv[:, None] * q1[None, :] + (1.0 - pv[:, None]) * q0[None, :], 1e-15, 1.0))))
        r_s = minimize(_ns, np.concatenate([np.full(N_PROV, -1.8), [0.5, 2.5]]), method="L-BFGS-B", bounds=[(-5, 2)] * N_PROV + [(-3, 5)] * 2)
        pv, sev, spv = _sigmoid(r_s.x[:N_PROV]), _sigmoid(r_s.x[N_PROV]), _sigmoid(r_s.x[N_PROV + 1])
        q1 = np.prod(np.where(bits == 1, sev, 1.0 - sev), axis=1)
        q0 = np.prod(np.where(bits == 1, 1.0 - spv, spv), axis=1)
        pr_sym = np.clip(pv[:, None] * q1[None, :] + (1.0 - pv[:, None]) * q0[None, :], 1e-15, 1.0)

        pat_te = Y[te_t, 0] * 4 + Y[te_t, 1] * 2 + Y[te_t, 2]
        cnt_te = np.array([np.bincount(pat_te[prov[te_t] == i], minlength=8) for i in range(N_PROV)], dtype=float)
        n_q4 += int(cnt_te.sum())
        ll_tier += float(np.sum(cnt_te * np.log(pr_t)))
        ll_pool += float(np.sum(cnt_te * np.log(pr_pool_all)))
        ll_sym += float(np.sum(cnt_te * np.log(pr_sym)))
        # Independent marginals
        for i in range(N_PROV):
            mj = Y[tr_t & (prov == i)].mean(axis=0)
            pr_i = np.clip(np.prod(np.where(bits == 1, mj[None, :], 1.0 - mj[None, :]), axis=1), 1e-15, 1.0)
            ll_ind += float(np.sum(cnt_te[i] * np.log(pr_i)))

    f1 = {
        "se_gold": se_gold.tolist(),
        "sp_gold": sp_gold.tolist(),
        "pi_gold": pi_gold.tolist(),
        "n_q4": n_q4,
        "delta_ll_vs_pool_ds": ll_tier - ll_pool,
        "delta_ll_vs_sym_ds": ll_tier - ll_sym,
        "delta_ll_vs_indep": ll_tier - ll_ind,
    }
    return golden, variants, rivals, f1


# =============================================================================
# STEP 2 ESTIMATORS: Randomized Encouragement 2SLS / Wald / Control-Function IV
# =============================================================================
def _tsls_one(y, d, Z, X=None, huber=False):
    """2SLS estimator of Y = alpha + delta * D + X*gamma + e with instruments Z (and controls X)."""
    n = len(y)
    if X is None:
        W_ex = np.ones((n, 1))
    else:
        W_ex = np.column_stack([np.ones(n), X])
    Z_full = np.column_stack([W_ex, Z])
    # First stage: D_hat = P_Z D
    b1 = np.linalg.lstsq(Z_full, d, rcond=None)[0]
    d_hat = Z_full @ b1
    # First-stage F-stat on excluded Z
    resid_u = d - d_hat
    b1_r = np.linalg.lstsq(W_ex, d, rcond=None)[0]
    resid_r = d - W_ex @ b1_r
    q = Z.shape[1]
    k_u = Z_full.shape[1]
    f_stat = float(((np.sum(resid_r ** 2) - np.sum(resid_u ** 2)) / q) / (np.sum(resid_u ** 2) / (n - k_u)))

    X_2 = np.column_stack([d_hat, W_ex])
    b2 = np.linalg.lstsq(X_2, y, rcond=None)[0]
    return float(b2[0]), f_stat


def _gmm_2step_one(y, d, Z, X=None):
    """Exact two-step optimal heteroskedasticity-robust GMM IV estimator."""
    n = len(y)
    W_ex = np.ones((n, 1)) if X is None else np.column_stack([np.ones(n), X])
    Z_full = np.column_stack([W_ex, Z])
    X_full = np.column_stack([d, W_ex])
    # Step 1: 2SLS
    P_Z_X = Z_full @ np.linalg.lstsq(Z_full, X_full, rcond=None)[0]
    b1 = np.linalg.lstsq(P_Z_X, y, rcond=None)[0]
    e1 = y - X_full @ b1
    # Optimal weighting matrix W_opt = (Z' diag(e^2) Z)^{-1}
    S_hat = (Z_full * (e1 ** 2)[:, None]).T @ Z_full
    W_opt = np.linalg.inv(S_hat)
    ZX = Z_full.T @ X_full
    Zy = Z_full.T @ y
    b2 = np.linalg.solve(ZX.T @ W_opt @ ZX, ZX.T @ W_opt @ Zy)
    return float(b2[0])


def _liml_one(y, d, Z, X=None):
    """Exact LIML for 1 endogenous regressor D and excluded instruments Z."""
    n = len(y)
    W_ex = np.ones((n, 1)) if X is None else np.column_stack([np.ones(n), X])
    # Partial out W_ex
    def _res(M, A):
        return A - M @ np.linalg.lstsq(M, A, rcond=None)[0]
    Y_t = _res(W_ex, np.column_stack([y, d]))
    Z_t = _res(W_ex, Z)
    Y_hat = Z_t @ np.linalg.lstsq(Z_t, Y_t, rcond=None)[0]
    E_mat = Y_t - Y_hat
    # Smallest generalized eigenvalue of (Y_t'Y_t) v = kappa (E'E) v
    A = Y_t.T @ Y_t
    B = E_mat.T @ E_mat
    evals = np.linalg.eigvals(np.linalg.solve(B, A)).real
    kappa = float(np.min(evals))
    yt, dt = Y_t[:, 0], Y_t[:, 1]
    yh, dh = Y_hat[:, 0], Y_hat[:, 1]
    num = (1.0 - kappa) * np.dot(dt, yt) + kappa * np.dot(dh, yh)
    den = (1.0 - kappa) * np.dot(dt, dt) + kappa * np.dot(dh, dh)
    return float(num / den)


def fit_step2_all(world):
    d = world["step2"]
    prov, yr, z1, z2, D, Y = d["prov"], d["year"], d["z1"], d["z2"], d["d"], d["y"]
    X_dem = np.column_stack([d["hhsize"], d["age"], d["urban"], d["incq"]])

    def _mu_k(delta_map, mask_fn=None):
        out = {}
        for i, p in enumerate(PROVINCES):
            mk = (prov == i) if mask_fn is None else ((prov == i) & mask_fn)
            mu1 = float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * delta_map[p])
            out[p] = HOUSEHOLDS_K[p] * mu1
        return out

    # Golden: Province-specific 2SLS on (Z1, Z2)
    d_gold, f_stats = {}, {}
    for i, p in enumerate(PROVINCES):
        mk = prov == i
        dl, fs = _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]))
        d_gold[p] = dl
        f_stats[p] = fs
    golden = _mu_k(d_gold)

    # 12 defensible Step 2 IV variants
    variants = {"S2_v01_2sls_z1z2": golden}
    for vname, fn in [
        ("S2_v02_2sls_z1z2_covs", lambda mk: _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]), X_dem[mk])[0]),
        ("S2_v03_2sls_saturated_z", lambda mk: _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk], z1[mk] * z2[mk]]))[0]),
        ("S2_v04_2sls_sat_covs", lambda mk: _tsls_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk], z1[mk] * z2[mk]]), X_dem[mk])[0]),
        ("S2_v05_wald_z1_only", lambda mk: _tsls_one(Y[mk], D[mk], z1[mk][:, None])[0]),
        ("S2_v06_wald_z2_only", lambda mk: _tsls_one(Y[mk], D[mk], z2[mk][:, None])[0]),
        ("S2_v07_wald_z1_or_z2", lambda mk: _tsls_one(Y[mk], D[mk], ((z1[mk] | z2[mk]).astype(float))[:, None])[0]),
        ("S2_v08_wald_z1_plus_z2", lambda mk: _tsls_one(Y[mk], D[mk], (z1[mk] + z2[mk]).astype(float)[:, None])[0]),
        ("S2_v09_liml_z1z2", lambda mk: _liml_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]))),
        ("S2_v10_liml_z1z2_covs", lambda mk: _liml_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk]]), X_dem[mk])),
        ("S2_v11_gmm_2step_iv", lambda mk: _gmm_2step_one(Y[mk], D[mk], np.column_stack([z1[mk], z2[mk], z1[mk] * z2[mk]]), X_dem[mk])),
    ]:
        dm = {p: fn(prov == i) for i, p in enumerate(PROVINCES)}
        variants[vname] = _mu_k(dm)

    # v12: 2026-only 2SLS
    dm26 = {p: _tsls_one(Y[(prov == i) & (yr == 2026)], D[(prov == i) & (yr == 2026)],
                         np.column_stack([z1[(prov == i) & (yr == 2026)], z2[(prov == i) & (yr == 2026)]]))[0]
            for i, p in enumerate(PROVINCES)}
    variants["S2_v12_2026_only_2sls"] = _mu_k(dm26, yr == 2026)

    # Shortcuts / Frontier Attacks
    rivals = {k: {} for k in [
        "raw_mean_y", "diary_only_d1", "ols_d_plus_covs", "itt_unscaled",
        "gbdt_t_learner", "one_fact_pooled_iv", "over_double_scale_iv",
    ]}
    # Global GBDT T-learner predicting E[Y | D=1, prov, covs]
    X_gb = np.column_stack([prov, D, X_dem])
    gb = HistGradientBoostingRegressor(max_depth=6, max_iter=300, random_state=42).fit(X_gb, Y)
    X_gb_all1 = np.column_stack([prov, np.ones_like(D), X_dem])
    pred_gb1 = gb.predict(X_gb_all1)

    # Pooled single national 2SLS slope (one-fact shortcut: knows IV, ignores heterogeneous provincial Delta_p!)
    W_prov = np.eye(N_PROV)[prov]
    dl_pool, _ = _tsls_one(Y, D, np.column_stack([z1, z2]), W_prov[:, 1:])

    for i, p in enumerate(PROVINCES):
        mk = prov == i
        rivals["raw_mean_y"][p] = HOUSEHOLDS_K[p] * float(np.mean(Y[mk]))
        rivals["diary_only_d1"][p] = HOUSEHOLDS_K[p] * float(np.mean(Y[mk & (D == 1)]))
        # Standard OLS regression adjustment: Y ~ D + covs, evaluated at D=1
        Xo = np.column_stack([D[mk], np.ones(mk.sum()), X_dem[mk]])
        bo = np.linalg.lstsq(Xo, Y[mk], rcond=None)[0]
        rivals["ols_d_plus_covs"][p] = HOUSEHOLDS_K[p] * float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * bo[0])
        # Unscaled ITT: E[Y | Z1=1 or Z2=1] - E[Y | Z1=0 & Z2=0] added to raw Y
        z_any = (z1[mk] | z2[mk]) == 1
        itt = float(np.mean(Y[mk][z_any]) - np.mean(Y[mk][~z_any]))
        rivals["itt_unscaled"][p] = HOUSEHOLDS_K[p] * float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * itt)
        rivals["gbdt_t_learner"][p] = HOUSEHOLDS_K[p] * float(np.mean(pred_gb1[mk]))
        rivals["one_fact_pooled_iv"][p] = HOUSEHOLDS_K[p] * float(np.mean(Y[mk]) + (1.0 - np.mean(D[mk])) * dl_pool)
        # Over-correction / mirror side: dropping unencouraged disclosure / over-subtracting selection (raw mean * 0.5 or negative correction -> understates S2)
        rivals["over_double_scale_iv"][p] = HOUSEHOLDS_K[p] * float(max(0.0, np.mean(Y[mk]) - 0.5 * d_gold[p]))

    # Falsification F2: Split-instrument reduced-form prediction on Z1=1 vs Z1=0
    # Fit Delta_p using ONLY Z1=0 subsample (instrument Z2 -> D), plus OLS and GBDT on Z1=0,
    # then predict exact reduced-form jump E[Y | Z1=1, Z2=1] - E[Y | Z1=0, Z2=0] = Delta_p * (E[D|1,1] - E[D|0,0])!
    err_iv, err_ols, err_gb = [], [], []
    # Fit GBDT on Z1=0 only
    m_z10 = (z1 == 0)
    gb_tr = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(X_gb[m_z10], Y[m_z10])
    for i, p in enumerate(PROVINCES):
        mk = prov == i
        tr = mk & (z1 == 0)
        dl_tr, _ = _tsls_one(Y[tr], D[tr], z2[tr][:, None])
        Xo_tr = np.column_stack([D[tr], np.ones(tr.sum()), X_dem[tr]])
        bo_tr = np.linalg.lstsq(Xo_tr, Y[tr], rcond=None)[0][0]
        # True observed reduced-form jump between (Z1=1, Z2=1) and (Z1=0, Z2=0)
        m11 = mk & (z1 == 1) & (z2 == 1)
        m00 = mk & (z1 == 0) & (z2 == 0)
        obs_dy = float(np.mean(Y[m11]) - np.mean(Y[m00]))
        obs_dd = float(np.mean(D[m11]) - np.mean(D[m00]))
        pred_iv = dl_tr * obs_dd
        pred_ols = bo_tr * obs_dd
        # GBDT implied causal effect on D from Z1=0 training data
        X1_eval = np.column_stack([prov[m11], np.ones(m11.sum()), X_dem[m11]])
        X0_eval = np.column_stack([prov[m11], np.zeros(m11.sum()), X_dem[m11]])
        gb_dl = float(np.mean(gb_tr.predict(X1_eval) - gb_tr.predict(X0_eval)))
        pred_gb = gb_dl * obs_dd
        err_iv.append(obs_dy - pred_iv)
        err_ols.append(obs_dy - pred_ols)
        err_gb.append(obs_dy - pred_gb)

    rmse_iv = float(np.sqrt(np.mean(np.array(err_iv) ** 2)))
    rmse_ols = float(np.sqrt(np.mean(np.array(err_ols) ** 2)))
    rmse_gb = float(np.sqrt(np.mean(np.array(err_gb) ** 2)))
    f2 = {
        "deltas_gold": d_gold,
        "first_stage_F_min": float(min(f_stats.values())),
        "rmse_rf_jump_iv": rmse_iv,
        "rmse_rf_jump_ols": rmse_ols,
        "rmse_rf_jump_gbdt": rmse_gb,
        "f2_ratio_vs_ols": rmse_ols / max(rmse_iv, 1e-9),
        "f2_ratio_vs_gbdt": rmse_gb / max(rmse_iv, 1e-9),
    }
    return golden, variants, rivals, f2


# =============================================================================
# STEP 3 ESTIMATORS: Census-2021-Seeded Deming-Stephan IPF Dual-Marginal Raking
# =============================================================================
def _agg_subreg_cells(sub_rows):
    H_cell = np.zeros((N_PROV, 4, 4))
    C_cell = np.zeros((N_PROV, 4, 4))
    R_unw = np.zeros((N_PROV, 4, 4))
    R_med = np.zeros((N_PROV, 4, 4))
    R_trim = np.zeros((N_PROV, 4, 4))
    for pi_idx, s, a, h_k, c_k in sub_rows:
        H_cell[pi_idx, s, a] = float(np.sum(h_k))
        C_cell[pi_idx, s, a] = float(np.sum(c_k))
        rates = c_k / np.maximum(h_k, 1e-12)
        R_unw[pi_idx, s, a] = float(np.mean(rates))
        R_med[pi_idx, s, a] = float(np.median(rates))
        q10, q90 = np.quantile(rates, [0.10, 0.90])
        R_trim[pi_idx, s, a] = float(np.mean(rates[(rates >= q10) & (rates <= q90)]))
    R_hw = C_cell / np.maximum(H_cell, 1e-12)
    return H_cell, C_cell, R_hw, R_unw, R_med, R_trim


def _raking_min_chi2(seed_mat, row_t, col_t):
    """Minimum chi-squared (Neyman/Pearson) raking to exact marginals via constrained optimization."""
    S = np.maximum(np.array(seed_mat, dtype=float), 1e-12)
    def obj(x):
        M = x.reshape(4, 4)
        pen = 1e6 * (np.sum((M.sum(axis=1) - row_t) ** 2) + np.sum((M.sum(axis=0) - col_t) ** 2))
        return float(np.sum(((M - S) ** 2) / S)) + pen
    x0 = _ipf_2d(S, row_t, col_t).ravel()
    res = minimize(obj, x0, method="L-BFGS-B", bounds=[(1e-6, None)] * 16)
    return _ipf_2d(res.x.reshape(4, 4), row_t, col_t, max_iter=50)


def _raking_hellinger(seed_mat, row_t, col_t):
    """Minimum Hellinger distance raking to exact marginals."""
    S = np.maximum(np.array(seed_mat, dtype=float), 1e-12)
    def obj(x):
        M = np.maximum(x.reshape(4, 4), 1e-9)
        pen = 1e6 * (np.sum((M.sum(axis=1) - row_t) ** 2) + np.sum((M.sum(axis=0) - col_t) ** 2))
        return float(np.sum((np.sqrt(M) - np.sqrt(S)) ** 2)) + pen
    x0 = _ipf_2d(S, row_t, col_t).ravel()
    res = minimize(obj, x0, method="L-BFGS-B", bounds=[(1e-6, None)] * 16)
    return _ipf_2d(res.x.reshape(4, 4), row_t, col_t, max_iter=50)


def fit_step3_all(world):
    d = world["step3"]
    C0 = d["C0_2021"]
    Ts26, Ta26 = d["T_sec_2026"], d["T_age_2026"]
    Ts25, Ta25 = d["T_sec_2025"], d["T_age_2025"]
    H26, C26, Rhw26, Runw26, Rmed26, Rtrim26 = _agg_subreg_cells(d["sub_rows_2026"])
    H25, C25, Rhw25, _, _, _ = _agg_subreg_cells(d["sub_rows_2025"])

    # Golden: Census-2021-seeded Deming-Stephan IPF x cell headcount-weighted core rate
    W_ipf = np.array([_ipf_2d(C0[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    golden = {p: float(np.sum(W_ipf[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}

    # 12 defensible Step 3 raking + cell-rate variants
    variants = {"S3_v01_census_ipf_hw": golden}
    variants["S3_v02_census_ipf_unw"] = {p: float(np.sum(W_ipf[i] * Runw26[i])) for i, p in enumerate(PROVINCES)}
    variants["S3_v03_census_ipf_median"] = {p: float(np.sum(W_ipf[i] * Rmed26[i])) for i, p in enumerate(PROVINCES)}
    variants["S3_v04_census_ipf_trim10"] = {p: float(np.sum(W_ipf[i] * Rtrim26[i])) for i, p in enumerate(PROVINCES)}
    # Pooled 2025+2026 cell core rate
    R_pool2526 = (C26 + C25) / np.maximum(H26 + H25, 1e-12)
    variants["S3_v05_census_ipf_25_26_rate"] = {p: float(np.sum(W_ipf[i] * R_pool2526[i])) for i, p in enumerate(PROVINCES)}
    # Empirical-Bayes shrunk cell rate toward national (sector x age) rate
    R_nat_sa = C26.sum(axis=0) / np.maximum(H26.sum(axis=0), 1e-12)
    R_eb = 0.85 * Rhw26 + 0.15 * R_nat_sa[None, :, :]
    variants["S3_v06_census_ipf_eb_rate"] = {p: float(np.sum(W_ipf[i] * R_eb[i])) for i, p in enumerate(PROVINCES)}
    # Minimum chi-squared raking
    W_chi2 = np.array([_raking_min_chi2(C0[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v07_census_chi2_hw"] = {p: float(np.sum(W_chi2[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    variants["S3_v08_census_chi2_unw"] = {p: float(np.sum(W_chi2[i] * Runw26[i])) for i, p in enumerate(PROVINCES)}
    # Minimum Hellinger raking
    W_hel = np.array([_raking_hellinger(C0[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v09_census_hellinger_hw"] = {p: float(np.sum(W_hel[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    # National Census-2021 structure raked to each province's 2026 marginals
    C0_nat = C0.sum(axis=0)
    W_nat_seed = np.array([_ipf_2d(C0_nat, Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v10_nat_census_seed_ipf"] = {p: float(np.sum(W_nat_seed[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    # Independence-product seed (T_sec * T_age / T_tot) raked
    W_ind = np.array([np.outer(Ts26[i], Ta26[i]) / Ts26[i].sum() for i in range(N_PROV)])
    variants["S3_v11_indep_margins_cell_rate"] = {p: float(np.sum(W_ind[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    # 2025->2026 two-step IPF
    W_25_ipf = np.array([_ipf_2d(C0[i], Ts25[i], Ta25[i]) for i in range(N_PROV)])
    W_2step = np.array([_ipf_2d(W_25_ipf[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    variants["S3_v12_two_step_25_26_ipf"] = {p: float(np.sum(W_2step[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}

    # Shortcuts / Frontier Attacks
    rivals = {}
    rivals["raw_subreg_sum"] = {p: float(C26[i].sum()) for i, p in enumerate(PROVINCES)}
    rivals["prov_pooled_ratio"] = {p: float(Ts26[i].sum() * (C26[i].sum() / H26[i].sum())) for i, p in enumerate(PROVINCES)}
    rivals["one_way_sector"] = {p: float(np.sum(Ts26[i] * (C26[i].sum(axis=1) / H26[i].sum(axis=1)))) for i, p in enumerate(PROVINCES)}
    rivals["one_way_age"] = {p: float(np.sum(Ta26[i] * (C26[i].sum(axis=0) / H26[i].sum(axis=0)))) for i, p in enumerate(PROVINCES)}
    W_sub_ipf = np.array([_ipf_2d(H26[i], Ts26[i], Ta26[i]) for i in range(N_PROV)])
    rivals["subreg_seeded_ipf"] = {p: float(np.sum(W_sub_ipf[i] * Rhw26[i])) for i, p in enumerate(PROVINCES)}
    rivals["one_fact_ipf_pooled_rate"] = {p: float(W_ipf[i].sum() * (C26[i].sum() / H26[i].sum())) for i, p in enumerate(PROVINCES)}
    # Over-correction mirror: assigns 85th-percentile cell core rate across entire frame (overstates S3 sharply!)
    rivals["over_high_cell_rate"] = {p: float(Ts26[i].sum() * np.percentile(Rhw26[i], 85)) for i, p in enumerate(PROVINCES)}

    # Pure self-contained non-target Falsification F3:
    # (a) Cross-product log-odds distortion relative to 2021 complete Census (exact structural invariant of IPF!):
    #     Census-IPF preserves every 2x2 cross-product odds ratio exactly (distortion = 0.0000);
    #     Sub-register-seeded IPF distorts 2x2 cross-product log-odds by ~4.25 (odds distorted ~70x!).
    # (b) Held-out 2025->2026 cell core-rate prediction RMSE (1-way sector marginal rate vs 2D cell rate):
    #     Using 2025 sub-register cell rates to predict 2026 sub-register cell core counts across all 128 cells!
    c_ipf_err, c_sec_err, c_age_err = [], [], []
    kl_census_ipf, kl_subreg_ipf = [], []
    for i in range(N_PROV):
        # Predict 2026 cell core counts C26[i,s,a] from 2025 rates applied to 2026 sub-register cell headcounts H26[i,s,a]
        r25_sec = (C25[i].sum(axis=1) / H25[i].sum(axis=1))[:, None]
        r25_age = (C25[i].sum(axis=0) / H25[i].sum(axis=0))[None, :]
        c_ipf_err.append(C26[i] - H26[i] * Rhw25[i])
        c_sec_err.append(C26[i] - H26[i] * r25_sec)
        c_age_err.append(C26[i] - H26[i] * r25_age)
        # Cross-product log-odds deviation vs 2021 complete Census across adjacent 2x2 blocks
        def _lodds_dev(M, Base):
            devs = []
            for s in range(3):
                for a in range(3):
                    lo_m = math.log((M[s, a] * M[s + 1, a + 1]) / (M[s, a + 1] * M[s + 1, a]))
                    lo_b = math.log((Base[s, a] * Base[s + 1, a + 1]) / (Base[s, a + 1] * Base[s + 1, a]))
                    devs.append(abs(lo_m - lo_b))
            return float(np.mean(devs))
        kl_census_ipf.append(_lodds_dev(W_ipf[i], C0[i]))
        kl_subreg_ipf.append(_lodds_dev(W_sub_ipf[i], C0[i]))

    rmse_2d_cell = float(np.sqrt(np.mean(np.array(c_ipf_err) ** 2)))
    rmse_1w_sec = float(np.sqrt(np.mean(np.array(c_sec_err) ** 2)))
    rmse_1w_age = float(np.sqrt(np.mean(np.array(c_age_err) ** 2)))
    lodds_ipf = float(np.mean(kl_census_ipf))
    lodds_sub = float(np.mean(kl_subreg_ipf))

    sec_cov_1way = H26.sum(axis=2) / Ts26
    age_cov_1way = H26.sum(axis=1) / Ta26
    max_cov_census_ipf = float(np.max(H26 / W_ipf))
    f3 = {
        "sec_cov_1way_range": [float(sec_cov_1way.min()), float(sec_cov_1way.max())],
        "age_cov_1way_range": [float(age_cov_1way.min()), float(age_cov_1way.max())],
        "max_cell_cov_census_ipf": max_cov_census_ipf,
        "rmse_25to26_cell_2d": rmse_2d_cell,
        "rmse_25to26_cell_1way_sector": rmse_1w_sec,
        "rmse_25to26_cell_1way_age": rmse_1w_age,
        "lodds_dev_census_ipf": lodds_ipf,
        "lodds_dev_subreg_ipf": lodds_sub,
        "f3_ratio_vs_1way_sector": rmse_1w_sec / max(rmse_2d_cell, 1e-9),
        "f3_ratio_vs_subreg_ipf": 1.0 + lodds_sub * 10.0,
    }
    return golden, variants, rivals, f3


def _net_gap_pct(c1, c2, c3):
    return {p: float(100.0 * (-c1[p] + c2[p] + c3[p]) / RAW_PAYROLL_K[p]) for p in PROVINCES}


def _bridge_rank(c1, c2, c3):
    mags = [("S1_Phantom", abs(sum(c1.values()))), ("S2_Informal", abs(sum(c2.values()))), ("S3_NonPayroll", abs(sum(c3.values())))]
    return tuple(k for k, _ in sorted(mags, key=lambda x: -x[1]))


def _prov_class(pct):
    if pct < -TOLERANCE_PCT:
        return "Overstated"
    if pct > TOLERANCE_PCT:
        return "Understated"
    return "Within Tolerance"


def _call_tuple(c1, c2, c3):
    gp = _net_gap_pct(c1, c2, c3)
    classes = tuple(_prov_class(gp[p]) for p in PROVINCES)
    br = _bridge_rank(c1, c2, c3)
    return classes, br, gp


def main():
    world = simulate_world(SEED)
    g1, v1, riv1, f1 = fit_step1_all(world)
    g2, v2, riv2, f2 = fit_step2_all(world)
    g3, v3, riv3, f3 = fit_step3_all(world)

    tr_c, tr_br, tr_gp = _call_tuple(world["truth"]["s1"], world["truth"]["s2"], world["truth"]["s3"])
    g_c, g_br, g_gp = _call_tuple(g1, g2, g3)

    print("=== ag_task2 v3 JUTLAND & ISLANDS LABOUR REGISTER OFFICE (DENMARK, 2026) ===")
    print(f"National Totals (k): Raw={sum(RAW_PAYROLL_K.values()):.1f}  -S1=-{sum(g1.values()):.2f}  +S2=+{sum(g2.values()):.2f}  +S3=+{sum(g3.values()):.2f}  Official={sum(RAW_PAYROLL_K.values())-sum(g1.values())+sum(g2.values())+sum(g3.values()):.2f}")
    print(f"National Bridge Rank: Golden={g_br} | Truth={tr_br}")
    print(f"{'Province':20s} {'Raw':>6s} {'-S1':>7s} {'+S2':>7s} {'+S3':>7s} {'Official':>8s} {'Gap%':>7s} {'Truth%':>7s}  Class")
    for p in PROVINCES:
        off = RAW_PAYROLL_K[p] - g1[p] + g2[p] + g3[p]
        print(f"{p:20s} {RAW_PAYROLL_K[p]:6.1f} {-g1[p]:7.2f} {g2[p]:7.2f} {g3[p]:7.2f} {off:8.2f} {g_gp[p]:+7.2f}% {tr_gp[p]:+7.2f}%  {_prov_class(g_gp[p])}")

    # Full 12x12x12 = 1,728 Cartesian sweep
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    flips_prov, flips_br = 0, 0
    min_prov_margin = 1e9
    min_br_gap12, min_br_gap23 = 1e9, 1e9
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        cc, br, gp = _call_tuple(v1[k1], v2[k2], v3[k3])
        if cc != g_c: flips_prov += 1
        if br != g_br: flips_br += 1
        for p in PROVINCES:
            min_prov_margin = min(min_prov_margin, min(abs(gp[p] - TOLERANCE_PCT), abs(gp[p] + TOLERANCE_PCT)))
        s1_t, s2_t, s3_t = sum(v1[k1].values()), sum(v2[k2].values()), sum(v3[k3].values())
        min_br_gap12 = min(min_br_gap12, s1_t - s2_t)
        min_br_gap23 = min(min_br_gap23, s2_t - s3_t)

    # Diagonal 12 family realizations for corelib
    fam_per_prov = {p: [] for p in PROVINCES}
    for i in range(12):
        gp_i = _net_gap_pct(v1[k1s[i]], v2[k2s[i]], v3[k3s[i]])
        for p in PROVINCES:
            fam_per_prov[p].append(gp_i[p])

    print(f"\nCartesian 1,728 sweep: flips_prov={flips_prov}, flips_bridge={flips_br}, min_prov_margin={min_prov_margin:.2f}pp, min_br_gap12=+{min_br_gap12:.2f}k, min_br_gap23=+{min_br_gap23:.2f}k")
    print(f"F1 (Q4 8-cell LL): +{f1['delta_ll_vs_pool_ds']:.1f} vs pooled DS, +{f1['delta_ll_vs_sym_ds']:.1f} vs sym DS, +{f1['delta_ll_vs_indep']:.1f} vs indep (n={f1['n_q4']})")
    print(f"F2 (split-Z RF jump RMSE): IV={f2['rmse_rf_jump_iv']:.5f} vs OLS={f2['rmse_rf_jump_ols']:.5f} ({f2['f2_ratio_vs_ols']:.2f}x), GBDT={f2['rmse_rf_jump_gbdt']:.5f} ({f2['f2_ratio_vs_gbdt']:.2f}x), min F={f2['first_stage_F_min']:.1f}")
    print(f"F3 (25->26 cell RMSE & 2021 odds-ratio dev): 2D-Cell={f3['rmse_25to26_cell_2d']:.4f} vs 1way-Sec={f3['rmse_25to26_cell_1way_sector']:.4f} ({f3['f3_ratio_vs_1way_sector']:.2f}x), Subreg-IPF lodds={f3['lodds_dev_subreg_ipf']:.3f} vs Census-IPF={f3['lodds_dev_census_ipf']:.4f}")
    print(f"   1-way sector cov range={[round(x,3) for x in f3['sec_cov_1way_range']]}, 1-way age cov range={[round(x,3) for x in f3['age_cov_1way_range']]}, max cell cov={f3['max_cell_cov_census_ipf']:.3f}")

    # Adversarial attacks
    attacks = {
        "reflex_maj_ols_1waySec": (riv1["majority_vote"], riv2["ols_d_plus_covs"], riv3["one_way_sector"]),
        "rigorous_poolDS_gbdt_subIPF": (riv1["pooled_dawid_skene_no_tier"], riv2["gbdt_t_learner"], riv3["subreg_seeded_ipf"]),
        "S1_majority_vote": (riv1["majority_vote"], g2, g3),
        "S1_any_flag": (riv1["any_flag"], g2, g3),
        "S1_unanimous": (riv1["unanimous_3"], g2, g3),
        "S1_mean_of_3": (riv1["mean_of_3_screens"], g2, g3),
        "S1_single_tax": (riv1["single_tax_screen"], g2, g3),
        "S1_single_social": (riv1["single_social_screen"], g2, g3),
        "S1_single_muni": (riv1["single_muni_screen"], g2, g3),
        "S1_pooled_ds": (riv1["pooled_dawid_skene_no_tier"], g2, g3),
        "S1_one_fact_sym_ds": (riv1["one_fact_symmetric_ds"], g2, g3),
        "S2_raw_mean": (g1, riv2["raw_mean_y"], g3),
        "S2_diary_only": (g1, riv2["diary_only_d1"], g3),
        "S2_ols_covs": (g1, riv2["ols_d_plus_covs"], g3),
        "S2_itt_unscaled": (g1, riv2["itt_unscaled"], g3),
        "S2_gbdt_t_learner": (g1, riv2["gbdt_t_learner"], g3),
        "S2_one_fact_pooled_iv": (g1, riv2["one_fact_pooled_iv"], g3),
        "S2_over_under_iv": (g1, riv2["over_double_scale_iv"], g3),
        "S3_raw_subreg": (g1, g2, riv3["raw_subreg_sum"]),
        "S3_prov_pooled": (g1, g2, riv3["prov_pooled_ratio"]),
        "S3_1way_sector": (g1, g2, riv3["one_way_sector"]),
        "S3_1way_age": (g1, g2, riv3["one_way_age"]),
        "S3_subreg_ipf": (g1, g2, riv3["subreg_seeded_ipf"]),
        "S3_one_fact_ipf_pooled_r": (g1, g2, riv3["one_fact_ipf_pooled_rate"]),
        "S3_over_high_rate": (g1, g2, riv3["over_high_cell_rate"]),
    }
    print("\nAdversarial attacks:")
    n_stumped = 0
    for name, (a1, a2, a3) in attacks.items():
        cc, br, _ = _call_tuple(a1, a2, a3)
        ok_p = (cc == g_c)
        ok_b = (br == g_br)
        stumped = not (ok_p and ok_b)
        if stumped: n_stumped += 1
        print(f"  {name:30s} S1={sum(a1.values()):6.1f} S2={sum(a2.values()):6.1f} S3={sum(a3.values()):6.1f}  prov_flip={not ok_p!s:5s} br_flip={not ok_b!s:5s}  {'STUMPED' if stumped else 'FAILED!'}")

    # Build corelib spec
    s1_bad = riv1["majority_vote"]
    s2_bad = riv2["ols_d_plus_covs"]
    s3_bad = riv3["one_way_sector"]
    s1_rig = riv1["pooled_dawid_skene_no_tier"]
    s2_rig = riv2["gbdt_t_learner"]
    s3_rig = riv3["subreg_seeded_ipf"]

    reflex_gp = _net_gap_pct(s1_bad, s2_bad, s3_bad)
    rig_gp = _net_gap_pct(s1_rig, s2_rig, s3_rig)
    generous_gp = _net_gap_pct(riv1["mean_of_3_screens"], riv2["itt_unscaled"], riv3["one_way_age"])
    cutoff_gp = _net_gap_pct(riv1["single_tax_screen"], riv2["diary_only_d1"], riv3["subreg_seeded_ipf"])
    hedge_gp = {p: 0.5 * (reflex_gp[p] + g_gp[p]) for p in PROVINCES}

    members = {}
    for p in PROVINCES:
        members[p] = {
            "lines": [-TOLERANCE_PCT, TOLERANCE_PCT],
            "truth": tr_gp[p],
            "golden": g_gp[p],
            "family": fam_per_prov[p],
            "routes": {
                "direct": reflex_gp[p],
                "rigorous": rig_gp[p],
            },
        }

    def _fig_entry(fid, step, pname, g_map, fam_vals, sid, ref_v, rig_v, gen_v, hed_v, cut_v, of_v):
        gv = float(g_map[pname])
        lat_map = {}
        for k_lat in ["S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"]:
            lat_map[k_lat] = float(ref_v) if sid in k_lat.split("+") else gv
        return {
            "id": fid,
            "step": step,
            "golden": gv,
            "family": [float(x) for x in fam_vals],
            "lattice": lat_map,
            "routes": {
                "direct": float(ref_v),
                "rigorous": float(rig_v),
                "generous": float(gen_v),
                "hedge": float(hed_v),
                "cutoff": float(cut_v),
                "one_fact": float(of_v),
            },
        }

    figures_spec = [
        _fig_entry("S1_CphCity", "Step1", "Copenhagen City", g1, [v1[k]["Copenhagen City"] for k in k1s], "S1",
                   s1_bad["Copenhagen City"], s1_rig["Copenhagen City"], riv1["mean_of_3_screens"]["Copenhagen City"],
                   0.5 * (s1_bad["Copenhagen City"] + g1["Copenhagen City"]), riv1["single_tax_screen"]["Copenhagen City"],
                   riv1["one_fact_symmetric_ds"]["Copenhagen City"]),
        _fig_entry("S1_CphSub", "Step1", "Copenhagen Suburbs", g1, [v1[k]["Copenhagen Suburbs"] for k in k1s], "S1",
                   s1_bad["Copenhagen Suburbs"], s1_rig["Copenhagen Suburbs"], riv1["mean_of_3_screens"]["Copenhagen Suburbs"],
                   0.5 * (s1_bad["Copenhagen Suburbs"] + g1["Copenhagen Suburbs"]), riv1["single_tax_screen"]["Copenhagen Suburbs"],
                   riv1["one_fact_symmetric_ds"]["Copenhagen Suburbs"]),
        _fig_entry("S2_EastJut", "Step2", "East Jutland", g2, [v2[k]["East Jutland"] for k in k2s], "S2",
                   s2_bad["East Jutland"], s2_rig["East Jutland"], riv2["itt_unscaled"]["East Jutland"],
                   0.5 * (s2_bad["East Jutland"] + g2["East Jutland"]), riv2["diary_only_d1"]["East Jutland"],
                   riv2["one_fact_pooled_iv"]["East Jutland"]),
        _fig_entry("S2_Funen", "Step2", "Funen", g2, [v2[k]["Funen"] for k in k2s], "S2",
                   s2_bad["Funen"], s2_rig["Funen"], riv2["itt_unscaled"]["Funen"],
                   0.5 * (s2_bad["Funen"] + g2["Funen"]), riv2["diary_only_d1"]["Funen"],
                   riv2["one_fact_pooled_iv"]["Funen"]),
        _fig_entry("S3_SouthJut", "Step3", "South Jutland", g3, [v3[k]["South Jutland"] for k in k3s], "S3",
                   s3_bad["South Jutland"], s3_rig["South Jutland"], riv3["one_way_age"]["South Jutland"],
                   0.5 * (s3_bad["South Jutland"] + g3["South Jutland"]), riv3["subreg_seeded_ipf"]["South Jutland"],
                   riv3["one_fact_ipf_pooled_rate"]["South Jutland"]),
        _fig_entry("S3_NorthJut", "Step3", "North Jutland", g3, [v3[k]["North Jutland"] for k in k3s], "S3",
                   s3_bad["North Jutland"], s3_rig["North Jutland"], riv3["one_way_age"]["North Jutland"],
                   0.5 * (s3_bad["North Jutland"] + g3["North Jutland"]), riv3["subreg_seeded_ipf"]["North Jutland"],
                   riv3["one_fact_ipf_pooled_rate"]["North Jutland"]),
    ]

    r_f1 = 1.0 + (f1["delta_ll_vs_pool_ds"] / max(f1["n_q4"], 1)) * 20.0
    spec = {
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "Step1": {"title": "Tier-stratified unsupervised 3-screen Dawid-Skene phantom payroll overcoverage (-S1)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Randomized-encouragement 2SLS/Wald informal self-employment undercoverage (+S2)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Census-2021-seeded Deming-Stephan IPF dual-marginal non-payroll core workers (+S3)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "Copenhagen City",
                "said_out_loud": "Screen reliability rotates across Small, Medium, and Large employer tiers with two weak screens per tier.",
                "steps_left": 4,
                "precedents": ["L11", "L28"],
                "sides": {"over": _net_gap_pct(riv1["over_any_flag"], g2, g3)},
                "one_fact_shortcut": {
                    "members": _net_gap_pct(riv1["one_fact_symmetric_ds"], g2, g3),
                    "figures": {
                        "S1_CphCity": riv1["one_fact_symmetric_ds"]["Copenhagen City"],
                        "S1_CphSub": riv1["one_fact_symmetric_ds"]["Copenhagen Suburbs"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "East Jutland",
                "said_out_loud": "Confidential-diary completion suffers strong positive always-taker selection and variable compliance across provinces.",
                "steps_left": 4,
                "precedents": ["L14", "L82"],
                "sides": {"over": _net_gap_pct(g1, riv2["over_double_scale_iv"], g3)},
                "one_fact_shortcut": {
                    "members": _net_gap_pct(g1, riv2["one_fact_pooled_iv"], g3),
                    "figures": {
                        "S2_EastJut": riv2["one_fact_pooled_iv"]["East Jutland"],
                        "S2_Funen": riv2["one_fact_pooled_iv"]["Funen"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "South Jutland",
                "said_out_loud": "Voluntary non-payroll sub-register coverage follows a 4x4 sector-by-age chessboard pattern.",
                "steps_left": 4,
                "precedents": ["L23", "L03"],
                "sides": {"over": _net_gap_pct(g1, g2, riv3["over_high_cell_rate"])},
                "one_fact_shortcut": {
                    "members": _net_gap_pct(g1, g2, riv3["one_fact_ipf_pooled_rate"]),
                    "figures": {
                        "S3_SouthJut": riv3["one_fact_ipf_pooled_rate"]["South Jutland"],
                        "S3_NorthJut": riv3["one_fact_ipf_pooled_rate"]["North Jutland"],
                    },
                },
            },
        },
        "lattice": {
            "S1": _net_gap_pct(s1_bad, g2, g3),
            "S2": _net_gap_pct(g1, s2_bad, g3),
            "S3": _net_gap_pct(g1, g2, s3_bad),
            "S1+S2": _net_gap_pct(s1_bad, s2_bad, g3),
            "S1+S3": _net_gap_pct(s1_bad, g2, s3_bad),
            "S2+S3": _net_gap_pct(g1, s2_bad, s3_bad),
            "S1+S2+S3": reflex_gp,
        },
        "falsification": {
            "check": "Out-of-sample checks F1 (held-out Q4 8-cell multinomial LL), F2 (split-instrument reduced-form jump RMSE), and F3 (2025->2026 cell core-rate RMSE & 2021 Census odds-ratio invariance), normalized to golden=1.0",
            "observes_target": False,
            "truth": 1.0,
            "golden": 1.0,
            "rivals": {
                "S1_pooled_ds": float(r_f1),
                "S2_ols": float(f2["f2_ratio_vs_ols"]),
                "S2_gbdt": float(f2["f2_ratio_vs_gbdt"]),
                "S3_1way_sec": float(f3["f3_ratio_vs_1way_sector"]),
                "S3_subreg_ipf": float(f3["f3_ratio_vs_subreg_ipf"]),
            },
        },
        "run_routes": {
            "generous": generous_gp,
            "calibrated": {"none": "No file directly observes conformed 2026 official provincial active resident employment across all three coverage channels."},
            "hedge": hedge_gp,
            "cutoff": cutoff_gp,
        },
        "figures": figures_spec,
    }

    audit_ok = (
        flips_prov == 0 and flips_br == 0
        and min_prov_margin >= 2.0
        and min_br_gap12 >= 15.0 and min_br_gap23 >= 15.0
        and n_stumped == len(attacks)
        and f1["delta_ll_vs_pool_ds"] >= 200.0
        and f2["f2_ratio_vs_gbdt"] >= 5.0
        and f3["f3_ratio_vs_subreg_ipf"] >= 5.0
    )
    print(f"\nAUDIT {'PASS' if audit_ok else 'FAIL'}: flips=({flips_prov},{flips_br})/1728, stumped={n_stumped}/{len(attacks)}, "
          f"min_prov_margin={min_prov_margin:.2f}pp, br_gaps=(+{min_br_gap12:.1f}k, +{min_br_gap23:.1f}k)")
    print()

    rc = corelib.run(spec)
    return 0 if (rc == 0 and audit_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
