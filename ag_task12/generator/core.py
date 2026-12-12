#!/usr/bin/env python3
"""Architecture v7 core proof for ag_task12 (Laurentian Commercial Factoring Inc., Canada, CAD).

Proves three strictly independent all-hard OPEN analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF)
for selecting Laurentian's FY2027/28 commercial trade-receivables portfolio buyout option
(Core Invoice Discounting, Cross-Border Export Factoring, Industrial Supply-Chain Confirming, or Pass)
against Laurentian's CAD 5.00M minimum net risk-adjusted economic contribution hurdle:

  Step 1 (capacity_held_for_planned_use, L134 undefeated): FY2027/28 deployable factoring fee revenue
         (CAD M), recovering sector-specific revolving-facility LC capacity lock factors phi_s from
         upper-envelope utilization compression against concurrent scheduled import LCs.
  Step 2 (local_standards_linked_by_shared_raters): FY2027/28 funded carrying charge (CAD M),
         restating seller-quoted borrowing-base spreads from three regional syndicate agents
         (SYN_QC_NORD, SYN_ATL_EX, SYN_WEST_IND, zero direct overlap with LAURENTIAN_REF) onto
         Laurentian's Master Cooperative Treasury Standard via multi-hop affine (location + scale)
         network linking across shared co-lent facilities.
  Step 3 (support_effect, L135 undefeated): FY2027/28 expected retained first-loss tranche ECL
         E[min(L_block, D)] (CAD M), rescaling historical obligor-pool loss variance to contractual
         FY2027/28 quarterly tranche block support m_s via hierarchical variance-component
         decomposition Var(bar_L(v)) = tau_s^2 + sigma_e_s^2 / v before concave stop-loss integration.

Ends on sys.exit(corelib.run(spec)). Zero closed strategies (OS-01..OS-55); zero cross-step leakage.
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

SECTORS = ("CORE_DISC", "XBDR_EXPT", "INDL_CONF")
SECTOR_LABELS = {
    "CORE_DISC": "Core Invoice Discounting",
    "XBDR_EXPT": "Cross-Border Export Factoring",
    "INDL_CONF": "Industrial Supply-Chain Confirming",
    "PASS": "Pass",
}

HURDLE_CAD_M = 5.00

# Fixed annual acquisition amortization & integration overhead (CAD M), pinned in Term Sheet
FIXED_ACQ_AMORT = {
    "CORE_DISC": 3.40,
    "XBDR_EXPT": 3.60,
    "INDL_CONF": 3.80,
}

# =============================================================================
# STEP 1 WORLD & ESTIMATORS: capacity_held_for_planned_use (PRESERVED 100% FROM v6 / L134)
# =============================================================================
# 18 historical revolving facilities (6 per sector) x 1,500 business days (May 2021 - Apr 2027) = 27,000 rows
S1_TRUE = {
    "CORE_DISC": {"alpha": 0.960, "phi": 0.36, "base_u": 0.72, "fee_rate": 0.168},
    "XBDR_EXPT": {"alpha": 0.965, "phi": 1.48, "base_u": 0.64, "fee_rate": 0.184},
    "INDL_CONF": {"alpha": 0.962, "phi": 1.32, "base_u": 0.66, "fee_rate": 0.178},
}

# 12 monthly FY2027/28 facility plans (Jul 2027 - Jun 2028): (limit_cad_m, lc_face_cad_m, demand_cad_m)
S1_FY28_PLAN = {
    "CORE_DISC": {
        "limit":  np.array([268., 270., 274., 280., 284., 284., 280., 274., 272., 268., 268., 266.]),
        "lc":     np.array([ 64.,  70.,  82.,  96., 102., 100.,  92.,  84.,  76.,  68.,  64.,  62.]),
        "demand": np.array([250., 256., 264., 272., 276., 274., 268., 262., 258., 250., 248., 246.]),
    },
    "XBDR_EXPT": {
        "limit":  np.array([400., 404., 410., 418., 424., 424., 418., 410., 408., 404., 400., 400.]),
        "lc":     np.array([ 72.,  80.,  96., 110., 116., 114., 104.,  94.,  84.,  76.,  72.,  68.]),
        "demand": np.array([328., 336., 350., 362., 370., 366., 356., 346., 336., 330., 326., 324.]),
    },
    "INDL_CONF": {
        "limit":  np.array([504., 508., 518., 526., 536., 536., 526., 518., 514., 508., 504., 504.]),
        "lc":     np.array([ 84.,  94., 114., 130., 136., 134., 124., 112., 102.,  92.,  84.,  80.]),
        "demand": np.array([420., 430., 446., 462., 472., 468., 454., 444., 434., 424., 418., 416.]),
    },
}


def simulate_step1(rng):
    """Simulate 18 revolving facilities x 1,500 business days with concurrent active LC schedules."""
    n_fac_per_sec = 6
    n_days = 1500
    t_idx = np.arange(n_days)
    season = 0.08 * np.sin(2.0 * np.pi * t_idx / 250.0 - 0.6)
    records = {}
    for s in SECTORS:
        p = S1_TRUE[s]
        fac_ids, days, limits, lc_ratios, u_obs = [], [], [], [], []
        for f in range(n_fac_per_sec):
            base_lim = rng.uniform(45.0, 82.0)
            lim_f = base_lim * (1.0 + 0.03 * (t_idx / 250.0))
            ar = np.zeros(n_days)
            ar[0] = rng.normal(0.0, 0.04)
            for d in range(1, n_days):
                ar[d] = 0.96 * ar[d - 1] + rng.normal(0.0, 0.022)
            lc_r = np.clip(0.22 + 0.09 * np.sin(2.0 * np.pi * t_idx / 250.0 - 0.5) + ar + rng.normal(0.0, 0.015, n_days),
                           0.04, 0.45)
            fac_offset = rng.normal(0.0, 0.015)
            u_dem = p["base_u"] + fac_offset + 0.42 * lc_r + season + rng.normal(0.0, 0.145, n_days)
            wave = (t_idx % 20 >= 12).astype(float) * rng.uniform(0.18, 0.34, n_days)
            u_cap = p["alpha"] - p["phi"] * lc_r + rng.normal(0.0, 0.012, n_days)
            u = np.clip(np.minimum(u_dem + wave, u_cap), 0.08, 0.992)

            fac_ids.append(np.full(n_days, f, dtype=int))
            days.append(t_idx)
            limits.append(lim_f)
            lc_ratios.append(lc_r)
            u_obs.append(u)
        records[s] = {
            "fac": np.concatenate(fac_ids),
            "day": np.concatenate(days),
            "limit": np.concatenate(limits),
            "lc_ratio": np.concatenate(lc_ratios),
            "u_obs": np.concatenate(u_obs),
        }
    return records


def fit_quantile_line(x, y, tau=0.97, weights=None):
    """Fit y ~ alpha - phi * x by linear quantile regression (exact check-loss minimization)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    w = np.ones_like(x) if weights is None else np.asarray(weights, dtype=float)
    X = np.column_stack([np.ones_like(x), x])

    def obj(b):
        r = y - X @ b
        loss = np.where(r >= 0.0, tau * r, (tau - 1.0) * r)
        return float(np.sum(w * loss))

    qs = np.quantile(x, [0.1, 0.9])
    hi_lo = np.quantile(y[x <= np.quantile(x, 0.2)], tau)
    hi_hi = np.quantile(y[x >= np.quantile(x, 0.8)], tau)
    slope0 = (hi_hi - hi_lo) / max(qs[1] - qs[0], 1e-4)
    b0 = np.array([hi_lo - slope0 * qs[0], slope0])
    res = optimize.minimize(obj, b0, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7, "maxiter": 2000})
    return float(res.x[0]), float(-res.x[1])


def fit_binned_frontier(x, y, tau=0.97, n_bins=16):
    """Binned upper-percentile OLS across lc_ratio quantile bins (evaluated at frontier-point mean x)."""
    edges = np.quantile(x, np.linspace(0.0, 1.0, n_bins + 1))
    bx, by = [], []
    for i in range(n_bins):
        mask = (x >= edges[i]) & (x <= edges[i + 1] if i == n_bins - 1 else x < edges[i + 1])
        if np.sum(mask) >= 30:
            xm, ym = x[mask], y[mask]
            q_val = float(np.quantile(ym, tau))
            near = ym >= np.quantile(ym, max(0.85, tau - 0.04))
            bx.append(float(np.mean(xm[near])))
            by.append(q_val)
    slope, intercept = np.polyfit(bx, by, 1)
    return float(intercept), float(-slope)


def s1_fee_revenue(sector, alpha, phi):
    """Project FY2027/28 deployable factoring fee revenue (CAD M) from pinned Term Sheet plan."""
    pl = S1_FY28_PLAN[sector]
    lc_r = pl["lc"] / pl["limit"]
    eff_cap = pl["limit"] * np.maximum(0.0, alpha - phi * lc_r)
    deployable = np.minimum(pl["demand"], eff_cap)
    return float(np.sum((S1_TRUE[sector]["fee_rate"] / 12.0) * deployable))


def step1_all_estimates(rec1):
    """Compute truth, golden, 10 defensible variants, and all rival/shortcut routes for Step 1."""
    truth = {s: s1_fee_revenue(s, S1_TRUE[s]["alpha"], S1_TRUE[s]["phi"]) for s in SECTORS}
    g_params = {s: fit_quantile_line(rec1[s]["lc_ratio"], rec1[s]["u_obs"], tau=0.97) for s in SECTORS}
    golden = {s: s1_fee_revenue(s, *g_params[s]) for s in SECTORS}

    # Per-facility P97 frontier slopes (proves cross-sector pooling fails at every single XBDR/INDL facility)
    fac_phis = {}
    for s in SECTORS:
        r = rec1[s]
        fac_phis[s] = [fit_quantile_line(r["lc_ratio"][r["fac"] == f], r["u_obs"][r["fac"] == f], tau=0.97)[1]
                       for f in range(6)]

    v_specs = [
        ("qr_97",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.97)),
        ("qr_95",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.95)),
        ("qr_96",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.96)),
        ("qr_98",         lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.98)),
        ("qr_985",        lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.985)),
        ("bin16_p97",     lambda r: fit_binned_frontier(r["lc_ratio"], r["u_obs"], tau=0.97, n_bins=16)),
        ("bin20_p96",     lambda r: fit_binned_frontier(r["lc_ratio"], r["u_obs"], tau=0.96, n_bins=20)),
        ("bin24_p98",     lambda r: fit_binned_frontier(r["lc_ratio"], r["u_obs"], tau=0.98, n_bins=24)),
        ("recent4y_qr97", lambda r: fit_quantile_line(r["lc_ratio"][r["day"] >= 500], r["u_obs"][r["day"] >= 500], tau=0.97)),
        ("limw_qr97",     lambda r: fit_quantile_line(r["lc_ratio"], r["u_obs"], tau=0.97, weights=r["limit"])),
    ]
    variants = {vname: {s: s1_fee_revenue(s, *fn(rec1[s])) for s in SECTORS} for vname, fn in v_specs}

    raw_headroom = {s: s1_fee_revenue(s, 0.965, 0.0) for s in SECTORS}
    ols_slopes, ols_mean_route = {}, {}
    for s in SECTORS:
        sl, _ = np.polyfit(rec1[s]["lc_ratio"], rec1[s]["u_obs"], 1)
        ols_slopes[s] = float(sl)
        ols_mean_route[s] = s1_fee_revenue(s, 0.965, max(0.0, float(-sl)))
    one_to_one = {s: s1_fee_revenue(s, 0.965, 1.00) for s in SECTORS}
    all_x = np.concatenate([rec1[s]["lc_ratio"] for s in SECTORS])
    all_y = np.concatenate([rec1[s]["u_obs"] for s in SECTORS])
    a_pool, phi_pool = fit_quantile_line(all_x, all_y, tau=0.97)
    pooled_frontier = {s: s1_fee_revenue(s, a_pool, phi_pool) for s in SECTORS}
    over_side = {s: s1_fee_revenue(s, 0.965, 1.95) for s in SECTORS}
    generous = {s: s1_fee_revenue(s, 0.960, 1.10) for s in SECTORS}
    cutoff_q75, cutoff_q85 = {}, {}
    for s in SECTORS:
        r = rec1[s]
        q75 = np.quantile(r["lc_ratio"], 0.75)
        q85 = np.quantile(r["lc_ratio"], 0.85)
        cap75 = float(np.quantile(r["u_obs"][r["lc_ratio"] <= q75], 0.97))
        cap85 = float(np.quantile(r["u_obs"][r["lc_ratio"] <= q85], 0.97))
        cutoff_q75[s] = s1_fee_revenue(s, cap75, 0.0)
        cutoff_q85[s] = s1_fee_revenue(s, cap85, 0.0)
    hedge    = {s: 0.65 * raw_headroom[s] + 0.35 * one_to_one[s] for s in SECTORS}
    hedge_20 = {s: 0.80 * raw_headroom[s] + 0.20 * one_to_one[s] for s in SECTORS}
    hedge_50 = {s: 0.50 * raw_headroom[s] + 0.50 * one_to_one[s] for s in SECTORS}

    obs_hi_p97, g_hi_p97, raw_hi_p97, one_hi_p97, pool_hi_p97 = [], [], [], [], []
    for s in SECTORS:
        r = rec1[s]
        hi = r["lc_ratio"] >= np.quantile(r["lc_ratio"], 0.75)
        med_lc = float(np.median(r["lc_ratio"][hi]))
        obs_hi_p97.append(float(np.quantile(r["u_obs"][hi], 0.97)))
        g_hi_p97.append(g_params[s][0] - g_params[s][1] * med_lc)
        raw_hi_p97.append(0.965)
        one_hi_p97.append(0.965 - 1.00 * med_lc)
        pool_hi_p97.append(a_pool - phi_pool * med_lc)
    f1 = {
        "truth": 0.0,
        "golden": float(np.mean(np.abs(np.array(g_hi_p97) - np.array(obs_hi_p97)))),
        "rivals": {
            "raw_headroom": float(np.mean(np.abs(np.array(raw_hi_p97) - np.array(obs_hi_p97)))),
            "one_to_one_lc": float(np.mean(np.abs(np.array(one_hi_p97) - np.array(obs_hi_p97)))),
            "pooled_frontier": float(np.mean(np.abs(np.array(pool_hi_p97) - np.array(obs_hi_p97)))),
        },
        "ols_mean_slopes": ols_slopes,
        "pooled_params": (a_pool, phi_pool),
        "fac_phis": fac_phis,
    }

    return {
        "truth": truth, "golden": golden, "params": g_params, "variants": variants,
        "hurried": raw_headroom, "direct": raw_headroom, "rigorous": one_to_one,
        "one_fact": one_to_one, "pooled": pooled_frontier, "ols_mean": ols_mean_route,
        "over": over_side, "generous": generous, "hedge": hedge, "hedge_20": hedge_20,
        "hedge_50": hedge_50, "cutoff": cutoff_q75, "cutoff_strict": cutoff_q85, "f1": f1,
    }


# =============================================================================
# STEP 2 WORLD & ESTIMATORS: local_standards_linked_by_shared_raters
# Multi-Hop Affine (Location + Scale) Syndicated Lender Funding-Spread Network Linking
# =============================================================================
# 11 Canadian regional syndicate agents forming a 3-hop over-determined co-lending network
# anchored at LAURENTIAN_REF (a=0, b=1.0). ZERO direct overlap between LAURENTIAN_REF (or Layer 1)
# and the three terminal seller syndicate agents (SYN_QC_NORD, SYN_ATL_EX, SYN_WEST_IND).
# Every single adjacent co-lending edge has a modest slope ratio in [0.64, 1.21], yet compounding
# over 3 hops yields b_QC=0.38, b_ATL=1.68, b_WEST=0.36. Shared co-lent facilities span [105, 745] bps
# (ZERO extrapolation beyond historical support), while additive TWFE and log-TWFE both fail 0/3!
S2_AGENTS = (
    "LAURENTIAN_REF",  # 0: Layer 0 reference standard
    "SYN_MTL_CEN",     # 1: Layer 1 compressed bridge A
    "SYN_TOR_BAY",     # 2: Layer 1 compressed bridge B
    "SYN_OTT_CAP",     # 3: Layer 1 expanding bridge A
    "SYN_HAL_COM",     # 4: Layer 1 expanding bridge B
    "SYN_ONT_COR",     # 5: Layer 2 compressed bridge C
    "SYN_PRR_COM",     # 6: Layer 2 compressed bridge D
    "SYN_MAR_TRD",     # 7: Layer 2 expanding bridge C
    "SYN_BC_PAC",      # 8: Layer 2 expanding bridge D
    "SYN_QC_NORD",     # 9: Layer 3 terminal seller agent for CORE_DISC
    "SYN_ATL_EX",      # 10: Layer 3 terminal seller agent for XBDR_EXPT
    "SYN_WEST_IND",    # 11: Layer 3 terminal seller agent for INDL_CONF
)
S2_IDX = {a: i for i, a in enumerate(S2_AGENTS)}

S2_AGENT_TRUE = {
    "LAURENTIAN_REF": {"a":    0.0, "b": 1.00},
    "SYN_MTL_CEN":    {"a":   95.0, "b": 0.77},
    "SYN_TOR_BAY":    {"a":   30.0, "b": 0.79},
    "SYN_OTT_CAP":    {"a":  -28.0, "b": 1.19},
    "SYN_HAL_COM":    {"a":  -42.0, "b": 1.21},
    "SYN_ONT_COR":    {"a":  245.0, "b": 0.56},
    "SYN_PRR_COM":    {"a":   40.0, "b": 0.55},
    "SYN_MAR_TRD":    {"a":  -72.0, "b": 1.42},
    "SYN_BC_PAC":     {"a":  -88.0, "b": 1.40},
    "SYN_QC_NORD":    {"a":  460.0, "b": 0.38},
    "SYN_ATL_EX":     {"a": -120.0, "b": 1.68},
    "SYN_WEST_IND":   {"a":   42.0, "b": 0.36},
}

# 22 co-lending edges (with closed 3-cycles and 4-cycles; min distance from REF to terminals = 3 hops)
# Each tuple: (agent_u, agent_v, n_shared_facilities, theta_mean_bps, theta_sd_bps)
S2_EDGES = [
    # Layer 0 <-> Layer 1 (REF book centers around 365 bps across full [105, 745] span)
    ("LAURENTIAN_REF", "SYN_MTL_CEN", 260, 385.0, 125.0),
    ("LAURENTIAN_REF", "SYN_TOR_BAY", 260, 355.0, 125.0),
    ("LAURENTIAN_REF", "SYN_OTT_CAP", 260, 310.0, 115.0),
    ("LAURENTIAN_REF", "SYN_HAL_COM", 260, 295.0, 115.0),
    # Layer 1 cross-links (triangles with REF)
    ("SYN_MTL_CEN",    "SYN_TOR_BAY", 220, 375.0, 125.0),
    ("SYN_OTT_CAP",    "SYN_HAL_COM", 220, 290.0, 115.0),
    # Layer 1 <-> Layer 2
    ("SYN_MTL_CEN",    "SYN_ONT_COR", 240, 410.0, 130.0),
    ("SYN_TOR_BAY",    "SYN_ONT_COR", 240, 405.0, 130.0),
    ("SYN_MTL_CEN",    "SYN_PRR_COM", 240, 330.0, 130.0),
    ("SYN_TOR_BAY",    "SYN_PRR_COM", 240, 325.0, 130.0),
    ("SYN_OTT_CAP",    "SYN_MAR_TRD", 240, 255.0, 110.0),
    ("SYN_HAL_COM",    "SYN_MAR_TRD", 240, 250.0, 110.0),
    ("SYN_OTT_CAP",    "SYN_BC_PAC",  240, 260.0, 110.0),
    ("SYN_HAL_COM",    "SYN_BC_PAC",  240, 245.0, 110.0),
    # Layer 2 cross-links (closed quads & triangles)
    ("SYN_ONT_COR",    "SYN_PRR_COM", 220, 370.0, 130.0),
    ("SYN_MAR_TRD",    "SYN_BC_PAC",  220, 245.0, 110.0),
    # Layer 2 <-> Layer 3 (Terminal seller agents: full [105, 745] support, shifted means!)
    ("SYN_ONT_COR",    "SYN_QC_NORD",  260, 440.0, 135.0),
    ("SYN_PRR_COM",    "SYN_QC_NORD",  260, 435.0, 135.0),
    ("SYN_MAR_TRD",    "SYN_ATL_EX",   260, 235.0, 105.0),
    ("SYN_BC_PAC",     "SYN_ATL_EX",   260, 230.0, 105.0),
    ("SYN_PRR_COM",    "SYN_WEST_IND", 260, 305.0, 135.0),
    ("SYN_ONT_COR",    "SYN_WEST_IND", 260, 315.0, 135.0),
]

# 3-lender syndicated triangle facilities (400 facilities x 3 quotes = 1,200 rows; strengthens graph cycles)
S2_TRIANGLES = [
    ("LAURENTIAN_REF", "SYN_MTL_CEN", "SYN_TOR_BAY", 100, 370.0, 125.0),
    ("LAURENTIAN_REF", "SYN_OTT_CAP", "SYN_HAL_COM", 100, 300.0, 115.0),
    ("SYN_ONT_COR",    "SYN_PRR_COM", "SYN_QC_NORD", 100, 435.0, 135.0),
    ("SYN_MAR_TRD",    "SYN_BC_PAC",  "SYN_ATL_EX",  100, 235.0, 105.0),
    ("SYN_ONT_COR",    "SYN_PRR_COM", "SYN_WEST_IND", 100, 310.0, 135.0),
]

S2_NOISE_BPS = 6.5  # Realistic credit-committee quote noise (|r| < 0.995, reliability > 0.993 -> zero EIV / OS-13 fork!)
FY28_CORRA_PCT = 3.80

# Pinned FY2027/28 buyout funding schedules (CAD M funded EAD, seller syndicate agent, true ref spread bps)
S2_FY28_BUYOUTS = {
    "CORE_DISC": {
        "seller_agent": "SYN_QC_NORD",
        "funded_ead_cad_m": 135.0,
        "true_ref_spread_bps": 138.0,   # all-in 5.18% -> CAD 6.993M
        "spread_sd_bps": 18.0,
    },
    "XBDR_EXPT": {
        "seller_agent": "SYN_ATL_EX",
        "funded_ead_cad_m": 225.0,
        "true_ref_spread_bps": 405.0,   # all-in 7.85% -> CAD 17.663M
        "spread_sd_bps": 28.0,
    },
    "INDL_CONF": {
        "seller_agent": "SYN_WEST_IND",
        "funded_ead_cad_m": 315.0,
        "true_ref_spread_bps": 692.0,   # all-in 10.72% -> CAD 33.768M
        "spread_sd_bps": 32.0,
    },
}


def simulate_step2(rng):
    """Simulate 6-year multi-agent syndicated co-lending panel and FY2027/28 seller buyout rosters."""
    fac_ids, agent_ids, quarters, tranches, spreads, is_tri = [], [], [], [], [], []
    fac_true_theta = []
    fid = 0

    for u_name, v_name, n_fac, th_mu, th_sd in S2_EDGES:
        u_i, v_i = S2_IDX[u_name], S2_IDX[v_name]
        pu, pv = S2_AGENT_TRUE[u_name], S2_AGENT_TRUE[v_name]
        # Ensure historical support covers [105, 740] on compressed/ref links and [105, 560] on ATL branch
        lo_c = 105.0
        hi_c = 580.0 if ("ATL" in v_name or "MAR" in v_name or "BC" in v_name or "OTT" in v_name or "HAL" in v_name) else 745.0
        th = np.clip(rng.normal(th_mu, th_sd, n_fac), lo_c, hi_c)
        # Include 8% broad-support facilities so target buyout spreads always sit strictly inside observed support
        n_broad = max(12, int(0.08 * n_fac))
        th[:n_broad] = rng.uniform(lo_c + 2.0, hi_c - 2.0, n_broad)
        qtr = rng.integers(0, 24, size=n_fac)
        tr_sz = rng.uniform(8.0, 42.0, size=n_fac)
        yu = pu["a"] + pu["b"] * th + rng.normal(0.0, S2_NOISE_BPS, n_fac)
        yv = pv["a"] + pv["b"] * th + rng.normal(0.0, S2_NOISE_BPS, n_fac)
        f_arr = np.arange(fid, fid + n_fac, dtype=int)
        fid += n_fac

        fac_true_theta.append(th)
        fac_ids.extend([f_arr, f_arr])
        agent_ids.extend([np.full(n_fac, u_i, dtype=int), np.full(n_fac, v_i, dtype=int)])
        quarters.extend([qtr, qtr])
        tranches.extend([tr_sz, tr_sz])
        spreads.extend([yu, yv])
        is_tri.extend([np.zeros(n_fac, dtype=int), np.zeros(n_fac, dtype=int)])

    for u_name, v_name, w_name, n_fac, th_mu, th_sd in S2_TRIANGLES:
        u_i, v_i, w_i = S2_IDX[u_name], S2_IDX[v_name], S2_IDX[w_name]
        pu, pv, pw = S2_AGENT_TRUE[u_name], S2_AGENT_TRUE[v_name], S2_AGENT_TRUE[w_name]
        lo_c = 105.0
        hi_c = 580.0 if "ATL" in w_name or "HAL" in w_name else 745.0
        th = np.clip(rng.normal(th_mu, th_sd, n_fac), lo_c, hi_c)
        qtr = rng.integers(0, 24, size=n_fac)
        tr_sz = rng.uniform(12.0, 48.0, size=n_fac)
        yu = pu["a"] + pu["b"] * th + rng.normal(0.0, S2_NOISE_BPS, n_fac)
        yv = pv["a"] + pv["b"] * th + rng.normal(0.0, S2_NOISE_BPS, n_fac)
        yw = pw["a"] + pw["b"] * th + rng.normal(0.0, S2_NOISE_BPS, n_fac)
        f_arr = np.arange(fid, fid + n_fac, dtype=int)
        fid += n_fac

        fac_true_theta.append(th)
        fac_ids.extend([f_arr, f_arr, f_arr])
        agent_ids.extend([
            np.full(n_fac, u_i, dtype=int),
            np.full(n_fac, v_i, dtype=int),
            np.full(n_fac, w_i, dtype=int),
        ])
        quarters.extend([qtr, qtr, qtr])
        tranches.extend([tr_sz, tr_sz, tr_sz])
        spreads.extend([yu, yv, yw])
        is_tri.extend([np.ones(n_fac, dtype=int), np.ones(n_fac, dtype=int), np.ones(n_fac, dtype=int)])

    # Simulate 30 seller-quoted underlying buyout facilities per candidate portfolio
    buyout_rosters = {}
    for s in SECTORS:
        cfg = S2_FY28_BUYOUTS[s]
        ag = cfg["seller_agent"]
        pa = S2_AGENT_TRUE[ag]
        n_b = 30
        w_raw = rng.uniform(0.6, 1.5, n_b)
        weights = w_raw / np.sum(w_raw)
        th_raw = rng.normal(cfg["true_ref_spread_bps"], cfg["spread_sd_bps"], n_b)
        # Center weighted mean exactly at true_ref_spread_bps (realistic portfolio roster calibration)
        th_b = th_raw - (float(np.sum(weights * th_raw)) - cfg["true_ref_spread_bps"])
        y_seller = pa["a"] + pa["b"] * th_b + rng.normal(0.0, S2_NOISE_BPS, n_b)
        buyout_rosters[s] = {
            "seller_agent": ag,
            "agent_idx": S2_IDX[ag],
            "weights": weights,
            "true_theta": th_b,
            "quoted_spread_bps": y_seller,
            "weighted_quoted_bps": float(np.sum(weights * y_seller)),
        }

    return {
        "n_fac": fid,
        "n_agents": len(S2_AGENTS),
        "fac": np.concatenate(fac_ids),
        "agent": np.concatenate(agent_ids),
        "quarter": np.concatenate(quarters),
        "tranche": np.concatenate(tranches),
        "spread": np.concatenate(spreads),
        "is_tri": np.concatenate(is_tri),
        "fac_true_theta": np.concatenate(fac_true_theta),
        "buyouts": buyout_rosters,
    }


def _re_index_fac(fac):
    uniq, inv = np.unique(fac, return_inverse=True)
    return inv, len(uniq)


def fit_s2_twfe(fac, agent, y, n_agents, weights=None, log_scale=False):
    """Exact Two-Way Fixed Effects y ~ theta_i + alpha_j (or log(y) ~ theta_i + alpha_j), alpha_0 = 0."""
    f_inv, n_f = _re_index_fac(fac)
    yy = np.log(np.maximum(y, 1.0)) if log_scale else np.asarray(y, dtype=float)
    w = np.ones_like(yy) if weights is None else np.asarray(weights, dtype=float)

    # Schur-complement elimination of facility fixed effects -> exact (n_agents-1)x(n_agents-1) solve
    w_fac = np.bincount(f_inv, weights=w, minlength=n_f)
    # Build weighted agent-indicator matrix A (N x K), K = n_agents - 1 (agent 0 is ref)
    K = n_agents - 1
    # Project out weighted facility mean: M_f v = v - (sum_{i in f} w_i v_i) / w_f
    y_fbar = np.bincount(f_inv, weights=w * yy, minlength=n_f) / np.maximum(w_fac, 1e-12)
    y_tilde = yy - y_fbar[f_inv]

    G = np.zeros((K, K), dtype=float)
    rhs = np.zeros(K, dtype=float)
    # Vectorized column-by-column projection (K = 11 -> instantaneous!)
    cols = []
    for k in range(K):
        d = (agent == (k + 1)).astype(float)
        d_fbar = np.bincount(f_inv, weights=w * d, minlength=n_f) / np.maximum(w_fac, 1e-12)
        d_tilde = d - d_fbar[f_inv]
        cols.append(d_tilde)
        rhs[k] = float(np.sum(w * d_tilde * y_tilde))
    D_mat = np.column_stack(cols)
    G = (D_mat * w[:, None]).T @ D_mat
    alpha_free = np.linalg.solve(G, rhs)
    alpha = np.zeros(n_agents, dtype=float)
    alpha[1:] = alpha_free
    theta = np.bincount(f_inv, weights=w * (yy - alpha[agent]), minlength=n_f) / np.maximum(w_fac, 1e-12)
    pred = theta[f_inv] + alpha[agent]
    ss_res = float(np.sum(w * (yy - pred) ** 2))
    ss_tot = float(np.sum(w * (yy - float(np.average(yy, weights=w))) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
    return alpha, theta, r2


def fit_s2_als_affine(fac, agent, y, n_agents, weights=None, loss="l2", trim_frac=0.0):
    """Joint bilinear Alternating Least Squares / IRLS affine network fit: y_ij = a_j + b_j * theta_i, a_0=0, b_0=1."""
    f_inv, n_f = _re_index_fac(fac)
    yy = np.asarray(y, dtype=float)
    base_w = np.ones_like(yy) if weights is None else np.asarray(weights, dtype=float)

    # Initialize from pairwise graph OLS for fast guaranteed global convergence
    a, b = fit_s2_graph_pairwise(fac, agent, yy, n_agents, edge_method="ols")
    w = base_w.copy()

    for it in range(180):
        # Step 1: exact weighted update of facility latent spreads theta_i
        b_obs = b[agent]
        a_obs = a[agent]
        num = np.bincount(f_inv, weights=w * b_obs * (yy - a_obs), minlength=n_f)
        den = np.bincount(f_inv, weights=w * (b_obs ** 2), minlength=n_f)
        theta = num / np.maximum(den, 1e-12)

        # Step 2: exact weighted 2-param OLS update of (a_j, b_j) for j = 1..n_agents-1
        a_new = a.copy()
        b_new = b.copy()
        for j in range(1, n_agents):
            m = agent == j
            if np.sum(m) < 5:
                continue
            th_j = theta[f_inv[m]]
            y_j = yy[m]
            w_j = w[m]
            sw = float(np.sum(w_j))
            mt = float(np.sum(w_j * th_j) / sw)
            my = float(np.sum(w_j * y_j) / sw)
            dt = th_j - mt
            dy = y_j - my
            b_hat = float(np.sum(w_j * dt * dy) / max(float(np.sum(w_j * dt * dt)), 1e-12))
            a_hat = my - b_hat * mt
            a_new[j] = a_hat
            b_new[j] = b_hat

        delta = max(float(np.max(np.abs(a_new - a))), float(np.max(np.abs(b_new - b))) * 100.0)
        a, b = a_new, b_new

        if loss in ("huber", "l1") or trim_frac > 0.0:
            res = yy - (a[agent] + b[agent] * theta[f_inv])
            mad = float(np.median(np.abs(res))) * 1.4826 + 1e-6
            if loss == "huber":
                d_cut = 1.345 * mad
                rw = np.where(np.abs(res) <= d_cut, 1.0, d_cut / np.abs(res))
                w = base_w * rw
            elif loss == "l1":
                rw = 1.0 / np.maximum(np.abs(res), 0.15 * mad)
                w = base_w * rw
            elif trim_frac > 0.0 and it >= 10:
                hi_q = float(np.quantile(np.abs(res), 1.0 - trim_frac))
                w = base_w * (np.abs(res) <= hi_q).astype(float)
        if delta < 1e-8 and it >= 15:
            break
    return a, b


def _pairwise_line(x, y, method="ols"):
    """Fit y = c + m * x by OLS, Deming/TLS (equal error variance), or Reduced Major Axis (geometric mean)."""
    mx, my = float(np.mean(x)), float(np.mean(y))
    dx, dy = x - mx, y - my
    sxx = float(np.mean(dx * dx))
    syy = float(np.mean(dy * dy))
    sxy = float(np.mean(dx * dy))
    if method == "ols":
        m = sxy / max(sxx, 1e-12)
    elif method == "deming":
        # Orthogonal / Deming regression (lambda = 1)
        m = ((syy - sxx) + math.sqrt((syy - sxx) ** 2 + 4.0 * sxy * sxy)) / max(2.0 * sxy, 1e-12)
    elif method == "rma":
        # Reduced Major Axis (geometric mean of OLS y|x and 1 / OLS x|y)
        m = math.copysign(math.sqrt(syy / max(sxx, 1e-12)), sxy)
    else:
        raise ValueError(method)
    c = my - m * mx
    return c, m


def fit_s2_graph_pairwise(fac, agent, y, n_agents, edge_method="ols", shortest_only=False):
    """Pairwise edge affine fits combined over the co-lending graph via WLS log-slope & intercept adjustment."""
    # Group quotes by facility to extract all observed co-lending pairs (u < v)
    order = np.argsort(fac, kind="mergesort")
    f_s, a_s, y_s = fac[order], agent[order], y[order]
    splits = np.flatnonzero(np.diff(f_s)) + 1
    starts = np.concatenate([[0], splits])
    ends = np.concatenate([splits, [len(f_s)]])

    pair_data = {}
    for st, en in zip(starts, ends):
        if en - st < 2:
            continue
        ags = a_s[st:en]
        ys = y_s[st:en]
        for i in range(len(ags)):
            for j in range(i + 1, len(ags)):
                u, v = int(ags[i]), int(ags[j])
                yu, yv = float(ys[i]), float(ys[j])
                if u > v:
                    u, v, yu, yv = v, u, yv, yu
                pair_data.setdefault((u, v), []).append((yu, yv))

    edge_fits = []
    for (u, v), pts in sorted(pair_data.items()):
        if len(pts) < 15:
            continue
        arr = np.asarray(pts, dtype=float)
        c_uv, m_uv = _pairwise_line(arr[:, 0], arr[:, 1], method=edge_method)
        if m_uv > 0.05:
            edge_fits.append((u, v, c_uv, m_uv, float(len(pts))))

    if shortest_only:
        # Use BFS spanning tree edges from LAURENTIAN_REF (node 0) only
        adj = {i: [] for i in range(n_agents)}
        for u, v, c_uv, m_uv, n_p in edge_fits:
            adj[u].append((v, c_uv, m_uv, n_p))
            adj[v].append((u, -c_uv / m_uv, 1.0 / m_uv, n_p))
        a = np.zeros(n_agents, dtype=float)
        b = np.ones(n_agents, dtype=float)
        visited = {0}
        queue = [0]
        while queue:
            u = queue.pop(0)
            # Sort neighbors deterministically by largest shared count
            for v, c_uv, m_uv, _ in sorted(adj[u], key=lambda t: (-t[3], t[0])):
                if v not in visited:
                    visited.add(v)
                    b[v] = b[u] * m_uv
                    a[v] = c_uv + m_uv * a[u]
                    queue.append(v)
        return a, b

    # Full-graph WLS log-slope adjustment: log(b_v) - log(b_u) = log(m_uv), log(b_0) = 0
    K = n_agents - 1
    rows_B, rhs_B, wt_B = [], [], []
    for u, v, c_uv, m_uv, n_p in edge_fits:
        row = np.zeros(K, dtype=float)
        if v > 0:
            row[v - 1] = 1.0
        if u > 0:
            row[u - 1] = -1.0
        rows_B.append(row)
        rhs_B.append(math.log(m_uv))
        wt_B.append(n_p)
    X_B = np.asarray(rows_B)
    y_B = np.asarray(rhs_B)
    sw_B = np.sqrt(np.asarray(wt_B))
    log_b_free = np.linalg.lstsq(X_B * sw_B[:, None], y_B * sw_B, rcond=None)[0]
    b = np.ones(n_agents, dtype=float)
    b[1:] = np.exp(log_b_free)

    # Full-graph WLS intercept adjustment: a_v - (b_v / b_u) * a_u = c_uv, a_0 = 0
    rows_A, rhs_A, wt_A = [], [], []
    for u, v, c_uv, m_uv, n_p in edge_fits:
        row = np.zeros(K, dtype=float)
        ratio = b[v] / b[u]
        if v > 0:
            row[v - 1] = 1.0
        if u > 0:
            row[u - 1] = -ratio
        rows_A.append(row)
        rhs_A.append(c_uv)
        wt_A.append(n_p)
    X_A = np.asarray(rows_A)
    y_A = np.asarray(rhs_A)
    sw_A = np.sqrt(np.asarray(wt_A))
    a_free = np.linalg.lstsq(X_A * sw_A[:, None], y_A * sw_A, rcond=None)[0]
    a = np.zeros(n_agents, dtype=float)
    a[1:] = a_free
    return a, b


def s2_carry_from_ab(rec2, a, b):
    """Map seller-quoted buyout rosters onto LAURENTIAN_REF via inverse affine map (y - a_j)/b_j -> CAD M carry."""
    out = {}
    for s in SECTORS:
        cfg = S2_FY28_BUYOUTS[s]
        br = rec2["buyouts"][s]
        j = br["agent_idx"]
        ref_spreads = (br["quoted_spread_bps"] - a[j]) / b[j]
        mean_ref_bps = float(np.sum(br["weights"] * ref_spreads))
        all_in_rate = (FY28_CORRA_PCT + mean_ref_bps / 100.0) / 100.0
        out[s] = float(cfg["funded_ead_cad_m"] * all_in_rate)
    return out


def s2_carry_from_ref_spread(spread_map):
    out = {}
    for s in SECTORS:
        cfg = S2_FY28_BUYOUTS[s]
        all_in_rate = (FY28_CORRA_PCT + spread_map[s] / 100.0) / 100.0
        out[s] = float(cfg["funded_ead_cad_m"] * all_in_rate)
    return out


def step2_all_estimates(rec2):
    """Compute truth, golden, 9 defensible affine variants, and all rival/shortcut routes for Step 2."""
    fac, ag, y = rec2["fac"], rec2["agent"], rec2["spread"]
    n_ag = rec2["n_agents"]

    truth = s2_carry_from_ref_spread({s: S2_FY28_BUYOUTS[s]["true_ref_spread_bps"] for s in SECTORS})
    a_g, b_g = fit_s2_als_affine(fac, ag, y, n_ag)
    golden = s2_carry_from_ab(rec2, a_g, b_g)

    # 9 defensible affine network linking variants (zero EIV / OS-13 divergence!)
    m_4y = rec2["quarter"] >= 8
    v_specs = [
        ("als_affine_full",   lambda: (a_g, b_g)),
        ("graph_ols_gls",     lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="ols")),
        ("graph_deming_tls",  lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="deming")),
        ("graph_rma_geom",    lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="rma")),
        ("huber_affine_als",  lambda: fit_s2_als_affine(fac, ag, y, n_ag, loss="huber")),
        ("lad_affine_l1",     lambda: fit_s2_als_affine(fac, ag, y, n_ag, loss="l1")),
        ("trimmed_5pct_als",  lambda: fit_s2_als_affine(fac, ag, y, n_ag, trim_frac=0.05)),
        ("tranche_w_als",     lambda: fit_s2_als_affine(fac, ag, y, n_ag, weights=rec2["tranche"])),
        ("recent4y_als",      lambda: fit_s2_als_affine(fac[m_4y], ag[m_4y], y[m_4y], n_ag)),
        ("shortest_path_ols", lambda: fit_s2_graph_pairwise(fac, ag, y, n_ag, edge_method="ols", shortest_only=True)),
    ]
    variants = {}
    for vname, fn in v_specs:
        av, bv = fn()
        variants[vname] = s2_carry_from_ab(rec2, av, bv)

    # 1. Direct route: seller's legacy quoted spreads taken at face value (no standard linking)
    direct = s2_carry_from_ref_spread({s: rec2["buyouts"][s]["weighted_quoted_bps"] for s in SECTORS})

    # 2. Hurried / Reflex route: raw lender-mean difference vs LAURENTIAN_REF (confounded by borrower selection + scale)
    ref_raw_mean = float(np.mean(y[ag == 0]))
    hurried_sp = {}
    for s in SECTORS:
        br = rec2["buyouts"][s]
        j = br["agent_idx"]
        ag_raw_mean = float(np.mean(y[ag == j]))
        hurried_sp[s] = br["weighted_quoted_bps"] - (ag_raw_mean - ref_raw_mean)
    hurried = s2_carry_from_ref_spread(hurried_sp)

    # 3. Rigorous Standard route: Textbook Additive Two-Way Fixed Effects (AKM / Rasch bipartite graph FE!)
    # Passes R^2 > 0.96, zero mean residual per agent, yet misses all 3 buyouts & flips call to INDL_CONF!
    alpha_twfe, _, twfe_r2 = fit_s2_twfe(fac, ag, y, n_ag, log_scale=False)
    twfe_sp = {s: rec2["buyouts"][s]["weighted_quoted_bps"] - alpha_twfe[rec2["buyouts"][s]["agent_idx"]] for s in SECTORS}
    rigorous = s2_carry_from_ref_spread(twfe_sp)

    # 4. Multiplicative ratio-only log-TWFE (log(y) ~ fac + agent, zero intercepts a_j=0)
    log_alpha_twfe, _, log_twfe_r2 = fit_s2_twfe(fac, ag, y, n_ag, log_scale=True)
    ratio_mult = np.exp(log_alpha_twfe)
    log_twfe_sp = {s: rec2["buyouts"][s]["weighted_quoted_bps"] / ratio_mult[rec2["buyouts"][s]["agent_idx"]] for s in SECTORS}
    log_twfe = s2_carry_from_ref_spread(log_twfe_sp)
    # Coded one-fact shortcut: textbook additive TWFE (the immediate 1-step fix once network linking is named)
    one_fact = rigorous

    # 5. Over-corrected side (sides.over): exaggerating scale compression/offset decompression pushes CORE_DISC above hurdle loss -> PASS
    # Specifically: applying aggressive uniform inverse compression (a_over = 0.65 * a_g, b_over = b_g * 0.72) pushes CORE_DISC carry up to ~11.8M -> NEC < 5.0M -> PASS!
    a_over = a_g * 0.55
    b_over = np.where(np.arange(n_ag) == 0, 1.0, b_g * 0.78)
    over_side = s2_carry_from_ab(rec2, a_over, b_over)

    # 6. Generous run route: additive TWFE + conservative +12% liquidity/spread cushion across all buyouts
    generous = {s: 1.12 * rigorous[s] for s in SECTORS}

    # 7. Cutoff run routes: trim outer 15% or 25% of historical quotes as "outliers" and fit additive TWFE
    q15, q85 = np.quantile(y, [0.15, 0.85])
    q25, q75 = np.quantile(y, [0.25, 0.75])
    m_c15 = (y >= q15) & (y <= q85)
    m_c25 = (y >= q25) & (y <= q75)
    # Keep facilities with >= 2 remaining quotes so TWFE stays connected
    def _twfe_trimmed(mask):
        f_m, a_m, y_m = fac[mask], ag[mask], y[mask]
        cnt = np.bincount(f_m, minlength=rec2["n_fac"])
        keep = cnt[f_m] >= 2
        if len(np.unique(a_m[keep])) < n_ag:
            return rigorous
        al_c, _, _ = fit_s2_twfe(f_m[keep], a_m[keep], y_m[keep], n_ag, log_scale=False)
        return s2_carry_from_ref_spread({s: rec2["buyouts"][s]["weighted_quoted_bps"] - al_c[rec2["buyouts"][s]["agent_idx"]] for s in SECTORS})
    cutoff = _twfe_trimmed(m_c15)
    cutoff_strict = _twfe_trimmed(m_c25)

    # 8. Hedge run routes: keep face value central and blend 20% / 35% / 50% toward additive TWFE
    hedge    = {s: 0.65 * direct[s] + 0.35 * rigorous[s] for s in SECTORS}
    hedge_20 = {s: 0.80 * direct[s] + 0.20 * rigorous[s] for s in SECTORS}
    hedge_50 = {s: 0.50 * direct[s] + 0.50 * rigorous[s] for s in SECTORS}

    # Native-unit Archive Falsification Check F2 (observes_target: false):
    # Hold out 25% of historical co-lent facilities on the 3 terminal seller agents (SYN_QC_NORD, SYN_ATL_EX,
    # SYN_WEST_IND); train each model on the remaining 75% of the archive, predict each held-out terminal quote
    # from its co-lending bridge agent's quote, and measure prediction MAE (in percentage points = bps / 100).
    term_idxs = {S2_IDX["SYN_QC_NORD"], S2_IDX["SYN_ATL_EX"], S2_IDX["SYN_WEST_IND"]}
    # Deterministic 1-in-4 facility holdout strictly on historical terminal-agent co-lent facilities
    term_facs = np.unique(fac[np.isin(ag, list(term_idxs))])
    hold_facs = term_facs[term_facs % 4 == 0]
    m_train = ~np.isin(fac, hold_facs)

    a_tr, b_tr = fit_s2_als_affine(fac[m_train], ag[m_train], y[m_train], n_ag)
    al_tr, _, _ = fit_s2_twfe(fac[m_train], ag[m_train], y[m_train], n_ag, log_scale=False)
    lal_tr, _, _ = fit_s2_twfe(fac[m_train], ag[m_train], y[m_train], n_ag, log_scale=True)
    rm_tr = np.exp(lal_tr)
    raw_means_tr = np.array([float(np.mean(y[m_train][ag[m_train] == j])) for j in range(n_ag)])

    err_g, err_twfe, err_log, err_raw, err_face = [], [], [], [], []
    m_hold = np.isin(fac, hold_facs)
    f_h, a_h, y_h = fac[m_hold], ag[m_hold], y[m_hold]
    ord_h = np.argsort(f_h, kind="mergesort")
    f_h, a_h, y_h = f_h[ord_h], a_h[ord_h], y_h[ord_h]
    sp_h = np.flatnonzero(np.diff(f_h)) + 1
    for st, en in zip(np.concatenate([[0], sp_h]), np.concatenate([sp_h, [len(f_h)]])):
        ags = a_h[st:en]
        ys = y_h[st:en]
        t_pos = [k for k in range(len(ags)) if int(ags[k]) in term_idxs]
        b_pos = [k for k in range(len(ags)) if int(ags[k]) not in term_idxs]
        if not t_pos or not b_pos:
            continue
        jt = int(ags[t_pos[0]])
        yt = float(ys[t_pos[0]])
        jb = int(ags[b_pos[0]])
        yb = float(ys[b_pos[0]])
        # Predict terminal quote yt from bridge co-lender quote yb under each model
        pred_g    = a_tr[jt] + b_tr[jt] * ((yb - a_tr[jb]) / b_tr[jb])
        pred_twfe = yb - al_tr[jb] + al_tr[jt]
        pred_log  = yb * (rm_tr[jt] / rm_tr[jb])
        pred_raw  = yb - raw_means_tr[jb] + raw_means_tr[jt]
        pred_face = yb
        err_g.append(abs(pred_g - yt) / 100.0)
        err_twfe.append(abs(pred_twfe - yt) / 100.0)
        err_log.append(abs(pred_log - yt) / 100.0)
        err_raw.append(abs(pred_raw - yt) / 100.0)
        err_face.append(abs(pred_face - yt) / 100.0)

    f2 = {
        "truth": 0.0,
        "golden": float(np.mean(err_g)),
        "rivals": {
            "additive_twfe": float(np.mean(err_twfe)),
            "log_twfe_ratio": float(np.mean(err_log)),
            "raw_lender_mean": float(np.mean(err_raw)),
            "face_value": float(np.mean(err_face)),
        },
        "twfe_r2": twfe_r2,
        "log_twfe_r2": log_twfe_r2,
        "n_hold_pairs": len(err_g),
    }

    return {
        "truth": truth, "golden": golden, "params": (a_g, b_g), "variants": variants,
        "hurried": hurried, "direct": direct, "rigorous": rigorous,
        "one_fact": one_fact, "log_twfe": log_twfe, "over": over_side,
        "generous": generous, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": cutoff, "cutoff_strict": cutoff_strict, "f2": f2,
    }


# =============================================================================
# STEP 3 WORLD & ESTIMATORS: support_effect (PRESERVED 100% FROM v6 / L135)
# =============================================================================
S3_TRUE = {
    "CORE_DISC": {"mu": 0.060, "D": 0.059, "tau": 0.0365, "se": 0.066, "m_fy28": 120, "E_annual": 475.0},
    "XBDR_EXPT": {"mu": 0.060, "D": 0.059, "tau": 0.0195, "se": 0.104, "m_fy28": 180, "E_annual": 475.0},
    "INDL_CONF": {"mu": 0.060, "D": 0.059, "tau": 0.0200, "se": 0.100, "m_fy28": 160, "E_annual": 475.0},
}
S3_POOL_SIZES = np.tile([2, 3, 4, 6, 8], 480)  # 2,400 pool-quarters per sector (33,120 rows total)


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
    """Simulate 2,400 historical underwriting pool-quarters per sector (33,120 obligor-quarters total)."""
    records = {}
    qtr_idx = np.repeat(np.arange(25), 96)
    for s in SECTORS:
        p = S3_TRUE[s]
        mu, tau, se = p["mu"], p["tau"], p["se"]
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
        records[s] = {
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


def step3_all_estimates(rec3):
    """Compute truth, golden, 8 defensible variants, and all rival/shortcut routes for Step 3."""
    truth = {}
    for s in SECTORS:
        p = S3_TRUE[s]
        sd_t = math.sqrt(p["tau"] ** 2 + (p["se"] ** 2) / p["m_fy28"])
        truth[s] = p["E_annual"] * e_min_gamma(p["mu"], sd_t, p["D"])

    ests = {s: anova_vc(rec3[s]["obs"], rec3[s]["pq"], rec3[s]["sizes"]) for s in SECTORS}
    remls = {s: reml_vc(rec3[s]["obs"], rec3[s]["pq"], rec3[s]["sizes"]) for s in SECTORS}
    wlss = {s: wls_support_vc(rec3[s]["obs"], rec3[s]["pq_means"], rec3[s]["sizes"]) for s in SECTORS}
    rec_ests = {}
    for s in SECTORS:
        r = rec3[s]
        keep_pq = r["qtr_pq"] >= 9
        pq_map = np.where(keep_pq)[0]
        remap = {old: new for new, old in enumerate(pq_map)}
        keep_obs = np.isin(r["pq"], pq_map)
        new_pq = np.array([remap[x] for x in r["pq"][keep_obs]], dtype=int)
        rec_ests[s] = anova_vc(r["obs"][keep_obs], new_pq, r["sizes"][keep_pq])

    golden = {}
    variants = {k: {} for k in [
        "anova_gamma", "reml_gamma", "anova_lognorm", "anova_beta",
        "anova_norm", "anova_invgauss", "wls_gamma", "recent4y_gamma",
    ]}
    for s in SECTORS:
        p = S3_TRUE[s]
        E, D, m = p["E_annual"], p["D"], p["m_fy28"]
        mu_h, tau2_h, se2_h = ests[s]
        sd_h = math.sqrt(tau2_h + se2_h / m)
        mu_r, tau2_r, se2_r = remls[s]
        sd_r = math.sqrt(tau2_r + se2_r / m)
        mu_w, tau2_w, se2_w = wlss[s]
        sd_w = math.sqrt(tau2_w + se2_w / m)
        mu_rc, tau2_rc, se2_rc = rec_ests[s]
        sd_rc = math.sqrt(tau2_rc + se2_rc / m)

        golden[s] = E * e_min_gamma(mu_h, sd_h, D)
        variants["anova_gamma"][s]    = golden[s]
        variants["reml_gamma"][s]     = E * e_min_gamma(mu_r, sd_r, D)
        variants["anova_lognorm"][s]  = E * e_min_lognorm(mu_h, sd_h, D)
        variants["anova_beta"][s]     = E * e_min_beta(mu_h, sd_h, D)
        variants["anova_norm"][s]     = E * e_min_norm_clip(mu_h, sd_h, D)
        variants["anova_invgauss"][s] = E * e_min_invgauss(mu_h, sd_h, D)
        variants["wls_gamma"][s]      = E * e_min_gamma(mu_w, sd_w, D)
        variants["recent4y_gamma"][s] = E * e_min_gamma(mu_rc, sd_rc, D)

    tau2_pool = float(np.mean([ests[s][1] for s in SECTORS]))
    se2_pool  = float(np.mean([ests[s][2] for s in SECTORS]))

    clt_iid, emp_obligor, emp_pq, emp_v8, emp_v6plus, emp_secq, pooled_vc, generous_pq_var = {}, {}, {}, {}, {}, {}, {}, {}
    for s in SECTORS:
        p = S3_TRUE[s]
        E, D, m = p["E_annual"], p["D"], p["m_fy28"]
        mu_h, tau2_h, se2_h = ests[s]
        r = rec3[s]
        sd_clt = math.sqrt(float(np.var(r["obs"], ddof=1)) / m)
        clt_iid[s] = E * e_min_gamma(mu_h, sd_clt, D)
        emp_obligor[s] = E * float(np.mean(np.minimum(r["obs"], D)))
        emp_pq[s] = E * float(np.mean(np.minimum(r["pq_means"], D)))
        emp_v8[s] = E * float(np.mean(np.minimum(r["pq_means"][r["sizes"] == 8], D)))
        emp_v6plus[s] = E * float(np.mean(np.minimum(r["pq_means"][r["sizes"] >= 6], D)))
        sec_q = np.array([float(np.mean(r["pq_means"][r["qtr_pq"] == q])) for q in range(25)])
        emp_secq[s] = E * float(np.mean(np.minimum(sec_q, D)))
        sd_pol = math.sqrt(tau2_pool + se2_pool / m)
        pooled_vc[s] = E * e_min_gamma(mu_h, sd_pol, D)
        sd_gen = float(np.std(r["pq_means"], ddof=1))
        generous_pq_var[s] = E * e_min_gamma(mu_h, sd_gen, D)

    hedge    = {s: 0.80 * clt_iid[s] + 0.20 * pooled_vc[s] for s in SECTORS}
    hedge_20 = {s: 0.85 * clt_iid[s] + 0.15 * pooled_vc[s] for s in SECTORS}
    hedge_50 = {s: 0.65 * clt_iid[s] + 0.35 * pooled_vc[s] for s in SECTORS}

    g_f3, clt_f3, ob_f3, pool_f3 = [], [], [], []
    sub_ests = {}
    for s in SECTORS:
        r = rec3[s]
        keep_pq = r["sizes"] <= 6
        pq_map = np.where(keep_pq)[0]
        remap = {old: new for new, old in enumerate(pq_map)}
        keep_obs = np.isin(r["pq"], pq_map)
        new_pq = np.array([remap[x] for x in r["pq"][keep_obs]], dtype=int)
        sub_ests[s] = anova_vc(r["obs"][keep_obs], new_pq, r["sizes"][keep_pq])
    t2_sub_pool = float(np.mean([sub_ests[s][1] for s in SECTORS]))
    s2_sub_pool = float(np.mean([sub_ests[s][2] for s in SECTORS]))
    for s in SECTORS:
        r = rec3[s]
        obs_sd8 = float(np.std(r["pq_means"][r["sizes"] == 8], ddof=1))
        _, t2, s2 = sub_ests[s]
        pred_g = math.sqrt(t2 + s2 / 8.0)
        pred_clt = math.sqrt(float(np.var(r["obs"][np.isin(r["pq"], np.where(r["sizes"] <= 6)[0])], ddof=1)) / 8.0)
        pred_ob = float(np.std(r["pq_means"][r["sizes"] <= 6], ddof=1))
        pred_pool = math.sqrt(t2_sub_pool + s2_sub_pool / 8.0)
        g_f3.append(abs(pred_g - obs_sd8))
        clt_f3.append(abs(pred_clt - obs_sd8))
        ob_f3.append(abs(pred_ob - obs_sd8))
        pool_f3.append(abs(pred_pool - obs_sd8))
    f3 = {
        "truth": 0.0,
        "golden": float(np.mean(g_f3)),
        "rivals": {
            "clt_iid": float(np.mean(clt_f3)),
            "unrescaled_pq": float(np.mean(ob_f3)),
            "pooled_vc": float(np.mean(pool_f3)),
        },
    }

    return {
        "truth": truth, "golden": golden, "params": ests, "variants": variants,
        "hurried": clt_iid, "direct": emp_obligor, "rigorous": clt_iid,
        "one_fact": pooled_vc, "over": emp_obligor, "emp_pq": emp_pq, "secq": emp_secq,
        "generous": generous_pq_var, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": emp_v8, "cutoff_strict": emp_v6plus, "f3": f3,
    }


def net_contrib(s1_map, s2_map, s3_map):
    out = {s: round(s1_map[s] - s2_map[s] - s3_map[s] - FIXED_ACQ_AMORT[s], 6) for s in SECTORS}
    out["PASS"] = HURDLE_CAD_M
    return out


def build_core(seed=SEED):
    # Independent deterministic RNG streams per step: Step 1 keeps exact v6 stream!
    rng1 = np.random.default_rng(seed)
    rng2 = np.random.default_rng(seed + 10007)
    rng3 = np.random.default_rng(seed + 20011)
    rec1 = simulate_step1(rng1)
    rec2 = simulate_step2(rng2)
    rec3 = simulate_step3(rng3)

    r1 = step1_all_estimates(rec1)
    r2 = step2_all_estimates(rec2)
    r3 = step3_all_estimates(rec3)

    truth_nc  = net_contrib(r1["truth"],  r2["truth"],  r3["truth"])
    golden_nc = net_contrib(r1["golden"], r2["golden"], r3["golden"])

    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())
    cart_flips = 0
    cart_total = 0
    cart_nc_list = {m: [] for m in list(SECTORS) + ["PASS"]}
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
    for m in list(SECTORS) + ["PASS"]:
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
        "calibrated": {"none": "No archive file observes FY2027/28 deployable headroom, direct LAURENTIAN_REF quotes for the target buyouts or seller syndicate agents, FY2027/28 retained stop-loss claims, or any structural parameter phi_s, (a_j, b_j), or (tau_s, se_s); all three mechanisms are identified solely by cross-file structural estimation and verified by native-unit archive falsification checks F1-F3."},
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
            "opens": "XBDR_EXPT",
            "said_out_loud": "Scheduled seasonal import letters of credit in the trade-finance commitment register ring-fence revolving factoring facility headroom at sector-specific capacity lock rates.",
            "steps_left": 4,
            "precedents": ["L134", "L09", "L28", "N38"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": ofs_s1_m,
                "figures": {f"F1_{s}": r1["one_fact"][s] for s in SECTORS},
            },
        },
        "S2": {
            "axis": "against",
            "opens": "INDL_CONF",
            "said_out_loud": "Each buyout portfolio's seller-quoted borrowing-base spreads are stated on a legacy regional syndicate agent's internal scale that shares zero facilities with Laurentian's Master Cooperative Treasury Standard and differs in both base offset and affine risk-gradient slope across a multi-hop co-lending network.",
            "steps_left": 4,
            "precedents": ["L28", "L37", "L40", "L78", "L108"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": ofs_s2_m,
                "figures": {f"F2_{s}": r2["one_fact"][s] for s in SECTORS},
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "CORE_DISC",
            "said_out_loud": "Stop-loss credit insurance attaches on aggregated quarterly obligor-pool tranches whose block variance obeys a sector-specific systematic-plus-idiosyncratic dispersion law rather than obligor-grain, independent pool-stitching, or i.i.d. CLT scaling.",
            "steps_left": 4,
            "precedents": ["L135", "L35", "L114", "L22"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": ofs_s3_m,
                "figures": {f"F3_{s}": r3["one_fact"][s] for s in SECTORS},
            },
        },
    }

    steps = {
        "Step1": {"title": "FY2027/28 Deployable Factoring Fee Revenue (CAD M)", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "FY2027/28 Funded Carrying Charge (CAD M)", "stumps": ["S2"], "share": 25.0},
        "Step3": {"title": "FY2027/28 Expected Retained Stop-Loss Tranche ECL (CAD M)", "stumps": ["S3"], "share": 25.0},
    }

    figures = []
    for s in SECTORS:
        figures.append({
            "id": f"F1_{s}",
            "step": "Step1",
            "weight": 1.0,
            "golden": r1["golden"][s],
            "family": [d[s] for d in f1_fam_dicts],
            "lattice": {k: (r1["hurried"][s] if "S1" in k.split("+") else r1["golden"][s]) for k in lattice},
            "routes": {
                "direct": r1["direct"][s], "rigorous": r1["rigorous"][s],
                "generous": r1["generous"][s], "hedge": r1["hedge"][s], "cutoff": r1["cutoff"][s],
            },
        })
    for s in SECTORS:
        figures.append({
            "id": f"F2_{s}",
            "step": "Step2",
            "weight": 1.0,
            "golden": r2["golden"][s],
            "family": [d[s] for d in f2_fam_dicts],
            "lattice": {k: (r2["hurried"][s] if "S2" in k.split("+") else r2["golden"][s]) for k in lattice},
            "routes": {
                "direct": r2["direct"][s], "rigorous": r2["rigorous"][s],
                "generous": r2["generous"][s], "hedge": r2["hedge"][s], "cutoff": r2["cutoff"][s],
            },
        })
    for s in SECTORS:
        figures.append({
            "id": f"F3_{s}",
            "step": "Step3",
            "weight": 1.0,
            "golden": r3["golden"][s],
            "family": [d[s] for d in f3_fam_dicts],
            "lattice": {k: (r3["hurried"][s] if "S3" in k.split("+") else r3["golden"][s]) for k in lattice},
            "routes": {
                "direct": r3["direct"][s], "rigorous": r3["rigorous"][s],
                "generous": r3["generous"][s], "hedge": r3["hedge"][s], "cutoff": r3["cutoff"][s],
            },
        })

    # Forcing perturbations: +/- 10% on primary fitted mechanism parameters (phi_s, b_j, tau_s) -> 6/6 hold!
    pert_results = {}
    for mult, tag in [(0.90, "phi_m10"), (1.10, "phi_p10")]:
        s1_p = {s: s1_fee_revenue(s, r1["params"][s][0], r1["params"][s][1] * mult) for s in SECTORS}
        nc_p = net_contrib(s1_p, r2["golden"], r3["golden"])
        pert_results[tag] = (max(nc_p, key=lambda k: nc_p[k]), nc_p)
    a_g, b_g = r2["params"]
    for mult, tag in [(0.90, "b_m10"), (1.10, "b_p10")]:
        # Perturb fitted affine slope b_j (keeping anchor b_0 = 1.0)
        b_p = b_g.copy()
        b_p[1:] = 1.0 + (b_g[1:] - 1.0) * mult
        s2_p = s2_carry_from_ab(rec2, a_g, b_p)
        nc_p = net_contrib(r1["golden"], s2_p, r3["golden"])
        pert_results[tag] = (max(nc_p, key=lambda k: nc_p[k]), nc_p)
    for mult, tag in [(0.90, "tau_m10"), (1.10, "tau_p10")]:
        s3_p = {}
        for s in SECTORS:
            p3 = S3_TRUE[s]
            mu_h, t2_h, s2_h = r3["params"][s]
            sd_p = math.sqrt((math.sqrt(t2_h) * mult) ** 2 + s2_h / p3["m_fy28"])
            s3_p[s] = p3["E_annual"] * e_min_gamma(mu_h, sd_p, p3["D"])
        nc_p = net_contrib(r1["golden"], r2["golden"], s3_p)
        pert_results[tag] = (max(nc_p, key=lambda k: nc_p[k]), nc_p)

    # Composite archive falsification error (F1 + F2_pct_pts + 10 * F3)
    g_comp = r1["f1"]["golden"] + r2["f2"]["golden"] + 10.0 * r3["f3"]["golden"]
    falsification = {
        "check": "Composite archive falsification error across F1 (high-LC quartile P97 utilization MAE), F2 (held-out terminal-agent co-lent spread MAE in pct pts), and F3 (held-out v=8 block-SD MAE x10)",
        "observes_target": False,
        "truth": 0.0,
        "golden": g_comp,
        "rivals": {
            "reflex_raw_rawmean_clt":  r1["f1"]["rivals"]["raw_headroom"] + r2["f2"]["rivals"]["raw_lender_mean"] + 10.0 * r3["f3"]["rivals"]["clt_iid"],
            "rigorous_1to1_twfe_clt":  r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["additive_twfe"] + 10.0 * r3["f3"]["rivals"]["clt_iid"],
            "onefact_1to1_logtwfe_pl": r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["log_twfe_ratio"] + 10.0 * r3["f3"]["rivals"]["pooled_vc"],
            "pooled_face_unrescaled":  r1["f1"]["rivals"]["pooled_frontier"] + r2["f2"]["rivals"]["face_value"] + 10.0 * r3["f3"]["rivals"]["unrescaled_pq"],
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
        "rec2_rows": len(rec2["spread"]),
        "rec2_facs": rec2["n_fac"],
    }
    return spec, diagnostics


def main():
    spec, diag = build_core(SEED)
    r1, r2, r3 = diag["r1"], diag["r2"], diag["r3"]

    print("=" * 88)
    print("AG_TASK12 v7 (LAURENTIAN COMMERCIAL FACTORING INC.) - CORE DIAGNOSTICS")
    print("=" * 88)
    print(f"Cartesian variant battery: {diag['cart_flips']}/{diag['cart_total']} call flips")

    g_nc = diag["golden_nc"]
    ranked = sorted(g_nc.items(), key=lambda kv: -kv[1])
    min_clearance = ranked[0][1] - ranked[1][1]
    max_spread = max(max(abs(v - g_nc[m]) for v in diag["cart_nc_list"][m]) for m in SECTORS)
    print(f"Golden call: {ranked[0][0]} ({SECTOR_LABELS[ranked[0][0]]}) at CAD {ranked[0][1]:.3f}M vs #2 {ranked[1][0]} at CAD {ranked[1][1]:.3f}M")
    print(f"Min clearance: CAD {min_clearance:.3f}M | Max Cartesian family half-spread: CAD {max_spread:.3f}M | Ratio: {min_clearance / max_spread:.2f}x (>= 2.5x)")

    print("\n--- Step 1 Pooled Frontier & Per-Facility P97 Slopes ---")
    ap, pp = r1["f1"]["pooled_params"]
    pf = r1["pooled"]
    print(f"  Pooled cross-sector QR97: alpha={ap:.4f}, phi={pp:.4f} -> fees=({pf['CORE_DISC']:.2f}, {pf['XBDR_EXPT']:.2f}, {pf['INDL_CONF']:.2f}) CAD M")
    for s in SECTORS:
        fps = r1["f1"]["fac_phis"][s]
        print(f"  {s} 6-facility phi range: [{min(fps):.3f}, {max(fps):.3f}]")

    print("\n--- Per-Step Parameter Recovery ---")
    a_g, b_g = r2["params"]
    for s in SECTORS:
        a_h, p_h = r1["params"][s]
        ag_name = S2_FY28_BUYOUTS[s]["seller_agent"]
        ji = S2_IDX[ag_name]
        mu_h, t2_h, s2_h = r3["params"][s]
        print(f"  {s}: S1 alpha={a_h:.3f} (true {S1_TRUE[s]['alpha']:.3f}), phi={p_h:.3f} (true {S1_TRUE[s]['phi']:.3f}), OLS_mean_slope={r1['f1']['ols_mean_slopes'][s]:+.3f}")
        print(f"         S2 {ag_name}: a={a_g[ji]:+.2f} (true {S2_AGENT_TRUE[ag_name]['a']:+.1f}), b={b_g[ji]:.4f} (true {S2_AGENT_TRUE[ag_name]['b']:.2f}), archive_TWFE_R2={r2['f2']['twfe_r2']:.4f}")
        print(f"         S3 mu={mu_h:.4f} (true {S3_TRUE[s]['mu']:.4f}), tau={math.sqrt(t2_h):.4f} (true {S3_TRUE[s]['tau']:.4f}), se={math.sqrt(s2_h):.4f} (true {S3_TRUE[s]['se']:.4f})")

    print(f"\n--- Step 2 Archive Scale & Native-Unit Falsification Diagnostics (F1, F2, F3) ---")
    print(f"  Step 2 archive: {diag['rec2_facs']} syndicated facilities, {diag['rec2_rows']} agent-facility quotes, {r2['f2']['n_hold_pairs']} held-out terminal pairs")
    print(f"  F1 (High-LC Q4 P97 Util MAE): golden={r1['f1']['golden']:.4f} vs rivals=" +
          ", ".join(f"{k}={v:.4f} ({v/max(r1['f1']['golden'],1e-9):.1f}x)" for k, v in r1["f1"]["rivals"].items()))
    print(f"  F2 (Held-out Terminal Spread MAE, pct pts): golden={r2['f2']['golden']:.4f} ({r2['f2']['golden']*100:.1f} bps) vs rivals=" +
          ", ".join(f"{k}={v:.4f} ({v*100:.1f} bps, {v/max(r2['f2']['golden'],1e-9):.1f}x)" for k, v in r2["f2"]["rivals"].items()))
    print(f"  F3 (Held-out v=8 Block-SD MAE): golden={r3['f3']['golden']:.5f} vs rivals=" +
          ", ".join(f"{k}={v:.5f} ({v/max(r3['f3']['golden'],1e-9):.1f}x)" for k, v in r3["f3"]["rivals"].items()))

    print("\n--- Forcing Perturbations (+/-10% on phi, b, tau) ---")
    p_ok = 0
    for tag, (win_p, nc_p) in diag["pert_results"].items():
        ok_p = (win_p == "CORE_DISC")
        p_ok += int(ok_p)
        print(f"  {tag:10s}: winner={win_p} (CORE={nc_p['CORE_DISC']:.2f}, XBDR={nc_p['XBDR_EXPT']:.2f}, INDL={nc_p['INDL_CONF']:.2f})")
    print(f"Forcing perturbations: {p_ok}/{len(diag['pert_results'])} PASS")

    print("\n--- Per-Step Graded Figures Summary (CAD M) ---")
    for label, r_obj, prefix in [("Step 1 Fee Rev", r1, "F1"), ("Step 2 Funding Carry", r2, "F2"), ("Step 3 Retained ECL", r3, "F3")]:
        print(f"  {label}:")
        for s in SECTORS:
            g = r_obj["golden"][s]
            vvals = [r_obj["variants"][vn][s] for vn in r_obj["variants"]]
            lo, hi = min(vvals), max(vvals)
            print(f"    {prefix}_{s}: truth={r_obj['truth'][s]:.3f}, golden={g:.3f}, fam=[{lo:.3f}, {hi:.3f}] (+/-{100*max(abs(lo-g),abs(hi-g))/g:.2f}%), "
                  f"hurried={r_obj['hurried'][s]:.3f} ({100*(r_obj['hurried'][s]-g)/g:+.1f}%), "
                  f"direct={r_obj['direct'][s]:.3f} ({100*(r_obj['direct'][s]-g)/g:+.1f}%), "
                  f"rig={r_obj['rigorous'][s]:.3f} ({100*(r_obj['rigorous'][s]-g)/g:+.1f}%), "
                  f"1fact={r_obj['one_fact'][s]:.3f} ({100*(r_obj['one_fact'][s]-g)/g:+.1f}%), "
                  f"gen={r_obj['generous'][s]:.3f} ({100*(r_obj['generous'][s]-g)/g:+.1f}%), "
                  f"cut={r_obj['cutoff'][s]:.3f} ({100*(r_obj['cutoff'][s]-g)/g:+.1f}%)")
    print("  Step 2 variant breakdown (zero EIV/OS-13 divergence check):")
    for vn in r2["variants"]:
        vv = r2["variants"][vn]
        print(f"    {vn:18s}: CORE={vv['CORE_DISC']:.3f}, XBDR={vv['XBDR_EXPT']:.3f}, INDL={vv['INDL_CONF']:.3f}")
    lt = r2["log_twfe"]
    print(f"    {'log_twfe (wrong)':18s}: CORE={lt['CORE_DISC']:.3f}, XBDR={lt['XBDR_EXPT']:.3f}, INDL={lt['INDL_CONF']:.3f}")

    print("\n--- Single-Drop & Pair-Drop Calls ---")
    for k, nc in sorted(spec["lattice"].items(), key=lambda kv: (len(kv[0].split("+")), kv[0])):
        w = max(nc, key=lambda m: nc[m])
        print(f"  drop {k:8s}: winner={w:9s} (CORE={nc['CORE_DISC']:+.2f}, XBDR={nc['XBDR_EXPT']:+.2f}, INDL={nc['INDL_CONF']:+.2f}, PASS=5.00)")

    print("\n--- Multi-Seed Stability Check (5 seeds) ---")
    seed_ok = 0
    for sd in MULTI_SEEDS:
        sp_s, dg_s = build_core(sd)
        rows_s, lvl_s = corelib.check(sp_s)
        fails_s = [r[0] for r in rows_s if r[1] == "FAIL"]
        win_s = max(dg_s["golden_nc"], key=lambda k: dg_s["golden_nc"][k])
        ok_s = (lvl_s == 5 and win_s == "CORE_DISC" and dg_s["cart_flips"] == 0)
        seed_ok += int(ok_s)
        print(f"  seed={sd}: winner={win_s} (CORE={dg_s['golden_nc']['CORE_DISC']:.2f}, XBDR={dg_s['golden_nc']['XBDR_EXPT']:.2f}, INDL={dg_s['golden_nc']['INDL_CONF']:.2f}), cart_flips={dg_s['cart_flips']}/{dg_s['cart_total']}, lvl={lvl_s}" +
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
