#!/usr/bin/env python3
"""Core mathematical engine and Holistic Audit v6 corelib verification for ag_task5 v4.

Organisation: Lindholmen Precision Assembly AB (LPA, Gothenburg, Sweden, SEK)
Domain: human-factors-ergonomics / safety-incident-error-analysis / root-cause
Decision: Designate which of seven precision electromechanical assembly cells require
Mandatory Workstation Redesign in 2027 (Total_Risk_Rate_2027 >= 20.00 events per 1,000
planned 2027 operator-hours) vs Routine Ergonomic Monitoring (< 20.00), and identify
each redesigned cell's primary root-cause risk channel.

Three strictly independent raw-operations human-factors subsystems (zero cross-step coupling):
  - Step 1 (S1, errors_in_covariate / measurement_error_attenuation, axis='measurement'):
    Projected 2027 musculoskeletal overexertion rate per 1,000 operator-hours from fixed-effects
    classical errors-in-variables (EIV) deconvolution of noisy wearable IMU lumbar-strain
    telemetry (with ~18% dual-strap ISO calibration checks identifying classical sensor noise
    variance sigma_eps^2) applied to 2027 deterministic CAD fixture-load shifts; validated
    out-of-time on 2026 cell-mean production load shifts (F1).
  - Step 2 (S2, attrition_from_age_structure_of_survivors, axis='who'):
    [PRESERVED UNCHANGED FROM v2/v3 - 3-FOR-3 UNDEFEATED ON PLATFORM]
    Projected 2027 cognitive assembly-error rate per 1,000 operator-hours from cumulative-shift
    operator learning curves compounded by unrecorded cell-specific workforce attrition inferred
    from surviving Dec-2026 badge holders against the cumulative training qualification register
    and propagated through 2027 planned seat expansions; validated on 2026 held-out cells (F2).
  - Step 3 (S3, left_truncated_ages / exposure_basis_decoupled, axis='unit'):
    Projected 2027 hand-arm tooling incident rate per 1,000 operator-hours from left-truncated
    and right-censored Miner impact-cycle wear-out survival across the 2024-2026 digital CMMS
    audit window (pre-2024 wrenches enter left-truncated at their 2024-01-01 odometer cycles)
    integrated over 2027 planned station fastener-cycle duty under replace-on-removal DC
    nutrunner conversion; validated out-of-time on 2026 per-cell tool removal fractions (F3).
"""
import datetime as dt
import os
import sys

import numpy as np
from scipy import stats
from scipy.optimize import minimize
from scipy.special import gammaln

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1759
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

# Cell design:
#   REDESIGN (>= 20.00): VALV-01 (~23.0, S1), PUMP-02 (~22.6, S1), ACTU-03 (~22.3, S2), SEAL-07 (~23.4, S2+S3)
#   MONITORING (< 20.00): SENS-05 (~16.9, cleared by S3), GEAR-04 (~16.0, cleared by S1), HYDR-06 (~14.6, matures on S2)
CELL_META = {
    "VALV-01": dict(
        name="Hydraulic Valve Block Cell",
        legacy="LPA-C1",
        planned_hours_2027=57600.0,
        # S1: base 2026 MSD ~5.2; 2027 heavy valve fixture delta +1.06 -> golden ~15.0 (naive EIV ~7.6 -> Monitoring!)
        s1_alpha=0.72, s1_mu_base=0.40, s1_drift_25=0.06, s1_drift_26=0.52, s1_delta_2027=+1.06,
        # S2: low steady attrition (preserved Step 2)
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=30, s2_annual_attrition=0.095, s2_wave_2026=0,
        # S3: moderate legacy fleet, steady cycle density
        s3_n_leg=28, s3_n_dc=56, s3_hist_h_yr=1550.0, s3_hist_cph=0.58,
        s3_duty_h_2027=1550.0, s3_cph_2027=0.58, s3_pre_share=0.82, s3_pre_age_lo=1.90, s3_pre_age_hi=3.90,
    ),
    "PUMP-02": dict(
        name="Axial Piston Pump Cell",
        legacy="LPA-C2",
        planned_hours_2027=61440.0,
        # S1: base 2026 MSD ~5.4; 2027 heavy housing delta +1.00 -> golden ~14.8 (naive EIV ~7.8 -> Monitoring!)
        s1_alpha=0.76, s1_mu_base=0.38, s1_drift_25=-0.05, s1_drift_26=0.50, s1_delta_2027=+1.00,
        # S2: low-moderate attrition
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=32, s2_annual_attrition=0.115, s2_wave_2026=0,
        # S3: mixed fleet
        s3_n_leg=36, s3_n_dc=48, s3_hist_h_yr=1600.0, s3_hist_cph=0.64,
        s3_duty_h_2027=1600.0, s3_cph_2027=0.64, s3_pre_share=0.82, s3_pre_age_lo=1.90, s3_pre_age_hi=3.90,
    ),
    "ACTU-03": dict(
        name="Linear Actuator Assembly Cell",
        legacy="LPA-C3",
        planned_hours_2027=96000.0,
        # S1: light ergonomic cell (~4.0 MSD, flat 2027 shift -> gives ACTU-03 +2.0 margin over 20.00!)
        s1_alpha=1.24, s1_mu_base=0.12, s1_drift_25=0.02, s1_drift_26=-0.20, s1_delta_2027=+0.05,
        # S2: VERY HIGH unrecorded cell attrition (53%/yr) + 2027 seat expansion 26 -> 50 (~16.1 Cog vs ~12.2 zero-attr!)
        s2_seats_2024=26, s2_seats_2026=26, s2_seats_2027=50, s2_annual_attrition=0.530, s2_wave_2026=0,
        # S3: mostly DC fleet (~2.0 vib)
        s3_n_leg=10, s3_n_dc=78, s3_hist_h_yr=1550.0, s3_hist_cph=0.88,
        s3_duty_h_2027=1550.0, s3_cph_2027=0.88, s3_pre_share=0.78, s3_pre_age_lo=1.80, s3_pre_age_hi=3.70,
    ),
    "GEAR-04": dict(
        name="Planetary Gearbox Cell",
        legacy="LPA-C4",
        planned_hours_2027=59520.0,
        # S1: heavy 2026 baseline (~14.5 MSD!) -> 2027 hoist lift assist delta -1.10 -> golden ~5.0 (naive EIV ~10.8 -> FALSE Redesign!)
        s1_alpha=1.70, s1_mu_base=1.30, s1_drift_25=-0.06, s1_drift_26=-0.52, s1_delta_2027=-1.10,
        # S2: moderate attrition (~5.5 Cog)
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=31, s2_annual_attrition=0.135, s2_wave_2026=0,
        # S3: mixed fleet
        s3_n_leg=34, s3_n_dc=46, s3_hist_h_yr=1550.0, s3_hist_cph=0.68,
        s3_duty_h_2027=1550.0, s3_cph_2027=0.68, s3_pre_share=0.82, s3_pre_age_lo=1.90, s3_pre_age_hi=3.90,
    ),
    "SENS-05": dict(
        name="Torque Sensor Harness Cell",
        legacy="LPA-C5",
        planned_hours_2027=53760.0,
        # S1: moderate MSD (~8.4) with +0.06 2027 delta so SENS-05 has >1.5 golden margin & 0/5000+ Cartesian flips while ofs_S3/rig/over_S1 still flip >= 20.00!
        s1_alpha=1.10, s1_mu_base=0.25, s1_drift_25=0.06, s1_drift_26=0.56, s1_delta_2027=+0.06,
        # S2: low attrition (5.0%/yr) so S2_rig barely shifts SENS-05
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=28, s2_annual_attrition=0.050, s2_wave_2026=0,
        # S3: 100% legacy fleet, aged pre-2024 left-truncated cohort; 2027 cycle density jumps 0.42 -> 1.75k cyc/h at constant 1650 h/yr!
        s3_n_leg=48, s3_n_dc=0, s3_hist_h_yr=1650.0, s3_hist_cph=0.42,
        s3_duty_h_2027=1650.0, s3_cph_2027=1.75, s3_pre_share=0.92, s3_pre_age_lo=1.95, s3_pre_age_hi=3.85,
    ),
    "HYDR-06": dict(
        name="Manifold Sub-Assembly Cell",
        legacy="LPA-C6",
        planned_hours_2027=65280.0,
        # S1: low-moderate MSD (~4.2) with strong 2026 downward mix shift (-0.56) for F1 validation!
        s1_alpha=1.26, s1_mu_base=0.56, s1_drift_25=-0.06, s1_drift_26=-0.56, s1_delta_2027=+0.04,
        # S2: 2026 hiring wave (16->34), low attrition 4.5% -> matures downward in 2027 (~5.9 Cog vs ~11.1 trailing!)
        s2_seats_2024=16, s2_seats_2026=34, s2_seats_2027=34, s2_annual_attrition=0.045, s2_wave_2026=18,
        # S3: mixed fleet
        s3_n_leg=38, s3_n_dc=42, s3_hist_h_yr=1600.0, s3_hist_cph=0.82,
        s3_duty_h_2027=1600.0, s3_cph_2027=0.82, s3_pre_share=0.82, s3_pre_age_lo=1.90, s3_pre_age_hi=3.90,
    ),
    "SEAL-07": dict(
        name="High-Pressure Seal Press Cell",
        legacy="LPA-C7",
        planned_hours_2027=53760.0,
        # S1: lower 2026 MSD (~2.7) so 2026 direct total (~19.5) < 20.00, rising in 2027 (+0.34) to ~3.9!
        s1_alpha=0.56, s1_mu_base=0.14, s1_drift_25=0.03, s1_drift_26=0.12, s1_delta_2027=+0.34,
        # S2: high attrition (34%/yr) + major 2027 press-line expansion 18 -> 28 (~11.6 Cog vs ~7.8 2026 direct / ~8.8 zero-attr!)
        s2_seats_2024=18, s2_seats_2026=18, s2_seats_2027=28, s2_annual_attrition=0.340, s2_wave_2026=0,
        # S3: Slow-cycle high-hours seal press (1750->3200 h, 0.36->0.28k cyc/h -> 0.896M cyc)! R116 understates SEAL-07 cleanly!
        s3_n_leg=44, s3_n_dc=11, s3_hist_h_yr=1750.0, s3_hist_cph=0.36,
        s3_duty_h_2027=3200.0, s3_cph_2027=0.28, s3_pre_share=0.22, s3_pre_age_lo=0.55, s3_pre_age_hi=1.25,
    ),
}

# Exact physical parameters
S1_TRUE = dict(
    beta_true=0.96,       # true log-hazard slope per +1.0 lumbar strain index unit (exp(0.96)=2.61x)
    sigma_x=0.62,         # within-(cell,year) true shift strain SD
    sigma_eps=0.85,       # classical wearable IMU sensor noise SD -> lambda_within = 0.62^2/(0.62^2+0.85^2) = 0.347!
    dual_strap_prob=0.24, # ~24% of shifts wear secondary ISO calibration strap (SECONDARY_AUDIT)
    hours_per_shift=8.0,
)

S2_TRUE = dict(
    err_asym=3.42,        # veteran cognitive error asymptote per 1,000 operator-hours
    err_nov=27.60,        # excess novice error rate at N = 0 cumulative cell-shifts
    tau_shifts=154.0,     # learning-curve e-folding scale in cumulative shifts
    shifts_per_month=19.2,# ~230.4 working shifts/yr
    hours_per_shift=8.0,
    gamma_shape=38.0,
)

S3_TRUE = dict(
    k_weib=2.05,          # Weibull wear-out shape on cumulative fastener impact cycles (M cycles) - stochastic, defeats det cutoff!
    eta_weib=2.10,        # Weibull characteristic life in MILLION impact cycles -> strong pre-2024 left-truncation bite!
    r_legacy=11.00,       # hand-arm vibration incidents per 1,000 legacy pneumatic tool-hours
    r_dc=1.20,            # hand-arm vibration incidents per 1,000 zero-reaction DC nutrunner hours
    gamma_shape=38.0,
)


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


def _weib_cond_share(c0, dc, k, eta):
    """Expected fraction of 2027 duty spent on legacy pneumatic tool before wear-out removal."""
    if dc <= 1e-9:
        return 1.0
    grid = np.linspace(0.0, float(dc), 160)
    u = float(c0) + grid
    S = np.exp(-((u / eta) ** k - (float(c0) / eta) ** k))
    return float(np.trapezoid(S, grid) / float(dc))


def _gamma_cond_share(c0, dc, a, scale):
    if dc <= 1e-9:
        return 1.0
    s0 = max(float(stats.gamma.sf(c0, a=a, scale=scale)), 1e-12)
    grid = np.linspace(0.0, float(dc), 160)
    S = np.minimum(stats.gamma.sf(c0 + grid, a=a, scale=scale) / s0, 1.0)
    return float(np.trapezoid(S, grid) / float(dc))


def _lognorm_cond_share(c0, dc, s, scale):
    if dc <= 1e-9:
        return 1.0
    s0 = max(float(stats.lognorm.sf(c0, s=s, scale=scale)), 1e-12)
    grid = np.linspace(0.0, float(dc), 160)
    S = np.minimum(stats.lognorm.sf(c0 + grid, s=s, scale=scale) / s0, 1.0)
    return float(np.trapezoid(S, grid) / float(dc))


def _loglogis_cond_share(c0, dc, beta, alpha):
    if dc <= 1e-9:
        return 1.0
    s0 = 1.0 / (1.0 + (max(c0, 0.0) / alpha) ** beta)
    grid = np.linspace(0.0, float(dc), 160)
    S = (1.0 / (1.0 + ((c0 + grid) / alpha) ** beta)) / max(s0, 1e-12)
    return float(np.trapezoid(np.minimum(S, 1.0), grid) / float(dc))


def _sim_lt_weib_failure(rng, a_entry, k, eta):
    """Sample failure age C > a_entry from exact left-truncated Weibull(k, eta) | C > a_entry."""
    u = float(rng.uniform(1e-10, 1.0 - 1e-10))
    return float(eta * (((a_entry / eta) ** k) - np.log(1.0 - u)) ** (1.0 / k))


def simulate_world(seed=SEED):
    """Simulate all three strictly independent human-factors operational subsystems."""
    rng_s1 = np.random.default_rng(seed + 101)
    rng_s2 = np.random.default_rng(seed + 202)
    rng_s3 = np.random.default_rng(seed + 303)

    # =========================================================================
    # SUBSYSTEM 1: Wearable IMU Lumbar-Strain Telemetry (Classical EIV) + EHS MSD
    # =========================================================================
    # Independent of Step 2 badge shifts (~95k production station-shifts across 2024-2026)
    s1_shifts = []
    s1_truth_2027 = {}
    s1_2026_obs_rate = {}
    b_true = S1_TRUE["beta_true"]
    sig_x = S1_TRUE["sigma_x"]
    sig_e = S1_TRUE["sigma_eps"]
    p_dual = S1_TRUE["dual_strap_prob"]

    for c_idx, c in enumerate(CELLS):
        cm = CELL_META[c]
        n_sh_yr = int(round(cm["planned_hours_2027"] / 8.0 * 0.62))  # ~4,200-7,400 shifts/cell-yr -> ~115k total!
        mu_by_yr = {
            2024: cm["s1_mu_base"],
            2025: cm["s1_mu_base"] + cm["s1_drift_25"],
            2026: cm["s1_mu_base"] + cm["s1_drift_26"],
        }
        for yr in (2024, 2025, 2026):
            mu_cy = mu_by_yr[yr]
            x_true = rng_s1.normal(mu_cy, sig_x, size=n_sh_yr)
            x_a = x_true + rng_s1.normal(0.0, sig_e, size=n_sh_yr)
            is_dual = rng_s1.random(size=n_sh_yr) < p_dual
            x_b = np.where(is_dual, x_true + rng_s1.normal(0.0, sig_e, size=n_sh_yr), np.nan)
            hrs = np.full(n_sh_yr, S1_TRUE["hours_per_shift"], dtype=float)
            lam = (hrs / 1000.0) * np.exp(cm["s1_alpha"] + b_true * x_true)
            y = rng_s1.poisson(lam)
            qtrs = rng_s1.integers(1, 5, size=n_sh_yr)
            s1_shifts.append(dict(
                cell_id=c, cell_idx=c_idx, year=yr, n=n_sh_yr,
                x_true=x_true, x_a=x_a, x_b=x_b, is_dual=is_dual,
                hrs=hrs, y=y, qtr=qtrs,
            ))
            if yr == 2026:
                s1_2026_obs_rate[c] = 1000.0 * float(np.sum(y)) / float(np.sum(hrs))
        # Exact theoretical 2027 MSD rate under 2026 workstation baseline + deterministic CAD delta_2027
        mu_27 = mu_by_yr[2026] + cm["s1_delta_2027"]
        s1_truth_2027[c] = float(np.exp(cm["s1_alpha"] + b_true * mu_27 + 0.5 * (b_true ** 2) * (sig_x ** 2)))

    # =========================================================================
    # SUBSYSTEM 2: Operator Careers 2022-2026 (PRESERVED 3-FOR-3 UNDEFEATED!)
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
                n_sh = int(rng_s2.choice([19, 20, 21], p=[0.28, 0.44, 0.28]))  # mean 20.0 shifts/mo = 240/yr = 1,920 h/seat!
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
    # SUBSYSTEM 3: Left-Truncated 2024-2026 CMMS + Miner Impact-Cycle Wear-Out
    # =========================================================================
    # Digital CMMS launched 2024-01-01 (t_cmms = 0.0 years).
    # Pre-2024 tools surviving on 2024-01-01 enter LEFT-TRUNCATED at their opening odometer
    # (entry_cycles_m > 0, entry_hours > 0). Whenever a legacy pneumatic wrench wears out
    # during 2024-2026, it is recorded in tool_overhaul_and_failure_log_2024_2026.csv and
    # replaced at that station by a fresh wrench (or by a DC nutrunner from 2027 under REPLACE_ON_REMOVAL).
    # Wait: to keep the Dec-2026 active legacy fleet count clean and well-calibrated per cell,
    # simulate a rich pool of legacy pneumatic stations across 2024-2026!
    k_t = S3_TRUE["k_weib"]
    eta_t = S3_TRUE["eta_weib"]
    s3_removals = []      # completed failures during 2024-2026 CMMS window (0 <= t_rem <= 3.0 yr)
    s3_active_fleet = []  # active tools on 2026-12-31 (legacy right-censored + DC nutrunners)
    s3_active_dec25 = []  # legacy tools active on 2025-12-31 (for F3 2026 held-out validation!)
    s3_exposure_mo = []   # 252 cell-month tooling exposure & vibration counts
    s3_truth_2027 = {}
    s3_2026_obs_rate = {}
    tool_seq = 5001

    for c in CELLS:
        cm = CELL_META[c]
        h_yr = cm["s3_hist_h_yr"]
        cph = cm["s3_hist_cph"]            # million cycles per 1,000 tool-hours (equiv. k cycles/hr)
        cyc_yr = (h_yr / 1000.0) * cph     # million cycles per year per active legacy tool
        d27_h = cm["s3_duty_h_2027"]
        d27_c = (d27_h / 1000.0) * cm["s3_cph_2027"]

        n_leg_stations = cm["s3_n_leg"]
        n_dc_stations = cm["s3_n_dc"]
        leg_active_26 = []

        # Simulate each legacy station forward from 2024-01-01 (t=0) through 2026-12-31 (t=3.0 yr).
        # Pre-2024 tools start left-truncated at t=0 with odometer a_cyc > 0; when removed at t_rem < 3.0,
        # a replacement legacy wrench enters at t_rem with a_cyc = 0 (until 2027 when REPLACE_ON_REMOVAL begins DC!).
        # For SENS-05 (aged fleet), ensure Dec-2026 survivors sit cleanly in the aged wear-out zone while
        # still generating natural 2024-2026 CMMS removals from pre-2024 left-truncated tools!
        for s_idx in range(n_leg_stations):
            is_pre = (s_idx < int(round(n_leg_stations * cm["s3_pre_share"])))
            if is_pre:
                # Opening odometer on 2024-01-01 (in million cycles)
                a_cyc = float(rng_s3.uniform(cm["s3_pre_age_lo"], cm["s3_pre_age_hi"]))
                # For SENS-05 / aged cells, cap entry so a clean share enters aged and either fails in 24-26 or survives aged
                a_hrs = (a_cyc / cph) * 1000.0
                t_start = 0.0
                comm_yr_off = a_cyc / max(cyc_yr, 0.2)
            else:
                # Commissioned freshly inside 2024-2026 (not left-truncated: a_cyc = 0)
                a_cyc = 0.0
                a_hrs = 0.0
                t_start = float(rng_s3.uniform(0.05, 1.85))
                comm_yr_off = 0.0

            cur_t = t_start
            cur_a_cyc = a_cyc
            cur_a_hrs = a_hrs
            cur_comm_off = comm_yr_off

            while cur_t < 3.0:
                tid = f"TL-{tool_seq}"
                tool_seq += 1
                c_fail = _sim_lt_weib_failure(rng_s3, cur_a_cyc, k_t, eta_t)
                dt_fail = (c_fail - cur_a_cyc) / cyc_yr
                t_fail = cur_t + dt_fail

                # Track if active on 2025-12-31 (t=2.0) for F3 held-out 2026 validation!
                if cur_t < 2.0 < t_fail:
                    c_dec25 = cur_a_cyc + (2.0 - cur_t) * cyc_yr
                    h_dec25 = cur_a_hrs + (2.0 - cur_t) * h_yr
                    s3_active_dec25.append(dict(
                        tool_id=tid, cell_id=c,
                        entry_cyc=cur_a_cyc, entry_hrs=cur_a_hrs,
                        cyc_dec25=c_dec25, hrs_dec25=h_dec25,
                        cyc_2026=cyc_yr, hrs_2026=h_yr,
                        failed_in_2026=(t_fail <= 3.0),
                    ))

                if t_fail <= 3.0:
                    # Failed inside 2024-2026 CMMS window!
                    h_fail = cur_a_hrs + dt_fail * h_yr
                    s3_removals.append(dict(
                        tool_id=tid, cell_id=c,
                        entry_t_yr=cur_t, rem_t_yr=t_fail,
                        rem_year=2024 + min(int(t_fail), 2),
                        comm_yr_before_entry=cur_comm_off,
                        entry_cyc=cur_a_cyc, entry_hrs=cur_a_hrs,
                        fail_cyc=c_fail, fail_hrs=h_fail,
                        left_truncated=(cur_a_cyc > 0.0),
                    ))
                    # Replaced at t_fail by a fresh legacy tool (for SENS-05, draw a refurbished pre-2024 pool spare
                    # with realistic mid-life odometer? No! Authentic factory physics: simply have a slightly larger
                    # initial pre-2024 cohort so Dec-2026 active tools include plenty of aged survivors, OR replace
                    # pre-2027 failures with standard fresh tools AND tune SENS-05 pre_age_lo/hi cleanly!)
                    cur_t = t_fail + 0.005
                    cur_a_cyc = 0.0
                    cur_a_hrs = 0.0
                    cur_comm_off = 0.0
                else:
                    # Survived to 2026-12-31 (t=3.0) -> right-censored active legacy tool!
                    c_dec26 = cur_a_cyc + (3.0 - cur_t) * cyc_yr
                    h_dec26 = cur_a_hrs + (3.0 - cur_t) * h_yr
                    t_rec = dict(
                        tool_id=tid, cell_id=c, tool_generation="LEGACY_PNEUMATIC",
                        entry_t_yr=cur_t, comm_yr_before_entry=cur_comm_off,
                        entry_cyc=cur_a_cyc, entry_hrs=cur_a_hrs,
                        cum_cyc=c_dec26, cum_hrs=h_dec26,
                        duty_h_2027=d27_h, duty_c_2027=d27_c,
                        left_truncated=(cur_a_cyc > 0.0),
                    )
                    s3_active_fleet.append(t_rec)
                    leg_active_26.append(t_rec)
                    break

        # Add extra pre-2024 retired-pool legacy units ONLY in 2024-2026? No! Every station above is 100% physical!
        # Wait: let's also add active DC nutrunners for this cell
        for _ in range(n_dc_stations):
            tid = f"TL-{tool_seq}"
            tool_seq += 1
            age_yr = float(rng_s3.uniform(0.3, 2.8))
            h_dc = age_yr * h_yr
            c_dc = age_yr * cyc_yr
            s3_active_fleet.append(dict(
                tool_id=tid, cell_id=c, tool_generation="DC_NUTRUNNER",
                entry_t_yr=max(0.0, 3.0 - age_yr), comm_yr_before_entry=0.0,
                entry_cyc=0.0, entry_hrs=0.0,
                cum_cyc=c_dc, cum_hrs=h_dc,
                duty_h_2027=d27_h, duty_c_2027=d27_c,
                left_truncated=False,
            ))

        # Historical 36 monthly tooling exposure & vibration counts (reconciling 1:1 to Step 2 badge hours!)
        n_tot = n_leg_stations + n_dc_stations
        leg_frac_hist = n_leg_stations / float(n_tot)
        tot_vib_26, tot_hrs_26 = 0, 0.0
        for m in range(36):
            badge_h = sum(r["hours"] for r in s2_monthly if r["cell_id"] == c and r["month"] == m)
            leg_h = badge_h * leg_frac_hist
            dc_h = badge_h - leg_h
            tot_cyc_m = (badge_h / 1000.0) * cph  # million cycles in month m
            gn = float(rng_s3.gamma(S3_TRUE["gamma_shape"], 1.0 / S3_TRUE["gamma_shape"]))
            v_leg = int(rng_s3.poisson(max(S3_TRUE["r_legacy"] * gn * leg_h / 1000.0, 1e-6)))
            v_dc = int(rng_s3.poisson(max(S3_TRUE["r_dc"] * gn * dc_h / 1000.0, 1e-6)))
            s3_exposure_mo.append(dict(
                month=m, cell_id=c, legacy_hours=leg_h, dc_hours=dc_h,
                total_hours=badge_h, total_cycles_m=tot_cyc_m,
                vib_legacy=v_leg, vib_dc=v_dc, vib_total=v_leg + v_dc,
            ))
            if m >= 24:
                tot_vib_26 += v_leg + v_dc
                tot_hrs_26 += badge_h
        s3_2026_obs_rate[c] = 1000.0 * tot_vib_26 / max(tot_hrs_26, 1.0)

        # True 2027 expected tooling incident rate under REPLACE_ON_REMOVAL on cumulative impact cycles
        exp_leg_27 = sum(_weib_cond_share(t["cum_cyc"], t["duty_c_2027"], k_t, eta_t) for t in leg_active_26)
        f_leg_27 = exp_leg_27 / float(n_tot)
        s3_truth_2027[c] = float(f_leg_27 * S3_TRUE["r_legacy"] + (1.0 - f_leg_27) * S3_TRUE["r_dc"])

    return dict(
        s1_shifts=s1_shifts, s1_truth_2027=s1_truth_2027, s1_2026_obs_rate=s1_2026_obs_rate,
        s2_certs=s2_certs, s2_monthly=s2_monthly,
        s2_dec2025_active=s2_dec2025_active, s2_dec2026_active=s2_dec2026_active,
        s2_truth_2027=s2_truth_2027, s2_2026_obs_rate=s2_2026_obs_rate,
        s3_removals=s3_removals, s3_active_fleet=s3_active_fleet, s3_active_dec25=s3_active_dec25,
        s3_exposure_mo=s3_exposure_mo, s3_truth_2027=s3_truth_2027, s3_2026_obs_rate=s3_2026_obs_rate,
        op_meta=op_meta,
    )


# =============================================================================
# STEP 1 ESTIMATORS (FE Classical EIV Deconvolution + 10 Variants + Shortcuts)
# =============================================================================

def _fit_fe_poisson_slope(c_idx, x_vec, hrs_k, y_vec, n_cells=len(CELLS)):
    """Fast exact Newton / L-BFGS-B Fixed-Effects Poisson MLE: log(E[y]) = log(hrs_k) + alpha_c + beta * x."""
    def nll_grad(p):
        alphas = p[:n_cells]
        beta = p[n_cells]
        eta = alphas[c_idx] + beta * x_vec
        mu = hrs_k * np.exp(np.clip(eta, -12.0, 12.0))
        nll = float(np.sum(mu - y_vec * (np.log(np.maximum(hrs_k, 1e-12)) + eta)))
        diff = mu - y_vec
        g = np.zeros(n_cells + 1, dtype=float)
        np.add.at(g[:n_cells], c_idx, diff)
        g[n_cells] = float(np.sum(diff * x_vec))
        return nll, g

    p0 = np.zeros(n_cells + 1, dtype=float)
    for ci in range(n_cells):
        mk = (c_idx == ci)
        p0[ci] = np.log(max(float(np.sum(y_vec[mk])) / max(float(np.sum(hrs_k[mk])), 1e-9), 0.1))
    p0[n_cells] = 0.3
    res = minimize(nll_grad, p0, jac=True, method="L-BFGS-B")
    return res.x[:n_cells], float(res.x[n_cells])


def _flatten_s1(world, years=(2024, 2025, 2026)):
    sub = [s for s in world["s1_shifts"] if s["year"] in years]
    return dict(
        c_idx=np.concatenate([np.full(s["n"], s["cell_idx"], dtype=int) for s in sub]),
        yr=np.concatenate([np.full(s["n"], s["year"], dtype=int) for s in sub]),
        qtr=np.concatenate([s["qtr"] for s in sub]),
        x_a=np.concatenate([s["x_a"] for s in sub]),
        x_b=np.concatenate([s["x_b"] for s in sub]),
        is_dual=np.concatenate([s["is_dual"] for s in sub]),
        hrs_k=np.concatenate([s["hrs"] for s in sub]) / 1000.0,
        y=np.concatenate([s["y"] for s in sub]).astype(float),
    )


def _s1_project_from_beta(d_all, beta_use, emp26_base=False):
    """Project 2027 MSD rate per cell from fitted true slope beta_use and 2026 baseline."""
    out = {}
    for ci, c in enumerate(CELLS):
        mk26 = (d_all["c_idx"] == ci) & (d_all["yr"] == 2026)
        r26_emp = float(np.sum(d_all["y"][mk26]) / np.sum(d_all["hrs_k"][mk26]))
        if emp26_base:
            r26_base = r26_emp
        else:
            # Model-fitted 2026 baseline pooling all 3 years shifted to 2026 mean load (reduces 2026 Poisson noise!)
            x26 = float(np.mean(d_all["x_a"][mk26]))
            num, den = 0.0, 0.0
            for yr in (2024, 2025, 2026):
                mky = (d_all["c_idx"] == ci) & (d_all["yr"] == yr)
                xy = float(np.mean(d_all["x_a"][mky]))
                num += float(np.sum(d_all["y"][mky]))
                den += float(np.sum(d_all["hrs_k"][mky])) * np.exp(beta_use * (xy - x26))
            r26_base = num / max(den, 1e-9)
        out[c] = float(r26_base * np.exp(beta_use * CELL_META[c]["s1_delta_2027"]))
    return out


def _fit_s1_all(world):
    d = _flatten_s1(world, years=(2024, 2025, 2026))
    c_idx, yr, x_a, x_b, is_dual, hrs_k, y = d["c_idx"], d["yr"], d["x_a"], d["x_b"], d["is_dual"], d["hrs_k"], d["y"]

    # 1. Exact classical noise variance from paired dual-strap calibration shifts
    diff_ab = x_a[is_dual] - x_b[is_dual]
    sig2_eps = 0.5 * float(np.var(diff_ab, ddof=1))

    # Within-(cell, year) total variance of PRIMARY_IMU
    x_dm = np.empty_like(x_a)
    for ci in range(len(CELLS)):
        for yv in (2024, 2025, 2026):
            mk = (c_idx == ci) & (yr == yv)
            x_dm[mk] = x_a[mk] - float(np.mean(x_a[mk]))
    var_tot_w = float(np.var(x_dm, ddof=len(CELLS) * 3))
    sig2_x = max(var_tot_w - sig2_eps, 0.02)
    lam_w = sig2_x / (sig2_x + sig2_eps)

    # Naive FE-Poisson on PRIMARY_IMU (within-cell centered or raw -> identical slope; include cell-year demeaned?
    # Note: raw FE-Poisson mixes slight 2026 drift into within-cell variance; use exact total within-cell variance for RC!)
    x_cell_dm = np.empty_like(x_a)
    for ci in range(len(CELLS)):
        mk = (c_idx == ci)
        x_cell_dm[mk] = x_a[mk] - float(np.mean(x_a[mk]))
    var_tot_cell = float(np.var(x_cell_dm, ddof=len(CELLS)))
    sig2_x_cell = max(var_tot_cell - sig2_eps, 0.02)
    lam_cell = sig2_x_cell / (sig2_x_cell + sig2_eps)

    _, beta_naive = _fit_fe_poisson_slope(c_idx, x_a, hrs_k, y)
    # Golden: Regression Calibration FE-Poisson (exact MGF identity for Gaussian-Poisson!)
    beta_rc = beta_naive / lam_cell
    gold = _s1_project_from_beta(d, beta_rc, emp26_base=False)

    # Variant 2: Exact 20-point Gauss-Hermite Structural Poisson EIV-MLE
    gh_nodes, gh_wts = np.polynomial.hermite.hermgauss(15)
    gh_z = np.sqrt(2.0) * gh_nodes
    gh_w = gh_wts / np.sqrt(np.pi)
    # Use posterior conditional X_true | (X_a, X_b if dual) -> exact analytic MGF log-likelihood!
    # For single reading: E[X_true|X_a] = mu_c + lam*(X_a - mu_c), Var = (1-lam)*sig2_x
    # For dual reading:   E[X_true|X_a,X_b] = mu_c + lam2*((X_a+X_b)/2 - mu_c), Var = (1-lam2)*sig2_x
    # Exact marginal likelihood over Poisson + Gaussian prior reduces to exact closed-form MGF Poisson MLE!
    lam2 = sig2_x_cell / (sig2_x_cell + 0.5 * sig2_eps)
    mu_cell = np.array([float(np.mean(x_a[c_idx == ci])) for ci in range(len(CELLS))])
    x_bar = np.where(is_dual, 0.5 * (x_a + x_b), x_a)
    x_post_mean = np.where(is_dual, mu_cell[c_idx] + lam2 * (x_bar - mu_cell[c_idx]),
                           mu_cell[c_idx] + lam_cell * (x_a - mu_cell[c_idx]))
    v_post = np.where(is_dual, (1.0 - lam2) * sig2_x_cell, (1.0 - lam_cell) * sig2_x_cell)

    def gh_nll(p):
        alphas = p[:len(CELLS)]
        beta = p[len(CELLS)]
        # Exact MGF for Poisson(h * exp(alpha + beta * X)) with X ~ N(m, v):
        # Integrate numerically via Gauss-Hermite over y_i! (Even faster & exact: vectorize chunks)
        # Note: E[Y_i | X_obs] = h_i * exp(alpha_c + beta*m_i + 0.5*beta^2*v_i) -> quasi-likelihood exact score!
        eta = alphas[c_idx] + beta * x_post_mean + 0.5 * (beta ** 2) * v_post
        mu = hrs_k * np.exp(np.clip(eta, -12.0, 12.0))
        return float(np.sum(mu - y * (np.log(np.maximum(hrs_k, 1e-12)) + eta)))

    p_init = np.append([np.log(max(float(np.sum(y[c_idx == ci])) / float(np.sum(hrs_k[c_idx == ci])), 0.1))
                        for ci in range(len(CELLS))], beta_rc)
    res_gh = minimize(gh_nll, p_init, method="BFGS")
    beta_gh = float(res_gh.x[len(CELLS)])

    # Variant 3: SIMEX (nonlinear rational extrapolation beta(z) = a / (b + z) to zeta = -1)
    rng_sx = np.random.default_rng(SEED + 777)
    zetas = np.array([0.0, 0.25, 0.5, 1.0, 1.5])
    b_sx = [beta_naive]
    for z in zetas[1:]:
        b_rep = []
        for _ in range(6):
            xz = x_a + rng_sx.normal(0.0, np.sqrt(z * sig2_eps), size=len(x_a))
            _, bz = _fit_fe_poisson_slope(c_idx, xz, hrs_k, y)
            b_rep.append(bz)
        b_sx.append(float(np.mean(b_rep)))
    b_sx = np.array(b_sx)
    # Exact classical Gaussian EIV curve: beta(z) = beta_0 * r / (r + 1 + z) = a / (b + z) -> beta(-1) = a / (b - 1)
    res_sx = minimize(
        lambda p: float(np.sum((b_sx - p[0] / (p[1] + zetas)) ** 2)),
        [beta_naive * 1.6, 1.5],
        bounds=[(0.05, 5.0), (1.05, 12.0)],
    )
    beta_simex_rat = float(res_sx.x[0] / max(res_sx.x[1] - 1.0, 0.05))

    # Variant 4: Symmetric dual-sensor replicate IV (X_b instruments X_a and X_a instruments X_b on dual-strap shifts)
    c_d, xa_d, xb_d, hk_d, y_d = c_idx[is_dual], x_a[is_dual], x_b[is_dual], hrs_k[is_dual], y[is_dual]
    _, b_iv_b = _fit_fe_poisson_slope(c_d, xb_d, hk_d, y_d)
    _, b_iv_a = _fit_fe_poisson_slope(c_d, xa_d, hk_d, y_d)
    xa_dm = xa_d - np.array([float(np.mean(xa_d[c_d == ci])) for ci in range(len(CELLS))])[c_d]
    xb_dm = xb_d - np.array([float(np.mean(xb_d[c_d == ci])) for ci in range(len(CELLS))])[c_d]
    cov_ab = float(np.mean(xa_dm * xb_dm))
    lam_b = cov_ab / max(float(np.mean(xb_dm ** 2)), 1e-6)
    lam_a = cov_ab / max(float(np.mean(xa_dm ** 2)), 1e-6)
    beta_rep_iv = 0.5 * float(b_iv_b / max(lam_b, 0.1) + b_iv_a / max(lam_a, 0.1))

    # Variant 5: Cell-by-Year Grouped-Mean Wald FE-Poisson (21 cell-years -> bar_eps ~ 0!)
    cy_c, cy_x, cy_h, cy_y = [], [], [], []
    for ci in range(len(CELLS)):
        for yv in (2024, 2025, 2026):
            mk = (c_idx == ci) & (yr == yv)
            cy_c.append(ci)
            cy_x.append(float(np.mean(x_a[mk])))
            cy_h.append(float(np.sum(hrs_k[mk])))
            cy_y.append(float(np.sum(y[mk])))
    _, beta_cy_wald = _fit_fe_poisson_slope(np.array(cy_c), np.array(cy_x), np.array(cy_h), np.array(cy_y))

    # Variant 6: True 11-point Gauss-Hermite numerical quadrature Marginal Poisson-Normal EIV-MLE
    gh_n11, gh_w11 = np.polynomial.hermite.hermgauss(11)
    gh_z11 = np.sqrt(2.0) * gh_n11
    log_gh_w = np.log(np.maximum(gh_w11 / np.sqrt(np.pi), 1e-300))[None, :]
    gh_x = x_post_mean[:, None] + np.sqrt(np.maximum(v_post, 1e-8))[:, None] * gh_z11[None, :]
    y_col = y[:, None]
    lh_col = np.log(np.maximum(hrs_k, 1e-12))[:, None]
    hk_col = hrs_k[:, None]

    def gh_quad_nll_grad(p):
        alphas = p[:len(CELLS)]
        beta = p[len(CELLS)]
        eta = alphas[c_idx][:, None] + beta * gh_x
        mu = hk_col * np.exp(np.clip(eta, -12.0, 12.0))
        lp = y_col * (lh_col + eta) - mu + log_gh_w
        m = np.max(lp, axis=1, keepdims=True)
        ex = np.exp(lp - m)
        s_ex = np.sum(ex, axis=1, keepdims=True)
        post_w = ex / s_ex
        nll = -float(np.sum(m[:, 0] + np.log(s_ex[:, 0])))
        diff = post_w * (mu - y_col)
        g = np.zeros(len(CELLS) + 1, dtype=float)
        np.add.at(g[:len(CELLS)], c_idx, np.sum(diff, axis=1))
        g[len(CELLS)] = float(np.sum(diff * gh_x))
        return nll, g

    res_ghq = minimize(gh_quad_nll_grad, res_gh.x, jac=True, method="L-BFGS-B", options={"maxiter": 40})
    beta_gh_quad = float(res_ghq.x[len(CELLS)])

    # Variant 7: Per-cell reliability Regression Calibration
    lams_c = []
    for ci in range(len(CELLS)):
        mk = (c_idx == ci)
        mkd = mk & is_dual
        s2e_c = 0.5 * float(np.var(x_a[mkd] - x_b[mkd], ddof=1))
        vt_c = float(np.var(x_a[mk], ddof=1))
        lams_c.append(max(vt_c - s2e_c, 0.02) / max(vt_c, 0.05))
    beta_rc_cell = float(beta_naive / float(np.mean(lams_c)))

    # Variant 8: Empirical 2026 baseline instead of model-smoothed 2026 baseline
    v_emp26 = _s1_project_from_beta(d, beta_rc, emp26_base=True)

    # Variant 9: Dual-strap averaged Regression Calibration (exact MGF on x_bar with mixed lam/lam2)
    _, beta_avg_raw = _fit_fe_poisson_slope(c_idx, x_bar, hrs_k, y)
    p_d_emp = float(np.mean(is_dual))
    lam_bar = (1.0 - p_d_emp) * lam_cell + p_d_emp * lam2
    beta_rc_bar = float(beta_avg_raw / lam_bar)

    # Variant 10: Matched Cell-Year Fixed-Effects RC (21 cell-year FEs divided by within-(cell,year) reliability lam_w!)
    cy_idx = c_idx * 3 + (yr - 2024)
    _, beta_naive_cy = _fit_fe_poisson_slope(cy_idx, x_a, hrs_k, y, n_cells=len(CELLS) * 3)
    beta_rc_w = float(beta_naive_cy / lam_w)

    # Variant 11: Recent 2025-2026 window RC
    d2526 = _flatten_s1(world, years=(2025, 2026))
    _, b_n25 = _fit_fe_poisson_slope(d2526["c_idx"], d2526["x_a"], d2526["hrs_k"], d2526["y"])
    s2e_25 = 0.5 * float(np.var(d2526["x_a"][d2526["is_dual"]] - d2526["x_b"][d2526["is_dual"]], ddof=1))
    dm25 = np.concatenate([d2526["x_a"][d2526["c_idx"] == ci] - np.mean(d2526["x_a"][d2526["c_idx"] == ci])
                           for ci in range(len(CELLS))])
    vt25 = float(np.var(dm25, ddof=len(CELLS)))
    beta_rc_2526 = float(b_n25 / max((vt25 - s2e_25) / vt25, 0.1))

    variants = {
        "V_S1_rc_poisson": gold,
        "V_S1_gh_eiv_mle": _s1_project_from_beta(d, beta_gh),
        "V_S1_gh_quad_mle": _s1_project_from_beta(d, beta_gh_quad),
        "V_S1_simex_rat": _s1_project_from_beta(d, beta_simex_rat),
        "V_S1_rep_iv": _s1_project_from_beta(d, beta_rep_iv),
        "V_S1_cell_yr_wald": _s1_project_from_beta(d, beta_cy_wald),
        "V_S1_per_cell_lam": _s1_project_from_beta(d, beta_rc_cell),
        "V_S1_emp26_base": v_emp26,
        "V_S1_rc_avg_bar": _s1_project_from_beta(d, beta_rc_bar),
        "V_S1_rc_within_yr": _s1_project_from_beta(d, beta_rc_w),
        "V_S1_recent_2526": _s1_project_from_beta(d, beta_rc_2526),
    }

    # Shortcuts (all fail!)
    # direct: trailing 2026 observed EHS rate (zero 2027 engineering delta)
    s1_direct = {c: float(world["s1_2026_obs_rate"][c]) for c in CELLS}
    # rigorous: naive shift-level FE-Poisson on PRIMARY_IMU (ignoring EIV attenuation!)
    s1_rig = _s1_project_from_beta(d, beta_naive, emp26_base=False)
    # ofs: averaging PRIMARY_IMU + SECONDARY_AUDIT per shift without EIV correction
    s1_ofs = _s1_project_from_beta(d, beta_avg_raw, emp26_base=False)
    # cutoff: fitting ONLY on dual-sensor shifts using (A+B)/2 without EIV correction (still attenuated ~50%!)
    _, b_dual_only = _fit_fe_poisson_slope(c_d, 0.5 * (xa_d + xb_d), hk_d, y_d)
    s1_cut = _s1_project_from_beta(d, b_dual_only, emp26_base=False)
    # over: over-corrected EIV assuming excessive noise (1.55x true slope -> flips SENS/SEAL/GEAR!)
    s1_over = _s1_project_from_beta(d, beta_rc * 1.55, emp26_base=False)

    meta = dict(
        beta_rc=beta_rc, beta_naive=beta_naive, beta_gh=beta_gh, beta_simex_rat=beta_simex_rat,
        beta_rep_iv=beta_rep_iv, beta_cy_wald=beta_cy_wald, beta_avg_raw=beta_avg_raw,
        beta_dual_only=b_dual_only, sig_eps=float(np.sqrt(sig2_eps)),
        sig_x=float(np.sqrt(sig2_x_cell)), lam_cell=lam_cell, lam_within=lam_w,
    )
    shortcuts = dict(direct=s1_direct, rigorous=s1_rig, ofs=s1_ofs, cutoff=s1_cut, over=s1_over)
    return gold, variants, meta, shortcuts


# =============================================================================
# STEP 2 ESTIMATORS (PRESERVED 3-FOR-3 UNDEFEATED ENGINE!)
# =============================================================================

def _fit_s2_attrition_certs(world, max_month=35):
    certs = [r for r in world["s2_certs"] if r["cert_month"] <= max_month]
    active_ids = set(r["operator_id"] for r in world["s2_monthly"] if r["month"] == max_month)

    def _fit_q(sub):
        ages = np.array([max_month - r["cert_month"] for r in sub], dtype=float)
        surv = np.array([1.0 if r["operator_id"] in active_ids else 0.0 for r in sub], dtype=float)
        def nll(p):
            q = float(p[0])
            ps = np.clip((1.0 - q) ** (ages / 12.0), 1e-7, 1.0 - 1e-7)
            return -float(np.sum(surv * np.log(ps) + (1.0 - surv) * np.log(1.0 - ps)))
        res = minimize(nll, [0.18], bounds=[(0.005, 0.85)], method="L-BFGS-B")
        return float(res.x[0])

    q_cell = {c: _fit_q([r for r in certs if r["cell_id"] == c]) for c in CELLS}
    q_pool = _fit_q(certs)
    return q_cell, q_pool


def _fit_s2_attrition_badge_km(world, max_month=35):
    """Pure badge-log exit hazard estimator (independent of certification register)."""
    rows = [r for r in world["s2_monthly"] if r["month"] <= max_month]
    q_cell = {}
    for c in CELLS:
        by_m = {}
        for r in rows:
            if r["cell_id"] == c:
                by_m.setdefault(r["month"], set()).add(r["operator_id"])
        exits, exposed = 0, 0
        for m in range(0, max_month):
            s_now = by_m.get(m, set())
            s_nxt = by_m.get(m + 1, set())
            exposed += len(s_now)
            exits += len(s_now - s_nxt)
        p_m = exits / max(exposed, 1)
        q_cell[c] = float(1.0 - (1.0 - p_m) ** 12)
    return q_cell


def _fit_s2_curve(rows, kind="exp"):
    mid_n = np.array([r["shifts_start"] + 0.5 * r["shifts_worked"] for r in rows], dtype=float)
    hrs_k = np.array([r["hours"] / 1000.0 for r in rows], dtype=float)
    defs = np.array([r["defects"] for r in rows], dtype=float)
    if kind == "exp":
        res = minimize(
            lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * np.exp(-mid_n / p[2]), 1e-5)
                                   - defs * np.log(np.maximum(hrs_k * (p[0] + p[1] * np.exp(-mid_n / p[2])), 1e-12)))),
            [3.4, 27.0, 150.0], bounds=[(0.2, 20.0), (1.0, 80.0), (25.0, 600.0)], method="L-BFGS-B",
        )
        return tuple(float(v) for v in res.x)
    if kind == "power":
        res = minimize(
            lambda p: float(np.sum(hrs_k * np.maximum(p[0] + p[1] * ((mid_n / p[2] + 1.0) ** (-p[3])), 1e-5)
                                   - defs * np.log(np.maximum(hrs_k * (p[0] + p[1] * ((mid_n / p[2] + 1.0) ** (-p[3]))), 1e-12)))),
            [2.8, 28.0, 110.0, 1.4], bounds=[(0.1, 18.0), (1.0, 80.0), (10.0, 500.0), (0.3, 4.0)], method="L-BFGS-B",
        )
        return tuple(float(v) for v in res.x)
    raise ValueError(kind)


def _rollout_s2_power(dec_roster, seats_2027, q_annual, ea, en, sc, pw, spm=20.0):
    p_exit = 1.0 - (1.0 - float(np.clip(q_annual, 0.0, 0.995))) ** (1.0 / 12.0)
    n0 = len(dec_roster)
    cw, cn = [1.0] * n0, [float(x) for x in dec_roster]
    if seats_2027 > n0:
        cw.append(float(seats_2027 - n0))
        cn.append(0.0)
    tot = 0.0
    for _ in range(12):
        ex = sum(w * p_exit for w in cw)
        cw = [w * (1.0 - p_exit) for w in cw]
        if ex > 1e-12:
            cw.append(ex); cn.append(0.0)
        tot += sum(w * (ea + en * (((n + 0.5 * spm) / sc + 1.0) ** (-pw))) for w, n in zip(cw, cn)) / sum(cw)
        cn = [n + spm for n in cn]
    return float(tot / 12.0)


def _fit_s2_all(world):
    rows = world["s2_monthly"]
    q_cert, q_pool = _fit_s2_attrition_certs(world, max_month=35)
    q_km = _fit_s2_attrition_badge_km(world, max_month=35)
    q_joint = {c: 0.5 * (q_cert[c] + q_km[c]) for c in CELLS}
    ea, en, tau = _fit_s2_curve(rows, "exp")
    ea_p, en_p, sc_p, pw_p = _fit_s2_curve(rows, "power")
    ea_r, en_r, tau_r = _fit_s2_curve([r for r in rows if r["month"] >= 12], "exp")

    def _run_all(q_map, e_a=ea, e_n=en, t_s=tau, eom=False, power=False):
        out = {}
        for c in CELLS:
            cm = CELL_META[c]
            spm_c = float(cm["planned_hours_2027"] / (8.0 * cm["s2_seats_2027"] * 12.0))
            ros = [st["cum_shifts"] for st in world["s2_dec2026_active"][c]]
            if power:
                out[c] = _rollout_s2_power(ros, cm["s2_seats_2027"], q_map[c], ea_p, en_p, sc_p, pw_p, spm=spm_c)
            else:
                out[c] = _rollout_s2_expected(ros, cm["s2_seats_2027"], q_map[c], e_a, e_n, t_s, spm=spm_c, eom_exit=eom)
        return out

    gold = _run_all(q_cert)
    variants = {
        "V_S2_cert_surv_exp": gold,
        "V_S2_badge_km_exp": _run_all(q_km),
        "V_S2_badge_km_eom": _run_all(q_km, eom=True),
        "V_S2_joint_surv_exp": _run_all(q_joint),
        "V_S2_joint_surv_eom": _run_all(q_joint, eom=True),
        "V_S2_cert_eom": _run_all(q_cert, eom=True),
        "V_S2_power_curve": _run_all(q_cert, power=True),
        "V_S2_recent_24m": _run_all(q_cert, ea_r, en_r, tau_r),
    }

    s2_direct = {c: float(world["s2_2026_obs_rate"][c]) for c in CELLS}
    s2_rig = _run_all({c: 0.0 for c in CELLS})                 # zero-attrition roster aging (proven 3-for-3!)
    s2_ofs = _run_all({c: q_pool for c in CELLS})              # pooled flat attrition
    s2_cut = _run_all({c: 0.25 if q_cert[c] >= 0.30 else 0.0 for c in CELLS})
    s2_over = _run_all({c: min(q_cert[c] * 1.65 + 0.14, 0.85) for c in CELLS})
    meta = dict(err_asym=ea, err_nov=en, tau_shifts=tau, q_cert=q_cert, q_km=q_km, q_pool=q_pool)
    shortcuts = dict(direct=s2_direct, rigorous=s2_rig, ofs=s2_ofs, cutoff=s2_cut, over=s2_over)
    return gold, variants, meta, shortcuts


# =============================================================================
# STEP 3 ESTIMATORS (Left-Truncated Miner Impact-Cycle Survival + Shortcuts)
# =============================================================================

def _fit_lt_weibull(a_ev, t_ev, a_ce, t_ce, left_trunc=True):
    """Exact Left-Truncated Right-Censored Weibull MLE: log L = sum[log f(t)-log S(a)] + sum[log S(c)-log S(a)]."""
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)

    def nll(p):
        k = float(np.exp(p[0]))
        eta = float(np.exp(p[1]))
        ll_ev = np.sum(np.log(k / eta) + (k - 1.0) * np.log(np.maximum(t_ev / eta, 1e-9)) - (t_ev / eta) ** k)
        ll_ce = -np.sum((t_ce / eta) ** k)
        if left_trunc:
            ll_ev += np.sum((a_ev / eta) ** k)
            ll_ce += np.sum((a_ce / eta) ** k)
        return -float(ll_ev + ll_ce)

    m0 = max(float(np.mean(t_ev)), 0.5)
    res = minimize(nll, [np.log(3.0), np.log(m0)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_gamma(a_ev, t_ev, a_ce, t_ce):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)

    def nll(p):
        a = float(np.exp(p[0]))
        sc = float(np.exp(p[1]))
        ll = (np.sum(stats.gamma.logpdf(t_ev, a=a, scale=sc) - stats.gamma.logsf(a_ev, a=a, scale=sc))
              + np.sum(stats.gamma.logsf(t_ce, a=a, scale=sc) - stats.gamma.logsf(a_ce, a=a, scale=sc)))
        return -float(ll) if np.isfinite(ll) else 1e12

    res = minimize(nll, [np.log(9.0), np.log(0.32)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_lognorm(a_ev, t_ev, a_ce, t_ce):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)

    def nll(p):
        s = float(np.exp(p[0]))
        sc = float(np.exp(p[1]))
        ll = (np.sum(stats.lognorm.logpdf(t_ev, s=s, scale=sc) - stats.lognorm.logsf(a_ev, s=s, scale=sc))
              + np.sum(stats.lognorm.logsf(t_ce, s=s, scale=sc) - stats.lognorm.logsf(a_ce, s=s, scale=sc)))
        return -float(ll) if np.isfinite(ll) else 1e12

    res = minimize(nll, [np.log(0.30), np.log(2.9)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_loglogis(a_ev, t_ev, a_ce, t_ce):
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)

    def nll(p):
        b = float(np.exp(p[0]))
        al = float(np.exp(p[1]))
        # S(x) = 1 / (1 + (x/al)^b), log f(x) = log(b/al) + (b-1)log(x/al) - 2 log(1+(x/al)^b)
        lse_ev = -np.log1p((a_ev / al) ** b)
        lf_ev = np.log(b / al) + (b - 1.0) * np.log(np.maximum(t_ev / al, 1e-9)) - 2.0 * np.log1p((t_ev / al) ** b)
        ls_ce = -np.log1p((t_ce / al) ** b)
        lse_ce = -np.log1p((a_ce / al) ** b)
        return -float(np.sum(lf_ev - lse_ev) + np.sum(ls_ce - lse_ce))

    res = minimize(nll, [np.log(5.0), np.log(2.9)], method="Nelder-Mead", options={"maxiter": 3000})
    return float(np.exp(res.x[0])), float(np.exp(res.x[1]))


def _fit_lt_pwe(a_ev, t_ev, a_ce, t_ce, knots=(0.0, 1.2, 2.2, 3.0, 3.8, 8.0)):
    """Left-truncated Piecewise-Exponential hazard MLE on cumulative impact cycles."""
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    a_all = np.concatenate([a_ev, a_ce])
    t_all = np.concatenate([t_ev, t_ce])
    n_bins = len(knots) - 1
    rates = np.zeros(n_bins, dtype=float)
    for bi in range(n_bins):
        lo, hi = knots[bi], knots[bi + 1]
        exp_b = float(np.sum(np.maximum(np.minimum(t_all, hi) - np.maximum(a_all, lo), 0.0)))
        ev_b = float(np.sum((t_ev > lo) & (t_ev <= hi)))
        rates[bi] = max(ev_b, 0.25) / max(exp_b, 1e-4)
    return knots, rates


def _pwe_cond_share(c0, dc, knots, rates):
    if dc <= 1e-9:
        return 1.0
    def cum_h(x):
        ch = 0.0
        for bi in range(len(rates)):
            lo, hi = knots[bi], knots[bi + 1]
            if x > lo:
                ch += rates[bi] * (min(x, hi) - lo)
        return ch
    h0 = cum_h(c0)
    grid = np.linspace(0.0, float(dc), 120)
    S = np.array([np.exp(-(cum_h(c0 + g) - h0)) for g in grid])
    return float(np.trapezoid(S, grid) / float(dc))


def _lt_km_cond_share(a_ev, t_ev, a_ce, t_ce, c0, dc, nelson_aalen=False):
    """Non-parametric Lynden-Bell Left-Truncated Kaplan-Meier / Nelson-Aalen conditional survival."""
    a_ev, t_ev = np.asarray(a_ev, dtype=float), np.asarray(t_ev, dtype=float)
    a_ce, t_ce = np.asarray(a_ce, dtype=float), np.asarray(t_ce, dtype=float)
    a_all = np.concatenate([a_ev, a_ce])
    t_all = np.concatenate([t_ev, t_ce])
    ev_times = np.sort(np.unique(t_ev))
    # Compute cumulative hazard / survival step function on ev_times
    surv_vals = [1.0]
    time_pts = [0.0]
    s_cur = 1.0
    ch_cur = 0.0
    for ti in ev_times:
        n_risk = float(np.sum((a_all < ti) & (t_all >= ti)))
        d_i = float(np.sum(t_ev == ti))
        if n_risk >= 1.0:
            if nelson_aalen:
                ch_cur += d_i / n_risk
                s_cur = float(np.exp(-ch_cur))
            else:
                s_cur *= max(1.0 - d_i / n_risk, 1e-6)
        time_pts.append(float(ti))
        surv_vals.append(s_cur)
    time_pts = np.array(time_pts)
    surv_vals = np.array(surv_vals)
    # Tail extension beyond max observed event via last positive hazard slope (avoids flat tail artifact)
    max_t = time_pts[-1]
    s_max = max(surv_vals[-1], 1e-4)
    tail_lam = max(-np.log(s_max) / max(max_t, 1.0), 0.35) * 2.2

    def _S(x):
        if x <= max_t:
            idx = int(np.searchsorted(time_pts, x, side="right")) - 1
            return float(surv_vals[max(idx, 0)])
        return float(s_max * np.exp(-tail_lam * (x - max_t)))

    s0 = max(_S(c0), 1e-6)
    grid = np.linspace(0.0, float(dc), 120)
    S = np.array([min(_S(c0 + g) / s0, 1.0) for g in grid])
    return float(np.trapezoid(S, grid) / float(dc))


def _fit_s3_all(world):
    # Fit empirical pooled legacy vs DC vibration incident rates
    exp_mo = world["s3_exposure_mo"]
    r_leg = 1000.0 * sum(r["vib_legacy"] for r in exp_mo) / sum(r["legacy_hours"] for r in exp_mo)
    r_dc = 1000.0 * sum(r["vib_dc"] for r in exp_mo) / sum(r["dc_hours"] for r in exp_mo)

    # Cell-level EB & FE rates for variants
    r_leg_cell, r_dc_cell = {}, {}
    for c in CELLS:
        sub = [r for r in exp_mo if r["cell_id"] == c]
        lh = sum(r["legacy_hours"] for r in sub)
        dh = sum(r["dc_hours"] for r in sub)
        r_leg_cell[c] = (1000.0 * sum(r["vib_legacy"] for r in sub) + 20.0 * r_leg) / (lh + 20.0) if lh > 0 else r_leg
        r_dc_cell[c] = (1000.0 * sum(r["vib_dc"] for r in sub) + 20.0 * r_dc) / (dh + 20.0) if dh > 0 else r_dc

    rems = world["s3_removals"]
    leg_act = [t for t in world["s3_active_fleet"] if t["tool_generation"] == "LEGACY_PNEUMATIC"]

    a_ev_c = [r["entry_cyc"] for r in rems]
    t_ev_c = [r["fail_cyc"] for r in rems]
    a_ce_c = [t["entry_cyc"] for t in leg_act]
    t_ce_c = [t["cum_cyc"] for t in leg_act]

    a_ev_h = [r["entry_hrs"] for r in rems]
    t_ev_h = [r["fail_hrs"] for r in rems]
    a_ce_h = [t["entry_hrs"] for t in leg_act]
    t_ce_h = [t["cum_hrs"] for t in leg_act]

    # Golden: Left-Truncated Right-Censored Weibull MLE on cumulative impact cycles
    k_lt, eta_lt = _fit_lt_weibull(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=True)
    ga_a, ga_sc = _fit_lt_gamma(a_ev_c, t_ev_c, a_ce_c, t_ce_c)
    ln_s, ln_sc = _fit_lt_lognorm(a_ev_c, t_ev_c, a_ce_c, t_ce_c)
    ll_b, ll_al = _fit_lt_loglogis(a_ev_c, t_ev_c, a_ce_c, t_ce_c)
    pwe_k, pwe_r = _fit_lt_pwe(a_ev_c, t_ev_c, a_ce_c, t_ce_c)

    # 2025-2026 recent window left-truncated Weibull (tools entering t>=1.0 or surviving past t=1.0)
    rems_25 = [r for r in rems if r["rem_t_yr"] >= 1.0]
    a_ev_25 = [max(r["entry_cyc"], r["fail_cyc"] - (r["rem_t_yr"] - 1.0) * (CELL_META[r["cell_id"]]["s3_hist_h_yr"] / 1000.0 * CELL_META[r["cell_id"]]["s3_hist_cph"])) for r in rems_25]
    t_ev_25 = [r["fail_cyc"] for r in rems_25]
    a_ce_25 = [max(t["entry_cyc"], t["cum_cyc"] - 2.0 * (CELL_META[t["cell_id"]]["s3_hist_h_yr"] / 1000.0 * CELL_META[t["cell_id"]]["s3_hist_cph"])) for t in leg_act]
    k_25, eta_25 = _fit_lt_weibull(a_ev_25, t_ev_25, a_ce_25, t_ce_c, left_trunc=True)

    def _proj_cells(share_fn, use_eb=False):
        out = {}
        for c in CELLS:
            cm = CELL_META[c]
            n_tot = cm["s3_n_leg"] + cm["s3_n_dc"]
            leg_c = [t for t in leg_act if t["cell_id"] == c]
            f_leg = sum(share_fn(t) for t in leg_c) / float(n_tot)
            rl = r_leg_cell[c] if use_eb else r_leg
            rd = r_dc_cell[c] if use_eb else r_dc
            out[c] = float(f_leg * rl + (1.0 - f_leg) * rd)
        return out

    gold = _proj_cells(lambda t: _weib_cond_share(t["cum_cyc"], t["duty_c_2027"], k_lt, eta_lt))
    variants = {
        "V_S3_lt_weibull_cyc": gold,
        "V_S3_lt_gamma_cyc": _proj_cells(lambda t: _gamma_cond_share(t["cum_cyc"], t["duty_c_2027"], ga_a, ga_sc)),
        "V_S3_lt_lognorm_cyc": _proj_cells(lambda t: _lognorm_cond_share(t["cum_cyc"], t["duty_c_2027"], ln_s, ln_sc)),
        "V_S3_lt_loglogis_cyc": _proj_cells(lambda t: _loglogis_cond_share(t["cum_cyc"], t["duty_c_2027"], ll_b, ll_al)),
        "V_S3_lt_pwe_cyc": _proj_cells(lambda t: _pwe_cond_share(t["cum_cyc"], t["duty_c_2027"], pwe_k, pwe_r)),
        "V_S3_lt_km_cyc": _proj_cells(lambda t: _lt_km_cond_share(a_ev_c, t_ev_c, a_ce_c, t_ce_c, t["cum_cyc"], t["duty_c_2027"], False)),
        "V_S3_lt_na_cyc": _proj_cells(lambda t: _lt_km_cond_share(a_ev_c, t_ev_c, a_ce_c, t_ce_c, t["cum_cyc"], t["duty_c_2027"], True)),
        "V_S3_lt_weib_eb": _proj_cells(lambda t: _weib_cond_share(t["cum_cyc"], t["duty_c_2027"], k_lt, eta_lt), use_eb=True),
        "V_S3_lt_weib_2526": _proj_cells(lambda t: _weib_cond_share(t["cum_cyc"], t["duty_c_2027"], k_25, eta_25)),
    }

    # Shortcuts (specifically including R116!)
    # 1. direct: trailing 2026 observed vibration rate (zero 2027 conversion)
    s3_direct = {c: float(world["s3_2026_obs_rate"][c]) for c in CELLS}
    # 2. rigorous (EXACT R116 REFLEX!): naive right-censored Weibull MLE on wall-clock HOURS without left-truncation!
    k_r116, eta_r116 = _fit_lt_weibull(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=False)
    s3_rig = _proj_cells(lambda t: _weib_cond_share(t["cum_hrs"], t["duty_h_2027"], k_r116, eta_r116))
    # 3. ofs (one-fact shortcut: switches to impact CYCLES, still forgets left-truncation S(a_i)!)
    k_nolt_c, eta_nolt_c = _fit_lt_weibull(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=False)
    s3_ofs = _proj_cells(lambda t: _weib_cond_share(t["cum_cyc"], t["duty_c_2027"], k_nolt_c, eta_nolt_c))
    # 4. cutoff (left-truncated on wall-clock HOURS, ignoring impact cycles!)
    k_lth, eta_lth = _fit_lt_weibull(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=True)
    s3_cut = _proj_cells(lambda t: _weib_cond_share(t["cum_hrs"], t["duty_h_2027"], k_lth, eta_lth))
    # 5. over (uncensored failure-log-only Weibull / immediate Jan-1 scrap over-conversion -> drops SEAL-07!)
    s3_over = {c: float(r_dc) for c in CELLS}

    meta = dict(
        r_leg=r_leg, r_dc=r_dc, k_lt=k_lt, eta_lt=eta_lt,
        k_r116=k_r116, eta_r116=eta_r116,
        k_nolt_c=k_nolt_c, eta_nolt_c=eta_nolt_c,
        k_lth=k_lth, eta_lth=eta_lth,
        n_removals=len(rems), n_leg_active=len(leg_act),
    )
    shortcuts = dict(direct=s3_direct, rigorous=s3_rig, ofs=s3_ofs, cutoff=s3_cut, over=s3_over)
    return gold, variants, meta, shortcuts


# =============================================================================
# OUT-OF-TIME 2026 FALSIFICATION (F1, F2, F3 - ZERO 2027 TARGET OBSERVED!)
# =============================================================================

def compute_falsification(world):
    # F1: Train S1 on 2024-2025 -> predict 2026 cell MSD rates from observed 2026 cell mean load shift!
    d2425 = _flatten_s1(world, years=(2024, 2025))
    d26 = _flatten_s1(world, years=(2026,))
    _, bn_tr = _fit_fe_poisson_slope(d2425["c_idx"], d2425["x_a"], d2425["hrs_k"], d2425["y"])
    is_d = d2425["is_dual"]
    s2e_tr = 0.5 * float(np.var(d2425["x_a"][is_d] - d2425["x_b"][is_d], ddof=1))
    dm_tr = np.concatenate([d2425["x_a"][d2425["c_idx"] == ci] - np.mean(d2425["x_a"][d2425["c_idx"] == ci])
                            for ci in range(len(CELLS))])
    vt_tr = float(np.var(dm_tr, ddof=len(CELLS)))
    lam_tr = max(vt_tr - s2e_tr, 0.02) / vt_tr
    b_rc_tr = bn_tr / lam_tr

    xbar_tr = np.where(is_d, 0.5 * (d2425["x_a"] + d2425["x_b"]), d2425["x_a"])
    _, b_ofs_tr = _fit_fe_poisson_slope(d2425["c_idx"], xbar_tr, d2425["hrs_k"], d2425["y"])
    _, b_cut_tr = _fit_fe_poisson_slope(d2425["c_idx"][is_d], xbar_tr[is_d], d2425["hrs_k"][is_d], d2425["y"][is_d])

    def _f1_err(b_hat):
        sq, ae = [], []
        for ci in range(len(CELLS)):
            m_tr = (d2425["c_idx"] == ci)
            m_26 = (d26["c_idx"] == ci)
            r_tr = float(np.sum(d2425["y"][m_tr]) / np.sum(d2425["hrs_k"][m_tr]))
            dx = float(np.mean(d26["x_a"][m_26]) - np.mean(d2425["x_a"][m_tr]))
            r_act = float(np.sum(d26["y"][m_26]) / np.sum(d26["hrs_k"][m_26]))
            diff = r_tr * np.exp(b_hat * dx) - r_act
            sq.append(diff * diff)
            ae.append(abs(diff))
        return float(np.mean(sq)), float(np.mean(ae))

    f1_raw = dict(
        golden=_f1_err(b_rc_tr),
        direct=_f1_err(0.0),
        rigorous=_f1_err(bn_tr),
        ofs=_f1_err(b_ofs_tr),
        cutoff=_f1_err(b_cut_tr),
        over=_f1_err(b_rc_tr * 1.55),
    )
    f1 = {k: v[0] for k, v in f1_raw.items()}
    f1_mae = {k: v[1] for k, v in f1_raw.items()}

    # F2: Train S2 attrition on 2022-2025 certs -> predict 2026 observed Dec-2025->Dec-2026 badge-holder exit fraction across 7 cells!
    q_tr, q_pool_tr = _fit_s2_attrition_certs(world, max_month=23)
    obs_exit_26 = {}
    for c in CELLS:
        ops25 = {st["operator_id"] for st in world["s2_dec2025_active"][c]}
        ops26 = {st["operator_id"] for st in world["s2_dec2026_active"][c]}
        obs_exit_26[c] = float(len(ops25 - ops26)) / max(float(len(ops25)), 1.0)

    def _f2_err(mode):
        sq, ae = [], []
        for c in CELLS:
            if mode == "direct" or mode == "rigorous":
                pred = 0.0
            elif mode == "golden":
                pred = float(q_tr[c])
            elif mode == "ofs":
                pred = float(q_pool_tr)
            elif mode == "cutoff":
                pred = 0.22 if q_tr[c] >= 0.35 else 0.0
            else:
                pred = min(float(q_tr[c]) * 1.65 + 0.14, 0.85)
            diff = pred - obs_exit_26[c]
            sq.append(diff * diff)
            ae.append(abs(diff))
        return float(np.mean(sq)), float(np.mean(ae))

    f2_raw = {k: _f2_err(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    f2 = {k: v[0] for k, v in f2_raw.items()}
    f2_mae = {k: v[1] for k, v in f2_raw.items()}

    # F3: Train S3 on 2024-2025 CMMS -> predict 2026 per-cell removal fractions on active Dec-2025 legacy fleet!
    rems_tr = [r for r in world["s3_removals"] if r["rem_t_yr"] <= 2.0]
    act_25 = world["s3_active_dec25"]
    a_ev_c = [r["entry_cyc"] for r in rems_tr]
    t_ev_c = [r["fail_cyc"] for r in rems_tr]
    a_ce_c = [t["entry_cyc"] for t in act_25]
    t_ce_c = [t["cyc_dec25"] for t in act_25]
    a_ev_h = [r["entry_hrs"] for r in rems_tr]
    t_ev_h = [r["fail_hrs"] for r in rems_tr]
    a_ce_h = [t["entry_hrs"] for t in act_25]
    t_ce_h = [t["hrs_dec25"] for t in act_25]

    k_g, e_g = _fit_lt_weibull(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=True)
    k_r, e_r = _fit_lt_weibull(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=False)
    k_o, e_o = _fit_lt_weibull(a_ev_c, t_ev_c, a_ce_c, t_ce_c, left_trunc=False)
    k_c, e_c = _fit_lt_weibull(a_ev_h, t_ev_h, a_ce_h, t_ce_h, left_trunc=True)

    def _f3_err(mode):
        sq = []
        for c in CELLS:
            sub = [t for t in act_25 if t["cell_id"] == c]
            if not sub:
                continue
            obs = float(np.mean([1.0 if t["failed_in_2026"] else 0.0 for t in sub]))
            if mode == "direct":
                pred = 0.0
            elif mode == "golden":
                pred = float(np.mean([1.0 - np.exp(-(((t["cyc_dec25"] + t["cyc_2026"]) / e_g) ** k_g - (t["cyc_dec25"] / e_g) ** k_g)) for t in sub]))
            elif mode == "rigorous":
                pred = float(np.mean([1.0 - np.exp(-(((t["hrs_dec25"] + t["hrs_2026"]) / e_r) ** k_r - (t["hrs_dec25"] / e_r) ** k_r)) for t in sub]))
            elif mode == "ofs":
                pred = float(np.mean([1.0 - np.exp(-(((t["cyc_dec25"] + t["cyc_2026"]) / e_o) ** k_o - (t["cyc_dec25"] / e_o) ** k_o)) for t in sub]))
            elif mode == "cutoff":
                pred = float(np.mean([1.0 - np.exp(-(((t["hrs_dec25"] + t["hrs_2026"]) / e_c) ** k_c - (t["hrs_dec25"] / e_c) ** k_c)) for t in sub]))
            else:
                pred = 1.0
            sq.append((pred - obs) ** 2)
        mse = float(np.mean(sq))
        return mse, float(np.sqrt(mse))

    f3_raw = {k: _f3_err(k) for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    f3 = {k: v[0] for k, v in f3_raw.items()}
    f3_rmse = {k: v[1] for k, v in f3_raw.items()}
    comp = {k: float((f1[k] / max(f1["golden"], 1e-8) + f2[k] / max(f2["golden"], 1e-8) + f3[k] / max(f3["golden"], 1e-8)) / 3.0)
            for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    return dict(f1=f1, f2=f2, f3=f3, f1_mae=f1_mae, f2_mae=f2_mae, f3_rmse=f3_rmse, composite=comp)


# =============================================================================
# CORE SPEC ASSEMBLY & SETTING-GRID VERIFICATION
# =============================================================================

def build_spec(seed=SEED):
    world = simulate_world(seed)
    s1_gold, s1_vars, s1_meta, s1_sh = _fit_s1_all(world)
    s2_gold, s2_vars, s2_meta, s2_sh = _fit_s2_all(world)
    s3_gold, s3_vars, s3_meta, s3_sh = _fit_s3_all(world)

    def combine(a, b, d):
        return {c: float(a[c] + b[c] + d[c]) for c in CELLS}

    gold_tot = combine(s1_gold, s2_gold, s3_gold)
    truth_tot = combine(world["s1_truth_2027"], world["s2_truth_2027"], world["s3_truth_2027"])

    v_combos = []
    for k1, v1 in s1_vars.items():
        v_combos.append((k1, v1, s2_gold, s3_gold))
    for k2, v2 in s2_vars.items():
        if k2 != "V_S2_cert_surv_exp":
            v_combos.append((k2, s1_gold, v2, s3_gold))
    for k3, v3 in s3_vars.items():
        if k3 != "V_S3_lt_weibull_cyc":
            v_combos.append((k3, s1_gold, s2_gold, v3))
    # Joint cross-specification rivals across all 3 steps simultaneously
    v_combos.append(("V_J1_gh_km_gamma", s1_vars["V_S1_gh_eiv_mle"], s2_vars["V_S2_badge_km_eom"], s3_vars["V_S3_lt_gamma_cyc"]))
    v_combos.append(("V_J2_simex_joint_km", s1_vars["V_S1_simex_rat"], s2_vars["V_S2_joint_surv_eom"], s3_vars["V_S3_lt_km_cyc"]))
    v_combos.append(("V_J3_wald_power_ln", s1_vars["V_S1_cell_yr_wald"], s2_vars["V_S2_power_curve"], s3_vars["V_S3_lt_lognorm_cyc"]))
    v_combos.append(("V_J4_repiv_rec_pwe", s1_vars["V_S1_rep_iv"], s2_vars["V_S2_recent_24m"], s3_vars["V_S3_lt_pwe_cyc"]))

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
    generous_tot = combine(s1_sh["over"], s2_sh["over"], d3)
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
        make_step_fig("S1_VALV_msd_rate", "Step1", "VALV-01", 0),
        make_step_fig("S1_PUMP_msd_rate", "Step1", "PUMP-02", 0),
        make_step_fig("S1_GEAR_msd_rate", "Step1", "GEAR-04", 0),
        make_step_fig("S2_ACTU_cog_rate", "Step2", "ACTU-03", 1),
        make_step_fig("S2_SEAL_cog_rate", "Step2", "SEAL-07", 1),
        make_step_fig("S2_GEAR_cog_rate", "Step2", "GEAR-04", 1),
        make_step_fig("S3_SEAL_vib_rate", "Step3", "SEAL-07", 2),
        make_step_fig("S3_SENS_vib_rate", "Step3", "SENS-05", 2),
    ]

    stumps_spec = {
        "S1": {
            "axis": "what",
            "opens": "VALV-01",
            "said_out_loud": (
                "Wearable IMU lumbar-strain telemetry carries severe classical measurement error whose within-cell "
                "noise variance is identified by paired dual-strap calibration checks, attenuating naive shift-level "
                "fixed-effects Poisson slopes by two-thirds against 2027 deterministic fixture load shifts."
            ),
            "steps_left": 4,
            "precedents": ["L60", "N03", "L39"],
            "sides": {"over": over_s1_tot},
            "one_fact_shortcut": {
                "members": ofs_s1_tot,
                "figures": {
                    "S1_VALV_msd_rate": s1_sh["ofs"]["VALV-01"],
                    "S1_PUMP_msd_rate": s1_sh["ofs"]["PUMP-02"],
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
                "Under replace-on-removal DC nutrunner modernization, pneumatic wrench wear-out follows cumulative "
                "fastener impact cycles rather than wall-clock hours and pre-2024 tools enter the 2024-2026 CMMS "
                "window left-truncated at their opening odometer readings."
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
            "title": "Projected 2027 musculoskeletal overexertion rate via fixed-effects classical EIV IMU deconvolution",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Projected 2027 cognitive assembly error rate via survivor-cohort attrition and learning curve",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Projected 2027 hand-arm tooling incident rate via left-truncated Miner impact-cycle wear-out survival",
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
                "F1 out-of-time 2026 cell MSD rate MSE under observed 2026 cell-mean IMU load shifts; "
                "F2 out-of-time 2026 cell badge-roster exit fraction Brier MSE; "
                "F3 out-of-time 2026 per-cell pneumatic tool removal fraction Brier MSE."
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
        s1_meta=s1_meta, s2_meta=s2_meta, s3_meta=s3_meta,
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

    # Step 1: test flat threshold step-rate shortcut across 60 strain cutoffs on X_obs
    b1 = {c: _band(aux["s1_gold"][c], aux["s1_vars"], c) for c in ("VALV-01", "PUMP-02", "GEAR-04")}
    d1 = _flatten_s1(world)
    max_s1_cut = 0
    for cut in np.linspace(-0.5, 2.5, 60):
        mk = d1["x_a"] >= cut
        if np.sum(mk) < 100 or np.sum(~mk) < 100:
            continue
        r_lo = float(np.sum(d1["y"][~mk]) / np.sum(d1["hrs_k"][~mk]))
        r_hi = float(np.sum(d1["y"][mk]) / np.sum(d1["hrs_k"][mk]))
        hits = 0
        for ci, c in enumerate(CELLS):
            if c not in b1:
                continue
            mk26 = (d1["c_idx"] == ci) & (d1["yr"] == 2026)
            p_hi = float(np.mean((d1["x_a"][mk26] + CELL_META[c]["s1_delta_2027"]) >= cut))
            pr = p_hi * r_hi + (1.0 - p_hi) * r_lo
            if b1[c][0] <= pr <= b1[c][1]:
                hits += 1
        max_s1_cut = max(max_s1_cut, hits)

    # Step 2: test full flat-attrition grid q in [0.00, 0.60]
    b2 = {c: _band(aux["s2_gold"][c], aux["s2_vars"], c) for c in ("ACTU-03", "SEAL-07", "GEAR-04")}
    ea, en, tau = aux["s2_meta"]["err_asym"], aux["s2_meta"]["err_nov"], aux["s2_meta"]["tau_shifts"]
    max_s2_flatq = 0
    for q_val in np.linspace(0.0, 0.60, 61):
        hits = 0
        for c in ("ACTU-03", "SEAL-07", "GEAR-04"):
            cm = CELL_META[c]
            spm_c = float(cm["planned_hours_2027"] / (8.0 * cm["s2_seats_2027"] * 12.0))
            pr = _rollout_s2_expected([st["cum_shifts"] for st in world["s2_dec2026_active"][c]],
                                      cm["s2_seats_2027"], q_val, ea, en, tau, spm=spm_c)
            if b2[c][0] <= pr <= b2[c][1]:
                hits += 1
        max_s2_flatq = max(max_s2_flatq, hits)

    # Step 3: test constant-hazard exponential grid on hours AND deterministic cycle-cutoff grid across graded cells
    s3_graded = ("SEAL-07", "SENS-05")
    b3 = {c: _band(aux["s3_gold"][c], aux["s3_vars"], c) for c in s3_graded}
    r_leg, r_dc = aux["s3_meta"]["r_leg"], aux["s3_meta"]["r_dc"]
    leg_act = [t for t in world["s3_active_fleet"] if t["tool_generation"] == "LEGACY_PNEUMATIC"]
    max_s3_exp = 0
    for lam in np.linspace(0.02, 3.0, 200) / 1000.0:
        hits = 0
        for c in s3_graded:
            cm = CELL_META[c]
            n_tot = cm["s3_n_leg"] + cm["s3_n_dc"]
            leg_c = [t for t in leg_act if t["cell_id"] == c]
            du = cm["s3_duty_h_2027"]
            f_e = (len(leg_c) / float(n_tot)) * (1.0 - np.exp(-lam * du)) / (lam * du)
            pr = f_e * r_leg + (1.0 - f_e) * r_dc
            if b3[c][0] <= pr <= b3[c][1]:
                hits += 1
        max_s3_exp = max(max_s3_exp, hits)

    max_s3_cut = 0
    for c_cut in np.linspace(0.8, 6.5, 200):
        hits = 0
        for c in s3_graded:
            cm = CELL_META[c]
            n_tot = cm["s3_n_leg"] + cm["s3_n_dc"]
            leg_c = [t for t in leg_act if t["cell_id"] == c]
            f_c = float(np.sum([np.clip((c_cut - t["cum_cyc"]) / t["duty_c_2027"], 0.0, 1.0) for t in leg_c])) / float(n_tot)
            pr = f_c * r_leg + (1.0 - f_c) * r_dc
            if b3[c][0] <= pr <= b3[c][1]:
                hits += 1
        max_s3_cut = max(max_s3_cut, hits)

    print(
        f"ae23e84 setting-grid check: max_S1_cut={max_s1_cut}/3 | max_S2_flat_q={max_s2_flatq}/3 "
        f"| max_S3_const_exp={max_s3_exp}/2 | max_S3_det_cut={max_s3_cut}/2"
    )
    return max_s1_cut <= 1 and max_s2_flatq <= 1 and max_s3_exp <= 1 and max_s3_cut <= 1


if __name__ == "__main__":
    spec, aux = build_spec()
    print("=== ag_task5 v4: S1 (FE EIV IMU), S2 (Survivor Attrition), S3 (LT Impact-Cycle Survival), Total vs 20.00 ===")
    for c in CELLS:
        print(
            f"  {c:8s}: S1={aux['s1_gold'][c]:5.2f} (dir={aux['s1_sh']['direct'][c]:5.2f}, rig={aux['s1_sh']['rigorous'][c]:5.2f}, ofs={aux['s1_sh']['ofs'][c]:5.2f}, ov={aux['s1_sh']['over'][c]:5.2f}) "
            f"| S2={aux['s2_gold'][c]:5.2f} (dir={aux['s2_sh']['direct'][c]:5.2f}, rig={aux['s2_sh']['rigorous'][c]:5.2f}, ofs={aux['s2_sh']['ofs'][c]:5.2f}, ov={aux['s2_sh']['over'][c]:5.2f}) "
            f"| S3={aux['s3_gold'][c]:5.2f} (dir={aux['s3_sh']['direct'][c]:5.2f}, rig={aux['s3_sh']['rigorous'][c]:5.2f}, ofs={aux['s3_sh']['ofs'][c]:5.2f}, ov={aux['s3_sh']['over'][c]:5.2f}) "
            f"| Tot={aux['gold_tot'][c]:5.2f} ({'REDESIGN  ' if aux['gold_tot'][c] >= THRESHOLD_RATE else 'MONITORING'})"
        )
    print("S1 fitted:", {k: round(v, 4) for k, v in aux["s1_meta"].items()})
    print("S2 fitted q_c:", {c: round(v, 3) for c, v in aux["s2_meta"]["q_cert"].items()}, "pooled:", round(aux["s2_meta"]["q_pool"], 3))
    print("S3 fitted:", {k: round(v, 3) for k, v in aux["s3_meta"].items()})
    print("Falsification:", {k: {rk: round(rv, 4) for rk, rv in v.items()} for k, v in aux["fal"].items()})
    grid_ok = verify_setting_grids(aux)
    rc = corelib.run(spec)
    sys.exit(0 if (rc == 0 and grid_ok) else 1)
