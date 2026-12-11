#!/usr/bin/env python3
"""
ag_task3 v2 core mathematical proof (Level 5, 3 zero-build open lessons, 3 distinct axes).

World: Instituto Regional de Vigilancia Epidemiologica de Portugal (IRVEP), Portugal (rate per 100k resident-months).
Domain: epidemiology-public-health / disease-surveillance-outbreak-anomaly-detection / anomaly-detection.
Statutory rule (IRVEP-SURV-2027):
  Each regional health district's Verified Winter-Spring 2027 Surveillance Anomaly Index
  (excess episodes per 100,000 resident-months) equals the exact sum of three mutually exclusive streams:
    Total_d = A1_d (Endogenous Index-Source Transmission Anomaly)
            + A2_d (36-Month Washout Incident Episode Excess)
            + A3_d (Environmental-Sentinel Excess Incidence)
  Designation (inclusive threshold):
    STAGE_2_RESPONSE   >= 90.0 per 100,000 resident-months
    STAGE_1_MONITORING <  90.0 per 100,000 resident-months

Three independent hard steps (zero-build open lessons on 3 distinct axes):
  Step 1 (against -> propagation_source_vs_victim):
    Directed inter-district commuter/hospital-referral outbreak waves (1-2 week serial lag) make downstream
    victim LISB-TEJ spike far above 90 raw while its endogenous origin rate is low, whereas NORT-POR is the true source.
  Step 2 (when -> look_back_equalisation):
    Asynchronous EHR platform cutovers leave ALGA-FAR with only 6-18 months of visible history in 2026 vs
    48-72 months in the other five districts, inflating raw first-in-file and common 6-month equalised rates in
    chronic-heavy ALGA-FAR relative to the statutory 36-month washout incidence definition.
  Step 3 (who -> measurement_error_attenuation):
    Classical assay measurement error in field-portable (reliability ~0.20) and regional-lab (~0.56) sentinel
    readings attenuates naive and FE-OLS exposure slopes by ~65%, collapsing high-load BEIR-VIS below 90 unless
    de-attenuated via blinded split-sample replicate assays (EIV / IV / SIMEX / Deming / regression calibration).
"""
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import erf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "stumping"))
import corelib

SEED = 3021
DISTRICTS = ("NORT-POR", "CENT-COI", "LISB-TEJ", "ALEN-EVO", "ALGA-FAR", "BEIR-VIS")
DISTRICT_NAMES = {
    "NORT-POR": "Norte-Porto",
    "CENT-COI": "Centro-Coimbra",
    "LISB-TEJ": "Lisboa-Tejo",
    "ALEN-EVO": "Alentejo-Evora",
    "ALGA-FAR": "Algarve-Faro",
    "BEIR-VIS": "Beira-Viseu",
}
LINE_ALERT = 90.0


def classify_stage(v: float, line: float = LINE_ALERT) -> str:
    return "STAGE_2_RESPONSE" if v >= line else "STAGE_1_MONITORING"


def classify_all(tot: dict[str, float], line: float = LINE_ALERT) -> dict[str, str]:
    return {d: classify_stage(float(tot[d]), line) for d in DISTRICTS}


def call_sig(tot: dict[str, float]) -> str:
    t = classify_all(tot)
    s2 = ",".join(sorted(d for d in DISTRICTS if t[d] == "STAGE_2_RESPONSE"))
    s1 = ",".join(sorted(d for d in DISTRICTS if t[d] == "STAGE_1_MONITORING"))
    return f"S2:[{s2}]|S1:[{s1}]"


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {d: float(m1[d]) + float(m2[d]) + float(m3[d]) for d in DISTRICTS}


def min_margin(tot: dict[str, float], line: float = LINE_ALERT) -> float:
    return min(abs(float(tot[d]) - line) for d in DISTRICTS)


# ---------------------------------------------------------------------------
# Data Generators (shared DGP for core.py and pack.py)
# ---------------------------------------------------------------------------

def generate_step1_data(seed: int = SEED + 101):
    """156 weeks (2024-W01 to 2026-W52) x 6 districts x 24 clinics = 22,464 clinic-weeks.
    Directed commuter/referral matrix W (row = destination i, col = upstream origin j):
      LISB-TEJ receives heavy inbound commuter/referral flows from NORT-POR and CENT-COI!
      Y_{i,t} = alpha_i + s_t + phi_1 * (W @ Y_{t-1})_i + phi_2 * (W @ Y_{t-2})_i + burst_{i,t} + eps_{i,t}
    True endogenous index-source anomaly A1_i = mean_t(alpha_i + burst_{i,t} + eps_{i,t}).
    """
    rng = np.random.default_rng(seed)
    n_d = len(DISTRICTS)
    n_w = 156
    n_clinics = 24

    # Directed inbound transmission weight matrix W[dest, origin]
    # Order: NORT-POR(0), CENT-COI(1), LISB-TEJ(2), ALEN-EVO(3), ALGA-FAR(4), BEIR-VIS(5)
    W = np.array([
        [0.00, 0.05, 0.02, 0.00, 0.00, 0.04],  # NORT-POR (major upstream source; tiny inbound)
        [0.10, 0.00, 0.04, 0.02, 0.00, 0.04],  # CENT-COI (moderate upstream source)
        [0.68, 0.60, 0.00, 0.08, 0.06, 0.08],  # LISB-TEJ (MAJOR downstream victim hub!)
        [0.02, 0.06, 0.06, 0.00, 0.02, 0.02],  # ALEN-EVO (low inbound -> stays < 90 under rigorous)
        [0.02, 0.02, 0.04, 0.02, 0.00, 0.00],  # ALGA-FAR (minimal inbound -> clean S2 separation)
        [0.00, 0.04, 0.02, 0.00, 0.00, 0.00],  # BEIR-VIS (minimal inbound -> clean S3 separation)
    ], dtype=float)

    true_a1 = np.array([44.0, 35.0, 12.0, 15.0, 24.0, 23.0], dtype=float)
    phi_1 = 0.38
    phi_2 = 0.36

    t_arr = np.arange(n_w, dtype=float)
    seas = 4.0 * np.cos(2.0 * np.pi * t_arr / 52.0) + 1.5 * np.sin(4.0 * np.pi * t_arr / 52.0)
    seas -= np.mean(seas)

    Y = np.zeros((n_w, n_d), dtype=float)
    loc_shocks = np.zeros((n_w, n_d), dtype=float)
    # High burst volatility in upstream districts (NORT-POR, CENT-COI) + low noise in downstream LISB-TEJ -> ultra-sharp F1!
    burst_sd = np.array([12.0, 10.0, 2.2, 3.0, 4.0, 5.0], dtype=float)
    for t in range(n_w):
        burst = rng.normal(0.0, burst_sd)
        loc = true_a1 + burst + rng.normal(0.0, 1.2, size=n_d)
        loc_shocks[t] = loc
        imp1 = phi_1 * (W @ Y[t - 1]) if t >= 1 else np.zeros(n_d)
        imp2 = phi_2 * (W @ Y[t - 2]) if t >= 2 else np.zeros(n_d)
        Y[t] = loc + seas[t] + imp1 + imp2

    clinic_eff = rng.normal(0.0, 2.0, size=(n_d, n_clinics))
    clinic_eff -= np.mean(clinic_eff, axis=1, keepdims=True)
    Y_clinic = Y[:, :, None] + clinic_eff[None, :, :] + rng.normal(0.0, 4.5, size=(n_w, n_d, n_clinics))

    truth_a1 = {DISTRICTS[i]: float(np.mean(loc_shocks[2:, i])) for i in range(n_d)}
    return {
        "W": W, "Y_dist": Y, "Y_clinic": Y_clinic, "seas": seas,
        "true_a1": truth_a1, "phi_1": phi_1, "phi_2": phi_2,
        "n_w": n_w, "n_clinics": n_clinics,
    }


def generate_step2_data(seed: int = SEED + 202):
    """Patient-level EHR encounter histories (2020-01 to 2026-12) across 6 districts.
    District EHR migration cutovers:
      NORT-POR, LISB-TEJ, BEIR-VIS: month 0 (2020-01 -> 72m history before 2026)
      CENT-COI, ALEN-EVO:           month 24 (2022-01 -> 48m history before 2026)
      ALGA-FAR:                     month 66 (2025-07 -> ONLY 6-18m visible history in 2026!)
    Statutory A2_d: 2026 annual incident episodes per 100k resident-months with NO prior episode in 36 months.
    """
    rng = np.random.default_rng(seed)
    cutover_mo = {
        "NORT-POR": 0, "CENT-COI": 24, "LISB-TEJ": 0,
        "ALEN-EVO": 24, "ALGA-FAR": 66, "BEIR-VIS": 0,
    }
    pop_100k = {
        "NORT-POR": 1.35, "CENT-COI": 1.25, "LISB-TEJ": 1.35,
        "ALEN-EVO": 1.15, "ALGA-FAR": 1.30, "BEIR-VIS": 1.20,
    }
    chronic_share = {
        "NORT-POR": 0.22, "CENT-COI": 0.22, "LISB-TEJ": 0.26,
        "ALEN-EVO": 0.28, "ALGA-FAR": 0.78, "BEIR-VIS": 0.22,
    }
    target_inc_rate = {
        "NORT-POR": 32.0, "CENT-COI": 34.0, "LISB-TEJ": 31.0,
        "ALEN-EVO": 26.0, "ALGA-FAR": 16.0, "BEIR-VIS": 27.0,
    }

    def _draw_gap(tier: str) -> int:
        k, sc = (2.10, 20.0) if tier == "CHRONIC_HIGH" else (1.55, 15.0)
        for _ in range(50):
            g = int(round(sc * ((-math.log(max(rng.random(), 1e-12))) ** (1.0 / k))))
            if 1 <= g <= 36:
                return g
        return 16

    p_rec_tier = {"CHRONIC_HIGH": 0.78, "GENERAL": 0.20}
    encounters = []
    true_a2 = {}
    pat_counter = 100001

    for d in DISTRICTS:
        res_mo = 12.0 * pop_100k[d]
        c_sh = chronic_share[d]
        avg_inc_prob = c_sh * (1.0 - p_rec_tier["CHRONIC_HIGH"]) + (1.0 - c_sh) * (1.0 - p_rec_tier["GENERAL"])
        n_enc_26 = int(round(target_inc_rate[d] * res_mo / avg_inc_prob))
        cut_m = cutover_mo[d]

        true_inc_26 = 0
        for _ in range(n_enc_26):
            pid = f"PT-{pat_counter:06d}"
            pat_counter += 1
            tier = "CHRONIC_HIGH" if rng.random() < c_sh else "GENERAL"
            m26 = int(rng.integers(72, 84))
            p_r = p_rec_tier[tier]
            encounters.append((pid, d, tier, m26))
            if rng.random() >= p_r:
                true_inc_26 += 1
                if rng.random() < 0.15:
                    m_old = m26 - int(rng.integers(37, 65))
                    if m_old >= cut_m and m_old >= 0:
                        encounters.append((pid, d, tier, m_old))
            else:
                g1 = _draw_gap(tier)
                m_prev = m26 - g1
                if m_prev >= cut_m and m_prev >= 0:
                    encounters.append((pid, d, tier, m_prev))
                if rng.random() < 0.38 * p_r:
                    m_prev2 = m_prev - _draw_gap(tier)
                    if m_prev2 >= cut_m and m_prev2 >= 0:
                        encounters.append((pid, d, tier, m_prev2))

        true_a2[d] = float(true_inc_26 / res_mo)

    return {"encounters": encounters, "cutover_mo": cutover_mo, "pop_100k": pop_100k, "true_a2": true_a2}


def generate_step3_data(seed: int = SEED + 303):
    """Sentinel exposure surveillance (18,000 clinic-weeks, 2024-2026)
    + blinded split-sample replicate lab validation (2,400 pairs across FIELD_PORTABLE and REGIONAL_LAB).
    Classical measurement error: W = X* + U (reliability ~0.20 portable, ~0.58 lab; 55/45 split -> pooled ~0.37).
    Statutory A3_d = alpha_d + beta_true * X_2027_d (district baseline + environmental surge excess).
    """
    rng = np.random.default_rng(seed)
    beta_true = 28.0
    sig_x = 0.85
    sig_u_tier = {"FIELD_PORTABLE": 1.68, "REGIONAL_LAB": 0.90}

    dist_base = {
        "NORT-POR": 16.0, "CENT-COI": 14.0, "LISB-TEJ": 22.0,
        "ALEN-EVO": 2.0, "ALGA-FAR": 30.0, "BEIR-VIS": 10.0,
    }
    outlook_2027 = {
        "NORT-POR": 0.55,  # A3 = 31.4 (Tot ~ 107.4)
        "CENT-COI": 0.78,  # A3 = 35.8 (Tot ~ 104.8)
        "LISB-TEJ": 0.34,  # A3 = 31.5 (Tot ~ 74.5 -> S1 opens cleanly!)
        "ALEN-EVO": 1.25,  # A3 = 37.0 (Tot ~ 78.0 -> S3_over flips > 95!)
        "ALGA-FAR": 0.18,  # A3 = 35.0 (Tot ~ 75.0 -> S2 opens cleanly!)
        "BEIR-VIS": 1.68,  # A3 = 57.0 (Tot ~ 107.0 -> S3 opens cleanly!)
    }

    n_main = 18000
    m_yr = rng.choice([2024, 2025, 2026], size=n_main)
    m_wk = rng.integers(1, 53, size=n_main)
    m_d = rng.choice(DISTRICTS, size=n_main)
    m_tier = np.where(rng.random(n_main) < 0.58, "FIELD_PORTABLE", "REGIONAL_LAB")
    m_xstar = rng.normal(0.0, sig_x, size=n_main)
    m_sigu = np.where(m_tier == "FIELD_PORTABLE", sig_u_tier["FIELD_PORTABLE"], sig_u_tier["REGIONAL_LAB"])
    m_w = m_xstar + rng.normal(0.0, m_sigu)
    m_seas = 3.0 * np.cos(2.0 * np.pi * m_wk / 52.0)
    m_db = np.array([dist_base[d] for d in m_d])
    m_y = m_db + m_seas + beta_true * m_xstar + rng.normal(0.0, 10.0, size=n_main)

    n_rep = 2400
    r_yr = rng.choice([2025, 2026], size=n_rep)
    r_wk = rng.integers(1, 53, size=n_rep)
    r_d = rng.choice(DISTRICTS, size=n_rep)
    r_tier = np.where(rng.random(n_rep) < 0.58, "FIELD_PORTABLE", "REGIONAL_LAB")
    r_xstar = rng.normal(0.0, sig_x, size=n_rep)
    r_sigu = np.where(r_tier == "FIELD_PORTABLE", sig_u_tier["FIELD_PORTABLE"], sig_u_tier["REGIONAL_LAB"])
    r_w1 = r_xstar + rng.normal(0.0, r_sigu)
    r_w2 = r_xstar + rng.normal(0.0, r_sigu)
    r_seas = 3.0 * np.cos(2.0 * np.pi * r_wk / 52.0)
    r_db = np.array([dist_base[d] for d in r_d])
    r_y = r_db + r_seas + beta_true * r_xstar + rng.normal(0.0, 10.0, size=n_rep)

    truth_a3 = {d: float(dist_base[d] + beta_true * outlook_2027[d]) for d in DISTRICTS}
    return {
        "main": {"yr": m_yr, "wk": m_wk, "d": m_d, "tier": m_tier, "w": m_w, "y": m_y},
        "rep": {"yr": r_yr, "wk": r_wk, "d": r_d, "tier": r_tier, "w1": r_w1, "w2": r_w2, "y": r_y},
        "outlook_2027": outlook_2027,
        "true_a3": truth_a3,
    }


# ---------------------------------------------------------------------------
# Blind Solvers & Variant Batteries (14 variants each)
# ---------------------------------------------------------------------------

def solve_step1(d1: dict) -> dict:
    """Step 1: Separate endogenous index-source anomalies from lagged commuter/referral wave propagation."""
    W = d1["W"]
    Y = np.mean(d1["Y_clinic"], axis=2)
    n_w, n_d = Y.shape

    def _fit_spatial(t_start=2, t_end=n_w, max_lag=2, own_lag=False, week_fe=True, ridge=0.0, huber=False, w_mat=None):
        Wm = W if w_mat is None else w_mat
        ts = np.arange(max(t_start, max_lag), t_end)
        n_t = len(ts)
        y_vec, X_rows = [], []
        for idx_t, t in enumerate(ts):
            wy_lags = [Wm @ Y[t - l] for l in range(1, max_lag + 1)]
            for i in range(n_d):
                row = [1.0 if i == j else 0.0 for j in range(n_d)]
                for l_idx in range(max_lag):
                    row.append(float(wy_lags[l_idx][i]))
                if own_lag:
                    row.append(float(Y[t - 1, i]))
                if week_fe:
                    row.extend([1.0 if idx_t == k else 0.0 for k in range(1, n_t)])
                else:
                    row.extend([
                        math.cos(2.0 * math.pi * t / 52.0), math.sin(2.0 * math.pi * t / 52.0),
                        math.cos(4.0 * math.pi * t / 52.0), math.sin(4.0 * math.pi * t / 52.0),
                    ])
                X_rows.append(row)
                y_vec.append(float(Y[t, i]))
        X = np.asarray(X_rows, dtype=float)
        yv = np.asarray(y_vec, dtype=float)
        if ridge > 0.0:
            pen = np.zeros(X.shape[1]); pen[n_d:n_d + max_lag] = ridge
            b = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ yv)
        elif huber:
            b0 = np.linalg.lstsq(X, yv, rcond=None)[0]
            delta = 6.0
            def fg_h(p):
                r = X @ p - yv; ar = np.abs(r); q = ar <= delta
                return float(np.sum(np.where(q, 0.5 * r * r, delta * (ar - 0.5 * delta)))), X.T @ np.where(q, r, delta * np.sign(r))
            b = minimize(fg_h, b0, jac=True, method="BFGS").x
        else:
            b = np.linalg.lstsq(X, yv, rcond=None)[0]
        phis = b[n_d:n_d + max_lag]
        out = {}
        for i, d in enumerate(DISTRICTS):
            vals = [float(Y[t, i]) - sum(float(phis[l - 1]) * float((Wm @ Y[t - l])[i]) for l in range(1, max_lag + 1)) for t in ts]
            out[d] = float(np.mean(vals))
        return out, phis

    # Row-sum-preserving perturbed W variant
    W_pow = np.power(np.maximum(W, 0.0), 0.95)
    for i in range(n_d):
        if W_pow[i].sum() > 0:
            W_pow[i] *= W[i].sum() / W_pow[i].sum()

    # Clinic-level aggregated fit (exact same means via clinic average)
    Y_cl_mean = np.mean(d1["Y_clinic"], axis=2)

    g_map, phis_g = _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=True)
    variants = {
        "V_S1_spatial_2lag_wfe":    g_map,
        "V_S1_spatial_2lag_four":   _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False)[0],
        "V_S1_spatial_3lag_wfe":    _fit_spatial(3, n_w, max_lag=3, own_lag=False, week_fe=True)[0],
        "V_S1_spatial_3lag_four":   _fit_spatial(3, n_w, max_lag=3, own_lag=False, week_fe=False)[0],
        "V_S1_varx_ownlag_wfe":     _fit_spatial(2, n_w, max_lag=2, own_lag=True, week_fe=True)[0],
        "V_S1_varx_ownlag_four":    _fit_spatial(2, n_w, max_lag=2, own_lag=True, week_fe=False)[0],
        "V_S1_ridge_spatial":       _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=True, ridge=2.0)[0],
        "V_S1_ridge_four":          _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False, ridge=2.0)[0],
        "V_S1_huber_four":          _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False, huber=True)[0],
        "V_S1_huber_3lag":          _fit_spatial(3, n_w, max_lag=3, own_lag=False, week_fe=False, huber=True)[0],
        "V_S1_wpow95_wfe":          _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=True, w_mat=W_pow)[0],
        "V_S1_yr2425_only":         _fit_spatial(2, 104, max_lag=2, own_lag=False, week_fe=False)[0],
        "V_S1_yr2526_only":         _fit_spatial(52, n_w, max_lag=2, own_lag=False, week_fe=False)[0],
        "V_S1_yr2026_only":         _fit_spatial(104, n_w, max_lag=2, own_lag=False, week_fe=False)[0],
    }

    # Wrong shortcuts:
    direct = {DISTRICTS[i]: float(np.mean(Y[2:, i])) for i in range(n_d)}
    rigorous = {}
    for i, d in enumerate(DISTRICTS):
        yt, ytm1 = Y[2:, i], Y[1:-1, i]
        b_ar = np.linalg.lstsq(np.column_stack([np.ones(len(yt)), ytm1]), yt, rcond=None)[0]
        rigorous[d] = float(b_ar[0] / max(1.0 - b_ar[1], 0.25))
    # ofs: fits 1-lag ONLY without 2-lag (misses 40% of imported wave in LISB-TEJ!)
    ofs = _fit_spatial(2, n_w, max_lag=1, own_lag=False, week_fe=True)[0]
    # over: penalizes total connectivity (inbound + outbound) symmetrically -> crushes hub NORT-POR below 90!
    tot_conn = W.sum(axis=1) + W.sum(axis=0)
    over = {DISTRICTS[i]: float(max(0.0, np.mean(Y[2:, i]) - 26.0 * tot_conn[i])) for i in range(n_d)}

    # F1 out-of-time: train on 2024-2025 (t=2..103), predict held-out 2026 (t=104..155) weekly anomalies in downstream LISB-TEJ!
    a1_tr, ph_tr = _fit_spatial(2, 104, max_lag=2, own_lag=False, week_fe=False)
    a1_o_tr, ph_o_tr = _fit_spatial(2, 104, max_lag=1, own_lag=False, week_fe=False)
    t_tr = np.arange(2, 104, dtype=float)
    F_tr = np.column_stack([np.cos(2 * np.pi * t_tr / 52), np.sin(2 * np.pi * t_tr / 52), np.cos(4 * np.pi * t_tr / 52), np.sin(4 * np.pi * t_tr / 52)])
    t_te = np.arange(104, n_w, dtype=float)
    F_te = np.column_stack([np.cos(2 * np.pi * t_te / 52), np.sin(2 * np.pi * t_te / 52), np.cos(4 * np.pi * t_te / 52), np.sin(4 * np.pi * t_te / 52)])
    bs_tr = np.linalg.lstsq(np.column_stack([np.ones(len(t_tr)), F_tr]), np.mean(Y[2:104], axis=1), rcond=None)[0][1:]
    s_te = F_te @ bs_tr
    ar_lisb = np.linalg.lstsq(np.column_stack([np.ones(len(t_tr)), Y[1:103, 2], F_tr]), Y[2:104, 2], rcond=None)[0]
    m_tr_lisb = float(np.mean(Y[2:104, 2]))

    err_g, err_r, err_d, err_o, err_v = [], [], [], [], []
    for idx_t, t in enumerate(range(104, n_w)):
        w1_t = float((W @ Y[t - 1])[2])
        w2_t = float((W @ Y[t - 2])[2])
        obs = float(Y[t, 2])
        err_g.append((a1_tr["LISB-TEJ"] + float(s_te[idx_t]) + float(ph_tr[0]) * w1_t + float(ph_tr[1]) * w2_t) - obs)
        err_r.append(float(ar_lisb[0] + ar_lisb[1] * Y[t - 1, 2] + F_te[idx_t] @ ar_lisb[2:]) - obs)
        err_d.append(m_tr_lisb - obs)
        err_o.append((a1_o_tr["LISB-TEJ"] + float(s_te[idx_t]) + float(ph_o_tr[0]) * w1_t) - obs)
        err_v.append((max(0.0, m_tr_lisb - 26.0 * tot_conn[2]) + float(s_te[idx_t])) - obs)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(err_g)))),
        "rigorous": float(np.sqrt(np.mean(np.square(err_r)))),
        "direct": float(np.sqrt(np.mean(np.square(err_d)))),
        "ofs": float(np.sqrt(np.mean(np.square(err_o)))),
        "over": float(np.sqrt(np.mean(np.square(err_v)))),
    }

    return {
        "golden": g_map, "true": d1["true_a1"], "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "params": {"phi_1": float(phis_g[0]), "phi_2": float(phis_g[1])},
        "f1": f1,
    }


def solve_step2(d2: dict) -> dict:
    """Step 2: Equalise asynchronous EHR look-back depths to statutory 36-month washout incidence."""
    encs = d2["encounters"]
    cutover = d2["cutover_mo"]
    pop_100k = d2["pop_100k"]

    pat_hist: dict[str, tuple[str, str, list[int]]] = {}
    for (pid, d, tier, mo) in encs:
        if pid not in pat_hist:
            pat_hist[pid] = (d, tier, [])
        pat_hist[pid][2].append(mo)

    rec26 = []
    for pid, (d, tier, mos) in pat_hist.items():
        mos_s = sorted(mos)
        m26_list = [m for m in mos_s if 72 <= m <= 83]
        if not m26_list:
            continue
        m26 = m26_list[0]
        priors = [m for m in mos_s if m < m26]
        gap = (m26 - priors[-1]) if priors else None
        L_obs = m26 - cutover[d]
        rec26.append((d, tier, m26, L_obs, gap))

    ref_recs = [r for r in rec26 if r[3] >= 36]

    def _emp_ratio(sub_recs, tier_filter=None):
        ratios = {}
        for L in range(1, 37):
            clean_L = [r for r in sub_recs if (tier_filter is None or r[1] == tier_filter) and (r[4] is None or r[4] > L)]
            clean_36 = [r for r in clean_L if (r[4] is None or r[4] > 36)]
            ratios[L] = len(clean_36) / max(len(clean_L), 1)
        return ratios

    emp_tier = {t: _emp_ratio(ref_recs, t) for t in ("CHRONIC_HIGH", "GENERAL")}

    def _fit_param_ratios(sub_recs, tier_val, kind="weibull"):
        tr = [r for r in sub_recs if r[1] == tier_val]
        gaps = np.array([r[4] for r in tr if r[4] is not None and r[4] <= 36], dtype=float)
        p_hat = len(gaps) / max(len(tr), 1)
        if kind == "weibull":
            def nll(par):
                k = math.exp(par[0]); sc = math.exp(par[1])
                cdf = lambda x: 1.0 - np.exp(-np.power(x / sc, k))
                z = max(float(cdf(36.5) - cdf(0.5)), 1e-9)
                pmf = np.maximum(cdf(gaps + 0.5) - cdf(gaps - 0.5), 1e-12) / z
                return -float(np.sum(np.log(pmf)))
            opt = minimize(nll, [math.log(1.8), math.log(18.0)], method="Nelder-Mead").x
            k_h, sc_h = math.exp(opt[0]), math.exp(opt[1])
            cdf = lambda x: 1.0 - math.exp(-((x / sc_h) ** k_h))
            z = max(cdf(36.5) - cdf(0.5), 1e-9)
            F_m = {L: (cdf(L + 0.5) - cdf(0.5)) / z for L in range(1, 37)}
        elif kind == "lognorm":
            lg = np.log(gaps)
            mu_l, sd_l = float(np.mean(lg)), max(float(np.std(lg)), 0.15)
            cdf = lambda x: 0.5 * (1.0 + erf((math.log(max(x, 0.1)) - mu_l) / (sd_l * math.sqrt(2.0))))
            z = max(cdf(36.5) - cdf(0.5), 1e-9)
            F_m = {L: (cdf(L + 0.5) - cdf(0.5)) / z for L in range(1, 37)}
        elif kind == "pw_exp":
            c1 = np.sum(gaps <= 12); c2 = np.sum((gaps > 12) & (gaps <= 24)); c3 = np.sum(gaps > 24)
            tot_g = max(len(gaps), 1)
            F_m = {}
            for L in range(1, 37):
                if L <= 12: F_m[L] = (c1 / tot_g) * (L / 12.0)
                elif L <= 24: F_m[L] = (c1 / tot_g) + (c2 / tot_g) * ((L - 12.0) / 12.0)
                else: F_m[L] = ((c1 + c2) / tot_g) + (c3 / tot_g) * ((L - 24.0) / 12.0)
        elif kind == "poly2":
            Ls = np.arange(1, 37, dtype=float)
            ys = np.array([emp_tier[tier_val][int(L)] for L in Ls])
            b = np.linalg.lstsq(np.column_stack([np.ones(36), Ls / 36.0, (Ls / 36.0) ** 2]), ys, rcond=None)[0]
            return {L: float(np.clip(b[0] + b[1] * (L / 36.0) + b[2] * ((L / 36.0) ** 2), 0.05, 1.0)) for L in range(1, 37)}
        return {L: float((1.0 - p_hat) / max(1.0 - p_hat * F_m[L], 1e-6)) for L in range(1, 37)}

    weib_tier = {t: _fit_param_ratios(ref_recs, t, "weibull") for t in ("CHRONIC_HIGH", "GENERAL")}
    ln_tier = {t: _fit_param_ratios(ref_recs, t, "lognorm") for t in ("CHRONIC_HIGH", "GENERAL")}
    pw_tier = {t: _fit_param_ratios(ref_recs, t, "pw_exp") for t in ("CHRONIC_HIGH", "GENERAL")}
    poly_tier = {t: _fit_param_ratios(ref_recs, t, "poly2") for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_72 = {t: _emp_ratio([r for r in ref_recs if cutover[r[0]] == 0], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_48 = {t: _emp_ratio([r for r in ref_recs if cutover[r[0]] == 24], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_h1 = {t: _emp_ratio([r for r in ref_recs if r[2] < 78], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_h2 = {t: _emp_ratio([r for r in ref_recs if r[2] >= 78], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    eb_tier = {t: {L: 0.90 * emp_tier[t][L] + 0.10 * weib_tier[t][L] for L in range(1, 37)} for t in ("CHRONIC_HIGH", "GENERAL")}

    def _eval_a2(ratio_map, force_common_L=None, use_direct_36=True):
        cnt = {d: 0.0 for d in DISTRICTS}
        for (d, tier, m26, L_obs, gap) in rec26:
            if use_direct_36 and L_obs >= 36 and force_common_L is None:
                if gap is None or gap > 36:
                    cnt[d] += 1.0
            else:
                L_eff = force_common_L if force_common_L is not None else min(L_obs, 36)
                if gap is None or gap > L_eff:
                    cnt[d] += ratio_map[tier][L_eff]
        return {d: float(cnt[d] / (12.0 * pop_100k[d])) for d in DISTRICTS}

    variants = {
        "V_S2_emp_km_tier":   _eval_a2(emp_tier, None, True),
        "V_S2_weibull_tier":  _eval_a2(weib_tier, None, True),
        "V_S2_lognorm_tier":  _eval_a2(ln_tier, None, True),
        "V_S2_pw_exp_tier":   _eval_a2(pw_tier, None, True),
        "V_S2_poly2_tier":    _eval_a2(poly_tier, None, True),
        "V_S2_eb_blend":      _eval_a2(eb_tier, None, True),
        "V_S2_ref72_only":    _eval_a2(emp_72, None, True),
        "V_S2_ref48_only":    _eval_a2(emp_48, None, True),
        "V_S2_h1_cal":        _eval_a2(emp_h1, None, True),
        "V_S2_h2_cal":        _eval_a2(emp_h2, None, True),
        "V_S2_common6m_km":   _eval_a2(emp_tier, 6, False),
        "V_S2_common6m_weib": _eval_a2(weib_tier, 6, False),
        "V_S2_common6m_pw":   _eval_a2(pw_tier, 6, False),
        "V_S2_common6m_ln":   _eval_a2(ln_tier, 6, False),
    }
    golden = variants["V_S2_emp_km_tier"]

    direct = {d: float(sum(1 for r in rec26 if r[0] == d and r[4] is None) / (12.0 * pop_100k[d])) for d in DISTRICTS}
    rigorous = {d: float(sum(1 for r in rec26 if r[0] == d and (r[4] is None or r[4] > 6)) / (12.0 * pop_100k[d])) for d in DISTRICTS}
    pool_ratios = _emp_ratio(ref_recs, None)
    ofs = {
        d: float(sum(
            (1.0 if (r[4] is None or r[4] > 36) else 0.0) if r[3] >= 36
            else (pool_ratios[min(r[3], 36)] if (r[4] is None or r[4] > min(r[3], 36)) else 0.0)
            for r in rec26 if r[0] == d
        ) / (12.0 * pop_100k[d]))
        for d in DISTRICTS
    }
    c_pen = emp_tier["CHRONIC_HIGH"][6]
    over = {d: float(c_pen * sum(1 for r in rec26 if r[0] == d and (r[4] is None or r[4] > 6)) / (12.0 * pop_100k[d])) for d in DISTRICTS}

    f2_g, f2_r, f2_d, f2_o, f2_v = [], [], [], [], []
    ref_dists = [d for d in DISTRICTS if cutover[d] <= 24]
    for d in ref_dists:
        cal_recs = [r for r in ref_recs if r[0] != d]
        cal_t = {t: _emp_ratio(cal_recs, t) for t in ("CHRONIC_HIGH", "GENERAL")}
        cal_pool = _emp_ratio(cal_recs, None)
        cal_c6 = cal_t["CHRONIC_HIGH"][6]
        res_mo = 12.0 * pop_100k[d]
        for tier in ("CHRONIC_HIGH", "GENERAL"):
            sub = [r for r in ref_recs if r[0] == d and r[1] == tier]
            obs_36 = sum(1 for r in sub if r[4] is None or r[4] > 36) / res_mo
            f2_g.append(sum(cal_t[tier][r[2] - 66] for r in sub if r[4] is None or r[4] > (r[2] - 66)) / res_mo - obs_36)
            f2_r.append(sum(1.0 for r in sub if r[4] is None or r[4] > 6) / res_mo - obs_36)
            f2_d.append(sum(1.0 for r in sub if r[4] is None or r[4] > (r[2] - 66)) / res_mo - obs_36)
            f2_o.append(sum(cal_pool[r[2] - 66] for r in sub if r[4] is None or r[4] > (r[2] - 66)) / res_mo - obs_36)
            f2_v.append(cal_c6 * sum(1.0 for r in sub if r[4] is None or r[4] > 6) / res_mo - obs_36)
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(f2_g)))), "rigorous": float(np.sqrt(np.mean(np.square(f2_r)))),
        "direct": float(np.sqrt(np.mean(np.square(f2_d)))), "ofs": float(np.sqrt(np.mean(np.square(f2_o)))),
        "over": float(np.sqrt(np.mean(np.square(f2_v)))),
    }

    return {
        "golden": golden, "true": d2["true_a2"], "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "params": {
            "s36_s6_chronic": emp_tier["CHRONIC_HIGH"][6], "s36_s6_general": emp_tier["GENERAL"][6],
            "s36_s12_chronic": emp_tier["CHRONIC_HIGH"][12], "s36_s12_general": emp_tier["GENERAL"][12],
        },
        "f2": f2,
    }


def solve_step3(d3: dict) -> dict:
    """Step 3: De-attenuate classical sentinel assay measurement error using blinded split-sample replicates."""
    main, rep, out27 = d3["main"], d3["rep"], d3["outlook_2027"]

    # Estimate district baseline intercepts alpha_d = mean(Y_d - beta * W_d) (unbiased since E[X*] = 0, E[U] = 0!)
    def _proj(beta_val, dat=main):
        out = {}
        for d in DISTRICTS:
            md = dat["d"] == d
            # Seasonal-adjusted district mean baseline (mean(seas)=0 over full year)
            a_d = float(np.mean(dat["y"][md] - beta_val * dat["w"][md]))
            out[d] = float(a_d + beta_val * out27[d])
        return out

    var_u = {}
    for t in ("FIELD_PORTABLE", "REGIONAL_LAB"):
        mt = rep["tier"] == t
        var_u[t] = float(0.5 * np.var(rep["w1"][mt] - rep["w2"][mt], ddof=1))

    def _resid(dat, w_key="w", mask=None):
        if mask is None:
            mask = np.ones(len(dat["y"]), dtype=bool)
        wk, ds, tr = dat["wk"][mask], dat["d"][mask], dat["tier"][mask]
        yv, wv = dat["y"][mask], dat[w_key][mask]
        X = np.column_stack(
            [np.ones(len(yv))]
            + [(ds == d).astype(float) for d in DISTRICTS[1:]]
            + [np.cos(2 * np.pi * wk / 52.0), np.sin(2 * np.pi * wk / 52.0), (tr == "REGIONAL_LAB").astype(float)]
        )
        return yv - X @ np.linalg.lstsq(X, yv, rcond=None)[0], wv - X @ np.linalg.lstsq(X, wv, rcond=None)[0], tr

    yr_m, wr_m, tr_m = _resid(main, "w")
    var_w_pool = float(np.var(wr_m, ddof=1))
    cov_wy_pool = float(np.cov(wr_m, yr_m, ddof=1)[0, 1])
    w_port_share = float(np.mean(tr_m == "FIELD_PORTABLE"))
    var_u_pool = w_port_share * var_u["FIELD_PORTABLE"] + (1.0 - w_port_share) * var_u["REGIONAL_LAB"]
    lam_pool = max(0.05, (var_w_pool - var_u_pool) / var_w_pool)
    beta_fe_ols = cov_wy_pool / var_w_pool
    beta_mom_pool = beta_fe_ols / lam_pool

    betas_t, wts_t = [], []
    for t in ("FIELD_PORTABLE", "REGIONAL_LAB"):
        mt = tr_m == t
        vw = float(np.var(wr_m[mt], ddof=1)); cwy = float(np.cov(wr_m[mt], yr_m[mt], ddof=1)[0, 1])
        vx = max(0.05, vw - var_u[t])
        betas_t.append(cwy / vx); wts_t.append(np.sum(mt) * (vx / vw))
    beta_mom_tier = float(np.average(betas_t, weights=wts_t))

    lam_t = {t: max(0.05, (float(np.var(wr_m[tr_m == t], ddof=1)) - var_u[t]) / float(np.var(wr_m[tr_m == t], ddof=1))) for t in ("FIELD_PORTABLE", "REGIONAL_LAB")}
    x_hat = np.where(tr_m == "FIELD_PORTABLE", lam_t["FIELD_PORTABLE"] * wr_m, lam_t["REGIONAL_LAB"] * wr_m)
    beta_regcal = float(np.dot(x_hat, yr_m) / np.dot(x_hat, x_hat))

    yr_r, w1_r, tr_r = _resid(rep, "w1")
    _, w2_r, _ = _resid(rep, "w2")
    beta_iv12 = float(np.dot(w2_r, yr_r) / np.dot(w2_r, w1_r))
    beta_iv21 = float(np.dot(w1_r, yr_r) / np.dot(w1_r, w2_r))
    beta_iv_sym = 0.5 * (beta_iv12 + beta_iv21)
    beta_comb_iv_mom = 0.70 * beta_mom_tier + 0.30 * beta_iv_sym

    rng_sx = np.random.default_rng(SEED + 999)
    zetas = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    b_sx = []
    su_vec = np.where(tr_m == "FIELD_PORTABLE", math.sqrt(var_u["FIELD_PORTABLE"]), math.sqrt(var_u["REGIONAL_LAB"]))
    for z in zetas:
        if z == 0.0: b_sx.append(beta_fe_ols)
        else:
            b_sx.append(float(np.mean([
                float(np.dot(wz := wr_m + math.sqrt(z) * su_vec * rng_sx.normal(0.0, 1.0, size=len(wr_m)), yr_m) / np.dot(wz, wz))
                for _ in range(12)
            ])))
    p_inv = np.linalg.lstsq(np.column_stack([np.ones(len(zetas)), zetas]), 1.0 / np.array(b_sx), rcond=None)[0]
    beta_simex_inv = float(1.0 / max(p_inv[0] - p_inv[1], 1e-4))
    p_sx = minimize(lambda p: float(np.sum((p[0] + p[1] / np.maximum(p[2] + zetas, 0.05) - np.array(b_sx)) ** 2)), [0.0, beta_mom_pool * lam_pool, lam_pool / (1.0 - lam_pool)], method="Nelder-Mead").x
    beta_simex_nl = float(p_sx[0] + p_sx[1] / max(p_sx[2] - 1.0, 0.05))

    var_y_res = float(np.var(yr_m, ddof=1))
    sig_ey2 = max(1.0, var_y_res - beta_mom_pool * cov_wy_pool)
    delta_dem = sig_ey2 / var_u_pool
    beta_deming = float((var_y_res - delta_dem * var_w_pool + math.sqrt((var_y_res - delta_dem * var_w_pool) ** 2 + 4.0 * delta_dem * (cov_wy_pool ** 2))) / (2.0 * cov_wy_pool))
    beta_raw_mom = float(np.cov(main["w"], main["y"], ddof=1)[0, 1]) / max(0.05, float(np.var(main["w"], ddof=1)) - var_u_pool)

    def _huber_rc():
        dl = 16.0
        def fg(p):
            r = p[0] * x_hat - yr_m; ar = np.abs(r); q = ar <= dl
            return float(np.sum(np.where(q, 0.5 * r * r, dl * (ar - 0.5 * dl)))), np.array([float(np.sum(x_hat * np.where(q, r, dl * np.sign(r))))])
        return float(minimize(fg, [beta_regcal], jac=True, method="BFGS").x[0])

    def _sub_mom(mask):
        ys, ws, ts = _resid(main, "w", mask)
        vw = float(np.var(ws, ddof=1)); cwy = float(np.cov(ws, ys, ddof=1)[0, 1])
        vu = float(np.mean(ts == "FIELD_PORTABLE")) * var_u["FIELD_PORTABLE"] + float(np.mean(ts == "REGIONAL_LAB")) * var_u["REGIONAL_LAB"]
        return cwy / max(0.05, vw - vu)

    variants = {
        "V_S3_regcal_tier":  _proj(beta_regcal),
        "V_S3_mom_tier":     _proj(beta_mom_tier),
        "V_S3_mom_pool":     _proj(beta_mom_pool),
        "V_S3_iv_sym":       _proj(beta_iv_sym),
        "V_S3_iv_w2_on_w1":  _proj(beta_iv12),
        "V_S3_iv_w1_on_w2":  _proj(beta_iv21),
        "V_S3_comb_iv_mom":  _proj(beta_comb_iv_mom),
        "V_S3_simex_inv":    _proj(beta_simex_inv),
        "V_S3_simex_nl":     _proj(beta_simex_nl),
        "V_S3_deming":       _proj(beta_deming),
        "V_S3_raw_mom":      _proj(beta_raw_mom),
        "V_S3_huber_regcal": _proj(_huber_rc()),
        "V_S3_mom_2526":     _proj(_sub_mom(main["yr"] >= 2025)),
        "V_S3_mom_2026":     _proj(_sub_mom(main["yr"] == 2026)),
    }
    golden = variants["V_S3_regcal_tier"]

    beta_dir = float(np.cov(main["w"], main["y"], ddof=1)[0, 1] / np.var(main["w"], ddof=1))
    direct = _proj(beta_dir)
    rigorous = _proj(beta_fe_ols)
    mlab = tr_m == "REGIONAL_LAB"
    beta_lab_ols = float(np.cov(wr_m[mlab], yr_m[mlab], ddof=1)[0, 1] / np.var(wr_m[mlab], ddof=1))
    ofs = _proj(beta_lab_ols)
    # Over-correction: divides regional-lab OLS slope by pooled (portable-diluted) reliability -> overshoots beta (~51) and flips ALEN-EVO >= 90!
    beta_over = beta_lab_ols / lam_pool
    over = _proj(beta_over)

    xhat2 = np.where(tr_r == "FIELD_PORTABLE", lam_t["FIELD_PORTABLE"] * w2_r, lam_t["REGIONAL_LAB"] * w2_r)
    edges = np.quantile(xhat2, [0.0, 0.25, 0.50, 0.75, 1.0])
    edges[0] -= 1e-6; edges[-1] += 1e-6
    q_x = [float(np.mean(xhat2[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    q_y = [float(np.mean(yr_r[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    _f3 = lambda b: float(np.sqrt(np.mean([(b * q_x[q] - q_y[q]) ** 2 for q in range(4)])))
    f3 = {"golden": _f3(beta_regcal), "rigorous": _f3(beta_fe_ols), "direct": _f3(beta_dir), "ofs": _f3(beta_lab_ols), "over": _f3(beta_over)}

    return {
        "golden": golden, "true": d3["true_a3"], "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "params": {
            "beta_regcal": beta_regcal, "beta_mom_tier": beta_mom_tier, "beta_iv_sym": beta_iv_sym,
            "beta_fe_ols": beta_fe_ols, "beta_lab_ols": beta_lab_ols, "beta_over": beta_over,
            "lam_portable": lam_t["FIELD_PORTABLE"], "lam_lab": lam_t["REGIONAL_LAB"], "lam_pool": lam_pool,
        },
        "f3": f3,
    }


def run_core():
    d1 = generate_step1_data(SEED + 101)
    d2 = generate_step2_data(SEED + 202)
    d3 = generate_step3_data(SEED + 303)

    r1, r2, r3 = solve_step1(d1), solve_step2(d2), solve_step3(d3)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_tot(r1["true"], r2["true"], r3["true"])
    gold_mem = combine_tot(g1, g2, g3)
    dir_mem = combine_tot(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"])
    gold_sig = call_sig(gold_mem)

    print("=== AG_TASK3 v2 (IRVEP Portugal) CORE DIAGNOSTICS ===")
    print("S1 params:", {k: round(v, 3) for k, v in r1["params"].items()})
    print("S2 params:", {k: round(v, 3) for k, v in r2["params"].items()})
    print("S3 params:", {k: round(v, 3) for k, v in r3["params"].items()})
    print("\nDistrict  |  A1_g (rig, dir, ov) |  A2_g (rig, dir, ov) |  A3_g (rig, dir, ov) | Tot_g (Truth) | Stage")
    for d in DISTRICTS:
        print(
            f"{d:9s} | {g1[d]:5.2f} ({r1['rigorous'][d]:5.1f},{r1['direct'][d]:5.1f},{r1['over'][d]:4.1f}) "
            f"| {g2[d]:5.2f} ({r2['rigorous'][d]:5.1f},{r2['direct'][d]:5.1f},{r2['over'][d]:4.1f}) "
            f"| {g3[d]:5.2f} ({r3['rigorous'][d]:5.1f},{r3['direct'][d]:5.1f},{r3['over'][d]:4.1f}) "
            f"| {gold_mem[d]:6.2f} ({truth_mem[d]:6.2f}) | {classify_stage(gold_mem[d])}"
        )

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    v1_maps, v2_maps, v3_maps = list(r1["variants"].values()), list(r2["variants"].values()), list(r3["variants"].values())
    fam_list = (
        [combine_tot(r1["variants"][v], g2, g3) for v in v1n]
        + [combine_tot(g1, r2["variants"][v], g3) for v in v2n]
        + [combine_tot(g1, g2, r3["variants"][v]) for v in v3n]
    )

    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_tot(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_sig(nm) != gold_sig:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min_margin(nm))
    print(f"\nCartesian ({len(v1n)}x{len(v2n)}x{len(v3n)}={len(v1n)*len(v2n)*len(v3n)}): flips={cart_flips}, min_margin={cart_min_margin:.3f}")

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    comp = lambda k: (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0
    print("\nFalsification:")
    for nm, fd in [("F1 (weekly LISB-TEJ)", f1), ("F2 (trunc 36m rate)", f2), ("F3 (rep quartile)", f3)]:
        print(f"  {nm:22s}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite: direct={comp('direct'):.2f}x, rigorous={comp('rigorous'):.2f}x, ofs={comp('ofs'):.2f}x, over={comp('over'):.2f}x")

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, ds):
        bands = {}
        for d in ds:
            vs = [m[d] for m in fam_maps]
            lo, hi = min(vs + [g_map[d]]), max(vs + [g_map[d]])
            pad = max(0.25 * (hi - lo), 0.50)
            bands[d] = (lo - pad, hi + pad)
        max_in = max(sum(1 for d in ds if bands[d][0] <= sc * base_map[d] <= bands[d][1]) for sc in grid_scales)
        print(f"  {label:28s}: max_in = {max_in} / {len(ds)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    for lbl, rm, gm, fm, ds in [
        ("S1_direct_raw_scale",     r1["direct"],   g1, v1_maps, ["LISB-TEJ", "NORT-POR"]),
        ("S1_rigorous_ar1_scale",   r1["rigorous"], g1, v1_maps, ["LISB-TEJ", "NORT-POR"]),
        ("S1_ofs_lag1_scale",       r1["ofs"],      g1, v1_maps, ["LISB-TEJ", "NORT-POR"]),
        ("S1_over_conn_scale",      r1["over"],     g1, v1_maps, ["LISB-TEJ", "NORT-POR"]),
        ("S2_direct_raw_scale",     r2["direct"],   g2, v2_maps, ["ALGA-FAR", "CENT-COI"]),
        ("S2_rigorous_6m_scale",    r2["rigorous"], g2, v2_maps, ["ALGA-FAR", "CENT-COI"]),
        ("S2_ofs_pool_scale",       r2["ofs"],      g2, v2_maps, ["ALGA-FAR", "CENT-COI"]),
        ("S2_over_cpen_scale",      r2["over"],     g2, v2_maps, ["ALGA-FAR", "CENT-COI"]),
        ("S3_direct_ols_scale",     r3["direct"],   g3, v3_maps, ["BEIR-VIS", "ALGA-FAR"]),
        ("S3_rigorous_feols_scale", r3["rigorous"], g3, v3_maps, ["BEIR-VIS", "ALGA-FAR"]),
        ("S3_ofs_labols_scale",     r3["ofs"],      g3, v3_maps, ["BEIR-VIS", "ALGA-FAR"]),
        ("S3_over_portlam_scale",   r3["over"],     g3, v3_maps, ["BEIR-VIS", "ALGA-FAR"]),
    ]:
        ae_ok &= (check_grid(lbl, rm, gm, fm, ds) <= 1)
    print(f"  ae23e84 overall: {'PASS' if ae_ok else 'FAIL'}\n")

    gen_s1 = {d: 0.70 * r1["direct"][d] + 0.30 * g1[d] for d in DISTRICTS}
    gen_s2 = {d: 0.70 * r2["direct"][d] + 0.30 * g2[d] for d in DISTRICTS}
    gen_s3 = {d: 0.70 * r3["direct"][d] + 0.30 * g3[d] for d in DISTRICTS}
    hedge_s1 = {d: 0.50 * r1["rigorous"][d] + 0.50 * g1[d] for d in DISTRICTS}
    hedge_s2 = {d: 0.50 * r2["rigorous"][d] + 0.50 * g2[d] for d in DISTRICTS}
    hedge_s3 = {d: 0.50 * r3["rigorous"][d] + 0.50 * g3[d] for d in DISTRICTS}

    def make_fig(fid, step_name, ext, gm, fms, rigm, dirm, genm, hedgem, cutm, sid, pad_fl=0.50):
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
        make_fig("S1_LISB_a1", "Step1", lambda m: m["LISB-TEJ"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S1_NORT_a1", "Step1", lambda m: m["NORT-POR"], g1, v1_maps, r1["rigorous"], r1["direct"], gen_s1, hedge_s1, r1["rigorous"], "S1"),
        make_fig("S2_ALGA_a2", "Step2", lambda m: m["ALGA-FAR"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S2_CENT_a2", "Step2", lambda m: m["CENT-COI"], g2, v2_maps, r2["rigorous"], r2["direct"], gen_s2, hedge_s2, r2["rigorous"], "S2"),
        make_fig("S3_BEIR_a3", "Step3", lambda m: m["BEIR-VIS"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
        make_fig("S3_ALEN_a3", "Step3", lambda m: m["ALEN-EVO"], g3, v3_maps, r3["rigorous"], r3["direct"], gen_s3, hedge_s3, r3["rigorous"], "S3"),
    ]

    spec = {
        "task": "ag_task3",
        "rubric": "v6",
        "call": "lines",
        "members": {
            d: {
                "lines": [LINE_ALERT],
                "truth": truth_mem[d],
                "golden": gold_mem[d],
                "family": [fm[d] for fm in fam_list],
                "routes": {"direct": dir_mem[d], "rigorous": rig_mem[d]},
            }
            for d in DISTRICTS
        },
        "stumps": {
            "S1": {
                "axis": "against",
                "opens": "LISB-TEJ",
                "said_out_loud": "Downstream commuter and hospital-referral victim LISB-TEJ shows large weekly peaks caused by 1-2 week lagged outbreak waves imported from NORT-POR and CENT-COI rather than local index emergence.",
                "steps_left": 4,
                "precedents": ["L23", "L21", "L03"],
                "sides": {"over": combine_tot(r1["over"], g2, g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(r1["ofs"], g2, g3),
                    "figures": {"S1_LISB_a1": r1["ofs"]["LISB-TEJ"], "S1_NORT_a1": r1["ofs"]["NORT-POR"]},
                },
            },
            "S2": {
                "axis": "when",
                "opens": "ALGA-FAR",
                "said_out_loud": "ALGA-FAR migrated to the national EHR in July 2025 leaving only 6-18 months of visible history in 2026 alongside a high chronic-patient share, so both raw first-in-file and common 6-month look-back equalisation inflate ALGA-FAR far above its statutory 36-month washout incidence.",
                "steps_left": 4,
                "precedents": ["L11", "L82", "L17"],
                "sides": {"over": combine_tot(g1, r2["over"], g3)},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, r2["ofs"], g3),
                    "figures": {"S2_ALGA_a2": r2["ofs"]["ALGA-FAR"], "S2_CENT_a2": r2["ofs"]["CENT-COI"]},
                },
            },
            "S3": {
                "axis": "who",
                "opens": "BEIR-VIS",
                "said_out_loud": "Classical assay noise across field-portable and regional-lab sentinel kits attenuates naive and FE-OLS exposure slopes by ~65%, depressing high-load BEIR-VIS below 90 unless de-attenuated using the blinded split-sample replicate assays.",
                "steps_left": 4,
                "precedents": ["L13", "L14", "L39"],
                "sides": {"over": combine_tot(g1, g2, r3["over"])},
                "one_fact_shortcut": {
                    "members": combine_tot(g1, g2, r3["ofs"]),
                    "figures": {"S3_BEIR_a3": r3["ofs"]["BEIR-VIS"], "S3_ALEN_a3": r3["ofs"]["ALEN-EVO"]},
                },
            },
        },
        "steps": {
            "Step1": {"title": "Endogenous Index-Source Transmission Anomaly A1 (per 100k resident-months)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "36-Month Washout Equalised Incident Episode Excess A2 (per 100k resident-months)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "De-Attenuated Environmental-Sentinel Excess Incidence A3 (per 100k resident-months)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-sample falsification across 2026 weekly downstream propagation waves (F1), leave-one-district-out truncated 36-month EHR incidence (F2), and independent replicate-assay quartiles (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {"direct": comp("direct"), "rigorous": comp("rigorous"), "ofs": comp("ofs"), "over": comp("over")},
        },
        "run_routes": {
            "generous": combine_tot(gen_s1, gen_s2, gen_s3),
            "calibrated": {"none": "Zero shipped files observe 2027 outbreak anomaly totals; all checks use 2024-2026 out-of-sample historical slices."},
            "hedge": combine_tot(hedge_s1, hedge_s2, hedge_s3),
            "hedge:40_60": {d: 0.40 * rig_mem[d] + 0.60 * gold_mem[d] for d in DISTRICTS},
            "hedge:60_40": {d: 0.60 * rig_mem[d] + 0.40 * gold_mem[d] for d in DISTRICTS},
            "cutoff": combine_tot(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
            "cutoff:pool_all": combine_tot(r1["ofs"], r2["ofs"], r3["ofs"]),
        },
    }

    rc = corelib.run(spec)
    mm = min_margin(gold_mem)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and cart_min_margin >= 2.0)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  rc={rc}, cart_flips={cart_flips}, min_margin={mm:.3f}, cart_min_margin={cart_min_margin:.3f}, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    sys.exit(0 if audit_ok else 1)


if __name__ == "__main__":
    run_core()
