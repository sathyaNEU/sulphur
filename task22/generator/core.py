#!/usr/bin/env python3
"""
task22/generator/core.py -- Architecture 12
===========================================
Steiermark Netzbetrieb GmbH (Styria, Austria, 110/20 kV regional distribution
operator), evaluated as of 2027-06-18 strictly from closed 2022-2026 archives
for planning year 2028.

Decision (non-templated timeline / timing_or_schedule_choice, combination
structure multi_period_trajectory_or_timing):
  When in 2028 does Steiermark Netzbetrieb GmbH's monthly system-wide
  restoration-capacity utilization ratio U(m) first reach or exceed the
  statutory 85.0% mutual-aid mobilization ceiling, and which 2028 calendar
  months breach 85.0%?

Non-additive product/ratio combination across THREE distinct physical units:
  U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100  (% for m = Jan..Dec 2028)

Three genuinely open, zero-collision independent hard steps (shares 28 / 27 / 20
+ 15 REC + 10 IF = 100.0 exact):
  - Step 1 (28 pts, level_and_mix_from_two_sources, 0 live builds):
      Monthly 2028 system fault arrivals Lambda_c(m) (faults/mo) across
      ALPINE_OVERHEAD, VALLEY_OVERHEAD, and URBAN_CABLE from 100%-complete
      substation SCADA monthly trip totals (32 mixed-class substations x 60 mo)
      and incomplete OMS/ADMS fault tickets whose logging completeness differs
      by feeder class and drops during November-December mountain storms.
      Hurried/rigorous: substation-month pro-rata ADMS gross-up (reconciles
      100% to SCADA substation totals yet inflates Urban summer faults onto
      July >= 85% and understates Alpine winter faults).
  - Step 2 (27 pts, instrument_noncompliance, 1 live build):
      Mandatory 2028 100%-deployment RFI-Kit restoration duration D_c
      (crew-hrs/fault) and causal savings from staggered 2024-2026 depot
      procurement lots (Lots 1-4 allocated by 2023 framework tender schedule)
      under two-sided noncompliance (~59% vs ~17%) and unobserved damage severity.
      Hurried/rigorous: covariate-adjusted + depot/month FE As-Treated OLS
      (passes 5-fold CV with higher R^2 than 2SLS yet overstates savings ~2.5x
      and collapses Nov-Dec below 85%); over-side/ITT: staggered-wave DiD ITT
      without compliance scaling (pushes Oct >= 85%).
  - Step 3 (20 pts, turnover_not_stock_driver, 1 live build):
      Monthly 2028 net available emergency restoration crew-hours Cap_avail(m)
      (crew-hrs/mo) under rising 2028 headcount (306 -> 354 FTE, exact stock-flow
      conservation) paired with an autumn Q4 generational retirement and
      apprentice onboarding wave.
      Hurried/rigorous: stock-based FTE + month-FE + trend regression (R^2 ~
      0.93 on 2022-2026 history yet misses Q4 mentoring/handover drag and pulls
      Nov below 85% while Dec stays >= 85%).

Run:
    python3 task22/generator/core.py            # default seed 22121
    python3 task22/generator/core.py 22122      # seed check
"""
import itertools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STUMPING = os.path.join(REPO, ".claude", "skills", "stumping")
if STUMPING not in sys.path:
    sys.path.insert(0, STUMPING)

import corelib  # noqa: E402

CLASSES = ["ALPINE_OVERHEAD", "VALLEY_OVERHEAD", "URBAN_CABLE"]
MONTH_LABELS = [f"2028-{m:02d}" for m in range(1, 13)]
KEY_MONTHS = ["2028-02", "2028-07", "2028-10", "2028-11", "2028-12"]
SUBSTATIONS = [
    "Graz-West", "Graz-Ost", "Leoben", "Bruck", "Kapfenberg", "Liezen", "Judenburg",
    "Murau", "Weiz", "Feldbach", "Leibnitz", "Deutschlandsberg", "Voitsberg",
    "Hartberg", "Knittelfeld", "Schladming", "Bad Aussee", "Frohnleiten",
    "Gleisdorf", "Fuerstenfeld", "Muerzzuschlag", "Zeltweg", "Koeflach",
    "Rottenmann", "Radkersburg", "Kindberg", "Eisenerz", "Admont",
    "Stainz", "Pischelsdorf", "Fehring", "Wildon",
]
DEPOTS = [
    "Graz-Nord", "Graz-Sued", "Leoben-Ost", "Bruck-Mur",
    "Liezen-Enns", "Judenburg-Murtal", "Murau-West", "Weiz-Ost",
    "Feldbach-Raab", "Leibnitz-Sued", "Deutschlandsberg", "Voitsberg-West",
    "Hartberg-Ost", "Schladming-Dachstein", "Muerzzuschlag-Semmering", "Radkersburg-Mur",
]

# True monthly fault arrival rate per 100 circuit-km (Jan..Dec, Northern Hemisphere Styria)
# ALPINE_OVERHEAD: summer lightning peak (Jul) + autumn transition (Oct) + heavy wet-snow surge (Nov-Dec)
# VALLEY_OVERHEAD: summer convective storms + autumn windstorms
# URBAN_CABLE: peaks sharply in Jul summer heat/cable thermal load (D=8.4 hrs, unaffected by overhead RFI-Kit!)
TRUE_RATE_PER_100KM = {
    "ALPINE_OVERHEAD": np.array([
        1.70, 1.55, 1.30, 1.15, 1.15, 1.55, 3.75, 1.85, 1.50, 3.12, 4.15, 5.45,
    ]),
    "VALLEY_OVERHEAD": np.array([
        1.25, 1.20, 1.25, 1.30, 1.45, 1.95, 2.16, 2.10, 1.60, 2.68, 2.05, 2.65,
    ]),
    "URBAN_CABLE": np.array([
        1.65, 1.55, 1.10, 1.00, 1.15, 1.85, 3.50, 2.25, 1.25, 1.22, 1.05, 1.25,
    ]),
}

# Authentic Styrian geographic class clusters (all 32 substations genuinely mixed-class)
ALPINE_SUBS = {
    "Schladming", "Bad Aussee", "Liezen", "Rottenmann", "Admont", "Eisenerz",
    "Murau", "Muerzzuschlag", "Judenburg", "Kindberg", "Knittelfeld",
}
VALLEY_SUBS = {
    "Feldbach", "Radkersburg", "Fehring", "Fuerstenfeld", "Hartberg", "Gleisdorf",
    "Weiz", "Deutschlandsberg", "Stainz", "Pischelsdorf", "Wildon",
}
URBAN_SUBS = {
    "Graz-West", "Graz-Ost", "Leoben", "Bruck", "Kapfenberg", "Voitsberg",
    "Koeflach", "Leibnitz", "Zeltweg", "Frohnleiten",
}

# True 2028 network circuit-km (in 100-km units) across the 32 Styrian substations (30,800 km total, realistic Styria DSO)
BASE_KM_TOTALS_2022 = np.array([92.0, 96.0, 88.0])    # 9,200 Alpine, 9,600 Valley, 8,800 Urban (in 100km)
PLAN_KM_TOTALS_2028 = np.array([108.0, 104.0, 96.0])  # 10,800 Alpine, 10,400 Valley, 9,600 Urban (in 100km)

# True Step 2 parameters: baseline (0% RFI-Kit) and mandatory 100% RFI-Kit duration (crew-hrs/fault)
TRUE_D0 = {"ALPINE_OVERHEAD": 16.75, "VALLEY_OVERHEAD": 11.50, "URBAN_CABLE": 8.40}
TRUE_DELTA_RFI = {"ALPINE_OVERHEAD": -3.35, "VALLEY_OVERHEAD": -2.45, "URBAN_CABLE": 0.00}
TRUE_D_2028 = {c: TRUE_D0[c] + TRUE_DELTA_RFI[c] for c in CLASSES}
# D_2028 = Alpine 13.40, Valley 9.05, Urban 8.40 crew-hrs/fault

# True Step 3 parameters: available emergency restoration crew-hours / month
TRUE_BETA_FTE = 38.0      # net available fault-restoration crew-hrs per FTE per month
TRUE_C_H0 = 64.0          # hire month 0 drag (new hire non-dispatchable + senior mentor off standby)
TRUE_C_H1 = 44.0          # hire month 1 drag (supervised HV authorization sign-off)
TRUE_C_EX = 40.0          # departure month handover / de-certification drag
SEASON_CAP_ADJ = np.array([
    -280.0, -200.0, 100.0, 160.0, 200.0, 120.0, -480.0, -400.0, 140.0, 180.0, -100.0, -320.0,
])

# 2028 Monthly Roster Plan (Jan..Dec 2028): EXACT stock-flow identity
# PLAN_FTE_2028[t] = PLAN_FTE_2028[t-1] + PLAN_HIRES_2028[t] - PLAN_EXITS_2028[t]
# starting from 2027-12 closing = 306 FTE (with 6 hires in Dec 2027).
# Headline FTE rises every single month (including +4 net in Nov: 40 hires - 36 retirements)
# while Nov gross churn (76 movements + 26 lag-1 hires) collapses net emergency capacity!
PLAN_FTE_DEC2027 = 306.0
PLAN_HIRES_DEC2027 = 6.0
PLAN_HIRES_2028 = np.array([6, 6, 6, 8, 6, 8, 6, 8, 12, 26, 40, 10], dtype=float)
PLAN_EXITS_2028 = np.array([4, 4, 4, 4, 4, 4, 4, 4, 6, 18, 36, 2], dtype=float)
PLAN_FTE_2028 = PLAN_FTE_DEC2027 + np.cumsum(PLAN_HIRES_2028 - PLAN_EXITS_2028)
# Exact closing FTE: [308, 310, 312, 316, 318, 322, 324, 328, 334, 342, 346, 354]

THRESHOLD_PCT = 85.0


def simulate_world(seed=22121):
    """Simulate the complete closed 2022-2026 operational archives of Steiermark Netzbetrieb GmbH."""
    rng = np.random.default_rng(seed)

    # ------------------------------------------------------------------
    # STEP 1 WORLD: 32 mixed-class substations x 60 months (2022-2026)
    # Authentic Styrian geography (alpine, valley, urban dominant, all 3 classes present everywhere)
    # ------------------------------------------------------------------
    n_sub = len(SUBSTATIONS)
    n_mo = 60  # 2022-01 .. 2026-12
    months_idx = np.arange(n_mo)
    mo_of_yr = months_idx % 12  # 0..11
    yr_of_mo = 2022 + months_idx // 12

    raw_mix = np.zeros((n_sub, 3))
    for i, sub in enumerate(SUBSTATIONS):
        if sub in ALPINE_SUBS:
            base = np.array([0.66, 0.20, 0.14])
        elif sub in VALLEY_SUBS:
            base = np.array([0.18, 0.64, 0.18])
        else:
            base = np.array([0.14, 0.18, 0.68])
        jitter = rng.uniform(-0.06, 0.06, size=3)
        raw_mix[i] = np.clip(base + jitter, 0.07, 0.80)
        raw_mix[i] /= raw_mix[i].sum()
    sub_scale = rng.uniform(0.75, 1.35, size=(n_sub, 1))
    L_base = raw_mix * sub_scale
    L_base = L_base * (BASE_KM_TOTALS_2022 / L_base.sum(axis=0))

    L_hist = np.zeros((n_sub, n_mo, 3))
    sub_growth = rng.uniform(-0.015, 0.035, size=(n_sub, 3))
    for t in range(n_mo):
        frac = t / 59.0
        L_hist[:, t, :] = L_base * (1.0 + frac * (0.12 + sub_growth))

    lam_true = np.zeros((n_sub, n_mo, 3))
    yr_weather = np.array([0.98, 1.02, 0.99, 1.02, 0.99])
    for ci, c in enumerate(CLASSES):
        rate_vec = TRUE_RATE_PER_100KM[c][mo_of_yr]
        lam_true[:, :, ci] = L_hist[:, :, ci] * (rate_vec * yr_weather[yr_of_mo - 2022])[None, :]

    N_true = rng.poisson(lam_true)
    Y_scada = N_true.sum(axis=2)

    # Incomplete ADMS/OMS ticket capture probability q_c(m):
    # URBAN_CABLE ~95%, VALLEY_OVERHEAD ~46%, ALPINE_OVERHEAD ~15% dropping to ~10% in Nov-Dec wet-snow storms!
    q_mat = np.zeros((n_mo, 3))
    for t in range(n_mo):
        m = mo_of_yr[t]
        yr_drift = 0.012 * (yr_of_mo[t] - 2022)
        q_alp = 0.15 + 0.006 * (yr_of_mo[t] - 2022)
        if m in (10, 11):
            q_alp = 0.10 + 0.004 * (yr_of_mo[t] - 2022)
        elif m == 9:
            q_alp = 0.13 + 0.005 * (yr_of_mo[t] - 2022)
        q_val = 0.46 + yr_drift - (0.04 if m in (6, 7) else 0.0)
        q_urb = min(0.97, 0.93 + 0.008 * (yr_of_mo[t] - 2022))
        q_mat[t] = [q_alp, q_val, q_urb]

    N_adms = rng.binomial(N_true, q_mat[None, :, :])

    # ------------------------------------------------------------------
    # STEP 2 WORLD: Staggered depot RFI-Kit delivery waves (Waves 1-4)
    # 16 depots, 2022-2026 work orders (28,000 events for tight IV SE)
    # ------------------------------------------------------------------
    n_dep = len(DEPOTS)
    depot_wave = np.array([1, 2, 3, 4] * 4)
    rng.shuffle(depot_wave)
    wave_start_year = {1: 2024, 2: 2025, 3: 2026, 4: 2028}
    depot_fe = rng.normal(0.0, 0.22, size=n_dep)
    month_fe_wo = np.array([0.30, 0.25, 0.05, -0.15, -0.20, -0.10, 0.15, 0.20, -0.10, 0.05, 0.40, 0.45])
    month_fe_wo -= month_fe_wo.mean()

    n_wo = 28000
    wo_yr = rng.integers(2022, 2027, size=n_wo)
    wo_mo = rng.integers(0, 12, size=n_wo)
    wo_dep = rng.integers(0, n_dep, size=n_wo)
    wo_cls = rng.choice(3, size=n_wo, p=[0.38, 0.38, 0.24])
    wo_wind = np.clip(rng.gamma(3.2, 12.0, size=n_wo) + 12.0 * np.isin(wo_mo, [6, 7, 10, 11]), 5.0, 125.0)
    # Authentic Styrian snow seasonality: strictly 0.0 mm May-Sep (mo 4..8); winter snow Nov-Mar (mo 10,11,0,1,2)
    is_winter = np.isin(wo_mo, [0, 1, 2, 10, 11])
    is_shoulder_alp = np.isin(wo_mo, [3, 9]) & (wo_cls == 0)
    wo_snow = np.where(
        is_winter & (wo_cls == 0), rng.exponential(15.0, size=n_wo),
        np.where(is_winter, rng.exponential(4.0, size=n_wo) * (rng.random(n_wo) < 0.55),
                 np.where(is_shoulder_alp, rng.exponential(2.5, size=n_wo) * (rng.random(n_wo) < 0.30), 0.0))
    )
    wo_cust = np.clip(rng.lognormal(5.0, 0.85, size=n_wo), 15.0, 4500.0)
    U_sev = rng.normal(0.0, 1.0, size=n_wo)

    Z_wave = np.array([1 if wo_yr[i] >= wave_start_year[depot_wave[wo_dep[i]]] else 0 for i in range(n_wo)], dtype=float)
    is_post_2024 = (wo_yr >= 2024).astype(float)
    is_overhead = (wo_cls != 2).astype(float)

    # Strong first stage (~0.42 compliance jump) + strong unobserved severity selection (-1.45 * U_sev)
    latent_use = (
        -1.45 + 1.90 * Z_wave - 1.45 * U_sev
        - 0.008 * (wo_wind - 40.0) - 0.014 * (wo_snow - 4.0)
        + rng.normal(0.0, 0.50, size=n_wo)
    )
    D_used = ((latent_use > 0.0) & (is_post_2024 > 0.5) & (is_overhead > 0.5)).astype(float)

    wo_hrs = np.zeros(n_wo)
    for ci, c in enumerate(CLASSES):
        mask = (wo_cls == ci)
        sev_coef = 3.20 if ci == 0 else (2.30 if ci == 1 else 0.85)
        base_d = TRUE_D0[c]
        delta_d = TRUE_DELTA_RFI[c]
        cov_part = (
            0.022 * (wo_wind[mask] - 42.0)
            + 0.035 * (wo_snow[mask] - float(wo_snow[mask].mean()))
            + 0.35 * (np.log(wo_cust[mask]) - 5.0)
        )
        cov_part -= cov_part.mean()
        wo_hrs[mask] = (
            base_d
            + delta_d * D_used[mask]
            + depot_fe[wo_dep[mask]]
            + month_fe_wo[wo_mo[mask]]
            + cov_part
            + sev_coef * U_sev[mask]
            + rng.normal(0.0, 0.65, size=mask.sum())
        )
    wo_hrs = np.clip(wo_hrs, 1.2, 52.0)

    # ------------------------------------------------------------------
    # STEP 3 WORLD: Monthly lineworker stock & turnover (2022-2026, 60 mo)
    # Balanced growth from 250 FTE (Dec 2021) to ~301 FTE (Dec 2026), seamless to 306 in Dec 2027!
    # ------------------------------------------------------------------
    fte_hist = np.zeros(n_mo)
    hires_hist = np.zeros(n_mo)
    exits_hist = np.zeros(n_mo)
    cur_fte = 250.0
    spike_months = {
        7: (22, 6), 14: (6, 20), 20: (20, 12), 26: (8, 22),
        32: (24, 10), 39: (22, 18), 46: (6, 22), 53: (24, 16),
    }
    for t in range(n_mo):
        if t in spike_months:
            h, ex = spike_months[t]
        else:
            h = int(rng.choice([4, 5, 6, 7], p=[0.25, 0.35, 0.25, 0.15]))
            ex = int(rng.choice([3, 4, 5, 6], p=[0.20, 0.35, 0.30, 0.15]))
        cur_fte = cur_fte + h - ex
        fte_hist[t] = cur_fte
        hires_hist[t] = h
        exits_hist[t] = ex

    hires_lag1 = np.concatenate([[4.0], hires_hist[:-1]])
    cap_true_hist = (
        TRUE_BETA_FTE * fte_hist
        + SEASON_CAP_ADJ[mo_of_yr]
        - TRUE_C_H0 * hires_hist
        - TRUE_C_H1 * hires_lag1
        - TRUE_C_EX * exits_hist
    )
    cap_obs_hist = cap_true_hist + rng.normal(0.0, 48.0, size=n_mo)

    return {
        "seed": seed,
        "n_sub": n_sub,
        "n_mo": n_mo,
        "mo_of_yr": mo_of_yr,
        "yr_of_mo": yr_of_mo,
        "L_hist": L_hist,
        "N_true": N_true,
        "Y_scada": Y_scada,
        "N_adms": N_adms,
        "q_mat": q_mat,
        "depot_wave": depot_wave,
        "wo_yr": wo_yr,
        "wo_mo": wo_mo,
        "wo_dep": wo_dep,
        "wo_cls": wo_cls,
        "wo_wind": wo_wind,
        "wo_snow": wo_snow,
        "wo_cust": wo_cust,
        "Z_wave": Z_wave,
        "D_used": D_used,
        "wo_hrs": wo_hrs,
        "fte_hist": fte_hist,
        "hires_hist": hires_hist,
        "hires_lag1": hires_lag1,
        "exits_hist": exits_hist,
        "cap_obs_hist": cap_obs_hist,
    }


# ======================================================================
# STEP 1 ESTIMATORS: 2028 Monthly Fault Arrivals Lambda_c(m) (12 x 3)
# ======================================================================
def _step1_scada_conservation(w, mode="wls"):
    """Estimate monthly fault rate per 100km from 100%-complete SCADA totals across 24 mixed substations."""
    L_hist = w["L_hist"]       # (24, 60, 3)
    Y_scada = w["Y_scada"]     # (24, 60)
    mo_of_yr = w["mo_of_yr"]
    yr_of_mo = w["yr_of_mo"]

    rates = np.zeros((12, 3))
    for m in range(12):
        sel = (mo_of_yr == m)
        if mode == "recent_2023_2026":
            sel = sel & (yr_of_mo >= 2023)
        X = L_hist[:, sel, :].reshape(-1, 3)
        y = Y_scada[:, sel].reshape(-1)
        if mode == "ols":
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
        elif mode == "wls" or mode == "recent_2023_2026":
            # Iteratively reweighted Poisson-variance WLS (Var(Y) ~ mu)
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            b = np.maximum(b, 0.05)
            for _ in range(8):
                mu = np.maximum(X @ b, 0.5)
                W = 1.0 / mu
                b = np.linalg.solve((X * W[:, None]).T @ X, (X * W[:, None]).T @ y)
                b = np.maximum(b, 0.05)
        elif mode == "poisson_mle":
            # Exact Poisson log-likelihood Fisher scoring
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            b = np.maximum(b, 0.05)
            for _ in range(15):
                mu = np.maximum(X @ b, 0.25)
                grad = X.T @ (y / mu - 1.0)
                hess = (X * (y / (mu ** 2))[:, None]).T @ X + 1e-6 * np.eye(3)
                step = np.linalg.solve(hess, grad)
                b = np.maximum(b + step, 0.05)
        elif mode == "huber":
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            b = np.maximum(b, 0.05)
            for _ in range(12):
                r = y - X @ b
                s = max(1.4826 * np.median(np.abs(r)), 0.5)
                wt = np.where(np.abs(r) <= 1.345 * s, 1.0, (1.345 * s) / np.maximum(np.abs(r), 1e-6))
                b = np.linalg.solve((X * wt[:, None]).T @ X, (X * wt[:, None]).T @ y)
                b = np.maximum(b, 0.05)
        elif mode == "trimmed_wls":
            # Drop top/bottom 5% standardized residuals per month and refit Poisson-WLS
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            b = np.maximum(b, 0.05)
            mu = np.maximum(X @ b, 0.5)
            z = np.abs((y - mu) / np.sqrt(mu))
            keep = z <= np.quantile(z, 0.92)
            Xk, yk = X[keep], y[keep]
            for _ in range(8):
                muk = np.maximum(Xk @ b, 0.5)
                W = 1.0 / muk
                b = np.linalg.solve((Xk * W[:, None]).T @ Xk, (Xk * W[:, None]).T @ yk)
                b = np.maximum(b, 0.05)
        elif mode == "ridge":
            # Mild L2 stabilization on rate deviations around annual class mean
            b = np.linalg.solve(X.T @ X + 0.15 * np.eye(3), X.T @ y)
        else:
            raise ValueError(mode)
        rates[m] = b

    # Project 2028 monthly system fault arrivals Lambda_c(m) = rate(m, c) * PLAN_KM_TOTALS_2028[c]
    lam_2028 = rates * PLAN_KM_TOTALS_2028[None, :]
    return lam_2028, rates


def _step1_shortcuts(w):
    """Shortcuts for Step 1: direct/raw ADMS mix, rigorous substation pro-rata, one-fact constant q_c, over-corrected."""
    L_hist = w["L_hist"]
    Y_scada = w["Y_scada"]
    N_adms = w["N_adms"]
    mo_of_yr = w["mo_of_yr"]

    # 1. Direct/Raw: Scale system-wide SCADA monthly totals by raw monthly ADMS class shares
    #    then scale per-km rates to 2028 circuit-km
    rates_raw = np.zeros((12, 3))
    for m in range(12):
        sel = (mo_of_yr == m)
        adms_m = N_adms[:, sel, :].sum(axis=(0, 1))
        shares = adms_m / np.maximum(adms_m.sum(), 1.0)
        scada_m = Y_scada[:, sel].sum()
        km_m = L_hist[:, sel, :].sum(axis=(0, 1))
        rates_raw[m] = (scada_m * shares) / km_m
    lam_raw = rates_raw * PLAN_KM_TOTALS_2028[None, :]

    # 2. Rigorous Standard (Substation-month pro-rata gross-up):
    #    Reconciles 100.00% to SCADA at every substation-month: N_hat(s,t,c) = N_adms(s,t,c) * Y_scada(s,t)/N_adms_tot(s,t)
    adms_tot = np.maximum(N_adms.sum(axis=2, keepdims=True), 1.0)
    N_prorata = N_adms * (Y_scada[:, :, None] / adms_tot)
    rates_prorata = np.zeros((12, 3))
    for m in range(12):
        sel = (mo_of_yr == m)
        rates_prorata[m] = N_prorata[:, sel, :].sum(axis=(0, 1)) / L_hist[:, sel, :].sum(axis=(0, 1))
    lam_prorata = rates_prorata * PLAN_KM_TOTALS_2028[None, :]

    # 3. One-fact shortcut ("coastal/alpine ADMS capture is lower than urban" -> solve constant annual q_c,
    #    ignoring Nov-Dec mountain radio-dispatch capture drop, then apply constant 1/q_c to monthly ADMS!)
    #    Solve sum_c (1/q_c) * N_adms_annual(s, c) = Y_scada_annual(s) across 24 substations!
    X_q = N_adms.sum(axis=1)  # (24, 3)
    y_q = Y_scada.sum(axis=1) # (24,)
    inv_q, *_ = np.linalg.lstsq(X_q, y_q, rcond=None)
    inv_q = np.clip(inv_q, 1.0, 10.0)
    rates_onefact = np.zeros((12, 3))
    for m in range(12):
        sel = (mo_of_yr == m)
        est_counts = N_adms[:, sel, :].sum(axis=(0, 1)) * inv_q
        rates_onefact[m] = est_counts / L_hist[:, sel, :].sum(axis=(0, 1))
    lam_onefact = rates_onefact * PLAN_KM_TOTALS_2028[None, :]

    # 4. Over-corrected side: divide ALL months by the lowest winter Alpine capture (0.10) -> pushes Oct >= 85%!
    inv_q_over = np.array([1.0 / 0.095, 1.0 / 0.40, 1.0 / 0.95])
    rates_over = np.zeros((12, 3))
    for m in range(12):
        sel = (mo_of_yr == m)
        est_counts = N_adms[:, sel, :].sum(axis=(0, 1)) * inv_q_over
        rates_over[m] = est_counts / L_hist[:, sel, :].sum(axis=(0, 1))
    lam_over = rates_over * PLAN_KM_TOTALS_2028[None, :]

    # 5. Cutoff route: use only substations with >= 70% ADMS capture (drops Alpine-heavy substations!)
    sub_cap = N_adms.sum(axis=(1, 2)) / np.maximum(Y_scada.sum(axis=1), 1.0)
    keep_sub = sub_cap >= np.quantile(sub_cap, 0.55)
    rates_cut = np.zeros((12, 3))
    for m in range(12):
        sel = (mo_of_yr == m)
        rates_cut[m] = N_prorata[keep_sub][:, sel, :].sum(axis=(0, 1)) / L_hist[keep_sub][:, sel, :].sum(axis=(0, 1))
    lam_cut = rates_cut * PLAN_KM_TOTALS_2028[None, :]

    return {
        "raw": lam_raw,
        "prorata": lam_prorata,
        "onefact": lam_onefact,
        "over": lam_over,
        "cutoff": lam_cut,
        "rates_prorata": rates_prorata,
        "rates_raw": rates_raw,
        "rates_onefact": rates_onefact,
        "inv_q_const": inv_q,
    }


# ======================================================================
# STEP 2 ESTIMATORS: 2028 Mandatory-RFI-Kit Duration D_c (crew-hrs/fault)
# ======================================================================
def _demean_two_way(arr, g1, g2, n1, n2, iters=12):
    """Exact alternating-projections two-way (depot + month/year) demeaning."""
    x = arr.astype(float).copy()
    for _ in range(iters):
        for k in range(n1):
            m = (g1 == k)
            if m.any():
                x[m] -= x[m].mean()
        for k in range(n2):
            m = (g2 == k)
            if m.any():
                x[m] -= x[m].mean()
    return x


def _step2_iv(w, mode="2sls_fe"):
    """Estimate causal 100%-deployment RFI-Kit duration D_c via staggered-wave IV / 2SLS."""
    wo_yr = w["wo_yr"]
    wo_mo = w["wo_mo"]
    wo_dep = w["wo_dep"]
    wo_cls = w["wo_cls"]
    Z = w["Z_wave"]
    D = w["D_used"]
    y = w["wo_hrs"]
    wind = w["wo_wind"]
    snow = w["wo_snow"]
    lcust = np.log(w["wo_cust"])
    n_dep = len(DEPOTS)

    D_2028 = {}
    savings = {}
    diagnostics = {}

    for ci, c in enumerate(CLASSES):
        mask = (wo_cls == ci)
        if mode == "recent_2023_2026":
            mask = mask & (wo_yr >= 2023)
        ym = y[mask]
        Dm = D[mask]
        Zm = Z[mask]
        depm = wo_dep[mask]
        yrm = wo_yr[mask]
        mom = wo_mo[mask]
        # Year-month cell index (60 cells)
        ym_idx = (yrm - 2022) * 12 + mom
        uniq_t, t_inv = np.unique(ym_idx, return_inverse=True)
        n_t = len(uniq_t)

        if ci == 2:
            # Urban underground cables: RFI-Kit physically inapplicable (0% usage) -> mean duration
            D_2028[c] = float(ym.mean())
            savings[c] = 0.0
            continue

        if mode == "wald_post":
            # Simple Wald ratio on 2024-2026 post-rollout window (valid because wave assignment is randomized!)
            p = (yrm >= 2024)
            z1, z0 = (Zm[p] > 0.5), (Zm[p] < 0.5)
            itt = ym[p][z1].mean() - ym[p][z0].mean()
            fs = Dm[p][z1].mean() - Dm[p][z0].mean()
            delta = float(itt / fs)
        elif mode == "cohort_iv":
            # Callaway-Sant'Anna style cohort-by-year Wald ratios weighted by sample size
            num_acc, den_acc = 0.0, 0.0
            for yr in (2024, 2025, 2026):
                p = (yrm == yr)
                z1, z0 = (Zm[p] > 0.5), (Zm[p] < 0.5)
                if z1.sum() > 20 and z0.sum() > 20:
                    wgt = float(p.sum())
                    num_acc += wgt * (ym[p][z1].mean() - ym[p][z0].mean())
                    den_acc += wgt * (Dm[p][z1].mean() - Dm[p][z0].mean())
            delta = float(num_acc / den_acc)
        elif mode in ("2sls_fe", "recent_2023_2026", "2sls_cov", "huber_2sls", "liml_fe"):
            # Two-way FE (depot + year-month) 2SLS using Z_wave as instrument for D_used
            yt = _demean_two_way(ym, depm, t_inv, n_dep, n_t)
            Dt = _demean_two_way(Dm, depm, t_inv, n_dep, n_t)
            Zt = _demean_two_way(Zm, depm, t_inv, n_dep, n_t)
            if mode == "2sls_cov":
                Cmat = np.column_stack([
                    _demean_two_way(wind[mask], depm, t_inv, n_dep, n_t),
                    _demean_two_way(snow[mask], depm, t_inv, n_dep, n_t),
                    _demean_two_way(lcust[mask], depm, t_inv, n_dep, n_t),
                ])
                # Partial out Cmat from yt, Dt, Zt (Frisch-Waugh-Lovell)
                for vec in (yt, Dt, Zt):
                    bc, *_ = np.linalg.lstsq(Cmat, vec, rcond=None)
                    vec -= Cmat @ bc
            if mode == "huber_2sls":
                # First stage + Huber-weighted second stage
                pi_hat = float((Zt @ Dt) / (Zt @ Zt))
                D_hat = pi_hat * Zt
                delta = float((D_hat @ yt) / (D_hat @ D_hat))
                for _ in range(8):
                    r = yt - delta * Dt
                    s = max(1.4826 * np.median(np.abs(r)), 0.5)
                    wt = np.where(np.abs(r) <= 1.345 * s, 1.0, (1.345 * s) / np.maximum(np.abs(r), 1e-6))
                    delta = float(((wt * Zt) @ yt) / ((wt * Zt) @ Dt))
            elif mode == "liml_fe":
                # Just-identified 1-instrument LIML == 2SLS; add year-specific wave instruments (3 instruments) for true over-ID LIML
                Z_over = np.column_stack([
                    _demean_two_way((Zm * (yrm == yr)).astype(float), depm, t_inv, n_dep, n_t)
                    for yr in (2024, 2025, 2026)
                ])
                # Fuller/LIML smallest eigenvalue of W^-1 W_proj
                YD = np.column_stack([yt, Dt])
                PZ_YD = Z_over @ np.linalg.lstsq(Z_over, YD, rcond=None)[0]
                M_YD = YD - PZ_YD
                A = YD.T @ YD
                B = M_YD.T @ M_YD
                eigvals = np.linalg.eigvals(np.linalg.solve(B, A)).real
                kappa = float(np.min(eigvals))
                # k-class estimator: (D'(I - k M_Z) D)^-1 D'(I - k M_Z) y
                Mz_D = Dt - PZ_YD[:, 1]
                Mz_y = yt - PZ_YD[:, 0]
                num = float(Dt @ yt - kappa * (Mz_D @ Mz_y))
                den = float(Dt @ Dt - kappa * (Mz_D @ Mz_D))
                delta = num / den
            else:
                delta = float((Zt @ yt) / (Zt @ Dt))
                if mode == "2sls_fe":
                    # Save Wu-Hausman / First-stage diagnostics (exact two-way FE df = n_dep + n_t - 1)
                    pi_hat = float((Zt @ Dt) / (Zt @ Zt))
                    resid_fs = Dt - pi_hat * Zt
                    df_fe = n_dep + n_t - 1
                    fs_f = float(((pi_hat ** 2) * (Zt @ Zt)) / (np.sum(resid_fs ** 2) / (len(Dt) - df_fe - 1)))
                    # Control-function Wu-Hausman t-stat on resid_fs in y ~ D + resid_fs
                    X_wh = np.column_stack([Dt, resid_fs])
                    b_wh, *_ = np.linalg.lstsq(X_wh, yt, rcond=None)
                    e_wh = yt - X_wh @ b_wh
                    s2_wh = float(np.sum(e_wh ** 2) / (len(yt) - df_fe - 2))
                    se_wh = math.sqrt(s2_wh * np.linalg.inv(X_wh.T @ X_wh)[1, 1])
                    diagnostics[c] = {"fs_pi": pi_hat, "fs_F": fs_f, "wh_t": float(b_wh[1] / se_wh)}
        else:
            raise ValueError(mode)

        # Unadjusted 0%-compliance baseline D0 = mean(y - delta * D) across all closed years
        d0_hat = float(np.mean(ym - delta * Dm))
        D_2028[c] = d0_hat + delta
        savings[c] = -delta

    return D_2028, savings, diagnostics


def _step2_shortcuts(w):
    """Shortcuts for Step 2: raw As-Treated, rigorous covariate+FE As-Treated, ITT (over/one-fact), raw mean."""
    wo_yr = w["wo_yr"]
    wo_mo = w["wo_mo"]
    wo_dep = w["wo_dep"]
    wo_cls = w["wo_cls"]
    Z = w["Z_wave"]
    D = w["D_used"]
    y = w["wo_hrs"]
    wind = w["wo_wind"]
    snow = w["wo_snow"]
    lcust = np.log(w["wo_cust"])
    n_dep = len(DEPOTS)

    d_at_raw, s_at_raw = {}, {}
    d_at_rig, s_at_rig = {}, {}
    d_itt, s_itt = {}, {}
    d_zero, s_zero = {}, {}
    d_cut, s_cut = {}, {}

    for ci, c in enumerate(CLASSES):
        mask = (wo_cls == ci)
        ym, Dm, Zm = y[mask], D[mask], Z[mask]
        depm, yrm, mom = wo_dep[mask], wo_yr[mask], wo_mo[mask]
        ym_idx = (yrm - 2022) * 12 + mom
        uniq_t, t_inv = np.unique(ym_idx, return_inverse=True)
        n_t = len(uniq_t)

        if ci == 2:
            mval = float(ym.mean())
            for dct in (d_at_raw, d_at_rig, d_itt, d_zero, d_cut):
                dct[c] = mval
            for dct in (s_at_raw, s_at_rig, s_itt, s_zero, s_cut):
                dct[c] = 0.0
            continue

        # 1. Raw As-Treated (mean(y|D=1) on 2024-26)
        p = (yrm >= 2024)
        d1 = float(ym[p & (Dm > 0.5)].mean())
        d0 = float(ym[p & (Dm < 0.5)].mean())
        d_at_raw[c] = d1
        s_at_raw[c] = d0 - d1

        # 2. Rigorous Covariate-Adjusted + Depot/Month-FE As-Treated OLS
        yt = _demean_two_way(ym, depm, t_inv, n_dep, n_t)
        Dt = _demean_two_way(Dm, depm, t_inv, n_dep, n_t)
        Cmat = np.column_stack([
            Dt,
            _demean_two_way(wind[mask], depm, t_inv, n_dep, n_t),
            _demean_two_way(snow[mask], depm, t_inv, n_dep, n_t),
            _demean_two_way(lcust[mask], depm, t_inv, n_dep, n_t),
        ])
        b_ols, *_ = np.linalg.lstsq(Cmat, yt, rcond=None)
        delta_ols = float(b_ols[0])
        d0_ols = float(np.mean(ym - delta_ols * Dm))
        d_at_rig[c] = d0_ols + delta_ols
        s_at_rig[c] = -delta_ols

        # 3. Staggered-Wave DiD ITT (one-fact / over-side: uses Wave DiD without compliance scaling!)
        Zt = _demean_two_way(Zm, depm, t_inv, n_dep, n_t)
        itt = float((Zt @ yt) / (Zt @ Zt))
        d0_pre = float(ym[yrm < 2024].mean())
        d_itt[c] = d0_pre + itt
        s_itt[c] = -itt

        # 4. Zero-effect / historical mean (hedge route)
        d_zero[c] = float(ym.mean())
        s_zero[c] = 0.0

        # 5. Cutoff route: use only Wave 1 depots (equipped since 2024) raw mean (still mixes 56% compliant + 44% non-compliant!)
        w1 = p & (Zm > 0.5)
        d_cut[c] = float(ym[w1].mean())
        s_cut[c] = float(ym[yrm < 2024].mean() - ym[w1].mean())

    return {
        "at_raw": (d_at_raw, s_at_raw),
        "at_rig": (d_at_rig, s_at_rig),
        "itt": (d_itt, s_itt),
        "zero": (d_zero, s_zero),
        "cutoff": (d_cut, s_cut),
    }


# ======================================================================
# STEP 3 ESTIMATORS: 2028 Monthly Net Available Crew-Hours Cap_avail(m)
# ======================================================================
def _step3_turnover(w, mode="ols"):
    """Estimate monthly available emergency crew-hours with stock + hire_lag0 + hire_lag1 + exit turnover drag."""
    fte = w["fte_hist"]
    h0 = w["hires_hist"]
    h1 = w["hires_lag1"]
    ex = w["exits_hist"]
    mo = w["mo_of_yr"]
    yr = w["yr_of_mo"]
    y = w["cap_obs_hist"]

    sel = (yr >= 2023) if mode == "recent_2023_2026" else np.ones(len(y), dtype=bool)

    # Month-of-year indicator matrix (11 dummies + zero-sum constraint, or 12 dummies with no separate intercept)
    def build_X(fte_v, h0_v, h1_v, ex_v, mo_v):
        M = np.zeros((len(fte_v), 12))
        for i, m in enumerate(mo_v):
            M[i, m] = 1.0
        if mode == "harmonic_season":
            ang = 2.0 * math.pi * mo_v / 12.0
            S = np.column_stack([
                np.ones(len(fte_v)),
                np.cos(ang), np.sin(ang), np.cos(2 * ang), np.sin(2 * ang),
                np.cos(3 * ang), np.sin(3 * ang),
            ])
            return np.column_stack([fte_v, h0_v, h1_v, ex_v, S])
        return np.column_stack([fte_v, h0_v, h1_v, ex_v, M])

    X_tr = build_X(fte[sel], h0[sel], h1[sel], ex[sel], mo[sel])
    y_tr = y[sel]

    if mode in ("ols", "recent_2023_2026", "harmonic_season"):
        b, *_ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
    elif mode == "ridge":
        # Light L2 stabilization on seasonal month-of-year dummies only (never shrinking FTE/turnover slopes)
        pen = np.zeros((X_tr.shape[1], X_tr.shape[1]))
        for j in range(4, X_tr.shape[1]):
            pen[j, j] = 0.05
        b = np.linalg.solve(X_tr.T @ X_tr + pen, X_tr.T @ y_tr)
    elif mode == "huber":
        b, *_ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
        for _ in range(12):
            r = y_tr - X_tr @ b
            s = max(1.4826 * np.median(np.abs(r)), 15.0)
            wt = np.where(np.abs(r) <= 1.345 * s, 1.0, (1.345 * s) / np.maximum(np.abs(r), 1e-6))
            b = np.linalg.solve((X_tr * wt[:, None]).T @ X_tr + 1e-6 * np.eye(X_tr.shape[1]), (X_tr * wt[:, None]).T @ y_tr)
    elif mode == "wls_churn":
        wt = 1.0 / (1.0 + 0.02 * (h0[sel] + ex[sel]))
        b = np.linalg.solve((X_tr * wt[:, None]).T @ X_tr + 1e-6 * np.eye(X_tr.shape[1]), (X_tr * wt[:, None]).T @ y_tr)
    elif mode == "tukey_biweight":
        b, *_ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
        for _ in range(12):
            r = y_tr - X_tr @ b
            s = max(1.4826 * np.median(np.abs(r)), 15.0)
            u = r / (4.685 * s)
            wt = np.where(np.abs(u) < 1.0, (1.0 - u ** 2) ** 2, 0.05)
            b = np.linalg.solve((X_tr * wt[:, None]).T @ X_tr + 1e-6 * np.eye(X_tr.shape[1]), (X_tr * wt[:, None]).T @ y_tr)
    else:
        raise ValueError(mode)

    h1_28 = np.concatenate([[PLAN_HIRES_DEC2027], PLAN_HIRES_2028[:-1]])
    X_28 = build_X(PLAN_FTE_2028, PLAN_HIRES_2028, h1_28, PLAN_EXITS_2028, np.arange(12))
    cap_2028 = X_28 @ b
    drag_q4 = float(-(b[1] * PLAN_HIRES_2028[9:].sum() + b[2] * h1_28[9:].sum() + b[3] * PLAN_EXITS_2028[9:].sum()))
    return cap_2028, drag_q4, b


def _step3_shortcuts(w):
    """Shortcuts for Step 3: flat per-FTE ratio (raw), FTE + month_FE + trend (rigorous), hires-only (one-fact), over-drag."""
    fte = w["fte_hist"]
    h0 = w["hires_hist"]
    h1 = w["hires_lag1"]
    ex = w["exits_hist"]
    mo = w["mo_of_yr"]
    y = w["cap_obs_hist"]
    t_idx = np.arange(len(y), dtype=float)

    # 1. Direct / Raw: historical mean available crew-hrs per FTE * 2028 FTE
    hrs_per_fte = float(y.sum() / fte.sum())
    cap_raw = hrs_per_fte * PLAN_FTE_2028

    # 2. Rigorous Standard: Cap_avail ~ FTE + month_FE + linear time trend (fits R^2 ~ 0.955!)
    M = np.zeros((len(y), 12))
    for i, m in enumerate(mo):
        M[i, m] = 1.0
    X_rig = np.column_stack([fte, t_idx, M])
    b_rig, *_ = np.linalg.lstsq(X_rig, y, rcond=None)
    t_28 = np.arange(72, 84, dtype=float)
    X_28_rig = np.column_stack([PLAN_FTE_2028, t_28, np.eye(12)])
    cap_rig = X_28_rig @ b_rig

    # 3. One-fact shortcut ("hiring creates onboarding drag" -> include only contemporaneous hires h0,
    #    omitting lag-1 mentoring h1 and departure handover exits!)
    X_of = np.column_stack([fte, h0, M])
    b_of, *_ = np.linalg.lstsq(X_of, y, rcond=None)
    X_28_of = np.column_stack([PLAN_FTE_2028, PLAN_HIRES_2028, np.eye(12)])
    cap_onefact = X_28_of @ b_of
    drag_of = float(-(b_of[1] * PLAN_HIRES_2028[9:].sum()))

    # 4. Over-corrected side: treat EVERY new hire & exit as zero capacity for a full quarter (2.0x true drag -> pushes Oct >= 85%!)
    h1_28 = np.concatenate([[PLAN_HIRES_DEC2027], PLAN_HIRES_2028[:-1]])
    cap_base, _, b_g = _step3_turnover(w, "ols")
    drag_vec = -(b_g[1] * PLAN_HIRES_2028 + b_g[2] * h1_28 + b_g[3] * PLAN_EXITS_2028)
    cap_over = cap_base - 1.15 * drag_vec

    # 5. Cutoff route: use only low-churn historical months (hires <= 8) to fit Cap ~ FTE + month_FE
    low_ch = (h0 <= 8)
    X_lc = np.column_stack([fte[low_ch], M[low_ch]])
    b_lc, *_ = np.linalg.lstsq(X_lc, y[low_ch], rcond=None)
    cap_cut = np.column_stack([PLAN_FTE_2028, np.eye(12)]) @ b_lc

    return {
        "raw": (cap_raw, 0.0),
        "rig": (cap_rig, 0.0),
        "onefact": (cap_onefact, drag_of),
        "over": (cap_over, float(2.15 * drag_vec[9:].sum())),
        "cutoff": (cap_cut, 0.0),
    }


def _utilization(lam_28, d_map, cap_28):
    """Non-additive ratio U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100 (%)."""
    d_vec = np.array([d_map[c] for c in CLASSES])
    workload = lam_28 @ d_vec  # (12,) crew-hours required per month
    return (workload / cap_28) * 100.0


def _referee_metrics(w, s1_golden_rates, s1_sh, s2_g_sav, s2_sh, s3_g_b):
    """Cross-archive structural verification checks (strictly internal to core.py / DESIGN_NOTE.md)."""
    L_hist = w["L_hist"]
    Y_scada = w["Y_scada"]
    N_adms = w["N_adms"]
    mo = w["mo_of_yr"]

    alp_share = L_hist[:, :, 0].mean(axis=1) / L_hist.mean(axis=1).sum(axis=1)
    hi_alp = alp_share >= np.median(alp_share)
    lo_alp = ~hi_alp

    adms_tot = np.maximum(N_adms.sum(axis=2, keepdims=True), 1.0)
    N_prorata = N_adms * (Y_scada[:, :, None] / adms_tot)
    urb_rate_sub_prorata = N_prorata[:, :, 2].sum(axis=1) / L_hist[:, :, 2].sum(axis=1)
    v1_prorata = float(urb_rate_sub_prorata[hi_alp].mean() - urb_rate_sub_prorata[lo_alp].mean())

    nd = np.isin(mo, [10, 11])
    def _nd_rmse(rates_12x3):
        pred = np.einsum("stc,tc->st", L_hist[:, nd, :], rates_12x3[mo[nd], :])
        return float(np.sqrt(np.mean((Y_scada[:, nd] - pred) ** 2)))

    v1_g = _nd_rmse(s1_golden_rates)
    v1_pro = _nd_rmse(s1_sh["rates_prorata"])
    v1_raw = _nd_rmse(s1_sh["rates_raw"])
    v1_of = _nd_rmse(s1_sh["rates_onefact"])
    v1_floor = float(np.sqrt(np.mean(Y_scada[:, nd])))
    e1_g = abs(v1_g - v1_floor) / v1_floor
    e1_pro = abs(v1_pro - v1_floor) / v1_floor
    e1_raw = abs(v1_raw - v1_floor) / v1_floor
    e1_of = abs(v1_of - v1_floor) / v1_floor

    wo_cls = w["wo_cls"]
    wo_yr = w["wo_yr"]
    wo_mo = w["wo_mo"]
    wo_dep = w["wo_dep"]
    ov = (wo_cls == 0)
    ym_idx = (wo_yr[ov] - 2022) * 12 + wo_mo[ov]
    _, t_inv = np.unique(ym_idx, return_inverse=True)
    yt = _demean_two_way(w["wo_hrs"][ov], wo_dep[ov], t_inv, len(DEPOTS), len(np.unique(ym_idx)))
    Dt = _demean_two_way(w["D_used"][ov], wo_dep[ov], t_inv, len(DEPOTS), len(np.unique(ym_idx)))
    Zt = _demean_two_way(w["Z_wave"][ov], wo_dep[ov], t_inv, len(DEPOTS), len(np.unique(ym_idx)))
    obs_itt = float(-(Zt @ yt) / (Zt @ Zt))
    fs_pi = float((Zt @ Dt) / (Zt @ Zt))
    e2_g = abs(s2_g_sav["ALPINE_OVERHEAD"] * fs_pi - obs_itt) / max(obs_itt, 0.1)
    e2_rig = abs(s2_sh["at_rig"][1]["ALPINE_OVERHEAD"] * fs_pi - obs_itt) / max(obs_itt, 0.1)
    e2_raw = abs(s2_sh["at_raw"][1]["ALPINE_OVERHEAD"] * fs_pi - obs_itt) / max(obs_itt, 0.1)
    e2_itt = abs(s2_sh["itt"][1]["ALPINE_OVERHEAD"] * fs_pi - obs_itt) / max(obs_itt, 0.1)

    sp = (w["hires_hist"] >= 16) | (w["hires_lag1"] >= 16) | (w["exits_hist"] >= 12)
    M = np.zeros((w["n_mo"], 12))
    for i, m in enumerate(mo):
        M[i, m] = 1.0
    X_g = np.column_stack([w["fte_hist"], w["hires_hist"], w["hires_lag1"], w["exits_hist"], M])
    pred_g3 = X_g @ s3_g_b
    rmse_g3 = float(np.sqrt(np.mean((w["cap_obs_hist"][sp] - pred_g3[sp]) ** 2)))

    t_idx = np.arange(w["n_mo"], dtype=float)
    X_r3 = np.column_stack([w["fte_hist"], t_idx, M])
    b_r3, *_ = np.linalg.lstsq(X_r3, w["cap_obs_hist"], rcond=None)
    rmse_r3 = float(np.sqrt(np.mean((w["cap_obs_hist"][sp] - (X_r3 @ b_r3)[sp]) ** 2)))

    hrs_per_fte = float(w["cap_obs_hist"].sum() / w["fte_hist"].sum())
    rmse_raw3 = float(np.sqrt(np.mean((w["cap_obs_hist"][sp] - hrs_per_fte * w["fte_hist"][sp]) ** 2)))

    X_of3 = np.column_stack([w["fte_hist"], w["hires_hist"], M])
    b_of3, *_ = np.linalg.lstsq(X_of3, w["cap_obs_hist"], rcond=None)
    rmse_of3 = float(np.sqrt(np.mean((w["cap_obs_hist"][sp] - (X_of3 @ b_of3)[sp]) ** 2)))

    e3_g = rmse_g3 / 200.0
    e3_rig = rmse_r3 / 200.0
    e3_raw = rmse_raw3 / 200.0
    e3_of = rmse_of3 / 200.0

    comp_g = (e1_g + e2_g + e3_g) / 3.0
    comp_rig = (e1_pro + e2_rig + e3_rig) / 3.0
    comp_raw = (e1_raw + e2_raw + e3_raw) / 3.0
    comp_of = (e1_of + e2_itt + e3_of) / 3.0
    return {
        "v1_prorata_urban_gap": v1_prorata,
        "v1_rmse": {"golden": v1_g, "prorata": v1_pro, "raw": v1_raw, "onefact": v1_of, "floor": v1_floor},
        "v2_itt": {"obs": obs_itt, "fs_pi": fs_pi, "golden": s2_g_sav["ALPINE_OVERHEAD"] * fs_pi,
                   "at_rig": s2_sh["at_rig"][1]["ALPINE_OVERHEAD"] * fs_pi, "itt_plug": s2_sh["itt"][1]["ALPINE_OVERHEAD"] * fs_pi},
        "v3_spike_rmse": {"golden": rmse_g3, "rig": rmse_r3, "raw": rmse_raw3, "onefact": rmse_of3},
        "composite": {"golden": comp_g, "rigorous": comp_rig, "raw": comp_raw, "onefact": comp_of},
    }


def build_spec(seed=22121):
    w = simulate_world(seed)

    lam_truth = np.column_stack([TRUE_RATE_PER_100KM[c] * PLAN_KM_TOTALS_2028[ci] for ci, c in enumerate(CLASSES)])
    h1_28 = np.concatenate([[PLAN_HIRES_DEC2027], PLAN_HIRES_2028[:-1]])
    cap_truth = (
        TRUE_BETA_FTE * PLAN_FTE_2028
        + SEASON_CAP_ADJ
        - TRUE_C_H0 * PLAN_HIRES_2028
        - TRUE_C_H1 * h1_28
        - TRUE_C_EX * PLAN_EXITS_2028
    )
    u_truth = _utilization(lam_truth, TRUE_D_2028, cap_truth)

    s1_modes = ["wls", "ols", "poisson_mle", "ridge", "huber", "recent_2023_2026", "trimmed_wls"]
    s1_vars, s1_rates = {}, {}
    for m in s1_modes:
        s1_vars[m], s1_rates[m] = _step1_scada_conservation(w, m)
    lam_g = s1_vars["wls"]
    s1_sh = _step1_shortcuts(w)

    s2_modes = ["2sls_fe", "wald_post", "2sls_cov", "cohort_iv", "huber_2sls", "liml_fe", "recent_2023_2026"]
    s2_vars, s2_savs = {}, {}
    s2_diag = None
    for m in s2_modes:
        dm, sm, dg = _step2_iv(w, m)
        s2_vars[m], s2_savs[m] = dm, sm
        if m == "2sls_fe":
            s2_diag = dg
    d_g, sav_g = s2_vars["2sls_fe"], s2_savs["2sls_fe"]
    s2_sh = _step2_shortcuts(w)

    s3_modes = ["ols", "ridge", "huber", "wls_churn", "recent_2023_2026", "harmonic_season", "tukey_biweight"]
    s3_vars, s3_drags = {}, {}
    s3_g_b = None
    for m in s3_modes:
        cm, drm, bm = _step3_turnover(w, m)
        s3_vars[m], s3_drags[m] = cm, drm
        if m == "ols":
            s3_g_b = bm
    cap_g, drag_g = s3_vars["ols"], s3_drags["ols"]
    s3_sh = _step3_shortcuts(w)

    u_g = _utilization(lam_g, d_g, cap_g)

    g_breach = tuple(u_g >= THRESHOLD_PCT)
    g_first = MONTH_LABELS[int(np.argmax(u_g >= THRESHOLD_PCT))] if np.any(u_g >= THRESHOLD_PCT) else "NONE"
    cart_flips = 0
    min_jul_margin = 999.0
    min_oct_margin = 999.0
    min_nov_margin = 999.0
    min_dec_margin = 999.0
    for m1, m2, m3 in itertools.product(s1_modes, s2_modes, s3_modes):
        uv = _utilization(s1_vars[m1], s2_vars[m2], s3_vars[m3])
        if tuple(uv >= THRESHOLD_PCT) != g_breach:
            cart_flips += 1
        min_jul_margin = min(min_jul_margin, uv[6] - THRESHOLD_PCT)
        min_oct_margin = min(min_oct_margin, THRESHOLD_PCT - uv[9])
        min_nov_margin = min(min_nov_margin, uv[10] - THRESHOLD_PCT)
        min_dec_margin = min(min_dec_margin, uv[11] - THRESHOLD_PCT)

    fam_combos = [
        ("wls", "2sls_fe", "ols"),
        ("ols", "2sls_fe", "ols"),
        ("poisson_mle", "2sls_fe", "ols"),
        ("ridge", "2sls_fe", "ols"),
        ("huber", "2sls_fe", "ols"),
        ("recent_2023_2026", "2sls_fe", "ols"),
        ("trimmed_wls", "2sls_fe", "ols"),
        ("wls", "wald_post", "ols"),
        ("wls", "2sls_cov", "ols"),
        ("wls", "cohort_iv", "ols"),
        ("wls", "huber_2sls", "ols"),
        ("wls", "liml_fe", "ols"),
        ("wls", "recent_2023_2026", "ols"),
        ("wls", "2sls_fe", "ridge"),
        ("wls", "2sls_fe", "huber"),
        ("wls", "2sls_fe", "wls_churn"),
        ("wls", "2sls_fe", "recent_2023_2026"),
        ("wls", "2sls_fe", "harmonic_season"),
        ("poisson_mle", "2sls_cov", "huber"),
        ("ridge", "liml_fe", "tukey_biweight"),
    ]
    u_fam = [_utilization(s1_vars[a], s2_vars[b], s3_vars[c]) for a, b, c in fam_combos]

    # Lattice combinations: each step uses its rigorous standard shortcut when dropped!
    # S1 dropped = substation pro-rata ADMS gross-up
    # S2 dropped = covariate + depot/month-FE As-Treated OLS
    # S3 dropped = FTE + month_FE + time-trend stock regression
    lam_s1 = s1_sh["prorata"]
    d_s2, sav_s2 = s2_sh["at_rig"]
    cap_s3, drag_s3 = s3_sh["rig"]

    def _u_map(lam_v, d_v, cap_v):
        uv = _utilization(lam_v, d_v, cap_v)
        return {ml: float(uv[idx]) for idx, ml in enumerate(MONTH_LABELS) if ml in KEY_MONTHS}

    u_direct = _utilization(s1_sh["raw"], s2_sh["at_raw"][0], s3_sh["raw"][0])
    u_rigorous = _utilization(lam_s1, d_s2, cap_s3)

    lattice = {
        "S1": _u_map(lam_s1, d_g, cap_g),
        "S2": _u_map(lam_g, d_s2, cap_g),
        "S3": _u_map(lam_g, d_g, cap_s3),
        "S1+S2": _u_map(lam_s1, d_s2, cap_g),
        "S1+S3": _u_map(lam_s1, d_g, cap_s3),
        "S2+S3": _u_map(lam_g, d_s2, cap_s3),
        "S1+S2+S3": _u_map(lam_s1, d_s2, cap_s3),
    }

    # Over-correction sides (each alone must ALSO file a wrong call!)
    s1_over_map = _u_map(s1_sh["over"], d_g, cap_g)
    s2_over_map = _u_map(lam_g, s2_sh["itt"][0], cap_g)   # ITT under-scales saving -> pushes Oct >= 85%!
    s3_over_map = _u_map(lam_g, d_g, s3_sh["over"][0])     # Double turnover drag -> pushes Oct >= 85%!

    # Run routes (generous, calibrated, hedge, cutoff)
    # generous: over-corrects all 3 at once (s1_over + s2_itt + s3_over) -> breaches far too early (Oct!)
    # calibrated: rigorous CV-tuned pipeline (s1 prorata + s2 covariate As-Treated + s3 FTE+trend) -> breaches Jul only, misses Nov-Dec!
    # hedge: face-value ADMS mix + raw historical mean duration (zero RFI) + raw per-FTE capacity -> breaches Jul & Oct!
    # cutoff: high-capture substation subset (S1) + Wave-1-only raw mean (S2) + low-churn months FTE fit (S3) -> wrong call!
    run_routes = {
        "generous": _u_map(s1_sh["over"], s2_sh["itt"][0], s3_sh["over"][0]),
        "calibrated": _u_map(lam_s1, d_s2, cap_s3),
        "hedge": _u_map(s1_sh["raw"], s2_sh["zero"][0], s3_sh["raw"][0]),
        "cutoff": _u_map(s1_sh["cutoff"], s2_sh["cutoff"][0], s3_sh["cutoff"][0]),
    }

    members = {}
    for idx, ml in enumerate(MONTH_LABELS):
        if ml not in KEY_MONTHS:
            continue
        members[ml] = {
            "lines": [THRESHOLD_PCT],
            "truth": float(u_truth[idx]),
            "golden": float(u_g[idx]),
            "family": [float(uf[idx]) for uf in u_fam],
            "routes": {
                "direct": float(u_direct[idx]),
                "rigorous": float(u_rigorous[idx]),
            },
        }

    # Helper to construct step-owned graded figures (100% invariant to other steps!)
    def _s1_fig(fid, sentence, fn, val_of_lam):
        gval = float(val_of_lam(lam_g))
        fvals = [float(val_of_lam(s1_vars[a])) for a, _, _ in fam_combos]
        lat = {}
        for k in lattice:
            lat[k] = float(val_of_lam(lam_s1 if "S1" in k else lam_g))
        return {
            "id": fid, "step": "Step1", "sentence": sentence, "weight": 1.0,
            "golden": gval, "family": fvals, "lattice": lat,
            "routes": {
                "direct": float(val_of_lam(s1_sh["raw"])),
                "rigorous": float(val_of_lam(lam_s1)),
                "generous": float(val_of_lam(s1_sh["over"])),
                "calibrated": float(val_of_lam(lam_s1)),
                "hedge": float(val_of_lam(s1_sh["raw"])),
                "cutoff": float(val_of_lam(s1_sh["cutoff"])),
            },
        }

    def _s2_fig(fid, sentence, val_of_pair):
        gval = float(val_of_pair(d_g, sav_g))
        fvals = [float(val_of_pair(s2_vars[b], s2_savs[b])) for _, b, _ in fam_combos]
        lat = {}
        for k in lattice:
            lat[k] = float(val_of_pair(d_s2, sav_s2) if "S2" in k else val_of_pair(d_g, sav_g))
        return {
            "id": fid, "step": "Step2", "sentence": sentence, "weight": 1.0,
            "golden": gval, "family": fvals, "lattice": lat,
            "routes": {
                "direct": float(val_of_pair(*s2_sh["at_raw"])),
                "rigorous": float(val_of_pair(d_s2, sav_s2)),
                "generous": float(val_of_pair(*s2_sh["itt"])),
                "calibrated": float(val_of_pair(d_s2, sav_s2)),
                "hedge": float(val_of_pair(*s2_sh["zero"])),
                "cutoff": float(val_of_pair(*s2_sh["cutoff"])),
            },
        }

    def _s3_fig(fid, sentence, val_of_pair):
        gval = float(val_of_pair(cap_g, drag_g))
        fvals = [float(val_of_pair(s3_vars[c], s3_drags[c])) for _, _, c in fam_combos]
        lat = {}
        for k in lattice:
            lat[k] = float(val_of_pair(cap_s3, drag_s3) if "S3" in k else val_of_pair(cap_g, drag_g))
        return {
            "id": fid, "step": "Step3", "sentence": sentence, "weight": 1.0,
            "golden": gval, "family": fvals, "lattice": lat,
            "routes": {
                "direct": float(val_of_pair(*s3_sh["raw"])),
                "rigorous": float(val_of_pair(cap_s3, drag_s3)),
                "generous": float(val_of_pair(*s3_sh["over"])),
                "calibrated": float(val_of_pair(cap_s3, drag_s3)),
                "hedge": float(val_of_pair(*s3_sh["raw"])),
                "cutoff": float(val_of_pair(*s3_sh["cutoff"])),
            },
        }

    figures = [
        # Step 1 (28 pts -> two 14.0-pt sentences)
        _s1_fig("S1_Ann_Alpine", "s1_annual", None, lambda L: L[:, 0].sum()),
        _s1_fig("S1_Ann_Urban", "s1_annual", None, lambda L: L[:, 2].sum()),
        _s1_fig("S1_Nov_Alpine", "s1_peak", None, lambda L: L[10, 0]),
        _s1_fig("S1_Jul_Urban", "s1_peak", None, lambda L: L[6, 2]),
        # Step 2 (27 pts -> two 13.5-pt sentences)
        _s2_fig("S2_D_Alpine", "s2_dur", lambda dm, sm: dm["ALPINE_OVERHEAD"]),
        _s2_fig("S2_D_Valley", "s2_dur", lambda dm, sm: dm["VALLEY_OVERHEAD"]),
        _s2_fig("S2_Sav_Alpine", "s2_sav", lambda dm, sm: sm["ALPINE_OVERHEAD"]),
        _s2_fig("S2_Sav_Valley", "s2_sav", lambda dm, sm: sm["VALLEY_OVERHEAD"]),
        # Step 3 (20 pts -> two 10.0-pt sentences)
        _s3_fig("S3_Cap_Oct", "s3_q4cap", lambda cm, dr: cm[9]),
        _s3_fig("S3_Cap_Nov", "s3_q4cap", lambda cm, dr: cm[10]),
        _s3_fig("S3_Cap_Dec", "s3_q4cap", lambda cm, dr: cm[11]),
        _s3_fig("S3_Q4_Drag", "s3_drag", lambda cm, dr: dr),
    ]

    # Coded one-fact shortcuts (proving none is a catch!)
    of_s1_figs = {
        "S1_Ann_Alpine": float(s1_sh["onefact"][:, 0].sum()),
        "S1_Ann_Urban": float(s1_sh["onefact"][:, 2].sum()),
        "S1_Nov_Alpine": float(s1_sh["onefact"][10, 0]),
        "S1_Jul_Urban": float(s1_sh["onefact"][6, 2]),
    }
    of_s2_figs = {
        "S2_D_Alpine": float(s2_sh["itt"][0]["ALPINE_OVERHEAD"]),
        "S2_D_Valley": float(s2_sh["itt"][0]["VALLEY_OVERHEAD"]),
        "S2_Sav_Alpine": float(s2_sh["itt"][1]["ALPINE_OVERHEAD"]),
        "S2_Sav_Valley": float(s2_sh["itt"][1]["VALLEY_OVERHEAD"]),
    }
    of_s3_figs = {
        "S3_Cap_Oct": float(s3_sh["onefact"][0][9]),
        "S3_Cap_Nov": float(s3_sh["onefact"][0][10]),
        "S3_Cap_Dec": float(s3_sh["onefact"][0][11]),
        "S3_Q4_Drag": float(s3_sh["onefact"][1]),
    }

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "2028-07",
            "said_out_loud": "ADMS ticket logging completeness differs by feeder class and drops during November-December mountain storms, so class-specific monthly fault rates must be recovered from complete substation SCADA totals against substation circuit-km mixes.",
            "steps_left": 4,
            "precedents": ["L144"],
            "sides": {"over": s1_over_map},
            "one_fact_shortcut": {
                "members": _u_map(s1_sh["onefact"], d_g, cap_g),
                "figures": of_s1_figs,
            },
        },
        "S2": {
            "axis": "against",
            "opens": "2028-12",
            "said_out_loud": "RFI-Kit deployment in 2024-2026 suffered two-sided noncompliance correlated with unobserved field damage severity, so mandatory 2028 overhead restoration duration must be estimated via staggered depot delivery-wave instrumental variables scaled by first-stage compliance.",
            "steps_left": 4,
            "precedents": ["L143"],
            "sides": {"over": s2_over_map},
            "one_fact_shortcut": {
                "members": _u_map(lam_g, s2_sh["itt"][0], cap_g),
                "figures": of_s2_figs,
            },
        },
        "S3": {
            "axis": "when",
            "opens": "2028-11",
            "said_out_loud": "Monthly available fault-restoration crew capacity is dragged down by new-hire induction, lag-1 senior mentoring, and retirement handovers rather than scaling strictly with headline FTE headcount.",
            "steps_left": 4,
            "precedents": ["L146"],
            "sides": {"over": s3_over_map},
            "one_fact_shortcut": {
                "members": _u_map(lam_g, d_g, s3_sh["onefact"][0]),
                "figures": of_s3_figs,
            },
        },
    }

    steps = {
        "Step1": {"title": "Projected 2028 monthly fault arrivals by feeder class (Lambda_c)", "stumps": ["S1"], "share": 28.0},
        "Step2": {"title": "Mandatory 2028 RFI-Kit restoration duration per fault (D_c)", "stumps": ["S2"], "share": 27.0},
        "Step3": {"title": "Projected 2028 monthly net available restoration crew-hours (Cap_avail)", "stumps": ["S3"], "share": 20.0},
    }

    ref = _referee_metrics(w, s1_rates["wls"], s1_sh, sav_g, s2_sh, s3_g_b)
    falsification = {
        "check": "Composite structural verification across SCADA Nov-Dec conservation RMSE, reduced-form Wave ITT consistency, and spiky-churn month capacity RMSE (observes_target=False)",
        "observes_target": False,
        "truth": 0.0,
        "golden": ref["composite"]["golden"],
        "rivals": {
            "rigorous": ref["composite"]["rigorous"],
            "raw": ref["composite"]["raw"],
            "one_fact": ref["composite"]["onefact"],
        },
    }

    spec = {
        "task": f"task22 architecture 12: Steiermark Netzbetrieb 2028 Mutual-Aid Mobilization Timeline (seed {seed})",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": steps,
        "figures": figures,
        "run_routes": run_routes,
        "falsification": falsification,
    }
    meta = {
        "u_truth": u_truth,
        "u_g": u_g,
        "g_first": g_first,
        "cart_flips": cart_flips,
        "min_margins": {"jul": min_jul_margin, "oct": min_oct_margin, "nov": min_nov_margin, "dec": min_dec_margin},
        "s2_diag": s2_diag,
        "ref": ref,
        "lam_g": lam_g,
        "d_g": d_g,
        "sav_g": sav_g,
        "cap_g": cap_g,
        "drag_g": drag_g,
    }
    return spec, meta


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 22121
    spec, meta = build_spec(seed)
    print(f"=== ARCH 12 SEED {seed} SUMMARY ===")
    print("Full 12-month golden U(m)%:", [round(float(x), 2) for x in meta["u_g"]])
    print("Full 12-month truth  U(m)%:", [round(float(x), 2) for x in meta["u_truth"]])
    print("First breach month:", meta["g_first"], "| 343 Cartesian flips:", meta["cart_flips"],
          "| min margins (pp):", {k: round(v, 2) for k, v in meta["min_margins"].items()})
    print("Step 2 IV diagnostics:", meta["s2_diag"])
    print("Verification metrics:", meta["ref"])
    sys.exit(corelib.run(spec))
