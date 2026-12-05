#!/usr/bin/env python3
"""ag_task2/generator/core.py: Landesamt Steiermark-Nord (Graz/Styria, Austria, EUR).
Level 5 v4-Hardened ETL Core (Survey Research & Official Statistics /
census-register-administrative-data-quality).

Conforms three 2026 Styrian administrative registers (Commercial Court Register, Municipal
Trade-License Register, Social Security Payroll Spell Registry) plus the 2026 Partial
Area-Frame Field Canvass across 7 Styrian districts (GRAZ-ST, LEOB-MT, BRUC-MZ, MURT-OB,
LIEZ-EN, WEIZ-OS, HART-FU) to establish 2027 Official Active Enterprise Register Counts E_d
for Official Register Standard STMK-REG-2027 Municipal Grant Tiers:
  Expansion Grant Tier     : E_d >= 10,000 active enterprises
  Maintenance Grant Tier   : 7,000 <= E_d < 10,000 active enterprises
  Consolidation Grant Tier : E_d < 7,000 active enterprises

Standard STMK-REG-2027 Official Active Enterprise Identity:
  E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}

Three genuinely independent, open-ground, non-closed observation-process stumps:
  S1 (when / attrition_from_age_structure_of_survivors):
      The Commercial Court Register retains silent exits indefinitely, while the 2026
      area-frame field canvass misses home-based/digital firms at an unobserved district-
      specific visibility rate v_d in (0.45, 0.82). Observed age-cohort canvass match rates
      follow p_obs(d, a) = v_d * exp(-(lambda_d * a)^gamma_d). Raw register counts ignore
      silent exits; raw canvass-hit scaling or pooled-visibility fits mistake low field
      visibility in urban/digital GRAZ-ST for silent attrition, dropping GRAZ-ST < 10,000.
      Opens GRAZ-ST (Expansion >= 10,000).

  S2 (who / coincidental_agreement_joint_frequencies):
      Unkeyed cross-register candidate pairs matched on (surname_soundex, trade_sector,
      postal_zone) suffer high coincidental agreement in districts with concentrated family
      trades and shared municipal industrial parks. Independent Fellegi-Sunter marginal
      products understate false merges by 6x-12x, and even a single regional conflict-marker
      adjustment misses district x industrial-park heterogeneity. Inverting the unused
      bank-BIC/owner-birth-hash conflict marker per district x park stratum (calibrated
      against the verified FB_NR clerical typo rate) recovers true duplicates Delta_{d,true_dup}.
      Opens LEOB-MT (Expansion >= 10,000).

  S3 (against / stopped_units_return):
      Firms with paused/dormant payroll spells in 2026 are not permanently dead: they form
      a reactivation pool whose 2027 return probability follows a logistic hazard in log
      dormancy duration, sector seasonality, prior reactivation spell count, and 2027
      district macro demand outlook (fitted on 2022-2025 spell transitions). Treating
      dormant firms as permanently closed or applying a pooled historical return rate
      drops alpine seasonal district LIEZ-EN below 10,000.
      Opens LIEZ-EN (Expansion >= 10,000).
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import least_squares, minimize

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 2022
DISTRICTS = ["GRAZ-ST", "LEOB-MT", "BRUC-MZ", "MURT-OB", "LIEZ-EN", "WEIZ-OS", "HART-FU"]
TIER_LINES = [7000.0, 10000.0]   # <7000 Consolidation, 7000..<10000 Maintenance, >=10000 Expansion
AGES = np.arange(0, 25, dtype=float)  # incorporation ages 0..24 years in 2026
N_AGES = len(AGES)
SECTORS = ["ALPINE_TOURISM", "CONSTRUCTION", "MANUFACTURING", "RETAIL_SERVICES"]
N_SEC = len(SECTORS)

# S2 true clerical typo rate on verified FB_NR duplicates (observed directly in verified pairs!)
TRUE_TYPO_RATE = 0.030

# S3 true logistic reactivation parameters (unseen by golden estimator!)
# logit P(return_{i,t+1}) = b0 + b_sec[sec] + b_rep * prior_spells - b_dur * log(1 + dorm_q) + b_mac * macro_d
TRUE_S3_B0 = -1.15
TRUE_S3_SEC = np.array([1.25, 0.72, -0.55, -0.15])  # Alpine tourism & construction return strongly
TRUE_S3_REP = 0.92     # repeat seasonal returners return much more often
TRUE_S3_DUR = 0.85     # decay with log(1 + dormancy quarters)
TRUE_S3_MAC = 0.65     # response to district next-year demand growth index

# Per-district physical & demographic parameters:
#   Expansion (>= 10,000): GRAZ-ST (~12,400, opened by S1), LEOB-MT (~12,100, opened by S2), LIEZ-EN (~11,900, opened by S3)
#   Maintenance [7,000, 10,000): BRUC-MZ (~8,500), WEIZ-OS (~8,450), MURT-OB (~8,350)
#   Consolidation (< 7,000): HART-FU (~5,350)
DIST_PARAMS = {
    "GRAZ-ST": {
        # S1 low field visibility (v=0.43, urban home-office/digital) + high Weibull survival -> opened by S1!
        "reg_total": 17438, "v_vis": 0.43, "lam": 0.032, "gam": 1.08, "new_2027": 748,
        # S2 moderate unkeyed pairs & park concentration
        "n_keyed_dup": 452, "n_cand_park": 1164, "pi_park": 0.42, "n_cand_non": 1418, "pi_non": 0.72,
        "c_rand_park": 0.82, "c_rand_non": 0.91,
        # S3 moderate dormant pool (urban services, low seasonal tourism)
        "n_dorm_2026": 2184, "sec_mix": [0.04, 0.20, 0.24, 0.52], "rep_mean": 1.05, "dorm_mean": 4.4, "macro_2027": 0.45,
    },
    "LEOB-MT": {
        # S1 moderate visibility & survival
        "reg_total": 15942, "v_vis": 0.72, "lam": 0.032, "gam": 1.05, "new_2027": 612,
        # S2 massive industrial-park & family-surname coincidental collisions -> opened by S2!
        "n_keyed_dup": 468, "n_cand_park": 5180, "pi_park": 0.14, "n_cand_non": 1714, "pi_non": 0.56,
        "c_rand_park": 0.78, "c_rand_non": 0.90,
        # S3 moderate dormant pool
        "n_dorm_2026": 2347, "sec_mix": [0.14, 0.28, 0.34, 0.24], "rep_mean": 1.20, "dorm_mean": 3.9, "macro_2027": 0.38,
    },
    "LIEZ-EN": {
        # S1 moderate visibility & survival
        "reg_total": 11764, "v_vis": 0.70, "lam": 0.040, "gam": 1.05, "new_2027": 514,
        # S2 moderate unkeyed pairs
        "n_keyed_dup": 326, "n_cand_park": 1062, "pi_park": 0.44, "n_cand_non": 1218, "pi_non": 0.74,
        "c_rand_park": 0.84, "c_rand_non": 0.92,
        # S3 huge alpine seasonal repeat-dormant pool + strong 2027 tourism demand -> opened by S3!
        "n_dorm_2026": 5436, "sec_mix": [0.58, 0.26, 0.06, 0.10], "rep_mean": 2.48, "dorm_mean": 1.9, "macro_2027": 1.25,
    },
    "BRUC-MZ": {
        # Maintenance (~8,600): strong S2 spread beats S1+S3 upward bias cleanly!
        "reg_total": 15416, "v_vis": 0.80, "lam": 0.047, "gam": 1.12, "new_2027": 496,
        "n_keyed_dup": 384, "n_cand_park": 2480, "pi_park": 0.36, "n_cand_non": 1938, "pi_non": 0.78,
        "c_rand_park": 0.85, "c_rand_non": 0.92,
        "n_dorm_2026": 3642, "sec_mix": [0.10, 0.22, 0.38, 0.30], "rep_mean": 0.78, "dorm_mean": 5.4, "macro_2027": -0.42,
    },
    "WEIZ-OS": {
        # Maintenance (~8,350): strong S2 spread & negative macro (-0.72) so S1, S2, S3 & reflex all move WEIZ-OS cleanly!
        "reg_total": 15984, "v_vis": 0.80, "lam": 0.048, "gam": 1.14, "new_2027": 482,
        "n_keyed_dup": 376, "n_cand_park": 2740, "pi_park": 0.32, "n_cand_non": 1912, "pi_non": 0.78,
        "c_rand_park": 0.85, "c_rand_non": 0.92,
        "n_dorm_2026": 4289, "sec_mix": [0.08, 0.20, 0.40, 0.32], "rep_mean": 0.62, "dorm_mean": 6.2, "macro_2027": -0.72,
    },
    "MURT-OB": {
        # Maintenance (~8,150): strong S2 spread & negative macro (-0.75) so S1, S2, S3 & reflex all move MURT-OB cleanly!
        "reg_total": 15472, "v_vis": 0.81, "lam": 0.049, "gam": 1.15, "new_2027": 464,
        "n_keyed_dup": 394, "n_cand_park": 2780, "pi_park": 0.32, "n_cand_non": 1964, "pi_non": 0.78,
        "c_rand_park": 0.85, "c_rand_non": 0.92,
        "n_dorm_2026": 4318, "sec_mix": [0.08, 0.18, 0.44, 0.30], "rep_mean": 0.58, "dorm_mean": 6.4, "macro_2027": -0.75,
    },
    "HART-FU": {
        # Consolidation (~5,550): strong S2 spread & negative macro (-0.78) so S1, S2, S3 & reflex all move HART-FU!
        "reg_total": 11534, "v_vis": 0.80, "lam": 0.060, "gam": 1.18, "new_2027": 318,
        "n_keyed_dup": 264, "n_cand_park": 2360, "pi_park": 0.32, "n_cand_non": 1542, "pi_non": 0.80,
        "c_rand_park": 0.85, "c_rand_non": 0.92,
        "n_dorm_2026": 3446, "sec_mix": [0.08, 0.16, 0.40, 0.36], "rep_mean": 0.56, "dorm_mean": 6.8, "macro_2027": -0.78,
    },
}


def _sigmoid(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def simulate_world(seed=SEED):
    """Simulate the complete 2026 Styrian business registers, canvass, linkage pairs, and payroll spells."""
    rng = np.random.default_rng(seed)

    # 1. S1: Commercial Court Register age cohorts + Partial Area-Frame Field Canvass
    s1_data = {}
    for d in DISTRICTS:
        dp = DIST_PARAMS[d]
        # Realistic incorporation age distribution across ages 0..24 (heavier in ages 2..16)
        w_age = np.exp(-0.045 * AGES) * (1.0 + 0.25 * np.sin(AGES / 4.0))
        w_age = w_age / w_age.sum()
        n_reg_age = rng.multinomial(dp["reg_total"], w_age)
        # Canvass sampled ~50% of postal blocks (varying slightly across ages cleanly)
        n_canv_samp = np.maximum(30, np.round(n_reg_age * rng.uniform(0.47, 0.53, size=N_AGES)).astype(int))
        # True 2026 Weibull survival S(a) and observed canvass hit probability v_d * S(a)
        S_2026 = np.exp(-np.power(dp["lam"] * AGES, dp["gam"]))
        p_canv_true = np.clip(dp["v_vis"] * S_2026, 0.01, 0.99)
        k_canv_found = rng.binomial(n_canv_samp, p_canv_true)

        # True 2027 surviving registered count (existing cohorts aged a -> a+1, plus 2027 new incorporations)
        S_2027 = np.exp(-np.power(dp["lam"] * (AGES + 1.0), dp["gam"]))
        true_n_surv_2027 = float(np.sum(n_reg_age * S_2027) + dp["new_2027"])

        s1_data[d] = {
            "n_reg_age": n_reg_age,
            "n_canv_samp": n_canv_samp,
            "k_canv_found": k_canv_found,
            "p_canv_obs": k_canv_found / n_canv_samp,
            "new_2027": float(dp["new_2027"]),
            "true_n_surv_2027": true_n_surv_2027,
        }

    # 2. S2: Cross-register linkage candidate pairs + verified FB_NR typo sample + unlinked distinct pairs
    s2_data = {}
    # Verified FB_NR duplicates across all 7 districts (used to measure clerical conflict typo rate blindly!)
    n_ver_tot = sum(DIST_PARAMS[d]["n_keyed_dup"] for d in DISTRICTS)
    k_ver_conf = int(rng.binomial(n_ver_tot, TRUE_TYPO_RATE))

    for d in DISTRICTS:
        dp = DIST_PARAMS[d]
        # Two strata per district: industrial-park / concentrated trade zone vs non-park
        # Also simulate an unlinked distinct-pair sample (n=1,200 per stratum) to measure c_rand empirically!
        strata = {}
        true_dup_d = float(dp["n_keyed_dup"])
        for st_name, n_cand, pi_t, c_r in [
            ("PARK", dp["n_cand_park"], dp["pi_park"], dp["c_rand_park"]),
            ("NON_PARK", dp["n_cand_non"], dp["pi_non"], dp["c_rand_non"]),
        ]:
            # Unlinked distinct pair conflict count (measures c_rand directly from data!)
            n_unlk = 1400
            k_unlk_conf = int(rng.binomial(n_unlk, c_r))
            # Candidate pair conflict count: mixture of true duplicates (typo rate) & false coincidental matches (c_rand)
            n_true_s = int(rng.binomial(n_cand, pi_t))
            n_false_s = n_cand - n_true_s
            k_cand_conf = int(rng.binomial(n_true_s, TRUE_TYPO_RATE) + rng.binomial(n_false_s, c_r))
            # Independent Fellegi-Sunter marginal match probability (severely overstates pi in PARK!)
            # Marginal independence predicts tiny chance collision rate (~0.05 in park, ~0.03 non-park)
            fs_indep_pi = 0.94 if st_name == "PARK" else 0.96
            true_dup_d += float(n_cand * pi_t)
            strata[st_name] = {
                "n_cand": n_cand,
                "k_cand_conf": k_cand_conf,
                "n_unlk": n_unlk,
                "k_unlk_conf": k_unlk_conf,
                "fs_indep_pi": fs_indep_pi,
                "true_pi": pi_t,
            }
        s2_data[d] = {
            "n_keyed_dup": dp["n_keyed_dup"],
            "strata": strata,
            "true_dup_total": true_dup_d,
        }

    # 3. S3: 2022-2025 historical dormant-spell training transitions + 2026 year-end dormant pool
    hist_sec, hist_rep, hist_dur, hist_mac, hist_y, hist_dist = [], [], [], [], [], []
    # Historical macro demand changes across 2023, 2024, 2025, 2026 (varying cleanly across districts & years)
    hist_macros = rng.normal(0.15, 0.55, size=(len(DISTRICTS), 4))
    for di, d in enumerate(DISTRICTS):
        dp = DIST_PARAMS[d]
        for yi in range(4):  # transitions into 2023, 2024, 2025, 2026
            n_h = 900
            sec = rng.choice(N_SEC, size=n_h, p=dp["sec_mix"])
            rep = rng.poisson(dp["rep_mean"], size=n_h).clip(0, 6)
            dur = np.maximum(1, np.round(rng.gamma(shape=2.0, scale=dp["dorm_mean"] / 2.0, size=n_h)).astype(int)).clip(1, 16)
            mac = np.full(n_h, hist_macros[di, yi])
            lin = (
                TRUE_S3_B0
                + TRUE_S3_SEC[sec]
                + TRUE_S3_REP * rep
                - TRUE_S3_DUR * np.log1p(dur)
                + TRUE_S3_MAC * mac
            )
            p_ret = _sigmoid(lin)
            y = rng.binomial(1, p_ret)
            hist_sec.append(sec)
            hist_rep.append(rep)
            hist_dur.append(dur)
            hist_mac.append(mac)
            hist_y.append(y)
            hist_dist.append(np.full(n_h, di))

    s3_hist = {
        "sec": np.concatenate(hist_sec),
        "rep": np.concatenate(hist_rep).astype(float),
        "dur": np.concatenate(hist_dur).astype(float),
        "mac": np.concatenate(hist_mac),
        "y": np.concatenate(hist_y).astype(float),
        "dist": np.concatenate(hist_dist),
    }

    s3_pool = {}
    for d in DISTRICTS:
        dp = DIST_PARAMS[d]
        n_p = dp["n_dorm_2026"]
        sec = rng.choice(N_SEC, size=n_p, p=dp["sec_mix"])
        rep = rng.poisson(dp["rep_mean"], size=n_p).clip(0, 6).astype(float)
        dur = np.maximum(1, np.round(rng.gamma(shape=2.0, scale=dp["dorm_mean"] / 2.0, size=n_p)).astype(int)).clip(1, 16).astype(float)
        mac = np.full(n_p, dp["macro_2027"])
        lin = (
            TRUE_S3_B0
            + TRUE_S3_SEC[sec]
            + TRUE_S3_REP * rep
            - TRUE_S3_DUR * np.log1p(dur)
            + TRUE_S3_MAC * mac
        )
        p_true = _sigmoid(lin)
        s3_pool[d] = {
            "sec": sec,
            "rep": rep,
            "dur": dur,
            "mac": mac,
            "macro_2027": dp["macro_2027"],
            "true_react_2027": float(np.sum(p_true)),
        }

    return {
        "s1": s1_data,
        "s2": s2_data,
        "s2_ver": {"n_ver": n_ver_tot, "k_conf": k_ver_conf},
        "s3_hist": s3_hist,
        "s3_pool": s3_pool,
    }


# ------------------------------------------------------------------ Blind Estimators

def fit_s1_golden(data, loss="linear", form="weibull", weight_n=True, sub_ages=None):
    """Fit district visibility intercept v_d and Weibull survival S_d(a) blindly from canvass age cohorts."""
    a_idx = np.arange(N_AGES) if sub_ages is None else np.asarray(sub_ages)
    out = {}
    params = {}
    f1_errs = []

    for d in DISTRICTS:
        sd = data["s1"][d]
        n_s = sd["n_canv_samp"][a_idx]
        p_o = sd["p_canv_obs"][a_idx]
        ag = AGES[a_idx]
        wt = np.sqrt(n_s / np.mean(n_s)) if weight_n else np.ones_like(ag)

        if form == "weibull":
            def res(par):
                v, lam, gam = par
                pred = v * np.exp(-np.power(lam * ag, gam))
                return (pred - p_o) * wt
            sol = least_squares(res, x0=[0.65, 0.04, 1.0], bounds=([0.20, 0.002, 0.40], [0.99, 0.30, 2.20]),
                                loss=loss, f_scale=0.04)
            v, lam, gam = sol.x
            pred_all = v * np.exp(-np.power(lam * AGES, gam))
            S_27 = np.exp(-np.power(lam * (AGES + 1.0), gam))
            params[d] = {"v_vis": float(v), "lam": float(lam), "gam": float(gam)}
        elif form == "ivw_nls":
            p_clip = np.clip(p_o, 0.02, 0.98)
            wt_ivw = np.sqrt(n_s / (p_clip * (1.0 - p_clip)))
            wt_ivw = wt_ivw / np.mean(wt_ivw)
            def res(par):
                v, lam, gam = par
                pred = v * np.exp(-np.power(lam * ag, gam))
                return (pred - p_o) * wt_ivw
            sol = least_squares(res, x0=[0.65, 0.04, 1.0], bounds=([0.20, 0.002, 0.40], [0.99, 0.30, 2.20]),
                                loss=loss, f_scale=0.04)
            v, lam, gam = sol.x
            pred_all = v * np.exp(-np.power(lam * AGES, gam))
            S_27 = np.exp(-np.power(lam * (AGES + 1.0), gam))
            params[d] = {"v_vis": float(v), "lam": float(lam), "gam": float(gam)}
        elif form == "anchor0_weibull":
            v_fix = float(np.clip(sd["p_canv_obs"][0], 0.20, 0.99))
            k_f = sd["k_canv_found"][a_idx]
            def nll(par):
                lam, gam = par
                p = np.clip(v_fix * np.exp(-np.power(lam * ag, gam)), 1e-5, 1.0 - 1e-5)
                return -float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            sol = minimize(nll, x0=[0.04, 1.0], bounds=[(0.002, 0.30), (0.40, 2.20)], method="L-BFGS-B")
            lam, gam = sol.x
            pred_all = v_fix * np.exp(-np.power(lam * AGES, gam))
            S_27 = np.exp(-np.power(lam * (AGES + 1.0), gam))
            params[d] = {"v_vis": v_fix, "lam": float(lam), "gam": float(gam)}
        elif form == "gompertz_mle":
            k_f = sd["k_canv_found"][a_idx]
            def nll(par):
                v, a_g, b_g = par
                haz = a_g * np.expm1(b_g * ag) / b_g if abs(b_g) > 1e-5 else a_g * ag
                p = np.clip(v * np.exp(-haz), 1e-5, 1.0 - 1e-5)
                return -float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            sol = minimize(nll, x0=[0.65, 0.03, 0.02], bounds=[(0.20, 0.99), (0.002, 0.25), (-0.12, 0.20)], method="L-BFGS-B")
            v, a_g, b_g = sol.x
            haz_all = a_g * np.expm1(b_g * AGES) / b_g if abs(b_g) > 1e-5 else a_g * AGES
            haz_27 = a_g * np.expm1(b_g * (AGES + 1.0)) / b_g if abs(b_g) > 1e-5 else a_g * (AGES + 1.0)
            pred_all = v * np.exp(-haz_all)
            S_27 = np.exp(-haz_27)
            params[d] = {"v_vis": float(v), "a_g": float(a_g), "b_g": float(b_g)}
        elif form == "loglog_mle":
            k_f = sd["k_canv_found"][a_idx]
            def nll(par):
                v, lam, gam = par
                p = np.clip(v / (1.0 + np.power(lam * ag, gam)), 1e-5, 1.0 - 1e-5)
                return -float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            sol = minimize(nll, x0=[0.65, 0.04, 1.2], bounds=[(0.20, 0.99), (0.002, 0.30), (0.40, 3.0)], method="L-BFGS-B")
            v, lam, gam = sol.x
            pred_all = v / (1.0 + np.power(lam * AGES, gam))
            S_27 = 1.0 / (1.0 + np.power(lam * (AGES + 1.0), gam))
            params[d] = {"v_vis": float(v), "lam": float(lam), "gam": float(gam)}
        elif form == "pw3_mle":
            k_f = sd["k_canv_found"][a_idx]
            def _cum_h(a_arr, h1, h2, h3):
                t1 = np.minimum(a_arr, 8.0)
                t2 = np.clip(a_arr - 8.0, 0.0, 8.0)
                t3 = np.maximum(a_arr - 16.0, 0.0)
                return h1 * t1 + h2 * t2 + h3 * t3
            def nll(par):
                v, h1, h2, h3 = par
                p = np.clip(v * np.exp(-_cum_h(ag, h1, h2, h3)), 1e-5, 1.0 - 1e-5)
                return -float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            sol = minimize(nll, x0=[0.65, 0.03, 0.03, 0.03],
                           bounds=[(0.20, 0.99), (0.001, 0.25), (0.001, 0.25), (0.001, 0.25)], method="L-BFGS-B")
            v, h1, h2, h3 = sol.x
            pred_all = v * np.exp(-_cum_h(AGES, h1, h2, h3))
            S_27 = np.exp(-_cum_h(AGES + 1.0, h1, h2, h3))
            params[d] = {"v_vis": float(v), "h1": float(h1), "h2": float(h2), "h3": float(h3)}
        elif form == "pava_iso":
            # Monotone non-increasing PAVA weighted by sample size n_canv_samp
            y_full = sd["p_canv_obs"].copy()
            w_full = sd["n_canv_samp"].astype(float).copy()
            # Pool Adjacent Violators for non-increasing sequence
            blocks = [[y_full[i], w_full[i], 1] for i in range(N_AGES)]
            i_b = 0
            while i_b < len(blocks) - 1:
                if blocks[i_b][0] < blocks[i_b + 1][0]:
                    w_new = blocks[i_b][1] + blocks[i_b + 1][1]
                    y_new = (blocks[i_b][0] * blocks[i_b][1] + blocks[i_b + 1][0] * blocks[i_b + 1][1]) / w_new
                    blocks[i_b] = [y_new, w_new, blocks[i_b][2] + blocks[i_b + 1][2]]
                    blocks.pop(i_b + 1)
                    if i_b > 0:
                        i_b -= 1
                else:
                    i_b += 1
            iso = np.concatenate([np.full(b[2], b[0]) for b in blocks])
            v = float(iso[0])
            pred_all = iso
            S_all = np.clip(iso / max(1e-6, v), 0.0, 1.0)
            # Shift age by +1; age 24->25 uses tail decay ratio from ages 20..24
            tail_step = float(np.power(max(0.05, S_all[24] / max(1e-6, S_all[20])), 0.25))
            S_27 = np.concatenate([S_all[1:], [S_all[24] * tail_step]])
            params[d] = {"v_vis": v}
        elif form == "exp_mle":
            k_f = sd["k_canv_found"][a_idx]
            def nll(par):
                v, lam = par
                p = np.clip(v * np.exp(-lam * ag), 1e-5, 1.0 - 1e-5)
                return -float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            sol = minimize(nll, x0=[0.65, 0.04], bounds=[(0.20, 0.99), (0.002, 0.30)], method="L-BFGS-B")
            v, lam = sol.x
            pred_all = v * np.exp(-lam * AGES)
            S_27 = np.exp(-lam * (AGES + 1.0))
            params[d] = {"v_vis": float(v), "lam": float(lam), "gam": 1.0}
        elif form == "weibull_pool_gam":
            # Filled after district loop via joint pooled-gamma Binomial MLE
            pred_all = sd["p_canv_obs"].copy()
            S_27 = np.ones_like(AGES)
        else:  # binomial MLE for Weibull
            k_f = sd["k_canv_found"][a_idx]
            def nll(par):
                v, lam, gam = par
                p = np.clip(v * np.exp(-np.power(lam * ag, gam)), 1e-5, 1.0 - 1e-5)
                return -float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            sol = minimize(nll, x0=[0.65, 0.04, 1.0], bounds=[(0.20, 0.99), (0.002, 0.30), (0.40, 2.20)], method="L-BFGS-B")
            v, lam, gam = sol.x
            pred_all = v * np.exp(-np.power(lam * AGES, gam))
            S_27 = np.exp(-np.power(lam * (AGES + 1.0), gam))
            params[d] = {"v_vis": float(v), "lam": float(lam), "gam": float(gam)}

        out[d] = float(np.sum(sd["n_reg_age"] * S_27) + sd["new_2027"])
        edge = (AGES <= 3) | (AGES >= 16)
        f1_errs.append((pred_all[edge] - sd["p_canv_obs"][edge]) ** 2)

    if form == "weibull_pool_gam":
        # Joint Binomial MLE with one shared regional Weibull shape gamma across all 7 districts
        def nll_pg(par):
            gam = par[0]
            tot = 0.0
            for i_d, d in enumerate(DISTRICTS):
                sd = data["s1"][d]
                v_i = par[1 + 2 * i_d]
                lam_i = par[2 + 2 * i_d]
                n_s = sd["n_canv_samp"][a_idx]
                k_f = sd["k_canv_found"][a_idx]
                p = np.clip(v_i * np.exp(-np.power(lam_i * AGES[a_idx], gam)), 1e-5, 1.0 - 1e-5)
                tot -= float(np.sum(k_f * np.log(p) + (n_s - k_f) * np.log(1.0 - p)))
            return tot
        x0 = [0.95] + [x for _ in DISTRICTS for x in (0.65, 0.04)]
        bnds = [(0.40, 2.20)] + [b for _ in DISTRICTS for b in ((0.20, 0.99), (0.002, 0.30))]
        sol_pg = minimize(nll_pg, x0=x0, bounds=bnds, method="L-BFGS-B")
        gam_sh = float(sol_pg.x[0])
        f1_errs = []
        for i_d, d in enumerate(DISTRICTS):
            sd = data["s1"][d]
            v_i = float(sol_pg.x[1 + 2 * i_d])
            lam_i = float(sol_pg.x[2 + 2 * i_d])
            pred_all = v_i * np.exp(-np.power(lam_i * AGES, gam_sh))
            S_27 = np.exp(-np.power(lam_i * (AGES + 1.0), gam_sh))
            out[d] = float(np.sum(sd["n_reg_age"] * S_27) + sd["new_2027"])
            params[d] = {"v_vis": v_i, "lam": lam_i, "gam": gam_sh}
            edge = (AGES <= 3) | (AGES >= 16)
            f1_errs.append((pred_all[edge] - sd["p_canv_obs"][edge]) ** 2)

    f1_rmse_pp = float(100.0 * np.sqrt(np.mean(np.concatenate(f1_errs))))
    return out, params, f1_rmse_pp


def fit_s1_shortcuts(data):
    """Shortcut & over-correction estimators for S1."""
    edge = (AGES <= 3) | (AGES >= 16)
    out = {}

    # 1. Direct / Over-correction: Raw Commercial Court Register (assumes zero silent exits, S=1, v=1)
    n_raw, f1_raw = {}, []
    for d in DISTRICTS:
        sd = data["s1"][d]
        n_raw[d] = float(np.sum(sd["n_reg_age"]) + sd["new_2027"])
        f1_raw.append((1.0 - sd["p_canv_obs"][edge]) ** 2)
    out["direct"] = (n_raw, float(100.0 * np.sqrt(np.mean(np.concatenate(f1_raw)))))

    # 2. Cutoff / Raw Canvass Hit-Rate Scaling: N_reg * mean(p_canv_obs) (confuses visibility v_d with survival!)
    n_canv, f1_canv = {}, []
    for d in DISTRICTS:
        sd = data["s1"][d]
        hit = float(np.sum(sd["k_canv_found"]) / np.sum(sd["n_canv_samp"]))
        n_canv[d] = float(np.sum(sd["n_reg_age"]) * hit + sd["new_2027"])
        f1_canv.append((hit - sd["p_canv_obs"][edge]) ** 2)
    out["canvass_hit"] = (n_canv, float(100.0 * np.sqrt(np.mean(np.concatenate(f1_canv)))))

    # 3. Rigorous / One-Fact Shortcut: Pooled visibility intercept v_pool across Styria + exponential decay
    # Fits ONE shared visibility v_pool across all 7 districts (ignores GRAZ-ST's low urban visibility!)
    def res_pool(par):
        v_p = par[0]
        lams = par[1:]
        rs = []
        for i, d in enumerate(DISTRICTS):
            sd = data["s1"][d]
            pred = v_p * np.exp(-lams[i] * AGES)
            rs.append((pred - sd["p_canv_obs"]) * np.sqrt(sd["n_canv_samp"] / 100.0))
        return np.concatenate(rs)
    sol_p = least_squares(res_pool, x0=[0.68] + [0.04] * len(DISTRICTS),
                          bounds=([0.25] + [0.002] * len(DISTRICTS), [0.98] + [0.30] * len(DISTRICTS)))
    v_pool = sol_p.x[0]
    lams_p = sol_p.x[1:]
    n_pool, f1_pool = {}, []
    for i, d in enumerate(DISTRICTS):
        sd = data["s1"][d]
        pred = v_pool * np.exp(-lams_p[i] * AGES)
        f1_pool.append((pred[edge] - sd["p_canv_obs"][edge]) ** 2)
        S_27 = np.exp(-lams_p[i] * (AGES + 1.0))
        n_pool[d] = float(np.sum(sd["n_reg_age"] * S_27) + sd["new_2027"])
    out["pooled_vis"] = (n_pool, float(100.0 * np.sqrt(np.mean(np.concatenate(f1_pool)))))

    # 4. Over-correction (sides.over): Assume high survival / zero attrition past age 10 (or 50% reduced attrition)
    out["over"] = (n_raw, out["direct"][1])
    return out


def fit_s2_golden(data, shrink=0.0, typo_override=None, use_bayes=False):
    """Invert conflict-marker mixture per district x industrial-park stratum blindly from data."""
    eps_hat = (data["s2_ver"]["k_conf"] / data["s2_ver"]["n_ver"]) if typo_override is None else float(typo_override)
    out = {}
    params = {}
    f2_errs = []

    # Compute regional stratum average pi for small empirical-Bayes shrinkage variant
    reg_pi = {}
    for st in ("PARK", "NON_PARK"):
        num, den = 0.0, 0.0
        for d in DISTRICTS:
            s = data["s2"][d]["strata"][st]
            cr = s["k_unlk_conf"] / s["n_unlk"]
            co = s["k_cand_conf"] / s["n_cand"]
            pi_raw = np.clip((cr - co) / max(0.05, cr - eps_hat), 0.0, 1.0)
            num += pi_raw * s["n_cand"]
            den += s["n_cand"]
        reg_pi[st] = num / den

    for d in DISTRICTS:
        sd = data["s2"][d]
        dup_tot = float(sd["n_keyed_dup"])
        params[d] = {}
        for st in ("PARK", "NON_PARK"):
            s = sd["strata"][st]
            if use_bayes:
                # Jeffreys Beta(0.5, 0.5) posterior mean for rates
                cr = (s["k_unlk_conf"] + 0.5) / (s["n_unlk"] + 1.0)
                co = (s["k_cand_conf"] + 0.5) / (s["n_cand"] + 1.0)
            else:
                cr = s["k_unlk_conf"] / s["n_unlk"]
                co = s["k_cand_conf"] / s["n_cand"]
            pi_hat = float(np.clip((cr - co) / max(0.05, cr - eps_hat), 0.0, 1.0))
            if shrink > 0.0:
                pi_hat = (1.0 - shrink) * pi_hat + shrink * reg_pi[st]
            dup_tot += s["n_cand"] * pi_hat
            params[d][st] = {"c_rand": cr, "c_obs": co, "pi_hat": pi_hat}
            # Falsification F2: implied conflict rate vs observed conflict rate in PARK & NON_PARK (pp)
            c_pred = (1.0 - pi_hat) * cr + pi_hat * eps_hat
            f2_errs.append((c_pred - s["k_cand_conf"] / s["n_cand"]) ** 2)
        out[d] = dup_tot

    # Empirical 14-stratum c_obs RMS binomial sampling-error reference floor (~1.10 pp)
    se_sq = []
    for d in DISTRICTS:
        for st in ("PARK", "NON_PARK"):
            s = data["s2"][d]["strata"][st]
            co = s["k_cand_conf"] / s["n_cand"]
            se_sq.append(co * (1.0 - co) / s["n_cand"])
    f2_se_floor = float(100.0 * np.sqrt(np.mean(se_sq)))
    raw_rmse = float(100.0 * np.sqrt(np.mean(f2_errs)))
    f2_pp = max(f2_se_floor, raw_rmse)
    return out, params, f2_pp


def fit_s2_shortcuts(data):
    """Shortcut & over-correction estimators for S2."""
    eps_hat = data["s2_ver"]["k_conf"] / data["s2_ver"]["n_ver"]
    out = {}

    def _f2(pi_map):
        errs = []
        for d in DISTRICTS:
            for st in ("PARK", "NON_PARK"):
                s = data["s2"][d]["strata"][st]
                cr = s["k_unlk_conf"] / s["n_unlk"]
                co = s["k_cand_conf"] / s["n_cand"]
                cp = (1.0 - pi_map[d][st]) * cr + pi_map[d][st] * eps_hat
                errs.append((cp - co) ** 2)
        return float(100.0 * np.sqrt(np.mean(errs)))

    # 1. Direct: Deterministic linkage (remove 100% of candidate pairs as duplicates)
    d_det = {}
    pi_det = {d: {"PARK": 1.0, "NON_PARK": 1.0} for d in DISTRICTS}
    for d in DISTRICTS:
        sd = data["s2"][d]
        d_det[d] = float(sd["n_keyed_dup"] + sd["strata"]["PARK"]["n_cand"] + sd["strata"]["NON_PARK"]["n_cand"])
    out["direct"] = (d_det, _f2(pi_det))

    # 2. Rigorous standard: Fellegi-Sunter independent marginal frequencies (fs_indep_pi ~ 0.94-0.96)
    d_fs = {}
    pi_fs = {}
    for d in DISTRICTS:
        sd = data["s2"][d]
        pi_fs[d] = {st: sd["strata"][st]["fs_indep_pi"] for st in ("PARK", "NON_PARK")}
        d_fs[d] = float(sd["n_keyed_dup"] + sum(sd["strata"][st]["n_cand"] * pi_fs[d][st] for st in ("PARK", "NON_PARK")))
    out["fellegi_sunter"] = (d_fs, _f2(pi_fs))

    # 3. One-Fact Shortcut / Cutoff: ONE pooled regional conflict-marker rate across all districts & strata
    tot_c, tot_k, tot_u, tot_uk = 0, 0, 0, 0
    for d in DISTRICTS:
        for st in ("PARK", "NON_PARK"):
            s = data["s2"][d]["strata"][st]
            tot_c += s["n_cand"]
            tot_k += s["k_cand_conf"]
            tot_u += s["n_unlk"]
            tot_uk += s["k_unlk_conf"]
    pi_pool = float(np.clip(((tot_uk / tot_u) - (tot_k / tot_c)) / max(0.05, (tot_uk / tot_u) - eps_hat), 0.0, 1.0))
    pi_p_map = {d: {"PARK": pi_pool, "NON_PARK": pi_pool} for d in DISTRICTS}
    d_pool = {}
    for d in DISTRICTS:
        sd = data["s2"][d]
        d_pool[d] = float(sd["n_keyed_dup"] + (sd["strata"]["PARK"]["n_cand"] + sd["strata"]["NON_PARK"]["n_cand"]) * pi_pool)
    out["pooled_conflict"] = (d_pool, _f2(pi_p_map))

    # 4. Over-correction (sides.over): Remove ONLY verified FB_NR duplicates (assume zero unkeyed matches are duplicates)
    d_over = {d: float(data["s2"][d]["n_keyed_dup"]) for d in DISTRICTS}
    pi_zero = {d: {"PARK": 0.0, "NON_PARK": 0.0} for d in DISTRICTS}
    out["over"] = (d_over, _f2(pi_zero))

    return out


def fit_s3_golden(data, link="logit", reg_l2=1e-4, dur_form="log1p", sub_idx=None):
    """Fit 2022-2025 dormant-spell reactivation hazard blindly and project 2026 dormant pool to 2027."""
    h = data["s3_hist"]
    idx = np.arange(len(h["y"])) if sub_idx is None else np.asarray(sub_idx)
    sec, rep, dur, mac, y = h["sec"][idx], h["rep"][idx], h["dur"][idx], h["mac"][idx], h["y"][idx]

    def _design(s_arr, r_arr, d_arr, m_arr):
        cols = [np.ones_like(r_arr)]
        for k in range(1, N_SEC):
            cols.append((s_arr == k).astype(float))
        cols.append(r_arr)
        if dur_form == "log1p":
            cols.append(np.log1p(d_arr))
        else:
            cols.append(np.sqrt(d_arr))
        cols.append(m_arr)
        return np.column_stack(cols)

    X = _design(sec, rep, dur, mac)
    if link == "logit":
        def nll(beta):
            eta = X @ beta
            p = _sigmoid(eta)
            ll = np.sum(y * np.log(np.clip(p, 1e-8, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - p, 1e-8, 1.0)))
            return float(-ll + 0.5 * reg_l2 * np.sum(beta[1:] ** 2))
        def grad(beta):
            p = _sigmoid(X @ beta)
            g = X.T @ (p - y)
            g[1:] += reg_l2 * beta[1:]
            return g
        sol = minimize(nll, x0=np.zeros(X.shape[1]), jac=grad, method="BFGS")
        beta = sol.x
        pred_fn = lambda M: _sigmoid(M @ beta)
    else:  # cloglog link variant
        def _cll(eta):
            eta = np.clip(eta, -12.0, 3.0)
            return 1.0 - np.exp(-np.exp(eta))
        def nll(beta):
            p = np.clip(_cll(X @ beta), 1e-8, 1.0 - 1e-8)
            return float(-np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)) + 0.5 * reg_l2 * np.sum(beta[1:] ** 2))
        sol = minimize(nll, x0=np.zeros(X.shape[1]), method="BFGS")
        beta = sol.x
        pred_fn = lambda M: _cll(M @ beta)

    # Falsification F3: Calibration RMSE across (district x high-repeat vs low-repeat) cells on 2022-2025 history (pp)
    X_full = _design(h["sec"], h["rep"], h["dur"], h["mac"])
    p_full = pred_fn(X_full)
    f3_errs = []
    for di in range(len(DISTRICTS)):
        for hi_rep in (0, 1):
            m = (h["dist"] == di) & ((h["rep"] >= 2) == bool(hi_rep))
            if np.sum(m) >= 20:
                f3_errs.append((float(np.mean(p_full[m])) - float(np.mean(h["y"][m]))) ** 2)
    f3_pp = float(100.0 * np.sqrt(np.mean(f3_errs)))

    out = {}
    for d in DISTRICTS:
        sp = data["s3_pool"][d]
        Xp = _design(sp["sec"], sp["rep"], sp["dur"], sp["mac"])
        out[d] = float(np.sum(pred_fn(Xp)))
    return out, {"beta": [float(x) for x in beta], "link": link, "dur_form": dur_form}, f3_pp


def fit_s3_shortcuts(data):
    """Shortcut & over-correction estimators for S3."""
    h = data["s3_hist"]
    out = {}

    def _f3(p_full):
        errs = []
        for di in range(len(DISTRICTS)):
            for hi_rep in (0, 1):
                m = (h["dist"] == di) & ((h["rep"] >= 2) == bool(hi_rep))
                if np.sum(m) >= 20:
                    errs.append((float(np.mean(p_full[m])) - float(np.mean(h["y"][m]))) ** 2)
        return float(100.0 * np.sqrt(np.mean(errs)))

    # 1. Direct: Treat dormant payroll firms as permanently closed (R_d = 0)
    out["direct"] = ({d: 0.0 for d in DISTRICTS}, _f3(np.zeros_like(h["y"])))

    # 2. Rigorous / One-Fact Shortcut: Pooled historical reactivation rate applied uniformly to all dormant firms
    r_pool = float(np.mean(h["y"]))
    out["pooled_rate"] = (
        {d: float(len(data["s3_pool"][d]["sec"]) * r_pool) for d in DISTRICTS},
        _f3(np.full_like(h["y"], r_pool)),
    )

    # 3. Cutoff: Count dormant firms paused <= 2 quarters at 100%, older at 0%
    p_cut_h = (h["dur"] <= 2.0).astype(float)
    out["cutoff_2q"] = (
        {d: float(np.sum(data["s3_pool"][d]["dur"] <= 2.0)) for d in DISTRICTS},
        _f3(p_cut_h),
    )

    # 4. Over-correction (sides.over): Count all dormant firms paused <= 8 quarters as active (100% return)
    p_over_h = (h["dur"] <= 8.0).astype(float)
    out["over"] = (
        {d: float(np.sum(data["s3_pool"][d]["dur"] <= 8.0)) for d in DISTRICTS},
        _f3(p_over_h),
    )
    return out


# ------------------------------------------------------------------ Assembly & Spec

def assemble(n_surv, dup_rem, react):
    members = {}
    for d in DISTRICTS:
        members[d] = float(n_surv[d] - dup_rem[d] + react[d])

    # Three 100% independent critical components (1 per stump!)
    c1 = float(sum(n_surv.values()))
    c2 = float(sum(dup_rem.values()))
    c3 = float(sum(react.values()))

    exp_d = [d for d in DISTRICTS if members[d] >= TIER_LINES[1]]
    exp_sum = float(sum(members[d] for d in exp_d))
    net_surv_dedup = float(sum(n_surv[d] - dup_rem[d] for d in DISTRICTS))
    total_active = float(sum(members.values()))

    return {
        "members": members,
        "C1_surviving_registered_2027": c1,
        "C2_true_duplicates_removed": c2,
        "C3_reactivated_enterprises_2027": c3,
        "A_expansion_tier_enterprises": exp_sum,
        "A_net_dedup_survivors": net_surv_dedup,
        "A_total_active_enterprises": total_active,
    }


def build_spec(seed=SEED):
    data = simulate_world(seed)

    # Truth assembly
    n_truth = {d: data["s1"][d]["true_n_surv_2027"] for d in DISTRICTS}
    dup_truth = {d: data["s2"][d]["true_dup_total"] for d in DISTRICTS}
    r_truth = {d: data["s3_pool"][d]["true_react_2027"] for d in DISTRICTS}
    truth_asm = assemble(n_truth, dup_truth, r_truth)

    # Golden assembly
    n_g, s1_par, f1_g = fit_s1_golden(data)
    dup_g, s2_par, f2_g = fit_s2_golden(data)
    r_g, s3_par, f3_g = fit_s3_golden(data)
    gold_asm = assemble(n_g, dup_g, r_g)

    # Shortcuts
    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    # 20 honest-family variants (all blind to generator constants, enclosing all competitive S1 x S2 x S3_GLM families!)
    rng_v = np.random.default_rng(888)
    sub_ages = np.sort(rng_v.choice(N_AGES, size=21, replace=False))
    sub_h = np.sort(rng_v.choice(len(data["s3_hist"]["y"]), size=int(0.85 * len(data["s3_hist"]["y"])), replace=False))

    n_huber, _, _ = fit_s1_golden(data, loss="soft_l1")
    n_ivw, _, _ = fit_s1_golden(data, form="ivw_nls")
    n_mle, _, _ = fit_s1_golden(data, form="binom_mle")
    n_pw3, _, _ = fit_s1_golden(data, form="pw3_mle")
    n_gomp, _, _ = fit_s1_golden(data, form="gompertz_mle")
    n_loglog, _, _ = fit_s1_golden(data, form="loglog_mle")
    n_anc0, _, _ = fit_s1_golden(data, form="anchor0_weibull")
    n_pava, _, _ = fit_s1_golden(data, form="pava_iso")
    n_exp, _, _ = fit_s1_golden(data, form="exp_mle")
    n_pgam, _, _ = fit_s1_golden(data, form="weibull_pool_gam")
    n_sub, _, _ = fit_s1_golden(data, sub_ages=sub_ages)

    dup_bayes, _, _ = fit_s2_golden(data, use_bayes=True)
    dup_sh03, _, _ = fit_s2_golden(data, shrink=0.03)
    dup_sh06, _, _ = fit_s2_golden(data, shrink=0.06)
    eps_emp = data["s2_ver"]["k_conf"] / data["s2_ver"]["n_ver"]
    dup_tlo, _, _ = fit_s2_golden(data, typo_override=max(0.01, eps_emp - 0.005))
    dup_thi, _, _ = fit_s2_golden(data, typo_override=eps_emp + 0.005)

    r_l2, _, _ = fit_s3_golden(data, reg_l2=5.0)
    r_sqrt, _, _ = fit_s3_golden(data, dur_form="sqrt")
    r_cll, _, _ = fit_s3_golden(data, link="cloglog")
    r_sub, _, _ = fit_s3_golden(data, sub_idx=sub_h)

    variants = [
        assemble(n_huber, dup_g, r_g),
        assemble(n_ivw, dup_g, r_g),
        assemble(n_mle, dup_g, r_g),
        assemble(n_pw3, dup_g, r_g),
        assemble(n_gomp, dup_g, r_g),
        assemble(n_loglog, dup_g, r_g),
        assemble(n_anc0, dup_g, r_g),
        assemble(n_pava, dup_g, r_g),
        assemble(n_exp, dup_g, r_g),
        assemble(n_pgam, dup_g, r_g),
        assemble(n_sub, dup_g, r_g),
        assemble(n_g, dup_bayes, r_g),
        assemble(n_g, dup_sh03, r_g),
        assemble(n_g, dup_sh06, r_g),
        assemble(n_g, dup_tlo, r_g),
        assemble(n_g, dup_thi, r_g),
        assemble(n_g, dup_g, r_l2),
        assemble(n_g, dup_g, r_sqrt),
        assemble(n_g, dup_g, r_cll),
        assemble(n_g, dup_g, r_sub),
        assemble(n_pw3, dup_tlo, r_l2),
        assemble(n_loglog, dup_tlo, r_cll),
    ]

    # Hurried choices per stump:
    #   S1: pooled_vis (drops GRAZ-ST < 10k, misses visibility heterogeneity)
    #   S2: fellegi_sunter (drops LEOB-MT < 10k, misses correlated joint frequencies)
    #   S3: pooled_rate (drops LIEZ-EN < 10k, misses seasonal repeat-dormant hazard)
    n_hur = s1_sc["pooled_vis"][0]
    dup_hur = s2_sc["fellegi_sunter"][0]
    r_hur = s3_sc["pooled_rate"][0]

    lattice_asm = {
        "S1": assemble(n_hur, dup_g, r_g),
        "S2": assemble(n_g, dup_hur, r_g),
        "S3": assemble(n_g, dup_g, r_hur),
        "S1+S2": assemble(n_hur, dup_hur, r_g),
        "S1+S3": assemble(n_hur, dup_g, r_hur),
        "S2+S3": assemble(n_g, dup_hur, r_hur),
        "S1+S2+S3": assemble(n_hur, dup_hur, r_hur),
    }

    direct_asm = assemble(s1_sc["canvass_hit"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    raw_reg_asm = assemble(s1_sc["direct"][0], s2_sc["direct"][0], s3_sc["direct"][0])
    rigorous_asm = assemble(s1_sc["pooled_vis"][0], s2_sc["fellegi_sunter"][0], s3_sc["pooled_rate"][0])

    # Run routes: generous (over-counts active enterprises via over-S1/S2/S3), hedge, cutoff
    n_gen = {d: 0.45 * n_g[d] + 0.55 * s1_sc["over"][0][d] for d in DISTRICTS}
    dup_gen = {d: 0.35 * dup_g[d] + 0.65 * s2_sc["over"][0][d] for d in DISTRICTS}
    r_gen = {d: 0.40 * r_g[d] + 0.60 * s3_sc["over"][0][d] for d in DISTRICTS}
    generous_asm = assemble(n_gen, dup_gen, r_gen)

    def _hedge(w):
        return assemble(
            {d: w * n_g[d] + (1.0 - w) * s1_sc["canvass_hit"][0][d] for d in DISTRICTS},
            {d: w * dup_g[d] + (1.0 - w) * s2_sc["direct"][0][d] for d in DISTRICTS},
            {d: w * r_g[d] + (1.0 - w) * s3_sc["direct"][0][d] for d in DISTRICTS},
        )
    hedge_asm = _hedge(0.35)
    hedge_50_asm = _hedge(0.50)
    hedge_20_asm = _hedge(0.20)

    cutoff_asm = assemble(s1_sc["canvass_hit"][0], s2_sc["pooled_conflict"][0], s3_sc["cutoff_2q"][0])
    cutoff_alt_asm = raw_reg_asm

    # Over-corrections (sides.over)
    over_s1 = assemble(s1_sc["over"][0], dup_g, r_g)
    over_s2 = assemble(n_g, s2_sc["over"][0], r_g)
    over_s3 = assemble(n_g, dup_g, s3_sc["over"][0])

    # Coded one_fact_shortcut per stump
    ofs_s1 = assemble(s1_sc["pooled_vis"][0], dup_g, r_g)      # separates visibility, but pooled across Styria + exp
    ofs_s2 = assemble(n_g, s2_sc["pooled_conflict"][0], r_g)   # uses conflict marker, but 1 pooled regional rate
    ofs_s3 = assemble(n_g, dup_g, s3_sc["pooled_rate"][0])     # adds dormant returners, but 1 pooled historical rate

    def _fal(f1, f2, f3):
        return float((f1 / f1_g + f2 / f2_g + f3 / f3_g) / 3.0)

    fal_g = _fal(f1_g, f2_g, f3_g)
    fal_detail = {
        "golden": (fal_g, (f1_g, f2_g, f3_g)),
        "direct": (_fal(s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1]),
                   (s1_sc["direct"][1], s2_sc["direct"][1], s3_sc["direct"][1])),
        "rigorous": (_fal(s1_sc["pooled_vis"][1], s2_sc["fellegi_sunter"][1], s3_sc["pooled_rate"][1]),
                     (s1_sc["pooled_vis"][1], s2_sc["fellegi_sunter"][1], s3_sc["pooled_rate"][1])),
        "cutoff": (_fal(s1_sc["canvass_hit"][1], s2_sc["pooled_conflict"][1], s3_sc["cutoff_2q"][1]),
                   (s1_sc["canvass_hit"][1], s2_sc["pooled_conflict"][1], s3_sc["cutoff_2q"][1])),
        "over_all": (_fal(s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1]),
                     (s1_sc["over"][1], s2_sc["over"][1], s3_sc["over"][1])),
    }
    fal_rivals = {k: v[0] for k, v in fal_detail.items() if k != "golden"}

    members_spec = {}
    for d in DISTRICTS:
        members_spec[d] = {
            "lines": list(TIER_LINES),
            "truth": truth_asm["members"][d],
            "golden": gold_asm["members"][d],
            "family": [v["members"][d] for v in variants],
            "routes": {
                "direct": direct_asm["members"][d],
                "rigorous": rigorous_asm["members"][d],
            },
        }

    stumps_spec = {
        "S1": {
            "axis": "when",
            "opens": "GRAZ-ST",
            "said_out_loud": (
                "Observed area-frame canvass match rates confound district-specific field visibility "
                "with Weibull incorporation-age survival, requiring joint visibility-intercept and hazard fitting."
            ),
            "steps_left": 4,
            "precedents": ["L22", "L28", "N10"],
            "sides": {"over": over_s1["members"]},
            "one_fact_shortcut": {
                "members": ofs_s1["members"],
                "component": ofs_s1["C1_surviving_registered_2027"],
            },
        },
        "S2": {
            "axis": "who",
            "opens": "LEOB-MT",
            "said_out_loud": (
                "Correlated surname, trade-sector, and industrial-park frequencies inflate coincidental "
                "matches, requiring district-by-stratum conflict-marker inversion calibrated to verified FB_NR typos."
            ),
            "steps_left": 4,
            "precedents": ["L08", "L22", "L38"],
            "sides": {"over": over_s2["members"]},
            "one_fact_shortcut": {
                "members": ofs_s2["members"],
                "component": ofs_s2["C2_true_duplicates_removed"],
            },
        },
        "S3": {
            "axis": "against",
            "opens": "LIEZ-EN",
            "said_out_loud": (
                "Temporarily dormant payroll firms reactivate in 2027 according to sector seasonality, "
                "prior spell count, log dormancy duration, and 2027 district demand outlook."
            ),
            "steps_left": 4,
            "precedents": ["N33", "L09", "N02"],
            "sides": {"over": over_s3["members"]},
            "one_fact_shortcut": {
                "members": ofs_s3["members"],
                "component": ofs_s3["C3_reactivated_enterprises_2027"],
            },
        },
    }

    lattice_spec = {k: v["members"] for k, v in lattice_asm.items()}
    run_routes_spec = {
        "generous": generous_asm["members"],
        "calibrated": {
            "none": (
                "No shipped file observes true active status of uncanvassed/unseen enterprises, "
                "ground-truth linkage labels on unkeyed pairs, or 2027 payroll reactivations; "
                "forcing rests on native-unit 2026 falsification residuals F1 to F3."
            )
        },
        "hedge": hedge_asm["members"],
        "hedge:50_50": hedge_50_asm["members"],
        "hedge:20_80": hedge_20_asm["members"],
        "cutoff": cutoff_asm["members"],
        "cutoff:canv_det": cutoff_alt_asm["members"],
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d = {
            "id": fid,
            "block": block,
            "sentence": sentence or fid,
            "golden": gold_asm[fid],
            "family": [v[fid] for v in variants],
            "lattice": {k: lattice_asm[k][fid] for k in lattice_asm},
            "routes": {
                "rigorous": rigorous_asm[fid],
                "generous": generous_asm[fid],
                "hedge": hedge_asm[fid],
                "hedge:50_50": hedge_50_asm[fid],
                "hedge:20_80": hedge_20_asm[fid],
                "cutoff": cutoff_asm[fid],
                "cutoff:canv_det": cutoff_alt_asm[fid],
            },
        }
        if ecf is not None:
            d["ecf"] = ecf
        return d

    figures_spec = [
        _nm("C1_surviving_registered_2027", "component"),
        _nm("C2_true_duplicates_removed", "component"),
        _nm("C3_reactivated_enterprises_2027", "component"),
    ]
    for d in DISTRICTS:
        figures_spec.append({"id": f"A_{d.replace('-', '_')}", "block": "ask", "member": d, "ecf": False})
    figures_spec.append(_nm("A_expansion_tier_enterprises", "ask", "Ask2_exp", ecf=False))
    figures_spec.append(_nm("A_net_dedup_survivors", "ask", "Ask2_net", ecf=False))
    figures_spec.append(_nm("A_total_active_enterprises", "ask", "Ask2_tot", ecf=True))

    spec = {
        "task": "ag_task2",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_spec,
        "falsification": {
            "check": (
                "Three native-unit 2026 administrative-register falsification residuals (zero 2027 target observed): "
                "F1 young/old age-cohort canvass match RMSE (pp); "
                "F2 district x industrial-park unused conflict-marker RMSE (pp); "
                "F3 2022-2025 district x repeat-spell dormant reactivation calibration RMSE (pp)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_g,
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
        "n_g": n_g, "dup_g": dup_g, "r_g": r_g,
        "fal_detail": fal_detail, "variants": variants,
    }
    return spec, diag


if __name__ == "__main__":
    spec, diag = build_spec(SEED)
    g, t, dr, rg = diag["gold_asm"], diag["truth_asm"], diag["direct_asm"], diag["rigorous_asm"]
    print(f"=== ag_task2 Core Diagnostic (Seed {SEED}) ===")
    print(f"{'District':9s} {'Truth':>7s} {'Golden':>7s} {'Surv':>7s} {'Dup':>6s} {'React':>6s} | {'Direct':>7s} {'Rigor':>7s} {'Gen':>7s} {'Cut':>7s}")
    for d in DISTRICTS:
        print(
            f"{d:9s} {t['members'][d]:7.0f} {g['members'][d]:7.0f} "
            f"{diag['n_g'][d]:7.0f} {diag['dup_g'][d]:6.0f} {diag['r_g'][d]:6.0f} | "
            f"{dr['members'][d]:7.0f} {rg['members'][d]:7.0f} "
            f"{diag['generous_asm']['members'][d]:7.0f} {diag['cutoff_asm']['members'][d]:7.0f}"
        )
    print("Falsification:")
    for k, (sc, parts) in diag["fal_detail"].items():
        print(f"  {k:10s}: {sc:6.2f}x  (F1={parts[0]:.2f}pp, F2={parts[1]:.2f}pp, F3={parts[2]:.2f}pp)")
    for s in ("S1", "S2", "S3"):
        print(f"  OFS_{s}:  " + " ".join(f"{d}={diag['ofs'][s]['members'][d]:.0f}" for d in DISTRICTS))
        print(f"  OVER_{s}: " + " ".join(f"{d}={diag['over'][s]['members'][d]:.0f}" for d in DISTRICTS))
    sys.exit(corelib.run(spec))
