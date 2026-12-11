#!/usr/bin/env python3
"""100% blind analytical solver for ag_task3 v2 (IRVEP Portugal), reading ONLY from target/."""
from __future__ import annotations

import csv
import datetime as dt
import itertools
import math
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import minimize
from scipy.special import erf

DISTRICTS = ("NORT-POR", "CENT-COI", "LISB-TEJ", "ALEN-EVO", "ALGA-FAR", "BEIR-VIS")
LINE_ALERT = 90.0


def _parse_date(s: str) -> tuple[dt.date, bool]:
    s = str(s).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d)), True
    return dt.date.fromisoformat(s), False


def classify_stage(v: float, line: float = LINE_ALERT) -> str:
    return "STAGE_2_RESPONSE" if float(v) >= float(line) else "STAGE_1_MONITORING"


def call_dict(tot: dict[str, float], line: float = LINE_ALERT) -> dict[str, str]:
    return {d: classify_stage(float(tot[d]), line) for d in DISTRICTS}


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {d: float(m1[d]) + float(m2[d]) + float(m3[d]) for d in DISTRICTS}


def load_data(target_dir: str, dedup: bool = True) -> dict:
    # 1. Crosswalk
    cw = {}
    with open(os.path.join(target_dir, "district_code_crosswalk.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cw[row["legacy_district_code"].strip()] = row["canonical_district_code"].strip()

    def _map_d(code: str) -> tuple[str, bool]:
        c = code.strip()
        if c in cw:
            return cw[c], True
        return c, False

    # 2. Roster (filter ACTIVE_2027)
    wb_r = openpyxl.load_workbook(os.path.join(target_dir, "surveillance_district_roster_2027.xlsx"), data_only=True)
    ws_r = wb_r["District_Roster_2027"]
    hdr_r = [c.value for c in ws_r[1]]
    roster = {}
    drafts_roster = 0
    for row in ws_r.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_r, row))
        if rec["status"] != "ACTIVE_2027":
            drafts_roster += 1
            continue
        dc = str(rec["district_code"]).strip()
        roster[dc] = {
            "roster_id": str(rec["roster_id"]),
            "district_code": dc,
            "district_name": str(rec["district_name"]),
            "hub_city": str(rec["hub_city"]),
            "clinics": int(rec["sentinel_clinics_active"]),
            "pop_100k": float(rec["enrolled_catchment_pop_100k"]),
            "line_alert": float(rec["stage2_activation_line"]),
        }

    # 3. Outlook (filter ACTIVE_2027)
    wb_o = openpyxl.load_workbook(os.path.join(target_dir, "environmental_outlook_2027.xlsx"), data_only=True)
    ws_o = wb_o["Environmental_Outlook_2027"]
    hdr_o = [c.value for c in ws_o[1]]
    outlook_2027 = {}
    drafts_outlook = 0
    for row in ws_o.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_o, row))
        if rec["status"] != "ACTIVE_2027":
            drafts_outlook += 1
            continue
        outlook_2027[str(rec["district_code"]).strip()] = float(rec["outlook_sentinel_load_2027"])

    # 4. Referral matrix W
    W = np.zeros((len(DISTRICTS), len(DISTRICTS)), dtype=float)
    d_idx = {d: i for i, d in enumerate(DISTRICTS)}
    with open(os.path.join(target_dir, "interdistrict_referral_flow_matrix_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            i = d_idx[row["destination_district"].strip()]
            j = d_idx[row["origin_district"].strip()]
            W[i, j] = float(row["referral_flow_weight"])

    # 5. Step 1 clinic syndromic panel
    s1_raw, s1_dups, s1_slash, s1_leg = 0, 0, 0, 0
    seen1 = set()
    by_wd = defaultdict(list)
    with open(os.path.join(target_dir, "clinic_weekly_syndromic_panel_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s1_raw += 1
            oid = row["syndromic_obs_id"].strip()
            if dedup:
                if oid in seen1:
                    s1_dups += 1
                    continue
                seen1.add(oid)
            _, is_sl = _parse_date(row["week_end_date"])
            if is_sl:
                s1_slash += 1
            dc, is_leg = _map_d(row["district_code"])
            if is_leg:
                s1_leg += 1
            wi = int(row["week_index"])
            by_wd[(wi, d_idx[dc])].append(float(row["excess_rate_per_100k"]))
    n_w = max(k[0] for k in by_wd) + 1
    Y_dist = np.zeros((n_w, len(DISTRICTS)), dtype=float)
    for (wi, di), vals in by_wd.items():
        Y_dist[wi, di] = float(np.mean(vals))

    # 6. Step 2 EHR cutover log & encounter history
    cutover_mo = {}
    pop_100k = {}
    with open(os.path.join(target_dir, "ehr_platform_cutover_log_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dc = row["district_code"].strip()
            cutover_mo[dc] = int(row["cutover_month_index"])
            pop_100k[dc] = float(row["enrolled_catchment_pop_100k"])

    s2_raw, s2_dups, s2_slash, s2_leg = 0, 0, 0, 0
    seen2 = set()
    encounters = []
    with open(os.path.join(target_dir, "ehr_patient_encounter_history_2020_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s2_raw += 1
            eid = row["encounter_id"].strip()
            if dedup:
                if eid in seen2:
                    s2_dups += 1
                    continue
                seen2.add(eid)
            _, is_sl = _parse_date(row["encounter_date"])
            if is_sl:
                s2_slash += 1
            dc, is_leg = _map_d(row["district_code"])
            if is_leg:
                s2_leg += 1
            encounters.append((row["patient_id"].strip(), dc, row["clinical_risk_tier"].strip(), int(row["month_index"])))

    # 7. Step 3 sentinel surveillance & split-sample replicates
    s3_raw, s3_dups, s3_slash, s3_leg = 0, 0, 0, 0
    seen3 = set()
    m_yr, m_wk, m_d, m_tier, m_w, m_y = [], [], [], [], [], []
    with open(os.path.join(target_dir, "sentinel_exposure_surveillance_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s3_raw += 1
            sid = row["sentinel_obs_id"].strip()
            if dedup:
                if sid in seen3:
                    s3_dups += 1
                    continue
                seen3.add(sid)
            _, is_sl = _parse_date(row["sample_date"])
            if is_sl:
                s3_slash += 1
            dc, is_leg = _map_d(row["district_code"])
            if is_leg:
                s3_leg += 1
            m_yr.append(int(row["calendar_year"]))
            m_wk.append(int(row["epi_week"]))
            m_d.append(dc)
            m_tier.append(row["assay_platform"].strip())
            m_w.append(float(row["sentinel_reading"]))
            m_y.append(float(row["observed_excess_incidence"]))

    rep_raw, rep_dups, rep_slash = 0, 0, 0
    seen4 = set()
    r_yr, r_wk, r_d, r_tier, r_w1, r_w2, r_y = [], [], [], [], [], [], []
    with open(os.path.join(target_dir, "paired_assay_qc_panel_2025_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rep_raw += 1
            rid = row["replicate_pair_id"].strip()
            if dedup:
                if rid in seen4:
                    rep_dups += 1
                    continue
                seen4.add(rid)
            _, is_sl = _parse_date(row["sample_date"])
            if is_sl:
                rep_slash += 1
            r_yr.append(int(row["calendar_year"]))
            r_wk.append(int(row["epi_week"]))
            r_d.append(row["district_code"].strip())
            r_tier.append(row["assay_platform"].strip())
            r_w1.append(float(row["reading_split_a"]))
            r_w2.append(float(row["reading_split_b"]))
            r_y.append(float(row["observed_excess_incidence"]))

    controls = {
        "active_districts": len(roster),
        "drafts_dropped_roster": drafts_roster,
        "drafts_dropped_outlook": drafts_outlook,
        "s1_raw_rows": s1_raw, "s1_dups_dropped": s1_dups, "s1_clean_rows": s1_raw - s1_dups,
        "s1_slash_dates": s1_slash, "s1_legacy_mapped": s1_leg,
        "s2_raw_rows": s2_raw, "s2_dups_dropped": s2_dups, "s2_clean_rows": s2_raw - s2_dups,
        "s2_slash_dates": s2_slash, "s2_legacy_mapped": s2_leg,
        "s3_raw_rows": s3_raw, "s3_dups_dropped": s3_dups, "s3_clean_rows": s3_raw - s3_dups,
        "s3_slash_dates": s3_slash, "s3_legacy_mapped": s3_leg,
        "rep_raw_rows": rep_raw, "rep_dups_dropped": rep_dups, "rep_clean_rows": rep_raw - rep_dups,
        "rep_slash_dates": rep_slash,
    }
    line_alert = float(next(iter(roster.values()))["line_alert"])
    return {
        "roster": roster,
        "policy": {"line_alert": line_alert},
        "controls": controls,
        "s1": {"W": W, "Y_dist": Y_dist, "n_w": n_w},
        "s2": {"encounters": encounters, "cutover_mo": cutover_mo, "pop_100k": pop_100k},
        "s3": {
            "main": {
                "yr": np.array(m_yr), "wk": np.array(m_wk), "d": np.array(m_d),
                "tier": np.array(m_tier), "w": np.array(m_w), "y": np.array(m_y),
            },
            "rep": {
                "yr": np.array(r_yr), "wk": np.array(r_wk), "d": np.array(r_d),
                "tier": np.array(r_tier), "w1": np.array(r_w1), "w2": np.array(r_w2), "y": np.array(r_y),
            },
            "outlook_2027": outlook_2027,
        },
    }


def solve_step1(d1: dict) -> dict:
    W, Y, n_w = d1["W"], d1["Y_dist"], d1["n_w"]
    n_d = len(DISTRICTS)

    def _fit_spatial(t_start=2, t_end=n_w, max_lag=2, own_lag=False, week_fe=True, ridge=0.0, huber=False, w_mat=None, n_harm=2):
        Wm = W if w_mat is None else w_mat
        ts = np.arange(max(t_start, max_lag), t_end)
        n_t = len(ts)
        y_vec, X_rows = [], []
        for idx_t, t in enumerate(ts):
            wy_lags = [Wm @ Y[t - l] for l in range(1, max_lag + 1)]
            for i in range(n_d):
                row = [1.0 if i == j else 0.0 for j in range(n_d)]
                for l_idx in range(max_lag):
                    row.append(float(wy_lags[l_idx][i]))
                if own_lag:
                    row.append(float(Y[t - 1, i]))
                if week_fe:
                    row.extend([1.0 if idx_t == k else 0.0 for k in range(1, n_t)])
                else:
                    for hh in range(1, n_harm + 1):
                        row.append(math.cos(2.0 * math.pi * hh * t / 52.0))
                        row.append(math.sin(2.0 * math.pi * hh * t / 52.0))
                X_rows.append(row)
                y_vec.append(float(Y[t, i]))
        X = np.asarray(X_rows, dtype=float)
        yv = np.asarray(y_vec, dtype=float)
        if ridge > 0.0:
            pen = np.zeros(X.shape[1]); pen[n_d:n_d + max_lag] = ridge
            b = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ yv)
        elif huber:
            b0 = np.linalg.lstsq(X, yv, rcond=None)[0]
            delta = 6.0
            def fg_h(p):
                r = X @ p - yv; ar = np.abs(r); q = ar <= delta
                return float(np.sum(np.where(q, 0.5 * r * r, delta * (ar - 0.5 * delta)))), X.T @ np.where(q, r, delta * np.sign(r))
            b = minimize(fg_h, b0, jac=True, method="BFGS").x
        else:
            b = np.linalg.lstsq(X, yv, rcond=None)[0]
        phis = b[n_d:n_d + max_lag]
        out = {}
        for i, d in enumerate(DISTRICTS):
            vals = [float(Y[t, i]) - sum(float(phis[l - 1]) * float((Wm @ Y[t - l])[i]) for l in range(1, max_lag + 1)) for t in ts]
            out[d] = float(np.mean(vals))
        return out, phis

    W_pow = np.power(np.maximum(W, 0.0), 0.95)
    for i in range(n_d):
        if W_pow[i].sum() > 0:
            W_pow[i] *= W[i].sum() / W_pow[i].sum()

    g_map, phis_g = _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=True)
    variants = {
        "V_S1_spatial_2lag_wfe":   g_map,
        "V_S1_spatial_2lag_four":  _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False, n_harm=2)[0],
        "V_S1_spatial_2lag_four1": _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False, n_harm=1)[0],
        "V_S1_spatial_3lag_wfe":   _fit_spatial(3, n_w, max_lag=3, own_lag=False, week_fe=True)[0],
        "V_S1_spatial_3lag_four":  _fit_spatial(3, n_w, max_lag=3, own_lag=False, week_fe=False)[0],
        "V_S1_varx_ownlag_wfe":    _fit_spatial(2, n_w, max_lag=2, own_lag=True, week_fe=True)[0],
        "V_S1_varx_ownlag_four":   _fit_spatial(2, n_w, max_lag=2, own_lag=True, week_fe=False)[0],
        "V_S1_ridge_spatial":      _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=True, ridge=2.0)[0],
        "V_S1_ridge_four":         _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False, ridge=2.0)[0],
        "V_S1_huber_four":         _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=False, huber=True)[0],
        "V_S1_huber_3lag":         _fit_spatial(3, n_w, max_lag=3, own_lag=False, week_fe=False, huber=True)[0],
        "V_S1_wpow95_wfe":         _fit_spatial(2, n_w, max_lag=2, own_lag=False, week_fe=True, w_mat=W_pow)[0],
        "V_S1_yr2425_only":        _fit_spatial(2, 104, max_lag=2, own_lag=False, week_fe=False)[0],
        "V_S1_yr2526_only":        _fit_spatial(52, n_w, max_lag=2, own_lag=False, week_fe=False)[0],
        "V_S1_yr2026_only":        _fit_spatial(104, n_w, max_lag=2, own_lag=False, week_fe=False)[0],
    }

    direct = {DISTRICTS[i]: float(np.mean(Y[2:, i])) for i in range(n_d)}
    direct_all156 = {DISTRICTS[i]: float(np.mean(Y[:, i])) for i in range(n_d)}
    rigorous = {}
    for i, d in enumerate(DISTRICTS):
        yt, ytm1 = Y[2:, i], Y[1:-1, i]
        b_ar = np.linalg.lstsq(np.column_stack([np.ones(len(yt)), ytm1]), yt, rcond=None)[0]
        rigorous[d] = float(b_ar[0] / max(1.0 - b_ar[1], 0.25))
    ofs, phis_ofs = _fit_spatial(2, n_w, max_lag=1, own_lag=False, week_fe=True)
    W_sym = 0.5 * (W + W.T)
    over = {
        DISTRICTS[i]: float(np.mean([max(0.0, float(Y[t, i]) - float((W_sym @ Y[t - 1])[i])) for t in range(2, n_w)]))
        for i in range(n_d)
    }

    # F1 out-of-time: train on 2024-2025, score 2026 weekly LISB-TEJ RMSE
    a1_tr, ph_tr = _fit_spatial(2, 104, max_lag=2, own_lag=False, week_fe=False)
    a1_o_tr, ph_o_tr = _fit_spatial(2, 104, max_lag=1, own_lag=False, week_fe=False)
    t_tr = np.arange(2, 104, dtype=float)
    F_tr = np.column_stack([np.cos(2 * np.pi * t_tr / 52), np.sin(2 * np.pi * t_tr / 52), np.cos(4 * np.pi * t_tr / 52), np.sin(4 * np.pi * t_tr / 52)])
    t_te = np.arange(104, n_w, dtype=float)
    F_te = np.column_stack([np.cos(2 * np.pi * t_te / 52), np.sin(2 * np.pi * t_te / 52), np.cos(4 * np.pi * t_te / 52), np.sin(4 * np.pi * t_te / 52)])
    bs_tr = np.linalg.lstsq(np.column_stack([np.ones(len(t_tr)), F_tr]), np.mean(Y[2:104], axis=1), rcond=None)[0][1:]
    s_te = F_te @ bs_tr
    ar_lisb = np.linalg.lstsq(np.column_stack([np.ones(len(t_tr)), Y[1:103, 2], F_tr]), Y[2:104, 2], rcond=None)[0]
    m_tr_lisb = float(np.mean(Y[2:104, 2]))
    a1_sym_tr_lisb = float(np.mean([max(0.0, float(Y[t, 2]) - float((W_sym @ Y[t - 1])[2])) for t in range(2, 104)]))

    err_g, err_r, err_d, err_o, err_v = [], [], [], [], []
    for idx_t, t in enumerate(range(104, n_w)):
        w1_t = float((W @ Y[t - 1])[2])
        w2_t = float((W @ Y[t - 2])[2])
        obs = float(Y[t, 2])
        err_g.append((a1_tr["LISB-TEJ"] + float(s_te[idx_t]) + float(ph_tr[0]) * w1_t + float(ph_tr[1]) * w2_t) - obs)
        err_r.append(float(ar_lisb[0] + ar_lisb[1] * Y[t - 1, 2] + F_te[idx_t] @ ar_lisb[2:]) - obs)
        err_d.append(m_tr_lisb - obs)
        err_o.append((a1_o_tr["LISB-TEJ"] + float(s_te[idx_t]) + float(ph_o_tr[0]) * w1_t) - obs)
        err_v.append((a1_sym_tr_lisb + float(s_te[idx_t])) - obs)

    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(err_g)))),
        "rigorous": float(np.sqrt(np.mean(np.square(err_r)))),
        "direct": float(np.sqrt(np.mean(np.square(err_d)))),
        "ofs": float(np.sqrt(np.mean(np.square(err_o)))),
        "cutoff": float(np.sqrt(np.mean(np.square(err_r)))),
        "over": float(np.sqrt(np.mean(np.square(err_v)))),
    }

    return {
        "golden": g_map, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "over": over, "f1": f1,
        "params": {
            "phi_1": float(phis_g[0]), "phi_2": float(phis_g[1]),
            "phi_1_lag1_only": float(phis_ofs[0]),
            "lisb_raw_mean": direct["LISB-TEJ"],
            "lisb_raw_mean_156w": direct_all156["LISB-TEJ"],
            "lisb_imported_mean": direct["LISB-TEJ"] - g_map["LISB-TEJ"],
        },
    }


def solve_step2(d2: dict) -> dict:
    encs, cutover, pop_100k = d2["encounters"], d2["cutover_mo"], d2["pop_100k"]
    pat_hist: dict[str, tuple[str, str, list[int]]] = {}
    for (pid, d, tier, mo) in encs:
        if pid not in pat_hist:
            pat_hist[pid] = (d, tier, [])
        pat_hist[pid][2].append(mo)

    rec26 = []
    for pid, (d, tier, mos) in pat_hist.items():
        mos_s = sorted(mos)
        m26_list = [m for m in mos_s if 72 <= m <= 83]
        if not m26_list:
            continue
        m26 = m26_list[0]
        priors = [m for m in mos_s if m < m26]
        gap = (m26 - priors[-1]) if priors else None
        L_obs = m26 - cutover[d]
        rec26.append((d, tier, m26, L_obs, gap))

    ref_recs = [r for r in rec26 if r[3] >= 36]

    def _emp_ratio(sub_recs, tier_filter=None):
        ratios = {}
        for L in range(1, 37):
            clean_L = [r for r in sub_recs if (tier_filter is None or r[1] == tier_filter) and (r[4] is None or r[4] > L)]
            clean_36 = [r for r in clean_L if (r[4] is None or r[4] > 36)]
            ratios[L] = len(clean_36) / max(len(clean_L), 1)
        return ratios

    emp_tier = {t: _emp_ratio(ref_recs, t) for t in ("CHRONIC_HIGH", "GENERAL")}

    def _fit_param_ratios(sub_recs, tier_val, kind="weibull"):
        tr = [r for r in sub_recs if r[1] == tier_val]
        gaps = np.array([r[4] for r in tr if r[4] is not None and r[4] <= 36], dtype=float)
        p_hat = len(gaps) / max(len(tr), 1)
        if kind == "weibull":
            def nll(par):
                k, sc = math.exp(par[0]), math.exp(par[1])
                cdf = lambda x: 1.0 - np.exp(-np.power(x / sc, k))
                z = max(float(cdf(36.5) - cdf(0.5)), 1e-9)
                pmf = np.maximum(cdf(gaps + 0.5) - cdf(gaps - 0.5), 1e-12) / z
                return -float(np.sum(np.log(pmf)))
            opt = minimize(nll, [math.log(1.8), math.log(18.0)], method="Nelder-Mead").x
            k_h, sc_h = math.exp(opt[0]), math.exp(opt[1])
            cdf = lambda x: 1.0 - math.exp(-((x / sc_h) ** k_h))
            z = max(cdf(36.5) - cdf(0.5), 1e-9)
            F_m = {L: (cdf(L + 0.5) - cdf(0.5)) / z for L in range(1, 37)}
        elif kind == "weibull_36m":
            n_cens = sum(1 for r in tr if r[4] is None or r[4] > 36)
            def nll_c(par):
                k, sc = math.exp(par[0]), math.exp(par[1])
                ll_ev = float(np.sum(np.log(k / sc) + (k - 1.0) * np.log(gaps / sc) - np.power(gaps / sc, k)))
                ll_c = -n_cens * ((36.5 / sc) ** k)
                return -(ll_ev + ll_c)
            opt = minimize(nll_c, [math.log(1.2), math.log(40.0)], method="Nelder-Mead").x
            k_h, sc_h = math.exp(opt[0]), math.exp(opt[1])
            S = lambda x: math.exp(-((x / sc_h) ** k_h))
            return {L: float(S(36.5) / max(S(L + 0.5), 1e-9)) for L in range(1, 37)}
        elif kind == "lognorm":
            lg = np.log(gaps)
            mu_l, sd_l = float(np.mean(lg)), max(float(np.std(lg)), 0.15)
            cdf = lambda x: 0.5 * (1.0 + erf((math.log(max(x, 0.1)) - mu_l) / (sd_l * math.sqrt(2.0))))
            z = max(cdf(36.5) - cdf(0.5), 1e-9)
            F_m = {L: (cdf(L + 0.5) - cdf(0.5)) / z for L in range(1, 37)}
        elif kind == "pw_exp":
            c1, c2, c3 = np.sum(gaps <= 12), np.sum((gaps > 12) & (gaps <= 24)), np.sum(gaps > 24)
            tot_g = max(len(gaps), 1)
            F_m = {}
            for L in range(1, 37):
                if L <= 12: F_m[L] = (c1 / tot_g) * (L / 12.0)
                elif L <= 24: F_m[L] = (c1 / tot_g) + (c2 / tot_g) * ((L - 12.0) / 12.0)
                else: F_m[L] = ((c1 + c2) / tot_g) + (c3 / tot_g) * ((L - 24.0) / 12.0)
        elif kind == "poly2":
            Ls = np.arange(1, 37, dtype=float)
            ys = np.array([emp_tier[tier_val][int(L)] for L in Ls])
            b = np.linalg.lstsq(np.column_stack([np.ones(36), Ls / 36.0, (Ls / 36.0) ** 2]), ys, rcond=None)[0]
            return {L: float(np.clip(b[0] + b[1] * (L / 36.0) + b[2] * ((L / 36.0) ** 2), 0.05, 1.0)) for L in range(1, 37)}
        return {L: float((1.0 - p_hat) / max(1.0 - p_hat * F_m[L], 1e-6)) for L in range(1, 37)}

    weib_tier = {t: _fit_param_ratios(ref_recs, t, "weibull") for t in ("CHRONIC_HIGH", "GENERAL")}
    weib36_tier = {t: _fit_param_ratios(ref_recs, t, "weibull_36m") for t in ("CHRONIC_HIGH", "GENERAL")}
    ln_tier = {t: _fit_param_ratios(ref_recs, t, "lognorm") for t in ("CHRONIC_HIGH", "GENERAL")}
    pw_tier = {t: _fit_param_ratios(ref_recs, t, "pw_exp") for t in ("CHRONIC_HIGH", "GENERAL")}
    poly_tier = {t: _fit_param_ratios(ref_recs, t, "poly2") for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_72 = {t: _emp_ratio([r for r in ref_recs if cutover[r[0]] == 0], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_48 = {t: _emp_ratio([r for r in ref_recs if cutover[r[0]] == 24], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_h1 = {t: _emp_ratio([r for r in ref_recs if r[2] < 78], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    emp_h2 = {t: _emp_ratio([r for r in ref_recs if r[2] >= 78], t) for t in ("CHRONIC_HIGH", "GENERAL")}
    eb_tier = {t: {L: 0.90 * emp_tier[t][L] + 0.10 * weib_tier[t][L] for L in range(1, 37)} for t in ("CHRONIC_HIGH", "GENERAL")}

    def _eval_a2(ratio_map, force_common_L=None, use_direct_36=True):
        cnt = {d: 0.0 for d in DISTRICTS}
        for (d, tier, m26, L_obs, gap) in rec26:
            if use_direct_36 and L_obs >= 36 and force_common_L is None:
                if gap is None or gap > 36:
                    cnt[d] += 1.0
            else:
                L_eff = force_common_L if force_common_L is not None else min(L_obs, 36)
                if gap is None or gap > L_eff:
                    cnt[d] += ratio_map[tier][L_eff]
        return {d: float(cnt[d] / (12.0 * pop_100k[d])) for d in DISTRICTS}

    variants = {
        "V_S2_emp_km_tier":   _eval_a2(emp_tier, None, True),
        "V_S2_weibull_tier":  _eval_a2(weib_tier, None, True),
        "V_S2_weibull_36m":   _eval_a2(weib36_tier, None, True),
        "V_S2_lognorm_tier":  _eval_a2(ln_tier, None, True),
        "V_S2_pw_exp_tier":   _eval_a2(pw_tier, None, True),
        "V_S2_poly2_tier":    _eval_a2(poly_tier, None, True),
        "V_S2_eb_blend":      _eval_a2(eb_tier, None, True),
        "V_S2_ref72_only":    _eval_a2(emp_72, None, True),
        "V_S2_ref48_only":    _eval_a2(emp_48, None, True),
        "V_S2_h1_cal":        _eval_a2(emp_h1, None, True),
        "V_S2_h2_cal":        _eval_a2(emp_h2, None, True),
        "V_S2_common6m_km":   _eval_a2(emp_tier, 6, False),
        "V_S2_common6m_weib": _eval_a2(weib_tier, 6, False),
        "V_S2_common6m_pw":   _eval_a2(pw_tier, 6, False),
        "V_S2_common6m_ln":   _eval_a2(ln_tier, 6, False),
    }
    golden = variants["V_S2_emp_km_tier"]

    direct = {d: float(sum(1 for r in rec26 if r[0] == d and r[4] is None) / (12.0 * pop_100k[d])) for d in DISTRICTS}
    rigorous = {d: float(sum(1 for r in rec26 if r[0] == d and (r[4] is None or r[4] > 6)) / (12.0 * pop_100k[d])) for d in DISTRICTS}
    pool_ratios = _emp_ratio(ref_recs, None)
    ofs = {
        d: float(sum(
            (1.0 if (r[4] is None or r[4] > 36) else 0.0) if r[3] >= 36
            else (pool_ratios[min(r[3], 36)] if (r[4] is None or r[4] > min(r[3], 36)) else 0.0)
            for r in rec26 if r[0] == d
        ) / (12.0 * pop_100k[d]))
        for d in DISTRICTS
    }
    c_pen = emp_tier["CHRONIC_HIGH"][6]
    over = {d: float(c_pen * sum(1 for r in rec26 if r[0] == d and (r[4] is None or r[4] > 6)) / (12.0 * pop_100k[d])) for d in DISTRICTS}

    f2_g, f2_r, f2_d, f2_o, f2_v = [], [], [], [], []
    ref_dists = [d for d in DISTRICTS if cutover[d] <= 24]
    for d in ref_dists:
        cal_recs = [r for r in ref_recs if r[0] != d]
        cal_t = {t: _emp_ratio(cal_recs, t) for t in ("CHRONIC_HIGH", "GENERAL")}
        cal_pool = _emp_ratio(cal_recs, None)
        cal_c6 = cal_t["CHRONIC_HIGH"][6]
        res_mo = 12.0 * pop_100k[d]
        for tier in ("CHRONIC_HIGH", "GENERAL"):
            sub = [r for r in ref_recs if r[0] == d and r[1] == tier]
            obs_36 = sum(1 for r in sub if r[4] is None or r[4] > 36) / res_mo
            f2_g.append(sum(cal_t[tier][r[2] - 66] for r in sub if r[4] is None or r[4] > (r[2] - 66)) / res_mo - obs_36)
            f2_r.append(sum(1.0 for r in sub if r[4] is None or r[4] > 6) / res_mo - obs_36)
            f2_d.append(sum(1.0 for r in sub if r[4] is None or r[4] > (r[2] - 66)) / res_mo - obs_36)
            f2_o.append(sum(cal_pool[r[2] - 66] for r in sub if r[4] is None or r[4] > (r[2] - 66)) / res_mo - obs_36)
            f2_v.append(cal_c6 * sum(1.0 for r in sub if r[4] is None or r[4] > 6) / res_mo - obs_36)
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(f2_g)))), "rigorous": float(np.sqrt(np.mean(np.square(f2_r)))),
        "direct": float(np.sqrt(np.mean(np.square(f2_d)))), "ofs": float(np.sqrt(np.mean(np.square(f2_o)))),
        "cutoff": float(np.sqrt(np.mean(np.square(f2_r)))), "over": float(np.sqrt(np.mean(np.square(f2_v)))),
    }

    chronic_share_26 = {
        d: float(sum(1 for r in rec26 if r[0] == d and r[1] == "CHRONIC_HIGH") / max(sum(1 for r in rec26 if r[0] == d), 1))
        for d in DISTRICTS
    }
    n_pat_26 = {d: int(sum(1 for r in rec26 if r[0] == d)) for d in DISTRICTS}

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "over": over, "f2": f2,
        "chronic_share_26": chronic_share_26, "n_pat_26": n_pat_26,
        "params": {
            "s36_s6_chronic": emp_tier["CHRONIC_HIGH"][6], "s36_s6_general": emp_tier["GENERAL"][6],
            "s36_s12_chronic": emp_tier["CHRONIC_HIGH"][12], "s36_s12_general": emp_tier["GENERAL"][12],
            "s36_s12_pooled": pool_ratios[12], "n_patients_2026": len(rec26),
        },
    }


def solve_step3(d3: dict) -> dict:
    main, rep, out27 = d3["main"], d3["rep"], d3["outlook_2027"]

    def _proj(beta_val, dat=main):
        out = {}
        for d in DISTRICTS:
            md = dat["d"] == d
            a_d = float(np.mean(dat["y"][md] - beta_val * dat["w"][md]))
            out[d] = float(a_d + beta_val * out27[d])
        return out

    var_u = {}
    for t in ("FIELD_PORTABLE", "REGIONAL_LAB"):
        mt = rep["tier"] == t
        var_u[t] = float(0.5 * np.var(rep["w1"][mt] - rep["w2"][mt], ddof=1))

    def _resid(dat, w_key="w", mask=None):
        if mask is None:
            mask = np.ones(len(dat["y"]), dtype=bool)
        wk, ds, tr = dat["wk"][mask], dat["d"][mask], dat["tier"][mask]
        yv, wv = dat["y"][mask], dat[w_key][mask]
        X = np.column_stack(
            [np.ones(len(yv))]
            + [(ds == d).astype(float) for d in DISTRICTS[1:]]
            + [np.cos(2 * np.pi * wk / 52.0), np.sin(2 * np.pi * wk / 52.0), (tr == "REGIONAL_LAB").astype(float)]
        )
        return yv - X @ np.linalg.lstsq(X, yv, rcond=None)[0], wv - X @ np.linalg.lstsq(X, wv, rcond=None)[0], tr

    yr_m, wr_m, tr_m = _resid(main, "w")
    var_w_pool = float(np.var(wr_m, ddof=1))
    cov_wy_pool = float(np.cov(wr_m, yr_m, ddof=1)[0, 1])
    w_port_share = float(np.mean(tr_m == "FIELD_PORTABLE"))
    var_u_pool = w_port_share * var_u["FIELD_PORTABLE"] + (1.0 - w_port_share) * var_u["REGIONAL_LAB"]
    lam_pool = max(0.05, (var_w_pool - var_u_pool) / var_w_pool)
    beta_fe_ols = cov_wy_pool / var_w_pool
    beta_mom_pool = beta_fe_ols / lam_pool

    betas_t, wts_t = [], []
    for t in ("FIELD_PORTABLE", "REGIONAL_LAB"):
        mt = tr_m == t
        vw = float(np.var(wr_m[mt], ddof=1)); cwy = float(np.cov(wr_m[mt], yr_m[mt], ddof=1)[0, 1])
        vx = max(0.05, vw - var_u[t])
        betas_t.append(cwy / vx); wts_t.append(np.sum(mt) * (vx / vw))
    beta_mom_tier = float(np.average(betas_t, weights=wts_t))

    lam_t = {t: max(0.05, (float(np.var(wr_m[tr_m == t], ddof=1)) - var_u[t]) / float(np.var(wr_m[tr_m == t], ddof=1))) for t in ("FIELD_PORTABLE", "REGIONAL_LAB")}
    x_hat = np.where(tr_m == "FIELD_PORTABLE", lam_t["FIELD_PORTABLE"] * wr_m, lam_t["REGIONAL_LAB"] * wr_m)
    beta_regcal = float(np.dot(x_hat, yr_m) / np.dot(x_hat, x_hat))

    # Plug-in Gaussian Structural EIV MLE across both platform blocks with known replicate var_u
    eiv_stats = []
    for t in ("FIELD_PORTABLE", "REGIONAL_LAB"):
        mt = tr_m == t
        eiv_stats.append((int(np.sum(mt)), float(np.sum(wr_m[mt] ** 2)), float(np.sum(wr_m[mt] * yr_m[mt])), float(np.sum(yr_m[mt] ** 2)), var_u[t]))

    def _eiv_nll(p):
        b, sx2, se2 = p[0], math.exp(p[1]), math.exp(p[2])
        tot = 0.0
        for n_t, s_ww, s_wy, s_yy, vut in eiv_stats:
            a, c, d_ = sx2 + vut, b * sx2, b * b * sx2 + se2
            det = a * d_ - c * c
            if det <= 1e-12:
                return 1e12
            tot += 0.5 * (n_t * math.log(det) + (d_ * s_ww - 2.0 * c * s_wy + a * s_yy) / det)
        return tot

    beta_eiv_mle = float(minimize(_eiv_nll, [beta_regcal, math.log(0.7), math.log(100.0)], method="BFGS").x[0])

    yr_r, w1_r, tr_r = _resid(rep, "w1")
    _, w2_r, _ = _resid(rep, "w2")
    beta_iv12 = float(np.dot(w2_r, yr_r) / np.dot(w2_r, w1_r))
    beta_iv21 = float(np.dot(w1_r, yr_r) / np.dot(w1_r, w2_r))
    beta_iv_sym = 0.5 * (beta_iv12 + beta_iv21)
    beta_comb_iv_mom = 0.70 * beta_mom_tier + 0.30 * beta_iv_sym

    # Deterministic closed-form SIMEX using exact expected attenuation curve (zero Monte Carlo noise!)
    zetas = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    b_sx = []
    for z in zetas:
        num = float(np.dot(wr_m, yr_m))
        den = float(np.dot(wr_m, wr_m) + z * (np.sum(tr_m == "FIELD_PORTABLE") * var_u["FIELD_PORTABLE"] + np.sum(tr_m == "REGIONAL_LAB") * var_u["REGIONAL_LAB"]))
        b_sx.append(num / den)
    p_inv = np.linalg.lstsq(np.column_stack([np.ones(len(zetas)), zetas]), 1.0 / np.array(b_sx), rcond=None)[0]
    beta_simex_inv = float(1.0 / max(p_inv[0] - p_inv[1], 1e-4))
    p_sx = minimize(lambda p: float(np.sum((p[0] + p[1] / np.maximum(p[2] + zetas, 0.05) - np.array(b_sx)) ** 2)), [0.0, beta_mom_pool * lam_pool, lam_pool / (1.0 - lam_pool)], method="Nelder-Mead").x
    beta_simex_nl = float(p_sx[0] + p_sx[1] / max(p_sx[2] - 1.0, 0.05))

    var_y_res = float(np.var(yr_m, ddof=1))
    sig_ey2 = max(1.0, var_y_res - beta_mom_pool * cov_wy_pool)
    delta_dem = sig_ey2 / var_u_pool
    beta_deming = float((var_y_res - delta_dem * var_w_pool + math.sqrt((var_y_res - delta_dem * var_w_pool) ** 2 + 4.0 * delta_dem * (cov_wy_pool ** 2))) / (2.0 * cov_wy_pool))
    beta_raw_mom = float(np.cov(main["w"], main["y"], ddof=1)[0, 1]) / max(0.05, float(np.var(main["w"], ddof=1)) - var_u_pool)

    def _huber_rc():
        dl = 16.0
        def fg(p):
            r = p[0] * x_hat - yr_m; ar = np.abs(r); q = ar <= dl
            return float(np.sum(np.where(q, 0.5 * r * r, dl * (ar - 0.5 * dl)))), np.array([float(np.sum(x_hat * np.where(q, r, dl * np.sign(r))))])
        return float(minimize(fg, [beta_regcal], jac=True, method="BFGS").x[0])

    def _sub_mom(mask):
        ys, ws, ts = _resid(main, "w", mask)
        vw = float(np.var(ws, ddof=1)); cwy = float(np.cov(ws, ys, ddof=1)[0, 1])
        vu = float(np.mean(ts == "FIELD_PORTABLE")) * var_u["FIELD_PORTABLE"] + float(np.mean(ts == "REGIONAL_LAB")) * var_u["REGIONAL_LAB"]
        return cwy / max(0.05, vw - vu)

    variants = {
        "V_S3_regcal_tier":  _proj(beta_regcal),
        "V_S3_mom_tier":     _proj(beta_mom_tier),
        "V_S3_mom_pool":     _proj(beta_mom_pool),
        "V_S3_eiv_mle":      _proj(beta_eiv_mle),
        "V_S3_iv_sym":       _proj(beta_iv_sym),
        "V_S3_iv_w2_on_w1":  _proj(beta_iv12),
        "V_S3_iv_w1_on_w2":  _proj(beta_iv21),
        "V_S3_comb_iv_mom":  _proj(beta_comb_iv_mom),
        "V_S3_simex_inv":    _proj(beta_simex_inv),
        "V_S3_simex_nl":     _proj(beta_simex_nl),
        "V_S3_deming":       _proj(beta_deming),
        "V_S3_raw_mom":      _proj(beta_raw_mom),
        "V_S3_huber_regcal": _proj(_huber_rc()),
        "V_S3_mom_2526":     _proj(_sub_mom(main["yr"] >= 2025)),
        "V_S3_mom_2026":     _proj(_sub_mom(main["yr"] == 2026)),
    }
    golden = variants["V_S3_regcal_tier"]

    beta_dir = float(np.cov(main["w"], main["y"], ddof=1)[0, 1] / np.var(main["w"], ddof=1))
    direct = _proj(beta_dir)
    rigorous = _proj(beta_fe_ols)
    mlab = tr_m == "REGIONAL_LAB"
    beta_lab_ols = float(np.cov(wr_m[mlab], yr_m[mlab], ddof=1)[0, 1] / np.var(wr_m[mlab], ddof=1))
    ofs = _proj(beta_lab_ols)
    beta_over = beta_lab_ols / lam_pool
    over = _proj(beta_over)

    xhat2 = np.where(tr_r == "FIELD_PORTABLE", lam_t["FIELD_PORTABLE"] * w2_r, lam_t["REGIONAL_LAB"] * w2_r)
    edges = np.quantile(xhat2, [0.0, 0.25, 0.50, 0.75, 1.0])
    edges[0] -= 1e-6; edges[-1] += 1e-6
    q_x = [float(np.mean(xhat2[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    q_y = [float(np.mean(yr_r[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    _f3 = lambda b: float(np.sqrt(np.mean([(b * q_x[q] - q_y[q]) ** 2 for q in range(4)])))
    f3 = {
        "golden": _f3(beta_regcal), "rigorous": _f3(beta_fe_ols), "direct": _f3(beta_dir),
        "ofs": _f3(beta_lab_ols), "cutoff": _f3(beta_fe_ols), "over": _f3(beta_over),
    }

    alpha_d = {d: float(np.mean(main["y"][main["d"] == d] - beta_regcal * main["w"][main["d"] == d])) for d in DISTRICTS}
    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "over": over, "f3": f3, "alpha_d": alpha_d,
        "params": {
            "beta_regcal": beta_regcal, "beta_mom_tier": beta_mom_tier, "beta_iv_sym": beta_iv_sym,
            "beta_fe_ols": beta_fe_ols, "beta_lab_ols": beta_lab_ols, "beta_over": beta_over,
            "var_u_portable": var_u["FIELD_PORTABLE"], "var_u_lab": var_u["REGIONAL_LAB"],
            "lam_portable": lam_t["FIELD_PORTABLE"], "lam_lab": lam_t["REGIONAL_LAB"], "lam_pool": lam_pool,
        },
    }


def _make_bands(g_map, var_maps, pad_floor=0.50, tot_pad_floor=1.20):
    bands = {}
    for d in DISTRICTS:
        vs = [m[d] for m in var_maps]
        lo, hi = min(vs + [g_map[d]]), max(vs + [g_map[d]])
        pad = max(0.25 * (hi - lo), pad_floor)
        bands[d] = [round(lo - pad, 3), round(hi + pad, 3)]
    tots = [sum(m[d] for d in DISTRICTS) / len(DISTRICTS) for m in var_maps]
    gt = sum(g_map[d] for d in DISTRICTS) / len(DISTRICTS)
    lo_t, hi_t = min(tots + [gt]), max(tots + [gt])
    pad_t = max(0.25 * (hi_t - lo_t), tot_pad_floor)
    bands["MEAN_6_DISTRICTS"] = [round(lo_t - pad_t, 3), round(hi_t + pad_t, 3)]
    return bands


def solve_all(target_dir: str, dedup: bool = True) -> dict:
    data = load_data(target_dir, dedup=dedup)
    line = data["policy"]["line_alert"]
    r1 = solve_step1(data["s1"])
    r2 = solve_step2(data["s2"])
    r3 = solve_step3(data["s3"])
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_tot = combine_tot(g1, g2, g3)
    gold_tiers = call_dict(gold_tot, line)
    ranked = sorted(DISTRICTS, key=lambda d: (-gold_tot[d], d))

    s1_bands = _make_bands(g1, list(r1["variants"].values()), 0.50, 1.00)
    s2_bands = _make_bands(g2, list(r2["variants"].values()), 0.50, 1.00)
    s3_bands = _make_bands(g3, list(r3["variants"].values()), 0.50, 1.20)

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_tot(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_dict(nm, line) != gold_tiers:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(abs(nm[d] - line) for d in DISTRICTS))

    gen_s1 = {d: 0.70 * r1["direct"][d] + 0.30 * g1[d] for d in DISTRICTS}
    gen_s2 = {d: 0.70 * r2["direct"][d] + 0.30 * g2[d] for d in DISTRICTS}
    gen_s3 = {d: 0.70 * r3["direct"][d] + 0.30 * g3[d] for d in DISTRICTS}
    hedge_s1 = {d: 0.50 * r1["rigorous"][d] + 0.50 * g1[d] for d in DISTRICTS}
    hedge_s2 = {d: 0.50 * r2["rigorous"][d] + 0.50 * g2[d] for d in DISTRICTS}
    hedge_s3 = {d: 0.50 * r3["rigorous"][d] + 0.50 * g3[d] for d in DISTRICTS}

    def _route(m1, m2, m3):
        nm = combine_tot(m1, m2, m3)
        return {"s1": m1, "s2": m2, "s3": m3, "tot": nm, "tiers": call_dict(nm, line)}

    routes = {
        "direct": _route(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "ofs_S1": _route(r1["ofs"], g2, g3),
        "ofs_S2": _route(g1, r2["ofs"], g3),
        "ofs_S3": _route(g1, g2, r3["ofs"]),
        "over_S1": _route(r1["over"], g2, g3),
        "over_S2": _route(g1, r2["over"], g3),
        "over_S3": _route(g1, g2, r3["over"]),
        "cutoff": _route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff_pool_all": _route(r1["ofs"], r2["ofs"], r3["ofs"]),
        "generous": _route(gen_s1, gen_s2, gen_s3),
        "hedge": _route(hedge_s1, hedge_s2, hedge_s3),
    }

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        k = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[k] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    # Perturbation stress tests (+/-5% threshold or +/-5% component scale)
    perts = []
    for lbl, l_alt, m1, m2, m3 in [
        ("threshold_86", 86.0, g1, g2, g3),
        ("threshold_94", 94.0, g1, g2, g3),
        ("s1_scale_095", line, {d: 0.95 * g1[d] for d in DISTRICTS}, g2, g3),
        ("s1_scale_105", line, {d: 1.05 * g1[d] for d in DISTRICTS}, g2, g3),
        ("s2_scale_095", line, g1, {d: 0.95 * g2[d] for d in DISTRICTS}, g3),
        ("s2_scale_105", line, g1, {d: 1.05 * g2[d] for d in DISTRICTS}, g3),
        ("s3_scale_095", line, g1, g2, {d: 0.95 * g3[d] for d in DISTRICTS}),
        ("s3_scale_105", line, g1, g2, {d: 1.05 * g3[d] for d in DISTRICTS}),
    ]:
        nm = combine_tot(m1, m2, m3)
        ans = call_dict(nm, l_alt)
        perts.append({"name": lbl, "same_call": ans == gold_tiers, "answer": ans})

    return {
        "data": data, "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3,
        "gold_tot": gold_tot, "gold_tiers": gold_tiers, "ranked": ranked,
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "cart_n": len(v1n) * len(v2n) * len(v3n), "cart_flips": cart_flips, "cart_min_margin": cart_min_margin,
        "routes": routes, "lattice": lattice, "perturbations": perts,
    }
