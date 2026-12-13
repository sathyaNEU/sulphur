#!/usr/bin/env python3
"""
task22/generator/analysis.py
============================
Reads ONLY the conformed CSV files under task22/target/ (never imports world.py
or core.py simulations), runs all four independent golden estimators, the
7-per-step defensible variant battery (2,401 Cartesian combinations), all wrong
routes (raw, rigorous, one_fact, over, cutoff), closed-archive falsification
diagnostics F1 to F4, and +/-20% forcing perturbations.

Writes:
  - task22/generator/figures.json
  - task22/generator/effort.json
"""
import csv
import datetime as dt
import json
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

DISTRICTS = ["Aveiro", "Braga", "Coimbra", "Evora", "Leiria", "Setubal"]
D_IDX = {d: i for i, d in enumerate(DISTRICTS)}
YEARS_5 = [2022, 2023, 2024, 2025, 2026]


def _canon_district(s):
    c = s.strip().title()
    if c not in D_IDX:
        raise ValueError(f"Unknown district: {s!r}")
    return c


def _parse_date_iso(s):
    s = s.strip()
    if "/" in s:
        if " " in s:
            dpart, tpart = s.split(" ", 1)
            dd, mm, yyyy = dpart.split("/")
            return f"{yyyy}-{mm}-{dd} {tpart}"
        dd, mm, yyyy = s.split("/")
        return f"{yyyy}-{mm}-{dd}"
    return s


def _conform_csv(path, id_col=None, status_col=None, dist_col=None, date_col=None):
    raw_n = 0
    seen = set()
    dups = 0
    diag = 0
    out = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            raw_n += 1
            if id_col:
                rid = r[id_col].strip()
                if rid in seen:
                    dups += 1
                    continue
                seen.add(rid)
            if status_col:
                st = r[status_col].strip().upper()
                if st != "ACTIVE":
                    diag += 1
                    continue
            if dist_col:
                r[dist_col] = _canon_district(r[dist_col])
            if date_col:
                r[date_col] = _parse_date_iso(r[date_col])
            out.append(r)
    counts = {"raw": raw_n, "unique": raw_n - dups, "active": len(out), "dups": dups, "diag": diag}
    return out, counts


def _softplus(x, beta=3.0):
    bx = beta * x
    return np.where(bx > 30.0, x, np.log1p(np.exp(np.clip(bx, -50.0, 30.0))) / beta)


def _sum_maps(*maps):
    return {d: float(sum(m[d] for m in maps)) for d in DISTRICTS}


def _winner(m):
    return max(DISTRICTS, key=lambda d: m[d])


def _lead(m, win="Coimbra"):
    return float(m[win] - max(m[d] for d in DISTRICTS if d != win))


def run_all(target_dir=TARGET_DIR):
    conformance = {}

    # ------------------------------------------------------------------
    # 0. Operating plan 2028
    # ------------------------------------------------------------------
    op_rows, conformance["operating_plan_2028.csv"] = _conform_csv(
        os.path.join(target_dir, "operating_plan_2028.csv"), dist_col="district"
    )
    plan = {}
    for r in op_rows:
        d = r["district"]
        plan[d] = {
            "scale_60kv": float(r["scale_60kv"]),
            "scale_mv": float(r["scale_mv"]),
            "scale_dist": float(r["scale_dist"]),
            "served_pods_2028": int(r["served_pods_2028"]),
            "line_km_60kv": float(r["line_km_60kv"]),
            "substations_60_15": int(r["substations_60_15"]),
            "mv_feeders_active": int(r["mv_feeders_active"]),
            "dist_circuits_total": int(r["dist_circuits_total"]),
        }

    # ------------------------------------------------------------------
    # 1. Step 1 (E1): Tie-transformer emergency transfer overload EUE
    # ------------------------------------------------------------------
    bay_rows, conformance["bay_thermal_register.csv"] = _conform_csv(
        os.path.join(target_dir, "bay_thermal_register.csv"), id_col="bay_id", dist_col="district"
    )
    bk_rows, conformance["bay_occupant_bookings_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "bay_occupant_bookings_2022_2026.csv"),
        id_col="booking_id", status_col="record_status", dist_col="district", date_col="period_date",
    )
    bm_rows, conformance["substation_busbar_metering_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "substation_busbar_metering_2022_2026.csv"),
        id_col="meter_id", status_col="record_status", dist_col="district", date_col="period_date",
    )
    ce_rows, conformance["tie_contingency_events_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "tie_contingency_events_2022_2026.csv"),
        id_col="event_id", status_col="record_status", dist_col="district", date_col="period_date",
    )
    p28_rows, conformance["planned_bay_bookings_2028.csv"] = _conform_csv(
        os.path.join(target_dir, "planned_bay_bookings_2028.csv"), id_col="plan_row_id", dist_col="district"
    )

    # Index substations, bays, occupants, periods cleanly per district
    subs_by_d = {d: sorted({r["substation_id"] for r in bay_rows if r["district"] == d}) for d in DISTRICTS}
    bays_by_d = {d: sorted([r["bay_id"] for r in bay_rows if r["district"] == d]) for d in DISTRICTS}
    occs_by_d = {d: sorted({r["occupant_id"] for r in bk_rows if r["district"] == d}) for d in DISTRICTS}
    periods = sorted({r["period_date"] for r in bm_rows})
    p_idx = {p: i for i, p in enumerate(periods)}
    n_weeks = len(periods)
    n_sub_per_d = len(subs_by_d[DISTRICTS[0]])
    n_bays_d = len(bays_by_d[DISTRICTS[0]])
    n_occ_per_d = len(occs_by_d[DISTRICTS[0]])

    bay_info = {}
    for r in bay_rows:
        d = r["district"]
        bay_info[r["bay_id"]] = {
            "district": d,
            "di": D_IDX[d],
            "bi": bays_by_d[d].index(r["bay_id"]),
            "si": subs_by_d[d].index(r["substation_id"]),
            "rating": float(r["thermal_rating_mw"]),
            "lam": float(r["expected_2028_n1_events"]),
        }

    occ_idx_map = {(d, o): oi for d in DISTRICTS for oi, o in enumerate(occs_by_d[d])}
    sub_idx_map = {(d, s): si for d in DISTRICTS for si, s in enumerate(subs_by_d[d])}

    X_sub = np.zeros((len(DISTRICTS), n_sub_per_d, n_weeks, n_occ_per_d))
    bay_period_occ = {}  # (bay_id, t) -> vec(n_occ_per_d)
    for r in bk_rows:
        d = r["district"]
        di = D_IDX[d]
        si = sub_idx_map[(d, r["substation_id"])]
        t = p_idx[r["period_date"]]
        oi = occ_idx_map[(d, r["occupant_id"])]
        mw = float(r["booked_mw"])
        X_sub[di, si, t, oi] += mw
        key = (r["bay_id"], t)
        if key not in bay_period_occ:
            bay_period_occ[key] = np.zeros(n_occ_per_d)
        bay_period_occ[key][oi] += mw

    bus_mw = np.zeros((len(DISTRICTS), n_sub_per_d, n_weeks))
    bus_temp = np.zeros((len(DISTRICTS), n_sub_per_d, n_weeks))
    bus_ind = np.zeros((len(DISTRICTS), n_sub_per_d, n_weeks))
    kw_converted = 0
    for r in bm_rows:
        d = r["district"]
        di = D_IDX[d]
        si = sub_idx_map[(d, r["substation_id"])]
        t = p_idx[r["period_date"]]
        val = float(r["metered_busbar_value"])
        unit = r["power_unit"].strip().upper()
        if unit == "KW":
            val /= 1000.0
            kw_converted += 1
        elif unit != "MW":
            raise ValueError(f"Unexpected unit {unit!r}")
        bus_mw[di, si, t] = val
        bus_temp[di, si, t] = float(r["outdoor_temp_c"])
        bus_ind[di, si, t] = float(r["industrial_activity_idx"])
    conformance["substation_busbar_metering_2022_2026.csv"]["kw_converted"] = kw_converted

    ev_dist, ev_year, ev_bay, ev_rating, ev_booked, ev_surge, ev_dur, ev_eue, ev_occ_vec = [], [], [], [], [], [], [], [], []
    for r in ce_rows:
        b = bay_info[r["bay_id"]]
        t = p_idx[r["period_date"]]
        ovec = bay_period_occ[(r["bay_id"], t)]
        ev_dist.append(b["di"])
        ev_year.append(int(r["period_date"][:4]))
        ev_bay.append(b["bi"])
        ev_rating.append(b["rating"])
        ev_booked.append(float(ovec.sum()))
        ev_surge.append(float(r["surge_mw"]))
        ev_dur.append(float(r["duration_hr"]))
        ev_eue.append(float(r["unserved_mwh"]))
        ev_occ_vec.append(ovec)

    ev_dist = np.array(ev_dist)
    ev_year = np.array(ev_year)
    ev_bay = np.array(ev_bay)
    ev_rating = np.array(ev_rating)
    ev_booked = np.array(ev_booked)
    ev_surge = np.array(ev_surge)
    ev_dur = np.array(ev_dur)
    ev_eue = np.array(ev_eue)
    ev_occ_vec = np.array(ev_occ_vec)

    plan_28_X = np.zeros((len(DISTRICTS), n_bays_d, 12, n_occ_per_d))
    for r in p28_rows:
        b = bay_info[r["bay_id"]]
        m = int(r["plan_month"].split("-")[1]) - 1
        oi = occ_idx_map[(b["district"], r["occupant_id"])]
        plan_28_X[b["di"], b["bi"], m, oi] += float(r["planned_booked_mw"])

    rating = np.zeros((len(DISTRICTS), n_bays_d))
    lam_bay = np.zeros((len(DISTRICTS), n_bays_d))
    for b in bay_info.values():
        rating[b["di"], b["bi"]] = b["rating"]
        lam_bay[b["di"], b["bi"]] = b["lam"]

    def fit_phi_fe(ridge=0.0, huber=False, start_week=0, use_temp_quad=False):
        phi_hat = np.zeros((len(DISTRICTS), n_occ_per_d))
        for di in range(len(DISTRICTS)):
            Xs = X_sub[di, :, start_week:, :]
            Ts = bus_temp[di, :, start_week:]
            Is = bus_ind[di, :, start_week:]
            Ys = bus_mw[di, :, start_week:]
            X_dm = (Xs - Xs.mean(axis=1, keepdims=True)).reshape(-1, n_occ_per_d)
            y_dm = (Ys - Ys.mean(axis=1, keepdims=True)).reshape(-1)
            t1 = np.abs(Ts - 18.0)
            t1_dm = (t1 - t1.mean(axis=1, keepdims=True)).reshape(-1, 1)
            i1_dm = (Is - Is.mean(axis=1, keepdims=True)).reshape(-1, 1)
            if use_temp_quad:
                t2 = (Ts - 18.0) ** 2
                t2_dm = (t2 - t2.mean(axis=1, keepdims=True)).reshape(-1, 1)
                Z = np.hstack([X_dm, t1_dm, t2_dm, i1_dm])
            else:
                Z = np.hstack([X_dm, t1_dm, i1_dm])
            if not huber:
                P = np.eye(Z.shape[1]) * ridge
                P[n_occ_per_d:, n_occ_per_d:] = 0.0
                beta = np.linalg.solve(Z.T @ Z + P, Z.T @ y_dm)
            else:
                beta = np.linalg.lstsq(Z, y_dm, rcond=None)[0]
                for _ in range(15):
                    res_h = y_dm - Z @ beta
                    mad = np.median(np.abs(res_h)) * 1.4826 + 1e-6
                    c = 1.345 * mad
                    w = np.where(np.abs(res_h) <= c, 1.0, c / np.abs(res_h))
                    Zw = Z * w[:, None]
                    beta = np.linalg.solve(Zw.T @ Z + 1e-6 * np.eye(Z.shape[1]), Zw.T @ y_dm)
            phi_hat[di] = np.clip(beta[:n_occ_per_d], 0.0, 1.0)
        return phi_hat

    def eval_e1(phi_est, emp_s=None, emp_d=None):
        s_arr = ev_surge if emp_s is None else emp_s
        d_arr = ev_dur if emp_d is None else emp_d
        out = {}
        for di, d in enumerate(DISTRICTS):
            tot = 0.0
            for bi in range(n_bays_d):
                R_b = rating[di, bi]
                l_b = lam_bay[di, bi]
                for m in range(12):
                    L = float(plan_28_X[di, bi, m] @ phi_est[di])
                    tot += (l_b / 12.0) * float(np.mean(np.maximum(0.0, L + s_arr - R_b) * d_arr))
            out[d] = tot
        return out

    phi_ols = fit_phi_fe(ridge=0.0)
    phi_ridge = fit_phi_fe(ridge=15.0)
    phi_huber = fit_phi_fe(huber=True)
    phi_recent = fit_phi_fe(start_week=26)
    phi_quad = fit_phi_fe(use_temp_quad=True)

    phi_joint = np.zeros_like(phi_ols)
    for di in range(len(DISTRICTS)):
        mask = (ev_dist == di)
        X_ev, R_ev, S_ev, D_ev, Y_ev = ev_occ_vec[mask], ev_rating[mask], ev_surge[mask], ev_dur[mask], ev_eue[mask]
        p0 = phi_ols[di].copy()
        def _obj(p):
            p_c = np.clip(p, 0.0, 1.0)
            pred = np.maximum(0.0, X_ev @ p_c + S_ev - R_ev) * D_ev
            return float(np.mean((pred - Y_ev) ** 2)) + 25.0 * float(np.sum((p_c - p0) ** 2))
        res_j = minimize(_obj, p0, method="L-BFGS-B", bounds=[(0.0, 1.0)] * n_occ_per_d)
        phi_joint[di] = res_j.x

    s_mean, s_var = float(np.mean(ev_surge)), float(np.var(ev_surge))
    d_mean, d_var = float(np.mean(ev_dur)), float(np.var(ev_dur))
    rng_p = np.random.default_rng(22111 + 188)
    S_param = rng_p.gamma(s_mean**2 / s_var, s_var / s_mean, size=15000)
    D_param = rng_p.gamma(d_mean**2 / d_var, d_var / d_mean, size=15000)

    e1_gold = eval_e1(phi_ols)
    e1_var_names = [
        "FE-OLS + empirical surge replay (golden)",
        "FE-Ridge (lambda=15)",
        "FE-Huber IRLS",
        "FE-OLS 2023-2026 recent window",
        "FE-OLS quadratic temperature",
        "Joint Busbar + Contingency WLS",
        "FE-OLS + parametric Gamma surge replay",
    ]
    e1_vars = [
        e1_gold,
        eval_e1(phi_ridge),
        eval_e1(phi_huber),
        eval_e1(phi_recent),
        eval_e1(phi_quad),
        eval_e1(phi_joint),
        eval_e1(phi_ols, emp_s=S_param, emp_d=D_param),
    ]

    # Step 1 wrong routes
    e1_raw = {}
    for di, d in enumerate(DISTRICTS):
        m_d = (ev_dist == di)
        hist_ann_eue = float(np.sum(ev_eue[m_d]) / 5.0)
        hist_bk_eue = float(np.sum(np.maximum(0.0, ev_booked[m_d] + ev_surge[m_d] - ev_rating[m_d]) * ev_dur[m_d]) / 5.0)
        p28_bk_eue = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                bk = float(plan_28_X[di, bi, m].sum())
                p28_bk_eue += (l_b / 12.0) * float(np.mean(np.maximum(0.0, bk + ev_surge - R_b) * ev_dur))
        e1_raw[d] = hist_ann_eue * (p28_bk_eue / max(hist_bk_eue, 1e-6))

    u_hist = ev_booked / ev_rating
    m_hist = np.maximum(0.0, ev_booked + ev_surge - ev_rating) * ev_dur
    e1_rig = {}
    for di, d in enumerate(DISTRICTS):
        m_d = (ev_dist == di)
        X_r = np.column_stack([np.ones(m_d.sum()), m_hist[m_d], m_hist[m_d] * u_hist[m_d], ev_booked[m_d] * ev_dur[m_d]])
        b_r = np.linalg.lstsq(X_r, ev_eue[m_d], rcond=None)[0]
        tot = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                bk = float(plan_28_X[di, bi, m].sum())
                u28 = bk / R_b
                ov_mwh = np.maximum(0.0, bk + ev_surge - R_b) * ev_dur
                pred_ev = np.maximum(0.0, b_r[0] + b_r[1] * ov_mwh + b_r[2] * ov_mwh * u28 + b_r[3] * bk * ev_dur)
                tot += (l_b / 12.0) * float(np.mean(pred_ev))
        e1_rig[d] = tot

    phi_pool = np.zeros_like(phi_ols)
    for di in range(len(DISTRICTS)):
        tot_bk = X_sub[di].sum(axis=2)
        b_dm = (tot_bk - tot_bk.mean(axis=1, keepdims=True)).reshape(-1, 1)
        t_dm = (np.abs(bus_temp[di] - 18.0) - np.abs(bus_temp[di] - 18.0).mean(axis=1, keepdims=True)).reshape(-1, 1)
        i_dm = (bus_ind[di] - bus_ind[di].mean(axis=1, keepdims=True)).reshape(-1, 1)
        y_dm = (bus_mw[di] - bus_mw[di].mean(axis=1, keepdims=True)).reshape(-1)
        Z_p = np.hstack([b_dm, t_dm, i_dm])
        phi_pool[di, :] = float(np.clip(np.linalg.lstsq(Z_p, y_dm, rcond=None)[0][0], 0.0, 1.0))
    e1_1f = eval_e1(phi_pool)
    e1_over = eval_e1(np.clip(phi_ols * 0.15, 0.0, 1.0))
    e1_cut = {}
    for di, d in enumerate(DISTRICTS):
        tot = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                bk = float(plan_28_X[di, bi, m].sum())
                L = bk if (bk / R_b >= 0.85) else 0.0
                tot += (l_b / 12.0) * float(np.mean(np.maximum(0.0, L + ev_surge - R_b) * ev_dur))
        e1_cut[d] = tot

    # Falsification F1 & 2026 OOT contingency RMSE
    m26 = (ev_year == 2026) & (ev_booked / ev_rating >= 0.72) & (ev_booked / ev_rating <= 0.95)
    idx26 = np.where(m26)[0]
    live_hat_26 = np.array([float(ev_occ_vec[i] @ phi_ols[ev_dist[i]]) for i in idx26])
    y26 = ev_eue[idx26]
    q75, q25 = np.quantile(live_hat_26, 0.75), np.quantile(live_hat_26, 0.25)
    hi_m, lo_m = (live_hat_26 >= q75), (live_hat_26 <= q25)
    pred_gold_26 = np.maximum(0.0, live_hat_26 + ev_surge[idx26] - ev_rating[idx26]) * ev_dur[idx26]
    pred_raw_26 = np.maximum(0.0, ev_booked[idx26] + ev_surge[idx26] - ev_rating[idx26]) * ev_dur[idx26]
    pred_1f_26 = np.array([
        max(0.0, float(ev_occ_vec[i] @ phi_pool[ev_dist[i]]) + ev_surge[i] - ev_rating[i]) * ev_dur[i]
        for i in idx26
    ])
    pred_rig_26 = np.zeros(len(idx26))
    for k_pos, i in enumerate(idx26):
        di = ev_dist[i]
        m_tr = (ev_dist == di) & (ev_year < 2026)
        X_r = np.column_stack([np.ones(m_tr.sum()), m_hist[m_tr], m_hist[m_tr] * u_hist[m_tr], ev_booked[m_tr] * ev_dur[m_tr]])
        b_r = np.linalg.lstsq(X_r, ev_eue[m_tr], rcond=None)[0]
        pred_rig_26[k_pos] = max(0.0, b_r[0] + b_r[1] * m_hist[i] + b_r[2] * m_hist[i] * u_hist[i] + b_r[3] * ev_booked[i] * ev_dur[i])

    # Strict 2022-2025 busbar-trained phi_ols for true OOT 2026 contingency validation
    phi_ols_22_25 = np.zeros((len(DISTRICTS), n_occ_per_d))
    tr_wk_mask = np.array([int(p[:4]) < 2026 for p in periods])
    for di in range(len(DISTRICTS)):
        Xs = X_sub[di][:, tr_wk_mask, :]
        Ts = bus_temp[di][:, tr_wk_mask]
        Is = bus_ind[di][:, tr_wk_mask]
        Ys = bus_mw[di][:, tr_wk_mask]
        X_dm = (Xs - Xs.mean(axis=1, keepdims=True)).reshape(-1, n_occ_per_d)
        y_dm = (Ys - Ys.mean(axis=1, keepdims=True)).reshape(-1)
        t1 = np.abs(Ts - 18.0)
        t1_dm = (t1 - t1.mean(axis=1, keepdims=True)).reshape(-1, 1)
        i1_dm = (Is - Is.mean(axis=1, keepdims=True)).reshape(-1, 1)
        Z_tr = np.hstack([X_dm, t1_dm, i1_dm])
        beta_tr = np.linalg.lstsq(Z_tr, y_dm, rcond=None)[0]
        phi_ols_22_25[di] = np.clip(beta_tr[:n_occ_per_d], 0.0, 1.0)

    live_hat_26_oot = np.array([float(ev_occ_vec[i] @ phi_ols_22_25[ev_dist[i]]) for i in idx26])
    pred_gold_26_oot = np.maximum(0.0, live_hat_26_oot + ev_surge[idx26] - ev_rating[idx26]) * ev_dur[idx26]

    # Network-wide vs district-specific surge-duration pool homogeneity & 2026 OOT test (Directive Sec 5)
    s_groups = [ev_surge[ev_dist == di] for di in range(len(DISTRICTS))]
    d_groups = [ev_dur[ev_dist == di] for di in range(len(DISTRICTS))]
    anova_surge_p = float(stats.f_oneway(*s_groups).pvalue)
    anova_dur_p = float(stats.f_oneway(*d_groups).pvalue)
    kw_surge_p = float(stats.kruskal(*s_groups).pvalue)
    kw_dur_p = float(stats.kruskal(*d_groups).pvalue)
    min_ks_p = float(min(
        min(stats.ks_2samp(ev_surge[ev_dist == di], ev_surge[ev_dist != di]).pvalue for di in range(len(DISTRICTS))),
        min(stats.ks_2samp(ev_dur[ev_dist == di], ev_dur[ev_dist != di]).pvalue for di in range(len(DISTRICTS))),
    ))
    e1_dist_pool = {}
    for di, d in enumerate(DISTRICTS):
        md = (ev_dist == di)
        sd_arr, dd_arr = ev_surge[md], ev_dur[md]
        tot = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                L = float(plan_28_X[di, bi, m] @ phi_ols[di])
                tot += (l_b / 12.0) * float(np.mean(np.maximum(0.0, L + sd_arr - R_b) * dd_arr))
        e1_dist_pool[d] = tot

    # Coimbra sampling SE under network pool vs district pool (analytic across empirical pool)
    def _coimbra_pool_se(s_pool, d_pool):
        di = D_IDX["Coimbra"]
        per_ev = np.zeros(len(s_pool))
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                L = float(plan_28_X[di, bi, m] @ phi_ols[di])
                per_ev += (l_b / 12.0) * np.maximum(0.0, L + s_pool - R_b) * d_pool
        return float(np.std(per_ev, ddof=1) / math.sqrt(len(s_pool)))

    se_coimbra_net = _coimbra_pool_se(ev_surge, ev_dur)
    se_coimbra_dist = _coimbra_pool_se(ev_surge[ev_dist == D_IDX["Coimbra"]], ev_dur[ev_dist == D_IDX["Coimbra"]])

    # 2026 OOT district-total EUE RMSE: 2022-2025 network pool vs district pool
    m_tr_ev = (ev_year < 2026)
    m_te_ev = (ev_year == 2026)
    s_tr_net, d_tr_net = ev_surge[m_tr_ev], ev_dur[m_tr_ev]
    err_net_26, err_dist_26 = [], []
    for di in range(len(DISTRICTS)):
        m_te_d = m_te_ev & (ev_dist == di)
        obs_tot_26 = float(np.sum(ev_eue[m_te_d]))
        m_tr_d = m_tr_ev & (ev_dist == di)
        s_tr_d, d_tr_d = ev_surge[m_tr_d], ev_dur[m_tr_d]
        pred_n, pred_d = 0.0, 0.0
        for idx_i in np.where(m_te_d)[0]:
            lv = float(ev_occ_vec[idx_i] @ phi_ols_22_25[di])
            rb = float(ev_rating[idx_i])
            pred_n += float(np.mean(np.maximum(0.0, lv + s_tr_net - rb) * d_tr_net))
            pred_d += float(np.mean(np.maximum(0.0, lv + s_tr_d - rb) * d_tr_d))
        err_net_26.append(pred_n - obs_tot_26)
        err_dist_26.append(pred_d - obs_tot_26)
    oot26_rmse_net_pool = float(np.sqrt(np.mean(np.square(err_net_26))))
    oot26_rmse_dist_pool = float(np.sqrt(np.mean(np.square(err_dist_26))))

    f1 = {
        "obs": float(y26[hi_m].mean() - y26[lo_m].mean()),
        "golden": float(pred_gold_26[hi_m].mean() - pred_gold_26[lo_m].mean()),
        "raw": float(pred_raw_26[hi_m].mean() - pred_raw_26[lo_m].mean()),
        "rigorous": float(pred_rig_26[hi_m].mean() - pred_rig_26[lo_m].mean()),
        "one_fact": float(pred_1f_26[hi_m].mean() - pred_1f_26[lo_m].mean()),
        "oot_rmse_golden": float(np.sqrt(np.mean((pred_gold_26 - y26) ** 2))),
        "strict_oot_rmse_golden": float(np.sqrt(np.mean((pred_gold_26_oot - y26) ** 2))),
        "strict_oot_gap_golden": float(pred_gold_26_oot[hi_m].mean() - pred_gold_26_oot[lo_m].mean()),
        "oot_rmse_rigorous": float(np.sqrt(np.mean((pred_rig_26 - y26) ** 2))),
        "oot_rmse_raw": float(np.sqrt(np.mean((pred_raw_26 - y26) ** 2))),
        "n_2026_band": int(len(idx26)),
        "n_active_contingencies": int(len(ev_eue)),
        "anova_surge_p": anova_surge_p,
        "anova_dur_p": anova_dur_p,
        "kw_surge_p": kw_surge_p,
        "kw_dur_p": kw_dur_p,
        "min_ks_p": min_ks_p,
        "se_coimbra_net_pool": se_coimbra_net,
        "se_coimbra_dist_pool": se_coimbra_dist,
        "oot26_rmse_net_pool": oot26_rmse_net_pool,
        "oot26_rmse_dist_pool": oot26_rmse_dist_pool,
    }

    # 2028 district planned booked vs live utilization diagnostics
    e1_diag = {}
    for di, d in enumerate(DISTRICTS):
        bk_28 = float(plan_28_X[di].sum(axis=2).mean())
        rt_28 = float(rating[di].mean())
        lv_28 = float((plan_28_X[di] @ phi_ols[di]).mean())
        e1_diag[d] = {
            "mean_rating_mw": rt_28,
            "mean_2028_booked_mw": bk_28,
            "mean_2028_booked_util_pct": 100.0 * bk_28 / rt_28,
            "mean_2028_live_mw": lv_28,
            "mean_2028_live_util_pct": 100.0 * lv_28 / rt_28,
            "effective_live_share_pct": 100.0 * lv_28 / bk_28,
        }

    # ------------------------------------------------------------------
    # 2. Step 2 (E2): 60 kV sub-transmission originated cascade EUE
    # ------------------------------------------------------------------
    cor_rows, conformance["subtransmission_corridors.csv"] = _conform_csv(
        os.path.join(target_dir, "subtransmission_corridors.csv"), id_col="corridor_id"
    )
    o60_rows, conformance["subtransmission_outage_log_2024_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "subtransmission_outage_log_2024_2026.csv"),
        id_col="disturbance_id", status_col="record_status", dist_col="recorded_district", date_col="event_hour_ts",
    )

    upstream_of = {d: [] for d in DISTRICTS}
    for r in cor_rows:
        upstream_of[_canon_district(r["downstream_district"])].append(_canon_district(r["upstream_district"]))

    # Fast stream-read grid_bus_voltage_hourly_2024_2026.csv (2024-01-01..2026-12-31, 1,096 days = 26,304 hours)
    t0_dt = dt.datetime(2024, 1, 1, 0, 0)
    n_years_s2 = 3
    n_hours = 24 * 1096
    V = np.zeros((len(DISTRICTS), n_hours), dtype=np.float64)
    v_seen = set()
    v_raw = 0
    v_dups = 0
    v_diag = 0
    v_active = 0
    with open(os.path.join(target_dir, "grid_bus_voltage_hourly_2024_2026.csv"), "r", encoding="utf-8", newline="") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        for row in rd:
            v_raw += 1
            tid = row[0].strip()
            if tid in v_seen:
                v_dups += 1
                continue
            v_seen.add(tid)
            if row[4].strip().upper() != "ACTIVE":
                v_diag += 1
                continue
            v_active += 1
            di = D_IDX[_canon_district(row[1])]
            ts = _parse_date_iso(row[2])
            yr = int(ts[0:4]); mo = int(ts[5:7]); dy = int(ts[8:10]); hr = int(ts[11:13])
            h_idx = int((dt.datetime(yr, mo, dy, hr) - t0_dt).total_seconds() // 3600)
            V[di, h_idx] = float(row[3])
    conformance["grid_bus_voltage_hourly_2024_2026.csv"] = {
        "raw": v_raw, "unique": v_raw - v_dups, "active": v_active, "dups": v_dups, "diag": v_diag,
    }

    cust_outages = []
    backup_alarms = []
    for r in o60_rows:
        ts = r["event_hour_ts"]
        yr = int(ts[0:4]); mo = int(ts[5:7]); dy = int(ts[8:10]); hr = int(ts[11:13])
        t_ev = int((dt.datetime(yr, mo, dy, hr) - t0_dt).total_seconds() // 3600)
        cat = r["trip_category"].strip().upper()
        if cat == "CUSTOMER_OUTAGE":
            cust_outages.append({
                "id": r["disturbance_id"],
                "t": t_ev,
                "recorded": r["recorded_district"],
                "mwh": float(r["customer_mwh_lost"]),
            })
        else:
            backup_alarms.append({"t": t_ev, "district": r["recorded_district"]})

    def strip_and_std(strip_mode="median", scale_mode="mad"):
        if strip_mode == "median":
            cm = np.median(V, axis=0)
            R = V - cm[None, :]
        elif strip_mode == "mean":
            cm = np.mean(V, axis=0)
            R = V - cm[None, :]
        elif strip_mode == "trimmed":
            V_s = np.sort(V, axis=0)
            cm = np.mean(V_s[1:-1, :], axis=0)
            R = V - cm[None, :]
        elif strip_mode == "loo":
            tot_v = np.sum(V, axis=0)
            R = V - (tot_v[None, :] - V) / (len(DISTRICTS) - 1.0)
        elif strip_mode == "pca1":
            Vc = V - V.mean(axis=1, keepdims=True)
            cov = (Vc @ Vc.T) / n_hours
            _, eigvecs = np.linalg.eigh(cov)
            w1 = eigvecs[:, -1]
            if w1.sum() < 0:
                w1 = -w1
            f1_ts = w1 @ Vc
            loads = (Vc @ f1_ts) / (f1_ts @ f1_ts)
            R = Vc - np.outer(loads, f1_ts)
        else:
            raise ValueError(strip_mode)

        if scale_mode == "mad":
            sig = np.median(np.abs(R - np.median(R, axis=1, keepdims=True)), axis=1) * 1.4826
        elif scale_mode == "iqr":
            sig = (np.percentile(R, 75, axis=1) - np.percentile(R, 25, axis=1)) / 1.34898
        elif scale_mode == "quiet_sd":
            med = np.median(R, axis=1, keepdims=True)
            mad = np.median(np.abs(R - med), axis=1, keepdims=True) * 1.4826
            sig = np.array([np.std(R[i, np.abs(R[i] - med[i, 0]) < 3.5 * mad[i, 0]]) for i in range(len(DISTRICTS))])
        else:
            raise ValueError(scale_mode)
        return R / sig[:, None], R, sig

    def run_s2(strip_mode="median", scale_mode="mad", lag_lo=2, lag_hi=4, z_thresh=-3.6, soft=False):
        Z, _, _ = strip_and_std(strip_mode, scale_mode)
        totals = {d: 0.0 for d in DISTRICTS}
        attr_counts = {}
        for ep in cust_outages:
            t = ep["t"]
            rec = ep["recorded"]
            cands = upstream_of[rec]
            if not cands:
                totals[rec] += ep["mwh"]
                continue
            scores = {u: float(np.min(Z[D_IDX[u], t - lag_hi: t - lag_lo + 1])) for u in cands}
            best_u = min(scores, key=scores.get)
            best_z = scores[best_u]
            if not soft:
                origin = best_u if best_z < z_thresh else rec
                totals[origin] += ep["mwh"]
                if origin != rec:
                    attr_counts[(origin, rec)] = attr_counts.get((origin, rec), 0) + 1
            else:
                lp_null = -0.5 * ((best_z - (-1.0)) / 0.90) ** 2 + math.log(0.65)
                lp_alt = -0.5 * ((best_z - (-7.0)) / 1.50) ** 2 + math.log(0.35)
                mx = max(lp_null, lp_alt)
                p_up = math.exp(lp_alt - mx) / (math.exp(lp_alt - mx) + math.exp(lp_null - mx))
                totals[best_u] += ep["mwh"] * p_up
                totals[rec] += ep["mwh"] * (1.0 - p_up)
        scaled = {d: (totals[d] / n_years_s2) * plan[d]["scale_60kv"] for d in DISTRICTS}
        return scaled, totals, attr_counts

    Z_med, _, sig_med = strip_and_std("median", "mad")
    common_sd_pct = float(np.std(np.median(V, axis=0)))
    e2_gold, e2_gold_3yr, e2_attr_counts = run_s2("median", "mad", 2, 4, -3.6, soft=False)
    e2_var_names = [
        "Median strip + MAD scale + lag [2,4] z<-3.6 (golden)",
        "Mean strip + quiet-SD + lag [2,4] z<-3.5",
        "Trimmed-mean strip + IQR + lag [2,5] z<-3.5",
        "Leave-one-out strip + MAD + lag [2,4] z<-3.5",
        "PCA-1 strip + quiet-SD + lag [2,4] z<-3.5",
        "Median strip + MAD + soft Gaussian Bayes",
        "Trimmed-mean strip + MAD + lag [2,4] z<-3.8",
    ]
    e2_vars = [
        e2_gold,
        run_s2("mean", "quiet_sd", 2, 4, -3.5, soft=False)[0],
        run_s2("trimmed", "iqr", 2, 5, -3.5, soft=False)[0],
        run_s2("loo", "mad", 2, 4, -3.5, soft=False)[0],
        run_s2("pca1", "quiet_sd", 2, 4, -3.5, soft=False)[0],
        run_s2("median", "mad", 2, 4, -3.6, soft=True)[0],
        run_s2("trimmed", "mad", 2, 4, -3.8, soft=False)[0],
    ]

    # Step 2 wrong routes
    raw2_tot = {d: 0.0 for d in DISTRICTS}
    for ep in cust_outages:
        raw2_tot[ep["recorded"]] += ep["mwh"]
    e2_raw = {d: (raw2_tot[d] / n_years_s2) * plan[d]["scale_60kv"] for d in DISTRICTS}

    # Rigorous: timestamp clustering of backup relay alarms within [t-6, t-1]
    alarm_by_d = {d: np.array(sorted([a["t"] for a in backup_alarms if a["district"] == d]), dtype=int) for d in DISTRICTS}
    rig2_tot = {d: 0.0 for d in DISTRICTS}
    n_rig_braga = 0
    for ep in cust_outages:
        t = ep["t"]
        rec = ep["recorded"]
        found_up = None
        for u in upstream_of[rec]:
            at = alarm_by_d[u]
            if len(at) and np.any((at >= t - 6) & (at < t)):
                found_up = u
                break
        if found_up is not None:
            rig2_tot[found_up] += ep["mwh"]
            if rec == "Braga" and found_up == "Coimbra":
                n_rig_braga += 1
        else:
            rig2_tot[rec] += ep["mwh"]
    e2_rig = {d: (rig2_tot[d] / n_years_s2) * plan[d]["scale_60kv"] for d in DISTRICTS}

    # one_fact: unstripped raw bus voltage dip
    of2_tot = {d: 0.0 for d in DISTRICTS}
    n_1f_braga = 0
    for ep in cust_outages:
        t = ep["t"]
        rec = ep["recorded"]
        cands = upstream_of[rec]
        if cands:
            best_u = min(cands, key=lambda u: float(np.min(V[D_IDX[u], t - 4: t - 1])))
            best_v = float(np.min(V[D_IDX[best_u], t - 4: t - 1]))
            if best_v < -5.2 and best_v < float(np.min(V[D_IDX[rec], t - 4: t - 1])) - 1.8:
                of2_tot[best_u] += ep["mwh"]
                if rec == "Braga" and best_u == "Coimbra":
                    n_1f_braga += 1
                continue
        of2_tot[rec] += ep["mwh"]
    e2_1f = {d: (of2_tot[d] / n_years_s2) * plan[d]["scale_60kv"] for d in DISTRICTS}

    over2_tot = {d: 0.0 for d in DISTRICTS}
    for ep in cust_outages:
        t = ep["t"]
        rec = ep["recorded"]
        cands = upstream_of[rec]
        if cands:
            best_u = min(cands, key=lambda u: float(np.min(Z_med[D_IDX[u], t - 6: t])))
            if float(np.min(Z_med[D_IDX[best_u], t - 6: t])) < -0.5:
                c2 = upstream_of[best_u]
                if c2:
                    u2 = min(c2, key=lambda u: float(np.min(Z_med[D_IDX[u], t - 8: t - 1])))
                    if float(np.min(Z_med[D_IDX[u2], t - 8: t - 1])) < -0.5:
                        over2_tot[u2] += ep["mwh"]
                        continue
                over2_tot[best_u] += ep["mwh"]
                continue
        over2_tot[rec] += ep["mwh"]
    e2_over = {d: (over2_tot[d] / n_years_s2) * plan[d]["scale_60kv"] for d in DISTRICTS}

    cut2_tot = {d: 0.0 for d in DISTRICTS}
    for ep in cust_outages:
        t = ep["t"]
        rec = ep["recorded"]
        cands = upstream_of[rec]
        if cands:
            best_u = min(cands, key=lambda u: float(np.min(V[D_IDX[u], t - 4: t - 1])))
            if float(np.min(V[D_IDX[best_u], t - 4: t - 1])) < -4.0:
                cut2_tot[best_u] += ep["mwh"]
                continue
        cut2_tot[rec] += ep["mwh"]
    e2_cut = {d: (cut2_tot[d] / n_years_s2) * plan[d]["scale_60kv"] for d in DISTRICTS}

    # Falsification F2
    br_ts = np.array([ep["t"] for ep in cust_outages if ep["recorded"] == "Braga"])
    ci = D_IDX["Coimbra"]
    f2_obs = float(np.mean(-Z_med[ci, br_ts - 3] - (-Z_med[ci, br_ts + 3])))
    attr_ts = np.array([
        ep["t"] for ep in cust_outages
        if ep["recorded"] == "Braga" and float(np.min(Z_med[ci, ep["t"] - 4: ep["t"] - 1])) < -3.6
    ])
    mean_sig_t3 = float(np.mean(-Z_med[ci, attr_ts - 3])) if len(attr_ts) else 0.0
    f2 = {
        "obs": f2_obs,
        "golden": float((len(attr_ts) / len(br_ts)) * mean_sig_t3),
        "raw": 0.0,
        "rigorous": float((n_rig_braga / len(br_ts)) * mean_sig_t3),
        "one_fact": float((n_1f_braga / len(br_ts)) * mean_sig_t3),
        "n_braga_outages": int(len(br_ts)),
        "n_coimbra_precursors_on_braga": int(len(attr_ts)),
    }

    # ------------------------------------------------------------------
    # 3. Step 3 (E3): 15 kV MV feeder gross interrupted demand EUE
    # ------------------------------------------------------------------
    mv_rows, conformance["mv_feeder_outage_reclose_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "mv_feeder_outage_reclose_2022_2026.csv"),
        id_col="outage_id", status_col="record_status", dist_col="district", date_col="outage_start_ts",
    )
    dg_rows, conformance["grid_export_dg_registry_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "grid_export_dg_registry_2022_2026.csv"), dist_col="district"
    )

    exp_reg = {(r["district"], int(r["year"])): float(r["registered_export_mw_per_kwm2"]) for r in dg_rows}

    records_s3 = {}
    for d in DISTRICTS:
        sub_r = [r for r in mv_rows if r["district"] == d]
        records_s3[d] = (
            np.array([int(r["outage_start_ts"][:4]) for r in sub_r], dtype=int),
            np.array([float(r["duration_hr"]) for r in sub_r]),
            np.array([float(r["outdoor_temp_c"]) for r in sub_r]),
            np.array([float(r["ghi_kwm2"]) for r in sub_r]),
            np.array([float(r["pre_trip_net_mw"]) for r in sub_r]),
            np.array([float(r["reclose_2min_mw"]) for r in sub_r]),
            np.array([float(r["scada_net_mwh"]) for r in sub_r]),
        )

    all_yr = np.concatenate([records_s3[d][0] for d in DISTRICTS])
    all_dur = np.concatenate([records_s3[d][1] for d in DISTRICTS])
    all_temp = np.concatenate([records_s3[d][2] for d in DISTRICTS])
    all_ghi = np.concatenate([records_s3[d][3] for d in DISTRICTS])
    all_net = np.concatenate([records_s3[d][4] for d in DISTRICTS])
    all_rec = np.concatenate([records_s3[d][5] for d in DISTRICTS])

    night = (all_ghi == 0.0)
    r_night = all_rec[night] / all_net[night]
    d_night = all_dur[night]
    t_night = np.abs(all_temp[night] - 18.0)

    def fit_clpu_nls(mask=None):
        rn = r_night if mask is None else r_night[mask]
        dn = d_night if mask is None else d_night[mask]
        tn = t_night if mask is None else t_night[mask]
        def _loss(p):
            c0, tau, ct = p
            pred = 1.0 + c0 * (1.0 - np.exp(-dn / max(tau, 0.1))) * (1.0 + ct * tn)
            return float(np.mean((np.log(rn) - np.log(np.maximum(pred, 0.5))) ** 2))
        res = minimize(_loss, [0.40, 1.4, 0.05], method="L-BFGS-B", bounds=[(0.05, 1.5), (0.2, 8.0), (0.0, 0.3)])
        c0, tau, ct = [float(x) for x in res.x]
        return (lambda dur, temp: 1.0 + c0 * (1.0 - np.exp(-dur / tau)) * (1.0 + ct * np.abs(temp - 18.0))), (c0, tau, ct)

    def fit_clpu_poly():
        X = np.column_stack([
            np.ones(len(d_night)), d_night, d_night**2, np.log1p(d_night),
            t_night, d_night * t_night, np.log1p(d_night) * t_night,
        ])
        b = np.linalg.lstsq(X, np.log(r_night), rcond=None)[0]
        smear = float(np.mean(np.exp(np.log(r_night) - X @ b)))
        def fn(dur, temp):
            dt_v = np.abs(temp - 18.0)
            Xp = np.column_stack([np.ones(len(dur)), dur, dur**2, np.log1p(dur), dt_v, dur * dt_v, np.log1p(dur) * dt_v])
            return np.exp(Xp @ b) * smear
        return fn

    def fit_clpu_huber():
        def _loss(p):
            c0, tau, ct = p
            pred = 1.0 + c0 * (1.0 - np.exp(-d_night / max(tau, 0.1))) * (1.0 + ct * t_night)
            r = np.log(r_night) - np.log(np.maximum(pred, 0.5))
            dh = 0.04
            return float(np.mean(np.where(np.abs(r) <= dh, 0.5 * r**2, dh * (np.abs(r) - 0.5 * dh))))
        res = minimize(_loss, [0.40, 1.4, 0.05], method="L-BFGS-B", bounds=[(0.05, 1.5), (0.2, 8.0), (0.0, 0.3)])
        c0, tau, ct = [float(x) for x in res.x]
        return lambda dur, temp: 1.0 + c0 * (1.0 - np.exp(-dur / tau)) * (1.0 + ct * np.abs(temp - 18.0))

    clpu_nls, (c0_hat, tau_hat, ct_hat) = fit_clpu_nls()
    clpu_poly = fit_clpu_poly()
    clpu_huber = fit_clpu_huber()

    # 2022-2025 -> 2026 OOT nighttime CLPU check
    yr_night = all_yr[night]
    clpu_tr, _ = fit_clpu_nls(mask=(yr_night < 2026))
    m_te_n = (yr_night == 2026)
    pred_n26 = clpu_tr(d_night[m_te_n], all_temp[night][m_te_n])
    oot_clpu_rmse = float(np.sqrt(np.mean((pred_n26 - r_night[m_te_n]) ** 2)))

    def eval_e3(clpu_fn, theta_mode="year_ols"):
        out = {}
        theta_table = {d: {} for d in DISTRICTS}
        for d in DISTRICTS:
            yr_a, dur_a, temp_a, ghi_a, net_a, rec_a, _ = records_s3[d]
            clpu_hat = clpu_fn(dur_a, temp_a)
            implied_btm = rec_a / clpu_hat - net_a
            if theta_mode == "direct_deconv":
                gross_hat = rec_a / clpu_hat
                for y in YEARS_5:
                    m_dy = (yr_a == y) & (ghi_a > 0)
                    theta_table[d][y] = max(0.0, float(np.sum(implied_btm[m_dy] * ghi_a[m_dy]) / np.sum(ghi_a[m_dy]**2)))
            else:
                gross_hat = net_a.copy()
                for y in YEARS_5:
                    m_dy = (yr_a == y) & (ghi_a > 0)
                    g = ghi_a[m_dy]
                    ib = implied_btm[m_dy]
                    if theta_mode == "year_ols":
                        th = max(0.0, float(np.sum(ib * g) / np.sum(g**2)))
                    elif theta_mode == "year_ratio":
                        th = max(0.0, float(np.sum(ib) / np.sum(g)))
                    elif theta_mode == "year_huber":
                        th = max(0.0, float(np.sum(ib * g) / np.sum(g**2)))
                        for _ in range(10):
                            r = ib - th * g
                            mad = np.median(np.abs(r)) * 1.4826 + 1e-6
                            w = np.where(np.abs(r) <= 1.345 * mad, 1.0, 1.345 * mad / np.abs(r))
                            th = max(0.0, float(np.sum(w * ib * g) / np.sum(w * g**2)))
                    elif theta_mode == "trend_ols":
                        m_all = (ghi_a > 0)
                        X_t = np.column_stack([ghi_a[m_all], ghi_a[m_all] * (yr_a[m_all] - 2022)])
                        bt = np.linalg.lstsq(X_t, implied_btm[m_all], rcond=None)[0]
                        th = max(0.0, float(bt[0] + bt[1] * (y - 2022)))
                    else:
                        raise ValueError(theta_mode)
                    gross_hat[m_dy] = net_a[m_dy] + th * g
                    theta_table[d][y] = th
            out[d] = float(np.sum(gross_hat * dur_a) / 5.0) * plan[d]["scale_mv"]
        return out, theta_table

    e3_gold, theta_gold = eval_e3(clpu_nls, "year_ols")
    e3_var_names = [
        "NLS CLPU + year-OLS BTM (golden)",
        "Log-poly CLPU + year-OLS BTM",
        "Huber CLPU + year-Huber BTM",
        "NLS CLPU + year ratio-of-means BTM",
        "NLS CLPU + 2022-2026 linear-trend BTM",
        "NLS CLPU + direct row rec/CLPU deconvolution",
        "Log-poly CLPU + direct row rec/CLPU deconvolution",
    ]
    e3_vars = [
        e3_gold,
        eval_e3(clpu_poly, "year_ols")[0],
        eval_e3(clpu_huber, "year_huber")[0],
        eval_e3(clpu_nls, "year_ratio")[0],
        eval_e3(clpu_nls, "trend_ols")[0],
        eval_e3(clpu_nls, "direct_deconv")[0],
        eval_e3(clpu_poly, "direct_deconv")[0],
    ]

    e3_raw, e3_rig, e3_1f, e3_over, e3_cut = {}, {}, {}, {}, {}
    e3_mean_clpu = {}
    for d in DISTRICTS:
        yr_a, dur_a, temp_a, ghi_a, net_a, rec_a, net_mwh_a = records_s3[d]
        e3_raw[d] = float(np.sum(net_mwh_a) / 5.0) * plan[d]["scale_mv"]
        exp_arr = np.array([exp_reg[(d, int(y))] for y in yr_a])
        e3_rig[d] = float(np.sum((net_a + exp_arr * ghi_a) * dur_a) / 5.0) * plan[d]["scale_mv"]
        e3_1f[d] = float(np.sum(rec_a * dur_a) / 5.0) * plan[d]["scale_mv"]
        e3_over[d] = float(np.sum(rec_a * (1.0 + 0.10 * dur_a) * dur_a) / 5.0) * plan[d]["scale_mv"]
        e3_cut[d] = float(np.sum(np.where(ghi_a > 0.45, rec_a, net_a) * dur_a) / 5.0) * plan[d]["scale_mv"]
        e3_mean_clpu[d] = float(np.mean(clpu_nls(dur_a, temp_a)))

    def _f3_obs(d):
        yr_a, dur_a, temp_a, ghi_a, net_a, rec_a, _ = records_s3[d]
        m = (yr_a == 2026) & (ghi_a > 0.4)
        ib = rec_a[m] / clpu_nls(dur_a[m], temp_a[m]) - net_a[m]
        return float(np.sum(ib) / np.sum(ghi_a[m])) * 1000.0

    def _f3_unstripped(d):
        yr_a, _, _, ghi_a, net_a, rec_a, _ = records_s3[d]
        m = (yr_a == 2026) & (ghi_a > 0.4)
        return float(np.sum(rec_a[m] - net_a[m]) / np.sum(ghi_a[m])) * 1000.0

    f3 = {
        "obs": _f3_obs("Coimbra") - _f3_obs("Evora"),
        "golden": float(theta_gold["Coimbra"][2026] - theta_gold["Evora"][2026]) * 1000.0,
        "raw": 0.0,
        "rigorous": float(exp_reg[("Coimbra", 2026)] - exp_reg[("Evora", 2026)]) * 1000.0,
        "one_fact": _f3_unstripped("Coimbra") - _f3_unstripped("Evora"),
        "clpu_c0": c0_hat, "clpu_tau": tau_hat, "clpu_ct": ct_hat,
        "oot_night_clpu_rmse": oot_clpu_rmse,
    }

    # ------------------------------------------------------------------
    # 4. Step 4 (E4): Post-automation distribution residual EUE
    # ------------------------------------------------------------------
    cp_rows, conformance["circuit_automation_panel_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "circuit_automation_panel_2022_2026.csv"),
        id_col="panel_id", status_col="record_status", dist_col="district",
    )
    sp_rows, conformance["segment_outage_panel_2022_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "segment_outage_panel_2022_2026.csv"),
        id_col="seg_row_id", status_col="record_status", dist_col="district",
    )

    # Aggregate segment baselines (pre 2022-2023 vs post 2024-2026 on PILOT_2024; 2022-2026 on ROLLOUT_2028)
    seg_acc = {}
    for r in sp_rows:
        sid = r["segment_id"]
        yr = int(r["year"])
        if sid not in seg_acc:
            seg_acc[sid] = {
                "d": r["district"], "cohort": r["rollout_cohort"],
                "mw": float(r["segment_load_mw"]), "pre_h": [], "post_h": [], "all_h": [],
            }
        h = float(r["segment_outage_hours"])
        seg_acc[sid]["all_h"].append(h)
        if yr <= 2023:
            seg_acc[sid]["pre_h"].append(h)
        else:
            seg_acc[sid]["post_h"].append(h)

    p_pre, p_post, p_mw, p_d = [], [], [], []
    r_pre, r_mw, r_d = [], [], []
    for sid in sorted(seg_acc.keys()):
        s = seg_acc[sid]
        di = D_IDX[s["d"]]
        if s["cohort"] == "PILOT_2024":
            p_pre.append(float(np.mean(s["pre_h"])))
            p_post.append(float(np.mean(s["post_h"])))
            p_mw.append(s["mw"])
            p_d.append(di)
        else:
            r_pre.append(float(np.mean(s["all_h"])))
            r_mw.append(s["mw"])
            r_d.append(di)
    p_pre = np.array(p_pre); p_post = np.array(p_post); p_mw = np.array(p_mw); p_d = np.array(p_d)
    r_pre = np.array(r_pre); r_mw = np.array(r_mw); r_d = np.array(r_d)

    # Circuit panel baselines
    circ_acc = {}
    for r in cp_rows:
        cid = r["circuit_id"]
        yr = int(r["year"])
        if cid not in circ_acc:
            circ_acc[cid] = {
                "d": r["district"], "cohort": r["rollout_cohort"],
                "mw": float(r["circuit_load_mw"]), "pre_mwh": [], "post_mwh": [], "all_mwh": [],
            }
        mwh = float(r["circuit_outage_mwh"])
        circ_acc[cid]["all_mwh"].append(mwh)
        if yr <= 2023:
            circ_acc[cid]["pre_mwh"].append(mwh)
        else:
            circ_acc[cid]["post_mwh"].append(mwh)

    pc_pre, pc_post, pc_mw, pc_d = [], [], [], []
    rc_pre, rc_mw, rc_d = [], [], []
    for cid in sorted(circ_acc.keys()):
        c = circ_acc[cid]
        di = D_IDX[c["d"]]
        if c["cohort"] == "PILOT_2024":
            pc_pre.append(float(np.mean(c["pre_mwh"])))
            pc_post.append(float(np.mean(c["post_mwh"])))
            pc_mw.append(c["mw"])
            pc_d.append(di)
        else:
            rc_pre.append(float(np.mean(c["all_mwh"])))
            rc_mw.append(c["mw"])
            rc_d.append(di)
    pc_pre = np.array(pc_pre); pc_post = np.array(pc_post); pc_mw = np.array(pc_mw); pc_d = np.array(pc_d)
    rc_pre = np.array(rc_pre); rc_mw = np.array(rc_mw); rc_d = np.array(rc_d)

    def agg_e4(pred_roll_h):
        out = {}
        for di, d in enumerate(DISTRICTS):
            p_sum = float(np.sum(p_mw[p_d == di] * p_post[p_d == di]))
            r_sum = float(np.sum(r_mw[r_d == di] * pred_roll_h[r_d == di]))
            out[d] = (p_sum + r_sum) * plan[d]["scale_dist"]
        return out

    def fit_hinge(huber=False, weighted=False):
        w = p_mw if weighted else np.ones_like(p_pre)
        def _loss(params):
            hf, al = params
            pred = p_pre - al * np.maximum(0.0, p_pre - hf)
            r = p_post - pred
            if huber:
                dh = 0.25
                return float(np.sum(w * np.where(np.abs(r) <= dh, 0.5 * r**2, dh * (np.abs(r) - 0.5 * dh))))
            return float(np.sum(w * r**2))
        res = minimize(_loss, [3.5, 0.80], method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-9, "maxiter": 2000})
        hf, al = float(res.x[0]), float(np.clip(res.x[1], 0.0, 1.0))
        return lambda h: np.maximum(0.2, h - al * np.maximum(0.0, h - hf)), (hf, al)

    def fit_softplus(beta_val=3.0):
        def _loss(params):
            hf, al = params
            pred = p_pre - al * _softplus(p_pre - hf, beta_val)
            return float(np.mean((p_post - pred) ** 2))
        res = minimize(_loss, [3.5, 0.80], method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-9, "maxiter": 2000})
        hf, al = float(res.x[0]), float(np.clip(res.x[1], 0.0, 1.0))
        return lambda h: np.maximum(0.2, h - al * _softplus(h - hf, beta_val)), (hf, al)

    def fit_spline():
        knots = [3.8, 4.4, 7.0]
        def basis(h):
            return np.column_stack([np.ones_like(h), h] + [np.maximum(0.0, h - k) for k in knots])
        b = np.linalg.lstsq(basis(p_pre), p_post, rcond=None)[0]
        return lambda h: np.maximum(0.2, basis(h) @ b)

    def fit_dist_alpha(hf_g):
        al_d = {}
        for di in range(len(DISTRICTS)):
            m = (p_d == di)
            ex = np.maximum(0.0, p_pre[m] - hf_g)
            drop = p_pre[m] - p_post[m]
            al_d[di] = float(np.clip(np.sum(ex * drop) / np.sum(ex**2), 0.0, 1.0))
        out = np.zeros_like(r_pre)
        for di in range(len(DISTRICTS)):
            m = (r_d == di)
            out[m] = np.maximum(0.2, r_pre[m] - al_d[di] * np.maximum(0.0, r_pre[m] - hf_g))
        return out

    fn_hinge, (hf_hat, al_hat) = fit_hinge(huber=False, weighted=False)
    fn_hinge_w, _ = fit_hinge(huber=False, weighted=True)
    fn_huber, _ = fit_hinge(huber=True, weighted=False)
    fn_sp3, _ = fit_softplus(3.0)
    fn_sp2, _ = fit_softplus(2.5)
    fn_sp_lin = fit_spline()

    e4_gold = agg_e4(fn_hinge(r_pre))
    e4_var_names = [
        "Piecewise hinge NLS (golden)",
        "Load-weighted hinge NLS",
        "Huber robust hinge NLS",
        "Smooth softplus (beta=3.0)",
        "Smooth softplus (beta=2.5)",
        "Piecewise-linear regression spline (knots 3.8/4.4/7.0)",
        "District-specific alpha with shared floor",
    ]
    e4_vars = [
        e4_gold,
        agg_e4(fn_hinge_w(r_pre)),
        agg_e4(fn_huber(r_pre)),
        agg_e4(fn_sp3(r_pre)),
        agg_e4(fn_sp2(r_pre)),
        agg_e4(fn_sp_lin(r_pre)),
        agg_e4(fit_dist_alpha(hf_hat)),
    ]

    circ_ratio = float(np.sum(pc_post) / np.sum(pc_pre))
    e4_raw = {
        d: (float(np.sum(pc_post[pc_d == di])) + float(np.sum(rc_pre[rc_d == di]) * circ_ratio)) * plan[d]["scale_dist"]
        for di, d in enumerate(DISTRICTS)
    }

    pc_hr_pre = pc_pre / pc_mw
    pc_hr_post = pc_post / pc_mw
    def _loss_c(params):
        hf, al = params
        return float(np.mean((pc_hr_post - (pc_hr_pre - al * np.maximum(0.0, pc_hr_pre - hf))) ** 2))
    res_c = minimize(_loss_c, [2.5, 0.65], method="Nelder-Mead")
    hf_c, al_c = float(res_c.x[0]), float(np.clip(res_c.x[1], 0.0, 1.0))
    rc_hr_pre = rc_pre / rc_mw
    rc_hr_pred = np.maximum(0.2, rc_hr_pre - al_c * np.maximum(0.0, rc_hr_pre - hf_c))
    e4_rig = {
        d: (float(np.sum(pc_post[pc_d == di])) + float(np.sum(rc_mw[rc_d == di] * rc_hr_pred[rc_d == di]))) * plan[d]["scale_dist"]
        for di, d in enumerate(DISTRICTS)
    }

    seg_ratio = float(np.sum(p_post * p_mw) / np.sum(p_pre * p_mw))
    e4_1f = agg_e4(r_pre * seg_ratio)
    e4_over = agg_e4(np.maximum(0.2, r_pre - 0.90 * np.maximum(0.0, r_pre - 8.2)))
    e4_cut = {
        d: (
            float(np.sum(pc_post[pc_d == di]))
            + float(np.sum(np.where(rc_hr_pre[rc_d == di] > 5.0, rc_pre[rc_d == di] * 0.40, rc_pre[rc_d == di])))
        ) * plan[d]["scale_dist"]
        for di, d in enumerate(DISTRICTS)
    }

    m_hi = (p_pre > 8.0)
    m_lo = (p_pre >= 2.0) & (p_pre <= 4.0)
    pct_obs_hi = float(1.0 - np.sum(p_post[m_hi]) / np.sum(p_pre[m_hi])) * 100.0
    pct_obs_lo = float(1.0 - np.sum(p_post[m_lo]) / np.sum(p_pre[m_lo])) * 100.0
    p_gold_pred = fn_hinge(p_pre)
    f4_gold_val = (
        (1.0 - float(np.sum(p_gold_pred[m_hi]) / np.sum(p_pre[m_hi])))
        - (1.0 - float(np.sum(p_gold_pred[m_lo]) / np.sum(p_pre[m_lo])))
    ) * 100.0
    f4_rig_hi = float(1.0 - np.sum(np.maximum(0.2, p_pre[m_hi] - al_c * np.maximum(0.0, p_pre[m_hi] - hf_c))) / np.sum(p_pre[m_hi])) * 100.0
    f4_rig_lo = float(1.0 - np.sum(np.maximum(0.2, p_pre[m_lo] - al_c * np.maximum(0.0, p_pre[m_lo] - hf_c))) / np.sum(p_pre[m_lo])) * 100.0
    seg_r2 = float(1.0 - np.sum((p_post - p_gold_pred) ** 2) / np.sum((p_post - np.mean(p_post)) ** 2))
    seg_rmse = float(np.sqrt(np.mean((p_post - p_gold_pred) ** 2)))
    flat_rmse = float(np.sqrt(np.mean((p_post - p_pre * seg_ratio) ** 2)))

    f4 = {
        "obs": pct_obs_hi - pct_obs_lo,
        "golden": f4_gold_val,
        "raw": 0.0,
        "rigorous": f4_rig_hi - f4_rig_lo,
        "one_fact": 0.0,
        "h_floor_hat": hf_hat,
        "alpha_hat": al_hat,
        "alpha_hat_pct": al_hat * 100.0,
        "circuit_hf_hat": hf_c,
        "circuit_alpha_hat": al_c,
        "pilot_flat_ratio_pct": (1.0 - circ_ratio) * 100.0,
        "seg_hinge_r2": seg_r2,
        "seg_hinge_rmse": seg_rmse,
        "seg_flat_rmse": flat_rmse,
        "coimbra_circ_hr": float(np.mean(rc_hr_pre[rc_d == D_IDX["Coimbra"]])),
        "setubal_circ_hr": float(np.mean(rc_hr_pre[rc_d == D_IDX["Setubal"]])),
    }

    # Distractor row counts (for conformance/documentation only; never used in estimation)
    _, conformance["substation_vegetation_contracts_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "substation_vegetation_contracts_2026.csv")
    )
    _, conformance["regional_fleet_fuel_log_2026.csv"] = _conform_csv(
        os.path.join(target_dir, "regional_fleet_fuel_log_2026.csv")
    )

    # ------------------------------------------------------------------
    # 5. Combine, bands, Cartesian battery, falsification, forcing, factorial
    # ------------------------------------------------------------------
    gold_tot = _sum_maps(e1_gold, e2_gold, e3_gold, e4_gold)
    raw_tot = _sum_maps(e1_raw, e2_raw, e3_raw, e4_raw)
    rig_tot = _sum_maps(e1_rig, e2_rig, e3_rig, e4_rig)
    over_tot = _sum_maps(e1_over, e2_over, e3_over, e4_over)
    cut_tot = _sum_maps(e1_cut, e2_cut, e3_cut, e4_cut)

    ranked_districts = sorted(DISTRICTS, key=lambda d: -gold_tot[d])
    winner = ranked_districts[0]
    runner_up = ranked_districts[1]
    winner_lead = gold_tot[winner] - gold_tot[runner_up]

    def _step_bands(g_map, v_list):
        bands = {}
        spreads = {}
        for d in DISTRICTS:
            vals = [v[d] for v in v_list] + [g_map[d]]
            lo_v, hi_v = min(vals), max(vals)
            half = max(0.03 * abs(g_map[d]), max(g_map[d] - lo_v, hi_v - g_map[d]) * 1.25)
            bands[d] = [round(g_map[d] - half, 4), round(g_map[d] + half, 4)]
            spreads[d] = round(hi_v - lo_v, 4)
        return bands, spreads

    e1_bands, e1_spreads = _step_bands(e1_gold, e1_vars)
    e2_bands, e2_spreads = _step_bands(e2_gold, e2_vars)
    e3_bands, e3_spreads = _step_bands(e3_gold, e3_vars)
    e4_bands, e4_spreads = _step_bands(e4_gold, e4_vars)

    # Full 7^4 = 2,401 Cartesian combinations
    cart_flips = 0
    min_cart_lead = 1e9
    max_cart_lead = -1e9
    for v1 in e1_vars:
        for v2 in e2_vars:
            for v3 in e3_vars:
                for v4 in e4_vars:
                    tv = _sum_maps(v1, v2, v3, v4)
                    if _winner(tv) != winner:
                        cart_flips += 1
                    ld = _lead(tv, winner)
                    if ld < min_cart_lead:
                        min_cart_lead = ld
                    if ld > max_cart_lead:
                        max_cart_lead = ld

    # 16 representative family combos for forcing block
    fam_combos = [
        (0, 0, 0, 0, "Golden baseline (OLS-FE / Median-MAD / NLS-OLS / Hinge)"),
        (1, 0, 0, 0, "S1 FE-Ridge (lambda=15)"),
        (2, 0, 0, 0, "S1 FE-Huber IRLS"),
        (3, 0, 0, 0, "S1 FE-OLS 2023-2026 recent window"),
        (4, 1, 0, 0, "S1 quad-temp + S2 Mean/quiet-SD"),
        (5, 2, 0, 0, "S1 Joint WLS + S2 Trimmed/IQR lag 5"),
        (6, 3, 1, 0, "S1 Param Gamma + S2 LOO/MAD + S3 Log-poly CLPU"),
        (0, 4, 2, 1, "S2 PCA-1/quiet-SD + S3 Huber + S4 Weighted hinge"),
        (1, 5, 3, 2, "S1 Ridge + S2 Soft Bayes + S3 Ratio BTM + S4 Huber hinge"),
        (2, 6, 4, 3, "S1 Huber + S2 z<-3.8 + S3 Trend BTM + S4 Softplus 3.0"),
        (3, 1, 5, 4, "S1 Recent + S2 Mean + S3 Direct deconv + S4 Softplus 2.5"),
        (4, 2, 6, 5, "S1 Quad + S2 Trimmed + S3 Poly direct + S4 Reg spline"),
        (5, 3, 1, 6, "S1 Joint + S2 LOO + S3 Poly + S4 District alpha"),
        (6, 4, 2, 1, "S1 Gamma + S2 PCA-1 + S3 Huber + S4 Weighted hinge"),
        (1, 5, 4, 3, "S1 Ridge + S2 Soft Bayes + S3 Trend + S4 Softplus 3.0"),
        (2, 6, 5, 6, "S1 Huber + S2 z<-3.8 + S3 Direct + S4 District alpha"),
    ]
    golden_family = []
    for i1, i2, i3, i4, nm in fam_combos:
        tv = _sum_maps(e1_vars[i1], e2_vars[i2], e3_vars[i3], e4_vars[i4])
        golden_family.append({
            "name": nm,
            "answer": _winner(tv),
            "coimbra_tot_mwh": round(tv["Coimbra"], 2),
            "coimbra_lead_mwh": round(_lead(tv, "Coimbra"), 2),
        })

    # Composite falsification error
    def _comp_err(key):
        return float(
            abs(f1[key] - f1["obs"]) / max(abs(f1["obs"]), 0.5)
            + abs(f2[key] - f2["obs"]) / max(abs(f2["obs"]), 0.5)
            + abs(f3[key] - f3["obs"]) / max(abs(f3["obs"]), 50.0)
            + abs(f4[key] - f4["obs"]) / max(abs(f4["obs"]), 5.0)
        )

    comp_err = {k: round(_comp_err(k), 4) for k in ("golden", "raw", "rigorous", "one_fact")}

    # Single-drop and fix-alone factorial routes (rigorous is the reflex route!)
    drop_s1 = _sum_maps(e1_rig, e2_gold, e3_gold, e4_gold)
    drop_s2 = _sum_maps(e1_gold, e2_rig, e3_gold, e4_gold)
    drop_s3 = _sum_maps(e1_gold, e2_gold, e3_rig, e4_gold)
    drop_s4 = _sum_maps(e1_gold, e2_gold, e3_gold, e4_rig)

    drop_s1_raw = _sum_maps(e1_raw, e2_gold, e3_gold, e4_gold)
    drop_s2_raw = _sum_maps(e1_gold, e2_raw, e3_gold, e4_gold)
    drop_s3_raw = _sum_maps(e1_gold, e2_gold, e3_raw, e4_gold)
    drop_s4_raw = _sum_maps(e1_gold, e2_gold, e3_gold, e4_raw)

    alone_s1 = _sum_maps(e1_gold, e2_rig, e3_rig, e4_rig)
    alone_s2 = _sum_maps(e1_rig, e2_gold, e3_rig, e4_rig)
    alone_s3 = _sum_maps(e1_rig, e2_rig, e3_gold, e4_rig)
    alone_s4 = _sum_maps(e1_rig, e2_rig, e3_rig, e4_gold)

    # +/-20% forcing perturbations
    perturbations = []
    for label, g_m, h_m in [
        ("Step 1 busbar FE adjustment", e1_gold, e1_raw),
        ("Step 2 cascade attribution adjustment", e2_gold, e2_raw),
        ("Step 3 CLPU/BTM adjustment", e3_gold, e3_raw),
        ("Step 4 segment headroom adjustment", e4_gold, e4_raw),
    ]:
        for pct, mult in [("-20%", 0.80), ("+20%", 1.20)]:
            pert = {d: gold_tot[d] + (mult - 1.0) * (g_m[d] - h_m[d]) for d in DISTRICTS}
            perturbations.append({
                "input": f"{label} {pct}",
                "answer": _winner(pert),
                "coimbra_lead_mwh": round(_lead(pert, "Coimbra"), 2),
            })

    # Active-row conformance summary for R1 (exact match dict)
    r1_active_counts = {
        fname: conformance[fname]["active"]
        for fname in sorted(conformance.keys())
        if fname not in ("substation_vegetation_contracts_2026.csv", "regional_fleet_fuel_log_2026.csv")
    }
    r1_raw_counts = {
        fname: conformance[fname]["raw"]
        for fname in sorted(conformance.keys())
        if fname not in ("substation_vegetation_contracts_2026.csv", "regional_fleet_fuel_log_2026.csv")
    }

    # Build figures.json (every number emitted in submission.md must sit here!)
    figures = {
        "as_of": "2027-05-14",
        "planning_year": 2028,
        "grant_winner": winner,
        "runner_up": runner_up,
        "winner_total_mwh": round(gold_tot[winner], 4),
        "runner_up_total_mwh": round(gold_tot[runner_up], 4),
        "winner_lead_mwh": round(winner_lead, 4),
        "ranked_districts": ranked_districts,
        "e1_by_district": {d: round(e1_gold[d], 4) for d in DISTRICTS},
        "e2_by_district": {d: round(e2_gold[d], 4) for d in DISTRICTS},
        "e3_by_district": {d: round(e3_gold[d], 4) for d in DISTRICTS},
        "e4_by_district": {d: round(e4_gold[d], 4) for d in DISTRICTS},
        "e_tot_by_district": {d: round(gold_tot[d], 4) for d in DISTRICTS},
        "e1_bands": e1_bands,
        "e2_bands": e2_bands,
        "e3_bands": e3_bands,
        "e4_bands": e4_bands,
        "e1_spreads": e1_spreads,
        "e2_spreads": e2_spreads,
        "e3_spreads": e3_spreads,
        "e4_spreads": e4_spreads,
        "e1_variants": {nm: {d: round(v[d], 4) for d in DISTRICTS} for nm, v in zip(e1_var_names, e1_vars)},
        "e2_variants": {nm: {d: round(v[d], 4) for d in DISTRICTS} for nm, v in zip(e2_var_names, e2_vars)},
        "e3_variants": {nm: {d: round(v[d], 4) for d in DISTRICTS} for nm, v in zip(e3_var_names, e3_vars)},
        "e4_variants": {nm: {d: round(v[d], 4) for d in DISTRICTS} for nm, v in zip(e4_var_names, e4_vars)},
        "wrong_routes": {
            "raw": {
                "winner": _winner(raw_tot),
                "e1": {d: round(e1_raw[d], 4) for d in DISTRICTS},
                "e2": {d: round(e2_raw[d], 4) for d in DISTRICTS},
                "e3": {d: round(e3_raw[d], 4) for d in DISTRICTS},
                "e4": {d: round(e4_raw[d], 4) for d in DISTRICTS},
                "tot": {d: round(raw_tot[d], 4) for d in DISTRICTS},
            },
            "rigorous": {
                "winner": _winner(rig_tot),
                "e1": {d: round(e1_rig[d], 4) for d in DISTRICTS},
                "e2": {d: round(e2_rig[d], 4) for d in DISTRICTS},
                "e3": {d: round(e3_rig[d], 4) for d in DISTRICTS},
                "e4": {d: round(e4_rig[d], 4) for d in DISTRICTS},
                "tot": {d: round(rig_tot[d], 4) for d in DISTRICTS},
            },
            "one_fact": {
                "e1": {d: round(e1_1f[d], 4) for d in DISTRICTS},
                "e2": {d: round(e2_1f[d], 4) for d in DISTRICTS},
                "e3": {d: round(e3_1f[d], 4) for d in DISTRICTS},
                "e4": {d: round(e4_1f[d], 4) for d in DISTRICTS},
            },
            "over": {
                "winner": _winner(over_tot),
                "tot": {d: round(over_tot[d], 4) for d in DISTRICTS},
            },
            "cutoff": {
                "winner": _winner(cut_tot),
                "tot": {d: round(cut_tot[d], 4) for d in DISTRICTS},
            },
            "drop_s1": {"winner": _winner(drop_s1), "tot": {d: round(drop_s1[d], 4) for d in DISTRICTS}},
            "drop_s2": {"winner": _winner(drop_s2), "tot": {d: round(drop_s2[d], 4) for d in DISTRICTS}},
            "drop_s3": {"winner": _winner(drop_s3), "tot": {d: round(drop_s3[d], 4) for d in DISTRICTS}},
            "drop_s4": {"winner": _winner(drop_s4), "tot": {d: round(drop_s4[d], 4) for d in DISTRICTS}},
            "drop_s1_raw": {"winner": _winner(drop_s1_raw), "tot": {d: round(drop_s1_raw[d], 4) for d in DISTRICTS}},
            "drop_s2_raw": {"winner": _winner(drop_s2_raw), "tot": {d: round(drop_s2_raw[d], 4) for d in DISTRICTS}},
            "drop_s3_raw": {"winner": _winner(drop_s3_raw), "tot": {d: round(drop_s3_raw[d], 4) for d in DISTRICTS}},
            "drop_s4_raw": {"winner": _winner(drop_s4_raw), "tot": {d: round(drop_s4_raw[d], 4) for d in DISTRICTS}},
            "alone_s1": {"winner": _winner(alone_s1), "tot": {d: round(alone_s1[d], 4) for d in DISTRICTS}},
            "alone_s2": {"winner": _winner(alone_s2), "tot": {d: round(alone_s2[d], 4) for d in DISTRICTS}},
            "alone_s3": {"winner": _winner(alone_s3), "tot": {d: round(alone_s3[d], 4) for d in DISTRICTS}},
            "alone_s4": {"winner": _winner(alone_s4), "tot": {d: round(alone_s4[d], 4) for d in DISTRICTS}},
        },
        "conformed_active_rows": r1_active_counts,
        "conformance_detail": conformance,
        "operating_plan": plan,
        "diagnostics": {
            "e1_phi_ols": {d: [round(float(x), 4) for x in phi_ols[D_IDX[d]]] for d in DISTRICTS},
            "e1_district_util": e1_diag,
            "e1_total_substations": len(DISTRICTS) * n_sub_per_d,
            "e1_total_bays": len(bay_info),
            "e1_total_occupants": len(DISTRICTS) * n_occ_per_d,
            "e1_total_bay_months_2028": len(DISTRICTS) * n_bays_d * 12,
            "e1_dist_pool_coimbra_tot": round(_sum_maps(e1_dist_pool, e2_gold, e3_gold, e4_gold)["Coimbra"], 4),
            "e1_dist_pool_evora_tot": round(_sum_maps(e1_dist_pool, e2_gold, e3_gold, e4_gold)["Evora"], 4),
            "e1_dist_pool_lead": round(_lead(_sum_maps(e1_dist_pool, e2_gold, e3_gold, e4_gold), "Coimbra"), 4),
            "e2_quiet_sigma_pct": {d: round(float(sig_med[D_IDX[d]]), 4) for d in DISTRICTS},
            "e2_common_drift_sd_pct": round(common_sd_pct, 4),
            "e2_cascade_attr_counts": {f"{u}->{v}": cnt for (u, v), cnt in sorted(e2_attr_counts.items())},
            "e2_customer_outages_total": len(cust_outages),
            "e2_backup_alarms_total": len(backup_alarms),
            "e2_voltage_hours_per_district": n_hours,
            "e3_theta_by_district_year": {d: {str(y): round(theta_gold[d][y], 4) for y in YEARS_5} for d in DISTRICTS},
            "e3_mean_clpu_multiplier": {d: round(e3_mean_clpu[d], 4) for d in DISTRICTS},
            "e3_night_outages_count": int(np.sum(night)),
            "e3_day_outages_count": int(np.sum(~night)),
            "e4_pilot_segments": int(len(p_pre)),
            "e4_rollout_segments": int(len(r_pre)),
            "e4_pilot_circuits": int(len(pc_pre)),
            "e4_rollout_circuits": int(len(rc_pre)),
        },
        "falsification": {
            "F1": {k: round(v, 4) if isinstance(v, float) else v for k, v in f1.items()},
            "F2": {k: round(v, 4) if isinstance(v, float) else v for k, v in f2.items()},
            "F3": {k: round(v, 4) if isinstance(v, float) else v for k, v in f3.items()},
            "F4": {k: round(v, 4) if isinstance(v, float) else v for k, v in f4.items()},
            "composite": comp_err,
        },
        "falsification_composite_err": comp_err["golden"],
        "cartesian": {
            "total_combinations": 7 ** 4,
            "flips": cart_flips,
            "min_coimbra_lead_mwh": round(min_cart_lead, 4),
            "max_coimbra_lead_mwh": round(max_cart_lead, 4),
        },
        "forcing_perturbations": perturbations,
        "physical_constants": [
            1000, 60, 15, 18.0, 2022, 2023, 2024, 2025, 2026, 2027, 2028,
            3, 4, 5, 6, 7, 8, 12, 16, 40, 144, 160, 200, 240, 960, 1728, 1920, 7680,
            -3.6, -3.5, -3.8, 0.72, 0.95, 72, 95, 0.4, 3.8, 4.4, 7.0, 2.5, 3.0, 2.0, 4.0, 8.0,
            15.0, 20, 50549, 2, 10, 17.5, 45, 70, 75, 100,
        ],
    }

    # Build effort.json (v6 rubric contract)
    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Projected 2028 tie-transformer transfer overload EUE (E1)", "hard": True, "share": 17.5},
            "Step2": {"title": "Projected 2028 60 kV originated cascade disturbance EUE (E2)", "hard": True, "share": 17.5},
            "Step3": {"title": "Projected 2028 15 kV MV feeder gross interrupted demand EUE (E3)", "hard": True, "share": 17.5},
            "Step4": {"title": "Projected 2028 post-automation distribution residual EUE (E4)", "hard": True, "share": 17.5},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed RETN operational archives",
                "graded_as": "Instruction following",
                "figure": "conformed_active_rows",
                "depends": [],
                "golden": r1_active_counts,
                "passes": {
                    "quick": r1_raw_counts,
                    "careful": r1_active_counts,
                    "thorough": r1_active_counts,
                },
            },
            {
                "id": "R2",
                "name": "Step 1 tie-transformer E1",
                "step": "Step1",
                "graded_as": "Step 1 result",
                "figure": "e1_by_district",
                "depends": ["R1"],
                "golden": figures["e1_by_district"],
                "bands": e1_bands,
                "precedent": ["L144", "L134"],
                "passes": {
                    "quick": figures["wrong_routes"]["raw"]["e1"],
                    "careful": figures["wrong_routes"]["rigorous"]["e1"],
                    "thorough": figures["e1_by_district"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 60 kV cascade E2",
                "step": "Step2",
                "graded_as": "Step 2 result",
                "figure": "e2_by_district",
                "depends": ["R1"],
                "golden": figures["e2_by_district"],
                "bands": e2_bands,
                "precedent": ["L137"],
                "passes": {
                    "quick": figures["wrong_routes"]["raw"]["e2"],
                    "careful": figures["wrong_routes"]["rigorous"]["e2"],
                    "thorough": figures["e2_by_district"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 15 kV MV gross E3",
                "step": "Step3",
                "graded_as": "Step 3 result",
                "figure": "e3_by_district",
                "depends": ["R1"],
                "golden": figures["e3_by_district"],
                "bands": e3_bands,
                "precedent": ["L145", "L146"],
                "passes": {
                    "quick": figures["wrong_routes"]["raw"]["e3"],
                    "careful": figures["wrong_routes"]["rigorous"]["e3"],
                    "thorough": figures["e3_by_district"],
                },
            },
            {
                "id": "R5",
                "name": "Step 4 post-automation E4",
                "step": "Step4",
                "graded_as": "Step 4 result",
                "figure": "e4_by_district",
                "depends": ["R1"],
                "golden": figures["e4_by_district"],
                "bands": e4_bands,
                "precedent": ["L142", "L139"],
                "passes": {
                    "quick": figures["wrong_routes"]["raw"]["e4"],
                    "careful": figures["wrong_routes"]["rigorous"]["e4"],
                    "thorough": figures["e4_by_district"],
                },
            },
            {
                "id": "R6",
                "name": "Archive falsification checks F1-F4",
                "graded_as": "Supporting check",
                "figure": "falsification_composite_err",
                "depends": ["R2", "R3", "R4", "R5"],
                "golden": comp_err["golden"],
                "band": [0.0, 0.35],
                "precedent": ["L145", "L139"],
                "passes": {
                    "quick": comp_err["raw"],
                    "careful": comp_err["rigorous"],
                    "thorough": comp_err["golden"],
                },
            },
            {
                "id": "R7",
                "name": "Single 2028 Priority Grant call",
                "graded_as": "Recommendation",
                "figure": "grant_winner",
                "depends": ["R2", "R3", "R4", "R5"],
                "golden": winner,
                "precedent": ["L144", "L142"],
                "passes": {
                    "quick": _winner(raw_tot),
                    "careful": _winner(rig_tot),
                    "thorough": winner,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Booked tie-transformer capacity includes recallable planned-work holds whose live fraction differs across occupant portfolios.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Weak downstream 60 kV buses trip first on propagating upstream hub faults masked by common national grid voltage drift.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Unregistered zero-export behind-the-meter generation trips offline at breaker reclosure alongside cold-load pickup inrush.",
                "rescues": ["R4"],
            },
            {
                "sentence": "Sectionalizer automation hits an irreducible segment-level outage floor masked by within-circuit load-hour heterogeneity.",
                "rescues": ["R5"],
            },
        ],
        "routes": [
            {"name": "Golden (all 4 independent mechanisms deconvolved)", "answer": winner, "golden": True},
            {"name": "Rigorous standard pipeline (reflex route)", "answer": _winner(rig_tot)},
            {"name": "Unadjusted face-value archive pipeline", "answer": _winner(raw_tot)},
            {"name": "Step 2 lost alone (recorded victim attribution)", "answer": _winner(drop_s2)},
            {"name": "Step 3 lost alone (SCADA net / export-only DG)", "answer": _winner(drop_s3)},
            {"name": "Step 4 lost alone (circuit-level pilot model)", "answer": _winner(drop_s4)},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": winner,
            "reflex_route": {"answer": _winner(rig_tot)},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Deconvolve occupant energized fractions from substation busbar FE metering",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L144", "L134"],
                    "dropped": {"answer": _winner(drop_s1), "results_moved": ["R2"]},
                    "alone": {"answer": _winner(alone_s1), "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Strip common grid voltage drift and standardize quiet noise floors for 60 kV cascade origin",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L137"],
                    "dropped": {"answer": _winner(drop_s2), "results_moved": ["R3"]},
                    "alone": {"answer": _winner(alone_s2), "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Separate nighttime CLPU inrush from daytime zero-export BTM at 15 kV breaker reclosure",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L145", "L146"],
                    "dropped": {"answer": _winner(drop_s3), "results_moved": ["R4"]},
                    "alone": {"answer": _winner(alone_s3), "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Model segment-level bounded-headroom outage floors across 2028 sectionalizer rollout",
                    "kind": "stump",
                    "step": "Step4",
                    "precedent": ["L142", "L139"],
                    "dropped": {"answer": _winner(drop_s4), "results_moved": ["R5"]},
                    "alone": {"answer": _winner(alone_s4), "results_rescued": ["R5"]},
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": winner,
            "golden_family": golden_family,
            "shortcuts": [
                {"name": "Rigorous standard pipeline", "answer": _winner(rig_tot)},
                {"name": "Unadjusted raw archive pipeline", "answer": _winner(raw_tot)},
                {"name": "Step 1 dropped alone", "answer": _winner(drop_s1)},
                {"name": "Step 2 dropped alone", "answer": _winner(drop_s2)},
                {"name": "Step 3 dropped alone", "answer": _winner(drop_s3)},
                {"name": "Step 4 dropped alone", "answer": _winner(drop_s4)},
                {"name": "Cutoff threshold route", "answer": _winner(cut_tot)},
                {"name": "Over-corrected generous route", "answer": _winner(over_tot)},
            ],
            "perturbations": perturbations,
        },
    }

    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    with open(fig_path, "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
    with open(eff_path, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
    return figures, effort


if __name__ == "__main__":
    figs, eff = run_all()
    print(f"Winner: {figs['grant_winner']} ({figs['winner_total_mwh']:.2f} MWh/yr), "
          f"Runner-up: {figs['runner_up']} ({figs['runner_up_total_mwh']:.2f}), "
          f"Lead: +{figs['winner_lead_mwh']:.2f} MWh/yr")
    print("District breakdown (E1 / E2 / E3 / E4 -> Total):")
    for d in figs["ranked_districts"]:
        print(f"  {d:8s}: {figs['e1_by_district'][d]:6.2f} + {figs['e2_by_district'][d]:6.2f} + "
              f"{figs['e3_by_district'][d]:6.2f} + {figs['e4_by_district'][d]:6.2f} = {figs['e_tot_by_district'][d]:7.2f}")
    print("Cartesian:", figs["cartesian"])
    print("Falsification composite:", figs["falsification"]["composite"])
    print("Single-drop winners:", {k: figs["wrong_routes"][k]["winner"] for k in ("drop_s1", "drop_s2", "drop_s3", "drop_s4")})
    print("Fix-alone winners:", {k: figs["wrong_routes"][k]["winner"] for k in ("alone_s1", "alone_s2", "alone_s3", "alone_s4")})
