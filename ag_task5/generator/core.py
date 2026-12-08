#!/usr/bin/env python3
"""Core mathematical engine and Holistic Audit v6 corelib verification for ag_task5 v2.

Organisation: Lindholmen Precision Assembly AB (LPA, Gothenburg, Sweden, SEK)
Domain: human-factors-ergonomics / safety-incident-error-analysis / root-cause
Decision: Designate which of seven precision electromechanical assembly cells require
Mandatory Workstation Redesign in 2027 (Total_Risk_Rate_2027 >= 20.00 events per 1,000
planned 2027 operator-hours) vs Routine Ergonomic Monitoring (< 20.00).

Three strictly independent raw-operations human-factors subsystems (zero cross-step coupling):
  - Step 1 (S1, exposure_seen_only_in_linked_record): Projected 2027 musculoskeletal
    overexertion rate per 1,000 operator-hours from linked MES work-order executions,
    part SKU CAD geometry, operator anthropometry, EHS incident logs, and the 2027
    work-allocation & workstation-fixture schedule (convex individual operator-to-SKU
    overhead torque exposure); validated on out-of-time 2026 cell-quarter MSD rates (F1).
  - Step 2 (S2, attrition_from_age_structure_of_survivors): Projected 2027 cognitive
    assembly-error rate per 1,000 operator-hours from badge shift-attendance logs,
    cumulative training certification registers, QA assembly defect logs, and the 2027
    cell staffing plan (cell-specific unrecorded attrition estimated from survivor
    cohort age structure driving an exponential operator learning curve); validated on
    out-of-time 2026 cell QA error rates (F2).
  - Step 3 (S3, scheduled_completion_slippage): Projected 2027 hand-arm tooling and
    vibration incident rate per 1,000 operator-hours from historical tooling retrofit
    commissioning logs, cell tooling exposure logs, vibration incident logs, and the
    approved 2027 capital ergonomics plan (commissioning slippage driven by electrical
    interlock and PLC revalidation step counts); validated on out-of-time 2026
    retrofit commissioning slippage and cell vibration rates (F3).
"""
import os
import sys
import numpy as np
from scipy.optimize import linprog, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1547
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

# Authentic Swedish electromechanical assembly cells (legacy Q1-2024 codes LPA-C1..LPA-C7, never -R1!)
CELL_META = {
    "VALV-01": dict(
        name="Hydraulic Valve Block Cell",
        legacy="LPA-C1",
        planned_hours_2027=52800.0,
        # S1: 2024-2026 balanced; 2027 +8 cm gantry lift on mid-heavy SKUs + short-op assortative pairing
        # stays 100% inside historical 2024-2026 overhang support (zero extrapolation!)
        s1_2026_profile="balanced",
        s1_2027_profile="assortative_high",
        fixture_offset_2027_cm=8.0,
        # S2: steady low-moderate attrition
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=30,
        s2_annual_attrition=0.095, s2_wave_2026=0,
        # S3: steady partial legacy
        s3_legacy_2026=0.45, s3_legacy_2027_fixed=0.45, s3_retrofit_2027=None,
    ),
    "PUMP-02": dict(
        name="Axial Piston Pump Cell",
        legacy="LPA-C2",
        planned_hours_2027=56320.0,
        # S1: 2024-2026 balanced; 2027 strong assortative short-op x high-mount heavy SKU pairing (mean H - mean S <= 1 cm!)
        s1_2026_profile="balanced",
        s1_2027_profile="assortative_extreme",
        fixture_offset_2027_cm=0.0,
        # S2: steady low-moderate attrition
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=32,
        s2_annual_attrition=0.115, s2_wave_2026=0,
        # S3: steady partial legacy
        s3_legacy_2026=0.42, s3_legacy_2027_fixed=0.42, s3_retrofit_2027=None,
    ),
    "ACTU-03": dict(
        name="Linear Actuator Assembly Cell",
        legacy="LPA-C3",
        planned_hours_2027=73920.0,
        # S1: low-overhead neutral bench work (keeps S1+S3 ~ 7.5 so S2 opens ACTU-03 cleanly!)
        s1_2026_profile="low_neutral",
        s1_2027_profile="low_neutral",
        fixture_offset_2027_cm=0.0,
        # S2: VERY HIGH unrecorded cell attrition (51%/yr) + 2027 headcount expansion (26 -> 42 seats!)
        s2_seats_2024=26, s2_seats_2026=26, s2_seats_2027=42,
        s2_annual_attrition=0.51, s2_wave_2026=0,
        # S3: steady low-partial legacy (0.25 -> ~3.2/1k)
        s3_legacy_2026=0.25, s3_legacy_2027_fixed=0.25, s3_retrofit_2027=None,
    ),
    "GEAR-04": dict(
        name="Planetary Gearbox Cell",
        legacy="LPA-C4",
        planned_hours_2027=54560.0,
        # S1: 2024-2026 HIGH overhead MSD (~12.4); 2027 -11 cm lowered hydraulic jig drops MSD to ~6.5
        # while cell-average overhang hits ~0 (under-predicting GEAR-04 -> ofs_S1 keeps 0% of Step 1!)
        s1_2026_profile="high_overhead",
        s1_2027_profile="high_overhead",
        fixture_offset_2027_cm=-11.0,
        # S2: moderate steady attrition
        s2_seats_2024=30, s2_seats_2026=30, s2_seats_2027=31,
        s2_annual_attrition=0.145, s2_wave_2026=0,
        # S3: steady partial legacy (0.36 -> ~4.0/1k, giving GEAR-04 -1.7 clearance below 20.00!)
        s3_legacy_2026=0.36, s3_legacy_2027_fixed=0.36, s3_retrofit_2027=None,
    ),
    "SENS-05": dict(
        name="Torque Sensor Harness Cell",
        legacy="LPA-C5",
        planned_hours_2027=49280.0,
        # S1: tall operators (150-158 cm) on MOD_TALL_LIGHT + moderate overhead (~7.4 MSD, traps over_S1!)
        s1_2026_profile="tall_ops_mod_mount",
        s1_2027_profile="tall_ops_mod_mount",
        fixture_offset_2027_cm=0.0,
        # S2: steady moderate-high attrition (~31%/yr -> Cog ~ 9.1)
        s2_seats_2024=28, s2_seats_2026=28, s2_seats_2027=28,
        s2_annual_attrition=0.31, s2_wave_2026=0,
        # S3: 100% legacy in 2026, APPROVED DC_NUTRUNNER_LINE retrofit on 2027-02-01 with interlock=NO, plc=0 (~0.54 mo slip!)
        s3_legacy_2026=1.00,
        s3_legacy_2027_fixed=None,
        s3_retrofit_2027=dict(
            project_id="CAP-2027-014",
            work_type="DC_NUTRUNNER_LINE",
            interlock=0,
            plc_steps=0,
            vendor_tier="TIER_1",
            capex_ksek=1180,
            planned_doy=32,  # 2027-02-01
            planned_date="2027-02-01",
        ),
    ),
    "HYDR-06": dict(
        name="Manifold Sub-Assembly Cell",
        legacy="LPA-C6",
        planned_hours_2027=59840.0,
        # S1: steady moderate overhead
        s1_2026_profile="moderate_steady",
        s1_2027_profile="moderate_steady",
        fixture_offset_2027_cm=0.0,
        # S2: big Q1-Q2 2026 expansion hiring wave (16 -> 34 seats!) caused HIGH 2026 error (~12.5)
        # AND exposes direct/cutoff in F2! Low attrition (4.5%/yr) + flat 2027 -> matures to ~5.6 in 2027!
        s2_seats_2024=16, s2_seats_2026=34, s2_seats_2027=34,
        s2_annual_attrition=0.045, s2_wave_2026=18,
        # S3: steady legacy share 0.54 (~5.3/1k)
        s3_legacy_2026=0.54, s3_legacy_2027_fixed=0.54, s3_retrofit_2027=None,
    ),
    "SEAL-07": dict(
        name="High-Pressure Seal Press Cell",
        legacy="LPA-C7",
        planned_hours_2027=51040.0,
        # S1: steady moderate overhead (~6.7/1k -> S1+S2 ~ 14.0 so S3 opens SEAL-07 cleanly to ~21.8!)
        s1_2026_profile="moderate_steady",
        s1_2027_profile="moderate_steady",
        fixture_offset_2027_cm=0.0,
        # S2: steady moderate-high attrition (~29.5%/yr -> Cog ~ 7.3/1k)
        s2_seats_2024=29, s2_seats_2026=29, s2_seats_2027=29,
        s2_annual_attrition=0.295, s2_wave_2026=0,
        # S3: 100% legacy in 2026, APPROVED DC_NUTRUNNER_LINE retrofit on 2027-02-15 with interlock=YES, plc=5 (~8.9 mo slip!)
        s3_legacy_2026=1.00,
        s3_legacy_2027_fixed=None,
        s3_retrofit_2027=dict(
            project_id="CAP-2027-019",
            work_type="DC_NUTRUNNER_LINE",
            interlock=1,
            plc_steps=5,
            vendor_tier="TIER_1",
            capex_ksek=2640,
            planned_doy=46,  # 2027-02-15
            planned_date="2027-02-15",
        ),
    ),
}

# Realistic non-round human-factors operational physics parameters
S1_TRUE = dict(
    beta_0=2.76,         # neutral-posture base MSD rate per 1,000 operator-hours
    beta_m=0.84,         # mild neutral-posture lifting mass load slope
    beta_t=0.194,        # convex overhead torque slope ((ovh_cm/10)^2 * mass_kg * reach_cm/35 * cadence/4)
    gamma_shape=24.0,    # realistic cell-month overdispersion (CV ~ 20%)
)

S2_TRUE = dict(
    err_asym=3.36,       # veteran cognitive error asymptote per 1,000 operator-hours
    err_nov=25.40,       # excess novice error rate at N = 0 cumulative cell-shifts
    tau_shifts=152.0,    # learning-curve e-folding scale in cumulative shifts (~8.3 months full-time)
    shifts_per_month=18.333333,  # 220 Swedish working shifts / 12 months
    hours_per_shift=8.0,
    gamma_shape=26.0,    # realistic monthly overdispersion
)

S3_TRUE = dict(
    r_legacy=8.72,       # hand-arm vibration / torque-reaction incidents per 1,000 legacy pneumatic hours
    r_dc=1.38,           # incidents per 1,000 zero-reaction DC nutrunner hours
    slip_no_base=0.54,   # months slip when electrical_interlock == NO
    slip_no_plc=0.07,    # mild plc step increment when no interlock
    slip_yes_base=1.68,  # base months slip when electrical_interlock == YES
    slip_yes_plc=1.45,   # steep commissioning queue delay per PLC revalidation step under safety interlock
    slip_log_sig=0.145,  # realistic project slippage dispersion (CV ~ 14.6%, zero r >= 0.99!)
    gamma_shape=28.0,
)


def _l1_linprog(X, y, w=None, nonneg=False):
    """Exact weighted L1 / LAD regression via scipy.optimize.linprog (HiGHS)."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n, p = X.shape
    wt = np.ones(n) if w is None else np.asarray(w, dtype=float)
    wt = wt / np.mean(wt)
    # Variables: [beta (p), u_pos (n), u_neg (n)]
    c = np.concatenate([np.zeros(p), wt, wt])
    A_eq = np.hstack([X, np.eye(n), -np.eye(n)])
    b_eq = y
    bounds = ([(0.0, None)] * p if nonneg else [(None, None)] * p) + [(0.0, None)] * (2 * n)
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not res.success:
        # fallback OLS
        coef, *_ = np.linalg.lstsq(X * np.sqrt(wt)[:, None], y * np.sqrt(wt), rcond=None)
        return np.maximum(coef, 0.0) if nonneg else coef
    return res.x[:p]


def _huber_irls(X, y, w=None, delta=1.345, nonneg=False, n_iter=30):
    """Weighted Huber IRLS regression."""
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
                beta,
                bounds=[(0.0, None)] * p,
                method="L-BFGS-B",
            )
            beta = res.x
        else:
            s2 = np.sqrt(np.maximum(eff_w, 1e-9))
            beta, *_ = np.linalg.lstsq(X * s2[:, None], y * s2, rcond=None)
    return beta


def simulate_world(seed=SEED):
    """Simulate all three strictly independent human-factors operational subsystems."""
    rng = np.random.default_rng(seed)

    # =========================================================================
    # SHARED CONSISTENT OPERATOR ROSTER (2022-2027) FOR RELATIONAL INTEGRITY
    # (Steps 1, 2, 3 still remain 100% mathematically independent in estimation!)
    # =========================================================================
    # Build SKUs first (42 realistic precision electromechanical SKUs)
    skus = []
    # Mix of four authentic electromechanical product families (internal _arch tag never exported!)
    sku_archetypes = [
        # (count, _arch, family, mass_lo, mass_hi, mh_lo, mh_hi, reach_lo, reach_hi, uph_lo, uph_hi)
        (10, "LOW_BENCH_SUB",  "CARTRIDGE_VALVE",      2.2,  4.8, 114.0, 127.0, 24.0, 32.0, 4.6, 6.2),
        (10, "MID_HOUSING",    "MANIFOLD_HOUSING",     4.2,  7.4, 130.0, 142.0, 30.0, 38.0, 3.8, 5.0),
        (10, "MOD_TALL_LIGHT", "SENSOR_BRACKET",       3.0,  5.2, 146.0, 154.0, 32.0, 39.0, 4.2, 5.4),
        (12, "HEAVY_OVERHEAD", "PRESS_ACTUATOR_BLOCK", 8.2, 12.6, 155.0, 169.0, 39.0, 49.0, 3.4, 4.4),
    ]
    sku_nums = [101 + i for i in range(42)]
    np.random.default_rng(seed + 99).shuffle(sku_nums)
    pos_sku = 0
    for cnt, arch, fam, m0, m1, h0, h1, r0, r1, u0, u1 in sku_archetypes:
        for _ in range(cnt):
            skus.append(dict(
                part_sku=f"SKU-{sku_nums[pos_sku]}",
                _arch=arch,
                product_family=fam,
                part_mass_kg=round(float(rng.uniform(m0, m1)), 2),
                mount_height_cm=round(float(rng.uniform(h0, h1)), 1),
                reach_depth_cm=round(float(rng.uniform(r0, r1)), 1),
                units_per_hour=round(float(rng.uniform(u0, u1)), 2),
                fastener_count=int(rng.integers(6, 26)),
            ))
            pos_sku += 1

    skus.sort(key=lambda s: s["part_sku"])
    sku_by_fam = {arch: [s for s in skus if s["_arch"] == arch]
                  for arch in ["LOW_BENCH_SUB", "MID_HOUSING", "MOD_TALL_LIGHT", "HEAVY_OVERHEAD"]}
    sku_map = {s["part_sku"]: s for s in skus}

    # =========================================================================
    # SUBSYSTEM 2: Badge Shift Attendance + Training Certification + QA Defects
    # (Simulate operator careers 2022-2026 first so operator IDs are 100% consistent!)
    # =========================================================================
    # Monthly simulation over m = -24 .. 35 (Jan 2022 .. Dec 2026):
    #   m = -24..-1 : 2022-2023 pre-history (recorded in training_qualification_register_2026.csv!)
    #   m = 0..35   : Jan 2024 .. Dec 2026 (observed in badge_shift_attendance_log_2024_2026.csv & QA defect log!)
    s2_certs = []      # all operators ever certified 2022-2026 on a cell
    s2_monthly = []    # observed operator-month rows for m = 0..35
    s2_dec2026_active = {c: [] for c in CELLS}
    s2_dec2025_active = {c: [] for c in CELLS}
    s2_truth_2027 = {}
    s2_2026_obs_rate = {}
    s2_2025_obs_rate = {}
    all_operators = {}  # operator_id -> anthropometry dict (shared consistently with Step 1!)

    op_counter = 1001

    def _new_operator(cell, cert_m, stature_bias=0.0):
        nonlocal op_counter
        oid = f"OP-{op_counter}"
        op_counter += 1
        # Authentic Swedish adult anthropometry (male/female mixture ~161-189 cm)
        stature = float(np.clip(rng.normal(173.4 + stature_bias, 8.6), 153.0, 196.0))
        shoulder = float(np.clip(0.818 * stature + rng.normal(0.0, 1.35), 124.5, 162.5))
        elbow = float(np.clip(0.625 * stature + rng.normal(0.0, 1.15), 95.0, 125.0))
        reach = float(np.clip(0.442 * stature + rng.normal(0.0, 1.8), 64.0, 90.0))
        cert_yr = 2024 + (cert_m // 12)
        hire_yr = max(2016, cert_yr - int(rng.choice([0, 0, 1, 2], p=[0.45, 0.25, 0.20, 0.10])))
        rec = dict(
            operator_id=oid,
            cell_id=cell,
            hire_year=hire_yr,
            cert_month=cert_m,
            stature_cm=round(stature, 1),
            shoulder_height_cm=round(shoulder, 1),
            elbow_height_cm=round(elbow, 1),
            functional_reach_cm=round(reach, 1),
            handedness=str(rng.choice(["RIGHT", "LEFT"], p=[0.88, 0.12])),
        )
        all_operators[oid] = rec
        return rec

    for c in CELLS:
        cm = CELL_META[c]
        q_ann = cm["s2_annual_attrition"]
        p_exit_m = 1.0 - (1.0 - q_ann) ** (1.0 / 12.0)
        st_bias = 9.5 if c == "SENS-05" else 0.0  # SENS-05 staffed by taller harness-bench technicians

        # Seat target by month m = -24..35
        def seat_target(m):
            if c == "HYDR-06":
                # Expansion wave from 16 -> 34 seats across Jan-Apr 2026 (m=24..27)
                # Keeps Dec-2025 roster at 16 veterans -> exposes direct & cutoff cleanly in F2!
                if m < 24:
                    return 16
                if m >= 27:
                    return 34
                return 16 + int(round(18 * (m - 23) / 4.0))
            return cm["s2_seats_2024"]

        # Seed initial roster at m = -24 (Jan 2022) certified across 2022-01 (m=-24)
        active = []
        for _ in range(seat_target(-24)):
            op = _new_operator(c, -24, stature_bias=st_bias)
            active.append(dict(op=op, cum_shifts=0.0, active=True, exit_m=None))
            s2_certs.append(dict(operator_id=op["operator_id"], cell_id=c, cert_month=-24))

        for m in range(-24, 36):
            # 1) Exits at start of month m (skip m=-24)
            if m > -24:
                survivors = []
                for st in active:
                    if rng.random() < p_exit_m:
                        st["active"] = False
                        st["exit_m"] = m
                    else:
                        survivors.append(st)
                active = survivors

            # 2) Hire/certify new novices to reach seat_target(m)
            tgt = seat_target(m)
            while len(active) < tgt:
                op = _new_operator(c, m, stature_bias=st_bias)
                active.append(dict(op=op, cum_shifts=0.0, active=True, exit_m=None))
                s2_certs.append(dict(operator_id=op["operator_id"], cell_id=c, cert_month=m))

            # 3) Work shifts in month m & record if m >= 0 (2024-2026 observed)
            # Realistic cell-month operational dispersion factor
            cell_noise = float(rng.gamma(S2_TRUE["gamma_shape"], 1.0 / S2_TRUE["gamma_shape"]))
            for st in active:
                n_shifts = int(rng.choice([17, 18, 19, 20], p=[0.20, 0.36, 0.31, 0.13]))
                mid_n = st["cum_shifts"] + 0.5 * n_shifts
                hrs = n_shifts * S2_TRUE["hours_per_shift"]
                if m >= 0:
                    rate_1k = (S2_TRUE["err_asym"] + S2_TRUE["err_nov"] * np.exp(-mid_n / S2_TRUE["tau_shifts"])) * cell_noise
                    lam_cnt = max(rate_1k * hrs / 1000.0, 1e-6)
                    defects = int(rng.poisson(lam_cnt))
                    s2_monthly.append(dict(
                        month=m,
                        cell_id=c,
                        operator_id=st["op"]["operator_id"],
                        cert_month=st["op"]["cert_month"],
                        shifts_start=st["cum_shifts"],
                        shifts_worked=n_shifts,
                        hours=hrs,
                        defects=defects,
                    ))
                st["cum_shifts"] += n_shifts

            if m == 23:  # End of Dec 2025
                s2_dec2025_active[c] = [dict(operator_id=st["op"]["operator_id"], cum_shifts=st["cum_shifts"]) for st in active]
            if m == 35:  # End of Dec 2026
                s2_dec2026_active[c] = [dict(operator_id=st["op"]["operator_id"], cum_shifts=st["cum_shifts"]) for st in active]

        # Observed 2026 & 2025 trailing QA rates
        rows_26 = [r for r in s2_monthly if r["cell_id"] == c and 24 <= r["month"] <= 35]
        rows_25 = [r for r in s2_monthly if r["cell_id"] == c and 12 <= r["month"] <= 23]
        s2_2026_obs_rate[c] = 1000.0 * sum(r["defects"] for r in rows_26) / sum(r["hours"] for r in rows_26)
        s2_2025_obs_rate[c] = 1000.0 * sum(r["defects"] for r in rows_25) / sum(r["hours"] for r in rows_25)

        # Exact deterministic expected 2027 cognitive error rate from Dec-2026 roster + 2027 seats + true q_ann
        s2_truth_2027[c] = _rollout_s2_expected(
            dec_roster=[st["cum_shifts"] for st in s2_dec2026_active[c]],
            seats_2027=cm["s2_seats_2027"],
            q_annual=q_ann,
            err_asym=S2_TRUE["err_asym"],
            err_nov=S2_TRUE["err_nov"],
            tau_shifts=S2_TRUE["tau_shifts"],
        )

    # Also build 2027 incoming expansion operators for ACTU-03 (+16) and small top-ups so every 2027 op exists in roster
    extra_2027_ops = {c: [] for c in CELLS}
    for c in CELLS:
        cm = CELL_META[c]
        st_bias = 9.5 if c == "SENS-05" else 0.0
        n_extra = max(0, cm["s2_seats_2027"] - len(s2_dec2026_active[c]))
        for _ in range(n_extra):
            op = _new_operator(c, 36, stature_bias=st_bias)  # certified Jan 2027 (not in 2026 cert register!)
            extra_2027_ops[c].append(op["operator_id"])

    # =========================================================================
    # SUBSYSTEM 1: Linked MES Work Orders + SKU Geometry + Operator Anthropometry + EHS MSDs
    # =========================================================================
    # Build historical 2024-2026 (m=0..35) operator-SKU allocations for active operators in each cell,
    # and the exact planned 2027 (cell, operator, SKU) work allocation schedule!
    def _pick_s1_allocations(cell, op_ids, profile, fixture_offset_cm, total_hours_target, rng_loc, op_hours_map=None):
        """Generate unique (operator_id, part_sku, hours, units) rows with realistic ergonomic structure."""
        ops = sorted([all_operators[oid] for oid in op_ids], key=lambda o: o["shoulder_height_cm"])
        n_ops = len(ops)
        if op_hours_map is not None:
            op_hrs_list = [float(op_hours_map[o["operator_id"]]) for o in ops]
        else:
            op_mult = rng_loc.uniform(0.95, 1.05, size=n_ops)
            op_hrs_list = [float(total_hours_target * (m / np.sum(op_mult))) for m in op_mult]
        allocs = []

        for op, op_h in zip(ops, op_hrs_list):
            is_short = op["shoulder_height_cm"] <= ops[n_ops // 2]["shoulder_height_cm"]
            if profile == "low_neutral":
                pool = sku_by_fam["LOW_BENCH_SUB"] + sku_by_fam["MID_HOUSING"][:5]
                chosen_skus = [pool[int(i)] for i in rng_loc.choice(len(pool), size=3, replace=False)]
                w = rng_loc.dirichlet([3.0, 3.0, 3.0])
            elif profile == "balanced":
                pool = sku_by_fam["LOW_BENCH_SUB"] + sku_by_fam["MID_HOUSING"] + sku_by_fam["MOD_TALL_LIGHT"][:4]
                chosen_skus = [pool[int(i)] for i in rng_loc.choice(len(pool), size=3, replace=False)]
                w = rng_loc.dirichlet([3.0, 3.0, 3.0])
            elif profile == "moderate_steady":
                m_picks = [sku_by_fam["MID_HOUSING"][int(i)] for i in rng_loc.choice(len(sku_by_fam["MID_HOUSING"]), size=2, replace=False)]
                h_pick = sku_by_fam["HEAVY_OVERHEAD"][int(rng_loc.integers(0, len(sku_by_fam["HEAVY_OVERHEAD"])))]
                chosen_skus = [m_picks[0], h_pick, m_picks[1]]
                w = rng_loc.dirichlet([10.5, 6.0, 8.5])
            elif profile == "tall_ops_mod_mount":
                mt_pick = sku_by_fam["MOD_TALL_LIGHT"][int(rng_loc.integers(0, len(sku_by_fam["MOD_TALL_LIGHT"])))]
                hv_picks = [sku_by_fam["HEAVY_OVERHEAD"][int(i)] for i in rng_loc.choice(len(sku_by_fam["HEAVY_OVERHEAD"]), size=2, replace=False)]
                chosen_skus = [mt_pick, hv_picks[0], hv_picks[1]]
                w = rng_loc.dirichlet([11.0, 7.5, 6.5])
            elif profile == "high_overhead":
                hv_picks = [sku_by_fam["HEAVY_OVERHEAD"][int(i)] for i in rng_loc.choice(len(sku_by_fam["HEAVY_OVERHEAD"]), size=2, replace=False)]
                md_pick = sku_by_fam["MID_HOUSING"][int(rng_loc.integers(0, len(sku_by_fam["MID_HOUSING"])))]
                chosen_skus = [hv_picks[0], hv_picks[1], md_pick]
                w = rng_loc.dirichlet([11.5, 9.0, 4.5]) if is_short else rng_loc.dirichlet([9.0, 7.5, 8.5])
            elif profile == "assortative_high":
                low_heavy = sorted(sku_by_fam["HEAVY_OVERHEAD"], key=lambda s: s["mount_height_cm"])[:6]
                if is_short:
                    hv_picks = [low_heavy[int(i)] for i in rng_loc.choice(6, size=2, replace=False)]
                    md_pick = sku_by_fam["MID_HOUSING"][int(rng_loc.integers(0, len(sku_by_fam["MID_HOUSING"])))]
                    chosen_skus = [hv_picks[0], hv_picks[1], md_pick]
                    w = rng_loc.dirichlet([11.2, 8.8, 5.0])
                else:
                    pool = sku_by_fam["LOW_BENCH_SUB"]
                    chosen_skus = [pool[int(i)] for i in rng_loc.choice(len(pool), size=3, replace=False)]
                    w = rng_loc.dirichlet([10.0, 8.8, 6.2])
            elif profile == "assortative_extreme":
                tall_skus = sorted(sku_by_fam["HEAVY_OVERHEAD"], key=lambda s: -s["mount_height_cm"])[:6]
                if is_short:
                    chosen_skus = [tall_skus[int(i)] for i in rng_loc.choice(6, size=3, replace=False)]
                    w = rng_loc.dirichlet([11.2, 8.8, 5.0])
                else:
                    pool = sku_by_fam["LOW_BENCH_SUB"]
                    chosen_skus = [pool[int(i)] for i in rng_loc.choice(len(pool), size=3, replace=False)]
                    w = rng_loc.dirichlet([10.0, 8.8, 6.2])
            else:
                raise ValueError(profile)

            h_parts = [round(float(op_h * frac), 2) for frac in w[:-1]]
            h_parts.append(round(op_h - sum(h_parts), 2))
            for sk, h in zip(chosen_skus, h_parts):
                h = max(0.5, h)
                units = max(1, int(round(h * sk["units_per_hour"])))
                allocs.append(dict(
                    cell_id=cell,
                    operator_id=op["operator_id"],
                    part_sku=sk["part_sku"],
                    hours=h,
                    units=units,
                    fixture_offset_cm=fixture_offset_cm,
                ))
        return allocs

    def _row_msd_features(op_id, sku_id, hours, units, fixture_offset_cm):
        op = all_operators[op_id]
        sk = sku_map[sku_id]
        eff_mh = sk["mount_height_cm"] + fixture_offset_cm
        ovh = max(0.0, eff_mh - op["shoulder_height_cm"])
        uph = units / max(hours, 1e-6)
        mass_load = sk["part_mass_kg"] * uph / 20.0
        ovh_torque = ((ovh / 10.0) ** 2) * (sk["part_mass_kg"] * (sk["reach_depth_cm"] / 35.0)) * (uph / 4.0)
        return mass_load, ovh_torque, ovh, eff_mh, op["shoulder_height_cm"], sk["part_mass_kg"]

    # Build 2024-2026 monthly S1 exposures & EHS incidents
    # Group active operators and exact badge hours per cell-month directly from s2_monthly!
    cell_month_ops = {(c, m): [] for c in CELLS for m in range(36)}
    cell_month_op_hrs = {(c, m): {} for c in CELLS for m in range(36)}
    for r in s2_monthly:
        cell_month_ops[(r["cell_id"], r["month"])].append(r["operator_id"])
        cell_month_op_hrs[(r["cell_id"], r["month"])][r["operator_id"]] = float(r["hours"])

    s1_hist_rows = []
    s1_op_month = []
    for c in CELLS:
        cm = CELL_META[c]
        prof26 = cm["s1_2026_profile"]
        for m in range(36):
            ops_cm = cell_month_ops[(c, m)]
            hrs_map_cm = cell_month_op_hrs[(c, m)]
            base_m_hrs = sum(hrs_map_cm.values())
            allocs = _pick_s1_allocations(c, ops_cm, prof26, 0.0, base_m_hrs, rng, op_hours_map=hrs_map_cm)
            cell_m_noise = float(rng.gamma(S1_TRUE["gamma_shape"], 1.0 / S1_TRUE["gamma_shape"]))

            by_op = {}
            for a in allocs:
                ml, ot, ovh, emh, sh, ms = _row_msd_features(a["operator_id"], a["part_sku"], a["hours"], a["units"], 0.0)
                s1_hist_rows.append(dict(
                    month=m, cell_id=c, operator_id=a["operator_id"], part_sku=a["part_sku"],
                    hours=a["hours"], units=a["units"],
                    mass_load=ml, ovh_torque=ot, ovh=ovh, eff_mh=emh, shoulder=sh, mass=ms,
                ))
                rec = by_op.setdefault(a["operator_id"], dict(
                    month=m, cell_id=c, operator_id=a["operator_id"],
                    hours=0.0, w_ml=0.0, w_ot=0.0, w_ovh=0.0, w_emh=0.0, w_ms=0.0, w_hi142=0.0,
                    shoulder=sh,
                ))
                h = a["hours"]
                rec["hours"] += h
                rec["w_ml"] += h * ml
                rec["w_ot"] += h * ot
                rec["w_ovh"] += h * ovh
                rec["w_emh"] += h * emh
                rec["w_ms"] += h * ms
                rec["w_hi142"] += h * (1.0 if emh > 142.0 else 0.0)

            for oid, rec in by_op.items():
                h = rec["hours"]
                ml_bar = rec["w_ml"] / h
                ot_bar = rec["w_ot"] / h
                true_rate = (S1_TRUE["beta_0"] + S1_TRUE["beta_m"] * ml_bar + S1_TRUE["beta_t"] * ot_bar) * cell_m_noise
                inc = int(rng.poisson(max(true_rate * h / 1000.0, 1e-6)))
                rec["ml_bar"] = ml_bar
                rec["ot_bar"] = ot_bar
                rec["incidents"] = inc
                s1_op_month.append(rec)

    # Build exact 2027 planned work allocations (production_schedule_and_staffing_2027.xlsx)
    s1_plan_2027 = []
    s1_truth_2027 = {}
    for c in CELLS:
        cm = CELL_META[c]
        ops_27 = [st["operator_id"] for st in s2_dec2026_active[c]] + extra_2027_ops[c]
        ops_27 = ops_27[: cm["s2_seats_2027"]]
        allocs_27 = _pick_s1_allocations(
            c, ops_27, cm["s1_2027_profile"], cm["fixture_offset_2027_cm"], cm["planned_hours_2027"], rng
        )
        tot_h = 0.0
        tot_exp = 0.0
        for a in allocs_27:
            ml, ot, ovh, emh, sh, ms = _row_msd_features(
                a["operator_id"], a["part_sku"], a["hours"], a["units"], a["fixture_offset_cm"]
            )
            a.update(mass_load=ml, ovh_torque=ot, ovh=ovh, eff_mh=emh, shoulder=sh, mass=ms)
            s1_plan_2027.append(a)
            rate = S1_TRUE["beta_0"] + S1_TRUE["beta_m"] * ml + S1_TRUE["beta_t"] * ot
            tot_h += a["hours"]
            tot_exp += rate * a["hours"] / 1000.0
        s1_truth_2027[c] = 1000.0 * tot_exp / tot_h

    # =========================================================================
    # SUBSYSTEM 3: Historical Tooling Retrofits + Cell Tool Exposure + Vibration Log
    # =========================================================================
    # 192 completed historical tooling retrofits (2022-2026, planned dates 2022-01..2026-04)
    work_types = ["DC_NUTRUNNER_LINE", "PNEUMATIC_SWAP", "FIXTURE_UPGRADE", "ERGONOMIC_LIFT_ASSIST"]
    wings = ["WING_NORTH", "WING_SOUTH", "WING_EAST"]
    s3_retrofits = []
    for pidx in range(1, 193):
        # Ensure well-populated (interlock, plc_steps) grid across both DC_NUTRUNNER_LINE and other work types
        wt = str(rng.choice(work_types, p=[0.42, 0.24, 0.20, 0.14]))
        if wt == "DC_NUTRUNNER_LINE":
            interlock = int(rng.choice([0, 1], p=[0.48, 0.52]))
        elif wt == "PNEUMATIC_SWAP":
            interlock = int(rng.choice([0, 1], p=[0.88, 0.12]))
        else:
            interlock = int(rng.choice([0, 1], p=[0.55, 0.45]))
        plc_steps = int(rng.integers(1, 7)) if interlock == 1 else int(rng.choice([0, 0, 1, 2], p=[0.50, 0.20, 0.20, 0.10]))
        v_tier = str(rng.choice(["TIER_1", "TIER_2"], p=[0.58, 0.42]))
        capex = round(float(450 + 480 * interlock + 190 * plc_steps + rng.uniform(120, 950)), 1)
        # Planned commission month in 2022-01..2026-03 (0..50 where 36..47 is 2025, 48..50 is early 2026;
        # ensure ~40 projects have actual_commission_year == 2026 for clean F3 out-of-time validation!)
        planned_day_abs = int(rng.integers(30, 1540))  # days since 2022-01-01 (up to ~Mar 2026)
        if interlock == 1:
            mean_slip = S3_TRUE["slip_yes_base"] + S3_TRUE["slip_yes_plc"] * plc_steps
        else:
            mean_slip = S3_TRUE["slip_no_base"] + S3_TRUE["slip_no_plc"] * plc_steps
        slip_mo = float(mean_slip * rng.lognormal(-0.5 * S3_TRUE["slip_log_sig"] ** 2, S3_TRUE["slip_log_sig"]))
        slip_days = max(3, int(round(slip_mo * 30.4375)))
        actual_day_abs = planned_day_abs + slip_days
        # Keep all completed projects before Dec 28, 2026 (day 1822)
        if actual_day_abs > 1820:
            shift_back = actual_day_abs - int(rng.integers(1500, 1810))
            planned_day_abs -= shift_back
            actual_day_abs -= shift_back
        actual_year = 2022 + (actual_day_abs // 365)
        s3_retrofits.append(dict(
            project_id=f"RET-{2022 + planned_day_abs // 365}-{pidx:03d}",
            facility_wing=str(rng.choice(wings)),
            work_type=wt,
            interlock=interlock,
            plc_steps=plc_steps,
            vendor_tier=v_tier,
            capex_ksek=capex,
            planned_day_abs=planned_day_abs,
            actual_day_abs=actual_day_abs,
            actual_year=min(2026, actual_year),
            slip_mo=slip_days / 30.4375,
        ))

    # Historical cell tooling exposure & vibration incidents (2024-2026, m=0..35)
    # Match actual 2024-2026 cell-month badge operating hours (with realistic 94-99% active tool utilization
    # and staggered partial-retrofit cutover months across cells -> zero synthetic linear ramp!)
    badge_hrs_cm = {}
    for r in s2_monthly:
        k = (r["cell_id"], r["month"])
        badge_hrs_cm[k] = badge_hrs_cm.get(k, 0.0) + float(r["hours"])
    stagger_cutover = {"VALV-01": 11, "PUMP-02": 14, "ACTU-03": 16, "GEAR-04": 10, "HYDR-06": 18}

    s3_tool_monthly = []
    for c in CELLS:
        cm = CELL_META[c]
        leg_26 = cm["s3_legacy_2026"]
        cut_m = stagger_cutover.get(c, 0)
        for m in range(36):
            if leg_26 < 1.0 and m < cut_m:
                leg_share = min(1.0, leg_26 + 0.25)
            else:
                leg_share = leg_26
            util = float(rng.uniform(0.935, 0.985))
            tot_h = badge_hrs_cm[(c, m)] * util
            leg_h = round(tot_h * leg_share, 2)
            dc_h = round(tot_h - leg_h, 2)
            noise = float(rng.gamma(S3_TRUE["gamma_shape"], 1.0 / S3_TRUE["gamma_shape"]))
            leg_inc = int(rng.poisson(max(S3_TRUE["r_legacy"] * leg_h / 1000.0 * noise, 1e-6)))
            dc_inc = int(rng.poisson(max(S3_TRUE["r_dc"] * dc_h / 1000.0 * noise, 1e-6)))
            s3_tool_monthly.append(dict(
                month=m, cell_id=c,
                legacy_hours=leg_h, dc_hours=dc_h, total_hours=leg_h + dc_h,
                legacy_incidents=leg_inc, dc_incidents=dc_inc, total_incidents=leg_inc + dc_inc,
            ))

    # True expected 2027 tooling vibration incident rate per cell
    s3_truth_2027 = {}
    for c in CELLS:
        cm = CELL_META[c]
        ret = cm["s3_retrofit_2027"]
        if ret is None:
            leg_frac = cm["s3_legacy_2027_fixed"]
        else:
            if ret["interlock"] == 1:
                mean_slip = S3_TRUE["slip_yes_base"] + S3_TRUE["slip_yes_plc"] * ret["plc_steps"]
            else:
                mean_slip = S3_TRUE["slip_no_base"] + S3_TRUE["slip_no_plc"] * ret["plc_steps"]
            comm_doy = ret["planned_doy"] + mean_slip * 30.4375
            leg_frac = float(np.clip(comm_doy / 365.0, 0.0, 1.0))
        s3_truth_2027[c] = leg_frac * S3_TRUE["r_legacy"] + (1.0 - leg_frac) * S3_TRUE["r_dc"]

    return dict(
        skus=skus,
        sku_map=sku_map,
        operators=all_operators,
        s1_hist_rows=s1_hist_rows,
        s1_op_month=s1_op_month,
        s1_plan_2027=s1_plan_2027,
        s1_truth_2027=s1_truth_2027,
        s2_certs=s2_certs,
        s2_monthly=s2_monthly,
        s2_dec2025_active=s2_dec2025_active,
        s2_dec2026_active=s2_dec2026_active,
        s2_2025_obs_rate=s2_2025_obs_rate,
        s2_2026_obs_rate=s2_2026_obs_rate,
        s2_truth_2027=s2_truth_2027,
        extra_2027_ops=extra_2027_ops,
        s3_retrofits=s3_retrofits,
        s3_tool_monthly=s3_tool_monthly,
        s3_truth_2027=s3_truth_2027,
    )


def _rollout_s2_expected(dec_roster, seats_2027, q_annual, err_asym, err_nov, tau_shifts,
                         rate_fn=None):
    """Exact deterministic expected 2027 cognitive error rate per 1,000 operator-hours.

    Tracks the probability-weighted distribution of operator cumulative shifts month by month
    across Jan-Dec 2027 (12 months, 18.333333 shifts/month):
      - Dec-2026 active operators survive each month with prob s = (1 - q_annual)^(1/12)
      - Any seat expansion (seats_2027 - len(dec_roster)) enters at Jan-2027 with N = 0
      - Departures each month are replaced by brand-new certified novices entering at N = 0
    """
    spm = S2_TRUE["shifts_per_month"]
    s_m = float((1.0 - np.clip(q_annual, 0.0, 0.95)) ** (1.0 / 12.0))
    if rate_fn is None:
        rate_fn = lambda n_mid: err_asym + err_nov * np.exp(-n_mid / tau_shifts)

    # Cohort list: list of [weight_seats, cum_shifts]
    cohorts = [[1.0, float(n0)] for n0 in dec_roster]
    n_expand = seats_2027 - len(dec_roster)
    if n_expand > 0:
        cohorts.append([float(n_expand), 0.0])
    elif n_expand < 0:
        scale = seats_2027 / max(len(dec_roster), 1)
        cohorts = [[w * scale, n0] for w, n0 in cohorts]

    tot_weighted_rate = 0.0
    tot_weight = 0.0
    for _m in range(12):
        # Exits at start of month replaced by novices at N = 0
        new_cohorts = []
        departed = 0.0
        for w, n0 in cohorts:
            surv_w = w * s_m
            departed += w - surv_w
            if surv_w > 1e-9:
                new_cohorts.append([surv_w, n0])
        if departed > 1e-9:
            new_cohorts.append([departed, 0.0])
        cohorts = new_cohorts

        # Accumulate expected error rate during month (midpoint shifts n0 + 0.5 * spm)
        for c_item in cohorts:
            w, n0 = c_item
            r_mid = float(rate_fn(n0 + 0.5 * spm))
            tot_weighted_rate += w * r_mid
            tot_weight += w
            c_item[1] = n0 + spm

    return tot_weighted_rate / max(tot_weight, 1e-9)


# =============================================================================
# BLIND ESTIMATORS FOR STEP 1 (MSD OVEREXERTION)
# =============================================================================

def fit_s1_blind(world, mode="golden", max_month=35, target_rows=None):
    """Blind Step 1 estimators (reads only historical MES+SKU+Anthro+EHS rows <= max_month)."""
    rows = [r for r in world["s1_op_month"] if r["month"] <= max_month]
    if mode == "recent_24m":
        rows = [r for r in rows if r["month"] >= max(0, max_month - 23)]

    h = np.array([r["hours"] for r in rows], dtype=float)
    ml = np.array([r["ml_bar"] for r in rows], dtype=float)
    ot = np.array([r["ot_bar"] for r in rows], dtype=float)
    y = np.array([r["incidents"] for r in rows], dtype=float)
    eval_rows = world["s1_plan_2027"] if target_rows is None else target_rows

    if mode in ("golden", "recent_24m"):
        # Poisson MLE: E[y] = (h/1000) * (b0 + bm*ml + bt*ot)
        def nll(b):
            lam = np.maximum((h / 1000.0) * (b[0] + b[1] * ml + b[2] * ot), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        res = minimize(nll, [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B")
        b = res.x
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode == "nb_mle":
        # Negative Binomial MLE with free dispersion alpha
        from scipy.special import gammaln
        def nll(theta):
            b0, bm, bt, log_a = theta
            a = np.exp(log_a)
            mu = np.maximum((h / 1000.0) * (b0 + bm * ml + bt * ot), 1e-9)
            r_nb = 1.0 / a
            ll = (gammaln(y + r_nb) - gammaln(r_nb) - gammaln(y + 1.0)
                  + r_nb * np.log(r_nb / (r_nb + mu)) + y * np.log(mu / (r_nb + mu)))
            return float(-np.sum(ll))
        res = minimize(nll, [2.5, 0.8, 0.2, np.log(0.05)],
                       bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0), (-8.0, 2.0)], method="L-BFGS-B")
        b = res.x[:3]
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode in ("wls", "huber", "lad_l1"):
        # Aggregate to cell x shoulder-height quartile x quarter (~336 balanced strata)
        sh_q = np.quantile([r["shoulder"] for r in rows], [0.25, 0.50, 0.75])
        oq = {}
        for r in rows:
            sq = int(np.searchsorted(sh_q, r["shoulder"]))
            key = (r["cell_id"], sq, r["month"] // 3)
            g = oq.setdefault(key, [0.0, 0.0, 0.0, 0.0])
            g[0] += r["hours"]
            g[1] += r["hours"] * r["ml_bar"]
            g[2] += r["hours"] * r["ot_bar"]
            g[3] += r["incidents"]
        vals = list(oq.values())
        hq = np.array([v[0] for v in vals])
        Xq = np.column_stack([np.ones(len(vals)), [v[1] / v[0] for v in vals], [v[2] / v[0] for v in vals]])
        yq = np.array([1000.0 * v[3] / v[0] for v in vals])
        if mode == "wls":
            sw = np.sqrt(hq)
            b, *_ = np.linalg.lstsq(Xq * sw[:, None], yq * sw, rcond=None)
            b = np.maximum(b, 0.0)
        elif mode == "huber":
            b = _huber_irls(Xq, yq, w=hq, nonneg=True)
        else:
            b = _l1_linprog(Xq, yq, w=hq, nonneg=True)
        pred_fn = lambda r: b[0] + b[1] * r["mass_load"] + b[2] * r["ovh_torque"]

    elif mode == "power_free":
        # Fit free overhang power exponent p from raw SKU-level MES rows!
        by_om = {}
        for r in world["s1_hist_rows"]:
            if r["month"] <= max_month:
                by_om.setdefault((r["month"], r["cell_id"], r["operator_id"]), []).append(r)
        sk_lists = [by_om[(r["month"], r["cell_id"], r["operator_id"])] for r in rows]
        def _ot_p(p_exp):
            arr = np.zeros(len(rows))
            for i, lst in enumerate(sk_lists):
                th = sum(x["hours"] for x in lst)
                val = 0.0
                for x in lst:
                    uph = x["units"] / max(x["hours"], 1e-6)
                    sk = world["sku_map"][x["part_sku"]]
                    val += x["hours"] * ((x["ovh"] / 10.0) ** p_exp) * (sk["part_mass_kg"] * sk["reach_depth_cm"] / 35.0) * (uph / 4.0)
                arr[i] = val / th
            return arr
        best = (1e18, None)
        for p_try in [1.7, 1.85, 2.0, 2.15, 2.3]:
            otp = _ot_p(p_try)
            def nll_p(b):
                lam = np.maximum((h / 1000.0) * (b[0] + b[1] * ml + b[2] * otp), 1e-9)
                return float(np.sum(lam - y * np.log(lam)))
            res = minimize(nll_p, [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B")
            if res.fun < best[0]:
                best = (res.fun, (res.x, p_try))
        b, p_hat = best[1]
        def pred_fn(r):
            sk = world["sku_map"][r["part_sku"]]
            uph = r["units"] / max(r["hours"], 1e-6)
            ot_v = ((r["ovh"] / 10.0) ** p_hat) * (sk["part_mass_kg"] * sk["reach_depth_cm"] / 35.0) * (uph / 4.0)
            return b[0] + b[1] * r["mass_load"] + b[2] * ot_v

    elif mode == "binned_lookup":
        # Non-parametric piecewise basis on overhead torque strata + mass load (Poisson MLE!)
        edges = [0.0, 1.0, 15.0, 35.0, 65.0, 105.0, 999.0]
        nb = len(edges) - 1
        by_om = {}
        for r in world["s1_hist_rows"]:
            if r["month"] <= max_month:
                by_om.setdefault((r["month"], r["cell_id"], r["operator_id"]), []).append(r)
        B = np.zeros((len(rows), nb + 1))
        for i, r in enumerate(rows):
            lst = by_om[(r["month"], r["cell_id"], r["operator_id"])]
            th = sum(x["hours"] for x in lst)
            for x in lst:
                b_i = min(nb - 1, int(np.searchsorted(edges[1:], x["ovh_torque"], side="right")))
                B[i, b_i] += x["hours"] / th
            B[i, nb] = r["ml_bar"]
        def nll_b(coef):
            lam = np.maximum((h / 1000.0) * (B @ coef), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        res = minimize(nll_b, [3.0, 4.0, 8.0, 13.0, 20.0, 26.0, 0.8], bounds=[(0.1, 80.0)] * nb + [(0.0, 10.0)], method="L-BFGS-B")
        coef = res.x
        def pred_fn(r):
            b_i = min(nb - 1, int(np.searchsorted(edges[1:], r["ovh_torque"], side="right")))
            return float(coef[b_i] + coef[nb] * r["mass_load"])
    else:
        raise ValueError(mode)

    out = {}
    for c in CELLS:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        te = sum(pred_fn(r) * r["hours"] / 1000.0 for r in cr)
        out[c] = 1000.0 * te / max(th, 1e-9)
    return out


def eval_s1_shortcuts(world, max_month=35, target_rows=None):
    """Shortcut / rival routes for Step 1."""
    rows = [r for r in world["s1_op_month"] if r["month"] <= max_month]
    eval_rows = world["s1_plan_2027"] if target_rows is None else target_rows
    h = np.array([r["hours"] for r in rows], dtype=float)
    ml = np.array([r["ml_bar"] for r in rows], dtype=float)
    y = np.array([r["incidents"] for r in rows], dtype=float)

    # 1. direct: trailing 12-month EHS MSD rate per cell
    direct = {}
    lo_m = max(0, max_month - 11)
    for c in CELLS:
        cr = [r for r in rows if r["cell_id"] == c and r["month"] >= lo_m]
        direct[c] = 1000.0 * sum(r["incidents"] for r in cr) / sum(r["hours"] for r in cr)

    # 2. rigorous: Part-mass / tonnage-only Poisson GLM (ignores operator anthropometry & 2027 fixtures!)
    def nll_m(b):
        lam = np.maximum((h / 1000.0) * (b[0] + b[1] * ml), 1e-9)
        return float(np.sum(lam - y * np.log(lam)))
    bm = minimize(nll_m, [3.0, 2.0], bounds=[(0.1, 30.0), (0.0, 20.0)], method="L-BFGS-B").x
    rigorous = {}
    for c in CELLS:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        rigorous[c] = 1000.0 * sum((bm[0] + bm[1] * r["mass_load"]) * r["hours"] / 1000.0 for r in cr) / th

    # 3. ofs (one-fact shortcut): Cell-average overhang max(0, mean_H - mean_S) ignoring individual pairing convexity!
    # Fit cell-month regression on cell-average overhang torque, then apply to 2027 cell averages
    cm_agg = {}
    for r in world["s1_hist_rows"]:
        if r["month"] <= max_month:
            k = (r["cell_id"], r["month"])
            g = cm_agg.setdefault(k, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            sk = world["sku_map"][r["part_sku"]]
            uph = r["units"] / max(r["hours"], 1e-6)
            g[0] += r["hours"]
            g[1] += r["hours"] * r["eff_mh"]
            g[2] += r["hours"] * r["shoulder"]
            g[3] += r["hours"] * sk["part_mass_kg"]
            g[4] += r["hours"] * sk["reach_depth_cm"]
            g[5] += r["hours"] * uph
            g[6] += r["hours"] * r["mass_load"]
    cm_inc = {}
    for r in rows:
        k = (r["cell_id"], r["month"])
        cm_inc[k] = cm_inc.get(k, 0) + r["incidents"]
    hc, mlc, otc, yc = [], [], [], []
    for k, g in cm_agg.items():
        th = g[0]
        ovh_bar = max(0.0, (g[1] - g[2]) / th)
        ot_bar = ((ovh_bar / 10.0) ** 2) * ((g[3] / th) * ((g[4] / th) / 35.0)) * ((g[5] / th) / 4.0)
        hc.append(th)
        mlc.append(g[6] / th)
        otc.append(ot_bar)
        yc.append(cm_inc[k])
    hc, mlc, otc, yc = map(np.array, (hc, mlc, otc, yc))
    def nll_ofs(b):
        lam = np.maximum((hc / 1000.0) * (b[0] + b[1] * mlc + b[2] * otc), 1e-9)
        return float(np.sum(lam - yc * np.log(lam)))
    bofs = minimize(nll_ofs, [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B").x
    ofs = {}
    for c in CELLS:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        mh_bar = sum(r["hours"] * r["eff_mh"] for r in cr) / th
        sh_bar = sum(r["hours"] * r["shoulder"] for r in cr) / th
        ms_bar = sum(r["hours"] * r["mass"] for r in cr) / th
        rc_bar = sum(r["hours"] * world["sku_map"][r["part_sku"]]["reach_depth_cm"] for r in cr) / th
        uph_bar = sum(r["units"] for r in cr) / th
        ml_bar = sum(r["hours"] * r["mass_load"] for r in cr) / th
        ovh_bar = max(0.0, mh_bar - sh_bar)
        ot_bar = ((ovh_bar / 10.0) ** 2) * (ms_bar * rc_bar / 35.0) * (uph_bar / 4.0)
        ofs[c] = float(bofs[0] + bofs[1] * ml_bar + bofs[2] * ot_bar)

    # 4. over: Flags ANY task with mount_height > 142 cm (ignoring operator shoulder height & fixture drops!)
    hi_hist = np.array([r["w_hi142"] / r["hours"] for r in rows])
    def nll_ov(b):
        lam = np.maximum((h / 1000.0) * (b[0] + b[1] * hi_hist), 1e-9)
        return float(np.sum(lam - y * np.log(lam)))
    bov = minimize(nll_ov, [4.0, 8.0], bounds=[(0.1, 20.0), (0.0, 30.0)], method="L-BFGS-B").x
    over = {}
    for c in CELLS:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        # Uses raw SKU mount_height_cm (ignoring 2027 fixture offset & shoulder height!)
        hi_share = sum(r["hours"] * (1.0 if world["sku_map"][r["part_sku"]]["mount_height_cm"] > 142.0 else 0.0) for r in cr) / th
        over[c] = float(bov[0] + bov[1] * hi_share)

    # 5. cutoff: Drops low-mass SKUs (<5 kg) and scales by heavy-SKU share ignoring height/anthropometry
    cutoff = {}
    for c in CELLS:
        cr = [r for r in eval_rows if r["cell_id"] == c]
        th = sum(r["hours"] for r in cr)
        hvy_share = sum(r["hours"] * (1.0 if r["mass"] >= 8.0 else 0.0) for r in cr) / th
        cutoff[c] = float(4.2 + 9.2 * hvy_share)

    return dict(direct=direct, rigorous=rigorous, ofs=ofs, over=over, cutoff=cutoff)


# =============================================================================
# BLIND ESTIMATORS FOR STEP 2 (COGNITIVE ASSEMBLY ERROR)
# =============================================================================

def _estimate_cell_attrition(world, mode="golden", max_month=35):
    """Estimate cell-specific annual attrition q_c blindly from certs & badge logs <= max_month."""
    # Active operators in the final observed month (max_month)
    active_end = set(r["operator_id"] for r in world["s2_monthly"] if r["month"] == max_month)
    # Observe each operator's last seen month in badge log <= max_month
    last_seen = {}
    first_seen = {}
    op_cell = {}
    for r in world["s2_monthly"]:
        if r["month"] <= max_month:
            oid = r["operator_id"]
            op_cell[oid] = r["cell_id"]
            if oid not in first_seen or r["month"] < first_seen[oid]:
                first_seen[oid] = r["month"]
            if oid not in last_seen or r["month"] > last_seen[oid]:
                last_seen[oid] = r["month"]

    q_est = {}
    for c in CELLS:
        if mode == "badge_exit_km":
            # Pure observed badge-log exit hazard over months [0..max_month-1]
            op_months = 0
            exits = 0
            for oid, cid in op_cell.items():
                if cid != c:
                    continue
                m0 = first_seen[oid]
                m1 = last_seen[oid]
                if m1 < max_month:
                    # Observed exit after month m1
                    op_months += (m1 - m0 + 1)
                    exits += 1
                else:
                    op_months += (max_month - m0)
            h_m = exits / max(op_months, 1)
            q_est[c] = float(1.0 - np.exp(-12.0 * h_m))

        elif mode == "recent_24m":
            # Badge-log exit hazard over last 24 months [max_month-23 .. max_month]
            lo = max(0, max_month - 23)
            op_months = 0
            exits = 0
            for oid, cid in op_cell.items():
                if cid != c:
                    continue
                m1 = last_seen[oid]
                if m1 < lo:
                    continue
                m0 = max(lo, first_seen[oid])
                if m1 < max_month:
                    op_months += (m1 - m0 + 1)
                    exits += 1
                else:
                    op_months += (max_month - m0)
            h_m = exits / max(op_months, 1)
            q_est[c] = float(1.0 - np.exp(-12.0 * h_m))

        else:
            # Survivor-cohort age-structure MLE against training_qualification_register_2026.csv!
            # For every operator certified on cell c at cert_month < max_month:
            #   exposure age dt_m = max_month - cert_month
            #   survived = 1 if operator_id in active_end else 0
            #   P(survived) = exp(-h_m * dt_m)
            certs_c = [x for x in world["s2_certs"] if x["cell_id"] == c and x["cert_month"] < max_month]
            dt = np.array([max_month - x["cert_month"] for x in certs_c], dtype=float)
            surv = np.array([1.0 if x["operator_id"] in active_end else 0.0 for x in certs_c], dtype=float)

            def nll_h(log_h):
                h_m = float(np.exp(log_h[0]))
                p = np.clip(np.exp(-h_m * dt), 1e-9, 1.0 - 1e-9)
                ll = np.sum(surv * np.log(p) + (1.0 - surv) * np.log(1.0 - p))
                if mode == "joint_surv_exit":
                    # Add observed badge-exit likelihood for departed operators
                    for x in certs_c:
                        oid = x["operator_id"]
                        if oid not in active_end and oid in last_seen and last_seen[oid] >= 0:
                            t_ex = max(1.0, float(last_seen[oid] - x["cert_month"]))
                            ll += 0.25 * (np.log(max(h_m, 1e-9)) - h_m * t_ex)
                return float(-ll)

            res = minimize(nll_h, [np.log(0.015)], bounds=[(np.log(0.0005), np.log(0.25))], method="L-BFGS-B")
            h_hat = float(np.exp(res.x[0]))
            q_est[c] = float(1.0 - np.exp(-12.0 * h_hat))
    return q_est


def _reconstruct_cum_shifts(world, max_month=35):
    """Reconstruct operator cumulative cell-shifts blindly from cert_month + badge log <= max_month."""
    spm = S2_TRUE["shifts_per_month"]
    # Estimate monthly shift cadence directly from badge log!
    rows = [r for r in world["s2_monthly"] if r["month"] <= max_month]
    obs_spm = float(np.mean([r["shifts_worked"] for r in rows]))

    # Sort by operator and month
    by_op = {}
    for r in rows:
        by_op.setdefault(r["operator_id"], []).append(r)

    enriched = []
    end_roster = {c: [] for c in CELLS}
    for oid, rlist in by_op.items():
        rlist.sort(key=lambda x: x["month"])
        cert_m = rlist[0]["cert_month"]
        # Pre-2024 shifts accrued between cert_month and month 0
        cum = max(0, -cert_m) * obs_spm
        for r in rlist:
            mid_n = cum + 0.5 * r["shifts_worked"]
            enriched.append(dict(r, est_mid_n=mid_n))
            cum += r["shifts_worked"]
            if r["month"] == max_month:
                end_roster[r["cell_id"]].append(cum)
    return enriched, end_roster


def fit_s2_blind(world, mode="golden", max_month=35, target_seats=None):
    """Blind Step 2 estimators: attrition + learning curve -> expected next-year error rate."""
    enriched, end_roster = _reconstruct_cum_shifts(world, max_month=max_month)
    q_est = _estimate_cell_attrition(world, mode=mode if mode in ("badge_exit_km", "joint_surv_exit", "recent_24m") else "golden", max_month=max_month)

    rows = enriched if mode != "recent_24m" else [r for r in enriched if r["month"] >= max(0, max_month - 23)]
    n_mid = np.array([r["est_mid_n"] for r in rows], dtype=float)
    h = np.array([r["hours"] for r in rows], dtype=float)
    y = np.array([r["defects"] for r in rows], dtype=float)

    if mode in ("golden", "badge_exit_km", "joint_surv_exit", "recent_24m"):
        # Poisson MLE on exponential learning curve: a + b * exp(-N / tau)
        def nll(p):
            a, b, tau = p
            lam = np.maximum((h / 1000.0) * (a + b * np.exp(-n_mid / tau)), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        res = minimize(nll, [3.5, 24.0, 150.0], bounds=[(0.5, 15.0), (1.0, 60.0), (25.0, 450.0)], method="L-BFGS-B")
        a, b, tau = res.x
        rate_fn = lambda nv: a + b * np.exp(-nv / tau)

    elif mode == "power_curve":
        # Wright power-law learning curve: a + b * (1 + N / c)^(-alpha)
        def nll(p):
            a, b, c_sc, alp = p
            lam = np.maximum((h / 1000.0) * (a + b * (1.0 + n_mid / c_sc) ** (-alp)), 1e-9)
            return float(np.sum(lam - y * np.log(lam)))
        res = minimize(nll, [2.5, 26.0, 120.0, 1.4], bounds=[(0.2, 12.0), (1.0, 60.0), (15.0, 400.0), (0.3, 4.0)], method="L-BFGS-B")
        a, b, c_sc, alp = res.x
        rate_fn = lambda nv: a + b * (1.0 + nv / c_sc) ** (-alp)

    elif mode in ("step_bins", "huber_curve", "lad_l1_curve"):
        # Non-parametric empirical tenure bins (or robust curve fit through fine tenure bins)
        edges = [0, 30, 60, 100, 150, 220, 320, 460, 700, 99999]
        bin_mid, bin_r, bin_h = [], [], []
        for i in range(len(edges) - 1):
            mk = (n_mid >= edges[i]) & (n_mid < edges[i + 1])
            if np.sum(h[mk]) > 0:
                bin_mid.append(float(np.mean(n_mid[mk])))
                bin_r.append(float(1000.0 * np.sum(y[mk]) / np.sum(h[mk])))
                bin_h.append(float(np.sum(h[mk])))
        if mode == "step_bins":
            def rate_fn(nv):
                idx = min(len(bin_r) - 1, int(np.searchsorted(edges[1:], nv, side="right")))
                return bin_r[idx]
        else:
            bm = np.array(bin_mid)
            br = np.array(bin_r)
            bh = np.array(bin_h)
            # Profile over tau with Huber or L1 linear solve for [a, b]
            best = (1e18, None)
            for tau_try in np.linspace(80.0, 260.0, 37):
                Xb = np.column_stack([np.ones_like(bm), np.exp(-bm / tau_try)])
                coef = _huber_irls(Xb, br, w=bh, nonneg=True) if mode == "huber_curve" else _l1_linprog(Xb, br, w=bh, nonneg=True)
                pred = Xb @ coef
                loss = float(np.sum(bh * np.abs(br - pred))) if mode == "lad_l1_curve" else float(np.sum(bh * (br - pred) ** 2))
                if loss < best[0]:
                    best = (loss, (coef[0], coef[1], tau_try))
            a, b, tau = best[1]
            rate_fn = lambda nv: a + b * np.exp(-nv / tau)
    else:
        raise ValueError(mode)

    seats_map = {c: CELL_META[c]["s2_seats_2027"] for c in CELLS} if target_seats is None else target_seats
    out = {}
    for c in CELLS:
        out[c] = _rollout_s2_expected(
            dec_roster=end_roster[c],
            seats_2027=seats_map[c],
            q_annual=q_est[c],
            err_asym=0.0, err_nov=0.0, tau_shifts=1.0,
            rate_fn=rate_fn,
        )
    return out, q_est


def eval_s2_shortcuts(world, max_month=35, target_seats=None):
    """Shortcut / rival routes for Step 2."""
    enriched, end_roster = _reconstruct_cum_shifts(world, max_month=max_month)
    n_mid = np.array([r["est_mid_n"] for r in enriched], dtype=float)
    h = np.array([r["hours"] for r in enriched], dtype=float)
    y = np.array([r["defects"] for r in enriched], dtype=float)
    seats_map = {c: CELL_META[c]["s2_seats_2027"] for c in CELLS} if target_seats is None else target_seats

    # Fit universal learning curve cleanly (so rigorous/ofs/over differ ONLY in how they treat attrition!)
    def nll(p):
        a, b, tau = p
        lam = np.maximum((h / 1000.0) * (a + b * np.exp(-n_mid / tau)), 1e-9)
        return float(np.sum(lam - y * np.log(lam)))
    a, b, tau = minimize(nll, [3.5, 24.0, 150.0], bounds=[(0.5, 15.0), (1.0, 60.0), (25.0, 450.0)], method="L-BFGS-B").x
    rate_fn = lambda nv: a + b * np.exp(-nv / tau)

    # 1. direct: trailing 12-month QA defect rate per cell
    lo_m = max(0, max_month - 11)
    direct = {}
    for c in CELLS:
        cr = [r for r in enriched if r["cell_id"] == c and r["month"] >= lo_m]
        direct[c] = 1000.0 * sum(r["defects"] for r in cr) / sum(r["hours"] for r in cr)

    # 2. rigorous: Fits learning curve + adds net 2027 expansion novices, ages Dec-2026 active roster forward with 0% attrition!
    rigorous = {
        c: _rollout_s2_expected(end_roster[c], seats_map[c], 0.0, 0.0, 0.0, 1.0, rate_fn=rate_fn)
        for c in CELLS
    }

    # 3. ofs (one-fact shortcut): Fits learning curve + applies flat plant-wide pooled survivor attrition across all cells!
    active_end = set(r["operator_id"] for r in world["s2_monthly"] if r["month"] == max_month)
    certs_all = [x for x in world["s2_certs"] if x["cert_month"] < max_month]
    dt_all = np.array([max_month - x["cert_month"] for x in certs_all], dtype=float)
    sv_all = np.array([1.0 if x["operator_id"] in active_end else 0.0 for x in certs_all], dtype=float)
    def nll_pool(lh):
        hm = float(np.exp(lh[0]))
        p = np.clip(np.exp(-hm * dt_all), 1e-9, 1.0 - 1e-9)
        return float(-np.sum(sv_all * np.log(p) + (1.0 - sv_all) * np.log(1.0 - p)))
    hm_pool = float(np.exp(minimize(nll_pool, [np.log(0.015)], bounds=[(np.log(0.001), np.log(0.2))], method="L-BFGS-B").x[0]))
    q_pool = float(1.0 - np.exp(-12.0 * hm_pool))
    ofs = {
        c: _rollout_s2_expected(end_roster[c], seats_map[c], q_pool, 0.0, 0.0, 1.0, rate_fn=rate_fn)
        for c in CELLS
    }

    # 4. over: Applies worst-cell attrition (~48%) uniformly across all cells (over-corrects HYDR-06 & GEAR-04!)
    _, q_cell = fit_s2_blind(world, "golden", max_month=max_month, target_seats=seats_map)
    q_max = max(q_cell.values())
    over = {
        c: _rollout_s2_expected(end_roster[c], seats_map[c], q_max, 0.0, 0.0, 1.0, rate_fn=rate_fn)
        for c in CELLS
    }

    # 5. cutoff: Static snapshot of Dec-2026 active tenure distribution (no aging, no attrition, no expansion rollout!)
    cutoff = {
        c: float(np.mean([rate_fn(nv) for nv in end_roster[c]]))
        for c in CELLS
    }
    return dict(direct=direct, rigorous=rigorous, ofs=ofs, over=over, cutoff=cutoff), q_pool


# =============================================================================
# BLIND ESTIMATORS FOR STEP 3 (TOOLING VIBRATION & RETROFIT SLIPPAGE)
# =============================================================================

def fit_s3_blind(world, mode="golden", max_year=2026, max_month=35):
    """Blind Step 3 estimators: legacy/DC hazard + interlock x PLC commissioning slippage."""
    t_rows = [r for r in world["s3_tool_monthly"] if r["month"] <= max_month]
    if mode == "recent_36m":
        p_rows = [p for p in world["s3_retrofits"] if p["actual_year"] <= max_year and p["actual_year"] >= max_year - 2]
    else:
        p_rows = [p for p in world["s3_retrofits"] if p["actual_year"] <= max_year]

    # Estimate empirical legacy & DC nutrunner vibration incident rates per 1,000 hrs
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in t_rows) / sum(r["legacy_hours"] for r in t_rows)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in t_rows) / sum(r["dc_hours"] for r in t_rows)

    inter = np.array([p["interlock"] for p in p_rows], dtype=float)
    plc = np.array([p["plc_steps"] for p in p_rows], dtype=float)
    slip = np.array([p["slip_mo"] for p in p_rows], dtype=float)
    X = np.column_stack([np.ones(len(p_rows)), inter, plc, inter * plc])

    if mode in ("golden", "recent_36m"):
        coef, *_ = np.linalg.lstsq(X, slip, rcond=None)
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))

    elif mode == "log_ols":
        # Log-linear OLS + Duan smearing estimator
        ly = np.log(np.maximum(slip, 0.05))
        coef, *_ = np.linalg.lstsq(X, ly, rcond=None)
        smear = float(np.mean(np.exp(ly - X @ coef)))
        pred_slip = lambda ret: float(smear * np.exp(coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))

    elif mode == "huber":
        coef = _huber_irls(X, slip, nonneg=False)
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))

    elif mode == "lad_l1":
        coef = _l1_linprog(X, slip, nonneg=False)
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))

    elif mode == "gamma_glm":
        # Gamma GLM with identity link (deviance minimization)
        def g_dev(b):
            mu = np.maximum(X @ b, 0.05)
            return float(2.0 * np.sum((slip - mu) / mu - np.log(slip / mu)))
        res = minimize(g_dev, [0.5, 1.5, 0.05, 1.4], method="Nelder-Mead")
        coef = res.x
        pred_slip = lambda ret: float(max(0.0, coef[0] + coef[1] * ret["interlock"] + coef[2] * ret["plc_steps"] + coef[3] * ret["interlock"] * ret["plc_steps"]))

    elif mode == "stratum_mean":
        # Exact non-parametric empirical mean in each (interlock, plc_steps) stratum!
        by_st = {}
        for p in p_rows:
            by_st.setdefault((p["interlock"], p["plc_steps"]), []).append(p["slip_mo"])
        pred_slip = lambda ret: float(np.mean(by_st[(ret["interlock"], ret["plc_steps"])]))

    elif mode == "full_covariates":
        # Includes distractor covariates (work_type, vendor_tier, capex_ksek) alongside interlock x plc_steps
        wt_dc = np.array([1.0 if p["work_type"] == "DC_NUTRUNNER_LINE" else 0.0 for p in p_rows])
        wt_pn = np.array([1.0 if p["work_type"] == "PNEUMATIC_SWAP" else 0.0 for p in p_rows])
        vt1 = np.array([1.0 if p["vendor_tier"] == "TIER_1" else 0.0 for p in p_rows])
        cap = np.array([p["capex_ksek"] / 1000.0 for p in p_rows])
        Xf = np.column_stack([X, wt_dc, wt_pn, vt1, cap])
        coef, *_ = np.linalg.lstsq(Xf, slip, rcond=None)
        def pred_slip(ret):
            row = np.array([
                1.0, ret["interlock"], ret["plc_steps"], ret["interlock"] * ret["plc_steps"],
                1.0 if ret["work_type"] == "DC_NUTRUNNER_LINE" else 0.0,
                1.0 if ret["work_type"] == "PNEUMATIC_SWAP" else 0.0,
                1.0 if ret["vendor_tier"] == "TIER_1" else 0.0,
                ret["capex_ksek"] / 1000.0,
            ])
            return float(max(0.0, row @ coef))
    else:
        raise ValueError(mode)

    out = {}
    slips = {}
    for c in CELLS:
        cm = CELL_META[c]
        ret = cm["s3_retrofit_2027"]
        if ret is None:
            leg_frac = cm["s3_legacy_2027_fixed"]
        else:
            s_mo = pred_slip(ret)
            slips[c] = s_mo
            leg_frac = float(np.clip((ret["planned_doy"] + s_mo * 30.4375) / 365.0, 0.0, 1.0))
        out[c] = leg_frac * r_leg + (1.0 - leg_frac) * r_dc
    return out, dict(r_legacy=r_leg, r_dc=r_dc, slips=slips, pred_slip=pred_slip)


def eval_s3_shortcuts(world, max_year=2026, max_month=35):
    """Shortcut / rival routes for Step 3."""
    t_rows = [r for r in world["s3_tool_monthly"] if r["month"] <= max_month]
    p_rows = [p for p in world["s3_retrofits"] if p["actual_year"] <= max_year]
    r_leg = 1000.0 * sum(r["legacy_incidents"] for r in t_rows) / sum(r["legacy_hours"] for r in t_rows)
    r_dc = 1000.0 * sum(r["dc_incidents"] for r in t_rows) / sum(r["dc_hours"] for r in t_rows)

    mean_all = float(np.mean([p["slip_mo"] for p in p_rows]))
    wt_means = {}
    for wt in set(p["work_type"] for p in p_rows):
        wt_means[wt] = float(np.mean([p["slip_mo"] for p in p_rows if p["work_type"] == wt]))

    def _apply(slip_fn):
        res = {}
        for c in CELLS:
            cm = CELL_META[c]
            ret = cm["s3_retrofit_2027"]
            if ret is None:
                leg_frac = cm["s3_legacy_2027_fixed"]
            else:
                s_mo = slip_fn(ret)
                leg_frac = float(np.clip((ret["planned_doy"] + s_mo * 30.4375) / 365.0, 0.0, 1.0))
            res[c] = leg_frac * r_leg + (1.0 - leg_frac) * r_dc
        return res

    # 1. direct: planned commission dates (0 slip!)
    direct = _apply(lambda ret: 0.0)
    # 2. rigorous: uniform plant-wide mean historical slip (~2.8 mo)
    rigorous = _apply(lambda ret: mean_all)
    # 3. ofs (one-fact shortcut): work_type mean slip (DC_NUTRUNNER_LINE average, ignoring interlock & PLC steps!)
    ofs = _apply(lambda ret: wt_means[ret["work_type"]])
    # 4. over: ignores 2027 planned retrofits completely (keeps 2026 legacy share = 100% on SEAL-07 & SENS-05!)
    over = _apply(lambda ret: 12.0)
    # 5. cutoff: flat 6.0-month slip buffer across all planned retrofits
    cutoff = _apply(lambda ret: 6.0)
    return dict(direct=direct, rigorous=rigorous, ofs=ofs, over=over, cutoff=cutoff), dict(mean_all=mean_all, wt_means=wt_means)


# =============================================================================
# NATIVE-UNIT 2026 FALSIFICATION CHECKS (F1, F2, F3 — ZERO 2027 TARGET OBSERVED!)
# =============================================================================

def compute_falsification(world):
    """Out-of-time 2026 held-out falsification checks across all three independent steps."""
    # F1: Train Step 1 on 2024-2025 (months 0..23), evaluate on 2026 (months 24..35) cell MSD MAE
    hist_26 = [r for r in world["s1_hist_rows"] if 24 <= r["month"] <= 35]
    obs_s1_26 = {}
    for c in CELLS:
        cr = [r for r in world["s1_op_month"] if r["cell_id"] == c and 24 <= r["month"] <= 35]
        obs_s1_26[c] = 1000.0 * sum(r["incidents"] for r in cr) / sum(r["hours"] for r in cr)

    # Also evaluate operator-level MAE on 2026 (cell averages can partially mask assortative pairing within balanced cells,
    # whereas cell x operator-height-tertile MAE directly exposes pairing error on 2026!)
    # Better: evaluate (cell_id, short_vs_tall) 14-stratum 2026 held-out MSD rate MAE!
    op_med_sh = float(np.median([o["shoulder_height_cm"] for o in world["operators"].values()]))
    def _s1_stratum_mae(pred_row_fn):
        errs = []
        for c in CELLS:
            for grp in (0, 1):
                cr_om = [r for r in world["s1_op_month"]
                         if r["cell_id"] == c and 24 <= r["month"] <= 35
                         and (1 if r["shoulder"] > op_med_sh else 0) == grp]
                cr_h = [r for r in hist_26
                        if r["cell_id"] == c and (1 if r["shoulder"] > op_med_sh else 0) == grp]
                if not cr_om or not cr_h:
                    continue
                obs_r = 1000.0 * sum(r["incidents"] for r in cr_om) / sum(r["hours"] for r in cr_om)
                th = sum(r["hours"] for r in cr_h)
                pred_r = 1000.0 * sum(pred_row_fn(c, grp, r) * r["hours"] / 1000.0 for r in cr_h) / th
                errs.append(abs(pred_r - obs_r))
        return float(np.mean(errs))

    # Fit 2024-2025 parameters for each rival
    rows_2425 = [r for r in world["s1_op_month"] if r["month"] <= 23]
    h25 = np.array([r["hours"] for r in rows_2425])
    ml25 = np.array([r["ml_bar"] for r in rows_2425])
    ot25 = np.array([r["ot_bar"] for r in rows_2425])
    y25 = np.array([r["incidents"] for r in rows_2425])
    hi25 = np.array([r["w_hi142"] / r["hours"] for r in rows_2425])
    bg = minimize(lambda b: float(np.sum(np.maximum((h25 / 1000.0) * (b[0] + b[1] * ml25 + b[2] * ot25), 1e-9) - y25 * np.log(np.maximum((h25 / 1000.0) * (b[0] + b[1] * ml25 + b[2] * ot25), 1e-9)))),
                  [2.5, 0.8, 0.2], bounds=[(0.1, 20.0), (0.0, 10.0), (0.0, 5.0)], method="L-BFGS-B").x
    bm = minimize(lambda b: float(np.sum(np.maximum((h25 / 1000.0) * (b[0] + b[1] * ml25), 1e-9) - y25 * np.log(np.maximum((h25 / 1000.0) * (b[0] + b[1] * ml25), 1e-9)))),
                  [3.0, 2.0], bounds=[(0.1, 30.0), (0.0, 20.0)], method="L-BFGS-B").x
    bov = minimize(lambda b: float(np.sum(np.maximum((h25 / 1000.0) * (b[0] + b[1] * hi25), 1e-9) - y25 * np.log(np.maximum((h25 / 1000.0) * (b[0] + b[1] * hi25), 1e-9)))),
                   [4.0, 8.0], bounds=[(0.1, 20.0), (0.0, 30.0)], method="L-BFGS-B").x
    s1_sh_25 = eval_s1_shortcuts(world, max_month=23, target_rows=hist_26)

    f1 = dict(
        golden=_s1_stratum_mae(lambda c, g, r: bg[0] + bg[1] * r["mass_load"] + bg[2] * r["ovh_torque"]),
        direct=_s1_stratum_mae(lambda c, g, r: s1_sh_25["direct"][c]),
        rigorous=_s1_stratum_mae(lambda c, g, r: bm[0] + bm[1] * r["mass_load"]),
        ofs=_s1_stratum_mae(lambda c, g, r: s1_sh_25["ofs"][c]),
        over=_s1_stratum_mae(lambda c, g, r: bov[0] + bov[1] * (1.0 if world["sku_map"][r["part_sku"]]["mount_height_cm"] > 142.0 else 0.0)),
        cutoff=_s1_stratum_mae(lambda c, g, r: 4.2 + 9.2 * (1.0 if r["mass"] >= 8.0 else 0.0)),
    )

    # F2: Train Step 2 on 2024-2025 (months 0..23), forecast 2026 cell QA error rates using 2026 seat counts!
    seats_26 = {c: CELL_META[c]["s2_seats_2026"] for c in CELLS}
    s2_g26, _ = fit_s2_blind(world, "golden", max_month=23, target_seats=seats_26)
    s2_sh26, _ = eval_s2_shortcuts(world, max_month=23, target_seats=seats_26)
    obs_s2_26 = world["s2_2026_obs_rate"]
    f2 = {
        "golden": float(np.mean([abs(s2_g26[c] - obs_s2_26[c]) for c in CELLS])),
        "direct": float(np.mean([abs(s2_sh26["direct"][c] - obs_s2_26[c]) for c in CELLS])),
        "rigorous": float(np.mean([abs(s2_sh26["rigorous"][c] - obs_s2_26[c]) for c in CELLS])),
        "ofs": float(np.mean([abs(s2_sh26["ofs"][c] - obs_s2_26[c]) for c in CELLS])),
        "over": float(np.mean([abs(s2_sh26["over"][c] - obs_s2_26[c]) for c in CELLS])),
        "cutoff": float(np.mean([abs(s2_sh26["cutoff"][c] - obs_s2_26[c]) for c in CELLS])),
    }

    # F3: Train Step 3 slippage on 2022-2025 actual completions, evaluate RMSE (months) on held-out 2026 completions!
    _, info25 = fit_s3_blind(world, "golden", max_year=2025, max_month=23)
    _, sh25_meta = eval_s3_shortcuts(world, max_year=2025, max_month=23)
    hold_26 = [p for p in world["s3_retrofits"] if p["actual_year"] == 2026]
    def _rmse_s3(fn):
        return float(np.sqrt(np.mean([(fn(p) - p["slip_mo"]) ** 2 for p in hold_26])))
    f3 = dict(
        golden=_rmse_s3(info25["pred_slip"]),
        direct=_rmse_s3(lambda p: 0.0),
        rigorous=_rmse_s3(lambda p: sh25_meta["mean_all"]),
        ofs=_rmse_s3(lambda p: sh25_meta["wt_means"][p["work_type"]]),
        over=_rmse_s3(lambda p: 12.0),
        cutoff=_rmse_s3(lambda p: 6.0),
    )

    def comp(k):
        return (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0

    return dict(f1=f1, f2=f2, f3=f3, composite={k: comp(k) for k in f1})


def build_spec(seed=SEED):
    world = simulate_world(seed)

    # Golden independent step outputs
    s1_gold = fit_s1_blind(world, "golden")
    s2_gold, s2_q = fit_s2_blind(world, "golden")
    s3_gold, s3_info = fit_s3_blind(world, "golden")

    # Shortcuts per step
    s1_sh = eval_s1_shortcuts(world)
    s2_sh, s2_q_pool = eval_s2_shortcuts(world)
    s3_sh, s3_sh_meta = eval_s3_shortcuts(world)

    # Honest variant battery (all blind from raw data!)
    s1_modes = ["golden", "nb_mle", "wls", "huber", "lad_l1", "power_free", "binned_lookup", "recent_24m"]
    s2_modes = ["golden", "badge_exit_km", "joint_surv_exit", "power_curve", "step_bins", "huber_curve", "lad_l1_curve", "recent_24m"]
    s3_modes = ["golden", "log_ols", "huber", "lad_l1", "gamma_glm", "stratum_mean", "recent_36m", "full_covariates"]

    s1_vars = {m: fit_s1_blind(world, m) for m in s1_modes}
    s2_vars = {m: fit_s2_blind(world, m)[0] for m in s2_modes}
    s3_vars = {m: fit_s3_blind(world, m)[0] for m in s3_modes}

    def combine(c1, c2, c3):
        return {c: c1[c] + c2[c] + c3[c] for c in CELLS}

    truth_tot = {c: world["s1_truth_2027"][c] + world["s2_truth_2027"][c] + world["s3_truth_2027"][c] for c in CELLS}
    gold_tot = combine(s1_gold, s2_gold, s3_gold)

    # 25 honest variants (21 single-axis + 4 joint cross-combinations)
    v_combos = []
    for m in s1_modes[1:]:
        v_combos.append((f"V_S1_{m}", s1_vars[m], s2_gold, s3_gold))
    for m in s2_modes[1:]:
        v_combos.append((f"V_S2_{m}", s1_gold, s2_vars[m], s3_gold))
    for m in s3_modes[1:]:
        v_combos.append((f"V_S3_{m}", s1_gold, s2_gold, s3_vars[m]))
    v_combos += [
        ("V_J1_nb_km_logols", s1_vars["nb_mle"], s2_vars["badge_exit_km"], s3_vars["log_ols"]),
        ("V_J2_huber_power_huber", s1_vars["huber"], s2_vars["power_curve"], s3_vars["huber"]),
        ("V_J3_lad_lad_lad", s1_vars["lad_l1"], s2_vars["lad_l1_curve"], s3_vars["lad_l1"]),
        ("V_J4_bins_bins_stratum", s1_vars["binned_lookup"], s2_vars["step_bins"], s3_vars["stratum_mean"]),
    ]

    # Lattice (strictly independent: missing step i uses rigorous_i!)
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

    # Run routes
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
            "routes": {
                "direct": direct_tot[c],
                "rigorous": rigorous_tot[c],
            },
        }

    # Strictly 1 independent step owns each graded figure (ZERO cross-step Combine figures graded!)
    # Step 1 owns: VALV-01, PUMP-02, GEAR-04 MSD overexertion rates
    # Step 2 owns: ACTU-03, HYDR-06 cognitive assembly error rates
    # Step 3 owns: SEAL-07, SENS-05 tooling vibration incident rates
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
        make_step_fig("S2_SENS_cog_rate", "Step2", "SENS-05", 1),
        make_step_fig("S3_SEAL_vib_rate", "Step3", "SEAL-07", 2),
        make_step_fig("S3_SENS_vib_rate", "Step3", "SENS-05", 2),
    ]

    stumps_spec = {
        "S1": {
            "axis": "who",
            "opens": "VALV-01",
            "said_out_loud": (
                "Musculoskeletal overexertion hazard spikes convexly with individual operator-to-SKU overhead "
                "lift torque above each operator's shoulder height, shifted by 2027 workstation fixture elevations."
            ),
            "steps_left": 4,
            "precedents": ["L09", "L39", "N14"],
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
            "axis": "what",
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
                    "S2_SENS_cog_rate": s2_sh["ofs"]["SENS-05"],
                },
            },
        },
        "S3": {
            "axis": "when",
            "opens": "SEAL-07",
            "said_out_loud": (
                "Tooling retrofit commissioning delays scale steeply when electrical safety interlocks and "
                "multiple PLC revalidation steps are required, extending 2027 legacy pneumatic vibration exposure."
            ),
            "steps_left": 4,
            "precedents": ["N03", "N22", "L46"],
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
            "title": "Projected 2027 musculoskeletal overexertion rate via individual operator-SKU overhead torque",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Projected 2027 cognitive assembly error rate via survivor-cohort attrition and learning curve",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "Projected 2027 hand-arm tooling vibration incident rate via interlock-driven commissioning slippage",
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
                "F1 out-of-time 2026 cell x operator-stature-group MSD overexertion rate MAE (events/1,000 hrs); "
                "F2 out-of-time 2026 cell cognitive assembly error rate MAE (events/1,000 hrs); "
                "F3 out-of-time 2026 completed tooling retrofit commissioning slippage RMSE (months)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": fal["composite"]["golden"],
            "rivals": {
                "direct": fal["composite"]["direct"],
                "rigorous": fal["composite"]["rigorous"],
                "ofs": fal["composite"]["ofs"],
                "cutoff": fal["composite"]["cutoff"],
                "over_all": fal["composite"]["over"],
            },
        },
        "run_routes": {
            "generous": generous_tot,
            "calibrated": {
                "none": (
                    "No shipped file observes 2027 EHS MSD incidents, 2027 QA assembly defects, or 2027 tooling "
                    "commissioning dates; forcing rests solely on native-unit 2026 held-out checks F1 to F3."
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
        s2_q=s2_q, s2_q_pool=s2_q_pool, s3_info=s3_info, s3_sh_meta=s3_sh_meta,
        s1_sh=s1_sh, s2_sh=s2_sh, s3_sh=s3_sh,
        gold_tot=gold_tot, truth_tot=truth_tot, fal=fal, v_combos=v_combos,
        s1_vars=s1_vars, s2_vars=s2_vars, s3_vars=s3_vars,
    )


if __name__ == "__main__":
    spec, aux = build_spec()
    print("=== Step 1 (MSD), Step 2 (Cog Err), Step 3 (Tool Vib), Total vs 20.00 Threshold ===")
    for c in CELLS:
        print(
            f"  {c:8s}: S1={aux['s1_gold'][c]:5.2f} (dir={aux['s1_sh']['direct'][c]:5.2f}, rig={aux['s1_sh']['rigorous'][c]:5.2f}, ofs={aux['s1_sh']['ofs'][c]:5.2f}, ov={aux['s1_sh']['over'][c]:5.2f}) "
            f"| S2={aux['s2_gold'][c]:5.2f} (dir={aux['s2_sh']['direct'][c]:5.2f}, rig={aux['s2_sh']['rigorous'][c]:5.2f}, ofs={aux['s2_sh']['ofs'][c]:5.2f}, ov={aux['s2_sh']['over'][c]:5.2f}) "
            f"| S3={aux['s3_gold'][c]:5.2f} (dir={aux['s3_sh']['direct'][c]:5.2f}, rig={aux['s3_sh']['rigorous'][c]:5.2f}, ofs={aux['s3_sh']['ofs'][c]:5.2f}, ov={aux['s3_sh']['over'][c]:5.2f}) "
            f"| Tot={aux['gold_tot'][c]:5.2f} ({'REDESIGN  ' if aux['gold_tot'][c] >= THRESHOLD_RATE else 'MONITORING'})"
        )
    print("S2 fitted annual attrition q_c:", {c: round(v, 3) for c, v in aux["s2_q"].items()}, "pooled:", round(aux["s2_q_pool"], 3))
    print("S3 fitted slips (mo):", {c: round(v, 2) for c, v in aux["s3_info"]["slips"].items()})
    print("Falsification:", {k: {rk: round(rv, 3) for rk, rv in v.items()} for k, v in aux["fal"].items()})
    sys.exit(corelib.run(spec))
