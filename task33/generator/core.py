#!/usr/bin/env python3
"""task33 architecture 7 (v7) core: Andean University Radiometry & Calibration Consortium (AURCC), Chile.

Biennial ISO/IEC 17025 accreditation audit certifying seven northern Chilean high-altitude
solar radiometry observatories against a 420.0 annual out-of-tolerance measurement-hour
ceiling (SUSPEND Class-A certification if >= 420.0 h/yr, CERTIFY if < 420.0 h/yr):
  Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench,
  Pampa Salar, Taltal Bluff, Vallenar Basin.

Three strictly independent ALL-HARD analytical steps (Level 5, 25/25/25 + 15 REC + 10 IF)
on three genuinely OPEN lessons (0 closed strategies of OS-01..OS-55, 0 approved-method
reuse, 0 house-template tells):

  Step 1 (S1, axis=when, state_dependent_observation_intensity):
    Broadband pyranometer out-of-tolerance daylight hours/year. Continuous-time 2-state
    calibration status switches stochastically while verification checks arrive at
    state-dependent Poisson intensities (alarm-accelerated polling on three sites vs
    uplink-throttled suppression on four sites). Raw check-fail shares, LOCF/midpoint
    time-weighting, inverse-monthly-count weighting, and standard non-informative CTMC
    MLE (expm(Q*dt)) all miss 7/7 observatories and invert Pampa Salar and Vallenar Basin;
    exact joint 2-state MMPP MLE (expm((Q-M)*dt) @ M) recovers true occupancy.

  Step 2 (S2, axis=against, customer_specific_response):
    Ventilated pyrheliometer enclosure thermal-drift out-of-tolerance hours/year under
    2027/28 purge-flow adjustments. Every observatory has an exact 50/50 historical split
    of positively pressurized vs negatively pressurized (aspirated) enclosures, cancelling
    pooled and per-observatory signed purge-shift slopes to zero while a genuine symmetric
    |purge_shift| turbulence curve gives high in-file CV R^2. The +-1.25 kPa differential
    gauge-pressure sign sits in a separate weekly barometry log masked by a 36 kPa Andean
    elevation gradient; reconstructing sgn(supply_kpa - barometric_kpa) per enclosure and
    interacting with signed purge shift recovers Elqui Ridge and Copiapo Mesa.

  Step 3 (S3, axis=what, dated_cause_by_own_metric):
    Primary spectral-tracker fault hours/year originating at each observatory. Directed
    cross-network calibration-reference cascades propagate from quiet slow-ramping upstream
    origins (sigma ~ 1.15 W/m^2) after a 3-hour assimilation lag into noisy high-gain
    downstream victims (sigma ~ 3.9 W/m^2, 2.45x gain), causing victims to trip the uniform
    15.0 W/m^2 alarm threshold earlier (or alone) and peak 2.4x higher while shared regional
    Andean synoptic aerosol noise (sigma_W = 13.5 W/m^2) masks raw hourly cross-correlations.
    Stripping the shared synoptic field and dating each episode by earliest own-norm
    departure separates Huasco Bench and Taltal Bluff (plus secondary pairs).
"""

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 3307
LINE = 420.0

OBSERVATORIES = [
    "Atacama Crest",
    "Copiapo Mesa",
    "Elqui Ridge",
    "Huasco Bench",
    "Pampa Salar",
    "Taltal Bluff",
    "Vallenar Basin",
]
N_OBS = len(OBSERVATORIES)
OBS_IDX = {name: i for i, name in enumerate(OBSERVATORIES)}

# Site elevations (m) and mean barometric pressure (kPa) spanning 36.1 kPa Andean gradient
ALTITUDE_M = np.array([4120.0, 2190.0, 2680.0, 1920.0, 3840.0, 320.0, 1450.0])
BARO_MEAN_KPA = np.array([61.5, 78.2, 73.6, 80.7, 63.8, 97.6, 85.2])

N_YEARS = 5
DAYS_PER_YEAR = 365
N_DAYS = N_YEARS * DAYS_PER_YEAR  # 1,825 days (2022-2026)

# ---------------------------------------------------------------------------
# Step 1 (S1) parameters: 2-state MMPP broadband pyranometer check process
# ---------------------------------------------------------------------------
S1_H_HIST = np.array([4380.0, 4340.0, 4370.0, 4350.0, 4410.0, 4310.0, 4330.0])
S1_H_2027 = np.array([4480.0, 4380.0, 4440.0, 4390.0, 4520.0, 4340.0, 4320.0])

# (lam01, lam10, mu0, mu1) in events per daylight hour
# Faster switching (~2.2h mean fault spell => ~550+ spells over 5y) gives tight MLE precision!
# True pi1 = lam01 / (lam01 + lam10)
#   Atacama Crest:  pi1=0.0545 (~244 h), throttled (mu1/mu0=0.45) -> forced SUSPEND
#   Copiapo Mesa:   pi1=0.0285 (~125 h), polled    (mu1/mu0=1.50) -> raw ~185, CTMC ~155 (no S1-only flip)
#   Elqui Ridge:    pi1=0.0285 (~127 h), throttled (mu1/mu0=0.60) -> raw ~77,  CTMC ~100 (no S1-only flip)
#   Huasco Bench:   pi1=0.0285 (~125 h), throttled (mu1/mu0=0.60) -> raw ~76,  CTMC ~98  (no S1-only flip)
#   Pampa Salar:    pi1=0.0565 (~255 h), strongly throttled (mu1/mu0=0.16) -> raw ~44, CTMC ~98 (OPENS SUSPEND)
#   Taltal Bluff:   pi1=0.0285 (~124 h), polled    (mu1/mu0=1.50) -> raw ~183, CTMC ~153 (no S1-only flip)
#   Vallenar Basin: pi1=0.0165 (~71 h),  strongly polled    (mu1/mu0=7.50) -> raw ~480, CTMC ~205 (OPENS CERTIFY)
S1_PARAMS = {
    "Atacama Crest":  (0.0259, 0.4494, 0.55, 0.25),   # throttled: forced SUSPEND (~250h)
    "Copiapo Mesa":   (0.0132, 0.4500, 0.38, 0.72),   # mildly polled    (mu1/mu0=1.89): lifts direct/rigorous > 450
    "Elqui Ridge":    (0.0132, 0.4500, 0.52, 0.31),   # mildly throttled (mu1/mu0=0.60): aids reflex flip DOWN
    "Huasco Bench":   (0.0132, 0.4500, 0.52, 0.31),   # mildly throttled (mu1/mu0=0.60): aids reflex flip DOWN
    "Pampa Salar":    (0.0278, 0.4485, 1.10, 0.160),  # strongly throttled (mu1/mu0=0.145): OPENS SUSPEND (~265h)
    "Taltal Bluff":   (0.0132, 0.4500, 0.62, 0.39),   # mildly throttled (mu1/mu0=0.63): S1 over-corr flips UP, direct > 440!
    "Vallenar Basin": (0.0076, 0.4530, 0.16, 1.18),   # strongly polled  (mu1/mu0=7.38): OPENS CERTIFY (~75h)
}

# ---------------------------------------------------------------------------
# Step 2 (S2) parameters: Ventilated pyrheliometer enclosure thermal drift
# ---------------------------------------------------------------------------
N_ENC_HIST = 36       # 18 positive, 18 negative per observatory in 2022-2026 (exact 50/50, 252 total)
N_ENC_ACTIVE = 20     # 20 active enclosures in 2027/28 manifest per observatory
N_QUARTERS = 20       # 5 years x 4 quarters
N_WEEKS = 260         # 5 years x 52 weeks

# Exact algebraic intercepts (centered covariates) so 2027/28 annual drift totals hit:
#   Atacama Crest ~245h, Copiapo Mesa ~130h, Elqui Ridge ~245h,
#   Huasco Bench ~115h, Pampa Salar ~100h, Taltal Bluff ~150h, Vallenar Basin ~130h
S2_B0_OBS = np.array([0.10, -0.72, -1.26, -1.29, -0.32, -1.00, -1.36])
S2_B_TEMP = 0.092     # strong ambient temperature sensitivity (high in-file CV R^2)
S2_B_DUST = 0.56      # strong atmospheric dust sensitivity
S2_B_AGE = 0.092      # housing thermal-seal aging effect
S2_B_ABS_DU = 0.024   # genuine symmetric turbulence curve |purge_shift| (Decoy-Free Double-Action)
S2_B_DIR_DU = 0.052   # opposite-signed manifold gauge-pressure interaction sgn(dP) * purge_shift
S2_GAMMA_SHAPE = 95.0 # realistic quarterly dispersion (~10.3% CV)

# 2027/28 manifest per observatory: (n_pos_active, n_neg_active, planned_purge_shift_pct)
S2_MANIFEST_2027 = {
    "Atacama Crest":  (14, 6,  18.0),   # moderately stressed (~245h)
    "Copiapo Mesa":   (2, 18,  25.0),   # heavily relieved    (~115h golden vs ~260h naive -> flips to SUSPEND!)
    "Elqui Ridge":    (18, 2,  25.0),   # heavily stressed    (~245h golden vs ~110h naive -> flips to CERTIFY!)
    "Huasco Bench":   (13, 7,  14.0),   # mildly stressed     (~122h golden vs ~100h naive -> aids reflex flip DOWN)
    "Pampa Salar":    (6, 14,  15.0),   # mildly relieved     (~108h golden vs ~136h naive; S2 over-corr flips DOWN)
    "Taltal Bluff":   (7, 13,  14.0),   # mildly relieved     (~135h golden vs ~160h naive -> aids reflex flip UP)
    "Vallenar Basin": (14, 6,  16.0),   # mildly stressed     (~135h golden vs ~104h naive; S2 over-corr flips UP!)
}

# ---------------------------------------------------------------------------
# Step 3 (S3) parameters: Spectral tracker fault cascades & own-norm onset
# ---------------------------------------------------------------------------
HOURS_PER_DAY_S3 = 6
N_HOURS_S3 = N_DAYS * HOURS_PER_DAY_S3  # 10,950 daylight hours (76,650 obs-hour rows)
ALERT_THRESH_WM2 = 15.0
SYNOPTIC_RHO = 0.88
SYNOPTIC_SD = 13.5

# Quiet idiosyncratic noise floors (W/m^2):
#   Upstream quiet origins: Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench (~1.15 W/m^2)
#   Downstream high-gain victims: Pampa Salar, Taltal Bluff, Vallenar Basin (~3.90 W/m^2)
S3_SIGMA_OBS = np.array([1.20, 1.18, 1.15, 1.10, 3.85, 4.00, 3.90])
# 2027/28 scheduled spectral monitoring duty ratio vs 2022-2026 baseline
S3_DUTY_2027 = np.array([1.03, 0.98, 1.02, 1.04, 1.01, 0.97, 0.99])

# Directed cascade links: (origin_idx, victim_idx, annual_cascade_hours, lag_hours, gain, sub15_share)
S3_CASCADES = [
    (OBS_IDX["Huasco Bench"],  OBS_IDX["Taltal Bluff"],   192.0, 3, 2.45, 0.55),  # MAJOR DECIDING PAIR
    (OBS_IDX["Copiapo Mesa"],  OBS_IDX["Pampa Salar"],     32.0, 3, 2.40, 0.50),  # opposite-direction pair
    (OBS_IDX["Elqui Ridge"],   OBS_IDX["Vallenar Basin"],  42.0, 3, 2.40, 0.50),  # secondary pair
    (OBS_IDX["Atacama Crest"], OBS_IDX["Vallenar Basin"],  32.0, 3, 2.35, 0.50),  # anchor cascade (0/7 in-band!)
]
# Solo local fault annual hours per observatory
S3_SOLO_HOURS = np.array([192.0, 72.0, 66.0, 62.0, 108.0, 44.0, 102.0])
# Genuine reverse co-occurring episodes (victim truly starts first, origin has unrelated delayed bump)
S3_REVERSE_COOCCUR = [
    (OBS_IDX["Taltal Bluff"],   OBS_IDX["Huasco Bench"],  22.0),
    (OBS_IDX["Pampa Salar"],    OBS_IDX["Copiapo Mesa"],  14.0),
    (OBS_IDX["Vallenar Basin"], OBS_IDX["Elqui Ridge"],   14.0),
]


# ===========================================================================
# WORLD SIMULATION
# ===========================================================================

def _sim_mmpp_station(lam01, lam10, mu0, mu1, T_hours, rng):
    """Exact Gillespie simulation of 2-state CTMC with state-dependent Poisson check arrivals."""
    pi1 = lam01 / (lam01 + lam10)
    s = 1 if rng.random() < pi1 else 0
    t = 0.0
    obs_t = []
    obs_s = []
    time_in_1 = 0.0
    while t < T_hours:
        r_tr = lam01 if s == 0 else lam10
        r_ob = mu0 if s == 0 else mu1
        r_tot = r_tr + r_ob
        dt = rng.exponential(1.0 / r_tot)
        if t + dt >= T_hours:
            if s == 1:
                time_in_1 += (T_hours - t)
            break
        if s == 1:
            time_in_1 += dt
        t += dt
        if rng.random() < r_tr / r_tot:
            s = 1 - s
        else:
            obs_t.append(t)
            obs_s.append(s)
    return np.asarray(obs_t, dtype=float), np.asarray(obs_s, dtype=int), time_in_1 / T_hours


def _sim_step1(rng):
    checks = {}
    truth_hours = {}
    realized_occ = {}
    for i, name in enumerate(OBSERVATORIES):
        l01, l10, m0, m1 = S1_PARAMS[name]
        T_hist = N_YEARS * S1_H_HIST[i]
        ot, os_, real_pi1 = _sim_mmpp_station(l01, l10, m0, m1, T_hist, rng)
        checks[name] = (ot, os_)
        pi1_true = l01 / (l01 + l10)
        truth_hours[name] = pi1_true * S1_H_2027[i]
        realized_occ[name] = real_pi1
    return {
        "checks": checks,
        "truth_hours": truth_hours,
        "realized_occ": realized_occ,
        "H_hist": S1_H_HIST.copy(),
        "H_2027": S1_H_2027.copy(),
    }


def _sim_step2(rng):
    n_tot_enc = N_OBS * N_ENC_HIST
    enc_obs = np.repeat(np.arange(N_OBS), N_ENC_HIST)
    # Exact 18 positive (+1) and 18 negative (-1) per observatory, shuffled across enclosure IDs
    base_half = np.concatenate([np.ones(N_ENC_HIST // 2), -np.ones(N_ENC_HIST // 2)])
    enc_sign_true = np.concatenate([rng.permutation(base_half) for _ in range(N_OBS)])
    enc_age_base = rng.uniform(1.0, 6.5, size=n_tot_enc)

    # Weekly facility barometry log (252 x 260 = 65,520 rows)
    syn_p = np.zeros(N_WEEKS)
    for w in range(1, N_WEEKS):
        syn_p[w] = 0.72 * syn_p[w - 1] + rng.normal(0.0, 0.55)
    baro_wk = BARO_MEAN_KPA[enc_obs, None] + syn_p[None, :] + rng.normal(0.0, 0.25, size=(n_tot_enc, N_WEEKS))
    dp_wk = enc_sign_true[:, None] * rng.normal(1.25, 0.14, size=(n_tot_enc, N_WEEKS))
    supply_wk = baro_wk + dp_wk

    # Quarterly climate per observatory x 20 quarters (strong seasonal & synoptic signal for high in-file CV)
    q_idx = np.arange(N_QUARTERS)
    season = np.cos(2.0 * np.pi * (q_idx % 4) / 4.0)
    obs_temp_base = np.array([2.0, 10.0, 8.0, 11.0, 4.0, 14.0, 12.0])
    T_q = obs_temp_base[:, None] + 7.5 * season[None, :] + rng.normal(0.0, 2.0, size=(N_OBS, N_QUARTERS))
    D_q = np.clip(1.6 + 0.85 * season[None, :] + rng.normal(0.0, 0.45, size=(N_OBS, N_QUARTERS)), 0.15, None)
    T_ref = 8.5
    D_ref = 1.6
    age_ref = 6.0

    rows_obs = np.repeat(enc_obs, N_QUARTERS)
    rows_enc = np.repeat(np.arange(n_tot_enc), N_QUARTERS)
    rows_q = np.tile(q_idx, n_tot_enc)
    rows_sign = enc_sign_true[rows_enc]
    rows_T = T_q[rows_obs, rows_q]
    rows_D = D_q[rows_obs, rows_q]
    rows_age = enc_age_base[rows_enc] + rows_q * 0.25

    # Symmetrically balanced signed purge_flow_shift_pct within every observatory x sign
    rows_du = np.zeros(len(rows_obs))
    for i in range(N_OBS):
        for sgn in (1.0, -1.0):
            mask = (rows_obs == i) & (rows_sign == sgn)
            vals = rng.normal(0.0, 12.5, size=int(mask.sum()))
            vals = np.clip(vals, -25.0, 25.0)
            vals = vals - vals.mean()
            rows_du[mask] = vals

    log_mu = (
        S2_B0_OBS[rows_obs]
        + S2_B_TEMP * (rows_T - T_ref)
        + S2_B_DUST * (rows_D - D_ref)
        + S2_B_AGE * (rows_age - age_ref)
        + S2_B_ABS_DU * np.abs(rows_du)
        + S2_B_DIR_DU * (rows_sign * rows_du)
    )
    mu_q = np.exp(log_mu)
    drift_h = rng.gamma(S2_GAMMA_SHAPE, mu_q / S2_GAMMA_SHAPE)

    # 2027/28 active manifest: 20 distinct active enclosures strictly inside each observatory's own 36
    T_clim_2027 = np.array([T_q[i].reshape(N_YEARS, 4).mean(axis=0) for i in range(N_OBS)])
    D_clim_2027 = np.array([D_q[i].reshape(N_YEARS, 4).mean(axis=0) for i in range(N_OBS)])
    manifest_enc = []
    manifest_obs = []
    manifest_du = []
    manifest_age27 = []
    truth_hours = {}

    for i, name in enumerate(OBSERVATORIES):
        n_pos, n_neg, du27 = S2_MANIFEST_2027[name]
        assert n_pos + n_neg == N_ENC_ACTIVE
        assert n_pos <= N_ENC_HIST // 2 and n_neg <= N_ENC_HIST // 2
        pos_pool = np.where((enc_obs == i) & (enc_sign_true > 0.0))[0]
        neg_pool = np.where((enc_obs == i) & (enc_sign_true < 0.0))[0]
        active = np.sort(np.concatenate([pos_pool[:n_pos], neg_pool[:n_neg]]))
        assert len(active) == N_ENC_ACTIVE and len(set(active.tolist())) == N_ENC_ACTIVE
        assert np.all(enc_obs[active] == i)
        assert int(np.sum(enc_sign_true[active] > 0.0)) == n_pos
        assert int(np.sum(enc_sign_true[active] < 0.0)) == n_neg
        ages27 = enc_age_base[active] + N_YEARS
        manifest_enc.append(active)
        manifest_obs.append(np.full(len(active), i, dtype=int))
        manifest_du.append(np.full(len(active), du27, dtype=float))
        manifest_age27.append(ages27)

        tot = 0.0
        for q4 in range(4):
            lm = (
                S2_B0_OBS[i]
                + S2_B_TEMP * (T_clim_2027[i, q4] - T_ref)
                + S2_B_DUST * (D_clim_2027[i, q4] - D_ref)
                + S2_B_AGE * (ages27 + 0.25 * q4 - age_ref)
                + S2_B_ABS_DU * abs(du27)
                + S2_B_DIR_DU * (enc_sign_true[active] * du27)
            )
            tot += float(np.sum(np.exp(lm)))
        truth_hours[name] = tot

    return {
        "enc_obs": enc_obs,
        "enc_sign_true": enc_sign_true,
        "baro_wk": baro_wk,
        "supply_wk": supply_wk,
        "rows_obs": rows_obs,
        "rows_enc": rows_enc,
        "rows_q": rows_q,
        "rows_T": rows_T,
        "rows_D": rows_D,
        "rows_age": rows_age,
        "rows_du": rows_du,
        "drift_h": drift_h,
        "T_clim_2027": T_clim_2027,
        "D_clim_2027": D_clim_2027,
        "manifest_enc": np.concatenate(manifest_enc),
        "manifest_obs": np.concatenate(manifest_obs),
        "manifest_du": np.concatenate(manifest_du),
        "manifest_age27": np.concatenate(manifest_age27),
        "truth_hours": truth_hours,
    }


def _sim_step3(rng):
    W_t = np.zeros(N_HOURS_S3)
    innov_sd = SYNOPTIC_SD * math.sqrt(1.0 - SYNOPTIC_RHO ** 2)
    for t in range(1, N_HOURS_S3):
        W_t[t] = SYNOPTIC_RHO * W_t[t - 1] + rng.normal(0.0, innov_sd)

    obs_offset = np.array([1.8, -1.2, 0.9, -0.6, 1.4, -1.5, 0.7])
    noise = rng.normal(0.0, S3_SIGMA_OBS[:, None], size=(N_OBS, N_HOURS_S3))
    signal = np.zeros((N_OBS, N_HOURS_S3))

    ep_specs = []
    for i in range(N_OBS):
        target_tot = S3_SOLO_HOURS[i] * N_YEARS
        acc = 0.0
        while acc < target_tot:
            dur = int(rng.integers(10, 21))
            if acc + dur > target_tot + 5:
                dur = max(8, int(round(target_tot - acc)))
            ep_specs.append(("solo", i, -1, dur, 0, 0.0, False))
            acc += dur
    for o_i, v_i, ann_h, lag, gain, sub15_p in S3_CASCADES:
        target_tot = ann_h * N_YEARS
        acc = 0.0
        while acc < target_tot:
            dur = int(rng.integers(12, 22))
            if acc + dur > target_tot + 5:
                dur = max(10, int(round(target_tot - acc)))
            is_sub15 = bool(rng.random() < sub15_p)
            ep_specs.append(("cascade", o_i, v_i, dur, lag, gain, is_sub15))
            acc += dur
    for v_i, o_i, ann_h in S3_REVERSE_COOCCUR:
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
    # Exact float stride so episodes span smoothly from Jan 2022 through late Dec 2026 (zero trailing gap)
    slot_stride = (N_HOURS_S3 - 48) / float(n_eps)
    jitter_max = max(1, int(math.floor(slot_stride)) - 23)
    episodes = []
    true_hours_5yr = np.zeros(N_OBS)

    for idx, (kind, o_i, v_i, dur, lag, gain, is_sub15) in enumerate(ep_specs):
        slot_start = int(round(16.0 + idx * slot_stride))
        t0 = slot_start + int(rng.integers(0, jitter_max))
        if t0 + 24 >= N_HOURS_S3:
            t0 = N_HOURS_S3 - 25
        sgn_dir = 1.0 if rng.random() < 0.5 else -1.0
        true_hours_5yr[o_i] += dur

        alert_rows = []
        if kind == "solo":
            peak = float(rng.uniform(24.0, 34.0))
            ramp = 4
            for h in range(16):
                frac = min(1.0, (h + 1) / float(ramp)) if h < 12 else max(0.0, (16 - h) / 4.0)
                signal[o_i, t0 + h] += sgn_dir * peak * frac
            u = np.abs(signal[o_i, t0:t0 + 16] + noise[o_i, t0:t0 + 16])
            hits = np.where(u >= ALERT_THRESH_WM2)[0]
            alert_onset = t0 + (int(hits[0]) if len(hits) > 0 else 2)
            alert_rows.append({
                "obs": o_i,
                "alert_onset_h": alert_onset,
                "peak_wm2": float(np.max(u)),
                "peak_sign": int(sgn_dir),
            })
        elif kind == "cascade":
            peak_o = float(rng.uniform(11.8, 13.8)) if is_sub15 else float(rng.uniform(17.5, 20.0))
            ramp_o = 9
            prof_o = np.zeros(18)
            for h in range(18):
                if h < ramp_o:
                    prof_o[h] = peak_o * (h + 1) / float(ramp_o)
                elif h < 14:
                    prof_o[h] = peak_o
                else:
                    prof_o[h] = peak_o * (18 - h) / 4.0
            signal[o_i, t0:t0 + 18] += sgn_dir * prof_o

            prof_v = np.zeros(21)
            prof_v[lag:lag + 18] = gain * prof_o
            signal[v_i, t0:t0 + 21] += sgn_dir * prof_v

            obs_u_o = np.abs(signal[o_i, t0:t0 + 21] + noise[o_i, t0:t0 + 21])
            obs_u_v = np.abs(signal[v_i, t0:t0 + 21] + noise[v_i, t0:t0 + 21])

            v_hits = np.where(obs_u_v >= ALERT_THRESH_WM2)[0]
            v_onset = t0 + int(v_hits[0]) if len(v_hits) > 0 else t0 + lag + 2
            alert_rows.append({
                "obs": v_i,
                "alert_onset_h": v_onset,
                "peak_wm2": float(np.max(obs_u_v)),
                "peak_sign": int(sgn_dir),
            })
            if not is_sub15:
                o_hits = np.where(obs_u_o >= ALERT_THRESH_WM2)[0]
                o_onset = t0 + int(o_hits[0]) if len(o_hits) > 0 else t0 + 8
                alert_rows.append({
                    "obs": o_i,
                    "alert_onset_h": o_onset,
                    "peak_wm2": float(np.max(obs_u_o)),
                    "peak_sign": int(sgn_dir),
                })
        elif kind == "reverse":
            peak_first = float(rng.uniform(26.0, 34.0))
            for h in range(14):
                frac = min(1.0, (h + 1) / 3.0) if h < 10 else max(0.0, (14 - h) / 4.0)
                signal[o_i, t0 + h] += sgn_dir * peak_first * frac
            peak_second = float(rng.uniform(16.5, 19.0))
            for h in range(12):
                frac = min(1.0, (h + 1) / 3.0) if h < 8 else max(0.0, (12 - h) / 4.0)
                signal[v_i, t0 + 5 + h] += (-sgn_dir) * peak_second * frac

            u1 = np.abs(signal[o_i, t0:t0 + 20] + noise[o_i, t0:t0 + 20])
            u2 = np.abs(signal[v_i, t0:t0 + 20] + noise[v_i, t0:t0 + 20])
            h1 = np.where(u1 >= ALERT_THRESH_WM2)[0]
            h2 = np.where(u2 >= ALERT_THRESH_WM2)[0]
            alert_rows.append({
                "obs": o_i,
                "alert_onset_h": t0 + (int(h1[0]) if len(h1) > 0 else 1),
                "peak_wm2": float(np.max(u1)),
                "peak_sign": int(sgn_dir),
            })
            alert_rows.append({
                "obs": v_i,
                "alert_onset_h": t0 + (int(h2[0]) if len(h2) > 0 else 7),
                "peak_wm2": float(np.max(u2)),
                "peak_sign": int(-sgn_dir),
            })

        episodes.append({
            "ep_id": len(episodes) + 1,
            "kind": kind,
            "true_origin": o_i,
            "victim": v_i,
            "t0": t0,
            "duration_h": float(dur),
            "alerts": alert_rows,
        })

    residuals_hourly = obs_offset[:, None] + W_t[None, :] + signal + noise
    truth_hours = {
        OBSERVATORIES[i]: float((true_hours_5yr[i] / N_YEARS) * S3_DUTY_2027[i])
        for i in range(N_OBS)
    }

    return {
        "residuals_hourly": residuals_hourly,
        "W_t_true": W_t,
        "episodes": episodes,
        "duty_2027": S3_DUTY_2027.copy(),
        "truth_hours": truth_hours,
    }


def world(seed=SEED):
    # Independent per-step RNG streams (Step 1 stays byte-identical on seed; Steps 2 & 3 decoupled)
    rng1 = np.random.default_rng(seed)
    rng2 = np.random.default_rng(seed + 1000)
    rng3 = np.random.default_rng(seed + 2000)
    s1 = _sim_step1(rng1)
    s2 = _sim_step2(rng2)
    s3 = _sim_step3(rng3)
    return {"seed": seed, "s1": s1, "s2": s2, "s3": s3}


# ===========================================================================
# STEP 1 ESTIMATORS (MMPP vs Shortcuts & Variants)
# ===========================================================================

def _mmpp_nll(theta, dts, s0, s1, first_s, use_init=True, l2_reg=0.0):
    l01, l10, m0, m1 = np.exp(np.clip(theta, -10.0, 5.0))
    a = l01 + m0
    b = l10 + m1
    tr = -(a + b)
    disc = math.sqrt(max((a - b) ** 2 + 4.0 * l01 * l10, 1e-18))
    r1 = 0.5 * (tr + disc)
    r2 = 0.5 * (tr - disc)
    e1 = np.exp(np.clip(r1 * dts, -500.0, 0.0))
    e2 = np.exp(np.clip(r2 * dts, -500.0, 0.0))
    c1 = (e1 - e2) / disc
    e00 = ((-a - r2) * e1 - (-a - r1) * e2) / disc
    e01 = l01 * c1
    e10 = l10 * c1
    e11 = ((-b - r2) * e1 - (-b - r1) * e2) / disc
    f = np.where(
        (s0 == 0) & (s1 == 0), e00 * m0,
        np.where((s0 == 0) & (s1 == 1), e01 * m1,
        np.where((s0 == 1) & (s1 == 0), e10 * m0, e11 * m1))
    )
    nll = -float(np.sum(np.log(np.clip(f, 1e-30, None))))
    if use_init:
        pi1 = l01 / (l01 + l10)
        pi0 = 1.0 - pi1
        p_init = (pi1 * m1 if first_s == 1 else pi0 * m0) / (pi0 * m0 + pi1 * m1)
        nll -= math.log(max(p_init, 1e-15))
    if l2_reg > 0.0:
        nll += l2_reg * float(np.sum(theta ** 2))
    return nll


def fit_mmpp_station(obs_t, obs_s, use_init=True, start_frac=0.0, end_frac=1.0, l2_reg=0.0):
    if start_frac > 0.0 or end_frac < 1.0:
        t_lo = obs_t[0] + start_frac * (obs_t[-1] - obs_t[0])
        t_hi = obs_t[0] + end_frac * (obs_t[-1] - obs_t[0])
        keep = (obs_t >= t_lo) & (obs_t <= t_hi)
        obs_t = obs_t[keep]
        obs_s = obs_s[keep]
    dts = np.diff(obs_t)
    s0, s1 = obs_s[:-1], obs_s[1:]

    mean_rate = 1.0 / max(float(np.mean(dts)), 1e-3)
    g1 = float(np.mean(dts[s1 == 1])) if np.any(s1 == 1) else 1.0 / mean_rate
    g0 = float(np.mean(dts[s1 == 0])) if np.any(s1 == 0) else 1.0 / mean_rate
    st = np.log([0.02, 0.40, max(0.05, 1.0 / g0), max(0.05, 1.0 / g1)])
    res = minimize(
        _mmpp_nll, st, args=(dts, s0, s1, int(obs_s[0]), use_init, l2_reg),
        method="BFGS", options={"maxiter": 180, "gtol": 1e-5}
    )
    if not res.success:
        res2 = minimize(
            _mmpp_nll, res.x, args=(dts, s0, s1, int(obs_s[0]), use_init, l2_reg),
            method="Nelder-Mead", options={"maxiter": 600}
        )
        if res2.fun < res.fun:
            res = res2
    l01, l10, m0, m1 = np.exp(np.clip(res.x, -10.0, 5.0))
    return l01 / (l01 + l10), (l01, l10, m0, m1)


def _mmpp_pred_log_gap_ratio(l01, l10, m0, m1):
    A = np.array([[-(l01 + m0), l01], [l10, -(l10 + m1)]], dtype=float)
    M = np.diag([m0, m1])
    pi1 = l01 / (l01 + l10)
    pi0 = 1.0 - pi1
    pi_v = np.array([pi0 * m0, pi1 * m1], dtype=float)
    pi_v /= pi_v.sum()
    B = np.linalg.inv(-A)
    num = pi_v @ (B @ B) @ M
    edt0 = num[0] / pi_v[0]
    edt1 = num[1] / pi_v[1]
    return math.log(edt1 / edt0)


def fit_noninformative_ctmc(obs_t, obs_s):
    dts = np.diff(obs_t)
    s0, s1 = obs_s[:-1], obs_s[1:]
    def nll(theta):
        l01, l10 = np.exp(np.clip(theta, -10.0, 5.0))
        tot = l01 + l10
        pi1 = l01 / tot
        pi0 = 1.0 - pi1
        e = np.exp(-tot * dts)
        p00 = pi0 + pi1 * e
        p01 = pi1 * (1.0 - e)
        p10 = pi0 * (1.0 - e)
        p11 = pi1 + pi0 * e
        p = np.where((s0 == 0) & (s1 == 0), p00,
            np.where((s0 == 0) & (s1 == 1), p01,
            np.where((s0 == 1) & (s1 == 0), p10, p11)))
        return -float(np.sum(np.log(np.clip(p, 1e-15, 1.0))))
    res = minimize(nll, np.log([0.02, 0.35]), method="Nelder-Mead")
    l01, l10 = np.exp(np.clip(res.x, -10.0, 5.0))
    return l01 / (l01 + l10)


def eval_step1(W):
    s1 = W["s1"]
    H27 = s1["H_2027"]

    golden = {}
    mmpp_params = {}
    v_noinit = {}
    v_seasonal = {}
    v_reg = {}
    v_half_avg = {}

    raw_share = {}
    locf_route = {}
    mid_route = {}
    ctmc_route = {}
    over_route = {}
    cutoff_routes = {6.0: {}, 12.0: {}, 24.0: {}}

    obs_log_gap_ratio = {}
    mmpp_log_gap_ratio = {}

    for i, name in enumerate(OBSERVATORIES):
        ot, os_ = s1["checks"][name]
        dts = np.diff(ot)
        g_pi1, pars = fit_mmpp_station(ot, os_, use_init=True)
        golden[name] = g_pi1 * H27[i]
        mmpp_params[name] = pars

        # Defensible full-5-year non-truncating MMPP rebuilds:
        #   V1_1: conditional likelihood (omitting stationary p_init(s0))
        #   V1_2: split-half (2022-mid24 vs mid24-2026 fitted separately and averaged, full 5yr!)
        #   V1_3: weakly regularized MAP MMPP (l2_reg = 0.02)
        #   V1_4: seasonal-stratified MMPP (Austral Summer vs Austral Winter half-years averaged, full 5yr!)
        v_noinit[name] = fit_mmpp_station(ot, os_, use_init=False)[0] * H27[i]
        p_h1 = fit_mmpp_station(ot, os_, start_frac=0.0, end_frac=0.50)[0]
        p_h2 = fit_mmpp_station(ot, os_, start_frac=0.50, end_frac=1.0)[0]
        v_half_avg[name] = 0.5 * (p_h1 + p_h2) * H27[i]
        v_reg[name] = fit_mmpp_station(ot, os_, l2_reg=0.02)[0] * H27[i]
        # Austral Summer (odd half-years) vs Winter (even half-years) split across all 5 years
        yr_len = s1["H_hist"][i]
        phase = (ot % yr_len) / yr_len
        # Fit on all transitions falling wholly inside summer (phase < 0.5) vs winter (phase >= 0.5)
        dts_all = np.diff(ot)
        s0_all, s1_all = os_[:-1], os_[1:]
        same_sum = (phase[:-1] < 0.5) & (phase[1:] < 0.5) & (dts_all < 200.0)
        same_win = (phase[:-1] >= 0.5) & (phase[1:] >= 0.5) & (dts_all < 200.0)
        def _fit_masked(mask):
            d_m, a_m, b_m = dts_all[mask], s0_all[mask], s1_all[mask]
            st = np.log(list(pars))
            r = minimize(_mmpp_nll, st, args=(d_m, a_m, b_m, int(a_m[0]), False, 0.0), method="BFGS", options={"maxiter": 120})
            l01_, l10_, _, _ = np.exp(np.clip(r.x, -10.0, 5.0))
            return l01_ / (l01_ + l10_)
        v_seasonal[name] = 0.5 * (_fit_masked(same_sum) + _fit_masked(same_win)) * H27[i]

        raw_p = float(np.mean(os_))
        raw_share[name] = raw_p * H27[i]
        locf_p = float(np.sum(dts * os_[:-1]) / np.sum(dts))
        nocb_p = float(np.sum(dts * os_[1:]) / np.sum(dts))
        mid_p = 0.5 * (locf_p + nocb_p)
        locf_route[name] = locf_p * H27[i]
        mid_route[name] = mid_p * H27[i]
        ctmc_route[name] = fit_noninformative_ctmc(ot, os_) * H27[i]

        g1 = float(np.mean(dts[os_[1:] == 1]))
        g0 = float(np.mean(dts[os_[1:] == 0]))
        gr = g1 / g0
        obs_log_gap_ratio[name] = math.log(gr)
        mmpp_log_gap_ratio[name] = _mmpp_pred_log_gap_ratio(*pars)

        # Over-correction: pushes the fitted MMPP log-odds correction 3.45x past its fitted value
        logit_raw = math.log(max(raw_p, 1e-6) / max(1.0 - raw_p, 1e-6))
        logit_g = math.log(max(g_pi1, 1e-6) / max(1.0 - g_pi1, 1e-6))
        logit_over = logit_raw + 3.45 * (logit_g - logit_raw)
        p_over = 1.0 / (1.0 + math.exp(-max(-12.0, min(12.0, logit_over))))
        over_route[name] = p_over * H27[i]

        # Cutoff routes: thin out short inter-check gaps (< cut_h) then compute check-fail share
        for cut_h in cutoff_routes:
            keep = np.ones(len(ot), dtype=bool)
            last_t = ot[0]
            for k in range(1, len(ot)):
                if ot[k] - last_t < cut_h:
                    keep[k] = False
                else:
                    last_t = ot[k]
            cutoff_routes[cut_h][name] = float(np.mean(os_[keep])) * H27[i]

    f1_truth = obs_log_gap_ratio["Pampa Salar"] - obs_log_gap_ratio["Vallenar Basin"]
    f1_golden = mmpp_log_gap_ratio["Pampa Salar"] - mmpp_log_gap_ratio["Vallenar Basin"]

    return {
        "golden": golden,
        "variants": [golden, v_noinit, v_seasonal, v_reg, v_half_avg],
        "hurried": raw_share,
        "direct": raw_share,
        "rigorous": ctmc_route,
        "locf": locf_route,
        "midpoint": mid_route,
        "over": over_route,
        "one_fact": mid_route,
        "cutoffs": cutoff_routes,
        "f1_obs": f1_truth,
        "f1_golden": f1_golden,
        "f1_rivals": {"raw": 0.0, "locf": 0.0, "ctmc": 0.0},
        "mmpp_params": mmpp_params,
    }


# ===========================================================================
# STEP 2 ESTIMATORS (Manifold Pressure-Sign Interaction vs Unsigned / Pooled)
# ===========================================================================

def _fit_gamma_log_glm(X, y, l2=1e-6):
    w0 = np.linalg.lstsq(X, np.log(np.clip(y, 1e-4, None)), rcond=None)[0]
    def nll_and_grad(w):
        eta = np.clip(X @ w, -12.0, 12.0)
        mu = np.exp(eta)
        loss = float(np.sum(eta + y / mu)) + 0.5 * l2 * float(np.sum(w ** 2))
        grad = X.T @ (1.0 - y / mu) + l2 * w
        return loss, grad
    res = minimize(nll_and_grad, w0, jac=True, method="L-BFGS-B")
    return res.x


def _build_X_s2(obs, T, D, age, du, dir_feat=None, per_obs_dir=False, include_signed=False):
    obs_oh = np.eye(N_OBS)[obs]
    cols = [obs_oh, T[:, None], D[:, None], age[:, None], np.abs(du)[:, None]]
    if include_signed:
        cols.append(du[:, None])
    if dir_feat is not None:
        if per_obs_dir:
            cols.append(obs_oh * dir_feat[:, None])
        else:
            cols.append(dir_feat[:, None])
    return np.hstack(cols)


def _predict_s2_2027(w, s2, enc_dir_27, per_obs_dir=False, include_signed=False, smearing=1.0):
    out = {}
    m_enc = s2["manifest_enc"]
    m_obs = s2["manifest_obs"]
    m_du = s2["manifest_du"]
    m_age27 = s2["manifest_age27"]
    for i, name in enumerate(OBSERVATORIES):
        mask = m_obs == i
        eids = m_enc[mask]
        du27 = m_du[mask]
        ages = m_age27[mask]
        tot = 0.0
        for q4 in range(4):
            Tq = np.full(len(eids), s2["T_clim_2027"][i, q4])
            Dq = np.full(len(eids), s2["D_clim_2027"][i, q4])
            aq = ages + 0.25 * q4
            df = None if enc_dir_27 is None else enc_dir_27[eids] * du27
            Xq = _build_X_s2(
                np.full(len(eids), i, dtype=int), Tq, Dq, aq, du27,
                dir_feat=df, per_obs_dir=per_obs_dir, include_signed=include_signed
            )
            tot += float(np.sum(np.exp(Xq @ w) * smearing))
        out[name] = tot
    return out


def eval_step2(W):
    s2 = W["s2"]
    obs = s2["rows_obs"]
    enc = s2["rows_enc"]
    q = s2["rows_q"]
    T = s2["rows_T"]
    D = s2["rows_D"]
    age = s2["rows_age"]
    du = s2["rows_du"]
    y = s2["drift_h"]

    dp_enc_mean = np.mean(s2["supply_wk"] - s2["baro_wk"], axis=1)
    enc_sign_hat = np.where(dp_enc_mean >= 0.0, 1.0, -1.0)
    dp_norm = dp_enc_mean / float(np.mean(np.abs(dp_enc_mean)))

    X_g = _build_X_s2(obs, T, D, age, du, dir_feat=enc_sign_hat[enc] * du)
    w_g = _fit_gamma_log_glm(X_g, y)
    golden = _predict_s2_2027(w_g, s2, enc_sign_hat)

    w_ols = np.linalg.lstsq(X_g, np.log(y), rcond=None)[0]
    smear = float(np.mean(np.exp(np.log(y) - X_g @ w_ols)))
    v_ols = _predict_s2_2027(w_ols, s2, enc_sign_hat, smearing=smear)

    X_cont = _build_X_s2(obs, T, D, age, du, dir_feat=dp_norm[enc] * du)
    w_cont = _fit_gamma_log_glm(X_cont, y)
    v_cont = _predict_s2_2027(w_cont, s2, dp_norm)

    X_po = _build_X_s2(obs, T, D, age, du, dir_feat=enc_sign_hat[enc] * du, per_obs_dir=True)
    w_po = _fit_gamma_log_glm(X_po, y)
    v_po = _predict_s2_2027(w_po, s2, enc_sign_hat, per_obs_dir=True)

    m4 = q >= 4
    w_4yr = _fit_gamma_log_glm(X_g[m4], y[m4])
    v_4yr = _predict_s2_2027(w_4yr, s2, enc_sign_hat)

    X_abs = _build_X_s2(obs, T, D, age, du, dir_feat=None, include_signed=False)
    w_abs = _fit_gamma_log_glm(X_abs, y)
    hurried = _predict_s2_2027(w_abs, s2, None)

    X_rig = _build_X_s2(obs, T, D, age, du, dir_feat=None, include_signed=True)
    w_rig = _fit_gamma_log_glm(X_rig, y)
    rigorous = _predict_s2_2027(w_rig, s2, None, include_signed=True)

    direct = {}
    for i, name in enumerate(OBSERVATORIES):
        mean_enc_q = float(np.mean(y[obs == i]))
        direct[name] = mean_enc_q * 4.0 * N_ENC_ACTIVE

    # One-fact shortcut: splits by raw supply_kpa > network median (confounded by 36 kPa elevation!)
    supply_enc_mean = np.mean(s2["supply_wk"], axis=1)
    alt_sign = np.where(supply_enc_mean >= float(np.median(supply_enc_mean)), 1.0, -1.0)
    X_ofs = _build_X_s2(obs, T, D, age, du, dir_feat=alt_sign[enc] * du)
    w_ofs = _fit_gamma_log_glm(X_ofs, y)
    one_fact = _predict_s2_2027(w_ofs, s2, alt_sign)

    # Over-corrected side: doubles directional slope and applies majority sign uniformly to every enclosure
    w_over = w_g.copy()
    w_over[-1] *= 2.10
    maj_sign = enc_sign_hat.copy()
    for i in range(N_OBS):
        m = s2["manifest_obs"] == i
        eids = s2["manifest_enc"][m]
        maj = 1.0 if np.mean(enc_sign_hat[eids]) >= 0 else -1.0
        maj_sign[eids] = maj
    over = _predict_s2_2027(w_over, s2, maj_sign)

    cutoffs = {}
    for cut in (8.0, 12.0, 16.0):
        mc = np.abs(du) >= cut
        wc = _fit_gamma_log_glm(X_rig[mc], y[mc])
        cutoffs[cut] = _predict_s2_2027(wc, s2, None, include_signed=True)

    y_pred_abs = np.exp(X_abs @ w_abs)
    r2_abs = 1.0 - float(np.sum((np.log(y) - np.log(y_pred_abs)) ** 2) / np.sum((np.log(y) - np.mean(np.log(y))) ** 2))
    beta_rig = np.linalg.lstsq(X_rig, np.log(y), rcond=None)[0]
    resid_rig = np.log(y) - X_rig @ beta_rig
    cov_rig = np.linalg.inv(X_rig.T @ X_rig) * (float(np.sum(resid_rig ** 2)) / (len(y) - X_rig.shape[1]))
    t_signed_pooled = float(beta_rig[-1] / math.sqrt(cov_rig[-1, -1]))

    oot = q >= 12
    s_du_oot = enc_sign_hat[enc[oot]] * du[oot]
    hi = s_du_oot >= 10.0
    lo = s_du_oot <= -10.0
    base_res = np.log(y[oot]) - (X_abs[oot] @ w_abs)
    f2_obs = float(np.mean(base_res[hi]) - np.mean(base_res[lo]))
    pred_g_oot = (X_g[oot] @ w_g) - (X_abs[oot] @ w_abs)
    f2_golden = float(np.mean(pred_g_oot[hi]) - np.mean(pred_g_oot[lo]))
    pred_rig_oot = (X_rig[oot] @ w_rig) - (X_abs[oot] @ w_abs)
    f2_rig = float(np.mean(pred_rig_oot[hi]) - np.mean(pred_rig_oot[lo]))

    return {
        "golden": golden,
        "variants": [golden, v_ols, v_cont, v_po, v_4yr],
        "hurried": hurried,
        "direct": direct,
        "rigorous": rigorous,
        "one_fact": one_fact,
        "over": over,
        "cutoffs": cutoffs,
        "r2_abs": r2_abs,
        "t_signed_pooled": t_signed_pooled,
        "f2_obs": f2_obs,
        "f2_golden": f2_golden,
        "f2_rivals": {"unsigned_glm": 0.0, "pooled_signed_glm": f2_rig, "direct_hist_mean": 0.0},
    }


# ===========================================================================
# STEP 3 ESTIMATORS (De-Synopted Own-Norm Onset Dating vs Alert/Peak Shortcuts)
# ===========================================================================

def _desynopt(R, method="median"):
    if method == "median":
        W_hat = np.median(R, axis=0)
        return R - W_hat[None, :]
    elif method == "loo_median":
        # Leave-one-out cross-observatory median across the other 6 observatories
        U = np.empty_like(R)
        for i in range(N_OBS):
            others = np.delete(R, i, axis=0)
            U[i] = R[i] - np.median(others, axis=0)
        return U
    elif method == "trimmed":
        sR = np.sort(R, axis=0)
        W_hat = np.mean(sR[1:-1, :], axis=0)
        return R - W_hat[None, :]
    elif method == "huber":
        # Iteratively reweighted Huber M-estimator across the 7 observatories per hour (robust to cascade spikes!)
        W_hat = np.median(R, axis=0)
        delta = 4.5
        for _ in range(5):
            r = R - W_hat[None, :]
            wt = np.where(np.abs(r) <= delta, 1.0, delta / np.maximum(np.abs(r), 1e-6))
            W_hat = np.sum(wt * R, axis=0) / np.sum(wt, axis=0)
        return R - W_hat[None, :]
    else:
        raise ValueError(method)


def _quiet_stats(U, alert_mask, method="mad"):
    mu = np.zeros(N_OBS)
    sd = np.zeros(N_OBS)
    for i in range(N_OBS):
        q = U[i, ~alert_mask[i]]
        if method == "mad":
            m = float(np.median(q))
            s = 1.4826 * float(np.median(np.abs(q - m)))
        elif method == "iqr":
            m = float(np.median(q))
            s = float(np.quantile(q, 0.75) - np.quantile(q, 0.25)) / 1.34898
        elif method == "trimmed_sd":
            lo, hi = np.quantile(q, [0.02, 0.98])
            qt = q[(q >= lo) & (q <= hi)]
            m = float(np.mean(qt))
            s = float(np.std(qt)) / 0.935
        else:
            raise ValueError(method)
        mu[i], sd[i] = m, max(s, 0.2)
    return mu, sd


def _attribute_own_norm(W, desyn="median", scale_m="mad", z_crit=3.5, cusum=False, win_before=9, win_after=10):
    s3 = W["s3"]
    R = s3["residuals_hourly"]
    eps = s3["episodes"]
    duty = s3["duty_2027"]

    alert_mask = np.zeros((N_OBS, N_HOURS_S3), dtype=bool)
    for ep in eps:
        t_first = min(a["alert_onset_h"] for a in ep["alerts"])
        lo = max(0, t_first - 10)
        hi = min(N_HOURS_S3, t_first + 22)
        alert_mask[:, lo:hi] = True

    U = _desynopt(R, method=desyn)
    mu, sd = _quiet_stats(U, alert_mask, method=scale_m)
    Z = (U - mu[:, None]) / sd[:, None]

    totals = np.zeros(N_OBS)
    same_sign_leads = []
    for ep in eps:
        t_first = min(a["alert_onset_h"] for a in ep["alerts"])
        w_lo = max(0, t_first - win_before)
        w_hi = min(N_HOURS_S3, t_first + win_after)
        win = np.abs(Z[:, w_lo:w_hi])

        onsets = {}
        for i in range(N_OBS):
            arr = win[i]
            if cusum:
                cs = 0.0
                hit = None
                for k in range(len(arr)):
                    cs = max(0.0, cs + arr[k] - 1.5)
                    if cs >= 5.5 and arr[k] >= 2.5:
                        hit = k
                        break
                if hit is not None:
                    onsets[i] = w_lo + hit
            else:
                hit = None
                for k in range(len(arr) - 1):
                    if arr[k] >= z_crit and arr[k + 1] >= z_crit:
                        hit = k
                        break
                if hit is not None:
                    onsets[i] = w_lo + hit

        if onsets:
            best_obs = min(onsets.keys(), key=lambda i: (onsets[i], -abs(Z[i, onsets[i]])))
        else:
            best_obs = min(ep["alerts"], key=lambda a: a["alert_onset_h"])["obs"]
        totals[best_obs] += ep["duration_h"]

        # Same-sign dual-alert coupled episodes (Huasco & Taltal moving in same physical polarity)
        a_map = {a["obs"]: a for a in ep["alerts"]}
        h_i, t_i = OBS_IDX["Huasco Bench"], OBS_IDX["Taltal Bluff"]
        if h_i in a_map and t_i in a_map and a_map[h_i]["peak_sign"] == a_map[t_i]["peak_sign"]:
            if h_i in onsets and t_i in onsets:
                same_sign_leads.append(float(onsets[t_i] - onsets[h_i]))

    res = {OBSERVATORIES[i]: float((totals[i] / N_YEARS) * duty[i]) for i in range(N_OBS)}
    return res, U, Z, float(np.mean(same_sign_leads)) if same_sign_leads else 0.0


def eval_step3(W):
    s3 = W["s3"]
    R = s3["residuals_hourly"]
    eps = s3["episodes"]
    duty = s3["duty_2027"]

    golden, U_g, Z_g, lead_g = _attribute_own_norm(W, desyn="median", scale_m="mad", z_crit=3.5, cusum=False)
    v_trim, _, _, _ = _attribute_own_norm(W, desyn="trimmed", scale_m="iqr", z_crit=3.0, cusum=False)
    v_huber, _, _, _ = _attribute_own_norm(W, desyn="huber", scale_m="trimmed_sd", z_crit=4.0, cusum=False)
    v_cusum, _, _, _ = _attribute_own_norm(W, desyn="median", scale_m="mad", z_crit=3.5, cusum=True)
    v_loo, _, _, _ = _attribute_own_norm(W, desyn="loo_median", scale_m="mad", z_crit=3.5, cusum=False)
    v_win10, _, _, _ = _attribute_own_norm(W, desyn="median", scale_m="mad", z_crit=3.5, cusum=False, win_before=10, win_after=6)

    tot_direct = np.zeros(N_OBS)
    tot_earliest = np.zeros(N_OBS)
    tot_peak = np.zeros(N_OBS)
    tot_ofs = np.zeros(N_OBS)
    tot_over = np.zeros(N_OBS)
    upstream_of = {
        OBS_IDX["Taltal Bluff"]: OBS_IDX["Huasco Bench"],
        OBS_IDX["Pampa Salar"]: OBS_IDX["Copiapo Mesa"],
        OBS_IDX["Vallenar Basin"]: OBS_IDX["Elqui Ridge"],
    }

    alert_lead_same_sign = []
    h_i, t_i = OBS_IDX["Huasco Bench"], OBS_IDX["Taltal Bluff"]

    for ep in eps:
        d = ep["duration_h"]
        alerts = ep["alerts"]
        for a in alerts:
            tot_direct[a["obs"]] += d
        first_a = min(alerts, key=lambda a: (a["alert_onset_h"], -a["peak_wm2"]))
        tot_earliest[first_a["obs"]] += d
        peak_a = max(alerts, key=lambda a: a["peak_wm2"])
        tot_peak[peak_a["obs"]] += d

        if len(alerts) >= 2:
            quiet_a = min(alerts, key=lambda a: a["peak_wm2"])
            tot_ofs[quiet_a["obs"]] += d
        else:
            tot_ofs[alerts[0]["obs"]] += d

        # Over-correction: blindly shifts ALL alerts at noisy sites (including solo & reverse faults)
        # AND re-credits double-counted hours to upstream origins -> overshoots Copiapo/Vallenar/Huasco
        if first_a["obs"] in upstream_of:
            tot_over[upstream_of[first_a["obs"]]] += d * 1.45
        else:
            tot_over[first_a["obs"]] += d

        a_map = {a["obs"]: a for a in alerts}
        if h_i in a_map and t_i in a_map and a_map[h_i]["peak_sign"] == a_map[t_i]["peak_sign"]:
            alert_lead_same_sign.append(float(a_map[t_i]["alert_onset_h"] - a_map[h_i]["alert_onset_h"]))

    cutoffs = {}
    R_centered = R - np.median(R, axis=1, keepdims=True)
    for w_cut in (8.0, 12.0, 16.0):
        tot_c = np.zeros(N_OBS)
        for ep in eps:
            t_first = min(a["alert_onset_h"] for a in ep["alerts"])
            w_lo = max(0, t_first - 8)
            w_hi = min(N_HOURS_S3, t_first + 8)
            best_t, best_o = 10**9, min(ep["alerts"], key=lambda a: a["alert_onset_h"])["obs"]
            for i in range(N_OBS):
                hits = np.where(np.abs(R_centered[i, w_lo:w_hi]) >= w_cut)[0]
                if len(hits) > 0 and hits[0] < best_t:
                    best_t = int(hits[0])
                    best_o = i
            tot_c[best_o] += ep["duration_h"]
        cutoffs[w_cut] = {OBSERVATORIES[i]: float((tot_c[i] / N_YEARS) * duty[i]) for i in range(N_OBS)}

    def _to_dict(arr):
        return {OBSERVATORIES[i]: float((arr[i] / N_YEARS) * duty[i]) for i in range(N_OBS)}

    # Falsification F3: de-synopted lag-3 CCF asymmetry on Huasco->Taltal
    # Golden predicts positive causal transfer asymmetry matched by the golden-attributed Huasco-origin windows;
    # earliest-alert / peak-deviation rivals attribute causality Taltal->Huasco (predicting opposite-sign asymmetry).
    c_fwd = float(np.corrcoef(U_g[h_i, :-3], U_g[t_i, 3:])[0, 1])
    c_bwd = float(np.corrcoef(U_g[h_i, 3:], U_g[t_i, :-3])[0, 1])
    ccf_asym = c_fwd - c_bwd
    # Compute asymmetry on the windows attributed to Huasco vs Taltal by each method
    mask_h_gold = np.zeros(N_HOURS_S3, dtype=bool)
    for ep in eps:
        t_first = min(a["alert_onset_h"] for a in ep["alerts"])
        w_lo = max(0, t_first - 9)
        w_hi = min(N_HOURS_S3, t_first + 20)
        # Re-use same-sign own-norm attribution for golden predicted asymmetry
        a_obs = {a["obs"] for a in ep["alerts"]}
        if h_i in a_obs or t_i in a_obs:
            mask_h_gold[w_lo:w_hi] = True
    # Linear causal transfer model u_T(t) = g_hat * u_H(t - 3) fitted on masked episode hours
    uH_lag = U_g[h_i, :-3][mask_h_gold[3:]]
    uT_cur = U_g[t_i, 3:][mask_h_gold[3:]]
    g_hat = float(np.dot(uH_lag, uT_cur) / max(float(np.dot(uH_lag, uH_lag)), 1e-6))
    uT_pred = np.zeros_like(U_g[t_i])
    uT_pred[3:] = np.where(mask_h_gold[3:], g_hat * U_g[h_i, :-3], 0.0)
    # Match total variance using observed residual noise variance
    res_sd = float(np.std(U_g[t_i] - uT_pred))
    denom_g = math.sqrt(float(np.var(U_g[h_i])) * (float(np.var(uT_pred)) + res_sd ** 2))
    cov_fwd_g = float(np.mean((U_g[h_i, :-3] - np.mean(U_g[h_i, :-3])) * (uT_pred[3:] - np.mean(uT_pred[3:]))))
    cov_bwd_g = float(np.mean((U_g[h_i, 3:] - np.mean(U_g[h_i, 3:])) * (uT_pred[:-3] - np.mean(uT_pred[:-3]))))
    ccf_asym_golden = (cov_fwd_g - cov_bwd_g) / max(denom_g, 1e-6)
    obs_alert_lead = float(np.mean(alert_lead_same_sign)) if alert_lead_same_sign else -1.0

    return {
        "golden": golden,
        "variants": [golden, v_trim, v_huber, v_cusum, v_loo, v_win10],
        "hurried": _to_dict(tot_peak),
        "direct": _to_dict(tot_direct),
        "rigorous": _to_dict(tot_earliest),
        "one_fact": _to_dict(tot_ofs),
        "over": _to_dict(tot_over),
        "cutoffs": cutoffs,
        "ccf_asym_ht": ccf_asym,
        "ccf_asym_golden": ccf_asym_golden,
        "f3_obs_lead": lead_g,
        "f3_alert_lead": obs_alert_lead,
    }


# ===========================================================================
# COMBINE INTO CORELIB SPEC
# ===========================================================================

def _sum3(d1, d2, d3):
    return {name: float(d1[name] + d2[name] + d3[name]) for name in OBSERVATORIES}


def evaluate(W):
    r1 = eval_step1(W)
    r2 = eval_step2(W)
    r3 = eval_step3(W)

    truth = _sum3(W["s1"]["truth_hours"], W["s2"]["truth_hours"], W["s3"]["truth_hours"])
    golden = _sum3(r1["golden"], r2["golden"], r3["golden"])

    # Full 4 x 4 x 6 = 96 Cartesian variant battery (including LOO-Med/MAD and [-10,+6] window on S3)
    v1s = r1["variants"][:4]
    v2s = r2["variants"][:4]
    v3s = r3["variants"][:6]
    fam_total = {name: [] for name in OBSERVATORIES}
    fam_s1 = {name: [] for name in OBSERVATORIES}
    fam_s2 = {name: [] for name in OBSERVATORIES}
    fam_s3 = {name: [] for name in OBSERVATORIES}
    for a in v1s:
        for b in v2s:
            for c in v3s:
                for name in OBSERVATORIES:
                    fam_total[name].append(float(a[name] + b[name] + c[name]))
                    fam_s1[name].append(float(a[name]))
                    fam_s2[name].append(float(b[name]))
                    fam_s3[name].append(float(c[name]))

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    h1, h2, h3 = r1["hurried"], r2["hurried"], r3["hurried"]
    lat = {
        "S1": _sum3(h1, g2, g3),
        "S2": _sum3(g1, h2, g3),
        "S3": _sum3(g1, g2, h3),
        "S1+S2": _sum3(h1, h2, g3),
        "S1+S3": _sum3(h1, g2, h3),
        "S2+S3": _sum3(g1, h2, h3),
        "S1+S2+S3": _sum3(h1, h2, h3),
    }

    direct_tot = _sum3(r1["direct"], r2["direct"], r3["direct"])
    rigorous_tot = _sum3(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    generous_s1 = {m: r1["over"][m] * 1.04 for m in OBSERVATORIES}
    generous_s2 = {m: r2["over"][m] * 1.04 for m in OBSERVATORIES}
    generous_s3 = {m: r3["over"][m] * 1.04 for m in OBSERVATORIES}
    generous_tot = _sum3(generous_s1, generous_s2, generous_s3)

    hedge_s1, hedge_s2, hedge_s3 = r1["direct"], r2["direct"], r3["direct"]
    hedge_tot = _sum3(hedge_s1, hedge_s2, hedge_s3)

    cut_s1_def = r1["cutoffs"][12.0]
    cut_s2_def = r2["cutoffs"][12.0]
    cut_s3_def = r3["cutoffs"][12.0]
    cutoff_tot = _sum3(cut_s1_def, cut_s2_def, cut_s3_def)

    run_routes = {
        "generous": generous_tot,
        "calibrated": {
            "none": "No shipped file observes continuous-time true calibration occupancy, latent enclosure pressure-sign response, or unpropagated spectral fault ground truth; falsification checks F1-F3 test closed-archive signatures without covering the target."
        },
        "hedge": hedge_tot,
        "cutoff": cutoff_tot,
        "cutoff:gap_6h": _sum3(r1["cutoffs"][6.0], cut_s2_def, cut_s3_def),
        "cutoff:gap_24h": _sum3(r1["cutoffs"][24.0], cut_s2_def, cut_s3_def),
        "cutoff:shift_8pct": _sum3(cut_s1_def, r2["cutoffs"][8.0], cut_s3_def),
        "cutoff:shift_16pct": _sum3(cut_s1_def, r2["cutoffs"][16.0], cut_s3_def),
        "cutoff:raw_8wm2": _sum3(cut_s1_def, cut_s2_def, r3["cutoffs"][8.0]),
        "cutoff:raw_16wm2": _sum3(cut_s1_def, cut_s2_def, r3["cutoffs"][16.0]),
        "hedge:locf_s1": _sum3(r1["locf"], r2["hurried"], r3["rigorous"]),
        "hedge:mid_s1": _sum3(r1["midpoint"], r2["hurried"], r3["rigorous"]),
    }

    # Composite closed-archive falsification check (normalized RMS discrepancy across F1, F2, F3)
    f1_obs, f1_g = r1["f1_obs"], r1["f1_golden"]
    f2_obs, f2_g = r2["f2_obs"], r2["f2_golden"]
    f3_obs, f3_g = r3["ccf_asym_ht"], r3["ccf_asym_golden"]

    def _fal_err(p1, p2, p3):
        e1 = (p1 - f1_obs) / max(abs(f1_obs), 1e-6)
        e2 = (p2 - f2_obs) / max(abs(f2_obs), 1e-6)
        e3 = (p3 - f3_obs) / max(abs(f3_obs), 1e-6)
        return math.sqrt((e1 ** 2 + e2 ** 2 + e3 ** 2) / 3.0)

    fal_golden = _fal_err(f1_g, f2_g, f3_g)
    fal_hurried = _fal_err(0.0, 0.0, -f3_g)
    fal_rigorous = _fal_err(0.0, r2["f2_rivals"]["pooled_signed_glm"], -f3_g)
    fal_direct = _fal_err(0.0, 0.0, 0.0)

    def _band_for(gval, fam_list):
        lo = min(min(fam_list), gval)
        hi = max(max(fam_list), gval)
        w = hi - lo
        lo = min(lo - 0.25 * w, gval * (1.0 - 0.03))
        hi = max(hi + 0.25 * w, gval * (1.0 + 0.03))
        return [round(lo, 2), round(hi, 2)]

    def _mk_fig(fid, step, name, g_dict, h_dict, rig_dict, fam_dict, gen_dict, hed_dict, cut_dict, own_stump):
        lat_f = {}
        for k in lat:
            stumps_lost = k.split("+")
            lat_f[k] = float(h_dict[name] if own_stump in stumps_lost else g_dict[name])
        return {
            "id": fid,
            "step": step,
            "weight": 1.0,
            "golden": float(g_dict[name]),
            "family": list(fam_dict[name]),
            "band": _band_for(float(g_dict[name]), fam_dict[name]),
            "lattice": lat_f,
            "routes": {
                "rigorous": float(rig_dict[name]),
                "generous": float(gen_dict[name]),
                "hedge": float(hed_dict[name]),
                "cutoff": float(cut_dict[name]),
            },
        }

    figures = [
        _mk_fig("F1_PampaSalar_Pyranometer", "R1", "Pampa Salar", g1, h1, r1["rigorous"], fam_s1, generous_s1, hedge_s1, cut_s1_def, "S1"),
        _mk_fig("F2_VallenarBasin_Pyranometer", "R1", "Vallenar Basin", g1, h1, r1["rigorous"], fam_s1, generous_s1, hedge_s1, cut_s1_def, "S1"),
        _mk_fig("F3_ElquiRidge_EnclosureDrift", "R2", "Elqui Ridge", g2, h2, r2["rigorous"], fam_s2, generous_s2, hedge_s2, cut_s2_def, "S2"),
        _mk_fig("F4_CopiapoMesa_EnclosureDrift", "R2", "Copiapo Mesa", g2, h2, r2["rigorous"], fam_s2, generous_s2, hedge_s2, cut_s2_def, "S2"),
        _mk_fig("F5_HuascoBench_SpectralFaults", "R3", "Huasco Bench", g3, h3, r3["rigorous"], fam_s3, generous_s3, hedge_s3, cut_s3_def, "S3"),
        _mk_fig("F6_TaltalBluff_SpectralFaults", "R3", "Taltal Bluff", g3, h3, r3["rigorous"], fam_s3, generous_s3, hedge_s3, cut_s3_def, "S3"),
    ]

    members = {}
    for name in OBSERVATORIES:
        members[name] = {
            "lines": [LINE],
            "truth": truth[name],
            "golden": golden[name],
            "family": fam_total[name],
            "routes": {
                "direct": direct_tot[name],
                "rigorous": rigorous_tot[name],
            },
        }

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "Pampa Salar",
            "said_out_loud": "Pyranometer verification checks arrive at continuous-time state-dependent rates that accelerate during faults at polled sites and drop during faults at uplink-throttled sites.",
            "steps_left": 4,
            "precedents": ["L22", "L28", "N05"],
            "sides": {"over": _sum3(r1["over"], g2, g3)},
            "one_fact_shortcut": {
                "members": _sum3(r1["one_fact"], g2, g3),
                "figures": {
                    "F1_PampaSalar_Pyranometer": float(r1["one_fact"]["Pampa Salar"]),
                    "F2_VallenarBasin_Pyranometer": float(r1["one_fact"]["Vallenar Basin"]),
                },
            },
        },
        "S2": {
            "axis": "against",
            "opens": "Elqui Ridge",
            "said_out_loud": "Positively pressurized and negatively pressurized pyrheliometer enclosures respond with opposite signs to scheduled purge-flow adjustments.",
            "steps_left": 4,
            "precedents": ["L130", "L24", "L03"],
            "sides": {"over": _sum3(g1, r2["over"], g3)},
            "one_fact_shortcut": {
                "members": _sum3(g1, r2["one_fact"], g3),
                "figures": {
                    "F3_ElquiRidge_EnclosureDrift": float(r2["one_fact"]["Elqui Ridge"]),
                    "F4_CopiapoMesa_EnclosureDrift": float(r2["one_fact"]["Copiapo Mesa"]),
                },
            },
        },
        "S3": {
            "axis": "what",
            "opens": "Huasco Bench",
            "said_out_loud": "High-gain noisy downstream observatories cross the uniform 15 W/m^2 alarm threshold earlier and peak higher than quiet slow-ramping upstream fault origins.",
            "steps_left": 4,
            "precedents": ["L26", "L28", "L32"],
            "sides": {"over": _sum3(g1, g2, r3["over"])},
            "one_fact_shortcut": {
                "members": _sum3(g1, g2, r3["one_fact"]),
                "figures": {
                    "F5_HuascoBench_SpectralFaults": float(r3["one_fact"]["Huasco Bench"]),
                    "F6_TaltalBluff_SpectralFaults": float(r3["one_fact"]["Taltal Bluff"]),
                },
            },
        },
    }

    steps = {
        "R1": {"title": "Broadband pyranometer out-of-tolerance daylight hours (2-state MMPP occupancy)", "stumps": ["S1"], "share": 25.0},
        "R2": {"title": "Ventilated pyrheliometer enclosure thermal-drift hours (manifold gauge-pressure interaction)", "stumps": ["S2"], "share": 25.0},
        "R3": {"title": "Primary spectral-tracker fault hours (de-synopted own-norm cascade onset)", "stumps": ["S3"], "share": 25.0},
    }

    spec = {
        "task": "task33",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lat,
        "falsification": {
            "check": "Composite closed-archive normalized RMS discrepancy across F1 (MMPP log-gap-ratio contrast), F2 (2025-26 stressing-vs-relieving thermal-drift contrast), and F3 (same-sign dual-alert own-norm onset lead time)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_golden,
            "rivals": {
                "hurried": fal_hurried,
                "rigorous": fal_rigorous,
                "direct": fal_direct,
            },
        },
        "run_routes": run_routes,
        "steps": steps,
        "figures": figures,
    }
    return spec, {"r1": r1, "r2": r2, "r3": r3, "truth": truth, "golden": golden}


def _print_diagnostics(spec, info):
    r1, r2, r3 = info["r1"], info["r2"], info["r3"]
    print("\n=== PER-OBSERVATORY SUBSYSTEM BREAKDOWN (2027/28 OUT-OF-TOLERANCE HOURS/YR) ===")
    print(f"{'Observatory':16s} | {'S1_gold':>7s} {'S1_raw':>7s} {'S1_ctmc':>7s} | {'S2_gold':>7s} {'S2_abs':>7s} {'S2_ofs':>7s} | {'S3_gold':>7s} {'S3_earl':>7s} {'S3_ofs':>7s} | {'TOT_G':>7s} {'Margin':>7s} {'Spread':>6s} {'M/S':>5s}")
    print("-" * 130)
    min_ms = 1e9
    for m in OBSERVATORIES:
        tot_g = spec["members"][m]["golden"]
        fam = spec["members"][m]["family"]
        sp = max(abs(x - tot_g) for x in fam)
        margin = abs(tot_g - LINE)
        ms = margin / sp if sp > 0 else 999.0
        min_ms = min(min_ms, ms)
        print(
            f"{m:16s} | {r1['golden'][m]:7.1f} {r1['hurried'][m]:7.1f} {r1['rigorous'][m]:7.1f} | "
            f"{r2['golden'][m]:7.1f} {r2['hurried'][m]:7.1f} {r2['one_fact'][m]:7.1f} | "
            f"{r3['golden'][m]:7.1f} {r3['rigorous'][m]:7.1f} {r3['one_fact'][m]:7.1f} | "
            f"{tot_g:7.1f} {tot_g - LINE:+7.1f} {sp:6.2f} {ms:5.2f}x"
        )
    print(f"\nMin margin/spread across all 7 observatories: {min_ms:.2f}x")
    print(f"Step 1 falsification F1 (log-gap-ratio contrast): obs={r1['f1_obs']:+.3f}, golden_MMPP={r1['f1_golden']:+.3f}, rivals=0.000")
    print(f"Step 2 in-file diagnostics: unsigned |du| R^2={r2['r2_abs']:.3f}, pooled signed du t={r2['t_signed_pooled']:+.2f}")
    print(f"Step 2 falsification F2 (2025-26 stress-vs-relief log contrast): obs={r2['f2_obs']:+.3f}, golden={r2['f2_golden']:+.3f}, pooled_signed={r2['f2_rivals']['pooled_signed_glm']:+.3f}, unsigned=0.000")
    print(f"Step 3 falsification F3 (de-synopted lag-3 CCF asym H->T): obs={r3['ccf_asym_ht']:+.3f}, golden={r3['ccf_asym_golden']:+.3f}, rivals={-r3['ccf_asym_golden']:+.3f}/0.000; same-sign dual-alert lead: own-norm={r3['f3_obs_lead']:+.2f}h vs alert={r3['f3_alert_lead']:+.2f}h")

    for label, d_g, d_r, vlist in [
        ("S1 (rigorous CTMC)", r1["golden"], r1["rigorous"], r1["variants"][:4]),
        ("S2 (rigorous pooled)", r2["golden"], r2["rigorous"], r2["variants"][:4]),
        ("S3 (rigorous earliest)", r3["golden"], r3["rigorous"], r3["variants"][:6]),
    ]:
        in_b = 0
        for m in OBSERVATORIES:
            gv = d_g[m]
            fvals = [v[m] for v in vlist]
            lo = min(min(fvals), gv * 0.97)
            hi = max(max(fvals), gv * 1.03)
            if lo <= d_r[m] <= hi:
                in_b += 1
        print(f"  All-7-observatory rigorous band check {label}: {in_b}/7 in-band")


def verify_all():
    print("\n=== MULTI-SEED STABILITY CHECK (5 SEEDS: 3307..3311) ===")
    base_call = None
    for sd in range(SEED, SEED + 5):
        W = world(sd)
        spec, info = evaluate(W)
        rows, level = corelib.check(spec)
        fails = [r for r in rows if r[1] == "FAIL"]
        gcall = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in OBSERVATORIES})
        if base_call is None:
            base_call = gcall
        same = (gcall == base_call)
        print(f"  seed={sd}: level={level}, fails={len(fails)}, call={gcall}, matches_base={same}")
        if fails:
            for r in fails:
                print("    FAIL:", r)

    print("\n=== FORCING PERTURBATION CHECK (+/-20% ON EACH STEP'S FITTED CONTRIBUTION) ===")
    W = world(SEED)
    spec, info = evaluate(W)
    r1, r2, r3 = info["r1"], info["r2"], info["r3"]
    gcall = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in OBSERVATORIES})
    ok_all = True
    for step_lbl, mult_idx in [("S1", 0), ("S2", 1), ("S3", 2)]:
        for factor in (0.80, 1.20):
            d1 = dict(r1["golden"])
            d2 = dict(r2["golden"])
            d3 = dict(r3["golden"])
            if mult_idx == 0:
                d1 = {m: r1["rigorous"][m] + factor * (r1["golden"][m] - r1["rigorous"][m]) for m in OBSERVATORIES}
            elif mult_idx == 1:
                d2 = {m: r2["hurried"][m] + factor * (r2["golden"][m] - r2["hurried"][m]) for m in OBSERVATORIES}
            else:
                d3 = {m: r3["rigorous"][m] + factor * (r3["golden"][m] - r3["rigorous"][m]) for m in OBSERVATORIES}
            tot_p = _sum3(d1, d2, d3)
            pcall = corelib._calls(spec, tot_p)
            same = (pcall == gcall)
            ok_all = ok_all and same
            print(f"  {step_lbl} effect x{factor:.2f}: call={pcall}, holds={same}")
    print(f"Forcing perturbations held: {'6/6 PASS' if ok_all else 'FAIL'}")


def main():
    W = world(SEED)
    spec, info = evaluate(W)
    _print_diagnostics(spec, info)
    if "--verify-all" in sys.argv:
        verify_all()
    print()
    rc = corelib.run(spec)
    sys.exit(rc)


if __name__ == "__main__":
    main()
