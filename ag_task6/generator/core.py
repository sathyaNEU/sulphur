#!/usr/bin/env python3
"""Stump core for ag_task6 (v2) -- Trondelag Regional Enterprise & Workforce Development Board (TREWDB).

Domain: Economics & Econometrics / causal-identification-did-iv-rd-synthetic-control / experiment-causal
World: Trondelag Regional Enterprise & Workforce Development Board (Trondheim, Norway, NOK millions/yr)
Decision: Three-tier 2027 program renewal classification across 6 PROPOSED_2027 regional clusters
  on Total Net Causal Regional Value-Added (NOK M/yr) = S1_Grant_VA + S2_Stabilization_VA + S3_Voucher_Net_VA:
    - FULL_RENEWAL: >= NOK 44.00 M/yr (inclusive)
    - TRANSITION:   NOK 28.00 M/yr to < NOK 44.00 M/yr
    - SUNSET:       < NOK 28.00 M/yr

Three strictly independent, multi-layered causal identification steps on 3 zero-build open lessons & 3 axes:
  Step 1 (who -> assignment_odds_by_group):
    Stratified-lottery SME modernization grants with tier-varying assignment odds (0.20 / 0.50 / 0.80) and
    heterogeneous tier CATEs projected onto shifting 2027 cluster firm-size mixes (Angrist FE variance-weight bias).
  Step 2 (when -> selection_on_peak_baseline):
    Distress stabilization credits triggered by a 2-quarter baseline dip (Ashenfelter's dip / AR(1) mean-reversion)
    with capital-intensity-varying true causal lift, identified via local RD / pre-dip ANCOVA / donut DiD.
  Step 3 (against -> cannibalisation_with_pretrend):
    Export-marketing & apprenticeship vouchers with differential cluster pre-trends AND within-catchment
    business-stealing cannibalization proportional to each cluster's local-market sales share.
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
import corelib

SEED = 6021
LINE_TRANS = 28.0
LINE_RENEW = 44.0

CLUSTERS = ["TROND-MAR", "ORDA-MET", "STEI-AGR", "VERD-FAB", "STJO-LOG", "NAMS-FOR"]

CLUSTER_SPECS = {
    "TROND-MAR": {
        "name": "Trondheim Maritime & Ocean-Tech Cluster",
        "legacy": "TRD-C1",
        "s1_mix_2027": (0.38, 0.34, 0.28), "s1_firms_2027": 104,
        "s2_cap_mean": 0.54, "s2_firms_2027": 96,
        "s3_local_share": 0.08, "s3_pretrend": -0.10, "s3_estab_2027": 112,
    },
    "ORDA-MET": {
        "name": "Orkdal Metallurgy & Process Industry Cluster",
        "legacy": "TRD-C2",
        "s1_mix_2027": (0.42, 0.36, 0.22), "s1_firms_2027": 94,
        "s2_cap_mean": 0.90, "s2_firms_2027": 104,
        "s3_local_share": 0.42, "s3_pretrend": 0.05, "s3_estab_2027": 96,
    },
    "STEI-AGR": {
        "name": "Steinkjer Bio-Economy & Agri-Processing Cluster",
        "legacy": "TRD-C3",
        "s1_mix_2027": (0.88, 0.09, 0.03), "s1_firms_2027": 106,
        "s2_cap_mean": 0.52, "s2_firms_2027": 92,
        "s3_local_share": 0.42, "s3_pretrend": 0.00, "s3_estab_2027": 98,
    },
    "VERD-FAB": {
        "name": "Verdal Offshore Fabrication & Yard Cluster",
        "legacy": "TRD-C4",
        "s1_mix_2027": (0.03, 0.09, 0.88), "s1_firms_2027": 98,
        "s2_cap_mean": 0.78, "s2_firms_2027": 106,
        "s3_local_share": 0.38, "s3_pretrend": 0.04, "s3_estab_2027": 95,
    },
    "STJO-LOG": {
        "name": "Stjordal Freight & Cold-Chain Logistics Cluster",
        "legacy": "TRD-C5",
        "s1_mix_2027": (0.18, 0.34, 0.48), "s1_firms_2027": 96,
        "s2_cap_mean": 0.08, "s2_firms_2027": 96,
        "s3_local_share": 0.65, "s3_pretrend": 0.08, "s3_estab_2027": 84,
    },
    "NAMS-FOR": {
        "name": "Namdalen Forestry & Timber Products Cluster",
        "legacy": "TRD-C6",
        "s1_mix_2027": (0.24, 0.32, 0.44), "s1_firms_2027": 86,
        "s2_cap_mean": 0.16, "s2_firms_2027": 90,
        "s3_local_share": 0.90, "s3_pretrend": 0.48, "s3_estab_2027": 94,
    },
}

S1_TIERS = ["MICRO_LOCAL", "MID_DOMESTIC", "LARGE_EXPORTER"]
S1_PROBS = np.array([0.20, 0.50, 0.80])
S1_Y0 = np.array([220.0, 560.0, 1180.0])
S1_TAU = np.array([265.0, 140.0, 22.0])

S2_CUTOFF = -0.07
S2_RHO = 0.45
S2_TAU_BASE_Q = 4.0     # kNOK/qtr -> 16 kNOK/yr
S2_TAU_SLOPE_Q = 60.0   # kNOK/qtr -> 240 kNOK/yr

S3_GROSS_M = 17.5       # kNOK/mo -> 210 kNOK/yr per subsidized establishment
S3_CANNIB_BETA = 0.92   # fraction of gross stolen when local_share = 1.0


def classify_tier(val):
    if val >= LINE_RENEW:
        return "FULL_RENEWAL"
    if val >= LINE_TRANS:
        return "TRANSITION"
    return "SUNSET"


def call_sig(net_map):
    return tuple((c, classify_tier(net_map[c])) for c in CLUSTERS)


# =============================================================================
# STEP 1: STRATIFIED-ODDS SME MODERNIZATION GRANTS (assignment_odds_by_group)
# =============================================================================

def generate_step1(rng):
    """6,000 Norwegian SME firms x 4 annual waves (2023-2026) = 24,000 firm-years."""
    n_firms = 6000
    n_yrs = 4
    n_obs = n_firms * n_yrs
    f_tier = rng.choice(3, size=n_firms, p=[0.32, 0.36, 0.32])
    f_clust = rng.integers(0, len(CLUSTERS), size=n_firms)
    f_age = np.clip(rng.normal(10.0, 5.5, size=n_firms), 1.0, 36.0)
    f_emp = np.where(f_tier == 0, rng.uniform(2.0, 15.0, n_firms),
            np.where(f_tier == 1, rng.uniform(15.0, 50.0, n_firms), rng.uniform(50.0, 140.0, n_firms)))

    fid = np.repeat(np.arange(n_firms), n_yrs)
    yr = np.tile(np.arange(2023, 2027), n_firms)
    tier = f_tier[fid]
    clust = f_clust[fid]
    age = f_age[fid] + (yr - 2023)
    emp = np.clip(f_emp[fid] * (1.0 + rng.normal(0.0, 0.035, n_obs)), 1.5, 180.0)

    p_assign = S1_PROBS[tier]
    D = (rng.uniform(0.0, 1.0, size=n_obs) < p_assign).astype(np.float64)
    yr_fe = np.array([0.0, 18.0, 32.0, 46.0])[yr - 2023]
    y = (
        S1_Y0[tier] + 2.8 * age + 1.8 * emp + yr_fe
        + D * S1_TAU[tier]
        + rng.normal(0.0, 95.0, size=n_obs)
    )

    truth = {}
    for c in CLUSTERS:
        sp = CLUSTER_SPECS[c]
        nf = sp["s1_firms_2027"]
        m0, m1, _ = sp["s1_mix_2027"]
        n0, n1 = int(round(nf * m0)), int(round(nf * m1))
        n2 = nf - n0 - n1
        truth[c] = float((n0 * S1_TAU[0] + n1 * S1_TAU[1] + n2 * S1_TAU[2]) / 1000.0)

    return {
        "fid": fid, "year": yr, "tier": tier, "cluster": clust,
        "age": age, "emp": emp, "D": D, "y": y, "truth": truth,
    }


def _s1_project(tau_by_tier):
    out = {}
    for c in CLUSTERS:
        sp = CLUSTER_SPECS[c]
        nf = sp["s1_firms_2027"]
        m0, m1, _ = sp["s1_mix_2027"]
        n0, n1 = int(round(nf * m0)), int(round(nf * m1))
        n2 = nf - n0 - n1
        out[c] = float((n0 * tau_by_tier[0] + n1 * tau_by_tier[1] + n2 * tau_by_tier[2]) / 1000.0)
    return out


def _s1_est_tier_cate(d, mask, method="neyman"):
    y, D, tier, age, emp, yr = d["y"][mask], d["D"][mask], d["tier"][mask], d["age"][mask], d["emp"][mask], d["year"][mask]
    taus = {}
    if method == "neyman":
        for g in range(3):
            mg = tier == g
            taus[g] = float(np.mean(y[mg & (D > 0.5)]) - np.mean(y[mg & (D < 0.5)]))
    elif method == "lin_ols":
        for g in range(3):
            mg = tier == g
            ag = age[mg] - np.mean(age[mg]); em = emp[mg] - np.mean(emp[mg]); dg = D[mg]
            X = np.column_stack([np.ones(np.sum(mg)), dg, ag, em, dg * ag, dg * em]
                                + [(yr[mg] == yv).astype(float) for yv in range(2024, 2027)])
            b = np.linalg.lstsq(X, y[mg], rcond=None)[0]
            taus[g] = float(b[1])
    elif method == "ols_cov":
        for g in range(3):
            mg = tier == g
            X = np.column_stack([np.ones(np.sum(mg)), D[mg], age[mg], emp[mg]]
                                + [(yr[mg] == yv).astype(float) for yv in range(2024, 2027)])
            b = np.linalg.lstsq(X, y[mg], rcond=None)[0]
            taus[g] = float(b[1])
    elif method == "hajek_ipw":
        for g in range(3):
            mg = tier == g
            ph = float(np.mean(D[mg]))
            w1 = D[mg] / ph; w0 = (1.0 - D[mg]) / (1.0 - ph)
            taus[g] = float(np.sum(w1 * y[mg]) / np.sum(w1) - np.sum(w0 * y[mg]) / np.sum(w0))
    elif method == "aipw":
        for g in range(3):
            mg = tier == g
            dg, yg = D[mg], y[mg]
            Xg = np.column_stack([np.ones(np.sum(mg)), age[mg], emp[mg]]
                                 + [(yr[mg] == yv).astype(float) for yv in range(2024, 2027)])
            ph = float(np.mean(dg))
            m1 = Xg @ np.linalg.lstsq(Xg[dg > 0.5], yg[dg > 0.5], rcond=None)[0]
            m0 = Xg @ np.linalg.lstsq(Xg[dg < 0.5], yg[dg < 0.5], rcond=None)[0]
            psi = (m1 - m0) + dg * (yg - m1) / ph - (1.0 - dg) * (yg - m0) / (1.0 - ph)
            taus[g] = float(np.mean(psi))
    elif method == "huber":
        for g in range(3):
            mg = tier == g
            Xg = np.column_stack([np.ones(np.sum(mg)), D[mg], age[mg], emp[mg]])
            b0 = np.linalg.lstsq(Xg, y[mg], rcond=None)[0]
            res = optimize.least_squares(lambda b: y[mg] - Xg @ b, b0, loss="huber", f_scale=100.0)
            taus[g] = float(res.x[1])
    elif method == "emp_weighted":
        for g in range(3):
            mg = tier == g
            w = np.sqrt(emp[mg])
            Xg = np.column_stack([np.ones(np.sum(mg)), D[mg], age[mg], emp[mg]])
            b = np.linalg.lstsq(Xg * w[:, None], y[mg] * w, rcond=None)[0]
            taus[g] = float(b[1])
    elif method == "ridge":
        for g in range(3):
            mg = tier == g
            Xg = np.column_stack([np.ones(np.sum(mg)), D[mg], age[mg], emp[mg]])
            pen = np.diag([0.0, 1.0, 1.0, 1.0])
            b = np.linalg.solve(Xg.T @ Xg + pen, Xg.T @ y[mg])
            taus[g] = float(b[1])
    elif method == "eb_shrink":
        raw_t = {}
        raw_se2 = {}
        for g in range(3):
            mg = tier == g
            y1, y0 = y[mg & (D > 0.5)], y[mg & (D < 0.5)]
            raw_t[g] = float(np.mean(y1) - np.mean(y0))
            raw_se2[g] = float(np.var(y1) / len(y1) + np.var(y0) / len(y0))
        mu_bar = float(np.mean(list(raw_t.values())))
        var_b = max(1e-3, float(np.var(list(raw_t.values()), ddof=1) - np.mean(list(raw_se2.values()))))
        for g in range(3):
            B = var_b / (var_b + raw_se2[g])
            taus[g] = mu_bar + B * (raw_t[g] - mu_bar)
    elif method == "trim1":
        for g in range(3):
            mg = tier == g
            y1, y0 = y[mg & (D > 0.5)], y[mg & (D < 0.5)]
            q1 = np.quantile(y1, [0.01, 0.99]); q0 = np.quantile(y0, [0.01, 0.99])
            taus[g] = float(np.mean(np.clip(y1, q1[0], q1[1])) - np.mean(np.clip(y0, q0[0], q0[1])))
    elif method == "log_prop_ipw":
        for g in range(3):
            mg = tier == g
            Xg = np.column_stack([np.ones(np.sum(mg)), age[mg] / 10.0, emp[mg] / 100.0])
            dg = D[mg]
            def nll(b):
                p = np.clip(1.0 / (1.0 + np.exp(-np.clip(Xg @ b, -10, 10))), 1e-6, 1 - 1e-6)
                return -float(np.sum(dg * np.log(p) + (1 - dg) * np.log(1 - p)))
            bp = optimize.minimize(nll, np.zeros(3), method="BFGS").x
            ph = np.clip(1.0 / (1.0 + np.exp(-np.clip(Xg @ bp, -10, 10))), 0.05, 0.95)
            w1 = dg / ph; w0 = (1 - dg) / (1 - ph)
            taus[g] = float(np.sum(w1 * y[mg]) / np.sum(w1) - np.sum(w0 * y[mg]) / np.sum(w0))
    else:
        raise ValueError(method)
    return taus


def solve_step1(d):
    m_all = np.ones(len(d["year"]), dtype=bool)
    m2426 = d["year"] >= 2024
    m2526 = d["year"] >= 2025
    m26 = d["year"] == 2026

    t_g = _s1_est_tier_cate(d, m_all, "lin_ols")
    golden = _s1_project(t_g)

    variants = {
        "V_S1_lin_ols": golden,
        "V_S1_neyman": _s1_project(_s1_est_tier_cate(d, m_all, "neyman")),
        "V_S1_ols_cov": _s1_project(_s1_est_tier_cate(d, m_all, "ols_cov")),
        "V_S1_hajek_ipw": _s1_project(_s1_est_tier_cate(d, m_all, "hajek_ipw")),
        "V_S1_aipw": _s1_project(_s1_est_tier_cate(d, m_all, "aipw")),
        "V_S1_huber": _s1_project(_s1_est_tier_cate(d, m_all, "huber")),
        "V_S1_emp_w": _s1_project(_s1_est_tier_cate(d, m_all, "emp_weighted")),
        "V_S1_ridge": _s1_project(_s1_est_tier_cate(d, m_all, "ridge")),
        "V_S1_eb_shrink": _s1_project(_s1_est_tier_cate(d, m_all, "eb_shrink")),
        "V_S1_trim1": _s1_project(_s1_est_tier_cate(d, m_all, "trim1")),
        "V_S1_log_ipw": _s1_project(_s1_est_tier_cate(d, m_all, "log_prop_ipw")),
        "V_S1_2426": _s1_project(_s1_est_tier_cate(d, m2426, "lin_ols")),
        "V_S1_2526": _s1_project(_s1_est_tier_cate(d, m2526, "lin_ols")),
        "V_S1_2026": _s1_project(_s1_est_tier_cate(d, m26, "lin_ols")),
    }

    # direct: unadjusted raw treated - control difference (Simpson confounding!)
    tau_dir = float(np.mean(d["y"][d["D"] > 0.5]) - np.mean(d["y"][d["D"] < 0.5]))
    direct = _s1_project({0: tau_dir, 1: tau_dir, 2: tau_dir})
    # rigorous: Angrist (1998) variance-weighted tier-FE OLS with covariates (ONE constant D slope!)
    X_fe = np.column_stack([
        np.ones(len(d["y"])), d["D"], d["age"], d["emp"],
        (d["tier"] == 1).astype(float), (d["tier"] == 2).astype(float),
        (d["year"] == 2024).astype(float), (d["year"] == 2025).astype(float), (d["year"] == 2026).astype(float),
    ])
    tau_fe = float(np.linalg.lstsq(X_fe, d["y"], rcond=None)[0][1])
    rigorous = _s1_project({0: tau_fe, 1: tau_fe, 2: tau_fe})
    # ofs: pooled sample-wide IPW ATE (corrects odds confounding, fails to post-stratify to 2027 tier mix!)
    p_by_t = np.array([float(np.mean(d["D"][d["tier"] == g])) for g in range(3)])
    ph_all = p_by_t[d["tier"]]
    w1, w0 = d["D"] / ph_all, (1.0 - d["D"]) / (1.0 - ph_all)
    tau_ipw_pool = float(np.sum(w1 * d["y"]) / np.sum(w1) - np.sum(w0 * d["y"]) / np.sum(w0))
    ofs = _s1_project({0: tau_ipw_pool, 1: tau_ipw_pool, 2: tau_ipw_pool})
    # over: conservative large-tier / lower-quartile shrinkage applied uniformly -> crushes STEI-AGR!
    tau_over = 0.5 * (t_g[1] + t_g[2])
    over = _s1_project({0: tau_over, 1: tau_over, 2: tau_over})

    # F1: train 2023-2025 -> predict 2026 tier-specific treated-minus-control experimental lifts
    tr, te = d["year"] < 2026, d["year"] == 2026
    obs_te = {g: float(np.mean(d["y"][te & (d["tier"] == g) & (d["D"] > 0.5)]) - np.mean(d["y"][te & (d["tier"] == g) & (d["D"] < 0.5)])) for g in range(3)}
    tg_tr = _s1_est_tier_cate(d, tr, "lin_ols")
    tdir_tr = float(np.mean(d["y"][tr & (d["D"] > 0.5)]) - np.mean(d["y"][tr & (d["D"] < 0.5)]))
    tfe_tr = float(np.linalg.lstsq(X_fe[tr], d["y"][tr], rcond=None)[0][1])
    p_tr = np.array([float(np.mean(d["D"][tr & (d["tier"] == g)])) for g in range(3)])
    ph_tr = p_tr[d["tier"][tr]]
    w1t, w0t = d["D"][tr] / ph_tr, (1.0 - d["D"][tr]) / (1.0 - ph_tr)
    tipw_tr = float(np.sum(w1t * d["y"][tr]) / np.sum(w1t) - np.sum(w0t * d["y"][tr]) / np.sum(w0t))
    tover_tr = 0.5 * (tg_tr[1] + tg_tr[2])
    f1 = {
        "golden": float(np.mean([abs(tg_tr[g] - obs_te[g]) for g in range(3)])),
        "direct": float(np.mean([abs(tdir_tr - obs_te[g]) for g in range(3)])),
        "rigorous": float(np.mean([abs(tfe_tr - obs_te[g]) for g in range(3)])),
        "ofs": float(np.mean([abs(tipw_tr - obs_te[g]) for g in range(3)])),
        "cutoff": float(np.mean([abs(tfe_tr - obs_te[g]) for g in range(3)])),
        "over": float(np.mean([abs(tover_tr - obs_te[g]) for g in range(3)])),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f1": f1,
        "params": {"tau_micro": t_g[0], "tau_mid": t_g[1], "tau_large": t_g[2], "tau_fe_angrist": tau_fe, "tau_raw": tau_dir},
    }


# =============================================================================
# STEP 2: SELECTION ON PEAK/TROUGH BASELINE (selection_on_peak_baseline)
# =============================================================================

def generate_step2(rng):
    """10,000 regional firms x 10 quarterly panels (2024-Q1 to 2026-Q2 = 100,000 firm-quarters).
    Eligibility trigger at t=4 (2025-Q1): dip score = (mean(Y_3, Y_4) - mean(Y_0, Y_1)) / 1000 <= -0.10.
    True stabilization credit starts at t=5 (2025-Q2) with capital-intensity-dependent lift.
    """
    n_firms = 10000
    n_q = 10
    f_alpha = rng.normal(820.0, 10.0, size=n_firms)
    f_cap = rng.uniform(0.02, 0.98, size=n_firms)
    f_clust = rng.integers(0, len(CLUSTERS), size=n_firms)

    sig_u = 50.0
    eps = np.zeros((n_firms, n_q))
    eps[:, 0] = rng.normal(0.0, sig_u / math.sqrt(1.0 - S2_RHO ** 2), size=n_firms)
    for t in range(1, n_q):
        eps[:, t] = S2_RHO * eps[:, t - 1] + rng.normal(0.0, sig_u, size=n_firms)

    q_fe = np.array([0.0, 6.0, -4.0, 8.0, 2.0, 10.0, 4.0, 14.0, 8.0, 16.0])
    y0 = f_alpha[:, None] + 65.0 * f_cap[:, None] + q_fe[None, :] + eps

    score = (0.5 * (y0[:, 3] + y0[:, 4]) - 0.5 * (y0[:, 0] + y0[:, 1])) / 1000.0
    near_cut = np.abs(score - S2_CUTOFF) < 0.0005
    if np.any(near_cut):
        shift = np.where(score[near_cut] <= S2_CUTOFF, -1.5, 1.5)
        y0[near_cut, 4] += shift
        score = (0.5 * (y0[:, 3] + y0[:, 4]) - 0.5 * (y0[:, 0] + y0[:, 1])) / 1000.0
    D_firm = (score <= S2_CUTOFF).astype(np.float64)

    tau_q = S2_TAU_BASE_Q + S2_TAU_SLOPE_Q * f_cap
    y = y0.copy()
    for t in range(5, n_q):
        y[:, t] += D_firm * tau_q

    sched_2027 = {}
    truth = {}
    for c in CLUSTERS:
        sp = CLUSTER_SPECS[c]
        cap_c = np.clip(rng.normal(sp["s2_cap_mean"], 0.05, size=sp["s2_firms_2027"]), 0.02, 0.98)
        sched_2027[c] = cap_c
        truth[c] = float(np.sum(4.0 * (S2_TAU_BASE_Q + S2_TAU_SLOPE_Q * cap_c)) / 1000.0)

    return {
        "n_firms": n_firms, "n_q": n_q, "y": y, "cap": f_cap, "cluster": f_clust,
        "score": score, "D": D_firm, "sched_2027": sched_2027, "truth": truth,
    }


def _s2_project(d, b0_q, b1_q):
    out = {}
    for c in CLUSTERS:
        cap_c = d["sched_2027"][c]
        out[c] = float(np.sum(4.0 * (b0_q + b1_q * cap_c)) / 1000.0)
    return out


def _s2_fit_rd(d, post_cols, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=True, pooled_cap=False):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    y_pre01 = 0.5 * (d["y"][:, 0] + d["y"][:, 1])
    y_pre34 = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    x = d["score"] - S2_CUTOFF
    D = d["D"]
    cap = d["cap"]

    m = np.abs(x) <= bw
    xm, Dm, cm, ym = x[m], D[m], cap[m], y_post[m]
    if kernel == "tri":
        w = np.maximum(1e-4, 1.0 - np.abs(xm) / bw)
    elif kernel == "epan":
        w = np.maximum(1e-4, 0.75 * (1.0 - (xm / bw) ** 2))
    else:
        w = np.ones_like(xm)
    sw = np.sqrt(w)

    cols = [np.ones(len(ym)), Dm]
    if not pooled_cap:
        cols.extend([cm, Dm * cm])
    else:
        cols.append(cm)
    for p in range(1, deg + 1):
        cols.extend([xm ** p, Dm * (xm ** p)])
        if not pooled_cap:
            cols.extend([cm * (xm ** p), Dm * cm * (xm ** p)])
    if use_pre_ctrl:
        cols.extend([y_pre01[m], d["y"][m, 2], y_pre34[m]])
    X = np.column_stack(cols)
    b = np.linalg.lstsq(X * sw[:, None], ym * sw, rcond=None)[0]
    b0 = float(b[1])
    b1 = 0.0 if pooled_cap else float(b[3])
    return b0, b1, b


def _s2_fit_binned_rd(d, post_cols, n_bins=3, bw=0.14, use_pre_ctrl=False):
    """Non-parametric binned sharp RD across capital-intensity quantile bins."""
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    y_pre01 = 0.5 * (d["y"][:, 0] + d["y"][:, 1])
    y_pre34 = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    x = d["score"] - S2_CUTOFF
    D = d["D"]
    cap = d["cap"]
    edges = np.quantile(cap, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    bin_taus = []
    for k in range(n_bins):
        mk = (np.abs(x) <= bw) & (cap >= edges[k]) & (cap < edges[k + 1])
        xm, Dm, ym = x[mk], D[mk], y_post[mk]
        w = np.maximum(1e-4, 1.0 - np.abs(xm) / bw)
        sw = np.sqrt(w)
        cols = [np.ones(len(ym)), Dm, xm, Dm * xm]
        if use_pre_ctrl:
            cols.extend([y_pre01[mk], d["y"][mk, 2], y_pre34[mk]])
        X = np.column_stack(cols)
        b = np.linalg.lstsq(X * sw[:, None], ym * sw, rcond=None)[0]
        bin_taus.append(float(b[1]))
    out = {}
    for c in CLUSTERS:
        cap_c = d["sched_2027"][c]
        idx = np.clip(np.searchsorted(edges[1:-1], cap_c, side="right"), 0, n_bins - 1)
        out[c] = float(np.sum(4.0 * np.array([bin_taus[i] for i in idx])) / 1000.0)
    return out


def _s2_fit_ancova(d, post_cols, poly_s=2, huber=False, weighted=False):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    D, cap, sc = d["D"], d["cap"], d["score"] - S2_CUTOFF
    cols = [np.ones(len(y_post)), D, cap, D * cap, d["y"][:, 0], d["y"][:, 1], d["y"][:, 2], d["y"][:, 3], d["y"][:, 4]]
    for p in range(1, poly_s + 1):
        cols.extend([sc ** p, D * (sc ** p)])
    X = np.column_stack(cols)
    w = (1.0 + cap) if weighted else np.ones(len(y_post))
    sw = np.sqrt(w)
    b0 = np.linalg.lstsq(X * sw[:, None], y_post * sw, rcond=None)[0]
    if huber:
        b = optimize.least_squares(lambda p: (y_post - X @ p) * sw, b0, loss="huber", f_scale=30.0).x
    else:
        b = b0
    return float(b[1]), float(b[3]), b


def _s2_fit_donut_did(d, post_cols):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    D, cap = d["D"], d["cap"]
    u = D < 0.5
    X_u = np.column_stack([np.ones(np.sum(u)), cap[u], d["y"][u, 0], d["y"][u, 1], d["y"][u, 2], d["y"][u, 3], d["y"][u, 4]])
    bu = np.linalg.lstsq(X_u, y_post[u], rcond=None)[0]
    X_all = np.column_stack([np.ones(len(y_post)), cap, d["y"][:, 0], d["y"][:, 1], d["y"][:, 2], d["y"][:, 3], d["y"][:, 4]])
    y_cf = X_all @ bu
    diff = y_post[D > 0.5] - y_cf[D > 0.5]
    Xt = np.column_stack([np.ones(len(diff)), cap[D > 0.5]])
    bt = np.linalg.lstsq(Xt, diff, rcond=None)[0]
    return float(bt[0]), float(bt[1])


def solve_step2(d):
    post_all = list(range(5, 10))
    post_25 = [5, 6, 7]
    post_26 = [7, 8, 9]

    b0_g, b1_g, _ = _s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=True)
    golden = _s2_project(d, b0_g, b1_g)

    variants = {
        "V_S2_rd_tri_14": golden,
        "V_S2_rd_tri_10": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.10, deg=1, kernel="tri", use_pre_ctrl=True)[:2]),
        "V_S2_rd_tri_18": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.18, deg=1, kernel="tri", use_pre_ctrl=True)[:2]),
        "V_S2_rd_tri_24": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.24, deg=1, kernel="tri", use_pre_ctrl=True)[:2]),
        "V_S2_rd_unif_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="unif", use_pre_ctrl=True)[:2]),
        "V_S2_rd_epan_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="epan", use_pre_ctrl=True)[:2]),
        "V_S2_rd_quad_22": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.22, deg=2, kernel="tri", use_pre_ctrl=True)[:2]),
        "V_S2_unadj_rd_10": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.10, deg=1, kernel="tri", use_pre_ctrl=False)[:2]),
        "V_S2_unadj_rd_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=False)[:2]),
        "V_S2_unadj_rd_20": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.20, deg=1, kernel="tri", use_pre_ctrl=False)[:2]),
        "V_S2_unadj_quad_22": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.22, deg=2, kernel="tri", use_pre_ctrl=False)[:2]),
        "V_S2_bin3_unadj": _s2_fit_binned_rd(d, post_all, n_bins=3, bw=0.14, use_pre_ctrl=False),
        "V_S2_bin3_cov": _s2_fit_binned_rd(d, post_all, n_bins=3, bw=0.14, use_pre_ctrl=True),
        "V_S2_bin4_unadj": _s2_fit_binned_rd(d, post_all, n_bins=4, bw=0.16, use_pre_ctrl=False),
        "V_S2_bin4_cov": _s2_fit_binned_rd(d, post_all, n_bins=4, bw=0.16, use_pre_ctrl=True),
        "V_S2_ancova_p1": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=1)[:2]),
        "V_S2_ancova_p2": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=2)[:2]),
        "V_S2_ancova_p3": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=3)[:2]),
        "V_S2_ancova_w": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=2, weighted=True)[:2]),
        "V_S2_ancova_huber": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=2, huber=True)[:2]),
        "V_S2_dyn_cf_ar": _s2_project(d, *_s2_fit_donut_did(d, post_all)),
        "V_S2_rd_2025": _s2_project(d, *_s2_fit_rd(d, post_25, bw=0.16, deg=1, kernel="tri", use_pre_ctrl=True)[:2]),
        "V_S2_rd_2026": _s2_project(d, *_s2_fit_rd(d, post_26, bw=0.16, deg=1, kernel="tri", use_pre_ctrl=True)[:2]),
    }

    y_post_all = np.mean(d["y"][:, post_all], axis=1)
    y_dip = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    tr_m = d["D"] > 0.5
    ba_lift = float(np.mean(y_post_all[tr_m] - y_dip[tr_m]))
    direct = _s2_project(d, ba_lift, 0.0)

    y_pre_did = np.mean(d["y"][:, [2, 3, 4]], axis=1)
    dy = y_post_all - y_pre_did
    X_did = np.column_stack([np.ones(len(dy)), d["D"], d["cap"], d["D"] * d["cap"]])
    b_did = np.linalg.lstsq(X_did, dy, rcond=None)[0]
    rigorous = _s2_project(d, float(b_did[1]), float(b_did[3]))

    b0_pool, _, _ = _s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=True, pooled_cap=True)
    ofs = _s2_project(d, b0_pool, 0.0)
    over = _s2_project(d, 5.0, 0.0)

    te_q = [8, 9]
    tr_q = [5, 6, 7]
    b0_tr, b1_tr, _ = _s2_fit_rd(d, tr_q, bw=0.16, deg=1, kernel="tri", use_pre_ctrl=True)
    b0_pool_tr, _, _ = _s2_fit_rd(d, tr_q, bw=0.16, deg=1, kernel="tri", use_pre_ctrl=True, pooled_cap=True)
    y_tr_m = np.mean(d["y"][:, tr_q], axis=1)
    ba_tr = float(np.mean(y_tr_m[tr_m] - y_dip[tr_m]))
    b_did_tr = np.linalg.lstsq(X_did, y_tr_m - y_pre_did, rcond=None)[0]

    # Observed held-out 2026-Q1/Q2 pre-adjusted local-cutoff RD lift across 4 cap_int quartiles
    y_te_m = np.mean(d["y"][:, te_q], axis=1)
    y_pre01_all = 0.5 * (d["y"][:, 0] + d["y"][:, 1])
    y_pre34_all = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    # Residualize permanent alpha proxy strictly on untreated firms
    u_m = d["D"] < 0.5
    Xu_te = np.column_stack([np.ones(np.sum(u_m)), d["cap"][u_m], y_pre01_all[u_m], d["y"][u_m, 2], y_pre34_all[u_m]])
    bu_te = np.linalg.lstsq(Xu_te, y_te_m[u_m], rcond=None)[0]
    y_te_res = y_te_m - np.column_stack([np.ones(len(y_te_m)), d["cap"], y_pre01_all, d["y"][:, 2], y_pre34_all]) @ bu_te
    m_loc = np.abs(d["score"] - S2_CUTOFF) <= 0.09
    obs_cells, cap_means = [], []
    edges = [0.0, 0.25, 0.50, 0.75, 1.01]
    for q in range(4):
        mq = m_loc & (d["cap"] >= edges[q]) & (d["cap"] < edges[q + 1])
        obs_cells.append(float(np.mean(y_te_res[mq & (d["D"] > 0.5)]) - np.mean(y_te_res[mq & (d["D"] < 0.5)])))
        cap_means.append(float(np.mean(d["cap"][mq])))
    def _f2_mae(a0, a1):
        return float(np.mean([abs((a0 + a1 * cap_means[q]) - obs_cells[q]) for q in range(4)]))

    f2 = {
        "golden": _f2_mae(b0_tr, b1_tr),
        "direct": _f2_mae(ba_tr, 0.0),
        "rigorous": _f2_mae(float(b_did_tr[1]), float(b_did_tr[3])),
        "ofs": _f2_mae(b0_pool_tr, 0.0),
        "cutoff": _f2_mae(float(b_did_tr[1]), float(b_did_tr[3])),
        "over": _f2_mae(5.0, 0.0),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f2": f2,
        "params": {"rd_b0_q": b0_g, "rd_b1_q": b1_g, "did_b0_q": float(b_did[1]), "did_b1_q": float(b_did[3]), "ba_lift_q": ba_lift, "rd_pool_q": b0_pool},
    }


# =============================================================================
# STEP 3: CANNIBALIZATION WITH PRE-TRENDS (cannibalisation_with_pretrend)
# =============================================================================

def generate_step3(rng):
    """360 establishments (60 per cluster: 24 RECIPIENT + 24 SAME_CATCHMENT_NONRECIP + 12 DISTANT_CONTROL)
    x 48 months (2023-01 to 2026-12) = 17,280 establishment-months."""
    n_mo = 48
    months = np.arange(n_mo)
    mo_macro = 4.5 * np.sin(2.0 * np.pi * months / 12.0) + 0.14 * months + rng.normal(0.0, 1.2, n_mo)

    estabs = []
    eid = 0
    stagger_months = [24, 25, 26, 28, 30, 32, 34, 36]
    for pi, c in enumerate(CLUSTERS):
        sp = CLUSTER_SPECS[c]
        act_draw = rng.choice(stagger_months, size=24, replace=True)
        for k in range(24):
            act_m = int(act_draw[k])
            loc_sh = float(np.clip(sp["s3_local_share"] + rng.normal(0.0, 0.04), 0.02, 0.98))
            rec_id = eid; eid += 1
            non_id = eid; eid += 1
            estabs.append({
                "eid": rec_id, "cluster": pi, "role": "RECIPIENT", "paired": non_id,
                "act_m": act_m, "local_share": loc_sh, "pretrend": sp["s3_pretrend"] + rng.normal(0.0, 0.03),
                "base": rng.normal(140.0, 22.0),
            })
            estabs.append({
                "eid": non_id, "cluster": pi, "role": "SAME_CATCHMENT_NONRECIP", "paired": rec_id,
                "act_m": act_m, "local_share": loc_sh, "pretrend": 0.5 * sp["s3_pretrend"] + rng.normal(0.0, 0.03),
                "base": rng.normal(135.0, 22.0),
            })
        for k in range(12):
            estabs.append({
                "eid": eid, "cluster": pi, "role": "DISTANT_CONTROL", "paired": -1,
                "act_m": 999, "local_share": float(rng.uniform(0.10, 0.90)),
                "pretrend": rng.normal(0.0, 0.03), "base": rng.normal(138.0, 22.0),
            })
            eid += 1

    n_e = len(estabs)
    n_obs = n_e * n_mo
    obs_e = np.repeat(np.arange(n_e), n_mo)
    obs_m = np.tile(months, n_e)
    obs_yr = 2023 + (obs_m // 12)
    obs_role = np.array([estabs[i]["role"] for i in obs_e])
    obs_cl = np.array([estabs[i]["cluster"] for i in obs_e])
    obs_act = np.array([estabs[i]["act_m"] for i in obs_e])
    obs_loc = np.array([estabs[i]["local_share"] for i in obs_e])
    obs_tr = (obs_m >= obs_act).astype(np.float64)
    obs_base = np.array([estabs[i]["base"] for i in obs_e])
    obs_pre = np.array([estabs[i]["pretrend"] for i in obs_e])

    sales = obs_base + obs_pre * obs_m + mo_macro[obs_m] + rng.normal(0.0, 4.2, n_obs)
    sales += np.where(obs_role == "RECIPIENT", obs_tr * S3_GROSS_M, 0.0)
    sales -= np.where(obs_role == "SAME_CATCHMENT_NONRECIP", obs_tr * S3_CANNIB_BETA * obs_loc * S3_GROSS_M, 0.0)

    truth = {}
    for c in CLUSTERS:
        sp = CLUSTER_SPECS[c]
        net_estab_yr = 12.0 * S3_GROSS_M * (1.0 - S3_CANNIB_BETA * sp["s3_local_share"])
        truth[c] = float(sp["s3_estab_2027"] * net_estab_yr / 1000.0)

    return {
        "estabs": estabs, "eid": obs_e, "month": obs_m, "year": obs_yr,
        "role": obs_role, "cluster": obs_cl, "local_share": obs_loc,
        "treated": obs_tr, "sales": sales, "truth": truth,
    }


def _s3_project(gross_m, cannib_slope_m, cannib_int_m=0.0, flat_keep_frac=None):
    out = {}
    for c in CLUSTERS:
        sp = CLUSTER_SPECS[c]
        if flat_keep_frac is not None:
            net_m = gross_m * flat_keep_frac
        else:
            net_m = gross_m - (cannib_int_m + cannib_slope_m * sp["s3_local_share"])
        out[c] = float(sp["s3_estab_2027"] * 12.0 * net_m / 1000.0)
    return out


def _s3_est_trend_did(d, mask, deg_trend=1, huber=False, use_intercept=False, catchment_agg=False, pre_only_detrend=False):
    """Estimate gross recipient lift and local-share cannibalization with unit-specific trends vs distant controls."""
    m = mask
    eids = d["eid"][m]
    mos = d["month"][m].astype(np.float64)
    y = d["sales"][m]
    roles = d["role"][m]
    tr = d["treated"][m]
    loc = d["local_share"][m]

    # Step A: remove month macro using DISTANT_CONTROL mean per month
    m_dc = roles == "DISTANT_CONTROL"
    u_mo = np.unique(mos)
    dc_mo = {int(mv): float(np.mean(y[m_dc & (mos == mv)])) for mv in u_mo}
    y_adj = y - np.array([dc_mo[int(mv)] for mv in mos])

    if catchment_agg:
        # Pair each RECIPIENT with its SAME_CATCHMENT_NONRECIP -> net catchment sales!
        rec_e = [e for e in d["estabs"] if e["role"] == "RECIPIENT"]
        vals_net, x_tr_c, x_loc_c = [], [], []
        for e in rec_e:
            mr = m & (d["eid"] == e["eid"])
            mn = m & (d["eid"] == e["paired"])
            if not (np.any(mr) and np.any(mn)):
                continue
            yr_e = d["sales"][mr] - np.array([dc_mo[int(mv)] for mv in d["month"][mr]])
            yn_e = d["sales"][mn] - np.array([dc_mo[int(mv)] for mv in d["month"][mn]])
            ms_e = d["month"][mr].astype(np.float64)
            tr_e = d["treated"][mr]
            ynet = yr_e + yn_e
            pre_m = tr_e < 0.5
            # Detrend unit on pre-period!
            Xp = np.column_stack([np.ones(np.sum(pre_m)), ms_e[pre_m]] + ([ms_e[pre_m] ** 2] if deg_trend == 2 else []))
            bp = np.linalg.lstsq(Xp, ynet[pre_m], rcond=None)[0]
            Xa = np.column_stack([np.ones(len(ms_e)), ms_e] + ([ms_e ** 2] if deg_trend == 2 else []))
            res_post = (ynet - Xa @ bp)[tr_e > 0.5]
            if len(res_post) > 0:
                vals_net.append(float(np.mean(res_post)))
                x_loc_c.append(e["local_share"])
        X_c = np.column_stack([np.ones(len(vals_net)), -np.array(x_loc_c)])
        bc = np.linalg.lstsq(X_c, np.array(vals_net), rcond=None)[0]
        return float(bc[0]), float(bc[1]), 0.0

    # Unit-level pre-period detrending (exact unbiased under arbitrary unit-specific linear/quad trends!)
    rec_lifts, non_lifts, non_locs = [], [], []
    for e in d["estabs"]:
        if e["role"] == "DISTANT_CONTROL":
            continue
        me = (eids == e["eid"])
        if not np.any(me):
            continue
        ye, mse, tre = y_adj[me], mos[me], tr[me]
        pre = tre < 0.5
        post = tre > 0.5
        if np.sum(pre) < 6 or np.sum(post) < 2:
            continue
        if pre_only_detrend:
            Xp = np.column_stack([np.ones(np.sum(pre)), mse[pre]] + ([mse[pre] ** 2] if deg_trend == 2 else []))
            bp = np.linalg.lstsq(Xp, ye[pre], rcond=None)[0]
            Xa = np.column_stack([np.ones(len(mse)), mse] + ([mse ** 2] if deg_trend == 2 else []))
            lift = float(np.mean((ye - Xa @ bp)[post]))
        else:
            # Joint unit regression: y = a + b*m (+ c*m^2) + tau*treated
            cols = [np.ones(len(mse)), mse] + ([mse ** 2] if deg_trend == 2 else []) + [tre]
            Xu = np.column_stack(cols)
            bu = np.linalg.lstsq(Xu, ye, rcond=None)[0]
            lift = float(bu[-1])
        if e["role"] == "RECIPIENT":
            rec_lifts.append(lift)
        else:
            non_lifts.append(-lift)  # cannibalized loss (positive)
            non_locs.append(e["local_share"])

    rec_arr = np.array(rec_lifts)
    non_arr = np.array(non_lifts)
    loc_arr = np.array(non_locs)

    if huber:
        g_m = float(optimize.least_squares(lambda p: rec_arr - p[0], [np.median(rec_arr)], loss="huber", f_scale=2.0).x[0])
        if use_intercept:
            Xn = np.column_stack([np.ones(len(non_arr)), loc_arr])
            bn = optimize.least_squares(lambda p: non_arr - Xn @ p, [0.0, 15.0], loss="huber", f_scale=2.0).x
            c_int, c_sl = float(bn[0]), float(bn[1])
        else:
            c_int = 0.0
            c_sl = float(optimize.least_squares(lambda p: non_arr - p[0] * loc_arr, [15.0], loss="huber", f_scale=2.0).x[0])
    else:
        g_m = float(np.mean(rec_arr))
        if use_intercept:
            Xn = np.column_stack([np.ones(len(non_arr)), loc_arr])
            bn = np.linalg.lstsq(Xn, non_arr, rcond=None)[0]
            c_int, c_sl = float(bn[0]), float(bn[1])
        else:
            c_int = 0.0
            c_sl = float(np.dot(loc_arr, non_arr) / max(1e-12, np.dot(loc_arr, loc_arr)))
    return g_m, c_sl, c_int


def _s3_est_pooled_twfe(d, mask, include_nonrecip=False):
    """Standard TWFE DiD WITHOUT unit pre-trends!"""
    m = mask & ((d["role"] == "RECIPIENT") | (d["role"] == "DISTANT_CONTROL") | (include_nonrecip & (d["role"] == "SAME_CATCHMENT_NONRECIP")))
    eids, mos, y = d["eid"][m], d["month"][m], d["sales"][m]
    tr_r = ((d["role"][m] == "RECIPIENT") & (d["treated"][m] > 0.5)).astype(float)
    _, ie = np.unique(eids, return_inverse=True)
    _, im = np.unique(mos, return_inverse=True)
    def dm(v):
        v = v.copy()
        for _ in range(8):
            v -= (np.bincount(ie, v) / np.maximum(1, np.bincount(ie)))[ie]
            v -= (np.bincount(im, v) / np.maximum(1, np.bincount(im)))[im]
        return v
    yd = dm(y)
    xr = dm(tr_r)
    if not include_nonrecip:
        g_m = float(np.dot(xr, yd) / max(1e-12, np.dot(xr, xr)))
        return g_m, 0.0
    xn = dm(((d["role"][m] == "SAME_CATCHMENT_NONRECIP") & (d["treated"][m] > 0.5)).astype(float) * d["local_share"][m])
    X = np.column_stack([xr, -xn])
    b = np.linalg.lstsq(X, yd, rcond=None)[0]
    return float(b[0]), float(b[1])


def solve_step3(d):
    m_all = np.ones(len(d["month"]), dtype=bool)
    m2426 = d["year"] >= 2024
    m24h2 = d["month"] >= 18

    g_g, cs_g, ci_g = _s3_est_trend_did(d, m_all, deg_trend=1, huber=False, use_intercept=False)
    golden = _s3_project(g_g, cs_g, ci_g)

    def _p3(tup): return _s3_project(tup[0], tup[1], tup[2])

    variants = {
        "V_S3_trend1_joint": golden,
        "V_S3_trend1_int": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, huber=False, use_intercept=True)),
        "V_S3_trend1_huber": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, huber=True, use_intercept=False)),
        "V_S3_trend1_huber_int": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, huber=True, use_intercept=True)),
        "V_S3_trend1_predet": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, pre_only_detrend=True)),
        "V_S3_trend1_predet_int": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, pre_only_detrend=True, use_intercept=True)),
        "V_S3_trend1_predet_hub": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, pre_only_detrend=True, huber=True)),
        "V_S3_trend2_joint": _p3(_s3_est_trend_did(d, m_all, deg_trend=2, huber=False, use_intercept=False)),
        "V_S3_trend2_int": _p3(_s3_est_trend_did(d, m_all, deg_trend=2, huber=False, use_intercept=True)),
        "V_S3_trend2_huber": _p3(_s3_est_trend_did(d, m_all, deg_trend=2, huber=True, use_intercept=False)),
        "V_S3_catchment_agg": _p3(_s3_est_trend_did(d, m_all, deg_trend=1, catchment_agg=True)),
        "V_S3_catchment_q2": _p3(_s3_est_trend_did(d, m_all, deg_trend=2, catchment_agg=True)),
        "V_S3_2426_joint": _p3(_s3_est_trend_did(d, m2426, deg_trend=1, use_intercept=False)),
        "V_S3_2426_predet": _p3(_s3_est_trend_did(d, m2426, deg_trend=1, pre_only_detrend=True)),
    }

    # direct: standard recipient-only TWFE DiD (ignores pre-trend AND cannibalization)
    g_dir, _ = _s3_est_pooled_twfe(d, m_all, include_nonrecip=False)
    # Cluster-specific TWFE for direct so NAMS-FOR picks up its steep pretrend!
    direct = {}
    for pi, c in enumerate(CLUSTERS):
        mc = m_all & (((d["cluster"] == pi) & (d["role"] == "RECIPIENT")) | (d["role"] == "DISTANT_CONTROL"))
        gc, _ = _s3_est_pooled_twfe(d, mc, include_nonrecip=False)
        direct[c] = float(CLUSTER_SPECS[c]["s3_estab_2027"] * 12.0 * gc / 1000.0)

    # rigorous: trend-adjusted recipient-only DiD (fixes pre-trend, ignores same-catchment cannibalization!)
    rigorous = _s3_project(g_g, 0.0, 0.0)
    # ofs: flat average cannibalization (~48% kept -> 52% stolen uniformly across all clusters!)
    ofs = _s3_project(g_g, 0.0, 0.0, flat_keep_frac=0.52)
    # over: flat heavy 78% cannibalization haircut -> crushes export-oriented TROND-MAR!
    over = _s3_project(g_g, 0.0, 0.0, flat_keep_frac=0.22)

    # F3: train on 2023-2025 -> predict held-out 2026 non-recipient same-catchment sales drop across 4 local_share bins!
    m_tr = d["year"] < 2026
    g_tr, cs_tr, _ = _s3_est_trend_did(d, m_tr, deg_trend=1, pre_only_detrend=True)
    # Empirical held-out 2026 pre-detrended non-recipient sales drop by local_share quartile
    m_dc = d["role"] == "DISTANT_CONTROL"
    dc_mo = {mv: float(np.mean(d["sales"][m_dc & (d["month"] == mv)])) for mv in range(48)}
    obs_drops, obs_locs = [], []
    for e in d["estabs"]:
        if e["role"] != "SAME_CATCHMENT_NONRECIP":
            continue
        me = d["eid"] == e["eid"]
        ye = d["sales"][me] - np.array([dc_mo[int(mv)] for mv in d["month"][me]])
        mse = d["month"][me].astype(float)
        pre = d["treated"][me] < 0.5
        post26 = (d["year"][me] == 2026) & (d["treated"][me] > 0.5)
        bp = np.linalg.lstsq(np.column_stack([np.ones(np.sum(pre)), mse[pre]]), ye[pre], rcond=None)[0]
        drop26 = -float(np.mean((ye - (bp[0] + bp[1] * mse))[post26]))
        obs_drops.append(drop26); obs_locs.append(e["local_share"])
    obs_drops, obs_locs = np.array(obs_drops), np.array(obs_locs)
    edges = np.quantile(obs_locs, [0.0, 0.25, 0.50, 0.75, 1.0])
    edges[0] -= 1e-6; edges[-1] += 1e-6
    def _f3_mae(pred_fn):
        errs = []
        for q in range(4):
            mq = (obs_locs >= edges[q]) & (obs_locs < edges[q + 1])
            errs.append(abs(float(np.mean(pred_fn(obs_locs[mq]))) - float(np.mean(obs_drops[mq]))))
        return float(np.mean(errs))

    f3 = {
        "golden": _f3_mae(lambda l: cs_tr * l),
        "direct": _f3_mae(lambda l: np.zeros_like(l)),
        "rigorous": _f3_mae(lambda l: np.zeros_like(l)),
        "ofs": _f3_mae(lambda l: np.full_like(l, 0.48 * g_tr)),
        "cutoff": _f3_mae(lambda l: np.zeros_like(l)),
        "over": _f3_mae(lambda l: np.full_like(l, 0.78 * g_tr)),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f3": f3,
        "params": {"gross_m": g_g, "cannib_slope_m": cs_g, "cannib_beta": cs_g / g_g},
    }


def combine_net(m1, m2, m3):
    return {c: float(m1[c] + m2[c] + m3[c]) for c in CLUSTERS}


def run_core():
    d1 = generate_step1(np.random.default_rng(SEED + 101))
    d2 = generate_step2(np.random.default_rng(SEED + 202))
    d3 = generate_step3(np.random.default_rng(SEED + 303))

    r1 = solve_step1(d1)
    r2 = solve_step2(d2)
    r3 = solve_step3(d3)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_net(d1["truth"], d2["truth"], d3["truth"])
    gold_mem = combine_net(g1, g2, g3)
    dir_mem = combine_net(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_net(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_sig = call_sig(gold_mem)

    print("=== AG_TASK6 v2 CORE DIAGNOSTICS ===")
    print("S1 params:", {k: round(v, 2) for k, v in r1["params"].items()})
    print("S2 params:", {k: round(v, 2) for k, v in r2["params"].items()})
    print("S3 params:", {k: round(v, 3) for k, v in r3["params"].items()})
    print("\nCluster   |  S1_g (rig, dir, ov) |  S2_g (rig, dir, ov) |  S3_g (rig, dir, ov) | Net_g (Truth) | Tier")
    for c in CLUSTERS:
        print(
            f"{c:9s} | {g1[c]:5.2f} ({r1['rigorous'][c]:5.1f},{r1['direct'][c]:5.1f},{r1['over'][c]:4.1f}) "
            f"| {g2[c]:5.2f} ({r2['rigorous'][c]:5.1f},{r2['direct'][c]:5.1f},{r2['over'][c]:4.1f}) "
            f"| {g3[c]:5.2f} ({r3['rigorous'][c]:5.1f},{r3['direct'][c]:5.1f},{r3['over'][c]:4.1f}) "
            f"| {gold_mem[c]:5.2f} ({truth_mem[c]:5.2f}) | {classify_tier(gold_mem[c])}"
        )

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    v1_maps, v2_maps, v3_maps = list(r1["variants"].values()), list(r2["variants"].values()), list(r3["variants"].values())

    fam_list = ([combine_net(r1["variants"][v], g2, g3) for v in v1n]
                + [combine_net(g1, r2["variants"][v], g3) for v in v2n]
                + [combine_net(g1, g2, r3["variants"][v]) for v in v3n])

    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_sig(nm) != gold_sig:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(min(abs(nm[c] - LINE_TRANS), abs(nm[c] - LINE_RENEW)) for c in CLUSTERS))

    print(f"\nCartesian ({len(v1n)}x{len(v2n)}x{len(v3n)}={len(v1n)*len(v2n)*len(v3n)}): flips={cart_flips}, min_margin={cart_min_margin:.3f}M")

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp_ratio(k):
        return (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0
    print("\nFalsification:")
    for nm, fd in [("F1 (kNOK)", f1), ("F2 (kNOK/q)", f2), ("F3 (kNOK/m)", f3)]:
        print(f"  {nm}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp_ratio('direct'):.2f}x, rigorous={comp_ratio('rigorous'):.2f}x, ofs={comp_ratio('ofs'):.2f}x, over={comp_ratio('over'):.2f}x")

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        m1 = r1["rigorous"] if bits[0] else g1
        m2 = r2["rigorous"] if bits[1] else g2
        m3 = r3["rigorous"] if bits[2] else g3
        lattice[key] = combine_net(m1, m2, m3)

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, cs):
        bands = {}
        for c in cs:
            vs = [m[c] for m in fam_maps]
            lo, hi = min(vs + [g_map[c]]), max(vs + [g_map[c]])
            pad = max(0.25 * (hi - lo), 0.35)
            bands[c] = (lo - pad, hi + pad)
        max_in = max(sum(1 for c in cs if bands[c][0] <= sc * base_map[c] <= bands[c][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(cs)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, cs in [
        ("S1_direct_scale", r1["direct"], g1, v1_maps, ["VERD-FAB", "STEI-AGR"]),
        ("S1_rigorous_fe_scale", r1["rigorous"], g1, v1_maps, ["VERD-FAB", "STEI-AGR"]),
        ("S1_ofs_ipw_scale", r1["ofs"], g1, v1_maps, ["VERD-FAB", "STEI-AGR"]),
        ("S1_over_low_scale", r1["over"], g1, v1_maps, ["VERD-FAB", "STEI-AGR"]),
        ("S2_direct_ba_scale", r2["direct"], g2, v2_maps, ["STJO-LOG", "ORDA-MET"]),
        ("S2_rigorous_did_scale", r2["rigorous"], g2, v2_maps, ["STJO-LOG", "ORDA-MET"]),
        ("S2_ofs_poolrd_scale", r2["ofs"], g2, v2_maps, ["STJO-LOG", "ORDA-MET"]),
        ("S2_over_flat_scale", r2["over"], g2, v2_maps, ["STJO-LOG", "ORDA-MET"]),
        ("S3_direct_twfe_scale", r3["direct"], g3, v3_maps, ["NAMS-FOR", "TROND-MAR"]),
        ("S3_rigorous_rec_scale", r3["rigorous"], g3, v3_maps, ["NAMS-FOR", "TROND-MAR"]),
        ("S3_ofs_flat52_scale", r3["ofs"], g3, v3_maps, ["NAMS-FOR", "TROND-MAR"]),
        ("S3_over_flat22_scale", r3["over"], g3, v3_maps, ["NAMS-FOR", "TROND-MAR"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, cs) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {c: 0.70 * r1["direct"][c] + 0.30 * g1[c] for c in CLUSTERS}
    gen_s2 = {c: 0.70 * r2["direct"][c] + 0.30 * g2[c] for c in CLUSTERS}
    gen_s3 = {c: 0.70 * r3["direct"][c] + 0.30 * g3[c] for c in CLUSTERS}
    hedge_s1 = {c: 0.50 * r1["rigorous"][c] + 0.50 * g1[c] for c in CLUSTERS}
    hedge_s2 = {c: 0.50 * r2["rigorous"][c] + 0.50 * g2[c] for c in CLUSTERS}
    hedge_s3 = {c: 0.50 * r3["rigorous"][c] + 0.50 * g3[c] for c in CLUSTERS}

    def sum_all(m): return float(sum(m[c] for c in CLUSTERS))

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=0.35):
        gv = ext(gm); vs = [ext(m) for m in fms]
        lo, hi = min(vs + [gv]), max(vs + [gv])
        pad = max(0.25 * (hi - lo), pad_fl)
        lv = {}
        for bits in itertools.product([False, True], repeat=3):
            dr = [s for s, fl in zip(["S1", "S2", "S3"], bits) if fl]
            lv["+".join(dr) if dr else "none"] = ext(rigm) if (sid in dr) else gv
        return {
            "id": fid, "step": step_name, "golden": gv, "band": [round(lo - pad, 3), round(hi + pad, 3)],
            "family": vs, "lattice": lv,
            "routes": {"direct": ext(dirm), "rigorous": ext(rigm), "generous": ext(genm), "hedge": ext(hedgem), "cutoff": ext(cutm)},
        }

    figures = [
        make_fig("S1_VERD_grant_m", "Step1", lambda m: m["VERD-FAB"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", 0.35),
        make_fig("S1_STEI_grant_m", "Step1", lambda m: m["STEI-AGR"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1", 0.45),
        make_fig("S2_STJO_stab_m", "Step2", lambda m: m["STJO-LOG"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", 0.35),
        make_fig("S2_ORDA_stab_m", "Step2", lambda m: m["ORDA-MET"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2", 0.45),
        make_fig("S3_NAMS_vouch_m", "Step3", lambda m: m["NAMS-FOR"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", 0.35),
        make_fig("S3_PORT_tot_m", "Step3", sum_all, g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3", 0.80),
    ]

    spec = {
        "task": "ag_task6",
        "rubric": "v6",
        "call": "lines",
        "members": {
            c: {
                "lines": [LINE_TRANS, LINE_RENEW],
                "truth": truth_mem[c],
                "golden": gold_mem[c],
                "family": [fm[c] for fm in fam_list],
                "routes": {"direct": dir_mem[c], "rigorous": rig_mem[c]},
            }
            for c in CLUSTERS
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "VERD-FAB",
                "said_out_loud": "Grant lottery odds vary sharply across firm-size tiers (20%, 50%, 80%) while grant CATE declines steeply with firm size, so pooled tier-FE OLS weights mid-sized firms by p(1-p) and overstates LARGE-heavy VERD-FAB while understating MICRO-heavy STEI-AGR.",
                "steps_left": 4,
                "precedents": ["L13", "L14", "L39"],
                "sides": {"over": combine_net(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_net(r1["ofs"], g2, g3),
                    "figures": {"S1_VERD_grant_m": r1["ofs"]["VERD-FAB"], "S1_STEI_grant_m": r1["ofs"]["STEI-AGR"]},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "STJO-LOG",
                "said_out_loud": "Stabilization credit eligibility triggered on a 2-quarter revenue dip creates massive AR(1) regression-to-the-mean in before-after and standard TWFE DiD, inflating low-capital STJO-LOG unless identified via cutoff RD or pre-dip dynamic controls interacted with capital intensity.",
                "steps_left": 4,
                "precedents": ["L11", "L82", "L17"],
                "sides": {"over": combine_net(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_net(g1, r2["ofs"], g3),
                    "figures": {"S2_STJO_stab_m": r2["ofs"]["STJO-LOG"], "S2_ORDA_stab_m": r2["ofs"]["ORDA-MET"]},
                },
            },
            "S3": {
                "axis": "against",
                "opens": "NAMS-FOR",
                "said_out_loud": "Export-voucher clusters carry differential pre-trends and steal local sales from paired same-catchment non-recipient competitors in proportion to local market share, erasing domestic NAMS-FOR net gains while preserving export-oriented TROND-MAR.",
                "steps_left": 4,
                "precedents": ["L23", "L21", "L03"],
                "sides": {"over": combine_net(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_net(g1, g2, r3["ofs"]),
                    "figures": {"S3_NAMS_vouch_m": r3["ofs"]["NAMS-FOR"], "S3_PORT_tot_m": sum_all(r3["ofs"])},
                },
            },
        },
        "steps": {
            "Step1": {"title": "2027 Stratified-Odds SME Modernization Grant Causal VA (NOK M/yr)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 Distress Stabilization Credit Causal VA (NOK M/yr)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 Net Catchment Export-Voucher Causal VA (NOK M/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time falsification across 2026 tier-specific grant lifts (F1), 2026-H2 near-cutoff RD lifts by capital intensity (F2), and 2026 same-catchment competitor cannibalization across local-share quartiles (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {
                "direct": comp_ratio("direct"),
                "rigorous": comp_ratio("rigorous"),
                "ofs": comp_ratio("ofs"),
                "over": comp_ratio("over"),
            },
        },
        "run_routes": {
            "generous": combine_net(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 cluster program outcomes; all validation uses out-of-time historical 2026 slices."},
            "hedge": combine_net(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {c: 0.40 * rig_mem[c] + 0.60 * gold_mem[c] for c in CLUSTERS},
            "hedge:60_40": {c: 0.60 * rig_mem[c] + 0.40 * gold_mem[c] for c in CLUSTERS},
            "cutoff": combine_net(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:pool_all": combine_net(r1["ofs"], r2["ofs"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    min_margin = min(min(abs(gold_mem[c] - LINE_TRANS), abs(gold_mem[c] - LINE_RENEW)) for c in CLUSTERS)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 1.50)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={min_margin:.3f}M, cart_min_margin={cart_min_margin:.3f}M, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
