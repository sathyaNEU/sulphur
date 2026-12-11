#!/usr/bin/env python3
"""ag_task1 (v2) core: Nordhavn Systematic Capital A/S (Copenhagen, Denmark, EUR)
2027 Quantitative Equity Sleeve Live-Deployment Review (EUR 250M per sleeve,
inclusive 4.50% annualized net expected active return hurdle).

Three strictly independent ALL-HARD analytical steps on distinct axes and
disjoint operational archives (Level 5: 25/25/25 + 15 REC + 10 IF = 100):
  Step 1 (who, scored_on_selection_data):
      Selection-adjusted 2027 annualized gross active return (%) per sleeve from
      multi-trial 2017-2026 backtest panels (correlated-trial Empirical Bayes,
      REML, PCA-factor EB, CPCV re-selection, correlated block bootstrap,
      effective-N DSR, and parametric MVN MC vs naive champion return and
      raw-M independent-trial penalties).
  Step 2 (what, marginal_not_average):
      Causal 2027 EUR 250M execution and market-impact drag (%) per sleeve from
      parent execution orders and external LP capital flows (LP-flow-instrumented
      concave square-root impact / Control Function / GMM / Binned-Flow Wald
      integrated notional-weighted over scaled 2027 clips vs endogenous OLS/NLS
      and linear-in-POV IV).
  Step 3 (against, response_at_crossing_point):
      Post-footprint 2027 short-borrow and mandatory recall buy-in cost (%) per
      sleeve from prime-broker invoices, recall notices, lendable supply, and
      2027 target short baskets (post-deployment utilization crossing the ~78%
      specialness cliff plus recall buy-in survivorship censoring vs historical
      carry, invoice-only nonlinear fits, linear utilization models, and early
      specialness over-penalties).

Ends on sys.exit(corelib.run(spec)).
"""
import itertools
import math
import os
import sys
import warnings

import numpy as np
from scipy import optimize, special

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 2711
TARGET_AUM_EUR_M = 250.0
HURDLE_NET_PCT = 4.50

SLEEVES = [
    "OREN-VAL",   # APPROVE (~7.4%) - S1 Layer 1B trap (M=120, rho=0.93; raw-M penalty kills it)
    "KATT-VOL",   # APPROVE (~6.6%) - S2 Layer 2B trap (7.8x scale-up; linear-IV kills it)
    "JYLL-QUAL",  # APPROVE (~6.2%) - S3 contrast (post-footprint util ~72%, below 78% cliff; early-cliff over kills it)
    "NORD-MOM",   # HOLD    (~2.1%) - S1 Layer 1A trap (M=200, rho=0.08; naive champion ~10% approves it)
    "SKAG-REV",   # HOLD    (~2.0%) - S2 Layer 2A trap (endogenous throttling; OLS/NLS approves it)
    "BALT-CAR",   # HOLD    (~2.1%) - S3 Layers 3A+3B trap (crosses 78% cliff + recall censoring; hist & invoice-only approve it)
]

SLEEVE_META = {
    "OREN-VAL": {
        "name": "Oresund Value Equity",
        "legacy_code": "NSC-S1",
        # Step 1: 120 highly correlated value configurations (rho=0.93), strong true alpha
        "s1_M": 120, "s1_rho": 0.93, "s1_sigma": 8.8, "s1_tau": 0.85, "s1_mu0": 8.55,
        # Step 2: low turnover, liquid large-cap clips (small POV ~0.015)
        "pilot_aum_eur_m": 85.0, "turnover_2027": 3.8, "s2_n_orders": 5400,
        "s2_adv_med": 14.0, "s2_vol_med": 135.0, "s2_spread_med": 2.4, "s2_clip_cv": 0.55,
        # Step 3: liquid large-cap short basket staying well below specialness cliff
        "s3_u_ex_mean": 0.43, "s3_u_ex_sd": 0.05, "s3_foot_add": 0.05, "s3_pilot_add": 0.015,
    },
    "KATT-VOL": {
        "name": "Kattegat Volatility Dispersion",
        "legacy_code": "NSC-S2",
        # Step 1: moderate search grid, strong true alpha (~10.9%)
        "s1_M": 36, "s1_rho": 0.82, "s1_sigma": 6.8, "s1_tau": 0.65, "s1_mu0": 9.95,
        # Step 2: blocky high-POV_2027 (~0.32) volatility trades -> concave sqrt ~3.4%, linear-IV explodes to ~11%!
        "pilot_aum_eur_m": 25.0, "turnover_2027": 3.8, "s2_n_orders": 3600,
        "s2_adv_med": 2.8, "s2_vol_med": 195.0, "s2_spread_med": 2.8, "s2_clip_cv": 0.55,
        # Step 3: stays well below cliff
        "s3_u_ex_mean": 0.47, "s3_u_ex_sd": 0.05, "s3_foot_add": 0.06, "s3_pilot_add": 0.012,
    },
    "JYLL-QUAL": {
        "name": "Jutland Quality Compounders",
        "legacy_code": "NSC-S3",
        # Step 1: small search grid, clean alpha (~8.5%)
        "s1_M": 20, "s1_rho": 0.82, "s1_sigma": 6.2, "s1_tau": 0.55, "s1_mu0": 8.05,
        # Step 2: very low turnover, liquid names
        "pilot_aum_eur_m": 90.0, "turnover_2027": 3.0, "s2_n_orders": 4800,
        "s2_adv_med": 16.0, "s2_vol_med": 125.0, "s2_spread_med": 2.2, "s2_clip_cv": 0.50,
        # Step 3: post-footprint util ~72% (strictly below 78% cliff!), true cost ~1.27%,
        # whereas an over-aggressive early-kink curve wrongly kills JYLL-QUAL!
        "s3_u_ex_mean": 0.66, "s3_u_ex_sd": 0.025, "s3_foot_add": 0.06, "s3_pilot_add": 0.02,
    },
    "NORD-MOM": {
        "name": "Nordic Cross-Sectional Momentum",
        "legacy_code": "NSC-S4",
        # Step 1: 200 low-correlation momentum variants (rho=0.08), small true dispersion -> huge Winner's Curse!
        "s1_M": 200, "s1_rho": 0.08, "s1_sigma": 7.8, "s1_tau": 0.35, "s1_mu0": 4.10,
        # Step 2: modest turnover & liquid stocks
        "pilot_aum_eur_m": 80.0, "turnover_2027": 4.0, "s2_n_orders": 5400,
        "s2_adv_med": 13.0, "s2_vol_med": 140.0, "s2_spread_med": 2.5, "s2_clip_cv": 0.55,
        # Step 3: moderate util below cliff
        "s3_u_ex_mean": 0.48, "s3_u_ex_sd": 0.05, "s3_foot_add": 0.05, "s3_pilot_add": 0.015,
    },
    "SKAG-REV": {
        "name": "Skagerrak Short-Term Reversal",
        "legacy_code": "NSC-S5",
        # Step 1: genuine alpha ~9.8%, moderate trial grid
        "s1_M": 48, "s1_rho": 0.82, "s1_sigma": 7.0, "s1_tau": 0.60, "s1_mu0": 8.95,
        # Step 2: high turnover (15.5x) at moderate POV_2027 (~0.08) -> true causal drag ~6.8%, OLS/NLS ~1.9%!
        "pilot_aum_eur_m": 70.0, "turnover_2027": 15.5, "s2_n_orders": 9000,
        "s2_adv_med": 15.0, "s2_vol_med": 215.0, "s2_spread_med": 3.4, "s2_clip_cv": 0.60,
        # Step 3: liquid-enough shorts below cliff
        "s3_u_ex_mean": 0.45, "s3_u_ex_sd": 0.05, "s3_foot_add": 0.06, "s3_pilot_add": 0.012,
    },
    "BALT-CAR": {
        "name": "Baltic Dividend & Carry Neutral",
        "legacy_code": "NSC-S6",
        # Step 1: genuine alpha ~9.2%, moderate trial grid
        "s1_M": 42, "s1_rho": 0.82, "s1_sigma": 6.6, "s1_tau": 0.60, "s1_mu0": 8.50,
        # Step 2: low turnover, liquid execution
        "pilot_aum_eur_m": 85.0, "turnover_2027": 3.6, "s2_n_orders": 5400,
        "s2_adv_med": 14.0, "s2_vol_med": 130.0, "s2_spread_med": 2.4, "s2_clip_cv": 0.55,
        # Step 3: crowded mid-cap shorts! Pilot util ~70% (below 78% cliff -> low 2026 cost ~1.3%),
        # 2027 footprint adds +20% -> util ~89% (deep inside specialness + recall zone -> ~6.25% total cost!)
        "s3_u_ex_mean": 0.685, "s3_u_ex_sd": 0.025, "s3_foot_add": 0.200, "s3_pilot_add": 0.020,
    },
}

# Structural microstructure impact parameters (Step 2)
S2_C0 = 0.85          # half-spread pass-through
S2_Y = 0.52           # true structural impact coefficient
S2_DELTA = 0.52       # concave square-root exponent
S2_SIGMA_U = 0.105    # unobserved toxicity scale relative to daily vol
S2_THROTTLE = 0.44    # smart-router throttling elasticity (attenuates OLS to plausible positive ~0.18, never suspiciously negative!)
S2_PI_FLOW = 33.0     # first-stage log-POV sensitivity to external LP fractional flow
S2_NOISE_BPS = 4.5    # idiosyncratic execution arrival noise

# Structural stock-loan & recall parameters (Step 3)
S3_KINK = 0.78        # specialness boundary
S3_INV_BASE = 0.70    # base GC fee (% ann)
S3_INV_LIN = 0.65     # mild GC utilization slope
S3_INV_CLIFF = 38.0   # ongoing invoiced fee cliff coefficient above kink
S3_INV_POW = 1.55     # ongoing invoiced fee cliff exponent
S3_REC_A0 = -5.50     # recall logit intercept
S3_REC_A1 = 2.20      # recall logit GC slope
S3_REC_A2 = 24.5      # recall logit cliff slope above kink
S3_BUY_BASE = 0.45    # base forced buy-in cost (% of recalled notional)
S3_BUY_SLOPE = 4.60   # forced buy-in escalation above 0.75 util


def stats_norm_ppf(p):
    return float(special.ndtri(np.clip(p, 1e-12, 1.0 - 1e-12)))


# =============================================================================
# STEP 1: CORRELATED MULTI-TRIAL RESEARCH BACKTEST PANEL (2017-2026, T=120)
# =============================================================================
def sim_step1(seed=SEED):
    rng = np.random.default_rng(seed + 101)
    T = 120  # Jan 2017 - Dec 2026 (10 years)
    panel = {}
    truth = {}
    for sl in SLEEVES:
        m = SLEEVE_META[sl]
        M = m["s1_M"]
        rho = m["s1_rho"]
        sig_m = m["s1_sigma"] / math.sqrt(12.0)
        mu_true = rng.normal(m["s1_mu0"], m["s1_tau"], size=M)
        f_common = rng.normal(0.0, 1.0, size=(T, 1))
        f_common = f_common - f_common.mean()
        eps_id = rng.normal(0.0, 1.0, size=(T, M))
        r_monthly = (mu_true[None, :] / 12.0) + sig_m * (math.sqrt(rho) * f_common + math.sqrt(1.0 - rho) * eps_id)
        ann_means = 12.0 * r_monthly.mean(axis=0)
        champ_idx = int(np.argmax(ann_means))
        panel[sl] = {
            "r_monthly": r_monthly,
            "ann_means": ann_means,
            "champ_idx": champ_idx,
            "mu_true": mu_true,
        }
        truth[sl] = float(mu_true[champ_idx])
    return panel, truth


def _s1_eb_within(r_monthly, trim_q=0.0, n_pcs=0, ledoit=False, huber_mean=False, js_pos=False):
    R = r_monthly.copy()
    if trim_q > 0.0:
        lo, hi = np.quantile(R, [trim_q, 1.0 - trim_q], axis=0)
        R = np.clip(R, lo, hi)
    T, M = R.shape
    ann = 12.0 * R.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(np.median(ann)) if huber_mean else float(ann.mean())
    D = R - R.mean(axis=0, keepdims=True)
    if n_pcs == 0:
        res = D - D.mean(axis=1, keepdims=True)
        v_m_id = float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    else:
        U, S, Vt = np.linalg.svd(D, full_matrices=False)
        k = min(n_pcs, M - 2, T - 2)
        res = D - (U[:, :k] * S[:k]) @ Vt[:k, :]
        v_m_id = float(np.sum(res ** 2) / ((T - 1) * max(1, M - k)))
    if ledoit:
        S_cov = np.cov(D, rowvar=False)
        diag_mean = float(np.mean(np.diag(S_cov)))
        off_mask = ~np.eye(M, dtype=bool)
        off_mean = float(np.mean(S_cov[off_mask]))
        v_m_id = 0.85 * v_m_id + 0.15 * max(1e-6, diag_mean - off_mean)
    v_id_ann = (144.0 / T) * v_m_id
    if js_pos:
        # Classic Efron-Morris / James-Stein positive-part shrinkage factor 1 - (M-3)*v / sum((x-xbar)^2)
        ss = float(np.sum((ann - mu_bar) ** 2))
        B = max(0.0, 1.0 - ((M - 3) * v_id_ann) / max(1e-12, ss))
    else:
        s2_cross = float(np.var(ann, ddof=1))
        tau2_hat = max(0.0, s2_cross - v_id_ann)
        B = tau2_hat / (tau2_hat + v_id_ann) if (tau2_hat + v_id_ann) > 0 else 0.0
    return float(mu_bar + B * (ann[champ] - mu_bar))


def _s1_eb_reml(r_monthly):
    T, M = r_monthly.shape
    ann = 12.0 * r_monthly.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(ann.mean())
    D = r_monthly - r_monthly.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_i = (144.0 / T) * np.sum(res ** 2, axis=0) / ((T - 1) * (M - 1) / M)
    def neg_ll(log_tau2):
        tau2 = math.exp(log_tau2)
        tot = tau2 + v_i
        return 0.5 * float(np.sum(np.log(tot) + ((ann - mu_bar) ** 2) / tot))
    r_opt = optimize.minimize_scalar(neg_ll, bounds=(-12.0, 4.0), method="bounded")
    tau2_hat = math.exp(float(r_opt.x))
    B_c = tau2_hat / (tau2_hat + float(v_i[champ]))
    return float(mu_bar + B_c * (ann[champ] - mu_bar))


def _s1_eb_mle_pooled(r_monthly):
    """Profile MLE for pooled-variance Normal-Normal hierarchical EB."""
    T, M = r_monthly.shape
    ann = 12.0 * r_monthly.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(ann.mean())
    D = r_monthly - r_monthly.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    s2_mle = float(np.mean((ann - mu_bar) ** 2))
    tau2_hat = max(0.0, s2_mle - v_id)
    B = tau2_hat / (tau2_hat + v_id) if (tau2_hat + v_id) > 0 else 0.0
    return float(mu_bar + B * (ann[champ] - mu_bar))


def _s1_cpcv(r_monthly, n_blocks=10, n_test=5):
    T, M = r_monthly.shape
    blen = T // n_blocks
    block_means = np.array([12.0 * r_monthly[b * blen:(b + 1) * blen].mean(axis=0) for b in range(n_blocks)])
    oos = []
    for te_idx in itertools.combinations(range(n_blocks), n_test):
        te_idx = list(te_idx)
        tr_idx = [b for b in range(n_blocks) if b not in te_idx]
        m_star = int(np.argmax(block_means[tr_idx].mean(axis=0)))
        oos.append(float(block_means[te_idx, m_star].mean()))
    return float(np.mean(oos))


def _s1_corr_bootstrap(r_monthly, block_len=3, n_boot=300, seed=17):
    rng = np.random.default_rng(seed)
    T, M = r_monthly.shape
    ann = 12.0 * r_monthly.mean(axis=0)
    champ = int(np.argmax(ann))
    mu_bar = float(ann.mean())
    D = r_monthly - r_monthly.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    tau2 = max(0.0, float(np.var(ann, ddof=1)) - v_id)
    B_shrink = tau2 / (tau2 + v_id) if (tau2 + v_id) > 0 else 0.0
    mu_center = mu_bar + math.sqrt(B_shrink) * (ann - mu_bar)
    biases = np.empty(n_boot)
    n_blks = math.ceil(T / block_len)
    for b in range(n_boot):
        if block_len == 1:
            idx = rng.integers(0, T, size=T)
        else:
            starts = rng.integers(0, T, size=n_blks)
            idx = np.concatenate([(s + np.arange(block_len)) % T for s in starts])[:T]
        noise_b = 12.0 * D[idx].mean(axis=0)
        sim_means = mu_center + noise_b
        mb = int(np.argmax(sim_means))
        biases[b] = sim_means[mb] - mu_center[mb]
    return float(ann[champ] - np.mean(biases))


def _s1_param_mc(r_monthly, n_mc=600, seed=29):
    rng = np.random.default_rng(seed)
    T, M = r_monthly.shape
    ann = 12.0 * r_monthly.mean(axis=0)
    champ = int(np.argmax(ann))
    D = r_monthly - r_monthly.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    tau2 = max(0.0, float(np.var(ann, ddof=1)) - v_id)
    mu_true_mc = rng.normal(0.0, math.sqrt(tau2), size=(n_mc, M))
    err_mc = rng.normal(0.0, math.sqrt(v_id), size=(n_mc, M))
    obs_mc = mu_true_mc + err_mc
    m_star = np.argmax(obs_mc, axis=1)
    bias = float(np.mean(obs_mc[np.arange(n_mc), m_star] - mu_true_mc[np.arange(n_mc), m_star]))
    return float(ann[champ] - bias)


def _s1_corr_dsr_effn(r_monthly):
    T, M = r_monthly.shape
    ann = 12.0 * r_monthly.mean(axis=0)
    champ = int(np.argmax(ann))
    D = r_monthly - r_monthly.mean(axis=0, keepdims=True)
    res = D - D.mean(axis=1, keepdims=True)
    v_id = (144.0 / T) * float(np.sum(res ** 2) / ((T - 1) * (M - 1)))
    tau2 = max(0.0, float(np.var(ann, ddof=1)) - v_id)
    e_max = (1.0 - 0.57721566) * stats_norm_ppf(1.0 - 1.0 / M) + 0.57721566 * stats_norm_ppf(1.0 - 1.0 / (M * math.e))
    bias = (v_id / math.sqrt(tau2 + v_id)) * e_max
    return float(ann[champ] - bias)


def _s1_naive_indep_dsr(r_monthly, mult=1.0):
    T, M = r_monthly.shape
    ann = 12.0 * r_monthly.mean(axis=0)
    champ = int(np.argmax(ann))
    se_total = float(np.std(r_monthly[:, champ], ddof=1)) * 12.0 / math.sqrt(T)
    e_max = (1.0 - 0.57721566) * stats_norm_ppf(1.0 - 1.0 / M) + 0.57721566 * stats_norm_ppf(1.0 - 1.0 / (M * math.e))
    return float(ann[champ] - mult * e_max * se_total)


def run_step1(panel):
    golden = {}
    variants = {
        "eb_within": {}, "eb_js_pos": {}, "eb_mle": {}, "eb_ledoit": {},
        "eb_reml": {}, "eb_pca1": {}, "eb_pca2": {}, "eb_trim1": {}, "eb_huber": {},
        "corr_dsr": {}, "cv_cpcv10_5": {}, "cv_cpcv10_4": {},
        "boot_mbb3": {}, "boot_mbb6": {}, "boot_iid": {}, "param_mc": {},
    }
    direct, rigorous, ofs, cutoff, over = {}, {}, {}, {}, {}

    for sl in SLEEVES:
        R = panel[sl]["r_monthly"]
        ann = panel[sl]["ann_means"]
        cidx = panel[sl]["champ_idx"]

        g = _s1_eb_within(R)
        golden[sl] = g
        variants["eb_within"][sl] = g
        variants["eb_js_pos"][sl] = _s1_eb_within(R, js_pos=True)
        variants["eb_mle"][sl] = _s1_eb_mle_pooled(R)
        variants["eb_ledoit"][sl] = _s1_eb_within(R, ledoit=True)
        variants["eb_reml"][sl] = _s1_eb_reml(R)
        variants["eb_pca1"][sl] = _s1_eb_within(R, n_pcs=1)
        variants["eb_pca2"][sl] = _s1_eb_within(R, n_pcs=2)
        variants["eb_trim1"][sl] = _s1_eb_within(R, trim_q=0.01)
        variants["eb_huber"][sl] = _s1_eb_within(R, huber_mean=True)
        variants["corr_dsr"][sl] = _s1_corr_dsr_effn(R)
        variants["cv_cpcv10_5"][sl] = _s1_cpcv(R, n_blocks=10, n_test=5)
        variants["cv_cpcv10_4"][sl] = _s1_cpcv(R, n_blocks=10, n_test=4)
        variants["boot_mbb3"][sl] = _s1_corr_bootstrap(R, block_len=3, n_boot=300, seed=17 + len(sl))
        variants["boot_mbb6"][sl] = _s1_corr_bootstrap(R, block_len=6, n_boot=300, seed=23 + len(sl))
        variants["boot_iid"][sl] = _s1_corr_bootstrap(R, block_len=1, n_boot=300, seed=31 + len(sl))
        variants["param_mc"][sl] = _s1_param_mc(R, n_mc=600, seed=47 + len(sl))

        direct[sl] = float(ann[cidx])
        rc = R[:, cidx]
        lo, hi = np.quantile(rc, [0.02, 0.98])
        rigorous[sl] = float(12.0 * np.mean(np.clip(rc, lo, hi)))
        ofs[sl] = _s1_naive_indep_dsr(R, mult=0.80)
        over[sl] = _s1_naive_indep_dsr(R, mult=1.00)
        top5 = np.argsort(ann)[-5:]
        cutoff[sl] = float(np.mean(ann[top5]))

    # Native-unit falsification F1: 5-block OOS selected-champion EXCESS over sleeve mean (factor-free!)
    # Predicted (pred_champ - train_sleeve_mean) vs realized OOS (test_champ - test_sleeve_mean), MAE across sleeves
    f1_err = {"golden": [], "direct": [], "rigorous": [], "ofs": [], "over": [], "cutoff": []}
    for sl in SLEEVES:
        R = panel[sl]["r_monthly"]
        real_ex, g_ex, d_ex, r_ex, o_ex, ov_ex, c_ex = [], [], [], [], [], [], []
        for b in range(5):
            te = slice(b * 24, (b + 1) * 24)
            tr_mask = np.ones(120, dtype=bool)
            tr_mask[te] = False
            R_tr, R_te = R[tr_mask], R[te]
            m_tr = int(np.argmax(R_tr.mean(axis=0)))
            tr_bar = 12.0 * float(R_tr.mean())
            te_bar = 12.0 * float(R_te.mean())
            real_ex.append(12.0 * float(R_te[:, m_tr].mean()) - te_bar)
            g_ex.append(_s1_eb_within(R_tr) - tr_bar)
            d_ex.append(12.0 * float(R_tr[:, m_tr].mean()) - tr_bar)
            rc = R_tr[:, m_tr]
            lo, hi = np.quantile(rc, [0.02, 0.98])
            r_ex.append(12.0 * float(np.mean(np.clip(rc, lo, hi))) - tr_bar)
            o_ex.append(_s1_naive_indep_dsr(R_tr, mult=0.80) - tr_bar)
            ov_ex.append(_s1_naive_indep_dsr(R_tr, mult=1.00) - tr_bar)
            ann_tr = 12.0 * R_tr.mean(axis=0)
            c_ex.append(float(np.mean(ann_tr[np.argsort(ann_tr)[-5:]])) - tr_bar)
        rm = float(np.mean(real_ex))
        f1_err["golden"].append(abs(float(np.mean(g_ex)) - rm))
        f1_err["direct"].append(abs(float(np.mean(d_ex)) - rm))
        f1_err["rigorous"].append(abs(float(np.mean(r_ex)) - rm))
        f1_err["ofs"].append(abs(float(np.mean(o_ex)) - rm))
        f1_err["over"].append(abs(float(np.mean(ov_ex)) - rm))
        f1_err["cutoff"].append(abs(float(np.mean(c_ex)) - rm))
    f1 = {k: float(np.mean(v)) for k, v in f1_err.items()}

    return {
        "golden": golden, "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "cutoff": cutoff, "over": over,
        "f1": f1,
    }


# =============================================================================
# STEP 2: ENDOGENOUS THROTTLING & LP-FLOW-INSTRUMENTED CONCAVE MARKET IMPACT
# =============================================================================
def sim_step2(seed=SEED):
    rng = np.random.default_rng(seed + 202)
    n_days = 756  # 2024-2026 (3 x 252 trading days)
    day_year = np.repeat([2024, 2025, 2026], 252)

    nav = 1200.0 + np.cumsum(rng.normal(0.15, 2.0, size=n_days))
    # Wide exogenous LP flow distribution pushing POV across 2 full orders of magnitude!
    reg = rng.choice([0, 1, 2], size=n_days, p=[0.60, 0.25, 0.15])
    abs_flow_pct = np.where(
        reg == 0, rng.uniform(0.0005, 0.006, size=n_days),
        np.where(reg == 1, rng.uniform(0.005, 0.028, size=n_days), rng.uniform(0.025, 0.075, size=n_days))
    )
    flow_sign = rng.choice([-1.0, 1.0], size=n_days)
    net_flow_m = flow_sign * abs_flow_pct * nav
    sub_m = np.maximum(0.0, net_flow_m) + rng.uniform(0.5, 2.5, size=n_days)
    red_m = np.maximum(0.0, -net_flow_m) + rng.uniform(0.5, 2.5, size=n_days)
    net_flow_m = sub_m - red_m
    abs_flow_pct = np.abs(net_flow_m) / nav

    sl_list, day_list, yr_list, q_list, adv_list, vol_list, spr_list, pov_list, is_list, fl_list, sub_list, red_list = (
        [], [], [], [], [], [], [], [], [], [], [], []
    )
    truth = {}
    for si, sl in enumerate(SLEEVES):
        m = SLEEVE_META[sl]
        n_ord = m["s2_n_orders"]
        days = rng.integers(0, n_days, size=n_ord)
        yrs = day_year[days]
        fl = abs_flow_pct[days]
        sub_p = sub_m[days] / nav[days]
        red_p = red_m[days] / nav[days]

        adv = m["s2_adv_med"] * np.exp(rng.normal(0.0, 0.35, size=n_ord))
        vol = m["s2_vol_med"] * np.exp(rng.normal(0.0, 0.20, size=n_ord))
        spr = m["s2_spread_med"] * (vol / m["s2_vol_med"]) ** 0.55 * np.exp(rng.normal(0.0, 0.15, size=n_ord))

        u_norm = rng.normal(0.0, 1.0, size=n_ord)
        U_bps = S2_SIGMA_U * vol * u_norm

        cv = m["s2_clip_cv"]
        sig_ln = math.sqrt(math.log(1.0 + cv * cv))
        eta_q = rng.normal(0.0, sig_ln, size=n_ord)
        log_q_unscaled = S2_PI_FLOW * fl - S2_THROTTLE * u_norm + eta_q
        q_unscaled = np.exp(log_q_unscaled)
        target_3yr_notional = 3.0 * m["pilot_aum_eur_m"] * m["turnover_2027"]
        q_eur_m = q_unscaled * (target_3yr_notional / float(np.sum(q_unscaled)))
        pov = q_eur_m / adv

        is_bps = (
            S2_C0 * spr
            + S2_Y * vol * (pov ** S2_DELTA)
            + U_bps
            + rng.normal(0.0, S2_NOISE_BPS, size=n_ord)
        )

        scale_2027 = TARGET_AUM_EUR_M / m["pilot_aum_eur_m"]
        q_2027 = q_eur_m * scale_2027
        pov_2027 = q_2027 / adv
        true_is_2027_bps = S2_C0 * spr + S2_Y * vol * (pov_2027 ** S2_DELTA)
        wmean_is_bps = float(np.sum(q_2027 * true_is_2027_bps) / np.sum(q_2027))
        truth[sl] = float(m["turnover_2027"] * wmean_is_bps / 100.0)

        sl_list.append(np.full(n_ord, si, dtype=int))
        day_list.append(days)
        yr_list.append(yrs)
        q_list.append(q_eur_m)
        adv_list.append(adv)
        vol_list.append(vol)
        spr_list.append(spr)
        pov_list.append(pov)
        is_list.append(is_bps)
        fl_list.append(fl)
        sub_list.append(sub_p)
        red_list.append(red_p)

    data = {
        "sleeve": np.concatenate(sl_list),
        "day": np.concatenate(day_list),
        "year": np.concatenate(yr_list),
        "q_m": np.concatenate(q_list),
        "adv_m": np.concatenate(adv_list),
        "vol": np.concatenate(vol_list),
        "spr": np.concatenate(spr_list),
        "pov": np.concatenate(pov_list),
        "is_bps": np.concatenate(is_list),
        "flow_pct": np.concatenate(fl_list),
        "sub_pct": np.concatenate(sub_list),
        "red_pct": np.concatenate(red_list),
    }
    return data, truth


def _s2_project_2027(data, c0, Y, delta, yr_filter=None, eq_weight=False):
    out = {}
    for si, sl in enumerate(SLEEVES):
        m = SLEEVE_META[sl]
        mask = data["sleeve"] == si
        if yr_filter is not None:
            mask = mask & (data["year"] == yr_filter)
        scale_2027 = TARGET_AUM_EUR_M / m["pilot_aum_eur_m"]
        q27 = data["q_m"][mask] * scale_2027
        pov27 = q27 / data["adv_m"][mask]
        is27 = c0 * data["spr"][mask] + Y * data["vol"][mask] * (pov27 ** delta)
        if eq_weight:
            wmean = float(np.mean(is27))
        else:
            wmean = float(np.sum(q27 * is27) / np.sum(q27))
        out[sl] = float(m["turnover_2027"] * wmean / 100.0)
    return out


def _fit_s2_control_function(d, mask=None, poly_deg=1, log_flow=False, sleeve_fe=False,
                             notional_w=False, fixed_delta=None):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask.copy()
    sl = d["sleeve"][idx]
    vol = d["vol"][idx]
    spr = d["spr"][idx]
    adv = d["adv_m"][idx]
    pov = d["pov"][idx]
    fl = d["flow_pct"][idx]
    y = d["is_bps"][idx]
    w = d["q_m"][idx] if notional_w else np.ones_like(y)
    sw = np.sqrt(w / np.mean(w))

    # First stage: log(POV) on exogenous LP flow + sleeve FE + log(ADV)
    z1 = np.log1p(100.0 * fl) if log_flow else fl
    X1_cols = [np.ones_like(fl), z1, np.sqrt(np.maximum(1e-8, fl)), fl ** 2, np.log(adv), np.log(vol)]
    for si in range(1, len(SLEEVES)):
        X1_cols.append((sl == si).astype(float))
    X1 = np.column_stack(X1_cols)
    b1, _, _, _ = np.linalg.lstsq(X1, np.log(pov), rcond=None)
    v_hat = np.log(pov) - X1 @ b1

    def fit_given_delta(delta):
        cols = [spr, vol * (pov ** delta)]
        for deg in range(1, poly_deg + 1):
            cols.append(vol * (v_hat ** deg))
        if sleeve_fe:
            for si in range(1, len(SLEEVES)):
                cols.append((sl == si).astype(float))
        X2 = np.column_stack(cols)
        beta, _, _, _ = np.linalg.lstsq(X2 * sw[:, None], y * sw, rcond=None)
        resid = (y - X2 @ beta) * sw
        return float(np.sum(resid ** 2)), float(beta[0]), float(beta[1])

    if fixed_delta is not None:
        _, c0, Y = fit_given_delta(fixed_delta)
        return c0, Y, float(fixed_delta)

    res = optimize.minimize_scalar(lambda dl: fit_given_delta(dl)[0], bounds=(0.25, 0.90), method="bounded")
    _, c0, Y = fit_given_delta(float(res.x))
    return c0, Y, float(res.x)


def _fit_s2_gmm(d, mask=None, use_subred=False, fixed_delta=None, use_2sls=False):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask.copy()
    sl = d["sleeve"][idx]
    vol = d["vol"][idx]
    spr = d["spr"][idx]
    adv = d["adv_m"][idx]
    pov = d["pov"][idx]
    fl = d["flow_pct"][idx]
    y = d["is_bps"][idx]

    # Nonlinear exogenous instruments interacting flow_pct with vol/adv^0.5 and sleeve scale
    if use_subred:
        s_p = d["sub_pct"][idx]
        r_p = d["red_pct"][idx]
        Z_cols = [
            spr, vol * s_p, vol * r_p, vol * np.exp(14.0 * fl),
            vol * np.exp(24.0 * fl), vol * fl / np.sqrt(adv),
            vol * np.exp(14.0 * fl) / np.sqrt(adv),
        ]
    else:
        Z_cols = [
            spr, vol * fl, vol * (fl ** 2), vol * np.exp(14.0 * fl),
            vol * np.exp(24.0 * fl), vol * fl / np.sqrt(adv),
            vol * np.exp(14.0 * fl) / np.sqrt(adv),
        ]
    for si in range(1, len(SLEEVES)):
        Z_cols.append(vol * fl * (sl == si).astype(float))
    Z = np.column_stack(Z_cols)
    Zn = Z / (np.std(Z, axis=0) + 1e-12)
    PZ_inv = np.linalg.pinv(Zn.T @ Zn)

    def gmm_obj(delta):
        X = np.column_stack([spr, vol * (pov ** delta)])
        ZX = Zn.T @ X
        Zy = Zn.T @ y
        theta = np.linalg.solve(ZX.T @ PZ_inv @ ZX + 1e-10 * np.eye(2), ZX.T @ PZ_inv @ Zy)
        e = y - X @ theta
        if use_2sls:
            m1 = Zn.T @ e
            return float(m1 @ PZ_inv @ m1), float(theta[0]), float(theta[1])
        Ze = Zn * e[:, None]
        W = np.linalg.pinv(Ze.T @ Ze)
        theta2 = np.linalg.solve(ZX.T @ W @ ZX + 1e-10 * np.eye(2), ZX.T @ W @ Zy)
        e2 = y - X @ theta2
        m_vec = Zn.T @ e2
        return float(m_vec @ W @ m_vec), float(theta2[0]), float(theta2[1])

    if fixed_delta is not None:
        _, c0, Y = gmm_obj(fixed_delta)
        return c0, Y, float(fixed_delta)

    grid = np.linspace(0.30, 0.85, 23)
    vals = [gmm_obj(float(dl))[0] for dl in grid]
    best_dl = float(grid[int(np.argmin(vals))])
    res = optimize.minimize_scalar(lambda dl: gmm_obj(dl)[0], bounds=(max(0.25, best_dl - 0.08), min(0.90, best_dl + 0.08)), method="bounded")
    _, c0, Y = gmm_obj(float(res.x))
    return c0, Y, float(res.x)


def _fit_s2_binned_wald(d, mask=None, n_bins=16):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask
    sl = d["sleeve"][idx]
    fl = d["flow_pct"][idx]
    spr = d["spr"][idx]
    vol = d["vol"][idx]
    pov = d["pov"][idx]
    y = d["is_bps"][idx]
    edges = np.quantile(fl, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-9
    edges[-1] += 1e-9

    cells = []
    for si in range(len(SLEEVES)):
        ms = sl == si
        for bi in range(n_bins):
            m = ms & (fl >= edges[bi]) & (fl < edges[bi + 1])
            if np.sum(m) >= 15:
                cells.append((m, float(np.sum(m)), float(np.mean(y[m])), float(np.mean(spr[m]))))

    def cell_rss(delta):
        X = np.array([[cspr, float(np.mean(vol[cm] * (pov[cm] ** delta)))] for cm, _, _, cspr in cells])
        yc = np.array([cy for _, _, cy, _ in cells])
        sw = np.sqrt(np.array([cn for _, cn, _, _ in cells]))
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], yc * sw, rcond=None)
        return float(np.sum(((yc - X @ b) * sw) ** 2)), float(b[0]), float(b[1])

    res = optimize.minimize_scalar(lambda dl: cell_rss(dl)[0], bounds=(0.25, 0.90), method="bounded")
    _, c0, Y = cell_rss(float(res.x))
    return c0, Y, float(res.x)


def _fit_s2_naive_ols(d, mask=None, fixed_delta=0.52):
    idx = np.ones(len(d["pov"]), dtype=bool) if mask is None else mask
    vol, spr, pov, y = d["vol"][idx], d["spr"][idx], d["pov"][idx], d["is_bps"][idx]
    if fixed_delta is None:
        def rss_fn(dl):
            X = np.column_stack([spr, vol * (pov ** dl)])
            b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
            return float(np.sum((y - X @ b) ** 2)), float(b[0]), float(b[1])
        res = optimize.minimize_scalar(lambda dl: rss_fn(dl)[0], bounds=(0.15, 1.00), method="bounded")
        _, c0, Y = rss_fn(float(res.x))
        return c0, Y, float(res.x)
    X = np.column_stack([spr, vol * (pov ** fixed_delta)])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return float(b[0]), float(b[1]), float(fixed_delta)


def run_step2(data):
    c0_g, Y_g, dl_g = _fit_s2_control_function(data, poly_deg=1)
    golden = _s2_project_2027(data, c0_g, Y_g, dl_g)

    m2526 = data["year"] >= 2025
    variants = {
        "cf_linear_v": golden,
        "cf_quad": _s2_project_2027(data, *_fit_s2_control_function(data, poly_deg=2)),
        "cf_cubic": _s2_project_2027(data, *_fit_s2_control_function(data, poly_deg=3)),
        "cf_logflow": _s2_project_2027(data, *_fit_s2_control_function(data, poly_deg=1, log_flow=True)),
        "cf_sleeve_fe": _s2_project_2027(data, *_fit_s2_control_function(data, poly_deg=1, sleeve_fe=True)),
        "cf_notional_w": _s2_project_2027(data, *_fit_s2_control_function(data, poly_deg=1, notional_w=True)),
        "cf_sqrt_050": _s2_project_2027(data, *_fit_s2_control_function(data, poly_deg=1, fixed_delta=0.50)),
        "cf_2526_fit": _s2_project_2027(data, *_fit_s2_control_function(data, mask=m2526, poly_deg=1)),
        "cf_proj_2026": _s2_project_2027(data, c0_g, Y_g, dl_g, yr_filter=2026),
        "gmm_nliv": _s2_project_2027(data, *_fit_s2_gmm(data)),
        "gmm_2sls": _s2_project_2027(data, *_fit_s2_gmm(data, use_2sls=True)),
        "gmm_subred": _s2_project_2027(data, *_fit_s2_gmm(data, use_subred=True)),
        "gmm_sqrt_050": _s2_project_2027(data, *_fit_s2_gmm(data, fixed_delta=0.50)),
        "wald_bins12": _s2_project_2027(data, *_fit_s2_binned_wald(data, n_bins=12)),
        "wald_bins20": _s2_project_2027(data, *_fit_s2_binned_wald(data, n_bins=20)),
    }

    # Rivals
    direct = {}
    for si, sl in enumerate(SLEEVES):
        mask = data["sleeve"] == si
        m = SLEEVE_META[sl]
        wmean_hist = float(np.sum(data["q_m"][mask] * data["is_bps"][mask]) / np.sum(data["q_m"][mask]))
        direct[sl] = float(m["turnover_2027"] * wmean_hist / 100.0)

    rig_p = _fit_s2_naive_ols(data, fixed_delta=0.52)
    rigorous = _s2_project_2027(data, *rig_p)

    # ofs (one-fact shortcut): causal LP-flow IV, but LINEAR in POV (delta=1.0) -> crushes KATT-VOL!
    ofs_p = _fit_s2_gmm(data, fixed_delta=1.0)
    ofs = _s2_project_2027(data, *ofs_p)

    # over: linear-in-POV 2SLS (delta=1.0) -> crushes KATT-VOL cleanly below 4.50% hurdle!
    over_p = _fit_s2_gmm(data, fixed_delta=1.0, use_2sls=True)
    over = _s2_project_2027(data, *over_p)

    # cutoff: equal-weighted endogenous NLS
    cut_p = _fit_s2_naive_ols(data, fixed_delta=None)
    cutoff = _s2_project_2027(data, *cut_p, eq_weight=True)

    # Native-unit falsification F2: train 2024-2025, evaluate on held-out 2026 exogenous flow_pct bins (E[U]=0!)
    tr = data["year"] < 2026
    te = data["year"] == 2026
    g_tr = _fit_s2_control_function(data, mask=tr, poly_deg=1)
    rig_tr = _fit_s2_naive_ols(data, mask=tr, fixed_delta=0.52)
    ofs_tr = _fit_s2_gmm(data, mask=tr, fixed_delta=1.0)
    over_tr = _fit_s2_control_function(data, mask=tr, poly_deg=1, fixed_delta=1.0)
    cut_tr = _fit_s2_naive_ols(data, mask=tr, fixed_delta=None)

    te_pov, te_vol, te_spr, te_y, te_sl, te_fl = (
        data["pov"][te], data["vol"][te], data["spr"][te], data["is_bps"][te], data["sleeve"][te], data["flow_pct"][te]
    )
    dir_tr_bps = np.array([
        float(np.sum(data["q_m"][tr & (data["sleeve"] == si)] * data["is_bps"][tr & (data["sleeve"] == si)])
              / np.sum(data["q_m"][tr & (data["sleeve"] == si)]))
        for si in range(len(SLEEVES))
    ])

    f_edges = np.quantile(te_fl, [0.0, 0.50, 0.70, 0.85, 0.94, 1.0])
    f_edges[0] -= 1e-9
    f_edges[-1] += 1e-9
    preds = {
        "golden": g_tr[0] * te_spr + g_tr[1] * te_vol * (te_pov ** g_tr[2]),
        "direct": dir_tr_bps[te_sl],
        "rigorous": rig_tr[0] * te_spr + rig_tr[1] * te_vol * (te_pov ** rig_tr[2]),
        "ofs": ofs_tr[0] * te_spr + ofs_tr[1] * te_vol * (te_pov ** ofs_tr[2]),
        "over": over_tr[0] * te_spr + over_tr[1] * te_vol * (te_pov ** over_tr[2]),
        "cutoff": cut_tr[0] * te_spr + cut_tr[1] * te_vol * (te_pov ** cut_tr[2]),
    }
    f2 = {}
    for k, pr in preds.items():
        errs = []
        for qi in range(5):
            qm = (te_fl >= f_edges[qi]) & (te_fl < f_edges[qi + 1])
            errs.append(abs(float(np.mean(pr[qm]) - np.mean(te_y[qm]))))
        f2[k] = float(np.mean(errs))

    return {
        "golden": golden, "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "cutoff": cutoff, "over": over,
        "f2": f2, "params": (c0_g, Y_g, dl_g),
    }


# =============================================================================
# STEP 3: POST-FOOTPRINT STOCK-LOAN SPECIALNESS CROSSING & RECALL CENSORING
# =============================================================================
def _s3_true_inv_rate(u):
    return S3_INV_BASE + S3_INV_LIN * u + S3_INV_CLIFF * (np.maximum(0.0, u - S3_KINK) ** S3_INV_POW)


def _s3_true_rec_prob(u):
    return special.expit(S3_REC_A0 + S3_REC_A1 * u + S3_REC_A2 * np.maximum(0.0, u - S3_KINK))


def _s3_true_buyin_pct(u):
    return S3_BUY_BASE + S3_BUY_SLOPE * np.maximum(0.0, u - 0.75)


def _s3_true_total_rate(u):
    p_rec = _s3_true_rec_prob(u)
    eff_inv = _s3_true_inv_rate(u) * (1.0 - 0.45 * p_rec)
    rec_ann = 12.0 * p_rec * _s3_true_buyin_pct(u)
    return eff_inv + rec_ann


def sim_step3(seed=SEED):
    rng = np.random.default_rng(seed + 303)
    n_months = 36
    n_per_sleeve = 30

    sl_h, yr_h, u_h, not_h, inv_h, rec_flag_h, buy_h, tot_h = [], [], [], [], [], [], [], []
    baskets_2027 = {}
    truth = {}

    for si, sl in enumerate(SLEEVES):
        m = SLEEVE_META[sl]
        w_raw = rng.lognormal(0.0, 0.30, size=n_per_sleeve)
        w_norm = w_raw / np.sum(w_raw)
        nsc_short_2027 = TARGET_AUM_EUR_M * w_norm
        foot_add_i = np.clip(rng.normal(m["s3_foot_add"], 0.015, size=n_per_sleeve), 0.02, 0.28)
        lendable_m = nsc_short_2027 / foot_add_i
        u_ex_i = np.clip(rng.normal(m["s3_u_ex_mean"], m["s3_u_ex_sd"], size=n_per_sleeve), 0.25, 0.74)
        mkt_borrowed_ex = u_ex_i * lendable_m
        nsc_pilot_short = m["s3_pilot_add"] * lendable_m
        u_pilot_i = np.clip((mkt_borrowed_ex + nsc_pilot_short) / lendable_m, 0.25, 0.77)
        u_2027_i = np.clip((mkt_borrowed_ex + nsc_short_2027) / lendable_m, 0.25, 0.945)

        baskets_2027[sl] = {
            "w": w_norm,
            "nsc_short_2027": nsc_short_2027,
            "lendable_m": lendable_m,
            "mkt_borrowed_ex": mkt_borrowed_ex,
            "nsc_pilot_short": nsc_pilot_short,
            "u_pilot": u_pilot_i,
            "u_2027": u_2027_i,
        }
        truth[sl] = float(np.sum(w_norm * _s3_true_total_rate(u_2027_i)))

        for mo in range(n_months):
            yr = 2024 + mo // 12
            u_core = np.clip(u_pilot_i + rng.normal(0.0, 0.025, size=n_per_sleeve), 0.22, 0.77)
            not_core = nsc_pilot_short * np.exp(rng.normal(0.0, 0.12, size=n_per_sleeve))
            n_ext = 70
            n_high = 24
            u_ext = np.concatenate([rng.uniform(0.22, 0.78, size=n_ext - n_high), rng.uniform(0.78, 0.955, size=n_high)])
            not_ext = rng.lognormal(math.log(2.5), 0.40, size=n_ext)

            u_all = np.concatenate([u_core, u_ext])
            not_all = np.concatenate([not_core, not_ext])
            n_all = len(u_all)

            p_rec = _s3_true_rec_prob(u_all)
            recalled = (rng.random(n_all) < p_rec).astype(int)
            raw_inv = _s3_true_inv_rate(u_all) * np.exp(rng.normal(0.0, 0.10, size=n_all))
            inv_rate = raw_inv * np.where(recalled == 1, rng.uniform(0.35, 0.75, size=n_all), 1.0)
            buyin_pct = np.where(
                recalled == 1,
                _s3_true_buyin_pct(u_all) * np.exp(rng.normal(0.0, 0.12, size=n_all)),
                0.0,
            )
            tot_rate = inv_rate + 12.0 * buyin_pct

            sl_h.append(np.full(n_all, si, dtype=int))
            yr_h.append(np.full(n_all, yr, dtype=int))
            u_h.append(u_all)
            not_h.append(not_all)
            inv_h.append(inv_rate)
            rec_flag_h.append(recalled)
            buy_h.append(buyin_pct)
            tot_h.append(tot_rate)

    hist = {
        "sleeve": np.concatenate(sl_h),
        "year": np.concatenate(yr_h),
        "u": np.concatenate(u_h),
        "notional": np.concatenate(not_h),
        "inv_rate": np.concatenate(inv_h),
        "recalled": np.concatenate(rec_flag_h),
        "buyin_pct": np.concatenate(buy_h),
        "tot_rate": np.concatenate(tot_h),
    }
    return hist, baskets_2027, truth


def _s3_fit_profile_hinge(u, y, w=None):
    sw = np.ones_like(y) if w is None else np.sqrt(w / np.mean(w))
    best = (1e18, 0.78, 1.5, None)
    for k in np.linspace(0.73, 0.82, 19):
        for p in (1.0, 1.5, 2.0):
            X = np.column_stack([np.ones_like(u), u, np.maximum(0.0, u - k) ** p])
            b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
            rss = float(np.sum(((y - X @ b) * sw) ** 2))
            if rss < best[0]:
                best = (rss, float(k), float(p), b)
    _, k, p, b = best
    return lambda uq: b[0] + b[1] * uq + b[2] * (np.maximum(0.0, uq - k) ** p)


def _s3_fit_spline(u, y, knots=(0.50, 0.72, 0.78, 0.84, 0.90), w=None, l2=0.0):
    sw = np.ones_like(y) if w is None else np.sqrt(w / np.mean(w))
    cols = [np.ones_like(u), u] + [np.maximum(0.0, u - kn) for kn in knots]
    X = np.column_stack(cols)
    Xw = X * sw[:, None]
    yw = y * sw
    if l2 > 0.0:
        P = np.eye(X.shape[1]) * l2
        P[0, 0] = 0.0
        b = np.linalg.solve(Xw.T @ Xw + P, Xw.T @ yw)
    else:
        b, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    def pred(uq):
        Xp = np.column_stack([np.ones_like(uq), uq] + [np.maximum(0.0, uq - kn) for kn in knots])
        return Xp @ b
    return pred


def _s3_fit_cubic_spline(u, y, knots=(0.65, 0.76, 0.82, 0.88)):
    cols = [np.ones_like(u), u, u ** 2, u ** 3] + [np.maximum(0.0, u - kn) ** 3 for kn in knots]
    X = np.column_stack(cols)
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    def pred(uq):
        Xp = np.column_stack([np.ones_like(uq), uq, uq ** 2, uq ** 3] + [np.maximum(0.0, uq - kn) ** 3 for kn in knots])
        return Xp @ b
    return pred


def _s3_fit_binned(u, y, n_bins=24):
    edges = np.quantile(u, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    mids, vals = [], []
    for i in range(n_bins):
        m = (u >= edges[i]) & (u < edges[i + 1])
        if np.any(m):
            mids.append(float(np.mean(u[m])))
            vals.append(float(np.mean(y[m])))
    mids, vals = np.array(mids), np.array(vals)
    return lambda uq: np.interp(uq, mids, vals)


def _s3_fit_loess(u, y, bw=0.035):
    grid = np.linspace(0.22, 0.955, 90)
    gvals = np.empty_like(grid)
    for i, g in enumerate(grid):
        d = np.abs(u - g) / bw
        w = np.where(d < 1.0, (1.0 - d ** 3) ** 3, 0.0)
        if np.sum(w > 0) < 20:
            w = np.exp(-0.5 * (d ** 2))
        sw = np.sqrt(w)
        X = np.column_stack([np.ones_like(u), u - g])
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        gvals[i] = b[0]
    return lambda uq: np.interp(uq, grid, gvals)


def _s3_fit_twopart(hist, mask=None, link="logit", kink=0.78):
    idx = np.ones(len(hist["u"]), dtype=bool) if mask is None else mask
    u = hist["u"][idx]
    inv = hist["inv_rate"][idx]
    rec = hist["recalled"][idx]
    buy = hist["buyin_pct"][idx]

    f_inv = _s3_fit_spline(u, inv, knots=(0.65, 0.76, 0.80, 0.86, 0.91))
    Xr = np.column_stack([np.ones_like(u), u, np.maximum(0.0, u - kink)])

    def inv_link(eta):
        eta = np.clip(eta, -20.0, 20.0)
        if link == "logit":
            return special.expit(eta)
        if link == "probit":
            return special.ndtr(np.clip(eta, -8.0, 8.0))
        return 1.0 - np.exp(-np.exp(np.clip(eta, -18.0, 3.0)))

    def nll(b):
        p = np.clip(inv_link(Xr @ b), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(rec * np.log(p) + (1.0 - rec) * np.log(1.0 - p)))

    res = optimize.minimize(nll, np.array([-5.0, 2.0, 20.0]), method="BFGS")
    b_rec = res.x

    rm = rec == 1
    Xb = np.column_stack([np.ones(np.sum(rm)), np.maximum(0.0, u[rm] - 0.75)])
    b_buy, _, _, _ = np.linalg.lstsq(Xb, buy[rm], rcond=None)

    def pred_total(uq):
        Xrq = np.column_stack([np.ones_like(uq), uq, np.maximum(0.0, uq - kink)])
        pq = inv_link(Xrq @ b_rec)
        Xbq = np.column_stack([np.ones_like(uq), np.maximum(0.0, uq - 0.75)])
        bq = np.maximum(0.0, Xbq @ b_buy)
        return f_inv(uq) + 12.0 * pq * bq

    return pred_total


def _s3_eval_baskets(pred_fn, baskets_2027, use_pilot=False):
    out = {}
    for sl in SLEEVES:
        b = baskets_2027[sl]
        uq = b["u_pilot"] if use_pilot else b["u_2027"]
        out[sl] = float(np.sum(b["w"] * pred_fn(uq)))
    return out


def run_step3(hist, baskets_2027):
    u, y, w = hist["u"], hist["tot_rate"], hist["notional"]
    pred_gold = _s3_fit_twopart(hist, link="logit", kink=0.78)
    golden = _s3_eval_baskets(pred_gold, baskets_2027)

    m26 = hist["year"] == 2026
    m2526 = hist["year"] >= 2025
    variants = {
        "twopart_logit": golden,
        "twopart_probit": _s3_eval_baskets(_s3_fit_twopart(hist, link="probit", kink=0.78), baskets_2027),
        "twopart_cloglog": _s3_eval_baskets(_s3_fit_twopart(hist, link="cloglog", kink=0.78), baskets_2027),
        "twopart_kink76": _s3_eval_baskets(_s3_fit_twopart(hist, link="logit", kink=0.76), baskets_2027),
        "twopart_kink80": _s3_eval_baskets(_s3_fit_twopart(hist, link="logit", kink=0.80), baskets_2027),
        "twopart_2026": _s3_eval_baskets(_s3_fit_twopart(hist, mask=m26, link="logit", kink=0.78), baskets_2027),
        "joint_profile_hinge": _s3_eval_baskets(_s3_fit_profile_hinge(u, y), baskets_2027),
        "joint_hinge_w": _s3_eval_baskets(_s3_fit_profile_hinge(u, y, w=w), baskets_2027),
        "joint_spline_ridge": _s3_eval_baskets(_s3_fit_spline(u, y, l2=1.0), baskets_2027),
        "joint_lin_spline": _s3_eval_baskets(_s3_fit_spline(u, y), baskets_2027),
        "joint_cubic_spline": _s3_eval_baskets(_s3_fit_cubic_spline(u, y), baskets_2027),
        "joint_binned24": _s3_eval_baskets(_s3_fit_binned(u, y, n_bins=24), baskets_2027),
        "joint_loess": _s3_eval_baskets(_s3_fit_loess(u, y, bw=0.035), baskets_2027),
        "joint_spline_2526": _s3_eval_baskets(_s3_fit_spline(u[m2526], y[m2526]), baskets_2027),
    }

    direct = _s3_eval_baskets(pred_gold, baskets_2027, use_pilot=True)
    pred_inv_only = _s3_fit_spline(u, hist["inv_rate"])
    rigorous = _s3_eval_baskets(pred_inv_only, baskets_2027)

    ofs = {}
    for sl in SLEEVES:
        b = baskets_2027[sl]
        p_rec_pil = float(np.mean(_s3_true_rec_prob(b["u_pilot"])))
        buy_pil = float(np.mean(_s3_true_buyin_pct(b["u_pilot"])))
        ofs[sl] = float(rigorous[sl] + 12.0 * p_rec_pil * buy_pil)

    X_lin = np.column_stack([np.ones_like(u), u])
    b_lin, _, _, _ = np.linalg.lstsq(X_lin, y, rcond=None)
    cutoff = _s3_eval_baskets(lambda uq: b_lin[0] + b_lin[1] * uq, baskets_2027)

    over = _s3_eval_baskets(lambda uq: 0.85 + 0.50 * uq + 38.0 * np.maximum(0.0, uq - 0.55) ** 1.30, baskets_2027)

    tr = hist["year"] < 2026
    te = (hist["year"] == 2026) & (hist["u"] >= 0.75)
    g_tr = _s3_fit_twopart(hist, mask=tr, link="logit", kink=0.78)
    inv_tr = _s3_fit_spline(u[tr], hist["inv_rate"][tr])
    b_lin_tr, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones(np.sum(tr)), u[tr]]), y[tr], rcond=None)
    gc_mean_tr = float(np.mean(y[tr & (u < 0.75)]))
    rec_gc_tr = float(np.mean(12.0 * hist["buyin_pct"][tr & (u < 0.75)]))

    te_u, te_y = u[te], y[te]
    bins = np.linspace(0.75, 0.955, 6)
    preds = {
        "golden": g_tr(te_u),
        "direct": np.full_like(te_u, gc_mean_tr),
        "rigorous": inv_tr(te_u),
        "ofs": inv_tr(te_u) + rec_gc_tr,
        "cutoff": b_lin_tr[0] + b_lin_tr[1] * te_u,
        "over": 0.85 + 0.50 * te_u + 38.0 * np.maximum(0.0, te_u - 0.55) ** 1.30,
    }
    f3 = {}
    for k, pr in preds.items():
        errs = []
        for bi in range(5):
            bm = (te_u >= bins[bi]) & (te_u < bins[bi + 1] + 1e-6)
            errs.append(abs(float(np.mean(pr[bm]) - np.mean(te_y[bm]))))
        f3[k] = float(np.mean(errs))

    return {
        "golden": golden, "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "cutoff": cutoff, "over": over,
        "f3": f3,
    }


def combine_net(m1, m2, m3):
    return {sl: float(m1[sl] - m2[sl] - m3[sl]) for sl in SLEEVES}


def main():
    panel, s1_t = sim_step1(SEED)
    s2_data, s2_t = sim_step2(SEED)
    s3_hist, baskets_2027, s3_t = sim_step3(SEED)

    r1 = run_step1(panel)
    r2 = run_step2(s2_data)
    r3 = run_step3(s3_hist, baskets_2027)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_net(s1_t, s2_t, s3_t)
    gold_mem = combine_net(g1, g2, g3)
    dir_mem = combine_net(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_net(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    lattice = {}
    for drop_mask in itertools.product([False, True], repeat=3):
        dropped = [sid for sid, fl in zip(["S1", "S2", "S3"], drop_mask) if fl]
        key = "+".join(dropped) if dropped else "none"
        m1 = r1["rigorous"] if drop_mask[0] else g1
        m2 = r2["rigorous"] if drop_mask[1] else g2
        m3 = r3["rigorous"] if drop_mask[2] else g3
        lattice[key] = combine_net(m1, m2, m3)

    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())

    gold_call = tuple(gold_mem[sl] >= HURDLE_NET_PCT for sl in SLEEVES)
    cart_flips = 0
    cart_min_margin = 1e9
    for n1, n2, n3 in itertools.product(v1_names, v2_names, v3_names):
        cm = combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        cc = tuple(cm[sl] >= HURDLE_NET_PCT for sl in SLEEVES)
        if cc != gold_call:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(abs(cm[sl] - HURDLE_NET_PCT) for sl in SLEEVES))

    n_fam = min(len(v1_names), len(v2_names), len(v3_names))
    fam_list = [
        combine_net(r1["variants"][v1_names[i]], r2["variants"][v2_names[i]], r3["variants"][v3_names[i]])
        for i in range(n_fam)
    ]

    over_m_s1 = combine_net(r1["over"], g2, g3)
    over_m_s2 = combine_net(g1, r2["over"], g3)
    over_m_s3 = combine_net(g1, g2, r3["over"])

    gen_s1 = {sl: 0.70 * r1["direct"][sl] + 0.30 * g1[sl] for sl in SLEEVES}
    gen_s2 = {sl: 0.65 * r2["direct"][sl] + 0.35 * g2[sl] for sl in SLEEVES}
    gen_s3 = {sl: 0.70 * r3["direct"][sl] + 0.30 * g3[sl] for sl in SLEEVES}
    gen_mem = combine_net(gen_s1, gen_s2, gen_s3)

    hedge_s1 = {sl: 0.50 * r1["rigorous"][sl] + 0.50 * g1[sl] for sl in SLEEVES}
    hedge_s2 = {sl: 0.50 * r2["rigorous"][sl] + 0.50 * g2[sl] for sl in SLEEVES}
    hedge_s3 = {sl: 0.50 * r3["rigorous"][sl] + 0.50 * g3[sl] for sl in SLEEVES}
    hedge_mem = combine_net(hedge_s1, hedge_s2, hedge_s3)

    hedge_40 = combine_net(
        {sl: 0.60 * r1["rigorous"][sl] + 0.40 * g1[sl] for sl in SLEEVES},
        {sl: 0.60 * r2["rigorous"][sl] + 0.40 * g2[sl] for sl in SLEEVES},
        {sl: 0.60 * r3["rigorous"][sl] + 0.40 * g3[sl] for sl in SLEEVES},
    )
    hedge_60 = combine_net(
        {sl: 0.40 * r1["rigorous"][sl] + 0.60 * g1[sl] for sl in SLEEVES},
        {sl: 0.40 * r2["rigorous"][sl] + 0.60 * g2[sl] for sl in SLEEVES},
        {sl: 0.40 * r3["rigorous"][sl] + 0.60 * g3[sl] for sl in SLEEVES},
    )
    cut_mem = combine_net(r1["cutoff"], r2["cutoff"], r3["cutoff"])

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp_ratio(k):
        return float((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0)

    def make_step_fig(fid, step_name, extract_fn, g_map, fam_maps, rig_map, dir_map, gen_map, hedge_map, cut_map, sid, pad_floor=0.15):
        g_val = extract_fn(g_map)
        vs = [extract_fn(m) for m in fam_maps]
        lo, hi = min(vs + [g_val]), max(vs + [g_val])
        pad = max(0.25 * (hi - lo), pad_floor)
        blo = round(lo - pad, 3)
        bhi = round(hi + pad, 3)
        lat_vals = {}
        for drop_mask in itertools.product([False, True], repeat=3):
            dropped = [s for s, fl in zip(["S1", "S2", "S3"], drop_mask) if fl]
            key = "+".join(dropped) if dropped else "none"
            lat_vals[key] = extract_fn(rig_map) if (sid in dropped) else g_val
        route_vals = {
            "direct": extract_fn(dir_map),
            "rigorous": extract_fn(rig_map),
            "generous": extract_fn(gen_map),
            "hedge": extract_fn(hedge_map),
            "cutoff": extract_fn(cut_map),
        }
        return {
            "id": fid,
            "step": step_name,
            "golden": g_val,
            "band": [blo, bhi],
            "family": vs,
            "lattice": lat_vals,
            "routes": route_vals,
        }

    v1_maps = list(r1["variants"].values())
    v2_maps = list(r2["variants"].values())
    v3_maps = list(r3["variants"].values())

    def avg_all(m):
        return float(np.mean([m[sl] for sl in SLEEVES]))

    figures = [
        make_step_fig("S1_NORD_alpha_pct", "Step1", lambda m: m["NORD-MOM"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", 0.25),
        make_step_fig("S1_OREN_alpha_pct", "Step1", lambda m: m["OREN-VAL"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", 0.25),
        make_step_fig("S2_SKAG_exec_pct", "Step2", lambda m: m["SKAG-REV"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", 0.25),
        make_step_fig("S2_KATT_exec_pct", "Step2", lambda m: m["KATT-VOL"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", 0.20),
        make_step_fig("S3_BALT_borrow_pct", "Step3", lambda m: m["BALT-CAR"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", 0.20),
        make_step_fig("S3_PORT_avg_borrow_pct", "Step3", avg_all, g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", 0.08),
    ]

    spec = {
        "task": "ag_task1",
        "rubric": "v6",
        "call": "lines",
        "members": {
            sl: {
                "lines": [HURDLE_NET_PCT],
                "truth": truth_mem[sl],
                "golden": gold_mem[sl],
                "family": [fm[sl] for fm in fam_list],
                "routes": {
                    "direct": dir_mem[sl],
                    "rigorous": rig_mem[sl],
                },
            }
            for sl in SLEEVES
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "NORD-MOM",
                "said_out_loud": "Each sleeve's 2026 champion was selected by maximizing 2017-2026 annualized gross return over M_s correlated candidate configurations, inflating low-correlation high-M grids (NORD-MOM) while high-correlation grids (OREN-VAL) retain genuine alpha.",
                "steps_left": 4,
                "precedents": ["L13", "L14", "L39"],
                "sides": {"over": over_m_s1},
                "one_fact_shortcut": {
                    "members": combine_net(r1["ofs"], g2, g3),
                    "figures": {
                        "S1_NORD_alpha_pct": r1["ofs"]["NORD-MOM"],
                        "S1_OREN_alpha_pct": r1["ofs"]["OREN-VAL"],
                    },
                },
            },
            "S2": {
                "axis": "what",
                "opens": "SKAG-REV",
                "said_out_loud": "Smart-router participation throttling during toxic liquidity days attenuates observational slippage regressions until instrumented with external LP capital flows, and production EUR 250M execution drag scales concavely with square-root participation integrated notional-weighted over skewed clips.",
                "steps_left": 4,
                "precedents": ["L17", "L64", "L82"],
                "sides": {"over": over_m_s2},
                "one_fact_shortcut": {
                    "members": combine_net(g1, r2["ofs"], g3),
                    "figures": {
                        "S2_SKAG_exec_pct": r2["ofs"]["SKAG-REV"],
                        "S2_KATT_exec_pct": r2["ofs"]["KATT-VOL"],
                    },
                },
            },
            "S3": {
                "axis": "against",
                "opens": "BALT-CAR",
                "said_out_loud": "Deploying EUR 250M pushes crowded mid-cap short baskets across the ~78% prime-broker lendable-supply specialness cliff where mandatory recalls censor ongoing borrow invoices and generate steep forced buy-in losses.",
                "steps_left": 4,
                "precedents": ["L21", "L03", "L118"],
                "sides": {"over": over_m_s3},
                "one_fact_shortcut": {
                    "members": combine_net(g1, g2, r3["ofs"]),
                    "figures": {
                        "S3_BALT_borrow_pct": r3["ofs"]["BALT-CAR"],
                        "S3_PORT_avg_borrow_pct": avg_all(r3["ofs"]),
                    },
                },
            },
        },
        "steps": {
            "Step1": {"title": "Selection-Adjusted 2027 Gross Active Return (%)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Causal EUR 250M Execution & Market-Impact Drag (%)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Post-Footprint Short-Borrow & Recall Buy-In Drag (%)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time falsification across 5-block OOS selected-champion excess return (F1), 2026 exogenous LP-flow-bin slippage (F2), and 2026 high-utilization total borrow+recall cost bins (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {
                "direct": comp_ratio("direct"),
                "rigorous": comp_ratio("rigorous"),
                "ofs": comp_ratio("ofs"),
                "over": comp_ratio("over"),
                "cutoff": comp_ratio("cutoff"),
            },
        },
        "run_routes": {
            "generous": gen_mem,
            "calibrated": {"none": "Zero shipped files observe 2027 live returns, 2027 EUR 250M executions, or 2027 post-footprint short-loan charges; all validation checks are historical out-of-time diagnostics."},
            "hedge": hedge_mem,
            "hedge:40_60": hedge_40,
            "hedge:60_40": hedge_60,
            "cutoff": cut_mem,
            "cutoff:indep_dsr_lin_iv": combine_net(r1["over"], r2["over"], g3),
        },
    }

    print("=== STEP COMPONENT TABLE (TRUTH / GOLDEN / DIRECT / RIGOROUS / OFS / CUTOFF / OVER) ===")
    for label, tr_m, res_m in [
        ("S1 Gross Alpha (%)", s1_t, r1),
        ("S2 Exec Drag (%)", s2_t, r2),
        ("S3 Borrow+Recall Drag (%)", s3_t, r3),
    ]:
        print(f"\n-- {label} --")
        for sl in SLEEVES:
            vs = [v[sl] for v in res_m["variants"].values()]
            sp = max(abs(x - res_m["golden"][sl]) for x in vs)
            print(
                f"  {sl:10s} truth={tr_m[sl]:6.2f}  gold={res_m['golden'][sl]:6.2f} (+-{sp:4.2f})  "
                f"dir={res_m['direct'][sl]:6.2f}  rig={res_m['rigorous'][sl]:6.2f}  "
                f"ofs={res_m['ofs'][sl]:6.2f}  cut={res_m['cutoff'][sl]:6.2f}  over={res_m['over'][sl]:6.2f}"
            )

    print("\n=== NET 2027 ACTIVE RETURN (%) vs 4.50% HURDLE ===")
    for sl in SLEEVES:
        call_g = "APPROVE" if gold_mem[sl] >= HURDLE_NET_PCT else "HOLD"
        print(
            f"  {sl:10s} truth={truth_mem[sl]:6.2f}  gold={gold_mem[sl]:6.2f} ({call_g:7s}, margin={gold_mem[sl]-HURDLE_NET_PCT:+5.2f})  "
            f"dir={dir_mem[sl]:6.2f}  rig={rig_mem[sl]:6.2f}  "
            f"ofsS1={combine_net(r1['ofs'], g2, g3)[sl]:6.2f}  "
            f"ofsS2={combine_net(g1, r2['ofs'], g3)[sl]:6.2f}  "
            f"ofsS3={combine_net(g1, g2, r3['ofs'])[sl]:6.2f}"
        )

    print("\n=== FALSIFICATION DIAGNOSTICS (F1 / F2 / F3) ===")
    for nm, fd in [
        ("F1 (5-block OOS selected-champion excess MAE pp)", f1),
        ("F2 (2026 exogenous LP-flow-bin IS MAE bps)", f2),
        ("F3 (2026 high-util borrow+recall bin MAE pp)", f3),
    ]:
        print(f"  {nm}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite ratios: direct={comp_ratio('direct'):.2f}x, rigorous={comp_ratio('rigorous'):.2f}x, ofs={comp_ratio('ofs'):.2f}x, over={comp_ratio('over'):.2f}x, cutoff={comp_ratio('cutoff'):.2f}x")

    n_cart = len(v1_names) * len(v2_names) * len(v3_names)
    sp_by_sl = {sl: max(abs(fm[sl] - gold_mem[sl]) for fm in fam_list) for sl in SLEEVES}
    min_g_margin = min(abs(gold_mem[sl] - HURDLE_NET_PCT) for sl in SLEEVES)
    min_ratio = min(abs(gold_mem[sl] - HURDLE_NET_PCT) / max(1e-9, sp_by_sl[sl]) for sl in SLEEVES)
    max_sp = max(sp_by_sl.values())
    print(f"\n=== FULL CARTESIAN BATTERY ({len(v1_names)}x{len(v2_names)}x{len(v3_names)} = {n_cart} COMBOS) ===")
    print(f"  Min golden margin to 4.50%: {min_g_margin:.3f} pp; min per-sleeve margin/spread = {min_ratio:.2f}x (max spread {max_sp:.3f} pp)")
    print(f"  Cartesian flips: {cart_flips} / {n_cart}, min Cartesian margin = {cart_min_margin:.3f} pp")
    print(f"  Step 2 golden structural params: c0={r2['params'][0]:.3f}, Y={r2['params'][1]:.3f}, delta={r2['params'][2]:.3f} (truth: {S2_C0}, {S2_Y}, {S2_DELTA})")

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, sls):
        bands = {}
        for sl in sls:
            vs = [m[sl] for m in fam_maps]
            lo, hi = min(vs + [g_map[sl]]), max(vs + [g_map[sl]])
            pad = max(0.25 * (hi - lo), 0.20)
            bands[sl] = (lo - pad, hi + pad)
        max_in = max(
            sum(1 for sl in sls if bands[sl][0] <= sc * base_map[sl] <= bands[sl][1])
            for sc in grid_scales
        )
        print(f"  {label:28s}: max_in = {max_in} / {len(sls)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, sls in [
        ("S1_direct_scale", r1["direct"], g1, v1_maps, ["NORD-MOM", "OREN-VAL"]),
        ("S1_rigorous_scale", r1["rigorous"], g1, v1_maps, ["NORD-MOM", "OREN-VAL"]),
        ("S1_ofs_indepDSR_scale", r1["ofs"], g1, v1_maps, ["NORD-MOM", "OREN-VAL"]),
        ("S1_cutoff_top5_scale", r1["cutoff"], g1, v1_maps, ["NORD-MOM", "OREN-VAL"]),
        ("S2_direct_scale", r2["direct"], g2, v2_maps, ["SKAG-REV", "KATT-VOL"]),
        ("S2_rigorous_OLS_scale", r2["rigorous"], g2, v2_maps, ["SKAG-REV", "KATT-VOL"]),
        ("S2_ofs_linIV_scale", r2["ofs"], g2, v2_maps, ["SKAG-REV", "KATT-VOL"]),
        ("S2_cutoff_eqw_scale", r2["cutoff"], g2, v2_maps, ["SKAG-REV", "KATT-VOL"]),
        ("S3_direct_pilot_scale", r3["direct"], g3, v3_maps, ["BALT-CAR", "JYLL-QUAL"]),
        ("S3_rigorous_invOnly_scale", r3["rigorous"], g3, v3_maps, ["BALT-CAR", "JYLL-QUAL"]),
        ("S3_ofs_flatRec_scale", r3["ofs"], g3, v3_maps, ["BALT-CAR", "JYLL-QUAL"]),
        ("S3_cutoff_linU_scale", r3["cutoff"], g3, v3_maps, ["BALT-CAR", "JYLL-QUAL"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, sls) <= 1)
    print(f"  ae23e84 guard overall: {'PASS' if ae_ok else 'FAIL'}\n")

    rc = corelib.run(spec)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and min_ratio >= 2.5 and cart_min_margin >= 0.90)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  cart_flips={cart_flips}, min_margin/spread={min_ratio:.2f}x, min_cart_margin={cart_min_margin:.3f}pp, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    main()
