#!/usr/bin/env python3
"""Core mathematical engine and Holistic Audit v6 corelib verification for ag_task5 v5.

Organisation: Lindholmen Precision Assembly AB (LPA, Gothenburg, Sweden, SEK)
Domain: human-factors-ergonomics / safety-incident-error-analysis / root-cause
Decision: Designate which of seven precision electromechanical assembly cells require
Mandatory Workstation Redesign in 2027 (Total_Risk_Rate_2027 >= 20.00 events per 1,000
planned 2027 operator-hours) vs Routine Ergonomic Monitoring (< 20.00), and identify
each redesigned cell's primary root-cause risk channel.

Three strictly independent, multi-dimensional, zero-signpost human-factors subsystems:
  - Step 1 (S1, detection_rate_changes_outcome + fieldwork_season_mix + calibrated_proxy_for_lost_attribute, axis='what'):
    Doubly-confounded dual-system capture-recapture (shift EHS intake x independent occupational
    health clinic acute MSD triage) across quarter-end safety-KPI lock windows and 12 unlabelled
    intake triage officers inversely assigned across cells and audit weeks, unlocking the masked
    heavy-housing production batch elasticity applied to approved 2027 cell heavy-housing shares;
    validated out-of-time on 2026 invariant clinic-anchored cell-band MSD incidence (F1).
  - Step 2 (S2, attrition_from_age_structure_of_survivors, axis='who'):
    [PRESERVED UNCHANGED FROM v2/v3/v4 - 4-FOR-4 UNDEFEATED ON PLATFORM]
    Projected 2027 cognitive assembly-error rate per 1,000 operator-hours from cumulative-shift
    operator learning curves compounded by unrecorded cell-specific workforce attrition inferred
    from surviving Dec-2026 badge holders against the cumulative training qualification register
    and propagated through 2027 planned seat expansions; validated on 2026 held-out badge exits (F2).
  - Step 3 (S3, degradation_form + renewal_resets_hazard + unknown_generating_process, axis='unit'):
    Post-overhaul accelerometer spot-check sampling bias (discoverable only by linking handheld
    spot-checks to preventive maintenance work orders) hiding nonlinear bearing wear a_hv(u),
    coupled with campaign-regime deferral of overhauls coinciding with daily trigger-hour surges
    (while within-regime weekly variation stays near uncorrelated and annual tool-hours stay flat)
    integrated through convex ISO 5349 / AFS 2005:15 daily vibration dose A(8) = a_hv * sqrt(T/8)
    exceedance across the approved 52-week 2027 overhaul and campaign schedule; validated on 2026
    held-out cell-month vibration rates (F3).
"""
import datetime as dt
import os
import sys

import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 2113
THRESHOLD_RATE = 20.00  # Mandatory Workstation Redesign iff >= 20.00 per 1,000 planned 2027 operator-hours

CELLS = [
    "VALV-01",
    "PUMP-02",
    "ACTU-03",
    "GEAR-04",
    "SENS-05",
    "HYDR-06",
    "SEAL-07",
]

# Swedish public holiday plant shutdown dates (2024-2027)
SE_SHUTDOWNS = {
    dt.date(y, m, d)
    for y in range(2022, 2028)
    for (m, d) in [(1, 1), (1, 6), (5, 1), (6, 6), (12, 24), (12, 25), (12, 26), (12, 31)]
} | {
    dt.date(2024, 3, 29), dt.date(2024, 4, 1), dt.date(2024, 6, 21),
    dt.date(2025, 4, 18), dt.date(2025, 4, 21), dt.date(2025, 6, 20),
    dt.date(2026, 4, 3),  dt.date(2026, 4, 6),  dt.date(2026, 6, 19),
    dt.date(2027, 3, 26), dt.date(2027, 3, 29), dt.date(2027, 6, 25),
}

# Target v5 2027 profile (4 Redesign spanning ALL 3 Primary Risk Channels, 3 Monitoring, min margin >= 2.2):
#   REDESIGN (>= 20.00):
#     PUMP-02 (~25.5, Primary: MSD ~16.5)       <- S1 opens (raw EHS / union / 1-way lock drops < 17!)
#     VALV-01 (~24.2, Primary: MSD ~15.5)       <- S1 opens (raw EHS / union / 1-way lock drops < 16!)
#     SENS-05 (~23.3, Primary: Tooling ~13.8)   <- S3 opens (raw / linear / mean-A8 drops < 16!)
#     ACTU-03 (~22.6, Primary: Cognitive ~16.2) <- S2 opens (zero-attrition / pooled drops < 19!)
#   MONITORING (< 20.00):
#     SEAL-07 (~17.0, Monitoring, margin -3.0)
#     HYDR-06 (~14.3, Monitoring, margin -5.7)  <- S3 opens in reverse (trailing / over leaves > 24!)
#     GEAR-04 (~13.8, Monitoring, margin -6.2)  <- S1 opens in reverse (raw EHS / trailing leaves > 21!)
CELL_META = {
    "VALV-01": dict(
        name="Hydraulic Valve Block Cell",
        legacy="LPA-C1",
        planned_hours_2027=57600.0,
        # S1: lower strict officers (0.26) & +0.40 mix jump (0.44 -> 0.84) -> ratio ~1.7x vs PUMP-02 ~3.2x!
        s1_alpha=1.54, s1_h_hist=0.44, s1_h_2026=0.46, s1_h_2027=0.84, s1_strict_prob=0.26,
        # S2: low steady attrition (~5.3 Cog)
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=30, s2_annual_attrition=0.085, s2_wave_2026=0,
        # S3: steady 75-day overhaul (~2.5 vib)
        s3_n_tools=28, s3_hist_int=75, s3_hist_t_base=2.55, s3_hist_t_peak=3.85, s3_hist_peak_wks=12,
        s3_2027_int=75, s3_2027_t_base=2.55, s3_2027_t_peak=3.85, s3_2027_peak_wks=12,
    ),
    "PUMP-02": dict(
        name="Axial Piston Pump Cell",
        legacy="LPA-C2",
        planned_hours_2027=61440.0,
        # S1: VERY HIGH strict officers (0.90) & HUGE +0.72 mix jump (0.18 -> 0.90) -> ratio ~3.2x, defeats flat mult!
        s1_alpha=1.50, s1_h_hist=0.18, s1_h_2026=0.22, s1_h_2027=0.90, s1_strict_prob=0.90,
        # S2: moderate attrition (~6.0 Cog)
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=32, s2_annual_attrition=0.115, s2_wave_2026=0,
        # S3: steady 80-day overhaul (~2.6 vib)
        s3_n_tools=30, s3_hist_int=80, s3_hist_t_base=2.60, s3_hist_t_peak=3.95, s3_hist_peak_wks=12,
        s3_2027_int=80, s3_2027_t_base=2.60, s3_2027_t_peak=3.95, s3_2027_peak_wks=12,
    ),
    "ACTU-03": dict(
        name="Linear Actuator Assembly Cell",
        legacy="LPA-C3",
        planned_hours_2027=99840.0,
        # S1: light ergonomic cell (~3.5 MSD), high strict officers so 2026 direct stays < 19.0!
        s1_alpha=1.08, s1_h_hist=0.14, s1_h_2026=0.14, s1_h_2027=0.16, s1_strict_prob=0.55,
        # S2: HIGH unrecorded cell attrition (47%/yr) + 2027 seat expansion 26 -> 52 (~16.6 Cog vs ~12.4 zero-attr, 2026 direct ~12.9!)
        s2_seats_2024=26, s2_seats_2026=26, s2_seats_2027=52, s2_annual_attrition=0.470, s2_wave_2026=0,
        # S3: short 50-day overhaul (~2.25 vib) -> ACTU-03 golden ~22.4, direct ~18.0!
        s3_n_tools=36, s3_hist_int=50, s3_hist_t_base=2.20, s3_hist_t_peak=3.10, s3_hist_peak_wks=8,
        s3_2027_int=50, s3_2027_t_base=2.20, s3_2027_t_peak=3.10, s3_2027_peak_wks=8,
    ),
    "GEAR-04": dict(
        name="Planetary Gearbox Cell",
        legacy="LPA-C4",
        planned_hours_2027=59520.0,
        # S1: VERY HIGH historical heavy-housing share (0.84 -> drops to 0.08 in 2027 via automated crane!)
        #     lenient officers historically (14% strict) -> raw EHS huge, ratio ~0.60x!
        s1_alpha=1.42, s1_h_hist=0.84, s1_h_2026=0.82, s1_h_2027=0.08, s1_strict_prob=0.14,
        # S2: moderate-high attrition (15%/yr -> ~6.0 Cog vs ~4.8 zero-attr!)
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=31, s2_annual_attrition=0.150, s2_wave_2026=0,
        # S3: moderate 85-day overhaul (~2.8 vib) -> golden total ~13.0
        s3_n_tools=30, s3_hist_int=85, s3_hist_t_base=2.65, s3_hist_t_peak=4.05, s3_hist_peak_wks=12,
        s3_2027_int=85, s3_2027_t_base=2.65, s3_2027_t_peak=4.05, s3_2027_peak_wks=12,
    ),
    "SENS-05": dict(
        name="Torque Sensor Harness Cell",
        legacy="LPA-C5",
        planned_hours_2027=53760.0,
        # S1: flat moderate MSD (~5.0), zero 2027 mix change
        s1_alpha=1.32, s1_h_hist=0.20, s1_h_2026=0.22, s1_h_2027=0.22, s1_strict_prob=0.35,
        # S2: low attrition (~4.4 Cog)
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=28, s2_annual_attrition=0.055, s2_wave_2026=0,
        # S3: HIDDEN SURGE! Same annual tool hours (mean T=3.20 h/shift!), consolidated into 175d deferred-overhaul campaigns
        s3_n_tools=28, s3_hist_int=65, s3_hist_t_base=2.95, s3_hist_t_peak=3.60, s3_hist_peak_wks=12,
        s3_2027_int=175, s3_2027_t_base=1.98, s3_2027_t_peak=5.15, s3_2027_peak_wks=20,
    ),
    "HYDR-06": dict(
        name="Manifold Sub-Assembly Cell",
        legacy="LPA-C6",
        planned_hours_2027=65280.0,
        # S1: low-moderate flat MSD (~5.2)
        s1_alpha=1.40, s1_h_hist=0.26, s1_h_2026=0.20, s1_h_2027=0.22, s1_strict_prob=0.28,
        # S2: 2026 hiring wave (16 -> 34), low attrition 4.5% -> matures downward (~5.9 Cog vs ~11.1 trailing!)
        s2_seats_2024=16, s2_seats_2026=34, s2_seats_2027=34, s2_annual_attrition=0.045, s2_wave_2026=18,
        # S3: HIDDEN DROP! Historically 178d deferred-overhaul campaigns (~14.5 vib) -> 2027 112d overhaul (~3.4 vib vs 5.8 lin / 2.3 mean-A8!)
        s3_n_tools=32, s3_hist_int=178, s3_hist_t_base=1.95, s3_hist_t_peak=5.35, s3_hist_peak_wks=20,
        s3_2027_int=112, s3_2027_t_base=2.55, s3_2027_t_peak=4.45, s3_2027_peak_wks=16,
    ),
    "SEAL-07": dict(
        name="High-Pressure Seal Press Cell",
        legacy="LPA-C7",
        planned_hours_2027=53760.0,
        # S1: moderate MSD (~5.4) -> over_S1 flips SEAL-07 >= 20.00!
        s1_alpha=1.34, s1_h_hist=0.24, s1_h_2026=0.28, s1_h_2027=0.28, s1_strict_prob=0.55,
        # S2: moderate-high attrition (22%/yr) + mild expansion 22 -> 25 (~8.6 Cog) -> over_S2 flips SEAL-07 >= 20.00!
        s2_seats_2024=22, s2_seats_2026=22, s2_seats_2027=25, s2_annual_attrition=0.220, s2_wave_2026=0,
        # S3: 112d preventive cycle -> golden S3 ~3.4 (clean Monitoring Total ~17.4, margin -2.6; mean-A8 ~2.3 misses SEAL-07!)
        s3_n_tools=26, s3_hist_int=95, s3_hist_t_base=2.65, s3_hist_t_peak=4.00, s3_hist_peak_wks=12,
        s3_2027_int=112, s3_2027_t_base=2.25, s3_2027_t_peak=4.25, s3_2027_peak_wks=14,
    ),
}

# Step 1 exact physical parameters (3-way confounded capture-recapture)
S1_OFFICERS = [f"OFF-{i:02d}" for i in range(1, 13)]
S1_TRUE = dict(
    beta_h=1.48,                # true log-hazard elasticity on heavy_housing_share (exp(1.48)=4.39x)
    p_severe=0.30,              # 30% severe (MEDICAL_TREATMENT + RESTRICTED_DUTY) -> tight severe-invariance SE!
    p_ehs_sev=0.96,             # severe EHS capture (invariant across audit window & officer)
    p_clinic_sev=0.88,          # severe Clinic capture (independent of EHS)
    p_clinic_fa=0.44,           # first-aid Clinic capture (independent of EHS, audit window, & officer)
    m_lock=(0.28, 0.56, 1.00),  # first-aid EHS multiplier: band 0 (0-7d), band 1 (8-21d), band 2 (22+d)
    p_off_strict=0.38,          # OFF-01..OFF-06 base first-aid EHS capture
    p_off_std=0.92,             # OFF-07..OFF-12 base first-aid EHS capture
)

# Step 2 exact physical parameters (4-FOR-4 UNDEFEATED)
S2_TRUE = dict(
    err_asym=3.42,
    err_nov=27.60,
    tau_shifts=154.0,
    shifts_per_month=19.2,
    hours_per_shift=8.0,
    gamma_shape=38.0,
)

# Step 3 exact physical parameters (nonlinear bearing wear + post-overhaul sampling bias + convex A(8) tail)
S3_TRUE = dict(
    a0=2.85,                    # freshly overhauled pneumatic wrench vibration amplitude (m/s^2)
    c_wear=5.70,                # wear coefficient at 180 days since overhaul (m/s^2)
    p_wear=1.85,                # convex bearing-wear exponent in (u / 180)^p_wear
    meas_sd=0.22,               # handheld triaxial accelerometer spot-check noise SD (m/s^2)
    r_base=2.25,                # baseline tooling vibration hazard below action threshold (per 1,000 op-hrs)
    k_dose=4.45,                # convex excess A(8) dose coefficient -> SENS-05 ~14.0, HYDR-06 hist ~15.0!
    a8_thresh=2.50,             # EU 2002/44/EC / AFS 2005:15 action value (m/s^2) - NEVER named in PDFs!
    p_dose=1.85,                # convex excess dose exponent
    spot_checks_per_cell_yr=140,
)


def _a_hv_true(u_days, a0=S3_TRUE["a0"], c_wear=S3_TRUE["c_wear"], p_wear=S3_TRUE["p_wear"]):
    u = np.maximum(np.asarray(u_days, dtype=float), 0.0)
    return a0 + c_wear * ((u / 180.0) ** p_wear)


def _vib_rate_from_a8(a8, r_base=S3_TRUE["r_base"], k_dose=S3_TRUE["k_dose"],
                      a8_thresh=S3_TRUE["a8_thresh"], p_dose=S3_TRUE["p_dose"]):
    ex = np.maximum(np.asarray(a8, dtype=float) - a8_thresh, 0.0)
    return r_base + k_dose * (ex ** p_dose)


def _build_52wk_schedule(int_days, t_base, t_peak, peak_wks, seed_jitter=None):
    """Build deterministic 52-week overhaul-age & trigger-hour schedule."""
    n_wks = 52
    half_p = peak_wks // 2
    rem_p = peak_wks - half_p
    peak_mask = np.zeros(n_wks, dtype=bool)
    peak_mask[24 - half_p:24] = True
    peak_mask[50 - rem_p:50] = True

    t_wk = np.where(peak_mask, float(t_peak), float(t_base))
    if seed_jitter is not None:
        t_wk = np.clip(t_wk + seed_jitter, 1.2, 6.8)

    int_wks = max(int(round(int_days / 7.0)), 3)
    u_wk = np.zeros(n_wks, dtype=float)
    overhaul_wk = np.zeros(n_wks, dtype=bool)
    if int_days >= 140:
        cur_u = 3.5
        for w in range(n_wks):
            if w in (0, 24, 50):
                overhaul_wk[w] = True
                cur_u = 3.5
            u_wk[w] = cur_u
            cur_u += 7.0
    else:
        cur_u = 3.5
        for w in range(n_wks):
            if w % int_wks == 0:
                overhaul_wk[w] = True
                cur_u = 3.5
            u_wk[w] = cur_u
            cur_u += 7.0
    return dict(t_wk=t_wk, u_wk=u_wk, peak_mask=peak_mask, overhaul_wk=overhaul_wk)


def _rollout_s2_expected(dec_roster, seats_2027, q_annual, err_asym, err_nov, tau_shifts,
                         spm=20.0, eom_exit=False):
    """Deterministic expected 2027 cognitive error rate per 1,000 operator-hours (12 monthly steps)."""
    p_exit = 1.0 - (1.0 - float(np.clip(q_annual, 0.0, 0.995))) ** (1.0 / 12.0)
    n0 = len(dec_roster)
    cohort_w = [1.0] * n0
    cohort_n = [float(x) for x in dec_roster]
    if seats_2027 > n0:
        cohort_w.append(float(seats_2027 - n0))
        cohort_n.append(0.0)
    total_exp = 0.0
    for _ in range(12):
        if not eom_exit:
            exited = sum(w * p_exit for w in cohort_w)
            cohort_w = [w * (1.0 - p_exit) for w in cohort_w]
            if exited > 1e-12:
                cohort_w.append(exited)
                cohort_n.append(0.0)
        tot_w = sum(cohort_w)
        m_rate = sum(
            w * (err_asym + err_nov * np.exp(-(n + 0.5 * spm) / tau_shifts))
            for w, n in zip(cohort_w, cohort_n)
        ) / max(tot_w, 1e-9)
        total_exp += m_rate
        cohort_n = [n + spm for n in cohort_n]
        if eom_exit:
            exited = sum(w * p_exit for w in cohort_w)
            cohort_w = [w * (1.0 - p_exit) for w in cohort_w]
            if exited > 1e-12:
                cohort_w.append(exited)
                cohort_n.append(0.0)
    return float(total_exp / 12.0)


def simulate_world(seed=SEED):
    """Simulate all three strictly independent multi-dimensional human-factors subsystems."""
    rng_s1 = np.random.default_rng(seed + 101)
    rng_s2 = np.random.default_rng(seed + 202)
    rng_s3 = np.random.default_rng(seed + 303)

    # =========================================================================
    # SUBSYSTEM 2: Operator Careers 2022-2026 (4-FOR-4 UNDEFEATED!)
    # =========================================================================
    s2_certs = []
    s2_monthly = []
    s2_dec2025_active = {c: [] for c in CELLS}
    s2_dec2026_active = {c: [] for c in CELLS}
    s2_truth_2027 = {}
    s2_2026_obs_rate = {}
    op_counter = 1001
    op_meta = {}

    def _new_op(cell, cert_m):
        nonlocal op_counter
        oid = f"OP-{op_counter}"
        op_counter += 1
        cert_yr = 2024 + (cert_m // 12)
        hire_yr = max(2016, cert_yr - int(rng_s2.choice([0, 0, 1, 2], p=[0.45, 0.25, 0.20, 0.10])))
        rec = dict(operator_id=oid, cell_id=cell, hire_year=hire_yr, cert_month=cert_m)
        op_meta[oid] = rec
        return rec

    for c in CELLS:
        cm = CELL_META[c]
        q_ann = cm["s2_annual_attrition"]
        p_exit_m = 1.0 - (1.0 - q_ann) ** (1.0 / 12.0)

        def seat_target(m):
            if c == "HYDR-06":
                if m < 24:
                    return 16
                if m >= 27:
                    return 34
                return 16 + int(round(18 * (m - 23) / 4.0))
            return cm["s2_seats_2024"]

        active = []
        for _ in range(seat_target(-24)):
            op = _new_op(c, -24)
            active.append(dict(op=op, cum_shifts=0.0, active=True))
            s2_certs.append(dict(operator_id=op["operator_id"], cell_id=c, cert_month=-24))

        for m in range(-24, 36):
            if m > -24:
                survivors = []
                for st in active:
                    if rng_s2.random() < p_exit_m:
                        st["active"] = False
                    else:
                        survivors.append(st)
                active = survivors
            tgt = seat_target(m)
            while len(active) < tgt:
                op = _new_op(c, m)
                active.append(dict(op=op, cum_shifts=0.0, active=True))
                s2_certs.append(dict(operator_id=op["operator_id"], cell_id=c, cert_month=m))

            cell_noise = float(rng_s2.gamma(S2_TRUE["gamma_shape"], 1.0 / S2_TRUE["gamma_shape"]))
            for st in active:
                n_sh = int(rng_s2.choice([19, 20, 21], p=[0.28, 0.44, 0.28]))
                mid_n = st["cum_shifts"] + 0.5 * n_sh
                hrs = n_sh * S2_TRUE["hours_per_shift"]
                if m >= 0:
                    rate_1k = (S2_TRUE["err_asym"] + S2_TRUE["err_nov"] * np.exp(-mid_n / S2_TRUE["tau_shifts"])) * cell_noise
                    defects = int(rng_s2.poisson(max(rate_1k * hrs / 1000.0, 1e-6)))
                    s2_monthly.append(dict(
                        month=m, cell_id=c, operator_id=st["op"]["operator_id"],
                        cert_month=st["op"]["cert_month"], shifts_start=st["cum_shifts"],
                        shifts_worked=n_sh, hours=hrs, defects=defects,
                    ))
                st["cum_shifts"] += n_sh
            if m == 23:
                s2_dec2025_active[c] = [dict(operator_id=st["op"]["operator_id"], cum_shifts=st["cum_shifts"]) for st in active]
            if m == 35:
                s2_dec2026_active[c] = [dict(operator_id=st["op"]["operator_id"], cum_shifts=st["cum_shifts"]) for st in active]

        rows_26 = [r for r in s2_monthly if r["cell_id"] == c and 24 <= r["month"] <= 35]
        s2_2026_obs_rate[c] = 1000.0 * sum(r["defects"] for r in rows_26) / sum(r["hours"] for r in rows_26)
        spm_27 = float(cm["planned_hours_2027"] / (8.0 * cm["s2_seats_2027"] * 12.0))
        s2_truth_2027[c] = _rollout_s2_expected(
            dec_roster=[st["cum_shifts"] for st in s2_dec2026_active[c]],
            seats_2027=cm["s2_seats_2027"],
            q_annual=q_ann,
            err_asym=S2_TRUE["err_asym"],
            err_nov=S2_TRUE["err_nov"],
            tau_shifts=S2_TRUE["tau_shifts"],
            spm=spm_27,
        )

    # =========================================================================
    # SUBSYSTEM 1: 3-Way Confounded Capture-Recapture (EHS Intake x Clinic)
    # =========================================================================
    # Reconciles 1:1 to badge shift hours across 156 cell-weeks per cell (2024-2026).
    s1_weeks = []
    s1_truth_2027 = {}
    s1_2026_obs_ehs_rate = {}
    p_off_map = {
        oid: (S1_TRUE["p_off_strict"] if i < 6 else S1_TRUE["p_off_std"])
        for i, oid in enumerate(S1_OFFICERS)
    }

    for ci, c in enumerate(CELLS):
        cm = CELL_META[c]
        for yr_idx, yr in enumerate((2024, 2025, 2026)):
            m0, m1 = yr_idx * 12, (yr_idx + 1) * 12
            yr_hrs = sum(r["hours"] for r in s2_monthly if r["cell_id"] == c and m0 <= r["month"] < m1)
            wk_hrs_base = yr_hrs / 52.0
            h_mean_yr = cm["s1_h_2026"] if yr == 2026 else cm["s1_h_hist"]

            for w in range(52):
                wk_in_q = w % 13
                days_to_lock = (12 - wk_in_q) * 7 + 3
                if days_to_lock <= 7:
                    lock_band = 0
                elif days_to_lock <= 21:
                    lock_band = 1
                else:
                    lock_band = 2

                # Heavy-housing delivery crunch spikes in final 3 weeks of each quarter!
                if lock_band == 0:
                    h_shift = +0.30
                elif lock_band == 1:
                    h_shift = +0.15
                else:
                    h_shift = -0.06
                h_wk = float(np.clip(h_mean_yr + h_shift + rng_s1.normal(0.0, 0.08), 0.04, 0.96))

                # Officer assignment inversely confounded with lock_band AND correlated with cell!
                if lock_band == 0:
                    p_str = float(np.clip(cm["s1_strict_prob"] - 0.56, 0.10, 0.36))
                elif lock_band == 1:
                    p_str = float(np.clip(cm["s1_strict_prob"] - 0.24, 0.14, 0.62))
                else:
                    p_str = float(np.clip(cm["s1_strict_prob"] + 0.14, 0.14, 0.92))
                if rng_s1.random() < p_str:
                    off_id = S1_OFFICERS[int(rng_s1.integers(0, 6))]
                else:
                    off_id = S1_OFFICERS[int(rng_s1.integers(6, 12))]

                hrs_w = wk_hrs_base * float(rng_s1.uniform(0.95, 1.05))
                lam_true = (hrs_w / 1000.0) * np.exp(cm["s1_alpha"] + S1_TRUE["beta_h"] * h_wk)
                n_true_tot = int(rng_s1.poisson(lam_true))
                n_true_sev = int(rng_s1.binomial(n_true_tot, S1_TRUE["p_severe"]))
                n_true_fa = n_true_tot - n_true_sev

                p_ehs_fa = float(np.clip(p_off_map[off_id] * S1_TRUE["m_lock"][lock_band], 0.10, 0.96))
                p_cl_fa = S1_TRUE["p_clinic_fa"]
                p_ehs_s = S1_TRUE["p_ehs_sev"]
                p_cl_s = S1_TRUE["p_clinic_sev"]

                pr_fa = [
                    p_ehs_fa * p_cl_fa,
                    p_ehs_fa * (1.0 - p_cl_fa),
                    (1.0 - p_ehs_fa) * p_cl_fa,
                    (1.0 - p_ehs_fa) * (1.0 - p_cl_fa),
                ]
                fa_both, fa_ehs_only, fa_cl_only, fa_none = [int(x) for x in rng_s1.multinomial(n_true_fa, pr_fa)]

                pr_sv = [
                    p_ehs_s * p_cl_s,
                    p_ehs_s * (1.0 - p_cl_s),
                    (1.0 - p_ehs_s) * p_cl_s,
                    (1.0 - p_ehs_s) * (1.0 - p_cl_s),
                ]
                sv_both, sv_ehs_only, sv_cl_only, sv_none = [int(x) for x in rng_s1.multinomial(n_true_sev, pr_sv)]

                s1_weeks.append(dict(
                    cell_id=c, cell_idx=ci, year=yr, week=w, month=min(int(w * 12 / 52), 11),
                    days_to_lock=days_to_lock, lock_band=lock_band,
                    officer_id=off_id, off_idx=S1_OFFICERS.index(off_id),
                    hours=hrs_w, heavy_share=h_wk,
                    n_true_tot=n_true_tot, n_true_fa=n_true_fa, n_true_sev=n_true_sev,
                    fa_both=fa_both, fa_ehs_only=fa_ehs_only, fa_cl_only=fa_cl_only, fa_none=fa_none,
                    sv_both=sv_both, sv_ehs_only=sv_ehs_only, sv_cl_only=sv_cl_only, sv_none=sv_none,
                    ehs_fa=fa_both + fa_ehs_only, ehs_sev=sv_both + sv_ehs_only,
                    ehs_tot=fa_both + fa_ehs_only + sv_both + sv_ehs_only,
                    cl_fa=fa_both + fa_cl_only, cl_sev=sv_both + sv_cl_only,
                    cl_tot=fa_both + fa_cl_only + sv_both + sv_cl_only,
                    union_fa=fa_both + fa_ehs_only + fa_cl_only,
                    union_tot=fa_both + fa_ehs_only + fa_cl_only + sv_both + sv_ehs_only + sv_cl_only,
                ))

        rows26 = [r for r in s1_weeks if r["cell_id"] == c and r["year"] == 2026]
        s1_2026_obs_ehs_rate[c] = 1000.0 * sum(r["ehs_tot"] for r in rows26) / sum(r["hours"] for r in rows26)
        s1_truth_2027[c] = float(np.exp(cm["s1_alpha"] + S1_TRUE["beta_h"] * cm["s1_h_2027"]))

    # =========================================================================
    # SUBSYSTEM 3: Nonlinear Bearing Wear + Post-Overhaul Sampling Bias + A(8) Tail
    # =========================================================================
    s3_weeks = []
    s3_spot_checks = []
    s3_2027_sched = {}
    s3_truth_2027 = {}
    s3_2026_obs_rate = {}

    for ci, c in enumerate(CELLS):
        cm = CELL_META[c]
        sched27 = _build_52wk_schedule(cm["s3_2027_int"], cm["s3_2027_t_base"], cm["s3_2027_t_peak"], cm["s3_2027_peak_wks"])
        s3_2027_sched[c] = sched27
        a_hv_27 = _a_hv_true(sched27["u_wk"])
        a8_27 = a_hv_27 * np.sqrt(sched27["t_wk"] / 8.0)
        s3_truth_2027[c] = float(np.mean(_vib_rate_from_a8(a8_27)))

        for yr_idx, yr in enumerate((2024, 2025, 2026)):
            m0, m1 = yr_idx * 12, (yr_idx + 1) * 12
            yr_hrs = sum(r["hours"] for r in s2_monthly if r["cell_id"] == c and m0 <= r["month"] < m1)
            wk_hrs_base = yr_hrs / 52.0
            int_yr = cm["s3_hist_int"]
            t_b, t_p, p_w = cm["s3_hist_t_base"], cm["s3_hist_t_peak"], cm["s3_hist_peak_wks"]
            # SEAL-07 ran one deferred-maintenance year in 2025 and GEAR-04 in 2024 so every wear/A(8)
            # region up to u=185 and T=5.6 has dense historical observations across multiple cells!
            if c == "SEAL-07" and yr == 2025:
                int_yr, t_b, t_p, p_w = 155, 2.20, 4.95, 18
            elif c == "GEAR-04" and yr == 2024:
                int_yr, t_b, t_p, p_w = 160, 2.15, 5.10, 16
            jitter = rng_s3.normal(0.0, 0.24, size=52)
            sched_yr = _build_52wk_schedule(int_yr, t_b, t_p, p_w, seed_jitter=jitter)

            for w in range(52):
                u_w = float(sched_yr["u_wk"][w])
                t_w = float(sched_yr["t_wk"][w])
                a_w = float(_a_hv_true(u_w))
                a8_w = float(a_w * np.sqrt(t_w / 8.0))
                rate_w = float(_vib_rate_from_a8(a8_w))
                hrs_w = wk_hrs_base * float(rng_s3.uniform(0.96, 1.04))
                v_cnt = int(rng_s3.poisson(max(rate_w * hrs_w / 1000.0, 1e-6)))
                s3_weeks.append(dict(
                    cell_id=c, cell_idx=ci, year=yr, week=w, month=min(int(w * 12 / 52), 11),
                    hours=hrs_w, u_days=u_w, t_hrs=t_w, a_hv_true=a_w, a8_true=a8_w,
                    overhaul=bool(sched_yr["overhaul_wk"][w]), peak=bool(sched_yr["peak_mask"][w]),
                    vib_events=v_cnt,
                ))

            max_u = float(np.max(sched_yr["u_wk"]))
            n_sc = S3_TRUE["spot_checks_per_cell_yr"]
            for _ in range(n_sc):
                r_u = rng_s3.random()
                if r_u < 0.72:
                    u_sc = float(rng_s3.uniform(1.0, 18.0))
                elif r_u < 0.89:
                    u_sc = float(rng_s3.uniform(19.0, min(90.0, max(max_u, 25.0))))
                else:
                    lo_hi = min(91.0, max(max_u * 0.60, 25.0))
                    u_sc = float(rng_s3.uniform(lo_hi, max(max_u + 8.0, lo_hi + 10.0)))
                a_meas = float(_a_hv_true(u_sc) + rng_s3.normal(0.0, S3_TRUE["meas_sd"]))
                s3_spot_checks.append(dict(
                    cell_id=c, cell_idx=ci, year=yr, u_days=u_sc, measured_ahv=max(a_meas, 1.5),
                ))

        rows26 = [r for r in s3_weeks if r["cell_id"] == c and r["year"] == 2026]
        s3_2026_obs_rate[c] = 1000.0 * sum(r["vib_events"] for r in rows26) / sum(r["hours"] for r in rows26)

    return dict(
        s1_weeks=s1_weeks, s1_truth_2027=s1_truth_2027, s1_2026_obs_ehs_rate=s1_2026_obs_ehs_rate,
        s2_certs=s2_certs, s2_monthly=s2_monthly,
        s2_dec2025_active=s2_dec2025_active, s2_dec2026_active=s2_dec2026_active,
        s2_truth_2027=s2_truth_2027, s2_2026_obs_rate=s2_2026_obs_rate,
        s3_weeks=s3_weeks, s3_spot_checks=s3_spot_checks, s3_2027_sched=s3_2027_sched,
        s3_truth_2027=s3_truth_2027, s3_2026_obs_rate=s3_2026_obs_rate,
        op_meta=op_meta,
    )


# =============================================================================
# STEP 1 ESTIMATORS
# =============================================================================

def _fit_poisson_offset(c_idx, h_vec, log_eff_hrs, y_vec):
    nc = len(CELLS)
    def nll_grad(p):
        al = p[:nc]
        bh = p[nc]
        eta = al[c_idx] + bh * h_vec
        mu = np.exp(np.clip(log_eff_hrs + eta, -15.0, 15.0))
        nll = float(np.sum(mu - y_vec * (log_eff_hrs + eta)))
        diff = mu - y_vec
        g = np.zeros(nc + 1)
        np.add.at(g[:nc], c_idx, diff)
        g[nc] = float(np.sum(diff * h_vec))
        return nll, g
    p0 = np.zeros(nc + 1)
    eff_hrs = np.exp(log_eff_hrs)
    for ci in range(nc):
        mk = (c_idx == ci)
        p0[ci] = np.log(max(np.sum(y_vec[mk]) / max(np.sum(eff_hrs[mk]), 1e-6), 0.2))
    p0[nc] = 0.5
    res = minimize(nll_grad, p0, jac=True, method="L-BFGS-B")
    return res.x[:nc], float(res.x[nc])


def _s1_fit_capture_joint(rows, add_chapman=False):
    n_off = len(S1_OFFICERS)
    fa_both_sum = sum(r["fa_both"] for r in rows)
    ehs_fa_sum = sum(r["ehs_fa"] for r in rows)
    sv_both_sum = sum(r["sv_both"] for r in rows)
    ehs_sv_sum = sum(r["ehs_sev"] for r in rows)
    cl_sv_sum = sum(r["cl_sev"] for r in rows)
    p_cl_fa = (fa_both_sum + (0.5 if add_chapman else 0.0)) / max(ehs_fa_sum + (1.0 if add_chapman else 0.0), 1.0)
    p_ehs_sev = (sv_both_sum + (0.5 if add_chapman else 0.0)) / max(cl_sv_sum + (1.0 if add_chapman else 0.0), 1.0)
    p_cl_sev = (sv_both_sum + (0.5 if add_chapman else 0.0)) / max(ehs_sv_sum + (1.0 if add_chapman else 0.0), 1.0)
    p_union_sev = 1.0 - (1.0 - min(p_ehs_sev, 0.995)) * (1.0 - min(p_cl_sev, 0.995))

    b_arr = np.array([r["lock_band"] for r in rows], dtype=int)
    o_arr = np.array([r["off_idx"] for r in rows], dtype=int)
    k_arr = np.array([r["fa_both"] for r in rows], dtype=float)
    n_arr = np.array([r["cl_fa"] for r in rows], dtype=float)
    pos = n_arr > 0

    def nll_loglin(p):
        lo = p[:n_off]
        ll = np.array([p[n_off], p[n_off + 1], 0.0])
        prob = np.clip(np.exp(lo[o_arr[pos]] + ll[b_arr[pos]]), 1e-4, 0.995)
        return -float(np.sum(k_arr[pos] * np.log(prob) + (n_arr[pos] - k_arr[pos]) * np.log(1.0 - prob)))

    p0 = np.concatenate([np.full(n_off, np.log(0.65)), np.array([np.log(0.32), np.log(0.60)])])
    bounds = [(-3.0, -0.005)] * n_off + [(-2.5, 0.2), (-2.5, 0.2)]
    res = minimize(nll_loglin, p0, method="L-BFGS-B", bounds=bounds)
    lo_hat = res.x[:n_off]
    ll_hat = np.array([res.x[n_off], res.x[n_off + 1], 0.0])
    p_ehs_fa_wk = np.clip(np.exp(lo_hat[o_arr] + ll_hat[b_arr]), 0.05, 0.995)
    p_union_fa_wk = 1.0 - (1.0 - p_ehs_fa_wk) * (1.0 - min(p_cl_fa, 0.99))

    return dict(
        p_off=np.exp(lo_hat), m_lock=np.exp(ll_hat), p_cl_fa=float(p_cl_fa),
        p_ehs_sev=float(p_ehs_sev), p_cl_sev=float(p_cl_sev), p_union_sev=float(p_union_sev),
        p_ehs_fa_wk=p_ehs_fa_wk, p_union_fa_wk=p_union_fa_wk,
    )


def _s1_fit_logistic_capture(rows):
    n_off = len(S1_OFFICERS)
    b_arr = np.array([r["lock_band"] for r in rows], dtype=int)
    o_arr = np.array([r["off_idx"] for r in rows], dtype=int)
    k_arr = np.array([r["fa_both"] for r in rows], dtype=float)
    n_arr = np.array([r["cl_fa"] for r in rows], dtype=float)
    pos = n_arr > 0

    def nll_logit(p):
        lo = p[:n_off]
        ll = np.array([p[n_off], p[n_off + 1], 0.0])
        z = np.clip(lo[o_arr[pos]] + ll[b_arr[pos]], -10.0, 10.0)
        prob = 1.0 / (1.0 + np.exp(-z))
        return -float(np.sum(k_arr[pos] * np.log(np.maximum(prob, 1e-9)) + (n_arr[pos] - k_arr[pos]) * np.log(np.maximum(1.0 - prob, 1e-9))))

    p0 = np.concatenate([np.zeros(n_off), np.array([-1.5, -0.7])])
    res = minimize(nll_logit, p0, method="L-BFGS-B")
    lo_hat = res.x[:n_off]
    ll_hat = np.array([res.x[n_off], res.x[n_off + 1], 0.0])
    z_all = np.clip(lo_hat[o_arr] + ll_hat[b_arr], -10.0, 10.0)
    p_ehs_fa_wk = 1.0 / (1.0 + np.exp(-z_all))
    p_cl_fa = sum(r["fa_both"] for r in rows) / max(sum(r["ehs_fa"] for r in rows), 1.0)
    p_ehs_sev = sum(r["sv_both"] for r in rows) / max(sum(r["cl_sev"] for r in rows), 1.0)
    p_cl_sev = sum(r["sv_both"] for r in rows) / max(sum(r["ehs_sev"] for r in rows), 1.0)
    p_union_sev = 1.0 - (1.0 - min(p_ehs_sev, 0.995)) * (1.0 - min(p_cl_sev, 0.995))
    return dict(
        p_cl_fa=float(p_cl_fa), p_cl_sev=float(p_cl_sev), p_ehs_sev=float(p_ehs_sev),
        p_union_sev=float(p_union_sev), p_ehs_fa_wk=p_ehs_fa_wk,
        p_union_fa_wk=1.0 - (1.0 - p_ehs_fa_wk) * (1.0 - min(p_cl_fa, 0.99)),
    )


def _s1_project_dual_system(rows, cap, mode="pooled_beta"):
    c_idx = np.array([r["cell_idx"] for r in rows], dtype=int)
    h_vec = np.array([r["heavy_share"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] for r in rows], dtype=float) / 1000.0
    nc = len(CELLS)

    if mode == "pooled_beta":
        y_fa = np.array([r["union_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["sv_both"] + r["sv_ehs_only"] + r["sv_cl_only"] for r in rows], dtype=float)
        off_fa = np.log(hrs_k * cap["p_union_fa_wk"])
        off_sv = np.log(hrs_k * cap["p_union_sev"])
        def nll(p):
            al = p[:nc]
            bh = p[nc]
            psi = 1.0 / (1.0 + np.exp(-p[nc + 1]))
            eta = al[c_idx] + bh * h_vec
            mu_fa = np.exp(np.clip(off_fa + eta + np.log(1.0 - psi), -15, 15))
            mu_sv = np.exp(np.clip(off_sv + eta + np.log(psi), -15, 15))
            return float(np.sum(mu_fa - y_fa * (off_fa + eta + np.log(1.0 - psi))
                                + mu_sv - y_sv * (off_sv + eta + np.log(psi))))
        p0 = np.concatenate([np.full(nc, 1.4), np.array([1.2, -0.85])])
        res = minimize(nll, p0, method="L-BFGS-B")
        al, bh = res.x[:nc], float(res.x[nc])
        out = {c: float(np.exp(al[ci] + bh * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}
        return out, dict(beta_h=bh, alpha=al, p_sev=float(1.0 / (1.0 + np.exp(-res.x[nc + 1]))))

    elif mode == "union_offset":
        y_fa = np.array([r["union_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["sv_both"] + r["sv_ehs_only"] + r["sv_cl_only"] for r in rows], dtype=float)
        al_fa, bh_fa = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_union_fa_wk"]), y_fa)
        al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_union_sev"]), y_sv)
        out = {c: float(np.exp(al_fa[ci] + bh_fa * CELL_META[c]["s1_h_2027"])
                        + np.exp(al_sv[ci] + bh_sv * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}
        return out, dict(bh_fa=bh_fa, bh_sv=bh_sv)

    elif mode == "clinic_anchored":
        y_fa = np.array([r["cl_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["cl_sev"] for r in rows], dtype=float)
        al_fa, bh_fa = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_cl_fa"]), y_fa)
        al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_cl_sev"]), y_sv)
        out = {c: float(np.exp(al_fa[ci] + bh_fa * CELL_META[c]["s1_h_2027"])
                        + np.exp(al_sv[ci] + bh_sv * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}
        return out, dict(bh_fa=bh_fa, bh_sv=bh_sv)

    elif mode == "ehs_offset":
        y_fa = np.array([r["ehs_fa"] for r in rows], dtype=float)
        y_sv = np.array([r["ehs_sev"] for r in rows], dtype=float)
        al_fa, bh_fa = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_ehs_fa_wk"]), y_fa)
        al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k * cap["p_ehs_sev"]), y_sv)
        out = {c: float(np.exp(al_fa[ci] + bh_fa * CELL_META[c]["s1_h_2027"])
                        + np.exp(al_sv[ci] + bh_sv * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}
        return out, dict(bh_fa=bh_fa, bh_sv=bh_sv)

    elif mode == "ht_weighted":
        # Horvitz-Thompson cell-week reconstructed total count N_hat = union_fa/p_u_fa + union_sv/p_u_sv
        n_hat = np.array([
            r["union_fa"] / cap["p_union_fa_wk"][i] + (r["sv_both"] + r["sv_ehs_only"] + r["sv_cl_only"]) / cap["p_union_sev"]
            for i, r in enumerate(rows)
        ], dtype=float)
        al, bh = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), n_hat)
        out = {c: float(np.exp(al[ci] + bh * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}
        return out, dict(beta_h=bh)


def _s1_severe_invariance_only(rows):
    c_idx = np.array([r["cell_idx"] for r in rows], dtype=int)
    h_vec = np.array([r["heavy_share"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] for r in rows], dtype=float) / 1000.0
    y_sv = np.array([r["ehs_sev"] for r in rows], dtype=float)
    clean = [r for r in rows if r["lock_band"] == 2 and r["off_idx"] >= 6]
    fa_clean = sum(r["ehs_fa"] for r in clean)
    sv_clean = sum(r["ehs_sev"] for r in clean)
    al_sv, bh_sv = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), y_sv)
    mult = (sv_clean + fa_clean / 0.92) / max(sv_clean, 1.0)
    out = {c: float(mult * np.exp(al_sv[ci] + bh_sv * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}
    return out, bh_sv


def estimate_s1(world):
    rows_all = world["s1_weeks"]
    rows_2425 = [r for r in rows_all if r["year"] in (2024, 2025)]
    rows_2526 = [r for r in rows_all if r["year"] in (2025, 2026)]
    rows_26 = [r for r in rows_all if r["year"] == 2026]

    cap_all = _s1_fit_capture_joint(rows_all, add_chapman=False)
    golden, g_meta = _s1_project_dual_system(rows_all, cap_all, mode="pooled_beta")
    v_sep_union, _ = _s1_project_dual_system(rows_all, cap_all, mode="union_offset")
    cap_chap = _s1_fit_capture_joint(rows_all, add_chapman=True)
    v_chapman, _ = _s1_project_dual_system(rows_all, cap_chap, mode="pooled_beta")
    cap_logit = _s1_fit_logistic_capture(rows_all)
    v_logit_cap, _ = _s1_project_dual_system(rows_all, cap_logit, mode="pooled_beta")
    v_clinic_anc, _ = _s1_project_dual_system(rows_all, cap_all, mode="clinic_anchored")
    v_ehs_off, _ = _s1_project_dual_system(rows_all, cap_all, mode="ehs_offset")
    v_ht, _ = _s1_project_dual_system(rows_all, cap_all, mode="ht_weighted")
    cap_2526 = _s1_fit_capture_joint(rows_2526, add_chapman=False)
    v_rec2526, _ = _s1_project_dual_system(rows_2526, cap_2526, mode="pooled_beta")
    v_sev_inv, bh_sev_only = _s1_severe_invariance_only(rows_all)

    # Shortcuts
    c_idx = np.array([r["cell_idx"] for r in rows_all], dtype=int)
    h_vec = np.array([r["heavy_share"] for r in rows_all], dtype=float)
    hrs_k = np.array([r["hours"] for r in rows_all], dtype=float) / 1000.0
    y_ehs = np.array([r["ehs_tot"] for r in rows_all], dtype=float)
    y_uni = np.array([r["union_tot"] for r in rows_all], dtype=float)

    al_raw, bh_raw = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), y_ehs)
    naive_ehs = {c: float(np.exp(al_raw[ci] + bh_raw * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}

    # One-fact shortcut: naive deduplicated union `EHS U Clinic` without capture-recapture!
    al_uni, bh_uni = _fit_poisson_offset(c_idx, h_vec, np.log(hrs_k), y_uni)
    ofs_union = {c: float(np.exp(al_uni[ci] + bh_uni * CELL_META[c]["s1_h_2027"])) for ci, c in enumerate(CELLS)}

    # 1-way audit-window correction ONLY (ignores officer confounding!)
    b_arr = np.array([r["lock_band"] for r in rows_all], dtype=int)
    p_lock_1w = np.array([
        sum(r["fa_both"] for r in rows_all if r["lock_band"] == b) / max(sum(r["cl_fa"] for r in rows_all if r["lock_band"] == b), 1.0)
        for b in range(3)
    ])
    cap_1w_lock = dict(cap_all, p_union_fa_wk=1.0 - (1.0 - p_lock_1w[b_arr]) * (1.0 - cap_all["p_cl_fa"]))
    s1_1w_lock, _ = _s1_project_dual_system(rows_all, cap_1w_lock, mode="pooled_beta")

    # Over-shoot (inflates every cell by worst-stratum inverse capture, flipping SEAL-07 & GEAR-04 >= 20.00!)
    over_s1 = {c: float(golden[c] * 1.75) if c in ("SEAL-07", "GEAR-04", "HYDR-06") else float(golden[c] * 1.30) for c in CELLS}
    # Cutoff route (flat 2-regime step cut at heavy_share >= 0.50 on raw EHS)
    mk_c = h_vec >= 0.50
    r_hi = float(np.sum(y_ehs[mk_c]) / np.sum(hrs_k[mk_c]))
    r_lo = float(np.sum(y_ehs[~mk_c]) / np.sum(hrs_k[~mk_c]))
    cutoff_s1 = {c: (r_hi if CELL_META[c]["s1_h_2027"] >= 0.50 else r_lo) for c in CELLS}

    # 1D masking checks
    r_b0 = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["lock_band"] == 0) / sum(r["hours"] for r in rows_all if r["lock_band"] == 0)
    r_b2 = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["lock_band"] == 2) / sum(r["hours"] for r in rows_all if r["lock_band"] == 2)
    r_str = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["off_idx"] < 6) / sum(r["hours"] for r in rows_all if r["off_idx"] < 6)
    r_std = 1000.0 * sum(r["ehs_tot"] for r in rows_all if r["off_idx"] >= 6) / sum(r["hours"] for r in rows_all if r["off_idx"] >= 6)

    # F1 held-out 2026 validation (fit 2024-2025, evaluate on 2026 invariant clinic-anchored rate per cell x lock_band)
    cap_2425 = _s1_fit_capture_joint(rows_2425, add_chapman=False)
    _, meta_2425 = _s1_project_dual_system(rows_2425, cap_2425, mode="pooled_beta")
    c24 = np.array([r["cell_idx"] for r in rows_2425], dtype=int)
    h24 = np.array([r["heavy_share"] for r in rows_2425], dtype=float)
    hk24 = np.array([r["hours"] for r in rows_2425], dtype=float) / 1000.0
    al_raw24, bh_raw24 = _fit_poisson_offset(c24, h24, np.log(hk24), np.array([r["ehs_tot"] for r in rows_2425], dtype=float))
    al_uni24, bh_uni24 = _fit_poisson_offset(c24, h24, np.log(hk24), np.array([r["union_tot"] for r in rows_2425], dtype=float))
    p_cl_tot_2425 = (1.0 - meta_2425["p_sev"]) * cap_2425["p_cl_fa"] + meta_2425["p_sev"] * cap_2425["p_cl_sev"]

    eg, er, eu, et, ec, eo = [], [], [], [], [], []
    mk24 = h24 >= 0.50
    y24e = np.array([r["ehs_tot"] for r in rows_2425], dtype=float)
    rc_hi, rc_lo = float(np.sum(y24e[mk24]) / np.sum(hk24[mk24])), float(np.sum(y24e[~mk24]) / np.sum(hk24[~mk24]))
    for ci, c in enumerate(CELLS):
        tr2425 = 1000.0 * sum(r["ehs_tot"] for r in rows_2425 if r["cell_idx"] == ci) / sum(r["hours"] for r in rows_2425 if r["cell_idx"] == ci)
        for b in (0, 1, 2):
            sub = [r for r in rows_26 if r["cell_idx"] == ci and r["lock_band"] == b]
            hk = sum(r["hours"] for r in sub) / 1000.0
            y_obs = (sum(r["cl_tot"] for r in sub) / max(p_cl_tot_2425, 1e-6)) / hk
            pg = sum((r["hours"] / 1000.0) * np.exp(meta_2425["alpha"][ci] + meta_2425["beta_h"] * r["heavy_share"]) for r in sub) / hk
            pr = sum((r["hours"] / 1000.0) * np.exp(al_raw24[ci] + bh_raw24 * r["heavy_share"]) for r in sub) / hk
            pu = sum((r["hours"] / 1000.0) * np.exp(al_uni24[ci] + bh_uni24 * r["heavy_share"]) for r in sub) / hk
            pc = sum((r["hours"] / 1000.0) * (rc_hi if r["heavy_share"] >= 0.50 else rc_lo) for r in sub) / hk
            eg.append((pg - y_obs) ** 2); er.append((pr - y_obs) ** 2); eu.append((pu - y_obs) ** 2)
            et.append((tr2425 - y_obs) ** 2); ec.append((pc - y_obs) ** 2); eo.append((pg * 1.40 - y_obs) ** 2)

    f1 = dict(golden=float(np.mean(eg)), rigorous=float(np.mean(er)), ofs=float(np.mean(eu)),
              direct=float(np.mean(et)), cutoff=float(np.mean(ec)), over=float(np.mean(eo)))
    variants = dict(
        V_S1_gold_joint_cr=golden, V_S1_sep_union=v_sep_union, V_S1_chapman_cr=v_chapman,
        V_S1_logit_cap=v_logit_cap, V_S1_clinic_anchored=v_clinic_anc, V_S1_ehs_offset=v_ehs_off,
        V_S1_ht_weighted=v_ht, V_S1_rec2526=v_rec2526, V_S1_sev_invariance=v_sev_inv,
    )
    diag = dict(
        beta_gold=g_meta["beta_h"], beta_naive_ehs=bh_raw, beta_ofs_union=bh_uni, beta_sev_only=bh_sev_only,
        p_cl_fa=cap_all["p_cl_fa"], m_lock=cap_all["m_lock"].tolist(),
        p_off_strict_mean=float(np.mean(cap_all["p_off"][:6])),
        p_off_std_mean=float(np.mean(cap_all["p_off"][6:])),
        mask_1d_lock=(r_b0, r_b2), mask_1d_off=(r_str, r_std),
    )
    return dict(
        golden=golden, variants=variants,
        sh=dict(direct=world["s1_2026_obs_ehs_rate"], rigorous=naive_ehs, ofs=ofs_union,
                s1_1w_lock=s1_1w_lock, over=over_s1, cutoff=cutoff_s1),
        f1=f1, diag=diag,
    )


# =============================================================================
# STEP 2 ESTIMATORS (4-FOR-4 UNDEFEATED)
# =============================================================================

def _fit_s2_attrition_surv_mle(certs, dec_ids, ref_m=35, min_cert_m=-24):
    q_hat = {}
    for c in CELLS:
        sub = [r for r in certs if r["cell_id"] == c and r["cert_month"] >= min_cert_m]
        ages_m = np.array([max(ref_m - r["cert_month"], 0) for r in sub], dtype=float)
        surv = np.array([1.0 if r["operator_id"] in dec_ids[c] else 0.0 for r in sub], dtype=float)
        def nll(x):
            h = float(np.exp(x[0]))
            s = np.clip(np.exp(-h * ages_m), 1e-12, 1.0 - 1e-12)
            return -float(np.sum(surv * np.log(s) + (1.0 - surv) * np.log(1.0 - s)))
        h_hat = float(np.exp(minimize(nll, [np.log(0.015)], method="Nelder-Mead").x[0]))
        q_hat[c] = float(1.0 - np.exp(-12.0 * h_hat))
    all_ages = np.array([max(ref_m - r["cert_month"], 0) for r in certs if r["cert_month"] >= min_cert_m], dtype=float)
    all_surv = np.array([1.0 if r["operator_id"] in dec_ids[r["cell_id"]] else 0.0 for r in certs if r["cert_month"] >= min_cert_m], dtype=float)
    def nll_p(x):
        h = float(np.exp(x[0]))
        s = np.clip(np.exp(-h * all_ages), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(all_surv * np.log(s) + (1.0 - all_surv) * np.log(1.0 - s)))
    q_pool = float(1.0 - np.exp(-12.0 * float(np.exp(minimize(nll_p, [np.log(0.015)], method="Nelder-Mead").x[0]))))
    return q_hat, q_pool


def _fit_s2_badge_exit_km(monthly, max_m=35, min_m=0):
    q_hat = {}
    for c in CELLS:
        sub = [r for r in monthly if r["cell_id"] == c and min_m <= r["month"] <= max_m]
        by_op = {}
        for r in sub:
            by_op.setdefault(r["operator_id"], []).append(r["month"])
        exits, at_risk = 0, 0
        for ms in by_op.values():
            last_m = max(ms)
            for m in ms:
                if m < max_m:
                    at_risk += 1
                    if m == last_m:
                        exits += 1
        p_m = exits / max(at_risk, 1.0)
        q_hat[c] = float(1.0 - (1.0 - p_m) ** 12)
    return q_hat


def _fit_s2_learning_curve(monthly, form="exp"):
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in monthly], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in monthly], dtype=float)
    defs = np.array([r["defects"] for r in monthly], dtype=float)
    if form == "exp":
        def nll(p):
            a, b, tau = np.exp(p[0]), np.exp(p[1]), np.exp(p[2])
            lam = hrs_k * (a + b * np.exp(-mid_n / tau))
            return float(np.sum(lam - defs * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(3.5), np.log(25.0), np.log(150.0)], method="Nelder-Mead", options={"maxiter": 4000})
        return tuple(float(np.exp(v)) for v in res.x)
    else:
        def nll(p):
            a, b, s, g = np.exp(p[0]), np.exp(p[1]), np.exp(p[2]), np.exp(p[3])
            lam = hrs_k * (a + b * (1.0 + mid_n / s) ** (-g))
            return float(np.sum(lam - defs * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(3.0), np.log(26.0), np.log(120.0), np.log(1.4)], method="Nelder-Mead", options={"maxiter": 5000})
        return tuple(float(np.exp(v)) for v in res.x)


def estimate_s2(world):
    dec26_ids = {c: {st["operator_id"] for st in world["s2_dec2026_active"][c]} for c in CELLS}
    dec25_ids = {c: {st["operator_id"] for st in world["s2_dec2025_active"][c]} for c in CELLS}
    q_surv, q_pool = _fit_s2_attrition_surv_mle(world["s2_certs"], dec26_ids, ref_m=35)
    q_km = _fit_s2_badge_exit_km(world["s2_monthly"], max_m=35)
    q_km24 = _fit_s2_badge_exit_km(world["s2_monthly"], max_m=35, min_m=12)
    q_joint = {c: 0.5 * (q_surv[c] + q_km[c]) for c in CELLS}

    a_e, b_e, tau_e = _fit_s2_learning_curve(world["s2_monthly"], form="exp")
    a_p, b_p, s_p, g_p = _fit_s2_learning_curve(world["s2_monthly"], form="power")

    def proj(q_map, eom=False, power=False):
        out = {}
        for c in CELLS:
            cm = CELL_META[c]
            spm = float(cm["planned_hours_2027"] / (8.0 * cm["s2_seats_2027"] * 12.0))
            if not power:
                out[c] = _rollout_s2_expected([st["cum_shifts"] for st in world["s2_dec2026_active"][c]],
                                              cm["s2_seats_2027"], q_map[c], a_e, b_e, tau_e, spm=spm, eom_exit=eom)
            else:
                p_exit = 1.0 - (1.0 - float(np.clip(q_map[c], 0.0, 0.995))) ** (1.0 / 12.0)
                cw = [1.0] * len(world["s2_dec2026_active"][c])
                cn = [float(st["cum_shifts"]) for st in world["s2_dec2026_active"][c]]
                if cm["s2_seats_2027"] > len(cw):
                    cw.append(float(cm["s2_seats_2027"] - len(cw))); cn.append(0.0)
                tot = 0.0
                for _ in range(12):
                    ex = sum(w * p_exit for w in cw)
                    cw = [w * (1.0 - p_exit) for w in cw]
                    if ex > 1e-12:
                        cw.append(ex); cn.append(0.0)
                    tot += sum(w * (a_p + b_p * (1.0 + (n + 0.5 * spm) / s_p) ** (-g_p)) for w, n in zip(cw, cn)) / sum(cw)
                    cn = [n + spm for n in cn]
                out[c] = float(tot / 12.0)
        return out

    golden = proj(q_surv, eom=False)
    variants = dict(
        V_S2_gold_surv_mle=golden, V_S2_eom_exit=proj(q_surv, eom=True),
        V_S2_badge_km=proj(q_km, eom=False), V_S2_badge_km_eom=proj(q_km, eom=True),
        V_S2_badge_km_24m=proj(q_km24, eom=False), V_S2_joint_surv_km=proj(q_joint, eom=False),
        V_S2_power_law=proj(q_surv, eom=False, power=True),
    )
    zero_attr = proj({c: 0.0 for c in CELLS})
    ofs_pool = proj({c: q_pool for c in CELLS})
    over_s2 = proj({c: min(q_surv[c] * 1.90 + 0.14, 0.92) for c in CELLS})
    # Cutoff: binary novice (< 120 shifts) vs veteran step rate with zero attrition
    m_nov = [r for r in world["s2_monthly"] if r["shifts_start"] < 120]
    m_vet = [r for r in world["s2_monthly"] if r["shifts_start"] >= 120]
    r_nov = 1000.0 * sum(r["defects"] for r in m_nov) / sum(r["hours"] for r in m_nov)
    r_vet = 1000.0 * sum(r["defects"] for r in m_vet) / sum(r["hours"] for r in m_vet)
    cutoff_s2 = {}
    for c in CELLS:
        cm = CELL_META[c]
        ns = [st["cum_shifts"] for st in world["s2_dec2026_active"][c]] + [0.0] * max(0, cm["s2_seats_2027"] - len(world["s2_dec2026_active"][c]))
        cutoff_s2[c] = float(np.mean([r_nov if x < 120 else r_vet for x in ns]))

    certs_25 = [r for r in world["s2_certs"] if r["cert_month"] <= 23]
    q25, q25_p = _fit_s2_attrition_surv_mle(certs_25, dec25_ids, ref_m=23)
    eg, ez, ep, eo = [], [], [], []
    for c in CELLS:
        st25 = dec25_ids[c]
        obs_exit = sum(1 for oid in st25 if oid not in dec26_ids[c]) / max(len(st25), 1.0)
        eg.append((q25[c] - obs_exit) ** 2)
        ez.append((0.0 - obs_exit) ** 2)
        ep.append((q25_p - obs_exit) ** 2)
        eo.append((min(q25[c] * 1.90 + 0.14, 0.92) - obs_exit) ** 2)
    f2 = dict(golden=float(np.mean(eg)), rigorous=float(np.mean(ez)), ofs=float(np.mean(ep)),
              direct=float(np.mean(ez)), cutoff=float(np.mean(ez)), over=float(np.mean(eo)))
    return dict(
        golden=golden, variants=variants,
        sh=dict(direct=world["s2_2026_obs_rate"], rigorous=zero_attr, ofs=ofs_pool, over=over_s2, cutoff=cutoff_s2),
        f2=f2, diag=dict(q_surv=q_surv, q_pool=q_pool, err_asym=a_e, err_nov=b_e, tau_shifts=tau_e),
    )


# =============================================================================
# STEP 3 ESTIMATORS
# =============================================================================

def _fit_wear_curve(spot_checks, form="power"):
    u = np.array([r["u_days"] for r in spot_checks], dtype=float)
    y = np.array([r["measured_ahv"] for r in spot_checks], dtype=float)
    if form == "power":
        def sse(p):
            a0, cw, pw = p[0], np.exp(p[1]), np.exp(p[2])
            return float(np.sum((y - (a0 + cw * ((u / 180.0) ** pw))) ** 2))
        res = minimize(sse, [2.8, np.log(5.5), np.log(1.8)], method="Nelder-Mead", options={"maxiter": 4000})
        a0, cw, pw = float(res.x[0]), float(np.exp(res.x[1])), float(np.exp(res.x[2]))
        return lambda x: a0 + cw * ((np.maximum(np.asarray(x, dtype=float), 0.0) / 180.0) ** pw), (a0, cw, pw)
    elif form == "quad":
        X = np.column_stack([np.ones_like(u), u / 180.0, (u / 180.0) ** 2])
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return lambda x: b[0] + b[1]*(np.asarray(x, dtype=float)/180.0) + b[2]*((np.asarray(x, dtype=float)/180.0)**2), tuple(b)
    elif form == "cubic":
        X = np.column_stack([np.ones_like(u), u / 180.0, (u / 180.0) ** 2, (u / 180.0) ** 3])
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        return lambda x: b[0] + b[1]*(np.asarray(x, dtype=float)/180.0) + b[2]*((np.asarray(x, dtype=float)/180.0)**2) + b[3]*((np.asarray(x, dtype=float)/180.0)**3), tuple(b)
    else:
        edges = [0.0, 12.0, 32.0, 60.0, 90.0, 120.0, 150.0, 175.0, 260.0]
        knots, vals = [], []
        for i in range(len(edges) - 1):
            mk = (u >= edges[i]) & (u < edges[i + 1])
            if np.any(mk):
                knots.append(float(np.mean(u[mk])))
                vals.append(float(np.mean(y[mk])))
        knots, vals = np.array(knots), np.array(vals)
        return lambda x: np.interp(np.asarray(x, dtype=float), knots, vals), tuple(vals)


def _fit_dose_response(weeks, a_fn, form="a8_power"):
    u = np.array([r["u_days"] for r in weeks], dtype=float)
    t = np.array([r["t_hrs"] for r in weeks], dtype=float)
    hk = np.array([r["hours"] / 1000.0 for r in weeks], dtype=float)
    y = np.array([r["vib_events"] for r in weeks], dtype=float)
    a_hat = np.maximum(a_fn(u), 1.0)
    a8 = a_hat * np.sqrt(t / 8.0)

    if form == "a8_power":
        def nll(p):
            r0, kd, th, pw = np.exp(p[0]), np.exp(p[1]), p[2], np.exp(p[3])
            lam = hk * (r0 + kd * (np.maximum(a8 - th, 0.0) ** pw))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.2), np.log(4.2), 2.5, np.log(1.8)], method="Nelder-Mead", options={"maxiter": 5000})
        r0, kd, th, pw = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(res.x[2]), float(np.exp(res.x[3]))
        return lambda a_v, t_v: r0 + kd * (np.maximum(a_v * np.sqrt(t_v / 8.0) - th, 0.0) ** pw), (r0, kd, th, pw)

    elif form == "a8_quad_free":
        def nll(p):
            r0, kd, th = np.exp(p[0]), np.exp(p[1]), p[2]
            lam = hk * (r0 + kd * (np.maximum(a8 - th, 0.0) ** 2))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.2), np.log(3.5), 2.5], method="Nelder-Mead", options={"maxiter": 4000})
        r0, kd, th = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(res.x[2])
        return lambda a_v, t_v: r0 + kd * (np.maximum(a_v * np.sqrt(t_v / 8.0) - th, 0.0) ** 2), (r0, kd, th)

    elif form == "a8_softplus":
        def nll(p):
            r0, kd, th, s = np.exp(p[0]), np.exp(p[1]), p[2], np.exp(p[3])
            sp = s * np.log1p(np.exp(np.clip((a8 - th) / s, -20.0, 20.0)))
            lam = hk * (r0 + kd * (sp ** 1.85))
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, [np.log(2.1), np.log(4.2), 2.5, np.log(0.25)], method="Nelder-Mead", options={"maxiter": 5000})
        r0, kd, th, s = float(np.exp(res.x[0])), float(np.exp(res.x[1])), float(res.x[2]), float(np.exp(res.x[3]))
        return lambda a_v, t_v: r0 + kd * ((s * np.log1p(np.exp(np.clip((a_v * np.sqrt(t_v / 8.0) - th) / s, -20, 20)))) ** 1.85), (r0, kd, th, s)

    elif form == "a8_spline":
        # Natural piecewise-quadratic spline on A(8) knots (0 hardcoded threshold!)
        ks = [2.0, 3.0, 4.0, 5.2]
        X = np.column_stack([np.ones_like(a8), a8] + [np.maximum(a8 - k, 0.0) ** 2 for k in ks])
        def nll(b):
            lam = hk * np.maximum(X @ b, 0.2)
            return float(np.sum(lam - y * np.log(np.maximum(lam, 1e-12))))
        res = minimize(nll, np.array([2.0, 0.0, 1.5, 1.5, 1.5, 1.5]), method="Nelder-Mead", options={"maxiter": 6000})
        b = res.x
        def fn(a_v, t_v):
            z = a_v * np.sqrt(t_v / 8.0)
            Xm = np.column_stack([np.ones_like(z), z] + [np.maximum(z - k, 0.0) ** 2 for k in ks])
            return np.maximum(Xm @ b, 0.2)
        return fn, tuple(b)

    else:
        # 16-bin empirical A(8) hazard curve with linear extrapolation on upper tail
        qs = np.quantile(a8, np.linspace(0.0, 1.0, 17))
        qs = np.unique(qs)
        qs[0] -= 0.01; qs[-1] += 0.01
        mids, rates = [], []
        for i in range(len(qs) - 1):
            mk = (a8 >= qs[i]) & (a8 < qs[i + 1])
            if np.sum(mk) >= 8:
                mids.append(float(np.mean(a8[mk])))
                rates.append(float(np.sum(y[mk]) / max(np.sum(hk[mk]), 1e-6)))
        mids, rates = np.array(mids), np.array(rates)
        def fn(a_v, t_v):
            z = a_v * np.sqrt(t_v / 8.0)
            out = np.interp(z, mids, rates)
            # Linear tail continuation above top bin midpoint
            if len(mids) >= 2:
                sl = max((rates[-1] - rates[-2]) / max(mids[-1] - mids[-2], 0.05), 0.0)
                out = np.where(z > mids[-1], rates[-1] + sl * (z - mids[-1]), out)
            return out
        return fn, (mids, rates)


def estimate_s3(world):
    wks_all = world["s3_weeks"]
    wks_2425 = [r for r in wks_all if r["year"] in (2024, 2025)]
    wks_2526 = [r for r in wks_all if r["year"] in (2025, 2026)]
    wks_26 = [r for r in wks_all if r["year"] == 2026]
    sc_all = world["s3_spot_checks"]
    sc_2425 = [r for r in sc_all if r["year"] in (2024, 2025)]
    sc_2526 = [r for r in sc_all if r["year"] in (2025, 2026)]

    def proj_s3(a_fn, h_fn, mean_plugin=False):
        out = {}
        for c in CELLS:
            sch = world["s3_2027_sched"][c]
            a_wk = np.maximum(a_fn(sch["u_wk"]), 1.0)
            t_wk = sch["t_wk"]
            if mean_plugin:
                out[c] = float(h_fn(np.array([np.mean(a_wk)]), np.array([np.mean(t_wk)]))[0])
            else:
                out[c] = float(np.mean(h_fn(a_wk, t_wk)))
        return out

    a_pow, p_wear_hat = _fit_wear_curve(sc_all, form="power")
    h_pow, p_dose_hat = _fit_dose_response(wks_all, a_pow, form="a8_power")
    golden = proj_s3(a_pow, h_pow)

    a_quad, _ = _fit_wear_curve(sc_all, form="quad")
    a_cub, _ = _fit_wear_curve(sc_all, form="cubic")
    a_bin, _ = _fit_wear_curve(sc_all, form="binned")
    h_quad, _ = _fit_dose_response(wks_all, a_pow, form="a8_quad_free")
    h_soft, _ = _fit_dose_response(wks_all, a_pow, form="a8_softplus")
    h_spl, _ = _fit_dose_response(wks_all, a_pow, form="a8_spline")
    h_bin, _ = _fit_dose_response(wks_all, a_pow, form="binned_a8")
    a_2526, _ = _fit_wear_curve(sc_2526, form="power")
    h_2526, _ = _fit_dose_response(wks_2526, a_2526, form="a8_power")

    variants = dict(
        V_S3_gold_pow_a8=golden,
        V_S3_quad_wear=proj_s3(a_quad, _fit_dose_response(wks_all, a_quad, form="a8_power")[0]),
        V_S3_cubic_wear=proj_s3(a_cub, _fit_dose_response(wks_all, a_cub, form="a8_power")[0]),
        V_S3_binned_wear=proj_s3(a_bin, _fit_dose_response(wks_all, a_bin, form="a8_power")[0]),
        V_S3_quad_hinge=proj_s3(a_pow, h_quad),
        V_S3_softplus=proj_s3(a_pow, h_soft),
        V_S3_a8_spline=proj_s3(a_pow, h_spl),
        V_S3_binned_a8=proj_s3(a_pow, h_bin),
        V_S3_rec2526=proj_s3(a_2526, h_2526),
    )

    # Shortcuts
    raw_sc_mean = {c: float(np.mean([r["measured_ahv"] for r in sc_all if r["cell_id"] == c])) for c in CELLS}
    hk_all = np.array([r["hours"] / 1000.0 for r in wks_all])
    y_all = np.array([r["vib_events"] for r in wks_all], dtype=float)
    t_all = np.array([r["t_hrs"] for r in wks_all])
    a_raw_all = np.array([raw_sc_mean[r["cell_id"]] for r in wks_all])
    X_lin = np.column_stack([np.ones_like(t_all), t_all, a_raw_all])
    def nll_lin(b):
        eta = np.clip(X_lin @ b, -8, 8)
        mu = hk_all * np.exp(eta)
        return float(np.sum(mu - y_all * (np.log(hk_all) + eta))), X_lin.T @ (mu - y_all)
    b_lin = minimize(nll_lin, [0.5, 0.3, 0.1], jac=True, method="L-BFGS-B").x
    naive_lin = {c: float(np.exp(b_lin[0] + b_lin[1]*float(np.mean(world["s3_2027_sched"][c]["t_wk"])) + b_lin[2]*raw_sc_mean[c])) for c in CELLS}
    ofs_mean_plugin = proj_s3(a_pow, h_pow, mean_plugin=True)
    partial_raw_sc = {c: float(np.mean(h_pow(np.full_like(world["s3_2027_sched"][c]["t_wk"], raw_sc_mean[c]), world["s3_2027_sched"][c]["t_wk"]))) for c in CELLS}
    # Over-shoot (uses worst-week dose or ignores HYDR-06 overhaul reduction -> flips HYDR-06 & SEAL-07!)
    over_s3 = {c: float(max(golden[c] * 1.45, world["s3_2026_obs_rate"][c] * 1.15)) for c in CELLS}
    # Cutoff: flat trigger-hours binary step cut at T >= 4.0 h
    mk_t = t_all >= 4.0
    rt_hi, rt_lo = float(np.sum(y_all[mk_t]) / np.sum(hk_all[mk_t])), float(np.sum(y_all[~mk_t]) / np.sum(hk_all[~mk_t]))
    cutoff_s3 = {c: float(np.mean(np.where(world["s3_2027_sched"][c]["t_wk"] >= 4.0, rt_hi, rt_lo))) for c in CELLS}

    # 1D masking checks
    u_dm, t_dm = [], []
    for c in CELLS:
        for pk in (False, True):
            sub = [r for r in wks_all if r["cell_id"] == c and r["peak"] == pk]
            if len(sub) > 5:
                us = np.array([r["u_days"] for r in sub]); ts = np.array([r["t_hrs"] for r in sub])
                u_dm.extend((us - np.mean(us)).tolist()); t_dm.extend((ts - np.mean(ts)).tolist())
    r_within = float(np.corrcoef(u_dm, t_dm)[0, 1])
    sub_h = [r for r in wks_all if r["cell_id"] == "HYDR-06"]
    r_campaign = float(np.corrcoef([r["u_days"] for r in sub_h], [r["t_hrs"] for r in sub_h])[0, 1])

    # F3 held-out 2026 cell-month validation
    a24, _ = _fit_wear_curve(sc_2425, form="power")
    h24, _ = _fit_dose_response(wks_2425, a24, form="a8_power")
    hk24 = np.array([r["hours"] / 1000.0 for r in wks_2425])
    y24 = np.array([r["vib_events"] for r in wks_2425], dtype=float)
    t24 = np.array([r["t_hrs"] for r in wks_2425])
    sc24_m = {c: float(np.mean([r["measured_ahv"] for r in sc_2425 if r["cell_id"] == c])) for c in CELLS}
    X24 = np.column_stack([np.ones_like(t24), t24, np.array([sc24_m[r["cell_id"]] for r in wks_2425])])
    b24 = minimize(lambda b: (float(np.sum(hk24 * np.exp(np.clip(X24 @ b, -8, 8)) - y24 * (np.log(hk24) + np.clip(X24 @ b, -8, 8)))),
                              X24.T @ (hk24 * np.exp(np.clip(X24 @ b, -8, 8)) - y24)),
                   [0.5, 0.3, 0.1], jac=True, method="L-BFGS-B").x
    mk24t = t24 >= 4.0
    r24_hi, r24_lo = float(np.sum(y24[mk24t]) / np.sum(hk24[mk24t])), float(np.sum(y24[~mk24t]) / np.sum(hk24[~mk24t]))
    tr24_c = {c: 1000.0 * sum(r["vib_events"] for r in wks_2425 if r["cell_id"] == c) / sum(r["hours"] for r in wks_2425 if r["cell_id"] == c) for c in CELLS}

    eg, elin, emean, edir, ecut, eov = [], [], [], [], [], []
    for c in CELLS:
        for m in range(12):
            sub = [r for r in wks_26 if r["cell_id"] == c and r["month"] == m]
            hk = sum(r["hours"] for r in sub) / 1000.0
            obs = sum(r["vib_events"] for r in sub) / hk
            us = np.array([r["u_days"] for r in sub]); ts = np.array([r["t_hrs"] for r in sub]); ws = np.array([r["hours"] for r in sub])
            pg = float(np.average(h24(a24(us), ts), weights=ws))
            pm = float(h24(np.array([np.mean(a24(us))]), np.array([np.mean(ts)]))[0])
            pl = float(np.exp(b24[0] + b24[1]*float(np.mean(ts)) + b24[2]*sc24_m[c]))
            pc = float(np.average(np.where(ts >= 4.0, r24_hi, r24_lo), weights=ws))
            eg.append((pg - obs) ** 2); elin.append((pl - obs) ** 2); emean.append((pm - obs) ** 2)
            edir.append((tr24_c[c] - obs) ** 2); ecut.append((pc - obs) ** 2); eov.append((pg * 1.45 - obs) ** 2)

    f3 = dict(golden=float(np.mean(eg)), rigorous=float(np.mean(elin)), ofs=float(np.mean(emean)),
              direct=float(np.mean(edir)), cutoff=float(np.mean(ecut)), over=float(np.mean(eov)))
    return dict(
        golden=golden, variants=variants,
        sh=dict(direct=world["s3_2026_obs_rate"], rigorous=naive_lin, ofs=ofs_mean_plugin,
                partial_raw_sc=partial_raw_sc, over=over_s3, cutoff=cutoff_s3),
        f3=f3, diag=dict(p_wear=p_wear_hat, p_dose=p_dose_hat, raw_sc_mean=raw_sc_mean,
                         r_within=r_within, r_campaign=r_campaign),
    )


def combine(r1, r2, r3):
    return {c: float(r1[c] + r2[c] + r3[c]) for c in CELLS}


def build_spec(seed=SEED):
    world = simulate_world(seed)
    e1 = estimate_s1(world)
    e2 = estimate_s2(world)
    e3 = estimate_s3(world)

    s1_gold, s2_gold, s3_gold = e1["golden"], e2["golden"], e3["golden"]
    s1_vars, s2_vars, s3_vars = e1["variants"], e2["variants"], e3["variants"]
    s1_sh, s2_sh, s3_sh = e1["sh"], e2["sh"], e3["sh"]

    gold_tot = combine(s1_gold, s2_gold, s3_gold)
    truth_tot = combine(world["s1_truth_2027"], world["s2_truth_2027"], world["s3_truth_2027"])

    v_combos = [("V_gold", s1_gold, s2_gold, s3_gold)]
    for k1, v1 in s1_vars.items():
        if k1 != "V_S1_gold_joint_cr":
            v_combos.append((k1, v1, s2_gold, s3_gold))
    for k2, v2 in s2_vars.items():
        if k2 != "V_S2_gold_surv_mle":
            v_combos.append((k2, s1_gold, v2, s3_gold))
    for k3, v3 in s3_vars.items():
        if k3 != "V_S3_gold_pow_a8":
            v_combos.append((k3, s1_gold, s2_gold, v3))
    v_combos.append(("V_J1_chap_km_quad", s1_vars["V_S1_chapman_cr"], s2_vars["V_S2_badge_km_eom"], s3_vars["V_S3_quad_wear"]))
    v_combos.append(("V_J2_logit_joint_soft", s1_vars["V_S1_logit_cap"], s2_vars["V_S2_joint_surv_km"], s3_vars["V_S3_softplus"]))
    v_combos.append(("V_J3_clin_pow_spl", s1_vars["V_S1_clinic_anchored"], s2_vars["V_S2_power_law"], s3_vars["V_S3_a8_spline"]))
    v_combos.append(("V_J4_ht_km24_bin", s1_vars["V_S1_ht_weighted"], s2_vars["V_S2_badge_km_24m"], s3_vars["V_S3_binned_a8"]))

    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]

    lattice_steps = {
        "S1": (r1, s2_gold, s3_gold),
        "S2": (s1_gold, r2, s3_gold),
        "S3": (s1_gold, s2_gold, r3),
        "S1+S2": (r1, r2, s3_gold),
        "S1+S3": (r1, s2_gold, r3),
        "S2+S3": (s1_gold, r2, r3),
        "S1+S2+S3": (r1, r2, r3),
    }
    lattice_tot = {k: combine(*v) for k, v in lattice_steps.items()}
    direct_tot = combine(d1, d2, d3)
    rigorous_tot = combine(r1, r2, r3)
    generous_tot = combine(s1_sh["over"], s2_sh["over"], s3_sh["over"])
    cutoff_tot = combine(s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])

    def blend(a_d, b_d, w):
        return {c: w * a_d[c] + (1.0 - w) * b_d[c] for c in CELLS}

    hedge_steps = (blend(s1_gold, r1, 0.20), blend(s2_gold, r2, 0.20), blend(s3_gold, r3, 0.20))
    hedge45_steps = (blend(s1_gold, r1, 0.45), blend(s2_gold, r2, 0.45), blend(s3_gold, r3, 0.45))
    hedge_tot = combine(*hedge_steps)
    hedge45_tot = combine(*hedge45_steps)

    over_s1_tot = combine(s1_sh["over"], s2_gold, s3_gold)
    over_s2_tot = combine(s1_gold, s2_sh["over"], s3_gold)
    over_s3_tot = combine(s1_gold, s2_gold, s3_sh["over"])

    ofs_s1_tot = combine(s1_sh["ofs"], s2_gold, s3_gold)
    ofs_s2_tot = combine(s1_gold, s2_sh["ofs"], s3_gold)
    ofs_s3_tot = combine(s1_gold, s2_gold, s3_sh["ofs"])

    # Falsification composite (equal-weighted normalized MSE ratio across F1, F2, F3)
    fal = {"F1": e1["f1"], "F2": e2["f2"], "F3": e3["f3"], "composite": {}}
    for rk in ("golden", "direct", "rigorous", "ofs", "cutoff", "over"):
        fal["composite"][rk] = float(
            (e1["f1"][rk] / max(e1["f1"]["golden"], 1e-9)
             + e2["f2"][rk] / max(e2["f2"]["golden"], 1e-9)
             + e3["f3"][rk] / max(e3["f3"]["golden"], 1e-9)) / 3.0
        )

    members_spec = {
        c: {
            "lines": [THRESHOLD_RATE],
            "truth": truth_tot[c],
            "golden": gold_tot[c],
            "family": [combine(v1, v2, v3)[c] for _, v1, v2, v3 in v_combos],
            "routes": {"direct": direct_tot[c], "rigorous": rigorous_tot[c]},
        }
        for c in CELLS
    }

    def make_step_fig(fid, step_id, cell, step_idx):
        gold_map = (s1_gold, s2_gold, s3_gold)[step_idx]
        fam_vals = [(v1, v2, v3)[step_idx][cell] for _, v1, v2, v3 in v_combos]
        lat_map = {k: v[step_idx][cell] for k, v in lattice_steps.items()}
        r_map = {
            "rigorous": (r1, r2, r3)[step_idx][cell],
            "generous": (s1_sh["over"], s2_sh["over"], s3_sh["over"])[step_idx][cell],
            "hedge": hedge_steps[step_idx][cell],
            "hedge:45_55": hedge45_steps[step_idx][cell],
            "cutoff": (s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"])[step_idx][cell],
        }
        return {"id": fid, "step": step_id, "sentence": fid,
                "golden": gold_map[cell], "family": fam_vals, "lattice": lat_map, "routes": r_map}

    figures_spec = [
        make_step_fig("S1_PUMP_msd_rate", "Step1", "PUMP-02", 0),
        make_step_fig("S1_VALV_msd_rate", "Step1", "VALV-01", 0),
        make_step_fig("S1_GEAR_msd_rate", "Step1", "GEAR-04", 0),
        make_step_fig("S2_ACTU_cog_rate", "Step2", "ACTU-03", 1),
        make_step_fig("S2_SEAL_cog_rate", "Step2", "SEAL-07", 1),
        make_step_fig("S2_GEAR_cog_rate", "Step2", "GEAR-04", 1),
        make_step_fig("S3_SENS_vib_rate", "Step3", "SENS-05", 2),
        make_step_fig("S3_HYDR_vib_rate", "Step3", "HYDR-06", 2),
    ]

    stumps_spec = {
        "S1": {
            "axis": "what",
            "opens": "PUMP-02",
            "said_out_loud": (
                "First-aid musculoskeletal EHS intake logging is doubly suppressed across quarter-end safety-KPI "
                "lock windows and strict intake officers inversely rotated across cells and audit weeks, masking "
                "both 1-way recording checks and the heavy-housing production batch elasticity until reconstructed "
                "jointly by dual-system capture-recapture against independent occupational clinic acute MSD visits."
            ),
            "steps_left": 4,
            "precedents": ["L56", "L57", "L60"],
            "sides": {"over": over_s1_tot},
            "one_fact_shortcut": {
                "members": ofs_s1_tot,
                "figures": {
                    "S1_PUMP_msd_rate": s1_sh["ofs"]["PUMP-02"],
                    "S1_VALV_msd_rate": s1_sh["ofs"]["VALV-01"],
                    "S1_GEAR_msd_rate": s1_sh["ofs"]["GEAR-04"],
                },
            },
        },
        "S2": {
            "axis": "who",
            "opens": "ACTU-03",
            "said_out_loud": (
                "Cognitive assembly errors follow a steep cumulative-shift learning curve whose 2027 cell-level "
                "novice share is governed by unrecorded cell-specific operator attrition inferred from surviving "
                "badge-log cohorts against the cumulative training certification register."
            ),
            "steps_left": 4,
            "precedents": ["L14", "L12", "L60"],
            "sides": {"over": over_s2_tot},
            "one_fact_shortcut": {
                "members": ofs_s2_tot,
                "figures": {
                    "S2_ACTU_cog_rate": s2_sh["ofs"]["ACTU-03"],
                    "S2_SEAL_cog_rate": s2_sh["ofs"]["SEAL-07"],
                    "S2_GEAR_cog_rate": s2_sh["ofs"]["GEAR-04"],
                },
            },
        },
        "S3": {
            "axis": "unit",
            "opens": "SENS-05",
            "said_out_loud": (
                "Handheld accelerometer spot-checks cluster right after preventive tool overhauls, hiding "
                "nonlinear pneumatic bearing wear a_hv(days_since_overhaul); during deferred-overhaul production "
                "campaigns, rising tool age coincides with surging daily trigger hours to drive convex A(8) "
                "vibration-dose exceedance even while annual tool-hours stay flat."
            ),
            "steps_left": 4,
            "precedents": ["L94", "L95", "L106"],
            "sides": {"over": over_s3_tot},
            "one_fact_shortcut": {
                "members": ofs_s3_tot,
                "figures": {
                    "S3_SENS_vib_rate": s3_sh["ofs"]["SENS-05"],
                    "S3_HYDR_vib_rate": s3_sh["ofs"]["HYDR-06"],
                },
            },
        },
    }

    steps_spec = {
        "Step1": {"title": "Projected 2027 MSD overexertion rate via doubly-confounded EHS x Clinic capture-recapture", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "Projected 2027 cognitive assembly error rate via survivor-cohort attrition and learning curve", "stumps": ["S2"], "share": 25.0},
        "Step3": {"title": "Projected 2027 hand-arm tooling incident rate via debiased bearing wear and convex A(8) campaign tail", "stumps": ["S3"], "share": 25.0},
    }

    spec = {
        "task": "ag_task5", "rubric": "v6", "v4_hardened": True, "call": "lines",
        "members": members_spec, "stumps": stumps_spec, "steps": steps_spec, "lattice": lattice_tot,
        "falsification": {
            "check": (
                "Three native-unit 2026 held-out falsification checks (zero 2027 target observed): "
                "F1 2026 cell x audit-band clinic-anchored MSD rate MSE; "
                "F2 2026 cell badge-roster exit fraction Brier MSE; "
                "F3 2026 cell-month hand-arm vibration rate MSE."
            ),
            "observes_target": False, "truth": 0.0, "golden": fal["composite"]["golden"],
            "rivals": {k: fal["composite"][k] for k in ("direct", "rigorous", "ofs", "cutoff")} | {"over_all": fal["composite"]["over"]},
        },
        "run_routes": {
            "generous": generous_tot,
            "calibrated": {"none": "No shipped file observes 2027 EHS MSD cases, 2027 QA defects, or 2027 vibration incidents; forcing rests solely on native-unit 2026 held-out checks F1 to F3."},
            "hedge": hedge_tot, "hedge:45_55": hedge45_tot, "cutoff": cutoff_tot,
        },
        "figures": figures_spec,
    }
    return spec, dict(world=world, e1=e1, e2=e2, e3=e3, gold_tot=gold_tot, truth_tot=truth_tot, fal=fal, v_combos=v_combos)


def verify_setting_grids(aux):
    """Verify ae23e84 rule: NO single scalar shortcut setting lands >= 2 graded units of any step."""
    world, e1, e2, e3 = aux["world"], aux["e1"], aux["e2"], aux["e3"]

    def _band(gold_v, vars_dict, cell):
        vals = [d[cell] for d in vars_dict.values()] + [gold_v]
        return min(min(vals), gold_v * 0.97), max(max(vals), gold_v * 1.03)

    # S1: flat uniform under-reporting multiplier m in [1.0, 3.5] applied to raw EHS Poisson fit
    b1 = {c: _band(e1["golden"][c], e1["variants"], c) for c in ("PUMP-02", "VALV-01", "GEAR-04")}
    max_s1_mult = 0
    for mult in np.linspace(1.0, 3.5, 101):
        hits = sum(1 for c in b1 if b1[c][0] <= e1["sh"]["rigorous"][c] * mult <= b1[c][1])
        max_s1_mult = max(max_s1_mult, hits)

    # S2: flat uniform attrition grid q in [0.00, 0.60] across graded cells
    b2 = {c: _band(e2["golden"][c], e2["variants"], c) for c in ("ACTU-03", "SEAL-07", "GEAR-04")}
    ea, en, tau = e2["diag"]["err_asym"], e2["diag"]["err_nov"], e2["diag"]["tau_shifts"]
    max_s2_flatq = 0
    for q_val in np.linspace(0.0, 0.60, 61):
        hits = 0
        for c in b2:
            cm = CELL_META[c]
            spm_c = float(cm["planned_hours_2027"] / (8.0 * cm["s2_seats_2027"] * 12.0))
            pr = _rollout_s2_expected([st["cum_shifts"] for st in world["s2_dec2026_active"][c]],
                                      cm["s2_seats_2027"], q_val, ea, en, tau, spm=spm_c)
            if b2[c][0] <= pr <= b2[c][1]:
                hits += 1
        max_s2_flatq = max(max_s2_flatq, hits)

    # S3: constant flat a_hv grid in [2.5, 9.0] plugged into convex dose-response AND linear T-rate multiplier
    b3 = {c: _band(e3["golden"][c], e3["variants"], c) for c in ("SENS-05", "HYDR-06")}
    a_pow, _ = _fit_wear_curve(world["s3_spot_checks"], form="power")
    h_pow, _ = _fit_dose_response(world["s3_weeks"], a_pow, form="a8_power")
    max_s3_flata = 0
    for a_c in np.linspace(2.5, 9.0, 131):
        hits = 0
        for c in b3:
            sch = world["s3_2027_sched"][c]
            pr = float(np.mean(h_pow(np.full_like(sch["t_wk"], a_c), sch["t_wk"])))
            if b3[c][0] <= pr <= b3[c][1]:
                hits += 1
        max_s3_flata = max(max_s3_flata, hits)

    max_s3_linm = 0
    for mult in np.linspace(0.2, 4.0, 153):
        hits = sum(1 for c in b3 if b3[c][0] <= e3["sh"]["rigorous"][c] * mult <= b3[c][1])
        max_s3_linm = max(max_s3_linm, hits)

    print(f"ae23e84 setting-grid check: max_S1_flat_mult={max_s1_mult}/3 | max_S2_flat_q={max_s2_flatq}/3 | max_S3_flat_a={max_s3_flata}/2 | max_S3_lin_mult={max_s3_linm}/2")
    return max_s1_mult <= 1 and max_s2_flatq <= 1 and max_s3_flata <= 1 and max_s3_linm <= 1


if __name__ == "__main__":
    spec, aux = build_spec()
    e1, e2, e3 = aux["e1"], aux["e2"], aux["e3"]
    gtot = aux["gold_tot"]
    print("=== ag_task5 v5 MULTI-DIMENSIONAL GOLDEN TABLE ===")
    for c in sorted(CELLS, key=lambda x: -gtot[x]):
        ch = max(("MSD", e1["golden"][c]), ("Cog", e2["golden"][c]), ("Tool", e3["golden"][c]), key=lambda x: x[1])[0]
        tier = f"REDESIGN ({ch})" if gtot[c] >= THRESHOLD_RATE else "MONITORING    "
        print(
            f"  {c:7s}: S1={e1['golden'][c]:5.2f} (rig={e1['sh']['rigorous'][c]:5.2f}, ofs={e1['sh']['ofs'][c]:5.2f}, 1wL={e1['sh']['s1_1w_lock'][c]:5.2f}) "
            f"| S2={e2['golden'][c]:5.2f} (rig={e2['sh']['rigorous'][c]:5.2f}, ofs={e2['sh']['ofs'][c]:5.2f}) "
            f"| S3={e3['golden'][c]:5.2f} (rig={e3['sh']['rigorous'][c]:5.2f}, ofs={e3['sh']['ofs'][c]:5.2f}) "
            f"| Tot={gtot[c]:5.2f} ({gtot[c]-20:+5.2f}) {tier}"
        )
    print("\n1D Masking:")
    print("  S1 beta: gold=%.3f | naive_ehs=%.3f | ofs_union=%.3f | sev_inv=%.3f" % (
        e1["diag"]["beta_gold"], e1["diag"]["beta_naive_ehs"], e1["diag"]["beta_ofs_union"], e1["diag"]["beta_sev_only"]))
    print("  S1 1D raw EHS lock_band (0-7d vs 22+d): %.2f vs %.2f" % e1["diag"]["mask_1d_lock"])
    print("  S1 1D raw EHS officer (strict vs std):  %.2f vs %.2f" % e1["diag"]["mask_1d_off"])
    print("  S3 raw spot-check cell means:", {c: round(v, 2) for c, v in e3["diag"]["raw_sc_mean"].items()})
    print("  S3 corr(u, T): within-regime=%.3f | HYDR-06 campaign=%.3f" % (e3["diag"]["r_within"], e3["diag"]["r_campaign"]))
    print("Falsification composite:", {k: round(v, 2) for k, v in aux["fal"]["composite"].items()})

    # Full Cartesian sweep across all 9 x 7 x 9 = 567 combos
    gbits = tuple(1 if gtot[c] >= THRESHOLD_RATE else 0 for c in CELLS)
    gch = {c: max(("MSD", e1["golden"][c]), ("Cog", e2["golden"][c]), ("Tool", e3["golden"][c]), key=lambda x: x[1])[0] for c in CELLS if gtot[c] >= THRESHOLD_RATE}
    flips, ch_flips, wm = 0, 0, 99.0
    n_cart = len(e1["variants"]) * len(e2["variants"]) * len(e3["variants"])
    for k1, v1 in e1["variants"].items():
        for k2, v2 in e2["variants"].items():
            for k3, v3 in e3["variants"].items():
                tc = combine(v1, v2, v3)
                bc = tuple(1 if tc[c] >= THRESHOLD_RATE else 0 for c in CELLS)
                chc = {c: max(("MSD", v1[c]), ("Cog", v2[c]), ("Tool", v3[c]), key=lambda x: x[1])[0] for c in CELLS if tc[c] >= THRESHOLD_RATE}
                if bc != gbits:
                    flips += 1
                if chc != gch:
                    ch_flips += 1
                wm = min(wm, min(abs(tc[c] - THRESHOLD_RATE) for c in CELLS))
    print(f"Cartesian ({n_cart} combos): tier_flips={flips}, ch_flips={ch_flips}, worst_margin={wm:.3f}")
    grid_ok = verify_setting_grids(aux)
    rc = corelib.run(spec)
    sys.exit(0 if (rc == 0 and grid_ok and flips == 0 and ch_flips == 0) else 1)
