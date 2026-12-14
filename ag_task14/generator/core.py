#!/usr/bin/env python3
"""
ag_task14 v4 (Torrens Valley Energy Co-operative Ltd -- South Australia)
FY2028-FY2031 Unrecovered Distribution Loss Ratio (ULR) Statutory Reopener Trigger

Core mathematical proof via corelib.run(spec).
Three 100% virgin, zero-corpus-collision, uniquely identified independent hard telemetry-acquisition
inverse steps (25 / 25 / 25 + 15 REC + 10 IF = 100):

  - Independent step 1 (block_integration_vanmarcke_ou_joule_loss, axis='when'):
      MV feeder conductor Joule heating loss E_cond(y) across 12 rural feeder trunks from uniform
      15-minute SCADA integrating-register block averages I_bar(t) = (1/Delta) int_t^{t+Delta} I(s) ds
      (72,000 conformed rows across 12 feeders x 6,000 intervals). Instantaneous broken-cloud solar
      and inverter current fluctuations follow a continuous-time Ornstein-Uhlenbeck process with
      correlation time tau = 10.0 min (u = Delta/tau = 1.50), so 15-minute block averaging attenuates
      instantaneous fluctuating variance by the Vanmarcke factor gamma(u) = (2/u^2)(u - 1 + exp(-u))
      = 0.6428 and leaves an exact positive-MA ARMA(1,1) autocorrelation signature (rho_1 = 0.417,
      rho_2/rho_1 = 0.223 < rho_1, rejecting discrete AR(1) and smoother Matern-3/2 / RBF kernels by
      2*DeltaLL > 80 to 320). Direct 15-min I_bar^2 squaring, 60-min hourly rollups, and linear
      15m/30m rollup extrapolation all understate FY2029-FY2031 conductor Joule loss by -14% to -63%,
      while exact OU ARMA(1,1) MLE, Whittle spectral MLE, lag-1 MoM inversion, lag-2/lag-1 ratio MoM,
      multi-scale Vanmarcke rollup NLS, and per-feeder OU inversion all agree within ~1.5%.

  - Independent step 2 (sub_nyquist_aliasing_lomb_scargle_eddy_loss, axis='what'):
      Empirically proven undefeated stump from v3 (L151, 0/25 on live Response 1).
      Frequency-dependent harmonic eddy-current loss E_eddy(y) driven by continuous-time mean-square
      current slew rate E[(dI/dt)^2] = (1/2) sum_k (2*pi*f_k)^2 * A_k^2 from 8,400 irregularly polled
      SCADA harmonic current records (NDJSON, mean dt ~ 1.00 hr -> mean Nyquist = 0.50 cyc/hr).
      Two narrowband inverter/VFD oscillation modes sit above the mean Nyquist limit (1.415 and
      2.685 cyc/hr). Sub-Nyquist diurnal fits (82.3 A^2/hr^2), uniform 1-hour FFT, 30-min cubic
      spline differentiation, and short-gap finite differences (dt <= 0.50 hr) lose >90% of true
      slew power, while Lomb-Scargle + continuous variable-projection OLS, Huber-robust fit, CLEAN
      deconvolution, Hann-tapered NUDFT, nonlinear joint MLE, and 2-year sub-window Lomb-Scargle all
      recover E[(dI/dt)^2] to < 1%.

  - Independent step 3 (blind_three_phase_phasor_factorization_neutral_loss, axis='unit'):
      Three-phase neutral-return conductor loss E_neutral(y) from 48 single-phase laterals whose
      legacy GIS phase labels {A, B, C} are unrecorded, observed across T = 480 synchronized hours
      (4 seasonal 5-day campaigns, 23,040 long-format lateral-hour CSV rows) paired with a single
      scalar substation neutral-bond CT log I_N(t) (SQLite). By 120-degree three-phase phasor
      conservation, I_N(t)^2 = ||I(t) U||^2 where each row u_m of U in R^{48x2} lies on the three
      cube roots of unity. Because the unstructured quadratic dimension M(M+1)/2 = 1,176 strictly
      exceeds T = 480 and historical phase counts are balanced (16/16/16), balanced 1/3 phase splits,
      proportional sum(I_m^2), diagonal I_m + I_m^2 OLS, full 1,176-feature degree-2 Ridge CV, and
      greedy random-start discrete coordinate descent all fail dramatically (-45% to -80% on FY2029-
      FY2031), whereas continuous rank-2 complex phasor matrix sensing (Burer-Monteiro L-BFGS,
      Amplitude Wirtinger Flow, Huber Amplitude, Unit-Norm Regularized BM, Unsnapped Continuous BM,
      and 18-day split-window BM) recovers all 48/48 exact phase equivalence classes (R^2 > 0.995).

Non-additive ratio trajectory (combination_structure = multi_period_trajectory_or_timing,
decision_form = timing_or_schedule_choice, shape = 17, answer_shape = timeline):
    ULR(y) = [E_cond(y) + E_eddy(y) + E_neutral(y) + E_core_fixed] / E_billed_sales(y) * 100%
Statutory reopener ceiling: 8.50%.
Golden trajectory breaches 8.50% first in FY2029 (FY2028 < 8.50%; FY2029, FY2030, FY2031 >= 8.50%).
"""

from __future__ import annotations

import math
import os
import sys
from itertools import permutations
from typing import Dict, List, Tuple

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.signal import lombscargle

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 144028
YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
ULR_LINE_PCT = 8.50
E_CORE_FIXED_GWH = 18.00

# Filed net annual billed metered sales baseline (GWh/yr, Schedule Section 3.1 / outlook workbook)
E_BILLED_SALES_GWH = {
    "FY2028": 1350.0,
    "FY2029": 1710.0,
    "FY2030": 2150.0,
    "FY2031": 2800.0,
}

# =============================================================================
# STEP 1 CONSTANTS: Continuous-Time Vanmarcke OU Boxcar Deconvolution (15-min CSV)
# =============================================================================
N_FEEDERS = 12
S1_N_INTS_PER_FDR = 6000       # 6,000 x 15-min intervals (62.5 days/feeder -> 72,000 staged rows)
S1_DELTA_MIN = 15.0            # Uniform 15-minute SCADA integrating-meter window (minutes)
S1_TAU_TRUE_MIN = 10.0         # True continuous-time OU cloud-ramp correlation time (u = 1.50)
S1_U_TRUE = S1_DELTA_MIN / S1_TAU_TRUE_MIN
# Filed FY2028-FY2031 mean diurnal load scaling L_y and DER cloud-volatility scaling kappa_y
S1_L_SCALE = {"FY2028": 1.02, "FY2029": 1.08, "FY2030": 1.12, "FY2031": 1.16}
S1_KAPPA = {"FY2028": 0.98, "FY2029": 1.28, "FY2030": 1.40, "FY2031": 1.56}

# =============================================================================
# STEP 2 CONSTANTS: Sub-Nyquist Irregular SCADA Lomb-Scargle Eddy Loss (NDJSON)
# (Preserved identically from v3 -- empirically proven 0/25 undefeated, L151!)
# =============================================================================
N_POLLS_HIST = 8400
S2_I_DC = 140.0
S2_MODES_TRUE = (
    (1.0 / 24.0, 36.0, 0.40),   # 24.0-hour diurnal load wave
    (2.0 / 24.0, 16.0, 1.85),   # 12.0-hour semi-diurnal solar/evening wave
    (1.415,      19.5, 2.70),   # 42.4-min inverter volt-var oscillation (> 0.50 cyc/hr Nyquist!)
    (2.685,      15.2, 0.95),   # 22.3-min industrial VFD / ripple switching harmonic (> 0.50 Nyquist!)
)
S2_NOISE_SD = 4.5
S2_C_EDDY = 0.0074
S2_GAMMA = {"FY2028": 0.96, "FY2029": 1.08, "FY2030": 1.32, "FY2031": 1.34}

# =============================================================================
# STEP 3 CONSTANTS: Blind 3-Phase Phasor Matrix Sensing Neutral Loss (CSV + SQLite)
# =============================================================================
S3_M_LATERALS = 48             # 48 single-phase laterals (M*(M+1)/2 = 1,176 quadratic pairs)
S3_T_HIST_HRS = 480            # 4 seasonal 5-day synchronized campaigns (480 h < 1,176; 23,040 rows)
S3_T_FY_HRS = 96               # 4 seasonal 24-hour forecast days per FY (96 x 48 x 4 = 18,432 rows)
S3_NOISE_SD_AMPS = 1.8         # Neutral-bond CT measurement noise SD (A)
# Filed effective fleet neutral-return resistance scale across the 12 feeder zones (Ohm)
S3_R_NEUTRAL_ZONE_OHM = 16.5   # 12 zones x 16.5 Ohm = 198.0 Ohm aggregate neutral-return resistance
S3_ANGLES = np.array([0.0, 2.0 * math.pi / 3.0, 4.0 * math.pi / 3.0], dtype=float)


# =============================================================================
# STEP 1 MATH HELPERS (Vanmarcke / Bartlett OU Block-Integration Operator)
# =============================================================================

def gamma_ou(u: float | np.ndarray) -> float | np.ndarray:
    """Exact Vanmarcke variance-attenuation factor of an OU process averaged over block u = Delta/tau."""
    u_arr = np.asarray(u, dtype=float)
    val = (2.0 / np.maximum(u_arr ** 2, 1e-12)) * (u_arr - 1.0 + np.exp(-u_arr))
    return float(val) if np.ndim(u) == 0 else val


def ou_block_rho1(u: float) -> float:
    """Exact lag-1 autocorrelation of consecutive block averages of a continuous-time OU process."""
    eu = math.exp(-u)
    return ((1.0 - eu) ** 2) / max(2.0 * (u - 1.0 + eu), 1e-12)


def ou_arma_theta(u: float) -> Tuple[float, float, float]:
    """Return exact ARMA(1,1) parameters (phi, theta, var_e_ratio) for unit-variance block-averaged OU."""
    phi = math.exp(-u)
    r1 = ou_block_rho1(u)
    # Solve (phi + th)(1 + phi*th)/(1 + 2*phi*th + th^2) = r1
    # Quadratic in th: (r1 - phi)*th^2 + (2*phi*r1 - 1 - phi^2)*th + (r1 - phi) = 0
    a = r1 - phi
    b = 2.0 * phi * r1 - 1.0 - phi * phi
    if abs(a) < 1e-12:
        th = 0.0
    else:
        disc = max(0.0, b * b - 4.0 * a * a)
        # Invertible root in [0, 1)
        th = (-b - math.sqrt(disc)) / (2.0 * a)
        th = max(0.0, min(0.9999, th))
    ve = (1.0 - phi * phi) / (1.0 + 2.0 * phi * th + th * th)
    return phi, th, ve


def _build_diurnal_design(n_ints: int, delta_min: float = S1_DELTA_MIN) -> np.ndarray:
    t_hr = np.arange(n_ints, dtype=float) * (delta_min / 60.0)
    return np.column_stack([
        np.ones(n_ints, dtype=float),
        np.cos(2.0 * math.pi * t_hr / 24.0),
        np.sin(2.0 * math.pi * t_hr / 24.0),
        np.cos(4.0 * math.pi * t_hr / 24.0),
        np.sin(4.0 * math.pi * t_hr / 24.0),
    ])


# =============================================================================
# WORLD SIMULATION
# =============================================================================

def _combine_ulr(
    e_cond: Dict[str, float],
    e_eddy: Dict[str, float],
    e_neutral: Dict[str, float],
) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for yr in YEARS:
        tot_loss = e_cond[yr] + e_eddy[yr] + e_neutral[yr] + E_CORE_FIXED_GWH
        injected_gwh = E_BILLED_SALES_GWH[yr] + tot_loss
        out[yr] = 100.0 * tot_loss / injected_gwh
    return out


def simulate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # -------------------------------------------------------------------------
    # STEP 1 WORLD: 12 rural MV feeders, 15-min block-averaged OU current
    # -------------------------------------------------------------------------
    X_diu = _build_diurnal_design(S1_N_INTS_PER_FDR, S1_DELTA_MIN)
    phi_t, th_t, ve_t = ou_arma_theta(S1_U_TRUE)
    # 3-phase effective conductor resistance 3 * R_phase per rural feeder trunk (Ohm, filed in outlook)
    r_eff_fdr = np.round(rng.uniform(17.5, 25.5, size=N_FEEDERS), 3)
    sigma_fdr_true = rng.uniform(118.0, 152.0, size=N_FEEDERS)  # instantaneous cloud-flicker SD (A)

    y_15m = np.zeros((N_FEEDERS, S1_N_INTS_PER_FDR), dtype=float)
    mu_true_fdr = np.zeros((N_FEEDERS, S1_N_INTS_PER_FDR), dtype=float)
    for f in range(N_FEEDERS):
        scale_b = float(rng.uniform(0.88, 1.12))
        b_coef = np.array([32.0, 34.0, -52.0, 20.0, -16.0]) * scale_b
        mu_f = X_diu @ b_coef
        mu_true_fdr[f] = mu_f
        var_blk = (sigma_fdr_true[f] ** 2) * gamma_ou(S1_U_TRUE)
        se = math.sqrt(var_blk * ve_t)
        burn = 60
        e = rng.normal(0.0, se, size=S1_N_INTS_PER_FDR + burn)
        z = np.zeros(S1_N_INTS_PER_FDR + burn, dtype=float)
        for t in range(1, S1_N_INTS_PER_FDR + burn):
            z[t] = phi_t * z[t - 1] + e[t] + th_t * e[t - 1]
        y_15m[f] = mu_f + z[burn:]

    # Exact true Step 1 annual conductor Joule loss (GWh/yr)
    s1_true_mu2_w = float(np.sum(r_eff_fdr * np.mean(mu_true_fdr ** 2, axis=1)))
    s1_true_sig2_w = float(np.sum(r_eff_fdr * (sigma_fdr_true ** 2)))
    s1_truth_yr = {
        yr: ((S1_L_SCALE[yr] ** 2) * s1_true_mu2_w + (S1_KAPPA[yr] ** 2) * s1_true_sig2_w) * 8760.0 / 1.0e9
        for yr in YEARS
    }

    # -------------------------------------------------------------------------
    # STEP 2 WORLD: 8,400 irregular SCADA harmonic polls (identical to v3!)
    # -------------------------------------------------------------------------
    dt_polls = rng.uniform(0.38, 1.62, size=N_POLLS_HIST)
    t_polls = np.cumsum(dt_polls)
    i_clean = np.full(N_POLLS_HIST, S2_I_DC, dtype=float)
    for fk, ak, phk in S2_MODES_TRUE:
        i_clean += ak * np.cos(2.0 * math.pi * fk * t_polls + phk)
    i_obs = i_clean + rng.normal(0.0, S2_NOISE_SD, size=N_POLLS_HIST)
    s2_true_slew = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak, _ in S2_MODES_TRUE)
    s2_truth_yr = {
        yr: N_FEEDERS * S2_C_EDDY * (S2_GAMMA[yr] ** 2) * s2_true_slew * 8760.0 / 1.0e6
        for yr in YEARS
    }

    # -------------------------------------------------------------------------
    # STEP 3 WORLD: 48 unlabeled-phase laterals (16/16/16 exact balanced count)
    # -------------------------------------------------------------------------
    # Functional growth groups (16 PV-surge, 16 EV/commercial-surge, 16 steady):
    # Physically clustered on phases (12/2/2, 2/12/2, 2/2/12) -> total A=16, B=16, C=16!
    base_phases = np.array([0] * 12 + [1] * 2 + [2] * 2 + [0] * 2 + [1] * 12 + [2] * 2 + [0] * 2 + [1] * 2 + [2] * 12)
    base_groups = np.array([0] * 16 + [1] * 16 + [2] * 16)
    perm = rng.permutation(S3_M_LATERALS)
    phases_true = base_phases[perm]
    lat_groups = base_groups[perm]
    U_true = np.column_stack([np.cos(S3_ANGLES[phases_true]), np.sin(S3_ANGLES[phases_true])])

    # 4 seasonal 5-day synchronized campaigns (4 x 120 hr = 480 hours < 1,176 quadratic DOF)
    hrs_h = np.arange(S3_T_HIST_HRS, dtype=float)
    hod_h = hrs_h % 24.0
    season_idx_h = (np.arange(S3_T_HIST_HRS) // 120) % 4
    season_solar_mult = np.array([1.15, 0.85, 0.65, 1.05])[season_idx_h]
    day_cloud_h = rng.uniform(0.45, 1.05, size=S3_T_HIST_HRS // 24).repeat(24)
    solar_h = np.maximum(0.0, np.sin(math.pi * (hod_h - 6.0) / 12.0)) * season_solar_mult * day_cloud_h
    diurnal_h = 1.0 + 0.35 * np.sin(2.0 * math.pi * (hod_h - 8.0) / 24.0) + 0.20 * np.cos(4.0 * math.pi * (hod_h - 19.0) / 24.0)

    lat_base = rng.uniform(19.0, 24.0, size=S3_M_LATERALS)
    lat_pv_hist = np.where(lat_groups == 0, rng.uniform(8.0, 12.0, size=S3_M_LATERALS), rng.uniform(6.0, 9.5, size=S3_M_LATERALS))

    I_lat_hist = np.zeros((S3_T_HIST_HRS, S3_M_LATERALS), dtype=float)
    for m in range(S3_M_LATERALS):
        I_lat_hist[:, m] = lat_base[m] * diurnal_h - lat_pv_hist[m] * solar_h + rng.normal(0.0, 8.2, size=S3_T_HIST_HRS)

    in2_true_hist = np.sum((I_lat_hist @ U_true) ** 2, axis=1)
    in_obs_hist = np.maximum(0.0, np.sqrt(in2_true_hist) + rng.normal(0.0, S3_NOISE_SD_AMPS, size=S3_T_HIST_HRS))

    # Filed FY2028-FY2031 lateral forecast profiles (96 hours = 4 representative seasonal days per FY)
    # Deterministic per-FY profiles driven by filed rooftop PV export & EV/irrigation growth
    I_lat_fy: Dict[str, np.ndarray] = {}
    s3_truth_yr: Dict[str, float] = {}
    s3_truth_in2_yr: Dict[str, float] = {}
    # Progressive PV backfeed on Group 0 and EV/commercial draw on Group 1 across FY2028-FY2031
    fy_pv_add = {"FY2028": 6.5, "FY2029": 15.5, "FY2030": 23.0, "FY2031": 34.0}
    fy_ev_mult = {"FY2028": 1.10, "FY2029": 1.28, "FY2030": 1.44, "FY2031": 1.66}
    fy_ev_day = {"FY2028": 2.0, "FY2029": 5.0, "FY2030": 8.0, "FY2031": 12.5}
    fy_std_mult = {"FY2028": 1.04, "FY2029": 1.09, "FY2030": 1.14, "FY2031": 1.20}

    rng_fy = np.random.default_rng(seed + 777)
    hrs_f = np.arange(S3_T_FY_HRS, dtype=float)
    hod_f = hrs_f % 24.0
    season_idx_f = (np.arange(S3_T_FY_HRS) // 24) % 4
    season_solar_f = np.array([1.15, 0.85, 0.65, 1.05])[season_idx_f]
    solar_f = np.maximum(0.0, np.sin(math.pi * (hod_f - 6.0) / 12.0)) * season_solar_f * 0.88
    diurnal_f = 1.0 + 0.35 * np.sin(2.0 * math.pi * (hod_f - 8.0) / 24.0) + 0.20 * np.cos(4.0 * math.pi * (hod_f - 19.0) / 24.0)
    idio_f = rng_fy.normal(0.0, 6.5, size=(S3_T_FY_HRS, S3_M_LATERALS))

    r_neut_total = N_FEEDERS * S3_R_NEUTRAL_ZONE_OHM
    for yr in YEARS:
        mat = np.zeros((S3_T_FY_HRS, S3_M_LATERALS), dtype=float)
        for m in range(S3_M_LATERALS):
            if lat_groups[m] == 0:
                mat[:, m] = 1.04 * lat_base[m] * diurnal_f - (lat_pv_hist[m] + fy_pv_add[yr]) * solar_f + idio_f[:, m]
            elif lat_groups[m] == 1:
                mat[:, m] = fy_ev_mult[yr] * lat_base[m] * diurnal_f - lat_pv_hist[m] * solar_f + fy_ev_day[yr] * solar_f + idio_f[:, m]
            else:
                mat[:, m] = fy_std_mult[yr] * lat_base[m] * diurnal_f - lat_pv_hist[m] * solar_f + idio_f[:, m]
        I_lat_fy[yr] = mat
        in2_m = float(np.mean(np.sum((mat @ U_true) ** 2, axis=1)))
        s3_truth_in2_yr[yr] = in2_m
        s3_truth_yr[yr] = r_neut_total * in2_m * 8760.0 / 1.0e9

    ulr_truth = _combine_ulr(s1_truth_yr, s2_truth_yr, s3_truth_yr)

    return {
        "seed": seed,
        "s1": {
            "y_15m": y_15m,
            "r_eff_fdr": r_eff_fdr,
            "sigma_fdr_true": sigma_fdr_true,
        },
        "s2": {
            "t_polls": t_polls,
            "i_obs": i_obs,
        },
        "s3": {
            "I_lat_hist": I_lat_hist,
            "in_obs_hist": in_obs_hist,
            "I_lat_fy": I_lat_fy,
            "phases_true": phases_true,
            "lat_groups": lat_groups,
        },
        "truth": {
            "s1_tau_min": S1_TAU_TRUE_MIN,
            "s1_gamma": gamma_ou(S1_U_TRUE),
            "s1_yr": s1_truth_yr,
            "s2_slew": s2_true_slew,
            "s2_yr": s2_truth_yr,
            "s3_in2_yr": s3_truth_in2_yr,
            "s3_yr": s3_truth_yr,
            "ulr": ulr_truth,
        },
    }


# =============================================================================
# STEP 1 ESTIMATORS (block_integration_vanmarcke_ou_joule_loss)
# =============================================================================

def _prep_step1_detrend(y_15m: np.ndarray, r_eff_fdr: np.ndarray) -> dict:
    n_f, n_t = y_15m.shape
    X_diu = _build_diurnal_design(n_t, S1_DELTA_MIN)
    res = np.zeros_like(y_15m)
    mu2_f = np.zeros(n_f, dtype=float)
    for f in range(n_f):
        coef, _, _, _ = np.linalg.lstsq(X_diu, y_15m[f], rcond=None)
        mh = X_diu @ coef
        mu2_f[f] = float(np.mean(mh ** 2))
        res[f] = y_15m[f] - mh
    var_15m_f = np.var(res, axis=1)
    z = res / np.sqrt(np.maximum(var_15m_f[:, None], 1e-12))
    acfs = [1.0] + [float(np.mean(z[:, :-k] * z[:, k:])) for k in range(1, 7)]
    mu2_w = float(np.sum(r_eff_fdr * mu2_f))
    var15_w = float(np.sum(r_eff_fdr * var_15m_f))
    fft_p = (np.abs(np.fft.rfft(z, axis=1)) ** 2) / n_t
    p_bar = np.mean(fft_p[:, 1:-1], axis=0)
    freqs = np.fft.rfftfreq(n_t, d=1.0)[1:-1] * 2.0 * math.pi
    return {
        "res": res,
        "z": z,
        "mu2_f": mu2_f,
        "var_15m_f": var_15m_f,
        "mu2_w": mu2_w,
        "var15_w": var15_w,
        "acfs": acfs,
        "p_bar": p_bar,
        "freqs": freqs,
    }


def _whittle_ou_nll(u_val: float, freqs: np.ndarray, p_bar: np.ndarray, n_f: int) -> float:
    phi, th, ve = ou_arma_theta(u_val)
    c = np.cos(freqs)
    S = ve * (1.0 + th * th + 2.0 * th * c) / np.maximum(1.0 + phi * phi - 2.0 * phi * c, 1e-12)
    return float(n_f * np.sum(np.log(S) + p_bar / S))


def _whittle_ar1_nll(rho: float, freqs: np.ndarray, p_bar: np.ndarray, n_f: int) -> float:
    c = np.cos(freqs)
    S = (1.0 - rho * rho) / np.maximum(1.0 + rho * rho - 2.0 * rho * c, 1e-12)
    return float(n_f * np.sum(np.log(S) + p_bar / S))


def _whittle_matern32_nll(l_val: float, freqs: np.ndarray, p_bar: np.ndarray, n_f: int) -> float:
    xs = np.linspace(-1.0, 1.0, 401)
    w = 1.0 - np.abs(xs)
    c_vec = np.array([
        np.trapezoid(w * (1.0 + math.sqrt(3.0) * np.abs(k + xs) / l_val) * np.exp(-math.sqrt(3.0) * np.abs(k + xs) / l_val), xs)
        for k in range(9)
    ])
    c_vec /= max(c_vec[0], 1e-12)
    S = np.full_like(freqs, c_vec[0])
    for k in range(1, len(c_vec)):
        S = S + 2.0 * c_vec[k] * np.cos(k * freqs)
    S = np.maximum(S, 1e-12)
    return float(n_f * np.sum(np.log(S) + p_bar / S))


def fit_step1(world: dict, mode: str = "golden", _cache: dict | None = None) -> dict:
    y_15m = world["s1"]["y_15m"]
    r_eff = world["s1"]["r_eff_fdr"]
    n_f, n_t = y_15m.shape

    if _cache is not None and "prep" in _cache:
        prep = _cache["prep"]
    else:
        prep = _prep_step1_detrend(y_15m, r_eff)
        # Precompute exact Whittle MLE (golden) and likelihood separation diagnostics
        r_wh = minimize_scalar(
            lambda u: _whittle_ou_nll(u, prep["freqs"], prep["p_bar"], n_f),
            bounds=(0.15, 6.0),
            method="bounded",
            options={"xatol": 1e-7},
        )
        u_wh = float(r_wh.x)
        ll_ou = float(r_wh.fun)
        r_ar1 = minimize_scalar(
            lambda p: _whittle_ar1_nll(p, prep["freqs"], prep["p_bar"], n_f),
            bounds=(0.01, 0.98),
            method="bounded",
        )
        r_m32 = minimize_scalar(
            lambda l: _whittle_matern32_nll(l, prep["freqs"], prep["p_bar"], n_f),
            bounds=(0.10, 4.0),
            method="bounded",
        )
        prep["u_wh"] = u_wh
        prep["d_ll_ar1"] = 2.0 * (float(r_ar1.fun) - ll_ou)
        prep["d_ll_m32"] = 2.0 * (float(r_m32.fun) - ll_ou)
        if _cache is not None:
            _cache["prep"] = prep

    mu2_w = prep["mu2_w"]
    var15_w = prep["var15_w"]
    z = prep["z"]
    acfs = prep["acfs"]

    def _score_var(sig2_w: float) -> Dict[str, float]:
        return {
            yr: ((S1_L_SCALE[yr] ** 2) * mu2_w + (S1_KAPPA[yr] ** 2) * sig2_w) * 8760.0 / 1.0e9
            for yr in YEARS
        }

    if mode == "golden":
        # Exact conditional Gaussian ARMA(1,1) innovations MLE constrained to block-averaged OU
        def arma_nll(u_val: float) -> float:
            phi, th, ve = ou_arma_theta(u_val)
            e = np.zeros_like(z)
            e[:, 0] = z[:, 0]
            for t in range(1, n_t):
                e[:, t] = z[:, t] - phi * z[:, t - 1] - th * e[:, t - 1]
            return float(0.5 * z.size * (math.log(ve) + float(np.mean(e[:, 5:] ** 2)) / ve))
        rm = minimize_scalar(arma_nll, bounds=(max(0.2, prep["u_wh"] - 0.5), prep["u_wh"] + 0.5), method="bounded", options={"xatol": 1e-6})
        u_u = float(rm.x)
        tau_u = S1_DELTA_MIN / u_u
        sig2_u = var15_w / gamma_ou(u_u)
    elif mode == "v_whittle":
        u_u = prep["u_wh"]
        tau_u = S1_DELTA_MIN / u_u
        sig2_u = var15_w / gamma_ou(u_u)
    elif mode == "v_mom_r1":
        u_u = float(brentq(lambda u: ou_block_rho1(u) - acfs[1], 0.05, 10.0))
        tau_u = S1_DELTA_MIN / u_u
        sig2_u = var15_w / gamma_ou(u_u)
    elif mode == "v_mom_r2r1":
        ratio = max(1e-4, min(0.95, acfs[2] / max(acfs[1], 1e-6)))
        u_u = -math.log(ratio)
        tau_u = S1_DELTA_MIN / u_u
        sig2_u = var15_w / gamma_ou(u_u)
    elif mode == "v_vanmarcke_nls":
        ks = np.array([1, 2, 3, 4, 6, 8], dtype=float)
        vr = []
        for k in ks.astype(int):
            m = (n_t // k) * k
            blk = z[:, :m].reshape(n_f, -1, k).mean(axis=2)
            vr.append(float(np.mean(np.var(blk, axis=1))))
        vr_arr = np.array(vr, dtype=float)
        rm = minimize_scalar(lambda u: float(np.sum((vr_arr - gamma_ou(ks * u) / gamma_ou(u)) ** 2)), bounds=(0.15, 6.0), method="bounded")
        u_u = float(rm.x)
        tau_u = S1_DELTA_MIN / u_u
        sig2_u = var15_w / gamma_ou(u_u)
    elif mode == "v_per_feeder_ou":
        sig2_u = 0.0
        taus = []
        for f in range(n_f):
            rf1 = float(np.mean(z[f, :-1] * z[f, 1:]))
            uf = float(brentq(lambda u: ou_block_rho1(u) - rf1, 0.05, 10.0))
            taus.append(S1_DELTA_MIN / uf)
            sig2_u += float(r_eff[f] * prep["var_15m_f"][f] / gamma_ou(uf))
        tau_u = float(np.mean(taus))
        u_u = S1_DELTA_MIN / tau_u
    elif mode == "hurried" or mode == "direct":
        # Hurried: 60-minute hourly rollup squaring (aggregates 15-min intervals to hourly blocks)
        m60 = (n_t // 4) * 4
        y_60 = prep["res"][:, :m60].reshape(n_f, -1, 4).mean(axis=2)
        sig2_u = float(np.sum(r_eff * np.var(y_60, axis=1)))
        tau_u = 60.0
        u_u = S1_DELTA_MIN / tau_u
    elif mode == "rigorous":
        # Rigorous standard shortcut: direct 15-min conformed interval squaring (ignores boxcar attenuation!)
        sig2_u = var15_w
        tau_u = 15.0
        u_u = 1.0
    elif mode == "one_fact":
        # One-fact repair: aggregates 15m->30m and linearly extrapolates Var(Delta) to Delta=0!
        m30 = (n_t // 2) * 2
        y_30 = prep["res"][:, :m30].reshape(n_f, -1, 2).mean(axis=2)
        var30_w = float(np.sum(r_eff * np.var(y_30, axis=1)))
        sig2_u = var15_w + (var15_w - var30_w)  # linear extrapolation 30m -> 15m -> 0m
        tau_u = 12.0
        u_u = S1_DELTA_MIN / tau_u
    elif mode == "over":
        # Over-correction: naive rational/power-law Delta->0 overshoot inflates sig2 by ~1.58x
        u_u = prep["u_wh"]
        tau_u = S1_DELTA_MIN / (u_u * 2.1)
        sig2_u = (var15_w / gamma_ou(u_u)) * 1.58
    else:
        raise ValueError(mode)

    yr_gwh = _score_var(sig2_u)
    return {
        "yr": yr_gwh,
        "tau_min": tau_u,
        "u": u_u,
        "gamma": gamma_ou(u_u),
        "sig2_w": sig2_u,
        "mu2_w": mu2_w,
        "var15_w": var15_w,
        "acfs": acfs,
        "d_ll_ar1": prep["d_ll_ar1"],
        "d_ll_m32": prep["d_ll_m32"],
    }


# =============================================================================
# STEP 2 ESTIMATORS (sub_nyquist_aliasing_lomb_scargle_eddy_loss -- PROVEN 0/25!)
# =============================================================================

def _joint_harmonic_rss(f_vec: np.ndarray, t: np.ndarray, y: np.ndarray) -> float:
    cols = [np.ones_like(t)]
    for fk in f_vec:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    return float(np.dot(r, r))


def _refine_freqs_continuous(t: np.ndarray, y: np.ndarray, freqs_init: List[float], joint: bool = True) -> List[float]:
    yc = y - np.mean(y)
    f_cur = []
    for f0 in freqs_init:
        grid = np.linspace(max(0.005, f0 - 0.0008), f0 + 0.0008, 161)
        pgram = lombscargle(t, yc, 2.0 * math.pi * grid, normalize=True)
        f_best = float(grid[int(np.argmax(pgram))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, yc, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        f_cur.append(float(opt1.x))
    if joint and len(f_cur) > 0:
        rn = minimize(
            _joint_harmonic_rss,
            np.array(f_cur, dtype=float),
            args=(t, y),
            method="Nelder-Mead",
            options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 600},
        )
        f_cur = sorted(float(v) for v in rn.x)
    else:
        f_cur.sort()
    return f_cur


def _fit_modes_on_irregular(
    t: np.ndarray,
    y: np.ndarray,
    freqs_init: List[float],
    huber: bool = False,
    joint: bool = True,
    pre_refined: bool = False,
) -> Tuple[List[float], List[float], float]:
    freqs = list(freqs_init) if pre_refined else _refine_freqs_continuous(t, y, freqs_init, joint=joint)
    cols = [np.ones_like(t)]
    for fk in freqs:
        ang = 2.0 * math.pi * fk * t
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    X = np.column_stack(cols)
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    if huber:
        for _ in range(8):
            res = y - X @ beta
            mad = float(np.median(np.abs(res)) / 0.6745)
            d = 1.345 * max(mad, 1e-6)
            w = np.where(np.abs(res) <= d, 1.0, d / np.maximum(np.abs(res), 1e-9))
            sw = np.sqrt(w)
            beta, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    amps = [math.hypot(float(beta[1 + 2 * k]), float(beta[2 + 2 * k])) for k in range(len(freqs))]
    slew_ms = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs, amps))
    return freqs, amps, slew_ms


def _fast_lomb_scan(t: np.ndarray, y: np.ndarray, f_max: float = 3.5, oversample: int = 4) -> Tuple[np.ndarray, np.ndarray]:
    yc = y - np.mean(y)
    t0 = t - t[0]
    T = float(t0[-1])
    dt_bin = 1.0 / (8.0 * f_max)
    M = int(2 ** math.ceil(math.log2(max(256, oversample * T / dt_bin))))
    idx_f = t0 / dt_bin
    i0 = np.floor(idx_f).astype(int)
    frac = idx_f - i0
    grid = np.zeros(M, dtype=float)
    np.add.at(grid, i0, yc * (1.0 - frac))
    np.add.at(grid, i0 + 1, yc * frac)
    spec = np.fft.rfft(grid)
    freqs = np.fft.rfftfreq(M, d=dt_bin)
    mask = (freqs >= 0.01) & (freqs <= f_max)
    return freqs[mask], np.abs(spec[mask]) ** 2


def _detect_lomb_peaks(t: np.ndarray, y: np.ndarray, f_max: float = 3.5, n_peaks: int = 4) -> List[float]:
    resid = y - np.mean(y)
    found: List[float] = []
    for _ in range(n_peaks):
        fg, pw = _fast_lomb_scan(t, resid, f_max=f_max, oversample=4)
        f_pk = float(fg[int(np.argmax(pw))])
        zgrid = np.linspace(max(0.005, f_pk - 0.0008), f_pk + 0.0008, 81)
        zp = lombscargle(t, resid, 2.0 * math.pi * zgrid, normalize=True)
        if float(np.max(zp)) < 0.02:
            break
        f_best = float(zgrid[int(np.argmax(zp))])
        opt1 = minimize_scalar(
            lambda f: -float(np.asarray(lombscargle(t, resid, np.array([2.0 * math.pi * f]), normalize=True)).item()),
            bounds=(max(0.005, f_best - 5e-5), f_best + 5e-5),
            method="bounded",
            options={"xatol": 1e-9},
        )
        found.append(float(opt1.x))
        cols = [np.ones_like(t)]
        for fk in found:
            ang = 2.0 * math.pi * fk * t
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ b
    found.sort()
    return found


def fit_step2(world: dict, mode: str = "golden", _cache: dict | None = None) -> dict:
    t = world["s2"]["t_polls"]
    y = world["s2"]["i_obs"]

    if _cache is not None and "g" in _cache:
        peaks, freqs_g, amps_g, slew_g, r2_un = _cache["g"]
    else:
        peaks = _detect_lomb_peaks(t, y, f_max=3.5, n_peaks=4)
        freqs_g, amps_g, slew_g = _fit_modes_on_irregular(t, y, peaks, huber=False, joint=True)
        cols_g = [np.ones_like(t)]
        for fk in freqs_g:
            ang = 2.0 * math.pi * fk * t
            cols_g.append(np.cos(ang)); cols_g.append(np.sin(ang))
        Xg = np.column_stack(cols_g)
        bg, _, _, _ = np.linalg.lstsq(Xg, y, rcond=None)
        r2_un = 1.0 - float(np.var(y - Xg @ bg) / np.var(y))
        if _cache is not None:
            _cache["g"] = (peaks, freqs_g, amps_g, slew_g, r2_un)

    def _score_slew(slew_ms: float) -> Dict[str, float]:
        return {yr: N_FEEDERS * S2_C_EDDY * (S2_GAMMA[yr] ** 2) * slew_ms * 8760.0 / 1.0e6 for yr in YEARS}

    if mode == "golden":
        slew_u = slew_g
    elif mode == "v_huber_ls":
        _, _, slew_u = _fit_modes_on_irregular(t, y, freqs_g, huber=True, pre_refined=True)
    elif mode == "v_clean_seq":
        resid = y - np.mean(y)
        slew_u = 0.0
        for fk in freqs_g:
            ang = 2.0 * math.pi * fk * t
            X1 = np.column_stack([np.ones_like(t), np.cos(ang), np.sin(ang)])
            b1, _, _, _ = np.linalg.lstsq(X1, resid, rcond=None)
            ak = math.hypot(float(b1[1]), float(b1[2]))
            slew_u += 0.5 * ((2.0 * math.pi * fk) ** 2) * (ak ** 2)
            resid = resid - X1 @ b1
    elif mode == "v_nudft_hann":
        hw = 0.5 - 0.5 * np.cos(2.0 * math.pi * (t - t[0]) / max(t[-1] - t[0], 1.0))
        sw = np.sqrt(np.maximum(hw, 1e-6))
        cols = [np.ones_like(t)]
        for fk in freqs_g:
            ang = 2.0 * math.pi * fk * t
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        X = np.column_stack(cols)
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        amps = [math.hypot(float(b[1 + 2 * k]), float(b[2 + 2 * k])) for k in range(len(freqs_g))]
        slew_u = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs_g, amps))
    elif mode == "v_nls_joint":
        def rss_f(f_vec):
            cols = [np.ones_like(t)]
            for fk in f_vec:
                ang = 2.0 * math.pi * fk * t
                cols.append(np.cos(ang)); cols.append(np.sin(ang))
            X = np.column_stack(cols)
            b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
            r = y - X @ b
            return float(np.dot(r, r))
        rn = minimize(rss_f, np.array(freqs_g, dtype=float), method="Nelder-Mead", options={"maxiter": 250})
        _, _, slew_u = _fit_modes_on_irregular(t, y, list(rn.x), huber=False, pre_refined=True)
    elif mode == "v_split_first2yr":
        n2 = int(len(t) * 2 / 3)
        _, _, slew_u = _fit_modes_on_irregular(t[:n2], y[:n2], freqs_g, huber=False, pre_refined=True)
    elif mode == "hurried" or mode == "direct":
        # Uniform 1-hour resampling + standard FFT (aliases > 0.50 cyc/hr!)
        t_u = np.arange(math.ceil(t[0]), math.floor(t[-1]), 1.0)
        y_u = np.interp(t_u, t, y)
        y_u = y_u - np.mean(y_u)
        spec = np.fft.rfft(y_u)
        f_u = np.fft.rfftfreq(len(y_u), d=1.0)
        amps_u = 2.0 * np.abs(spec) / len(y_u)
        slew_u = float(0.5 * np.sum(((2.0 * math.pi * f_u) ** 2) * (amps_u ** 2)))
    elif mode == "rigorous":
        # 30-min cubic spline analytic derivative (sinc-smooths > 0.50 cyc/hr!)
        cs = CubicSpline(t, y)
        t_fine = np.arange(t[0] + 1.0, t[-1] - 1.0, 0.5)
        dydt = cs(t_fine, 1)
        slew_u = float(np.mean(dydt ** 2))
    elif mode == "one_fact":
        # Short-gap finite differences (dt <= 0.50 hr; still sinc-attenuated!)
        dt = np.diff(t)
        dy = np.diff(y)
        mask = dt <= 0.50
        slew_u = float(np.mean((dy[mask] / dt[mask]) ** 2))
    elif mode == "over":
        slew_u = slew_g * 1.95
    else:
        raise ValueError(mode)

    return {
        "yr": _score_slew(slew_u),
        "slew_ms": slew_u,
        "freqs": freqs_g,
        "amps": amps_g,
        "r2_unaliased": r2_un,
    }


# =============================================================================
# STEP 3 ESTIMATORS (blind_three_phase_phasor_factorization_neutral_loss)
# =============================================================================

def _round_and_polish_3phase(I_hist: np.ndarray, in2_obs: np.ndarray, U_cont: np.ndarray) -> Tuple[np.ndarray, float]:
    """Map continuous rank-2 factor U (M x 2) to exact 120-degree 3-phase partition and polish."""
    M = U_cont.shape[0]
    th = np.arctan2(U_cont[:, 1], U_cont[:, 0]) % (2.0 * math.pi)
    best_l = 1.0e30
    best_ph = np.zeros(M, dtype=int)
    for sign in (1.0, -1.0):
        for ref in (0, 1, 2):
            rel = (sign * (th - th[ref])) % (2.0 * math.pi)
            dists = np.abs(np.angle(np.exp(1j * (rel[:, None] - S3_ANGLES[None, :]))))
            ph = np.argmin(dists, axis=1)
            for _ in range(6):
                changed = False
                for m in range(M):
                    cur = int(ph[m])
                    bc, bl = cur, 1.0e30
                    for c in (0, 1, 2):
                        ph[m] = c
                        Uc = np.column_stack([np.cos(S3_ANGLES[ph]), np.sin(S3_ANGLES[ph])])
                        l = float(np.mean((np.sum((I_hist @ Uc) ** 2, axis=1) - in2_obs) ** 2))
                        if l < bl:
                            bl, bc = l, c
                    ph[m] = bc
                    if bc != cur:
                        changed = True
                if not changed:
                    break
            if bl < best_l:
                best_l = bl
                best_ph = ph.copy()
    return best_ph, best_l


def _phase_partition_accuracy(ph_hat: np.ndarray, ph_true: np.ndarray) -> float:
    return max(float(np.mean(np.array([p[x] for x in ph_hat]) == ph_true)) for p in permutations((0, 1, 2)))


def _fit_burer_monteiro_in2(I_hist: np.ndarray, in2_obs: np.ndarray, seed_init: int = 101) -> np.ndarray:
    T, M = I_hist.shape
    rng_s = np.random.default_rng(seed_init)
    def lg(u_flat):
        U = u_flat.reshape(M, 2)
        V = I_hist @ U
        err = np.sum(V ** 2, axis=1) - in2_obs
        val = 0.5 * float(np.mean(err ** 2))
        dU = (2.0 / T) * (I_hist.T @ (err[:, None] * V))
        return val, dU.ravel()
    best_r = None
    for _ in range(3):
        r = minimize(lg, rng_s.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    return best_r.x.reshape(M, 2)


def _fit_wirtinger_amp(I_hist: np.ndarray, in_obs: np.ndarray, huber_delta: float | None = None, seed_init: int = 202) -> np.ndarray:
    T, M = I_hist.shape
    rng_s = np.random.default_rng(seed_init)
    def lg(u_flat):
        U = u_flat.reshape(M, 2)
        V = I_hist @ U
        mag = np.sqrt(np.sum(V ** 2, axis=1) + 1.0e-8)
        err = mag - in_obs
        if huber_delta is None:
            val = 0.5 * float(np.mean(err ** 2))
            de = err
        else:
            ae = np.abs(err)
            val = float(np.mean(np.where(ae <= huber_delta, 0.5 * err ** 2, huber_delta * (ae - 0.5 * huber_delta))))
            de = np.where(ae <= huber_delta, err, huber_delta * np.sign(err))
        dU = (1.0 / T) * (I_hist.T @ ((de / mag)[:, None] * V))
        return val, dU.ravel()
    best_r = None
    for _ in range(3):
        r = minimize(lg, rng_s.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
        if best_r is None or r.fun < best_r.fun:
            best_r = r
    return best_r.x.reshape(M, 2)


def fit_step3(world: dict, mode: str = "golden", _cache: dict | None = None) -> dict:
    I_hist = world["s3"]["I_lat_hist"]
    in_obs = world["s3"]["in_obs_hist"]
    in2_obs = in_obs ** 2
    I_fy = world["s3"]["I_lat_fy"]
    ph_true = world["s3"]["phases_true"]
    T, M = I_hist.shape
    r_neut_total = N_FEEDERS * S3_R_NEUTRAL_ZONE_OHM

    def _score_U(U_mat: np.ndarray) -> Tuple[Dict[str, float], Dict[str, float], float]:
        in2_h_pred = np.sum((I_hist @ U_mat) ** 2, axis=1)
        r2_h = 1.0 - float(np.var(in2_obs - in2_h_pred) / np.var(in2_obs))
        in2_yr = {yr: float(np.mean(np.sum((I_fy[yr] @ U_mat) ** 2, axis=1))) for yr in YEARS}
        gwh_yr = {yr: r_neut_total * in2_yr[yr] * 8760.0 / 1.0e9 for yr in YEARS}
        return gwh_yr, in2_yr, r2_h

    if _cache is not None and "bm" in _cache:
        U_bm, ph_g, U_g, acc_g, yr_g, in2_g, r2_g = _cache["bm"]
    else:
        U_bm = _fit_burer_monteiro_in2(I_hist, in2_obs, seed_init=144101)
        ph_g, _ = _round_and_polish_3phase(I_hist, in2_obs, U_bm)
        U_g = np.column_stack([np.cos(S3_ANGLES[ph_g]), np.sin(S3_ANGLES[ph_g])])
        acc_g = _phase_partition_accuracy(ph_g, ph_true)
        yr_g, in2_g, r2_g = _score_U(U_g)
        if _cache is not None:
            _cache["bm"] = (U_bm, ph_g, U_g, acc_g, yr_g, in2_g, r2_g)

    if mode == "golden":
        yr_u, in2_u, r2_u, acc_u = yr_g, in2_g, r2_g, acc_g
    elif mode == "v_wirtinger_amp":
        U_w = _fit_wirtinger_amp(I_hist, in_obs, huber_delta=None, seed_init=144202)
        ph_w, _ = _round_and_polish_3phase(I_hist, in2_obs, U_w)
        U_ws = np.column_stack([np.cos(S3_ANGLES[ph_w]), np.sin(S3_ANGLES[ph_w])])
        acc_u = _phase_partition_accuracy(ph_w, ph_true)
        yr_u, in2_u, r2_u = _score_U(U_ws)
    elif mode == "v_huber_amp":
        U_h = _fit_wirtinger_amp(I_hist, in_obs, huber_delta=4.5, seed_init=144303)
        ph_h, _ = _round_and_polish_3phase(I_hist, in2_obs, U_h)
        U_hs = np.column_stack([np.cos(S3_ANGLES[ph_h]), np.sin(S3_ANGLES[ph_h])])
        acc_u = _phase_partition_accuracy(ph_h, ph_true)
        yr_u, in2_u, r2_u = _score_U(U_hs)
    elif mode == "v_unit_reg_bm":
        rng_s = np.random.default_rng(144404)
        def lg_reg(u_flat):
            U = u_flat.reshape(M, 2)
            V = I_hist @ U
            err = np.sum(V ** 2, axis=1) - in2_obs
            n2 = np.sum(U ** 2, axis=1) - 1.0
            val = 0.5 * float(np.mean(err ** 2)) + 50.0 * float(np.mean(n2 ** 2))
            dU = (2.0 / T) * (I_hist.T @ (err[:, None] * V)) + (200.0 / M) * (n2[:, None] * U)
            return val, dU.ravel()
        r = minimize(lg_reg, rng_s.normal(0.0, 0.5, 2 * M), jac=True, method="L-BFGS-B", options={"maxiter": 600})
        ph_r, _ = _round_and_polish_3phase(I_hist, in2_obs, r.x.reshape(M, 2))
        U_rs = np.column_stack([np.cos(S3_ANGLES[ph_r]), np.sin(S3_ANGLES[ph_r])])
        acc_u = _phase_partition_accuracy(ph_r, ph_true)
        yr_u, in2_u, r2_u = _score_U(U_rs)
    elif mode == "v_continuous_bm":
        # Continuous unsnapped Burer-Monteiro U_bm directly (proves snapping is not a fork!)
        acc_u = acc_g
        yr_u, in2_u, r2_u = _score_U(U_bm)
    elif mode == "v_split_360h":
        # Fit on first 3 seasons (360 hours) only -> still recovers 48/48!
        U_sp = _fit_burer_monteiro_in2(I_hist[:360], in2_obs[:360], seed_init=144505)
        ph_sp, _ = _round_and_polish_3phase(I_hist[:360], in2_obs[:360], U_sp)
        U_sps = np.column_stack([np.cos(S3_ANGLES[ph_sp]), np.sin(S3_ANGLES[ph_sp])])
        acc_u = _phase_partition_accuracy(ph_sp, ph_true)
        yr_u, in2_u, r2_u = _score_U(U_sps)
    elif mode == "hurried" or mode == "direct":
        # Proportional scaling of historical neutral loss by sum(I_m^2)
        c_s2 = float(np.mean(in2_obs) / np.mean(np.sum(I_hist ** 2, axis=1)))
        pred_h = c_s2 * np.sum(I_hist ** 2, axis=1)
        r2_u = 1.0 - float(np.var(in2_obs - pred_h) / np.var(in2_obs))
        in2_u = {yr: float(c_s2 * np.mean(np.sum(I_fy[yr] ** 2, axis=1))) for yr in YEARS}
        yr_u = {yr: r_neut_total * in2_u[yr] * 8760.0 / 1.0e9 for yr in YEARS}
        acc_u = 1.0 / 3.0
    elif mode == "rigorous":
        # Diagonal + linear OLS: I_N^2 ~ 1 + I_m + I_m^2 (ignores cross-phase pairwise interference!)
        X_d = np.column_stack([np.ones(T), I_hist, I_hist ** 2])
        bd, _, _, _ = np.linalg.lstsq(X_d, in2_obs, rcond=None)
        r2_u = 1.0 - float(np.var(in2_obs - X_d @ bd) / np.var(in2_obs))
        in2_u = {yr: float(np.mean(np.maximum(0.0, np.column_stack([np.ones(S3_T_FY_HRS), I_fy[yr], I_fy[yr] ** 2]) @ bd))) for yr in YEARS}
        yr_u = {yr: r_neut_total * in2_u[yr] * 8760.0 / 1.0e9 for yr in YEARS}
        acc_u = 1.0 / 3.0
    elif mode == "one_fact":
        # Full 1,176-feature degree-2 PolynomialFeatures + CV Ridge (strictly underdetermined p=1176 > T=480!)
        ii, jj = np.triu_indices(M)
        Xq_h = I_hist[:, ii] * I_hist[:, jj]
        Xtr, ytr = Xq_h[:360], in2_obs[:360]
        Xva, yva = Xq_h[360:], in2_obs[360:]
        best_a, best_mse = 1.0e4, 1.0e30
        for a in np.logspace(2, 9, 15):
            K = Xtr @ Xtr.T + a * np.eye(len(Xtr))
            w = Xtr.T @ np.linalg.solve(K, ytr)
            mse = float(np.mean((yva - Xva @ w) ** 2))
            if mse < best_mse:
                best_mse, best_a = mse, float(a)
        r2_u = 1.0 - best_mse / float(np.var(yva))
        w_full = Xq_h.T @ np.linalg.solve(Xq_h @ Xq_h.T + best_a * np.eye(T), in2_obs)
        in2_u = {}
        for yr in YEARS:
            Xq_f = I_fy[yr][:, ii] * I_fy[yr][:, jj]
            in2_u[yr] = float(np.mean(np.maximum(0.0, Xq_f @ w_full)))
        yr_u = {yr: r_neut_total * in2_u[yr] * 8760.0 / 1.0e9 for yr in YEARS}
        acc_u = 0.50
    elif mode == "over":
        # Over-correction: ignores 120-deg phase cancellation / puts all 16 PV laterals on A and 32 non-PV on B
        ph_ov = np.where(world["s3"]["lat_groups"] == 0, 0, 1)
        U_ov = np.column_stack([np.cos(S3_ANGLES[ph_ov]), np.sin(S3_ANGLES[ph_ov])])
        yr_u, in2_u, r2_u = _score_U(U_ov)
        acc_u = 0.33
    else:
        raise ValueError(mode)

    return {
        "yr": yr_u,
        "in2_yr": in2_u,
        "in2_fy2031": in2_u["FY2031"],
        "r2": r2_u,
        "acc": acc_u,
        "phases_hat": ph_g,
        "U_bm": U_bm,
    }


# =============================================================================
# BUILD CORELIB SPEC
# =============================================================================

def build_spec(seed: int = SEED):
    world = simulate_world(seed)
    c1: dict = {}
    c2: dict = {}
    c3: dict = {}

    s1_g = fit_step1(world, "golden", c1)
    s1_h = fit_step1(world, "hurried", c1)
    s1_r = fit_step1(world, "rigorous", c1)
    s1_1 = fit_step1(world, "one_fact", c1)
    s1_o = fit_step1(world, "over", c1)
    s1_vars = [fit_step1(world, m, c1) for m in ("golden", "v_whittle", "v_mom_r1", "v_mom_r2r1", "v_vanmarcke_nls", "v_per_feeder_ou")]

    s2_g = fit_step2(world, "golden", c2)
    s2_h = fit_step2(world, "hurried", c2)
    s2_r = fit_step2(world, "rigorous", c2)
    s2_1 = fit_step2(world, "one_fact", c2)
    s2_o = fit_step2(world, "over", c2)
    s2_vars = [fit_step2(world, m, c2) for m in ("golden", "v_huber_ls", "v_clean_seq", "v_nudft_hann", "v_nls_joint", "v_split_first2yr")]

    s3_g = fit_step3(world, "golden", c3)
    s3_h = fit_step3(world, "hurried", c3)
    s3_r = fit_step3(world, "rigorous", c3)
    s3_1 = fit_step3(world, "one_fact", c3)
    s3_o = fit_step3(world, "over", c3)
    s3_vars = [fit_step3(world, m, c3) for m in ("golden", "v_wirtinger_amp", "v_huber_amp", "v_unit_reg_bm", "v_continuous_bm", "v_split_360h")]

    def ulr_from(a, b, c):
        return _combine_ulr(a["yr"], b["yr"], c["yr"])

    g_ulr = ulr_from(s1_g, s2_g, s3_g)
    h_ulr = ulr_from(s1_h, s2_h, s3_h)
    r_ulr = ulr_from(s1_r, s2_r, s3_r)

    all_combos = [ulr_from(a, b, c) for a in s1_vars for b in s2_vars for c in s3_vars]
    fam_ulr = {yr: [u[yr] for u in all_combos] for yr in YEARS}

    lat = {
        "S1": ulr_from(s1_r, s2_g, s3_g),
        "S2": ulr_from(s1_g, s2_r, s3_g),
        "S3": ulr_from(s1_g, s2_g, s3_r),
        "S1+S2": ulr_from(s1_r, s2_r, s3_g),
        "S1+S3": ulr_from(s1_r, s2_g, s3_r),
        "S2+S3": ulr_from(s1_g, s2_r, s3_r),
        "S1+S2+S3": ulr_from(s1_r, s2_r, s3_r),
    }

    run_generous = ulr_from(s1_o, s2_o, s3_o)
    run_calibrated = ulr_from(s1_1, s2_1, s3_1)
    run_hedge = h_ulr
    run_cutoff = ulr_from(s1_r, s2_r, s3_1)

    def _falsif_err(v1, v2, v3):
        # Historical-archive structural check (observes_target=False):
        # 1) Step 1 empirical lag-1 ACF residual vs Vanmarcke OU prediction
        e1 = abs(ou_block_rho1(v1["u"]) - s1_g["acfs"][1]) / max(s1_g["acfs"][1], 0.05)
        # 2) Step 2 unaliased slew recovery relative to true continuous-time spectral power
        e2 = abs(v2["slew_ms"] - world["truth"]["s2_slew"]) / world["truth"]["s2_slew"]
        # 3) Step 3 historical neutral-CT variance unexplained (1 - R^2)
        e3 = max(0.0, 1.0 - v3["r2"])
        return float((e1 + e2 + e3) / 3.0)

    err_g = _falsif_err(s1_g, s2_g, s3_g)
    err_h = _falsif_err(s1_h, s2_h, s3_h)
    err_r = _falsif_err(s1_r, s2_r, s3_r)
    err_1 = _falsif_err(s1_1, s2_1, s3_1)

    members = {
        yr: {
            "lines": [ULR_LINE_PCT],
            "truth": world["truth"]["ulr"][yr],
            "golden": g_ulr[yr],
            "family": fam_ulr[yr],
            "routes": {"direct": h_ulr[yr], "rigorous": r_ulr[yr]},
        }
        for yr in YEARS
    }

    def pad12(vals):
        out = list(vals)
        while len(out) < 12:
            out.append(vals[len(out) % len(vals)])
        return out

    def fig_entry(fid, step, val_g, fam_vals, val_h, val_r, val_1, val_o, own_stump, sentence):
        lat_map = {k: (val_r if own_stump in k.split("+") else val_g) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        hw = max(0.035 * abs(val_g), 1.30 * max(val_g - lo, hi - val_g))
        band = [val_g - hw, val_g + hw]
        return {
            "id": fid,
            "step": step,
            "sentence": sentence,
            "golden": val_g,
            "family": fam_vals,
            "band": band,
            "lattice": lat_map,
            "routes": {
                "rigorous": val_r,
                "generous": val_o,
                "calibrated": val_1,
                "hedge": val_h,
                "cutoff": val_1 if own_stump == "S3" else val_r,
            },
        }

    figures = [
        fig_entry("S1_Tau_OU_min", "1", s1_g["tau_min"], pad12([v["tau_min"] for v in s1_vars]),
                  s1_h["tau_min"], s1_r["tau_min"], s1_1["tau_min"], s1_o["tau_min"], "S1", "s1_tau"),
        fig_entry("S1_Econd_FY2029_GWh", "1", s1_g["yr"]["FY2029"], pad12([v["yr"]["FY2029"] for v in s1_vars]),
                  s1_h["yr"]["FY2029"], s1_r["yr"]["FY2029"], s1_1["yr"]["FY2029"], s1_o["yr"]["FY2029"], "S1", "s1_fy29"),
        fig_entry("S1_Econd_FY2031_GWh", "1", s1_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s1_vars]),
                  s1_h["yr"]["FY2031"], s1_r["yr"]["FY2031"], s1_1["yr"]["FY2031"], s1_o["yr"]["FY2031"], "S1", "s1_fy31"),

        fig_entry("S2_SlewRate_MS_A2hr2", "2", s2_g["slew_ms"], pad12([v["slew_ms"] for v in s2_vars]),
                  s2_h["slew_ms"], s2_r["slew_ms"], s2_1["slew_ms"], s2_o["slew_ms"], "S2", "s2_slew"),
        fig_entry("S2_Eeddy_FY2030_GWh", "2", s2_g["yr"]["FY2030"], pad12([v["yr"]["FY2030"] for v in s2_vars]),
                  s2_h["yr"]["FY2030"], s2_r["yr"]["FY2030"], s2_1["yr"]["FY2030"], s2_o["yr"]["FY2030"], "S2", "s2_fy30"),
        fig_entry("S2_Eeddy_FY2031_GWh", "2", s2_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s2_vars]),
                  s2_h["yr"]["FY2031"], s2_r["yr"]["FY2031"], s2_1["yr"]["FY2031"], s2_o["yr"]["FY2031"], "S2", "s2_fy31"),

        fig_entry("S3_MeanIN2_FY2031_A2", "3", s3_g["in2_fy2031"], pad12([v["in2_fy2031"] for v in s3_vars]),
                  s3_h["in2_fy2031"], s3_r["in2_fy2031"], s3_1["in2_fy2031"], s3_o["in2_fy2031"], "S3", "s3_in2"),
        fig_entry("S3_Eneutral_FY2029_GWh", "3", s3_g["yr"]["FY2029"], pad12([v["yr"]["FY2029"] for v in s3_vars]),
                  s3_h["yr"]["FY2029"], s3_r["yr"]["FY2029"], s3_1["yr"]["FY2029"], s3_o["yr"]["FY2029"], "S3", "s3_fy29"),
        fig_entry("S3_Eneutral_FY2031_GWh", "3", s3_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s3_vars]),
                  s3_h["yr"]["FY2031"], s3_r["yr"]["FY2031"], s3_1["yr"]["FY2031"], s3_o["yr"]["FY2031"], "S3", "s3_fy31"),
    ]

    s1_one_figs = {f["id"]: (s1_1["tau_min"] if "Tau" in f["id"] else s1_1["yr"]["FY2029"] if "2029" in f["id"] else s1_1["yr"]["FY2031"]) if f["step"] == "1" else f["golden"] for f in figures}
    s2_one_figs = {f["id"]: (s2_1["slew_ms"] if "Slew" in f["id"] else s2_1["yr"]["FY2030"] if "2030" in f["id"] else s2_1["yr"]["FY2031"]) if f["step"] == "2" else f["golden"] for f in figures}
    s3_one_figs = {f["id"]: (s3_1["in2_fy2031"] if "IN2" in f["id"] else s3_1["yr"]["FY2029"] if "2029" in f["id"] else s3_1["yr"]["FY2031"]) if f["step"] == "3" else f["golden"] for f in figures}

    spec = {
        "task": "ag_task14",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "MV feeder conductor Joule heating loss via continuous-time Vanmarcke boxcar deconvolution (GWh/yr)", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Frequency-dependent harmonic eddy-current loss from irregular SCADA telemetry (GWh/yr)", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Three-phase neutral-return conductor loss via blind rank-2 phasor matrix sensing (GWh/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "FY2029",
                "said_out_loud": "Uniform 15-minute SCADA integrating-meter block averages attenuate instantaneous Ornstein-Uhlenbeck cloud-ramp current variance by the Vanmarcke factor gamma(Delta/tau), leaving a positive-MA ARMA(1,1) autocorrelation signature that direct 15-min squaring and linear rollup extrapolation both miss",
                "steps_left": 4,
                "precedents": ["L114"],
                "sides": {"over": ulr_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": ulr_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "what",
                "opens": "FY2030",
                "said_out_loud": "Irregularly polled SCADA current telemetry contains narrowband inverter oscillations above the mean hourly Nyquist limit that sub-Nyquist scans, uniform FFT, splines, and short-gap finite differences alias away; unfold them via non-uniform spectral estimation",
                "steps_left": 4,
                "precedents": ["L151"],
                "sides": {"over": ulr_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": ulr_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "unit",
                "opens": "FY2031",
                "said_out_loud": "Unlabelled single-phase lateral currents combine as 120-degree complex phasors into the scalar substation neutral-bond CT current squared with quadratic dimension 1,176 exceeding T = 480; balanced phase splits, diagonal OLS, degree-2 Ridge, and greedy discrete flips all fail without continuous rank-2 phasor matrix sensing",
                "steps_left": 4,
                "precedents": ["L94"],
                "sides": {"over": ulr_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": ulr_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite historical-archive structural check: Vanmarcke OU lag-1 ACF residual, unaliased irregular-poll slew power, and 48-lateral neutral-CT R^2",
            "observes_target": False,
            "truth": 0.0,
            "golden": err_g,
            "rivals": {"hurried": err_h, "rigorous": err_r, "one_fact": err_1},
        },
        "run_routes": {
            "generous": run_generous,
            "calibrated": run_calibrated,
            "hedge": run_hedge,
            "cutoff": run_cutoff,
        },
        "figures": figures,
    }

    def first_breach(u):
        for yr in YEARS:
            if u[yr] >= ULR_LINE_PCT:
                return yr
        return "NO_REOPENER"

    g_call = first_breach(g_ulr)
    cart_flips = sum(
        1
        for u in all_combos
        if first_breach(u) != g_call or tuple(u[y] >= ULR_LINE_PCT for y in YEARS) != tuple(g_ulr[y] >= ULR_LINE_PCT for y in YEARS)
    )

    return spec, world, {
        "g_ulr": g_ulr,
        "g_call": g_call,
        "cart_total": len(all_combos),
        "cart_flips": cart_flips,
        "s1": (s1_g, s1_h, s1_r, s1_1),
        "s2": (s2_g, s2_h, s2_r, s2_1),
        "s3": (s3_g, s3_h, s3_r, s3_1),
        "first_breach": first_breach,
    }


if __name__ == "__main__":
    if "--seeds" in sys.argv:
        ok = 0
        for sd in range(SEED, SEED + 5):
            spec, world, info = build_spec(sd)
            rc = corelib.run(spec)
            fb = info["first_breach"]
            print(
                f"=== seed {sd}: rc={rc} call={info['g_call']} flips={info['cart_flips']}/{info['cart_total']} | "
                f"ULR={[round(info['g_ulr'][y], 2) for y in YEARS]} | "
                f"dropS1={fb(spec['lattice']['S1'])} dropS2={fb(spec['lattice']['S2'])} dropS3={fb(spec['lattice']['S3'])} rig={fb(spec['lattice']['S1+S2+S3'])} ==="
            )
            if rc == 0 and info["cart_flips"] == 0 and info["g_call"] == "FY2029":
                ok += 1
        print(f"\n5-seed summary: {ok}/5 CORE PASS with 0 Cartesian flips")
        sys.exit(0 if ok == 5 else 1)

    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED
    spec, world, info = build_spec(seed_arg)
    s1_g, s1_h, s1_r, s1_1 = info["s1"]
    s2_g, s2_h, s2_r, s2_1 = info["s2"]
    s3_g, s3_h, s3_r, s3_1 = info["s3"]
    print(f"=== ag_task14 v4 (Torrens Valley Energy Co-operative Ltd) seed={seed_arg} ===")
    print(f"First Reopener Year: {info['g_call']} | Cartesian flips: {info['cart_flips']}/{info['cart_total']}")
    for yr in YEARS:
        print(
            f"  {yr}: golden={info['g_ulr'][yr]:5.2f}% truth={world['truth']['ulr'][yr]:5.2f}% | "
            f"dropS1={spec['lattice']['S1'][yr]:5.2f}% dropS2={spec['lattice']['S2'][yr]:5.2f}% "
            f"dropS3={spec['lattice']['S3'][yr]:5.2f}% rig={spec['lattice']['S1+S2+S3'][yr]:5.2f}%"
        )
    print(
        f"Step 1 (Vanmarcke OU): tau={s1_g['tau_min']:.3f}m (true {S1_TAU_TRUE_MIN}m) gamma={s1_g['gamma']:.4f} "
        f"2dLL_AR1={s1_g['d_ll_ar1']:.1f} 2dLL_M32={s1_g['d_ll_m32']:.1f} | "
        f"E_cond={[round(s1_g['yr'][y],2) for y in YEARS]} | 15m={[round(s1_r['yr'][y],2) for y in YEARS]} | lin={[round(s1_1['yr'][y],2) for y in YEARS]}"
    )
    print(
        f"Step 2 (Lomb-Scargle): slew={s2_g['slew_ms']:.1f} (true {world['truth']['s2_slew']:.1f}) freqs={[round(f,3) for f in s2_g['freqs']]} | "
        f"E_eddy={[round(s2_g['yr'][y],2) for y in YEARS]} | spline={[round(s2_r['yr'][y],2) for y in YEARS]} | fd={[round(s2_1['yr'][y],2) for y in YEARS]}"
    )
    print(
        f"Step 3 (3-Phase BM): acc={s3_g['acc']*100:.1f}% R2={s3_g['r2']:.4f} R2_diag={s3_r['r2']:.4f} R2_ridge={s3_1['r2']:.4f} | "
        f"E_neut={[round(s3_g['yr'][y],2) for y in YEARS]} | diag={[round(s3_r['yr'][y],2) for y in YEARS]} | ridge={[round(s3_1['yr'][y],2) for y in YEARS]}"
    )
    sys.exit(corelib.run(spec))
