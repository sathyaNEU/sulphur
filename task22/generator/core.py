#!/usr/bin/env python3
"""task22 architecture 8: Caledonian Grid Transmission Ltd Winter 2027/28 synchronous-condenser call-off conformation (seed 22801).

World: Caledonian Grid Transmission Ltd, a Scottish high-voltage transmission system operator serving
Scotland (Glasgow and Edinburgh, GBP, Value of Lost Load VoLL = GBP 17,000 / MWh = GBP 0.017M / MWh).
As-of date: 2027-05-10, immediately following the 4 April 2027 close of the four-year unified RIIO-ET2
regulatory archive (FY2023/24 through FY2026/27, 209 operating weeks starting Mon 3 April 2023 and
ending with the 53-week long operating year FY2026/27).

Under the Winter 2027/28 Condenser Call-Off Brief, each of the five consecutive four-week core winter
operating periods (P08_Nov through P12_Mar: 1 November 2027 to 19 March 2028, 140 calendar days including
Leap Day 29 February 2028) conforms three strictly disjoint operational reliability streams into Net
Expected Unserved Energy VoLL Exposure (GBP millions):
  Net_VoLL(p) = E1(p) + E2(p) - E3(p)
where:
  E1(p) (Step 1, hard, S1, 25 pts, customer_specific_response):
        Expected four-week HV transmission corridor thermal-overload VoLL exposure under the filed
        Winter 2027/28 corridor transfer plan across 420 Scottish 132/275/400 kV circuits. Exactly half
        (210) are net-importing demand corridors (bus_load > bus_gen, r_c > 0) and half (210) are
        net-exporting wind/renewable corridors (bus_load < bus_gen, r_c < 0) across every voltage tier.
        Historical corridor transfer shifts are balanced across periods, so unconditional period averages
        sit flat within ~1.5% and flow-blind regressions on shift or |shift| cancel to zero slope (|t| < 1.5)
        until sending-bus SCADA telemetry (bus_load - bus_gen)/rating is conformed and interacted with
        signed Winter 2027/28 transfer shifts.
  E2(p) (Step 2, hard, S2, 25 pts, calendar_grid_shift):
        Expected four-week weather- and operations-driven non-corridor N-1 forced-outage VoLL exposure.
        Historical forced outages across FY2023/24-FY2026/27 are archived strictly by 52/53-week operating
        week (op_year, op_week, 209 weeks) with no daily outage dates, while daily Scottish meteorology
        is calendar-dated. Every archived year sits -2 to -6 days earlier than FY2027/28 (mean -4.25 days)
        against fixed date-anchored Scottish winter grid regimes (pre-winter Triad/gale surge
        Nov 15-Dec 3, December pre-holiday switching freeze & Hogmanay lull Dec 4-Jan 6, post-Hogmanay
        industrial cold restart Jan 7-Jan 23, statutory deep-winter outage moratorium Jan 24-Feb 28/29,
        and March 1 statutory moratorium lift & equinox gales Mar 1-Mar 28), and the 53rd week of
        FY2026/27 snaps FY2027/28 forward by +6 days (+4.25 days ahead of the 4-year archive mean).
        Operating-week averages, operating-week FE weather+holiday regressions, single-year copies, and
        a crude +1-week shift all misalign Winter 2027/28; only daily calendar-date deconvolution recovers
        all five periods.
  E3(p) (Step 3, hard, S3, 25 pts, experiment_reaches_one_reader):
        Expected four-week net reliability relief (avoided VoLL exposure) from deploying Automated Line-
        Sectionalizing and Fast-Reclosing (ALS/FR) across 28 Bulk Supply Points (BSPs):
          E3(p) = Relief_BSP(p) - Delta_Loss_CoGen(p).
        The 2024-2025 planned soft-transfer pilot used a parallel bypass busbar that kept distribution bus
        voltage steady (sag < 0.05 pu), reaching Reader 1 (transmission BSP revenue meters) only and
        triggering zero embedded co-generator trips. During live unplanned winter faults across FY2023/24-
        FY2026/27, auto-reclose dead-time switching under high winter wind share (low synchronous inertia)
        pushes transient voltage sags past G59/G99 under-voltage relay settings (~0.50 pu retained voltage),
        tripping Reader 2 (196 DNO-connected industrial CHP/biomass co-generators) into multi-hour cold-
        purge restart outages that offset over half of gross BSP relief in high-wind peak periods P08,
        P10, and P12.

Decision Rule (Winter 2027/28 Condenser Call-Off Brief, profile = pairs):
  Exercise the contingency synchronous-condenser call-off option (GBP 12.00M fixed fee per four-week
  period) for every operating period p whose conformed Net_VoLL(p) >= GBP 12.00M; leave periods below
  GBP 12.00M uncontracted (GBP 0.00M). No single step dropped alone moves any period across GBP 12.00M
  (with >= 2x family spread room); every pair of hard steps dropped together flips the call onto distinct
  wrong schedules.
"""

import datetime as dt
import os
import sys
import time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, ndtr

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 22801
VOLL_M_PER_MWH = 0.017  # GBP 17,000 / MWh = GBP 0.017 million / MWh (Ofgem GB VoLL)
CALLOFF_FEE_M = 12.00   # GBP 12.00 million per four-week winter operating period

PERIODS = ["P08_Nov", "P09_Dec", "P10_Jan", "P11_Feb", "P12_Mar"]
PERIOD_W0 = [31, 35, 39, 43, 47]  # Operating weeks W31-34, W35-38, W39-42, W43-46, W47-50
NP = len(PERIODS)

# =============================================================================
# OPERATING CALENDAR: 52/53-week UK Utility Operating Years FY2023/24..FY2027/28
# (FY2026/27 is a 53-week long year closing 4 April 2027; FY2027/28 starts 5 April 2027)
# =============================================================================
HIST_FYS = [2023, 2024, 2025, 2026]  # 4 closed RIIO-ET2 regulatory years (209 operating weeks)
TARGET_FY = 2027


def build_operating_calendar():
    """Return {fy: (start_date, n_weeks)} from FY2023/24 (Mon 3 Apr 2023) through FY2027/28 (Mon 5 Apr 2027)."""
    starts = {}
    cur = dt.date(2023, 4, 3)  # Mon 3 Apr 2023
    for fy in range(2023, 2028):
        nw = 53 if fy == 2026 else 52
        starts[fy] = (cur, nw)
        cur = cur + dt.timedelta(days=7 * nw)
    return starts


def cal_doy(d):
    """Fixed calendar day-of-year in [0, 365): Jan 1 = 0, Feb 28 = 58, Feb 29 = 58.5, Mar 1 = 59, Dec 31 = 364."""
    if d.month == 2 and d.day == 29:
        return 58.5
    if d.month >= 3:
        return 59.0 + (d - dt.date(d.year, 3, 1)).days
    return float((d - dt.date(d.year, 1, 1)).days)


# =============================================================================
# STEP 1 (S1): Bidirectional Scottish HV Corridor Thermal-Overload VoLL Exposure
# (customer_specific_response, platform-proven 0/6 on task22 v7 L130)
# =============================================================================
S1_N_CORR = 420               # 210 net-importing demand corridors, 210 net-exporting wind corridors
S1_LOG_BASE = -0.90           # Uniform across all 5 periods (~GBP 5.3M/period baseline; unconditional means flat!)
S1_KAPPA = 4.65               # Signed physical thermal loading interaction r_c * delta
S1_SIGMA_LOG = 0.25           # Realistic corridor-period stochastic dispersion (CV ~ 25%)

# Winter 2027/28 signed corridor transfer shifts by period:
# P08_Nov, P10_Jan, P12_Mar: stressing shifts (r * delta > 0 -> E1 surges ~+1.5M to +2.3M above baseline!)
# P09_Dec, P11_Feb: relieving shifts (r * delta < 0 -> E1 drops ~-1.8M to -2.1M below baseline!)
# Every period has mean(delta_28) ~ 0 and mean(|delta_28|) ~ 0.10-0.18 across all 420 corridors!
S1_SHIFT28_IMP = np.array([+0.088, -0.180, +0.132, -0.175, +0.124])
S1_SHIFT28_EXP = -S1_SHIFT28_IMP


def s1_world(seed=SEED):
    rng = np.random.default_rng([seed, 1])
    n_c = S1_N_CORR
    length_km = rng.uniform(16.0, 94.0, size=n_c)
    age_yr = rng.uniform(4.0, 40.0, size=n_c)
    volt_kv = rng.choice([132, 275, 400], size=n_c, p=[0.30, 0.45, 0.25])
    r132 = rng.uniform(80.0, 145.0, n_c)
    r275 = rng.uniform(220.0, 360.0, n_c)
    r400 = rng.uniform(480.0, 740.0, n_c)
    rating_mw = np.where(volt_kv == 132, r132, np.where(volt_kv == 275, r275, r400))

    sign_c = np.concatenate([np.ones(n_c // 2), -np.ones(n_c // 2)])
    rng.shuffle(sign_c)
    mag_c = rng.uniform(0.32, 0.74, size=n_c)
    r_true = sign_c * mag_c

    base_mid = rating_mw * rng.uniform(0.55, 0.85, size=n_c)
    bus_load_base = np.maximum(base_mid + 0.5 * r_true * rating_mw, 0.15 * rating_mw)
    bus_gen_base = np.maximum(bus_load_base - r_true * rating_mw, 0.05 * rating_mw)
    r_true = (bus_load_base - bus_gen_base) / rating_mw

    # Weekly sending-bus SCADA telemetry across 4 winters x 20 winter weeks = 80 weeks -> 33,600 rows
    n_scada_wks = 80
    scada_load = bus_load_base[:, None] + rng.normal(0.0, 0.022 * rating_mw[:, None], size=(n_c, n_scada_wks))
    scada_gen = bus_gen_base[:, None] + rng.normal(0.0, 0.022 * rating_mw[:, None], size=(n_c, n_scada_wks))
    r_scada = np.mean((scada_load - scada_gen) / rating_mw[:, None], axis=1)

    n_fy = len(HIST_FYS)
    n_slot = n_fy * NP
    c_p = np.tile(np.arange(n_c), n_slot)
    fy_p = np.repeat(HIST_FYS, NP * n_c)
    per_p = np.tile(np.repeat(np.arange(NP), n_c), n_fy)
    len_p = length_km[c_p]
    age_p = age_yr[c_p] + (fy_p - 2026)
    v_p = volt_kv[c_p]
    r_p_true = r_true[c_p]
    r_p_obs = r_scada[c_p]

    hist_means = np.array([0.026, 0.024, 0.028, 0.025, 0.027])
    delta_p = rng.normal(hist_means[per_p], 0.088).clip(-0.19, 0.23)

    mu_log_p = (S1_LOG_BASE
                + 0.52 * np.log(len_p / 45.0)
                + 0.20 * (age_p / 20.0)
                + 0.16 * (v_p == 400).astype(float)
                + 0.42 * np.abs(r_p_true)
                + S1_KAPPA * (r_p_true * delta_p)
                + 0.55 * (delta_p ** 2))
    y_mwh_p = np.exp(rng.normal(mu_log_p, S1_SIGMA_LOG))

    c_28 = np.tile(np.arange(n_c), NP)
    per_28 = np.repeat(np.arange(NP), n_c)
    r_28_true = r_true[c_28]
    r_28_obs = r_scada[c_28]
    delta_28 = np.where(r_28_true > 0,
                        S1_SHIFT28_IMP[per_28] + rng.normal(0.0, 0.024, size=len(c_28)),
                        S1_SHIFT28_EXP[per_28] + rng.normal(0.0, 0.024, size=len(c_28)))
    age_28 = age_yr[c_28] + 1.0
    mu_log_28 = (S1_LOG_BASE
                 + 0.52 * np.log(length_km[c_28] / 45.0)
                 + 0.20 * (age_28 / 20.0)
                 + 0.16 * (volt_kv[c_28] == 400).astype(float)
                 + 0.42 * np.abs(r_28_true)
                 + S1_KAPPA * (r_28_true * delta_28)
                 + 0.55 * (delta_28 ** 2))
    exp_mwh_28 = np.exp(mu_log_28 + 0.5 * S1_SIGMA_LOG ** 2)
    truth_gbp = np.array([np.sum(exp_mwh_28[per_28 == pi]) * VOLL_M_PER_MWH for pi in range(NP)])

    return {
        "n_c": n_c, "length_km": length_km, "age_yr": age_yr, "volt_kv": volt_kv, "rating_mw": rating_mw,
        "r_true": r_true, "r_scada": r_scada,
        "c_p": c_p, "fy_p": fy_p, "per_p": per_p, "len_p": len_p, "age_p": age_p, "v_p": v_p,
        "r_p": r_p_obs, "delta_p": delta_p, "y_mwh_p": y_mwh_p,
        "c_28": c_28, "per_28": per_28, "age_28": age_28, "r_28": r_28_obs, "delta_28": delta_28,
        "truth": truth_gbp,
    }


def s1_fit(w, model="log_ols", feature="r_x_delta", start_fy=2023, fy_fe=False,
           per_slope=False, quad_delta=True):
    """Golden and 14 defensible SCADA-conformed signed corridor thermal-overload estimators (GBP M)."""
    mask = w["fy_p"] >= start_fy
    pp = w["per_p"][mask]
    lp = np.log(w["len_p"][mask] / 45.0)
    ap = w["age_p"][mask] / 20.0
    v275 = (w["v_p"][mask] == 275).astype(float)
    v400 = (w["v_p"][mask] == 400).astype(float)
    rp = w["r_p"][mask]
    dp = w["delta_p"][mask]
    yp = w["y_mwh_p"][mask]

    p28 = w["per_28"]
    l28 = np.log(w["length_km"][w["c_28"]] / 45.0)
    a28 = w["age_28"] / 20.0
    v275_28 = (w["volt_kv"][w["c_28"]] == 275).astype(float)
    v400_28 = (w["volt_kv"][w["c_28"]] == 400).astype(float)
    r28 = w["r_28"]
    d28 = w["delta_28"]

    fys = sorted(set(w["fy_p"][mask]))

    def _build_X(p_v, l_v, a_v, v1_v, v2_v, r_v, d_v, fy_v=None):
        cols = [np.eye(NP)[p_v], l_v[:, None], a_v[:, None], v1_v[:, None], v2_v[:, None], np.abs(r_v)[:, None]]
        if feature == "r_x_delta":
            if per_slope:
                for pi in range(NP):
                    cols.append(((p_v == pi).astype(float) * r_v * d_v)[:, None])
            else:
                cols.append((r_v * d_v)[:, None])
            cols.append(d_v[:, None])
        elif feature == "u_sq":
            u_v = r_v + d_v
            cols.append((u_v ** 2 - r_v ** 2)[:, None])
            cols.append((r_v ** 2)[:, None])
        elif feature == "regime_sign":
            imp = (r_v > 0).astype(float)
            cols.append((imp * d_v)[:, None])
            cols.append(((1.0 - imp) * d_v)[:, None])
            cols.append((r_v * d_v)[:, None])
        elif feature == "abs_u_diff":
            u_v = r_v + d_v
            cols.append((np.abs(u_v) - np.abs(r_v))[:, None])
            cols.append((r_v * d_v)[:, None])
        if quad_delta:
            cols.append((d_v ** 2)[:, None])
        if fy_fe:
            for fy in fys[1:]:
                if fy_v is None:
                    cols.append(np.full((len(p_v), 1), 1.0 if fy == fys[-1] else 0.0))
                else:
                    cols.append((fy_v == fy).astype(float)[:, None])
        return np.hstack(cols)

    Xp = _build_X(pp, lp, ap, v275, v400, rp, dp, w["fy_p"][mask])
    Xc = _build_X(p28, l28, a28, v275_28, v400_28, r28, d28, None)

    if model == "log_ols":
        b = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
        smear = np.mean(np.exp(np.log(yp) - Xp @ b))
        pred = np.exp(Xc @ b) * smear
    elif model == "log_wls":
        wt = w["len_p"][mask]
        sw = np.sqrt(wt)
        b = np.linalg.lstsq(Xp * sw[:, None], np.log(yp) * sw, rcond=None)[0]
        smear = np.average(np.exp(np.log(yp) - Xp @ b), weights=wt)
        pred = np.exp(Xc @ b) * smear
    elif model == "huber":
        ly = np.log(yp)
        b0 = np.linalg.lstsq(Xp, ly, rcond=None)[0]
        dh = 0.5
        def h_obj(b):
            r = ly - Xp @ b
            ar = np.abs(r)
            loss = np.where(ar <= dh, 0.5 * r ** 2, dh * (ar - 0.5 * dh))
            grad = -Xp.T @ np.where(ar <= dh, r, dh * np.sign(r))
            return np.sum(loss), grad
        b = minimize(h_obj, b0, jac=True, method="L-BFGS-B").x
        smear = np.mean(np.exp(ly - Xp @ b))
        pred = np.exp(Xc @ b) * smear
    elif model == "ridge":
        ly = np.log(yp)
        P = Xp.shape[1]
        reg = np.eye(P) * 1.2
        reg[:NP, :NP] = 0.0
        b = np.linalg.solve(Xp.T @ Xp + reg, Xp.T @ ly)
        smear = np.mean(np.exp(ly - Xp @ b))
        pred = np.exp(Xc @ b) * smear
    elif model == "gamma_glm":
        b0 = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
        def g_obj(b):
            eta = np.clip(Xp @ b, -10.0, 10.0)
            mu = np.exp(eta)
            val = np.sum(yp / mu + eta) + 1e-4 * np.sum(b[NP:] ** 2)
            grad = Xp.T @ (1.0 - yp / mu)
            grad[NP:] += 2e-4 * b[NP:]
            return val, grad
        b = minimize(g_obj, b0, jac=True, method="L-BFGS-B").x
        pred = np.exp(Xc @ b)
    elif model == "poisson_glm":
        b0 = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
        def p_obj(b):
            eta = np.clip(Xp @ b, -10.0, 10.0)
            mu = np.exp(eta)
            val = np.sum(mu - yp * eta) + 1e-4 * np.sum(b[NP:] ** 2)
            grad = Xp.T @ (mu - yp)
            grad[NP:] += 2e-4 * b[NP:]
            return val, grad
        b = minimize(p_obj, b0, jac=True, method="L-BFGS-B").x
        pred = np.exp(Xc @ b)
    else:
        raise ValueError(model)

    return np.array([np.sum(pred[p28 == pi]) * VOLL_M_PER_MWH for pi in range(NP)])


def s1_routes(w):
    """Step 1 wrong routes including exact task22 v7 Run 1 L130 flow-blind Gamma/OLS on |shift|."""
    pp, lp, ap = w["per_p"], np.log(w["len_p"] / 45.0), w["age_p"] / 20.0
    v275, v400 = (w["v_p"] == 275).astype(float), (w["v_p"] == 400).astype(float)
    dp, yp = w["delta_p"], w["y_mwh_p"]
    p28 = w["per_28"]
    l28 = np.log(w["length_km"][w["c_28"]] / 45.0)
    a28 = w["age_28"] / 20.0
    v275_28 = (w["volt_kv"][w["c_28"]] == 275).astype(float)
    v400_28 = (w["volt_kv"][w["c_28"]] == 400).astype(float)
    d28 = w["delta_28"]

    direct = np.array([np.sum(yp[pp == pi]) / len(HIST_FYS) * VOLL_M_PER_MWH for pi in range(NP)])

    fys = sorted(set(w["fy_p"]))
    fy_d_p = np.column_stack([(w["fy_p"] == fy).astype(float) for fy in fys[1:]])
    fy_d_28 = np.zeros((len(p28), len(fys) - 1))
    fy_d_28[:, -1] = 1.0
    Xp_rig = np.hstack([np.eye(NP)[pp], lp[:, None], ap[:, None], v275[:, None], v400[:, None],
                        np.abs(dp)[:, None], dp[:, None], (dp ** 2)[:, None], fy_d_p])
    Xc_rig = np.hstack([np.eye(NP)[p28], l28[:, None], a28[:, None], v275_28[:, None], v400_28[:, None],
                        np.abs(d28)[:, None], d28[:, None], (d28 ** 2)[:, None], fy_d_28])
    b_rig = np.linalg.lstsq(Xp_rig, np.log(yp), rcond=None)[0]
    sm_rig = np.mean(np.exp(np.log(yp) - Xp_rig @ b_rig))
    pred_rig = np.exp(Xc_rig @ b_rig) * sm_rig
    rigorous = np.array([np.sum(pred_rig[p28 == pi]) * VOLL_M_PER_MWH for pi in range(NP)])

    imp_proxy_p = (w["v_p"] < 400).astype(float)
    Xp_1f = np.hstack([np.eye(NP)[pp], lp[:, None], ap[:, None], v275[:, None], v400[:, None],
                       (imp_proxy_p * dp)[:, None], ((1.0 - imp_proxy_p) * dp)[:, None]])
    b_1f = np.linalg.lstsq(Xp_1f, np.log(yp), rcond=None)[0]
    sm_1f = np.mean(np.exp(np.log(yp) - Xp_1f @ b_1f))
    imp_proxy_28 = (w["volt_kv"][w["c_28"]] < 400).astype(float)
    Xc_1f = np.hstack([np.eye(NP)[p28], l28[:, None], a28[:, None], v275_28[:, None], v400_28[:, None],
                       (imp_proxy_28 * d28)[:, None], ((1.0 - imp_proxy_28) * d28)[:, None]])
    pred_1f = np.exp(Xc_1f @ b_1f) * sm_1f
    onefact = np.array([np.sum(pred_1f[p28 == pi]) * VOLL_M_PER_MWH for pi in range(NP)])

    m_imp = w["r_p"] > 0
    Xp_imp = np.hstack([np.eye(NP)[pp[m_imp]], lp[m_imp][:, None], ap[m_imp][:, None],
                        v275[m_imp][:, None], v400[m_imp][:, None],
                        np.abs(w["r_p"][m_imp])[:, None], (w["r_p"][m_imp] * dp[m_imp])[:, None]])
    b_imp = np.linalg.lstsq(Xp_imp, np.log(yp[m_imp]), rcond=None)[0]
    sm_imp = np.mean(np.exp(np.log(yp[m_imp]) - Xp_imp @ b_imp))
    b_over = b_imp.copy()
    b_over[-1] *= 1.40
    Xc_over = np.hstack([np.eye(NP)[p28], l28[:, None], a28[:, None], v275_28[:, None], v400_28[:, None],
                         np.abs(w["r_28"])[:, None], (np.abs(w["r_28"]) * np.abs(d28))[:, None]])
    pred_over = np.exp(Xc_over @ b_over) * sm_imp
    over = np.array([np.sum(pred_over[p28 == pi]) * VOLL_M_PER_MWH for pi in range(NP)])

    Xc_zero = np.hstack([np.eye(NP)[p28], l28[:, None], a28[:, None], v275_28[:, None], v400_28[:, None],
                         np.zeros((len(p28), 3)), fy_d_28])
    base_c = np.exp(Xc_zero @ b_rig) * sm_rig
    cutoffs = {}
    for thr in (0.10, 0.14, 0.18):
        mult = np.where(np.abs(d28) > thr, 1.22, 1.0)
        cutoffs[f"{int(thr*100)}pct"] = np.array([np.sum((base_c * mult)[p28 == pi]) * VOLL_M_PER_MWH for pi in range(NP)])

    hedge = direct.copy()
    generous = over.copy()

    return {
        "direct": direct, "rigorous": rigorous, "onefact": onefact, "over": over,
        "cutoff": cutoffs["14pct"], "cutoff_10pct": cutoffs["10pct"], "cutoff_18pct": cutoffs["18pct"],
        "hedge": hedge, "generous": generous,
    }


def s1_falsification(w):
    """Historical out-of-time check (fit FY22/23-FY24/25, score held-out FY25/26-FY26/27 |delta| >= 0.10)."""
    tr = w["fy_p"] <= 2024
    te = (w["fy_p"] >= 2025) & (np.abs(w["delta_p"]) >= 0.10)

    def _X(mask, include_r):
        cols = [np.eye(NP)[w["per_p"][mask]],
                np.log(w["len_p"][mask] / 45.0)[:, None],
                (w["age_p"][mask] / 20.0)[:, None],
                (w["v_p"][mask] == 275).astype(float)[:, None],
                (w["v_p"][mask] == 400).astype(float)[:, None]]
        if include_r:
            cols.append(np.abs(w["r_p"][mask])[:, None])
            cols.append((w["r_p"][mask] * w["delta_p"][mask])[:, None])
        cols.append(w["delta_p"][mask][:, None])
        cols.append((w["delta_p"][mask] ** 2)[:, None])
        return np.hstack(cols)

    Xg_tr, Xg_te = _X(tr, True), _X(te, True)
    bg = np.linalg.lstsq(Xg_tr, np.log(w["y_mwh_p"][tr]), rcond=None)[0]
    pred_g = Xg_te @ bg

    Xr_tr, Xr_te = _X(tr, False), _X(te, False)
    br = np.linalg.lstsq(Xr_tr, np.log(w["y_mwh_p"][tr]), rcond=None)[0]
    pred_r = Xr_te @ br

    pos = te & (w["r_p"] * w["delta_p"] > 0.06)
    neg = te & (w["r_p"] * w["delta_p"] < -0.06)
    pos_te = (w["r_p"][te] * w["delta_p"][te]) > 0.06
    neg_te = (w["r_p"][te] * w["delta_p"][te]) < -0.06

    obs_gap = float(np.mean(np.log(w["y_mwh_p"][pos])) - np.mean(np.log(w["y_mwh_p"][neg])))
    gold_gap = float(np.mean(pred_g[pos_te]) - np.mean(pred_g[neg_te]))
    rig_gap = float(np.mean(pred_r[pos_te]) - np.mean(pred_r[neg_te]))

    Xa = _X(np.ones(len(w["y_mwh_p"]), dtype=bool), False)
    ba = np.linalg.lstsq(Xa, np.log(w["y_mwh_p"]), rcond=None)[0]
    res = np.log(w["y_mwh_p"]) - Xa @ ba
    s2 = np.sum(res ** 2) / (len(res) - Xa.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(Xa.T @ Xa)))
    delta_t = float(ba[-2] / se[-2])
    return {"obs_gap": obs_gap, "golden_gap": gold_gap, "rigorous_gap": rig_gap, "pooled_delta_t": delta_t}


# =============================================================================
# STEP 2 (S2): 52/53-Week Operating-Week Archive vs Date-Anchored Daily Winter Kernel
# (calendar_grid_shift: 0 live builds anywhere, pure nonparametric daily deconvolution)
# =============================================================================
S2_BANDS = ["Highland_West", "Clyde_Forth", "Grampian_North", "Borders_South"]
S2_BAND_SHARES = np.array([0.33, 0.28, 0.22, 0.17])
S2_BETA_FROST = 0.55
S2_BETA_GUST = 0.095
S2_WEEKLY_BAND_CV = 0.090  # ~9.0% per band-week -> ~4.5% Scotland-wide weekly CV


def _s2_smooth_step(x, c, w=2.3):
    return 1.0 / (1.0 + np.exp(-(x - c) / w))


def _s2_true_cal_mwh_per_day(d):
    """Smooth calendar-date-anchored Scottish non-corridor N-1 forced-outage intensity (MWh/day before weather).
    Anchored strictly to fixed UK/Scottish calendar dates (smooth 2.3-day transitions, NOT synchronized with
    1-day bank holiday counts so adding n_holidays_in_week to an op_week FE regression cannot proxy for it!):
      Smooth winter background + three fixed-calendar operational regimes:
      Nov 15 - Dec 05 (u in [-47, -27]): Late-autumn Triad & gale surge (+29.5 MWh/day)
      Dec 06 - Jan 07 (u in [-26,  +6]): Pre-holiday switching freeze & Hogmanay lull (smooth base)
      Jan 08 - Jan 23 (u in [ +7, +22]): Post-Hogmanay industrial cold-restart surge (+18.5 MWh/day)
      Jan 24 - Feb 28 (u in [+23, +58]): Deep-winter statutory transmission outage moratorium (smooth base)
      Mar 01 - Mar 28 (u in [+59, +86]): March 1 statutory outage moratorium lift & equinox gales (+15.5 MWh/day)
    """
    t = cal_doy(d)
    u = t - 365.0 if t > 200 else t
    # Smooth winter meteorological-load floor (higher in mid-winter Jan/Feb, lower in summer)
    ang = 2.0 * np.pi * (t - 25.0) / 365.0
    v = 2.2 + 2.2 * np.maximum(0.0, np.cos(ang))
    v += 29.5 * _s2_smooth_step(u, -47.5, 2.3) * (1.0 - _s2_smooth_step(u, -26.7, 2.3))  # Nov 15 - Dec 05
    v += 18.5 * _s2_smooth_step(u, 6.5, 2.3) * (1.0 - _s2_smooth_step(u, 22.5, 2.3))     # Jan 08 - Jan 23
    v += 15.5 * _s2_smooth_step(u, 58.5, 2.3) * (1.0 - _s2_smooth_step(u, 86.5, 2.3))    # Mar 01 - Mar 28
    return v


def _s2_normal_met(d):
    """30-year Met Office daily climate normal (frost_dd, wind_gust_kt) anchored to calendar date."""
    u = cal_doy(d)
    ang = 2.0 * np.pi * (u - 15.0) / 365.0
    frost = max(0.0, 4.5 * np.cos(ang) + 2.0)
    gust = 22.0 + 6.5 * np.cos(ang + 0.20)
    return frost, gust


def _s2_is_uk_scot_holiday(d):
    """Official Scottish statutory winter bank holidays (Nov 30, Dec 25, Dec 26, Jan 1, Jan 2)."""
    return (d.month, d.day) in {(11, 30), (12, 25), (12, 26), (1, 1), (1, 2)}


def s2_world(seed=SEED):
    rng = np.random.default_rng([seed, 2])
    cal = build_operating_calendar()
    d_first = cal[HIST_FYS[0]][0]
    d_last = cal[TARGET_FY][0] + dt.timedelta(days=52 * 7 - 1)
    all_dates = [d_first + dt.timedelta(days=i) for i in range((d_last - d_first).days + 1)]
    d_idx = {d: i for i, d in enumerate(all_dates)}
    n_d = len(all_dates)

    frost_n = np.array([_s2_normal_met(d)[0] for d in all_dates])
    gust_n = np.array([_s2_normal_met(d)[1] for d in all_dates])
    ef, eg = np.zeros(n_d), np.zeros(n_d)
    for i in range(1, n_d):
        ef[i] = 0.65 * ef[i - 1] + rng.normal(0.0, 1.75)
        eg[i] = 0.55 * eg[i - 1] + rng.normal(0.0, 4.80)
    frost_obs = np.clip(frost_n + ef, 0.0, 18.0)
    gust_obs = np.clip(gust_n + eg, 8.0, 65.0)

    hist_weeks = []
    for fy in HIST_FYS:
        st, nw = cal[fy]
        for w in range(1, nw + 1):
            ds = [st + dt.timedelta(days=7 * (w - 1) + i) for i in range(7)]
            idxs = [d_idx[d] for d in ds]
            mu_sys = sum(_s2_true_cal_mwh_per_day(d) + S2_BETA_FROST * frost_obs[i] + S2_BETA_GUST * gust_obs[i]
                         for d, i in zip(ds, idxs))
            band_y = np.zeros(len(S2_BANDS))
            for bi, sh in enumerate(S2_BAND_SHARES):
                mu_b = mu_sys * sh
                band_y[bi] = max(0.2, mu_b * rng.lognormal(0.0, S2_WEEKLY_BAND_CV) * np.exp(-0.5 * S2_WEEKLY_BAND_CV ** 2))
            y_sys = float(np.sum(band_y))
            hist_weeks.append({
                "fy": fy, "w": w, "dates": ds,
                "frost_w": float(sum(frost_obs[i] for i in idxs)),
                "gust_w": float(sum(gust_obs[i] for i in idxs)),
                "hol_w": float(sum(1 for d in ds if _s2_is_uk_scot_holiday(d))),
                "mu_sys": float(mu_sys),
                "y_sys": y_sys,
                "band_y": band_y,
            })

    st27, _ = cal[TARGET_FY]
    target_blocks = []
    truth_gbp = np.zeros(NP)
    for pi, w0 in enumerate(PERIOD_W0):
        ds = [st27 + dt.timedelta(days=7 * (w0 - 1) + i) for i in range(28)]
        fb = float(sum(_s2_normal_met(d)[0] for d in ds))
        gb = float(sum(_s2_normal_met(d)[1] for d in ds))
        hb = float(sum(1 for d in ds if _s2_is_uk_scot_holiday(d)))
        mu_mwh = sum(_s2_true_cal_mwh_per_day(d) + S2_BETA_FROST * _s2_normal_met(d)[0] + S2_BETA_GUST * _s2_normal_met(d)[1]
                     for d in ds)
        truth_gbp[pi] = mu_mwh * VOLL_M_PER_MWH
        target_blocks.append({"dates": ds, "w0": w0, "frost": fb, "gust": gb, "hol": hb})

    return {
        "cal": cal, "hist_weeks": hist_weeks, "target_blocks": target_blocks,
        "frost_obs": frost_obs, "gust_obs": gust_obs, "d_idx": d_idx,
        "truth": truth_gbp,
    }


def _cardinal_b3(x):
    """Exact cardinal cubic B-spline centered at 0, supported on [-2, 2], summing identically to 1."""
    ax = np.abs(x)
    out = np.zeros_like(ax, dtype=float)
    m1 = ax < 1.0
    m2 = (ax >= 1.0) & (ax < 2.0)
    out[m1] = (2.0 / 3.0) - ax[m1] ** 2 + 0.5 * (ax[m1] ** 3)
    out[m2] = ((2.0 - ax[m2]) ** 3) / 6.0
    return out


def _s2_day_basis(d, basis="fourier", K=16):
    """Nonparametric periodic daily calendar-date basis on cal_doy(d) (ZERO hardcoded breakpoints!)."""
    u = cal_doy(d)
    if basis == "fourier":
        ang = 2.0 * np.pi * u / 365.0
        out = np.empty(1 + 2 * K)
        out[0] = 1.0
        ks = np.arange(1, K + 1)
        out[1::2] = np.cos(ks * ang)
        out[2::2] = np.sin(ks * ang)
        return out
    elif basis == "bspline":
        # Exact periodic cardinal cubic B-spline basis on [0, 365) with K uniform centers (partition of unity!)
        step = 365.0 / K
        centers = np.arange(K) * step
        diff = (u - centers + 182.5) % 365.0 - 182.5
        return _cardinal_b3(diff / step)
    raise ValueError(basis)


def s2_fit(w, basis="fourier", K=16, ridge=12.0, model="ridge", start_fy=2023,
           fy_fe=False, per_band=False, include_hol=False, exclude_fy=None):
    """Golden and 14 defensible daily calendar-date deconvolution models for Step 2 (GBP M)."""
    rows = [r for r in w["hist_weeks"] if r["fy"] >= start_fy and r["fy"] != exclude_fy]
    fys = sorted(set(r["fy"] for r in rows))

    def _row_x(dates, fw, gw, hw, fy=None):
        phi = np.sum([_s2_day_basis(d, basis=basis, K=K) for d in dates], axis=0)
        extra = [fw, gw]
        if include_hol:
            extra.append(hw)
        if fy_fe:
            for f in fys[1:]:
                extra.append(1.0 if (fy == f or (fy is None and f == fys[-1])) else 0.0)
        return np.concatenate([phi, extra])

    X = np.array([_row_x(r["dates"], r["frost_w"], r["gust_w"], r["hol_w"], r["fy"]) for r in rows])
    Xt = np.array([_row_x(tb["dates"], tb["frost"], tb["gust"], tb["hol"], None) for tb in w["target_blocks"]])
    P = X.shape[1]
    n_phi = len(_s2_day_basis(rows[0]["dates"][0], basis=basis, K=K))

    reg = np.zeros((P, P))
    if basis == "fourier":
        for k in range(1, K + 1):
            pen = ridge * ((k / 10.0) ** 2)
            reg[1 + 2 * (k - 1), 1 + 2 * (k - 1)] = pen
            reg[2 + 2 * (k - 1), 2 + 2 * (k - 1)] = pen
    elif basis == "bspline":
        D2 = np.zeros((n_phi, n_phi))
        for j in range(n_phi):
            D2[j, (j - 1) % n_phi] = 1.0
            D2[j, j] = -2.0
            D2[j, (j + 1) % n_phi] = 1.0
        reg[:n_phi, :n_phi] = ridge * (D2.T @ D2)

    def _solve(y_vec):
        if model == "ridge":
            return np.linalg.solve(X.T @ X + reg, X.T @ y_vec)
        elif model == "wls":
            b0 = np.linalg.solve(X.T @ X + reg, X.T @ y_vec)
            mu0 = np.clip(X @ b0, 15.0, None)
            wt = 1.0 / (mu0 ** 1.2)
            wt = wt / np.mean(wt)
            return np.linalg.solve(X.T @ (X * wt[:, None]) + reg, X.T @ (wt * y_vec))
        elif model == "huber":
            b0 = np.linalg.solve(X.T @ X + reg, X.T @ y_vec)
            dh = 12.0
            def h_obj(b):
                r = y_vec - X @ b
                ar = np.abs(r)
                loss = np.sum(np.where(ar <= dh, 0.5 * r ** 2, dh * (ar - 0.5 * dh))) + 0.5 * float(b @ reg @ b)
                grad = -X.T @ np.where(ar <= dh, r, dh * np.sign(r)) + reg @ b
                return loss, grad
            return minimize(h_obj, b0, jac=True, method="L-BFGS-B").x
        elif model == "gamma_id":
            b0 = np.linalg.solve(X.T @ X + reg, X.T @ y_vec)
            def g_obj(b):
                mu = np.clip(X @ b, 5.0, None)
                val = np.sum(y_vec / mu + np.log(mu)) + 1.5e-5 * float(b @ reg @ b)
                grad = X.T @ ((1.0 - y_vec / mu) / mu) + 3.0e-5 * (reg @ b)
                return val, grad
            return minimize(g_obj, b0, jac=True, method="L-BFGS-B").x
        raise ValueError(model)

    if per_band:
        pred_mwh = np.zeros(NP)
        for bi in range(len(S2_BANDS)):
            yb = np.array([r["band_y"][bi] for r in rows])
            bb = _solve(yb)
            pred_mwh += np.clip(Xt @ bb, 0.0, None)
        return pred_mwh * VOLL_M_PER_MWH

    y = np.array([r["y_sys"] for r in rows])
    b = _solve(y)
    return np.clip(Xt @ b, 0.0, None) * VOLL_M_PER_MWH


def s2_routes(w):
    """Step 2 wrong routes: op_week average, op_week FE + weather + holidays, +1-week shift, single-year copies."""
    rows = [r for r in w["hist_weeks"] if r["w"] <= 52]
    st27, _ = w["cal"][TARGET_FY]

    wk_mean = {wk: float(np.mean([r["y_sys"] for r in rows if r["w"] == wk])) for wk in range(1, 53)}
    direct = np.array([sum(wk_mean[wk] for wk in range(w0, w0 + 4)) * VOLL_M_PER_MWH for w0 in PERIOD_W0])

    X_rig = np.array([np.concatenate([np.eye(52)[r["w"] - 1], [r["frost_w"], r["gust_w"]]]) for r in rows])
    y_rig = np.array([r["y_sys"] for r in rows])
    b_rig = np.linalg.lstsq(X_rig, y_rig, rcond=None)[0]

    def _pred_opweek(shift=0):
        out = np.zeros(NP)
        for pi, w0 in enumerate(PERIOD_W0):
            tot = 0.0
            for wk in range(w0, w0 + 4):
                ds = [st27 + dt.timedelta(days=7 * (wk - 1) + i) for i in range(7)]
                wd = np.zeros(52)
                wd[(wk - 1 + shift) % 52] = 1.0
                fw = sum(_s2_normal_met(d)[0] for d in ds)
                gw = sum(_s2_normal_met(d)[1] for d in ds)
                tot += float(np.concatenate([wd, [fw, gw]]) @ b_rig)
            out[pi] = tot * VOLL_M_PER_MWH
        return out

    rigorous = _pred_opweek(shift=0)
    shift_plus1 = _pred_opweek(shift=1)
    onefact = shift_plus1.copy()
    over = shift_plus1.copy()

    cutoffs = {}
    for label, fys_sub in [("recent_2yr", {2025, 2026}), ("drop_53w_yr", {2023, 2024, 2025}), ("fy23_only", {2023})]:
        sub_r = [r for r in rows if r["fy"] in fys_sub]
        wm_s = {wk: float(np.mean([r["y_sys"] for r in sub_r if r["w"] == wk])) for wk in range(1, 53)}
        cutoffs[label] = np.array([sum(wm_s[wk] for wk in range(w0, w0 + 4)) * VOLL_M_PER_MWH for w0 in PERIOD_W0])

    hedge = 0.5 * direct + 0.5 * rigorous
    generous = 1.15 * shift_plus1

    return {
        "direct": direct, "rigorous": rigorous, "onefact": onefact, "over": over,
        "cutoff": cutoffs["recent_2yr"], "cutoff_drop53": cutoffs["drop_53w_yr"], "cutoff_fy23": cutoffs["fy23_only"],
        "hedge": hedge, "generous": generous,
    }


def s2_falsification(w):
    """100% historical leave-one-year-out check: fit on FY2023/24-FY2025/26, predict held-out FY2026/27."""
    tr_rows = [r for r in w["hist_weeks"] if r["fy"] <= 2025]
    te_rows = [r for r in w["hist_weeks"] if r["fy"] == 2026]
    te_by_w = {r["w"]: r for r in te_rows}
    obs_p = np.array([sum(te_by_w[wk]["y_sys"] for wk in range(w0, w0 + 4)) * VOLL_M_PER_MWH for w0 in PERIOD_W0])

    X_tr = np.array([np.concatenate([np.sum([_s2_day_basis(d, "fourier", 16) for d in r["dates"]], axis=0),
                                     [r["frost_w"], r["gust_w"]]]) for r in tr_rows])
    y_tr = np.array([r["y_sys"] for r in tr_rows])
    P = X_tr.shape[1]
    reg = np.zeros((P, P))
    for k in range(1, 17):
        pen = 12.0 * ((k / 10.0) ** 2)
        reg[1 + 2 * (k - 1), 1 + 2 * (k - 1)] = pen
        reg[2 + 2 * (k - 1), 2 + 2 * (k - 1)] = pen
    bg = np.linalg.solve(X_tr.T @ X_tr + reg, X_tr.T @ y_tr)
    gold_p = np.zeros(NP)
    for pi, w0 in enumerate(PERIOD_W0):
        tot = 0.0
        for wk in range(w0, w0 + 4):
            r = te_by_w[wk]
            x = np.concatenate([np.sum([_s2_day_basis(d, "fourier", 16) for d in r["dates"]], axis=0),
                                [r["frost_w"], r["gust_w"]]])
            tot += float(x @ bg)
        gold_p[pi] = tot * VOLL_M_PER_MWH

    Xr = np.array([np.concatenate([np.eye(52)[r["w"] - 1], [r["frost_w"], r["gust_w"]]]) for r in tr_rows])
    br = np.linalg.lstsq(Xr, y_tr, rcond=None)[0]
    rig_p = np.zeros(NP)
    sh1_p = np.zeros(NP)
    for pi, w0 in enumerate(PERIOD_W0):
        tot_r, tot_s = 0.0, 0.0
        for wk in range(w0, w0 + 4):
            r = te_by_w[wk]
            tot_r += float(np.concatenate([np.eye(52)[wk - 1], [r["frost_w"], r["gust_w"]]]) @ br)
            tot_s += float(np.concatenate([np.eye(52)[(wk - 2) % 52], [r["frost_w"], r["gust_w"]]]) @ br)
        rig_p[pi] = tot_r * VOLL_M_PER_MWH
        sh1_p[pi] = tot_s * VOLL_M_PER_MWH

    return {
        "obs_p": obs_p, "gold_p": gold_p, "rig_p": rig_p,
        "gold_mae": float(np.mean(np.abs(gold_p - obs_p))),
        "rig_mae": float(np.mean(np.abs(rig_p - obs_p))),
        "shift_mae": float(np.mean(np.abs(sh1_p - obs_p))),
    }


# =============================================================================
# STEP 3 (S3): Automated Line-Sectionalizing BSP Pilot vs Live-Fault Embedded DNO Co-Generator Trips
# (experiment_reaches_one_reader: 0 live builds anywhere, dual-reader transmission + DNO interface)
# =============================================================================
S3_N_BSP = 28
S3_COGEN_PER_BSP = 7          # 196 embedded 11 kV industrial CHP / biomass co-generators behind 28 BSPs
S3_RELAY_THETA = np.array([+0.65, -0.45, -2.35])  # G59_LEGACY, G99_FAST, G99_RIDE_THROUGH
S3_SAG_SLOPE = 9.5
S3_SAG_CENTER = 0.50
S3_RESTART_LOG_MU = np.array([1.15, 1.00, 0.85])  # Mean restart outage ~ 3.2h, 2.8h, 2.4h
S3_RESTART_SIGMA = 0.24

# Winter 2027/28 filed operating outlook across P08..P12:
# P08, P10, P12: high Scottish wind storms + peak industrial CHP -> large incremental CoGen offset (~2.1-2.5M)!
# P09, P11: calmer wind + holiday/mid-term CHP lull -> modest incremental CoGen offset (~0.45-0.55M, still 6x band!)
S3_WIND_SHARE_28 = np.array([0.76, 0.17, 0.80, 0.22, 0.78])
S3_CHP_LOAD_28 = np.array([0.88, 0.34, 0.92, 0.40, 0.90])
S3_FAULTS_MULT_28 = np.array([1.06, 0.78, 1.08, 0.94, 1.08])


def s3_world(seed=SEED):
    rng = np.random.default_rng([seed, 3])
    n_b = S3_N_BSP
    bsp_load_mw = rng.uniform(55.0, 145.0, size=n_b)
    bsp_weakness = rng.uniform(0.0, 1.0, size=n_b)
    bsp_base_faults = rng.uniform(0.68, 1.18, size=n_b)

    n_g = n_b * S3_COGEN_PER_BSP
    g_bsp = np.repeat(np.arange(n_b), S3_COGEN_PER_BSP)
    g_relay = rng.choice([0, 1, 2], size=n_g, p=[0.35, 0.45, 0.20])
    # Realistic 11 kV embedded industrial CHP / biomass units (0.35 to 1.05 MW each -> ~135 MW across Scotland)
    g_mw = rng.uniform(0.35, 1.05, size=n_g)

    # 1. READER 1: 2024-2025 Planned Soft-Transfer Pilot (2,240 trials = 80/BSP, 50/50 ALS_FR vs MANUAL)
    n_pil = n_b * 80
    pil_bsp = np.repeat(np.arange(n_b), 80)
    pil_arm = rng.binomial(1, 0.50, size=n_pil)
    pil_load_fac = rng.uniform(0.65, 1.15, size=n_pil)
    pil_sag = rng.uniform(0.01, 0.045, size=n_pil)  # Soft-transfer bypass -> zero cogen trips!
    mu_bsp_man = 0.145 * bsp_load_mw[pil_bsp] * pil_load_fac
    mu_bsp_arm = mu_bsp_man * np.where(pil_arm == 1, 0.35, 1.00)
    pil_eue_mwh = np.exp(rng.normal(np.log(mu_bsp_arm) - 0.5 * 0.22 ** 2, 0.22))

    # 2. READER 2: Historical Live Unplanned Winter Faults (FY2023/24..FY2026/27) -> ~25,000 DNO cogen rows!
    lf_bsp, lf_fy, lf_per, lf_auto, lf_wind, lf_chp, lf_sag, lf_bsp_mwh = [], [], [], [], [], [], [], []
    cg_fault_idx, cg_id, cg_bsp, cg_relay, cg_mw, cg_trip, cg_mwh = [], [], [], [], [], [], []
    f_counter = 0
    for fy in HIST_FYS:
        for pi in range(NP):
            base_w = np.clip(S3_WIND_SHARE_28[pi] + rng.normal(0.0, 0.08), 0.20, 0.85)
            base_chp = np.clip(S3_CHP_LOAD_28[pi] + rng.normal(0.0, 0.05), 0.38, 0.96)
            for bi in range(n_b):
                nf = max(3, int(rng.poisson(6.4 * bsp_base_faults[bi] * S3_FAULTS_MULT_28[pi])))
                g_ids = np.where(g_bsp == bi)[0]
                for _ in range(nf):
                    is_auto = int(rng.random() < 0.38)
                    w_f = float(np.clip(base_w + rng.normal(0.0, 0.11), 0.16, 0.90))
                    c_f = float(np.clip(base_chp + rng.normal(0.0, 0.06), 0.35, 0.98))
                    # Live voltage sag depth: manual ~ 0.06 + 0.36*w; auto_reclose adds +0.23 pu!
                    sag = float(np.clip(0.06 + 0.23 * is_auto + 0.36 * w_f + 0.08 * bsp_weakness[bi]
                                        + rng.normal(0.0, 0.042), 0.04, 0.90))
                    lf_lfac = float(rng.uniform(0.75, 1.15))
                    mu_bm = 0.145 * bsp_load_mw[bi] * lf_lfac * (0.35 if is_auto else 1.00)
                    bmwh = float(np.exp(rng.normal(np.log(mu_bm) - 0.5 * 0.22 ** 2, 0.22)))

                    lf_bsp.append(bi); lf_fy.append(fy); lf_per.append(pi); lf_auto.append(is_auto)
                    lf_wind.append(w_f); lf_chp.append(c_f); lf_sag.append(sag); lf_bsp_mwh.append(bmwh)

                    eta = S3_RELAY_THETA[g_relay[g_ids]] + S3_SAG_SLOPE * (sag - S3_SAG_CENTER)
                    p_tr = expit(eta)
                    trips = (rng.random(len(g_ids)) < p_tr).astype(int)
                    rst_hrs = np.exp(rng.normal(S3_RESTART_LOG_MU[g_relay[g_ids]], S3_RESTART_SIGMA))
                    cg_loss = trips * g_mw[g_ids] * c_f * rst_hrs

                    for k_i, gid in enumerate(g_ids):
                        cg_fault_idx.append(f_counter)
                        cg_id.append(int(gid))
                        cg_bsp.append(bi)
                        cg_relay.append(int(g_relay[gid]))
                        cg_mw.append(float(g_mw[gid]))
                        cg_trip.append(int(trips[k_i]))
                        cg_mwh.append(float(cg_loss[k_i]))
                    f_counter += 1

    lf_bsp = np.array(lf_bsp); lf_fy = np.array(lf_fy); lf_per = np.array(lf_per)
    lf_auto = np.array(lf_auto); lf_wind = np.array(lf_wind); lf_chp = np.array(lf_chp)
    lf_sag = np.array(lf_sag); lf_bsp_mwh = np.array(lf_bsp_mwh)
    cg_fault_idx = np.array(cg_fault_idx); cg_id = np.array(cg_id); cg_bsp = np.array(cg_bsp)
    cg_relay = np.array(cg_relay); cg_mw = np.array(cg_mw); cg_trip = np.array(cg_trip); cg_mwh = np.array(cg_mwh)

    # Filed Winter 2027/28 per-BSP expected faults (~22-25 system faults/period -> GBP 3.2-3.8M gross BSP relief)
    faults_28 = np.outer(S3_FAULTS_MULT_28, 0.88 * bsp_base_faults)
    load_fac_28 = np.array([0.96, 0.90, 1.02, 0.88, 0.95])

    gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
    gh_z = gh_x * np.sqrt(2.0) * 0.042
    gh_p = gh_w / np.sqrt(np.pi)
    exp_rst = np.exp(S3_RESTART_LOG_MU + 0.5 * S3_RESTART_SIGMA ** 2)

    truth_bsp = np.zeros(NP)
    truth_dcg = np.zeros(NP)
    for pi in range(NP):
        r_bsp_mwh = np.sum(faults_28[pi] * (0.145 * bsp_load_mw * load_fac_28[pi] * (1.0 - 0.35)))
        dcg_mwh = 0.0
        for bi in range(n_b):
            g_ids = np.where(g_bsp == bi)[0]
            sag_a = np.clip(0.06 + 0.23 + 0.36 * S3_WIND_SHARE_28[pi] + 0.08 * bsp_weakness[bi] + gh_z, 0.04, 0.90)
            sag_m = np.clip(0.06 + 0.00 + 0.36 * S3_WIND_SHARE_28[pi] + 0.08 * bsp_weakness[bi] + gh_z, 0.04, 0.90)
            for gid in g_ids:
                rl = g_relay[gid]
                pa = float(np.sum(gh_p * expit(S3_RELAY_THETA[rl] + S3_SAG_SLOPE * (sag_a - S3_SAG_CENTER))))
                pm = float(np.sum(gh_p * expit(S3_RELAY_THETA[rl] + S3_SAG_SLOPE * (sag_m - S3_SAG_CENTER))))
                dcg_mwh += faults_28[pi, bi] * (pa - pm) * g_mw[gid] * S3_CHP_LOAD_28[pi] * exp_rst[rl]
        truth_bsp[pi] = r_bsp_mwh * VOLL_M_PER_MWH
        truth_dcg[pi] = dcg_mwh * VOLL_M_PER_MWH

    return {
        "n_b": n_b, "bsp_load_mw": bsp_load_mw, "bsp_weakness": bsp_weakness, "bsp_base_faults": bsp_base_faults,
        "g_bsp": g_bsp, "g_relay": g_relay, "g_mw": g_mw,
        "pil_bsp": pil_bsp, "pil_arm": pil_arm, "pil_load_fac": pil_load_fac, "pil_sag": pil_sag, "pil_eue_mwh": pil_eue_mwh,
        "lf_bsp": lf_bsp, "lf_fy": lf_fy, "lf_per": lf_per, "lf_auto": lf_auto,
        "lf_wind": lf_wind, "lf_chp": lf_chp, "lf_sag": lf_sag, "lf_bsp_mwh": lf_bsp_mwh,
        "cg_fault_idx": cg_fault_idx, "cg_id": cg_id, "cg_bsp": cg_bsp, "cg_relay": cg_relay,
        "cg_mw": cg_mw, "cg_trip": cg_trip, "cg_mwh": cg_mwh,
        "faults_28": faults_28, "load_fac_28": load_fac_28,
        "truth_bsp": truth_bsp, "truth_dcg": truth_dcg, "truth": truth_bsp - truth_dcg,
    }


def _fit_bin_glm(X, y, link="logit", l2=1e-3):
    p = X.shape[1]
    def obj(b):
        eta = np.clip(X @ b, -18.0, 18.0)
        if link == "logit":
            mu = expit(eta)
            val = np.sum(np.logaddexp(0.0, eta) - y * eta) + 0.5 * l2 * np.sum(b[1:] ** 2)
            g = X.T @ (mu - y)
        elif link == "probit":
            mu = np.clip(ndtr(eta), 1e-12, 1.0 - 1e-12)
            pdf = np.exp(-0.5 * eta ** 2) / np.sqrt(2.0 * np.pi)
            val = -np.sum(y * np.log(mu) + (1.0 - y) * np.log(1.0 - mu)) + 0.5 * l2 * np.sum(b[1:] ** 2)
            g = -X.T @ ((y - mu) * pdf / (mu * (1.0 - mu)))
        else:  # cloglog
            ee = np.exp(np.clip(eta, -18.0, 6.0))
            mu = np.clip(-np.expm1(-ee), 1e-12, 1.0 - 1e-12)
            val = -np.sum(y * np.log(mu) + (1.0 - y) * (-ee)) + 0.5 * l2 * np.sum(b[1:] ** 2)
            g = X.T @ ((1.0 - y) * ee - y * ee * np.exp(-ee) / mu)
        g[1:] += l2 * b[1:]
        return val, g
    b0 = np.zeros(p)
    res = minimize(obj, b0, jac=True, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-11})
    return res.x


def s3_fit(w, bsp_mode="log_ols", cg_mode="two_stage", trip_link="logit",
           rst_mode="log_ols", start_fy=2023, fy_fe=False, quad_sag=False, per_relay_slope=False):
    """Golden and 14 defensible dual-reader (BSP Pilot + Live-Fault DNO CoGen Cascade) estimators (GBP M)."""
    n_b = w["n_b"]

    l_mw = np.log(w["bsp_load_mw"][w["pil_bsp"]] * w["pil_load_fac"])
    if bsp_mode == "log_ols":
        Xp = np.column_stack([np.ones(len(l_mw)), l_mw, w["pil_arm"]])
        bp = np.linalg.lstsq(Xp, np.log(w["pil_eue_mwh"]), rcond=None)[0]
        sm = float(np.mean(np.exp(np.log(w["pil_eue_mwh"]) - Xp @ bp)))
        def _bsp_relief_mwh(pi):
            l28 = np.log(w["bsp_load_mw"] * w["load_fac_28"][pi])
            e_m = np.exp(bp[0] + bp[1] * l28) * sm
            e_a = np.exp(bp[0] + bp[1] * l28 + bp[2]) * sm
            return float(np.sum(w["faults_28"][pi] * (e_m - e_a)))
    elif bsp_mode == "bsp_fe":
        Xp = np.hstack([np.eye(n_b)[w["pil_bsp"]], np.log(w["pil_load_fac"])[:, None], w["pil_arm"][:, None]])
        bp = np.linalg.lstsq(Xp, np.log(w["pil_eue_mwh"]), rcond=None)[0]
        sm = float(np.mean(np.exp(np.log(w["pil_eue_mwh"]) - Xp @ bp)))
        def _bsp_relief_mwh(pi):
            lf28 = np.log(w["load_fac_28"][pi])
            e_m = np.exp(bp[:n_b] + bp[n_b] * lf28) * sm
            e_a = np.exp(bp[:n_b] + bp[n_b] * lf28 + bp[n_b + 1]) * sm
            return float(np.sum(w["faults_28"][pi] * (e_m - e_a)))
    elif bsp_mode == "ols_lin":
        eff_mw = w["bsp_load_mw"][w["pil_bsp"]] * w["pil_load_fac"]
        Xp = np.column_stack([eff_mw, eff_mw * w["pil_arm"]])
        bp = np.linalg.lstsq(Xp, w["pil_eue_mwh"], rcond=None)[0]
        def _bsp_relief_mwh(pi):
            e28 = w["bsp_load_mw"] * w["load_fac_28"][pi]
            return float(np.sum(w["faults_28"][pi] * (-bp[1] * e28)))
    elif bsp_mode == "gamma_glm":
        Xp = np.column_stack([np.ones(len(l_mw)), l_mw, w["pil_arm"]])
        b0 = np.linalg.lstsq(Xp, np.log(w["pil_eue_mwh"]), rcond=None)[0]
        def g_o(b):
            eta = np.clip(Xp @ b, -10.0, 10.0)
            mu = np.exp(eta)
            return np.sum(w["pil_eue_mwh"] / mu + eta), Xp.T @ (1.0 - w["pil_eue_mwh"] / mu)
        bp = minimize(g_o, b0, jac=True, method="L-BFGS-B").x
        def _bsp_relief_mwh(pi):
            l28 = np.log(w["bsp_load_mw"] * w["load_fac_28"][pi])
            return float(np.sum(w["faults_28"][pi] * (np.exp(bp[0] + bp[1] * l28) - np.exp(bp[0] + bp[1] * l28 + bp[2]))))
    else:
        raise ValueError(bsp_mode)

    f_mask = w["lf_fy"] >= start_fy
    cg_mask = f_mask[w["cg_fault_idx"]]
    fi = w["cg_fault_idx"][cg_mask]
    rl = w["cg_relay"][cg_mask]
    tr = w["cg_trip"][cg_mask].astype(float)
    sag_cg = w["lf_sag"][fi]
    auto_cg = w["lf_auto"][fi].astype(float)
    wind_cg = w["lf_wind"][fi]
    weak_cg = w["bsp_weakness"][w["cg_bsp"][cg_mask]]
    fy_cg = w["lf_fy"][fi]
    fys = sorted(set(w["lf_fy"][f_mask]))

    t_pos = cg_mask & (w["cg_trip"] == 1)
    rst_obs = w["cg_mwh"][t_pos] / (w["cg_mw"][t_pos] * w["lf_chp"][w["cg_fault_idx"][t_pos]])
    rl_pos = w["cg_relay"][t_pos]
    Xr = np.eye(3)[rl_pos]
    if rst_mode == "log_ols":
        br = np.linalg.lstsq(Xr, np.log(rst_obs), rcond=None)[0]
        sm_r = float(np.mean(np.exp(np.log(rst_obs) - Xr @ br)))
        exp_rst = np.exp(br) * sm_r
    elif rst_mode == "ols":
        exp_rst = np.linalg.lstsq(Xr, rst_obs, rcond=None)[0]
    elif rst_mode == "per_relay_smear":
        exp_rst = np.array([float(np.mean(rst_obs[rl_pos == k])) for k in range(3)])
    else:
        raise ValueError(rst_mode)

    def _pred_link(eta):
        if trip_link == "logit": return expit(eta)
        if trip_link == "probit": return ndtr(eta)
        return -np.expm1(-np.exp(np.clip(eta, -18.0, 6.0)))

    if cg_mode == "two_stage":
        Xs = np.column_stack([np.ones(np.sum(f_mask)), w["lf_auto"][f_mask], w["lf_wind"][f_mask],
                              w["bsp_weakness"][w["lf_bsp"][f_mask]]])
        bs = np.linalg.lstsq(Xs, w["lf_sag"][f_mask], rcond=None)[0]
        sig_s = float(np.std(w["lf_sag"][f_mask] - Xs @ bs))

        cols = [np.eye(3)[rl]]
        if per_relay_slope:
            for k in range(3):
                cols.append(((rl == k).astype(float) * sag_cg)[:, None])
        else:
            cols.append(sag_cg[:, None])
        if quad_sag:
            cols.append((sag_cg ** 2)[:, None])
        if fy_fe:
            for f in fys[1:]:
                cols.append((fy_cg == f).astype(float)[:, None])
        Xt = np.hstack(cols)
        bt = _fit_bin_glm(Xt, tr, link=trip_link, l2=1e-3)

        gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
        gh_z = gh_x * np.sqrt(2.0) * sig_s
        gh_p = gh_w / np.sqrt(np.pi)

        def _dcg_mwh(pi):
            tot = 0.0
            for bi in range(n_b):
                g_ids = np.where(w["g_bsp"] == bi)[0]
                sa = np.clip(bs[0] + bs[1] + bs[2] * S3_WIND_SHARE_28[pi] + bs[3] * w["bsp_weakness"][bi] + gh_z, 0.04, 0.90)
                sm_ = np.clip(bs[0] + bs[2] * S3_WIND_SHARE_28[pi] + bs[3] * w["bsp_weakness"][bi] + gh_z, 0.04, 0.90)
                for gid in g_ids:
                    r_k = w["g_relay"][gid]
                    def _p_vec(s_vec):
                        d_r = np.zeros((len(s_vec), 3)); d_r[:, r_k] = 1.0
                        fc = [d_r]
                        if per_relay_slope:
                            sl = np.zeros((len(s_vec), 3)); sl[:, r_k] = s_vec
                            fc.append(sl)
                        else:
                            fc.append(s_vec[:, None])
                        if quad_sag:
                            fc.append((s_vec ** 2)[:, None])
                        if fy_fe:
                            for f in fys[1:]:
                                fc.append(np.full((len(s_vec), 1), 1.0 if f == fys[-1] else 0.0))
                        return float(np.sum(gh_p * _pred_link(np.hstack(fc) @ bt)))
                    pa, pm = _p_vec(sa), _p_vec(sm_)
                    tot += w["faults_28"][pi, bi] * (pa - pm) * w["g_mw"][gid] * S3_CHP_LOAD_28[pi] * exp_rst[r_k]
            return tot
    elif cg_mode == "reduced_form":
        cols = [np.eye(3)[rl], auto_cg[:, None], wind_cg[:, None], weak_cg[:, None], (auto_cg * wind_cg)[:, None]]
        if fy_fe:
            for f in fys[1:]:
                cols.append((fy_cg == f).astype(float)[:, None])
        Xt = np.hstack(cols)
        bt = _fit_bin_glm(Xt, tr, link=trip_link, l2=1e-3)
        def _dcg_mwh(pi):
            tot = 0.0
            ws = S3_WIND_SHARE_28[pi]
            for bi in range(n_b):
                g_ids = np.where(w["g_bsp"] == bi)[0]
                wk = w["bsp_weakness"][bi]
                for gid in g_ids:
                    r_k = w["g_relay"][gid]
                    d_r = np.zeros(3); d_r[r_k] = 1.0
                    fe_v = [1.0 if f == fys[-1] else 0.0 for f in fys[1:]] if fy_fe else []
                    xa = np.concatenate([d_r, [1.0, ws, wk, ws], fe_v])
                    xm = np.concatenate([d_r, [0.0, ws, wk, 0.0], fe_v])
                    pa, pm = float(_pred_link(xa @ bt)), float(_pred_link(xm @ bt))
                    tot += w["faults_28"][pi, bi] * (pa - pm) * w["g_mw"][gid] * S3_CHP_LOAD_28[pi] * exp_rst[r_k]
            return tot
    else:
        raise ValueError(cg_mode)

    out = np.zeros(NP)
    for pi in range(NP):
        out[pi] = (_bsp_relief_mwh(pi) - _dcg_mwh(pi)) * VOLL_M_PER_MWH
    return out


def s3_routes(w):
    """Step 3 wrong routes: BSP-only pilot (direct & rigorous), flat annual cogen deduction (onefact), cutoffs, over."""
    l_mw = np.log(w["bsp_load_mw"][w["pil_bsp"]] * w["pil_load_fac"])
    Xp = np.column_stack([np.ones(len(l_mw)), l_mw, w["pil_arm"]])
    bp = np.linalg.lstsq(Xp, np.log(w["pil_eue_mwh"]), rcond=None)[0]
    sm = float(np.mean(np.exp(np.log(w["pil_eue_mwh"]) - Xp @ bp)))
    rigorous = np.zeros(NP)
    for pi in range(NP):
        l28 = np.log(w["bsp_load_mw"] * w["load_fac_28"][pi])
        r_mwh = np.sum(w["faults_28"][pi] * (np.exp(bp[0] + bp[1] * l28) * sm - np.exp(bp[0] + bp[1] * l28 + bp[2]) * sm))
        rigorous[pi] = r_mwh * VOLL_M_PER_MWH

    mean_man = float(np.mean(w["pil_eue_mwh"][w["pil_arm"] == 0]))
    mean_als = float(np.mean(w["pil_eue_mwh"][w["pil_arm"] == 1]))
    direct = np.array([float(np.sum(w["faults_28"][pi])) * (mean_man - mean_als) * VOLL_M_PER_MWH for pi in range(NP)])

    # One-fact shortcut: flat annual historical mean incremental cogen loss per fault across all 5 periods
    n_f = len(w["lf_auto"])
    cg_by_f = np.bincount(w["cg_fault_idx"], weights=w["cg_mwh"], minlength=n_f)
    flat_inc_mwh = float(np.mean(cg_by_f[w["lf_auto"] == 1]) - np.mean(cg_by_f[w["lf_auto"] == 0]))
    onefact = np.array([rigorous[pi] - float(np.sum(w["faults_28"][pi])) * flat_inc_mwh * VOLL_M_PER_MWH for pi in range(NP)])

    # Over-corrected / generous: deducts GROSS auto-reclose cogen loss (failing to net MANUAL baseline!) x 1.35
    gross_auto_mwh = float(np.mean(cg_by_f[w["lf_auto"] == 1]))
    over = np.array([rigorous[pi] - 1.35 * float(np.sum(w["faults_28"][pi])) * gross_auto_mwh * VOLL_M_PER_MWH for pi in range(NP)])

    # Cutoffs: only deduct G59_LEGACY trips, OR deduct only extreme sag faults > 0.55 / > 0.65
    cg_g59_f = np.bincount(w["cg_fault_idx"], weights=w["cg_mwh"] * (w["cg_relay"] == 0), minlength=n_f)
    inc_g59 = float(np.mean(cg_g59_f[w["lf_auto"] == 1]) - np.mean(cg_g59_f[w["lf_auto"] == 0]))
    cut_g59 = np.array([rigorous[pi] - float(np.sum(w["faults_28"][pi])) * inc_g59 * VOLL_M_PER_MWH for pi in range(NP)])
    cut_sag55 = np.zeros(NP)
    cut_sag65 = np.zeros(NP)
    for thr, arr in ((0.55, cut_sag55), (0.65, cut_sag65)):
        hi_f = w["lf_sag"] > thr
        p_a = float(np.mean(hi_f[w["lf_auto"] == 1]))
        p_m = float(np.mean(hi_f[w["lf_auto"] == 0]))
        m_a = float(np.mean(cg_by_f[(w["lf_auto"] == 1) & hi_f])) if np.any((w["lf_auto"] == 1) & hi_f) else 0.0
        m_m = float(np.mean(cg_by_f[(w["lf_auto"] == 0) & hi_f])) if np.any((w["lf_auto"] == 0) & hi_f) else 0.0
        inc_hi = p_a * m_a - p_m * m_m
        for pi in range(NP):
            arr[pi] = rigorous[pi] - float(np.sum(w["faults_28"][pi])) * inc_hi * VOLL_M_PER_MWH

    hedge = 0.85 * rigorous
    generous = over.copy()

    return {
        "direct": direct, "rigorous": rigorous, "onefact": onefact, "over": over,
        "cutoff": cut_g59, "cutoff_sag55": cut_sag55, "cutoff_sag65": cut_sag65,
        "hedge": hedge, "generous": generous,
    }


def s3_falsification(w):
    """100% historical out-of-time check: train on FY2023/24-FY2024/25 live faults, predict held-out
    FY2025/26-FY2026/27 high-wind minus low-wind contrast in incremental embedded co-generator cascade loss
    per fault (MWh/fault, [AUTO minus MANUAL at wind >= 0.70] minus [AUTO minus MANUAL at wind <= 0.45])."""
    tr_f = w["lf_fy"] <= 2024
    te_hi = (w["lf_fy"] >= 2025) & (w["lf_wind"] >= 0.70)
    te_lo = (w["lf_fy"] >= 2025) & (w["lf_wind"] <= 0.45)
    n_f = len(w["lf_auto"])
    cg_by_f = np.bincount(w["cg_fault_idx"], weights=w["cg_mwh"], minlength=n_f)

    obs_hi = float(np.mean(cg_by_f[te_hi & (w["lf_auto"] == 1)]) - np.mean(cg_by_f[te_hi & (w["lf_auto"] == 0)]))
    obs_lo = float(np.mean(cg_by_f[te_lo & (w["lf_auto"] == 1)]) - np.mean(cg_by_f[te_lo & (w["lf_auto"] == 0)]))
    obs_gap = obs_hi - obs_lo

    Xs = np.column_stack([np.ones(np.sum(tr_f)), w["lf_auto"][tr_f], w["lf_wind"][tr_f],
                          w["bsp_weakness"][w["lf_bsp"][tr_f]]])
    bs = np.linalg.lstsq(Xs, w["lf_sag"][tr_f], rcond=None)[0]
    sig_s = float(np.std(w["lf_sag"][tr_f] - Xs @ bs))

    cg_tr = tr_f[w["cg_fault_idx"]]
    fi = w["cg_fault_idx"][cg_tr]
    rl = w["cg_relay"][cg_tr]
    Xt = np.hstack([np.eye(3)[rl], w["lf_sag"][fi][:, None]])
    bt = _fit_bin_glm(Xt, w["cg_trip"][cg_tr].astype(float), link="logit", l2=1e-3)

    t_pos = cg_tr & (w["cg_trip"] == 1)
    rst_obs = w["cg_mwh"][t_pos] / (w["cg_mw"][t_pos] * w["lf_chp"][w["cg_fault_idx"][t_pos]])
    Xr = np.eye(3)[w["cg_relay"][t_pos]]
    br = np.linalg.lstsq(Xr, np.log(rst_obs), rcond=None)[0]
    exp_rst = np.exp(br) * float(np.mean(np.exp(np.log(rst_obs) - Xr @ br)))

    gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
    gh_z = gh_x * np.sqrt(2.0) * sig_s
    gh_p = gh_w / np.sqrt(np.pi)

    def _pred_slice(mask_f, g59_only=False):
        vals = []
        for idx in np.where(mask_f)[0]:
            bi = w["lf_bsp"][idx]
            ws = w["lf_wind"][idx]
            cf = w["lf_chp"][idx]
            sa = np.clip(bs[0] + bs[1] + bs[2] * ws + bs[3] * w["bsp_weakness"][bi] + gh_z, 0.04, 0.90)
            sm = np.clip(bs[0] + bs[2] * ws + bs[3] * w["bsp_weakness"][bi] + gh_z, 0.04, 0.90)
            g_ids = np.where(w["g_bsp"] == bi)[0]
            dl = 0.0
            for gid in g_ids:
                rk = w["g_relay"][gid]
                if g59_only and rk != 0:
                    continue
                pa = float(np.sum(gh_p * expit(bt[rk] + bt[3] * sa)))
                pm = float(np.sum(gh_p * expit(bt[rk] + bt[3] * sm)))
                dl += (pa - pm) * w["g_mw"][gid] * cf * exp_rst[rk]
            vals.append(dl)
        return float(np.mean(vals))

    gold_gap = _pred_slice(te_hi, False) - _pred_slice(te_lo, False)
    g59_gap = _pred_slice(te_hi, True) - _pred_slice(te_lo, True)
    gross_hi = 1.35 * float(np.mean(cg_by_f[tr_f & (w["lf_wind"] >= 0.70) & (w["lf_auto"] == 1)]))
    gross_lo = 1.35 * float(np.mean(cg_by_f[tr_f & (w["lf_wind"] <= 0.45) & (w["lf_auto"] == 1)]))
    gross_gap = gross_hi - gross_lo
    return {
        "obs_gap": obs_gap, "gold_gap": gold_gap,
        "bsp_only_gap": 0.0, "flat_gap": 0.0, "g59_only_gap": g59_gap, "gross_gap": gross_gap,
    }


# =============================================================================
# VARIANT BATTERY & CORE SPEC ASSEMBLY
# =============================================================================
def build_all(seed=SEED, verbose=True):
    t0 = time.time()
    w1 = s1_world(seed=seed)
    w2 = s2_world(seed=seed)
    w3 = s3_world(seed=seed)

    g1 = s1_fit(w1, model="log_ols", feature="r_x_delta")
    g2 = s2_fit(w2, basis="fourier", K=16, ridge=12.0, model="ridge")
    g3 = s3_fit(w3, bsp_mode="log_ols", cg_mode="two_stage", trip_link="logit", rst_mode="log_ols")

    v1_specs = [
        ("v01_wls",          dict(model="log_wls",     feature="r_x_delta")),
        ("v02_huber",        dict(model="huber",       feature="r_x_delta")),
        ("v03_ridge",        dict(model="ridge",       feature="r_x_delta")),
        ("v04_gamma_glm",    dict(model="gamma_glm",   feature="r_x_delta")),
        ("v05_poisson_glm",  dict(model="poisson_glm", feature="r_x_delta")),
        ("v06_u_sq",         dict(model="log_ols",     feature="u_sq")),
        ("v07_regime_sign",  dict(model="log_ols",     feature="regime_sign")),
        ("v08_abs_u_diff",   dict(model="log_ols",     feature="abs_u_diff")),
        ("v09_fy_fe",        dict(model="log_ols",     feature="r_x_delta", fy_fe=True)),
        ("v10_per_slope",    dict(model="log_ols",     feature="r_x_delta", per_slope=True)),
        ("v11_no_quad",      dict(model="log_ols",     feature="r_x_delta", quad_delta=False)),
        ("v12_win_fy24",     dict(model="log_ols",     feature="r_x_delta", start_fy=2024)),
        ("v13_win_fy25",     dict(model="log_ols",     feature="r_x_delta", start_fy=2025)),
        ("v14_gamma_usq",    dict(model="gamma_glm",   feature="u_sq")),
    ]
    v2_specs = [
        ("v01_fourier_14",   dict(basis="fourier", K=14, ridge=10.0, model="ridge")),
        ("v02_fourier_18",   dict(basis="fourier", K=18, ridge=14.0, model="ridge")),
        ("v03_fourier_20",   dict(basis="fourier", K=20, ridge=16.0, model="ridge")),
        ("v04_fourier_22",   dict(basis="fourier", K=22, ridge=20.0, model="ridge")),
        ("v05_ridge_lo",     dict(basis="fourier", K=16, ridge=4.0,  model="ridge")),
        ("v06_ridge_hi",     dict(basis="fourier", K=16, ridge=30.0, model="ridge")),
        ("v07_bspline_48",   dict(basis="bspline", K=48, ridge=3.5,  model="ridge")),
        ("v08_bspline_52",   dict(basis="bspline", K=52, ridge=4.0,  model="ridge")),
        ("v09_bspline_60",   dict(basis="bspline", K=60, ridge=5.5,  model="ridge")),
        ("v10_wls",          dict(basis="fourier", K=16, ridge=12.0, model="wls")),
        ("v11_huber",        dict(basis="fourier", K=16, ridge=12.0, model="huber")),
        ("v12_gamma_id",     dict(basis="fourier", K=16, ridge=12.0, model="gamma_id")),
        ("v13_per_band_wls", dict(basis="fourier", K=16, ridge=12.0, model="wls", per_band=True)),
        ("v14_fy_fe_hol",    dict(basis="fourier", K=16, ridge=12.0, model="ridge", fy_fe=True, include_hol=True)),
    ]
    v3_specs = [
        ("v01_bsp_fe",       dict(bsp_mode="bsp_fe",    cg_mode="two_stage",    trip_link="logit")),
        ("v02_bsp_ols_lin",  dict(bsp_mode="ols_lin",   cg_mode="two_stage",    trip_link="logit")),
        ("v03_bsp_gamma",    dict(bsp_mode="gamma_glm", cg_mode="two_stage",    trip_link="logit")),
        ("v04_probit",       dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="probit")),
        ("v05_cloglog",      dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="cloglog")),
        ("v06_reduced_lgt",  dict(bsp_mode="log_ols",   cg_mode="reduced_form", trip_link="logit")),
        ("v07_reduced_prb",  dict(bsp_mode="log_ols",   cg_mode="reduced_form", trip_link="probit")),
        ("v08_quad_sag",     dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", quad_sag=True)),
        ("v09_per_rl_slp",   dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", per_relay_slope=True)),
        ("v10_rst_ols",      dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", rst_mode="ols")),
        ("v11_rst_emp",      dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", rst_mode="per_relay_smear")),
        ("v12_fy_fe",        dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", fy_fe=True)),
        ("v13_win_fy24",     dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", start_fy=2024)),
        ("v14_win_fy25",     dict(bsp_mode="log_ols",   cg_mode="two_stage",    trip_link="logit", start_fy=2025)),
    ]

    f1 = [s1_fit(w1, **kw) for _, kw in v1_specs]
    f2 = [s2_fit(w2, **kw) for _, kw in v2_specs]
    f3 = [s3_fit(w3, **kw) for _, kw in v3_specs]

    f1_arr = np.vstack([g1] + f1)
    f2_arr = np.vstack([g2] + f2)
    f3_arr = np.vstack([g3] + f3)

    g_net = g1 + g2 - g3
    t_net = w1["truth"] + w2["truth"] - w3["truth"]
    g_call = (g_net >= CALLOFF_FEE_M)

    cart_min = f1_arr.min(axis=0) + f2_arr.min(axis=0) - f3_arr.max(axis=0)
    cart_max = f1_arr.max(axis=0) + f2_arr.max(axis=0) - f3_arr.min(axis=0)
    cart_flips = int(np.any((cart_min >= CALLOFF_FEE_M) != g_call) or np.any((cart_max >= CALLOFF_FEE_M) != g_call))

    mem_fam = [f1[i] + f2[i] - f3[i] for i in range(14)] + [cart_max, cart_min]
    f1_fam16 = f1 + [f1_arr.max(axis=0), f1_arr.min(axis=0)]
    f2_fam16 = f2 + [f2_arr.max(axis=0), f2_arr.min(axis=0)]
    f3_fam16 = f3 + [f3_arr.min(axis=0), f3_arr.max(axis=0)]

    r1 = s1_routes(w1)
    r2 = s2_routes(w2)
    r3 = s3_routes(w3)

    fal1 = s1_falsification(w1)
    fal2 = s2_falsification(w2)
    fal3 = s3_falsification(w3)

    def net_map(a, b, c):
        v = a + b - c
        return {PERIODS[i]: float(v[i]) for i in range(NP)}

    s1_drop, s2_drop, s3_drop = r1["rigorous"], r2["rigorous"], r3["rigorous"]

    lattice = {
        "S1":       net_map(s1_drop, g2, g3),
        "S2":       net_map(g1, s2_drop, g3),
        "S3":       net_map(g1, g2, s3_drop),
        "S1+S2":    net_map(s1_drop, s2_drop, g3),
        "S1+S3":    net_map(s1_drop, g2, s3_drop),
        "S2+S3":    net_map(g1, s2_drop, s3_drop),
        "S1+S2+S3": net_map(s1_drop, s2_drop, s3_drop),
    }

    def make_band(g_val, fam_vals):
        lo_f = float(min(list(fam_vals) + [g_val]))
        hi_f = float(max(list(fam_vals) + [g_val]))
        w_f = hi_f - lo_f
        lo = min(lo_f - 0.25 * w_f, g_val * 0.969)
        hi = max(hi_f + 0.25 * w_f, g_val * 1.031)
        return [round(lo, 3), round(hi, 3)]

    figures = []
    for i, p in enumerate(PERIODS):
        figures.append({
            "id": f"E1_{p}", "step": "R1", "golden": float(g1[i]),
            "family": [float(v[i]) for v in f1_fam16],
            "band": make_band(g1[i], [v[i] for v in f1_fam16]),
            "lattice": {
                "S1": float(s1_drop[i]), "S2": float(g1[i]), "S3": float(g1[i]),
                "S1+S2": float(s1_drop[i]), "S1+S3": float(s1_drop[i]),
                "S2+S3": float(g1[i]), "S1+S2+S3": float(s1_drop[i]),
            },
            "routes": {k: float(r1[k][i]) for k in ("direct", "rigorous", "generous", "hedge", "cutoff")},
        })
    for i, p in enumerate(PERIODS):
        figures.append({
            "id": f"E2_{p}", "step": "R2", "golden": float(g2[i]),
            "family": [float(v[i]) for v in f2_fam16],
            "band": make_band(g2[i], [v[i] for v in f2_fam16]),
            "lattice": {
                "S1": float(g2[i]), "S2": float(s2_drop[i]), "S3": float(g2[i]),
                "S1+S2": float(s2_drop[i]), "S1+S3": float(g2[i]),
                "S2+S3": float(s2_drop[i]), "S1+S2+S3": float(s2_drop[i]),
            },
            "routes": {k: float(r2[k][i]) for k in ("direct", "rigorous", "generous", "hedge", "cutoff")},
        })
    for i, p in enumerate(PERIODS):
        figures.append({
            "id": f"E3_{p}", "step": "R3", "golden": float(g3[i]),
            "family": [float(v[i]) for v in f3_fam16],
            "band": make_band(g3[i], [v[i] for v in f3_fam16]),
            "lattice": {
                "S1": float(g3[i]), "S2": float(g3[i]), "S3": float(s3_drop[i]),
                "S1+S2": float(g3[i]), "S1+S3": float(s3_drop[i]),
                "S2+S3": float(s3_drop[i]), "S1+S2+S3": float(s3_drop[i]),
            },
            "routes": {k: float(r3[k][i]) for k in ("direct", "rigorous", "generous", "hedge", "cutoff")},
        })

    of1_figs = {f"E1_{p}": float(r1["onefact"][i]) for i, p in enumerate(PERIODS)}
    of2_figs = {f"E2_{p}": float(r2["onefact"][i]) for i, p in enumerate(PERIODS)}
    of3_figs = {f"E3_{p}": float(r3["onefact"][i]) for i, p in enumerate(PERIODS)}
    for i, p in enumerate(PERIODS):
        of1_figs[f"E2_{p}"] = float(g2[i]); of1_figs[f"E3_{p}"] = float(g3[i])
        of2_figs[f"E1_{p}"] = float(g1[i]); of2_figs[f"E3_{p}"] = float(g3[i])
        of3_figs[f"E1_{p}"] = float(g1[i]); of3_figs[f"E2_{p}"] = float(g2[i])

    members = {}
    for i, p in enumerate(PERIODS):
        members[p] = {
            "lines": [float(CALLOFF_FEE_M)],
            "truth": float(t_net[i]),
            "golden": float(g_net[i]),
            "family": [float(v[i]) for v in mem_fam],
            "routes": {
                "direct": float(r1["direct"][i] + r2["direct"][i] - r3["direct"][i]),
                "rigorous": float(r1["rigorous"][i] + r2["rigorous"][i] - r3["rigorous"][i]),
            },
        }

    run_routes = {
        "generous": net_map(r1["generous"], r2["generous"], r3["generous"]),
        "calibrated": {"none": "no shipped file observes Winter 2027/28 corridor transfer outages, daily calendar outages, or live ALS/FR co-generator cascades"},
        "hedge": net_map(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": net_map(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s1_10pct": net_map(r1["cutoff_10pct"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s1_18pct": net_map(r1["cutoff_18pct"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s2_drop53": net_map(r1["cutoff"], r2["cutoff_drop53"], r3["cutoff"]),
        "cutoff:s2_fy23": net_map(r1["cutoff"], r2["cutoff_fy23"], r3["cutoff"]),
        "cutoff:s3_sag55": net_map(r1["cutoff"], r2["cutoff"], r3["cutoff_sag55"]),
        "cutoff:s3_sag65": net_map(r1["cutoff"], r2["cutoff"], r3["cutoff_sag65"]),
    }

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "P10_Jan",
            "said_out_loud": "Net-importing demand corridors and net-exporting wind corridors respond in opposite directions to load-transfer shifts, cancelling out in flow-blind averages and regressions.",
            "steps_left": 4,
            "precedents": ["L130", "L127"],
            "sides": {"over": net_map(r1["over"], g2, g3)},
            "one_fact_shortcut": {"members": net_map(r1["onefact"], g2, g3), "figures": of1_figs},
        },
        "S2": {
            "axis": "when",
            "opens": "P08_Nov",
            "said_out_loud": "Four consecutive 52-week drift years and the 53-week FY2026/27 long year shifted operating-week numbers -2 to -6 days against date-anchored Scottish winter grid regimes, so operating-week fits misalign Winter 2027/28.",
            "steps_left": 4,
            "precedents": ["L120", "N20"],
            "sides": {"over": net_map(g1, r2["over"], g3)},
            "one_fact_shortcut": {"members": net_map(g1, r2["onefact"], g3), "figures": of2_figs},
        },
        "S3": {
            "axis": "who",
            "opens": "P12_Mar",
            "said_out_loud": "The planned soft-transfer BSP pilot held distribution voltage steady and reached transmission meters only, omitting live-fault voltage-sag trips across embedded DNO industrial co-generators.",
            "steps_left": 4,
            "precedents": ["L107", "L92"],
            "sides": {"over": net_map(g1, g2, r3["over"])},
            "one_fact_shortcut": {"members": net_map(g1, g2, r3["onefact"]), "figures": of3_figs},
        },
    }

    spec = {
        "task": f"task22 architecture 8: Caledonian Grid Winter 2027/28 condenser call-off (seed {seed})",
        "rubric": "v6",
        "profile": "pairs",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "falsification": {
            "check": "FY2025/26-FY2026/27 held-out live unplanned fault high-wind (wind >= 0.70) minus low-wind (wind <= 0.45) contrast in incremental embedded co-generator cascade loss per fault (MWh/fault, AUTO_RECLOSE minus MANUAL)",
            "observes_target": False,
            "truth": fal3["obs_gap"],
            "golden": fal3["gold_gap"],
            "rivals": {
                "bsp_pilot_only_rigorous": fal3["bsp_only_gap"],
                "flat_annual_mean_shortcut": fal3["flat_gap"],
                "g59_only_cutoff": fal3["g59_only_gap"],
                "gross_overcorrected": fal3["gross_gap"],
            },
        },
        "run_routes": run_routes,
        "steps": {
            "R1": {"title": "Winter 2027/28 HV corridor thermal-overload VoLL exposure (GBP M)", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "Winter 2027/28 date-anchored non-corridor N-1 forced-outage VoLL exposure (GBP M)", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "Winter 2027/28 net ALS/FR interface reliability relief after DNO co-generator cascade (GBP M)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }

    if verbose:
        print(f"Build & fit elapsed: {time.time() - t0:.2f}s  |  Cartesian 3,375-combo flips: {cart_flips}")
        print("\n=== PERIOD SUMMARY (Net VoLL = E1 + E2 - E3 vs GBP 12.00M Call-Off Fee, GBP M) ===")
        hdr = f"{'Period':8s} {'Fee':>5s} {'Truth':>6s} {'Gold':>6s} {'Marg':>6s} {'Sprd':>5s} {'M/S':>5s} {'Call':>8s} {'S1':>6s} {'S2':>6s} {'S3':>6s} {'S1+S2':>6s} {'S1+S3':>6s} {'S2+S3':>6s} {'Reflx':>6s}"
        print(hdr)
        for i, p in enumerate(PERIODS):
            sp = max(abs(v[i] - g_net[i]) for v in mem_fam)
            mg = g_net[i] - CALLOFF_FEE_M
            cs = "EXERCISE" if g_net[i] >= CALLOFF_FEE_M else "NO"
            print(f"{p:8s} {CALLOFF_FEE_M:5.2f} {t_net[i]:6.2f} {g_net[i]:6.2f} {mg:+6.2f} {sp:5.2f} {abs(mg)/sp:5.2f} {cs:>8s} "
                  f"{lattice['S1'][p]:6.2f} {lattice['S2'][p]:6.2f} {lattice['S3'][p]:6.2f} "
                  f"{lattice['S1+S2'][p]:6.2f} {lattice['S1+S3'][p]:6.2f} {lattice['S2+S3'][p]:6.2f} {lattice['S1+S2+S3'][p]:6.2f}")
        ex = [PERIODS[i] for i in range(NP) if g_net[i] >= CALLOFF_FEE_M]
        print(f"Golden call: Exercise {', '.join(ex)} -> GBP {len(ex) * CALLOFF_FEE_M:.2f}M total standby commitment")

        def _pstep(title, tv, gv, fv, rd, sfigs):
            print(f"\n=== {title} (GBP M) ===")
            print(f"{'Route':16s} " + " ".join(f"{p:>8s}" for p in PERIODS) + "  in_band")
            def _cnt(vec):
                return sum(1 for j, f in enumerate(sfigs) if corelib._earned_v6(f, float(vec[j])))
            print(f"{'truth':16s} " + " ".join(f"{x:8.3f}" for x in tv) + f"  {_cnt(tv)}/5")
            print(f"{'golden':16s} " + " ".join(f"{x:8.3f}" for x in gv) + f"  {_cnt(gv)}/5")
            fa = np.vstack(fv)
            print(f"{'family min':16s} " + " ".join(f"{x:8.3f}" for x in fa.min(axis=0)))
            print(f"{'family max':16s} " + " ".join(f"{x:8.3f}" for x in fa.max(axis=0)))
            print(f"{'band lo':16s} " + " ".join(f"{f['band'][0]:8.3f}" for f in sfigs))
            print(f"{'band hi':16s} " + " ".join(f"{f['band'][1]:8.3f}" for f in sfigs))
            for k, vec in rd.items():
                print(f"{k:16s} " + " ".join(f"{x:8.3f}" for x in vec) + f"  {_cnt(vec)}/5")

        _pstep("STEP 1: HV Corridor Thermal-Overload VoLL E1", w1["truth"], g1, f1_fam16, r1, figures[0:5])
        _pstep("STEP 2: Date-Anchored Non-Corridor Forced-Outage VoLL E2", w2["truth"], g2, f2_fam16, r2, figures[5:10])
        _pstep("STEP 3: Net ALS/FR Interface Reliability Relief E3", w3["truth"], g3, f3_fam16, r3, figures[10:15])

        print("\n=== FALSIFICATION CHECKS (ALL 3 STEPS, 100% HISTORICAL, ZERO WINTER 2027/28 DATA) ===")
        print(f"F1 (Step 1, FY25/26-FY26/27 stressing vs relieving log-EUE gap): obs={fal1['obs_gap']:.4f}, "
              f"golden={fal1['golden_gap']:.4f}, rigorous_no_r={fal1['rigorous_gap']:.4f} | pooled delta t={fal1['pooled_delta_t']:+.2f}")
        print(f"F2 (Step 2, held-out FY2026/27 P08-P12 MAE, GBP M): golden_deconv={fal2['gold_mae']:.3f}, "
              f"rigorous_opweek={fal2['rig_mae']:.3f}, shift_1wk={fal2['shift_mae']:.3f}")
        print(f"F3 (Step 3, FY25/26-FY26/27 high-minus-low wind live fault inc. cogen MWh/fault): obs={fal3['obs_gap']:.3f}, "
              f"golden={fal3['gold_gap']:.3f}, bsp_only={fal3['bsp_only_gap']:.3f}, flat_avg={fal3['flat_gap']:.3f}, "
              f"g59_only={fal3['g59_only_gap']:.3f}, gross={fal3['gross_gap']:.3f}")
        print(f"Step 3 gross BSP relief (GBP M): {[round(float(x), 3) for x in w3['truth_bsp']]} | "
              f"Reader 2 inc. cogen offset (GBP M): {[round(float(x), 3) for x in w3['truth_dcg']]}")
        print()

    return spec


if __name__ == "__main__":
    spec = build_all()
    sys.exit(corelib.run(spec))
