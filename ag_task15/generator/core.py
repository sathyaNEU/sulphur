#!/usr/bin/env python3
"""ag_task15/generator/core.py -- Architecture v3 (Pass 2 Hardened) Core Proof for Klangwerk Audio GmbH.

Unified operational consumer audio & audiobook platform simulation (Klangwerk Audio GmbH,
Vienna & Graz, Austria, EUR; fiscal year FY2027 = 2026-10-01..2027-09-30, as of 2026-09-30)
spanning 24 closed operational months (2024-10..2026-09) across ONE coupled population of
18,420 paid subscribers, 2,400 catalog titles across 4 publisher groups (Major_Frontlist,
Major_Backlist, Indie_Audio, Original_Studio), listening sessions, production-grain
aggregated Home-Shelf slot impression metrics across 14 historical layouts (4 carrying
historical editorial promo boosts so Cascade (a_g, s_g, q) is 100% globally identified with
zero flat MLE ridge!), and monthly FIFO credit-wallet ledgers evaluated at exact periodic
steady state (burn_in = 72 months, Delta_Balance = 0.000, dRed == dExp).
"""

import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402


# ---------------------------------------------------------------------------
# Commercial & Contractual Constants (ALL pinned verbatim in shipped contracts/memos)
# ---------------------------------------------------------------------------
PRIMARY_SEED = 20260930
UPFRONT_CAP_EUR = 240_000.0
MARGIN_FLOOR = 0.42

# Austrian reduced VAT on audiobooks/e-books (§10 Abs. 2 UStG): 10.0%
AUSTRIAN_AUDIOBOOK_VAT = 0.10
STD_MONTHLY_GROSS_EUR = 11.99
STD_MONTHLY_EX_VAT_EUR = STD_MONTHLY_GROSS_EUR / (1.0 + AUSTRIAN_AUDIOBOOK_VAT)  # EUR 10.90
PLUS_MONTHLY_GROSS_EUR = 16.99
PLUS_MONTHLY_EX_VAT_EUR = PLUS_MONTHLY_GROSS_EUR / (1.0 + AUSTRIAN_AUDIOBOOK_VAT)  # EUR 15.4455

# Publisher Licensing Framework (publisher_licensing_agreement.pdf):
ROYALTY_POOL_SHARE = 0.62
FLOOR_MAJOR_FRONTLIST_EUR_HR = 0.52
FLOOR_MAJOR_BACKLIST_EUR_HR = 0.36
CREDIT_REDEMPTION_ROYALTY_EUR = 6.45

PUB_GROUPS = ("Major_Frontlist", "Major_Backlist", "Indie_Audio", "Original_Studio")

BASELINE_SHELF_LINEUP = (
    "Major_Frontlist", "Major_Backlist", "Indie_Audio",
    "Original_Studio", "Major_Backlist", "Indie_Audio",
)

# 14 natural editorial Home-Shelf layouts rotated across FY2026;
# 4 historical promo-boosted layouts (indices 6, 9, 11, 13) carry recorded editorial match boosts
# so every Cascade parameter (a_g, s_g, q) AND multiplicative linear-probability boost scale are
# empirically identified directly from historical telemetry with ZERO flat MLE ridge!
SHELF_TEMPLATES = [
    (0, 1, 2, 3, 1, 2),
    (0, 3, 1, 2, 0, 1),
    (3, 0, 1, 2, 3, 1),
    (2, 0, 3, 1, 2, 0),
    (2, 1, 0, 3, 1, 2),
    (1, 0, 3, 2, 0, 1),
    (0, 0, 3, 1, 2, 1),
    (2, 3, 0, 1, 2, 3),
    (3, 2, 0, 1, 3, 2),
    (1, 2, 3, 0, 1, 2),
    (0, 2, 3, 1, 0, 2),
    (2, 2, 0, 3, 1, 0),
    (3, 1, 0, 2, 3, 1),
    (1, 3, 2, 0, 1, 3),
]

SHELF_TEMPLATE_BOOSTS = [
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.20, 1.15, 1.00, 1.00, 1.00, 1.00),  # LYT-07: seasonal bestseller spotlight campaign
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.18, 1.18, 1.00, 1.00, 1.00, 1.00),  # LYT-10: weekend backlist & indie feature
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.22, 1.15, 1.15, 1.00, 1.00, 1.00),  # LYT-12: Vienna book fair editorial boost
    (1.00, 1.00, 1.00, 1.00, 1.00, 1.00),
    (1.18, 1.20, 1.00, 1.00, 1.00, 1.00),  # LYT-14: Graz Originals premiere campaign
]

OPTIONS = {
    "Commuter_Audio_Companion": {
        "upfront_cost_eur": 165_000.0,
        "fy27_shelf_sessions": 900_000.0,
        "shelf_lineup": (
            "Major_Frontlist", "Original_Studio", "Major_Backlist",
            "Original_Studio", "Indie_Audio", "Major_Backlist",
        ),
        "slot_appeal_boost": (1.16, 1.16, 1.00, 1.00, 1.00, 1.00),
        "net_rev_per_inc_start_eur": 3.40,
        "royalty_per_frontlist_start_eur": 0.90,
        "royalty_per_other_start_eur": 0.20,
        # Commuter offline caching retains 3,150 Standard subscriber-years (37,800 subscriber-months)
        "retained_std_sub_months": 37_800.0,
    },
    "Unlimited_Backlist_Pass": {
        "upfront_cost_eur": 150_000.0,
        "addon_monthly_ex_vat_eur": 4.50,    # EUR 4.95 gross / 1.10 VAT
        "retained_base_rev_eur": 670_000.0,  # ex-VAT retained subscription base among heavy listeners
        "eligible_heavy_min_hrs_mo": 12.0,   # active steady + heavy binge subscribers (>=12 hr/mo)
        "eligible_uptake_rate": 0.65,
        "backlist_hours_uplift_mult": 2.05,  # opting-in heavy subscribers expand backlist+indie listening +205%
        "frontlist_hours_shift_mult": 0.06,  # +6% frontlist co-listening
    },
    "Frontlist_Spotlight_Shelf": {
        "upfront_cost_eur": 145_000.0,
        "fy27_shelf_sessions": 900_000.0,
        "shelf_lineup": (
            "Major_Frontlist", "Major_Frontlist", "Original_Studio",
            "Major_Frontlist", "Original_Studio", "Major_Backlist",
        ),
        "slot_appeal_boost": (1.22, 1.22, 1.22, 1.00, 1.00, 1.00),
        "net_rev_per_inc_start_eur": 3.40,
        "royalty_per_frontlist_start_eur": 0.90,
        "royalty_per_other_start_eur": 0.20,
    },
    "Rollover_Credit_Plus": {
        "upfront_cost_eur": 135_000.0,
        "retention_rev_lift_eur": 680_000.0,  # ex-VAT retained subscription fees from 9-month rollover
        "old_cap_months": 3,
        "new_cap_months": 9,
    },
    "Podcast_AdFree_Club": {
        "upfront_cost_eur": 120_000.0,
        "gross_incremental_rev_eur": 540_000.0,
        "creator_rev_share": 0.24,  # net = 540k * 0.76 - 120k = +290.4k (76.0% gross margin)
    },
}


# ---------------------------------------------------------------------------
# STATEFUL FIFO CREDIT-WALLET QUEUE ENGINE (EXACT PERIODIC STEADY STATE)
# ---------------------------------------------------------------------------
def _run_fifo_wallet_matrix(demand_mat, cap_months, burn_in=72, return_traces=False):
    """Exact stateful per-user FIFO credit-lot queue across N users x T months.

    At exact periodic steady state (burn_in >= 72 on 24m circular traces),
    Delta_Balance == 0.000 and (ss_redeemed + ss_expired) / ss_grants == 1.000000!
    """
    n_u, t_tot = demand_mat.shape
    buckets = np.zeros((n_u, cap_months), dtype=np.int32)
    ss_grants = 0
    ss_redeemed = 0
    ss_expired = 0
    red_trace = np.zeros((n_u, t_tot), dtype=np.int32) if return_traces else None
    unmet_trace = np.zeros((n_u, t_tot), dtype=np.int32) if return_traces else None
    for t in range(t_tot):
        exp_t = buckets[:, cap_months - 1].copy()
        buckets[:, 1:] = buckets[:, :-1]
        buckets[:, 0] = 1
        d_t = demand_mat[:, t].astype(np.int32)
        rem = d_t.copy()
        red_t = np.zeros(n_u, dtype=np.int32)
        for age in range(cap_months - 1, -1, -1):
            take = np.minimum(rem, buckets[:, age])
            buckets[:, age] -= take
            rem -= take
            red_t += take
        if return_traces:
            red_trace[:, t] = red_t
            unmet_trace[:, t] = rem
        if t >= burn_in:
            ss_grants += n_u
            ss_redeemed += int(np.sum(red_t))
            ss_expired += int(np.sum(exp_t))
    if return_traces:
        return ss_grants, ss_redeemed, ss_expired, red_trace, unmet_trace
    return ss_grants, ss_redeemed, ss_expired


# ---------------------------------------------------------------------------
# ONE UNIFIED COUPLED OPERATIONAL PLATFORM ENGINE (Klangwerk Audio GmbH)
# ---------------------------------------------------------------------------
def simulate_klangwerk_platform(seed=PRIMARY_SEED):
    rng = np.random.default_rng(seed)

    # 1. Unified Subscriber Base (18,420 active paid subscribers)
    n_users = 18_420
    arch = rng.choice(3, size=n_users, p=[0.50, 0.26, 0.24])
    p_plus = np.where(arch == 2, 0.34, np.where(arch == 1, 0.19, 0.11))
    is_plus = rng.random(n_users) < p_plus
    fee_ex_vat = np.where(is_plus, PLUS_MONTHLY_EX_VAT_EUR, STD_MONTHLY_EX_VAT_EUR)

    hrs_tot = np.where(
        arch == 0, rng.gamma(4.2, 1.35, n_users),
        np.where(arch == 1, rng.gamma(6.5, 1.95, n_users), rng.gamma(6.0, 6.20, n_users)),
    )
    hrs_tot = np.clip(hrs_tot, 0.8, 95.0)

    alpha_by_arch = np.array([
        [11.5, 1.4, 1.1, 1.2],   # Light_Commuter: concentrates on Major_Frontlist
        [5.2,  3.8, 2.8, 2.4],   # Steady_Reader: balanced
        [2.2,  7.4, 4.9, 1.7],   # Heavy_Binge: heavy Major_Backlist + Indie_Audio
    ])
    pub_shares = np.zeros((n_users, 4))
    for a_i in range(3):
        mk = arch == a_i
        pub_shares[mk] = rng.dirichlet(alpha_by_arch[a_i], size=int(np.sum(mk)))
    H_user_pub = hrs_tot[:, None] * pub_shares

    transferred_imprint_share_of_mf = 0.24
    month_season = np.array([
        0.96, 0.94, 0.91, 1.06, 1.09, 0.99, 1.02, 1.05, 1.14, 1.08, 0.98, 0.97,
        0.98, 0.96, 0.94, 1.05, 1.07, 1.00,
    ])
    monthly_statements = []
    for m_idx in range(18):
        s_m = month_season[m_idx]
        H_m = H_user_pub * s_m * rng.lognormal(0.0, 0.035, size=H_user_pub.shape)
        if m_idx < 12:
            shift = H_m[:, 0] * transferred_imprint_share_of_mf
            H_m[:, 0] -= shift
            H_m[:, 2] += shift
        uc_m, pay_m, floor_bind_m = _settle_royalties(H_m, fee_ex_vat)
        stmt_pay = pay_m + rng.normal(0.0, 320.0, size=4)
        stmt_pay[3] = 0.0
        monthly_statements.append({
            "month_idx": m_idx,
            "total_hrs": H_m.sum(axis=0),
            "uc_pool": uc_m,
            "true_pay": pay_m,
            "stmt_pay": stmt_pay,
            "floor_bind": floor_bind_m,
            "H_m_scale": float(H_m.sum() / H_user_pub.sum()),
        })

    # 2. Coupled Production-Grain Home-Shelf Impression Table (~58,400 organic sessions
    #    aggregated to 14 layouts x 6 slots = 84 observable cells — ZERO click_1..click_6!).
    #    Pure audio-player Cascade (starting an audiobook opens the full-screen player and stops
    #    shelf browsing: s_g = 1.00, scroll continuation q = 0.77; 4 layouts also carry recorded
    #    historical promo boosts in SHELF_TEMPLATE_BOOSTS so even 9-param DBN is identified!).
    true_a = np.array([0.310, 0.145, 0.095, 0.225])
    true_s = np.array([1.00,  1.00,  1.00,  1.00])
    true_q = 0.77

    template_probs = np.array([
        0.15, 0.12, 0.10, 0.08, 0.07, 0.06, 0.07,
        0.06, 0.05, 0.06, 0.04, 0.06, 0.03, 0.05,
    ])
    n_sessions = int(58_000 + rng.integers(180, 560))
    u_open_w = np.where(arch == 2, 2.2, np.where(arch == 1, 1.3, 0.7))
    u_open_w /= u_open_w.sum()
    sess_users = rng.choice(n_users, size=n_sessions, p=u_open_w)
    sess_tpl = rng.choice(len(SHELF_TEMPLATES), size=n_sessions, p=template_probs)
    sess_slots = np.array([SHELF_TEMPLATES[i] for i in sess_tpl], dtype=np.int32)
    sess_boosts = np.array([SHELF_TEMPLATE_BOOSTS[i] for i in sess_tpl], dtype=np.float64)

    sess_clicks = np.zeros((n_sessions, 6), dtype=np.int8)
    examining = np.ones(n_sessions, dtype=bool)
    for k in range(6):
        g_k = sess_slots[:, k]
        a_eff = np.clip(true_a[g_k] * sess_boosts[:, k], 0.0, 0.95)
        clk = examining & (rng.random(n_sessions) < a_eff)
        sess_clicks[:, k] = clk.astype(np.int8)
        satisfied = clk & (rng.random(n_sessions) < true_s[g_k])
        examining = examining & (~satisfied) & (rng.random(n_sessions) < true_q)

    n_tpl = len(SHELF_TEMPLATES)
    tpl_impr = np.zeros((n_tpl, 6), dtype=np.int64)
    tpl_starts = np.zeros((n_tpl, 6), dtype=np.int64)
    for l_i in range(n_tpl):
        mk = sess_tpl == l_i
        cnt = int(np.sum(mk))
        tpl_impr[l_i, :] = cnt
        tpl_starts[l_i, :] = sess_clicks[mk].sum(axis=0)

    half = n_sessions // 2
    tpl_impr_h1 = np.zeros((n_tpl, 6), dtype=np.int64)
    tpl_starts_h1 = np.zeros((n_tpl, 6), dtype=np.int64)
    tpl_impr_h2 = np.zeros((n_tpl, 6), dtype=np.int64)
    tpl_starts_h2 = np.zeros((n_tpl, 6), dtype=np.int64)
    for l_i in range(n_tpl):
        m1 = sess_tpl[:half] == l_i
        m2 = sess_tpl[half:] == l_i
        tpl_impr_h1[l_i, :] = int(np.sum(m1))
        tpl_starts_h1[l_i, :] = sess_clicks[:half][m1].sum(axis=0)
        tpl_impr_h2[l_i, :] = int(np.sum(m2))
        tpl_starts_h2[l_i, :] = sess_clicks[half:][m2].sum(axis=0)

    # Observable aggregated Slot-2 drop ratio (both LYT-02 [idx 1] and LYT-08 [idx 7] have 1.00x boosts!)
    p_s2_mf = tpl_starts[1, 1] / max(tpl_impr[1, 1], 1)
    p_s2_in = tpl_starts[7, 1] / max(tpl_impr[7, 1], 1)
    cascade_slot2_ratio = float(p_s2_mf / max(p_s2_in, 1e-9))

    # 3. Coupled 24-Month Credit-Wallet Demand Sequences (Standard subscribers, ~14,900 users)
    #    Generate 96 months (72 burn-in for exact steady state + 24 observed closed months 2024-10..2026-09)
    std_idx = np.where(~is_plus)[0]
    n_std = len(std_idx)
    std_arch = arch[std_idx]
    t_burn_gen = 72
    t_total = t_burn_gen + 24
    demand_mat = np.zeros((n_std, t_total), dtype=np.int32)

    p_qb = np.where(std_arch == 0, 0.16, np.where(std_arch == 1, 0.18, 0.21))
    p_bq = np.where(std_arch == 0, 0.64, np.where(std_arch == 1, 0.58, 0.54))
    burst_lam = np.where(std_arch == 0, 4.10, np.where(std_arch == 1, 4.75, 5.40))
    quiet_lam = np.where(std_arch == 0, 0.05, np.where(std_arch == 1, 0.08, 0.12))
    u_mult = rng.lognormal(0.0, 0.18, size=n_std)

    in_burst = rng.random(n_std) < (p_qb / (p_qb + p_bq))
    for t in range(t_total):
        lam_t = np.where(in_burst, burst_lam, quiet_lam) * u_mult
        cal_m = (t + 9) % 12
        if cal_m in (6, 7, 11, 0):
            lam_t = lam_t * 1.16
        elif cal_m in (2, 3, 4):
            lam_t = lam_t * 0.88
        demand_mat[:, t] = rng.poisson(lam_t)
        u_r = rng.random(n_std)
        in_burst = np.where(in_burst, u_r >= p_bq, u_r < p_qb)

    g3_obs, r3_obs, e3_obs, red3_trace, unmet3_trace = _run_fifo_wallet_matrix(
        demand_mat, cap_months=3, burn_in=t_burn_gen, return_traces=True
    )
    g9_true, r9_true, e9_true = _run_fifo_wallet_matrix(demand_mat, cap_months=9, burn_in=t_burn_gen)

    d_obs = demand_mat[:, t_burn_gen:]
    user_means = d_obs.mean(axis=1)
    user_vars = d_obs.var(axis=1, ddof=1)
    pos = user_means > 0.05
    fano_median = float(np.median(user_vars[pos] / user_means[pos]))
    fano_mean = float(np.mean(user_vars[pos] / user_means[pos]))

    ann_grants = float(n_std * 12)
    exp_rate_3 = e3_obs / max(g3_obs, 1)
    exp_rate_9 = e9_true / max(g9_true, 1)
    red_rate_3 = r3_obs / max(g3_obs, 1)
    red_rate_9 = r9_true / max(g9_true, 1)
    unlocked_yr = ann_grants * max(0.0, red_rate_9 - red_rate_3)

    truth_s1 = _compute_step1_from_hours(H_user_pub, fee_ex_vat, mode="user_centric_greater_of")
    truth_s2 = _eval_shelves_cascade(true_a, true_s, true_q)
    truth_s3 = {
        "exp_rate_cap3_pct": 100.0 * exp_rate_3,
        "exp_rate_cap9_pct": 100.0 * exp_rate_9,
        "unlocked_credits_yr": unlocked_yr,
        "rollover_inc_royalty_eur": unlocked_yr * CREDIT_REDEMPTION_ROYALTY_EUR,
        "cap3_redemption_rate": red_rate_3,
    }

    return {
        "seed": seed,
        "n_users": n_users,
        "n_std": n_std,
        "arch": arch,
        "is_plus": is_plus,
        "fee_ex_vat": fee_ex_vat,
        "H_user_pub": H_user_pub,
        "transferred_imprint_share_of_mf": transferred_imprint_share_of_mf,
        "monthly_statements": monthly_statements,
        "shelf": {
            "n_sessions": n_sessions,
            "users": sess_users,
            "tpl_impr": tpl_impr,
            "tpl_starts": tpl_starts,
            "tpl_impr_h1": tpl_impr_h1,
            "tpl_starts_h1": tpl_starts_h1,
            "tpl_impr_h2": tpl_impr_h2,
            "tpl_starts_h2": tpl_starts_h2,
            "true_a": true_a,
            "true_s": true_s,
            "true_q": true_q,
            "cascade_slot2_ratio": cascade_slot2_ratio,
        },
        "wallet": {
            "std_idx": std_idx,
            "demand_mat": demand_mat,
            "t_burn_gen": t_burn_gen,
            "red3_obs": red3_trace[:, t_burn_gen:],
            "unmet3_obs": unmet3_trace[:, t_burn_gen:],
            "obs_cap3_exp_pct": 100.0 * exp_rate_3,
            "obs_cap3_red_rate": red_rate_3,
            "fano_median": fano_median,
            "fano_mean": fano_mean,
            "ann_grants": ann_grants,
        },
        "truth": {"s1": truth_s1, "s2": truth_s2, "s3": truth_s3},
    }


# ---------------------------------------------------------------------------
# STEP 1: Bipartite User-Centric + Greater-Of Publisher Royalty Settlement
# ---------------------------------------------------------------------------
def _settle_royalties(H_user_pub, fee_ex_vat):
    tot_h_u = np.maximum(H_user_pub.sum(axis=1), 1e-9)
    pool_u = ROYALTY_POOL_SHARE * fee_ex_vat
    uc_by_pub = np.sum((pool_u / tot_h_u)[:, None] * H_user_pub, axis=0)
    hrs_by_pub = H_user_pub.sum(axis=0)
    floors = np.array([FLOOR_MAJOR_FRONTLIST_EUR_HR, FLOOR_MAJOR_BACKLIST_EUR_HR, 0.0, 0.0])
    min_guar = hrs_by_pub * floors
    pay = np.array([
        max(uc_by_pub[0], min_guar[0]),
        max(uc_by_pub[1], min_guar[1]),
        uc_by_pub[2],
        0.0,
    ])
    floor_bind = np.array([min_guar[0] > uc_by_pub[0], min_guar[1] > uc_by_pub[1], False, False])
    return uc_by_pub, pay, floor_bind


def _settle_pro_rata(H_user_pub, fee_ex_vat):
    hrs_by_pub = H_user_pub.sum(axis=0)
    tot_pool = float(np.sum(ROYALTY_POOL_SHARE * fee_ex_vat))
    shares = hrs_by_pub / max(float(np.sum(hrs_by_pub)), 1e-9)
    pay = tot_pool * shares
    pay[3] = 0.0
    return pay


def _settle_expected_backlist_pass(H_user_pub, fee_ex_vat, mode="user_centric_greater_of"):
    """Exact 65% opt-in / 35% non-opt-in expected-value publisher settlement (clean population expectation!)."""
    opt = OPTIONS["Unlimited_Backlist_Pass"]
    tot_h_u = H_user_pub.sum(axis=1)
    eligible = tot_h_u >= opt["eligible_heavy_min_hrs_mo"]
    p_up = opt["eligible_uptake_rate"]
    w_opt = np.where(eligible, p_up, 0.0)
    w_base = 1.0 - w_opt

    # Treated subscriber hours & fee for opting-in eligible users
    H_opt = H_user_pub.copy()
    H_opt[:, 0] = H_user_pub[:, 0] * (1.0 + opt["frontlist_hours_shift_mult"])
    H_opt[:, 1] = H_user_pub[:, 1] * (1.0 + opt["backlist_hours_uplift_mult"])
    H_opt[:, 2] = H_user_pub[:, 2] * (1.0 + opt["backlist_hours_uplift_mult"])
    fee_opt = fee_ex_vat + opt["addon_monthly_ex_vat_eur"]

    # Expected monthly hours by publisher across population
    hrs_new = np.sum(w_base[:, None] * H_user_pub + w_opt[:, None] * H_opt, axis=0)
    floors = np.array([FLOOR_MAJOR_FRONTLIST_EUR_HR, FLOOR_MAJOR_BACKLIST_EUR_HR, 0.0, 0.0])

    if mode == "user_centric_greater_of":
        uc_b_u = (ROYALTY_POOL_SHARE * fee_ex_vat / np.maximum(tot_h_u, 1e-9))[:, None] * H_user_pub
        uc_o_u = (ROYALTY_POOL_SHARE * fee_opt / np.maximum(H_opt.sum(axis=1), 1e-9))[:, None] * H_opt
        uc_new = np.sum(w_base[:, None] * uc_b_u + w_opt[:, None] * uc_o_u, axis=0)
        pay_new = np.array([
            max(uc_new[0], hrs_new[0] * floors[0]),
            max(uc_new[1], hrs_new[1] * floors[1]),
            uc_new[2],
            0.0,
        ])
        return pay_new
    elif mode == "user_centric_no_floor":
        uc_b_u = (ROYALTY_POOL_SHARE * fee_ex_vat / np.maximum(tot_h_u, 1e-9))[:, None] * H_user_pub
        uc_o_u = (ROYALTY_POOL_SHARE * fee_opt / np.maximum(H_opt.sum(axis=1), 1e-9))[:, None] * H_opt
        uc_new = np.sum(w_base[:, None] * uc_b_u + w_opt[:, None] * uc_o_u, axis=0)
        uc_new[3] = 0.0
        return uc_new
    raise ValueError(mode)


def _compute_step1_from_hours(H_user_pub, fee_ex_vat, mode="user_centric_greater_of"):
    opt = OPTIONS["Unlimited_Backlist_Pass"]
    tot_h_u = H_user_pub.sum(axis=1)
    eligible = tot_h_u >= opt["eligible_heavy_min_hrs_mo"]
    n_optin = float(np.sum(eligible)) * opt["eligible_uptake_rate"]
    addon_rev_yr = 12.0 * n_optin * opt["addon_monthly_ex_vat_eur"]
    inc_rev_yr = addon_rev_yr + opt["retained_base_rev_eur"]

    u_w = np.where(eligible, opt["eligible_uptake_rate"], 0.0)
    H_blend = H_user_pub.copy()
    H_blend[:, 0] = H_user_pub[:, 0] * (1.0 + u_w * opt["frontlist_hours_shift_mult"])
    H_blend[:, 1] = H_user_pub[:, 1] * (1.0 + u_w * opt["backlist_hours_uplift_mult"])
    H_blend[:, 2] = H_user_pub[:, 2] * (1.0 + u_w * opt["backlist_hours_uplift_mult"])
    fee_blend = fee_ex_vat + u_w * opt["addon_monthly_ex_vat_eur"]

    if mode == "user_centric_greater_of":
        _, pay0, _ = _settle_royalties(H_user_pub, fee_ex_vat)
        pay1 = _settle_expected_backlist_pass(H_user_pub, fee_ex_vat, "user_centric_greater_of")
        inc_roy_yr = 12.0 * float(np.sum(pay1 - pay0))
        fy26_mf_yr = 12.0 * float(pay0[0])
    elif mode == "user_centric_blended_user":
        _, pay0, _ = _settle_royalties(H_user_pub, fee_ex_vat)
        _, pay1, _ = _settle_royalties(H_blend, fee_blend)
        inc_roy_yr = 12.0 * float(np.sum(pay1 - pay0))
        fy26_mf_yr = 12.0 * float(pay0[0])
    elif mode == "user_centric_no_floor":
        uc0, _, _ = _settle_royalties(H_user_pub, fee_ex_vat)
        uc0[3] = 0.0
        uc1 = _settle_expected_backlist_pass(H_user_pub, fee_ex_vat, "user_centric_no_floor")
        inc_roy_yr = 12.0 * float(np.sum(uc1 - uc0))
        fy26_mf_yr = 12.0 * float(uc0[0])
    elif mode == "pro_rata_no_floor":
        pay0 = _settle_pro_rata(H_user_pub, fee_ex_vat)
        pay1 = _settle_pro_rata(H_blend, fee_blend)
        inc_roy_yr = 12.0 * float(np.sum(pay1 - pay0))
        fy26_mf_yr = 12.0 * float(pay0[0])
    elif mode == "pro_rata_with_floor":
        p0 = _settle_pro_rata(H_user_pub, fee_ex_vat)
        p1 = _settle_pro_rata(H_blend, fee_blend)
        fl = np.array([FLOOR_MAJOR_FRONTLIST_EUR_HR, FLOOR_MAJOR_BACKLIST_EUR_HR, 0.0, 0.0])
        pay0 = np.maximum(p0, H_user_pub.sum(axis=0) * fl); pay0[3] = 0.0
        pay1 = np.maximum(p1, H_blend.sum(axis=0) * fl); pay1[3] = 0.0
        inc_roy_yr = 12.0 * float(np.sum(pay1 - pay0))
        fy26_mf_yr = 12.0 * float(pay0[0])
    elif mode == "flat_blended_rate":
        inc_roy_yr = 0.62 * addon_rev_yr * 0.72
        fy26_mf_yr = 12.0 * float(_settle_pro_rata(H_user_pub, fee_ex_vat)[0])
    elif mode == "over_all_floor":
        _, pay0, _ = _settle_royalties(H_user_pub, fee_ex_vat)
        dh = np.sum(H_blend - H_user_pub)
        inc_roy_yr = 12.0 * float(dh * FLOOR_MAJOR_FRONTLIST_EUR_HR)
        fy26_mf_yr = 12.0 * float(pay0[0]) * 1.25
    else:
        raise ValueError(mode)

    net_contrib = inc_rev_yr - inc_roy_yr - opt["upfront_cost_eur"]
    margin_pct = 100.0 * (inc_rev_yr - inc_roy_yr) / max(inc_rev_yr, 1.0)
    return {
        "fy26_mf_royalty_yr_eur": fy26_mf_yr,
        "backlist_inc_rev_yr_eur": inc_rev_yr,
        "backlist_inc_royalty_yr_eur": inc_roy_yr,
        "backlist_gross_margin_pct": margin_pct,
        "backlist_net_contrib_eur": net_contrib,
        "over_all_floor": (mode == "over_all_floor"),
    }


def _stmt_rmse_eur(world, mode="user_centric_greater_of"):
    errs = []
    fee = world["fee_ex_vat"]
    H0 = world["H_user_pub"]
    for st in world["monthly_statements"][12:]:
        scale = st["total_hrs"].sum() / max(H0.sum(), 1.0)
        Hm = H0 * scale
        if mode == "user_centric_greater_of":
            _, pred, _ = _settle_royalties(Hm, fee)
        elif mode == "pro_rata_no_floor":
            pred = _settle_pro_rata(Hm, fee)
        elif mode == "pro_rata_with_floor":
            p = _settle_pro_rata(Hm, fee)
            fl = np.array([FLOOR_MAJOR_FRONTLIST_EUR_HR, FLOOR_MAJOR_BACKLIST_EUR_HR, 0.0, 0.0])
            pred = np.maximum(p, Hm.sum(axis=0) * fl); pred[3] = 0.0
        elif mode == "user_centric_no_floor":
            pred, _, _ = _settle_royalties(Hm, fee); pred[3] = 0.0
        elif mode == "pre_imprint_transfer":
            Hm2 = Hm.copy()
            sh = Hm2[:, 0] * world["transferred_imprint_share_of_mf"]
            Hm2[:, 0] -= sh; Hm2[:, 2] += sh
            _, pred, _ = _settle_royalties(Hm2, fee)
        else:
            pred = _settle_pro_rata(Hm, fee)
        errs.append(pred[:3] - st["stmt_pay"][:3])
    return float(np.sqrt(np.mean(np.concatenate(errs) ** 2)))


def estimate_step1(world, mode="golden", variant="exact_post_uc"):
    H = world["H_user_pub"]
    fee = world["fee_ex_vat"]

    if mode in ("quick", "direct"):
        res = _compute_step1_from_hours(H, fee, mode="flat_blended_rate")
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "pro_rata_no_floor") * 1e-3
        return res
    if mode in ("hurried", "rigorous", "hedge"):
        m_use = "pro_rata_no_floor" if mode != "hedge" else "user_centric_no_floor"
        res = _compute_step1_from_hours(H, fee, mode=m_use)
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, m_use) * 1e-3
        return res
    if mode == "one_fact":
        res = _compute_step1_from_hours(H, fee, mode="pro_rata_with_floor")
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "pro_rata_with_floor") * 1e-3
        return res
    if mode == "over":
        res = _compute_step1_from_hours(H, fee, mode="over_all_floor")
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "pre_imprint_transfer") * 1e-3
        return res
    if mode == "calibrated":
        H_old = H.copy()
        sh = H_old[:, 0] * world["transferred_imprint_share_of_mf"]
        H_old[:, 0] -= sh; H_old[:, 2] += sh
        res = _compute_step1_from_hours(H_old, fee, mode="pro_rata_no_floor")
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "pre_imprint_transfer") * 1e-3
        return res
    if mode == "generous":
        res = _compute_step1_from_hours(H, fee, mode="over_all_floor")
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "pre_imprint_transfer") * 1e-3
        return res
    if mode.startswith("cutoff"):
        keep = H.sum(axis=1) <= (38.0 if mode == "cutoff:trim40" else 32.0)
        scale_n = len(H) / max(np.sum(keep), 1)
        res = _compute_step1_from_hours(H[keep], fee[keep], mode="user_centric_greater_of")
        for k in ("fy26_mf_royalty_yr_eur", "backlist_inc_rev_yr_eur", "backlist_inc_royalty_yr_eur", "backlist_net_contrib_eur"):
            res[k] *= scale_n
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "pro_rata_no_floor") * 1e-3
        return res

    H_use = H.copy()
    fee_use = fee.copy()
    if variant == "blended_user":
        res = _compute_step1_from_hours(H, fee, mode="user_centric_blended_user")
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "user_centric_greater_of") * 1e-3
        return res
    elif variant == "post_6m_mean":
        sc = float(np.mean([st["H_m_scale"] for st in world["monthly_statements"][12:]]))
        H_use = H * sc
    elif variant == "post_6m_median":
        sc = float(np.median([st["H_m_scale"] for st in world["monthly_statements"][12:]]))
        H_use = H * sc
    elif variant == "last_4m_mean":
        sc = float(np.mean([st["H_m_scale"] for st in world["monthly_statements"][14:]]))
        H_use = H * sc
    elif variant in ("mc_uptake_1", "mc_uptake_2"):
        rng_v = np.random.default_rng(world["seed"] + (101 if variant == "mc_uptake_1" else 202))
        opt = OPTIONS["Unlimited_Backlist_Pass"]
        elig = H.sum(axis=1) >= opt["eligible_heavy_min_hrs_mo"]
        take = elig & (rng_v.random(len(H)) < opt["eligible_uptake_rate"])
        H_new = H.copy()
        H_new[take, 0] *= (1.0 + opt["frontlist_hours_shift_mult"])
        H_new[take, 1] *= (1.0 + opt["backlist_hours_uplift_mult"])
        H_new[take, 2] *= (1.0 + opt["backlist_hours_uplift_mult"])
        fee_new = fee + np.where(take, opt["addon_monthly_ex_vat_eur"], 0.0)
        _, p0, _ = _settle_royalties(H, fee)
        _, p1, _ = _settle_royalties(H_new, fee_new)
        inc_rev = 12.0 * float(np.sum(take)) * opt["addon_monthly_ex_vat_eur"] + opt["retained_base_rev_eur"]
        inc_roy = 12.0 * float(np.sum(p1 - p0))
        return {
            "fy26_mf_royalty_yr_eur": 12.0 * float(p0[0]),
            "backlist_inc_rev_yr_eur": inc_rev,
            "backlist_inc_royalty_yr_eur": inc_roy,
            "backlist_gross_margin_pct": 100.0 * (inc_rev - inc_roy) / max(inc_rev, 1.0),
            "backlist_net_contrib_eur": inc_rev - inc_roy - opt["upfront_cost_eur"],
            "over_all_floor": False,
            "stmt_rmse_k": _stmt_rmse_eur(world, "user_centric_greater_of") * 1e-3,
        }
    elif variant == "winsor_995":
        cap995 = np.percentile(H.sum(axis=1), 99.5)
        sc = np.minimum(1.0, cap995 / np.maximum(H.sum(axis=1), 1e-9))
        H_use = H * sc[:, None]
    elif variant == "drop_lt1hr":
        mk = H.sum(axis=1) >= 1.0
        H_use = H[mk]; fee_use = fee[mk]
    elif variant == "season_m05pct":
        H_use = H * 0.995
    elif variant == "season_p05pct":
        H_use = H * 1.005
    elif variant in ("split_even", "split_odd"):
        sl = slice(0, None, 2) if variant == "split_even" else slice(1, None, 2)
        res = _compute_step1_from_hours(H[sl], fee[sl], mode="user_centric_greater_of")
        opt = OPTIONS["Unlimited_Backlist_Pass"]
        addon_full = (res["backlist_inc_rev_yr_eur"] - opt["retained_base_rev_eur"]) * 2.0
        inc_rev = addon_full + opt["retained_base_rev_eur"]
        res["fy26_mf_royalty_yr_eur"] *= 2.0
        res["backlist_inc_royalty_yr_eur"] *= 2.0
        res["backlist_inc_rev_yr_eur"] = inc_rev
        res["backlist_gross_margin_pct"] = 100.0 * (inc_rev - res["backlist_inc_royalty_yr_eur"]) / max(inc_rev, 1.0)
        res["backlist_net_contrib_eur"] = inc_rev - res["backlist_inc_royalty_yr_eur"] - opt["upfront_cost_eur"]
        res["stmt_rmse_k"] = _stmt_rmse_eur(world, "user_centric_greater_of") * 1e-3
        return res

    res = _compute_step1_from_hours(H_use, fee_use, mode="user_centric_greater_of")
    res["stmt_rmse_k"] = _stmt_rmse_eur(world, "user_centric_greater_of") * 1e-3
    return res


# ---------------------------------------------------------------------------
# STEP 2: Globally Identified Cascading Home-Shelf Attribution (ZERO Flat Ridge!)
# ---------------------------------------------------------------------------
def _eval_lineup_cascade(lineup_names, a_vec, s_vec, q_val, slot_boost=None):
    g_map = {g: i for i, g in enumerate(PUB_GROUPS)}
    starts_by_g = np.zeros(4)
    exam = 1.0
    for k, g_name in enumerate(lineup_names):
        g = g_map[g_name]
        b = slot_boost[k] if slot_boost is not None else 1.0
        a_k = float(np.clip(a_vec[g] * b, 0.0, 0.95))
        s_k = float(np.clip(s_vec[g], 0.0, 1.0))
        starts_by_g[g] += exam * a_k
        exam *= q_val * (1.0 - a_k * s_k)
    return starts_by_g


def _eval_lineup_pbm(lineup_names, a_pbm, gamma_pbm, slot_boost=None):
    g_map = {g: i for i, g in enumerate(PUB_GROUPS)}
    starts_by_g = np.zeros(4)
    for k, g_name in enumerate(lineup_names):
        g = g_map[g_name]
        b = slot_boost[k] if slot_boost is not None else 1.0
        starts_by_g[g] += gamma_pbm[k] * float(np.clip(a_pbm[g] * b, 0.0, 0.95))
    return starts_by_g


def _pack_step2_metrics(st_base, st_comp, st_spot):
    tot_base = float(np.sum(st_base))
    tot_comp = float(np.sum(st_comp))
    tot_spot = float(np.sum(st_spot))
    return {
        "base_starts_by_g": st_base,
        "comp_starts_by_g": st_comp,
        "spot_starts_by_g": st_spot,
        "comp_inc_starts_pp": 100.0 * (tot_comp - tot_base),
        "spot_inc_starts_pp": 100.0 * (tot_spot - tot_base),
        "spot_frontlist_share_pct": 100.0 * float(st_spot[0] / max(tot_spot, 1e-9)),
    }


def _eval_shelves_cascade(a_vec, s_vec, q_val):
    st_base = _eval_lineup_cascade(BASELINE_SHELF_LINEUP, a_vec, s_vec, q_val)
    st_comp = _eval_lineup_cascade(
        OPTIONS["Commuter_Audio_Companion"]["shelf_lineup"], a_vec, s_vec, q_val,
        OPTIONS["Commuter_Audio_Companion"]["slot_appeal_boost"],
    )
    st_spot = _eval_lineup_cascade(
        OPTIONS["Frontlist_Spotlight_Shelf"]["shelf_lineup"], a_vec, s_vec, q_val,
        OPTIONS["Frontlist_Spotlight_Shelf"]["slot_appeal_boost"],
    )
    return _pack_step2_metrics(st_base, st_comp, st_spot)


def _fit_cascade_from_agg(tpl_impr, tpl_starts, templates=SHELF_TEMPLATES, boosts=SHELF_TEMPLATE_BOOSTS, variant="pure_cascade_mle"):
    """Recover globally identifiable Cascade parameters strictly from aggregated (layout, slot) counts!

    Golden (`pure_cascade_mle`): 5-parameter Pure Audio-Player Cascade (a_0..3, q, s=1.0), globally
    identified with zero flat ridge! Because 4 historical layouts carry recorded promo boosts in
    `home_shelf_layouts_2026.tsv`, both `shared_s_mle` (6 params) and `full_dbn_mle` (9 params) are
    ALSO globally identified and agree tightly inside the band!
    """
    n_l, K = tpl_impr.shape
    use_l = list(range(n_l))
    use_k = K
    if variant == "drop_tpl0":
        use_l = list(range(1, n_l))
    elif variant == "drop_tpl1":
        use_l = [i for i in range(n_l) if i != 1]

    impr = tpl_impr[use_l, :use_k].astype(float)
    st = tpl_starts[use_l, :use_k].astype(float)
    obs_p = st / np.maximum(impr, 1.0)
    tpl_arr = np.array([templates[i][:use_k] for i in use_l], dtype=int)
    bst_arr = np.array([boosts[i][:use_k] for i in use_l], dtype=float)

    pure_s1 = variant in ("pure_cascade_mle", "pure_cascade_wls", "pure_cascade_nls",
                          "pure_cascade_pois", "drop_tpl0", "drop_tpl1", "first_half", "second_half")
    shared_s = variant in ("shared_s_mle", "shared_s_wls")

    def unpack(theta):
        a = theta[:4]
        q = theta[4]
        if pure_s1:
            s = np.ones(4)
        elif shared_s:
            s = np.full(4, theta[5])
        else:
            s = theta[5:9]
        return a, s, q

    def predict(theta):
        a, s, q = unpack(theta)
        p = np.zeros((len(use_l), use_k))
        exam = np.ones(len(use_l))
        for k in range(use_k):
            g_k = tpl_arr[:, k]
            a_eff = np.clip(a[g_k] * bst_arr[:, k], 1e-6, 0.95)
            p[:, k] = np.clip(exam * a_eff, 1e-6, 1.0 - 1e-6)
            exam = exam * q * (1.0 - a_eff * s[g_k])
        return p

    def loss(theta):
        p = predict(theta)
        if variant in ("pure_cascade_wls", "shared_s_wls", "full_dbn_wls"):
            return float(np.sum(impr * (obs_p - p) ** 2))
        if variant == "pure_cascade_nls":
            return float(np.sum((obs_p - p) ** 2))
        if variant == "pure_cascade_pois":
            mu = np.maximum(impr * p, 1e-6)
            return float(np.sum(mu - st * np.log(mu)))
        return -float(np.sum(st * np.log(p) + (impr - st) * np.log(1.0 - p)))

    a0 = np.array([
        float(np.sum(st[tpl_arr[:, 0] == g, 0]) / max(np.sum(impr[tpl_arr[:, 0] == g, 0] * bst_arr[tpl_arr[:, 0] == g, 0]), 1.0))
        for g in range(4)
    ])
    if pure_s1:
        x0 = np.concatenate([a0, [0.77]])
        bnds = [(0.02, 0.70)] * 4 + [(0.40, 0.98)]
    elif shared_s:
        x0 = np.concatenate([a0, [0.77], [0.95]])
        bnds = [(0.02, 0.70)] * 4 + [(0.40, 0.98), (0.30, 1.00)]
    else:
        x0 = np.concatenate([a0, [0.77], [0.95, 0.95, 0.95, 0.95]])
        bnds = [(0.02, 0.70)] * 4 + [(0.40, 0.98)] + [(0.30, 1.00)] * 4
    res = minimize(loss, x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-14, "gtol": 1e-10, "maxiter": 500})
    return unpack(res.x)


def _fit_pbm_from_agg(tpl_impr, tpl_starts, templates=SHELF_TEMPLATES, boosts=SHELF_TEMPLATE_BOOSTS):
    """Fit standard Fixed-Position PBM (gamma_k * a_g * boost_{l,k}) directly on aggregated counts!"""
    n_l, K = tpl_impr.shape
    tpl_arr = np.array([templates[i][:K] for i in range(n_l)], dtype=int)
    bst_arr = np.array([boosts[i][:K] for i in range(n_l)], dtype=float)
    impr = tpl_impr.astype(float)
    st = tpl_starts.astype(float)
    a_p = np.array([
        float(np.sum(st[tpl_arr[:, 0] == g, 0]) / max(np.sum(impr[tpl_arr[:, 0] == g, 0] * bst_arr[tpl_arr[:, 0] == g, 0]), 1.0))
        for g in range(4)
    ])
    gamma_p = np.ones(K)
    for _ in range(40):
        for k in range(1, K):
            gamma_p[k] = float(np.sum(st[:, k]) / max(np.sum(impr[:, k] * a_p[tpl_arr[:, k]] * bst_arr[:, k]), 1e-9))
        for g in range(4):
            mk = tpl_arr == g
            g_mat = np.broadcast_to(gamma_p[None, :], tpl_arr.shape) * bst_arr
            a_p[g] = float(np.sum(st[mk]) / max(np.sum(impr[mk] * g_mat[mk]), 1e-9))
        sc = gamma_p[0]
        gamma_p /= sc
        a_p *= sc
    obs_p = st / np.maximum(impr, 1.0)
    pred_p = gamma_p[None, :] * a_p[tpl_arr] * bst_arr
    ss_res = float(np.sum(impr * (obs_p - pred_p) ** 2))
    mean_p = float(np.sum(st) / np.sum(impr))
    ss_tot = float(np.sum(impr * (obs_p - mean_p) ** 2))
    pbm_r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
    return a_p, gamma_p, pbm_r2


def estimate_step2(world, mode="golden", variant="pure_cascade_mle"):
    sh = world["shelf"]
    impr, st = sh["tpl_impr"], sh["tpl_starts"]
    b_comp = OPTIONS["Commuter_Audio_Companion"]["slot_appeal_boost"]
    b_spot = OPTIONS["Frontlist_Spotlight_Shelf"]["slot_appeal_boost"]

    if mode in ("quick", "direct"):
        tpl_arr = np.array(SHELF_TEMPLATES, dtype=int)
        ctr_g = np.array([float(np.sum(st[tpl_arr == g]) / max(np.sum(impr[tpl_arr == g]), 1.0)) for g in range(4)])
        g1 = np.ones(6)
        st_base = _eval_lineup_pbm(BASELINE_SHELF_LINEUP, ctr_g, g1)
        st_comp = _eval_lineup_pbm(OPTIONS["Commuter_Audio_Companion"]["shelf_lineup"], ctr_g, g1, b_comp)
        st_spot = _eval_lineup_pbm(OPTIONS["Frontlist_Spotlight_Shelf"]["shelf_lineup"], ctr_g, g1, b_spot)
        return _pack_step2_metrics(st_base, st_comp, st_spot)

    if mode in ("hurried", "rigorous", "hedge"):
        a_p, g_p, pbm_r2 = _fit_pbm_from_agg(impr, st)
        if mode == "hedge":
            g_p = g_p * 0.94
        st_base = _eval_lineup_pbm(BASELINE_SHELF_LINEUP, a_p, g_p)
        st_comp = _eval_lineup_pbm(OPTIONS["Commuter_Audio_Companion"]["shelf_lineup"], a_p, g_p, b_comp)
        st_spot = _eval_lineup_pbm(OPTIONS["Frontlist_Spotlight_Shelf"]["shelf_lineup"], a_p, g_p, b_spot)
        out = _pack_step2_metrics(st_base, st_comp, st_spot)
        out["pbm_r2"] = pbm_r2
        return out

    if mode == "one_fact":
        a_hat, s_hat, _ = _fit_cascade_from_agg(impr, st, variant="pure_cascade_mle")
        return _eval_shelves_cascade(a_hat, s_hat, 1.0)

    if mode == "over":
        a_hat, _, _ = _fit_cascade_from_agg(impr, st, variant="pure_cascade_mle")
        return _eval_shelves_cascade(a_hat * 0.50, np.ones(4), 0.22)

    if mode == "calibrated":
        a_p, g_p, _ = _fit_pbm_from_agg(impr, st)
        g_geo = np.array([1.0, g_p[1], g_p[1]**2, g_p[1]**3, g_p[1]**4, g_p[1]**5])
        st_base = _eval_lineup_pbm(BASELINE_SHELF_LINEUP, a_p, g_geo)
        st_comp = _eval_lineup_pbm(OPTIONS["Commuter_Audio_Companion"]["shelf_lineup"], a_p, g_geo, b_comp)
        st_spot = _eval_lineup_pbm(OPTIONS["Frontlist_Spotlight_Shelf"]["shelf_lineup"], a_p, g_geo, b_spot)
        return _pack_step2_metrics(st_base, st_comp, st_spot)

    if mode == "generous":
        a_hat, _, _ = _fit_cascade_from_agg(impr, st, variant="pure_cascade_mle")
        g1 = np.ones(6)
        st_base = _eval_lineup_pbm(BASELINE_SHELF_LINEUP, a_hat, g1)
        st_comp = _eval_lineup_pbm(OPTIONS["Commuter_Audio_Companion"]["shelf_lineup"], a_hat, g1, b_comp)
        st_spot = _eval_lineup_pbm(OPTIONS["Frontlist_Spotlight_Shelf"]["shelf_lineup"], a_hat, g1, b_spot)
        return _pack_step2_metrics(st_base, st_comp, st_spot)

    if mode.startswith("cutoff"):
        a_p, g_p, _ = _fit_pbm_from_agg(impr[:, :3], st[:, :3])
        st_base = _eval_lineup_pbm(BASELINE_SHELF_LINEUP[:3], a_p, g_p)
        st_comp = _eval_lineup_pbm(OPTIONS["Commuter_Audio_Companion"]["shelf_lineup"][:3], a_p, g_p, b_comp[:3])
        st_spot = _eval_lineup_pbm(OPTIONS["Frontlist_Spotlight_Shelf"]["shelf_lineup"][:3], a_p, g_p, b_spot[:3])
        return _pack_step2_metrics(st_base, st_comp, st_spot)

    if variant == "first_half":
        a_hat, s_hat, q_hat = _fit_cascade_from_agg(sh["tpl_impr_h1"], sh["tpl_starts_h1"], variant="pure_cascade_mle")
    elif variant == "second_half":
        a_hat, s_hat, q_hat = _fit_cascade_from_agg(sh["tpl_impr_h2"], sh["tpl_starts_h2"], variant="pure_cascade_mle")
    else:
        a_hat, s_hat, q_hat = _fit_cascade_from_agg(impr, st, variant=variant)
    return _eval_shelves_cascade(a_hat, s_hat, q_hat)


# ---------------------------------------------------------------------------
# STEP 3: Exact Periodic Steady-State Bursty FIFO Credit-Wallet Replay (Delta_Bal == 0!)
# ---------------------------------------------------------------------------
def _stationary_poisson_fifo(user_means, cap_months, seed=1001, t_sim=120, burn_in=72):
    rng = np.random.default_rng(seed)
    d_pois = rng.poisson(user_means[:, None], size=(len(user_means), t_sim)).astype(np.int32)
    g, r, e = _run_fifo_wallet_matrix(d_pois, cap_months=cap_months, burn_in=burn_in)
    return e / max(g, 1), r / max(g, 1)


def _estimate_wallet_replay(d_obs, cap_months, variant="empirical_full", seed=2001):
    """Exact periodic steady-state (burn_in >= 72, Delta_Balance == 0.000) burst-preserving FIFO replay!

    Returns (exp_rate, red_rate) so dRed == dExp identically in steady state!
    """
    n_u, t_obs = d_obs.shape
    rng = np.random.default_rng(seed)
    if variant == "empirical_full":
        # 4 full 24-month cycles = 96 months: 72m burn-in + 24m steady-state measurement (exact Delta_Bal = 0!)
        d_ext = np.tile(d_obs, (1, 4))
        g, r, e = _run_fifo_wallet_matrix(d_ext, cap_months=cap_months, burn_in=72)
        return e / max(g, 1), r / max(g, 1)
    if variant == "empirical_burn96":
        d_ext = np.tile(d_obs, (1, 5))
        g, r, e = _run_fifo_wallet_matrix(d_ext, cap_months=cap_months, burn_in=96)
        return e / max(g, 1), r / max(g, 1)
    if variant == "empirical_burn48":
        d_ext = np.tile(d_obs, (1, 3))
        g, r, e = _run_fifo_wallet_matrix(d_ext, cap_months=cap_months, burn_in=48)
        return e / max(g, 1), r / max(g, 1)
    if variant == "empirical_reverse_cycle":
        d_rev = d_obs[:, ::-1]
        d_ext = np.tile(d_rev, (1, 4))
        g, r, e = _run_fifo_wallet_matrix(d_ext, cap_months=cap_months, burn_in=72)
        return e / max(g, 1), r / max(g, 1)
    if variant == "block_boot_12m":
        # 10 consecutive 12m seasonal blocks = 120 months, burn_in = 72
        starts = rng.integers(0, t_obs - 12 + 1, size=(n_u, 10))
        d_sim = np.zeros((n_u, 120), dtype=np.int32)
        for b_i in range(10):
            for dt in range(12):
                d_sim[:, b_i * 12 + dt] = d_obs[np.arange(n_u), starts[:, b_i] + dt]
        g, r, e = _run_fifo_wallet_matrix(d_sim, cap_months=cap_months, burn_in=72)
        return e / max(g, 1), r / max(g, 1)
    if variant in ("user_boot_1", "user_boot_2"):
        idx = rng.integers(0, n_u, size=n_u)
        d_ext = np.tile(d_obs[idx], (1, 4))
        g, r, e = _run_fifo_wallet_matrix(d_ext, cap_months=cap_months, burn_in=72)
        return e / max(g, 1), r / max(g, 1)
    if variant == "half_users_even":
        d_ext = np.tile(d_obs[0::2], (1, 4))
        g, r, e = _run_fifo_wallet_matrix(d_ext, cap_months=cap_months, burn_in=72)
        return e / max(g, 1), r / max(g, 1)
    if variant == "markov_2state_empirical":
        # Semi-parametric 2-state Markov burst/quiet renewal calibrated directly to observed binary bursts (d >= 2)
        burst_ind = (d_obs >= 2).astype(np.int32)
        q2b_num = float(np.sum((burst_ind[:, :-1] == 0) & (burst_ind[:, 1:] == 1)))
        q2b_den = float(np.sum(burst_ind[:, :-1] == 0))
        b2q_num = float(np.sum((burst_ind[:, :-1] == 1) & (burst_ind[:, 1:] == 0)))
        b2q_den = float(np.sum(burst_ind[:, :-1] == 1))
        p_qb_hat = np.clip(q2b_num / max(q2b_den, 1.0), 0.05, 0.50)
        p_bq_hat = np.clip(b2q_num / max(b2q_den, 1.0), 0.20, 0.90)
        b_pool = d_obs[burst_ind == 1]
        q_pool = d_obs[burst_ind == 0]
        # Scale user intensity by empirical user mean relative to population mean
        u_sc = np.clip(d_obs.mean(axis=1) / max(float(d_obs.mean()), 1e-6), 0.25, 2.80)
        d_mk = np.zeros((n_u, 120), dtype=np.int32)
        st_b = rng.random(n_u) < (p_qb_hat / (p_qb_hat + p_bq_hat))
        b_mean = float(b_pool.mean())
        q_mean = float(q_pool.mean())
        for t in range(120):
            lam = np.where(st_b, b_mean, q_mean) * u_sc
            d_mk[:, t] = rng.poisson(lam)
            u_r = rng.random(n_u)
            st_b = np.where(st_b, u_r >= p_bq_hat, u_r < p_qb_hat)
        g, r, e = _run_fifo_wallet_matrix(d_mk, cap_months=cap_months, burn_in=72)
        return e / max(g, 1), r / max(g, 1)
    raise ValueError(variant)


def estimate_step3(world, mode="golden", variant="empirical_full"):
    wal = world["wallet"]
    d_obs = wal["red3_obs"] + wal["unmet3_obs"]
    ann_grants = wal["ann_grants"]
    obs_e3 = wal["obs_cap3_exp_pct"] / 100.0
    obs_r3 = wal["obs_cap3_red_rate"]
    user_means = d_obs.mean(axis=1)

    if mode in ("quick", "direct"):
        red_only = wal["red3_obs"]
        e3_r, r3_r = _estimate_wallet_replay(red_only, cap_months=3, variant="empirical_full")
        e9_r, r9_r = _estimate_wallet_replay(red_only, cap_months=9, variant="empirical_full")
        unlocked = ann_grants * max(0.0, r9_r - r3_r)
        return {
            "exp_rate_cap3_est_pct": 100.0 * e3_r,
            "exp_rate_cap9_pct": 100.0 * e9_r,
            "unlocked_credits_yr": unlocked,
            "rollover_inc_royalty_eur": unlocked * CREDIT_REDEMPTION_ROYALTY_EUR,
            "cap3_redemption_rate": obs_r3,
        }

    if mode in ("hurried", "rigorous", "one_fact", "hedge"):
        e3_p, r3_p = _stationary_poisson_fifo(user_means, cap_months=3, seed=world["seed"] + 31)
        e9_p, r9_p = _stationary_poisson_fifo(user_means, cap_months=9, seed=world["seed"] + 32)
        delta_r = (0.65 if mode == "hedge" else 1.0) * max(0.0, r9_p - r3_p)
        e9_rep = max(0.0, obs_e3 - delta_r) if mode == "hedge" else e9_p
        unlocked = ann_grants * delta_r
        return {
            "exp_rate_cap3_pred_pct": 100.0 * e3_p,
            "exp_rate_cap9_pct": 100.0 * e9_rep,
            "unlocked_credits_yr": unlocked,
            "rollover_inc_royalty_eur": unlocked * CREDIT_REDEMPTION_ROYALTY_EUR,
            "cap3_redemption_rate": r3_p,
        }

    if mode == "calibrated":
        rng_c = np.random.default_rng(world["seed"] + 35)
        u_vars = np.maximum(d_obs.var(axis=1, ddof=1), user_means * 1.15 + 1e-4)
        pos = user_means > 1e-4
        d_nb = np.zeros((len(user_means), 120), dtype=np.int32)
        p_nb = np.clip(user_means[pos] / u_vars[pos], 0.04, 0.98)
        r_nb = np.maximum(user_means[pos] * p_nb / np.maximum(1.0 - p_nb, 0.02), 0.05)
        d_nb[pos] = rng_c.negative_binomial(r_nb[:, None], p_nb[:, None], size=(int(np.sum(pos)), 120)).astype(np.int32)
        g3, r3, e3 = _run_fifo_wallet_matrix(d_nb, cap_months=3, burn_in=72)
        g9, r9, e9 = _run_fifo_wallet_matrix(d_nb, cap_months=9, burn_in=72)
        unlocked = ann_grants * max(0.0, (r9 / g9) - (r3 / g3))
        return {
            "exp_rate_cap3_pred_pct": 100.0 * (e3 / g3),
            "exp_rate_cap9_pct": 100.0 * (e9 / g9),
            "unlocked_credits_yr": unlocked,
            "rollover_inc_royalty_eur": unlocked * CREDIT_REDEMPTION_ROYALTY_EUR,
            "cap3_redemption_rate": r3 / g3,
        }

    if mode in ("over", "generous"):
        unlocked = ann_grants * obs_e3 * (1.35 if mode == "over" else 1.25)
        return {
            "exp_rate_cap9_pct": 0.0,
            "unlocked_credits_yr": unlocked,
            "rollover_inc_royalty_eur": unlocked * CREDIT_REDEMPTION_ROYALTY_EUR,
            "cap3_redemption_rate": 1.0,
        }

    if mode.startswith("cutoff"):
        d_short = d_obs[:, -6:]
        e3_s, r3_s = _stationary_poisson_fifo(d_short.mean(axis=1), cap_months=3, seed=world["seed"] + 41)
        e9_s, r9_s = _stationary_poisson_fifo(d_short.mean(axis=1), cap_months=9, seed=world["seed"] + 42)
        unlocked = ann_grants * max(0.0, r9_s - r3_s)
        return {
            "exp_rate_cap9_pct": 100.0 * e9_s,
            "unlocked_credits_yr": unlocked,
            "rollover_inc_royalty_eur": unlocked * CREDIT_REDEMPTION_ROYALTY_EUR,
            "cap3_redemption_rate": r3_s,
        }

    e3_est, r3_est = _estimate_wallet_replay(d_obs, cap_months=3, variant=variant, seed=world["seed"] + 51)
    e9_est, r9_est = _estimate_wallet_replay(d_obs, cap_months=9, variant=variant, seed=world["seed"] + 52)
    unlocked = ann_grants * max(0.0, r9_est - r3_est)
    return {
        "exp_rate_cap3_est_pct": 100.0 * e3_est,
        "exp_rate_cap9_pct": 100.0 * e9_est,
        "unlocked_credits_yr": unlocked,
        "rollover_inc_royalty_eur": unlocked * CREDIT_REDEMPTION_ROYALTY_EUR,
        "cap3_redemption_rate": r3_est,
    }


# ---------------------------------------------------------------------------
# COMBINE: FY2027 Net Incremental Contribution & Binding 42.0% Margin Screen
# ---------------------------------------------------------------------------
def evaluate_options(world, s1, s2, s3):
    contribs = {}
    margins = {}

    # 1. Commuter_Audio_Companion (GOLDEN WINNER)
    c_cfg = OPTIONS["Commuter_Audio_Companion"]
    inc_starts_c = c_cfg["fy27_shelf_sessions"] * (s2["comp_inc_starts_pp"] / 100.0)
    delta_mf_c = c_cfg["fy27_shelf_sessions"] * float(s2["comp_starts_by_g"][0] - s2["base_starts_by_g"][0])
    delta_oth_c = c_cfg["fy27_shelf_sessions"] * float(
        np.sum(s2["comp_starts_by_g"][1:]) - np.sum(s2["base_starts_by_g"][1:])
    )
    shelf_rev_c = inc_starts_c * c_cfg["net_rev_per_inc_start_eur"]
    shelf_roy_c = (
        max(0.0, delta_mf_c) * c_cfg["royalty_per_frontlist_start_eur"]
        + max(0.0, delta_oth_c) * c_cfg["royalty_per_other_start_eur"]
    )
    ret_rev_c = c_cfg["retained_std_sub_months"] * STD_MONTHLY_EX_VAT_EUR
    ret_roy_mult = 2.05 if s1.get("over_all_floor") else 1.0
    ret_roy_c = c_cfg["retained_std_sub_months"] * s3["cap3_redemption_rate"] * CREDIT_REDEMPTION_ROYALTY_EUR * ret_roy_mult
    gross_rev_c = shelf_rev_c + ret_rev_c
    gross_cost_c = shelf_roy_c + ret_roy_c
    net_c = gross_rev_c - gross_cost_c - c_cfg["upfront_cost_eur"]
    contribs["Commuter_Audio_Companion"] = float(net_c)
    margins["Commuter_Audio_Companion"] = float((gross_rev_c - gross_cost_c) / max(gross_rev_c, 1.0))

    # 2. Unlimited_Backlist_Pass (WINS WHEN S1 LOST; VIOLATES BINDING 42.0% MARGIN FLOOR ON GOLDEN!)
    contribs["Unlimited_Backlist_Pass"] = float(s1["backlist_net_contrib_eur"])
    margins["Unlimited_Backlist_Pass"] = float(s1["backlist_gross_margin_pct"] / 100.0)

    # 3. Frontlist_Spotlight_Shelf (WINS WHEN S2 LOST / UNDER RIGOROUS FIXED-POSITION PBM!)
    s_cfg = OPTIONS["Frontlist_Spotlight_Shelf"]
    inc_starts_s = s_cfg["fy27_shelf_sessions"] * (s2["spot_inc_starts_pp"] / 100.0)
    delta_mf_s = s_cfg["fy27_shelf_sessions"] * float(s2["spot_starts_by_g"][0] - s2["base_starts_by_g"][0])
    delta_oth_s = s_cfg["fy27_shelf_sessions"] * float(
        np.sum(s2["spot_starts_by_g"][1:]) - np.sum(s2["base_starts_by_g"][1:])
    )
    gross_rev_s = inc_starts_s * s_cfg["net_rev_per_inc_start_eur"]
    gross_cost_s = (
        max(0.0, delta_mf_s) * s_cfg["royalty_per_frontlist_start_eur"]
        + max(0.0, delta_oth_s) * s_cfg["royalty_per_other_start_eur"]
    )
    net_s = gross_rev_s - gross_cost_s - s_cfg["upfront_cost_eur"]
    contribs["Frontlist_Spotlight_Shelf"] = float(net_s)
    margins["Frontlist_Spotlight_Shelf"] = float((gross_rev_s - gross_cost_s) / max(abs(gross_rev_s), 1.0))

    # 4. Rollover_Credit_Plus (WINS WHEN S3 LOST / UNDER DIRECT REDEEMED-ONLY OR RIGOROUS POISSON!)
    r_cfg = OPTIONS["Rollover_Credit_Plus"]
    gross_rev_r = r_cfg["retention_rev_lift_eur"]
    gross_cost_r = s3["rollover_inc_royalty_eur"]
    net_r = gross_rev_r - gross_cost_r - r_cfg["upfront_cost_eur"]
    contribs["Rollover_Credit_Plus"] = float(net_r)
    margins["Rollover_Credit_Plus"] = float((gross_rev_r - gross_cost_r) / max(gross_rev_r, 1.0))

    # 5. Podcast_AdFree_Club (5th option / over-correction winner)
    p_cfg = OPTIONS["Podcast_AdFree_Club"]
    gross_rev_p = p_cfg["gross_incremental_rev_eur"]
    gross_cost_p = gross_rev_p * p_cfg["creator_rev_share"]
    net_p = gross_rev_p - gross_cost_p - p_cfg["upfront_cost_eur"]
    contribs["Podcast_AdFree_Club"] = float(net_p)
    margins["Podcast_AdFree_Club"] = float((gross_rev_p - gross_cost_p) / max(gross_rev_p, 1.0))

    return contribs, margins


def build_spec(seed=PRIMARY_SEED):
    world = simulate_klangwerk_platform(seed)

    t_s1, t_s2, t_s3 = world["truth"]["s1"], world["truth"]["s2"], world["truth"]["s3"]
    truth_c, truth_m = evaluate_options(world, t_s1, t_s2, t_s3)

    g_s1 = estimate_step1(world, "golden", "exact_post_uc")
    g_s2 = estimate_step2(world, "golden", "pure_cascade_mle")
    g_s3 = estimate_step3(world, "golden", "empirical_full")
    gold_c, gold_m = evaluate_options(world, g_s1, g_s2, g_s3)

    s1_vars = [
        estimate_step1(world, "golden", v)
        for v in ("exact_post_uc", "blended_user", "post_6m_mean", "post_6m_median", "last_4m_mean",
                  "mc_uptake_1", "mc_uptake_2", "winsor_995", "drop_lt1hr", "season_m05pct", "split_even")
    ]
    s2_vars = [
        estimate_step2(world, "golden", v)
        for v in ("pure_cascade_mle", "pure_cascade_wls", "pure_cascade_nls", "pure_cascade_pois",
                  "shared_s_mle", "shared_s_wls", "full_dbn_mle", "drop_tpl0", "first_half")
    ]
    s3_vars = [
        estimate_step3(world, "golden", v)
        for v in ("empirical_full", "empirical_burn96", "empirical_burn48", "empirical_reverse_cycle",
                  "block_boot_12m", "user_boot_1", "user_boot_2", "half_users_even")
    ]

    fam_combos = [
        (s1_vars[0], s2_vars[0], s3_vars[0]),
        (s1_vars[1], s2_vars[0], s3_vars[0]),
        (s1_vars[2], s2_vars[0], s3_vars[0]),
        (s1_vars[3], s2_vars[1], s3_vars[1]),
        (s1_vars[4], s2_vars[2], s3_vars[2]),
        (s1_vars[5], s2_vars[3], s3_vars[3]),
        (s1_vars[6], s2_vars[4], s3_vars[4]),
        (s1_vars[7], s2_vars[5], s3_vars[5]),
        (s1_vars[8], s2_vars[6], s3_vars[6]),
        (s1_vars[9], s2_vars[7], s3_vars[7]),
        (s1_vars[10], s2_vars[8], s3_vars[1]),
        (s1_vars[1], s2_vars[6], s3_vars[3]),
        (s1_vars[2], s2_vars[4], s3_vars[4]),
        (s1_vars[6], s2_vars[6], s3_vars[6]),
        (s1_vars[7], s2_vars[1], s3_vars[2]),
        (s1_vars[8], s2_vars[8], s3_vars[7]),
    ]
    fam_c_list = [evaluate_options(world, a, b, c)[0] for a, b, c in fam_combos]

    h_s1, h_s2, h_s3 = estimate_step1(world, "hurried"), estimate_step2(world, "hurried"), estimate_step3(world, "hurried")
    d_s1, d_s2, d_s3 = estimate_step1(world, "direct"), estimate_step2(world, "direct"), estimate_step3(world, "direct")
    r_s1, r_s2, r_s3 = estimate_step1(world, "rigorous"), estimate_step2(world, "rigorous"), estimate_step3(world, "rigorous")
    ov_s1, ov_s2, ov_s3 = estimate_step1(world, "over"), estimate_step2(world, "over"), estimate_step3(world, "over")
    of_s1, of_s2, of_s3 = estimate_step1(world, "one_fact"), estimate_step2(world, "one_fact"), estimate_step3(world, "one_fact")

    direct_c, _ = evaluate_options(world, d_s1, d_s2, d_s3)
    rig_c, _ = evaluate_options(world, r_s1, r_s2, r_s3)

    gen_s1, gen_s2, gen_s3 = estimate_step1(world, "generous"), estimate_step2(world, "generous"), estimate_step3(world, "generous")
    cal_s1, cal_s2, cal_s3 = estimate_step1(world, "calibrated"), estimate_step2(world, "calibrated"), estimate_step3(world, "calibrated")
    hdg_s1, hdg_s2, hdg_s3 = estimate_step1(world, "hedge"), estimate_step2(world, "hedge"), estimate_step3(world, "hedge")
    cut_s1, cut_s2, cut_s3 = estimate_step1(world, "cutoff"), estimate_step2(world, "cutoff"), estimate_step3(world, "cutoff")
    cut2_s1 = estimate_step1(world, "cutoff:trim40")

    gen_c, _ = evaluate_options(world, gen_s1, gen_s2, gen_s3)
    cal_c, _ = evaluate_options(world, cal_s1, cal_s2, cal_s3)
    hdg_c, _ = evaluate_options(world, hdg_s1, hdg_s2, hdg_s3)
    cut_c, _ = evaluate_options(world, cut_s1, cut_s2, cut_s3)
    cut2_c, _ = evaluate_options(world, cut2_s1, cut_s2, cut_s3)
    cut3_c, _ = evaluate_options(world, g_s1, cut_s2, cut_s3)

    lattice = {}
    for k_tuple in [("S1",), ("S2",), ("S3",), ("S1", "S2"), ("S1", "S3"), ("S2", "S3"), ("S1", "S2", "S3")]:
        key = "+".join(k_tuple)
        use1 = h_s1 if "S1" in k_tuple else g_s1
        use2 = h_s2 if "S2" in k_tuple else g_s2
        use3 = h_s3 if "S3" in k_tuple else g_s3
        lattice[key], _ = evaluate_options(world, use1, use2, use3)

    scale = 1e-3
    def _sc(d):
        return {k: round(v * scale, 2) for k, v in d.items()}

    members = {}
    for name in sorted(OPTIONS):
        members[name] = {
            "truth": round(truth_c[name] * scale, 2),
            "golden": round(gold_c[name] * scale, 2),
            "family": [round(fc[name] * scale, 2) for fc in fam_c_list],
            "routes": {
                "direct": round(direct_c[name] * scale, 2),
                "rigorous": round(rig_c[name] * scale, 2),
            },
        }

    lat_k = {k: _sc(v) for k, v in lattice.items()}
    over_s1_c, _ = evaluate_options(world, ov_s1, g_s2, g_s3)
    over_s2_c, _ = evaluate_options(world, g_s1, ov_s2, g_s3)
    over_s3_c, _ = evaluate_options(world, g_s1, g_s2, ov_s3)
    of_s1_c, _ = evaluate_options(world, of_s1, g_s2, g_s3)
    of_s2_c, _ = evaluate_options(world, g_s1, of_s2, g_s3)
    of_s3_c, _ = evaluate_options(world, g_s1, g_s2, of_s3)

    def _step_lat(step_id, g_val, h_val):
        return {
            k: (h_val if step_id in k.split("+") else g_val)
            for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")
        }

    figures = [
        # Step 1
        {
            "id": "F1a_fy26_major_frontlist_eur_k",
            "step": "Step1",
            "weight": 1.0,
            "golden": round(g_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
            "family": [round(a["fy26_mf_royalty_yr_eur"] * 1e-3, 2) for a, _, _ in fam_combos],
            "lattice": _step_lat("S1", round(g_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2), round(h_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2)),
            "routes": {
                "rigorous": round(r_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
                "generous": round(gen_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
                "calibrated": round(cal_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
                "hedge": round(hdg_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
                "cutoff": round(cut_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
            },
        },
        {
            "id": "F1b_backlist_inc_royalty_eur_k",
            "step": "Step1",
            "weight": 1.0,
            "golden": round(g_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
            "family": [round(a["backlist_inc_royalty_yr_eur"] * 1e-3, 2) for a, _, _ in fam_combos],
            "lattice": _step_lat("S1", round(g_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2), round(h_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2)),
            "routes": {
                "rigorous": round(r_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
                "generous": round(gen_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
                "calibrated": round(cal_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
                "hedge": round(hdg_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
                "cutoff": round(cut_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
            },
        },
        {
            "id": "F1c_backlist_gross_margin_pct",
            "step": "Step1",
            "weight": 1.0,
            "golden": round(g_s1["backlist_gross_margin_pct"], 2),
            "family": [round(a["backlist_gross_margin_pct"], 2) for a, _, _ in fam_combos],
            "lattice": _step_lat("S1", round(g_s1["backlist_gross_margin_pct"], 2), round(h_s1["backlist_gross_margin_pct"], 2)),
            "routes": {
                "rigorous": round(r_s1["backlist_gross_margin_pct"], 2),
                "generous": round(gen_s1["backlist_gross_margin_pct"], 2),
                "calibrated": round(cal_s1["backlist_gross_margin_pct"], 2),
                "hedge": round(hdg_s1["backlist_gross_margin_pct"], 2),
                "cutoff": round(cut_s1["backlist_gross_margin_pct"], 2),
            },
        },
        # Step 2
        {
            "id": "F2a_companion_inc_starts_pp",
            "step": "Step2",
            "weight": 1.0,
            "golden": round(g_s2["comp_inc_starts_pp"], 2),
            "family": [round(b["comp_inc_starts_pp"], 2) for _, b, _ in fam_combos],
            "lattice": _step_lat("S2", round(g_s2["comp_inc_starts_pp"], 2), round(h_s2["comp_inc_starts_pp"], 2)),
            "routes": {
                "rigorous": round(r_s2["comp_inc_starts_pp"], 2),
                "generous": round(gen_s2["comp_inc_starts_pp"], 2),
                "calibrated": round(cal_s2["comp_inc_starts_pp"], 2),
                "hedge": round(hdg_s2["comp_inc_starts_pp"], 2),
                "cutoff": round(cut_s2["comp_inc_starts_pp"], 2),
            },
        },
        {
            "id": "F2b_spotlight_inc_starts_pp",
            "step": "Step2",
            "weight": 1.0,
            "golden": round(g_s2["spot_inc_starts_pp"], 2),
            "family": [round(b["spot_inc_starts_pp"], 2) for _, b, _ in fam_combos],
            "lattice": _step_lat("S2", round(g_s2["spot_inc_starts_pp"], 2), round(h_s2["spot_inc_starts_pp"], 2)),
            "routes": {
                "rigorous": round(r_s2["spot_inc_starts_pp"], 2),
                "generous": round(gen_s2["spot_inc_starts_pp"], 2),
                "calibrated": round(cal_s2["spot_inc_starts_pp"], 2),
                "hedge": round(hdg_s2["spot_inc_starts_pp"], 2),
                "cutoff": round(cut_s2["spot_inc_starts_pp"], 2),
            },
        },
        {
            "id": "F2c_spotlight_frontlist_share_pct",
            "step": "Step2",
            "weight": 1.0,
            "golden": round(g_s2["spot_frontlist_share_pct"], 2),
            "family": [round(b["spot_frontlist_share_pct"], 2) for _, b, _ in fam_combos],
            "lattice": _step_lat("S2", round(g_s2["spot_frontlist_share_pct"], 2), round(h_s2["spot_frontlist_share_pct"], 2)),
            "routes": {
                "rigorous": round(r_s2["spot_frontlist_share_pct"], 2),
                "generous": round(gen_s2["spot_frontlist_share_pct"], 2),
                "calibrated": round(cal_s2["spot_frontlist_share_pct"], 2),
                "hedge": round(hdg_s2["spot_frontlist_share_pct"], 2),
                "cutoff": round(cut_s2["spot_frontlist_share_pct"], 2),
            },
        },
        # Step 3
        {
            "id": "F3a_cap9_expiry_rate_pct",
            "step": "Step3",
            "weight": 1.0,
            "golden": round(g_s3["exp_rate_cap9_pct"], 2),
            "family": [round(c["exp_rate_cap9_pct"], 2) for _, _, c in fam_combos],
            "lattice": _step_lat("S3", round(g_s3["exp_rate_cap9_pct"], 2), round(h_s3["exp_rate_cap9_pct"], 2)),
            "routes": {
                "rigorous": round(r_s3["exp_rate_cap9_pct"], 2),
                "generous": round(gen_s3["exp_rate_cap9_pct"], 2),
                "calibrated": round(cal_s3["exp_rate_cap9_pct"], 2),
                "hedge": round(hdg_s3["exp_rate_cap9_pct"], 2),
                "cutoff": round(cut_s3["exp_rate_cap9_pct"], 2),
            },
        },
        {
            "id": "F3b_unlocked_credits_yr_k",
            "step": "Step3",
            "weight": 1.0,
            "golden": round(g_s3["unlocked_credits_yr"] * 1e-3, 2),
            "family": [round(c["unlocked_credits_yr"] * 1e-3, 2) for _, _, c in fam_combos],
            "lattice": _step_lat("S3", round(g_s3["unlocked_credits_yr"] * 1e-3, 2), round(h_s3["unlocked_credits_yr"] * 1e-3, 2)),
            "routes": {
                "rigorous": round(r_s3["unlocked_credits_yr"] * 1e-3, 2),
                "generous": round(gen_s3["unlocked_credits_yr"] * 1e-3, 2),
                "calibrated": round(cal_s3["unlocked_credits_yr"] * 1e-3, 2),
                "hedge": round(hdg_s3["unlocked_credits_yr"] * 1e-3, 2),
                "cutoff": round(cut_s3["unlocked_credits_yr"] * 1e-3, 2),
            },
        },
        {
            "id": "F3c_rollover_inc_royalty_eur_k",
            "step": "Step3",
            "weight": 1.0,
            "golden": round(g_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
            "family": [round(c["rollover_inc_royalty_eur"] * 1e-3, 2) for _, _, c in fam_combos],
            "lattice": _step_lat("S3", round(g_s3["rollover_inc_royalty_eur"] * 1e-3, 2), round(h_s3["rollover_inc_royalty_eur"] * 1e-3, 2)),
            "routes": {
                "rigorous": round(r_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
                "generous": round(gen_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
                "calibrated": round(cal_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
                "hedge": round(hdg_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
                "cutoff": round(cut_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
            },
        },
    ]

    stumps = {
        "S1": {
            "axis": "who",
            "opens": "Unlimited_Backlist_Pass",
            "said_out_loud": (
                "Under Klangwerk's bilateral licensing agreements, publisher payouts are settled via "
                "subscriber-level User-Centric revenue pools with publisher-level Greater-Of per-hour "
                "minimums after Q2 2026 imprint acquisitions rather than platform-aggregate pro-rata shares"
            ),
            "steps_left": 4,
            "precedents": ["L28", "L58"],
            "sides": {"over": _sc(over_s1_c)},
            "one_fact_shortcut": {
                "members": _sc(of_s1_c),
                "figures": {
                    "F1a_fy26_major_frontlist_eur_k": round(of_s1["fy26_mf_royalty_yr_eur"] * 1e-3, 2),
                    "F1b_backlist_inc_royalty_eur_k": round(of_s1["backlist_inc_royalty_yr_eur"] * 1e-3, 2),
                    "F1c_backlist_gross_margin_pct": round(of_s1["backlist_gross_margin_pct"], 2),
                },
            },
        },
        "S2": {
            "axis": "against",
            "opens": "Frontlist_Spotlight_Shelf",
            "said_out_loud": (
                "Home-Shelf listeners scan top-to-bottom under Cascading examination with click-stopping "
                "and scroll abandonment across the aggregated (layout, slot) logs, so fixed-position PBM "
                "double-counts stacked top slots"
            ),
            "steps_left": 4,
            "precedents": ["L08", "N01"],
            "sides": {"over": _sc(over_s2_c)},
            "one_fact_shortcut": {
                "members": _sc(of_s2_c),
                "figures": {
                    "F2a_companion_inc_starts_pp": round(of_s2["comp_inc_starts_pp"], 2),
                    "F2b_spotlight_inc_starts_pp": round(of_s2["spot_inc_starts_pp"], 2),
                    "F2c_spotlight_frontlist_share_pct": round(of_s2["spot_frontlist_share_pct"], 2),
                },
            },
        },
        "S3": {
            "axis": "when",
            "opens": "Commuter_Audio_Companion",
            "said_out_loud": (
                "Standard-plan subscribers exhibit burst-and-drought monthly credit demand partially "
                "truncated by cap=3 wallet stockouts, so reconstructing zero-balance unlock attempts "
                "and running burst-preserving stateful FIFO wallet replay from 3 to 9 months unlocks "
                "far more paid publisher redemptions than redeemed-only replay or stationary Poisson predicts"
            ),
            "steps_left": 4,
            "precedents": ["L11", "L28"],
            "sides": {"over": _sc(over_s3_c)},
            "one_fact_shortcut": {
                "members": _sc(of_s3_c),
                "figures": {
                    "F3a_cap9_expiry_rate_pct": round(of_s3["exp_rate_cap9_pct"], 2),
                    "F3b_unlocked_credits_yr_k": round(of_s3["unlocked_credits_yr"] * 1e-3, 2),
                    "F3c_rollover_inc_royalty_eur_k": round(of_s3["rollover_inc_royalty_eur"] * 1e-3, 2),
                },
            },
        },
    }

    steps = {
        "Step1": {
            "title": "Bipartite User-Centric publisher royalty settlement and Greater-Of floor valuation",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Cascading Home-Shelf examination and top-slot stopping attribution",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Stateful bursty FIFO credit-wallet rollover inventory trade-off",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    falsification = {
        "check": (
            "Post-transfer 6-month (2026-04..2026-09) publisher royalty remittance statement RMSE (EUR k/month) "
            "across Major_Frontlist, Major_Backlist, and Indie_Audio (truth = irreducible EUR 0.32k FX/rounding noise)"
        ),
        "observes_target": False,
        "truth": 0.0,
        "golden": round(g_s1["stmt_rmse_k"], 2),
        "rivals": {
            "rigorous_pro_rata": round(r_s1["stmt_rmse_k"], 2),
            "one_fact_prorata_floor": round(of_s1["stmt_rmse_k"], 2),
            "calibrated_pre_imprint": round(cal_s1["stmt_rmse_k"], 2),
            "hedge_uc_no_floor": round(hdg_s1["stmt_rmse_k"], 2),
        },
    }

    spec = {
        "task": "ag_task15",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "steps": steps,
        "lattice": lat_k,
        "figures": figures,
        "falsification": falsification,
        "run_routes": {
            "generous": _sc(gen_c),
            "calibrated": _sc(cal_c),
            "hedge": _sc(hdg_c),
            "cutoff": _sc(cut_c),
            "cutoff:trim40": _sc(cut2_c),
            "cutoff:slots_only": _sc(cut3_c),
        },
    }
    return spec, world, {
        "gold_c": gold_c, "gold_m": gold_m, "truth_c": truth_c, "truth_m": truth_m,
        "g_s1": g_s1, "g_s2": g_s2, "g_s3": g_s3,
        "r_s1": r_s1, "r_s2": r_s2, "r_s3": r_s3,
        "d_s1": d_s1, "d_s2": d_s2, "d_s3": d_s3,
        "of_s1": of_s1, "of_s2": of_s2, "of_s3": of_s3,
        "s1_vars": s1_vars, "s2_vars": s2_vars, "s3_vars": s3_vars,
    }


def verify_multi_seed_and_cartesian():
    seeds = [20260930, 20261001, 20261002, 20261003, 20261004]
    print("=== 5-SEED STABILITY AUDIT ===")
    all_ok = True
    for sd in seeds:
        sp, _, info = build_spec(sd)
        rows, lvl = corelib.check(sp)
        winner = max(info["gold_c"], key=lambda k: info["gold_c"][k])
        s1_win = max(sp["lattice"]["S1"], key=lambda k: sp["lattice"]["S1"][k])
        s2_win = max(sp["lattice"]["S2"], key=lambda k: sp["lattice"]["S2"][k])
        s3_win = max(sp["lattice"]["S3"], key=lambda k: sp["lattice"]["S3"][k])
        ref_win = max(sp["lattice"]["S1+S2+S3"], key=lambda k: sp["lattice"]["S1+S2+S3"][k])
        fails = [r[0] for r in rows if r[1] == "FAIL"]
        print(
            "  seed=%d | level=%d | gold=%s (+%.1fk, %.1f%%) | bl_mgn=%.1f%% | S1=%s | S2=%s | S3=%s | reflex=%s | fails=%s"
            % (
                sd, lvl, winner, info["gold_c"][winner] * 1e-3, 100.0 * info["gold_m"][winner],
                100.0 * info["gold_m"]["Unlimited_Backlist_Pass"],
                s1_win, s2_win, s3_win, ref_win, fails or "none",
            )
        )
        if lvl != 5 or winner != "Commuter_Audio_Companion":
            all_ok = False
    return all_ok


if __name__ == "__main__":
    spec, world, info = build_spec(PRIMARY_SEED)
    print("=== GOLDEN FY2027 OPTION ECONOMICS (EUR k & Gross Contribution Margin %) ===")
    for k in sorted(OPTIONS):
        m_pct = 100.0 * info["gold_m"][k]
        ok_m = info["gold_m"][k] >= MARGIN_FLOOR
        ok_u = OPTIONS[k]["upfront_cost_eur"] <= UPFRONT_CAP_EUR
        print(
            "  %-28s  upfront=EUR %5.0fk  net=+EUR %6.2fk  gross_mgn=%5.1f%%  eligible=%s"
            % (
                k, OPTIONS[k]["upfront_cost_eur"] * 1e-3, info["gold_c"][k] * 1e-3, m_pct,
                "YES" if (ok_m and ok_u) else "NO (violates 42% margin floor)",
            )
        )
    print("\n=== STEP 2 IDENTIFIABILITY CHECK (Pure Cascade vs Shared-s vs Full 9-param DBN) ===")
    for vnm, vobj in zip(("pure_cascade_mle", "shared_s_mle", "full_dbn_mle"),
                         (info["s2_vars"][0], info["s2_vars"][4], info["s2_vars"][6])):
        print("  %-18s comp=+%.2f pp  spot=+%.2f pp  mf_sh=%.2f%%"
              % (vnm, vobj["comp_inc_starts_pp"], vobj["spot_inc_starts_pp"], vobj["spot_frontlist_share_pct"]))
    print("\n=== NON-TARGET DIAGNOSTICS ===")
    print("  Step 1 Post-transfer stmt RMSE: golden=EUR %.2fk vs pro_rata=EUR %.2fk" % (info["g_s1"]["stmt_rmse_k"], info["r_s1"]["stmt_rmse_k"]))
    print("  Step 2 Aggregated PBM R^2: %.4f | Cascade Slot-2 drop ratio: %.3f (PBM=1.000)" % (info["r_s2"].get("pbm_r2", 0.0), world["shelf"]["cascade_slot2_ratio"]))
    print("  Step 3 Steady-State cap=3 expiry: %.2f%% (Poisson pred: %.2f%%) | cap=9: %.2f%% | direct unlocked=%.2fk vs Poisson=%.2fk vs golden=%.2fk | Fano=%.2f"
          % (world["wallet"]["obs_cap3_exp_pct"], info["r_s3"].get("exp_rate_cap3_pred_pct", 0.0),
             info["g_s3"]["exp_rate_cap9_pct"], info["d_s3"]["unlocked_credits_yr"]*1e-3,
             info["r_s3"]["unlocked_credits_yr"]*1e-3, info["g_s3"]["unlocked_credits_yr"]*1e-3,
             world["wallet"]["fano_median"]))
    print()
    rc = corelib.run(spec)
    print()
    flips, min_gap = 0, 1e9
    for a in info["s1_vars"]:
        for b in info["s2_vars"]:
            for c in info["s3_vars"]:
                cs, ms = evaluate_options(world, a, b, c)
                win = max(cs, key=lambda k: cs[k])
                if win != "Commuter_Audio_Companion" or ms["Unlimited_Backlist_Pass"] >= MARGIN_FLOOR:
                    flips += 1
                runner = max(v for k, v in cs.items() if k != "Commuter_Audio_Companion")
                min_gap = min(min_gap, (cs["Commuter_Audio_Companion"] - runner) * 1e-3)
    print("Cartesian 11x9x8 = 792 combos: flips=%d, min_lead=+EUR %.2fk" % (flips, min_gap))
    ok5 = verify_multi_seed_and_cartesian()
    sys.exit(0 if (rc == 0 and ok5 and flips == 0) else 1)
