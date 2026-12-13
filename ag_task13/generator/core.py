#!/usr/bin/env python3
"""ag_task13/generator/core.py: Level 5 core proof for Nordfjord Kraftsamvirke BA
2028 Elhub 15-Minute Settlement Readiness Certification (Western Norway, NOK / MWh).

Three strictly independent ALL-HARD open-lesson analytical steps (25 / 25 / 25 + 15 REC + 10 IF):
  Step 1 (S1, calendar_grid_shift, axis=when):
      2028 quadratic resistive distribution technical losses E1_z (MWh) across six Western Norway
      balancing districts, deconvolving weekday-anchored base demand from exact calendar-date-anchored
      fjord aquaculture/maritime dispatch campaigns across the 2026 53-ISO-week and 2028 leap-year shift.
  Step 2 (S2, state_reset_at_inspection, axis=what):
      2028 unbilled commercial/industrial revenue-meter harmonic-drift losses E2_z (MWh), fitting
      within-meter calibration-reset drift slopes net of meter and calendar-month fixed effects and
      replaying all 420 meters month-by-month through the mandatory 2028 calibration reset schedule.
  Step 3 (S3, support_effect, axis=unit):
      2028 15-minute Elhub settlement imbalance overshoot exposure E3_z (MWh) above each district's
      contracted tolerance band B_z, recovering district-specific 15-min vs 60-min variance support
      ratios from a disjoint 5-minute substation power-quality ramp archive.

Combine (ungraded): E_total_z = E1_z + E2_z + E3_z against statutory ceiling C_z (NK-2028-B4):
  CERTIFY if E_total_z <= C_z, else RESERVE_HOLD.
  Golden call: CERTIFY Norddal, Stryn, Volda; RESERVE_HOLD Aurland, Gloppen, Sunnylven.
"""
import datetime as dt
import math
import os
import sys
import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib

SEED = 130101
DISTRICTS = ["Aurland", "Gloppen", "Norddal", "Stryn", "Sunnylven", "Volda"]

# Filed Protocol NK-2028-B4 Schedule A parameters (shipped in nordfjord_tariff_protocol_nk2028.pdf)
# Statutory annual unhedged energy-balance ceiling C_z (MWh) and 15-min tolerance band B_z (MW)
CEILINGS_MWH = {
    "Aurland":   5840.0,   # Golden ~5993 (HOLD); S1 alone (~5740), reflex, direct, rigorous all flip -> CERT
    "Gloppen":   4780.0,   # Golden ~5043 (HOLD); S2 alone (~4511), reflex, direct, rigorous all flip -> CERT
    "Norddal":   4120.0,   # Golden ~3944 (CERT); S1 alone (~4240), reflex, direct, rigorous all flip -> HOLD
    "Stryn":     3180.0,   # Golden ~2802 (CERT); S2 alone (~3825), reflex, direct, rigorous all flip -> HOLD
    "Sunnylven": 3950.0,   # Golden ~4943 (HOLD); S3 alone (~3355), reflex, direct, rigorous all flip -> CERT
    "Volda":     2940.0,   # Golden ~2791 (CERT); S3 alone (~5069), S3_over, reflex, direct, rigorous all flip -> HOLD
}

TOLERANCE_BAND_MW = {
    "Aurland":   5.05,
    "Gloppen":   5.40,
    "Norddal":   4.45,
    "Stryn":     4.75,
    "Sunnylven": 6.05,
    "Volda":     3.65,
}

# Physical world parameters per district (realistic Western Norway fjord distribution grid)
# Step 1: Daily feeder base load, fixed calendar-date industrial/maritime campaigns, quadratic I2R law
# Every district carries genuine calendar-date-anchored campaigns (obeying R5: real process across all 6!)
STEP1_PARAMS = {
    "Aurland":   {"base_wk": 116.0, "wknd_ratio": 0.48, "winter_amp": 28.0, "alpha": 0.000270, "beta": 0.0105, "theta": 1.05, "pulse_tonnes": 162.0, "shift_mode": "wknd26_to_wk28"},
    "Gloppen":   {"base_wk": 108.0, "wknd_ratio": 0.50, "winter_amp": 24.0, "alpha": 0.000235, "beta": 0.0110, "theta": 0.94, "pulse_tonnes": 135.0, "shift_mode": "wknd26_to_wk28"},
    "Norddal":   {"base_wk": 118.0, "wknd_ratio": 0.48, "winter_amp": 28.0, "alpha": 0.000272, "beta": 0.0104, "theta": 1.06, "pulse_tonnes": 168.0, "shift_mode": "wk26_to_wknd28"},
    "Stryn":     {"base_wk": 108.0, "wknd_ratio": 0.51, "winter_amp": 23.0, "alpha": 0.000232, "beta": 0.0112, "theta": 0.92, "pulse_tonnes": 132.0, "shift_mode": "wk26_to_wknd28"},
    "Sunnylven": {"base_wk": 106.0, "wknd_ratio": 0.50, "winter_amp": 22.0, "alpha": 0.000230, "beta": 0.0112, "theta": 0.92, "pulse_tonnes": 132.0, "shift_mode": "wknd26_to_wk28"},
    "Volda":     {"base_wk": 108.0, "wknd_ratio": 0.51, "winter_amp": 23.0, "alpha": 0.000228, "beta": 0.0110, "theta": 0.90, "pulse_tonnes": 135.0, "shift_mode": "wk26_to_wknd28"},
}

# Step 2: 70 transformer-rated meters per district (420 total), 3 harmonic classes
METER_CLASSES = ["EV_FAST_HUB", "AQUA_INVERTER", "COMMERCIAL_HV"]
GAMMA_TRUE = {
    "EV_FAST_HUB":   0.00320,
    "AQUA_INVERTER": 0.00200,
    "COMMERCIAL_HV": 0.00078,
}

STEP2_PARAMS = {
    "Aurland":   {"mix": (0.30, 0.35, 0.35), "mwh_mo": 20.5, "cal_profile": "staggered_mid"},
    "Gloppen":   {"mix": (0.50, 0.34, 0.16), "mwh_mo": 26.0, "cal_profile": "recent26_no28"},
    "Norddal":   {"mix": (0.28, 0.34, 0.38), "mwh_mo": 19.5, "cal_profile": "mild_reset28"},
    "Stryn":     {"mix": (0.48, 0.36, 0.16), "mwh_mo": 24.5, "cal_profile": "old23_reset28q1"},
    "Sunnylven": {"mix": (0.30, 0.32, 0.38), "mwh_mo": 19.5, "cal_profile": "staggered_mid"},
    "Volda":     {"mix": (0.28, 0.34, 0.38), "mwh_mo": 20.0, "cal_profile": "mild_reset28"},
}

# Step 3: 60-minute hourly imbalance ledger vs 15-minute settlement support from 5-min PQ ramps
STEP3_PARAMS = {
    "Aurland":   {"sigma60": 1.72, "mu": 0.08, "rho_60_hr": 0.56, "phi15": -0.22, "osc": True,  "w_alt": 0.28},  # kappa ~ 2.35 (> iid 2.0 so iid moves Aurland DOWN!)
    "Gloppen":   {"sigma60": 1.66, "mu": 0.07, "rho_60_hr": 0.52, "phi15": -0.18, "osc": True,  "w_alt": 0.24},  # kappa ~ 2.29 (> iid 2.0 so iid moves Gloppen DOWN!)
    "Norddal":   {"sigma60": 1.60, "mu": 0.05, "rho_60_hr": 0.62, "phi15":  0.66, "osc": False, "w_alt": 0.00},  # kappa ~ 1.23
    "Stryn":     {"sigma60": 1.64, "mu": 0.06, "rho_60_hr": 0.58, "phi15":  0.56, "osc": False, "w_alt": 0.00},  # kappa ~ 1.32
    "Sunnylven": {"sigma60": 1.72, "mu": 0.10, "rho_60_hr": 0.60, "phi15": -0.38, "osc": True,  "w_alt": 0.46},  # kappa ~ 2.72
    "Volda":     {"sigma60": 1.76, "mu": 0.08, "rho_60_hr": 0.72, "phi15":  0.90, "osc": False, "w_alt": 0.00},  # kappa ~ 1.07
}


def _make_pulse_calendar(shift_mode):
    """Fixed Gregorian (month, day) dates for industrial/maritime cold-storage & berth campaigns."""
    dates_sat_sun_26 = []
    dates_wed_thu_26 = []
    for yr_month in [1, 2, 3, 4, 5, 9, 10, 11, 12]:
        for day in range(1, 32):
            try:
                d26 = dt.date(2026, yr_month, day)
                d28 = dt.date(2028, yr_month, day)
            except ValueError:
                continue
            w26, w28 = d26.weekday(), d28.weekday()
            # Sat(5)/Sun(6) in 2026 -> Mon(0)/Tue(1)/Wed(2) in 2028
            if w26 in (5, 6) and w28 in (0, 1, 2):
                dates_sat_sun_26.append((yr_month, day))
            # Wed(2)/Thu(3) in 2026 (Mar-Dec) or Thu(3)/Fri(4) (Jan-Feb) -> Sat(5)/Sun(6) in 2028
            if yr_month >= 3 and w26 in (2, 3) and w28 in (5, 6):
                dates_wed_thu_26.append((yr_month, day))
            elif yr_month <= 2 and w26 in (3, 4) and w28 in (5, 6):
                dates_wed_thu_26.append((yr_month, day))

    if shift_mode == "wknd26_to_wk28":
        return set(dates_sat_sun_26)
    return set(dates_wed_thu_26)


def _ar1_kappa(phi):
    denom = 4.0 + 6.0 * phi + 4.0 * (phi ** 2) + 2.0 * (phi ** 3)
    return math.sqrt(16.0 / denom)


def _cov4_matrix(phi, osc=False, w_alt=0.46):
    if not osc:
        idx = np.arange(4)
        return phi ** np.abs(idx[:, None] - idx[None, :])
    v = np.array([1.0, -1.0, 1.0, -1.0])
    return w_alt * np.outer(v, v) + (1.0 - w_alt) * np.eye(4)


def _expected_overshoot_mwh(mu, sigma15, band_mw, n_quarters=35136):
    if sigma15 <= 1e-12:
        return 0.25 * n_quarters * max(0.0, mu - band_mw)
    u = (band_mw - mu) / sigma15
    ex = (mu - band_mw) * (1.0 - stats.norm.cdf(u)) + sigma15 * stats.norm.pdf(u)
    return 0.25 * n_quarters * ex


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # ARCHIVE 1 (Step 1: calendar_grid_shift): 2021-01-01 .. 2026-12-31 + 2028
    d0 = dt.date(2021, 1, 1)
    d1 = dt.date(2026, 12, 31)
    hist_dates = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    d28_0 = dt.date(2028, 1, 1)
    d28_1 = dt.date(2028, 12, 31)
    dates_2028 = [d28_0 + dt.timedelta(days=i) for i in range((d28_1 - d28_0).days + 1)]

    s1_data, s1_truth = {}, {}
    for z in DISTRICTS:
        p = STEP1_PARAMS[z]
        pulse_set = _make_pulse_calendar(p["shift_mode"])

        def build_days(dates, is_future=False):
            n = len(dates)
            doy = np.array([d.timetuple().tm_yday for d in dates], dtype=float)
            dow = np.array([d.weekday() for d in dates], dtype=int)
            iso_w = np.array([d.isocalendar()[1] for d in dates], dtype=int)
            month = np.array([d.month for d in dates], dtype=int)
            year = np.array([d.year for d in dates], dtype=int)

            season = np.cos(2.0 * np.pi * (doy - 20.0) / 365.25)
            wk_mult = np.where(dow < 5, 1.0, p["wknd_ratio"])
            dow_adj = np.array([1.02, 1.03, 1.02, 1.00, 0.93, 1.00, 1.00])[dow]
            base_det = (p["base_wk"] + p["winter_amp"] * season) * wk_mult * dow_adj

            is_pulse = np.array([(d.month, d.day) in pulse_set for d in dates], dtype=float)
            tonnes_base = 12.0 + 4.0 * np.cos(2.0 * np.pi * (doy - 45.0) / 365.25)
            sigma_load = 5.0
            if is_future:
                tonnes = tonnes_base + is_pulse * p["pulse_tonnes"]
                load = base_det + p["theta"] * tonnes
                loss = p["beta"] * load + p["alpha"] * (load ** 2 + sigma_load ** 2)
            else:
                phi_w = 0.55
                innov = rng.normal(0.0, sigma_load * math.sqrt(1.0 - phi_w ** 2), n)
                eps_load = np.zeros(n)
                for i in range(n):
                    eps_load[i] = (phi_w * eps_load[i - 1] if i > 0 else 0.0) + innov[i]
                tonnes = np.maximum(0.0, tonnes_base + is_pulse * p["pulse_tonnes"] * rng.uniform(0.92, 1.08, n) + rng.normal(0.0, 2.2, n))
                load = np.maximum(15.0, base_det + p["theta"] * tonnes + eps_load)
                eps_loss = rng.normal(0.0, 0.26, n)
                loss = np.maximum(0.5, p["beta"] * load + p["alpha"] * (load ** 2) + eps_loss)

            return {
                "dates": dates, "doy": doy, "dow": dow, "iso_w": iso_w,
                "month": month, "year": year, "is_pulse": is_pulse,
                "tonnes": tonnes, "load": load, "loss": loss,
            }

        hist = build_days(hist_dates, is_future=False)
        fut = build_days(dates_2028, is_future=True)
        s1_data[z] = {"hist": hist, "fut": fut}
        s1_truth[z] = float(np.sum(fut["loss"]))

    # ARCHIVE 2 (Step 2: state_reset_at_inspection): 48 months (2023-2026) x 70 meters/district
    n_meters_per_z = 70
    n_hist_mo = 48
    s2_data, s2_truth = {}, {}
    for z in DISTRICTS:
        p = STEP2_PARAMS[z]
        classes = rng.choice(METER_CLASSES, size=n_meters_per_z, p=p["mix"])
        base_b = rng.lognormal(mean=math.log(p["mwh_mo"]), sigma=0.22, size=n_meters_per_z)

        cal_months = [[] for _ in range(n_meters_per_z)]
        sched_2028 = np.full(n_meters_per_z, -1, dtype=int)
        init_age = np.zeros(n_meters_per_z, dtype=int)

        for i in range(n_meters_per_z):
            prof = p["cal_profile"]
            if prof == "recent26_no28":
                init_age[i] = int(rng.integers(4, 18))
                if rng.random() < 0.88:
                    c1 = int(rng.integers(8, 20))
                    c2 = int(rng.integers(36, 47))
                    cal_months[i] = [c1, c2]
                    sched_2028[i] = -1
                else:
                    c1 = int(rng.integers(14, 30))
                    cal_months[i] = [c1]
                    sched_2028[i] = int(rng.integers(66, 72))
            elif prof == "old23_reset28q1":
                init_age[i] = int(rng.integers(6, 20))
                if rng.random() < 0.88:
                    c1 = int(rng.integers(3, 15))
                    cal_months[i] = [c1]
                    sched_2028[i] = int(rng.integers(60, 63))
                else:
                    c1 = int(rng.integers(10, 22))
                    c2 = int(rng.integers(36, 45))
                    cal_months[i] = [c1, c2]
                    sched_2028[i] = -1
            elif prof == "mild_reset28":
                init_age[i] = int(rng.integers(6, 18))
                if rng.random() < 0.65:
                    c1 = int(rng.integers(8, 22))
                    cal_months[i] = [c1]
                    sched_2028[i] = int(rng.integers(60, 65))
                else:
                    c1 = int(rng.integers(12, 24))
                    c2 = int(rng.integers(35, 45))
                    cal_months[i] = [c1, c2]
                    sched_2028[i] = -1
            else:
                init_age[i] = int(rng.integers(2, 22))
                c = int(rng.integers(6, 24))
                while c < n_hist_mo:
                    cal_months[i].append(c)
                    c += int(rng.integers(22, 30))
                if 60 <= c <= 71:
                    sched_2028[i] = c
                elif c < 60:
                    sched_2028[i] = int(rng.integers(63, 72)) if rng.random() < 0.45 else -1

        tau_hist = np.zeros((n_meters_per_z, n_hist_mo), dtype=float)
        tau_2028 = np.zeros((n_meters_per_z, 12), dtype=float)
        for i in range(n_meters_per_z):
            cset = set(cal_months[i])
            cur = float(init_age[i])
            for t in range(n_hist_mo):
                if t in cset:
                    cur = 0.0
                tau_hist[i, t] = cur
                cur += 1.0
            cur += 12.0  # 2027 Elhub migration freeze (no field CT calibrations in 2027)
            for m in range(12):
                if sched_2028[i] == 60 + m:
                    cur = 0.0
                tau_2028[i, m] = cur
                cur += 1.0

        mean_tau_i = tau_hist.mean(axis=1)
        mean_tau_c = mean_tau_i - mean_tau_i.mean()
        mu_frac = -0.00225 * mean_tau_c + rng.normal(0.0, 0.016, n_meters_per_z)
        mu_frac -= mu_frac.mean()

        mo_idx_hist = np.arange(n_hist_mo) % 12
        delta_t = 0.008 * np.cos(2.0 * np.pi * mo_idx_hist / 12.0) + rng.normal(0.0, 0.0022, n_hist_mo)

        season_b = 1.0 + 0.16 * np.cos(2.0 * np.pi * mo_idx_hist / 12.0)
        B_hist = base_b[:, None] * season_b[None, :] * rng.uniform(0.95, 1.05, (n_meters_per_z, n_hist_mo))
        gamma_i = np.array([GAMMA_TRUE[c] for c in classes])
        noise_frac = rng.normal(0.0, 0.0062, (n_meters_per_z, n_hist_mo))
        y_frac_hist = mu_frac[:, None] + delta_t[None, :] + gamma_i[:, None] * tau_hist + noise_frac
        U_hist = y_frac_hist * B_hist

        season_28 = 1.0 + 0.16 * np.cos(2.0 * np.pi * np.arange(12) / 12.0)
        B_2028 = base_b[:, None] * season_28[None, :]
        s2_truth[z] = float(np.sum(gamma_i[:, None] * tau_2028 * B_2028))

        s2_data[z] = {
            "classes": classes, "base_b": base_b, "cal_months": cal_months,
            "sched_2028": sched_2028, "init_age": init_age,
            "tau_hist": tau_hist, "tau_2028": tau_2028,
            "B_hist": B_hist, "B_2028": B_2028, "U_hist": U_hist, "y_frac_hist": y_frac_hist,
        }

    # ARCHIVE 3 (Step 3: support_effect): Hourly imbalance 2025-2026 + 72-day 5-min PQ ramps
    n_hours = 17520
    n_pq_days = 72
    s3_data, s3_truth = {}, {}
    for z in DISTRICTS:
        p = STEP3_PARAMS[z]
        C4 = _cov4_matrix(p["phi15"], p["osc"], p.get("w_alt", 0.46))
        kappa_true = math.sqrt(16.0 / float(np.sum(C4)))
        sigma15_true = p["sigma60"] * kappa_true

        rho = p["rho_60_hr"]
        innov_h = rng.normal(0.0, p["sigma60"] * math.sqrt(1.0 - rho ** 2), n_hours)
        x60 = np.zeros(n_hours)
        for h in range(n_hours):
            x60[h] = (rho * x60[h - 1] if h > 0 else 0.0) + innov_h[h]
        x60 = x60 + p["mu"]

        L4 = np.linalg.cholesky(C4)
        pq_hours = n_pq_days * 24
        camp_offset = np.repeat(rng.normal(28.0, 4.5, n_pq_days), 24)
        t5_hod = np.tile(np.arange(288) / 12.0, n_pq_days)
        diurnal_5 = (
            np.repeat(camp_offset, 12)
            + 5.5 * np.sin(2.0 * np.pi * (t5_hod - 7.0) / 24.0)
            - 2.2 * np.cos(4.0 * np.pi * t5_hod / 24.0)
        )
        z_raw = rng.normal(0.0, 1.0, (pq_hours, 4))
        q15_dev = (z_raw @ L4.T) * sigma15_true
        micro = rng.normal(0.0, 0.85 * sigma15_true, (pq_hours, 4, 3))
        micro -= micro.mean(axis=2, keepdims=True)
        dev_5 = (q15_dev[:, :, None] + micro).reshape(-1)
        pq_mw_5 = np.maximum(2.0, diurnal_5 + dev_5)

        s3_truth[z] = _expected_overshoot_mwh(p["mu"], sigma15_true, TOLERANCE_BAND_MW[z], n_quarters=35136)
        s3_data[z] = {
            "x60": x60, "pq_mw_5": pq_mw_5, "t5_hod": t5_hod,
            "n_pq_days": n_pq_days, "kappa_true": kappa_true, "sigma15_true": sigma15_true,
        }

    return {"s1": s1_data, "s2": s2_data, "s3": s3_data, "truth": {"s1": s1_truth, "s2": s2_truth, "s3": s3_truth}}


def _fit_s1_golden(zdata, window_start=2021, base_mode="fourier4", quad_mode="ols", include_var=True):
    h, f = zdata["hist"], zdata["fut"]
    mask = h["year"] >= window_start
    doy, dow, tonnes, load, loss = h["doy"][mask], h["dow"][mask], h["tonnes"][mask], h["load"][mask], h["loss"][mask]

    def design_base(doy_arr, dow_arr, tonnes_arr):
        cols = [np.ones(len(doy_arr))]
        for d in range(1, 7):
            cols.append((dow_arr == d).astype(float))
        n_harm = 4 if base_mode == "fourier4" else (6 if base_mode == "fourier6" else 2)
        for k in range(1, n_harm + 1):
            ang = 2.0 * np.pi * k * doy_arr / 365.25
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        is_wknd = (dow_arr >= 5).astype(float)
        cols.append(is_wknd * np.cos(2.0 * np.pi * doy_arr / 365.25))
        cols.append(is_wknd * np.sin(2.0 * np.pi * doy_arr / 365.25))
        cols.append(tonnes_arr)
        return np.column_stack(cols)

    X = design_base(doy, dow, tonnes)
    coef_l, _, _, _ = np.linalg.lstsq(X, load, rcond=None)
    resid_l = load - X @ coef_l
    sig2_l = float(np.var(resid_l, ddof=X.shape[1])) if include_var else 0.0

    Xq = np.column_stack([np.ones(len(load)), load, load ** 2]) if quad_mode == "ols_int" else np.column_stack([load, load ** 2])
    if quad_mode == "huber":
        c, _, _, _ = np.linalg.lstsq(Xq, loss, rcond=None)
        for _ in range(8):
            r = loss - Xq @ c
            s = 1.4826 * np.median(np.abs(r)) + 1e-9
            w = np.where(np.abs(r) <= 1.345 * s, 1.0, 1.345 * s / np.abs(r))
            c, _, _, _ = np.linalg.lstsq(Xq * np.sqrt(w)[:, None], loss * np.sqrt(w), rcond=None)
        coef_q = c
    else:
        coef_q, _, _, _ = np.linalg.lstsq(Xq, loss, rcond=None)

    load_28 = design_base(f["doy"], f["dow"], f["tonnes"]) @ coef_l
    if quad_mode == "ols_int":
        loss_28 = coef_q[0] + coef_q[1] * load_28 + coef_q[2] * (load_28 ** 2 + sig2_l)
    else:
        loss_28 = coef_q[0] * load_28 + coef_q[1] * (load_28 ** 2 + sig2_l)
    return float(np.sum(loss_28)), coef_l, coef_q, sig2_l


def _fit_s1_iso_week(zdata, start_year=2024):
    h, f = zdata["hist"], zdata["fut"]
    mask = h["year"] >= start_year
    tbl = {}
    for w, dw, ls in zip(h["iso_w"][mask], h["dow"][mask], h["loss"][mask]):
        tbl.setdefault((int(w), int(dw)), []).append(float(ls))
    tbl_mean = {k: float(np.mean(v)) for k, v in tbl.items()}
    overall = float(np.mean(h["loss"][mask]))
    return float(sum(tbl_mean.get((int(w), int(dw)), tbl_mean.get((min(int(w), 52), int(dw)), overall)) for w, dw in zip(f["iso_w"], f["dow"])))


def _fit_s1_smooth_calendar(zdata):
    h, f = zdata["hist"], zdata["fut"]
    def Xmat(doy_a, dow_a):
        cols = [np.ones(len(doy_a))]
        for d in range(1, 7):
            cols.append((dow_a == d).astype(float))
        for k in range(1, 7):
            ang = 2.0 * np.pi * k * doy_a / 365.25
            cols.append(np.cos(ang)); cols.append(np.sin(ang))
        return np.column_stack(cols)
    c, _, _, _ = np.linalg.lstsq(Xmat(h["doy"], h["dow"]), h["loss"], rcond=None)
    return float(np.sum(Xmat(f["doy"], f["dow"]) @ c))


def _fit_s1_mmdd_avg(zdata):
    h, f = zdata["hist"], zdata["fut"]
    tbl = {}
    for d, ls in zip(h["dates"], h["loss"]):
        tbl.setdefault((d.month, d.day), []).append(float(ls))
    tbl_m = {k: float(np.mean(v)) for k, v in tbl.items()}
    feb28 = tbl_m[(2, 28)]
    return float(sum(tbl_m.get((d.month, d.day), feb28) for d in f["dates"]))


def _fit_s1_over(zdata):
    """Over-correction: evaluates quadratic loss at peak weekday base load on EVERY pulse day
    (assuming 100% weekday peak alignment for all 2028 campaigns regardless of 2028 weekday)."""
    h, f = zdata["hist"], zdata["fut"]
    _, coef_l, coef_q, sig2_l = _fit_s1_golden(zdata)
    # Build hypothetical 2028 load with every pulse day forced to Tuesday peak (dow=1)
    dow_peak = np.where(f["is_pulse"] > 0.5, 1, f["dow"])
    cols = [np.ones(len(f["doy"]))]
    for d in range(1, 7):
        cols.append((dow_peak == d).astype(float))
    for k in range(1, 5):
        ang = 2.0 * np.pi * k * f["doy"] / 365.25
        cols.append(np.cos(ang)); cols.append(np.sin(ang))
    is_wknd = (dow_peak >= 5).astype(float)
    cols.append(is_wknd * np.cos(2.0 * np.pi * f["doy"] / 365.25))
    cols.append(is_wknd * np.sin(2.0 * np.pi * f["doy"] / 365.25))
    cols.append(f["tonnes"])
    load_pk = np.column_stack(cols) @ coef_l
    return float(np.sum(coef_q[0] * load_pk + coef_q[1] * (load_pk ** 2 + sig2_l)))


def _fit_s2_golden(world_s2, method="twfe", start_month=0, pool_classes=False):
    rows_X, rows_y = [], []
    for z in DISTRICTS:
        d = world_s2[z]
        y = d["y_frac_hist"][:, start_month:]
        tau = d["tau_hist"][:, start_month:]
        cls = d["classes"]
        n_m, n_t = y.shape

        if method == "fd":
            dy = np.diff(y, axis=1)
            dtau = np.diff(tau, axis=1)
            dy = dy - dy.mean(axis=0, keepdims=True)
            dtau_dm = np.zeros((n_m, n_t - 1, 3))
            for k, cname in enumerate(METER_CLASSES):
                Xk = dtau * (cls == cname).astype(float)[:, None]
                dtau_dm[:, :, k] = Xk - Xk.mean(axis=0, keepdims=True)
            rows_X.append(dtau_dm.reshape(-1, 3))
            rows_y.append(dy.reshape(-1))
        else:
            y_t = y - y.mean(axis=1, keepdims=True) - y.mean(axis=0, keepdims=True) + y.mean()
            X_t = np.zeros((n_m, n_t, 3))
            for k, cname in enumerate(METER_CLASSES):
                Xk = tau * (cls == cname).astype(float)[:, None]
                X_t[:, :, k] = Xk - Xk.mean(axis=1, keepdims=True) - Xk.mean(axis=0, keepdims=True) + Xk.mean()
            if method == "wls":
                w = np.sqrt(d["B_hist"][:, start_month:])
                rows_X.append((X_t * w[:, :, None]).reshape(-1, 3))
                rows_y.append((y_t * w).reshape(-1))
            else:
                rows_X.append(X_t.reshape(-1, 3))
                rows_y.append(y_t.reshape(-1))

    X_all, y_all = np.vstack(rows_X), np.concatenate(rows_y)
    if pool_classes:
        g1 = float(np.linalg.lstsq(X_all.sum(axis=1, keepdims=True), y_all, rcond=None)[0][0])
        gammas = np.array([g1, g1, g1])
    else:
        gammas, _, _, _ = np.linalg.lstsq(X_all, y_all, rcond=None)

    out = {}
    for z in DISTRICTS:
        d = world_s2[z]
        g_i = np.array([gammas[METER_CLASSES.index(c)] for c in d["classes"]])
        B_exp_28 = np.column_stack([d["B_hist"][:, m::12].mean(axis=1) for m in range(12)])
        out[z] = float(np.sum(g_i[:, None] * d["tau_2028"] * B_exp_28))
    return out, gammas


def _fit_s2_trailing(world_s2, months_back=12):
    out = {}
    for z in DISTRICTS:
        u = world_s2[z]["U_hist"][:, -months_back:]
        out[z] = float(np.sum(u) * (12.0 / months_back))
    return out


def _fit_s2_cross_sectional(world_s2, use_2028_sched=True):
    rows_X, rows_y = [], []
    for z in DISTRICTS:
        d = world_s2[z]
        y, tau, cls = d["y_frac_hist"], d["tau_hist"], d["classes"]
        n_m, n_t = y.shape
        y_dm = y - y.mean(axis=0, keepdims=True)
        X_dm = np.zeros((n_m, n_t, 3))
        for k, cname in enumerate(METER_CLASSES):
            Xk = tau * (cls == cname).astype(float)[:, None]
            X_dm[:, :, k] = Xk - Xk.mean(axis=0, keepdims=True)
        rows_X.append(X_dm.reshape(-1, 3))
        rows_y.append(y_dm.reshape(-1))
    gammas, _, _, _ = np.linalg.lstsq(np.vstack(rows_X), np.concatenate(rows_y), rcond=None)
    out = {}
    for z in DISTRICTS:
        d = world_s2[z]
        g_i = np.array([gammas[METER_CLASSES.index(c)] for c in d["classes"]])
        B_exp_28 = np.column_stack([d["B_hist"][:, m::12].mean(axis=1) for m in range(12)])
        tau_use = d["tau_2028"] if use_2028_sched else (d["tau_hist"][:, -1:] + 12.0 + np.arange(1, 13)[None, :])
        out[z] = float(np.sum(np.maximum(0.0, g_i[:, None]) * tau_use * B_exp_28))
    return out, gammas


def _fit_s2_no_2028_reset(world_s2):
    _, gammas = _fit_s2_golden(world_s2, method="twfe")
    out = {}
    for z in DISTRICTS:
        d = world_s2[z]
        g_i = np.array([gammas[METER_CLASSES.index(c)] for c in d["classes"]])
        B_exp_28 = np.column_stack([d["B_hist"][:, m::12].mean(axis=1) for m in range(12)])
        tau_no_reset = d["tau_hist"][:, -1:] + 12.0 + np.arange(1, 13)[None, :]
        out[z] = float(np.sum(g_i[:, None] * tau_no_reset * B_exp_28))
    return out


def _estimate_kappa_pq(z3, detrend="hod_mean"):
    pq5 = z3["pq_mw_5"]
    n_days = z3["n_pq_days"]
    M = pq5.reshape(n_days, 288)
    if detrend == "hod_mean":
        M_c = M - M.mean(axis=1, keepdims=True)
        R5 = M_c - M_c.mean(axis=0, keepdims=True)
    elif detrend == "fourier4":
        t = np.arange(288) / 12.0
        X = np.column_stack([np.ones(288)] + [f(2 * np.pi * k * t / 24.0) for k in range(1, 5) for f in (np.cos, np.sin)])
        M_c = M - M.mean(axis=1, keepdims=True)
        coef, _, _, _ = np.linalg.lstsq(X, M_c.mean(axis=0), rcond=None)
        R5 = M_c - (X @ coef)[None, :]
    elif detrend == "fourier6":
        t = np.arange(288) / 12.0
        X = np.column_stack([np.ones(288)] + [f(2 * np.pi * k * t / 24.0) for k in range(1, 7) for f in (np.cos, np.sin)])
        M_c = M - M.mean(axis=1, keepdims=True)
        coef, _, _, _ = np.linalg.lstsq(X, M_c.mean(axis=0), rcond=None)
        R5 = M_c - (X @ coef)[None, :]
    elif detrend == "trim5":
        M_c = M - M.mean(axis=1, keepdims=True)
        R5 = M_c - np.median(M_c, axis=0, keepdims=True)
    else:
        M_c = M - M.mean(axis=1, keepdims=True)
        R5 = M_c - M_c.mean(axis=0, keepdims=True)

    R15 = R5.reshape(-1, 3).mean(axis=1)
    R60 = R5.reshape(-1, 12).mean(axis=1)
    return float(np.std(R15, ddof=1) / np.std(R60, ddof=1)), float(np.std(R5.reshape(-1), ddof=1) / np.std(R60, ddof=1)), R15, R60


def _fit_s3_golden(world_s3, detrend="hod_mean", tail_mode="gaussian"):
    out, kappas = {}, {}
    for z in DISTRICTS:
        d = world_s3[z]
        kappa, _, _, _ = _estimate_kappa_pq(d, detrend=detrend)
        kappas[z] = kappa
        x60 = d["x60"]
        mu = float(np.mean(x60))
        sig60 = float(np.std(x60, ddof=1))
        sig15 = sig60 * kappa
        B = TOLERANCE_BAND_MW[z]
        if tail_mode == "empirical_rescale":
            x15_emp = mu + kappa * (x60 - mu)
            out[z] = float(0.25 * 35136.0 * np.mean(np.maximum(0.0, x15_emp - B)))
        elif tail_mode == "student_t":
            df = 40.0
            scale = sig15 * math.sqrt((df - 2.0) / df)
            u = (B - mu) / scale
            sf, pdf = float(stats.t.sf(u, df)), float(stats.t.pdf(u, df))
            out[z] = 0.25 * 35136.0 * scale * (((df + u ** 2) / (df - 1.0)) * pdf - u * sf)
        elif tail_mode == "year_2026_only":
            x60_26 = x60[-8760:]
            out[z] = _expected_overshoot_mwh(float(np.mean(x60_26)), float(np.std(x60_26, ddof=1)) * kappa, B, 35136)
        else:
            out[z] = _expected_overshoot_mwh(mu, sig15, B, 35136)
    return out, kappas


def _fit_s3_routes(world_s3):
    direct, iid2, ou_rig, pooled, over5 = {}, {}, {}, {}, {}
    k_list, k5_map = [], {}
    for z in DISTRICTS:
        k15, k5, _, _ = _estimate_kappa_pq(world_s3[z], "hod_mean")
        k_list.append(k15)
        k5_map[z] = k5
    k_pool = float(np.mean(k_list))

    for z in DISTRICTS:
        x60 = world_s3[z]["x60"]
        mu = float(np.mean(x60))
        sig60 = float(np.std(x60, ddof=1))
        B = TOLERANCE_BAND_MW[z]
        direct[z] = float((35136.0 / 4.0) * np.mean(np.maximum(0.0, x60 - B)))
        iid2[z] = _expected_overshoot_mwh(mu, 2.0 * sig60, B, 35136)
        rho60 = float(np.corrcoef(x60[:-1], x60[1:])[0, 1])
        k_ou = _ar1_kappa(max(0.0, rho60) ** 0.25)
        ou_rig[z] = _expected_overshoot_mwh(mu, k_ou * sig60, B, 35136)
        pooled[z] = _expected_overshoot_mwh(mu, k_pool * sig60, B, 35136)
        over5[z] = _expected_overshoot_mwh(mu, k5_map[z] * sig60, B, 35136)
    return {"direct": direct, "iid2": iid2, "ou_rig": ou_rig, "pooled": pooled, "over5": over5, "k_pool": k_pool}


def compute_falsification(world):
    err_f1 = {"golden": [], "iso_week": [], "smooth_cal": [], "mmdd_avg": []}
    for z in DISTRICTS:
        h = world["s1"][z]["hist"]
        tr = h["year"] <= 2025
        te = (h["year"] == 2026) & (h["is_pulse"] > 0.5)
        sub_tr = {k: (v if k == "dates" else v[tr]) for k, v in h.items()}
        sub_tr["dates"] = [d for d, m in zip(h["dates"], tr) if m]
        sub_te = {k: (v if k == "dates" else v[te]) for k, v in h.items()}
        sub_te["dates"] = [d for d, m in zip(h["dates"], te) if m]

        actual = float(np.sum(sub_te["loss"]))
        err_f1["golden"].append(abs(_fit_s1_golden({"hist": sub_tr, "fut": sub_te})[0] - actual) / actual)
        err_f1["iso_week"].append(abs(_fit_s1_iso_week({"hist": sub_tr, "fut": sub_te}, 2021) - actual) / actual)
        err_f1["smooth_cal"].append(abs(_fit_s1_smooth_calendar({"hist": sub_tr, "fut": sub_te}) - actual) / actual)
        err_f1["mmdd_avg"].append(abs(_fit_s1_mmdd_avg({"hist": sub_tr, "fut": sub_te}) - actual) / actual)
    f1_scores = {k: float(np.mean(v)) for k, v in err_f1.items()}

    _, g_gold = _fit_s2_golden(world["s2"], "twfe")
    _, g_cs = _fit_s2_cross_sectional(world["s2"])
    obs_drops, pre_taus = {k: [] for k in range(3)}, {k: [] for k in range(3)}
    for z in DISTRICTS:
        d = world["s2"][z]
        dy = np.diff(d["y_frac_hist"], axis=1)
        dy_net = dy - dy.mean(axis=0, keepdims=True)
        dtau = np.diff(d["tau_hist"], axis=1)
        for i, c in enumerate(d["classes"]):
            k = METER_CLASSES.index(c)
            for j in range(dtau.shape[1]):
                if dtau[i, j] < -2.0:
                    obs_drops[k].append(float(-dy_net[i, j]))
                    pre_taus[k].append(float(-dtau[i, j]))
    obs_mean = np.array([np.mean(obs_drops[k]) for k in range(3)])
    tau_mean = np.array([np.mean(pre_taus[k]) for k in range(3)])
    f2_gold = float(np.mean(np.abs(g_gold * tau_mean - obs_mean) / obs_mean))
    f2_cs = float(np.mean(np.abs(np.maximum(0.0, g_cs) * tau_mean - obs_mean) / obs_mean))
    f2_flat = 1.0

    f3_g, f3_h, f3_i, f3_p, f3_ou = [], [], [], [], []
    k_pool = float(np.mean([_estimate_kappa_pq(world["s3"][z], "hod_mean")[0] for z in DISTRICTS]))
    for z in DISTRICTS:
        k15, _, R15, R60 = _estimate_kappa_pq(world["s3"][z], "hod_mean")
        sd60 = float(np.std(R60, ddof=1))
        thr = 1.5 * sd60
        emp_15 = float(np.mean(np.maximum(0.0, R15 - thr)))
        x60 = world["s3"][z]["x60"]
        rho60 = float(np.corrcoef(x60[:-1], x60[1:])[0, 1])
        k_ou = _ar1_kappa(max(0.0, rho60) ** 0.25)
        f3_g.append(abs(_expected_overshoot_mwh(0.0, k15 * sd60, thr, 4) - emp_15) / emp_15)
        f3_h.append(abs(_expected_overshoot_mwh(0.0, 1.0 * sd60, thr, 4) - emp_15) / emp_15)
        f3_i.append(abs(_expected_overshoot_mwh(0.0, 2.0 * sd60, thr, 4) - emp_15) / emp_15)
        f3_p.append(abs(_expected_overshoot_mwh(0.0, k_pool * sd60, thr, 4) - emp_15) / emp_15)
        f3_ou.append(abs(_expected_overshoot_mwh(0.0, k_ou * sd60, thr, 4) - emp_15) / emp_15)

    return {
        "F1": f1_scores,
        "F2": {"golden": f2_gold, "cross_sectional": f2_cs, "trailing_flat": f2_flat},
        "F3": {"golden": float(np.mean(f3_g)), "hourly_direct": float(np.mean(f3_h)),
               "iid_sqrt4": float(np.mean(f3_i)), "ou_rig": float(np.mean(f3_ou)),
               "pooled_kappa": float(np.mean(f3_p))},
        "composite": {
            "golden": (f1_scores["golden"] + f2_gold + float(np.mean(f3_g))) / 3.0,
            "reflex": (f1_scores["iso_week"] + f2_flat + float(np.mean(f3_i))) / 3.0,
            "direct": (f1_scores["iso_week"] + f2_flat + float(np.mean(f3_h))) / 3.0,
            "rigorous": (f1_scores["smooth_cal"] + f2_cs + float(np.mean(f3_ou))) / 3.0,
            "one_fact": (f1_scores["mmdd_avg"] + f2_cs + float(np.mean(f3_p))) / 3.0,
        },
    }


def build_spec(seed=SEED):
    world = simulate_world(seed)

    e1_gold = {z: _fit_s1_golden(world["s1"][z])[0] for z in DISTRICTS}
    e2_gold, g_gold = _fit_s2_golden(world["s2"], "twfe")
    e3_gold, k_gold = _fit_s3_golden(world["s3"], "hod_mean", "gaussian")

    e1_hur = {z: _fit_s1_iso_week(world["s1"][z], start_year=2024) for z in DISTRICTS}
    e2_hur = _fit_s2_trailing(world["s2"], months_back=12)
    s3r = _fit_s3_routes(world["s3"])
    e3_hur = s3r["iid2"]

    e1_dir = {z: _fit_s1_iso_week(world["s1"][z], start_year=2026) for z in DISTRICTS}
    e2_dir = _fit_s2_trailing(world["s2"], months_back=12)
    e3_dir = s3r["direct"]

    e1_rig = {z: _fit_s1_smooth_calendar(world["s1"][z]) for z in DISTRICTS}
    e2_rig, _ = _fit_s2_cross_sectional(world["s2"], use_2028_sched=False)
    e3_rig = s3r["ou_rig"]

    e1_ofs = {z: _fit_s1_mmdd_avg(world["s1"][z]) for z in DISTRICTS}
    e2_ofs, _ = _fit_s2_cross_sectional(world["s2"], use_2028_sched=True)
    e3_ofs = s3r["pooled"]

    e1_over = {z: _fit_s1_over(world["s1"][z]) for z in DISTRICTS}
    e2_over = _fit_s2_no_2028_reset(world["s2"])
    e3_over = s3r["over5"]

    # Variant batteries (>= 12 defensible rebuilds per step)
    s1_variants = []
    for ws in (2021, 2022):
        for bm in ("fourier4", "fourier6"):
            for qm in ("ols", "huber", "ols_int"):
                s1_variants.append({z: _fit_s1_golden(world["s1"][z], ws, bm, qm, True)[0] for z in DISTRICTS})

    s2_variants = []
    for meth in ("twfe", "fd", "wls"):
        for sm in (0, 6, 12, 18):
            s2_variants.append(_fit_s2_golden(world["s2"], meth, sm)[0])

    s3_variants = []
    for dt_m in ("hod_mean", "fourier4", "fourier6", "trim5"):
        for tm in ("gaussian", "empirical_rescale", "student_t"):
            s3_variants.append(_fit_s3_golden(world["s3"], dt_m, tm)[0])

    member_family = {z: [] for z in DISTRICTS}
    for i in range(16):
        v1 = s1_variants[i % len(s1_variants)]
        v2 = s2_variants[(i * 3) % len(s2_variants)]
        v3 = s3_variants[(i * 5) % len(s3_variants)]
        for z in DISTRICTS:
            member_family[z].append(v1[z] + v2[z] + v3[z])

    def combine(a1, a2, a3):
        return {z: a1[z] + a2[z] + a3[z] for z in DISTRICTS}

    truth_tot = combine(world["truth"]["s1"], world["truth"]["s2"], world["truth"]["s3"])
    gold_tot = combine(e1_gold, e2_gold, e3_gold)

    lattice = {
        "S1":       combine(e1_hur, e2_gold, e3_gold),
        "S2":       combine(e1_gold, e2_hur, e3_gold),
        "S3":       combine(e1_gold, e2_gold, e3_hur),
        "S1+S2":    combine(e1_hur, e2_hur, e3_gold),
        "S1+S3":    combine(e1_hur, e2_gold, e3_hur),
        "S2+S3":    combine(e1_gold, e2_hur, e3_hur),
        "S1+S2+S3": combine(e1_hur, e2_hur, e3_hur),
    }

    e1_cut = {z: _fit_s1_iso_week(world["s1"][z], start_year=2022) * (366.0 / 365.0) for z in DISTRICTS}
    e2_cut = _fit_s2_trailing(world["s2"], months_back=24)
    e3_cut = {z: 0.5 * (s3r["direct"][z] + s3r["iid2"][z]) for z in DISTRICTS}

    run_routes = {
        "generous": combine(e1_over, e2_over, e3_over),
        "calibrated": {"none": "No shipped file observes 2028 target losses, true as-found harmonic drift, or 15-minute settlement imbalance directly."},
        "hedge": {z: 0.65 * lattice["S1+S2+S3"][z] + 0.35 * gold_tot[z] for z in DISTRICTS},
        "cutoff": combine(e1_cut, e2_cut, e3_cut),
        "cutoff:pooled_pq": combine(e1_cut, e2_cut, e3_ofs),
        "hedge:half": {z: 0.50 * lattice["S1+S2+S3"][z] + 0.50 * gold_tot[z] for z in DISTRICTS},
    }

    members = {}
    for z in DISTRICTS:
        members[z] = {
            "lines": [CEILINGS_MWH[z]],
            "truth": truth_tot[z],
            "golden": gold_tot[z],
            "family": member_family[z],
            "routes": {
                "direct": e1_dir[z] + e2_dir[z] + e3_dir[z],
                "rigorous": e1_rig[z] + e2_rig[z] + e3_rig[z],
            },
        }

    figures = []
    for sid, zs in [("S1_A", ["Aurland", "Norddal"]), ("S1_B", ["Gloppen", "Stryn"]), ("S1_C", ["Sunnylven", "Volda"])]:
        for z in zs:
            figures.append({
                "id": f"E1_{z}", "step": "Step1", "sentence": sid, "weight": 1.0,
                "golden": e1_gold[z], "family": [v[z] for v in s1_variants],
                "lattice": {
                    "S1": e1_hur[z], "S2": e1_gold[z], "S3": e1_gold[z],
                    "S1+S2": e1_hur[z], "S1+S3": e1_hur[z], "S2+S3": e1_gold[z], "S1+S2+S3": e1_hur[z],
                },
                "routes": {
                    "direct": e1_dir[z], "rigorous": e1_rig[z],
                    "generous": e1_over[z], "hedge": 0.65 * e1_hur[z] + 0.35 * e1_gold[z],
                    "hedge:half": 0.50 * e1_hur[z] + 0.50 * e1_gold[z],
                    "cutoff": e1_cut[z], "cutoff:pooled_pq": e1_cut[z],
                },
            })

    for sid, zs in [("S2_A", ["Gloppen", "Stryn"]), ("S2_B", ["Aurland", "Norddal"]), ("S2_C", ["Sunnylven", "Volda"])]:
        for z in zs:
            figures.append({
                "id": f"E2_{z}", "step": "Step2", "sentence": sid, "weight": 1.0,
                "golden": e2_gold[z], "family": [v[z] for v in s2_variants],
                "lattice": {
                    "S1": e2_gold[z], "S2": e2_hur[z], "S3": e2_gold[z],
                    "S1+S2": e2_hur[z], "S1+S3": e2_gold[z], "S2+S3": e2_hur[z], "S1+S2+S3": e2_hur[z],
                },
                "routes": {
                    "direct": e2_dir[z], "rigorous": e2_rig[z],
                    "generous": e2_over[z], "hedge": 0.65 * e2_hur[z] + 0.35 * e2_gold[z],
                    "hedge:half": 0.50 * e2_hur[z] + 0.50 * e2_gold[z],
                    "cutoff": e2_cut[z], "cutoff:pooled_pq": e2_cut[z],
                },
            })

    for sid, zs in [("S3_A", ["Sunnylven", "Volda"]), ("S3_B", ["Aurland", "Gloppen"]), ("S3_C", ["Norddal", "Stryn"])]:
        for z in zs:
            figures.append({
                "id": f"E3_{z}", "step": "Step3", "sentence": sid, "weight": 1.0,
                "golden": e3_gold[z], "family": [v[z] for v in s3_variants],
                "lattice": {
                    "S1": e3_gold[z], "S2": e3_gold[z], "S3": e3_hur[z],
                    "S1+S2": e3_gold[z], "S1+S3": e3_hur[z], "S2+S3": e3_hur[z], "S1+S2+S3": e3_hur[z],
                },
                "routes": {
                    "direct": e3_dir[z], "rigorous": e3_rig[z],
                    "generous": e3_over[z], "hedge": 0.65 * e3_hur[z] + 0.35 * e3_gold[z],
                    "hedge:half": 0.50 * e3_hur[z] + 0.50 * e3_gold[z],
                    "cutoff": e3_cut[z], "cutoff:pooled_pq": e3_ofs[z],
                },
            })

    fals = compute_falsification(world)

    spec = {
        "task": "ag_task13",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Aurland",
                "said_out_loud": "ISO-week numbering drifts against exact calendar-date industrial load campaigns across 2026-W53 and the 2028 leap year.",
                "steps_left": 4,
                "precedents": ["N48", "L145"],
                "sides": {"over": combine(e1_over, e2_gold, e3_gold)},
                "one_fact_shortcut": {
                    "members": combine(e1_ofs, e2_gold, e3_gold),
                    "figures": {f"E1_{z}": e1_ofs[z] for z in DISTRICTS},
                },
            },
            "S2": {
                "axis": "what",
                "opens": "Gloppen",
                "said_out_loud": "Revenue-meter CT harmonic under-registration resets to zero at each calibration visit and climbs with elapsed months since reset.",
                "steps_left": 4,
                "precedents": ["L139", "L146"],
                "sides": {"over": combine(e1_gold, e2_over, e3_gold)},
                "one_fact_shortcut": {
                    "members": combine(e1_gold, e2_ofs, e3_gold),
                    "figures": {f"E2_{z}": e2_ofs[z] for z in DISTRICTS},
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "Sunnylven",
                "said_out_loud": "15-minute settlement imbalance variance differs from 60-minute hourly ledger variance by each district's sub-hourly correlation structure.",
                "steps_left": 4,
                "precedents": ["L135", "L114"],
                "sides": {"over": combine(e1_gold, e2_gold, e3_over)},
                "one_fact_shortcut": {
                    "members": combine(e1_gold, e2_gold, e3_ofs),
                    "figures": {f"E3_{z}": e3_ofs[z] for z in DISTRICTS},
                },
            },
        },
        "steps": {
            "Step1": {"title": "2028 Calendar-Aligned Quadratic Technical Line Losses", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2028 Unbilled Revenue-Meter Harmonic-Drift Losses", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2028 15-Minute Settlement Imbalance Overshoot Exposure", "stumps": ["S3"], "share": 25.0},
        },
        "lattice": lattice,
        "run_routes": run_routes,
        "falsification": {
            "check": "Composite closed-archive diagnostic error across F1 (2026 held-out pulse-day loss error), F2 (calibration reset transition drop error), and F3 (PQ 15-min 1.5-SD tail reproduction error)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fals["composite"]["golden"],
            "rivals": {
                "reflex": fals["composite"]["reflex"],
                "direct": fals["composite"]["direct"],
                "rigorous": fals["composite"]["rigorous"],
                "one_fact": fals["composite"]["one_fact"],
            },
        },
        "figures": figures,
    }
    return spec, world, {
        "e1_gold": e1_gold, "e2_gold": e2_gold, "e3_gold": e3_gold,
        "e1_hur": e1_hur, "e2_hur": e2_hur, "e3_hur": e3_hur,
        "e1_dir": e1_dir, "e2_dir": e2_dir, "e3_dir": e3_dir,
        "e1_rig": e1_rig, "e2_rig": e2_rig, "e3_rig": e3_rig,
        "e1_ofs": e1_ofs, "e2_ofs": e2_ofs, "e3_ofs": e3_ofs,
        "e1_over": e1_over, "e2_over": e2_over, "e3_over": e3_over,
        "s1_variants": s1_variants, "s2_variants": s2_variants, "s3_variants": s3_variants,
        "g_gold": g_gold, "k_gold": k_gold, "fals": fals,
    }


if __name__ == "__main__":
    spec, world, diag = build_spec(SEED)
    print("=== COMPONENT DIAGNOSTICS (MWh) ===")
    print(f"{'District':10s} | {'E1_g':>7s} {'E1_h':>7s} {'E1_ofs':>7s} | {'E2_g':>7s} {'E2_h':>7s} {'E2_ofs':>7s} | {'E3_g':>7s} {'E3_h':>7s} {'E3_ofs':>7s} | {'TOT_g':>7s} {'Cap':>7s} {'Call':>6s}")
    for z in DISTRICTS:
        tg = diag["e1_gold"][z] + diag["e2_gold"][z] + diag["e3_gold"][z]
        call = "HOLD" if tg > CEILINGS_MWH[z] else "CERT"
        print(
            f"{z:10s} | {diag['e1_gold'][z]:7.1f} {diag['e1_hur'][z]:7.1f} {diag['e1_ofs'][z]:7.1f} | "
            f"{diag['e2_gold'][z]:7.1f} {diag['e2_hur'][z]:7.1f} {diag['e2_ofs'][z]:7.1f} | "
            f"{diag['e3_gold'][z]:7.1f} {diag['e3_hur'][z]:7.1f} {diag['e3_ofs'][z]:7.1f} | "
            f"{tg:7.1f} {CEILINGS_MWH[z]:7.1f} {call:>6s}"
        )
    print("Gammas fitted:", [round(float(x), 5) for x in diag["g_gold"]], "vs true:", [GAMMA_TRUE[c] for c in METER_CLASSES])
    print("Kappas fitted:", {z: round(diag["k_gold"][z], 3) for z in DISTRICTS})
    sys.exit(corelib.run(spec))
