#!/usr/bin/env python3
"""
ag_task12 v2 Core World & Mathematical Proof (corelib.py v4_hardened Level 5).

Organisation: Savo-Karjala Osuusluotto (Finland, EUR, Europe/Helsinki).
Estimand: Projected 2027 24-month net discounted cash recovery rate (% of pool EAD)
across 7 regional distressed-credit pools:
    Net_PV_Recovery_Pct(p) = Coll_Realization_Pct(p) * Court_PV_24m(p) + Garn_PV_24m_Pct(p)
Thresholds (Credit Policy SKO-2027-03):
    Internal Legal >= 52.0% | Hybrid Agency 32.0% to < 52.0% | External Sale < 32.0%

Three genuinely unobserved, zero-validation-handle, open-ground stumps (native pack precision):
  S1 (what, opens KUOP-SAVO): Nonlinear parcel-level mortgage-deed waterfall deconvolution
     inside 4,200 multi-loan closed workout bundles (NO loan-level sale prices exist).
     True payout_j = min(ead_j, max(0, alpha_class * V_parcel - P_prior_j))
                     + u_unsec * max(0, ead_j - max(0, alpha_class * V_parcel - P_prior_j)).
     Naive bundle averages AND linear net-equity OLS (alpha * max(0, V - P_prior)) both fail
     badly on high-encumbrance bundles and misclassify KUOP-SAVO above 32%.
  S2 (who, opens JOEN-KARJ): Nonlinear super-priority (ETUOIK) first-cut + competing-creditor
     garnishment deconvolution inside 18,000+ pooled employer monthly remittance batches
     (NO worker-level payouts and NO employer insolvency lookup table exist).
     True monthly bank cash_i = max(0, gamma_sector * W_i - E_i) * (savo_i / (savo_i + other_i)).
     Naive historical bank rates AND pro-rata/linear batch OLS miss both the first-cut threshold
     and the late-2026 jump in competing/ETUOIK claims on JOEN-KARJ.
  S3 (when, opens TAMP-PIRK): Two-stage district-court queue split (Q_A, Q_B) reconstructed by
     exact monthly stock-flow mass conservation from 24,000+ statutory court fee postings
     (FEE_AUCTION_ORDER transitions Stage A -> Stage B) while Stage B still drains old inventory.
     Single-stage pooled AND recent-2026 clearance velocity (out / Q_tot) both look healthy on
     TAMP-PIRK because Stage B settles 28/mo from its shrinking buffer while Stage A choked!
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1239
MONTHLY_R = 0.005
HORIZON_M = 24
ANNUITY_24M = (1.0 - math.exp(-MONTHLY_R * HORIZON_M)) / MONTHLY_R  # 22.61586...

# Strictly alphabetical pool & court order (zero ranking leaks in registers)
POOLS = [
    "JOEN-KARJ",
    "JYVA-KESK",
    "KOUV-KYMI",
    "KUOP-SAVO",
    "PORI-SATA",
    "TAMP-PIRK",
    "VAAS-POHJ",
]

POOL_META = {
    "JOEN-KARJ": {"name": "Joensuu North Karelia Pool", "legacy": "SK-P1", "court": "CAR-JOE", "legacy_court": "KO-01", "court_name": "North Karelia District Court", "region": "North Karelia"},
    "JYVA-KESK": {"name": "Jyvaskyla Central Finland Pool", "legacy": "SK-P2", "court": "CAR-JYV", "legacy_court": "KO-02", "court_name": "Central Finland District Court", "region": "Central Finland"},
    "KOUV-KYMI": {"name": "Kouvola Kymenlaakso Pool", "legacy": "SK-P3", "court": "CAR-KOU", "legacy_court": "KO-03", "court_name": "Kymenlaakso District Court", "region": "Kymenlaakso"},
    "KUOP-SAVO": {"name": "Kuopio North Savo Pool", "legacy": "SK-P4", "court": "CAR-KUO", "legacy_court": "KO-04", "court_name": "North Savo District Court", "region": "North Savo"},
    "PORI-SATA": {"name": "Pori Satakunta Pool", "legacy": "SK-P5", "court": "CAR-POR", "legacy_court": "KO-05", "court_name": "Satakunta District Court", "region": "Satakunta"},
    "TAMP-PIRK": {"name": "Tampere Pirkanmaa Pool", "legacy": "SK-P6", "court": "CAR-TMP", "legacy_court": "KO-06", "court_name": "Pirkanmaa District Court", "region": "Pirkanmaa"},
    "VAAS-POHJ": {"name": "Vaasa Ostrobothnia Pool", "legacy": "SK-P7", "court": "CAR-VAA", "legacy_court": "KO-07", "court_name": "Ostrobothnia District Court", "region": "Ostrobothnia"},
}

ASSET_CLASSES = ["RESIDENTIAL_APT", "COMMERCIAL_RETAIL", "LIGHT_INDUSTRIAL", "TIMBERLAND"]
TRUE_ALPHA = np.array([0.74, 0.58, 0.48, 0.66])  # Gross auction realization fraction of appraised value
TRUE_UNSEC = 0.06  # Unsecured deficiency realization fraction

SECTORS = ["MANUFACTURING", "TIMBER_FORESTRY", "RETAIL_HOSPITALITY", "PUBLIC_SERVICES"]
TRUE_GAMMA = np.array([0.24, 0.19, 0.16, 0.30])  # Effective monthly garnishable fraction of origination net wage

HURDLE_SALE = 32.0
HURDLE_LEGAL = 52.0

# Target pool profiles (Internal Legal >= 52%, Hybrid Agency 32%-52%, External Sale < 32%):
#   KOUV-KYMI ~ 64% (Legal), VAAS-POHJ ~ 57% (Legal)
#   PORI-SATA ~ 44% (Hybrid), JYVA-KESK ~ 38% (Hybrid)
#   TAMP-PIRK ~ 24% (Sale, opened by S3!), JOEN-KARJ ~ 23% (Sale, opened by S2!), KUOP-SAVO ~ 19% (Sale, opened by S1!)
POOL_DESIGN = {
    "KOUV-KYMI": {
        "n_active": 380, "ead_med": 85.0, "class_probs": [0.48, 0.16, 0.10, 0.26], "ltv_mean": 1.62,
        "prior_prob": 0.36, "prior_ratio": (0.24, 0.40),
        "sec_probs": [0.28, 0.18, 0.14, 0.40], "wage_scale": 1.28, "other_ord_mult": (0.14, 0.32),
        "etuoik_prob_hist": 0.15, "etuoik_prob_2026": 0.62, "etuoik_ratio": (0.55, 0.78),
        "qa_init": 420, "qb_init": 620, "arr_base": 58, "mu_a_early": 0.14, "mu_a_late": 0.095, "mu_b_early": 0.10, "mu_b_late": 0.115,
    },
    "VAAS-POHJ": {
        "n_active": 370, "ead_med": 85.0, "class_probs": [0.40, 0.22, 0.16, 0.22], "ltv_mean": 1.62,
        "prior_prob": 0.44, "prior_ratio": (0.28, 0.44),
        "sec_probs": [0.32, 0.18, 0.16, 0.34], "wage_scale": 1.28, "other_ord_mult": (0.16, 0.38),
        "etuoik_prob_hist": 0.16, "etuoik_prob_2026": 0.64, "etuoik_ratio": (0.56, 0.80),
        "qa_init": 460, "qb_init": 680, "arr_base": 60, "mu_a_early": 0.13, "mu_a_late": 0.088, "mu_b_early": 0.095, "mu_b_late": 0.108,
    },
    "PORI-SATA": {
        "n_active": 360, "ead_med": 85.0, "class_probs": [0.30, 0.26, 0.24, 0.20], "ltv_mean": 1.48,
        "prior_prob": 0.50, "prior_ratio": (0.32, 0.48),
        "sec_probs": [0.30, 0.25, 0.25, 0.20], "wage_scale": 1.20, "other_ord_mult": (0.20, 0.44),
        "etuoik_prob_hist": 0.18, "etuoik_prob_2026": 0.66, "etuoik_ratio": (0.58, 0.82),
        "qa_init": 520, "qb_init": 760, "arr_base": 62, "mu_a_early": 0.12, "mu_a_late": 0.078, "mu_b_early": 0.088, "mu_b_late": 0.100,
    },
    "JYVA-KESK": {
        "n_active": 360, "ead_med": 85.0, "class_probs": [0.24, 0.28, 0.28, 0.20], "ltv_mean": 1.38,
        "prior_prob": 0.56, "prior_ratio": (0.34, 0.50),
        "sec_probs": [0.26, 0.28, 0.28, 0.18], "wage_scale": 1.40, "other_ord_mult": (0.20, 0.44),
        "etuoik_prob_hist": 0.20, "etuoik_prob_2026": 0.62, "etuoik_ratio": (0.56, 0.80),
        "qa_init": 560, "qb_init": 820, "arr_base": 64, "mu_a_early": 0.115, "mu_a_late": 0.072, "mu_b_early": 0.082, "mu_b_late": 0.095,
    },
    # S1 target: high LTV (1.82) behind heavy prior deeds (0.52..0.64 * V) on COM/IND -> alpha*V - P_prior wipes out equity (~15%),
    # while linear net-equity OLS alpha*(V - P_prior) lifts KUOP-SAVO to ~36% (Hybrid Agency!)
    "KUOP-SAVO": {
        "n_active": 380, "ead_med": 90.0, "class_probs": [0.10, 0.40, 0.40, 0.10], "ltv_mean": 1.82,
        "prior_prob": 0.96, "prior_ratio": (0.52, 0.64),
        "sec_probs": [0.25, 0.32, 0.28, 0.15], "wage_scale": 1.95, "other_ord_mult": (0.15, 0.36),
        "etuoik_prob_hist": 0.18, "etuoik_prob_2026": 0.58, "etuoik_ratio": (0.52, 0.74),
        "qa_init": 500, "qb_init": 720, "arr_base": 60, "mu_a_early": 0.125, "mu_a_late": 0.082, "mu_b_early": 0.090, "mu_b_late": 0.102,
    },
    # S2 target: modest collateral (~19% PV-adj), strong wages vs 46k loans -> unencumbered 24m garn ~28% EAD,
    # massive 2026 super-priority ETUOIK (95%, 86%-108% of surplus) collapses garnishment to ~3% -> total ~22% External Sale!
    # Ignoring ETUOIK first-cut or pro-rata lifts JOEN-KARJ to ~40%+ (Hybrid Agency!)
    "JOEN-KARJ": {
        "n_active": 370, "ead_med": 46.0, "class_probs": [0.24, 0.28, 0.28, 0.20], "ltv_mean": 0.74,
        "prior_prob": 0.46, "prior_ratio": (0.32, 0.46),
        "sec_probs": [0.24, 0.26, 0.20, 0.30], "wage_scale": 1.65, "other_ord_mult": (0.10, 0.24),
        "etuoik_prob_hist": 0.08, "etuoik_prob_2026": 0.95, "etuoik_ratio": (0.86, 1.08),
        "qa_init": 500, "qb_init": 720, "arr_base": 58, "mu_a_early": 0.125, "mu_a_late": 0.082, "mu_b_early": 0.090, "mu_b_late": 0.102,
    },
    # S3 target: strong collateral (~74% gross) + modest garnishment (~6%), Stage-A choked early in 2023 (mu_a=0.026 -> 2-stage PV ~0.25 -> total ~24% External Sale!)
    # while Stage-B settles briskly from large pre-2023 buffer (qb_init=4800, mu_b=0.068 -> ~150 settlements/mo in 2026!),
    # so 1-stage recent velocity out/Q_tot looks ~0.044 (PV ~0.58 -> total ~46% Hybrid Agency!)
    "TAMP-PIRK": {
        "n_active": 380, "ead_med": 90.0, "class_probs": [0.46, 0.20, 0.14, 0.20], "ltv_mean": 1.52,
        "prior_prob": 0.38, "prior_ratio": (0.24, 0.38),
        "sec_probs": [0.30, 0.22, 0.28, 0.20], "wage_scale": 1.05, "other_ord_mult": (0.22, 0.48),
        "etuoik_prob_hist": 0.18, "etuoik_prob_2026": 0.62, "etuoik_ratio": (0.55, 0.78),
        "qa_init": 420, "qb_init": 4800, "arr_base": 115, "mu_a_early": 0.14, "mu_a_late": 0.026, "mu_b_early": 0.056, "mu_b_late": 0.072,
    },
}


def tier_of(val):
    if val >= HURDLE_LEGAL:
        return "Internal Legal"
    if val >= HURDLE_SALE:
        return "Hybrid Agency"
    return "External Sale"


def pv_two_stage(mu_a, mu_b, r=MONTHLY_R, h=HORIZON_M):
    """Exact 24-month discounted PV realization factor for sequential two-stage Exp(mu_a) + Exp(mu_b)."""
    mu_a = max(1e-5, float(mu_a))
    mu_b = max(1e-5, float(mu_b))
    if abs(mu_a - mu_b) < 1e-6:
        m = 0.5 * (mu_a + mu_b)
        x = m + r
        return float((m / x) ** 2 * (1.0 - math.exp(-h * x) * (1.0 + h * x)))
    t1 = (1.0 - math.exp(-h * (mu_a + r))) / (mu_a + r)
    t2 = (1.0 - math.exp(-h * (mu_b + r))) / (mu_b + r)
    return float((mu_a * mu_b / (mu_b - mu_a)) * (t1 - t2))


def pv_one_stage(v, r=MONTHLY_R, h=HORIZON_M):
    """Single-stage Exponential 24-month PV realization factor (hurried shortcut)."""
    v = max(1e-5, float(v))
    return float((v / (v + r)) * (1.0 - math.exp(-h * (v + r))))


def waterfall_loan_payout(ead, v_app, p_prior, cls_idx, alpha, unsec):
    """Exact statutory parcel waterfall payout (EUR k) for vectorized arrays."""
    gross_proc = alpha[cls_idx] * v_app
    coll_avail = np.maximum(0.0, gross_proc - p_prior)
    coll_paid = np.minimum(ead, coll_avail)
    deficiency = np.maximum(0.0, ead - coll_paid)
    return coll_paid + unsec * deficiency


def garn_worker_monthly(wage, etuoik, savo_claim, other_ord, sec_idx, gamma):
    """Exact statutory monthly bank garnishment (EUR) after super-priority ETUOIK first-cut."""
    surplus = np.maximum(0.0, gamma[sec_idx] * wage - etuoik)
    share = savo_claim / np.maximum(1e-9, savo_claim + other_ord)
    return surplus * share


def simulate_world(seed=SEED):
    """Generate native-precision arrays representing all operational tables in the pack."""
    rng = np.random.default_rng(seed)

    # ------------------------------------------------------------------
    # 1. ACTIVE 2026-10-31 DISTRESSED LOAN BOOK (7 pools, ~2,600 accounts)
    # ------------------------------------------------------------------
    active_pools = {}
    for p in POOLS:
        d = POOL_DESIGN[p]
        n = d["n_active"]
        cls = rng.choice(4, size=n, p=d["class_probs"])
        ead = np.round(rng.lognormal(mean=np.log(d["ead_med"]), sigma=0.40, size=n).clip(15.0, 420.0), 2)
        v_app = np.round(ead * rng.normal(d["ltv_mean"], 0.14, size=n).clip(0.45, 2.25), 2)
        has_prior = rng.random(n) < d["prior_prob"]
        pr_frac = rng.uniform(d["prior_ratio"][0], d["prior_ratio"][1], size=n)
        p_prior = np.round(np.where(has_prior, v_app * pr_frac, 0.0), 2)

        # Borrower wage & Oct-2026 creditor docket
        sec = rng.choice(4, size=n, p=d["sec_probs"])
        base_wage = rng.normal(2500.0 * d["wage_scale"], 420.0 * d["wage_scale"], size=n).clip(1300.0, 6200.0)
        wage = np.round(base_wage, 2)
        other_ord = np.round(ead * rng.uniform(d["other_ord_mult"][0], d["other_ord_mult"][1], size=n), 2)
        has_et = rng.random(n) < d["etuoik_prob_2026"]
        et_frac = rng.uniform(d["etuoik_ratio"][0], d["etuoik_ratio"][1], size=n)
        etuoik = np.round(np.where(has_et, (TRUE_GAMMA[sec] * wage) * et_frac, 0.0), 2)

        active_pools[p] = {
            "n": n, "cls": cls, "ead": ead, "v_app": v_app, "p_prior": p_prior,
            "sec": sec, "wage": wage, "other_ord": other_ord, "etuoik": etuoik,
        }

    # ------------------------------------------------------------------
    # 2. HISTORICAL MULTI-LOAN SETTLEMENT BUNDLES (S1: 4,200 bundles, 25,200 loans)
    #    ZERO loan-level liquidation payouts exist; ONLY bundle lump-sum cash!
    # ------------------------------------------------------------------
    n_bundles = 4200
    b_sizes = rng.integers(4, 9, size=n_bundles)
    b_pool_idx = rng.integers(0, len(POOLS), size=n_bundles)
    n_bl = int(np.sum(b_sizes))
    b_id = np.repeat(np.arange(n_bundles), b_sizes)

    bl_cls = rng.choice(4, size=n_bl, p=[0.28, 0.25, 0.24, 0.23])
    bl_ead = np.round(rng.lognormal(mean=np.log(85.0), sigma=0.42, size=n_bl).clip(18.0, 380.0), 2)
    bl_v = np.round(bl_ead * rng.normal(1.26, 0.22, size=n_bl).clip(0.55, 2.15), 2)

    b_enc_regime = rng.choice([0, 1, 2], size=n_bundles, p=[0.46, 0.34, 0.20])
    bl_reg = np.repeat(b_enc_regime, b_sizes)
    bl_p_prior = np.zeros(n_bl)
    m0 = (bl_reg == 0) & (rng.random(n_bl) < 0.10)
    m1 = (bl_reg == 1) & (rng.random(n_bl) < 0.50)
    m2 = (bl_reg == 2) & (rng.random(n_bl) < 0.85)
    bl_p_prior[m0] = np.round(bl_v[m0] * rng.uniform(0.10, 0.28, size=int(np.sum(m0))), 2)
    bl_p_prior[m1] = np.round(bl_v[m1] * rng.uniform(0.24, 0.46, size=int(np.sum(m1))), 2)
    bl_p_prior[m2] = np.round(bl_v[m2] * rng.uniform(0.46, 0.68, size=int(np.sum(m2))), 2)

    bl_true_pay = waterfall_loan_payout(bl_ead, bl_v, bl_p_prior, bl_cls, TRUE_ALPHA, TRUE_UNSEC)
    b_true_cash = np.bincount(b_id, weights=bl_true_pay, minlength=n_bundles)
    b_total_ead = np.bincount(b_id, weights=bl_ead, minlength=n_bundles)
    b_total_v = np.bincount(b_id, weights=bl_v, minlength=n_bundles)
    b_total_prior = np.bincount(b_id, weights=bl_p_prior, minlength=n_bundles)
    b_noise = rng.normal(0.0, 0.045 * b_total_ead)
    b_obs_cash = np.round(np.clip(b_true_cash + b_noise, 0.02 * b_total_ead, 1.05 * b_total_ead), 2)
    b_month = rng.integers(0, 58, size=n_bundles)

    bundles = {
        "n_bundles": n_bundles, "b_sizes": b_sizes, "b_pool_idx": b_pool_idx,
        "b_month": b_month, "b_enc_regime": b_enc_regime,
        "b_obs_cash": b_obs_cash, "b_total_ead": b_total_ead,
        "b_total_v": b_total_v, "b_total_prior": b_total_prior,
        "b_id": b_id, "bl_cls": bl_cls, "bl_ead": bl_ead, "bl_v": bl_v, "bl_p_prior": bl_p_prior,
    }

    # ------------------------------------------------------------------
    # 3. POOLED EMPLOYER MONTHLY GARNISHMENT BATCHES (S2: 560 employers x 34 months = 19,040 rows)
    # ------------------------------------------------------------------
    n_emp = 560
    emp_pool_idx = np.repeat(np.arange(len(POOLS)), n_emp // len(POOLS))
    emp_sec = rng.choice(4, size=n_emp, p=[0.28, 0.24, 0.24, 0.24])
    emp_nw = rng.integers(5, 13, size=n_emp)
    n_workers = int(np.sum(emp_nw))
    w_emp = np.repeat(np.arange(n_emp), emp_nw)
    w_pool = emp_pool_idx[w_emp]
    w_sec = emp_sec[w_emp]
    w_ead = np.round(rng.lognormal(mean=np.log(82.0), sigma=0.38, size=n_workers).clip(15.0, 320.0), 2)
    w_wage = np.round(rng.normal(2750.0, 520.0, size=n_workers).clip(1400.0, 5400.0), 2)

    n_gmonths = 34
    n_q = 12
    emp_et_tier = rng.choice([0, 1, 2], size=n_emp, p=[0.48, 0.30, 0.22])
    w_other_q = np.zeros((n_q, n_workers))
    w_etuoik_q = np.zeros((n_q, n_workers))
    for q in range(n_q):
        mult = rng.uniform(0.15, 0.65, size=n_workers)
        et_p = np.where(emp_et_tier[w_emp] == 0, 0.05, np.where(emp_et_tier[w_emp] == 1, 0.38, 0.78))
        et_f = rng.uniform(0.35, 0.98, size=n_workers)
        joen_m = (w_pool == 0)
        if q < 10:
            mult[joen_m] = rng.uniform(0.10, 0.26, size=int(np.sum(joen_m)))
            et_p[joen_m] = 0.06
        else:
            mult[joen_m] = rng.uniform(0.16, 0.34, size=int(np.sum(joen_m)))
            et_p[joen_m] = 0.85
            et_f[joen_m] = rng.uniform(0.80, 1.04, size=int(np.sum(joen_m)))
        w_other_q[q] = np.round(w_ead * mult, 2)
        has_e = rng.random(n_workers) < et_p
        w_etuoik_q[q] = np.round(np.where(has_e, (TRUE_GAMMA[w_sec] * w_wage) * et_f, 0.0), 2)

    batch_remit = np.zeros((n_gmonths, n_emp))
    batch_savo_ead = np.bincount(w_emp, weights=w_ead, minlength=n_emp)
    for m in range(n_gmonths):
        q = min(n_q - 1, m // 3)
        w_cash = garn_worker_monthly(w_wage, w_etuoik_q[q], w_ead, w_other_q[q], w_sec, TRUE_GAMMA)
        e_true = np.bincount(w_emp, weights=w_cash, minlength=n_emp)
        sig = np.maximum(24.0, 0.09 * e_true)
        batch_remit[m] = np.round(np.maximum(0.0, e_true + rng.normal(0.0, sig)), 2)

    garn = {
        "n_emp": n_emp, "n_gmonths": n_gmonths, "n_q": n_q,
        "emp_pool_idx": emp_pool_idx, "emp_sec": emp_sec, "emp_nw": emp_nw, "emp_et_tier": emp_et_tier,
        "w_emp": w_emp, "w_pool": w_pool, "w_sec": w_sec, "w_ead": w_ead, "w_wage": w_wage,
        "w_other_q": w_other_q, "w_etuoik_q": w_etuoik_q,
        "batch_remit": batch_remit, "batch_savo_ead": batch_savo_ead,
    }

    # ------------------------------------------------------------------
    # 4. TWO-STAGE DISTRICT-COURT QUEUE STOCK-FLOW (S3: 7 courts x 58 months = 406 court-months)
    # ------------------------------------------------------------------
    n_cmonths = 58
    courts = {}
    for p in POOLS:
        d = POOL_DESIGN[p]
        qa = int(d["qa_init"])
        qb = int(d["qb_init"])
        arr_l, a2b_l, bout_l, qa_l, qb_l, qtot_l = [], [], [], [], [], []
        for m in range(n_cmonths):
            # Transition in early 2023 (m=14..20) so 2023H2-2026 (38 months!) is stationary for razor-tight S3 bands
            if m < 14:
                lam_a, lam_b = d["mu_a_early"], d["mu_b_early"]
            elif m < 20:
                w = (m - 13) / 7.0
                lam_a = (1.0 - w) * d["mu_a_early"] + w * d["mu_a_late"]
                lam_b = (1.0 - w) * d["mu_b_early"] + w * d["mu_b_late"]
            else:
                lam_a, lam_b = d["mu_a_late"], d["mu_b_late"]

            # Slight seasonal court filing rhythm (summer recess Jul)
            cal_m = (m % 12) + 1
            seas = 0.85 if cal_m == 7 else (1.06 if cal_m in (10, 11) else 1.0)
            arr = max(8, int(rng.poisson(d["arr_base"] * seas)))
            # Stage A -> B transitions (billed FEE_AUCTION_ORDER!)
            a2b = int(min(qa + arr - 5, max(2, rng.poisson(max(2.0, qa * lam_a)))))
            qa_new = qa + arr - a2b
            # Stage B -> Final Auction Settlement
            bout = int(min(qb + a2b - 5, max(2, rng.poisson(max(2.0, qb * lam_b)))))
            qb_new = qb + a2b - bout

            arr_l.append(arr)
            a2b_l.append(a2b)
            bout_l.append(bout)
            qa_l.append(qa_new)
            qb_l.append(qb_new)
            qtot_l.append(qa_new + qb_new)
            qa, qb = qa_new, qb_new

        courts[p] = {
            "qa_init": int(d["qa_init"]),
            "qb_init": int(d["qb_init"]),
            "arr": np.array(arr_l, dtype=int),
            "a2b": np.array(a2b_l, dtype=int),
            "bout": np.array(bout_l, dtype=int),
            "qa": np.array(qa_l, dtype=int),
            "qb": np.array(qb_l, dtype=int),
            "qtot": np.array(qtot_l, dtype=int),
            "true_mu_a": d["mu_a_late"],
            "true_mu_b": d["mu_b_late"],
        }

    return {"active": active_pools, "bundles": bundles, "garn": garn, "courts": courts}


# ======================================================================
# ESTIMATORS (BLIND — READ ONLY WHAT SHIPS IN THE PACK!)
# ======================================================================

def fit_s1(world, mode="golden"):
    """Estimate Collateral Realization Rate (% pool EAD) from multi-loan bundles + deeds."""
    b = world["bundles"]
    b_id = b["b_id"]
    n_b = b["n_bundles"]
    obs = b["b_obs_cash"]
    b_ead = b["b_total_ead"]

    def _pred_bundles(theta):
        alpha = theta[:4]
        unsec = theta[4]
        lp = waterfall_loan_payout(b["bl_ead"], b["bl_v"], b["bl_p_prior"], b["bl_cls"], alpha, unsec)
        return np.bincount(b_id, weights=lp, minlength=n_b)

    if mode in ("golden", "nls_rel", "nls_unwt", "huber", "soft_l1", "recent_36m", "trimmed_5pct"):
        if mode == "recent_36m":
            bmask = b["b_month"] >= 22
        else:
            bmask = np.ones(n_b, dtype=bool)

        w_scale = np.ones(n_b) if mode == "nls_unwt" else b_ead
        loss_fn = "huber" if mode == "huber" else ("soft_l1" if mode == "soft_l1" else "linear")

        def _res(theta):
            pred = _pred_bundles(theta)
            r = (pred[bmask] - obs[bmask]) / w_scale[bmask]
            if mode == "trimmed_5pct":
                q95 = np.quantile(np.abs(r), 0.95)
                r = np.where(np.abs(r) <= q95, r, 0.0)
            return r

        opt = least_squares(
            _res,
            x0=np.array([0.65, 0.65, 0.65, 0.65, 0.05]),
            bounds=([0.10, 0.10, 0.10, 0.10, 0.0], [1.0, 1.0, 1.0, 1.0, 0.40]),
            loss=loss_fn,
            f_scale=0.05,
        )
        alpha_hat = opt.x[:4]
        unsec_hat = float(opt.x[4])
        pred_b = _pred_bundles(opt.x)
        coll_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            lp = waterfall_loan_payout(ap["ead"], ap["v_app"], ap["p_prior"], ap["cls"], alpha_hat, unsec_hat)
            coll_pct[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
        return coll_pct, pred_b, {"alpha": alpha_hat, "unsec": unsec_hat}

    if mode == "direct":
        # Naive face-value appraisal coverage ignoring discounts and prior deeds
        coll_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            lp = np.minimum(ap["ead"], ap["v_app"])
            coll_pct[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
        pred_b = np.bincount(b_id, weights=np.minimum(b["bl_ead"], b["bl_v"]), minlength=n_b)
        return coll_pct, pred_b, {}

    if mode == "reflex":
        # Hurried pool-level historical bundle cash/EAD ratio (ignores parcel-level prior-deed composition of 2026 active book!)
        pool_rate = {}
        pred_b = np.zeros(n_b)
        for pi, p in enumerate(POOLS):
            m = b["b_pool_idx"] == pi
            r = float(np.sum(obs[m]) / np.sum(b_ead[m]))
            pool_rate[p] = 100.0 * r
            pred_b[m] = r * b_ead[m]
        return pool_rate, pred_b, {}

    if mode == "rigorous_linear_equity":
        # Strongest linear standard route: joins deeds, computes net equity max(0, V - P_prior), fits linear OLS by asset class!
        # Fails because true waterfall puts P_prior INSIDE max(0, alpha * V - P_prior)!
        net_eq = np.minimum(b["bl_ead"], np.maximum(0.0, b["bl_v"] - b["bl_p_prior"]))
        X = np.column_stack([
            np.bincount(b_id, weights=np.where(b["bl_cls"] == c, net_eq, 0.0), minlength=n_b)
            for c in range(4)
        ] + [b_ead])
        beta = np.linalg.lstsq(X / b_ead[:, None], obs / b_ead, rcond=None)[0]
        pred_b = X @ beta
        coll_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            ne = np.minimum(ap["ead"], np.maximum(0.0, ap["v_app"] - ap["p_prior"]))
            tot = sum(beta[c] * float(np.sum(ne[ap["cls"] == c])) for c in range(4)) + beta[4] * float(np.sum(ap["ead"]))
            coll_pct[p] = 100.0 * float(np.clip(tot / np.sum(ap["ead"]), 0.0, 1.0))
        return coll_pct, pred_b, {"beta": beta}

    if mode == "ofs_single_alpha_no_prior":
        # One-fact shortcut: deconvolves bundle alphas by asset class WITHOUT subtracting prior bearer deeds!
        def _res0(theta):
            lp = waterfall_loan_payout(b["bl_ead"], b["bl_v"], np.zeros_like(b["bl_p_prior"]), b["bl_cls"], theta[:4], theta[4])
            return (np.bincount(b_id, weights=lp, minlength=n_b) - obs) / b_ead
        opt = least_squares(_res0, x0=np.array([0.6, 0.6, 0.6, 0.6, 0.05]), bounds=([0.1]*4+[0.0], [1.0]*4+[0.4]))
        pred_b = np.bincount(b_id, weights=waterfall_loan_payout(b["bl_ead"], b["bl_v"], np.zeros_like(b["bl_p_prior"]), b["bl_cls"], opt.x[:4], opt.x[4]), minlength=n_b)
        coll_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            lp = waterfall_loan_payout(ap["ead"], ap["v_app"], np.zeros_like(ap["p_prior"]), ap["cls"], opt.x[:4], opt.x[4])
            coll_pct[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
        return coll_pct, pred_b, {}

    if mode == "cutoff_clean_bundles_only":
        # Frontier cutoff route: drops heavily encumbered bundles and fits alpha on clean bundles only, then applies without prior-deed clipping
        clean_b = (b["b_total_prior"] / np.maximum(1.0, b["b_total_v"])) < 0.05
        def _resc(theta):
            lp = waterfall_loan_payout(b["bl_ead"], b["bl_v"], b["bl_p_prior"], b["bl_cls"], theta[:4], theta[4])
            return (np.bincount(b_id, weights=lp, minlength=n_b)[clean_b] - obs[clean_b]) / b_ead[clean_b]
        opt = least_squares(_resc, x0=np.array([0.65]*4+[0.05]), bounds=([0.1]*4+[0.0], [1.0]*4+[0.4]))
        # Cutoff solver applies clean-bundle alpha to net appraised value linearly
        pred_b = np.bincount(b_id, weights=np.minimum(b["bl_ead"], opt.x[:4][b["bl_cls"]] * np.maximum(0.0, b["bl_v"] - b["bl_p_prior"])), minlength=n_b)
        coll_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            lp = np.minimum(ap["ead"], opt.x[:4][ap["cls"]] * np.maximum(0.0, ap["v_app"] - ap["p_prior"]))
            coll_pct[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
        return coll_pct, pred_b, {}

    if mode == "over_s1":
        # Over-correction: applies worst asset-class realization (0.48 * 0.85) AND double-counts prior deeds / zero unsecured recovery
        coll_g, _, meta = fit_s1(world, "golden")
        a_min = float(np.min(meta["alpha"])) * 0.82
        a_ov = np.full(4, a_min)
        coll_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            lp = waterfall_loan_payout(ap["ead"], ap["v_app"], 1.35 * ap["p_prior"], ap["cls"], a_ov, 0.0)
            coll_pct[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
        pred_b = np.bincount(b_id, weights=waterfall_loan_payout(b["bl_ead"], b["bl_v"], 1.35 * b["bl_p_prior"], b["bl_cls"], a_ov, 0.0), minlength=n_b)
        return coll_pct, pred_b, {}

    raise ValueError(mode)


def fit_s2(world, mode="golden"):
    """Estimate 24-month discounted payroll-garnishment cash recovery (% pool EAD) from employer batches + docket."""
    g = world["garn"]
    n_emp = g["n_emp"]
    n_m = g["n_gmonths"]
    w_emp = g["w_emp"]
    w_sec = g["w_sec"]
    w_ead = g["w_ead"]
    w_wage = g["w_wage"]
    obs_m = g["batch_remit"]  # shape (n_m, n_emp)

    # Collapse employer remittances by quarter (12 quarters x 560 employers = 6,720 cells) for fast exact fitting
    q_obs = np.zeros((g["n_q"], n_emp))
    q_cnt = np.zeros(g["n_q"])
    for m in range(n_m):
        q = min(g["n_q"] - 1, m // 3)
        q_obs[q] += obs_m[m]
        q_cnt[q] += 1
    q_obs /= q_cnt[:, None]

    def _pred_q(gamma, use_etuoik=True, prorata_etuoik=False):
        pq = np.zeros((g["n_q"], n_emp))
        for q in range(g["n_q"]):
            if prorata_etuoik:
                # Wrong: treats ETUOIK as pro-rata creditor instead of first-cut super-priority
                eq_ead = g["w_etuoik_q"][q] * 24.0 / 1000.0
                wc = gamma[w_sec] * w_wage * (w_ead / np.maximum(1e-9, w_ead + g["w_other_q"][q] + eq_ead))
            elif use_etuoik:
                wc = garn_worker_monthly(w_wage, g["w_etuoik_q"][q], w_ead, g["w_other_q"][q], w_sec, gamma)
            else:
                wc = garn_worker_monthly(w_wage, np.zeros_like(w_wage), w_ead, g["w_other_q"][q], w_sec, gamma)
            pq[q] = np.bincount(w_emp, weights=wc, minlength=n_emp)
        return pq

    if mode in ("golden", "nls_unwt", "nls_eadwt", "huber", "soft_l1", "recent_2025_2026", "trimmed_5pct"):
        q_idx = np.arange(4, g["n_q"]) if mode == "recent_2025_2026" else np.arange(g["n_q"])
        w_sc = g["batch_savo_ead"] if mode == "nls_eadwt" else np.ones(n_emp)
        loss_fn = "huber" if mode == "huber" else ("soft_l1" if mode == "soft_l1" else "linear")

        def _res(gamma):
            pq = _pred_q(gamma, use_etuoik=True)
            r = ((pq[q_idx] - q_obs[q_idx]) / w_sc[None, :]).ravel()
            if mode == "trimmed_5pct":
                q95 = np.quantile(np.abs(r), 0.95)
                r = np.where(np.abs(r) <= q95, r, 0.0)
            return r

        opt = least_squares(_res, x0=np.full(4, 0.20), bounds=(0.02, 0.60), loss=loss_fn, f_scale=40.0)
        g_hat = opt.x
        pq_hat = _pred_q(g_hat, use_etuoik=True)
        garn_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            m_eur = garn_worker_monthly(ap["wage"], ap["etuoik"], ap["ead"], ap["other_ord"], ap["sec"], g_hat)
            pv_eur_k = float(np.sum(m_eur) * ANNUITY_24M / 1000.0)
            garn_pct[p] = 100.0 * pv_eur_k / float(np.sum(ap["ead"]))
        return garn_pct, pq_hat, {"gamma": g_hat}

    if mode == "direct":
        # Naive statutory 1/3 gross garnishment ignoring competing creditors, sector attrition, and ETUOIK
        garn_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            m_eur = 0.25 * ap["wage"]
            garn_pct[p] = 100.0 * float(np.sum(m_eur) * ANNUITY_24M / 1000.0) / float(np.sum(ap["ead"]))
        pq_hat = np.zeros_like(q_obs)
        for q in range(g["n_q"]):
            pq_hat[q] = np.bincount(w_emp, weights=0.25 * w_wage, minlength=n_emp)
        return garn_pct, pq_hat, {}

    if mode == "reflex":
        # Hurried historical pool-level realized monthly bank garnishment per EUR of Savo EAD (ignores 2026 docket surge!)
        garn_pct = {}
        pq_hat = np.zeros_like(q_obs)
        for pi, p in enumerate(POOLS):
            em = g["emp_pool_idx"] == pi
            # Average monthly EUR remitted per EUR k of EAD across 2024-2026
            rate_eur_per_eadk = float(np.mean(obs_m[:, em].sum(axis=1)) / np.sum(g["batch_savo_ead"][em]))
            garn_pct[p] = 100.0 * (rate_eur_per_eadk * ANNUITY_24M / 1000.0)
            pq_hat[:, em] = rate_eur_per_eadk * g["batch_savo_ead"][None, em]
        return garn_pct, pq_hat, {}

    if mode == "rigorous_no_etuoik_firstcut":
        # Strongest standard linear route: links competing ordinary creditors, ignores ETUOIK first-cut (fits linear gamma on wage*share)
        def _res0(gamma):
            return (_pred_q(gamma, use_etuoik=False) - q_obs).ravel()
        opt = least_squares(_res0, x0=np.full(4, 0.20), bounds=(0.02, 0.60))
        g_hat = opt.x
        pq_hat = _pred_q(g_hat, use_etuoik=False)
        garn_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            m_eur = garn_worker_monthly(ap["wage"], np.zeros_like(ap["etuoik"]), ap["ead"], ap["other_ord"], ap["sec"], g_hat)
            garn_pct[p] = 100.0 * float(np.sum(m_eur) * ANNUITY_24M / 1000.0) / float(np.sum(ap["ead"]))
        return garn_pct, pq_hat, {"gamma": g_hat}

    if mode == "ofs_prorata_etuoik":
        # One-fact shortcut: treats ETUOIK as another pro-rata creditor instead of super-priority first-cut
        def _resp(gamma):
            return (_pred_q(gamma, use_etuoik=True, prorata_etuoik=True) - q_obs).ravel()
        opt = least_squares(_resp, x0=np.full(4, 0.20), bounds=(0.02, 0.60))
        g_hat = opt.x
        pq_hat = _pred_q(g_hat, use_etuoik=True, prorata_etuoik=True)
        garn_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            eq_ead = ap["etuoik"] * 24.0 / 1000.0
            m_eur = g_hat[ap["sec"]] * ap["wage"] * (ap["ead"] / np.maximum(1e-9, ap["ead"] + ap["other_ord"] + eq_ead))
            garn_pct[p] = 100.0 * float(np.sum(m_eur) * ANNUITY_24M / 1000.0) / float(np.sum(ap["ead"]))
        return garn_pct, pq_hat, {}

    if mode == "cutoff_zero_etuoik_employers":
        # Cutoff route: estimates gamma ONLY on zero-ETUOIK employers, then forgets to subtract ETUOIK on active 2026 accounts
        clean_e = g["emp_et_tier"] == 0
        def _resc(gamma):
            return (_pred_q(gamma, use_etuoik=False)[:, clean_e] - q_obs[:, clean_e]).ravel()
        opt = least_squares(_resc, x0=np.full(4, 0.20), bounds=(0.02, 0.60))
        g_hat = opt.x
        pq_hat = _pred_q(g_hat, use_etuoik=False)
        garn_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            m_eur = garn_worker_monthly(ap["wage"], np.zeros_like(ap["etuoik"]), ap["ead"], ap["other_ord"], ap["sec"], g_hat)
            garn_pct[p] = 100.0 * float(np.sum(m_eur) * ANNUITY_24M / 1000.0) / float(np.sum(ap["ead"]))
        return garn_pct, pq_hat, {}

    if mode == "over_s2":
        # Over-correction: assumes ANY debtor with ETUOIK > 0 yields 0 bank garnishment + applies lowest sector gamma * 0.65
        _, _, meta = fit_s2(world, "golden")
        g_min = np.full(4, float(np.min(meta["gamma"])) * 0.60)
        garn_pct = {}
        for p in POOLS:
            ap = world["active"][p]
            m_eur = np.where(ap["etuoik"] > 0.0, 0.0, g_min[ap["sec"]] * ap["wage"] * (ap["ead"] / np.maximum(1e-9, ap["ead"] + ap["other_ord"])))
            garn_pct[p] = 100.0 * float(np.sum(m_eur) * ANNUITY_24M / 1000.0) / float(np.sum(ap["ead"]))
        pq_hat = np.zeros_like(q_obs)
        return garn_pct, pq_hat, {}

    raise ValueError(mode)


def fit_s3(world, mode="golden"):
    """Estimate 24-month discounted judicial collateral realization PV factor from two-stage court stock-flow."""
    pv_map = {}
    mu_info = {}
    for p in POOLS:
        c = world["courts"][p]
        # Exact stock-flow reconstruction from 2021-12-31 census init + fee ledger transitions
        qa = np.empty_like(c["qa"], dtype=float)
        qb = np.empty_like(c["qb"], dtype=float)
        qa_prev, qb_prev = float(c["qa_init"]), float(c["qb_init"])
        for t in range(len(c["arr"])):
            qa_prev = qa_prev + c["arr"][t] - c["a2b"][t]
            qb_prev = qb_prev + c["a2b"][t] - c["bout"][t]
            qa[t] = qa_prev
            qb[t] = qb_prev
        assert np.all(np.round(qa + qb).astype(int) == c["qtot"]), f"Conservation break on {p}"

        # Stage-start stock for monthly hazard rate: q_prev(t)
        qa_start = np.concatenate([[c["qa_init"]], qa[:-1]])
        qb_start = np.concatenate([[c["qb_init"]], qb[:-1]])
        qtot_start = qa_start + qb_start
        ha = c["a2b"] / np.maximum(1.0, qa_start)
        hb = c["bout"] / np.maximum(1.0, qb_start)
        h_1stage = c["bout"] / np.maximum(1.0, qtot_start)
        m_idx = np.arange(len(ha), dtype=float)
        m_max = float(m_idx[-1])

        if mode in ("golden", "ewma_hl6"):
            w = 0.5 ** ((m_max - m_idx) / 6.0)
            ma = float(np.average(ha, weights=w))
            mb = float(np.average(hb, weights=w))
            pv = pv_two_stage(ma, mb)
        elif mode == "ewma_hl4":
            w = 0.5 ** ((m_max - m_idx) / 4.0)
            ma = float(np.average(ha, weights=w))
            mb = float(np.average(hb, weights=w))
            pv = pv_two_stage(ma, mb)
        elif mode == "ewma_hl8":
            w = 0.5 ** ((m_max - m_idx) / 8.0)
            ma = float(np.average(ha, weights=w))
            mb = float(np.average(hb, weights=w))
            pv = pv_two_stage(ma, mb)
        elif mode == "recent_12m_ratio":
            ma = float(np.sum(c["a2b"][-12:]) / np.sum(qa_start[-12:]))
            mb = float(np.sum(c["bout"][-12:]) / np.sum(qb_start[-12:]))
            pv = pv_two_stage(ma, mb)
        elif mode == "recent_6m_ratio":
            ma = float(np.sum(c["a2b"][-6:]) / np.sum(qa_start[-6:]))
            mb = float(np.sum(c["bout"][-6:]) / np.sum(qb_start[-6:]))
            pv = pv_two_stage(ma, mb)
        elif mode == "recent_10m_2026":
            ma = float(np.sum(c["a2b"][-10:]) / np.sum(qa_start[-10:]))
            mb = float(np.sum(c["bout"][-10:]) / np.sum(qb_start[-10:]))
            pv = pv_two_stage(ma, mb)
        elif mode == "direct":
            # Immediate undiscounted realization (PV = 1.0)
            ma, mb, pv = 1.0, 1.0, 1.0
        elif mode == "reflex":
            # Single-stage pooled 2022-2026 clearance velocity (sum(bout) / sum(qtot))
            v = float(np.sum(c["bout"]) / np.sum(qtot_start))
            ma, mb, pv = v, v, pv_one_stage(v)
        elif mode == "rigorous_recent_1stage":
            # Strongest standard single-stage route: 2026 recent EWMA(hl=6) on final settlements / total backlog!
            # STILL FAILS on TAMP-PIRK because Stage B settles 24/mo from old buffer while Stage A choked!
            w = 0.5 ** ((m_max - m_idx) / 6.0)
            v = float(np.average(h_1stage, weights=w))
            ma, mb, pv = v, v, pv_one_stage(v)
        elif mode == "ofs_recent_12m_1stage":
            # One-fact shortcut: uses recent 12m settlements / total backlog in single-stage formula
            v = float(np.sum(c["bout"][-12:]) / np.sum(qtot_start[-12:]))
            ma, mb, pv = v, v, pv_one_stage(v)
        elif mode == "cutoff_min_stage_1stage":
            # Cutoff route: takes total settlements / total backlog in Erlang-2 with symmetric rate 2*v
            v = float(np.sum(c["bout"][-12:]) / np.sum(qtot_start[-12:]))
            ma, mb, pv = 2.0 * v, 2.0 * v, pv_two_stage(2.0 * v, 2.0 * v)
        elif mode == "over_s3":
            # Over-correction: takes slowest stage hazard and applies it symmetrically to BOTH stages * 0.55
            w = 0.5 ** ((m_max - m_idx) / 6.0)
            ma = float(np.average(ha, weights=w))
            mb = float(np.average(hb, weights=w))
            m_low = min(ma, mb) * 0.45
            pv = pv_two_stage(m_low, m_low)
        else:
            raise ValueError(mode)

        pv_map[p] = pv
        mu_info[p] = {"mu_a": ma, "mu_b": mb, "qa_end": int(qa[-1]), "qb_end": int(qb[-1])}
    return pv_map, mu_info


def assemble(c1, c2, c3):
    """Exact SKO-2027-03 balance: Net_PV_Recovery_Pct(p) = Coll_Realization(p) * Court_PV_24m(p) + Garn_PV_24m(p)."""
    net = {p: float(c1[p] * c3[p] + c2[p]) for p in POOLS}
    figs = {
        "C1_kuop_coll_realization_pct": float(c1["KUOP-SAVO"]),
        "C2_joen_garn_pv_pct": float(c2["JOEN-KARJ"]),
        "C3_tamp_court_pv_pct": float(100.0 * c3["TAMP-PIRK"]),
    }
    for p in POOLS:
        figs[f"A_{p.replace('-', '_')}"] = net[p]
    figs["A_sale_group_mean_pct"] = float(np.mean([net[p] for p in ("KUOP-SAVO", "JOEN-KARJ", "TAMP-PIRK")]))
    figs["A_legal_group_mean_pct"] = float(np.mean([net[p] for p in ("KOUV-KYMI", "VAAS-POHJ")]))
    figs["A_portfolio_mean_recovery_pct"] = float(np.mean([net[p] for p in POOLS]))
    figs["A_total_shortfall_pp"] = float(sum(max(0.0, HURDLE_LEGAL - net[p]) for p in POOLS))
    return net, figs


def falsification_score(world, s1_mode, s2_mode, s3_mode):
    """Indirect falsification metric (no checked sample / no observed loan/worker target!)."""
    # F1: Stratified mean bias (abs % of EAD) on heavily encumbered closed bundles (regime == 2)
    b = world["bundles"]
    _, pred_b, _ = fit_s1(world, s1_mode)
    hi_enc = b["b_enc_regime"] == 2
    f1 = 100.0 * abs(float(np.mean((pred_b[hi_enc] - b["b_obs_cash"][hi_enc]) / b["b_total_ead"][hi_enc])))

    # F2: Stratified mean bias (% of Savo EAD annualized) on heavy-ETUOIK employer batches (tier == 2)
    g = world["garn"]
    _, pq_hat, _ = fit_s2(world, s2_mode)
    q_obs = np.zeros((g["n_q"], g["n_emp"]))
    q_cnt = np.zeros(g["n_q"])
    for m in range(g["n_gmonths"]):
        q = min(g["n_q"] - 1, m // 3)
        q_obs[q] += g["batch_remit"][m]
        q_cnt[q] += 1
    q_obs /= q_cnt[:, None]
    hi_et = g["emp_et_tier"] == 2
    # Relative absolute bias on heavy-ETUOIK employer batches (%)
    f2 = 100.0 * abs(float(np.mean(pq_hat[:, hi_et] - q_obs[:, hi_et]) / np.mean(q_obs[:, hi_et])))

    # F3: Two-stage queue balance discrepancy on TAMP-PIRK 2026: predicted steady-state Stage-A->B throughput vs actual 2026 FEE_AUCTION_ORDER throughput
    _, mi = fit_s3(world, s3_mode)
    c = world["courts"]["TAMP-PIRK"]
    obs_a2b_2026 = float(np.mean(c["a2b"][-10:]))
    qa_2026 = float(np.mean(c["qa"][-10:]))
    # Under any 1-stage model (ma == mb == v_1stage), steady-state implies a2b = v_1stage * qtot_2026 (which equals bout ~24, missing actual a2b ~11!)
    if s3_mode in ("golden", "ewma_hl6", "ewma_hl4", "ewma_hl8", "recent_12m_ratio", "recent_6m_ratio", "recent_10m_2026"):
        pred_a2b = mi["TAMP-PIRK"]["mu_a"] * qa_2026
    elif s3_mode == "direct":
        pred_a2b = float(np.mean(c["arr"][-10:])) * 2.0
    elif s3_mode == "over_s3":
        pred_a2b = mi["TAMP-PIRK"]["mu_a"] * qa_2026 * 0.45
    else:
        pred_a2b = mi["TAMP-PIRK"]["mu_a"] * float(np.mean(c["qtot"][-10:]))
    f3 = 100.0 * abs(pred_a2b - obs_a2b_2026) / obs_a2b_2026
    return float(f1 + f2 + f3), (f1, f2, f3)


def build_spec(seed=SEED):
    world = simulate_world(seed)

    # True theoretical pool values (infinite sample at true world parameters)
    true_c1, true_c2, true_c3 = {}, {}, {}
    for p in POOLS:
        ap = world["active"][p]
        lp = waterfall_loan_payout(ap["ead"], ap["v_app"], ap["p_prior"], ap["cls"], TRUE_ALPHA, TRUE_UNSEC)
        true_c1[p] = 100.0 * float(np.sum(lp) / np.sum(ap["ead"]))
        m_eur = garn_worker_monthly(ap["wage"], ap["etuoik"], ap["ead"], ap["other_ord"], ap["sec"], TRUE_GAMMA)
        true_c2[p] = 100.0 * float(np.sum(m_eur) * ANNUITY_24M / 1000.0) / float(np.sum(ap["ead"]))
        true_c3[p] = pv_two_stage(world["courts"][p]["true_mu_a"], world["courts"][p]["true_mu_b"])
    truth_m, _ = assemble(true_c1, true_c2, true_c3)

    # Golden
    c1_g, _, _ = fit_s1(world, "golden")
    c2_g, _, _ = fit_s2(world, "golden")
    c3_g, _ = fit_s3(world, "golden")
    gold_m, gold_f = assemble(c1_g, c2_g, c3_g)

    # Admitted rebuild batteries (6 x 6 x 6 = 216 Cartesian combinations)
    s1_vars = ["nls_rel", "nls_unwt", "huber", "soft_l1", "recent_36m", "trimmed_5pct"]
    s2_vars = ["golden", "nls_eadwt", "huber", "soft_l1", "recent_2025_2026", "trimmed_5pct"]
    s3_vars = ["ewma_hl6", "ewma_hl4", "ewma_hl8", "recent_12m_ratio", "recent_6m_ratio", "recent_10m_2026"]

    s1_fam = {m: fit_s1(world, m)[0] for m in s1_vars}
    s2_fam = {m: fit_s2(world, m)[0] for m in s2_vars}
    s3_fam = {m: fit_s3(world, m)[0] for m in s3_vars}

    # Full 216-combo Cartesian family for every member and every graded figure
    fam_members = {p: [] for p in POOLS}
    fam_figs = {fid: [] for fid in gold_f}
    for m1 in s1_vars:
        for m2 in s2_vars:
            for m3 in s3_vars:
                mv, fv = assemble(s1_fam[m1], s2_fam[m2], s3_fam[m3])
                for p in POOLS:
                    fam_members[p].append(mv[p])
                for fid in gold_f:
                    fam_figs[fid].append(fv[fid])

    # Rival routes
    c1_dir, _, _ = fit_s1(world, "direct")
    c2_dir, _, _ = fit_s2(world, "direct")
    c3_dir, _ = fit_s3(world, "direct")

    c1_ref, _, _ = fit_s1(world, "reflex")
    c2_ref, _, _ = fit_s2(world, "reflex")
    c3_ref, _ = fit_s3(world, "reflex")

    c1_rig, _, _ = fit_s1(world, "rigorous_linear_equity")
    c2_rig, _, _ = fit_s2(world, "rigorous_no_etuoik_firstcut")
    c3_rig, _ = fit_s3(world, "rigorous_recent_1stage")

    c1_ofs, _, _ = fit_s1(world, "ofs_single_alpha_no_prior")
    c2_ofs, _, _ = fit_s2(world, "ofs_prorata_etuoik")
    c3_ofs, _ = fit_s3(world, "ofs_recent_12m_1stage")

    c1_cut, _, _ = fit_s1(world, "cutoff_clean_bundles_only")
    c2_cut, _, _ = fit_s2(world, "cutoff_zero_etuoik_employers")
    c3_cut, _ = fit_s3(world, "cutoff_min_stage_1stage")

    c1_ov, _, _ = fit_s1(world, "over_s1")
    c2_ov, _, _ = fit_s2(world, "over_s2")
    c3_ov, _ = fit_s3(world, "over_s3")

    dir_m, dir_f = assemble(c1_dir, c2_dir, c3_dir)
    rig_m, rig_f = assemble(c1_rig, c2_rig, c3_rig)
    ref_m, ref_f = assemble(c1_ref, c2_ref, c3_ref)
    cut_m, cut_f = assemble(c1_cut, c2_cut, c3_cut)
    gen_m, gen_f = assemble(c1_ov, c2_ov, c3_ov)  # generous over-correction at full stress
    hdg_m, hdg_f = assemble(
        {p: 0.35 * c1_g[p] + 0.65 * c1_ref[p] for p in POOLS},
        {p: 0.35 * c2_g[p] + 0.65 * c2_ref[p] for p in POOLS},
        {p: 0.35 * c3_g[p] + 0.65 * c3_ref[p] for p in POOLS},
    )

    # Lattice (all 7 non-empty subsets of stumps lost -> replaced by strongest standard/reflex rival!)
    # Note: we use the STRONGEST standard rival on each stump in the lattice so even a model that executes
    # linear equity OLS (S1), competing-creditor linear OLS (S2), or recent 2026 1-stage EWMA (S3) STILL fails!
    lattice_m, lattice_f = {}, {}
    for key, l1, l2, l3 in [
        ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]:
        mv, fv = assemble(c1_rig if l1 else c1_g, c2_rig if l2 else c2_g, c3_rig if l3 else c3_g)
        lattice_m[key] = mv
        lattice_f[key] = fv

    # Over-correction sides (each stump alone pushed too far)
    ov1_m, _ = assemble(c1_ov, c2_g, c3_g)
    ov2_m, _ = assemble(c1_g, c2_ov, c3_g)
    ov3_m, _ = assemble(c1_g, c2_g, c3_ov)

    # One-fact shortcuts (each stump alone replaced by its obvious one-step fix)
    ofs1_m, ofs1_f = assemble(c1_ofs, c2_g, c3_g)
    ofs2_m, ofs2_f = assemble(c1_g, c2_ofs, c3_g)
    ofs3_m, ofs3_f = assemble(c1_g, c2_g, c3_ofs)

    # Indirect falsification checks (no target observed!)
    fal_g, fal_g_parts = falsification_score(world, "golden", "golden", "golden")
    fal_rig, _ = falsification_score(world, "rigorous_linear_equity", "rigorous_no_etuoik_firstcut", "rigorous_recent_1stage")
    fal_ref, _ = falsification_score(world, "reflex", "reflex", "reflex")
    fal_dir, _ = falsification_score(world, "direct", "direct", "direct")
    fal_ofs, _ = falsification_score(world, "ofs_single_alpha_no_prior", "ofs_prorata_etuoik", "ofs_recent_12m_1stage")
    fal_cut, _ = falsification_score(world, "cutoff_clean_bundles_only", "cutoff_zero_etuoik_employers", "cutoff_min_stage_1stage")
    fal_ov, _ = falsification_score(world, "over_s1", "over_s2", "over_s3")

    members_spec = {}
    for p in POOLS:
        members_spec[p] = {
            "lines": [HURDLE_SALE, HURDLE_LEGAL],
            "truth": truth_m[p],
            "golden": gold_m[p],
            "family": fam_members[p],
            "routes": {"direct": dir_m[p], "rigorous": rig_m[p], "reflex": ref_m[p]},
        }

    def _fig_spec(fid, block, member=None, ecf=False):
        if member is not None:
            return {"id": fid, "block": block, "member": member, "ecf": ecf}
        return {
            "id": fid, "block": block, "ecf": ecf,
            "golden": gold_f[fid],
            "family": fam_figs[fid],
            "lattice": {k: lattice_f[k][fid] for k in lattice_f},
            "routes": {
                "direct": dir_f[fid], "rigorous": rig_f[fid], "reflex": ref_f[fid],
                "generous": gen_f[fid], "hedge": hdg_f[fid], "cutoff": cut_f[fid],
            },
        }

    figures_spec = [
        _fig_spec("C1_kuop_coll_realization_pct", "component", ecf=False),
        _fig_spec("C2_joen_garn_pv_pct", "component", ecf=False),
        _fig_spec("C3_tamp_court_pv_pct", "component", ecf=False),
    ] + [
        _fig_spec(f"A_{p.replace('-', '_')}", "ask", member=p, ecf=False) for p in POOLS
    ] + [
        _fig_spec("A_portfolio_mean_recovery_pct", "ask", ecf=True),
        _fig_spec("A_total_shortfall_pp", "ask", ecf=True),
    ]

    spec = {
        "name": "ag_task12 v2",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "KUOP-SAVO",
                "said_out_loud": "Loan liquidation payouts are pooled inside multi-loan settlement bundles and each parcel's auction proceeds pay prior-registered land-registry bearer deeds before Savo-Karjala collects anything.",
                "steps_left": 5,
                "precedents": ["L02", "L09", "L58"],
                "sides": {"over": ov1_m},
                "one_fact_shortcut": {"members": ofs1_m, "component": ofs1_f["C1_kuop_coll_realization_pct"]},
            },
            "S2": {
                "axis": "who",
                "opens": "JOEN-KARJ",
                "said_out_loud": "Employer payroll-garnishment batches pool multiple workers whose monthly garnishable surplus pays super-priority ETUOIK claims first before ordinary creditors split the residual pro rata.",
                "steps_left": 5,
                "precedents": ["N03", "L21", "L57"],
                "sides": {"over": ov2_m},
                "one_fact_shortcut": {"members": ofs2_m, "component": ofs2_f["C2_joen_garn_pv_pct"]},
            },
            "S3": {
                "axis": "when",
                "opens": "TAMP-PIRK",
                "said_out_loud": "Judicial collateral enforcement runs as a two-stage queue whose hidden Stage-A to Stage-B flow is visible only through statutory auction-order fees while Stage B still drains old inventory.",
                "steps_left": 5,
                "precedents": ["L34", "L39", "L48"],
                "sides": {"over": ov3_m},
                "one_fact_shortcut": {"members": ofs3_m, "component": ofs3_f["C3_tamp_court_pv_pct"]},
            },
        },
        "lattice": lattice_m,
        "falsification": {
            "check": "Composite indirect residual across high-encumbrance closed bundles (F1), heavy-ETUOIK employer batches (F2), and Stage-A->B statutory fee throughput on TAMP-PIRK (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_g,
            "rivals": {
                "rigorous": fal_rig,
                "reflex": fal_ref,
                "direct": fal_dir,
                "ofs": fal_ofs,
                "cutoff": fal_cut,
                "generous": fal_ov,
            },
        },
        "run_routes": {
            "generous": gen_m,
            "calibrated": {"none": "Zero loan-level sale prices, zero worker-level garnishments, and zero individual court case durations ship in the pack."},
            "hedge": hdg_m,
            "cutoff": cut_m,
        },
        "figures": figures_spec,
    }
    return spec, world, {
        "c1_g": c1_g, "c2_g": c2_g, "c3_g": c3_g, "gold_m": gold_m, "truth_m": truth_m,
        "rig_m": rig_m, "ref_m": ref_m, "fal_g_parts": fal_g_parts,
    }


if __name__ == "__main__":
    spec, world, diag = build_spec(SEED)
    print("Truth :", {p: round(diag["truth_m"][p], 2) for p in POOLS})
    print("Golden:", {p: round(diag["gold_m"][p], 2) for p in POOLS})
    print("Rig   :", {p: round(diag["rig_m"][p], 2) for p in POOLS})
    print("Reflex:", {p: round(diag["ref_m"][p], 2) for p in POOLS})
    print("C1_g  :", {p: round(diag["c1_g"][p], 2) for p in POOLS})
    print("C2_g  :", {p: round(diag["c2_g"][p], 2) for p in POOLS})
    print("C3_g  :", {p: round(diag["c3_g"][p], 3) for p in POOLS})
    print("Falsification golden parts (F1, F2, F3):", [round(x, 2) for x in diag["fal_g_parts"]])
    rc = corelib.run(spec)
    sys.exit(rc)
