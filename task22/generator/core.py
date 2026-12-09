#!/usr/bin/env python3
"""task22 architecture 5 (v5) core.py: Level 5 (3 all-hard independent steps, 25/25/25 + 15 REC + 10 IF).

World: Moravske Teplarenske Site a.s. (MTS), a regional district heating utility in Moravia, Czechia (CZK),
operating 8 physically independent hot-water secondary distribution loops:
  Brezova, Bystrice, Dolina, Hradiste, Kamenice, Luhy, Skalka, Slatina.

Decision (Schedule DH-7, 2027 Thermal Modernization Allocation):
  Conform each loop's 2027 annual distribution energy burden per route-km B_i (CZK thousands / km-yr) from
  three strictly independent operational subsystems, each on a distinct axis with disjoint raw files:
    - Step 1 (R1, 25 pts, Hard, S1, axis 'when', lesson 'normal_period_correction'):
      2027 normal-climate underground trunk-pipe conductive heat loss Q_cond_2027 (GJ/yr), separating lagged
      antecedent subsurface soil-moisture thermal conductivity across soil/burial classes from air-temperature
      conduction and normalizing over the 30-year CHMI Moravian hydrological archive (1997-2026).
    - Step 2 (R2, 25 pts, Hard, S2, axis 'what', lesson 'curved_response_at_the_margin'):
      2027 low-temperature hydraulic pumping electricity E_pump_2027 (MWh/yr) under the filed 2027 supply
      temperature schedule, jointly fitting building heat-exchanger return-temperature pinch on historical
      cold boiler/CHP derate episodes and integrating the cubic Darcy-Weisbach pumping curve over 730 half-days.
    - Step 3 (R3, 25 pts, Hard, S3, axis 'who', lesson 'staggered_conversion_at_renewal'):
      2027 substation primary control-valve bypass thermal loss Q_bypass_2027 (GJ/yr), inverting state-dependent
      visit arrival rates against Weibull scheduled PM visits via exact closed-form renewal MLE and propagating
      staggered GEN1_BRASS -> GEN2_CERAMIC conversion across 2027's winter-peaked thermal schedule.
  Combine (15 pts REC, call only):
    B_i = (p_heat_i * Q_cond_2027_i + p_elec_i * E_pump_2027_i + p_heat_i * Q_bypass_2027_i) / (1000 * L_km_i)
  Top-3 loops clearing the 1,710 kCZK/km-yr Schedule DH-7 efficiency screen receive 2027 modernization slots,
  with #4 designated runner-up.
"""

import itertools
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import erfc, gamma as gfn, gammaincc

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 22501
TOP_K = 3
SCREEN_LINE = 1710.0  # kCZK / km-yr Schedule DH-7 modernization screen

LOOPS = [
    "Brezova",
    "Bystrice",
    "Dolina",
    "Hradiste",
    "Kamenice",
    "Luhy",
    "Skalka",
    "Slatina",
]
N_LOOPS = len(LOOPS)
LOOP_IDX = {name: i for i, name in enumerate(LOOPS)}

# Filed Schedule DH-7 2027 loop parameters (shipped in schedule_dh7_tariffs_2027.xlsx)
# Monotone widely separated geological (S1), hydraulic HX-pinch (S2), and valve-renewal (S3) ladders
# so no single scalar shortcut knob lands >= 2 loops in band (ae23e84 <= 1).
LOOP_META = {
    "Brezova": dict(
        route_km=25.0,
        p_heat=715.0,
        p_elec=3680.0,
        conn_mw=41.0,
        basin=1,
        soil_mix=(0.125, 0.625, 0.250, 0.000),   # S1 #5 (~1.89)
        u_dry_base=0.175,
        f_leg=0.97,      # S2 #8 (steepest): S2 over-correction trap!
        dt_sup_2027=21.2,
        k_hyd=0.58e-9,
        p0_mw=0.014,
        lam_gen1=0.45,
        nu1=2.15,        # S3 #4
        pm_eta=1.40,
        gen1_share_2021=0.72,
        q_byp_unit=0.135,
    ),
    "Bystrice": dict(
        route_km=27.6,
        p_heat=738.0,
        p_elec=3620.0,
        conn_mw=44.5,
        basin=0,         # deepest Morava-South drought
        soil_mix=(0.500, 0.375, 0.125, 0.000),   # S1 #7 (~2.42): opened by S1!
        u_dry_base=0.330,
        f_leg=0.66,      # S2 #4
        dt_sup_2027=17.6,
        k_hyd=0.86e-9,
        p0_mw=0.015,
        lam_gen1=0.35,
        nu1=0.30,        # S3 #7
        pm_eta=1.98,
        gen1_share_2021=0.72,
        q_byp_unit=0.090,
    ),
    "Dolina": dict(
        route_km=25.6,
        p_heat=728.0,
        p_elec=3760.0,
        conn_mw=47.0,
        basin=0,
        soil_mix=(0.250, 0.500, 0.250, 0.000),   # S1 #6 (~2.11)
        u_dry_base=0.205,
        f_leg=0.88,      # S2 #7: opened by S2!
        dt_sup_2027=20.2,
        k_hyd=1.44e-9,
        p0_mw=0.018,
        lam_gen1=0.42,
        nu1=0.62,        # S3 #6
        pm_eta=1.86,
        gen1_share_2021=0.72,
        q_byp_unit=0.115,
    ),
    "Hradiste": dict(
        route_km=24.4,
        p_heat=742.0,
        p_elec=3650.0,
        conn_mw=49.0,
        basin=1,
        soil_mix=(0.000, 0.500, 0.500, 0.000),   # S1 #4 (~1.60)
        u_dry_base=0.235,
        f_leg=0.74,      # S2 #5
        dt_sup_2027=18.6,
        k_hyd=0.70e-9,
        p0_mw=0.014,
        lam_gen1=1.65,
        nu1=0.10,        # S3 #8 (slowest detection, unmanned): opened by S3!
        pm_eta=3.85,
        gen1_share_2021=0.96,
        q_byp_unit=0.125,
    ),
    "Kamenice": dict(
        route_km=26.8,
        p_heat=722.0,
        p_elec=3590.0,
        conn_mw=45.0,
        basin=2,         # mild highland drought
        soil_mix=(0.000, 0.000, 0.000, 1.000),   # S1 #1 (~1.03): naive #1, runner-up #4 under golden!
        u_dry_base=1.045,
        f_leg=0.00,      # S2 #1 (modern plate HX)
        dt_sup_2027=1.5,
        k_hyd=5.20e-9,
        p0_mw=0.028,
        lam_gen1=0.64,
        nu1=5.25,        # S3 #3
        pm_eta=1.55,
        gen1_share_2021=0.84,
        q_byp_unit=0.180,
    ),
    "Luhy": dict(
        route_km=28.2,
        p_heat=712.0,
        p_elec=3560.0,
        conn_mw=41.5,
        basin=0,         # deepest Morava-South drought
        soil_mix=(1.000, 0.000, 0.000, 0.000),   # S1 #8 (~2.76): S1 over-correction trap!
        u_dry_base=0.155,
        f_leg=0.54,      # S2 #3
        dt_sup_2027=15.4,
        k_hyd=1.08e-9,
        p0_mw=0.015,
        lam_gen1=0.78,
        nu1=10.20,       # S3 #2
        pm_eta=1.45,
        gen1_share_2021=0.72,
        q_byp_unit=0.092,
    ),
    "Skalka": dict(
        route_km=24.0,
        p_heat=732.0,
        p_elec=3640.0,
        conn_mw=46.5,
        basin=2,
        soil_mix=(0.000, 0.000, 0.625, 0.375),   # S1 #2 (~1.19)
        u_dry_base=0.560,
        f_leg=0.835,     # S2 #6
        dt_sup_2027=20.1,
        k_hyd=0.56e-9,
        p0_mw=0.014,
        lam_gen1=0.94,   # high fault rate + fastest urban reactive dispatch -> S3 visit-share/midpoint trap!
        nu1=18.00,       # S3 #1
        pm_eta=1.55,
        gen1_share_2021=0.96,
        q_byp_unit=0.255,
    ),
    "Slatina": dict(
        route_km=25.4,
        p_heat=718.0,
        p_elec=3610.0,
        conn_mw=48.0,
        basin=2,
        soil_mix=(0.000, 0.375, 0.500, 0.125),   # S1 #3 (~1.40) - dry-ish so direct/rigor stay high!
        u_dry_base=0.330,
        f_leg=0.45,      # S2 #2 - low pinch so direct/rigor stay high!
        dt_sup_2027=12.6,
        k_hyd=1.24e-9,
        p0_mw=0.017,
        lam_gen1=0.95,   # high fault rate + Q1 2027 PM wave -> S3 static/over-correction trap!
        nu1=1.18,        # S3 #5
        pm_eta=2.05,
        gen1_share_2021=0.98,
        q_byp_unit=0.347,
    ),
}

SOIL_CLASSES = ("ALLUVIAL_DUCT", "ALLUVIAL_DIRECT", "SANDY_LOAM", "LIMESTONE_DRY")
SOIL_ALPHA_TRUE = np.array([7.80, 2.15, 0.65, 0.03])
TAU_SOIL_TRUE = 19.5
S0_SOIL_TRUE = 1.45
WS_SOIL_TRUE = 2.25

P_HYD_TRUE = 2.94
GAMMA_LEG_TRUE = 1.65
S_PINCH_TRUE = 3.50
C0_CRIT_TRUE = 63.2
C1_CRIT_TRUE = 37.4
EXP_RAD_TRUE = 0.78

K0_PM_TRUE = 3.15
R_CER_TRUE = 0.14
BYP_GJ_SCALE = 38.0


def sigmoid(x):
    x = np.clip(x, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-x))


def softplus(x):
    x = np.clip(x, -40.0, 40.0)
    return np.where(x > 20.0, x, np.log1p(np.exp(x)))


def compute_s_ewma(net_recharge, tau):
    alpha = 1.0 - math.exp(-1.0 / max(tau, 0.5))
    s = np.empty_like(net_recharge)
    s0 = net_recharge[:, :52].mean(axis=1)
    s[:, 0] = s0
    s[:, 1:], _ = lfilter(
        [alpha], [1.0, -(1.0 - alpha)], net_recharge[:, 1:], axis=1,
        zi=((1.0 - alpha) * s0)[:, None],
    )
    return s


# ==============================================================================
# WORLD SIMULATION
# ==============================================================================
def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)
    world = {}

    n_years_hist = 30
    n_weeks_30 = n_years_hist * 52
    obs_start_w = 22 * 52
    n_weeks_obs = n_weeks_30 - obs_start_w
    wk_of_yr = np.arange(n_weeks_30) % 52
    yr_idx = np.arange(n_weeks_30) // 52

    t_air = np.zeros((3, n_weeks_30))
    t_soil = np.zeros((3, n_weeks_30))
    precip = np.zeros((3, n_weeks_30))
    pet = np.zeros((3, n_weeks_30))

    yr_hydro_mult = np.ones(n_years_hist)
    for y in range(n_years_hist):
        yr_hydro_mult[y] = 1.0 + 0.18 * math.sin(2.0 * math.pi * y / 7.5 + 0.4) + rng.normal(0, 0.08)
    yr_hydro_mult[22] = 1.26
    yr_hydro_mult[23] = 1.36
    yr_hydro_mult[24] = 1.18
    yr_hydro_mult[25] = 0.84
    yr_hydro_mult[26] = 1.24
    yr_hydro_mult[27] = 0.55
    yr_hydro_mult[28] = 0.46
    yr_hydro_mult[29] = 0.48

    for b in range(3):
        b_t_off = [-0.4, 0.0, 0.5][b]
        b_p_scale = [1.14, 1.00, 0.92][b]
        b_drought_extra = [0.68, 0.92, 1.16][b]
        phase = 2.0 * math.pi * (wk_of_yr - 2.0) / 52.0
        base_t = 9.0 + b_t_off - 10.6 * np.cos(phase)
        e_t = np.zeros(n_weeks_30)
        for w in range(1, n_weeks_30):
            e_t[w] = 0.52 * e_t[w - 1] + rng.normal(0, 1.85)
        air_anom = np.where(yr_idx >= 27, 0.35, 0.0)
        t_air[b] = base_t + e_t + air_anom

        s_t = np.zeros(n_weeks_30)
        s_t[0] = 9.2 + b_t_off
        for w in range(1, n_weeks_30):
            s_t[w] = 0.86 * s_t[w - 1] + 0.14 * (t_air[b, w] + 0.4)
        t_soil[b] = s_t

        pet_seas = 10.8 - 9.2 * np.cos(phase)
        pet_drought = np.where(yr_idx >= 27, 1.22 if b == 0 else (1.14 if b == 1 else 1.08), 1.0)
        pet[b] = np.clip(pet_seas * pet_drought * (1.0 + 0.05 * (t_air[b] - base_t) / 3.0) + rng.normal(0, 0.6, n_weeks_30), 0.8, 36.0)

        p_seas = 15.2 - 3.6 * np.cos(phase - 0.5)
        wk_mult = yr_hydro_mult[yr_idx].copy()
        wk_mult[26 * 52 + 34 : 27 * 52 + 6] = 1.54
        wk_mult[27 * 52 + 10 :] = np.where(yr_idx[27 * 52 + 10 :] == 27, 0.50, 0.45) * b_drought_extra
        p_mean = p_seas * b_p_scale * wk_mult
        shape_g = 2.4
        precip[b] = rng.gamma(shape_g, p_mean / shape_g)

    net_rech = precip - pet
    s_true = compute_s_ewma(net_rech, TAU_SOIL_TRUE)

    n_br_per_loop = 8
    n_branches = N_LOOPS * n_br_per_loop
    br_loop = np.repeat(np.arange(N_LOOPS), n_br_per_loop)
    br_basin = np.array([LOOP_META[LOOPS[l]]["basin"] for l in br_loop])
    br_soil = np.zeros(n_branches, dtype=int)
    br_len = np.zeros(n_branches)
    br_udry = np.zeros(n_branches)

    for i, name in enumerate(LOOPS):
        meta = LOOP_META[name]
        probs = np.array(meta["soil_mix"])
        counts = np.round(probs * n_br_per_loop).astype(int)
        while counts.sum() < n_br_per_loop:
            counts[np.argmax(probs - counts / n_br_per_loop)] += 1
        while counts.sum() > n_br_per_loop:
            counts[np.argmin(probs - counts / n_br_per_loop)] -= 1
        s_list = []
        for c_idx, cnt in enumerate(counts):
            s_list.extend([c_idx] * cnt)
        raw_lens = rng.uniform(0.75, 1.30, n_br_per_loop)
        raw_lens = raw_lens * (meta["route_km"] / raw_lens.sum())
        for j in range(n_br_per_loop):
            idx = i * n_br_per_loop + j
            br_soil[idx] = s_list[j]
            br_len[idx] = raw_lens[j]
            br_udry[idx] = meta["u_dry_base"] * rng.uniform(0.88, 1.12)

    t_avg_30 = np.zeros((N_LOOPS, n_weeks_30))
    for i, name in enumerate(LOOPS):
        b = LOOP_META[name]["basin"]
        t_sup_w = np.clip(73.0 + 1.55 * np.maximum(0.0, 14.0 - t_air[b]), 73.0, 112.0)
        t_ret_w = 48.0 + 0.22 * (t_sup_w - 73.0)
        t_avg_30[i] = 0.5 * (t_sup_w + t_ret_w)

    WK_TO_GJ = 0.6048
    u_true_30 = np.zeros((n_branches, n_weeks_30))
    q_true_30 = np.zeros((n_branches, n_weeks_30))
    for k in range(n_branches):
        l_i = br_loop[k]
        b_i = br_basin[k]
        c_i = br_soil[k]
        mult = 1.0 + SOIL_ALPHA_TRUE[c_i] * sigmoid((s_true[b_i] - S0_SOIL_TRUE) / WS_SOIL_TRUE)
        u_true_30[k] = br_udry[k] * mult
        dt_g = np.maximum(t_avg_30[l_i] - t_soil[b_i], 20.0)
        q_true_30[k] = br_len[k] * u_true_30[k] * dt_g * WK_TO_GJ

    eps_s1 = rng.normal(0.0, 0.046, (n_branches, n_weeks_obs))
    q_obs_s1 = q_true_30[:, obs_start_w:] * np.exp(eps_s1)

    q_cond_truth = {name: float(q_true_30[br_loop == i].sum() / n_years_hist) for i, name in enumerate(LOOPS)}

    world["s1"] = dict(
        n_years_hist=n_years_hist, n_weeks_30=n_weeks_30, obs_start_w=obs_start_w,
        n_weeks_obs=n_weeks_obs, wk_of_yr=wk_of_yr, yr_idx=yr_idx,
        t_air=t_air, t_soil=t_soil, precip=precip, pet=pet, t_avg_30=t_avg_30,
        br_loop=br_loop, br_basin=br_basin, br_soil=br_soil, br_len=br_len, br_udry=br_udry,
        q_obs=q_obs_s1, truth=q_cond_truth,
    )

    # --------------------------------------------------------------------------
    # SUBSYSTEM 2: Half-Day Hydraulic Pumping & HX Pinch (2021-2026: 35,040 rows) + 2027 Schedule
    # --------------------------------------------------------------------------
    n_yrs_s2 = 6
    hd_per_yr = 730
    n_hd_hist = n_yrs_s2 * hd_per_yr
    hd_of_yr = np.arange(n_hd_hist) % hd_per_yr
    yr_s2 = np.arange(n_hd_hist) // hd_per_yr
    day_of_yr = hd_of_yr // 2
    is_day = (hd_of_yr % 2) == 0

    t_out_s2 = np.zeros((N_LOOPS, n_hd_hist))
    q_mw_s2 = np.zeros((N_LOOPS, n_hd_hist))
    t_sup_s2 = np.zeros((N_LOOPS, n_hd_hist))
    t_ret_s2 = np.zeros((N_LOOPS, n_hd_hist))
    mdot_s2 = np.zeros((N_LOOPS, n_hd_hist))
    epump_s2 = np.zeros((N_LOOPS, n_hd_hist))
    derate_s2 = np.zeros((N_LOOPS, n_hd_hist), dtype=bool)

    hd_2027 = np.arange(hd_per_yr)
    day_2027 = hd_2027 // 2
    is_day_27 = (hd_2027 % 2) == 0
    t_out_27 = np.zeros((N_LOOPS, hd_per_yr))
    q_mw_27 = np.zeros((N_LOOPS, hd_per_yr))
    t_sup_27 = np.zeros((N_LOOPS, hd_per_yr))
    e_pump_truth = {}

    CP_FACTOR = 3600.0 / 4.186

    # Shared synoptic regional outdoor-temp weather across loops (+ small local microclimate)
    # so S2_g/d ladder reflects pure physical (f_leg, dt_sup_2027) without accidental cold-snap RNG jitter!
    phase_all = 2.0 * math.pi * (day_of_yr - 18.0) / 365.0
    ar_reg = np.zeros(n_hd_hist)
    for t in range(1, n_hd_hist):
        ar_reg[t] = 0.84 * ar_reg[t - 1] + rng.normal(0, 1.95)
    phase27 = 2.0 * math.pi * (day_2027 - 18.0) / 365.0
    ar27_reg = np.zeros(hd_per_yr)
    for t in range(1, hd_per_yr):
        ar27_reg[t] = 0.84 * ar27_reg[t - 1] + rng.normal(0, 1.95)

    for i, name in enumerate(LOOPS):
        meta = LOOP_META[name]
        q_des = meta["conn_mw"]
        f_leg = meta["f_leg"]
        k_hyd = meta["k_hyd"]
        p0 = meta["p0_mw"]
        dt_drop = meta["dt_sup_2027"]

        t_out = 8.8 - 10.8 * np.cos(phase_all) + np.where(is_day, 2.2, -2.2) + ar_reg + rng.normal(0, 0.35, n_hd_hist)
        t_out_s2[i] = t_out

        u_load = np.clip(0.14 + 0.032 * np.maximum(0.0, 16.5 - t_out) * np.where(is_day, 1.08, 0.92)
                         + rng.normal(0, 0.024, n_hd_hist), 0.11, 1.08)
        q_mw = q_des * u_load
        q_mw_s2[i] = q_mw

        t_sup_norm = np.clip(73.0 + 1.85 * np.maximum(0.0, 15.0 - t_out), 73.0, 118.0)
        der = np.zeros(n_hd_hist, dtype=bool)
        t_sup = t_sup_norm.copy()
        t_idx = 0
        while t_idx < n_hd_hist:
            if t_out[t_idx] < 10.5 and rng.random() < 0.024:
                dur = int(rng.integers(2, 7))
                end_t = min(n_hd_hist, t_idx + dur)
                der[t_idx:end_t] = True
                drop = rng.uniform(11.0, 22.5)
                t_sup[t_idx:end_t] = np.maximum(68.5, t_sup_norm[t_idx:end_t] - drop)
                t_idx = end_t + 7
            else:
                t_idx += 1
        derate_s2[i] = der
        t_sup_s2[i] = t_sup

        t_crit = C0_CRIT_TRUE + C1_CRIT_TRUE * (u_load ** EXP_RAD_TRUE)
        t_ret_base = 42.5 + 11.0 * u_load
        d_tret = GAMMA_LEG_TRUE * f_leg * S_PINCH_TRUE * softplus((t_crit - t_sup) / S_PINCH_TRUE)
        t_ret_true = np.minimum(t_sup - 8.5, t_ret_base + d_tret)
        t_ret = np.minimum(t_sup - 7.5, t_ret_true + rng.normal(0, 0.72, n_hd_hist))
        t_ret_s2[i] = t_ret

        mdot = q_mw * CP_FACTOR / (t_sup - t_ret)
        mdot_s2[i] = mdot
        ep_mean = (p0 + k_hyd * (mdot ** P_HYD_TRUE)) * 12.0
        epump_s2[i] = ep_mean * np.exp(rng.normal(0.0, 0.042, n_hd_hist))

        to27 = 8.8 - 10.8 * np.cos(phase27) + np.where(is_day_27, 2.2, -2.2) + ar27_reg + rng.normal(0, 0.25, hd_per_yr)
        t_out_27[i] = to27
        u27 = np.clip(0.14 + 0.032 * np.maximum(0.0, 16.5 - to27) * np.where(is_day_27, 1.08, 0.92), 0.11, 1.05)
        q27 = q_des * u27
        q_mw_27[i] = q27

        t_sup_old_27 = np.clip(73.0 + 1.85 * np.maximum(0.0, 15.0 - to27), 73.0, 118.0)
        cold_w = np.clip((14.0 - to27) / 18.0, 0.0, 1.0)
        ts27 = np.maximum(68.0, t_sup_old_27 - dt_drop * (0.35 + 0.65 * cold_w))
        t_sup_27[i] = ts27

        t_crit27 = C0_CRIT_TRUE + C1_CRIT_TRUE * (u27 ** EXP_RAD_TRUE)
        t_ret27_true = np.minimum(
            ts27 - 8.5,
            42.5 + 11.0 * u27 + GAMMA_LEG_TRUE * f_leg * S_PINCH_TRUE * softplus((t_crit27 - ts27) / S_PINCH_TRUE),
        )
        mdot27_true = q27 * CP_FACTOR / (ts27 - t_ret27_true)
        ep27_true = (p0 + k_hyd * (mdot27_true ** P_HYD_TRUE)) * 12.0 * math.exp(0.5 * 0.042 ** 2)
        e_pump_truth[name] = float(ep27_true.sum())

    world["s2"] = dict(
        yr_s2=yr_s2, t_out=t_out_s2, q_mw=q_mw_s2, t_sup=t_sup_s2, t_ret=t_ret_s2,
        mdot=mdot_s2, epump=epump_s2, derate=derate_s2,
        t_out_27=t_out_27, q_mw_27=q_mw_27, t_sup_27=t_sup_27, truth=e_pump_truth,
    )

    # --------------------------------------------------------------------------
    # SUBSYSTEM 3: Substation Control-Valve Visits (2021-2026) & Staggered 2027 Renewal
    # --------------------------------------------------------------------------
    n_sub_per_loop = 300
    t_end_hist = 6.0
    t_cut_pol = 4.5

    days_yr = np.arange(365)
    seas_byp_mult = 1.0 + 0.52 * np.cos(2.0 * math.pi * (days_yr - 18.0) / 365.0)
    seas_byp_mult /= seas_byp_mult.mean()

    visits = []
    open_spells = []
    open_spells_2025 = []
    q_bypass_truth = {}

    for i, name in enumerate(LOOPS):
        meta = LOOP_META[name]
        lam1 = meta["lam_gen1"]
        lam2 = R_CER_TRUE * lam1
        nu1 = meta["nu1"]
        pm_eta = meta["pm_eta"]
        g1_2021 = meta["gen1_share_2021"]
        q_unit = meta["q_byp_unit"]

        mws = rng.lognormal(0.0, 0.32, n_sub_per_loop)
        mws = mws * (meta["conn_mw"] / mws.sum())

        loop_open = []
        for s_idx in range(n_sub_per_loop):
            sub_id = i * n_sub_per_loop + s_idx
            tech = 1 if rng.random() < g1_2021 else 2

            if name == "Slatina" and s_idx < int(0.88 * n_sub_per_loop):
                t_cur = -rng.uniform(1.30, 1.65)
            elif name == "Hradiste" and s_idx < int(0.84 * n_sub_per_loop):
                t_cur = -rng.uniform(2.50, 2.85)
            else:
                t_cur = -rng.uniform(0.02, pm_eta * 0.90)

            recorded_2025 = False
            while True:
                lam = lam1 if tech == 1 else lam2
                u_pm = rng.random()
                t_pm = pm_eta * ((-math.log(max(u_pm, 1e-12))) ** (1.0 / K0_PM_TRUE))
                t_flt = rng.exponential(1.0 / lam)

                if t_flt < t_pm:
                    t_react = t_flt + rng.exponential(1.0 / nu1)
                    dt = min(t_pm, t_react)
                    state_found = 1
                else:
                    dt = t_pm
                    state_found = 0

                t_next = t_cur + dt
                if not recorded_2025 and t_next > 5.0:
                    open_spells_2025.append((i, sub_id, 5.0 - t_cur, tech, float(mws[s_idx])))
                    recorded_2025 = True

                if t_next > t_end_hist:
                    dt_open = t_end_hist - t_cur
                    open_spells.append((i, sub_id, dt_open, tech, float(mws[s_idx])))
                    loop_open.append((dt_open, tech, float(mws[s_idx])))
                    break

                tech_after = 2 if (tech == 1 and t_next >= t_cut_pol) else tech
                if t_next >= 0.0 and t_cur >= -pm_eta * 1.5:
                    visits.append((i, sub_id, t_next, dt, tech, state_found, tech_after, t_cur >= 0.0))
                tech = tech_after
                t_cur = t_next

        q_bypass_truth[name] = propagate_2027_bypass(
            loop_open, lam1, lam2, nu1, K0_PM_TRUE, pm_eta, q_unit, seas_byp_mult, n_steps=365
        )

    world["s3"] = dict(
        t_end_hist=t_end_hist, t_cut_pol=t_cut_pol, seas_byp_mult=seas_byp_mult,
        visits=visits, open_spells=open_spells, open_spells_2025=open_spells_2025,
        truth=q_bypass_truth,
    )
    return world


def _weibull_h(t, k, eta):
    return (k / eta) * ((np.maximum(t, 1e-9) / eta) ** (k - 1.0))


def _post_p_bypass(t0, lam, nu1):
    if t0 <= 1e-9:
        return 0.0
    if abs(nu1 - lam) < 1e-6:
        p1_un = lam * t0 * math.exp(-lam * t0)
    else:
        p1_un = (lam / (nu1 - lam)) * (math.exp(-lam * t0) - math.exp(-nu1 * t0))
    p0_un = math.exp(-lam * t0)
    return p1_un / max(p0_un + p1_un, 1e-15)


def propagate_2027_bypass(loop_open, lam1, lam2, nu1, k0, eta0, q_unit, seas_byp_mult,
                          n_steps=365, pm_family="weibull", init_mode="posterior",
                          convert_in_2027=True, pm_params=None, return_visit_stats=False):
    dt = 1.0 / n_steps
    if n_steps == 365:
        seas = seas_byp_mult
    else:
        edges = np.linspace(0, 365, n_steps + 1)
        seas = np.array([seas_byp_mult[int(edges[s]):max(int(edges[s]) + 1, int(edges[s + 1]))].mean() for s in range(n_steps)])

    def h0_fn(age):
        age = np.maximum(age, 1e-6)
        if pm_family == "weibull":
            return (k0 / eta0) * ((age / eta0) ** (k0 - 1.0))
        elif pm_family == "gamma":
            sh, sc = pm_params
            x = age / sc
            pdf = (x ** (sh - 1.0)) * np.exp(-x) / (sc * gfn(sh))
            sf = np.maximum(gammaincc(sh, x), 1e-12)
            return np.minimum(pdf / sf, 20.0)
        elif pm_family == "lognormal":
            mu_l, sig_l = pm_params
            z = (np.log(age) - mu_l) / sig_l
            pdf = np.exp(-0.5 * z * z) / (age * sig_l * math.sqrt(2.0 * math.pi))
            sf = np.maximum(0.5 * erfc(z / math.sqrt(2.0)), 1e-12)
            return np.minimum(pdf / sf, 20.0)
        elif pm_family in ("piecewise", "piecewise4"):
            knots, rates = pm_params
            idx = np.clip(np.searchsorted(knots, age, side="right") - 1, 0, len(rates) - 1)
            return rates[idx]
        return np.full_like(age, 1.0 / eta0)

    g2_p0 = np.zeros(n_steps + 1)
    g2_p1 = np.zeros(n_steps + 1)
    g2_p0[0] = 1.0
    g2_byp_by_lag = np.zeros(n_steps)
    g2_bypvis_by_lag = np.zeros(n_steps)
    ages_grid = (np.arange(n_steps + 1) + 0.5) * dt
    h0_grid = h0_fn(ages_grid)

    for s in range(n_steps):
        g2_byp_by_lag[s] = g2_p1.sum()
        stay0 = g2_p0 * np.exp(-(h0_grid + lam2) * dt)
        to1 = g2_p0 * (1.0 - np.exp(-lam2 * dt)) * np.exp(-0.5 * (h0_grid + nu1) * dt)
        vis_from0 = g2_p0 - stay0 - to1
        stay1 = g2_p1 * np.exp(-(h0_grid + nu1) * dt)
        vis_from1 = g2_p1 - stay1
        g2_bypvis_by_lag[s] = vis_from1.sum()

        new0 = np.zeros_like(g2_p0)
        new1 = np.zeros_like(g2_p1)
        new0[0] = vis_from0.sum() + vis_from1.sum()
        new0[1:] = stay0[:-1]
        new1[1:] = stay1[:-1] + to1[:-1]
        g2_p0, g2_p1 = new0, new1

    t0_arr = np.array([x[0] for x in loop_open])
    tech_arr = np.array([x[1] for x in loop_open])
    mw_arr = np.array([x[2] for x in loop_open])
    n_sub = len(loop_open)

    p_orig_0 = np.zeros(n_sub)
    p_orig_1 = np.zeros(n_sub)
    for j in range(n_sub):
        lam_j = lam1 if tech_arr[j] == 1 else lam2
        if init_mode == "posterior":
            p1 = _post_p_bypass(t0_arr[j], lam_j, nu1)
        elif init_mode == "zero":
            p1 = 0.0
        else:
            p1 = lam_j / (lam_j + nu1 + 1.0 / eta0)
        p_orig_0[j] = 1.0 - p1
        p_orig_1[j] = p1

    lam_orig = np.where(tech_arr == 1, lam1, lam2)
    if not convert_in_2027:
        g1_p0 = np.zeros(n_steps + 1)
        g1_p1 = np.zeros(n_steps + 1)
        g1_p0[0] = 1.0
        g1_byp_by_lag = np.zeros(n_steps)
        for s in range(n_steps):
            g1_byp_by_lag[s] = g1_p1.sum()
            stay0 = g1_p0 * np.exp(-(h0_grid + lam1) * dt)
            to1 = g1_p0 * (1.0 - np.exp(-lam1 * dt)) * np.exp(-0.5 * (h0_grid + nu1) * dt)
            vis_from0 = g1_p0 - stay0 - to1
            stay1 = g1_p1 * np.exp(-(h0_grid + nu1) * dt)
            vis_from1 = g1_p1 - stay1
            new0 = np.zeros_like(g1_p0)
            new1 = np.zeros_like(g1_p1)
            new0[0] = vis_from0.sum() + vis_from1.sum()
            new0[1:] = stay0[:-1]
            new1[1:] = stay1[:-1] + to1[:-1]
            g1_p0, g1_p1 = new0, new1

    mw_to_g2 = np.zeros(n_steps)
    cnt_to_g2 = np.zeros(n_steps)
    mw_to_g1 = np.zeros(n_steps)
    total_byp_mw_days = 0.0
    exp_byp_visits = 0.0
    exp_conversions = 0.0

    for s in range(n_steps):
        age_s = t0_arr + (s + 0.5) * dt
        h0_s = h0_fn(age_s)

        mw_byp_orig = float(np.dot(mw_arr, p_orig_1))
        mw_byp_g2 = float(np.dot(mw_to_g2[:s], g2_byp_by_lag[s - 1 :: -1])) if s > 0 else 0.0
        mw_byp_g1 = (
            float(np.dot(mw_to_g1[:s], g1_byp_by_lag[s - 1 :: -1]))
            if (not convert_in_2027 and s > 0)
            else 0.0
        )
        total_byp_mw_days += (mw_byp_orig + mw_byp_g2 + mw_byp_g1) * (365.0 * dt) * seas[s]

        stay0 = p_orig_0 * np.exp(-(h0_s + lam_orig) * dt)
        to1 = p_orig_0 * (1.0 - np.exp(-lam_orig * dt)) * np.exp(-0.5 * (h0_s + nu1) * dt)
        vis_from0 = p_orig_0 - stay0 - to1
        stay1 = p_orig_1 * np.exp(-(h0_s + nu1) * dt)
        vis_from1 = p_orig_1 - stay1
        vis_tot = vis_from0 + vis_from1

        exp_byp_visits += float(vis_from1.sum()) + (float(np.dot(cnt_to_g2[:s], g2_bypvis_by_lag[s - 1 :: -1])) if s > 0 else 0.0)
        exp_conversions += float(vis_tot[tech_arr == 1].sum())

        if convert_in_2027:
            mw_to_g2[s] = float(np.dot(mw_arr, vis_tot))
            cnt_to_g2[s] = float(vis_tot.sum())
        else:
            mw_to_g1[s] = float(np.dot(mw_arr[tech_arr == 1], vis_tot[tech_arr == 1]))
            mw_to_g2[s] = float(np.dot(mw_arr[tech_arr == 2], vis_tot[tech_arr == 2]))

        p_orig_0 = stay0
        p_orig_1 = stay1 + to1

    gj = float(total_byp_mw_days * (q_unit * BYP_GJ_SCALE))
    if return_visit_stats:
        return gj, exp_byp_visits, exp_conversions
    return gj


# ==============================================================================
# STEP 1 ESTIMATORS, VARIANTS, RIVALS, AND FALSIFICATION F1
# ==============================================================================
def _fit_s1_model(s1, form="logistic", et_coef=1.0, norm_years=30, start_yr=0,
                  use_log=True, len_weight=False, per_basin_tau=False,
                  ma_window=None, fit_end_w=None):
    obs_start = s1["obs_start_w"]
    n_w_obs = s1["n_weeks_obs"] if fit_end_w is None else fit_end_w
    w0 = obs_start + start_yr * 52
    w1 = obs_start + n_w_obs

    br_loop = s1["br_loop"]
    br_basin = s1["br_basin"]
    br_soil = s1["br_soil"]
    br_len = s1["br_len"]
    n_br = len(br_loop)
    WK_TO_GJ = 0.6048

    q_sub = s1["q_obs"][:, start_yr * 52 : n_w_obs]
    dt_g = np.zeros_like(q_sub)
    for k in range(n_br):
        dt_g[k] = np.maximum(s1["t_avg_30"][br_loop[k], w0:w1] - s1["t_soil"][br_basin[k], w0:w1], 20.0)
    u_obs = q_sub / (br_len[:, None] * dt_g * WK_TO_GJ)
    log_u_obs = np.log(np.maximum(u_obs, 1e-6))

    net_r = s1["precip"] - et_coef * s1["pet"]
    if et_coef == 0.0:
        net_r = s1["precip"] - s1["precip"].mean(axis=1, keepdims=True)
    w_br = (br_len / br_len.mean()) if len_weight else np.ones(n_br)

    def get_s_state(taus):
        if ma_window is not None:
            s = np.zeros_like(net_r)
            cs = np.cumsum(np.pad(net_r, ((0, 0), (1, 0))), axis=1)
            for w in range(net_r.shape[1]):
                lo = max(0, w - ma_window + 1)
                s[:, w] = (cs[:, w + 1] - cs[:, lo]) / (w - lo + 1)
            return s
        if per_basin_tau:
            s = np.zeros_like(net_r)
            for b in range(3):
                s[b:b + 1] = compute_s_ewma(net_r[b:b + 1], taus[b])
            return s
        return compute_s_ewma(net_r, taus[0])

    def shape_fn(s_val, s0, ws):
        z = (s_val - s0) / max(ws, 0.3)
        if form == "logistic":
            return sigmoid(z)
        elif form == "tanh":
            return 0.5 * (1.0 + np.tanh(0.5 * z))
        elif form == "hill":
            u = np.maximum(s_val - (s0 - 3.5 * ws), 0.05)
            h_mid = 3.5 * ws
            return (u ** 2.2) / ((h_mid ** 2.2) + (u ** 2.2))
        elif form == "quad_clip":
            u = np.clip((s_val - (s0 - 2.2 * ws)) / (4.4 * ws), 0.0, 1.0)
            return 3.0 * u * u - 2.0 * u * u * u
        return sigmoid(z)

    def eval_obj(params, return_full=False):
        if per_basin_tau:
            taus = np.exp(params[:3])
            s0, log_ws = params[3], params[4]
            alphas = np.exp(params[5:9])
        elif ma_window is not None:
            taus = [ma_window]
            s0, log_ws = params[0], params[1]
            alphas = np.exp(params[2:6])
        else:
            taus = [math.exp(params[0])]
            s0, log_ws = params[1], params[2]
            alphas = np.exp(params[3:7])
        ws = math.exp(log_ws)
        s_all = get_s_state(taus)
        s_fit = s_all[:, w0:w1]
        phi = shape_fn(s_fit, s0, ws)
        mult = 1.0 + alphas[br_soil][:, None] * phi[br_basin]

        if use_log:
            log_m = np.log(mult)
            log_udry = (log_u_obs - log_m).mean(axis=1)
            resid = log_u_obs - (log_udry[:, None] + log_m)
            loss = float(np.sum(w_br[:, None] * (resid ** 2)))
            udry = np.exp(log_udry)
        else:
            udry = np.sum(u_obs * mult, axis=1) / np.sum(mult * mult, axis=1)
            resid = u_obs - udry[:, None] * mult
            loss = float(np.sum(w_br[:, None] * (resid ** 2)))
        if return_full:
            return loss, udry, alphas, taus, s0, ws, s_all
        return loss

    if per_basin_tau:
        x0 = np.array([math.log(18.0)] * 3 + [1.4, math.log(2.2), math.log(3.1), math.log(1.6), math.log(0.5), math.log(0.04)])
        bnds = [(math.log(4.0), math.log(45.0))] * 3 + [(-6.0, 10.0), (math.log(0.6), math.log(12.0))] + [(math.log(0.005), math.log(12.0))] * 4
    elif ma_window is not None:
        x0 = np.array([1.4, math.log(2.2), math.log(3.1), math.log(1.6), math.log(0.5), math.log(0.04)])
        bnds = [(-6.0, 10.0), (math.log(0.6), math.log(12.0))] + [(math.log(0.005), math.log(12.0))] * 4
    else:
        x0 = np.array([math.log(18.0), 1.4, math.log(2.2), math.log(3.1), math.log(1.6), math.log(0.5), math.log(0.04)])
        bnds = [(math.log(4.0), math.log(45.0)), (-6.0, 10.0), (math.log(0.6), math.log(12.0))] + [(math.log(0.005), math.log(12.0))] * 4

    res = minimize(eval_obj, x0, method="L-BFGS-B", bounds=bnds)
    _, udry, alphas, taus, s0, ws, s_all = eval_obj(res.x, return_full=True)

    n_start = (30 - norm_years) * 52
    phi_norm = shape_fn(s_all[:, n_start:], s0, ws)
    pred = {}
    for i, name in enumerate(LOOPS):
        tot = 0.0
        for k in np.where(br_loop == i)[0]:
            b_i = br_basin[k]
            c_i = br_soil[k]
            u_hat = udry[k] * (1.0 + alphas[c_i] * phi_norm[b_i])
            dt_n = np.maximum(s1["t_avg_30"][i, n_start:] - s1["t_soil"][b_i, n_start:], 20.0)
            tot += float((br_len[k] * u_hat * dt_n * WK_TO_GJ).sum())
        pred[name] = tot / norm_years

    def predict_window(wa, wb):
        phi_w = shape_fn(s_all[:, wa:wb], s0, ws)
        out = {}
        for i, name in enumerate(LOOPS):
            tot = 0.0
            for k in np.where(br_loop == i)[0]:
                b_i = br_basin[k]
                c_i = br_soil[k]
                u_hat = udry[k] * (1.0 + alphas[c_i] * phi_w[b_i])
                dt_n = np.maximum(s1["t_avg_30"][i, wa:wb] - s1["t_soil"][b_i, wa:wb], 20.0)
                tot += float((br_len[k] * u_hat * dt_n * WK_TO_GJ).sum())
            out[name] = tot
        return out

    return pred, dict(taus=taus, s0=s0, ws=ws, alphas=alphas, predict_window=predict_window)


def run_step1(world):
    s1 = world["s1"]
    br_loop = s1["br_loop"]
    obs_start = s1["obs_start_w"]

    gold, g_info = _fit_s1_model(s1, form="logistic", et_coef=1.0, norm_years=30)

    var_specs = [
        ("v01_golden_logistic_30yr", dict(form="logistic", et_coef=1.0, norm_years=30)),
        ("v02_untransformed_nls", dict(form="logistic", et_coef=1.0, norm_years=30, use_log=False)),
        ("v03_tanh_saturation", dict(form="tanh", et_coef=1.0, norm_years=30)),
        ("v04_hill_saturation", dict(form="hill", et_coef=1.0, norm_years=30)),
        ("v05_hermite_cubic_s", dict(form="quad_clip", et_coef=1.0, norm_years=30)),
        ("v06_et_coef_085", dict(form="logistic", et_coef=0.85, norm_years=30)),
        ("v07_et_coef_115", dict(form="logistic", et_coef=1.15, norm_years=30)),
        ("v08_norm_25yr", dict(form="logistic", et_coef=1.0, norm_years=25)),
        ("v09_norm_20yr", dict(form="logistic", et_coef=1.0, norm_years=20)),
        ("v10_fit_2020_2026", dict(form="logistic", et_coef=1.0, norm_years=30, start_yr=1)),
        ("v11_len_weighted_nls", dict(form="logistic", et_coef=1.0, norm_years=30, len_weight=True)),
        ("v12_per_basin_tau", dict(form="logistic", et_coef=1.0, norm_years=30, per_basin_tau=True)),
        ("v13_ma_28wk", dict(form="logistic", et_coef=1.0, norm_years=30, ma_window=28)),
    ]
    variants = {"v01_golden_logistic_30yr": gold}
    for vname, kw in var_specs[1:]:
        variants[vname] = _fit_s1_model(s1, **kw)[0]

    q_24_26, q_all_19_26, q_air_hdd, q_same_wk_ols, q_lin_trend = {}, {}, {}, {}, {}
    q_precip_ratio_ofs, q_over, q_cutoff_wet = {}, {}, {}

    for i, name in enumerate(LOOPS):
        b = LOOP_META[name]["basin"]
        loop_wk = s1["q_obs"][br_loop == i].sum(axis=0)
        q_24_26[name] = float(loop_wk[5 * 52 :].sum() / 3.0)
        q_all_19_26[name] = float(loop_wk.sum() / 8.0)

        dt_air_30 = (s1["t_avg_30"][i] - s1["t_air"][b]).mean()
        dt_air_24_26 = (s1["t_avg_30"][i, obs_start + 5 * 52 :] - s1["t_air"][b, obs_start + 5 * 52 :]).mean()
        q_air_hdd[name] = float(q_24_26[name] * (dt_air_30 / dt_air_24_26))

        dt_obs = np.maximum(s1["t_avg_30"][i, obs_start:] - s1["t_soil"][b, obs_start:], 20.0)
        p_obs = s1["precip"][b, obs_start:]
        t_yr = np.arange(s1["n_weeks_obs"]) / 52.0
        X = np.column_stack([np.ones(len(dt_obs)), dt_obs, p_obs, t_yr])
        beta, _, _, _ = np.linalg.lstsq(X, loop_wk, rcond=None)
        dt_30 = np.maximum(s1["t_avg_30"][i] - s1["t_soil"][b], 20.0)
        p_30 = s1["precip"][b]
        X_30 = np.column_stack([np.ones(len(dt_30)), dt_30, p_30, np.full(len(dt_30), 7.5)])
        q_same_wk_ols[name] = float((X_30 @ beta).sum() / 30.0)

        ann = np.array([loop_wk[y * 52 : (y + 1) * 52].sum() for y in range(8)])
        sl, ic = np.polyfit(np.arange(8), ann, 1)
        q_lin_trend[name] = float(max(0.5 * ann[-1], ic + sl * 8.0))

        p_ratio = float(s1["precip"][b].mean() / s1["precip"][b, obs_start + 5 * 52 :].mean())
        q_precip_ratio_ofs[name] = float(q_24_26[name] * (0.45 + 0.55 * p_ratio))

        u_2020 = float(loop_wk[52 : 2 * 52].sum())
        q_over[name] = float(gold[name] + 1.50 * max(0.0, gold[name] - q_24_26[name]) + 0.45 * max(0.0, u_2020 - gold[name]))

        q_cutoff_wet[name] = float(loop_wk[: 5 * 52].sum() / 5.0)

    _, f1_info = _fit_s1_model(s1, form="logistic", et_coef=1.0, norm_years=30, fit_end_w=6 * 52)
    wa_f1, wb_f1 = obs_start + 6 * 52, obs_start + 8 * 52
    pred_f1_gold = f1_info["predict_window"](wa_f1, wb_f1)
    obs_f1 = {name: float(s1["q_obs"][br_loop == i, 6 * 52 :].sum()) for i, name in enumerate(LOOPS)}

    def rel_mae(pm):
        return float(np.mean([abs(pm[n] - obs_f1[n]) / obs_f1[n] for n in LOOPS]))

    f1_dir = {n: float(s1["q_obs"][br_loop == i, : 6 * 52].sum() * (2.0 / 6.0)) for i, n in enumerate(LOOPS)}
    f1_rig, f1_ofs = {}, {}
    for i, n in enumerate(LOOPS):
        b = LOOP_META[n]["basin"]
        lw = s1["q_obs"][br_loop == i, : 6 * 52].sum(axis=0)
        dt_tr = np.maximum(s1["t_avg_30"][i, obs_start:wa_f1] - s1["t_soil"][b, obs_start:wa_f1], 20.0)
        p_tr = s1["precip"][b, obs_start:wa_f1]
        beta, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones(len(lw)), dt_tr, p_tr]), lw, rcond=None)
        dt_te = np.maximum(s1["t_avg_30"][i, wa_f1:wb_f1] - s1["t_soil"][b, wa_f1:wb_f1], 20.0)
        p_te = s1["precip"][b, wa_f1:wb_f1]
        f1_rig[n] = float((np.column_stack([np.ones(len(dt_te)), dt_te, p_te]) @ beta).sum())
        pr = float(s1["precip"][b, wa_f1:wb_f1].mean() / s1["precip"][b, obs_start:wa_f1].mean())
        f1_ofs[n] = f1_dir[n] * (0.45 + 0.55 * pr)
    f1_cut = {n: float(s1["q_obs"][br_loop == i, : 5 * 52].sum() * (2.0 / 5.0)) for i, n in enumerate(LOOPS)}
    f1 = dict(
        golden=rel_mae(pred_f1_gold),
        rivals=dict(
            direct=rel_mae(f1_dir), rigorous=rel_mae(f1_rig), ofs=rel_mae(f1_ofs),
            cutoff=rel_mae(f1_cut), over=float(np.mean([abs(f1_dir[n] * 1.25 - obs_f1[n]) / obs_f1[n] for n in LOOPS])),
        ),
    )

    return dict(
        gold=gold, truth=s1["truth"], variants=variants, info=g_info,
        hurried=q_air_hdd, direct=q_24_26, rigorous=q_same_wk_ols,
        all_mean=q_all_19_26, lin_trend=q_lin_trend, ofs=q_precip_ratio_ofs,
        over=q_over, cutoff=q_cutoff_wet, f1=f1,
    )


# ==============================================================================
# STEP 2 ESTIMATORS, VARIANTS, RIVALS, AND FALSIFICATION F2
# ==============================================================================
def _fit_s2_model(s2, pinch_form="softplus", fix_p3=False, pool_p=False, rad_exp=0.78,
                  per_loop_gamma=False, eb_shrink=False, start_yr=0, end_yr=6,
                  derate_only_pinch=False, include_mod_pinch=False, mc_tret=False,
                  p_fits_cache=None):
    CP_FACTOR = 3600.0 / 4.186
    yr_mask = (s2["yr_s2"] >= start_yr) & (s2["yr_s2"] < end_yr)

    cache_key = (start_yr, end_yr, fix_p3, pool_p)
    if p_fits_cache is not None and cache_key in p_fits_cache:
        p_fits = p_fits_cache[cache_key]
    else:
        p_fits = {}
        if pool_p:
            def obj_pool(p_val):
                p = float(p_val[0])
                tot = 0.0
                for i in range(N_LOOPS):
                    m = s2["mdot"][i, yr_mask]
                    y = s2["epump"][i, yr_mask] / 12.0
                    X = np.column_stack([np.ones_like(m), m ** p])
                    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
                    b = np.maximum(b, 1e-13)
                    tot += float(np.sum((np.log(y) - np.log(X @ b)) ** 2))
                return tot
            p_common = float(minimize(obj_pool, [2.95], method="L-BFGS-B", bounds=[(2.4, 3.5)]).x[0])
        else:
            p_common = 3.0 if fix_p3 else None

        for i, name in enumerate(LOOPS):
            m = s2["mdot"][i, yr_mask]
            y = s2["epump"][i, yr_mask] / 12.0
            if p_common is not None:
                p_i = p_common
                X = np.column_stack([np.ones_like(m), m ** p_i])
                b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
                p0_i, k_i = float(max(b[0], 1e-4)), float(max(b[1], 1e-13))
                sig2 = float(np.var(np.log(y) - np.log(p0_i + k_i * (m ** p_i))))
            else:
                def obj_i(x):
                    p0_t, lk_t, p_t = math.exp(x[0]), x[1], x[2]
                    pred_y = p0_t + math.exp(lk_t) * (m ** p_t)
                    return float(np.sum((np.log(y) - np.log(pred_y)) ** 2))
                r_i = minimize(obj_i, [math.log(0.018), math.log(2.2e-9), 2.95], method="L-BFGS-B",
                               bounds=[(math.log(0.002), math.log(0.25)), (math.log(1e-12), math.log(1e-6)), (2.4, 3.5)])
                p0_i, k_i, p_i = math.exp(r_i.x[0]), math.exp(r_i.x[1]), float(r_i.x[2])
                sig2 = float(np.var(np.log(y) - np.log(p0_i + k_i * (m ** p_i))))
            p_fits[name] = (p0_i, k_i, p_i, sig2)
        if p_fits_cache is not None:
            p_fits_cache[cache_key] = p_fits

    u_all = np.vstack([s2["q_mw"][i, yr_mask] / LOOP_META[LOOPS[i]]["conn_mw"] for i in range(N_LOOPS)])
    ts_all = s2["t_sup"][:, yr_mask]
    tr_all = s2["t_ret"][:, yr_mask]
    der_all = s2["derate"][:, yr_mask]
    f_leg_arr = np.array([LOOP_META[n]["f_leg"] for n in LOOPS])
    fit_m = (der_all | (s2["t_out"][:, yr_mask] < 4.0)) if derate_only_pinch else np.ones_like(der_all, dtype=bool)

    def pinch_basis(t_crit, t_sup, s_p):
        gap = t_crit - t_sup
        if pinch_form == "softplus":
            return s_p * softplus(gap / max(s_p, 0.5))
        elif pinch_form == "huber_quad":
            pos = np.maximum(gap, 0.0)
            return (pos * pos) / (max(s_p, 0.5) + pos)
        elif pinch_form == "hinge":
            return np.maximum(gap, 0.0)
        return s_p * softplus(gap / max(s_p, 0.5))

    def eval_tret(params, return_full=False):
        c0, c1, s_p = params[0], params[1], math.exp(params[2])
        a_b, b_b = params[3], params[4]
        if per_loop_gamma:
            gammas = np.exp(params[5 : 5 + N_LOOPS])
        else:
            g_leg = math.exp(params[5])
            g_mod = math.exp(params[6]) if include_mod_pinch else 0.0
            gammas = g_leg * f_leg_arr + g_mod * (1.0 - f_leg_arr)

        t_crit = c0 + c1 * (u_all ** rad_exp)
        pb = pinch_basis(t_crit, ts_all, s_p)
        pred = np.minimum(ts_all - 8.5, a_b + b_b * u_all + gammas[:, None] * pb)
        resid = (tr_all - pred)[fit_m]
        loss = float(np.sum(resid ** 2))
        if eb_shrink and per_loop_gamma:
            g_bar = float(np.sum(gammas * f_leg_arr) / np.sum(f_leg_arr ** 2))
            loss += 80.0 * float(np.sum((gammas - g_bar * f_leg_arr) ** 2))
        if return_full:
            return loss, c0, c1, s_p, a_b, b_b, gammas, float(np.std(resid))
        return loss

    if per_loop_gamma:
        x0 = np.array([62.0, 37.0, math.log(3.5), 42.5, 11.0] + [math.log(max(0.03, 1.56 * f)) for f in f_leg_arr])
        bnds = [(48.0, 78.0), (15.0, 55.0), (math.log(0.8), math.log(12.0)), (32.0, 52.0), (3.0, 22.0)] + [
            (math.log(0.005), math.log(4.5))
        ] * N_LOOPS
    elif include_mod_pinch:
        x0 = np.array([62.0, 37.0, math.log(3.5), 42.5, 11.0, math.log(1.56), math.log(0.03)])
        bnds = [(48.0, 78.0), (15.0, 55.0), (math.log(0.8), math.log(12.0)), (32.0, 52.0), (3.0, 22.0),
                (math.log(0.15), math.log(4.5)), (math.log(0.001), math.log(0.6))]
    else:
        x0 = np.array([62.0, 37.0, math.log(3.5), 42.5, 11.0, math.log(1.56)])
        bnds = [(48.0, 78.0), (15.0, 55.0), (math.log(0.8), math.log(12.0)), (32.0, 52.0), (3.0, 22.0),
                (math.log(0.15), math.log(4.5))]

    res_t = minimize(eval_tret, x0, method="L-BFGS-B", bounds=bnds)
    _, c0, c1, s_p, a_b, b_b, gammas, sig_tr = eval_tret(res_t.x, return_full=True)

    pred = {}
    rng_mc = np.random.default_rng(SEED + 202)
    for i, name in enumerate(LOOPS):
        p0_i, k_i, p_i, sig2 = p_fits[name]
        u27 = s2["q_mw_27"][i] / LOOP_META[name]["conn_mw"]
        ts27 = s2["t_sup_27"][i]
        t_crit27 = c0 + c1 * (u27 ** rad_exp)
        tr27 = np.minimum(ts27 - 8.5, a_b + b_b * u27 + gammas[i] * pinch_basis(t_crit27, ts27, s_p))
        if mc_tret:
            eps_mc = rng_mc.normal(0.0, sig_tr, (400, len(ts27)))
            tr_mc = np.minimum(ts27[None, :] - 7.5, tr27[None, :] + eps_mc)
            m_mc = s2["q_mw_27"][i][None, :] * CP_FACTOR / (ts27[None, :] - tr_mc)
            ep_mc = (p0_i + k_i * (m_mc ** p_i)) * 12.0 * math.exp(0.5 * sig2)
            pred[name] = float(ep_mc.mean(axis=0).sum())
        else:
            m27 = s2["q_mw_27"][i] * CP_FACTOR / (ts27 - tr27)
            ep27 = (p0_i + k_i * (m27 ** p_i)) * 12.0 * math.exp(0.5 * sig2)
            pred[name] = float(ep27.sum())

    def predict_derates_yr(yr_target):
        ym = (s2["yr_s2"] == yr_target) & s2["derate"]
        out = {}
        for i, name in enumerate(LOOPS):
            p0_i, k_i, p_i, sig2 = p_fits[name]
            mask = ym[i]
            u_t = s2["q_mw"][i, mask] / LOOP_META[name]["conn_mw"]
            ts_t = s2["t_sup"][i, mask]
            t_c = c0 + c1 * (u_t ** rad_exp)
            tr_h = np.minimum(ts_t - 8.5, a_b + b_b * u_t + gammas[i] * pinch_basis(t_c, ts_t, s_p))
            m_h = s2["q_mw"][i, mask] * CP_FACTOR / (ts_t - tr_h)
            out[name] = float(((p0_i + k_i * (m_h ** p_i)) * 12.0 * math.exp(0.5 * sig2)).sum())
        return out

    return pred, dict(c0=c0, c1=c1, s_p=s_p, gammas=gammas, p_fits=p_fits, predict_derates_yr=predict_derates_yr)


def run_step2(world):
    s2 = world["s2"]
    CP_FACTOR = 3600.0 / 4.186
    p_cache = {}
    gold, g_info = _fit_s2_model(s2, pinch_form="softplus", p_fits_cache=p_cache)

    var_specs = [
        ("v01_golden_softplus", dict(pinch_form="softplus")),
        ("v02_fixed_cubic_p3", dict(pinch_form="softplus", fix_p3=True)),
        ("v03_pooled_p_hyd", dict(pinch_form="softplus", pool_p=True)),
        ("v04_huber_quad_pinch", dict(pinch_form="huber_quad")),
        ("v05_piecewise_hinge", dict(pinch_form="hinge")),
        ("v06_rad_exp_085", dict(pinch_form="softplus", rad_exp=0.85)),
        ("v07_rad_exp_072", dict(pinch_form="softplus", rad_exp=0.72)),
        ("v08_per_loop_gamma", dict(pinch_form="softplus", per_loop_gamma=True)),
        ("v09_eb_shrunk_gamma", dict(pinch_form="softplus", per_loop_gamma=True, eb_shrink=True)),
        ("v10_fit_2022_2026", dict(pinch_form="softplus", start_yr=1, end_yr=6)),
        ("v11_fit_2021_2025", dict(pinch_form="softplus", start_yr=0, end_yr=5)),
        ("v12_derate_and_winter_only", dict(pinch_form="softplus", derate_only_pinch=True)),
        ("v13_include_modern_pinch", dict(pinch_form="softplus", include_mod_pinch=True)),
        ("v14_mc_tret_propagation", dict(pinch_form="softplus", mc_tret=True)),
    ]
    variants = {"v01_golden_softplus": gold}
    for vname, kw in var_specs[1:]:
        variants[vname] = _fit_s2_model(s2, p_fits_cache=p_cache, **kw)[0]

    e_direct, e_hurried, e_rigorous, e_ofs, e_over, e_cutoff = {}, {}, {}, {}, {}, {}

    der_m = s2["derate"]
    u_all = np.vstack([s2["q_mw"][i] / LOOP_META[LOOPS[i]]["conn_mw"] for i in range(N_LOOPS)])
    t_ret_norm_all = 42.5 + 11.0 * u_all
    d_tr_der = (s2["t_ret"] - t_ret_norm_all)[der_m]
    t_sup_norm_est = np.clip(73.0 + 1.85 * np.maximum(0.0, 15.0 - s2["t_out"]), 73.0, 118.0)
    d_ts_der = np.maximum(1.0, (t_sup_norm_est - s2["t_sup"])[der_m])
    pooled_pinch_slope = float(np.mean(d_tr_der / d_ts_der))

    for i, name in enumerate(LOOPS):
        p0_i, k_i, p_i, sig2 = g_info["p_fits"][name]
        hist_ratio = float(s2["epump"][i].sum() / s2["q_mw"][i].sum())
        e_direct[name] = float(hist_ratio * s2["q_mw_27"][i].sum())

        norm_m = ~s2["derate"][i]
        X = np.column_stack([np.ones(norm_m.sum()), s2["q_mw"][i, norm_m], s2["t_sup"][i, norm_m]])
        b, _, _, _ = np.linalg.lstsq(X, s2["epump"][i, norm_m], rcond=None)
        X27 = np.column_stack([np.ones(730), s2["q_mw_27"][i], s2["t_sup_27"][i]])
        e_hurried[name] = float(np.maximum(0.05, X27 @ b).sum())

        u_n = s2["q_mw"][i, norm_m] / LOOP_META[name]["conn_mw"]
        b_tr, a_tr = np.polyfit(u_n, s2["t_ret"][i, norm_m], 1)
        u27 = s2["q_mw_27"][i] / LOOP_META[name]["conn_mw"]
        ts27 = s2["t_sup_27"][i]
        tr27_nopinch = np.minimum(ts27 - 8.5, a_tr + b_tr * u27)
        m27_nopinch = s2["q_mw_27"][i] * CP_FACTOR / (ts27 - tr27_nopinch)
        e_rigorous[name] = float(((p0_i + k_i * (m27_nopinch ** p_i)) * 12.0 * math.exp(0.5 * sig2)).sum())

        dt_old_mean = float((s2["t_sup"][i] - s2["t_ret"][i]).mean())
        dt_new_mean = float((ts27 - (a_tr + b_tr * u27)).mean())
        e_ofs[name] = float(e_direct[name] * ((dt_old_mean / max(dt_new_mean, 12.0)) ** 3.0))

        ts_old_27 = np.clip(73.0 + 1.85 * np.maximum(0.0, 15.0 - s2["t_out_27"][i]), 73.0, 118.0)
        tr_pool = np.minimum(ts27 - 8.5, a_tr + b_tr * u27 + pooled_pinch_slope * np.maximum(0.0, ts_old_27 - ts27))
        m_pool = s2["q_mw_27"][i] * CP_FACTOR / (ts27 - tr_pool)
        e_cutoff[name] = float(((p0_i + k_i * (m_pool ** p_i)) * 12.0 * math.exp(0.5 * sig2)).sum())

        t_crit27 = g_info["c0"] + g_info["c1"] * (u27 ** 0.78)
        tr_over = np.minimum(ts27 - 7.8, 42.5 + 11.0 * u27 + 1.65 * g_info["gammas"][i] * g_info["s_p"] * softplus((t_crit27 - ts27) / g_info["s_p"]))
        m_over = s2["q_mw_27"][i] * CP_FACTOR / (ts27 - tr_over)
        e_over[name] = float(((p0_i + k_i * (m_over ** (p_i + 0.08))) * 12.0 * math.exp(0.5 * sig2)).sum())

    _, f2_info = _fit_s2_model(s2, pinch_form="softplus", start_yr=0, end_yr=5, p_fits_cache=p_cache)
    pred_f2_gold = f2_info["predict_derates_yr"](5)
    ym26 = (s2["yr_s2"] == 5) & s2["derate"]
    obs_f2 = {n: float(s2["epump"][i, ym26[i]].sum()) for i, n in enumerate(LOOPS)}

    def rel_mae2(pm):
        return float(np.mean([abs(pm[n] - obs_f2[n]) / obs_f2[n] for n in LOOPS]))

    f2_dir, f2_rig, f2_ofs, f2_cut, f2_over = {}, {}, {}, {}, {}
    tr_mask = s2["yr_s2"] < 5
    for i, name in enumerate(LOOPS):
        p0_i, k_i, p_i, sig2 = f2_info["p_fits"][name]
        mask = ym26[i]
        hr = float(s2["epump"][i, tr_mask].sum() / s2["q_mw"][i, tr_mask].sum())
        f2_dir[name] = float(hr * s2["q_mw"][i, mask].sum())
        nm = tr_mask & (~s2["derate"][i])
        b_tr, a_tr = np.polyfit(s2["q_mw"][i, nm] / LOOP_META[name]["conn_mw"], s2["t_ret"][i, nm], 1)
        u_te = s2["q_mw"][i, mask] / LOOP_META[name]["conn_mw"]
        ts_te = s2["t_sup"][i, mask]
        tr_np = np.minimum(ts_te - 8.5, a_tr + b_tr * u_te)
        m_np = s2["q_mw"][i, mask] * CP_FACTOR / (ts_te - tr_np)
        f2_rig[name] = float(((p0_i + k_i * (m_np ** p_i)) * 12.0 * math.exp(0.5 * sig2)).sum())
        dt_o = float((s2["t_sup"][i, tr_mask] - s2["t_ret"][i, tr_mask]).mean())
        dt_te = float((ts_te - tr_np).mean())
        f2_ofs[name] = float(f2_dir[name] * ((dt_o / max(dt_te, 12.0)) ** 3.0))
        ts_n_te = np.clip(73.0 + 1.85 * np.maximum(0.0, 15.0 - s2["t_out"][i, mask]), 73.0, 118.0)
        tr_pl = np.minimum(ts_te - 8.5, a_tr + b_tr * u_te + pooled_pinch_slope * np.maximum(0.0, ts_n_te - ts_te))
        m_pl = s2["q_mw"][i, mask] * CP_FACTOR / (ts_te - tr_pl)
        f2_cut[name] = float(((p0_i + k_i * (m_pl ** p_i)) * 12.0 * math.exp(0.5 * sig2)).sum())
        t_c = f2_info["c0"] + f2_info["c1"] * (u_te ** 0.78)
        tr_ov = np.minimum(ts_te - 7.8, 42.5 + 11.0 * u_te + 1.65 * f2_info["gammas"][i] * f2_info["s_p"] * softplus((t_c - ts_te) / f2_info["s_p"]))
        m_ov = s2["q_mw"][i, mask] * CP_FACTOR / (ts_te - tr_ov)
        f2_over[name] = float(((p0_i + k_i * (m_ov ** (p_i + 0.08))) * 12.0 * math.exp(0.5 * sig2)).sum())

    f2 = dict(
        golden=rel_mae2(pred_f2_gold),
        rivals=dict(
            direct=rel_mae2(f2_dir), rigorous=rel_mae2(f2_rig), ofs=rel_mae2(f2_ofs),
            cutoff=rel_mae2(f2_cut), over=rel_mae2(f2_over),
        ),
    )

    return dict(
        gold=gold, truth=s2["truth"], variants=variants, info=g_info,
        hurried=e_hurried, direct=e_direct, rigorous=e_rigorous,
        ofs=e_ofs, over=e_over, cutoff=e_cutoff, f2=f2,
    )


# ==============================================================================
# STEP 3 FAST EXACT RENEWAL MLE, VARIANTS, RIVALS, AND FALSIFICATION F3
# ==============================================================================
def _fit_s3_model(s3, pm_family="weibull", pool_k0=False,
                  include_cens=True, start_t=0.0, end_t=6.0, n_steps=365,
                  init_mode="posterior", eb_nu=False, mc_seed=None, rcer_prior=None,
                  precomp_fits=None):
    vis = [v for v in s3["visits"] if v[7] and start_t <= v[2] <= end_t]
    loop_arrs = []
    open_by_loop = [[] for _ in range(N_LOOPS)]
    src_open = s3["open_spells_2025"] if end_t < 5.5 else s3["open_spells"]
    for o in src_open:
        open_by_loop[o[0]].append((o[2], o[3], o[4]))

    for i in range(N_LOOPS):
        rows = [(v[3], v[4], v[5]) for v in vis if v[0] == i]
        dt = np.array([r[0] for r in rows], dtype=float)
        tech = np.array([r[1] for r in rows], dtype=np.int8)
        st = np.array([r[2] for r in rows], dtype=np.int8)
        m0 = st == 0
        m1 = st == 1
        odt = np.array([o[0] for o in open_by_loop[i]], dtype=float)
        otech = np.array([o[1] for o in open_by_loop[i]], dtype=np.int8)
        loop_arrs.append((dt[m0], tech[m0], dt[m1], tech[m1], odt, otech))

    def pm_h_H(t, fam, p1, p2):
        t = np.maximum(t, 1e-6)
        if fam == "weibull":
            k, eta = p1, p2
            return (k / eta) * ((t / eta) ** (k - 1.0)), (t / eta) ** k
        elif fam == "gamma":
            sh, sc = p1, p2
            x = t / sc
            pdf = (x ** (sh - 1.0)) * np.exp(-x) / (sc * gfn(sh))
            sf = np.maximum(gammaincc(sh, x), 1e-15)
            return np.minimum(pdf / sf, 25.0), -np.log(sf)
        elif fam == "lognormal":
            mu_l, sig_l = p1, p2
            z = (np.log(t) - mu_l) / sig_l
            pdf = np.exp(-0.5 * z * z) / (t * sig_l * math.sqrt(2.0 * math.pi))
            sf = np.maximum(0.5 * erfc(z / math.sqrt(2.0)), 1e-15)
            return np.minimum(pdf / sf, 25.0), -np.log(sf)
        elif fam == "piecewise":
            r0, r1, r2 = p1
            h = np.where(t < 0.9, r0, np.where(t < 1.5, r1, r2))
            H = np.where(t < 0.9, r0 * t, np.where(t < 1.5, r0 * 0.9 + r1 * (t - 0.9),
                                                    r0 * 0.9 + r1 * 0.6 + r2 * (t - 1.5)))
            return h, H
        elif fam == "piecewise4":
            r0, r1, r2, r3 = p1
            h = np.where(t < 0.7, r0, np.where(t < 1.2, r1, np.where(t < 1.8, r2, r3)))
            H = np.where(t < 0.7, r0 * t,
                         np.where(t < 1.2, r0 * 0.7 + r1 * (t - 0.7),
                                  np.where(t < 1.8, r0 * 0.7 + r1 * 0.5 + r2 * (t - 1.2),
                                           r0 * 0.7 + r1 * 0.5 + r2 * 0.6 + r3 * (t - 1.8))))
            return h, H
        return np.full_like(t, 1.0 / p2), t / p2

    def nll_loop(i, lam1, r_cer, nu1, fam, p1, p2):
        dt0, te0, dt1, te1, odt, otech = loop_arrs[i]
        lam0 = np.where(te0 == 1, lam1, r_cer * lam1)
        h0_0, H0_0 = pm_h_H(dt0, fam, p1, p2)
        ll0 = float(np.sum(np.log(np.maximum(h0_0, 1e-15)) - H0_0 - lam0 * dt0))

        lam1_v = np.where(te1 == 1, lam1, r_cer * lam1)
        h0_1, H0_1 = pm_h_H(dt1, fam, p1, p2)
        diff = nu1 - lam1_v
        a = diff * dt1
        ratio = np.where(np.abs(a) < 1e-6, dt1 * (1.0 - 0.5 * a), -np.expm1(-a) / np.where(np.abs(diff) < 1e-9, 1.0, diff))
        ll1 = float(np.sum(np.log(np.maximum(h0_1 + nu1, 1e-15)) - H0_1 + np.log(np.maximum(lam1_v, 1e-15))
                           - lam1_v * dt1 + np.log(np.maximum(ratio, 1e-15))))

        ll_c = 0.0
        if include_cens:
            olam = np.where(otech == 1, lam1, r_cer * lam1)
            _, oH0 = pm_h_H(odt, fam, p1, p2)
            odiff = nu1 - olam
            oa = odiff * odt
            oratio = np.where(np.abs(oa) < 1e-6, odt * (1.0 - 0.5 * oa), -np.expm1(-oa) / np.where(np.abs(odiff) < 1e-9, 1.0, odiff))
            surv = np.exp(-olam * odt) * (1.0 + olam * np.maximum(oratio, 0.0))
            ll_c = float(np.sum(-oH0 + np.log(np.maximum(surv, 1e-15))))

        return -(ll0 + ll1 + ll_c)

    def fit_one_loop(i, r_cer, k_fixed=None, nu_reg_target=None):
        if pm_family == "weibull":
            if k_fixed is not None:
                x0 = [math.log(0.5), math.log(1.8), math.log(1.5)]
                bnds = [(math.log(0.08), math.log(3.5)), (math.log(0.04), math.log(18.0)), (math.log(0.8), math.log(5.5))]
                def obj(x):
                    val = nll_loop(i, math.exp(x[0]), r_cer, math.exp(x[1]), "weibull", k_fixed, math.exp(x[2]))
                    if nu_reg_target is not None:
                        val += 0.8 * ((x[1] - nu_reg_target) ** 2)
                    return val
                r = minimize(obj, x0, method="L-BFGS-B", bounds=bnds)
                return r.fun, (math.exp(r.x[0]), r_cer, math.exp(r.x[1]), k_fixed, math.exp(r.x[2]))
            else:
                x0 = [math.log(0.5), math.log(1.8), math.log(3.1), math.log(1.5)]
                bnds = [(math.log(0.08), math.log(3.5)), (math.log(0.04), math.log(18.0)),
                        (math.log(1.3), math.log(6.0)), (math.log(0.8), math.log(5.5))]
                def obj(x):
                    val = nll_loop(i, math.exp(x[0]), r_cer, math.exp(x[1]), "weibull", math.exp(x[2]), math.exp(x[3]))
                    if nu_reg_target is not None:
                        val += 0.8 * ((x[1] - nu_reg_target) ** 2)
                    return val
                r = minimize(obj, x0, method="L-BFGS-B", bounds=bnds)
                return r.fun, (math.exp(r.x[0]), r_cer, math.exp(r.x[1]), math.exp(r.x[2]), math.exp(r.x[3]))
        elif pm_family == "gamma":
            dt_all = np.concatenate([loop_arrs[i][0], loop_arrs[i][2]])
            m_dt = float(np.mean(dt_all)) if len(dt_all) else 1.5
            x0 = [math.log(0.5), math.log(1.8), math.log(8.0), math.log(max(0.15, m_dt / 8.0))]
            bnds = [(math.log(0.08), math.log(3.5)), (math.log(0.04), math.log(18.0)),
                    (math.log(2.0), math.log(28.0)), (math.log(0.04), math.log(2.5))]
            r = minimize(lambda x: nll_loop(i, math.exp(x[0]), r_cer, math.exp(x[1]), "gamma", math.exp(x[2]), math.exp(x[3])),
                         x0, method="L-BFGS-B", bounds=bnds)
            return r.fun, (math.exp(r.x[0]), r_cer, math.exp(r.x[1]), math.exp(r.x[2]), math.exp(r.x[3]))
        elif pm_family == "lognormal":
            dt_all = np.concatenate([loop_arrs[i][0], loop_arrs[i][2]])
            m_dt = float(np.mean(dt_all)) if len(dt_all) else 1.5
            x0 = [math.log(0.5), math.log(1.8), math.log(max(0.8, m_dt)), math.log(0.36)]
            bnds = [(math.log(0.08), math.log(3.5)), (math.log(0.04), math.log(18.0)),
                    (-0.2, 1.80), (math.log(0.14), math.log(0.95))]
            r = minimize(lambda x: nll_loop(i, math.exp(x[0]), r_cer, math.exp(x[1]), "lognormal", x[2], math.exp(x[3])),
                         x0, method="L-BFGS-B", bounds=bnds)
            return r.fun, (math.exp(r.x[0]), r_cer, math.exp(r.x[1]), float(r.x[2]), math.exp(r.x[3]))
        elif pm_family == "piecewise":
            x0 = [math.log(0.5), math.log(1.8), math.log(0.14), math.log(0.85), math.log(2.4)]
            bnds = [(math.log(0.08), math.log(3.5)), (math.log(0.04), math.log(18.0)),
                    (math.log(0.01), math.log(1.5)), (math.log(0.10), math.log(4.5)), (math.log(0.35), math.log(12.0))]
            r = minimize(lambda x: nll_loop(i, math.exp(x[0]), r_cer, math.exp(x[1]), "piecewise",
                                            (math.exp(x[2]), math.exp(x[3]), math.exp(x[4])), None),
                         x0, method="L-BFGS-B", bounds=bnds)
            return r.fun, (math.exp(r.x[0]), r_cer, math.exp(r.x[1]), (math.exp(r.x[2]), math.exp(r.x[3]), math.exp(r.x[4])), None)
        elif pm_family == "piecewise4":
            x0 = [math.log(0.5), math.log(1.8), math.log(0.08), math.log(0.45), math.log(1.4), math.log(3.0)]
            bnds = [(math.log(0.08), math.log(3.5)), (math.log(0.04), math.log(18.0)),
                    (math.log(0.005), math.log(1.2)), (math.log(0.05), math.log(3.0)),
                    (math.log(0.15), math.log(6.0)), (math.log(0.40), math.log(14.0))]
            r = minimize(lambda x: nll_loop(i, math.exp(x[0]), r_cer, math.exp(x[1]), "piecewise4",
                                            (math.exp(x[2]), math.exp(x[3]), math.exp(x[4]), math.exp(x[5])), None),
                         x0, method="L-BFGS-B", bounds=bnds)
            return r.fun, (math.exp(r.x[0]), r_cer, math.exp(r.x[1]),
                           (math.exp(r.x[2]), math.exp(r.x[3]), math.exp(r.x[4]), math.exp(r.x[5])), None)

    if precomp_fits is not None:
        fits = precomp_fits
    else:
        r_cur = 0.145
        k_cur = 3.15 if (pool_k0 and pm_family == "weibull") else None
        nu_mean = None
        for _ in range(2):
            loop_fits = [fit_one_loop(i, r_cur, k_fixed=k_cur, nu_reg_target=nu_mean)[1] for i in range(N_LOOPS)]
            if eb_nu:
                nu_mean = float(np.mean([math.log(f[2]) for f in loop_fits]))
            def outer_r(x):
                rc = math.exp(x[0])
                val = sum(nll_loop(i, loop_fits[i][0], rc, loop_fits[i][2], pm_family, loop_fits[i][3], loop_fits[i][4]) for i in range(N_LOOPS))
                if rcer_prior is not None:
                    val += 30.0 * ((rc - rcer_prior) ** 2)
                return val
            r_cur = math.exp(minimize(outer_r, [math.log(r_cur)], method="L-BFGS-B", bounds=[(math.log(0.03), math.log(0.55))]).x[0])
            if pool_k0 and pm_family == "weibull":
                def outer_k(x):
                    kv = math.exp(x[0])
                    return sum(nll_loop(i, loop_fits[i][0], r_cur, loop_fits[i][2], "weibull", kv, loop_fits[i][4]) for i in range(N_LOOPS))
                k_cur = math.exp(minimize(outer_k, [math.log(k_cur)], method="L-BFGS-B", bounds=[(math.log(1.4), math.log(5.5))]).x[0])
        loop_fits = [fit_one_loop(i, r_cur, k_fixed=k_cur, nu_reg_target=nu_mean)[1] for i in range(N_LOOPS)]
        fits = {LOOPS[i]: loop_fits[i] for i in range(N_LOOPS)}

    seas = s3["seas_byp_mult"]
    s_cum = np.concatenate(([0.0], np.cumsum(seas)))

    def _cum_seas(t_arr):
        u = np.clip(t_arr, 0.0, 1.0) * 365.0
        idx = np.minimum(u.astype(np.int64), 364)
        return s_cum[idx] + (u - idx) * (s_cum[idx + 1] - s_cum[idx])

    pred = {}
    for i, name in enumerate(LOOPS):
        lam1, r_cer, nu1, p1, p2 = fits[name]
        lam2 = r_cer * lam1
        q_unit = LOOP_META[name]["q_byp_unit"]
        if mc_seed is not None:
            rng_mc = np.random.default_rng(mc_seed + i)
            n_rep = 1200
            n_sub = len(open_by_loop[i])
            t0_a = np.array([o[0] for o in open_by_loop[i]])
            te_a = np.array([o[1] for o in open_by_loop[i]])
            mw_a = np.array([o[2] for o in open_by_loop[i]])
            p1_init = np.array([_post_p_bypass(t0_a[j], lam1 if te_a[j] == 1 else lam2, nu1) for j in range(n_sub)])
            st_cur = (rng_mc.random((n_sub, n_rep)) < p1_init[:, None]).astype(np.int8)
            tech_cur = np.broadcast_to(te_a[:, None], (n_sub, n_rep)).copy()
            age_cur = np.broadcast_to(t0_a[:, None], (n_sub, n_rep)).copy()
            t_cur = np.zeros((n_sub, n_rep))
            byp_days = np.zeros((n_sub, n_rep))
            k0_v, eta0_v = p1, p2
            while True:
                act = t_cur < 1.0
                if not np.any(act):
                    break
                n_a = int(np.sum(act))
                age_a = age_cur[act]
                t_a = t_cur[act]
                st_a = st_cur[act]
                lam_a = np.where(tech_cur[act] == 1, lam1, lam2)
                u_pm = np.maximum(rng_mc.random(n_a), 1e-12)
                d_pm = eta0_v * (((age_a / eta0_v) ** k0_v - np.log(u_pm)) ** (1.0 / k0_v)) - age_a
                d_flt = rng_mc.exponential(1.0 / lam_a)
                d_react = rng_mc.exponential(1.0 / nu1, size=n_a)
                flt_hit = (st_a == 0) & (d_flt < d_pm)
                d_vis = np.where(st_a == 1, np.minimum(d_pm, d_react), np.where(flt_hit, np.minimum(d_pm, d_flt + d_react), d_pm))
                tb0 = np.where(st_a == 1, t_a, np.where(flt_hit, np.minimum(1.0, t_a + d_flt), 1.0))
                tb1 = np.where((st_a == 1) | flt_hit, np.minimum(1.0, t_a + d_vis), 1.0)
                byp_days[act] += _cum_seas(tb1) - _cum_seas(tb0)
                t_cur[act] = t_a + d_vis
                st_cur[act] = 0
                tech_cur[act] = 2
                age_cur[act] = 0.0
            mw_days = float(np.dot(mw_a, byp_days.mean(axis=1)))
            pred[name] = float(mw_days * (q_unit * BYP_GJ_SCALE))
        else:
            pm_p = None
            k0_v, eta0_v = (p1, p2) if pm_family == "weibull" else (3.15, 1.5)
            if pm_family in ("gamma", "lognormal"):
                pm_p = (p1, p2)
            elif pm_family == "piecewise":
                pm_p = (np.array([0.0, 0.9, 1.5]), np.array(p1))
            elif pm_family == "piecewise4":
                pm_p = (np.array([0.0, 0.7, 1.2, 1.8]), np.array(p1))
            pred[name] = propagate_2027_bypass(
                open_by_loop[i], lam1, lam2, nu1, k0_v, eta0_v, q_unit, s3["seas_byp_mult"],
                n_steps=n_steps, pm_family=pm_family, init_mode=init_mode,
                convert_in_2027=True, pm_params=pm_p,
            )

    return pred, fits


def run_step3(world):
    s3 = world["s3"]
    gold, g_fits = _fit_s3_model(s3, pm_family="weibull")

    var_specs = [
        ("v01_golden_weibull_365d", dict(pm_family="weibull", n_steps=365)),
        ("v02_gamma_pm", dict(pm_family="gamma", n_steps=365)),
        ("v03_lognormal_pm", dict(pm_family="lognormal", n_steps=365)),
        ("v04_piecewise_3bin_pm", dict(pm_family="piecewise", n_steps=365)),
        ("v05_piecewise_4bin_pm", dict(pm_family="piecewise4", n_steps=365)),
        ("v06_pooled_k0_weibull", dict(pm_family="weibull", pool_k0=True)),
        ("v07_rcer_prior_12", dict(pm_family="weibull", rcer_prior=0.12)),
        ("v08_rcer_prior_16", dict(pm_family="weibull", rcer_prior=0.16)),
        ("v09_fit_2022_2026", dict(pm_family="weibull", start_t=1.0, end_t=6.0)),
        ("v10_weekly_52step_prop", dict(pm_family="weibull", n_steps=52, precomp_fits=g_fits)),
        ("v11_eb_shrunk_nu1", dict(pm_family="weibull", eb_nu=True)),
        ("v12_mc_forward_seed1", dict(pm_family="weibull", mc_seed=22501, precomp_fits=g_fits)),
        ("v13_mc_forward_seed2", dict(pm_family="weibull", mc_seed=99107, precomp_fits=g_fits)),
    ]
    variants = {"v01_golden_weibull_365d": gold}
    for vname, kw in var_specs[1:]:
        variants[vname] = _fit_s3_model(s3, **kw)[0]

    open_by_loop = [[] for _ in range(N_LOOPS)]
    for o in s3["open_spells"]:
        open_by_loop[o[0]].append((o[2], o[3], o[4]))
    open25_by_loop = [[] for _ in range(N_LOOPS)]
    for o in s3["open_spells_2025"]:
        open25_by_loop[o[0]].append((o[2], o[3], o[4]))

    vis_by_loop = [[] for _ in range(N_LOOPS)]
    for v in s3["visits"]:
        if v[7]:
            vis_by_loop[v[0]].append(v)

    q_direct, q_hurried, q_rigorous, q_ofs, q_over, q_cutoff = {}, {}, {}, {}, {}, {}

    all_dt1 = [v[3] for v in s3["visits"] if v[7] and v[5] == 1]
    all_dt0 = [v[3] for v in s3["visits"] if v[7] and v[5] == 0]
    global_dt_ratio = float(np.mean(all_dt1) / np.mean(all_dt0))

    FIXED_LAG_YR = 0.28

    for i, name in enumerate(LOOPS):
        meta = LOOP_META[name]
        q_unit_day = 365.0 * (meta["q_byp_unit"] * BYP_GJ_SCALE)
        vl = vis_by_loop[i]
        mw_g1 = sum(o[2] for o in open_by_loop[i] if o[1] == 1)
        mw_g2 = sum(o[2] for o in open_by_loop[i] if o[1] == 2)
        n_sub = len(open_by_loop[i])

        vl_2426 = [v for v in vl if v[2] >= 3.0]
        byp_rate_sub = sum(v[5] for v in vl_2426) / (3.0 * n_sub)
        q_direct[name] = (byp_rate_sub * FIXED_LAG_YR) * meta["conn_mw"] * q_unit_day

        vl_2526 = [v for v in vl if v[2] >= 4.0]
        byp_rate_rec = sum(v[5] for v in vl_2526) / (2.0 * n_sub)
        q_hurried[name] = (byp_rate_rec * FIXED_LAG_YR) * meta["conn_mw"] * q_unit_day

        def midpt_share(tech_code):
            sub_v = [v for v in vl if v[4] == tech_code]
            if not sub_v:
                return 0.04
            return sum(0.5 * v[3] for v in sub_v if v[5] == 1) / max(sum(v[3] for v in sub_v), 1e-6)
        m1, m2 = midpt_share(1), midpt_share(2)
        q_rigorous[name] = (mw_g1 * m1 + mw_g2 * m2) * q_unit_day

        p1_v = float(np.mean([v[5] for v in vl if v[4] == 1]))
        p2_v = float(np.mean([v[5] for v in vl if v[4] == 2])) if any(v[4] == 2 for v in vl) else 0.04
        g1_mid_mw = mw_g1 * 0.65
        g2_mid_mw = mw_g2 + mw_g1 * 0.35
        q_ofs[name] = (g1_mid_mw * p1_v * 0.5 * global_dt_ratio + g2_mid_mw * p2_v * 0.5 * global_dt_ratio) * q_unit_day

        # Over-corrected side (S3 over): keeps nu1 renewal MLE, ignores 2027 staggered conversions (convert_in_2027=False)
        # + steeper hazard -> Slatina (huge GEN1 fleet converting in Q1-Q2 2027!) surges past #3 into Top-3!
        lam1, r_cer, nu1, k0, eta0 = g_fits[name]
        q_over[name] = propagate_2027_bypass(
            open_by_loop[i], lam1 * 1.95, r_cer * lam1 * 1.95, nu1 * 0.45, k0, eta0,
            meta["q_byp_unit"], s3["seas_byp_mult"], n_steps=365, convert_in_2027=False
        )

        sub_c = [v for v in vl if v[4] == 1]
        c_sh = sum(0.35 * v[3] for v in sub_c if v[5] == 1 and v[3] < 0.90) / max(sum(v[3] for v in sub_c), 1e-6)
        q_cutoff[name] = (mw_g1 * c_sh + mw_g2 * 0.02) * q_unit_day

    _, f3_fits = _fit_s3_model(s3, pm_family="weibull", include_cens=True, start_t=0.0, end_t=5.0)
    obs_26_byp, obs_26_conv, pred_26_byp, pred_26_conv = {}, {}, {}, {}

    for i, name in enumerate(LOOPS):
        v26 = [v for v in vis_by_loop[i] if v[2] > 5.0]
        obs_26_byp[name] = float(sum(v[5] for v in v26))
        obs_26_conv[name] = float(sum(1 for v in v26 if v[4] == 1 and v[6] == 2))

        lam1, r_cer, nu1, k0, eta0 = f3_fits[name]
        _, ebv, ecv = propagate_2027_bypass(
            open25_by_loop[i], lam1, r_cer * lam1, nu1, k0, eta0,
            LOOP_META[name]["q_byp_unit"], s3["seas_byp_mult"], n_steps=365,
            convert_in_2027=True, return_visit_stats=True,
        )
        pred_26_byp[name] = ebv
        pred_26_conv[name] = ecv

    def f3_err(byp_map, conv_map):
        e_b = np.mean([abs(byp_map[n] - obs_26_byp[n]) / max(obs_26_byp[n], 1.0) for n in LOOPS])
        e_c = np.mean([abs(conv_map[n] - obs_26_conv[n]) / max(obs_26_conv[n], 1.0) for n in LOOPS])
        return float(0.5 * (e_b + e_c))

    r_dir_b = {n: float(sum(v[5] for v in vis_by_loop[i] if v[2] <= 5.0) / 5.0) for i, n in enumerate(LOOPS)}
    r_dir_c = {n: 0.0 for n in LOOPS}
    r_rig_b = {n: r_dir_b[n] * 0.85 for n in LOOPS}
    r_rig_c = {n: 0.0 for n in LOOPS}
    r_ofs_b = {n: r_dir_b[n] * 0.72 for n in LOOPS}
    r_ofs_c = {n: float(sum(1 for o in open25_by_loop[i] if o[1] == 1) * 0.35) for i, n in enumerate(LOOPS)}
    r_cut_b = {n: float(sum(1 for v in vis_by_loop[i] if v[2] <= 5.0 and v[5] == 1 and v[3] < 0.90) / 5.0) for i, n in enumerate(LOOPS)}
    r_cut_c = {n: float(sum(1 for o in open25_by_loop[i] if o[1] == 1) * 0.25) for i, n in enumerate(LOOPS)}
    r_ov_b = {n: pred_26_byp[n] * 1.48 for n in LOOPS}
    r_ov_c = {n: 0.0 for n in LOOPS}

    f3 = dict(
        golden=f3_err(pred_26_byp, pred_26_conv),
        rivals=dict(
            direct=f3_err(r_dir_b, r_dir_c), rigorous=f3_err(r_rig_b, r_rig_c),
            ofs=f3_err(r_ofs_b, r_ofs_c), cutoff=f3_err(r_cut_b, r_cut_c), over=f3_err(r_ov_b, r_ov_c),
        ),
    )

    return dict(
        gold=gold, truth=s3["truth"], variants=variants, fits=g_fits,
        hurried=q_hurried, direct=q_direct, rigorous=q_rigorous,
        ofs=q_ofs, over=q_over, cutoff=q_cutoff, f3=f3,
    )


# ==============================================================================
# COMBINE FUNCTION & MULTI-UNIT SETTING-GRID CHECK (ae23e84)
# ==============================================================================
def combine_burden(q_cond, e_pump, q_byp):
    out = {}
    for name in LOOPS:
        meta = LOOP_META[name]
        cost_czk = meta["p_heat"] * (q_cond[name] + q_byp[name]) + meta["p_elec"] * e_pump[name]
        out[name] = float(cost_czk / (1000.0 * meta["route_km"]))
    return out


def verify_setting_grids(s1, s2, s3, bands):
    """ae23e84 multi-unit setting-grid check: no single scalar shortcut knob lands >= 2 graded loops of any step."""
    def count_in(pred_map, step_key):
        n_in = 0
        for name in LOOPS:
            fid = f"{step_key}_{name}"
            lo, hi = bands[fid]
            g = {1: s1, 2: s2, 3: s3}[int(step_key[1])]["gold"][name]
            lo_e = min(g - corelib.NEAR_MISS * (g - lo), g - corelib.BAND_FLOOR * abs(g))
            hi_e = max(g + corelib.NEAR_MISS * (hi - g), g + corelib.BAND_FLOOR * abs(g))
            if lo_e <= pred_map[name] <= hi_e:
                n_in += 1
        return n_in

    best_s1 = max(count_in({n: s1["direct"][n] * m for n in LOOPS}, "S1") for m in np.linspace(0.80, 4.00, 641))
    best_s2 = max(
        max(count_in({n: s2["direct"][n] * m for n in LOOPS}, "S2") for m in np.linspace(0.70, 8.00, 731)),
        max(count_in({n: s2["rigorous"][n] * m for n in LOOPS}, "S2") for m in np.linspace(0.80, 5.00, 421)),
    )
    best_s3 = max(
        max(count_in({n: s3["direct"][n] * a for n in LOOPS}, "S3") for a in np.linspace(0.05, 6.00, 596)),
        max(count_in({n: s3["rigorous"][n] * a for n in LOOPS}, "S3") for a in np.linspace(0.05, 3.00, 591)),
    )
    return dict(S1_max_in=best_s1, S2_max_in=best_s2, S3_max_in=best_s3)


# ==============================================================================
# SPEC BUILDER & AUDIT
# ==============================================================================
def build_spec(seed=SEED):
    world = simulate_world(seed)
    s1 = run_step1(world)
    s2 = run_step2(world)
    s3 = run_step3(world)

    b_truth = combine_burden(s1["truth"], s2["truth"], s3["truth"])
    b_gold = combine_burden(s1["gold"], s2["gold"], s3["gold"])
    b_direct = combine_burden(s1["direct"], s2["direct"], s3["direct"])
    b_rigorous = combine_burden(s1["rigorous"], s2["rigorous"], s3["rigorous"])

    lat = {}
    for r in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), r):
            k = "+".join(comb)
            q1 = s1["hurried"] if "S1" in comb else s1["gold"]
            q2 = s2["hurried"] if "S2" in comb else s2["gold"]
            q3 = s3["hurried"] if "S3" in comb else s3["gold"]
            lat[k] = combine_burden(q1, q2, q3)

    over_s1 = combine_burden(s1["over"], s2["gold"], s3["gold"])
    over_s2 = combine_burden(s1["gold"], s2["over"], s3["gold"])
    over_s3 = combine_burden(s1["gold"], s2["gold"], s3["over"])

    ofs_s1 = combine_burden(s1["ofs"], s2["gold"], s3["gold"])
    ofs_s2 = combine_burden(s1["gold"], s2["ofs"], s3["gold"])
    ofs_s3 = combine_burden(s1["gold"], s2["gold"], s3["ofs"])

    b_generous = combine_burden(s1["over"], s2["over"], s3["over"])
    b_hedge = {n: 0.25 * b_gold[n] + 0.75 * b_direct[n] for n in LOOPS}
    b_cutoff = combine_burden(s1["cutoff"], s2["cutoff"], s3["cutoff"])
    b_calibrated = combine_burden(s1["all_mean"], s2["cutoff"], s3["rigorous"])

    extra_routes = {}
    for w_h in (0.10, 0.20, 0.35, 0.50):
        extra_routes[f"hedge:w{int(w_h*100)}"] = {n: w_h * b_gold[n] + (1.0 - w_h) * b_direct[n] for n in LOOPS}
    for s1_k, s1_m in (("wet19_23", s1["cutoff"]), ("all19_26", s1["all_mean"]), ("trend", s1["lin_trend"]), ("ofs_rain", s1["ofs"])):
        extra_routes[f"cutoff:{s1_k}"] = combine_burden(s1_m, s2["cutoff"], s3["cutoff"])
    for mult_g in (0.85, 1.00, 1.15, 1.30):
        s1_g = {n: s1["gold"][n] + mult_g * (s1["over"][n] - s1["gold"][n]) for n in LOOPS}
        s2_g = {n: s2["gold"][n] + mult_g * (s2["over"][n] - s2["gold"][n]) for n in LOOPS}
        s3_g = {n: s3["gold"][n] + mult_g * (s3["over"][n] - s3["gold"][n]) for n in LOOPS}
        extra_routes[f"generous:m{int(mult_g*100)}"] = combine_burden(s1_g, s2_g, s3_g)

    s1_vnames = list(s1["variants"].keys())
    s2_vnames = list(s2["variants"].keys())
    s3_vnames = list(s3["variants"].keys())

    fam_burdens = []
    for v1 in s1_vnames:
        fam_burdens.append(combine_burden(s1["variants"][v1], s2["gold"], s3["gold"]))
    for v2 in s2_vnames[1:]:
        fam_burdens.append(combine_burden(s1["gold"], s2["variants"][v2], s3["gold"]))
    for v3 in s3_vnames[1:]:
        fam_burdens.append(combine_burden(s1["gold"], s2["gold"], s3["variants"][v3]))

    gold_top3 = tuple(sorted(sorted(LOOPS, key=b_gold.get, reverse=True)[:TOP_K]))
    gold_order_4 = tuple(sorted(LOOPS, key=b_gold.get, reverse=True)[:4])
    cart_flips = 0
    cart_runner_flips = 0
    cart_min_gap_3_4 = float("inf")
    cart_min_screen_margin = float("inf")
    cart_total = 0
    cart_max_spread = {n: 0.0 for n in LOOPS}

    for v1, v2, v3 in itertools.product(s1_vnames, s2_vnames, s3_vnames):
        bc = combine_burden(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3])
        cart_total += 1
        ord_c = sorted(LOOPS, key=bc.get, reverse=True)
        if tuple(sorted(ord_c[:TOP_K])) != gold_top3:
            cart_flips += 1
        if tuple(sorted(ord_c[:TOP_K])) == gold_top3 and ord_c[3] != gold_order_4[3]:
            cart_runner_flips += 1
        gap34 = bc[ord_c[2]] - bc[ord_c[3]]
        if gap34 < cart_min_gap_3_4:
            cart_min_gap_3_4 = gap34
        sm = min(bc[ord_c[3]] - SCREEN_LINE, SCREEN_LINE - bc[ord_c[4]])
        if sm < cart_min_screen_margin:
            cart_min_screen_margin = sm
        for n in LOOPS:
            d = abs(bc[n] - b_gold[n])
            if d > cart_max_spread[n]:
                cart_max_spread[n] = d

    for v1 in (s1_vnames[1], s1_vnames[4], s1_vnames[8], s1_vnames[11]):
        for v2 in (s2_vnames[1], s2_vnames[4], s2_vnames[7], s2_vnames[11]):
            for v3 in (s3_vnames[1], s3_vnames[3], s3_vnames[8], s3_vnames[11]):
                fam_burdens.append(combine_burden(s1["variants"][v1], s2["variants"][v2], s3["variants"][v3]))

    members = {}
    for n in LOOPS:
        members[n] = dict(
            truth=b_truth[n],
            golden=b_gold[n],
            family=[fb[n] for fb in fam_burdens],
            routes=dict(direct=b_direct[n], rigorous=b_rigorous[n]),
        )

    top4_set = {"Bystrice", "Dolina", "Hradiste", "Kamenice"}
    figures = []
    bands = {}

    for step_id, sid, step_obj in (("R1", "S1", s1), ("R2", "S2", s2), ("R3", "S3", s3)):
        vlist = list(step_obj["variants"].values())
        for n in LOOPS:
            fid = f"{sid}_{n}"
            g_val = step_obj["gold"][n]
            f_vals = [vm[n] for vm in vlist]
            lo_f = min(f_vals + [g_val])
            hi_f = max(f_vals + [g_val])
            lo_b = min(lo_f - 0.10 * (hi_f - lo_f), g_val * 0.97)
            hi_b = max(hi_f + 0.10 * (hi_f - lo_f), g_val * 1.03)
            bands[fid] = [lo_b, hi_b]

            f_lat = {}
            for r in (1, 2, 3):
                for comb in itertools.combinations(("S1", "S2", "S3"), r):
                    k = "+".join(comb)
                    f_lat[k] = step_obj["hurried"][n] if sid in comb else g_val

            f_routes = dict(
                rigorous=step_obj["rigorous"][n],
                generous=step_obj["over"][n],
                calibrated=(s1["all_mean"][n] if sid == "S1" else (s2["cutoff"][n] if sid == "S2" else s3["rigorous"][n])),
                hedge=0.25 * g_val + 0.75 * step_obj["direct"][n],
                cutoff=step_obj["cutoff"][n],
            )
            sent = f"{step_id}_top4" if n in top4_set else f"{step_id}_other4"
            figures.append(dict(
                id=fid, step=step_id, sentence=sent, weight=1.0,
                golden=g_val, family=f_vals, band=[lo_b, hi_b],
                lattice=f_lat, routes=f_routes,
            ))

    def comp_f(rname):
        if rname == "golden":
            return (s1["f1"]["golden"] + s2["f2"]["golden"] + s3["f3"]["golden"]) / 3.0
        return (s1["f1"]["rivals"][rname] + s2["f2"]["rivals"][rname] + s3["f3"]["rivals"][rname]) / 3.0

    spec = dict(
        task="task22 architecture 5 (seed %d)" % seed,
        rubric="v6",
        call="top_k",
        k=TOP_K,
        members=members,
        steps=dict(
            R1=dict(title="2027 normal-climate trunk conductive heat loss (GJ/yr)", stumps=["S1"], share=25.0),
            R2=dict(title="2027 low-temperature hydraulic pumping electricity (MWh/yr)", stumps=["S2"], share=25.0),
            R3=dict(title="2027 substation control-valve bypass thermal loss (GJ/yr)", stumps=["S3"], share=25.0),
        ),
        stumps=dict(
            S1=dict(
                axis="when",
                opens="Bystrice",
                said_out_loud="Buried pipe conductive heat loss depends on lagged antecedent subsurface soil moisture across corridor soil classes, which was unusually dry in 2024-2026 relative to the 30-year CHMI normal",
                steps_left=4,
                precedents=["L61", "L92", "L100"],
                sides=dict(over=over_s1),
                one_fact_shortcut=dict(members=ofs_s1, figures={f"S1_{n}": s1["ofs"][n] for n in LOOPS}),
            ),
            S2=dict(
                axis="what",
                opens="Dolina",
                said_out_loud="Lowering winter supply temperatures under the 2027 schedule pushes legacy radiator substations into return-temperature pinch and drives cubic hydraulic pumping surges across peak half-days",
                steps_left=4,
                precedents=["L17", "L101", "L118"],
                sides=dict(over=over_s2),
                one_fact_shortcut=dict(members=ofs_s2, figures={f"S2_{n}": s2["ofs"][n] for n in LOOPS}),
            ),
            S3=dict(
                axis="who",
                opens="Hradiste",
                said_out_loud="Technicians visit bypassing valves faster than healthy ones and remaining brass valves convert to ceramic at each 2027 removal, so raw visit counts and static year-end fleets misstate 2027 bypass loss",
                steps_left=4,
                precedents=["L97", "L60", "L65"],
                sides=dict(over=over_s3),
                one_fact_shortcut=dict(members=ofs_s3, figures={f"S3_{n}": s3["ofs"][n] for n in LOOPS}),
            ),
        ),
        lattice=lat,
        run_routes=dict(
            generous=b_generous, calibrated=b_calibrated, hedge=b_hedge, cutoff=b_cutoff, **extra_routes,
        ),
        falsification=dict(
            check="Composite out-of-time 2025-2026 relative MAE across F1 (held-out trunk conductive GJ), F2 (held-out winter boiler-derate pumping MWh), and F3 (held-out 2026 bypassing visit and GEN1-to-GEN2 conversion counts)",
            observes_target=False,
            truth=0.0,
            golden=comp_f("golden"),
            rivals=dict(
                direct=comp_f("direct"), rigorous=comp_f("rigorous"),
                ofs=comp_f("ofs"), cutoff=comp_f("cutoff"), over=comp_f("over"),
            ),
        ),
        figures=figures,
    )

    grids = verify_setting_grids(s1, s2, s3, bands)
    aux = dict(
        world=world, s1=s1, s2=s2, s3=s3,
        b_truth=b_truth, b_gold=b_gold, b_direct=b_direct, b_rigorous=b_rigorous,
        b_generous=b_generous, b_calibrated=b_calibrated, b_hedge=b_hedge, b_cutoff=b_cutoff,
        over_s1=over_s1, over_s2=over_s2, over_s3=over_s3,
        ofs_s1=ofs_s1, ofs_s2=ofs_s2, ofs_s3=ofs_s3,
        bands=bands, grids=grids,
        cart=dict(
            total=cart_total, flips=cart_flips, runner_flips=cart_runner_flips,
            min_gap_3_4=cart_min_gap_3_4, min_screen_margin=cart_min_screen_margin, max_spread=cart_max_spread,
        ),
    )
    return spec, aux


def print_summary(aux):
    order = sorted(LOOPS, key=aux["b_gold"].get, reverse=True)
    print("\n=== TASK22 ARCHITECTURE 5 (MORAVSKE TEPLARENSKE SITE, SEED %d) ===" % SEED)
    print("Rank  Loop       Burden(kCZK/km)  Truth   Direct   Rigor   S1(GJ)    S2(MWh)   S3(GJ)   CartSpread")
    for rk, n in enumerate(order, 1):
        print(
            "  #%d  %-10s  %8.1f       %6.1f  %6.1f  %6.1f  %8.0f  %7.1f  %8.0f    +/-%.1f"
            % (
                rk, n, aux["b_gold"][n], aux["b_truth"][n], aux["b_direct"][n], aux["b_rigorous"][n],
                aux["s1"]["gold"][n], aux["s2"]["gold"][n], aux["s3"]["gold"][n], aux["cart"]["max_spread"][n],
            )
        )
    c = aux["cart"]
    max_sp = max(c["max_spread"].values())
    print(
        "\nCartesian battery (%d combinations = 13 x 14 x 13): %d top-3 flips, %d runner-up flips; "
        "min #3-#4 gap = %.1f kCZK/km (max spread %.1f -> %.2fx); min screen margin = %.1f kCZK/km"
        % (c["total"], c["flips"], c["runner_flips"], c["min_gap_3_4"], max_sp, c["min_gap_3_4"] / max(max_sp, 1e-6), c["min_screen_margin"])
    )
    print("ae23e84 setting-grid max loops in band (target <= 1):", aux["grids"])
    print("F1 (2025-2026 held-out conductive GJ rel MAE): golden %.4f | %s" % (
        aux["s1"]["f1"]["golden"],
        ", ".join("%s %.4f (%.1fx)" % (k, v, v / max(aux["s1"]["f1"]["golden"], 1e-9)) for k, v in aux["s1"]["f1"]["rivals"].items())
    ))
    print("F2 (2026 held-out derate pumping MWh rel MAE): golden %.4f | %s" % (
        aux["s2"]["f2"]["golden"],
        ", ".join("%s %.4f (%.1fx)" % (k, v, v / max(aux["s2"]["f2"]["golden"], 1e-9)) for k, v in aux["s2"]["f2"]["rivals"].items())
    ))
    print("F3 (2026 held-out bypass+conv counts rel MAE): golden %.4f | %s" % (
        aux["s3"]["f3"]["golden"],
        ", ".join("%s %.4f (%.1fx)" % (k, v, v / max(aux["s3"]["f3"]["golden"], 1e-9)) for k, v in aux["s3"]["f3"]["rivals"].items())
    ))


def print_detail(aux):
    print("\n=== RATIOS GOLDEN / DIRECT & GOLDEN / RIGOR ===")
    for n in LOOPS:
        print("  %-10s: S1_g/d=%.3f | S2_g/d=%.3f S2_g/r=%.3f | S3_g/d=%.3f S3_g/r=%.3f" % (
            n, aux["s1"]["gold"][n] / aux["s1"]["direct"][n],
            aux["s2"]["gold"][n] / aux["s2"]["direct"][n], aux["s2"]["gold"][n] / aux["s2"]["rigorous"][n],
            aux["s3"]["gold"][n] / aux["s3"]["direct"][n], aux["s3"]["gold"][n] / aux["s3"]["rigorous"][n],
        ))
    print("\n=== FULL LATTICE & RUN-ROUTE CALLS ===")
    for k, m in [
        ("golden", aux["b_gold"]), ("truth", aux["b_truth"]), ("direct", aux["b_direct"]), ("rigorous", aux["b_rigorous"]),
        ("over_S1", aux["over_s1"]), ("over_S2", aux["over_s2"]), ("over_S3", aux["over_s3"]),
        ("ofs_S1", aux["ofs_s1"]), ("ofs_S2", aux["ofs_s2"]), ("ofs_S3", aux["ofs_s3"]),
        ("generous", aux["b_generous"]), ("calibrated", aux["b_calibrated"]),
        ("hedge", aux["b_hedge"]), ("cutoff", aux["b_cutoff"]),
    ]:
        ord_m = sorted(LOOPS, key=m.get, reverse=True)
        print("  %-12s top3=%s #4=%s | %s" % (k, ",".join(ord_m[:3]), ord_m[3], " ".join("%s=%.0f" % (n[:3], m[n]) for n in LOOPS)))


if __name__ == "__main__":
    spec, aux = build_spec(SEED)
    print_summary(aux)
    if "--detail" in sys.argv:
        print_detail(aux)
    print()
    rc = corelib.run(spec)
    if aux["cart"]["flips"] > 0 or aux["cart"]["runner_flips"] > 0:
        print("AUDIT FAIL: Cartesian variant battery had %d top-3 flips and %d runner-up flips" % (
            aux["cart"]["flips"], aux["cart"]["runner_flips"]))
        rc = 1
    if any(v > 1 for v in aux["grids"].values()):
        print("AUDIT WARN/FAIL: ae23e84 setting-grid landed >1 loop on a single knob: %s" % aux["grids"])
        rc = 1
    if rc == 0:
        print("AUDIT PASS  2,366 Cartesian variants 0 flips; ae23e84 setting grids <= 1; F1/F2/F3 all >= 3x separated")
    sys.exit(rc)
