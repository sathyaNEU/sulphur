#!/usr/bin/env python3
"""Pure file-based analysis for ag_task1 v5 reading ONLY from ag_task1/target/ files.

Zero imports of core.py generative world arrays or parameters.
Reproduces every golden figure, all 12 defensible variants per step (1,728 Cartesian
combinations), held-out 2026 falsification checks F1-F3, and every shortcut route
directly from the shipped target/ CSV and XLSX archives.
"""
import csv
import datetime as dt
import itertools
import math
import os

import numpy as np
import openpyxl
from scipy.optimize import minimize
from sklearn.ensemble import HistGradientBoostingRegressor


def _parse_date(s):
    s = str(s).strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    return dt.date.fromisoformat(s[:10])


def _load_proposals(target_dir):
    wb = openpyxl.load_workbook(os.path.join(target_dir, "strategy_allocation_proposals.xlsx"), data_only=True)
    ws_m = wb["Mandate_Terms"]
    hdr = [c.value for c in ws_m[1]]
    active, withdrawn = {}, []
    for row in ws_m.iter_rows(min_row=2, values_only=True):
        d = dict(zip(hdr, row))
        if d["proposal_status"] == "ACTIVE_PROPOSAL":
            active[d["strategy_name"]] = {
                "proposal_id": d["proposal_id"],
                "submission_date": str(d["submission_date"]),
                "capital_m": float(d["sleeve_capital_brl_m"]),
                "turnover_m": float(d["planned_annual_turnover_brl_m"]),
                "fee_m": float(d["annual_platform_fee_brl_m"]),
                "hurdle_m": float(d["hurdle_net_return_brl_m"]),
                "lead_researcher": str(d["lead_researcher"]),
            }
        else:
            withdrawn.append(d)

    ws_b = wb["Target_Baskets_2027"]
    bhdr = [c.value for c in ws_b[1]]
    baskets = {s: [] for s in active}
    for row in ws_b.iter_rows(min_row=2, values_only=True):
        d = dict(zip(bhdr, row))
        if d["strategy_name"] in baskets:
            baskets[d["strategy_name"]].append((
                str(d["ticker"]),
                1.0 if str(d["planned_side"]).upper() == "BUY" else -1.0,
                float(d["planned_notional_brl_m"]),
            ))

    ws_w = wb["Intraday_Wave_Schedule_2027"]
    whdr = [c.value for c in ws_w[1]]
    waves = {s: np.zeros(8, dtype=float) for s in active}
    for row in ws_w.iter_rows(min_row=2, values_only=True):
        d = dict(zip(whdr, row))
        if d["strategy_name"] in waves:
            waves[d["strategy_name"]][int(d["bar_idx"]) - 1] = float(d["planned_slice_brl_m"])

    ws_f = wb["Forward_Market_Assumptions"]
    fhdr = [c.value for c in ws_f[1]]
    fwd = {}
    for row in ws_f.iter_rows(min_row=2, values_only=True):
        d = dict(zip(fhdr, row))
        fwd[str(d["parameter_name"])] = float(d["parameter_value"])

    wb.close()
    return active, withdrawn, baskets, waves, fwd


def _killed_exp_entries(lam, nu, gB, gC, dt_arr):
    a, b = lam + gB, nu + gC
    tr = -(a + b)
    det = a * b - lam * nu
    disc = math.sqrt(max(tr * tr - 4.0 * det, 1e-18))
    r1 = 0.5 * (tr + disc)
    r2 = 0.5 * (tr - disc)
    e1 = np.exp(r1 * dt_arr)
    e2 = np.exp(r2 * dt_arr)
    c1 = (e1 - e2) / disc
    c0 = (r1 * e2 - r2 * e1) / disc
    return c0 - a * c1, lam * c1, nu * c1, c0 - b * c1


def _killed_ctmc_nll(params, dt_arr, s0, s1, l2=0.0):
    lam, nu, gB, gC = np.exp(params)
    e00, e01, e10, e11 = _killed_exp_entries(lam, nu, gB, gC, dt_arr)
    prob = np.where((s0 == 0) & (s1 == 0), e00 * gB,
           np.where((s0 == 0) & (s1 == 1), e01 * gC,
           np.where((s0 == 1) & (s1 == 0), e10 * gB, e11 * gC)))
    if np.any(prob <= 1e-300) or not np.all(np.isfinite(prob)):
        return 1e12
    reg = l2 * float(np.sum(params ** 2)) if l2 > 0.0 else 0.0
    return float(-np.sum(np.log(prob))) + reg


def _killed_ctmc_full_nll(params, dt_arr, s0, s1, dt_init, s_init, dt_tail, s_tail):
    base = _killed_ctmc_nll(params, dt_arr, s0, s1, 0.0)
    if base >= 1e11:
        return base
    lam, nu, gB, gC = np.exp(params)
    piB = nu / (lam + nu)
    piC = 1.0 - piB
    i00, i01, i10, i11 = _killed_exp_entries(lam, nu, gB, gC, dt_init)
    p_init = np.where(s_init == 0, (piB * i00 + piC * i10) * gB, (piB * i01 + piC * i11) * gC)
    t00, t01, t10, t11 = _killed_exp_entries(lam, nu, gB, gC, dt_tail)
    p_tail = np.where(s_tail == 0, t00 + t01, t10 + t11)
    if np.any(p_init <= 1e-300) or np.any(p_tail <= 1e-300):
        return 1e12
    return base - float(np.sum(np.log(p_init)) + np.sum(np.log(p_tail)))


def _pool_pod_trans(pods, t_min=0.0, t_max=1000.0):
    dts, s0s, s1s, sts_all, als_all = [], [], [], [], []
    for ts, sts, als in pods:
        mk = (ts >= t_min) & (ts < t_max)
        t_s, st_s, al_s = ts[mk], sts[mk], als[mk]
        if len(t_s) >= 2:
            dts.append(np.diff(t_s))
            s0s.append(st_s[:-1])
            s1s.append(st_s[1:])
        sts_all.append(st_s)
        als_all.append(al_s)
    return (np.concatenate(dts), np.concatenate(s0s), np.concatenate(s1s),
            np.concatenate(sts_all), np.concatenate(als_all))


def _fit_killed_ctmc(pods, scale_m, t_min=0.0, t_max=1000.0, l2=0.0, method="BFGS", robust_mu=None, full_boundary=False):
    dt_arr, s0, s1, st_all, al_all = _pool_pod_trans(pods, t_min, t_max)
    if full_boundary:
        dt_i, s_i, dt_t, s_t = [], [], [], []
        for ts, sts, _ in pods:
            mk = (ts >= t_min) & (ts < t_max)
            t_s, st_s = ts[mk], sts[mk]
            if len(t_s) >= 1:
                dt_i.append(t_s[0] - t_min)
                s_i.append(st_s[0])
                dt_t.append(t_max - t_s[-1])
                s_t.append(st_s[-1])
        res = minimize(_killed_ctmc_full_nll, np.log([0.18, 0.30, 0.30, 0.40]),
                       args=(dt_arr, s0, s1, np.array(dt_i), np.array(s_i, dtype=int), np.array(dt_t), np.array(s_t, dtype=int)),
                       method=method)
    else:
        res = minimize(_killed_ctmc_nll, np.log([0.18, 0.30, 0.30, 0.40]),
                       args=(dt_arr, s0, s1, l2), method=method)
    lam, nu, gB, gC = [float(x) for x in np.exp(res.x)]
    piB = nu / (lam + nu)
    aB = al_all[st_all == 0]
    aC = al_all[st_all == 1]
    if robust_mu == "median":
        muB, muC = float(np.median(aB)), float(np.median(aC))
    elif robust_mu == "trim5":
        qB = np.quantile(aB, [0.05, 0.95])
        qC = np.quantile(aC, [0.05, 0.95])
        muB = float(np.mean(aB[(aB >= qB[0]) & (aB <= qB[1])]))
        muC = float(np.mean(aC[(aC >= qC[0]) & (aC <= qC[1])]))
    else:
        muB, muC = float(np.mean(aB)), float(np.mean(aC))
    gross = scale_m * (piB * muB + (1.0 - piB) * muC)
    return {"gross": gross, "piB": piB, "lam": lam, "nu": nu, "gB": gB, "gC": gC, "muB": muB, "muC": muC,
            "n_obs": int(len(st_all)), "raw_share_B": float(np.mean(st_all == 0))}


def _fit_grid_hmm(pods, scale_m, step=0.25, t_min=0.0, t_max=1000.0):
    ks, s0s, s1s, st_all, al_all = [], [], [], [], []
    for ts, sts, als in pods:
        mk = (ts >= t_min) & (ts < t_max)
        t_s, st_s, al_s = ts[mk] - t_min, sts[mk], als[mk]
        st_all.append(st_s); al_all.append(al_s)
        bins = (t_s / step).astype(int)
        ub, fi = np.unique(bins, return_index=True)
        ust = st_s[fi]
        if len(ub) >= 2:
            ks.append(np.diff(ub))
            s0s.append(ust[:-1])
            s1s.append(ust[1:])
    k_arr = np.concatenate(ks).astype(float)
    s0 = np.concatenate(s0s)
    s1 = np.concatenate(s1s)
    st_all = np.concatenate(st_all); al_all = np.concatenate(al_all)

    def nll(params):
        lam, nu, gB, gC = np.exp(params)
        tot = lam + nu
        e = math.exp(-tot * step)
        p00, p01 = (nu + lam * e) / tot, (lam - lam * e) / tot
        p10, p11 = (nu - nu * e) / tot, (lam + nu * e) / tot
        qB = 1.0 - math.exp(-gB * step)
        qC = 1.0 - math.exp(-gC * step)
        a00, a01 = p00 * (1.0 - qB), p01 * (1.0 - qC)
        a10, a11 = p10 * (1.0 - qB), p11 * (1.0 - qC)
        tr = a00 + a11
        det = a00 * a11 - a01 * a10
        disc = math.sqrt(max(tr * tr - 4.0 * det, 1e-18))
        w1 = 0.5 * (tr + disc)
        w2 = 0.5 * (tr - disc)
        if w1 <= 0.0 or w2 <= -1.0:
            return 1e12
        km1 = k_arr - 1.0
        w1p = np.power(max(w1, 1e-300), km1)
        w2p = np.power(max(w2, 1e-300), km1) if w2 > 0 else np.where(km1 == 0, 1.0, 0.0)
        c1 = (w1p - w2p) / disc
        c0 = (w1 * w2p - w2 * w1p) / disc
        ak00, ak01, ak10, ak11 = c0 + c1 * a00, c1 * a01, c1 * a10, c0 + c1 * a11
        m00 = (ak00 * p00 + ak01 * p10) * qB
        m01 = (ak00 * p01 + ak01 * p11) * qC
        m10 = (ak10 * p00 + ak11 * p10) * qB
        m11 = (ak10 * p01 + ak11 * p11) * qC
        prob = np.where((s0 == 0) & (s1 == 0), m00,
               np.where((s0 == 0) & (s1 == 1), m01,
               np.where((s0 == 1) & (s1 == 0), m10, m11)))
        if np.any(prob <= 1e-300) or not np.all(np.isfinite(prob)):
            return 1e12
        return float(-np.sum(np.log(prob)))

    res = minimize(nll, np.log([0.18, 0.30, 0.30, 0.40]), method="BFGS")
    lam, nu, gB, gC = [float(x) for x in np.exp(res.x)]
    piB = nu / (lam + nu)
    muB = float(np.mean(al_all[st_all == 0]))
    muC = float(np.mean(al_all[st_all == 1]))
    return scale_m * (piB * muB + (1.0 - piB) * muC)


def _replay_reservoir(Q_mat, V_mat, rm, kp, rh):
    nd, nb = Q_mat.shape
    F = np.zeros_like(Q_mat)
    U = np.zeros_like(Q_mat)
    R = np.minimum(rm, kp * V_mat[:, 0])
    for b in range(nb):
        if b > 0:
            R = np.minimum(rm, np.maximum(0.0, R - F[:, b - 1]) + rh * V_mat[:, b])
        F[:, b] = np.minimum(Q_mat[:, b], R)
        U[:, b] = Q_mat[:, b] - F[:, b]
    return F, U


def _fit_reservoir(Q, V, U_obs, loss_kind="l2"):
    def obj(p):
        rm, kp, rh = np.exp(p)
        _, Up = _replay_reservoir(Q, V, rm, kp, rh)
        r = Up - U_obs
        if loss_kind == "l1":
            return float(np.mean(np.abs(r)))
        if loss_kind == "huber":
            return float(np.mean(np.where(np.abs(r) <= 0.15, 0.5 * r * r, 0.15 * (np.abs(r) - 0.075))))
        return float(np.mean(r * r))
    res = minimize(obj, np.log([5.5, 0.42, 0.055]), method="Nelder-Mead", options={"maxiter": 600})
    return tuple(float(x) for x in np.exp(res.x))


def _fit_drift(vol, U, V, drift, kind="ols"):
    X = np.column_stack([np.ones(U.size), vol.ravel(), (U / V).ravel()])
    y = drift.ravel()
    if kind == "huber":
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(10):
            r = y - X @ b
            w = np.where(np.abs(r) <= 4.0, 1.0, 4.0 / np.maximum(np.abs(r), 1e-9))
            b = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ y)
        return b
    if kind == "u_only_clipped":
        mk = U.ravel() > 1e-6
        return np.linalg.lstsq(X[mk], y[mk], rcond=None)[0]
    return np.linalg.lstsq(X, y, rcond=None)[0]


def run_analysis(target_dir):
    active, withdrawn, baskets, waves, fwd = _load_proposals(target_dir)
    strategies = list(active.keys())
    strat_idx = {s: i for i, s in enumerate(strategies)}
    n_strat = len(strategies)
    trading_days_2027 = int(round(fwd["trading_days_2027"]))
    sleeve_cap = fwd["sleeve_capital_brl_m"]
    hurdle = fwd["hurdle_net_return_brl_m"]
    budget = fwd["budget_total_brl_m"]
    slope_2027 = fwd["forward_di_curve_slope_bps"]
    rv_2027 = fwd["implied_rv_20d_pct"]
    scale_m = trading_days_2027 * sleeve_cap / 10000.0  # 3.75

    # ================= STEP 1: LOAD & ANALYZE SIGNAL AUDITS =================
    seen_aid = set()
    raw_audit_rows = 0
    pct_rows = 0
    slash_audit = 0
    pod_buckets = {s: {} for s in strategies}
    with open(os.path.join(target_dir, "strategy_signal_audit_log_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_audit_rows += 1
            aid = r["audit_id"]
            if aid in seen_aid:
                continue
            seen_aid.add(aid)
            if "/" in r["audit_timestamp"]:
                slash_audit += 1
            s = r["strategy_name"]
            if s not in pod_buckets:
                continue
            val = float(r["realized_alpha_value"])
            if r["alpha_unit"] == "PCT_PER_DAY":
                val *= 100.0
                pct_rows += 1
            st_i = 0 if r["regime_state"] == "BENIGN" else 1
            pod_buckets[s].setdefault(r["pod_id"], []).append((float(r["trading_day_t"]), st_i, val))

    s1_pods = {}
    for s in strategies:
        pods = []
        for pid in sorted(pod_buckets[s].keys()):
            arr = sorted(pod_buckets[s][pid], key=lambda x: x[0])
            pods.append((
                np.array([x[0] for x in arr]),
                np.array([x[1] for x in arr], dtype=int),
                np.array([x[2] for x in arr]),
            ))
        s1_pods[s] = pods

    s1_fits = {s: _fit_killed_ctmc(s1_pods[s], scale_m) for s in strategies}
    g1 = {s: s1_fits[s]["gross"] for s in strategies}

    # 12 Step 1 defensible variants
    v1 = {
        "S1_v01_killed_ctmc_23_26": g1,
        "S1_v02_killed_ctmc_24_26": {s: _fit_killed_ctmc(s1_pods[s], scale_m, t_min=250.0)["gross"] for s in strategies},
        "S1_v03_killed_ctmc_25_26": {s: _fit_killed_ctmc(s1_pods[s], scale_m, t_min=500.0)["gross"] for s in strategies},
        "S1_v04_killed_ctmc_l2_pen": {s: _fit_killed_ctmc(s1_pods[s], scale_m, l2=0.05)["gross"] for s in strategies},
        "S1_v05_killed_ctmc_full_boundary": {s: _fit_killed_ctmc(s1_pods[s], scale_m, full_boundary=True)["gross"] for s in strategies},
        "S1_v06_killed_ctmc_median_mu": {s: _fit_killed_ctmc(s1_pods[s], scale_m, robust_mu="median")["gross"] for s in strategies},
        "S1_v07_killed_ctmc_trim5_mu": {s: _fit_killed_ctmc(s1_pods[s], scale_m, robust_mu="trim5")["gross"] for s in strategies},
        "S1_v08_iiw_23_26": {},
        "S1_v09_iiw_24_26": {},
        "S1_v10_grid_hmm_025d": {s: _fit_grid_hmm(s1_pods[s], scale_m, step=0.25) for s in strategies},
        "S1_v11_grid_hmm_050d": {s: _fit_grid_hmm(s1_pods[s], scale_m, step=0.50) for s in strategies},
        "S1_v12_pod_mean_ctmc": {s: float(np.mean([_fit_killed_ctmc([p], scale_m)["gross"] for p in s1_pods[s]])) for s in strategies},
    }
    for s in strategies:
        _, _, _, st_all, _ = _pool_pod_trans(s1_pods[s], 0.0, 1000.0)
        f = s1_fits[s]
        wB, wC = np.sum(st_all == 0) / f["gB"], np.sum(st_all == 1) / f["gC"]
        v1["S1_v08_iiw_23_26"][s] = scale_m * ((wB / (wB + wC)) * f["muB"] + (wC / (wB + wC)) * f["muC"])
        _, _, _, st24, _ = _pool_pod_trans(s1_pods[s], 250.0, 1000.0)
        f24 = _fit_killed_ctmc(s1_pods[s], scale_m, t_min=250.0)
        wB24, wC24 = np.sum(st24 == 0) / f24["gB"], np.sum(st24 == 1) / f24["gC"]
        v1["S1_v09_iiw_24_26"][s] = scale_m * ((wB24 / (wB24 + wC24)) * f24["muB"] + (wC24 / (wB24 + wC24)) * f24["muC"])

    # Step 1 shortcuts & F1 held-out 2026
    riv1 = {k: {} for k in ["row_mean", "locf_dt", "right_dt", "trapezoidal_dt", "discrete_markov", "naive_ctmc_no_gamma", "one_fact_inverse_dt_only", "over_squared_iiw"]}
    nll_k26, nll_n26, n_obs26 = 0.0, 0.0, 0
    for s in strategies:
        dt_a, s0, s1_st, st_all, al_all = _pool_pod_trans(s1_pods[s], 0.0, 1000.0)
        muB, muC = float(np.mean(al_all[st_all == 0])), float(np.mean(al_all[st_all == 1]))
        riv1["row_mean"][s] = scale_m * float(np.mean(al_all))
        pB_l = float(np.sum((s0 == 0) * dt_a) / np.sum(dt_a))
        pB_r = float(np.sum((s1_st == 0) * dt_a) / np.sum(dt_a))
        riv1["locf_dt"][s] = scale_m * (pB_l * muB + (1.0 - pB_l) * muC)
        riv1["right_dt"][s] = scale_m * (pB_r * muB + (1.0 - pB_r) * muC)
        pB_tr = 0.5 * (pB_l + pB_r)
        riv1["trapezoidal_dt"][s] = scale_m * (pB_tr * muB + (1.0 - pB_tr) * muC)
        p01 = float(np.sum((s0 == 0) & (s1_st == 1)) / np.sum(s0 == 0))
        p10 = float(np.sum((s0 == 1) & (s1_st == 0)) / np.sum(s0 == 1))
        pB_dm = p10 / (p01 + p10)
        riv1["discrete_markov"][s] = scale_m * (pB_dm * muB + (1.0 - pB_dm) * muC)
        def _nll_nv(p):
            lm, nv = np.exp(p); tot = lm + nv; e = np.exp(-tot * dt_a)
            pr = np.where((s0 == 0) & (s1_st == 0), (nv + lm * e) / tot,
                 np.where((s0 == 0) & (s1_st == 1), (lm - lm * e) / tot,
                 np.where((s0 == 1) & (s1_st == 0), (nv - nv * e) / tot, (lm + nv * e) / tot)))
            return float(-np.sum(np.log(np.clip(pr, 1e-300, 1.0))))
        lm_n, nv_n = np.exp(minimize(_nll_nv, np.log([0.2, 0.3]), method="BFGS").x)
        pB_nc = nv_n / (lm_n + nv_n)
        riv1["naive_ctmc_no_gamma"][s] = scale_m * (pB_nc * muB + (1.0 - pB_nc) * muC)
        gB_nv = 1.0 / float(np.mean(dt_a[(s0 == 0) & (s1_st == 0)]))
        gC_nv = 1.0 / float(np.mean(dt_a[(s0 == 1) & (s1_st == 1)]))
        w1, w2 = np.sum(st_all == 0) / gB_nv, np.sum(st_all == 1) / gC_nv
        riv1["one_fact_inverse_dt_only"][s] = scale_m * ((w1 / (w1 + w2)) * muB + (w2 / (w1 + w2)) * muC)
        f = s1_fits[s]
        wo1, wo2 = np.sum(st_all == 0) / (f["gB"] ** 2), np.sum(st_all == 1) / (f["gC"] ** 2)
        riv1["over_squared_iiw"][s] = scale_m * ((wo1 / (wo1 + wo2)) * muB + (wo2 / (wo1 + wo2)) * muC)

        # F1 held-out 2026
        f25 = _fit_killed_ctmc(s1_pods[s], scale_m, 0.0, 750.0)
        dt25, s0_25, s1_25, _, _ = _pool_pod_trans(s1_pods[s], 0.0, 750.0)
        g_pl = 1.0 / float(np.mean(dt25))
        def _nll_nv25(p):
            lm, nv = np.exp(p); tot = lm + nv; e = np.exp(-tot * dt25)
            pr = np.where((s0_25 == 0) & (s1_25 == 0), (nv + lm * e) / tot,
                 np.where((s0_25 == 0) & (s1_25 == 1), (lm - lm * e) / tot,
                 np.where((s0_25 == 1) & (s1_25 == 0), (nv - nv * e) / tot, (lm + nv * e) / tot)))
            return float(-np.sum(np.log(np.clip(pr, 1e-300, 1.0))))
        lm25, nv25 = np.exp(minimize(_nll_nv25, np.log([0.2, 0.3]), method="BFGS").x)
        dt26, s0_26, s1_26, _, _ = _pool_pod_trans(s1_pods[s], 750.0, 1000.0)
        n_obs26 += len(dt26)
        nll_k26 += _killed_ctmc_nll(np.log([f25["lam"], f25["nu"], f25["gB"], f25["gC"]]), dt26, s0_26, s1_26)
        nll_n26 += _killed_ctmc_nll(np.log([lm25, nv25, g_pl, g_pl]), dt26, s0_26, s1_26)

    # ================= STEP 2: LOAD & ANALYZE FILLS + BTC + MACRO =================
    macro_slope = {}
    months_list = []
    with open(os.path.join(target_dir, "brazil_macro_ois_rates_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ym = r["rate_month"]
            months_list.append(ym)
            macro_slope[ym] = float(r["di_curve_slope_bps"])
    mo_idx_map = {ym: i for i, ym in enumerate(months_list)}

    tickers_set = set()
    btc_raw = {}
    with open(os.path.join(target_dir, "b3_btc_lending_balances_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tk, ym = r["ticker"], r["balance_month"]
            tickers_set.add(tk)
            btc_raw[(tk, ym)] = (float(r["margin_long_shares"]), float(r["margin_short_shares"]), float(r["total_lending_pool_shares"]))
    tickers = sorted(tickers_set)
    tk_idx = {tk: i for i, tk in enumerate(tickers)}
    n_tk, n_mo = len(tickers), len(months_list)
    L_mat = np.zeros((n_tk, n_mo)); S_mat = np.zeros((n_tk, n_mo)); P_mat = np.zeros((n_tk, n_mo))
    for (tk, ym), (lv, sv, pv) in btc_raw.items():
        i, j = tk_idx[tk], mo_idx_map[ym]
        L_mat[i, j], S_mat[i, j], P_mat[i, j] = lv, sv, pv
    m_ratio = (L_mat - S_mat) / (L_mat + S_mat)
    m_log = np.log(L_mat / S_mat)
    m_pool = (L_mat - S_mat) / P_mat
    m_sign = np.sign(L_mat - S_mat)

    seen_fid = set()
    raw_fills = 0
    slash_fills = 0
    f_strat_l, f_mo_l, f_stk_l, f_side_l, f_rv_l, f_not_l, f_mk_l = [], [], [], [], [], [], []
    with open(os.path.join(target_dir, "strategy_execution_fills_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_fills += 1
            fid = r["fill_id"]
            if fid in seen_fid:
                continue
            seen_fid.add(fid)
            if "/" in r["trade_date"]:
                slash_fills += 1
            s = r["strategy_name"]
            if s not in strat_idx:
                continue
            f_strat_l.append(strat_idx[s])
            f_mo_l.append(mo_idx_map[r["trade_month"]])
            f_stk_l.append(tk_idx[r["ticker"]])
            f_side_l.append(1.0 if r["side"] == "BUY" else -1.0)
            f_rv_l.append(float(r["realized_vol_20d_pct"]))
            f_not_l.append(float(r["notional_brl_k"]))
            f_mk_l.append(float(r["markout_5m_bps"]))

    f_strat = np.array(f_strat_l, dtype=int)
    f_mo = np.array(f_mo_l, dtype=int)
    f_stk = np.array(f_stk_l, dtype=int)
    f_side = np.array(f_side_l)
    f_rv = np.array(f_rv_l)
    f_not = np.array(f_not_l)
    f_mk = np.array(f_mk_l)
    slope_arr = np.array([macro_slope[ym] for ym in months_list])
    f_slp = slope_arr[f_mo]

    def _fit_s2(proxy, mask, win, huber=False, wls=False):
        z = proxy[f_stk[mask], f_mo[mask]]
        X = np.column_stack([np.eye(n_strat)[f_strat[mask]], f_rv[mask], np.abs(f_slp[mask]), z * f_side[mask] * f_slp[mask]])
        y = f_mk[mask]
        w = f_not[mask] if wls else np.ones_like(y)
        if huber:
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            for _ in range(12):
                res_r = y - X @ b
                hw = np.where(np.abs(res_r) <= 12.0, 1.0, 12.0 / np.maximum(np.abs(res_r), 1e-9)) * w
                b = np.linalg.solve((X * hw[:, None]).T @ X, (X * hw[:, None]).T @ y)
        else:
            b = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ y)
        out = {}
        for s in strategies:
            si = strat_idx[s]
            stks = np.array([tk_idx[x[0]] for x in baskets[s]], dtype=int)
            sides = np.array([x[1] for x in baskets[s]])
            wts = np.array([x[2] for x in baskets[s]])
            z27 = proxy[stks, win].mean(axis=1)
            Xt = np.column_stack([np.eye(n_strat)[np.full(len(stks), si)], np.full(len(stks), rv_2027),
                                  np.full(len(stks), abs(slope_2027)), z27 * sides * slope_2027])
            out[s] = float(np.sum(wts * (Xt @ b)) / 10000.0)
        return out, b

    all_m = np.ones(len(f_mk), dtype=bool)
    g2, b2_gold = _fit_s2(m_ratio, all_m, slice(36, 48))
    v2 = {
        "S2_v01_ratio_fy26_ols": g2,
        "S2_v02_ratio_q4_26": _fit_s2(m_ratio, all_m, slice(45, 48))[0],
        "S2_v03_ratio_h2_26": _fit_s2(m_ratio, all_m, slice(42, 48))[0],
        "S2_v04_ratio_dec26": _fit_s2(m_ratio, all_m, slice(47, 48))[0],
        "S2_v05_ratio_24_26_fit": _fit_s2(m_ratio, f_mo >= 12, slice(36, 48))[0],
        "S2_v06_ratio_25_26_fit": _fit_s2(m_ratio, f_mo >= 24, slice(36, 48))[0],
        "S2_v07_ratio_huber": _fit_s2(m_ratio, all_m, slice(36, 48), huber=True)[0],
        "S2_v08_ratio_notional_wls": _fit_s2(m_ratio, all_m, slice(36, 48), wls=True)[0],
        "S2_v09_log_ls_fy26": _fit_s2(m_log, all_m, slice(36, 48))[0],
        "S2_v10_log_ls_q4_26": _fit_s2(m_log, all_m, slice(45, 48))[0],
        "S2_v11_pool_norm_fy26": _fit_s2(m_pool, all_m, slice(36, 48))[0],
        "S2_v12_sign_ls_fy26": _fit_s2(m_sign, all_m, slice(36, 48))[0],
    }

    # Step 2 shortcuts & F2
    X_main = np.column_stack([np.eye(n_strat)[f_strat], f_rv, np.abs(f_slp)])
    b_main = np.linalg.lstsq(X_main, f_mk, rcond=None)[0]
    resid_main = f_mk - X_main @ b_main
    r2_main = float(1.0 - np.var(resid_main) / np.var(f_mk))
    m_tr = m_ratio[f_stk, f_mo]
    X_full3 = np.column_stack([X_main, m_tr * f_side * f_slp])
    resid_full3 = f_mk - X_full3 @ b2_gold
    r2_full3 = float(1.0 - np.var(resid_full3) / np.var(f_mk))
    # 2024-2025 BTC positioning shift & 18-month settled stationarity (2025-07..2026-12)
    m23_mean = m_ratio[:, 0:12].mean(axis=1)
    m26_mean = m_ratio[:, 36:48].mean(axis=1)
    mh2_25 = m_ratio[:, 30:36].mean(axis=1)
    m23_25 = m_ratio[:, 0:36].mean(axis=1)
    btc_corr_23_26 = float(np.corrcoef(m23_mean, m26_mean)[0, 1])
    btc_corr_h2_25_26 = float(np.corrcoef(mh2_25, m26_mean)[0, 1])
    btc_oos_rmse_23_25 = float(np.sqrt(np.mean((m26_mean - m23_25) ** 2)))
    btc_oos_rmse_h2_25 = float(np.sqrt(np.mean((m26_mean - mh2_25) ** 2)))
    marg_corrs = {
        "m": float(np.corrcoef(resid_main, m_tr)[0, 1]),
        "side": float(np.corrcoef(resid_main, f_side)[0, 1]),
        "slope": float(np.corrcoef(resid_main, f_slp)[0, 1]),
        "m_side": float(np.corrcoef(resid_main, m_tr * f_side)[0, 1]),
        "m_slope": float(np.corrcoef(resid_main, m_tr * f_slp)[0, 1]),
        "side_slope": float(np.corrcoef(resid_main, f_side * f_slp)[0, 1]),
        "m_side_slope": float(np.corrcoef(resid_main, m_tr * f_side * f_slp)[0, 1]),
    }
    riv2 = {}
    riv2["main_ols_no_btc"] = {
        s: float(active[s]["turnover_m"] * (b_main[strat_idx[s]] + b_main[6] * rv_2027 + b_main[7] * abs(slope_2027)) / 10000.0)
        for s in strategies
    }
    X_2w = np.column_stack([X_main, m_tr, f_side, f_slp, m_tr * f_side, m_tr * f_slp, f_side * f_slp])
    b_2w = np.linalg.lstsq(X_2w, f_mk, rcond=None)[0]
    riv2["all_2way_ols_with_btc"] = {}
    for s in strategies:
        si = strat_idx[s]
        stks = np.array([tk_idx[x[0]] for x in baskets[s]], dtype=int)
        sides = np.array([x[1] for x in baskets[s]])
        wts = np.array([x[2] for x in baskets[s]])
        m26 = m_ratio[stks, 36:].mean(axis=1)
        Xt = np.column_stack([np.eye(n_strat)[np.full(len(stks), si)], np.full(len(stks), rv_2027),
                              np.full(len(stks), abs(slope_2027)), m26, sides, np.full(len(stks), slope_2027),
                              m26 * sides, m26 * slope_2027, sides * slope_2027])
        riv2["all_2way_ols_with_btc"][s] = float(np.sum(wts * (Xt @ b_2w)) / 10000.0)

    for key, mfe in [("stock_fe_4yr_no_btc", all_m), ("stock_fe_2026_no_btc", f_mo >= 36)]:
        out_fe = {}
        for s in strategies:
            si = strat_idx[s]
            base_bps = b_main[si] + b_main[6] * rv_2027 + b_main[7] * abs(slope_2027)
            tot_cost = 0.0
            for tk, sd, wt in baskets[s]:
                k = tk_idx[tk]
                mk = mfe & (f_stk == k)
                if mk.sum() >= 3:
                    xk = f_side[mk] * f_slp[mk]
                    bk = float(np.dot(xk, resid_main[mk]) / (np.dot(xk, xk) + 2e4))
                else:
                    bk = 0.0
                tot_cost += wt * (base_bps + bk * sd * slope_2027) / 10000.0
            out_fe[s] = float(tot_cost)
        riv2[key] = out_fe

    X_gb_raw = np.column_stack([f_strat, f_rv, np.abs(f_slp), f_slp, f_side, L_mat[f_stk, f_mo], S_mat[f_stk, f_mo], P_mat[f_stk, 0]])
    gb_raw = HistGradientBoostingRegressor(max_depth=6, max_iter=300, random_state=42).fit(X_gb_raw, f_mk)
    riv2["gbdt_raw_btc"] = {}
    for s in strategies:
        si = strat_idx[s]
        stks = np.array([tk_idx[x[0]] for x in baskets[s]], dtype=int)
        sides = np.array([x[1] for x in baskets[s]])
        wts = np.array([x[2] for x in baskets[s]])
        Xt = np.column_stack([np.full(len(stks), si), np.full(len(stks), rv_2027), np.full(len(stks), abs(slope_2027)),
                              np.full(len(stks), slope_2027), sides, L_mat[stks, 36:].mean(1), S_mat[stks, 36:].mean(1), P_mat[stks, 0]])
        riv2["gbdt_raw_btc"][s] = float(np.sum(wts * gb_raw.predict(Xt)) / 10000.0)
    riv2["one_fact_4yr_avg_m"] = _fit_s2(m_ratio, all_m, slice(0, 48))[0]

    # F2 held-out 2026
    tr25 = f_mo < 36
    te26 = (f_mo >= 36) & (np.abs(f_slp) >= 60.0)
    _, b3_25 = _fit_s2(m_ratio, tr25, slice(24, 36))
    bm_25 = np.linalg.lstsq(X_main[tr25], f_mk[tr25], rcond=None)[0]
    p3_te = np.column_stack([X_main[te26], m_tr[te26] * f_side[te26] * f_slp[te26]]) @ b3_25
    pm_te = X_main[te26] @ bm_25
    gk = f_mo[te26] * 2 + (m_tr[te26] * f_side[te26] > 0).astype(int)
    e3, em = [], []
    for uk in np.unique(gk):
        mk = gk == uk
        e3.append(float(np.mean(f_mk[te26][mk] - p3_te[mk])))
        em.append(float(np.mean(f_mk[te26][mk] - pm_te[mk])))
    f2_rmse_3w = float(np.sqrt(np.mean(np.array(e3) ** 2)))
    f2_rmse_mn = float(np.sqrt(np.mean(np.array(em) ** 2)))

    # ================= STEP 3: LOAD & ANALYZE INTRADAY BARS =================
    seen_bid = set()
    raw_bars = 0
    slash_bars = 0
    bars_by_s = {s: {} for s in strategies}
    with open(os.path.join(target_dir, "intraday_order_book_bars_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_bars += 1
            bid = r["bar_id"]
            if bid in seen_bid:
                continue
            seen_bid.add(bid)
            if "/" in r["trade_date"]:
                slash_bars += 1
            s = r["strategy_name"]
            if s not in bars_by_s:
                continue
            td = _parse_date(r["trade_date"])
            bi = int(r["bar_idx"]) - 1
            bars_by_s[s].setdefault(td, [None] * 8)[bi] = (
                float(r["lit_market_volume_brl_m"]),
                float(r["intraday_vol_bps"]),
                float(r["submitted_slice_brl_m"]),
                float(r["executed_fill_brl_m"]),
                float(r["unfilled_brl_m"]),
                float(r["post_bar_drift_bps"]),
            )

    s3_mats = {}
    for s in strategies:
        dates_s = sorted(bars_by_s[s].keys())
        nd = len(dates_s)
        V = np.zeros((nd, 8)); vol = np.zeros((nd, 8)); Q = np.zeros((nd, 8))
        F = np.zeros((nd, 8)); U = np.zeros((nd, 8)); dr = np.zeros((nd, 8))
        for di, td in enumerate(dates_s):
            for bi in range(8):
                V[di, bi], vol[di, bi], Q[di, bi], F[di, bi], U[di, bi], dr[di, bi] = bars_by_s[s][td][bi]
        s3_mats[s] = {"V": V, "vol": vol, "Q": Q, "F": F, "U": U, "drift": dr}

    all_vol = np.concatenate([s3_mats[s]["vol"].ravel() for s in strategies])
    all_U = np.concatenate([s3_mats[s]["U"].ravel() for s in strategies])
    all_V = np.concatenate([s3_mats[s]["V"].ravel() for s in strategies])
    all_dr = np.concatenate([s3_mats[s]["drift"].ravel() for s in strategies])
    bd_pool_ols = _fit_drift(all_vol, all_U, all_V, all_dr, "ols")
    bd_pool_hub = _fit_drift(all_vol, all_U, all_V, all_dr, "huber")
    bd_pool_clp = _fit_drift(all_vol, all_U, all_V, all_dr, "u_only_clipped")
    rm_p, kp_p, rh_p = _fit_reservoir(
        np.vstack([s3_mats[s]["Q"] for s in strategies]),
        np.vstack([s3_mats[s]["V"] for s in strategies]),
        np.vstack([s3_mats[s]["U"] for s in strategies]), "l2"
    )

    def _s3_cost(Q27, Vm, volm, rm, kp, rh, bd):
        _, U27 = _replay_reservoir(Q27, Vm, rm, kp, rh)
        return float(np.sum(U27 * (bd[0] + bd[1] * volm + bd[2] * U27 / Vm) / 1e4) * (trading_days_2027 / Vm.shape[0]))

    g3 = {}
    s3_params = {}
    v3 = {k: {} for k in [
        "S3_v01_nls_pool_ols_24_26", "S3_v02_nls_pool_huber", "S3_v03_nls_clipped_drift",
        "S3_v04_nls_per_strat_drift", "S3_v05_l1_pool_ols", "S3_v06_huber_pool_ols",
        "S3_v07_nls_25_26_replay", "S3_v08_nls_26_only_replay", "S3_v09_nls_25_26_fit_all_rep",
        "S3_v10_huber_25_26_replay", "S3_v11_l1_per_strat_drift", "S3_v12_pool_res_params",
    ]}
    riv3 = {k: {} for k in ["static_rate_x_mean_drift", "sched_bar_marginal_avg", "single_bar_gbdt", "lag1_gbdt", "one_fact_replay_mean_drift", "over_zero_refill"]}
    f3_sq_r, f3_sq_g1, f3_sq_st, f3_sq_mb, f3_n = 0.0, 0.0, 0.0, 0.0, 0
    iso_act_sum, iso_mb_sum, iso_n = 0.0, 0.0, 0
    faria_iso_zero_n = 0

    for s in strategies:
        d = s3_mats[s]
        Q, V, vol, U, dr = d["Q"], d["V"], d["vol"], d["U"], d["drift"]
        nd = Q.shape[0]
        Q27 = np.tile(waves[s], (nd, 1))
        rm2, kp2, rh2 = _fit_reservoir(Q, V, U, "l2")
        rm1, kp1, rh1 = _fit_reservoir(Q, V, U, "l1")
        rmh, kph, rhh = _fit_reservoir(Q, V, U, "huber")
        rm25, kp25, rh25 = _fit_reservoir(Q[250:], V[250:], U[250:], "l2")
        bd_s = _fit_drift(vol, U, V, dr, "ols")
        s3_params[s] = {"R_max": rm2, "kappa": kp2, "rho": rh2}

        g3[s] = _s3_cost(Q27, V, vol, rm2, kp2, rh2, bd_pool_ols)
        v3["S3_v01_nls_pool_ols_24_26"][s] = g3[s]
        v3["S3_v02_nls_pool_huber"][s] = _s3_cost(Q27, V, vol, rm2, kp2, rh2, bd_pool_hub)
        v3["S3_v03_nls_clipped_drift"][s] = _s3_cost(Q27, V, vol, rm2, kp2, rh2, bd_pool_clp)
        v3["S3_v04_nls_per_strat_drift"][s] = _s3_cost(Q27, V, vol, rm2, kp2, rh2, bd_s)
        v3["S3_v05_l1_pool_ols"][s] = _s3_cost(Q27, V, vol, rm1, kp1, rh1, bd_pool_ols)
        v3["S3_v06_huber_pool_ols"][s] = _s3_cost(Q27, V, vol, rmh, kph, rhh, bd_pool_ols)
        v3["S3_v07_nls_25_26_replay"][s] = _s3_cost(Q27[250:], V[250:], vol[250:], rm2, kp2, rh2, bd_pool_ols)
        v3["S3_v08_nls_26_only_replay"][s] = _s3_cost(Q27[500:], V[500:], vol[500:], rm2, kp2, rh2, bd_pool_ols)
        v3["S3_v09_nls_25_26_fit_all_rep"][s] = _s3_cost(Q27, V, vol, rm25, kp25, rh25, bd_pool_ols)
        v3["S3_v10_huber_25_26_replay"][s] = _s3_cost(Q27[250:], V[250:], vol[250:], rmh, kph, rhh, bd_pool_hub)
        v3["S3_v11_l1_per_strat_drift"][s] = _s3_cost(Q27, V, vol, rm1, kp1, rh1, bd_s)
        v3["S3_v12_pool_res_params"][s] = _s3_cost(Q27, V, vol, rm_p, kp_p, rh_p, bd_pool_ols)

        u_rate = float(np.sum(U) / np.sum(Q))
        mdr = float(np.mean(dr[Q > 0]))
        riv3["static_rate_x_mean_drift"][s] = float(np.sum(Q27) * (trading_days_2027 / nd) * u_rate * mdr / 1e4)
        # Scheduled-bar marginal product average (active rows Q > 0 per strategy x bar, summed on active 2027 bars)
        mb_bar = np.array([float(np.mean((U[:, b] * dr[:, b])[Q[:, b] > 0])) for b in range(8)])
        riv3["sched_bar_marginal_avg"][s] = float(np.sum(mb_bar[waves[s] > 0]) * trading_days_2027 / 1e4)
        if s == "Faria Lima Dispersion":
            # Historical isolated Bar 1 / Bar 5 sessions (at most 1 active bar or non-adjacent Bar 1 & Bar 5 with zero unfilled)
            b1_iso = (Q[:, 0] > 0) & (Q[:, 1] == 0)
            b5_iso = (Q[:, 4] > 0) & (Q[:, 3] == 0) & (Q[:, 5] == 0)
            # Sessions where active bars are isolated (no adjacent active bars) and include Bar 1 or Bar 5
            adj = np.any((Q[:, :-1] > 0) & (Q[:, 1:] > 0), axis=1)
            iso_b15 = (~adj) & ((Q[:, 0] > 0) | (Q[:, 4] > 0))
            faria_iso_zero_n = int(np.sum(iso_b15 & (np.sum(U, axis=1) == 0.0)))

        bars_g = np.tile(np.arange(8), (nd, 1))
        X_sb = np.column_stack([Q.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        X_sb27 = np.column_stack([Q27.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        gbu = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(X_sb, U.ravel())
        gbd = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(X_sb, dr.ravel())
        riv3["single_bar_gbdt"][s] = float(np.sum(np.clip(gbu.predict(X_sb27), 0, None) * gbd.predict(X_sb27) / 1e4) * (trading_days_2027 / nd))

        Ql1 = np.hstack([np.zeros((nd, 1)), Q[:, :-1]])
        Q27l1 = np.hstack([np.zeros((nd, 1)), Q27[:, :-1]])
        Xl1 = np.column_stack([Q.ravel(), Ql1.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        Xl127 = np.column_stack([Q27.ravel(), Q27l1.ravel(), V.ravel(), vol.ravel(), bars_g.ravel()])
        gbu1 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1, U.ravel())
        gbd1 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1, dr.ravel())
        riv3["lag1_gbdt"][s] = float(np.sum(np.clip(gbu1.predict(Xl127), 0, None) * gbd1.predict(Xl127) / 1e4) * (trading_days_2027 / nd))

        _, U27_g = _replay_reservoir(Q27, V, rm2, kp2, rh2)
        riv3["one_fact_replay_mean_drift"][s] = float(np.sum(U27_g) * mdr / 1e4 * (trading_days_2027 / nd))
        riv3["over_zero_refill"][s] = _s3_cost(Q27, V, vol, rm2, kp2, 0.0, bd_pool_ols)

        # F3 held-out 2026 burst days & isolated-wave days
        rm24, kp24, rh24 = _fit_reservoir(Q[:500], V[:500], U[:500], "l2")
        bd24 = _fit_drift(vol[:500], U[:500], V[:500], dr[:500], "ols")
        gbu1_24 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1[:500 * 8], U[:500].ravel())
        gbd1_24 = HistGradientBoostingRegressor(max_depth=6, max_iter=200, random_state=42).fit(Xl1[:500 * 8], dr[:500].ravel())
        ur24 = float(np.sum(U[:500]) / np.sum(Q[:500]))
        mdr24 = float(np.mean(dr[:500][Q[:500] > 0]))
        mb24 = np.array([float(np.mean((U[:500, b] * dr[:500, b])[Q[:500, b] > 0])) for b in range(8)])
        burst26 = np.sum(Q[500:] > 0, axis=1) >= 4
        Qb, Vb, volb, Ub, drb = Q[500:][burst26], V[500:][burst26], vol[500:][burst26], U[500:][burst26], dr[500:][burst26]
        act_c = np.sum(Ub * drb / 1e4, axis=1)
        _, Upr = _replay_reservoir(Qb, Vb, rm24, kp24, rh24)
        pr_res = np.sum(Upr * (bd24[0] + bd24[1] * volb + bd24[2] * Upr / Vb) / 1e4, axis=1)
        ndb = Qb.shape[0]
        Qbl1 = np.hstack([np.zeros((ndb, 1)), Qb[:, :-1]])
        Xb = np.column_stack([Qb.ravel(), Qbl1.ravel(), Vb.ravel(), volb.ravel(), np.tile(np.arange(8), (ndb, 1)).ravel()])
        pr_gb1 = np.sum((np.clip(gbu1_24.predict(Xb), 0, None) * gbd1_24.predict(Xb) / 1e4).reshape(ndb, 8), axis=1)
        pr_st = np.sum(Qb, axis=1) * ur24 * mdr24 / 1e4
        pr_mb = np.sum((Qb > 0) * mb24[None, :], axis=1) / 1e4
        f3_sq_r += float(np.sum((act_c - pr_res) ** 2))
        f3_sq_g1 += float(np.sum((act_c - pr_gb1) ** 2))
        f3_sq_st += float(np.sum((act_c - pr_st) ** 2))
        f3_sq_mb += float(np.sum((act_c - pr_mb) ** 2))
        f3_n += ndb
        # 2026 isolated-wave days (no adjacent active bars)
        iso26 = ~np.any((Q[500:, :-1] > 0) & (Q[500:, 1:] > 0), axis=1)
        if np.any(iso26):
            Qi, Ui, dri = Q[500:][iso26], U[500:][iso26], dr[500:][iso26]
            iso_act_sum += float(np.sum(Ui * dri / 1e4))
            iso_mb_sum += float(np.sum((Qi > 0) * mb24[None, :] / 1e4))
            iso_n += int(np.sum(iso26))

    # ================= COMBINE & CARTESIAN SWEEP =================
    def _net(c1, c2, c3):
        return {s: float(c1[s] - c2[s] - c3[s] - active[s]["fee_m"]) for s in strategies}

    gold_net = _net(g1, g2, g3)
    ranking = sorted(strategies, key=lambda s: (-gold_net[s], s))
    g_top2 = tuple(sorted(ranking[:2]))
    g_res3 = ranking[2]
    g_elig = tuple(sorted(s for s in strategies if gold_net[s] >= hurdle))

    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    flips_t2, flips_r3, flips_el = 0, 0, 0
    min_gap23, min_gap34, min_h3, max_h4 = 1e9, 1e9, 1e9, -1e9
    net_min = {s: 1e9 for s in strategies}
    net_max = {s: -1e9 for s in strategies}
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        nm = _net(v1[k1], v2[k2], v3[k3])
        od = sorted(strategies, key=lambda s: (-nm[s], s))
        if tuple(sorted(od[:2])) != g_top2: flips_t2 += 1
        if od[2] != g_res3: flips_r3 += 1
        if tuple(sorted(s for s in strategies if nm[s] >= hurdle)) != g_elig: flips_el += 1
        min_gap23 = min(min_gap23, nm[od[1]] - nm[od[2]])
        min_gap34 = min(min_gap34, nm[od[2]] - nm[od[3]])
        min_h3 = min(min_h3, nm[g_res3] - hurdle)
        max_h4 = max(max_h4, nm[ranking[3]] - hurdle)
        for s in strategies:
            net_min[s] = min(net_min[s], nm[s])
            net_max[s] = max(net_max[s], nm[s])

    strat_summary = {}
    for rk, s in enumerate(ranking, 1):
        status = "Funded" if rk <= 2 else ("Reserve" if rk == 3 else "Rejected")
        alloc = sleeve_cap if rk <= 2 else 0.0
        s1_vals = [v1[k][s] for k in k1s]
        s2_vals = [v2[k][s] for k in k2s]
        s3_vals = [v3[k][s] for k in k3s]
        strat_summary[s] = {
            "rank": rk,
            "proposal_id": active[s]["proposal_id"],
            "funding_status": status,
            "allocated_capital_brl_m": alloc,
            "gross_alpha_brl_m": round(g1[s], 4),
            "adverse_selection_drag_brl_m": round(g2[s], 4),
            "unfilled_opportunity_drag_brl_m": round(g3[s], 4),
            "annual_platform_fee_brl_m": round(active[s]["fee_m"], 4),
            "net_return_2027_brl_m": round(gold_net[s], 4),
            "net_return_pct": round(gold_net[s] / sleeve_cap * 100.0, 4),
            "hurdle_margin_brl_m": round(gold_net[s] - hurdle, 4),
            "s1_band": [round(min(s1_vals), 4), round(max(s1_vals), 4)],
            "s2_band": [round(min(s2_vals), 4), round(max(s2_vals), 4)],
            "s3_band": [round(min(s3_vals), 4), round(max(s3_vals), 4)],
            "net_band": [round(net_min[s], 4), round(net_max[s], 4)],
            "ctmc": {k: round(float(v), 6) for k, v in s1_fits[s].items()},
            "reservoir": {k: round(float(v), 6) for k, v in s3_params[s].items()},
            "wave_2027": [round(float(x), 4) for x in waves[s]],
        }

    f3_rmse_res = math.sqrt(f3_sq_r / f3_n)
    f3_rmse_gb1 = math.sqrt(f3_sq_g1 / f3_n)
    f3_rmse_st = math.sqrt(f3_sq_st / f3_n)
    f3_rmse_mb = math.sqrt(f3_sq_mb / f3_n)

    return {
        "as_of": "2026-12-31",
        "budget_brl_m": budget,
        "sleeve_capital_brl_m": sleeve_cap,
        "hurdle_brl_m": hurdle,
        "hurdle_pct": round(hurdle / sleeve_cap * 100.0, 2),
        "trading_days_2027": trading_days_2027,
        "forward_di_curve_slope_bps": slope_2027,
        "implied_rv_20d_pct": rv_2027,
        "ranking": ranking,
        "funded_pair": ranking[:2],
        "reserve_strategy": ranking[2],
        "rejected_strategies": ranking[3:],
        "withdrawn_count": len(withdrawn),
        "strategies": strat_summary,
        "data_hygiene": {
            "raw_audits": raw_audit_rows, "clean_audits": len(seen_aid),
            "dup_audits": raw_audit_rows - len(seen_aid), "pct_unit_audits": pct_rows, "slash_audits": slash_audit,
            "raw_fills": raw_fills, "clean_fills": len(seen_fid),
            "dup_fills": raw_fills - len(seen_fid), "slash_fills": slash_fills,
            "btc_rows": len(btc_raw), "tickers": n_tk, "macro_months": n_mo,
            "raw_bars": raw_bars, "clean_bars": len(seen_bid),
            "dup_bars": raw_bars - len(seen_bid), "slash_bars": slash_bars,
        },
        "step1": {
            "golden": {s: round(g1[s], 4) for s in strategies},
            "variants": {k: {s: round(v1[k][s], 4) for s in strategies} for k in k1s},
            "shortcuts": {k: {s: round(riv1[k][s], 4) for s in strategies} for k in riv1},
            "f1": {
                "nll_per_obs_killed": round(nll_k26 / n_obs26, 4),
                "nll_per_obs_naive_ctmc": round(nll_n26 / n_obs26, 4),
                "delta_ll_2026": round(nll_n26 - nll_k26, 2),
                "n_obs_2026": int(n_obs26),
            },
        },
        "step2": {
            "golden": {s: round(g2[s], 4) for s in strategies},
            "variants": {k: {s: round(v2[k][s], 4) for s in strategies} for k in k2s},
            "shortcuts": {k: {s: round(riv2[k][s], 4) for s in strategies} for k in riv2},
            "coeffs": {
                "alphas": {s: round(float(b2_gold[strat_idx[s]]), 4) for s in strategies},
                "gamma_rv": round(float(b2_gold[6]), 4),
                "gamma_abs_slope": round(float(b2_gold[7]), 4),
                "beta_3way": round(float(b2_gold[8]), 4),
            },
            "main_only_coeffs": {
                "gamma_rv": round(float(b_main[6]), 4),
                "gamma_abs_slope": round(float(b_main[7]), 4),
            },
            "r2_main_only": round(r2_main, 4),
            "r2_full_3way": round(r2_full3, 4),
            "btc_break": {
                "corr_2023_vs_2026": round(btc_corr_23_26, 4),
                "corr_h2_2025_vs_2026": round(btc_corr_h2_25_26, 4),
                "oos26_rmse_23_25_mean": round(btc_oos_rmse_23_25, 4),
                "oos26_rmse_h2_25_mean": round(btc_oos_rmse_h2_25, 4),
                "oos26_rmse_ratio": round(btc_oos_rmse_23_25 / max(btc_oos_rmse_h2_25, 1e-9), 1),
            },
            "marginal_corrs": {k: round(v, 4) for k, v in marg_corrs.items()},
            "f2": {
                "rmse_3way_bps": round(f2_rmse_3w, 4),
                "rmse_main_bps": round(f2_rmse_mn, 4),
                "ratio": round(f2_rmse_mn / max(f2_rmse_3w, 1e-6), 2),
                "abs_slope_threshold_bps": 60,
            },
        },
        "step3": {
            "golden": {s: round(g3[s], 4) for s in strategies},
            "variants": {k: {s: round(v3[k][s], 4) for s in strategies} for k in k3s},
            "shortcuts": {k: {s: round(riv3[k][s], 4) for s in strategies} for k in riv3},
            "drift_coeffs": {
                "d0": round(float(bd_pool_ols[0]), 4),
                "d1_vol": round(float(bd_pool_ols[1]), 4),
                "d2_u_over_v": round(float(bd_pool_ols[2]), 4),
            },
            "f3": {
                "rmse_replay_brl_m": round(f3_rmse_res, 5),
                "rmse_lag1_gbdt_brl_m": round(f3_rmse_gb1, 5),
                "rmse_static_brl_m": round(f3_rmse_st, 5),
                "rmse_marg_bar_brl_m": round(f3_rmse_mb, 5),
                "ratio_vs_lag1_gbdt": round(f3_rmse_gb1 / max(f3_rmse_res, 1e-9), 2),
                "ratio_vs_static": round(f3_rmse_st / max(f3_rmse_res, 1e-9), 2),
                "ratio_vs_marg_bar": round(f3_rmse_mb / max(f3_rmse_res, 1e-9), 1),
                "iso_overstatement_ratio": round(iso_mb_sum / max(iso_act_sum, 1e-9), 1),
                "faria_iso_zero_sessions": int(faria_iso_zero_n),
                "n_burst_days_2026": int(f3_n),
            },
        },
        "cartesian": {
            "total": len(k1s) * len(k2s) * len(k3s),
            "flips_top2": flips_t2,
            "flips_res3": flips_r3,
            "flips_elig": flips_el,
            "min_gap_23_brl_m": round(min_gap23, 4),
            "min_gap_34_brl_m": round(min_gap34, 4),
            "min_hurdle_3_brl_m": round(min_h3, 4),
            "max_hurdle_4_brl_m": round(max_h4, 4),
        },
        "combined_routes": {
            "reflex_net": {s: round(v, 4) for s, v in _net(riv1["row_mean"], riv2["main_ols_no_btc"], riv3["static_rate_x_mean_drift"]).items()},
            "rigorous_ml_net": {s: round(v, 4) for s, v in _net(riv1["naive_ctmc_no_gamma"], riv2["gbdt_raw_btc"], riv3["lag1_gbdt"]).items()},
            "drop_s1_only_net": {s: round(v, 4) for s, v in _net(riv1["row_mean"], g2, g3).items()},
            "drop_s2_only_net": {s: round(v, 4) for s, v in _net(g1, riv2["main_ols_no_btc"], g3).items()},
            "drop_s3_only_net": {s: round(v, 4) for s, v in _net(g1, g2, riv3["static_rate_x_mean_drift"]).items()},
            "s1_naive_ctmc_only_net": {s: round(v, 4) for s, v in _net(riv1["naive_ctmc_no_gamma"], g2, g3).items()},
            "s2_stock_fe_only_net": {s: round(v, 4) for s, v in _net(g1, riv2["stock_fe_2026_no_btc"], g3).items()},
            "s2_gbdt_raw_only_net": {s: round(v, 4) for s, v in _net(g1, riv2["gbdt_raw_btc"], g3).items()},
            "s3_lag1_gbdt_only_net": {s: round(v, 4) for s, v in _net(g1, g2, riv3["lag1_gbdt"]).items()},
            "s3_marg_bar_only_net": {s: round(v, 4) for s, v in _net(g1, g2, riv3["sched_bar_marginal_avg"]).items()},
        },
    }


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = run_analysis(tdir)
    print("RANKING:", res["ranking"])
    print("CARTESIAN:", res["cartesian"])
    for s in res["ranking"]:
        st = res["strategies"][s]
        print(f"  #{st['rank']} {s:24s} {st['funding_status']:8s} Gross={st['gross_alpha_brl_m']:6.2f} Adv={st['adverse_selection_drag_brl_m']:6.2f} Unf={st['unfilled_opportunity_drag_brl_m']:6.2f} Fee={st['annual_platform_fee_brl_m']:4.2f} Net={st['net_return_2027_brl_m']:6.2f}")
