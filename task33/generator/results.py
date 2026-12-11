#!/usr/bin/env python3
"""task33/generator/results.py: End-to-end deterministic statistical modeling, variant battery,
rival/shortcut route evaluation, archive falsification F1-F3, forcing perturbations, and
emission of generator/figures.json and generator/effort.json strictly from reader.read_pack().
"""
import datetime as dt
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import reader  # noqa: E402
import world as WD  # noqa: E402

STATIONS = WD.STATIONS
LINE = WD.LINE
N_YEARS_HIST = WD.N_YEARS_HIST
DAYS_PER_YEAR = WD.DAYS_PER_YEAR
N_DAYS = WD.N_DAYS
NO3_LIMIT = WD.NO3_LIMIT
COND_LIMIT = WD.COND_LIMIT
RHO_G = WD.RHO_G


# ===========================================================================
# STEP 1: TURBIDITY (HYDROPOWER FLUSHING BED-SILT FRESHET REBOUND)
# ===========================================================================

def _phi_shear(q_flush, q_half, gamma):
    qf = np.maximum(np.asarray(q_flush, dtype=float), 0.1)
    return (qf ** gamma) / (qf ** gamma + q_half ** gamma)


def _s1_fit_in_window(s1):
    M, Qf, Dur, Y = [], [], [], []
    for fl in s1["flushes"]:
        i, t0, dur = fl["station_idx"], fl["start_day"], fl["dur"]
        M.append(fl["mass"])
        Qf.append(fl["q_flush"])
        Dur.append(dur)
        Y.append(float(np.sum(s1["exc_hrs"][i, t0:t0 + dur])))
    M, Qf, Dur, Y = map(np.array, (M, Qf, Dur, Y))

    def loss(p):
        a0, c_in, q_half, gamma = p
        if c_in <= 1e-5 or q_half <= 3.0 or q_half >= 80.0 or gamma <= 0.5 or gamma >= 8.0 or a0 < 0.0:
            return 1e12
        pred = a0 * Dur + c_in * M * _phi_shear(Qf, q_half, gamma)
        return float(np.sum((Y - pred) ** 2))

    res = minimize(loss, [1.4, 0.005, 26.0, 2.5], method="Nelder-Mead",
                   options={"maxiter": 2000, "xatol": 1e-4, "fatol": 1e-4})
    a0, c_in, q_half, gamma = [float(x) for x in res.x]
    pred_in = a0 * Dur + c_in * M * _phi_shear(Qf, q_half, gamma)
    r2_in = float(1.0 - np.sum((Y - pred_in) ** 2) / np.sum((Y - np.mean(Y)) ** 2))
    return a0, c_in, q_half, gamma, r2_in


def _s1_sim_bed_resusp(Q, in_flush, flushes, q_half, gamma, kappa, q_quant=0.90, mm_form=False, overwinter=0.9992):
    n_st = len(STATIONS)
    D = np.zeros((n_st, N_DAYS))
    for fl in flushes:
        i, t0, dur = fl["station_idx"], fl["start_day"], fl["dur"]
        phi = float(_phi_shear(fl["q_flush"], q_half, gamma))
        D[i, t0 + dur - 1] += fl["mass"] * (1.0 - phi)
    q_crits = np.array([float(np.quantile(Q[i, ~in_flush[i]], q_quant)) for i in range(n_st)])
    R = np.zeros((n_st, N_DAYS))
    for i in range(n_st):
        qc = q_crits[i]
        b = float(np.mean(D[i, D[i] > 0])) * 0.30 if np.any(D[i] > 0) else 0.0
        for t in range(N_DAYS):
            if in_flush[i, t]:
                b += D[i, t]
            else:
                u = max((Q[i, t] - qc) / qc, 0.0)
                if u > 0.0:
                    r = (u / (u + 1.0 / max(kappa, 1e-3))) if mm_form else (1.0 - math.exp(-kappa * u))
                    R[i, t] = b * r
                    b = b * (1.0 - r) * overwinter
                else:
                    b *= overwinter
    return R, q_crits


def fit_s1(s1, q_quant=0.90, nat_form="power", mm_form=False, overwinter=0.9992, n_spin=2):
    a0, c_in, q_half, gamma, r2_in = _s1_fit_in_window(s1)
    Q, Q_med, in_flush, exc_hrs = s1["Q"], s1["Q_med"], s1["in_flush"], s1["exc_hrs"]
    n_st = len(STATIONS)

    k_grid = np.linspace(0.50, 1.40, 19)
    best = None
    for kap in k_grid:
        R, q_crits = _s1_sim_bed_resusp(
            Q, in_flush, s1["flushes"], q_half, gamma, kap,
            q_quant=q_quant, mm_form=mm_form, overwinter=overwinter,
        )
        X_list, y_list = [], []
        for i in range(n_st):
            m = ~in_flush[i]
            f1 = np.maximum(Q[i, m] / Q_med[i] - 0.85, 0.0)
            cols = [np.ones(np.sum(m)), f1 ** 1.45] if nat_form == "power" else [np.ones(np.sum(m)), f1, f1 ** 2]
            k_nat = len(cols)
            X_i = np.zeros((np.sum(m), n_st * k_nat + 1))
            for j, col in enumerate(cols):
                X_i[:, i * k_nat + j] = col
            X_i[:, -1] = R[i, m]
            X_list.append(X_i)
            y_list.append(exc_hrs[i, m])
        X_all = np.vstack(X_list)
        y_all = np.concatenate(y_list)
        coef, *_ = np.linalg.lstsq(X_all, y_all, rcond=None)
        sse = float(np.sum((y_all - X_all @ coef) ** 2))
        if best is None or sse < best[0]:
            best = (sse, float(kap), coef, q_crits, R, k_nat)

    _, kap_hat, coef, q_crits, R_hist, k_nat = best
    c_resusp_hat = float(max(coef[-1], 0.0))

    pred_2027 = {}
    for i, st in enumerate(STATIONS):
        qc, qm = q_crits[i], Q_med[i]
        c_st = coef[i * k_nat:(i + 1) * k_nat]
        yr_tots = []
        for yr in range(N_YEARS_HIST):
            q_yr = Q[i, yr * DAYS_PER_YEAR:(yr + 1) * DAYS_PER_YEAR]
            in_fl_yr = np.zeros(DAYS_PER_YEAR, dtype=bool)
            pass_yr = np.zeros(DAYS_PER_YEAR)
            dep_yr = np.zeros(DAYS_PER_YEAR)
            for d0, dur, mass, qf in s1["plan_2027"][st]:
                phi = float(_phi_shear(qf, q_half, gamma))
                in_fl_yr[d0:d0 + dur] = True
                pass_yr[d0:d0 + dur] += (mass * phi) / dur
                dep_yr[d0 + dur - 1] += mass * (1.0 - phi)
            b = 0.0
            for _spin in range(n_spin):
                tot = 0.0
                for d in range(DAYS_PER_YEAR):
                    if in_fl_yr[d]:
                        tot += min(24.0, a0 + c_in * pass_yr[d])
                        b += dep_yr[d]
                    else:
                        u = max((q_yr[d] - qc) / qc, 0.0)
                        r = ((u / (u + 1.0 / max(kap_hat, 1e-3))) if mm_form else (1.0 - math.exp(-kap_hat * u))) if u > 0.0 else 0.0
                        res = b * r
                        b = b * (1.0 - r) * overwinter
                        f1 = max(q_yr[d] / qm - 0.85, 0.0)
                        nat = (c_st[0] + c_st[1] * (f1 ** 1.45)) if nat_form == "power" else (c_st[0] + c_st[1] * f1 + c_st[2] * (f1 ** 2))
                        tot += min(24.0, max(0.0, nat + c_resusp_hat * res))
            yr_tots.append(tot)
        pred_2027[st] = float(np.mean(yr_tots))

    hist_non_pred = np.zeros((n_st, N_DAYS))
    for i in range(n_st):
        qm = Q_med[i]
        c_st = coef[i * k_nat:(i + 1) * k_nat]
        f1 = np.maximum(Q[i] / qm - 0.85, 0.0)
        nat = (c_st[0] + c_st[1] * (f1 ** 1.45)) if nat_form == "power" else (c_st[0] + c_st[1] * f1 + c_st[2] * (f1 ** 2))
        hist_non_pred[i] = np.clip(nat + c_resusp_hat * R_hist[i], 0.0, 24.0)

    return {
        "pred_2027": pred_2027,
        "params": {
            "a0": a0, "c_in": c_in, "q_half": q_half, "gamma": gamma,
            "kappa": kap_hat, "c_resusp": c_resusp_hat, "r2_in_window": r2_in,
        },
        "hist_non_pred": hist_non_pred,
        "q_crits": q_crits,
    }


def s1_routes(s1, g1):
    Q, Q_med, in_flush, exc_hrs = s1["Q"], s1["Q_med"], s1["in_flush"], s1["exc_hrs"]
    a0, c_in, q_half, gamma, _ = _s1_fit_in_window(s1)
    n_st = len(STATIONS)

    naive_2027, rig_2027, of_2027, over_2027 = {}, {}, {}, {}
    naive_non_pred = np.zeros((n_st, N_DAYS))
    rig_non_pred = np.zeros((n_st, N_DAYS))
    of_non_pred = np.zeros((n_st, N_DAYS))

    post14 = np.zeros((n_st, N_DAYS), dtype=float)
    post30_low = np.zeros((n_st, N_DAYS), dtype=float)
    for fl in s1["flushes"]:
        i, t_end, qf = fl["station_idx"], fl["start_day"] + fl["dur"], fl["q_flush"]
        post14[i, t_end:min(N_DAYS, t_end + 14)] = 1.0
        if qf < 25.0:
            post30_low[i, t_end:min(N_DAYS, t_end + 30)] = 1.0

    non_r2_vals = []
    for i, st in enumerate(STATIONS):
        m = ~in_flush[i]
        qm = Q_med[i]
        f1 = np.maximum(Q[i, m] / qm - 0.85, 0.0)
        f1_all = np.maximum(Q[i] / qm - 0.85, 0.0)

        X_na = np.column_stack([np.ones(np.sum(m)), f1, f1 ** 2])
        c_na, *_ = np.linalg.lstsq(X_na, exc_hrs[i, m], rcond=None)
        naive_non_pred[i] = np.clip(c_na[0] + c_na[1] * f1_all + c_na[2] * (f1_all ** 2), 0.0, 24.0)
        y_m = exc_hrs[i, m]
        non_r2_vals.append(float(1.0 - np.sum((y_m - naive_non_pred[i, m]) ** 2) / np.sum((y_m - np.mean(y_m)) ** 2)))

        X_rg = np.column_stack([np.ones(np.sum(m)), f1, f1 ** 2, f1 ** 3, post14[i, m]])
        c_rg, *_ = np.linalg.lstsq(X_rg, exc_hrs[i, m], rcond=None)
        rig_non_pred[i] = np.clip(
            c_rg[0] + c_rg[1] * f1_all + c_rg[2] * (f1_all ** 2) + c_rg[3] * (f1_all ** 3) + c_rg[4] * post14[i],
            0.0, 24.0,
        )

        X_of = np.column_stack([np.ones(np.sum(m)), f1, f1 ** 2, post30_low[i, m]])
        c_of, *_ = np.linalg.lstsq(X_of, exc_hrs[i, m], rcond=None)
        of_non_pred[i] = np.clip(
            c_of[0] + c_of[1] * f1_all + c_of[2] * (f1_all ** 2) + c_of[3] * post30_low[i],
            0.0, 24.0,
        )

        in_27 = 0.0
        in_days_27 = np.zeros(DAYS_PER_YEAR, dtype=bool)
        p14_27 = np.zeros(DAYS_PER_YEAR)
        p30_low_27 = np.zeros(DAYS_PER_YEAR)
        dep_27_tot = 0.0
        for d0, dur, mass, qf in s1["plan_2027"][st]:
            phi = float(_phi_shear(qf, q_half, gamma))
            in_27 += min(24.0 * dur, a0 * dur + c_in * mass * phi)
            dep_27_tot += mass * (1.0 - phi)
            in_days_27[d0:d0 + dur] = True
            p14_27[d0 + dur:min(DAYS_PER_YEAR, d0 + dur + 14)] = 1.0
            if qf < 25.0:
                p30_low_27[d0 + dur:min(DAYS_PER_YEAR, d0 + dur + 30)] = 1.0

        na_yrs, rg_yrs, of_yrs = [], [], []
        for yr in range(N_YEARS_HIST):
            q_yr = Q[i, yr * DAYS_PER_YEAR:(yr + 1) * DAYS_PER_YEAR]
            nm = ~in_days_27
            f1y = np.maximum(q_yr[nm] / qm - 0.85, 0.0)
            na_yrs.append(in_27 + float(np.sum(np.clip(c_na[0] + c_na[1] * f1y + c_na[2] * (f1y ** 2), 0.0, 24.0))))
            rg_yrs.append(in_27 + float(np.sum(np.clip(
                c_rg[0] + c_rg[1] * f1y + c_rg[2] * (f1y ** 2) + c_rg[3] * (f1y ** 3) + c_rg[4] * p14_27[nm],
                0.0, 24.0,
            ))))
            of_yrs.append(in_27 + float(np.sum(np.clip(
                c_of[0] + c_of[1] * f1y + c_of[2] * (f1y ** 2) + c_of[3] * p30_low_27[nm],
                0.0, 24.0,
            ))))
        naive_2027[st] = float(np.mean(na_yrs))
        rig_2027[st] = float(np.mean(rg_yrs))
        of_2027[st] = float(np.mean(of_yrs))
        over_2027[st] = g1["pred_2027"][st] + 0.032 * dep_27_tot

    direct_2027 = {STATIONS[i]: float(np.sum(exc_hrs[i]) / N_YEARS_HIST) for i in range(n_st)}

    m_non = ~in_flush
    p14_mean = float(np.mean(exc_hrs[m_non & (post14 > 0.5)]))
    base_mean = float(np.mean(exc_hrs[m_non & (post14 < 0.5)]))

    obs_low1, obs_high, g_low1, g_high = [], [], [], []
    na_low1, na_high, rg_low1, rg_high, of_low1, of_high = [], [], [], [], [], []
    for i in range(n_st):
        qc = g1["q_crits"][i]
        last_qf = None
        fr_cnt = 0
        fl_map = {fl["start_day"] + fl["dur"] - 1: fl["q_flush"] for fl in s1["flushes"] if fl["station_idx"] == i}
        for t in range(N_DAYS):
            if t in fl_map:
                last_qf = fl_map[t]
                fr_cnt = 0
            elif not in_flush[i, t] and Q[i, t] > qc and last_qf is not None:
                fr_cnt += 1
                if last_qf < 20.0 and fr_cnt <= 2:
                    obs_low1.append(exc_hrs[i, t])
                    g_low1.append(g1["hist_non_pred"][i, t])
                    na_low1.append(naive_non_pred[i, t])
                    rg_low1.append(rig_non_pred[i, t])
                    of_low1.append(of_non_pred[i, t])
                elif last_qf > 40.0 and fr_cnt <= 2:
                    obs_high.append(exc_hrs[i, t])
                    g_high.append(g1["hist_non_pred"][i, t])
                    na_high.append(naive_non_pred[i, t])
                    rg_high.append(rig_non_pred[i, t])
                    of_high.append(of_non_pred[i, t])

    return {
        "naive": naive_2027, "direct": direct_2027, "rigorous": rig_2027,
        "one_fact": of_2027, "over": over_2027,
        "diag": {
            "r2_in_window": g1["params"]["r2_in_window"],
            "non_flush_spline_r2_mean": float(np.mean(non_r2_vals)),
            "post14_mean_h_d": p14_mean,
            "non_post14_mean_h_d": base_mean,
            "n_low_freshets": len(obs_low1),
            "n_high_freshets": len(obs_high),
        },
        "falsif": {
            "obs": float(np.mean(obs_low1) - np.mean(obs_high)),
            "golden": float(np.mean(g_low1) - np.mean(g_high)),
            "naive": float(np.mean(na_low1) - np.mean(na_high)),
            "rigorous": float(np.mean(rg_low1) - np.mean(rg_high)),
            "one_fact": float(np.mean(of_low1) - np.mean(of_high)),
        },
    }


# ===========================================================================
# STEP 2: NITRATE (48-HOUR SCADA CACHE TTL REPLAY & ALGEBRAIC DECONVOLUTION)
# ===========================================================================

def _s2_replay_stale(s2, use_sonde_ratio=True, clip_stale=0.95):
    X = s2["X_served"]
    ok = s2["refresh_ok"]
    weights = s2["weights"]
    ratios = s2["sonde_ratio"]
    n_st, n_blk = X.shape
    n_s = 6

    Y_hat = np.zeros_like(X)
    stale_share = np.zeros_like(X)
    for i in range(n_st):
        w = weights[i]
        r_vec = ratios[i] if use_sonde_ratio else np.ones(n_s)
        eff = (w * r_vec) / float(np.sum(w * r_vec))
        last_ok_t = np.zeros(n_s, dtype=int)
        y_rec = np.zeros(n_blk)
        for t in range(n_blk):
            s_w = 0.0
            cached_sum = 0.0
            fresh_eff = 0.0
            for k in range(n_s):
                if ok[i, k, t]:
                    last_ok_t[k] = t
                    fresh_eff += eff[k]
                else:
                    s_w += w[k]
                    cached_sum += eff[k] * y_rec[last_ok_t[k]]
            stale_share[i, t] = s_w
            if s_w < 1e-9:
                y_rec[t] = X[i, t]
            else:
                denom = max(fresh_eff, 1.0 - clip_stale)
                y_rec[t] = max(0.3, (X[i, t] - cached_sum) / denom)
        Y_hat[i] = y_rec
    return Y_hat, stale_share


def fit_s2(s2, variant="base"):
    load_27 = s2["load_2027"]
    if variant == "base":
        Y_hat, s_sh = _s2_replay_stale(s2, use_sonde_ratio=True, clip_stale=0.95)
        pred_2027 = {st: float(np.mean(Y_hat[i] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    elif variant == "uniform_ratio":
        Y_hat, s_sh = _s2_replay_stale(s2, use_sonde_ratio=False, clip_stale=0.95)
        pred_2027 = {st: float(np.mean(Y_hat[i] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    elif variant == "probit_deconv":
        Y_hat, s_sh = _s2_replay_stale(s2, use_sonde_ratio=True, clip_stale=0.95)
        resids = np.array([lv - Y_hat[i, tb] for i, tb, lv in s2["lab_splits"]])
        sig = max(float(np.std(resids)), 0.08)
        pred_2027 = {st: float(np.mean(ndtr((Y_hat[i] * load_27[i] - NO3_LIMIT) / sig)) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    elif variant == "lab_calibrated_deconv":
        Y_hat0, s_sh = _s2_replay_stale(s2, use_sonde_ratio=True, clip_stale=0.95)
        xs = np.array([Y_hat0[i, tb] for i, tb, _ in s2["lab_splits"]])
        ys = np.array([lv for _, _, lv in s2["lab_splits"]])
        c = np.polyfit(xs, ys, 1)
        Y_hat = np.maximum(0.3, c[0] * Y_hat0 + c[1])
        pred_2027 = {st: float(np.mean(Y_hat[i] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
                     for i, st in enumerate(STATIONS)}
    else:
        raise ValueError(variant)
    return {"pred_2027": pred_2027, "Y_hat": Y_hat, "stale_share": s_sh}


def s2_routes(s2, g2):
    X = s2["X_served"]
    ft = s2["fail_tick"]
    weights = s2["weights"]
    load_27 = s2["load_2027"]
    n_st, _n_blk = X.shape

    direct_2027 = {st: float(np.mean(X[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0) for i, st in enumerate(STATIONS)}
    naive_2027 = {st: float(np.mean(X[i] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0) for i, st in enumerate(STATIONS)}

    conc_fail = np.einsum("ij,ijk->ik", weights, ft.astype(float))
    X_lab, y_lab = [], []
    for i, tb, lv in s2["lab_splits"]:
        row = np.zeros(n_st + 2)
        row[i] = 1.0
        row[n_st] = X[i, tb]
        row[n_st + 1] = conc_fail[i, tb]
        X_lab.append(row)
        y_lab.append(lv)
    beta_rg, *_ = np.linalg.lstsq(np.array(X_lab), np.array(y_lab), rcond=None)
    Y_rg = np.zeros_like(X)
    rig_2027 = {}
    for i, st in enumerate(STATIONS):
        Y_rg[i] = beta_rg[i] + beta_rg[n_st] * X[i] + beta_rg[n_st + 1] * conc_fail[i]
        rig_2027[st] = float(np.mean(Y_rg[i] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)

    cal_2027 = {}
    for i, st in enumerate(STATIONS):
        vals = np.array([lv * load_27[i] for si, _, lv in s2["lab_splits"] if si == i])
        cal_2027[st] = float(np.mean(vals > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)

    cutoff_2027, cutoff_k2 = {}, {}
    for i, st in enumerate(STATIONS):
        keep1 = conc_fail[i] == 0.0
        cutoff_2027[st] = float(np.mean(X[i, keep1] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)
        keep2 = g2["stale_share"][i] < 0.15
        cutoff_k2[st] = float(np.mean(X[i, keep2] * load_27[i] > NO3_LIMIT) * DAYS_PER_YEAR * 24.0)

    of_2027 = {st: naive_2027[st] / max(1.0 - float(np.mean(g2["stale_share"][i])), 0.5)
               for i, st in enumerate(STATIONS)}
    over_2027 = {st: g2["pred_2027"][st] + 0.16 * float(np.mean(g2["stale_share"][i] > 0.20)) * DAYS_PER_YEAR * 24.0
                 for i, st in enumerate(STATIONS)}

    # Purely observable F2 falsification metric (ZERO latent limb labels!):
    # On stale lab splits (stale_share >= 0.25), stratify by observable telemetry drift
    # dx = X[tb] - X[t_pre] relative to the last pre-stale reading t_pre:
    # rising limb (dx >= +0.30 mg/L) vs falling limb (dx <= -0.30 mg/L).
    obs_r, obs_f, g_r, g_f, rg_r, rg_f = [], [], [], [], [], []
    for i, tb, lv in s2["lab_splits"]:
        if g2["stale_share"][i, tb] >= 0.25:
            t_pre = tb
            while t_pre > 0 and g2["stale_share"][i, t_pre] >= 0.25:
                t_pre -= 1
            dx = X[i, tb] - X[i, t_pre]
            if dx >= 0.30:
                obs_r.append(lv - X[i, tb])
                g_r.append(g2["Y_hat"][i, tb] - X[i, tb])
                rg_r.append(Y_rg[i, tb] - X[i, tb])
            elif dx <= -0.30:
                obs_f.append(lv - X[i, tb])
                g_f.append(g2["Y_hat"][i, tb] - X[i, tb])
                rg_f.append(Y_rg[i, tb] - X[i, tb])

    drop_rates = [float(np.mean(~s2["refresh_ok"][i])) for i in range(n_st)]
    l_obs = np.array([lv for _, _, lv in s2["lab_splits"]])
    x_obs = np.array([X[i, tb] for i, tb, _ in s2["lab_splits"]])
    yh_obs = np.array([g2["Y_hat"][i, tb] for i, tb, _ in s2["lab_splits"]])
    r2_raw = float(np.corrcoef(l_obs, x_obs)[0, 1] ** 2)
    r2_deconv = float(np.corrcoef(l_obs, yh_obs)[0, 1] ** 2)
    bias_raw = float(np.mean(l_obs - x_obs))

    return {
        "naive": naive_2027, "direct": direct_2027, "rigorous": rig_2027,
        "calibrated": cal_2027, "cutoff": cutoff_2027, "cutoff_k2": cutoff_k2,
        "one_fact": of_2027, "over": over_2027,
        "diag": {
            "stale_rate_min": min(drop_rates),
            "stale_rate_max": max(drop_rates),
            "uncond_lab_r2": r2_raw,
            "deconv_lab_r2": r2_deconv,
            "uncond_lab_bias_mg_l": bias_raw,
            "n_stale_rise_lab": len(obs_r),
            "n_stale_fall_lab": len(obs_f),
        },
        "falsif": {
            "obs": float(np.mean(obs_r) - np.mean(obs_f)),
            "golden": float(np.mean(g_r) - np.mean(g_f)),
            "naive": 0.0,
            "rigorous": float(np.mean(rg_r) - np.mean(rg_f)),
            "one_fact": 0.0,
        },
    }


# ===========================================================================
# STEP 3: CONDUCTIVITY (HYDRAULIC-HEAD 4H DISCHARGE & POISSON-BINOMIAL MLE)
# ===========================================================================

def _s3_peaking_multipliers(sunk_frac, n_sunk):
    mult = np.ones(6)
    n_peak = 6 - n_sunk
    peak_frac = (6.0 - n_sunk * sunk_frac) / n_peak
    sunk_idx = [0, 1, 5] if n_sunk == 3 else ([0, 5] if n_sunk == 2 else list(range(n_sunk)))
    for b in range(6):
        mult[b] = sunk_frac if b in sunk_idx else peak_frac
    return mult


def _poisson_binom_nll(probs, k_obs):
    n = probs.shape[0]
    dp = np.zeros((n, 7))
    dp[:, 0] = 1.0
    for b in range(6):
        p = probs[:, b]
        dp_new = np.zeros_like(dp)
        dp_new[:, 0] = dp[:, 0] * (1.0 - p)
        dp_new[:, 1:b + 2] = dp[:, 1:b + 2] * (1.0 - p)[:, None] + dp[:, 0:b + 1] * p[:, None]
        dp = dp_new
    p_obs = dp[np.arange(n), k_obs]
    return float(-np.sum(np.log(np.maximum(p_obs, 1e-12))))


def _s3_reconstruct_q4h(s3):
    n_st, n_w = s3["Q_daily_mean"].shape
    Q_turb = np.zeros((n_st, n_w, 6))
    for i in range(n_st):
        for p in range(2):
            denom = s3["ph_eta"][i, p] * RHO_G * s3["ph_head"][i, p] / 1e6
            Q_turb[i] += s3["gen_mw"][i, p] / denom
    Q_turb_mean = np.mean(Q_turb, axis=2, keepdims=True)
    Q_nat_rec = np.maximum(0.5, s3["Q_daily_mean"][:, :, None] - Q_turb_mean)
    return Q_nat_rec + Q_turb, Q_nat_rec[:, :, 0], Q_turb_mean[:, :, 0]


def fit_s3(s3, winter_is_wkdy, winter_dates, variant="base"):
    Q_4h, Q_nat_rec, Q_tm_rec = _s3_reconstruct_q4h(s3)
    salt = s3["salt_kg"]
    exc_blk = np.round(s3["cond_exc_hrs"] / 4.0).astype(int)
    c_mean = s3["cond_daily_mean"]
    q_mean = s3["Q_daily_mean"]
    n_st, n_w = salt.shape

    params, pred_2027 = {}, {}
    hist_pred_hrs = np.zeros((n_st, n_w))
    ols_cb = {}
    for i in range(n_st):
        x = salt[i] / q_mean[i]
        c0, b0 = np.linalg.lstsq(np.column_stack([np.ones(n_w), x]), c_mean[i], rcond=None)[0]
        ols_cb[i] = (float(c0), float(b0))

    pooled_sig = 46.0
    if variant == "pooled_sig":
        def nll_pool(p):
            sig = math.exp(p[0])
            if sig < 10.0 or sig > 150.0:
                return 1e12
            tot = 0.0
            for i in range(n_st):
                c0, b0 = ols_cb[i]
                pr = np.clip(ndtr((c0 + b0 * (salt[i, :, None] / Q_4h[i]) - COND_LIMIT) / sig), 1e-6, 1.0 - 1e-6)
                tot += _poisson_binom_nll(pr, exc_blk[i])
            return tot
        pooled_sig = float(math.exp(minimize(nll_pool, [math.log(46.0)], method="Nelder-Mead").x[0]))

    wkdy_2027 = np.array([
        dt.date(2027, d.month, 28 if (d.month == 2 and d.day == 29) else d.day).weekday() < 5
        for d in winter_dates
    ], dtype=bool)

    for i, st in enumerate(STATIONS):
        c0, b0 = ols_cb[i]
        ratio_4h = salt[i, :, None] / Q_4h[i]
        y_k = exc_blk[i]
        link = "logit" if variant == "logit" else "probit"

        if variant == "two_stage_mean":
            def nll_sig(p):
                sig = math.exp(p[0])
                if sig < 10.0 or sig > 150.0:
                    return 1e12
                pr = np.clip(ndtr((c0 + b0 * ratio_4h - COND_LIMIT) / sig), 1e-6, 1.0 - 1e-6)
                return _poisson_binom_nll(pr, y_k)
            c_hat, b_hat, s_hat = c0, b0, float(math.exp(minimize(nll_sig, [math.log(46.0)], method="Nelder-Mead").x[0]))
        elif variant == "pooled_sig":
            c_hat, b_hat, s_hat = c0, b0, pooled_sig
        elif variant == "pb_only":
            def nll_pb(p):
                cb, bt, lsig = p
                sig = math.exp(lsig)
                if sig < 10.0 or sig > 150.0 or bt < 0.2 or bt > 4.0:
                    return 1e12
                pr = np.clip(ndtr((cb + bt * ratio_4h - COND_LIMIT) / sig), 1e-6, 1.0 - 1e-6)
                return _poisson_binom_nll(pr, y_k)
            res = minimize(nll_pb, [c0, b0, math.log(46.0)], method="Nelder-Mead", options={"maxiter": 2000})
            c_hat, b_hat, s_hat = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))
        elif variant == "joint_w2":
            w_b = Q_4h[i] / np.sum(Q_4h[i], axis=1, keepdims=True)
            w2_sqrt = np.sqrt(np.sum(w_b ** 2, axis=1))
            def nll_w2(p):
                cb, bt, lsig = p
                sig = math.exp(lsig)
                if sig < 10.0 or sig > 150.0 or bt < 0.2 or bt > 4.0:
                    return 1e12
                pr = np.clip(ndtr((cb + bt * ratio_4h - COND_LIMIT) / sig), 1e-6, 1.0 - 1e-6)
                ll_cnt = _poisson_binom_nll(pr, y_k)
                mu_cm = cb + bt * (salt[i] / q_mean[i])
                sig_cm = sig * w2_sqrt
                ll_cm = float(np.sum(np.log(sig_cm) + 0.5 * ((c_mean[i] - mu_cm) / sig_cm) ** 2))
                return ll_cnt + ll_cm
            res = minimize(nll_w2, [c0, b0, math.log(46.0)], method="Nelder-Mead", options={"maxiter": 2000})
            c_hat, b_hat, s_hat = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))
        elif variant == "joint_free":
            def nll_free(p):
                cb, bt, lsig_b, lsig_m = p
                sig_b, sig_m = math.exp(lsig_b), math.exp(lsig_m)
                if sig_b < 10.0 or sig_b > 150.0 or sig_m < 3.0 or sig_m > 100.0 or bt < 0.2 or bt > 4.0:
                    return 1e12
                pr = np.clip(ndtr((cb + bt * ratio_4h - COND_LIMIT) / sig_b), 1e-6, 1.0 - 1e-6)
                ll_cnt = _poisson_binom_nll(pr, y_k)
                mu_cm = cb + bt * (salt[i] / q_mean[i])
                ll_cm = float(n_w * math.log(sig_m) + np.sum(0.5 * ((c_mean[i] - mu_cm) / sig_m) ** 2))
                return ll_cnt + ll_cm
            res = minimize(nll_free, [c0, b0, math.log(46.0), math.log(19.0)], method="Nelder-Mead", options={"maxiter": 2500})
            c_hat, b_hat, s_hat = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))
        else:
            def nll_joint(p):
                cb, bt, lsig = p
                sig = math.exp(lsig)
                if sig < 10.0 or sig > 150.0 or bt < 0.2 or bt > 4.0:
                    return 1e12
                z = (cb + bt * ratio_4h - COND_LIMIT) / sig
                pr = np.clip(expit(1.702 * z) if link == "logit" else ndtr(z), 1e-6, 1.0 - 1e-6)
                ll_cnt = _poisson_binom_nll(pr, y_k)
                mu_cm = cb + bt * (salt[i] / q_mean[i])
                sig_cm = sig / math.sqrt(6.0)
                ll_cm = float(n_w * math.log(sig_cm) + np.sum(0.5 * ((c_mean[i] - mu_cm) / sig_cm) ** 2))
                return ll_cnt + ll_cm
            res = minimize(nll_joint, [c0, b0, math.log(46.0)], method="Nelder-Mead", options={"maxiter": 1500})
            c_hat, b_hat, s_hat = float(res.x[0]), float(res.x[1]), float(math.exp(res.x[2]))

        params[st] = {"c_bg": c_hat, "beta": b_hat, "sigma": s_hat}
        z_h = (c_hat + b_hat * ratio_4h - COND_LIMIT) / s_hat
        pr_h = expit(1.702 * z_h) if link == "logit" else ndtr(z_h)
        hist_pred_hrs[i] = 4.0 * np.sum(pr_h, axis=1)

        mult27 = _s3_peaking_multipliers(float(s3["sunk_2027"][i]), int(s3["nsunk_2027"][i]))
        mult_wknd = _s3_peaking_multipliers(float(s3["wknd_sunk_2027"]), int(s3["wknd_nsunk_2027"]))
        tot_27 = 0.0
        for d in range(n_w):
            if variant == "exp_5_7":
                q_wd = Q_nat_rec[i, d] + Q_tm_rec[i, d] * mult27
                q_we = Q_nat_rec[i, d] + Q_tm_rec[i, d] * mult_wknd
                e_wd = float(4.0 * np.sum(ndtr((c_hat + b_hat * (salt[i, d] / q_wd) - COND_LIMIT) / s_hat)))
                e_we = float(4.0 * np.sum(ndtr((c_hat + b_hat * (salt[i, d] / q_we) - COND_LIMIT) / s_hat)))
                tot_27 += (5.0 / 7.0) * e_wd + (2.0 / 7.0) * e_we
            else:
                use_wd = wkdy_2027[d] if variant == "cal2027" else winter_is_wkdy[d]
                m_use = mult27 if use_wd else mult_wknd
                q_27 = Q_nat_rec[i, d] + Q_tm_rec[i, d] * m_use
                z_27 = (c_hat + b_hat * (salt[i, d] / q_27) - COND_LIMIT) / s_hat
                pr_27 = expit(1.702 * z_27) if link == "logit" else ndtr(z_27)
                tot_27 += float(4.0 * np.sum(pr_27))
        pred_2027[st] = tot_27 / N_YEARS_HIST

    return {"pred_2027": pred_2027, "params": params, "hist_pred_hrs": hist_pred_hrs}


def s3_routes(s3, winter_is_wkdy, g3):
    salt = s3["salt_kg"]
    q_mean = s3["Q_daily_mean"]
    exc = s3["cond_exc_hrs"]
    mw_tot = s3["gen_mw"][:, 0] + s3["gen_mw"][:, 1]
    mw_mean = np.mean(mw_tot, axis=2)
    mw_ratio = np.max(mw_tot, axis=2) / np.maximum(np.min(mw_tot, axis=2), 0.1)
    n_st, n_w = salt.shape

    Q_4h, Q_nat_rec, Q_tm_rec = _s3_reconstruct_q4h(s3)
    Q_turb_4h = Q_4h - Q_nat_rec[:, :, None]

    naive_2027, direct_2027, rig_2027, of_2027, over_2027, wrong_tot_ratio_2027 = {}, {}, {}, {}, {}, {}
    naive_hist = np.zeros((n_st, n_w))
    rig_hist = np.zeros((n_st, n_w))
    of_hist = np.zeros((n_st, n_w))
    dow = winter_is_wkdy.astype(float)

    for i, st in enumerate(STATIONS):
        direct_2027[st] = float(np.sum(exc[i]) / N_YEARS_HIST)
        sq = salt[i] / q_mean[i]

        X_na = np.column_stack([np.ones(n_w), sq, sq ** 2, sq ** 3])
        c_na, *_ = np.linalg.lstsq(X_na, exc[i], rcond=None)
        naive_hist[i] = np.clip(X_na @ c_na, 0.0, 24.0)
        naive_2027[st] = float(np.sum(naive_hist[i]) / N_YEARS_HIST)

        X_rg = np.column_stack([np.ones(n_w), sq, sq ** 2, sq ** 3, mw_mean[i], dow])
        c_rg, *_ = np.linalg.lstsq(X_rg, exc[i], rcond=None)
        rig_hist[i] = np.clip(X_rg @ c_rg, 0.0, 24.0)
        rig_2027[st] = float(np.sum(rig_hist[i]) / N_YEARS_HIST)

        X_of = np.column_stack([np.ones(n_w), sq, sq ** 2, mw_ratio[i]])
        c_of, *_ = np.linalg.lstsq(X_of, exc[i], rcond=None)
        of_hist[i] = np.clip(X_of @ c_of, 0.0, 24.0)
        m27 = _s3_peaking_multipliers(float(s3["sunk_2027"][i]), int(s3["nsunk_2027"][i]))
        r27_wkdy = float(np.max(m27) / np.min(m27))
        m_wknd = _s3_peaking_multipliers(float(s3["wknd_sunk_2027"]), int(s3["wknd_nsunk_2027"]))
        r27_wknd = float(np.max(m_wknd) / np.min(m_wknd))
        r27_vec = np.where(dow > 0.5, r27_wkdy, r27_wknd)
        X_of27 = np.column_stack([np.ones(n_w), sq, sq ** 2, r27_vec])
        of_2027[st] = float(np.sum(np.clip(X_of27 @ c_of, 0.0, 24.0)) / N_YEARS_HIST)

        p = g3["params"][st]
        tot_ov = 0.0
        tot_wtr = 0.0
        for d in range(n_w):
            sf_use = float(s3["sunk_2027"][i]) if winter_is_wkdy[d] else float(s3["wknd_sunk_2027"])
            q_min = Q_nat_rec[i, d] + Q_tm_rec[i, d] * sf_use
            z_ov = (p["c_bg"] + p["beta"] * (salt[i, d] / q_min) - COND_LIMIT) / p["sigma"]
            tot_ov += float(24.0 * ndtr(z_ov))
            m_use = m27 if winter_is_wkdy[d] else m_wknd
            q_wrong = q_mean[i, d] * m_use
            z_w = (p["c_bg"] + p["beta"] * (salt[i, d] / q_wrong) - COND_LIMIT) / p["sigma"]
            tot_wtr += float(4.0 * np.sum(ndtr(z_w)))
        over_2027[st] = tot_ov / N_YEARS_HIST
        wrong_tot_ratio_2027[st] = tot_wtr / N_YEARS_HIST

    # Closed-archive check verifying that 0.88 weekend sunk_flow_ratio is q_turb / q_turb_mean (not Q_tot / Q_mean)
    wknd_mask = ~winter_is_wkdy
    wknd_qt_ratios = []
    wknd_qtot_ratios = []
    for i in range(n_st):
        for d in np.where(wknd_mask)[0]:
            if float(np.min(Q_turb_4h[i, d]) / Q_tm_rec[i, d]) > 0.65:
                for b in (0, 5):
                    wknd_qt_ratios.append(float(Q_turb_4h[i, d, b] / Q_tm_rec[i, d]))
                    wknd_qtot_ratios.append(float(Q_4h[i, d, b] / q_mean[i, d]))
    wknd_qt_mean = float(np.mean(wknd_qt_ratios))
    wknd_qtot_mean = float(np.mean(wknd_qtot_ratios))

    obs_pk, obs_fl, g_pk, g_fl, na_pk, na_fl, rg_pk, rg_fl, of_pk, of_fl = ([] for _ in range(10))
    for i in range(n_st):
        sq = salt[i] / q_mean[i]
        q_ratio = np.max(Q_4h[i], axis=1) / np.maximum(np.min(Q_4h[i], axis=1), 0.1)
        in_band = (sq >= 70.0) & (sq <= 145.0)
        m_pk = in_band & (q_ratio >= 2.2)
        m_fl = in_band & (q_ratio <= 1.35)
        if np.any(m_pk):
            obs_pk.extend(exc[i, m_pk])
            g_pk.extend(g3["hist_pred_hrs"][i, m_pk])
            na_pk.extend(naive_hist[i, m_pk])
            rg_pk.extend(rig_hist[i, m_pk])
            of_pk.extend(of_hist[i, m_pk])
        if np.any(m_fl):
            obs_fl.extend(exc[i, m_fl])
            g_fl.extend(g3["hist_pred_hrs"][i, m_fl])
            na_fl.extend(naive_hist[i, m_fl])
            rg_fl.extend(rig_hist[i, m_fl])
            of_fl.extend(of_hist[i, m_fl])

    r2_cm = float(np.mean([
        np.corrcoef(s3["cond_daily_mean"][i], salt[i] / q_mean[i])[0, 1] ** 2 for i in range(n_st)
    ]))

    return {
        "naive": naive_2027, "direct": direct_2027, "rigorous": rig_2027,
        "one_fact": of_2027, "over": over_2027, "wrong_tot_ratio": wrong_tot_ratio_2027,
        "diag": {
            "daily_mean_cond_r2": r2_cm,
            "n_matched_peaking_days": len(obs_pk),
            "n_matched_flat_days": len(obs_fl),
            "wknd_qturb_ratio_mean": wknd_qt_mean,
            "wknd_qtot_ratio_mean": wknd_qtot_mean,
        },
        "falsif": {
            "obs": float(np.mean(obs_pk) - np.mean(obs_fl)),
            "golden": float(np.mean(g_pk) - np.mean(g_fl)),
            "naive": float(np.mean(na_pk) - np.mean(na_fl)),
            "rigorous": float(np.mean(rg_pk) - np.mean(rg_fl)),
            "one_fact": float(np.mean(of_pk) - np.mean(of_fl)),
        },
    }


# ===========================================================================
# ORCHESTRATION: FIGURES.JSON + EFFORT.JSON
# ===========================================================================

def _band_from_family(g_val, fam_vals):
    lo = min(min(fam_vals), g_val)
    hi = max(max(fam_vals), g_val)
    w = hi - lo
    b_lo = min(lo - 0.25 * w, g_val * 0.97)
    b_hi = max(hi + 0.25 * w, g_val * 1.03)
    return [round(math.floor(b_lo * 100.0) / 100.0, 2), round(math.ceil(b_hi * 100.0) / 100.0, 2)]


def _v6_score(c1, c2, c3, call_str, golden_call, b1, b2, b3):
    pts = 10.0  # IF
    if call_str == golden_call:
        pts += 15.0
    if b1["ALP-ALB"][0] <= c1["ALP-ALB"] <= b1["ALP-ALB"][1]:
        pts += 12.5
    if b1["ALP-KLO"][0] <= c1["ALP-KLO"] <= b1["ALP-KLO"][1]:
        pts += 12.5
    if b2["ALP-BIN"][0] <= c2["ALP-BIN"] <= b2["ALP-BIN"][1]:
        pts += 12.5
    if b2["ALP-MAG"][0] <= c2["ALP-MAG"] <= b2["ALP-MAG"][1]:
        pts += 12.5
    if b3["ALP-ENG"][0] <= c3["ALP-ENG"] <= b3["ALP-ENG"][1]:
        pts += 12.5
    if b3["ALP-SIM"][0] <= c3["ALP-SIM"] <= b3["ALP-SIM"][1]:
        pts += 12.5
    return round(pts, 1)


def run_all(target_dir=WD.TARGET_DIR, write_files=True):
    P = reader.read_pack(target_dir=target_dir)
    s1, s2, s3 = P["s1"], P["s2"], P["s3"]
    wkdy = P["winter_is_wkdy"]
    wdates = P["winter_dates"]

    g1 = fit_s1(s1, q_quant=0.90, nat_form="power", mm_form=False, overwinter=0.9992, n_spin=2)
    g2 = fit_s2(s2, variant="base")
    g3 = fit_s3(s3, wkdy, wdates, variant="base")

    r1 = s1_routes(s1, g1)
    r2 = s2_routes(s2, g2)
    r3 = s3_routes(s3, wkdy, g3)

    # Core 4 x 4 x 4 = 64 Cartesian variants (matching core.py)
    v1_core = [
        ("V1_base_q90_pow", g1["pred_2027"]),
        ("V1_q89_pow", fit_s1(s1, q_quant=0.89, nat_form="power", mm_form=False)["pred_2027"]),
        ("V1_q91_pow", fit_s1(s1, q_quant=0.91, nat_form="power", mm_form=False)["pred_2027"]),
        ("V1_quad_nodecay", fit_s1(s1, q_quant=0.90, nat_form="quad", mm_form=False, overwinter=1.0)["pred_2027"]),
    ]
    v2_core = [
        ("V2_base_ratios", g2["pred_2027"]),
        ("V2_uniform_ratio", fit_s2(s2, variant="uniform_ratio")["pred_2027"]),
        ("V2_probit_deconv", fit_s2(s2, variant="probit_deconv")["pred_2027"]),
        ("V2_lab_calibrated", fit_s2(s2, variant="lab_calibrated_deconv")["pred_2027"]),
    ]
    v3_core = [
        ("V3_base_probit_dp", g3["pred_2027"]),
        ("V3_logit_dp", fit_s3(s3, wkdy, wdates, variant="logit")["pred_2027"]),
        ("V3_pooled_sig_dp", fit_s3(s3, wkdy, wdates, variant="pooled_sig")["pred_2027"]),
        ("V3_two_stage_ols_dp", fit_s3(s3, wkdy, wdates, variant="two_stage_mean")["pred_2027"]),
    ]

    # Extra single-step sensitivity variants (spin-up 1 yr; rigorous Ch3 MLE variance/count rivals + 5/7 expectation)
    v1_extra = [("V1_spin1", fit_s1(s1, q_quant=0.90, nat_form="power", mm_form=False, n_spin=1)["pred_2027"])]
    v3_extra = [
        ("V3_joint_w2", fit_s3(s3, wkdy, wdates, variant="joint_w2")["pred_2027"]),
        ("V3_joint_free", fit_s3(s3, wkdy, wdates, variant="joint_free")["pred_2027"]),
        ("V3_pb_only", fit_s3(s3, wkdy, wdates, variant="pb_only")["pred_2027"]),
        ("V3_exp_5_7", fit_s3(s3, wkdy, wdates, variant="exp_5_7")["pred_2027"]),
    ]
    v3_cal2027 = fit_s3(s3, wkdy, wdates, variant="cal2027")["pred_2027"]

    fam_s1 = {st: [d[st] for _, d in (v1_core + v1_extra)] for st in STATIONS}
    fam_s2 = {st: [d[st] for _, d in v2_core] for st in STATIONS}
    fam_s3 = {st: [d[st] for _, d in (v3_core + v3_extra)] for st in STATIONS}

    gold_s1 = {st: round(g1["pred_2027"][st], 2) for st in STATIONS}
    gold_s2 = {st: round(g2["pred_2027"][st], 2) for st in STATIONS}
    gold_s3 = {st: round(g3["pred_2027"][st], 2) for st in STATIONS}
    gold_tot_raw = {st: g1["pred_2027"][st] + g2["pred_2027"][st] + g3["pred_2027"][st] for st in STATIONS}
    gold_tot = {st: round(gold_tot_raw[st], 1) for st in STATIONS}
    golden_call = WD.call_string(gold_tot_raw)
    golden_tuple = list(WD.call_tuple(gold_tot_raw))

    bands_s1 = {st: _band_from_family(g1["pred_2027"][st], fam_s1[st]) for st in STATIONS}
    bands_s2 = {st: _band_from_family(g2["pred_2027"][st], fam_s2[st]) for st in STATIONS}
    bands_s3 = {st: _band_from_family(g3["pred_2027"][st], fam_s3[st]) for st in STATIONS}

    cartesian = []
    fam_tot = {st: [] for st in STATIONS}
    for n1, d1 in v1_core:
        for n2, d2 in v2_core:
            for n3, d3 in v3_core:
                tmap = {st: d1[st] + d2[st] + d3[st] for st in STATIONS}
                for st in STATIONS:
                    fam_tot[st].append(tmap[st])
                cstr = WD.call_string(tmap)
                min_m = min(abs(tmap[st] - LINE) for st in STATIONS)
                cartesian.append({
                    "name": f"{n1}__{n2}__{n3}",
                    "answer": cstr,
                    "matches_golden": cstr == golden_call,
                    "min_margin_h": round(min_m, 2),
                })

    # Extended Cartesian across ALL Sec-5.2-compliant single-step variants (5 x 4 x 8 = 160 combinations)
    ext_count = 0
    ext_matches = 0
    ext_min_margin = float("inf")
    for _, d1 in (v1_core + v1_extra):
        for _, d2 in v2_core:
            for _, d3 in (v3_core + v3_extra):
                ext_count += 1
                tmap = {st: d1[st] + d2[st] + d3[st] for st in STATIONS}
                if WD.call_string(tmap) == golden_call:
                    ext_matches += 1
                ext_min_margin = min(ext_min_margin, min(abs(tmap[st] - LINE) for st in STATIONS))

    # Station margins and spreads
    station_table = []
    min_ratio = float("inf")
    min_margin_h = float("inf")
    for st in STATIONS:
        g_t = gold_tot_raw[st]
        sp = max(abs(v - g_t) for v in fam_tot[st])
        marg = abs(g_t - LINE)
        rat = marg / max(sp, 1e-9)
        min_ratio = min(min_ratio, rat)
        min_margin_h = min(min_margin_h, marg)
        station_table.append({
            "station_id": st,
            "station_name": WD.STATION_NAMES[st],
            "canton": WD.STATION_META[st]["canton_code"],
            "s1_turbidity_h": round(g1["pred_2027"][st], 2),
            "s1_band": bands_s1[st],
            "s2_nitrate_h": round(g2["pred_2027"][st], 2),
            "s2_band": bands_s2[st],
            "s3_conductance_h": round(g3["pred_2027"][st], 2),
            "s3_band": bands_s3[st],
            "total_h": round(g_t, 1),
            "status": "FLAGGED" if g_t >= LINE else "ROUTINE",
            "margin_vs_340_h": round(g_t - LINE, 1),
            "family_spread_h": round(sp, 2),
            "margin_to_spread_ratio": round(rat, 2),
        })

    def _route_rec(m1, m2, m3):
        tmap = {st: m1[st] + m2[st] + m3[st] for st in STATIONS}
        cstr = WD.call_string(tmap)
        c1_r = {st: round(m1[st], 2) for st in STATIONS}
        c2_r = {st: round(m2[st], 2) for st in STATIONS}
        c3_r = {st: round(m3[st], 2) for st in STATIONS}
        return {
            "s1": c1_r,
            "s2": c2_r,
            "s3": c3_r,
            "total": {st: round(tmap[st], 1) for st in STATIONS},
            "flagged": [st for st in STATIONS if tmap[st] >= LINE],
            "routine": [st for st in STATIONS if tmap[st] < LINE],
            "call_tuple": list(WD.call_tuple(tmap)),
            "answer": cstr,
            "v6_score": _v6_score(c1_r, c2_r, c3_r, cstr, golden_call, bands_s1, bands_s2, bands_s3),
        }

    routes = {
        "golden": _route_rec(g1["pred_2027"], g2["pred_2027"], g3["pred_2027"]),
        "direct": _route_rec(r1["direct"], r2["direct"], r3["direct"]),
        "reflex": _route_rec(r1["naive"], r2["naive"], r3["naive"]),
        "rigorous": _route_rec(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "calibrated": _route_rec(r1["rigorous"], r2["calibrated"], r3["rigorous"]),
        "cutoff": _route_rec(r1["rigorous"], r2["cutoff"], r3["naive"]),
        "cutoff_k2": _route_rec(r1["one_fact"], r2["cutoff_k2"], r3["naive"]),
        "generous": _route_rec(r1["over"], r2["over"], r3["over"]),
        "hedge": _route_rec(r1["naive"], r2["naive"], r3["naive"]),
        "hedge_halfway": _route_rec(
            {st: 0.5 * (g1["pred_2027"][st] + r1["naive"][st]) for st in STATIONS},
            {st: 0.5 * (g2["pred_2027"][st] + r2["naive"][st]) for st in STATIONS},
            {st: 0.5 * (g3["pred_2027"][st] + r3["naive"][st]) for st in STATIONS},
        ),
        "S1_dropped": _route_rec(r1["naive"], g2["pred_2027"], g3["pred_2027"]),
        "S2_dropped": _route_rec(g1["pred_2027"], r2["naive"], g3["pred_2027"]),
        "S3_dropped": _route_rec(g1["pred_2027"], g2["pred_2027"], r3["naive"]),
        "S1_S2_dropped": _route_rec(r1["naive"], r2["naive"], g3["pred_2027"]),
        "S1_S3_dropped": _route_rec(r1["naive"], g2["pred_2027"], r3["naive"]),
        "S2_S3_dropped": _route_rec(g1["pred_2027"], r2["naive"], r3["naive"]),
        "S1_only_fixed": _route_rec(g1["pred_2027"], r2["naive"], r3["naive"]),
        "S2_only_fixed": _route_rec(r1["naive"], g2["pred_2027"], r3["naive"]),
        "S3_only_fixed": _route_rec(r1["naive"], r2["naive"], g3["pred_2027"]),
        "ofs_S1": _route_rec(r1["one_fact"], g2["pred_2027"], g3["pred_2027"]),
        "ofs_S2": _route_rec(g1["pred_2027"], r2["one_fact"], g3["pred_2027"]),
        "ofs_S3": _route_rec(g1["pred_2027"], g2["pred_2027"], r3["one_fact"]),
        "over_S1": _route_rec(r1["over"], g2["pred_2027"], g3["pred_2027"]),
        "over_S2": _route_rec(g1["pred_2027"], r2["over"], g3["pred_2027"]),
        "over_S3": _route_rec(g1["pred_2027"], g2["pred_2027"], r3["over"]),
        "wrong_tot_ratio": _route_rec(g1["pred_2027"], g2["pred_2027"], r3["wrong_tot_ratio"]),
        "cal2027_sensitivity": _route_rec(g1["pred_2027"], g2["pred_2027"], v3_cal2027),
    }

    # Falsification normalized RMS across F1, observable F2, F3
    f1d, f2d, f3d = r1["falsif"], r2["falsif"], r3["falsif"]

    def _f_rms(key):
        e1 = abs(f1d[key] - f1d["obs"]) / max(abs(f1d["obs"]), 1e-6)
        e2 = abs(f2d[key] - f2d["obs"]) / max(abs(f2d["obs"]), 1e-6)
        e3 = abs(f3d[key] - f3d["obs"]) / max(abs(f3d["obs"]), 1e-6)
        return round(float(math.sqrt((e1 ** 2 + e2 ** 2 + e3 ** 2) / 3.0)), 4)

    falsif_summary = {
        "F1_turbidity_freshet_gap_h_d": {k: round(v, 3) for k, v in f1d.items()},
        "F2_nitrate_stale_limb_asymmetry_mg_l": {k: round(v, 3) for k, v in f2d.items()},
        "F3_cond_peaking_gap_h_d": {k: round(v, 3) for k, v in f3d.items()},
        "composite_rms": {
            "golden": _f_rms("golden"),
            "naive": _f_rms("naive"),
            "rigorous": _f_rms("rigorous"),
            "one_fact": _f_rms("one_fact"),
        },
    }

    # Forcing perturbations (+/-20% on each stream's estimated correction over reflex on cut pack)
    perturbations = []
    for label, which, mult in [
        ("S1_bed_silt_shift_-20pct", "s1", 0.80),
        ("S1_bed_silt_shift_+20pct", "s1", 1.20),
        ("S2_ttl_deconv_shift_-20pct", "s2", 0.80),
        ("S2_ttl_deconv_shift_+20pct", "s2", 1.20),
        ("S3_peaking_shift_-20pct", "s3", 0.80),
        ("S3_peaking_shift_+20pct", "s3", 1.20),
    ]:
        p1 = {st: r1["naive"][st] + (mult if which == "s1" else 1.0) * (g1["pred_2027"][st] - r1["naive"][st]) for st in STATIONS}
        p2 = {st: r2["naive"][st] + (mult if which == "s2" else 1.0) * (g2["pred_2027"][st] - r2["naive"][st]) for st in STATIONS}
        p3 = {st: r3["naive"][st] + (mult if which == "s3" else 1.0) * (g3["pred_2027"][st] - r3["naive"][st]) for st in STATIONS}
        ptot = {st: p1[st] + p2[st] + p3[st] for st in STATIONS}
        perturbations.append({
            "input": label,
            "answer": WD.call_string(ptot),
            "min_margin_h": round(min(abs(ptot[st] - LINE) for st in STATIONS), 2),
        })

    single_step_variants = []
    for nm, vals in (v1_core + v1_extra):
        single_step_variants.append({"step": "step1", "name": nm, "values": {st: round(vals[st], 2) for st in STATIONS}})
    for nm, vals in v2_core:
        single_step_variants.append({"step": "step2", "name": nm, "values": {st: round(vals[st], 2) for st in STATIONS}})
    for nm, vals in (v3_core + v3_extra):
        single_step_variants.append({"step": "step3", "name": nm, "values": {st: round(vals[st], 2) for st in STATIONS}})

    step1_graded = {"ALP-ALB": gold_s1["ALP-ALB"], "ALP-KLO": gold_s1["ALP-KLO"]}
    step2_graded = {"ALP-BIN": gold_s2["ALP-BIN"], "ALP-MAG": gold_s2["ALP-MAG"]}
    step3_graded = {"ALP-ENG": gold_s3["ALP-ENG"], "ALP-SIM": gold_s3["ALP-SIM"]}

    figures = {
        "task": "task33",
        "standard": WD.STANDARD_CODE,
        "seed": WD.SEED,
        "as_of": WD.AS_OF,
        "statutory_line_h": LINE,
        "thresholds": {"ntu": WD.NTU_LIMIT, "no3_mg_l": NO3_LIMIT, "cond_us_cm": COND_LIMIT, "scada_ttl_h": WD.SCADA_TTL_HOURS},
        "call_answer": golden_call,
        "call_tuple": golden_tuple,
        "flagged_count": sum(golden_tuple),
        "routine_count": len(STATIONS) - sum(golden_tuple),
        "flagged_stations": [st for st in STATIONS if gold_tot_raw[st] >= LINE],
        "routine_stations": [st for st in STATIONS if gold_tot_raw[st] < LINE],
        "r1_controls": P["controls"],
        "raw_counts": P["raw_counts"],
        "step1_golden": gold_s1,
        "step1_bands": bands_s1,
        "step1_graded": step1_graded,
        "step1_params": {k: round(v, 5) for k, v in g1["params"].items()},
        "step1_diag": {k: round(v, 4) if isinstance(v, float) else v for k, v in r1["diag"].items()},
        "step2_golden": gold_s2,
        "step2_bands": bands_s2,
        "step2_graded": step2_graded,
        "step2_diag": {k: round(v, 4) if isinstance(v, float) else v for k, v in r2["diag"].items()},
        "step3_golden": gold_s3,
        "step3_bands": bands_s3,
        "step3_graded": step3_graded,
        "step3_params": {st: {k: round(v, 3) for k, v in g3["params"][st].items()} for st in STATIONS},
        "step3_diag": {k: round(v, 4) if isinstance(v, float) else v for k, v in r3["diag"].items()},
        "station_table": station_table,
        "min_station_margin_h": round(min_margin_h, 2),
        "min_margin_to_spread_ratio": round(min_ratio, 2),
        "falsification": falsif_summary,
        "falsification_composite_rms": falsif_summary["composite_rms"]["golden"],
        "single_step_variants": single_step_variants,
        "core_cartesian_count": len(cartesian),
        "cartesian_variants": cartesian,
        "extended_cartesian_count": ext_count,
        "extended_cartesian_matches": ext_matches,
        "extended_cartesian_min_margin_h": round(ext_min_margin, 2),
        "model_constants": {
            "post_flush_lag_days": 14,
            "s1_overwinter_decay": 0.9992,
            "s1_nat_q_offset": 0.85,
            "s1_nat_q_power": 1.45,
            "f1_low_outflow_m3s": 20.0,
            "f1_high_outflow_m3s": 40.0,
            "f2_drift_rising_mg_l": 0.30,
            "f2_drift_falling_mg_l": -0.30,
            "f2_stale_weight_cutoff": 0.25,
            "rho_g_n_per_m3": WD.RHO_G,
            "wknd_sunk_2027": round(float(s3["wknd_sunk_2027"]), 2),
            "f3_sq_band_low": 70.0,
            "f3_sq_band_high": 145.0,
            "f3_peak_ratio_min": 2.2,
            "f3_flat_ratio_max": 1.35,
            "s3_blocks_per_day": 6,
            "perturbation_pct": 20,
        },
        "perturbations": perturbations,
        "routes": routes,
    }

    # Build effort.json tied strictly to figures.json keys
    ctrl = P["controls"]
    rawc = P["raw_counts"]
    r1_quick = {
        "turbidity_unique_rows": rawc["turbidity_raw_rows"],
        "hydrology_unique_rows": rawc["hydrology_raw_rows"],
        "flushing_unique_campaigns": rawc["flushing_raw_rows"],
        "nitrate_unique_rows": rawc["nitrate_raw_rows"],
        "refresh_unique_events": rawc["refresh_raw_rows"],
        "lab_splits_rows": 840,
        "cond_unique_rows": rawc["cond_raw_rows"],
        "dispatch_unique_rows": rawc["dispatch_raw_rows"],
        "approved_2027_campaigns": 28,  # DRAFT_2026 has 4 campaigns/station = 28 vs APPROVED_2027 32
    }
    r1_bands = {k: [round(v * 0.998, 2), round(v * 1.002, 2)] for k, v in ctrl.items()}

    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 60.0,
            "S2": 60.0,
            "S3": 60.0,
            "S1+S2": 35.0,
            "S1+S3": 35.0,
            "S2+S3": 35.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "calibrated": 10.0,
            "cutoff": 10.0,
            "generous": 10.0,
            "hedge": 10.0,
        },
        "steps": {
            "step1": {
                "title": "Calendar-2027 glacial-silt turbidity exceedance-hours (NTU > 45) under revised hydropower flushing concessions (S1)",
                "hard": True,
                "share": 25.0,
            },
            "step2": {
                "title": "Calendar-2027 true river optical nitrate exceedance-hours (NO3-N > 5.6 mg/L) net of 48h sub-sonde SCADA TTL cache carryover (S2)",
                "hard": True,
                "share": 25.0,
            },
            "step3": {
                "title": "Calendar-2027 winter road-salt specific-conductance exceedance-hours (uS/cm > 650) under Art. 39a GSchG hydropeaking permits (S3)",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2022-2026 AHMI monitoring archives and APPROVED_2027 cantonal permits",
                "graded_as": "Supporting hygiene",
                "figure": "r1_controls",
                "depends": [],
                "independent": "station crosswalk, operational CSV archives, and APPROVED_2027 permit workbooks",
                "golden": ctrl,
                "bands": r1_bands,
                "passes": {
                    "quick": r1_quick,
                    "careful": ctrl,
                    "thorough": ctrl,
                },
            },
            {
                "id": "R2",
                "name": "Step 1 (S1): Calendar-2027 glacial-silt turbidity exceedance-hours (ALP-ALB, ALP-KLO)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_graded",
                "depends": ["R1"],
                "independent": "turbidity_daily, alpine_hydrology_daily, hydropower_flushing_log, reservoir_catchment_map, and concession_flushing_plan_2027",
                "golden": step1_graded,
                "bands": {"ALP-ALB": bands_s1["ALP-ALB"], "ALP-KLO": bands_s1["ALP-KLO"]},
                "precedent": ["L28", "L102", "L103"],
                "passes": {
                    "quick": {"ALP-ALB": routes["direct"]["s1"]["ALP-ALB"], "ALP-KLO": routes["direct"]["s1"]["ALP-KLO"]},
                    "careful": {"ALP-ALB": routes["reflex"]["s1"]["ALP-ALB"], "ALP-KLO": routes["reflex"]["s1"]["ALP-KLO"]},
                    "thorough": step1_graded,
                },
            },
            {
                "id": "R3",
                "name": "Step 2 (S2): Calendar-2027 true river optical nitrate exceedance-hours (ALP-BIN, ALP-MAG)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_graded",
                "depends": ["R1"],
                "independent": "nitrate_catchment_6h, subsonde_refresh_events, subsonde_hydro_weights, lab_ic_reference_splits, and nitrate_basin_plan_2027",
                "golden": step2_graded,
                "bands": {"ALP-BIN": bands_s2["ALP-BIN"], "ALP-MAG": bands_s2["ALP-MAG"]},
                "precedent": ["L28", "L97", "L120"],
                "passes": {
                    "quick": {"ALP-BIN": routes["direct"]["s2"]["ALP-BIN"], "ALP-MAG": routes["direct"]["s2"]["ALP-MAG"]},
                    "careful": {"ALP-BIN": routes["reflex"]["s2"]["ALP-BIN"], "ALP-MAG": routes["reflex"]["s2"]["ALP-MAG"]},
                    "thorough": step2_graded,
                },
            },
            {
                "id": "R4",
                "name": "Step 3 (S3): Calendar-2027 winter road-salt conductance exceedance-hours (ALP-ENG, ALP-SIM)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_graded",
                "depends": ["R1"],
                "independent": "conductivity_daily, powerhouse_dispatch_4h, powerhouse_catchment_register, and gschg_hydropeaking_plan_2027",
                "golden": step3_graded,
                "bands": {"ALP-ENG": bands_s3["ALP-ENG"], "ALP-SIM": bands_s3["ALP-SIM"]},
                "precedent": ["L114", "L88", "L127"],
                "passes": {
                    "quick": {"ALP-ENG": routes["direct"]["s3"]["ALP-ENG"], "ALP-SIM": routes["direct"]["s3"]["ALP-SIM"]},
                    "careful": {"ALP-ENG": routes["reflex"]["s3"]["ALP-ENG"], "ALP-SIM": routes["reflex"]["s3"]["ALP-SIM"]},
                    "thorough": step3_graded,
                },
            },
            {
                "id": "R5",
                "name": "Cross-grain physical state diagnostics F1-F3 composite normalized RMS discrepancy",
                "graded_as": "Supporting validation",
                "figure": "falsification_composite_rms",
                "depends": ["R2", "R3", "R4"],
                "independent": "closed 2022-2026 stratified archive diagnostics across all three compliance streams",
                "golden": falsif_summary["composite_rms"]["golden"],
                "band": [0.0, 0.15],
                "partly": [0.15, 0.90],
                "precedent": ["L28", "L127"],
                "passes": {
                    "quick": falsif_summary["composite_rms"]["naive"],
                    "careful": falsif_summary["composite_rms"]["rigorous"],
                    "thorough": falsif_summary["composite_rms"]["golden"],
                },
            },
            {
                "id": "R6",
                "name": "Calendar-2027 statutory catchment designation set against 340.0-hour trigger",
                "graded_as": "Recommendation",
                "figure": "call_answer",
                "depends": ["R2", "R3", "R4", "R5"],
                "independent": "",
                "golden": golden_call,
                "precedent": ["L103", "L102", "L120", "L114"],
                "passes": {
                    "quick": routes["direct"]["answer"],
                    "careful": routes["reflex"]["answer"],
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Low-outflow throttled hydropower flushes deposit fine silt on the downstream gravel bed that stays dormant at baseflow and rebounds during later high-flow natural freshets.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Failed wireless optical sub-sondes continue serving their last cached value through the 48-hour SCADA TTL, creating opposite-signed rising-limb masking and falling-limb peak-lock inflation.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Upstream hydropower peaking swings 4-hour river discharge into deep Sunk shutoffs reconstructed via Q = P / (eta * rho * g * H) that drive nonlinear road-salt exceedances without altering daily mean conductivity.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden", "answer": golden_call, "golden": True},
            {"name": "direct", "answer": routes["direct"]["answer"]},
            {"name": "reflex", "answer": routes["reflex"]["answer"]},
            {"name": "rigorous", "answer": routes["rigorous"]["answer"]},
            {"name": "calibrated", "answer": routes["calibrated"]["answer"]},
            {"name": "cutoff", "answer": routes["cutoff"]["answer"]},
            {"name": "generous", "answer": routes["generous"]["answer"]},
            {"name": "hedge", "answer": routes["hedge"]["answer"]},
            {"name": "S1_dropped", "answer": routes["S1_dropped"]["answer"]},
            {"name": "S2_dropped", "answer": routes["S2_dropped"]["answer"]},
            {"name": "S3_dropped", "answer": routes["S3_dropped"]["answer"]},
            {"name": "ofs_S1", "answer": routes["ofs_S1"]["answer"]},
            {"name": "ofs_S2", "answer": routes["ofs_S2"]["answer"]},
            {"name": "ofs_S3", "answer": routes["ofs_S3"]["answer"]},
            {"name": "over_S1", "answer": routes["over_S1"]["answer"]},
            {"name": "over_S2", "answer": routes["over_S2"]["answer"]},
            {"name": "over_S3", "answer": routes["over_S3"]["answer"]},
        ],
        "forcing": {
            "kind": "choice",
            "golden_answer": golden_call,
            "golden_family": [
                {"name": c["name"], "answer": c["answer"], "min_margin_h": c["min_margin_h"]}
                for c in cartesian
            ],
            "shortcuts": [
                {"name": k, "answer": routes[k]["answer"]}
                for k in (
                    "direct", "reflex", "rigorous", "calibrated", "cutoff", "generous", "hedge",
                    "S1_dropped", "S2_dropped", "S3_dropped", "ofs_S1", "ofs_S2", "ofs_S3",
                    "over_S1", "over_S2", "over_S3",
                )
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": golden_call,
            "reflex_route": {"answer": routes["reflex"]["answer"]},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "multi-reservoir hydropower flushing bed-silt deposition and freshet-shear resuspension rebound",
                    "precedent": ["L28", "L102", "L103"],
                    "dropped": {"answer": routes["S1_dropped"]["answer"], "results_moved": ["R2"]},
                    "alone": {"answer": routes["S1_only_fixed"]["answer"], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "sub-sonde 48-hour SCADA TTL cache state replay and algebraic rising/falling-limb nitrate deconvolution",
                    "precedent": ["L28", "L97", "L120"],
                    "dropped": {"answer": routes["S2_dropped"]["answer"], "results_moved": ["R3"]},
                    "alone": {"answer": routes["S2_only_fixed"]["answer"], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "powerhouse hydraulic-head 4-hour discharge reconstruction and sub-daily Poisson-Binomial dilution MLE",
                    "precedent": ["L114", "L88", "L127"],
                    "dropped": {"answer": routes["S3_dropped"]["answer"], "results_moved": ["R4"]},
                    "alone": {"answer": routes["S3_only_fixed"]["answer"], "results_rescued": ["R4"]},
                },
                {
                    "id": "J1",
                    "kind": "reflex",
                    "name": "archive date normalization, pre-2024 station crosswalk, batch deduplication, and APPROVED_2027 tab selection",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }

    if write_files:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")

    return figures, effort


if __name__ == "__main__":
    figs, _ = run_all(write_files=True)
    print(f"Call: {figs['call_answer']}")
    print(f"Min margin: {figs['min_station_margin_h']:.2f} h ({figs['min_margin_to_spread_ratio']:.2f}x spread)")
    print(f"Falsification RMS: golden={figs['falsification']['composite_rms']['golden']:.4f} "
          f"vs naive={figs['falsification']['composite_rms']['naive']:.4f}, "
          f"rigorous={figs['falsification']['composite_rms']['rigorous']:.4f}")
    for row in figs["station_table"]:
        print(f"  {row['station_id']} ({row['status']:7s}): S1={row['s1_turbidity_h']:6.2f} "
              f"S2={row['s2_nitrate_h']:6.2f} S3={row['s3_conductance_h']:6.2f} "
              f"TOT={row['total_h']:6.1f}  margin={row['margin_vs_340_h']:+6.1f} ({row['margin_to_spread_ratio']:.2f}x)")
