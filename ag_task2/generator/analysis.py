#!/usr/bin/env python3
"""Independent full analysis of ag_task2 v4 reading strictly from ag_task2/target/ files (ZERO imports from core.py).

Computes:
  - Full ETL cleaning counts (dedup, ISO vs Estonian DD.MM.YYYY dates, excluded 2025 frame)
  - Step 1 (C1): 12 valid nonlinear canvass-cycle drift estimators + 5 rivals + F1 diagnostics
  - Step 2 (C2): 12 valid additive tax-threshold crossing estimators + 6 rivals + F2 diagnostics
  - Step 3 (C3): 12 valid synoptic-stripped quiet-floor cascade onset estimators + 4 rivals + F3 diagnostics
  - Full 12x12x12 = 1,728 Cartesian sweep and 25/25 adversarial shortcut attack checks
"""
import bisect
import csv
import datetime as dt
import itertools
import math
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import least_squares, minimize
from sklearn.ensemble import HistGradientBoostingRegressor

COUNTIES = [
    "Harju Urban",
    "Harju Rural",
    "Tartu",
    "Ida-Viru",
    "Parnu",
    "Laane-Viru",
    "Viljandi",
    "Saare",
]
N_CTY = len(COUNTIES)
CTY_IDX = {c: i for i, c in enumerate(COUNTIES)}
CEILING_PCT = 10.00
ASOF_DATE = dt.date(2026, 12, 31)


def parse_mixed_date(s):
    s = s.strip()
    if "." in s:
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d)), "estonian"
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d)), "iso"


def classify_county(total_pct):
    return "Mandatory Field Re-Enumeration" if total_pct >= CEILING_PCT else "Direct Register Publication"


def call_vec(c1, c2, c3):
    return tuple(1 if (c1[c] + c2[c] + c3[c]) >= CEILING_PCT else 0 for c in COUNTIES)


# =============================================================================
# STEP 1 ESTIMATORS (12 valid nonlinear + 5 rivals)
# =============================================================================
def _fit_s1_nonlinear_nls(q, y, w=None):
    ww = np.ones_like(q) if w is None else np.sqrt(w)

    def _fit_exp():
        def res(p):
            B, A, k = p
            pred = B + A * (1.0 - np.exp(-k * q)) / (1.0 - np.exp(-k))
            return ww * (pred - y)
        sol = least_squares(res, [1.0, 3.0, 5.0], bounds=([0.0, 0.1, 0.3], [12.0, 20.0, 20.0]))
        B, A, k = sol.x
        sse = float(np.sum(sol.fun ** 2))
        return sse, lambda x: float(B + A * (1.0 - np.exp(-k * x)) / (1.0 - np.exp(-k)))

    def _fit_pow():
        def res(p):
            B, A, pw = p
            pred = B + A * np.power(np.clip(q, 1e-6, 1.0), pw)
            return ww * (pred - y)
        sol = least_squares(res, [2.0, 4.0, 2.0], bounds=([0.0, 0.1, 0.15], [12.0, 20.0, 8.0]))
        B, A, pw = sol.x
        sse = float(np.sum(sol.fun ** 2))
        return sse, lambda x: float(B + A * (max(x, 1e-6) ** pw))

    s_e, f_e = _fit_exp()
    s_p, f_p = _fit_pow()
    return f_e if s_e <= s_p else f_p


def _fit_s1_poly(q, y, deg, w=None, huber=False):
    X = np.column_stack([q ** d for d in range(deg + 1)])
    ww = np.ones_like(q) if w is None else np.sqrt(w)
    beta = np.linalg.lstsq(X * ww[:, None], y * ww, rcond=None)[0]
    if huber:
        for _ in range(10):
            r = y - X @ beta
            s = max(1.4826 * np.median(np.abs(r)), 0.1)
            wt = np.where(np.abs(r) <= 1.345 * s, 1.0, 1.345 * s / np.maximum(np.abs(r), 1e-9))
            sw = np.sqrt(wt) * ww
            beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return lambda x: float(sum(beta[d] * (x ** d) for d in range(deg + 1)))


def _fit_s1_spline(q, y, knots, w=None):
    cols = [np.ones_like(q), q, q ** 2, q ** 3] + [np.maximum(q - kn, 0.0) ** 3 for kn in knots]
    X = np.column_stack(cols)
    ww = np.ones_like(q) if w is None else np.sqrt(w)
    XtX = (X * ww[:, None]).T @ (X * ww[:, None]) + 1e-6 * np.eye(X.shape[1])
    Xty = (X * ww[:, None]).T @ (y * ww)
    beta = np.linalg.solve(XtX, Xty)
    return lambda x: float(
        beta[0] + beta[1] * x + beta[2] * (x ** 2) + beta[3] * (x ** 3)
        + sum(beta[4 + i] * (max(x - kn, 0.0) ** 3) for i, kn in enumerate(knots))
    )


def _fit_s1_local_poly(q, y, q_eval, bw=0.14):
    u = np.abs(q - q_eval) / bw
    wt = np.where(u < 1.0, (1.0 - u ** 3) ** 3, 0.0)
    if np.sum(wt > 0) < 25:
        idx = np.argsort(np.abs(q - q_eval))[:80]
        wt = np.zeros_like(q)
        wt[idx] = 1.0
    dx = q - q_eval
    X = np.column_stack([np.ones_like(q), dx, dx ** 2])
    sw = np.sqrt(wt)
    beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return float(beta[0])


# =============================================================================
# STEP 2 ESTIMATORS (12 valid additive + 6 rivals)
# =============================================================================
def _fit_s2_additive(cty, val_k, cap_k, rate, n_dw, rc, rv, rcap,
                     weighted=True, huber=False, ridge=0.0, per_county_slope=False):
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    ww = np.sqrt(n_dw.astype(float)) if weighted else np.ones_like(rate)
    out = {}
    if not per_county_slope:
        C_oh = np.eye(N_CTY)[cty]
        X = np.column_stack([C_oh, cr, ex])
        if not huber:
            XtX = (X * ww[:, None]).T @ (X * ww[:, None]) + ridge * np.eye(X.shape[1])
            Xty = (X * ww[:, None]).T @ (rate * ww)
            beta = np.linalg.solve(XtX, Xty)
        else:
            beta = np.linalg.lstsq(X * ww[:, None], rate * ww, rcond=None)[0]
            for _ in range(10):
                r = rate - X @ beta
                s = max(1.4826 * np.median(np.abs(r)), 0.1)
                wt = np.where(np.abs(r) <= 1.345 * s, 1.0, 1.345 * s / np.maximum(np.abs(r), 1e-9))
                sw = np.sqrt(wt) * ww
                beta = np.linalg.lstsq(X * sw[:, None], rate * sw, rcond=None)[0]
        for ci, c in enumerate(COUNTIES):
            mr = rc == ci
            rcr = (rv[mr] > rcap[mr]).astype(float)
            rex = np.maximum(rv[mr] - rcap[mr], 0.0) / 10.0
            out[c] = float(np.mean(beta[ci] + beta[N_CTY] * rcr + beta[N_CTY + 1] * rex))
        return out, beta
    for ci, c in enumerate(COUNTIES):
        mk = cty == ci
        X = np.column_stack([np.ones(mk.sum()), cr[mk], ex[mk]])
        sw = ww[mk]
        beta = np.linalg.lstsq(X * sw[:, None], rate[mk] * sw, rcond=None)[0]
        mr = rc == ci
        rcr = (rv[mr] > rcap[mr]).astype(float)
        rex = np.maximum(rv[mr] - rcap[mr], 0.0) / 10.0
        out[c] = float(np.mean(beta[0] + beta[1] * rcr + beta[2] * rex))
    return out, None


def _fit_s2_poisson_loglink(cty, val_k, cap_k, k_mis, n_dw, rc, rv, rcap):
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    C_oh = np.eye(N_CTY)[cty]
    X = np.column_stack([C_oh, cr, ex])
    log_n = np.log(n_dw.astype(float))

    def nll_grad(beta):
        eta = np.clip(X @ beta + log_n, -15.0, 10.0)
        mu = np.exp(eta)
        return float(np.sum(mu - k_mis * eta)), X.T @ (mu - k_mis)

    b0 = np.zeros(X.shape[1])
    b0[:N_CTY] = -4.2
    sol = minimize(nll_grad, b0, jac=True, method="BFGS")
    beta = sol.x
    out = {}
    for ci, c in enumerate(COUNTIES):
        mr = rc == ci
        rcr = (rv[mr] > rcap[mr]).astype(float)
        rex = np.maximum(rv[mr] - rcap[mr], 0.0) / 10.0
        out[c] = float(np.mean(100.0 * np.exp(beta[ci] + beta[N_CTY] * rcr + beta[N_CTY + 1] * rex)))
    return out, beta


def _fit_s2_log_ols(cty, val_k, cap_k, rate, rc, rv, rcap):
    cr = (val_k > cap_k).astype(float)
    ex = np.maximum(val_k - cap_k, 0.0) / 10.0
    C_oh = np.eye(N_CTY)[cty]
    X = np.column_stack([C_oh, cr, ex])
    ly = np.log(np.maximum(rate, 0.05))
    beta = np.linalg.lstsq(X, ly, rcond=None)[0]
    duan = float(np.mean(np.exp(ly - X @ beta)))
    out = {}
    for ci, c in enumerate(COUNTIES):
        mr = rc == ci
        rcr = (rv[mr] > rcap[mr]).astype(float)
        rex = np.maximum(rv[mr] - rcap[mr], 0.0) / 10.0
        out[c] = float(np.mean(duan * np.exp(beta[ci] + beta[N_CTY] * rcr + beta[N_CTY + 1] * rex)))
    return out, beta, duan


# =============================================================================
# STEP 3 ESTIMATORS (12 valid synoptic-stripped quiet-floor onset + 4 rivals)
# =============================================================================
def _strip_synoptic(tel, mode="median"):
    centered = tel - np.median(tel, axis=1, keepdims=True)
    if mode == "median":
        common = np.median(centered, axis=0)
    elif mode == "trim25":
        s = np.sort(centered, axis=0)
        common = np.mean(s[2:6], axis=0)
    elif mode == "huber":
        common = np.median(centered, axis=0)
        for _ in range(5):
            r = centered - common[None, :]
            sc = np.maximum(1.4826 * np.median(np.abs(r), axis=0), 0.5)
            wt = np.where(np.abs(r) <= 1.5 * sc[None, :], 1.0, 1.5 * sc[None, :] / np.maximum(np.abs(r), 1e-9))
            common = np.sum(wt * centered, axis=0) / np.sum(wt, axis=0)
    elif mode == "pca1":
        U, S, Vt = np.linalg.svd(centered, full_matrices=False)
        common = (S[0] * U[:, 0:1] @ Vt[0:1, :]).mean(axis=0)
    else:
        common = np.mean(centered, axis=0)
    return centered - common[None, :]


def _noise_scale(res, mode="quiet_mad", bul_days=None):
    n_c, n_d = res.shape
    quiet = np.ones(n_d, dtype=bool)
    if bul_days is not None:
        for d in bul_days:
            quiet[max(0, d - 4):min(n_d, d + 2)] = False
    sc = np.zeros(n_c)
    for ci in range(n_c):
        arr = res[ci, quiet] if mode.startswith("quiet") else res[ci]
        if "mad" in mode:
            sc[ci] = 1.4826 * float(np.median(np.abs(arr - np.median(arr))))
        elif "iqr" in mode:
            q75, q25 = np.percentile(arr, [75, 25])
            sc[ci] = float((q75 - q25) / 1.349)
        else:
            sc[ci] = float(np.std(arr))
    return np.maximum(sc, 0.1)


def _attribute_cascades(z_mat, bulletins, z_thresh=4.5, lookback=5, min_lead=1, n_years=5.0):
    totals = {c: 0.0 for c in COUNTIES}
    flow_counts = defaultdict(int)
    for b in bulletins:
        t0 = b["day"]
        alrt = b["alert_cty"]
        best_c = alrt
        best_t = t0
        best_z = -1.0
        for dt_back in range(lookback, min_lead - 1, -1):
            td = t0 - dt_back
            if td < 0:
                continue
            z_col = z_mat[:, td]
            hits = np.where(z_col >= z_thresh)[0]
            if len(hits) > 0:
                pick = int(hits[np.argmax(z_col[hits])])
                if td < best_t or (td == best_t and z_col[pick] > best_z):
                    best_c = pick
                    best_t = td
                    best_z = float(z_col[pick])
                break
        totals[COUNTIES[best_c]] += b["burden_5yr_pp"]
        flow_counts[(COUNTIES[best_c], COUNTIES[alrt])] += 1
    return {c: totals[c] / float(n_years) for c in COUNTIES}, dict(flow_counts)


def run_full_analysis(target_dir):
    cleaning = {}

    # 1. Active dwelling frame (exclude Preliminary_2025_Frame)
    wb_fr = openpyxl.load_workbook(os.path.join(target_dir, "county_dwelling_frame_2026.xlsx"), data_only=True)
    ws_act = wb_fr["Active_2026_Frame"]
    dwellings_k = {}
    for row in list(ws_act.iter_rows(values_only=True))[1:]:
        if row[0] and row[1] == "ACTIVE_2026":
            dwellings_k[row[0]] = float(row[2])
    ws_pre = wb_fr["Preliminary_2025_Frame"]
    prelim_excluded = sum(1 for row in list(ws_pre.iter_rows(values_only=True))[1:] if row[0])
    cleaning["prelim_frame_rows_excluded"] = prelim_excluded
    cleaning["active_dwellings_total_k"] = round(sum(dwellings_k.values()), 1)

    # 2. Step 1 inputs: canvass schedule + field canvass register + audit history
    wb_sc = openpyxl.load_workbook(os.path.join(target_dir, "county_canvass_schedule_2026.xlsx"), data_only=True)
    ws_sc = wb_sc["Canvass_Schedule_2026"]
    muni_cycle = {}
    muni_county = {}
    muni_q26 = {}
    cty_q26_list = defaultdict(list)
    for row in list(ws_sc.iter_rows(values_only=True))[1:]:
        if not row[0]:
            continue
        mc, _, cty_n, cyc_d, last_fc_s, _, _ = row
        last_fc, _ = parse_mixed_date(str(last_fc_s))
        q26_val = (ASOF_DATE - last_fc).days / float(cyc_d)
        muni_cycle[mc] = float(cyc_d)
        muni_county[mc] = cty_n
        muni_q26[mc] = q26_val
        cty_q26_list[cty_n].append(q26_val)
    q26_county = {c: float(np.mean(cty_q26_list[c])) for c in COUNTIES}

    # Canvass register: separate FULL_CANVASS (resets clock) from SPOT_CHECK (does NOT reset clock)
    muni_full_dates = defaultdict(list)
    n_full_ev = 0
    n_spot_ev = 0
    with open(os.path.join(target_dir, "municipal_field_canvass_register_2016_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d_obj, _ = parse_mixed_date(r["event_date"])
            if r["event_type"] == "FULL_CANVASS":
                muni_full_dates[r["municipality_id"]].append(d_obj)
                n_full_ev += 1
            elif r["event_type"] == "SPOT_CHECK":
                n_spot_ev += 1
    for mc in muni_full_dates:
        muni_full_dates[mc].sort()
    cleaning["s1_full_canvass_events"] = n_full_ev
    cleaning["s1_spot_check_events"] = n_spot_ev

    # Deduplicate audit history and reconstruct q(t) strictly from FULL_CANVASS dates
    seen_aud = set()
    s1_raw = 0
    s1_iso = 0
    s1_est = 0
    s1_max_d = dt.date(2000, 1, 1)
    s1_cty, s1_q, s1_n, s1_k, s1_rate, s1_yr = [], [], [], [], [], []
    with open(os.path.join(target_dir, "municipal_canvass_audit_history_2020_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s1_raw += 1
            aid = r["audit_id"]
            if aid in seen_aud:
                continue
            seen_aud.add(aid)
            d_obj, fmt = parse_mixed_date(r["audit_date"])
            if fmt == "iso":
                s1_iso += 1
            else:
                s1_est += 1
            if d_obj > s1_max_d:
                s1_max_d = d_obj
            mc = r["municipality_id"]
            fds = muni_full_dates[mc]
            pos = bisect.bisect_right(fds, d_obj) - 1
            assert pos >= 0, f"No prior FULL_CANVASS for {mc} on {d_obj}"
            el_days = (d_obj - fds[pos]).days
            qv = el_days / muni_cycle[mc]
            nd = int(r["sampled_dwellings"])
            ke = int(r["frame_error_count"])
            s1_cty.append(CTY_IDX[r["county"]])
            s1_q.append(qv)
            s1_n.append(nd)
            s1_k.append(ke)
            s1_rate.append(100.0 * ke / nd)
            s1_yr.append(d_obj.year)

    cleaning["s1_raw_rows"] = s1_raw
    cleaning["s1_dedup_rows"] = len(seen_aud)
    cleaning["s1_dups_removed"] = s1_raw - len(seen_aud)
    cleaning["s1_iso_dates"] = s1_iso
    cleaning["s1_estonian_dates"] = s1_est
    cleaning["s1_max_date"] = s1_max_d.strftime("%Y-%m-%d")

    s1_cty = np.array(s1_cty, dtype=int)
    s1_q = np.array(s1_q, dtype=float)
    s1_n = np.array(s1_n, dtype=float)
    s1_rate = np.array(s1_rate, dtype=float)
    s1_yr = np.array(s1_yr, dtype=int)

    # Fit Step 1 (12 valid nonlinear + 5 rivals + F1)
    v1 = {k: {} for k in [
        "S1_v01_nls_wls", "S1_v02_nls_unw", "S1_v03_spline_3k", "S1_v04_spline_5k",
        "S1_v05_poly4_wls", "S1_v06_poly5_wls", "S1_v07_poly4_huber", "S1_v08_locquad_bw12",
        "S1_v09_locquad_bw18", "S1_v10_nls_2022_2026", "S1_v11_nls_2021_2025", "S1_v12_fracpoly",
    ]}
    r1 = {k: {} for k in ["mean_only", "linear_ols_unpooled", "linear_ols_pooled_floor", "gbdt_no_canvass", "over_wrong_curve"]}
    s1_extra = {"poly3_wls": {}, "logit_poly4": {}}
    lin_b0, lin_se0, lin_b1, q2_tstats, muni_vs_cty_diff = {}, {}, {}, {}, {}

    for ci, c in enumerate(COUNTIES):
        mk = s1_cty == ci
        qc, yc, wc, yrc = s1_q[mk], s1_rate[mk], s1_n[mk], s1_yr[mk]
        qt = q26_county[c]
        qms = cty_q26_list[c]

        fn_v01 = _fit_s1_nonlinear_nls(qc, yc, wc)
        v1["S1_v01_nls_wls"][c] = float(np.mean([fn_v01(qm) for qm in qms]))
        muni_vs_cty_diff[c] = round(abs(v1["S1_v01_nls_wls"][c] - fn_v01(qt)), 5)
        v1["S1_v02_nls_unw"][c] = float(np.mean([_fit_s1_nonlinear_nls(qc, yc, None)(qm) for qm in qms]))
        fn_s3 = _fit_s1_spline(qc, yc, [0.25, 0.50, 0.75], wc)
        v1["S1_v03_spline_3k"][c] = float(np.mean([fn_s3(qm) for qm in qms]))
        fn_s5 = _fit_s1_spline(qc, yc, [0.15, 0.30, 0.50, 0.70, 0.85], wc)
        v1["S1_v04_spline_5k"][c] = float(np.mean([fn_s5(qm) for qm in qms]))
        fn_p4 = _fit_s1_poly(qc, yc, 4, wc)
        v1["S1_v05_poly4_wls"][c] = float(np.mean([fn_p4(qm) for qm in qms]))
        fn_p5 = _fit_s1_poly(qc, yc, 5, wc)
        v1["S1_v06_poly5_wls"][c] = float(np.mean([fn_p5(qm) for qm in qms]))
        fn_ph = _fit_s1_poly(qc, yc, 4, wc, huber=True)
        v1["S1_v07_poly4_huber"][c] = float(np.mean([fn_ph(qm) for qm in qms]))
        v1["S1_v08_locquad_bw12"][c] = _fit_s1_local_poly(qc, yc, qt, bw=0.12)
        v1["S1_v09_locquad_bw18"][c] = _fit_s1_local_poly(qc, yc, qt, bw=0.18)
        m22 = yrc >= 2022
        fn_22 = _fit_s1_nonlinear_nls(qc[m22], yc[m22], wc[m22])
        v1["S1_v10_nls_2022_2026"][c] = float(np.mean([fn_22(qm) for qm in qms]))
        m25 = yrc <= 2025
        fn_25 = _fit_s1_nonlinear_nls(qc[m25], yc[m25], wc[m25])
        v1["S1_v11_nls_2021_2025"][c] = float(np.mean([fn_25(qm) for qm in qms]))
        Xf = np.column_stack([np.ones_like(qc), np.sqrt(qc), qc, qc ** 2, qc ** 3, np.log(qc + 0.02)])
        sw = np.sqrt(wc)
        bf = np.linalg.lstsq(Xf * sw[:, None], yc * sw, rcond=None)[0]
        v1["S1_v12_fracpoly"][c] = float(
            np.mean([bf[0] + bf[1] * math.sqrt(qm) + bf[2] * qm + bf[3] * (qm ** 2) + bf[4] * (qm ** 3) + bf[5] * math.log(qm + 0.02) for qm in qms])
        )
        # Extra defensible nonlinear curves (cubic poly WLS & Binomial logit deg-4 MLE) for band coverage
        fn_p3 = _fit_s1_poly(qc, yc, 3, wc)
        s1_extra["poly3_wls"][c] = float(np.mean([fn_p3(qm) for qm in qms]))
        Xlg = np.column_stack([qc ** d for d in range(5)])
        kc_arr = np.round(wc * yc / 100.0)
        def _bin_nll(b):
            eta = np.clip(Xlg @ b, -12.0, 12.0)
            p = 1.0 / (1.0 + np.exp(-eta))
            nll = -float(np.sum(kc_arr * np.log(np.clip(p, 1e-12, 1.0)) + (wc - kc_arr) * np.log(np.clip(1.0 - p, 1e-12, 1.0))))
            grad = Xlg.T @ (wc * p - kc_arr)
            return nll, grad
        b_lg = minimize(_bin_nll, np.array([-3.5, 0.5, 0.0, 0.0, 0.0]), jac=True, method="BFGS").x
        s1_extra["logit_poly4"][c] = float(
            np.mean([100.0 / (1.0 + math.exp(-sum(b_lg[d] * (qm ** d) for d in range(5)))) for qm in qms])
        )

        # Linear OLS diagnostics
        Xl = np.column_stack([np.ones_like(qc), qc])
        bl = np.linalg.lstsq(Xl, yc, rcond=None)[0]
        res_l = yc - Xl @ bl
        s2_l = float(np.sum(res_l ** 2) / (len(qc) - 2))
        cov_l = s2_l * np.linalg.inv(Xl.T @ Xl)
        lin_b0[c] = float(bl[0])
        lin_se0[c] = float(math.sqrt(cov_l[0, 0]))
        lin_b1[c] = float(bl[1])

        Xq2 = np.column_stack([np.ones_like(qc), qc, qc ** 2])
        bq2 = np.linalg.lstsq(Xq2, yc, rcond=None)[0]
        r2 = yc - Xq2 @ bq2
        s2_q = float(np.sum(r2 ** 2) / (len(qc) - 3))
        se_q2 = float(math.sqrt(s2_q * np.linalg.inv(Xq2.T @ Xq2)[2, 2]))
        q2_tstats[c] = float(bq2[2] / se_q2)

        r1["mean_only"][c] = float(np.mean(yc))
        r1["linear_ols_unpooled"][c] = float(bl[0] + bl[1] * qt)
        r1["gbdt_no_canvass"][c] = float(np.mean(yc[yrc == 2026]))
        r1["over_wrong_curve"][c] = float(1.75 * v1["S1_v01_nls_wls"][c])

    w_iv = np.array([1.0 / (lin_se0[c] ** 2) for c in COUNTIES])
    b0_arr = np.array([lin_b0[c] for c in COUNTIES])
    b0_pool = float(np.sum(w_iv * b0_arr) / np.sum(w_iv))
    chi2_df = float(np.sum(w_iv * ((b0_arr - b0_pool) ** 2)) / (N_CTY - 1))
    for c in COUNTIES:
        r1["linear_ols_pooled_floor"][c] = float(b0_pool + lin_b1[c] * q26_county[c])

    # F1 held-out 2026 RMSE
    err_nl, err_lin = [], []
    for ci, c in enumerate(COUNTIES):
        tr = (s1_cty == ci) & (s1_yr <= 2025)
        te = (s1_cty == ci) & (s1_yr == 2026)
        fn_nl = _fit_s1_nonlinear_nls(s1_q[tr], s1_rate[tr], s1_n[tr])
        bl = np.linalg.lstsq(np.column_stack([np.ones(tr.sum()), s1_q[tr]]), s1_rate[tr], rcond=None)[0]
        p_nl = np.array([fn_nl(x) for x in s1_q[te]])
        p_ln = bl[0] + bl[1] * s1_q[te]
        err_nl.extend((s1_rate[te] - p_nl).tolist())
        err_lin.extend((s1_rate[te] - p_ln).tolist())

    d1 = {
        "q26_county": {c: round(q26_county[c], 4) for c in COUNTIES},
        "muni_vs_cty_max_diff_pp": max(muni_vs_cty_diff.values()),
        "lin_b0": {c: round(lin_b0[c], 3) for c in COUNTIES},
        "b0_pool": round(b0_pool, 3),
        "chi2_per_df": round(chi2_df, 3),
        "q2_tstats": {c: round(q2_tstats[c], 1) for c in COUNTIES},
        "q2_min_abs_t": round(min(abs(x) for x in q2_tstats.values()), 1),
        "rmse_2026_nl": round(float(np.sqrt(np.mean(np.array(err_nl) ** 2))), 3),
        "rmse_2026_lin": round(float(np.sqrt(np.mean(np.array(err_lin) ** 2))), 3),
        "extra_valid": {k: {c: round(v, 4) for c, v in dd.items()} for k, dd in s1_extra.items()},
    }

    # 3. Step 2 inputs: tax parameters + exemption audits + 2026 valuation roll
    td_cap = {}
    td_list = sorted({f"TD{ci+1:02d}{loc+1:02d}" for ci in range(N_CTY) for loc in range(15)})
    td_idx_map = {td: i for i, td in enumerate(td_list)}
    with open(os.path.join(target_dir, "municipal_tax_parameters_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            td_cap[(r["tax_district_id"], int(r["tax_year"]))] = float(r["primary_exemption_cap_eur"]) / 1000.0
    cleaning["s2_tax_param_rows"] = len(td_cap)

    seen_ex = set()
    s2_raw = 0
    s2_iso = 0
    s2_est = 0
    s2_max_d = dt.date(2000, 1, 1)
    s2_cty, s2_muni, s2_yr, s2_val, s2_cap, s2_n, s2_k, s2_rate = [], [], [], [], [], [], [], []
    with open(os.path.join(target_dir, "dwelling_exemption_audits_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_raw += 1
            bid = r["batch_id"]
            if bid in seen_ex:
                continue
            seen_ex.add(bid)
            d_obj, fmt = parse_mixed_date(r["audit_date"])
            if fmt == "iso":
                s2_iso += 1
            else:
                s2_est += 1
            if d_obj > s2_max_d:
                s2_max_d = d_obj
            yr = int(r["tax_year"])
            assert yr == d_obj.year
            td = r["tax_district_id"]
            nd = int(r["audited_dwellings"])
            km = int(r["misclassified_dwellings"])
            s2_cty.append(CTY_IDX[r["county"]])
            s2_muni.append(td_idx_map[td])
            s2_yr.append(yr)
            s2_val.append(float(r["mean_assessed_value_eur"]) / 1000.0)
            s2_cap.append(td_cap[(td, yr)])
            s2_n.append(nd)
            s2_k.append(km)
            s2_rate.append(100.0 * km / nd)

    cleaning["s2_raw_rows"] = s2_raw
    cleaning["s2_dedup_rows"] = len(seen_ex)
    cleaning["s2_dups_removed"] = s2_raw - len(seen_ex)
    cleaning["s2_iso_dates"] = s2_iso
    cleaning["s2_estonian_dates"] = s2_est
    cleaning["s2_max_date"] = s2_max_d.strftime("%Y-%m-%d")

    rc, rm, rv, rcap = [], [], [], []
    with open(os.path.join(target_dir, "parcel_valuation_roll_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            td = r["tax_district_id"]
            rc.append(CTY_IDX[r["county"]])
            rm.append(td_idx_map[td])
            rv.append(float(r["assessed_value_eur"]) / 1000.0)
            rcap.append(td_cap[(td, 2026)])
    cleaning["s2_roll_rows"] = len(rc)

    s2_cty = np.array(s2_cty, dtype=int)
    s2_muni = np.array(s2_muni, dtype=int)
    s2_yr = np.array(s2_yr, dtype=int)
    s2_val = np.array(s2_val, dtype=float)
    s2_cap = np.array(s2_cap, dtype=float)
    s2_n = np.array(s2_n, dtype=float)
    s2_k = np.array(s2_k, dtype=float)
    s2_rate = np.array(s2_rate, dtype=float)
    rc = np.array(rc, dtype=int)
    rm = np.array(rm, dtype=int)
    rv = np.array(rv, dtype=float)
    rcap = np.array(rcap, dtype=float)

    v2 = {}
    v2["S2_v01_add_wls"], b_add_gold = _fit_s2_additive(s2_cty, s2_val, s2_cap, s2_rate, s2_n, rc, rv, rcap, weighted=True)
    v2["S2_v02_add_ols"], _ = _fit_s2_additive(s2_cty, s2_val, s2_cap, s2_rate, s2_n, rc, rv, rcap, weighted=False)
    v2["S2_v03_add_huber"], _ = _fit_s2_additive(s2_cty, s2_val, s2_cap, s2_rate, s2_n, rc, rv, rcap, weighted=True, huber=True)
    v2["S2_v04_add_ridge"], _ = _fit_s2_additive(s2_cty, s2_val, s2_cap, s2_rate, s2_n, rc, rv, rcap, weighted=True, ridge=5.0)
    v2["S2_v05_add_per_cty"], _ = _fit_s2_additive(s2_cty, s2_val, s2_cap, s2_rate, s2_n, rc, rv, rcap, weighted=True, per_county_slope=True)
    v2["S2_v06_add_per_cty_unw"], _ = _fit_s2_additive(s2_cty, s2_val, s2_cap, s2_rate, s2_n, rc, rv, rcap, weighted=False, per_county_slope=True)
    m25 = s2_yr <= 2025
    v2["S2_v07_add_2022_2025"], _ = _fit_s2_additive(s2_cty[m25], s2_val[m25], s2_cap[m25], s2_rate[m25], s2_n[m25], rc, rv, rcap, weighted=True)
    m24 = s2_yr >= 2024
    v2["S2_v08_add_2024_2026"], _ = _fit_s2_additive(s2_cty[m24], s2_val[m24], s2_cap[m24], s2_rate[m24], s2_n[m24], rc, rv, rcap, weighted=True)
    m26 = s2_yr == 2026
    v2["S2_v09_add_2026_only"], _ = _fit_s2_additive(s2_cty[m26], s2_val[m26], s2_cap[m26], s2_rate[m26], s2_n[m26], rc, rv, rcap, weighted=True)

    cr2 = (s2_val > s2_cap).astype(float)
    ex2 = np.maximum(s2_val - s2_cap, 0.0) / 10.0
    C_oh2 = np.eye(N_CTY)[s2_cty]
    X_all2 = np.column_stack([C_oh2, cr2, ex2])
    b_irls = np.linalg.lstsq(X_all2, s2_rate, rcond=None)[0]
    for _ in range(8):
        p_hat = np.clip((X_all2 @ b_irls) / 100.0, 0.002, 0.5)
        w_v = np.sqrt(s2_n / (p_hat * (1.0 - p_hat)))
        b_irls = np.linalg.lstsq(X_all2 * w_v[:, None], s2_rate * w_v, rcond=None)[0]
    v2["S2_v10_id_binomial_irls"] = {
        c: float(np.mean(b_irls[ci] + b_irls[N_CTY] * (rv[rc == ci] > rcap[rc == ci]) + b_irls[N_CTY + 1] * np.maximum(rv[rc == ci] - rcap[rc == ci], 0.0) / 10.0))
        for ci, c in enumerate(COUNTIES)
    }
    sw2 = np.sqrt(s2_n)
    X_q2 = np.column_stack([C_oh2, cr2, ex2, ex2 ** 2])
    bq2 = np.linalg.lstsq(X_q2 * sw2[:, None], s2_rate * sw2, rcond=None)[0]
    v2["S2_v11_add_quad_excess"] = {
        c: float(np.mean(bq2[ci] + bq2[N_CTY] * (rv[rc == ci] > rcap[rc == ci]) + bq2[N_CTY + 1] * np.maximum(rv[rc == ci] - rcap[rc == ci], 0.0) / 10.0 + bq2[N_CTY + 2] * (np.maximum(rv[rc == ci] - rcap[rc == ci], 0.0) / 10.0) ** 2))
        for ci, c in enumerate(COUNTIES)
    }
    M_oh2 = np.eye(N_CTY * 15)[s2_muni]
    Xm2 = np.column_stack([M_oh2, cr2, ex2])
    bm2 = np.linalg.lstsq(Xm2 * sw2[:, None], s2_rate * sw2, rcond=None)[0]
    v2["S2_v12_add_muni_fe"] = {
        c: float(np.mean(bm2[rm[rc == ci]] + bm2[N_CTY * 15] * (rv[rc == ci] > rcap[rc == ci]) + bm2[N_CTY * 15 + 1] * np.maximum(rv[rc == ci] - rcap[rc == ci], 0.0) / 10.0))
        for ci, c in enumerate(COUNTIES)
    }

    # Step 2 rivals
    r2 = {}
    r2["hist_mean_only"] = {c: float(np.mean(s2_rate[(s2_cty == ci) & m25])) for ci, c in enumerate(COUNTIES)}
    Xv2 = np.column_stack([C_oh2[m25], s2_val[m25] / 100.0, (s2_val[m25] / 100.0) ** 2, (s2_val[m25] / 100.0) ** 3])
    bv2 = np.linalg.lstsq(Xv2, s2_rate[m25], rcond=None)[0]
    r2["smooth_v_no_cap"] = {
        c: float(np.mean(bv2[ci] + bv2[N_CTY] * (rv[rc == ci] / 100.0) + bv2[N_CTY + 1] * (rv[rc == ci] / 100.0) ** 2 + bv2[N_CTY + 2] * (rv[rc == ci] / 100.0) ** 3))
        for ci, c in enumerate(COUNTIES)
    }
    Xv2_all = np.column_stack([C_oh2, s2_val / 100.0, (s2_val / 100.0) ** 2, (s2_val / 100.0) ** 3])
    bv2_all = np.linalg.lstsq(Xv2_all, s2_rate, rcond=None)[0]
    smooth_v_all = {
        c: round(float(np.mean(bv2_all[ci] + bv2_all[N_CTY] * (rv[rc == ci] / 100.0) + bv2_all[N_CTY + 1] * (rv[rc == ci] / 100.0) ** 2 + bv2_all[N_CTY + 2] * (rv[rc == ci] / 100.0) ** 3)), 4)
        for ci, c in enumerate(COUNTIES)
    }
    gb = HistGradientBoostingRegressor(max_depth=5, max_iter=200, random_state=42).fit(
        np.column_stack([s2_cty[m25], s2_muni[m25], s2_val[m25]]), s2_rate[m25]
    )
    r2["gbdt_no_cap"] = {
        c: float(np.mean(gb.predict(np.column_stack([rc[rc == ci], rm[rc == ci], rv[rc == ci]]))))
        for ci, c in enumerate(COUNTIES)
    }
    r2["poisson_loglink_crossing"], _ = _fit_s2_poisson_loglink(s2_cty, s2_val, s2_cap, s2_k, s2_n, rc, rv, rcap)
    r2["log_ols_crossing"], _, _ = _fit_s2_log_ols(s2_cty, s2_val, s2_cap, s2_rate, rc, rv, rcap)
    r2["over_double_jump"] = {
        c: float(v2["S2_v01_add_wls"][c] + 1.15 * (v2["S2_v01_add_wls"][c] - float(b_add_gold[ci])))
        for ci, c in enumerate(COUNTIES)
    }

    # F2 falsification
    C25 = np.eye(N_CTY)[s2_cty[m25]]
    X25 = np.column_stack([C25, (s2_val[m25] > s2_cap[m25]).astype(float), np.maximum(s2_val[m25] - s2_cap[m25], 0.0) / 10.0])
    b_add25 = np.linalg.lstsq(X25 * np.sqrt(s2_n[m25])[:, None], s2_rate[m25] * np.sqrt(s2_n[m25]), rcond=None)[0]
    _, b_l25, d25 = _fit_s2_log_ols(s2_cty[m25], s2_val[m25], s2_cap[m25], s2_rate[m25], rc, rv, rcap)
    _, b_p25 = _fit_s2_poisson_loglink(s2_cty[m25], s2_val[m25], s2_cap[m25], s2_k[m25], s2_n[m25], rc, rv, rcap)

    C26 = np.eye(N_CTY)[s2_cty[m26]]
    X26 = np.column_stack([C26, (s2_val[m26] > s2_cap[m26]).astype(float), np.maximum(s2_val[m26] - s2_cap[m26], 0.0) / 10.0])
    p_add26 = np.maximum(X26 @ b_add25, 0.05)
    p_lols26 = d25 * np.exp(X26 @ b_l25)
    p_pois26 = 100.0 * np.exp(X26 @ b_p25)
    y26 = s2_rate[m26]

    county_jumps = {}
    roll_cross_share = {}
    for ci, c in enumerate(COUNTIES):
        mk = s2_cty == ci
        lo_m = mk & (s2_val <= s2_cap) & (s2_val >= s2_cap - 15.0)
        hi_m = mk & (s2_val > s2_cap) & (s2_val <= s2_cap + 15.0)
        m_lo = float(np.mean(s2_rate[lo_m]))
        m_hi = float(np.mean(s2_rate[hi_m]))
        county_jumps[c] = {
            "below_cap_pct": round(m_lo, 2),
            "above_cap_pct": round(m_hi, 2),
            "add_jump_pp": round(m_hi - m_lo, 2),
            "log_ratio": round(math.log(m_hi / max(m_lo, 0.05)), 2),
        }
        mr = rc == ci
        roll_cross_share[c] = round(100.0 * float(np.mean(rv[mr] > rcap[mr])), 1)

    add_j_vals = [x["add_jump_pp"] for x in county_jumps.values()]
    log_j_vals = [x["log_ratio"] for x in county_jumps.values()]
    d2 = {
        "delta0_pp": round(float(b_add_gold[N_CTY]), 3),
        "delta1_pp_per_10k": round(float(b_add_gold[N_CTY + 1]), 3),
        "county_base_pct": {c: round(float(b_add_gold[ci]), 3) for ci, c in enumerate(COUNTIES)},
        "roll_cross_share_pct": roll_cross_share,
        "county_jumps": county_jumps,
        "rmse_26_add_pp": round(float(np.sqrt(np.mean((y26 - p_add26) ** 2))), 3),
        "rmse_26_pois_pp": round(float(np.sqrt(np.mean((y26 - p_pois26) ** 2))), 3),
        "rmse_26_lols_pp": round(float(np.sqrt(np.mean((y26 - p_lols26) ** 2))), 3),
        "rmse_26_add_log": round(float(np.sqrt(np.mean((np.log(np.maximum(y26, 0.05)) - np.log(p_add26)) ** 2))), 4),
        "rmse_26_lols_log": round(float(np.sqrt(np.mean((np.log(np.maximum(y26, 0.05)) - np.log(p_lols26)) ** 2))), 4),
        "add_jump_min": round(min(add_j_vals), 2),
        "add_jump_max": round(max(add_j_vals), 2),
        "log_ratio_min": round(min(log_j_vals), 2),
        "log_ratio_max": round(max(log_j_vals), 2),
        "log_ratio_collapse_x": round(max(log_j_vals) / max(min(log_j_vals), 1e-6), 2),
        "smooth_v_all_years": smooth_v_all,
    }

    # 4. Step 3 inputs: 40-district daily telemetry + 248 incident bulletins
    start_s3 = dt.date(2022, 1, 1)
    n_days = 1825
    tel_sum = np.zeros((N_CTY, n_days), dtype=float)
    tel_cnt = np.zeros((N_CTY, n_days), dtype=int)
    seen_tel = set()
    s3_raw = 0
    s3_iso = 0
    s3_est = 0
    s3_max_d = dt.date(2000, 1, 1)
    with open(os.path.join(target_dir, "daily_district_duplicate_telemetry_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s3_raw += 1
            tid = r["telemetry_id"]
            if tid in seen_tel:
                continue
            seen_tel.add(tid)
            d_obj, fmt = parse_mixed_date(r["record_date"])
            if fmt == "iso":
                s3_iso += 1
            else:
                s3_est += 1
            if d_obj > s3_max_d:
                s3_max_d = d_obj
            t_idx = (d_obj - start_s3).days
            ci = CTY_IDX[r["county"]]
            tel_sum[ci, t_idx] += float(r["duplicate_rate_per_10k"])
            tel_cnt[ci, t_idx] += 1
    assert np.all(tel_cnt == 5), "Expected exactly 5 districts per county per day!"
    tel = tel_sum / tel_cnt

    cleaning["s3_raw_rows"] = s3_raw
    cleaning["s3_dedup_rows"] = len(seen_tel)
    cleaning["s3_dups_removed"] = s3_raw - len(seen_tel)
    cleaning["s3_iso_dates"] = s3_iso
    cleaning["s3_estonian_dates"] = s3_est
    cleaning["s3_max_date"] = s3_max_d.strftime("%Y-%m-%d")

    bulletins = []
    with open(os.path.join(target_dir, "duplication_incident_bulletins_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ad, _ = parse_mixed_date(r["alert_date"])
            bulletins.append({
                "bulletin_id": r["bulletin_id"],
                "day": (ad - start_s3).days,
                "year": ad.year,
                "alert_cty": CTY_IDX[r["primary_alert_county"]],
                "burden_5yr_pp": float(r["cumulative_error_impact_5yr_pp"]),
                "peak_excess_10k": float(r["peak_excess_per_10k"]),
            })
    cleaning["s3_bulletin_count"] = len(bulletins)
    bul_days = [b["day"] for b in bulletins]

    res_med = _strip_synoptic(tel, "median")
    res_trm = _strip_synoptic(tel, "trim25")
    res_hub = _strip_synoptic(tel, "huber")
    res_pca = _strip_synoptic(tel, "pca1")

    sc_qmad = _noise_scale(res_med, "quiet_mad", bul_days)
    sc_qsd = _noise_scale(res_med, "quiet_sd", bul_days)
    sc_qiqr = _noise_scale(res_med, "quiet_iqr", bul_days)
    sc_fmad = _noise_scale(res_med, "full_mad", None)
    z_gold = res_med / sc_qmad[:, None]

    v3 = {}
    v3["S3_v01_med_qmad_z45"], flows_gold = _attribute_cascades(z_gold, bulletins, z_thresh=4.5, lookback=5)
    v3["S3_v02_med_qmad_z40"], _ = _attribute_cascades(z_gold, bulletins, z_thresh=4.0, lookback=5)
    v3["S3_v03_med_qmad_z50"], _ = _attribute_cascades(z_gold, bulletins, z_thresh=5.0, lookback=5)
    v3["S3_v04_med_qmad_z55"], _ = _attribute_cascades(z_gold, bulletins, z_thresh=5.5, lookback=5)
    v3["S3_v05_med_qmad_lb4"], _ = _attribute_cascades(z_gold, bulletins, z_thresh=4.5, lookback=4)
    v3["S3_v06_med_qmad_lb3"], _ = _attribute_cascades(z_gold, bulletins, z_thresh=4.5, lookback=3)
    v3["S3_v07_med_qsd_z45"], _ = _attribute_cascades(res_med / sc_qsd[:, None], bulletins, z_thresh=4.5, lookback=5)
    v3["S3_v08_med_qiqr_z45"], _ = _attribute_cascades(res_med / sc_qiqr[:, None], bulletins, z_thresh=4.5, lookback=5)
    v3["S3_v09_med_fmad_z45"], _ = _attribute_cascades(res_med / sc_fmad[:, None], bulletins, z_thresh=4.5, lookback=5)
    v3["S3_v10_trim_qmad_z45"], _ = _attribute_cascades(res_trm / _noise_scale(res_trm, "quiet_mad", bul_days)[:, None], bulletins, z_thresh=4.5, lookback=5)
    v3["S3_v11_huber_qmad_z45"], _ = _attribute_cascades(res_hub / _noise_scale(res_hub, "quiet_mad", bul_days)[:, None], bulletins, z_thresh=4.5, lookback=5)
    v3["S3_v12_pca1_qmad_z45"], _ = _attribute_cascades(res_pca / _noise_scale(res_pca, "quiet_mad", bul_days)[:, None], bulletins, z_thresh=4.5, lookback=5)

    r_alrt = {c: 0.0 for c in COUNTIES}
    peak_matches = 0
    for b in bulletins:
        r_alrt[COUNTIES[b["alert_cty"]]] += b["burden_5yr_pp"] / 5.0
        if int(np.argmax(res_med[:, b["day"]])) == b["alert_cty"]:
            peak_matches += 1
    r_peak_raw = {c: 0.0 for c in COUNTIES}
    for b in bulletins:
        t0 = b["day"]
        win = res_med[:, max(0, t0 - 5):min(n_days, t0 + 2)]
        pick = int(np.argmax(np.max(win, axis=1)))
        r_peak_raw[COUNTIES[pick]] += b["burden_5yr_pp"] / 5.0
    r_raw15 = {c: 0.0 for c in COUNTIES}
    for b in bulletins:
        t0 = b["day"]
        pick = b["alert_cty"]
        for dt_back in range(5, 0, -1):
            td = t0 - dt_back
            hits = np.where(res_med[:, td] >= 15.0)[0]
            if len(hits) > 0:
                pick = int(hits[np.argmax(res_med[hits, td])])
                break
        r_raw15[COUNTIES[pick]] += b["burden_5yr_pp"] / 5.0
    r_over, _ = _attribute_cascades(z_gold, bulletins, z_thresh=1.8, lookback=5)
    r3 = {
        "alert_log_primary": r_alrt,
        "peak_residual_unstd": r_peak_raw,
        "raw_threshold_15_no_z": r_raw15,
        "over_low_z_18": r_over,
    }

    z_sa = z_gold[CTY_IDX["Saare"]]
    z_iv = z_gold[CTY_IDX["Ida-Viru"]]
    ccf_plus3 = float(np.corrcoef(z_sa[:-3], z_iv[3:])[0, 1])
    ccf_minus3 = float(np.corrcoef(z_sa[3:], z_iv[:-3])[0, 1])
    syn_sd = float(np.std(np.median(tel - np.median(tel, axis=1, keepdims=True), axis=0)))
    quiet_mask_diag = np.ones(n_days, dtype=bool)
    for d_b in bul_days:
        quiet_mask_diag[max(0, d_b - 4):min(n_days, d_b + 2)] = False
    d3 = {
        "synoptic_wave_sd_10k": round(syn_sd, 2),
        "quiet_days_count": int(np.sum(quiet_mask_diag)),
        "quiet_mad_est": {c: round(float(sc_qmad[i]), 2) for i, c in enumerate(COUNTIES)},
        "full_mad_c3": {c: round(float(v3["S3_v09_med_fmad_z45"][c]), 2) for c in COUNTIES},
        "ccf_saare_to_idaviru_lag3": round(ccf_plus3, 3),
        "ccf_idaviru_to_saare_lag3": round(ccf_minus3, 3),
        "ccf_asym": round(ccf_plus3 - ccf_minus3, 3),
        "alert_peak_match_pct": round(100.0 * peak_matches / len(bulletins), 1),
        "cascades_saare_to_idaviru": flows_gold.get(("Saare", "Ida-Viru"), 0),
        "cascades_laaneviru_to_harjuurban": flows_gold.get(("Laane-Viru", "Harju Urban"), 0),
    }

    # 5. Golden & full 1,728 Cartesian sweep
    g1, g2, g3 = v1["S1_v01_nls_wls"], v2["S2_v01_add_wls"], v3["S3_v01_med_qmad_z45"]
    g_call = call_vec(g1, g2, g3)
    k1s, k2s, k3s = list(v1.keys()), list(v2.keys()), list(v3.keys())
    flips = 0
    min_margin = 1e9
    cty_lo = {c: 1e9 for c in COUNTIES}
    cty_hi = {c: -1e9 for c in COUNTIES}
    for k1, k2, k3 in itertools.product(k1s, k2s, k3s):
        cc = call_vec(v1[k1], v2[k2], v3[k3])
        if cc != g_call:
            flips += 1
        for c in COUNTIES:
            tot = v1[k1][c] + v2[k2][c] + v3[k3][c]
            min_margin = min(min_margin, abs(tot - CEILING_PCT))
            cty_lo[c] = min(cty_lo[c], tot)
            cty_hi[c] = max(cty_hi[c], tot)

    # 25-attack frontier battery
    s1_ref, s2_ref, s3_ref = r1["mean_only"], r2["smooth_v_no_cap"], r3["alert_log_primary"]
    s1_rig, s2_rig, s3_rig = r1["linear_ols_pooled_floor"], r2["poisson_loglink_crossing"], r3["alert_log_primary"]
    attacks = [
        ("S1_mean_only", r1["mean_only"], g2, g3),
        ("S1_linear_unpooled", r1["linear_ols_unpooled"], g2, g3),
        ("S1_linear_pooled_floor", r1["linear_ols_pooled_floor"], g2, g3),
        ("S1_gbdt_no_canvass", r1["gbdt_no_canvass"], g2, g3),
        ("S1_over_curve", r1["over_wrong_curve"], g2, g3),
        ("S2_hist_mean", g1, r2["hist_mean_only"], g3),
        ("S2_smooth_v_no_cap", g1, r2["smooth_v_no_cap"], g3),
        ("S2_gbdt_no_cap", g1, r2["gbdt_no_cap"], g3),
        ("S2_poisson_loglink_crossing", g1, r2["poisson_loglink_crossing"], g3),
        ("S2_log_ols_crossing", g1, r2["log_ols_crossing"], g3),
        ("S2_over_double_jump", g1, r2["over_double_jump"], g3),
        ("S3_alert_log", g1, g2, r3["alert_log_primary"]),
        ("S3_peak_unstd", g1, g2, r3["peak_residual_unstd"]),
        ("S3_raw15_no_z", g1, g2, r3["raw_threshold_15_no_z"]),
        ("S3_over_low_z18", g1, g2, r3["over_low_z_18"]),
        ("S12_lin_pois", r1["linear_ols_pooled_floor"], r2["poisson_loglink_crossing"], g3),
        ("S12_mean_gbdt", r1["mean_only"], r2["gbdt_no_cap"], g3),
        ("S13_lin_alert", r1["linear_ols_pooled_floor"], g2, r3["alert_log_primary"]),
        ("S13_mean_peak", r1["mean_only"], g2, r3["peak_residual_unstd"]),
        ("S23_pois_alert", g1, r2["poisson_loglink_crossing"], r3["alert_log_primary"]),
        ("S23_lols_raw15", g1, r2["log_ols_crossing"], r3["raw_threshold_15_no_z"]),
        ("ALL_reflex", s1_ref, s2_ref, s3_ref),
        ("ALL_rigorous_ml", s1_rig, s2_rig, s3_rig),
        ("ALL_cutoff", r1["linear_ols_unpooled"], r2["smooth_v_no_cap"], r3["raw_threshold_15_no_z"]),
        ("ALL_generous", r1["linear_ols_pooled_floor"], r2["log_ols_crossing"], r3["peak_residual_unstd"]),
    ]
    attacks_stumped = sum(1 for _, a1, a2, a3 in attacks if call_vec(a1, a2, a3) != g_call)

    counties_out = {}
    for c in COUNTIES:
        tot = g1[c] + g2[c] + g3[c]
        comp_map = {
            "Address-Frame Drift (C1)": g1[c],
            "Primary-Residence Misclassification (C2)": g2[c],
            "Inter-County Duplicate Burden (C3)": g3[c],
        }
        primary_driver = max(comp_map.items(), key=lambda kv: kv[1])[0]
        counties_out[c] = {
            "dwellings_k": dwellings_k[c],
            "c1_pct": round(g1[c], 6),
            "c2_pct": round(g2[c], 6),
            "c3_pct": round(g3[c], 6),
            "total_error_pct": round(tot, 6),
            "margin_vs_ceiling_pp": round(tot - CEILING_PCT, 6),
            "designation": classify_county(tot),
            "primary_driver": primary_driver,
        }

    reenum_list = [c for c in COUNTIES if counties_out[c]["designation"] == "Mandatory Field Re-Enumeration"]
    direct_list = [c for c in COUNTIES if counties_out[c]["designation"] == "Direct Register Publication"]

    return {
        "cleaning": cleaning,
        "dwellings_k": dwellings_k,
        "golden": {
            "c1": {c: round(g1[c], 6) for c in COUNTIES},
            "c2": {c: round(g2[c], 6) for c in COUNTIES},
            "c3": {c: round(g3[c], 6) for c in COUNTIES},
            "counties": counties_out,
            "reenumeration_counties": reenum_list,
            "direct_publication_counties": direct_list,
            "call_vec": list(g_call),
        },
        "variants": {
            "s1": {k: {c: round(v, 6) for c, v in d.items()} for k, d in v1.items()},
            "s2": {k: {c: round(v, 6) for c, v in d.items()} for k, d in v2.items()},
            "s3": {k: {c: round(v, 6) for c, v in d.items()} for k, d in v3.items()},
        },
        "rivals": {
            "s1": {k: {c: round(v, 6) for c, v in d.items()} for k, d in r1.items()},
            "s2": {k: {c: round(v, 6) for c, v in d.items()} for k, d in r2.items()},
            "s3": {k: {c: round(v, 6) for c, v in d.items()} for k, d in r3.items()},
        },
        "diagnostics": {"s1": d1, "s2": d2, "s3": d3},
        "cartesian": {
            "total_combos": len(k1s) * len(k2s) * len(k3s),
            "flips": flips,
            "min_margin_pp": round(min_margin, 3),
            "county_total_range_pct": {c: [round(cty_lo[c], 2), round(cty_hi[c], 2)] for c in COUNTIES},
            "attacks_stumped": attacks_stumped,
            "attacks_total": len(attacks),
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    tdir = os.path.join(os.path.dirname(here), "target")
    res = run_full_analysis(tdir)
    print("Re-Enumeration:", res["golden"]["reenumeration_counties"])
    print("Direct Pub:    ", res["golden"]["direct_publication_counties"])
    print("Cartesian:     ", res["cartesian"])
    for c in COUNTIES:
        d = res["golden"]["counties"][c]
        print(f"{c:13s} | C1={d['c1_pct']:5.2f} C2={d['c2_pct']:5.2f} C3={d['c3_pct']:5.2f} | Tot={d['total_error_pct']:5.2f}% | {d['designation']}")
