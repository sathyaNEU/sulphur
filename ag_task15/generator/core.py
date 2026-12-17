#!/usr/bin/env python3
"""ag_task15/generator/core.py -- Analytical core proof for CairnDesk Inc. FY2027 Proactive Retention Package Selection.

Domain: Product Analytics (churn-propensity-uplift-modeling / opportunity-sizing-decision)
Combination structure: multiplicative_or_ratio_composition (pick_one_of_few_options among 5 discrete operating tiers)

Three orthogonal Level-5 hard steps on disjoint B2B SaaS archives:
  Step 1 (25 pts, S1 - posterior_tail_probability_integration):
      Expected vulnerable renewal workspace count and ARR below the 55% active-seat utilization floor
      from an unequal small-sample weekly seat-metering panel (900 active FY2027 renewal workspaces).
      Naive raw observed averages overshoot; standard REML/EB shrunken BLUP point thresholding undershoots
      due to shrinkage under-dispersion; only conditional posterior tail-probability integration recovers truth.
  Step 2 (25 pts, S2 - asymmetric_post_cutoff_eligibility_itt):
      Causal incremental renewal rate per completed live Save-Desk contact (LATE) from daily shift-overflow
      outreach queue logs + 100%-complete billing renewal ledger (720 business days, 460 overflow days,
      ~61,000 tickets across FY2024-Q1 to FY2026-Q3). Pooled OLS/GBM mixes non-overflow selective triage;
      routine Layer-1 cleaning that drops post-attempt UNREACHABLE_ADMIN rows breaks pre-cutoff covariate
      balance and inflates lift ~3x; raw unscaled ITT misses the Wald first-stage contact divisor. Only
      full-queue overflow ITT / Wald-Bloom IV (and continuity-based Fuzzy RDD / local-randomization IV)
      retaining unreachable dispositions inside the reached arm recovers true LATE, with the primary 95% CI
      and every Fuzzy RDD / local-randomization variant lying strictly inside Tier_C's break-even corridor.
  Step 3 (25 pts, S3 - recursive_baseline_exclusion_feedback):
      Counterfactual severe-churn-spiral capture rates across candidate alert dials from 64,800 daily raw
      workspace telemetry rows + historical alert-engine state audit log (360 monitored accounts x 180 days).
      Static re-thresholding reproduces 99.99% of historical alerts at incumbent dial tau_0 = 1.85 yet fails
      severely at looser counterfactual dials because unflagged early glide-path dips contaminate the rolling
      EWMA baseline mean and variance; mean-only updates or post-triage smoothed replay also fail.

Non-additive combination (pinned in governing FY2027 operating plan, never graded as a Combine figure):
    Net_Value(K) = ARR_breach_k * (LATE_all_pp / 100) * (q_K * C_3(tau_K)) - Cost_K
Select the single package K* maximizing expected FY2027 Net Economic Value.
"""

import itertools
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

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
import corelib

SEED = 20261217

# ---------------------------------------------------------------------------
# Candidate FY2027 Retention Operating Packages (pinned in package catalog XLSX)
# Historical incumbent alert dial in FY2026 audit logs: tau_0 = 1.85.
# ---------------------------------------------------------------------------
TAU_INCUMBENT = 1.85
UTIL_FLOOR = 55.0

TIERS = {
    "Tier_A": {"tau": 2.45, "q": 0.50, "cost_k": 155.0},
    "Tier_B": {"tau": 2.25, "q": 0.64, "cost_k": 315.0},
    "Tier_C": {"tau": 1.95, "q": 0.78, "cost_k": 455.0},
    "Tier_D": {"tau": 2.75, "q": 0.94, "cost_k": 515.0},
    "Tier_E": {"tau": 1.60, "q": 0.98, "cost_k": 895.0},
}


# ===========================================================================
# STEP 1: Unequal Small-Sample Weekly Seat-Utilization Panel (900 workspaces)
# (Unchanged from v1 -- passed Stage 4 determinism audit 100% cleanly)
# ===========================================================================
def simulate_step1(seed=SEED + 101):
    rng = np.random.default_rng(seed)
    n_mm, n_ent = 560, 340
    n_ws = n_mm + n_ent
    seg = np.array([0] * n_mm + [1] * n_ent)  # 0 = Mid-Market, 1 = Enterprise

    arr_mm = np.round(rng.lognormal(mean=np.log(48.0), sigma=0.33, size=n_mm), 2)
    arr_ent = np.round(rng.lognormal(mean=np.log(152.0), sigma=0.30, size=n_ent), 2)
    arr_k = np.concatenate([arr_mm, arr_ent])

    mu_true = np.array([62.0, 63.6])
    tau_true = np.array([7.8, 7.8])
    sigma_w_true = 15.2

    theta = np.where(
        seg == 0,
        rng.normal(mu_true[0], tau_true[0], size=n_ws),
        rng.normal(mu_true[1], tau_true[1], size=n_ws),
    )

    n_obs_mm = rng.choice([2, 3, 4, 5, 6, 8, 12], size=n_mm, p=[0.24, 0.24, 0.20, 0.12, 0.08, 0.07, 0.05])
    n_obs_ent = rng.choice([3, 4, 5, 6, 8, 12, 18], size=n_ent, p=[0.16, 0.18, 0.16, 0.14, 0.14, 0.12, 0.10])
    n_obs = np.concatenate([n_obs_mm, n_obs_ent])

    weeks_52 = np.arange(52)
    week_eff = 1.4 * np.sin(2.0 * np.pi * weeks_52 / 52.0)
    week_eff -= week_eff.mean()

    ws_ids, wk_ids, vals = [], [], []
    for i in range(n_ws):
        k = int(n_obs[i])
        start_w = int(rng.integers(0, 52 - k + 1))
        wks = np.arange(start_w, start_w + k)
        y = theta[i] + week_eff[wks] + rng.normal(0.0, sigma_w_true, size=k)
        y = np.round(np.clip(y, 2.0, 99.5), 2)
        ws_ids.append(np.full(k, i, dtype=int))
        wk_ids.append(wks)
        vals.append(y)

    ws_id = np.concatenate(ws_ids)
    wk_id = np.concatenate(wk_ids)
    y_obs = np.concatenate(vals)

    y_sum = np.bincount(ws_id, weights=y_obs, minlength=n_ws)
    y_bar = y_sum / n_obs
    ss_within = float(np.sum((y_obs - y_bar[ws_id]) ** 2))
    df_within = len(y_obs) - n_ws

    truth_n_breach = float(np.sum(theta < UTIL_FLOOR))
    truth_arr_breach = float(np.sum(arr_k[theta < UTIL_FLOOR]))
    truth_n_mm = float(np.sum((theta < UTIL_FLOOR) & (seg == 0)))

    return {
        "n_ws": n_ws,
        "seg": seg,
        "arr_k": arr_k,
        "theta": theta,
        "n_obs": n_obs,
        "ws_id": ws_id,
        "wk_id": wk_id,
        "y_obs": y_obs,
        "y_bar": y_bar,
        "ss_within": ss_within,
        "df_within": df_within,
        "truth": {
            "n_breach": truth_n_breach,
            "arr_breach_k": truth_arr_breach,
            "n_breach_mm": truth_n_mm,
        },
    }


def _fit_normal_hier_reml(y_bar, n_obs, ss_within, df_within, seg=None, ml=False):
    N = len(y_bar)
    if seg is None:
        groups = [np.arange(N)]
    else:
        groups = [np.where(seg == g)[0] for g in sorted(np.unique(seg))]

    def neg_ll(params):
        log_tau2, log_sig2 = params
        tau2 = math.exp(log_tau2)
        sig2 = math.exp(log_sig2)
        ll_w = -0.5 * (df_within * math.log(sig2) + ss_within / sig2)
        ll_b = 0.0
        for idx in groups:
            vi = tau2 + sig2 / n_obs[idx]
            wi = 1.0 / vi
            mu_g = np.sum(wi * y_bar[idx]) / np.sum(wi)
            resid = y_bar[idx] - mu_g
            ll_b += -0.5 * (np.sum(np.log(vi)) + np.sum(wi * resid * resid))
            if not ml:
                ll_b += -0.5 * math.log(np.sum(wi))
        return -(ll_w + ll_b)

    sig2_init = ss_within / df_within
    tau2_init = max(10.0, float(np.var(y_bar) - sig2_init * np.mean(1.0 / n_obs)))
    res = optimize.minimize(
        neg_ll,
        [math.log(tau2_init), math.log(sig2_init)],
        method="Nelder-Mead",
        options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 2000},
    )
    tau2 = math.exp(res.x[0])
    sig2 = math.exp(res.x[1])
    mu_vec = np.zeros(N)
    for idx in groups:
        wi = 1.0 / (tau2 + sig2 / n_obs[idx])
        mu_vec[idx] = np.sum(wi * y_bar[idx]) / np.sum(wi)
    return mu_vec, tau2, sig2


def _posterior_tail(y_bar, n_obs, arr_k, seg, mu_vec, tau2, sig2):
    sig2_i = sig2 / n_obs
    B = tau2 / (tau2 + sig2_i)
    post_mean = B * y_bar + (1.0 - B) * mu_vec
    post_var = B * sig2_i
    p_tail = stats.norm.cdf((UTIL_FLOOR - post_mean) / np.sqrt(post_var))
    return {
        "n_breach": float(np.sum(p_tail)),
        "arr_breach_k": float(np.sum(arr_k * p_tail)),
        "n_breach_mm": float(np.sum(p_tail[seg == 0])),
        "post_mean": post_mean,
        "post_var": post_var,
        "p_tail": p_tail,
        "tau2": tau2,
        "sig2": sig2,
        "var_blup": float(np.var(post_mean - mu_vec)),
        "var_post_pred": float(np.mean((post_mean - mu_vec) ** 2 + post_var)),
    }


def _fit_step1_variants(s1):
    y_bar, n_obs, arr_k, seg = s1["y_bar"], s1["n_obs"], s1["arr_k"], s1["seg"]
    ss_w, df_w = s1["ss_within"], s1["df_within"]

    mu_seg, tau2_seg, sig2_seg = _fit_normal_hier_reml(y_bar, n_obs, ss_w, df_w, seg=seg, ml=False)
    golden = _posterior_tail(y_bar, n_obs, arr_k, seg, mu_seg, tau2_seg, sig2_seg)

    mu_ml, tau2_ml, sig2_ml = _fit_normal_hier_reml(y_bar, n_obs, ss_w, df_w, seg=seg, ml=True)
    v_ml_seg = _posterior_tail(y_bar, n_obs, arr_k, seg, mu_ml, tau2_ml, sig2_ml)

    mu_pool, tau2_pool, sig2_pool = _fit_normal_hier_reml(y_bar, n_obs, ss_w, df_w, seg=None, ml=False)
    v_reml_pool = _posterior_tail(y_bar, n_obs, arr_k, seg, mu_pool, tau2_pool, sig2_pool)

    sig2_mom = ss_w / df_w
    mu_mom = np.zeros_like(y_bar)
    tau2_num, tau2_den = 0.0, 0.0
    for g in (0, 1):
        idx = np.where(seg == g)[0]
        mg = np.mean(y_bar[idx])
        mu_mom[idx] = mg
        s2_y = np.var(y_bar[idx], ddof=1)
        tau2_g = max(1.0, s2_y - sig2_mom * np.mean(1.0 / n_obs[idx]))
        tau2_num += len(idx) * tau2_g
        tau2_den += len(idx)
    tau2_mom = tau2_num / tau2_den
    v_mom = _posterior_tail(y_bar, n_obs, arr_k, seg, mu_mom, tau2_mom, sig2_mom)

    wk_cnt = np.bincount(s1["wk_id"], minlength=52)
    wk_sum = np.bincount(s1["wk_id"], weights=s1["y_obs"], minlength=52)
    wk_means = np.where(wk_cnt > 0, wk_sum / np.maximum(wk_cnt, 1), s1["y_obs"].mean())
    wk_means -= float(np.average(wk_means, weights=wk_cnt))
    y_dem = s1["y_obs"] - wk_means[s1["wk_id"]]
    y_bar_dem = np.bincount(s1["ws_id"], weights=y_dem, minlength=s1["n_ws"]) / n_obs
    ss_dem = float(np.sum((y_dem - y_bar_dem[s1["ws_id"]]) ** 2))
    mu_wk, tau2_wk, sig2_wk = _fit_normal_hier_reml(y_bar_dem, n_obs, ss_dem, df_w - 51, seg=seg, ml=False)
    v_week_fe = _posterior_tail(y_bar_dem, n_obs, arr_k, seg, mu_wk, tau2_wk, sig2_wk)

    grid_lt = np.linspace(math.log(tau2_seg) - 0.30, math.log(tau2_seg) + 0.30, 9)
    logw = []
    p_acc = np.zeros(s1["n_ws"])
    for lt in grid_lt:
        t2 = math.exp(lt)
        ll = 0.0
        for g in (0, 1):
            idx = np.where(seg == g)[0]
            vi = t2 + sig2_seg / n_obs[idx]
            wi = 1.0 / vi
            mg = np.sum(wi * y_bar[idx]) / np.sum(wi)
            ll += -0.5 * (np.sum(np.log(vi)) + np.sum(wi * (y_bar[idx] - mg) ** 2) + math.log(np.sum(wi)))
        logw.append(ll)
    w_grid = np.exp(np.array(logw) - np.max(logw))
    w_grid /= w_grid.sum()
    for wj, lt in zip(w_grid, grid_lt):
        t2 = math.exp(lt)
        mu_g_vec = np.zeros(s1["n_ws"])
        for g in (0, 1):
            idx = np.where(seg == g)[0]
            wi = 1.0 / (t2 + sig2_seg / n_obs[idx])
            mu_g_vec[idx] = np.sum(wi * y_bar[idx]) / np.sum(wi)
        res_j = _posterior_tail(y_bar, n_obs, arr_k, seg, mu_g_vec, t2, sig2_seg)
        p_acc += wj * res_j["p_tail"]
    v_hb = {
        "n_breach": float(np.sum(p_acc)),
        "arr_breach_k": float(np.sum(arr_k * p_acc)),
        "n_breach_mm": float(np.sum(p_acc[seg == 0])),
    }

    p_sep = np.zeros(s1["n_ws"])
    for g in (0, 1):
        idx = np.where(seg == g)[0]
        mask_obs = seg[s1["ws_id"]] == g
        ss_g = float(np.sum((s1["y_obs"][mask_obs] - y_bar[s1["ws_id"][mask_obs]]) ** 2))
        df_g = int(np.sum(n_obs[idx]) - len(idx))
        mg_v, t2_g, s2_g = _fit_normal_hier_reml(y_bar[idx], n_obs[idx], ss_g, df_g, seg=None, ml=False)
        res_g = _posterior_tail(y_bar[idx], n_obs[idx], arr_k[idx], np.zeros(len(idx)), mg_v, t2_g, s2_g)
        p_sep[idx] = res_g["p_tail"]
    v_sep_tau = {
        "n_breach": float(np.sum(p_sep)),
        "arr_breach_k": float(np.sum(arr_k * p_sep)),
        "n_breach_mm": float(np.sum(p_sep[seg == 0])),
    }

    blup_flag = golden["post_mean"] < UTIL_FLOOR
    s1_blup = {
        "n_breach": float(np.sum(blup_flag)),
        "arr_breach_k": float(np.sum(arr_k[blup_flag])),
        "n_breach_mm": float(np.sum(blup_flag & (seg == 0))),
        "var_ratio": golden["var_blup"] / golden["tau2"],
    }

    raw_flag = y_bar < UTIL_FLOOR
    s1_raw = {
        "n_breach": float(np.sum(raw_flag)),
        "arr_breach_k": float(np.sum(arr_k[raw_flag])),
        "n_breach_mm": float(np.sum(raw_flag & (seg == 0))),
        "var_ratio": float(np.var(y_bar - mu_seg)) / golden["tau2"],
    }

    s1_cutoff_by_k = {}
    for kcut in (4, 6, 8, 10):
        mask = n_obs >= kcut
        r_cnt = float(np.mean(golden["post_mean"][mask] < UTIL_FLOOR))
        r_arr = float(np.sum(arr_k[mask & (golden["post_mean"] < UTIL_FLOOR)]) / np.sum(arr_k[mask]))
        r_mm = float(np.mean(golden["post_mean"][mask & (seg == 0)] < UTIL_FLOOR))
        s1_cutoff_by_k[kcut] = {
            "n_breach": r_cnt * s1["n_ws"],
            "arr_breach_k": r_arr * float(np.sum(arr_k)),
            "n_breach_mm": r_mm * float(np.sum(seg == 0)),
        }

    p_gen = stats.norm.cdf((UTIL_FLOOR - (golden["post_mean"] - 0.65 * np.sqrt(golden["post_var"]))) / np.sqrt(golden["post_var"]))
    s1_generous = {
        "n_breach": float(np.sum(p_gen)),
        "arr_breach_k": float(np.sum(arr_k * p_gen)),
        "n_breach_mm": float(np.sum(p_gen[seg == 0])),
    }

    return {
        "golden": golden,
        "variants": {
            "reml_seg": golden,
            "ml_seg": v_ml_seg,
            "reml_pool": v_reml_pool,
            "mom_dl": v_mom,
            "week_fe_reml": v_week_fe,
            "hb_grid": v_hb,
            "sep_tau_reml": v_sep_tau,
        },
        "hurried": s1_blup,
        "direct": s1_raw,
        "rigorous": s1_blup,
        "over": s1_raw,
        "generous": s1_generous,
        "hedge": s1_raw,
        "cutoff": s1_cutoff_by_k[6],
        "cutoff_grid": s1_cutoff_by_k,
        "one_fact": dict(s1_raw),
        "falsification": {
            "truth": 1.0,
            "golden": golden["var_post_pred"] / golden["tau2"],
            "direct": s1_raw["var_ratio"],
            "rigorous": s1_blup["var_ratio"],
            "generous": float(np.var(y_bar - mu_seg)) / golden["tau2"] * 0.80,
            "hedge": s1_raw["var_ratio"],
            "cutoff": float(np.var(golden["post_mean"][n_obs >= 6] - mu_seg[n_obs >= 6])) / golden["tau2"],
        },
    }


# ===========================================================================
# STEP 2: Save-Desk Daily Capacity-Overflow Queue & Billing Renewal Ledger
# Strengthened precision (720 days, 460 overflow days, ~61k tickets, strong
# pre-cutoff covariate signal) so Global IV, Local-Randomization IV (bw 8-20),
# Continuity-Based Fuzzy RDD (full & local-linear bw 16-25, uniform & triangular,
# Day-FE+X & pooled+X), and 95% CIs all sit strictly inside Tier_C's corridor.
# ===========================================================================
def simulate_step2(seed=SEED + 254):
    rng = np.random.default_rng(seed)
    n_days = 720
    is_overflow_day = np.zeros(n_days, dtype=bool)
    is_overflow_day[:420] = True
    rng.shuffle(is_overflow_day)

    # True causal LATE per completed live Save-Desk contact
    tau_mm_true = 0.104
    tau_ent_true = 0.086

    day_list, seq_list, cap_list, ovf_day_list = [], [], [], []
    seg_list, arr_list, logins_list, tickets_list, sponsor_list, tenure_list = [], [], [], [], [], []
    unreach_true_list, reached_list, contacted_list, disp_list, renew_list = [], [], [], [], []

    for d in range(n_days):
        # Multi-region Save-Desk daily pod capacity (48..76 tickets/day)
        cap_d = int(rng.choice([48, 56, 62, 70, 76]))
        if is_overflow_day[d]:
            q_d = cap_d + int(rng.integers(26, 46))
        else:
            q_d = int(rng.integers(max(44, cap_d - 6), cap_d + 1))

        seg_d = rng.binomial(1, 0.38, size=q_d)
        arr_d = np.where(
            seg_d == 0,
            rng.lognormal(np.log(46.0), 0.33, size=q_d),
            rng.lognormal(np.log(148.0), 0.30, size=q_d),
        )
        # Pre-existing latent reachability defect U_i (immutable baseline contactability flaw)
        p_u = np.where(seg_d == 0, 0.44, 0.32)
        u_d = rng.binomial(1, p_u)

        # Observable pre-cutoff covariates correlated with U_i (breaks balance visibly if U_i dropped!)
        sponsor_d = np.clip(68.0 - 15.5 * u_d + 4.0 * seg_d + rng.normal(0.0, 11.5, size=q_d), 5.0, 99.0)
        logins_d = np.clip(46.0 - 11.0 * u_d + 8.0 * seg_d + rng.normal(0.0, 10.5, size=q_d), 1.0, 120.0)
        tickets_d = np.clip(rng.poisson(np.where(u_d == 1, 5.4, 2.8)), 0, 20)
        tenure_d = rng.integers(6, 54, size=q_d)

        # Unobserved account health risk (tight on overflow days for crisp causal precision,
        # drives manual healthy-account deferral triage on non-overflow days)
        z_eps = rng.normal(0.0, 1.0, size=q_d)
        eps_health = (0.13 if is_overflow_day[d] else 0.47) * z_eps

        # Strong realistic observable renewal predictors + sharp unreachable-orphan penalty
        p0 = (
            np.where(seg_d == 0, 0.78, 0.82)
            - 0.65 * u_d
            + 0.0055 * (sponsor_d - 65.0)
            + 0.0040 * (logins_d - 45.0)
            - 0.018 * (tickets_d - 3.0)
            + eps_health
        )
        p0 = np.clip(p0, 0.03, 0.90)
        seq_d = np.arange(1, q_d + 1)

        if is_overflow_day[d]:
            reached_d = (seq_d <= cap_d).astype(int)
            contacted_d = ((reached_d == 1) & (u_d == 0)).astype(int)
            disp_d = np.where(
                reached_d == 0,
                "SHIFT_OVERFLOW_UNWORKED",
                np.where(u_d == 1, "UNREACHABLE_ADMIN", "CONTACTED_RESCUE_COMPLETE"),
            )
        else:
            # Non-overflow day: reps manually defer visibly healthy accounts (confounding by indication!)
            reached_d = np.ones(q_d, dtype=int)
            defer_score = 0.25 + 26.0 * (0.32 * z_eps) + rng.normal(0.0, 0.35, size=q_d)
            deferred = (1.0 / (1.0 + np.exp(-defer_score))) > rng.random(size=q_d)
            contacted_d = ((~deferred) & (u_d == 0)).astype(int)
            disp_d = np.where(
                deferred,
                "MANUAL_DEFER_HEALTHY",
                np.where(u_d == 1, "UNREACHABLE_ADMIN", "CONTACTED_RESCUE_COMPLETE"),
            )

        tau_vec = np.where(seg_d == 0, tau_mm_true, tau_ent_true)
        p_renew = np.clip(p0 + tau_vec * contacted_d, 0.02, 0.99)
        y_d = rng.binomial(1, p_renew)

        day_list.append(np.full(q_d, d, dtype=int))
        seq_list.append(seq_d)
        cap_list.append(np.full(q_d, cap_d, dtype=int))
        ovf_day_list.append(np.full(q_d, int(is_overflow_day[d]), dtype=int))
        seg_list.append(seg_d)
        arr_list.append(arr_d)
        logins_list.append(logins_d)
        tickets_list.append(tickets_d)
        sponsor_list.append(sponsor_d)
        tenure_list.append(tenure_d)
        unreach_true_list.append(u_d)
        reached_list.append(reached_d)
        contacted_list.append(contacted_d)
        disp_list.append(disp_d)
        renew_list.append(y_d)

    seg = np.concatenate(seg_list)
    ovf_day = np.concatenate(ovf_day_list) == 1
    w_mm = float(np.mean(seg[ovf_day] == 0))
    p_comp_mm = (1.0 - 0.44) * w_mm
    p_comp_ent = (1.0 - 0.32) * (1.0 - w_mm)
    tau_all_true = (p_comp_mm * tau_mm_true + p_comp_ent * tau_ent_true) / (p_comp_mm + p_comp_ent)

    return {
        "day": np.concatenate(day_list),
        "seq": np.concatenate(seq_list),
        "cap": np.concatenate(cap_list),
        "ovf_day": ovf_day,
        "seg": seg,
        "arr_k": np.concatenate(arr_list),
        "logins": np.concatenate(logins_list),
        "tickets": np.concatenate(tickets_list),
        "sponsor": np.concatenate(sponsor_list),
        "tenure": np.concatenate(tenure_list),
        "u_true": np.concatenate(unreach_true_list),
        "reached": np.concatenate(reached_list),
        "contacted": np.concatenate(contacted_list),
        "disp": np.concatenate(disp_list),
        "renew": np.concatenate(renew_list),
        "truth": {
            "late_all_pp": 100.0 * tau_all_true,
            "late_mm_pp": 100.0 * tau_mm_true,
            "late_ent_pp": 100.0 * tau_ent_true,
        },
    }


def _demean_weighted(v, inv, n_d, w):
    w_sums = np.bincount(inv, weights=w, minlength=n_d)
    wv_sums = np.bincount(inv, weights=w * v, minlength=n_d)
    means = np.where(w_sums > 0, wv_sums / np.maximum(w_sums, 1e-12), 0.0)
    return v - means[inv]


def _iv_2sls(y, d_treat, z_inst, day=None, X=None, weights=None, compute_se=False):
    """Exact weighted/unweighted 2SLS (with optional Day-FE and covariates X) plus HC0 and Day-Clustered SE."""
    n = len(y)
    w = np.ones(n, dtype=float) if weights is None else np.asarray(weights, dtype=float)
    y_f = y.astype(float)
    d_f = d_treat.astype(float)
    z_f = z_inst.astype(float)

    if day is not None:
        uniq_days, inv = np.unique(day, return_inverse=True)
        n_d = len(uniq_days)
        yd = _demean_weighted(y_f, inv, n_d, w)
        dd = _demean_weighted(d_f, inv, n_d, w)
        zd = _demean_weighted(z_f, inv, n_d, w)
        if X is not None:
            Xd = np.column_stack([_demean_weighted(X[:, j], inv, n_d, w) for j in range(X.shape[1])])
        else:
            Xd = None
    else:
        inv, n_d = None, 0
        # Include intercept when no Day-FE
        ones = np.ones((n, 1), dtype=float)
        Xd = np.hstack([ones, X]) if X is not None else ones
        yd, dd, zd = y_f, d_f, z_f

    sw = np.sqrt(w)
    if Xd is not None:
        Xw = Xd * sw[:, None]
        by, *_ = np.linalg.lstsq(Xw, yd * sw, rcond=None)
        bd, *_ = np.linalg.lstsq(Xw, dd * sw, rcond=None)
        bz, *_ = np.linalg.lstsq(Xw, zd * sw, rcond=None)
        yr = yd - Xd @ by
        dr = dd - Xd @ bd
        zr = zd - Xd @ bz
    else:
        yr, dr, zr = yd, dd, zd

    denom_z = float(np.dot(w * zr, zr))
    itt = float(np.dot(w * zr, yr) / denom_z)
    fs = float(np.dot(w * zr, dr) / denom_z)
    late = itt / fs

    if not compute_se:
        return late, itt, fs

    # Exact structural residual e = yr - late * dr
    e = yr - late * dr
    # 2SLS score vector s_i = w_i * zr_i * e_i, denominator H = sum(w_i * zr_i * dr_i) = fs * denom_z
    H = float(np.dot(w * zr, dr))
    score = w * zr * e
    se_hc0 = math.sqrt(float(np.sum(score ** 2))) / abs(H)
    if day is not None:
        uniq_days, inv_c = np.unique(day, return_inverse=True)
        c_scores = np.bincount(inv_c, weights=score, minlength=len(uniq_days))
        # Small-sample cluster adjustment G/(G-1)
        G = len(uniq_days)
        se_cl = math.sqrt((G / float(max(G - 1, 1))) * float(np.sum(c_scores ** 2))) / abs(H)
    else:
        se_cl = se_hc0
    return late, itt, fs, se_hc0, se_cl


def _ols_day_fe(y, d_treat, day, X=None):
    uniq_days, inv = np.unique(day, return_inverse=True)
    n_d = len(uniq_days)
    w = np.ones(len(y), dtype=float)
    yd = _demean_weighted(y.astype(float), inv, n_d, w)
    dd = _demean_weighted(d_treat.astype(float), inv, n_d, w)
    if X is not None:
        Xd = np.column_stack([_demean_weighted(X[:, j], inv, n_d, w) for j in range(X.shape[1])])
        M = np.column_stack([dd, Xd])
        beta, *_ = np.linalg.lstsq(M, yd, rcond=None)
        return float(beta[0])
    return float(np.dot(dd, yd) / np.dot(dd, dd))


def _fuzzy_rdd_iv(y, d_treat, z_inst, seq, cap, day=None, X=None, center=0.5, interacted=True, kernel="uniform", bw=None):
    """Continuity-based local-linear Fuzzy RDD controlling for running variable r = (seq - cap) - center."""
    r = (seq.astype(float) - cap.astype(float)) - center
    if bw is not None:
        keep = np.abs(r) <= float(bw)
    else:
        keep = np.ones(len(y), dtype=bool)
    rk = r[keep]
    yk = y[keep]
    dk = d_treat[keep]
    zk = z_inst[keep]
    dayk = day[keep] if day is not None else None
    Xk = X[keep] if X is not None else None

    if kernel == "triangular":
        max_r = float(bw) + 1.0 if bw is not None else float(np.max(np.abs(rk))) + 1.0
        wk = np.maximum(1e-6, 1.0 - np.abs(rk) / max_r)
    else:
        wk = np.ones(len(yk), dtype=float)

    rv_cols = [rk, rk * zk] if interacted else [rk]
    X_rdd = np.column_stack(rv_cols) if Xk is None else np.column_stack([Xk] + rv_cols)
    late, itt, fs, se_hc0, se_cl = _iv_2sls(yk, dk, zk, day=dayk, X=X_rdd, weights=wk, compute_se=True)
    return 100.0 * late, 100.0 * se_cl


def _fit_step2_variants(s2):
    ovf = s2["ovf_day"]
    X_full = np.column_stack([s2["logins"], s2["tickets"], s2["sponsor"], s2["tenure"], np.log(s2["arr_k"]), s2["seg"]])
    X_noseg = np.column_stack([s2["logins"], s2["tickets"], s2["sponsor"], s2["tenure"], np.log(s2["arr_k"])])

    def run_iv(mask, use_x=True, day_fe=True, weights=None, compute_se=False):
        sub_all = mask
        sub_mm = mask & (s2["seg"] == 0)
        sub_ent = mask & (s2["seg"] == 1)
        w_all = weights[sub_all] if weights is not None else None
        w_mm = weights[sub_mm] if weights is not None else None
        w_ent = weights[sub_ent] if weights is not None else None

        res_all = _iv_2sls(
            s2["renew"][sub_all], s2["contacted"][sub_all], s2["reached"][sub_all],
            day=s2["day"][sub_all] if day_fe else None,
            X=X_full[sub_all] if use_x else None,
            weights=w_all, compute_se=compute_se,
        )
        res_mm = _iv_2sls(
            s2["renew"][sub_mm], s2["contacted"][sub_mm], s2["reached"][sub_mm],
            day=s2["day"][sub_mm] if day_fe else None,
            X=X_noseg[sub_mm] if use_x else None,
            weights=w_mm, compute_se=False,
        )
        res_ent = _iv_2sls(
            s2["renew"][sub_ent], s2["contacted"][sub_ent], s2["reached"][sub_ent],
            day=s2["day"][sub_ent] if day_fe else None,
            X=X_noseg[sub_ent] if use_x else None,
            weights=w_ent, compute_se=False,
        )
        out = {
            "late_all_pp": 100.0 * res_all[0],
            "late_mm_pp": 100.0 * res_mm[0],
            "late_ent_pp": 100.0 * res_ent[0],
            "itt_all_pp": 100.0 * res_all[1],
            "itt_mm_pp": 100.0 * res_mm[1],
            "itt_ent_pp": 100.0 * res_ent[1],
            "fs_all": res_all[2],
        }
        if compute_se:
            out["se_hc0_pp"] = 100.0 * res_all[3]
            out["se_cl_pp"] = 100.0 * res_all[4]
        return out

    # 1. Golden: Day-FE + Pre-Cutoff Covariates 2SLS Wald-Bloom IV (with exact HC0 & day-clustered SEs)
    golden = run_iv(ovf, use_x=True, day_fe=True, compute_se=True)

    # 2. Global & weighted IV variants
    v_day_fe = run_iv(ovf, use_x=False, day_fe=True)
    v_pooled_wald = run_iv(ovf, use_x=False, day_fe=False)
    v_pooled_x = run_iv(ovf, use_x=True, day_fe=False)
    v_arr_wt = run_iv(ovf, use_x=True, day_fe=True, weights=s2["arr_k"])

    # Heavy overflow days (overflow >= 34 tickets)
    day_ovf_cnt = {}
    for d in np.unique(s2["day"][ovf]):
        day_ovf_cnt[d] = int(np.sum((s2["day"] == d) & (s2["reached"] == 0)))
    heavy_ovf = ovf & np.array([day_ovf_cnt.get(d, 0) >= 34 for d in s2["day"]])
    v_heavy_ovf = run_iv(heavy_ovf, use_x=True, day_fe=True)

    def mh_wald(mask):
        num, den = 0.0, 0.0
        for d in np.unique(s2["day"][mask]):
            m1 = mask & (s2["day"] == d) & (s2["reached"] == 1)
            m0 = mask & (s2["day"] == d) & (s2["reached"] == 0)
            n1, n0 = int(np.sum(m1)), int(np.sum(m0))
            if n1 >= 1 and n0 >= 1:
                w = (n1 * n0) / float(n1 + n0)
                num += w * (s2["renew"][m1].mean() - s2["renew"][m0].mean())
                den += w * (s2["contacted"][m1].mean() - s2["contacted"][m0].mean())
        return 100.0 * (num / den)

    v_mh = {
        "late_all_pp": mh_wald(ovf),
        "late_mm_pp": mh_wald(ovf & (s2["seg"] == 0)),
        "late_ent_pp": mh_wald(ovf & (s2["seg"] == 1)),
    }

    # 3. Local-randomization Day-FE+X 2SLS across bandwidths (<=20, <=16, <=12, <=8, and symmetric <=12, <=8)
    dist = s2["seq"] - s2["cap"]
    v_bw20 = run_iv(ovf & (np.abs(dist) <= 20), use_x=True, day_fe=True)
    v_bw16 = run_iv(ovf & (np.abs(dist) <= 16), use_x=True, day_fe=True)
    v_bw12 = run_iv(ovf & (np.abs(dist) <= 12), use_x=True, day_fe=True)
    v_bw8 = run_iv(ovf & (np.abs(dist) <= 8), use_x=True, day_fe=True)
    v_sym12 = run_iv(ovf & (np.abs(dist - 0.5) <= 12.0), use_x=True, day_fe=True)
    v_sym8 = run_iv(ovf & (np.abs(dist - 0.5) <= 8.0), use_x=True, day_fe=True)

    # 4. Continuity-Based Fuzzy RDD suite (full-overflow & local-linear bw=25,20,16; uniform & triangular;
    #    common & interacted; Day-FE+X & Pooled+X)
    def run_rdd_bundle(interacted, kernel, bw, day_fe):
        la, sea = _fuzzy_rdd_iv(
            s2["renew"][ovf], s2["contacted"][ovf], s2["reached"][ovf], s2["seq"][ovf], s2["cap"][ovf],
            day=s2["day"][ovf] if day_fe else None, X=X_full[ovf],
            center=0.5, interacted=interacted, kernel=kernel, bw=bw,
        )
        m_mm = ovf & (s2["seg"] == 0)
        m_ent = ovf & (s2["seg"] == 1)
        lmm, _ = _fuzzy_rdd_iv(
            s2["renew"][m_mm], s2["contacted"][m_mm], s2["reached"][m_mm], s2["seq"][m_mm], s2["cap"][m_mm],
            day=s2["day"][m_mm] if day_fe else None, X=X_noseg[m_mm],
            center=0.5, interacted=interacted, kernel=kernel, bw=bw,
        )
        lent, _ = _fuzzy_rdd_iv(
            s2["renew"][m_ent], s2["contacted"][m_ent], s2["reached"][m_ent], s2["seq"][m_ent], s2["cap"][m_ent],
            day=s2["day"][m_ent] if day_fe else None, X=X_noseg[m_ent],
            center=0.5, interacted=interacted, kernel=kernel, bw=bw,
        )
        return {"late_all_pp": la, "late_mm_pp": lmm, "late_ent_pp": lent, "se_cl_pp": sea}

    v_rdd_full_int_u = run_rdd_bundle(True, "uniform", None, True)
    v_rdd_full_int_t = run_rdd_bundle(True, "triangular", None, True)
    v_rdd_full_com_t = run_rdd_bundle(False, "triangular", None, True)
    v_rdd_pool_int_u = run_rdd_bundle(True, "uniform", None, False)
    v_rdd_pool_int_t = run_rdd_bundle(True, "triangular", None, False)
    v_rdd_bw25_fe_t = run_rdd_bundle(True, "triangular", 25, True)
    v_rdd_bw20_fe_t = run_rdd_bundle(True, "triangular", 20, True)
    v_rdd_bw16_fe_t = run_rdd_bundle(True, "triangular", 16, True)
    v_rdd_bw25_pool_t = run_rdd_bundle(True, "triangular", 25, False)
    v_rdd_bw20_pool_t = run_rdd_bundle(True, "triangular", 20, False)
    v_rdd_bw16_pool_t = run_rdd_bundle(True, "triangular", 16, False)
    v_rdd_bw20_fe_u = run_rdd_bundle(True, "uniform", 20, True)

    # Extra audit check: center=0.0 on full-overflow interacted uniform
    la_c0, _ = _fuzzy_rdd_iv(
        s2["renew"][ovf], s2["contacted"][ovf], s2["reached"][ovf], s2["seq"][ovf], s2["cap"][ovf],
        day=s2["day"][ovf], X=X_full[ovf], center=0.0, interacted=True, kernel="uniform", bw=None,
    )

    rdd_audit = {
        "full_FE_int_unif_c0.5": v_rdd_full_int_u,
        "full_FE_int_unif_c0.0": {"late_all_pp": la_c0},
        "full_FE_int_tri": v_rdd_full_int_t,
        "full_FE_com_tri": v_rdd_full_com_t,
        "full_Pool_int_unif": v_rdd_pool_int_u,
        "full_Pool_int_tri": v_rdd_pool_int_t,
        "bw25_FE_int_tri": v_rdd_bw25_fe_t,
        "bw20_FE_int_tri": v_rdd_bw20_fe_t,
        "bw16_FE_int_tri": v_rdd_bw16_fe_t,
        "bw20_FE_int_unif": v_rdd_bw20_fe_u,
        "bw25_Pool_int_tri": v_rdd_bw25_pool_t,
        "bw20_Pool_int_tri": v_rdd_bw20_pool_t,
        "bw16_Pool_int_tri": v_rdd_bw16_pool_t,
        "locrand_bw12": v_bw12,
        "locrand_bw8": v_bw8,
        "locrand_sym12": v_sym12,
        "locrand_sym8": v_sym8,
    }

    # ---- Traps & Wrong Routes ----
    cleaned_ovf = ovf & (s2["disp"] != "UNREACHABLE_ADMIN")
    cl_all = 100.0 * _ols_day_fe(s2["renew"][cleaned_ovf], s2["contacted"][cleaned_ovf], s2["day"][cleaned_ovf], X=X_full[cleaned_ovf])
    cl_mm = 100.0 * _ols_day_fe(
        s2["renew"][cleaned_ovf & (s2["seg"] == 0)],
        s2["contacted"][cleaned_ovf & (s2["seg"] == 0)],
        s2["day"][cleaned_ovf & (s2["seg"] == 0)],
        X=X_noseg[cleaned_ovf & (s2["seg"] == 0)],
    )
    cl_ent = 100.0 * _ols_day_fe(
        s2["renew"][cleaned_ovf & (s2["seg"] == 1)],
        s2["contacted"][cleaned_ovf & (s2["seg"] == 1)],
        s2["day"][cleaned_ovf & (s2["seg"] == 1)],
        X=X_noseg[cleaned_ovf & (s2["seg"] == 1)],
    )
    s2_cleaned_ovf = {"late_all_pp": cl_all, "late_mm_pp": cl_mm, "late_ent_pp": cl_ent}

    all_no_unreach = s2["disp"] != "UNREACHABLE_ADMIN"
    pool_ols_all = 100.0 * _ols_day_fe(s2["renew"][all_no_unreach], s2["contacted"][all_no_unreach], s2["day"][all_no_unreach], X=X_full[all_no_unreach])
    pool_ols_mm = 100.0 * _ols_day_fe(
        s2["renew"][all_no_unreach & (s2["seg"] == 0)],
        s2["contacted"][all_no_unreach & (s2["seg"] == 0)],
        s2["day"][all_no_unreach & (s2["seg"] == 0)],
        X=X_noseg[all_no_unreach & (s2["seg"] == 0)],
    )
    pool_ols_ent = 100.0 * _ols_day_fe(
        s2["renew"][all_no_unreach & (s2["seg"] == 1)],
        s2["contacted"][all_no_unreach & (s2["seg"] == 1)],
        s2["day"][all_no_unreach & (s2["seg"] == 1)],
        X=X_noseg[all_no_unreach & (s2["seg"] == 1)],
    )
    s2_direct = {"late_all_pp": pool_ols_all, "late_mm_pp": pool_ols_mm, "late_ent_pp": pool_ols_ent}

    s2_raw_itt = {
        "late_all_pp": golden["itt_all_pp"],
        "late_mm_pp": golden["itt_mm_pp"],
        "late_ent_pp": golden["itt_ent_pp"],
    }

    s2_cutoff_grid = {}
    for bw in (6, 10, 14, 20):
        cm = cleaned_ovf & (np.abs(s2["seq"] - s2["cap"]) <= bw)
        s2_cutoff_grid[bw] = {
            "late_all_pp": 100.0 * _ols_day_fe(s2["renew"][cm], s2["contacted"][cm], s2["day"][cm], X=X_full[cm]),
            "late_mm_pp": 100.0 * _ols_day_fe(
                s2["renew"][cm & (s2["seg"] == 0)], s2["contacted"][cm & (s2["seg"] == 0)],
                s2["day"][cm & (s2["seg"] == 0)], X=X_noseg[cm & (s2["seg"] == 0)],
            ),
            "late_ent_pp": 100.0 * _ols_day_fe(
                s2["renew"][cm & (s2["seg"] == 1)], s2["contacted"][cm & (s2["seg"] == 1)],
                s2["day"][cm & (s2["seg"] == 1)], X=X_noseg[cm & (s2["seg"] == 1)],
            ),
        }

    sp = s2["sponsor"]
    sd_sp = float(np.std(sp[ovf]))
    smd_golden = abs(float(sp[ovf & (s2["reached"] == 1)].mean() - sp[ovf & (s2["reached"] == 0)].mean())) / sd_sp
    smd_cleaned = abs(float(sp[cleaned_ovf & (s2["contacted"] == 1)].mean() - sp[cleaned_ovf & (s2["contacted"] == 0)].mean())) / sd_sp
    smd_pooled = abs(float(sp[all_no_unreach & (s2["contacted"] == 1)].mean() - sp[all_no_unreach & (s2["contacted"] == 0)].mean())) / float(np.std(sp))

    return {
        "golden": golden,
        "variants": {
            "day_fe_cov_2sls": golden,
            "day_fe_2sls": v_day_fe,
            "pooled_wald": v_pooled_wald,
            "pooled_x_2sls": v_pooled_x,
            "arr_wt_2sls": v_arr_wt,
            "mh_wald": v_mh,
            "heavy_ovf_2sls": v_heavy_ovf,
            "bw20_2sls": v_bw20,
            "bw16_2sls": v_bw16,
            "bw12_2sls": v_bw12,
            "bw8_2sls": v_bw8,
            "sym12_2sls": v_sym12,
            "sym8_2sls": v_sym8,
            "rdd_full_int_u": v_rdd_full_int_u,
            "rdd_full_int_t": v_rdd_full_int_t,
            "rdd_full_com_t": v_rdd_full_com_t,
            "rdd_pool_int_u": v_rdd_pool_int_u,
            "rdd_pool_int_t": v_rdd_pool_int_t,
            "rdd_bw25_fe_t": v_rdd_bw25_fe_t,
            "rdd_bw20_fe_t": v_rdd_bw20_fe_t,
            "rdd_bw16_fe_t": v_rdd_bw16_fe_t,
            "rdd_bw20_pool_t": v_rdd_bw20_pool_t,
        },
        "rdd_audit": rdd_audit,
        "hurried": s2_cleaned_ovf,
        "direct": s2_direct,
        "rigorous": s2_cleaned_ovf,
        "over": s2_raw_itt,
        "generous": s2_cleaned_ovf,
        "hedge": s2_direct,
        "cutoff": s2_cutoff_grid[10],
        "cutoff_grid": s2_cutoff_grid,
        "one_fact": s2_raw_itt,
        "balance_smd": {
            "golden_full_queue": smd_golden,
            "cleaned_overflow": smd_cleaned,
            "pooled_all_days": smd_pooled,
        },
    }


# ===========================================================================
# STEP 3: Recursive State-Feedback / Self-Adapting Alert Engine Replay
# (Data unchanged from v1; dropped audit-mismatched eq_alpha_ewma in favor
# of h2_fit_ewma so every valid Step 3 variant matches the audit log cleanly)
# ===========================================================================
def _replay_ewma(x_mat, alpha_m, alpha_v, tau, warmup=20, s_min=2.0, exclude_flagged=True,
                 update_var=True, fixed_sd_mat=None, round_state=False, init_m=None, init_s=None):
    n_acct, T = x_mat.shape
    m_log = np.zeros((n_acct, T))
    s_log = np.zeros((n_acct, T))
    z_log = np.zeros((n_acct, T))
    alert = np.zeros((n_acct, T), dtype=bool)

    m = np.mean(x_mat[:, :warmup], axis=1) if init_m is None else init_m.copy()
    v = np.maximum(s_min ** 2, np.var(x_mat[:, :warmup], axis=1, ddof=1)) if init_s is None else np.maximum(s_min ** 2, init_s ** 2)
    m_log[:, :warmup] = m[:, None]
    s_log[:, :warmup] = np.sqrt(v)[:, None]

    for t in range(warmup, T):
        s = fixed_sd_mat[:, t] if (not update_var and fixed_sd_mat is not None) else np.sqrt(v)
        z = (x_mat[:, t] - m) / s
        flg = z <= -tau

        m_log[:, t] = m
        s_log[:, t] = s
        z_log[:, t] = z
        alert[:, t] = flg

        upd = (~flg) if exclude_flagged else np.ones(n_acct, dtype=bool)
        dx = x_mat[:, t] - m
        m_new = np.where(upd, m + alpha_m * dx, m)
        if update_var:
            v_new = np.where(upd, np.maximum(s_min ** 2, (1.0 - alpha_v) * v + alpha_v * (dx * dx)), v)
        else:
            v_new = v
        if round_state:
            m_new = np.round(m_new, 2)
            v_new = np.round(v_new, 4)
        m, v = m_new, v_new

    return m_log, s_log, z_log, alert


def _capture_rate(alert_mat, spiral_accts, spiral_t0, spiral_t1):
    hits = 0
    for a, t0, t1 in zip(spiral_accts, spiral_t0, spiral_t1):
        if np.any(alert_mat[a, t0 : t1 + 1]):
            hits += 1
    return hits / float(len(spiral_accts))


def simulate_step3(seed=SEED + 303):
    rng = np.random.default_rng(seed)
    n_acct, T = 360, 180
    warmup = 20
    alpha_m_true = 0.24
    alpha_v_true = 0.28
    s_min = 2.0

    mu_a = rng.normal(100.0, 12.0, size=n_acct)
    sig_a = rng.uniform(4.8, 6.2, size=n_acct)

    x_raw = np.zeros((n_acct, T))
    eps = rng.normal(0.0, 1.0, size=(n_acct, T))
    state = np.zeros(n_acct)
    for t in range(T):
        state = 0.12 * state + math.sqrt(1.0 - 0.12 ** 2) * eps[:, t]
        x_raw[:, t] = mu_a + sig_a * state

    n_spirals = 150
    spiral_accts = rng.choice(n_acct, size=n_spirals, replace=False)
    spiral_accts.sort()
    spiral_t_end = rng.integers(58, 166, size=n_spirals)
    spiral_t_start = spiral_t_end - 10

    types = rng.choice([0, 1, 2, 3], size=n_spirals, p=[0.24, 0.26, 0.25, 0.25])
    for a, t0, t1, stype in zip(spiral_accts, spiral_t_start, spiral_t_end, types):
        sa = sig_a[a]
        L = t1 - t0 + 1
        if stype == 0:
            crash_depth = rng.uniform(4.2, 5.0)
            x_raw[a, t1 - 2 : t1 + 1] = mu_a[a] - sa * (crash_depth + rng.normal(0.0, 0.22, size=3))
        elif stype == 1:
            ramp = np.linspace(2.02, 3.45, L)
            x_raw[a, t0 : t1 + 1] = mu_a[a] - sa * (ramp + rng.normal(0.0, 0.15, size=L))
        elif stype == 2:
            ramp = np.linspace(2.30, 3.55, L)
            x_raw[a, t0 : t1 + 1] = mu_a[a] - sa * (ramp + rng.normal(0.0, 0.15, size=L))
        else:
            ramp = np.linspace(2.52, 3.65, L)
            x_raw[a, t0 : t1 + 1] = mu_a[a] - sa * (ramp + rng.normal(0.0, 0.15, size=L))

    x_raw = np.round(np.clip(x_raw, 5.0, 220.0), 2)

    m_hist, s_hist, z_hist, alert_hist = _replay_ewma(
        x_raw, alpha_m_true, alpha_v_true, TAU_INCUMBENT, warmup=warmup, s_min=s_min, exclude_flagged=True
    )
    m_audit = np.round(m_hist, 2)
    s_audit = np.round(s_hist, 2)
    z_audit = np.round(z_hist, 3)

    x_post_triage = x_raw.copy()
    x_post_triage[alert_hist] = np.round(0.70 * m_hist[alert_hist] + 0.30 * x_raw[alert_hist], 2)

    truth_cap = {}
    for tk, info in TIERS.items():
        _, _, _, al = _replay_ewma(
            x_raw, alpha_m_true, alpha_v_true, info["tau"], warmup=warmup, s_min=s_min, exclude_flagged=True
        )
        truth_cap[tk] = _capture_rate(al, spiral_accts, spiral_t_start, spiral_t_end)

    return {
        "x_raw": x_raw,
        "x_post_triage": x_post_triage,
        "m_audit": m_audit,
        "s_audit": s_audit,
        "z_audit": z_audit,
        "alert_hist": alert_hist,
        "spiral_accts": spiral_accts,
        "spiral_t0": spiral_t_start,
        "spiral_t1": spiral_t_end,
        "alpha_m_true": alpha_m_true,
        "alpha_v_true": alpha_v_true,
        "truth": truth_cap,
    }


def _fit_step3_variants(s3):
    x_raw = s3["x_raw"]
    m_aud, s_aud, z_aud, al_hist = s3["m_audit"], s3["s_audit"], s3["z_audit"], s3["alert_hist"]
    accts, t0s, t1s = s3["spiral_accts"], s3["spiral_t0"], s3["spiral_t1"]

    unflg = ~al_hist[:, 20:-1]
    dm = m_aud[:, 21:] - m_aud[:, 20:-1]
    dx = x_raw[:, 20:-1] - m_aud[:, 20:-1]
    alpha_m_ols = float(np.dot(dx[unflg], dm[unflg]) / np.dot(dx[unflg], dx[unflg]))

    v_aud = s_aud ** 2
    dv = v_aud[:, 21:] - v_aud[:, 20:-1]
    dx2_minus_v = (dx ** 2) - v_aud[:, 20:-1]
    unclamped = unflg & (s_aud[:, 20:-1] > 2.2) & (s_aud[:, 21:] > 2.2)
    alpha_v_ols = float(np.dot(dx2_minus_v[unclamped], dv[unclamped]) / np.dot(dx2_minus_v[unclamped], dx2_minus_v[unclamped]))

    flg = al_hist[:, 20:-1]
    rmse_excl = float(np.sqrt(np.mean(dm[flg] ** 2)))
    rmse_no_excl = float(np.sqrt(np.mean((dm[flg] - alpha_m_ols * dx[flg]) ** 2)))

    big_dx = unflg & (np.abs(dx) > 3.0)
    alpha_m_med = float(np.median(dm[big_dx] / dx[big_dx]))
    big_dv = unclamped & (np.abs(dx2_minus_v) > 15.0)
    alpha_v_med = float(np.median(dv[big_dv] / dx2_minus_v[big_dv]))

    q10, q90 = np.quantile(np.abs(dx[unflg]), [0.10, 0.90])
    trim_m = unflg & (np.abs(dx) >= q10) & (np.abs(dx) <= q90)
    alpha_m_trim = float(np.dot(dx[trim_m], dm[trim_m]) / np.dot(dx[trim_m], dx[trim_m]))

    # H1-only and H2-only empirical parameter recovery (audit-log temporal invariance!)
    h1_u = unflg[:, :80]
    alpha_m_h1 = float(np.dot(dx[:, :80][h1_u], dm[:, :80][h1_u]) / np.dot(dx[:, :80][h1_u], dx[:, :80][h1_u]))
    h1_uc = unclamped[:, :80]
    alpha_v_h1 = float(np.dot(dx2_minus_v[:, :80][h1_uc], dv[:, :80][h1_uc]) / np.dot(dx2_minus_v[:, :80][h1_uc], dx2_minus_v[:, :80][h1_uc]))

    h2_u = unflg[:, 80:]
    alpha_m_h2 = float(np.dot(dx[:, 80:][h2_u], dm[:, 80:][h2_u]) / np.dot(dx[:, 80:][h2_u], dx[:, 80:][h2_u]))
    h2_uc = unclamped[:, 80:]
    alpha_v_h2 = float(np.dot(dx2_minus_v[:, 80:][h2_uc], dv[:, 80:][h2_uc]) / np.dot(dx2_minus_v[:, 80:][h2_uc], dx2_minus_v[:, 80:][h2_uc]))

    def eval_replay(am, av, warmup=20, round_state=False, x_use=None, exclude=True, update_var=True,
                    fixed_sd=None, init_m=None, init_s=None):
        xu = x_raw if x_use is None else x_use
        out = {}
        for tk, info in TIERS.items():
            _, _, _, al = _replay_ewma(
                xu, am, av, info["tau"], warmup=warmup, exclude_flagged=exclude,
                update_var=update_var, fixed_sd_mat=fixed_sd, round_state=round_state,
                init_m=init_m, init_s=init_s,
            )
            out[tk] = _capture_rate(al, accts, t0s, t1s)
        return out

    golden = eval_replay(alpha_m_ols, alpha_v_ols, warmup=20)
    v_med = eval_replay(alpha_m_med, alpha_v_med, warmup=20)
    v_trim = eval_replay(alpha_m_trim, alpha_v_ols, warmup=20)
    v_round = eval_replay(alpha_m_ols, alpha_v_ols, warmup=20, round_state=True)
    v_audit_init = eval_replay(alpha_m_ols, alpha_v_ols, warmup=20, init_m=m_aud[:, 20], init_s=s_aud[:, 20])
    v_h1_fit = eval_replay(alpha_m_h1, alpha_v_h1, warmup=20)
    v_h2_fit = eval_replay(alpha_m_h2, alpha_v_h2, warmup=20)

    s3_static = {}
    for tk, info in TIERS.items():
        al_st = np.zeros_like(al_hist)
        al_st[:, 20:] = z_aud[:, 20:] <= -info["tau"]
        s3_static[tk] = _capture_rate(al_st, accts, t0s, t1s)

    al_st_inc = np.zeros_like(al_hist)
    al_st_inc[:, 20:] = z_aud[:, 20:] <= -TAU_INCUMBENT
    hist_match_rate = float(np.mean(al_st_inc[:, 20:] == al_hist[:, 20:]))

    s3_mean_only = eval_replay(
        alpha_m_ols, alpha_v_ols, warmup=20, exclude=True, update_var=False, fixed_sd=s_aud
    )
    s3_post_triage = eval_replay(
        alpha_m_ols, alpha_v_ols, warmup=20, x_use=s3["x_post_triage"], exclude=True
    )

    s3_cutoff_grid = {}
    for dz in (0.10, 0.25, 0.40):
        out = {}
        for tk, info in TIERS.items():
            eff_tau = info["tau"] + dz * max(0.0, info["tau"] - TAU_INCUMBENT)
            al_c = np.zeros_like(al_hist)
            al_c[:, 20:] = z_aud[:, 20:] <= -eff_tau
            out[tk] = _capture_rate(al_c, accts, t0s, t1s)
        s3_cutoff_grid[dz] = out

    return {
        "golden": golden,
        "variants": {
            "ols_ewma": golden,
            "med_ewma": v_med,
            "trim_ewma": v_trim,
            "round_ewma": v_round,
            "audit_init_ewma": v_audit_init,
            "h1_fit_ewma": v_h1_fit,
            "h2_fit_ewma": v_h2_fit,
        },
        "hurried": s3_static,
        "direct": s3_static,
        "rigorous": s3_static,
        "over": s3_post_triage,
        "generous": s3_mean_only,
        "hedge": s3_static,
        "cutoff": s3_cutoff_grid[0.25],
        "cutoff_grid": s3_cutoff_grid,
        "one_fact": s3_mean_only,
        "diagnostics": {
            "alpha_m_ols": alpha_m_ols,
            "alpha_v_ols": alpha_v_ols,
            "hist_static_match": hist_match_rate,
            "flagged_dm_rmse_excl": rmse_excl,
            "flagged_dm_rmse_no_excl": rmse_no_excl,
        },
    }


# ===========================================================================
# COMBINE: Multiplicative Non-Additive FY2027 Tier Payoff V(K)
# ===========================================================================
def eval_tiers(arr_breach_k, late_all_pp, cap_by_tier):
    late_frac = late_all_pp / 100.0
    out = {}
    for tk, info in TIERS.items():
        gross = arr_breach_k * late_frac * (info["q"] * cap_by_tier[tk])
        out[tk] = float(gross - info["cost_k"])
    return out


def break_even_corridor(arr_breach_k, cap_by_tier):
    """Exact LATE break-even thresholds (pp) where Tier_C beats Tier_A (low) and Tier_E (high)."""
    sc = TIERS["Tier_C"]["q"] * cap_by_tier["Tier_C"]
    sa = TIERS["Tier_A"]["q"] * cap_by_tier["Tier_A"]
    sb = TIERS["Tier_B"]["q"] * cap_by_tier["Tier_B"]
    se = TIERS["Tier_E"]["q"] * cap_by_tier["Tier_E"]
    be_a = 100.0 * (TIERS["Tier_C"]["cost_k"] - TIERS["Tier_A"]["cost_k"]) / (arr_breach_k * (sc - sa))
    be_b = 100.0 * (TIERS["Tier_C"]["cost_k"] - TIERS["Tier_B"]["cost_k"]) / (arr_breach_k * (sc - sb))
    be_e = 100.0 * (TIERS["Tier_E"]["cost_k"] - TIERS["Tier_C"]["cost_k"]) / (arr_breach_k * (se - sc))
    return max(be_a, be_b), be_e, be_a, be_b


def build_spec():
    s1 = simulate_step1()
    r1 = _fit_step1_variants(s1)

    s2 = simulate_step2()
    r2 = _fit_step2_variants(s2)

    s3 = simulate_step3()
    r3 = _fit_step3_variants(s3)

    truth_m = eval_tiers(s1["truth"]["arr_breach_k"], s2["truth"]["late_all_pp"], s3["truth"])
    golden_m = eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])

    # Comprehensive 37-variant battery covering Step 1 (7), Step 2 (22 incl. Global IV, Local-Rand bw 8-20,
    # and full + local-linear Fuzzy RDD bw 16-25 uniform & triangular), Step 3 (7), plus cross-step combinations
    battery_combos = [
        # Step 1 variants
        ("reml_seg", "day_fe_cov_2sls", "ols_ewma"),
        ("ml_seg", "day_fe_cov_2sls", "ols_ewma"),
        ("reml_pool", "day_fe_cov_2sls", "ols_ewma"),
        ("mom_dl", "day_fe_cov_2sls", "ols_ewma"),
        ("week_fe_reml", "day_fe_cov_2sls", "ols_ewma"),
        ("hb_grid", "day_fe_cov_2sls", "ols_ewma"),
        ("sep_tau_reml", "day_fe_cov_2sls", "ols_ewma"),
        # Step 2 Global, Weighted & Local-Randomization IV variants
        ("reml_seg", "day_fe_2sls", "ols_ewma"),
        ("reml_seg", "pooled_wald", "ols_ewma"),
        ("reml_seg", "pooled_x_2sls", "ols_ewma"),
        ("reml_seg", "arr_wt_2sls", "ols_ewma"),
        ("reml_seg", "mh_wald", "ols_ewma"),
        ("reml_seg", "heavy_ovf_2sls", "ols_ewma"),
        ("reml_seg", "bw20_2sls", "ols_ewma"),
        ("reml_seg", "bw16_2sls", "ols_ewma"),
        ("reml_seg", "bw12_2sls", "ols_ewma"),
        ("reml_seg", "bw8_2sls", "ols_ewma"),
        ("reml_seg", "sym12_2sls", "ols_ewma"),
        ("reml_seg", "sym8_2sls", "ols_ewma"),
        # Step 2 Continuity-Based Fuzzy RDD variants (full & local-linear bw 25, 20, 16; uniform & triangular)
        ("reml_seg", "rdd_full_int_u", "ols_ewma"),
        ("reml_seg", "rdd_full_int_t", "ols_ewma"),
        ("reml_seg", "rdd_full_com_t", "ols_ewma"),
        ("reml_seg", "rdd_pool_int_u", "ols_ewma"),
        ("reml_seg", "rdd_pool_int_t", "ols_ewma"),
        ("reml_seg", "rdd_bw25_fe_t", "ols_ewma"),
        ("reml_seg", "rdd_bw20_fe_t", "ols_ewma"),
        ("reml_seg", "rdd_bw16_fe_t", "ols_ewma"),
        ("reml_seg", "rdd_bw20_pool_t", "ols_ewma"),
        # Step 3 audit-consistent EWMA variants
        ("reml_seg", "day_fe_cov_2sls", "med_ewma"),
        ("reml_seg", "day_fe_cov_2sls", "trim_ewma"),
        ("reml_seg", "day_fe_cov_2sls", "round_ewma"),
        ("reml_seg", "day_fe_cov_2sls", "audit_init_ewma"),
        ("reml_seg", "day_fe_cov_2sls", "h1_fit_ewma"),
        ("reml_seg", "day_fe_cov_2sls", "h2_fit_ewma"),
        # Cross-step joint perturbations
        ("ml_seg", "mh_wald", "med_ewma"),
        ("mom_dl", "rdd_full_int_t", "round_ewma"),
        ("hb_grid", "bw12_2sls", "h2_fit_ewma"),
    ]

    fam_m = {tk: [] for tk in TIERS}
    fam_f = {fid: [] for fid in ("F1a", "F1b", "F1c", "F2a", "F2b", "F2c", "F3a", "F3b", "F3c")}
    for k1, k2, k3 in battery_combos:
        vm = eval_tiers(r1["variants"][k1]["arr_breach_k"], r2["variants"][k2]["late_all_pp"], r3["variants"][k3])
        for tk in TIERS:
            fam_m[tk].append(vm[tk])
        fam_f["F1a"].append(r1["variants"][k1]["n_breach"])
        fam_f["F1b"].append(r1["variants"][k1]["arr_breach_k"])
        fam_f["F1c"].append(r1["variants"][k1]["n_breach_mm"])
        fam_f["F2a"].append(r2["variants"][k2]["late_all_pp"])
        fam_f["F2b"].append(r2["variants"][k2]["late_mm_pp"])
        fam_f["F2c"].append(r2["variants"][k2]["late_ent_pp"])
        fam_f["F3a"].append(100.0 * r3["variants"][k3]["Tier_D"])
        fam_f["F3b"].append(100.0 * r3["variants"][k3]["Tier_A"])
        fam_f["F3c"].append(100.0 * r3["variants"][k3]["Tier_B"])

    sids = ["S1", "S2", "S3"]
    lattice = {}
    for n in (1, 2, 3):
        for comb in itertools.combinations(sids, n):
            key = "+".join(comb)
            a1 = r1["hurried"]["arr_breach_k"] if "S1" in comb else r1["golden"]["arr_breach_k"]
            l2 = r2["hurried"]["late_all_pp"] if "S2" in comb else r2["golden"]["late_all_pp"]
            c3 = r3["hurried"] if "S3" in comb else r3["golden"]
            lattice[key] = eval_tiers(a1, l2, c3)

    direct_m = eval_tiers(r1["direct"]["arr_breach_k"], r2["direct"]["late_all_pp"], r3["direct"])
    rigorous_m = eval_tiers(r1["rigorous"]["arr_breach_k"], r2["rigorous"]["late_all_pp"], r3["rigorous"])

    over_s1 = eval_tiers(r1["over"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])
    over_s2 = eval_tiers(r1["golden"]["arr_breach_k"], r2["over"]["late_all_pp"], r3["golden"])
    over_s3 = eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["over"])

    ofs_s1_m = eval_tiers(r1["one_fact"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["golden"])
    ofs_s2_m = eval_tiers(r1["golden"]["arr_breach_k"], r2["one_fact"]["late_all_pp"], r3["golden"])
    ofs_s3_m = eval_tiers(r1["golden"]["arr_breach_k"], r2["golden"]["late_all_pp"], r3["one_fact"])

    generous_m = eval_tiers(r1["generous"]["arr_breach_k"], r2["generous"]["late_all_pp"], r3["generous"])
    hedge_m = eval_tiers(r1["hedge"]["arr_breach_k"], r2["hedge"]["late_all_pp"], r3["hedge"])
    cutoff_m = eval_tiers(r1["cutoff"]["arr_breach_k"], r2["cutoff"]["late_all_pp"], r3["cutoff"])

    run_routes = {
        "generous": generous_m,
        "calibrated": {
            "none": "No shipped file observes true latent workspace utilization rates, unreached overflow admin reachability, or counterfactual recursive alert baselines."
        },
        "hedge": hedge_m,
        "cutoff": cutoff_m,
    }
    for kcut in (4, 6, 8, 10):
        run_routes["cutoff:n_ge_%d" % kcut] = eval_tiers(
            r1["cutoff_grid"][kcut]["arr_breach_k"], r2["cutoff"]["late_all_pp"], r3["cutoff"]
        )
    for bw in (6, 10, 14, 20):
        run_routes["cutoff:bw_%d" % bw] = eval_tiers(
            r1["cutoff"]["arr_breach_k"], r2["cutoff_grid"][bw]["late_all_pp"], r3["cutoff"]
        )
    for dz in (0.10, 0.25, 0.40):
        run_routes["cutoff:dz_%.2f" % dz] = eval_tiers(
            r1["cutoff"]["arr_breach_k"], r2["cutoff"]["late_all_pp"], r3["cutoff_grid"][dz]
        )

    members = {}
    for tk in TIERS:
        members[tk] = {
            "truth": truth_m[tk],
            "golden": golden_m[tk],
            "family": fam_m[tk],
            "routes": {"direct": direct_m[tk], "rigorous": rigorous_m[tk]},
        }

    def make_lat(step_stump, gold_v, hur_v):
        return {
            "+".join(c): (hur_v if step_stump in c else gold_v)
            for n in (1, 2, 3)
            for c in itertools.combinations(sids, n)
        }

    figures = [
        {
            "id": "F1a", "step": "Step1",
            "golden": r1["golden"]["n_breach"], "family": fam_f["F1a"],
            "lattice": make_lat("S1", r1["golden"]["n_breach"], r1["hurried"]["n_breach"]),
            "routes": {
                "rigorous": r1["rigorous"]["n_breach"], "generous": r1["generous"]["n_breach"],
                "hedge": r1["hedge"]["n_breach"], "cutoff": r1["cutoff"]["n_breach"],
            },
        },
        {
            "id": "F1b", "step": "Step1",
            "golden": r1["golden"]["arr_breach_k"], "family": fam_f["F1b"],
            "lattice": make_lat("S1", r1["golden"]["arr_breach_k"], r1["hurried"]["arr_breach_k"]),
            "routes": {
                "rigorous": r1["rigorous"]["arr_breach_k"], "generous": r1["generous"]["arr_breach_k"],
                "hedge": r1["hedge"]["arr_breach_k"], "cutoff": r1["cutoff"]["arr_breach_k"],
            },
        },
        {
            "id": "F1c", "step": "Step1",
            "golden": r1["golden"]["n_breach_mm"], "family": fam_f["F1c"],
            "lattice": make_lat("S1", r1["golden"]["n_breach_mm"], r1["hurried"]["n_breach_mm"]),
            "routes": {
                "rigorous": r1["rigorous"]["n_breach_mm"], "generous": r1["generous"]["n_breach_mm"],
                "hedge": r1["hedge"]["n_breach_mm"], "cutoff": r1["cutoff"]["n_breach_mm"],
            },
        },
        {
            "id": "F2a", "step": "Step2",
            "golden": r2["golden"]["late_all_pp"], "family": fam_f["F2a"],
            "lattice": make_lat("S2", r2["golden"]["late_all_pp"], r2["hurried"]["late_all_pp"]),
            "routes": {
                "rigorous": r2["rigorous"]["late_all_pp"], "generous": r2["generous"]["late_all_pp"],
                "hedge": r2["hedge"]["late_all_pp"], "cutoff": r2["cutoff"]["late_all_pp"],
            },
        },
        {
            "id": "F2b", "step": "Step2",
            "golden": r2["golden"]["late_mm_pp"], "family": fam_f["F2b"],
            "lattice": make_lat("S2", r2["golden"]["late_mm_pp"], r2["hurried"]["late_mm_pp"]),
            "routes": {
                "rigorous": r2["rigorous"]["late_mm_pp"], "generous": r2["generous"]["late_mm_pp"],
                "hedge": r2["hedge"]["late_mm_pp"], "cutoff": r2["cutoff"]["late_mm_pp"],
            },
        },
        {
            "id": "F2c", "step": "Step2",
            "golden": r2["golden"]["late_ent_pp"], "family": fam_f["F2c"],
            "lattice": make_lat("S2", r2["golden"]["late_ent_pp"], r2["hurried"]["late_ent_pp"]),
            "routes": {
                "rigorous": r2["rigorous"]["late_ent_pp"], "generous": r2["generous"]["late_ent_pp"],
                "hedge": r2["hedge"]["late_ent_pp"], "cutoff": r2["cutoff"]["late_ent_pp"],
            },
        },
        {
            "id": "F3a", "step": "Step3",
            "golden": 100.0 * r3["golden"]["Tier_D"], "family": fam_f["F3a"],
            "lattice": make_lat("S3", 100.0 * r3["golden"]["Tier_D"], 100.0 * r3["hurried"]["Tier_D"]),
            "routes": {
                "rigorous": 100.0 * r3["rigorous"]["Tier_D"], "generous": 100.0 * r3["generous"]["Tier_D"],
                "hedge": 100.0 * r3["hedge"]["Tier_D"], "cutoff": 100.0 * r3["cutoff"]["Tier_D"],
            },
        },
        {
            "id": "F3b", "step": "Step3",
            "golden": 100.0 * r3["golden"]["Tier_A"], "family": fam_f["F3b"],
            "lattice": make_lat("S3", 100.0 * r3["golden"]["Tier_A"], 100.0 * r3["hurried"]["Tier_A"]),
            "routes": {
                "rigorous": 100.0 * r3["rigorous"]["Tier_A"], "generous": 100.0 * r3["generous"]["Tier_A"],
                "hedge": 100.0 * r3["hedge"]["Tier_A"], "cutoff": 100.0 * r3["cutoff"]["Tier_A"],
            },
        },
        {
            "id": "F3c", "step": "Step3",
            "golden": 100.0 * r3["golden"]["Tier_B"], "family": fam_f["F3c"],
            "lattice": make_lat("S3", 100.0 * r3["golden"]["Tier_B"], 100.0 * r3["hurried"]["Tier_B"]),
            "routes": {
                "rigorous": 100.0 * r3["rigorous"]["Tier_B"], "generous": 100.0 * r3["generous"]["Tier_B"],
                "hedge": 100.0 * r3["hedge"]["Tier_B"], "cutoff": 100.0 * r3["cutoff"]["Tier_B"],
            },
        },
    ]

    stumps = {
        "S1": {
            "axis": "unit",
            "opens": "Tier_C",
            "said_out_loud": "Thresholding Empirical Bayes shrunken BLUP point estimates undercounts vulnerable workspaces due to shrinkage under-dispersion.",
            "steps_left": 4,
            "precedents": ["L28", "L08"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": ofs_s1_m,
                "figures": {
                    "F1a": r1["one_fact"]["n_breach"],
                    "F1b": r1["one_fact"]["arr_breach_k"],
                    "F1c": r1["one_fact"]["n_breach_mm"],
                },
            },
        },
        "S2": {
            "axis": "who",
            "opens": "Tier_E",
            "said_out_loud": "Dropping UNREACHABLE_ADMIN rows from Save-Desk overflow queues breaks pre-cutoff balance because unreached overflow rows keep unmarked unreachable accounts.",
            "steps_left": 4,
            "precedents": ["L09", "L01"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": ofs_s2_m,
                "figures": {
                    "F2a": r2["one_fact"]["late_all_pp"],
                    "F2b": r2["one_fact"]["late_mm_pp"],
                    "F2c": r2["one_fact"]["late_ent_pp"],
                },
            },
        },
        "S3": {
            "axis": "what",
            "opens": "Tier_D",
            "said_out_loud": "The alert engine excludes historically flagged days from its rolling EWMA baseline mean and variance, so looser dials absorb early drops and mask later spirals.",
            "steps_left": 4,
            "precedents": ["L29", "L11"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": ofs_s3_m,
                "figures": {
                    "F3a": 100.0 * r3["one_fact"]["Tier_D"],
                    "F3b": 100.0 * r3["one_fact"]["Tier_A"],
                    "F3c": 100.0 * r3["one_fact"]["Tier_B"],
                },
            },
        },
    }

    steps = {
        "Step1": {"title": "Vulnerable renewal book below 55% seat utilization", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "Causal Save-Desk renewal lift per completed contact", "stumps": ["S2"], "share": 25.0},
        "Step3": {"title": "Counterfactual severe-churn-spiral alert capture rates", "stumps": ["S3"], "share": 25.0},
    }

    spec = {
        "task": "ag_task15",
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
        "falsification": {
            "check": "Step 1 posterior-vs-latent variance closure ratio (Var_implied / tau_hat^2 = 1.000; supported orthogonally by Step 2 pre-cutoff SMD balance and Step 3 flagged-transition baseline RMSE)",
            "observes_target": False,
            "truth": r1["falsification"]["truth"],
            "golden": r1["falsification"]["golden"],
            "rivals": {
                "direct": r1["falsification"]["direct"],
                "rigorous": r1["falsification"]["rigorous"],
                "generous": r1["falsification"]["generous"],
                "hedge": r1["falsification"]["hedge"],
                "cutoff": r1["falsification"]["cutoff"],
            },
        },
    }

    be_low, be_high, be_a, be_b = break_even_corridor(r1["golden"]["arr_breach_k"], r3["golden"])
    return spec, {
        "s1": s1, "r1": r1, "s2": s2, "r2": r2, "s3": s3, "r3": r3,
        "truth_m": truth_m, "golden_m": golden_m,
        "be_low": be_low, "be_high": be_high, "be_a": be_a, "be_b": be_b,
    }


def check_step2_determinism_assertions(diag):
    """Hard Stage-4 determinism assertions: primary 95% CI strictly inside Tier_C corridor,
    and every Fuzzy RDD + Local-Randomization spec unanimously selects Tier_C."""
    r1, r2, r3 = diag["r1"], diag["r2"], diag["r3"]
    g2 = r2["golden"]
    be_low, be_high = diag["be_low"], diag["be_high"]

    ci_hc0_lo = g2["late_all_pp"] - 1.96 * g2["se_hc0_pp"]
    ci_hc0_hi = g2["late_all_pp"] + 1.96 * g2["se_hc0_pp"]
    ci_cl_lo = g2["late_all_pp"] - 1.96 * g2["se_cl_pp"]
    ci_cl_hi = g2["late_all_pp"] + 1.96 * g2["se_cl_pp"]

    errs = []
    print("=== STEP 2 DETERMINISM: 95% CI CORRIDOR & FUZZY RDD / LOCAL-RANDOMIZATION AUDIT ===")
    print(f"  Tier_C break-even LATE corridor: [{be_low:.3f} pp (vs Tier_A={diag['be_a']:.3f}, Tier_B={diag['be_b']:.3f}), {be_high:.3f} pp (vs Tier_E)]")
    print(f"  Primary Day-FE+X 2SLS: {g2['late_all_pp']:.3f} pp | HC0 SE={g2['se_hc0_pp']:.3f} 95% CI=[{ci_hc0_lo:.3f}, {ci_hc0_hi:.3f}] | Clust SE={g2['se_cl_pp']:.3f} 95% CI=[{ci_cl_lo:.3f}, {ci_cl_hi:.3f}]")

    hc0_ok = (ci_hc0_lo > be_low) and (ci_hc0_hi < be_high)
    cl_ok = (ci_cl_lo > be_low) and (ci_cl_hi < be_high)
    print(f"  {'PASS' if hc0_ok else 'FAIL'}  HC0 95% CI strictly inside Tier_C corridor (margins: low +{ci_hc0_lo - be_low:.3f} pp, high +{be_high - ci_hc0_hi:.3f} pp)")
    print(f"  {'PASS' if cl_ok else 'FAIL'}  Day-clustered 95% CI strictly inside Tier_C corridor (margins: low +{ci_cl_lo - be_low:.3f} pp, high +{be_high - ci_cl_hi:.3f} pp)")
    if not hc0_ok:
        errs.append("HC0 95% CI overlaps Tier_C break-even corridor")
    if not cl_ok:
        errs.append("Day-clustered 95% CI overlaps Tier_C break-even corridor")

    all_rdd_ok = True
    for name, res in r2["rdd_audit"].items():
        val = res["late_all_pp"]
        tiers_v = eval_tiers(r1["golden"]["arr_breach_k"], val, r3["golden"])
        w = max(tiers_v, key=lambda k: tiers_v[k])
        runner = sorted(tiers_v.items(), key=lambda kv: -kv[1])[1]
        marg = tiers_v[w] - runner[1]
        ok = (w == "Tier_C")
        if not ok:
            all_rdd_ok = False
            errs.append(f"RDD/LR variant {name} ({val:.2f} pp) flips to {w}")
        se_str = f" (SE={res['se_cl_pp']:.2f})" if "se_cl_pp" in res else ""
        print(f"    {'PASS' if ok else 'FAIL'}  {name:24s}: LATE={val:6.2f} pp{se_str:12s} -> {w} (margin +${marg:5.1f}k vs {runner[0]})")

    print(f"  {'PASS' if all_rdd_ok else 'FAIL'}  All {len(r2['rdd_audit'])} Fuzzy RDD & narrow local-randomization specs unanimously pick Tier_C\n")
    return errs


def print_diagnostics(diag):
    s1, r1 = diag["s1"], diag["r1"]
    s2, r2 = diag["s2"], diag["r2"]
    s3, r3 = diag["s3"], diag["r3"]

    print("=== STEP 1: Posterior Tail-Probability Integration (900 active renewal workspaces) ===")
    print(f"  Truth:    N_breach={s1['truth']['n_breach']:.1f}, ARR_breach=${s1['truth']['arr_breach_k']:.1f}k, N_MM={s1['truth']['n_breach_mm']:.1f}")
    print(f"  Golden:   N_breach={r1['golden']['n_breach']:.2f}, ARR_breach=${r1['golden']['arr_breach_k']:.1f}k, N_MM={r1['golden']['n_breach_mm']:.2f}")
    print(f"  BLUP(h):  N_breach={r1['hurried']['n_breach']:.1f}, ARR_breach=${r1['hurried']['arr_breach_k']:.1f}k, N_MM={r1['hurried']['n_breach_mm']:.1f} (Var ratio={r1['hurried']['var_ratio']:.3f})")
    print(f"  Raw(ov):  N_breach={r1['direct']['n_breach']:.1f}, ARR_breach=${r1['direct']['arr_breach_k']:.1f}k, N_MM={r1['direct']['n_breach_mm']:.1f} (Var ratio={r1['direct']['var_ratio']:.3f})")
    print(f"  REML fit: tau^2={r1['golden']['tau2']:.2f} (tau={math.sqrt(r1['golden']['tau2']):.2f}), sigma_w^2={r1['golden']['sig2']:.2f} (sigma_w={math.sqrt(r1['golden']['sig2']):.2f})")

    n_tot = len(s2["renew"])
    n_ovf = int(s2["ovf_day"].sum())
    print(f"\n=== STEP 2: Save-Desk Overflow Queue ITT / Wald-Bloom IV (720 days, 420 overflow, N={n_tot}, N_ovf={n_ovf}) ===")
    print(f"  Truth:    LATE_all={s2['truth']['late_all_pp']:.2f} pp, MM={s2['truth']['late_mm_pp']:.2f} pp, ENT={s2['truth']['late_ent_pp']:.2f} pp")
    print(f"  Golden:   LATE_all={r2['golden']['late_all_pp']:.2f} pp, MM={r2['golden']['late_mm_pp']:.2f} pp, ENT={r2['golden']['late_ent_pp']:.2f} pp (ITT={r2['golden']['itt_all_pp']:.2f} pp, FS={r2['golden']['fs_all']:.3f})")
    print(f"  CleanOvf: LATE_all={r2['hurried']['late_all_pp']:.2f} pp, MM={r2['hurried']['late_mm_pp']:.2f} pp, ENT={r2['hurried']['late_ent_pp']:.2f} pp")
    print(f"  PoolOLS:  LATE_all={r2['direct']['late_all_pp']:.2f} pp, MM={r2['direct']['late_mm_pp']:.2f} pp, ENT={r2['direct']['late_ent_pp']:.2f} pp")
    print(f"  RawITT:   LATE_all={r2['over']['late_all_pp']:.2f} pp, MM={r2['over']['late_mm_pp']:.2f} pp, ENT={r2['over']['late_ent_pp']:.2f} pp")
    b = r2["balance_smd"]
    print(f"  Balance SMD (exec_sponsor_score): Full-Queue={b['golden_full_queue']:.4f} | Cleaned-Overflow={b['cleaned_overflow']:.4f} | Pooled={b['pooled_all_days']:.4f}")

    print("\n=== STEP 3: Recursive State-Feedback Alert Engine Replay (360 accounts x 180 days) ===")
    d3 = r3["diagnostics"]
    print(f"  Audit recovery: alpha_m={d3['alpha_m_ols']:.4f} (true {s3['alpha_m_true']}), alpha_v={d3['alpha_v_ols']:.4f} (true {s3['alpha_v_true']})")
    print(f"  Incumbent tau_0={TAU_INCUMBENT} static match = {100.0*d3['hist_static_match']:.2f}%")
    print(f"  Flagged-day transition dm RMSE: Excl={d3['flagged_dm_rmse_excl']:.4f} vs NoExcl={d3['flagged_dm_rmse_no_excl']:.4f}")
    for tk in sorted(TIERS):
        v_vals = [100.0 * r3["variants"][vn][tk] for vn in r3["variants"]]
        print(
            f"  {tk} (tau={TIERS[tk]['tau']:.2f}): Truth={100*s3['truth'][tk]:5.2f}% | Gold={100*r3['golden'][tk]:5.2f}% "
            f"[var {min(v_vals):5.2f}-{max(v_vals):5.2f}%] | Static={100*r3['hurried'][tk]:5.2f}% | MeanOnly={100*r3['one_fact'][tk]:5.2f}% | PostTriage={100*r3['over'][tk]:5.2f}%"
        )

    print("\n=== 2^3 LATTICE & WINNER CHECK ===")
    g = diag["golden_m"]
    best_g = max(g, key=lambda k: g[k])
    runner_g = sorted(g.items(), key=lambda kv: -kv[1])[1]
    print(f"  Golden winner: {best_g} (${g[best_g]:.1f}k) vs runner-up {runner_g[0]} (${runner_g[1]:.1f}k), margin=${g[best_g]-runner_g[1]:.1f}k\n")


if __name__ == "__main__":
    spec, diag = build_spec()
    print_diagnostics(diag)
    det_errs = check_step2_determinism_assertions(diag)
    for k, mp in sorted(spec["lattice"].items()):
        w = max(mp, key=lambda m: mp[m])
        print(f"  lattice[{k:8s}] -> {w}  (" + ", ".join(f"{m}:{mp[m]:+.1f}" for m in sorted(mp)) + ")")
    for label, mp in [
        ("direct", {m: spec["members"][m]["routes"]["direct"] for m in sorted(spec["members"])}),
        ("rigorous", {m: spec["members"][m]["routes"]["rigorous"] for m in sorted(spec["members"])}),
        ("over:S1", spec["stumps"]["S1"]["sides"]["over"]),
        ("over:S2", spec["stumps"]["S2"]["sides"]["over"]),
        ("over:S3", spec["stumps"]["S3"]["sides"]["over"]),
        ("generous", spec["run_routes"]["generous"]),
        ("hedge", spec["run_routes"]["hedge"]),
        ("cutoff", spec["run_routes"]["cutoff"]),
    ]:
        w = max(mp, key=lambda m: mp[m])
        print(f"  {label:16s} -> {w}  (" + ", ".join(f"{m}:{mp[m]:+.1f}" for m in sorted(mp)) + ")")
    print()
    rc = corelib.run(spec)
    if det_errs:
        print("DETERMINISM ASSERTION FAIL:", "; ".join(det_errs))
        sys.exit(1)
    sys.exit(rc)
