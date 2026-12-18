#!/usr/bin/env python3
"""task40/generator/core.py -- Unified Coupled Production SaaS Database & Core Proof (Architecture v2).

World: Alderbrook Systems Ltd (Manchester / London / Edinburgh, UK; GBP; as-of 31 December 2026).
Product: RelayOps (B2B SaaS workflow & API observability platform).
Decision: Identify the first FY2027 quarter (2027-Q1 to 2027-Q4, or No FY2027 Trigger) in which
Recognized Contracted Net ARR reaches or exceeds the GBP 42.00M Series C Tranche B milestone.

Combine equation (multi_period_trajectory_or_timing / multiplicative_or_ratio_composition):
    ARR(q) = B0 * R_net(q) + N_contracted(q),   q in {2027-Q1, 2027-Q2, 2027-Q3, 2027-Q4}

Three genuinely distinct, independent Level-5 hard steps on ONE unified coupled SaaS lifecycle database:
  - Step 1 (reconciliation_or_entity_linkage): Reconciled 31 Dec 2026 Opening Base ARR (B0) via
    parent-subsidiary seat-pool ownership closure, bank remittance settlement matching, credit-memo
    classification (overlap reversals vs one-time P1 SLA outage credits), and proration annualization.
  - Step 2 (definition_or_measurement_judgment): FY2027 Q1-Q4 Contractually Recognized New-Logo,
    Multi-Year Ramp, and Annual Committed-Minimum API Ratchet Additions (N_contracted(q)) under the
    Series C Covenant & RevOps ARR Recognition Memo (bundled PS carve-out, unwaived 90-day break
    clauses, deployment-architecture provisioning slippage, and sustained 3-month minimum ratchets).
  - Step 3 (model_or_estimator_choice -- ONLY modeling/estimation step): FY2027 Q1-Q4 Cumulative
    Installed-Base Net Dollar Retention Path (R_net(q)) via unpartitioned 6-feature Joint Mixture-Cure
    Renewal-Gate & Posterior-Embeddedness Expansion MLE separating platform-embedded cure incidence
    from accelerating discretionary disengagement latency across 12m, 24m, and maturing 36m renewal walls.
"""
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 4042026
QUARTERS = ("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")
MILESTONE_GBP_M = 42.00

# Standard discrete quarterly seat-pack price grid (creates realistic value/date collisions)
SEAT_PACK_GRID_QTR_GBP = np.array([3750.0, 7500.0, 12500.0, 18750.0, 25000.0])

# Calendar quarter indexing: 0 = 2022-Q1, ..., 19 = 2026-Q4; 20 = 2027-Q1, ..., 23 = 2027-Q4
Q_2024_Q1 = 8
Q_2026_Q4 = 19
Q_2027_Q1 = 20
Q_2027_Q4 = 23


def _sigmoid(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def _feature_matrix(wh_cnt, sso_flag, multi_reg, util_delta, sponsor_turn, esc_tix):
    """Transform six domain-native workspace telemetry observables into standardized design features."""
    f0 = (np.log1p(wh_cnt) - 1.35) / 0.70            # log1p(webhook_integrations_cnt)
    f1 = sso_flag.astype(float)                       # sso_enforced_flag (0/1)
    f2 = multi_reg.astype(float)                      # multi_region_flag (0/1)
    f3 = (-util_delta) / 0.12                         # seat utilization contraction severity (higher = worse drop)
    f4 = sponsor_turn.astype(float)                   # sponsor_turnover_flag (0/1)
    f5 = (np.log1p(esc_tix) - 0.85) / 0.55            # log1p(escalated_tickets_qtr)
    return np.column_stack([f0, f1, f2, f3, f4, f5])


def build_production_saas_database(seed=SEED):
    """Build ONE unified coupled production SaaS database for Alderbrook Systems Ltd (2022-2027).

    Every existing organisation (ORG-0001..ORG-3847) has ONE non-contradictory corporate hierarchy,
    ONE domain-native workspace telemetry profile, and ONE longitudinal subscription renewal history
    from signup through 31 Dec 2026 into FY2027. Consolidated shadow shells never carry independent
    renewal gates. FY2027 new-logo deals carry fresh prospective organisation IDs (ORG-3848+).
    """
    rng = np.random.default_rng(seed)

    # 1. Exact organic corporate hierarchy (3,847 historical + active organisations; 3,700 parent groups)
    n_ent_groups = 167
    n_growth_orgs = 1412
    n_core_orgs = 2121

    # 92 multi-subsidiary conglomerates with exactly 147 subsidiaries (167 + 147 = 314 Enterprise orgs)
    ent_sub_counts = np.zeros(n_ent_groups, dtype=int)
    raw_subs = rng.choice([1, 2, 3], size=92, p=[0.48, 0.36, 0.16])
    while int(raw_subs.sum()) < 147:
        idx = int(rng.integers(0, 92))
        if raw_subs[idx] < 4:
            raw_subs[idx] += 1
    while int(raw_subs.sum()) > 147:
        idx = int(rng.integers(0, 92))
        if raw_subs[idx] > 1:
            raw_subs[idx] -= 1
    ent_sub_counts[:92] = raw_subs

    n_ent_orgs = n_ent_groups + int(ent_sub_counts.sum())  # 314
    n_orgs = n_ent_orgs + n_growth_orgs + n_core_orgs      # 3,847

    org_ids = np.array([f"ORG-{i + 1:04d}" for i in range(n_orgs)])
    group_ids = []
    segments = []
    is_subsidiary = []
    parent_org_idx = []
    conglom_consolidated = []

    # 44 of 92 conglomerates consolidated into parent v2 MSA seat pools; 48 remained standalone billers
    consolidated_flags = np.zeros(n_ent_groups, dtype=bool)
    consolidated_flags[:44] = True
    rng.shuffle(consolidated_flags[:92])

    cur_idx = 0
    for g in range(n_ent_groups):
        gid = f"GRP-{g + 1:04d}"
        p_idx = cur_idx
        group_ids.append(gid)
        segments.append("Enterprise")
        is_subsidiary.append(False)
        parent_org_idx.append(p_idx)
        conglom_consolidated.append(bool(consolidated_flags[g]))
        cur_idx += 1
        for _ in range(int(ent_sub_counts[g])):
            group_ids.append(gid)
            segments.append("Enterprise")
            is_subsidiary.append(True)
            parent_org_idx.append(p_idx)
            conglom_consolidated.append(bool(consolidated_flags[g]))
            cur_idx += 1

    next_g = n_ent_groups
    for _ in range(n_growth_orgs):
        next_g += 1
        group_ids.append(f"GRP-{next_g:04d}")
        segments.append("Growth")
        is_subsidiary.append(False)
        parent_org_idx.append(cur_idx)
        conglom_consolidated.append(False)
        cur_idx += 1

    for _ in range(n_core_orgs):
        next_g += 1
        group_ids.append(f"GRP-{next_g:04d}")
        segments.append("Core")
        is_subsidiary.append(False)
        parent_org_idx.append(cur_idx)
        conglom_consolidated.append(False)
        cur_idx += 1

    group_ids = np.array(group_ids)
    segments = np.array(segments)
    is_subsidiary = np.array(is_subsidiary, dtype=bool)
    parent_org_idx = np.array(parent_org_idx, dtype=int)
    conglom_consolidated = np.array(conglom_consolidated, dtype=bool)
    is_shadow_shell = (segments == "Enterprise") & is_subsidiary & conglom_consolidated

    clusters = rng.choice(["uk-lon-01", "uk-man-02", "uk-edi-03"], size=n_orgs, p=[0.44, 0.34, 0.22])
    sso_missing = rng.random(n_orgs) < 0.038

    # 2. ONE Unified Longitudinal Subscription Lifecycle & Domain-Native Workspace Telemetry (2022-2026)
    # Assign each non-shadow organisation its contract term (12m, 24m, 36m), signup quarter, initial ARR,
    # and domain-native RelayOps workspace telemetry observables (zero unnamed N(0,1) indices!).
    term_yrs = np.ones(n_orgs, dtype=int)
    signup_qtr = np.zeros(n_orgs, dtype=int)
    init_arr_gbp = np.zeros(n_orgs)

    webhook_integrations_cnt = np.zeros(n_orgs, dtype=int)
    sso_enforced_flag = np.zeros(n_orgs, dtype=int)
    multi_region_flag = np.zeros(n_orgs, dtype=int)
    seat_util_6m_delta = np.zeros(n_orgs, dtype=float)
    sponsor_turnover_flag = np.zeros(n_orgs, dtype=int)
    escalated_tickets_qtr = np.zeros(n_orgs, dtype=int)

    for i in range(n_orgs):
        if is_shadow_shell[i]:
            # Consolidated shadow shells inherit parent signup/telemetry and never have independent renewals
            p = parent_org_idx[i]
            term_yrs[i] = term_yrs[p]
            signup_qtr[i] = signup_qtr[p]
            webhook_integrations_cnt[i] = webhook_integrations_cnt[p]
            sso_enforced_flag[i] = sso_enforced_flag[p]
            multi_region_flag[i] = multi_region_flag[p]
            seat_util_6m_delta[i] = seat_util_6m_delta[p]
            sponsor_turnover_flag[i] = sponsor_turnover_flag[p]
            escalated_tickets_qtr[i] = escalated_tickets_qtr[p]
            continue

        seg = segments[i]
        u = rng.random()
        if seg == "Enterprise":
            if is_subsidiary[i]:
                # Standalone subsidiary contract on discrete seat-pack grid
                term_yrs[i] = int(rng.choice([1, 2], p=[0.62, 0.38]))
                signup_qtr[i] = int(rng.integers(Q_2024_Q1, Q_2026_Q4 + 1))
                init_arr_gbp[i] = float(rng.choice(SEAT_PACK_GRID_QTR_GBP, p=[0.20, 0.32, 0.24, 0.14, 0.10]) * 4.0)
            else:
                # Enterprise parent: 45% joined 2024 36-month multi-year launch push (1st renewal in 2027!)
                if u < 0.45:
                    term_yrs[i] = 3
                    signup_qtr[i] = int(rng.choice([8, 9, 10, 11], p=[0.34, 0.36, 0.18, 0.12]))  # 2024-Q1..Q4
                elif u < 0.78:
                    term_yrs[i] = 2
                    signup_qtr[i] = int(rng.integers(8, Q_2026_Q4 + 1))  # 2024-Q1..2026-Q4
                else:
                    term_yrs[i] = 1
                    signup_qtr[i] = int(rng.integers(4, Q_2026_Q4 + 1))  # 2023-Q1..2026-Q4
                init_arr_gbp[i] = float(np.round(rng.lognormal(mean=np.log(92000.0), sigma=0.38), -2))
        elif seg == "Growth":
            if u < 0.23:
                # 2024 36-month multi-year enterprise/growth commercial push (matures in FY2027!)
                term_yrs[i] = 3
                signup_qtr[i] = int(rng.choice([8, 9, 10, 11], p=[0.34, 0.36, 0.18, 0.12]))
            elif u < 0.56:
                term_yrs[i] = 2
                signup_qtr[i] = int(rng.integers(8, Q_2026_Q4 + 1))
            else:
                term_yrs[i] = 1
                signup_qtr[i] = int(rng.integers(4, Q_2026_Q4 + 1))
            init_arr_gbp[i] = float(np.round(rng.lognormal(mean=np.log(16600.0), sigma=0.35), -1))
        else:  # Core
            if u < 0.24:
                term_yrs[i] = 2
                signup_qtr[i] = int(rng.integers(8, Q_2026_Q4 + 1))
            else:
                term_yrs[i] = 1
                signup_qtr[i] = int(rng.integers(4, Q_2026_Q4 + 1))
            init_arr_gbp[i] = float(np.round(rng.lognormal(mean=np.log(4850.0), sigma=0.32), -1))

        # Domain-native RelayOps workspace telemetry (organic by segment & 2024 multi-year commercial promo)
        is_2024_3yr_promo = (term_yrs[i] == 3) and (8 <= signup_qtr[i] <= 11)
        if seg == "Enterprise":
            wh_mu = 2.6 if is_2024_3yr_promo else 6.2
            sso_p = 0.42 if is_2024_3yr_promo else 0.72
            mreg_p = 0.34 if is_2024_3yr_promo else 0.58
        elif seg == "Growth":
            wh_mu = 1.9 if is_2024_3yr_promo else 4.2
            sso_p = 0.32 if is_2024_3yr_promo else 0.50
            mreg_p = 0.22 if is_2024_3yr_promo else 0.36
        else:
            wh_mu = 2.9
            sso_p = 0.34
            mreg_p = 0.22

        # Negative-binomial-like overdispersed count of active CI/CD & API webhook integrations (0..24)
        gamma_rate = rng.gamma(shape=1.6, scale=wh_mu / 1.6)
        webhook_integrations_cnt[i] = int(min(24, rng.poisson(gamma_rate)))
        sso_enforced_flag[i] = int(rng.random() < sso_p)
        multi_region_flag[i] = int(rng.random() < mreg_p)

        # 6-month active seat utilization delta bounded in [-0.45, +0.30] (modestly correlated with integration depth)
        # Shifted Beta(3.2, 3.6) scaled to [-0.45, +0.30], nudged realistically by webhook adoption & 2024 promo shelfware
        b_draw = rng.beta(3.2, 3.6)
        raw_delta = -0.42 + 0.70 * b_draw + 0.032 * (math.log1p(webhook_integrations_cnt[i]) - 1.35)
        if is_2024_3yr_promo:
            raw_delta -= 0.055
        seat_util_6m_delta[i] = float(np.round(np.clip(raw_delta, -0.45, 0.30), 4))

        # Executive sponsor / workspace admin turnover flag (0/1)
        turn_p = _sigmoid(-0.55 - 0.30 * sso_enforced_flag[i] - 2.2 * seat_util_6m_delta[i] + (0.25 if is_2024_3yr_promo else 0.0))
        sponsor_turnover_flag[i] = int(rng.random() < turn_p)

        # Quarterly escalated P1/P2 support tickets (overdispersed count 0..12)
        tix_mu = 1.35 * math.exp(-1.5 * seat_util_6m_delta[i] + (0.18 if is_2024_3yr_promo else 0.0))
        tix_rate = rng.gamma(shape=1.8, scale=tix_mu / 1.8)
        escalated_tickets_qtr[i] = int(min(12, rng.poisson(tix_rate)))

    # Design matrix F (6 real workspace telemetry features per org)
    F_all = _feature_matrix(
        webhook_integrations_cnt, sso_enforced_flag, multi_region_flag,
        seat_util_6m_delta, sponsor_turnover_flag, escalated_tickets_qtr,
    )

    # Structural Mixture-Cure Renewal-Gate & Expansion process (same parameters across all cohorts/segments!)
    # Cure incidence driven primarily by embeddedness features (f0, f1, f2); susceptible latency driven
    # primarily by utilization/friction features (f3, f4, f5). Note: Golden MLE estimates ALL 6 in BOTH!
    true_params = {
        "g": np.array([-0.18, 0.96, 1.16, 0.88, 0.0, 0.0, 0.0]),
        "b": np.array([-0.80, 0.0, 0.0, 0.0, 0.68, 0.64, 0.44]),
        "k_shape": 1.98,
        "mu_emb": 0.080,
        "mu_susc": -0.168,
        "sigma_emb": 0.072,
        "sigma_susc": 0.104,
    }

    pi_true = _sigmoid(true_params["g"][0] + F_all @ true_params["g"][1:])
    lam_true = np.exp(true_params["b"][0] + F_all @ true_params["b"][1:])
    is_embedded_true = rng.random(n_orgs) < pi_true
    u_dis = np.clip(rng.random(n_orgs), 1e-9, 1.0 - 1e-9)
    t_diseng_yrs = np.where(
        is_embedded_true,
        np.inf,
        np.power(-np.log(u_dis), 1.0 / true_params["k_shape"]) / lam_true,
    )

    # Simulate ONE coherent renewal timeline per non-shadow organisation from signup_qtr through 2026-Q4
    # Consolidated parent orgs & standalone subsidiaries stay active through Dec-2026 so hierarchy closure is clean
    protected_conglom = (segments == "Enterprise") & ((~is_subsidiary & conglom_consolidated) | (is_subsidiary & (~conglom_consolidated)))
    active_2026 = np.zeros(n_orgs, dtype=bool)
    cur_arr_gbp = np.zeros(n_orgs, dtype=float)
    next_ren_qtr_fy27 = np.full(n_orgs, 5, dtype=int)  # 1..4 for 2027-Q1..Q4, 5 for FY2028+
    next_t_prev = np.zeros(n_orgs, dtype=float)
    next_t_cur = np.zeros(n_orgs, dtype=float)
    hist_rows = []

    for i in range(n_orgs):
        if is_shadow_shell[i]:
            active_2026[i] = True
            cur_arr_gbp[i] = 0.0
            continue

        L = int(term_yrs[i])
        sq = int(signup_qtr[i])
        arr_i = float(init_arr_gbp[i])
        alive = True
        last_gate_yr = 0.0
        g_num = 1

        while True:
            gate_q = sq + 4 * L * g_num
            gate_yr = float(g_num * L)
            if gate_q <= Q_2026_Q4:
                # Historical completed renewal gate (2024-2026)
                renewed = 1 if (protected_conglom[i] or (t_diseng_yrs[i] > gate_yr)) else 0
                if renewed:
                    mu_e = true_params["mu_emb"] if is_embedded_true[i] else true_params["mu_susc"]
                    sd_e = true_params["sigma_emb"] if is_embedded_true[i] else true_params["sigma_susc"]
                    log_r = float(rng.normal(mu_e * L, sd_e * math.sqrt(L)))
                    # Preserve discrete seat-pack grid on standalone subsidiaries; update ARR organically otherwise
                    if not (segments[i] == "Enterprise" and is_subsidiary[i]):
                        arr_i = float(np.round(arr_i * math.exp(log_r), -1))
                else:
                    log_r = np.nan
                    alive = False
                if gate_q >= Q_2024_Q1:
                    hist_rows.append((
                        i, L, g_num, last_gate_yr, gate_yr, renewed, log_r,
                        F_all[i, 0], F_all[i, 1], F_all[i, 2], F_all[i, 3], F_all[i, 4], F_all[i, 5],
                        seat_util_6m_delta[i], escalated_tickets_qtr[i],
                    ))
                last_gate_yr = gate_yr
                g_num += 1
                if not alive:
                    break
            else:
                # First future gate falls in FY2027 (Q_2027_Q1..Q_2027_Q4) or FY2028+
                if alive:
                    active_2026[i] = True
                    cur_arr_gbp[i] = arr_i
                    next_t_prev[i] = last_gate_yr
                    next_t_cur[i] = gate_yr
                    if Q_2027_Q1 <= gate_q <= Q_2027_Q4:
                        next_ren_qtr_fy27[i] = int(gate_q - Q_2027_Q1 + 1)
                    else:
                        next_ren_qtr_fy27[i] = 5
                break

    hist_arr = np.array(hist_rows, dtype=float)
    # Columns: 0:org_idx, 1:term_yrs, 2:gate_num, 3:t_prev, 4:t_cur, 5:renewed, 6:log_ratio,
    #          7..12:F0..F5, 13:seat_util_6m_delta, 14:escalated_tickets_qtr

    # =========================================================================
    # PART A: 31 Dec 2026 Installed-Base Billing, Seat-Pool & Bank Wire Ledger (Step 1)
    # =========================================================================
    ent_parent_mask = (segments == "Enterprise") & (~is_subsidiary) & active_2026
    ent_sub_standalone = (segments == "Enterprise") & is_subsidiary & (~conglom_consolidated) & active_2026
    ent_sub_shadow = is_shadow_shell & active_2026
    growth_active = (segments == "Growth") & active_2026
    core_active = (segments == "Core") & active_2026

    # Re-scale active base slightly so reconciled B0 sits cleanly around GBP 36.8M (preserving exact relative ARR!)
    raw_active_sum = float(np.sum(cur_arr_gbp))
    arr_scale = 35.75e6 / max(raw_active_sum, 1.0)
    true_arr_gbp = np.where(
        active_2026 & (~ent_sub_shadow) & (~ent_sub_standalone),
        np.round(cur_arr_gbp * arr_scale, -1),
        cur_arr_gbp,
    )

    # Legacy v1 shadow shells generating quarterly seat-pack invoices (~GBP 3.0M overlap)
    shadow_billed_arr_gbp = np.zeros(n_orgs)
    n_shadow = int(ent_sub_shadow.sum())
    shadow_qtr_packs = rng.choice(SEAT_PACK_GRID_QTR_GBP, size=n_shadow, p=[0.28, 0.36, 0.21, 0.10, 0.05])
    shadow_billed_arr_gbp[ent_sub_shadow] = shadow_qtr_packs * 4.0

    # Incomplete billing_migration_map.csv covers only 32% of shadow shells
    in_migration_map = np.zeros(n_orgs, dtype=bool)
    shadow_indices = np.where(ent_sub_shadow)[0]
    mapped_shadow = rng.choice(shadow_indices, size=int(round(0.32 * n_shadow)), replace=False)
    in_migration_map[mapped_shadow] = True

    overlap_credit_has = np.zeros(n_orgs, dtype=bool)
    overlap_credit_arr_gbp = np.zeros(n_orgs)
    for idx in shadow_indices:
        if rng.random() < 0.80:
            overlap_credit_has[idx] = True
            overlap_credit_arr_gbp[idx] = shadow_billed_arr_gbp[idx]

    # One-time P1 SLA outage credits on uk-man-02 (Nov 2026 outage; excluded from ARR reductions by RevOps Memo)
    sla_eligible = active_2026 & (~ent_sub_shadow) & (clusters == "uk-man-02")
    sla_credit_has = sla_eligible & (rng.random(n_orgs) < 0.35)
    sla_credit_qtr_gbp = np.where(
        sla_credit_has,
        np.round(true_arr_gbp / 4.0 * rng.uniform(0.15, 0.26, size=n_orgs), 2),
        0.0,
    )

    # Mid-December prorated expansion stubs (92 accounts)
    cadence = rng.choice(["annual_prepay", "quarterly", "monthly"], size=n_orgs, p=[0.18, 0.52, 0.30])
    elig_stub = ent_parent_mask | growth_active
    stub_indices = rng.choice(np.where(elig_stub)[0], size=92, replace=False)
    proration_stub_days = np.zeros(n_orgs)
    proration_stub_arr_gbp = np.zeros(n_orgs)
    proration_stub_billed_gbp = np.zeros(n_orgs)
    for idx in stub_indices:
        days = int(rng.integers(9, 22))
        add_arr = float(np.round(true_arr_gbp[idx] * rng.uniform(0.12, 0.22), 2))
        proration_stub_days[idx] = days
        proration_stub_arr_gbp[idx] = add_arr
        proration_stub_billed_gbp[idx] = round(add_arr * (days / 365.0), 2)
        true_arr_gbp[idx] += add_arr

    q4_base_arr = true_arr_gbp - proration_stub_arr_gbp
    q4_billed_gross_gbp = np.where(
        active_2026 & (~ent_sub_shadow),
        q4_base_arr / 4.0 + proration_stub_billed_gbp,
        np.where(ent_sub_shadow, shadow_billed_arr_gbp / 4.0, 0.0),
    )
    q4_bank_settled_gbp = np.where(
        active_2026 & (~ent_sub_shadow),
        q4_billed_gross_gbp - sla_credit_qtr_gbp,
        0.0,
    )
    ar_timing_flag = active_2026 & (~ent_sub_shadow) & (rng.random(n_orgs) < 0.026)

    grid_collisions = {}
    all_qtr_packs = np.concatenate([
        shadow_billed_arr_gbp[ent_sub_shadow] / 4.0,
        true_arr_gbp[ent_sub_standalone] / 4.0,
    ])
    for val in SEAT_PACK_GRID_QTR_GBP:
        grid_collisions[float(val)] = int(np.sum(np.isclose(all_qtr_packs, val)))

    # =========================================================================
    # PART B: FY2027 New-Logo Order Forms (Prospective IDs!), Ramps, Provisioning & API Ratchets (Step 2)
    # =========================================================================
    # 1. Signed FY2027 new-logo deals carry FRESH prospective organisation IDs (ORG-3848..ORG-4365)
    n_deals = 518
    deal_prospective_org_ids = np.array([f"ORG-{n_orgs + k + 1:04d}" for k in range(n_deals)])
    deal_sched_qtr = rng.choice([1, 2, 3, 4], size=n_deals, p=[0.24, 0.19, 0.41, 0.16])
    deal_sched_day_in_qtr = rng.integers(14, 86, size=n_deals)
    deal_sched_abs_day = (deal_sched_qtr - 1) * 91 + deal_sched_day_in_qtr
    deal_term_yrs = rng.choice([1, 2, 3], size=n_deals, p=[0.36, 0.38, 0.26])
    deal_arch = rng.choice(
        ["standard_cloud", "sso_onprem_bridge", "dedicated_uk_vpc"],
        size=n_deals,
        p=[0.35, 0.31, 0.34],
    )
    deal_rec_arr_gbp = np.where(
        deal_arch == "dedicated_uk_vpc",
        rng.lognormal(np.log(33000.0), 0.34, size=n_deals),
        np.where(
            deal_arch == "sso_onprem_bridge",
            rng.lognormal(np.log(21200.0), 0.32, size=n_deals),
            rng.lognormal(np.log(10000.0), 0.30, size=n_deals),
        ),
    )
    deal_rec_arr_gbp = np.round(deal_rec_arr_gbp, -1)
    deal_has_ps = (deal_arch != "standard_cloud") & (rng.random(n_deals) < 0.54)
    deal_ps_fee_gbp = np.where(
        deal_has_ps,
        np.round(deal_rec_arr_gbp * rng.uniform(0.22, 0.36, size=n_deals), -1),
        0.0,
    )
    deal_tcv_gbp = deal_rec_arr_gbp * deal_term_yrs + deal_ps_fee_gbp

    # 2. Historical 2024-2026 implementation provisioning log linked to VALID non-shadow 2024-2026 signups
    #    Uses realistic right-skewed Gamma operational lag noise (never symmetric Gaussian!)
    hist_signup_elig = np.where((~is_shadow_shell) & (signup_qtr >= Q_2024_Q1) & (signup_qtr <= Q_2026_Q4))[0]
    n_hist_prov = min(1142, len(hist_signup_elig))
    hist_prov_org_idx = rng.choice(hist_signup_elig, size=n_hist_prov, replace=False)
    hist_prov_qtr_idx = signup_qtr[hist_prov_org_idx] - Q_2024_Q1  # 0..11 = 2024-Q1..2026-Q4
    hist_prov_seg = segments[hist_prov_org_idx]
    hist_prov_arch = np.array([
        rng.choice(["standard_cloud", "sso_onprem_bridge", "dedicated_uk_vpc"],
                   p=[0.18, 0.34, 0.48] if s == "Enterprise" else ([0.42, 0.38, 0.20] if s == "Growth" else [0.76, 0.18, 0.06]))
        for s in hist_prov_seg
    ])
    hist_queue_depth = rng.integers(18, 52, size=n_hist_prov)
    base_lag_map = {"standard_cloud": 7.5, "sso_onprem_bridge": 34.0, "dedicated_uk_vpc": 58.0}
    queue_slope_map = {"standard_cloud": 0.04, "sso_onprem_bridge": 0.22, "dedicated_uk_vpc": 0.36}
    hist_lag_mean = np.array([base_lag_map[a] + queue_slope_map[a] * qd for a, qd in zip(hist_prov_arch, hist_queue_depth)])
    # Right-skewed Gamma distribution with exact mean = hist_lag_mean and CV ~ 0.18 (shape = 30 -> mild realistic right skew)
    gamma_k = np.where(hist_prov_arch == "standard_cloud", 9.0, 22.0)
    hist_prov_lag_days = np.round(rng.gamma(shape=gamma_k, scale=hist_lag_mean / gamma_k), 1)

    fy27_queue_depth = np.array([46, 44, 34, 28])
    deal_true_lag_days = np.array([
        base_lag_map[a] + queue_slope_map[a] * fy27_queue_depth[q - 1]
        for a, q in zip(deal_arch, deal_sched_qtr)
    ])
    deal_realized_day = deal_sched_abs_day + deal_true_lag_days
    deal_realized_qtr = np.floor(deal_realized_day / 91.0).astype(int) + 1

    # 3. Multi-year contractual ramp step-ups linked strictly to valid active non-shadow multi-year orgs
    ramp_elig = np.where((ent_parent_mask | growth_active) & (term_yrs >= 2))[0]
    n_ramps = min(248, len(ramp_elig))
    ramp_org_idx = rng.choice(ramp_elig, size=n_ramps, replace=False)
    ramp_qtr = rng.choice([1, 2, 3, 4], size=n_ramps, p=[0.16, 0.14, 0.50, 0.20])
    ramp_arr_gbp = np.round(rng.lognormal(np.log(20500.0), 0.34, size=n_ramps), -1)
    ramp_has_break_clause = rng.random(n_ramps) < 0.36
    ramp_notice_lapsed = ramp_has_break_clause & (ramp_qtr == 1) & (rng.random(n_ramps) < 0.72)
    ramp_unwaived_excluded = ramp_has_break_clause & (~ramp_notice_lapsed)

    # 4. Annual Committed-Minimum API Ratchet Resets linked strictly to valid active non-shadow orgs
    api_eligible_pool = np.where((ent_parent_mask | growth_active) & (~ent_sub_shadow))[0]
    api_orgs = rng.choice(api_eligible_pool, size=248, replace=False)
    api_is_ratchet = np.zeros(248, dtype=bool)
    api_is_ratchet[:158] = True
    rng.shuffle(api_is_ratchet)
    api_anniv_qtr = rng.choice([1, 2, 3, 4], size=248, p=[0.12, 0.14, 0.52, 0.22])
    api_prior_floor_k = np.round(rng.lognormal(np.log(240.0), 0.38, size=248), 1)
    api_unit_rate_gbp_per_k = np.round(rng.choice([12.0, 15.0, 18.0], size=248), 2)
    api_burst_cap_k_day = np.round(api_prior_floor_k / 30.0 * 1.95, 2)

    base_ratio = rng.lognormal(mean=np.log(1.20), sigma=0.28, size=248)
    m_prod_base = api_prior_floor_k[:, None] * base_ratio[:, None] * rng.uniform(0.93, 1.11, size=(248, 3))
    burst_month = rng.integers(0, 3, size=248)
    burst_excess_k = np.zeros((248, 3))
    for i in range(248):
        if rng.random() < 0.74:
            burst_excess_k[i, burst_month[i]] = api_prior_floor_k[i] * rng.uniform(0.28, 0.54)
    staging_k = m_prod_base * rng.uniform(0.12, 0.24, size=(248, 3))
    m_raw_total_k = m_prod_base + burst_excess_k + staging_k
    m_prod_capped_k = m_prod_base

    # Active Dec-2026 installed-base slice for Step 3 (coupled 1-to-1 to active_2026 & ~ent_sub_shadow!)
    active_indices = np.where(active_2026 & (~ent_sub_shadow))[0]
    Fa = F_all[active_indices]
    act_term_yrs = term_yrs[active_indices]
    act_t_prev = next_t_prev[active_indices]
    act_t_cur = next_t_cur[active_indices]
    act_ren_qtr = next_ren_qtr_fy27[active_indices]
    act_util_delta = seat_util_6m_delta[active_indices]
    act_esc_tix = escalated_tickets_qtr[active_indices]
    act_arr_weights = true_arr_gbp[active_indices] / np.sum(true_arr_gbp[active_indices])

    return {
        "n_orgs": n_orgs,
        "n_prospective_orgs": n_deals,
        "org_ids": org_ids,
        "group_ids": group_ids,
        "segments": segments,
        "is_subsidiary": is_subsidiary,
        "parent_org_idx": parent_org_idx,
        "conglom_consolidated": conglom_consolidated,
        "clusters": clusters,
        "sso_missing": sso_missing,
        "active_2026": active_2026,
        "ent_parent_mask": ent_parent_mask,
        "ent_sub_standalone": ent_sub_standalone,
        "ent_sub_shadow": ent_sub_shadow,
        "growth_active": growth_active,
        "core_active": core_active,
        "true_arr_gbp": true_arr_gbp,
        "shadow_billed_arr_gbp": shadow_billed_arr_gbp,
        "in_migration_map": in_migration_map,
        "overlap_credit_has": overlap_credit_has,
        "overlap_credit_arr_gbp": overlap_credit_arr_gbp,
        "sla_credit_has": sla_credit_has,
        "sla_credit_qtr_gbp": sla_credit_qtr_gbp,
        "cadence": cadence,
        "proration_stub_days": proration_stub_days,
        "proration_stub_arr_gbp": proration_stub_arr_gbp,
        "proration_stub_billed_gbp": proration_stub_billed_gbp,
        "q4_billed_gross_gbp": q4_billed_gross_gbp,
        "q4_bank_settled_gbp": q4_bank_settled_gbp,
        "ar_timing_flag": ar_timing_flag,
        "grid_collisions": grid_collisions,
        # Domain-native workspace telemetry per org
        "webhook_integrations_cnt": webhook_integrations_cnt,
        "sso_enforced_flag": sso_enforced_flag,
        "multi_region_flag": multi_region_flag,
        "seat_util_6m_delta": seat_util_6m_delta,
        "sponsor_turnover_flag": sponsor_turnover_flag,
        "escalated_tickets_qtr": escalated_tickets_qtr,
        "F_all": F_all,
        # Part B arrays (strictly linked to prospective or valid non-shadow orgs)
        "deal_prospective_org_ids": deal_prospective_org_ids,
        "deal_sched_qtr": deal_sched_qtr,
        "deal_sched_abs_day": deal_sched_abs_day,
        "deal_term_yrs": deal_term_yrs,
        "deal_arch": deal_arch,
        "deal_rec_arr_gbp": deal_rec_arr_gbp,
        "deal_has_ps": deal_has_ps,
        "deal_ps_fee_gbp": deal_ps_fee_gbp,
        "deal_tcv_gbp": deal_tcv_gbp,
        "hist_prov_org_idx": hist_prov_org_idx,
        "hist_prov_arch": hist_prov_arch,
        "hist_prov_qtr_idx": hist_prov_qtr_idx,
        "hist_queue_depth": hist_queue_depth,
        "hist_prov_lag_days": hist_prov_lag_days,
        "fy27_queue_depth": fy27_queue_depth,
        "deal_realized_qtr": deal_realized_qtr,
        "ramp_org_idx": ramp_org_idx,
        "ramp_qtr": ramp_qtr,
        "ramp_arr_gbp": ramp_arr_gbp,
        "ramp_has_break_clause": ramp_has_break_clause,
        "ramp_notice_lapsed": ramp_notice_lapsed,
        "ramp_unwaived_excluded": ramp_unwaived_excluded,
        "api_orgs": api_orgs,
        "api_is_ratchet": api_is_ratchet,
        "api_anniv_qtr": api_anniv_qtr,
        "api_prior_floor_k": api_prior_floor_k,
        "api_unit_rate_gbp_per_k": api_unit_rate_gbp_per_k,
        "api_burst_cap_k_day": api_burst_cap_k_day,
        "m_raw_total_k": m_raw_total_k,
        "m_prod_capped_k": m_prod_capped_k,
        "staging_k": staging_k,
        # Part C unified arrays
        "true_params": true_params,
        "hist_renewals": hist_arr,
        "active_indices": active_indices,
        "Fa": Fa,
        "act_term_yrs": act_term_yrs,
        "act_t_prev": act_t_prev,
        "act_t_cur": act_t_cur,
        "act_ren_qtr": act_ren_qtr,
        "act_util_delta": act_util_delta,
        "act_esc_tix": act_esc_tix,
        "act_arr_weights": act_arr_weights,
    }


# =============================================================================
# STEP 1 (reconciliation_or_entity_linkage): Opening Base ARR Reconciliation (B0)
# =============================================================================
def reconcile_opening_arr_step1(db):
    active_non_shadow = db["active_2026"] & (~db["ent_sub_shadow"])
    base_runrate = (db["q4_billed_gross_gbp"] - db["proration_stub_billed_gbp"]) * 4.0
    stub_annualized = np.where(
        db["proration_stub_days"] > 0,
        db["proration_stub_billed_gbp"] * (365.0 / np.maximum(db["proration_stub_days"], 1.0)),
        0.0,
    )
    org_arr_gold = np.where(active_non_shadow, base_runrate + stub_annualized, 0.0)

    b0_total = float(np.sum(org_arr_gold) / 1e6)
    b0_ent = float(np.sum(org_arr_gold[db["segments"] == "Enterprise"]) / 1e6)
    overlap_stripped = float(np.sum(db["shadow_billed_arr_gbp"][db["ent_sub_shadow"]]) / 1e6)

    fam_b0, fam_ent, fam_ov = [], [], []
    for dbase in (365.0, 365.25, 360.0, 364.0):
        for ah in (1.0, 0.9985, 0.9970):
            st_ann = np.where(
                db["proration_stub_days"] > 0,
                db["proration_stub_billed_gbp"] * (dbase / np.maximum(db["proration_stub_days"], 1.0)),
                0.0,
            )
            arr_v = np.where(active_non_shadow, (base_runrate + st_ann) * np.where(db["ar_timing_flag"], ah, 1.0), 0.0)
            fam_b0.append(float(np.sum(arr_v) / 1e6))
            fam_ent.append(float(np.sum(arr_v[db["segments"] == "Enterprise"]) / 1e6))
            fam_ov.append(float(overlap_stripped * (dbase / 365.0)))

    # Reflex / Direct / Hedge: raw active billing ledger without shadow-shell closure
    raw_active_arr = np.where(db["active_2026"], db["q4_billed_gross_gbp"] * 4.0, 0.0)
    b0_reflex = float(np.sum(raw_active_arr) / 1e6)
    ent_reflex = float(np.sum(raw_active_arr[db["segments"] == "Enterprise"]) / 1e6)
    ov_reflex = 0.0

    # Rigorous Standard: applies partial 32% migration crosswalk only, missing unmapped consolidated shadow shells
    unmapped_shadow = db["ent_sub_shadow"] & (~db["in_migration_map"])
    rig_arr = np.where(
        active_non_shadow,
        base_runrate + stub_annualized,
        np.where(unmapped_shadow, db["shadow_billed_arr_gbp"], 0.0),
    )
    b0_rig = float(np.sum(rig_arr) / 1e6)
    ent_rig = float(np.sum(rig_arr[db["segments"] == "Enterprise"]) / 1e6)
    ov_rig = float(np.sum(db["shadow_billed_arr_gbp"][db["in_migration_map"]]) / 1e6)

    # Calibrated: uses the 32% mapped migration crosswalk slice without bank-remittance closure
    b0_cal = b0_rig
    ent_cal = ent_rig
    ov_cal = ov_rig

    # Generous / Over-corrected: strips ALL subsidiaries (including standalone subs) & nets SLA credits x4
    gen_arr = np.where(
        active_non_shadow & (~db["ent_sub_standalone"]),
        np.maximum(0.0, base_runrate + stub_annualized - db["sla_credit_qtr_gbp"] * 4.0),
        0.0,
    )
    b0_gen = float(np.sum(gen_arr) / 1e6)
    ent_gen = float(np.sum(gen_arr[db["segments"] == "Enterprise"]) / 1e6)
    ov_gen = float(
        (np.sum(db["shadow_billed_arr_gbp"][db["ent_sub_shadow"]]) + np.sum(org_arr_gold[db["ent_sub_standalone"]])) / 1e6
    )

    # Cutoff: drops missing-SSO workspaces and all subsidiaries
    cut_arr = np.where(
        active_non_shadow & (~db["ent_sub_standalone"]) & (~db["sso_missing"]),
        base_runrate + stub_annualized,
        0.0,
    )
    b0_cut = float(np.sum(cut_arr) / 1e6)
    ent_cut = float(np.sum(cut_arr[db["segments"] == "Enterprise"]) / 1e6)
    ov_cut = ov_gen

    # One-fact shortcut: naive blanket credit netting + seat-pack grid value/date drop without bank remittance closure
    rng_sc = np.random.default_rng(SEED + 101)
    false_drop = db["ent_sub_standalone"] & (rng_sc.random(db["n_orgs"]) < 0.44)
    sc_arr = np.where(
        active_non_shadow & (~false_drop),
        np.maximum(0.0, db["q4_billed_gross_gbp"] * 4.0 - db["sla_credit_qtr_gbp"] * 4.0),
        0.0,
    )
    b0_onefact = float(np.sum(sc_arr) / 1e6)
    ent_onefact = float(np.sum(sc_arr[db["segments"] == "Enterprise"]) / 1e6)
    ov_onefact = float(
        (np.sum(db["shadow_billed_arr_gbp"][db["ent_sub_shadow"]]) + np.sum(org_arr_gold[false_drop])) / 1e6
    )

    bank_truth_q4 = float(np.sum(db["q4_bank_settled_gbp"]) / 1e6)
    bank_gold_q4 = float(np.sum((org_arr_gold - db["proration_stub_arr_gbp"]) / 4.0 + db["proration_stub_billed_gbp"] - db["sla_credit_qtr_gbp"]) / 1e6)

    return {
        "golden": {"B0": b0_total, "B0_ent": b0_ent, "overlap": overlap_stripped},
        "truth": {"B0": float(np.sum(db["true_arr_gbp"]) / 1e6), "B0_ent": float(np.sum(db["true_arr_gbp"][db["segments"] == "Enterprise"]) / 1e6), "overlap": overlap_stripped},
        "family": {"B0": fam_b0, "B0_ent": fam_ent, "overlap": fam_ov},
        "routes": {
            "reflex": {"B0": b0_reflex, "B0_ent": ent_reflex, "overlap": ov_reflex},
            "direct": {"B0": b0_reflex, "B0_ent": ent_reflex, "overlap": ov_reflex},
            "rigorous": {"B0": b0_rig, "B0_ent": ent_rig, "overlap": ov_rig},
            "calibrated": {"B0": b0_cal, "B0_ent": ent_cal, "overlap": ov_cal},
            "generous": {"B0": b0_gen, "B0_ent": ent_gen, "overlap": ov_gen},
            "hedge": {"B0": b0_reflex, "B0_ent": ent_reflex, "overlap": ov_reflex},
            "cutoff": {"B0": b0_cut, "B0_ent": ent_cut, "overlap": ov_cut},
            "over": {"B0": b0_gen, "B0_ent": ent_gen, "overlap": ov_gen},
            "one_fact": {"B0": b0_onefact, "B0_ent": ent_onefact, "overlap": ov_onefact},
        },
        "bank_closure": {"truth_q4_m": bank_truth_q4, "golden_q4_m": bank_gold_q4},
    }


# =============================================================================
# STEP 2 (definition_or_measurement_judgment): Contractual Recognition & Ratchet Additions
# =============================================================================
def compute_contracted_additions_step2(db):
    archs = ("standard_cloud", "sso_onprem_bridge", "dedicated_uk_vpc")
    lag_models = {}
    for a in archs:
        m = db["hist_prov_arch"] == a
        X_m = np.column_stack([np.ones(m.sum()), db["hist_queue_depth"][m]])
        beta_m, *_ = np.linalg.lstsq(X_m, db["hist_prov_lag_days"][m], rcond=None)
        lag_models[a] = beta_m

    def _eval_deals(lag_fn, strip_ps=True):
        q_add = np.zeros(4)
        for i in range(len(db["deal_rec_arr_gbp"])):
            arr_val = db["deal_rec_arr_gbp"][i] if strip_ps else (db["deal_tcv_gbp"][i] / db["deal_term_yrs"][i])
            lag = lag_fn(db["deal_arch"][i], int(db["deal_sched_qtr"][i]))
            rq = int(math.floor((db["deal_sched_abs_day"][i] + lag) / 91.0)) + 1
            if 1 <= rq <= 4:
                q_add[rq - 1] += arr_val
        return np.cumsum(q_add) / 1e6

    gold_lag_fn = lambda a, q: float(lag_models[a][0] + lag_models[a][1] * db["fy27_queue_depth"][q - 1])
    deals_gold = _eval_deals(gold_lag_fn, strip_ps=True)

    ramps_gold_q = np.zeros(4)
    for i in range(len(db["ramp_arr_gbp"])):
        if not db["ramp_unwaived_excluded"][i]:
            ramps_gold_q[db["ramp_qtr"][i] - 1] += db["ramp_arr_gbp"][i]
    ramps_gold = np.cumsum(ramps_gold_q) / 1e6

    def _eval_ratchet(vol_3m, agg="min", include_flex=False, immediate_q1=False, thresh=1.15, reset_frac=0.80):
        q_add = np.zeros(4)
        for i in range(len(db["api_prior_floor_k"])):
            if (not include_flex) and (not db["api_is_ratchet"][i]):
                continue
            sustained = float(np.min(vol_3m[i]) if agg == "min" else np.mean(vol_3m[i]))
            prior = float(db["api_prior_floor_k"][i])
            if sustained >= thresh * prior:
                new_floor = max(prior, reset_frac * sustained)
                inc_arr = (new_floor - prior) * float(db["api_unit_rate_gbp_per_k"][i]) * 12.0
                q_idx = 0 if immediate_q1 else (int(db["api_anniv_qtr"][i]) - 1)
                q_add[q_idx] += inc_arr
        return np.cumsum(q_add) / 1e6

    ratchet_gold = _eval_ratchet(db["m_prod_capped_k"], agg="min", include_flex=False, immediate_q1=False)
    n_gold = deals_gold + ramps_gold + ratchet_gold

    deals_truth_q = np.zeros(4)
    for i in range(len(db["deal_rec_arr_gbp"])):
        rq = int(db["deal_realized_qtr"][i])
        if 1 <= rq <= 4:
            deals_truth_q[rq - 1] += db["deal_rec_arr_gbp"][i]
    n_truth = np.cumsum(deals_truth_q) / 1e6 + ramps_gold + ratchet_gold

    fam = {q: [] for q in QUARTERS}
    variant_specs = [
        ("ols_all", 0, 91.0, False, 0.0),
        ("ols_9125", 0, 91.25, False, 0.0),
        ("ols_90", 0, 90.0, False, 0.0),
        ("recent_2025_26", 4, 91.0, False, 0.0),
        ("recent_2026", 8, 91.0, False, 0.0),
        ("median_arch", 0, 91.0, True, 0.0),
        ("trimmed_5pct", 0, 91.0, False, 0.05),
        ("trimmed_10pct", 0, 91.0, False, 0.10),
        ("recent_25_9125", 4, 91.25, False, 0.0),
        ("recent_26_9125", 8, 91.25, False, 0.0),
        ("median_recent", 4, 91.0, True, 0.0),
        ("wls_recency", 0, 91.25, False, 0.02),
    ]
    for _, min_q, qlen, use_med, trim in variant_specs:
        v_models = {}
        for a in archs:
            m = (db["hist_prov_arch"] == a) & (db["hist_prov_qtr_idx"] >= min_q)
            ys = db["hist_prov_lag_days"][m]
            qs = db["hist_queue_depth"][m]
            if trim > 0:
                lo, hi = np.quantile(ys, [trim, 1.0 - trim])
                keep = (ys >= lo) & (ys <= hi)
                ys, qs = ys[keep], qs[keep]
            if use_med:
                res = optimize.minimize(lambda b: np.sum(np.abs(ys - (b[0] + b[1] * qs))), [np.median(ys), 0.1])
                v_models[a] = res.x
            else:
                Xm = np.column_stack([np.ones(len(ys)), qs])
                bm, *_ = np.linalg.lstsq(Xm, ys, rcond=None)
                v_models[a] = bm
        q_add = np.zeros(4)
        for i in range(len(db["deal_rec_arr_gbp"])):
            a = db["deal_arch"][i]
            q = int(db["deal_sched_qtr"][i])
            lag = float(v_models[a][0] + v_models[a][1] * db["fy27_queue_depth"][q - 1])
            rq = int(math.floor((db["deal_sched_abs_day"][i] + lag) / qlen)) + 1
            if 1 <= rq <= 4:
                q_add[rq - 1] += db["deal_rec_arr_gbp"][i]
        nv = np.cumsum(q_add) / 1e6 + ramps_gold + ratchet_gold
        for qi, qlab in enumerate(QUARTERS):
            fam[qlab].append(float(nv[qi]))

    deals_reflex = _eval_deals(lambda a, q: 0.0, strip_ps=False)
    ramps_all = np.cumsum([np.sum(db["ramp_arr_gbp"][db["ramp_qtr"] == q]) for q in (1, 2, 3, 4)]) / 1e6
    ratchet_reflex = _eval_ratchet(db["m_raw_total_k"], agg="mean", include_flex=False, immediate_q1=False, thresh=1.15, reset_frac=0.80)
    n_reflex = deals_reflex + ramps_all + ratchet_reflex

    flat_lag = float(np.mean(db["hist_prov_lag_days"]))
    deals_rig = _eval_deals(lambda a, q: flat_lag, strip_ps=True)
    ratchet_mean = _eval_ratchet(db["m_raw_total_k"] - db["staging_k"], agg="mean", include_flex=False, immediate_q1=True)
    n_rig = deals_rig + ramps_all + ratchet_mean

    deals_cal = _eval_deals(lambda a, q: float(np.mean(db["hist_prov_lag_days"][db["hist_prov_qtr_idx"] == 11])), strip_ps=True)
    n_cal = deals_cal + ramps_all + ratchet_reflex

    p90_lag = float(np.quantile(db["hist_prov_lag_days"], 0.90))
    deals_gen = _eval_deals(lambda a, q: p90_lag, strip_ps=True)
    n_gen = deals_gen

    q_cut = np.zeros(4)
    for i in range(len(db["deal_rec_arr_gbp"])):
        if db["deal_arch"][i] != "dedicated_uk_vpc":
            rq = int(math.floor((db["deal_sched_abs_day"][i] + gold_lag_fn(db["deal_arch"][i], int(db["deal_sched_qtr"][i]))) / 91.0)) + 1
            if 1 <= rq <= 4:
                q_cut[rq - 1] += db["deal_rec_arr_gbp"][i]
    n_cut = np.cumsum(q_cut) / 1e6 + ramps_gold * 0.5

    deals_sc = _eval_deals(lambda a, q: 0.0, strip_ps=True)
    n_onefact = deals_sc + ramps_gold + ratchet_reflex

    return {
        "golden": {q: float(n_gold[i]) for i, q in enumerate(QUARTERS)},
        "truth": {q: float(n_truth[i]) for i, q in enumerate(QUARTERS)},
        "family": fam,
        "routes": {
            "reflex": {q: float(n_reflex[i]) for i, q in enumerate(QUARTERS)},
            "direct": {q: float(n_reflex[i]) for i, q in enumerate(QUARTERS)},
            "rigorous": {q: float(n_rig[i]) for i, q in enumerate(QUARTERS)},
            "calibrated": {q: float(n_cal[i]) for i, q in enumerate(QUARTERS)},
            "generous": {q: float(n_gen[i]) for i, q in enumerate(QUARTERS)},
            "hedge": {q: float(n_reflex[i]) for i, q in enumerate(QUARTERS)},
            "cutoff": {q: float(n_cut[i]) for i, q in enumerate(QUARTERS)},
            "over": {q: float(n_gen[i]) for i, q in enumerate(QUARTERS)},
            "one_fact": {q: float(n_onefact[i]) for i, q in enumerate(QUARTERS)},
        },
        "lag_models": lag_models,
    }


# =============================================================================
# STEP 3 (model_or_estimator_choice -- ONLY modeling step): Unpartitioned 6-Feature Mixture-Cure MLE
# =============================================================================
def _link_prob(eta, link="logit"):
    eta = np.clip(eta, -25.0, 25.0)
    if link == "logit":
        return 1.0 / (1.0 + np.exp(-eta))
    if link == "probit":
        return stats.norm.cdf(eta)
    if link == "cloglog":
        return 1.0 - np.exp(-np.exp(np.clip(eta, -20.0, 5.0)))
    raise ValueError(link)


def _su_latency(t, lam, k, dist="weibull"):
    t = np.asarray(t, dtype=float)
    z = np.maximum(lam * t, 1e-12)
    if dist == "weibull":
        out = np.exp(-np.power(z, k))
    elif dist == "loglogistic":
        out = 1.0 / (1.0 + np.power(z, k))
    elif dist == "lognormal":
        out = 1.0 - stats.norm.cdf(k * np.log(z))
    else:
        raise ValueError(dist)
    return np.where(t <= 0.0, 1.0, np.clip(out, 1e-12, 1.0))


def _fit_mixture_cure_mle(
    hist, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.01, trim_exp=0.0, huber_delta=None
):
    """Joint Mixture-Cure Renewal-Gate & Posterior-Embeddedness Expansion MLE.

    When unpartitioned=True (the Golden default!), ALL 6 observed workspace telemetry features enter
    BOTH cure incidence pi and susceptible latency lam -- requiring zero privileged partition knowledge!
    """
    term = hist[:, 1]
    t_prev = hist[:, 3]
    t_cur = hist[:, 4]
    ren = hist[:, 5]
    log_r = hist[:, 6]
    F = hist[:, 7:13]  # all 6 domain-native transformed telemetry observables
    X_pi = F if unpartitioned else F[:, 0:3]
    X_lam = F if unpartitioned else F[:, 3:6]
    p_pi = X_pi.shape[1]
    p_lam = X_lam.shape[1]

    ren_mask = ren == 1.0
    if trim_exp > 0.0:
        lo, hi = np.quantile(log_r[ren_mask], [trim_exp, 1.0 - trim_exp])
        exp_mask = ren_mask & (log_r >= lo) & (log_r <= hi)
    else:
        exp_mask = ren_mask

    i_b0 = 1 + p_pi
    i_k = i_b0 + 1 + p_lam

    def nll(theta):
        g0 = theta[0]
        g_coef = theta[1:i_b0]
        b0 = theta[i_b0]
        b_coef = theta[i_b0 + 1:i_k]
        k = math.exp(float(np.clip(theta[i_k], -3.0, 3.0)))
        mu_e, mu_s = theta[i_k + 1], theta[i_k + 2]
        sd_e = math.exp(float(np.clip(theta[i_k + 3], -4.0, 1.5)))
        sd_s = math.exp(float(np.clip(theta[i_k + 4], -4.0, 1.5)))

        pi = np.clip(_link_prob(g0 + X_pi @ g_coef, link), 1e-7, 1.0 - 1e-7)
        lam = np.exp(np.clip(b0 + X_lam @ b_coef, -6.0, 4.0))

        s_prev = pi + (1.0 - pi) * _su_latency(t_prev, lam, k, dist)
        s_cur = pi + (1.0 - pi) * _su_latency(t_cur, lam, k, dist)
        p_ren = np.clip(s_cur / np.maximum(s_prev, 1e-12), 1e-9, 1.0 - 1e-9)

        ll_surv = np.sum(ren * np.log(p_ren) + (1.0 - ren) * np.log(1.0 - p_ren))

        w_post = np.clip(pi[exp_mask] / np.maximum(s_cur[exp_mask], 1e-12), 1e-7, 1.0 - 1e-7)
        t_m = term[exp_mask]
        lr_m = log_r[exp_mask]
        se_t = sd_e * np.sqrt(t_m)
        ss_t = sd_s * np.sqrt(t_m)
        z_e = (lr_m - mu_e * t_m) / se_t
        z_s = (lr_m - mu_s * t_m) / ss_t
        if huber_delta is not None:
            q_e = np.where(np.abs(z_e) <= huber_delta, 0.5 * z_e ** 2, huber_delta * (np.abs(z_e) - 0.5 * huber_delta))
            q_s = np.where(np.abs(z_s) <= huber_delta, 0.5 * z_s ** 2, huber_delta * (np.abs(z_s) - 0.5 * huber_delta))
            lp_e = -np.log(se_t) - 0.5 * math.log(2.0 * math.pi) - q_e
            lp_s = -np.log(ss_t) - 0.5 * math.log(2.0 * math.pi) - q_s
        else:
            lp_e = -np.log(se_t) - 0.5 * math.log(2.0 * math.pi) - 0.5 * z_e ** 2
            lp_s = -np.log(ss_t) - 0.5 * math.log(2.0 * math.pi) - 0.5 * z_s ** 2

        ll_exp = np.sum(np.logaddexp(np.log(w_post) + lp_e, np.log(1.0 - w_post) + lp_s))
        pen = l2_pen * float(np.sum(g_coef ** 2) + np.sum(b_coef ** 2))
        return -(ll_surv + ll_exp) + pen

    init = np.zeros(i_k + 5)
    init[0] = -0.2
    init[1:4] = [0.7, 0.9, 0.6]
    init[i_b0] = -0.75
    if unpartitioned:
        init[i_b0 + 4:i_b0 + 7] = [0.5, 0.5, 0.3]
    else:
        init[i_b0 + 1:i_b0 + 4] = [0.5, 0.5, 0.3]
    init[i_k:] = [math.log(1.85), 0.08, -0.15, math.log(0.075), math.log(0.105)]

    res = optimize.minimize(nll, init, method="BFGS", options={"maxiter": 450, "gtol": 1e-5})
    th = res.x
    g_full = np.zeros(7)
    b_full = np.zeros(7)
    g_full[0] = th[0]
    b_full[0] = th[i_b0]
    if unpartitioned:
        g_full[1:] = th[1:i_b0]
        b_full[1:] = th[i_b0 + 1:i_k]
    else:
        g_full[1:4] = th[1:i_b0]
        b_full[4:7] = th[i_b0 + 1:i_k]

    return {
        "g": g_full, "b": b_full, "k": math.exp(float(th[i_k])),
        "mu_e": float(th[i_k + 1]), "mu_s": float(th[i_k + 2]),
        "sd_e": math.exp(float(th[i_k + 3])), "sd_s": math.exp(float(th[i_k + 4])),
        "dist": dist, "link": link, "unpartitioned": unpartitioned,
        "nll": float(res.fun), "success": bool(res.success),
    }


def _project_ndr_cure(db, fit):
    Fa = db["Fa"]
    term = db["act_term_yrs"].astype(float)
    t_prev, t_cur = db["act_t_prev"], db["act_t_cur"]
    ren_q, wt = db["act_ren_qtr"], db["act_arr_weights"]

    pi = _link_prob(fit["g"][0] + Fa @ fit["g"][1:], fit["link"])
    lam = np.exp(fit["b"][0] + Fa @ fit["b"][1:])
    s_prev = pi + (1.0 - pi) * _su_latency(t_prev, lam, fit["k"], fit["dist"])
    s_cur = pi + (1.0 - pi) * _su_latency(t_cur, lam, fit["k"], fit["dist"])
    p_ren = np.clip(s_cur / np.maximum(s_prev, 1e-12), 0.0, 1.0)
    w_post = np.clip(pi / np.maximum(s_cur, 1e-12), 0.0, 1.0)

    m_emb = np.exp(fit["mu_e"] * term + 0.5 * (fit["sd_e"] ** 2) * term)
    m_susc = np.exp(fit["mu_s"] * term + 0.5 * (fit["sd_s"] ** 2) * term)
    exp_mult_at_ren = p_ren * (w_post * m_emb + (1.0 - w_post) * m_susc)

    ndr_q = np.zeros(4)
    for qi, qnum in enumerate((1, 2, 3, 4)):
        mult_j = np.where(ren_q <= qnum, exp_mult_at_ren, 1.0)
        ndr_q[qi] = float(np.sum(wt * mult_j))
    return ndr_q


def fit_and_forecast_ndr_step3(db):
    hist = db["hist_renewals"]
    # Golden: UNPARTITIONED 6-feature Joint Mixture-Cure Renewal-Gate & Expansion MLE (no privileged X/Z split!)
    fit_gold = _fit_mixture_cure_mle(hist, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.0)
    ndr_gold = _project_ndr_cure(db, fit_gold)

    tp = db["true_params"]
    fit_true = {
        "g": tp["g"], "b": tp["b"], "k": tp["k_shape"],
        "mu_e": tp["mu_emb"], "mu_s": tp["mu_susc"],
        "sd_e": tp["sigma_emb"], "sd_s": tp["sigma_susc"],
        "dist": "weibull", "link": "logit", "unpartitioned": True,
    }
    ndr_truth = _project_ndr_cure(db, fit_true)

    # Honest 12-variant battery spanning BOTH unpartitioned 6-feature (8 variants) AND domain-partitioned (4 variants)
    fam = {q: [] for q in QUARTERS}
    variants = [
        fit_gold,                                                                                     # 1. Unpartitioned Weibull+logit (unpenalized)
        _fit_mixture_cure_mle(hist, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.10),   # 2. Unpartitioned L2=0.10
        _fit_mixture_cure_mle(hist, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.40),   # 3. Unpartitioned L2=0.40
        _fit_mixture_cure_mle(hist, dist="loglogistic", link="logit", unpartitioned=True, l2_pen=0.05),  # 4. Unpartitioned log-logistic
        _fit_mixture_cure_mle(hist, dist="lognormal", link="logit", unpartitioned=True, l2_pen=0.05),    # 5. Unpartitioned log-normal
        _fit_mixture_cure_mle(hist, dist="weibull", link="probit", unpartitioned=True, l2_pen=0.05),     # 6. Unpartitioned probit
        _fit_mixture_cure_mle(hist, dist="weibull", link="cloglog", unpartitioned=True, l2_pen=0.05),    # 7. Unpartitioned cloglog
        _fit_mixture_cure_mle(hist, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.05, huber_delta=2.0),  # 8. Unpartitioned Huber
        _fit_mixture_cure_mle(hist, dist="weibull", link="logit", unpartitioned=False, l2_pen=0.0),   # 9. Domain-partitioned Weibull+logit
        _fit_mixture_cure_mle(hist, dist="loglogistic", link="probit", unpartitioned=False, l2_pen=0.0), # 10. Domain-partitioned log-logistic+probit
        _fit_mixture_cure_mle(hist, dist="weibull", link="logit", unpartitioned=True, l2_pen=0.05, trim_exp=0.01), # 11. Unpartitioned 1% trimmed
    ]
    # 12. Cluster bootstrap resample (unpartitioned 6-feature MLE)
    brng = np.random.default_rng(SEED + 31)
    idx_b = brng.integers(0, len(hist), size=len(hist))
    variants.append(_fit_mixture_cure_mle(hist[idx_b], dist="weibull", link="logit", unpartitioned=True, l2_pen=0.05))

    for vf in variants:
        nv = _project_ndr_cure(db, vf)
        for qi, qlab in enumerate(QUARTERS):
            fam[qlab].append(float(nv[qi]))

    # 1. Reflex / Direct / Hedge: Trailing seasoned 12m renewal NDR applied flat across FY2027 renewal walls
    h12 = hist[hist[:, 1] == 1.0]
    h12_seas = h12[h12[:, 2] >= 2.0]
    seas_mult = float(np.mean(np.where(h12_seas[:, 5] == 1.0, np.exp(np.nan_to_num(h12_seas[:, 6], nan=0.0)), 0.0)))
    ndr_reflex = np.zeros(4)
    for qi, qnum in enumerate((1, 2, 3, 4)):
        mj = np.where(db["act_ren_qtr"] <= qnum, seas_mult, 1.0)
        ndr_reflex[qi] = float(np.sum(db["act_arr_weights"] * mj))

    # 2. Rigorous Standard Route: Discrete-Time Tenure Survival Logistic Regression (logit(renew ~ t_cur + F))
    #    + Renewal-Only OLS Expansion (conflates screened tenure survival with unscreened 24m/36m 1st renewals!)
    rm = hist[:, 5] == 1.0
    W_exp = np.column_stack([np.ones(rm.sum()), hist[rm, 7:13]])
    beta_exp, *_ = np.linalg.lstsq(W_exp, hist[rm, 6] / hist[rm, 1], rcond=None)
    sig_exp = float(np.std(hist[rm, 6] / hist[rm, 1] - W_exp @ beta_exp))

    W_ten = np.column_stack([np.ones(len(hist)), hist[:, 4], hist[:, 7:13]])
    res_ten = optimize.minimize(
        lambda b: -float(np.sum(hist[:, 5] * np.log(np.clip(_sigmoid(W_ten @ b), 1e-9, 1 - 1e-9))
                                + (1 - hist[:, 5]) * np.log(np.clip(1 - _sigmoid(W_ten @ b), 1e-9, 1 - 1e-9))))
                  + 0.01 * float(np.sum(b[1:] ** 2)),
        np.zeros(W_ten.shape[1]), method="BFGS",
    )
    b_ten = res_ten.x

    Wa_ten = np.column_stack([np.ones(len(db["Fa"])), db["act_t_cur"], db["Fa"]])
    p_ren_ten = _sigmoid(Wa_ten @ b_ten)
    Wa_exp = np.column_stack([np.ones(len(db["Fa"])), db["Fa"]])
    mult_ols = np.exp((Wa_exp @ beta_exp) * db["act_term_yrs"] + 0.5 * (sig_exp ** 2) * db["act_term_yrs"])
    ndr_rig = np.zeros(4)
    for qi, qnum in enumerate((1, 2, 3, 4)):
        mj = np.where(db["act_ren_qtr"] <= qnum, p_ren_ten * mult_ols, 1.0)
        ndr_rig[qi] = float(np.sum(db["act_arr_weights"] * mj))

    # Weibull PH (no cure) for one-fact shortcut & falsification check
    def _nll_weibull_ph(th):
        b = th[:7]
        k = math.exp(float(np.clip(th[7], -3.0, 3.0)))
        W = np.column_stack([np.ones(len(hist)), hist[:, 7:13]])
        lam = np.exp(np.clip(W @ b, -6.0, 4.0))
        sp = np.where(hist[:, 3] <= 0.0, 1.0, np.exp(-np.power(np.maximum(lam * hist[:, 3], 1e-12), k)))
        sc = np.exp(-np.power(np.maximum(lam * hist[:, 4], 1e-12), k))
        pr = np.clip(sc / np.maximum(sp, 1e-12), 1e-9, 1.0 - 1e-9)
        return -float(np.sum(hist[:, 5] * np.log(pr) + (1.0 - hist[:, 5]) * np.log(1.0 - pr)))

    res_ph = optimize.minimize(_nll_weibull_ph, np.zeros(8), method="BFGS")
    b_ph = res_ph.x[:7]
    k_ph = math.exp(float(res_ph.x[7]))
    Wa_ph = np.column_stack([np.ones(len(db["Fa"])), db["Fa"]])
    lam_ph = np.exp(Wa_ph @ b_ph)
    sp_ph = np.where(db["act_t_prev"] <= 0.0, 1.0, np.exp(-np.power(np.maximum(lam_ph * db["act_t_prev"], 1e-12), k_ph)))
    sc_ph = np.exp(-np.power(np.maximum(lam_ph * db["act_t_cur"], 1e-12), k_ph))
    p_ren_ph = np.clip(sc_ph / np.maximum(sp_ph, 1e-12), 0.0, 1.0)
    ndr_ph = np.zeros(4)
    for qi, qnum in enumerate((1, 2, 3, 4)):
        mj = np.where(db["act_ren_qtr"] <= qnum, p_ren_ph * mult_ols, 1.0)
        ndr_ph[qi] = float(np.sum(db["act_arr_weights"] * mj))

    # 3. Calibrated: 12m Gate-1 average survival extrapolated smoothly
    h12_g1 = h12[h12[:, 2] == 1.0]
    p12_avg = float(np.mean(h12_g1[:, 5]))
    ndr_cal = np.zeros(4)
    for qi, qnum in enumerate((1, 2, 3, 4)):
        p_c = np.power(p12_avg, db["act_term_yrs"] / 2.0)
        mj = np.where(db["act_ren_qtr"] <= qnum, p_c * mult_ols, 1.0)
        ndr_cal[qi] = float(np.sum(db["act_arr_weights"] * mj))

    # 4. Generous / Over-corrected: pure susceptible latency (pi = 0) + susceptible contraction everywhere
    lam_g = np.exp(fit_gold["b"][0] + db["Fa"] @ fit_gold["b"][1:])
    su_p = _su_latency(db["act_t_prev"], lam_g, fit_gold["k"], "weibull")
    su_c = _su_latency(db["act_t_cur"], lam_g, fit_gold["k"], "weibull")
    p_gen = np.clip(su_c / np.maximum(su_p, 1e-12), 0.0, 1.0)
    m_gen = np.exp(fit_gold["mu_s"] * db["act_term_yrs"])
    ndr_gen = np.zeros(4)
    for qi, qnum in enumerate((1, 2, 3, 4)):
        mj = np.where(db["act_ren_qtr"] <= qnum, p_gen * m_gen, 1.0)
        ndr_gen[qi] = float(np.sum(db["act_arr_weights"] * mj))

    # 5. Cutoff: operational 6-month seat-utilization contraction threshold grid (real operational units!)
    ndr_cut_grid = {}
    for label, ucut in (("util_drop_05", -0.05), ("util_drop_10", -0.10), ("util_drop_15", -0.15), ("util_drop_20", -0.20)):
        p_c = np.where((db["act_term_yrs"] >= 2) & (db["act_util_delta"] < ucut), 0.0, 0.90)
        arr_c = np.zeros(4)
        for qi, qnum in enumerate((1, 2, 3, 4)):
            mj = np.where(db["act_ren_qtr"] <= qnum, p_c * 0.95, 1.0)
            arr_c[qi] = float(np.sum(db["act_arr_weights"] * mj))
        ndr_cut_grid[label] = arr_c
    ndr_cut = ndr_cut_grid["util_drop_10"]

    # 6. One-fact shortcut: Weibull PH (no cure) + pooled OLS expansion
    ndr_onefact = ndr_ph

    # Falsification check on OBSERVABLE 2024-2026 records in real operational units (zero FY2027 coverage!):
    # 12-month contracts with declining 6-month seat utilization (seat_util_6m_delta < -0.05):
    # Gate-3 minus Gate-1 conditional renewal-survival screening jump
    h12_drop = h12[h12[:, 13] < -0.05]
    g1_sub = h12_drop[h12_drop[:, 2] == 1.0]
    g3_sub = h12_drop[h12_drop[:, 2] == 3.0]
    fals_truth = float(np.mean(g3_sub[:, 5]) - np.mean(g1_sub[:, 5]))

    def _p_cure_sub(sub, fit):
        pi = _link_prob(fit["g"][0] + sub[:, 7:13] @ fit["g"][1:], fit["link"])
        lam = np.exp(fit["b"][0] + sub[:, 7:13] @ fit["b"][1:])
        sp = pi + (1.0 - pi) * _su_latency(sub[:, 3], lam, fit["k"], fit["dist"])
        sc = pi + (1.0 - pi) * _su_latency(sub[:, 4], lam, fit["k"], fit["dist"])
        return float(np.mean(sc / np.maximum(sp, 1e-12)))

    def _p_ten_sub(sub):
        W = np.column_stack([np.ones(len(sub)), sub[:, 4], sub[:, 7:13]])
        return float(np.mean(_sigmoid(W @ b_ten)))

    def _p_ph_sub(sub):
        W = np.column_stack([np.ones(len(sub)), sub[:, 7:13]])
        lm = np.exp(W @ b_ph)
        sp = np.where(sub[:, 3] <= 0.0, 1.0, np.exp(-np.power(np.maximum(lm * sub[:, 3], 1e-12), k_ph)))
        sc = np.exp(-np.power(np.maximum(lm * sub[:, 4], 1e-12), k_ph))
        return float(np.mean(sc / np.maximum(sp, 1e-12)))

    def _p_gen_sub(sub):
        lm = np.exp(fit_gold["b"][0] + sub[:, 7:13] @ fit_gold["b"][1:])
        sp = _su_latency(sub[:, 3], lm, fit_gold["k"], "weibull")
        sc = _su_latency(sub[:, 4], lm, fit_gold["k"], "weibull")
        return float(np.mean(sc / np.maximum(sp, 1e-12)))

    fals_gold = _p_cure_sub(g3_sub, fit_gold) - _p_cure_sub(g1_sub, fit_gold)
    fals_rivals = {
        "reflex_flat": 0.0,
        "rigorous_tenure_logit": _p_ten_sub(g3_sub) - _p_ten_sub(g1_sub),
        "weibull_ph_nocure": _p_ph_sub(g3_sub) - _p_ph_sub(g1_sub),
        "generous_nocure": _p_gen_sub(g3_sub) - _p_gen_sub(g1_sub),
    }

    return {
        "fit": fit_gold,
        "golden": {q: float(ndr_gold[i]) for i, q in enumerate(QUARTERS)},
        "truth": {q: float(ndr_truth[i]) for i, q in enumerate(QUARTERS)},
        "family": fam,
        "routes": {
            "reflex": {q: float(ndr_reflex[i]) for i, q in enumerate(QUARTERS)},
            "direct": {q: float(ndr_reflex[i]) for i, q in enumerate(QUARTERS)},
            "rigorous": {q: float(ndr_rig[i]) for i, q in enumerate(QUARTERS)},
            "calibrated": {q: float(ndr_cal[i]) for i, q in enumerate(QUARTERS)},
            "generous": {q: float(ndr_gen[i]) for i, q in enumerate(QUARTERS)},
            "hedge": {q: float(ndr_reflex[i]) for i, q in enumerate(QUARTERS)},
            "cutoff": {q: float(ndr_cut[i]) for i, q in enumerate(QUARTERS)},
            "over": {q: float(ndr_gen[i]) for i, q in enumerate(QUARTERS)},
            "one_fact": {q: float(ndr_onefact[i]) for i, q in enumerate(QUARTERS)},
        },
        "cutoff_grid": {k: {q: float(v[i]) for i, q in enumerate(QUARTERS)} for k, v in ndr_cut_grid.items()},
        "falsification": {"truth": fals_truth, "golden": fals_gold, "rivals": fals_rivals, "n_g1": len(g1_sub), "n_g3": len(g3_sub)},
    }


def _combine_arr(b0, n_map, r_map):
    return {q: float(b0 * r_map[q] + n_map[q]) for q in QUARTERS}


def build_core_spec(seed=SEED):
    db = build_production_saas_database(seed=seed)
    s1 = reconcile_opening_arr_step1(db)
    s2 = compute_contracted_additions_step2(db)
    s3 = fit_and_forecast_ndr_step3(db)

    gold_arr = _combine_arr(s1["golden"]["B0"], s2["golden"], s3["golden"])
    truth_arr = _combine_arr(s1["truth"]["B0"], s2["truth"], s3["truth"])

    fam_arr = {q: [] for q in QUARTERS}
    for i in range(12):
        b0_i = s1["family"]["B0"][i]
        for q in QUARTERS:
            fam_arr[q].append(float(b0_i * s3["family"][q][i] + s2["family"][q][i]))

    def _lat_vals(lost_set):
        b0 = s1["routes"]["reflex"]["B0"] if "S1" in lost_set else s1["golden"]["B0"]
        nm = s2["routes"]["reflex"] if "S2" in lost_set else s2["golden"]
        rm = s3["routes"]["reflex"] if "S3" in lost_set else s3["golden"]
        return _combine_arr(b0, nm, rm)

    combos = [("S1",), ("S2",), ("S3",), ("S1", "S2"), ("S1", "S3"), ("S2", "S3"), ("S1", "S2", "S3")]
    lattice = {"+".join(c): _lat_vals(set(c)) for c in combos}

    direct_arr = _combine_arr(s1["routes"]["direct"]["B0"], s2["routes"]["direct"], s3["routes"]["direct"])
    rig_arr = _combine_arr(s1["routes"]["rigorous"]["B0"], s2["routes"]["rigorous"], s3["routes"]["rigorous"])
    gen_arr = _combine_arr(s1["routes"]["generous"]["B0"], s2["routes"]["generous"], s3["routes"]["generous"])
    cal_arr = _combine_arr(s1["routes"]["calibrated"]["B0"], s2["routes"]["calibrated"], s3["routes"]["calibrated"])
    hedge_arr = _combine_arr(s1["routes"]["hedge"]["B0"], s2["routes"]["hedge"], s3["routes"]["hedge"])
    cut_arr = _combine_arr(s1["routes"]["cutoff"]["B0"], s2["routes"]["cutoff"], s3["routes"]["cutoff"])

    members = {}
    for q in QUARTERS:
        members[q] = {
            "lines": [MILESTONE_GBP_M],
            "truth": truth_arr[q],
            "golden": gold_arr[q],
            "family": fam_arr[q],
            "routes": {"direct": direct_arr[q], "rigorous": rig_arr[q]},
        }

    over_s1 = _combine_arr(s1["routes"]["over"]["B0"], s2["golden"], s3["golden"])
    over_s2 = _combine_arr(s1["golden"]["B0"], s2["routes"]["over"], s3["golden"])
    over_s3 = _combine_arr(s1["golden"]["B0"], s2["golden"], s3["routes"]["over"])

    of_s1_m = _combine_arr(s1["routes"]["one_fact"]["B0"], s2["golden"], s3["golden"])
    of_s2_m = _combine_arr(s1["golden"]["B0"], s2["routes"]["one_fact"], s3["golden"])
    of_s3_m = _combine_arr(s1["golden"]["B0"], s2["golden"], s3["routes"]["one_fact"])

    figures = [
        {
            "id": "S1_B0_total", "step": "Step1", "weight": 1.0,
            "golden": s1["golden"]["B0"], "family": s1["family"]["B0"],
            "lattice": {"+".join(c): (s1["routes"]["reflex"]["B0"] if "S1" in c else s1["golden"]["B0"]) for c in combos},
            "routes": {r: s1["routes"][r]["B0"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S1_B0_enterprise", "step": "Step1", "weight": 1.0,
            "golden": s1["golden"]["B0_ent"], "family": s1["family"]["B0_ent"],
            "lattice": {"+".join(c): (s1["routes"]["reflex"]["B0_ent"] if "S1" in c else s1["golden"]["B0_ent"]) for c in combos},
            "routes": {r: s1["routes"][r]["B0_ent"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S1_overlap_stripped", "step": "Step1", "weight": 1.0,
            "golden": s1["golden"]["overlap"], "family": s1["family"]["overlap"],
            "lattice": {"+".join(c): (s1["routes"]["reflex"]["overlap"] if "S1" in c else s1["golden"]["overlap"]) for c in combos},
            "routes": {r: s1["routes"][r]["overlap"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S2_N_Q1", "step": "Step2", "weight": 1.0, "sentence": "S2_early",
            "golden": s2["golden"]["2027-Q1"], "family": s2["family"]["2027-Q1"],
            "lattice": {"+".join(c): (s2["routes"]["reflex"]["2027-Q1"] if "S2" in c else s2["golden"]["2027-Q1"]) for c in combos},
            "routes": {r: s2["routes"][r]["2027-Q1"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S2_N_Q2", "step": "Step2", "weight": 1.0, "sentence": "S2_early",
            "golden": s2["golden"]["2027-Q2"], "family": s2["family"]["2027-Q2"],
            "lattice": {"+".join(c): (s2["routes"]["reflex"]["2027-Q2"] if "S2" in c else s2["golden"]["2027-Q2"]) for c in combos},
            "routes": {r: s2["routes"][r]["2027-Q2"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S2_N_Q3", "step": "Step2", "weight": 1.0, "sentence": "S2_late",
            "golden": s2["golden"]["2027-Q3"], "family": s2["family"]["2027-Q3"],
            "lattice": {"+".join(c): (s2["routes"]["reflex"]["2027-Q3"] if "S2" in c else s2["golden"]["2027-Q3"]) for c in combos},
            "routes": {r: s2["routes"][r]["2027-Q3"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S2_N_Q4", "step": "Step2", "weight": 1.0, "sentence": "S2_late",
            "golden": s2["golden"]["2027-Q4"], "family": s2["family"]["2027-Q4"],
            "lattice": {"+".join(c): (s2["routes"]["reflex"]["2027-Q4"] if "S2" in c else s2["golden"]["2027-Q4"]) for c in combos},
            "routes": {r: s2["routes"][r]["2027-Q4"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S3_NDR_Q1", "step": "Step3", "weight": 1.0, "sentence": "S3_H1",
            "golden": s3["golden"]["2027-Q1"], "family": s3["family"]["2027-Q1"],
            "lattice": {"+".join(c): (s3["routes"]["reflex"]["2027-Q1"] if "S3" in c else s3["golden"]["2027-Q1"]) for c in combos},
            "routes": {r: s3["routes"][r]["2027-Q1"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S3_NDR_Q2", "step": "Step3", "weight": 1.0, "sentence": "S3_H1",
            "golden": s3["golden"]["2027-Q2"], "family": s3["family"]["2027-Q2"],
            "lattice": {"+".join(c): (s3["routes"]["reflex"]["2027-Q2"] if "S3" in c else s3["golden"]["2027-Q2"]) for c in combos},
            "routes": {r: s3["routes"][r]["2027-Q2"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S3_NDR_Q3", "step": "Step3", "weight": 1.0, "sentence": "S3_H2",
            "golden": s3["golden"]["2027-Q3"], "family": s3["family"]["2027-Q3"],
            "lattice": {"+".join(c): (s3["routes"]["reflex"]["2027-Q3"] if "S3" in c else s3["golden"]["2027-Q3"]) for c in combos},
            "routes": {r: s3["routes"][r]["2027-Q3"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
        {
            "id": "S3_NDR_Q4", "step": "Step3", "weight": 1.0, "sentence": "S3_H2",
            "golden": s3["golden"]["2027-Q4"], "family": s3["family"]["2027-Q4"],
            "lattice": {"+".join(c): (s3["routes"]["reflex"]["2027-Q4"] if "S3" in c else s3["golden"]["2027-Q4"]) for c in combos},
            "routes": {r: s3["routes"][r]["2027-Q4"] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")},
        },
    ]

    run_routes = {
        "generous": gen_arr,
        "calibrated": cal_arr,
        "hedge": hedge_arr,
        "cutoff": cut_arr,
    }
    for k, ndr_c in s3["cutoff_grid"].items():
        run_routes[f"cutoff:{k}"] = _combine_arr(s1["routes"]["cutoff"]["B0"], s2["routes"]["cutoff"], ndr_c)

    stumps = {
        "S1": {
            "axis": "who",
            "opens": "2027-Q2",
            "said_out_loud": "Unlinked post-migration subsidiary billing shells are double-counted inside consolidated parent MSA seat pools while Q4 credit memos mix overlap reversals with one-time P1 SLA outage credits",
            "steps_left": 4,
            "precedents": ["L08", "L28"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": of_s1_m,
                "figures": {
                    "S1_B0_total": s1["routes"]["one_fact"]["B0"],
                    "S1_B0_enterprise": s1["routes"]["one_fact"]["B0_ent"],
                    "S1_overlap_stripped": s1["routes"]["one_fact"]["overlap"],
                },
            },
        },
        "S2": {
            "axis": "what",
            "opens": "2027-Q1",
            "said_out_loud": "Recognized FY2027 contracted additions must exclude bundled implementation fees and unwaived break-clause ramps, shift scheduled starts by architecture provisioning lag, and compute annual API ratchets on sustained 3-month minimums net of burst waivers",
            "steps_left": 4,
            "precedents": ["L11", "L26"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": of_s2_m,
                "figures": {
                    "S2_N_Q1": s2["routes"]["one_fact"]["2027-Q1"],
                    "S2_N_Q2": s2["routes"]["one_fact"]["2027-Q2"],
                    "S2_N_Q3": s2["routes"]["one_fact"]["2027-Q3"],
                    "S2_N_Q4": s2["routes"]["one_fact"]["2027-Q4"],
                },
            },
        },
        "S3": {
            "axis": "when",
            "opens": "2027-Q2",
            "said_out_loud": "Maturing 24-month and 36-month contracts hit unscreened first renewal walls governed by separate platform-embedded cure incidence and accelerating discretionary disengagement latency with posterior-weighted expansion",
            "steps_left": 4,
            "precedents": ["L09", "L29"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": of_s3_m,
                "figures": {
                    "S3_NDR_Q1": s3["routes"]["one_fact"]["2027-Q1"],
                    "S3_NDR_Q2": s3["routes"]["one_fact"]["2027-Q2"],
                    "S3_NDR_Q3": s3["routes"]["one_fact"]["2027-Q3"],
                    "S3_NDR_Q4": s3["routes"]["one_fact"]["2027-Q4"],
                },
            },
        },
    }

    spec = {
        "task": "task40",
        "rubric": "v6",
        "profile": "pairs",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "figures": figures,
        "run_routes": run_routes,
        "steps": {
            "Step1": {"title": "Reconciled Dec-2026 Opening Base ARR (B0) via parent-subsidiary seat-pool & bank-settlement closure", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "FY2027 Q1-Q4 Contractually Recognized New-Logo, Ramp & API Ratchet Additions (N_contracted)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "FY2027 Q1-Q4 Installed-Base Cumulative Net Dollar Retention Path (R_net) via Joint Mixture-Cure Renewal-Gate MLE", "stumps": ["S3"], "share": 25.0},
        },
        "falsification": {
            "check": "2024-2026 12-month Gate-3 minus Gate-1 conditional renewal-survival screening jump on workspaces with >5 pp 6-month seat utilization contraction (seat_util_6m_delta < -0.05; observable historical slice, zero FY2027 target coverage)",
            "observes_target": False,
            "truth": s3["falsification"]["truth"],
            "golden": s3["falsification"]["golden"],
            "rivals": s3["falsification"]["rivals"],
        },
    }
    return db, s1, s2, s3, spec


def print_diagnostics(db, s1, s2, s3, spec):
    hist_org_ids = set(int(x) for x in db["hist_renewals"][:, 0])
    shadow_set = set(int(x) for x in np.where(db["ent_sub_shadow"])[0])
    print("=== UNIFIED PRODUCTION SAAS DATABASE SUMMARY (ALDERBROOK SYSTEMS LTD) ===")
    print(f"Existing organisations (2022-2026): {db['n_orgs']} (active Dec-2026 non-shadow: {int(np.sum(db['active_2026'] & (~db['ent_sub_shadow'])))}) | Prospective FY2027 new-logo orgs: {db['n_prospective_orgs']}")
    print(f"Consolidated shadow shells: {int(np.sum(db['ent_sub_shadow']))} (mapped in crosswalk: {int(np.sum(db['in_migration_map']))}, shadow rows in renewals: {len(hist_org_ids & shadow_set)})")
    print(f"Standalone subsidiaries: {int(np.sum(db['ent_sub_standalone']))} | One-time P1 SLA credits: {int(np.sum(db['sla_credit_has']))}")
    print(f"Seat-pack price-grid collision counts: {db['grid_collisions']}")
    print(f"Historical completed renewal gates (2024-2026): {len(db['hist_renewals'])} across {len(hist_org_ids)} unique non-shadow orgs | Historical provisioning deployments: {len(db['hist_prov_lag_days'])}")
    print(f"Telemetry ranges: webhooks=[{db['webhook_integrations_cnt'].min()}..{db['webhook_integrations_cnt'].max()}], util_delta=[{db['seat_util_6m_delta'].min():.3f}..{db['seat_util_6m_delta'].max():.3f}], esc_tix=[{db['escalated_tickets_qtr'].min()}..{db['escalated_tickets_qtr'].max()}]")
    print()
    print("=== STEP 1 (B0, GBP M) ===")
    print("  Golden:", {k: round(v, 4) for k, v in s1["golden"].items()})
    for rn in ("reflex", "rigorous", "calibrated", "generous", "cutoff", "one_fact"):
        print(f"  {rn:10s}:", {k: round(v, 4) for k, v in s1["routes"][rn].items()})
    print("  Bank Q4 closure (GBP M):", {k: round(v, 4) for k, v in s1["bank_closure"].items()})
    print()
    print("=== STEP 2 (N_contracted Q1..Q4, GBP M) ===")
    print("  Golden:", {k: round(v, 4) for k, v in s2["golden"].items()})
    for rn in ("reflex", "rigorous", "calibrated", "generous", "cutoff", "one_fact"):
        print(f"  {rn:10s}:", {k: round(v, 4) for k, v in s2["routes"][rn].items()})
    print()
    print("=== STEP 3 (R_net Q1..Q4, Cumulative NDR Ratio -- Unpartitioned 6-Feature Golden MLE) ===")
    print("  Golden:", {k: round(v, 4) for k, v in s3["golden"].items()})
    print("  Truth :", {k: round(v, 4) for k, v in s3["truth"].items()})
    f = s3["fit"]
    print(f"  Unpartitioned MLE: g={np.round(f['g'],3)}, b={np.round(f['b'],3)}, k={f['k']:.3f}, mu_e={f['mu_e']:.3f}, mu_s={f['mu_s']:.3f}")
    for rn in ("reflex", "rigorous", "calibrated", "generous", "cutoff", "one_fact"):
        print(f"  {rn:10s}:", {k: round(v, 4) for k, v in s3["routes"][rn].items()})
    print("  Falsification (12m Gate-3 minus Gate-1 jump on seat_util_6m_delta < -0.05):", {
        "n_g1": s3["falsification"]["n_g1"], "n_g3": s3["falsification"]["n_g3"],
        "truth": round(s3["falsification"]["truth"], 4),
        "golden": round(s3["falsification"]["golden"], 4),
        "rivals": {k: round(v, 4) for k, v in s3["falsification"]["rivals"].items()},
    })
    print()
    print("=== COMBINE LATTICE ARR(q) vs GBP 42.00M MILESTONE ===")
    print("  Golden:", {q: round(spec["members"][q]["golden"], 3) for q in QUARTERS})
    for k, v in sorted(spec["lattice"].items()):
        print(f"  {k:10s}:", {q: round(v[q], 3) for q in QUARTERS})
    print()


if __name__ == "__main__":
    db, s1, s2, s3, spec = build_core_spec(SEED)
    if "--json" not in sys.argv:
        print_diagnostics(db, s1, s2, s3, spec)
    sys.exit(corelib.run(spec))
