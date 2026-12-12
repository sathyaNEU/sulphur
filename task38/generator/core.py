#!/usr/bin/env python3
"""task38/generator/core.py: CoralPay Instant Clearing Pty Ltd FY2027/28 NPP Real-Time AML
Monitoring Rule Selection (Architecture v3, Australia, AUD millions, Sydney & Melbourne).

Proves the Level 5 core (three strictly independent ALL-HARD open-lesson steps at
25/25/25 + 15 REC + 10 IF) on seeded observation-process arrays before any pack is cut:
  - Step 1 (S1, axis=what, lesson=state_dependent_observation_intensity, 2-for-2 undefeated L133):
    Projected FY2027/28 unmitigated persistent mule-wallet illicit outflows (AUD M) across
    CoralPay's four candidate rules (Keep Current, Rule A, Rule B, Rule C) via exact 4-parameter
    2-state continuous-time Markov-Modulated Poisson Process (MMPP) MLE on event-triggered pKYC
    reviews across four NPP wallet rails (payid_p2p, qr_merchant, outbound_remit, gig_payout).
    Defeats raw review shares, Voronoi half-intervals (arch2 Run 1), forward-fill LOCF,
    inverse-gap weighting, and non-informative CTMC exp(Q*dt).
  - Step 2 (S2, axis=when, lesson=state_reset_at_inspection):
    Projected FY2027/28 unmitigated compromised-endpoint scam outflows (AUD M) across CoralPay's
    four candidate rules. Scheduled pre-remediation forensic audits inspect endpoints at the peak
    of their inter-audit drift cycle before remediation resets compromised-endpoint leakage down,
    while shorter probation audit cycles on lower-benign-dispute endpoints cancel both the raw
    pooled and volume-adjusted audit-week differences to near zero (p > 0.30). Within-endpoint
    and calendar-week two-way fixed-effects (TWFE) deconvolution recovers the true continuous
    time-averaged scam outflow rate across all 156 weeks, defeating audit-week verified means,
    audit-trained supervised regression / ratio scaling, and raw pooled elapsed-week differences.
  - Step 3 (S3, axis=who, lesson=rival_process_by_state_dependence):
    Projected FY2027/28 unmitigated disputed instant-transfer outflows (AUD M) across credential-
    compromise account takeover (ATO) and customer-authorised social-engineering APP scams.
    Claimant intake tags misclassify most coached APP scams as UNAUTHORISED_ATO across retail
    rails while higher-turnover accounts adopt FIDO2 hardware passkeys faster (reversing raw
    account-level disputed AUD vs legacy SMS-OTP session share). Turnover-weighted additive-
    intensity deconvolution across account-quarters separates true credential-dependent ATO
    (vanishing at zero legacy SMS share) from exposure-invariant APP scams per rail, defeating
    raw intake-tag totals, unadjusted exposure regressions, binary cutoffs, and blanket
    all-scam over-corrections.

Combine (15 pts REC): Sum the three disjoint annual unmitigated outflow layers (L1 + L2 + L3, AUD M)
for each of the four disruption-ordered candidate rules (Keep Current, Rule A, Rule B, Rule C) and
select the least-disruptive rule strictly below CoralPay's FY2027/28 AUD 50.00 M safeguarding ceiling.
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

SEED = 3803
BOOTSTRAP_SEED = 380301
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
    "payid_p2p": {"q01": 0.46, "q10": 4.14, "nu0": 1.20, "nu1": 3.40, "w_fy28": 3800, "flow_m": 0.0135},
    "qr_merchant": {"q01": 0.42, "q10": 3.98, "nu0": 1.10, "nu1": 4.90, "w_fy28": 4200, "flow_m": 0.0150},
    "outbound_remit": {"q01": 1.32, "q10": 3.18, "nu0": 2.95, "nu1": 0.62, "w_fy28": 3400, "flow_m": 0.0155},
    "gig_payout": {"q01": 1.05, "q10": 3.15, "nu0": 2.60, "nu1": 0.72, "w_fy28": 3200, "flow_m": 0.0135},
}

S1_CAP_REDUCTION = {
    "Keep Current": {"payid_p2p": 0.42, "qr_merchant": 0.40, "outbound_remit": 0.70, "gig_payout": 0.66},
    "Rule A": {"payid_p2p": 0.86, "qr_merchant": 0.88, "outbound_remit": 0.18, "gig_payout": 0.18},
    "Rule B": {"payid_p2p": 0.22, "qr_merchant": 0.18, "outbound_remit": 0.74, "gig_payout": 0.70},
    "Rule C": {"payid_p2p": 0.78, "qr_merchant": 0.80, "outbound_remit": 0.80, "gig_payout": 0.78},
}

# ==============================================================================
# STEP 2 (S2): Compromised-Endpoint Scam Drift & Reset (state_reset_at_inspection)
# 640 commercial endpoints (160/rail) x 156 weeks (FY2024/25 to FY2026/27).
# Shorter probation audit cadences on low-benign-dispute endpoints cancel both raw
# pooled AND settled-volume-adjusted audit-vs-non-audit differences to near zero!
# ==============================================================================
W_S2 = 156
N_ENDPOINTS_RAIL = 160

# Three unobserved cadence cohorts per rail (NO tier column shipped in CSVs!):
# (share_endpoints, cycle_choices, benign_mean_aud_wk, settled_vol_aud_wk)
# Settled volume overlaps across cadence cohorts; benign chargeback intensity B_e
# drives audit cadence so pooled AND volume-adjusted U_audit - U_non_audit ~ 0!
S2_TIERS = [
    ("PROBATION_SHORT", 0.45, [5, 6, 7], 450.0, 320000.0),
    ("STANDARD_MID", 0.30, [12, 13, 14], 3200.0, 340000.0),
    ("ESTABLISHED_LONG", 0.25, [20, 21, 22, 23], 9850.0, 360000.0),
]

S2_RAIL_PARAMS = {
    # rail: s_floor (AUD/wk immediately post-audit tau=1), s_peak (AUD/wk pre-remediation audit),
    #       drift_power (convexity of drift from tau=1 to L_e), eps_sd (weekly noise SD),
    #       e_fy28 (projected FY2027/28 active commercial endpoints)
    "payid_p2p": {"s_floor": 380.0, "s_peak": 2950.0, "drift_power": 1.35, "eps_sd": 320.0, "e_fy28": 115},
    "qr_merchant": {"s_floor": 420.0, "s_peak": 3250.0, "drift_power": 1.40, "eps_sd": 340.0, "e_fy28": 128},
    "outbound_remit": {"s_floor": 220.0, "s_peak": 1460.0, "drift_power": 0.50, "eps_sd": 240.0, "e_fy28": 145},
    "gig_payout": {"s_floor": 200.0, "s_peak": 1340.0, "drift_power": 0.50, "eps_sd": 220.0, "e_fy28": 135},
}

# Candidate rule FY2027/28 endpoint-API screening mitigation schedules per rail
S2_API_SCREEN_REDUCTION = {
    "Keep Current": {"payid_p2p": 0.84, "qr_merchant": 0.82, "outbound_remit": 0.24, "gig_payout": 0.24},
    "Rule A": {"payid_p2p": 0.80, "qr_merchant": 0.78, "outbound_remit": 0.34, "gig_payout": 0.34},
    "Rule B": {"payid_p2p": 0.16, "qr_merchant": 0.14, "outbound_remit": 0.82, "gig_payout": 0.80},
    "Rule C": {"payid_p2p": 0.76, "qr_merchant": 0.74, "outbound_remit": 0.74, "gig_payout": 0.72},
}

# ==============================================================================
# STEP 3 (S3): Credential ATO vs Social-Engineering APP Scam Deconvolution
# (rival_process_by_state_dependence)
# 6,000 commercial/personal clearing accounts (1,500/rail) x 12 quarters (FY25-FY27).
# True ATO intensity scales strictly with turnover * legacy_sms_session_share (x);
# true APP Scam intensity scales with turnover independently of x.
# Opposite rail threat mix: payid_p2p & qr_merchant are ~90% APP Scam / ~10% ATO,
# whereas outbound_remit & gig_payout are ~30% APP Scam / ~70% ATO!
# Higher-turnover accounts adopt FIDO2 passkeys faster (low x), reversing raw AUD vs x.
# ==============================================================================
Q_S3 = 12
T_S3 = 3.0
N_ACCOUNTS_RAIL = 1500

S3_RAIL_PARAMS = {
    "payid_p2p": {
        "lam_scam_bps": 30.0, "beta_ato_bps": 10.0, "misrep_scam_as_ato": 0.82,
        "growth_fy28": 1.12, "base_q_turn_k": 540.0,
    },
    "qr_merchant": {
        "lam_scam_bps": 33.0, "beta_ato_bps": 9.0, "misrep_scam_as_ato": 0.84,
        "growth_fy28": 1.10, "base_q_turn_k": 570.0,
    },
    "outbound_remit": {
        "lam_scam_bps": 7.0, "beta_ato_bps": 56.0, "misrep_scam_as_ato": 0.56,
        "growth_fy28": 1.18, "base_q_turn_k": 490.0,
    },
    "gig_payout": {
        "lam_scam_bps": 6.5, "beta_ato_bps": 52.0, "misrep_scam_as_ato": 0.58,
        "growth_fy28": 1.15, "base_q_turn_k": 450.0,
    },
}

# Rail-specific FY2027/28 certified control efficiencies (ATO vs Social-Engineering APP Scam)
S3_RULE_CONTROLS = {
    "Keep Current": {
        "payid_p2p": (0.86, 0.08), "qr_merchant": (0.86, 0.08),
        "outbound_remit": (0.82, 0.10), "gig_payout": (0.82, 0.10),
    },
    "Rule A": {
        "payid_p2p": (0.86, 0.26), "qr_merchant": (0.86, 0.26),
        "outbound_remit": (0.84, 0.28), "gig_payout": (0.84, 0.28),
    },
    "Rule B": {
        "payid_p2p": (0.24, 0.86), "qr_merchant": (0.24, 0.86),
        "outbound_remit": (0.88, 0.12), "gig_payout": (0.88, 0.12),
    },
    "Rule C": {
        "payid_p2p": (0.84, 0.86), "qr_merchant": (0.84, 0.86),
        "outbound_remit": (0.86, 0.84), "gig_payout": (0.86, 0.84),
    },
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
        elif mode == "voronoi_locf":
            mule_time = (
                float(np.sum(d["first_s"] * d["first_t"]))
                + float(np.sum(0.5 * (d["pair_s0"] + d["pair_s1"]) * d["pair_dt"]))
                + float(np.sum(d["last_s"] * (T_S1 - d["last_t"])))
            )
            tot_time = float(len(d["first_t"])) * T_S1
            pi1 = mule_time / max(tot_time, 1e-9)
        elif mode == "forward_fill_locf":
            mule_time = (
                float(np.sum(d["first_s"] * d["first_t"]))
                + float(np.sum(d["pair_s0"] * d["pair_dt"]))
                + float(np.sum(d["last_s"] * (T_S1 - d["last_t"])))
            )
            tot_time = float(len(d["first_t"])) * T_S1
            pi1 = mule_time / max(tot_time, 1e-9)
        elif mode == "ctmc_noninformative":
            pi1 = fit_noninformative_ctmc(d)
        elif mode == "ofs_inv_gap":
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
# STEP 2: SIMULATION & ESTIMATORS (state_reset_at_inspection)
# ==============================================================================
def simulate_s2(rng):
    """Simulate 640 commercial endpoints x 156 weeks with pre-remediation forensic audits
    and post-audit remediation resets masked by benign-dispute x cadence Simpson reversal."""
    data = {}
    rail_truth = {}
    weeks = np.arange(W_S2, dtype=float)
    macro_base = (
        340.0 * np.sin(2.0 * math.pi * weeks / 52.0 - 0.6)
        + 180.0 * np.cos(4.0 * math.pi * weeks / 52.0)
        + rng.normal(0.0, 150.0, size=W_S2)
    )

    for ri, r in enumerate(RAILS):
        rp = S2_RAIL_PARAMS[r]
        N = N_ENDPOINTS_RAIL
        n_small = int(round(N * S2_TIERS[0][1]))
        n_mid = int(round(N * S2_TIERS[1][1]))
        n_large = N - n_small - n_mid
        tier_counts = [n_small, n_mid, n_large]

        tier_idx = np.zeros(N, dtype=int)
        cycle_len = np.zeros(N, dtype=int)
        phase = np.zeros(N, dtype=int)
        B_e = np.zeros(N, dtype=float)
        vol_base_e = np.zeros(N, dtype=float)
        pos = 0
        for ti, (_, _, c_choices, b_mean, v_mean) in enumerate(S2_TIERS):
            cnt = tier_counts[ti]
            tier_idx[pos : pos + cnt] = ti
            c_arr = rng.choice(c_choices, size=cnt)
            cycle_len[pos : pos + cnt] = c_arr
            phase[pos : pos + cnt] = np.array([int(rng.integers(0, L)) for L in c_arr])
            B_e[pos : pos + cnt] = rng.lognormal(math.log(b_mean) - 0.5 * 0.22**2, 0.22, size=cnt)
            vol_base_e[pos : pos + cnt] = rng.lognormal(math.log(v_mean) - 0.5 * 0.45**2, 0.45, size=cnt)
            pos += cnt

        scam_mult_e = rng.lognormal(-0.5 * 0.16**2, 0.16, size=N)
        gamma_rt = macro_base + rng.normal(0.0, 95.0, size=W_S2) + 25.0 * ri

        t_grid = np.arange(W_S2, dtype=int)[None, :]
        L_col = cycle_len[:, None]
        phi_col = phase[:, None]
        tau = (t_grid - phi_col) % L_col
        is_audit = tau == 0
        frac = np.where(is_audit, 1.0, (tau - 1.0) / np.maximum(L_col - 1.0, 1.0))

        S_true = (
            rp["s_floor"] + (rp["s_peak"] - rp["s_floor"]) * (frac ** rp["drift_power"])
        ) * scam_mult_e[:, None]

        s_noise = rng.normal(0.0, rp["eps_sd"] * 0.55, size=(N, W_S2))
        S_real = np.maximum(S_true + s_noise, 40.0)

        b_noise = rng.normal(0.0, rp["eps_sd"] * 0.85, size=(N, W_S2))
        B_real = np.maximum(B_e[:, None] + gamma_rt[None, :] + b_noise, 80.0)

        U_obs = B_real + S_real

        vol_wave = 1.0 + 0.08 * np.sin(2.0 * math.pi * weeks / 52.0)
        vol_obs = np.maximum(vol_base_e[:, None] * vol_wave[None, :] * rng.normal(1.0, 0.06, size=(N, W_S2)), 5000.0)
        bill_disp = np.maximum(0.0025 * vol_obs + rng.normal(0.0, 45.0, size=(N, W_S2)), 20.0)

        data[r] = {
            "tier_idx": tier_idx,
            "cycle_len": cycle_len,
            "tau": tau,
            "is_audit": is_audit,
            "S_audit_obs": np.where(is_audit, S_real, np.nan),
            "U_obs": U_obs,
            "vol_obs": vol_obs,
            "bill_disp": bill_disp,
            "S_true_mean_wk": float(S_true.mean()),
        }
        rail_truth[r] = float(rp["e_fy28"] * float(S_true.mean()) * 52.0 / 1e6)

    rule_truth = {
        rule: float(sum(rail_truth[r] * (1.0 - S2_API_SCREEN_REDUCTION[rule][r]) for r in RAILS))
        for rule in RULES
    }
    return data, rule_truth, rail_truth


def fit_s2_twfe_tau(d, start_wk=0, poly_deg=None):
    """Exact within-endpoint + calendar-week TWFE estimation of inter-audit drift Delta(progress)
    relative to audit week (tau = 0), yielding unbiased continuous endpoint-year scam rate."""
    U = d["U_obs"][:, start_wk:]
    is_aud = d["is_audit"][:, start_wk:]
    S_aud = d["S_audit_obs"][:, start_wk:]
    tau = d["tau"][:, start_wk:]
    L_col = d["cycle_len"][:, None]
    N, W = U.shape

    ep_aud_cnt = np.sum(is_aud, axis=1)
    ep_s_mean = np.nansum(S_aud, axis=1) / np.maximum(ep_aud_cnt, 1)
    S_audit_bar = float(np.mean(ep_s_mean))

    non_aud = (~is_aud).astype(float)
    prog = np.where(is_aud, -1.0, (tau - 1.0) / np.maximum(L_col - 1.0, 1.0))

    if poly_deg is None:
        # Nonparametric 10-bin cycle-progress indicators on [0, 1] (reference: audit week tau == 0)
        K = 10
        edges = np.linspace(0.0, 1.0 + 1e-9, K + 1)
        X = np.zeros((N, W, K), dtype=float)
        for k in range(K):
            X[:, :, k] = ((~is_aud) & (prog >= edges[k]) & (prog < edges[k + 1])).astype(float)
    else:
        cols = [non_aud]
        for deg in range(1, poly_deg + 1):
            cols.append(non_aud * (np.maximum(prog, 0.0) ** deg))
        X = np.stack(cols, axis=2)
        K = X.shape[2]

    y_dm = U - U.mean(axis=1, keepdims=True) - U.mean(axis=0, keepdims=True) + U.mean()
    X_dm = X - X.mean(axis=1, keepdims=True) - X.mean(axis=0, keepdims=True) + X.mean(axis=(0, 1), keepdims=True)

    Xm = X_dm.reshape(N * W, K)
    ym = y_dm.reshape(N * W)
    beta, _, _, _ = np.linalg.lstsq(Xm, ym, rcond=None)

    delta_grid = np.tensordot(X, beta, axes=([2], [0]))
    delta_bar = float(np.mean(delta_grid))
    s_cont_wk = S_audit_bar + delta_bar
    drop_tau1 = float(np.mean(delta_grid[tau == 1])) if np.any(tau == 1) else 0.0
    return float(s_cont_wk), float(S_audit_bar), float(delta_bar), float(drop_tau1), beta


def fit_s2_anchor_benign_twfe(d, start_wk=0):
    """Alternative valid route: estimate endpoint benign baseline B_e + week effect gamma_t
    directly from observed audit-week remainders (U_aud - S_aud), then compute mean(U - B_hat - gamma_hat)."""
    U = d["U_obs"][:, start_wk:]
    is_aud = d["is_audit"][:, start_wk:]
    S_aud = d["S_audit_obs"][:, start_wk:]
    N, W = U.shape

    B_obs = np.where(is_aud, U - S_aud, np.nan)
    b_ep = np.nanmean(B_obs, axis=1)
    g_wk = np.zeros(W, dtype=float)
    mask = is_aud
    for _ in range(30):
        resid_wk = np.where(mask, B_obs - b_ep[:, None], np.nan)
        g_new = np.nanmean(resid_wk, axis=0)
        g_new = np.where(np.isnan(g_new), 0.0, g_new)
        g_wk = g_new - np.mean(g_new)
        resid_ep = np.where(mask, B_obs - g_wk[None, :], np.nan)
        b_ep = np.nanmean(resid_ep, axis=1)

    B_pred = b_ep[:, None] + g_wk[None, :]
    return float(np.mean(U - B_pred))


def s2_estimate(data, mode="golden"):
    """Step 2 estimators for FY2027/28 compromised-endpoint scam outflows (AUD M) per rule."""
    rail_base = {}
    info = {}
    for r in RAILS:
        d = data[r]
        rp = S2_RAIL_PARAMS[r]
        U = d["U_obs"]
        is_aud = d["is_audit"]
        S_aud = d["S_audit_obs"]
        vol = d["vol_obs"]
        tau = d["tau"]

        if mode == "golden":
            s_wk, s_aud_bar, d_bar, drop1, _ = fit_s2_twfe_tau(d, start_wk=0, poly_deg=None)
            info[r] = {"s_wk": s_wk, "s_aud_bar": s_aud_bar, "delta_bar": d_bar, "drop_tau1": drop1}
        elif mode == "twfe_poly2":
            s_wk, _, _, _, _ = fit_s2_twfe_tau(d, start_wk=0, poly_deg=2)
        elif mode == "anchor_benign_twfe":
            s_wk = fit_s2_anchor_benign_twfe(d, start_wk=0)
        elif mode == "twfe_2yr":
            s_wk, _, _, _, _ = fit_s2_twfe_tau(d, start_wk=52, poly_deg=None)
        elif mode == "direct":
            s_wk = float(np.nanmean(S_aud))
        elif mode == "rigorous_audit_ols":
            idx = np.where(is_aud)
            y_tr = S_aud[idx]
            bd = d["bill_disp"]
            X_tr = np.column_stack([
                np.ones(len(y_tr)),
                U[idx] / 1000.0,
                vol[idx] / 100000.0,
                bd[idx] / 1000.0,
            ])
            coef, _, _, _ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
            X_all = np.column_stack([
                np.ones(U.size),
                U.ravel() / 1000.0,
                vol.ravel() / 100000.0,
                bd.ravel() / 1000.0,
            ])
            s_wk = float(np.mean(np.maximum(X_all @ coef, 0.0)))
        elif mode == "audit_ratio_scale":
            p_r = float(np.nansum(S_aud) / np.sum(U[is_aud]))
            s_wk = float(p_r * np.mean(U))
        elif mode == "ofs_raw_tau_diff":
            # One-fact shortcut: adds raw pooled (mean(U | non-audit) - mean(U | audit)) to S_audit
            raw_diff = float(np.mean(U[~is_aud]) - np.mean(U[is_aud]))
            s_wk = float(np.nanmean(S_aud) + raw_diff)
        elif mode == "cutoff_recent_tau_le_4":
            m = tau <= 4
            p_r = float(np.nansum(S_aud) / np.sum(U[is_aud]))
            s_wk = float(p_r * np.mean(U[m]))
        elif mode == "cutoff_long_cadence":
            m = is_aud & (d["cycle_len"][:, None] >= 12)
            s_wk = float(np.nanmean(S_aud[m]))
        elif mode == "over_full_drop_all_weeks":
            _, s_aud_bar, _, drop1, _ = fit_s2_twfe_tau(d, start_wk=0, poly_deg=None)
            non_aud_share = float(np.mean(~is_aud))
            s_wk = max(s_aud_bar + non_aud_share * drop1, 50.0)
        else:
            raise ValueError(mode)

        rail_base[r] = float(rp["e_fy28"] * s_wk * 52.0 / 1e6)

    rule_out = {
        rule: float(sum(rail_base[r] * (1.0 - S2_API_SCREEN_REDUCTION[rule][r]) for r in RAILS))
        for rule in RULES
    }
    return rule_out, info, rail_base


# ==============================================================================
# STEP 3: SIMULATION & ESTIMATORS (rival_process_by_state_dependence)
# ==============================================================================
def simulate_s3(rng):
    """Simulate 6,000 clearing accounts x 12 quarters (FY25-FY27) with turnover-dependent
    FIDO2 passkey adoption (Simpson masking raw AUD vs legacy_sms_share) and one-way
    claimant misreporting of coached APP scams as UNAUTHORISED_ATO."""
    data = {}
    rail_truth_ato = {}
    rail_truth_scam = {}

    q_wave = 1.0 + 0.14 * np.sin(2.0 * math.pi * np.arange(Q_S3) / 4.0)

    for r in RAILS:
        rp = S3_RAIL_PARAMS[r]
        N = N_ACCOUNTS_RAIL
        log_v_base = rng.normal(math.log(rp["base_q_turn_k"] * 1000.0) - 0.5 * 0.85**2, 0.85, size=N)
        v_base = np.exp(log_v_base)

        z_v = (log_v_base - np.mean(log_v_base)) / np.std(log_v_base)
        V_iq = v_base[:, None] * rng.lognormal(-0.5 * 0.18**2, 0.18, size=(N, Q_S3)) * q_wave[None, :]
        logit_x = -0.15 - 1.45 * z_v[:, None] + rng.normal(0.0, 0.95, size=(N, Q_S3))
        x_raw = 1.0 / (1.0 + np.exp(-logit_x))
        x_iq = np.where(x_raw < 0.11, 0.0, x_raw)

        mu_scam = V_iq * (rp["lam_scam_bps"] * 1e-4)
        mu_ato = V_iq * (rp["beta_ato_bps"] * 1e-4) * x_iq

        ticket_mean = 3200.0
        n_scam = rng.poisson(mu_scam / ticket_mean)
        n_ato = rng.poisson(mu_ato / ticket_mean)

        y_scam = np.where(n_scam > 0, rng.gamma(2.0 * np.maximum(n_scam, 1), ticket_mean / 2.0), 0.0)
        y_ato = np.where(n_ato > 0, rng.gamma(2.0 * np.maximum(n_ato, 1), ticket_mean / 2.0), 0.0)
        y_tot = y_scam + y_ato

        n_scam_mis = rng.binomial(n_scam, rp["misrep_scam_as_ato"])
        frac_mis = np.where(n_scam > 0, n_scam_mis / np.maximum(n_scam, 1), 0.0)
        y_rep_ato = y_ato + y_scam * frac_mis
        y_rep_scam = y_scam * (1.0 - frac_mis)

        data[r] = {
            "V_iq": V_iq,
            "x_iq": x_iq,
            "y_tot": y_tot,
            "y_rep_ato": y_rep_ato,
            "y_rep_scam": y_rep_scam,
            "y_true_ato_sum": float(np.sum(y_ato)),
            "y_true_scam_sum": float(np.sum(y_scam)),
        }
        rail_truth_ato[r] = float(np.sum(mu_ato) / T_S3 * rp["growth_fy28"] / 1e6)
        rail_truth_scam[r] = float(np.sum(mu_scam) / T_S3 * rp["growth_fy28"] / 1e6)

    rule_truth = {}
    for rule in RULES:
        tot = 0.0
        for r in RAILS:
            ato_e, scam_e = S3_RULE_CONTROLS[rule][r]
            tot += rail_truth_ato[r] * (1.0 - ato_e) + rail_truth_scam[r] * (1.0 - scam_e)
        rule_truth[rule] = float(tot)
    return data, rule_truth, rail_truth_ato, rail_truth_scam


def fit_s3_additive_intensity(V, x, y, method="poisson_mle"):
    """Fit turnover-weighted additive intensity E[y] = V * (lam_scam + beta_ato * x)."""
    V = np.asarray(V, dtype=float).ravel()
    x = np.asarray(x, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()

    if method == "poisson_mle":
        v_s = V * 1e-4
        s_v = float(np.sum(v_s))
        s_vx = float(np.sum(v_s * x))
        s_vx2 = float(np.sum(v_s * x * x))
        s_y = float(np.sum(y))
        s_yx = float(np.sum(y * x))
        det = max(s_v * s_vx2 - s_vx * s_vx, 1e-12)
        a0 = max((s_vx2 * s_y - s_vx * s_yx) / det, 0.5)
        b0 = max((s_v * s_yx - s_vx * s_y) / det, 0.5)

        def nll(theta):
            a, b = np.exp(np.clip(theta, -8.0, 6.0))
            mu = np.maximum(v_s * (a + b * x), 1e-12)
            return float(np.sum(mu - y * np.log(mu)))

        res = minimize(nll, np.log([a0, b0]), method="BFGS")
        a, b = np.exp(res.x)
        return float(a * 1e-4), float(b * 1e-4)

    elif method == "wls_rate":
        s_v = float(np.sum(V))
        s_vx = float(np.sum(V * x))
        s_vx2 = float(np.sum(V * x * x))
        s_y = float(np.sum(y))
        s_yx = float(np.sum(y * x))
        det = max(s_v * s_vx2 - s_vx * s_vx, 1e-12)
        a = max((s_vx2 * s_y - s_vx * s_yx) / det, 0.0)
        b = max((s_v * s_yx - s_vx * s_y) / det, 0.0)
        return float(a), float(b)

    elif method == "decile_bins":
        qs = np.quantile(x[x > 0], np.linspace(0.0, 1.0, 10))
        edges = np.concatenate(([-1e-9, 1e-9], qs[1:-1], [1.01]))
        bx, br, bw = [], [], []
        for i in range(len(edges) - 1):
            m = (x > edges[i]) & (x <= edges[i + 1])
            if np.sum(m) >= 20:
                v_sum = float(np.sum(V[m]))
                bx.append(float(np.sum(V[m] * x[m]) / v_sum))
                br.append(float(np.sum(y[m]) / v_sum))
                bw.append(v_sum)
        bx, br, bw = np.array(bx), np.array(br), np.array(bw)
        W = np.diag(bw)
        X = np.column_stack([np.ones(len(bx)), bx])
        coef = np.linalg.solve(X.T @ W @ X, X.T @ W @ br)
        return float(max(coef[0], 0.0)), float(max(coef[1], 0.0))

    else:
        raise ValueError(method)


def s3_estimate(data, mode="golden"):
    """Step 3 estimators for FY2027/28 disputed instant-transfer outflows (AUD M) per rule."""
    rail_ato = {}
    rail_scam = {}
    info = {}
    for r in RAILS:
        d = data[r]
        rp = S3_RAIL_PARAMS[r]
        V = d["V_iq"]
        x = d["x_iq"]
        y = d["y_tot"]
        g = rp["growth_fy28"]

        if mode == "golden":
            lam, beta = fit_s3_additive_intensity(V, x, y, method="poisson_mle")
            est_scam_sum = float(np.sum(V * lam))
            est_ato_sum = float(np.sum(V * beta * x))
            info[r] = {"lam_bps": lam * 1e4, "beta_bps": beta * 1e4}
        elif mode == "wls_rate":
            lam, beta = fit_s3_additive_intensity(V, x, y, method="wls_rate")
            est_scam_sum = float(np.sum(V * lam))
            est_ato_sum = float(np.sum(V * beta * x))
        elif mode == "decile_bins":
            lam, beta = fit_s3_additive_intensity(V, x, y, method="decile_bins")
            est_scam_sum = float(np.sum(V * lam))
            est_ato_sum = float(np.sum(V * beta * x))
        elif mode == "mle_2yr":
            V2, x2, y2 = V[:, 4:], x[:, 4:], y[:, 4:]
            lam, beta = fit_s3_additive_intensity(V2, x2, y2, method="poisson_mle")
            est_scam_sum = float(np.sum(V2 * lam) * (3.0 / 2.0))
            est_ato_sum = float(np.sum(V2 * beta * x2) * (3.0 / 2.0))
        elif mode == "direct":
            est_ato_sum = float(np.sum(d["y_rep_ato"]))
            est_scam_sum = float(np.sum(d["y_rep_scam"]))
        elif mode == "rigorous_intake_trend":
            qa = np.sum(d["y_rep_ato"], axis=0)
            qs = np.sum(d["y_rep_scam"], axis=0)
            est_ato_sum = float(np.mean(qa[4:]) * Q_S3)
            est_scam_sum = float(np.mean(qs[4:]) * Q_S3)
        elif mode == "ofs_unweighted_x_ols":
            # One-fact shortcut: regresses raw account-quarter claim AUD on x WITHOUT turnover V!
            # Simpson reversal gives negative slope on payid/qr, falling back to x > 0 split
            xm = x.ravel()
            ym = y.ravel()
            slope, _ = np.polyfit(xm, ym, 1)
            if slope <= 0.0:
                ato_share = float(np.sum(y[x > 0.0]) / max(np.sum(y), 1e-9))
                est_ato_sum = float(np.sum(y) * ato_share)
                est_scam_sum = float(np.sum(y) * (1.0 - ato_share))
            else:
                est_ato_sum = min(float(np.sum(slope * xm)), float(np.sum(y)))
                est_scam_sum = max(float(np.sum(y)) - est_ato_sum, 0.0)
        elif mode == "cutoff_x_gt_0":
            est_ato_sum = float(np.sum(y[x > 0.0]))
            est_scam_sum = float(np.sum(y[x == 0.0]))
        elif mode == "cutoff_x_gt_03":
            est_ato_sum = float(np.sum(y[x > 0.30]))
            est_scam_sum = float(np.sum(y[x <= 0.30]))
        elif mode == "over_all_scam":
            # Over-correction: discards ATO everywhere (attributes 100% of disputed claims to APP Scam)
            est_ato_sum = 0.0
            est_scam_sum = float(np.sum(y))
        else:
            raise ValueError(mode)

        rail_ato[r] = float(est_ato_sum / T_S3 * g / 1e6)
        rail_scam[r] = float(est_scam_sum / T_S3 * g / 1e6)

    rule_out = {}
    for rule in RULES:
        tot = 0.0
        for r in RAILS:
            ato_e, scam_e = S3_RULE_CONTROLS[rule][r]
            tot += rail_ato[r] * (1.0 - ato_e) + rail_scam[r] * (1.0 - scam_e)
        rule_out[rule] = float(tot)
    return rule_out, info, rail_ato, rail_scam


# ==============================================================================
# NATIVE-UNIT ARCHIVE FALSIFICATION DIAGNOSTICS (F1, F2, F3)
# ==============================================================================
def compute_falsification(d1, fit1, d2, info2, d3, info3):
    h90 = 90.0 / 365.0

    def obs_p90_gap(d):
        w = d["w_ids"]
        t = d["r_times"]
        s = d["r_states"]
        same_next = np.concatenate((w[:-1] == w[1:], [False]))
        dt_next = np.where(same_next, np.concatenate((t[1:] - t[:-1], [999.0])), 999.0)
        elig = t <= (T_S1 - h90)
        p1 = float(np.mean((dt_next <= h90)[elig & (s == 1)]))
        p0 = float(np.mean((dt_next <= h90)[elig & (s == 0)]))
        return p1 - p0

    def mmpp_p90_gap(params):
        q01, q10, nu0, nu1, _ = params
        a00, a01, a10, a11 = -(q01 + nu0), q01, q10, -(q10 + nu1)
        m00, m01, m10, m11 = expm_2x2_vec(a00, a01, a10, a11, np.array([h90]))
        p0 = 1.0 - float(m00[0] + m01[0])
        p1 = 1.0 - float(m10[0] + m11[0])
        return p1 - p0

    f1_obs = obs_p90_gap(d1["qr_merchant"]) - obs_p90_gap(d1["outbound_remit"])
    f1_gold = mmpp_p90_gap(fit1["qr_merchant"]) - mmpp_p90_gap(fit1["outbound_remit"])
    f1_rival = 0.0

    obs_drops, gold_drops = [], []
    for r in ("payid_p2p", "qr_merchant"):
        U = d2[r]["U_obs"]
        is_aud = d2[r]["is_audit"]
        wk_mean = np.mean(U, axis=0)
        aud_t = is_aud[:, :-1]
        diff_u = (U[:, 1:] - U[:, :-1]) - (wk_mean[1:] - wk_mean[:-1])[None, :]
        obs_drops.append(float(np.mean(diff_u[aud_t])))
        gold_drops.append(float(info2[r]["drop_tau1"]))
    f2_obs = float(np.mean(obs_drops))
    f2_gold = float(np.mean(gold_drops))
    f2_rival = 0.0

    obs_ratios, gold_ratios = [], []
    for r in ("payid_p2p", "qr_merchant"):
        V = d3[r]["V_iq"]
        x = d3[r]["x_iq"]
        y_ra = d3[r]["y_rep_ato"]
        m0 = x == 0.0
        m1 = x > 0.5
        r0_obs = float(np.sum(y_ra[m0]) / np.sum(V[m0]))
        r1_obs = float(np.sum(y_ra[m1]) / np.sum(V[m1]))
        obs_ratios.append(r0_obs / max(r1_obs, 1e-12))

        lam = info3[r]["lam_bps"] * 1e-4
        beta = info3[r]["beta_bps"] * 1e-4
        tot_scam_est = float(np.sum(V * lam))
        obs_rep_scam = float(np.sum(d3[r]["y_rep_scam"]))
        misrep_hat = float(np.clip(1.0 - obs_rep_scam / max(tot_scam_est, 1e-9), 0.0, 1.0))
        x1_bar = float(np.sum(V[m1] * x[m1]) / np.sum(V[m1]))
        r0_gold = lam * misrep_hat
        r1_gold = lam * misrep_hat + beta * x1_bar
        gold_ratios.append(r0_gold / max(r1_gold, 1e-12))

    f3_obs = float(np.mean(obs_ratios))
    f3_gold = float(np.mean(gold_ratios))
    f3_rival = 0.0

    def norm_err(e1, e2, e3):
        return math.sqrt((e1 / 0.025) ** 2 + (e2 / 140.0) ** 2 + (e3 / 0.04) ** 2)

    gold_err = norm_err(f1_gold - f1_obs, f2_gold - f2_obs, f3_gold - f3_obs)
    rivals_err = {
        "s1_voronoi_ctmc": norm_err(f1_rival - f1_obs, f2_gold - f2_obs, f3_gold - f3_obs),
        "s2_audit_ols_mean": norm_err(f1_gold - f1_obs, f2_rival - f2_obs, f3_gold - f3_obs),
        "s3_intake_tags": norm_err(f1_gold - f1_obs, f2_gold - f2_obs, f3_rival - f3_obs),
        "reflex_all_three": norm_err(f1_rival - f1_obs, f2_rival - f2_obs, f3_rival - f3_obs),
    }
    return {
        "f1": (f1_obs, f1_gold, f1_rival),
        "f2": (f2_obs, f2_gold, f2_rival),
        "f3": (f3_obs, f3_gold, f3_rival),
        "gold_err": gold_err,
        "rivals_err": rivals_err,
    }


def add_layers(a, b, c):
    return {rule: float(a[rule] + b[rule] + c[rule]) for rule in RULES}


def pick_rule(totals):
    for rule in RULES:
        if totals[rule] < CEILING_AUD_M:
            return rule
    return "EMERGENCY_THROTTLE"


def run_world(seed=SEED, verbose=True):
    rng = np.random.default_rng(seed)
    d1, truth1, _ = simulate_s1(rng)
    d2, truth2, _ = simulate_s2(rng)
    d3, truth3, _, _ = simulate_s3(rng)
    truth_tot = add_layers(truth1, truth2, truth3)

    g1, fit1, _ = s1_estimate(d1, "golden")
    g2, info2, _ = s2_estimate(d2, "golden")
    g3, info3, r3_ato, r3_scam = s3_estimate(d3, "golden")
    gold_tot = add_layers(g1, g2, g3)

    v1_list = [g1] + [s1_estimate(d1, m)[0] for m in ("mmpp_cond_tail", "mmpp_grid_7d", "mmpp_2yr")]
    v2_list = [g2] + [s2_estimate(d2, m)[0] for m in ("twfe_poly2", "anchor_benign_twfe", "twfe_2yr")]
    v3_list = [g3] + [s3_estimate(d3, m)[0] for m in ("wls_rate", "decile_bins", "mle_2yr")]

    fam_tot = {rule: [] for rule in RULES}
    fam_calls = []
    for a in v1_list:
        for b in v2_list:
            for c in v3_list:
                tot = add_layers(a, b, c)
                fam_calls.append(pick_rule(tot))
                for rule in RULES:
                    fam_tot[rule].append(tot[rule])

    h1_vor, _, _ = s1_estimate(d1, "voronoi_locf")
    h1_locf, _, _ = s1_estimate(d1, "forward_fill_locf")
    h1_ctmc, _, _ = s1_estimate(d1, "ctmc_noninformative")
    d1_raw, _, _ = s1_estimate(d1, "direct")
    ofs1, _, _ = s1_estimate(d1, "ofs_inv_gap")
    over1, _, _ = s1_estimate(d1, "over_global_sleeper")
    cut1_a, _, _ = s1_estimate(d1, "cutoff_rev_ge_4")
    cut1_b, _, _ = s1_estimate(d1, "cutoff_gap_le_90d")

    h2_ols, _, _ = s2_estimate(d2, "rigorous_audit_ols")
    h2_ratio, _, _ = s2_estimate(d2, "audit_ratio_scale")
    d2_raw, _, _ = s2_estimate(d2, "direct")
    ofs2, _, _ = s2_estimate(d2, "ofs_raw_tau_diff")
    over2, _, _ = s2_estimate(d2, "over_full_drop_all_weeks")
    cut2_a, _, _ = s2_estimate(d2, "cutoff_recent_tau_le_4")
    cut2_b, _, _ = s2_estimate(d2, "cutoff_long_cadence")

    h3_trend, _, _, _ = s3_estimate(d3, "rigorous_intake_trend")
    d3_raw, _, _, _ = s3_estimate(d3, "direct")
    ofs3, _, _, _ = s3_estimate(d3, "ofs_unweighted_x_ols")
    over3, _, _, _ = s3_estimate(d3, "over_all_scam")
    cut3_a, _, _, _ = s3_estimate(d3, "cutoff_x_gt_0")
    cut3_b, _, _, _ = s3_estimate(d3, "cutoff_x_gt_03")

    lat = {
        "S1": add_layers(h1_vor, g2, g3),
        "S2": add_layers(g1, h2_ols, g3),
        "S3": add_layers(g1, g2, h3_trend),
        "S1+S2": add_layers(h1_vor, h2_ols, g3),
        "S1+S3": add_layers(h1_vor, g2, h3_trend),
        "S2+S3": add_layers(g1, h2_ols, h3_trend),
        "S1+S2+S3": add_layers(h1_vor, h2_ols, h3_trend),
    }

    direct_tot = add_layers(d1_raw, d2_raw, d3_raw)
    rigorous_tot = add_layers(h1_ctmc, h2_ratio, h3_trend)
    generous_tot = add_layers(over1, over2, over3)
    hedge_tot = add_layers(d1_raw, d2_raw, d3_raw)
    cutoff_tot = add_layers(cut1_a, cut2_a, cut3_a)

    run_routes = {
        "generous": generous_tot,
        "calibrated": {
            "none": (
                "No shipped file observes true continuous-time mule occupancy, true non-audit-week "
                "compromised-endpoint scam outflows, or true ATO vs APP Scam ground truth; "
                "F1-F3 score observable archive diagnostics only."
            )
        },
        "hedge": hedge_tot,
        "cutoff": cutoff_tot,
        "cutoff:gap90_long_x03": add_layers(cut1_b, cut2_b, cut3_b),
        "cutoff:locf_ratio_xgt0": add_layers(h1_locf, h2_ratio, cut3_a),
        "cutoff:rev4_tau4_x03": add_layers(cut1_a, cut2_a, cut3_b),
    }

    fals = compute_falsification(d1, fit1, d2, info2, d3, info3)

    # Bootstrap SE across Steps 2 and 3 (explicit fixed seed BOOTSTRAP_SEED)
    rule_b_boot_se = 0.0
    if verbose:
        b_rng = np.random.default_rng(BOOTSTRAP_SEED)
        boot_b = []
        for _ in range(100):
            b_l2 = 0.0
            b_l3 = 0.0
            for r in RAILS:
                ep_idx = b_rng.integers(0, N_ENDPOINTS_RAIL, size=N_ENDPOINTS_RAIL)
                d2_sub = {
                    "U_obs": d2[r]["U_obs"][ep_idx],
                    "is_audit": d2[r]["is_audit"][ep_idx],
                    "S_audit_obs": d2[r]["S_audit_obs"][ep_idx],
                    "tau": d2[r]["tau"][ep_idx],
                    "cycle_len": d2[r]["cycle_len"][ep_idx],
                }
                s_wk_b, _, _, _, _ = fit_s2_twfe_tau(d2_sub, start_wk=0, poly_deg=None)
                b_l2 += S2_RAIL_PARAMS[r]["e_fy28"] * s_wk_b * 52.0 / 1e6 * (1.0 - S2_API_SCREEN_REDUCTION["Rule B"][r])

                ac_idx = b_rng.integers(0, N_ACCOUNTS_RAIL, size=N_ACCOUNTS_RAIL)
                lam_b, beta_b = fit_s3_additive_intensity(
                    d3[r]["V_iq"][ac_idx], d3[r]["x_iq"][ac_idx], d3[r]["y_tot"][ac_idx], method="wls_rate"
                )
                g = S3_RAIL_PARAMS[r]["growth_fy28"]
                ato_b = float(np.sum(d3[r]["V_iq"][ac_idx] * beta_b * d3[r]["x_iq"][ac_idx]) / T_S3 * g / 1e6)
                scam_b = float(np.sum(d3[r]["V_iq"][ac_idx] * lam_b) / T_S3 * g / 1e6)
                ato_e, scam_e = S3_RULE_CONTROLS["Rule B"][r]
                b_l3 += ato_b * (1.0 - ato_e) + scam_b * (1.0 - scam_e)
            boot_b.append(g1["Rule B"] + b_l2 + b_l3)
        rule_b_boot_se = float(np.std(boot_b, ddof=1))

    def step_family(vlist, rule):
        out = []
        for a in vlist:
            for _ in range(3):
                out.append(a[rule])
        return out

    def fig_entry(fid, step, rule, gold_val, vlist, h_val, rig_val, gen_val, hedge_val, cut_val, cut_extras):
        lat_map = {}
        for k in lat:
            lost = step in (
                ("Step1" if "S1" in k else ""),
                ("Step2" if "S2" in k else ""),
                ("Step3" if "S3" in k else ""),
            )
            lat_map[k] = h_val if lost else gold_val
        r_map = {
            "rigorous": rig_val,
            "generous": gen_val,
            "hedge": hedge_val,
            "cutoff": cut_val,
        }
        r_map.update(cut_extras)
        return {
            "id": fid,
            "step": step,
            "weight": 1.0,
            "golden": gold_val,
            "family": step_family(vlist, rule),
            "lattice": lat_map,
            "routes": r_map,
        }

    figures = []
    for r_tag, rule in (("Keep", "Keep Current"), ("RuleA", "Rule A"), ("RuleB", "Rule B")):
        figures.append(
            fig_entry(
                f"F1_{r_tag}", "Step1", rule, g1[rule], v1_list,
                h1_vor[rule], h1_ctmc[rule], over1[rule], d1_raw[rule], cut1_a[rule],
                {
                    "cutoff:gap90_long_x03": cut1_b[rule],
                    "cutoff:locf_ratio_xgt0": h1_locf[rule],
                    "cutoff:rev4_tau4_x03": cut1_a[rule],
                },
            )
        )
        figures.append(
            fig_entry(
                f"F2_{r_tag}", "Step2", rule, g2[rule], v2_list,
                h2_ols[rule], h2_ratio[rule], over2[rule], d2_raw[rule], cut2_a[rule],
                {
                    "cutoff:gap90_long_x03": cut2_b[rule],
                    "cutoff:locf_ratio_xgt0": h2_ratio[rule],
                    "cutoff:rev4_tau4_x03": cut2_a[rule],
                },
            )
        )
        figures.append(
            fig_entry(
                f"F3_{r_tag}", "Step3", rule, g3[rule], v3_list,
                h3_trend[rule], h3_trend[rule], over3[rule], d3_raw[rule], cut3_a[rule],
                {
                    "cutoff:gap90_long_x03": cut3_b[rule],
                    "cutoff:locf_ratio_xgt0": cut3_a[rule],
                    "cutoff:rev4_tau4_x03": cut3_b[rule],
                },
            )
        )

    members = {}
    for rule in RULES:
        members[rule] = {
            "lines": [CEILING_AUD_M],
            "truth": truth_tot[rule],
            "golden": gold_tot[rule],
            "family": fam_tot[rule],
            "routes": {
                "direct": direct_tot[rule],
                "rigorous": rigorous_tot[rule],
            },
        }

    spec = {
        "task": "task38",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "steps": {
            "Step1": {
                "title": "FY2027/28 persistent mule-wallet illicit outflows (AUD M) via 2-state MMPP MLE",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "Step2": {
                "title": "FY2027/28 compromised-endpoint scam outflows (AUD M) via within-endpoint TWFE reset-drift deconvolution",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "Step3": {
                "title": "FY2027/28 disputed instant-transfer ATO vs APP scam outflows (AUD M) via turnover-weighted state deconvolution",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "Rule A",
                "said_out_loud": (
                    "Event-triggered pKYC wallet review arrival rates depend sharply on active mule state "
                    "in opposite directions across NPP rails, so raw shares, Voronoi intervals, LOCF, and "
                    "non-informative CTMC recover visit-weighted shares rather than continuous occupancy."
                ),
                "steps_left": 4,
                "precedents": ["L133", "L97", "L08"],
                "sides": {"over": add_layers(over1, g2, g3)},
                "one_fact_shortcut": {
                    "members": add_layers(ofs1, g2, g3),
                    "figures": {
                        "F1_Keep": ofs1["Keep Current"],
                        "F1_RuleA": ofs1["Rule A"],
                        "F1_RuleB": ofs1["Rule B"],
                    },
                },
            },
            "S2": {
                "axis": "when",
                "opens": "Rule B",
                "said_out_loud": (
                    "Pre-remediation endpoint compliance audits inspect endpoints at the peak of their "
                    "inter-audit drift cycle before remediation resets scam leakage down, while shorter "
                    "probation cadences on lower-benign-dispute endpoints cancel pooled and volume-adjusted differences."
                ),
                "steps_left": 4,
                "precedents": ["L132", "L102", "L39"],
                "sides": {"over": add_layers(g1, over2, g3)},
                "one_fact_shortcut": {
                    "members": add_layers(g1, ofs2, g3),
                    "figures": {
                        "F2_Keep": ofs2["Keep Current"],
                        "F2_RuleA": ofs2["Rule A"],
                        "F2_RuleB": ofs2["Rule B"],
                    },
                },
            },
            "S3": {
                "axis": "who",
                "opens": "Keep Current",
                "said_out_loud": (
                    "Claimant intake tags misclassify most coached APP scams as unauthorised ATO on retail "
                    "rails while faster FIDO2 passkey adoption among higher-turnover accounts reverses raw "
                    "exposure correlations, requiring per-rail turnover-weighted additive-intensity deconvolution."
                ),
                "steps_left": 4,
                "precedents": ["L130", "L27", "L54"],
                "sides": {"over": add_layers(g1, g2, over3)},
                "one_fact_shortcut": {
                    "members": add_layers(g1, g2, ofs3),
                    "figures": {
                        "F3_Keep": ofs3["Keep Current"],
                        "F3_RuleA": ofs3["Rule A"],
                        "F3_RuleB": ofs3["Rule B"],
                    },
                },
            },
        },
        "lattice": lat,
        "falsification": {
            "check": (
                "Composite archive falsification across F1 (90-day next-review arrival contrast), "
                "F2 (within-endpoint net-of-week post-audit claim drop), and F3 (zero-SMS hardware-passkey "
                "UNAUTHORISED_ATO claim rate ratio)"
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fals["gold_err"],
            "rivals": fals["rivals_err"],
        },
        "run_routes": run_routes,
        "figures": figures,
    }

    if verbose:
        print("=== DIAGNOSTICS (SEED=%d) ===" % seed)
        print("Truth totals:", {r: round(truth_tot[r], 2) for r in RULES}, "-> call:", pick_rule(truth_tot))
        print("Golden L1:   ", {r: round(g1[r], 2) for r in RULES})
        print("Golden L2:   ", {r: round(g2[r], 2) for r in RULES})
        print("Golden L3:   ", {r: round(g3[r], 2) for r in RULES})
        print("Golden tot:  ", {r: round(gold_tot[r], 2) for r in RULES}, "-> call:", pick_rule(gold_tot))
        print("Voronoi L1:  ", {r: round(h1_vor[r], 2) for r in RULES})
        print("AuditOLS L2: ", {r: round(h2_ols[r], 2) for r in RULES})
        print("IntakeTr L3: ", {r: round(h3_trend[r], 2) for r in RULES})
        print("OFS1 L1:     ", {r: round(ofs1[r], 2) for r in RULES}, "-> call:", pick_rule(add_layers(ofs1, g2, g3)))
        print("OFS2 L2:     ", {r: round(ofs2[r], 2) for r in RULES}, "-> call:", pick_rule(add_layers(g1, ofs2, g3)))
        print("OFS3 L3:     ", {r: round(ofs3[r], 2) for r in RULES}, "-> call:", pick_rule(add_layers(g1, g2, ofs3)))
        print("S1 drop call:", pick_rule(lat["S1"]), {r: round(lat["S1"][r], 2) for r in RULES})
        print("S2 drop call:", pick_rule(lat["S2"]), {r: round(lat["S2"][r], 2) for r in RULES})
        print("S3 drop call:", pick_rule(lat["S3"]), {r: round(lat["S3"][r], 2) for r in RULES})
        print("S1+S2 call:  ", pick_rule(lat["S1+S2"]), {r: round(lat["S1+S2"][r], 2) for r in RULES})
        print("S1+S3 call:  ", pick_rule(lat["S1+S3"]), {r: round(lat["S1+S3"][r], 2) for r in RULES})
        print("S2+S3 call:  ", pick_rule(lat["S2+S3"]), {r: round(lat["S2+S3"][r], 2) for r in RULES})
        print("Reflex call: ", pick_rule(lat["S1+S2+S3"]), {r: round(lat["S1+S2+S3"][r], 2) for r in RULES})
        print("Direct call: ", pick_rule(direct_tot), {r: round(direct_tot[r], 2) for r in RULES})
        print("Rigor call:  ", pick_rule(rigorous_tot), {r: round(rigorous_tot[r], 2) for r in RULES})
        print("Over1 call:  ", pick_rule(add_layers(over1, g2, g3)), {r: round(add_layers(over1, g2, g3)[r], 2) for r in RULES})
        print("Over2 call:  ", pick_rule(add_layers(g1, over2, g3)), {r: round(add_layers(g1, over2, g3)[r], 2) for r in RULES})
        print("Over3 call:  ", pick_rule(add_layers(g1, g2, over3)), {r: round(add_layers(g1, g2, over3)[r], 2) for r in RULES})
        print("64-variant calls:", {k: fam_calls.count(k) for k in sorted(set(fam_calls))})
        spreads = {r: max(fam_tot[r]) - min(fam_tot[r]) for r in RULES}
        print("64-variant spreads:", {r: round(spreads[r], 3) for r in RULES}, "max:", round(max(spreads.values()), 3))
        clearance = CEILING_AUD_M - gold_tot["Rule B"]
        print("Nearest clearance:", round(clearance, 2), "ratio to max spread:", round(clearance / max(spreads.values()), 2))
        print("Bootstrap SE (Rule B, seed=%d): %.3f AUD M" % (BOOTSTRAP_SEED, rule_b_boot_se))

        # Simpson & cross-sectional regression checks for S2 and S3
        for r in RAILS:
            U = d2[r]["U_obs"]
            ia = d2[r]["is_audit"]
            u_a = float(np.mean(U[ia]))
            u_na = float(np.mean(U[~ia]))
            # Cross-sectional OLS U ~ 1 + vol + bill_disp + is_audit
            X_cs = np.column_stack([
                np.ones(U.size), d2[r]["vol_obs"].ravel() / 1e5, d2[r]["bill_disp"].ravel() / 1e3, ia.ravel().astype(float)
            ])
            b_cs, _, _, _ = np.linalg.lstsq(X_cs, U.ravel(), rcond=None)
            print(f"S2 Simpson ({r:14s}): pooled U_aud={u_a:6.1f} vs U_nonaud={u_na:6.1f} (diff={u_a-u_na:+7.1f}), OLS_vol_coef(is_audit)={b_cs[3]:+7.1f}")
        for r in RAILS:
            corr_raw = float(np.corrcoef(d3[r]["x_iq"].ravel(), d3[r]["y_tot"].ravel())[0, 1])
            rep_s = np.sum(d3[r]["y_rep_ato"]) / np.sum(d3[r]["y_tot"])
            tru_s = d3[r]["y_true_ato_sum"] / (d3[r]["y_true_ato_sum"] + d3[r]["y_true_scam_sum"])
            print(f"S3 Simpson ({r:14s}): raw corr(x,y)={corr_raw:+.4f}, rep_ATO={rep_s:.3f}, true_ATO={tru_s:.3f}, est_ATO={r3_ato[r]:.2f}M, est_SCAM={r3_scam[r]:.2f}M")
        print("Falsification F1 (obs, gold, rival):", [round(x, 4) for x in fals["f1"]])
        print("Falsification F2 (obs, gold, rival):", [round(x, 1) for x in fals["f2"]])
        print("Falsification F3 (obs, gold, rival):", [round(x, 4) for x in fals["f3"]])
        print("Composite error: gold=%.2f, rivals=%s" % (fals["gold_err"], {k: round(v, 2) for k, v in fals["rivals_err"].items()}))

        n_force_ok = 0
        for name, mults in (
            ("L1x0.8", (0.8, 1.0, 1.0)), ("L1x1.2", (1.2, 1.0, 1.0)),
            ("L2x0.8", (1.0, 0.8, 1.0)), ("L2x1.2", (1.0, 1.2, 1.0)),
            ("L3x0.8", (1.0, 1.0, 0.8)), ("L3x1.2", (1.0, 1.0, 1.2)),
        ):
            pt = {r: mults[0] * g1[r] + mults[1] * g2[r] + mults[2] * g3[r] for r in RULES}
            ok = pick_rule(pt) == "Rule B"
            n_force_ok += int(ok)
            if not ok:
                print("  Forcing FAIL:", name, {r: round(pt[r], 2) for r in RULES}, "->", pick_rule(pt))
        print(f"Forcing +/-20% perturbations: {n_force_ok}/6 hold Rule B")

    return spec, pick_rule(gold_tot)


def main():
    spec, call = run_world(SEED, verbose=True)
    seed_calls = {SEED: call}
    for s in range(SEED + 1, SEED + 5):
        _, c = run_world(s, verbose=False)
        seed_calls[s] = c
    print("Multi-seed stability (5 seeds):", seed_calls)
    print()
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
