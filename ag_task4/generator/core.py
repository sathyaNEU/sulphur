#!/usr/bin/env python3
"""ag_task4/generator/core.py: Kattegat Metropolitan Mobility Agency (Gothenburg, Sweden, SEK).
Level 5 v4-Hardened Opportunity-Sizing / Capital Allocation Core
(Urban & Regional Science / municipal-service-demand-resource-allocation).

Evaluates 2027 Annualized Corridor Electrification Relief Value V_{r,2027} (SEK millions) and
allocates the fixed SEK 420.0M 2027 Metropolitan Electric Fleet & Depot Capital Envelope across
7 Gothenburg transit corridors (HAGA-01, LIND-02, MOLO-03, FRID-04, ANGE-05, PART-06, TORSL-07)
under Capital Allocation Standard KMMA-CAP-2027:
  Full Depot & E-Bus Conversion : V_{r,2027} >= 42.0 SEK M
  Standard E-Bus Fleet Upgrade  : 25.0 <= V_{r,2027} < 42.0 SEK M
  Defer to 2028                 : V_{r,2027} < 25.0 SEK M

Standard KMMA-CAP-2027 Corridor Value Identity:
  V_{r,2027} = G_{r,cycle,2027} + E_{r,slip,2027} + M_{r,mode,2027}
  Funded corridors (V_{r,2027} >= 25.0M) share the SEK 420.0M 2027 Capital Envelope proportionally
  to V_{r,2027}; Deferred corridors (< 25.0M) receive SEK 0.0M in 2027.

Three genuinely independent, open-ground, non-closed observation-process stumps:
  S1 (when / uncounted_state_rebuilt_from_own_cycle):
      Fleet battery telemetry polls buses at fixed clock-hour intervals (random phase phi in [0.05, 0.88]
      of each corridor's round-trip route cycle) rather than at end-of-cycle terminal arrival (phi = 1.0).
      Because return-leg uphill gradients and winter HVAC cabin heating load accelerate discharge convexly
      toward cycle end (phi^beta, beta > 1), raw polled SoC troughs and phase-averaged linear regressions
      miss end-of-cycle winter (-6 C) deep-discharge deficits and avoided deadhead relief-bus costs.
      Opens LIND-02 (Full Conversion >= 42.0M).

  S2 (how / scheduled_completion_slippage):
      Corridor 2027 depot electrification energy & maintenance savings accrue only for the months of 2027
      after each corridor's substation feeder upgrade actually commissions. The 2027 Capital Works Schedule
      lists optimistic planned commissioning months, while the 2021-2026 Municipal Works Log records
      historical slippage driven by heritage-zone excavation permits, trenching length, transformer tier,
      and utility queue depth (with right-censored ongoing 2026 works). Taking scheduled dates at face
      value or applying one pooled historical average delay grossly over-credits deep-trenching PART-06,
      falsely pushing PART-06 above 42.0M.
      Opens PART-06 (Standard Upgrade < 42.0M, vs reflex/schedule >= 42.0M).

  S3 (against / experiment_reaches_one_reader):
      The 2026 Off-Peak Fare-Integration Pilot reduced transfer fares ONLY on SMART_CARD tap-in readers
      due to legacy clearing-gateway rules, leaving MOBILE_APP and EMPLOYER_PASS riders un-discounted.
      Under the 2027 all-channel rollout, mode-shift value spans all three payment channels with distinct
      price elasticities identified from the 2024-2026 Regional Tariff Adjustment Ledger (MOBILE_APP ~1.6x
      SMART_CARD; EMPLOYER_PASS ~0.35x SMART_CARD). Raw pilot total-ridership lift, corridor-level DiD,
      and flat 1/share_card gross-ups severely misprice mobile-app-heavy HAGA-01.
      Opens HAGA-01 (Full Conversion >= 42.0M).
"""
import os
import sys

import numpy as np
from scipy.optimize import least_squares, minimize

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 4047
CORRIDORS = ["HAGA-01", "LIND-02", "MOLO-03", "FRID-04", "ANGE-05", "PART-06", "TORSL-07"]
TIER_LINES = [25.0, 42.0]  # <25 Defer, 25..<42 Standard Upgrade, >=42 Full Conversion
BUDGET_SEK_M = 420.0

# S1 true fleet battery cycle-discharge parameters (unseen by golden estimator)
# SoC_drop(phi, T, grade, load) = (c_base + c_cold * max(0, 14 - T) + c_gl * grade * load_ton) * (T_cycle/60) * phi^beta_phi
TRUE_S1_CBASE = 14.5
TRUE_S1_CCOLD = 1.12
TRUE_S1_CGL = 1.65
TRUE_S1_BETA = 1.85
S1_TEMP_2027 = -6.0       # Standard KMMA-CAP-2027 winter design temperature (-6 C)
S1_SOC_DEP = 92.0         # Standard terminal departure SoC (%)
S1_RESERVE_FLOOR = 20.0   # Safety reserve SoC (%) -> usable window = 72.0 pp

# S2 true substation commissioning slippage model (log-normal accelerated failure time / Weibull AFT, unseen by golden)
# log(slip_months) = b0 + b_trench * (trench_km) + b_herit * heritage + b_kv * hi_kv + b_queue * queue_depth + noise
TRUE_S2_B0 = 0.25
TRUE_S2_BTRENCH = 0.58
TRUE_S2_BHERIT = 0.72
TRUE_S2_BKV = 0.34
TRUE_S2_BQUEUE = 0.14
TRUE_S2_SIG = 0.22

# S3 true channel fare-elasticity multipliers relative to SMART_CARD (=1.00) (unseen by golden)
# Channels: 0=SMART_CARD, 1=MOBILE_APP, 2=EMPLOYER_PASS
CHANNELS = ["SMART_CARD", "MOBILE_APP", "EMPLOYER_PASS"]
TRUE_CH_MULT = np.array([1.00, 1.68, 0.32])
TRUE_PILOT_DISC = 0.25    # 25% transfer-fare discount in 2026 pilot (SMART_CARD only) and 2027 full rollout (all channels)

# Per-corridor operational, infrastructure & demand parameters:
# Target Golden tiers:
#   Full Conversion (>= 42.0M): LIND-02 (~53M, S1), HAGA-01 (~52M, S3), ANGE-05 (~53M, forced)
#   Standard Upgrade [25, 42):  PART-06 (~33M, S2 - reflex pushes >=42!), MOLO-03 (~34M, forced), FRID-04 (~34M, forced)
#   Defer (< 25.0M):            TORSL-07 (~18M, forced)
CORR_PARAMS = {
    "LIND-02": {
        # S1 opened: long cycle (78 min), steep bridge/hill grade (4.8%), heavy load -> huge end-of-cycle winter deficit!
        "cycle_min": 78.0, "grade_pct": 4.8, "load_ton": 5.2, "swap_val_per_pp": 0.44,
        # S2 low slippage (modular riverfront pad, planned month 2.0)
        "plan_month": 2.0, "trench_km": 0.4, "heritage": 0, "hi_kv": 0, "queue_depth": 1, "full_yr_elec_m": 15.0,
        # S3 moderate SMART_CARD share (52%)
        "ch_share": [0.52, 0.28, 0.20], "base_card_elast": 0.46, "annual_mode_rev_m": 62.0,
    },
    "PART-06": {
        # S1 moderate cycle
        "cycle_min": 58.0, "grade_pct": 2.9, "load_ton": 4.0, "swap_val_per_pp": 0.48,
        # S2 opened (UPWARD under reflex/OFS!): planned month 1.5, deep heritage trenching -> golden ~3.7M, pooled ~27M, schedule ~37.6M!
        "plan_month": 1.5, "trench_km": 2.05, "heritage": 1, "hi_kv": 1, "queue_depth": 4, "full_yr_elec_m": 43.0,
        # S3 moderate balanced shares
        "ch_share": [0.46, 0.34, 0.20], "base_card_elast": 0.48, "annual_mode_rev_m": 124.0,
    },
    "HAGA-01": {
        # S1 moderate cycle
        "cycle_min": 54.0, "grade_pct": 2.8, "load_ton": 3.8, "swap_val_per_pp": 0.38,
        # S2 moderate low slippage
        "plan_month": 2.5, "trench_km": 0.7, "heritage": 0, "hi_kv": 0, "queue_depth": 2, "full_yr_elec_m": 14.0,
        # S3 opened: only 16% SMART_CARD, 74% MOBILE_APP (high elasticity 1.68x!) -> golden ~51M, OFS_S3 ~40M, DID ~22M!
        "ch_share": [0.16, 0.74, 0.10], "base_card_elast": 0.58, "annual_mode_rev_m": 175.0,
    },
    "ANGE-05": {
        # Forced Tier 2 (~55M): strong across all three, low slippage, balanced channels so stays >=42 under single drops!
        "cycle_min": 64.0, "grade_pct": 3.4, "load_ton": 4.4, "swap_val_per_pp": 0.42,
        "plan_month": 1.5, "trench_km": 0.3, "heritage": 0, "hi_kv": 0, "queue_depth": 1, "full_yr_elec_m": 30.0,
        "ch_share": [0.58, 0.26, 0.16], "base_card_elast": 0.52, "annual_mode_rev_m": 130.0,
    },
    "MOLO-03": {
        # Forced Tier 1 (~36M): moves under S1, S2, S3; flips >=42 under OVER_S1 and OVER_S3!
        "cycle_min": 60.0, "grade_pct": 3.2, "load_ton": 4.1, "swap_val_per_pp": 0.46,
        "plan_month": 2.0, "trench_km": 1.4, "heritage": 0, "hi_kv": 1, "queue_depth": 3, "full_yr_elec_m": 22.0,
        "ch_share": [0.42, 0.34, 0.24], "base_card_elast": 0.48, "annual_mode_rev_m": 124.0,
    },
    "FRID-04": {
        # Forced Tier 1 (~34M): moves under S1, S2, S3; flips >=42 under OVER_S1/S3!
        "cycle_min": 58.0, "grade_pct": 3.1, "load_ton": 4.1, "swap_val_per_pp": 0.46,
        "plan_month": 2.5, "trench_km": 1.2, "heritage": 1, "hi_kv": 0, "queue_depth": 2, "full_yr_elec_m": 23.0,
        "ch_share": [0.40, 0.38, 0.22], "base_card_elast": 0.46, "annual_mode_rev_m": 114.0,
    },
    "TORSL-07": {
        # Forced Tier 0 Defer (~16.5M < 25M): short cycle, industrial outskirts, deep trenching + heavy EMPLOYER_PASS -> reflex misses cleanly!
        "cycle_min": 48.0, "grade_pct": 2.3, "load_ton": 3.5, "swap_val_per_pp": 0.42,
        "plan_month": 3.0, "trench_km": 1.85, "heritage": 0, "hi_kv": 1, "queue_depth": 4, "full_yr_elec_m": 24.0,
        "ch_share": [0.30, 0.22, 0.48], "base_card_elast": 0.44, "annual_mode_rev_m": 86.0,
    },
}


def simulate_world(seed=SEED):
    """Simulate 2026 fleet battery telemetry, 2021-2026 substation works log, and 2024-2026 fare pilot/tariff records."""
    rng = np.random.default_rng(seed)

    # 1. S1: Clock-hour fleet battery telemetry polls (n=3,600 per corridor = 25,200 polls in core & shipped CSV!)
    s1_polls = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        n = 3600
        # Clock-hour telemetry polls rarely catch exact phi=1.0; smooth Beta(2.0, 2.5) on [0.05, 0.88]
        phi = 0.05 + 0.83 * rng.beta(2.0, 2.5, size=n)
        # 2026 Gothenburg ambient temperatures (-5 C winter to +23 C summer; smooth logistic/normal without hard clip pileup)
        temp_c = 7.5 + 14.5 * np.tanh(rng.normal(0.0, 0.55, size=n))
        # Realistic passenger + equipment payload variation (positive log-normal around corridor mean, no clip pileup)
        load_t = cp["load_ton"] * np.exp(rng.normal(-0.015, 0.17, size=n))
        cold = np.maximum(0.0, 14.0 - temp_c)
        rate = TRUE_S1_CBASE + TRUE_S1_CCOLD * cold + TRUE_S1_CGL * cp["grade_pct"] * load_t
        soc_drop = rate * (cp["cycle_min"] / 60.0) * (phi ** TRUE_S1_BETA)
        soc_obs = S1_SOC_DEP - soc_drop + rng.normal(0.0, 1.35, size=n)
        # Ensure physical bounds smoothly without flat pileup (rare tail redraw only if < 3% or > 97%)
        bad = (soc_obs < 3.5) | (soc_obs > 96.5)
        if np.any(bad):
            soc_obs[bad] = np.where(soc_obs[bad] < 3.5, 4.0 + rng.uniform(0.0, 2.0, size=int(bad.sum())),
                                    94.0 + rng.uniform(0.0, 2.0, size=int(bad.sum())))
        # True 2027 end-of-cycle (phi=1.0) winter (-6 C) deficit below S1_RESERVE_FLOOR (20%):
        cold_27 = max(0.0, 14.0 - S1_TEMP_2027)
        rate_27 = TRUE_S1_CBASE + TRUE_S1_CCOLD * cold_27 + TRUE_S1_CGL * cp["grade_pct"] * cp["load_ton"]
        eoc_drop_27 = rate_27 * (cp["cycle_min"] / 60.0)
        true_g = cp["swap_val_per_pp"] * max(0.0, eoc_drop_27 - 30.0)
        s1_polls[r] = {
            "phi": phi,
            "temp_c": temp_c,
            "load_t": load_t,
            "soc_obs": soc_obs,
            "true_eoc_drop_27": float(eoc_drop_27),
            "true_g_2027": float(true_g),
        }

    # 2. S2: 2021-2026 Municipal Substation & Feeder Commissioning Log (n=180 projects, ~24 right-censored ongoing at 2026-12-31)
    n_proj = 180
    plan_start_m = rng.uniform(0.0, 68.0, size=n_proj)  # months since Jan 2021 (cutoff = 72.0 = Dec 2026)
    trench_km = np.round(rng.uniform(0.2, 2.8, size=n_proj), 2)
    heritage = rng.binomial(1, 0.35, size=n_proj)
    hi_kv = rng.binomial(1, 0.42, size=n_proj)
    queue_depth = rng.integers(1, 6, size=n_proj)
    mu_log_slip = (
        TRUE_S2_B0
        + TRUE_S2_BTRENCH * trench_km
        + TRUE_S2_BHERIT * heritage
        + TRUE_S2_BKV * hi_kv
        + TRUE_S2_BQUEUE * queue_depth
    )
    true_slip = np.exp(mu_log_slip + rng.normal(0.0, TRUE_S2_SIG, size=n_proj))
    censor_limit = 72.0 - plan_start_m  # remaining months until Dec 2026 cutoff
    completed = (true_slip <= censor_limit).astype(int)
    obs_slip = np.minimum(true_slip, censor_limit)
    # Mark last ~45 projects (plan_start >= 48) as recent 2025-2026 vintage for falsification F2
    vintage_year = 2021 + (plan_start_m // 12).astype(int)

    s2_true = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        mu_r = (
            TRUE_S2_B0
            + TRUE_S2_BTRENCH * cp["trench_km"]
            + TRUE_S2_BHERIT * cp["heritage"]
            + TRUE_S2_BKV * cp["hi_kv"]
            + TRUE_S2_BQUEUE * cp["queue_depth"]
        )
        # Expected slippage E[exp(N(mu, sig^2))] = exp(mu + 0.5*sig^2)
        exp_slip = float(np.exp(mu_r + 0.5 * TRUE_S2_SIG ** 2))
        eff_month = cp["plan_month"] + exp_slip
        active_frac = max(0.0, (12.0 - eff_month) / 12.0)
        s2_true[r] = {
            "exp_slip": exp_slip,
            "active_frac": active_frac,
            "true_e_2027": cp["full_yr_elec_m"] * active_frac,
        }

    s2_log = {
        "plan_start_m": plan_start_m,
        "trench_km": trench_km,
        "heritage": heritage,
        "hi_kv": hi_kv,
        "queue_depth": queue_depth,
        "obs_slip": obs_slip,
        "completed": completed,
        "vintage_year": vintage_year,
        "s2_true": s2_true,
    }

    # 3. S3: 2026 Off-Peak Fare-Integration Pilot (52 corridor-weeks x 7 corridors; SMART_CARD only discounted!)
    #        + 2024-2025 Historical Channel-Specific Fare Tariff Ledger (6 tariff events x 7 corridors x 3 channels)
    #        providing clean identification of relative channel price elasticities!
    s3_pilot = {}
    s3_tariff = []
    # Generate 6 historical regional fare-adjustment events (2024 Q1..2025 Q4) with independent channel price moves
    tariff_moves = [
        ("2024-Q1", np.array([0.06, 0.00, 0.02])),
        ("2024-Q2", np.array([0.00, 0.08, 0.00])),
        ("2024-Q3", np.array([0.04, 0.04, 0.10])),
        ("2024-Q4", np.array([-0.05, 0.00, 0.00])),
        ("2025-Q1", np.array([0.00, -0.07, 0.05])),
        ("2025-Q3", np.array([0.05, 0.09, -0.06])),
    ]
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        shares = np.array(cp["ch_share"], dtype=float)
        e_card = cp["base_card_elast"]
        # 2026 weekly pilot (52 weeks): randomized pilot_active (~26 weeks on)
        w = np.arange(52, dtype=float)
        seas = 1.0 + 0.08 * np.sin(2.0 * np.pi * w / 52.0)
        pilot_on = rng.binomial(1, 0.50, size=52)
        base_weekly_board = 40000.0 * (cp["annual_mode_rev_m"] / 100.0) * seas
        # ONLY channel 0 (SMART_CARD) gets the 25% discount during pilot_on == 1!
        ch_board = np.zeros((52, 3))
        for k in range(3):
            lift_k = (e_card * TRUE_CH_MULT[k] * TRUE_PILOT_DISC) if k == 0 else 0.0
            noise_k = rng.normal(0.0, 0.014, size=52)
            ch_board[:, k] = base_weekly_board * shares[k] * (1.0 + lift_k * pilot_on + noise_k)
        tot_board = ch_board.sum(axis=1)

        # Historical tariff responses per channel (dlog_ridership = -e_r * mult_k * dlog_price_k + noise)
        for ev_id, dprice in tariff_moves:
            for k in range(3):
                if abs(dprice[k]) < 1e-6:
                    continue
                dlog_q = -e_card * TRUE_CH_MULT[k] * dprice[k] + rng.normal(0.0, 0.0045)
                s3_tariff.append({
                    "corridor": r,
                    "event": ev_id,
                    "channel": k,
                    "dlog_p": float(dprice[k]),
                    "dlog_q": float(dlog_q),
                    "is_2025": ev_id.startswith("2025"),
                })

        # True 2027 all-channel rollout fractional lift = sum_k share_k * e_card * TRUE_CH_MULT[k] * TRUE_PILOT_DISC
        true_lift_27 = float(np.sum(shares * e_card * TRUE_CH_MULT * TRUE_PILOT_DISC))
        true_m_27 = cp["annual_mode_rev_m"] * true_lift_27
        s3_pilot[r] = {
            "pilot_on": pilot_on,
            "seas": seas,
            "ch_board": ch_board,
            "tot_board": tot_board,
            "shares": shares,
            "true_lift_27": true_lift_27,
            "true_m_2027": true_m_27,
        }

    return {
        "s1": s1_polls,
        "s2": s2_log,
        "s3_pilot": s3_pilot,
        "s3_tariff": s3_tariff,
    }


def true_values(data):
    out = {}
    for r in CORRIDORS:
        g = data["s1"][r]["true_g_2027"]
        e = data["s2"]["s2_true"][r]["true_e_2027"]
        m = data["s3_pilot"][r]["true_m_2027"]
        out[r] = g + e + m
    return out


# =============================================================================
# S1 ESTIMATORS: Cycle-Phase Battery Discharge Reconstruction
# =============================================================================
def fit_s1_golden(data, loss="linear", form="power", sub_mask_mode="all"):
    """Blindly fit cycle-phase discharge trajectory SoC_dep - SoC(phi) from telemetry polls."""
    rows_y, rows_cold, rows_gl, rows_cyc, rows_phi, rows_corr = [], [], [], [], [], []
    for ci, r in enumerate(CORRIDORS):
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        mask = np.ones(len(sd["phi"]), dtype=bool)
        if sub_mask_mode == "cold_half":
            mask = sd["temp_c"] <= np.median(sd["temp_c"])
        elif sub_mask_mode == "late_half":
            mask = sd["phi"] >= 0.30
        rows_y.append(S1_SOC_DEP - sd["soc_obs"][mask])
        rows_cold.append(np.maximum(0.0, 14.0 - sd["temp_c"][mask]))
        rows_gl.append(cp["grade_pct"] * sd["load_t"][mask])
        rows_cyc.append(np.full(mask.sum(), cp["cycle_min"] / 60.0))
        rows_phi.append(sd["phi"][mask])
        rows_corr.append(np.full(mask.sum(), ci))

    y = np.concatenate(rows_y)
    cold = np.concatenate(rows_cold)
    gl = np.concatenate(rows_gl)
    cyc = np.concatenate(rows_cyc)
    phi = np.concatenate(rows_phi)

    if form == "power":
        def res(par):
            c0, c1, c2, beta = par
            pred = (c0 + c1 * cold + c2 * gl) * cyc * (phi ** beta)
            return pred - y
        sol = least_squares(res, x0=[12.0, 1.0, 1.5, 1.6], bounds=([1.0, 0.1, 0.1, 0.6], [40.0, 5.0, 6.0, 3.5]), loss=loss, f_scale=1.5)
        c0, c1, c2, beta = sol.x
        def pred_fn(cold_a, gl_a, cyc_a, phi_a):
            return (c0 + c1 * cold_a + c2 * gl_a) * cyc_a * (phi_a ** beta)
        pdict = {"c0": float(c0), "c1": float(c1), "c2": float(c2), "beta": float(beta)}
    elif form == "poly2":
        # Two-term phase polynomial (a*phi + b*phi^2) without forcing pure power law
        def res(par):
            c0, c1, c2, w1 = par
            g_phi = w1 * phi + (1.0 - w1) * (phi ** 2)
            pred = (c0 + c1 * cold + c2 * gl) * cyc * g_phi
            return pred - y
        sol = least_squares(res, x0=[12.0, 1.0, 1.5, 0.2], bounds=([1.0, 0.1, 0.1, -0.5], [40.0, 5.0, 6.0, 1.5]), loss=loss, f_scale=1.5)
        c0, c1, c2, w1 = sol.x
        def pred_fn(cold_a, gl_a, cyc_a, phi_a):
            return (c0 + c1 * cold_a + c2 * gl_a) * cyc_a * (w1 * phi_a + (1.0 - w1) * (phi_a ** 2))
        pdict = {"c0": float(c0), "c1": float(c1), "c2": float(c2), "w1": float(w1)}
    else:  # fixed_beta_18
        def res(par):
            c0, c1, c2 = par
            pred = (c0 + c1 * cold + c2 * gl) * cyc * (phi ** 1.80)
            return pred - y
        sol = least_squares(res, x0=[12.0, 1.0, 1.5], bounds=([1.0, 0.1, 0.1], [40.0, 5.0, 6.0]), loss=loss, f_scale=1.5)
        c0, c1, c2 = sol.x
        def pred_fn(cold_a, gl_a, cyc_a, phi_a):
            return (c0 + c1 * cold_a + c2 * gl_a) * cyc_a * (phi_a ** 1.80)
        pdict = {"c0": float(c0), "c1": float(c1), "c2": float(c2), "beta": 1.80}

    # Falsification F1: RMSE on late-phase (phi >= 0.72) cold-weather (temp <= 4 C) telemetry polls
    f1_sq = []
    out = {}
    cold_27 = max(0.0, 14.0 - S1_TEMP_2027)
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        m = (sd["phi"] >= 0.72) & (sd["temp_c"] <= 4.0)
        pred_m = pred_fn(np.maximum(0.0, 14.0 - sd["temp_c"][m]), cp["grade_pct"] * sd["load_t"][m], cp["cycle_min"] / 60.0, sd["phi"][m])
        f1_sq.append((pred_m - (S1_SOC_DEP - sd["soc_obs"][m])) ** 2)
        eoc_27 = float(pred_fn(cold_27, cp["grade_pct"] * cp["load_ton"], cp["cycle_min"] / 60.0, 1.0))
        out[r] = cp["swap_val_per_pp"] * max(0.0, eoc_27 - 30.0)

    f1_rmse = float(np.sqrt(np.mean(np.concatenate(f1_sq))))
    return out, pdict, f1_rmse


def fit_s1_shortcuts(data):
    out = {}
    cold_27 = max(0.0, 14.0 - S1_TEMP_2027)

    # 1. Direct: raw p95 observed SoC drop per corridor (ignores unpolled phi->1.0 & -6 C winter envelope)
    d_dir, f1_dir = {}, []
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        drop_obs = S1_SOC_DEP - sd["soc_obs"]
        p95 = float(np.percentile(drop_obs, 95))
        d_dir[r] = cp["swap_val_per_pp"] * max(0.0, p95 - 30.0)
        m = (sd["phi"] >= 0.72) & (sd["temp_c"] <= 4.0)
        f1_dir.append((np.mean(drop_obs) - drop_obs[m]) ** 2)
    out["direct"] = (d_dir, float(np.sqrt(np.mean(np.concatenate(f1_dir)))))

    # 2. Rigorous standard: OLS of SoC_drop on cold_temp, grade*load, cycle_hr (averaging over phase phi!)
    X_list, y_list = [], []
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        cold = np.maximum(0.0, 14.0 - sd["temp_c"])
        cyc = np.full(len(cold), cp["cycle_min"] / 60.0)
        X_list.append(np.column_stack([np.ones(len(cold)), cold * cyc, (cp["grade_pct"] * sd["load_t"]) * cyc, cyc]))
        y_list.append(S1_SOC_DEP - sd["soc_obs"])
    X_all = np.vstack(X_list)
    y_all = np.concatenate(y_list)
    coef_std, *_ = np.linalg.lstsq(X_all, y_all, rcond=None)
    d_std, f1_std = {}, []
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        m = (sd["phi"] >= 0.72) & (sd["temp_c"] <= 4.0)
        cold_m = np.maximum(0.0, 14.0 - sd["temp_c"][m])
        cyc_m = cp["cycle_min"] / 60.0
        pred_m = coef_std[0] + coef_std[1] * cold_m * cyc_m + coef_std[2] * (cp["grade_pct"] * sd["load_t"][m]) * cyc_m + coef_std[3] * cyc_m
        f1_std.append((pred_m - (S1_SOC_DEP - sd["soc_obs"][m])) ** 2)
        cyc_r = cp["cycle_min"] / 60.0
        pred_27 = float(coef_std[0] + coef_std[1] * cold_27 * cyc_r + coef_std[2] * (cp["grade_pct"] * cp["load_ton"]) * cyc_r + coef_std[3] * cyc_r)
        d_std[r] = cp["swap_val_per_pp"] * max(0.0, pred_27 - 30.0)
    out["phase_avg_ols"] = (d_std, float(np.sqrt(np.mean(np.concatenate(f1_std)))))

    # 3. One-Fact Shortcut: Linear phase extrapolation (beta=1.0 fixed: drop ~ rate * cyc * phi)
    X_lin = []
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        cold = np.maximum(0.0, 14.0 - sd["temp_c"])
        cyc_phi = (cp["cycle_min"] / 60.0) * sd["phi"]
        X_lin.append(np.column_stack([cyc_phi, cold * cyc_phi, (cp["grade_pct"] * sd["load_t"]) * cyc_phi]))
    coef_lin, *_ = np.linalg.lstsq(np.vstack(X_lin), y_all, rcond=None)
    d_ofs, f1_ofs = {}, []
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        m = (sd["phi"] >= 0.72) & (sd["temp_c"] <= 4.0)
        cold_m = np.maximum(0.0, 14.0 - sd["temp_c"][m])
        cp_m = (cp["cycle_min"] / 60.0) * sd["phi"][m]
        pred_m = coef_lin[0] * cp_m + coef_lin[1] * cold_m * cp_m + coef_lin[2] * (cp["grade_pct"] * sd["load_t"][m]) * cp_m
        f1_ofs.append((pred_m - (S1_SOC_DEP - sd["soc_obs"][m])) ** 2)
        cyc_r = cp["cycle_min"] / 60.0
        pred_27 = float((coef_lin[0] + coef_lin[1] * cold_27 + coef_lin[2] * cp["grade_pct"] * cp["load_ton"]) * cyc_r)
        d_ofs[r] = cp["swap_val_per_pp"] * max(0.0, pred_27 - 30.0)
    out["ofs_linear_phase"] = (d_ofs, float(np.sqrt(np.mean(np.concatenate(f1_ofs)))))

    # 4. Over-correction (sides.over): Assume un-recharged 1.45x full-shift draw without terminal opportunity charge
    g_gold, gp, _ = fit_s1_golden(data)
    d_over, f1_over = {}, []
    for r in CORRIDORS:
        sd = data["s1"][r]
        cp = CORR_PARAMS[r]
        m = (sd["phi"] >= 0.72) & (sd["temp_c"] <= 4.0)
        cold_m = np.maximum(0.0, 14.0 - sd["temp_c"][m])
        pred_m = 1.45 * (gp["c0"] + gp["c1"] * cold_m + gp["c2"] * cp["grade_pct"] * sd["load_t"][m]) * (cp["cycle_min"] / 60.0) * (sd["phi"][m] ** gp["beta"])
        f1_over.append((pred_m - (S1_SOC_DEP - sd["soc_obs"][m])) ** 2)
        eoc_27 = 1.45 * (gp["c0"] + gp["c1"] * cold_27 + gp["c2"] * cp["grade_pct"] * cp["load_ton"]) * (cp["cycle_min"] / 60.0)
        d_over[r] = cp["swap_val_per_pp"] * max(0.0, eoc_27 - 30.0)
    out["over"] = (d_over, float(np.sqrt(np.mean(np.concatenate(f1_over)))))
    return out


# =============================================================================
# S2 ESTIMATORS: Right-Censored AFT Substation Commissioning Slippage Model
# =============================================================================
def _norm_pdf(z):
    return np.exp(-0.5 * z * z) / np.sqrt(2.0 * np.pi)


def _norm_sf(z):
    from scipy.special import erfc
    return 0.5 * erfc(z / np.sqrt(2.0))


def fit_s2_golden(data, family="lognormal", use_all_vintages=True, smearing=False, min_vintage=None, max_vintage=None):
    """Blindly fit right-censored AFT commissioning slippage model on 2021-2026 municipal works log."""
    lg = data["s2"]
    if min_vintage is not None or max_vintage is not None:
        lo_v = 2021 if min_vintage is None else min_vintage
        hi_v = 2026 if max_vintage is None else max_vintage
        mask = (lg["vintage_year"] >= lo_v) & (lg["vintage_year"] <= hi_v)
    else:
        mask = np.ones(len(lg["obs_slip"]), dtype=bool) if use_all_vintages else (lg["vintage_year"] >= 2022)
    X = np.column_stack([
        np.ones(mask.sum()),
        lg["trench_km"][mask],
        lg["heritage"][mask],
        lg["hi_kv"][mask],
        lg["queue_depth"][mask],
    ])
    y = np.log(np.maximum(0.05, lg["obs_slip"][mask]))
    ev = lg["completed"][mask]

    if family == "lognormal":
        def nll(par):
            beta = par[:5]
            sig = np.exp(par[5])
            z = (y - X @ beta) / sig
            ll_ev = -np.log(sig) - 0.5 * z * z - 0.5 * np.log(2.0 * np.pi)
            ll_cen = np.log(np.maximum(1e-15, _norm_sf(z)))
            return -float(np.sum(ev * ll_ev + (1 - ev) * ll_cen))
        sol = minimize(nll, x0=[0.3, 0.5, 0.5, 0.3, 0.1, np.log(0.25)], method="BFGS")
        beta = sol.x[:5]
        sig = float(np.exp(sol.x[5]))
        if smearing:
            res_ev = y[ev == 1] - (X[ev == 1] @ beta)
            sm_f = float(np.mean(np.exp(res_ev)))
            def pred_slip(Xm):
                return np.exp(Xm @ beta) * sm_f
        else:
            def pred_slip(Xm):
                return np.exp(Xm @ beta + 0.5 * sig * sig)
        pdict = {"beta": [float(v) for v in beta], "sig": sig}
    elif family == "weibull":
        # Weibull AFT: log T = X@beta + sig * W where W ~ standard extreme value (Gumbel min)
        def nll(par):
            beta = par[:5]
            sig = np.exp(par[5])
            z = np.clip((y - X @ beta) / sig, -20.0, 20.0)
            ll_ev = -np.log(sig) + z - np.exp(z)
            ll_cen = -np.exp(z)
            return -float(np.sum(ev * ll_ev + (1 - ev) * ll_cen))
        sol = minimize(nll, x0=[0.3, 0.5, 0.5, 0.3, 0.1, np.log(0.25)], method="BFGS")
        beta = sol.x[:5]
        sig = float(np.exp(sol.x[5]))
        from scipy.special import gamma as gamma_fn
        def pred_slip(Xm):
            return np.exp(Xm @ beta) * float(gamma_fn(1.0 + sig))
        pdict = {"beta": [float(v) for v in beta], "sig": sig}
    else:  # loglogistic
        def nll(par):
            beta = par[:5]
            sig = np.exp(par[5])
            z = np.clip((y - X @ beta) / sig, -20.0, 20.0)
            ll_ev = -np.log(sig) + z - 2.0 * np.logaddexp(0.0, z)
            ll_cen = -np.logaddexp(0.0, z)
            return -float(np.sum(ev * ll_ev + (1 - ev) * ll_cen))
        sol = minimize(nll, x0=[0.3, 0.5, 0.5, 0.3, 0.1, np.log(0.15)], method="BFGS")
        beta = sol.x[:5]
        sig = float(np.exp(sol.x[5]))
        def pred_slip(Xm):
            # Log-logistic mean = exp(mu) * (pi*sig / sin(pi*sig))
            scale_c = (np.pi * sig) / np.sin(np.pi * sig) if sig < 0.8 else 1.05
            return np.exp(Xm @ beta) * scale_c
        pdict = {"beta": [float(v) for v in beta], "sig": sig}

    # Falsification F2: RMSE (months) on completed high-trenching works (trench_km >= p70)
    m_f2 = (lg["completed"] == 1) & (lg["trench_km"] >= np.percentile(lg["trench_km"], 70))
    X_f2 = np.column_stack([np.ones(m_f2.sum()), lg["trench_km"][m_f2], lg["heritage"][m_f2], lg["hi_kv"][m_f2], lg["queue_depth"][m_f2]])
    f2_rmse = float(np.sqrt(np.mean((pred_slip(X_f2) - lg["obs_slip"][m_f2]) ** 2)))

    out = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        xr = np.array([[1.0, cp["trench_km"], cp["heritage"], cp["hi_kv"], cp["queue_depth"]]])
        es = float(pred_slip(xr)[0])
        active_frac = max(0.0, (12.0 - (cp["plan_month"] + es)) / 12.0)
        out[r] = cp["full_yr_elec_m"] * active_frac
    return out, pdict, f2_rmse


def fit_s2_shortcuts(data):
    lg = data["s2"]
    m_f2 = (lg["completed"] == 1) & (lg["trench_km"] >= np.percentile(lg["trench_km"], 70))
    y_f2 = lg["obs_slip"][m_f2]
    out = {}

    # 1. Direct / Reflex: Planned commissioning schedule at face value (zero slippage!)
    d_sched = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        d_sched[r] = cp["full_yr_elec_m"] * max(0.0, (12.0 - cp["plan_month"]) / 12.0)
    f2_sched = float(np.sqrt(np.mean((0.0 - y_f2) ** 2)))
    out["schedule"] = (d_sched, f2_sched)

    # 2. Rigorous standard / One-Fact Shortcut: Pooled historical average slippage (completed projects only, ignoring covariates & censoring!)
    mean_slip = float(np.mean(lg["obs_slip"][lg["completed"] == 1]))
    d_pool = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        d_pool[r] = cp["full_yr_elec_m"] * max(0.0, (12.0 - (cp["plan_month"] + mean_slip)) / 12.0)
    f2_pool = float(np.sqrt(np.mean((mean_slip - y_f2) ** 2)))
    out["pooled_mean"] = (d_pool, f2_pool)

    # 3. Over-correction (sides.over): Worst-case p95 historical slippage applied uniformly across all corridors
    p95_slip = float(np.percentile(lg["obs_slip"][lg["completed"] == 1], 95))
    d_over = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        d_over[r] = cp["full_yr_elec_m"] * max(0.0, (12.0 - (cp["plan_month"] + p95_slip)) / 12.0)
    f2_over = float(np.sqrt(np.mean((p95_slip - y_f2) ** 2)))
    out["over"] = (d_over, f2_over)

    # 4. Under-slip (optimistic hedge: half pooled slippage)
    d_half = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        d_half[r] = cp["full_yr_elec_m"] * max(0.0, (12.0 - (cp["plan_month"] + 0.45 * mean_slip)) / 12.0)
    f2_half = float(np.sqrt(np.mean((0.45 * mean_slip - y_f2) ** 2)))
    out["half_slip"] = (d_half, f2_half)

    return out


# =============================================================================
# S3 ESTIMATORS: Multi-Channel Reader Decomposition + Tariff Elasticity Bridge
# =============================================================================
def _blind_pilot_lift(y_series, pilot_on, seas_mode="fourier", ctrl_series=None):
    """100% blind seasonal pilot lift estimator from observed weekly boardings (zero access to latent seas!)."""
    w = np.arange(len(y_series), dtype=float)
    p = pilot_on.astype(float)
    ly = np.log(np.maximum(1.0, y_series))
    if seas_mode == "control_did" and ctrl_series is not None:
        # Difference-in-differences against un-discounted within-corridor control channels!
        lc = np.log(np.maximum(1.0, ctrl_series))
        diff = ly - lc
        on = pilot_on == 1
        return float(np.exp(np.mean(diff[on]) - np.mean(diff[~on])) - 1.0)
    elif seas_mode == "quarter_fe":
        q = (w // 13).astype(int)
        X = np.column_stack([np.ones(len(w)), p, (q == 1).astype(float), (q == 2).astype(float), (q == 3).astype(float)])
        beta, *_ = np.linalg.lstsq(X, ly, rcond=None)
        return float(np.exp(beta[1]) - 1.0)
    elif seas_mode == "raw_diff":
        on = pilot_on == 1
        return float(np.mean(y_series[on]) / np.mean(y_series[~on]) - 1.0)
    else:  # fourier (primary blind harmonic seasonal control)
        X = np.column_stack([np.ones(len(w)), p, np.sin(2.0 * np.pi * w / 52.0), np.cos(2.0 * np.pi * w / 52.0)])
        beta, *_ = np.linalg.lstsq(X, ly, rcond=None)
        return float(np.exp(beta[1]) - 1.0)


def fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="fourier", lift_form="linear"):
    """Blindly identify SMART_CARD elasticity from 2026 pilot + relative channel multipliers from 2024-2025 tariff ledger."""
    e_card_hat = {}
    lift_c_hat = {}
    for r in CORRIDORS:
        sp = data["s3_pilot"][r]
        y_c = sp["ch_board"][:, 0]
        ctrl = sp["ch_board"][:, 1] + sp["ch_board"][:, 2]
        lift_c = _blind_pilot_lift(y_c, sp["pilot_on"], seas_mode=seas_mode, ctrl_series=ctrl)
        lift_c_hat[r] = max(0.01, lift_c)
        e_card_hat[r] = max(0.05, lift_c / TRUE_PILOT_DISC)

    trows = data["s3_tariff"]
    if tariff_mode == "2024_only":
        trows_fit = [t for t in trows if not t["is_2025"]]
    else:
        trows_fit = trows

    def res_t(par):
        m0, m1, m2 = par
        ms = [m0, m1, m2]
        errs = []
        for t in trows_fit:
            pred = -e_card_hat[t["corridor"]] * ms[t["channel"]] * t["dlog_p"]
            errs.append(pred - t["dlog_q"])
        return np.array(errs)

    sol = least_squares(res_t, x0=[1.0, 1.5, 0.4], bounds=([0.3, 0.3, 0.05], [3.0, 4.0, 2.0]), loss=loss, f_scale=0.005)
    m_raw = sol.x
    mult_hat = np.array([1.0, float(m_raw[1] / m_raw[0]), float(m_raw[2] / m_raw[0])])

    f3_errs = []
    for t in trows:
        if t["is_2025"] and t["channel"] in (1, 2):
            pred = -e_card_hat[t["corridor"]] * mult_hat[t["channel"]] * t["dlog_p"]
            f3_errs.append((pred - t["dlog_q"]) ** 2)
    f3_rmse = float(np.sqrt(np.mean(f3_errs)))

    out = {}
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        sp = data["s3_pilot"][r]
        off = sp["pilot_on"] == 0
        sh = sp["ch_board"][off].sum(axis=0)
        sh = sh / sh.sum()
        if lift_form == "const_elast":
            # Exact constant-elasticity power law: (1 - d)^(-e_ch) - 1 = exp(mult_ch * log(1 + lift_card)) - 1
            ch_lifts = np.exp(mult_hat * np.log(1.0 + lift_c_hat[r])) - 1.0
            lift_27 = float(np.sum(sh * ch_lifts))
        else:
            lift_27 = float(np.sum(sh * e_card_hat[r] * mult_hat * TRUE_PILOT_DISC))
        out[r] = cp["annual_mode_rev_m"] * lift_27

    return out, {"mult_hat": mult_hat.tolist(), "e_card_hat": e_card_hat}, f3_rmse


def fit_s3_shortcuts(data):
    trows = data["s3_tariff"]
    out = {}

    # 1. Direct / Rigorous Standard: Corridor-level total-ridership seasonal OLS on 2026 pilot (prices ONLY SMART_CARD reader!)
    d_did, f3_did = {}, []
    e_tot_map = {}
    for r in CORRIDORS:
        sp = data["s3_pilot"][r]
        cp = CORR_PARAMS[r]
        lift_tot = _blind_pilot_lift(sp["tot_board"], sp["pilot_on"], seas_mode="fourier")
        d_did[r] = cp["annual_mode_rev_m"] * max(0.0, lift_tot)
        e_tot_map[r] = max(0.01, lift_tot / TRUE_PILOT_DISC)
    for t in trows:
        if t["is_2025"] and t["channel"] in (1, 2):
            pred = -e_tot_map[t["corridor"]] * t["dlog_p"]
            f3_did.append((pred - t["dlog_q"]) ** 2)
    out["pilot_total_did"] = (d_did, float(np.sqrt(np.mean(f3_did))))

    # 2. One-Fact Shortcut: Apply SMART_CARD pilot elasticity uniformly across all channels (assumes mult = [1, 1, 1]!)
    d_ofs, f3_ofs = {}, []
    e_card_map = {}
    for r in CORRIDORS:
        sp = data["s3_pilot"][r]
        cp = CORR_PARAMS[r]
        lift_c = _blind_pilot_lift(sp["ch_board"][:, 0], sp["pilot_on"], seas_mode="fourier")
        e_card_map[r] = max(0.05, lift_c / TRUE_PILOT_DISC)
        d_ofs[r] = cp["annual_mode_rev_m"] * max(0.0, lift_c)
    for t in trows:
        if t["is_2025"] and t["channel"] in (1, 2):
            pred = -e_card_map[t["corridor"]] * 1.0 * t["dlog_p"]
            f3_ofs.append((pred - t["dlog_q"]) ** 2)
    out["ofs_flat_grossup"] = (d_ofs, float(np.sqrt(np.mean(f3_ofs))))

    # 3. Over-correction (sides.over): Apply MOBILE_APP high elasticity (~1.68x) uniformly across ALL channels
    _, p3, _ = fit_s3_golden(data)
    m_app = p3["mult_hat"][1]
    d_over, f3_over = {}, []
    for r in CORRIDORS:
        cp = CORR_PARAMS[r]
        d_over[r] = cp["annual_mode_rev_m"] * (p3["e_card_hat"][r] * m_app * TRUE_PILOT_DISC)
    for t in trows:
        if t["is_2025"] and t["channel"] in (1, 2):
            pred = -p3["e_card_hat"][t["corridor"]] * m_app * t["dlog_p"]
            f3_over.append((pred - t["dlog_q"]) ** 2)
    out["over"] = (d_over, float(np.sqrt(np.mean(f3_over))))
    return out


# =============================================================================
# COMBINATION & FULL v4-HARDENED CORELIB SPECIFICATION
# =============================================================================
def combine_eval(g_map, e_map, m_map):
    vals = {r: float(g_map[r] + e_map[r] + m_map[r]) for r in CORRIDORS}
    c1 = float(sum(g_map.values()))
    c2 = float(sum(e_map.values()))
    c3 = float(sum(m_map.values()))
    total_v = float(sum(vals.values()))
    funded_v = sum(v for v in vals.values() if v >= TIER_LINES[0])
    tier2_v = sum(v for v in vals.values() if v >= TIER_LINES[1])
    tier2_capex = BUDGET_SEK_M * (tier2_v / funded_v) if funded_v > 0 else 0.0
    full_conv_val = float(sum(vals[r] for r in ("HAGA-01", "LIND-02", "ANGE-05")))
    figs = {
        "C1_cycle_deficit_value": c1,
        "C2_slippage_adjusted_elec": c2,
        "C3_all_channel_mode_value": c3,
        "A_HAGA_01": vals["HAGA-01"],
        "A_LIND_02": vals["LIND-02"],
        "A_MOLO_03": vals["MOLO-03"],
        "A_FRID_04": vals["FRID-04"],
        "A_ANGE_05": vals["ANGE-05"],
        "A_PART_06": vals["PART-06"],
        "A_TORSL_07": vals["TORSL-07"],
        "A_tier2_capex_sek_m": float(tier2_capex),
        "A_full_conv_value_m": full_conv_val,
        "A_total_network_value_m": total_v,
    }
    return vals, figs


def run_variant_battery(data, return_cartesian=False):
    """25 genuine blind estimation-family variants across S1, S2, S3."""
    s1_base, _, _ = fit_s1_golden(data, loss="linear", form="power", sub_mask_mode="all")
    s1_hub, _, _ = fit_s1_golden(data, loss="huber", form="power", sub_mask_mode="all")
    s1_soft, _, _ = fit_s1_golden(data, loss="soft_l1", form="power", sub_mask_mode="all")
    s1_poly, _, _ = fit_s1_golden(data, loss="linear", form="poly2", sub_mask_mode="all")
    s1_fixb, _, _ = fit_s1_golden(data, loss="linear", form="fixed_beta_18", sub_mask_mode="all")
    s1_cold, _, _ = fit_s1_golden(data, loss="linear", form="power", sub_mask_mode="cold_half")
    s1_late, _, _ = fit_s1_golden(data, loss="linear", form="power", sub_mask_mode="late_half")

    s2_ln, _, _ = fit_s2_golden(data, family="lognormal", use_all_vintages=True)
    s2_wb, _, _ = fit_s2_golden(data, family="weibull", use_all_vintages=True)
    s2_ll, _, _ = fit_s2_golden(data, family="loglogistic", use_all_vintages=True)
    s2_rec, _, _ = fit_s2_golden(data, family="lognormal", use_all_vintages=False)
    s2_wrec, _, _ = fit_s2_golden(data, family="weibull", use_all_vintages=False)
    s2_duan, _, _ = fit_s2_golden(data, family="lognormal", use_all_vintages=True, smearing=True)
    s2_r23, _, _ = fit_s2_golden(data, family="lognormal", min_vintage=2023)
    s2_no26, _, _ = fit_s2_golden(data, family="lognormal", max_vintage=2025)

    s3_all, _, _ = fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="fourier")
    s3_hub, _, _ = fit_s3_golden(data, tariff_mode="all", loss="huber", seas_mode="fourier")
    s3_soft, _, _ = fit_s3_golden(data, tariff_mode="all", loss="soft_l1", seas_mode="fourier")
    s3_24, _, _ = fit_s3_golden(data, tariff_mode="2024_only", loss="linear", seas_mode="fourier")
    s3_did, _, _ = fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="control_did")
    s3_qfe, _, _ = fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="quarter_fe")
    s3_raw, _, _ = fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="raw_diff")
    s3_ce, _, _ = fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="fourier", lift_form="const_elast")
    s3_did_ce, _, _ = fit_s3_golden(data, tariff_mode="all", loss="linear", seas_mode="control_did", lift_form="const_elast")

    combos = [
        ("V01_base", s1_base, s2_ln, s3_all),
        ("V02_s1_huber", s1_hub, s2_ln, s3_all),
        ("V03_s1_softl1", s1_soft, s2_ln, s3_all),
        ("V04_s1_poly2", s1_poly, s2_ln, s3_all),
        ("V05_s1_fixb", s1_fixb, s2_ln, s3_all),
        ("V06_s1_cold", s1_cold, s2_ln, s3_all),
        ("V07_s1_late", s1_late, s2_ln, s3_all),
        ("V08_s2_weibull", s1_base, s2_wb, s3_all),
        ("V09_s2_loglog", s1_base, s2_ll, s3_all),
        ("V10_s2_recent", s1_base, s2_rec, s3_all),
        ("V11_s2_wrec", s1_base, s2_wrec, s3_all),
        ("V12_s3_huber", s1_base, s2_ln, s3_hub),
        ("V13_s3_softl1", s1_base, s2_ln, s3_soft),
        ("V14_s3_2024", s1_base, s2_ln, s3_24),
        ("V15_s3_did", s1_base, s2_ln, s3_did),
        ("V16_s3_qfe", s1_base, s2_ln, s3_qfe),
        ("V17_s3_raw", s1_base, s2_ln, s3_raw),
        ("V18_alt_a", s1_hub, s2_wb, s3_did),
        ("V19_alt_b", s1_poly, s2_ll, s3_qfe),
        ("V20_alt_c", s1_cold, s2_rec, s3_hub),
        ("V21_s2_duan", s1_base, s2_duan, s3_all),
        ("V22_s2_rec23", s1_base, s2_r23, s3_all),
        ("V23_s2_no26", s1_base, s2_no26, s3_all),
        ("V24_s3_conste", s1_base, s2_ln, s3_ce),
        ("V25_s3_did_ce", s1_base, s2_ln, s3_did_ce),
    ]
    out = {}
    for name, g, e, m in combos:
        vals, figs = combine_eval(g, e, m)
        out[name] = {"vals": vals, "figs": figs}
    if not return_cartesian:
        return out
    s1_pool = [s1_base, s1_hub, s1_soft, s1_poly, s1_fixb, s1_cold, s1_late]
    s2_pool = [s2_ln, s2_wb, s2_ll, s2_rec, s2_wrec, s2_duan, s2_r23, s2_no26]
    s3_pool = [s3_all, s3_hub, s3_soft, s3_24, s3_did, s3_qfe, s3_raw, s3_ce, s3_did_ce]
    cart = [combine_eval(g, e, m) for g in s1_pool for e in s2_pool for m in s3_pool]
    return out, cart


def build_spec():
    data = simulate_world(SEED)
    truth_vals = true_values(data)

    g_gold, _, f1_g = fit_s1_golden(data)
    e_gold, _, f2_g = fit_s2_golden(data)
    m_gold, _, f3_g = fit_s3_golden(data)

    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    g_dir, f1_dir = s1_sc["direct"]
    g_std, f1_std = s1_sc["phase_avg_ols"]
    g_ofs, f1_ofs = s1_sc["ofs_linear_phase"]
    g_ovr, f1_ovr = s1_sc["over"]

    e_sched, f2_sched = s2_sc["schedule"]
    e_pool, f2_pool = s2_sc["pooled_mean"]
    e_ovr, f2_ovr = s2_sc["over"]
    e_half, f2_half = s2_sc["half_slip"]

    m_did, f3_did = s3_sc["pilot_total_did"]
    m_ofs, f3_ofs = s3_sc["ofs_flat_grossup"]
    m_ovr, f3_ovr = s3_sc["over"]

    golden_vals, golden_figs = combine_eval(g_gold, e_gold, m_gold)
    variants = run_variant_battery(data)
    v_list = list(variants.values())

    # 8-point lattice keyed by corelib strings of LOST stumps ("none"=golden, "S1", ..., "S1+S2+S3"=reflex)
    lattice_keys = [
        ("none", 0, 0, 0),
        ("S1", 1, 0, 0),
        ("S2", 0, 1, 0),
        ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0),
        ("S1+S3", 1, 0, 1),
        ("S2+S3", 0, 1, 1),
        ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        gg = g_std if l1 else g_gold
        ee = e_sched if l2 else e_gold
        mm = m_did if l3 else m_gold
        v, f = combine_eval(gg, ee, mm)
        lattice_vals[lk] = v
        lattice_figs[lk] = f

    direct_vals, direct_figs = combine_eval(g_dir, e_sched, m_did)
    rigorous_vals, rigorous_figs = combine_eval(g_std, e_pool, m_did)

    # Coded one-fact shortcuts
    ofs1_v, ofs1_f = combine_eval(g_ofs, e_gold, m_gold)
    ofs2_v, ofs2_f = combine_eval(g_gold, e_pool, m_gold)
    ofs3_v, ofs3_f = combine_eval(g_gold, e_gold, m_ofs)

    # Single-stump over-corrections (sides.over)
    over1_v, _ = combine_eval(g_ovr, e_gold, m_gold)
    over2_v, _ = combine_eval(g_gold, e_ovr, m_gold)
    over3_v, _ = combine_eval(g_gold, e_gold, m_ovr)

    # Run routes (cutoff, generous, hedge + extra settings)
    rr_cut_v, rr_cut_f = combine_eval(g_dir, e_ovr, m_did)
    rr_cut2_v, rr_cut2_f = combine_eval(g_std, e_ovr, m_did)
    rr_gen_v, rr_gen_f = combine_eval(g_ovr, e_sched, m_ovr)

    def _blend(alpha):
        ge = {r: alpha * g_gold[r] + (1.0 - alpha) * g_std[r] for r in CORRIDORS}
        ee = {r: alpha * e_gold[r] + (1.0 - alpha) * e_sched[r] for r in CORRIDORS}
        me = {r: alpha * m_gold[r] + (1.0 - alpha) * m_did[r] for r in CORRIDORS}
        return combine_eval(ge, ee, me)

    rr_hdg_v, rr_hdg_f = _blend(0.35)
    rr_hdg50_v, rr_hdg50_f = _blend(0.50)
    rr_hdg20_v, rr_hdg20_f = _blend(0.20)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    print(f"=== ag_task4 Core Diagnostic (Seed {SEED}) ===")
    print(f"{'Corr':8s} {'Truth':>6s} {'Gold':>6s} {'S1_G':>6s} {'S2_E':>6s} {'S3_M':>6s} | {'Dir':>6s} {'Rig':>6s} {'Gen':>6s} {'Cut':>6s}")
    for r in CORRIDORS:
        print(
            f"{r:8s} {truth_vals[r]:6.1f} {golden_vals[r]:6.1f} "
            f"{g_gold[r]:6.1f} {e_gold[r]:6.1f} {m_gold[r]:6.1f} | "
            f"{direct_vals[r]:6.1f} {rigorous_vals[r]:6.1f} {rr_gen_v[r]:6.1f} {rr_cut_v[r]:6.1f}"
        )
    print(f"Falsification raw (golden): F1={f1_g:.3f} pp SoC, F2={f2_g:.3f} mo, F3={f3_g:.5f} dlogQ")
    print(f"  direct    : {f_idx(f1_dir, f2_sched, f3_did):6.2f}x  (F1={f1_dir:.2f}, F2={f2_sched:.2f}, F3={f3_did:.5f})")
    print(f"  rigorous  : {f_idx(f1_std, f2_pool, f3_did):6.2f}x  (F1={f1_std:.2f}, F2={f2_pool:.2f}, F3={f3_did:.5f})")
    print(f"  cutoff    : {f_idx(f1_dir, f2_ovr, f3_did):6.2f}x  (F1={f1_dir:.2f}, F2={f2_ovr:.2f}, F3={f3_did:.5f})")
    print(f"  over_all  : {f_idx(f1_ovr, f2_ovr, f3_ovr):6.2f}x  (F1={f1_ovr:.2f}, F2={f2_ovr:.2f}, F3={f3_ovr:.5f})")
    for label, vv in [("OFS_S1", ofs1_v), ("OVER_S1", over1_v), ("OFS_S2", ofs2_v), ("OVER_S2", over2_v), ("OFS_S3", ofs3_v), ("OVER_S3", over3_v)]:
        print(f"  {label:8s}: " + " ".join(f"{r}={vv[r]:.1f}" for r in CORRIDORS))

    members_spec = {}
    for r in CORRIDORS:
        members_spec[r] = {
            "lines": list(TIER_LINES),
            "truth": truth_vals[r],
            "golden": golden_vals[r],
            "family": [v["vals"][r] for v in v_list],
            "routes": {"direct": direct_vals[r], "rigorous": rigorous_vals[r]},
        }

    stumps_spec = {
        "S1": {
            "axis": "when",
            "opens": "LIND-02",
            "said_out_loud": (
                "Clock-hour battery telemetry samples buses at random mid-cycle phases before uphill return-leg "
                "winter draw peaks, requiring cycle-phase trajectory reconstruction to phi=1.0 at -6 C."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "N13"],
            "sides": {"over": over1_v},
            "one_fact_shortcut": {
                "members": ofs1_v,
                "component": ofs1_f["C1_cycle_deficit_value"],
            },
        },
        "S2": {
            "axis": "what",
            "opens": "PART-06",
            "said_out_loud": (
                "Depot substation upgrades slip systematically with trenching distance, heritage permits, "
                "voltage tier, and utility queue depth under right-censoring of ongoing 2026 works."
            ),
            "steps_left": 4,
            "precedents": ["L46", "N03", "N18"],
            "sides": {"over": over2_v},
            "one_fact_shortcut": {
                "members": ofs2_v,
                "component": ofs2_f["C2_slippage_adjusted_elec"],
            },
        },
        "S3": {
            "axis": "against",
            "opens": "HAGA-01",
            "said_out_loud": (
                "The 2026 transfer-fare pilot discounted SMART_CARD readers only, so 2027 all-channel rollout "
                "mode-shift requires bridging SMART_CARD lift with channel elasticity ratios from historical tariffs."
            ),
            "steps_left": 4,
            "precedents": ["L09", "N32", "L44"],
            "sides": {"over": over3_v},
            "one_fact_shortcut": {
                "members": ofs3_v,
                "component": ofs3_f["C3_all_channel_mode_value"],
            },
        },
    }

    run_routes_spec = {
        "generous": rr_gen_v,
        "calibrated": {
            "none": (
                "No shipped file observes 2027 end-of-cycle winter battery draw, actual 2027 substation "
                "commissioning dates, or 2027 all-channel fare-rollout ridership; forcing rests on native-unit "
                "2026 falsification checks F1 to F3."
            )
        },
        "hedge": rr_hdg_v,
        "hedge:50_50": rr_hdg50_v,
        "hedge:20_80": rr_hdg20_v,
        "cutoff": rr_cut_v,
        "cutoff:std_ovr": rr_cut2_v,
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d = {
            "id": fid, "block": block, "sentence": sentence or fid,
            "golden": golden_figs[fid],
            "family": [v["figs"][fid] for v in v_list],
            "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
            "routes": {
                "rigorous": rigorous_figs[fid],
                "generous": rr_gen_f[fid],
                "hedge": rr_hdg_f[fid],
                "hedge:50_50": rr_hdg50_f[fid],
                "hedge:20_80": rr_hdg20_f[fid],
                "cutoff": rr_cut_f[fid],
                "cutoff:std_ovr": rr_cut2_f[fid],
            },
        }
        if ecf is not None:
            d["ecf"] = ecf
        return d

    figures_spec = [
        _nm("C1_cycle_deficit_value", "component"),
        _nm("C2_slippage_adjusted_elec", "component"),
        _nm("C3_all_channel_mode_value", "component"),
    ]
    for r in CORRIDORS:
        figures_spec.append({"id": f"A_{r.replace('-', '_')}", "block": "ask", "member": r, "ecf": False})
    figures_spec.append(_nm("A_tier2_capex_sek_m", "ask", "Ask2_capex", ecf=False))
    figures_spec.append(_nm("A_full_conv_value_m", "ask", "Ask2_fullconv", ecf=False))
    figures_spec.append(_nm("A_total_network_value_m", "ask", "Ask2_total", ecf=True))

    spec = {
        "task": "ag_task4",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_vals,
        "falsification": {
            "check": (
                "Three native-unit historical falsification checks (zero 2027 target observed): "
                "F1 late-phase cold-weather SoC telemetry RMSE (pp); "
                "F2 completed high-trenching works commissioning slippage RMSE (months); "
                "F3 2025 non-card fare-tariff ridership shift RMSE (dlogQ)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "direct": f_idx(f1_dir, f2_sched, f3_did),
                "rigorous": f_idx(f1_std, f2_pool, f3_did),
                "cutoff": f_idx(f1_dir, f2_ovr, f3_did),
                "over_all": f_idx(f1_ovr, f2_ovr, f3_ovr),
            },
        },
        "run_routes": run_routes_spec,
        "figures": figures_spec,
    }
    return spec, data


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
