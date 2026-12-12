#!/usr/bin/env python3
"""Architecture v6 core proof for ag_task12 (Laurentian Commercial Factoring Inc., Canada, CAD).

Proves three strictly independent all-hard OPEN analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF)
for selecting Laurentian's FY2027/28 commercial trade-receivables portfolio buyout option
(Core Invoice Discounting, Cross-Border Export Factoring, Industrial Supply-Chain Confirming, or Pass)
against Laurentian's CAD 5.00M minimum net risk-adjusted economic contribution hurdle:

  Step 1 (capacity_held_for_planned_use): FY2027/28 deployable factoring fee revenue (CAD M),
         recovering sector-specific revolving-facility LC capacity lock factors phi_s from
         upper-envelope utilization compression against concurrent scheduled import LCs.
  Step 2 (lot_size_cycle_stock): FY2027/28 funded working-capital and IFRS 9 EAD carrying charge
         (CAD M), decomposing standing receivables stock into discrete shipment lot-size cycle
         stock (c0_s * active_lanes * mean_lot_size) plus throughput clearing float (c1_s * V).
  Step 3 (support_effect): FY2027/28 expected retained first-loss tranche ECL E[min(L_block, D)]
         (CAD M), rescaling historical obligor-pool loss variance to contractual FY2027/28
         quarterly tranche block support m_s via Krige's dispersion-volume decomposition
         Var(bar_L(v)) = tau_s^2 + sigma_e_s^2 / v before nonlinear stop-loss integration.

Ends on sys.exit(corelib.run(spec)). Zero closed strategies; zero cross-step leakage.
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
# STEP 1 WORLD & ESTIMATORS: capacity_held_for_planned_use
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
    """Binned upper-percentile OLS across lc_ratio quantile bins (evaluated at frontier-point mean x to prevent bin-width bias)."""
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
    # 1-to-1 banking accounting subtraction (rigorous standard & one_fact_shortcut: phi=1.00 across all sectors)
    one_to_one = {s: s1_fee_revenue(s, 0.965, 1.00) for s in SECTORS}
    # Pooled frontier across all 3 sectors
    all_x = np.concatenate([rec1[s]["lc_ratio"] for s in SECTORS])
    all_y = np.concatenate([rec1[s]["u_obs"] for s in SECTORS])
    a_pool, phi_pool = fit_quantile_line(all_x, all_y, tau=0.97)
    pooled_frontier = {s: s1_fee_revenue(s, a_pool, phi_pool) for s in SECTORS}
    # Over-corrected side: aggressive uniform reserve buffer phi = 1.95 across all sectors
    over_side = {s: s1_fee_revenue(s, 0.965, 1.95) for s in SECTORS}
    # Generous run route: conservative uniform 1-to-1 LC subtraction + 10% buffer (phi = 1.10 everywhere)
    generous = {s: s1_fee_revenue(s, 0.960, 1.10) for s in SECTORS}
    # Cutoff run routes: drop high-LC days (> Q75 or > Q85) and apply empirical cap of remainder
    cutoff_q75, cutoff_q85 = {}, {}
    for s in SECTORS:
        r = rec1[s]
        q75 = np.quantile(r["lc_ratio"], 0.75)
        q85 = np.quantile(r["lc_ratio"], 0.85)
        cap75 = float(np.quantile(r["u_obs"][r["lc_ratio"] <= q75], 0.97))
        cap85 = float(np.quantile(r["u_obs"][r["lc_ratio"] <= q85], 0.97))
        cutoff_q75[s] = s1_fee_revenue(s, cap75, 0.0)
        cutoff_q85[s] = s1_fee_revenue(s, cap85, 0.0)
    # Hedge run routes: blend raw headroom with 1-to-1 accounting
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
    }

    return {
        "truth": truth, "golden": golden, "params": g_params, "variants": variants,
        "hurried": raw_headroom, "direct": raw_headroom, "rigorous": one_to_one,
        "one_fact": one_to_one, "pooled": pooled_frontier, "ols_mean": ols_mean_route,
        "over": over_side, "generous": generous, "hedge": hedge, "hedge_20": hedge_20,
        "hedge_50": hedge_50, "cutoff": cutoff_q75, "cutoff_strict": cutoff_q85, "f1": f1,
    }


# =============================================================================
# STEP 2 WORLD & ESTIMATORS: lot_size_cycle_stock
# =============================================================================
S2_TRUE = {
    "CORE_DISC": {"c0": 1.85, "c1":  9.0, "carry_rate": 0.072, "hist_lot_mean": 0.145, "hist_lanes_mean": 340.0, "hist_v_mean": 4.20},
    "XBDR_EXPT": {"c0": 1.35, "c1": 23.0, "carry_rate": 0.078, "hist_lot_mean": 0.210, "hist_lanes_mean": 210.0, "hist_v_mean": 4.50},
    "INDL_CONF": {"c0": 2.40, "c1": 12.5, "carry_rate": 0.075, "hist_lot_mean": 0.240, "hist_lanes_mean": 230.0, "hist_v_mean": 4.60},
}

S2_FY28_PLAN = {
    "CORE_DISC": {"lanes": 375.0, "lot_size": 0.070, "daily_v": 5.38},
    "XBDR_EXPT": {"lanes": 226.0, "lot_size": 0.362, "daily_v": 5.04},
    "INDL_CONF": {"lanes": 244.0, "lot_size": 0.665, "daily_v": 5.06},
}


def simulate_step2(rng):
    """Simulate 24 historical programs x 72 months with discrete shipment lot billings."""
    n_prog = 8
    n_months = 72
    m_idx = np.arange(n_months)
    records = {}
    for s in SECTORS:
        p = S2_TRUE[s]
        prog_ids, months, lanes_all, lot_all, v_all, ead_all, dso_all, shifted_flag = [], [], [], [], [], [], [], []
        prog_lot_mults = np.array([0.58, 0.72, 0.85, 0.96, 1.04, 1.18, 1.32, 1.48])
        for pr in range(n_prog):
            season = 1.0 + 0.12 * np.sin(2.0 * np.pi * m_idx / 12.0 - 0.4)
            trend = 1.0 + 0.10 * (m_idx / 71.0)
            base_lanes = p["hist_lanes_mean"] * rng.uniform(0.75, 1.25)
            lanes = np.round(base_lanes * season * trend * rng.normal(1.0, 0.04, n_months)).astype(float)
            lot_base = p["hist_lot_mean"] * prog_lot_mults[pr]
            lot_shift = np.ones(n_months)
            is_shifted = np.zeros(n_months, dtype=int)
            if pr == 6:
                lot_shift[m_idx >= 36] = 1.65
                is_shifted[m_idx >= 36] = 1
            elif pr == 7:
                lot_shift[m_idx >= 36] = 0.55
                is_shifted[m_idx >= 36] = 1
            lot_sz = lot_base * lot_shift * rng.normal(1.0, 0.032, n_months)
            base_freq = (p["hist_v_mean"] * 21.0 / (p["hist_lanes_mean"] * p["hist_lot_mean"])) / prog_lot_mults[pr]
            freq_m = base_freq / lot_shift * rng.uniform(0.88, 1.12) * rng.normal(1.0, 0.038, n_months)
            monthly_vol = lanes * lot_sz * freq_m
            daily_v = monthly_vol / 21.0

            cycle_exp = lanes * lot_sz
            ead_mean = p["c0"] * cycle_exp + p["c1"] * daily_v
            ead_obs = ead_mean * rng.normal(1.0, 0.026, n_months)
            contractual_dso = np.full(n_months, round(p["c1"] + 28.0, 1)) + rng.normal(0.0, 1.2, n_months)

            prog_ids.append(np.full(n_months, pr, dtype=int))
            months.append(m_idx)
            lanes_all.append(lanes)
            lot_all.append(lot_sz)
            v_all.append(daily_v)
            ead_all.append(ead_obs)
            dso_all.append(contractual_dso)
            shifted_flag.append(is_shifted)
        records[s] = {
            "prog": np.concatenate(prog_ids),
            "month": np.concatenate(months),
            "lanes": np.concatenate(lanes_all),
            "lot_size": np.concatenate(lot_all),
            "cycle_exp": np.concatenate(lanes_all) * np.concatenate(lot_all),
            "daily_v": np.concatenate(v_all),
            "ead": np.concatenate(ead_all),
            "dso": np.concatenate(dso_all),
            "shifted": np.concatenate(shifted_flag),
        }
    return records


def s2_carry_cost(sector, c0, c1, intercept=0.0):
    """Project FY2027/28 funded working-capital & IFRS 9 EAD carrying charge (CAD M)."""
    pl = S2_FY28_PLAN[sector]
    ead_fy28 = intercept + c0 * (pl["lanes"] * pl["lot_size"]) + c1 * pl["daily_v"]
    return float(S2_TRUE[sector]["carry_rate"] * ead_fy28)


def fit_s2_ols(r, with_intercept=False, w=None, huber=False, ridge=0.0, mask=None):
    if mask is None:
        mask = np.ones(len(r["ead"]), dtype=bool)
    ce = r["cycle_exp"][mask]
    dv = r["daily_v"][mask]
    y = r["ead"][mask]
    X = np.column_stack([np.ones_like(ce), ce, dv]) if with_intercept else np.column_stack([ce, dv])
    wt = np.ones_like(y) if w is None else np.asarray(w[mask], dtype=float)
    if huber:
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(25):
            res = y - X @ b
            mad = np.median(np.abs(res)) * 1.4826 + 1e-6
            delta = 1.345 * mad
            hw = np.where(np.abs(res) <= delta, 1.0, delta / np.abs(res))
            sw = np.sqrt(wt * hw)
            b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    else:
        sw = np.sqrt(wt)
        Xw = X * sw[:, None]
        yw = y * sw
        if ridge > 0.0:
            pen = ridge * np.eye(X.shape[1])
            if with_intercept:
                pen[0, 0] = 0.0
            b = np.linalg.solve(Xw.T @ Xw + pen, Xw.T @ yw)
        else:
            b = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    if with_intercept:
        return float(b[1]), float(b[2]), float(b[0])
    return float(b[0]), float(b[1]), 0.0


def step2_all_estimates(rec2):
    """Compute truth, golden, 8 defensible variants, and all rival/shortcut routes for Step 2."""
    truth = {s: s2_carry_cost(s, S2_TRUE[s]["c0"], S2_TRUE[s]["c1"]) for s in SECTORS}
    g_params = {s: fit_s2_ols(rec2[s], with_intercept=False) for s in SECTORS}
    golden = {s: s2_carry_cost(s, *g_params[s]) for s in SECTORS}

    variants = {}
    for vname, fn in [
        ("ols_noint",    lambda r: fit_s2_ols(r, with_intercept=False)),
        ("ols_int",      lambda r: fit_s2_ols(r, with_intercept=True)),
        ("wls_inv_v2",   lambda r: fit_s2_ols(r, with_intercept=False, w=1.0 / (r["daily_v"] ** 2))),
        ("wls_int",      lambda r: fit_s2_ols(r, with_intercept=True,  w=1.0 / (r["daily_v"] ** 2))),
        ("huber_noint",  lambda r: fit_s2_ols(r, with_intercept=False, huber=True)),
        ("huber_int",    lambda r: fit_s2_ols(r, with_intercept=True,  huber=True)),
        ("ridge_small",  lambda r: fit_s2_ols(r, with_intercept=False, ridge=1.0)),
        ("recent4y_ols", lambda r: fit_s2_ols(r, with_intercept=False, mask=(r["month"] >= 24))),
    ]:
        variants[vname] = {s: s2_carry_cost(s, *fn(rec2[s])) for s in SECTORS}

    dso_scaling, panel_fe_glm, within_corrs = {}, {}, {}
    for s in SECTORS:
        r = rec2[s]
        wrs = [float(np.corrcoef(r["ead"][r["prog"] == pr], r["daily_v"][r["prog"] == pr])[0, 1]) for pr in range(6)]
        within_corrs[s] = float(np.mean(wrs))
        dso_eff = float(np.sum(r["ead"]) / np.sum(r["daily_v"]))
        dso_scaling[s] = float(S2_TRUE[s]["carry_rate"] * dso_eff * S2_FY28_PLAN[s]["daily_v"])
        progs = np.unique(r["prog"])
        D_fe = np.column_stack([(r["prog"] == pr).astype(float) for pr in progs])
        X_fe = np.column_stack([r["daily_v"], r["dso"], D_fe])
        b_fe = np.linalg.lstsq(X_fe, r["ead"], rcond=None)[0]
        ead_fe_28 = b_fe[0] * S2_FY28_PLAN[s]["daily_v"] + b_fe[1] * float(np.mean(r["dso"])) + float(np.mean(b_fe[2:]))
        panel_fe_glm[s] = float(S2_TRUE[s]["carry_rate"] * ead_fe_28)

    # One-fact shortcut: textbook 1-lot cycle stock (c0=1.0, c1=0.0) ignoring clearing float & fitted sector c0
    pure_lot_1 = {s: s2_carry_cost(s, 1.0, 0.0) for s in SECTORS}
    # Pooled global (c0, c1) across all 3 sectors
    ce_all = np.concatenate([rec2[s]["cycle_exp"] for s in SECTORS])
    dv_all = np.concatenate([rec2[s]["daily_v"] for s in SECTORS])
    y_all  = np.concatenate([rec2[s]["ead"] for s in SECTORS])
    b_pool = np.linalg.lstsq(np.column_stack([ce_all, dv_all]), y_all, rcond=None)[0]
    pooled_c0c1 = {s: s2_carry_cost(s, float(b_pool[0]), float(b_pool[1])) for s in SECTORS}
    # Over-corrected side: over-weight lot-size cycle multiplier c0 -> 2.8 * c0_hat while retaining clearing float c1_hat
    # Crushes CORE_DISC below the CAD 5.00M hurdle -> flips call to PASS!
    over_side = {s: s2_carry_cost(s, g_params[s][0] * 2.80, g_params[s][1]) for s in SECTORS}
    # Generous run route: conservative +18% liquidity cushion on historical DSO (ignores lot-cycle shift)
    generous = {s: 1.18 * dso_scaling[s] for s in SECTORS}
    # Cutoff run routes: drop ERP lot-shift programs (6 & 7) as outliers and fit throughput-DSO on stable programs
    cutoff_stable, cutoff_recent = {}, {}
    for s in SECTORS:
        r = rec2[s]
        m_st = r["prog"] < 6
        dso_st = float(np.sum(r["ead"][m_st]) / np.sum(r["daily_v"][m_st]))
        cutoff_stable[s] = float(S2_TRUE[s]["carry_rate"] * dso_st * S2_FY28_PLAN[s]["daily_v"])
        m_rc = (r["prog"] < 6) & (r["month"] >= 48)
        dso_rc = float(np.sum(r["ead"][m_rc]) / np.sum(r["daily_v"][m_rc]))
        cutoff_recent[s] = float(S2_TRUE[s]["carry_rate"] * dso_rc * S2_FY28_PLAN[s]["daily_v"])
    # Hedge run routes: blend DSO scaling with pooled cycle stock
    hedge    = {s: 0.65 * dso_scaling[s] + 0.35 * pooled_c0c1[s] for s in SECTORS}
    hedge_20 = {s: 0.80 * dso_scaling[s] + 0.20 * pooled_c0c1[s] for s in SECTORS}
    hedge_50 = {s: 0.50 * dso_scaling[s] + 0.50 * pooled_c0c1[s] for s in SECTORS}

    g_errs, dso_errs, pool_errs, pure_errs = [], [], [], []
    for s in SECTORS:
        r = rec2[s]
        sh = r["shifted"] == 1
        y_sh = r["ead"][sh]
        c0_tr, c1_tr, _ = fit_s2_ols(r, with_intercept=False, mask=(r["shifted"] == 0))
        dso_tr = float(np.sum(r["ead"][r["shifted"] == 0]) / np.sum(r["daily_v"][r["shifted"] == 0]))
        g_pred = c0_tr * r["cycle_exp"][sh] + c1_tr * r["daily_v"][sh]
        dso_pred = dso_tr * r["daily_v"][sh]
        pool_pred = b_pool[0] * r["cycle_exp"][sh] + b_pool[1] * r["daily_v"][sh]
        pure_pred = 1.0 * r["cycle_exp"][sh]
        g_errs.append(np.mean(np.abs(g_pred - y_sh) / y_sh))
        dso_errs.append(np.mean(np.abs(dso_pred - y_sh) / y_sh))
        pool_errs.append(np.mean(np.abs(pool_pred - y_sh) / y_sh))
        pure_errs.append(np.mean(np.abs(pure_pred - y_sh) / y_sh))
    f2 = {
        "truth": 0.0,
        "golden": float(np.mean(g_errs)),
        "rivals": {
            "dso_throughput": float(np.mean(dso_errs)),
            "pooled_c0c1": float(np.mean(pool_errs)),
            "pure_lot_1x": float(np.mean(pure_errs)),
        },
        "within_program_r": within_corrs,
    }

    return {
        "truth": truth, "golden": golden, "params": g_params, "variants": variants,
        "hurried": dso_scaling, "direct": dso_scaling, "rigorous": panel_fe_glm,
        "one_fact": pure_lot_1, "pooled": pooled_c0c1, "over": over_side,
        "generous": generous, "hedge": hedge, "hedge_20": hedge_20, "hedge_50": hedge_50,
        "cutoff": cutoff_stable, "cutoff_strict": cutoff_recent, "f2": f2,
    }


# =============================================================================
# STEP 3 WORLD & ESTIMATORS: support_effect
# =============================================================================
# 1,800 historical underwriting pool-quarters per sector, sizes in [2, 3, 4, 6, 8] obligors => 24,840 rows total!
# CORE_DISC: high systematic dispersion (tau=0.030, regional wholesale cycle) & moderate obligor noise (se=0.050)
#   -> substantial genuine stop-loss cession even at m=120; naive i.i.d. CLT wipes out tau -> crashes CORE_DISC below CAD 5.00M hurdle!
# XBDR_EXPT & INDL_CONF: lower systematic dispersion (tau=0.0145/0.0140) & large obligor noise (se=0.095/0.092)
#   -> empirical historical pool-quarter plug-in (v~4.6, over_side!) massively understates XBDR/INDL retained ECL, flipping winner to XBDR_EXPT!
#   -> naive i.i.d. CLT STILL misses all 3 buyouts by >10%, AND pooled (tau_pool, se_pool) misses all 3 buyouts in opposite signs!
S3_TRUE = {
    "CORE_DISC": {"mu": 0.060, "D": 0.059, "tau": 0.0365, "se": 0.066, "m_fy28": 120, "E_annual": 475.0},
    "XBDR_EXPT": {"mu": 0.060, "D": 0.059, "tau": 0.0195, "se": 0.104, "m_fy28": 180, "E_annual": 475.0},
    "INDL_CONF": {"mu": 0.060, "D": 0.059, "tau": 0.0200, "se": 0.100, "m_fy28": 160, "E_annual": 475.0},
}
S3_POOL_SIZES = np.tile([2, 3, 4, 6, 8], 480)  # 2,400 pool-quarters per sector (96 pools x 25 quarters = 33,120 rows)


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

    # Hedge: keep hurried CLT central with 15-35% sensitivity blend toward pooled variance component
    hedge    = {s: 0.80 * clt_iid[s] + 0.20 * pooled_vc[s] for s in SECTORS}
    hedge_20 = {s: 0.85 * clt_iid[s] + 0.15 * pooled_vc[s] for s in SECTORS}
    hedge_50 = {s: 0.65 * clt_iid[s] + 0.35 * pooled_vc[s] for s in SECTORS}

    # Falsification check F3: out-of-support validation on held-out largest historical support v=8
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
    rng = np.random.default_rng(seed)
    rec1 = simulate_step1(rng)
    rec2 = simulate_step2(rng)
    rec3 = simulate_step3(rng)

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
        "calibrated": {"none": "No archive file observes FY2027/28 deployable headroom, FY2027/28 funded EAD balances, FY2027/28 retained stop-loss claims, or any sector's true phi_s, (c0_s, c1_s), or (tau_s, se_s); all three mechanisms are identified solely by cross-file structural relationships and checked by archive falsification diagnostics F1-F3."},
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
            "precedents": ["L09", "L28", "N38"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": ofs_s1_m,
                "figures": {f"F1_{s}": r1["one_fact"][s] for s in SECTORS},
            },
        },
        "S2": {
            "axis": "against",
            "opens": "INDL_CONF",
            "said_out_loud": "Funded receivables EAD stock scales with discrete shipment billing-lot size and active trade lanes from the shipment billing log rather than proportionally with factored invoice throughput.",
            "steps_left": 4,
            "precedents": ["N01", "N04", "L102"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": ofs_s2_m,
                "figures": {f"F2_{s}": r2["one_fact"][s] for s in SECTORS},
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "CORE_DISC",
            "said_out_loud": "Stop-loss credit insurance attaches on aggregated quarterly obligor-pool tranches whose block variance obeys a sector-specific systematic-plus-idiosyncratic dispersion law rather than obligor-grain or i.i.d. CLT scaling.",
            "steps_left": 4,
            "precedents": ["L35", "L114", "L22"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": ofs_s3_m,
                "figures": {f"F3_{s}": r3["one_fact"][s] for s in SECTORS},
            },
        },
    }

    steps = {
        "Step1": {"title": "FY2027/28 Deployable Factoring Fee Revenue (CAD M)", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "FY2027/28 Funded Working-Capital & EAD Carrying Charge (CAD M)", "stumps": ["S2"], "share": 25.0},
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

    g_comp = r1["f1"]["golden"] + r2["f2"]["golden"] + 10.0 * r3["f3"]["golden"]
    falsification = {
        "check": "Composite archive falsification error across F1 (high-LC quartile P97 utilization MAE), F2 (post-ERP-migration relative EAD MAE), and F3 (held-out v=8 block-SD MAE x10)",
        "observes_target": False,
        "truth": 0.0,
        "golden": g_comp,
        "rivals": {
            "reflex_raw_dso_clt":    r1["f1"]["rivals"]["raw_headroom"] + r2["f2"]["rivals"]["dso_throughput"] + 10.0 * r3["f3"]["rivals"]["clt_iid"],
            "rigorous_1to1_dso_clt": r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["dso_throughput"] + 10.0 * r3["f3"]["rivals"]["clt_iid"],
            "pooled_all_steps":      r1["f1"]["rivals"]["pooled_frontier"] + r2["f2"]["rivals"]["pooled_c0c1"] + 10.0 * r3["f3"]["rivals"]["pooled_vc"],
            "unrescaled_pure_lot":   r1["f1"]["rivals"]["one_to_one_lc"] + r2["f2"]["rivals"]["pure_lot_1x"] + 10.0 * r3["f3"]["rivals"]["unrescaled_pq"],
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
    }
    return spec, diagnostics


def main():
    spec, diag = build_core(SEED)
    r1, r2, r3 = diag["r1"], diag["r2"], diag["r3"]

    print("=" * 84)
    print("AG_TASK12 v6 (LAURENTIAN COMMERCIAL FACTORING INC.) - CORE DIAGNOSTICS")
    print("=" * 84)
    print(f"Cartesian variant battery: {diag['cart_flips']}/{diag['cart_total']} call flips")

    g_nc = diag["golden_nc"]
    ranked = sorted(g_nc.items(), key=lambda kv: -kv[1])
    min_clearance = ranked[0][1] - ranked[1][1]
    max_spread = max(max(abs(v - g_nc[m]) for v in diag["cart_nc_list"][m]) for m in SECTORS)
    print(f"Golden call: {ranked[0][0]} ({SECTOR_LABELS[ranked[0][0]]}) at CAD {ranked[0][1]:.3f}M vs #2 {ranked[1][0]} at CAD {ranked[1][1]:.3f}M")
    print(f"Min clearance: CAD {min_clearance:.3f}M | Max Cartesian family half-spread: CAD {max_spread:.3f}M | Ratio: {min_clearance / max_spread:.2f}x (>= 2.0x)")

    print("\n--- Per-Step Parameter Recovery ---")
    for s in SECTORS:
        a_h, p_h = r1["params"][s]
        c0_h, c1_h, _ = r2["params"][s]
        mu_h, t2_h, s2_h = r3["params"][s]
        print(f"  {s}: S1 alpha={a_h:.3f} (true {S1_TRUE[s]['alpha']:.3f}), phi={p_h:.3f} (true {S1_TRUE[s]['phi']:.3f}), OLS_mean_slope={r1['f1']['ols_mean_slopes'][s]:+.3f}")
        print(f"         S2 c0={c0_h:.3f} (true {S2_TRUE[s]['c0']:.3f}), c1={c1_h:.2f} (true {S2_TRUE[s]['c1']:.2f}), mean_within_prog_r={r2['f2']['within_program_r'][s]:.3f}")
        print(f"         S3 mu={mu_h:.4f} (true {S3_TRUE[s]['mu']:.4f}), tau={math.sqrt(t2_h):.4f} (true {S3_TRUE[s]['tau']:.4f}), se={math.sqrt(s2_h):.4f} (true {S3_TRUE[s]['se']:.4f})")

    print("\n--- Native-Unit Archive Falsification Diagnostics (F1, F2, F3) ---")
    print(f"  F1 (High-LC Q4 P97 Util MAE): golden={r1['f1']['golden']:.4f} vs rivals=" +
          ", ".join(f"{k}={v:.4f} ({v/max(r1['f1']['golden'],1e-9):.1f}x)" for k, v in r1["f1"]["rivals"].items()))
    print(f"  F2 (Post-ERP-Shift Rel EAD MAE): golden={r2['f2']['golden']:.4f} vs rivals=" +
          ", ".join(f"{k}={v:.4f} ({v/max(r2['f2']['golden'],1e-9):.1f}x)" for k, v in r2["f2"]["rivals"].items()))
    print(f"  F3 (Held-out v=8 Block-SD MAE): golden={r3['f3']['golden']:.5f} vs rivals=" +
          ", ".join(f"{k}={v:.5f} ({v/max(r3['f3']['golden'],1e-9):.1f}x)" for k, v in r3["f3"]["rivals"].items()))

    print("\n--- Per-Step Graded Figures Summary (CAD M) ---")
    for label, r_obj, prefix in [("Step 1 Fee Rev", r1, "F1"), ("Step 2 Funding Carry", r2, "F2"), ("Step 3 Retained ECL", r3, "F3")]:
        print(f"  {label}:")
        for s in SECTORS:
            g = r_obj["golden"][s]
            vvals = [r_obj["variants"][vn][s] for vn in r_obj["variants"]]
            lo, hi = min(vvals), max(vvals)
            print(f"    {prefix}_{s}: truth={r_obj['truth'][s]:.3f}, golden={g:.3f}, fam=[{lo:.3f}, {hi:.3f}] (+/-{100*max(abs(lo-g),abs(hi-g))/g:.2f}%), "
                  f"hurried={r_obj['hurried'][s]:.3f} ({100*(r_obj['hurried'][s]-g)/g:+.1f}%), "
                  f"rig={r_obj['rigorous'][s]:.3f} ({100*(r_obj['rigorous'][s]-g)/g:+.1f}%), "
                  f"1fact={r_obj['one_fact'][s]:.3f} ({100*(r_obj['one_fact'][s]-g)/g:+.1f}%), "
                  f"gen={r_obj['generous'][s]:.3f} ({100*(r_obj['generous'][s]-g)/g:+.1f}%), "
                  f"cut={r_obj['cutoff'][s]:.3f} ({100*(r_obj['cutoff'][s]-g)/g:+.1f}%)")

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
    assert min_clearance >= 2.0 * max_spread, "Clearance under 2x family spread!"
    assert seed_ok == len(MULTI_SEEDS), "Multi-seed stability failed!"
    return 0


if __name__ == "__main__":
    sys.exit(main())
