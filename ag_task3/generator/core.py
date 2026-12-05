#!/usr/bin/env python3
"""ag_task3/generator/core.py: Otago & Southland Public Health Directorate (Dunedin, New Zealand, NZD).
Level 5 v4-Hardened Anomaly-Detection Core (Epidemiology & Public Health /
disease-surveillance-outbreak-anomaly-detection).

Evaluates Peak Winter 2027 True Incident Respiratory Infection Rate I_{c,2027} (cases per 100,000 residents)
across 7 southern New Zealand public-health catchments (DUNE-01, INVE-02, QUEE-03, OAMA-04, CLUT-05,
GORE-06, FIOR-07) under Surveillance Standard OSPH-SURV-2027 Intervention Tiers:
  Outbreak Alert : I_{c,2027} >= 95.0 cases / 100k
  Elevated Watch : 60.0 <= I_{c,2027} < 95.0 cases / 100k
  Baseline       : I_{c,2027} < 60.0 cases / 100k

Standard OSPH-SURV-2027 Community Incidence Identity:
  I_{c,2027} = M_{c,clin,2027} + W_{c,ww,2027} + U_{c,sero,2027}

Three genuinely independent, open-ground, non-closed observation-process stumps:
  S1 (who / noisy_label_information):
      Symptomatic clinic swab registers span three imperfect diagnostic platforms (LAB_FAST_AG,
      LAB_MULTIPLEX, LAB_SENTINEL) with zero gold-standard truth column. Paired multi-platform
      swab subsamples allow blind Hui-Walter / Dawid-Skene latent-class EM recovery of platform
      (Se_k, Sp_k) and catchment true clinical prevalence. Raw positivity and pooled-platform
      Rogan-Gladen inversion understate rapid-antigen-heavy QUEE-03, dropping QUEE-03 < 95.0.
      Opens QUEE-03 (Outbreak Alert >= 95.0).

  S2 (when / served_state_outlives_source_failure):
      Daily municipal wastewater viral RNA readings convolve true incident subclinical shedding
      with a multi-day biological fecal shedding kernel (lags 0..10 days) while storm-water pipe
      infiltration dilutes concentrations nonlinearly with rainfall inflow ratio (Q_obs / Q_dry).
      Raw RNA concentrations and static flow-mean ratios understate wet-infiltration alpine
      catchment FIOR-07 and misread post-wave shedding tails, dropping FIOR-07 < 95.0.
      Opens FIOR-07 (Outbreak Alert >= 95.0).

  S3 (against / local_standards_linked_by_shared_raters):
      Unreported community incidence is tracked via Dried-Blood-Spot (DBS) IgG serology run at
      three regional laboratories (LAB_NORTH, LAB_SOUTH, LAB_ALPINE) with unrecorded additive
      offset and multiplicative slope drift relative to the National Reference Standard. No
      catchment is tested at the National Reference Lab; linkage runs strictly through blinded
      inter-laboratory transfer aliquots. Raw assay cutoffs and additive lab-mean offsets fail
      high-titer calibration and drop rural CLUT-05 below 95.0.
      Opens CLUT-05 (Outbreak Alert >= 95.0).
"""
import os
import sys

import numpy as np
from scipy.optimize import least_squares, minimize

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 3033
CATCHMENTS = ["DUNE-01", "INVE-02", "QUEE-03", "OAMA-04", "CLUT-05", "GORE-06", "FIOR-07"]
TIER_LINES = [60.0, 95.0]  # <60 Baseline, 60..<95 Elevated Watch, >=95 Outbreak Alert

# Fixed catchment adult/resident populations (thousands) for population-weighted regional components
POP_K = {
    "DUNE-01": 134.0,
    "INVE-02": 58.0,
    "QUEE-03": 52.0,
    "OAMA-04": 24.0,
    "CLUT-05": 19.0,
    "GORE-06": 13.0,
    "FIOR-07": 11.0,
}
POP_TOT = sum(POP_K.values())
POP_W = {c: POP_K[c] / POP_TOT for c in CATCHMENTS}

# S1 true diagnostic platform sensitivities & specificities (unseen by golden estimator!)
# Platforms: 0=LAB_FAST_AG, 1=LAB_MULTIPLEX, 2=LAB_SENTINEL
PLATFORMS = ["LAB_FAST_AG", "LAB_MULTIPLEX", "LAB_SENTINEL"]
TRUE_SE = np.array([0.42, 0.80, 0.94])
TRUE_SP = np.array([0.925, 0.978, 0.994])

# S2 true biological shedding kernel (11 days: lag 0..10, peak at day 2-3, slow tail decay)
N_DAYS = 180
LAGS = np.arange(0, 11, dtype=float)
TRUE_KERNEL_RAW = np.exp(-0.5 * ((LAGS - 2.4) / 1.4) ** 2) + 0.48 * np.exp(-0.34 * LAGS)
TRUE_KERNEL = TRUE_KERNEL_RAW / np.sum(TRUE_KERNEL_RAW)
# Nonlinear storm-water pipe dilution exponent gamma_dil (concentration ~ load / flow_ratio^gamma_dil)
TRUE_GAMMA_DIL = 1.42

# S3 regional serology labs: 0=LAB_NORTH (DUNE-01, OAMA-04), 1=LAB_SOUTH (INVE-02, GORE-06, FIOR-07), 2=LAB_ALPINE (QUEE-03, CLUT-05)
LABS = ["LAB_NORTH", "LAB_SOUTH", "LAB_ALPINE"]
CATCH_LAB = {
    "DUNE-01": 0, "QUEE-03": 0,
    "INVE-02": 1, "FIOR-07": 1,
    "OAMA-04": 2, "CLUT-05": 2, "GORE-06": 2,
}
# True assay calibration relation: y_lab = a_L + b_L * x_ref + noise  (so x_ref = (y_lab - a_L) / b_L)
# Notice LAB_ALPINE has compressed multiplicative scale b_2 = 0.54 + slight offset -> raw & additive-mean severely understate CLUT-05!
TRUE_LAB_A = np.array([0.08, 0.12, 0.14])
TRUE_LAB_B = np.array([1.06, 0.78, 0.54])
SERO_CUTOFF_REF = 1.65  # Standard OSPH-SURV-2027 reference threshold in IU/mL (above aliquot panel midpoint ~1.00!)

# Per-catchment physical & surveillance parameters:
#   Outbreak Alert (>= 95.0): QUEE-03 (~108, S1), FIOR-07 (~108, S2), CLUT-05 (~108, S3)
#   Elevated Watch [60, 95): DUNE-01 (~77), INVE-02 (~79), OAMA-04 (~76)
#   Baseline (< 60): GORE-06 (~42)
CATCH_PARAMS = {
    "QUEE-03": {
        # S1 heavy LAB_FAST_AG (86%) + high clinical true prevalence -> opened by S1!
        "p_clin_true": 0.45, "plat_mix": [0.86, 0.09, 0.05], "swab_rate_2027": 162.0,
        # S2 moderate dry/wet wastewater
        "ww_base_2026": 15.0, "ww_peak_2026": 19.0, "infil_mean": 1.15, "infil_2027": 1.25, "ww_mult_2027": 1.05,
        # S3 moderate serology (LAB_NORTH)
        "sero_mu": 1.05, "sero_sd": 0.58, "sero_scale_2027": 72.0,
    },
    "FIOR-07": {
        # S1 moderate sentinel/multiplex mix
        "p_clin_true": 0.17, "plat_mix": [0.22, 0.40, 0.38], "swab_rate_2027": 120.0,
        # S2 extreme coastal rainfall pipe infiltration (infil_mean=2.35!) + huge shedding wave -> opened by S2!
        "ww_base_2026": 34.0, "ww_peak_2026": 64.0, "infil_mean": 2.35, "infil_2027": 2.65, "ww_mult_2027": 1.18,
        # S3 moderate serology (LAB_SOUTH)
        "sero_mu": 1.08, "sero_sd": 0.58, "sero_scale_2027": 70.0,
    },
    "CLUT-05": {
        # S1 moderate mix
        "p_clin_true": 0.17, "plat_mix": [0.24, 0.40, 0.36], "swab_rate_2027": 122.0,
        # S2 moderate wastewater
        "ww_base_2026": 15.5, "ww_peak_2026": 21.0, "infil_mean": 1.18, "infil_2027": 1.22, "ww_mult_2027": 1.06,
        # S3 high unreported serology tested by compressed LAB_ALPINE -> opened by S3!
        "sero_mu": 1.98, "sero_sd": 0.52, "sero_scale_2027": 94.0,
    },
    "DUNE-01": {
        # Watch (~77): urban sentinel lab, low infiltration, LAB_NORTH
        "p_clin_true": 0.27, "plat_mix": [0.16, 0.32, 0.52], "swab_rate_2027": 132.0,
        "ww_base_2026": 21.0, "ww_peak_2026": 27.0, "infil_mean": 1.35, "infil_2027": 1.42, "ww_mult_2027": 1.05,
        "sero_mu": 1.15, "sero_sd": 0.56, "sero_scale_2027": 76.0,
    },
    "INVE-02": {
        # Watch (~79): 62% LAB_FAST_AG + LAB_SOUTH so S1 and S2 losses reinforce downward (zero cancellation on S3_only!)
        "p_clin_true": 0.27, "plat_mix": [0.62, 0.20, 0.18], "swab_rate_2027": 130.0,
        "ww_base_2026": 20.5, "ww_peak_2026": 26.5, "infil_mean": 1.42, "infil_2027": 1.48, "ww_mult_2027": 1.04,
        "sero_mu": 1.16, "sero_sd": 0.56, "sero_scale_2027": 74.0,
    },
    "OAMA-04": {
        # Watch (~76): on LAB_ALPINE so S3 moves OAMA-04 strongly!
        "p_clin_true": 0.24, "plat_mix": [0.26, 0.38, 0.36], "swab_rate_2027": 126.0,
        "ww_base_2026": 20.0, "ww_peak_2026": 25.5, "infil_mean": 1.32, "infil_2027": 1.36, "ww_mult_2027": 1.04,
        "sero_mu": 1.24, "sero_sd": 0.56, "sero_scale_2027": 78.0,
    },
    "GORE-06": {
        # Baseline (~42): cleanly <60, on LAB_ALPINE + higher infiltration so S1/S2/S3 all move cleanly with zero cancellation!
        "p_clin_true": 0.14, "plat_mix": [0.28, 0.38, 0.34], "swab_rate_2027": 102.0,
        "ww_base_2026": 12.5, "ww_peak_2026": 15.5, "infil_mean": 1.52, "infil_2027": 1.58, "ww_mult_2027": 1.02,
        "sero_mu": 1.12, "sero_sd": 0.55, "sero_scale_2027": 72.0,
    },
}


def _norm_cdf(z):
    from scipy.special import erf
    return 0.5 * (1.0 + erf(z / np.sqrt(2.0)))


def simulate_world(seed=SEED):
    """Simulate 2026 Otago-Southland clinical swabs, wastewater flows/RNA, and linked DBS serology."""
    rng = np.random.default_rng(seed)

    # 1. S1: Tripartite paired swabs (n=4,500 across 3 prevalence strata) + catchment clinical swab registers (n=4,200 each)
    strata_prev = [0.14, 0.30, 0.48]
    strata_n = [1500, 1500, 1500]
    tri_counts = []
    for sp, sn in zip(strata_prev, strata_n):
        z = rng.binomial(1, sp, size=sn)
        y0 = rng.binomial(1, np.where(z == 1, TRUE_SE[0], 1.0 - TRUE_SP[0]))
        y1 = rng.binomial(1, np.where(z == 1, TRUE_SE[1], 1.0 - TRUE_SP[1]))
        y2 = rng.binomial(1, np.where(z == 1, TRUE_SE[2], 1.0 - TRUE_SP[2]))
        idx = y0 * 4 + y1 * 2 + y2
        tri_counts.append(np.bincount(idx, minlength=8))
    tri_counts = np.array(tri_counts, dtype=float)

    s1_catch = {}
    for c in CATCHMENTS:
        cp = CATCH_PARAMS[c]
        n_tot = 4200
        n_plat = rng.multinomial(n_tot, cp["plat_mix"])
        k_pos = np.zeros(3, dtype=int)
        for k in range(3):
            p_obs_k = cp["p_clin_true"] * TRUE_SE[k] + (1.0 - cp["p_clin_true"]) * (1.0 - TRUE_SP[k])
            k_pos[k] = int(rng.binomial(n_plat[k], p_obs_k))
        s1_catch[c] = {
            "n_plat": n_plat,
            "k_pos": k_pos,
            "swab_rate_2027": cp["swab_rate_2027"],
            "true_m_2027": cp["p_clin_true"] * cp["swab_rate_2027"],
        }

    # 2. S2: 180-day daily wastewater surveillance
    t_days = np.arange(N_DAYS, dtype=float)
    s2_catch = {}
    for ci, c in enumerate(CATCHMENTS):
        cp = CATCH_PARAMS[c]
        w1 = np.exp(-0.5 * ((t_days - (52.0 + 2.5 * ci)) / 9.5) ** 2)
        w2 = np.exp(-0.5 * ((t_days - (132.0 + 1.8 * ci)) / 13.5) ** 2)
        inc_true = cp["ww_base_2026"] * 0.45 + (cp["ww_peak_2026"] - cp["ww_base_2026"] * 0.45) * (0.55 * w1 + 1.0 * w2)
        pad = np.full(len(LAGS) - 1, inc_true[0])
        inc_pad = np.concatenate([pad, inc_true])
        shed_load = np.array([np.sum(inc_pad[t:t + len(LAGS)][::-1] * TRUE_KERNEL) for t in range(N_DAYS)])

        rain_ar = np.zeros(N_DAYS)
        for t in range(1, N_DAYS):
            rain_ar[t] = 0.62 * rain_ar[t - 1] + rng.normal(0.0, 0.30)
        excess_base = max(0.08, cp["infil_mean"] - 1.0)
        flow_ratio = 1.0 + excess_base * np.exp(rain_ar - 0.12)
        q_dry = 12.0 + 0.18 * POP_K[c]
        q_obs = q_dry * flow_ratio

        c_mean = shed_load / np.power(flow_ratio, TRUE_GAMMA_DIL)
        c_obs = c_mean * np.exp(rng.normal(0.0, 0.045, size=N_DAYS))
        true_w_2027 = float(np.mean(np.sort(inc_true)[-14:]) * cp["ww_mult_2027"])

        s2_catch[c] = {
            "inc_true": inc_true,
            "q_dry": q_dry,
            "q_obs": q_obs,
            "flow_ratio": flow_ratio,
            "c_obs": c_obs,
            "ww_mult_2027": cp["ww_mult_2027"],
            "infil_2027": cp["infil_2027"],
            "true_w_2027": true_w_2027,
        }

    # 3. S3: Inter-lab blinded transfer aliquots (36 standards spanning [0.15, 1.85], midpoint 1.00 < SERO_CUTOFF_REF 1.65!)
    n_aliq = 36
    x_ref_aliq = np.linspace(0.15, 1.85, n_aliq) + rng.normal(0.0, 0.035, size=n_aliq)
    aliq_obs = np.zeros((3, n_aliq))
    for l_i in range(3):
        aliq_obs[l_i] = TRUE_LAB_A[l_i] + TRUE_LAB_B[l_i] * x_ref_aliq + rng.normal(0.0, 0.038, size=n_aliq)

    s3_catch = {}
    for c in CATCHMENTS:
        cp = CATCH_PARAMS[c]
        l_i = CATCH_LAB[c]
        n_s = 1800
        x_true = rng.normal(cp["sero_mu"], cp["sero_sd"], size=n_s)
        y_lab = TRUE_LAB_A[l_i] + TRUE_LAB_B[l_i] * x_true + rng.normal(0.0, 0.045, size=n_s)
        true_pos_share = float(1.0 - _norm_cdf((SERO_CUTOFF_REF - cp["sero_mu"]) / cp["sero_sd"]))
        s3_catch[c] = {
            "lab_idx": l_i,
            "y_lab": y_lab,
            "sero_scale_2027": cp["sero_scale_2027"],
            "true_u_2027": true_pos_share * cp["sero_scale_2027"],
        }

    return {
        "tri_counts": tri_counts,
        "s1": s1_catch,
        "s2": s2_catch,
        "aliq_ref": x_ref_aliq,
        "aliq_obs": aliq_obs,
        "s3": s3_catch,
    }


# ---------------- Blind Golden Estimators ----------------
def fit_s1_golden(data, pseudo=0.0, use_mle_w=True, sub_strata=None):
    """Blind Hui-Walter / Dawid-Skene latent-class EM on tripartite paired swabs + catchment prevalence inversion."""
    tc = data["tri_counts"].copy()
    if sub_strata is not None:
        tc = tc[sub_strata]
    if pseudo > 0.0:
        tc = tc + pseudo
    S = tc.shape[0]
    bits = np.array([[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in range(8)], dtype=float)  # (8, 3)

    # EM initialization (uninformative symmetric start > 0.5 to break label switching)
    se = np.array([0.65, 0.78, 0.88], dtype=float)
    sp = np.array([0.92, 0.96, 0.98], dtype=float)
    pi_s = np.linspace(0.15, 0.45, S)

    for _ in range(180):
        # P(y | z=1) and P(y | z=0) for all 8 cells
        p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)  # (8,)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)  # (8,)
        num = pi_s[:, None] * p1[None, :]
        den = np.maximum(1e-12, num + (1.0 - pi_s[:, None]) * p0[None, :])
        post = num / den  # (S, 8)
        n1 = tc * post
        n0 = tc * (1.0 - post)
        pi_s = np.clip(np.sum(n1, axis=1) / np.sum(tc, axis=1), 0.01, 0.99)
        tot1 = np.maximum(1e-9, np.sum(n1))
        tot0 = np.maximum(1e-9, np.sum(n0))
        se = np.clip(np.sum(n1[:, :, None] * bits[None, :, :], axis=(0, 1)) / tot1, 0.15, 0.998)
        sp = np.clip(np.sum(n0[:, :, None] * (1.0 - bits[None, :, :]), axis=(0, 1)) / tot0, 0.50, 0.999)

    # Falsification F1: 8-cell predicted vs observed joint distribution RMSE across all 3 strata (pp)
    tc_all = data["tri_counts"]
    p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
    p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
    f1_errs = []
    for s_i in range(tc_all.shape[0]):
        obs_f = tc_all[s_i] / np.sum(tc_all[s_i])
        # Profile pi for this stratum using estimated (se, sp)
        def _nll_pi(p_val):
            pr = np.clip(p_val * p1 + (1.0 - p_val) * p0, 1e-12, 1.0)
            return -float(np.sum(tc_all[s_i] * np.log(pr)))
        sol_pi = minimize(lambda z: _nll_pi(z[0]), x0=[0.30], bounds=[(0.01, 0.99)], method="L-BFGS-B")
        pred_f = sol_pi.x[0] * p1 + (1.0 - sol_pi.x[0]) * p0
        f1_errs.append((pred_f - obs_f) ** 2)
    f1_pp = max(0.35, float(100.0 * np.sqrt(np.mean(f1_errs))))

    # Estimate true clinical prevalence per catchment via platform-aware Binomial MLE (or weighted Rogan-Gladen)
    m_out = {}
    p_hat = {}
    for c in CATCHMENTS:
        sc = data["s1"][c]
        n_p, k_p = sc["n_plat"].astype(float), sc["k_pos"].astype(float)
        if use_mle_w:
            def _nll_c(par):
                pv = par[0]
                q = np.clip(pv * se + (1.0 - pv) * (1.0 - sp), 1e-9, 1.0 - 1e-9)
                return -float(np.sum(k_p * np.log(q) + (n_p - k_p) * np.log(1.0 - q)))
            pv = float(minimize(_nll_c, x0=[0.25], bounds=[(0.005, 0.995)], method="L-BFGS-B").x[0])
        else:
            # Variance-weighted Rogan-Gladen across platforms
            rg_p = np.clip((k_p / np.maximum(1.0, n_p) - (1.0 - sp)) / np.maximum(0.10, se + sp - 1.0), 0.0, 1.0)
            wt = n_p * ((se + sp - 1.0) ** 2)
            pv = float(np.sum(wt * rg_p) / np.sum(wt))
        p_hat[c] = pv
        m_out[c] = pv * sc["swab_rate_2027"]

    return m_out, {"se": [float(x) for x in se], "sp": [float(x) for x in sp], "p_hat": p_hat}, f1_pp


def fit_s1_shortcuts(data):
    """Shortcut & over-correction estimators for S1."""
    tc_all = data["tri_counts"]
    bits = np.array([[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in range(8)], dtype=float)
    out = {}

    def _f1_for(se_v, sp_v):
        p1 = np.prod(np.where(bits == 1, se_v[None, :], 1.0 - se_v[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp_v[None, :], sp_v[None, :]), axis=1)
        errs = []
        for s_i in range(tc_all.shape[0]):
            obs_f = tc_all[s_i] / np.sum(tc_all[s_i])
            def _nll(z):
                pr = np.clip(z[0] * p1 + (1.0 - z[0]) * p0, 1e-12, 1.0)
                return -float(np.sum(tc_all[s_i] * np.log(pr)))
            pv = float(minimize(_nll, x0=[0.30], bounds=[(0.01, 0.99)], method="L-BFGS-B").x[0])
            errs.append((pv * p1 + (1.0 - pv) * p0 - obs_f) ** 2)
        return float(100.0 * np.sqrt(np.mean(errs)))

    # 1. Direct: raw test positivity (assumes Se=1, Sp=1 across all platforms)
    m_dir = {c: float(np.sum(data["s1"][c]["k_pos"]) / np.sum(data["s1"][c]["n_plat"]) * data["s1"][c]["swab_rate_2027"])
             for c in CATCHMENTS}
    out["direct"] = (m_dir, _f1_for(np.array([0.99, 0.99, 0.99]), np.array([0.99, 0.99, 0.99])))

    # 2. Rigorous / One-Fact Shortcut: Pooled single-platform sensitivity/specificity (ignores platform mix heterogeneity!)
    # Fits 1 shared (Se, Sp) across the 3 platforms on tripartite swabs -> Se_pool ~ 0.73, Sp_pool ~ 0.97
    def _nll_pool(par):
        se_p, sp_p = par[0], par[1]
        se_v = np.full(3, se_p)
        sp_v = np.full(3, sp_p)
        p1 = np.prod(np.where(bits == 1, se_v[None, :], 1.0 - se_v[None, :]), axis=1)
        p0 = np.prod(np.where(bits == 1, 1.0 - sp_v[None, :], sp_v[None, :]), axis=1)
        tot = 0.0
        for s_i in range(tc_all.shape[0]):
            pv = par[2 + s_i]
            pr = np.clip(pv * p1 + (1.0 - pv) * p0, 1e-12, 1.0)
            tot -= float(np.sum(tc_all[s_i] * np.log(pr)))
        return tot
    sol_p = minimize(_nll_pool, x0=[0.75, 0.96, 0.15, 0.30, 0.45],
                     bounds=[(0.30, 0.99), (0.75, 0.999), (0.01, 0.99), (0.01, 0.99), (0.01, 0.99)], method="L-BFGS-B")
    se_p, sp_p = sol_p.x[0], sol_p.x[1]
    m_pool = {}
    for c in CATCHMENTS:
        sc = data["s1"][c]
        raw_p = float(np.sum(sc["k_pos"]) / np.sum(sc["n_plat"]))
        pv = float(np.clip((raw_p - (1.0 - sp_p)) / max(0.15, se_p + sp_p - 1.0), 0.0, 1.0))
        m_pool[c] = pv * sc["swab_rate_2027"]
    out["pooled_plat"] = (m_pool, _f1_for(np.full(3, se_p), np.full(3, sp_p)))

    # 3. Cutoff: Sentinel-only test positivity (or ignoring LAB_FAST_AG attenuation using nominal 0.85 Se)
    m_cut = {}
    for c in CATCHMENTS:
        sc = data["s1"][c]
        raw_p = float(np.sum(sc["k_pos"]) / np.sum(sc["n_plat"]))
        pv = float(np.clip((raw_p - 0.03) / 0.82, 0.0, 1.0))
        m_cut[c] = pv * sc["swab_rate_2027"]
    out["cutoff"] = (m_cut, _f1_for(np.array([0.85, 0.85, 0.85]), np.array([0.97, 0.97, 0.97])))

    # 4. Over-correction (sides.over): Apply lowest-sensitivity LAB_FAST_AG correction (Se=0.42) to ALL platforms uniformly!
    m_over = {}
    for c in CATCHMENTS:
        sc = data["s1"][c]
        raw_p = float(np.sum(sc["k_pos"]) / np.sum(sc["n_plat"]))
        pv = float(np.clip((raw_p - 0.04) / 0.44, 0.0, 0.95))
        m_over[c] = pv * sc["swab_rate_2027"]
    out["over"] = (m_over, _f1_for(np.array([0.44, 0.44, 0.44]), np.array([0.96, 0.96, 0.96])))
    return out


def _deconv_ridge(load_series, kernel, lam_reg=0.18, deconv_mode="d2"):
    """Regularized causal deconvolution of shedding load (D2 ridge, D1 ridge, or 20-step Richardson-Lucy EM)."""
    T = len(load_series)
    K_len = len(kernel)
    A = np.zeros((T, T), dtype=float)
    for t in range(T):
        for lag in range(K_len):
            src = max(0, t - lag)
            A[t, src] += kernel[lag]
    if deconv_mode == "rl20":
        x = np.maximum(1e-3, load_series.copy())
        at1 = np.maximum(1e-9, A.T @ np.ones(T, dtype=float))
        for _ in range(20):
            pred = np.maximum(1e-9, A @ x)
            x = x * ((A.T @ (load_series / pred)) / at1)
        return np.maximum(0.0, x)
    if deconv_mode == "d1":
        D = np.zeros((T - 1, T), dtype=float)
        for t in range(T - 1):
            D[t, t] = -1.0
            D[t, t + 1] = 1.0
    else:
        D = np.zeros((T - 2, T), dtype=float)
        for t in range(T - 2):
            D[t, t] = 1.0
            D[t, t + 1] = -2.0
            D[t, t + 2] = 1.0
    M = A.T @ A + lam_reg * (D.T @ D)
    inc_hat = np.linalg.solve(M, A.T @ load_series)
    return np.maximum(0.0, inc_hat)


def fit_s2_golden(data, loss="linear", lam_reg=0.18, smooth_k=True, dil_mode="local",
                  kernel_family="gauss_exp", deconv_mode="d2", per_plant_dil=False):
    """Jointly estimate storm-water dilution exponent gamma_dil from dry/wet log-concentration pairs
    and shedding-kernel deconvolution (fitted blindly on 2026 daily wastewater logs, zero target peeking).
    """
    def _pairs_for(c):
        sc = data["s2"][c]
        log_c = np.log(sc["c_obs"])
        log_f = np.log(sc["flow_ratio"])
        xl, yl = [], []
        if dil_mode == "diff1":
            for t in range(1, N_DAYS):
                dc = log_c[t] - log_c[t - 1]
                df = log_f[t] - log_f[t - 1]
                if abs(df) > 0.02:
                    xl.append(df)
                    yl.append(dc)
        elif dil_mode == "diff2":
            for t in range(1, N_DAYS - 1):
                dc = log_c[t] - 0.5 * (log_c[t - 1] + log_c[t + 1])
                df = log_f[t] - 0.5 * (log_f[t - 1] + log_f[t + 1])
                if abs(df) > 0.02:
                    xl.append(df)
                    yl.append(dc)
        else:
            for t in range(3, N_DAYS - 3):
                nbr = [t - 3, t - 2, t - 1, t + 1, t + 2, t + 3]
                dc = log_c[t] - float(np.mean(log_c[nbr]))
                df = log_f[t] - float(np.mean(log_f[nbr]))
                if abs(df) > 0.02:
                    xl.append(df)
                    yl.append(dc)
        return np.array(xl), np.array(yl)

    if per_plant_dil:
        gam_map = {}
        for c in CATCHMENTS:
            dxc, dyc = _pairs_for(c)
            sol_c = least_squares(lambda par: dyc + par[0] * dxc, x0=[1.0], bounds=([0.2], [3.0]), loss=loss, f_scale=0.08)
            gam_map[c] = float(sol_c.x[0])
        gam_hat = float(np.mean(list(gam_map.values())))
        loads = {c: data["s2"][c]["c_obs"] * np.power(data["s2"][c]["flow_ratio"], gam_map[c]) for c in CATCHMENTS}
    else:
        dx_list, dy_list = [], []
        for c in CATCHMENTS:
            dxc, dyc = _pairs_for(c)
            dx_list.extend(dxc.tolist())
            dy_list.extend(dyc.tolist())
        dx = np.array(dx_list)
        dy = np.array(dy_list)

        def _res_dil(par):
            return dy + par[0] * dx
        sol_d = least_squares(_res_dil, x0=[1.0], bounds=([0.2], [3.0]), loss=loss, f_scale=0.08)
        gam_hat = float(sol_d.x[0])
        gam_map = {c: gam_hat for c in CATCHMENTS}
        loads = {c: data["s2"][c]["c_obs"] * np.power(data["s2"][c]["flow_ratio"], gam_hat) for c in CATCHMENTS}

    def _build_k(p1, p2):
        if kernel_family == "gamma":
            x_g = LAGS + 0.5
            raw = np.power(x_g, max(0.2, p1)) * np.exp(-x_g / max(0.3, p2))
        else:
            raw = np.exp(-0.5 * ((LAGS - p1) / 1.4) ** 2) + 0.45 * np.exp(-p2 * LAGS)
        return raw / np.sum(raw)

    def _asym_loss(par):
        k_v = _build_k(par[0], par[1])
        errs = []
        for c in CATCHMENTS:
            inc = _deconv_ridge(loads[c], k_v, lam_reg=lam_reg, deconv_mode=deconv_mode)
            pk = 35 + int(np.argmax(inc[35:80]))
            for dt in range(3, 16):
                if pk - dt >= 10 and pk + dt < 100:
                    errs.append((inc[pk + dt] - inc[pk - dt]) / max(1.0, inc[pk]))
        return np.array(errs)

    if smooth_k:
        if kernel_family == "gamma":
            sol_k = least_squares(_asym_loss, x0=[1.8, 1.4], bounds=([0.4, 0.4], [5.0, 4.0]), loss=loss, f_scale=0.1)
        else:
            sol_k = least_squares(_asym_loss, x0=[2.2, 0.35], bounds=([0.5, 0.12], [4.5, 0.85]), loss=loss, f_scale=0.1)
        mu_hat, dec_hat = float(sol_k.x[0]), float(sol_k.x[1])
    else:
        mu_hat, dec_hat = (1.8, 1.4) if kernel_family == "gamma" else (2.0, 0.38)
    k_hat = _build_k(mu_hat, dec_hat)

    f2_errs = []
    w_out = {}
    for c in CATCHMENTS:
        sc = data["s2"][c]
        inc = _deconv_ridge(loads[c], k_hat, lam_reg=lam_reg, deconv_mode=deconv_mode)
        pad = np.full(len(LAGS) - 1, inc[0])
        inc_p = np.concatenate([pad, inc])
        pred_load = np.array([np.sum(inc_p[t:t + len(LAGS)][::-1] * k_hat) for t in range(N_DAYS)])
        pred_c = pred_load / np.power(sc["flow_ratio"], gam_map[c])
        wet = sc["flow_ratio"] > np.quantile(sc["flow_ratio"], 0.72)
        f2_errs.append((np.log(pred_c[wet]) - np.log(sc["c_obs"][wet])) ** 2)
        w_out[c] = float(np.mean(np.sort(inc)[-14:]) * sc["ww_mult_2027"])

    f2_pct = float(100.0 * np.sqrt(np.mean(np.concatenate(f2_errs))))
    return w_out, {"gamma_dil": gam_hat, "mu_k": mu_hat, "dec_k": dec_hat}, f2_pct


def fit_s2_shortcuts(data):
    """Shortcut & over-correction estimators for S2."""
    out = {}

    def _f2_for(gam_v, scale_override=None):
        errs = []
        for c in CATCHMENTS:
            sc = data["s2"][c]
            load_v = sc["c_obs"] * np.power(sc["flow_ratio"], gam_v)
            sm = np.convolve(np.pad(load_v, (3, 3), mode="edge"), np.ones(7) / 7.0, mode="valid")
            pred_c = (sm if scale_override is None else sm * scale_override) / np.power(sc["flow_ratio"], gam_v)
            wet = sc["flow_ratio"] > np.quantile(sc["flow_ratio"], 0.72)
            dry = sc["flow_ratio"] <= np.quantile(sc["flow_ratio"], 0.35)
            dry_m = float(np.mean(np.log(load_v[dry])))
            wet_m = float(np.mean(np.log(load_v[wet])))
            errs.append((wet_m - dry_m) ** 2 + np.mean((np.log(pred_c[wet]) - np.log(sc["c_obs"][wet])) ** 2))
        return float(100.0 * np.sqrt(np.mean(errs)))

    w_dir = {c: float(np.mean(np.sort(data["s2"][c]["c_obs"])[-14:]) * data["s2"][c]["ww_mult_2027"])
             for c in CATCHMENTS}
    out["direct"] = (w_dir, _f2_for(0.0))

    w_lin = {}
    for c in CATCHMENTS:
        sc = data["s2"][c]
        load_lin = sc["c_obs"] * sc["flow_ratio"]
        w_lin[c] = float(np.mean(np.sort(load_lin)[-14:]) * sc["ww_mult_2027"])
    out["linear_flow"] = (w_lin, _f2_for(1.0))

    w_cut = {}
    for c in CATCHMENTS:
        sc = data["s2"][c]
        dry = sc["flow_ratio"] <= np.quantile(sc["flow_ratio"], 0.40)
        w_cut[c] = float(np.mean(np.sort(sc["c_obs"][dry])[-10:]) * sc["ww_mult_2027"])
    out["cutoff"] = (w_cut, _f2_for(0.35))

    w_over = {}
    for c in CATCHMENTS:
        sc = data["s2"][c]
        load_ov = sc["c_obs"] * np.power(sc["flow_ratio"], 2.30)
        w_over[c] = float(np.mean(np.sort(load_ov)[-14:]) * sc["ww_mult_2027"] * 1.40)
    out["over"] = (w_over, _f2_for(2.30))
    return out


def fit_s3_golden(data, loss="linear", robust_trim=0.0, use_kde=False, sub_aliq=None, reg_mode="ols"):
    """Blind linked-standards regression per regional lab on inter-lab transfer aliquots -> calibrate catchment DBS IgG."""
    x_ref = data["aliq_ref"]
    y_obs = data["aliq_obs"]
    idx = np.arange(len(x_ref)) if sub_aliq is None else np.asarray(sub_aliq)

    a_hat, b_hat = np.zeros(3), np.ones(3)
    f3_errs = []
    hi_m = x_ref >= 1.20
    for l_i in range(3):
        xr, yo = x_ref[idx], y_obs[l_i, idx]
        if robust_trim > 0.0:
            k_tr = max(1, int(round(robust_trim * len(xr))))
            xr, yo = xr[k_tr:-k_tr], yo[k_tr:-k_tr]
        if reg_mode == "deming":
            # Orthogonal / Deming regression (lambda = 1)
            mx, my = float(np.mean(xr)), float(np.mean(yo))
            sxx = float(np.var(xr, ddof=1))
            syy = float(np.var(yo, ddof=1))
            sxy = float(np.cov(xr, yo, ddof=1)[0, 1])
            b_v = (syy - sxx + np.sqrt((syy - sxx) ** 2 + 4.0 * sxy * sxy)) / max(1e-9, 2.0 * sxy)
            a_v = my - b_v * mx
            a_hat[l_i], b_hat[l_i] = float(a_v), float(b_v)
        elif reg_mode == "inverse_ols":
            # Direct inverse regression x_ref ~ c0 + c1 * y_lab (standard calibration reversal)
            sol_i = least_squares(lambda par: par[0] + par[1] * yo - xr, x0=[0.0, 1.0], loss=loss, f_scale=0.08)
            c0, c1 = float(sol_i.x[0]), float(sol_i.x[1])
            b_hat[l_i] = 1.0 / max(0.2, c1)
            a_hat[l_i] = -c0 * b_hat[l_i]
        else:
            def _res(par):
                return par[0] + par[1] * xr - yo
            sol = least_squares(_res, x0=[0.0, 1.0], bounds=([-1.0, 0.2], [1.0, 2.5]), loss=loss, f_scale=0.08)
            a_hat[l_i], b_hat[l_i] = float(sol.x[0]), float(sol.x[1])
        x_inv_hi = (y_obs[l_i, hi_m] - a_hat[l_i]) / b_hat[l_i]
        f3_errs.append((x_inv_hi - x_ref[hi_m]) ** 2)
    f3_iu = float(100.0 * np.sqrt(np.mean(np.concatenate(f3_errs))))

    u_out = {}
    for c in CATCHMENTS:
        sc = data["s3"][c]
        l_i = sc["lab_idx"]
        x_cal = (sc["y_lab"] - a_hat[l_i]) / b_hat[l_i]
        if use_kde:
            mu_c = float(np.mean(x_cal))
            sd_c = float(np.std(x_cal, ddof=1))
            pos_share = float(1.0 - _norm_cdf((SERO_CUTOFF_REF - mu_c) / max(0.05, sd_c)))
        else:
            pos_share = float(np.mean(x_cal >= SERO_CUTOFF_REF))
        u_out[c] = pos_share * sc["sero_scale_2027"]

    return u_out, {"a_hat": [float(x) for x in a_hat], "b_hat": [float(x) for x in b_hat]}, f3_iu


def fit_s3_shortcuts(data):
    """Shortcut & over-correction estimators for S3."""
    x_ref = data["aliq_ref"]
    y_obs = data["aliq_obs"]
    hi_m = x_ref >= 1.20
    out = {}

    u_dir = {}
    f3_dir_e = []
    for l_i in range(3):
        f3_dir_e.append((y_obs[l_i, hi_m] - x_ref[hi_m]) ** 2)
    for c in CATCHMENTS:
        sc = data["s3"][c]
        u_dir[c] = float(np.mean(sc["y_lab"] >= SERO_CUTOFF_REF) * sc["sero_scale_2027"])
    out["direct"] = (u_dir, float(100.0 * np.sqrt(np.mean(np.concatenate(f3_dir_e)))))

    a_add = np.array([float(np.mean(y_obs[l_i] - x_ref)) for l_i in range(3)])
    f3_add_e = [(y_obs[l_i, hi_m] - a_add[l_i] - x_ref[hi_m]) ** 2 for l_i in range(3)]
    u_add = {}
    for c in CATCHMENTS:
        sc = data["s3"][c]
        x_c = sc["y_lab"] - a_add[sc["lab_idx"]]
        u_add[c] = float(np.mean(x_c >= SERO_CUTOFF_REF) * sc["sero_scale_2027"])
    out["additive_shift"] = (u_add, float(100.0 * np.sqrt(np.mean(np.concatenate(f3_add_e)))))

    xr_all = np.tile(x_ref, 3)
    yo_all = y_obs.ravel()
    sol_p = least_squares(lambda par: par[0] + par[1] * xr_all - yo_all, x0=[0.0, 1.0])
    ap, bp = float(sol_p.x[0]), float(sol_p.x[1])
    f3_p_e = [((y_obs[l_i, hi_m] - ap) / bp - x_ref[hi_m]) ** 2 for l_i in range(3)]
    u_cut = {}
    for c in CATCHMENTS:
        sc = data["s3"][c]
        x_c = (sc["y_lab"] - ap) / bp
        u_cut[c] = float(np.mean(x_c >= SERO_CUTOFF_REF) * sc["sero_scale_2027"])
    out["cutoff"] = (u_cut, float(100.0 * np.sqrt(np.mean(np.concatenate(f3_p_e)))))

    f3_ov_e = [((y_obs[l_i, hi_m] - 0.14) / 0.54 - x_ref[hi_m]) ** 2 for l_i in range(3)]
    u_over = {}
    for c in CATCHMENTS:
        sc = data["s3"][c]
        x_c = (sc["y_lab"] - 0.14) / 0.54
        u_over[c] = float(np.mean(x_c >= SERO_CUTOFF_REF) * sc["sero_scale_2027"])
    out["over"] = (u_over, float(100.0 * np.sqrt(np.mean(np.concatenate(f3_ov_e)))))
    return out


def assemble(m_map, w_map, u_map):
    """Assemble Standard OSPH-SURV-2027 catchment incidence rates, 3 independent components, and ask figures."""
    members = {c: float(m_map[c] + w_map[c] + u_map[c]) for c in CATCHMENTS}
    c1 = float(sum(POP_W[c] * m_map[c] for c in CATCHMENTS))
    c2 = float(sum(POP_W[c] * w_map[c] for c in CATCHMENTS))
    c3 = float(sum(POP_W[c] * u_map[c] for c in CATCHMENTS))
    reg_tot = float(sum(POP_W[c] * members[c] for c in CATCHMENTS))
    alert_mean = float(np.mean([members[c] for c in ("QUEE-03", "FIOR-07", "CLUT-05")]))
    alert_cases_wk = float(sum(members[c] * (POP_K[c] / 100.0) for c in ("QUEE-03", "FIOR-07", "CLUT-05")))
    tot_cases_wk = float(sum(members[c] * (POP_K[c] / 100.0) for c in CATCHMENTS))
    out = {
        "members": members,
        "C1_clinical_incidence": c1,
        "C2_wastewater_incidence": c2,
        "C3_serology_incidence": c3,
        "A_alert_mean_incidence": alert_mean,
        "A_alert_weekly_cases": alert_cases_wk,
        "A_weekly_community_cases": tot_cases_wk,
        "A_regional_mean_incidence": reg_tot,
    }
    for c in CATCHMENTS:
        out[f"A_{c.replace('-', '_')}"] = members[c]
    return out


def build_spec(seed=SEED):
    data = simulate_world(seed)

    # Truth assembly
    truth_asm = assemble(
        {c: data["s1"][c]["true_m_2027"] for c in CATCHMENTS},
        {c: data["s2"][c]["true_w_2027"] for c in CATCHMENTS},
        {c: data["s3"][c]["true_u_2027"] for c in CATCHMENTS},
    )

    # Blind golden estimators
    m_g, s1_par, f1_g = fit_s1_golden(data)
    w_g, s2_par, f2_g = fit_s2_golden(data)
    u_g, s3_par, f3_g = fit_s3_golden(data)
    gold_asm = assemble(m_g, w_g, u_g)

    # Shortcuts
    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    # 25 estimand-faithful blind estimation variants spanning competitive model families
    rng_v = np.random.default_rng(777)
    sub_al = np.sort(rng_v.choice(len(data["aliq_ref"]), size=30, replace=False))

    m_ps1, _, _ = fit_s1_golden(data, pseudo=0.5)
    m_ps2, _, _ = fit_s1_golden(data, pseudo=2.0)
    m_rg, _, _ = fit_s1_golden(data, use_mle_w=False)
    m_sub1, _, _ = fit_s1_golden(data, sub_strata=[0, 2])
    m_sub2, _, _ = fit_s1_golden(data, sub_strata=[1, 2])

    w_hub, _, _ = fit_s2_golden(data, loss="soft_l1")
    w_cau, _, _ = fit_s2_golden(data, loss="cauchy")
    w_r06, _, _ = fit_s2_golden(data, lam_reg=0.06)
    w_r45, _, _ = fit_s2_golden(data, lam_reg=0.45)
    w_d1, _, _ = fit_s2_golden(data, dil_mode="diff1")
    w_gam, _, _ = fit_s2_golden(data, kernel_family="gamma")
    w_fixk, _, _ = fit_s2_golden(data, smooth_k=False)
    w_pp, _, _ = fit_s2_golden(data, per_plant_dil=True)
    w_d1p, _, _ = fit_s2_golden(data, lam_reg=2.0, deconv_mode="d1")
    w_rl, _, _ = fit_s2_golden(data, deconv_mode="rl20")
    w_d2_d1, _, _ = fit_s2_golden(data, dil_mode="diff2", lam_reg=1.0, deconv_mode="d1")

    u_hub, _, _ = fit_s3_golden(data, loss="soft_l1")
    u_trm, _, _ = fit_s3_golden(data, robust_trim=0.08)
    u_kde, _, _ = fit_s3_golden(data, use_kde=True)
    u_sub, _, _ = fit_s3_golden(data, sub_aliq=sub_al)
    u_dem, _, _ = fit_s3_golden(data, reg_mode="deming")
    u_inv, _, _ = fit_s3_golden(data, reg_mode="inverse_ols")

    variants = [
        assemble(m_ps1, w_g, u_g),
        assemble(m_ps2, w_g, u_g),
        assemble(m_rg, w_g, u_g),
        assemble(m_sub1, w_g, u_g),
        assemble(m_sub2, w_g, u_g),
        assemble(m_g, w_hub, u_g),
        assemble(m_g, w_cau, u_g),
        assemble(m_g, w_r06, u_g),
        assemble(m_g, w_r45, u_g),
        assemble(m_g, w_d1, u_g),
        assemble(m_g, w_gam, u_g),
        assemble(m_g, w_fixk, u_g),
        assemble(m_g, w_g, u_hub),
        assemble(m_g, w_g, u_trm),
        assemble(m_g, w_g, u_kde),
        assemble(m_g, w_g, u_sub),
        assemble(m_g, w_g, u_dem),
        assemble(m_g, w_g, u_inv),
        assemble(m_rg, w_d1, u_dem),
        assemble(m_sub1, w_gam, u_kde),
        assemble(m_g, w_pp, u_g),
        assemble(m_g, w_d1p, u_g),
        assemble(m_g, w_rl, u_g),
        assemble(m_g, w_d2_d1, u_g),
        assemble(m_sub2, w_rl, u_dem),
    ]

    # Hurried choices per stump
    m_hur = s1_sc["pooled_plat"][0]
    w_hur = s2_sc["linear_flow"][0]
    u_hur = s3_sc["additive_shift"][0]

    lattice_asm = {
        "S1": assemble(m_hur, w_g, u_g),
        "S2": assemble(m_g, w_hur, u_g),
        "S3": assemble(m_g, w_g, u_hur),
        "S1+S2": assemble(m_hur, w_hur, u_g),
        "S1+S3": assemble(m_hur, w_g, u_hur),
        "S2+S3": assemble(m_g, w_hur, u_hur),
        "S1+S2+S3": assemble(m_hur, w_hur, u_hur),
    }

    direct_asm = assemble(s1_sc["direct"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    rigorous_asm = lattice_asm["S1+S2+S3"]

    # Generous over-correction, hedge blends, and cutoff routes
    generous_asm = assemble(
        {c: 0.45 * m_g[c] + 0.55 * s1_sc["over"][0][c] for c in CATCHMENTS},
        {c: 0.45 * w_g[c] + 0.55 * s2_sc["over"][0][c] for c in CATCHMENTS},
        {c: 0.45 * u_g[c] + 0.55 * s3_sc["over"][0][c] for c in CATCHMENTS},
    )

    def _hedge(wt):
        return assemble(
            {c: wt * m_g[c] + (1.0 - wt) * s1_sc["direct"][0][c] for c in CATCHMENTS},
            {c: wt * w_g[c] + (1.0 - wt) * s2_sc["direct"][0][c] for c in CATCHMENTS},
            {c: wt * u_g[c] + (1.0 - wt) * s3_sc["direct"][0][c] for c in CATCHMENTS},
        )
    hedge_asm = _hedge(0.35)
    hedge_50_asm = _hedge(0.50)
    hedge_20_asm = _hedge(0.20)

    cutoff_asm = assemble(s1_sc["cutoff"][0], s2_sc["cutoff"][0], s3_sc["cutoff"][0])
    cutoff_alt_asm = assemble(s1_sc["direct"][0], s2_sc["linear_flow"][0], s3_sc["cutoff"][0])

    over_s1 = assemble(s1_sc["over"][0], w_g, u_g)
    over_s2 = assemble(m_g, s2_sc["over"][0], u_g)
    over_s3 = assemble(m_g, w_g, s3_sc["over"][0])

    ofs_s1 = assemble(s1_sc["pooled_plat"][0], w_g, u_g)
    ofs_s2 = assemble(m_g, s2_sc["linear_flow"][0], u_g)
    ofs_s3 = assemble(m_g, w_g, s3_sc["additive_shift"][0])

    def _fal(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    fal_detail = {
        "golden": (1.0, (f1_g, f2_g, f3_g)),
        "direct": (_fal(s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1]),
                   (s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1])),
        "rigorous": (_fal(s1_sc["pooled_plat"][1], s2_sc["linear_flow"][1], s3_sc["additive_shift"][1]),
                     (s1_sc["pooled_plat"][1], s2_sc["linear_flow"][1], s3_sc["additive_shift"][1])),
        "cutoff": (_fal(s1_sc["cutoff"][1], s2_sc["cutoff"][1], s3_sc["cutoff"][1]),
                   (s1_sc["cutoff"][1], s2_sc["cutoff"][1], s3_sc["cutoff"][1])),
        "over_all": (_fal(s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1]),
                     (s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1])),
    }
    fal_rivals = {k: v[0] for k, v in fal_detail.items() if k != "golden"}

    members_spec = {}
    for c in CATCHMENTS:
        members_spec[c] = {
            "lines": list(TIER_LINES),
            "truth": truth_asm["members"][c],
            "golden": gold_asm["members"][c],
            "family": [v["members"][c] for v in variants],
            "routes": {"direct": direct_asm["members"][c], "rigorous": rigorous_asm["members"][c]},
        }

    stumps_spec = {
        "S1": {
            "axis": "who",
            "opens": "QUEE-03",
            "said_out_loud": (
                "Symptomatic clinic swabs come from three imperfect diagnostic platforms with distinct "
                "sensitivity and specificity, requiring Hui-Walter latent-class EM and platform-aware inversion."
            ),
            "steps_left": 4,
            "precedents": ["L22", "L28", "N10"],
            "sides": {"over": over_s1["members"]},
            "one_fact_shortcut": {
                "members": ofs_s1["members"],
                "component": ofs_s1["C1_clinical_incidence"],
            },
        },
        "S2": {
            "axis": "when",
            "opens": "FIOR-07",
            "said_out_loud": (
                "Daily municipal wastewater viral RNA convolves incident shedding across a multi-day biological "
                "shedding kernel under nonlinear storm-water inflow dilution, requiring inflow-exponent estimation "
                "and regularized shedding deconvolution."
            ),
            "steps_left": 4,
            "precedents": ["L08", "L22", "L38"],
            "sides": {"over": over_s2["members"]},
            "one_fact_shortcut": {
                "members": ofs_s2["members"],
                "component": ofs_s2["C2_wastewater_incidence"],
            },
        },
        "S3": {
            "axis": "against",
            "opens": "CLUT-05",
            "said_out_loud": (
                "Regional DBS IgG serology laboratories exhibit both additive offset and multiplicative scale "
                "drift against the national reference standard, requiring affine inter-lab transfer-aliquot calibration."
            ),
            "steps_left": 4,
            "precedents": ["N33", "L09", "N02"],
            "sides": {"over": over_s3["members"]},
            "one_fact_shortcut": {
                "members": ofs_s3["members"],
                "component": ofs_s3["C3_serology_incidence"],
            },
        },
    }

    lattice_spec = {k: v["members"] for k, v in lattice_asm.items()}
    run_routes_spec = {
        "generous": generous_asm["members"],
        "calibrated": {
            "none": (
                "No shipped file observes gold-standard clinical swab diagnoses, true daily subclinical "
                "shedding incidence, or national-reference IgG titers on catchment residents; forcing rests "
                "on native-unit 2026 falsification checks F1 to F3."
            )
        },
        "hedge": hedge_asm["members"],
        "hedge:50_50": hedge_50_asm["members"],
        "hedge:20_80": hedge_20_asm["members"],
        "cutoff": cutoff_asm["members"],
        "cutoff:dir_lin": cutoff_alt_asm["members"],
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d = {
            "id": fid, "block": block, "sentence": sentence or fid,
            "golden": gold_asm[fid],
            "family": [v[fid] for v in variants],
            "lattice": {k: lattice_asm[k][fid] for k in lattice_asm},
            "routes": {
                "rigorous": rigorous_asm[fid], "generous": generous_asm[fid],
                "hedge": hedge_asm[fid], "hedge:50_50": hedge_50_asm[fid], "hedge:20_80": hedge_20_asm[fid],
                "cutoff": cutoff_asm[fid], "cutoff:dir_lin": cutoff_alt_asm[fid],
            },
        }
        if ecf is not None:
            d["ecf"] = ecf
        return d

    figures_spec = [
        _nm("C1_clinical_incidence", "component"),
        _nm("C2_wastewater_incidence", "component"),
        _nm("C3_serology_incidence", "component"),
    ]
    for c in CATCHMENTS:
        figures_spec.append({"id": f"A_{c.replace('-', '_')}", "block": "ask", "member": c, "ecf": False})
    figures_spec.append(_nm("A_alert_mean_incidence", "ask", "Ask2_alert", ecf=False))
    figures_spec.append(_nm("A_weekly_community_cases", "ask", "Ask2_cases", ecf=False))
    figures_spec.append(_nm("A_regional_mean_incidence", "ask", "Ask2_reg", ecf=True))

    spec = {
        "task": "ag_task3",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_spec,
        "falsification": {
            "check": (
                "Three native-unit 2026 surveillance falsification checks (zero 2027 target observed): "
                "F1 tripartite paired-swab 8-cell joint concordance RMSE (pp); "
                "F2 wet-weather daily wastewater log-concentration consistency RMSE (%); "
                "F3 high-titer inter-laboratory transfer-aliquot calibration RMSE (IU/mL x 100)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": fal_rivals,
        },
        "run_routes": run_routes_spec,
        "figures": figures_spec,
    }

    diag = {
        "data": data, "truth_asm": truth_asm, "gold_asm": gold_asm,
        "direct_asm": direct_asm, "rigorous_asm": rigorous_asm,
        "generous_asm": generous_asm, "hedge_asm": hedge_asm, "cutoff_asm": cutoff_asm,
        "lattice_asm": lattice_asm, "over": {"S1": over_s1, "S2": over_s2, "S3": over_s3},
        "ofs": {"S1": ofs_s1, "S2": ofs_s2, "S3": ofs_s3},
        "m_g": m_g, "w_g": w_g, "u_g": u_g,
        "fal_detail": fal_detail, "variants": variants,
    }
    return spec, diag


if __name__ == "__main__":
    spec, diag = build_spec(SEED)
    g, t, dr, rg = diag["gold_asm"], diag["truth_asm"], diag["direct_asm"], diag["rigorous_asm"]
    print(f"=== ag_task3 Core Diagnostic (Seed {SEED}) ===")
    print(f"{'Catch':8s} {'Truth':>6s} {'Gold':>6s} {'Clin':>6s} {'WW':>6s} {'Sero':>6s} | {'Dir':>6s} {'Rig':>6s} {'Gen':>6s} {'Cut':>6s}")
    for c in CATCHMENTS:
        print(
            f"{c:8s} {t['members'][c]:6.1f} {g['members'][c]:6.1f} "
            f"{diag['m_g'][c]:6.1f} {diag['w_g'][c]:6.1f} {diag['u_g'][c]:6.1f} | "
            f"{dr['members'][c]:6.1f} {rg['members'][c]:6.1f} "
            f"{diag['generous_asm']['members'][c]:6.1f} {diag['cutoff_asm']['members'][c]:6.1f}"
        )
    print("Falsification:")
    for k, (sc, parts) in diag["fal_detail"].items():
        print(f"  {k:10s}: {sc:6.2f}x  (F1={parts[0]:.2f}, F2={parts[1]:.2f}, F3={parts[2]:.2f})")
    for s in ("S1", "S2", "S3"):
        print(f"  OFS_{s}:  " + " ".join(f"{c}={diag['ofs'][s]['members'][c]:.1f}" for c in CATCHMENTS))
        print(f"  OVER_{s}: " + " ".join(f"{c}={diag['over'][s]['members'][c]:.1f}" for c in CATCHMENTS))
    sys.exit(corelib.run(spec))
