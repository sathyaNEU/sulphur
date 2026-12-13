#!/usr/bin/env python3
"""task22 architecture 13: Jysk-Fynsk Elnet A/S (JFEN) 2028 Grid Reliability Restructuring Verdicts.

Domain:     energy-systems-utilities / grid-reliability-outage-analysis
Objective:  etl (Data Extraction & Conformation / ETL Pipeline Build)
Structure:  counterfactual_or_program_verdict / go_hold_stop_on_figure (non-templated)
World:      Jysk-Fynsk Elnet A/S (Jutland & Funen, Denmark; 60/10 kV DSO; DKK; as-of 2026-09-14)

Three completely independent ALL-HARD analytical steps on disjoint operational archives (Level 5:
25.0 / 25.0 / 25.0 + 15.0 REC + 10.0 IF = 100.0; zero closed strategies, zero Fellow-ID/lineage reuse):

  Step 1 (S1, forward_window_structure_change, axis='unit', 25.0 pts):
    Coupled-bus single-transformer thermal overload under 2028 substation consolidation.
    88% of 2021-2025 history runs in split-bus (independent-transformer) mode where own-feeder models
    pass 5-fold CV and sibling load has zero effect; 72% of historical bus-tie closures are calm
    shoulder-season maintenance (Simpson seasonality mask), while 28% unplanned peak-season closures
    densely span 2028's joint bus loading L_joint = (load_A + load_B) / R_single in [0.64, 1.34].

  Step 2 (S2, endogenous_supply_instrument, axis='against', 25.0 pts):
    3-quarter distributed-lag causal reliability impact of preventive overhead corridor maintenance.
    Reactive emergency fault work crowds out preventive crew hours when unobserved feeder stress rises
    (corr(M, u) < 0), giving TWFE + weather OLS a plausible negative slope (~2.3x overstated) that
    beats 2SLS in 5-fold CV. Exogenous municipal road-occupation and shelterbelt pruning permits
    (municipality x quarter XML, zero effect on underground cable placebo feeders) identify the
    3-quarter distributed-lag causal response; same-period lag-0 2SLS misses 70% of cumulative savings.

  Step 3 (S3, outcome_carries_policy_under_review, axis='what', 25.0 pts):
    Gross unmitigated 2028 storm outage exposure and mobile emergency generator fleet renewal value.
    Reported regulatory storm ENS (2021-2025) already nets out emergency islanding from JFEN's leased
    Mobile GenSet fleet (expanded 10 -> 18 -> 28 trailers). Rebuilding gross storm exposure requires
    filtering EMERGENCY_ISLANDING tickets from LOAD_BANK_EXERCISE / PLANNED_BYPASS runs, aligning
    T+1 post-demobilization settlement dates back to storm-onset day (proved by exact add-back
    lead-lag regression), scaling by delivery efficiency, adding back day by day, and replaying the
    fleet-capped storm mitigation rule at 2028 connected load.

Combine (REC, 15.0 pts; never graded as step figures):
  Four distinct 2028 restructuring proposals evaluated in DKK M/yr net annual economic value against
  statutory break-even (0.0) and full-authorization (22.0) hurdles (REJECT < 0, HOLD [0, 22), APPROVE >= 22):
    P1_BusTie_Consolidation  (full 12-substation bus-tie consolidation)          -> REJECT  (< 0)
    P2_Corridor_Maintenance  (+19,200 crew-hrs/yr overhead maintenance)          -> HOLD    ([0, 22))
    P3_GenSet_Renewal        (full 28-trailer Mobile GenSet lease renewal)       -> HOLD    ([0, 22))
    P4_Integrated_Package    (4 low-coincidence ties + maint + 18-trailer fleet) -> APPROVE (>= 22)
"""
from datetime import date, timedelta
import itertools
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402


def _calendar_2021_2025():
    """Exact calendar years (0..4 for 2021..2025, leap-year 2024 = 366d) and 0-based day-of-year."""
    base = date(2021, 1, 1)
    dts = [base + timedelta(days=i) for i in range(N_DAYS)]
    yr = np.array([d.year - 2021 for d in dts], dtype=int)
    doy = np.array([d.timetuple().tm_yday - 1 for d in dts], dtype=int)
    return yr, doy

# ---------------------------------------------------------------------------
# Frozen operational & financial constants (all filed in JFEN-REL-2028-04 & 2028 Plan)
# ---------------------------------------------------------------------------
DEFAULT_SEED = 22131
VOLL_DKKM_PER_MWH = 0.120            # DKK 120,000 per MWh (DKK 0.120M/MWh)
LINES_DKKM = [0.0, 22.0]             # <0 REJECT, [0, 22) HOLD, >=22 APPROVE

# Proposal cash flows (DKK M/yr, filed in jfen_2028_restructuring_plan.xlsx)
P1_CAPEX_SAVING = 52.0               # Annualized transformer refurbishment capex/O&M saved (all 12 substations)
P2_MAINT_OPEX = 21.0                 # Incremental preventive crew & permit cost (+96 Coastal, +96 Inland 100-hr units)
P3_GENSET28_LEASE = 70.0             # Full 28-trailer annual Mobile GenSet lease cost
P4_TARGETED_CAPEX_SAVING = 20.0      # Targeted 4 low-coincidence substations capex/O&M saved
P4_GENSET18_LEASE = 47.0             # Resized 18-trailer Mobile GenSet lease cost
P4_OVERLAP_COEFF = 0.25              # Storm-mitigation overlap factor filed in JFEN-REL-2028-04 Sec 4

# Step 1 world parameters (12 dual-bank 60/10 kV substations x 2 feeders x 1,826 days)
N_SUB = 12
N_TARGETED_SUB = 4                   # Substations 8..11 are lower-coincidence rural substations
N_DAYS = 1826                        # 2021-01-01 .. 2025-12-31
PLAN_COUPLED_DAYS_2028 = 210         # Peak winter + summer coupled days/yr per consolidated substation
TRUE_TIE_GAMMA = 1.85                # True convex coupled-bus overload intensity
TRUE_TIE_KNEE = 0.78                 # Continuous-cooling knee on single-transformer loading ratio
TRUE_TIE_TEMP_SLOPE = 0.012          # Ambient temperature thermal derating slope

# Step 2 world parameters (192 overhead feeders [96 Coastal, 96 Inland] + 48 underground placebo x 20 quarters)
N_COAST = 96
N_INLAND = 96
N_UG = 48
N_MUN = 16
N_QTR = 20                           # 2021Q1 .. 2025Q4
PLAN_MAINT_COAST_UNITS = 96.0        # Planned 2028 annual incremental 100-crew-hr units (Coastal)
PLAN_MAINT_INLAND_UNITS = 96.0       # Planned 2028 annual incremental 100-crew-hr units (Inland)
TRUE_BETA_COAST = np.array([-0.62, -0.68, -0.42])   # sum = -1.72 MWh / 100 crew-hrs
TRUE_BETA_INLAND = np.array([-0.40, -0.44, -0.26])  # sum = -1.10 MWh / 100 crew-hrs

# Step 3 world parameters (2 storm corridors x 1,826 days, Mobile GenSet fleet 10 -> 18 -> 28 trailers)
TRAILERS_BY_YEAR = {0: 10, 1: 10, 2: 18, 3: 28, 4: 28}
LOAD_IDX_BY_YEAR = np.array([0.93, 0.96, 1.00, 1.03, 1.07])
LOAD_IDX_2028 = 1.16
TRAILER_CAP_PER_UNIT_ZONE = 0.45     # MWh/storm-day nominal deliverable islanding cap per trailer per storm zone
ISLANDING_REACH_CAP = 0.80           # Max share of daily storm ENS reachable by mobile islanding trailers
GENSET_DISPATCH_AVAIL_MEAN = 0.90    # Contracted average fleet dispatch readiness (80%-100% due to depot rotations)
GENSET_DELIV_EFF_MEAN = 0.88         # Delivery efficiency from generator terminal to customer meter
PLAN_TRAILERS_P3 = 28
PLAN_TRAILERS_P4 = 18


# ---------------------------------------------------------------------------
# Lightweight linear algebra helpers (stdlib + numpy only, fast & deterministic)
# ---------------------------------------------------------------------------
def _ols(X, y, w=None):
    if w is not None:
        sw = np.sqrt(np.maximum(w, 1e-12))
        Xw = X * sw[:, None]
        yw = y * sw
        coef, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    else:
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return coef


def _huber_irls(X, y, k=1.345, iters=12):
    b = _ols(X, y)
    for _ in range(iters):
        r = y - X @ b
        mad = np.median(np.abs(r - np.median(r))) * 1.4826 + 1e-9
        u = np.abs(r) / (k * mad)
        w = np.where(u <= 1.0, 1.0, 1.0 / np.maximum(u, 1e-9))
        b = _ols(X, y, w=w)
    return b


def _demean_twfe(arr, unit_idx, time_idx, n_units, n_times, iters=18):
    """Alternating projections within-transformation for balanced or unbalanced 2-way FE."""
    x = np.array(arr, dtype=float, copy=True)
    if x.ndim == 1:
        x = x[:, None]
        squeezed = True
    else:
        squeezed = False
    u_cnt = np.bincount(unit_idx, minlength=n_units).astype(float)
    t_cnt = np.bincount(time_idx, minlength=n_times).astype(float)
    for _ in range(iters):
        for j in range(x.shape[1]):
            u_sum = np.bincount(unit_idx, weights=x[:, j], minlength=n_units)
            x[:, j] -= (u_sum / np.maximum(u_cnt, 1.0))[unit_idx]
            t_sum = np.bincount(time_idx, weights=x[:, j], minlength=n_times)
            x[:, j] -= (t_sum / np.maximum(t_cnt, 1.0))[time_idx]
    return x[:, 0] if squeezed else x


def _iv_2sls(y, X_endog, X_exog, Z_excl, w=None):
    """Exact 2SLS on demeaned or full arrays: X = [X_endog, X_exog], Z = [Z_excl, X_exog]."""
    X = np.hstack([X_endog, X_exog]) if X_exog.shape[1] else X_endog
    Z = np.hstack([Z_excl, X_exog]) if X_exog.shape[1] else Z_excl
    if w is not None:
        sw = np.sqrt(np.maximum(w, 1e-12))
        X = X * sw[:, None]
        Z = Z * sw[:, None]
        y = y * sw
    PzX = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
    b = np.linalg.lstsq(PzX, y, rcond=None)[0]
    resid = y - X @ b
    return b, resid


def _iv_liml(y, X_endog, X_exog, Z_excl):
    """LIML via smallest generalized eigenvalue of (W1, W0) after partialling out X_exog."""
    if X_exog.shape[1]:
        y_p = y - X_exog @ _ols(X_exog, y)
        Xe_p = X_endog - X_exog @ _ols(X_exog, X_endog)
        Ze_p = Z_excl - X_exog @ _ols(X_exog, Z_excl)
    else:
        y_p, Xe_p, Ze_p = y, X_endog, Z_excl
    Y_mat = np.column_stack([y_p, Xe_p])
    P_Z_Y = Ze_p @ np.linalg.lstsq(Ze_p, Y_mat, rcond=None)[0]
    M_Z_Y = Y_mat - P_Z_Y
    W0 = Y_mat.T @ Y_mat
    W1 = M_Z_Y.T @ M_Z_Y
    try:
        A = np.linalg.solve(W1 + 1e-10 * np.eye(W1.shape[0]), W0)
        vals = np.linalg.eigvals(A)
        kappa = float(np.min(np.real(vals)))
    except np.linalg.LinAlgError:
        kappa = 1.0
    kappa = max(1.0, min(kappa, 1.5))
    X_all = np.hstack([X_endog, X_exog]) if X_exog.shape[1] else X_endog
    Z_all = np.hstack([Z_excl, X_exog]) if X_exog.shape[1] else Z_excl
    P_Z_X = Z_all @ np.linalg.lstsq(Z_all, X_all, rcond=None)[0]
    P_Z_y = Z_all @ np.linalg.lstsq(Z_all, y, rcond=None)[0]
    M_Z_X = X_all - P_Z_X
    M_Z_y = y - P_Z_y
    LHS = P_Z_X.T @ P_Z_X + (1.0 - kappa) * (M_Z_X.T @ M_Z_X)
    RHS = P_Z_X.T @ P_Z_y + (1.0 - kappa) * (M_Z_X.T @ M_Z_y)
    b = np.linalg.solve(LHS + 1e-10 * np.eye(LHS.shape[0]), RHS)
    return b


def _iv_gmm_cluster(y, X_endog, X_exog, Z_excl, clusters):
    """Two-step cluster-robust GMM IV."""
    b1, r1 = _iv_2sls(y, X_endog, X_exog, Z_excl)
    X = np.hstack([X_endog, X_exog]) if X_exog.shape[1] else X_endog
    Z = np.hstack([Z_excl, X_exog]) if X_exog.shape[1] else Z_excl
    k = Z.shape[1]
    S = np.zeros((k, k))
    for c in np.unique(clusters):
        m = clusters == c
        zc = Z[m].T @ r1[m]
        S += np.outer(zc, zc)
    W = np.linalg.inv(S + 1e-8 * np.eye(k))
    ZtX = Z.T @ X
    Zty = Z.T @ y
    b2 = np.linalg.solve(ZtX.T @ W @ ZtX + 1e-10 * np.eye(X.shape[1]), ZtX.T @ W @ Zty)
    return b2


def _gamma_glm_irls(X, y, iters=18):
    """Log-link Gamma GLM via IRLS."""
    y_pos = np.maximum(y, 1e-4)
    b = _ols(X, np.log(y_pos))
    for _ in range(iters):
        eta = np.clip(X @ b, -8.0, 8.0)
        mu = np.exp(eta)
        z = eta + (y_pos - mu) / mu
        b_new = _ols(X, z)
        if np.max(np.abs(b_new - b)) < 1e-8:
            b = b_new
            break
        b = b_new
    return b


# ---------------------------------------------------------------------------
# STEP 1: Substation Coupled-Bus Thermal Overload (forward_window_structure_change)
# ---------------------------------------------------------------------------
def simulate_step1(rng):
    """Simulate 12 dual-bank substations x 2 paired feeders x 1,826 days + 2028 consolidation plan."""
    days = np.arange(N_DAYS)
    year_of_day, doy = _calendar_2021_2025()
    winter_wave = np.cos(2.0 * np.pi * (doy - 15) / 365.0)
    summer_wave = np.cos(2.0 * np.pi * (doy - 205) / 365.0)
    is_shoulder = ((doy >= 95) & (doy <= 165)) | ((doy >= 250) & (doy <= 305))

    temp_base = 9.0 - 7.5 * winter_wave + rng.normal(0.0, 2.8, size=(N_SUB, N_DAYS))
    wind_base = np.maximum(
        4.0,
        10.5 + 4.4 * winter_wave + rng.gamma(shape=2.6, scale=2.2, size=(N_SUB, N_DAYS)),
    )

    sub_rating = rng.uniform(18.5, 25.5, size=N_SUB)
    sub_age = rng.uniform(16.0, 34.0, size=N_SUB)
    sub_alpha = rng.normal(-2.80, 0.16, size=N_SUB)

    # Paired feeder peak loads (MW) relative to single-transformer rating R_s
    # Substations 0..7 (urban/industrial): high coincidence (both feeders peak together in winter/summer)
    # Substations 8..11 (rural/agricultural): moderate-low coincidence (L_joint reaches 0.85..1.10 in 2028)
    load_a = np.zeros((N_SUB, N_DAYS))
    load_b = np.zeros((N_SUB, N_DAYS))
    for s in range(N_SUB):
        common_shock = rng.normal(0.0, 0.055, size=N_DAYS)
        if s < N_SUB - N_TARGETED_SUB:
            base_u = 0.46 + 0.078 * np.maximum(winter_wave, 0.0) + 0.058 * np.maximum(summer_wave, 0.0)
            ua = np.clip(base_u + common_shock + rng.normal(0.0, 0.045, size=N_DAYS), 0.24, 0.72)
            ub = np.clip(base_u + 0.85 * common_shock + rng.normal(0.0, 0.045, size=N_DAYS), 0.24, 0.72)
        else:
            ua = np.clip(0.45 + 0.055 * summer_wave + 0.30 * common_shock + rng.normal(0.0, 0.045, size=N_DAYS), 0.24, 0.66)
            ub = np.clip(0.45 + 0.055 * winter_wave - 0.15 * common_shock + rng.normal(0.0, 0.045, size=N_DAYS), 0.24, 0.66)
        load_a[s] = ua * sub_rating[s]
        load_b[s] = ub * sub_rating[s]

    u_a = load_a / sub_rating[:, None]
    u_b = load_b / sub_rating[:, None]
    l_joint = u_a + u_b

    # Historical bus-tie closures (~12.6% overall):
    # - Scheduled shoulder-season maintenance: ~22% of calm shoulder days (moderate L_joint)
    # - Unplanned single-bank outages: ~5.8% of peak-season days (densely spans 2028 L_joint support!)
    p_tie = np.where(is_shoulder[None, :], 0.220, 0.058)
    bus_tie = (rng.random((N_SUB, N_DAYS)) < p_tie).astype(int)

    sub_id = np.repeat(np.arange(N_SUB), 2 * N_DAYS)
    fdr_side = np.tile(np.repeat([0, 1], N_DAYS), N_SUB)
    fdr_id = sub_id * 2 + fdr_side
    day_id = np.tile(days, 2 * N_SUB)
    yr_id = year_of_day[day_id]
    doy_arr = doy[day_id]

    own_u = np.empty(2 * N_SUB * N_DAYS)
    sib_u = np.empty(2 * N_SUB * N_DAYS)
    lj_arr = np.empty(2 * N_SUB * N_DAYS)
    tie_arr = np.empty(2 * N_SUB * N_DAYS, dtype=int)
    temp_arr = np.empty(2 * N_SUB * N_DAYS)
    wind_arr = np.empty(2 * N_SUB * N_DAYS)
    age_arr = np.empty(2 * N_SUB * N_DAYS)
    alpha_arr = np.empty(2 * N_SUB * N_DAYS)

    idx = 0
    for s in range(N_SUB):
        for side in (0, 1):
            sl = slice(idx, idx + N_DAYS)
            own_u[sl] = u_a[s] if side == 0 else u_b[s]
            sib_u[sl] = u_b[s] if side == 0 else u_a[s]
            lj_arr[sl] = l_joint[s]
            tie_arr[sl] = bus_tie[s]
            temp_arr[sl] = temp_base[s]
            wind_arr[sl] = wind_base[s]
            age_arr[sl] = sub_age[s]
            alpha_arr[sl] = sub_alpha[s]
            idx += N_DAYS

    # Open-tie baseline expected daily ENS (MWh/feeder-day): clean realistic R^2 ~ 0.56-0.62
    mu_open = np.exp(
        alpha_arr
        + 1.15 * own_u
        + 0.052 * wind_arr
        + 0.016 * age_arr
        + 0.16 * np.cos(2.0 * np.pi * (doy_arr - 15) / 365.0)
    )
    excess = np.maximum(0.0, lj_arr - TRUE_TIE_KNEE)
    delta_coupled = tie_arr * TRUE_TIE_GAMMA * (excess ** 2) * (1.0 + TRUE_TIE_TEMP_SLOPE * (temp_arr - 10.0))
    mu_total = mu_open + delta_coupled

    # Realistic operational Gamma noise (shape k = 8.0 -> CV = 0.354; R^2_own ~ 0.58)
    gamma_shape = 8.0
    outage_mwh = rng.gamma(shape=gamma_shape, scale=mu_total / gamma_shape)

    # 2028 Consolidation Plan: 210 symmetric peak winter/summer days per substation covering Jan-Mar, Jun-Aug, Oct-Dec
    peak_doys = np.concatenate([np.arange(0, 70), np.arange(166, 236), np.arange(295, 365)])
    assert len(peak_doys) == PLAN_COUPLED_DAYS_2028
    plan_2028 = {"sub_id": [], "own_u": [], "sib_u": [], "l_joint": [], "temp": [], "wind": [], "age": [], "doy": []}
    plan_rng = np.random.default_rng(77028)
    for s in range(N_SUB):
        for d_cal in peak_doys:
            ww = np.cos(2.0 * np.pi * (d_cal - 15) / 365.0)
            sw = np.cos(2.0 * np.pi * (d_cal - 205) / 365.0)
            c_sh = plan_rng.normal(0.0, 0.052)
            t_d = 9.0 - 7.5 * ww + plan_rng.normal(0.0, 2.5)
            w_d = max(4.0, 10.5 + 4.4 * ww + plan_rng.gamma(2.6, 2.1))
            if s < N_SUB - N_TARGETED_SUB:
                bu = (0.46 + 0.078 * max(ww, 0.0) + 0.058 * max(sw, 0.0)) * 1.055
                ua_d = np.clip(bu + c_sh + plan_rng.normal(0.0, 0.042), 0.28, 0.72)
                ub_d = np.clip(bu + 0.85 * c_sh + plan_rng.normal(0.0, 0.042), 0.28, 0.72)
            else:
                # Targeted 4 rural substations: moderate coupled loading (L_joint ~ 0.94..0.98) -> ~70-80 MWh/yr
                ua_d = np.clip((0.465 + 0.055 * sw) * 1.035 + 0.30 * c_sh + plan_rng.normal(0.0, 0.042), 0.26, 0.65)
                ub_d = np.clip((0.465 + 0.055 * ww) * 1.035 - 0.15 * c_sh + plan_rng.normal(0.0, 0.042), 0.26, 0.65)
            lj_d = ua_d + ub_d
            for side in (0, 1):
                plan_2028["sub_id"].append(s)
                plan_2028["own_u"].append(ua_d if side == 0 else ub_d)
                plan_2028["sib_u"].append(ub_d if side == 0 else ua_d)
                plan_2028["l_joint"].append(lj_d)
                plan_2028["temp"].append(t_d)
                plan_2028["wind"].append(w_d)
                plan_2028["age"].append(sub_age[s] + 3.0)
                plan_2028["doy"].append(d_cal)
    for k in plan_2028:
        plan_2028[k] = np.array(plan_2028[k])

    true_plan_inc = (
        TRUE_TIE_GAMMA
        * (np.maximum(0.0, plan_2028["l_joint"] - TRUE_TIE_KNEE) ** 2)
        * (1.0 + TRUE_TIE_TEMP_SLOPE * (plan_2028["temp"] - 10.0))
    )
    is_targ_plan = plan_2028["sub_id"] >= (N_SUB - N_TARGETED_SUB)
    truth_full = float(np.sum(true_plan_inc))
    truth_targeted = float(np.sum(true_plan_inc[is_targ_plan]))

    return {
        "sub_id": sub_id, "fdr_id": fdr_id, "day_id": day_id, "yr_id": yr_id, "doy": doy_arr,
        "own_u": own_u, "sib_u": sib_u, "l_joint": lj_arr, "bus_tie": tie_arr,
        "temp": temp_arr, "wind": wind_arr, "age": age_arr, "outage_mwh": outage_mwh,
        "mu_open": mu_open, "delta_coupled": delta_coupled,
        "plan_2028": plan_2028, "is_targ_plan": is_targ_plan,
        "truth_full": truth_full, "truth_targeted": truth_targeted,
    }


def _s1_base_design(sub_id, own_u, wind, doy):
    n = len(own_u)
    sub_fe = np.zeros((n, N_SUB))
    sub_fe[np.arange(n), sub_id] = 1.0
    c1 = np.cos(2.0 * np.pi * (doy - 15) / 365.0)
    s1 = np.sin(2.0 * np.pi * (doy - 15) / 365.0)
    return np.column_stack([sub_fe, own_u, own_u ** 2, wind, wind ** 2, own_u * wind, c1, s1])


def solve_step1(d1):
    """Golden, 12 defensible variants, shortcuts, and diagnostics for Step 1."""
    sub_id, own_u, sib_u, lj, tie = d1["sub_id"], d1["own_u"], d1["sib_u"], d1["l_joint"], d1["bus_tie"]
    temp, wind, doy, y = d1["temp"], d1["wind"], d1["doy"], d1["outage_mwh"]
    p28, is_targ = d1["plan_2028"], d1["is_targ_plan"]
    n = len(y)

    X_base = _s1_base_design(sub_id, own_u, wind, doy)
    p_lj, p_temp = p28["l_joint"], p28["temp"]

    def _fit_coupled_basis(basis_fn, mask=None, estimator="ols", weight_power=0.0):
        m = np.ones(n, dtype=bool) if mask is None else mask
        B_hist = basis_fn(lj[m], temp[m]) * tie[m, None]
        X = np.hstack([X_base[m], B_hist])
        ym = y[m]
        if estimator == "ols":
            b = _ols(X, ym)
        elif estimator == "wls":
            b0 = _ols(X, ym)
            mu0 = np.maximum(X @ b0, 0.03)
            b = _ols(X, ym, w=1.0 / (mu0 ** weight_power))
        elif estimator == "ridge":
            k_b = B_hist.shape[1]
            pen = np.zeros((X.shape[1], X.shape[1]))
            pen[-k_b:, -k_b:] = 0.05 * np.eye(k_b)
            b = np.linalg.solve(X.T @ X + pen, X.T @ ym)
        else:
            b = _ols(X, ym)
        b_c = b[-B_hist.shape[1]:]
        inc_plan = np.maximum(0.0, basis_fn(p_lj, p_temp) @ b_c)
        hi_m = (tie == 1) & (lj >= 1.00)
        pred_hi = X_base[hi_m] @ b[:-B_hist.shape[1]] + (basis_fn(lj[hi_m], temp[hi_m]) @ b_c)
        hi_bias = float(np.mean(y[hi_m] - pred_hi))
        return float(np.sum(inc_plan)), float(np.sum(inc_plan[is_targ])), hi_bias, b

    def b_cubic(L, T):
        lc = L - 0.70
        return np.column_stack([np.ones_like(L), lc, lc ** 2, lc ** 3, (lc ** 2) * (T - 10.0)])

    def b_cubic_notemp(L, T):
        lc = L - 0.70
        return np.column_stack([np.ones_like(L), lc, lc ** 2, lc ** 3])

    def b_quad_notemp(L, T):
        lc = L - 0.70
        return np.column_stack([np.ones_like(L), lc, lc ** 2])

    def b_hinge(k0):
        def fn(L, T):
            e = np.maximum(0.0, L - k0)
            return np.column_stack([e, e ** 2, (e ** 2) * (T - 10.0)])
        return fn

    def b_bspline(L, T):
        e1 = np.maximum(0.0, L - 0.75) ** 2
        e2 = np.maximum(0.0, L - 0.90) ** 2
        e3 = np.maximum(0.0, L - 1.05) ** 2
        return np.column_stack([np.ones_like(L), L, e1, e2, e3, e1 * (T - 10.0)])

    # Golden: smooth cubic thermal overload model (data-driven, zero hidden constants!)
    g_full, g_targ, g_hi_bias, _ = _fit_coupled_basis(b_cubic, estimator="ols")

    variants = {}
    variants["cubic_ols"] = (g_full, g_targ)
    variants["cubic_wls"] = _fit_coupled_basis(b_cubic, estimator="wls", weight_power=1.0)[:2]
    variants["cubic_wls2"] = _fit_coupled_basis(b_cubic, estimator="wls", weight_power=1.5)[:2]
    variants["cubic_ridge"] = _fit_coupled_basis(b_cubic, estimator="ridge")[:2]
    variants["cubic_notemp"] = _fit_coupled_basis(b_cubic_notemp, estimator="ols")[:2]
    variants["bspline_ols"] = _fit_coupled_basis(b_bspline, estimator="ols")[:2]
    variants["hinge_075"] = _fit_coupled_basis(b_hinge(0.75), estimator="ols")[:2]
    variants["hinge_080"] = _fit_coupled_basis(b_hinge(0.80), estimator="ols")[:2]
    variants["hinge_082"] = _fit_coupled_basis(b_hinge(0.82), estimator="ols")[:2]
    variants["quad_notemp"] = _fit_coupled_basis(b_quad_notemp, estimator="ols")[:2]
    variants["cubic_2022_25"] = _fit_coupled_basis(b_cubic, mask=(d1["yr_id"] >= 1), estimator="ols")[:2]

    open_m = tie == 0
    b_open_only = _ols(X_base[open_m], y[open_m])
    res_coupled = y[~open_m] - X_base[~open_m] @ b_open_only
    b_two_stage = _ols(b_cubic(lj[~open_m], temp[~open_m]), res_coupled)
    inc_ts = np.maximum(0.0, b_cubic(p_lj, p_temp) @ b_two_stage)
    variants["two_stage_resid"] = (float(np.sum(inc_ts)), float(np.sum(inc_ts[is_targ])))

    # Extra defensible rival 1 (log_open_2stage): log-linear open-tie baseline (subFE + own_u + wind + cos1 + sin1,
    # Duan-smeared back to levels) + additive closed-tie cubic L_joint with (T - 15)+ thermal derating
    sub_fe = X_base[:, :N_SUB]
    c1_h = np.cos(2.0 * np.pi * (doy - 15) / 365.0)
    s1_h = np.sin(2.0 * np.pi * (doy - 15) / 365.0)
    X_log_open = np.column_stack([sub_fe, own_u, wind, c1_h, s1_h])
    ly_open_m = np.log(np.maximum(y[open_m], 1e-4))
    b_log_open = _ols(X_log_open[open_m], ly_open_m)
    smear_open = float(np.mean(np.exp(ly_open_m - X_log_open[open_m] @ b_log_open)))
    pred_open_closed = np.exp(X_log_open[~open_m] @ b_log_open) * smear_open
    res_log_coupled = y[~open_m] - pred_open_closed

    def b_cubic_t15(L, T):
        lc = L - 0.70
        return np.column_stack([np.ones_like(L), lc, lc ** 2, lc ** 3, (lc ** 2) * np.maximum(0.0, T - 15.0)])

    b_log_c = _ols(b_cubic_t15(lj[~open_m], temp[~open_m]), res_log_coupled)
    inc_log2s = np.maximum(0.0, b_cubic_t15(p_lj, p_temp) @ b_log_c)
    variants["log_open_2stage"] = (float(np.sum(inc_log2s)), float(np.sum(inc_log2s[is_targ])))

    # Extra defensible rival 2 (linw_cubic_linT): linear-wind baseline (subFE + own_u + own_u^2 + wind + cos1 + sin1)
    # + closed-tie cubic L_joint with linear temperature term
    X_linw = np.column_stack([sub_fe, own_u, own_u ** 2, wind, c1_h, s1_h])

    def b_cubic_linT(L, T):
        lc = L - 0.70
        return np.column_stack([np.ones_like(L), lc, lc ** 2, lc ** 3, (T - 10.0)])

    B_linw_h = b_cubic_linT(lj, temp) * tie[:, None]
    b_linw_all = _ols(np.hstack([X_linw, B_linw_h]), y)
    inc_linw = np.maximum(0.0, b_cubic_linT(p_lj, p_temp) @ b_linw_all[-B_linw_h.shape[1]:])
    variants["linw_cubic_linT"] = (float(np.sum(inc_linw)), float(np.sum(inc_linw[is_targ])))

    # --- Hurried / Rigorous / Shortcuts / Run Routes ---
    b_own = _ols(X_base, y)
    hi_m = (tie == 1) & (lj >= 1.00)
    rig_hi_bias = float(np.mean(y[hi_m] - X_base[hi_m] @ b_own))
    # Exact unmodified pooled sibling_u OLS across all 43,824 rows (88% open -> heavily attenuated!)
    X_sib = np.hstack([X_base, sib_u[:, None]])
    b_sib = _ols(X_sib, y)
    rig_full = max(0.0, float(b_sib[-1] * np.sum(p28["sib_u"])))
    rig_targ = max(0.0, float(b_sib[-1] * np.sum(p28["sib_u"][is_targ])))
    direct_full, direct_targ = 0.0, 0.0

    # One-fact shortcut: flat bus_tie_closed dummy (ignores convex L_joint scaling -> Simpson shoulder mask!)
    X_flat = np.hstack([X_base, tie[:, None]])
    b_flat = _ols(X_flat, y)
    flat_rate = max(0.0, float(b_flat[-1]))
    one_fact_full = flat_rate * len(p_lj)
    one_fact_targ = flat_rate * int(np.sum(is_targ))
    one_fact_hi_bias = float(np.mean(y[hi_m] - X_flat[hi_m] @ b_flat))

    # Over-corrected / generous: apply peak-load coupled excess rate (L_joint >= 1.02) uniformly across all 12 substations
    hi2_m = (tie == 1) & (lj >= 1.02)
    hi_excess_rate = float(np.mean(y[hi2_m] - X_base[hi2_m] @ b_open_only))
    over_full = hi_excess_rate * len(p_lj)
    over_targ = hi_excess_rate * int(np.sum(is_targ))

    # Cutoff route: hard threshold indicator I(tie==1 & L_joint >= 1.05) -> ignores moderate [0.78, 1.05) thermal rise
    cut_ind = ((tie == 1) & (lj >= 1.05)).astype(float)
    X_cut = np.hstack([X_base, cut_ind[:, None]])
    b_cut = _ols(X_cut, y)
    cut_rate = max(0.0, float(b_cut[-1]))
    cutoff_full = cut_rate * float(np.sum(p_lj >= 1.05))
    cutoff_targ = cut_rate * float(np.sum((p_lj >= 1.05) & is_targ))

    # Hedge route: flat tie dummy kept at 50% sensitivity weight
    hedge_full = 0.5 * one_fact_full
    hedge_targ = 0.5 * one_fact_targ

    # Open-tie placebo slope on sibling_u in log space (matching multiplicative open-tie physics; must be ~0)
    X_open_sib = np.hstack([X_base[open_m], sib_u[open_m, None]])
    ly_open = np.log(np.maximum(y[open_m], 1e-4))
    b_open_sib = _ols(X_open_sib, ly_open)
    r_open_sib = ly_open - X_open_sib @ b_open_sib
    se_open_sib = float(np.sqrt(np.mean(r_open_sib ** 2) * np.linalg.inv(X_open_sib.T @ X_open_sib)[-1, -1]))
    placebo_t = float(b_open_sib[-1] / se_open_sib)

    # Extra cutoff free-settings (L_joint >= 1.00 and L_joint >= 1.10)
    def _cut_at(thr):
        ci = ((tie == 1) & (lj >= thr)).astype(float)
        bc = _ols(np.hstack([X_base, ci[:, None]]), y)
        cr = max(0.0, float(bc[-1]))
        return cr * float(np.sum(p_lj >= thr)), cr * float(np.sum((p_lj >= thr) & is_targ))

    cut_100 = _cut_at(1.00)
    cut_110 = _cut_at(1.10)

    raw_open_mean = float(np.mean(y[open_m]))
    raw_tie_mean = float(np.mean(y[~open_m]))
    r2_own = float(1.0 - np.var(y - X_base @ b_own) / np.var(y))

    # Deterministic 5-fold CV R^2 (seed = 42) on own-feeder model
    cv_rng = np.random.default_rng(42)
    perm = cv_rng.permutation(n)
    folds = np.array_split(perm, 5)
    oof_pred = np.empty(n)
    for fi in range(5):
        va = folds[fi]
        tr = np.concatenate([folds[j] for j in range(5) if j != fi])
        b_cv = _ols(X_base[tr], y[tr])
        oof_pred[va] = X_base[va] @ b_cv
    cv_r2_own = float(1.0 - np.sum((y - oof_pred) ** 2) / np.sum((y - np.mean(y)) ** 2))

    return {
        "golden": (g_full, g_targ),
        "variants": variants,
        "rigorous": (rig_full, rig_targ),
        "direct": (direct_full, direct_targ),
        "one_fact": (one_fact_full, one_fact_targ),
        "over": (over_full, over_targ),
        "cutoff": (cutoff_full, cutoff_targ),
        "cutoff_100": cut_100,
        "cutoff_110": cut_110,
        "hedge": (hedge_full, hedge_targ),
        "hedge_25": (0.25 * one_fact_full, 0.25 * one_fact_targ),
        "hedge_75": (0.75 * one_fact_full, 0.75 * one_fact_targ),
        "diag": {
            "g_hi_bias": abs(g_hi_bias),
            "rig_hi_bias": abs(rig_hi_bias),
            "one_fact_hi_bias": abs(one_fact_hi_bias),
            "open_sib_placebo_t": placebo_t,
            "raw_open_mean": raw_open_mean,
            "raw_tie_mean": raw_tie_mean,
            "r2_own": r2_own,
            "cv_r2_own": cv_r2_own,
        },
    }


# ---------------------------------------------------------------------------
# STEP 2: Preventive Corridor Maintenance 3-Lag IV (endogenous_supply_instrument)
# ---------------------------------------------------------------------------
def simulate_step2(rng):
    """Simulate 96 overhead + 32 underground feeders across 16 municipalities x 20 quarters."""
    n_fdr = N_COAST + N_INLAND + N_UG
    is_coast = np.arange(n_fdr) < N_COAST
    is_inland = (np.arange(n_fdr) >= N_COAST) & (np.arange(n_fdr) < N_COAST + N_INLAND)
    is_ug = np.arange(n_fdr) >= (N_COAST + N_INLAND)
    mun_of_fdr = np.arange(n_fdr) % N_MUN

    # Exogenous municipal road-occupation & shelterbelt pruning permit quotas Z_{m,t}
    Z_mun = np.zeros((N_MUN, N_QTR))
    for m in range(N_MUN):
        z = rng.normal(0.0, 1.0)
        for t in range(N_QTR):
            z = 0.08 * z + rng.normal(0.0, 1.0)
            Z_mun[m, t] = z
    Z_mun = (Z_mun - Z_mun.mean()) / Z_mun.std()

    W = rng.normal(0.0, 1.0, size=(n_fdr, N_QTR))

    # Persistent unobserved feeder degradation / storm-stress u_{i,t} (AR(1) rho = 0.45)
    u = np.zeros((n_fdr, N_QTR))
    for i in range(n_fdr):
        ui = rng.normal(0.0, 2.40)
        for t in range(N_QTR):
            ui = 0.45 * ui + rng.normal(0.0, 2.20)
            u[i, t] = ui

    mu_m = rng.uniform(5.8, 8.6, size=n_fdr)
    delta_m = rng.normal(0.0, 0.25, size=N_QTR)
    alpha_y = np.where(is_coast, rng.uniform(26.0, 34.0, size=n_fdr),
                       np.where(is_inland, rng.uniform(20.0, 27.0, size=n_fdr),
                                rng.uniform(8.0, 20.5, size=n_fdr)))
    gamma_y = 1.6 * np.cos(2.0 * np.pi * np.arange(N_QTR) / 4.0) + rng.normal(0.0, 0.45, size=N_QTR)

    # Reactive emergency fault repair CROWDS OUT preventive maintenance when u_{i,t} > 0!
    Z_fdr = Z_mun[mun_of_fdr, :]
    pi_z = np.where(is_ug, 0.0, 0.72)[:, None]
    crowd_out = np.where(is_ug, -0.10, -0.32)[:, None]
    M = np.maximum(
        0.8,
        mu_m[:, None] + delta_m[None, :] + pi_z * Z_fdr + crowd_out * u + rng.normal(0.0, 0.34, size=(n_fdr, N_QTR)),
    )

    Y = np.zeros((n_fdr, N_QTR))
    eps = rng.normal(0.0, 0.90, size=(n_fdr, N_QTR))
    for i in range(n_fdr):
        b = TRUE_BETA_COAST if is_coast[i] else (TRUE_BETA_INLAND if is_inland[i] else np.zeros(3))
        for t in range(N_QTR):
            m0 = M[i, t]
            m1 = M[i, t - 1] if t >= 1 else M[i, 0]
            m2 = M[i, t - 2] if t >= 2 else M[i, 0]
            Y[i, t] = max(
                0.2,
                alpha_y[i] + gamma_y[t] + 1.35 * W[i, t]
                + b[0] * m0 + b[1] * m1 + b[2] * m2
                + u[i, t] + eps[i, t],
            )

    truth_coast = float(-np.sum(TRUE_BETA_COAST) * PLAN_MAINT_COAST_UNITS)
    truth_inland = float(-np.sum(TRUE_BETA_INLAND) * PLAN_MAINT_INLAND_UNITS)

    return {
        "Y": Y, "M": M, "Z_fdr": Z_fdr, "W": W,
        "is_coast": is_coast, "is_inland": is_inland, "is_ug": is_ug,
        "mun_of_fdr": mun_of_fdr,
        "truth_coast": truth_coast, "truth_inland": truth_inland,
    }


def _step2_zone_arrays(d2, fdr_mask, t_start=2, t_end=N_QTR, n_lags=3):
    idxs = np.where(fdr_mask)[0]
    n_u = len(idxs)
    t_len = t_end - t_start
    n = n_u * t_len
    y = np.empty(n)
    w = np.empty(n)
    M_lags = np.empty((n, n_lags))
    Z_lags = np.empty((n, n_lags))
    u_idx = np.empty(n, dtype=int)
    t_idx = np.empty(n, dtype=int)
    m_idx = np.empty(n, dtype=int)
    k = 0
    for ui, f in enumerate(idxs):
        for ti, t in enumerate(range(t_start, t_end)):
            y[k] = d2["Y"][f, t]
            w[k] = d2["W"][f, t]
            for lg in range(n_lags):
                M_lags[k, lg] = d2["M"][f, t - lg]
                Z_lags[k, lg] = d2["Z_fdr"][f, t - lg]
            u_idx[k] = ui
            t_idx[k] = ti
            m_idx[k] = d2["mun_of_fdr"][f]
            k += 1
    return y, M_lags, Z_lags, w, u_idx, t_idx, m_idx, n_u, t_len


def solve_step2(d2):
    """Golden 3-lag TWFE 2SLS, 12 defensible IV variants, shortcuts, and diagnostics."""

    def fit_zone_2sls(fdr_mask, t_start=2, t_end=N_QTR, n_lags=3, method="2sls", include_w=True, use_mun_fe=False):
        y, M_l, Z_l, w, u_i, t_i, m_i, n_u, t_len = _step2_zone_arrays(
            d2, fdr_mask, t_start=t_start, t_end=t_end, n_lags=n_lags
        )
        grp_i = m_i if use_mun_fe else u_i
        n_grp = N_MUN if use_mun_fe else n_u
        y_d = _demean_twfe(y, grp_i, t_i, n_grp, t_len)
        M_d = _demean_twfe(M_l, grp_i, t_i, n_grp, t_len)
        Z_d = _demean_twfe(Z_l, grp_i, t_i, n_grp, t_len)
        W_d = _demean_twfe(w, grp_i, t_i, n_grp, t_len)[:, None] if include_w else np.zeros((len(y), 0))

        if method == "2sls":
            b, r = _iv_2sls(y_d, M_d, W_d, Z_d)
        elif method == "liml":
            b = _iv_liml(y_d, M_d, W_d, Z_d)
            r = y_d - np.hstack([M_d, W_d]) @ b
        elif method == "gmm":
            b = _iv_gmm_cluster(y_d, M_d, W_d, Z_d, m_i)
            r = y_d - np.hstack([M_d, W_d]) @ b
        elif method == "huber_iv":
            _, r0 = _iv_2sls(y_d, M_d, W_d, Z_d)
            mad = np.median(np.abs(r0 - np.median(r0))) * 1.4826 + 1e-9
            u_r = np.abs(r0) / (1.5 * mad)
            wt = np.where(u_r <= 1.0, 1.0, 1.0 / u_r)
            b, r = _iv_2sls(y_d, M_d, W_d, Z_d, w=wt)
        elif method == "trim_iv":
            _, r0 = _iv_2sls(y_d, M_d, W_d, Z_d)
            q96 = np.quantile(np.abs(r0), 0.96)
            wt = (np.abs(r0) <= q96).astype(float)
            b, r = _iv_2sls(y_d, M_d, W_d, Z_d, w=wt)
        elif method == "rf_wald":
            X_rf = np.hstack([Z_d, W_d]) if include_w else Z_d
            b_rf = _ols(X_rf, y_d)[:n_lags]
            b_fs = _ols(X_rf, M_d[:, 0])[0]
            return float(-np.sum(b_rf) / b_fs), b_rf, b_fs
        elif method == "fd_iv":
            # First-differenced 3-lag 2SLS (removes feeder FE by t - (t-1) instead of within-demeaning)
            y1, M1, Z1, w1, u1, t1, _, _, _ = _step2_zone_arrays(d2, fdr_mask, t_start=t_start, t_end=t_end, n_lags=n_lags)
            # Build within-unit first differences
            keep = t1 > 0
            dy = y1[keep] - y1[np.where(keep)[0] - 1]
            dM = M1[keep] - M1[np.where(keep)[0] - 1]
            dZ = Z1[keep] - Z1[np.where(keep)[0] - 1]
            dw = w1[keep] - w1[np.where(keep)[0] - 1]
            dt = t1[keep] - 1
            # Demean by quarter
            nt = int(dt.max()) + 1
            for q in range(nt):
                qm = dt == q
                dy[qm] -= dy[qm].mean()
                dM[qm] -= dM[qm].mean(axis=0)
                dZ[qm] -= dZ[qm].mean(axis=0)
                dw[qm] -= dw[qm].mean()
            b, r = _iv_2sls(dy, dM, dw[:, None], dZ)
            return float(-np.sum(b[:n_lags])), b, r
        elif method == "ols_dl":
            X = np.hstack([M_d, W_d]) if include_w else M_d
            b = _ols(X, y_d)
            r = y_d - X @ b
        elif method == "ols_lag0":
            X = np.hstack([M_d[:, :1], W_d]) if include_w else M_d[:, :1]
            b = _ols(X, y_d)
            return float(-b[0]), b, y_d - X @ b
        elif method == "iv_lag0":
            b, r = _iv_2sls(y_d, M_d[:, :1], W_d, Z_d[:, :1])
            return float(-b[0]), b, r
        else:
            b, r = _iv_2sls(y_d, M_d, W_d, Z_d)

        return float(-np.sum(b[:n_lags])), b, r

    g_c_slope, _, _ = fit_zone_2sls(d2["is_coast"], method="2sls")
    g_i_slope, _, _ = fit_zone_2sls(d2["is_inland"], method="2sls")
    g_coast = g_c_slope * PLAN_MAINT_COAST_UNITS
    g_inland = g_i_slope * PLAN_MAINT_INLAND_UNITS

    # 12 defensible distributed-lag IV variants (all structurally consistent on the linear panel!)
    variants = {}
    variants["twfe_2sls_3lag"] = (g_coast, g_inland)
    variants["liml_3lag"] = (
        fit_zone_2sls(d2["is_coast"], method="liml")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="liml")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["gmm_cluster"] = (
        fit_zone_2sls(d2["is_coast"], method="gmm")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="gmm")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["huber_2sls"] = (
        fit_zone_2sls(d2["is_coast"], method="huber_iv")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="huber_iv")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["trim_2sls"] = (
        fit_zone_2sls(d2["is_coast"], method="trim_iv")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="trim_iv")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["no_weather_2sls"] = (
        fit_zone_2sls(d2["is_coast"], method="2sls", include_w=False)[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="2sls", include_w=False)[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["mun_fe_2sls"] = (
        fit_zone_2sls(d2["is_coast"], method="2sls", use_mun_fe=True)[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="2sls", use_mun_fe=True)[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["rf_wald_3lag"] = (
        fit_zone_2sls(d2["is_coast"], method="rf_wald")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="rf_wald")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["twfe_2sls_4lag"] = (
        fit_zone_2sls(d2["is_coast"], t_start=3, n_lags=4, method="2sls")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], t_start=3, n_lags=4, method="2sls")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["twfe_liml_4lag"] = (
        fit_zone_2sls(d2["is_coast"], t_start=3, n_lags=4, method="liml")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], t_start=3, n_lags=4, method="liml")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["sub_2022_25_2sls"] = (
        fit_zone_2sls(d2["is_coast"], t_start=4, n_lags=3, method="2sls")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], t_start=4, n_lags=3, method="2sls")[0] * PLAN_MAINT_INLAND_UNITS,
    )
    variants["first_diff_2sls"] = (
        fit_zone_2sls(d2["is_coast"], method="fd_iv")[0] * PLAN_MAINT_COAST_UNITS,
        fit_zone_2sls(d2["is_inland"], method="fd_iv")[0] * PLAN_MAINT_INLAND_UNITS,
    )

    # --- Hurried / Rigorous / Shortcuts / Run Routes ---
    # 1. Rigorous: 3-lag TWFE Distributed-Lag OLS (plausible negative sign, beats 2SLS in 5-fold CV!)
    rig_c_slope, _, _ = fit_zone_2sls(d2["is_coast"], method="ols_dl")
    rig_i_slope, _, _ = fit_zone_2sls(d2["is_inland"], method="ols_dl")
    rig_coast = rig_c_slope * PLAN_MAINT_COAST_UNITS
    rig_inland = rig_i_slope * PLAN_MAINT_INLAND_UNITS

    # 2. Direct: raw cross-sectional/pooled contemporaneous OLS (strongly negative via crowd-out!)
    dir_c_slope, _, _ = fit_zone_2sls(d2["is_coast"], method="ols_lag0")
    dir_i_slope, _, _ = fit_zone_2sls(d2["is_inland"], method="ols_lag0")
    dir_coast = dir_c_slope * PLAN_MAINT_COAST_UNITS
    dir_inland = dir_i_slope * PLAN_MAINT_INLAND_UNITS

    # 3. One-fact shortcut: same-period lag-0 2SLS (instruments M_t with Z_t, misses lags 1 & 2!)
    of_c_slope, _, _ = fit_zone_2sls(d2["is_coast"], method="iv_lag0")
    of_i_slope, _, _ = fit_zone_2sls(d2["is_inland"], method="iv_lag0")
    one_fact_coast = of_c_slope * PLAN_MAINT_COAST_UNITS
    one_fact_inland = of_i_slope * PLAN_MAINT_INLAND_UNITS

    # 4. Over-corrected side: lag-0 IV (flips P2 below 0 -> REJECT)
    over_coast, over_inland = one_fact_coast, one_fact_inland

    # 5. Cutoff route: drop top-15% high-outage quarters and fit DL-OLS
    def fit_cutoff_ols(fdr_mask):
        y, M_l, _, w, u_i, t_i, _, n_u, t_len = _step2_zone_arrays(d2, fdr_mask, t_start=2, n_lags=3)
        keep = y <= np.quantile(y, 0.85)
        y_d = _demean_twfe(y[keep], u_i[keep], t_i[keep], n_u, t_len)
        M_d = _demean_twfe(M_l[keep], u_i[keep], t_i[keep], n_u, t_len)
        W_d = _demean_twfe(w[keep], u_i[keep], t_i[keep], n_u, t_len)[:, None]
        b = _ols(np.hstack([M_d, W_d]), y_d)
        return float(-np.sum(b[:3]))
    cutoff_coast = fit_cutoff_ols(d2["is_coast"]) * PLAN_MAINT_COAST_UNITS
    cutoff_inland = fit_cutoff_ols(d2["is_inland"]) * PLAN_MAINT_INLAND_UNITS

    # 6. Hedge route: midpoint between DL-OLS and Lag-0 OLS (keeps IV only as sensitivity)
    hedge_coast = 0.5 * (rig_coast + dir_coast)
    hedge_inland = 0.5 * (rig_inland + dir_inland)

    def iv_diagnostics(fdr_mask):
        y, M_l, Z_l, w, u_i, t_i, _, n_u, t_len = _step2_zone_arrays(d2, fdr_mask, t_start=2, n_lags=3)
        y_d = _demean_twfe(y, u_i, t_i, n_u, t_len)
        M_d = _demean_twfe(M_l, u_i, t_i, n_u, t_len)
        Z_d = _demean_twfe(Z_l, u_i, t_i, n_u, t_len)
        W_d = _demean_twfe(w, u_i, t_i, n_u, t_len)[:, None]
        X_fs = np.hstack([Z_d[:, :1], W_d])
        b_fs = _ols(X_fs, M_d[:, 0])
        r_fs = M_d[:, 0] - X_fs @ b_fs
        se_fs = float(np.sqrt(np.mean(r_fs ** 2) * np.linalg.inv(X_fs.T @ X_fs)[0, 0]))
        f_stat = float((b_fs[0] / se_fs) ** 2)
        V_hat = M_d - np.hstack([Z_d, W_d]) @ _ols(np.hstack([Z_d, W_d]), M_d)
        X_wh = np.hstack([M_d, V_hat, W_d])
        b_wh = _ols(X_wh, y_d)
        r_wh = y_d - X_wh @ b_wh
        se_v0 = float(np.sqrt(np.mean(r_wh ** 2) * np.linalg.inv(X_wh.T @ X_wh)[3, 3]))
        wh_t = float(b_wh[3] / se_v0)
        b_rf = _ols(np.hstack([Z_d, W_d]), y_d)[:3]
        rf_obs = float(np.sum(b_rf))
        X_ols = np.hstack([M_d, W_d])
        r_ols = y_d - X_ols @ _ols(X_ols, y_d)
        r2_within = float(1.0 - np.var(r_ols) / np.var(y_d))
        return f_stat, wh_t, rf_obs, float(b_fs[0]), r2_within

    fs_f_c, wh_t_c, rf_obs_c, pi_c, r2_c = iv_diagnostics(d2["is_coast"])
    fs_f_i, wh_t_i, rf_obs_i, pi_i, r2_i = iv_diagnostics(d2["is_inland"])

    # Underground cable reduced-form placebo (must be ~0)
    y_u, _, Z_u, w_u, u_u, t_u, _, nu_u, tl_u = _step2_zone_arrays(d2, d2["is_ug"], t_start=2, n_lags=3)
    yu_d = _demean_twfe(y_u, u_u, t_u, nu_u, tl_u)
    Zu_d = _demean_twfe(Z_u, u_u, t_u, nu_u, tl_u)
    Wu_d = _demean_twfe(w_u, u_u, t_u, nu_u, tl_u)[:, None]
    Xu_rf = np.hstack([Zu_d, Wu_d])
    bu_rf = _ols(Xu_rf, yu_d)
    ru_rf = yu_d - Xu_rf @ bu_rf
    cov_u = np.mean(ru_rf ** 2) * np.linalg.inv(Xu_rf.T @ Xu_rf)
    c_vec = np.array([1.0, 1.0, 1.0, 0.0])
    ug_placebo_t = float((c_vec @ bu_rf) / np.sqrt(c_vec @ cov_u @ c_vec))

    rf_g_err = abs((-g_c_slope * pi_c) - rf_obs_c)
    rf_rig_err = abs((-rig_c_slope * pi_c) - rf_obs_c)
    rf_of_err = abs((-of_c_slope * pi_c) - rf_obs_c)

    return {
        "golden": (g_coast, g_inland),
        "variants": variants,
        "rigorous": (rig_coast, rig_inland),
        "direct": (dir_coast, dir_inland),
        "one_fact": (one_fact_coast, one_fact_inland),
        "over": (over_coast, over_inland),
        "cutoff": (cutoff_coast, cutoff_inland),
        "hedge": (hedge_coast, hedge_inland),
        "diag": {
            "fs_f_coast": fs_f_c, "fs_f_inland": fs_f_i,
            "wh_t_coast": wh_t_c, "wh_t_inland": wh_t_i,
            "ug_placebo_t": ug_placebo_t,
            "r2_within_coast": r2_c, "r2_within_inland": r2_i,
            "rf_g_err": rf_g_err, "rf_rig_err": rf_rig_err, "rf_of_err": rf_of_err,
            "rf_obs_coast": rf_obs_c, "pi_coast": pi_c,
        },
    }


# ---------------------------------------------------------------------------
# STEP 3: Storm Outage Gross Add-Back & Mobile GenSet Fleet Value
#         (outcome_carries_policy_under_review)
# ---------------------------------------------------------------------------
def simulate_step3(rng):
    """Simulate 2 storm corridors x 1,826 days + Mobile GenSet T+1 run ledger."""
    yr, doy = _calendar_2021_2025()
    load_idx = LOAD_IDX_BY_YEAR[yr]
    trailers = np.array([TRAILERS_BY_YEAR[int(y)] for y in yr], dtype=float)
    fleet_cap = trailers * TRAILER_CAP_PER_UNIT_ZONE

    p_gale = 0.14 + 0.16 * np.maximum(0.0, np.cos(2.0 * np.pi * (doy - 340) / 365.0))
    act_gale = rng.random(N_DAYS) < p_gale
    S_gale = np.where(act_gale, rng.gamma(shape=1.9, scale=4.2, size=N_DAYS), 0.0)

    p_sleet = 0.08 + 0.21 * np.maximum(0.0, np.cos(2.0 * np.pi * (doy - 35) / 365.0))
    act_sleet = rng.random(N_DAYS) < p_sleet
    S_sleet = np.where(act_sleet, rng.gamma(shape=1.8, scale=3.6, size=N_DAYS), 0.0)

    g_shape = 7.5
    mu_gale_base = np.where(act_gale, 0.70 + 0.62 * S_gale + 0.018 * (S_gale ** 2), 0.0)
    mu_sleet_base = np.where(act_sleet, 0.55 + 0.65 * S_sleet + 0.020 * (S_sleet ** 2), 0.0)

    G_gale = np.where(act_gale, rng.gamma(g_shape, (load_idx * mu_gale_base) / g_shape), 0.0)
    G_sleet = np.where(act_sleet, rng.gamma(g_shape, (load_idx * mu_sleet_base) / g_shape), 0.0)

    # Daily depot dispatch readiness varies naturally in [0.76, 1.00] (mean 0.90) due to depot maintenance rotations,
    # creating clean within-severity exogenous variation that identifies the exact T+1 add-back clock!
    avail_g = rng.uniform(0.76, 1.00, size=N_DAYS)
    avail_s = rng.uniform(0.76, 1.00, size=N_DAYS)
    avail_g = avail_g * (GENSET_DISPATCH_AVAIL_MEAN / np.mean(avail_g))
    avail_s = avail_s * (GENSET_DISPATCH_AVAIL_MEAN / np.mean(avail_s))
    avail_g = np.clip(avail_g, 0.72, 1.00)
    avail_s = np.clip(avail_s, 0.72, 1.00)

    M_gale = np.where(act_gale, np.minimum(ISLANDING_REACH_CAP * G_gale, fleet_cap * avail_g), 0.0)
    M_sleet = np.where(act_sleet, np.minimum(ISLANDING_REACH_CAP * G_sleet, fleet_cap * avail_s), 0.0)

    # Regulatory reported net storm ENS (ALREADY NET OF MOBILE GENSET MITIGATION!)
    R_gale = np.maximum(0.0, G_gale - M_gale)
    R_sleet = np.maximum(0.0, G_sleet - M_sleet)

    eff_g = rng.uniform(0.85, 0.91, size=N_DAYS)
    eff_s = rng.uniform(0.85, 0.91, size=N_DAYS)
    emerg_term_g_settled = np.zeros(N_DAYS)
    emerg_term_s_settled = np.zeros(N_DAYS)
    emerg_eff_g_settled = np.full(N_DAYS, GENSET_DELIV_EFF_MEAN)
    emerg_eff_s_settled = np.full(N_DAYS, GENSET_DELIV_EFF_MEAN)
    emerg_term_g_settled[1:] = M_gale[:-1] / eff_g[:-1]
    emerg_term_s_settled[1:] = M_sleet[:-1] / eff_s[:-1]
    emerg_eff_g_settled[1:] = eff_g[:-1]
    emerg_eff_s_settled[1:] = eff_s[:-1]
    last_day_term_g = float(M_gale[-1] / eff_g[-1])
    last_day_eff_g = float(eff_g[-1])
    last_day_term_s = float(M_sleet[-1] / eff_s[-1])
    last_day_eff_s = float(eff_s[-1])

    ex_mask_g = (~act_gale) & (rng.random(N_DAYS) < 0.22)
    ex_mask_s = (~act_sleet) & (rng.random(N_DAYS) < 0.22)
    exercise_term_g = np.where(ex_mask_g, rng.gamma(3.0, 0.68, size=N_DAYS) * (trailers / 18.0), 0.0)
    exercise_term_s = np.where(ex_mask_s, rng.gamma(3.0, 0.56, size=N_DAYS) * (trailers / 18.0), 0.0)

    yrs_span = N_DAYS / 365.25
    mc_rng = np.random.default_rng(99028)
    cap28 = PLAN_TRAILERS_P3 * TRAILER_CAP_PER_UNIT_ZONE * GENSET_DISPATCH_AVAIL_MEAN
    cap18 = PLAN_TRAILERS_P4 * TRAILER_CAP_PER_UNIT_ZONE * GENSET_DISPATCH_AVAIL_MEAN
    t_gale_list, t_sleet_list, t_off28_list, t_off18_list = [], [], [], []
    for _ in range(25):
        gg = np.where(act_gale, mc_rng.gamma(g_shape, (LOAD_IDX_2028 * mu_gale_base) / g_shape), 0.0)
        gs = np.where(act_sleet, mc_rng.gamma(g_shape, (LOAD_IDX_2028 * mu_sleet_base) / g_shape), 0.0)
        t_gale_list.append(np.sum(gg) / yrs_span)
        t_sleet_list.append(np.sum(gs) / yrs_span)
        t_off28_list.append(
            (np.sum(np.minimum(ISLANDING_REACH_CAP * gg, cap28)) + np.sum(np.minimum(ISLANDING_REACH_CAP * gs, cap28)))
            / yrs_span
        )
        t_off18_list.append(
            (np.sum(np.minimum(ISLANDING_REACH_CAP * gg, cap18)) + np.sum(np.minimum(ISLANDING_REACH_CAP * gs, cap18)))
            / yrs_span
        )

    return {
        "yr": yr, "load_idx": load_idx, "trailers": trailers, "fleet_cap": fleet_cap,
        "act_gale": act_gale, "act_sleet": act_sleet, "S_gale": S_gale, "S_sleet": S_sleet,
        "G_gale": G_gale, "G_sleet": G_sleet, "M_gale": M_gale, "M_sleet": M_sleet,
        "R_gale": R_gale, "R_sleet": R_sleet,
        "emerg_term_g_settled": emerg_term_g_settled, "emerg_term_s_settled": emerg_term_s_settled,
        "emerg_eff_g_settled": emerg_eff_g_settled, "emerg_eff_s_settled": emerg_eff_s_settled,
        "last_day_term_g": last_day_term_g, "last_day_eff_g": last_day_eff_g,
        "last_day_term_s": last_day_term_s, "last_day_eff_s": last_day_eff_s,
        "exercise_term_g": exercise_term_g, "exercise_term_s": exercise_term_s,
        "truth_gale": float(np.mean(t_gale_list)),
        "truth_sleet": float(np.mean(t_sleet_list)),
        "truth_off28": float(np.mean(t_off28_list)),
        "truth_off18": float(np.mean(t_off18_list)),
    }


def solve_step3(d3):
    """Golden T+1 aligned add-back + storm replay, 12 defensible variants, shortcuts, diagnostics."""
    yr, load_idx = d3["yr"], d3["load_idx"]
    act_g, act_s = d3["act_gale"], d3["act_sleet"]
    Sg, Ss = d3["S_gale"], d3["S_sleet"]
    Rg, Rs = d3["R_gale"], d3["R_sleet"]
    yrs_span = N_DAYS / 365.25
    cap28 = PLAN_TRAILERS_P3 * TRAILER_CAP_PER_UNIT_ZONE * GENSET_DISPATCH_AVAIL_MEAN
    cap18 = PLAN_TRAILERS_P4 * TRAILER_CAP_PER_UNIT_ZONE * GENSET_DISPATCH_AVAIL_MEAN

    M_rec_g = np.zeros(N_DAYS)
    M_rec_s = np.zeros(N_DAYS)
    M_rec_g[:-1] = d3["emerg_term_g_settled"][1:] * d3["emerg_eff_g_settled"][1:]
    M_rec_g[-1] = d3["last_day_term_g"] * d3["last_day_eff_g"]
    M_rec_s[:-1] = d3["emerg_term_s_settled"][1:] * d3["emerg_eff_s_settled"][1:]
    M_rec_s[-1] = d3["last_day_term_s"] * d3["last_day_eff_s"]

    G_rec_g = Rg + M_rec_g
    G_rec_s = Rs + M_rec_s

    def eval_empirical_replay(Gg, Gs, yr_mask=None):
        m = np.ones(N_DAYS, dtype=bool) if yr_mask is None else yr_mask
        span = float(np.sum(m)) / 365.25
        g28 = Gg[m] * (LOAD_IDX_2028 / load_idx[m])
        s28 = Gs[m] * (LOAD_IDX_2028 / load_idx[m])
        off28 = (np.sum(np.minimum(ISLANDING_REACH_CAP * g28, cap28)) + np.sum(np.minimum(ISLANDING_REACH_CAP * s28, cap28))) / span
        off18 = (np.sum(np.minimum(ISLANDING_REACH_CAP * g28, cap18)) + np.sum(np.minimum(ISLANDING_REACH_CAP * s28, cap18))) / span
        return float(np.sum(g28) / span), float(np.sum(s28) / span), float(off28), float(off18)

    def eval_parametric(Gg, Gs, form="quad_ols", yr_mask=None):
        m = np.ones(N_DAYS, dtype=bool) if yr_mask is None else yr_mask
        span = float(np.sum(m)) / 365.25

        def fit_corridor(G_arr, S_arr, act_arr):
            am = m & act_arr
            y_norm = G_arr[am] / load_idx[am]
            Sa = S_arr[am]
            if form == "noint_quad":
                X = np.column_stack([Sa, Sa ** 2])
                b = _ols(X, y_norm)
                mu_hat = np.maximum(0.05, X @ b)
            elif form == "quad_ols":
                X = np.column_stack([np.ones_like(Sa), Sa, Sa ** 2])
                b = _ols(X, y_norm)
                mu_hat = np.maximum(0.05, X @ b)
            elif form == "cubic_ols":
                X = np.column_stack([np.ones_like(Sa), Sa, Sa ** 2, Sa ** 3])
                b = _ols(X, y_norm)
                mu_hat = np.maximum(0.05, X @ b)
            elif form == "sqrt_ols":
                X = np.column_stack([np.ones_like(Sa), np.sqrt(Sa), Sa, Sa ** 2])
                b = _ols(X, y_norm)
                mu_hat = np.maximum(0.05, X @ b)
            elif form == "spline_ols":
                k1 = np.median(Sa)
                X = np.column_stack([np.ones_like(Sa), Sa, np.maximum(0.0, Sa - k1), np.maximum(0.0, Sa - k1) ** 2])
                b = _ols(X, y_norm)
                mu_hat = np.maximum(0.05, X @ b)
            elif form == "quad_wls":
                X = np.column_stack([np.ones_like(Sa), Sa, Sa ** 2])
                b0 = _ols(X, y_norm)
                mu0 = np.maximum(0.05, X @ b0)
                b = _ols(X, y_norm, w=1.0 / (mu0 ** 1.5))
                mu_hat = np.maximum(0.05, X @ b)
            elif form == "gamma_glm":
                X = np.column_stack([np.ones_like(Sa), np.log1p(Sa), Sa])
                b = _gamma_glm_irls(X, y_norm)
                mu_hat = np.exp(X @ b)
            elif form == "gamma_glm_quad":
                X = np.column_stack([np.ones_like(Sa), Sa, Sa ** 2])
                b = _gamma_glm_irls(X, y_norm)
                mu_hat = np.exp(X @ b)
            elif form == "log_duan":
                X = np.column_stack([np.ones_like(Sa), np.log1p(Sa), Sa])
                b = _ols(X, np.log(np.maximum(y_norm, 0.05)))
                res = np.log(np.maximum(y_norm, 0.05)) - X @ b
                smear = float(np.mean(np.exp(res)))
                mu_hat = np.exp(X @ b) * smear
            else:
                X = np.column_stack([Sa, Sa ** 2])
                b = _ols(X, y_norm)
                mu_hat = np.maximum(0.05, X @ b)

            # Mean-1 normalized 19-point empirical multiplicative quadrature (strictly unbiased in expectation!)
            ratios = y_norm / mu_hat
            q_pts = np.quantile(ratios, np.linspace(0.05, 0.95, 19))
            q_pts = q_pts / float(np.mean(q_pts))
            g_pred_28 = LOAD_IDX_2028 * mu_hat[:, None] * q_pts[None, :]
            tot_gross = float(np.sum(np.mean(g_pred_28, axis=1)) / span)
            o28 = float(np.sum(np.mean(np.minimum(ISLANDING_REACH_CAP * g_pred_28, cap28), axis=1)) / span)
            o18 = float(np.sum(np.mean(np.minimum(ISLANDING_REACH_CAP * g_pred_28, cap18), axis=1)) / span)
            return tot_gross, o28, o18

        gg, o28g, o18g = fit_corridor(Gg, Sg, act_g)
        gs, o28s, o18s = fit_corridor(Gs, Ss, act_s)
        return gg, gs, o28g + o28s, o18g + o18s

    # Primary Golden: Direct 5-year empirical storm replay after T+1 aligned emergency-islanding add-back
    # (closed-form, strictly unbiased, zero parametric floor or quadrature tuning constants!)
    g_gale, g_sleet, g_off28, g_off18 = eval_empirical_replay(G_rec_g, G_rec_s)

    M_mean_eff_g = np.zeros(N_DAYS)
    M_mean_eff_s = np.zeros(N_DAYS)
    M_mean_eff_g[:-1] = d3["emerg_term_g_settled"][1:] * GENSET_DELIV_EFF_MEAN
    M_mean_eff_g[-1] = d3["last_day_term_g"] * GENSET_DELIV_EFF_MEAN
    M_mean_eff_s[:-1] = d3["emerg_term_s_settled"][1:] * GENSET_DELIV_EFF_MEAN
    M_mean_eff_s[-1] = d3["last_day_term_s"] * GENSET_DELIV_EFF_MEAN

    # 12 defensible add-back variants (non-parametric replay + mean-1 normalized parametric storm models)
    variants = {}
    variants["empirical_replay"] = (g_gale, g_sleet, g_off28, g_off18)
    variants["emp_replay_22_25"] = eval_empirical_replay(G_rec_g, G_rec_s, yr_mask=(yr >= 1))
    variants["mean_eff_replay"] = eval_empirical_replay(Rg + M_mean_eff_g, Rs + M_mean_eff_s)
    variants["noint_quad_norm"] = eval_parametric(G_rec_g, G_rec_s, form="noint_quad")
    variants["quad_ols_norm"] = eval_parametric(G_rec_g, G_rec_s, form="quad_ols")
    variants["cubic_ols_norm"] = eval_parametric(G_rec_g, G_rec_s, form="cubic_ols")
    variants["sqrt_ols_norm"] = eval_parametric(G_rec_g, G_rec_s, form="sqrt_ols")
    variants["spline_ols_norm"] = eval_parametric(G_rec_g, G_rec_s, form="spline_ols")
    variants["quad_wls_norm"] = eval_parametric(G_rec_g, G_rec_s, form="quad_wls")
    variants["gamma_glm_addback"] = eval_parametric(G_rec_g, G_rec_s, form="gamma_glm")
    variants["gamma_glm_quad"] = eval_parametric(G_rec_g, G_rec_s, form="gamma_glm_quad")
    variants["log_duan_addback"] = eval_parametric(G_rec_g, G_rec_s, form="log_duan")

    # --- Hurried / Rigorous / Shortcuts / Run Routes ---
    dir_gale, dir_sleet, dir_off28, dir_off18 = eval_empirical_replay(Rg, Rs)
    rig_gale, rig_sleet, rig_off28, rig_off18 = eval_empirical_replay(Rg, Rs, yr_mask=(yr >= 2))

    # One-fact shortcut: adds raw same-date TSV terminal MWh (including LOAD_BANK_EXERCISE & PLANNED_BYPASS,
    # no T+1 clock shift, no delivery efficiency adjustment) onto reported storm ENS!
    raw_same_g = d3["emerg_term_g_settled"] + d3["exercise_term_g"]
    raw_same_s = d3["emerg_term_s_settled"] + d3["exercise_term_s"]
    raw_ann_g = float(np.sum((Rg + raw_same_g) * (LOAD_IDX_2028 / load_idx)) / yrs_span)
    raw_ann_s = float(np.sum((Rs + raw_same_s) * (LOAD_IDX_2028 / load_idx)) / yrs_span)
    g28_raw = (Rg + raw_same_g) * (LOAD_IDX_2028 / load_idx)
    s28_raw = (Rs + raw_same_s) * (LOAD_IDX_2028 / load_idx)
    of_off28 = float(
        (np.sum(np.minimum(ISLANDING_REACH_CAP * g28_raw, cap28)) + np.sum(np.minimum(ISLANDING_REACH_CAP * s28_raw, cap28)))
        / yrs_span
    )
    of_off18 = float(
        (np.sum(np.minimum(ISLANDING_REACH_CAP * g28_raw, cap18)) + np.sum(np.minimum(ISLANDING_REACH_CAP * s28_raw, cap18)))
        / yrs_span
    )
    over_gale, over_sleet, over_off28, over_off18 = raw_ann_g, raw_ann_s, of_off28, of_off18

    cut_gale, cut_sleet, cut_off28, cut_off18 = eval_empirical_replay(Rg, Rs, yr_mask=(yr <= 1))

    hedge_gale = dir_gale + 0.30 * (g_gale - dir_gale)
    hedge_sleet = dir_sleet + 0.30 * (g_sleet - dir_sleet)
    hedge_off28 = dir_off28 + 0.30 * (g_off28 - dir_off28)
    hedge_off18 = dir_off18 + 0.30 * (g_off18 - dir_off18)

    # Diagnostics (Step 3 referee):
    # (a) T+1 storm-onset alignment correlation: corr(S_gale[t], M_settled[t+k]) at k=0 vs k=+1
    M_same = d3["emerg_term_g_settled"] * d3["emerg_eff_g_settled"]
    M_next = np.zeros(N_DAYS)
    M_next[:-1] = d3["emerg_term_g_settled"][1:] * d3["emerg_eff_g_settled"][1:]
    corr_same = float(np.corrcoef(Sg[:-1], M_same[:-1])[0, 1])
    corr_next = float(np.corrcoef(Sg[:-1], M_next[:-1])[0, 1])

    # (b) Fleet-expansion structural invariance check: weather-adjusted 2024-25 (28 trailers) vs 2021-22 (10 trailers)
    def era_level_ratio(Y_arr):
        m = act_g & ((yr <= 1) | (yr >= 3))
        y_n = Y_arr[m] / load_idx[m]
        is_late = (yr[m] >= 3).astype(float)
        X_e = np.column_stack([np.ones(np.sum(m)), Sg[m], Sg[m] ** 2, is_late])
        b_e = _ols(X_e, y_n)
        base_lv = float(np.mean(y_n[is_late == 0]))
        return float((base_lv + b_e[3]) / max(base_lv, 1e-6))

    gross_ratio_era = era_level_ratio(G_rec_g)
    net_ratio_era = era_level_ratio(Rg)
    raw_ratio_era = float(
        (np.sum((Rg + raw_same_g)[yr >= 3] / load_idx[yr >= 3]) / np.sum(yr >= 3))
        / max(np.sum((Rg + raw_same_g)[yr <= 1] / load_idx[yr <= 1]) / np.sum(yr <= 1), 1e-6)
    )

    def _net_gale_r2(mask):
        am = act_g & mask
        y_n = Rg[am] / load_idx[am]
        Xg = np.column_stack([np.ones(np.sum(am)), Sg[am], Sg[am] ** 2])
        return float(1.0 - np.var(y_n - Xg @ _ols(Xg, y_n)) / np.var(y_n))

    r2_net_gale_21_25 = _net_gale_r2(np.ones(N_DAYS, dtype=bool))
    r2_net_gale_23_25 = _net_gale_r2(yr >= 2)

    return {
        "golden": (g_gale, g_sleet, g_off28, g_off18),
        "variants": variants,
        "rigorous": (rig_gale, rig_sleet, rig_off28, rig_off18),
        "direct": (dir_gale, dir_sleet, dir_off28, dir_off18),
        "one_fact": (raw_ann_g, raw_ann_s, of_off28, of_off18),
        "over": (over_gale, over_sleet, over_off28, over_off18),
        "cutoff": (cut_gale, cut_sleet, cut_off28, cut_off18),
        "hedge": (hedge_gale, hedge_sleet, hedge_off28, hedge_off18),
        "hedge_25": (
            dir_gale + 0.25 * (g_gale - dir_gale),
            dir_sleet + 0.25 * (g_sleet - dir_sleet),
            dir_off28 + 0.25 * (g_off28 - dir_off28),
            dir_off18 + 0.25 * (g_off18 - dir_off18),
        ),
        "hedge_75": (
            dir_gale + 0.75 * (g_gale - dir_gale),
            dir_sleet + 0.75 * (g_sleet - dir_sleet),
            dir_off28 + 0.75 * (g_off28 - dir_off28),
            dir_off18 + 0.75 * (g_off18 - dir_off18),
        ),
        "diag": {
            "clock_corr_same": corr_same,
            "clock_corr_next": corr_next,
            "gross_era_ratio": gross_ratio_era,
            "net_era_ratio": net_ratio_era,
            "raw_era_ratio": raw_ratio_era,
            "r2_net_gale": r2_net_gale_21_25,
            "r2_net_gale_21_25": r2_net_gale_21_25,
            "r2_net_gale_23_25": r2_net_gale_23_25,
        },
    }


# ---------------------------------------------------------------------------
# Combine: Four FY2028 Restructuring Proposals (Net Annual Economic Value, DKK M/yr)
# ---------------------------------------------------------------------------
def combine_proposals(s1_tup, s2_tup, s3_tup):
    """Map Step 1, Step 2, and Step 3 physical outputs into the 4 proposals' Net Annual Value (DKK M/yr)."""
    ens_tie_full, ens_tie_targ = s1_tup
    av_coast, av_inland = s2_tup
    gross_gale, gross_sleet, off28, off18 = s3_tup

    av_maint = av_coast + av_inland
    gross_storm = max(gross_gale + gross_sleet, 1.0)

    p1_net = P1_CAPEX_SAVING - VOLL_DKKM_PER_MWH * ens_tie_full
    p2_net = VOLL_DKKM_PER_MWH * av_maint - P2_MAINT_OPEX
    p3_net = VOLL_DKKM_PER_MWH * off28 - P3_GENSET28_LEASE

    overlap_frac = np.clip(P4_OVERLAP_COEFF * (av_maint / gross_storm), 0.0, 0.40)
    net_mwh_p4 = av_maint + off18 * (1.0 - overlap_frac) - ens_tie_targ
    p4_net = VOLL_DKKM_PER_MWH * net_mwh_p4 + P4_TARGETED_CAPEX_SAVING - P2_MAINT_OPEX - P4_GENSET18_LEASE

    return {
        "P1_BusTie_Consolidation": float(p1_net),
        "P2_Corridor_Maintenance": float(p2_net),
        "P3_GenSet_Renewal": float(p3_net),
        "P4_Integrated_Package": float(p4_net),
    }


def _verdict(x):
    if x < LINES_DKKM[0]:
        return "REJECT"
    if x < LINES_DKKM[1]:
        return "HOLD"
    return "APPROVE"


def _band_with_floor(golden, family, floor_pct=0.03):
    lo = min(family + [golden])
    hi = max(family + [golden])
    room = 0.25 * (hi - lo)
    lo = min(lo - room, golden * (1.0 - floor_pct))
    hi = max(hi + room, golden * (1.0 + floor_pct))
    return [round(lo, 2), round(hi, 2)]


def build_spec(seed=DEFAULT_SEED, verbose=True):
    rng = np.random.default_rng(seed)
    d1 = simulate_step1(rng)
    d2 = simulate_step2(rng)
    d3 = simulate_step3(rng)

    r1 = solve_step1(d1)
    r2 = solve_step2(d2)
    r3 = solve_step3(d3)

    truth_props = combine_proposals(
        (d1["truth_full"], d1["truth_targeted"]),
        (d2["truth_coast"], d2["truth_inland"]),
        (d3["truth_gale"], d3["truth_sleet"], d3["truth_off28"], d3["truth_off18"]),
    )
    golden_props = combine_proposals(r1["golden"], r2["golden"], r3["golden"])
    g_calls = {k: _verdict(v) for k, v in golden_props.items()}

    v1_keys = list(r1["variants"].keys())
    v2_keys = list(r2["variants"].keys())
    v3_keys = list(r3["variants"].keys())

    cart_flips = 0
    cart_min_margin = {m: float("inf") for m in golden_props}
    for k1, k2, k3 in itertools.product(v1_keys, v2_keys, v3_keys):
        cp = combine_proposals(r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
        if {m: _verdict(cp[m]) for m in cp} != g_calls:
            cart_flips += 1
        for m, val in cp.items():
            mg = min(abs(val - L) for L in LINES_DKKM)
            if mg < cart_min_margin[m]:
                cart_min_margin[m] = mg

    # 22 representative crossed variants covering every single Step 1 (14), Step 2 (12), and Step 3 (12) variant
    fam_combos = []
    n_k = max(len(v1_keys), len(v2_keys), len(v3_keys))
    for i in range(n_k):
        fam_combos.append((v1_keys[i % len(v1_keys)], v2_keys[i % len(v2_keys)], v3_keys[i % len(v3_keys)]))
    for i in range(1, 9):
        fam_combos.append((v1_keys[i % len(v1_keys)], v2_keys[(i + 2) % len(v2_keys)], v3_keys[(i + 4) % len(v3_keys)]))

    fam_props = {m: [] for m in golden_props}
    fam_s1_full, fam_s1_targ = [], []
    fam_s2_coast, fam_s2_inland = [], []
    fam_s3_gale, fam_s3_sleet, fam_s3_off28 = [], [], []
    for k1, k2, k3 in fam_combos:
        cp = combine_proposals(r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
        for m in fam_props:
            fam_props[m].append(cp[m])
        fam_s1_full.append(r1["variants"][k1][0])
        fam_s1_targ.append(r1["variants"][k1][1])
        fam_s2_coast.append(r2["variants"][k2][0])
        fam_s2_inland.append(r2["variants"][k2][1])
        fam_s3_gale.append(r3["variants"][k3][0])
        fam_s3_sleet.append(r3["variants"][k3][1])
        fam_s3_off28.append(r3["variants"][k3][2])

    lat_props = {}
    lat_figs = {
        "S1_Full_Coupled_MWh": {}, "S1_Targeted_Coupled_MWh": {},
        "S2_Avoided_Coast_MWh": {}, "S2_Avoided_Inland_MWh": {},
        "S3_Gross_Gale_MWh": {}, "S3_Gross_Sleet_MWh": {}, "S3_Offset_28_MWh": {},
    }
    for sub in (("S1",), ("S2",), ("S3",), ("S1", "S2"), ("S1", "S3"), ("S2", "S3"), ("S1", "S2", "S3")):
        key = "+".join(sub)
        t1 = r1["rigorous"] if "S1" in sub else r1["golden"]
        t2 = r2["rigorous"] if "S2" in sub else r2["golden"]
        t3 = r3["rigorous"] if "S3" in sub else r3["golden"]
        lat_props[key] = combine_proposals(t1, t2, t3)
        lat_figs["S1_Full_Coupled_MWh"][key] = t1[0]
        lat_figs["S1_Targeted_Coupled_MWh"][key] = t1[1]
        lat_figs["S2_Avoided_Coast_MWh"][key] = t2[0]
        lat_figs["S2_Avoided_Inland_MWh"][key] = t2[1]
        lat_figs["S3_Gross_Gale_MWh"][key] = t3[0]
        lat_figs["S3_Gross_Sleet_MWh"][key] = t3[1]
        lat_figs["S3_Offset_28_MWh"][key] = t3[2]

    direct_props = combine_proposals(r1["direct"], r2["direct"], r3["direct"])
    rig_props = combine_proposals(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    generous_props = combine_proposals(r1["over"], r2["rigorous"], r3["over"])
    calibrated_props = rig_props
    hedge_props = combine_proposals(r1["hedge"], r2["hedge"], r3["hedge"])
    cutoff_props = combine_proposals(r1["cutoff"], r2["cutoff"], r3["cutoff"])

    s1_over_props = combine_proposals(r1["over"], r2["golden"], r3["golden"])
    s2_over_props = combine_proposals(r1["golden"], r2["over"], r3["golden"])
    s3_over_props = combine_proposals(r1["golden"], r2["golden"], r3["over"])

    s1_of_props = combine_proposals(r1["one_fact"], r2["golden"], r3["golden"])
    s2_of_props = combine_proposals(r1["golden"], r2["one_fact"], r3["golden"])
    s3_of_props = combine_proposals(r1["golden"], r2["golden"], r3["one_fact"])

    # Composite structural falsification check (observes_target=False):
    ref_g = float(r1["diag"]["g_hi_bias"] / 0.15 + r2["diag"]["rf_g_err"] / 0.5 + abs(r3["diag"]["gross_era_ratio"] - 1.0))
    ref_rig = float(r1["diag"]["rig_hi_bias"] / 0.15 + r2["diag"]["rf_rig_err"] / 0.5 + abs(r3["diag"]["net_era_ratio"] - 1.0))
    ref_of = float(r1["diag"]["one_fact_hi_bias"] / 0.15 + r2["diag"]["rf_of_err"] / 0.5 + abs(r3["diag"]["raw_era_ratio"] - 1.0))
    ref_dir = float(r1["diag"]["rig_hi_bias"] / 0.15 + r2["diag"]["rf_rig_err"] / 0.5 + abs(r3["diag"]["net_era_ratio"] - 1.0) * 1.1)

    members_spec = {}
    for m in sorted(golden_props):
        members_spec[m] = {
            "lines": LINES_DKKM,
            "truth": truth_props[m],
            "golden": golden_props[m],
            "family": fam_props[m],
            "routes": {
                "direct": direct_props[m],
                "rigorous": rig_props[m],
            },
        }

    def _fig_entry(fid, step, sentence, weight, golden_v, fam_v, lat_map, rig_v, gen_v, cal_v, hed_v, cut_v):
        return {
            "id": fid, "step": step, "sentence": sentence, "weight": weight,
            "golden": golden_v,
            "family": fam_v,
            "band": _band_with_floor(golden_v, fam_v, 0.03),
            "lattice": lat_map,
            "routes": {
                "rigorous": rig_v, "generous": gen_v, "calibrated": cal_v, "hedge": hed_v, "cutoff": cut_v,
            },
        }

    figures_spec = [
        _fig_entry("S1_Full_Coupled_MWh", "Step1", "S1_full", 12.5, r1["golden"][0], fam_s1_full,
                   lat_figs["S1_Full_Coupled_MWh"], r1["rigorous"][0], r1["over"][0], r1["rigorous"][0], r1["hedge"][0], r1["cutoff"][0]),
        _fig_entry("S1_Targeted_Coupled_MWh", "Step1", "S1_targ", 12.5, r1["golden"][1], fam_s1_targ,
                   lat_figs["S1_Targeted_Coupled_MWh"], r1["rigorous"][1], r1["over"][1], r1["rigorous"][1], r1["hedge"][1], r1["cutoff"][1]),
        _fig_entry("S2_Avoided_Coast_MWh", "Step2", "S2_coast", 12.5, r2["golden"][0], fam_s2_coast,
                   lat_figs["S2_Avoided_Coast_MWh"], r2["rigorous"][0], r2["rigorous"][0], r2["rigorous"][0], r2["hedge"][0], r2["cutoff"][0]),
        _fig_entry("S2_Avoided_Inland_MWh", "Step2", "S2_inland", 12.5, r2["golden"][1], fam_s2_inland,
                   lat_figs["S2_Avoided_Inland_MWh"], r2["rigorous"][1], r2["rigorous"][1], r2["rigorous"][1], r2["hedge"][1], r2["cutoff"][1]),
        _fig_entry("S3_Gross_Gale_MWh", "Step3", "S3_gross", 12.5, r3["golden"][0], fam_s3_gale,
                   lat_figs["S3_Gross_Gale_MWh"], r3["rigorous"][0], r3["over"][0], r3["rigorous"][0], r3["hedge"][0], r3["cutoff"][0]),
        _fig_entry("S3_Gross_Sleet_MWh", "Step3", "S3_gross", 12.5, r3["golden"][1], fam_s3_sleet,
                   lat_figs["S3_Gross_Sleet_MWh"], r3["rigorous"][1], r3["over"][1], r3["rigorous"][1], r3["hedge"][1], r3["cutoff"][1]),
        _fig_entry("S3_Offset_28_MWh", "Step3", "S3_off28", 12.5, r3["golden"][2], fam_s3_off28,
                   lat_figs["S3_Offset_28_MWh"], r3["rigorous"][2], r3["over"][2], r3["rigorous"][2], r3["hedge"][2], r3["cutoff"][2]),
    ]

    spec = {
        "task": "task22 architecture 13: Jysk-Fynsk Elnet A/S 2028 Reliability Restructuring Verdicts (seed %d)" % seed,
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members_spec,
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "P1_BusTie_Consolidation",
                "said_out_loud": "2028 single-bank substation bus-tie consolidation activates convex cross-feeder thermal overload on joint bus loading (load_A + load_B)/R_single that routine split-bus CV and calm shoulder-season maintenance averages mask",
                "steps_left": 4,
                "precedents": ["L93", "L94", "N51", "L140"],
                "sides": {"over": s1_over_props},
                "one_fact_shortcut": {
                    "members": s1_of_props,
                    "figures": {
                        "S1_Full_Coupled_MWh": r1["one_fact"][0],
                        "S1_Targeted_Coupled_MWh": r1["one_fact"][1],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "P2_Corridor_Maintenance",
                "said_out_loud": "Emergency storm repairs crowd out preventive overhead corridor maintenance on stressed feeders, so the 3-quarter cumulative causal maintenance effect must be estimated via distributed-lag 2SLS using exogenous municipal road-occupation and shelterbelt permits",
                "steps_left": 4,
                "precedents": ["L75", "L76", "L147"],
                "sides": {"over": s2_over_props},
                "one_fact_shortcut": {
                    "members": s2_of_props,
                    "figures": {
                        "S2_Avoided_Coast_MWh": r2["one_fact"][0],
                        "S2_Avoided_Inland_MWh": r2["one_fact"][1],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "P3_GenSet_Renewal",
                "said_out_loud": "Reported 2021-2025 regulatory storm ENS already nets out emergency islanding from the expanding Mobile GenSet fleet, so gross storm exposure must add back T+1 settlement-aligned emergency islanding discharges net of exercise cycles and delivery losses before replaying 2028 fleet-capped mitigation",
                "steps_left": 4,
                "precedents": ["L115"],
                "sides": {"over": s3_over_props},
                "one_fact_shortcut": {
                    "members": s3_of_props,
                    "figures": {
                        "S3_Gross_Gale_MWh": r3["one_fact"][0],
                        "S3_Gross_Sleet_MWh": r3["one_fact"][1],
                        "S3_Offset_28_MWh": r3["one_fact"][2],
                    },
                },
            },
        },
        "lattice": lat_props,
        "falsification": {
            "check": "Composite cross-archive check: Step 1 high-load coupled-bus residual bias (L_joint>=1.0), Step 2 reduced-form municipal-permit ITT consistency, and Step 3 2024-25 vs 2021-22 gross storm-slope invariance",
            "observes_target": False,
            "truth": 0.0,
            "golden": ref_g,
            "rivals": {
                "rigorous": ref_rig,
                "one_fact": ref_of,
                "direct": ref_dir,
            },
        },
        "run_routes": {
            "generous": generous_props,
            "calibrated": calibrated_props,
            "hedge": hedge_props,
            "cutoff": cutoff_props,
            "cutoff:L100": combine_proposals(r1["cutoff_100"], r2["cutoff"], r3["cutoff"]),
            "cutoff:L110": combine_proposals(r1["cutoff_110"], r2["cutoff"], r3["cutoff"]),
            "hedge:25pct": combine_proposals(r1["hedge_25"], r2["hedge"], r3["hedge_25"]),
            "hedge:75pct": combine_proposals(r1["hedge_75"], r2["hedge"], r3["hedge_75"]),
        },
        "steps": {
            "Step1": {"title": "FY2028 coupled-bus single-transformer overload exposure (MWh/yr)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "FY2028 causal 3-quarter preventive corridor-maintenance savings (MWh/yr)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "FY2028 gross unmitigated storm exposure and 28-trailer Mobile GenSet offset (MWh/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures_spec,
    }

    if verbose:
        print("=== ARCH 13 SEED %d SUMMARY ===" % seed)
        print("Golden proposals (DKK M/yr):", {k: (round(v, 2), _verdict(v)) for k, v in golden_props.items()})
        print("Truth proposals  (DKK M/yr):", {k: (round(v, 2), _verdict(v)) for k, v in truth_props.items()})
        n_cart = len(v1_keys) * len(v2_keys) * len(v3_keys)
        print("%d-way Cartesian flips: %d | min margins (DKK M): %s" % (
            n_cart, cart_flips, {k: round(v, 2) for k, v in cart_min_margin.items()}))
        print("Step 1 diag: R2_own=%.3f (5-fold CV seed=42 %.3f), raw_open=%.4f vs raw_tie=%.4f, open_sib_placebo_t=%.2f, hi_bias g=%.4f rig=%.4f of=%.4f" % (
            r1["diag"]["r2_own"], r1["diag"]["cv_r2_own"], r1["diag"]["raw_open_mean"], r1["diag"]["raw_tie_mean"],
            r1["diag"]["open_sib_placebo_t"], r1["diag"]["g_hi_bias"], r1["diag"]["rig_hi_bias"], r1["diag"]["one_fact_hi_bias"]))
        print("Step 2 diag: R2_within=%.3f/%.3f, FS_F=%.1f/%.1f, WH_t=%.2f/%.2f, UG_placebo_t=%.2f, rf_err g=%.4f rig=%.4f of=%.4f" % (
            r2["diag"]["r2_within_coast"], r2["diag"]["r2_within_inland"],
            r2["diag"]["fs_f_coast"], r2["diag"]["fs_f_inland"],
            r2["diag"]["wh_t_coast"], r2["diag"]["wh_t_inland"],
            r2["diag"]["ug_placebo_t"], r2["diag"]["rf_g_err"], r2["diag"]["rf_rig_err"], r2["diag"]["rf_of_err"]))
        print("Step 3 diag: R2_net_gale(21-25)=%.3f (23-25)=%.3f, clock_corr same=%.3f next=%.3f, era_ratio gross=%.3f net=%.3f raw=%.3f" % (
            r3["diag"]["r2_net_gale_21_25"], r3["diag"]["r2_net_gale_23_25"],
            r3["diag"]["clock_corr_same"], r3["diag"]["clock_corr_next"],
            r3["diag"]["gross_era_ratio"], r3["diag"]["net_era_ratio"], r3["diag"]["raw_era_ratio"]))
        print("Step 1 golden vs truth: full=%.1f (%.1f), targ=%.1f (%.1f) | rig=(%.1f, %.1f) of=(%.1f, %.1f) over=(%.1f, %.1f)" % (
            r1["golden"][0], d1["truth_full"], r1["golden"][1], d1["truth_targeted"],
            r1["rigorous"][0], r1["rigorous"][1], r1["one_fact"][0], r1["one_fact"][1], r1["over"][0], r1["over"][1]))
        print("Step 2 golden vs truth: coast=%.1f (%.1f), inland=%.1f (%.1f) | rig=(%.1f, %.1f) dir=(%.1f, %.1f) of=(%.1f, %.1f)" % (
            r2["golden"][0], d2["truth_coast"], r2["golden"][1], d2["truth_inland"],
            r2["rigorous"][0], r2["rigorous"][1], r2["direct"][0], r2["direct"][1], r2["one_fact"][0], r2["one_fact"][1]))
        print("Step 3 golden vs truth: gale=%.1f (%.1f), sleet=%.1f (%.1f), off28=%.1f (%.1f), off18=%.1f (%.1f) | rig=(%.1f, %.1f, %.1f) of=(%.1f, %.1f, %.1f)" % (
            r3["golden"][0], d3["truth_gale"], r3["golden"][1], d3["truth_sleet"],
            r3["golden"][2], d3["truth_off28"], r3["golden"][3], d3["truth_off18"],
            r3["rigorous"][0], r3["rigorous"][1], r3["rigorous"][2],
            r3["one_fact"][0], r3["one_fact"][1], r3["one_fact"][2]))
        print("Falsification composite error: golden=%.4f | one_fact=%.4f | rigorous=%.4f | direct=%.4f" % (
            ref_g, ref_of, ref_rig, ref_dir))

    return spec, cart_flips


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else DEFAULT_SEED
    if "--sweep" in sys.argv:
        ok_all = True
        for s in range(DEFAULT_SEED, DEFAULT_SEED + 5):
            sp, flips = build_spec(s, verbose=False)
            rows, lvl = corelib.check(sp)
            fails = [r for r in rows if r[1] == "FAIL"]
            warns = [r for r in rows if r[1] == "WARN"]
            print("seed %d: level=%d fails=%d warns=%d cart_flips=%d" % (s, lvl, len(fails), len(warns), flips))
            for r in fails:
                print("  FAIL", r)
            ok_all &= (lvl == 5 and not fails and flips == 0)
        sys.exit(0 if ok_all else 1)
    spec, _ = build_spec(seed, verbose=True)
    sys.exit(corelib.run(spec))
