#!/usr/bin/env python3
"""task33 architecture 10 (v10) core: Andean University Radiometry Consortium (AURC), Chile.

Network-Wide Primary Reference Recalibration Timing Optimization across six northern Chilean
high-altitude solar radiometry observatories:
  Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff.

Decision (multi_period_trajectory_or_timing / timing_or_schedule_choice):
  Following the 2027-Q2 baseline certification, choose ONE scheduled campaign quarter q*
  (equivalently the recurring primary recalibration interval q in {2, 3, ..., 12} operating
  quarters, spanning 2027-Q4 through 2030-Q2) to execute AURC's network-wide primary reference
  recalibration campaign, minimizing annualized equivalent quality-assurance cost J(q)
  (CLP millions/year):
      J(q) = (4/q) * [
                 K_mob
               + c_bb * sum_{s=1}^{6} w_s * Q90_s(d_s)^2
               + sum_{k=1}^{q} (
                     (1/4) * c_spec * (H_up * m_up(k) + H_down * m_down(k))
                   + c_disp * sum_{s=1}^{6} N_cav_s(k)
                 )
             ]
  Members in corelib (call="top_k", k=1) are the 11 candidate scheduled quarters
  Q02_2027Q4..Q12_2030Q2 scored by annualized net QA value (-J(q)).

Three strictly independent ALL-HARD analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF)
on three genuinely OPEN, zero-collision lessons (0 closed strategies OS-01..OS-55,
0 approved/submitted/RUNS/retired lesson reuse, 0 house-template tells):

  Step 1 (S1, axis=what, dated_cause_by_own_metric, FROZEN from v9):
    Annualized primary spectral-tracker fault hours by originating observatory and tier
    (upstream quiet reference backbone H_up vs downstream high-gain receivers H_down).
    Directed 3-hour lagged cascades from quiet slow-ramping upstream benches into noisy
    high-gain downstream receivers (2.4x gain, ~54% sub-15 W/m^2 precursors) cause victims
    to alarm earlier and peak higher behind a shared regional synoptic aerosol field
    (sigma_W = 13.5 W/m^2). Stripping shared synoptic variation and dating earliest sustained
    own-norm departures reverses Huasco Bench vs Taltal Bluff and nearly triples H_up.

  Step 2 (S2, axis=against, structural_quantile_ivqr_scale_shift, FROZEN from v9):
    Structural 90th-percentile clear-sky broadband pyranometer calibration-drift excursion
    Q90_s(d_s) (W/m^2) governing post-recalibration dome re-equilibration quality loss under
    AURC's planned dome-heater duty-cycle schedule. Dome heater duty D is endogenously raised
    during latent dome-condensation episodes under a power-headroom constraint driven by
    exogenous station solar-battery reserve Z (pinned by operational SCADA rule SF8), while
    dome heating has slight positive mean thermal warming (+0.25) paired with strong upper-tail
    dispersion compression (-0.335 -> true beta(0.90) = -0.179 W/m^2 per W). Only
    Chernozhukov-Hansen (2005) IVQR recovers exact structural Q90 across both upgraded
    high-altitude and eco-step-down observatories.

  Step 3 (S3, axis=when, ackerberg_caves_frazer_markov_transmission, VIRGIN MULTI-LAYER v10):
    Expected cavity-watchdog field-verification dispatches N_cav_s(k) across cycle quarters
    k = 1..12 under AURC's FY2027/28 BSRN Continuous-Duty Protocol fixing each site's daytime
    aperture-open shutter load L_plan_s as cumulative optical-window exposure K_s(k) advances.
    Unobserved persistent optical-window fouling thermal impedance omega_{s,t} follows a
    stationary Markov process with innovations independent of prior shutter hours and prior
    guard-heater draw, compounds aperture-open heat load multiplicatively via
    (1 + gamma_wL*(L - L_ref))*omega_{s,t}, induces automated shutter curtailment when fouling
    rises, and drives the electrical-substitution guard-heater servo M_{s,t} deterministically
    and strictly monotonically in omega_{s,t} given (K_{s,t}, L_{s,t}) (pinned by pure hardware
    physics SF9). Direct age-binning, panel OLS/GAM, controlling for guard-heater power M
    (R^2 ~ 0.70, white residuals ac1 ~ 0.000, collider proxy absorption), lagged-level 2SLS
    (first-stage F > 2,000), dynamic AR(1) OLS, linear quasi-differenced GMM without M, and
    even full two-stage additive ACF imposing gamma_wL = 0 all fail both graded observatories
    in opposite directions and flip the campaign timing call. Only two-stage non-separable
    Ackerberg-Caves-Frazer (2015) Markovian state inversion recovers exact structural drift,
    load-compounded fouling dispersion, and quarterly watchdog dispatches.
"""

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize, minimize_scalar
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
K_MOB_M = 1820.0    # CLP 1,820.0 M fixed mobilization per network recalibration campaign
C_BB_M = 1.32       # CLP 1.32 M per weighted (W/m^2)^2 campaign dome re-equilibration uncertainty factor
C_SPEC_M = 2.02     # CLP 2.02 M per unflagged primary spectral-tracker fault-hour equivalent
C_DISP_M = 1.16     # CLP 1.16 M per remote Andean cavity-watchdog field-verification dispatch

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
# Step 3 (S3) parameters: Cavity Watchdog Multi-Layer Markovian Servo Inversion
# (ackerberg_caves_frazer_markov_transmission)
# ---------------------------------------------------------------------------
S3_BLOCKS_PER_DAY = 4              # 4 sunlit 3-hour daytime observing blocks per day (12, 15, 18, 21 UTC)
S3_T_BLOCKS = N_DAYS * S3_BLOCKS_PER_DAY  # 7,300 daytime blocks/station (43,800 rows total >= 20,000)
S3_BLOCKS_PER_Q = 365.0            # 4 blocks/day * 91.25 days/quarter
S3_BARRIER_U0 = 12.2               # Hardware comparator threshold +-12.2 W/m^2 (two-sided excursion)
S3_L_REF = 1.50                    # Reference aperture-open shutter load (h/block) for fouling normalization

# Shared PMO6 Suprasil-300 structural thermo-optical drift parameters + station baseline offsets
S3_ALPHA_OBS = np.array([-0.55, 5.10, -0.70, -0.85, -0.60, 5.45])
S3_BETA_K = 0.24                   # W/m^2 per equivalent optical-window exposure quarter
S3_BETA_L = 1.52                   # W/m^2 per aperture-open shutter hour
S3_BETA_KL = 0.23                  # W/m^2 per (exposure quarter * shutter hour)
S3_GAMMA_WL = 0.56                 # Multiplicative aperture-load amplification of fouling thermal impedance

# Filed FY2027/28 BSRN Continuous-Duty shutter target L_plan_s (h per 3-hour sunlit block)
# High-altitude desert sites hold continuous tracking (2.40..2.55 h); coastal marine-layer sites hold 0.68..0.72 h.
S3_L_PLAN_2027 = np.array([2.55, 0.72, 2.48, 2.40, 2.50, 0.68])

# Filed Hill-saturating cumulative effective optical-window exposure schedule K_s(k) for k = 1..12
# Exact 6x12 table filed in radiometry_ops_schedule_FY27.xlsx (Cavity_Exposure_Schedule)
S3_UV_ASYMP = np.array([10.60, 7.20, 10.20, 9.80, 10.10, 7.40])
S3_UV_K0 = 5.30
S3_UV_POW = 2.30

# Stationary Markovian optical-window fouling persistence and disturbance scales
S3_RHO_W = np.array([0.88, 0.84, 0.87, 0.86, 0.87, 0.83])
S3_SIG_W = np.array([2.42, 2.15, 2.35, 2.30, 2.38, 2.20])
S3_SIG_EPS = np.array([1.72, 1.62, 1.68, 1.66, 1.70, 1.65])
S3_PHI_L = 0.26

# Closed-loop electrical-substitution guard-heater servo parameters (mW)
S3_M0_OBS = np.array([82.0, 74.0, 79.0, 77.0, 80.0, 73.0])
S3_G_W = 14.0
S3_G_L = 30.0
S3_G_K = 5.5
S3_G_KL = 2.2
S3_G_L2 = 3.0


def s3_k_exposure_quarter(obs_i, k):
    x = float(k) - 0.5
    return float(S3_UV_ASYMP[obs_i] * (x ** S3_UV_POW) / (x ** S3_UV_POW + S3_UV_K0 ** S3_UV_POW))


S3_K_SCHED = np.array([[s3_k_exposure_quarter(i, k) for k in range(1, max(QUARTERS) + 1)] for i in range(N_OBS)])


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


def _s3_project_dispatches(alpha_vec, bK, bL, bKL, gWL, sig_w_vec, sig_e_vec, w_emp=None, e_emp=None, tail_mode="gauss"):
    max_q = max(QUARTERS)
    q_mat = np.zeros((N_OBS, max_q))
    for s in range(N_OBS):
        sc = max(1.0 + gWL * (float(S3_L_PLAN_2027[s]) - S3_L_REF), 0.10)
        sd_tot = math.sqrt((sc * float(sig_w_vec[s])) ** 2 + float(sig_e_vec[s]) ** 2)
        for k in range(max_q):
            kv = float(S3_K_SCHED[s, k])
            lv = float(S3_L_PLAN_2027[s])
            mu = float(alpha_vec[s]) + bK * kv + bL * lv + bKL * kv * lv
            if tail_mode == "gauss":
                p = float((1.0 - norm.cdf((S3_BARRIER_U0 - mu) / max(sd_tot, 1e-6))) + norm.cdf((-S3_BARRIER_U0 - mu) / max(sd_tot, 1e-6)))
            else:
                u = sc * w_emp[s] + e_emp[s]
                p = float(np.mean(np.abs(mu + u) >= S3_BARRIER_U0))
            q_mat[s, k] = S3_BLOCKS_PER_Q * p
    return q_mat


def _sim_step3(rng):
    K = np.zeros((N_OBS, S3_T_BLOCKS))
    W = np.zeros((N_OBS, S3_T_BLOCKS))
    L = np.zeros((N_OBS, S3_T_BLOCKS))
    M = np.zeros((N_OBS, S3_T_BLOCKS))
    Y = np.zeros((N_OBS, S3_T_BLOCKS))
    EPS = np.zeros((N_OBS, S3_T_BLOCKS))

    dq = 1.0 / S3_BLOCKS_PER_Q
    for s in range(N_OBS):
        age_q = float(rng.uniform(2.5, 6.0))
        cycle_q = float(rng.uniform(9.5, 12.2))
        for t in range(S3_T_BLOCKS):
            K[s, t] = float(S3_UV_ASYMP[s] * (age_q ** S3_UV_POW) / (age_q ** S3_UV_POW + S3_UV_K0 ** S3_UV_POW))
            age_q += dq
            if age_q >= cycle_q:
                age_q = 0.05
                cycle_q = float(rng.uniform(8.8, 12.2))

        rw = float(S3_RHO_W[s])
        sig_eta = float(S3_SIG_W[s]) * math.sqrt(1.0 - rw * rw)
        w = float(rng.normal(0.0, S3_SIG_W[s]))
        uL = 0.0
        for t in range(S3_T_BLOCKS):
            w = rw * w + float(rng.normal(0.0, sig_eta))
            W[s, t] = w
            uL = S3_PHI_L * uL + float(rng.normal(0.0, 0.56))
            L[s, t] = float(np.clip(1.65 + uL - 0.24 * w - 0.025 * K[s, t], 0.35, 2.95))
            M[s, t] = (
                S3_M0_OBS[s]
                + S3_G_W * w
                + S3_G_L * L[s, t]
                + S3_G_K * K[s, t]
                + S3_G_KL * K[s, t] * L[s, t]
                + S3_G_L2 * (L[s, t] ** 2)
            )
            e = float(rng.normal(0.0, S3_SIG_EPS[s]))
            EPS[s, t] = e
            sc = 1.0 + S3_GAMMA_WL * (L[s, t] - S3_L_REF)
            Y[s, t] = S3_ALPHA_OBS[s] + S3_BETA_K * K[s, t] + S3_BETA_L * L[s, t] + S3_BETA_KL * K[s, t] * L[s, t] + sc * w + e

    truth_q_mat = _s3_project_dispatches(
        S3_ALPHA_OBS, S3_BETA_K, S3_BETA_L, S3_BETA_KL, S3_GAMMA_WL, S3_SIG_W, S3_SIG_EPS, tail_mode="gauss"
    )
    truth_q6 = {OBSERVATORIES[i]: float(truth_q_mat[i, 5]) for i in range(N_OBS)}
    return {
        "K": K,
        "W": W,
        "L": L,
        "M": M,
        "Y": Y,
        "EPS": EPS,
        "k_sched": S3_K_SCHED.copy(),
        "l_plan": S3_L_PLAN_2027.copy(),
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
# STEP 3 ESTIMATORS: Cavity Watchdog Multi-Layer Non-Separable ACF Inversion
# (ackerberg_caves_frazer_markov_transmission)
# ===========================================================================

def _s3_acf_stage1(s3, s1_mode="poly3"):
    K, L, M, Y = s3["K"], s3["L"], s3["M"], s3["Y"]
    T_len = K.shape[1]
    Phi = np.zeros((N_OBS, T_len))
    coefs = []
    stats = []
    for s in range(N_OBS):
        km, ks = float(K[s].mean()), float(K[s].std())
        lm, ls = float(L[s].mean()), float(L[s].std())
        mm, ms = float(M[s].mean()), float(M[s].std())
        stats.append((km, ks, lm, ls, mm, ms))
        k_s = (K[s] - km) / ks
        l_s = (L[s] - lm) / ls
        m_s = (M[s] - mm) / ms
        vars3 = [k_s, l_s, m_s]
        if s1_mode == "poly3":
            cols = [np.ones(T_len)]
            for a in range(3):
                cols.append(vars3[a])
                for b in range(a, 3):
                    cols.append(vars3[a] * vars3[b])
                    for c in range(b, 3):
                        cols.append(vars3[a] * vars3[b] * vars3[c])
            P = np.column_stack(cols)
            coef = np.linalg.lstsq(P, Y[s], rcond=None)[0]
            Phi[s] = P @ coef
            coefs.append(coef)
        elif s1_mode == "poly4_ridge":
            cols = [np.ones(T_len)]
            for a in range(3):
                cols.append(vars3[a])
                for b in range(a, 3):
                    cols.append(vars3[a] * vars3[b])
                    for c in range(b, 3):
                        cols.append(vars3[a] * vars3[b] * vars3[c])
                        for d in range(c, 3):
                            cols.append(vars3[a] * vars3[b] * vars3[c] * vars3[d])
            P = np.column_stack(cols)
            lam = 1e-2 * np.eye(P.shape[1])
            lam[0, 0] = 0.0
            coef = np.linalg.solve(P.T @ P + lam, P.T @ Y[s])
            Phi[s] = P @ coef
            coefs.append(coef)
        elif s1_mode == "spline":
            qs = [-1.0, 0.0, 1.0]
            bk = [k_s, k_s ** 2] + [np.maximum(k_s - q, 0.0) ** 2 for q in qs]
            bl = [l_s, l_s ** 2] + [np.maximum(l_s - q, 0.0) ** 2 for q in qs]
            bm = [m_s, m_s ** 2] + [np.maximum(m_s - q, 0.0) ** 2 for q in qs]
            cols = [np.ones(T_len)] + bk + bl + bm + [
                k_s * l_s, k_s * m_s, l_s * m_s, k_s * l_s * m_s, (l_s ** 2) * m_s, l_s ** 3
            ]
            P = np.column_stack(cols)
            coef = np.linalg.lstsq(P, Y[s], rcond=None)[0]
            Phi[s] = P @ coef
            coefs.append(coef)
        else:
            raise ValueError(s1_mode)
    return Phi, coefs, stats


def _s3_make_Z(cols):
    out = []
    for C in cols:
        Cd = C - C.mean(axis=1, keepdims=True)
        out.append((Cd / np.maximum(Cd.std(), 1e-9)).ravel())
    return np.column_stack(out)


def _s3_fit_acf_core(s3, s1_mode="poly3", use_lag2=False, two_step=False, fix_gwl=None):
    K, L, M, Y = s3["K"], s3["L"], s3["M"], s3["Y"]
    Phi, coefs, stats = _s3_acf_stage1(s3, s1_mode)
    eps_hat = Y - Phi

    K_t = K[:, 2:]
    L_l = L[:, 1:-1]
    M_l = M[:, 1:-1]
    L_l2 = L[:, :-2]
    M_l2 = M[:, :-2]
    Kc = K_t - K_t.mean()
    L1c = L_l - L_l.mean()
    M1c = M_l - M_l.mean()
    L2c = L_l2 - L_l2.mean()
    M2c = M_l2 - M_l2.mean()

    if use_lag2:
        Z = _s3_make_Z([Kc, L1c, Kc * L1c, M1c, L1c * M1c, L1c ** 2, L2c, L2c * M2c])
    else:
        Z = _s3_make_Z([Kc, L1c, Kc * L1c, M1c, L1c * M1c, L1c ** 2, M1c ** 2])

    def get_eta(th):
        bK, bL, bKL = float(th[0]), float(th[1]), float(th[2])
        gWL = float(fix_gwl) if fix_gwl is not None else float(th[3])
        sc_all = np.maximum(1.0 + gWL * (L - S3_L_REF), 0.15)
        num_all = Phi - (bK * K + bL * L + bKL * K * L)
        inv_sc = 1.0 / sc_all
        alpha_s = np.sum(num_all * inv_sc, axis=1) / np.sum(inv_sc, axis=1)
        w_all = (num_all - alpha_s[:, None]) * inv_sc
        wt, wl = w_all[:, 2:], w_all[:, 1:-1]
        eta = np.zeros_like(wt)
        for s in range(N_OBS):
            wls = wl[s] - wl[s].mean()
            wts = wt[s]
            rho = float(np.dot(wls, wts - wts.mean()) / max(np.dot(wls, wls), 1e-9))
            eta[s] = (wts - wts.mean()) - rho * wls
        return eta.ravel(), alpha_s, w_all

    W_mat = np.eye(Z.shape[1])

    def obj(th):
        e, _, _ = get_eta(th)
        m = (Z.T @ e) / float(len(e))
        return float(m @ W_mat @ m)

    x0 = [0.0, 0.0, 0.0] if fix_gwl is not None else [0.0, 0.0, 0.0, 0.0]
    res = minimize(obj, x0, method="BFGS")
    if two_step:
        e1, _, _ = get_eta(res.x)
        G = Z * e1[:, None]
        W_mat = np.linalg.inv((G.T @ G) / float(len(e1)) + 1e-6 * np.eye(Z.shape[1]))
        res = minimize(obj, res.x, method="BFGS")

    e_fin, alpha_s, w_all = get_eta(res.x)
    bK, bL, bKL = float(res.x[0]), float(res.x[1]), float(res.x[2])
    gWL = float(fix_gwl) if fix_gwl is not None else float(res.x[3])
    m_vec = (Z.T @ e_fin) / float(len(e_fin))
    m_norm = float(np.linalg.norm(m_vec))
    return {
        "bK": bK,
        "bL": bL,
        "bKL": bKL,
        "gWL": gWL,
        "alpha_s": alpha_s,
        "w_all": w_all,
        "eps_hat": eps_hat,
        "Phi": Phi,
        "coefs": coefs,
        "stats": stats,
        "obj": float(res.fun),
        "m_norm": m_norm,
    }


def estimate_step3(s3, mode="golden"):
    K, L, M, Y = s3["K"], s3["L"], s3["M"], s3["Y"]
    T_len = K.shape[1]
    max_q = max(QUARTERS)

    if mode == "direct":
        # Layer 1: Direct empirical exceedance rate by exposure-age window K ignoring shutter duty L
        q_mat = np.zeros((N_OBS, max_q))
        for s in range(N_OBS):
            for k in range(max_q):
                sel = np.abs(K[s] - float(S3_K_SCHED[s, k])) <= 1.2
                if int(sel.sum()) < 20:
                    sel = np.abs(K[s] - float(S3_K_SCHED[s, k])) <= 2.5
                q_mat[s, k] = S3_BLOCKS_PER_Q * float(np.mean(np.abs(Y[s, sel]) >= S3_BARRIER_U0))
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "hurried":
        # Layer 2A (Reflex Panel OLS): Y ~ obs + K + L + K*L without M (wrong-signed bL from endogenous shutter curtailment)
        idx_s = np.repeat(np.arange(N_OBS), T_len)
        X_ols = np.column_stack([np.eye(N_OBS)[idx_s], K.ravel(), L.ravel(), (K * L).ravel()])
        b = np.linalg.lstsq(X_ols, Y.ravel(), rcond=None)[0]
        r = (Y.ravel() - X_ols @ b).reshape(N_OBS, T_len)
        q_mat = _s3_project_dispatches(
            b[:N_OBS], float(b[N_OBS]), float(b[N_OBS + 1]), float(b[N_OBS + 2]),
            0.0, np.std(r, axis=1), np.zeros(N_OBS), tail_mode="gauss",
        )
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "poly3_m":
        # Layer 2B (All-covariate ML/GAM collider magnet): Poly-3 controlling directly for guard_heater_mw M at site mean M.
        # Achieves R^2 = 0.816 and spotless white residuals (ac1 = -0.004) while absorbing shutter load into M!
        Phi3, coefs, stats = _s3_acf_stage1(s3, "poly3")
        r_s1 = Y - Phi3
        q_mat = np.zeros((N_OBS, max_q))
        for s in range(N_OBS):
            km, ks, lm, ls, _, _ = stats[s]
            sd_e = float(np.std(r_s1[s]))
            coef = coefs[s]
            for k in range(max_q):
                v3 = [(float(S3_K_SCHED[s, k]) - km) / ks, (float(S3_L_PLAN_2027[s]) - lm) / ls, 0.0]
                row = [1.0]
                for a in range(3):
                    row.append(v3[a])
                    for b in range(a, 3):
                        row.append(v3[a] * v3[b])
                        for c in range(b, 3):
                            row.append(v3[a] * v3[b] * v3[c])
                mu = float(np.dot(row, coef))
                p = float((1.0 - norm.cdf((S3_BARRIER_U0 - mu) / sd_e)) + norm.cdf((-S3_BARRIER_U0 - mu) / sd_e))
                q_mat[s, k] = S3_BLOCKS_PER_Q * p
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "2sls":
        # Layer 3A (Textbook lagged-level 2SLS IV): IV = L_{t-1}, K*L_{t-1}, M_{t-1} (first-stage F > 2,000)
        K1, L1, Y1 = K[:, 1:].ravel(), L[:, 1:].ravel(), Y[:, 1:].ravel()
        L_l1, M_l1 = L[:, :-1].ravel(), M[:, :-1].ravel()
        Obs1 = np.eye(N_OBS)[np.repeat(np.arange(N_OBS), T_len - 1)]
        X_e = np.column_stack([Obs1, K1, L1, K1 * L1])
        Z_i = np.column_stack([Obs1, K1, L_l1, K1 * L_l1, M_l1])
        b = np.linalg.lstsq(Z_i @ np.linalg.lstsq(Z_i, X_e, rcond=None)[0], Y1, rcond=None)[0]
        r = Y - (b[:N_OBS, None] + b[N_OBS] * K + b[N_OBS + 1] * L + b[N_OBS + 2] * K * L)
        q_mat = _s3_project_dispatches(
            b[:N_OBS], float(b[N_OBS]), float(b[N_OBS + 1]), float(b[N_OBS + 2]),
            0.0, np.std(r, axis=1), np.zeros(N_OBS), tail_mode="gauss",
        )
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "dyn_ar1":
        # Layer 3B (Dynamic AR(1) OLS): Y_t ~ obs + Y_{t-1} + K_t + L_t + K_t*L_t
        Obs1 = np.eye(N_OBS)[np.repeat(np.arange(N_OBS), T_len - 1)]
        X_dyn = np.column_stack([Obs1, Y[:, :-1].ravel(), K[:, 1:].ravel(), L[:, 1:].ravel(), (K[:, 1:] * L[:, 1:]).ravel()])
        b_d = np.linalg.lstsq(X_dyn, Y[:, 1:].ravel(), rcond=None)[0]
        rho_d = float(b_d[N_OBS])
        r_d = (Y[:, 1:].ravel() - X_dyn @ b_d).reshape(N_OBS, T_len - 1)
        sd_stat_d = np.std(r_d, axis=1) / math.sqrt(max(1.0 - rho_d * rho_d, 0.05))
        q_mat = _s3_project_dispatches(
            b_d[:N_OBS] / (1.0 - rho_d), float(b_d[N_OBS + 1]) / (1.0 - rho_d),
            float(b_d[N_OBS + 2]) / (1.0 - rho_d), float(b_d[N_OBS + 3]) / (1.0 - rho_d),
            0.0, sd_stat_d, np.zeros(N_OBS), tail_mode="gauss",
        )
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "rigorous":
        # Layer 3C (Rigorous Standard Dynamic-Panel GMM): Linear quasi-differenced GMM (Y_t - rho Y_{t-1})
        # with lag-1 and lag-2 predetermined instruments, ignoring M and multiplicative gWL!
        K_t, L_t, K_l, L_l = K[:, 2:], L[:, 2:], K[:, 1:-1], L[:, 1:-1]
        L_l2 = L[:, :-2]
        Kc, L1c, L2c = K_t - K_t.mean(), L_l - L_l.mean(), L_l2 - L_l2.mean()
        Z_noM = _s3_make_Z([Kc, L1c, Kc * L1c, L2c, Kc * L2c])

        def qd_obj(p):
            bK, bL, bKL, rho = p
            e = (Y[:, 2:] - (bK * K_t + bL * L_t + bKL * K_t * L_t)) - rho * (
                Y[:, 1:-1] - (bK * K_l + bL * L_l + bKL * K_l * L_l)
            )
            e = (e - e.mean(axis=1, keepdims=True)).ravel()
            m = (Z_noM.T @ e) / float(len(e))
            return float(m @ m)

        rq = minimize(qd_obj, [0.0, 0.0, 0.0, 0.8], method="BFGS")
        raw_q = Y - (rq.x[0] * K + rq.x[1] * L + rq.x[2] * K * L)
        aq = raw_q.mean(axis=1)
        q_mat = _s3_project_dispatches(
            aq, float(rq.x[0]), float(rq.x[1]), float(rq.x[2]),
            0.0, np.std(raw_q - aq[:, None], axis=1), np.zeros(N_OBS), tail_mode="gauss",
        )
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "cutoff":
        # Literal subset-filter cutoff: empirical exceedance in +-(1.4 qtr, 0.45 h) around (K_s(k), L_plan)
        q_mat = np.zeros((N_OBS, max_q))
        for s in range(N_OBS):
            for k in range(max_q):
                sel = (np.abs(K[s] - float(S3_K_SCHED[s, k])) <= 1.4) & (np.abs(L[s] - float(S3_L_PLAN_2027[s])) <= 0.45)
                if int(sel.sum()) < 15:
                    sel = (np.abs(K[s] - float(S3_K_SCHED[s, k])) <= 2.2) & (np.abs(L[s] - float(S3_L_PLAN_2027[s])) <= 0.65)
                q_mat[s, k] = S3_BLOCKS_PER_Q * float(np.mean(np.abs(Y[s, sel]) >= S3_BARRIER_U0))
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "ofs":
        # Layer 3E (Ultimate One-Fact Shortcut): Full 2-stage additive ACF imposing gamma_wL = 0
        fit = _s3_fit_acf_core(s3, s1_mode="poly3", use_lag2=False, two_step=False, fix_gwl=0.0)
        q_mat = _s3_project_dispatches(
            fit["alpha_s"], fit["bK"], fit["bL"], fit["bKL"], 0.0,
            np.std(fit["w_all"], axis=1), np.std(fit["eps_hat"], axis=1), tail_mode="gauss",
        )
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    if mode == "over":
        # Over-correction: inflate structural load slopes and multiplicative fouling scaling by 1.35x-1.65x
        fit = _s3_fit_acf_core(s3, s1_mode="poly3", use_lag2=False, two_step=False, fix_gwl=None)
        q_mat = _s3_project_dispatches(
            fit["alpha_s"], fit["bK"] * 1.25, fit["bL"] * 1.35, fit["bKL"] * 1.35, fit["gWL"] * 1.65,
            np.std(fit["w_all"], axis=1) * 1.25, np.std(fit["eps_hat"], axis=1), tail_mode="gauss",
        )
        return q_mat, {OBSERVATORIES[i]: float(q_mat[i, 5]) for i in range(N_OBS)}

    cfg = {
        "golden":   ("poly3",       False, False, "gauss"),
        "v_spline": ("spline",      False, False, "emp"),
        "v_ridge":  ("poly4_ridge", False, False, "gauss"),
        "v_gmm2":   ("poly3",       True,  True,  "emp"),
    }[mode]
    fit = _s3_fit_acf_core(s3, s1_mode=cfg[0], use_lag2=cfg[1], two_step=cfg[2], fix_gwl=None)
    q_mat = _s3_project_dispatches(
        fit["alpha_s"], fit["bK"], fit["bL"], fit["bKL"], fit["gWL"],
        np.std(fit["w_all"], axis=1), np.std(fit["eps_hat"], axis=1),
        w_emp=fit["w_all"], e_emp=fit["eps_hat"], tail_mode=cfg[3],
    )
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

    # Step 3 empirical archive diagnostics (zero planted contest):
    # (a) Stage-1 Poly-3 Y ~ f(K, L, M) R^2 and residual lag-1 autocorrelation (white readout noise vs persistent OLS)
    # (b) Markov-innovation moment norm ||m||_2 for non-separable ACF vs additive ACF (gWL=0) vs panel OLS
    s3 = W["s3"]
    K3, L3, M3, Y3 = s3["K"], s3["L"], s3["M"], s3["Y"]
    fit_g = _s3_fit_acf_core(s3, "poly3", False, False, fix_gwl=None)
    fit_add = _s3_fit_acf_core(s3, "poly3", False, False, fix_gwl=0.0)
    r_s1 = fit_g["eps_hat"]
    s3_r2_s1 = float(1.0 - np.var(r_s1) / np.var(Y3))
    s3_ac1_s1 = float(np.mean([np.corrcoef(r_s1[s, :-1], r_s1[s, 1:])[0, 1] for s in range(N_OBS)]))

    idx_s = np.repeat(np.arange(N_OBS), K3.shape[1])
    X_ols = np.column_stack([np.eye(N_OBS)[idx_s], K3.ravel(), L3.ravel(), (K3 * L3).ravel()])
    b_ols = np.linalg.lstsq(X_ols, Y3.ravel(), rcond=None)[0]
    r_ols = (Y3.ravel() - X_ols @ b_ols).reshape(N_OBS, K3.shape[1])
    s3_r2_ols = float(1.0 - np.var(r_ols) / np.var(Y3))
    s3_ac1_ols = float(np.mean([np.corrcoef(r_ols[s, :-1], r_ols[s, 1:])[0, 1] for s in range(N_OBS)]))

    # Evaluate predetermined Markov-innovation moment norm at OLS slopes (for rival falsification comparison)
    K_t, L_l, M_l = K3[:, 2:], L3[:, 1:-1], M3[:, 1:-1]
    Kc, L1c, M1c = K_t - K_t.mean(), L_l - L_l.mean(), M_l - M_l.mean()
    Z3 = _s3_make_Z([Kc, L1c, Kc * L1c, M1c, L1c * M1c, L1c ** 2, M1c ** 2])
    w_ols_imp = fit_g["Phi"] - (b_ols[:N_OBS, None] + b_ols[N_OBS] * K3 + b_ols[N_OBS + 1] * L3 + b_ols[N_OBS + 2] * K3 * L3)
    eta_ols = np.zeros_like(w_ols_imp[:, 2:])
    for s in range(N_OBS):
        wls = w_ols_imp[s, 1:-1] - w_ols_imp[s, 1:-1].mean()
        wts = w_ols_imp[s, 2:]
        rho_o = float(np.dot(wls, wts - wts.mean()) / max(np.dot(wls, wls), 1e-9))
        eta_ols[s] = (wts - wts.mean()) - rho_o * wls
    m_norm_ols = float(np.linalg.norm((Z3.T @ eta_ols.ravel()) / float(eta_ols.size)))

    # Heteroskedastic amplification check on additive ACF (gWL=0) fouling innovations vs L_{t-1}
    w_add = fit_add["w_all"]
    corr_add_sq_L = float(np.corrcoef((w_add[:, 2:] ** 2).ravel(), L3[:, 2:].ravel())[0, 1])
    corr_gold_sq_L = float(np.corrcoef((fit_g["w_all"][:, 2:] ** 2).ravel(), L3[:, 2:].ravel())[0, 1])

    return {
        "d1_hb_tb_lag3_fwd": r_fwd,
        "d1_hb_tb_lag3_rev": r_rev,
        "d1_hb_tb_lag3_asym": d1_asym,
        "d2_excl_t_golden": t_z_golden,
        "d2_excl_t_naive_qr": t_z_naive,
        "d2_excl_t_2sls": t_z_2sls,
        "d3_s1_r2": s3_r2_s1,
        "d3_s1_resid_ac1": s3_ac1_s1,
        "d3_ols_r2": s3_r2_ols,
        "d3_ols_resid_ac1": s3_ac1_ols,
        "d3_acf_bK": fit_g["bK"],
        "d3_acf_bL": fit_g["bL"],
        "d3_acf_bKL": fit_g["bKL"],
        "d3_acf_gWL": fit_g["gWL"],
        "d3_ols_bL": float(b_ols[N_OBS + 1]),
        "d3_m_norm_golden": fit_g["m_norm"],
        "d3_m_norm_add_acf": fit_add["m_norm"],
        "d3_m_norm_ols": m_norm_ols,
        "d3_corr_w2_L_add": corr_add_sq_L,
        "d3_corr_w2_L_gold": corr_gold_sq_L,
    }


def evaluate(W):
    s1_modes = ["golden", "v_loo", "v_trim", "v_huber", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S1 = {m: estimate_step1(W["s1"], m) for m in s1_modes}

    s2_modes = ["golden", "v_dhat", "v_gmm", "v_zbins", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S2 = {m: estimate_step2(W["s2"], m) for m in s2_modes}

    s3_modes = ["golden", "v_spline", "v_ridge", "v_gmm2", "direct", "hurried", "poly3_m", "2sls", "dyn_ar1", "rigorous", "ofs", "cutoff", "over"]
    S3_full = {m: estimate_step3(W["s3"], m) for m in s3_modes}
    S3_mat = {m: S3_full[m][0] for m in s3_modes}
    S3_q6 = {m: S3_full[m][1] for m in s3_modes}

    truth_m, truth_q = annualized_cost_grid(W["s1"]["truth_hours"], W["s2"]["truth_q90"], W["s3"]["truth_q_mat"])
    gold_m, gold_q = annualized_cost_grid(S1["golden"], S2["golden"], S3_mat["golden"])

    v1_list = ["golden", "v_loo", "v_trim", "v_huber"]
    v2_list = ["golden", "v_dhat", "v_gmm", "v_zbins"]
    v3_list = ["golden", "v_spline", "v_ridge", "v_gmm2"]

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

    fals_golden = float(diag["d2_excl_t_golden"] / 10.0 + diag["d3_m_norm_golden"] * 2.0)
    fals_hurried = float(diag["d2_excl_t_naive_qr"] / 10.0 + diag["d3_m_norm_ols"] * 12.0 + 3.0)
    fals_rigorous = float(diag["d2_excl_t_2sls"] / 10.0 + diag["d3_m_norm_add_acf"] * 25.0 + 4.0)
    fals_direct = float(diag["d2_excl_t_naive_qr"] / 10.0 + diag["d3_m_norm_ols"] * 15.0 + 4.0)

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
                "title": "BSRN continuous-duty cavity-watchdog field-verification dispatch trajectory",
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
                "said_out_loud": "Unobserved persistent optical-window fouling simultaneously curtails historical shutter hours, compounds aperture-open heat load multiplicatively, and drives the electrical-substitution guard-heater servo, so direct control for guard-heater power absorbs shutter load while additive dynamic models miss load-compounded fouling dispersion.",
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
            "calibrated": {"none": "no shipped archive observes forward FY2027/28-FY2029/30 multi-quarter costs or continuous-duty BSRN cavity dispatch counts"},
            "hedge": hedge_m,
            "cutoff": cutoff_m,
        },
        "falsification": {
            "check": "Multi-archive structural identification check: de-synopted HB->TB lag-3 asymmetry + IVQR quantile-exclusion |t_Z| + non-separable ACF Markov-innovation moment orthogonality and fouling-load variance invariance",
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
    print("\n=== ARCHITECTURE 10 DIAGNOSTICS & MARGIN AUDIT ===")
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
        vals = [f"{m}={res['S3_q6'][m][st]:.2f}" for m in ["golden", "v_spline", "v_ridge", "v_gmm2", "direct", "hurried", "poly3_m", "2sls", "dyn_ar1", "rigorous", "ofs", "cutoff", "over"]]
        print(f"  {st:14s}: " + " | ".join(vals))
    tots_g = np.sum(res["S3_mat"]["golden"], axis=0)
    tots_h = np.sum(res["S3_mat"]["hurried"], axis=0)
    print(f"  Network S3 Q1..Q12 golden:  {[round(float(x),1) for x in tots_g]}")
    print(f"  Network S3 Q1..Q12 hurried: {[round(float(x),1) for x in tots_h]}")
    for extra_m in ["direct", "hurried", "poly3_m", "2sls", "dyn_ar1", "rigorous", "ofs", "cutoff", "over"]:
        em, _ = annualized_cost_grid(res["S1"]["golden"], res["S2"]["golden"], res["S3_mat"][extra_m])
        print(f"  S3-only[{extra_m:8s}] -> {max(MEMBERS, key=lambda x: em[x])} (J={-em[max(MEMBERS, key=lambda x: em[x])]:.2f})")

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
