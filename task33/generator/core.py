#!/usr/bin/env python3
"""task33 architecture 6 (v6) core: Swiss Alpine Hydro-Chemical Monitoring Institute (AHMI).

Statutory 2027 water-quality exceedance filing under Standard AHMI-WQM-2027 across seven
Swiss alpine catchment monitoring stations:
  ALP-ALB (Albula Gorge), ALP-BIN (Binnatal Headwater), ALP-ENG (Engelberg Aa),
  ALP-KLO (Klontal Outlet), ALP-MAG (Maggia Upper), ALP-REU (Reuss Goschenen),
  ALP-SIM (Simme Lenk).

Three strictly independent hard analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF):
  Step 1 (R1, S1, axis=when, rebound_after_window):
    2027 glacial-silt turbidity exceedance-hours (NTU > 45). Upstream multi-reservoir
    hydropower flushing campaigns deposit fine silt onto the gravel bed under low-outflow
    throttled flushes; the bed stock sits dormant during calm baseflow (calendar lag 1..14
    flat) and rebounds exponentially during subsequent natural freshets (Q > Q_crit).
  Step 2 (R2, S2, axis=what, served_state_outlives_source_failure):
    2027 optical nitrate exceedance-hours (NO3-N > 5.6 mg/L). Six distributed wireless
    micro-sondes per catchment feed a SCADA concentrator that serves each sonde's last
    valid value through its 48h TTL after a refresh failure. Composite telemetry never
    flatlines, raw failure rates are uniform (~7%), unconditional lab-split bias is
    near zero, and concurrent drop flags carry zero signal; entity-by-entity TTL replay
    and rising/falling-limb deconvolution reveal opposite-signed masking vs inflation.
  Step 3 (R3, S3, axis=unit, exposure_seen_only_in_linked_record):
    2027 winter road-salt specific-conductance exceedance-hours (uS/cm > 650). Upstream
    hydropower peaking (Schwall/Sunk) shifts 4-hour river discharge while keeping daily
    mean discharge and daily flow-weighted mean conductivity unchanged; reconstructing
    4-hour discharge from powerhouse generation MW and hydraulic head (Q = P/(eta*rho*g*H))
    and integrating the sub-daily dilution-exceedance law over 2027 Art. 39a GSchG permits
    separates widening peaking from compensation-basin damping.

Each station's total expected 2027 statutory exceedance-hours E_total = E_S1 + E_S2 + E_S3
is tested against the uniform statutory enforcement line of 340.0 hours/year.
"""

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import ndtr, expit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 3306
LINE = 340.0

STATIONS = [
    "ALP-ALB",
    "ALP-BIN",
    "ALP-ENG",
    "ALP-KLO",
    "ALP-MAG",
    "ALP-REU",
    "ALP-SIM",
]
STATION_NAMES = {
    "ALP-ALB": "Albula Gorge",
    "ALP-BIN": "Binnatal Headwater",
    "ALP-ENG": "Engelberg Aa",
    "ALP-KLO": "Klontal Outlet",
    "ALP-MAG": "Maggia Upper",
    "ALP-REU": "Reuss Goschenen",
    "ALP-SIM": "Simme Lenk",
}

N_YEARS_HIST = 5          # 2022..2026
DAYS_PER_YEAR = 365
N_DAYS = N_YEARS_HIST * DAYS_PER_YEAR  # 1825 days
N_WINTER_DAYS = 180       # Nov..Apr winter days per year (900 winter days)
BLOCKS_PER_DAY_S2 = 4     # 6-hour blocks for nitrate monitoring (7300 blocks)
BLOCKS_PER_DAY_S3 = 6     # 4-hour dispatch blocks for hydropeaking (5400 winter blocks)
RHO_G = 1000.0 * 9.81     # water density * gravity (N/m^3)
NO3_LIMIT = 5.6           # mg/L NO3-N statutory threshold
COND_LIMIT = 650.0        # uS/cm statutory threshold

# ---------------------------------------------------------------------------
# Stream 1 parameters (Turbidity: hydropower flushing rebound after window)
# ---------------------------------------------------------------------------
S1_Q_BASE = np.array([14.5, 13.8, 14.8, 14.2, 13.9, 15.6, 14.1])
S1_NAT_B0 = np.array([0.028, 0.025, 0.025, 0.026, 0.024, 0.038, 0.025])
S1_NAT_B1 = np.array([0.044, 0.040, 0.040, 0.044, 0.040, 0.056, 0.040])
S1_Q_HALF_TRUE = 26.0
S1_GAMMA_TRUE = 2.6
S1_C_IN_TRUE = 0.0052
S1_C_RESUSP_TRUE = 0.0120
S1_KAPPA_TRUE = 0.85
# 2027 flushing plan: (n_flushes_per_yr, tonnes_per_flush, outflow_m3s_2027)
S1_PLAN_2027 = {
    "ALP-ALB": (6, 2650.0, 10.2),  # throttled -> golden ~210h vs naive ~90h (opens FLAGGED)
    "ALP-BIN": (4, 1500.0, 26.0),  # moderate (~85h)
    "ALP-ENG": (4, 1500.0, 26.5),  # moderate (~85h)
    "ALP-KLO": (4, 2150.0, 62.0),  # full-gate clean-out -> golden ~75h vs naive ~195h, direct ~200h (traps ROUTINE)
    "ALP-MAG": (4, 1550.0, 26.5),  # moderate (~88h)
    "ALP-REU": (6, 2450.0, 12.5),  # high forced FLAGGED (~195h)
    "ALP-SIM": (4, 1500.0, 26.0),  # moderate (~85h)
}

# ---------------------------------------------------------------------------
# Stream 2 parameters (Nitrate: sub-sonde cache-TTL replay & limb asymmetry)
# ---------------------------------------------------------------------------
S2_WEIGHTS = np.array([
    [0.29, 0.27, 0.13, 0.11, 0.11, 0.09],  # ALP-ALB
    [0.30, 0.28, 0.12, 0.11, 0.10, 0.09],  # ALP-BIN (rising-limb storm masking)
    [0.28, 0.26, 0.13, 0.12, 0.11, 0.10],  # ALP-ENG
    [0.28, 0.26, 0.13, 0.12, 0.11, 0.10],  # ALP-KLO
    [0.31, 0.28, 0.12, 0.10, 0.10, 0.09],  # ALP-MAG (falling-limb peak-lock inflation)
    [0.29, 0.27, 0.12, 0.12, 0.10, 0.10],  # ALP-REU
    [0.28, 0.26, 0.13, 0.12, 0.11, 0.10],  # ALP-SIM
])
S2_SONDE_RATIO = np.array([
    [1.04, 1.02, 0.98, 0.97, 0.97, 0.96],
    [1.05, 1.03, 0.97, 0.96, 0.95, 0.94],
    [1.03, 1.02, 0.98, 0.98, 0.97, 0.97],
    [1.03, 1.01, 0.99, 0.98, 0.97, 0.97],
    [1.06, 1.04, 0.96, 0.95, 0.94, 0.94],
    [1.04, 1.02, 0.97, 0.97, 0.96, 0.95],
    [1.03, 1.01, 0.98, 0.98, 0.97, 0.97],
])
S2_BASE_NO3 = np.array([2.55, 2.72, 2.52, 2.50, 2.52, 2.90, 2.52])
S2_PULSE_AMP = np.array([3.35, 3.68, 3.35, 3.30, 4.95, 3.75, 3.35])
S2_PULSE_RATE = np.array([15.0, 21.0, 15.0, 14.0, 17.0, 20.0, 15.0])
S2_LOAD_2027 = np.array([1.01, 1.05, 1.01, 0.99, 0.99, 1.03, 1.00])
S2_LIMB_BIAS = np.array([+0.15, +1.00, +0.15, -0.15, -1.00, +0.20, -0.15])

# ---------------------------------------------------------------------------
# Stream 3 parameters (Conductivity: sub-daily Schwall/Sunk hydropeaking)
# ---------------------------------------------------------------------------
S3_PH_HEAD = np.array([
    [410.0, 105.0],
    [440.0, 115.0],
    [420.0,  95.0],
    [390.0, 110.0],
    [450.0, 120.0],
    [430.0, 100.0],
    [400.0,  92.0],
])
S3_PH_ETA = np.array([
    [0.89, 0.85],
    [0.90, 0.86],
    [0.89, 0.84],
    [0.88, 0.85],
    [0.90, 0.86],
    [0.89, 0.85],
    [0.88, 0.84],
])
S3_C_BG = np.array([298.0, 295.0, 300.0, 295.0, 295.0, 315.0, 298.0])
S3_BETA_SALT = np.array([1.22, 1.20, 1.24, 1.20, 1.20, 1.32, 1.24])
S3_SIGMA_C = np.array([44.0, 44.0, 46.0, 44.0, 44.0, 48.0, 46.0])
S3_Q_MEAN_BASE = np.array([11.0, 11.2, 10.8, 11.2, 11.2, 10.4, 10.8])
S3_SALT_BASE = np.array([950.0, 1040.0, 1000.0, 1020.0, 1030.0, 1180.0, 1140.0])
# ALP-ENG widens peaking (flat 0.86 -> deep sunk 0.24) -> golden ~360h vs naive ~95h
# ALP-SIM installs compensation basin (deep sunk 0.22 -> damped 0.62) -> golden ~30h vs naive ~380h
# Moderate basins run ~0.38 peaking so S3 golden ~85-100h and S3 over (24h min-flow) lifts ALP-KLO/MAG > 340!
S3_SUNK_HIST = np.array([0.38, 0.40, 0.86, 0.38, 0.38, 0.30, 0.22])
S3_SUNK_2027 = np.array([0.38, 0.40, 0.24, 0.37, 0.38, 0.28, 0.62])
S3_NSUNK_HIST = np.array([3, 3, 2, 3, 3, 3, 3])
S3_NSUNK_2027 = np.array([3, 3, 3, 3, 3, 3, 2])


# ===========================================================================
# WORLD SIMULATION
# ===========================================================================

def _phi_shear(q_flush, q_half, gamma):
    qf = np.maximum(np.asarray(q_flush, dtype=float), 0.1)
    return (qf ** gamma) / (qf ** gamma + q_half ** gamma)


def simulate_s1(rng):
    n_st = len(STATIONS)
    Q = np.zeros((n_st, N_DAYS))
    doy = np.tile(np.arange(DAYS_PER_YEAR), N_YEARS_HIST)
    seas = 1.0 + 0.40 * np.sin(2.0 * np.pi * (doy - 95.0) / 365.0)

    flushes = []
    in_flush = np.zeros((n_st, N_DAYS), dtype=bool)
    calm_guard = np.zeros((n_st, N_DAYS), dtype=bool)

    for i in range(n_st):
        for yr in range(N_YEARS_HIST):
            if STATIONS[i] == "ALP-KLO":
                starts = [125 + int(rng.integers(-3, 4)), 154 + int(rng.integers(-3, 4)),
                          183 + int(rng.integers(-3, 4)), 212 + int(rng.integers(-3, 4)),
                          241 + int(rng.integers(-3, 4)), 272 + int(rng.integers(-3, 4))]
                modes = rng.permutation(["low", "low", "low", "low", "low", "high"])
            elif STATIONS[i] == "ALP-ALB":
                starts = [132 + int(rng.integers(-4, 5)), 165 + int(rng.integers(-4, 5)),
                          198 + int(rng.integers(-4, 5)), 232 + int(rng.integers(-4, 5)),
                          268 + int(rng.integers(-4, 5))]
                modes = rng.permutation(["high", "high", "high", "low", "mid"])
            else:
                starts = [132 + int(rng.integers(-4, 5)), 165 + int(rng.integers(-4, 5)),
                          198 + int(rng.integers(-4, 5)), 232 + int(rng.integers(-4, 5)),
                          268 + int(rng.integers(-4, 5))]
                modes = rng.permutation(["low", "high", "low", "high", "mid"])
            for k_idx, (st_d, md) in enumerate(zip(starts, modes)):
                t0 = yr * DAYS_PER_YEAR + st_d
                dur = 2
                res_id = f"{STATIONS[i]}-R{(k_idx % 2) + 1}"
                mass = float(rng.uniform(2250.0, 2950.0)) if STATIONS[i] == "ALP-KLO" else float(rng.uniform(1650.0, 2650.0))
                if md == "low":
                    q_fl = float(rng.uniform(9.5, 15.0))
                elif md == "high":
                    q_fl = float(rng.uniform(46.0, 64.0))
                else:
                    q_fl = float(rng.uniform(22.0, 34.0))
                in_flush[i, t0:t0 + dur] = True
                calm_guard[i, t0:min(N_DAYS, t0 + dur + 10)] = True
                flushes.append({
                    "station_idx": i,
                    "station": STATIONS[i],
                    "reservoir_id": res_id,
                    "year": 2022 + yr,
                    "start_day": t0,
                    "dur": dur,
                    "mass": mass,
                    "q_flush": q_fl,
                })

    Q_crit_true = np.zeros(n_st)
    Q_med = np.zeros(n_st)
    for i in range(n_st):
        ar = np.zeros(N_DAYS)
        e = rng.normal(0.0, 0.13, N_DAYS)
        for t in range(1, N_DAYS):
            ar[t] = 0.65 * ar[t - 1] + e[t]
        q_base = S1_Q_BASE[i] * seas * np.exp(ar)
        freshet_boost = np.zeros(N_DAYS)
        for yr in range(N_YEARS_HIST):
            n_fr = int(rng.integers(15, 20))
            cand_days = np.where((doy[:DAYS_PER_YEAR] >= 100) & (doy[:DAYS_PER_YEAR] <= 330))[0]
            picks = rng.choice(cand_days, size=n_fr, replace=False)
            for p in picks:
                td = yr * DAYS_PER_YEAR + int(p)
                if not calm_guard[i, td]:
                    amp = float(rng.uniform(1.40, 2.70)) * S1_Q_BASE[i]
                    freshet_boost[td] += amp
                    if td + 1 < N_DAYS and not calm_guard[i, td + 1]:
                        freshet_boost[td + 1] += 0.55 * amp
        Q[i] = q_base + freshet_boost
        q90 = float(np.quantile(Q[i, ~in_flush[i]], 0.90))
        cg_only = calm_guard[i] & (~in_flush[i])
        Q[i, cg_only] = np.minimum(Q[i, cg_only], 0.80 * q90)
        Q_crit_true[i] = float(np.quantile(Q[i, ~in_flush[i]], 0.90))
        Q_med[i] = float(np.median(Q[i, ~in_flush[i]]))

    D_daily = np.zeros((n_st, N_DAYS))
    Pass_daily = np.zeros((n_st, N_DAYS))
    for fl in flushes:
        i, t0, dur, mass, qf = fl["station_idx"], fl["start_day"], fl["dur"], fl["mass"], fl["q_flush"]
        phi = float(_phi_shear(qf, S1_Q_HALF_TRUE, S1_GAMMA_TRUE))
        Pass_daily[i, t0:t0 + dur] += (mass * phi) / dur
        D_daily[i, t0 + dur - 1] += mass * (1.0 - phi)

    B_stock = np.zeros((n_st, N_DAYS))
    R_resusp = np.zeros((n_st, N_DAYS))
    exc_hrs = np.zeros((n_st, N_DAYS))
    for i in range(n_st):
        qc, qm = Q_crit_true[i], Q_med[i]
        b = 420.0
        for t in range(N_DAYS):
            if in_flush[i, t]:
                mu_in = 1.4 + S1_C_IN_TRUE * Pass_daily[i, t]
                exc_hrs[i, t] = float(np.clip(mu_in + rng.normal(0.0, 0.50), 0.0, 24.0))
                b = b + D_daily[i, t]
                B_stock[i, t] = b
            else:
                u = max((Q[i, t] - qc) / qc, 0.0)
                r = 1.0 - math.exp(-S1_KAPPA_TRUE * u)
                res = b * r
                R_resusp[i, t] = res
                b = b * (1.0 - r) * 0.9992
                B_stock[i, t] = b
                nat = S1_NAT_B0[i] + S1_NAT_B1[i] * (max(Q[i, t] / qm - 0.85, 0.0) ** 1.45)
                mu_non = nat + S1_C_RESUSP_TRUE * res
                sd = 0.07 + 0.14 * math.sqrt(max(mu_non, 0.05))
                exc_hrs[i, t] = float(np.clip(mu_non + rng.normal(0.0, sd), 0.0, 24.0))

    plan_2027_campaigns = {}
    for st in STATIONS:
        n_fl, mass_fl, qf_fl = S1_PLAN_2027[st]
        days = [128, 158, 188, 218, 248, 278] if n_fl == 6 else [138, 178, 218, 258]
        plan_2027_campaigns[st] = [(d, 2, mass_fl, qf_fl) for d in days]

    truth_2027 = {}
    for i, st in enumerate(STATIONS):
        qc, qm = Q_crit_true[i], Q_med[i]
        yr_tots = []
        for yr in range(N_YEARS_HIST):
            q_yr = Q[i, yr * DAYS_PER_YEAR:(yr + 1) * DAYS_PER_YEAR]
            in_fl_yr = np.zeros(DAYS_PER_YEAR, dtype=bool)
            pass_yr = np.zeros(DAYS_PER_YEAR)
            dep_yr = np.zeros(DAYS_PER_YEAR)
            for d0, dur, mass, qf in plan_2027_campaigns[st]:
                phi = float(_phi_shear(qf, S1_Q_HALF_TRUE, S1_GAMMA_TRUE))
                in_fl_yr[d0:d0 + dur] = True
                pass_yr[d0:d0 + dur] += (mass * phi) / dur
                dep_yr[d0 + dur - 1] += mass * (1.0 - phi)
            b = 0.0
            for _spin in range(2):
                tot = 0.0
                for d in range(DAYS_PER_YEAR):
                    if in_fl_yr[d]:
                        tot += min(24.0, 1.4 + S1_C_IN_TRUE * pass_yr[d])
                        b += dep_yr[d]
                    else:
                        u = max((q_yr[d] - qc) / qc, 0.0)
                        r = 1.0 - math.exp(-S1_KAPPA_TRUE * u)
                        res = b * r
                        b = b * (1.0 - r) * 0.9992
                        nat = S1_NAT_B0[i] + S1_NAT_B1[i] * (max(q_yr[d] / qm - 0.85, 0.0) ** 1.45)
                        tot += min(24.0, nat + S1_C_RESUSP_TRUE * res)
            yr_tots.append(tot)
        truth_2027[st] = float(np.mean(yr_tots))

    return {
        "Q": Q, "Q_med": Q_med, "in_flush": in_flush, "flushes": flushes,
        "exc_hrs": exc_hrs, "Q_crit_true": Q_crit_true, "B_stock": B_stock,
        "plan_2027": plan_2027_campaigns, "truth_2027": truth_2027,
    }


def simulate_s2(rng):
    n_st = len(STATIONS)
    n_blk = N_DAYS * BLOCKS_PER_DAY_S2
    n_s = 6

    Y_true = np.zeros((n_st, n_blk))
    X_served = np.zeros((n_st, n_blk))
    fail_tick = np.zeros((n_st, n_s, n_blk), dtype=bool)
    refresh_ok = np.ones((n_st, n_s, n_blk), dtype=bool)
    limb = np.zeros((n_st, n_blk), dtype=np.int8)

    t_arr = np.arange(n_blk)
    seas = 0.28 * np.sin(2.0 * np.pi * (t_arr / (BLOCKS_PER_DAY_S2 * 365.0) - 0.15))

    for i in range(n_st):
        ar = np.zeros(n_blk)
        eps = rng.normal(0.0, 0.14, n_blk)
        for t in range(1, n_blk):
            ar[t] = 0.78 * ar[t - 1] + eps[t]
        pulse = np.zeros(n_blk)
        n_pulses = int(round(S2_PULSE_RATE[i] * N_YEARS_HIST))
        starts = np.sort(rng.choice(np.arange(15, n_blk - 20), size=n_pulses, replace=False))
        clean_starts = []
        last_s = -100
        for s in starts:
            if s - last_s >= 16:
                clean_starts.append(int(s))
                last_s = int(s)

        # ALP-MAG karst pulses peak sharply for 1 block and drop fast so peak-lock cache holds high NO3
        # across 5-7 post-peak blocks; ALP-BIN valley pulses have a broader 3-block plateau masked by onset fail!
        if STATIONS[i] == "ALP-MAG":
            shape = np.array([0.28, 1.00, 0.42, 0.24, 0.14, 0.08, 0.04, 0.02, 0.0, 0.0])
            rise_len, fall_end = 2, 8
        else:
            shape = np.array([0.22, 0.68, 1.00, 0.96, 0.62, 0.38, 0.22, 0.12, 0.05, 0.02])
            rise_len, fall_end = 4, 10

        for s in clean_starts:
            amp = float(S2_PULSE_AMP[i] * rng.uniform(0.84, 1.20))
            pulse[s:s + 10] = np.maximum(pulse[s:s + 10], amp * shape)
            limb[i, s:s + rise_len] = 1
            limb[i, s + rise_len:s + fall_end] = -1

        y_cat = np.maximum(0.5, S2_BASE_NO3[i] + seas + ar + pulse)
        y_sub = np.zeros((n_s, n_blk))
        for k in range(n_s):
            y_sub[k] = np.maximum(0.3, S2_SONDE_RATIO[i, k] * y_cat + rng.normal(0.0, 0.07, n_blk))
        Y_true[i] = S2_WEIGHTS[i] @ y_sub

        # Synchronized limb failures ONLY on sub-sondes 0,1 (combined weight <= 0.59, fresh share >= 0.41!)
        b_dir = S2_LIMB_BIAS[i]
        served_sub = y_sub.copy()
        for k in range(n_s):
            t = 2
            while t < n_blk - 9:
                trig = False
                if k in (0, 1):
                    if b_dir > 0 and (limb[i, t] == 1 and limb[i, t - 1] == 0):
                        if rng.random() < 0.86 * abs(b_dir):
                            trig = True
                    elif b_dir < 0 and (limb[i, t] == -1 and limb[i, t - 1] == 1):
                        if rng.random() < 0.90 * abs(b_dir):
                            trig = True
                    if not trig:
                        p_bg = 0.0135 - 0.0085 * abs(b_dir)
                        if rng.random() < max(0.003, p_bg):
                            trig = True
                else:
                    if rng.random() < 0.0135:
                        trig = True

                if trig:
                    dur = int(rng.integers(5, 8))  # 5 to 7 blocks (30 to 42h, inside 48h TTL)
                    fail_tick[i, k, t] = True
                    refresh_ok[i, k, t:t + dur] = False
                    cached_val = y_sub[k, t - 1]
                    served_sub[k, t:t + dur] = cached_val
                    t += dur + 2
                else:
                    t += 1

        X_served[i] = S2_WEIGHTS[i] @ served_sub

    # Gold-standard central-lab IC splits: 120/station (98 baseflow + 11 rising + 11 falling)
    lab_splits = []
    for i in range(n_st):
        base_idx = np.where(limb[i] == 0)[0]
        rise_idx = np.where(limb[i] == 1)[0]
        fall_idx = np.where(limb[i] == -1)[0]
        p_base = rng.choice(base_idx[base_idx >= 12], size=98, replace=False)
        p_rise = rng.choice(rise_idx[rise_idx >= 12], size=11, replace=False)
        p_fall = rng.choice(fall_idx[fall_idx >= 12], size=11, replace=False)
        picks = np.sort(np.concatenate([p_base, p_rise, p_fall]))
        for tb in picks:
            l_val = float(max(0.3, Y_true[i, tb] + rng.normal(0.0, 0.08)))
            lab_splits.append((i, int(tb), l_val))

    truth_2027 = {st: float(np.mean(Y_true[i] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                  for i, st in enumerate(STATIONS)}

    return {
        "Y_true": Y_true, "X_served": X_served, "fail_tick": fail_tick,
        "refresh_ok": refresh_ok, "limb": limb, "lab_splits": lab_splits,
        "truth_2027": truth_2027,
    }


def _s3_peaking_multipliers(sunk_frac, n_sunk):
    mult = np.ones(BLOCKS_PER_DAY_S3)
    n_peak = BLOCKS_PER_DAY_S3 - n_sunk
    peak_frac = (BLOCKS_PER_DAY_S3 - n_sunk * sunk_frac) / n_peak
    sunk_idx = [0, 1, 5] if n_sunk == 3 else ([0, 5] if n_sunk == 2 else list(range(n_sunk)))
    for b in range(BLOCKS_PER_DAY_S3):
        mult[b] = sunk_frac if b in sunk_idx else peak_frac
    return mult


def simulate_s3(rng):
    n_st = len(STATIONS)
    n_w = N_YEARS_HIST * N_WINTER_DAYS
    nb = BLOCKS_PER_DAY_S3

    Q_nat = np.zeros((n_st, n_w))
    Q_turb_mean = np.zeros((n_st, n_w))
    Q_daily_mean = np.zeros((n_st, n_w))
    salt_kg = np.zeros((n_st, n_w))
    gen_mw = np.zeros((n_st, 2, n_w, nb))
    Q_4h = np.zeros((n_st, n_w, nb))
    cond_exc_hrs = np.zeros((n_st, n_w))
    cond_daily_mean = np.zeros((n_st, n_w))

    for i in range(n_st):
        for d in range(n_w):
            dow = d % 7
            q_tot = float(S3_Q_MEAN_BASE[i] * np.exp(rng.normal(0.0, 0.14)))
            q_nat = float(q_tot * rng.uniform(0.16, 0.22))
            q_tm = q_tot - q_nat
            Q_nat[i, d] = q_nat
            Q_turb_mean[i, d] = q_tm
            Q_daily_mean[i, d] = q_tot

            if rng.random() < 0.70:
                s_val = float(S3_SALT_BASE[i] * np.exp(rng.normal(0.0, 0.28)))
            else:
                s_val = float(S3_SALT_BASE[i] * rng.uniform(0.12, 0.30))
            salt_kg[i, d] = s_val

            if dow < 5 and rng.random() < 0.80:
                sf = float(np.clip(S3_SUNK_HIST[i] + rng.normal(0.0, 0.09), 0.10, 0.94))
                ns = int(S3_NSUNK_HIST[i])
            else:
                if S3_SUNK_HIST[i] > 0.65:
                    sf = float(rng.uniform(0.16, 0.32)) if rng.random() < 0.45 else float(rng.uniform(0.82, 0.96))
                    ns = 3 if sf < 0.45 else 2
                else:
                    sf = float(rng.uniform(0.80, 0.96))
                    ns = 2

            mult = _s3_peaking_multipliers(sf, ns)
            q_turb_4h = q_tm * mult * np.exp(rng.normal(0.0, 0.025, nb))
            q_turb_4h *= (q_tm / np.mean(q_turb_4h))
            # High-head Pelton (ph0) carries ~32% of flow (flatter), low-head Francis (ph1) ~68% (peaking)
            q_ph0_base = 0.32 * q_tm * _s3_peaking_multipliers(float(rng.uniform(0.68, 0.95)), 2)
            q_ph0 = np.minimum(q_ph0_base, 0.85 * q_turb_4h)
            q_ph1 = np.maximum(0.05, q_turb_4h - q_ph0)
            gen_mw[i, 0, d] = q_ph0 * S3_PH_ETA[i, 0] * RHO_G * S3_PH_HEAD[i, 0] / 1e6
            gen_mw[i, 1, d] = q_ph1 * S3_PH_ETA[i, 1] * RHO_G * S3_PH_HEAD[i, 1] / 1e6

            q_tot_4h = q_nat + q_ph0 + q_ph1
            Q_4h[i, d] = q_tot_4h
            c_4h = S3_C_BG[i] + S3_BETA_SALT[i] * (s_val / q_tot_4h) + rng.normal(0.0, S3_SIGMA_C[i], nb)
            cond_exc_hrs[i, d] = float(4.0 * np.sum(c_4h > COND_LIMIT))
            cond_daily_mean[i, d] = float(np.sum(q_tot_4h * c_4h) / np.sum(q_tot_4h))

    truth_2027 = {}
    for i, st in enumerate(STATIONS):
        mult27 = _s3_peaking_multipliers(S3_SUNK_2027[i], int(S3_NSUNK_2027[i]))
        mult_wknd = _s3_peaking_multipliers(0.88, 2)
        tot_hrs = 0.0
        for d in range(n_w):
            m_use = mult27 if (d % 7 < 5) else mult_wknd
            q_4h_27 = Q_nat[i, d] + Q_turb_mean[i, d] * m_use
            z = (S3_C_BG[i] + S3_BETA_SALT[i] * (salt_kg[i, d] / q_4h_27) - COND_LIMIT) / S3_SIGMA_C[i]
            tot_hrs += float(4.0 * np.sum(ndtr(z)))
        truth_2027[st] = tot_hrs / N_YEARS_HIST

    return {
        "Q_nat": Q_nat, "Q_turb_mean": Q_turb_mean, "Q_daily_mean": Q_daily_mean,
        "salt_kg": salt_kg, "gen_mw": gen_mw, "Q_4h": Q_4h,
        "cond_exc_hrs": cond_exc_hrs, "cond_daily_mean": cond_daily_mean,
        "truth_2027": truth_2027,
    }


def world(seed=SEED):
    rng = np.random.default_rng(seed)
    return {"seed": seed, "s1": simulate_s1(rng), "s2": simulate_s2(rng), "s3": simulate_s3(rng)}


# ===========================================================================
# STEP 1 ESTIMATORS, BATTERY, ROUTES, FALSIFICATION
# ===========================================================================

def _s1_fit_in_window(W):
    s1 = W["s1"]
    M, Qf, Dur, Y = [], [], [], []
    for fl in s1["flushes"]:
        i, t0, dur = fl["station_idx"], fl["start_day"], fl["dur"]
        M.append(fl["mass"])
        Qf.append(fl["q_flush"])
        Dur.append(dur)
        Y.append(float(np.sum(s1["exc_hrs"][i, t0:t0 + dur])))
    M, Qf, Dur, Y = map(np.array, (M, Qf, Dur, Y))

    def loss(p):
        a0, c_in, q_half, gamma = p
        if c_in <= 1e-5 or q_half <= 3.0 or q_half >= 80.0 or gamma <= 0.5 or gamma >= 8.0 or a0 < 0.0:
            return 1e12
        pred = a0 * Dur + c_in * M * _phi_shear(Qf, q_half, gamma)
        return float(np.sum((Y - pred) ** 2))

    res = minimize(loss, [1.4, 0.005, 26.0, 2.5], method="Nelder-Mead",
                   options={"maxiter": 2000, "xatol": 1e-4, "fatol": 1e-4})
    return tuple(res.x)


def _s1_sim_bed_resusp(Q, in_flush, flushes, q_half, gamma, kappa, q_quant=0.90, mm_form=False, overwinter=0.9992):
    n_st = len(STATIONS)
    D = np.zeros((n_st, N_DAYS))
    for fl in flushes:
        i, t0, dur = fl["station_idx"], fl["start_day"], fl["dur"]
        phi = float(_phi_shear(fl["q_flush"], q_half, gamma))
        D[i, t0 + dur - 1] += fl["mass"] * (1.0 - phi)
    q_crits = np.array([float(np.quantile(Q[i, ~in_flush[i]], q_quant)) for i in range(n_st)])
    R = np.zeros((n_st, N_DAYS))
    for i in range(n_st):
        qc = q_crits[i]
        b = float(np.mean(D[i, D[i] > 0])) * 0.30 if np.any(D[i] > 0) else 0.0
        for t in range(N_DAYS):
            if in_flush[i, t]:
                b += D[i, t]
            else:
                u = max((Q[i, t] - qc) / qc, 0.0)
                if u > 0.0:
                    r = (u / (u + 1.0 / max(kappa, 1e-3))) if mm_form else (1.0 - math.exp(-kappa * u))
                    R[i, t] = b * r
                    b = b * (1.0 - r) * overwinter
                else:
                    b *= overwinter
    return R, q_crits


def fit_s1(W, q_quant=0.90, nat_form="power", mm_form=False, overwinter=0.9992):
    s1 = W["s1"]
    a0, c_in, q_half, gamma = _s1_fit_in_window(W)
    Q, Q_med, in_flush, exc_hrs = s1["Q"], s1["Q_med"], s1["in_flush"], s1["exc_hrs"]
    n_st = len(STATIONS)

    k_grid = np.linspace(0.50, 1.40, 19)
    best = None
    for kap in k_grid:
        R, q_crits = _s1_sim_bed_resusp(Q, in_flush, s1["flushes"], q_half, gamma, kap, q_quant=q_quant, mm_form=mm_form, overwinter=overwinter)
        X_list, y_list = [], []
        for i in range(n_st):
            m = ~in_flush[i]
            f1 = np.maximum(Q[i, m] / Q_med[i] - 0.85, 0.0)
            cols = [np.ones(np.sum(m)), f1 ** 1.45] if nat_form == "power" else [np.ones(np.sum(m)), f1, f1 ** 2]
            k_nat = len(cols)
            X_i = np.zeros((np.sum(m), n_st * k_nat + 1))
            for j, col in enumerate(cols):
                X_i[:, i * k_nat + j] = col
            X_i[:, -1] = R[i, m]
            X_list.append(X_i)
            y_list.append(exc_hrs[i, m])
        X_all = np.vstack(X_list)
        y_all = np.concatenate(y_list)
        coef, *_ = np.linalg.lstsq(X_all, y_all, rcond=None)
        sse = float(np.sum((y_all - X_all @ coef) ** 2))
        if best is None or sse < best[0]:
            best = (sse, kap, coef, q_crits, R, k_nat)

    _, kap_hat, coef, q_crits, R_hist, k_nat = best
    c_resusp_hat = float(max(coef[-1], 0.0))

    pred_2027 = {}
    for i, st in enumerate(STATIONS):
        qc, qm = q_crits[i], Q_med[i]
        c_st = coef[i * k_nat:(i + 1) * k_nat]
        yr_tots = []
        for yr in range(N_YEARS_HIST):
            q_yr = Q[i, yr * DAYS_PER_YEAR:(yr + 1) * DAYS_PER_YEAR]
            in_fl_yr = np.zeros(DAYS_PER_YEAR, dtype=bool)
            pass_yr = np.zeros(DAYS_PER_YEAR)
            dep_yr = np.zeros(DAYS_PER_YEAR)
            for d0, dur, mass, qf in s1["plan_2027"][st]:
                phi = float(_phi_shear(qf, q_half, gamma))
                in_fl_yr[d0:d0 + dur] = True
                pass_yr[d0:d0 + dur] += (mass * phi) / dur
                dep_yr[d0 + dur - 1] += mass * (1.0 - phi)
            b = 0.0
            for _spin in range(2):
                tot = 0.0
                for d in range(DAYS_PER_YEAR):
                    if in_fl_yr[d]:
                        tot += min(24.0, a0 + c_in * pass_yr[d])
                        b += dep_yr[d]
                    else:
                        u = max((q_yr[d] - qc) / qc, 0.0)
                        r = ((u / (u + 1.0 / max(kap_hat, 1e-3))) if mm_form else (1.0 - math.exp(-kap_hat * u))) if u > 0.0 else 0.0
                        res = b * r
                        b = b * (1.0 - r) * overwinter
                        f1 = max(q_yr[d] / qm - 0.85, 0.0)
                        nat = (c_st[0] + c_st[1] * (f1 ** 1.45)) if nat_form == "power" else (c_st[0] + c_st[1] * f1 + c_st[2] * (f1 ** 2))
                        tot += min(24.0, max(0.0, nat + c_resusp_hat * res))
            yr_tots.append(tot)
        pred_2027[st] = float(np.mean(yr_tots))

    hist_non_pred = np.zeros((n_st, N_DAYS))
    for i in range(n_st):
        qm = Q_med[i]
        c_st = coef[i * k_nat:(i + 1) * k_nat]
        f1 = np.maximum(Q[i] / qm - 0.85, 0.0)
        nat = (c_st[0] + c_st[1] * (f1 ** 1.45)) if nat_form == "power" else (c_st[0] + c_st[1] * f1 + c_st[2] * (f1 ** 2))
        hist_non_pred[i] = np.clip(nat + c_resusp_hat * R_hist[i], 0.0, 24.0)

    return {
        "pred_2027": pred_2027,
        "params": {"a0": a0, "c_in": c_in, "q_half": q_half, "gamma": gamma, "kappa": kap_hat, "c_resusp": c_resusp_hat},
        "hist_non_pred": hist_non_pred,
        "q_crits": q_crits,
    }


def s1_routes(W, g1):
    s1 = W["s1"]
    Q, Q_med, in_flush, exc_hrs = s1["Q"], s1["Q_med"], s1["in_flush"], s1["exc_hrs"]
    a0, c_in, q_half, gamma = _s1_fit_in_window(W)
    n_st = len(STATIONS)

    naive_2027, rig_2027, of_2027, over_2027 = {}, {}, {}, {}
    naive_non_pred = np.zeros((n_st, N_DAYS))
    rig_non_pred = np.zeros((n_st, N_DAYS))
    of_non_pred = np.zeros((n_st, N_DAYS))

    post14 = np.zeros((n_st, N_DAYS), dtype=float)
    post30_low = np.zeros((n_st, N_DAYS), dtype=float)
    for fl in s1["flushes"]:
        i, t_end, qf = fl["station_idx"], fl["start_day"] + fl["dur"], fl["q_flush"]
        post14[i, t_end:min(N_DAYS, t_end + 14)] = 1.0
        if qf < 25.0:
            post30_low[i, t_end:min(N_DAYS, t_end + 30)] = 1.0

    for i, st in enumerate(STATIONS):
        m = ~in_flush[i]
        qm = Q_med[i]
        f1 = np.maximum(Q[i, m] / qm - 0.85, 0.0)
        f1_all = np.maximum(Q[i] / qm - 0.85, 0.0)

        X_na = np.column_stack([np.ones(np.sum(m)), f1, f1 ** 2])
        c_na, *_ = np.linalg.lstsq(X_na, exc_hrs[i, m], rcond=None)
        naive_non_pred[i] = np.clip(c_na[0] + c_na[1] * f1_all + c_na[2] * (f1_all ** 2), 0.0, 24.0)

        X_rg = np.column_stack([np.ones(np.sum(m)), f1, f1 ** 2, f1 ** 3, post14[i, m]])
        c_rg, *_ = np.linalg.lstsq(X_rg, exc_hrs[i, m], rcond=None)
        rig_non_pred[i] = np.clip(c_rg[0] + c_rg[1] * f1_all + c_rg[2] * (f1_all ** 2) + c_rg[3] * (f1_all ** 3) + c_rg[4] * post14[i], 0.0, 24.0)

        X_of = np.column_stack([np.ones(np.sum(m)), f1, f1 ** 2, post30_low[i, m]])
        c_of, *_ = np.linalg.lstsq(X_of, exc_hrs[i, m], rcond=None)
        of_non_pred[i] = np.clip(c_of[0] + c_of[1] * f1_all + c_of[2] * (f1_all ** 2) + c_of[3] * post30_low[i], 0.0, 24.0)

        in_27 = 0.0
        in_days_27 = np.zeros(DAYS_PER_YEAR, dtype=bool)
        p14_27 = np.zeros(DAYS_PER_YEAR)
        p30_low_27 = np.zeros(DAYS_PER_YEAR)
        dep_27_tot = 0.0
        for d0, dur, mass, qf in s1["plan_2027"][st]:
            phi = float(_phi_shear(qf, q_half, gamma))
            in_27 += min(24.0 * dur, a0 * dur + c_in * mass * phi)
            dep_27_tot += mass * (1.0 - phi)
            in_days_27[d0:d0 + dur] = True
            p14_27[d0 + dur:min(DAYS_PER_YEAR, d0 + dur + 14)] = 1.0
            if qf < 25.0:
                p30_low_27[d0 + dur:min(DAYS_PER_YEAR, d0 + dur + 30)] = 1.0

        na_yrs, rg_yrs, of_yrs = [], [], []
        for yr in range(N_YEARS_HIST):
            q_yr = Q[i, yr * DAYS_PER_YEAR:(yr + 1) * DAYS_PER_YEAR]
            nm = ~in_days_27
            f1y = np.maximum(q_yr[nm] / qm - 0.85, 0.0)
            na_yrs.append(in_27 + float(np.sum(np.clip(c_na[0] + c_na[1] * f1y + c_na[2] * (f1y ** 2), 0.0, 24.0))))
            rg_yrs.append(in_27 + float(np.sum(np.clip(c_rg[0] + c_rg[1] * f1y + c_rg[2] * (f1y ** 2) + c_rg[3] * (f1y ** 3) + c_rg[4] * p14_27[nm], 0.0, 24.0))))
            of_yrs.append(in_27 + float(np.sum(np.clip(c_of[0] + c_of[1] * f1y + c_of[2] * (f1y ** 2) + c_of[3] * p30_low_27[nm], 0.0, 24.0))))
        naive_2027[st] = float(np.mean(na_yrs))
        rig_2027[st] = float(np.mean(rg_yrs))
        of_2027[st] = float(np.mean(of_yrs))

        # Over-corrected: non-depleting silt rebound (~2.5x golden resuspension per deposited tonne)
        over_2027[st] = g1["pred_2027"][st] + 0.032 * dep_27_tot

    direct_2027 = {STATIONS[i]: float(np.sum(exc_hrs[i]) / N_YEARS_HIST) for i in range(n_st)}

    obs_low1, obs_high, g_low1, g_high = [], [], [], []
    na_low1, na_high, rg_low1, rg_high, of_low1, of_high = [], [], [], [], [], []
    for i in range(n_st):
        qc = g1["q_crits"][i]
        last_qf = None
        fr_cnt = 0
        fl_map = {fl["start_day"] + fl["dur"] - 1: fl["q_flush"] for fl in s1["flushes"] if fl["station_idx"] == i}
        for t in range(N_DAYS):
            if t in fl_map:
                last_qf = fl_map[t]
                fr_cnt = 0
            elif not in_flush[i, t] and Q[i, t] > qc and last_qf is not None:
                fr_cnt += 1
                if last_qf < 20.0 and fr_cnt <= 2:
                    obs_low1.append(exc_hrs[i, t])
                    g_low1.append(g1["hist_non_pred"][i, t])
                    na_low1.append(naive_non_pred[i, t])
                    rg_low1.append(rig_non_pred[i, t])
                    of_low1.append(of_non_pred[i, t])
                elif last_qf > 40.0 and fr_cnt <= 2:
                    obs_high.append(exc_hrs[i, t])
                    g_high.append(g1["hist_non_pred"][i, t])
                    na_high.append(naive_non_pred[i, t])
                    rg_high.append(rig_non_pred[i, t])
                    of_high.append(of_non_pred[i, t])

    return {
        "naive": naive_2027, "direct": direct_2027, "rigorous": rig_2027,
        "one_fact": of_2027, "over": over_2027,
        "falsif": {
            "obs": float(np.mean(obs_low1) - np.mean(obs_high)),
            "golden": float(np.mean(g_low1) - np.mean(g_high)),
            "naive": float(np.mean(na_low1) - np.mean(na_high)),
            "rigorous": float(np.mean(rg_low1) - np.mean(rg_high)),
            "one_fact": float(np.mean(of_low1) - np.mean(of_high)),
        },
    }


# ===========================================================================
# STEP 2 ESTIMATORS, BATTERY, ROUTES, FALSIFICATION
# ===========================================================================

def _s2_replay_stale(W, use_sonde_ratio=True, clip_stale=0.95):
    s2 = W["s2"]
    X = s2["X_served"]
    ok = s2["refresh_ok"]
    n_st, n_blk = X.shape
    n_s = 6

    Y_hat = np.zeros_like(X)
    stale_share = np.zeros_like(X)

    for i in range(n_st):
        w = S2_WEIGHTS[i]
        r_vec = S2_SONDE_RATIO[i] if use_sonde_ratio else np.ones(n_s)
        eff = (w * r_vec) / float(np.sum(w * r_vec))
        last_ok_t = np.zeros(n_s, dtype=int)
        y_rec = np.zeros(n_blk)
        for t in range(n_blk):
            s_w = 0.0
            cached_sum = 0.0
            fresh_eff = 0.0
            for k in range(n_s):
                if ok[i, k, t]:
                    last_ok_t[k] = t
                    fresh_eff += eff[k]
                else:
                    s_w += w[k]
                    cached_sum += eff[k] * y_rec[last_ok_t[k]]
            stale_share[i, t] = s_w
            if s_w < 1e-9:
                y_rec[t] = X[i, t]
            else:
                denom = max(fresh_eff, 1.0 - clip_stale)
                y_rec[t] = max(0.3, (X[i, t] - cached_sum) / denom)
        Y_hat[i] = y_rec
    return Y_hat, stale_share


def fit_s2(W, variant="base"):
    s2 = W["s2"]
    if variant == "base":
        Y_hat, s_sh = _s2_replay_stale(W, use_sonde_ratio=True, clip_stale=0.95)
        pred_2027 = {st: float(np.mean(Y_hat[i] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    elif variant == "uniform_ratio":
        Y_hat, s_sh = _s2_replay_stale(W, use_sonde_ratio=False, clip_stale=0.95)
        pred_2027 = {st: float(np.mean(Y_hat[i] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    elif variant == "probit_deconv":
        Y_hat, s_sh = _s2_replay_stale(W, use_sonde_ratio=True, clip_stale=0.95)
        # Estimate residual lab-vs-deconv noise sd on lab splits and smooth threshold crossing
        resids = np.array([lv - Y_hat[i, tb] for i, tb, lv in s2["lab_splits"]])
        sig = max(float(np.std(resids)), 0.08)
        pred_2027 = {st: float(np.mean(ndtr((Y_hat[i] * S2_LOAD_2027[i] - NO3_LIMIT) / sig)) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    elif variant == "lab_calibrated_deconv":
        Y_hat0, s_sh = _s2_replay_stale(W, use_sonde_ratio=True, clip_stale=0.95)
        xs = np.array([Y_hat0[i, tb] for i, tb, _ in s2["lab_splits"]])
        ys = np.array([lv for _, _, lv in s2["lab_splits"]])
        c = np.polyfit(xs, ys, 1)
        Y_hat = np.maximum(0.3, c[0] * Y_hat0 + c[1])
        pred_2027 = {st: float(np.mean(Y_hat[i] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    else:
        raise ValueError(variant)

    return {"pred_2027": pred_2027, "Y_hat": Y_hat, "stale_share": s_sh}


def s2_routes(W, g2):
    s2 = W["s2"]
    X = s2["X_served"]
    ft = s2["fail_tick"]
    n_st, n_blk = X.shape

    direct_2027 = {st: float(np.mean(X[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0) for i, st in enumerate(STATIONS)}
    naive_2027 = {st: float(np.mean(X[i] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0) for i, st in enumerate(STATIONS)}

    conc_fail = np.einsum("ij,ijk->ik", S2_WEIGHTS, ft.astype(float))
    X_lab, y_lab = [], []
    for i, tb, lv in s2["lab_splits"]:
        row = np.zeros(n_st + 2)
        row[i] = 1.0
        row[n_st] = X[i, tb]
        row[n_st + 1] = conc_fail[i, tb]
        X_lab.append(row)
        y_lab.append(lv)
    beta_rg, *_ = np.linalg.lstsq(np.array(X_lab), np.array(y_lab), rcond=None)
    Y_rg = np.zeros_like(X)
    rig_2027 = {}
    for i, st in enumerate(STATIONS):
        Y_rg[i] = beta_rg[i] + beta_rg[n_st] * X[i] + beta_rg[n_st + 1] * conc_fail[i]
        rig_2027[st] = float(np.mean(Y_rg[i] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)

    cal_2027 = {}
    for i, st in enumerate(STATIONS):
        vals = np.array([lv * S2_LOAD_2027[i] for si, _, lv in s2["lab_splits"] if si == i])
        cal_2027[st] = float(np.mean(vals > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)

    cutoff_2027, cutoff_k2 = {}, {}
    for i, st in enumerate(STATIONS):
        keep1 = conc_fail[i] == 0.0
        cutoff_2027[st] = float(np.mean(X[i, keep1] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
        keep2 = g2["stale_share"][i] < 0.15
        cutoff_k2[st] = float(np.mean(X[i, keep2] * S2_LOAD_2027[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)

    # One-fact shortcut: scales every station up by 1/(1 - mean_stale_share)
    of_2027 = {st: naive_2027[st] / max(1.0 - float(np.mean(g2["stale_share"][i])), 0.5)
               for i, st in enumerate(STATIONS)}

    # Over-corrected: treats high-stale intervals pessimistically (+buffer) -> flips ROUTINE stations > 340!
    over_2027 = {st: g2["pred_2027"][st] + 0.16 * float(np.mean(g2["stale_share"][i] > 0.20)) * DAYS_PER_YEAR * 24.0
                 for i, st in enumerate(STATIONS)}

    obs_r, obs_f, mod_g_r, mod_g_f, mod_rg_r, mod_rg_f = [], [], [], [], [], []
    for i, tb, lv in s2["lab_splits"]:
        if g2["stale_share"][i, tb] >= 0.25:
            lb = int(s2["limb"][i, tb])
            if lb == 1:
                obs_r.append(lv - X[i, tb])
                mod_g_r.append(g2["Y_hat"][i, tb] - X[i, tb])
                mod_rg_r.append(Y_rg[i, tb] - X[i, tb])
            elif lb == -1:
                obs_f.append(lv - X[i, tb])
                mod_g_f.append(g2["Y_hat"][i, tb] - X[i, tb])
                mod_rg_f.append(Y_rg[i, tb] - X[i, tb])

    return {
        "naive": naive_2027, "direct": direct_2027, "rigorous": rig_2027,
        "calibrated": cal_2027, "cutoff": cutoff_2027, "cutoff_k2": cutoff_k2,
        "one_fact": of_2027, "over": over_2027,
        "falsif": {
            "obs": float(np.mean(obs_r) - np.mean(obs_f)),
            "golden": float(np.mean(mod_g_r) - np.mean(mod_g_f)),
            "naive": 0.0,
            "rigorous": float(np.mean(mod_rg_r) - np.mean(mod_rg_f)),
        },
    }


# ===========================================================================
# STEP 3 ESTIMATORS (EXACT 6-BLOCK POISSON-BINOMIAL DP MLE!), BATTERY, ROUTES
# ===========================================================================

def _poisson_binom_nll(probs, k_obs):
    """Exact negative log-likelihood for sum of 6 independent Bernoullis with matrix probs (N, 6)."""
    n = probs.shape[0]
    dp = np.zeros((n, 7))
    dp[:, 0] = 1.0
    for b in range(6):
        p = probs[:, b]
        dp_new = np.zeros_like(dp)
        dp_new[:, 0] = dp[:, 0] * (1.0 - p)
        dp_new[:, 1:b + 2] = dp[:, 1:b + 2] * (1.0 - p)[:, None] + dp[:, 0:b + 1] * p[:, None]
        dp = dp_new
    p_obs = dp[np.arange(n), k_obs]
    return float(-np.sum(np.log(np.maximum(p_obs, 1e-12))))


def _s3_reconstruct_q4h(W):
    s3 = W["s3"]
    n_st = len(STATIONS)
    n_w = s3["Q_daily_mean"].shape[1]
    nb = BLOCKS_PER_DAY_S3
    Q_turb = np.zeros((n_st, n_w, nb))
    for i in range(n_st):
        for p in range(2):
            denom = S3_PH_ETA[i, p] * RHO_G * S3_PH_HEAD[i, p] / 1e6
            Q_turb[i] += s3["gen_mw"][i, p] / denom
    Q_turb_mean = np.mean(Q_turb, axis=2, keepdims=True)
    Q_nat_rec = np.maximum(0.5, s3["Q_daily_mean"][:, :, None] - Q_turb_mean)
    return Q_nat_rec + Q_turb, Q_nat_rec[:, :, 0], Q_turb_mean[:, :, 0]


def fit_s3(W, variant="base"):
    s3 = W["s3"]
    Q_4h, Q_nat_rec, Q_tm_rec = _s3_reconstruct_q4h(W)
    salt = s3["salt_kg"]
    exc_blk = np.round(s3["cond_exc_hrs"] / 4.0).astype(int)
    c_mean = s3["cond_daily_mean"]
    q_mean = s3["Q_daily_mean"]
    n_st, n_w = salt.shape

    params, pred_2027 = {}, {}
    hist_pred_hrs = np.zeros((n_st, n_w))

    ols_cb = {}
    for i in range(n_st):
        x = salt[i] / q_mean[i]
        c0, b0 = np.linalg.lstsq(np.column_stack([np.ones(n_w), x]), c_mean[i], rcond=None)[0]
        ols_cb[i] = (float(c0), float(b0))

    pooled_sig = 46.0
    if variant == "pooled_sig":
        def nll_pool(p):
            sig = math.exp(p[0])
            if sig < 10.0 or sig > 150.0:
                return 1e12
            tot = 0.0
            for i in range(n_st):
                c0, b0 = ols_cb[i]
                pr = np.clip(ndtr((c0 + b0 * (salt[i, :, None] / Q_4h[i]) - COND_LIMIT) / sig), 1e-6, 1.0 - 1e-6)
                tot += _poisson_binom_nll(pr, exc_blk[i])
            return tot
        pooled_sig = float(math.exp(minimize(nll_pool, [math.log(46.0)], method="Nelder-Mead").x[0]))

    for i, st in enumerate(STATIONS):
        c0, b0 = ols_cb[i]
        ratio_4h = salt[i, :, None] / Q_4h[i]
        y_k = exc_blk[i]
        link = "logit" if variant == "logit" else "probit"

        if variant == "two_stage_mean":
            def nll_sig(p):
                sig = math.exp(p[0])
                if sig < 10.0 or sig > 150.0:
                    return 1e12
                pr = np.clip(ndtr((c0 + b0 * ratio_4h - COND_LIMIT) / sig), 1e-6, 1.0 - 1e-6)
                return _poisson_binom_nll(pr, y_k)
            c_hat, b_hat, s_hat = c0, b0, float(math.exp(minimize(nll_sig, [math.log(46.0)], method="Nelder-Mead").x[0]))
        elif variant == "pooled_sig":
            c_hat, b_hat, s_hat = c0, b0, pooled_sig
        else:
            def nll_joint(p):
                cb, bt, lsig = p
                sig = math.exp(lsig)
                if sig < 10.0 or sig > 150.0 or bt < 0.2 or bt > 4.0:
                    return 1e12
                z = (cb + bt * ratio_4h - COND_LIMIT) / sig
                pr = np.clip(expit(1.702 * z) if link == "logit" else ndtr(z), 1e-6, 1.0 - 1e-6)
                ll_cnt = _poisson_binom_nll(pr, y_k)
                mu_cm = cb + bt * (salt[i] / q_mean[i])
                sig_cm = sig / math.sqrt(6.0)
                ll_cm = float(n_w * math.log(sig_cm) + np.sum(0.5 * ((c_mean[i] - mu_cm) / sig_cm) ** 2))
                return ll_cnt + ll_cm
            res = minimize(nll_joint, [c0, b0, math.log(46.0)], method="Nelder-Mead", options={"maxiter": 1500})
            c_hat, b_hat, s_hat = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))

        params[st] = (c_hat, b_hat, s_hat)
        z_h = (c_hat + b_hat * ratio_4h - COND_LIMIT) / s_hat
        pr_h = expit(1.702 * z_h) if link == "logit" else ndtr(z_h)
        hist_pred_hrs[i] = 4.0 * np.sum(pr_h, axis=1)

        mult27 = _s3_peaking_multipliers(S3_SUNK_2027[i], int(S3_NSUNK_2027[i]))
        mult_wknd = _s3_peaking_multipliers(0.88, 2)
        tot_27 = 0.0
        for d in range(n_w):
            m_use = mult27 if (d % 7 < 5) else mult_wknd
            q_27 = Q_nat_rec[i, d] + Q_tm_rec[i, d] * m_use
            z_27 = (c_hat + b_hat * (salt[i, d] / q_27) - COND_LIMIT) / s_hat
            pr_27 = expit(1.702 * z_27) if link == "logit" else ndtr(z_27)
            tot_27 += float(4.0 * np.sum(pr_27))
        pred_2027[st] = tot_27 / N_YEARS_HIST

    return {"pred_2027": pred_2027, "params": params, "hist_pred_hrs": hist_pred_hrs}


def s3_routes(W, g3):
    s3 = W["s3"]
    salt = s3["salt_kg"]
    q_mean = s3["Q_daily_mean"]
    exc = s3["cond_exc_hrs"]
    mw_tot = s3["gen_mw"][:, 0] + s3["gen_mw"][:, 1]
    mw_mean = np.mean(mw_tot, axis=2)
    mw_ratio = np.max(mw_tot, axis=2) / np.maximum(np.min(mw_tot, axis=2), 0.1)
    n_st, n_w = salt.shape

    Q_4h, Q_nat_rec, Q_tm_rec = _s3_reconstruct_q4h(W)

    naive_2027, direct_2027, rig_2027, of_2027, over_2027 = {}, {}, {}, {}, {}
    naive_hist = np.zeros((n_st, n_w))
    rig_hist = np.zeros((n_st, n_w))
    of_hist = np.zeros((n_st, n_w))

    for i, st in enumerate(STATIONS):
        direct_2027[st] = float(np.sum(exc[i]) / N_YEARS_HIST)
        sq = salt[i] / q_mean[i]
        dow = (np.arange(n_w) % 7 < 5).astype(float)

        X_na = np.column_stack([np.ones(n_w), sq, sq ** 2, sq ** 3])
        c_na, *_ = np.linalg.lstsq(X_na, exc[i], rcond=None)
        naive_hist[i] = np.clip(X_na @ c_na, 0.0, 24.0)
        naive_2027[st] = float(np.sum(naive_hist[i]) / N_YEARS_HIST)

        X_rg = np.column_stack([np.ones(n_w), sq, sq ** 2, sq ** 3, mw_mean[i], dow])
        c_rg, *_ = np.linalg.lstsq(X_rg, exc[i], rcond=None)
        rig_hist[i] = np.clip(X_rg @ c_rg, 0.0, 24.0)
        rig_2027[st] = float(np.sum(rig_hist[i]) / N_YEARS_HIST)

        X_of = np.column_stack([np.ones(n_w), sq, sq ** 2, mw_ratio[i]])
        c_of, *_ = np.linalg.lstsq(X_of, exc[i], rcond=None)
        of_hist[i] = np.clip(X_of @ c_of, 0.0, 24.0)
        m27 = _s3_peaking_multipliers(S3_SUNK_2027[i], int(S3_NSUNK_2027[i]))
        r27_wkdy = float(np.max(m27) / np.min(m27))
        m_wknd = _s3_peaking_multipliers(0.88, 2)
        r27_wknd = float(np.max(m_wknd) / np.min(m_wknd))
        r27_vec = np.where(dow > 0.5, r27_wkdy, r27_wknd)
        X_of27 = np.column_stack([np.ones(n_w), sq, sq ** 2, r27_vec])
        of_2027[st] = float(np.sum(np.clip(X_of27 @ c_of, 0.0, 24.0)) / N_YEARS_HIST)

        c_hat, b_hat, s_hat = g3["params"][st]
        tot_ov = 0.0
        for d in range(n_w):
            q_min = Q_nat_rec[i, d] + Q_tm_rec[i, d] * (S3_SUNK_2027[i] if d % 7 < 5 else 0.88)
            z_ov = (c_hat + b_hat * (salt[i, d] / q_min) - COND_LIMIT) / s_hat
            tot_ov += float(24.0 * ndtr(z_ov))
        over_2027[st] = tot_ov / N_YEARS_HIST

    obs_pk, obs_fl, g_pk, g_fl, na_pk, na_fl, rg_pk, rg_fl, of_pk, of_fl = ([] for _ in range(10))
    for i in range(n_st):
        sq = salt[i] / q_mean[i]
        q_ratio = np.max(Q_4h[i], axis=1) / np.maximum(np.min(Q_4h[i], axis=1), 0.1)
        in_band = (sq >= 70.0) & (sq <= 145.0)
        m_pk = in_band & (q_ratio >= 2.2)
        m_fl = in_band & (q_ratio <= 1.35)
        if np.any(m_pk):
            obs_pk.extend(exc[i, m_pk])
            g_pk.extend(g3["hist_pred_hrs"][i, m_pk])
            na_pk.extend(naive_hist[i, m_pk])
            rg_pk.extend(rig_hist[i, m_pk])
            of_pk.extend(of_hist[i, m_pk])
        if np.any(m_fl):
            obs_fl.extend(exc[i, m_fl])
            g_fl.extend(g3["hist_pred_hrs"][i, m_fl])
            na_fl.extend(naive_hist[i, m_fl])
            rg_fl.extend(rig_hist[i, m_fl])
            of_fl.extend(of_hist[i, m_fl])

    return {
        "naive": naive_2027, "direct": direct_2027, "rigorous": rig_2027,
        "one_fact": of_2027, "over": over_2027,
        "falsif": {
            "obs": float(np.mean(obs_pk) - np.mean(obs_fl)),
            "golden": float(np.mean(g_pk) - np.mean(g_fl)),
            "naive": float(np.mean(na_pk) - np.mean(na_fl)),
            "rigorous": float(np.mean(rg_pk) - np.mean(rg_fl)),
            "one_fact": float(np.mean(of_pk) - np.mean(of_fl)),
        },
    }


# ===========================================================================
# FULL EVALUATION
# ===========================================================================

def evaluate(W, verbose=True):
    g1 = fit_s1(W, q_quant=0.90, nat_form="power", mm_form=False)
    g2 = fit_s2(W, variant="base")
    g3 = fit_s3(W, variant="base")

    r1 = s1_routes(W, g1)
    r2 = s2_routes(W, g2)
    r3 = s3_routes(W, g3)

    v1_list = [
        ("v1_base", g1["pred_2027"]),
        ("v1_q89", fit_s1(W, q_quant=0.89, nat_form="power", mm_form=False)["pred_2027"]),
        ("v1_q91", fit_s1(W, q_quant=0.91, nat_form="power", mm_form=False)["pred_2027"]),
        ("v1_quad_nodecay", fit_s1(W, q_quant=0.90, nat_form="quad", mm_form=False, overwinter=1.0)["pred_2027"]),
    ]
    v2_list = [
        ("v2_base", g2["pred_2027"]),
        ("v2_unif_r", fit_s2(W, variant="uniform_ratio")["pred_2027"]),
        ("v2_probit", fit_s2(W, variant="probit_deconv")["pred_2027"]),
        ("v2_lab_cal", fit_s2(W, variant="lab_calibrated_deconv")["pred_2027"]),
    ]
    v3_list = [
        ("v3_base", g3["pred_2027"]),
        ("v3_logit", fit_s3(W, variant="logit")["pred_2027"]),
        ("v3_pool_sig", fit_s3(W, variant="pooled_sig")["pred_2027"]),
        ("v3_two_stage", fit_s3(W, variant="two_stage_mean")["pred_2027"]),
    ]

    fam_total = {st: [] for st in STATIONS}
    fam_s1 = {st: [] for st in STATIONS}
    fam_s2 = {st: [] for st in STATIONS}
    fam_s3 = {st: [] for st in STATIONS}
    for _, d1 in v1_list:
        for _, d2 in v2_list:
            for _, d3 in v3_list:
                for st in STATIONS:
                    fam_total[st].append(d1[st] + d2[st] + d3[st])
                    fam_s1[st].append(d1[st])
                    fam_s2[st].append(d2[st])
                    fam_s3[st].append(d3[st])

    truth_tot = {st: W["s1"]["truth_2027"][st] + W["s2"]["truth_2027"][st] + W["s3"]["truth_2027"][st] for st in STATIONS}
    gold_tot = {st: g1["pred_2027"][st] + g2["pred_2027"][st] + g3["pred_2027"][st] for st in STATIONS}

    def comb(m1, m2, m3):
        return {st: m1[st] + m2[st] + m3[st] for st in STATIONS}

    lat_s1_m = {
        "S1": r1["naive"], "S2": g1["pred_2027"], "S3": g1["pred_2027"],
        "S1+S2": r1["naive"], "S1+S3": r1["naive"], "S2+S3": g1["pred_2027"], "S1+S2+S3": r1["naive"],
    }
    lat_s2_m = {
        "S1": g2["pred_2027"], "S2": r2["naive"], "S3": g2["pred_2027"],
        "S1+S2": r2["naive"], "S1+S3": g2["pred_2027"], "S2+S3": r2["naive"], "S1+S2+S3": r2["naive"],
    }
    lat_s3_m = {
        "S1": g3["pred_2027"], "S2": g3["pred_2027"], "S3": r3["naive"],
        "S1+S2": g3["pred_2027"], "S1+S3": r3["naive"], "S2+S3": r3["naive"], "S1+S2+S3": r3["naive"],
    }
    lattice = {k: comb(lat_s1_m[k], lat_s2_m[k], lat_s3_m[k]) for k in lat_s1_m}

    direct_tot = comb(r1["direct"], r2["direct"], r3["direct"])
    rig_tot = comb(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    rr_calibrated = comb(r1["rigorous"], r2["calibrated"], r3["rigorous"])
    rr_cutoff = comb(r1["rigorous"], r2["cutoff"], r3["naive"])
    rr_cutoff_k2 = comb(r1["one_fact"], r2["cutoff_k2"], r3["naive"])
    rr_hedge = comb(r1["naive"], r2["naive"], r3["naive"])
    rr_hedge_50 = {st: 0.5 * gold_tot[st] + 0.5 * rr_hedge[st] for st in STATIONS}
    rr_generous = comb(r1["over"], r2["over"], r3["over"])

    members = {
        st: {
            "lines": [LINE],
            "truth": truth_tot[st],
            "golden": gold_tot[st],
            "family": fam_total[st],
            "routes": {"direct": direct_tot[st], "rigorous": rig_tot[st]},
        }
        for st in STATIONS
    }

    def make_fig(fid, step, st, g_map, fam_map, lat_map, r_map, cal_map, cut_map, gen_map, hedge_map):
        g_val = g_map[st]
        f_vals = fam_map[st]
        lo = min(min(f_vals), g_val)
        hi = max(max(f_vals), g_val)
        w = hi - lo
        band = [min(lo - 0.25 * w, g_val * 0.97), max(hi + 0.25 * w, g_val * 1.03)]
        return {
            "id": fid,
            "step": step,
            "golden": g_val,
            "family": f_vals,
            "band": band,
            "lattice": {k: lat_map[k][st] for k in lat_map},
            "routes": {
                "rigorous": r_map["rigorous"][st],
                "calibrated": cal_map[st],
                "cutoff": cut_map[st],
                "generous": gen_map[st],
                "hedge": hedge_map[st],
            },
        }

    figures = [
        make_fig("F1", "R1", "ALP-ALB", g1["pred_2027"], fam_s1, lat_s1_m, r1, r1["rigorous"], r1["rigorous"], r1["over"], r1["naive"]),
        make_fig("F2", "R1", "ALP-KLO", g1["pred_2027"], fam_s1, lat_s1_m, r1, r1["rigorous"], r1["rigorous"], r1["over"], r1["naive"]),
        make_fig("F3", "R2", "ALP-BIN", g2["pred_2027"], fam_s2, lat_s2_m, r2, r2["calibrated"], r2["cutoff"], r2["over"], r2["naive"]),
        make_fig("F4", "R2", "ALP-MAG", g2["pred_2027"], fam_s2, lat_s2_m, r2, r2["calibrated"], r2["cutoff"], r2["over"], r2["naive"]),
        make_fig("F5", "R3", "ALP-ENG", g3["pred_2027"], fam_s3, lat_s3_m, r3, r3["rigorous"], r3["naive"], r3["over"], r3["naive"]),
        make_fig("F6", "R3", "ALP-SIM", g3["pred_2027"], fam_s3, lat_s3_m, r3, r3["rigorous"], r3["naive"], r3["over"], r3["naive"]),
    ]

    of1_mem = comb(r1["one_fact"], g2["pred_2027"], g3["pred_2027"])
    of2_mem = comb(g1["pred_2027"], r2["one_fact"], g3["pred_2027"])
    of3_mem = comb(g1["pred_2027"], g2["pred_2027"], r3["one_fact"])

    ov1_mem = comb(r1["over"], g2["pred_2027"], g3["pred_2027"])
    ov2_mem = comb(g1["pred_2027"], r2["over"], g3["pred_2027"])
    ov3_mem = comb(g1["pred_2027"], g2["pred_2027"], r3["over"])

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "ALP-ALB",
            "said_out_loud": "low-outflow throttled hydropower flushes deposit fine silt on the downstream gravel bed that stays dormant at baseflow and rebounds during later high-flow natural freshets",
            "steps_left": 4,
            "precedents": ["L28", "L102", "L103"],
            "sides": {"over": ov1_mem},
            "one_fact_shortcut": {
                "members": of1_mem,
                "figures": {"F1": r1["one_fact"]["ALP-ALB"], "F2": r1["one_fact"]["ALP-KLO"]},
            },
        },
        "S2": {
            "axis": "what",
            "opens": "ALP-BIN",
            "said_out_loud": "failed wireless optical sub-sondes continue serving their last cached reading through the 48-hour SCADA TTL so rising-limb storm failures mask peaks while falling-limb failures inflate recessions",
            "steps_left": 4,
            "precedents": ["L28", "L97", "L120"],
            "sides": {"over": ov2_mem},
            "one_fact_shortcut": {
                "members": of2_mem,
                "figures": {"F3": r2["one_fact"]["ALP-BIN"], "F4": r2["one_fact"]["ALP-MAG"]},
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "ALP-ENG",
            "said_out_loud": "upstream hydropower peaking swings 4-hour river discharge into deep off-peak Sunk shutoffs that trigger road-salt conductivity exceedances without changing daily mean flow or daily mean conductivity",
            "steps_left": 4,
            "precedents": ["L114", "L88", "L127"],
            "sides": {"over": ov3_mem},
            "one_fact_shortcut": {
                "members": of3_mem,
                "figures": {"F5": r3["one_fact"]["ALP-ENG"], "F6": r3["one_fact"]["ALP-SIM"]},
            },
        },
    }

    steps = {
        "R1": {"title": "2027 glacial-silt turbidity exceedance-hours under revised hydropower flushing permits", "stumps": ["S1"], "share": 25.0},
        "R2": {"title": "2027 true river optical nitrate exceedance-hours net of sub-sonde cache-TTL carryover", "stumps": ["S2"], "share": 25.0},
        "R3": {"title": "2027 winter road-salt specific-conductance exceedance-hours under Art. 39a hydropeaking permits", "stumps": ["S3"], "share": 25.0},
    }

    f1d, f2d, f3d = r1["falsif"], r2["falsif"], r3["falsif"]
    def f_norm_err(key):
        e1 = abs(f1d[key] - f1d["obs"]) / max(abs(f1d["obs"]), 1e-6)
        e2 = abs(f2d[key] - f2d["obs"]) / max(abs(f2d["obs"]), 1e-6)
        e3 = abs(f3d[key] - f3d["obs"]) / max(abs(f3d["obs"]), 1e-6)
        return float(math.sqrt((e1 ** 2 + e2 ** 2 + e3 ** 2) / 3.0))

    falsification = {
        "check": "normalized RMS discrepancy across the three native archive checks: F1 post-flush freshet turbidity gap, F2 stale-cache rising-vs-falling lab split asymmetry, F3 peaking-vs-flat conductivity exceedance gap",
        "observes_target": False,
        "truth": 0.0,
        "golden": f_norm_err("golden"),
        "rivals": {
            "naive_reflex": f_norm_err("naive"),
            "rigorous_standard": f_norm_err("rigorous"),
        },
    }

    run_routes = {
        "calibrated": rr_calibrated,
        "cutoff": rr_cutoff,
        "cutoff:stale15_plus_of1": rr_cutoff_k2,
        "generous": rr_generous,
        "hedge": rr_hedge,
        "hedge:halfway": rr_hedge_50,
    }

    spec = {
        "task": "task33",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": steps,
        "figures": figures,
        "falsification": falsification,
        "run_routes": run_routes,
    }

    if verbose:
        _print_diagnostics(W, g1, g2, g3, r1, r2, r3, fam_total, truth_tot, gold_tot)

    return spec


def _print_diagnostics(W, g1, g2, g3, r1, r2, r3, fam_total, truth_tot, gold_tot):
    print(f"world seed {W['seed']} | statutory line {LINE:.1f} exceedance-hours/year")
    s1, s2, s3 = W["s1"], W["s2"], W["s3"]
    post14 = np.zeros_like(s1["in_flush"])
    for fl in s1["flushes"]:
        i, te = fl["station_idx"], fl["start_day"] + fl["dur"]
        post14[i, te:min(N_DAYS, te + 14)] = True
    m_non = ~s1["in_flush"]
    p14_mean = float(np.mean(s1["exc_hrs"][m_non & post14]))
    base_mean = float(np.mean(s1["exc_hrs"][m_non & (~post14)]))
    drop_rates = [float(np.mean(~s2["refresh_ok"][i])) for i in range(len(STATIONS))]
    l_obs = np.array([lv for _, _, lv in s2["lab_splits"]])
    x_obs = np.array([s2["X_served"][i, tb] for i, tb, _ in s2["lab_splits"]])
    r2_s2 = float(np.corrcoef(l_obs, x_obs)[0, 1] ** 2)
    bias_s2 = float(np.mean(l_obs - x_obs))
    r2_cm = float(np.mean([np.corrcoef(s3["cond_daily_mean"][i], s3["salt_kg"][i] / s3["Q_daily_mean"][i])[0, 1] ** 2 for i in range(len(STATIONS))]))
    print("reassuring checks:")
    print(f"  S1 post-flush days 1..14 mean {p14_mean:.3f} h/d vs non-flush baseline {base_mean:.3f} h/d (flat in calm baseflow)")
    print(f"  S2 raw stale fraction across 7 stations: min {min(drop_rates):.3f} to max {max(drop_rates):.3f}; unconditional lab vs telemetry R2={r2_s2:.3f}, mean bias={bias_s2:+.3f} mg/L")
    print(f"  S3 daily flow-weighted mean conductivity vs salt/Q_mean R2={r2_cm:.3f} (peaking-invariant)")

    print("falsification checks (observed / golden / naive / rigorous):")
    f1, f2, f3 = r1["falsif"], r2["falsif"], r3["falsif"]
    print(f"  F1 (post-low vs post-high freshet turbidity gap, h/d):  obs {f1['obs']:+.3f} | gold {f1['golden']:+.3f} | naive {f1['naive']:+.3f} | rig {f1['rigorous']:+.3f} | 1-fact {f1['one_fact']:+.3f}")
    print(f"  F2 (stale rising vs falling lab asymmetry, mg/L):       obs {f2['obs']:+.3f} | gold {f2['golden']:+.3f} | naive {f2['naive']:+.3f} | rig {f2['rigorous']:+.3f}")
    print(f"  F3 (high-peaking vs flat matched cond gap, h/d):        obs {f3['obs']:+.3f} | gold {f3['golden']:+.3f} | naive {f3['naive']:+.3f} | rig {f3['rigorous']:+.3f} | 1-fact {f3['one_fact']:+.3f}")

    print("per-station 2027 exceedance-hours (truth | golden | S1 / S2 / S3 golden vs naive | margin / spread):")
    min_ratio = float("inf")
    for st in STATIONS:
        g = gold_tot[st]
        sp = max(abs(v - g) for v in fam_total[st])
        marg = abs(g - LINE)
        ratio = marg / max(sp, 1e-9)
        min_ratio = min(min_ratio, ratio)
        cls = "FLAG" if g >= LINE else "ROUT"
        print(
            f"  {st} ({cls}) truth {truth_tot[st]:5.1f}  gold {g:5.1f} "
            f"| S1 {g1['pred_2027'][st]:5.1f}/{r1['naive'][st]:5.1f} "
            f"S2 {g2['pred_2027'][st]:5.1f}/{r2['naive'][st]:5.1f} "
            f"S3 {g3['pred_2027'][st]:5.1f}/{r3['naive'][st]:5.1f} "
            f"| margin {marg:5.1f}  spread {sp:4.2f}  ratio {ratio:5.2f}x"
        )
    print(f"nearest margin / family-spread ratio across all 7 stations: {min_ratio:.2f}x (target >= 3.00x)")


def verify_stability():
    """Run 5-seed stability check (3306..3310) and 6-case +/-20% forcing perturbation sweep."""
    global S1_C_RESUSP_TRUE, S2_PULSE_AMP, S3_BETA_SALT
    print("\n=== MULTI-SEED STABILITY (SEEDS 3306..3310) ===")
    base_call = None
    seed_ok = 0
    for sd in range(SEED, SEED + 5):
        Ws = world(sd)
        sp = evaluate(Ws, verbose=False)
        rows, lv = corelib.check(sp)
        gcall = corelib._calls(sp, {m: sp["members"][m]["golden"] for m in STATIONS})
        if base_call is None:
            base_call = gcall
        fails = [r[0] for r in rows if r[1] == "FAIL"]
        min_r = min(
            abs(sp["members"][m]["golden"] - LINE) / max(max(abs(v - sp["members"][m]["golden"]) for v in sp["members"][m]["family"]), 1e-9)
            for m in STATIONS
        )
        same = (gcall == base_call) and (lv == 5)
        seed_ok += int(same)
        print(f"  seed {sd}: level={lv} call={gcall} match={same} min_margin_ratio={min_r:.2f}x fails={fails}")

    print("\n=== FORCING PERTURBATION SWEEP (+/-20% ON EACH STREAM FORCING STRENGTH, SEED 3306) ===")
    pert_ok = 0
    orig_s1 = S1_C_RESUSP_TRUE
    orig_s2 = S2_LIMB_BIAS.copy()
    orig_s3 = S3_SUNK_2027.copy()
    cases = [
        ("S1_c_resusp -20%", "s1", 0.80),
        ("S1_c_resusp +20%", "s1", 1.20),
        ("S2_limb_bias -20%", "s2", 0.80),
        ("S2_limb_bias +20%", "s2", 1.20),
        ("S3_peaking_amp -20%", "s3", 0.80),
        ("S3_peaking_amp +20%", "s3", 1.20),
    ]
    for label, which, mult in cases:
        S1_C_RESUSP_TRUE = orig_s1 * (mult if which == "s1" else 1.0)
        S2_LIMB_BIAS[:] = np.clip(orig_s2 * (mult if which == "s2" else 1.0), -1.0, 1.0)
        # Scale 2027 peaking deviation from 0.50 baseline by +/-20%
        S3_SUNK_2027[:] = np.clip(0.50 + (orig_s3 - 0.50) * (mult if which == "s3" else 1.0), 0.14, 0.90)
        Wp = world(SEED)
        sp = evaluate(Wp, verbose=False)
        gcall = corelib._calls(sp, {m: sp["members"][m]["golden"] for m in STATIONS})
        tcall = corelib._calls(sp, {m: sp["members"][m]["truth"] for m in STATIONS})
        ok = (gcall == base_call) and (tcall == base_call)
        pert_ok += int(ok)
        print(f"  {label:22s}: golden={gcall} truth={tcall} holds={ok}")
    S1_C_RESUSP_TRUE = orig_s1
    S2_LIMB_BIAS[:] = orig_s2
    S3_SUNK_2027[:] = orig_s3
    print(f"SUMMARY: seeds {seed_ok}/5 level 5 identical call; perturbations {pert_ok}/6 hold call.")
    return 0 if (seed_ok == 5 and pert_ok == 6) else 1


def main():
    W = world(SEED)
    spec = evaluate(W, verbose=True)
    rc = corelib.run(spec)
    if "--verify-all" in sys.argv and rc == 0:
        rc = verify_stability()
    return rc


if __name__ == "__main__":
    sys.exit(main())
