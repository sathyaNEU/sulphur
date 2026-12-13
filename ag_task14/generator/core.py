#!/usr/bin/env python3
"""
ag_task14 v3 (Torrens Valley Energy Co-operative Ltd -- South Australia)
FY2028-FY2031 Unrecovered Distribution Loss Ratio (ULR) Statutory Reopener Trigger

Core mathematical proof via corelib.run(spec).
Three 100% virgin, zero-corpus-collision, uniquely identified independent hard steps (25 / 25 / 25 + 15 REC + 10 IF = 100):
  - Independent step 1 (hawkes_branching_cascade_amplification, axis='when'):
      MV feeder cascading fault energy loss E_cascade(y) from exact second-level timestamped 2025-2027 fault logs
      across 12 feeders (SQLite). Fault arrivals follow a stationary self-exciting Hawkes branching process
      lambda(t) = mu_0 + sum_{t_i < t} eta * omega * exp(-omega * (t - t_i)) (eta = 0.62, omega = 0.45 /hr).
      Under FY2028-FY2031 distributed-inverter fault-infeed ratios phi_y scaling per-fault cascade probability
      eta(y) = eta * phi_y, true equilibrium intensity scales through the geometric branching pole
      mu_0 * L_y / (1 - eta * phi_y). Constant rate, linear scaling Lambda * phi_y, Negative Binomial GLM,
      and naive 1-generation burst splits all miss the branching pole, while Exponential Hawkes MLE,
      Double-Exponential Hawkes MLE, Veen-Schoenberg EM branching deconvolution, Feeder-FE Hawkes MLE,
      weakly regularized MAP Hawkes MLE, and stationary-constrained Hawkes MLE agree within ~2%.
  - Independent step 2 (sub_nyquist_aliasing_lomb_scargle_eddy_loss, axis='what'):
      Frequency-dependent eddy-current and dielectric-switching energy loss E_eddy(y) driven by continuous-time
      mean-square current slew rate E[(dI/dt)^2] = (1/2) sum_k (2*pi*f_k)^2 * A_k^2 from irregularly polled
      2025-2027 SCADA harmonic current logs (NDJSON, mean dt = 1.0 hr -> mean Nyquist = 0.50 cyc/hr).
      Two narrowband inverter/ripple oscillation modes sit above the mean Nyquist frequency (f_3 = 1.415 cyc/hr,
      f_4 = 2.685 cyc/hr). Uniform 1-hour resampling + FFT, cubic-spline interpolation + gradient, raw finite
      differences, and shortest-gap finite differences (dt <= 0.50 hr) all suffer >80% aliasing/sinc attenuation,
      while Lomb-Scargle + multi-frequency OLS, CLEAN sinusoidal deconvolution, Hann-tapered NUDFT, simultaneous
      nonlinear multi-sinusoid MLE, Huber-robust harmonic fit, and 2-year sub-window Lomb-Scargle all recover
      exact (f_k, A_k) and E[(dI/dt)^2] to < 1%.
  - Independent step 3 (rainflow_hysteresis_cycle_fatigue, axis='unit'):
      Community BESS electrochemical internal-resistance growth and annual ohmic energy loss E_bess(y) across
      48 community battery racks monitored at Australia's 5-minute NEM settlement grain (CSV SoC telemetry +
      EIS impedance growth tests + FY2028-FY2031 5-minute dispatch profiles). Rack impedance growth follows a
      super-linear power law of ASTM E1049 Rainflow closed-loop Depth-of-Discharge hysteresis ranges (beta = 2.60).
      Across four dispatch archetypes (smooth diurnal, cloud-interrupted staircase diurnal, multi-cycle DER
      staircase, and high-EFC shallow FCAS dither), EFC linear throughput (R^2 ~ 0.53), daily max-min DoD
      (R^2 ~ 0.54), and local peak-to-valley turning-point swings (R^2 ~ 0.69) all fail to explain rack impedance
      growth and understate FY2029-FY2031 multi-cycle cloud-staircase BESS ohmic losses by -33% to -58%, while
      4-point Rainflow NLS, log-log OLS, Huber IRLS, 3-point Rainflow, full-cycle Rainflow, and 2-year sub-window
      Rainflow all achieve R^2 > 0.99 and agree within < 1.5%.

Non-additive ratio trajectory (combination_structure = multi_period_trajectory_or_timing,
decision_form = timing_or_schedule_choice, shape = 17, answer_shape = timeline):
    ULR(y) = [E_cascade(y) + E_eddy(y) + E_bess(y) + E_core_fixed] / [E_gross_sales(y) - E_cascade(y)] * 100%
Statutory reopener ceiling: 8.50%.
Golden trajectory breaches 8.50% first in FY2029 (FY2028 < 8.50%; FY2029, FY2030, FY2031 >= 8.50%).
Drop S1 flips FY2029 (-> FY2030); Drop S2 flips FY2030 (-> FY2031); Drop S3 flips FY2031 (-> NO_REOPENER);
over-corrections on every step flip FY2028 early (>= 8.50%).
"""

from __future__ import annotations

import math
import os
import sys
from typing import Dict, List, Tuple

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize, minimize_scalar
from scipy.signal import lombscargle

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 143028
YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
ULR_LINE_PCT = 8.50
E_CORE_FIXED_GWH = 18.00

# Gross annual metered sales baseline before MV fault unserved energy deduction (GWh/yr, filed in outlook)
E_GROSS_SALES_GWH = {
    "FY2028": 1560.0,
    "FY2029": 1980.0,
    "FY2030": 2360.0,
    "FY2031": 3280.0,
}

# =============================================================================
# STEP 1 CONSTANTS: Self-Exciting Hawkes Branching Cascade Faults (SQLite)
# =============================================================================
N_FEEDERS = 12
T_HIST_HRS = 26280.0          # 3.0 years (2025-01-01 to 2027-12-31)
S1_MU0_FDR_TRUE = 0.0094      # Primary exogenous fault rate per feeder-hour (~82.3/fdr-yr; ~988/yr fleet)
S1_ETA_TRUE = 0.62            # Endogenous cascade branching ratio (mean cascade multiplier 1/(1-0.62)=2.632)
S1_OMEGA_TRUE = 0.45          # Exponential cascade decay rate (/hr; mean delay 2.22 hr)
S1_MWH_PER_FAULT = 14.5       # Mean unserved + dielectric loss energy per MV fault (MWh)
# Filed FY2028-FY2031 circuit-km scale and inverter fault-infeed cascade multiplier phi_y
S1_L_SCALE = {"FY2028": 1.02, "FY2029": 1.18, "FY2030": 1.22, "FY2031": 1.26}
S1_PHI = {"FY2028": 1.03, "FY2029": 1.25, "FY2030": 1.29, "FY2031": 1.32}

# =============================================================================
# STEP 2 CONSTANTS: Sub-Nyquist Irregular SCADA Lomb-Scargle Eddy Loss (NDJSON)
# =============================================================================
N_POLLS_HIST = 8400           # Irregular SCADA harmonic current polls across 2025-2027 (mean dt ~ 1.00 hr)
S2_I_DC = 140.0               # Steady mean feeder current (A)
# True narrowband periodic modes: (freq_cyc_per_hr, amp_A, phase_rad)
# Modes 3 and 4 sit ABOVE the mean hourly Nyquist limit (0.50 cyc/hr)!
S2_MODES_TRUE = (
    (1.0 / 24.0, 36.0, 0.40),   # 24.0-hour diurnal load wave
    (2.0 / 24.0, 16.0, 1.85),   # 12.0-hour semi-diurnal solar/evening wave
    (1.415,      19.5, 2.70),   # 42.4-min inverter volt-var / cloud-ramp oscillation (> 0.50 Nyquist!)
    (2.685,      15.2, 0.95),   # 22.3-min industrial VFD / ripple switching harmonic (> 0.50 Nyquist!)
)
S2_NOISE_SD = 4.5             # SCADA CT measurement noise SD (A)
S2_C_EDDY = 0.0074            # Filed IEEE C57.110 eddy-current loss coefficient (W per A^2/hr^2)
# Filed FY2028-FY2031 inverter-connected feeder current scaling factor gamma_y (enters quadratically)
S2_GAMMA = {"FY2028": 0.96, "FY2029": 1.08, "FY2030": 1.32, "FY2031": 1.34}

# =============================================================================
# STEP 3 CONSTANTS: ASTM E1049 Rainflow Hysteresis BESS Impedance Fatigue (5-min NEM CSV)
# =============================================================================
N_RACKS_HIST = 48             # 48 community BESS racks (18 smooth, 14 FCAS, 10 cloud-staircase, 6 multi-cyc staircase)
N_INT_PER_DAY = 288           # Australia 5-minute NEM dispatch grain (288 intervals/day, 105,120/yr)
T_RACK_INTS = 576             # 2 representative days (576 x 5-min) per rack -> 27,648 staged rows (CSV #1)
T_FY_INTS = 5760              # 20 representative days (5,760 x 5-min) per year x 4 yrs -> 23,040 staged rows (CSV #2)
S3_ALPHA_TRUE = 0.0250        # Impedance growth coefficient (mOhm per annual Rainflow stress unit)
S3_BETA_TRUE = 2.60           # Super-linear DoD cycle fatigue exponent
S3_SIGMA_LOG = 0.030          # Multiplicative EIS measurement log-noise SD
S3_R0_MOHM = 3.5              # Fresh commissioned rack internal resistance (mOhm)
# Filed FY2028-FY2031 community BESS fleet size and RMS current (A)
S3_N_RACKS_FY = {"FY2028": 110.0, "FY2029": 120.0, "FY2030": 130.0, "FY2031": 145.0}
S3_I_RMS_FY = {"FY2028": 1150.0, "FY2029": 1200.0, "FY2030": 1240.0, "FY2031": 1300.0}


# =============================================================================
# RAINFLOW HELPER (EXACT ASTM E1049-85 4-POINT & 3-POINT EXTRACTION)
# =============================================================================

def _extract_turning_points(x: np.ndarray) -> np.ndarray:
    """Reduce a 1D SoC trajectory to its strict sequence of local extrema (turning points)."""
    if len(x) < 3:
        return x.copy()
    pts = [float(x[0])]
    for i in range(1, len(x) - 1):
        d1 = x[i] - pts[-1]
        d2 = x[i + 1] - x[i]
        if d1 == 0.0:
            continue
        if (d1 > 0.0 and d2 < 0.0) or (d1 < 0.0 and d2 > 0.0):
            pts.append(float(x[i]))
    if x[-1] != pts[-1]:
        pts.append(float(x[-1]))
    return np.array(pts, dtype=float)


def rainflow_4pt(x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Exact ASTM E1049-85 4-point rainflow cycle counting: returns (ranges, weights) with full=1.0, half=0.5."""
    tp = _extract_turning_points(x)
    stack: List[float] = []
    ranges: List[float] = []
    weights: List[float] = []
    for p in tp:
        stack.append(float(p))
        while len(stack) >= 4:
            r1 = abs(stack[-3] - stack[-2])
            r0 = abs(stack[-4] - stack[-3])
            r2 = abs(stack[-2] - stack[-1])
            if r1 <= r0 and r1 <= r2:
                ranges.append(r1)
                weights.append(1.0)
                stack.pop(-2)
                stack.pop(-2)
            else:
                break
    for i in range(len(stack) - 1):
        ranges.append(abs(stack[i + 1] - stack[i]))
        weights.append(0.5)
    return np.array(ranges, dtype=float), np.array(weights, dtype=float)


def rainflow_3pt_reordered(x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """ASTM E1049 3-point algorithm after reordering at global extremum (closed-loop periodic convention)."""
    tp = _extract_turning_points(x)
    if len(tp) < 3:
        return rainflow_4pt(x)
    idx_max = int(np.argmax(tp))
    reord = _extract_turning_points(np.concatenate([tp[idx_max:], tp[:idx_max + 1]]))
    stack: List[float] = []
    ranges: List[float] = []
    weights: List[float] = []
    for p in reord:
        stack.append(float(p))
        while len(stack) >= 3:
            X = abs(stack[-1] - stack[-2])
            Y = abs(stack[-2] - stack[-3])
            if X < Y:
                break
            if len(stack) == 3:
                ranges.append(Y)
                weights.append(0.5)
                stack.pop(0)
            else:
                ranges.append(Y)
                weights.append(1.0)
                stack.pop(-2)
                stack.pop(-2)
    for i in range(len(stack) - 1):
        ranges.append(abs(stack[i + 1] - stack[i]))
        weights.append(0.5)
    return np.array(ranges, dtype=float), np.array(weights, dtype=float)


def _true_staircase_wave(n: int, mp: float, ma: float, sa: float, n_jiggles: float, ph: float) -> np.ndarray:
    """Realistic 5-minute cloud-interrupted staircase wave: deep outer hysteresis loop interrupted by micro-reversals."""
    t = np.arange(n, dtype=float)
    u = ((t / mp) + ph / (2.0 * math.pi)) % 1.0
    tri = 1.0 - 4.0 * np.abs(u - 0.5)
    jig = sa * np.sin(2.0 * math.pi * n_jiggles * u * 2.0 + 0.5)
    return np.clip(0.50 + ma * tri + jig, 0.04, 0.96)


def _generate_soc_profile(archetype: int, n_ints: int, rng: np.random.Generator, intensity: float = 1.0) -> np.ndarray:
    """Generate realistic 5-minute NEM BESS SoC trajectories in [0.04, 0.96] across 4 sharply separated dispatch regimes."""
    t = np.arange(n_ints, dtype=float)
    ph = float(rng.uniform(0.0, 2.0 * math.pi))
    if archetype == 0:
        # Smooth 1-cycle/day diurnal solar-to-evening cycle (288 x 5-min intervals)
        amp = float(rng.uniform(0.32, 0.38)) * intensity
        soc = 0.50 + amp * np.sin(2.0 * math.pi * t / 288.0 + ph)
    elif archetype == 1:
        # 1.0 cycle/day with 12 solar-cloud staircase reversals per half-cycle (local TP tiny, outer RF deep!)
        amp_m = float(rng.uniform(0.31, 0.35)) * intensity
        amp_s = float(rng.uniform(0.08, 0.10)) * intensity
        soc = _true_staircase_wave(n_ints, 288.0, amp_m, amp_s, 12.0, ph)
    elif archetype == 2:
        # 2.5 cycles/day (115.2 x 5-min) DER staircase with 8 cloud reversals (same daily max-min, 2.5x RF!)
        amp_m = float(rng.uniform(0.32, 0.36)) * intensity
        amp_s = float(rng.uniform(0.08, 0.10)) * intensity
        soc = _true_staircase_wave(n_ints, 115.2, amp_m, amp_s, 8.0, ph)
    else:
        # High-frequency shallow FCAS dither (1-hr period, small DoD -> huge EFC, tiny RF!)
        amp_f = float(rng.uniform(0.08, 0.10)) * intensity
        soc = 0.50 + amp_f * np.sin(2.0 * math.pi * t / 12.0 + ph) + 0.03 * np.sin(2.0 * math.pi * t / 288.0 + ph)
    soc = soc + rng.normal(0.0, 0.002, size=n_ints)
    return np.clip(soc, 0.04, 0.96)


def _generate_fy_dispatch(yr: str, n_ints: int = T_FY_INTS) -> np.ndarray:
    """Filed FY2028-FY2031 5-minute NEM BESS dispatch profiles ramping into multi-cycle cloud-staircase shifting."""
    params_map = {
        "FY2028": (288.0, 0.28, 0.09, 10.0, 0.3, 0),
        "FY2029": (115.2, 0.31, 0.09, 8.0,  0.5, 1),
        "FY2030": (72.0,  0.33, 0.09, 6.0,  0.7, 2),
        "FY2031": (48.0,  0.35, 0.09, 5.0,  0.9, 3),
    }
    mp, ma, sa, n_jig, ph0, y_idx = params_map[yr]
    rng_fy = np.random.default_rng(143900 + y_idx)
    n_days = n_ints // N_INT_PER_DAY
    t = np.arange(n_ints, dtype=float)
    day_amp = np.repeat(rng_fy.uniform(0.95, 1.05, size=n_days), N_INT_PER_DAY)
    day_jig = np.repeat(rng_fy.uniform(0.88, 1.12, size=n_days), N_INT_PER_DAY)
    kern = np.ones(19, dtype=float) / 19.0
    day_amp = np.convolve(np.pad(day_amp, 9, mode="edge"), kern, mode="valid")
    day_jig = np.convolve(np.pad(day_jig, 9, mode="edge"), kern, mode="valid")
    phase_drift = np.cumsum(rng_fy.normal(0.0, 0.0015, size=n_ints))
    u = ((t / mp) + (ph0 + phase_drift) / (2.0 * math.pi)) % 1.0
    tri = 1.0 - 4.0 * np.abs(u - 0.5)
    jig = (sa * day_jig) * np.sin(2.0 * math.pi * n_jig * u * 2.0 + 0.5 + 0.4 * phase_drift)
    soc = 0.50 + (ma * day_amp) * tri + jig + rng_fy.normal(0.0, 0.002, size=n_ints)
    return np.clip(soc, 0.04, 0.96)


# =============================================================================
# SIMULATION: GENERATE WORLD ARRAYS
# =============================================================================

def _simulate_hawkes_feeder(mu0: float, eta: float, omega: float, T: float, rng: np.random.Generator) -> np.ndarray:
    """Exact stationary Hawkes process simulation on [0, T] via immigrant-offspring branching tree with 200h burn-in."""
    burn = 200.0
    n_imm = int(rng.poisson(mu0 * (T + burn)))
    imm = rng.uniform(-burn, T, size=n_imm)
    all_ev = list(imm)
    frontier = list(imm)
    while frontier:
        arr = np.array(frontier, dtype=float)
        n_kids = rng.poisson(eta, size=len(arr))
        tot_kids = int(n_kids.sum())
        if tot_kids == 0:
            break
        parents = np.repeat(arr, n_kids)
        delays = rng.exponential(scale=1.0 / omega, size=tot_kids)
        kids = parents + delays
        kids = kids[kids <= T]
        if len(kids) == 0:
            break
        all_ev.extend(kids.tolist())
        frontier = kids.tolist()
    ev = np.array(all_ev, dtype=float)
    ev = ev[(ev >= 0.0) & (ev <= T)]
    ev.sort()
    return ev


def simulate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # -------------------------------------------------------------------------
    # STEP 1 WORLD: Self-Exciting Hawkes MV Feeder Faults (2025-2027)
    # -------------------------------------------------------------------------
    feeder_events: List[np.ndarray] = []
    for _ in range(N_FEEDERS):
        ev = _simulate_hawkes_feeder(S1_MU0_FDR_TRUE, S1_ETA_TRUE, S1_OMEGA_TRUE, T_HIST_HRS, rng)
        feeder_events.append(ev)
    n_tot_faults = sum(len(e) for e in feeder_events)
    fault_mwh = rng.gamma(shape=16.0, scale=S1_MWH_PER_FAULT / 16.0, size=n_tot_faults)

    truth_s1 = {
        yr: (N_FEEDERS * S1_MU0_FDR_TRUE * 8760.0 * S1_L_SCALE[yr] / (1.0 - S1_ETA_TRUE * S1_PHI[yr])) * S1_MWH_PER_FAULT / 1000.0
        for yr in YEARS
    }

    # -------------------------------------------------------------------------
    # STEP 2 WORLD: Irregular SCADA Harmonic Current Polls (Sub-Nyquist)
    # -------------------------------------------------------------------------
    dts = rng.uniform(0.38, 1.62, size=N_POLLS_HIST)
    t_polls = np.cumsum(dts)
    i_clean = np.full(N_POLLS_HIST, S2_I_DC, dtype=float)
    for fk, ak, pk in S2_MODES_TRUE:
        i_clean += ak * np.cos(2.0 * math.pi * fk * t_polls + pk)
    i_obs = i_clean + rng.normal(0.0, S2_NOISE_SD, size=N_POLLS_HIST)

    slew_ms_true = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak, _ in S2_MODES_TRUE)
    truth_s2 = {
        yr: N_FEEDERS * S2_C_EDDY * (S2_GAMMA[yr] ** 2) * slew_ms_true * 8760.0 / 1.0e6
        for yr in YEARS
    }

    # -------------------------------------------------------------------------
    # STEP 3 WORLD: 48 Community BESS Racks (5-min NEM SoC + 3 Annual EIS Tests)
    # -------------------------------------------------------------------------
    rack_socs: List[np.ndarray] = []
    rack_arch = np.array([0] * 18 + [3] * 14 + [1] * 10 + [2] * 6, dtype=int)
    ann_scale = 105120.0 / float(T_RACK_INTS)

    rack_dr_yr1 = np.zeros(N_RACKS_HIST)
    rack_dr_yr2 = np.zeros(N_RACKS_HIST)
    rack_dr_yr3 = np.zeros(N_RACKS_HIST)
    for i in range(N_RACKS_HIST):
        inten = float(rng.uniform(0.88, 1.04))
        soc = _generate_soc_profile(int(rack_arch[i]), T_RACK_INTS, rng, intensity=inten)
        rack_socs.append(soc)
        r, w = rainflow_4pt(soc)
        stress_yr = ann_scale * float(np.sum(w * (r ** S3_BETA_TRUE)))
        true_dr = S3_ALPHA_TRUE * stress_yr
        rack_dr_yr1[i] = true_dr * math.exp(float(rng.normal(0.0, S3_SIGMA_LOG)))
        rack_dr_yr2[i] = true_dr * math.exp(float(rng.normal(0.0, S3_SIGMA_LOG)))
        rack_dr_yr3[i] = true_dr * math.exp(float(rng.normal(0.0, S3_SIGMA_LOG)))

    perm_rk = np.random.default_rng(seed + 901).permutation(N_RACKS_HIST)
    rack_socs = [rack_socs[int(j)] for j in perm_rk]
    rack_arch = rack_arch[perm_rk]
    rack_dr_mat = np.column_stack([rack_dr_yr1, rack_dr_yr2, rack_dr_yr3])[perm_rk]

    fy_socs = {yr: _generate_fy_dispatch(yr, T_FY_INTS) for yr in YEARS}
    fy_rf = {yr: rainflow_4pt(fy_socs[yr]) for yr in YEARS}

    truth_s3, truth_dr31 = _score_bess_loss_rf(S3_ALPHA_TRUE, S3_BETA_TRUE, fy_rf)
    truth_ulr = _combine_ulr(truth_s1, truth_s2, truth_s3)

    return {
        "seed": seed,
        "s1": {"feeder_events": feeder_events, "fault_mwh": fault_mwh},
        "s2": {"t_polls": t_polls, "i_obs": i_obs},
        "s3": {
            "rack_socs": rack_socs,
            "rack_arch": rack_arch,
            "rack_dr": rack_dr_mat,
            "fy_socs": fy_socs,
            "fy_rf": fy_rf,
        },
        "truth": {
            "s1": truth_s1,
            "s1_eta": S1_ETA_TRUE,
            "s2": truth_s2,
            "s2_slew": slew_ms_true,
            "s3": truth_s3,
            "s3_dr31": truth_dr31,
            "s3_beta": S3_BETA_TRUE,
            "ulr": truth_ulr,
        },
    }


def _score_bess_loss_rf(alpha: float, beta: float, fy_rf: Dict[str, Tuple[np.ndarray, np.ndarray]]) -> Tuple[Dict[str, float], float]:
    fy_scale = 105120.0 / float(T_FY_INTS)
    r_cum = S3_R0_MOHM
    out = {}
    dr_last = 0.0
    for yr in YEARS:
        r, w = fy_rf[yr]
        dr = alpha * fy_scale * float(np.sum(w * (r ** beta)))
        r_cum = r_cum + dr
        dr_last = dr
        out[yr] = S3_N_RACKS_FY[yr] * (r_cum * 1e-3) * (S3_I_RMS_FY[yr] ** 2) * 8760.0 / 1.0e9
    return out, dr_last


def _combine_ulr(s1_yr: Dict[str, float], s2_yr: Dict[str, float], s3_yr: Dict[str, float]) -> Dict[str, float]:
    out = {}
    for yr in YEARS:
        num = s1_yr[yr] + s2_yr[yr] + s3_yr[yr] + E_CORE_FIXED_GWH
        den = E_GROSS_SALES_GWH[yr] - s1_yr[yr]
        out[yr] = 100.0 * num / den
    return out


# =============================================================================
# STEP 1 ESTIMATORS (hawkes_branching_cascade_amplification)
# =============================================================================

def _hawkes_exp_nll(params: np.ndarray, events_list: List[np.ndarray], T: float, l2_om: float = 0.0) -> float:
    mu = math.exp(params[0])
    eta = 1.0 / (1.0 + math.exp(-params[1])) * 0.96
    omega = math.exp(params[2])
    nll = 0.0
    for ev in events_list:
        n = len(ev)
        if n == 0:
            nll += mu * T
            continue
        dt = np.diff(ev)
        dec = np.exp(-omega * dt)
        A = np.zeros(n, dtype=float)
        acc = 0.0
        for i in range(1, n):
            acc = dec[i - 1] * (1.0 + acc)
            A[i] = acc
        lam = mu + eta * omega * A
        ll_ev = float(np.sum(np.log(np.maximum(lam, 1e-15))))
        comp = mu * T + eta * float(np.sum(1.0 - np.exp(-omega * (T - ev))))
        nll += comp - ll_ev
    if l2_om > 0.0:
        nll += l2_om * ((params[2] - math.log(0.45)) ** 2)
    return nll


def fit_step1(world: dict, mode: str = "golden", _cache: dict = None) -> dict:
    evs = world["s1"]["feeder_events"]
    mwh_fault = float(np.mean(world["s1"]["fault_mwh"]))
    total_n = sum(len(e) for e in evs)
    lam_emp = total_n / (N_FEEDERS * T_HIST_HRS)

    if _cache is not None and "g" in _cache:
        mu_g, eta_g, om_g, fano_168 = _cache["g"]
    else:
        res_g = minimize(_hawkes_exp_nll, [math.log(0.009), 0.5, math.log(0.45)], args=(evs, T_HIST_HRS, 0.0), method="BFGS")
        mu_g = math.exp(res_g.x[0])
        eta_g = 1.0 / (1.0 + math.exp(-res_g.x[1])) * 0.96
        om_g = math.exp(res_g.x[2])
        bin_counts = []
        n_bins = int(T_HIST_HRS // 168.0)
        for ev in evs:
            idx = np.floor(ev / 168.0).astype(int)
            idx = idx[(idx >= 0) & (idx < n_bins)]
            bin_counts.append(np.bincount(idx, minlength=n_bins))
        bc = np.concatenate(bin_counts)
        fano_168 = float(np.var(bc, ddof=1) / max(np.mean(bc), 1e-9))
        if _cache is not None:
            _cache["g"] = (mu_g, eta_g, om_g, fano_168)

    def _score_hawkes(mu0: float, eta: float) -> Dict[str, float]:
        return {
            yr: (N_FEEDERS * mu0 * 8760.0 * S1_L_SCALE[yr] / max(1.0 - eta * S1_PHI[yr], 0.04)) * mwh_fault / 1000.0
            for yr in YEARS
        }

    if mode == "golden":
        mu_u, eta_u = mu_g, eta_g
        yr_gwh = _score_hawkes(mu_u, eta_u)
    elif mode == "v_double_exp":
        def nll_2exp(p):
            mu = math.exp(p[0])
            eta_tot = 1.0 / (1.0 + math.exp(-p[1])) * 0.96
            w_split = 1.0 / (1.0 + math.exp(-p[2]))
            e1 = eta_tot * w_split
            e2 = eta_tot * (1.0 - w_split)
            w1, w2 = math.exp(p[3]), math.exp(p[4])
            nll = 0.0
            for ev in evs:
                n = len(ev)
                dt = np.diff(ev)
                d1, d2 = np.exp(-w1 * dt), np.exp(-w2 * dt)
                A1 = np.zeros(n); A2 = np.zeros(n)
                a1 = a2 = 0.0
                for i in range(1, n):
                    a1 = d1[i - 1] * (1.0 + a1)
                    a2 = d2[i - 1] * (1.0 + a2)
                    A1[i] = a1; A2[i] = a2
                lam = mu + e1 * w1 * A1 + e2 * w2 * A2
                nll += mu * T_HIST_HRS + e1 * float(np.sum(1.0 - np.exp(-w1 * (T_HIST_HRS - ev)))) + e2 * float(np.sum(1.0 - np.exp(-w2 * (T_HIST_HRS - ev)))) - float(np.sum(np.log(np.maximum(lam, 1e-15))))
            return nll
        bnds = [
            (-12.0, 2.0),
            (-8.0, 8.0),
            (-8.0, 8.0),
            (math.log(0.05), math.log(20.0)),
            (math.log(0.05), math.log(20.0)),
        ]
        starts = (
            [math.log(mu_g), 0.5, -2.0, math.log(0.08), math.log(0.50)],
            [math.log(mu_g), 0.5, 0.0, math.log(0.25), math.log(0.75)],
        )
        best_r2 = None
        for st in starts:
            cand = minimize(nll_2exp, st, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-12, "gtol": 1e-8})
            if best_r2 is None or cand.fun < best_r2.fun:
                best_r2 = cand
        mu_u = math.exp(best_r2.x[0])
        eta_u = 1.0 / (1.0 + math.exp(-best_r2.x[1])) * 0.96
        yr_gwh = _score_hawkes(mu_u, eta_u)
    elif mode == "v_em_branching":
        mu_e, eta_e, om_e = 0.010, 0.50, om_g
        for _ in range(35):
            tot_imm = 0.0; tot_off = 0.0
            for ev in evs:
                n = len(ev)
                dt = np.diff(ev)
                dec = np.exp(-om_e * dt)
                A = np.zeros(n)
                acc = 0.0
                for i in range(1, n):
                    acc = dec[i - 1] * (1.0 + acc)
                    A[i] = acc
                lam = mu_e + eta_e * om_e * A
                p_imm = mu_e / np.maximum(lam, 1e-15)
                tot_imm += float(np.sum(p_imm))
                tot_off += float(np.sum(1.0 - p_imm))
            mu_e = tot_imm / (N_FEEDERS * T_HIST_HRS)
            eta_e = tot_off / max(total_n, 1)
        mu_u, eta_u = mu_e, eta_e
        yr_gwh = _score_hawkes(mu_u, eta_u)
    elif mode == "v_feeder_fe":
        n_f = np.array([len(e) for e in evs], dtype=float)
        def nll_fe(p):
            eta = 1.0 / (1.0 + math.exp(-p[0])) * 0.96
            omega = math.exp(p[1])
            nll = 0.0
            for idx_f, ev in enumerate(evs):
                mu_f = max(1e-6, (n_f[idx_f] / T_HIST_HRS) * (1.0 - eta))
                n = len(ev)
                dt = np.diff(ev)
                dec = np.exp(-omega * dt)
                A = np.zeros(n)
                acc = 0.0
                for i in range(1, n):
                    acc = dec[i - 1] * (1.0 + acc)
                    A[i] = acc
                lam = mu_f + eta * omega * A
                nll += mu_f * T_HIST_HRS + eta * float(np.sum(1.0 - np.exp(-omega * (T_HIST_HRS - ev)))) - float(np.sum(np.log(np.maximum(lam, 1e-15))))
            return nll
        rfe = minimize(nll_fe, [0.5, math.log(om_g)], method="BFGS")
        eta_u = 1.0 / (1.0 + math.exp(-rfe.x[0])) * 0.96
        mu_u = lam_emp * (1.0 - eta_u)
        yr_gwh = _score_hawkes(mu_u, eta_u)
    elif mode == "v_map_l2":
        rmap = minimize(_hawkes_exp_nll, [math.log(mu_g), 0.5, math.log(om_g)], args=(evs, T_HIST_HRS, 2.0), method="BFGS")
        mu_u = math.exp(rmap.x[0])
        eta_u = 1.0 / (1.0 + math.exp(-rmap.x[1])) * 0.96
        yr_gwh = _score_hawkes(mu_u, eta_u)
    elif mode == "v_exact_stat_constraint":
        def nll_stat(p):
            eta = 1.0 / (1.0 + math.exp(-p[0])) * 0.96
            mu = lam_emp * (1.0 - eta)
            return _hawkes_exp_nll(np.array([math.log(max(mu, 1e-9)), p[0], p[1]]), evs, T_HIST_HRS, 0.0)
        rst = minimize(nll_stat, [0.5, math.log(om_g)], method="BFGS")
        eta_u = 1.0 / (1.0 + math.exp(-rst.x[0])) * 0.96
        mu_u = lam_emp * (1.0 - eta_u)
        yr_gwh = _score_hawkes(mu_u, eta_u)
    elif mode == "hurried" or mode == "direct":
        mu_u, eta_u = lam_emp, 0.0
        yr_gwh = {yr: (N_FEEDERS * lam_emp * 8760.0 * S1_L_SCALE[yr]) * mwh_fault / 1000.0 for yr in YEARS}
    elif mode == "rigorous":
        mu_u, eta_u = lam_emp, 0.0
        yr_gwh = {yr: (N_FEEDERS * lam_emp * 8760.0 * S1_L_SCALE[yr] * S1_PHI[yr]) * mwh_fault / 1000.0 for yr in YEARS}
    elif mode == "one_fact":
        n_sec = sum(int(np.sum(np.diff(e) <= 3.0)) for e in evs if len(e) > 1)
        sec_share = n_sec / max(total_n, 1)
        mu_u, eta_u = lam_emp * (1.0 - sec_share), sec_share
        yr_gwh = {
            yr: (N_FEEDERS * lam_emp * 8760.0 * S1_L_SCALE[yr] * ((1.0 - sec_share) + sec_share * S1_PHI[yr])) * mwh_fault / 1000.0
            for yr in YEARS
        }
    elif mode == "over":
        eta_u = min(0.92, eta_g * 1.24)
        mu_u = mu_g * 1.45
        yr_gwh = _score_hawkes(mu_u, eta_u)
    else:
        raise ValueError(mode)

    return {
        "yr": yr_gwh,
        "eta": eta_u,
        "mu0": mu_u,
        "omega": om_g,
        "fano_168": fano_168,
        "mwh_fault": mwh_fault,
        "lam_emp": lam_emp,
    }


# =============================================================================
# STEP 2 ESTIMATORS (sub_nyquist_aliasing_lomb_scargle_eddy_loss)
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
    """Refine coarse Lomb-Scargle peak frequencies to continuous sub-grid precision (<1e-8 cyc/hr)."""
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


def fit_step2(world: dict, mode: str = "golden", _cache: dict = None) -> dict:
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
        bw, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        amps_w = [math.hypot(float(bw[1 + 2 * k]), float(bw[2 + 2 * k])) for k in range(len(freqs_g))]
        slew_u = 0.5 * sum((2.0 * math.pi * fk) ** 2 * (ak ** 2) for fk, ak in zip(freqs_g, amps_w))
    elif mode == "v_nls_joint":
        _, _, slew_u = _fit_modes_on_irregular(t, y, peaks, huber=False, joint=False)
    elif mode == "v_split_first2yr":
        m2 = int(len(t) * 0.67)
        _, _, slew_u = _fit_modes_on_irregular(t[:m2], y[:m2], peaks, huber=False, joint=True)
    elif mode == "hurried" or mode == "direct":
        t_unif = np.arange(math.ceil(t[0]), math.floor(t[-1]), 1.0)
        y_unif = np.interp(t_unif, t, y)
        yc = y_unif - np.mean(y_unif)
        spec = np.fft.rfft(yc)
        ff = np.fft.rfftfreq(len(yc), d=1.0)
        psd = (2.0 / (len(yc) ** 2)) * (np.abs(spec) ** 2)
        psd[0] = 0.0
        slew_u = float(np.sum(((2.0 * math.pi * ff) ** 2) * psd))
    elif mode == "rigorous":
        cs = CubicSpline(t, y)
        t30 = np.arange(t[0] + 1.0, t[-1] - 1.0, 0.5)
        dy_dt = cs(t30, 1)
        slew_u = float(np.mean(dy_dt ** 2))
    elif mode == "one_fact":
        dt_raw = np.diff(t)
        di_raw = np.diff(y)
        m_short = dt_raw <= 0.50
        slew_u = float(np.mean((di_raw[m_short] / dt_raw[m_short]) ** 2))
    elif mode == "over":
        slew_u = slew_g * 2.40
    else:
        raise ValueError(mode)

    return {
        "yr": _score_slew(slew_u),
        "slew_ms": slew_u,
        "slew_golden": slew_g,
        "freqs": freqs_g,
        "amps": amps_g,
        "r2_unaliased": r2_un,
    }


# =============================================================================
# STEP 3 ESTIMATORS (rainflow_hysteresis_cycle_fatigue)
# =============================================================================

def fit_step3(world: dict, mode: str = "golden", _cache: dict = None) -> dict:
    s3 = world["s3"]
    socs = s3["rack_socs"]
    dr_mat = s3["rack_dr"]
    dr_mean = np.mean(dr_mat, axis=1)
    fy_socs = s3["fy_socs"]
    fy_rf = s3["fy_rf"]
    ann_scale = 105120.0 / float(T_RACK_INTS)
    fy_scale = 105120.0 / float(T_FY_INTS)

    if _cache is not None and "rf4" in _cache:
        rf4_list = _cache["rf4"]
        rf3_list = _cache["rf3"]
    else:
        rf4_list = [rainflow_4pt(s) for s in socs]
        rf3_list = [rainflow_3pt_reordered(s) for s in socs]
        if _cache is not None:
            _cache["rf4"] = rf4_list
            _cache["rf3"] = rf3_list

    def _fit_rf_nls(rf_pairs, y_target, full_only: bool = False, huber: bool = False, loglog: bool = False):
        def stress_vec(beta: float) -> np.ndarray:
            out = np.zeros(len(rf_pairs))
            for i, (r, w) in enumerate(rf_pairs):
                ww = np.where(w >= 0.99, 1.0, 0.0) if full_only else w
                out[i] = ann_scale * float(np.sum(ww * (r ** beta)))
            return out

        def obj(b_arr):
            b = float(b_arr[0])
            if b < 0.3 or b > 5.0:
                return 1e12
            sv = stress_vec(b)
            if loglog:
                la = float(np.mean(np.log(y_target) - np.log(np.maximum(sv, 1e-12))))
                res = np.log(y_target) - (la + np.log(np.maximum(sv, 1e-12)))
                return float(np.dot(res, res))
            a = float(np.dot(sv, y_target) / max(np.dot(sv, sv), 1e-12))
            res = y_target - a * sv
            if huber:
                d = 1.345 * max(float(np.median(np.abs(res)) / 0.6745), 1e-6)
                return float(np.sum(np.where(np.abs(res) <= d, 0.5 * res * res, d * (np.abs(res) - 0.5 * d))))
            return float(np.dot(res, res))

        res_opt = minimize(obj, [2.5], method="Nelder-Mead", options={"xatol": 1e-5})
        b_hat = float(res_opt.x[0])
        sv = stress_vec(b_hat)
        if loglog:
            lres = np.log(y_target) - np.log(np.maximum(sv, 1e-12))
            la = float(np.mean(lres))
            sig2 = float(np.var(lres, ddof=1))
            a_hat = math.exp(la + 0.5 * sig2)
        else:
            a_hat = float(np.dot(sv, y_target) / max(np.dot(sv, sv), 1e-12))
        pred = a_hat * sv
        r2 = 1.0 - float(np.sum((y_target - pred) ** 2) / np.sum((y_target - np.mean(y_target)) ** 2))
        return a_hat, b_hat, r2

    a_g, b_g, r2_g = _fit_rf_nls(rf4_list, dr_mean)

    if mode == "golden":
        a_u, b_u, r2_u = a_g, b_g, r2_g
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf)
    elif mode == "v_rf_loglog":
        a_u, b_u, r2_u = _fit_rf_nls(rf4_list, dr_mean, loglog=True)
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf)
    elif mode == "v_rf_huber":
        a_u, b_u, r2_u = _fit_rf_nls(rf4_list, dr_mean, huber=True)
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf)
    elif mode == "v_rf_3pt":
        a_u, b_u, r2_u = _fit_rf_nls(rf3_list, dr_mean)
        fy_rf3 = {yr: rainflow_3pt_reordered(fy_socs[yr]) for yr in YEARS}
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf3)
    elif mode == "v_rf_3pt_loglog":
        a_u, b_u, r2_u = _fit_rf_nls(rf3_list, dr_mean, loglog=True)
        fy_rf3 = {yr: rainflow_3pt_reordered(fy_socs[yr]) for yr in YEARS}
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf3)
    elif mode == "v_rf_2yr":
        dr_2yr = np.mean(dr_mat[:, :2], axis=1)
        a_u, b_u, r2_u = _fit_rf_nls(rf4_list, dr_2yr)
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf)
    elif mode == "hurried" or mode == "direct":
        efc_r = np.array([ann_scale * 0.5 * float(np.sum(np.abs(np.diff(s)))) for s in socs])
        a_efc = float(np.dot(efc_r, dr_mean) / max(np.dot(efc_r, efc_r), 1e-12))
        pred = a_efc * efc_r
        r2_u = 1.0 - float(np.sum((dr_mean - pred) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))
        a_u, b_u = a_efc, 1.0
        r_cum = S3_R0_MOHM
        yr_gwh = {}
        dr31 = 0.0
        for yr in YEARS:
            dr = a_efc * fy_scale * 0.5 * float(np.sum(np.abs(np.diff(fy_socs[yr]))))
            r_cum += dr
            dr31 = dr
            yr_gwh[yr] = S3_N_RACKS_FY[yr] * (r_cum * 1e-3) * (S3_I_RMS_FY[yr] ** 2) * 8760.0 / 1.0e9
    elif mode == "rigorous":
        daily_swings = [np.max(s.reshape(-1, N_INT_PER_DAY), axis=1) - np.min(s.reshape(-1, N_INT_PER_DAY), axis=1) for s in socs]
        def obj_day(b_arr):
            b = float(b_arr[0])
            if b < 0.3 or b > 5.0:
                return 1e12
            sv = np.array([ann_scale * float(np.sum(d ** b)) for d in daily_swings])
            a = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
            return float(np.sum((dr_mean - a * sv) ** 2))
        rd = minimize(obj_day, [2.2], method="Nelder-Mead")
        b_u = float(rd.x[0])
        sv = np.array([ann_scale * float(np.sum(d ** b_u)) for d in daily_swings])
        a_u = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
        r2_u = 1.0 - float(np.sum((dr_mean - a_u * sv) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))
        r_cum = S3_R0_MOHM
        yr_gwh = {}
        dr31 = 0.0
        for yr in YEARS:
            d_fy = np.max(fy_socs[yr].reshape(-1, N_INT_PER_DAY), axis=1) - np.min(fy_socs[yr].reshape(-1, N_INT_PER_DAY), axis=1)
            dr = a_u * fy_scale * float(np.sum(d_fy ** b_u))
            r_cum += dr
            dr31 = dr
            yr_gwh[yr] = S3_N_RACKS_FY[yr] * (r_cum * 1e-3) * (S3_I_RMS_FY[yr] ** 2) * 8760.0 / 1.0e9
    elif mode == "one_fact":
        tp_steps = [np.abs(np.diff(_extract_turning_points(s))) for s in socs]
        def obj_tp(b_arr):
            b = float(b_arr[0])
            if b < 0.3 or b > 5.0:
                return 1e12
            sv = np.array([ann_scale * 0.5 * float(np.sum(st ** b)) for st in tp_steps])
            a = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
            return float(np.sum((dr_mean - a * sv) ** 2))
        rt = minimize(obj_tp, [2.2], method="Nelder-Mead")
        b_u = float(rt.x[0])
        sv = np.array([ann_scale * 0.5 * float(np.sum(st ** b_u)) for st in tp_steps])
        a_u = float(np.dot(sv, dr_mean) / max(np.dot(sv, sv), 1e-12))
        r2_u = 1.0 - float(np.sum((dr_mean - a_u * sv) ** 2) / np.sum((dr_mean - np.mean(dr_mean)) ** 2))
        r_cum = S3_R0_MOHM
        yr_gwh = {}
        dr31 = 0.0
        for yr in YEARS:
            st_fy = np.abs(np.diff(_extract_turning_points(fy_socs[yr])))
            dr = a_u * fy_scale * 0.5 * float(np.sum(st_fy ** b_u))
            r_cum += dr
            dr31 = dr
            yr_gwh[yr] = S3_N_RACKS_FY[yr] * (r_cum * 1e-3) * (S3_I_RMS_FY[yr] ** 2) * 8760.0 / 1.0e9
    elif mode == "over":
        a_u, b_u, r2_u = a_g * 6.50, b_g, r2_g
        yr_gwh, dr31 = _score_bess_loss_rf(a_u, b_u, fy_rf)
    else:
        raise ValueError(mode)

    return {
        "yr": yr_gwh,
        "dr31": dr31,
        "alpha": a_u,
        "beta": b_u,
        "r2": r2_u,
        "r2_golden": r2_g,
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
    s1_vars = [fit_step1(world, m, c1) for m in ("golden", "v_double_exp", "v_em_branching", "v_feeder_fe", "v_map_l2", "v_exact_stat_constraint")]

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
    s3_vars = [fit_step3(world, m, c3) for m in ("golden", "v_rf_loglog", "v_rf_huber", "v_rf_3pt", "v_rf_3pt_loglog", "v_rf_2yr")]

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
        f_pred = 1.0 / ((1.0 - min(v1["eta"], 0.94)) ** 2)
        e1 = abs(f_pred - s1_g["fano_168"]) / max(s1_g["fano_168"], 1.0)
        e2 = abs(v2["slew_ms"] - world["truth"]["s2_slew"]) / world["truth"]["s2_slew"]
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
        fig_entry("S1_BranchingRatio_eta", "1", s1_g["eta"], pad12([v["eta"] for v in s1_vars]),
                  s1_h["eta"], s1_r["eta"], s1_1["eta"], s1_o["eta"], "S1", "s1_eta"),
        fig_entry("S1_Ecascade_FY2029_GWh", "1", s1_g["yr"]["FY2029"], pad12([v["yr"]["FY2029"] for v in s1_vars]),
                  s1_h["yr"]["FY2029"], s1_r["yr"]["FY2029"], s1_1["yr"]["FY2029"], s1_o["yr"]["FY2029"], "S1", "s1_fy29"),
        fig_entry("S1_Ecascade_FY2031_GWh", "1", s1_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s1_vars]),
                  s1_h["yr"]["FY2031"], s1_r["yr"]["FY2031"], s1_1["yr"]["FY2031"], s1_o["yr"]["FY2031"], "S1", "s1_fy31"),

        fig_entry("S2_SlewRate_MS_A2hr2", "2", s2_g["slew_ms"], pad12([v["slew_ms"] for v in s2_vars]),
                  s2_h["slew_ms"], s2_r["slew_ms"], s2_1["slew_ms"], s2_o["slew_ms"], "S2", "s2_slew"),
        fig_entry("S2_Eeddy_FY2030_GWh", "2", s2_g["yr"]["FY2030"], pad12([v["yr"]["FY2030"] for v in s2_vars]),
                  s2_h["yr"]["FY2030"], s2_r["yr"]["FY2030"], s2_1["yr"]["FY2030"], s2_o["yr"]["FY2030"], "S2", "s2_fy30"),
        fig_entry("S2_Eeddy_FY2031_GWh", "2", s2_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s2_vars]),
                  s2_h["yr"]["FY2031"], s2_r["yr"]["FY2031"], s2_1["yr"]["FY2031"], s2_o["yr"]["FY2031"], "S2", "s2_fy31"),

        fig_entry("S3_DeltaR_FY2031_mOhm", "3", s3_g["dr31"], pad12([v["dr31"] for v in s3_vars]),
                  s3_h["dr31"], s3_r["dr31"], s3_1["dr31"], s3_o["dr31"], "S3", "s3_dr31"),
        fig_entry("S3_Ebess_FY2030_GWh", "3", s3_g["yr"]["FY2030"], pad12([v["yr"]["FY2030"] for v in s3_vars]),
                  s3_h["yr"]["FY2030"], s3_r["yr"]["FY2030"], s3_1["yr"]["FY2030"], s3_o["yr"]["FY2030"], "S3", "s3_fy30"),
        fig_entry("S3_Ebess_FY2031_GWh", "3", s3_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s3_vars]),
                  s3_h["yr"]["FY2031"], s3_r["yr"]["FY2031"], s3_1["yr"]["FY2031"], s3_o["yr"]["FY2031"], "S3", "s3_fy31"),
    ]

    s1_one_figs = {f["id"]: (s1_1["eta"] if "eta" in f["id"] else s1_1["yr"]["FY2029"] if "2029" in f["id"] else s1_1["yr"]["FY2031"]) if f["step"] == "1" else f["golden"] for f in figures}
    s2_one_figs = {f["id"]: (s2_1["slew_ms"] if "Slew" in f["id"] else s2_1["yr"]["FY2030"] if "2030" in f["id"] else s2_1["yr"]["FY2031"]) if f["step"] == "2" else f["golden"] for f in figures}
    s3_one_figs = {f["id"]: (s3_1["dr31"] if "DeltaR" in f["id"] else s3_1["yr"]["FY2030"] if "2030" in f["id"] else s3_1["yr"]["FY2031"]) if f["step"] == "3" else f["golden"] for f in figures}

    spec = {
        "task": "ag_task14",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "MV feeder cascading fault energy loss under Hawkes branching amplification (GWh/yr)", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Frequency-dependent harmonic eddy-current loss from irregular SCADA telemetry (GWh/yr)", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Community BESS electrochemical ohmic loss from cycle-fatigue impedance growth (GWh/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "FY2029",
                "said_out_loud": "Timestamped MV feeder faults follow a self-exciting Hawkes branching cascade whose equilibrium rate scales through the geometric pole 1/(1 - eta * phi_y) rather than linearly or as a first-generation burst split",
                "steps_left": 4,
                "precedents": ["L129"],
                "sides": {"over": ulr_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": ulr_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "what",
                "opens": "FY2030",
                "said_out_loud": "Irregularly polled SCADA current telemetry contains narrowband inverter oscillations above the mean hourly Nyquist limit that uniform grid resampling, splines, and finite differences alias away; unfold them via non-uniform spectral estimation",
                "steps_left": 4,
                "precedents": ["L147"],
                "sides": {"over": ulr_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": ulr_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "unit",
                "opens": "FY2031",
                "said_out_loud": "Community BESS impedance growth follows a super-linear power law of non-local closed hysteresis loops rather than linear EFC throughput, daily max-min swings, or local peak-to-valley steps; extract cycles via ASTM E1049 rainflow counting",
                "steps_left": 4,
                "precedents": ["L135"],
                "sides": {"over": ulr_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": ulr_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite historical-archive structural check: Hawkes 168-hr Fano factor, unaliased irregular-poll slew power, and 48-rack EIS impedance R^2",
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
    cart_flips = sum(1 for u in all_combos if first_breach(u) != g_call or tuple(u[y] >= ULR_LINE_PCT for y in YEARS) != tuple(g_ulr[y] >= ULR_LINE_PCT for y in YEARS))

    return spec, world, {
        "g_ulr": g_ulr, "g_call": g_call, "cart_total": len(all_combos), "cart_flips": cart_flips,
        "s1": (s1_g, s1_h, s1_r, s1_1), "s2": (s2_g, s2_h, s2_r, s2_1), "s3": (s3_g, s3_h, s3_r, s3_1),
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
    print(f"=== ag_task14 v3 VIRGIN (Torrens Valley Energy Co-operative Ltd) seed={seed_arg} ===")
    print(f"First Reopener Year: {info['g_call']} | Cartesian flips: {info['cart_flips']}/{info['cart_total']}")
    for yr in YEARS:
        print(
            f"  {yr}: golden={info['g_ulr'][yr]:5.2f}% truth={world['truth']['ulr'][yr]:5.2f}% | "
            f"dropS1={spec['lattice']['S1'][yr]:5.2f}% dropS2={spec['lattice']['S2'][yr]:5.2f}% "
            f"dropS3={spec['lattice']['S3'][yr]:5.2f}% rig={spec['lattice']['S1+S2+S3'][yr]:5.2f}%"
        )
    print(f"Step 1 (Hawkes): eta={s1_g['eta']:.4f} (true {S1_ETA_TRUE}) fano168={s1_g['fano_168']:.2f} | E_cas={[round(s1_g['yr'][y],2) for y in YEARS]} | lin={[round(s1_r['yr'][y],2) for y in YEARS]} | 1gen={[round(s1_1['yr'][y],2) for y in YEARS]}")
    print(f"Step 2 (Lomb-Scargle): slew={s2_g['slew_ms']:.1f} (true {world['truth']['s2_slew']:.1f}) freqs={[round(f,3) for f in s2_g['freqs']]} | E_eddy={[round(s2_g['yr'][y],2) for y in YEARS]} | spline={[round(s2_r['yr'][y],2) for y in YEARS]} | fd={[round(s2_1['yr'][y],2) for y in YEARS]}")
    print(f"Step 3 (Rainflow): beta={s3_g['beta']:.3f} dr31={s3_g['dr31']:.2f} R2_rf={s3_g['r2']:.4f} R2_day={s3_r['r2']:.4f} R2_tp={s3_1['r2']:.4f} R2_efc={s3_h['r2']:.4f} | E_bess={[round(s3_g['yr'][y],2) for y in YEARS]} | day={[round(s3_r['yr'][y],2) for y in YEARS]} | tp={[round(s3_1['yr'][y],2) for y in YEARS]}")
    sys.exit(corelib.run(spec))
