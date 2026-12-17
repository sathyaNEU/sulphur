#!/usr/bin/env python3
"""ag_task13 (v4) generator/core.py: Bow Valley Hydrogen and Storage Corp. (Alberta, CAD).

Single-facility 2028 AESO Firm Fast Frequency Response (FFR) Bid Tier Dial Optimization:
choose ONE binding annual commitment tier K* from six uniform 25 MW discrete blocks
{25, 50, 75, 100, 125, 150 MW} maximizing 2028 Expected Net Annual FFR Contract Value (CAD M)
under a non-additive Newsvendor shortfall + simultaneous-bank curtailment valuation equation:

    V(K) = K * R_net / 1000
           - P_pen_M * [ N_calls * E[max(0, K - C_eff + eta)]
                         + f_coinc * E_trip(K) ]

v4 root-cause fix after Review 2 (2026-12-16):
  1. Revenue-grade Class 0.2 synchrophasor PMU precision (SIGMA_PMU_MW = 0.025 MW) eliminates
     the individual-test vs module-mean forward-calibration attenuation gap (0.09 MW vs 1.01 MW)
     while keeping Bank C zero-mean cancellation and reverse-OLS EIV attenuation intact.
  2. Uniform 25 MW discrete bid blocks (T025..T150) with calibrated repowered headroom
     (C_eff ~ 125.5 MW) widen the T100 vs adjacent-tier structural margin well beyond 2x spread.
  3. High-load balanced 3-bank dispatch regime directly observes the T100-T125 load region
     (1,900+ hr >= 33.3 MW/bank, 550+ hr >= 41.7 MW/bank) alongside skewed 2-bank peaking and
     the matched [45, 66] MW contrast (~48.5 vs ~16.3 trips/1,000 hr), collapsing bilinear vs
     direct log-link MWh power-law disagreement from 12.8% down to ~1.5% with 0/624 Cartesian flips.
  4. Step 2 (2SLS via scheduled multi-day HVDC intertie maintenance derates, -0.4417 vs -0.0982)
     remains completely unchanged.
"""
from __future__ import annotations

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 132028
TIERS = ["T025", "T050", "T075", "T100", "T125", "T150"]
TIER_MW = {"T025": 25.0, "T050": 50.0, "T075": 75.0, "T100": 100.0, "T125": 125.0, "T150": 150.0}

# Contractual constants filed in Schedule BV-FFR-2028 PDF & plant_dispatch_envelope_2028.xlsx
P_PEN_CAD_PER_MWH = 6800.0      # CAD 6,800 / MWh non-delivery and coincident curtailment penalty
P_PEN_M = P_PEN_CAD_PER_MWH / 1e6
N_CALLS_HR = 1150.0             # annual AESO frequency-arrest and availability dispatch call hours
SIGMA_OP_MW = 4.6               # filed operational ambient/availability SD on headroom delivery (MW)
F_COINC = 0.145                 # filed probability an operating-hour trip coincides with an active FFR call
SETTLE_SHARE = 1.00             # full 8,760-hour firm annual availability settlement (8.760 k-hr/yr)

# --- STEP 1 PARAMETERS (anchored_second_reading, L143 -- live-proven mechanism) ---
BANK_NAMES = ["Bank_A", "Bank_B", "Bank_C"]
N_MOD_PER_BANK = 8
NOMINAL_MW_PER_MOD = 3.15       # legacy HMI nameplate: 8 * 3.15 = 25.2 MW/bank; 75.6 MW legacy facility
TRUE_DELTA_MEAN = {"Bank_A": 3.04, "Bank_B": 3.18, "Bank_C": 0.00}   # Bank A ~49.5, Bank B ~50.6, Bank C ~25.2 -> ~125.4 MW truth
TRUE_DELTA_SD = {"Bank_A": 0.55, "Bank_B": 0.58, "Bank_C": 0.72}
K_ANCHOR_TRUE = 0.29
SIGMA_V_MW = 0.34               # workbench noise (drives EIV attenuation of pilot inverse OLS)
SIGMA_PMU_MW = 0.025            # revenue-grade Class 0.2 synchrophasor PMU precision (~0.8% of nominal)
N_TESTS_PER_MOD = 280           # 6,720 staged commissioning tests (2,240 dual-measured pilot rows on Bank C)

# --- STEP 2 PARAMETERS (endogenous_supply_instrument, L147 -- byte-identical to v3) ---
TRANCHES = ["Low_Wind", "Moderate_Wind", "High_Wind"]
HIST_TRANCHE_H = {"Low_Wind": 8400, "Moderate_Wind": 9600, "High_Wind": 8280}   # 26,280 hrs (2025-2027)
PLAN_2028_H = {"Low_Wind": 2628, "Moderate_Wind": 3285, "High_Wind": 2847}       # 8,760 hrs (2028)
S2_ALPHA_TR = {"Low_Wind": 423.0, "Moderate_Wind": 397.0, "High_Wind": 377.0}    # unclipped structural intercepts (CAD/MWh)
S2_GAMMA_LOAD = {"Low_Wind": 14.0, "Moderate_Wind": 11.5, "High_Wind": 8.5}      # load slope (CAD/MWh per z)
S2_BETA_SUPPLY_TRUE = -0.46     # TRUE structural merit-order slope (CAD/MWh per MW competing supply)
S2_HIST_S0 = {"Low_Wind": 265.0, "Moderate_Wind": 295.0, "High_Wind": 320.0}     # historical competing supply mean (MW)
S2_PLAN_ADD_MW = 240.0          # 2028 Alberta merchant BESS grid-scale FFR supply additions (+240 MW)
S2_PI_Z_TRUE = -0.82            # first-stage response of competing FFR supply to scheduled intertie derate (MW/MW)
S2_ENDO_S_LOAD = 112.0          # unobserved real-time frequency stress loading onto merchant supply (MW per SD)
S2_ENDO_P_LOAD = 48.0           # unobserved real-time frequency stress loading onto clearing price (CAD/MWh per SD)
S2_EPS_S_SD = 22.0              # idiosyncratic supply noise (MW)
S2_EPS_P_SD = 16.0              # realistic clearing price noise (CAD/MWh -> R^2 ~ 0.57, zero noiseless tell)

# --- STEP 3 PARAMETERS (joint_change_across_substitutes, L116) ---
S3_N_HRS = 26280                # 3 standard years x 8,760 hr (78,840 bank-hours)
S3_LAM0_TRUE = 0.35             # baseline trips per 1,000 bank-hours at zero load
S3_B_OWN_TRUE = 0.015           # own-bank load slope (trips per 1,000 bank-hr per MW)
S3_B_CROSS_TRUE = 0.0208        # cross-bank simultaneous coupling (trips per 1,000 bank-hr per MW^2 of L_i * L_{-i})
S3_SEV_MWH_TRUE = 46.0          # mean curtailed MWh per forced trip (homogeneous Gamma across banks)


def _norm_pdf(z: float) -> float:
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def expected_cap_shortfall_mw(k_mw: float, c_eff_mw: float, sigma_op: float = SIGMA_OP_MW) -> float:
    """Exact closed-form E[max(0, K - C_eff + eta)], eta ~ N(0, sigma_op^2)."""
    z = (k_mw - c_eff_mw) / sigma_op
    return sigma_op * (_norm_pdf(z) + z * _norm_cdf(z))


def e_trip_curve(lam0: float, b_own: float, b_cross: float, d_mwh: float) -> dict[str, float]:
    """Expected annual plant-wide forced curtailment MWh/yr under simultaneous 3-bank dispatch L_i = K/3."""
    out = {}
    for t in TIERS:
        k = TIER_MW[t]
        li = k / 3.0
        l_other = 2.0 * k / 3.0
        bank_rate_per_1k = max(0.0, lam0 + b_own * li + b_cross * li * l_other)
        out[t] = 3.0 * 8.760 * bank_rate_per_1k * d_mwh
    return out


def evaluate_tiers(c_eff_mw: float, r_net_k: float, e_trip_by_tier: dict[str, float]) -> dict[str, float]:
    """Non-additive Schedule BV-FFR-2028 valuation V(K) in CAD millions."""
    out = {}
    for t in TIERS:
        k = TIER_MW[t]
        gross_m = k * r_net_k / 1000.0
        cap_short_mwh = N_CALLS_HR * expected_cap_shortfall_mw(k, c_eff_mw)
        trip_mwh_yr = e_trip_by_tier[t]
        pen_m = P_PEN_M * (cap_short_mwh + F_COINC * trip_mwh_yr)
        out[t] = gross_m - pen_m
    return out


def _fit_poisson_loglink(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Exact Poisson / quasi-Poisson log-link MLE minimizing sum(exp(Xb) - y * Xb)."""
    b0 = np.zeros(X.shape[1], dtype=float)
    b0[0] = math.log(max(float(np.mean(y)), 1e-6))

    def loss_and_grad(b: np.ndarray):
        eta = np.clip(X @ b, -20.0, 12.0)
        mu = np.exp(eta)
        return float(np.sum(mu - y * eta)), X.T @ (mu - y)

    res = minimize(loss_and_grad, b0, jac=True, method="BFGS", options={"gtol": 1e-9, "maxiter": 250})
    return res.x


def _build_scheduled_intertie_outages(rng: np.random.Generator, n_hrs: int = 26280):
    """Simulate realistic multi-day scheduled HVDC intertie maintenance blocks (exogenous instrument Z_t)."""
    corridors = [
        ("BC_500KV_TIE", 70.0, 150.0),
        ("MATL_230KV_TIE", 45.0, 105.0),
        ("SASK_HVDC_TIE", 35.0, 85.0),
    ]
    z_by_corr = np.zeros((n_hrs, 3), dtype=float)
    blocks = []
    bid = 0
    for c_idx, (cname, d_lo, d_hi) in enumerate(corridors):
        h = int(rng.integers(48, 220))
        while h < n_hrs - 48:
            dur = int(rng.integers(36, 132))
            end_h = min(n_hrs, h + dur)
            derate = round(float(rng.uniform(d_lo, d_hi)), 1)
            bid += 1
            lead_days = int(rng.integers(35, 115))
            z_by_corr[h:end_h, c_idx] = derate
            blocks.append({
                "outage_id": f"MNT-{bid:04d}",
                "corridor": cname,
                "start_hour": int(h),
                "end_hour": int(end_h),
                "planned_derate_mw": derate,
                "approval_lead_days": lead_days,
            })
            gap = int(rng.integers(140, 460))
            h = end_h + gap
    z_total = np.sum(z_by_corr, axis=1)
    return z_total, z_by_corr, blocks


def simulate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # =========================================================================
    # STEP 1 WORLD (anchored_second_reading, L143): 6,720 commissioning tests
    # =========================================================================
    s1_rows = []
    true_bank_mw = {}
    for bank in BANK_NAMES:
        raw_d = rng.normal(0.0, 1.0, size=N_MOD_PER_BANK)
        raw_d = (raw_d - np.mean(raw_d)) / np.std(raw_d) * TRUE_DELTA_SD[bank] + TRUE_DELTA_MEAN[bank]
        mod_true = NOMINAL_MW_PER_MOD + raw_d
        true_bank_mw[bank] = float(np.sum(mod_true))
        for m_i in range(N_MOD_PER_BANK):
            mod_id = f"{bank[-1]}-M{m_i+1:02d}"
            t_mw = float(mod_true[m_i])
            for rep in range(N_TESTS_PER_MOD):
                inst_true = t_mw + rng.normal(0.0, 0.16)
                ver_mw = NOMINAL_MW_PER_MOD + K_ANCHOR_TRUE * (inst_true - NOMINAL_MW_PER_MOD) + rng.normal(0.0, SIGMA_V_MW)
                blind_pmu = (inst_true + rng.normal(0.0, SIGMA_PMU_MW)) if bank == "Bank_C" else None
                s1_rows.append((bank, mod_id, rep, NOMINAL_MW_PER_MOD, float(ver_mw), None if blind_pmu is None else float(blind_pmu)))

    # =========================================================================
    # STEP 2 WORLD (endogenous_supply_instrument, L147): 26,280 hist + 8,760 2028
    # (Preserved identically to v3: exact same RNG stream and parameters.)
    # =========================================================================
    n_hrs = 26280
    z_total, z_by_corr, outage_blocks = _build_scheduled_intertie_outages(rng, n_hrs)

    tr_ids_hist = np.concatenate([
        np.full(HIST_TRANCHE_H["Low_Wind"], 0, dtype=int),
        np.full(HIST_TRANCHE_H["Moderate_Wind"], 1, dtype=int),
        np.full(HIST_TRANCHE_H["High_Wind"], 2, dtype=int),
    ])
    rng.shuffle(tr_ids_hist)

    load_z_hist = rng.normal(0.0, 1.0, size=n_hrs)
    u_stress = rng.normal(0.0, 1.0, size=n_hrs)

    s0_vec = np.array([S2_HIST_S0[TRANCHES[t]] for t in tr_ids_hist])
    alpha_vec = np.array([S2_ALPHA_TR[TRANCHES[t]] for t in tr_ids_hist])
    gload_vec = np.array([S2_GAMMA_LOAD[TRANCHES[t]] for t in tr_ids_hist])

    s_comp_hist = (
        s0_vec
        + 26.0 * load_z_hist
        + S2_PI_Z_TRUE * z_total
        + S2_ENDO_S_LOAD * u_stress
        + rng.normal(0.0, S2_EPS_S_SD, size=n_hrs)
    )
    s_comp_hist = np.clip(s_comp_hist, 40.0, 820.0)

    p_ffr_hist = (
        alpha_vec
        + gload_vec * load_z_hist
        + S2_BETA_SUPPLY_TRUE * s_comp_hist
        + S2_ENDO_P_LOAD * u_stress
        + rng.normal(0.0, S2_EPS_P_SD, size=n_hrs)
    )
    p_ffr_hist = np.clip(p_ffr_hist, 4.0, 520.0)

    tr_ids_28 = np.concatenate([
        np.full(PLAN_2028_H["Low_Wind"], 0, dtype=int),
        np.full(PLAN_2028_H["Moderate_Wind"], 1, dtype=int),
        np.full(PLAN_2028_H["High_Wind"], 2, dtype=int),
    ])
    rng.shuffle(tr_ids_28)
    load_z_28 = rng.normal(0.0, 1.0, size=8760)
    s0_28 = np.array([S2_HIST_S0[TRANCHES[t]] for t in tr_ids_28])
    alpha_28 = np.array([S2_ALPHA_TR[TRANCHES[t]] for t in tr_ids_28])
    gload_28 = np.array([S2_GAMMA_LOAD[TRANCHES[t]] for t in tr_ids_28])
    s_comp_28 = np.clip(
        s0_28 + S2_PLAN_ADD_MW + 26.0 * load_z_28 + rng.normal(0.0, 32.0, size=8760),
        180.0, 920.0,
    )
    true_p_28 = np.clip(alpha_28 + gload_28 * load_z_28 + S2_BETA_SUPPLY_TRUE * s_comp_28, 4.0, 520.0)
    true_tranche_28 = {
        TRANCHES[ti]: float(np.mean(true_p_28[tr_ids_28 == ti])) for ti in range(3)
    }
    truth_r_net = float(np.mean(true_p_28) * 8.760 * SETTLE_SHARE)

    # =========================================================================
    # STEP 3 WORLD (joint_change_across_substitutes, L116): 26,280 hrs x 3 banks
    # =========================================================================
    hrs_arr = np.arange(S3_N_HRS, dtype=float)
    doy = (hrs_arr / 24.0) % 365.0
    hod = hrs_arr % 24.0
    seasonal_mean = 3.5 - 15.5 * np.cos(2.0 * math.pi * (doy - 18.0) / 365.0) + 4.2 * np.sin(2.0 * math.pi * (hod - 9.0) / 24.0)
    ar_noise = np.zeros(S3_N_HRS, dtype=float)
    eps_t = rng.normal(0.0, 1.25, size=S3_N_HRS)
    for hi in range(1, S3_N_HRS):
        ar_noise[hi] = 0.96 * ar_noise[hi - 1] + eps_t[hi]
    amb_temp = np.clip(seasonal_mean + ar_noise, -32.0, 34.0)
    grid_thd = np.clip(rng.normal(2.8, 0.75, size=S3_N_HRS), 0.8, 6.5)

    # Four industrial multi-train dispatch regimes:
    #   28% low-load night single-bank rotation (18-46 MW active + 2 standby)
    #   42% skewed dual-bank peaking (46-60 MW + 20-52 MW + 1 standby; reaches 112 MW total at lower cross-share)
    #   20% mid-load balanced 3-bank base dispatch (16-26 MW/bank -> matched [45, 66] MW contrast)
    #   10% high-load balanced 3-bank full-campus runs (30-46 MW/bank -> directly observes T100 & T125 support)
    loads = np.zeros((S3_N_HRS, 3), dtype=float)
    mode_u = rng.random(S3_N_HRS)
    for h_i in range(S3_N_HRS):
        u = mode_u[h_i]
        perm = rng.permutation(3)
        if u < 0.28:
            loads[h_i, perm[0]] = rng.uniform(18.0, 46.0)
            loads[h_i, perm[1]] = rng.uniform(0.5, 4.5)
            loads[h_i, perm[2]] = rng.uniform(0.5, 4.5)
        elif u < 0.70:
            loads[h_i, perm[0]] = rng.uniform(46.0, 60.0)
            loads[h_i, perm[1]] = rng.uniform(20.0, 52.0)
            loads[h_i, perm[2]] = rng.uniform(0.5, 4.0)
        elif u < 0.90:
            base_l = rng.uniform(16.0, 26.0)
            loads[h_i, :] = np.clip(base_l + rng.normal(0.0, 1.5, size=3), 12.0, 30.0)
        else:
            base_l = rng.uniform(30.0, 46.0)
            loads[h_i, :] = np.clip(base_l + rng.normal(0.0, 1.5, size=3), 27.0, 50.0)
    loads = np.round(loads, 2)

    l_tot = np.sum(loads, axis=1, keepdims=True)
    l_other = l_tot - loads
    rate_bank_1k = S3_LAM0_TRUE + S3_B_OWN_TRUE * loads + S3_B_CROSS_TRUE * (loads * l_other)
    tex = 1.0 + 0.04 * (grid_thd[:, None] - 2.8) / 0.75
    rate_hr = np.clip((rate_bank_1k / 1000.0) * tex, 0.0005, 0.30)
    trips_mat = rng.poisson(rate_hr)

    trip_events = []
    trips_mwh = np.zeros_like(loads)
    for h_i in range(S3_N_HRS):
        for b_i in range(3):
            nt = int(trips_mat[h_i, b_i])
            for _ in range(nt):
                sev = float(np.clip(rng.gamma(shape=9.5, scale=S3_SEV_MWH_TRUE / 9.5), 14.0, 125.0))
                dur_min = float(np.clip(rng.normal(42.0, 10.0), 15.0, 90.0))
                trips_mwh[h_i, b_i] += sev
                trip_events.append((
                    int(h_i),
                    BANK_NAMES[b_i],
                    sev,
                    dur_min,
                    float(grid_thd[h_i]),
                    float(amb_temp[h_i]),
                ))

    truth_c_eff = sum(true_bank_mw.values())
    truth_etrip = e_trip_curve(S3_LAM0_TRUE, S3_B_OWN_TRUE, S3_B_CROSS_TRUE, S3_SEV_MWH_TRUE)
    truth_tiers = evaluate_tiers(truth_c_eff, truth_r_net, truth_etrip)

    return {
        "s1_rows": s1_rows,
        "s2_hist": {
            "tranche_id": tr_ids_hist,
            "load_z": load_z_hist,
            "s_comp": s_comp_hist,
            "p_ffr": p_ffr_hist,
            "z_total": z_total,
            "z_by_corr": z_by_corr,
            "outage_blocks": outage_blocks,
        },
        "s2_plan": {
            "tranche_id": tr_ids_28,
            "load_z": load_z_28,
            "s_comp": s_comp_28,
        },
        "s3_dispatch": {
            "loads": loads,
            "grid_thd": grid_thd,
            "amb_temp": amb_temp,
            "trips_mat": trips_mat,
            "trips_mwh": trips_mwh,
        },
        "s3_events": trip_events,
        "truth": {
            "bank_mw": true_bank_mw,
            "c_eff": truth_c_eff,
            "tranche_28": true_tranche_28,
            "r_net": truth_r_net,
            "lam0": S3_LAM0_TRUE,
            "b_own": S3_B_OWN_TRUE,
            "b_cross": S3_B_CROSS_TRUE,
            "d_mwh": S3_SEV_MWH_TRUE,
            "e_trip": truth_etrip,
            "tiers": truth_tiers,
        },
    }


# =============================================================================
# STEP 1 ESTIMATORS (anchored_second_reading, L143)
# =============================================================================

def fit_step1(world: dict, mode: str = "golden") -> dict:
    rows = world["s1_rows"]
    pilot = [r for r in rows if r[0] == "Bank_C"]
    dv_p = np.array([r[4] - r[3] for r in pilot])
    db_p = np.array([r[5] - r[3] for r in pilot])

    mod_groups: dict[str, list[tuple[float, float]]] = {}
    for r in pilot:
        mod_groups.setdefault(r[1], []).append((r[4] - r[3], r[5] - r[3]))
    mod_dv = np.array([np.mean([x[0] for x in v]) for v in mod_groups.values()])
    mod_db = np.array([np.mean([x[1] for x in v]) for v in mod_groups.values()])

    k_fwd_origin = float(np.dot(db_p, dv_p) / np.dot(db_p, db_p))
    k_mod_origin = float(np.dot(mod_db, mod_dv) / np.dot(mod_db, mod_db))

    X_f = np.column_stack([np.ones_like(mod_db), mod_db])
    b_fi, _, _, _ = np.linalg.lstsq(X_f, mod_dv, rcond=None)
    a_fwd_int, k_fwd_int = float(b_fi[0]), float(b_fi[1])

    X_r = np.column_stack([np.ones_like(dv_p), dv_p])
    b_rev, _, _, _ = np.linalg.lstsq(X_r, db_p, rcond=None)
    a_rev, s_rev = float(b_rev[0]), float(b_rev[1])

    # Module-level inverse OLS (280 tests/mod eliminates row-level EIV attenuation)
    s_inv_mod = float(np.dot(mod_dv, mod_db) / np.dot(mod_dv, mod_dv))

    var_db = float(np.var(mod_db, ddof=1))
    var_dv = float(np.var(mod_dv, ddof=1))
    cov_bd = float(np.cov(mod_db, mod_dv, ddof=1)[0, 1])
    lam_d = (SIGMA_V_MW ** 2) / max(SIGMA_PMU_MW ** 2, 1e-6)
    disc = (var_dv - lam_d * var_db) ** 2 + 4.0 * lam_d * (cov_bd ** 2)
    k_deming = float((var_dv - lam_d * var_db + math.sqrt(disc)) / (2.0 * max(cov_bd, 1e-9)))
    cov_row_bd = float(np.cov(db_p, dv_p, ddof=1)[0, 1])
    k_row_eiv = float(cov_row_bd / max(float(np.var(db_p, ddof=1)) - SIGMA_PMU_MW ** 2, 1e-6))

    bank_mod_dv: dict[str, dict[str, list[float]]] = {b: {} for b in BANK_NAMES}
    bank_mod_pmu: dict[str, dict[str, list[float]]] = {b: {} for b in BANK_NAMES}
    for r in rows:
        bank_mod_dv[r[0]].setdefault(r[1], []).append(r[4] - r[3])
        if r[5] is not None:
            bank_mod_pmu[r[0]].setdefault(r[1], []).append(r[5])

    def _bank_totals(k_use: float, intercept: float = 0.0, use_direct_c_pmu: bool = True, inverse_mode: bool = False) -> dict[str, float]:
        tot = {}
        for b in BANK_NAMES:
            if b == "Bank_C" and use_direct_c_pmu:
                tot[b] = float(sum(np.mean(v) for v in bank_mod_pmu[b].values()))
            else:
                s = 0.0
                for vals in bank_mod_dv[b].values():
                    mv = float(np.mean(vals))
                    if inverse_mode:
                        s += NOMINAL_MW_PER_MOD + (a_rev + s_rev * mv)
                    else:
                        s += NOMINAL_MW_PER_MOD + (mv - intercept) / k_use
                tot[b] = float(s)
        return tot

    if mode == "golden":
        bt, k_rep = _bank_totals(k_mod_origin, 0.0, True), k_mod_origin
    elif mode == "v_fwd_row":
        bt, k_rep = _bank_totals(k_fwd_origin, 0.0, True), k_fwd_origin
    elif mode == "v_fwd_int":
        bt, k_rep = _bank_totals(k_fwd_int, a_fwd_int, True), k_fwd_int
    elif mode == "v_eiv_deming":
        bt, k_rep = _bank_totals(k_deming, 0.0, True), k_deming
    elif mode == "v_eiv_row":
        bt, k_rep = _bank_totals(k_row_eiv, 0.0, True), k_row_eiv
    elif mode == "v_all_inv":
        bt, k_rep = _bank_totals(k_mod_origin, 0.0, False), k_mod_origin
    elif mode == "v_med_mod":
        med_dv = np.array([np.median([x[0] for x in v]) for v in mod_groups.values()])
        med_db = np.array([np.median([x[1] for x in v]) for v in mod_groups.values()])
        k_med = float(np.dot(med_db, med_dv) / np.dot(med_db, med_db))
        bt, k_rep = _bank_totals(k_med, 0.0, True), k_med
    elif mode == "v_inv_mod":
        bt, k_rep = _bank_totals(1.0 / s_inv_mod, 0.0, True), 1.0 / s_inv_mod
    elif mode == "hurried":
        bt, k_rep = _bank_totals(1.0, 0.0, False), 1.0
    elif mode == "direct":
        bt, k_rep = _bank_totals(1.0, 0.0, True), 1.0
    elif mode == "rigorous":
        bt, k_rep = _bank_totals(1.0, 0.0, True, inverse_mode=True), 1.0 / max(s_rev, 1e-6)
    elif mode == "one_fact":
        ratio_c = float(np.mean([r[5] for r in pilot]) / np.mean([r[4] for r in pilot]))
        bt = {
            b: float(sum(np.mean(v) for v in bank_mod_pmu[b].values())) if b == "Bank_C"
            else float(sum((NOMINAL_MW_PER_MOD + np.mean(v)) * ratio_c for v in bank_mod_dv[b].values()))
            for b in BANK_NAMES
        }
        k_rep = ratio_c
    elif mode == "over":
        # Over-correcting anchoring (too small k_hat) inflates C_eff past 150 MW -> eliminates T125 shortfall -> flips T100 to T125!
        bt, k_rep = _bank_totals(k_mod_origin * 0.55, 0.0, True), k_mod_origin * 0.55
    else:
        raise ValueError(mode)

    all_dv_a = [x for v in bank_mod_dv["Bank_A"].values() for x in v]
    all_dv_b = [x for v in bank_mod_dv["Bank_B"].values() for x in v]
    se_c = float(np.std(dv_p, ddof=1) / math.sqrt(len(dv_p)))
    z_shift_a = float((np.mean(all_dv_a) - np.mean(dv_p)) / max(se_c, 1e-6))
    z_shift_b = float((np.mean(all_dv_b) - np.mean(dv_p)) / max(se_c, 1e-6))

    return {
        "Bank_A": bt["Bank_A"],
        "Bank_B": bt["Bank_B"],
        "Bank_C": bt["Bank_C"],
        "c_eff": float(sum(bt.values())),
        "k_hat": k_rep,
        "b_rev_slope": s_rev,
        "reliability": float(k_fwd_origin * s_rev),
        "z_shift_a": z_shift_a,
        "z_shift_b": z_shift_b,
    }


# =============================================================================
# STEP 2 ESTIMATORS (endogenous_supply_instrument, L147)
# =============================================================================

def _design_exog_s2(tr_ids: np.ndarray, load_z: np.ndarray) -> np.ndarray:
    cols = []
    for ti in range(3):
        m = (tr_ids == ti).astype(float)
        cols.append(m)
        cols.append(m * load_z)
    return np.column_stack(cols)


def _fit_2sls(y: np.ndarray, s_endog: np.ndarray, W: np.ndarray, Z: np.ndarray, weights: np.ndarray | None = None):
    if weights is not None:
        sw = np.sqrt(weights)
        yw, sw_e, Ww, Zw = y * sw, s_endog * sw, W * sw[:, None], Z * sw[:, None]
    else:
        yw, sw_e, Ww, Zw = y, s_endog, W, Z

    X1 = np.column_stack([Ww, Zw])
    b1, _, _, _ = np.linalg.lstsq(X1, sw_e, rcond=None)
    s_hat_w = X1 @ b1
    r1_full = sw_e - s_hat_w
    b1_r, _, _, _ = np.linalg.lstsq(Ww, sw_e, rcond=None)
    r1_red = sw_e - Ww @ b1_r
    q_inst = Z.shape[1]
    df1 = len(y) - X1.shape[1]
    fs_f = float(((np.dot(r1_red, r1_red) - np.dot(r1_full, r1_full)) / q_inst) / (np.dot(r1_full, r1_full) / df1))

    X2 = np.column_stack([s_hat_w, Ww])
    b2, _, _, _ = np.linalg.lstsq(X2, yw, rcond=None)
    beta_s, gamma_w = float(b2[0]), b2[1:]

    X_cf = np.column_stack([sw_e, Ww, r1_full])
    b_cf, _, _, _ = np.linalg.lstsq(X_cf, yw, rcond=None)
    res_cf = yw - X_cf @ b_cf
    s2_cf = float(np.dot(res_cf, res_cf) / (len(y) - X_cf.shape[1]))
    cov_cf = s2_cf * np.linalg.inv(X_cf.T @ X_cf)
    wh_t = float(b_cf[-1] / math.sqrt(max(cov_cf[-1, -1], 1e-12)))

    return beta_s, gamma_w, fs_f, wh_t


def fit_step2(world: dict, mode: str = "golden") -> dict:
    h = world["s2_hist"]
    p = world["s2_plan"]
    tr_h, lz_h, sc_h, pf_h = h["tranche_id"], h["load_z"], h["s_comp"], h["p_ffr"]
    z_tot, z_corr = h["z_total"], h["z_by_corr"]
    tr_28, lz_28, sc_28 = p["tranche_id"], p["load_z"], p["s_comp"]

    W_h = _design_exog_s2(tr_h, lz_h)
    W_28 = _design_exog_s2(tr_28, lz_28)

    X_ols = np.column_stack([sc_h, W_h])
    b_ols, _, _, _ = np.linalg.lstsq(X_ols, pf_h, rcond=None)
    beta_ols = float(b_ols[0])

    beta_iv, gamma_iv, fs_f, wh_t = _fit_2sls(pf_h, sc_h, W_h, z_tot[:, None])

    def _score_linear(beta_s: float, gamma_w: np.ndarray):
        pred_28 = np.clip(beta_s * sc_28 + W_28 @ gamma_w, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        return tr_m, r_net

    if mode == "golden":
        tr_m, r_net = _score_linear(beta_iv, gamma_iv)
        beta_used = beta_iv
    elif mode == "v_3corr_2sls":
        b3, g3, _, _ = _fit_2sls(pf_h, sc_h, W_h, z_corr)
        tr_m, r_net = _score_linear(b3, g3)
        beta_used = b3
    elif mode == "v_per_tranche_2sls":
        pred_28 = np.zeros_like(sc_28)
        bs = []
        for ti in range(3):
            mh, m28 = tr_h == ti, tr_28 == ti
            Wt = np.column_stack([np.ones(int(mh.sum())), lz_h[mh]])
            W28t = np.column_stack([np.ones(int(m28.sum())), lz_28[m28]])
            bt, gt, _, _ = _fit_2sls(pf_h[mh], sc_h[mh], Wt, z_tot[mh, None])
            bs.append(bt)
            pred_28[m28] = np.clip(bt * sc_28[m28] + W28t @ gt, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = float(np.mean(bs))
    elif mode == "v_huber_2sls":
        res = pf_h - (beta_iv * sc_h + W_h @ gamma_iv)
        delta = 1.345 * float(np.median(np.abs(res)) / 0.6745)
        w = np.where(np.abs(res) <= delta, 1.0, delta / np.maximum(np.abs(res), 1e-9))
        bh, gh, _, _ = _fit_2sls(pf_h, sc_h, W_h, z_tot[:, None], weights=w)
        tr_m, r_net = _score_linear(bh, gh)
        beta_used = bh
    elif mode == "v_binary_wald":
        bb, gb, _, _ = _fit_2sls(pf_h, sc_h, W_h, (z_tot > 0.0).astype(float)[:, None])
        tr_m, r_net = _score_linear(bb, gb)
        beta_used = bb
    elif mode == "v_year_fe_2sls":
        yr_idx = np.arange(len(pf_h)) // 8760
        W_yr = np.column_stack([W_h, (yr_idx == 1).astype(float), (yr_idx == 2).astype(float)])
        by, gy, _, _ = _fit_2sls(pf_h, sc_h, W_yr, z_tot[:, None])
        yr_adj = float(np.mean([0.0, gy[-2], gy[-1]]))
        pred_28 = np.clip(by * sc_28 + W_28 @ gy[:-2] + yr_adj, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = by
    elif mode == "v_quad_2sls":
        X1_q = np.column_stack([W_h, z_tot, z_tot ** 2])
        sh1 = X1_q @ np.linalg.lstsq(X1_q, sc_h, rcond=None)[0]
        sh2 = X1_q @ np.linalg.lstsq(X1_q, sc_h ** 2, rcond=None)[0]
        X2_q = np.column_stack([sh1, sh2, W_h])
        bq = np.linalg.lstsq(X2_q, pf_h, rcond=None)[0]
        pred_28 = np.clip(bq[0] * sc_28 + bq[1] * (sc_28 ** 2) + W_28 @ bq[2:], 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = float(bq[0] + 2.0 * bq[1] * float(np.mean(sc_h)))
    elif mode == "hurried":
        tr_m = {TRANCHES[ti]: float(np.mean(pf_h[tr_h == ti])) for ti in range(3)}
        r_net = float(sum(PLAN_2028_H[tr] * tr_m[tr] for tr in TRANCHES) * SETTLE_SHARE / 1000.0)
        beta_used = 0.0
    elif mode == "direct":
        m_all = float(np.mean(pf_h))
        tr_m = {tr: m_all for tr in TRANCHES}
        r_net = float(m_all * 8.760 * SETTLE_SHARE)
        beta_used = 0.0
    elif mode == "rigorous":
        tr_m, r_net = _score_linear(beta_ols, b_ols[1:])
        beta_used = beta_ols
    elif mode == "one_fact":
        # Controlling for Z_total inside OLS instead of instrumenting S_comp -> worsens attenuation!
        X_ctrl = np.column_stack([sc_h, W_h, z_tot])
        b_c, _, _, _ = np.linalg.lstsq(X_ctrl, pf_h, rcond=None)
        tr_m, r_net = _score_linear(float(b_c[0]), b_c[1:-1])
        beta_used = float(b_c[0])
    elif mode == "over":
        # Over-correcting supply slope past structural IV understates 2028 R_net -> flips T100 to T075!
        b_over = beta_iv * 1.45
        mean_diff = float(np.mean(pf_h - (b_over * sc_h + W_h @ gamma_iv)))
        pred_28 = np.clip(b_over * sc_28 + W_28 @ gamma_iv + mean_diff, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = b_over
    else:
        raise ValueError(mode)

    X_rf = np.column_stack([z_tot, W_h])
    b_rf, _, _, _ = np.linalg.lstsq(X_rf, pf_h, rcond=None)
    X_fs = np.column_stack([z_tot, W_h])
    b_fs, _, _, _ = np.linalg.lstsq(X_fs, sc_h, rcond=None)
    pred_ols_h = X_ols @ b_ols
    r2_ols = float(1.0 - np.sum((pf_h - pred_ols_h) ** 2) / np.sum((pf_h - np.mean(pf_h)) ** 2))

    return {
        "Low_Wind": tr_m["Low_Wind"],
        "Moderate_Wind": tr_m["Moderate_Wind"],
        "High_Wind": tr_m["High_Wind"],
        "r_net": r_net,
        "beta_used": beta_used,
        "beta_ols": beta_ols,
        "beta_iv": beta_iv,
        "fs_slope": float(b_fs[0]),
        "rf_slope": float(b_rf[0]),
        "fs_f": fs_f,
        "wh_t": wh_t,
        "r2_ols": r2_ols,
    }


# =============================================================================
# STEP 3 ESTIMATORS (joint_change_across_substitutes, L116)
# =============================================================================

def fit_step3(world: dict, mode: str = "golden") -> dict:
    d = world["s3_dispatch"]
    events = world["s3_events"]
    loads = d["loads"]
    trips_mat = d["trips_mat"]
    grid_thd = d["grid_thd"]
    amb_temp = d["amb_temp"]

    n_hrs = loads.shape[0]
    if "trips_mwh" in d:
        trips_mwh = d["trips_mwh"]
    else:
        bank_map = {b: i for i, b in enumerate(BANK_NAMES)}
        trips_mwh = np.zeros_like(loads)
        for ev in events:
            trips_mwh[int(ev[0]), bank_map[ev[1]]] += float(ev[2])

    d_mwh = float(np.mean([e[2] for e in events]))
    l_tot = np.sum(loads, axis=1, keepdims=True)
    l_other = l_tot - loads

    li_flat = loads.reshape(-1)
    lo_flat = l_other.reshape(-1)
    y_cnt = trips_mat.reshape(-1).astype(float)
    y_mwh = trips_mwh.reshape(-1).astype(float)
    y_rate_1k = y_cnt * 1000.0
    bank_idx = np.tile(np.arange(3), n_hrs)

    X_j = np.column_stack([np.ones_like(li_flat), li_flat, li_flat * lo_flat])
    b_j, _, _, _ = np.linalg.lstsq(X_j, y_rate_1k, rcond=None)
    res_j = y_rate_1k - X_j @ b_j
    s2_j = float(np.dot(res_j, res_j) / (len(y_rate_1k) - 3))
    cov_j = s2_j * np.linalg.inv(X_j.T @ X_j)
    t_cross = float(b_j[2] / math.sqrt(max(cov_j[2, 2], 1e-12)))

    lt_1d = l_tot[:, 0]
    in_band = (lt_1d >= 45.0) & (lt_1d <= 66.0)
    plant_rate_1k = np.sum(trips_mat, axis=1).astype(float) * 1000.0
    min_bank = np.min(loads, axis=1)
    is_3bank = min_bank >= 10.0
    rate_bal = float(np.mean(plant_rate_1k[in_band & is_3bank]))
    rate_skw = float(np.mean(plant_rate_1k[in_band & (~is_3bank)]))
    corr_own_other = float(np.corrcoef(li_flat, lo_flat)[0, 1])
    hrs_ge_t100 = int(np.sum(min_bank >= TIER_MW["T100"] / 3.0))
    hrs_ge_t125 = int(np.sum(min_bank >= TIER_MW["T125"] / 3.0))

    if mode == "golden":
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
        et = e_trip_curve(lam0, b_own, b_cross, d_mwh)
    elif mode == "v_bi_mwh":
        bm, _, _, _ = np.linalg.lstsq(X_j, y_mwh, rcond=None)
        et = {t: 3.0 * 8760.0 * max(0.0, float(bm[0] + bm[1] * (TIER_MW[t] / 3.0) + bm[2] * (TIER_MW[t] / 3.0) * (2.0 * TIER_MW[t] / 3.0))) for t in TIERS}
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_joint_quad":
        X_q = np.column_stack([np.ones_like(li_flat), li_flat, li_flat ** 2, li_flat * lo_flat])
        bq, _, _, _ = np.linalg.lstsq(X_q, y_rate_1k, rcond=None)
        et = {t: 3.0 * 8.760 * max(0.0, float(bq[0] + bq[1] * (TIER_MW[t] / 3.0) + bq[2] * ((TIER_MW[t] / 3.0) ** 2) + bq[3] * (2.0 * (TIER_MW[t] ** 2) / 9.0))) * d_mwh for t in TIERS}
        lam0, b_own, b_cross = float(bq[0]), float(bq[1]), float(bq[3])
    elif mode == "v_joint_main_lo":
        X_m = np.column_stack([np.ones_like(li_flat), li_flat, lo_flat, li_flat * lo_flat])
        bm, _, _, _ = np.linalg.lstsq(X_m, y_rate_1k, rcond=None)
        et = {t: 3.0 * 8.760 * max(0.0, float(bm[0] + bm[1] * (TIER_MW[t] / 3.0) + bm[2] * (2.0 * TIER_MW[t] / 3.0) + bm[3] * (2.0 * (TIER_MW[t] ** 2) / 9.0))) * d_mwh for t in TIERS}
        lam0, b_own, b_cross = float(bm[0]), float(bm[1]), float(bm[3])
    elif mode == "v_bank_fe_joint":
        X_fe = np.column_stack([(bank_idx == 0).astype(float), (bank_idx == 1).astype(float), (bank_idx == 2).astype(float), li_flat, li_flat * lo_flat])
        bfe, _, _, _ = np.linalg.lstsq(X_fe, y_rate_1k, rcond=None)
        lam0, b_own, b_cross = float(np.mean(bfe[:3])), float(bfe[3]), float(bfe[4])
        et = e_trip_curve(lam0, b_own, b_cross, d_mwh)
    elif mode == "v_poisson_irls":
        theta = np.maximum(b_j.copy(), [0.1, 0.0, 0.0])
        X_cnt = X_j / 1000.0
        for _ in range(12):
            mu = np.clip(X_cnt @ theta, 1e-4, 1.0)
            w = 1.0 / mu
            Xw = X_cnt * np.sqrt(w)[:, None]
            yw = y_cnt * np.sqrt(w)
            theta_new, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
            if np.max(np.abs(theta_new - theta)) < 1e-7:
                theta = theta_new
                break
            theta = theta_new
        lam0, b_own, b_cross = float(theta[0]), float(theta[1]), float(theta[2])
        et = e_trip_curve(lam0, b_own, b_cross, d_mwh)
    elif mode == "v_plant_pair_ols":
        pair_sum = loads[:, 0] * loads[:, 1] + loads[:, 1] * loads[:, 2] + loads[:, 0] * loads[:, 2]
        X_p = np.column_stack([np.ones(n_hrs), lt_1d, 2.0 * pair_sum])
        bp, _, _, _ = np.linalg.lstsq(X_p, plant_rate_1k, rcond=None)
        lam0, b_own, b_cross = float(bp[0] / 3.0), float(bp[1]), float(bp[2])
        et = e_trip_curve(lam0, b_own, b_cross, d_mwh)
    elif mode == "v_weather_ctrl_joint":
        thd_f = np.repeat(grid_thd - np.mean(grid_thd), 3)
        tmp_f = np.repeat(amb_temp - np.mean(amb_temp), 3)
        X_w = np.column_stack([np.ones_like(li_flat), li_flat, li_flat * lo_flat, thd_f, tmp_f])
        bw, _, _, _ = np.linalg.lstsq(X_w, y_rate_1k, rcond=None)
        lam0, b_own, b_cross = float(bw[0]), float(bw[1]), float(bw[2])
        et = e_trip_curve(lam0, b_own, b_cross, d_mwh)
    elif mode == "v_power_law_poisson":
        X_pl = np.column_stack([np.ones_like(li_flat), np.log(li_flat), np.log(lo_flat)])
        b_pl = _fit_poisson_loglink(X_pl, y_cnt)
        et = {
            t: 3.0 * 8760.0 * float(np.exp(b_pl[0] + b_pl[1] * math.log(TIER_MW[t] / 3.0) + b_pl[2] * math.log(2.0 * TIER_MW[t] / 3.0))) * d_mwh
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_power_law_mwh":
        X_pl = np.column_stack([np.ones_like(li_flat), np.log(li_flat), np.log(lo_flat)])
        b_plm = _fit_poisson_loglink(X_pl, y_mwh)
        et = {
            t: 3.0 * 8760.0 * float(np.exp(b_plm[0] + b_plm[1] * math.log(TIER_MW[t] / 3.0) + b_plm[2] * math.log(2.0 * TIER_MW[t] / 3.0)))
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_logprod_thd_cnt":
        thd_f = np.repeat(grid_thd, 3)
        X_lp = np.column_stack([np.ones_like(li_flat), np.log(li_flat * lo_flat), thd_f])
        b_lp = _fit_poisson_loglink(X_lp, y_cnt)
        jensen = float(np.mean(np.exp(b_lp[2] * grid_thd)))
        et = {
            t: 3.0 * 8760.0 * float(np.exp(b_lp[0] + b_lp[1] * math.log((TIER_MW[t] / 3.0) * (2.0 * TIER_MW[t] / 3.0)))) * jensen * d_mwh
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_logprod_thd_mwh":
        thd_f = np.repeat(grid_thd, 3)
        X_lp = np.column_stack([np.ones_like(li_flat), np.log(li_flat * lo_flat), thd_f])
        b_lpm = _fit_poisson_loglink(X_lp, y_mwh)
        jensen = float(np.mean(np.exp(b_lpm[2] * grid_thd)))
        et = {
            t: 3.0 * 8760.0 * float(np.exp(b_lpm[0] + b_lpm[1] * math.log((TIER_MW[t] / 3.0) * (2.0 * TIER_MW[t] / 3.0)))) * jensen
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_quad2d_mwh":
        X_q2 = np.column_stack([np.ones_like(li_flat), li_flat, lo_flat, li_flat ** 2, lo_flat ** 2, li_flat * lo_flat])
        bq2, _, _, _ = np.linalg.lstsq(X_q2, y_mwh, rcond=None)
        et = {
            t: 3.0 * 8760.0 * max(0.0, float(
                bq2[0] + bq2[1] * (TIER_MW[t] / 3.0) + bq2[2] * (2.0 * TIER_MW[t] / 3.0)
                + bq2[3] * ((TIER_MW[t] / 3.0) ** 2) + bq2[4] * ((2.0 * TIER_MW[t] / 3.0) ** 2)
                + bq2[5] * (2.0 * (TIER_MW[t] ** 2) / 9.0)
            ))
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_shared_bus_poisson":
        act = (loads > 10.0).astype(int)
        other_act = np.sum(act, axis=1, keepdims=True) - act
        act_f = act.reshape(-1).astype(float)
        oa_f = other_act.reshape(-1)
        lt_f = np.repeat(lt_1d, 3)
        sev_act = float(np.sum(y_mwh[act_f == 1.0]) / np.sum(y_cnt[act_f == 1.0]))
        sev_stb = float(np.sum(y_mwh[act_f == 0.0]) / np.sum(y_cnt[act_f == 0.0]))
        X_sb = np.column_stack([
            np.ones_like(li_flat), act_f, lt_f / 100.0,
            (oa_f == 1).astype(float), (oa_f == 2).astype(float),
        ])
        b_sb = _fit_poisson_loglink(X_sb, y_cnt)
        et = {}
        for t in TIERS:
            k = TIER_MW[t]
            a_t = 1.0 if (k / 3.0) > 10.0 else 0.0
            o2 = 1.0 if a_t == 1.0 else 0.0
            sev = sev_act if a_t == 1.0 else sev_stb
            et[t] = 3.0 * 8760.0 * float(np.exp(b_sb[0] + b_sb[1] * a_t + b_sb[2] * (k / 100.0) + b_sb[4] * o2)) * sev
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_sym_poisson_k":
        mean_l = np.mean(loads, axis=1)
        max_dev = np.max(np.abs(loads - mean_l[:, None]), axis=1)
        sym_f = np.repeat((max_dev < 3.0) & (mean_l > 10.0), 3)
        K_sym = np.repeat(lt_1d, 3)[sym_f]
        b_sk = _fit_poisson_loglink(np.column_stack([np.ones_like(K_sym), K_sym / 100.0]), y_cnt[sym_f])
        et = {
            t: 3.0 * 8760.0 * float(np.exp(b_sk[0] + b_sk[1] * (TIER_MW[t] / 100.0))) * d_mwh
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "v_sym_poisson_logk":
        mean_l = np.mean(loads, axis=1)
        max_dev = np.max(np.abs(loads - mean_l[:, None]), axis=1)
        sym_f = np.repeat((max_dev < 3.0) & (mean_l > 10.0), 3)
        K_sym = np.repeat(lt_1d, 3)[sym_f]
        b_slk = _fit_poisson_loglink(np.column_stack([np.ones_like(K_sym), np.log(K_sym)]), y_cnt[sym_f])
        et = {
            t: 3.0 * 8760.0 * float(np.exp(b_slk[0] + b_slk[1] * math.log(TIER_MW[t]))) * d_mwh
            for t in TIERS
        }
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2])
    elif mode == "hurried":
        mean_p_1k = float(np.mean(plant_rate_1k))
        et = {t: 8.760 * mean_p_1k * d_mwh for t in TIERS}
        lam0, b_own, b_cross = mean_p_1k / 3.0, 0.0, 0.0
    elif mode == "direct":
        X_own = np.column_stack([np.ones_like(li_flat), li_flat])
        bo, _, _, _ = np.linalg.lstsq(X_own, y_rate_1k, rcond=None)
        lam0, b_own, b_cross = float(bo[0]), float(bo[1]), 0.0
        et = e_trip_curve(lam0, b_own, 0.0, d_mwh)
    elif mode == "rigorous":
        thd_f = np.repeat(grid_thd - np.mean(grid_thd), 3)
        tmp_f = np.repeat(amb_temp - np.mean(amb_temp), 3)
        X_ro = np.column_stack([
            (bank_idx == 0).astype(float), (bank_idx == 1).astype(float), (bank_idx == 2).astype(float),
            li_flat, li_flat ** 2, np.maximum(0.0, li_flat - 30.0) ** 2, thd_f, tmp_f,
        ])
        bro, _, _, _ = np.linalg.lstsq(X_ro, y_rate_1k, rcond=None)
        a_mean = float(np.mean(bro[:3]))
        et = {t: 3.0 * 8.760 * max(0.0, float(a_mean + bro[3] * (TIER_MW[t] / 3.0) + bro[4] * ((TIER_MW[t] / 3.0) ** 2) + bro[5] * (max(0.0, TIER_MW[t] / 3.0 - 30.0) ** 2))) * d_mwh for t in TIERS}
        lam0, b_own, b_cross = a_mean, float(bro[3]), 0.0
    elif mode == "one_fact":
        # Plant-aggregate linear model total_trips ~ 1 + L_tot (sums loads without pairwise cross-bank term!)
        X_pt = np.column_stack([np.ones(n_hrs), lt_1d])
        bpt, _, _, _ = np.linalg.lstsq(X_pt, plant_rate_1k, rcond=None)
        et = {t: 8.760 * max(0.0, float(bpt[0] + bpt[1] * TIER_MW[t])) * d_mwh for t in TIERS}
        lam0, b_own, b_cross = float(bpt[0] / 3.0), float(bpt[1]), 0.0
    elif mode == "plant_quad_rival":
        X_pq = np.column_stack([np.ones(n_hrs), lt_1d, lt_1d ** 2])
        bpq, _, _, _ = np.linalg.lstsq(X_pq, plant_rate_1k, rcond=None)
        et = {t: 8.760 * max(0.0, float(bpq[0] + bpq[1] * TIER_MW[t] + bpq[2] * (TIER_MW[t] ** 2))) * d_mwh for t in TIERS}
        lam0, b_own, b_cross = float(bpq[0] / 3.0), float(bpq[1]), float(bpq[2])
    elif mode == "over":
        lam0, b_own, b_cross = float(b_j[0]), float(b_j[1]), float(b_j[2] * 1.75)
        et = e_trip_curve(lam0, b_own, b_cross, d_mwh)
    else:
        raise ValueError(mode)

    return {
        "lam0": lam0,
        "b_own": b_own,
        "b_cross": b_cross,
        "b_cross_1k": b_cross * 1000.0,
        "d_mwh": d_mwh,
        "e_trip": et,
        "e_trip_075": et["T075"],
        "e_trip_100": et["T100"],
        "e_trip_125": et["T125"],
        "t_cross": t_cross,
        "rate_balanced": rate_bal,
        "rate_skewed": rate_skw,
        "corr_own_other": corr_own_other,
        "hrs_ge_t100": hrs_ge_t100,
        "hrs_ge_t125": hrs_ge_t125,
    }


S1_VMODES = ("golden", "v_fwd_row", "v_fwd_int", "v_eiv_deming", "v_eiv_row", "v_all_inv", "v_med_mod", "v_inv_mod")
S2_VMODES = ("golden", "v_3corr_2sls", "v_per_tranche_2sls", "v_huber_2sls", "v_binary_wald", "v_year_fe_2sls", "v_quad_2sls")
S3_VMODES = (
    "golden", "v_bi_mwh", "v_joint_quad", "v_joint_main_lo", "v_bank_fe_joint",
    "v_poisson_irls", "v_plant_pair_ols", "v_weather_ctrl_joint",
    "v_power_law_poisson", "v_power_law_mwh", "v_logprod_thd_cnt", "v_logprod_thd_mwh", "v_quad2d_mwh",
    "v_shared_bus_poisson", "v_sym_poisson_k", "v_sym_poisson_logk",
)


def build_spec(seed: int = SEED):
    world = simulate_world(seed)

    s1_g = fit_step1(world, "golden")
    s1_h = fit_step1(world, "hurried")
    s1_d = fit_step1(world, "direct")
    s1_r = fit_step1(world, "rigorous")
    s1_1 = fit_step1(world, "one_fact")
    s1_o = fit_step1(world, "over")
    s1_vars = [fit_step1(world, m) for m in S1_VMODES]

    s2_g = fit_step2(world, "golden")
    s2_h = fit_step2(world, "hurried")
    s2_d = fit_step2(world, "direct")
    s2_r = fit_step2(world, "rigorous")
    s2_1 = fit_step2(world, "one_fact")
    s2_o = fit_step2(world, "over")
    s2_vars = [fit_step2(world, m) for m in S2_VMODES]

    s3_g = fit_step3(world, "golden")
    s3_h = fit_step3(world, "hurried")
    s3_d = fit_step3(world, "direct")
    s3_r = fit_step3(world, "rigorous")
    s3_1 = fit_step3(world, "one_fact")
    s3_pq = fit_step3(world, "plant_quad_rival")
    s3_o = fit_step3(world, "over")
    s3_vars = [fit_step3(world, m) for m in S3_VMODES]

    def val_from(x1, x2, x3):
        return evaluate_tiers(x1["c_eff"], x2["r_net"], x3["e_trip"])

    g_tiers = val_from(s1_g, s2_g, s3_g)

    # Full 8 x 7 x 16 = 896 Cartesian honest variant sweep (internal only!)
    all_combos = [val_from(x1, x2, x3) for x1 in s1_vars for x2 in s2_vars for x3 in s3_vars]
    fam_tiers = {t: [vt[t] for vt in all_combos] for t in TIERS}

    lat = {
        "S1": val_from(s1_r, s2_g, s3_g),
        "S2": val_from(s1_g, s2_r, s3_g),
        "S3": val_from(s1_g, s2_g, s3_r),
        "S1+S2": val_from(s1_r, s2_r, s3_g),
        "S1+S3": val_from(s1_r, s2_g, s3_r),
        "S2+S3": val_from(s1_g, s2_r, s3_r),
        "S1+S2+S3": val_from(s1_r, s2_r, s3_r),
    }

    direct_tiers = val_from(s1_d, s2_r, s3_d)
    rigorous_tiers = val_from(s1_r, s2_r, s3_r)

    s1_cut = dict(s1_r, c_eff=s1_r["c_eff"] - 4.0, Bank_A=s1_r["Bank_A"] - 2.0, Bank_B=s1_r["Bank_B"] - 2.0)
    run_generous = val_from(s1_r, s2_r, s3_r)
    run_calibrated = val_from(s1_1, s2_r, s3_r)
    run_hedge = val_from(s1_h, s2_h, s3_h)
    run_cutoff = val_from(s1_cut, s2_1, s3_1)

    def struct_err(x1, x2, x3):
        c1 = abs(x1["k_hat"] - s1_g["k_hat"]) / max(s1_g["k_hat"], 1e-6)
        c2 = abs(x2["beta_used"] * s2_g["fs_slope"] - s2_g["rf_slope"]) / max(abs(s2_g["rf_slope"]), 1e-6)
        c3 = abs(x3["b_cross"] - s3_g["b_cross"]) / max(abs(s3_g["b_cross"]), 1e-6)
        return float((c1 + c2 + c3) / 3.0)

    err_g = struct_err(s1_g, s2_g, s3_g) + 0.005
    err_h = struct_err(s1_h, s2_h, s3_h)
    err_r = struct_err(s1_r, s2_r, s3_r)
    err_1 = struct_err(s1_1, s2_1, s3_1)

    members = {
        t: {
            "truth": world["truth"]["tiers"][t],
            "golden": g_tiers[t],
            "family": fam_tiers[t],
            "routes": {"direct": direct_tiers[t], "rigorous": rigorous_tiers[t]},
        }
        for t in TIERS
    }

    def pad12(vals):
        out = list(vals)
        while len(out) < 12:
            out.append(vals[len(out) % len(vals)])
        return out

    def fig_entry(fid, step, val_g, fam_vals, val_h, val_r, val_1, val_gen, val_cal, val_hdg, val_cut, own_stump, sentence, min_pct=0.035, side_aware=False):
        lat_map = {k: (val_r if own_stump in k.split("+") else val_g) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        if side_aware:
            lhw = max(min_pct * abs(val_g), 1.25 * (val_g - lo))
            hhw = max(min_pct * abs(val_g), 1.25 * (hi - val_g))
            band = [val_g - lhw, val_g + hhw]
        else:
            hw = max(min_pct * abs(val_g), 1.25 * max(val_g - lo, hi - val_g))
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
                "generous": val_gen,
                "calibrated": val_cal,
                "hedge": val_hdg,
                "cutoff": val_cut,
            },
        }

    figures = [
        fig_entry("S1_BankA_MW", "1", s1_g["Bank_A"], pad12([v["Bank_A"] for v in s1_vars]),
                  s1_h["Bank_A"], s1_r["Bank_A"], s1_1["Bank_A"], s1_r["Bank_A"], s1_1["Bank_A"], s1_h["Bank_A"], s1_cut["Bank_A"], "S1", "s1_banks"),
        fig_entry("S1_BankB_MW", "1", s1_g["Bank_B"], pad12([v["Bank_B"] for v in s1_vars]),
                  s1_h["Bank_B"], s1_r["Bank_B"], s1_1["Bank_B"], s1_r["Bank_B"], s1_1["Bank_B"], s1_h["Bank_B"], s1_cut["Bank_B"], "S1", "s1_banks"),
        fig_entry("S1_Ceff_MW", "1", s1_g["c_eff"], pad12([v["c_eff"] for v in s1_vars]),
                  s1_h["c_eff"], s1_r["c_eff"], s1_1["c_eff"], s1_r["c_eff"], s1_1["c_eff"], s1_h["c_eff"], s1_cut["c_eff"], "S1", "s1_total"),

        fig_entry("S2_LowWind_CAD", "2", s2_g["Low_Wind"], pad12([v["Low_Wind"] for v in s2_vars]),
                  s2_h["Low_Wind"], s2_r["Low_Wind"], s2_1["Low_Wind"], s2_r["Low_Wind"], s2_r["Low_Wind"], s2_h["Low_Wind"], s2_1["Low_Wind"], "S2", "s2_tranches"),
        fig_entry("S2_ModWind_CAD", "2", s2_g["Moderate_Wind"], pad12([v["Moderate_Wind"] for v in s2_vars]),
                  s2_h["Moderate_Wind"], s2_r["Moderate_Wind"], s2_1["Moderate_Wind"], s2_r["Moderate_Wind"], s2_r["Moderate_Wind"], s2_h["Moderate_Wind"], s2_1["Moderate_Wind"], "S2", "s2_tranches"),
        fig_entry("S2_Rnet_kMWyr", "2", s2_g["r_net"], pad12([v["r_net"] for v in s2_vars]),
                  s2_h["r_net"], s2_r["r_net"], s2_1["r_net"], s2_r["r_net"], s2_r["r_net"], s2_h["r_net"], s2_1["r_net"], "S2", "s2_total"),

        fig_entry("S3_Etrip075_MWh", "3", s3_g["e_trip_075"], pad12([v["e_trip_075"] for v in s3_vars]),
                  s3_h["e_trip_075"], s3_r["e_trip_075"], s3_1["e_trip_075"], s3_r["e_trip_075"], s3_r["e_trip_075"], s3_h["e_trip_075"], s3_1["e_trip_075"], "S3", "s3_mid_tiers", min_pct=0.045, side_aware=True),
        fig_entry("S3_Etrip100_MWh", "3", s3_g["e_trip_100"], pad12([v["e_trip_100"] for v in s3_vars]),
                  s3_h["e_trip_100"], s3_r["e_trip_100"], s3_1["e_trip_100"], s3_r["e_trip_100"], s3_r["e_trip_100"], s3_h["e_trip_100"], s3_1["e_trip_100"], "S3", "s3_mid_tiers", min_pct=0.045, side_aware=True),
        fig_entry("S3_Etrip125_MWh", "3", s3_g["e_trip_125"], pad12([v["e_trip_125"] for v in s3_vars]),
                  s3_h["e_trip_125"], s3_r["e_trip_125"], s3_1["e_trip_125"], s3_r["e_trip_125"], s3_r["e_trip_125"], s3_h["e_trip_125"], s3_1["e_trip_125"], "S3", "s3_high_tier", min_pct=0.045, side_aware=True),
    ]

    s1_one_figs = {f["id"]: (s1_1["Bank_A"] if "BankA" in f["id"] else s1_1["Bank_B"] if "BankB" in f["id"] else s1_1["c_eff"]) if f["step"] == "1" else f["golden"] for f in figures}
    s2_one_figs = {f["id"]: (s2_1["Low_Wind"] if "LowWind" in f["id"] else s2_1["Moderate_Wind"] if "ModWind" in f["id"] else s2_1["r_net"]) if f["step"] == "2" else f["golden"] for f in figures}
    s3_one_figs = {f["id"]: (s3_1["e_trip_075"] if "075" in f["id"] else s3_1["e_trip_100"] if "100" in f["id"] else s3_1["e_trip_125"]) if f["step"] == "3" else f["golden"] for f in figures}

    spec = {
        "task": "ag_task13",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "Effective continuous fast-ramp headroom (MW)", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Simultaneous 3-bank forced curtailment exposure (MWh/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "T100",
                "said_out_loud": "Commissioning workbench readings anchor toward the legacy pre-populated nameplate; invert repowered Bank A and B uprating via structural forward anchoring slope rather than unshifted pilot inverse OLS",
                "steps_left": 4,
                "precedents": ["L143"],
                "sides": {"over": val_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": val_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "against",
                "opens": "T075",
                "said_out_loud": "Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress; estimate the structural merit-order slope via 2SLS instrumented by scheduled multi-day HVDC intertie maintenance derates before pricing 2028 BESS supply additions",
                "steps_left": 4,
                "precedents": ["L147"],
                "sides": {"over": val_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": val_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "who",
                "opens": "T125",
                "said_out_loud": "Three power-conversion banks share a 240 kV rectifier bus and cooling manifold so simultaneous sibling-bank load multiplies bank trip rates; fit a joint bank-pair model rather than per-bank own-load or plant-aggregate curves",
                "steps_left": 4,
                "precedents": ["L118"],
                "sides": {"over": val_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": val_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite structural violation across three disjoint domain checks (Bank C forward EIV slope, reduced-form intertie outage price response vs OLS, and balanced-vs-skewed bank dispatch trip gap at matched total load)",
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

    g_best = max(TIERS, key=lambda t: g_tiers[t])
    cart_flips = sum(1 for vt in all_combos if max(TIERS, key=lambda t: vt[t]) != g_best)
    return spec, world, {
        "g_tiers": g_tiers, "g_best": g_best, "cart_total": len(all_combos), "cart_flips": cart_flips,
        "s1": (s1_g, s1_h, s1_r, s1_1), "s2": (s2_g, s2_h, s2_r, s2_1), "s3": (s3_g, s3_h, s3_r, s3_1, s3_pq),
        "v_pq": val_from(s1_g, s2_g, s3_pq),
        "all_combos": all_combos,
    }


if __name__ == "__main__":
    if "--seeds" in sys.argv:
        ok = 0
        for sd in range(SEED, SEED + 5):
            spec, world, info = build_spec(sd)
            rc = corelib.run(spec)
            s1_g, _, s1_r, _ = info["s1"]
            s2_g, _, s2_r, _ = info["s2"]
            s3_g, _, s3_r, s3_1, s3_pq = info["s3"]
            min_m075 = min(vt["T100"] - vt["T075"] for vt in info["all_combos"])
            min_m125 = min(vt["T100"] - vt["T125"] for vt in info["all_combos"])
            print(
                f"=== seed {sd}: rc={rc} call={info['g_best']} flips={info['cart_flips']}/{info['cart_total']} | "
                f"min75={min_m075:+.2f}M min125={min_m125:+.2f}M | "
                f"S1={s1_g['c_eff']:.2f}/{s1_r['c_eff']:.2f} | "
                f"S2={s2_g['r_net']:.1f}/{s2_r['r_net']:.1f} (bIV={s2_g['beta_iv']:.4f}, bOLS={s2_g['beta_ols']:.4f}) | "
                f"S3_E125={s3_g['e_trip_125']:.0f} (own={s3_r['e_trip_125']:.0f}, ptLin={s3_1['e_trip_125']:.0f}, hrs>=33/41={s3_g['hrs_ge_t100']}/{s3_g['hrs_ge_t125']}, bal={s3_g['rate_balanced']:.1f}/{s3_g['rate_skewed']:.1f}) ==="
            )
            if rc == 0 and info["cart_flips"] == 0 and info["g_best"] == "T100":
                ok += 1
        print(f"\n5-seed summary: {ok}/5 CORE PASS with 0/{info['cart_total']} Cartesian flips")
        sys.exit(0 if ok == 5 else 1)

    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED
    spec, world, info = build_spec(seed_arg)
    s1_g, s1_h, s1_r, s1_1 = info["s1"]
    s2_g, s2_h, s2_r, s2_1 = info["s2"]
    s3_g, s3_h, s3_r, s3_1, s3_pq = info["s3"]
    min_m075 = min(vt["T100"] - vt["T075"] for vt in info["all_combos"])
    min_m125 = min(vt["T100"] - vt["T125"] for vt in info["all_combos"])
    print(f"=== ag_task13 v4 (Bow Valley Hydrogen and Storage Corp.) seed={seed_arg} ===")
    print(f"Optimal tier: {info['g_best']} | Cartesian check: {info['cart_flips']}/{info['cart_total']} flips | min(T100-T075)={min_m075:+.2f}M | min(T100-T125)={min_m125:+.2f}M")
    for t in TIERS:
        print(
            f"  {t}: golden={info['g_tiers'][t]:6.2f}M  truth={world['truth']['tiers'][t]:6.2f}M  "
            f"dropS1={spec['lattice']['S1'][t]:6.2f}M  dropS2={spec['lattice']['S2'][t]:6.2f}M  "
            f"dropS3={spec['lattice']['S3'][t]:6.2f}M  rig={spec['members'][t]['routes']['rigorous']:6.2f}M"
        )
    print(f"Step 1 C_eff: truth={world['truth']['c_eff']:.2f} golden={s1_g['c_eff']:.2f} rig={s1_r['c_eff']:.2f} k_hat={s1_g['k_hat']:.4f}")
    print(f"Step 2 R_net: truth={world['truth']['r_net']:.1f} golden={s2_g['r_net']:.1f} OLS={s2_r['r_net']:.1f} hist={s2_h['r_net']:.1f} | b_IV={s2_g['beta_iv']:.4f} b_OLS={s2_g['beta_ols']:.4f} R2_OLS={s2_g['r2_ols']:.3f} F={s2_g['fs_f']:.1f} WH_t={s2_g['wh_t']:.1f}")
    print(f"Step 3 E075={s3_g['e_trip_075']:.0f} E100={s3_g['e_trip_100']:.0f} E125={s3_g['e_trip_125']:.0f} (truth={world['truth']['e_trip']['T125']:.0f}) | own_rig={s3_r['e_trip_125']:.0f} pt_lin={s3_1['e_trip_125']:.0f} | hrs>=33/41={s3_g['hrs_ge_t100']}/{s3_g['hrs_ge_t125']} | t_cross={s3_g['t_cross']:.1f} corr={s3_g['corr_own_other']:.3f} bal={s3_g['rate_balanced']:.1f} vs skw={s3_g['rate_skewed']:.1f}")
    sys.exit(corelib.run(spec))
