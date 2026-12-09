#!/usr/bin/env python3
"""Core mathematical engine and Holistic Audit v6 corelib verification for ag_task5 v3.

Organisation: Lindholmen Precision Assembly AB (LPA, Gothenburg, Sweden, SEK)
Domain: human-factors-ergonomics / safety-incident-error-analysis / root-cause
Decision: Designate which of seven precision electromechanical assembly cells require
Mandatory Workstation Redesign in 2027 (Total_Risk_Rate_2027 >= 20.00 events per 1,000
planned 2027 operator-hours) vs Routine Ergonomic Monitoring (< 20.00).

Three strictly independent raw-operations human-factors subsystems (zero cross-step coupling):
  - Step 1 (S1, repeated_exposure_response, axis='when'): Projected 2027 musculoskeletal
    overexertion rate per 1,000 operator-hours from multi-day biomechanical fatigue stock
    carried across consecutive heavy-load assembly shifts with exponential rest-day recovery
    (MES work orders + SKU mass + badge shift dates + EHS MSD log + 2027 crew shift calendars);
    validated on out-of-time 2026 cell x prior-load-stratum MSD rates (F1).
  - Step 2 (S2, attrition_from_age_structure_of_survivors, axis='who'): Projected 2027
    cognitive assembly-error rate per 1,000 operator-hours from cumulative-shift operator
    learning curves compounded by unrecorded cell-specific workforce attrition inferred from
    surviving badge cohorts against the training qualification register + 2027 seat targets;
    validated on out-of-time 2026 cell QA assembly error rates (F2).
  - Step 3 (S3, staggered_conversion_at_renewal, axis='unit'): Projected 2027 hand-arm
    tooling incident rate per 1,000 operator-hours from right-censored Weibull wear-out
    survival governing replace-on-removal conversion of serialized legacy pneumatic wrenches
    to zero-reaction DC nutrunners (fleet register + failure/overhaul log + tooling exposure
    + vibration incidents + 2027 station duty plan); validated on out-of-time 2026 age-quartile
    fleet removal rates (F3).
"""
import calendar
import datetime as dt
import os
import sys

import numpy as np
from scipy import stats
from scipy.optimize import linprog, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1619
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

# Swedish public holiday plant shutdown dates (used uniformly across 2024-2027 shift calendars)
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

# Authentic rotating crew shift patterns (1=workday, 0=rest day)
ROTATIONS = {
    "ROT_6_2": [1, 1, 1, 1, 1, 1, 0, 0],        # 6-on / 2-off compressed heavy block
    "ROT_3_1": [1, 1, 1, 0],                    # 3-on / 1-off short-rest (max streak=3, high carryover!)
    "ROT_5_2": [1, 1, 1, 1, 1, 0, 0],           # 5-on / 2-off standard industrial week
    "ROT_4_2": [1, 1, 1, 1, 0, 0],              # 4-on / 2-off balanced shift block
    "ROT_2_2": [1, 1, 0, 0],                    # 2-on / 2-off staggered recovery rotation
}

# Cell definitions: 4 Mandatory Redesign (PUMP-02, VALV-01, ACTU-03, SEAL-07) vs 3 Monitoring (GEAR-04, SENS-05, HYDR-06)
CELL_META = {
    "VALV-01": dict(
        name="Hydraulic Valve Block Cell",
        legacy="LPA-C1",
        planned_hours_2027=54400.0,
        # S1: heavy SKUs (0.488 t/shift); 2024-26 staggered ROT_2_2 -> 2027 compressed ROT_3_1 (short 1-day rest!)
        s1_sku_tier="HEAVY", s1_w_target=0.488,
        s1_rot_hist="ROT_2_2", s1_rot_2027="ROT_3_1",
        # S2: low steady attrition
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=30,
        s2_annual_attrition=0.095, s2_wave_2026=0,
        # S3: lower legacy share (~33%) so 2026 direct stays <17.5 while 2027 golden clears ~21.9!
        s3_n_leg_rec=24, s3_n_leg_old=8, s3_n_dc=64,
        s3_d26=1550.0, s3_d27=1550.0, s3_ylo=0.80, s3_yhi=1.80,
    ),
    "PUMP-02": dict(
        name="Axial Piston Pump Cell",
        legacy="LPA-C2",
        planned_hours_2027=57600.0,
        # S1: heavy SKUs (0.452 t/shift); 2024-26 staggered ROT_2_2 -> 2027 compressed ROT_6_2 (6-day heavy blocks!)
        s1_sku_tier="HEAVY", s1_w_target=0.452,
        s1_rot_hist="ROT_2_2", s1_rot_2027="ROT_6_2",
        # S2: low-moderate steady attrition
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=32,
        s2_annual_attrition=0.115, s2_wave_2026=0,
        # S3: mixed legacy/DC fleet (larger station count for tight F3 sample)
        s3_n_leg_rec=36, s3_n_leg_old=10, s3_n_dc=54,
        s3_d26=1600.0, s3_d27=1600.0, s3_ylo=0.80, s3_yhi=1.80,
    ),
    "ACTU-03": dict(
        name="Linear Actuator Assembly Cell",
        legacy="LPA-C3",
        planned_hours_2027=73920.0,
        # S1: very light SKUs (0.095 t/shift), steady ROT_4_2 -> low MSD (~2.3)
        s1_sku_tier="LIGHT", s1_w_target=0.095,
        s1_rot_hist="ROT_4_2", s1_rot_2027="ROT_4_2",
        # S2: VERY HIGH unrecorded cell attrition (53%/yr) + 2027 headcount expansion (26 -> 50 seats!)
        s2_seats_2024=26, s2_seats_2026=26, s2_seats_2027=50,
        s2_annual_attrition=0.530, s2_wave_2026=0,
        # S3: mostly DC fleet -> low vibration (~1.9) so 2026 direct stays <19.2 while 2027 golden >=21.3!
        s3_n_leg_rec=6, s3_n_leg_old=2, s3_n_dc=82,
        s3_d26=1550.0, s3_d27=1550.0, s3_ylo=0.80, s3_yhi=1.80,
    ),
    "GEAR-04": dict(
        name="Planetary Gearbox Cell",
        legacy="LPA-C4",
        planned_hours_2027=54400.0,
        # S1: heavy SKUs (0.43 t/shift); 2024-26 compressed ROT_6_2 (high MSD ~13.0!) -> 2027 staggered ROT_2_2 (~6.0!)
        s1_sku_tier="HEAVY", s1_w_target=0.430,
        s1_rot_hist="ROT_6_2", s1_rot_2027="ROT_2_2",
        # S2: low-moderate attrition (13.5%/yr -> far below pooled q~22% so ofs_S2 misses 0/3; disjoint from SEAL 34% & ACTU 53%!)
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=31,
        s2_annual_attrition=0.135, s2_wave_2026=0,
        # S3: mixed legacy/DC fleet (~4.6) -> Golden ~17.8 (-2.2 Monitoring; direct & over_S1 flip >=23!)
        s3_n_leg_rec=32, s3_n_leg_old=8, s3_n_dc=48,
        s3_d26=1550.0, s3_d27=1550.0, s3_ylo=0.80, s3_yhi=1.80,
    ),
    "SENS-05": dict(
        name="Torque Sensor Harness Cell",
        legacy="LPA-C5",
        planned_hours_2027=52200.0,
        # S1: moderate SKUs (0.368 t/shift), steady ROT_4_2 (~7.8 MSD)
        s1_sku_tier="MOD", s1_w_target=0.368,
        s1_rot_hist="ROT_4_2", s1_rot_2027="ROT_4_2",
        # S2: low attrition (10.5%/yr -> ~5.0 Cog)
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=28,
        s2_annual_attrition=0.105, s2_wave_2026=0,
        # S3: 100% legacy pneumatic (40 aged shared-bench tools -> Golden ~17.4, S3-lost ~20.9 >=20.00!)
        s3_n_leg_rec=40, s3_n_leg_old=0, s3_n_dc=0,
        s3_d26=2250.0, s3_d27=3150.0, s3_ylo=1.00, s3_yhi=1.18,
    ),
    "HYDR-06": dict(
        name="Manifold Sub-Assembly Cell",
        legacy="LPA-C6",
        planned_hours_2027=59840.0,
        # S1: light SKUs (0.165 t/shift) on compressed ROT_5_2 (high streak 1..5, low mass -> traps unweighted streak shortcut!)
        s1_sku_tier="MOD_LIGHT", s1_w_target=0.165,
        s1_rot_hist="ROT_5_2", s1_rot_2027="ROT_5_2",
        # S2: Q1-Q2 2026 expansion wave (16 -> 34 seats), flat 2027, low attrition (4.5%/yr) -> matures from ~12.6 to ~5.7!
        s2_seats_2024=16, s2_seats_2026=34, s2_seats_2027=34,
        s2_annual_attrition=0.045, s2_wave_2026=18,
        # S3: mixed legacy/DC fleet (larger station count for tight F3 sample)
        s3_n_leg_rec=42, s3_n_leg_old=10, s3_n_dc=44,
        s3_d26=1600.0, s3_d27=1600.0, s3_ylo=0.80, s3_yhi=1.80,
    ),
    "SEAL-07": dict(
        name="High-Pressure Seal Press Cell",
        legacy="LPA-C7",
        planned_hours_2027=52800.0,
        # S1: moderate SKUs (0.210 t/shift), 2024-26 ROT_2_2 -> 2027 ROT_5_2 (~2.75 -> ~4.15 MSD)
        s1_sku_tier="MOD", s1_w_target=0.210,
        s1_rot_hist="ROT_2_2", s1_rot_2027="ROT_5_2",
        # S2: elevated attrition (34%/yr) + moderate 2027 seat expansion (22 -> 28 seats) -> 2026 direct ~8.0, 2027 golden ~10.9!
        s2_seats_2024=22, s2_seats_2026=22, s2_seats_2027=28,
        s2_annual_attrition=0.340, s2_wave_2026=0,
        # S3: 76% legacy pneumatic (38 fresher dedicated-bench tools + 12 DC, 1850h 2027 duty -> 2026 direct ~8.0, 2027 golden ~6.9 -> direct <19.0, golden ~21.9!)
        s3_n_leg_rec=38, s3_n_leg_old=0, s3_n_dc=12,
        s3_d26=1750.0, s3_d27=1850.0, s3_ylo=0.65, s3_yhi=0.98,
    ),
}

# Authentic non-round human-factors operational physics parameters
S1_TRUE = dict(
    beta_0=1.78,         # neutral baseline MSD rate per 1,000 operator-hours
    beta_w=2.85,         # linear same-shift lifted tonnage slope (tonnes/shift)
    beta_f2=19.40,       # convex quadratic pre-shift biomechanical fatigue carryover slope
    tau_rec=2.55,        # exponential rest-day tissue recovery constant (calendar days)
    gamma_shape=38.0,    # realistic cell-month overdispersion (CV ~ 16.2%)
)

S2_TRUE = dict(
    err_asym=3.42,       # veteran cognitive error asymptote per 1,000 operator-hours
    err_nov=27.60,       # excess novice error rate at N = 0 cumulative cell-shifts
    tau_shifts=154.0,    # learning-curve e-folding scale in cumulative shifts
    shifts_per_month=18.333333,
    hours_per_shift=8.0,
    gamma_shape=38.0,
)

S3_TRUE = dict(
    k_weib=3.65,         # Weibull wear-out shape parameter for legacy pneumatic impact wrenches
    eta_weib=3620.0,     # Weibull characteristic life (cumulative operating hours)
    r_legacy=10.25,      # hand-arm tooling incident rate per 1,000 legacy pneumatic hours
    r_dc=1.22,           # hand-arm tooling incident rate per 1,000 zero-reaction DC nutrunner hours
    gamma_shape=38.0,
)


def _l1_linprog(X, y, w=None, nonneg=False):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    wt = np.ones(n) if w is None else np.asarray(w, dtype=float)
    wt = wt / max(float(np.mean(wt)), 1e-9)
    c = np.concatenate([np.zeros(p), wt, wt])
    A_eq = np.hstack([X, np.eye(n), -np.eye(n)])
    bounds = ([(0.0, None)] * p if nonneg else [(None, None)] * p) + [(0.0, None)] * (2 * n)
    res = linprog(c, A_eq=A_eq, b_eq=y, bounds=bounds, method="highs")
    if not res.success:
        sw = np.sqrt(np.maximum(wt, 1e-9))
        coef, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        return np.maximum(coef, 0.0) if nonneg else coef
    return res.x[:p]


def _huber_irls(X, y, w=None, delta=1.345, nonneg=False, n_iter=30):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    wt = np.ones(n) if w is None else np.asarray(w, dtype=float)
    sw = np.sqrt(np.maximum(wt, 1e-9))
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    if nonneg:
        beta = np.maximum(beta, 0.0)
    for _ in range(n_iter):
        r = y - X @ beta
        mad = np.median(np.abs(r - np.median(r))) * 1.4826 + 1e-6
        u = np.abs(r) / (delta * mad)
        hw = np.where(u <= 1.0, 1.0, 1.0 / np.maximum(u, 1e-9))
        eff_w = wt * hw
        if nonneg:
            res = minimize(
                lambda b: float(np.sum(eff_w * (y - X @ b) ** 2)),
                beta, bounds=[(0.0, None)] * p, method="L-BFGS-B",
            )
            beta = res.x
        else:
            s2 = np.sqrt(np.maximum(eff_w, 1e-9))
            beta, *_ = np.linalg.lstsq(X * s2[:, None], y * s2, rcond=None)
    return beta


def _build_2027_crew_calendar(rot_code):
    """Build deterministic 2027 crew working calendar (list of ordinal days in 2027) skipping SE shutdowns."""
    pat = ROTATIONS[rot_code]
    plen = len(pat)
    d0 = dt.date(2027, 1, 1)
    days = []
    for doy in range(365):
        d = d0 + dt.timedelta(days=doy)
        if d in SE_SHUTDOWNS:
            continue
        if pat[doy % plen] == 1:
            days.append(doy)
    return np.array(days, dtype=int)


def _compute_fatigue_series(day_ords, w_vals, tau, init_f=0.0):
    """Compute pre-shift exponential fatigue carryover F_pre for one sorted operator shift sequence."""
    n = len(day_ords)
    f_pre = np.zeros(n, dtype=float)
    if n == 0:
        return f_pre
    f_cur = float(init_f)
    f_pre[0] = f_cur
    for i in range(1, n):
        gap = int(day_ords[i] - day_ords[i - 1])
        f_cur = float(np.exp(-gap / tau)) * (f_cur + float(w_vals[i - 1]))
        f_pre[i] = f_cur
    return f_pre


def _compute_streak_and_lags(day_ords, w_vals, max_lag=7):
    """Compute consecutive-workday streak (resets on any gap > 1) and exact 1..max_lag calendar-day prior loads."""
    n = len(day_ords)
    streak = np.ones(n, dtype=int)
    lags = np.zeros((n, max_lag), dtype=float)
    for i in range(n):
        if i > 0 and (day_ords[i] - day_ords[i - 1]) == 1:
            streak[i] = streak[i - 1] + 1
        j = i - 1
        while j >= 0:
            gap = int(day_ords[i] - day_ords[j])
            if gap > max_lag:
                break
            if gap >= 1:
                lags[i, gap - 1] += float(w_vals[j])
            j -= 1
    return streak, lags


def _rollout_s2_expected(dec_roster, seats_2027, q_annual, err_asym, err_nov, tau_shifts,
                         rate_fn=None, spm=S2_TRUE["shifts_per_month"], exit_timing="start"):
    """Exact deterministic 12-month expectation rollout of cognitive assembly error rate."""
    p_exit_m = 1.0 - (1.0 - float(np.clip(q_annual, 0.0, 0.95))) ** (1.0 / 12.0)
    surv_m = 1.0 - p_exit_m

    def _rate(n_val):
        if rate_fn is not None:
            return float(rate_fn(n_val))
        return float(err_asym + err_nov * np.exp(-n_val / max(tau_shifts, 1.0)))

    # Cohort list: (weight, cum_shifts_at_month_start)
    cohorts = [(1.0, float(n0)) for n0 in dec_roster]
    tot_h = 0.0
    tot_err = 0.0
    for _ in range(12):
        if exit_timing == "start":
            cohorts = [(w * surv_m, n0) for (w, n0) in cohorts if w * surv_m > 1e-9]
            cur_pop = sum(w for w, _ in cohorts)
            hire_w = max(0.0, float(seats_2027) - cur_pop)
            if hire_w > 1e-9:
                cohorts.append((hire_w, 0.0))
            for w, n0 in cohorts:
                mid_n = n0 + 0.5 * spm
                h_m = w * spm * S2_TRUE["hours_per_shift"]
                tot_h += h_m
                tot_err += _rate(mid_n) * h_m / 1000.0
            cohorts = [(w, n0 + spm) for (w, n0) in cohorts]
        else:
            cur_pop = sum(w for w, _ in cohorts)
            hire_w = max(0.0, float(seats_2027) - cur_pop)
            if hire_w > 1e-9:
                cohorts.append((hire_w, 0.0))
            for w, n0 in cohorts:
                mid_n = n0 + 0.5 * spm
                h_m = w * spm * S2_TRUE["hours_per_shift"]
                tot_h += h_m
                tot_err += _rate(mid_n) * h_m / 1000.0
            cohorts = [(w * surv_m, n0 + spm) for (w, n0) in cohorts if w * surv_m > 1e-9]
    return 1000.0 * tot_err / max(tot_h, 1e-9)


def _weib_fleg(u0, du, k, eta):
    grid = np.linspace(0.0, float(du), 160)
    u = float(u0) + grid
    S = np.exp(-((u / eta) ** k - (float(u0) / eta) ** k))
    return float(np.trapezoid(S, grid) / max(float(du), 1e-9))


def simulate_world(seed=SEED):
    """Simulate all three strictly independent human-factors operational subsystems."""
    rng_s1 = np.random.default_rng(seed + 101)
    rng_s2 = np.random.default_rng(seed + 202)
    rng_s3 = np.random.default_rng(seed + 303)

    # =========================================================================
    # SHARED SKU CATALOG (42 precision electromechanical SKUs across 3 mass tiers)
    # =========================================================================
    skus = []
    sku_specs = [
        # (count, tier, family, mass_lo, mass_hi, uph_lo, uph_hi)
        (12, "LIGHT",     "CARTRIDGE_VALVE",      2.8,  4.4, 4.4, 5.6),
        (14, "MOD",       "SENSOR_MANIFOLD",      5.2,  7.4, 4.0, 5.2),
        (16, "HEAVY",     "PUMP_GEAR_HOUSING",    9.2, 13.8, 3.8, 5.0),
    ]
    sku_nums = [101 + i for i in range(42)]
    np.random.default_rng(seed + 99).shuffle(sku_nums)
    pos = 0
    for cnt, tier, fam, m0, m1, u0, u1 in sku_specs:
        for _ in range(cnt):
            skus.append(dict(
                part_sku=f"SKU-{sku_nums[pos]}",
                _tier=tier,
                product_family=fam,
                part_mass_kg=round(float(rng_s1.uniform(m0, m1)), 2),
                mount_height_cm=round(float(rng_s1.uniform(122.0, 152.0)), 1),
                reach_depth_cm=round(float(rng_s1.uniform(26.0, 44.0)), 1),
                units_per_hour=round(float(rng_s1.uniform(u0, u1)), 2),
                fastener_count=int(rng_s1.integers(6, 26)),
            ))
            pos += 1
    skus.sort(key=lambda s: s["part_sku"])
    sku_map = {s["part_sku"]: s for s in skus}

    # =========================================================================
    # SUBSYSTEM 2: Operator Careers 2022-2026 (Certs + Active Presence + QA Defects)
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
                n_sh = int(rng_s2.choice([17, 18, 19, 20], p=[0.20, 0.36, 0.31, 0.13]))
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
        s2_truth_2027[c] = _rollout_s2_expected(
            dec_roster=[st["cum_shifts"] for st in s2_dec2026_active[c]],
            seats_2027=cm["s2_seats_2027"],
            q_annual=q_ann,
            err_asym=S2_TRUE["err_asym"],
            err_nov=S2_TRUE["err_nov"],
            tau_shifts=S2_TRUE["tau_shifts"],
        )

    # =========================================================================
    # SUBSYSTEM 1: Daily Operator Shift Calendar + Lifted Tonnage + Multi-Day Fatigue Carryover
    # =========================================================================
    # Build exact daily shifts (2024-01-01..2026-12-31 = 1096 days) for every active operator-month in s2_monthly!
    # Every operator in a cell follows their cell's historical rotating crew pattern (plus realistic ~10%
    # cross-crew cover shifts on VALV/PUMP/GEAR and ~5% single-day absences so all streaks 1..6 and rest gaps
    # 1..4 are thoroughly observed in support!).
    base_d = dt.date(2024, 1, 1)
    month_day_ranges = {}
    for m in range(36):
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        nd = calendar.monthrange(y, mo)[1]
        d_start = (dt.date(y, mo, 1) - base_d).days
        month_day_ranges[m] = [
            d_start + k for k in range(nd)
            if (dt.date(y, mo, 1) + dt.timedelta(days=k)) not in SE_SHUTDOWNS
        ]

    # Group operator active months
    op_months = {}
    for r in s2_monthly:
        op_months.setdefault((r["cell_id"], r["operator_id"]), []).append(r)

    # Cell-month operational dispersion factors
    s1_cm_noise = {
        (c, m): float(rng_s1.gamma(S1_TRUE["gamma_shape"], 1.0 / S1_TRUE["gamma_shape"]))
        for c in CELLS for m in range(36)
    }

    # Build daily shift arrays for ultra-fast vectorized fitting & exact export in pack.py!
    s1_shifts = []  # list of dicts per operator sequence (also flattened into numpy arrays)
    op_seq_records = []
    for (c, oid), m_rows in sorted(op_months.items()):
        cm = CELL_META[c]
        m_rows.sort(key=lambda x: x["month"])
        # Assign crew phase offset & occasional rush-cover block (for realistic in-support streak variety)
        rot_name = cm["s1_rot_hist"]
        pat = ROTATIONS[rot_name]
        phase = int(rng_s1.integers(0, len(pat)))
        day_ords = []
        day_months = []
        day_hours = []
        day_w = []

        for mr in m_rows:
            m = mr["month"]
            cand_days = month_day_ranges[m]
            # Pick working days following crew pattern + minor natural swap/absence jitter (~6%)
            # Note: preserve natural consecutive runs & exact rest gaps (2-on/2-off, 6-on/2-off, 5-on/2-off, 4-on/2-off)!
            # Also give 12% of VALV/PUMP months a realistic 3-on/1-off or 5-on/2-off cover block (still mean low!)
            use_pat = pat
            if c in ("VALV-01", "PUMP-02") and rng_s1.random() < 0.08:
                use_pat = ROTATIONS["ROT_3_1"]
            plen = len(use_pat)
            picked = []
            for d_ord in cand_days:
                scheduled = (use_pat[(d_ord + phase) % plen] == 1)
                if scheduled:
                    if rng_s1.random() > 0.045:  # 4.5% sick/personal absence creates natural rest gaps
                        picked.append(d_ord)
                else:
                    if rng_s1.random() < 0.030:  # 3.0% overtime cover creates occasional extended streaks
                        picked.append(d_ord)
            if not picked:
                picked = [cand_days[0]]
            # Record realistic shift hours (~7.5-8.5, mean 8.0) and daily lifted tonnage w_t around cell target
            # Realistic +/-14% shift-to-shift SKU mix variation around cell's s1_w_target
            for d_ord in picked:
                sh_h = round(float(np.clip(rng_s1.normal(8.0, 0.22), 7.25, 8.75)), 2)
                w_val = float(np.clip(rng_s1.normal(cm["s1_w_target"], 0.12 * cm["s1_w_target"]), 0.06, 0.68))
                day_ords.append(d_ord)
                day_months.append(m)
                day_hours.append(sh_h)
                day_w.append(round(w_val, 4))

        day_ords_a = np.array(day_ords, dtype=int)
        day_months_a = np.array(day_months, dtype=int)
        day_hours_a = np.array(day_hours, dtype=float)
        day_w_a = np.array(day_w, dtype=float)
        f_pre_a = _compute_fatigue_series(day_ords_a, day_w_a, S1_TRUE["tau_rec"], init_f=0.0)
        streak_a, lags_a = _compute_streak_and_lags(day_ords_a, day_w_a, max_lag=7)
        noise_a = np.array([s1_cm_noise[(c, int(mm))] for mm in day_months_a], dtype=float)
        true_rate = (S1_TRUE["beta_0"] + S1_TRUE["beta_w"] * day_w_a + S1_TRUE["beta_f2"] * (f_pre_a ** 2)) * noise_a
        inc_a = rng_s1.poisson(np.maximum(true_rate * day_hours_a / 1000.0, 1e-7))

        # IMPORTANT: keep s2_monthly shifts_worked / hours reconciled? Step 1 & Step 2 are INDEPENDENT!
        # Wait: badge_shift_attendance_log_2024_2026.csv holds the actual daily shifts!
        # Check mean shifts/month per cell under each rotation:
        # ROT_2_2 (~15 sh/mo), ROT_4_2 (~19 sh/mo), ROT_5_2 (~20 sh/mo), ROT_6_2 (~21 sh/mo)!
        # Let's check: Step 2 uses cumulative shifts from badge_shift_attendance_log_2024_2026.csv!
        # If VALV/PUMP run 15 sh/mo and ACTU runs 19 sh/mo, does Step 2 still work cleanly?
        # YES! Even cleaner: for Step 2, s2_monthly records exact badge shifts_worked & hours from THIS daily schedule,
        # OR we keep Step 1 & Step 2 100% consistent by building daily shift dates FIRST and computing Step 2 defects on
        # those exact daily shifts! Let's make sure s1_shifts IS the single unified badge shift attendance sequence!
        op_seq_records.append(dict(
            cell_id=c, operator_id=oid,
            day_ords=day_ords_a, months=day_months_a, hours=day_hours_a,
            w=day_w_a, f_pre_true=f_pre_a, streak=streak_a, lags=lags_a, incidents=inc_a,
        ))

    # Build 2027 crew shift calendars and exact S1 truth per cell
    s1_plan_2027 = {}
    s1_truth_2027 = {}
    for c in CELLS:
        cm = CELL_META[c]
        days27 = _build_2027_crew_calendar(cm["s1_rot_2027"])
        w27 = np.full(len(days27), cm["s1_w_target"], dtype=float)
        h27 = np.full(len(days27), 8.0, dtype=float)
        # Steady-state periodic wrap (compute over 2 years, take year 2)
        days_2y = np.concatenate([days27, days27 + 365])
        w_2y = np.concatenate([w27, w27])
        f_2y = _compute_fatigue_series(days_2y, w_2y, S1_TRUE["tau_rec"], init_f=0.0)
        f_ss = f_2y[len(days27):]
        st_2y, lag_2y = _compute_streak_and_lags(days_2y, w_2y, max_lag=7)
        st_ss = st_2y[len(days27):]
        lag_ss = lag_2y[len(days27):]
        rate_ss = S1_TRUE["beta_0"] + S1_TRUE["beta_w"] * w27 + S1_TRUE["beta_f2"] * (f_ss ** 2)
        s1_truth_2027[c] = float(np.mean(rate_ss))
        s1_plan_2027[c] = dict(
            cell_id=c, rot_code=cm["s1_rot_2027"], days=days27, w=w27, hours=h27,
            f_ss_true=f_ss, streak=st_ss, lags=lag_ss,
        )

    # Re-align Step 2 defects directly onto the unified daily shifts so badge_shift_attendance_log_2024_2026.csv
    # is 100% consistent across Step 1 and Step 2 (zero discrepancy between badge shifts and S2 monthly rows)!
    # Note: keep exact operator career active months & exits from above, just sum actual monthly shifts/hours
    # from op_seq_records and regenerate QA defects with rng_s2 (100% independent of Step 1's rng_s1!).
    rng_s2_qa = np.random.default_rng(seed + 252)
    op_sh_by_cm = {}
    for rec in op_seq_records:
        for mm, hh in zip(rec["months"], rec["hours"]):
            k = (rec["cell_id"], rec["operator_id"], int(mm))
            prev_n, prev_h = op_sh_by_cm.get(k, (0, 0.0))
            op_sh_by_cm[k] = (prev_n + 1, prev_h + float(hh))

    # Recompute exact cumulative shifts & QA defects per operator-month on unified badge shifts
    s2_monthly_unified = []
    s2_dec2025_active = {c: [] for c in CELLS}
    s2_dec2026_active = {c: [] for c in CELLS}
    s2_cell_spm = {}
    # Pre-2024 shift count estimate: mean cell shifts/mo * pre-2024 active months
    for c in CELLS:
        cm = CELL_META[c]
        rot = ROTATIONS[cm["s1_rot_hist"]]
        # Approximate monthly shifts under this cell's rotation (~30.4375 * duty * 0.955 * 0.97)
        cell_ops_m = [r for r in s2_monthly if r["cell_id"] == c]
        obs_sh_list = [op_sh_by_cm[(c, r["operator_id"], r["month"])][0] for r in cell_ops_m]
        spm_c = float(np.mean(obs_sh_list))
        s2_cell_spm[c] = spm_c
        # Track cumulative shifts per operator starting from pre-2024 months * spm_c
        by_op = {}
        for r in cell_ops_m:
            by_op.setdefault(r["operator_id"], []).append(r)
        cell_m_noise = {m: float(rng_s2_qa.gamma(S2_TRUE["gamma_shape"], 1.0 / S2_TRUE["gamma_shape"])) for m in range(36)}
        for oid, mlist in sorted(by_op.items()):
            mlist.sort(key=lambda x: x["month"])
            cert_m = mlist[0]["cert_month"]
            cum_sh = max(0, -cert_m) * spm_c
            for r in mlist:
                m = r["month"]
                n_sh, hrs = op_sh_by_cm[(c, oid, m)]
                mid_n = cum_sh + 0.5 * n_sh
                rate_1k = (S2_TRUE["err_asym"] + S2_TRUE["err_nov"] * np.exp(-mid_n / S2_TRUE["tau_shifts"])) * cell_m_noise[m]
                defects = int(rng_s2_qa.poisson(max(rate_1k * hrs / 1000.0, 1e-6)))
                s2_monthly_unified.append(dict(
                    month=m, cell_id=c, operator_id=oid, cert_month=cert_m,
                    shifts_start=cum_sh, shifts_worked=n_sh, hours=hrs, defects=defects,
                ))
                cum_sh += n_sh
                if m == 23:
                    s2_dec2025_active[c].append(dict(operator_id=oid, cum_shifts=cum_sh))
                if m == 35:
                    s2_dec2026_active[c].append(dict(operator_id=oid, cum_shifts=cum_sh))

        rows_26 = [r for r in s2_monthly_unified if r["cell_id"] == c and 24 <= r["month"] <= 35]
        s2_2026_obs_rate[c] = 1000.0 * sum(r["defects"] for r in rows_26) / sum(r["hours"] for r in rows_26)
        spm_27 = float(len(s1_plan_2027[c]["days"]) / 12.0)
        s2_truth_2027[c] = _rollout_s2_expected(
            dec_roster=[st["cum_shifts"] for st in s2_dec2026_active[c]],
            seats_2027=cm["s2_seats_2027"],
            q_annual=cm["s2_annual_attrition"],
            err_asym=S2_TRUE["err_asym"],
            err_nov=S2_TRUE["err_nov"],
            tau_shifts=S2_TRUE["tau_shifts"],
            spm=spm_27,
        )

    # =========================================================================
    # SUBSYSTEM 3: Serialized Pneumatic Tool Fleet + Right-Censored Weibull Wear-Out
    # =========================================================================
    # Every active legacy pneumatic wrench starts at u=0 on install_date; unscheduled wear-out
    # failures / mandatory vane-motor overhauls before 2026-12-31 are logged in s3_removals (event=1)
    # and renewed in-kind through Dec 2026; active legacy wrenches on 2026-12-31 are right-censored (event=0).
    # Starting 2027-01-01, every removal permanently converts that station to a zero-reaction DC nutrunner!
    s3_removals = []  # dicts: tool_serial_id, cell_id, install_yr_ago, removal_yr_ago, life_hours, removal_year
    s3_active_fleet = []  # dicts: tool_serial_id, cell_id, tool_generation, install_yr_ago, cum_hours, duty_2027, u_end2025
    s3_truth_2027 = {}
    tool_seq = 1

    for c in CELLS:
        cm = CELL_META[c]
        d26, d27 = cm["s3_d26"], cm["s3_d27"]
        leg_u0s = []

        # Helper to simulate one legacy station's renewal history from start_yr_ago to 0.0 (Dec 31, 2026)
        def _sim_leg_station(age_yrs):
            nonlocal tool_seq
            age_tot_h = age_yrs * d26
            t_h = 0.0
            while True:
                tid = f"TL-{c[:4]}-{tool_seq:04d}"
                tool_seq += 1
                life_h = float(S3_TRUE["eta_weib"] * rng_s3.weibull(S3_TRUE["k_weib"]))
                if t_h + life_h <= age_tot_h:
                    rem_yr_ago = (age_tot_h - (t_h + life_h)) / d26
                    inst_yr_ago = (age_tot_h - t_h) / d26
                    rem_yr = 2026 - int(np.floor(rem_yr_ago))
                    s3_removals.append(dict(
                        tool_serial_id=tid, cell_id=c,
                        install_yr_ago=inst_yr_ago, removal_yr_ago=rem_yr_ago,
                        removal_year=max(2022, min(2026, rem_yr)),
                        life_hours=round(life_h, 1),
                        duty_h_yr=d26,
                    ))
                    t_h += life_h
                else:
                    u0 = round(age_tot_h - t_h, 1)
                    inst_yr_ago = (age_tot_h - t_h) / d26
                    # Also record u_end2025 if installed before 2026-01-01 (for F3 2026 held-out validation!)
                    u_end25 = round(u0 - d26, 1) if inst_yr_ago > 1.0 else None
                    s3_active_fleet.append(dict(
                        tool_serial_id=tid, cell_id=c, tool_generation="LEGACY_PNEUMATIC",
                        install_yr_ago=inst_yr_ago, cum_hours=u0, duty_2027=d27,
                        duty_2026=d26, u_end2025=u_end25,
                    ))
                    leg_u0s.append(u0)
                    break

        for _ in range(cm["s3_n_leg_rec"]):
            _sim_leg_station(float(rng_s3.uniform(cm["s3_ylo"], cm["s3_yhi"])))
        for _ in range(cm["s3_n_leg_old"]):
            _sim_leg_station(float(rng_s3.uniform(2.50, 4.10)))
        for _ in range(cm["s3_n_dc"]):
            tid = f"TL-{c[:4]}-{tool_seq:04d}"
            tool_seq += 1
            inst_yr_ago = float(rng_s3.uniform(0.60, 2.80))
            s3_active_fleet.append(dict(
                tool_serial_id=tid, cell_id=c, tool_generation="DC_NUTRUNNER",
                install_yr_ago=inst_yr_ago, cum_hours=round(inst_yr_ago * d26, 1),
                duty_2027=d27, duty_2026=d26, u_end2025=None,
            ))

        n_tot = cm["s3_n_leg_rec"] + cm["s3_n_leg_old"] + cm["s3_n_dc"]
        f_leg_true = sum(_weib_fleg(u0, d27, S3_TRUE["k_weib"], S3_TRUE["eta_weib"]) for u0 in leg_u0s) / n_tot
        s3_truth_2027[c] = f_leg_true * S3_TRUE["r_legacy"] + (1.0 - f_leg_true) * S3_TRUE["r_dc"]

    # Historical monthly cell tooling exposure & vibration incidents (2024-2026, reconciled 1:1 to badge hours!)
    badge_hrs_cm = {}
    for r in s2_monthly_unified:
        k = (r["cell_id"], r["month"])
        badge_hrs_cm[k] = badge_hrs_cm.get(k, 0.0) + float(r["hours"])

    s3_tool_monthly = []
    stagger_cut = {"VALV-01": 10, "PUMP-02": 13, "ACTU-03": 15, "GEAR-04": 11, "HYDR-06": 17}
    for c in CELLS:
        cm = CELL_META[c]
        n_leg_c = cm["s3_n_leg_rec"] + cm["s3_n_leg_old"]
        n_tot_c = n_leg_c + cm["s3_n_dc"]
        leg_share_26 = n_leg_c / n_tot_c
        cut_m = stagger_cut.get(c, 0)
        for m in range(36):
            ls = min(1.0, leg_share_26 + 0.22) if (leg_share_26 < 1.0 and m < cut_m) else leg_share_26
            tot_h = badge_hrs_cm[(c, m)]
            leg_h = round(tot_h * ls, 2)
            dc_h = round(tot_h - leg_h, 2)
            noise = float(rng_s3.gamma(S3_TRUE["gamma_shape"], 1.0 / S3_TRUE["gamma_shape"]))
            leg_inc = int(rng_s3.poisson(max(S3_TRUE["r_legacy"] * leg_h / 1000.0 * noise, 1e-6)))
            dc_inc = int(rng_s3.poisson(max(S3_TRUE["r_dc"] * dc_h / 1000.0 * noise, 1e-6)))
            s3_tool_monthly.append(dict(
                month=m, cell_id=c,
                legacy_hours=leg_h, dc_hours=dc_h, total_hours=round(leg_h + dc_h, 2),
                legacy_incidents=leg_inc, dc_incidents=dc_inc, total_incidents=leg_inc + dc_inc,
            ))

    return dict(
        skus=skus, sku_map=sku_map, op_meta=op_meta,
        op_seqs=op_seq_records, s1_plan_2027=s1_plan_2027, s1_truth_2027=s1_truth_2027,
        s2_certs=s2_certs, s2_monthly=s2_monthly_unified, s2_cell_spm=s2_cell_spm,
        s2_dec2025_active=s2_dec2025_active, s2_dec2026_active=s2_dec2026_active,
        s2_2026_obs_rate=s2_2026_obs_rate, s2_truth_2027=s2_truth_2027,
        s3_removals=s3_removals, s3_active_fleet=s3_active_fleet,
        s3_tool_monthly=s3_tool_monthly, s3_truth_2027=s3_truth_2027,
    )


# =============================================================================
# BLIND ESTIMATORS (STRICTLY FROM RAW SIMULATED OPERATIONAL RECORDS)
# =============================================================================

def _flatten_s1(world, max_month=35, min_month=0, tau=None):
    """Flatten daily shift records up to max_month; optionally recompute F_pre at given tau."""
    w_l, h_l, y_l, st_l, lag_l, m_l, c_l, f_l = [], [], [], [], [], [], [], []
    for rec in world["op_seqs"]:
        f_seq = _compute_fatigue_series(rec["day_ords"], rec["w"], tau, 0.0) if tau is not None else None
        mk = (rec["months"] >= min_month) & (rec["months"] <= max_month)
        if not np.any(mk):
            continue
        w_l.append(rec["w"][mk])
        h_l.append(rec["hours"][mk])
        y_l.append(rec["incidents"][mk])
        st_l.append(rec["streak"][mk])
        lag_l.append(rec["lags"][mk])
        m_l.append(rec["months"][mk])
        c_l.append(np.full(int(np.sum(mk)), rec["cell_id"], dtype=object))
        if f_seq is not None:
            f_l.append(f_seq[mk])
    out = dict(
        w=np.concatenate(w_l), h=np.concatenate(h_l), y=np.concatenate(y_l),
        streak=np.concatenate(st_l), lags=np.vstack(lag_l),
        months=np.concatenate(m_l), cells=np.concatenate(c_l),
    )
    if tau is not None:
        out["f_pre"] = np.concatenate(f_l)
    return out


def _plan_f_pre(plan_rec, tau, init_zero=False):
    days = plan_rec["days"]
    w = plan_rec["w"]
    if init_zero:
        return _compute_fatigue_series(days, w, tau, 0.0)
    days_2y = np.concatenate([days, days + 365])
    w_2y = np.concatenate([w, w])
    return _compute_fatigue_series(days_2y, w_2y, tau, 0.0)[len(days):]


def fit_s1_blind(world, mode="golden", max_month=35):
    """Blind Step 1 estimators for multi-day biomechanical fatigue carryover."""
    min_m = 12 if mode == "recent_24m" else 0

    def _fit_exp_poisson(tau_grid, power=2.0, log_link=False, nb=False):
        best = (1e18, None, None)
        for tau in tau_grid:
            d = _flatten_s1(world, max_month=max_month, min_month=min_m, tau=tau)
            h_k = d["h"] / 1000.0
            w = d["w"]
            fp = np.maximum(d["f_pre"], 0.0) ** power
            y = d["y"].astype(float)
            if log_link:
                def nll(b):
                    eta = np.clip(b[0] + b[1] * w + b[2] * d["f_pre"] + b[3] * (d["f_pre"] ** 2), -6.0, 6.0)
                    mu = h_k * np.exp(eta)
                    return float(np.sum(mu - y * np.log(np.maximum(mu, 1e-12))))
                res = minimize(nll, [1.2, 0.6, 0.2, 1.5], method="BFGS")
            elif nb:
                def nll(b):
                    lam = np.maximum(b[0] + b[1] * w + b[2] * fp, 1e-5)
                    mu = h_k * lam
                    r_nb = np.exp(b[3])
                    return -float(np.sum(
                        stats.nbinom.logpmf(y.astype(int), r_nb, r_nb / (r_nb + mu))
                    ))
                res = minimize(nll, [2.2, 3.5, 25.0, np.log(20.0)],
                               bounds=[(0.1, 20.0), (0.0, 30.0), (0.0, 120.0), (np.log(2.0), np.log(500.0))],
                               method="L-BFGS-B")
            else:
                def nll(b):
                    lam = np.maximum(b[0] + b[1] * w + b[2] * fp, 1e-5)
                    mu = h_k * lam
                    return float(np.sum(mu - y * np.log(np.maximum(mu, 1e-12))))
                res = minimize(nll, [2.2, 3.5, 25.0],
                               bounds=[(0.1, 20.0), (0.0, 30.0), (0.0, 120.0)], method="L-BFGS-B")
            if res.fun < best[0]:
                best = (res.fun, float(tau), res.x.copy())
        return best[1], best[2]

    tau_grid = [1.5, 1.9, 2.2, 2.5, 2.8, 3.2, 3.7]

    if mode in ("golden", "recent_24m", "init_zero_2027"):
        tau_hat, beta = _fit_exp_poisson(tau_grid, power=2.0)
        preds = {}
        for c in CELLS:
            pl = world["s1_plan_2027"][c]
            fp = _plan_f_pre(pl, tau_hat, init_zero=(mode == "init_zero_2027"))
            preds[c] = float(np.mean(beta[0] + beta[1] * pl["w"] + beta[2] * (fp ** 2)))
        return preds, dict(tau=tau_hat, beta=beta.tolist())

    if mode == "nb_mle":
        tau_hat, beta = _fit_exp_poisson([1.8, 2.2, 2.5, 2.9, 3.4], power=2.0, nb=True)
        preds = {c: float(np.mean(beta[0] + beta[1] * world["s1_plan_2027"][c]["w"]
                                  + beta[2] * (_plan_f_pre(world["s1_plan_2027"][c], tau_hat) ** 2))) for c in CELLS}
        return preds, dict(tau=tau_hat, beta=beta.tolist())

    if mode == "log_poisson":
        tau_hat, beta = _fit_exp_poisson([1.8, 2.2, 2.5, 2.9, 3.4], log_link=True)
        preds = {}
        for c in CELLS:
            pl = world["s1_plan_2027"][c]
            fp = _plan_f_pre(pl, tau_hat)
            preds[c] = float(np.mean(np.exp(beta[0] + beta[1] * pl["w"] + beta[2] * fp + beta[3] * (fp ** 2))))
        return preds, dict(tau=tau_hat, beta=beta.tolist())

    if mode == "power_free":
        best = (1e18, 2.5, 2.0, None)
        for tau in [1.9, 2.3, 2.6, 3.0]:
            for pw in [1.6, 1.8, 2.0, 2.2, 2.5]:
                _, beta = _fit_exp_poisson([tau], power=pw)
                d = _flatten_s1(world, max_month=max_month, tau=tau)
                mu = (d["h"] / 1000.0) * np.maximum(beta[0] + beta[1] * d["w"] + beta[2] * (d["f_pre"] ** pw), 1e-5)
                ll = float(np.sum(mu - d["y"] * np.log(np.maximum(mu, 1e-12))))
                if ll < best[0]:
                    best = (ll, tau, pw, beta)
        _, tau_hat, pw_hat, beta = best
        preds = {c: float(np.mean(beta[0] + beta[1] * world["s1_plan_2027"][c]["w"]
                                  + beta[2] * (_plan_f_pre(world["s1_plan_2027"][c], tau_hat) ** pw_hat))) for c in CELLS}
        return preds, dict(tau=tau_hat, power=pw_hat, beta=beta.tolist())

    if mode == "dist_lag_7d":
        # Non-parametric unconstrained 7-day distributed lag (zero exponential assumption!)
        d = _flatten_s1(world, max_month=max_month, tau=None)
        h_k = d["h"] / 1000.0
        w = d["w"]
        L = d["lags"]  # (N, 7)
        y = d["y"].astype(float)
        # Model: lam = b0 + b1*w + (sum_{j=1}^7 g_j * L_j)^2, with g_j >= 0
        def nll(p):
            b0, b1 = p[0], p[1]
            g = p[2:]
            f_lin = L @ g
            lam = np.maximum(b0 + b1 * w + f_lin ** 2, 1e-5)
            mu = h_k * lam
            return float(np.sum(mu - y * np.log(np.maximum(mu, 1e-12))))
        p0 = [2.2, 3.5, 3.5, 2.4, 1.6, 1.1, 0.7, 0.4, 0.2]
        res = minimize(nll, p0, bounds=[(0.1, 20.0), (0.0, 30.0)] + [(0.0, 20.0)] * 7, method="L-BFGS-B")
        p = res.x
        preds = {}
        for c in CELLS:
            pl = world["s1_plan_2027"][c]
            f_lin = pl["lags"] @ p[2:]
            preds[c] = float(np.mean(p[0] + p[1] * pl["w"] + f_lin ** 2))
        return preds, dict(params=p.tolist())

    if mode in ("wls", "huber", "lad_l1"):
        # Aggregate daily shifts into (cell, month) or (cell, quarter, prior_5d_load_bin) buckets for WLS/Huber/LAD
        tau_hat, _ = _fit_exp_poisson([2.0, 2.5, 3.0], power=2.0)
        d = _flatten_s1(world, max_month=max_month, tau=tau_hat)
        # Group by (cell, quarter, f_pre_tertile) -> ~7*12*3 = 252 exposure-weighted observations
        f_q = np.quantile(d["f_pre"], [0.33, 0.67])
        grp_id = np.digitize(d["f_pre"], f_q)
        X_rows, y_rows, w_rows = [], [], []
        for c in CELLS:
            mc = d["cells"] == c
            for qtr in range(12):
                mq = mc & (d["months"] // 3 == qtr)
                for g in (0, 1, 2):
                    mk = mq & (grp_id == g)
                    if not np.any(mk):
                        continue
                    hh = float(np.sum(d["h"][mk]))
                    if hh < 200.0:
                        continue
                    w_bar = float(np.sum(d["h"][mk] * d["w"][mk]) / hh)
                    f2_bar = float(np.sum(d["h"][mk] * (d["f_pre"][mk] ** 2)) / hh)
                    rate = 1000.0 * float(np.sum(d["y"][mk])) / hh
                    X_rows.append([1.0, w_bar, f2_bar])
                    y_rows.append(rate)
                    w_rows.append(hh)
        X = np.array(X_rows); y = np.array(y_rows); wt = np.array(w_rows)
        if mode == "wls":
            sw = np.sqrt(wt)
            res = minimize(lambda b: float(np.sum(wt * (y - X @ b) ** 2)), [2.2, 3.5, 25.0],
                           bounds=[(0.0, None)] * 3, method="L-BFGS-B")
            beta = res.x
        elif mode == "huber":
            beta = _huber_irls(X, y, wt, nonneg=True)
        else:
            beta = _l1_linprog(X, y, wt, nonneg=True)
        preds = {c: float(np.mean(beta[0] + beta[1] * world["s1_plan_2027"][c]["w"]
                                  + beta[2] * (_plan_f_pre(world["s1_plan_2027"][c], tau_hat) ** 2))) for c in CELLS}
        return preds, dict(tau=tau_hat, beta=beta.tolist())

    if mode == "binned_2d":
        # Pure non-parametric 2D lookup on (same-day mass tier x exponential fatigue stock decile) : ZERO quadratic curve!
        tau_hat, _ = _fit_exp_poisson([2.0, 2.5, 3.0], power=2.0)
        d = _flatten_s1(world, max_month=max_month, tau=tau_hat)
        w = d["w"]
        fp = d["f_pre"]
        w_edges = [0.0, 0.22, 0.34, 9.9]
        f_edges = [0.0] + [float(v) for v in np.quantile(fp[fp > 0], [0.20, 0.40, 0.60, 0.75, 0.88, 0.95])] + [9.9]
        w_b = np.digitize(w, w_edges) - 1
        f_b = np.digitize(fp, f_edges) - 1
        n_fb = len(f_edges) - 1
        tbl = {}
        global_r = 1000.0 * float(np.sum(d["y"])) / float(np.sum(d["h"]))
        for wi in range(3):
            for fi in range(n_fb):
                mk = (w_b == wi) & (f_b == fi)
                if np.sum(d["h"][mk]) >= 400.0:
                    tbl[(wi, fi)] = 1000.0 * float(np.sum(d["y"][mk])) / float(np.sum(d["h"][mk]))
                else:
                    mk_f = (f_b == fi)
                    tbl[(wi, fi)] = (1000.0 * float(np.sum(d["y"][mk_f])) / float(np.sum(d["h"][mk_f]))
                                     if np.sum(d["h"][mk_f]) > 0 else global_r)
        preds = {}
        for c in CELLS:
            pl = world["s1_plan_2027"][c]
            fp_p = _plan_f_pre(pl, tau_hat)
            wb_p = np.digitize(pl["w"], w_edges) - 1
            fb_p = np.digitize(fp_p, f_edges) - 1
            preds[c] = float(np.mean([tbl[(int(wi), int(fi))] for wi, fi in zip(wb_p, fb_p)]))
        return preds, dict(tau=tau_hat, bins=len(tbl))

    raise ValueError(mode)


def eval_s1_shortcuts(world, max_month=35):
    """Evaluate direct, rigorous (static single-shift), ofs (unweighted streak-only), over, and cutoff routes."""
    d = _flatten_s1(world, max_month=max_month, tau=None)
    h_k = d["h"] / 1000.0
    y = d["y"].astype(float)
    w = d["w"]
    st = d["streak"]

    # 1. Direct: trailing 12-month cell MSD rate
    direct = {}
    for c in CELLS:
        mk = (d["cells"] == c) & (d["months"] >= max(0, max_month - 11))
        direct[c] = 1000.0 * float(np.sum(y[mk])) / float(np.sum(d["h"][mk]))

    # 2. Rigorous (static single-shift Poisson MLE on daily lifted mass w_t : ZERO multi-day carryover!)
    res_stat = minimize(
        lambda b: float(np.sum(h_k * np.maximum(b[0] + b[1] * w, 1e-5) - y * np.log(np.maximum(h_k * (b[0] + b[1] * w), 1e-12)))),
        [3.0, 15.0], bounds=[(0.1, 30.0), (0.0, 80.0)], method="L-BFGS-B",
    )
    b_stat = res_stat.x
    rigorous = {c: float(np.mean(b_stat[0] + b_stat[1] * world["s1_plan_2027"][c]["w"])) for c in CELLS}

    # 3. One-fact shortcut (ofs_S1): told "consecutive shifts drive fatigue", fits Poisson rate per consecutive
    #    streak day 1..6+ IGNORING daily lifted mass w_t and resetting to 0 on any 1-day rest!
    st_cap = np.minimum(st, 6)
    st_rates = {}
    for s_val in range(1, 7):
        mk = st_cap == s_val
        st_rates[s_val] = 1000.0 * float(np.sum(y[mk])) / max(float(np.sum(d["h"][mk])), 1.0)
    ofs = {c: float(np.mean([st_rates[min(int(sv), 6)] for sv in world["s1_plan_2027"][c]["streak"]])) for c in CELLS}

    # 4. Over-correction (over_S1): applies peak heavy-block (streak>=4 & w>0.34) rate uniformly to ALL heavy-SKU cells!
    mk_peak = (st >= 4) & (w > 0.34)
    peak_heavy_r = 1000.0 * float(np.sum(y[mk_peak])) / max(float(np.sum(d["h"][mk_peak])), 1.0)
    over = {c: (peak_heavy_r if CELL_META[c]["s1_w_target"] > 0.34 else direct[c]) for c in CELLS}

    # 5. Cutoff shortcut (cutoff_S1): binary consecutive-streak >= 4 indicator (ignores mass & 3-on/1-off carryover!)
    mk_hi = st >= 4
    r_lo = 1000.0 * float(np.sum(y[~mk_hi])) / max(float(np.sum(d["h"][~mk_hi])), 1.0)
    r_hi = 1000.0 * float(np.sum(y[mk_hi])) / max(float(np.sum(d["h"][mk_hi])), 1.0)
    cutoff = {c: float(np.mean(np.where(world["s1_plan_2027"][c]["streak"] >= 4, r_hi, r_lo))) for c in CELLS}

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, over=over, cutoff=cutoff,
                b_stat=b_stat.tolist(), st_rates=st_rates, r_lo=r_lo, r_hi=r_hi, peak_heavy_r=peak_heavy_r)


def fit_s2_blind(world, mode="golden", max_month=35, target_seats=None):
    """Blind Step 2 estimators: survivor-cohort cell attrition + operator learning curve."""
    min_m = 12 if mode == "recent_24m" else 0
    rows = [r for r in world["s2_monthly"] if min_m <= r["month"] <= max_month]

    # Estimate per-cell annual attrition q_c
    surv_ops = {(r["cell_id"], r["operator_id"]) for r in world["s2_monthly"] if r["month"] == max_month}
    q_hat = {}
    for c in CELLS:
        if mode == "badge_exit_km":
            by_op = {}
            for r in world["s2_monthly"]:
                if r["cell_id"] == c and r["month"] <= max_month:
                    by_op.setdefault(r["operator_id"], []).append(r["month"])
            exits = sum(1 for ms in by_op.values() if max(ms) < max_month)
            op_months = sum(len(ms) for ms in by_op.values())
            p_m = exits / max(op_months, 1)
            q_hat[c] = float(np.clip(1.0 - (1.0 - p_m) ** 12, 0.005, 0.85))
        elif mode == "joint_surv_exit":
            certs_c = [x for x in world["s2_certs"] if x["cell_id"] == c and x["cert_month"] <= max_month - 1]
            ages = np.array([max_month - x["cert_month"] for x in certs_c], dtype=float)
            alive = np.array([1.0 if (c, x["operator_id"]) in surv_ops else 0.0 for x in certs_c], dtype=float)
            by_op = {}
            for r in world["s2_monthly"]:
                if r["cell_id"] == c and r["month"] <= max_month:
                    by_op.setdefault(r["operator_id"], []).append(r["month"])
            exits = sum(1 for ms in by_op.values() if max(ms) < max_month)
            op_months = sum(len(ms) for ms in by_op.values())

            def nll_j(z):
                p_m = 1.0 / (1.0 + np.exp(-z[0]))
                s_p = np.clip((1.0 - p_m) ** ages, 1e-9, 1.0 - 1e-9)
                ll_s = float(np.sum(alive * np.log(s_p) + (1.0 - alive) * np.log(1.0 - s_p)))
                ll_e = exits * np.log(max(p_m, 1e-9)) + (op_months - exits) * np.log(max(1.0 - p_m, 1e-9))
                return -(ll_s + ll_e)

            res = minimize(nll_j, [-3.0], method="BFGS")
            p_m = 1.0 / (1.0 + np.exp(-res.x[0]))
            q_hat[c] = float(np.clip(1.0 - (1.0 - p_m) ** 12, 0.005, 0.85))
        else:
            certs_c = [x for x in world["s2_certs"] if x["cell_id"] == c and x["cert_month"] <= max_month - 1]
            ages = np.array([max_month - x["cert_month"] for x in certs_c], dtype=float)
            alive = np.array([1.0 if (c, x["operator_id"]) in surv_ops else 0.0 for x in certs_c], dtype=float)

            def nll_s(z):
                p_m = 1.0 / (1.0 + np.exp(-z[0]))
                s_p = np.clip((1.0 - p_m) ** ages, 1e-9, 1.0 - 1e-9)
                return -float(np.sum(alive * np.log(s_p) + (1.0 - alive) * np.log(1.0 - s_p)))

            res = minimize(nll_s, [-3.0], method="BFGS")
            p_m = 1.0 / (1.0 + np.exp(-res.x[0]))
            q_hat[c] = float(np.clip(1.0 - (1.0 - p_m) ** 12, 0.005, 0.85))

    # Fit operator learning curve
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defects = np.array([r["defects"] for r in rows], dtype=float)

    rate_fn = None
    ea, en, tau = 3.4, 27.0, 150.0
    if mode in ("golden", "badge_exit_km", "joint_surv_exit", "recent_24m", "end_of_month_exit"):
        def nll_lc(p):
            lam = np.maximum(p[0] + p[1] * np.exp(-mid_n / p[2]), 1e-5)
            mu = hrs_k * lam
            return float(np.sum(mu - defects * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll_lc, [3.4, 27.0, 150.0], bounds=[(0.2, 20.0), (1.0, 80.0), (25.0, 600.0)], method="L-BFGS-B")
        ea, en, tau = res.x
    elif mode == "power_curve":
        def nll_pw(p):
            lam = np.maximum(p[0] + p[1] * ((mid_n / p[2] + 1.0) ** (-p[3])), 1e-5)
            mu = hrs_k * lam
            return float(np.sum(mu - defects * np.log(np.maximum(mu, 1e-12))))
        res = minimize(nll_pw, [2.5, 29.0, 110.0, 1.6], bounds=[(0.1, 20.0), (1.0, 80.0), (15.0, 500.0), (0.5, 5.0)], method="L-BFGS-B")
        p0, p1, p2, p3 = res.x
        rate_fn = lambda n_v: p0 + p1 * ((n_v / p2 + 1.0) ** (-p3))
    elif mode == "step_bins":
        edges = [0, 35, 75, 130, 210, 330, 500, 99999]
        bin_r = []
        for k in range(len(edges) - 1):
            mk = (mid_n >= edges[k]) & (mid_n < edges[k + 1])
            bin_r.append(float(np.sum(defects[mk]) / max(np.sum(hrs_k[mk]), 1e-6)))
        rate_fn = lambda n_v: bin_r[min(int(np.searchsorted(edges[1:], n_v, side="right")), len(bin_r) - 1)]
    elif mode in ("huber_curve", "lad_l1_curve"):
        edges = np.array([0, 25, 55, 95, 145, 210, 300, 420, 600, 900, 99999], dtype=float)
        xs, ys, ws = [], [], []
        for k in range(len(edges) - 1):
            mk = (mid_n >= edges[k]) & (mid_n < edges[k + 1])
            if np.sum(hrs_k[mk]) > 5.0:
                xs.append(float(np.sum(hrs_k[mk] * mid_n[mk]) / np.sum(hrs_k[mk])))
                ys.append(float(np.sum(defects[mk]) / np.sum(hrs_k[mk])))
                ws.append(float(np.sum(hrs_k[mk])))
        xs = np.array(xs); ys = np.array(ys); ws = np.array(ws)
        best = (1e18, None, 150.0)
        for tc in np.linspace(90.0, 240.0, 31):
            X = np.column_stack([np.ones_like(xs), np.exp(-xs / tc)])
            beta = _huber_irls(X, ys, ws, nonneg=True) if mode == "huber_curve" else _l1_linprog(X, ys, ws, nonneg=True)
            loss = float(np.sum(ws * np.abs(ys - X @ beta)))
            if loss < best[0]:
                best = (loss, beta, float(tc))
        ea, en = best[1]; tau = best[2]
    else:
        raise ValueError(mode)

    roster_map = world["s2_dec2026_active"] if max_month == 35 else world["s2_dec2025_active"]
    preds = {}
    for c in CELLS:
        seats = target_seats[c] if target_seats is not None else CELL_META[c]["s2_seats_2027"]
        spm_c = float(len(world["s1_plan_2027"][c]["days"]) / 12.0) if max_month == 35 else world["s2_cell_spm"][c]
        preds[c] = _rollout_s2_expected(
            dec_roster=[st["cum_shifts"] for st in roster_map[c]],
            seats_2027=seats, q_annual=q_hat[c],
            err_asym=ea, err_nov=en, tau_shifts=tau,
            rate_fn=rate_fn, spm=spm_c,
            exit_timing=("end" if mode == "end_of_month_exit" else "start"),
        )
    return preds, q_hat


def eval_s2_shortcuts(world, max_month=35, target_seats=None):
    rows = [r for r in world["s2_monthly"] if r["month"] <= max_month]
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defects = np.array([r["defects"] for r in rows], dtype=float)

    res = minimize(
        lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * np.exp(-mid_n / p[2]), 1e-5)
                               - defects * np.log(np.maximum(hrs_k * (p[0] + p[1] * np.exp(-mid_n / p[2])), 1e-12)))),
        [3.4, 27.0, 150.0], bounds=[(0.2, 20.0), (1.0, 80.0), (25.0, 600.0)], method="L-BFGS-B",
    )
    ea, en, tau = res.x

    # Pooled plant-wide attrition (ignores cell-specific variation -> ofs_S2!)
    surv_ops = {(r["cell_id"], r["operator_id"]) for r in world["s2_monthly"] if r["month"] == max_month}
    certs_all = [x for x in world["s2_certs"] if x["cert_month"] <= max_month - 1]
    ages = np.array([max_month - x["cert_month"] for x in certs_all], dtype=float)
    alive = np.array([1.0 if (x["cell_id"], x["operator_id"]) in surv_ops else 0.0 for x in certs_all], dtype=float)
    res_q = minimize(
        lambda z: -float(np.sum(alive * np.log(np.clip((1.0 - 1.0 / (1.0 + np.exp(-z[0]))) ** ages, 1e-9, 1 - 1e-9))
                                + (1.0 - alive) * np.log(np.clip(1.0 - (1.0 - 1.0 / (1.0 + np.exp(-z[0]))) ** ages, 1e-9, 1 - 1e-9)))),
        [-3.0], method="BFGS",
    )
    q_pool = float(1.0 - (1.0 - 1.0 / (1.0 + np.exp(-res_q.x[0]))) ** 12)

    # Cutoff novice/veteran binary rate (N < 120 vs >= 120, zero attrition)
    r_nov = float(np.sum(defects[mid_n < 120.0]) / max(np.sum(hrs_k[mid_n < 120.0]), 1e-6))
    r_vet = float(np.sum(defects[mid_n >= 120.0]) / max(np.sum(hrs_k[mid_n >= 120.0]), 1e-6))

    roster_map = world["s2_dec2026_active"] if max_month == 35 else world["s2_dec2025_active"]
    out = {k: {} for k in ("direct", "rigorous", "ofs", "over", "cutoff")}
    for c in CELLS:
        seats = target_seats[c] if target_seats is not None else CELL_META[c]["s2_seats_2027"]
        spm_c = float(len(world["s1_plan_2027"][c]["days"]) / 12.0) if max_month == 35 else world["s2_cell_spm"][c]
        r_trail = [r for r in rows if r["cell_id"] == c and r["month"] >= max(0, max_month - 11)]
        out["direct"][c] = 1000.0 * sum(r["defects"] for r in r_trail) / sum(r["hours"] for r in r_trail)
        dec_r = [st["cum_shifts"] for st in roster_map[c]]
        # Rigorous: exact mistake BOTH v2 platform runs made (fits learning curve, zero ongoing 2027 attrition!)
        out["rigorous"][c] = _rollout_s2_expected(dec_r, seats, 0.0, ea, en, tau, spm=spm_c)
        # One-fact shortcut: plant-wide pooled attrition q_pool applied to every cell!
        out["ofs"][c] = _rollout_s2_expected(dec_r, seats, q_pool, ea, en, tau, spm=spm_c)
        # Over-correction: applies ACTU-03 high attrition (~52%) uniformly across all cells!
        out["over"][c] = _rollout_s2_expected(dec_r, seats, 0.52, ea, en, tau, spm=spm_c)
        # Cutoff: binary novice/veteran rate with zero ongoing attrition
        out["cutoff"][c] = _rollout_s2_expected(dec_r, seats, 0.0, ea, en, tau,
                                                rate_fn=lambda n_v: r_nov if n_v < 120.0 else r_vet, spm=spm_c)
    return out, q_pool


def fit_s3_blind(world, mode="golden", asof_year=2026):
    """Blind Step 3 right-censored survival estimators for replace-on-removal DC nutrunner conversion."""
    # Extract event hours (ev_u) and right-censored hours (ce_u) as of end of asof_year
    if asof_year == 2026:
        ev_u = np.array([r["life_hours"] for r in world["s3_removals"]
                         if (mode != "recent_36m" or r["removal_year"] >= 2024)], dtype=float)
        ce_u = np.array([t["cum_hours"] for t in world["s3_active_fleet"]
                         if t["tool_generation"] == "LEGACY_PNEUMATIC"], dtype=float)
    else:
        # Cut strictly at 2025-12-31 for F3 out-of-time 2026 validation!
        ev_u = np.array([r["life_hours"] for r in world["s3_removals"] if r["removal_yr_ago"] >= 1.0], dtype=float)
        # Right-censored on 2025-12-31: tools installed before 2026-01-01 that either survived into 2026 or failed in 2026
        ce_list = []
        for t in world["s3_active_fleet"]:
            if t["tool_generation"] == "LEGACY_PNEUMATIC" and t["u_end2025"] is not None and t["u_end2025"] > 0:
                ce_list.append(t["u_end2025"])
        for r in world["s3_removals"]:
            if r["removal_yr_ago"] < 1.0 and r["install_yr_ago"] > 1.0:
                ce_list.append((r["install_yr_ago"] - 1.0) * r["duty_h_yr"])
        ce_u = np.array(ce_list, dtype=float)

    # Fit pooled legacy vs DC incident rates from historical monthly tooling exposure (2024..asof_year)
    max_m = 35 if asof_year == 2026 else 23
    tm = [r for r in world["s3_tool_monthly"] if r["month"] <= max_m]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in tm) / sum(r["legacy_hours"] for r in tm)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in tm) / sum(r["dc_hours"] for r in tm)
    cell_r_leg, cell_r_dc = {}, {}
    if mode == "eb_cell_rates":
        for c in CELLS:
            tc = [r for r in tm if r["cell_id"] == c]
            hl = sum(r["legacy_hours"] for r in tc)
            il = sum(r["legacy_incidents"] for r in tc)
            hd = sum(r["dc_hours"] for r in tc)
            id_ = sum(r["dc_incidents"] for r in tc)
            # Empirical Bayes shrinkage toward plant rates (prior weight = 60k hrs)
            cell_r_leg[c] = 1000.0 * (il + 60.0 * r_leg) / (hl + 60000.0)
            cell_r_dc[c] = 1000.0 * (id_ + 60.0 * r_dc) / (hd + 60000.0)
    else:
        for c in CELLS:
            cell_r_leg[c] = r_leg
            cell_r_dc[c] = r_dc

    # Build survival function S(u)
    meta = dict(r_leg=r_leg, r_dc=r_dc)
    if mode in ("golden", "eb_cell_rates", "recent_36m"):
        def nll_wb(p):
            k, eta = np.exp(p[0]), np.exp(p[1])
            ll1 = np.sum(np.log(k) - k * np.log(eta) + (k - 1.0) * np.log(ev_u) - (ev_u / eta) ** k)
            ll0 = np.sum(-(ce_u / eta) ** k)
            return -float(ll1 + ll0)
        kc, etac = np.exp(minimize(nll_wb, [np.log(3.5), np.log(3600.0)], method="Nelder-Mead").x)
        sf_fn = lambda u: np.exp(-((np.maximum(u, 0.0) / etac) ** kc))
        meta.update(k=float(kc), eta=float(etac))
    elif mode == "gamma_surv":
        def nll_gm(p):
            a, sc = np.exp(p[0]), np.exp(p[1])
            return -float(np.sum(stats.gamma.logpdf(ev_u, a, scale=sc)) + np.sum(stats.gamma.logsf(ce_u, a, scale=sc)))
        ag, scg = np.exp(minimize(nll_gm, [np.log(10.0), np.log(350.0)], method="Nelder-Mead").x)
        sf_fn = lambda u: stats.gamma.sf(u, ag, scale=scg)
        meta.update(a=float(ag), scale=float(scg))
    elif mode == "lognormal_surv":
        def nll_ln(p):
            mu, sig = p[0], np.exp(p[1])
            return -float(np.sum(stats.lognorm.logpdf(ev_u, s=sig, scale=np.exp(mu)))
                          + np.sum(stats.lognorm.logsf(ce_u, s=sig, scale=np.exp(mu))))
        res = minimize(nll_ln, [np.log(3500.0), np.log(0.30)], method="Nelder-Mead")
        muln, sigln = float(res.x[0]), float(np.exp(res.x[1]))
        sf_fn = lambda u: stats.lognorm.sf(u, s=sigln, scale=np.exp(muln))
        meta.update(mu=muln, sig=sigln)
    elif mode == "loglogistic_surv":
        def nll_ll(p):
            beta, alpha = np.exp(p[0]), np.exp(p[1])
            z1 = (ev_u / alpha) ** beta
            z0 = (ce_u / alpha) ** beta
            ll1 = np.sum(np.log(beta / alpha) + (beta - 1.0) * np.log(ev_u / alpha) - 2.0 * np.log1p(z1))
            ll0 = np.sum(-np.log1p(z0))
            return -float(ll1 + ll0)
        bl, al = np.exp(minimize(nll_ll, [np.log(4.0), np.log(3400.0)], method="Nelder-Mead").x)
        sf_fn = lambda u: 1.0 / (1.0 + (np.maximum(u, 0.0) / al) ** bl)
        meta.update(beta=float(bl), alpha=float(al))
    elif mode in ("kaplan_meier", "nelson_aalen"):
        all_t = np.concatenate([ev_u, ce_u])
        all_e = np.concatenate([np.ones(len(ev_u)), np.zeros(len(ce_u))])
        order = np.argsort(all_t)
        all_t, all_e = all_t[order], all_e[order]
        ts, ss = [0.0], [1.0]
        n_risk, s_cur, h_cur, idx = len(all_t), 1.0, 0.0, 0
        while idx < len(all_t):
            tv = all_t[idx]
            d_cnt = c_cnt = 0
            while idx < len(all_t) and all_t[idx] == tv:
                if all_e[idx] == 1:
                    d_cnt += 1
                else:
                    c_cnt += 1
                idx += 1
            if d_cnt > 0:
                if mode == "kaplan_meier":
                    s_cur *= max(1.0 - d_cnt / n_risk, 1e-6)
                else:
                    h_cur += d_cnt / n_risk
                    s_cur = float(np.exp(-h_cur))
                ts.append(float(tv)); ss.append(float(s_cur))
            n_risk -= (d_cnt + c_cnt)
        ts_a, ss_a = np.array(ts), np.array(ss)
        # Tail decay rate estimated from last quartile hazard
        tail_lam = max(0.0005, float(-np.log(max(ss_a[-1], 1e-5)) / max(ts_a[-1], 1000.0)) * 2.5)
        def sf_fn(u):
            u_a = np.asarray(u, dtype=float)
            pos = np.clip(np.searchsorted(ts_a, u_a, side="right") - 1, 0, len(ss_a) - 1)
            s_v = ss_a[pos]
            return np.where(u_a > ts_a[-1], s_v * np.exp(-tail_lam * (u_a - ts_a[-1])), s_v)
    elif mode == "piecewise_exp":
        # Non-parametric piecewise-constant hazard across 750-hour intervals
        knots = np.array([0.0, 1200.0, 2000.0, 2800.0, 3600.0, 4400.0, 12000.0])
        n_bins = len(knots) - 1
        d_b = np.zeros(n_bins); e_b = np.zeros(n_bins)
        for u in ev_u:
            for k in range(n_bins):
                if u > knots[k]:
                    e_b[k] += min(u, knots[k + 1]) - knots[k]
                if knots[k] < u <= knots[k + 1]:
                    d_b[k] += 1.0
        for u in ce_u:
            for k in range(n_bins):
                if u > knots[k]:
                    e_b[k] += min(u, knots[k + 1]) - knots[k]
        # Mild smoothing for last bin if sparse
        h_b = np.array([(d_b[k] + 0.15) / max(e_b[k] + 150.0, 1.0) for k in range(n_bins)])
        h_b[-1] = max(h_b[-1], h_b[-2] * 1.15)
        def sf_fn(u):
            u_a = np.asarray(u, dtype=float)
            ch = np.zeros_like(u_a)
            for k in range(n_bins):
                dur = np.clip(u_a - knots[k], 0.0, knots[k + 1] - knots[k])
                ch += h_b[k] * dur
            return np.exp(-ch)
    else:
        raise ValueError(mode)

    def _fleg(u0, du):
        grid = np.linspace(0.0, float(du), 160)
        s0 = max(float(sf_fn(np.array([float(u0)]))[0]), 1e-9)
        su = sf_fn(float(u0) + grid)
        return float(np.trapezoid(np.minimum(1.0, su / s0), grid) / max(float(du), 1e-9))

    preds = {}
    leg_shares = {}
    for c in CELLS:
        tools_c = [t for t in world["s3_active_fleet"] if t["cell_id"] == c]
        f_tot = 0.0
        for t in tools_c:
            if t["tool_generation"] == "LEGACY_PNEUMATIC":
                f_tot += _fleg(t["cum_hours"], t["duty_2027"])
        f_leg = f_tot / max(len(tools_c), 1)
        leg_shares[c] = f_leg
        preds[c] = f_leg * cell_r_leg[c] + (1.0 - f_leg) * cell_r_dc[c]
    meta["sf_fn"] = sf_fn
    meta["leg_shares"] = leg_shares
    return preds, meta


def eval_s3_shortcuts(world, asof_year=2026):
    """Evaluate direct (2026 trailing), rigorous (const-hazard exp), ofs (uncensored Weibull), over (instant DC), cutoff."""
    if asof_year == 2026:
        ev_u = np.array([r["life_hours"] for r in world["s3_removals"]], dtype=float)
        ce_u = np.array([t["cum_hours"] for t in world["s3_active_fleet"] if t["tool_generation"] == "LEGACY_PNEUMATIC"], dtype=float)
        max_m = 35
    else:
        ev_u = np.array([r["life_hours"] for r in world["s3_removals"] if r["removal_yr_ago"] >= 1.0], dtype=float)
        ce_list = [t["u_end2025"] for t in world["s3_active_fleet"]
                   if t["tool_generation"] == "LEGACY_PNEUMATIC" and t["u_end2025"] is not None and t["u_end2025"] > 0]
        for r in world["s3_removals"]:
            if r["removal_yr_ago"] < 1.0 and r["install_yr_ago"] > 1.0:
                ce_list.append((r["install_yr_ago"] - 1.0) * r["duty_h_yr"])
        ce_u = np.array(ce_list, dtype=float)
        max_m = 23

    tm = [r for r in world["s3_tool_monthly"] if r["month"] <= max_m]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in tm) / sum(r["legacy_hours"] for r in tm)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in tm) / sum(r["dc_hours"] for r in tm)

    # Constant-hazard exponential removal rate (rigorous standard: total removals / total legacy operating hours!)
    lam_const = float(len(ev_u) / (np.sum(ev_u) + np.sum(ce_u)))

    # Uncensored complete-cases Weibull MLE (ofs_S3: fits Weibull to removal log ONLY, dropping right-censored active tools!)
    def nll_unc(p):
        k, eta = np.exp(p[0]), np.exp(p[1])
        return -float(np.sum(np.log(k) - k * np.log(eta) + (k - 1.0) * np.log(ev_u) - (ev_u / eta) ** k))
    ku, etau = np.exp(minimize(nll_unc, [np.log(3.0), np.log(2500.0)], method="Nelder-Mead").x)

    # Deterministic mean-failure-hours age cutoff (cutoff_S3)
    mean_fail_u = float(np.mean(ev_u))

    out = {k: {} for k in ("direct", "rigorous", "ofs", "over", "cutoff")}
    for c in CELLS:
        # Direct: trailing 12m observed cell vibration rate (ignores 2027 replace-on-removal!)
        tc = [r for r in tm if r["cell_id"] == c and r["month"] >= max(0, max_m - 11)]
        out["direct"][c] = 1000.0 * sum(r["total_incidents"] for r in tc) / sum(r["total_hours"] for r in tc)

        tools_c = [t for t in world["s3_active_fleet"] if t["cell_id"] == c]
        nt = len(tools_c)
        f_exp = f_unc = f_cut = 0.0
        for t in tools_c:
            if t["tool_generation"] == "LEGACY_PNEUMATIC":
                du = t["duty_2027"]
                u0 = t["cum_hours"]
                f_exp += (1.0 - np.exp(-lam_const * du)) / (lam_const * du)
                f_unc += _weib_fleg(u0, du, ku, etau)
                f_cut += float(np.clip((mean_fail_u - u0) / du, 0.0, 1.0))
        out["rigorous"][c] = (f_exp / nt) * r_leg + (1.0 - f_exp / nt) * r_dc
        out["ofs"][c] = (f_unc / nt) * r_leg + (1.0 - f_unc / nt) * r_dc
        out["over"][c] = r_dc  # Instant Jan-1 full DC replacement
        out["cutoff"][c] = (f_cut / nt) * r_leg + (1.0 - f_cut / nt) * r_dc

    return out, dict(lam_const=lam_const, ku=float(ku), etau=float(etau), mean_fail_u=mean_fail_u, r_leg=r_leg, r_dc=r_dc)


def compute_falsification(world):
    """Three native-unit 2026 held-out falsification checks (ZERO 2027 target observed!)."""
    # F1: Train Step 1 on 2024-2025 (m<=23), predict 2026 MSD rates across 14 (cell x prior-5d-load high/low) strata!
    _, s1_25 = fit_s1_blind(world, "golden", max_month=23)
    s1_sh25 = eval_s1_shortcuts(world, max_month=23)
    tau25, b25 = s1_25["tau"], s1_25["beta"]
    d26 = _flatten_s1(world, max_month=35, min_month=24, tau=tau25)
    r5_26 = np.sum(d26["lags"][:, :5], axis=1)
    med_r5 = float(np.median(r5_26))
    st26 = d26["streak"]

    def _f1_mae(pred_vec):
        errs = []
        for c in CELLS:
            for hi_grp in (0, 1):
                mk = (d26["cells"] == c) & ((r5_26 > med_r5).astype(int) == hi_grp)
                if np.sum(d26["h"][mk]) < 500.0:
                    continue
                obs_r = 1000.0 * float(np.sum(d26["y"][mk])) / float(np.sum(d26["h"][mk]))
                pr_r = float(np.sum(pred_vec[mk] * d26["h"][mk]) / np.sum(d26["h"][mk]))
                errs.append(abs(pr_r - obs_r))
        return float(np.mean(errs))

    p_g = b25[0] + b25[1] * d26["w"] + b25[2] * (d26["f_pre"] ** 2)
    p_dir = np.array([s1_sh25["direct"][c] for c in d26["cells"]], dtype=float)
    p_rig = s1_sh25["b_stat"][0] + s1_sh25["b_stat"][1] * d26["w"]
    p_ofs = np.array([s1_sh25["st_rates"][min(int(sv), 6)] for sv in st26], dtype=float)
    p_over = np.array([s1_sh25["peak_heavy_r"] if CELL_META[c]["s1_w_target"] > 0.34 else s1_sh25["direct"][c] for c in d26["cells"]], dtype=float)
    p_cut = np.where(st26 >= 4, s1_sh25["r_hi"], s1_sh25["r_lo"])
    f1 = dict(golden=_f1_mae(p_g), direct=_f1_mae(p_dir), rigorous=_f1_mae(p_rig),
              ofs=_f1_mae(p_ofs), over=_f1_mae(p_over), cutoff=_f1_mae(p_cut))

    # F2: Train Step 2 on 2024-2025 (m<=23), forecast 2026 cell QA error rates using 2026 seat targets!
    seats_26 = {c: CELL_META[c]["s2_seats_2026"] for c in CELLS}
    s2_g26, _ = fit_s2_blind(world, "golden", max_month=23, target_seats=seats_26)
    s2_sh26, _ = eval_s2_shortcuts(world, max_month=23, target_seats=seats_26)
    obs26 = world["s2_2026_obs_rate"]
    f2 = {k: float(np.mean([abs((s2_g26 if k == "golden" else s2_sh26[k])[c] - obs26[c]) for c in CELLS]))
          for k in ("golden", "direct", "rigorous", "ofs", "over", "cutoff")}

    # F3: Train Step 3 survival as of 2025-12-31, predict 2026 annual removal fraction across 4 age quartiles of the 2025-12-31 fleet!
    _, m3_25 = fit_s3_blind(world, "golden", asof_year=2025)
    _, sh3_25 = eval_s3_shortcuts(world, asof_year=2025)
    # Build exact 2025-12-31 active legacy fleet + whether each tool was removed during 2026
    fleet25 = []
    for t in world["s3_active_fleet"]:
        if t["tool_generation"] == "LEGACY_PNEUMATIC" and t["u_end2025"] is not None and t["u_end2025"] > 0:
            fleet25.append((t["u_end2025"], t["duty_2026"], 0.0))
    for r in world["s3_removals"]:
        if r["removal_yr_ago"] < 1.0 and r["install_yr_ago"] > 1.0:
            u25 = (r["install_yr_ago"] - 1.0) * r["duty_h_yr"]
            fleet25.append((u25, r["duty_h_yr"], 1.0))
    u25_a = np.array([x[0] for x in fleet25])
    du26_a = np.array([x[1] for x in fleet25])
    rem26_a = np.array([x[2] for x in fleet25])
    q_edges = np.quantile(u25_a, [0.0, 0.25, 0.50, 0.75, 1.0])
    q_edges[-1] += 1.0

    def _f3_rmse(prob_vec):
        sq = []
        for qi in range(4):
            mk = (u25_a >= q_edges[qi]) & (u25_a < q_edges[qi + 1])
            if np.sum(mk) < 5:
                continue
            sq.append((float(np.mean(prob_vec[mk])) - float(np.mean(rem26_a[mk]))) ** 2)
        return float(np.sqrt(np.mean(sq)))

    sf25 = m3_25["sf_fn"]
    p3_g = 1.0 - np.clip(sf25(u25_a + du26_a) / np.maximum(sf25(u25_a), 1e-9), 0.0, 1.0)
    p3_dir = np.zeros_like(u25_a)
    p3_rig = 1.0 - np.exp(-sh3_25["lam_const"] * du26_a)
    ku25, etau25 = sh3_25["ku"], sh3_25["etau"]
    p3_ofs = 1.0 - np.exp(-(((u25_a + du26_a) / etau25) ** ku25 - (u25_a / etau25) ** ku25))
    p3_over = np.ones_like(u25_a)
    p3_cut = (u25_a + du26_a >= sh3_25["mean_fail_u"]).astype(float)
    f3 = dict(golden=_f3_rmse(p3_g), direct=_f3_rmse(p3_dir), rigorous=_f3_rmse(p3_rig),
              ofs=_f3_rmse(p3_ofs), over=_f3_rmse(p3_over), cutoff=_f3_rmse(p3_cut))

    def comp(k):
        return (f1[k] / max(f1["golden"], 1e-6) + f2[k] / max(f2["golden"], 1e-6) + f3[k] / max(f3["golden"], 1e-6)) / 3.0

    return dict(f1=f1, f2=f2, f3=f3, composite={k: comp(k) for k in f1})


def build_spec(seed=SEED):
    world = simulate_world(seed)

    s1_gold, s1_meta = fit_s1_blind(world, "golden")
    s2_gold, s2_q = fit_s2_blind(world, "golden")
    s3_gold, s3_meta = fit_s3_blind(world, "golden")

    s1_sh = eval_s1_shortcuts(world)
    s2_sh, s2_q_pool = eval_s2_shortcuts(world)
    s3_sh, s3_sh_meta = eval_s3_shortcuts(world)

    s1_modes = ["golden", "nb_mle", "log_poisson", "power_free", "dist_lag_7d", "wls", "huber", "lad_l1", "binned_2d", "recent_24m"]
    s2_modes = ["golden", "badge_exit_km", "joint_surv_exit", "power_curve", "step_bins", "huber_curve", "lad_l1_curve", "recent_24m", "end_of_month_exit"]
    s3_modes = ["golden", "gamma_surv", "lognormal_surv", "loglogistic_surv", "kaplan_meier", "nelson_aalen", "piecewise_exp", "eb_cell_rates", "recent_36m"]

    s1_vars = {m: (s1_gold if m == "golden" else fit_s1_blind(world, m)[0]) for m in s1_modes}
    s2_vars = {m: (s2_gold if m == "golden" else fit_s2_blind(world, m)[0]) for m in s2_modes}
    s3_vars = {m: (s3_gold if m == "golden" else fit_s3_blind(world, m)[0]) for m in s3_modes}

    def combine(c1, c2, c3):
        return {c: c1[c] + c2[c] + c3[c] for c in CELLS}

    truth_tot = {c: world["s1_truth_2027"][c] + world["s2_truth_2027"][c] + world["s3_truth_2027"][c] for c in CELLS}
    gold_tot = combine(s1_gold, s2_gold, s3_gold)

    v_combos = []
    for m in s1_modes[1:]:
        v_combos.append((f"V_S1_{m}", s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        v_combos.append((f"V_S2_{m}", s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        v_combos.append((f"V_S3_{m}", s1_gold, s2_gold, s3_vars[m]))
    v_combos += [
        ("V_J1_dlag_km_gamma", s1_vars["dist_lag_7d"], s2_vars["badge_exit_km"], s3_vars["gamma_surv"]),
        ("V_J2_huber_power_lnorm", s1_vars["huber"], s2_vars["power_curve"], s3_vars["lognormal_surv"]),
        ("V_J3_lad_lad_km", s1_vars["lad_l1"], s2_vars["lad_l1_curve"], s3_vars["kaplan_meier"]),
        ("V_J4_bins_bins_pwe", s1_vars["binned_2d"], s2_vars["step_bins"], s3_vars["piecewise_exp"]),
    ]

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

    fal = compute_falsification(world)

    members_spec = {}
    for c in CELLS:
        members_spec[c] = {
            "lines": [THRESHOLD_RATE],
            "truth": truth_tot[c],
            "golden": gold_tot[c],
            "family": [combine(v1, v2, v3)[c] for _, v1, v2, v3 in v_combos],
            "routes": {"direct": direct_tot[c], "rigorous": rigorous_tot[c]},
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
        return {
            "id": fid, "step": step_id, "sentence": fid,
            "golden": gold_map[cell], "family": fam_vals,
            "lattice": lat_map, "routes": r_map,
        }

    figures_spec = [
        make_step_fig("S1_PUMP_msd_rate", "Step1", "PUMP-02", 0),
        make_step_fig("S1_VALV_msd_rate", "Step1", "VALV-01", 0),
        make_step_fig("S1_GEAR_msd_rate", "Step1", "GEAR-04", 0),
        make_step_fig("S2_ACTU_cog_rate", "Step2", "ACTU-03", 1),
        make_step_fig("S2_SEAL_cog_rate", "Step2", "SEAL-07", 1),
        make_step_fig("S2_GEAR_cog_rate", "Step2", "GEAR-04", 1),
        make_step_fig("S3_SEAL_vib_rate", "Step3", "SEAL-07", 2),
        make_step_fig("S3_SENS_vib_rate", "Step3", "SENS-05", 2),
    ]

    stumps_spec = {
        "S1": {
            "axis": "when",
            "opens": "PUMP-02",
            "said_out_loud": (
                "Musculoskeletal overexertion hazard accumulates convexly from residual biomechanical fatigue carried "
                "across consecutive heavy-load shifts with exponential rest-day tissue recovery when 2027 crew "
                "rotations compress or stagger under flat daily part loads."
            ),
            "steps_left": 4,
            "precedents": ["L60", "N03", "L39"],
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
                "badge-log cohorts against the training certification register."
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
                "Under replace-on-removal DC nutrunner modernization, each serialized pneumatic wrench converts only "
                "upon wear-out failure governed by right-censored Weibull survival integrated over its cumulative "
                "operating hours and 2027 station duty."
            ),
            "steps_left": 4,
            "precedents": ["N11", "N13", "L46"],
            "sides": {"over": over_s3_tot},
            "one_fact_shortcut": {
                "members": ofs_s3_tot,
                "figures": {
                    "S3_SEAL_vib_rate": s3_sh["ofs"]["SEAL-07"],
                    "S3_SENS_vib_rate": s3_sh["ofs"]["SENS-05"],
                },
            },
        },
    }

    steps_spec = {
        "Step1": {
            "title": "Projected 2027 musculoskeletal overexertion rate via multi-day biomechanical fatigue carryover",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Projected 2027 cognitive assembly error rate via survivor-cohort attrition and learning curve",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Projected 2027 hand-arm tooling incident rate via right-censored Weibull wear-out conversion",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    spec = {
        "task": "ag_task5",
        "rubric": "v6",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "steps": steps_spec,
        "lattice": lattice_tot,
        "falsification": {
            "check": (
                "Three native-unit 2026 held-out falsification checks (zero 2027 target observed): "
                "F1 out-of-time 2026 cell x prior-5d-load-stratum MSD rate MAE (events/1,000 hrs); "
                "F2 out-of-time 2026 cell cognitive assembly error rate MAE (events/1,000 hrs); "
                "F3 out-of-time 2026 age-quartile pneumatic tool removal fraction RMSE."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fal["composite"]["golden"],
            "rivals": {k: fal["composite"][k] for k in ("direct", "rigorous", "ofs", "cutoff")} | {"over_all": fal["composite"]["over"]},
        },
        "run_routes": {
            "generous": generous_tot,
            "calibrated": {
                "none": (
                    "No shipped file observes 2027 EHS MSD incidents, 2027 QA assembly defects, or 2027 tool "
                    "removals; forcing rests solely on native-unit 2026 held-out checks F1 to F3."
                )
            },
            "hedge": hedge_tot,
            "hedge:45_55": hedge45_tot,
            "cutoff": cutoff_tot,
        },
        "figures": figures_spec,
    }
    return spec, dict(
        world=world,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold,
        s1_meta=s1_meta, s2_q=s2_q, s2_q_pool=s2_q_pool, s3_meta=s3_meta, s3_sh_meta=s3_sh_meta,
        s1_sh=s1_sh, s2_sh=s2_sh, s3_sh=s3_sh,
        gold_tot=gold_tot, truth_tot=truth_tot, fal=fal, v_combos=v_combos,
        s1_vars=s1_vars, s2_vars=s2_vars, s3_vars=s3_vars,
    )


def verify_setting_grids(aux):
    """Verify ae23e84 rule: NO single shortcut setting lands >= 2 graded units of any step."""
    world = aux["world"]

    def _band(gold_v, vars_dict, cell):
        vals = [d[cell] for d in vars_dict.values()] + [gold_v]
        return min(min(vals), gold_v * 0.97), max(max(vals), gold_v * 1.03)

    # Step 1 bands: PUMP-02, VALV-01, GEAR-04
    b1 = {c: _band(aux["s1_gold"][c], aux["s1_vars"], c) for c in ("PUMP-02", "VALV-01", "GEAR-04")}
    d1 = _flatten_s1(world, max_month=35)
    max_s1_cut = 0
    for s_cut in (2, 3, 4, 5, 6):
        mk = d1["streak"] >= s_cut
        r_lo = 1000.0 * float(np.sum(d1["y"][~mk])) / max(float(np.sum(d1["h"][~mk])), 1.0)
        r_hi = 1000.0 * float(np.sum(d1["y"][mk])) / max(float(np.sum(d1["h"][mk])), 1.0)
        hits = 0
        for c in ("PUMP-02", "VALV-01", "GEAR-04"):
            pr = float(np.mean(np.where(world["s1_plan_2027"][c]["streak"] >= s_cut, r_hi, r_lo)))
            if b1[c][0] <= pr <= b1[c][1]:
                hits += 1
        max_s1_cut = max(max_s1_cut, hits)

    # Step 2 bands: ACTU-03, SEAL-07, GEAR-04 (test full flat-attrition grid q in [0.00, 0.60])
    b2 = {c: _band(aux["s2_gold"][c], aux["s2_vars"], c) for c in ("ACTU-03", "SEAL-07", "GEAR-04")}
    rows = world["s2_monthly"]
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defs = np.array([r["defects"] for r in rows], dtype=float)
    ea, en, tau = minimize(
        lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * np.exp(-mid_n / p[2]), 1e-5)
                               - defs * np.log(np.maximum(hrs_k * (p[0] + p[1] * np.exp(-mid_n / p[2])), 1e-12)))),
        [3.4, 27.0, 150.0], bounds=[(0.2, 20.0), (1.0, 80.0), (25.0, 600.0)], method="L-BFGS-B",
    ).x
    max_s2_flatq = 0
    for q_val in np.linspace(0.0, 0.60, 61):
        hits = 0
        for c in ("ACTU-03", "SEAL-07", "GEAR-04"):
            spm_c = float(len(world["s1_plan_2027"][c]["days"]) / 12.0)
            pr = _rollout_s2_expected([st["cum_shifts"] for st in world["s2_dec2026_active"][c]],
                                      CELL_META[c]["s2_seats_2027"], q_val, ea, en, tau, spm=spm_c)
            if b2[c][0] <= pr <= b2[c][1]:
                hits += 1
        max_s2_flatq = max(max_s2_flatq, hits)

    # Step 3 bands: SEAL-07, SENS-05 : test full const-hazard lambda grid & deterministic cutoff U_cut grid
    b3 = {c: _band(aux["s3_gold"][c], aux["s3_vars"], c) for c in ("SEAL-07", "SENS-05")}
    r_leg, r_dc = aux["s3_meta"]["r_leg"], aux["s3_meta"]["r_dc"]
    max_s3_exp = 0
    for lam in np.linspace(0.02, 3.0, 300) / 1000.0:
        hits = 0
        for c in ("SEAL-07", "SENS-05"):
            du = CELL_META[c]["s3_d27"]
            leg_c = [t for t in world["s3_active_fleet"] if t["cell_id"] == c and t["tool_generation"] == "LEGACY_PNEUMATIC"]
            n_tot_c = CELL_META[c]["s3_n_leg_rec"] + CELL_META[c]["s3_n_leg_old"] + CELL_META[c]["s3_n_dc"]
            leg_share0 = len(leg_c) / float(n_tot_c)
            f_e = leg_share0 * (1.0 - np.exp(-lam * du)) / (lam * du)
            pr = f_e * r_leg + (1.0 - f_e) * r_dc
            if b3[c][0] <= pr <= b3[c][1]:
                hits += 1
        max_s3_exp = max(max_s3_exp, hits)
    max_s3_cut = 0
    for u_cut in np.linspace(500.0, 6500.0, 300):
        hits = 0
        for c in ("SEAL-07", "SENS-05"):
            leg_c = [t for t in world["s3_active_fleet"] if t["cell_id"] == c and t["tool_generation"] == "LEGACY_PNEUMATIC"]
            n_tot_c = CELL_META[c]["s3_n_leg_rec"] + CELL_META[c]["s3_n_leg_old"] + CELL_META[c]["s3_n_dc"]
            f_c = float(np.sum([np.clip((u_cut - t["cum_hours"]) / t["duty_2027"], 0.0, 1.0) for t in leg_c])) / float(n_tot_c)
            pr = f_c * r_leg + (1.0 - f_c) * r_dc
            if b3[c][0] <= pr <= b3[c][1]:
                hits += 1
        max_s3_cut = max(max_s3_cut, hits)

    print(
        f"ae23e84 setting-grid check: max_S1_streak_cut={max_s1_cut}/3 | max_S2_flat_q={max_s2_flatq}/3 "
        f"| max_S3_const_exp={max_s3_exp}/2 | max_S3_det_cut={max_s3_cut}/2"
    )
    return max_s1_cut <= 1 and max_s2_flatq <= 1 and max_s3_exp <= 1 and max_s3_cut <= 1


if __name__ == "__main__":
    spec, aux = build_spec()
    print("=== ag_task5 v3: Step 1 (MSD Carryover), Step 2 (Cog Attrition), Step 3 (Tool Weibull), Total vs 20.00 ===")
    for c in CELLS:
        print(
            f"  {c:8s}: S1={aux['s1_gold'][c]:5.2f} (dir={aux['s1_sh']['direct'][c]:5.2f}, rig={aux['s1_sh']['rigorous'][c]:5.2f}, ofs={aux['s1_sh']['ofs'][c]:5.2f}, ov={aux['s1_sh']['over'][c]:5.2f}) "
            f"| S2={aux['s2_gold'][c]:5.2f} (dir={aux['s2_sh']['direct'][c]:5.2f}, rig={aux['s2_sh']['rigorous'][c]:5.2f}, ofs={aux['s2_sh']['ofs'][c]:5.2f}, ov={aux['s2_sh']['over'][c]:5.2f}) "
            f"| S3={aux['s3_gold'][c]:5.2f} (dir={aux['s3_sh']['direct'][c]:5.2f}, rig={aux['s3_sh']['rigorous'][c]:5.2f}, ofs={aux['s3_sh']['ofs'][c]:5.2f}, ov={aux['s3_sh']['over'][c]:5.2f}) "
            f"| Tot={aux['gold_tot'][c]:5.2f} ({'REDESIGN  ' if aux['gold_tot'][c] >= THRESHOLD_RATE else 'MONITORING'})"
        )
    print("S1 fitted:", aux["s1_meta"])
    print("S2 fitted q_c:", {c: round(v, 3) for c, v in aux["s2_q"].items()}, "pooled:", round(aux["s2_q_pool"], 3))
    print("S3 fitted Weibull:", {k: round(v, 3) for k, v in aux["s3_meta"].items() if k in ("k", "eta", "r_leg", "r_dc")},
          "uncensored:", {k: round(v, 3) for k, v in aux["s3_sh_meta"].items() if k in ("ku", "etau", "lam_const", "mean_fail_u")})
    print("Falsification:", {k: {rk: round(rv, 3) for rk, rv in v.items()} for k, v in aux["fal"].items()})
    grid_ok = verify_setting_grids(aux)
    rc = corelib.run(spec)
    sys.exit(0 if (rc == 0 and grid_ok) else 1)
