#!/usr/bin/env python3
"""task33 architecture 9 (v9) core: Andean University Radiometry Consortium (AURC), Chile.

Network-Wide Primary Reference Recalibration Timing Optimization across six northern Chilean
high-altitude solar radiometry observatories:
  Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff.

Decision (multi_period_trajectory_or_timing / timing_or_schedule_choice):
  Following the 2027-Q2 baseline certification, choose ONE scheduled campaign quarter q*
  (equivalently the recurring primary recalibration interval q in {2, 3, ..., 11} operating
  quarters, spanning 2027-Q4 through 2030-Q1) to execute AURC's network-wide primary reference
  recalibration campaign, minimizing annualized equivalent quality-assurance cost J(q)
  (CLP millions/year):
      J(q) = (4/q) * [
                 K_mob
               + c_bb * sum_{s=1}^{6} w_s * Q90_s(d_s)^2
               + sum_{k=1}^{q} (
                     (1/4) * c_spec * (H_up * m_up(k) + H_down * m_down(k))
                   + c_disp * sum_{s=1}^{6} N_up_s(k)
                 )
             ]
  Members in corelib (call="top_k", k=1) are the 10 candidate scheduled quarters
  Q02_2027Q4..Q11_2030Q1 scored by annualized net QA value (-J(q)).

Three strictly independent ALL-HARD analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF)
on three genuinely OPEN, zero-collision lessons (0 closed strategies OS-01..OS-55,
0 approved/submitted/RUNS/retired lesson reuse, 0 house-template tells):

  Step 1 (S1, axis=what, dated_cause_by_own_metric -- RETAINED PROVEN BULLETPROOF):
    Annualized primary spectral-tracker fault hours by originating observatory and tier
    (upstream quiet reference backbone H_up vs downstream high-gain receivers H_down).
    Directed 3-hour lagged cascades from quiet slow-ramping upstream benches into noisy
    high-gain downstream receivers (2.4x gain, ~54% sub-15 W/m^2 precursors) cause victims
    to alarm earlier and peak higher behind a shared regional synoptic aerosol field
    (sigma_W = 13.5 W/m^2). Stripping shared synoptic variation and dating earliest sustained
    own-norm departures reverses Huasco Bench vs Taltal Bluff and nearly triples H_up.

  Step 2 (S2, axis=against, structural_quantile_ivqr_scale_shift -- VIRGIN):
    Structural 90th-percentile clear-sky broadband pyranometer calibration-drift excursion
    Q90_s(d_s) (W/m^2) governing post-recalibration dome re-equilibration quality loss under
    AURC's planned dome-heater duty-cycle schedule. Dome heater duty D is endogenously raised
    during latent dome-condensation episodes under a power-headroom constraint driven by
    exogenous station solar-battery reserve Z, while dome heating has slight positive mean
    thermal warming (beta_0 = +0.080) paired with strong upper-tail dispersion compression
    (beta_1 = -0.200 -> true beta(0.90) = -0.1763 W/m^2 per W). Naive OLS, QuantReg(0.90),
    and heteroskedastic location-scale MLE produce clean unimodal Gaussian residuals yet
    flip the slope sign; textbook 2SLS IV estimates positive mean warming (+0.08); forbidden
    plug-in QuantReg(Y ~ D_hat) and linear control-function QuantReg(Y ~ D + V_hat) both
    fail in the opposite direction. Only Chernozhukov-Hansen (2005) Instrumental-Variables
    Quantile Regression (IVQR) recovers exact structural Q90 across both upgraded high-altitude
    and eco-step-down observatories.

  Step 3 (S3, axis=when, rice_smooth_gaussian_level_crossing -- VIRGIN):
    Expected continuous-time live cavity-watchdog outward-crossing dispatches N_up_s(k) across
    each quarter k = 1..11 of the recalibration cycle as optical-window baseline offset
    mu_s(k) approaches equilibrium saturation toward the +-12.2 W/m^2 hardware comparator limit.
    Central SCADA logs synchronous 3-hour WMO synoptic snapshots of each observatory's smooth
    second-order thermal-balance residual (continuous-time Matern-3/2 / CAR(2) Gaussian process
    with heterogeneous thermal damping alpha_s). Discrete 3-hour crossing counts and discrete
    AR(2)/ARMA(2,1) models (with exact white Gaussian residuals) severely undercount sub-3h
    excursions; continuous-time OU SDE simulation diverges because lambda_2 = inf; naive
    finite-difference derivative Rice severely understates lambda_2. Only smooth continuous-time
    CAR(2)/Matern spectral-moment estimation paired with Rice's exact level-crossing rate
    recovers the true dispatch trajectory.
"""

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.special import gamma as gamma_fn
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 3309

OBSERVATORIES = [
    "Atacama Crest",
    "Copiapo Mesa",
    "Elqui Ridge",
    "Huasco Bench",
    "Pampa Salar",
    "Taltal Bluff",
]
N_OBS = len(OBSERVATORIES)
OBS_IDX = {name: i for i, name in enumerate(OBSERVATORIES)}

UPSTREAM_TIER = ["Atacama Crest", "Copiapo Mesa", "Elqui Ridge", "Huasco Bench"]
DOWNSTREAM_TIER = ["Pampa Salar", "Taltal Bluff"]
UPSTREAM_IDXS = [OBS_IDX[n] for n in UPSTREAM_TIER]
DOWNSTREAM_IDXS = [OBS_IDX[n] for n in DOWNSTREAM_TIER]

N_YEARS = 5
DAYS_PER_YEAR = 365
N_DAYS = N_YEARS * DAYS_PER_YEAR  # 1,825 days (2022-01-01 to 2026-12-31)

# ---------------------------------------------------------------------------
# Candidate Recalibration Campaign Quarters (q = 2..12 quarters post-2027Q2: FY2027/28-FY2029/30)
# ---------------------------------------------------------------------------
QUARTERS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
QUARTER_LABELS = {
    2: "2027-Q4", 3: "2028-Q1", 4: "2028-Q2", 5: "2028-Q3", 6: "2028-Q4",
    7: "2029-Q1", 8: "2029-Q2", 9: "2029-Q3", 10: "2029-Q4", 11: "2030-Q1", 12: "2030-Q2",
}
MEMBERS = [f"Q{q:02d}_{QUARTER_LABELS[q].replace('-', '')}" for q in QUARTERS]
Q_BY_MEMBER = {f"Q{q:02d}_{QUARTER_LABELS[q].replace('-', '')}": q for q in QUARTERS}

# Pinned economic parameters (CLP millions, filed in AURC_Recalibration_Governance_FY27.pdf)
K_MOB_M = 1480.0    # CLP 1,480.0 M fixed mobilization per network recalibration campaign
C_BB_M = 1.32       # CLP 1.32 M per weighted (W/m^2)^2 campaign dome re-equilibration uncertainty factor
C_SPEC_M = 2.02     # CLP 2.02 M per unflagged primary spectral-tracker fault-hour equivalent
C_DISP_M = 1.04     # CLP 1.04 M per remote Andean cavity-watchdog field-verification dispatch

# Pinned station solar-capacity weights for broadband quadratic uncertainty loss (sum = 1.0)
STATION_WEIGHTS = np.array([0.24, 0.08, 0.22, 0.20, 0.18, 0.08])

# Pinned ISO-9060 quarterly optical-miss probability curves m_up(k), m_down(k) in (0, 1)
# for k = 1..12 quarters since last network recalibration (radiometry_ops_schedule_FY27.xlsx)
M_UP_K = {
    1: 0.020, 2: 0.035, 3: 0.060, 4: 0.105, 5: 0.185,
    6: 0.305, 7: 0.580, 8: 0.810, 9: 0.900, 10: 0.945, 11: 0.968, 12: 0.978,
}
M_DOWN_K = {
    1: 0.012, 2: 0.015, 3: 0.019, 4: 0.024, 5: 0.030,
    6: 0.038, 7: 0.047, 8: 0.058, 9: 0.070, 10: 0.082, 11: 0.095, 12: 0.108,
}

# ---------------------------------------------------------------------------
# Step 1 (S1) parameters: Spectral tracker cascades (dated_cause_by_own_metric)
# ---------------------------------------------------------------------------
HOURS_PER_DAY_S1 = 6
N_HOURS_S1 = N_DAYS * HOURS_PER_DAY_S1  # 10,950 daylight slots (65,700 obs-hour rows)
ALERT_THRESH_WM2 = 15.0
SYNOPTIC_RHO = 0.88
SYNOPTIC_SD = 13.5

S1_SIGMA_OBS = np.array([1.15, 1.18, 1.12, 1.08, 3.85, 4.00])
S1_DUTY_2027 = np.array([1.03, 0.98, 1.02, 1.05, 1.01, 0.97])

S1_CASCADES = [
    (OBS_IDX["Huasco Bench"],  OBS_IDX["Taltal Bluff"],  225.0, 3, 2.45, 0.56),
    (OBS_IDX["Elqui Ridge"],   OBS_IDX["Taltal Bluff"],   95.0, 3, 2.40, 0.52),
    (OBS_IDX["Copiapo Mesa"],  OBS_IDX["Pampa Salar"],   110.0, 3, 2.40, 0.54),
    (OBS_IDX["Atacama Crest"], OBS_IDX["Pampa Salar"],   125.0, 3, 2.38, 0.52),
]
S1_SOLO_HOURS = np.array([92.0, 56.0, 62.0, 66.0, 82.0, 54.0])
S1_REVERSE_COOCCUR = [
    (OBS_IDX["Taltal Bluff"],  OBS_IDX["Huasco Bench"],  24.0),
    (OBS_IDX["Pampa Salar"],   OBS_IDX["Copiapo Mesa"],  20.0),
]

# ---------------------------------------------------------------------------
# Step 2 (S2) parameters: Broadband Pyranometer IVQR (structural_quantile_ivqr_scale_shift)
# ---------------------------------------------------------------------------
N_CHECKS_S2_PER_OBS = 2000
N_CHECKS_S2 = N_OBS * N_CHECKS_S2_PER_OBS  # 12,000 dome-heater calibration checks (SQLite)
S2_TAU = 0.90
S2_Z_TAU = float(norm.ppf(S2_TAU))  # 1.2815515655

S2_ALPHA_OBS = np.array([1.20, 0.40, 1.00, 0.80, 1.10, 0.50])
S2_GAMMA_X = 2.40
S2_BETA_0 = 0.250      # positive mean thermal-warming offset -> textbook 2SLS IV estimates +0.25!
S2_SIGMA_0 = 32.50     # baseline dispersion at D = 0 W
S2_BETA_1 = -0.335     # strong upper-tail dispersion compression -> true beta(0.90) = -0.17932 W/m^2/W
S2_RHO_ENDOG = 0.88    # strong endogenous correlation between heater duty and condensation severity W

# Planned FY2027/28-FY2029/30 dome-heater duty schedule (W) per observatory:
# 4 high-altitude solar observatories UPGRADE to 72..78 W (true Q90 drops sharply,
# while naive QuantReg and textbook 2SLS predict a surge!), whereas
# 2 coastal/mid-altitude sites step DOWN to 18..20 W eco duty (true Q90 rises sharply,
# while naive QuantReg predicts a drop!).
S2_D_PLAN_2027 = np.array([78.0, 18.0, 76.0, 72.0, 74.0, 20.0])

# ---------------------------------------------------------------------------
# Step 3 (S3) parameters: Cavity Watchdog Continuous Upcrossings (rice_smooth_gaussian_level_crossing)
# ---------------------------------------------------------------------------
S3_DT_H = 4.0                      # 4-hour synchronous WMO/SCADA snapshots (6 per day)
S3_N_SNAPS = N_DAYS * 6            # 10,950 contiguous 4-hour snapshots/station (65,700 rows total)
S3_HOURS_PER_Q = 2190.0            # 8,760 / 4 continuous operating hours per quarter
S3_BARRIER_U0 = 12.2               # Hardware comparator threshold +-12.2 W/m^2 (two-sided outward crossings)

# Heterogeneous second-order thermal RC damping alpha_s (h^-1) and stationary SD sigma_s (W/m^2):
# Fast high-wind Andean cavities (alpha ~ 0.40..0.46 h^-1, alpha*dt ~ 1.60..1.84) vs
# slow sheltered coastal/basin cavities (alpha ~ 0.18..0.19 h^-1, alpha*dt ~ 0.72..0.76).
S3_SIGMA_OBS = np.array([4.35, 3.85, 4.20, 4.05, 4.15, 3.95])
S3_ALPHA_OBS = np.array([0.46, 0.19, 0.44, 0.40, 0.45, 0.18])

# Pinned Hill-saturating optical-window baseline drift curve per quarter k = 1..11
# mu_s(k) = S3_DRIFT_ASYMP[s] * ((k - 0.5)^2.5 / ((k - 0.5)^2.5 + 5.2^2.5))
# Exact 11-quarter table filed in radiometry_ops_schedule_FY27.xlsx (Cavity_Drift_Schedule)
S3_DRIFT_ASYMP = np.array([9.50, 6.30, 9.10, 8.70, 8.90, 6.50])
S3_DRIFT_K0 = 5.20
S3_DRIFT_POW = 2.50


def s3_mu_quarter(obs_i, k):
    x = float(k) - 0.5
    return float(S3_DRIFT_ASYMP[obs_i] * (x ** S3_DRIFT_POW) / (x ** S3_DRIFT_POW + S3_DRIFT_K0 ** S3_DRIFT_POW))


# ===========================================================================
# WORLD SIMULATION (independent per-step RNG streams)
# ===========================================================================

def _sim_step1(rng):
    W_t = np.zeros(N_HOURS_S1)
    innov_sd = SYNOPTIC_SD * math.sqrt(1.0 - SYNOPTIC_RHO ** 2)
    for t in range(1, N_HOURS_S1):
        W_t[t] = SYNOPTIC_RHO * W_t[t - 1] + rng.normal(0.0, innov_sd)

    obs_offset = np.array([1.8, -1.2, 0.9, -0.6, 1.4, -1.5])
    noise = rng.normal(0.0, S1_SIGMA_OBS[:, None], size=(N_OBS, N_HOURS_S1))
    signal = np.zeros((N_OBS, N_HOURS_S1))

    ep_specs = []
    for i in range(N_OBS):
        target_tot = S1_SOLO_HOURS[i] * N_YEARS
        acc = 0.0
        while acc < target_tot:
            dur = int(rng.integers(10, 20))
            if acc + dur > target_tot + 5:
                dur = max(8, int(round(target_tot - acc)))
            ep_specs.append(("solo", i, -1, dur, 0, 0.0, False))
            acc += dur
    for o_i, v_i, ann_h, lag, gain, sub15_p in S1_CASCADES:
        target_tot = ann_h * N_YEARS
        acc = 0.0
        while acc < target_tot:
            dur = int(rng.integers(12, 22))
            if acc + dur > target_tot + 5:
                dur = max(10, int(round(target_tot - acc)))
            ep_specs.append(("cascade", o_i, v_i, dur, lag, gain, bool(rng.random() < sub15_p)))
            acc += dur
    for v_i, o_i, ann_h in S1_REVERSE_COOCCUR:
        target_tot = ann_h * N_YEARS
        acc = 0.0
        while acc < target_tot:
            dur = int(rng.integers(10, 18))
            if acc + dur > target_tot + 5:
                dur = max(8, int(round(target_tot - acc)))
            ep_specs.append(("reverse", v_i, o_i, dur, 4, 0.0, False))
            acc += dur

    rng.shuffle(ep_specs)
    n_eps = len(ep_specs)
    slot_stride = (N_HOURS_S1 - 48) / float(n_eps)
    jitter_max = max(1, int(math.floor(slot_stride)) - 23)
    episodes = []
    true_hours_5yr = np.zeros(N_OBS)

    for idx, (kind, o_i, v_i, dur, lag, gain, is_sub15) in enumerate(ep_specs):
        slot_start = int(round(16.0 + idx * slot_stride))
        t0 = min(N_HOURS_S1 - 25, slot_start + int(rng.integers(0, jitter_max)))
        sgn_dir = 1.0 if rng.random() < 0.5 else -1.0
        true_hours_5yr[o_i] += dur

        alert_rows = []
        if kind == "solo":
            peak = float(rng.uniform(24.0, 34.0))
            for h in range(16):
                frac = min(1.0, (h + 1) / 4.0) if h < 12 else max(0.0, (16 - h) / 4.0)
                signal[o_i, t0 + h] += sgn_dir * peak * frac
            u = np.abs(signal[o_i, t0:t0 + 16] + noise[o_i, t0:t0 + 16])
            hits = np.where(u >= ALERT_THRESH_WM2)[0]
            alert_onset = t0 + (int(hits[0]) if len(hits) > 0 else 2)
            alert_rows.append({"obs": o_i, "alert_onset_h": alert_onset, "peak_wm2": float(np.max(u)), "peak_sign": int(sgn_dir)})
        elif kind == "cascade":
            peak_o = float(rng.uniform(11.8, 13.8)) if is_sub15 else float(rng.uniform(17.5, 20.0))
            prof_o = np.zeros(18)
            for h in range(18):
                prof_o[h] = peak_o * (h + 1) / 9.0 if h < 9 else (peak_o if h < 14 else peak_o * (18 - h) / 4.0)
            signal[o_i, t0:t0 + 18] += sgn_dir * prof_o
            prof_v = np.zeros(21)
            prof_v[lag:lag + 18] = gain * prof_o
            signal[v_i, t0:t0 + 21] += sgn_dir * prof_v

            obs_u_o = np.abs(signal[o_i, t0:t0 + 21] + noise[o_i, t0:t0 + 21])
            obs_u_v = np.abs(signal[v_i, t0:t0 + 21] + noise[v_i, t0:t0 + 21])
            v_hits = np.where(obs_u_v >= ALERT_THRESH_WM2)[0]
            v_onset = t0 + (int(v_hits[0]) if len(v_hits) > 0 else lag + 2)
            alert_rows.append({"obs": v_i, "alert_onset_h": v_onset, "peak_wm2": float(np.max(obs_u_v)), "peak_sign": int(sgn_dir)})
            if not is_sub15:
                o_hits = np.where(obs_u_o >= ALERT_THRESH_WM2)[0]
                o_onset = t0 + (int(o_hits[0]) if len(o_hits) > 0 else 8)
                alert_rows.append({"obs": o_i, "alert_onset_h": o_onset, "peak_wm2": float(np.max(obs_u_o)), "peak_sign": int(sgn_dir)})
        elif kind == "reverse":
            peak_first = float(rng.uniform(26.0, 34.0))
            for h in range(14):
                frac = min(1.0, (h + 1) / 3.0) if h < 10 else max(0.0, (14 - h) / 4.0)
                signal[o_i, t0 + h] += sgn_dir * peak_first * frac
            peak_second = float(rng.uniform(16.5, 19.0))
            for h in range(12):
                frac = min(1.0, (h + 1) / 3.0) if h < 8 else max(0.0, (12 - h) / 4.0)
                signal[v_i, t0 + lag + h] += sgn_dir * peak_second * frac
            u1 = np.abs(signal[o_i, t0:t0 + 18] + noise[o_i, t0:t0 + 18])
            u2 = np.abs(signal[v_i, t0:t0 + 18] + noise[v_i, t0:t0 + 18])
            h1 = np.where(u1 >= ALERT_THRESH_WM2)[0]
            h2 = np.where(u2 >= ALERT_THRESH_WM2)[0]
            alert_rows.append({"obs": o_i, "alert_onset_h": t0 + (int(h1[0]) if len(h1) > 0 else 1), "peak_wm2": float(np.max(u1)), "peak_sign": int(sgn_dir)})
            alert_rows.append({"obs": v_i, "alert_onset_h": t0 + (int(h2[0]) if len(h2) > 0 else lag + 2), "peak_wm2": float(np.max(u2)), "peak_sign": int(sgn_dir)})

        alert_rows.sort(key=lambda r: (r["alert_onset_h"], r["obs"]))
        episodes.append({
            "ep_id": f"EP{idx + 1:04d}",
            "kind": kind,
            "true_origin": o_i,
            "victim": v_i,
            "t0": t0,
            "dur_h": dur,
            "sgn": int(sgn_dir),
            "alert_rows": alert_rows,
        })

    R_obs = W_t[None, :] + obs_offset[:, None] + signal + noise
    truth_hours = {OBSERVATORIES[i]: float(true_hours_5yr[i] / N_YEARS * S1_DUTY_2027[i]) for i in range(N_OBS)}
    return {
        "R_obs": R_obs,
        "W_t": W_t,
        "episodes": episodes,
        "duty_2027": S1_DUTY_2027.copy(),
        "truth_hours": truth_hours,
        "truth_up": float(sum(truth_hours[n] for n in UPSTREAM_TIER)),
        "truth_down": float(sum(truth_hours[n] for n in DOWNSTREAM_TIER)),
    }


def _sim_step2(rng):
    obs = np.repeat(np.arange(N_OBS), N_CHECKS_S2_PER_OBS)
    X_amb = rng.normal(0.0, 1.0, size=N_CHECKS_S2)
    for i in range(N_OBS):
        sel = obs == i
        X_amb[sel] -= float(np.mean(X_amb[sel]))
    Z_bat = rng.uniform(-1.6, 1.6, size=N_CHECKS_S2)

    W = rng.normal(0.0, 1.0, size=N_CHECKS_S2)
    nu = rng.normal(0.0, 1.0, size=N_CHECKS_S2)
    V_endog = S2_RHO_ENDOG * W + math.sqrt(1.0 - S2_RHO_ENDOG ** 2) * nu

    headroom = 1.0 / (1.0 + np.exp(-(1.25 * Z_bat + 0.25 * X_amb)))
    D = np.clip(14.0 + 46.0 * headroom + 18.0 * (0.25 + headroom) * V_endog, 5.0, 88.0)

    sd_true = S2_SIGMA_0 + S2_BETA_1 * D
    assert float(np.min(sd_true)) > 2.0, "Strict rank invariance violated"
    Y = S2_ALPHA_OBS[obs] + S2_GAMMA_X * X_amb + S2_BETA_0 * D + sd_true * W

    truth_q90 = {}
    for i, name in enumerate(OBSERVATORIES):
        d_p = float(S2_D_PLAN_2027[i])
        truth_q90[name] = float(S2_ALPHA_OBS[i] + S2_BETA_0 * d_p + (S2_SIGMA_0 + S2_BETA_1 * d_p) * S2_Z_TAU)

    return {
        "obs": obs,
        "X_amb": X_amb,
        "Z_bat": Z_bat,
        "D": D,
        "Y": Y,
        "D_plan": S2_D_PLAN_2027.copy(),
        "truth_q90": truth_q90,
    }


def _rice_outward_quarter(sigma, omega_rms, mu, u0=S3_BARRIER_U0, hours_q=S3_HOURS_PER_Q):
    """Exact Rice (1944) expected outward crossings of |mu + X(t)| >= u0 over hours_q hours."""
    s2 = max(sigma * sigma, 1e-9)
    rate_h = (omega_rms / (2.0 * math.pi)) * (
        math.exp(-((u0 - mu) ** 2) / (2.0 * s2))
        + math.exp(-((u0 + mu) ** 2) / (2.0 * s2))
    )
    return float(hours_q * rate_h)


def _sim_matern32_exact(rng, n_steps, dt, sigma, alpha):
    e = math.exp(-alpha * dt)
    Phi = e * np.array([[1.0 + alpha * dt, dt], [-alpha * alpha * dt, 1.0 - alpha * dt]])
    P_inf = np.diag([sigma * sigma, (alpha * sigma) ** 2])
    Q = P_inf - Phi @ P_inf @ Phi.T
    L = np.linalg.cholesky(0.5 * (Q + Q.T))
    Z = rng.normal(0.0, 1.0, size=(n_steps, 2))
    S = np.zeros((n_steps, 2))
    S[0] = np.sqrt(np.diag(P_inf)) * Z[0]
    for t in range(1, n_steps):
        S[t] = Phi @ S[t - 1] + L @ Z[t]
    return S[:, 0]


def _sim_step3(rng):
    X_mat = np.zeros((N_OBS, S3_N_SNAPS))
    for i in range(N_OBS):
        X_mat[i] = _sim_matern32_exact(rng, S3_N_SNAPS, S3_DT_H, float(S3_SIGMA_OBS[i]), float(S3_ALPHA_OBS[i]))

    mu_table = np.array([[s3_mu_quarter(i, k) for k in range(1, max(QUARTERS) + 1)] for i in range(N_OBS)])
    truth_q_mat = np.zeros((N_OBS, max(QUARTERS)))
    for i in range(N_OBS):
        for k in range(1, max(QUARTERS) + 1):
            truth_q_mat[i, k - 1] = _rice_outward_quarter(float(S3_SIGMA_OBS[i]), float(S3_ALPHA_OBS[i]), float(mu_table[i, k - 1]))

    truth_q6 = {OBSERVATORIES[i]: float(truth_q_mat[i, 5]) for i in range(N_OBS)}
    return {
        "X_mat": X_mat,
        "dt_h": S3_DT_H,
        "mu_table": mu_table,
        "truth_q_mat": truth_q_mat,
        "truth_q6": truth_q6,
    }


def world(seed=SEED):
    ss = np.random.SeedSequence(seed)
    c1, c2, c3 = ss.spawn(3)
    return {
        "seed": seed,
        "s1": _sim_step1(np.random.default_rng(c1)),
        "s2": _sim_step2(np.random.default_rng(c2)),
        "s3": _sim_step3(np.random.default_rng(c3)),
    }


# ===========================================================================
# STEP 1 ESTIMATORS: Spectral Tracker Cascades (dated_cause_by_own_metric)
# ===========================================================================

def _s1_desynopt_and_norm(R_obs, episodes, syn_method="median", scale_method="mad"):
    R0 = R_obs - np.median(R_obs, axis=1, keepdims=True)
    if syn_method == "median":
        W_hat = np.median(R0, axis=0)
        U = R0 - W_hat[None, :]
    elif syn_method == "loo_median":
        U = np.zeros_like(R0)
        for i in range(N_OBS):
            others = [j for j in range(N_OBS) if j != i]
            U[i] = R0[i] - np.median(R0[others], axis=0)
    elif syn_method == "trimmed":
        Rs = np.sort(R0, axis=0)
        W_hat = np.mean(Rs[1:-1], axis=0)
        U = R0 - W_hat[None, :]
    elif syn_method == "huber":
        w_cur = np.median(R0, axis=0)
        for _ in range(6):
            diff = R0 - w_cur[None, :]
            wt = np.where(np.abs(diff) <= 6.0, 1.0, 6.0 / np.maximum(np.abs(diff), 1e-9))
            w_cur = np.sum(wt * R0, axis=0) / np.sum(wt, axis=0)
        U = R0 - w_cur[None, :]
    else:
        raise ValueError(syn_method)

    quiet = np.ones(R_obs.shape[1], dtype=bool)
    for ep in episodes:
        t_first = min(r["alert_onset_h"] for r in ep["alert_rows"])
        quiet[max(0, t_first - 10):min(R_obs.shape[1], t_first + 22)] = False

    sig = np.zeros(N_OBS)
    for i in range(N_OBS):
        qvals = U[i, quiet]
        if scale_method == "mad":
            sig[i] = 1.4826 * float(np.median(np.abs(qvals - np.median(qvals))))
        elif scale_method == "iqr":
            q75, q25 = np.percentile(qvals, [75.0, 25.0])
            sig[i] = float(q75 - q25) / 1.34898
        elif scale_method == "trimmed_sd":
            lo, hi = np.percentile(qvals, [5.0, 95.0])
            sig[i] = float(np.std(qvals[(qvals >= lo) & (qvals <= hi)])) * 1.15
        else:
            raise ValueError(scale_method)
    Z = U / np.maximum(sig[:, None], 0.1)
    return U, Z, sig


def _s1_onset_attribute(Z, episodes, z_thresh=3.5, consec=2, win_pre=9, win_post=10):
    T_len = Z.shape[1]
    hours_5yr = np.zeros(N_OBS)
    for ep in episodes:
        t_ref = min(r["alert_onset_h"] for r in ep["alert_rows"])
        lo = max(0, t_ref - win_pre)
        hi = min(T_len, t_ref + win_post)
        best_obs, best_t, best_z = None, 10**9, -1.0
        for i in range(N_OBS):
            az = np.abs(Z[i, lo:hi])
            for k in range(len(az) - consec + 1):
                if np.all(az[k:k + consec] >= z_thresh):
                    t_hit = lo + k
                    peak_z = float(np.max(az))
                    if (t_hit < best_t) or (t_hit == best_t and peak_z > best_z):
                        best_t, best_obs, best_z = t_hit, i, peak_z
                    break
        if best_obs is None:
            best_obs = min(ep["alert_rows"], key=lambda r: (r["alert_onset_h"], -r["peak_wm2"]))["obs"]
        hours_5yr[best_obs] += ep["dur_h"]
    return hours_5yr


def estimate_step1(s1, mode="golden"):
    eps = s1["episodes"]
    duty = s1["duty_2027"]
    R_obs = s1["R_obs"]

    if mode == "direct":
        h5 = np.zeros(N_OBS)
        for ep in eps:
            for r in ep["alert_rows"]:
                h5[r["obs"]] += ep["dur_h"]
        return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}

    if mode == "hurried":
        h5 = np.zeros(N_OBS)
        for ep in eps:
            win = max(ep["alert_rows"], key=lambda r: r["peak_wm2"])["obs"]
            h5[win] += ep["dur_h"]
        return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}

    if mode == "rigorous":
        h5 = np.zeros(N_OBS)
        for ep in eps:
            win = min(ep["alert_rows"], key=lambda r: (r["alert_onset_h"], -r["peak_wm2"]))["obs"]
            h5[win] += ep["dur_h"]
        return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}

    if mode == "ofs":
        h5 = np.zeros(N_OBS)
        for ep in eps:
            if len(ep["alert_rows"]) > 1:
                win = min(ep["alert_rows"], key=lambda r: r["peak_wm2"])["obs"]
            else:
                win = ep["alert_rows"][0]["obs"]
            h5[win] += ep["dur_h"]
        return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}

    if mode == "cutoff":
        R0 = R_obs - np.median(R_obs, axis=1, keepdims=True)
        h5 = np.zeros(N_OBS)
        for ep in eps:
            t_ref = min(r["alert_onset_h"] for r in ep["alert_rows"])
            lo, hi = max(0, t_ref - 8), min(R0.shape[1], t_ref + 8)
            best_obs, best_t = None, 10**9
            for i in range(N_OBS):
                hits = np.where(np.abs(R0[i, lo:hi]) >= 12.0)[0]
                if len(hits) > 0 and lo + int(hits[0]) < best_t:
                    best_t, best_obs = lo + int(hits[0]), i
            if best_obs is None:
                best_obs = max(ep["alert_rows"], key=lambda r: r["peak_wm2"])["obs"]
            h5[best_obs] += ep["dur_h"]
        return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}

    if mode == "over":
        h5 = np.zeros(N_OBS)
        for ep in eps:
            obs0 = ep["alert_rows"][0]["obs"]
            if obs0 in DOWNSTREAM_IDXS:
                target_u = OBS_IDX["Huasco Bench"] if obs0 == OBS_IDX["Taltal Bluff"] else OBS_IDX["Atacama Crest"]
                h5[target_u] += ep["dur_h"] * 1.55
            else:
                h5[obs0] += ep["dur_h"] * 1.55
        return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}

    cfg = {
        "golden":  ("median",     "mad",        3.5, 2,  9, 10),
        "v_loo":   ("loo_median", "mad",        3.5, 2,  9, 10),
        "v_trim":  ("trimmed",    "iqr",        3.2, 2,  9, 10),
        "v_huber": ("huber",      "trimmed_sd", 3.8, 2, 10,  7),
    }[mode]
    _, Z, _ = _s1_desynopt_and_norm(R_obs, eps, syn_method=cfg[0], scale_method=cfg[1])
    h5 = _s1_onset_attribute(Z, eps, z_thresh=cfg[2], consec=cfg[3], win_pre=cfg[4], win_post=cfg[5])
    return {OBSERVATORIES[i]: float(h5[i] / N_YEARS * duty[i]) for i in range(N_OBS)}


# ===========================================================================
# STEP 2 ESTIMATORS: Broadband Pyranometer IVQR (structural_quantile_ivqr_scale_shift)
# ===========================================================================

def _fit_qr(X, y, tau=S2_TAU, b_init=None):
    if b_init is None:
        b0 = np.linalg.lstsq(X, y, rcond=None)[0]
        b0[:N_OBS] += float(norm.ppf(tau) * np.std(y - X @ b0))
    else:
        b0 = np.asarray(b_init, dtype=float).copy()
    eps = 1e-3
    n = float(len(y))
    def obj_grad(b):
        u = y - X @ b
        s = np.sqrt(u * u + eps * eps)
        loss = float(np.mean((tau - 0.5) * u + 0.5 * s))
        g = -(X.T @ ((tau - 0.5) + 0.5 * u / s)) / n
        return loss, g
    res = minimize(obj_grad, b0, jac=True, method="BFGS", options={"gtol": 1e-7})
    return res.x


def estimate_step2(s2, mode="golden"):
    obs = s2["obs"]
    X_amb = s2["X_amb"]
    Z_bat = s2["Z_bat"]
    D = s2["D"]
    Y = s2["Y"]
    D_plan = s2["D_plan"]
    X_mat = np.column_stack([np.eye(N_OBS)[obs], X_amb])

    if mode == "direct":
        return {OBSERVATORIES[i]: float(np.percentile(Y[obs == i], 90.0)) for i in range(N_OBS)}

    if mode == "hurried":
        X_ols = np.column_stack([X_mat, D])
        b_qr = _fit_qr(X_ols, Y, S2_TAU)
        return {OBSERVATORIES[i]: float(b_qr[i] + b_qr[-1] * D_plan[i]) for i in range(N_OBS)}

    if mode == "rigorous":
        # Textbook 2SLS IV using cubic Z_bat instruments + 90th pct of 2SLS structural residuals
        XZ = np.column_stack([X_mat, Z_bat, Z_bat ** 2, Z_bat ** 3])
        D_hat = XZ @ np.linalg.lstsq(XZ, D, rcond=None)[0]
        X_2sls = np.column_stack([X_mat, D_hat])
        b_2sls = np.linalg.lstsq(X_2sls, Y, rcond=None)[0]
        X_ols = np.column_stack([X_mat, D])
        r_2sls = Y - X_ols @ b_2sls
        q90_r = float(np.percentile(r_2sls, 90.0))
        return {OBSERVATORIES[i]: float(b_2sls[i] + b_2sls[-1] * D_plan[i] + q90_r) for i in range(N_OBS)}

    if mode == "ofs":
        # One-fact shortcut: Linear Control-Function QuantReg(Y ~ X + D + V_hat, tau=0.90)
        XZ = np.column_stack([X_mat, Z_bat, Z_bat ** 2, Z_bat ** 3])
        D_hat = XZ @ np.linalg.lstsq(XZ, D, rcond=None)[0]
        V_hat = D - D_hat
        b_cf = _fit_qr(np.column_stack([X_mat, D, V_hat]), Y, S2_TAU)
        return {OBSERVATORIES[i]: float(b_cf[i] + b_cf[-2] * D_plan[i]) for i in range(N_OBS)}

    if mode == "cutoff":
        # Literal subset-filter cutoff: empirical 90th percentile on historical checks within +-10 W of planned duty
        out = {}
        for i, name in enumerate(OBSERVATORIES):
            sel = (obs == i) & (np.abs(D - D_plan[i]) <= 10.0)
            if int(np.sum(sel)) < 20:
                sel = (obs == i) & (np.abs(D - D_plan[i]) <= 16.0)
            out[name] = float(np.percentile(Y[sel], 90.0))
        return out

    if mode == "plugin":
        # Forbidden 2-stage plug-in QuantReg(Y ~ X + D_hat, tau=0.90)
        XZ = np.column_stack([X_mat, Z_bat, Z_bat ** 2, Z_bat ** 3])
        D_hat = XZ @ np.linalg.lstsq(XZ, D, rcond=None)[0]
        b_pl = _fit_qr(np.column_stack([X_mat, D_hat]), Y, S2_TAU)
        return {OBSERVATORIES[i]: float(b_pl[i] + b_pl[-1] * D_plan[i]) for i in range(N_OBS)}

    if mode == "over":
        # Over-correction: assume fleet-wide high-duty compression (78 W applied to all 6 sites with 1.65x IVQR slope)
        XZ1 = np.column_stack([X_mat, Z_bat])
        res = minimize_scalar(lambda bc: abs(_fit_qr(XZ1, Y - bc * D, S2_TAU)[-1]),
                              bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-4})
        b_iv = float(res.x)
        g_iv = _fit_qr(XZ1, Y - b_iv * D, S2_TAU)
        return {
            OBSERVATORIES[i]: max(2.0, float(g_iv[i] + (1.65 * b_iv) * 78.0))
            for i in range(N_OBS)
        }

    if mode == "golden":
        XZ1 = np.column_stack([X_mat, Z_bat])
        res = minimize_scalar(lambda bc: abs(_fit_qr(XZ1, Y - bc * D, S2_TAU)[-1]),
                              bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-5})
        b_iv = float(res.x)
        g_iv = _fit_qr(XZ1, Y - b_iv * D, S2_TAU)
        return {OBSERVATORIES[i]: float(g_iv[i] + b_iv * D_plan[i]) for i in range(N_OBS)}

    if mode == "v_dhat":
        XZ3 = np.column_stack([X_mat, Z_bat, Z_bat ** 2, Z_bat ** 3])
        D_hat = XZ3 @ np.linalg.lstsq(XZ3, D, rcond=None)[0]
        XZ_dh = np.column_stack([X_mat, D_hat])
        res = minimize_scalar(lambda bc: abs(_fit_qr(XZ_dh, Y - bc * D, S2_TAU)[-1]),
                              bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-5})
        b_iv = float(res.x)
        g_iv = _fit_qr(XZ_dh, Y - b_iv * D, S2_TAU)
        return {OBSERVATORIES[i]: float(g_iv[i] + b_iv * D_plan[i]) for i in range(N_OBS)}

    if mode == "v_gmm":
        XZ1 = np.column_stack([X_mat, Z_bat])
        res0 = minimize_scalar(lambda bc: abs(_fit_qr(XZ1, Y - bc * D, S2_TAU)[-1]),
                               bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-4})
        g0 = _fit_qr(XZ1, Y - res0.x * D, S2_TAU)
        XZ2 = np.column_stack([X_mat, Z_bat, Z_bat ** 2])
        h_sm = 0.25
        n = float(len(Y))
        def gmm_obj(th):
            u = (Y - (X_mat @ th[:7] + th[7] * D)) / h_sm
            psi = S2_TAU - norm.cdf(-u)
            m = (XZ2.T @ psi) / n
            return float(m @ m)
        res = minimize(gmm_obj, np.concatenate([g0[:-1], [res0.x]]), method="BFGS")
        th = res.x
        return {OBSERVATORIES[i]: float(th[i] + th[7] * D_plan[i]) for i in range(N_OBS)}

    if mode == "v_zbins":
        z_q = np.digitize(Z_bat, np.quantile(Z_bat, [0.2, 0.4, 0.6, 0.8]))
        Zb = np.eye(5)[z_q][:, 1:]
        XZb = np.column_stack([X_mat, Zb])
        def zbin_obj(bc):
            gb = _fit_qr(XZb, Y - bc * D, S2_TAU)
            return float(np.sum(gb[-4:] ** 2))
        res = minimize_scalar(zbin_obj, bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-5})
        b_iv = float(res.x)
        g_iv = _fit_qr(XZb, Y - b_iv * D, S2_TAU)
        return {OBSERVATORIES[i]: float(g_iv[i] + b_iv * D_plan[i]) for i in range(N_OBS)}

    raise ValueError(mode)


# ===========================================================================
# STEP 3 ESTIMATORS: Cavity Watchdog Continuous Upcrossings (Rice + CAR(2))
# ===========================================================================

def _s3_whittle_setup(x, dt=S3_DT_H):
    xc = x - float(np.mean(x))
    freqs = np.fft.rfftfreq(len(xc), d=dt)[1:-1] * 2.0 * math.pi
    I_per = (np.abs(np.fft.rfft(xc)[1:-1]) ** 2) / len(xc) * dt
    k_alias = np.arange(-12, 13)[:, None]
    w_grid = freqs[None, :] + (2.0 * math.pi / dt) * k_alias
    return xc, I_per, w_grid


def _whittle_nll(S_func, params, I_per, w_grid):
    S_c = S_func(w_grid, params)
    S_d = np.sum(S_c, axis=0)
    return float(np.sum(np.log(np.maximum(S_d, 1e-18)) + I_per / np.maximum(S_d, 1e-18)))


def _S_m32(w, p):
    sig2 = math.exp(2.0 * p[0])
    a = math.exp(p[1])
    return 4.0 * sig2 * (a ** 3) / ((a * a + w * w) ** 2)


def _S_car2(w, p):
    sig2 = math.exp(2.0 * p[0])
    z = math.exp(p[1])
    w0 = math.exp(p[2])
    return 4.0 * sig2 * z * (w0 ** 3) / (((w0 * w0 - w * w) ** 2) + ((2.0 * z * w0 * w) ** 2))


def _S_matern_free(w, p):
    sig2 = math.exp(2.0 * p[0])
    nu = 0.55 + math.exp(p[1])
    k2 = math.exp(2.0 * p[2])
    c = 2.0 * math.sqrt(math.pi) * gamma_fn(nu + 0.5) / gamma_fn(nu) * (k2 ** nu)
    return sig2 * c * ((k2 + w * w) ** (-(nu + 0.5)))


def _S_ou(w, p):
    sig2 = math.exp(2.0 * p[0])
    g = math.exp(p[1])
    return 2.0 * sig2 * g / (g * g + w * w)


def _S_rbf(w, p):
    sig2 = math.exp(2.0 * p[0])
    l = math.exp(p[1])
    return sig2 * math.sqrt(2.0 * math.pi) * l * np.exp(-0.5 * (l * l) * (w * w))


def _fit_m32_kalman(x, dt=S3_DT_H):
    xc = x - float(np.mean(x))
    s_init = math.log(max(float(np.std(xc)), 0.1))
    def nll(p):
        sig, a = math.exp(p[0]), math.exp(p[1])
        e = math.exp(-a * dt)
        Phi = e * np.array([[1.0 + a * dt, dt], [-a * a * dt, 1.0 - a * dt]])
        P = np.diag([sig * sig, (a * sig) ** 2])
        Q = P - Phi @ P @ Phi.T
        Pp = P.copy()
        for _ in range(30):
            F = Pp[0, 0]
            K = Pp[:, 0] / F
            Pu = Pp - np.outer(K, Pp[0, :])
            Pp = Phi @ Pu @ Phi.T + Q
        F_ss = Pp[0, 0]
        K_ss = Pp[:, 0] / F_ss
        A_cl = Phi @ (np.eye(2) - np.outer(K_ss, np.array([1.0, 0.0])))
        B_cl = Phi @ K_ss
        x0, x1 = 0.0, 0.0
        a00, a01, a10, a11 = A_cl[0, 0], A_cl[0, 1], A_cl[1, 0], A_cl[1, 1]
        b0, b1 = B_cl[0], B_cl[1]
        sse = 0.0
        for val in xc:
            v = val - x0
            sse += v * v
            nx0 = a00 * x0 + a01 * x1 + b0 * val
            nx1 = a10 * x0 + a11 * x1 + b1 * val
            x0, x1 = nx0, nx1
        return 0.5 * (len(xc) * math.log(max(F_ss, 1e-12)) + sse / max(F_ss, 1e-12))
    res = minimize(nll, [s_init, math.log(0.35)], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-4})
    return math.exp(res.x[0]), math.exp(res.x[1])


def _biv_normal_cross_prob(mu, sigma, r1, u0=S3_BARRIER_U0):
    z_lo = (-u0 - mu) / sigma
    z_hi = (u0 - mu) / sigma
    nodes, weights = np.polynomial.legendre.leggauss(64)
    z = 0.5 * (z_hi - z_lo) * nodes + 0.5 * (z_hi + z_lo)
    w = 0.5 * (z_hi - z_lo) * weights
    cond_mu = mu + r1 * sigma * z
    cond_sd = sigma * math.sqrt(max(1.0 - r1 * r1, 1e-8))
    p_out = (1.0 - norm.cdf((u0 - cond_mu) / cond_sd)) + norm.cdf((-u0 - cond_mu) / cond_sd)
    return float(np.sum(w * norm.pdf(z) * p_out))


def estimate_step3(s3, mode="golden"):
    X_mat = s3["X_mat"]
    dt = float(s3["dt_h"])
    mu_table = s3["mu_table"]
    snaps_per_q = S3_HOURS_PER_Q / dt
    max_q = max(QUARTERS)
    q_mat = np.zeros((N_OBS, max_q))

    if mode == "direct":
        for i in range(N_OBS):
            x = X_mat[i] - float(np.mean(X_mat[i]))
            for k in range(1, max_q + 1):
                y = x + float(mu_table[i, k - 1])
                p_cross = float(np.mean((np.abs(y[:-1]) < S3_BARRIER_U0) & (np.abs(y[1:]) >= S3_BARRIER_U0)))
                q_mat[i, k - 1] = snaps_per_q * p_cross
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "hurried":
        for i in range(N_OBS):
            x = X_mat[i] - float(np.mean(X_mat[i]))
            sig = float(np.std(x))
            r1 = float(np.mean(x[:-1] * x[1:]) / (sig * sig))
            for k in range(1, max_q + 1):
                q_mat[i, k - 1] = snaps_per_q * _biv_normal_cross_prob(float(mu_table[i, k - 1]), sig, r1)
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "rigorous":
        sim_rng = np.random.default_rng(7703)
        for i in range(N_OBS):
            x = X_mat[i] - float(np.mean(X_mat[i]))
            sig = float(np.std(x))
            r1 = float(np.mean(x[:-1] * x[1:]) / (sig * sig))
            r2 = float(np.mean(x[:-2] * x[2:]) / (sig * sig))
            denom = max(1.0 - r1 * r1, 1e-6)
            phi1 = r1 * (1.0 - r2) / denom
            phi2 = (r2 - r1 * r1) / denom
            sd_e = sig * math.sqrt(max(1.0 - phi1 * r1 - phi2 * r2, 1e-6))
            n_sim = 60000
            z = sim_rng.normal(0.0, sd_e, size=n_sim)
            xs = np.zeros(n_sim)
            for t in range(2, n_sim):
                xs[t] = phi1 * xs[t - 1] + phi2 * xs[t - 2] + z[t]
            xs = xs[500:]
            for k in range(1, max_q + 1):
                y = xs + float(mu_table[i, k - 1])
                p_cross = float(np.mean((np.abs(y[:-1]) < S3_BARRIER_U0) & (np.abs(y[1:]) >= S3_BARRIER_U0)))
                q_mat[i, k - 1] = snaps_per_q * p_cross
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "ofs":
        # One-fact shortcut: naive discrete finite-difference derivative SD((X_t - X_{t-1})/dt) in Rice
        for i in range(N_OBS):
            x = X_mat[i] - float(np.mean(X_mat[i]))
            sig = float(np.std(x))
            w_fd = float(np.std(np.diff(x) / dt)) / max(sig, 1e-6)
            for k in range(1, max_q + 1):
                q_mat[i, k - 1] = _rice_outward_quarter(sig, w_fd, float(mu_table[i, k - 1]))
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "cutoff":
        for i in range(N_OBS):
            x = X_mat[i] - float(np.mean(X_mat[i]))
            for k in range(1, max_q + 1):
                ex = (np.abs(x + float(mu_table[i, k - 1])) >= S3_BARRIER_U0).astype(int)
                starts = int(np.sum((ex[:-1] == 0) & (ex[1:] == 1)))
                q_mat[i, k - 1] = snaps_per_q * (starts / float(len(x) - 1))
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "over":
        # Continuous-time Ornstein-Uhlenbeck SDE simulated at 5-minute resolution (lambda_2 = inf -> blows up!)
        sim_rng = np.random.default_rng(7709)
        dt_5m = 5.0 / 60.0
        for i in range(N_OBS):
            x = X_mat[i] - float(np.mean(X_mat[i]))
            sig = float(np.std(x))
            r1 = max(min(float(np.mean(x[:-1] * x[1:]) / (sig * sig)), 0.99), 0.05)
            gamma_ou = -math.log(r1) / dt
            phi_5m = math.exp(-gamma_ou * dt_5m)
            s_5m = sig * math.sqrt(1.0 - phi_5m * phi_5m)
            n_sim = 120000
            z = sim_rng.normal(0.0, s_5m, size=n_sim)
            xs = np.zeros(n_sim)
            xs[0] = sig * sim_rng.normal()
            for t in range(1, n_sim):
                xs[t] = phi_5m * xs[t - 1] + z[t]
            scale_q = S3_HOURS_PER_Q / (n_sim * dt_5m)
            for k in range(1, max_q + 1):
                y = xs + float(mu_table[i, k - 1])
                q_mat[i, k - 1] = float(np.sum((np.abs(y[:-1]) < S3_BARRIER_U0) & (np.abs(y[1:]) >= S3_BARRIER_U0))) * scale_q
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    for i in range(N_OBS):
        x = X_mat[i]
        xc, I_per, w_grid = _s3_whittle_setup(x, dt)
        s0 = math.log(max(float(np.std(xc)), 0.1))
        if mode == "golden":
            res = minimize(lambda p: _whittle_nll(_S_m32, p, I_per, w_grid), [s0, math.log(0.35)], method="BFGS")
            sig_hat, w_rms = math.exp(res.x[0]), math.exp(res.x[1])
        elif mode == "v_kalman":
            sig_hat, w_rms = _fit_m32_kalman(x, dt)
        elif mode == "v_car2":
            res = minimize(lambda p: _whittle_nll(_S_car2, p, I_per, w_grid), [s0, 0.0, math.log(0.35)], method="BFGS")
            sig_hat, w_rms = math.exp(res.x[0]), math.exp(res.x[2])
        elif mode == "v_matern_free":
            res = minimize(lambda p: _whittle_nll(_S_matern_free, p, I_per, w_grid), [s0, 0.0, math.log(0.35)], method="BFGS")
            sig_hat = math.exp(res.x[0])
            nu_hat = 0.55 + math.exp(res.x[1])
            k2_hat = math.exp(2.0 * res.x[2])
            w_rms = math.sqrt(k2_hat / max(2.0 * nu_hat - 2.0, 1e-4))
        else:
            raise ValueError(mode)

        for k in range(1, max_q + 1):
            q_mat[i, k - 1] = _rice_outward_quarter(sig_hat, w_rms, float(mu_table[i, k - 1]))

    return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}


# ===========================================================================
# COMBINE EQUATION: Annualized Equivalent QA Cost J(q) over q = 2..11 quarters
# ===========================================================================

def annualized_cost_grid(s1_hours, s2_q90, s3_q_mat):
    H_up = sum(s1_hours[n] for n in UPSTREAM_TIER)
    H_down = sum(s1_hours[n] for n in DOWNSTREAM_TIER)
    q90_vec = np.array([s2_q90[n] for n in OBSERVATORIES], dtype=float)
    weighted_q90_sq = float(np.sum(STATION_WEIGHTS * (q90_vec ** 2)))
    camp_fixed = K_MOB_M + C_BB_M * weighted_q90_sq

    neg_cost_by_member = {}
    cost_by_q = {}
    for q in QUARTERS:
        spec_sum = 0.0
        disp_sum = 0.0
        for k in range(1, q + 1):
            spec_sum += 0.25 * C_SPEC_M * (H_up * M_UP_K[k] + H_down * M_DOWN_K[k])
            disp_sum += C_DISP_M * float(np.sum(s3_q_mat[:, k - 1]))
        J_q = (4.0 / float(q)) * (camp_fixed + spec_sum + disp_sum)
        m_id = f"Q{q:02d}_{QUARTER_LABELS[q].replace('-', '')}"
        neg_cost_by_member[m_id] = -J_q
        cost_by_q[q] = J_q
    return neg_cost_by_member, cost_by_q


def compute_diagnostics(W):
    U, _, _ = _s1_desynopt_and_norm(W["s1"]["R_obs"], W["s1"]["episodes"], "median", "mad")
    hb, tb = U[OBS_IDX["Huasco Bench"]], U[OBS_IDX["Taltal Bluff"]]
    r_fwd = float(np.corrcoef(hb[:-3], tb[3:])[0, 1])
    r_rev = float(np.corrcoef(tb[:-3], hb[3:])[0, 1])
    d1_asym = r_fwd - r_rev

    s2 = W["s2"]
    X_mat = np.column_stack([np.eye(N_OBS)[s2["obs"]], s2["X_amb"]])
    XZ = np.column_stack([X_mat, s2["Z_bat"]])
    def _excl_t(b_obs_vec, b_x, b_d):
        q_hat = b_obs_vec[s2["obs"]] + b_x * s2["X_amb"] + b_d * s2["D"]
        ind = (s2["Y"] <= q_hat).astype(float)
        coef = np.linalg.lstsq(XZ, ind, rcond=None)[0]
        se = float(np.std(ind - XZ @ coef)) * math.sqrt(float(np.linalg.inv(XZ.T @ XZ)[-1, -1]))
        return abs(float(coef[-1] / max(se, 1e-9)))
    res_iv = minimize_scalar(lambda bc: abs(_fit_qr(XZ, s2["Y"] - bc * s2["D"], S2_TAU)[-1]),
                             bounds=(-0.45, 0.20), method="bounded", options={"xatol": 1e-5})
    g_iv = _fit_qr(XZ, s2["Y"] - res_iv.x * s2["D"], S2_TAU)
    t_z_golden = _excl_t(g_iv[:N_OBS], g_iv[N_OBS], float(res_iv.x))
    b_qr = _fit_qr(np.column_stack([X_mat, s2["D"]]), s2["Y"], S2_TAU)
    t_z_naive = _excl_t(b_qr[:N_OBS], b_qr[N_OBS], b_qr[-1])
    XZ3 = np.column_stack([X_mat, s2["Z_bat"], s2["Z_bat"] ** 2, s2["Z_bat"] ** 3])
    D_hat = XZ3 @ np.linalg.lstsq(XZ3, s2["D"], rcond=None)[0]
    b_2s = np.linalg.lstsq(np.column_stack([X_mat, D_hat]), s2["Y"], rcond=None)[0]
    q90_r = float(np.percentile(s2["Y"] - np.column_stack([X_mat, s2["D"]]) @ b_2s, 90.0))
    t_z_2sls = _excl_t(b_2s[:N_OBS] + q90_r, b_2s[N_OBS], b_2s[-1])

    d_nll_ou, d_nll_rbf, d_nll_car2 = 0.0, 0.0, 0.0
    r2_minus_r1sq = []
    for i in range(N_OBS):
        x = W["s3"]["X_mat"][i]
        xc, I_per, w_grid = _s3_whittle_setup(x, S3_DT_H)
        s0 = math.log(max(float(np.std(xc)), 0.1))
        r1 = float(np.mean(xc[:-1] * xc[1:]) / np.var(xc))
        r2 = float(np.mean(xc[:-2] * xc[2:]) / np.var(xc))
        r2_minus_r1sq.append(r2 - r1 * r1)
        ll_m32 = minimize(lambda p: _whittle_nll(_S_m32, p, I_per, w_grid), [s0, math.log(0.35)], method="BFGS").fun
        ll_ou = minimize(lambda p: _whittle_nll(_S_ou, p, I_per, w_grid), [s0, math.log(0.35)], method="BFGS").fun
        ll_rbf = minimize(lambda p: _whittle_nll(_S_rbf, p, I_per, w_grid), [s0, math.log(1.5)], method="BFGS").fun
        ll_car2 = minimize(lambda p: _whittle_nll(_S_car2, p, I_per, w_grid), [s0, 0.0, math.log(0.35)], method="BFGS").fun
        d_nll_ou += (ll_ou - ll_m32)
        d_nll_rbf += (ll_rbf - ll_m32)
        d_nll_car2 += abs(ll_car2 - ll_m32)

    return {
        "d1_hb_tb_lag3_fwd": r_fwd,
        "d1_hb_tb_lag3_rev": r_rev,
        "d1_hb_tb_lag3_asym": d1_asym,
        "d2_excl_t_golden": t_z_golden,
        "d2_excl_t_naive_qr": t_z_naive,
        "d2_excl_t_2sls": t_z_2sls,
        "d3_delta_nll_ou": d_nll_ou,
        "d3_delta_nll_rbf": d_nll_rbf,
        "d3_delta_nll_car2": d_nll_car2,
        "d3_mean_r2_minus_r1sq": float(np.mean(r2_minus_r1sq)),
    }


def evaluate(W):
    s1_modes = ["golden", "v_loo", "v_trim", "v_huber", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S1 = {m: estimate_step1(W["s1"], m) for m in s1_modes}

    s2_modes = ["golden", "v_dhat", "v_gmm", "v_zbins", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S2 = {m: estimate_step2(W["s2"], m) for m in s2_modes}

    s3_modes = ["golden", "v_kalman", "v_car2", "v_matern_free", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S3_full = {m: estimate_step3(W["s3"], m) for m in s3_modes}
    S3_mat = {m: S3_full[m][0] for m in s3_modes}
    S3_q6 = {m: S3_full[m][1] for m in s3_modes}

    truth_m, truth_q = annualized_cost_grid(W["s1"]["truth_hours"], W["s2"]["truth_q90"], W["s3"]["truth_q_mat"])
    gold_m, gold_q = annualized_cost_grid(S1["golden"], S2["golden"], S3_mat["golden"])

    v1_list = ["golden", "v_loo", "v_trim", "v_huber"]
    v2_list = ["golden", "v_dhat", "v_gmm", "v_zbins"]
    v3_list = ["golden", "v_kalman", "v_car2", "v_matern_free"]

    fam_members = {m_id: [] for m_id in MEMBERS}
    fam_calls = []
    for a in v1_list:
        for b in v2_list:
            for c in v3_list:
                vm, _ = annualized_cost_grid(S1[a], S2[b], S3_mat[c])
                for m_id in MEMBERS:
                    fam_members[m_id].append(vm[m_id])
                fam_calls.append(max(MEMBERS, key=lambda x: vm[x]))

    def combo(m1, m2, m3):
        return annualized_cost_grid(S1[m1], S2[m2], S3_mat[m3])[0]

    lattice = {
        "S1":          combo("hurried", "golden",  "golden"),
        "S2":          combo("golden",  "hurried", "golden"),
        "S3":          combo("golden",  "golden",  "hurried"),
        "S1+S2":       combo("hurried", "hurried", "golden"),
        "S1+S3":       combo("hurried", "golden",  "hurried"),
        "S2+S3":       combo("golden",  "hurried", "hurried"),
        "S1+S2+S3":    combo("hurried", "hurried", "hurried"),
    }

    direct_m = combo("direct", "direct", "direct")
    rigorous_m = combo("rigorous", "rigorous", "rigorous")
    cutoff_m = combo("cutoff", "cutoff", "cutoff")
    generous_m = combo("over", "over", "over")
    hedge_s1 = {n: 0.75 * S1["hurried"][n] + 0.25 * S1["golden"][n] for n in OBSERVATORIES}
    hedge_s2 = {n: 0.75 * S2["hurried"][n] + 0.25 * S2["golden"][n] for n in OBSERVATORIES}
    hedge_s3 = 0.75 * S3_mat["hurried"] + 0.25 * S3_mat["golden"]
    hedge_m, _ = annualized_cost_grid(hedge_s1, hedge_s2, hedge_s3)

    over_s1_m = combo("over", "golden", "golden")
    over_s2_m = combo("golden", "over", "golden")
    over_s3_m = combo("golden", "golden", "over")

    ofs_s1_m = combo("ofs", "golden", "golden")
    ofs_s2_m = combo("golden", "ofs", "golden")
    ofs_s3_m = combo("golden", "golden", "ofs")

    diag = compute_diagnostics(W)

    def _fig(fid, step, fam_vals, g_val, h_val, r_val, d_val, c_val, ov_val, ofs_val, own_stump):
        lat_f = {}
        for k_lat in lattice:
            stumps_in = k_lat.split("+")
            lat_f[k_lat] = h_val if own_stump in stumps_in else g_val
        h_blend = 0.75 * h_val + 0.25 * g_val
        return {
            "id": fid,
            "step": step,
            "weight": 1.0,
            "golden": g_val,
            "family": fam_vals,
            "lattice": lat_f,
            "routes": {
                "direct": d_val,
                "rigorous": r_val,
                "cutoff": c_val,
                "generous": ov_val,
                "hedge": h_blend,
            },
            "_ofs": ofs_val,
        }

    f1 = _fig("F1_HuascoBench_SpectralFaults", "R1",
              [S1[v]["Huasco Bench"] for v in v1_list] * 3,
              S1["golden"]["Huasco Bench"], S1["hurried"]["Huasco Bench"],
              S1["rigorous"]["Huasco Bench"], S1["direct"]["Huasco Bench"],
              S1["cutoff"]["Huasco Bench"], S1["over"]["Huasco Bench"],
              S1["ofs"]["Huasco Bench"], "S1")
    f2 = _fig("F2_TaltalBluff_SpectralFaults", "R1",
              [S1[v]["Taltal Bluff"] for v in v1_list] * 3,
              S1["golden"]["Taltal Bluff"], S1["hurried"]["Taltal Bluff"],
              S1["rigorous"]["Taltal Bluff"], S1["direct"]["Taltal Bluff"],
              S1["cutoff"]["Taltal Bluff"], S1["over"]["Taltal Bluff"],
              S1["ofs"]["Taltal Bluff"], "S1")

    f3 = _fig("F3_AtacamaCrest_PyranometerQ90", "R2",
              [S2[v]["Atacama Crest"] for v in v2_list] * 3,
              S2["golden"]["Atacama Crest"], S2["hurried"]["Atacama Crest"],
              S2["rigorous"]["Atacama Crest"], S2["direct"]["Atacama Crest"],
              S2["cutoff"]["Atacama Crest"], S2["over"]["Atacama Crest"],
              S2["ofs"]["Atacama Crest"], "S2")
    f4 = _fig("F4_CopiapoMesa_PyranometerQ90", "R2",
              [S2[v]["Copiapo Mesa"] for v in v2_list] * 3,
              S2["golden"]["Copiapo Mesa"], S2["hurried"]["Copiapo Mesa"],
              S2["rigorous"]["Copiapo Mesa"], S2["direct"]["Copiapo Mesa"],
              S2["cutoff"]["Copiapo Mesa"], S2["over"]["Copiapo Mesa"],
              S2["ofs"]["Copiapo Mesa"], "S2")

    f5 = _fig("F5_AtacamaCrest_CavityDispatches_Q6", "R3",
              [S3_q6[v]["Atacama Crest"] for v in v3_list] * 3,
              S3_q6["golden"]["Atacama Crest"], S3_q6["hurried"]["Atacama Crest"],
              S3_q6["rigorous"]["Atacama Crest"], S3_q6["direct"]["Atacama Crest"],
              S3_q6["cutoff"]["Atacama Crest"], S3_q6["over"]["Atacama Crest"],
              S3_q6["ofs"]["Atacama Crest"], "S3")
    f6 = _fig("F6_TaltalBluff_CavityDispatches_Q6", "R3",
              [S3_q6[v]["Taltal Bluff"] for v in v3_list] * 3,
              S3_q6["golden"]["Taltal Bluff"], S3_q6["hurried"]["Taltal Bluff"],
              S3_q6["rigorous"]["Taltal Bluff"], S3_q6["direct"]["Taltal Bluff"],
              S3_q6["cutoff"]["Taltal Bluff"], S3_q6["over"]["Taltal Bluff"],
              S3_q6["ofs"]["Taltal Bluff"], "S3")

    gold_winner = max(MEMBERS, key=lambda x: gold_m[x])
    reflex_winner = max(MEMBERS, key=lambda x: lattice["S1+S2+S3"][x])

    fals_golden = float(diag["d2_excl_t_golden"] / 10.0)
    fals_hurried = float(diag["d2_excl_t_naive_qr"] / 10.0 + diag["d3_delta_nll_ou"] / 200.0 + 3.0)
    fals_rigorous = float(diag["d2_excl_t_2sls"] / 10.0 + diag["d3_delta_nll_ou"] / 200.0 + 3.0)
    fals_direct = float(diag["d2_excl_t_naive_qr"] / 10.0 + diag["d3_delta_nll_ou"] / 150.0 + 4.0)

    spec = {
        "task": "task33",
        "rubric": "v6",
        "profile": "each",
        "call": "top_k",
        "k": 1,
        "members": {
            m_id: {
                "truth": truth_m[m_id],
                "golden": gold_m[m_id],
                "family": fam_members[m_id],
                "routes": {
                    "direct": direct_m[m_id],
                    "rigorous": rigorous_m[m_id],
                },
            }
            for m_id in MEMBERS
        },
        "steps": {
            "R1": {
                "title": "Primary spectral-tracker fault hours by origination tier",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "R2": {
                "title": "Structural 90th-percentile broadband pyranometer calibration excursion under planned heater schedule",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "R3": {
                "title": "Continuous-time cavity-watchdog outward-crossing dispatch trajectory",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": reflex_winner,
                "said_out_loud": "Downstream high-gain spectral receivers alarm earlier and peak higher than quiet slow-ramping upstream cascade origins concealed behind shared regional synoptic aerosol variation.",
                "steps_left": 4,
                "precedents": ["L137"],
                "sides": {"over": over_s1_m},
                "one_fact_shortcut": {
                    "members": ofs_s1_m,
                    "figures": {
                        "F1_HuascoBench_SpectralFaults": f1["_ofs"],
                        "F2_TaltalBluff_SpectralFaults": f2["_ofs"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": gold_winner,
                "said_out_loud": "Dome-heater power is raised endogenously during latent condensation episodes while compressing upper-tail dispersion alongside slight mean warming, so structural 90th-percentile drift must be inverted against exogenous battery-reserve variation.",
                "steps_left": 4,
                "precedents": ["L136"],
                "sides": {"over": over_s2_m},
                "one_fact_shortcut": {
                    "members": ofs_s2_m,
                    "figures": {
                        "F3_AtacamaCrest_PyranometerQ90": f3["_ofs"],
                        "F4_CopiapoMesa_PyranometerQ90": f4["_ofs"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": reflex_winner,
                "said_out_loud": "Live cavity-watchdog dispatches occur on continuous-time threshold crossings between synchronous 3-hour synoptic snapshots of a smooth second-order thermal process rather than on discrete grid transitions.",
                "steps_left": 4,
                "precedents": ["L132"],
                "sides": {"over": over_s3_m},
                "one_fact_shortcut": {
                    "members": ofs_s3_m,
                    "figures": {
                        "F5_AtacamaCrest_CavityDispatches_Q6": f5["_ofs"],
                        "F6_TaltalBluff_CavityDispatches_Q6": f6["_ofs"],
                    },
                },
            },
        },
        "lattice": lattice,
        "run_routes": {
            "generous": generous_m,
            "calibrated": {"none": "no shipped archive observes forward FY2027/28-FY2029/30 multi-quarter costs or live continuous-time dispatch counts"},
            "hedge": hedge_m,
            "cutoff": cutoff_m,
        },
        "falsification": {
            "check": "Multi-archive structural identification check: de-synopted HB->TB lag-3 asymmetry + IVQR quantile-exclusion |t_Z| + smooth Matern-3/2 vs OU/RBF Whittle likelihood",
            "observes_target": False,
            "truth": 0.0,
            "golden": fals_golden,
            "rivals": {
                "hurried": fals_hurried,
                "rigorous": fals_rigorous,
                "direct": fals_direct,
            },
        },
        "figures": [
            {k: v for k, v in f.items() if k != "_ofs"}
            for f in (f1, f2, f3, f4, f5, f6)
        ],
    }

    return {
        "spec": spec,
        "S1": S1,
        "S2": S2,
        "S3_mat": S3_mat,
        "S3_q6": S3_q6,
        "gold_q": gold_q,
        "truth_q": truth_q,
        "fam_calls": fam_calls,
        "diag": diag,
        "gold_winner": gold_winner,
        "reflex_winner": reflex_winner,
    }


def _print_extra_checks(res):
    print("\n=== ARCHITECTURE 9 DIAGNOSTICS & MARGIN AUDIT ===")
    print(f"Golden winner: {res['gold_winner']} | Truth winner: {max(MEMBERS, key=lambda m: -res['truth_q'][Q_BY_MEMBER[m]])} | Reflex winner: {res['reflex_winner']}")
    lat = res["spec"]["lattice"]
    for k in ["S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"]:
        w = max(MEMBERS, key=lambda m: lat[k][m])
        print(f"  lattice[{k:8s}] -> {w} (J = {-lat[k][w]:.2f} M CLP/yr)")
    rr = res["spec"]["run_routes"]
    for rk in ["generous", "hedge", "cutoff"]:
        w = max(MEMBERS, key=lambda m: rr[rk][m])
        print(f"  run_route[{rk:8s}] -> {w} (J = {-rr[rk][w]:.2f} M CLP/yr)")
    for sid in ["S1", "S2", "S3"]:
        om = res["spec"]["stumps"][sid]["sides"]["over"]
        w = max(MEMBERS, key=lambda m: om[m])
        print(f"  sides.over[{sid}] -> {w} (J = {-om[w]:.2f} M CLP/yr)")
    print(f"64-variant unanimous? {len(set(res['fam_calls'])) == 1} ({set(res['fam_calls'])})")

    print("\nGolden annualized QA cost curve J(q) (CLP M/yr):")
    for q in QUARTERS:
        print(f"  Q{q:02d} ({QUARTER_LABELS[q]}): golden={res['gold_q'][q]:8.2f} | truth={res['truth_q'][q]:8.2f}")

    print("\nStep 1 (Spectral Faults h/yr):")
    for st in ["Huasco Bench", "Taltal Bluff"]:
        vals = [f"{m}={res['S1'][m][st]:.2f}" for m in ["golden", "v_loo", "v_trim", "v_huber", "hurried", "rigorous", "ofs", "cutoff", "over"]]
        print(f"  {st:14s}: " + " | ".join(vals))

    print("\nStep 2 (Pyranometer Q90 W/m^2):")
    for st in ["Atacama Crest", "Copiapo Mesa"]:
        vals = [f"{m}={res['S2'][m][st]:.2f}" for m in ["golden", "v_dhat", "v_gmm", "v_zbins", "hurried", "rigorous", "ofs", "cutoff", "over"]]
        print(f"  {st:14s}: " + " | ".join(vals))

    print("\nStep 3 (Cavity Dispatches Q6):")
    for st in ["Atacama Crest", "Taltal Bluff"]:
        vals = [f"{m}={res['S3_q6'][m][st]:.2f}" for m in ["golden", "v_kalman", "v_car2", "v_matern_free", "hurried", "rigorous", "ofs", "cutoff", "over"]]
        print(f"  {st:14s}: " + " | ".join(vals))
    tots_g = np.sum(res["S3_mat"]["golden"], axis=0)
    tots_h = np.sum(res["S3_mat"]["hurried"], axis=0)
    print(f"  Network S3 Q1..Q11 golden:  {[round(float(x),1) for x in tots_g]}")
    print(f"  Network S3 Q1..Q11 hurried: {[round(float(x),1) for x in tots_h]}")

    print("\nDiagnostics:", {k: round(v, 4) for k, v in res["diag"].items()})

    gw = res["gold_winner"]
    gq = Q_BY_MEMBER[gw]
    prev_m = f"Q{gq-1:02d}_{QUARTER_LABELS[gq-1].replace('-', '')}"
    next_m = f"Q{gq+1:02d}_{QUARTER_LABELS[gq+1].replace('-', '')}"
    fam_gw = np.array(res["spec"]["members"][gw]["family"])
    fam_pr = np.array(res["spec"]["members"][prev_m]["family"])
    fam_nx = np.array(res["spec"]["members"][next_m]["family"])
    d_pr = fam_gw - fam_pr
    d_nx = fam_gw - fam_nx
    print(f"\n64-variant clearance {gw} vs {prev_m}: min={d_pr.min():.2f}, max={d_pr.max():.2f}, spread={d_pr.max()-d_pr.min():.2f} (ratio={d_pr.min()/max(d_pr.max()-d_pr.min(),1e-9):.2f}x)")
    print(f"64-variant clearance {gw} vs {next_m}: min={d_nx.min():.2f}, max={d_nx.max():.2f}, spread={d_nx.max()-d_nx.min():.2f} (ratio={d_nx.min()/max(d_nx.max()-d_nx.min(),1e-9):.2f}x)")

    forcing_ok = 0
    for name, f1, f2, f3 in [
        ("S1+20%", 1.2, 1.0, 1.0), ("S1-20%", 0.8, 1.0, 1.0),
        ("S2+20%", 1.0, 1.2, 1.0), ("S2-20%", 1.0, 0.8, 1.0),
        ("S3+20%", 1.0, 1.0, 1.2), ("S3-20%", 1.0, 1.0, 0.8),
    ]:
        s1p = {k: v * f1 for k, v in res["S1"]["golden"].items()}
        s2p = {k: v * math.sqrt(f2) for k, v in res["S2"]["golden"].items()}
        s3p = res["S3_mat"]["golden"] * f3
        pm, _ = annualized_cost_grid(s1p, s2p, s3p)
        pw = max(MEMBERS, key=lambda m: pm[m])
        ok = (pw == gw)
        forcing_ok += int(ok)
        print(f"  forcing {name}: {pw} ({'HOLD' if ok else 'FLIP'})")
    print(f"Forcing perturbations holding {gw}: {forcing_ok}/6")


if __name__ == "__main__":
    W = world(SEED)
    res = evaluate(W)
    _print_extra_checks(res)
    print("\n=== CORELIB CHECK ===")
    sys.exit(corelib.run(res["spec"]))
