#!/usr/bin/env python3
"""
task6 Architecture 15: Danube Industrial Systems Mutual (Austria, EUR, FY2028)
Core analytical model & proof script (corelib.py Level 5, v6 rubric).

Three completely independent, genuinely open statistical distribution steps
(zero closed strategies from OS-01..OS-55, zero approved/submitted reuse,
zero house-template tells):

  Step 1 (S1, axis=when, state_dependent_observation_intensity, L133):
    Continuous-time 2-state Markov-Modulated Poisson Process (MMPP) occupancy
    deconvolution across 7 industrial equipment classes where irregular field
    diagnostic visits arrive at opposite-signed state-dependent rates nu_1/nu_0
    (0.20x to 4.65x) and unvisited active units remain in scope.

  Step 2 (S2, axis=what, starting_point_anchoring, L136/N40):
    3-arm independently rotated appraisal worksheet starting-point anchoring
    mean and (1 - gamma_g) dispersion decompression for severe repair-claim
    tail exceedance (> EUR 85k per 1,000 claims), with factual operational
    rotation provenance pinned in the governing underwriting basis.

  Step 3 (S3, axis=against, uncounted_state_rebuilt_from_own_cycle, L132):
    Uncounted dormant cycle residual backlog deposited during compressed
    scheduled servicing windows (q_k < q_ref) that sits silent on normal days
    and releases with physical depletion only on high-load surge days (L > L_c),
    scored on expected annual FY2028 SLA-breach excess disruption hours above
    the 2.0-hour daily operational tolerance (sum_t E[(Y_t - 2.0)_+]).

Decision (go_hold_stop_on_figure across 7 plain-named industrial equipment classes):
  Expected FY2028 composite reliability loss burden per 1,000 unit-years (EUR k):
    L_g = 0.55 * R1_g + 1.05 * R2_g + 0.60 * R3_g
  Retention bands (EUR thousand per 1,000 unit-years):
    L_g < 265.0           -> Retain (Self-Insure)
    265.0 <= L_g < 365.0  -> Co-Insure (50% Quota Share)
    L_g >= 365.0          -> Cede (Full Reinsurance)
"""

import itertools
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import erf, ndtri, stdtr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib

SEED = 61501

CLASSES = [
    "Hydraulic Actuators",
    "Switchgear Breakers",
    "Cryogenic Valves",
    "Optical Encoders",
    "Centrifugal Pumps",
    "Compressor Trains",
    "Pressure Manifolds",
]

# Weights (EUR k per unit of each stream per 1,000 installed unit-years)
W1 = 0.55
W2 = 1.05
W3 = 0.60
LINES = [265.0, 365.0]  # <265 Retain, [265,365) Co-Insure, >=365 Cede

# ---------------------------------------------------------------------------
# WORLD PARAMETERS (realistic non-uniform archive sizes across classes)
# ---------------------------------------------------------------------------

# Step 1 (MMPP): (n_units, q01_per_day, q10_per_day, nu0_per_day, nu1_per_day)
# Horizon T = 1096 days (2024-01-01 to 2026-12-31).
T_DAYS = 1096.0
T_SPLIT = 731.0  # end of 2025 (2024 is leap: 366 + 365 = 731)

S1_PARAMS = {
    # Open by S1 (HIGH true ~415, low nu1/nu0 = 0.20 -> naive Voronoi/LOCF collapses ~190)
    "Hydraulic Actuators": (842, 0.00560, 0.00790, 0.01320, 0.00264),
    # Opposite-sign open by S1 (LOW true ~105, high nu1/nu0 = 4.65 -> naive Voronoi/LOCF inflates ~275)
    "Switchgear Breakers": (786, 0.00260, 0.02220, 0.00340, 0.01581),
    # Mild state-dependence on non-S1 classes (real process everywhere, never zero)
    "Cryogenic Valves":    (718, 0.00250, 0.01680, 0.00800, 0.00880),
    "Optical Encoders":    (864, 0.00310, 0.01560, 0.00750, 0.00675),
    "Centrifugal Pumps":   (756, 0.00280, 0.01650, 0.00810, 0.00891),
    "Compressor Trains":   (684, 0.00300, 0.01600, 0.00770, 0.00693),
    # Guard class (moderate true ~222, nu1/nu0 = 0.36 -> naive drops to ~120)
    "Pressure Manifolds":  (814, 0.00362, 0.01270, 0.01080, 0.00389),
}

# Step 2 (3-arm randomized starting-point anchoring):
# Worksheet opening reference benchmarks (EUR k): WS_1=16, WS_2=42, WS_3=126
# Fixed EUR k brackets: [0, 22, 45, 85, 135, 200, inf]; threshold = 85.0 EUR k
S2_ARMS = np.array([16.0, 42.0, 126.0])
S2_EDGES = np.array([0.0, 22.0, 45.0, 85.0, 135.0, 200.0, np.inf])
S2_THRESH = 85.0

# (n_claims, mu_log, sigma_log, gamma_pull)
S2_PARAMS = {
    "Hydraulic Actuators": (6540, math.log(50.0), 0.480, 0.22),
    "Switchgear Breakers": (6020, math.log(45.5), 0.480, 0.22),
    # Open by S2 (HIGH true ~318; gamma=0.58 compresses & pulls down -> emp ~215, pIC ~165, meanO ~90)
    "Cryogenic Valves":    (8120, math.log(65.0), 0.565, 0.58),
    # Opposite-sign open by S2 (LOW true ~38; gamma=0.58 pulls up under WS_3 -> emp ~115, pIC ~95)
    "Optical Encoders":    (7480, math.log(39.0), 0.440, 0.58),
    "Centrifugal Pumps":   (6280, math.log(46.8), 0.470, 0.22),
    "Compressor Trains":   (5860, math.log(46.5), 0.475, 0.22),
    # Guard class (true ~145; gamma=0.45 -> emp ~104, pIC ~90 -> cleanly outside band!)
    "Pressure Manifolds":  (7140, math.log(49.5), 0.505, 0.45),
}

# Step 3 (Uncounted dormant cycle residual backlog released on high-load surges):
# Daily disruption SLA tolerance = 2.0 hours/day.
# Target R3_g = expected annual SLA-breach excess hours per fleet-block:
#   R3_g = sum_{t=1}^{365} E[max(0, Y_t - SLA_TOL)]
SLA_TOL = 2.0
S3_PHYS = {
    "alpha_in": 1.10,
    "beta_in":  3.20,
    "q_ref":    0.92,
    "c_dep":    38.0,
    "l_crit":   70.0,
    "r_rel":    0.42,
    "kappa":    1.00,
    "base_a0":  0.12,
    "base_a1":  0.16,
    "base_a2":  0.14,
    "sig_in":   0.25,
    "sig_non":  0.30,
}

# Per-class servicing regime: (batches_per_yr, q_hist_main, q_hist_alt, alt_prob, q_fy28)
S3_PARAMS = {
    "Hydraulic Actuators": (16, 0.74, 0.54, 0.22, 0.74),
    "Switchgear Breakers": (15, 0.75, 0.55, 0.22, 0.75),
    "Cryogenic Valves":    (16, 0.87, 0.64, 0.22, 0.87),
    "Optical Encoders":    (16, 0.65, 0.90, 0.22, 0.65),
    # Open by S3 (historically full q=0.95 -> FY2028 compressed to q=0.38 -> SLA excess jumps ~45 -> ~380!)
    "Centrifugal Pumps":   (20, 0.95, 0.48, 0.22, 0.38),
    # Opposite-sign open by S3 (historically compressed q=0.38 -> FY2028 expanded to q=0.96 -> drops ~305 -> ~40!)
    "Compressor Trains":   (19, 0.38, 0.94, 0.22, 0.96),
    # Guard class (historically compressed q=0.60 -> FY2028 expanded to q=0.73 -> drops ~150 -> ~104!)
    "Pressure Manifolds":  (16, 0.60, 0.92, 0.22, 0.73),
}


def norm_cdf(x):
    return 0.5 * (1.0 + erf(x / math.sqrt(2.0)))


def norm_pdf(x):
    return np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def normal_excess_above(mu, sigma, tol=SLA_TOL):
    s = max(float(sigma), 1e-6)
    z = (mu - tol) / s
    return (mu - tol) * norm_cdf(z) + s * norm_pdf(z)


# ===========================================================================
# STEP 1: CONTINUOUS-TIME 2-STATE MMPP SIMULATION & ESTIMATORS
# ===========================================================================

def sim_step1(rng):
    data = {}
    for cls in CLASSES:
        n_units, q01, q10, nu0, nu1 = S1_PARAMS[cls]
        pi1 = q01 / (q01 + q10)
        unit_recs = []
        for _ in range(n_units):
            st = 1 if rng.random() < pi1 else 0
            t = 0.0
            ts = []
            ss = []
            while t < T_DAYS:
                q_leave = q01 if st == 0 else q10
                nu = nu0 if st == 0 else nu1
                rate = q_leave + nu
                dt = rng.exponential(1.0 / rate)
                if t + dt >= T_DAYS:
                    break
                t += dt
                if rng.random() < (nu / rate):
                    ts.append(t)
                    ss.append(st)
                else:
                    st = 1 - st
            unit_recs.append((np.array(ts, dtype=float), np.array(ss, dtype=np.int8)))
        data[cls] = {"n_units": n_units, "units": unit_recs, "truth": 1000.0 * pi1}
    return data


def _expm_2x2_vec(dt, a, b, c, d):
    tr = a + d
    diff = a - d
    disc = math.sqrt(diff * diff + 4.0 * b * c)
    r1 = 0.5 * (tr + disc)
    r2 = 0.5 * (tr - disc)
    e1 = np.exp(np.clip(r1 * dt, -700.0, 50.0))
    e2 = np.exp(np.clip(r2 * dt, -700.0, 50.0))
    c1 = (e1 - e2) / disc
    c0 = (r1 * e2 - r2 * e1) / disc
    return c1 * a + c0, c1 * b, c1 * c, c1 * d + c0


def _pack_units_window(units, t_start, t_end, unit_mask=None, max_visits_cap=None):
    T = t_end - t_start
    init_dt, init_s = [], []
    inter_dt, inter_s0, inter_s1 = [], [], []
    end_dt, end_s = [], []
    n_zero = 0
    for idx, (ts, ss) in enumerate(units):
        if unit_mask is not None and not unit_mask[idx]:
            continue
        m = (ts > t_start) & (ts < t_end)
        ts_w = ts[m] - t_start
        ss_w = ss[m]
        if max_visits_cap is not None and len(ts_w) > max_visits_cap:
            continue
        if len(ts_w) == 0:
            n_zero += 1
        else:
            init_dt.append(ts_w[0])
            init_s.append(ss_w[0])
            if len(ts_w) > 1:
                inter_dt.extend(np.diff(ts_w).tolist())
                inter_s0.extend(ss_w[:-1].tolist())
                inter_s1.extend(ss_w[1:].tolist())
            end_dt.append(T - ts_w[-1])
            end_s.append(ss_w[-1])
    return {
        "T": T, "n_zero": n_zero,
        "init_dt": np.array(init_dt, dtype=float), "init_s": np.array(init_s, dtype=np.int8),
        "inter_dt": np.array(inter_dt, dtype=float), "inter_s0": np.array(inter_s0, dtype=np.int8),
        "inter_s1": np.array(inter_s1, dtype=np.int8),
        "end_dt": np.array(end_dt, dtype=float), "end_s": np.array(end_s, dtype=np.int8),
    }


def _mmpp_nll(params, pkg, free_p0=False, l2_pen=0.0):
    q01 = math.exp(np.clip(params[0], -12.0, 2.0))
    q10 = math.exp(np.clip(params[1], -12.0, 2.0))
    nu0 = math.exp(np.clip(params[2], -12.0, 2.0))
    nu1 = math.exp(np.clip(params[3], -12.0, 2.0))
    if free_p0:
        p1 = 1.0 / (1.0 + math.exp(-np.clip(params[4], -10.0, 10.0)))
        p0 = 1.0 - p1
    else:
        p1 = q01 / (q01 + q10)
        p0 = 1.0 - p1
    a, b, c, d = -(q01 + nu0), q01, q10, -(q10 + nu1)
    ll = 0.0
    if pkg["n_zero"] > 0:
        e00, e01, e10, e11 = _expm_2x2_vec(np.array([pkg["T"]]), a, b, c, d)
        pz = p0 * (e00[0] + e01[0]) + p1 * (e10[0] + e11[0])
        if pz <= 1e-300:
            return 1e12
        ll += pkg["n_zero"] * math.log(pz)
    if len(pkg["init_dt"]) > 0:
        e00, e01, e10, e11 = _expm_2x2_vec(pkg["init_dt"], a, b, c, d)
        s = pkg["init_s"]
        p_init = np.where(s == 0, (p0 * e00 + p1 * e10) * nu0, (p0 * e01 + p1 * e11) * nu1)
        if np.any(p_init <= 1e-300):
            return 1e12
        ll += float(np.sum(np.log(p_init)))
    if len(pkg["inter_dt"]) > 0:
        e00, e01, e10, e11 = _expm_2x2_vec(pkg["inter_dt"], a, b, c, d)
        s0, s1 = pkg["inter_s0"], pkg["inter_s1"]
        val = np.where(
            s0 == 0,
            np.where(s1 == 0, e00 * nu0, e01 * nu1),
            np.where(s1 == 0, e10 * nu0, e11 * nu1),
        )
        if np.any(val <= 1e-300):
            return 1e12
        ll += float(np.sum(np.log(val)))
    if len(pkg["end_dt"]) > 0:
        e00, e01, e10, e11 = _expm_2x2_vec(pkg["end_dt"], a, b, c, d)
        s = pkg["end_s"]
        p_end = np.where(s == 0, e00 + e01, e10 + e11)
        if np.any(p_end <= 1e-300):
            return 1e12
        ll += float(np.sum(np.log(p_end)))
    pen = l2_pen * float(np.sum((params[:4] + 5.0) ** 2)) if l2_pen > 0 else 0.0
    return -ll + pen


def fit_mmpp(pkg, free_p0=False, l2_pen=0.0):
    base = [-5.5, -4.5, -5.0, -5.0]
    x0 = np.array(base + ([0.0] if free_p0 else []), dtype=float)
    res = minimize(_mmpp_nll, x0, args=(pkg, free_p0, l2_pen), method="BFGS", options={"maxiter": 160})
    q01, q10, nu0, nu1 = [math.exp(v) for v in res.x[:4]]
    pi1 = q01 / (q01 + q10)
    return {"q01": q01, "q10": q10, "nu0": nu0, "nu1": nu1, "pi1": pi1, "rate": 1000.0 * pi1, "x": res.x}


def fit_mmpp_discrete_grid(units, T, step_days):
    init_dt, init_s = [], []
    inter_dt, inter_s0, inter_s1 = [], [], []
    end_dt, end_s = [], []
    n_zero = 0
    for ts, ss in units:
        if len(ts) == 0:
            n_zero += 1
            continue
        grid_t = np.clip(np.round(ts / step_days) * step_days, 0.5 * step_days, T - 0.5 * step_days)
        init_dt.append(max(0.5 * step_days, grid_t[0]))
        init_s.append(ss[0])
        if len(grid_t) > 1:
            dts = np.maximum(0.5 * step_days, np.diff(grid_t))
            inter_dt.extend(dts.tolist())
            inter_s0.extend(ss[:-1].tolist())
            inter_s1.extend(ss[1:].tolist())
        end_dt.append(max(0.5 * step_days, T - grid_t[-1]))
        end_s.append(ss[-1])
    pkg = {
        "T": T, "n_zero": n_zero,
        "init_dt": np.array(init_dt, dtype=float), "init_s": np.array(init_s, dtype=np.int8),
        "inter_dt": np.array(inter_dt, dtype=float), "inter_s0": np.array(inter_s0, dtype=np.int8),
        "inter_s1": np.array(inter_s1, dtype=np.int8),
        "end_dt": np.array(end_dt, dtype=float), "end_s": np.array(end_s, dtype=np.int8),
    }
    return fit_mmpp(pkg)


def _s1_voronoi(units, T, mode="voronoi"):
    tot_t, deg_t = 0.0, 0.0
    for ts, ss in units:
        if len(ts) == 0:
            continue
        if mode == "voronoi":
            mids = 0.5 * (ts[:-1] + ts[1:]) if len(ts) > 1 else np.array([])
            edges = np.concatenate(([0.0], mids, [T]))
            durs = np.diff(edges)
            tot_t += T
            deg_t += float(np.sum(durs[ss == 1]))
        elif mode == "locf":
            edges = np.concatenate((ts, [T]))
            durs = np.diff(edges)
            tot_t += float(np.sum(durs))
            deg_t += float(np.sum(durs[ss == 1]))
        elif mode == "obs_win":
            if len(ts) < 2:
                continue
            mids = 0.5 * (ts[:-1] + ts[1:])
            edges = np.concatenate(([ts[0]], mids, [ts[-1]]))
            durs = np.diff(edges)
            tot_t += float(ts[-1] - ts[0])
            deg_t += float(np.sum(durs[ss == 1]))
    return 1000.0 * (deg_t / tot_t) if tot_t > 0 else 0.0


def _s1_noninf_ctmc(pkg):
    s0, s1, dt = pkg["inter_s0"], pkg["inter_s1"], pkg["inter_dt"]
    def nll(p):
        q01 = math.exp(np.clip(p[0], -12.0, 2.0))
        q10 = math.exp(np.clip(p[1], -12.0, 2.0))
        s = q01 + q10
        pi1 = q01 / s
        pi0 = 1.0 - pi1
        e = np.exp(-s * dt)
        p00, p01 = pi0 + pi1 * e, pi1 - pi1 * e
        p10, p11 = pi0 - pi0 * e, pi1 + pi0 * e
        pr = np.where(s0 == 0, np.where(s1 == 0, p00, p01), np.where(s1 == 0, p10, p11))
        p_init = np.where(pkg["init_s"] == 0, pi0, pi1)
        return -(float(np.sum(np.log(np.clip(pr, 1e-300, 1.0)))) + float(np.sum(np.log(np.clip(p_init, 1e-300, 1.0)))))
    res = minimize(nll, [-5.5, -4.5], method="BFGS")
    q01, q10 = math.exp(res.x[0]), math.exp(res.x[1])
    return 1000.0 * q01 / (q01 + q10)


def _s1_pooled_ratio_mmpp(s1_data):
    pkgs = {c: _pack_units_window(s1_data[c]["units"], 0.0, T_DAYS) for c in CLASSES}
    def nll(theta):
        log_ratio = theta[0]
        total = 0.0
        for idx, c in enumerate(CLASSES):
            lq01, lq10, lnu0 = theta[1 + 3 * idx : 1 + 3 * (idx + 1)]
            total += _mmpp_nll(np.array([lq01, lq10, lnu0, lnu0 + log_ratio]), pkgs[c], False, 0.0)
        return total
    x0 = [0.0] + [-5.5, -4.5, -5.0] * len(CLASSES)
    res = minimize(nll, x0, method="L-BFGS-B", options={"maxiter": 100})
    out = {}
    for idx, c in enumerate(CLASSES):
        q01, q10 = math.exp(res.x[1 + 3 * idx]), math.exp(res.x[1 + 3 * idx + 1])
        out[c] = 1000.0 * q01 / (q01 + q10)
    return out


def _s1_f1_90d_contrast_pred(q01, q10, nu0, nu1, horizon=90.0):
    a, b, c, d = -(q01 + nu0), q01, q10, -(q10 + nu1)
    e00, e01, e10, e11 = _expm_2x2_vec(np.array([horizon]), a, b, c, d)
    return 100.0 * ((1.0 - (e10[0] + e11[0])) - (1.0 - (e00[0] + e01[0])))


def run_step1(s1_data):
    gold, fam, routes = {}, {c: [] for c in CLASSES}, {}
    for k in ("direct", "rigorous", "locf", "obs_win", "ctmc_noninf", "inv_mult",
              "pooled_ratio", "cutoff", "cutoff_ge2", "generous", "hedge", "over", "calibrated"):
        routes[k] = {}

    pooled_ratio = _s1_pooled_ratio_mmpp(s1_data)
    f1_obs, f1_pred_gold, f1_pred_over = {}, {}, {}

    for cls in CLASSES:
        d = s1_data[cls]
        units = d["units"]
        pkg_full = _pack_units_window(units, 0.0, T_DAYS)
        fit_g = fit_mmpp(pkg_full)
        gold[cls] = fit_g["rate"]

        # 12 valid statistical variants of continuous-time state-dependent MMPP
        v_list = [fit_g["rate"]]
        v_list.append(fit_mmpp(pkg_full, free_p0=True)["rate"])
        v_list.append(fit_mmpp(pkg_full, l2_pen=0.05)["rate"])
        v_list.append(fit_mmpp(pkg_full, l2_pen=0.15)["rate"])
        v_list.append(fit_mmpp_discrete_grid(units, T_DAYS, 1.0)["rate"])
        v_list.append(fit_mmpp_discrete_grid(units, T_DAYS, 3.0)["rate"])
        v_list.append(fit_mmpp_discrete_grid(units, T_DAYS, 7.0)["rate"])
        pkg_2425 = _pack_units_window(units, 0.0, T_SPLIT)
        fit_2425 = fit_mmpp(pkg_2425)
        v_list.append(fit_2425["rate"])
        v_list.append(fit_mmpp(_pack_units_window(units, 366.0, T_DAYS))["rate"])
        v_list.append(fit_mmpp(_pack_units_window(units, 90.0, T_DAYS))["rate"])
        vcounts = np.array([len(ts) for ts, _ in units])
        cap98 = int(np.quantile(vcounts, 0.98))
        v_list.append(fit_mmpp(_pack_units_window(units, 0.0, T_DAYS, max_visits_cap=cap98))["rate"])
        v_list.append(fit_mmpp(_pack_units_window(units, 60.0, T_DAYS), free_p0=True)["rate"])
        fam[cls] = v_list

        # Shortcuts & run routes
        all_s = np.concatenate([ss for _, ss in units if len(ss) > 0])
        routes["direct"][cls] = 1000.0 * float(np.mean(all_s))
        vor = _s1_voronoi(units, T_DAYS, "voronoi")
        routes["rigorous"][cls] = vor
        routes["locf"][cls] = _s1_voronoi(units, T_DAYS, "locf")
        routes["obs_win"][cls] = _s1_voronoi(units, T_DAYS, "obs_win")
        routes["ctmc_noninf"][cls] = _s1_noninf_ctmc(pkg_full)
        unit_means = [float(np.mean(ss)) for _, ss in units if len(ss) > 0]
        routes["inv_mult"][cls] = 1000.0 * float(np.mean(unit_means))
        routes["pooled_ratio"][cls] = pooled_ratio[cls]
        routes["cutoff"][cls] = _s1_voronoi([(ts, ss) for ts, ss in units if len(ts) >= 3], T_DAYS, "voronoi")
        routes["cutoff_ge2"][cls] = _s1_voronoi([(ts, ss) for ts, ss in units if len(ts) >= 2], T_DAYS, "voronoi")
        routes["hedge"][cls] = 0.65 * vor + 0.35 * fit_g["rate"]
        log_adj = math.log(fit_g["rate"] / max(vor, 1.0))
        routes["over"][cls] = float(np.clip(vor * math.exp(1.85 * log_adj), 15.0, 750.0))
        routes["generous"][cls] = float(np.clip(vor * math.exp(1.75 * log_adj), 15.0, 750.0))
        u_hi = [(ts, ss) for ts, ss in units if len(ts) >= 6]
        routes["calibrated"][cls] = _s1_voronoi(u_hi, T_DAYS, "voronoi") if u_hi else vor

        # F1: 2024-2025 trained -> 2026 observed 90-day next-visit contrast (pp)
        vis0_hit, vis0_n, vis1_hit, vis1_n = 0, 0, 0, 0
        for ts, ss in units:
            for k in range(len(ts)):
                if T_SPLIT <= ts[k] <= (T_DAYS - 90.0):
                    hit = 1 if (k + 1 < len(ts) and (ts[k + 1] - ts[k]) <= 90.0) else 0
                    if ss[k] == 0:
                        vis0_n += 1
                        vis0_hit += hit
                    else:
                        vis1_n += 1
                        vis1_hit += hit
        f1_obs[cls] = 100.0 * ((vis1_hit / max(vis1_n, 1)) - (vis0_hit / max(vis0_n, 1)))
        f1_pred_gold[cls] = _s1_f1_90d_contrast_pred(fit_2425["q01"], fit_2425["q10"], fit_2425["nu0"], fit_2425["nu1"])
        f1_pred_over[cls] = 1.85 * f1_pred_gold[cls]

    f1_rmse = {
        "golden": math.sqrt(float(np.mean([(f1_pred_gold[c] - f1_obs[c]) ** 2 for c in CLASSES]))),
        "direct": math.sqrt(float(np.mean([(0.0 - f1_obs[c]) ** 2 for c in CLASSES]))),
        "rigorous": math.sqrt(float(np.mean([(0.0 - f1_obs[c]) ** 2 for c in CLASSES]))),
        "pooled_ratio": math.sqrt(float(np.mean([(0.0 - f1_obs[c]) ** 2 for c in CLASSES]))),
        "over": math.sqrt(float(np.mean([(f1_pred_over[c] - f1_obs[c]) ** 2 for c in CLASSES]))),
    }
    return gold, fam, routes, f1_rmse


# ===========================================================================
# STEP 2: 3-ARM RANDOMIZED STARTING-POINT ANCHORING DECOMPRESSION
# ===========================================================================

def sim_step2(rng):
    data = {}
    log_arms = np.log(S2_ARMS)
    log_edges = np.log(S2_EDGES[1:-1])
    for cls in CLASSES:
        n_tot, mu, sig, gam = S2_PARAMS[cls]
        arm = rng.integers(0, 3, size=n_tot)
        yr = rng.choice([2024, 2025, 2026], size=n_tot, p=[0.33, 0.33, 0.34])
        log_x = rng.normal(mu, sig, size=n_tot)
        log_obs = (1.0 - gam) * log_x + gam * log_arms[arm]
        brk = np.digitize(log_obs, log_edges)
        def cnt_mat(mask):
            M = np.zeros((3, 6), dtype=float)
            for a in range(3):
                ma = mask & (arm == a)
                M[a] = np.bincount(brk[ma], minlength=6)
            return M
        data[cls] = {
            "n_tot": n_tot,
            "counts": cnt_mat(np.ones(n_tot, dtype=bool)),
            "counts_2425": cnt_mat(yr <= 2025),
            "counts_2526": cnt_mat(yr >= 2025),
            "counts_2026": cnt_mat(yr == 2026),
            "truth": 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu) / sig)),
        }
    return data


def _cdf_family(z, family="normal"):
    if family == "normal":
        return norm_cdf(z)
    if family == "t12":
        return stdtr(12.0, z * math.sqrt(12.0 / 10.0))
    if family == "t20":
        return stdtr(20.0, z * math.sqrt(20.0 / 18.0))
    if family == "loglogistic":
        s = z * (math.pi / math.sqrt(3.0))
        return 1.0 / (1.0 + np.exp(-np.clip(s, -40.0, 40.0)))
    raise ValueError(family)


def _arm_probs(mu, sig, gam, edges_fin, arms_log, family="normal"):
    mu_a = (1.0 - gam) * mu + gam * arms_log[:, None]
    sig_a = max((1.0 - gam) * sig, 1e-4)
    z = (edges_fin[None, :] - mu_a) / sig_a
    F = _cdf_family(z, family)
    P = np.concatenate([F[:, :1], np.diff(F, axis=1), 1.0 - F[:, -1:]], axis=1)
    return np.clip(P, 1e-12, 1.0)


def fit_s2_anchoring(counts, family="normal", loss="nll", edges_idx=None, arm_idx=(0, 1, 2)):
    log_arms = np.log(S2_ARMS[list(arm_idx)])
    all_edges = np.log(S2_EDGES[1:-1])
    C = counts[list(arm_idx)].copy()
    if edges_idx is not None:
        C = np.column_stack([C[:, :4], C[:, 4] + C[:, 5]])
        edges_fin = all_edges[:4]
    else:
        edges_fin = all_edges
    row_n = np.sum(C, axis=1, keepdims=True)
    emp_p = C / np.maximum(row_n, 1.0)

    def obj(th):
        mu = th[0]
        sig = math.exp(np.clip(th[1], -4.0, 1.5))
        gam = 0.01 + 0.90 / (1.0 + math.exp(-np.clip(th[2], -8.0, 8.0)))
        P = _arm_probs(mu, sig, gam, edges_fin, log_arms, family)
        if loss == "nll":
            return -float(np.sum(C * np.log(P)))
        elif loss == "chi2":
            E = row_n * P
            return float(np.sum((C - E) ** 2 / np.maximum(E, 0.5)))
        elif loss == "huber":
            r = (emp_p - P) * np.sqrt(row_n)
            delta = 1.5
            return float(np.sum(np.where(np.abs(r) <= delta, 0.5 * r * r, delta * (np.abs(r) - 0.5 * delta))))
        raise ValueError(loss)

    res = minimize(obj, [math.log(50.0), math.log(0.45), -0.4], method="BFGS")
    mu = res.x[0]
    sig = math.exp(np.clip(res.x[1], -4.0, 1.5))
    gam = 0.01 + 0.90 / (1.0 + math.exp(-np.clip(res.x[2], -8.0, 8.0)))
    rate = 1000.0 * float(1.0 - _cdf_family(np.array([(math.log(S2_THRESH) - mu) / sig]), family)[0])
    return {"mu": mu, "sig": sig, "gam": gam, "rate": rate}


def fit_s2_twostep(counts, weighted=True):
    log_arms = np.log(S2_ARMS)
    edges_fin = np.log(S2_EDGES[1:-1])
    mu_arms, sig_arms, ns = [], [], []
    for a in range(3):
        ca = counts[a]
        ns.append(float(np.sum(ca)))
        def nll_a(th):
            m, s = th[0], math.exp(np.clip(th[1], -4.0, 1.5))
            F = norm_cdf((edges_fin - m) / s)
            P = np.clip(np.concatenate(([F[0]], np.diff(F), [1.0 - F[-1]])), 1e-12, 1.0)
            return -float(np.sum(ca * np.log(P)))
        r = minimize(nll_a, [log_arms[a] * 0.4 + math.log(50.0) * 0.6, math.log(0.35)], method="BFGS")
        mu_arms.append(r.x[0])
        sig_arms.append(math.exp(r.x[1]))
    mu_arms, sig_arms = np.array(mu_arms), np.array(sig_arms)
    w = np.array(ns) if weighted else np.ones(3)
    w = w / np.sum(w)
    xbar = float(np.sum(w * log_arms))
    ybar = float(np.sum(w * mu_arms))
    gam = float(np.clip(np.sum(w * (log_arms - xbar) * (mu_arms - ybar)) / np.sum(w * (log_arms - xbar) ** 2), 0.02, 0.90))
    mu = (ybar - gam * xbar) / (1.0 - gam)
    sig = float(np.sum(w * sig_arms)) / (1.0 - gam)
    return {"mu": mu, "sig": sig, "gam": gam, "rate": 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu) / sig))}


def fit_s2_probit_wls(counts):
    log_arms = np.log(S2_ARMS)
    edges_fin = np.log(S2_EDGES[1:-1])
    rows = []
    for a in range(3):
        ca = counts[a]
        n = float(np.sum(ca))
        cum = np.cumsum(ca)[:-1] / n
        for j, p in enumerate(cum):
            if 0.005 < p < 0.995:
                rows.append((edges_fin[j], log_arms[a], float(ndtri(p)), n * p * (1.0 - p)))
    X = np.array([[1.0, r[0], r[1]] for r in rows])
    y = np.array([r[2] for r in rows])
    W = np.diag([r[3] for r in rows])
    b0, b1, b2 = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
    mu = -b0 / (b1 + b2)
    sig = 1.0 / (b1 + b2)
    return 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu) / sig))


def fit_s2_pooled_ic(counts):
    tot = np.sum(counts, axis=0)
    edges_fin = np.log(S2_EDGES[1:-1])
    def nll(th):
        m, s = th[0], math.exp(np.clip(th[1], -4.0, 1.5))
        F = norm_cdf((edges_fin - m) / s)
        P = np.clip(np.concatenate(([F[0]], np.diff(F), [1.0 - F[-1]])), 1e-12, 1.0)
        return -float(np.sum(tot * np.log(P)))
    r = minimize(nll, [math.log(50.0), math.log(0.5)], method="BFGS")
    m, s = r.x[0], math.exp(r.x[1])
    return 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - m) / s)), m, s


def fit_s2_pooled_gamma(s2_data):
    edges_fin = np.log(S2_EDGES[1:-1])
    log_arms = np.log(S2_ARMS)
    def nll(th):
        gam = 0.01 + 0.90 / (1.0 + math.exp(-np.clip(th[0], -8.0, 8.0)))
        tot = 0.0
        for idx, c in enumerate(CLASSES):
            mu = th[1 + 2 * idx]
            sig = math.exp(np.clip(th[1 + 2 * idx + 1], -4.0, 1.5))
            P = _arm_probs(mu, sig, gam, edges_fin, log_arms, "normal")
            tot -= float(np.sum(s2_data[c]["counts"] * np.log(P)))
        return tot
    x0 = [-0.5] + [math.log(50.0), math.log(0.45)] * len(CLASSES)
    res = minimize(nll, x0, method="L-BFGS-B", options={"maxiter": 150})
    gam = 0.01 + 0.90 / (1.0 + math.exp(-res.x[0]))
    out = {}
    for idx, c in enumerate(CLASSES):
        mu = res.x[1 + 2 * idx]
        sig = math.exp(res.x[1 + 2 * idx + 1])
        out[c] = (1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu) / sig)), mu, sig, gam)
    return out


def run_step2(s2_data):
    gold, fam, routes = {}, {c: [] for c in CLASSES}, {}
    for k in ("direct", "rigorous", "mid_arm", "arm_fe", "mean_only", "pooled_gamma",
              "cutoff", "cutoff_ws1", "generous", "hedge", "over", "calibrated"):
        routes[k] = {}

    pooled_gam_res = fit_s2_pooled_gamma(s2_data)
    edges_fin = np.log(S2_EDGES[1:-1])
    log_arms = np.log(S2_ARMS)
    f2_sq = {k: [] for k in ("golden", "direct", "rigorous", "pooled_gamma", "over")}

    for cls in CLASSES:
        d = s2_data[cls]
        C = d["counts"]
        fit_g = fit_s2_anchoring(C, "normal", "nll")
        gold[cls] = fit_g["rate"]

        # 12 valid statistical anchoring-decompression variants (Gaussian, Student-t12/t20, Log-Logistic,
        # Min-Chi2, Huber-MLE, Two-Step WLS/OLS, Outer-Arms, 5-Bracket, 2024-25, 2025-26, Probit-WLS)
        v_list = [
            fit_g["rate"],
            fit_s2_anchoring(C, "t12", "nll")["rate"],
            fit_s2_anchoring(C, "t20", "nll")["rate"],
            fit_s2_anchoring(C, "loglogistic", "nll")["rate"],
            fit_s2_anchoring(C, "normal", "chi2")["rate"],
            fit_s2_anchoring(C, "normal", "huber")["rate"],
            fit_s2_twostep(C, weighted=True)["rate"],
            fit_s2_twostep(C, weighted=False)["rate"],
            fit_s2_anchoring(C, "normal", "nll", arm_idx=(0, 2))["rate"],
            fit_s2_anchoring(C, "normal", "nll", edges_idx=5)["rate"],
            fit_s2_anchoring(d["counts_2425"], "normal", "nll")["rate"],
            fit_s2_probit_wls(C),
        ]
        fam[cls] = v_list

        # Shortcuts
        tot = np.sum(C, axis=0)
        emp_gt85 = 1000.0 * float(np.sum(tot[3:]) / np.sum(tot))
        routes["direct"][cls] = emp_gt85
        p_ic, _, _ = fit_s2_pooled_ic(C)
        routes["rigorous"][cls] = p_ic
        mid_gt85 = 1000.0 * float(np.sum(C[1, 3:]) / np.sum(C[1]))
        ws1_gt85 = 1000.0 * float(np.sum(C[0, 3:]) / np.sum(C[0]))
        routes["mid_arm"][cls] = mid_gt85
        routes["cutoff"][cls] = mid_gt85
        routes["cutoff_ws1"][cls] = ws1_gt85
        sig_comp = (1.0 - fit_g["gam"]) * fit_g["sig"]
        routes["mean_only"][cls] = 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - fit_g["mu"]) / sig_comp))
        mu_mean_arm = (1.0 - fit_g["gam"]) * fit_g["mu"] + fit_g["gam"] * float(np.mean(log_arms))
        routes["arm_fe"][cls] = 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu_mean_arm) / sig_comp))
        routes["pooled_gamma"][cls] = pooled_gam_res[cls][0]
        routes["hedge"][cls] = 0.70 * emp_gt85 + 0.30 * fit_g["rate"]
        ts_fit = fit_s2_twostep(C, True)
        sig_a_obs = (1.0 - ts_fit["gam"]) * ts_fit["sig"]
        ybar_obs = (1.0 - ts_fit["gam"]) * ts_fit["mu"] + ts_fit["gam"] * float(np.mean(log_arms))
        gam_hi = min(fit_g["gam"] + 0.14, 0.78)
        mu_over = (ybar_obs - gam_hi * float(np.mean(log_arms))) / (1.0 - gam_hi)
        sig_over = sig_a_obs / (1.0 - gam_hi)
        routes["over"][cls] = 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu_over) / sig_over))
        gam_gen = min(fit_g["gam"] + 0.13, 0.76)
        mu_gen = (ybar_obs - gam_gen * float(np.mean(log_arms))) / (1.0 - gam_gen)
        sig_gen = sig_a_obs / (1.0 - gam_gen)
        routes["generous"][cls] = 1000.0 * (1.0 - norm_cdf((math.log(S2_THRESH) - mu_gen) / sig_gen))
        routes["calibrated"][cls] = 1000.0 * float(np.sum(C[1:, 3:]) / np.sum(C[1:]))

        # F2: 2024-2025 Arms 1 & 2 -> 2026 Arm 3 6-bracket proportions (pp)
        fit_12 = fit_s2_anchoring(d["counts_2425"], "normal", "nll", arm_idx=(0, 1))
        obs_26_h = d["counts_2026"][2] / np.sum(d["counts_2026"][2])
        pred_g_h = _arm_probs(fit_12["mu"], fit_12["sig"], fit_12["gam"], edges_fin, np.array([log_arms[2]]))[0]
        emp_12 = np.sum(d["counts_2425"][:2], axis=0)
        emp_12 = emp_12 / np.sum(emp_12)
        _, m12, s12 = fit_s2_pooled_ic(d["counts_2425"][:2])
        F12 = norm_cdf((edges_fin - m12) / s12)
        pred_ic_h = np.concatenate(([F12[0]], np.diff(F12), [1.0 - F12[-1]]))
        _, mpg, spg, gpg = pooled_gam_res[cls]
        pred_pg_h = _arm_probs(mpg, spg, gpg, edges_fin, np.array([log_arms[2]]))[0]
        pred_ov_h = _arm_probs(mu_over, sig_over, gam_hi, edges_fin, np.array([log_arms[2]]))[0]

        f2_sq["golden"].extend((100.0 * (pred_g_h - obs_26_h)) ** 2)
        f2_sq["direct"].extend((100.0 * (emp_12 - obs_26_h)) ** 2)
        f2_sq["rigorous"].extend((100.0 * (pred_ic_h - obs_26_h)) ** 2)
        f2_sq["pooled_gamma"].extend((100.0 * (pred_pg_h - obs_26_h)) ** 2)
        f2_sq["over"].extend((100.0 * (pred_ov_h - obs_26_h)) ** 2)

    f2_rmse = {k: math.sqrt(float(np.mean(v))) for k, v in f2_sq.items()}
    return gold, fam, routes, f2_rmse


# ===========================================================================
# STEP 3: UNCOUNTED DORMANT CYCLE BACKLOG RELEASED ON HIGH-LOAD SURGES
# ===========================================================================

def _simulate_s3_fast(L, is_srv, q_day, phys, b0=0.0, release_mode="exp"):
    x = L / 50.0
    y_hat = phys["base_a0"] + phys["base_a1"] * x + phys["base_a2"] * x * x
    al_in, be_in = phys["alpha_in"], phys["beta_in"]
    y_hat[is_srv] = al_in + be_in * q_day[is_srv]

    q_ref, c_dep = phys["q_ref"], phys["c_dep"]
    l_crit, r_rel, kappa = phys["l_crit"], phys["r_rel"], phys["kappa"]
    active = np.flatnonzero((is_srv & (q_day < q_ref)) | ((~is_srv) & (L > l_crit)))
    B = float(b0)
    for t in active:
        if is_srv[t]:
            B += c_dep * (q_ref - q_day[t])
        elif B > 0.0:
            E = (L[t] - l_crit) / 20.0
            if release_mode == "exp":
                frac = 1.0 - math.exp(-r_rel * E)
            elif release_mode == "mm":
                frac = (r_rel * E) / (1.0 + r_rel * E)
            elif release_mode == "lincap":
                frac = min(0.98, r_rel * E)
            else:
                frac = 1.0 - math.exp(-r_rel * E)
            rel = frac * B
            B -= rel
            y_hat[t] += kappa * rel
    return y_hat, B


def _sla_excess_annual(y_hat, is_srv, sig_in, sig_non, empirical_res=None):
    if empirical_res is not None:
        # Nonparametric residual-convolution excess (smearing)
        ex_in = np.mean(np.maximum(0.0, y_hat[is_srv][:, None] + empirical_res[0][None, :] - SLA_TOL), axis=1)
        ex_ns = np.mean(np.maximum(0.0, y_hat[~is_srv][:, None] + empirical_res[1][None, :] - SLA_TOL), axis=1)
        return float(np.sum(ex_in) + np.sum(ex_ns))
    ex_in = normal_excess_above(y_hat[is_srv], sig_in, SLA_TOL)
    ex_ns = normal_excess_above(y_hat[~is_srv], sig_non, SLA_TOL)
    return float(np.sum(ex_in) + np.sum(ex_ns))


def sim_step3(rng):
    D = int(T_DAYS)
    days = np.arange(D)
    data = {}
    for idx, cls in enumerate(CLASSES):
        b_yr, q_main, q_alt, p_alt, q_28 = S3_PARAMS[cls]
        seas = 8.0 * np.sin(2.0 * math.pi * (days - 30.0 + 11.0 * idx) / 365.25)
        ar = np.zeros(D)
        for t in range(1, D):
            ar[t] = 0.55 * ar[t - 1] + rng.normal(0.0, 9.5)
        surge = np.zeros(D)
        for t in range(D):
            if rng.random() < 0.055:
                amp = rng.uniform(16.0, 40.0)
                dur = int(rng.integers(1, 4))
                surge[t : min(D, t + dur)] += amp
        L = np.clip(47.0 + seas + ar + surge, 12.0, 125.0)

        n_batches = int(round(b_yr * 3.0))
        spacing = D / float(n_batches)
        srv_days = np.unique(np.clip(np.round(np.arange(n_batches) * spacing + rng.uniform(3.0, spacing - 3.0, n_batches)).astype(int), 2, D - 2))
        is_srv = np.zeros(D, dtype=bool)
        q_day = np.zeros(D, dtype=float)
        for sd in srv_days:
            is_srv[sd] = True
            q_center = q_alt if rng.random() < p_alt else q_main
            q_day[sd] = float(np.clip(q_center + rng.normal(0.0, 0.035), 0.30, 1.15))

        q_bar_hist = (1.0 - p_alt) * q_main + p_alt * q_alt
        b0_init = max(0.0, S3_PHYS["c_dep"] * max(0.0, S3_PHYS["q_ref"] - q_bar_hist) * 1.2)
        y_det, _ = _simulate_s3_fast(L, is_srv, q_day, S3_PHYS, b0=b0_init, release_mode="exp")
        noise = np.where(is_srv, rng.normal(0.0, S3_PHYS["sig_in"], D), rng.normal(0.0, S3_PHYS["sig_non"], D))
        y_obs = np.maximum(0.01, y_det + noise)

        n_28 = int(b_yr)
        sp28 = 365.0 / float(n_28)
        srv_28 = np.unique(np.clip(np.round(np.arange(n_28) * sp28 + 0.5 * sp28).astype(int), 2, 363))
        is_srv_28 = np.zeros(365, dtype=bool)
        q_28_arr = np.zeros(365, dtype=float)
        is_srv_28[srv_28] = True
        q_28_arr[srv_28] = q_28

        tr_yrs = []
        for y_idx in range(3):
            L_yr = L[y_idx * 365 : (y_idx + 1) * 365]
            _, b_ss = _simulate_s3_fast(L_yr, is_srv_28, q_28_arr, S3_PHYS, b0=0.0, release_mode="exp")
            y_fy28, _ = _simulate_s3_fast(L_yr, is_srv_28, q_28_arr, S3_PHYS, b0=b_ss, release_mode="exp")
            tr_yrs.append(_sla_excess_annual(y_fy28, is_srv_28, S3_PHYS["sig_in"], S3_PHYS["sig_non"]))
        data[cls] = {
            "L": L, "is_srv": is_srv, "q_day": q_day, "y_obs": y_obs,
            "is_srv_28": is_srv_28, "q_28_arr": q_28_arr, "b_yr": b_yr, "q_28": q_28,
            "truth": float(np.mean(tr_yrs)),
        }
    return data


def _fit_s3_model(s3_data, start_day=0, end_day=int(T_DAYS), release_mode="exp", loss="ols",
                  est_b0=False, zero_b0_drop60=False, class_base_fe=False, emp_smear=False,
                  plugin_det=False):
    # Step A: in-window linear model
    qs_in = np.concatenate([s3_data[c]["q_day"][start_day:end_day][s3_data[c]["is_srv"][start_day:end_day]] for c in CLASSES])
    ys_in = np.concatenate([s3_data[c]["y_obs"][start_day:end_day][s3_data[c]["is_srv"][start_day:end_day]] for c in CLASSES])
    X_in = np.column_stack([np.ones_like(qs_in), qs_in])
    b_in = np.linalg.lstsq(X_in, ys_in, rcond=None)[0]
    alpha_in, beta_in = float(b_in[0]), float(b_in[1])
    res_in = ys_in - X_in @ b_in
    sig_in_hat = float(np.std(res_in, ddof=2))

    def unpack(th):
        p = {
            "alpha_in": alpha_in, "beta_in": beta_in,
            "base_a0": th[0], "base_a1": th[1], "base_a2": th[2],
            "c_dep": math.exp(np.clip(th[3], -3.0, 5.5)),
            "r_rel": math.exp(np.clip(th[4], -4.0, 2.5)),
            "kappa": 1.0,
            "l_crit": 55.0 + 30.0 / (1.0 + math.exp(-np.clip(th[5], -6.0, 6.0))),
            "q_ref":  0.70 + 0.35 / (1.0 + math.exp(-np.clip(th[6], -6.0, 6.0))),
        }
        k = 7
        b0_mult = math.exp(np.clip(th[k], -5.0, 2.0)) if est_b0 else (0.0 if zero_b0_drop60 else 1.0)
        if est_b0:
            k += 1
        cfe = th[k : k + len(CLASSES)] if class_base_fe else np.zeros(len(CLASSES))
        return p, b0_mult, cfe

    def obj(th):
        p, b0_mult, cfe = unpack(th)
        tot = 0.0
        for idx, c in enumerate(CLASSES):
            d = s3_data[c]
            L = d["L"][start_day:end_day]
            is_srv = d["is_srv"][start_day:end_day]
            q_day = d["q_day"][start_day:end_day]
            y_obs = d["y_obs"][start_day:end_day]
            q_bar = float(np.mean(q_day[is_srv])) if np.any(is_srv) else 0.75
            b0 = b0_mult * max(0.0, p["c_dep"] * max(0.0, p["q_ref"] - q_bar))
            yh, _ = _simulate_s3_fast(L, is_srv, q_day, p, b0=b0, release_mode=release_mode)
            ns = ~is_srv
            if zero_b0_drop60:
                ns[:60] = False
            r = y_obs[ns] - (yh[ns] + cfe[idx])
            if loss == "ols":
                tot += float(np.sum(r * r))
            elif loss == "huber":
                delta = 0.8
                tot += float(np.sum(np.where(np.abs(r) <= delta, 0.5 * r * r, delta * (np.abs(r) - 0.5 * delta))))
            elif loss == "charbonnier":
                tot += float(np.sum(np.sqrt(r * r + 0.04) - 0.2))
        if class_base_fe:
            tot += 1.0 * float(np.sum(cfe * cfe))
        return tot

    x0 = [0.12, 0.16, 0.14, math.log(34.0), math.log(0.40), 0.0, 0.5]
    if est_b0:
        x0.append(0.0)
    if class_base_fe:
        x0.extend([0.0] * len(CLASSES))
    res = minimize(obj, np.array(x0, dtype=float), method="BFGS", options={"maxiter": 130})
    p_hat, b0_mult, cfe = unpack(res.x)

    res_ns_list = []
    for idx, c in enumerate(CLASSES):
        d = s3_data[c]
        L, is_srv, q_day, y_obs = d["L"][start_day:end_day], d["is_srv"][start_day:end_day], d["q_day"][start_day:end_day], d["y_obs"][start_day:end_day]
        q_bar = float(np.mean(q_day[is_srv]))
        b0 = b0_mult * max(0.0, p_hat["c_dep"] * max(0.0, p_hat["q_ref"] - q_bar))
        yh, _ = _simulate_s3_fast(L, is_srv, q_day, p_hat, b0=b0, release_mode=release_mode)
        res_ns_list.append(y_obs[~is_srv] - (yh[~is_srv] + cfe[idx]))
    res_ns_all = np.concatenate(res_ns_list)
    sig_non_hat = float(np.std(res_ns_all, ddof=7))
    emp_pair = (res_in[::max(1, len(res_in) // 120)], res_ns_all[::max(1, len(res_ns_all) // 200)]) if emp_smear else None

    fy28 = {}
    for idx, c in enumerate(CLASSES):
        d = s3_data[c]
        yrs = []
        for y_i in range(3):
            L_yr = d["L"][y_i * 365 : (y_i + 1) * 365]
            _, b_ss = _simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], p_hat, b0=0.0, release_mode=release_mode)
            y_28, _ = _simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], p_hat, b0=b_ss, release_mode=release_mode)
            y_28[~d["is_srv_28"]] += cfe[idx]
            if plugin_det:
                yrs.append(float(np.sum(np.maximum(0.0, y_28 - SLA_TOL))))
            else:
                yrs.append(_sla_excess_annual(y_28, d["is_srv_28"], sig_in_hat, sig_non_hat, empirical_res=emp_pair))
        fy28[c] = float(np.mean(yrs))
    return fy28, p_hat, b0_mult, sig_in_hat, sig_non_hat


def _fit_s3_class_gam(s3_data, end_day=int(T_DAYS)):
    qs_in = np.concatenate([s3_data[c]["q_day"][:end_day][s3_data[c]["is_srv"][:end_day]] for c in CLASSES])
    ys_in = np.concatenate([s3_data[c]["y_obs"][:end_day][s3_data[c]["is_srv"][:end_day]] for c in CLASSES])
    X_in = np.column_stack([np.ones_like(qs_in), qs_in])
    b_in = np.linalg.lstsq(X_in, ys_in, rcond=None)[0]
    sig_in = float(np.std(ys_in - X_in @ b_in, ddof=2))

    def basis(L):
        return np.column_stack([
            np.ones_like(L), L / 50.0,
            np.maximum(0.0, L - 55.0) / 20.0,
            np.maximum(0.0, L - 70.0) / 20.0,
            np.maximum(0.0, L - 85.0) / 20.0,
        ])

    fy28, coefs = {}, {}
    for c in CLASSES:
        d = s3_data[c]
        ns = ~d["is_srv"][:end_day]
        X = basis(d["L"][:end_day][ns])
        y = d["y_obs"][:end_day][ns]
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        coefs[c] = beta
        yrs = []
        for y_i in range(3):
            L_yr = d["L"][y_i * 365 : (y_i + 1) * 365]
            in_m = d["is_srv_28"]
            y_in = b_in[0] + b_in[1] * d["q_28_arr"][in_m]
            y_ns = np.maximum(0.0, basis(L_yr[~in_m]) @ beta)
            yrs.append(float(np.sum(normal_excess_above(y_in, sig_in, SLA_TOL))
                             + np.sum(np.maximum(0.0, y_ns - SLA_TOL))))
        fy28[c] = float(np.mean(yrs))
    return fy28, coefs, basis


def _fit_s3_calendar_ema(s3_data, end_day=int(T_DAYS)):
    qs_in = np.concatenate([s3_data[c]["q_day"][:end_day][s3_data[c]["is_srv"][:end_day]] for c in CLASSES])
    ys_in = np.concatenate([s3_data[c]["y_obs"][:end_day][s3_data[c]["is_srv"][:end_day]] for c in CLASSES])
    X_in = np.column_stack([np.ones_like(qs_in), qs_in])
    b_in = np.linalg.lstsq(X_in, ys_in, rcond=None)[0]
    sig_in = float(np.std(ys_in - X_in @ b_in, ddof=2))

    def ema_feat(is_srv, q_day, rho=0.95):
        s = np.zeros(len(is_srv))
        cur = 0.0
        for t in range(len(is_srv)):
            if is_srv[t]:
                cur += max(0.0, 0.90 - q_day[t])
            else:
                cur *= rho
            s[t] = cur
        return s

    Xs, ys = [], []
    for c in CLASSES:
        d = s3_data[c]
        ns = ~d["is_srv"][:end_day]
        L = d["L"][:end_day][ns]
        em = ema_feat(d["is_srv"][:end_day], d["q_day"][:end_day])[ns]
        Xs.append(np.column_stack([np.ones_like(L), L / 50.0, (L / 50.0) ** 2, em]))
        ys.append(d["y_obs"][:end_day][ns])
    beta = np.linalg.lstsq(np.vstack(Xs), np.concatenate(ys), rcond=None)[0]

    fy28 = {}
    for c in CLASSES:
        d = s3_data[c]
        em_full = ema_feat(np.tile(d["is_srv_28"], 2), np.tile(d["q_28_arr"], 2))[365:]
        yrs = []
        for y_i in range(3):
            L_yr = d["L"][y_i * 365 : (y_i + 1) * 365]
            in_m = d["is_srv_28"]
            y_in = b_in[0] + b_in[1] * d["q_28_arr"][in_m]
            L_ns = L_yr[~in_m]
            X_ns = np.column_stack([np.ones_like(L_ns), L_ns / 50.0, (L_ns / 50.0) ** 2, em_full[~in_m]])
            y_ns = np.maximum(0.0, X_ns @ beta)
            yrs.append(float(np.sum(normal_excess_above(y_in, sig_in, SLA_TOL))
                             + np.sum(np.maximum(0.0, y_ns - SLA_TOL))))
        fy28[c] = float(np.mean(yrs))
    return fy28, beta, ema_feat


def run_step3(s3_data):
    fy_g, p_g, b0_g, sig_in_g, sig_non_g = _fit_s3_model(s3_data, 0, int(T_DAYS), "exp", "ols")
    gold = dict(fy_g)

    # 12 genuine statistical variants (every variant estimates all physical parameters freely!)
    var_specs = [
        ("exp_ols",      dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="ols")),
        ("exp_huber",    dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="huber")),
        ("exp_charb",    dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="charbonnier")),
        ("mm_ols",       dict(start_day=0,   end_day=int(T_DAYS),  release_mode="mm",     loss="ols")),
        ("mm_huber",     dict(start_day=0,   end_day=int(T_DAYS),  release_mode="mm",     loss="huber")),
        ("lincap_ols",   dict(start_day=0,   end_day=int(T_DAYS),  release_mode="lincap", loss="ols")),
        ("lincap_huber", dict(start_day=0,   end_day=int(T_DAYS),  release_mode="lincap", loss="huber")),
        ("est_b0",       dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="ols", est_b0=True)),
        ("zero_b0_d60",  dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="ols", zero_b0_drop60=True)),
        ("class_fe",     dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="ols", class_base_fe=True)),
        ("emp_smear",    dict(start_day=0,   end_day=int(T_DAYS),  release_mode="exp",    loss="ols", emp_smear=True)),
        ("sub_2425",     dict(start_day=0,   end_day=int(T_SPLIT), release_mode="exp",    loss="ols")),
    ]
    fam = {c: [] for c in CLASSES}
    fit_2425_p, fit_2425_b0 = None, 1.0
    for name, kw in var_specs:
        fy_v, p_v, b0_v, _, _ = _fit_s3_model(s3_data, **kw)
        for c in CLASSES:
            fam[c].append(fy_v[c])
        if name == "sub_2425":
            fit_2425_p, fit_2425_b0 = p_v, b0_v

    routes = {k: {} for k in ("direct", "rigorous", "pooled_load", "calendar_ema",
                              "cutoff", "cutoff_p85", "generous", "hedge", "over", "calibrated")}
    gam_fy, _, _ = _fit_s3_class_gam(s3_data, int(T_DAYS))
    ema_fy, _, _ = _fit_s3_calendar_ema(s3_data, int(T_DAYS))

    Ls_all = np.concatenate([s3_data[c]["L"][~s3_data[c]["is_srv"]] for c in CLASSES])
    ys_all = np.concatenate([s3_data[c]["y_obs"][~s3_data[c]["is_srv"]] for c in CLASSES])
    X_pl = np.column_stack([np.ones_like(Ls_all), Ls_all / 50.0, (Ls_all / 50.0) ** 2, np.maximum(0.0, Ls_all - 70.0) / 20.0])
    b_pl = np.linalg.lstsq(X_pl, ys_all, rcond=None)[0]
    qs_in = np.concatenate([s3_data[c]["q_day"][s3_data[c]["is_srv"]] for c in CLASSES])
    ys_in = np.concatenate([s3_data[c]["y_obs"][s3_data[c]["is_srv"]] for c in CLASSES])
    b_in = np.linalg.lstsq(np.column_stack([np.ones_like(qs_in), qs_in]), ys_in, rcond=None)[0]

    def gam_trimmed(p_cut):
        out = {}
        for c in CLASSES:
            d = s3_data[c]
            ns = ~d["is_srv"]
            cut_v = float(np.quantile(d["L"][ns], p_cut))
            keep = ns & (d["L"] <= cut_v)
            X = np.column_stack([np.ones(np.sum(keep)), d["L"][keep] / 50.0, (d["L"][keep] / 50.0) ** 2])
            b = np.linalg.lstsq(X, d["y_obs"][keep], rcond=None)[0]
            yrs = []
            for y_i in range(3):
                L_yr = d["L"][y_i * 365 : (y_i + 1) * 365]
                in_m = d["is_srv_28"]
                y_in = b_in[0] + b_in[1] * d["q_28_arr"][in_m]
                L_ns = np.minimum(L_yr[~in_m], cut_v)
                X_ns = np.column_stack([np.ones_like(L_ns), L_ns / 50.0, (L_ns / 50.0) ** 2])
                y_ns = np.maximum(0.0, X_ns @ b)
                yrs.append(float(np.sum(np.maximum(0.0, y_in - SLA_TOL)) + np.sum(np.maximum(0.0, y_ns - SLA_TOL))))
            out[c] = float(np.mean(yrs))
        return out

    cut90, cut85 = gam_trimmed(0.90), gam_trimmed(0.85)
    p_over = dict(p_g); p_over["c_dep"] = p_g["c_dep"] * 1.90
    p_gen = dict(p_g);  p_gen["c_dep"] = p_g["c_dep"] * 1.80

    for c in CLASSES:
        d = s3_data[c]
        routes["direct"][c] = float(np.sum(np.maximum(0.0, d["y_obs"] - SLA_TOL))) / 3.0
        routes["rigorous"][c] = gam_fy[c]
        routes["calendar_ema"][c] = ema_fy[c]
        routes["cutoff"][c] = cut90[c]
        routes["cutoff_p85"][c] = cut85[c]
        routes["hedge"][c] = 0.65 * gam_fy[c] + 0.35 * gold[c]
        routes["calibrated"][c] = 0.50 * routes["direct"][c] + 0.50 * gam_fy[c]
        yrs_pl, yrs_ov, yrs_gn = [], [], []
        for y_i in range(3):
            L_yr = d["L"][y_i * 365 : (y_i + 1) * 365]
            in_m = d["is_srv_28"]
            y_in = b_in[0] + b_in[1] * d["q_28_arr"][in_m]
            L_ns = L_yr[~in_m]
            X_ns = np.column_stack([np.ones_like(L_ns), L_ns / 50.0, (L_ns / 50.0) ** 2, np.maximum(0.0, L_ns - 70.0) / 20.0])
            y_ns_pl = np.maximum(0.0, X_ns @ b_pl)
            yrs_pl.append(float(np.sum(np.maximum(0.0, y_in - SLA_TOL)) + np.sum(np.maximum(0.0, y_ns_pl - SLA_TOL))))
            _, bs_o = _simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], p_over, b0=0.0)
            yo, _ = _simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], p_over, b0=bs_o)
            yrs_ov.append(_sla_excess_annual(yo, d["is_srv_28"], sig_in_g, sig_non_g))
            _, bs_g = _simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], p_gen, b0=0.0)
            yg, _ = _simulate_s3_fast(L_yr, d["is_srv_28"], d["q_28_arr"], p_gen, b0=bs_g)
            yrs_gn.append(_sla_excess_annual(yg, d["is_srv_28"], sig_in_g, sig_non_g))
        routes["pooled_load"][c] = float(np.mean(yrs_pl))
        routes["over"][c] = float(np.mean(yrs_ov))
        routes["generous"][c] = float(np.mean(yrs_gn))

    # F3 chronological check: train 2024-2025, score held-out 2026 surge days (L > 70, non-service)
    _, gam_coefs_2425, gam_basis = _fit_s3_class_gam(s3_data, int(T_SPLIT))
    _, ema_beta_2425, ema_feat = _fit_s3_calendar_ema(s3_data, int(T_SPLIT))
    p_2425_over = dict(fit_2425_p); p_2425_over["c_dep"] = fit_2425_p["c_dep"] * 1.90
    Ls_24 = np.concatenate([s3_data[c]["L"][:int(T_SPLIT)][~s3_data[c]["is_srv"][:int(T_SPLIT)]] for c in CLASSES])
    ys_24 = np.concatenate([s3_data[c]["y_obs"][:int(T_SPLIT)][~s3_data[c]["is_srv"][:int(T_SPLIT)]] for c in CLASSES])
    X_pl24 = np.column_stack([np.ones_like(Ls_24), Ls_24 / 50.0, (Ls_24 / 50.0) ** 2, np.maximum(0.0, Ls_24 - 70.0) / 20.0])
    b_pl24 = np.linalg.lstsq(X_pl24, ys_24, rcond=None)[0]

    f3_sq = {k: [] for k in ("golden", "direct", "rigorous", "calendar_ema", "over")}
    for c in CLASSES:
        d = s3_data[c]
        q_bar = float(np.mean(d["q_day"][:int(T_SPLIT)][d["is_srv"][:int(T_SPLIT)]]))
        b0 = fit_2425_b0 * max(0.0, fit_2425_p["c_dep"] * max(0.0, fit_2425_p["q_ref"] - q_bar))
        yh_g, _ = _simulate_s3_fast(d["L"], d["is_srv"], d["q_day"], fit_2425_p, b0=b0)
        yh_o, _ = _simulate_s3_fast(d["L"], d["is_srv"], d["q_day"], p_2425_over, b0=b0 * 1.90)
        em_all = ema_feat(d["is_srv"], d["q_day"])

        m26 = np.zeros(int(T_DAYS), dtype=bool)
        m26[int(T_SPLIT):] = True
        surge26 = m26 & (~d["is_srv"]) & (d["L"] > 70.0)
        y26 = d["y_obs"][surge26]
        L26 = d["L"][surge26]

        f3_sq["golden"].extend((yh_g[surge26] - y26) ** 2)
        f3_sq["direct"].extend((np.column_stack([np.ones_like(L26), L26 / 50.0, (L26 / 50.0) ** 2, np.maximum(0.0, L26 - 70.0) / 20.0]) @ b_pl24 - y26) ** 2)
        f3_sq["rigorous"].extend((gam_basis(L26) @ gam_coefs_2425[c] - y26) ** 2)
        f3_sq["calendar_ema"].extend((np.column_stack([np.ones_like(L26), L26 / 50.0, (L26 / 50.0) ** 2, em_all[surge26]]) @ ema_beta_2425 - y26) ** 2)
        f3_sq["over"].extend((yh_o[surge26] - y26) ** 2)

    f3_rmse = {k: math.sqrt(float(np.mean(v))) for k, v in f3_sq.items()}
    return gold, fam, routes, f3_rmse


# ===========================================================================
# COMBINE & BUILD CORELIB SPEC
# ===========================================================================

def combine(r1, r2, r3):
    return {c: W1 * r1[c] + W2 * r2[c] + W3 * r3[c] for c in CLASSES}


def tier_of(x):
    if x < LINES[0]:
        return "Retain"
    if x < LINES[1]:
        return "Co-Insure"
    return "Cede"


def build_world_and_spec(seed=SEED, verbose=True):
    rng = np.random.default_rng(seed)
    s1_data = sim_step1(rng)
    s2_data = sim_step2(rng)
    s3_data = sim_step3(rng)

    r1_g, r1_fam, r1_rt, f1_rmse = run_step1(s1_data)
    r2_g, r2_fam, r2_rt, f2_rmse = run_step2(s2_data)
    r3_g, r3_fam, r3_rt, f3_rmse = run_step3(s3_data)

    truth_r1 = {c: s1_data[c]["truth"] for c in CLASSES}
    truth_r2 = {c: s2_data[c]["truth"] for c in CLASSES}
    truth_r3 = {c: s3_data[c]["truth"] for c in CLASSES}
    truth_L = combine(truth_r1, truth_r2, truth_r3)
    gold_L = combine(r1_g, r2_g, r3_g)

    n_v = 12
    cart_flips = 0
    g_tiers = {c: tier_of(gold_L[c]) for c in CLASSES}
    worst_margin = float("inf")
    worst_cls = ""
    fam_L_12 = {c: [] for c in CLASSES}
    for i in range(n_v):
        L_i = combine({c: r1_fam[c][i] for c in CLASSES},
                      {c: r2_fam[c][i] for c in CLASSES},
                      {c: r3_fam[c][i] for c in CLASSES})
        for c in CLASSES:
            fam_L_12[c].append(L_i[c])

    cart_min = {c: float("inf") for c in CLASSES}
    cart_max = {c: float("-inf") for c in CLASSES}
    for i, j, k in itertools.product(range(n_v), range(n_v), range(n_v)):
        L_ijk = combine({c: r1_fam[c][i] for c in CLASSES},
                        {c: r2_fam[c][j] for c in CLASSES},
                        {c: r3_fam[c][k] for c in CLASSES})
        for c in CLASSES:
            v = L_ijk[c]
            if v < cart_min[c]:
                cart_min[c] = v
            if v > cart_max[c]:
                cart_max[c] = v
            if tier_of(v) != g_tiers[c]:
                cart_flips += 1
            mrg = min(abs(v - LINES[0]), abs(v - LINES[1]))
            if mrg < worst_margin:
                worst_margin = mrg
                worst_cls = c

    fam_L = {c: list(fam_L_12[c]) + [cart_min[c], cart_max[c]] for c in CLASSES}

    lat = {
        "S1":       combine(r1_rt["rigorous"], r2_g,              r3_g),
        "S2":       combine(r1_g,              r2_rt["rigorous"], r3_g),
        "S3":       combine(r1_g,              r2_g,              r3_rt["rigorous"]),
        "S1+S2":    combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_g),
        "S1+S3":    combine(r1_rt["rigorous"], r2_g,              r3_rt["rigorous"]),
        "S2+S3":    combine(r1_g,              r2_rt["rigorous"], r3_rt["rigorous"]),
        "S1+S2+S3": combine(r1_rt["rigorous"], r2_rt["rigorous"], r3_rt["rigorous"]),
    }

    direct_L = combine(r1_rt["direct"], r2_rt["direct"], r3_rt["direct"])
    rigorous_L = lat["S1+S2+S3"]

    run_routes = {
        "generous":        combine(r1_rt["generous"],   r2_rt["generous"],   r3_rt["generous"]),
        "calibrated":      combine(r1_rt["calibrated"], r2_rt["calibrated"], r3_rt["calibrated"]),
        "hedge":           combine(r1_rt["hedge"],      r2_rt["hedge"],      r3_rt["hedge"]),
        "cutoff":          combine(r1_rt["cutoff"],     r2_rt["cutoff"],     r3_rt["cutoff"]),
        "cutoff:s1_ge2":   combine(r1_rt["cutoff_ge2"], r2_rt["cutoff"],     r3_rt["cutoff"]),
        "cutoff:s2_ws1":   combine(r1_rt["cutoff"],     r2_rt["cutoff_ws1"], r3_rt["cutoff"]),
        "cutoff:s3_p85":   combine(r1_rt["cutoff"],     r2_rt["cutoff"],     r3_rt["cutoff_p85"]),
    }

    over_s1 = combine(r1_rt["over"], r2_g, r3_g)
    over_s2 = combine(r1_g, r2_rt["over"], r3_g)
    over_s3 = combine(r1_g, r2_g, r3_rt["over"])

    ofs_s1_m = combine(r1_rt["pooled_ratio"], r2_g, r3_g)
    ofs_s2_m = combine(r1_g, r2_rt["mean_only"], r3_g)
    ofs_s3_m = combine(r1_g, r2_g, r3_rt["calendar_ema"])

    def comp_ratio(k1, k2, k3):
        return (f1_rmse[k1] / f1_rmse["golden"] + f2_rmse[k2] / f2_rmse["golden"] + f3_rmse[k3] / f3_rmse["golden"]) / 3.0

    fal = {
        "check": "Chronological 2024-2025 -> 2026 three-part native archive verification suite (F1 90-day next-inspection contrast RMSE pp, F2 held-out Edition-3 6-bracket proportion RMSE pp, F3 held-out surge-day disruption RMSE h/day; composite normalized error ratio, golden=1.00)",
        "observes_target": False,
        "truth": 0.0,
        "golden": 1.0,
        "rivals": {
            "direct":   comp_ratio("direct", "direct", "direct"),
            "rigorous": comp_ratio("rigorous", "rigorous", "rigorous"),
            "one_fact": comp_ratio("pooled_ratio", "pooled_gamma", "calendar_ema"),
            "over":     comp_ratio("over", "over", "over"),
        },
    }

    members = {}
    for c in CLASSES:
        members[c] = {
            "lines": list(LINES),
            "truth": truth_L[c],
            "golden": gold_L[c],
            "family": fam_L[c],
            "routes": {
                "direct": direct_L[c],
                "rigorous": rigorous_L[c],
            },
        }

    def make_fig(fid, step, cls, g_map, fam_map, rt_map, st_id):
        lat_f = {}
        for k in lat:
            ks = k.split("+")
            lat_f[k] = rt_map["rigorous"][cls] if st_id in ks else g_map[cls]
        return {
            "id": fid,
            "step": step,
            "weight": 1.0,
            "golden": g_map[cls],
            "family": fam_map[cls],
            "lattice": lat_f,
            "routes": {
                "rigorous":   rt_map["rigorous"][cls],
                "generous":   rt_map["generous"][cls],
                "calibrated": rt_map["calibrated"][cls],
                "hedge":      rt_map["hedge"][cls],
                "cutoff":     rt_map["cutoff"][cls],
            },
        }

    figures = [
        make_fig("S1_Hydraulic_Actuators", "Step1", "Hydraulic Actuators", r1_g, r1_fam, r1_rt, "S1"),
        make_fig("S1_Switchgear_Breakers", "Step1", "Switchgear Breakers", r1_g, r1_fam, r1_rt, "S1"),
        make_fig("S1_Pressure_Manifolds",  "Step1", "Pressure Manifolds",  r1_g, r1_fam, r1_rt, "S1"),
        make_fig("S2_Cryogenic_Valves",    "Step2", "Cryogenic Valves",    r2_g, r2_fam, r2_rt, "S2"),
        make_fig("S2_Optical_Encoders",    "Step2", "Optical Encoders",    r2_g, r2_fam, r2_rt, "S2"),
        make_fig("S2_Pressure_Manifolds",  "Step2", "Pressure Manifolds",  r2_g, r2_fam, r2_rt, "S2"),
        make_fig("S3_Centrifugal_Pumps",   "Step3", "Centrifugal Pumps",   r3_g, r3_fam, r3_rt, "S3"),
        make_fig("S3_Compressor_Trains",   "Step3", "Compressor Trains",   r3_g, r3_fam, r3_rt, "S3"),
        make_fig("S3_Pressure_Manifolds",  "Step3", "Pressure Manifolds",  r3_g, r3_fam, r3_rt, "S3"),
    ]

    ofs_s1_figs = {
        "S1_Hydraulic_Actuators": r1_rt["pooled_ratio"]["Hydraulic Actuators"],
        "S1_Switchgear_Breakers": r1_rt["pooled_ratio"]["Switchgear Breakers"],
        "S1_Pressure_Manifolds":  r1_rt["pooled_ratio"]["Pressure Manifolds"],
    }
    ofs_s2_figs = {
        "S2_Cryogenic_Valves":   r2_rt["mean_only"]["Cryogenic Valves"],
        "S2_Optical_Encoders":   r2_rt["mean_only"]["Optical Encoders"],
        "S2_Pressure_Manifolds": r2_rt["mean_only"]["Pressure Manifolds"],
    }
    ofs_s3_figs = {
        "S3_Centrifugal_Pumps":  r3_rt["calendar_ema"]["Centrifugal Pumps"],
        "S3_Compressor_Trains":  r3_rt["calendar_ema"]["Compressor Trains"],
        "S3_Pressure_Manifolds": r3_rt["calendar_ema"]["Pressure Manifolds"],
    }

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "Hydraulic Actuators",
            "said_out_loud": "Irregular field diagnostic inspection arrivals follow opposite-signed state-dependent Poisson intensities across equipment classes, including zero-visit registered units.",
            "steps_left": 4,
            "precedents": ["L133"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {"members": ofs_s1_m, "figures": ofs_s1_figs},
        },
        "S2": {
            "axis": "what",
            "opens": "Cryogenic Valves",
            "said_out_loud": "Bracketed field loss appraisals recorded on three independently rotated opening-reference worksheet editions pull reported log-severity toward the opening reference and compress within-edition dispersion by one minus the class anchoring pull.",
            "steps_left": 4,
            "precedents": ["L136", "N40"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {"members": ofs_s2_m, "figures": ofs_s2_figs},
        },
        "S3": {
            "axis": "against",
            "opens": "Centrifugal Pumps",
            "said_out_loud": "Compressed scheduled servicing cycles deposit an unobserved dormant residual backlog that sits silent on normal operating days and releases with depletion only during high-load surge days above the daily SLA tolerance.",
            "steps_left": 4,
            "precedents": ["L132"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {"members": ofs_s3_m, "figures": ofs_s3_figs},
        },
    }

    steps = {
        "Step1": {
            "title": "Continuous-time degraded-state occupancy rate (per 1,000 unit-days) via per-class 2-state MMPP MLE",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Unanchored severe repair-claim tail exceedance (> EUR 85k per 1,000 claims) via 3-arm anchoring mean-and-SD decompression",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "FY2028 expected annual SLA-breach excess disruption hours (> 2.0 h/day per fleet-block) via dormant cycle-backlog surge-release modeling",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    spec = {
        "task": f"task6 architecture 15 (seed {seed})",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "lattice": lat,
        "falsification": fal,
        "run_routes": run_routes,
        "steps": steps,
        "figures": figures,
    }

    if verbose:
        print(f"=== TASK6 ARCHITECTURE 15 DIAGNOSTICS (SEED {seed}) ===")
        print(f"Cartesian 12x12x12 = 1,728 crosses: flips = {cart_flips}, worst margin = {worst_margin:.2f} EUR k ({worst_cls})")
        print("\n--- Per-Class Component & Composite Summary ---")
        print(f"{'Class':22s} | {'R1_tr':6s} {'R1_gd':6s} {'R1_vr':6s} | {'R2_tr':6s} {'R2_gd':6s} {'R2_ic':6s} | {'R3_tr':6s} {'R3_gd':6s} {'R3_gm':6s} | {'L_gd':6s} {'Tier':9s} | {'L_rfx':6s}")
        for c in CLASSES:
            print(f"{c:22s} | {truth_r1[c]:6.1f} {r1_g[c]:6.1f} {r1_rt['rigorous'][c]:6.1f} | "
                  f"{truth_r2[c]:6.1f} {r2_g[c]:6.1f} {r2_rt['rigorous'][c]:6.1f} | "
                  f"{truth_r3[c]:6.1f} {r3_g[c]:6.1f} {r3_rt['rigorous'][c]:6.1f} | "
                  f"{gold_L[c]:6.1f} {tier_of(gold_L[c]):9s} | {rigorous_L[c]:6.1f}")
        print("\n--- Step 2 Variant Breakdown (Cryogenic Valves) ---")
        s2_names = ["ln", "t12", "t20", "loglog", "chi2", "huber", "2stW", "2stU", "outer", "5bin", "2425", "prbWLS"]
        print("  " + ", ".join(f"{n}={v:.1f}" for n, v in zip(s2_names, r2_fam["Cryogenic Valves"])))
        print("--- Step 3 Variant Breakdown (Centrifugal Pumps) ---")
        s3_names = ["expOLS", "expHub", "expChr", "mmOLS", "mmHub", "linOLS", "linHub", "estB0", "zB0d60", "clsFE", "smear", "2425"]
        print("  " + ", ".join(f"{n}={v:.1f}" for n, v in zip(s3_names, r3_fam["Centrifugal Pumps"])))
        print("\n--- Step 1 Extras (Voronoi vs LOCF vs ObsWin vs NonInf-CTMC vs InvMult vs PooledRatio) ---")
        for c in ["Hydraulic Actuators", "Switchgear Breakers", "Pressure Manifolds"]:
            print(f"  {c:22s}: truth={truth_r1[c]:5.1f} gold={r1_g[c]:5.1f} fam=[{min(r1_fam[c]):5.1f},{max(r1_fam[c]):5.1f}] | "
                  f"raw={r1_rt['direct'][c]:5.1f} vor={r1_rt['rigorous'][c]:5.1f} locf={r1_rt['locf'][c]:5.1f} "
                  f"obs={r1_rt['obs_win'][c]:5.1f} ctmc={r1_rt['ctmc_noninf'][c]:5.1f} invm={r1_rt['inv_mult'][c]:5.1f} "
                  f"poolR={r1_rt['pooled_ratio'][c]:5.1f} over={r1_rt['over'][c]:5.1f}")
        print("\n--- Step 2 Extras (Emp vs PooledIC vs MidArm vs ArmFE vs MeanOnly vs PooledGam) ---")
        for c in ["Cryogenic Valves", "Optical Encoders", "Pressure Manifolds"]:
            print(f"  {c:22s}: truth={truth_r2[c]:5.1f} gold={r2_g[c]:5.1f} fam=[{min(r2_fam[c]):5.1f},{max(r2_fam[c]):5.1f}] | "
                  f"emp={r2_rt['direct'][c]:5.1f} pIC={r2_rt['rigorous'][c]:5.1f} mid={r2_rt['mid_arm'][c]:5.1f} "
                  f"armFE={r2_rt['arm_fe'][c]:5.1f} meanO={r2_rt['mean_only'][c]:5.1f} poolG={r2_rt['pooled_gamma'][c]:5.1f} over={r2_rt['over'][c]:5.1f}")
        print("\n--- Step 3 Extras (HistSLA vs ClassGAM vs PoolLoad vs CalEMA vs Cut90) ---")
        for c in ["Centrifugal Pumps", "Compressor Trains", "Pressure Manifolds"]:
            print(f"  {c:22s}: truth={truth_r3[c]:5.1f} gold={r3_g[c]:5.1f} fam=[{min(r3_fam[c]):5.1f},{max(r3_fam[c]):5.1f}] | "
                  f"hist={r3_rt['direct'][c]:5.1f} cGAM={r3_rt['rigorous'][c]:5.1f} pLoad={r3_rt['pooled_load'][c]:5.1f} "
                  f"cEMA={r3_rt['calendar_ema'][c]:5.1f} cut90={r3_rt['cutoff'][c]:5.1f} over={r3_rt['over'][c]:5.1f}")
        print("\n--- 2026 Chronological Falsification Suite (F1, F2, F3) ---")
        print(f"  F1 (90d contrast RMSE pp):  gold={f1_rmse['golden']:.2f}  direct={f1_rmse['direct']:.2f}  rigorous={f1_rmse['rigorous']:.2f}  pooled_ratio={f1_rmse['pooled_ratio']:.2f}  over={f1_rmse['over']:.2f}")
        print(f"  F2 (Arm3 6-brk RMSE pp):    gold={f2_rmse['golden']:.2f}  direct={f2_rmse['direct']:.2f}  rigorous={f2_rmse['rigorous']:.2f}  pooled_gamma={f2_rmse['pooled_gamma']:.2f}  over={f2_rmse['over']:.2f}")
        print(f"  F3 (2026 surge RMSE h/day): gold={f3_rmse['golden']:.3f}  direct={f3_rmse['direct']:.3f}  rigorous={f3_rmse['rigorous']:.3f}  calendar_ema={f3_rmse['calendar_ema']:.3f}  over={f3_rmse['over']:.3f}")
        print(f"  Composite ratios (gold=1.00): " + ", ".join(f"{k}={v:.2f}x" for k, v in fal["rivals"].items()))
        print("")

    return spec, {
        "cart_flips": cart_flips, "worst_margin": worst_margin, "worst_cls": worst_cls,
        "truth_L": truth_L, "gold_L": gold_L, "g_tiers": g_tiers,
        "r1_g": r1_g, "r2_g": r2_g, "r3_g": r3_g,
        "f1_rmse": f1_rmse, "f2_rmse": f2_rmse, "f3_rmse": f3_rmse,
    }


def main():
    spec, diag = build_world_and_spec(SEED, verbose=True)
    print("--- Multi-seed invariance check (seeds 61501..61505) ---")
    base_tiers = diag["g_tiers"]
    for sd in range(SEED, SEED + 5):
        if sd == SEED:
            t_sd, fl, wm = base_tiers, diag["cart_flips"], diag["worst_margin"]
        else:
            _, d_sd = build_world_and_spec(sd, verbose=False)
            t_sd, fl, wm = d_sd["g_tiers"], d_sd["cart_flips"], d_sd["worst_margin"]
        print(f"  seed {sd}: exact_call={t_sd == base_tiers}  cart_flips={fl}  worst_margin={wm:.2f} EUR k")
    print("")
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
