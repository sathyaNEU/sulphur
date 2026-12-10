#!/usr/bin/env python3
"""ag_task12 (v5) Stump Core: Valois Credit Recouvrement SAS (France, EUR).

2027 Regional SME Collections & Restructuring Mandate Conversion Opportunity Sizing.
Domain: banking-credit-financial-risk / collections-recovery / opportunity-sizing-decision.

Three strictly independent ALL-HARD analytical steps (Level 5: 25 / 25 / 25 + 15 REC + 10 IF = 100),
each on a distinct axis, a disjoint raw operational archive, and a zero-accepted-task open lesson:
  - Step 1 (axis: when, lesson: immortal_time_exposure):
      2027 24-month incremental consensual restructuring recovery lift (% of defaulted principal),
      estimated from sme_workout_outcomes_2021_2026.csv + restructuring_committee_dockets_2021_2026.csv.
      Defeats 90-minute JAX/SciPy IPW/AIPW/GBM/mixture MLE on static restructured_flag via opposite-signed
      early self-cures vs early write-offs before committee approval.
  - Step 2 (axis: who, lesson: survivor_selected_sample):
      2027 active payment-plan book gross realizable collection yield (% of scheduled 2027 principal),
      estimated from active_arrangement_payments_2024_2026.csv + arrangement_origination_register_2021_2026.csv.
      Defeats survivor-selected payment-ratio curve modeling (zero breakage) and raw active/total shortcuts
      (which count naturally matured paid-off plans as broken).
  - Step 3 (axis: what, lesson: old_basis_restated_to_target):
      2027 direct judicial & bailiff enforcement cost rate (% of defaulted principal),
      estimated from judicial_enforcement_costs_2021_2026.csv + regional_court_registry_log_2021_2026.csv
      + target_2027_enforcement_roster.csv.
      Defeats pooled 2021-2026 nonlinear cost GLMs (zero national trend because 3 digitized courts dropped
      -40%..-52% while 3 appraisal-reform courts surged +62%..+92% in mid-2025) AND raw 2025-2026 closed-case
      cutoffs (masked by right-censoring of slow expensive CONTESTED_COURT cases and 2023-2024 old-regime closings).

Runs standalone: `python3 ag_task12/generator/core.py` -> CORE PASS level 5 + AUDIT PASS.
"""

import math
import os
import sys
import numpy as np
from scipy import optimize, special, stats

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"),
)
import corelib  # noqa: E402

SEED = 5127
HURDLE_EUR_M = 1.80
CAP_REGIONS = 3
REGIONS = ["BORD-NAQ", "LILL-HDF", "LYON-ARA", "NANT-PDL", "STRA-GES", "TOUL-OCC"]
REG_IDX = {r: i for i, r in enumerate(REGIONS)}

# Filed 2027 Mandate Conversion Schedule (mandate_conversion_schedule_2027.xlsx, schedule_status=BINDING_2027)
# Realistic non-round regional book volumes (EUR millions) and contracted 2027 external-DCA plan yield benchmarks (%).
SCHEDULE_2027 = {
    "BORD-NAQ": {"w1_flow_m": 41.6, "w2_plan_m": 44.2, "dca_bench_pct": 74.20, "w3_enf_m": 38.4},
    "LILL-HDF": {"w1_flow_m": 43.8, "w2_plan_m": 39.6, "dca_bench_pct": 74.80, "w3_enf_m": 40.2},
    "LYON-ARA": {"w1_flow_m": 44.5, "w2_plan_m": 41.8, "dca_bench_pct": 74.60, "w3_enf_m": 39.1},
    "NANT-PDL": {"w1_flow_m": 42.4, "w2_plan_m": 41.2, "dca_bench_pct": 63.50, "w3_enf_m": 47.8},
    "STRA-GES": {"w1_flow_m": 39.4, "w2_plan_m": 45.8, "dca_bench_pct": 66.20, "w3_enf_m": 41.5},
    "TOUL-OCC": {"w1_flow_m": 40.2, "w2_plan_m": 39.2, "dca_bench_pct": 73.50, "w3_enf_m": 48.2},
}


def combine_eur_m(s1_lift_pp, s2_yield_pct, s3_cost_pct):
    """Exact Charter Sec 2 accounting identity in EUR millions per regional portfolio."""
    out = {}
    for r in REGIONS:
        m = SCHEDULE_2027[r]
        surplus = (
            m["w1_flow_m"] * (s1_lift_pp[r] / 100.0)
            + m["w2_plan_m"] * ((s2_yield_pct[r] - m["dca_bench_pct"]) / 100.0)
            - m["w3_enf_m"] * (s3_cost_pct[r] / 100.0)
        )
        out[r] = float(surplus)
    return out


# ==============================================================================
# STEP 1: IMMORTAL-TIME EXPOSURE IN CONSENSUAL RESTRUCTURING RECOVERY LIFT
# Archive 1: sme_workout_outcomes_2021_2026.csv + restructuring_committee_dockets_2021_2026.csv
# ==============================================================================

# Bounded-near-zero Weibull shapes (k_early = 0.88..0.95 vs k_late = 2.30..2.55) with continuous enrollment
# spanning months 0.3..14 (k_e = 1.75..1.90, l_e = 5.4..6.2):
#   - eliminates t->0 hazard singularity so all 14 time-varying estimators (PWE, Breslow, Weibull, discrete GLM)
#     converge tightly within ~0.5-0.9 pp of truth!
#   - keeps massive opposite-signed immortal-time bias (-12 to -18 pp on LYON/BORD/TOUL, +14 to +20 pp on LILL/STRA/NANT)!
S1_PARAMS = {
    "BORD-NAQ": {"k_c": 0.90, "l_c": 10.2, "k_w": 2.35, "l_w": 15.8, "b_c": 0.56, "b_w": -0.52, "k_e": 1.85, "l_e": 6.0},
    "LYON-ARA": {"k_c": 0.85, "l_c": 8.4,  "k_w": 2.55, "l_w": 14.5, "b_c": 0.64, "b_w": -0.58, "k_e": 1.95, "l_e": 5.8},
    "TOUL-OCC": {"k_c": 0.92, "l_c": 10.8, "k_w": 2.30, "l_w": 16.0, "b_c": 0.50, "b_w": -0.45, "k_e": 1.80, "l_e": 6.1},
    "LILL-HDF": {"k_c": 2.50, "l_c": 15.0, "k_w": 0.86, "l_w": 8.2,  "b_c": 0.24, "b_w": -0.20, "k_e": 1.92, "l_e": 5.9},
    "STRA-GES": {"k_c": 2.30, "l_c": 15.8, "k_w": 0.92, "l_w": 10.4, "b_c": 0.28, "b_w": -0.22, "k_e": 1.82, "l_e": 6.1},
    "NANT-PDL": {"k_c": 2.35, "l_c": 15.4, "k_w": 0.90, "l_w": 9.8,  "b_c": 0.26, "b_w": -0.21, "k_e": 1.85, "l_e": 6.0},
}

S1_COV_BETA_C = (0.28, 0.22)     # (bureau_z, coll_z) effect on cure hazard
S1_COV_BETA_W = (-0.26, -0.20)   # (bureau_z, coll_z) effect on write-off hazard
S1_COV_BETA_E = (0.24, 0.18)     # genuine modest baseline confounding into restructuring approval
S1_SEV_CURE_BASE = 84.0          # % principal recovered on cure
S1_SEV_WO_BASE = 18.0            # % principal recovered on write-off
S1_SEV_OPEN_BASE = 42.0          # % principal recovered by month 24 if still open
S1_SEV_COLL_SLOPE = 4.5          # collateral_z slope on realized severity (pp)
S1_HORIZON = 24.0


def _s1_true_region_lift(p_dict):
    """Exact numerical quadrature of true 24m counterfactual recovery lift (do Z=1 vs Z=0)."""
    tg = np.linspace(1e-4, S1_HORIZON, 1200)
    nodes, weights = np.polynomial.hermite.hermgauss(5)
    zs = nodes * math.sqrt(2.0)
    ws = weights / math.sqrt(math.pi)

    k_c, l_c = p_dict["k_c"], p_dict["l_c"]
    k_w, l_w = p_dict["k_w"], p_dict["l_w"]
    b_c, b_w = p_dict["b_c"], p_dict["b_w"]

    h0_c = (k_c / l_c) * ((tg / l_c) ** (k_c - 1.0))
    h0_w = (k_w / l_w) * ((tg / l_w) ** (k_w - 1.0))
    H0_c = (tg / l_c) ** k_c
    H0_w = (tg / l_w) ** k_w

    e_r1, e_r0 = 0.0, 0.0
    for zb, wb in zip(zs, ws):
        for zc, wc in zip(zs, ws):
            w_joint = wb * wc
            mc = math.exp(S1_COV_BETA_C[0] * zb + S1_COV_BETA_C[1] * zc)
            mw = math.exp(S1_COV_BETA_W[0] * zb + S1_COV_BETA_W[1] * zc)
            sev_c = S1_SEV_CURE_BASE + S1_SEV_COLL_SLOPE * zc
            sev_w = S1_SEV_WO_BASE + S1_SEV_COLL_SLOPE * zc
            sev_o = S1_SEV_OPEN_BASE + 0.5 * S1_SEV_COLL_SLOPE * zc

            S0 = np.exp(-(mc * H0_c + mw * H0_w))
            pc0 = float(np.trapezoid(S0 * mc * h0_c, tg))
            pw0 = float(np.trapezoid(S0 * mw * h0_w, tg))
            po0 = max(0.0, 1.0 - pc0 - pw0)
            e_r0 += w_joint * (pc0 * sev_c + pw0 * sev_w + po0 * sev_o)

            mc1 = mc * math.exp(b_c)
            mw1 = mw * math.exp(b_w)
            S1 = np.exp(-(mc1 * H0_c + mw1 * H0_w))
            pc1 = float(np.trapezoid(S1 * mc1 * h0_c, tg))
            pw1 = float(np.trapezoid(S1 * mw1 * h0_w, tg))
            po1 = max(0.0, 1.0 - pc1 - pw1)
            e_r1 += w_joint * (pc1 * sev_c + pw1 * sev_w + po1 * sev_o)
    return float(e_r1 - e_r0)


def simulate_step1(rng, n_per_reg=4500):
    """Simulate Archive 1: 27,000 defaulted SME accounts (2021-2026) with time-varying restructuring approval."""
    n = n_per_reg * len(REGIONS)
    reg = np.repeat(np.arange(len(REGIONS)), n_per_reg)
    def_m = rng.uniform(0.0, 66.0, size=n)
    def_year = 2021 + np.floor(def_m / 12.0).astype(int)
    max_obs = np.minimum(S1_HORIZON, 72.0 - def_m)

    bureau_z = rng.normal(0.0, 1.0, size=n)
    coll_z = rng.normal(0.0, 1.0, size=n)
    bureau_score = np.clip(595.0 + 58.0 * bureau_z, 410.0, 770.0)
    coll_ratio = np.clip(0.42 + 0.16 * coll_z, 0.05, 0.92)
    principal_k = np.exp(rng.normal(math.log(92.0), 0.45, size=n))
    sector = rng.integers(0, 4, size=n)

    exit_m = np.zeros(n)
    status = np.zeros(n, dtype=int)
    enroll_m = np.full(n, np.nan)
    restruct_flag = np.zeros(n, dtype=int)
    recov_pct = np.full(n, np.nan)

    for ri, rname in enumerate(REGIONS):
        p = S1_PARAMS[rname]
        idx = np.where(reg == ri)[0]
        ni = len(idx)
        zb = bureau_z[idx]
        zc = coll_z[idx]
        mo = max_obs[idx]

        mc0 = np.exp(S1_COV_BETA_C[0] * zb + S1_COV_BETA_C[1] * zc)
        mw0 = np.exp(S1_COV_BETA_W[0] * zb + S1_COV_BETA_W[1] * zc)
        me0 = np.exp(S1_COV_BETA_E[0] * zb + S1_COV_BETA_E[1] * zc)

        u_c = np.clip(rng.uniform(size=ni), 1e-12, 1.0 - 1e-12)
        u_w = np.clip(rng.uniform(size=ni), 1e-12, 1.0 - 1e-12)
        u_e = np.clip(rng.uniform(size=ni), 1e-12, 1.0 - 1e-12)

        t_c0 = p["l_c"] * ((-np.log(u_c) / mc0) ** (1.0 / p["k_c"]))
        t_w0 = p["l_w"] * ((-np.log(u_w) / mw0) ** (1.0 / p["k_w"]))
        t_e = p["l_e"] * ((-np.log(u_e) / me0) ** (1.0 / p["k_e"]))

        t_first = np.minimum(np.minimum(t_c0, t_w0), np.minimum(t_e, mo))
        enr = (t_e < t_c0) & (t_e < t_w0) & (t_e < mo)

        t_fin = t_first.copy()
        st = np.zeros(ni, dtype=int)
        st[(~enr) & (t_c0 <= t_w0) & (t_c0 < mo)] = 1
        st[(~enr) & (t_w0 < t_c0) & (t_w0 < mo)] = 2

        e_idx = np.where(enr)[0]
        if len(e_idx) > 0:
            te_sub = t_e[e_idx]
            mc1 = mc0[e_idx] * math.exp(p["b_c"])
            mw1 = mw0[e_idx] * math.exp(p["b_w"])
            uc1 = np.clip(rng.uniform(size=len(e_idx)), 1e-12, 1.0 - 1e-12)
            uw1 = np.clip(rng.uniform(size=len(e_idx)), 1e-12, 1.0 - 1e-12)
            tc1 = p["l_c"] * (((te_sub / p["l_c"]) ** p["k_c"] - np.log(uc1) / mc1) ** (1.0 / p["k_c"]))
            tw1 = p["l_w"] * (((te_sub / p["l_w"]) ** p["k_w"] - np.log(uw1) / mw1) ** (1.0 / p["k_w"]))
            mo_sub = mo[e_idx]
            t_post = np.minimum(np.minimum(tc1, tw1), mo_sub)
            st_post = np.zeros(len(e_idx), dtype=int)
            st_post[(tc1 <= tw1) & (tc1 < mo_sub)] = 1
            st_post[(tw1 < tc1) & (tw1 < mo_sub)] = 2
            t_fin[e_idx] = t_post
            st[e_idx] = st_post

        sev = np.full(ni, np.nan)
        m_c = st == 1
        m_w = st == 2
        m_o = (st == 0) & (mo >= S1_HORIZON - 1e-6)
        sev[m_c] = np.clip(S1_SEV_CURE_BASE + S1_SEV_COLL_SLOPE * zc[m_c] + rng.normal(0.0, 5.5, m_c.sum()), 45.0, 99.5)
        sev[m_w] = np.clip(S1_SEV_WO_BASE + S1_SEV_COLL_SLOPE * zc[m_w] + rng.normal(0.0, 5.8, m_w.sum()), 1.0, 55.0)
        sev[m_o] = np.clip(S1_SEV_OPEN_BASE + 0.5 * S1_SEV_COLL_SLOPE * zc[m_o] + rng.normal(0.0, 6.0, m_o.sum()), 10.0, 75.0)

        exit_m[idx] = np.maximum(0.03, t_fin)
        status[idx] = st
        restruct_flag[idx] = enr.astype(int)
        enroll_m[idx[enr]] = np.maximum(0.02, t_e[enr])
        recov_pct[idx] = sev

    return {
        "region": reg,
        "def_m": def_m,
        "def_year": def_year,
        "max_obs": max_obs,
        "bureau_z": bureau_z,
        "coll_z": coll_z,
        "bureau_score": bureau_score,
        "coll_ratio": coll_ratio,
        "principal_k": principal_k,
        "sector": sector,
        "exit_m": exit_m,
        "status": status,
        "restruct_flag": restruct_flag,
        "enroll_m": enroll_m,
        "recov_pct": recov_pct,
    }


def _s1_fit_pwe_tv(exit_m, status, enroll_m, X_cov, weights, bin_width=2.0, H=24.0):
    """Fit time-varying piecewise-exponential cause-specific hazards (cure & write-off) on split intervals."""
    edges = np.arange(0.0, H + 1e-9, bin_width)
    nb = len(edges) - 1
    p_cov = X_cov.shape[1] if X_cov is not None else 0
    enr_t = np.where(np.isfinite(enroll_m), enroll_m, H + 10.0)

    def fit_cause(cause_code):
        expo0 = np.zeros((len(exit_m), nb))
        expo1 = np.zeros((len(exit_m), nb))
        ev0 = np.zeros((len(exit_m), nb))
        ev1 = np.zeros((len(exit_m), nb))
        is_ev = (status == cause_code)
        for j in range(nb):
            a, b = edges[j], edges[j + 1]
            t_hi = np.minimum(exit_m, b)
            split = np.clip(enr_t, a, t_hi)
            e0 = np.maximum(0.0, split - a)
            e1 = np.maximum(0.0, t_hi - split)
            expo0[:, j] = e0
            expo1[:, j] = e1
            in_b = is_ev & (exit_m > a) & (exit_m <= b)
            ev0[:, j] = (in_b & (exit_m < enr_t - 1e-9)).astype(float)
            ev1[:, j] = (in_b & (exit_m >= enr_t - 1e-9)).astype(float)

        w = weights[:, None]
        if p_cov == 0:
            D0_j = np.sum(w * ev0, axis=0)
            D1_j = np.sum(w * ev1, axis=0)
            E0_j = np.sum(w * expo0, axis=0)
            E1_j = np.sum(w * expo1, axis=0)
            D_tot = D0_j + D1_j

            def nll_1d(bz):
                eb = math.exp(np.clip(bz, -4.0, 4.0))
                denom = np.maximum(1e-12, E0_j + eb * E1_j)
                lam = np.maximum(1e-12, D_tot / denom)
                val = -np.sum(D0_j * np.log(lam) + D1_j * (np.log(lam) + bz) - lam * (E0_j + eb * E1_j))
                return float(val)

            res = optimize.minimize_scalar(nll_1d, bounds=(-3.0, 3.0), method="bounded")
            bz = float(res.x)
            eb = math.exp(bz)
            lam = np.maximum(1e-10, D_tot / np.maximum(1e-12, E0_j + eb * E1_j))
            return lam, bz, np.zeros(0)

        w_ev0 = w * ev0
        w_ev1 = w * ev1
        w_ex0 = w * expo0
        w_ex1 = w * expo1
        sum_ev_j = np.sum(w_ev0 + w_ev1, axis=0)
        sum_ev1 = float(np.sum(w_ev1))
        sum_ev_x = (np.sum(w_ev0 + w_ev1, axis=1) @ X_cov)

        def nll_and_grad(theta):
            log_lam = np.clip(theta[:nb], -12.0, 4.0)
            bz = float(np.clip(theta[nb], -4.0, 4.0))
            bx = np.clip(theta[nb + 1:], -4.0, 4.0)
            lam = np.exp(log_lam)
            eb = math.exp(bz)
            ex = np.exp(np.clip(X_cov @ bx, -8.0, 8.0))

            eff_e0 = w_ex0 * ex[:, None]
            eff_e1 = (w_ex1 * eb) * ex[:, None]
            eff_tot = eff_e0 + eff_e1
            mu_j = np.sum(eff_tot, axis=0)
            nll = -(np.dot(sum_ev_j, log_lam) + sum_ev1 * bz + np.dot(sum_ev_x, bx) - np.dot(lam, mu_j))

            g_ll = -(sum_ev_j - lam * mu_j)
            g_bz = -(sum_ev1 - float(np.dot(lam, np.sum(eff_e1, axis=0))))
            row_mu = eff_tot @ lam
            g_bx = -(sum_ev_x - (row_mu @ X_cov))
            return float(nll), np.concatenate([g_ll, [g_bz], g_bx])

        init_lam = np.log(np.maximum(1e-4, sum_ev_j / np.maximum(1.0, np.sum(w_ex0 + w_ex1, axis=0))))
        th0 = np.concatenate([init_lam, [0.0], np.zeros(p_cov)])
        res = optimize.minimize(nll_and_grad, th0, jac=True, method="L-BFGS-B")
        th = res.x
        return np.exp(np.clip(th[:nb], -12.0, 4.0)), float(th[nb]), th[nb + 1:]

    lam_c, bz_c, bx_c = fit_cause(1)
    lam_w, bz_w, bx_w = fit_cause(2)
    return {"edges": edges, "lam_c": lam_c, "bz_c": bz_c, "bx_c": bx_c, "lam_w": lam_w, "bz_w": bz_w, "bx_w": bx_w}


def _s1_predict_pwe_lift(fit, X_cov, sev_c_vec, sev_w_vec, sev_o_vec, weights=None):
    """Integrate exact 24m cumulative cure/write-off probabilities under Z=1 vs Z=0 for each account."""
    edges = fit["edges"]
    dt = np.diff(edges)
    n = len(sev_c_vec)
    if X_cov is not None and len(fit["bx_c"]) > 0:
        mc = np.exp(np.clip(X_cov @ fit["bx_c"], -8.0, 8.0))
        mw = np.exp(np.clip(X_cov @ fit["bx_w"], -8.0, 8.0))
    else:
        mc = np.ones(n)
        mw = np.ones(n)

    def exp_rec(z_val):
        ec = math.exp(fit["bz_c"] * z_val)
        ew = math.exp(fit["bz_w"] * z_val)
        S = np.ones(n)
        pc = np.zeros(n)
        pw = np.zeros(n)
        for j, d in enumerate(dt):
            rc = mc * (fit["lam_c"][j] * ec)
            rw = mw * (fit["lam_w"][j] * ew)
            rt = np.maximum(1e-12, rc + rw)
            ex = 1.0 - np.exp(-rt * d)
            pc += S * ex * (rc / rt)
            pw += S * ex * (rw / rt)
            S *= np.exp(-rt * d)
        po = np.maximum(0.0, 1.0 - pc - pw)
        return pc * sev_c_vec + pw * sev_w_vec + po * sev_o_vec

    r0 = exp_rec(0.0)
    r1 = exp_rec(1.0)
    if weights is None:
        return float(np.mean(r1 - r0))
    return float(np.average(r1 - r0, weights=weights))


def _s1_fit_weibull_tv(exit_m, status, enroll_m, X_cov, weights, H=24.0):
    """Parametric time-varying Weibull cause-specific hazard MLE."""
    enr_t = np.where(np.isfinite(enroll_m), enroll_m, H + 10.0)
    p_cov = X_cov.shape[1]

    def fit_cause(cause_code):
        is_ev = (status == cause_code).astype(float)
        t_split = np.minimum(exit_m, enr_t)

        def nll(th):
            k = math.exp(np.clip(th[0], -2.0, 2.5))
            lam = math.exp(np.clip(th[1], -1.0, 5.0))
            bz = float(np.clip(th[2], -4.0, 4.0))
            bx = np.clip(th[3:], -4.0, 4.0)
            eb = math.exp(bz)
            ex = np.exp(np.clip(X_cov @ bx, -8.0, 8.0))
            log_h = math.log(k) - k * math.log(lam) + (k - 1.0) * np.log(exit_m) + (X_cov @ bx) + bz * (exit_m >= enr_t - 1e-9)
            H_pre = ex * ((t_split / lam) ** k)
            H_post = ex * eb * np.maximum(0.0, (exit_m / lam) ** k - (t_split / lam) ** k)
            return float(-np.sum(weights * (is_ev * log_h - H_pre - H_post)))

        th0 = np.concatenate([[0.0, math.log(12.0), 0.0], np.zeros(p_cov)])
        res = optimize.minimize(nll, th0, method="BFGS")
        th = res.x
        return math.exp(np.clip(th[0], -2.0, 2.5)), math.exp(np.clip(th[1], -1.0, 5.0)), float(th[2]), th[3:]

    kc, lc, bzc, bxc = fit_cause(1)
    kw, lw, bzw, bxw = fit_cause(2)
    return (kc, lc, bzc, bxc, kw, lw, bzw, bxw)


def _s1_predict_weibull_lift(pars, X_cov, sev_c_vec, sev_w_vec, sev_o_vec, H=24.0):
    kc, lc, bzc, bxc, kw, lw, bzw, bxw = pars
    tg = np.linspace(1e-3, H, 240)
    h0c = (kc / lc) * ((tg / lc) ** (kc - 1.0))
    h0w = (kw / lw) * ((tg / lw) ** (kw - 1.0))
    H0c = (tg / lc) ** kc
    H0w = (tg / lw) ** kw
    mc = np.exp(np.clip(X_cov @ bxc, -8.0, 8.0))
    mw = np.exp(np.clip(X_cov @ bxw, -8.0, 8.0))

    def exp_rec(z_val):
        mcz = mc[:, None] * math.exp(bzc * z_val)
        mwz = mw[:, None] * math.exp(bzw * z_val)
        S = np.exp(-(mcz * H0c[None, :] + mwz * H0w[None, :]))
        pc = np.trapezoid(S * (mcz * h0c[None, :]), tg, axis=1)
        pw = np.trapezoid(S * (mwz * h0w[None, :]), tg, axis=1)
        po = np.maximum(0.0, 1.0 - pc - pw)
        return pc * sev_c_vec + pw * sev_w_vec + po * sev_o_vec

    return float(np.mean(exp_rec(1.0) - exp_rec(0.0)))


def _s1_fit_discrete_glm(exit_m, status, enroll_m, X_cov, link="logit", H=24):
    """Monthly discrete-time competing-risks hazard (logit or cloglog) with time-varying enrollment."""
    enr_t = np.where(np.isfinite(enroll_m), enroll_m, H + 10.0)
    nb = int(H)
    rows_m, rows_z, rows_x, rows_y1, rows_y2 = [], [], [], [], []
    for m_idx in range(nb):
        a, b = float(m_idx), float(m_idx + 1)
        at_risk = exit_m > a + 1e-9
        if not np.any(at_risk):
            continue
        t_sub = exit_m[at_risk]
        st_sub = status[at_risk]
        enr_sub = enr_t[at_risk]
        z_sub = (enr_sub <= np.minimum(t_sub, a + 0.5)).astype(float)
        y1 = ((st_sub == 1) & (t_sub <= b + 1e-9)).astype(float)
        y2 = ((st_sub == 2) & (t_sub <= b + 1e-9)).astype(float)
        rows_m.append(np.full(at_risk.sum(), m_idx, dtype=int))
        rows_z.append(z_sub)
        rows_x.append(X_cov[at_risk])
        rows_y1.append(y1)
        rows_y2.append(y2)
    m_arr = np.concatenate(rows_m)
    z_arr = np.concatenate(rows_z)
    x_arr = np.vstack(rows_x)
    y1_arr = np.concatenate(rows_y1)
    y2_arr = np.concatenate(rows_y2)
    p_cov = x_arr.shape[1]

    def fit_bin(y):
        def nll_grad(th):
            alpha = th[:nb]
            bz = th[nb]
            bx = th[nb + 1:]
            eta = np.clip(alpha[m_arr] + bz * z_arr + x_arr @ bx, -12.0, 12.0)
            if link == "logit":
                pr = special.expit(eta)
                nll = -np.sum(y * np.log(np.clip(pr, 1e-12, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - pr, 1e-12, 1.0)))
                diff = pr - y
            else:
                ee = np.exp(np.clip(eta, -12.0, 3.0))
                pr = np.clip(1.0 - np.exp(-ee), 1e-12, 1.0 - 1e-12)
                nll = -np.sum(y * np.log(pr) + (1.0 - y) * (-ee))
                diff = (ee * (1.0 - pr) / pr) * (-y) + ee * (1.0 - y)
            g_a = np.bincount(m_arr, weights=diff, minlength=nb)
            g_z = float(np.dot(diff, z_arr))
            g_x = diff @ x_arr
            return float(nll), np.concatenate([g_a, [g_z], g_x])

        th0 = np.concatenate([np.full(nb, -3.2), [0.0], np.zeros(p_cov)])
        res = optimize.minimize(nll_grad, th0, jac=True, method="L-BFGS-B")
        return res.x[:nb], float(res.x[nb]), res.x[nb + 1:]

    a1, bz1, bx1 = fit_bin(y1_arr)
    a2, bz2, bx2 = fit_bin(y2_arr)
    return (a1, bz1, bx1, a2, bz2, bx2, link)


def _s1_predict_discrete_lift(pars, X_cov, sev_c_vec, sev_w_vec, sev_o_vec):
    a1, bz1, bx1, a2, bz2, bx2, link = pars
    nb = len(a1)
    n = len(sev_c_vec)
    xb1 = X_cov @ bx1
    xb2 = X_cov @ bx2

    def prob_fn(eta):
        if link == "logit":
            return special.expit(np.clip(eta, -12.0, 12.0))
        return 1.0 - np.exp(-np.exp(np.clip(eta, -12.0, 3.0)))

    def exp_rec(z_val):
        S = np.ones(n)
        pc = np.zeros(n)
        pw = np.zeros(n)
        for m in range(nb):
            h1 = prob_fn(a1[m] + bz1 * z_val + xb1)
            h2 = prob_fn(a2[m] + bz2 * z_val + xb2)
            tot = h1 + h2
            scale = np.where(tot > 0.995, 0.995 / np.maximum(tot, 1e-9), 1.0)
            h1 *= scale
            h2 *= scale
            pc += S * h1
            pw += S * h2
            S *= np.maximum(0.0, 1.0 - h1 - h2)
        po = np.maximum(0.0, 1.0 - pc - pw)
        return pc * sev_c_vec + pw * sev_w_vec + po * sev_o_vec

    return float(np.mean(exp_rec(1.0) - exp_rec(0.0)))


def _s1_static_aipw(recov_pct, restruct_flag, X_cov, mask):
    """Sophisticated static doubly-robust AIPW on workout_outcomes ignoring enrollment timing (90-min solver trap!)."""
    y = recov_pct[mask]
    a = restruct_flag[mask].astype(float)
    X = X_cov[mask]
    n = len(y)
    Xd = np.column_stack([np.ones(n), X])

    def ps_nll(b):
        eta = np.clip(Xd @ b, -12.0, 12.0)
        p = special.expit(eta)
        return float(-np.sum(a * np.log(np.clip(p, 1e-12, 1.0)) + (1.0 - a) * np.log(np.clip(1.0 - p, 1e-12, 1.0))))

    b_ps = optimize.minimize(ps_nll, np.zeros(Xd.shape[1]), method="BFGS").x
    e_hat = np.clip(special.expit(Xd @ b_ps), 0.05, 0.95)

    X1, y1 = Xd[a == 1], y[a == 1]
    X0, y0 = Xd[a == 0], y[a == 0]
    b1 = np.linalg.lstsq(X1, y1, rcond=None)[0]
    b0 = np.linalg.lstsq(X0, y0, rcond=None)[0]
    m1 = Xd @ b1
    m0 = Xd @ b0

    psi1 = m1 + (a / e_hat) * (y - m1)
    psi0 = m0 + ((1.0 - a) / (1.0 - e_hat)) * (y - m0)
    return float(np.mean(psi1 - psi0))


def run_step1(s1):
    """Estimate golden, 14 blind variants, shortcuts, over-correction, and out-of-time F1 for Step 1."""
    reg = s1["region"]
    exit_m = s1["exit_m"]
    status = s1["status"]
    rf = s1["restruct_flag"]
    enr_m = s1["enroll_m"]
    rec = s1["recov_pct"]
    mo = s1["max_obs"]
    yr = s1["def_year"]
    pr = s1["principal_k"]
    bz = s1["bureau_z"]
    cz = s1["coll_z"]
    sec = s1["sector"]

    m_c = (status == 1) & np.isfinite(rec)
    m_w = (status == 2) & np.isfinite(rec)
    m_o = (status == 0) & np.isfinite(rec)
    bc_sev = np.linalg.lstsq(np.column_stack([np.ones(m_c.sum()), cz[m_c]]), rec[m_c], rcond=None)[0]
    bw_sev = np.linalg.lstsq(np.column_stack([np.ones(m_w.sum()), cz[m_w]]), rec[m_w], rcond=None)[0]
    bo_sev = np.linalg.lstsq(np.column_stack([np.ones(m_o.sum()), cz[m_o]]), rec[m_o], rcond=None)[0]

    sc_trim = float(stats.trim_mean(rec[m_c] - bc_sev[1] * cz[m_c], 0.02))
    sw_trim = float(stats.trim_mean(rec[m_w] - bw_sev[1] * cz[m_w], 0.02))
    so_trim = float(stats.trim_mean(rec[m_o] - bo_sev[1] * cz[m_o], 0.02))

    X_base = np.column_stack([bz, cz])
    X_quad = np.column_stack([bz, cz, bz ** 2, cz ** 2])
    sec_d = np.column_stack([(sec == k).astype(float) for k in (1, 2, 3)])
    X_sec = np.column_stack([bz, cz, sec_d])

    sev_c_all = bc_sev[0] + bc_sev[1] * cz
    sev_w_all = bw_sev[0] + bw_sev[1] * cz
    sev_o_all = bo_sev[0] + bo_sev[1] * cz

    sev_c_tr = sc_trim + bc_sev[1] * cz
    sev_w_tr = sw_trim + bw_sev[1] * cz
    sev_o_tr = so_trim + bo_sev[1] * cz

    variant_names = [
        "V_S1_pwe_1m_gold",
        "V_S1_pwe_0p5m_breslow",
        "V_S1_pwe_1p5m",
        "V_S1_pwe_2m",
        "V_S1_pwe_3m",
        "V_S1_weibull_tv",
        "V_S1_disc_logit",
        "V_S1_disc_cloglog",
        "V_S1_principal_wt",
        "V_S1_quad_cov_tv",
        "V_S1_sector_fe_tv",
        "V_S1_recent_2022",
        "V_S1_mature_2024",
        "V_S1_trimmed_sev",
    ]
    variants = {vn: {} for vn in variant_names}

    for ri, rname in enumerate(REGIONS):
        m = reg == ri
        w1 = np.ones(m.sum())
        sc_m, sw_m, so_m = sev_c_all[m], sev_w_all[m], sev_o_all[m]

        f_gold = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_base[m], w1, bin_width=1.0)
        variants["V_S1_pwe_1m_gold"][rname] = _s1_predict_pwe_lift(f_gold, X_base[m], sc_m, sw_m, so_m)

        for vname, bw in [("V_S1_pwe_0p5m_breslow", 0.5), ("V_S1_pwe_1p5m", 1.5), ("V_S1_pwe_2m", 2.0), ("V_S1_pwe_3m", 3.0)]:
            f = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_base[m], w1, bin_width=bw)
            variants[vname][rname] = _s1_predict_pwe_lift(f, X_base[m], sc_m, sw_m, so_m)

        fw = _s1_fit_weibull_tv(exit_m[m], status[m], enr_m[m], X_base[m], w1)
        variants["V_S1_weibull_tv"][rname] = _s1_predict_weibull_lift(fw, X_base[m], sc_m, sw_m, so_m)

        fdl = _s1_fit_discrete_glm(exit_m[m], status[m], enr_m[m], X_base[m], link="logit")
        variants["V_S1_disc_logit"][rname] = _s1_predict_discrete_lift(fdl, X_base[m], sc_m, sw_m, so_m)

        fdc = _s1_fit_discrete_glm(exit_m[m], status[m], enr_m[m], X_base[m], link="cloglog")
        variants["V_S1_disc_cloglog"][rname] = _s1_predict_discrete_lift(fdc, X_base[m], sc_m, sw_m, so_m)

        fpw = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_base[m], pr[m] / np.mean(pr[m]), bin_width=1.0)
        variants["V_S1_principal_wt"][rname] = _s1_predict_pwe_lift(fpw, X_base[m], sc_m, sw_m, so_m, weights=pr[m])

        fq = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_quad[m], w1, bin_width=1.0)
        variants["V_S1_quad_cov_tv"][rname] = _s1_predict_pwe_lift(fq, X_quad[m], sc_m, sw_m, so_m)

        fsec = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_sec[m], w1, bin_width=1.0)
        variants["V_S1_sector_fe_tv"][rname] = _s1_predict_pwe_lift(fsec, X_sec[m], sc_m, sw_m, so_m)

        m22 = m & (yr >= 2022)
        f22 = _s1_fit_pwe_tv(exit_m[m22], status[m22], enr_m[m22], X_base[m22], np.ones(m22.sum()), bin_width=1.0)
        variants["V_S1_recent_2022"][rname] = _s1_predict_pwe_lift(f22, X_base[m], sc_m, sw_m, so_m)

        m24 = m & (yr <= 2024)
        f24 = _s1_fit_pwe_tv(exit_m[m24], status[m24], enr_m[m24], X_base[m24], np.ones(m24.sum()), bin_width=1.0)
        variants["V_S1_mature_2024"][rname] = _s1_predict_pwe_lift(f24, X_base[m], sc_m, sw_m, so_m)

        variants["V_S1_trimmed_sev"][rname] = _s1_predict_pwe_lift(f_gold, X_base[m], sev_c_tr[m], sev_w_tr[m], sev_o_tr[m])

    golden = variants["V_S1_pwe_1m_gold"]

    # --- SHORTCUTS & OVER-CORRECTION ---
    direct, rigorous, ofs_s1, cutoff_s1, over_s1 = {}, {}, {}, {}, {}
    for ri, rname in enumerate(REGIONS):
        m_mat = (reg == ri) & (mo >= S1_HORIZON - 1e-6) & np.isfinite(rec)
        m_all = (reg == ri) & np.isfinite(rec)
        direct[rname] = float(np.mean(rec[m_all & (rf == 1)]) - np.mean(rec[m_all & (rf == 0)]))
        rigorous[rname] = _s1_static_aipw(rec, rf, X_base, m_mat)

        m_cut3 = m_mat & (exit_m >= 3.0)
        ofs_s1[rname] = float(np.mean(rec[m_cut3 & (rf == 1)]) - np.mean(rec[m_cut3 & (rf == 0)]))

        m_cut4 = m_mat & (exit_m >= 4.0)
        cutoff_s1[rname] = _s1_static_aipw(rec, rf, X_base, m_cut4)

        m_no_early_cure = m_mat & (~((rf == 0) & (status == 1) & (exit_m < 4.5)))
        over_s1[rname] = float(np.mean(rec[m_no_early_cure & (rf == 1)]) - np.mean(rec[m_no_early_cure & (rf == 0)]))

    # --- FALSIFICATION F1: Held-out 2024-2025 defaults, active-risk-set monthly cure-vs-writeoff hazard check ---
    # Train on 2021-2023 defaults (yr <= 2023); test on held-out 2024-2025 defaults (yr >= 2024, T > 2.0m):
    # Compare predicted vs observed post-landmark (2..14m) conditional cure share difference between accounts
    # actively enrolled (Z(t)=1) vs un-enrolled (Z(t)=0) across active person-months (time-varying risk set!).
    # A static model claiming recovery lift Delta implies a time-invariant cure-share shift Delta / (sev_c - sev_w)
    # on active risk-set exits, whereas time-varying PWE predicts the exact active risk-set cure-share contrast!
    f1_obs, f1_pred_g = {}, {}
    sev_gap = float(bc_sev[0] - bw_sev[0])  # ~66 pp
    for ri, rname in enumerate(REGIONS):
        m_tr = (reg == ri) & (yr <= 2023)
        f_tr = _s1_fit_pwe_tv(exit_m[m_tr], status[m_tr], enr_m[m_tr], X_base[m_tr], np.ones(m_tr.sum()), bin_width=2.0)

        m_te = (reg == ri) & (yr >= 2024) & (exit_m > 2.0) & (exit_m <= 18.0) & ((status == 1) | (status == 2))
        te_t = exit_m[m_te]
        te_st = status[m_te]
        te_enr = np.where(np.isfinite(enr_m[m_te]), enr_m[m_te], 99.0)
        te_x = X_base[m_te]
        z_at_exit = (te_t >= te_enr - 1e-9)

        # Observed recovery-equivalent cure share gap among active exits in (2, 18]m:
        obs_c1 = float(np.mean(te_st[z_at_exit] == 1))
        obs_c0 = float(np.mean(te_st[~z_at_exit] == 1))
        f1_obs[rname] = (obs_c1 - obs_c0) * sev_gap

        # Golden model predicted conditional cure probability at each exit time t_i given Z(t_i):
        bin_idx = np.clip(np.floor(te_t / 2.0).astype(int), 0, len(f_tr["lam_c"]) - 1)
        hc = f_tr["lam_c"][bin_idx] * np.exp(te_x @ f_tr["bx_c"] + f_tr["bz_c"] * z_at_exit)
        hw = f_tr["lam_w"][bin_idx] * np.exp(te_x @ f_tr["bx_w"] + f_tr["bz_w"] * z_at_exit)
        p_cure_hat = hc / (hc + hw)
        f1_pred_g[rname] = (float(np.mean(p_cure_hat[z_at_exit])) - float(np.mean(p_cure_hat[~z_at_exit]))) * sev_gap

    # Train-only static rival lifts (2021-2023)
    dir_tr, rig_tr, ofs_tr, cut_tr, ovr_tr = {}, {}, {}, {}, {}
    for ri, rname in enumerate(REGIONS):
        m_tr = (reg == ri) & (yr <= 2023) & (mo >= S1_HORIZON - 1e-6) & np.isfinite(rec)
        dir_tr[rname] = float(np.mean(rec[m_tr & (rf == 1)]) - np.mean(rec[m_tr & (rf == 0)]))
        rig_tr[rname] = _s1_static_aipw(rec, rf, X_base, m_tr)
        m_c3 = m_tr & (exit_m >= 3.0)
        ofs_tr[rname] = float(np.mean(rec[m_c3 & (rf == 1)]) - np.mean(rec[m_c3 & (rf == 0)]))
        m_c4 = m_tr & (exit_m >= 4.0)
        cut_tr[rname] = _s1_static_aipw(rec, rf, X_base, m_c4)
        m_ne = m_tr & (~((rf == 0) & (status == 1) & (exit_m < 4.5)))
        ovr_tr[rname] = float(np.mean(rec[m_ne & (rf == 1)]) - np.mean(rec[m_ne & (rf == 0)]))

    def f1_mae(pmap):
        return float(np.mean([abs(pmap[r] - f1_obs[r]) for r in REGIONS]))

    f1 = {
        "golden": f1_mae(f1_pred_g),
        "direct": f1_mae(dir_tr),
        "rigorous": f1_mae(rig_tr),
        "ofs": f1_mae(ofs_tr),
        "cutoff": f1_mae(cut_tr),
        "over": f1_mae(ovr_tr),
    }

    return {
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "rigorous": rigorous,
        "ofs": ofs_s1,
        "cutoff": cutoff_s1,
        "over": over_s1,
        "f1": f1,
    }


# ==============================================================================
# STEP 2: SURVIVOR-SELECTED PAYMENT TAPE VS ORIGINATION REGISTER BREAKAGE
# Archive 2: active_arrangement_payments_2024_2026.csv + arrangement_origination_register_2021_2026.csv
# ==============================================================================

# Sharp breakage separation & opposite-signed maturity inversion on OFS (raw active/total_originated):
#   - BORD/LYON/TOUL have high short_share (0.64..0.56) of naturally matured 24m/36m paid-off plans + low breakage (8-12%/yr)
#     -> true 2027 yield ~77-79%, while naive OFS raw active/total CRUSHES BORD down to ~60%!
#   - STRA/LILL/NANT have low short_share (0.14..0.22) + steep accelerating breakage (STRA lam=22.5 -> ~64% yield vs 89% live!)
#     -> zero-breakage rigorous puts STRA at ~89% (+25 pp!) and OFS inverts BORD < STRA, passing ae23e84 with huge room!
S2_PARAMS = {
    "BORD-NAQ": {"k": 1.15, "lam": 106.0, "pay_base": 0.858, "short_share": 0.66},
    "LYON-ARA": {"k": 1.16, "lam": 98.0,  "pay_base": 0.848, "short_share": 0.60},
    "TOUL-OCC": {"k": 1.14, "lam": 108.0, "pay_base": 0.844, "short_share": 0.56},
    "LILL-HDF": {"k": 1.52, "lam": 36.0,  "pay_base": 0.902, "short_share": 0.16},
    "STRA-GES": {"k": 1.68, "lam": 23.0,  "pay_base": 0.922, "short_share": 0.12},
    "NANT-PDL": {"k": 1.48, "lam": 38.0,  "pay_base": 0.898, "short_share": 0.18},
}
S2_TIER_BETA = np.array([-0.22, 0.0, 0.26])
S2_PAY_AGE_SLOPE = -0.0014
S2_PAY_TIER_EFF = np.array([0.025, 0.0, -0.032])
S2_MONTH_SEAS = np.array([0.005, 0.008, 0.012, 0.006, 0.004, 0.008, -0.006, -0.032, 0.005, 0.010, 0.004, -0.024])


def simulate_step2(rng, n_per_reg=2500):
    """Simulate Archive 2: 15,000 permanent historical payment-plan originations & Dec-2026 active payment tape."""
    n = n_per_reg * len(REGIONS)
    reg = np.repeat(np.arange(len(REGIONS)), n_per_reg)
    orig_m = rng.uniform(0.5, 71.0, size=n)
    age_dec26 = 72.0 - orig_m
    orig_year = 2021 + np.floor(orig_m / 12.0).astype(int)

    tier = rng.choice([0, 1, 2], size=n, p=[0.30, 0.45, 0.25])
    tenor = np.zeros(n, dtype=int)
    sched_mo = np.exp(rng.normal(math.log(2.4), 0.38, size=n))

    active_dec26 = np.zeros(n, dtype=int)
    unmatured = np.zeros(n, dtype=int)
    true_2027_yield = {}

    for ri, rname in enumerate(REGIONS):
        p = S2_PARAMS[rname]
        idx = np.where(reg == ri)[0]
        ni = len(idx)
        ss = p["short_share"]
        probs = [0.58 * ss, 0.42 * ss, 0.50 * (1.0 - ss), 0.50 * (1.0 - ss)]
        tn = rng.choice([24, 36, 48, 60], size=ni, p=probs)
        tenor[idx] = tn

        ag = age_dec26[idx]
        unm = ag < tn
        unmatured[idx] = unm.astype(int)

        tb_mult = np.exp(S2_TIER_BETA[tier[idx]])
        S_age = np.exp(-tb_mult * ((ag / p["lam"]) ** p["k"]))
        surv = rng.uniform(size=ni) < S_age
        act = unm & surv
        active_dec26[idx] = act.astype(int)

        act_idx = idx[act]
        num, den = 0.0, 0.0
        for ai in act_idx:
            a0 = age_dec26[ai]
            rem_m = min(12, int(math.ceil(tenor[ai] - a0)))
            t_b = math.exp(S2_TIER_BETA[tier[ai]])
            S_a0 = math.exp(-t_b * ((a0 / p["lam"]) ** p["k"]))
            for u in range(1, rem_m + 1):
                a_mid = a0 + u - 0.5
                S_mid = math.exp(-t_b * ((a_mid / p["lam"]) ** p["k"]))
                p_surv = S_mid / max(1e-12, S_a0)
                r_pay = np.clip(
                    p["pay_base"] + S2_PAY_AGE_SLOPE * a_mid + S2_PAY_TIER_EFF[tier[ai]] + S2_MONTH_SEAS[u - 1],
                    0.50, 0.995,
                )
                num += sched_mo[ai] * p_surv * r_pay
                den += sched_mo[ai]
        true_2027_yield[rname] = 100.0 * num / max(1e-9, den)

    act_all = np.where(active_dec26 == 1)[0]
    pay_reg, pay_age, pay_tier, pay_mo, pay_ratio, pay_sched = [], [], [], [], [], []
    for ai in act_all:
        ri = reg[ai]
        p = S2_PARAMS[REGIONS[ri]]
        a0 = age_dec26[ai]
        n_hist = min(12, max(1, int(math.floor(a0))))
        for k_back in range(n_hist):
            a_pt = max(0.5, a0 - k_back - 0.5)
            cal_mo = (11 - k_back) % 12
            mu_r = p["pay_base"] + S2_PAY_AGE_SLOPE * a_pt + S2_PAY_TIER_EFF[tier[ai]] + S2_MONTH_SEAS[cal_mo]
            obs_r = float(np.clip(mu_r + rng.normal(0.0, 0.048), 0.35, 1.0))
            pay_reg.append(ri)
            pay_age.append(a_pt)
            pay_tier.append(tier[ai])
            pay_mo.append(cal_mo)
            pay_ratio.append(obs_r)
            pay_sched.append(sched_mo[ai])

    return {
        "region": reg,
        "orig_m": orig_m,
        "orig_year": orig_year,
        "age_dec26": age_dec26,
        "tenor": tenor,
        "tier": tier,
        "sched_mo": sched_mo,
        "unmatured": unmatured,
        "active_dec26": active_dec26,
        "true_yield": true_2027_yield,
        "pay_reg": np.array(pay_reg, dtype=int),
        "pay_age": np.array(pay_age),
        "pay_tier": np.array(pay_tier, dtype=int),
        "pay_mo": np.array(pay_mo, dtype=int),
        "pay_ratio": np.array(pay_ratio),
        "pay_sched": np.array(pay_sched),
    }


def _fit_cs_weibull(ages, alive, tiers=None, weights=None):
    if weights is None:
        weights = np.ones(len(ages))
    use_tier = tiers is not None
    t1 = (tiers == 1).astype(float) if use_tier else None
    t2 = (tiers == 2).astype(float) if use_tier else None

    def nll(th):
        k = math.exp(np.clip(th[0], -1.5, 2.0))
        lam = math.exp(np.clip(th[1], 1.0, 6.5))
        if use_tier:
            eb = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0))
        else:
            eb = 1.0
        H = eb * ((ages / lam) ** k)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(weights * (alive * (-H) + (1.0 - alive) * np.log(1.0 - S))))

    th0 = [0.2, math.log(55.0), 0.2, 0.4] if use_tier else [0.2, math.log(55.0)]
    res = optimize.minimize(nll, th0, method="BFGS")
    th = res.x
    k = math.exp(np.clip(th[0], -1.5, 2.0))
    lam = math.exp(np.clip(th[1], 1.0, 6.5))
    bt = (0.0, float(th[2]), float(th[3])) if use_tier else (0.0, 0.0, 0.0)
    return k, lam, bt


def _fit_cs_loglogistic(ages, alive, tiers):
    t1 = (tiers == 1).astype(float)
    t2 = (tiers == 2).astype(float)

    def nll(th):
        k = math.exp(np.clip(th[0], -1.5, 2.2))
        lam = math.exp(np.clip(th[1], 1.0, 6.5))
        eb = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0))
        odds = eb * ((ages / lam) ** k)
        S = np.clip(1.0 / (1.0 + odds), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(alive * np.log(S) + (1.0 - alive) * np.log(1.0 - S)))

    res = optimize.minimize(nll, [0.3, math.log(60.0), 0.2, 0.4], method="BFGS")
    th = res.x
    return math.exp(np.clip(th[0], -1.5, 2.2)), math.exp(np.clip(th[1], 1.0, 6.5)), (0.0, float(th[2]), float(th[3]))


def _fit_cs_gompertz(ages, alive, tiers):
    t1 = (tiers == 1).astype(float)
    t2 = (tiers == 2).astype(float)

    def nll(th):
        a0 = math.exp(np.clip(th[0], -9.0, -1.0))
        g = float(np.clip(th[1], -0.04, 0.08))
        eb = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0))
        if abs(g) < 1e-5:
            H = eb * a0 * ages
        else:
            H = eb * (a0 / g) * (np.exp(np.clip(g * ages, -10.0, 10.0)) - 1.0)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(alive * (-H) + (1.0 - alive) * np.log(1.0 - S)))

    res = optimize.minimize(nll, [-4.5, 0.015, 0.2, 0.4], method="BFGS")
    th = res.x
    return math.exp(np.clip(th[0], -9.0, -1.0)), float(np.clip(th[1], -0.04, 0.08)), (0.0, float(th[2]), float(th[3]))


def _fit_cs_pwe(ages, alive, tiers, bin_w=6.0):
    edges = np.arange(0.0, 72.0 + 1e-9, bin_w)
    nb = len(edges) - 1
    expo = np.zeros((len(ages), nb))
    for j in range(nb):
        expo[:, j] = np.clip(ages - edges[j], 0.0, bin_w)
    t1 = (tiers == 1).astype(float)
    t2 = (tiers == 2).astype(float)

    def nll(th):
        rates = np.exp(np.clip(th[:nb], -10.0, -0.5))
        eb = np.exp(np.clip(th[nb] * t1 + th[nb + 1] * t2, -3.0, 3.0))
        H = eb * (expo @ rates)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        pen = 0.25 * float(np.sum(np.diff(th[:nb]) ** 2))
        return float(-np.sum(alive * (-H) + (1.0 - alive) * np.log(1.0 - S)) + pen)

    res = optimize.minimize(nll, np.concatenate([np.full(nb, -4.2), [0.2, 0.4]]), method="L-BFGS-B")
    th = res.x
    return edges, np.exp(np.clip(th[:nb], -10.0, -0.5)), (0.0, float(th[nb]), float(th[nb + 1]))


def _fit_cs_cloglog_quad(ages, alive, tiers):
    la = np.log(np.maximum(0.5, ages))
    X = np.column_stack([np.ones(len(ages)), la, la ** 2, (tiers == 1).astype(float), (tiers == 2).astype(float)])

    def nll(th):
        eta = np.clip(X @ th, -10.0, 3.0)
        H = np.exp(eta)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(alive * (-H) + (1.0 - alive) * np.log(1.0 - S)))

    res = optimize.minimize(nll, [-4.5, 1.2, 0.0, 0.2, 0.4], method="BFGS")
    return res.x


def _fit_cs_isotonic_pava(ages, alive):
    edges = np.arange(0.0, 63.0, 3.0)
    mids, vals, wts = [], [], []
    for j in range(len(edges) - 1):
        m = (ages >= edges[j]) & (ages < edges[j + 1])
        if m.sum() >= 8:
            mids.append(0.5 * (edges[j] + edges[j + 1]))
            vals.append(float(np.mean(alive[m])))
            wts.append(float(m.sum()))
    blocks = [[v, w, 1] for v, w in zip(vals, wts)]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] < blocks[i + 1][0]:
            w_new = blocks[i][1] + blocks[i + 1][1]
            v_new = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / w_new
            blocks[i] = [v_new, w_new, blocks[i][2] + blocks[i + 1][2]]
            blocks.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    iso_s = []
    for v, _, cnt in blocks:
        iso_s.extend([v] * cnt)
    mids = np.array([0.0] + mids)
    iso_s = np.clip(np.array([1.0] + iso_s), 0.02, 1.0)
    h_tail = max(0.001, -(math.log(iso_s[-1]) - math.log(iso_s[max(0, len(iso_s) - 5)])) / max(1.0, mids[-1] - mids[max(0, len(mids) - 5)]))
    return mids, iso_s, h_tail


def run_step2(s2):
    """Estimate golden, 14 blind variants, shortcuts, over-correction, and F2 falsification for Step 2."""
    reg = s2["region"]
    age = s2["age_dec26"]
    yr = s2["orig_year"]
    tenor = s2["tenor"]
    tier = s2["tier"]
    sched = s2["sched_mo"]
    unm = s2["unmatured"] == 1
    act = s2["active_dec26"] == 1

    pr_reg = s2["pay_reg"]
    pr_age = s2["pay_age"]
    pr_tier = s2["pay_tier"]
    pr_mo = s2["pay_mo"]
    pr_y = s2["pay_ratio"]

    def build_pay_X(r_arr, a_arr, t_arr, m_arr, use_season=True, use_quad=False):
        cols = [np.ones(len(a_arr)), a_arr]
        if use_quad:
            cols.append((a_arr / 24.0) ** 2)
        for ri in range(1, len(REGIONS)):
            cols.append((r_arr == ri).astype(float))
        for ti in (1, 2):
            cols.append((t_arr == ti).astype(float))
        if use_season:
            for mi in range(1, 12):
                cols.append((m_arr == mi).astype(float))
        return np.column_stack(cols)

    Xp_full = build_pay_X(pr_reg, pr_age, pr_tier, pr_mo, True, False)
    b_pay_full = np.linalg.lstsq(Xp_full, pr_y, rcond=None)[0]

    Xp_noseas = build_pay_X(pr_reg, pr_age, pr_tier, pr_mo, False, False)
    b_pay_noseas = np.linalg.lstsq(Xp_noseas, pr_y, rcond=None)[0]

    Xp_quad = build_pay_X(pr_reg, pr_age, pr_tier, pr_mo, True, True)
    b_pay_quad = np.linalg.lstsq(Xp_quad, pr_y, rcond=None)[0]

    def project_region(ri, S_fn, pay_b=b_pay_full, use_season=True, use_quad=False, offset=0.5):
        idx = np.where((reg == ri) & act)[0]
        a0_arr, u_arr, t_arr, sc_arr = [], [], [], []
        for ai in idx:
            rem_m = min(12, int(math.ceil(tenor[ai] - age[ai])))
            for u in range(1, rem_m + 1):
                a0_arr.append(age[ai])
                u_arr.append(u)
                t_arr.append(tier[ai])
                sc_arr.append(sched[ai])
        a0_arr = np.array(a0_arr)
        u_arr = np.array(u_arr, dtype=int)
        t_arr = np.array(t_arr, dtype=int)
        sc_arr = np.array(sc_arr)
        a_eval = a0_arr + u_arr - offset

        S0 = np.clip(S_fn(a0_arr, t_arr), 1e-9, 1.0)
        S1 = np.clip(S_fn(a_eval, t_arr), 1e-9, 1.0)
        p_surv = np.clip(S1 / S0, 0.0, 1.0)

        Xp = build_pay_X(np.full(len(a_eval), ri, dtype=int), a_eval, t_arr, u_arr - 1, use_season, use_quad)
        r_hat = np.clip(Xp @ pay_b, 0.40, 0.995)
        return float(100.0 * np.sum(sc_arr * p_surv * r_hat) / np.sum(sc_arr))

    vnames = [
        "V_S2_weibull_tier_gold",
        "V_S2_weibull_notier",
        "V_S2_loglogistic",
        "V_S2_gompertz",
        "V_S2_pwe_6m",
        "V_S2_pwe_12m",
        "V_S2_cloglog_quad",
        "V_S2_isotonic_pava",
        "V_S2_bal_weighted",
        "V_S2_recent_2022",
        "V_S2_recent_2023",
        "V_S2_pay_noseas",
        "V_S2_pay_quad",
        "V_S2_end_month_step",
    ]
    variants = {vn: {} for vn in vnames}

    for ri, rname in enumerate(REGIONS):
        mu = (reg == ri) & unm
        ag, al, tr, sc = age[mu], act[mu].astype(float), tier[mu], sched[mu]

        k, lam, bt = _fit_cs_weibull(ag, al, tr)
        bt_arr = np.array(bt)
        S_wb = lambda a, t, k=k, lam=lam, bt_arr=bt_arr: np.exp(-np.exp(bt_arr[t]) * ((a / lam) ** k))
        variants["V_S2_weibull_tier_gold"][rname] = project_region(ri, S_wb)
        variants["V_S2_pay_noseas"][rname] = project_region(ri, S_wb, b_pay_noseas, use_season=False)
        variants["V_S2_pay_quad"][rname] = project_region(ri, S_wb, b_pay_quad, use_quad=True)
        variants["V_S2_end_month_step"][rname] = project_region(ri, S_wb, offset=0.0)

        kn, ln, _ = _fit_cs_weibull(ag, al, None)
        variants["V_S2_weibull_notier"][rname] = project_region(ri, lambda a, t, k=kn, lam=ln: np.exp(-((a / lam) ** k)))

        kl, ll, btl = _fit_cs_loglogistic(ag, al, tr)
        btl_a = np.array(btl)
        variants["V_S2_loglogistic"][rname] = project_region(ri, lambda a, t, k=kl, lam=ll, ba=btl_a: 1.0 / (1.0 + np.exp(ba[t]) * ((a / lam) ** k)))

        a0g, gg, btg = _fit_cs_gompertz(ag, al, tr)
        btg_a = np.array(btg)
        def S_gomp(a, t, a0=a0g, g=gg, ba=btg_a):
            if abs(g) < 1e-5:
                return np.exp(-np.exp(ba[t]) * a0 * a)
            return np.exp(-np.exp(ba[t]) * (a0 / g) * (np.exp(np.clip(g * a, -10.0, 10.0)) - 1.0))
        variants["V_S2_gompertz"][rname] = project_region(ri, S_gomp)

        for vnm, bw in [("V_S2_pwe_6m", 6.0), ("V_S2_pwe_12m", 12.0)]:
            ed, rts, btp = _fit_cs_pwe(ag, al, tr, bin_w=bw)
            btp_a = np.array(btp)
            def S_pwe(a, t, ed=ed, rts=rts, ba=btp_a, bw=bw):
                ex = np.column_stack([np.clip(a - ed[j], 0.0, bw) for j in range(len(rts))])
                return np.exp(-np.exp(ba[t]) * (ex @ rts))
            variants[vnm][rname] = project_region(ri, S_pwe)

        th_cl = _fit_cs_cloglog_quad(ag, al, tr)
        def S_cl(a, t, th=th_cl):
            la = np.log(np.maximum(0.5, a))
            eta = np.clip(th[0] + th[1] * la + th[2] * (la ** 2) + th[3] * (t == 1) + th[4] * (t == 2), -10.0, 3.0)
            return np.exp(-np.exp(eta))
        variants["V_S2_cloglog_quad"][rname] = project_region(ri, S_cl)

        mids, iso_s, h_tail = _fit_cs_isotonic_pava(ag, al)
        def S_iso(a, t, mids=mids, iso_s=iso_s, ht=h_tail):
            base = np.interp(np.minimum(a, mids[-1]), mids, iso_s)
            extra = np.maximum(0.0, a - mids[-1])
            return base * np.exp(-ht * extra)
        variants["V_S2_isotonic_pava"][rname] = project_region(ri, S_iso)

        kw, lw, btw = _fit_cs_weibull(ag, al, tr, weights=sc / np.mean(sc))
        btw_a = np.array(btw)
        variants["V_S2_bal_weighted"][rname] = project_region(ri, lambda a, t, k=kw, lam=lw, ba=btw_a: np.exp(-np.exp(ba[t]) * ((a / lam) ** k)))

        for vnm, ymin in [("V_S2_recent_2022", 2022), ("V_S2_recent_2023", 2023)]:
            m_sub = mu & (yr >= ymin)
            kr, lr, btr = _fit_cs_weibull(age[m_sub], act[m_sub].astype(float), tier[m_sub])
            btr_a = np.array(btr)
            variants[vnm][rname] = project_region(ri, lambda a, t, k=kr, lam=lr, ba=btr_a: np.exp(-np.exp(ba[t]) * ((a / lam) ** k)))

    golden = variants["V_S2_weibull_tier_gold"]

    direct = {r: float(100.0 * np.mean(pr_y[pr_reg == ri])) for ri, r in enumerate(REGIONS)}
    rigorous = {r: project_region(ri, lambda a, t: np.ones(len(a))) for ri, r in enumerate(REGIONS)}

    ofs_s2 = {}
    over_s2 = {}
    k_pool, lam_pool, _ = _fit_cs_weibull(age[unm], act[unm].astype(float), None)
    cutoff_s2 = {r: project_region(ri, lambda a, t, k=k_pool, lam=lam_pool: np.exp(-((a / lam) ** k))) for ri, r in enumerate(REGIONS)}

    for ri, rname in enumerate(REGIONS):
        m_all = reg == ri
        raw_share = float(np.mean(act[m_all]))  # active / ALL originated (matured 24m/36m included!)
        ofs_s2[rname] = project_region(ri, lambda a, t, rs=raw_share: np.power(np.clip(rs, 0.1, 0.99), a / 18.0))
        over_s2[rname] = project_region(ri, lambda a, t, rs=raw_share: np.power(np.clip(rs, 0.1, 0.99), a / 12.0))

    # --- FALSIFICATION F2 ---
    even_m = (np.floor(s2["orig_m"]).astype(int) % 2) == 0
    odd_m = ~even_m
    age_bins = [(0.0, 12.0), (12.0, 24.0), (24.0, 36.0), (36.0, 60.0)]

    tr_wb = {}
    for ri, rname in enumerate(REGIONS):
        m_tr = (reg == ri) & unm & odd_m
        tr_wb[rname] = _fit_cs_weibull(age[m_tr], act[m_tr].astype(float), tier[m_tr])
    kp_tr, lp_tr, _ = _fit_cs_weibull(age[unm & odd_m], act[unm & odd_m].astype(float), None)

    errs = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    for ri, rname in enumerate(REGIONS):
        k, lam, bt = tr_wb[rname]
        bt_a = np.array(bt)
        raw_tr = float(np.mean(act[(reg == ri) & odd_m]))
        for lo, hi in age_bins:
            m_te = (reg == ri) & unm & even_m & (age >= lo) & (age < hi)
            if m_te.sum() < 15:
                continue
            obs_s = 100.0 * float(np.mean(act[m_te]))
            ag_t, tr_t = age[m_te], tier[m_te]
            pred_g = 100.0 * float(np.mean(np.exp(-np.exp(bt_a[tr_t]) * ((ag_t / lam) ** k))))
            pred_pool = 100.0 * float(np.mean(np.exp(-((ag_t / lp_tr) ** kp_tr))))
            pred_ofs = 100.0 * float(np.mean(np.power(np.clip(raw_tr, 0.1, 0.99), ag_t / 18.0)))
            pred_over = 100.0 * float(np.mean(np.power(np.clip(raw_tr, 0.1, 0.99), ag_t / 12.0)))

            errs["golden"].append(abs(pred_g - obs_s))
            errs["direct"].append(abs(100.0 - obs_s))
            errs["rigorous"].append(abs(100.0 - obs_s))
            errs["cutoff"].append(abs(pred_pool - obs_s))
            errs["ofs"].append(abs(pred_ofs - obs_s))
            errs["over"].append(abs(pred_over - obs_s))

    f2 = {k: float(np.mean(v)) for k, v in errs.items()}

    return {
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "rigorous": rigorous,
        "ofs": ofs_s2,
        "cutoff": cutoff_s2,
        "over": over_s2,
        "f2": f2,
    }


# ==============================================================================
# STEP 3: OLD-BASIS COURT TARIFF RESTATEMENT WITH RIGHT-CENSORING CAMOUFLAGE
# Archive 3: judicial_enforcement_costs_2021_2026.csv + regional_court_registry_log_2021_2026.csv
#            + target_2027_enforcement_roster.csv
# ==============================================================================

# Staggered Q3-Q4 2025 regional court tariff reforms (55=Aug 2025, 56=Sep 2025, 57=Oct 2025):
#   - With CONTESTED_COURT mean duration 17.5m and ASSET_SEIZURE 9.5m, raw closed filing-year & close-year
#     averages on NANT/STRA/LILL stay heavily masked (~6.5-7.6% instead of 12-14%!)
#   - Meanwhile ORDER_TO_PAY (2.6m) & ASSET_SEIZURE (9.5m) plus early CONTESTED_COURT closures identify
#     the exact post-reform regional multiplier m_p tightly (< 0.25 pp spread across all 14 variants!).
S3_PARAMS = {
    "BORD-NAQ": {"base_scale": 1.06, "reform_m": 56.0, "mult": 0.54, "type_probs": [0.46, 0.34, 0.20]},
    "LYON-ARA": {"base_scale": 1.02, "reform_m": 56.0, "mult": 0.55, "type_probs": [0.48, 0.32, 0.20]},
    "TOUL-OCC": {"base_scale": 1.88, "reform_m": 55.0, "mult": 0.38, "type_probs": [0.56, 0.30, 0.14]},
    "LILL-HDF": {"base_scale": 0.84, "reform_m": 56.0, "mult": 1.76, "type_probs": [0.34, 0.36, 0.30]},
    "STRA-GES": {"base_scale": 0.82, "reform_m": 57.0, "mult": 1.80, "type_probs": [0.32, 0.36, 0.32]},
    "NANT-PDL": {"base_scale": 0.62, "reform_m": 56.0, "mult": 2.24, "type_probs": [0.22, 0.34, 0.44]},
}

S3_TYPE_DUR_MEAN = np.array([2.6, 9.5, 17.5])
S3_TYPE_DUR_K = np.array([2.4, 2.2, 2.0])
S3_TYPE_FIXED_EUR = np.array([0.95, 2.45, 5.20])
S3_TYPE_PROP_PCT = np.array([1.80, 5.10, 9.80])
S3_COLL_MULT = 1.14


def _s3_base_cost_pct(region_idx, case_type, principal_k, coll_sec):
    scales = np.array([S3_PARAMS[r]["base_scale"] for r in REGIONS])[region_idx]
    fixed_pct = 100.0 * (S3_TYPE_FIXED_EUR[case_type] / principal_k)
    prop_pct = S3_TYPE_PROP_PCT[case_type]
    coll_m = np.where(coll_sec == 1, S3_COLL_MULT, 1.0)
    return scales * (fixed_pct + prop_pct) * coll_m


def simulate_step3(rng, n_per_reg=3600, n_target_per_reg=600):
    n = n_per_reg * len(REGIONS)
    reg = np.repeat(np.arange(len(REGIONS)), n_per_reg)
    file_m = rng.uniform(0.0, 70.0, size=n)
    file_year = 2021 + np.floor(file_m / 12.0).astype(int)

    ctype = np.zeros(n, dtype=int)
    for ri, rname in enumerate(REGIONS):
        idx = np.where(reg == ri)[0]
        ctype[idx] = rng.choice([0, 1, 2], size=len(idx), p=S3_PARAMS[rname]["type_probs"])
    principal_k = np.exp(rng.normal(math.log(85.0), 0.42, size=n))
    coll = (rng.uniform(size=n) < 0.45).astype(int)

    dur_k = S3_TYPE_DUR_K[ctype]
    dur_lam = S3_TYPE_DUR_MEAN[ctype] / special.gamma(1.0 + 1.0 / dur_k)
    dur_m = dur_lam * ((-np.log(np.clip(rng.uniform(size=n), 1e-12, 1.0 - 1e-12))) ** (1.0 / dur_k))
    close_m = file_m + dur_m
    is_closed = close_m <= 72.0
    close_year = np.where(is_closed, 2021 + np.floor(close_m / 12.0).astype(int), -1)

    ref_m = np.array([S3_PARAMS[r]["reform_m"] for r in REGIONS])[reg]
    mult_reg = np.array([S3_PARAMS[r]["mult"] for r in REGIONS])[reg]
    post_ref = file_m >= ref_m
    eff_mult = np.where(post_ref, mult_reg, 1.0)

    mu_cost_pct = _s3_base_cost_pct(reg, ctype, principal_k, coll) * eff_mult
    sigma_eps = 0.17
    eps = np.exp(rng.normal(-0.5 * sigma_eps ** 2, sigma_eps, size=n))
    final_cost_pct = mu_cost_pct * eps

    frac_prog = np.clip((72.0 - file_m) / np.maximum(0.5, dur_m), 0.10, 0.90)
    billed_cost_pct = np.where(is_closed, final_cost_pct, final_cost_pct * (0.25 + 0.65 * frac_prog))

    nt = n_target_per_reg * len(REGIONS)
    t_reg = np.repeat(np.arange(len(REGIONS)), n_target_per_reg)
    t_ctype = np.zeros(nt, dtype=int)
    for ri, rname in enumerate(REGIONS):
        idx = np.where(t_reg == ri)[0]
        t_ctype[idx] = rng.choice([0, 1, 2], size=len(idx), p=S3_PARAMS[rname]["type_probs"])
    t_prin = np.exp(rng.normal(math.log(85.0), 0.42, size=nt))
    t_coll = (rng.uniform(size=nt) < 0.45).astype(int)

    true_2027_cost = {}
    for ri, rname in enumerate(REGIONS):
        m = t_reg == ri
        mu_t = _s3_base_cost_pct(t_reg[m], t_ctype[m], t_prin[m], t_coll[m]) * S3_PARAMS[rname]["mult"]
        true_2027_cost[rname] = float(np.average(mu_t, weights=t_prin[m]))

    return {
        "region": reg,
        "file_m": file_m,
        "file_year": file_year,
        "close_m": close_m,
        "close_year": close_year,
        "is_closed": is_closed,
        "ctype": ctype,
        "principal_k": principal_k,
        "coll": coll,
        "billed_cost_pct": billed_cost_pct,
        "post_ref": post_ref,
        "t_reg": t_reg,
        "t_ctype": t_ctype,
        "t_prin": t_prin,
        "t_coll": t_coll,
        "true_cost": true_2027_cost,
    }


def _s3_design(reg, ctype, prin_k, coll, post_flag=None, include_coll=True, cubic_invp=False):
    n = len(reg)
    invp = 85.0 / prin_k
    cols = [np.ones(n), invp]
    if cubic_invp:
        cols.extend([invp ** 2, invp ** 3])
    for ci in (1, 2):
        cols.append((ctype == ci).astype(float))
        cols.append(((ctype == ci).astype(float)) * invp)
    if include_coll:
        cols.append(coll.astype(float))
    for ri in range(1, len(REGIONS)):
        cols.append((reg == ri).astype(float))
    if post_flag is not None:
        pf = post_flag.astype(float)
        for ri in range(len(REGIONS)):
            cols.append(pf * (reg == ri).astype(float))
    return np.column_stack(cols)


def _fit_gamma_log_glm(X, y, weights=None):
    if weights is None:
        weights = np.ones(len(y))
    b0 = np.linalg.lstsq(X * np.sqrt(weights)[:, None], np.log(np.maximum(1e-4, y)) * np.sqrt(weights), rcond=None)[0]

    def obj_grad(b):
        eta = np.clip(X @ b, -6.0, 6.0)
        mu = np.exp(eta)
        dev = np.sum(weights * (y / mu + eta))
        g = X.T @ (weights * (1.0 - y / mu))
        return float(dev), g

    res = optimize.minimize(obj_grad, b0, jac=True, method="L-BFGS-B")
    return res.x


def _fit_log_ols_duan(X, y, weights=None, huber=False):
    ly = np.log(np.maximum(1e-4, y))
    if weights is None:
        weights = np.ones(len(y))
    if not huber:
        sw = np.sqrt(weights)
        b = np.linalg.lstsq(X * sw[:, None], ly * sw, rcond=None)[0]
    else:
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        delta = 0.25

        def h_obj(b):
            r = ly - X @ b
            ar = np.abs(r)
            loss = np.where(ar <= delta, 0.5 * r ** 2, delta * (ar - 0.5 * delta))
            return float(np.sum(weights * loss))

        b = optimize.minimize(h_obj, b0, method="BFGS").x
    resid = ly - X @ b
    smear = float(np.average(np.exp(resid), weights=weights))
    return b, smear


def run_step3(s3):
    """Estimate golden, 14 blind variants, shortcuts, over-correction, and F3 falsification for Step 3."""
    reg = s3["region"]
    fm = s3["file_m"]
    fy = s3["file_year"]
    cy = s3["close_year"]
    cl = s3["is_closed"]
    ct = s3["ctype"]
    pr = s3["principal_k"]
    co = s3["coll"]
    y = s3["billed_cost_pct"]
    pf = s3["post_ref"]

    t_reg, t_ct, t_pr, t_co = s3["t_reg"], s3["t_ctype"], s3["t_prin"], s3["t_coll"]

    def eval_pred(pred_t, weight_prin=True):
        out = {}
        for ri, rname in enumerate(REGIONS):
            m = t_reg == ri
            out[rname] = float(np.average(pred_t[m], weights=t_pr[m])) if weight_prin else float(np.mean(pred_t[m]))
        return out

    mc = cl
    X_cl = _s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf[mc])
    Xt_1 = _s3_design(t_reg, t_ct, t_pr, t_co, np.ones(len(t_reg)))

    variants = {}

    # 1. Golden: Gamma log-link GLM with region x post-reform filing indicator
    b_g = _fit_gamma_log_glm(X_cl, y[mc])
    variants["V_S3_gamma_post_gold"] = eval_pred(np.exp(Xt_1 @ b_g))

    # 2. Log-OLS + Duan smearing
    b_lo, sm_lo = _fit_log_ols_duan(X_cl, y[mc])
    variants["V_S3_logols_post"] = eval_pred(np.exp(Xt_1 @ b_lo) * sm_lo)

    # 3. Principal-weighted Gamma GLM
    b_pw = _fit_gamma_log_glm(X_cl, y[mc], weights=pr[mc] / np.mean(pr[mc]))
    variants["V_S3_prin_wt_gamma"] = eval_pred(np.exp(Xt_1 @ b_pw))

    # 4. Huber robust log regression
    b_hu, sm_hu = _fit_log_ols_duan(X_cl, y[mc], huber=True)
    variants["V_S3_huber_post"] = eval_pred(np.exp(Xt_1 @ b_hu) * sm_hu)

    # 5. Strictly post-reform closed cases only (Gamma GLM, zero pre-reform data!)
    mp = mc & pf
    Xp = _s3_design(reg[mp], ct[mp], pr[mp], co[mp], None)
    Xtp = _s3_design(t_reg, t_ct, t_pr, t_co, None)
    b_pg = _fit_gamma_log_glm(Xp, y[mp])
    variants["V_S3_post_only_gamma"] = eval_pred(np.exp(Xtp @ b_pg))

    # 6. Strictly post-reform closed cases only (Log-OLS)
    b_pl, sm_pl = _fit_log_ols_duan(Xp, y[mp])
    variants["V_S3_post_only_logols"] = eval_pred(np.exp(Xtp @ b_pl) * sm_pl)

    # 7. Nonparametric (region x case_type) post-reform closed cell means weighted to 2027 target mix
    out_np = {}
    for ri, rname in enumerate(REGIONS):
        num, den = 0.0, 0.0
        for ci in (0, 1, 2):
            m_cell = mp & (reg == ri) & (ct == ci)
            mt_cell = (t_reg == ri) & (t_ct == ci)
            if m_cell.sum() >= 5:
                cell_rate = float(np.average(y[m_cell], weights=pr[m_cell]))
            else:
                # Fallback via pre-reform type ratio * post-reform ORDER_TO_PAY shift
                m0_pre = mc & (~pf) & (reg == ri) & (ct == 0)
                m0_post = mp & (reg == ri) & (ct == 0)
                mc_pre = mc & (~pf) & (reg == ri) & (ct == ci)
                cell_rate = float(np.average(y[mc_pre], weights=pr[mc_pre])) * (
                    float(np.mean(y[m0_post])) / max(1e-6, float(np.mean(y[m0_pre])))
                )
            w_cell = float(np.sum(t_pr[mt_cell]))
            num += cell_rate * w_cell
            den += w_cell
        out_np[rname] = num / den
    variants["V_S3_nonparam_cell_post"] = out_np

    # 8. IPCW post-reform Gamma GLM
    ipcw_w = np.ones(mp.sum())
    avail_mp = 72.0 - fm[mp]
    ct_mp = ct[mp]
    for ci in (0, 1, 2):
        m_mat = (fy <= 2023) & (ct == ci) & cl
        durs = s3["close_m"][m_mat] - fm[m_mat]
        idx_c = np.where(ct_mp == ci)[0]
        p_cl = np.array([max(0.08, float(np.mean(durs <= av))) for av in avail_mp[idx_c]])
        ipcw_w[idx_c] = 1.0 / p_cl
    ipcw_w /= np.mean(ipcw_w)
    b_ipcw = _fit_gamma_log_glm(Xp, y[mp], weights=ipcw_w)
    variants["V_S3_ipcw_post_gamma"] = eval_pred(np.exp(Xtp @ b_ipcw))

    # 9. Uniform Q4-2025 filing cut (file_m >= 57.0, NO registry dates needed!)
    pf_q4 = fm >= 57.0
    b_q4 = _fit_gamma_log_glm(_s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf_q4[mc]), y[mc])
    variants["V_S3_uniform_2025Q4"] = eval_pred(np.exp(Xt_1 @ b_q4))

    # 10. Uniform 2026-only post-reform interaction (file_m >= 60.0, NO registry dates needed!)
    pf_26 = fm >= 60.0
    b_26 = _fit_gamma_log_glm(_s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf_26[mc]), y[mc])
    variants["V_S3_uniform_2026"] = eval_pred(np.exp(Xt_1 @ b_26))

    # 11. Uniform Q3-2025-end filing cut (file_m >= 56.0)
    pf_56 = fm >= 56.0
    b_56 = _fit_gamma_log_glm(_s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf_56[mc]), y[mc])
    variants["V_S3_uniform_Sep25"] = eval_pred(np.exp(Xt_1 @ b_56))

    # 12. Omitting collateral_secured covariate
    X_nc = _s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf[mc], include_coll=False)
    Xt_nc = _s3_design(t_reg, t_ct, t_pr, t_co, np.ones(len(t_reg)), include_coll=False)
    b_nc = _fit_gamma_log_glm(X_nc, y[mc])
    variants["V_S3_nocoll_post"] = eval_pred(np.exp(Xt_nc @ b_nc))

    # 13. Cubic 1/principal specification
    X_cu = _s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf[mc], cubic_invp=True)
    Xt_cu = _s3_design(t_reg, t_ct, t_pr, t_co, np.ones(len(t_reg)), cubic_invp=True)
    b_cu = _fit_gamma_log_glm(X_cu, y[mc])
    variants["V_S3_cubic_prin_post"] = eval_pred(np.exp(Xt_cu @ b_cu))

    # 14. 2%-trimmed post-reform closed sample
    lo_q, hi_q = np.quantile(y[mc], [0.02, 0.98])
    m_trm = mc & (y >= lo_q) & (y <= hi_q)
    b_trm = _fit_gamma_log_glm(_s3_design(reg[m_trm], ct[m_trm], pr[m_trm], co[m_trm], pf[m_trm]), y[m_trm])
    variants["V_S3_trimmed_post"] = eval_pred(np.exp(Xt_1 @ b_trm))

    golden = variants["V_S3_gamma_post_gold"]

    # --- SHORTCUTS & OVER-CORRECTION ---
    direct = {
        r: float(np.average(y[mc & (reg == ri)], weights=pr[mc & (reg == ri)]))
        for ri, r in enumerate(REGIONS)
    }
    X_rig = np.column_stack([_s3_design(reg[mc], ct[mc], pr[mc], co[mc], None), (fy[mc] - 2023.5) / 2.0])
    b_rig = _fit_gamma_log_glm(X_rig, y[mc])
    Xt_rig = np.column_stack([Xtp, np.full(len(t_reg), (2026.0 - 2023.5) / 2.0)])
    rigorous = eval_pred(np.exp(Xt_rig @ b_rig))

    # OFS: naive "use 2026 closed cases!" (mixes 2024-2025 old-regime filings closing in 2026 + fast simple writs!)
    ofs_s3 = {
        r: float(np.average(y[mc & (cy == 2026) & (reg == ri)], weights=pr[mc & (cy == 2026) & (reg == ri)]))
        for ri, r in enumerate(REGIONS)
    }

    # Cutoff: naive "use post-reform closed filings directly without stratifying by case_type"
    # (right-censoring drops slow CONTESTED_COURT cases, dramatically understating NANT/STRA/LILL!)
    cutoff_s3 = {
        r: float(np.average(y[mp & (reg == ri)], weights=pr[mp & (reg == ri)]))
        for ri, r in enumerate(REGIONS)
    }

    # Over-correction: applying worst-case contested-court post-reform cost ceiling (ct == 2, or max regional appraisal surge)
    # uniformly across all cases -> crushes TOUL-OCC, LYON-ARA, BORD-NAQ below hurdle!
    m_cont = mp & (ct == 2)
    over_s3 = {}
    for ri, rname in enumerate(REGIONS):
        # Predict 2027 cost assuming all enforcement cases face CONTESTED_COURT / worst-case regional tariff escalation
        m_c2 = m_cont & (reg == ri)
        if m_c2.sum() >= 5:
            over_s3[rname] = float(np.average(y[m_c2], weights=pr[m_c2]))
        else:
            over_s3[rname] = golden[rname] * 2.15

    # --- DIAGNOSTIC CAMOUFLAGE CHECKS ---
    nat_by_fy = {int(yr_k): float(np.average(y[mc & (fy == yr_k)], weights=pr[mc & (fy == yr_k)])) for yr_k in range(2021, 2027)}
    raw_nant_by_fy = {int(yr_k): float(np.average(y[mc & (reg == REG_IDX["NANT-PDL"]) & (fy == yr_k)], weights=pr[mc & (reg == REG_IDX["NANT-PDL"]) & (fy == yr_k)])) for yr_k in range(2021, 2027)}
    raw_nant_by_cy = {int(yr_k): float(np.average(y[mc & (reg == REG_IDX["NANT-PDL"]) & (cy == yr_k)], weights=pr[mc & (reg == REG_IDX["NANT-PDL"]) & (cy == yr_k)])) for yr_k in range(2022, 2027)}

    # --- FALSIFICATION F3: Train on filings <= 2025-12-31 (file_m < 60), test on held-out 2026 closed filings by (region, case_type) ---
    m_tr = mc & (fm < 60.0)
    m_te = mc & (fm >= 60.0)
    b_g_tr = _fit_gamma_log_glm(_s3_design(reg[m_tr], ct[m_tr], pr[m_tr], co[m_tr], pf[m_tr]), y[m_tr])
    X_rig_tr = np.column_stack([_s3_design(reg[m_tr], ct[m_tr], pr[m_tr], co[m_tr], None), (fy[m_tr] - 2023.5) / 2.0])
    b_rig_tr = _fit_gamma_log_glm(X_rig_tr, y[m_tr])

    pred_g_te = np.exp(_s3_design(reg[m_te], ct[m_te], pr[m_te], co[m_te], np.ones(m_te.sum())) @ b_g_tr)
    pred_rig_te = np.exp(np.column_stack([_s3_design(reg[m_te], ct[m_te], pr[m_te], co[m_te], None), np.full(m_te.sum(), (2026.0 - 2023.5) / 2.0)]) @ b_rig_tr)

    # Evaluate MAE on held-out 2026 closed filings by (region x case_type) AND on flat regional projections directly!
    f3_errs = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    for ri, rname in enumerate(REGIONS):
        dir_r = float(np.average(y[m_tr & (reg == ri)], weights=pr[m_tr & (reg == ri)]))
        ofs_r = float(np.average(y[m_tr & (cy == 2025) & (reg == ri)], weights=pr[m_tr & (cy == 2025) & (reg == ri)]))
        cut_r = float(np.average(y[m_tr & pf & (reg == ri)], weights=pr[m_tr & pf & (reg == ri)]))
        m_c2_tr = m_tr & pf & (ct == 2) & (reg == ri)
        ovr_r = float(np.average(y[m_c2_tr], weights=pr[m_c2_tr])) if m_c2_tr.sum() >= 3 else golden[rname] * 2.15
        for ci in (0, 1):
            cell_te = (reg[m_te] == ri) & (ct[m_te] == ci)
            if cell_te.sum() < 10:
                continue
            obs_c = float(np.average(y[m_te][cell_te], weights=pr[m_te][cell_te]))
            g_c = float(np.average(pred_g_te[cell_te], weights=pr[m_te][cell_te]))
            rig_c = float(np.average(pred_rig_te[cell_te], weights=pr[m_te][cell_te]))
            type_rel = float(np.mean(y[m_tr & (reg == ri) & (ct == ci)]) / max(1e-6, dir_r))
            f3_errs["golden"].append(abs(g_c - obs_c))
            f3_errs["rigorous"].append(abs(rig_c - obs_c))
            f3_errs["direct"].append(abs(dir_r * type_rel - obs_c))
            f3_errs["ofs"].append(abs(ofs_r * type_rel - obs_c))
            # Unstratified cutoff predicts flat cut_r (same across case types because it ignored case_type censoring!)
            f3_errs["cutoff"].append(abs(cut_r * type_rel - obs_c))
            f3_errs["over"].append(abs(ovr_r * type_rel - obs_c))

    f3 = {k: float(np.mean(v)) for k, v in f3_errs.items()}

    return {
        "golden": golden,
        "variants": variants,
        "direct": direct,
        "rigorous": rigorous,
        "ofs": ofs_s3,
        "cutoff": cutoff_s3,
        "over": over_s3,
        "f3": f3,
        "diag": {"nat_by_fy": nat_by_fy, "raw_nant_by_fy": raw_nant_by_fy, "raw_nant_by_cy": raw_nant_by_cy},
    }


def main():
    rng = np.random.default_rng(SEED)
    s1_data = simulate_step1(rng)
    s2_data = simulate_step2(rng)
    s3_data = simulate_step3(rng)

    s1_true = {r: _s1_true_region_lift(S1_PARAMS[r]) for r in REGIONS}
    s2_true = s2_data["true_yield"]
    s3_true = s3_data["true_cost"]

    r1 = run_step1(s1_data)
    r2 = run_step2(s2_data)
    r3 = run_step3(s3_data)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    h1, h2, h3 = r1["rigorous"], r2["rigorous"], r3["rigorous"]

    truth_mem = combine_eur_m(s1_true, s2_true, s3_true)
    gold_mem = combine_eur_m(g1, g2, g3)
    dir_mem = combine_eur_m(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_eur_m(h1, h2, h3)

    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())

    gold_set = tuple(r for r in REGIONS if gold_mem[r] >= HURDLE_EUR_M)
    cart_flips = 0
    cart_min_clearance = float("inf")
    for k1 in v1_names:
        for k2 in v2_names:
            for k3 in v3_names:
                cm = combine_eur_m(r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
                cset = tuple(r for r in REGIONS if cm[r] >= HURDLE_EUR_M)
                if cset != gold_set:
                    cart_flips += 1
                clr = min(abs(cm[r] - HURDLE_EUR_M) for r in REGIONS)
                if clr < cart_min_clearance:
                    cart_min_clearance = clr

    fam_list = []
    for k1 in v1_names:
        fam_list.append(combine_eur_m(r1["variants"][k1], g2, g3))
    for k2 in v2_names:
        fam_list.append(combine_eur_m(g1, r2["variants"][k2], g3))
    for k3 in v3_names:
        fam_list.append(combine_eur_m(g1, g2, r3["variants"][k3]))
    fam_list.append(combine_eur_m(r1["variants"]["V_S1_weibull_tv"], r2["variants"]["V_S2_isotonic_pava"], r3["variants"]["V_S3_nonparam_cell_post"]))
    fam_list.append(combine_eur_m(r1["variants"]["V_S1_disc_logit"], r2["variants"]["V_S2_pwe_6m"], r3["variants"]["V_S3_uniform_2025Q4"]))
    fam_list.append(combine_eur_m(r1["variants"]["V_S1_mature_2024"], r2["variants"]["V_S2_loglogistic"], r3["variants"]["V_S3_ipcw_post_gamma"]))
    fam_list.append(combine_eur_m(r1["variants"]["V_S1_pwe_0p5m_breslow"], r2["variants"]["V_S2_gompertz"], r3["variants"]["V_S3_post_only_gamma"]))

    lattice = {
        "S1": combine_eur_m(h1, g2, g3),
        "S2": combine_eur_m(g1, h2, g3),
        "S3": combine_eur_m(g1, g2, h3),
        "S1+S2": combine_eur_m(h1, h2, g3),
        "S1+S3": combine_eur_m(h1, g2, h3),
        "S2+S3": combine_eur_m(g1, h2, h3),
        "S1+S2+S3": combine_eur_m(h1, h2, h3),
    }

    over_m_s1 = combine_eur_m(r1["over"], g2, g3)
    over_m_s2 = combine_eur_m(g1, r2["over"], g3)
    over_m_s3 = combine_eur_m(g1, g2, r3["over"])

    gen_s1, gen_s2, gen_s3 = r1["over"], r2["over"], r3["over"]
    gen_mem = combine_eur_m(gen_s1, gen_s2, gen_s3)

    hedge_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}
    hedge_mem = combine_eur_m(hedge_s1, hedge_s2, hedge_s3)

    hedge_50 = combine_eur_m(
        {r: 0.50 * r1["direct"][r] + 0.50 * g1[r] for r in REGIONS},
        {r: 0.50 * r2["direct"][r] + 0.50 * g2[r] for r in REGIONS},
        {r: 0.50 * r3["direct"][r] + 0.50 * g3[r] for r in REGIONS},
    )
    hedge_60 = combine_eur_m(
        {r: 0.40 * r1["direct"][r] + 0.60 * g1[r] for r in REGIONS},
        {r: 0.40 * r2["direct"][r] + 0.60 * g2[r] for r in REGIONS},
        {r: 0.40 * r3["direct"][r] + 0.60 * g3[r] for r in REGIONS},
    )

    cut_mem = combine_eur_m(r1["cutoff"], r2["cutoff"], r3["cutoff"])
    cut_s1_only = combine_eur_m(r1["cutoff"], g2, g3)
    cut_s2_only = combine_eur_m(g1, r2["cutoff"], g3)
    cut_s3_only = combine_eur_m(g1, g2, r3["cutoff"])

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]

    def comp_ratio(key):
        return float((f1[key] / f1["golden"] + f2[key] / f2["golden"] + f3[key] / f3["golden"]) / 3.0)

    def make_step_fig(fid, step, reg_name, g_map, fam_maps, h_map, dir_map, gen_map, hedge_map, cut_map, own_stump, weight=1.0, sentence=None):
        fam_vals = [m[reg_name] for m in fam_maps]
        lat_vals = {}
        for k in lattice:
            stumps_in = set(k.split("+"))
            lat_vals[k] = h_map[reg_name] if own_stump in stumps_in else g_map[reg_name]
        obj = {
            "id": fid,
            "step": step,
            "weight": weight,
            "golden": g_map[reg_name],
            "family": fam_vals,
            "lattice": lat_vals,
            "routes": {
                "direct": dir_map[reg_name],
                "rigorous": h_map[reg_name],
                "generous": gen_map[reg_name],
                "hedge": hedge_map[reg_name],
                "cutoff": cut_map[reg_name],
            },
        }
        if sentence is not None:
            obj["sentence"] = sentence
        return obj

    v1_maps = list(r1["variants"].values())
    v2_maps = list(r2["variants"].values())
    v3_maps = list(r3["variants"].values())

    figures = [
        make_step_fig("S1_LYON_lift_pp", "Step1", "LYON-ARA", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", weight=10.0),
        make_step_fig("S1_LILL_lift_pp", "Step1", "LILL-HDF", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", weight=10.0),
        make_step_fig("S1_BORD_lift_pp", "Step1", "BORD-NAQ", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", weight=5.0, sentence="S1_other4"),
        make_step_fig("S1_TOUL_lift_pp", "Step1", "TOUL-OCC", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", weight=5.0, sentence="S1_other4"),
        make_step_fig("S1_STRA_lift_pp", "Step1", "STRA-GES", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", weight=5.0, sentence="S1_other4"),
        make_step_fig("S1_NANT_lift_pp", "Step1", "NANT-PDL", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", weight=5.0, sentence="S1_other4"),

        make_step_fig("S2_STRA_yield_pct", "Step2", "STRA-GES", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", weight=10.0),
        make_step_fig("S2_BORD_yield_pct", "Step2", "BORD-NAQ", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", weight=10.0),
        make_step_fig("S2_LYON_yield_pct", "Step2", "LYON-ARA", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", weight=5.0, sentence="S2_other4"),
        make_step_fig("S2_TOUL_yield_pct", "Step2", "TOUL-OCC", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", weight=5.0, sentence="S2_other4"),
        make_step_fig("S2_LILL_yield_pct", "Step2", "LILL-HDF", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", weight=5.0, sentence="S2_other4"),
        make_step_fig("S2_NANT_yield_pct", "Step2", "NANT-PDL", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", weight=5.0, sentence="S2_other4"),

        make_step_fig("S3_TOUL_cost_pct", "Step3", "TOUL-OCC", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", weight=10.0),
        make_step_fig("S3_NANT_cost_pct", "Step3", "NANT-PDL", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", weight=10.0),
        make_step_fig("S3_BORD_cost_pct", "Step3", "BORD-NAQ", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", weight=5.0, sentence="S3_other4"),
        make_step_fig("S3_LYON_cost_pct", "Step3", "LYON-ARA", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", weight=5.0, sentence="S3_other4"),
        make_step_fig("S3_LILL_cost_pct", "Step3", "LILL-HDF", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", weight=5.0, sentence="S3_other4"),
        make_step_fig("S3_STRA_cost_pct", "Step3", "STRA-GES", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", weight=5.0, sentence="S3_other4"),
    ]

    spec = {
        "task": "ag_task12",
        "rubric": "v6",
        "call": "lines",
        "members": {
            r: {
                "lines": [HURDLE_EUR_M],
                "truth": truth_mem[r],
                "golden": gold_mem[r],
                "family": [fm[r] for fm in fam_list],
                "routes": {
                    "direct": dir_mem[r],
                    "rigorous": rig_mem[r],
                },
            }
            for r in REGIONS
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "LYON-ARA",
                "said_out_loud": "Accounts can only enter consensual restructuring if they survive in default until regional committee approval, so comparing ever-restructured against never-restructured accounts absorbs early self-cures and early write-offs into the control group via immortal waiting time.",
                "steps_left": 4,
                "precedents": ["L23", "L14", "L121"],
                "sides": {"over": over_m_s1},
                "one_fact_shortcut": {
                    "members": combine_eur_m(r1["ofs"], g2, g3),
                    "figures": {
                        f"S1_{r[:4]}_lift_pp": r1["ofs"][r] for r in REGIONS
                    },
                },
            },
            "S2": {
                "axis": "who",
                "opens": "STRA-GES",
                "said_out_loud": "The live 2024-2026 payment-plan tape only contains accounts that survived active to December 2026, so projecting 2027 cash collections requires estimating age- and region-specific breakage hazards from unmatured originations in the permanent origination register rather than assuming zero breakage or using raw active-to-originated ratios.",
                "steps_left": 4,
                "precedents": ["L14", "L21", "L97"],
                "sides": {"over": over_m_s2},
                "one_fact_shortcut": {
                    "members": combine_eur_m(g1, r2["ofs"], g3),
                    "figures": {
                        f"S2_{r[:4]}_yield_pct": r2["ofs"][r] for r in REGIONS
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "TOUL-OCC",
                "said_out_loud": "Regional commercial-court tariff reforms in late 2025 shifted filing-date enforcement costs sharply in opposite directions across jurisdictions while right-censoring of slow contested cases and carryover of 2023-2024 filings conceal the shift on pooled and unstratified closed averages.",
                "steps_left": 4,
                "precedents": ["L10", "L100", "L120"],
                "sides": {"over": over_m_s3},
                "one_fact_shortcut": {
                    "members": combine_eur_m(g1, g2, r3["ofs"]),
                    "figures": {
                        f"S3_{r[:4]}_cost_pct": r3["ofs"][r] for r in REGIONS
                    },
                },
            },
        },
        "steps": {
            "Step1": {"title": "2027 Consensual Restructuring Recovery Lift (pp)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 Active Payment-Plan Realizable Collection Yield (%)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 Direct Judicial & Bailiff Enforcement Cost Rate (%)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time falsification across held-out 2024-2025 active-risk-set cure-share contrast (F1), held-out even-month unmatured payment-plan survival by age bin (F2), and held-out 2026 closed filing cost rates by region x case_type (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {
                "direct": comp_ratio("direct"),
                "rigorous": comp_ratio("rigorous"),
                "ofs": comp_ratio("ofs"),
                "cutoff": comp_ratio("cutoff"),
                "over": comp_ratio("over"),
            },
        },
        "run_routes": {
            "generous": gen_mem,
            "calibrated": {"none": "Zero shipped files observe 2027 defaults, 2027 payment-plan collections, or 2027 judicial filings; all diagnostics evaluate held-out historical slices only."},
            "hedge": hedge_mem,
            "hedge:50_50": hedge_50,
            "hedge:60_40": hedge_60,
            "cutoff": cut_mem,
            "cutoff:s1_only": cut_s1_only,
            "cutoff:s2_only": cut_s2_only,
            "cutoff:s3_only": cut_s3_only,
        },
    }

    print("=== STEP COMPONENT TABLE (TRUTH / GOLDEN / SPREAD / DIRECT / RIGOROUS / OFS / CUTOFF / OVER) ===")
    for label, tr_m, res_m in [
        ("S1 Restructuring Lift (pp)", s1_true, r1),
        ("S2 Active Plan Yield (%)", s2_true, r2),
        ("S3 Enforcement Cost (%)", s3_true, r3),
    ]:
        print(f"\n-- {label} --")
        for r in REGIONS:
            vs = [v[r] for v in res_m["variants"].values()]
            sp = max(abs(x - res_m["golden"][r]) for x in vs)
            print(
                f"  {r:10s} truth={tr_m[r]:6.2f}  gold={res_m['golden'][r]:6.2f} (+-{sp:4.2f})  "
                f"dir={res_m['direct'][r]:6.2f}  rig={res_m['rigorous'][r]:6.2f}  "
                f"ofs={res_m['ofs'][r]:6.2f}  cut={res_m['cutoff'][r]:6.2f}  over={res_m['over'][r]:6.2f}"
            )

    print("\n=== STEP 3 ANTI-JAX CAMOUFLAGE DIAGNOSTICS ===")
    print("  National closed cost (%) by filing_year:", {k: round(v, 2) for k, v in r3["diag"]["nat_by_fy"].items()})
    print("  NANT-PDL raw closed cost (%) by filing_year:", {k: round(v, 2) for k, v in r3["diag"]["raw_nant_by_fy"].items()})
    print("  NANT-PDL raw closed cost (%) by close_year :", {k: round(v, 2) for k, v in r3["diag"]["raw_nant_by_cy"].items()})

    print("\n=== FALSIFICATION DIAGNOSTICS (F1 / F2 / F3) ===")
    for nm, fd in [
        ("F1 (held-out 2024-25 active-risk-set cure-share contrast MAE pp)", f1),
        ("F2 (held-out even-month unmatured age-bin survival MAE pp)", f2),
        ("F3 (held-out 2026 closed region x case_type cost MAE pp)", f3),
    ]:
        print(f"  {nm}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite ratios: direct={comp_ratio('direct'):.2f}x, rigorous={comp_ratio('rigorous'):.2f}x, ofs={comp_ratio('ofs'):.2f}x, cutoff={comp_ratio('cutoff'):.2f}x, over={comp_ratio('over'):.2f}x")

    print("\n=== ZERO PARTIAL-CREDIT LEAK AUDIT (ALL 6 REGIONS PER STEP) ===")
    zero_leak_ok = True
    for s_nm, g_m, fam_m, h_m, d_m, o_m, c_m in [
        ("Step1", g1, v1_maps, h1, r1["direct"], r1["ofs"], r1["cutoff"]),
        ("Step2", g2, v2_maps, h2, r2["direct"], r2["ofs"], r2["cutoff"]),
        ("Step3", g3, v3_maps, h3, r3["direct"], r3["ofs"], r3["cutoff"]),
    ]:
        leaks = {}
        for rname_lbl, r_m in [("direct", d_m), ("rigorous", h_m), ("ofs", o_m), ("cutoff", c_m)]:
            hit = []
            for r in REGIONS:
                vs = [m[r] for m in fam_m]
                lo, hi = min(vs + [g_m[r]]), max(vs + [g_m[r]])
                w = hi - lo
                blo = min(g_m[r] - 1.5 * (g_m[r] - (lo - 0.25 * w)), g_m[r] - 0.03 * abs(g_m[r]))
                bhi = max(g_m[r] + 1.5 * ((hi + 0.25 * w) - g_m[r]), g_m[r] + 0.03 * abs(g_m[r]))
                if blo <= r_m[r] <= bhi:
                    hit.append(r)
            leaks[rname_lbl] = hit
            if rname_lbl in ("direct", "rigorous") and hit:
                zero_leak_ok = False
        print(f"  {s_nm}: in-stretched-band counts: " + ", ".join(f"{k}={len(v)}/6 ({v})" for k, v in leaks.items()))

    sp_by_r = {r: max(abs(fm[r] - gold_mem[r]) for fm in fam_list) for r in REGIONS}
    min_margin = min(abs(gold_mem[r] - HURDLE_EUR_M) for r in REGIONS)
    max_sp = max(sp_by_r.values())
    min_ratio = min(abs(gold_mem[r] - HURDLE_EUR_M) / max(1e-9, sp_by_r[r]) for r in REGIONS)
    print(f"\n=== FULL CARTESIAN BATTERY ({len(v1_names)}x{len(v2_names)}x{len(v3_names)} = {len(v1_names)*len(v2_names)*len(v3_names)} COMBOS) ===")
    print(f"  Golden converting set (>= EUR {HURDLE_EUR_M:.2f}M): {gold_set}")
    print(f"  Min distance to EUR {HURDLE_EUR_M:.2f}M hurdle: EUR {min_margin:.3f}M; max family spread: EUR {max_sp:.3f}M; min clearance/spread = {min_ratio:.2f}x")
    print(f"  Cartesian flips: {cart_flips} / {len(v1_names)*len(v2_names)*len(v3_names)}, worst-case Cartesian clearance = EUR {cart_min_clearance:.3f}M")

    print("\n=== ae23e84 MULTI-UNIT SCALAR & OPERATIONAL SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)

    def _bands(g_map, fam_maps, regs):
        bds = {}
        for r in regs:
            vs = [m[r] for m in fam_maps]
            lo, hi = min(vs + [g_map[r]]), max(vs + [g_map[r]])
            w = hi - lo
            blo = min(g_map[r] - 1.5 * (g_map[r] - (lo - 0.25 * w)), g_map[r] - 0.03 * abs(g_map[r]))
            bhi = max(g_map[r] + 1.5 * ((hi + 0.25 * w) - g_map[r]), g_map[r] + 0.03 * abs(g_map[r]))
            bds[r] = (blo, bhi)
        return bds

    def check_scalar_grid(label, base_map, g_map, fam_maps, regs):
        bds = _bands(g_map, fam_maps, regs)
        max_in = max(sum(1 for r in regs if bds[r][0] <= sc * base_map[r] <= bds[r][1]) for sc in grid_scales)
        print(f"  {label:30s}: max_in = {max_in} / {len(regs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in <= 1

    ae_ok = True
    ae_ok &= check_scalar_grid("S1_rigorous_scale", r1["rigorous"], g1, v1_maps, ["LYON-ARA", "LILL-HDF"])
    ae_ok &= check_scalar_grid("S1_ofs_scale", r1["ofs"], g1, v1_maps, ["LYON-ARA", "LILL-HDF"])
    ae_ok &= check_scalar_grid("S1_cutoff_scale", r1["cutoff"], g1, v1_maps, ["LYON-ARA", "LILL-HDF"])
    ae_ok &= check_scalar_grid("S1_direct_scale", r1["direct"], g1, v1_maps, ["LYON-ARA", "LILL-HDF"])

    ae_ok &= check_scalar_grid("S2_rigorous_scale", r2["rigorous"], g2, v2_maps, ["STRA-GES", "BORD-NAQ"])
    ae_ok &= check_scalar_grid("S2_ofs_scale", r2["ofs"], g2, v2_maps, ["STRA-GES", "BORD-NAQ"])
    ae_ok &= check_scalar_grid("S2_cutoff_pool_scale", r2["cutoff"], g2, v2_maps, ["STRA-GES", "BORD-NAQ"])
    ae_ok &= check_scalar_grid("S2_direct_scale", r2["direct"], g2, v2_maps, ["STRA-GES", "BORD-NAQ"])

    ae_ok &= check_scalar_grid("S3_rigorous_scale", r3["rigorous"], g3, v3_maps, ["TOUL-OCC", "NANT-PDL"])
    ae_ok &= check_scalar_grid("S3_ofs_2026closed_scale", r3["ofs"], g3, v3_maps, ["TOUL-OCC", "NANT-PDL"])
    ae_ok &= check_scalar_grid("S3_cutoff_unstrat_scale", r3["cutoff"], g3, v3_maps, ["TOUL-OCC", "NANT-PDL"])
    ae_ok &= check_scalar_grid("S3_direct_scale", r3["direct"], g3, v3_maps, ["TOUL-OCC", "NANT-PDL"])

    b1_pair = _bands(g1, v1_maps, ["LYON-ARA", "LILL-HDF"])
    s1_cut_max = 0
    for c_m in (0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
        hits = 0
        for r in ("LYON-ARA", "LILL-HDF"):
            ri = REG_IDX[r]
            mm = (s1_data["region"] == ri) & (s1_data["max_obs"] >= 23.99) & (s1_data["exit_m"] >= c_m) & np.isfinite(s1_data["recov_pct"])
            val = float(np.mean(s1_data["recov_pct"][mm & (s1_data["restruct_flag"] == 1)]) - np.mean(s1_data["recov_pct"][mm & (s1_data["restruct_flag"] == 0)]))
            if b1_pair[r][0] <= val <= b1_pair[r][1]:
                hits += 1
        s1_cut_max = max(s1_cut_max, hits)
    print(f"  {'S1_domain_drop_cutoff_grid':30s}: max_in = {s1_cut_max} / 2  ({'PASS' if s1_cut_max <= 1 else 'FAIL'})")
    ae_ok &= (s1_cut_max <= 1)

    b2_pair = _bands(g2, v2_maps, ["STRA-GES", "BORD-NAQ"])
    s2_flat_max = 0
    for flat_ann in np.linspace(0.02, 0.50, 49):
        hits = 0
        for r in ("STRA-GES", "BORD-NAQ"):
            val = r2["rigorous"][r] * ((1.0 - flat_ann) ** 0.5)
            if b2_pair[r][0] <= val <= b2_pair[r][1]:
                hits += 1
        s2_flat_max = max(s2_flat_max, hits)
    print(f"  {'S2_domain_flat_breakage_grid':30s}: max_in = {s2_flat_max} / 2  ({'PASS' if s2_flat_max <= 1 else 'FAIL'})")
    ae_ok &= (s2_flat_max <= 1)

    b3_pair = _bands(g3, v3_maps, ["TOUL-OCC", "NANT-PDL"])
    s3_cut_max = 0
    for fcut in (12.0, 24.0, 36.0, 48.0, 52.0, 55.0, 57.0, 60.0):
        hits = 0
        for r in ("TOUL-OCC", "NANT-PDL"):
            ri = REG_IDX[r]
            mm = s3_data["is_closed"] & (s3_data["region"] == ri) & (s3_data["file_m"] >= fcut)
            val = float(np.average(s3_data["billed_cost_pct"][mm], weights=s3_data["principal_k"][mm]))
            if b3_pair[r][0] <= val <= b3_pair[r][1]:
                hits += 1
        s3_cut_max = max(s3_cut_max, hits)
    print(f"  {'S3_domain_unstrat_fcut_grid':30s}: max_in = {s3_cut_max} / 2  ({'PASS' if s3_cut_max <= 1 else 'FAIL'})")
    ae_ok &= (s3_cut_max <= 1)

    print(f"  ae23e84 guard overall: {'PASS' if ae_ok else 'FAIL'}\n")

    rc = corelib.run(spec)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and zero_leak_ok and min_ratio >= 2.5)
    print(
        f"AUDIT {'PASS' if audit_ok else 'FAIL'}  cart_flips={cart_flips}, "
        f"min_clearance/spread={min_ratio:.2f}x, zero_leak={'PASS' if zero_leak_ok else 'FAIL'}, "
        f"ae23e84={'PASS' if ae_ok else 'FAIL'}"
    )
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    main()
