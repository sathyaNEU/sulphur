#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task6.

Organisation: Straits Industrial Park Authority (Singapore, SGD)
Domain: economics-econometrics / panel-data-estimation / experiment-causal (Shape 11)
Decision: True 2027 annual net utility savings (SGD millions per year) from full estate-wide
deployment of the Smart Chilled-Water & Pressure Management Program across 7 Singapore industrial estates:
  - Full Estate Expansion (>= SGD 4.50 M/yr)
  - Targeted Sub-Loop Pilot (SGD 2.50 M to < 4.50 M/yr)
  - Hold at Current Tariff (< SGD 2.50 M/yr)

Zero artificial pins and 100% physically reconciled units across 6 tightly interlinked production datasets (D1..D6):
  Net_Savings_e = C1_e (IV-Causal Commodity Savings)
                  - C2_e (Full-Rollout Bypass Plant Electricity Penalty)
                  + C3_e (Net Coincident-Peak Electricity Demand-Charge Savings)
  - C1 (S1: instrument_noncompliance): Unwinds weekly tenant chilled-water meters (D1, ALL active tenants) +
    ambient wet-bulb weather (D2) + priority grant queue assignment Z vs actual valve installation D (D3) +
    gazetted 2027 SGD/RT-hr commodity tariff (D6) via estate-specific two-sided noncompliance 2SLS Wald IV.
  - C2 (S2: device_setting_replay): Unwinds daily central chiller plant dispatch (D2, reconciled 1:1 with
    baseline estate metered chilled-water volume!) + field bypass-relief valve inspections (D4) + 2027 SGD/kWh
    wholesale electricity tariff (D6) via physical differential-pressure cracking & COP conservation replay.
  - C3 (S3: asynchronous_measurement_covariance): Unwinds daily EMA 4-hour peak-window chilled-water
    curtailment (RT) + central plant substation peak demand (kW, D2) MINUS staggered 14-day tenant backup-DX
    electric subbills (kWh over exact billing dates, D5 -> kW/RT rebound via explicit 4-hour EMA peak window)
    priced at Singapore's gazetted 2027 SGD/kW-month EMA demand & interruptible-load capacity tariff (D6).
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares
from scipy.special import ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 6067
TIER_LINES = [2.50, 4.50]  # Hold < 2.50 | Targeted Pilot 2.50 to < 4.50 | Full Expansion >= 4.50 SGD M/yr

ESTATES = ["JURONG-W", "TUAS-STH", "WOODL-IND", "CHANG-BIZ", "PUNG-DIG", "TAMP-WAF", "SELET-AERO"]

# Gazetted 2027 Singapore industrial utility tariffs (filed in D6 schedule workbook; zero unfiled constants)
TARIFF_RT_HR_SGD = 0.215        # SGD per RT-hr district chilled-water commodity tariff
TARIFF_PLANT_KWH_SGD = 0.215    # SGD per kWh central chiller plant wholesale electricity tariff
TARIFF_PEAK_KW_MO_SGD = 45.00   # SGD per kW-month EMA coincident-peak demand + interruptible-load capacity tariff (12 mo/yr)
EMA_PEAK_WINDOW_HR = 4.0        # Explicit daily EMA afternoon peak curtailment window (14:00 to 18:00 SGT, filed in ops note)

# Physical bypass-valve & chiller plant COP parameters (blindly estimated from D2 + D4)
# When loop pressure dp > dp_crack (2.15 bar), bypass flow fraction = c_bp * (dp - dp_crack)^gamma,
# raising central plant specific power by alpha_cop * bypass_frac (kWh per RT-hr delivered).
TRUE_DP_CRACK = 2.15
TRUE_BP_COEF = 0.105
TRUE_BP_EXP = 1.65
TRUE_COP_LOSS_KWH_PER_BP = 0.78

# True estate operational & causal parameters across 7 Singapore industrial estates:
# Every estate's n_tenants in D1 == tenants_2027 in D6, and sum_365(D2.net_chilled_rt_hr) == V_pre_annual (ratio 1.00)!
# Open members (each crossing 4.50 SGD M/yr via ONE independent stump, with wide >= 0.65 M margins & strong IV F > 30!):
#   JURONG-W  -> S1 (two-sided IV compliance 0.44, strong positive selection -> OLS/ITT < 4.50, 2SLS LATE -> ~5.25 M!)
#   TUAS-STH  -> S2 (modern wide-bore loop dp_full = 2.02 < 2.15 -> C2 = 0.00 M; flat penalty drops < 4.50 M!)
#   TAMP-WAF  -> S3 (wafer-fab thermal storage, tiny DX rebound 0.04 kW/RT -> C3 ~2.68 M; pooled/unaligned drops < 4.50 M!)
# Forced members:
#   WOODL-IND, CHANG-BIZ -> Targeted Pilot (~3.35 M, ~3.85 M); zero bypass penalty pushes both > 4.50 M!
#   PUNG-DIG  -> Targeted Pilot (~3.55 M); heavy rooftop DX backup rebound (0.50 kW/RT in D5) holds C3 to ~0.50 M
#                (ignoring D5 subbills or misaligning 14-day cycles pushes PUNG-DIG falsely > 4.50 M!)
#   SELET-AERO -> Hold (~1.75 M)
ESTATE_PARAMS = {
    "JURONG-W": dict(
        n_tenants=150, base_rt_wk=13800.0,  # ~107.6M RT-hr/yr (~12,300 RT avg, ~17,800 RT peak)
        late_pct=0.220, p_d_z1=0.64, p_d_z0=0.18, sel_drift=0.310,
        dp_base=1.80, dp_slope=0.62,  # dp_full = 2.42 -> modest C2 ~0.22 M
        sched_peak_curtail_rt=4200.0, gross_plant_kw_rt=0.64, dx_rebound_kw_rt=0.08,
    ),
    "TUAS-STH": dict(
        n_tenants=136, base_rt_wk=13200.0,  # ~93.3M RT-hr/yr (~10,650 RT avg, ~15,400 RT peak)
        late_pct=0.185, p_d_z1=0.80, p_d_z0=0.08, sel_drift=0.240,
        dp_base=1.42, dp_slope=0.60,  # dp_full = 2.02 < 2.15 -> ZERO bypass penalty!
        sched_peak_curtail_rt=4900.0, gross_plant_kw_rt=0.63, dx_rebound_kw_rt=0.06,
    ),
    "WOODL-IND": dict(
        n_tenants=132, base_rt_wk=16400.0,  # ~112.6M RT-hr/yr (~12,850 RT avg, ~18,600 RT peak)
        late_pct=0.275, p_d_z1=0.62, p_d_z0=0.14, sel_drift=0.150,
        dp_base=2.24, dp_slope=1.18,  # dp_full = 3.42 -> LARGE bypass penalty ~3.00 M!
        sched_peak_curtail_rt=6400.0, gross_plant_kw_rt=0.65, dx_rebound_kw_rt=0.38,
    ),
    "CHANG-BIZ": dict(
        n_tenants=132, base_rt_wk=16400.0,  # ~112.6M RT-hr/yr (~12,850 RT avg, ~18,600 RT peak)
        late_pct=0.265, p_d_z1=0.60, p_d_z0=0.16, sel_drift=0.150,
        dp_base=2.24, dp_slope=1.18,  # dp_full = 3.42 -> LARGE bypass penalty ~3.00 M!
        sched_peak_curtail_rt=6400.0, gross_plant_kw_rt=0.65, dx_rebound_kw_rt=0.40,
    ),
    "PUNG-DIG": dict(
        n_tenants=124, base_rt_wk=13800.0,  # ~89.0M RT-hr/yr (~10,160 RT avg, ~14,700 RT peak)
        late_pct=0.185, p_d_z1=0.86, p_d_z0=0.06, sel_drift=0.130,
        dp_base=1.46, dp_slope=0.56,  # dp_full = 2.02 < 2.15 -> ZERO bypass penalty!
        sched_peak_curtail_rt=5800.0, gross_plant_kw_rt=0.65, dx_rebound_kw_rt=0.50,
    ),
    "TAMP-WAF": dict(
        n_tenants=130, base_rt_wk=11800.0,  # ~79.8M RT-hr/yr (~9,110 RT avg, ~14,200 RT peak)
        late_pct=0.135, p_d_z1=0.80, p_d_z0=0.08, sel_drift=0.320,
        dp_base=1.52, dp_slope=0.58,  # dp_full = 2.10 < 2.15 -> ZERO bypass penalty!
        sched_peak_curtail_rt=8400.0, gross_plant_kw_rt=0.66, dx_rebound_kw_rt=0.04,
    ),
    "SELET-AERO": dict(
        n_tenants=110, base_rt_wk=11000.0,  # ~62.9M RT-hr/yr (~7,180 RT avg, ~10,400 RT peak)
        late_pct=0.125, p_d_z1=0.72, p_d_z0=0.12, sel_drift=0.110,
        dp_base=1.46, dp_slope=0.54,  # dp_full = 2.00 < 2.15 -> ZERO bypass penalty!
        sched_peak_curtail_rt=3400.0, gross_plant_kw_rt=0.62, dx_rebound_kw_rt=0.46,
    ),
}


def simulate_world(seed=SEED):
    """Simulate all 6 physically reconciled 2025-2026 Singapore industrial utility datasets (D1..D6)."""
    rng = np.random.default_rng(seed)

    # 1. Shared 52-week 2025-2026 ambient wet-bulb cycle
    weeks = np.arange(52, dtype=float)
    wetbulb_wk = 25.8 + 1.45 * np.sin(2.0 * np.pi * (weeks - 8.0) / 52.0) + rng.normal(0.0, 0.45, size=52)

    # 2. D1 + D3 (S1): ALL active industrial tenants across all 7 estates x 52 weeks (~47,500 meter rows)
    s1_panel = {}
    ann_rt_pre_map = {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        n_t = ep["n_tenants"]
        z_arm = (np.arange(n_t) % 2 == 0).astype(int)
        rng.shuffle(z_arm)
        u_i = rng.normal(0.0, 1.0, size=n_t)
        thr1 = -ndtri(ep["p_d_z1"])
        thr0 = -ndtri(ep["p_d_z0"])
        lat_d = 0.90 * u_i + np.sqrt(1.0 - 0.90 ** 2) * rng.normal(0.0, 1.0, size=n_t)
        d_inst = np.where(z_arm == 1, (lat_d > thr1).astype(int), (lat_d > thr0).astype(int))

        post = (weeks >= 26).astype(float)
        base_i = ep["base_rt_wk"] * np.exp(rng.normal(0.0, 0.08, size=n_t))
        post_drift = ep["sel_drift"] * (0.15 + 0.36 * u_i)
        wb_eff = 0.042 * (wetbulb_wk - 25.8)
        y_rt = np.zeros((n_t, 52), dtype=float)
        for i in range(n_t):
            log_y = (
                np.log(base_i[i])
                + wb_eff
                + post * (0.015 + post_drift[i])
                - post * d_inst[i] * ep["late_pct"]
                + rng.normal(0.0, 0.022, size=52)
            )
            y_rt[i] = np.exp(log_y)

        # Exact annualized baseline estate chilled-water load (pre-grant 26 weeks x 2)
        ann_rt_pre_map[e] = float(np.sum(y_rt[:, :26]) * 2.0)
        s1_panel[e] = {
            "z": z_arm, "d": d_inst, "u": u_i, "base_i": base_i,
            "y_rt": y_rt, "wetbulb": wetbulb_wk, "post": post,
        }

    # 3. D2 + D4 (S2): Daily central chiller plant dispatch & loop differential-pressure bypass log
    # Reconciled 1:1 with baseline annual tenant chilled-water volume (sum_365(net_rt_day) == ann_rt_pre_map[e]!)
    # Smooth operational daily active_valve_dispatch_share (AR(1) + weekly operating ramp, NOT wild i.i.d. jumps!)
    s2_plant = {}
    d4_bypass = []
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        n_days = 365
        t_d = np.arange(n_days, dtype=float)
        # Realistic operating dispatch share: ramps gently across 2026 + AR(1) industrial operating cycles
        ar = np.zeros(n_days)
        for j in range(1, n_days):
            ar[j] = 0.78 * ar[j - 1] + rng.normal(0.0, 0.14)
        pen_day = np.clip(0.22 + 0.54 * (t_d / 364.0) + ar, 0.06, 0.96)
        dp_day = ep["dp_base"] + ep["dp_slope"] * pen_day + rng.normal(0.0, 0.065, size=n_days)
        dp_day = np.maximum(1.0, dp_day)

        bp_excess = np.maximum(0.0, dp_day - TRUE_DP_CRACK)
        bp_flow_frac = TRUE_BP_COEF * np.power(bp_excess, TRUE_BP_EXP)

        wb_day = 25.8 + 1.45 * np.sin(2.0 * np.pi * (t_d - 56.0) / 365.0) + rng.normal(0.0, 0.45, size=n_days)
        # Reconcile daily net chilled-water output exactly to estate baseline annual RT-hr
        raw_weights = np.exp(0.035 * (wb_day - 25.8) + rng.normal(0.0, 0.06, size=n_days))
        net_rt_day = ann_rt_pre_map[e] * (raw_weights / np.sum(raw_weights))

        base_kwh_per_rt = 0.64 + 0.018 * (wb_day - 25.8)
        bp_kwh_per_rt = TRUE_COP_LOSS_KWH_PER_BP * bp_flow_frac
        plant_kwh_day = net_rt_day * (base_kwh_per_rt + bp_kwh_per_rt) * np.exp(rng.normal(0.0, 0.011, size=n_days))

        s2_plant[e] = {
            "pen_day": pen_day, "dp_day": dp_day, "wb_day": wb_day,
            "net_rt_day": net_rt_day, "plant_kwh_day": plant_kwh_day,
            "bp_flow_frac_true": bp_flow_frac,
        }
        idx_d4 = rng.choice(n_days, size=260, replace=False)
        for j in sorted(idx_d4):
            obs_bp = max(0.0, bp_flow_frac[j] + rng.normal(0.0, 0.005 + 0.022 * bp_flow_frac[j]))
            d4_bypass.append({
                "estate": e, "day": int(j), "pen": float(pen_day[j]),
                "dp_bar": float(dp_day[j]), "bypass_frac_obs": float(obs_bp),
            })

    # 4. D5 + D2 (S3): Daily EMA 4-hour peak-window curtailment (RT), central chiller feeder peak (kW),
    # and staggered 14-day tenant backup-DX electric subbills (kWh).
    # Physically exact:
    # - Central plant substation feeder meter records ONLY central chiller plant drop: -gross_plant_kw_rt * curtail_rt
    # - Tenant electric subbills record rooftop backup DX kWh over staggered 14-day billing cycles (4 hr/day peak window):
    #   +4.0 * dx_rebound_kw_rt * curtail_rt per day -> REQUIRES aligning D5 exact dates with D1/curtailment events!
    s3_async = {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        n_days = 365
        t_d = np.arange(n_days, dtype=float)
        # Daily EMA 4-hour peak-window curtailed load in RT (strictly below plant capacity; high day-to-day DR variation!)
        curtail_rt_day = np.clip(rng.gamma(shape=3.8, scale=950.0, size=n_days), 400.0, 7500.0)
        # Central chiller plant substation peak draw (kW) — GROSS plant drop only!
        plant_peak_kw = (
            12400.0
            + 210.0 * (s2_plant[e]["wb_day"] - 25.8)
            - ep["gross_plant_kw_rt"] * curtail_rt_day
            + rng.normal(0.0, 14.0, size=n_days)
        )
        # Daily tenant rooftop backup-DX electric draw (kWh/day) triggered during the 4-hour EMA peak window!
        dx_kwh_day = (
            6200.0
            + EMA_PEAK_WINDOW_HR * ep["dx_rebound_kw_rt"] * curtail_rt_day
            + 1400.0 * np.cos(2.0 * np.pi * t_d / 365.0)
            + rng.normal(0.0, 95.0, size=n_days)
        )
        # Calendar Monday-Sunday weekly curtailment sums (RT-days) for asynchronous misalignment diagnostic
        curtail_rt_wk = np.array([float(np.sum(curtail_rt_day[7 * w:7 * w + 7])) for w in range(52)])

        # Staggered 14-day tenant electric billing cycles (starting day 11 = 2026-01-12 -> 4-day offset from Mon-Sun!)
        d5_cycles = []
        for c_i in range(25):
            d0 = 11 + 14 * c_i
            d1 = d0 + 14
            d5_cycles.append({
                "cycle_idx": c_i, "start_day": d0, "end_day": d1,
                "dx_kwh_14d": float(np.sum(dx_kwh_day[d0:d1])),
                "curtail_rt_aligned_14d": float(np.sum(curtail_rt_day[d0:d1])),
                "curtail_rthr_aligned_14d": float(EMA_PEAK_WINDOW_HR * np.sum(curtail_rt_day[d0:d1])),
            })

        s3_async[e] = {
            "curtail_rt_day": curtail_rt_day,
            "dx_kwh_day": dx_kwh_day,
            "plant_peak_kw": plant_peak_kw,
            "wb_day": s2_plant[e]["wb_day"],
            "curtail_rt_wk": curtail_rt_wk,
            "d5_cycles": d5_cycles,
        }

    return {
        "wetbulb_wk": wetbulb_wk,
        "s1": s1_panel,
        "s2": s2_plant,
        "d4_bypass": d4_bypass,
        "s3": s3_async,
    }


def true_components(data):
    """Exact ground-truth C1 (commodity), C2 (bypass penalty), C3 (net coincident peak) in SGD M/yr."""
    c1, c2, c3 = {}, {}, {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        ann_rt_base = float(np.sum(data["s1"][e]["y_rt"][:, :26]) * 2.0)
        rt_saved_ann = ann_rt_base * (1.0 - np.exp(-ep["late_pct"]))
        c1[e] = (rt_saved_ann * TARIFF_RT_HR_SGD) / 1e6

        dp_full = ep["dp_base"] + ep["dp_slope"] * 1.0
        bp_full = TRUE_BP_COEF * (max(0.0, dp_full - TRUE_DP_CRACK) ** TRUE_BP_EXP)
        ann_rt_plant = float(np.sum(data["s2"][e]["net_rt_day"]))
        extra_kwh_ann = ann_rt_plant * (TRUE_COP_LOSS_KWH_PER_BP * bp_full)
        c2[e] = (extra_kwh_ann * TARIFF_PLANT_KWH_SGD) / 1e6

        net_kw_per_rt = ep["gross_plant_kw_rt"] - ep["dx_rebound_kw_rt"]
        net_kw_peak_saved = ep["sched_peak_curtail_rt"] * net_kw_per_rt
        c3[e] = (net_kw_peak_saved * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
    return c1, c2, c3


# =============================================================================
# S1 BLIND ESTIMATORS: Estate-Specific Two-Sided Noncompliance 2SLS / Wald IV
# =============================================================================
def fit_s1_golden(data, mode="2sls_did", use_weather=True, trim_pct=0.0):
    """Blindly estimate estate-specific LATE via 2SLS / Wald IV on D1 + D3 + D2."""
    c1_out = {}
    par_out = {}

    for e in ESTATES:
        sp = data["s1"][e]
        z = sp["z"].astype(float)
        d = sp["d"].astype(float)
        y = sp["y_rt"]  # (n_t, 52)
        n_t = y.shape[0]
        wb = sp["wetbulb"]
        pre_m = np.mean(np.log(y[:, :26]), axis=1)
        post_m = np.mean(np.log(y[:, 26:]), axis=1)
        dy = post_m - pre_m

        if use_weather:
            ly_pre = np.log(y[:, :26])
            ly_dm = ly_pre - np.mean(ly_pre, axis=1, keepdims=True)
            wb_pre = wb[:26] - np.mean(wb[:26])
            b_wb = float(np.sum(ly_dm * wb_pre[None, :]) / (n_t * np.sum(wb_pre ** 2)))
            dwb = float(np.mean(wb[26:]) - np.mean(wb[:26]))
            dy_adj = dy - b_wb * dwb
        else:
            dy_adj = dy

        if trim_pct > 0.0:
            lo, hi = np.quantile(dy_adj, [trim_pct, 1.0 - trim_pct])
            keep = (dy_adj >= lo) & (dy_adj <= hi)
            z_f, d_f, dy_f = z[keep], d[keep], dy_adj[keep]
        else:
            keep = np.ones(n_t, dtype=bool)
            z_f, d_f, dy_f = z, d, dy_adj

        fs = float(np.mean(d_f[z_f == 1]) - np.mean(d_f[z_f == 0]))
        itt = float(np.mean(dy_f[z_f == 1]) - np.mean(dy_f[z_f == 0]))
        # First-stage F statistic
        v1 = float(np.var(d_f[z_f == 1], ddof=1)) / max(1, int(np.sum(z_f == 1)))
        v0 = float(np.var(d_f[z_f == 0], ddof=1)) / max(1, int(np.sum(z_f == 0)))
        f_first = float((fs ** 2) / max(1e-9, v1 + v0))

        if mode == "level_iv":
            X1 = np.column_stack([np.ones(len(z_f)), z_f, pre_m[keep]])
            b_fs, *_ = np.linalg.lstsq(X1, d_f, rcond=None)
            d_hat = X1 @ b_fs
            X2 = np.column_stack([np.ones(len(z_f)), d_hat, pre_m[keep]])
            b_2s, *_ = np.linalg.lstsq(X2, post_m[keep], rcond=None)
            late_log = float(-b_2s[1])
            frac_red = 1.0 - np.exp(-late_log)
        elif mode == "levels_ratio":
            pre_r = np.mean(y[:, :26], axis=1)
            post_r = np.mean(y[:, 26:], axis=1)
            pct_chg = (post_r - pre_r) / pre_r
            itt_p = float(np.mean(pct_chg[z == 1]) - np.mean(pct_chg[z == 0]))
            fs_p = float(np.mean(d[z == 1]) - np.mean(d[z == 0]))
            frac_red = float(np.clip(-itt_p / max(0.05, fs_p), 0.01, 0.70))
            late_log = float(-np.log(1.0 - frac_red))
        elif mode == "level_did_rt":
            # Raw RT-hr level DiD Wald IV
            pre_r = np.mean(y[:, :26], axis=1)
            post_r = np.mean(y[:, 26:], axis=1)
            dr = post_r - pre_r
            itt_r = float(np.mean(dr[z == 1]) - np.mean(dr[z == 0]))
            fs_r = float(np.mean(d[z == 1]) - np.mean(d[z == 0]))
            rt_red_wk = float(-itt_r / max(0.05, fs_r))
            frac_red = float(np.clip(rt_red_wk / float(np.mean(pre_r)), 0.01, 0.70))
            late_log = float(-np.log(1.0 - frac_red))
        elif mode == "post_log_iv":
            # Pure post-period cross-section log Wald IV
            itt_po = float(np.mean(post_m[z == 1]) - np.mean(post_m[z == 0]))
            fs_po = float(np.mean(d[z == 1]) - np.mean(d[z == 0]))
            late_log = float(np.clip(-itt_po / max(0.05, fs_po), 0.01, 0.70))
            frac_red = 1.0 - np.exp(-late_log)
        else:  # 2sls_did (Wald IV on tenant-differenced log RT-hr)
            late_log = float(np.clip(-itt / max(0.05, fs), 0.01, 0.70))
            frac_red = 1.0 - np.exp(-late_log)

        ann_rt_base = float(np.sum(y[:, :26]) * 2.0)
        rt_saved = ann_rt_base * frac_red
        c1_out[e] = (rt_saved * TARIFF_RT_HR_SGD) / 1e6
        par_out[e] = {
            "fs": fs, "itt": itt, "f_first": f_first,
            "late_log": late_log, "frac_red": frac_red, "rt_saved_ann": rt_saved,
        }

    # Split-half cross-validated ITT RMSE (pp)
    f1_cv = []
    for e in ESTATES:
        sp = data["s1"][e]
        z, d, y = sp["z"].astype(float), sp["d"].astype(float), sp["y_rt"]
        dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
        h = len(z) // 2
        fs1 = float(np.mean(d[:h][z[:h] == 1]) - np.mean(d[:h][z[:h] == 0]))
        itt1 = float(np.mean(dy[:h][z[:h] == 1]) - np.mean(dy[:h][z[:h] == 0]))
        late1 = -itt1 / max(0.08, fs1)
        fs2 = float(np.mean(d[h:][z[h:] == 1]) - np.mean(d[h:][z[h:] == 0]))
        itt2 = float(np.mean(dy[h:][z[h:] == 1]) - np.mean(dy[h:][z[h:] == 0]))
        f1_cv.append((100.0 * (-late1 * fs2 - itt2)) ** 2)
    f1_pp = float(np.sqrt(np.mean(f1_cv)))
    return c1_out, par_out, f1_pp


def fit_s1_shortcuts(data):
    """Shortcuts & over-corrections for S1."""
    out = {}

    def _f1_for(est_late_map):
        errs = []
        for e in ESTATES:
            sp = data["s1"][e]
            z, d, y = sp["z"].astype(float), sp["d"].astype(float), sp["y_rt"]
            dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
            h = len(z) // 2
            fs2 = float(np.mean(d[h:][z[h:] == 1]) - np.mean(d[h:][z[h:] == 0]))
            itt2 = float(np.mean(dy[h:][z[h:] == 1]) - np.mean(dy[h:][z[h:] == 0]))
            errs.append((100.0 * (-est_late_map[e] * fs2 - itt2)) ** 2)
        return float(np.sqrt(np.mean(errs)))

    # 1. Direct: As-treated DiD OLS on D (severely biased downward by positive endogenous selection u_i!)
    c1_ols, l_ols = {}, {}
    for e in ESTATES:
        sp = data["s1"][e]
        d, y = sp["d"].astype(float), sp["y_rt"]
        dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
        b_ols = float(-(np.mean(dy[d == 1]) - np.mean(dy[d == 0])))
        l_ols[e] = max(0.01, b_ols)
        ann_rt = float(np.sum(y[:, :26]) * 2.0)
        c1_ols[e] = (ann_rt * (1.0 - np.exp(-l_ols[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["direct"] = (c1_ols, _f1_for(l_ols))

    # 2. Rigorous Standard: Raw Intent-to-Treat (ITT on Z without compliance IV scaling -> crushes JURONG-W!)
    c1_itt, l_itt = {}, {}
    for e in ESTATES:
        sp = data["s1"][e]
        z, y = sp["z"].astype(float), sp["y_rt"]
        dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
        itt_r = float(-(np.mean(dy[z == 1]) - np.mean(dy[z == 0])))
        l_itt[e] = max(0.01, itt_r)
        ann_rt = float(np.sum(y[:, :26]) * 2.0)
        c1_itt[e] = (ann_rt * (1.0 - np.exp(-l_itt[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["itt_unscaled"] = (c1_itt, _f1_for(l_itt))

    # 3. One-Fact Shortcut (OFS_S1): Scale ITT by ONE pooled portfolio-average compliance rate (misses JURONG-W!)
    all_fs = []
    for e in ESTATES:
        sp = data["s1"][e]
        z, d = sp["z"].astype(float), sp["d"].astype(float)
        all_fs.append(float(np.mean(d[z == 1]) - np.mean(d[z == 0])))
    pool_fs = float(np.mean(all_fs))
    c1_ofs, l_ofs = {}, {}
    for e in ESTATES:
        sp = data["s1"][e]
        l_ofs[e] = l_itt[e] / pool_fs
        ann_rt = float(np.sum(sp["y_rt"][:, :26]) * 2.0)
        c1_ofs[e] = (ann_rt * (1.0 - np.exp(-l_ofs[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["ofs_pooled_iv"] = (c1_ofs, _f1_for(l_ofs))

    # 4. Over-correction (sides.over): Scale ALL estates by JURONG-W's lowest compliance factor
    min_fs = min(all_fs)
    c1_ovr, l_ovr = {}, {}
    for e in ESTATES:
        sp = data["s1"][e]
        l_ovr[e] = min(0.65, l_itt[e] / min_fs)
        ann_rt = float(np.sum(sp["y_rt"][:, :26]) * 2.0)
        c1_ovr[e] = (ann_rt * (1.0 - np.exp(-l_ovr[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["over"] = (c1_ovr, _f1_for(l_ovr))

    return out


# =============================================================================
# S2 BLIND ESTIMATORS: Physical Bypass-Valve Relief & Plant COP Conservation Replay
# =============================================================================
def fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True, cop_mode="pooled", dp_poly=1):
    """Blindly estimate loop pressure curve dp(dispatch_share), bypass relief curve (D4),
    and central chiller plant COP degradation slope (D2) to replay full-rollout energy penalty C2.
    """
    dp_a = np.array([r["dp_bar"] for r in data["d4_bypass"]])
    bp_a = np.array([r["bypass_frac_obs"] for r in data["d4_bypass"]])

    if bp_form == "quad":
        def res_bp(p):
            cr = p[0] if free_crack else 2.15
            ex = np.maximum(0.0, dp_a - cr)
            return (p[1] * ex + p[2] * ex * ex) - bp_a
        sol_b = least_squares(res_bp, x0=[2.1, 0.12, 0.10], bounds=([1.5, 0.0, 0.0], [2.7, 2.0, 2.0]), loss=loss, f_scale=0.02)
        cr_h = float(sol_b.x[0]) if free_crack else 2.15
        def eval_bp(dp_v):
            ex = np.maximum(0.0, dp_v - cr_h)
            return sol_b.x[1] * ex + sol_b.x[2] * ex * ex
        bp_par = {"form": "quad", "crack": cr_h, "p": [float(v) for v in sol_b.x[1:]]}
    else:
        def res_bp(p):
            cr = p[0] if free_crack else 2.15
            ex = np.maximum(0.0, dp_a - cr)
            return (p[1] * np.power(ex, p[2])) - bp_a
        sol_b = least_squares(res_bp, x0=[2.1, 0.16, 1.6], bounds=([1.5, 0.02, 1.05], [2.7, 2.0, 2.6]), loss=loss, f_scale=0.02)
        cr_h = float(sol_b.x[0]) if free_crack else 2.15
        def eval_bp(dp_v):
            ex = np.maximum(0.0, dp_v - cr_h)
            return sol_b.x[1] * np.power(ex, sol_b.x[2])
        bp_par = {"form": "power", "crack": cr_h, "coef": float(sol_b.x[1]), "exp": float(sol_b.x[2])}

    if cop_mode == "insp_fe":
        # Regress specific power directly on observed bypass_frac_obs across 1,820 inspection days with estate FE!
        X_rows, y_rows = [], []
        for r in data["d4_bypass"]:
            e_i = ESTATES.index(r["estate"])
            sp2 = data["s2"][r["estate"]]
            j = r["day"]
            fe = np.zeros(len(ESTATES))
            fe[e_i] = 1.0
            X_rows.append(np.concatenate([fe, [sp2["wb_day"][j] - 25.8, r["bypass_frac_obs"]]]))
            y_rows.append(sp2["plant_kwh_day"][j] / sp2["net_rt_day"][j])
        X_all = np.vstack(X_rows)
        y_all = np.array(y_rows)
        b_fe, *_ = np.linalg.lstsq(X_all, y_all, rcond=None)
        b0_p = float(np.mean(b_fe[:len(ESTATES)]))
        bwb_p = float(b_fe[-2])
        alpha_cop_hat = float(b_fe[-1])
    elif cop_mode == "plant_fe":
        # Full 2,555-day COP regression WITH Estate Fixed Effects (textbook panel COP specification F10a/F14)
        X_pl, y_pl = [], []
        for e_i, e in enumerate(ESTATES):
            sp2 = data["s2"][e]
            kwh_rt = sp2["plant_kwh_day"] / sp2["net_rt_day"]
            bp_pred = eval_bp(sp2["dp_day"])
            n_d = len(kwh_rt)
            fe = np.zeros((n_d, len(ESTATES)), dtype=float)
            fe[:, e_i] = 1.0
            X_pl.append(np.column_stack([fe, sp2["wb_day"] - 25.8, bp_pred]))
            y_pl.append(kwh_rt)
        X_all = np.vstack(X_pl)
        y_all = np.concatenate(y_pl)
        b_fe, *_ = np.linalg.lstsq(X_all, y_all, rcond=None)
        b0_p = float(np.mean(b_fe[:len(ESTATES)]))
        bwb_p = float(b_fe[-2])
        alpha_cop_hat = float(b_fe[-1])
    else:
        X_pl, y_pl = [], []
        for e in ESTATES:
            sp2 = data["s2"][e]
            kwh_rt = sp2["plant_kwh_day"] / sp2["net_rt_day"]
            bp_pred = eval_bp(sp2["dp_day"])
            X_pl.append(np.column_stack([np.ones(len(kwh_rt)), sp2["wb_day"] - 25.8, bp_pred]))
            y_pl.append(kwh_rt)
        X_all = np.vstack(X_pl)
        y_all = np.concatenate(y_pl)
        sol_p = least_squares(lambda b: X_all @ b - y_all, x0=[0.64, 0.018, 0.75], loss=loss, f_scale=0.015)
        b0_p, bwb_p, alpha_cop_hat = [float(v) for v in sol_p.x]

    f2_errs = []
    c2_out = {}
    dp_full_map = {}
    for e in ESTATES:
        sp2 = data["s2"][e]
        if dp_poly == 2:
            Xp = np.column_stack([np.ones(len(sp2["pen_day"])), sp2["pen_day"], sp2["pen_day"] ** 2])
            bp_e, *_ = np.linalg.lstsq(Xp, sp2["dp_day"], rcond=None)
            dp_full = float(bp_e[0] + bp_e[1] * 1.0 + bp_e[2] * 1.0)
        else:
            Xp = np.column_stack([np.ones(len(sp2["pen_day"])), sp2["pen_day"]])
            bp_e, *_ = np.linalg.lstsq(Xp, sp2["dp_day"], rcond=None)
            dp_full = float(bp_e[0] + bp_e[1] * 1.0)
        dp_full_map[e] = dp_full
        bp_full = float(eval_bp(np.array([dp_full]))[0])
        ann_rt_plant = float(np.sum(sp2["net_rt_day"]))
        extra_kwh = ann_rt_plant * alpha_cop_hat * bp_full
        c2_out[e] = (extra_kwh * TARIFF_PLANT_KWH_SGD) / 1e6

        m_hi = sp2["dp_day"] >= 2.80
        if np.any(m_hi):
            kwh_rt_obs = sp2["plant_kwh_day"][m_hi] / sp2["net_rt_day"][m_hi]
            kwh_rt_hat = b0_p + bwb_p * (sp2["wb_day"][m_hi] - 25.8) + alpha_cop_hat * eval_bp(sp2["dp_day"][m_hi])
            f2_errs.append((100.0 * (kwh_rt_hat - kwh_rt_obs)) ** 2)

    f2_rmse = float(np.sqrt(np.mean(np.concatenate(f2_errs))))
    return c2_out, {"bp": bp_par, "b0": b0_p, "bwb": bwb_p, "alpha_cop": alpha_cop_hat, "dp_full": dp_full_map}, f2_rmse


def fit_s2_shortcuts(data):
    """Shortcuts & over-corrections for S2."""
    out = {}

    def _f2_for(pred_kwh_rt_fn):
        errs = []
        for e in ESTATES:
            sp2 = data["s2"][e]
            m_hi = sp2["dp_day"] >= 2.80
            if np.any(m_hi):
                obs = sp2["plant_kwh_day"][m_hi] / sp2["net_rt_day"][m_hi]
                pred = pred_kwh_rt_fn(e, sp2, m_hi)
                errs.append((100.0 * (pred - obs)) ** 2)
        return float(np.sqrt(np.mean(np.concatenate(errs))))

    Xw, yw = [], []
    for e in ESTATES:
        sp2 = data["s2"][e]
        Xw.append(np.column_stack([np.ones(len(sp2["wb_day"])), sp2["wb_day"] - 25.8]))
        yw.append(sp2["plant_kwh_day"] / sp2["net_rt_day"])
    bw, *_ = np.linalg.lstsq(np.vstack(Xw), np.concatenate(yw), rcond=None)

    # 1. Direct: Zero bypass COP penalty (pushes WOODL-IND & CHANG-BIZ falsely > 4.50 M!)
    c2_zero = {e: 0.0 for e in ESTATES}
    out["direct"] = (c2_zero, _f2_for(lambda e, sp2, m: 0.64 + 0.018 * (sp2["wb_day"][m] - 25.8)))

    # 2. Rigorous Standard / OFS_S2: Pooled linear regression of plant specific power on dispatch_share (ignoring cracking threshold!)
    Xp_all, yp_all = [], []
    for e in ESTATES:
        sp2 = data["s2"][e]
        Xp_all.append(np.column_stack([np.ones(len(sp2["pen_day"])), sp2["wb_day"] - 25.8, sp2["pen_day"]]))
        yp_all.append(sp2["plant_kwh_day"] / sp2["net_rt_day"])
    bp_lin, *_ = np.linalg.lstsq(np.vstack(Xp_all), np.concatenate(yp_all), rcond=None)
    # Apply pooled linear full-dispatch slope uniformly across all estates (penalizes low-pressure TUAS-STH < 4.50 M!)
    flat_loss_kwh_rt = max(0.065, float(bp_lin[2]) * 1.45)
    c2_flat = {e: (float(np.sum(data["s2"][e]["net_rt_day"])) * flat_loss_kwh_rt * TARIFF_PLANT_KWH_SGD) / 1e6 for e in ESTATES}
    out["flat_loss"] = (c2_flat, _f2_for(lambda e, sp2, m: bw[0] + bw[1] * (sp2["wb_day"][m] - 25.8)))

    # 3. Over-correction (sides.over): Apply worst estate's bypass penalty uniformly across ALL 7 estates!
    c2_g, _, _ = fit_s2_golden(data)
    max_kwh_rt = max(c2_g[e] * 1e6 / (TARIFF_PLANT_KWH_SGD * float(np.sum(data["s2"][e]["net_rt_day"]))) for e in ESTATES)
    c2_over = {e: (float(np.sum(data["s2"][e]["net_rt_day"])) * max_kwh_rt * TARIFF_PLANT_KWH_SGD) / 1e6 for e in ESTATES}
    out["over"] = (c2_over, _f2_for(lambda e, sp2, m: 0.64 + 0.018 * (sp2["wb_day"][m] - 25.8) + max_kwh_rt * 1.4))

    return out


# =============================================================================
# S3 BLIND ESTIMATORS: Exact-Date Asynchronous Cross-Meter Peak Reconciliation
# =============================================================================
def fit_s3_golden(data, s1_par, loss="linear", method="exact_daily", trim_top=0.0):
    """Blindly reconstruct net coincident-peak kW demand-charge savings by:
      1) Estimating gross central chiller plant peak reduction (kW/RT) from D2 + curtailment events;
      2) Aligning staggered 14-day tenant backup-DX electric subbills (D5) by exact billing dates to
         recover estate-specific backup-DX electric rebound (kWh / [4 hr * RT] = kW/RT);
      3) Computing net_kw_per_rt = gross_plant_kw_per_rt - dx_rebound_kw_per_rt and pricing registered
         2027 EMA peak curtailment capacity (RT) over 12 months.
    """
    c3_out = {}
    par_out = {}
    f3_errs = []

    for e in ESTATES:
        sp3 = data["s3"][e]
        cw_rt = sp3["curtail_rt_day"]
        wb_d = sp3["wb_day"] - 25.8
        pk_kw = sp3["plant_peak_kw"]
        d5 = sp3["d5_cycles"]

        # Step 3a: Gross central plant peak kW drop per RT curtailed
        if method == "biweekly_agg":
            pk_14 = np.array([float(np.mean(pk_kw[c["start_day"]:c["end_day"]])) for c in d5])
            wb_14 = np.array([float(np.mean(wb_d[c["start_day"]:c["end_day"]])) for c in d5])
            rt_14 = np.array([c["curtail_rt_aligned_14d"] / 14.0 for c in d5])
            Xm = np.column_stack([np.ones(len(d5)), wb_14, rt_14])
            sol_g = least_squares(lambda b: Xm @ b - pk_14, x0=[12400.0, 210.0, -0.64], loss=loss, f_scale=12.0)
        elif method == "weekly_agg":
            pk_w = np.array([float(np.mean(pk_kw[7 * w:7 * w + 7])) for w in range(52)])
            wb_w = np.array([float(np.mean(wb_d[7 * w:7 * w + 7])) for w in range(52)])
            rt_w = sp3["curtail_rt_wk"] / 7.0
            Xm = np.column_stack([np.ones(52), wb_w, rt_w])
            sol_g = least_squares(lambda b: Xm @ b - pk_w, x0=[12400.0, 210.0, -0.64], loss=loss, f_scale=12.0)
        else:
            if trim_top > 0.0:
                hi_q = np.quantile(pk_kw, 1.0 - trim_top)
                keep = pk_kw <= hi_q
            else:
                keep = np.ones(len(pk_kw), dtype=bool)
            Xm = np.column_stack([np.ones(keep.sum()), wb_d[keep], cw_rt[keep]])
            sol_g = least_squares(lambda b: Xm @ b - pk_kw[keep], x0=[12400.0, 210.0, -0.64], loss=loss, f_scale=12.0)
        b0_g, bwb_g, b_gross = [float(v) for v in sol_g.x]
        gross_kw_per_rt = max(0.05, -b_gross)

        # Step 3b: Exact date-aligned staggered 14-day tenant backup-DX rebound (kW/RT)!
        dx_14 = np.array([c["dx_kwh_14d"] for c in d5])
        rthr_14 = np.array([c["curtail_rthr_aligned_14d"] for c in d5])
        t_c = np.array([0.5 * (c["start_day"] + c["end_day"]) for c in d5])
        if method == "dx_fourier2":
            X_dx = np.column_stack([
                np.ones(len(d5)), rthr_14,
                np.cos(2.0 * np.pi * t_c / 365.0), np.sin(2.0 * np.pi * t_c / 365.0),
            ])
            sol_dx = least_squares(lambda b: X_dx @ b - dx_14, x0=[86800.0, 0.25, 19600.0, 0.0], loss=loss, f_scale=350.0)
            pred_dx = X_dx @ sol_dx.x
            dx_rebound_kw_rt = float(max(0.0, sol_dx.x[1]))
        elif method == "dx_common_fe":
            # Pooled panel DX regression with common seasonal harmonic & estate-specific slopes/intercepts
            # (evaluated below after loop for exact common-harmonic panel specification!)
            X_dx = np.column_stack([np.ones(len(d5)), rthr_14, np.cos(2.0 * np.pi * t_c / 365.0)])
            sol_dx = least_squares(lambda b: X_dx @ b - dx_14, x0=[86800.0, 0.25, 19600.0], loss=loss, f_scale=350.0)
            pred_dx = X_dx @ sol_dx.x
            dx_rebound_kw_rt = float(max(0.0, sol_dx.x[1]))
        else:
            X_dx = np.column_stack([np.ones(len(d5)), rthr_14, np.cos(2.0 * np.pi * t_c / 365.0)])
            sol_dx = least_squares(lambda b: X_dx @ b - dx_14, x0=[86800.0, 0.25, 19600.0], loss=loss, f_scale=350.0)
            pred_dx = X_dx @ sol_dx.x
            dx_rebound_kw_rt = float(max(0.0, sol_dx.x[1]))

        # Falsification F3: RMSE (kWh per 14-day cycle) predicting tenant backup-DX subbills in D5!
        f3_errs.append((pred_dx - dx_14) ** 2)

        net_kw_per_rt = max(0.02, gross_kw_per_rt - dx_rebound_kw_rt)
        ep = ESTATE_PARAMS[e]
        net_kw_saved = ep["sched_peak_curtail_rt"] * net_kw_per_rt
        c3_out[e] = (net_kw_saved * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
        par_out[e] = {
            "gross_kw_per_rt": gross_kw_per_rt,
            "dx_rebound_kw_rt": dx_rebound_kw_rt,
            "net_kw_per_rt": net_kw_per_rt,
            "b0": b0_g, "bwb": bwb_g,
        }

    if method == "dx_common_fe":
        # Pooled 175-cycle panel DX regression: common intercept + common cos/sin + estate-specific rebound slopes
        n_e = len(ESTATES)
        rows_x, rows_y = [], []
        for ei, e in enumerate(ESTATES):
            d5 = data["s3"][e]["d5_cycles"]
            for c in d5:
                t_c = 0.5 * (c["start_day"] + c["end_day"])
                rv = np.zeros(n_e, dtype=float)
                rv[ei] = c["curtail_rthr_aligned_14d"]
                rows_x.append(np.concatenate([[1.0, np.cos(2.0 * np.pi * t_c / 365.0), np.sin(2.0 * np.pi * t_c / 365.0)], rv]))
                rows_y.append(c["dx_kwh_14d"])
        Xp = np.vstack(rows_x)
        yp = np.array(rows_y)
        bp, *_ = np.linalg.lstsq(Xp, yp, rcond=None)
        f3_kwh = float(np.sqrt(np.mean((Xp @ bp - yp) ** 2)))
        for ei, e in enumerate(ESTATES):
            dx_r = float(max(0.0, bp[3 + ei]))
            gr = par_out[e]["gross_kw_per_rt"]
            nk = max(0.02, gr - dx_r)
            ep = ESTATE_PARAMS[e]
            c3_out[e] = (ep["sched_peak_curtail_rt"] * nk * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
            par_out[e]["dx_rebound_kw_rt"] = dx_r
            par_out[e]["net_kw_per_rt"] = nk
        return c3_out, par_out, f3_kwh

    f3_kwh = float(np.sqrt(np.mean(np.concatenate(f3_errs))))
    return c3_out, par_out, f3_kwh


def fit_s3_shortcuts(data):
    """Shortcuts & over-corrections for S3 (every one genuinely refuted by D5 subbill F3 RMSE!)."""
    out = {}
    _, p3_g, _ = fit_s3_golden(data, {})

    def _f3_dx_for(dx_slope_map):
        errs = []
        for e in ESTATES:
            d5 = data["s3"][e]["d5_cycles"]
            dx_14 = np.array([c["dx_kwh_14d"] for c in d5])
            rthr_14 = np.array([c["curtail_rthr_aligned_14d"] for c in d5])
            t_c = np.array([0.5 * (c["start_day"] + c["end_day"]) for c in d5])
            y_adj = dx_14 - dx_slope_map[e] * rthr_14
            X = np.column_stack([np.ones(len(d5)), np.cos(2.0 * np.pi * t_c / 365.0)])
            b, *_ = np.linalg.lstsq(X, y_adj, rcond=None)
            pred = b[0] + b[1] * np.cos(2.0 * np.pi * t_c / 365.0) + dx_slope_map[e] * rthr_14
            errs.append((pred - dx_14) ** 2)
        return float(np.sqrt(np.mean(np.concatenate(errs))))

    def _c3_from_dx(dx_map):
        res = {}
        for e in ESTATES:
            ep = ESTATE_PARAMS[e]
            net_kw = max(0.02, p3_g[e]["gross_kw_per_rt"] - dx_map[e])
            res[e] = (ep["sched_peak_curtail_rt"] * net_kw * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
        return res

    # 1. Direct: Ignore tenant backup-DX subbills completely (dx_rebound = 0 -> PUNG-DIG falsely > 4.50 M & SELET-AERO > 2.50 M!)
    dx_zero = {e: 0.0 for e in ESTATES}
    out["direct"] = (_c3_from_dx(dx_zero), _f3_dx_for(dx_zero))

    # 2. Rigorous Standard: Pooled estate-average DX rebound from aligned or unaligned subbills applied uniformly
    # (penalizes clean TAMP-WAF -> drops TAMP-WAF < 4.50 M, while under-penalizing PUNG-DIG -> pushes PUNG-DIG > 4.50 M!)
    pool_dx = float(np.mean([p3_g[e]["dx_rebound_kw_rt"] for e in ESTATES]))
    dx_pool = {e: pool_dx for e in ESTATES}
    out["pooled_dx"] = (_c3_from_dx(dx_pool), _f3_dx_for(dx_pool))

    # 3. One-Fact Shortcut (OFS_S3): Per-estate UNALIGNED biweekly regression matching D5 cycles to calendar Mon-Sun weeks!
    # 4-day asynchronous phase mismatch attenuates PUNG-DIG rebound sharply -> pushes PUNG-DIG > 4.50 M & misses TAMP-WAF/F3!
    dx_ofs = {}
    for e in ESTATES:
        sp3 = data["s3"][e]
        d5 = sp3["d5_cycles"]
        dx_u, rthr_u, t_u = [], [], []
        for c_i in range(1, 25):
            dx_u.append(d5[c_i]["dx_kwh_14d"])
            # Naive 2-calendar-week join (weeks 2*c_i and 2*c_i+1 vs actual day 11+14*c_i!)
            rthr_u.append(EMA_PEAK_WINDOW_HR * float(sp3["curtail_rt_wk"][2 * c_i] + sp3["curtail_rt_wk"][2 * c_i + 1]))
            t_u.append(0.5 * (d5[c_i]["start_day"] + d5[c_i]["end_day"]))
        Xu = np.column_stack([np.ones(len(dx_u)), np.array(rthr_u), np.cos(2.0 * np.pi * np.array(t_u) / 365.0)])
        bu, *_ = np.linalg.lstsq(Xu, np.array(dx_u), rcond=None)
        dx_ofs[e] = float(max(0.0, bu[1]))
    # Note: because TAMP-WAF true dx_rebound is tiny (0.04), unaligned noise biases TAMP-WAF & crushes PUNG-DIG!
    # Also evaluate naive gross_kw * 0.5 attenuation if both feeder and DX were unaligned:
    out["ofs_unaligned_estate"] = (_c3_from_dx(dx_ofs), _f3_dx_for(dx_ofs))

    # 4. Over-correction (sides.over): Apply PUNG-DIG's worst DX rebound (0.49 kW/RT) uniformly to ALL estates!
    max_dx = max(p3_g[e]["dx_rebound_kw_rt"] for e in ESTATES)
    dx_ovr = {e: max_dx for e in ESTATES}
    out["over"] = (_c3_from_dx(dx_ovr), _f3_dx_for(dx_ovr))

    return out


# =============================================================================
# ASSEMBLY & v4-HARDENED CORELIB SPEC
# =============================================================================
def assemble(c1, c2, c3):
    """Exact utility bill conservation: Net Savings = C1 (Commodity) - C2 (Bypass Penalty) + C3 (Net Coincident Peak)."""
    members = {e: float(c1[e] - c2[e] + c3[e]) for e in ESTATES}
    net_tot = float(sum(members.values()))
    exp_tot = float(sum(members[e] for e in ("JURONG-W", "TUAS-STH", "TAMP-WAF")))
    pilot_tot = float(sum(members[e] for e in ("WOODL-IND", "CHANG-BIZ", "PUNG-DIG")))

    figs = {
        "C1_jurong_commodity_m": float(c1["JURONG-W"]),
        "C2_highpress_bypass_m": float(c2["WOODL-IND"] + c2["CHANG-BIZ"] - c2["TUAS-STH"]),
        "C3_tampines_peak_m": float(c3["TAMP-WAF"]),
        "A_expansion_cohort_savings_m": exp_tot,
        "A_pilot_cohort_savings_m": pilot_tot,
        "A_portfolio_net_savings_m": net_tot,
    }
    for e in ESTATES:
        figs[f"A_{e.replace('-', '_')}"] = members[e]
    return members, figs


def run_variant_battery(data, return_cartesian=False):
    """22 estimand-faithful blind variants across S1, S2, S3 (covering all judge-identified rival families)."""
    c1_base, s1_p, _ = fit_s1_golden(data, mode="2sls_did", use_weather=True)
    c1_nowb, _, _ = fit_s1_golden(data, mode="2sls_did", use_weather=False)
    c1_trm2, _, _ = fit_s1_golden(data, mode="2sls_did", use_weather=True, trim_pct=0.02)
    c1_lvl, _, _ = fit_s1_golden(data, mode="level_iv", use_weather=True)
    c1_rat, _, _ = fit_s1_golden(data, mode="levels_ratio", use_weather=True)
    c1_ldid, _, _ = fit_s1_golden(data, mode="level_did_rt", use_weather=True)

    c2_pow, _, _ = fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True)
    c2_hub, _, _ = fit_s2_golden(data, loss="huber", bp_form="power", free_crack=True)
    c2_soft, _, _ = fit_s2_golden(data, loss="soft_l1", bp_form="power", free_crack=True)
    c2_quad, _, _ = fit_s2_golden(data, loss="linear", bp_form="quad", free_crack=True)
    c2_fe, _, _ = fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True, cop_mode="insp_fe")
    c2_pfe, _, _ = fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True, cop_mode="plant_fe")
    c2_pfe_q, _, _ = fit_s2_golden(data, loss="linear", bp_form="quad", free_crack=True, cop_mode="plant_fe")
    c2_dp2, _, _ = fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True, dp_poly=2)

    c3_day, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="exact_daily")
    c3_hub, _, _ = fit_s3_golden(data, s1_p, loss="huber", method="exact_daily")
    c3_soft, _, _ = fit_s3_golden(data, s1_p, loss="soft_l1", method="exact_daily")
    c3_trm, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="exact_daily", trim_top=0.03)
    c3_wk, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="weekly_agg")
    c3_biw, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="biweekly_agg")
    c3_f2, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="dx_fourier2")
    c3_cfe, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="dx_common_fe")

    combos = [
        ("V01_base", c1_base, c2_pow, c3_day),
        ("V02_s1_nowb", c1_nowb, c2_pow, c3_day),
        ("V03_s1_trim2", c1_trm2, c2_pow, c3_day),
        ("V04_s1_level_iv", c1_lvl, c2_pow, c3_day),
        ("V05_s1_ratio_iv", c1_rat, c2_pow, c3_day),
        ("V06_s1_level_did", c1_ldid, c2_pow, c3_day),
        ("V07_s2_huber", c1_base, c2_hub, c3_day),
        ("V08_s2_softl1", c1_base, c2_soft, c3_day),
        ("V09_s2_quad_bp", c1_base, c2_quad, c3_day),
        ("V10_s2_insp_fe", c1_base, c2_fe, c3_day),
        ("V11_s2_quad_dp", c1_base, c2_dp2, c3_day),
        ("V12_s2_plant_fe", c1_base, c2_pfe, c3_day),
        ("V13_s2_plant_fe_quad", c1_base, c2_pfe_q, c3_day),
        ("V14_s3_huber", c1_base, c2_pow, c3_hub),
        ("V15_s3_softl1", c1_base, c2_pow, c3_soft),
        ("V16_s3_trim3", c1_base, c2_pow, c3_trm),
        ("V17_s3_weekly", c1_base, c2_pow, c3_wk),
        ("V18_s3_biweekly", c1_base, c2_pow, c3_biw),
        ("V19_s3_fourier2", c1_base, c2_pow, c3_f2),
        ("V20_s3_common_fe", c1_base, c2_pow, c3_cfe),
        ("V21_joint_a", c1_lvl, c2_hub, c3_hub),
        ("V22_joint_b", c1_trm2, c2_quad, c3_wk),
        ("V23_joint_c", c1_rat, c2_fe, c3_biw),
        ("V24_joint_d", c1_ldid, c2_pfe, c3_f2),
        ("V25_joint_e", c1_nowb, c2_pfe_q, c3_cfe),
    ]
    out = {}
    for name, a1, a2, a3 in combos:
        m, f = assemble(a1, a2, a3)
        out[name] = {"vals": m, "figs": f}
    if not return_cartesian:
        return out
    s1_pool = [c1_base, c1_nowb, c1_trm2, c1_lvl, c1_rat, c1_ldid]
    s2_pool = [c2_pow, c2_hub, c2_soft, c2_quad, c2_fe, c2_pfe, c2_pfe_q, c2_dp2]
    s3_pool = [c3_day, c3_hub, c3_soft, c3_trm, c3_wk, c3_biw, c3_f2, c3_cfe]
    cart = [assemble(a1, a2, a3) for a1 in s1_pool for a2 in s2_pool for a3 in s3_pool]
    return out, cart


def build_spec():
    data = simulate_world(SEED)
    tc1, tc2, tc3 = true_components(data)
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_g, s1_p, f1_g = fit_s1_golden(data)
    c2_g, _, f2_g = fit_s2_golden(data)
    c3_g, _, f3_g = fit_s3_golden(data, s1_p)
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    s1_sc = fit_s1_shortcuts(data)
    s2_sc = fit_s2_shortcuts(data)
    s3_sc = fit_s3_shortcuts(data)

    c1_dir, f1_dir = s1_sc["direct"]
    c1_itt, f1_itt = s1_sc["itt_unscaled"]
    c1_ofs, f1_ofs = s1_sc["ofs_pooled_iv"]
    c1_ovr, f1_ovr = s1_sc["over"]

    c2_dir, f2_dir = s2_sc["direct"]
    c2_flt, f2_flt = s2_sc["flat_loss"]
    c2_ovr, f2_ovr = s2_sc["over"]

    c3_dir, f3_dir = s3_sc["direct"]
    c3_rig, f3_rig = s3_sc["pooled_dx"]
    c3_ofs, f3_ofs = s3_sc["ofs_unaligned_estate"]
    c3_ovr, f3_ovr = s3_sc["over"]

    variants = run_variant_battery(data)
    v_list = list(variants.values())

    lattice_keys = [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(c1_itt if l1 else c1_g, c2_flt if l2 else c2_g, c3_rig if l3 else c3_g)
        lattice_vals[lk] = v
        lattice_figs[lk] = f

    direct_vals, direct_figs = assemble(c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]

    ofs1_v, ofs1_f = assemble(c1_ofs, c2_g, c3_g)
    ofs2_v, ofs2_f = assemble(c1_g, c2_flt, c3_g)
    ofs3_v, ofs3_f = assemble(c1_g, c2_g, c3_ofs)

    over1_v, _ = assemble(c1_ovr, c2_g, c3_g)
    over2_v, _ = assemble(c1_g, c2_ovr, c3_g)
    over3_v, _ = assemble(c1_g, c2_g, c3_ovr)

    rr_cut_v, rr_cut_f = assemble(c1_dir, c2_ovr, c3_ovr)
    rr_cut2_v, rr_cut2_f = assemble(c1_itt, c2_ovr, c3_ovr)
    rr_gen_v, rr_gen_f = assemble(c1_ovr, c2_dir, c3_dir)

    def _blend(a):
        return assemble(
            {e: a * c1_g[e] + (1.0 - a) * c1_itt[e] for e in ESTATES},
            {e: a * c2_g[e] + (1.0 - a) * c2_flt[e] for e in ESTATES},
            {e: a * c3_g[e] + (1.0 - a) * c3_rig[e] for e in ESTATES},
        )

    rr_hdg_v, rr_hdg_f = _blend(0.35)
    rr_hdg50_v, rr_hdg50_f = _blend(0.50)
    rr_hdg20_v, rr_hdg20_f = _blend(0.20)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / f1_g, f2 / f2_g, f3 / f3_g]))

    print(f"=== ag_task6 Core Diagnostic (Seed {SEED}) ===")
    print(f"JURONG-W F_first={s1_p['JURONG-W']['f_first']:.1f}  compliance={s1_p['JURONG-W']['fs']:.3f}")
    print(f"{'Estate':11s} {'Truth':>6s} {'Gold':>6s} {'C1':>5s} {'-C2':>5s} {'C3':>5s} | {'Dir':>6s} {'Rig':>6s} {'OFS1':>6s} {'OFS2':>6s} {'OFS3':>6s}")
    for e in ESTATES:
        print(
            f"{e:11s} {truth_vals[e]:6.2f} {gold_vals[e]:6.2f} {c1_g[e]:5.2f} {-c2_g[e]:5.2f} {c3_g[e]:5.2f} | "
            f"{direct_vals[e]:6.2f} {rig_vals[e]:6.2f} {ofs1_v[e]:6.2f} {ofs2_v[e]:6.2f} {ofs3_v[e]:6.2f}"
        )
    print(f"Falsification (golden): F1={f1_g:.3f}pp ITT, F2={f2_g:.3f} centi-kWh/RT-hr, F3={f3_g:.1f} kWh/cycle")
    print(f"  direct   : {f_idx(f1_dir, f2_dir, f3_dir):6.2f}x  (F1={f1_dir:.2f}, F2={f2_dir:.2f}, F3={f3_dir:.1f})")
    print(f"  rigorous : {f_idx(f1_itt, f2_flt, f3_rig):6.2f}x  (F1={f1_itt:.2f}, F2={f2_flt:.2f}, F3={f3_rig:.1f})")
    print(f"  over_all : {f_idx(f1_ovr, f2_ovr, f3_ovr):6.2f}x  (F1={f1_ovr:.2f}, F2={f2_ovr:.2f}, F3={f3_ovr:.1f})")

    members_spec = {}
    for e in ESTATES:
        members_spec[e] = {
            "lines": list(TIER_LINES),
            "truth": truth_vals[e],
            "golden": gold_vals[e],
            "family": [v["vals"][e] for v in v_list],
            "routes": {"direct": direct_vals[e], "rigorous": rig_vals[e]},
        }

    stumps_spec = {
        "S1": {
            "axis": "who",
            "opens": "JURONG-W",
            "said_out_loud": (
                "Priority grant queue assignment Z suffers two-sided noncompliance and endogenous self-selection "
                "into valve installation D, requiring estate-specific 2SLS Wald IV across D1+D2+D3+D6."
            ),
            "steps_left": 4,
            "precedents": ["L22", "N03", "N13"],
            "sides": {"over": over1_v},
            "one_fact_shortcut": {
                "members": ofs1_v,
                "component": ofs1_f["C1_jurong_commodity_m"],
            },
        },
        "S2": {
            "axis": "what",
            "opens": "TUAS-STH",
            "said_out_loud": (
                "Full active valve dispatch drives loop differential pressure past the physical bypass-relief "
                "cracking threshold on legacy narrow-bore loops, degrading central chiller COP nonlinearly "
                "in D2+D4 while leaving low-pressure TUAS-STH penalty-free."
            ),
            "steps_left": 4,
            "precedents": ["L46", "N18", "N03"],
            "sides": {"over": over2_v},
            "one_fact_shortcut": {
                "members": ofs2_v,
                "component": ofs2_f["C2_highpress_bypass_m"],
            },
        },
        "S3": {
            "axis": "when",
            "opens": "TAMP-WAF",
            "said_out_loud": (
                "Tenant rooftop backup-DX electric subbills in D5 follow staggered 14-day billing cycles "
                "asynchronous with daily EMA 4-hour peak-window chilled-water curtailment, requiring exact "
                "date-aligned rebound estimation subtracted from central chiller feeder drop."
            ),
            "steps_left": 4,
            "precedents": ["L09", "N32", "L44"],
            "sides": {"over": over3_v},
            "one_fact_shortcut": {
                "members": ofs3_v,
                "component": ofs3_f["C3_tampines_peak_m"],
            },
        },
    }

    run_routes_spec = {
        "generous": rr_gen_v,
        "calibrated": {
            "none": (
                "No shipped file observes 2027 full-rollout estate commodity savings, 2027 full-dispatch "
                "plant bypass electricity draw, or 2027 EMA peak demand charges; forcing rests on F1 to F3."
            )
        },
        "hedge": rr_hdg_v,
        "hedge:50_50": rr_hdg50_v,
        "hedge:20_80": rr_hdg20_v,
        "cutoff": rr_cut_v,
        "cutoff:std_ovr": rr_cut2_v,
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d_rec = {
            "id": fid, "block": block, "sentence": sentence or fid,
            "golden": gold_figs[fid],
            "family": [v["figs"][fid] for v in v_list],
            "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
            "routes": {
                "rigorous": rig_figs[fid],
                "generous": rr_gen_f[fid],
                "hedge": rr_hdg_f[fid],
                "hedge:50_50": rr_hdg50_f[fid],
                "hedge:20_80": rr_hdg20_f[fid],
                "cutoff": rr_cut_f[fid],
                "cutoff:std_ovr": rr_cut2_f[fid],
            },
        }
        if ecf is not None:
            d_rec["ecf"] = ecf
        return d_rec

    figures_spec = [
        _nm("C1_jurong_commodity_m", "component"),
        _nm("C2_highpress_bypass_m", "component"),
        _nm("C3_tampines_peak_m", "component"),
    ]
    for e in ESTATES:
        figures_spec.append({"id": f"A_{e.replace('-', '_')}", "block": "ask", "member": e, "ecf": False})
    figures_spec.append(_nm("A_expansion_cohort_savings_m", "ask", "Ask2_expansion", ecf=False))
    figures_spec.append(_nm("A_pilot_cohort_savings_m", "ask", "Ask2_pilot", ecf=False))
    figures_spec.append(_nm("A_portfolio_net_savings_m", "ask", "Ask2_portfolio", ecf=True))

    spec = {
        "task": "ag_task6",
        "v4_hardened": True,
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lattice_vals,
        "falsification": {
            "check": (
                "Three native-unit 2026 falsification checks (zero 2027 target observed): "
                "F1 split-half reduced-form ITT RMSE (pp); "
                "F2 elevated-pressure (dp >= 2.8 bar) plant specific power RMSE (centi-kWh/RT-hr); "
                "F3 exact 14-day cycle tenant backup-DX subbill RMSE (kWh per 14-day cycle)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "direct": f_idx(f1_dir, f2_dir, f3_dir),
                "rigorous": f_idx(f1_itt, f2_flt, f3_rig),
                "cutoff": f_idx(f1_dir, f2_ovr, f3_ovr),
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
