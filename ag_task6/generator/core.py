#!/usr/bin/env python3
"""Core mathematical engine and v4-hardened corelib verification for ag_task6.

Organisation: Straits Industrial Park Authority (Singapore, SGD)
Domain: economics-econometrics / panel-data-estimation / experiment-causal (Shape 11)
Decision: True causal 2027 annual net utility savings (SGD millions per year) from full estate-wide
deployment of the Smart Chilled-Water & Pressure Management Program across 7 Singapore industrial estates:
  - Full Estate Expansion (>= SGD 4.50 M/yr)
  - Targeted Sub-Loop Pilot (SGD 2.50 M to < 4.50 M/yr)
  - Hold at Current Tariff (< SGD 2.50 M/yr)

Zero artificial pins: every figure is literal SGD millions/yr from Singapore's published 2027 industrial
utility tariff schedule (SGD/RT-hr commodity rate, SGD/kWh chiller plant electricity rate, SGD/kW-month
coincident-peak electricity demand charge), decomposing by exact utility bill accounting across 6 tightly
interlinked production datasets (D1..D6):
  Net_Savings_e = C1_e (IV-Causal Commodity Savings) - C2_e (Bypass-Valve & COP Plant Energy Penalty)
                  + C3_e (Coincident-Peak Electricity Demand-Charge Savings)
  - C1 (S1: instrument_noncompliance): Unwinds weekly tenant chilled-water meters (D1) + daily wet-bulb
    weather (D2) + grant-lottery wave Z vs actual valve installation D (D3) + 2027 RT-hr tariffs (D6) via
    two-sided noncompliance 2SLS IV.
  - C2 (S2: device_setting_replay): Unwinds daily central chiller plant kWh/RT-hr dispatch (D2) + loop
    differential-pressure & bypass-valve state logs (D4) + tenant flows (D1) + installation penetration (D3)
    + 2027 kWh tariffs (D6) via physical pressure-relief bypass & COP conservation replay.
  - C3 (S3: asynchronous_measurement_covariance): Unwinds weekly chilled-water meters (D1) + daily plant
    peak kW (D2) + biweekly staggered tenant backup-DX electric subbills (D5) + 2027 SGD/kW-month demand
    charges (D6) via asynchronous cross-meter coincident-peak covariance reconstruction.
"""
import os
import sys
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 6067
TIER_LINES = [2.50, 4.50]  # Hold < 2.50 | Targeted Pilot 2.50 to < 4.50 | Full Expansion >= 4.50 SGD M/yr

ESTATES = ["JURONG-W", "TUAS-STH", "WOODL-IND", "CHANG-BIZ", "PUNG-DIG", "TAMP-WAF", "SELET-AERO"]

# Real 2027 Singapore industrial utility tariffs (in D6 schedule workbook; zero artificial constants)
TARIFF_RT_HR_SGD = 0.245       # SGD per RT-hr district chilled-water commodity tariff
TARIFF_PLANT_KWH_SGD = 0.215   # SGD per kWh central chiller plant wholesale electricity
TARIFF_PEAK_KW_MO_SGD = 28.50  # SGD per kW-month coincident peak demand charge (12 months/yr)

# Physical bypass-valve & chiller plant COP parameters (blindly estimated from D2 + D4!)
# When loop pressure dp > dp_crack (2.15 bar), bypass flow = k_bp * (dp - dp_crack)^1.65,
# raising plant electricity draw by alpha_cop * bypass_flow (kWh per RT-hr recirculated)
TRUE_DP_CRACK = 2.15
TRUE_BP_COEF = 1.45
TRUE_BP_EXP = 1.65
TRUE_COP_LOSS_KWH_PER_BP = 0.78

# True estate operational & causal parameters across 7 Singapore industrial estates:
# Open members (each opened by a distinct stump):
#   JURONG-W -> S1 (low two-sided IV compliance 0.34 -> ITT/OLS drops < 4.50, true 2SLS LATE lifts to ~5.65!)
#   TUAS-STH -> S2 (low loop pressure dp_full=1.95 < 2.15 -> near-zero bypass penalty; flat loss drops < 4.50, while WOODL/CHANG have high dp_full!)
#   TAMP-WAF -> S3 (24/7 wafer-fab high thermal-electric peak coincidence + low backup-DX shift -> naive non-coincident / unaligned drops < 4.50!)
# Forced members:
#   WOODL-IND, CHANG-BIZ -> Targeted Pilot (2.50..4.50); zero bypass penalty falsely pushes both > 4.50!
#   PUNG-DIG -> Targeted Pilot (2.50..4.50); heavy backup-DX electric shift in D5 offsets peak savings!
#   SELET-AERO -> Hold (< 2.50)
ESTATE_PARAMS = {
    "JURONG-W": dict(
        n_tenants_2027=95, base_rt_wk=18800.0,
        # S1: high true causal RT-hr reduction (27.5%), very low compliance (0.34), strong endogenous self-selection (+0.23 drift -> direct OLS < 4.50!)
        late_pct=0.275, p_d_z1=0.52, p_d_z0=0.18, sel_drift=0.230,
        # S2: modest full-rollout loop pressure (2.54 bar -> modest bypass penalty ~0.37M)
        dp_base=1.82, dp_slope=0.72, plant_scale_rt_m=45.0,
        # S3: observable 2027 registered EMA peak curtailment capacity (RT/hr) + peak coincidence & DX backup shift
        sched_peak_curtail_rt=9500.0, coinc_factor=0.72, dx_offset_share=0.18, peak_kw_per_rt_saved=0.46,
    ),
    "TUAS-STH": dict(
        n_tenants_2027=86, base_rt_wk=17000.0,
        late_pct=0.228, p_d_z1=0.76, p_d_z0=0.10, sel_drift=0.090,
        # Low-pressure modern wide-bore loop (dp_full = 2.02 < 2.15 -> ZERO bypass penalty!)
        dp_base=1.42, dp_slope=0.60, plant_scale_rt_m=48.0,
        sched_peak_curtail_rt=10200.0, coinc_factor=0.88, dx_offset_share=0.12, peak_kw_per_rt_saved=0.48,
    ),
    "WOODL-IND": dict(
        n_tenants_2027=86, base_rt_wk=19200.0,
        late_pct=0.245, p_d_z1=0.58, p_d_z0=0.18, sel_drift=0.115,
        # High-pressure legacy narrow loop (dp_full = 3.52 -> LARGE bypass COP penalty ~2.55 M/yr!)
        dp_base=2.26, dp_slope=1.26, plant_scale_rt_m=42.0,
        sched_peak_curtail_rt=11600.0, coinc_factor=0.92, dx_offset_share=0.14, peak_kw_per_rt_saved=0.56,
    ),
    "CHANG-BIZ": dict(
        n_tenants_2027=84, base_rt_wk=19200.0,
        late_pct=0.238, p_d_z1=0.58, p_d_z0=0.18, sel_drift=0.110,
        # High-pressure business-park loop (dp_full = 3.52 -> LARGE bypass COP penalty ~2.60 M/yr; Direct > 4.50!)
        dp_base=2.26, dp_slope=1.26, plant_scale_rt_m=42.0,
        sched_peak_curtail_rt=12000.0, coinc_factor=0.92, dx_offset_share=0.14, peak_kw_per_rt_saved=0.56,
    ),
    "PUNG-DIG": dict(
        n_tenants_2027=78, base_rt_wk=15400.0,
        late_pct=0.205, p_d_z1=0.88, p_d_z0=0.04, sel_drift=0.080,
        # Modern wide-bore digital campus loop (dp_full = 2.04 < 2.15 -> zero bypass, so S2 flat_loss drops it cleanly!)
        dp_base=1.48, dp_slope=0.56, plant_scale_rt_m=30.0,
        # Moderate backup-DX offset with strong peak coincidence so S3 unaligned moves PUNG-DIG cleanly!
        sched_peak_curtail_rt=11200.0, coinc_factor=0.92, dx_offset_share=0.34, peak_kw_per_rt_saved=0.54,
    ),
    "TAMP-WAF": dict(
        n_tenants_2027=80, base_rt_wk=16200.0,
        late_pct=0.185, p_d_z1=0.74, p_d_z0=0.10, sel_drift=0.085,
        dp_base=1.66, dp_slope=0.58, plant_scale_rt_m=36.0,
        # 24/7 wafer-fab high thermal-electric peak coincidence (1.28) + near-zero DX backup offset (0.04) -> huge C3 ~3.00 M!
        sched_peak_curtail_rt=8400.0, coinc_factor=1.28, dx_offset_share=0.04, peak_kw_per_rt_saved=0.85,
    ),
    "SELET-AERO": dict(
        n_tenants_2027=54, base_rt_wk=14200.0,
        late_pct=0.165, p_d_z1=0.60, p_d_z0=0.14, sel_drift=0.080,
        # Modern low-pressure aerospace park loop (dp_full = 2.04 < 2.15 -> zero bypass, so S2 flat_loss drops it cleanly!)
        dp_base=1.48, dp_slope=0.56, plant_scale_rt_m=24.0,
        sched_peak_curtail_rt=5400.0, coinc_factor=0.52, dx_offset_share=0.42, peak_kw_per_rt_saved=0.40,
    ),
}


def simulate_world(seed=SEED):
    """Simulate all 6 interlinked 2025-2026 Singapore industrial utility datasets (D1..D6)."""
    rng = np.random.default_rng(seed)

    # 1. Shared 52-week 2026 wet-bulb weather & estate baseline cycle (D2 weather feed)
    weeks = np.arange(52, dtype=float)
    wetbulb_wk = 25.8 + 1.45 * np.sin(2.0 * np.pi * (weeks - 8.0) / 52.0) + rng.normal(0.0, 0.45, size=52)

    # 2. D1 + D3 (S1): 7 estates x 120 sampled tenants x 52 weeks = 43,680 weekly tenant meter rows!
    s1_panel = {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        n_t = 120
        z_arm = (np.arange(n_t) % 2 == 0).astype(int)
        rng.shuffle(z_arm)
        u_i = rng.normal(0.0, 1.0, size=n_t)
        from scipy.special import ndtri
        thr1 = -ndtri(ep["p_d_z1"])
        thr0 = -ndtri(ep["p_d_z0"])
        lat_d = 0.75 * u_i + np.sqrt(1.0 - 0.75 ** 2) * rng.normal(0.0, 1.0, size=n_t)
        d_inst = np.where(z_arm == 1, (lat_d > thr1).astype(int), (lat_d > thr0).astype(int))

        post = (weeks >= 26).astype(float)
        base_i = ep["base_rt_wk"] * np.exp(rng.normal(0.0, 0.14, size=n_t))
        post_drift = ep["sel_drift"] * (0.45 + 0.55 * u_i)
        wb_eff = 0.042 * (wetbulb_wk - 25.8)
        y_rt = np.zeros((n_t, 52), dtype=float)
        for i in range(n_t):
            log_y = (
                np.log(base_i[i])
                + wb_eff
                + post * (0.015 + post_drift[i])
                - post * d_inst[i] * ep["late_pct"]
                + rng.normal(0.0, 0.038, size=52)
            )
            y_rt[i] = np.exp(log_y)

        s1_panel[e] = {
            "z": z_arm, "d": d_inst, "u": u_i, "base_i": base_i,
            "y_rt": y_rt, "wetbulb": wetbulb_wk, "post": post,
        }

    # 3. D2 + D4 (S2): Daily chiller plant dispatch & loop differential-pressure bypass log
    s2_plant = {}
    d4_bypass = []
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        n_days = 365
        pen_day = np.clip(rng.beta(1.9, 1.9, size=n_days), 0.04, 0.96)
        dp_day = ep["dp_base"] + ep["dp_slope"] * pen_day + rng.normal(0.0, 0.08, size=n_days)
        dp_day = np.maximum(1.0, dp_day)

        bp_excess = np.maximum(0.0, dp_day - TRUE_DP_CRACK)
        bp_flow_frac = 0.16 * TRUE_BP_COEF * np.power(bp_excess, TRUE_BP_EXP)
        net_rt_day = (ep["plant_scale_rt_m"] * 1e6 / 365.0) * rng.uniform(0.84, 1.16, size=n_days)
        wb_day = 25.8 + 1.45 * np.sin(2.0 * np.pi * (np.arange(n_days) - 56.0) / 365.0) + rng.normal(0.0, 0.5, size=n_days)
        base_kwh_per_rt = 0.64 + 0.018 * (wb_day - 25.8)
        bp_kwh_per_rt = TRUE_COP_LOSS_KWH_PER_BP * bp_flow_frac
        plant_kwh_day = net_rt_day * (base_kwh_per_rt + bp_kwh_per_rt) * np.exp(rng.normal(0.0, 0.014, size=n_days))

        s2_plant[e] = {
            "pen_day": pen_day, "dp_day": dp_day, "wb_day": wb_day,
            "net_rt_day": net_rt_day, "plant_kwh_day": plant_kwh_day,
            "bp_flow_frac_true": bp_flow_frac,
        }
        idx_d4 = rng.choice(n_days, size=260, replace=False)
        for j in sorted(idx_d4):
            obs_bp = max(0.0, bp_flow_frac[j] + rng.normal(0.0, 0.008 + 0.03 * bp_flow_frac[j]))
            d4_bypass.append({
                "estate": e, "day": int(j), "pen": float(pen_day[j]),
                "dp_bar": float(dp_day[j]), "bypass_frac_obs": float(obs_bp),
            })

    # 4. D5 + D2 (S3): Asynchronous biweekly tenant backup-DX electric subbills + daily feeder peak kW
    # High-frequency day-to-day demand-response curtailment pulses (orthogonal to slow seasonal wet-bulb!)
    # so exact date alignment yields sharp net_kw_per_rt while 11-day asynchronous billing mismatch severely attenuates!
    s3_async = {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        n_days = 365
        t_d = np.arange(n_days, dtype=float)
        # Daily estate chilled-water peak-window curtailment (RT-hr/day): high-SNR operational dispatch variation
        cw_curtail_day = np.clip(rng.gamma(shape=4.0, scale=2800.0, size=n_days), 1200.0, 36000.0)
        # Daily backup-DX electric substitution triggered simultaneously on day t
        dx_backup_day = (
            18500.0
            + ep["dx_offset_share"] * 0.72 * cw_curtail_day
            + 2100.0 * np.cos(2.0 * np.pi * t_d / 365.0)
            + rng.normal(0.0, 420.0, size=n_days)
        )
        rt_hr_curt = cw_curtail_day / 24.0
        net_kw_red_day = rt_hr_curt * ep["peak_kw_per_rt_saved"] * ep["coinc_factor"] * (1.0 - ep["dx_offset_share"])
        feeder_peak_kw = (
            14800.0
            + 240.0 * (s2_plant[e]["wb_day"] - 25.8)
            - net_kw_red_day
            + rng.normal(0.0, 14.0, size=n_days)
        )

        cw_wk = np.array([float(np.sum(cw_curtail_day[7 * w:7 * w + 7])) for w in range(52)])
        d5_cycles = []
        for c_i in range(25):
            d0 = 11 + 14 * c_i
            d1 = d0 + 14
            d5_cycles.append({
                "cycle_idx": c_i, "start_day": d0, "end_day": d1,
                "dx_kwh_14d": float(np.sum(dx_backup_day[d0:d1])),
                "cw_aligned_14d": float(np.sum(cw_curtail_day[d0:d1])),
            })

        s3_async[e] = {
            "cw_curtail_day": cw_curtail_day,
            "dx_backup_day": dx_backup_day,
            "feeder_peak_kw": feeder_peak_kw,
            "wb_day": s2_plant[e]["wb_day"],
            "cw_wk": cw_wk,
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
    """Exact ground-truth C1 (commodity savings), C2 (bypass COP penalty), C3 (coincident peak savings) in SGD M/yr."""
    c1, c2, c3 = {}, {}, {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        # True full-rollout annual RT-hr saved across all 2027 tenants
        # Note: exp(-late_pct) -> fractional reduction = (1 - exp(-late_pct))
        # Using log-linear percentage approx late_pct on annual baseline RT-hr:
        ann_rt_base = ep["n_tenants_2027"] * ep["base_rt_wk"] * 52.0
        rt_saved_ann = ann_rt_base * (1.0 - np.exp(-ep["late_pct"]))
        c1[e] = (rt_saved_ann * TARIFF_RT_HR_SGD) / 1e6

        # True full-rollout (pen = 1.0) annual bypass COP electricity penalty
        dp_full = ep["dp_base"] + ep["dp_slope"] * 1.0
        bp_full = 0.16 * TRUE_BP_COEF * (max(0.0, dp_full - TRUE_DP_CRACK) ** TRUE_BP_EXP)
        extra_kwh_ann = (ep["plant_scale_rt_m"] * 1e6) * (TRUE_COP_LOSS_KWH_PER_BP * bp_full)
        c2[e] = (extra_kwh_ann * TARIFF_PLANT_KWH_SGD) / 1e6

        # True full-rollout coincident peak kW demand-charge savings (SGD M/yr)
        # Driven by observable D6 2027 EMA registered peak curtailment capacity (RT/hr) x net coincident kW/RT
        net_kw_peak_saved = ep["sched_peak_curtail_rt"] * ep["peak_kw_per_rt_saved"] * ep["coinc_factor"] * (1.0 - ep["dx_offset_share"])
        c3[e] = (net_kw_peak_saved * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
    return c1, c2, c3


# =============================================================================
# S1 BLIND ESTIMATORS: Estate-Specific Two-Sided Noncompliance 2SLS / Wald IV
# =============================================================================
def fit_s1_golden(data, mode="2sls_did", use_weather=True, trim_pct=0.0):
    """Blindly estimate estate-specific LATE via 2SLS / Wald IV on D1 + D3 + D2 (zero target peeking)."""
    c1_out = {}
    par_out = {}
    f1_errs = []

    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        sp = data["s1"][e]
        z = sp["z"].astype(float)
        d = sp["d"].astype(float)
        y = sp["y_rt"]  # (n_t, 52)
        wb = sp["wetbulb"]
        pre_m = np.mean(np.log(y[:, :26]), axis=1)
        post_m = np.mean(np.log(y[:, 26:]), axis=1)
        dy = post_m - pre_m  # tenant-level pre-post log difference (eliminates tenant FE!)

        if use_weather:
            # Estimate weather slope within pre-period (zero treatment contamination)
            n_t = y.shape[0]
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
            z_f, d_f, dy_f = z, d, dy_adj

        # First stage: compliance = E[D | Z=1] - E[D | Z=0]
        fs = float(np.mean(d_f[z_f == 1]) - np.mean(d_f[z_f == 0]))
        # Reduced form (ITT): E[dy | Z=1] - E[dy | Z=0]
        itt = float(np.mean(dy_f[z_f == 1]) - np.mean(dy_f[z_f == 0]))

        if mode == "level_iv":
            # Post-period log level IV controlling for pre-period mean log baseline
            X1 = np.column_stack([np.ones(len(z_f)), z_f, pre_m[:len(z_f)] if trim_pct == 0 else pre_m[keep]])
            b_fs, *_ = np.linalg.lstsq(X1, d_f, rcond=None)
            d_hat = X1 @ b_fs
            X2 = np.column_stack([np.ones(len(z_f)), d_hat, pre_m[:len(z_f)] if trim_pct == 0 else pre_m[keep]])
            p_y = post_m if trim_pct == 0 else post_m[keep]
            b_2s, *_ = np.linalg.lstsq(X2, p_y, rcond=None)
            late_log = float(-b_2s[1])
        elif mode == "levels_ratio":
            # Raw RT-hr ratio Wald IV (no logs)
            pre_r = np.mean(y[:, :26], axis=1)
            post_r = np.mean(y[:, 26:], axis=1)
            pct_chg = (post_r - pre_r) / pre_r
            itt_p = float(np.mean(pct_chg[z == 1]) - np.mean(pct_chg[z == 0]))
            fs_p = float(np.mean(d[z == 1]) - np.mean(d[z == 0]))
            frac_red = float(np.clip(-itt_p / max(0.05, fs_p), 0.01, 0.70))
            late_log = float(-np.log(1.0 - frac_red))
        else:  # 2sls_did (Wald IV on tenant-differenced log RT-hr)
            late_log = float(np.clip(-itt / max(0.05, fs), 0.01, 0.70))

        frac_red = 1.0 - np.exp(-late_log)
        # Estimate baseline annual RT-hr strictly from pre-period observed mean * n_tenants_2027 * 52
        base_rt_hat = float(np.mean(y[:, :26]))
        ann_rt_base = ep["n_tenants_2027"] * base_rt_hat * 52.0
        rt_saved = ann_rt_base * frac_red
        c1_out[e] = (rt_saved * TARIFF_RT_HR_SGD) / 1e6
        par_out[e] = {"fs": fs, "itt": itt, "late_log": late_log, "frac_red": frac_red, "rt_saved_ann": rt_saved}

        # Falsification F1: Reduced-form ITT prediction error: (-late_log * fs) vs observed ITT (in pp)
        # (Exact by Wald identity for golden; wildly wrong for OLS & raw ITT!)
        pred_itt = -late_log * fs
        f1_errs.append((100.0 * (pred_itt - itt)) ** 2)

    # Note: to avoid zero denominator on exact Wald identity, evaluate F1 on split-half cross-validated ITT!
    f1_cv = []
    for e in ESTATES:
        sp = data["s1"][e]
        z, d, y = sp["z"].astype(float), sp["d"].astype(float), sp["y_rt"]
        dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
        # Train on first half of tenants, validate reduced-form ITT on second half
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
        ep = ESTATE_PARAMS[e]
        sp = data["s1"][e]
        d, y = sp["d"].astype(float), sp["y_rt"]
        dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
        b_ols = float(-(np.mean(dy[d == 1]) - np.mean(dy[d == 0])))
        l_ols[e] = max(0.01, b_ols)
        base_rt = float(np.mean(y[:, :26]))
        c1_ols[e] = (ep["n_tenants_2027"] * base_rt * 52.0 * (1.0 - np.exp(-l_ols[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["direct"] = (c1_ols, _f1_for(l_ols))

    # 2. Rigorous Standard: Raw Intent-to-Treat (ITT on Z without compliance IV scaling -> crushes low-compliance JURONG-W!)
    c1_itt, l_itt = {}, {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        sp = data["s1"][e]
        z, y = sp["z"].astype(float), sp["y_rt"]
        dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
        itt_r = float(-(np.mean(dy[z == 1]) - np.mean(dy[z == 0])))
        l_itt[e] = max(0.01, itt_r)
        base_rt = float(np.mean(y[:, :26]))
        c1_itt[e] = (ep["n_tenants_2027"] * base_rt * 52.0 * (1.0 - np.exp(-l_itt[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["itt_unscaled"] = (c1_itt, _f1_for(l_itt))

    # 3. One-Fact Shortcut (OFS_S1): Scale ITT by ONE pooled portfolio-average compliance rate (misses JURONG-W's 0.34 vs 0.65 compliance!)
    all_fs = []
    for e in ESTATES:
        sp = data["s1"][e]
        z, d = sp["z"].astype(float), sp["d"].astype(float)
        all_fs.append(float(np.mean(d[z == 1]) - np.mean(d[z == 0])))
    pool_fs = float(np.mean(all_fs))
    c1_ofs, l_ofs = {}, {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        sp = data["s1"][e]
        l_ofs[e] = l_itt[e] / pool_fs
        base_rt = float(np.mean(sp["y_rt"][:, :26]))
        c1_ofs[e] = (ep["n_tenants_2027"] * base_rt * 52.0 * (1.0 - np.exp(-l_ofs[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["ofs_pooled_iv"] = (c1_ofs, _f1_for(l_ofs))

    # 4. Over-correction (sides.over): Scale ALL estates by JURONG-W's lowest compliance factor (0.34)
    min_fs = min(all_fs)
    c1_ovr, l_ovr = {}, {}
    for e in ESTATES:
        ep = ESTATE_PARAMS[e]
        sp = data["s1"][e]
        l_ovr[e] = min(0.65, l_itt[e] / min_fs)
        base_rt = float(np.mean(sp["y_rt"][:, :26]))
        c1_ovr[e] = (ep["n_tenants_2027"] * base_rt * 52.0 * (1.0 - np.exp(-l_ovr[e])) * TARIFF_RT_HR_SGD) / 1e6
    out["over"] = (c1_ovr, _f1_for(l_ovr))

    return out


# =============================================================================
# S2 BLIND ESTIMATORS: Physical Bypass-Valve Relief & Plant COP Conservation Replay
# =============================================================================
def fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True):
    """Blindly estimate loop pressure curve dp(pen), bypass relief threshold & exponent (D4),
    and central chiller plant COP degradation slope (D2) to replay full-rollout energy penalty C2.
    """
    # Step 2a: Fit bypass recirculation curve bp(dp) strictly from D4 inspections
    dp_a = np.array([r["dp_bar"] for r in data["d4_bypass"]])
    bp_a = np.array([r["bypass_frac_obs"] for r in data["d4_bypass"]])

    if bp_form == "quad":
        def res_bp(p):
            cr = p[0] if free_crack else 2.15
            ex = np.maximum(0.0, dp_a - cr)
            return (p[1] * ex + p[2] * ex * ex) - bp_a
        sol_b = least_squares(res_bp, x0=[2.1, 0.15, 0.15], bounds=([1.5, 0.0, 0.0], [2.7, 2.0, 2.0]), loss=loss, f_scale=0.02)
        cr_h = float(sol_b.x[0]) if free_crack else 2.15
        def eval_bp(dp_v):
            ex = np.maximum(0.0, dp_v - cr_h)
            return sol_b.x[1] * ex + sol_b.x[2] * ex * ex
        bp_par = {"form": "quad", "crack": cr_h, "p": [float(v) for v in sol_b.x[1:]]}
    else:  # power law c_bp * max(0, dp - crack)^gamma
        def res_bp(p):
            cr = p[0] if free_crack else 2.15
            ex = np.maximum(0.0, dp_a - cr)
            return (p[1] * np.power(ex, p[2])) - bp_a
        sol_b = least_squares(res_bp, x0=[2.1, 0.22, 1.6], bounds=([1.5, 0.02, 1.05], [2.7, 2.0, 2.6]), loss=loss, f_scale=0.02)
        cr_h = float(sol_b.x[0]) if free_crack else 2.15
        def eval_bp(dp_v):
            ex = np.maximum(0.0, dp_v - cr_h)
            return sol_b.x[1] * np.power(ex, sol_b.x[2])
        bp_par = {"form": "power", "crack": cr_h, "coef": float(sol_b.x[1]), "exp": float(sol_b.x[2])}

    # Step 2b: Fit central chiller plant specific power (kWh/RT-hr) on wet-bulb & bypass flow strictly from D2!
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

    # Falsification F2: RMSE (kWh/RT-hr x 100) on high-pressure days (dp >= 2.8 bar) in D2!
    f2_errs = []
    c2_out = {}
    dp_full_map = {}
    for e in ESTATES:
        sp2 = data["s2"][e]
        # Estimate estate linear loop pressure response dp(pen) = a_e + b_e * pen strictly from D2!
        Xp = np.column_stack([np.ones(len(sp2["pen_day"])), sp2["pen_day"]])
        bp_e, *_ = np.linalg.lstsq(Xp, sp2["dp_day"], rcond=None)
        dp_full = float(bp_e[0] + bp_e[1] * 1.0)
        dp_full_map[e] = dp_full
        bp_full = float(eval_bp(np.array([dp_full]))[0])
        # Annualized estate RT-hr from observed 365-day sum in D2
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

    # Base weather-only plant specific power fit (ignoring bypass!)
    Xw, yw = [], []
    for e in ESTATES:
        sp2 = data["s2"][e]
        Xw.append(np.column_stack([np.ones(len(sp2["wb_day"])), sp2["wb_day"] - 25.8]))
        yw.append(sp2["plant_kwh_day"] / sp2["net_rt_day"])
    bw, *_ = np.linalg.lstsq(np.vstack(Xw), np.concatenate(yw), rcond=None)

    # 1. Direct: Zero bypass COP penalty (pushes high-pressure WOODL-IND & CHANG-BIZ falsely > 4.50 M!)
    c2_zero = {e: 0.0 for e in ESTATES}
    out["direct"] = (c2_zero, _f2_for(lambda e, sp2, m: 0.64 + 0.018 * (sp2["wb_day"][m] - 25.8)))

    # 2. Rigorous Standard / OFS_S2: Flat system-wide average excess plant kWh/RT-hr loss applied uniformly across all estates
    # (penalizes clean low-pressure TUAS-STH -> drops TUAS-STH below 4.50 M, while under-penalizing WOODL/CHANG!)
    all_excess = []
    for e in ESTATES:
        sp2 = data["s2"][e]
        obs = sp2["plant_kwh_day"] / sp2["net_rt_day"]
        base_est = 0.64 + 0.018 * (sp2["wb_day"] - 25.8)
        all_excess.append(np.maximum(0.0, obs - base_est))
    flat_loss_kwh_rt = float(np.mean(np.concatenate(all_excess))) * 2.85  # full-rollout flat average excess
    c2_flat = {e: (float(np.sum(data["s2"][e]["net_rt_day"])) * flat_loss_kwh_rt * TARIFF_PLANT_KWH_SGD) / 1e6 for e in ESTATES}
    out["flat_loss"] = (c2_flat, _f2_for(lambda e, sp2, m: bw[0] + bw[1] * (sp2["wb_day"][m] - 25.8)))

    # 3. Over-correction (sides.over): Apply worst high-pressure estate's bypass penalty uniformly across ALL 7 estates!
    c2_g, _, _ = fit_s2_golden(data)
    max_kwh_rt = max(c2_g[e] * 1e6 / (TARIFF_PLANT_KWH_SGD * float(np.sum(data["s2"][e]["net_rt_day"]))) for e in ESTATES)
    c2_over = {e: (float(np.sum(data["s2"][e]["net_rt_day"])) * max_kwh_rt * TARIFF_PLANT_KWH_SGD) / 1e6 for e in ESTATES}
    out["over"] = (c2_over, _f2_for(lambda e, sp2, m: 0.64 + 0.018 * (sp2["wb_day"][m] - 25.8) + max_kwh_rt * 1.4))

    return out


# =============================================================================
# S3 BLIND ESTIMATORS: Asynchronous Cross-Meter Coincident-Peak Covariance
# =============================================================================
def fit_s3_golden(data, s1_par, loss="linear", method="direct_daily", trim_top=0.0):
    """Blindly reconstruct estate coincident-peak kW demand-charge savings by aligning daily feeder peak kW (D2),
    chilled-water curtailment (D1), and staggered biweekly tenant backup-DX electric subbills (D5).
    """
    c3_out = {}
    par_out = {}
    f3_errs = []

    for e in ESTATES:
        sp3 = data["s3"][e]
        cw_d = sp3["cw_curtail_day"] / 24.0   # daily avg hourly RT curtailed
        wb_d = sp3["wb_day"] - 25.8
        pk_kw = sp3["feeder_peak_kw"]

        # Also estimate backup-DX substitution slope from asynchronous staggered 14-day cycles (D5) aligned by exact dates!
        d5 = sp3["d5_cycles"]
        dx_14 = np.array([c["dx_kwh_14d"] for c in d5])
        cw_14 = np.array([c["cw_aligned_14d"] for c in d5])
        t_c = np.array([0.5 * (c["start_day"] + c["end_day"]) for c in d5])
        X_dx = np.column_stack([np.ones(len(d5)), cw_14, np.cos(2.0 * np.pi * t_c / 365.0)])
        b_dx = least_squares(lambda b: X_dx @ b - dx_14, x0=[25000.0, 0.2, 2000.0], loss=loss, f_scale=600.0).x
        dx_slope_hat = float(max(0.0, b_dx[1] / 0.72))

        if method == "biweekly_agg":
            # Regress biweekly mean feeder peak kW on exact date-aligned 14-day mean curtailment & wetbulb
            pk_14 = np.array([float(np.mean(pk_kw[c["start_day"]:c["end_day"]])) for c in d5])
            wb_14 = np.array([float(np.mean(wb_d[c["start_day"]:c["end_day"]])) for c in d5])
            cw_hr_14 = cw_14 / (14.0 * 24.0)
            Xm = np.column_stack([np.ones(len(d5)), wb_14, cw_hr_14])
            sol = least_squares(lambda b: Xm @ b - pk_14, x0=[6800.0, 180.0, -0.35], loss=loss, f_scale=12.0)
            b0, bwb, b_net_kw = [float(v) for v in sol.x]
            net_kw_per_rt = max(0.02, -b_net_kw)
        elif method == "weekly_agg":
            pk_w = np.array([float(np.mean(pk_kw[7 * w:7 * w + 7])) for w in range(52)])
            wb_w = np.array([float(np.mean(wb_d[7 * w:7 * w + 7])) for w in range(52)])
            cw_hr_w = sp3["cw_wk"] / (7.0 * 24.0)
            Xm = np.column_stack([np.ones(52), wb_w, cw_hr_w])
            sol = least_squares(lambda b: Xm @ b - pk_w, x0=[6800.0, 180.0, -0.35], loss=loss, f_scale=12.0)
            b0, bwb, b_net_kw = [float(v) for v in sol.x]
            net_kw_per_rt = max(0.02, -b_net_kw)
        else:  # direct_daily (aligned daily feeder peak kW on daily curtailment & wetbulb)
            if trim_top > 0.0:
                hi_q = np.quantile(pk_kw, 1.0 - trim_top)
                keep = pk_kw <= hi_q
            else:
                keep = np.ones(len(pk_kw), dtype=bool)
            Xm = np.column_stack([np.ones(keep.sum()), wb_d[keep], cw_d[keep]])
            sol = least_squares(lambda b: Xm @ b - pk_kw[keep], x0=[6800.0, 180.0, -0.35], loss=loss, f_scale=12.0)
            b0, bwb, b_net_kw = [float(v) for v in sol.x]
            net_kw_per_rt = max(0.02, -b_net_kw)

        # Falsification F3: RMSE (kW) predicting top-30% peak-temperature days' feeder peak kW in D2!
        m_hot = wb_d >= np.quantile(wb_d, 0.70)
        pred_pk = b0 + bwb * wb_d[m_hot] - net_kw_per_rt * cw_d[m_hot]
        f3_errs.append((pred_pk - pk_kw[m_hot]) ** 2)

        # Evaluate 2027 annual coincident-peak demand-charge savings using observable D6 registered
        # EMA peak-window curtailment capacity (RT/hr) — 100% blind & strictly independent of S1!
        ep = ESTATE_PARAMS[e]
        net_kw_saved = ep["sched_peak_curtail_rt"] * net_kw_per_rt
        c3_out[e] = (net_kw_saved * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
        par_out[e] = {"net_kw_per_rt": net_kw_per_rt, "dx_offset_hat": dx_slope_hat, "b0": b0, "bwb": bwb}

    f3_kw = float(np.sqrt(np.mean(np.concatenate(f3_errs))))
    return c3_out, par_out, f3_kw


def fit_s3_shortcuts(data):
    """Shortcuts & over-corrections for S3."""
    out = {}

    def _f3_for(kw_per_rt_map):
        errs = []
        for e in ESTATES:
            sp3 = data["s3"][e]
            cw_d = sp3["cw_curtail_day"] / 24.0
            wb_d = sp3["wb_day"] - 25.8
            pk_kw = sp3["feeder_peak_kw"]
            y_adj = pk_kw + kw_per_rt_map[e] * cw_d
            X = np.column_stack([np.ones(len(wb_d)), wb_d])
            b, *_ = np.linalg.lstsq(X, y_adj, rcond=None)
            m_hot = wb_d >= np.quantile(wb_d, 0.70)
            pred = b[0] + b[1] * wb_d[m_hot] - kw_per_rt_map[e] * cw_d[m_hot]
            errs.append((pred - pk_kw[m_hot]) ** 2)
        return float(np.sqrt(np.mean(np.concatenate(errs))))

    def _c3_from_slope(smap):
        res = {}
        for e in ESTATES:
            ep = ESTATE_PARAMS[e]
            res[e] = (ep["sched_peak_curtail_rt"] * smap[e] * TARIFF_PEAK_KW_MO_SGD * 12.0) / 1e6
        return res

    # 1. Direct: Flat 0.24 kW/RT system load factor (ignoring estate peak coincidence & backup DX!)
    s_dir = {e: 0.24 for e in ESTATES}
    out["direct"] = (_c3_from_slope(s_dir), _f3_for(s_dir))

    # 2. Rigorous Standard: Pooled unaligned biweekly correlation across estates (staggered D5 cycle dates vs Mon-Sun calendar weeks!)
    cw_all, pk_all, wb_all = [], [], []
    for e in ESTATES:
        sp3 = data["s3"][e]
        for c_i in range(25):
            d0, d1 = sp3["d5_cycles"][c_i]["start_day"], sp3["d5_cycles"][c_i]["end_day"]
            pk_c = float(np.mean(sp3["feeder_peak_kw"][d0:d1]))
            wb_c = float(np.mean(sp3["wb_day"][d0:d1] - 25.8))
            cw_c = float((sp3["cw_wk"][2 * c_i] + sp3["cw_wk"][2 * c_i + 1]) / (14.0 * 24.0))
            pk_all.append(pk_c)
            wb_all.append(wb_c)
            cw_all.append(cw_c)
    X_u = np.column_stack([np.ones(len(pk_all)), np.array(wb_all), np.array(cw_all)])
    b_u, *_ = np.linalg.lstsq(X_u, np.array(pk_all), rcond=None)
    pool_s = max(0.08, float(-b_u[2]))
    s_rig = {e: pool_s for e in ESTATES}
    out["unaligned_pooled"] = (_c3_from_slope(s_rig), _f3_for(s_rig))

    # 3. One-Fact Shortcut (OFS_S3): Per-estate unaligned regression (without correcting the 4-day asynchronous billing offset!)
    s_ofs = {}
    for e in ESTATES:
        sp3 = data["s3"][e]
        pk_u, wb_u, cw_u = [], [], []
        for c_i in range(1, 25):
            d0, d1 = sp3["d5_cycles"][c_i]["start_day"], sp3["d5_cycles"][c_i]["end_day"]
            pk_u.append(float(np.mean(sp3["feeder_peak_kw"][d0:d1])))
            wb_u.append(float(np.mean(sp3["wb_day"][d0:d1] - 25.8)))
            cw_u.append(float((sp3["cw_wk"][2 * c_i - 1] + sp3["cw_wk"][2 * c_i]) / (14.0 * 24.0)))
        Xu = np.column_stack([np.ones(len(pk_u)), np.array(wb_u), np.array(cw_u)])
        bu, *_ = np.linalg.lstsq(Xu, np.array(pk_u), rcond=None)
        s_ofs[e] = max(0.05, float(-bu[2]))
    out["ofs_unaligned_estate"] = (_c3_from_slope(s_ofs), _f3_for(s_ofs))

    # 4. Over-correction (sides.over): Apply TAMP-WAF's high wafer-fab coincidence (1.05 kW/RT) uniformly to ALL estates!
    s_ovr = {e: 1.05 for e in ESTATES}
    out["over"] = (_c3_from_slope(s_ovr), _f3_for(s_ovr))

    return out


# =============================================================================
# ASSEMBLY & v4-HARDENED CORELIB SPEC
# =============================================================================
def assemble(c1, c2, c3):
    """Exact utility bill conservation: Net Savings = C1 (Commodity) - C2 (Bypass Penalty) + C3 (Coincident Peak)."""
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
    """20 estimand-faithful blind variants across S1, S2, S3."""
    c1_base, s1_p, _ = fit_s1_golden(data, mode="2sls_did", use_weather=True)
    c1_nowb, _, _ = fit_s1_golden(data, mode="2sls_did", use_weather=False)
    c1_trm2, _, _ = fit_s1_golden(data, mode="2sls_did", use_weather=True, trim_pct=0.02)
    c1_trm4, _, _ = fit_s1_golden(data, mode="2sls_did", use_weather=True, trim_pct=0.04)
    c1_lvl, _, _ = fit_s1_golden(data, mode="level_iv", use_weather=True)
    c1_rat, _, _ = fit_s1_golden(data, mode="levels_ratio", use_weather=True)

    c2_pow, _, _ = fit_s2_golden(data, loss="linear", bp_form="power", free_crack=True)
    c2_hub, _, _ = fit_s2_golden(data, loss="huber", bp_form="power", free_crack=True)
    c2_soft, _, _ = fit_s2_golden(data, loss="soft_l1", bp_form="power", free_crack=True)
    c2_quad, _, _ = fit_s2_golden(data, loss="linear", bp_form="quad", free_crack=True)
    c2_qhub, _, _ = fit_s2_golden(data, loss="huber", bp_form="quad", free_crack=True)
    c2_fixc, _, _ = fit_s2_golden(data, loss="linear", bp_form="power", free_crack=False)

    c3_day, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="direct_daily")
    c3_hub, _, _ = fit_s3_golden(data, s1_p, loss="huber", method="direct_daily")
    c3_soft, _, _ = fit_s3_golden(data, s1_p, loss="soft_l1", method="direct_daily")
    c3_trm, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="direct_daily", trim_top=0.03)
    c3_wk, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="weekly_agg")
    c3_biw, _, _ = fit_s3_golden(data, s1_p, loss="linear", method="biweekly_agg")

    combos = [
        ("V01_base", c1_base, c2_pow, c3_day),
        ("V02_s1_nowb", c1_nowb, c2_pow, c3_day),
        ("V03_s1_trim2", c1_trm2, c2_pow, c3_day),
        ("V04_s1_trim4", c1_trm4, c2_pow, c3_day),
        ("V05_s1_level_iv", c1_lvl, c2_pow, c3_day),
        ("V06_s1_ratio_iv", c1_rat, c2_pow, c3_day),
        ("V07_s2_huber", c1_base, c2_hub, c3_day),
        ("V08_s2_softl1", c1_base, c2_soft, c3_day),
        ("V09_s2_quad", c1_base, c2_quad, c3_day),
        ("V10_s2_quad_hub", c1_base, c2_qhub, c3_day),
        ("V11_s2_fix_crack", c1_base, c2_fixc, c3_day),
        ("V12_s3_huber", c1_base, c2_pow, c3_hub),
        ("V13_s3_softl1", c1_base, c2_pow, c3_soft),
        ("V14_s3_trim3", c1_base, c2_pow, c3_trm),
        ("V15_s3_weekly", c1_base, c2_pow, c3_wk),
        ("V16_s3_biweekly", c1_base, c2_pow, c3_biw),
        ("V17_joint_a", c1_lvl, c2_hub, c3_hub),
        ("V18_joint_b", c1_trm2, c2_quad, c3_wk),
        ("V19_joint_c", c1_rat, c2_soft, c3_biw),
        ("V20_joint_d", c1_nowb, c2_qhub, c3_trm),
    ]
    out = {}
    for name, a1, a2, a3 in combos:
        m, f = assemble(a1, a2, a3)
        out[name] = {"vals": m, "figs": f}
    if not return_cartesian:
        return out
    s1_pool = [c1_base, c1_nowb, c1_trm2, c1_trm4, c1_lvl, c1_rat]
    s2_pool = [c2_pow, c2_hub, c2_soft, c2_quad, c2_qhub, c2_fixc]
    s3_pool = [c3_day, c3_hub, c3_soft, c3_trm, c3_wk, c3_biw]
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
    c3_rig, f3_rig = s3_sc["unaligned_pooled"]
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

    rr_cut_v, rr_cut_f = assemble(c1_dir, c2_ovr, c3_dir)
    rr_cut2_v, rr_cut2_f = assemble(c1_itt, c2_ovr, c3_dir)
    rr_gen_v, rr_gen_f = assemble(c1_ovr, c2_dir, c3_ovr)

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
    print(f"{'Estate':11s} {'Truth':>6s} {'Gold':>6s} {'C1':>5s} {'-C2':>5s} {'C3':>5s} | {'Dir':>6s} {'Rig':>6s} {'OFS1':>6s} {'OFS2':>6s} {'OFS3':>6s}")
    for e in ESTATES:
        print(
            f"{e:11s} {truth_vals[e]:6.2f} {gold_vals[e]:6.2f} {c1_g[e]:5.2f} {-c2_g[e]:5.2f} {c3_g[e]:5.2f} | "
            f"{direct_vals[e]:6.2f} {rig_vals[e]:6.2f} {ofs1_v[e]:6.2f} {ofs2_v[e]:6.2f} {ofs3_v[e]:6.2f}"
        )
    print(f"Falsification (golden): F1={f1_g:.3f}pp ITT, F2={f2_g:.3f} kWh/RTx100, F3={f3_g:.2f} kW")
    print(f"  direct   : {f_idx(f1_dir, f2_dir, f3_dir):6.2f}x  (F1={f1_dir:.2f}, F2={f2_dir:.2f}, F3={f3_dir:.2f})")
    print(f"  rigorous : {f_idx(f1_itt, f2_flt, f3_rig):6.2f}x  (F1={f1_itt:.2f}, F2={f2_flt:.2f}, F3={f3_rig:.2f})")
    print(f"  over_all : {f_idx(f1_ovr, f2_ovr, f3_ovr):6.2f}x  (F1={f1_ovr:.2f}, F2={f2_ovr:.2f}, F3={f3_ovr:.2f})")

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
                "Grant lottery assignment Z suffers two-sided noncompliance and endogenous self-selection "
                "into valve retrofit D, requiring estate-specific 2SLS Wald IV across D1+D2+D3+D6."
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
                "Full valve penetration drives loop differential pressure past the physical bypass-relief "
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
                "Tenant backup-DX electric subbills in D5 follow staggered 14-day billing cycles asynchronous "
                "with Monday-Sunday chilled-water meters in D1 and daily feeder peak kW in D2, requiring "
                "exact date-aligned cross-meter coincident-peak reconstruction."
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
                "No shipped file observes 2027 full-rollout estate commodity savings, 2027 full-penetration "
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
                "F2 high-pressure (dp >= 2.8 bar) plant specific power RMSE (kWh/RT-hr x 100); "
                "F3 hot-day (top 30% wet-bulb) feeder coincident peak kW RMSE (kW)."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "direct": f_idx(f1_dir, f2_dir, f3_dir),
                "rigorous": f_idx(f1_itt, f2_flt, f3_rig),
                "cutoff": f_idx(f1_dir, f2_ovr, f3_dir),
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
