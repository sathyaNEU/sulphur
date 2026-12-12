#!/usr/bin/env python3
"""task38/generator/core.py: CoralPay Instant Clearing Pty Ltd FY2027/28 NPP Real-Time AML
Monitoring Rule Selection (Australia, AUD millions, Sydney & Melbourne).

Proves the Level 5 core (three strictly independent ALL-HARD open-lesson steps at
25/25/25 + 15 REC + 10 IF) on seeded observation-process arrays before any pack is cut:
  - Step 1 (S1, axis=what, lesson=state_dependent_observation_intensity): Projected FY2027/28
    unmitigated persistent mule-wallet illicit outflows (AUD M) across CoralPay's four candidate
    rules (Keep Current, Rule A, Rule B, Rule C) via exact 4-parameter 2-state continuous-time
    Markov-Modulated Poisson Process (MMPP) MLE on event-triggered pKYC reviews across four NPP
    wallet rails (payid_p2p, qr_merchant, outbound_remit, gig_payout). Defeats raw review shares,
    full-window forward-fill LOCF, midpoint LOCF, inverse-gap weighting, and non-informative CTMC.
  - Step 2 (S2, axis=unit, lesson=noisy_label_information): Projected FY2027/28 unmitigated
    real-time scam/ATO ML detector leakage (AUD M) across the four candidate rules' retrained
    labelled pools. Recovers each feed's symmetric label flip rate e_f from unlabelled within- and
    cross-feed dual-reviewer concordance (p_disagree = 2 e (1 - e); zero checked ground-truth
    calibration table) and maps effective training information N_eff = sum(N_f * (1 - 2 e_f)^2)
    through CoralPay's historical retraining learning curve. Defeats nonlinear curve fits on raw
    label count N, accuracy-weighted N*(1 - e), raw concordance N*p_agree, and linear signal N*(1 - 2e).
  - Step 3 (S3, axis=when, lesson=propagation_source_vs_victim): Projected FY2027/28 multi-hop
    NPP instant-rail mule-cascade outflows (AUD M) remaining under each candidate rule's real-time
    entry circuit breakers. Fan-in cash-out amplification makes downstream victim rails
    (qr_merchant, payid_p2p) show the largest gross AUD spike and highest peak hour-of-week z-score,
    while earliest sustained onset against each rail's own hour-of-week load baseline identifies
    the true originating rail (predominantly outbound_remit and gig_payout) 4 to 8 minutes before
    downstream fan-in. Defeats primary-alert attribution, peak z-score attribution, high-z cutoffs,
    and 24/7 unadjusted onset thresholds.

Combine (15 pts REC): Sum the three disjoint annual unmitigated outflow layers (L1 + L2 + L3, AUD M)
for each of the four disruption-ordered candidate rules (Keep Current, Rule A, Rule B, Rule C) and
select the least-disruptive rule strictly below CoralPay's FY2027/28 AUD safeguarding ceiling
(AUD 44.00 M).
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "..", ".claude", "skills", "stumping",
    ),
)
import corelib  # noqa: E402

SEED = 3802
CEILING_AUD_M = 50.00

# Four Australian NPP digital wallet product rails (non-regional, non-hyphenated)
RAILS = ["payid_p2p", "qr_merchant", "outbound_remit", "gig_payout"]

# Four FY2027/28 candidate monitoring rules in strictly ascending operational disruption order
RULES = ["Keep Current", "Rule A", "Rule B", "Rule C"]

# ==============================================================================
# STEP 1 (S1): Persistent Mule-Wallet Occupancy (2-State Continuous-Time MMPP)
# Historical window: FY2024/25 to FY2026/27 (1 Jul 2024 to 30 Jun 2027, T = 3.0 yr)
# ==============================================================================
T_S1 = 3.0
N_WALLETS_HIST = 5000

S1_RAIL_PARAMS = {
    # rail: q01 (clean->mule/yr), q10 (mule->clean/yr), nu0 (rev/yr clean), nu1 (rev/yr mule),
    #       w_fy28 (projected active monitored wallets), flow_m (AUD M per active mule-wallet-year)
    "payid_p2p": {"q01": 0.46, "q10": 4.14, "nu0": 1.20, "nu1": 3.40, "w_fy28": 3800, "flow_m": 0.0135},
    "qr_merchant": {"q01": 0.42, "q10": 3.98, "nu0": 1.10, "nu1": 4.90, "w_fy28": 4200, "flow_m": 0.0150},
    "outbound_remit": {"q01": 1.32, "q10": 3.18, "nu0": 2.95, "nu1": 0.62, "w_fy28": 3400, "flow_m": 0.0155},
    "gig_payout": {"q01": 1.05, "q10": 3.15, "nu0": 2.60, "nu1": 0.72, "w_fy28": 3200, "flow_m": 0.0135},
}

# Rule-specific FY2027/28 persistent-wallet velocity cap mitigation fractions per rail
# (filed in npp_rule_catalogue_fy28.json; residual unmitigated share = 1 - cap_reduction)
S1_CAP_REDUCTION = {
    "Keep Current": {"payid_p2p": 0.42, "qr_merchant": 0.40, "outbound_remit": 0.70, "gig_payout": 0.66},
    "Rule A": {"payid_p2p": 0.86, "qr_merchant": 0.88, "outbound_remit": 0.18, "gig_payout": 0.18},
    "Rule B": {"payid_p2p": 0.22, "qr_merchant": 0.18, "outbound_remit": 0.74, "gig_payout": 0.70},
    "Rule C": {"payid_p2p": 0.78, "qr_merchant": 0.80, "outbound_remit": 0.80, "gig_payout": 0.78},
}

# ==============================================================================
# STEP 2 (S2): Real-Time Scam/ATO ML Detector Leakage (Noisy Label Information)
# 5 labelling feeds: 3 historical feeds used in FY25-FY27 retraining cycles, plus
# 2 newly proposed FY27/28 feeds audited in unlabelled dual-reviewer concordance only.
# ==============================================================================
FEEDS = [
    "feed_partner_bank",
    "feed_legacy_ops",
    "feed_branch_escalations",
    "feed_crowd_report",
    "feed_forensic_desk",
]
HIST_FEEDS = ["feed_partner_bank", "feed_legacy_ops", "feed_branch_escalations"]

S2_FEED_NOISE = {
    "feed_partner_bank": 0.11,        # s = 0.78, s^2 = 0.6084
    "feed_legacy_ops": 0.26,          # s = 0.48, s^2 = 0.2304
    "feed_branch_escalations": 0.34,  # s = 0.32, s^2 = 0.1024
    "feed_crowd_report": 0.42,        # s = 0.16, s^2 = 0.0256 (high volume, near chance)
    "feed_forensic_desk": 0.04,       # s = 0.92, s^2 = 0.8464 (small volume, very clean)
}

# True FY2027/28 gross baseline scam/ATO exposure (AUD M) before ML detector interception
G_SCAM_FY28_AUD_M = 60.0
# True detector miss-rate learning curve: miss(N_eff) = L_FLOOR + A_DROP / (1.0 + N_eff / K_HALF)
S2_TRUE_CURVE = {"L_floor": 0.115, "A_drop": 0.580, "K_half": 16000.0}

# Candidate rule FY2027/28 retraining pool compositions (raw labelled records per feed)
S2_RULE_POOLS = {
    "Keep Current": {"feed_partner_bank": 10000, "feed_legacy_ops": 42000, "feed_branch_escalations": 36000},
    "Rule A": {"feed_crowd_report": 145000, "feed_partner_bank": 11000, "feed_legacy_ops": 28000},
    "Rule B": {"feed_forensic_desk": 22500, "feed_partner_bank": 9000},
    "Rule C": {"feed_forensic_desk": 58000, "feed_partner_bank": 26000},
}

# ==============================================================================
# STEP 3 (S3): Multi-Hop NPP Mule-Cascade Outflows (Propagation Source vs Victim)
# 240 historical cascades over FY25-FY27 (3.0 yr), 60-min windows + hour-of-week baseline
# ==============================================================================
T_S3 = 3.0
N_CASCADES = 240
WIN_MINUTES = 60

# True originating-rail cascade shares and FY2027/28 volume growth multipliers
S3_ORIG_PROBS = {
    "payid_p2p": 0.10,
    "qr_merchant": 0.08,
    "outbound_remit": 0.45,
    "gig_payout": 0.37,
}
# Mean net external illicit AUD (M) lost per historical cascade (independent of origin rail)
S3_MEAN_CASCADE_AUD_M = 0.275
S3_GROWTH_FY28 = {
    "payid_p2p": 1.12,
    "qr_merchant": 1.10,
    "outbound_remit": 1.18,
    "gig_payout": 1.15,
}

# Circuit breaker rail coverage per candidate rule (filed in npp_rule_catalogue_fy28.json)
# alpha_orig = 0.80 prevented if breaker sits on originating rail; alpha_down = 0.15 if downstream only
ALPHA_ORIG = 0.80
ALPHA_DOWN = 0.15
S3_RULE_BREAKERS = {
    "Keep Current": {"qr_merchant"},
    "Rule A": {"payid_p2p", "gig_payout"},
    "Rule B": {"outbound_remit", "gig_payout"},
    "Rule C": {"payid_p2p", "qr_merchant", "outbound_remit", "gig_payout"},
}

# Rail diurnal load parameters (for hour-of-week baseline in AUD thousands / min)
S3_DIURNAL = {
    # rail: base_mean, amp, peak_hour_aest, within_hour_sd
    "payid_p2p": (16.0, 9.5, 14.5, 2.0),
    "qr_merchant": (18.0, 12.0, 13.0, 2.2),
    "outbound_remit": (13.0, 5.5, 23.0, 1.6),
    "gig_payout": (11.5, 4.8, 21.0, 1.4),
}


# ==============================================================================
# STEP 1: SIMULATION & ESTIMATORS (2-State Continuous-Time MMPP)
# ==============================================================================
def expm_2x2_vec(a00, a01, a10, a11, dt):
    """Exact vectorized 2x2 matrix exponential exp(A * dt) for real distinct eigenvalues."""
    tr = a00 + a11
    diff = a00 - a11
    disc = math.sqrt(max(diff * diff + 4.0 * a01 * a10, 1e-18))
    l1 = 0.5 * (tr + disc)
    l2 = 0.5 * (tr - disc)
    e1 = np.exp(l1 * dt)
    e2 = np.exp(l2 * dt)
    c1 = (e1 - e2) / disc
    c0 = (l1 * e2 - l2 * e1) / disc
    return c0 + c1 * a00, c1 * a01, c1 * a10, c0 + c1 * a11


def simulate_s1(rng):
    """Simulate 2-state continuous-time MMPP review streams across CoralPay's 4 NPP rails."""
    data = {}
    rail_truth = {}
    for r in RAILS:
        p = S1_RAIL_PARAMS[r]
        q01, q10, nu0, nu1 = p["q01"], p["q10"], p["nu0"], p["nu1"]
        pi1_true = q01 / (q01 + q10)
        N = N_WALLETS_HIST
        state = (rng.random(N) < pi1_true).astype(int)
        t_cur = np.zeros(N)
        w_ids, r_times, r_states = [], [], []
        active = np.arange(N)
        while len(active) > 0:
            st = state[active]
            q_exit = np.where(st == 0, q01, q10)
            nu_obs = np.where(st == 0, nu0, nu1)
            tot_rate = q_exit + nu_obs
            dt = rng.exponential(1.0 / tot_rate)
            t_next = t_cur[active] + dt
            in_win = t_next < T_S1
            if not np.any(in_win):
                break
            active = active[in_win]
            t_next = t_next[in_win]
            st = st[in_win]
            q_exit = q_exit[in_win]
            tot_rate = tot_rate[in_win]
            t_cur[active] = t_next
            is_switch = rng.random(len(active)) < (q_exit / tot_rate)
            state[active[is_switch]] = 1 - st[is_switch]
            obs_idx = active[~is_switch]
            if len(obs_idx) > 0:
                w_ids.append(obs_idx)
                r_times.append(t_next[~is_switch])
                r_states.append(st[~is_switch])

        w_ids = np.concatenate(w_ids)
        r_times = np.concatenate(r_times)
        r_states = np.concatenate(r_states)
        order = np.lexsort((r_times, w_ids))
        w_ids, r_times, r_states = w_ids[order], r_times[order], r_states[order]

        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = r_times[1:][same_w] - r_times[:-1][same_w]
        pair_s0 = r_states[:-1][same_w]
        pair_s1 = r_states[1:][same_w]
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        first_t, first_s = r_times[first_mask], r_states[first_mask]
        last_t, last_s = r_times[last_mask], r_states[last_mask]
        n_obs_wallets = int(first_mask.sum())
        n_zero = N - n_obs_wallets

        n_mule_rev = int((r_states == 1).sum())
        sigma_ln = 0.22
        flows = rng.lognormal(math.log(p["flow_m"]) - 0.5 * sigma_ln**2, sigma_ln, size=n_mule_rev)

        data[r] = {
            "w_ids": w_ids,
            "r_times": r_times,
            "r_states": r_states,
            "pair_dt": pair_dt,
            "pair_s0": pair_s0,
            "pair_s1": pair_s1,
            "first_t": first_t,
            "first_s": first_s,
            "last_t": last_t,
            "last_s": last_s,
            "n_zero": n_zero,
            "mean_flow_m": float(flows.mean()),
        }
        rail_truth[r] = p["w_fy28"] * pi1_true * p["flow_m"]

    rule_truth = {
        rule: float(sum(rail_truth[r] * (1.0 - S1_CAP_REDUCTION[rule][r]) for r in RAILS))
        for rule in RULES
    }
    return data, rule_truth, rail_truth


def fit_mmpp(d, variant="full"):
    """Exact 4-parameter 2-state continuous-time MMPP MLE for (q01, q10, nu0, nu1)."""
    if variant == "window_2yr":
        keep = d["r_times"] >= 1.0
        w_ids = d["w_ids"][keep]
        r_times = d["r_times"][keep] - 1.0
        r_states = d["r_states"][keep]
        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = r_times[1:][same_w] - r_times[:-1][same_w]
        pair_s0, pair_s1 = r_states[:-1][same_w], r_states[1:][same_w]
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        first_t, first_s = r_times[first_mask], r_states[first_mask]
        last_t, last_s = r_times[last_mask], r_states[last_mask]
        n_zero = N_WALLETS_HIST - int(first_mask.sum())
        T_win = 2.0
    elif variant == "grid_7d":
        step = 7.0 / 365.0
        r_times = np.maximum(np.round(d["r_times"] / step) * step, 0.5 * step)
        w_ids, r_states = d["w_ids"], d["r_states"]
        same_w = w_ids[1:] == w_ids[:-1]
        pair_dt = np.maximum(r_times[1:][same_w] - r_times[:-1][same_w], 0.25 * step)
        pair_s0, pair_s1 = r_states[:-1][same_w], r_states[1:][same_w]
        first_mask = np.concatenate(([True], ~same_w))
        last_mask = np.concatenate((~same_w, [True]))
        first_t, first_s = r_times[first_mask], r_states[first_mask]
        last_t, last_s = np.minimum(r_times[last_mask], T_S1 - 0.1 * step), r_states[last_mask]
        n_zero = d["n_zero"]
        T_win = T_S1
    else:
        pair_dt, pair_s0, pair_s1 = d["pair_dt"], d["pair_s0"], d["pair_s1"]
        first_t, first_s = d["first_t"], d["first_s"]
        last_t, last_s = d["last_t"], d["last_s"]
        n_zero = d["n_zero"]
        T_win = T_S1

    tail_dt = np.maximum(T_win - last_t, 1e-4)
    idx00 = (pair_s0 == 0) & (pair_s1 == 0)
    idx01 = (pair_s0 == 0) & (pair_s1 == 1)
    idx10 = (pair_s0 == 1) & (pair_s1 == 0)
    idx11 = (pair_s0 == 1) & (pair_s1 == 1)

    def nll(x):
        q01, q10, nu0, nu1 = np.exp(np.clip(x, -6.0, 4.0))
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = expm_2x2_vec(a00, a01, a10, a11, pair_dt)
        ll = 0.0
        if np.any(idx00):
            ll += float(np.sum(np.log(np.maximum(m00[idx00] * nu0, 1e-300))))
        if np.any(idx01):
            ll += float(np.sum(np.log(np.maximum(m01[idx01] * nu1, 1e-300))))
        if np.any(idx10):
            ll += float(np.sum(np.log(np.maximum(m10[idx10] * nu0, 1e-300))))
        if np.any(idx11):
            ll += float(np.sum(np.log(np.maximum(m11[idx11] * nu1, 1e-300))))

        if variant in ("full", "cond_tail", "window_2yr", "grid_7d"):
            t00, t01, t10, t11 = expm_2x2_vec(a00, a01, a10, a11, tail_dt)
            s_tail = np.where(last_s == 0, t00 + t01, t10 + t11)
            ll += float(np.sum(np.log(np.maximum(s_tail, 1e-300))))

        if variant in ("full", "window_2yr", "grid_7d"):
            pi1 = q01 / (q01 + q10)
            pi0 = 1.0 - pi1
            f00, f01, f10, f11 = expm_2x2_vec(a00, a01, a10, a11, first_t)
            p_f0 = (pi0 * f00 + pi1 * f10) * nu0
            p_f1 = (pi0 * f01 + pi1 * f11) * nu1
            ll += float(np.sum(np.log(np.maximum(np.where(first_s == 0, p_f0, p_f1), 1e-300))))
            if n_zero > 0:
                z00, z01, z10, z11 = expm_2x2_vec(a00, a01, a10, a11, np.array([T_win]))
                p_zero = float(pi0 * (z00[0] + z01[0]) + pi1 * (z10[0] + z11[0]))
                ll += n_zero * math.log(max(p_zero, 1e-300))
        return -ll

    x0 = np.log([0.6, 3.5, 2.0, 2.0])
    res = minimize(nll, x0, method="L-BFGS-B", bounds=[(-5.0, 3.5)] * 4)
    q01, q10, nu0, nu1 = np.exp(res.x)
    return float(q01), float(q10), float(nu0), float(nu1), float(q01 / (q01 + q10))


def fit_noninformative_ctmc(d):
    """Non-informative CTMC MLE exp(Q * dt) ignoring state-dependent review arrivals."""
    pair_dt, pair_s0, pair_s1 = d["pair_dt"], d["pair_s0"], d["pair_s1"]
    idx00 = (pair_s0 == 0) & (pair_s1 == 0)
    idx01 = (pair_s0 == 0) & (pair_s1 == 1)
    idx10 = (pair_s0 == 1) & (pair_s1 == 0)
    idx11 = (pair_s0 == 1) & (pair_s1 == 1)

    def nll(x):
        q01, q10 = np.exp(np.clip(x, -6.0, 4.0))
        s = q01 + q10
        pi1 = q01 / s
        pi0 = 1.0 - pi1
        e = np.exp(-s * pair_dt)
        ll = (
            float(np.sum(np.log(np.maximum(pi0 + pi1 * e, 1e-300)[idx00])))
            + float(np.sum(np.log(np.maximum(pi1 * (1.0 - e), 1e-300)[idx01])))
            + float(np.sum(np.log(np.maximum(pi0 * (1.0 - e), 1e-300)[idx10])))
            + float(np.sum(np.log(np.maximum(pi1 + pi0 * e, 1e-300)[idx11])))
        )
        return -ll

    res = minimize(nll, np.log([0.5, 3.0]), method="BFGS")
    q01, q10 = np.exp(res.x)
    return float(q01 / (q01 + q10))


def s1_estimate(data, mode="golden"):
    """Step 1 estimators for FY2027/28 persistent mule-wallet illicit outflows (AUD M) per rule."""
    rail_base = {}
    fitted = {}
    for r in RAILS:
        d = data[r]
        p = S1_RAIL_PARAMS[r]
        if mode == "golden":
            q01, q10, nu0, nu1, pi1 = fit_mmpp(d, "full")
            fitted[r] = (q01, q10, nu0, nu1, pi1)
        elif mode == "mmpp_cond_tail":
            _, _, _, _, pi1 = fit_mmpp(d, "cond_tail")
        elif mode == "mmpp_grid_7d":
            _, _, _, _, pi1 = fit_mmpp(d, "grid_7d")
        elif mode == "mmpp_2yr":
            _, _, _, _, pi1 = fit_mmpp(d, "window_2yr")
        elif mode == "direct":
            pi1 = float(d["r_states"].mean())
        elif mode == "forward_fill_locf":
            # Full-window forward-fill LOCF (first review back-extended to 0, last to T_S1)
            mule_time = (
                float(np.sum(d["first_s"] * d["first_t"]))
                + float(np.sum(d["pair_s0"] * d["pair_dt"]))
                + float(np.sum(d["last_s"] * (T_S1 - d["last_t"])))
            )
            tot_time = float(len(d["first_t"])) * T_S1
            pi1 = mule_time / max(tot_time, 1e-9)
        elif mode == "midpoint_locf":
            dt = d["pair_dt"]
            pi1 = float(np.sum(0.5 * (d["pair_s0"] + d["pair_s1"]) * dt) / max(np.sum(dt), 1e-9))
        elif mode == "ctmc_noninformative":
            pi1 = fit_noninformative_ctmc(d)
        elif mode == "ofs_inv_gap":
            # One-fact shortcut: empirical mean inter-review gap weighting (ignores switching!)
            mean_dt0 = float(d["pair_dt"][d["pair_s0"] == 0].mean())
            mean_dt1 = float(d["pair_dt"][d["pair_s0"] == 1].mean())
            n0 = float(np.sum(d["r_states"] == 0))
            n1 = float(np.sum(d["r_states"] == 1))
            pi1 = (n1 * mean_dt1) / max(n1 * mean_dt1 + n0 * mean_dt0, 1e-9)
        elif mode == "cutoff_rev_ge_4":
            uniq, cnts = np.unique(d["w_ids"], return_counts=True)
            keep_w = uniq[cnts >= 4]
            mask = np.isin(d["w_ids"], keep_w)
            pi1 = float(d["r_states"][mask].mean())
        elif mode == "cutoff_gap_le_90d":
            mask = d["pair_dt"] <= (90.0 / 365.0)
            pi1 = float(0.5 * (d["pair_s0"][mask].mean() + d["pair_s1"][mask].mean()))
        elif mode == "over_global_sleeper":
            # Over-correction: applies a uniform 2.6x sleeper odds adjustment across all 4 rails
            raw = float(d["r_states"].mean())
            odds = raw / max(1.0 - raw, 1e-6)
            pi1 = (2.6 * odds) / (1.0 + 2.6 * odds)
        else:
            raise ValueError(mode)
        rail_base[r] = float(p["w_fy28"] * pi1 * d["mean_flow_m"])

    rule_out = {
        rule: float(sum(rail_base[r] * (1.0 - S1_CAP_REDUCTION[rule][r]) for r in RAILS))
        for rule in RULES
    }
    return rule_out, fitted, rail_base


# ==============================================================================
# STEP 2: SIMULATION & ESTIMATORS (Noisy Label Information N_eff = N*(1-2e)^2)
# ==============================================================================
def true_miss_rate(n_eff):
    c = S2_TRUE_CURVE
    return c["L_floor"] + c["A_drop"] / (1.0 + n_eff / c["K_half"])


def simulate_s2(rng):
    """Simulate (a) unlabelled within- & cross-feed dual-reviewer concordance records (zero ground truth)
    and (b) 72 historical FY25-FY27 model retraining cycles across the 3 historical feeds."""
    # (a) Unlabelled dual-reviewer concordance (3,600 within-feed pairs/feed + 1,200 cross-feed pairs/pair)
    p_scam = 0.35
    within_dis = {}
    within_n = {}
    for f in FEEDS:
        n_p = 3600
        e = S2_FEED_NOISE[f]
        y_true = (rng.random(n_p) < p_scam).astype(int)
        la = y_true ^ (rng.random(n_p) < e).astype(int)
        lb = y_true ^ (rng.random(n_p) < e).astype(int)
        within_dis[f] = int(np.sum(la != lb))
        within_n[f] = n_p

    cross_dis = {}
    cross_n = {}
    for i in range(len(FEEDS)):
        for j in range(i + 1, len(FEEDS)):
            fa, fb = FEEDS[i], FEEDS[j]
            n_p = 1200
            ea, eb = S2_FEED_NOISE[fa], S2_FEED_NOISE[fb]
            y_true = (rng.random(n_p) < p_scam).astype(int)
            la = y_true ^ (rng.random(n_p) < ea).astype(int)
            lb = y_true ^ (rng.random(n_p) < eb).astype(int)
            cross_dis[(fa, fb)] = int(np.sum(la != lb))
            cross_n[(fa, fb)] = n_p

    # (b) 72 historical retraining cycles over FY25-FY27 (24 per year: 16 mixed + 8 single-feed shadow cycles)
    # Historical feeds ONLY: feed_partner_bank, feed_legacy_ops, feed_branch_escalations
    cycles = []
    for yr in range(3):  # 0=FY25, 1=FY26, 2=FY27
        # 16 mixed production cycles covering wide range of N_eff (6k to 85k)
        for _ in range(16):
            scale = float(rng.uniform(0.35, 1.35))
            w = rng.dirichlet([1.2, 1.4, 1.0])
            n_tot = scale * float(rng.uniform(25000, 115000))
            counts = {
                "feed_partner_bank": int(round(n_tot * w[0])),
                "feed_legacy_ops": int(round(n_tot * w[1])),
                "feed_branch_escalations": int(round(n_tot * w[2])),
            }
            n_eff = sum(counts[f] * (1.0 - 2.0 * S2_FEED_NOISE[f]) ** 2 for f in HIST_FEEDS)
            miss_obs = float(np.clip(true_miss_rate(n_eff) + rng.normal(0.0, 0.0085), 0.05, 0.85))
            cycles.append({"yr": yr, "single_feed": None, "counts": counts, "miss_obs": miss_obs})
        # 8 single-feed shadow retraining cycles per year across the 3 historical feeds
        sf_schedule = [
            ("feed_partner_bank", 15000), ("feed_partner_bank", 55000), ("feed_partner_bank", 125000),
            ("feed_legacy_ops", 20000), ("feed_legacy_ops", 65000), ("feed_legacy_ops", 110000),
            ("feed_branch_escalations", 35000), ("feed_branch_escalations", 105000),
        ]
        for f_name, n_base in sf_schedule:
            n_c = int(round(n_base * float(rng.uniform(0.88, 1.12))))
            counts = {f: (n_c if f == f_name else 0) for f in HIST_FEEDS}
            n_eff = n_c * (1.0 - 2.0 * S2_FEED_NOISE[f_name]) ** 2
            miss_obs = float(np.clip(true_miss_rate(n_eff) + rng.normal(0.0, 0.0085), 0.05, 0.85))
            cycles.append({"yr": yr, "single_feed": f_name, "counts": counts, "miss_obs": miss_obs})

    rule_truth = {}
    for rule in RULES:
        n_eff = sum(n * (1.0 - 2.0 * S2_FEED_NOISE[f]) ** 2 for f, n in S2_RULE_POOLS[rule].items())
        rule_truth[rule] = float(G_SCAM_FY28_AUD_M * true_miss_rate(n_eff))

    data = {
        "within_dis": within_dis,
        "within_n": within_n,
        "cross_dis": cross_dis,
        "cross_n": cross_n,
        "cycles": cycles,
    }
    return data, rule_truth


def recover_feed_signals(data, use_cross=False):
    """Recover s_f = 1 - 2*e_f from unlabelled dual-reviewer concordance."""
    s_within = {}
    for f in FEEDS:
        p_d = data["within_dis"][f] / float(data["within_n"][f])
        s_within[f] = math.sqrt(max(1.0 - 2.0 * p_d, 1e-6))
    if not use_cross:
        return s_within

    # Joint binomial MLE over all 5 within-feed + 10 cross-feed concordance blocks: p_{fg} = 0.5*(1 - s_f*s_g)
    def nll(x):
        s = 1.0 / (1.0 + np.exp(-np.clip(x, -8.0, 8.0)))
        ll = 0.0
        for i, f in enumerate(FEEDS):
            pd = np.clip(0.5 * (1.0 - s[i] * s[i]), 1e-9, 1.0 - 1e-9)
            k, n = data["within_dis"][f], data["within_n"][f]
            ll += k * math.log(pd) + (n - k) * math.log(1.0 - pd)
        for i in range(len(FEEDS)):
            for j in range(i + 1, len(FEEDS)):
                fa, fb = FEEDS[i], FEEDS[j]
                pd = np.clip(0.5 * (1.0 - s[i] * s[j]), 1e-9, 1.0 - 1e-9)
                k, n = data["cross_dis"][(fa, fb)], data["cross_n"][(fa, fb)]
                ll += k * math.log(pd) + (n - k) * math.log(1.0 - pd)
        return -ll

    x0 = np.array([math.log(s_within[f] / max(1.0 - s_within[f], 1e-4)) for f in FEEDS])
    res = minimize(nll, x0, method="BFGS")
    s_vec = 1.0 / (1.0 + np.exp(-res.x))
    return {f: float(s_vec[i]) for i, f in enumerate(FEEDS)}


def fit_mm_curve(x_arr, y_arr):
    """Fit Michaelis-Menten learning curve y = L_floor + A / (1 + x / K)."""
    x = np.asarray(x_arr, dtype=float)
    y = np.asarray(y_arr, dtype=float)

    def sse(theta):
        lf = 1.0 / (1.0 + math.exp(-theta[0])) * 0.45
        A = math.exp(theta[1])
        K = math.exp(theta[2])
        pred = lf + A / (1.0 + x / K)
        return float(np.sum((y - pred) ** 2))

    res = minimize(sse, [-0.7, math.log(0.45), math.log(max(float(np.median(x)), 1000.0))], method="BFGS")
    lf = 1.0 / (1.0 + math.exp(-res.x[0])) * 0.45
    A = math.exp(res.x[1])
    K = math.exp(res.x[2])
    return lf, A, K


def fit_power_curve(x_arr, y_arr):
    """Fit shifted power-law learning curve y = L_floor + A * (x / 10000)^(-gamma)."""
    x = np.asarray(x_arr, dtype=float) / 10000.0
    y = np.asarray(y_arr, dtype=float)

    def sse(theta):
        lf = 1.0 / (1.0 + math.exp(-theta[0])) * 0.45
        A = math.exp(theta[1])
        g = 0.1 + 1.5 / (1.0 + math.exp(-theta[2]))
        pred = lf + A * (np.maximum(x, 0.05) ** (-g))
        return float(np.sum((y - pred) ** 2))

    res = minimize(sse, [-1.0, math.log(0.25), 0.0], method="BFGS")
    lf = 1.0 / (1.0 + math.exp(-res.x[0])) * 0.45
    A = math.exp(res.x[1])
    g = 0.1 + 1.5 / (1.0 + math.exp(-res.x[2]))
    return lf, A, g


def s2_estimate(data, mode="golden"):
    """Step 2 estimators for FY2027/28 real-time scam/ATO detector leakage (AUD M) per rule."""
    use_cross = mode in ("cross_free_beta", "mm_2yr_joint")
    s_hat = recover_feed_signals(data, use_cross=use_cross)
    e_hat = {f: 0.5 * (1.0 - s_hat[f]) for f in FEEDS}
    p_agree = {f: 1.0 - data["within_dis"][f] / float(data["within_n"][f]) for f in FEEDS}

    cycles = data["cycles"]
    if mode == "mm_2yr_joint":
        cycles = [c for c in cycles if c["yr"] >= 1]
    y_obs = np.array([c["miss_obs"] for c in cycles], dtype=float)

    def pool_weight(f):
        if mode in ("golden", "power_theory", "mm_2yr_joint"):
            return s_hat[f] ** 2
        elif mode == "direct":
            return 1.0
        elif mode == "acc_weighted":
            # Hurried / Rigorous standard: nonlinear curve on expected correct labels N*(1 - e)
            return 1.0 - e_hat[f]
        elif mode == "raw_agree_weighted":
            return p_agree[f]
        elif mode == "ofs_linear_signal":
            # One-fact shortcut: linear signal / Cohen's kappa N*(1 - 2e) instead of (1 - 2e)^2
            return s_hat[f]
        elif mode == "cutoff_drop_noisy_acc":
            # Cutoff: drop feeds with e > 0.30, keep accuracy weighting on remaining feeds
            return 0.0 if e_hat[f] > 0.30 else (1.0 - e_hat[f])
        elif mode == "cutoff_drop_noisy_raw":
            # Cutoff: drop feeds with e > 0.35, raw counts on remaining feeds
            return 0.0 if e_hat[f] > 0.35 else 1.0
        elif mode == "over_quartic_penalty":
            # Over-correction: discards any feed with e > 0.08 as contaminated and shrinks clean feed
            # information by (1 - 2e)^6 for unverified transfer, pushing Rule B above the safeguarding ceiling
            return 0.0 if e_hat[f] > 0.08 else 0.35 * (s_hat[f] ** 4)
        else:
            raise ValueError(mode)

    if mode == "cross_free_beta":
        # Jointly fit free noise exponent beta alongside Michaelis-Menten parameters
        def sse_joint(theta):
            lf = 1.0 / (1.0 + math.exp(-theta[0])) * 0.45
            A = math.exp(theta[1])
            K = math.exp(theta[2])
            beta = math.exp(np.clip(theta[3], -2.0, 2.0))
            x = np.array([
                sum(c["counts"][f] * (s_hat[f] ** beta) for f in HIST_FEEDS)
                for c in cycles
            ])
            pred = lf + A / (1.0 + x / K)
            return float(np.sum((y_obs - pred) ** 2))

        res = minimize(sse_joint, [-0.7, math.log(0.45), math.log(14000.0), math.log(2.0)], method="BFGS")
        lf = 1.0 / (1.0 + math.exp(-res.x[0])) * 0.45
        A = math.exp(res.x[1])
        K = math.exp(res.x[2])
        beta = math.exp(np.clip(res.x[3], -2.0, 2.0))
        out = {}
        for rule in RULES:
            x_r = sum(n * (s_hat[f] ** beta) for f, n in S2_RULE_POOLS[rule].items())
            out[rule] = float(G_SCAM_FY28_AUD_M * (lf + A / (1.0 + x_r / K)))
        return out, {"s_hat": s_hat, "e_hat": e_hat, "curve": (lf, A, K, beta)}

    if mode == "over_no_floor_power":
        # Over-correction: fits pure zero-floor power law y = A * N_eff^(-gamma) ignoring irreducible scam floor
        x_hist = np.array([sum(c["counts"][f] * (s_hat[f] ** 2) for f in HIST_FEEDS) for c in cycles])
        slope, intercept = np.polyfit(np.log(x_hist / 10000.0), np.log(y_obs), 1)
        out = {}
        for rule in RULES:
            x_r = sum(n * (s_hat[f] ** 2) for f, n in S2_RULE_POOLS[rule].items())
            out[rule] = float(G_SCAM_FY28_AUD_M * math.exp(intercept + slope * math.log(x_r / 10000.0)))
        return out, {"s_hat": s_hat, "e_hat": e_hat}

    if mode == "over_quartic_penalty":
        # Over-correction: fits historical curve on valid s^2, then conservatively rejects any feed with
        # e > 0.08 as contaminated and applies a steep (1 - 2e)^6 + 0.5x transfer haircut on new feeds
        x_hist = np.array([sum(c["counts"][f] * (s_hat[f] ** 2) for f in HIST_FEEDS) for c in cycles], dtype=float)
        lf, A, K = fit_mm_curve(x_hist, y_obs)
        out = {}
        for rule in RULES:
            x_r = sum(
                n * (0.0 if e_hat[f] > 0.08 else 0.35 * (s_hat[f] ** 4))
                for f, n in S2_RULE_POOLS[rule].items()
            )
            out[rule] = float(G_SCAM_FY28_AUD_M * (lf + A / (1.0 + x_r / K)))
        return out, {"s_hat": s_hat, "e_hat": e_hat}

    x_hist = np.array([sum(c["counts"][f] * pool_weight(f) for f in HIST_FEEDS) for c in cycles], dtype=float)
    if mode == "power_theory":
        lf, A, g = fit_power_curve(x_hist, y_obs)
        pred_fn = lambda xr: lf + A * (max(xr / 10000.0, 0.05) ** (-g))
        curve_info = (lf, A, g)
    else:
        lf, A, K = fit_mm_curve(x_hist, y_obs)
        pred_fn = lambda xr: lf + A / (1.0 + xr / K)
        curve_info = (lf, A, K)

    out = {}
    for rule in RULES:
        x_r = sum(n * pool_weight(f) for f, n in S2_RULE_POOLS[rule].items())
        out[rule] = float(G_SCAM_FY28_AUD_M * pred_fn(x_r))
    return out, {"s_hat": s_hat, "e_hat": e_hat, "curve": curve_info, "pred_fn": pred_fn, "w_fn": pool_weight}


# ==============================================================================
# STEP 3: SIMULATION & ESTIMATORS (Propagation Source vs Victim)
# ==============================================================================
def diurnal_mean(rail, how):
    """Smooth realistic hour-of-week expected flow (AUD thousands/min) for rail."""
    base, amp, peak_hr, _ = S3_DIURNAL[rail]
    hr = how % 24
    dow = how // 24
    wknd = 0.88 if dow >= 5 else 1.04
    return wknd * (base + amp * math.cos(2.0 * math.pi * (hr - peak_hr) / 24.0))


def simulate_s3(rng):
    """Simulate clean hour-of-week background telemetry and 240 60-min multi-hop NPP cascades."""
    # Background telemetry: 30 clean minute-readings per rail x 168 hours of week
    bg_vals = {}
    for r in RAILS:
        sd = S3_DIURNAL[r][3]
        arr = np.zeros((168, 30), dtype=float)
        for h in range(168):
            mu = diurnal_mean(r, h)
            arr[h] = np.maximum(rng.normal(mu, sd, size=30), 0.5)
        bg_vals[r] = arr

    # Simulate 240 historical multi-hop cascades over FY25-FY27 (80/year)
    probs = [S3_ORIG_PROBS[r] for r in RAILS]
    cascades = []
    for idx in range(N_CASCADES):
        yr = idx // 80
        orig_idx = int(rng.choice(len(RAILS), p=probs))
        orig_rail = RAILS[orig_idx]
        # 78% occur during daytime business hours (09:00-17:00 AEST, Mon-Fri) when qr/p2p sit at diurnal peak!
        if rng.random() < 0.78:
            dow = int(rng.integers(0, 5))
            hr = int(rng.integers(9, 17))
        else:
            dow = int(rng.integers(0, 7))
            hr = int(rng.integers(0, 24))
        how = dow * 24 + hr
        t0 = int(rng.integers(14, 23))
        orig_dur = int(rng.integers(11, 17))
        # Net external illicit AUD (M) lost in this cascade (lognormal CV ~0.25)
        sigma_ln = 0.25
        net_aud_m = float(rng.lognormal(math.log(S3_MEAN_CASCADE_AUD_M) - 0.5 * sigma_ln**2, sigma_ln))

        # Generate 60-min telemetry matrix (4 rails x 60 mins) in AUD thousands/min
        mat = np.zeros((len(RAILS), WIN_MINUTES), dtype=float)
        for ri, r in enumerate(RAILS):
            mu = diurnal_mean(r, how)
            sd = S3_DIURNAL[r][3]
            mat[ri] = np.maximum(rng.normal(mu, sd, size=WIN_MINUTES), 0.5)

        # Originating rail: modest sustained entry burst (+2.9 to +3.4 SD) starting at t0
        orig_sd = S3_DIURNAL[orig_rail][3]
        orig_z = float(np.clip(rng.normal(3.15, 0.25), 2.55, 3.75))
        mat[orig_idx, t0 : min(t0 + orig_dur, WIN_MINUTES)] += orig_z * orig_sd

        # Downstream fan-in cash-out surges starting 4 to 8 minutes AFTER t0!
        # qr_merchant is primary cash-out sink (+7.4 SD); payid_p2p is secondary layering hub (+5.4 SD)
        for ri, r in enumerate(RAILS):
            if ri == orig_idx:
                continue
            lag = int(rng.integers(4, 9))
            dur = int(rng.integers(12, 18))
            t_s = min(t0 + lag, WIN_MINUTES - 1)
            t_e = min(t_s + dur, WIN_MINUTES)
            sd_r = S3_DIURNAL[r][3]
            if r == "qr_merchant":
                amp_z = float(np.clip(rng.normal(7.4, 0.70), 5.6, 9.5))
                mat[ri, t_s:t_e] += amp_z * sd_r
            elif r == "payid_p2p":
                amp_z = float(np.clip(rng.normal(5.5, 0.55), 4.2, 7.2))
                mat[ri, t_s:t_e] += amp_z * sd_r
            else:
                # Mild secondary transit spill on the other non-origin rail
                if rng.random() < 0.45:
                    amp_z = float(np.clip(rng.normal(1.1, 0.25), 0.5, 1.7))
                    mat[ri, t_s:t_e] += amp_z * sd_r

        cascades.append({
            "yr": yr,
            "how": how,
            "orig_true": orig_rail,
            "t0_true": t0,
            "net_aud_m": net_aud_m,
            "mat": mat,
        })

    # Analytical FY2027/28 truth
    exp_annual_tot = (N_CASCADES / T_S3) * S3_MEAN_CASCADE_AUD_M
    rail_truth = {r: exp_annual_tot * S3_ORIG_PROBS[r] * S3_GROWTH_FY28[r] for r in RAILS}
    rule_truth = {}
    for rule in RULES:
        cb = S3_RULE_BREAKERS[rule]
        tot = 0.0
        for r in RAILS:
            eff = ALPHA_ORIG if r in cb else (ALPHA_DOWN if len(cb) > 0 else 0.0)
            tot += rail_truth[r] * (1.0 - eff)
        rule_truth[rule] = float(tot)

    return {"bg": bg_vals, "cascades": cascades}, rule_truth, rail_truth


def cusum_step_onset(z_series, min_jump=1.9, win_post=10):
    """Find best single-step onset minute maximizing pre-vs-post jump over [8, 45]; returns (t_onset, score)."""
    best_t = None
    best_gain = 0.0
    n = len(z_series)
    for t in range(8, min(44, n - win_post)):
        pre = float(np.mean(z_series[:t]))
        post = float(np.mean(z_series[t : min(t + win_post, n)]))
        jump = post - pre
        if jump >= min_jump and jump > best_gain:
            best_gain = jump
            best_t = t
    return best_t, best_gain


def s3_estimate(data, mode="golden"):
    """Step 3 estimators for FY2027/28 multi-hop NPP cascade outflows (AUD M) per rule."""
    bg = data["bg"]
    # Precompute hour-of-week mean/sd, robust median/MAD, and 24/7 flat mean/sd per rail
    mu_how = {r: np.mean(bg[r], axis=1) for r in RAILS}
    sd_how = {r: np.std(bg[r], axis=1, ddof=1) for r in RAILS}
    med_how = {r: np.median(bg[r], axis=1) for r in RAILS}
    mad_how = {r: np.maximum(1.4826 * np.median(np.abs(bg[r] - med_how[r][:, None]), axis=1), 0.3) for r in RAILS}
    mu_flat = {r: float(np.mean(bg[r])) for r in RAILS}
    sd_flat = {r: float(np.std(bg[r], ddof=1)) for r in RAILS}

    cascades = data["cascades"]
    t_span = T_S3
    if mode == "xcorr_2yr":
        cascades = [c for c in cascades if c["yr"] >= 1]
        t_span = 2.0

    rail_sum = {r: 0.0 for r in RAILS}
    correct = 0
    for c in cascades:
        mat = c["mat"]
        how = c["how"]
        z_how = np.array([(mat[ri] - mu_how[r][how]) / sd_how[r][how] for ri, r in enumerate(RAILS)])
        z_rob = np.array([(mat[ri] - med_how[r][how]) / mad_how[r][how] for ri, r in enumerate(RAILS)])
        z_flat = np.array([(mat[ri] - mu_flat[r]) / sd_flat[r] for ri, r in enumerate(RAILS)])

        if mode in ("golden", "xcorr_2yr"):
            cand = []
            for ri, r in enumerate(RAILS):
                t_on, jmp = cusum_step_onset(z_how[ri], min_jump=1.85, win_post=10)
                if t_on is not None:
                    cand.append((t_on, -jmp, r))
            chosen = min(cand)[2] if cand else RAILS[int(np.argmax(np.max(z_how, axis=1)))]
        elif mode == "sustained_2sd":
            # Earliest 2-consecutive-minute crossing of hour-of-week z >= 2.0 after minute 8
            cand = []
            for ri, r in enumerate(RAILS):
                z = z_how[ri]
                hits = np.where((z[8:-1] >= 2.0) & (z[9:] >= 2.0))[0]
                if len(hits) > 0:
                    cand.append((int(hits[0]) + 8, -float(z[int(hits[0]) + 8]), r))
            chosen = min(cand)[2] if cand else RAILS[int(np.argmax(np.max(z_how, axis=1)))]
        elif mode == "robust_mad_cusum":
            cand = []
            for ri, r in enumerate(RAILS):
                t_on, jmp = cusum_step_onset(z_rob[ri], min_jump=1.85, win_post=10)
                if t_on is not None:
                    cand.append((t_on, -jmp, r))
            chosen = min(cand)[2] if cand else RAILS[int(np.argmax(np.max(z_rob, axis=1)))]
        elif mode == "direct":
            # Direct / primary alert rail: largest gross AUD spike above 24/7 mean
            gross_spike = [float(np.max(mat[ri] - mu_flat[r])) for ri, r in enumerate(RAILS)]
            chosen = RAILS[int(np.argmax(gross_spike))]
        elif mode == "peak_how_z":
            # Rigorous standard: computes hour-of-week z-scores, blames rail with largest peak z-score
            peak_z = [float(np.max(z_how[ri])) for ri in range(len(RAILS))]
            chosen = RAILS[int(np.argmax(peak_z))]
        elif mode == "ofs_flat_2sd":
            # One-fact shortcut: earliest 2-min sustained crossing of z >= 2.0 using 24/7 rail mean (no HoW!)
            cand = []
            for ri, r in enumerate(RAILS):
                z = z_flat[ri]
                hits = np.where((z[4:-1] >= 2.0) & (z[5:] >= 2.0))[0]
                if len(hits) > 0:
                    cand.append((int(hits[0]) + 4, -float(z[int(hits[0]) + 4]), r))
            chosen = min(cand)[2] if cand else RAILS[int(np.argmax(np.max(z_flat, axis=1)))]
        elif mode == "cutoff_high_z":
            # Cutoff rival: earliest crossing of strict high-anomaly alert cutoff z_how >= 4.5
            cand = []
            for ri, r in enumerate(RAILS):
                hits = np.where(z_how[ri] >= 4.5)[0]
                if len(hits) > 0:
                    cand.append((int(hits[0]), -float(z_how[ri, int(hits[0])]), r))
            chosen = min(cand)[2] if cand else RAILS[int(np.argmax(np.max(z_how, axis=1)))]
        elif mode == "over_no_breaker_spill":
            # Over-correction: counts every cascade rail with max z >= 2.0 as an independent multi-origin event
            # (double-counts downstream victims as co-origins!) AND assumes 0% downstream mitigation
            co_origins = [r for ri, r in enumerate(RAILS) if float(np.max(z_how[ri])) >= 2.2]
            for r in co_origins:
                rail_sum[r] += c["net_aud_m"] * 0.72
            continue
        else:
            raise ValueError(mode)

        rail_sum[chosen] += c["net_aud_m"]
        if chosen == c["orig_true"]:
            correct += 1

    rail_fy28 = {r: float((rail_sum[r] / t_span) * S3_GROWTH_FY28[r]) for r in RAILS}
    rule_out = {}
    for rule in RULES:
        cb = S3_RULE_BREAKERS[rule]
        tot = 0.0
        for r in RAILS:
            eff = ALPHA_ORIG if r in cb else (0.0 if mode == "over_no_breaker_spill" else (ALPHA_DOWN if len(cb) > 0 else 0.0))
            tot += rail_fy28[r] * (1.0 - eff)
        rule_out[rule] = float(tot)
    return rule_out, rail_fy28, correct / max(len(cascades), 1)


def combine_tot(c1, c2, c3):
    return {rule: float(c1[rule] + c2[rule] + c3[rule]) for rule in RULES}


def main():
    rng = np.random.default_rng(SEED)
    d1, t1, _ = simulate_s1(rng)
    d2, t2 = simulate_s2(rng)
    d3, t3, _ = simulate_s3(rng)
    truth = combine_tot(t1, t2, t3)

    # Golden estimates
    g1, f1, r1_base = s1_estimate(d1, "golden")
    g2, f2 = s2_estimate(d2, "golden")
    g3, r3_base, acc3 = s3_estimate(d3, "golden")
    golden = combine_tot(g1, g2, g3)

    # Variant batteries: 4 defensible variants per step -> 4 x 4 x 4 = 64 Cartesian variants
    v1_list = [
        ("v1_mmpp_full", g1),
        ("v1_mmpp_cond", s1_estimate(d1, "mmpp_cond_tail")[0]),
        ("v1_mmpp_7d", s1_estimate(d1, "mmpp_grid_7d")[0]),
        ("v1_mmpp_2yr", s1_estimate(d1, "mmpp_2yr")[0]),
    ]
    v2_list = [
        ("v2_mm_theory", g2),
        ("v2_power_theory", s2_estimate(d2, "power_theory")[0]),
        ("v2_cross_free_beta", s2_estimate(d2, "cross_free_beta")[0]),
        ("v2_mm_2yr_joint", s2_estimate(d2, "mm_2yr_joint")[0]),
    ]
    v3_list = [
        ("v3_cusum_how", g3),
        ("v3_sustained_2sd", s3_estimate(d3, "sustained_2sd")[0]),
        ("v3_robust_mad", s3_estimate(d3, "robust_mad_cusum")[0]),
        ("v3_xcorr_2yr", s3_estimate(d3, "xcorr_2yr")[0]),
    ]

    fam_tot = {r: [] for r in RULES}
    fam_c1 = {r: [] for r in RULES}
    fam_c2 = {r: [] for r in RULES}
    fam_c3 = {r: [] for r in RULES}
    for _, x1 in v1_list:
        for _, x2 in v2_list:
            for _, x3 in v3_list:
                tot = combine_tot(x1, x2, x3)
                for r in RULES:
                    fam_tot[r].append(tot[r])
                    fam_c1[r].append(x1[r])
                    fam_c2[r].append(x2[r])
                    fam_c3[r].append(x3[r])

    # Rival & shortcut routes per step
    h1_ctmc = s1_estimate(d1, "ctmc_noninformative")[0]
    h1_ff = s1_estimate(d1, "forward_fill_locf")[0]
    h1_mid = s1_estimate(d1, "midpoint_locf")[0]
    h1_dir = s1_estimate(d1, "direct")[0]
    h1_ofs = s1_estimate(d1, "ofs_inv_gap")[0]
    h1_r4 = s1_estimate(d1, "cutoff_rev_ge_4")[0]
    h1_g90 = s1_estimate(d1, "cutoff_gap_le_90d")[0]
    h1_over = s1_estimate(d1, "over_global_sleeper")[0]

    h2_acc = s2_estimate(d2, "acc_weighted")[0]
    h2_dir = s2_estimate(d2, "direct")[0]
    h2_agr = s2_estimate(d2, "raw_agree_weighted")[0]
    h2_ofs = s2_estimate(d2, "ofs_linear_signal")[0]
    h2_c30 = s2_estimate(d2, "cutoff_drop_noisy_acc")[0]
    h2_c35 = s2_estimate(d2, "cutoff_drop_noisy_raw")[0]
    h2_over = s2_estimate(d2, "over_quartic_penalty")[0]

    h3_pkz = s3_estimate(d3, "peak_how_z")[0]
    h3_dir = s3_estimate(d3, "direct")[0]
    h3_ofs = s3_estimate(d3, "ofs_flat_2sd")[0]
    h3_hz = s3_estimate(d3, "cutoff_high_z")[0]
    h3_over = s3_estimate(d3, "over_no_breaker_spill")[0]

    # Lattice (hurried = CTMC/FF-LOCF on S1, accuracy-weighted N*(1-e) on S2, peak HoW z-score on S3)
    lat = {
        "S1": combine_tot(h1_ff, g2, g3),
        "S2": combine_tot(g1, h2_acc, g3),
        "S3": combine_tot(g1, g2, h3_pkz),
        "S1+S2": combine_tot(h1_ff, h2_acc, g3),
        "S1+S3": combine_tot(h1_ff, g2, h3_pkz),
        "S2+S3": combine_tot(g1, h2_acc, h3_pkz),
        "S1+S2+S3": combine_tot(h1_ff, h2_acc, h3_pkz),
    }

    direct_tot = combine_tot(h1_dir, h2_dir, h3_dir)
    rigorous_tot = combine_tot(h1_ctmc, h2_acc, h3_pkz)

    # Run routes
    rr_generous = combine_tot(h1_over, h2_over, h3_over)
    rr_hedge = direct_tot
    rr_cutoff = combine_tot(h1_r4, h2_c35, h3_hz)
    rr_cutoff_alt1 = combine_tot(h1_g90, h2_c30, h3_ofs)
    rr_cutoff_alt2 = combine_tot(h1_mid, h2_agr, h3_hz)
    rr_cutoff_alt3 = combine_tot(h1_r4, h2_ofs, h3_ofs)

    # ==========================================================================
    # Native-unit Archive Falsification Diagnostics F1, F2, F3 (observes_target=False)
    # ==========================================================================
    # F1: Truncation-free 90-day next-review probability contrast:
    #     [P(dt <= 90d | ACTIVE_MULE) - P(dt <= 90d | STANDARD)] in qr_merchant minus outbound_remit
    w90 = 90.0 / 365.0

    def obs_p90_contrast(d_rail):
        r_t, r_s, w_ids = d_rail["r_times"], d_rail["r_states"], d_rail["w_ids"]
        elig = r_t <= (T_S1 - w90)
        same_next = w_ids[:-1] == w_ids[1:]
        next_dt = np.full(len(r_t), 999.0)
        next_dt[:-1][same_next] = r_t[1:][same_next] - r_t[:-1][same_next]
        hit = next_dt <= w90
        return float(hit[elig & (r_s == 1)].mean()) - float(hit[elig & (r_s == 0)].mean())

    def mmpp_p90_contrast(q01, q10, nu0, nu1):
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = expm_2x2_vec(a00, a01, a10, a11, np.array([w90]))
        p0 = 1.0 - float(m00[0] + m01[0])
        p1 = 1.0 - float(m10[0] + m11[0])
        return p1 - p0

    obs_f1 = obs_p90_contrast(d1["qr_merchant"]) - obs_p90_contrast(d1["outbound_remit"])
    gold_f1 = mmpp_p90_contrast(*f1["qr_merchant"][:4]) - mmpp_p90_contrast(*f1["outbound_remit"][:4])
    rival_f1_locf = 0.0  # Non-informative CTMC / LOCF / raw assumes state-independent review arrival

    # F2: Historical single-feed shadow retraining RMSE across feed_partner_bank vs feed_branch_escalations
    # (native units: missed-scam share RMSE on single-feed historical cycles)
    sf_cycles = [c for c in d2["cycles"] if c["single_feed"] is not None]

    def s2_sf_rmse(info_dict):
        errs = []
        for c in sf_cycles:
            xr = sum(c["counts"][f] * info_dict["w_fn"](f) for f in HIST_FEEDS)
            errs.append(info_dict["pred_fn"](xr) - c["miss_obs"])
        return float(math.sqrt(np.mean(np.square(errs))))

    gold_f2 = s2_sf_rmse(f2)
    rival_f2_acc = s2_sf_rmse(s2_estimate(d2, "acc_weighted")[1])
    rival_f2_dir = s2_sf_rmse(s2_estimate(d2, "direct")[1])
    rival_f2_lin = s2_sf_rmse(s2_estimate(d2, "ofs_linear_signal")[1])

    # F3: Pre-alert upstream lead z-score contrast on historical cascades:
    #     For cascades where qr_merchant crosses z_how >= 4.0 at minute t_q (and qr_merchant is NOT earliest),
    #     mean over [t_q - 4, t_q - 1] of max(z_outbound, z_gig) minus z_qr_merchant.
    bg = d3["bg"]
    mu_how = {r: np.mean(bg[r], axis=1) for r in RAILS}
    sd_how = {r: np.std(bg[r], axis=1, ddof=1) for r in RAILS}
    pre_contrasts = []
    for c in d3["cascades"]:
        how = c["how"]
        z_how = np.array([(c["mat"][ri] - mu_how[r][how]) / sd_how[r][how] for ri, r in enumerate(RAILS)])
        hits_qr = np.where(z_how[1] >= 4.0)[0]
        if len(hits_qr) == 0:
            continue
        tq = int(hits_qr[0])
        if tq < 5:
            continue
        up_pre = float(np.mean(np.maximum(z_how[2, tq - 4 : tq], z_how[3, tq - 4 : tq])))
        qr_pre = float(np.mean(z_how[1, tq - 4 : tq]))
        pre_contrasts.append(up_pre - qr_pre)
    obs_f3 = float(np.mean(pre_contrasts))
    # Golden origin-propagation predicts mean lead excess ~ (p_remit+p_gig)*orig_z_mean + noise_max_order
    # Estimate model-implied F3 from fitted CUSUM jumps on cascades attributed to outbound_remit / gig_payout
    gold_pre = []
    for c in d3["cascades"]:
        how = c["how"]
        z_how = np.array([(c["mat"][ri] - mu_how[r][how]) / sd_how[r][how] for ri, r in enumerate(RAILS)])
        cand = []
        for ri, r in enumerate(RAILS):
            t_on, jmp = cusum_step_onset(z_how[ri], min_jump=1.85, win_post=10)
            if t_on is not None:
                cand.append((t_on, -jmp, ri, jmp))
        if not cand:
            continue
        t_on, _, orig_i, jmp = min(cand)
        hits_qr = np.where(z_how[1] >= 4.0)[0]
        if len(hits_qr) > 0 and int(hits_qr[0]) >= 5:
            gold_pre.append(jmp if orig_i in (2, 3) and t_on < int(hits_qr[0]) else 0.0)
    gold_f3 = float(np.mean(gold_pre))
    rival_f3_pkz = 0.0  # Victim-as-source predicts 0.0 upstream pre-spike excess before qr_merchant!

    def fal_err(e1, e2, e3):
        return math.sqrt((e1 / 0.025) ** 2 + (e2 / 0.008) ** 2 + (e3 / 0.15) ** 2)

    g_fal = fal_err(gold_f1 - obs_f1, gold_f2, gold_f3 - obs_f3)
    r_fal_s1 = fal_err(rival_f1_locf - obs_f1, gold_f2, gold_f3 - obs_f3)
    r_fal_s2 = fal_err(gold_f1 - obs_f1, rival_f2_acc, gold_f3 - obs_f3)
    r_fal_s3 = fal_err(gold_f1 - obs_f1, gold_f2, rival_f3_pkz - obs_f3)
    r_fal_ref = fal_err(rival_f1_locf - obs_f1, rival_f2_acc, rival_f3_pkz - obs_f3)

    # Diagnostics
    _, f2_free = s2_estimate(d2, "cross_free_beta")
    print(f"[DIAG] Step 1 MMPP occupancy pi1: " + ", ".join(f"{r}={f1[r][4]:.4f} (nu1/nu0={f1[r][3]/f1[r][2]:.2f}x)" for r in RAILS))
    print(f"[DIAG] Step 2 recovered e_hat: " + ", ".join(f"{f}={f2['e_hat'][f]:.4f}" for f in FEEDS))
    print(f"[DIAG] Step 2 free-exponent beta_hat = {f2_free['curve'][3]:.4f} (theoretical 2.0000)")
    print(f"[DIAG] Step 3 CUSUM origin attribution accuracy = {acc3*100:.1f}% across {N_CASCADES} cascades")
    print(f"[DIAG] Falsification: F1 obs={obs_f1:.4f} gold={gold_f1:.4f} rival={rival_f1_locf:.4f} | "
          f"F2 sf-RMSE gold={gold_f2:.4f} acc={rival_f2_acc:.4f} lin={rival_f2_lin:.4f} dir={rival_f2_dir:.4f} | "
          f"F3 obs={obs_f3:.3f} gold={gold_f3:.3f} rival={rival_f3_pkz:.3f}")
    print(f"[DIAG] Composite falsification error: golden={g_fal:.2f} vs S1={r_fal_s1:.2f} ({r_fal_s1/g_fal:.1f}x), "
          f"S2={r_fal_s2:.2f} ({r_fal_s2/g_fal:.1f}x), S3={r_fal_s3:.2f} ({r_fal_s3/g_fal:.1f}x), reflex={r_fal_ref:.2f} ({r_fal_ref/g_fal:.1f}x)")
    print("[DIAG] Layer-by-Layer Golden vs Hurried / OFS (AUD M):")
    for rule in RULES:
        print(
            f"  {rule:12s}: L1 {g1[rule]:5.2f} (ff {h1_ff[rule]:5.2f}, ctmc {h1_ctmc[rule]:5.2f}, dir {h1_dir[rule]:5.2f}, ofs {h1_ofs[rule]:5.2f}) | "
            f"L2 {g2[rule]:5.2f} (acc {h2_acc[rule]:5.2f}, ofs {h2_ofs[rule]:5.2f}, dir {h2_dir[rule]:5.2f}) | "
            f"L3 {g3[rule]:5.2f} (pkz {h3_pkz[rule]:5.2f}, ofs {h3_ofs[rule]:5.2f}) | "
            f"TOT {golden[rule]:5.2f} vs {CEILING_AUD_M:.2f} (ref {lat['S1+S2+S3'][rule]:5.2f})"
        )

    # Block-diagonal per-step figures (3 moving candidate rules per step -> 8.33 pts each = 25/25/25)
    def fig_l1(fid, rule):
        return {
            "id": fid,
            "step": "Step1",
            "weight": 1.0,
            "golden": g1[rule],
            "family": fam_c1[rule],
            "lattice": {
                "S1": h1_ff[rule],
                "S2": g1[rule],
                "S3": g1[rule],
                "S1+S2": h1_ff[rule],
                "S1+S3": h1_ff[rule],
                "S2+S3": g1[rule],
                "S1+S2+S3": h1_ff[rule],
            },
            "routes": {
                "direct": h1_dir[rule],
                "rigorous": h1_ctmc[rule],
                "generous": h1_over[rule],
                "hedge": h1_dir[rule],
                "cutoff": h1_r4[rule],
            },
        }

    def fig_l2(fid, rule):
        return {
            "id": fid,
            "step": "Step2",
            "weight": 1.0,
            "golden": g2[rule],
            "family": fam_c2[rule],
            "lattice": {
                "S1": g2[rule],
                "S2": h2_acc[rule],
                "S3": g2[rule],
                "S1+S2": h2_acc[rule],
                "S1+S3": g2[rule],
                "S2+S3": h2_acc[rule],
                "S1+S2+S3": h2_acc[rule],
            },
            "routes": {
                "direct": h2_dir[rule],
                "rigorous": h2_acc[rule],
                "generous": h2_over[rule],
                "hedge": h2_dir[rule],
                "cutoff": h2_c35[rule],
            },
        }

    def fig_l3(fid, rule):
        return {
            "id": fid,
            "step": "Step3",
            "weight": 1.0,
            "golden": g3[rule],
            "family": fam_c3[rule],
            "lattice": {
                "S1": g3[rule],
                "S2": g3[rule],
                "S3": h3_pkz[rule],
                "S1+S2": g3[rule],
                "S1+S3": h3_pkz[rule],
                "S2+S3": h3_pkz[rule],
                "S1+S2+S3": h3_pkz[rule],
            },
            "routes": {
                "direct": h3_dir[rule],
                "rigorous": h3_pkz[rule],
                "generous": h3_over[rule],
                "hedge": h3_dir[rule],
                "cutoff": h3_hz[rule],
            },
        }

    spec = {
        "task": "task38",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": {
            rule: {
                "lines": [CEILING_AUD_M],
                "truth": truth[rule],
                "golden": golden[rule],
                "family": fam_tot[rule],
                "routes": {"direct": direct_tot[rule], "rigorous": rigorous_tot[rule]},
            }
            for rule in RULES
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Rule A",
                "said_out_loud": (
                    "Event-triggered perpetual-KYC wallet reviews arrive at sharply state-dependent "
                    "intensities across NPP rails, so raw review shares, forward-fill LOCF, and "
                    "non-informative CTMC recover visit-weighted shares rather than continuous occupancy."
                ),
                "steps_left": 4,
                "precedents": ["L97", "L08"],
                "sides": {"over": combine_tot(h1_over, g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(h1_ofs, g2, g3),
                    "figures": {
                        "F1_Keep": h1_ofs["Keep Current"],
                        "F1_RuleA": h1_ofs["Rule A"],
                        "F1_RuleB": h1_ofs["Rule B"],
                    },
                },
            },
            "S2": {
                "axis": "unit",
                "opens": "Rule B",
                "said_out_loud": (
                    "Each labelled fraud feed carries symmetric label flip noise recoverable from "
                    "unlabelled dual-reviewer concordance, and training information scales with the "
                    "square of signal (1 - 2e)^2 rather than raw count or accuracy."
                ),
                "steps_left": 4,
                "precedents": ["L20", "L22", "L86"],
                "sides": {"over": combine_tot(g1, h2_over, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, h2_ofs, g3),
                    "figures": {
                        "F2_Keep": h2_ofs["Keep Current"],
                        "F2_RuleA": h2_ofs["Rule A"],
                        "F2_RuleB": h2_ofs["Rule B"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": "Keep Current",
                "said_out_loud": (
                    "Multi-hop NPP mule cascades originate on upstream entry rails and amplify into "
                    "downstream cash-out rails minutes later, so the true originating rail is the "
                    "earliest departure from its own hour-of-week load norm, not the peak surge rail."
                ),
                "steps_left": 4,
                "precedents": ["L27", "L92"],
                "sides": {"over": combine_tot(g1, g2, h3_over)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, h3_ofs),
                    "figures": {
                        "F3_Keep": h3_ofs["Keep Current"],
                        "F3_RuleA": h3_ofs["Rule A"],
                        "F3_RuleB": h3_ofs["Rule B"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": (
                "Composite native-unit error across three observable archive diagnostics (F1 90-day "
                "next-review arrival contrast qr_merchant vs outbound_remit, F2 single-feed historical "
                "retraining curve RMSE, and F3 pre-spike upstream lead z-score contrast prior to qr_merchant crossing)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": g_fal,
            "rivals": {
                "S1_locf_ctmc": r_fal_s1,
                "S2_acc_weighted": r_fal_s2,
                "S3_peak_zscore": r_fal_s3,
                "reflex_all_three": r_fal_ref,
            },
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": {
                "none": (
                    "No shipped archive observes true continuous-time wallet occupancy, FY2027/28 live "
                    "detector leakage for the two newly proposed pools, or ground-truth cascade origin tags; "
                    "F1 to F3 score observable archive diagnostics only."
                )
            },
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "cutoff:gap90_drop35_flat2sd": rr_cutoff_alt1,
            "cutoff:midpoint_rawagree_highz": rr_cutoff_alt2,
            "cutoff:rev4_linsig_flat2sd": rr_cutoff_alt3,
        },
        "steps": {
            "Step1": {
                "title": "FY2027/28 persistent mule-wallet illicit outflows (AUD M) by rule via 2-state MMPP MLE",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "FY2027/28 real-time scam/ATO detector leakage (AUD M) by rule via noisy-label signal-squared scaling",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2027/28 multi-hop NPP cascade outflows (AUD M) by rule via hour-of-week earliest-onset attribution",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "figures": [
            fig_l1("F1_Keep", "Keep Current"),
            fig_l1("F1_RuleA", "Rule A"),
            fig_l1("F1_RuleB", "Rule B"),
            fig_l2("F2_Keep", "Keep Current"),
            fig_l2("F2_RuleA", "Rule A"),
            fig_l2("F2_RuleB", "Rule B"),
            fig_l3("F3_Keep", "Keep Current"),
            fig_l3("F3_RuleA", "Rule A"),
            fig_l3("F3_RuleB", "Rule B"),
        ],
    }

    # Margin, +/-20% forcing perturbations, and 5-seed stability diagnostics
    min_clr = min(abs(golden[r] - CEILING_AUD_M) for r in RULES)
    max_sp = max(max(abs(v - golden[r]) for v in fam_tot[r]) for r in RULES)
    print(f"[DIAG] Nearest clearance to AUD {CEILING_AUD_M:.2f}M = {min_clr:.2f} M vs max 64-variant spread = {max_sp:.2f} M (ratio = {min_clr/max(max_sp,1e-9):.2f}x)")

    def pick_rule(tot_map):
        for r in RULES:
            if tot_map[r] < CEILING_AUD_M:
                return r
        return "ESCALATE_NONE"

    g_pick = pick_rule(golden)
    print(f"[DIAG] Golden least-disruptive rule clearing AUD {CEILING_AUD_M:.2f}M: {g_pick} ({golden[g_pick]:.2f} M)")
    for k, m in lat.items():
        print(f"  Lattice {k:10s} -> pick={pick_rule(m):13s} ({', '.join(f'{r}={m[r]:.2f}' for r in RULES)})")

    forcing_ok = 0
    for lname, mult in [("L1", 0.8), ("L1", 1.2), ("L2", 0.8), ("L2", 1.2), ("L3", 0.8), ("L3", 1.2)]:
        p1 = {r: g1[r] * (mult if lname == "L1" else 1.0) for r in RULES}
        p2 = {r: g2[r] * (mult if lname == "L2" else 1.0) for r in RULES}
        p3 = {r: g3[r] * (mult if lname == "L3" else 1.0) for r in RULES}
        pt = combine_tot(p1, p2, p3)
        if pick_rule(pt) == g_pick:
            forcing_ok += 1
        else:
            print(f"[WARN] Forcing perturbation {lname}x{mult} flipped pick to {pick_rule(pt)}")
    print(f"[DIAG] +/-20% layer forcing perturbations holding exact call ({g_pick}): {forcing_ok}/6")

    # 5-seed stability check (3802..3806)
    seed_ok = 0
    for sd in range(SEED, SEED + 5):
        srng = np.random.default_rng(sd)
        sd1, _, _ = simulate_s1(srng)
        sd2, _ = simulate_s2(srng)
        sd3, _, _ = simulate_s3(srng)
        sg1 = s1_estimate(sd1, "golden")[0]
        sg2 = s2_estimate(sd2, "golden")[0]
        sg3 = s3_estimate(sd3, "golden")[0]
        stot = combine_tot(sg1, sg2, sg3)
        spick = pick_rule(stot)
        if spick == g_pick and all((stot[r] < CEILING_AUD_M) == (golden[r] < CEILING_AUD_M) for r in RULES):
            seed_ok += 1
        else:
            print(f"[WARN] Seed {sd} flipped to {spick}: {stot}")
    print(f"[DIAG] Multi-seed stability ({SEED}..{SEED+4}): {seed_ok}/5 exact band & call matches")

    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
