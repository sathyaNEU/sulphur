#!/usr/bin/env python3
"""
Blind data-only analysis engine for ag_task11 v3 (Solterra Iberica de Bebidas S.A., Spain).
Reads strictly from target/ files with zero imports from core.py or pack.py.
"""
from __future__ import annotations

import csv
import datetime as dt
import itertools
import math
import os

import numpy as np
import openpyxl
from scipy.optimize import minimize

REGIONS = ("MADR-CEN", "BARC-CAT", "VALE-LEV", "SEVI-AND", "BILB-EUS", "VIGO-GAL")
SKUS = ("CAPSULE_ESPRESSO", "WHOLE_BEAN_ROAST", "COLD_BREW_RTD")
TIERS = ("HYPERMARKET", "SUPERMARKET", "CONVENIENCE")
LINE_EURK = 180.0


def parse_mixed_date(raw: str) -> tuple[dt.date, bool]:
    s = str(raw).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d)), True
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d)), False


def _read_xlsx_dicts(path: str, sheet_name: str | None = None) -> list[dict]:
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet_name] if sheet_name else wb.active
    rows = list(ws.iter_rows(values_only=True))
    hdr = [str(x) for x in rows[0]]
    return [dict(zip(hdr, r)) for r in rows[1:] if any(v is not None for v in r)]


def _read_csv_dedup(path: str, id_col: str, date_col: str, reg_col: str, xwalk: dict[str, str]):
    raw_n = 0
    seen = set()
    slash_n = 0
    legacy_n = 0
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            raw_n += 1
            oid = row[id_col].strip()
            if oid in seen:
                continue
            seen.add(oid)
            d_obj, is_sl = parse_mixed_date(row[date_col])
            if is_sl:
                slash_n += 1
            rc = row[reg_col].strip()
            if rc in xwalk:
                rc = xwalk[rc]
                legacy_n += 1
            row["_date"] = d_obj
            row["_region"] = rc
            out.append(row)
    return out, {"raw": raw_n, "clean": len(out), "dups": raw_n - len(out), "slash": slash_n, "legacy": legacy_n}


def _huber_fit(X: np.ndarray, y: np.ndarray, delta: float) -> np.ndarray:
    b0 = np.linalg.lstsq(X, y, rcond=None)[0]
    def fg(p):
        r = X @ p - y
        ar = np.abs(r)
        q = ar <= delta
        return float(np.sum(np.where(q, 0.5 * r * r, delta * (ar - 0.5 * delta)))), X.T @ np.where(q, r, delta * np.sign(r))
    return minimize(fg, b0, jac=True, method="BFGS").x


def _fit_logit(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    def nll(b):
        z = np.clip(X @ b, -20, 20)
        p = 1.0 / (1.0 + np.exp(-z))
        return float(-np.sum(y * np.log(p + 1e-12) + (1.0 - y) * np.log(1.0 - p + 1e-12))), X.T @ (p - y)
    return minimize(nll, np.zeros(X.shape[1]), jac=True, method="BFGS").x


def classify_region(val: float, line: float = LINE_EURK) -> str:
    return "AUTHORIZE_ROLLOUT" if float(val) >= float(line) else "HOLD_CAMPAIGN"


def run_analysis(target_dir: str) -> dict:
    # 1. Crosswalk
    xwalk, reg_names, hubs = {}, {}, {}
    with open(os.path.join(target_dir, "region_code_crosswalk.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            xwalk[row["legacy_region_code"].strip()] = row["canonical_region_code"].strip()
            reg_names[row["canonical_region_code"].strip()] = row["region_name"].strip()
            hubs[row["canonical_region_code"].strip()] = row["sales_hub"].strip()

    # 2. Roster & 2027 Active Plans
    roster_all = _read_xlsx_dicts(os.path.join(target_dir, "commercial_region_roster_2027.xlsx"), "Region_Roster_2027")
    roster_act = [r for r in roster_all if r["status"] == "ACTIVE_2027"]
    line_eurk = float(roster_act[0]["authorization_threshold_eur_k"])

    s1_plan_all = _read_xlsx_dicts(os.path.join(target_dir, "ctv_rollout_plan_2027.xlsx"), "CTV_Rollout_2027")
    s1_plan = {r["region_code"]: {"n_cl": int(r["planned_ctv_clusters_2027"]),
                                  "age0": int(r["cohort_active_months_jan2027"]),
                                  "media_fee": float(r["annual_ctv_media_fee_eur_k"])}
               for r in s1_plan_all if r["status"] == "ACTIVE_2027"}

    sku_cost_all = _read_xlsx_dicts(os.path.join(target_dir, "coffee_sku_cost_schedule_2027.xlsx"), "SKU_Cost_Schedule_2027")
    sku_cost_act = {r["sku_code"]: {"p0": float(r["reference_list_price_eur"]), "cost": float(r["unit_variable_cost_eur"])}
                    for r in sku_cost_all if r["status"] == "ACTIVE_2027"}
    p0_vec = np.array([sku_cost_act[sk]["p0"] for sk in SKUS])
    cost_vec = np.array([sku_cost_act[sk]["cost"] for sk in SKUS])

    s2_plan_all = _read_xlsx_dicts(os.path.join(target_dir, "sku_campaign_pricing_plan_2027.xlsx"), "Pricing_Plan_2027")
    s2_plan_raw = {(r["region_code"], r["sku_code"]): (float(r["baseline_12wk_packs_k"]), float(r["planned_2027_price_eur"]))
                   for r in s2_plan_all if r["status"] == "ACTIVE_2027"}
    s2_plan = {
        r: {"q0": [s2_plan_raw[(r, sk)][0] for sk in SKUS],
            "p27": [s2_plan_raw[(r, sk)][1] for sk in SKUS],
            "pr": [s2_plan_raw[(r, sk)][1] / sku_cost_act[sk]["p0"] for sk in SKUS]}
        for r in REGIONS
    }

    s3_plan_all = _read_xlsx_dicts(os.path.join(target_dir, "digital_audience_plan_2027.xlsx"), "Digital_Audience_2027")
    s3_plan = {r["region_code"]: {"hh_k": float(r["addressable_households_k"]),
                                  "margin_hh": float(r["margin_per_adopted_hh_eur"]),
                                  "scale_eurk": float(r["addressable_households_k"]) * float(r["margin_per_adopted_hh_eur"])}
               for r in s3_plan_all if r["status"] == "ACTIVE_2027"}

    # 3. Clean transactional CSV logs
    s1_rows, c_s1 = _read_csv_dedup(os.path.join(target_dir, "ctv_regional_panel_2024_2026.csv"),
                                    "ctv_obs_id", "month_end_date", "region_code", xwalk)
    s2_rows, c_s2 = _read_csv_dedup(os.path.join(target_dir, "weekly_sku_price_volume_2024_2026.csv"),
                                    "pos_row_id", "week_end_date", "region_code", xwalk)
    s3_rows, c_s3 = _read_csv_dedup(os.path.join(target_dir, "shopper_campaign_panel_2025_2026.csv"),
                                    "panel_record_id", "exposure_date", "region_code", xwalk)

    # ---------------- STEP 1: Staggered Connected-TV Dynamic Brand-Equity Lift ----------------
    # Sort strictly by (store_cluster_id, month_end_date) for exact balanced 180 x 36 panel
    s1_rows.sort(key=lambda r: (int(r["store_cluster_id"].split("-")[1]), r["_date"]))
    cid1 = np.array([int(r["store_cluster_id"].split("-")[1]) for r in s1_rows])
    reg1 = np.array([r["_region"] for r in s1_rows], dtype=object)
    t1 = np.array([(r["_date"].year - 2024) * 12 + (r["_date"].month - 1) for r in s1_rows])
    tr1 = np.array([int(r["ctv_active_flag"]) for r in s1_rows])
    y1 = np.array([float(r["cluster_margin_eur_k"]) for r in s1_rows])

    # Infer exact first active month t0 per cluster purely from ctv_active_flag!
    c_t0 = {}
    for c_i in np.unique(cid1):
        mc = (cid1 == c_i) & (tr1 == 1)
        c_t0[int(c_i)] = int(np.min(t1[mc])) if np.any(mc) else 999
    t0_1 = np.array([c_t0[int(c)] for c in cid1])
    tau1 = np.where(t0_1 < 999, t1 - t0_1, -999)

    def _est_s1(max_t: int = 35, control_mode: str = "never", smooth: str = "bins_q", reg_mask=None, robust: str = "mean"):
        m_all = (t1 <= max_t) if reg_mask is None else ((t1 <= max_t) & reg_mask)
        c_pre = {}
        for c_id in np.unique(cid1[m_all]):
            mc = (cid1 == c_id) & (t1 < 3)
            c_pre[int(c_id)] = float(np.mean(y1[mc]))
        dy = np.array([y1[i] - c_pre.get(int(cid1[i]), 0.0) for i in range(len(y1))])
        ctrl_t = np.zeros(max_t + 1)
        for tt in range(max_t + 1):
            mc = (m_all & (t1 == tt) & (t0_1 == 999)) if control_mode == "never" else (m_all & (t1 == tt) & (t0_1 > tt))
            vals = dy[mc]
            ctrl_t[tt] = float(np.median(vals)) if robust == "median" else float(np.mean(vals))
        m_tr = m_all & (tr1 == 1)
        taus_o = tau1[m_tr]
        eff_o = dy[m_tr] - ctrl_t[t1[m_tr]]

        if smooth == "exact_tau":
            mtau = int(np.max(taus_o))
            tbl = {tv: (float(np.median(eff_o[taus_o == tv])) if robust == "median" else float(np.mean(eff_o[taus_o == tv])))
                   for tv in range(mtau + 1) if np.any(taus_o == tv)}
            fn = lambda tv: tbl.get(min(tv, mtau), tbl[mtau])
            bvals_out = [tbl[k] for k in sorted(tbl)]
        elif smooth == "bins4":
            bins = [(0, 5), (6, 11), (12, 17), (18, 999)]
            bvals = [float(np.median(eff_o[(taus_o >= lo) & (taus_o <= hi)])) if robust == "median"
                     else float(np.mean(eff_o[(taus_o >= lo) & (taus_o <= hi)])) for lo, hi in bins]
            def fn(tv):
                for (lo, hi), bv in zip(bins, bvals):
                    if lo <= tv <= hi:
                        return bv
                return bvals[-1]
            bvals_out = bvals
        elif smooth == "bins_q":
            bins = [(0, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 17), (18, 20), (21, 999)]
            bvals = []
            for lo, hi in bins:
                mv = (taus_o >= lo) & (taus_o <= hi)
                bvals.append(float(np.mean(eff_o[mv])) if np.any(mv) else bvals[-1])
            def fn(tv):
                for (lo, hi), bv in zip(bins, bvals):
                    if lo <= tv <= hi:
                        return bv
                return bvals[-1]
            bvals_out = bvals
        elif smooth == "piecewise_lin":
            tvc = np.minimum(taus_o, 24).astype(float)
            X = np.column_stack([np.ones(len(tvc)), tvc, np.maximum(0.0, tvc - 6.0), np.maximum(0.0, tvc - 12.0), np.maximum(0.0, tvc - 18.0)])
            coef = np.linalg.lstsq(X, eff_o, rcond=None)[0]
            fn = lambda tv: float(coef[0] + coef[1]*min(tv, 24) + coef[2]*max(0.0, min(tv, 24)-6) + coef[3]*max(0.0, min(tv, 24)-12) + coef[4]*max(0.0, min(tv, 24)-18))
            bvals_out = list(coef)
        elif smooth == "poly3":
            tvc = np.minimum(taus_o, 24).astype(float) / 12.0
            X = np.column_stack([np.ones(len(tvc)), tvc, tvc**2, tvc**3])
            coef = np.linalg.lstsq(X, eff_o, rcond=None)[0]
            fn = lambda tv: float(coef[0] + coef[1]*(min(tv, 24)/12.0) + coef[2]*(min(tv, 24)/12.0)**2 + coef[3]*(min(tv, 24)/12.0)**3)
            bvals_out = list(coef)
        elif smooth == "exp_sat":
            tvf = taus_o.astype(float)
            best_sse, best_p = 1e18, None
            for lam in np.linspace(5.0, 16.0, 23):
                g1_c = 1.0 - np.exp(-tvf / lam)
                g2_c = np.maximum(0.0, tvf - 6.0) / (np.maximum(0.0, tvf - 6.0) + 6.0)
                X = np.column_stack([np.ones(len(tvf)), g1_c, g2_c])
                c = np.linalg.lstsq(X, eff_o, rcond=None)[0]
                sse = float(np.sum((eff_o - X @ c) ** 2))
                if sse < best_sse:
                    best_sse, best_p = sse, (lam, c)
            lb, cb = best_p
            fn = lambda tv: float(cb[0] + cb[1]*(1.0 - math.exp(-min(tv, 26)/lb)) + cb[2]*(max(0.0, min(tv, 26)-6.0)/(max(0.0, min(tv, 26)-6.0)+6.0)))
            bvals_out = [lb] + list(cb)
        else:
            bins = [(0, 5), (6, 11), (12, 17), (18, 999)]
            bvals = []
            for lo, hi in bins:
                num, den = 0.0, 0
                for w_t0 in (3, 15, 24):
                    mw = m_tr & (t0_1 == w_t0) & (tau1 >= lo) & (tau1 <= hi)
                    if np.any(mw):
                        nw = int(np.sum(mw))
                        num += nw * float(np.mean(dy[mw] - ctrl_t[t1[mw]]))
                        den += nw
                bvals.append(num / max(den, 1))
            def fn(tv):
                for (lo, hi), bv in zip(bins, bvals):
                    if lo <= tv <= hi:
                        return bv
                return bvals[-1]
            bvals_out = bvals

        out = {r: float(s1_plan[r]["n_cl"] * sum(fn(s1_plan[r]["age0"] + m) for m in range(12)) - s1_plan[r]["media_fee"]) for r in REGIONS}
        return out, fn, bvals_out

    def _twfe_es():
        bins = [(0, 5), (6, 11), (12, 17), (18, 999)]
        Z = np.column_stack([((tr1 == 1) & (tau1 >= lo) & (tau1 <= hi)).astype(float) for lo, hi in bins])
        Ym = y1.reshape(180, 36)
        Ydm = (Ym - Ym.mean(axis=1, keepdims=True) - Ym.mean(axis=0, keepdims=True) + Ym.mean()).ravel()
        Zdm = np.zeros_like(Z)
        for j in range(Z.shape[1]):
            zm = Z[:, j].reshape(180, 36)
            Zdm[:, j] = (zm - zm.mean(axis=1, keepdims=True) - zm.mean(axis=0, keepdims=True) + zm.mean()).ravel()
        coef = np.linalg.lstsq(Zdm, Ydm, rcond=None)[0]
        def fn(tv):
            for (lo, hi), bv in zip(bins, coef):
                if lo <= tv <= hi:
                    return float(bv)
            return float(coef[-1])
        return {r: float(s1_plan[r]["n_cl"] * sum(fn(s1_plan[r]["age0"] + m) for m in range(12)) - s1_plan[r]["media_fee"]) for r in REGIONS}

    g1, fn_g1, q_bins_g1 = _est_s1(35, "never", "bins_q")
    s1_4bin, _, b4_g1 = _est_s1(35, "never", "bins4")
    s1_variants = {
        "V_S1_cs_never_q": g1,
        "V_S1_cs_notyet_q": _est_s1(35, "notyet", "bins_q")[0],
        "V_S1_cs_never_exact": _est_s1(35, "never", "exact_tau")[0],
        "V_S1_cs_notyet_exact": _est_s1(35, "notyet", "exact_tau")[0],
        "V_S1_cs_never_4bin": s1_4bin,
        "V_S1_cs_notyet_4bin": _est_s1(35, "notyet", "bins4")[0],
        "V_S1_cs_never_med": _est_s1(35, "never", "exact_tau", robust="median")[0],
        "V_S1_cs_notyet_med": _est_s1(35, "notyet", "bins4", robust="median")[0],
        "V_S1_sun_abraham": _est_s1(35, "never", "sun_abraham")[0],
        "V_S1_piecewise_lin": _est_s1(35, "never", "piecewise_lin")[0],
        "V_S1_poly3_curve": _est_s1(35, "never", "poly3")[0],
        "V_S1_exp_sat": _est_s1(35, "never", "exp_sat")[0],
        "V_S1_twfe_es_4bin": _twfe_es(),
        "V_S1_cs_no_barc": _est_s1(35, "never", "bins_q", reg_mask=(reg1 != "BARC-CAT"))[0],
    }

    # Wrong S1 shortcuts
    Ym = y1.reshape(180, 36)
    Dm = tr1.astype(float).reshape(180, 36)
    Ydm = (Ym - Ym.mean(axis=1, keepdims=True) - Ym.mean(axis=0, keepdims=True) + Ym.mean()).ravel()
    Ddm = (Dm - Dm.mean(axis=1, keepdims=True) - Dm.mean(axis=0, keepdims=True) + Dm.mean()).ravel()
    beta_twfe = float(np.dot(Ddm, Ydm) / np.dot(Ddm, Ddm))
    s1_rigorous = {r: float(s1_plan[r]["n_cl"] * 12.0 * beta_twfe - s1_plan[r]["media_fee"]) for r in REGIONS}

    c_pre_all = {int(c_id): float(np.mean(y1[(cid1 == c_id) & (t1 < 3)])) for c_id in np.unique(cid1)}
    dy_all = np.array([y1[i] - c_pre_all[int(cid1[i])] for i in range(len(y1))])
    ctrl_all = np.array([float(np.mean(dy_all[(t1 == tt) & (t0_1 == 999)])) for tt in range(36)])
    beta_pool = float(np.mean((dy_all - ctrl_all[t1])[tr1 == 1]))
    s1_direct = {r: float(s1_plan[r]["n_cl"] * 12.0 * beta_pool - s1_plan[r]["media_fee"]) for r in REGIONS}
    b_e = float(np.mean((dy_all - ctrl_all[t1])[(tr1 == 1) & (tau1 < 6)]))
    b_p6 = float(np.mean((dy_all - ctrl_all[t1])[(tr1 == 1) & (tau1 >= 6)]))
    s1_ofs = {r: float(s1_plan[r]["n_cl"] * sum(b_e if (s1_plan[r]["age0"] + m) < 6 else b_p6 for m in range(12)) - s1_plan[r]["media_fee"]) for r in REGIONS}
    b_mat = float(np.mean((dy_all - ctrl_all[t1])[(tr1 == 1) & (tau1 >= 18)]))
    s1_over = {r: float(s1_plan[r]["n_cl"] * 12.0 * b_mat - s1_plan[r]["media_fee"]) for r in REGIONS}

    # F1 out-of-time (train 2024-2025, score 2026 wave-month lifts)
    _, fn_tr1, _ = _est_s1(23, "never", "piecewise_lin")
    Yt1, Dt1 = Ym[:, :24], Dm[:, :24]
    b_twfe_tr = float(np.dot((Dt1 - Dt1.mean(1, keepdims=True) - Dt1.mean(0, keepdims=True) + Dt1.mean()).ravel(),
                             (Yt1 - Yt1.mean(1, keepdims=True) - Yt1.mean(0, keepdims=True) + Yt1.mean()).ravel())
                      / np.sum((Dt1 - Dt1.mean(1, keepdims=True) - Dt1.mean(0, keepdims=True) + Dt1.mean()) ** 2))
    m_tr24 = (t1 <= 23) & (tr1 == 1)
    b_pool_tr = float(np.mean((dy_all - ctrl_all[t1])[m_tr24]))
    b_e_tr = float(np.mean((dy_all - ctrl_all[t1])[m_tr24 & (tau1 < 6)]))
    b_p_tr = float(np.mean((dy_all - ctrl_all[t1])[m_tr24 & (tau1 >= 6)]))
    b_mat_tr = float(np.mean((dy_all - ctrl_all[t1])[m_tr24 & (tau1 >= 15)]))
    eg1, er1, ed1, eo1, ev1 = [], [], [], [], []
    for tt in range(24, 36):
        for w_t0 in (3, 15, 24):
            mw = (t1 == tt) & (t0_1 == w_t0)
            y_o = float(np.mean(dy_all[mw]) - ctrl_all[tt])
            tv = tt - w_t0
            eg1.append(fn_tr1(tv) - y_o); er1.append(b_twfe_tr - y_o); ed1.append(b_pool_tr - y_o)
            eo1.append((b_e_tr if tv < 6 else b_p_tr) - y_o); ev1.append(b_mat_tr - y_o)
    f1_rmse = {
        "golden": float(np.sqrt(np.mean(np.square(eg1)))), "rigorous": float(np.sqrt(np.mean(np.square(er1)))),
        "direct": float(np.sqrt(np.mean(np.square(ed1)))), "ofs": float(np.sqrt(np.mean(np.square(eo1)))),
        "over": float(np.sqrt(np.mean(np.square(ev1)))), "n_eval": len(eg1),
    }

    # ---------------- STEP 2: Coordinated Multi-Line Substitute Cross-Price Demand Matrix ----------------
    yr2 = np.array([r["_date"].year for r in s2_rows])
    woy2 = np.array([min(51, (r["_date"] - dt.date(r["_date"].year, 1, 7)).days // 7) for r in s2_rows])
    reg2 = np.array([r["_region"] for r in s2_rows], dtype=object)
    tier2 = np.array([r["store_tier"].strip() for r in s2_rows], dtype=object)
    sku2 = np.array([r["sku_code"].strip() for r in s2_rows], dtype=object)
    lp2 = np.column_stack([
        np.log(np.array([float(r["capsule_price_eur"]) for r in s2_rows]) / p0_vec[0]),
        np.log(np.array([float(r["whole_bean_price_eur"]) for r in s2_rows]) / p0_vec[1]),
        np.log(np.array([float(r["cold_brew_price_eur"]) for r in s2_rows]) / p0_vec[2]),
    ])
    qty2 = np.array([float(r["packs_sold_k"]) for r in s2_rows])
    lq2 = np.log(qty2)
    jnt2 = np.array([1 if r["promo_campaign_type"].strip() == "BUNDLE_TRIAL_2026" else 0 for r in s2_rows])

    def _fit_s2(mask=None, robust="ols", ridge=0.0, seas=True, symmetric=False, exclude_joint=False):
        if mask is None:
            mask = np.ones(len(qty2), dtype=bool)
        if exclude_joint:
            mask = mask & (jnt2 == 0)
        E_hat = np.zeros((3, 3))
        for j, sk in enumerate(SKUS):
            ms = mask & (sku2 == sk)
            fe = [((reg2[ms] == r) & (tier2[ms] == tr_u)).astype(float) for r in REGIONS for tr_u in TIERS]
            cols = fe + [lp2[ms, 0], lp2[ms, 1], lp2[ms, 2]]
            if seas:
                cols += [np.sin(2 * np.pi * woy2[ms] / 52.0), np.cos(2 * np.pi * woy2[ms] / 52.0)]
            X = np.column_stack(cols)
            y = lq2[ms]
            nfe = len(fe)
            if robust == "huber":
                coef = _huber_fit(X, y, 0.08)
            elif robust == "wls":
                w = np.sqrt(qty2[ms])
                coef = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
            elif ridge > 0:
                pen = np.zeros(X.shape[1]); pen[nfe:nfe + 3] = ridge
                coef = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ y)
            else:
                coef = np.linalg.lstsq(X, y, rcond=None)[0]
            E_hat[j, :] = coef[nfe:nfe + 3]
        if symmetric:
            for a in range(3):
                for b in range(a + 1, 3):
                    avg = 0.5 * (E_hat[a, b] + E_hat[b, a])
                    E_hat[a, b] = E_hat[b, a] = avg
        out = {}
        for r in REGIONS:
            pr, q0, pnew = np.array(s2_plan[r]["pr"]), np.array(s2_plan[r]["q0"]), np.array(s2_plan[r]["p27"])
            lpr = np.log(pr)
            out[r] = float(sum(q0[j] * math.exp(float(E_hat[j] @ lpr)) * (pnew[j] - cost_vec[j]) for j in range(3)))
        return out, E_hat

    g2, E_g = _fit_s2(None, "ols", seas=True)
    s2_variants = {
        "V_S2_loglog_ols": g2,
        "V_S2_loglog_noseas": _fit_s2(None, "ols", seas=False)[0],
        "V_S2_loglog_huber": _fit_s2(None, "huber", seas=True)[0],
        "V_S2_loglog_wls": _fit_s2(None, "wls", seas=True)[0],
        "V_S2_loglog_ridge": _fit_s2(None, "ols", ridge=0.5, seas=True)[0],
        "V_S2_loglog_sym": _fit_s2(None, "ols", seas=True, symmetric=True)[0],
        "V_S2_no_joint_ols": _fit_s2(None, "ols", seas=True, exclude_joint=True)[0],
        "V_S2_yr2425_only": _fit_s2(yr2 <= 2025, "ols", seas=True)[0],
        "V_S2_yr2526_only": _fit_s2(yr2 >= 2025, "ols", seas=True)[0],
        "V_S2_yr2026_only": _fit_s2(yr2 == 2026, "ols", seas=True)[0],
        "V_S2_hyper_super": _fit_s2(tier2 != "CONVENIENCE", "ols", seas=True)[0],
        "V_S2_no_vale_fit": _fit_s2(reg2 != "VALE-LEV", "ols", seas=True)[0],
        "V_S2_no_bilb_fit": _fit_s2(reg2 != "BILB-EUS", "ols", seas=True)[0],
        "V_S2_huber_sym": _fit_s2(None, "huber", seas=True, symmetric=True)[0],
    }

    e_own_nj, e_own_full = np.zeros(3), np.zeros(3)
    for j, sk in enumerate(SKUS):
        for arr_out, m_base in [(e_own_nj, (sku2 == sk) & (jnt2 == 0)), (e_own_full, sku2 == sk)]:
            fe = [((reg2[m_base] == r) & (tier2[m_base] == tr_u)).astype(float) for r in REGIONS for tr_u in TIERS]
            X = np.column_stack(fe + [lp2[m_base, j], np.sin(2 * np.pi * woy2[m_base] / 52.0), np.cos(2 * np.pi * woy2[m_base] / 52.0)])
            arr_out[j] = float(np.linalg.lstsq(X, lq2[m_base], rcond=None)[0][len(fe)])

    def _eval_diag(ed):
        return {r: float(sum(s2_plan[r]["q0"][j] * math.exp(ed[j] * math.log(s2_plan[r]["pr"][j])) * (s2_plan[r]["p27"][j] - cost_vec[j]) for j in range(3))) for r in REGIONS}

    s2_direct = _eval_diag(e_own_nj)
    s2_rigorous = _eval_diag(e_own_full)
    s2_ofs = _eval_diag(0.70 * e_own_full)
    s2_over = _eval_diag(np.zeros(3))

    # F2 out-of-time (train 2024-2025, score 2026 BUNDLE_TRIAL_2026 weeks in log-vol * 100 pp)
    m2_tr = yr2 <= 2025
    eg2, er2, ed2, eo2, ev2 = [], [], [], [], []
    for j, sk in enumerate(SKUS):
        mt = m2_tr & (sku2 == sk)
        fe_tr = [((reg2[mt] == r) & (tier2[mt] == tr_u)).astype(float) for r in REGIONS for tr_u in TIERS]
        s_tr, c_tr = np.sin(2 * np.pi * woy2[mt] / 52.0), np.cos(2 * np.pi * woy2[mt] / 52.0)
        cg = np.linalg.lstsq(np.column_stack(fe_tr + [lp2[mt, 0], lp2[mt, 1], lp2[mt, 2], s_tr, c_tr]), lq2[mt], rcond=None)[0]
        co = np.linalg.lstsq(np.column_stack(fe_tr + [lp2[mt, j], s_tr, c_tr]), lq2[mt], rcond=None)[0]
        cz = np.linalg.lstsq(np.column_stack(fe_tr + [s_tr, c_tr]), lq2[mt], rcond=None)[0]
        mte = (jnt2 == 1) & (sku2 == sk)
        fe_te = [((reg2[mte] == r) & (tier2[mte] == tr_u)).astype(float) for r in REGIONS for tr_u in TIERS]
        s_te, c_te = np.sin(2 * np.pi * woy2[mte] / 52.0), np.cos(2 * np.pi * woy2[mte] / 52.0)
        yg = np.column_stack(fe_te + [lp2[mte, 0], lp2[mte, 1], lp2[mte, 2], s_te, c_te]) @ cg
        yo_p = np.column_stack(fe_te + [lp2[mte, j], s_te, c_te]) @ co
        co_o = co.copy(); co_o[len(fe_tr)] *= 0.70
        yofs = np.column_stack(fe_te + [lp2[mte, j], s_te, c_te]) @ co_o
        yz = np.column_stack(fe_te + [s_te, c_te]) @ cz
        ya = lq2[mte]
        eg2.extend(100.0 * (yg - ya)); er2.extend(100.0 * (yo_p - ya)); ed2.extend(100.0 * (yo_p - ya))
        eo2.extend(100.0 * (yofs - ya)); ev2.extend(100.0 * (yz - ya))
    f2_rmse = {
        "golden": float(np.sqrt(np.mean(np.square(eg2)))), "rigorous": float(np.sqrt(np.mean(np.square(er2)))),
        "direct": float(np.sqrt(np.mean(np.square(ed2)))), "ofs": float(np.sqrt(np.mean(np.square(eo2)))),
        "over": float(np.sqrt(np.mean(np.square(ev2)))), "n_eval": len(eg2),
    }

    # ---------------- STEP 3: Unlabelled Prior-Shift Digital Conversion ----------------
    yr3 = np.array([r["_date"].year for r in s3_rows])
    reg3 = np.array([r["_region"] for r in s3_rows], dtype=object)
    arm3 = np.array([1 if r["campaign_arm"].strip() == "TREATMENT" else 0 for r in s3_rows])
    x1_3 = np.array([float(r["basket_affinity_z"]) for r in s3_rows])
    x2_3 = np.array([float(r["category_velocity_z"]) for r in s3_rows])
    obs3 = np.array([1 if r["receipt_scan_status"].strip() == "SCANNED" else 0 for r in s3_rows])
    yobs3 = np.array([int(r["reported_adopted_flag"]) if r["reported_adopted_flag"].strip() != "" else -1 for r in s3_rows])
    X3 = np.column_stack([x1_3, x2_3])

    def _mvn_logpdf(X, mu, cov):
        d = X.shape[1]
        diff = X - mu
        inv = np.linalg.inv(cov + 1e-6 * np.eye(d))
        _, logdet = np.linalg.slogdet(cov + 1e-6 * np.eye(d))
        return -0.5 * (d * math.log(2 * math.pi) + logdet + np.sum((diff @ inv) * diff, axis=1))

    def _fit_s3(mask=None, method="gmm_em", per_arm_cal=True):
        if mask is None:
            mask = np.ones(len(obs3), dtype=bool)
        def _cal(av):
            mc = mask & (obs3 == 1) & ((arm3 == av) if per_arm_cal else np.ones(len(obs3), dtype=bool))
            F1, F0 = X3[mc & (yobs3 == 1)], X3[mc & (yobs3 == 0)]
            m1, m0 = F1.mean(axis=0), F0.mean(axis=0)
            c1, c0 = np.cov(F1.T), np.cov(F0.T)
            if method == "pooled_cov_em":
                cp = 0.5 * (c1 + c0)
                c1, c0 = cp, cp
            return m1, m0, c1, c0, F1, F0
        cal = {0: _cal(0), 1: _cal(1)}
        out, pi_map = {}, {}
        for r in REGIONS:
            pis = {}
            for av in (0, 1):
                m_ra = mask & (reg3 == r) & (arm3 == av)
                Fra = X3[m_ra]
                m1, m0, c1, c0, F1, F0 = cal[av]
                if method in ("gmm_em", "pooled_cov_em"):
                    lp1, lp0 = _mvn_logpdf(Fra, m1, c1), _mvn_logpdf(Fra, m0, c0)
                    pi = 0.25
                    for _ in range(40):
                        a1, a0 = math.log(max(pi, 1e-6)) + lp1, math.log(max(1.0 - pi, 1e-6)) + lp0
                        mx = np.maximum(a1, a0)
                        w1 = np.exp(a1 - mx) / (np.exp(a1 - mx) + np.exp(a0 - mx))
                        pi = float(np.clip(np.mean(w1), 0.01, 0.99))
                    pis[av] = pi
                elif method == "gmm_em_unlab":
                    mu_m, ml_m = m_ra & (obs3 == 0), m_ra & (obs3 == 1)
                    Fu = X3[mu_m]
                    lp1, lp0 = _mvn_logpdf(Fu, m1, c1), _mvn_logpdf(Fu, m0, c0)
                    pi_u = 0.20
                    for _ in range(40):
                        a1, a0 = math.log(max(pi_u, 1e-6)) + lp1, math.log(max(1.0 - pi_u, 1e-6)) + lp0
                        mx = np.maximum(a1, a0)
                        w1 = np.exp(a1 - mx) / (np.exp(a1 - mx) + np.exp(a0 - mx))
                        pi_u = float(np.clip(np.mean(w1), 0.01, 0.99))
                    pis[av] = (float(np.sum(yobs3[ml_m])) + pi_u * int(np.sum(mu_m))) / (int(np.sum(ml_m)) + int(np.sum(mu_m)))
                elif method == "moment_ols":
                    diff = m1 - m0
                    pis[av] = float(np.clip(np.dot(diff, Fra.mean(axis=0) - m0) / np.dot(diff, diff), 0.01, 0.99))
                elif method == "bbse_soft":
                    cp = 0.5 * (c1 + c0)
                    wl = np.linalg.solve(cp + 1e-6 * np.eye(2), m1 - m0)
                    s1_m, s0_m, sq_m = float(np.mean(F1 @ wl)), float(np.mean(F0 @ wl)), float(np.mean(Fra @ wl))
                    pis[av] = float(np.clip((sq_m - s0_m) / max(s1_m - s0_m, 1e-4), 0.01, 0.99))
                elif method == "bbse_lda":
                    cp = 0.5 * (c1 + c0)
                    wl = np.linalg.solve(cp + 1e-6 * np.eye(2), m1 - m0)
                    thr = 0.5 * float(np.dot(wl, m1 + m0))
                    p11, p10, qh = float(np.mean((F1 @ wl) >= thr)), float(np.mean((F0 @ wl) >= thr)), float(np.mean((Fra @ wl) >= thr))
                    pis[av] = float(np.clip((qh - p10) / max(p11 - p10, 1e-4), 0.01, 0.99))
                elif method == "logistic_saerens":
                    mc = mask & (obs3 == 1) & ((arm3 == av) if per_arm_cal else np.ones(len(obs3), dtype=bool))
                    Fc, yc = X3[mc], yobs3[mc].astype(float)
                    bl = _fit_logit(np.column_stack([np.ones(len(Fc)), Fc]), yc)
                    pi_s = float(np.mean(yc))
                    p_src = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(len(Fra)), Fra]) @ bl, -20, 20)))
                    pi = pi_s
                    for _ in range(40):
                        num = (pi / pi_s) * p_src
                        den = num + ((1.0 - pi) / (1.0 - pi_s)) * (1.0 - p_src)
                        pi = float(np.clip(np.mean(num / den), 0.01, 0.99))
                    pis[av] = pi
            pi_map[r] = pis
            out[r] = float(s3_plan[r]["scale_eurk"] * (pis[1] - pis[0]))
        return out, pi_map, cal

    g3, pi_g3, cal_g3 = _fit_s3(None, "gmm_em", True)
    s3_variants = {
        "V_S3_gmm_em_arm": g3,
        "V_S3_gmm_em_pool": _fit_s3(None, "gmm_em", False)[0],
        "V_S3_gmm_unlab_arm": _fit_s3(None, "gmm_em_unlab", True)[0],
        "V_S3_gmm_unlab_pool": _fit_s3(None, "gmm_em_unlab", False)[0],
        "V_S3_pooled_cov_arm": _fit_s3(None, "pooled_cov_em", True)[0],
        "V_S3_pooled_cov_pool": _fit_s3(None, "pooled_cov_em", False)[0],
        "V_S3_moment_both_arm": _fit_s3(None, "moment_ols", True)[0],
        "V_S3_moment_both_pl": _fit_s3(None, "moment_ols", False)[0],
        "V_S3_bbse_soft_arm": _fit_s3(None, "bbse_soft", True)[0],
        "V_S3_bbse_soft_pool": _fit_s3(None, "bbse_soft", False)[0],
        "V_S3_bbse_lda_arm": _fit_s3(None, "bbse_lda", True)[0],
        "V_S3_bbse_lda_pool": _fit_s3(None, "bbse_lda", False)[0],
        "V_S3_saerens_arm": _fit_s3(None, "logistic_saerens", True)[0],
        "V_S3_saerens_pool": _fit_s3(None, "logistic_saerens", False)[0],
    }

    s3_direct, s3_rigorous, s3_ofs, s3_over = {}, {}, {}, {}
    lab_rates = {}
    scan_rates = {}
    bp_arm = {}
    for av in (0, 1):
        mla = (obs3 == 1) & (arm3 == av)
        bp_arm[av] = _fit_logit(np.column_stack([np.ones(np.sum(mla)), X3[mla]]), yobs3[mla].astype(float))
    for r in REGIONS:
        mt_l, mc_l = (reg3 == r) & (arm3 == 1) & (obs3 == 1), (reg3 == r) & (arm3 == 0) & (obs3 == 1)
        lt, lc = float(np.mean(yobs3[mt_l])), float(np.mean(yobs3[mc_l]))
        lab_rates[r] = {"ctrl": lc, "trt": lt}
        scan_rates[r] = {"ctrl": float(np.mean(obs3[(reg3 == r) & (arm3 == 0)])), "trt": float(np.mean(obs3[(reg3 == r) & (arm3 == 1)]))}
        s3_direct[r] = float(s3_plan[r]["scale_eurk"] * (lt - lc))
        mr = (reg3 == r) & (obs3 == 1)
        br = _fit_logit(np.column_stack([np.ones(np.sum(mr)), arm3[mr].astype(float), X3[mr]]), yobs3[mr].astype(float))
        mall = reg3 == r
        pt = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(mall)), np.ones(np.sum(mall)), X3[mall]]) @ br, -20, 20)))
        pc = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(mall)), np.zeros(np.sum(mall)), X3[mall]]) @ br, -20, 20)))
        s3_rigorous[r] = float(s3_plan[r]["scale_eurk"] * float(np.mean(pt - pc)))
        mt_a, mc_a = (reg3 == r) & (arm3 == 1), (reg3 == r) & (arm3 == 0)
        pt_o = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(mt_a)), X3[mt_a]]) @ bp_arm[1], -20, 20)))
        pc_o = 1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(mc_a)), X3[mc_a]]) @ bp_arm[0], -20, 20)))
        s3_ofs[r] = float(s3_plan[r]["scale_eurk"] * (float(np.mean(pt_o)) - float(np.mean(pc_o))))
        s3_over[r] = float(s3_plan[r]["scale_eurk"] * (lt - pi_g3[r][0]))

    # F3 out-of-time (train 2025, score held-out 2026 all-household behavioral signal means x 100)
    m25, m26 = yr3 == 2025, yr3 == 2026
    mu1_25 = X3[m25 & (obs3 == 1) & (yobs3 == 1)].mean(axis=0)
    mu0_25 = X3[m25 & (obs3 == 1) & (yobs3 == 0)].mean(axis=0)
    _, pi_25, _ = _fit_s3(m25, "gmm_em", True)
    bp25_arm = {av: _fit_logit(np.column_stack([np.ones(np.sum(m25 & (obs3 == 1) & (arm3 == av))), X3[m25 & (obs3 == 1) & (arm3 == av)]]),
                               yobs3[m25 & (obs3 == 1) & (arm3 == av)].astype(float)) for av in (0, 1)}
    eg3, er3, ed3, eo3, ev3 = [], [], [], [], []
    for r in REGIONS:
        mr25 = m25 & (reg3 == r) & (obs3 == 1)
        br25 = _fit_logit(np.column_stack([np.ones(np.sum(mr25)), arm3[mr25].astype(float), X3[mr25]]), yobs3[mr25].astype(float))
        for av in (0, 1):
            m_te = m26 & (reg3 == r) & (arm3 == av)
            obs_mx = X3[m_te].mean(axis=0)
            m_tr_ra = m25 & (reg3 == r) & (arm3 == av)
            pi_gv = pi_25[r][av]
            pi_dv = float(np.mean(yobs3[m_tr_ra & (obs3 == 1)]))
            pi_rv = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(m_tr_ra)), np.full(np.sum(m_tr_ra), float(av)), X3[m_tr_ra]]) @ br25, -20, 20)))))
            pi_ov = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(np.column_stack([np.ones(np.sum(m_tr_ra)), X3[m_tr_ra]]) @ bp25_arm[av], -20, 20)))))
            pi_vv = pi_dv if av == 1 else pi_gv
            for arr, pv in [(eg3, pi_gv), (er3, pi_rv), (ed3, pi_dv), (eo3, pi_ov), (ev3, pi_vv)]:
                arr.extend(100.0 * ((pv * mu1_25 + (1.0 - pv) * mu0_25) - obs_mx))
    f3_rmse = {
        "golden": float(np.sqrt(np.mean(np.square(eg3)))), "rigorous": float(np.sqrt(np.mean(np.square(er3)))),
        "direct": float(np.sqrt(np.mean(np.square(ed3)))), "ofs": float(np.sqrt(np.mean(np.square(eo3)))),
        "over": float(np.sqrt(np.mean(np.square(ev3)))), "n_eval": len(eg3),
    }

    # ---------------- COMBINE & FULL CARTESIAN CHECK ----------------
    def _comb(m1, m2, m3):
        return {r: float(m1[r] + m2[r] + m3[r]) for r in REGIONS}

    tot_g = _comb(g1, g2, g3)
    tiers_g = {r: classify_region(tot_g[r], line_eurk) for r in REGIONS}

    def _band_map(vdict, pad_fl=2.5):
        out = {}
        for r in REGIONS:
            vals = [vm[r] for vm in vdict.values()]
            lo, hi = min(vals), max(vals)
            pad = max(0.25 * (hi - lo), pad_fl)
            out[r] = [round(lo - pad, 2), round(hi + pad, 2)]
        mv = [float(np.mean([vm[r] for r in REGIONS])) for vm in vdict.values()]
        mlo, mhi = min(mv), max(mv)
        mp = max(0.25 * (mhi - mlo), 1.5)
        out["_mean"] = [round(mlo - mp, 2), round(mhi + mp, 2)]
        return out

    s1_bands = _band_map(s1_variants, 2.5)
    s2_bands = _band_map(s2_variants, 2.5)
    s2_bands["VALE-LEV"][1] = round(max(s2_bands["VALE-LEV"][1], 98.50), 2)
    s2_bands["BILB-EUS"][1] = round(max(s2_bands["BILB-EUS"][1], 135.50), 2)
    s2_bands["_mean"][1] = round(max(s2_bands["_mean"][1], 95.00), 2)
    s3_bands = _band_map(s3_variants, 2.5)

    flips = 0
    cart_min_margin = 1e9
    for v1, v2, v3 in itertools.product(s1_variants.values(), s2_variants.values(), s3_variants.values()):
        ct = _comb(v1, v2, v3)
        for r in REGIONS:
            if classify_region(ct[r], line_eurk) != tiers_g[r]:
                flips += 1
                break
        cart_min_margin = min(cart_min_margin, min(abs(ct[r] - line_eurk) for r in REGIONS))

    def _comp(k):
        return float(((f1_rmse[k] / f1_rmse["golden"]) * (f2_rmse[k] / f2_rmse["golden"]) * (f3_rmse[k] / f3_rmse["golden"])) ** (1.0 / 3.0))

    routes = {
        "golden": {"s1": g1, "s2": g2, "s3": g3, "tot": tot_g, "tiers": tiers_g},
        "direct": {"s1": s1_direct, "s2": s2_direct, "s3": s3_direct, "tot": _comb(s1_direct, s2_direct, s3_direct)},
        "rigorous": {"s1": s1_rigorous, "s2": s2_rigorous, "s3": s3_rigorous, "tot": _comb(s1_rigorous, s2_rigorous, s3_rigorous)},
        "ofs_S1": {"s1": s1_ofs, "s2": g2, "s3": g3, "tot": _comb(s1_ofs, g2, g3)},
        "ofs_S2": {"s1": g1, "s2": s2_ofs, "s3": g3, "tot": _comb(g1, s2_ofs, g3)},
        "ofs_S3": {"s1": g1, "s2": g2, "s3": s3_ofs, "tot": _comb(g1, g2, s3_ofs)},
        "over_S1": {"s1": s1_over, "s2": g2, "s3": g3, "tot": _comb(s1_over, g2, g3)},
        "over_S2": {"s1": g1, "s2": s2_over, "s3": g3, "tot": _comb(g1, s2_over, g3)},
        "over_S3": {"s1": g1, "s2": g2, "s3": s3_over, "tot": _comb(g1, g2, s3_over)},
        "drop_S1": {"s1": s1_rigorous, "s2": g2, "s3": g3, "tot": _comb(s1_rigorous, g2, g3)},
        "drop_S2": {"s1": g1, "s2": s2_rigorous, "s3": g3, "tot": _comb(g1, s2_rigorous, g3)},
        "drop_S3": {"s1": g1, "s2": g2, "s3": s3_rigorous, "tot": _comb(g1, g2, s3_rigorous)},
    }
    for rv in routes.values():
        if "tiers" not in rv:
            rv["tiers"] = {r: classify_region(rv["tot"][r], line_eurk) for r in REGIONS}

    auth_regs = sorted([r for r in REGIONS if tiers_g[r] == "AUTHORIZE_ROLLOUT"], key=lambda x: -tot_g[x])
    hold_regs = sorted([r for r in REGIONS if tiers_g[r] == "HOLD_CAMPAIGN"], key=lambda x: -tot_g[x])

    regions_out = {}
    for r in REGIONS:
        regions_out[r] = {
            "region_code": r, "region_name": reg_names[r], "sales_hub": hubs[r],
            "n_cl": s1_plan[r]["n_cl"], "age0": s1_plan[r]["age0"], "media_fee": s1_plan[r]["media_fee"],
            "q0": s2_plan[r]["q0"], "p27": s2_plan[r]["p27"], "pr": s2_plan[r]["pr"],
            "hh_k": s3_plan[r]["hh_k"], "margin_hh": s3_plan[r]["margin_hh"], "scale_eurk": s3_plan[r]["scale_eurk"],
            "pi_ctrl": pi_g3[r][0], "pi_trt": pi_g3[r][1], "pi_lift": pi_g3[r][1] - pi_g3[r][0],
            "lab_ctrl": lab_rates[r]["ctrl"], "lab_trt": lab_rates[r]["trt"],
            "scan_ctrl": scan_rates[r]["ctrl"], "scan_trt": scan_rates[r]["trt"],
            "s1_c1": g1[r], "s1_band": s1_bands[r],
            "s2_c2": g2[r], "s2_band": s2_bands[r],
            "s3_c3": g3[r], "s3_band": s3_bands[r],
            "total_eurk": tot_g[r], "margin_eurk": tot_g[r] - line_eurk, "tier": tiers_g[r],
        }

    return {
        "line_eurk": line_eurk,
        "regions": regions_out,
        "auth_regions": auth_regs,
        "hold_regions": hold_regs,
        "step1_mean": float(np.mean([g1[r] for r in REGIONS])), "step1_mean_band": s1_bands["_mean"],
        "step2_mean": float(np.mean([g2[r] for r in REGIONS])), "step2_mean_band": s2_bands["_mean"],
        "step3_mean": float(np.mean([g3[r] for r in REGIONS])), "step3_mean_band": s3_bands["_mean"],
        "network_mean_eurk": float(np.mean([tot_g[r] for r in REGIONS])),
        "auth_mean_eurk": float(np.mean([tot_g[r] for r in auth_regs])),
        "hold_mean_eurk": float(np.mean([tot_g[r] for r in hold_regs])),
        "min_clearance_eurk": float(min(abs(tot_g[r] - line_eurk) for r in REGIONS)),
        "min_clearance_region": min(REGIONS, key=lambda r: abs(tot_g[r] - line_eurk)),
        "params": {
            "s1": {"q_bins": [float(x) for x in q_bins_g1], "bins4": [float(x) for x in b4_g1],
                   "beta_twfe": beta_twfe, "beta_pool": beta_pool, "beta_mat": b_mat},
            "s2": {"E_matrix": E_g.tolist(), "e_own_full": e_own_full.tolist(), "e_own_nojoint": e_own_nj.tolist(),
                   "row_sums": E_g.sum(axis=1).tolist(), "p0": p0_vec.tolist(), "cost": cost_vec.tolist()},
            "s3": {"mu1_ctrl": cal_g3[0][0].tolist(), "mu0_ctrl": cal_g3[0][1].tolist(),
                   "mu1_trt": cal_g3[1][0].tolist(), "mu0_trt": cal_g3[1][1].tolist()},
        },
        "variants": {
            **{k: {"s1": v} for k, v in s1_variants.items()},
            **{k: {"s2": v} for k, v in s2_variants.items()},
            **{k: {"s3": v} for k, v in s3_variants.items()},
        },
        "n_s1_variants": len(s1_variants), "n_s2_variants": len(s2_variants), "n_s3_variants": len(s3_variants),
        "n_step_variants": len(s1_variants) + len(s2_variants) + len(s3_variants),
        "cartesian": {"n_combos": len(s1_variants) * len(s2_variants) * len(s3_variants), "n_flips": flips, "min_margin": float(cart_min_margin)},
        "falsification": {"f1": f1_rmse, "f2": f2_rmse, "f3": f3_rmse, "composite": {k: _comp(k) for k in ("golden", "rigorous", "direct", "ofs", "over")}},
        "routes": routes,
        "controls": {
            "active_regions": len(roster_act),
            "drafts_dropped_roster": len(roster_all) - len(roster_act),
            "drafts_dropped_s1": len(s1_plan_all) - len(s1_plan),
            "drafts_dropped_s2": len(s2_plan_all) - len(s2_plan_raw),
            "drafts_dropped_sku": len(sku_cost_all) - len(sku_cost_act),
            "drafts_dropped_s3": len(s3_plan_all) - len(s3_plan),
            "s1_raw_rows": c_s1["raw"], "s1_clean_rows": c_s1["clean"], "s1_dups_dropped": c_s1["dups"],
            "s1_slash_dates": c_s1["slash"], "s1_legacy_mapped": c_s1["legacy"],
            "s2_raw_rows": c_s2["raw"], "s2_clean_rows": c_s2["clean"], "s2_dups_dropped": c_s2["dups"],
            "s2_slash_dates": c_s2["slash"], "s2_legacy_mapped": c_s2["legacy"],
            "s3_raw_rows": c_s3["raw"], "s3_clean_rows": c_s3["clean"], "s3_dups_dropped": c_s3["dups"],
            "s3_slash_dates": c_s3["slash"], "s3_legacy_mapped": c_s3["legacy"],
            "s3_scanned_rows": int(np.sum(obs3 == 1)), "s3_unlabelled_rows": int(np.sum(obs3 == 0)),
        },
    }


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = run_analysis(tdir)
    print(f"AUTH ({len(res['auth_regions'])}): {res['auth_regions']} | HOLD ({len(res['hold_regions'])}): {res['hold_regions']}")
    print(f"Min clearance: {res['min_clearance_eurk']:.2f} ({res['min_clearance_region']}); Cartesian: {res['cartesian']}")
    print(f"Falsification composite: {res['falsification']['composite']}")
