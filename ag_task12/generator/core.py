#!/usr/bin/env python3
"""Architecture v8 core proof for ag_task12 (Laurentian Commercial Factoring Inc., Canada, CAD).

Proves three strictly independent all-hard OPEN analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF)
for selecting one FY2027/28 commercial trade-receivables portfolio buyout among six competing portfolios
(Core Invoice Discounting, Agri-Food Wholesale Factoring, Specialty Chemical Trade Factoring,
Medical & Lab Supply Receivables, Freight & Fleet Logistics Factoring, Industrial Supply-Chain Confirming)
or Pass against Laurentian's CAD 5.00M minimum Net Economic Contribution hurdle:

  Step 1 (unmetered_component, axis=what): FY2027/28 Net Collectible Fee Yield (CAD M).
         Separates silent off-ledger buyer credit-dilution cash shortfalls hidden inside commingled
         multi-portfolio bank lockbox clearing wires from seller-reimbursed commercial trade rebates
         via cross-desk multivariate deconvolution across 12 pooled clearing desks (72 months).
  Step 2 (leader_follower_spillover, axis=when): FY2027/28 Funded Carrying Charge (CAD M).
         Recovers unlabelled Tier-1 Canadian corporate anchor-buyer -> Tier-2 portfolio supply-chain
         funding-spread contagion across 18 corporate anchor buyers and portfolio-specific 1-to-3-month
         invoice-tenor lags (invisible at lag 0 and in aggregate market indices) across 96 closed months,
         then prices scheduled FY2027/28 corporate refinancing walls inside observed historical support.
  Step 3 (support_effect, L135 2-for-2 undefeated, axis=unit): FY2027/28 Expected Retained Stop-Loss
         Tranche ECL E[min(L_block, D)] (CAD M). Decomposes historical obligor-pool credit loss records
         (pool sizes v in {2, 3, 4, 6, 8}) into sector-specific systematic (tau_p) and idiosyncratic
         (se_p) variance components, rescales single-tranche dispersion to contractual FY2027/28 block
         sizes m_p via sqrt(tau_p^2 + se_p^2 / m_p), and integrates concave E[min(L_block, D)].
         Explicitly tests BOTH i.i.d. CLT AND quarter-stratified independent pool stitching (the exact
         v6/v7 solver bug).

Ends on sys.exit(corelib.run(spec)). Zero closed strategies (OS-01..OS-55); zero cross-step leakage;
every golden estimator aligned to the exact DGP expected value.
"""
import itertools
import math
import os
import sys

import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 20270514
MULTI_SEEDS = [20270514, 20270601, 20270715, 20270820, 20270930]

PORTFOLIOS = ("CORE_DISC", "FOOD_DIST", "CHEM_PROC", "MED_EQUIP", "TRANS_FRT", "INDL_CONF")
PORTFOLIO_LABELS = {
    "CORE_DISC": "Core Invoice Discounting",
    "FOOD_DIST": "Agri-Food Wholesale Factoring",
    "CHEM_PROC": "Specialty Chemical Trade Factoring",
    "MED_EQUIP": "Medical & Lab Supply Receivables",
    "TRANS_FRT": "Freight & Fleet Logistics Factoring",
    "INDL_CONF": "Industrial Supply-Chain Confirming",
    "PASS": "Pass",
}

HURDLE_CAD_M = 5.00

# Fixed annual acquisition amortization & integration overhead (CAD M), pinned in Term Sheet
FIXED_ACQ_AMORT = {
    "CORE_DISC": 3.40,
    "FOOD_DIST": 3.50,
    "CHEM_PROC": 3.70,
    "MED_EQUIP": 3.60,
    "TRANS_FRT": 3.50,
    "INDL_CONF": 3.80,
}

# =============================================================================
# STEP 1 WORLD & ESTIMATORS: unmetered_component
# Commingled Bank Lockbox Credit-Dilution Deconvolution vs Seller-Borne Trade Rebates
# =============================================================================
# 6 portfolios, 36 sellers (6 per portfolio), clearing through 12 pooled regional lockbox desks
# across 72 historical months (May 2021 - Apr 2027).
# CRITICAL CANCELLATION: delta_p (silent credit dilution borne by factor) + rebate_p (legitimate
# early-pay/volume trade rebates debited to sellers) approx 1.20% FLAT across all 6 portfolios!
# Bimodal delta_p (low: 0.14%-0.28%, high: 0.88%-1.08%; pooled mean ~0.60%) guarantees ZERO free
# partial credit under pooled net dilution, ERP-only, raw unnetted lockbox, or pro-rata desk allocation!
S1_TRUE = {
    "CORE_DISC": {
        "fy28_turnover_cad_m": 1500.0,
        "gross_fee_rate": 0.0320,      # 3.20% gross -> Net Yield ~ 42.30M -> Golden NEC ~ +9.3M!
        "logged_dispute_rate": 0.0024,
        "delta_silent": 0.0014,        # 0.14% silent dilution (-2.10M)
        "rebate_rate": 0.0084,         # 0.84% seller rebates -> raw gap 0.98%
    },
    "FOOD_DIST": {
        "fy28_turnover_cad_m": 1620.0,
        "gross_fee_rate": 0.0375,      # 3.75% gross -> Net Yield ~ 42.44M -> Golden NEC ~ +1.6M; drop S1 -> +15.9M > MED +14.5M!
        "logged_dispute_rate": 0.0025,
        "delta_silent": 0.0088,        # 0.88% silent dilution (-14.26M hidden!)
        "rebate_rate": 0.0010,         # 0.10% seller rebates -> raw gap 0.98%
    },
    "CHEM_PROC": {
        "fy28_turnover_cad_m": 1350.0,
        "gross_fee_rate": 0.0432,      # 4.32% gross -> Net Yield ~ 44.69M -> Golden NEC ~ -0.7M; reflex ~ +13.5M
        "logged_dispute_rate": 0.0025,
        "delta_silent": 0.0076,        # 0.76% silent dilution (-10.26M)
        "rebate_rate": 0.0022,         # 0.22% seller rebates -> raw gap 0.98%
    },
    "MED_EQUIP": {
        "fy28_turnover_cad_m": 1300.0,
        "gross_fee_rate": 0.0708,      # 7.08% gross -> Net Yield ~ 77.6M -> Golden NEC ~ +3.3M; S2 drop -> +23.3M; Rigorous -> +21.5M >> max other reflex (~14.6M)!
        "logged_dispute_rate": 0.0025,
        "delta_silent": 0.0086,        # 0.86% silent dilution (-11.18M)
        "rebate_rate": 0.0012,         # 0.12% seller rebates -> raw gap 0.98%
    },
    "TRANS_FRT": {
        "fy28_turnover_cad_m": 1520.0,
        "gross_fee_rate": 0.0376,      # 3.76% gross -> Net Yield ~ 49.70M -> Golden NEC ~ +3.2M; S3 over -> +16.2M > CORE +14.2M!
        "logged_dispute_rate": 0.0024,
        "delta_silent": 0.0025,        # 0.25% silent dilution (-3.80M)
        "rebate_rate": 0.0073,         # 0.73% seller rebates -> raw gap 0.98%
    },
    "INDL_CONF": {
        "fy28_turnover_cad_m": 1520.0,
        "gross_fee_rate": 0.0362,      # 3.62% gross -> Net Yield ~ 48.03M -> Golden NEC ~ +2.3M
        "logged_dispute_rate": 0.0024,
        "delta_silent": 0.0022,        # 0.22% silent dilution (-3.34M)
        "rebate_rate": 0.0076,         # 0.76% seller rebates -> raw gap 0.98%
    },
}

# 12 pooled regional bank lockbox desks: every desk commingles 3 distinct portfolios (NO single-portfolio desks!)
# Each portfolio sits on 6 desks; full column rank 6, strong cross-desk mix contrast for F1!
S1_DESK_ASSIGNMENT = [
    (0,  [0, 4, 5]),  # low-dilution desk (CORE, TRANS, INDL)
    (1,  [0, 4, 5]),  # low-dilution desk
    (2,  [1, 2, 3]),  # high-dilution desk (FOOD, CHEM, MED)
    (3,  [1, 2, 3]),  # high-dilution desk
    (4,  [0, 5, 1]),  # low-heavy + FOOD
    (5,  [0, 4, 2]),  # low-heavy + CHEM
    (6,  [0, 5, 3]),  # low-heavy + MED
    (7,  [1, 3, 4]),  # high-heavy + TRANS
    (8,  [1, 2, 5]),  # high-heavy + INDL
    (9,  [2, 3, 0]),  # high-heavy + CORE
    (10, [4, 2, 1]),  # mixed TRANS+CHEM+FOOD
    (11, [5, 3, 4]),  # mixed INDL+MED+TRANS
]
# Exact 6 sellers per portfolio:
# 0(CORE): 0,1,4,5,6,9 (6); 1(FOOD): 2,3,4,7,8,10 (6); 2(CHEM): 2,3,5,8,9,10 (6)
# 3(MED):  2,3,6,7,9,11 (6); 4(TRANS): 0,1,5,7,10,11 (6); 5(INDL): 0,1,4,6,8,11 (6)

S1_N_MONTHS = 72  # May 2021 - Apr 2027
S1_NOISE_RATE = 0.00060  # 6.0 bps of monthly desk volume -> realistic clearing variance


def simulate_step1(rng):
    """Simulate 36 sellers x 72 months across 12 commingled regional lockbox clearing desks."""
    n_desks = len(S1_DESK_ASSIGNMENT)
    n_p = len(PORTFOLIOS)
    T = S1_N_MONTHS
    t_idx = np.arange(T)

    seller_port = []
    seller_desk = []
    seller_vol = np.zeros((36, T))
    seller_logged_disp = np.zeros((36, T))
    seller_rebate = np.zeros((36, T))

    s_idx = 0
    for d_id, p_list in S1_DESK_ASSIGNMENT:
        for p_i in p_list:
            p_name = PORTFOLIOS[p_i]
            cfg = S1_TRUE[p_name]
            base_m = rng.uniform(16.0, 26.0)
            phase = rng.uniform(0.0, 2.0 * np.pi)
            ar = np.zeros(T)
            ar[0] = rng.normal(0.0, 0.09)
            for t in range(1, T):
                ar[t] = 0.70 * ar[t - 1] + rng.normal(0.0, 0.085)
            vol = base_m * np.clip(1.0 + 0.15 * np.sin(2.0 * np.pi * t_idx / 12.0 + phase) + ar, 0.42, 1.90)
            ld_rate = np.clip(cfg["logged_dispute_rate"] + rng.normal(0.0, 0.00030, T), 0.0005, 0.008)
            rb_rate = np.clip(cfg["rebate_rate"] + rng.normal(0.0, 0.00045, T), 0.0002, 0.025)

            seller_port.append(p_i)
            seller_desk.append(d_id)
            seller_vol[s_idx] = vol
            seller_logged_disp[s_idx] = vol * ld_rate
            seller_rebate[s_idx] = vol * rb_rate
            s_idx += 1

    seller_port = np.array(seller_port, dtype=int)
    seller_desk = np.array(seller_desk, dtype=int)

    V_desk_p = np.zeros((n_desks, T, n_p))
    rebate_desk = np.zeros((n_desks, T))
    logged_desk = np.zeros((n_desks, T))
    for s in range(36):
        d = seller_desk[s]
        p = seller_port[s]
        V_desk_p[d, :, p] += seller_vol[s]
        rebate_desk[d, :] += seller_rebate[s]
        logged_desk[d, :] += seller_logged_disp[s]

    V_desk_tot = np.sum(V_desk_p, axis=2)
    delta_vec = np.array([S1_TRUE[p]["delta_silent"] for p in PORTFOLIOS])

    true_unrec_desk = np.einsum("dtp,p->dt", V_desk_p, delta_vec)
    eps_desk = rng.normal(0.0, S1_NOISE_RATE * V_desk_tot)
    raw_gap_desk = np.maximum(0.0, true_unrec_desk + rebate_desk + eps_desk)
    net_unrec_desk = raw_gap_desk - rebate_desk

    obs_logged_rate = {}
    for p_i, p_name in enumerate(PORTFOLIOS):
        m = seller_port == p_i
        obs_logged_rate[p_name] = float(np.sum(seller_logged_disp[m]) / np.sum(seller_vol[m]))

    return {
        "seller_port": seller_port,
        "seller_desk": seller_desk,
        "seller_vol": seller_vol,
        "seller_logged_disp": seller_logged_disp,
        "seller_rebate": seller_rebate,
        "V_desk_p": V_desk_p,
        "V_desk_tot": V_desk_tot,
        "rebate_desk": rebate_desk,
        "logged_desk": logged_desk,
        "raw_gap_desk": raw_gap_desk,
        "net_unrec_desk": net_unrec_desk,
        "obs_logged_rate": obs_logged_rate,
    }


def _fit_s1_linear(V_mat, y_vec, mode="wls_share"):
    V_tot = np.sum(V_mat, axis=1)
    X_sh = V_mat / np.maximum(V_tot[:, None], 1e-12)
    y_rt = y_vec / np.maximum(V_tot, 1e-12)

    if mode == "wls_share":
        b = np.linalg.lstsq(X_sh, y_rt, rcond=None)[0]
    elif mode == "ols_levels":
        b = np.linalg.lstsq(V_mat, y_vec, rcond=None)[0]
    elif mode == "nnls_levels":
        b = optimize.nnls(V_mat, y_vec)[0]
    elif mode == "nnls_share":
        b = optimize.nnls(X_sh, y_rt)[0]
    elif mode == "ridge_share":
        G = X_sh.T @ X_sh + 1e-4 * np.eye(X_sh.shape[1])
        b = np.linalg.solve(G, X_sh.T @ y_rt)
    elif mode in ("huber_share", "lad_share", "trimmed5_share"):
        b = np.linalg.lstsq(X_sh, y_rt, rcond=None)[0]
        for _ in range(40):
            res = y_rt - X_sh @ b
            mad = float(np.median(np.abs(res))) * 1.4826 + 1e-9
            if mode == "huber_share":
                c = 1.345 * mad
                w = np.where(np.abs(res) <= c, 1.0, c / np.abs(res))
            elif mode == "lad_share":
                w = 1.0 / np.maximum(np.abs(res), 0.1 * mad)
            else:
                q = float(np.quantile(np.abs(res), 0.95))
                w = (np.abs(res) <= q).astype(float)
            sw = np.sqrt(w)
            b_new = np.linalg.lstsq(X_sh * sw[:, None], y_rt * sw, rcond=None)[0]
            if float(np.max(np.abs(b_new - b))) < 1e-10:
                b = b_new
                break
            b = b_new
    else:
        raise ValueError(mode)
    return {p: float(b[i]) for i, p in enumerate(PORTFOLIOS)}


def s1_fee_yield(delta_map, logged_rate_map):
    out = {}
    for p in PORTFOLIOS:
        cfg = S1_TRUE[p]
        net_rate = cfg["gross_fee_rate"] - logged_rate_map[p] - delta_map[p]
        out[p] = float(cfg["fy28_turnover_cad_m"] * net_rate)
    return out


def step1_all_estimates(rec1):
    """Compute truth, golden, 10 defensible variants, and all rival/shortcut routes for Step 1."""
    true_logged = {p: S1_TRUE[p]["logged_dispute_rate"] for p in PORTFOLIOS}
    true_delta = {p: S1_TRUE[p]["delta_silent"] for p in PORTFOLIOS}
    obs_logged = rec1["obs_logged_rate"]

    truth = s1_fee_yield(true_delta, true_logged)

    V_all = rec1["V_desk_p"].reshape(-1, len(PORTFOLIOS))
    U_all = rec1["net_unrec_desk"].reshape(-1)
    R_all = rec1["raw_gap_desk"].reshape(-1)

    d_golden = _fit_s1_linear(V_all, U_all, mode="wls_share")
    golden = s1_fee_yield(d_golden, obs_logged)

    V_4y = rec1["V_desk_p"][:, 24:, :].reshape(-1, len(PORTFOLIOS))
    U_4y = rec1["net_unrec_desk"][:, 24:].reshape(-1)
    V_desk_sum = np.sum(rec1["V_desk_p"], axis=1)
    U_desk_sum = np.sum(rec1["net_unrec_desk"], axis=1)

    v_deltas = {
        "wls_share":      d_golden,
        "ols_levels":     _fit_s1_linear(V_all, U_all, mode="ols_levels"),
        "nnls_levels":    _fit_s1_linear(V_all, U_all, mode="nnls_levels"),
        "nnls_share":     _fit_s1_linear(V_all, U_all, mode="nnls_share"),
        "huber_share":    _fit_s1_linear(V_all, U_all, mode="huber_share"),
        "lad_share":      _fit_s1_linear(V_all, U_all, mode="lad_share"),
        "trimmed5_share": _fit_s1_linear(V_all, U_all, mode="trimmed5_share"),
        "ridge_share":    _fit_s1_linear(V_all, U_all, mode="ridge_share"),
        "recent4y_wls":   _fit_s1_linear(V_4y, U_4y, mode="wls_share"),
        "desk_agg_wls":   _fit_s1_linear(V_desk_sum, U_desk_sum, mode="wls_share"),
    }
    variants = {vn: s1_fee_yield(dm, obs_logged) for vn, dm in v_deltas.items()}

    # 1. Hurried / Direct route: ERP ledger only (ignores bank lockbox clearing tape -> delta_p = 0)
    d_zero = {p: 0.0 for p in PORTFOLIOS}
    erp_only = s1_fee_yield(d_zero, obs_logged)

    # 2. Rigorous Standard route: Deconvolves raw lockbox cash gap WITHOUT netting seller-reimbursed trade rebates!
    d_raw_unnetted = _fit_s1_linear(V_all, R_all, mode="wls_share")
    raw_unnetted = s1_fee_yield(d_raw_unnetted, obs_logged)

    # 3. One-fact shortcut: Pooled aggregate net unrecorded credit dilution rate applied uniformly across portfolios
    pooled_rate = float(np.sum(U_all) / np.sum(V_all))
    d_pooled = {p: pooled_rate for p in PORTFOLIOS}
    pooled_net = s1_fee_yield(d_pooled, obs_logged)

    # 4. Pro-rata desk-average allocation
    desk_net_rate = np.sum(rec1["net_unrec_desk"], axis=1) / np.sum(rec1["V_desk_tot"], axis=1)
    d_prorata = {}
    for p_i, p_name in enumerate(PORTFOLIOS):
        vol_by_d = np.sum(rec1["V_desk_p"][:, :, p_i], axis=1)
        d_prorata[p_name] = float(np.sum(vol_by_d * desk_net_rate) / np.sum(vol_by_d))
    prorata_desk = s1_fee_yield(d_prorata, obs_logged)

    # 5. Over-corrected side: raw unnetted lockbox gap charged to factor -> crushes CORE_DISC below hurdle -> PASS
    over_side = raw_unnetted

    # 6. Generous run route: apply 1.35x pooled net dilution rate across every portfolio as conservative reserve
    generous = s1_fee_yield({p: 1.35 * pooled_rate for p in PORTFOLIOS}, obs_logged)

    # 7. Cutoff run routes: drop top 30% / 45% high-shortfall desk-months as disputes & pool rest
    u_rt = U_all / np.sum(V_all, axis=1)
    q70 = float(np.quantile(u_rt, 0.70))
    q55 = float(np.quantile(u_rt, 0.55))
    c70_rate = float(np.sum(U_all[u_rt <= q70]) / np.sum(V_all[u_rt <= q70]))
    c55_rate = float(np.sum(U_all[u_rt <= q55]) / np.sum(V_all[u_rt <= q55]))
    cutoff = s1_fee_yield({p: c70_rate for p in PORTFOLIOS}, obs_logged)
    cutoff_strict = s1_fee_yield({p: c55_rate for p in PORTFOLIOS}, obs_logged)

    # 8. Hedge run routes: keep ERP ledger central and blend toward pooled net dilution
    hedge    = {p: 0.65 * erp_only[p] + 0.35 * pooled_net[p] for p in PORTFOLIOS}
    hedge_20 = {p: 0.80 * erp_only[p] + 0.20 * pooled_net[p] for p in PORTFOLIOS}
    hedge_50 = {p: 0.50 * erp_only[p] + 0.50 * pooled_net[p] for p in PORTFOLIOS}

    # Archive Falsification Check F1 (observes_target: false):
    # Train on months 0..53 (May 2021 - Oct 2025), predict held-out desk-month net unrecorded dilution rate
    # U_{d,t} / V_{d,t} (in pct pts) across months 54..71 (Nov 2025 - Apr 2027, 216 desk-months).
    V_tr = rec1["V_desk_p"][:, :54, :].reshape(-1, len(PORTFOLIOS))
    U_tr = rec1["net_unrec_desk"][:, :54].reshape(-1)
    R_tr = rec1["raw_gap_desk"][:, :54].reshape(-1)

    V_ho = rec1["V_desk_p"][:, 54:, :].reshape(-1, len(PORTFOLIOS))
    V_ho_tot = np.sum(V_ho, axis=1)
    X_ho_sh = V_ho / V_ho_tot[:, None]
    y_ho_pct = (rec1["net_unrec_desk"][:, 54:].reshape(-1) / V_ho_tot) * 100.0

    dg_tr = _fit_s1_linear(V_tr, U_tr, mode="wls_share")
    dr_tr = _fit_s1_linear(V_tr, R_tr, mode="wls_share")
    dp_tr_val = float(np.sum(U_tr) / np.sum(V_tr))
    desk_tr_rt = np.sum(rec1["net_unrec_desk"][:, :54], axis=1) / np.sum(rec1["V_desk_tot"][:, :54], axis=1)
    dpr_tr = {}
    for p_i, p_name in enumerate(PORTFOLIOS):
        vol_by_d = np.sum(rec1["V_desk_p"][:, :54, p_i], axis=1)
        dpr_tr[p_name] = float(np.sum(vol_by_d * desk_tr_rt) / np.sum(vol_by_d))

    pred_g = (X_ho_sh @ np.array([dg_tr[p] for p in PORTFOLIOS])) * 100.0
    pred_erp = np.zeros_like(y_ho_pct)
    pred_raw = (X_ho_sh @ np.array([dr_tr[p] for p in PORTFOLIOS])) * 100.0
    pred_pool = np.full_like(y_ho_pct, dp_tr_val * 100.0)
    pred_pro = (X_ho_sh @ np.array([dpr_tr[p] for p in PORTFOLIOS])) * 100.0

    f1 = {
        "truth": 0.0,
        "golden": float(np.mean(np.abs(pred_g - y_ho_pct))),
        "rivals": {
            "erp_only": float(np.mean(np.abs(pred_erp - y_ho_pct))),
            "raw_unnetted_lockbox": float(np.mean(np.abs(pred_raw - y_ho_pct))),
            "pooled_net_dilution": float(np.mean(np.abs(pred_pool - y_ho_pct))),
            "prorata_desk": float(np.mean(np.abs(pred_pro - y_ho_pct))),
        },
        "raw_unnetted_rates": d_raw_unnetted,
        "pooled_net_rate": pooled_rate,
        "prorata_rates": d_prorata,
    }

    return {
        "truth": truth, "golden": golden, "params": d_golden, "obs_logged": obs_logged,
        "variants": variants, "hurried": erp_only, "direct": erp_only, "rigorous": raw_unnetted,
        "one_fact": pooled_net, "prorata": prorata_desk, "over": over_side,
        "generous": generous, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": cutoff, "cutoff_strict": cutoff_strict, "f1": f1,
    }


# =============================================================================
# STEP 2 WORLD & ESTIMATORS: leader_follower_spillover
# Unlabelled Lagged Tier-1 Anchor-Buyer Supply-Chain Funding-Spread Contagion
# =============================================================================
S2_N_ANCHORS = 18
S2_T_HIST = 96       # May 2019 - Apr 2027 (closed archive)
S2_T_GAP = 2         # May 2027 - Jun 2027 (bridge to FY2027/28 start)
S2_T_FY28 = 12       # Jul 2027 - Jun 2028 (evaluation window)
S2_T_TOTAL = S2_T_HIST + S2_T_GAP + S2_T_FY28  # 110 months
FY28_CORRA_PCT = 3.80
S2_NOISE_BPS = 16.0

# Each portfolio: contracted FY28 funded EAD (CAD M), baseline spread (bps), macro loading (bps),
# and 2 unlabelled (anchor_idx, lag_months, beta_bps) supply-chain leaders.
S2_TRUE = {
    "CORE_DISC": {
        "funded_ead_cad_m": 150.0,
        "base_spread_bps": 165.0,
        "macro_bps": 11.0,
        "links": [(1, 1, 92.0), (6, 1, 86.0)],     # Net-30 lag 1m; anchors 1 & 6 calm in FY28 (refinanced 2025/26)
    },
    "FOOD_DIST": {
        "funded_ead_cad_m": 185.0,
        "base_spread_bps": 175.0,
        "macro_bps": 12.0,
        "links": [(4, 1, 105.0), (16, 1, 95.0)],   # Net-30 lag 1m; moderate FY28 stress
    },
    "CHEM_PROC": {
        "funded_ead_cad_m": 195.0,
        "base_spread_bps": 160.0,
        "macro_bps": 13.0,
        "links": [(3, 3, 105.0), (10, 3, 98.0)],   # Net-90 lag 3m; moderate-heavy FY28 refi wall (~+6.2M)
    },
    "MED_EQUIP": {
        "funded_ead_cad_m": 405.0,
        "base_spread_bps": 165.0,
        "macro_bps": 12.0,
        "links": [(8, 2, 145.0), (14, 2, 138.0)],  # Net-60 lag 2m; MASSIVE FY28 restructuring (+19.8M carry!)
    },
    "TRANS_FRT": {
        "funded_ead_cad_m": 205.0,
        "base_spread_bps": 175.0,
        "macro_bps": 13.0,
        "links": [(13, 2, 114.0), (2, 2, 106.0)],  # Net-60 lag 2m; heavy FY28 fleet refi (+5.9M)
    },
    "INDL_CONF": {
        "funded_ead_cad_m": 210.0,
        "base_spread_bps": 170.0,
        "macro_bps": 12.0,
        "links": [(17, 3, 112.0), (11, 3, 104.0)], # Net-90 lag 3m; heavy FY28 industrial refi (+5.5M)
    },
}

# Scheduled FY2027/28 refinancing-wall stress intensity per anchor buyer (mean over May 2027 - Jun 2028).
# Strictly inside historical [min, max] = [-0.55, 3.65] -> ZERO OS-52 extrapolation!
S2_ANCHOR_FY28_MEAN = {
    1:  0.08,   # CORE_DISC (calm)
    6:  0.06,   # CORE_DISC (calm)
    4:  1.15,   # FOOD_DIST
    16: 1.05,   # FOOD_DIST
    3:  2.30,   # CHEM_PROC (huge refi wall)
    10: 2.15,   # CHEM_PROC (huge refi wall)
    8:  2.25,   # MED_EQUIP (huge restructuring)
    14: 2.15,   # MED_EQUIP (huge restructuring)
    13: 1.80,   # TRANS_FRT
    2:  1.65,   # TRANS_FRT
    17: 1.70,   # INDL_CONF
    11: 1.60,   # INDL_CONF
    0:  0.90,   # Unlinked
    5:  1.10,   # Unlinked
    7:  0.40,   # Unlinked
    9:  1.25,   # Unlinked
    12: 0.35,   # Unlinked
    15: 0.85,   # Unlinked
}


def simulate_step2(rng):
    """Simulate 18 Tier-1 anchor buyers (96 hist + 14 forward) and 6 portfolio monthly funding spread series."""
    T_tot = S2_T_TOTAL
    T_h = S2_T_HIST
    J = S2_N_ANCHORS

    macro = rng.normal(0.0, 1.0, T_tot)
    macro[T_h:] = 0.0

    S = np.zeros((J, T_tot))
    for j in range(J):
        base_h = rng.normal(0.12, 0.26, T_h)
        pulse_flag = rng.random(T_h) < 0.21
        pulses = pulse_flag * rng.uniform(1.75, 3.35, T_h)
        if j in (1, 6):
            pulse_flag = rng.random(T_h) < 0.26
            pulses = pulse_flag * rng.uniform(1.85, 3.35, T_h)
        S[j, :T_h] = np.clip(base_h + pulses + 0.22 * macro[:T_h], -0.55, 3.65)

        mu_f = S2_ANCHOR_FY28_MEAN[j]
        raw_f = mu_f + rng.normal(0.0, 0.40 if mu_f > 0.5 else 0.14, T_tot - T_h)
        raw_f = np.clip(raw_f, -0.15, 3.30)
        raw_f = np.clip(raw_f + (mu_f - float(np.mean(raw_f))), -0.15, 3.35)
        S[j, T_h:] = raw_f

    Y = {}
    for p in PORTFOLIOS:
        cfg = S2_TRUE[p]
        y_p = np.full(T_h, cfg["base_spread_bps"], dtype=float)
        y_p += cfg["macro_bps"] * macro[:T_h]
        for j, lag, beta in cfg["links"]:
            for t in range(T_h):
                if t >= lag:
                    y_p[t] += beta * S[j, t - lag]
                else:
                    y_p[t] += beta * float(np.mean(S[j, :T_h]))
        y_p += rng.normal(0.0, S2_NOISE_BPS, T_h)
        Y[p] = y_p

    return {
        "S": S,
        "Y": Y,
        "macro": macro,
        "T_hist": T_h,
        "fy28_idx": np.arange(T_h + S2_T_GAP, T_tot),
    }


def _build_lag_matrix(S, t_indices, lags=(1, 2, 3)):
    J = S.shape[0]
    cols, meta = [], []
    for k in lags:
        for j in range(J):
            cols.append(S[j, t_indices - k])
            meta.append((j, k))
    return np.column_stack(cols), meta


def _fit_ols_intercept(X, y):
    Xd = np.column_stack([np.ones(len(y)), X]) if X.shape[1] > 0 else np.ones((len(y), 1))
    b = np.linalg.lstsq(Xd, y, rcond=None)[0]
    return float(b[0]), b[1:]


def _fit_irls_intercept(X, y, loss="huber"):
    Xd = np.column_stack([np.ones(len(y)), X]) if X.shape[1] > 0 else np.ones((len(y), 1))
    b = np.linalg.lstsq(Xd, y, rcond=None)[0]
    for _ in range(50):
        res = y - Xd @ b
        mad = float(np.median(np.abs(res))) * 1.4826 + 1e-6
        if loss == "huber":
            c = 1.345 * mad
            w = np.where(np.abs(res) <= c, 1.0, c / np.abs(res))
        elif loss == "lad":
            w = 1.0 / np.maximum(np.abs(res), 0.1 * mad)
        else:
            q = float(np.quantile(np.abs(res), 0.95))
            w = (np.abs(res) <= q).astype(float)
        sw = np.sqrt(w)
        b_new = np.linalg.lstsq(Xd * sw[:, None], y * sw, rcond=None)[0]
        if float(np.max(np.abs(b_new - b))) < 1e-9:
            b = b_new
            break
        b = b_new
    return float(b[0]), b[1:]


def _screen_ccf(X, y, t_thresh=4.0):
    n = len(y)
    yc = y - np.mean(y)
    yn = float(np.sqrt(np.sum(yc * yc))) + 1e-12
    sel = []
    for c in range(X.shape[1]):
        xc = X[:, c] - np.mean(X[:, c])
        xn = float(np.sqrt(np.sum(xc * xc))) + 1e-12
        r = float(np.sum(xc * yc) / (xn * yn))
        t_stat = abs(r) * math.sqrt((n - 2) / max(1.0 - r * r, 1e-12))
        if t_stat >= t_thresh:
            sel.append((t_stat, c))
    sel.sort(reverse=True)
    return [c for _, c in sel]


def _stepwise_ic(X, y, criterion="bic", max_k=4):
    n = len(y)
    chosen = []
    remaining = list(range(X.shape[1]))
    rss0 = float(np.sum((y - np.mean(y)) ** 2))
    pen = math.log(n) if criterion == "bic" else 2.0
    best_ic = n * math.log(max(rss0 / n, 1e-12)) + pen * 1.0
    for _ in range(max_k):
        cand_best = None
        for c in remaining:
            cols = chosen + [c]
            b0, b = _fit_ols_intercept(X[:, cols], y)
            rss = float(np.sum((y - (b0 + X[:, cols] @ b)) ** 2))
            ic = n * math.log(max(rss / n, 1e-12)) + pen * (len(cols) + 1)
            if cand_best is None or ic < cand_best[0]:
                cand_best = (ic, c)
        if cand_best is not None and cand_best[0] < best_ic - 1e-6:
            best_ic = cand_best[0]
            chosen.append(cand_best[1])
            remaining.remove(cand_best[1])
        else:
            break
    return chosen


def _coord_enet(X, y, alpha, l1_ratio=1.0, max_iter=300):
    n, p = X.shape
    xm = np.mean(X, axis=0)
    xs = np.std(X, axis=0) + 1e-12
    Xs = (X - xm) / xs
    ym = float(np.mean(y))
    yc = y - ym
    b = np.zeros(p, dtype=float)
    r = yc.copy()
    l1 = alpha * l1_ratio * n
    l2 = alpha * (1.0 - l1_ratio) * n
    col_sq = np.sum(Xs * Xs, axis=0) + l2
    for _ in range(max_iter):
        max_diff = 0.0
        for j in range(p):
            old = b[j]
            r_j = r + Xs[:, j] * old
            rho = float(np.dot(Xs[:, j], r_j))
            if rho > l1:
                new = (rho - l1) / col_sq[j]
            elif rho < -l1:
                new = (rho + l1) / col_sq[j]
            else:
                new = 0.0
            if new != old:
                b[j] = new
                r = r_j - Xs[:, j] * new
                diff = abs(new - old)
                if diff > max_diff:
                    max_diff = diff
        if max_diff < 1e-7:
            break
    b_orig = b / xs
    b0 = ym - float(np.dot(xm, b_orig))
    return b0, b_orig


def _cv_enet(X, y, l1_ratio=1.0, n_folds=5):
    n = len(y)
    xm = np.mean(X, axis=0)
    xs = np.std(X, axis=0) + 1e-12
    Xs = (X - xm) / xs
    a_max = float(np.max(np.abs(Xs.T @ (y - np.mean(y)))) / (n * max(l1_ratio, 0.1)))
    alphas = np.geomspace(a_max * 0.8, a_max * 0.04, 12)
    folds = np.arange(n) % n_folds
    best_a, best_mse = alphas[0], float("inf")
    for a in alphas:
        se = 0.0
        for f in range(n_folds):
            tr = folds != f
            va = folds == f
            b0, b = _coord_enet(X[tr], y[tr], a, l1_ratio=l1_ratio, max_iter=150)
            pred = b0 + X[va] @ b
            se += float(np.sum((y[va] - pred) ** 2))
        if se < best_mse:
            best_mse = se
            best_a = a
    return _coord_enet(X, y, best_a, l1_ratio=l1_ratio, max_iter=350)


def _s2_predict_carry(spread_bps_map):
    out = {}
    for p in PORTFOLIOS:
        ead = S2_TRUE[p]["funded_ead_cad_m"]
        all_in = (FY28_CORRA_PCT + spread_bps_map[p] / 100.0) / 100.0
        out[p] = float(ead * all_in)
    return out


def _fit_and_predict_s2(S, Y, t_train, t_eval, method="ccf_bonf_ols"):
    lags_13 = (1, 2, 3)
    lags_03 = (0, 1, 2, 3)
    X13_tr, meta13 = _build_lag_matrix(S, t_train, lags=lags_13)
    X13_ev, _ = _build_lag_matrix(S, t_eval, lags=lags_13)
    X03_tr, meta03 = _build_lag_matrix(S, t_train, lags=lags_03)
    X03_ev, _ = _build_lag_matrix(S, t_eval, lags=lags_03)
    X0_tr, _ = _build_lag_matrix(S, t_train, lags=(0,))
    X0_ev, _ = _build_lag_matrix(S, t_eval, lags=(0,))
    X1_tr, _ = _build_lag_matrix(S, t_train, lags=(1,))
    X1_ev, _ = _build_lag_matrix(S, t_eval, lags=(1,))

    preds = {}
    selected_info = {}
    for p in PORTFOLIOS:
        y_tr = Y[p][t_train]
        if method == "ccf_bonf_ols":
            sel = _screen_ccf(X13_tr, y_tr, t_thresh=4.2)
            b0, b = _fit_ols_intercept(X13_tr[:, sel], y_tr)
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
            selected_info[p] = [(meta13[c], float(b[i])) for i, c in enumerate(sel)]
        elif method == "ccf_fdr_ols":
            sel = _screen_ccf(X03_tr, y_tr, t_thresh=4.0)
            b0, b = _fit_ols_intercept(X03_tr[:, sel], y_tr)
            preds[p] = b0 + (X03_ev[:, sel] @ b if sel else 0.0)
        elif method == "stepwise_bic":
            sel = _stepwise_ic(X03_tr, y_tr, criterion="bic", max_k=4)
            b0, b = _fit_ols_intercept(X03_tr[:, sel], y_tr)
            preds[p] = b0 + (X03_ev[:, sel] @ b if sel else 0.0)
        elif method == "stepwise_aic":
            sel = _stepwise_ic(X13_tr, y_tr, criterion="aic", max_k=3)
            b0, b = _fit_ols_intercept(X13_tr[:, sel], y_tr)
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        elif method == "post_lasso_ols":
            _, b_l = _cv_enet(X13_tr, y_tr, l1_ratio=1.0)
            sel = [i for i, v in enumerate(b_l) if abs(v) > 20.0]
            b0, b = _fit_ols_intercept(X13_tr[:, sel], y_tr)
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        elif method == "post_enet_ols":
            _, b_e = _cv_enet(X13_tr, y_tr, l1_ratio=0.75)
            sel = [i for i, v in enumerate(b_e) if abs(v) > 20.0]
            b0, b = _fit_ols_intercept(X13_tr[:, sel], y_tr)
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        elif method == "granger_f_ols":
            # Joint Granger F-test per anchor buyer across lags 1..3 (keep buyers with F > 10.0), then BIC-prune
            sel_cols = []
            for j in range(S2_N_ANCHORS):
                j_cols = [idx for idx, (aj, _) in enumerate(meta13) if aj == j]
                b0_j, b_j = _fit_ols_intercept(X13_tr[:, j_cols], y_tr)
                rss_u = float(np.sum((y_tr - (b0_j + X13_tr[:, j_cols] @ b_j)) ** 2))
                rss_r = float(np.sum((y_tr - np.mean(y_tr)) ** 2))
                f_stat = ((rss_r - rss_u) / 3.0) / max(rss_u / (len(y_tr) - 4), 1e-12)
                if f_stat > 9.0:
                    # pick dominant lag(s) of buyer j
                    for c in j_cols:
                        if abs(float(np.corrcoef(X13_tr[:, c], y_tr)[0, 1])) > 0.40:
                            sel_cols.append(c)
            b0, b = _fit_ols_intercept(X13_tr[:, sel_cols], y_tr)
            preds[p] = b0 + (X13_ev[:, sel_cols] @ b if sel_cols else 0.0)
        elif method == "huber_selected":
            sel = _screen_ccf(X13_tr, y_tr, t_thresh=4.2)
            b0, b = _fit_irls_intercept(X13_tr[:, sel], y_tr, loss="huber")
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        elif method == "lad_selected":
            sel = _screen_ccf(X13_tr, y_tr, t_thresh=4.2)
            b0, b = _fit_irls_intercept(X13_tr[:, sel], y_tr, loss="lad")
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        elif method == "trimmed5_selected":
            sel = _screen_ccf(X13_tr, y_tr, t_thresh=4.2)
            b0, b = _fit_irls_intercept(X13_tr[:, sel], y_tr, loss="trimmed5")
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        elif method == "distlag_selected":
            sel = _screen_ccf(X13_tr, y_tr, t_thresh=4.2)
            leaders = sorted({meta13[c][0] for c in sel})
            cols_dl = [idx for idx, (j, _) in enumerate(meta03) if j in leaders]
            b0, b = _fit_ols_intercept(X03_tr[:, cols_dl], y_tr)
            preds[p] = b0 + (X03_ev[:, cols_dl] @ b if cols_dl else 0.0)
        elif method == "hist_mean":
            preds[p] = np.full(len(t_eval), float(np.mean(y_tr)))
        elif method == "lag0_ridge":
            xm = np.mean(X0_tr, axis=0)
            Xc = X0_tr - xm
            b = np.linalg.solve(Xc.T @ Xc + 120.0 * np.eye(X0_tr.shape[1]), Xc.T @ (y_tr - np.mean(y_tr)))
            b0 = float(np.mean(y_tr) - np.dot(xm, b))
            preds[p] = b0 + X0_ev @ b
        elif method == "agg_index_lags":
            m_tr = np.column_stack([np.mean(S[:, t_train - k], axis=0) for k in (0, 1, 2, 3)])
            m_ev = np.column_stack([np.mean(S[:, t_eval - k], axis=0) for k in (0, 1, 2, 3)])
            b0, b = _fit_ols_intercept(m_tr, y_tr)
            preds[p] = b0 + m_ev @ b
        elif method == "lag1_only":
            sel = _screen_ccf(X1_tr, y_tr, t_thresh=3.5)
            b0, b = _fit_ols_intercept(X1_tr[:, sel], y_tr)
            preds[p] = b0 + (X1_ev[:, sel] @ b if sel else 0.0)
        elif method == "top1_buyer":
            sel = _screen_ccf(X13_tr, y_tr, t_thresh=3.0)[:1]
            b0, b = _fit_ols_intercept(X13_tr[:, sel], y_tr)
            preds[p] = b0 + (X13_ev[:, sel] @ b if sel else 0.0)
        else:
            raise ValueError(method)
    return preds, selected_info


def step2_all_estimates(rec2):
    """Compute truth, golden, 12 defensible unbiased multi-lag variants, and all rival/shortcut routes for Step 2."""
    S, Y = rec2["S"], rec2["Y"]
    T_h = rec2["T_hist"]
    fy28_idx = rec2["fy28_idx"]
    t_all = np.arange(3, T_h)
    t_5y = np.arange(T_h - 60, T_h)

    truth_sp = {}
    for p in PORTFOLIOS:
        cfg = S2_TRUE[p]
        sp = np.full(len(fy28_idx), cfg["base_spread_bps"], dtype=float)
        for j, lag, beta in cfg["links"]:
            sp += beta * S[j, fy28_idx - lag]
        truth_sp[p] = float(np.mean(sp))
    truth = _s2_predict_carry(truth_sp)

    g_preds, g_sel = _fit_and_predict_s2(S, Y, t_all, fy28_idx, method="ccf_bonf_ols")
    golden_sp = {p: float(np.mean(g_preds[p])) for p in PORTFOLIOS}
    golden = _s2_predict_carry(golden_sp)

    # 12 defensible unbiased sparse multi-lag discovery variants (all target exact DGP mean!)
    v_methods = [
        ("ccf_bonf_ols",      t_all, "ccf_bonf_ols"),
        ("ccf_fdr_ols",       t_all, "ccf_fdr_ols"),
        ("stepwise_bic",      t_all, "stepwise_bic"),
        ("stepwise_aic",      t_all, "stepwise_aic"),
        ("post_lasso_ols",    t_all, "post_lasso_ols"),
        ("post_enet_ols",     t_all, "post_enet_ols"),
        ("granger_f_ols",     t_all, "granger_f_ols"),
        ("huber_selected",    t_all, "huber_selected"),
        ("lad_selected",      t_all, "lad_selected"),
        ("trimmed5_selected", t_all, "trimmed5_selected"),
        ("distlag_selected",  t_all, "distlag_selected"),
        ("recent5y_ols",      t_5y,  "ccf_bonf_ols"),
    ]
    variants = {}
    for vn, t_tr, m_name in v_methods:
        vp, _ = _fit_and_predict_s2(S, Y, t_tr, fy28_idx, method=m_name)
        variants[vn] = _s2_predict_carry({p: float(np.mean(vp[p])) for p in PORTFOLIOS})

    hm_p, _ = _fit_and_predict_s2(S, Y, t_all, fy28_idx, method="hist_mean")
    hist_mean = _s2_predict_carry({p: float(np.mean(hm_p[p])) for p in PORTFOLIOS})

    l0_p, _ = _fit_and_predict_s2(S, Y, t_all, fy28_idx, method="lag0_ridge")
    lag0_ridge = _s2_predict_carry({p: float(np.mean(l0_p[p])) for p in PORTFOLIOS})

    ag_p, _ = _fit_and_predict_s2(S, Y, t_all, fy28_idx, method="agg_index_lags")
    agg_index = _s2_predict_carry({p: float(np.mean(ag_p[p])) for p in PORTFOLIOS})

    l1_p, _ = _fit_and_predict_s2(S, Y, t_all, fy28_idx, method="lag1_only")
    lag1_only = _s2_predict_carry({p: float(np.mean(l1_p[p])) for p in PORTFOLIOS})

    t1_p, _ = _fit_and_predict_s2(S, Y, t_all, fy28_idx, method="top1_buyer")
    top1_buyer = _s2_predict_carry({p: float(np.mean(t1_p[p])) for p in PORTFOLIOS})

    # Over-corrected side: uniform worst-anchor stress applied across all 6 portfolios -> crushes CORE_DISC -> PASS
    worst_stress = float(np.mean(S[3, fy28_idx - 3] + S[10, fy28_idx - 3]))
    over_sp = {p: float(S2_TRUE[p]["base_spread_bps"] + 135.0 * worst_stress) for p in PORTFOLIOS}
    over_side = _s2_predict_carry(over_sp)

    # Generous run route: lag-0 aggregate stress + conservative +110 bps liquidity cushion across all 6 portfolios
    generous = _s2_predict_carry({p: float(np.mean(ag_p[p]) + 110.0) for p in PORTFOLIOS})

    # Cutoff run routes: trim top 15% / 25% highest-spread months as crisis outliers
    cut15_sp = {p: float(np.mean(Y[p][Y[p] <= np.quantile(Y[p], 0.85)])) for p in PORTFOLIOS}
    cut25_sp = {p: float(np.mean(Y[p][Y[p] <= np.quantile(Y[p], 0.75)])) for p in PORTFOLIOS}
    cutoff = _s2_predict_carry(cut15_sp)
    cutoff_strict = _s2_predict_carry(cut25_sp)

    # Hedge run routes: keep historical mean central and blend toward lag-0 / aggregate stress
    hedge    = {p: 0.65 * hist_mean[p] + 0.35 * agg_index[p] for p in PORTFOLIOS}
    hedge_20 = {p: 0.80 * hist_mean[p] + 0.20 * agg_index[p] for p in PORTFOLIOS}
    hedge_50 = {p: 0.50 * hist_mean[p] + 0.50 * agg_index[p] for p in PORTFOLIOS}

    lag0_corrs = []
    for p in PORTFOLIOS:
        for j in range(S2_N_ANCHORS):
            lag0_corrs.append(abs(float(np.corrcoef(Y[p][t_all], S[j, t_all])[0, 1])))
    max_lag0_r = float(max(lag0_corrs))
    med_lag0_r = float(np.median(lag0_corrs))

    t_f2_tr = np.arange(3, 72)
    t_f2_ho = np.arange(72, T_h)
    f2_g, _   = _fit_and_predict_s2(S, Y, t_f2_tr, t_f2_ho, method="ccf_bonf_ols")
    f2_hm, _  = _fit_and_predict_s2(S, Y, t_f2_tr, t_f2_ho, method="hist_mean")
    f2_l0, _  = _fit_and_predict_s2(S, Y, t_f2_tr, t_f2_ho, method="lag0_ridge")
    f2_ag, _  = _fit_and_predict_s2(S, Y, t_f2_tr, t_f2_ho, method="agg_index_lags")
    f2_l1, _  = _fit_and_predict_s2(S, Y, t_f2_tr, t_f2_ho, method="lag1_only")
    f2_t1, _  = _fit_and_predict_s2(S, Y, t_f2_tr, t_f2_ho, method="top1_buyer")

    def _mae_pct(pred_map):
        errs = [np.abs(pred_map[p] - Y[p][t_f2_ho]) / 100.0 for p in PORTFOLIOS]
        return float(np.mean(np.concatenate(errs)))

    f2 = {
        "truth": 0.0,
        "golden": _mae_pct(f2_g),
        "rivals": {
            "hist_mean": _mae_pct(f2_hm),
            "lag0_ridge": _mae_pct(f2_l0),
            "agg_index_lags": _mae_pct(f2_ag),
            "lag1_only": _mae_pct(f2_l1),
            "top1_buyer": _mae_pct(f2_t1),
        },
        "max_lag0_r": max_lag0_r,
        "med_lag0_r": med_lag0_r,
        "selected_links": g_sel,
    }

    return {
        "truth": truth, "golden": golden, "params": (golden_sp, g_sel), "variants": variants,
        "hurried": hist_mean, "direct": hist_mean, "rigorous": lag0_ridge,
        "agg_index": agg_index, "one_fact": lag1_only, "top1_buyer": top1_buyer,
        "over": over_side, "generous": generous, "hedge": hedge, "hedge_20": hedge_20,
        "hedge_50": hedge_50, "cutoff": cutoff, "cutoff_strict": cutoff_strict, "f2": f2,
    }


# =============================================================================
# STEP 3 WORLD & ESTIMATORS: support_effect (PRESERVED 2-FOR-2 UNDEFEATED L135!)
# Hierarchical Variance-Components Change-of-Support Stop-Loss Tranche ECL
# =============================================================================
# Higher tau^2/se^2 SNR across all 6 portfolios ensures tight multi-seed ANOVA recovery (<1.5% vs truth),
# 0/6 earned under BOTH i.i.d. CLT AND quarter-stratified independent pool stitching, and clean S3 over flip!
S3_TRUE = {
    "CORE_DISC": {"mu": 0.060, "D": 0.059, "tau": 0.0480, "se": 0.060, "m_fy28": 120, "E_annual": 495.0},
    "FOOD_DIST": {"mu": 0.060, "D": 0.059, "tau": 0.0210, "se": 0.088, "m_fy28": 170, "E_annual": 450.0},
    "CHEM_PROC": {"mu": 0.060, "D": 0.059, "tau": 0.0205, "se": 0.088, "m_fy28": 180, "E_annual": 455.0},
    "MED_EQUIP": {"mu": 0.060, "D": 0.059, "tau": 0.0210, "se": 0.088, "m_fy28": 165, "E_annual": 455.0},
    "TRANS_FRT": {"mu": 0.060, "D": 0.059, "tau": 0.0245, "se": 0.114, "m_fy28": 155, "E_annual": 480.0},
    "INDL_CONF": {"mu": 0.060, "D": 0.059, "tau": 0.0200, "se": 0.086, "m_fy28": 160, "E_annual": 465.0},
}
# Realistic uneven pool-size distribution per quarter (96 pools/quarter x 25 quarters = 2,400 pools/portfolio):
# Per quarter: 22 of v=2, 21 of v=3, 19 of v=4, 18 of v=6, 16 of v=8 -> 96 pools, 419 obligors/qtr -> 10,475 rows/portfolio (62,850 total!)
S3_QTR_SIZES = np.array([2] * 22 + [3] * 21 + [4] * 19 + [6] * 18 + [8] * 16, dtype=int)
S3_POOL_SIZES = np.tile(S3_QTR_SIZES, 25)


def e_min_gamma(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    k = (mu / sd) ** 2
    th = (sd ** 2) / mu
    return float(mu * stats.gamma.cdf(D, a=k + 1.0, scale=th) + D * stats.gamma.sf(D, a=k, scale=th))


def e_min_lognorm(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    s2 = math.log(1.0 + (sd / mu) ** 2)
    s = math.sqrt(s2)
    m = math.log(mu) - 0.5 * s2
    return float(mu * stats.norm.cdf((math.log(D) - m - s2) / s) + D * stats.norm.sf((math.log(D) - m) / s))


def e_min_norm_clip(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    a, b = (0.0 - mu) / sd, (D - mu) / sd
    ex = mu * (stats.norm.cdf(b) - stats.norm.cdf(a)) - sd * (stats.norm.pdf(b) - stats.norm.pdf(a))
    return float(ex + D * stats.norm.sf(b))


def e_min_beta(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    v = sd ** 2
    t = mu * (1.0 - mu) / v - 1.0
    a, b = mu * t, (1.0 - mu) * t
    return float(mu * stats.beta.cdf(D, a + 1.0, b) + D * stats.beta.sf(D, a, b))


def e_min_invgauss(mu, sd, D):
    if sd < 1e-9:
        return float(min(mu, D))
    lam = (mu ** 3) / (sd ** 2)
    xs = np.linspace(1e-6, D, 1200)
    dist = stats.invgauss(mu=mu / lam, scale=lam)
    return float(np.trapezoid(dist.sf(xs), xs))


def simulate_step3(rng):
    """Simulate 2,400 historical underwriting pool-quarters per portfolio (62,850 settled obligor-quarters total)."""
    records = {}
    qtr_idx = np.repeat(np.arange(25), len(S3_QTR_SIZES))
    for p in PORTFOLIOS:
        cfg = S3_TRUE[p]
        mu, tau, se = cfg["mu"], cfg["tau"], cfg["se"]
        k_sys = (mu / tau) ** 2
        k_id = (mu ** 2 + tau ** 2) / (se ** 2)
        pq_means, all_obs, all_pq, all_qtr = [], [], [], []
        for pq_i, n in enumerate(S3_POOL_SIZES):
            g_sys = rng.gamma(k_sys, 1.0 / k_sys)
            g_id = rng.gamma(k_id, 1.0 / k_id, size=int(n))
            vals = mu * g_sys * g_id
            pq_means.append(float(vals.mean()))
            all_obs.append(vals)
            all_pq.append(np.full(int(n), pq_i, dtype=int))
            all_qtr.append(np.full(int(n), qtr_idx[pq_i], dtype=int))
        records[p] = {
            "sizes": S3_POOL_SIZES.copy(),
            "qtr_pq": qtr_idx.copy(),
            "pq_means": np.array(pq_means),
            "obs": np.concatenate(all_obs),
            "pq": np.concatenate(all_pq),
            "qtr": np.concatenate(all_qtr),
        }
    return records


def anova_vc(obs, pq, sizes):
    N = len(obs)
    G = len(sizes)
    grand = float(obs.mean())
    means = np.bincount(pq, weights=obs) / sizes
    msw = float(np.sum((obs - means[pq]) ** 2) / (N - G))
    msb = float(np.sum(sizes * (means - grand) ** 2) / (G - 1))
    n0 = float((N - np.sum(sizes ** 2) / N) / (G - 1))
    tau2 = max(1e-10, (msb - msw) / n0)
    return grand, tau2, msw


def reml_vc(obs, pq, sizes):
    N = len(obs)
    means = np.bincount(pq, weights=obs) / sizes
    mu_hat, tau2, se2 = anova_vc(obs, pq, sizes)
    for _ in range(50):
        w = sizes / (se2 + sizes * tau2)
        mu_hat = float(np.sum(w * means) / np.sum(w))
        V = tau2 + se2 / sizes
        u_hat = (tau2 / V) * (means - mu_hat)
        u_var = tau2 * (se2 / sizes) / V
        tau2_new = max(1e-10, float(np.mean(u_hat ** 2 + u_var)))
        ss_res = float(np.sum((obs - means[pq]) ** 2) + np.sum(sizes * ((means - mu_hat - u_hat) ** 2 + u_var)))
        se2_new = max(1e-10, ss_res / N)
        if abs(tau2_new - tau2) < 1e-12 and abs(se2_new - se2) < 1e-12:
            break
        tau2, se2 = tau2_new, se2_new
    return mu_hat, tau2, se2


def wls_support_vc(obs, pq_means, sizes):
    vs = np.array([1.0, 2.0, 3.0, 4.0, 6.0, 8.0])
    emp_v = np.array([float(np.var(obs, ddof=1))] + [float(np.var(pq_means[sizes == v], ddof=1)) for v in [2, 3, 4, 6, 8]])
    ns = np.array([float(len(obs))] + [float(np.sum(sizes == v)) for v in [2, 3, 4, 6, 8]])
    w = ns / (2.0 * emp_v ** 2)
    X = np.column_stack([np.ones_like(vs), 1.0 / vs])
    b = np.linalg.lstsq(X * np.sqrt(w)[:, None], emp_v * np.sqrt(w), rcond=None)[0]
    return float(obs.mean()), max(1e-10, float(b[0])), max(1e-10, float(b[1]))


def simulate_pool_stitching_tranche(rec_p, m_target, D, E_annual, n_sims=4000, seed=20270514):
    """Exact replica of the v6/v7 Response 1 quarter-stratified independent pool-stitching bug!"""
    rng = np.random.default_rng(seed)
    sizes = rec_p["sizes"]
    qtr_pq = rec_p["qtr_pq"]
    pq_means = rec_p["pq_means"]
    q_pools = [(sizes[qtr_pq == q], pq_means[qtr_pq == q]) for q in range(25)]
    q_draws = rng.integers(0, 25, size=n_sims)
    tranche_rates = np.empty(n_sims, dtype=float)
    for i in range(n_sims):
        sz_q, mn_q = q_pools[q_draws[i]]
        perm = rng.permutation(len(sz_q))
        tot_n = 0
        tot_loss = 0.0
        for idx in perm:
            n_k = int(sz_q[idx])
            take = min(n_k, m_target - tot_n)
            tot_loss += take * float(mn_q[idx])
            tot_n += take
            if tot_n >= m_target:
                break
        tranche_rates[i] = tot_loss / float(m_target)
    return float(E_annual * np.mean(np.minimum(tranche_rates, D))), float(np.std(tranche_rates, ddof=1))


def simulate_pool_stitch_v8_sd(rec_p, n_sims=3000, seed=20270514):
    rng = np.random.default_rng(seed)
    keep = rec_p["sizes"] <= 6
    sz = rec_p["sizes"][keep]
    mn = rec_p["pq_means"][keep]
    qt = rec_p["qtr_pq"][keep]
    q_pools = [(sz[qt == q], mn[qt == q]) for q in range(25)]
    q_draws = rng.integers(0, 25, size=n_sims)
    rates = np.empty(n_sims, dtype=float)
    for i in range(n_sims):
        sz_q, mn_q = q_pools[q_draws[i]]
        perm = rng.permutation(len(sz_q))
        tot_n, tot_l = 0, 0.0
        for idx in perm:
            n_k = int(sz_q[idx])
            take = min(n_k, 8 - tot_n)
            tot_l += take * float(mn_q[idx])
            tot_n += take
            if tot_n >= 8:
                break
        rates[i] = tot_l / 8.0
    return float(np.std(rates, ddof=1))


def step3_all_estimates(rec3, seed=SEED):
    """Compute truth, golden, 8 defensible variants, and all rival/shortcut routes for Step 3."""
    truth = {}
    for p in PORTFOLIOS:
        cfg = S3_TRUE[p]
        sd_t = math.sqrt(cfg["tau"] ** 2 + (cfg["se"] ** 2) / cfg["m_fy28"])
        truth[p] = cfg["E_annual"] * e_min_gamma(cfg["mu"], sd_t, cfg["D"])

    ests = {p: anova_vc(rec3[p]["obs"], rec3[p]["pq"], rec3[p]["sizes"]) for p in PORTFOLIOS}
    remls = {p: reml_vc(rec3[p]["obs"], rec3[p]["pq"], rec3[p]["sizes"]) for p in PORTFOLIOS}
    wlss = {p: wls_support_vc(rec3[p]["obs"], rec3[p]["pq_means"], rec3[p]["sizes"]) for p in PORTFOLIOS}
    rec_ests = {}
    for p in PORTFOLIOS:
        r = rec3[p]
        keep_pq = r["qtr_pq"] >= 9
        pq_map = np.where(keep_pq)[0]
        remap = {old: new for new, old in enumerate(pq_map)}
        keep_obs = np.isin(r["pq"], pq_map)
        new_pq = np.array([remap[x] for x in r["pq"][keep_obs]], dtype=int)
        rec_ests[p] = anova_vc(r["obs"][keep_obs], new_pq, r["sizes"][keep_pq])

    golden = {}
    variants = {k: {} for k in [
        "anova_gamma", "reml_gamma", "anova_lognorm", "anova_beta",
        "anova_norm", "anova_invgauss", "wls_gamma", "recent4y_gamma",
    ]}
    for p in PORTFOLIOS:
        cfg = S3_TRUE[p]
        E, D, m = cfg["E_annual"], cfg["D"], cfg["m_fy28"]
        mu_h, tau2_h, se2_h = ests[p]
        sd_h = math.sqrt(tau2_h + se2_h / m)
        mu_r, tau2_r, se2_r = remls[p]
        sd_r = math.sqrt(tau2_r + se2_r / m)
        mu_w, tau2_w, se2_w = wlss[p]
        sd_w = math.sqrt(tau2_w + se2_w / m)
        mu_rc, tau2_rc, se2_rc = rec_ests[p]
        sd_rc = math.sqrt(tau2_rc + se2_rc / m)

        golden[p] = E * e_min_gamma(mu_h, sd_h, D)
        variants["anova_gamma"][p]    = golden[p]
        variants["reml_gamma"][p]     = E * e_min_gamma(mu_r, sd_r, D)
        variants["anova_lognorm"][p]  = E * e_min_lognorm(mu_h, sd_h, D)
        variants["anova_beta"][p]     = E * e_min_beta(mu_h, sd_h, D)
        variants["anova_norm"][p]     = E * e_min_norm_clip(mu_h, sd_h, D)
        variants["anova_invgauss"][p] = E * e_min_invgauss(mu_h, sd_h, D)
        variants["wls_gamma"][p]      = E * e_min_gamma(mu_w, sd_w, D)
        variants["recent4y_gamma"][p] = E * e_min_gamma(mu_rc, sd_rc, D)

    tau2_pool = float(np.mean([ests[p][1] for p in PORTFOLIOS]))
    se2_pool  = float(np.mean([ests[p][2] for p in PORTFOLIOS]))

    clt_iid, pool_stitch, pool_stitch_sd = {}, {}, {}
    emp_obligor, emp_pq, emp_v8, emp_v6plus, pooled_vc, generous_pq_var = {}, {}, {}, {}, {}, {}
    for idx_p, p in enumerate(PORTFOLIOS):
        cfg = S3_TRUE[p]
        E, D, m = cfg["E_annual"], cfg["D"], cfg["m_fy28"]
        mu_h, tau2_h, se2_h = ests[p]
        r = rec3[p]
        sd_clt = math.sqrt(float(np.var(r["obs"], ddof=1)) / m)
        clt_iid[p] = E * e_min_gamma(mu_h, sd_clt, D)
        ps_ecl, ps_sd = simulate_pool_stitching_tranche(r, m, D, E, n_sims=4000, seed=seed + 300 + idx_p)
        pool_stitch[p] = ps_ecl
        pool_stitch_sd[p] = ps_sd
        emp_obligor[p] = E * float(np.mean(np.minimum(r["obs"], D)))
        emp_pq[p] = E * float(np.mean(np.minimum(r["pq_means"], D)))
        emp_v8[p] = E * float(np.mean(np.minimum(r["pq_means"][r["sizes"] == 8], D)))
        emp_v6plus[p] = E * float(np.mean(np.minimum(r["pq_means"][r["sizes"] >= 6], D)))
        sd_pol = math.sqrt(tau2_pool + se2_pool / m)
        pooled_vc[p] = E * e_min_gamma(mu_h, sd_pol, D)
        sd_gen = float(np.std(r["pq_means"], ddof=1))
        generous_pq_var[p] = E * e_min_gamma(mu_h, sd_gen, D)

    hedge    = {p: 0.80 * pool_stitch[p] + 0.20 * pooled_vc[p] for p in PORTFOLIOS}
    hedge_20 = {p: 0.85 * pool_stitch[p] + 0.15 * pooled_vc[p] for p in PORTFOLIOS}
    hedge_50 = {p: 0.65 * pool_stitch[p] + 0.35 * pooled_vc[p] for p in PORTFOLIOS}

    g_f3, clt_f3, stitch_f3, ob_f3, pool_f3 = [], [], [], [], []
    sub_ests = {}
    for p in PORTFOLIOS:
        r = rec3[p]
        keep_pq = r["sizes"] <= 6
        pq_map = np.where(keep_pq)[0]
        remap = {old: new for new, old in enumerate(pq_map)}
        keep_obs = np.isin(r["pq"], pq_map)
        new_pq = np.array([remap[x] for x in r["pq"][keep_obs]], dtype=int)
        sub_ests[p] = anova_vc(r["obs"][keep_obs], new_pq, r["sizes"][keep_pq])
    t2_sub_pool = float(np.mean([sub_ests[p][1] for p in PORTFOLIOS]))
    s2_sub_pool = float(np.mean([sub_ests[p][2] for p in PORTFOLIOS]))
    for idx_p, p in enumerate(PORTFOLIOS):
        r = rec3[p]
        obs_sd8 = float(np.std(r["pq_means"][r["sizes"] == 8], ddof=1))
        _, t2, s2 = sub_ests[p]
        pred_g = math.sqrt(t2 + s2 / 8.0)
        pred_clt = math.sqrt(float(np.var(r["obs"][np.isin(r["pq"], np.where(r["sizes"] <= 6)[0])], ddof=1)) / 8.0)
        pred_st = simulate_pool_stitch_v8_sd(r, n_sims=3000, seed=seed + 600 + idx_p)
        pred_ob = float(np.std(r["pq_means"][r["sizes"] <= 6], ddof=1))
        pred_pool = math.sqrt(t2_sub_pool + s2_sub_pool / 8.0)
        g_f3.append(abs(pred_g - obs_sd8))
        clt_f3.append(abs(pred_clt - obs_sd8))
        stitch_f3.append(abs(pred_st - obs_sd8))
        ob_f3.append(abs(pred_ob - obs_sd8))
        pool_f3.append(abs(pred_pool - obs_sd8))
    f3 = {
        "truth": 0.0,
        "golden": float(np.mean(g_f3)),
        "rivals": {
            "clt_iid": float(np.mean(clt_f3)),
            "pool_stitching": float(np.mean(stitch_f3)),
            "unrescaled_pq": float(np.mean(ob_f3)),
            "pooled_vc": float(np.mean(pool_f3)),
        },
        "core_f3_detail": {
            "golden": g_f3[0],
            "pool_stitching": stitch_f3[0],
            "clt_iid": clt_f3[0],
        },
    }

    return {
        "truth": truth, "golden": golden, "params": ests, "variants": variants,
        "hurried": clt_iid, "direct": emp_obligor, "rigorous": pool_stitch,
        "pool_stitch": pool_stitch, "pool_stitch_sd": pool_stitch_sd,
        "one_fact": pooled_vc, "over": emp_obligor, "emp_pq": emp_pq,
        "generous": generous_pq_var, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": emp_v8, "cutoff_strict": emp_v6plus, "f3": f3,
    }


def net_contrib(s1_map, s2_map, s3_map):
    out = {p: round(s1_map[p] - s2_map[p] - s3_map[p] - FIXED_ACQ_AMORT[p], 6) for p in PORTFOLIOS}
    out["PASS"] = HURDLE_CAD_M
    return out


def build_core(seed=SEED):
    rng1 = np.random.default_rng(seed)
    rng2 = np.random.default_rng(seed + 10007)
    rng3 = np.random.default_rng(seed + 20011)
    rec1 = simulate_step1(rng1)
    rec2 = simulate_step2(rng2)
    rec3 = simulate_step3(rng3)

    r1 = step1_all_estimates(rec1)
    r2 = step2_all_estimates(rec2)
    r3 = step3_all_estimates(rec3, seed=seed)

    truth_nc  = net_contrib(r1["truth"],  r2["truth"],  r3["truth"])
    golden_nc = net_contrib(r1["golden"], r2["golden"], r3["golden"])

    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())
    cart_flips = 0
    cart_total = 0
    cart_nc_list = {m: [] for m in list(PORTFOLIOS) + ["PASS"]}
    g_winner = max(golden_nc, key=lambda k: golden_nc[k])
    for n1, n2, n3 in itertools.product(v1_names, v2_names, v3_names):
        nc = net_contrib(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        cart_total += 1
        if max(nc, key=lambda k: nc[k]) != g_winner:
            cart_flips += 1
        for m in cart_nc_list:
            cart_nc_list[m].append(nc[m])

    def pad_family(vlist, target_n=16):
        out = list(vlist)
        i = 0
        while len(out) < target_n:
            out.append(vlist[i % len(vlist)])
            i += 1
        return out

    f1_fam_dicts = pad_family([r1["variants"][n] for n in v1_names], 16)
    f2_fam_dicts = pad_family([r2["variants"][n] for n in v2_names], 16)
    f3_fam_dicts = pad_family([r3["variants"][n] for n in v3_names], 16)

    direct_nc   = net_contrib(r1["direct"],   r2["direct"],   r3["direct"])
    rigorous_nc = net_contrib(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    members = {}
    for m in list(PORTFOLIOS) + ["PASS"]:
        members[m] = {
            "truth": truth_nc[m],
            "golden": golden_nc[m],
            "family": cart_nc_list[m],
            "routes": {"direct": direct_nc[m], "rigorous": rigorous_nc[m]},
        }

    lattice = {}
    for k_len in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), k_len):
            key = "+".join(comb)
            m1 = r1["hurried"] if "S1" in comb else r1["golden"]
            m2 = r2["hurried"] if "S2" in comb else r2["golden"]
            m3 = r3["hurried"] if "S3" in comb else r3["golden"]
            lattice[key] = net_contrib(m1, m2, m3)

    run_routes = {
        "generous": net_contrib(r1["generous"], r2["generous"], r3["generous"]),
        "calibrated": {"none": "No archive file observes portfolio-level unrecorded credit dilution rates, explicit anchor-buyer to portfolio foreign keys, or FY2027/28 quarterly stop-loss tranche distributions at block sizes 120 to 180; all three mechanisms are identified solely by cross-grain structural estimation and verified by native-unit archive falsification checks F1-F3."},
        "hedge": net_contrib(r1["hedge"], r2["hedge"], r3["hedge"]),
        "hedge:20pct": net_contrib(r1["hedge_20"], r2["hedge_20"], r3["hedge_20"]),
        "hedge:50pct": net_contrib(r1["hedge_50"], r2["hedge_50"], r3["hedge_50"]),
        "cutoff": net_contrib(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff:strict": net_contrib(r1["cutoff_strict"], r2["cutoff_strict"], r3["cutoff_strict"]),
    }

    over_s1 = net_contrib(r1["over"],   r2["golden"], r3["golden"])
    over_s2 = net_contrib(r1["golden"], r2["over"],   r3["golden"])
    over_s3 = net_contrib(r1["golden"], r2["golden"], r3["over"])

    ofs_s1_m = net_contrib(r1["one_fact"], r2["golden"],   r3["golden"])
    ofs_s2_m = net_contrib(r1["golden"],   r2["one_fact"], r3["golden"])
    ofs_s3_m = net_contrib(r1["golden"],   r2["golden"],   r3["one_fact"])

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "FOOD_DIST",
            "said_out_loud": "Silent off-ledger buyer credit-dilution cash shortfalls hidden inside commingled multi-portfolio bank lockbox clearing wires must be separated from seller-reimbursed commercial trade rebates via cross-desk multivariate deconvolution.",
            "steps_left": 4,
            "precedents": ["L107", "L136", "L137", "N21"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": ofs_s1_m,
                "figures": {f"F1_{p}": r1["one_fact"][p] for p in PORTFOLIOS},
            },
        },
        "S2": {
            "axis": "when",
            "opens": "MED_EQUIP",
            "said_out_loud": "Unlabelled Tier-1 corporate anchor-buyer refinancing stress propagates through 30-to-90-day supply-chain payment terms into portfolio warehouse funding spreads at portfolio-specific 1-to-3-month lags invisible at lag zero or in aggregate market stress indices.",
            "steps_left": 4,
            "precedents": ["L28", "L37", "L130", "L136", "N02"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": ofs_s2_m,
                "figures": {f"F2_{p}": r2["one_fact"][p] for p in PORTFOLIOS},
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "CORE_DISC",
            "said_out_loud": "Stop-loss credit insurance attaches on aggregated quarterly obligor-pool tranches whose block variance obeys a portfolio-specific systematic-plus-idiosyncratic dispersion law rather than obligor-grain plug-ins, independent pool stitching, or i.i.d. CLT scaling.",
            "steps_left": 4,
            "precedents": ["L135", "L35", "L114", "L22"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": ofs_s3_m,
                "figures": {f"F3_{p}": r3["one_fact"][p] for p in PORTFOLIOS},
            },
        },
    }

    steps = {
        "Step1": {"title": "FY2027/28 Net Collectible Fee Yield (CAD M)", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "FY2027/28 Funded Carrying Charge (CAD M)", "stumps": ["S2"], "share": 25.0},
        "Step3": {"title": "FY2027/28 Expected Retained Stop-Loss Tranche ECL (CAD M)", "stumps": ["S3"], "share": 25.0},
    }

    figures = []
    for p in PORTFOLIOS:
        figures.append({
            "id": f"F1_{p}",
            "step": "Step1",
            "weight": 1.0,
            "golden": r1["golden"][p],
            "family": [d[p] for d in f1_fam_dicts],
            "lattice": {k: (r1["hurried"][p] if "S1" in k.split("+") else r1["golden"][p]) for k in lattice},
            "routes": {
                "direct": r1["direct"][p], "rigorous": r1["rigorous"][p],
                "generous": r1["generous"][p], "hedge": r1["hedge"][p], "cutoff": r1["cutoff"][p],
            },
        })
    for p in PORTFOLIOS:
        figures.append({
            "id": f"F2_{p}",
            "step": "Step2",
            "weight": 1.0,
            "golden": r2["golden"][p],
            "family": [d[p] for d in f2_fam_dicts],
            "lattice": {k: (r2["hurried"][p] if "S2" in k.split("+") else r2["golden"][p]) for k in lattice},
            "routes": {
                "direct": r2["direct"][p], "rigorous": r2["rigorous"][p],
                "generous": r2["generous"][p], "hedge": r2["hedge"][p], "cutoff": r2["cutoff"][p],
            },
        })
    for p in PORTFOLIOS:
        figures.append({
            "id": f"F3_{p}",
            "step": "Step3",
            "weight": 1.0,
            "golden": r3["golden"][p],
            "family": [d[p] for d in f3_fam_dicts],
            "lattice": {k: (r3["hurried"][p] if "S3" in k.split("+") else r3["golden"][p]) for k in lattice},
            "routes": {
                "direct": r3["direct"][p], "rigorous": r3["rigorous"][p],
                "generous": r3["generous"][p], "hedge": r3["hedge"][p], "cutoff": r3["cutoff"][p],
            },
        })

    # Forcing perturbations: +/- 10% on primary fitted mechanism parameters (delta_p, beta_p, tau_p)
    pert_results = {}
    for mult, tag in [(0.90, "delta_m10"), (1.10, "delta_p10")]:
        d_p = {p: r1["params"][p] * mult for p in PORTFOLIOS}
        s1_p = s1_fee_yield(d_p, r1["obs_logged"])
        nc_p = net_contrib(s1_p, r2["golden"], r3["golden"])
        pert_results[tag] = (max(nc_p, key=lambda k: nc_p[k]), nc_p)

    g_sp, _ = r2["params"]
    for mult, tag in [(0.90, "beta_m10"), (1.10, "beta_p10")]:
        sp_p = {}
        for p in PORTFOLIOS:
            base_s = S2_TRUE[p]["base_spread_bps"]
            sp_p[p] = base_s + (g_sp[p] - base_s) * mult
        s2_p = _s2_predict_carry(sp_p)
        nc_p = net_contrib(r1["golden"], s2_p, r3["golden"])
        pert_results[tag] = (max(nc_p, key=lambda k: nc_p[k]), nc_p)

    for mult, tag in [(0.90, "tau_m10"), (1.10, "tau_p10")]:
        s3_p = {}
        for p in PORTFOLIOS:
            p3 = S3_TRUE[p]
            mu_h, t2_h, s2_h = r3["params"][p]
            sd_p = math.sqrt((math.sqrt(t2_h) * mult) ** 2 + s2_h / p3["m_fy28"])
            s3_p[p] = p3["E_annual"] * e_min_gamma(mu_h, sd_p, p3["D"])
        nc_p = net_contrib(r1["golden"], r2["golden"], s3_p)
        pert_results[tag] = (max(nc_p, key=lambda k: nc_p[k]), nc_p)

    g_comp = r1["f1"]["golden"] + r2["f2"]["golden"] + 20.0 * r3["f3"]["golden"]
    falsification = {
        "check": "Composite archive falsification error across F1 (held-out desk-month net unrecorded dilution rate MAE in pct pts), F2 (held-out 24-month portfolio funding spread MAE in pct pts), and F3 (held-out v=8 single-pool SD MAE x20)",
        "observes_target": False,
        "truth": 0.0,
        "golden": g_comp,
        "rivals": {
            "reflex_erp_histmean_clt":      r1["f1"]["rivals"]["erp_only"] + r2["f2"]["rivals"]["hist_mean"] + 20.0 * r3["f3"]["rivals"]["clt_iid"],
            "rigorous_rawgap_lag0_stitch":  r1["f1"]["rivals"]["raw_unnetted_lockbox"] + r2["f2"]["rivals"]["lag0_ridge"] + 20.0 * r3["f3"]["rivals"]["pool_stitching"],
            "onefact_pool_lag1_poolvc":     r1["f1"]["rivals"]["pooled_net_dilution"] + r2["f2"]["rivals"]["lag1_only"] + 20.0 * r3["f3"]["rivals"]["pooled_vc"],
            "prorata_agg_unrescaled":       r1["f1"]["rivals"]["prorata_desk"] + r2["f2"]["rivals"]["agg_index_lags"] + 20.0 * r3["f3"]["rivals"]["unrescaled_pq"],
        },
    }

    spec = {
        "task": "ag_task12",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": steps,
        "figures": figures,
        "run_routes": run_routes,
        "falsification": falsification,
    }
    diagnostics = {
        "r1": r1, "r2": r2, "r3": r3,
        "truth_nc": truth_nc, "golden_nc": golden_nc,
        "cart_total": cart_total, "cart_flips": cart_flips,
        "cart_nc_list": cart_nc_list,
        "pert_results": pert_results,
        "s3_pool_stitch_nc": net_contrib(r1["golden"], r2["golden"], r3["pool_stitch"]),
        "s1_rig_nc": net_contrib(r1["rigorous"], r2["golden"], r3["golden"]),
        "s2_rig_nc": net_contrib(r1["golden"], r2["rigorous"], r3["golden"]),
        "s2_agg_nc": net_contrib(r1["golden"], r2["agg_index"], r3["golden"]),
    }
    return spec, diagnostics


def main():
    spec, diag = build_core(SEED)
    r1, r2, r3 = diag["r1"], diag["r2"], diag["r3"]

    print("=" * 94)
    print("AG_TASK12 v8 (LAURENTIAN COMMERCIAL FACTORING INC. - 6 PORTFOLIOS + PASS) CORE DIAGNOSTICS")
    print("=" * 94)
    print(f"Cartesian variant battery: {diag['cart_flips']}/{diag['cart_total']} call flips")

    g_nc = diag["golden_nc"]
    ranked = sorted(g_nc.items(), key=lambda kv: -kv[1])
    min_clearance = ranked[0][1] - ranked[1][1]
    max_spread = max(max(abs(v - g_nc[m]) for v in diag["cart_nc_list"][m]) for m in PORTFOLIOS)
    print(f"Golden call: {ranked[0][0]} ({PORTFOLIO_LABELS[ranked[0][0]]}) at CAD {ranked[0][1]:.3f}M vs #2 {ranked[1][0]} at CAD {ranked[1][1]:.3f}M")
    print(f"All golden NECs: " + ", ".join(f"{k}={v:+.3f}" for k, v in ranked))
    print(f"All truth  NECs: " + ", ".join(f"{k}={diag['truth_nc'][k]:+.3f}" for k, _ in ranked))
    print(f"Min clearance: CAD {min_clearance:.3f}M | Max Cartesian family half-spread: CAD {max_spread:.3f}M | Ratio: {min_clearance / max_spread:.2f}x (>= 2.5x)")

    print("\n--- Per-Step Parameter Recovery & DGP-Mean Alignment ---")
    g_sp, g_sel = r2["params"]
    for p in PORTFOLIOS:
        mu_h, t2_h, s2_h = r3["params"][p]
        print(f"  {p:9s}: S1 delta={r1['params'][p]*100:.3f}% (true {S1_TRUE[p]['delta_silent']*100:.2f}%, raw_unnet={r1['f1']['raw_unnetted_rates'][p]*100:.2f}%) | "
              f"S2 sp={g_sp[p]:.1f} bps (sel={g_sel[p]}) | "
              f"S3 mu={mu_h:.4f}, tau={math.sqrt(t2_h):.4f} (true {S3_TRUE[p]['tau']:.4f}), se={math.sqrt(s2_h):.4f}")

    print("\n--- Native-Unit Archive Falsification Checks (F1, F2, F3) ---")
    print(f"  F1 (Held-out Desk-Month Net Dilution MAE, pct pts): golden={r1['f1']['golden']:.4f} vs " +
          ", ".join(f"{k}={v:.4f} ({v/max(r1['f1']['golden'],1e-9):.1f}x)" for k, v in r1["f1"]["rivals"].items()))
    print(f"  F2 (Held-out 24m Funding Spread MAE, pct pts; lag0 max|r|={r2['f2']['max_lag0_r']:.3f}, med|r|={r2['f2']['med_lag0_r']:.3f}): golden={r2['f2']['golden']:.4f} vs " +
          ", ".join(f"{k}={v:.4f} ({v/max(r2['f2']['golden'],1e-9):.1f}x)" for k, v in r2["f2"]["rivals"].items()))
    print(f"  F3 (Held-out v=8 Single-Pool SD MAE): golden={r3['f3']['golden']:.5f} vs " +
          ", ".join(f"{k}={v:.5f} ({v/max(r3['f3']['golden'],1e-9):.1f}x)" for k, v in r3["f3"]["rivals"].items()))
    cd = r3["f3"]["core_f3_detail"]
    print(f"     CORE_DISC F3 detail: golden={cd['golden']:.5f} vs pool_stitching={cd['pool_stitching']:.5f} ({cd['pool_stitching']/max(cd['golden'],1e-9):.1f}x), clt={cd['clt_iid']:.5f} ({cd['clt_iid']/max(cd['golden'],1e-9):.1f}x)")

    print("\n--- Key Rival Standalone Calls (Checking S3 Pool-Stitching & S1/S2 Rigorous) ---")
    for label, nc in [
        ("S1 Rigorous (unnetted lockbox)", diag["s1_rig_nc"]),
        ("S2 Rigorous (lag-0 ridge)", diag["s2_rig_nc"]),
        ("S2 Aggregate 18-buyer index", diag["s2_agg_nc"]),
        ("S3 Pool-Stitching (v6/v7 bug)", diag["s3_pool_stitch_nc"]),
    ]:
        w = max(nc, key=lambda m: nc[m])
        print(f"  {label:32s}: winner={w:9s} (" + ", ".join(f"{k}={nc[k]:+.2f}" for k in list(PORTFOLIOS) + ["PASS"]) + ")")

    print("\n--- Forcing Perturbations (+/-10% on delta, beta, tau) ---")
    p_ok = 0
    for tag, (win_p, nc_p) in diag["pert_results"].items():
        ok_p = (win_p == "CORE_DISC")
        p_ok += int(ok_p)
        print(f"  {tag:10s}: winner={win_p} (CORE={nc_p['CORE_DISC']:+.2f}, max_rival={max(nc_p[k] for k in PORTFOLIOS if k!='CORE_DISC'):+.2f})")
    print(f"Forcing perturbations: {p_ok}/{len(diag['pert_results'])} PASS")

    print("\n--- Per-Step Graded Figures Summary (CAD M) ---")
    for label, r_obj, prefix in [("Step 1 Net Fee Yield", r1, "F1"), ("Step 2 Funding Carry", r2, "F2"), ("Step 3 Retained ECL", r3, "F3")]:
        print(f"  {label}:")
        for p in PORTFOLIOS:
            g = r_obj["golden"][p]
            t = r_obj["truth"][p]
            vvals = [r_obj["variants"][vn][p] for vn in r_obj["variants"]]
            lo, hi = min(vvals), max(vvals)
            print(f"    {prefix}_{p}: truth={t:.3f} ({100*(t-g)/g:+.2f}%), golden={g:.3f}, fam=[{lo:.3f}, {hi:.3f}] (+/-{100*max(abs(lo-g),abs(hi-g))/g:.2f}%), "
                  f"hur={r_obj['hurried'][p]:.2f} ({100*(r_obj['hurried'][p]-g)/g:+.1f}%), "
                  f"rig={r_obj['rigorous'][p]:.2f} ({100*(r_obj['rigorous'][p]-g)/g:+.1f}%), "
                  f"1f={r_obj['one_fact'][p]:.2f} ({100*(r_obj['one_fact'][p]-g)/g:+.1f}%), "
                  f"gen={r_obj['generous'][p]:.2f} ({100*(r_obj['generous'][p]-g)/g:+.1f}%), "
                  f"cut={r_obj['cutoff'][p]:.2f} ({100*(r_obj['cutoff'][p]-g)/g:+.1f}%)")

    print("\n--- Single-Drop & Pair-Drop Calls ---")
    for k, nc in sorted(spec["lattice"].items(), key=lambda kv: (len(kv[0].split("+")), kv[0])):
        w = max(nc, key=lambda m: nc[m])
        print(f"  drop {k:8s}: winner={w:9s} (" + ", ".join(f"{m}={nc[m]:+.2f}" for m in list(PORTFOLIOS) + ["PASS"]) + ")")

    print("\n--- Multi-Seed Stability Check (5 seeds) ---")
    seed_ok = 0
    for sd in MULTI_SEEDS:
        sp_s, dg_s = build_core(sd)
        rows_s, lvl_s = corelib.check(sp_s)
        fails_s = [r[0] for r in rows_s if r[1] == "FAIL"]
        win_s = max(dg_s["golden_nc"], key=lambda k: dg_s["golden_nc"][k])
        ok_s = (lvl_s == 5 and win_s == "CORE_DISC" and dg_s["cart_flips"] == 0)
        seed_ok += int(ok_s)
        print(f"  seed={sd}: winner={win_s} (CORE={dg_s['golden_nc']['CORE_DISC']:.2f}, #2={sorted(dg_s['golden_nc'].values(), reverse=True)[1]:.2f}), cart_flips={dg_s['cart_flips']}/{dg_s['cart_total']}, lvl={lvl_s}" +
              (f" FAILS={fails_s}" if fails_s else ""))
    print(f"Multi-seed stability: {seed_ok}/{len(MULTI_SEEDS)} PASS\n")

    rc = corelib.run(spec)
    if rc != 0:
        return rc
    assert diag["cart_flips"] == 0, "Cartesian variant battery flipped the call!"
    assert min_clearance >= 2.5 * max_spread, f"Clearance {min_clearance:.3f} under 2.5x spread {max_spread:.3f}!"
    assert p_ok == len(diag["pert_results"]), "Forcing perturbation failed!"
    assert seed_ok == len(MULTI_SEEDS), "Multi-seed stability failed!"
    return 0


if __name__ == "__main__":
    sys.exit(main())
