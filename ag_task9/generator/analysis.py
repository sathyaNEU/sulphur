#!/usr/bin/env python3
"""
Blind data-only analysis engine for ag_task9 v3 (BCRBFA Canada).
Reads strictly from target/ files with zero imports from core.py or pack.py.
"""
from __future__ import annotations

import csv
import datetime as dt
import itertools
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import minimize

BASINS = ("FRAS-LOW", "THOM-KAM", "SKEE-TER", "COLU-REV", "PEAC-FSJ", "NECH-PRG")
LINE_CM = 320.0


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
    headers = [str(h) for h in rows[0]]
    return [dict(zip(headers, r)) for r in rows[1:] if any(v is not None for v in r)]


def _read_csv_dedup(path: str, id_col: str, date_col: str, basin_col: str, xwalk: dict[str, str]):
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
            d_obj, is_slash = parse_mixed_date(row[date_col])
            if is_slash:
                slash_n += 1
            bc = row[basin_col].strip()
            if bc in xwalk:
                bc = xwalk[bc]
                legacy_n += 1
            row["_date"] = d_obj
            row["_basin"] = bc
            out.append(row)
    return out, {"raw": raw_n, "clean": len(out), "dups": raw_n - len(out), "slash": slash_n, "legacy": legacy_n}


def _huber_fit(X: np.ndarray, y: np.ndarray, delta: float) -> np.ndarray:
    b0 = np.linalg.lstsq(X, y, rcond=None)[0]
    def fg(p):
        r = X @ p - y
        ar = np.abs(r)
        q = ar <= delta
        loss = float(np.sum(np.where(q, 0.5 * r * r, delta * (ar - 0.5 * delta))))
        grad = X.T @ np.where(q, r, delta * np.sign(r))
        return loss, grad
    return minimize(fg, b0, jac=True, method="BFGS").x


def classify_basin(val: float, line: float = LINE_CM) -> str:
    return "LEVEE_REINFORCEMENT_REQUIRED" if float(val) >= float(line) else "ROUTINE_SURVEILLANCE"


def run_analysis(target_dir: str) -> dict:
    # 1. Crosswalk
    xwalk = {}
    basin_names = {}
    primary_gauges = {}
    with open(os.path.join(target_dir, "basin_code_crosswalk.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            xwalk[row["legacy_basin_code"].strip()] = row["canonical_basin_code"].strip()
            basin_names[row["canonical_basin_code"].strip()] = row["basin_name"].strip()
            primary_gauges[row["canonical_basin_code"].strip()] = row["primary_gauge_id"].strip()

    # 2. Roster & 2027 active plans (filter ACTIVE_2027, drop DRAFT_2026)
    roster_all = _read_xlsx_dicts(os.path.join(target_dir, "basin_levee_roster_2027.xlsx"), "Basin_Roster_2027")
    roster_act = [r for r in roster_all if r["status"] == "ACTIVE_2027"]
    active_basins = tuple(r["basin_code"] for r in roster_act)
    assert set(active_basins) == set(BASINS)
    line_cm = float(roster_act[0]["statutory_threshold_cm"])

    s1_plan_all = _read_xlsx_dicts(os.path.join(target_dir, "design_storm_bypass_plan_2027.xlsx"), "Design_Storm_Plan_2027")
    s1_plan_act = {r["basin_code"]: {"q27": float(r["design_inflow_2027_m3s"]), "d27": float(r["approved_bypass_cap_2027_m3s"]), "rule": str(r["habitat_rule_ref"])}
                   for r in s1_plan_all if r["status"] == "ACTIVE_2027"}

    s2_plan_all = _read_xlsx_dicts(os.path.join(target_dir, "freshet_inflow_scenario_2027.xlsx"), "Freshet_Scenario_2027")
    s2_plan_act = {r["basin_code"]: {"s0": float(r["day0_antecedent_storage_mm"]),
                                     "i_seq": [float(r[f"day{k}_inflow_mm"]) for k in range(1, 7)]}
                   for r in s2_plan_all if r["status"] == "ACTIVE_2027"}

    s3_plan_all = _read_xlsx_dicts(os.path.join(target_dir, "watershed_debris_outlook_2027.xlsx"), "Debris_Outlook_2027")
    s3_plan_act = {r["basin_code"]: {"f27": float(r["forecast_peak_flow_2027_m3s"]), "w27": float(r["forecast_debris_index_2027"]), "zone": str(r["timber_salvage_zone"])}
                   for r in s3_plan_all if r["status"] == "ACTIVE_2027"}

    # 3. Read & clean the 4 hydrometric CSV logs
    s1_rows, c_s1 = _read_csv_dedup(os.path.join(target_dir, "daily_storm_gauge_bypass_2024_2026.csv"),
                                    "gauge_obs_id", "obs_date", "basin_code", xwalk)
    gt_rows, c_gt = _read_csv_dedup(os.path.join(target_dir, "bypass_channel_rating_log_2024_2026.csv"),
                                    "gate_test_id", "test_date", "basin_code", xwalk)
    s2_rows, c_s2 = _read_csv_dedup(os.path.join(target_dir, "daily_catchment_storage_2024_2026.csv"),
                                    "storage_obs_id", "obs_date", "basin_code", xwalk)
    s3_rows, c_s3 = _read_csv_dedup(os.path.join(target_dir, "bridge_pier_backwater_log_2024_2026.csv"),
                                    "survey_event_id", "survey_date", "basin_code", xwalk)

    # Sort daily logs chronologically per basin
    s1_rows.sort(key=lambda r: (BASINS.index(r["_basin"]), r["_date"]))
    s2_rows.sort(key=lambda r: (BASINS.index(r["_basin"]), r["_date"]))

    # ---------------- STEP 1: Naturalized Storm Runoff Net of 2027 Bypass Allowance ----------------
    yr1 = np.array([r["_date"].year for r in s1_rows])
    mo1 = np.array([r["_date"].month for r in s1_rows])
    b1 = np.array([r["_basin"] for r in s1_rows], dtype=object)
    q1 = np.array([float(r["storm_inflow_m3s"]) for r in s1_rows])
    d1 = np.array([float(r["bypass_diversion_m3s"]) for r in s1_rows])
    y1 = np.array([float(r["recorded_stage_cm"]) for r in s1_rows])
    out1 = np.array([1 if r["gate_ops_status"].strip() == "GATE_MAINTENANCE" else 0 for r in s1_rows])

    gt_yr = np.array([r["_date"].year for r in gt_rows])
    gt_d = np.array([float(r["test_bypass_m3s"]) for r in gt_rows])
    gt_drop = np.array([float(r["measured_stage_drop_cm"]) for r in gt_rows])

    gamma_gt_ols = float(np.dot(gt_d, gt_drop) / np.dot(gt_d, gt_d))
    gamma_gt_int = float(np.linalg.lstsq(np.column_stack([np.ones(len(gt_d)), gt_d]), gt_drop, rcond=None)[0][1])
    gamma_gt_med = float(np.median(gt_drop / gt_d))

    def _fit_s1(mask=None, gamma_src="gt_ols", robust="ols", ridge=0.0, seas=False, basin_gam=False):
        if mask is None:
            mask = np.ones(len(y1), dtype=bool)
        bm, qm, dm, ym, mom = b1[mask], q1[mask], d1[mask], y1[mask], mo1[mask]
        if gamma_src == "joint_ols":
            cols = [(bm == b).astype(float) for b in BASINS] + [(bm == b).astype(float) * qm for b in BASINS]
            if basin_gam:
                cols += [-(bm == b).astype(float) * dm for b in BASINS]
            else:
                cols.append(-dm)
            if seas:
                cols += [np.cos(2 * np.pi * mom / 12.0), np.sin(2 * np.pi * mom / 12.0)]
            X = np.column_stack(cols)
            if robust == "huber":
                coef = _huber_fit(X, ym, 7.0)
            elif robust == "wls":
                w = np.sqrt(np.maximum(qm, 20.0))
                coef = np.linalg.lstsq(X * w[:, None], ym * w, rcond=None)[0]
            elif ridge > 0:
                pen = np.zeros(X.shape[1]); pen[6:12] = ridge
                coef = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ ym)
            else:
                coef = np.linalg.lstsq(X, ym, rcond=None)[0]
            out = {}
            params = {}
            for i, b in enumerate(BASINS):
                gm_b = float(coef[12 + i]) if basin_gam else float(coef[12])
                out[b] = float(coef[i] + coef[6 + i] * s1_plan_act[b]["q27"] - gm_b * s1_plan_act[b]["d27"])
                params[b] = (float(coef[i]), float(coef[6 + i]), gm_b)
            return out, float(coef[12]), params

        gm = gamma_gt_ols if gamma_src == "gt_ols" else (gamma_gt_int if gamma_src == "gt_int" else gamma_gt_med)
        y_nat = ym + gm * dm
        out = {}
        params = {}
        for b in BASINS:
            mb = bm == b
            Xb = np.column_stack([np.ones(np.sum(mb)), qm[mb]])
            if seas:
                Xb = np.column_stack([Xb, np.cos(2 * np.pi * mom[mb] / 12.0), np.sin(2 * np.pi * mom[mb] / 12.0)])
            yb = y_nat[mb]
            if robust == "huber":
                cb = _huber_fit(Xb, yb, 7.0)
            elif robust == "wls":
                w = np.sqrt(np.maximum(qm[mb], 20.0))
                cb = np.linalg.lstsq(Xb * w[:, None], yb * w, rcond=None)[0]
            elif ridge > 0:
                pen = np.zeros(Xb.shape[1]); pen[1] = ridge
                cb = np.linalg.solve(Xb.T @ Xb + np.diag(pen), Xb.T @ yb)
            else:
                cb = np.linalg.lstsq(Xb, yb, rcond=None)[0]
            out[b] = float(cb[0] + cb[1] * s1_plan_act[b]["q27"] - gm * s1_plan_act[b]["d27"])
            params[b] = (float(cb[0]), float(cb[1]), gm)
        return out, gm, params

    g1, gamma_g1, s1_params_g = _fit_s1(None, "gt_ols", "ols")
    j1_res, gamma_joint, _ = _fit_s1(None, "joint_ols", "ols")
    s1_variants = {
        "V_S1_2stage_gt_ols": g1,
        "V_S1_2stage_gt_int": _fit_s1(None, "gt_int", "ols")[0],
        "V_S1_2stage_gt_med": _fit_s1(None, "gt_med", "ols")[0],
        "V_S1_2stage_huber": _fit_s1(None, "gt_ols", "huber")[0],
        "V_S1_2stage_wls": _fit_s1(None, "gt_ols", "wls")[0],
        "V_S1_2stage_seas": _fit_s1(None, "gt_ols", "ols", seas=True)[0],
        "V_S1_2stage_ridge": _fit_s1(None, "gt_ols", "ols", ridge=200.0)[0],
        "V_S1_joint_ols": j1_res,
        "V_S1_joint_huber": _fit_s1(None, "joint_ols", "huber")[0],
        "V_S1_joint_wls": _fit_s1(None, "joint_ols", "wls")[0],
        "V_S1_joint_seas": _fit_s1(None, "joint_ols", "ols", seas=True)[0],
        "V_S1_joint_basin_gam": _fit_s1(None, "joint_ols", "ols", basin_gam=True)[0],
        "V_S1_yr2526_only": _fit_s1(yr1 >= 2025, "gt_ols", "ols")[0],
        "V_S1_storm_q120": _fit_s1(q1 >= 120.0, "gt_ols", "ols")[0],
    }

    s1_direct, s1_rigorous, s1_ofs, s1_over = {}, {}, {}, {}
    s1_naive_slopes = {}
    s1_hist_bypass_means = {}
    for b in BASINS:
        mb = b1 == b
        cb = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mb)), q1[mb]]), y1[mb], rcond=None)[0]
        s1_naive_slopes[b] = float(cb[1])
        s1_hist_bypass_means[b] = float(np.mean(d1[mb]))
        s1_direct[b] = float(cb[0] + cb[1] * s1_plan_act[b]["q27"])
        Xr = np.column_stack([np.ones(np.sum(mb)), q1[mb], (q1[mb] / 100.0) ** 2, np.cos(2 * np.pi * mo1[mb] / 12.0)])
        cr = np.linalg.lstsq(Xr, y1[mb], rcond=None)[0]
        s1_rigorous[b] = float(cr[0] + cr[1] * s1_plan_act[b]["q27"] + cr[2] * ((s1_plan_act[b]["q27"] / 100.0) ** 2))
        s1_ofs[b] = float(s1_direct[b] + gamma_gt_ols * (float(np.mean(d1[mb])) - s1_plan_act[b]["d27"]))
        y_nat_b = y1[mb] + gamma_gt_ols * d1[mb]
        co = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mb)), q1[mb]]), y_nat_b, rcond=None)[0]
        s1_over[b] = float(co[0] + co[1] * s1_plan_act[b]["q27"])

    # F1 out-of-time (train 2024-2025; evaluate 2026 gate-maintenance outages q>=130 on FRAS-LOW/NECH-PRG + high-bypass d>=70 on THOM-KAM/PEAC-FSJ)
    m1_tr = yr1 <= 2025
    gm_tr = float(np.dot(gt_d[gt_yr <= 2025], gt_drop[gt_yr <= 2025]) / np.dot(gt_d[gt_yr <= 2025], gt_d[gt_yr <= 2025]))
    eg1, er1, ed1, eo1, ev1 = [], [], [], [], []
    for b, sub_mask in [
        ("FRAS-LOW", (yr1 == 2026) & (b1 == "FRAS-LOW") & (out1 == 1) & (q1 >= 130.0)),
        ("NECH-PRG", (yr1 == 2026) & (b1 == "NECH-PRG") & (out1 == 1) & (q1 >= 130.0)),
        ("THOM-KAM", (yr1 == 2026) & (b1 == "THOM-KAM") & (d1 >= 70.0)),
        ("PEAC-FSJ", (yr1 == 2026) & (b1 == "PEAC-FSJ") & (d1 >= 70.0)),
    ]:
        mtb = m1_tr & (b1 == b)
        cg = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q1[mtb]]), y1[mtb] + gm_tr * d1[mtb], rcond=None)[0]
        cd = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q1[mtb]]), y1[mtb], rcond=None)[0]
        cr = np.linalg.lstsq(np.column_stack([np.ones(np.sum(mtb)), q1[mtb], (q1[mtb] / 100.0) ** 2]), y1[mtb], rcond=None)[0]
        dm_tr = float(np.mean(d1[mtb]))
        for qi, di, yi in zip(q1[sub_mask], d1[sub_mask], y1[sub_mask]):
            eg1.append((cg[0] + cg[1] * qi - gm_tr * di) - yi)
            er1.append((cr[0] + cr[1] * qi + cr[2] * (qi / 100.0) ** 2) - yi)
            ed1.append((cd[0] + cd[1] * qi) - yi)
            eo1.append((cd[0] + cd[1] * qi + gm_tr * (dm_tr - di)) - yi)
            ev1.append((cg[0] + cg[1] * qi) - yi)
    f1_rmse = {
        "golden": float(np.sqrt(np.mean(np.square(eg1)))),
        "rigorous": float(np.sqrt(np.mean(np.square(er1)))),
        "direct": float(np.sqrt(np.mean(np.square(ed1)))),
        "ofs": float(np.sqrt(np.mean(np.square(eo1)))),
        "over": float(np.sqrt(np.mean(np.square(ev1)))),
        "n_eval": len(eg1),
    }

    # ---------------- STEP 2: Dynamic 6-Day Antecedent Catchment Storage Routing ----------------
    # Build lagged storage S_{t-1} strictly from consecutive daily dates within each basin
    yr2_l, b2_l, i2_l, sp2_l, st2_l, h2_l, d2_l = [], [], [], [], [], [], []
    by_b2 = defaultdict(list)
    for r in s2_rows:
        by_b2[r["_basin"]].append(r)
    for b in BASINS:
        seq = by_b2[b]
        for k in range(1, len(seq)):
            if (seq[k]["_date"] - seq[k - 1]["_date"]).days == 1:
                yr2_l.append(seq[k]["_date"].year)
                b2_l.append(b)
                d2_l.append(seq[k]["_date"])
                i2_l.append(float(seq[k]["daily_inflow_mm"]))
                sp2_l.append(float(seq[k - 1]["catchment_storage_mm"]))
                st2_l.append(float(seq[k]["catchment_storage_mm"]))
                h2_l.append(float(seq[k]["detention_stage_cm"]))
    yr2 = np.array(yr2_l)
    b2 = np.array(b2_l, dtype=object)
    inf2 = np.array(i2_l)
    sp2 = np.array(sp2_l)
    st2 = np.array(st2_l)
    h2 = np.array(h2_l)

    def _fit_s2(mask=None, robust="ols", basin_dyn=False, ridge=0.0, reduced_form=False):
        if mask is None:
            mask = np.ones(len(h2), dtype=bool)
        bm, im, spm, stm, hm = b2[mask], inf2[mask], sp2[mask], st2[mask], h2[mask]
        if reduced_form:
            lag_I = np.zeros((len(h2), 12))
            for b in BASINS:
                idx = np.where(b2 == b)[0]
                iv = inf2[idx]
                for k in range(12):
                    lag_I[idx[k:], k] = iv[:len(iv) - k]
            Lm = lag_I[mask]
            best_sse, best_out = 1e18, None
            for rh in np.linspace(0.65, 0.90, 26):
                wts = rh ** np.arange(12)
                g_cov = Lm @ wts
                X = np.column_stack([(bm == b).astype(float) for b in BASINS] + [g_cov, im])
                coef = np.linalg.lstsq(X, hm, rcond=None)[0]
                sse = float(np.sum((hm - X @ coef) ** 2))
                if sse < best_sse:
                    best_sse = sse
                    eta_h = float(np.mean(stm) / max(np.mean(g_cov), 1e-6))
                    kap_h = float(coef[6]) / eta_h
                    out = {}
                    for i, b in enumerate(BASINS):
                        s_r = s2_plan_act[b]["s0"]
                        for iv in s2_plan_act[b]["i_seq"]:
                            s_r = rh * s_r + eta_h * iv
                        out[b] = float(coef[i] + kap_h * s_r + coef[7] * s2_plan_act[b]["i_seq"][-1])
                    best_out = out
            return best_out

        if basin_dyn:
            rh_map, et_map = {}, {}
            for b in BASINS:
                mb = bm == b
                cs = np.linalg.lstsq(np.column_stack([spm[mb], im[mb]]), stm[mb], rcond=None)[0]
                rh_map[b], et_map[b] = float(cs[0]), float(cs[1])
        else:
            Xs = np.column_stack([spm, im])
            if robust == "huber":
                cs = _huber_fit(Xs, stm, 4.0)
            elif robust == "wls":
                w = np.sqrt(np.maximum(stm, 10.0))
                cs = np.linalg.lstsq(Xs * w[:, None], stm * w, rcond=None)[0]
            else:
                cs = np.linalg.lstsq(Xs, stm, rcond=None)[0]
            rh_map = {b: float(cs[0]) for b in BASINS}
            et_map = {b: float(cs[1]) for b in BASINS}

        Xh = np.column_stack([(bm == b).astype(float) for b in BASINS] + [stm, im])
        if robust == "huber":
            ch = _huber_fit(Xh, hm, 6.0)
        elif robust == "wls":
            w = np.sqrt(np.maximum(stm, 10.0))
            ch = np.linalg.lstsq(Xh * w[:, None], hm * w, rcond=None)[0]
        elif ridge > 0:
            pen = np.zeros(Xh.shape[1]); pen[6:] = ridge
            ch = np.linalg.solve(Xh.T @ Xh + np.diag(pen), Xh.T @ hm)
        else:
            ch = np.linalg.lstsq(Xh, hm, rcond=None)[0]

        out = {}
        s6_map = {}
        mu_map = {}
        for i, b in enumerate(BASINS):
            s_r = s2_plan_act[b]["s0"]
            for iv in s2_plan_act[b]["i_seq"]:
                s_r = rh_map[b] * s_r + et_map[b] * iv
            s6_map[b] = float(s_r)
            mu_map[b] = float(ch[i])
            out[b] = float(ch[i] + ch[6] * s_r + ch[7] * s2_plan_act[b]["i_seq"][-1])
        return out, rh_map["SKEE-TER"], et_map["SKEE-TER"], float(ch[6]), float(ch[7]), mu_map, s6_map

    g2, rho_g, eta_g, kap_g, phi_g, mu2_g, s6_g = _fit_s2(None, "ols", False)

    # Leave-SKEE-out shared dynamics variant
    m_ns = b2 != "SKEE-TER"
    cs_ns = np.linalg.lstsq(np.column_stack([sp2[m_ns], inf2[m_ns]]), st2[m_ns], rcond=None)[0]
    Xh_ns = np.column_stack([(b2[m_ns] == b).astype(float) for b in BASINS if b != "SKEE-TER"] + [st2[m_ns], inf2[m_ns]])
    ch_ns = np.linalg.lstsq(Xh_ns, h2[m_ns], rcond=None)[0]
    kap_ns, phi_ns = float(ch_ns[-2]), float(ch_ns[-1])
    mu_ns = {b: float(np.mean(h2[b2 == b] - kap_ns * st2[b2 == b] - phi_ns * inf2[b2 == b])) for b in BASINS}
    ns_out = {}
    for b in BASINS:
        s_r = s2_plan_act[b]["s0"]
        for iv in s2_plan_act[b]["i_seq"]:
            s_r = float(cs_ns[0]) * s_r + float(cs_ns[1]) * iv
        ns_out[b] = float(mu_ns[b] + kap_ns * s_r + phi_ns * s2_plan_act[b]["i_seq"][-1])

    s2_variants = {
        "V_S2_ssm_ols": g2,
        "V_S2_ssm_huber": _fit_s2(None, "huber", False)[0],
        "V_S2_ssm_wls": _fit_s2(None, "wls", False)[0],
        "V_S2_ssm_ridge10": _fit_s2(None, "ols", False, ridge=10.0)[0],
        "V_S2_ssm_ridge50": _fit_s2(None, "ols", False, ridge=50.0)[0],
        "V_S2_ssm_basin_dyn": _fit_s2(None, "ols", True)[0],
        "V_S2_ssm_yr2425": _fit_s2(yr2 <= 2025, "ols", False)[0],
        "V_S2_ssm_yr2526": _fit_s2(yr2 >= 2025, "ols", False)[0],
        "V_S2_ssm_yr2026": _fit_s2(yr2 == 2026, "ols", False)[0],
        "V_S2_ssm_wet_s45": _fit_s2(st2 >= 45.0, "ols", False)[0],
        "V_S2_ssm_wet_i15": _fit_s2(inf2 >= 15.0, "ols", False)[0],
        "V_S2_ssm_no_skee_dyn": ns_out,
        "V_S2_reduced_koyck": _fit_s2(None, reduced_form=True),
        "V_S2_ssm_2stage_b": _fit_s2(yr2 >= 2025, "huber", True)[0],
    }

    X_dir2 = np.column_stack([(b2 == b).astype(float) for b in BASINS] + [inf2])
    c_dir2 = np.linalg.lstsq(X_dir2, h2, rcond=None)[0]
    s2_direct = {b: float(c_dir2[i] + c_dir2[6] * s2_plan_act[b]["i_seq"][-1]) for i, b in enumerate(BASINS)}
    s2_rigorous = {b: float(mu2_g[b] + kap_g * s2_plan_act[b]["s0"] + phi_g * s2_plan_act[b]["i_seq"][-1]) for b in BASINS}
    s2_ofs = {b: float(mu2_g[b] + kap_g * (rho_g * s2_plan_act[b]["s0"] + eta_g * s2_plan_act[b]["i_seq"][-1]) + phi_g * s2_plan_act[b]["i_seq"][-1]) for b in BASINS}
    s2_over = {b: float(mu2_g[b] + kap_g * (s2_plan_act[b]["s0"] + eta_g * sum(s2_plan_act[b]["i_seq"])) + phi_g * s2_plan_act[b]["i_seq"][-1]) for b in BASINS}

    # F2 out-of-time: train on 2024-2025, evaluate purely data-detected 6-day 2026 wet freshet bursts (all 6 days >= 34 mm)
    m2_tr = yr2 <= 2025
    _, rh_t, et_t, kp_t, ph_t, mu_t, _ = _fit_s2(m2_tr, "ols", False)
    c_dt2 = np.linalg.lstsq(np.column_stack([(b2[m2_tr] == b).astype(float) for b in BASINS] + [inf2[m2_tr]]), h2[m2_tr], rcond=None)[0]
    eg2, er2, ed2, eo2, ev2 = [], [], [], [], []
    for bi, b in enumerate(BASINS):
        idx = np.where((b2 == b) & (yr2 == 2026))[0]
        k = 0
        while k <= len(idx) - 6:
            win = idx[k:k + 6]
            if np.all(inf2[win] >= 34.0):
                s0_w = float(sp2[win[0]])
                i_win = [float(inf2[j]) for j in win]
                y_obs = float(h2[win[-1]])
                s_run = s0_w
                for iv in i_win:
                    s_run = rh_t * s_run + et_t * iv
                eg2.append((mu_t[b] + kp_t * s_run + ph_t * i_win[-1]) - y_obs)
                er2.append((mu_t[b] + kp_t * s0_w + ph_t * i_win[-1]) - y_obs)
                ed2.append((c_dt2[bi] + c_dt2[6] * i_win[-1]) - y_obs)
                eo2.append((mu_t[b] + kp_t * (rh_t * s0_w + et_t * i_win[-1]) + ph_t * i_win[-1]) - y_obs)
                ev2.append((mu_t[b] + kp_t * (s0_w + et_t * sum(i_win)) + ph_t * i_win[-1]) - y_obs)
                k += 6
            else:
                k += 1
    f2_rmse = {
        "golden": float(np.sqrt(np.mean(np.square(eg2)))),
        "rigorous": float(np.sqrt(np.mean(np.square(er2)))),
        "direct": float(np.sqrt(np.mean(np.square(ed2)))),
        "ofs": float(np.sqrt(np.mean(np.square(eo2)))),
        "over": float(np.sqrt(np.mean(np.square(ev2)))),
        "n_eval": len(eg2),
    }

    # ---------------- STEP 3: Overbank Floodplain & Woody-Debris Bridge-Pier Backwater ----------------
    yr3 = np.array([r["_date"].year for r in s3_rows])
    b3 = np.array([r["_basin"] for r in s3_rows], dtype=object)
    fl3 = np.array([float(r["channel_flow_m3s"]) for r in s3_rows])
    deb3 = np.array([float(r["woody_debris_index"]) for r in s3_rows])
    h3 = np.array([float(r["bridge_stage_cm"]) for r in s3_rows])

    def _fit_s3(mask=None, knot=100.0, robust="ols", ridge=0.0, est_knot=False, softplus=False, add_w=False):
        if mask is None:
            mask = np.ones(len(h3), dtype=bool)
        bm, fm, wm, ym = b3[mask], fl3[mask], deb3[mask], h3[mask]

        def _basis(fv, kn):
            if softplus:
                tau = 4.0
                exc = tau * np.log1p(np.exp(np.clip((fv - kn) / tau, -30, 30)))
                sub = fv - exc
            else:
                exc = np.maximum(0.0, fv - kn)
                sub = np.minimum(fv, kn)
            return sub, exc

        if est_knot:
            best_sse, best_kn = 1e18, 100.0
            for kn_c in np.linspace(90.0, 110.0, 21):
                sub_c, exc_c = _basis(fm, kn_c)
                Xc = np.column_stack([(bm == b).astype(float) for b in BASINS] + [sub_c, exc_c, wm * exc_c])
                bc = np.linalg.lstsq(Xc, ym, rcond=None)[0]
                sse = float(np.sum((ym - Xc @ bc) ** 2))
                if sse < best_sse:
                    best_sse, best_kn = sse, float(kn_c)
            knot = best_kn

        sub_m, exc_m = _basis(fm, knot)
        cols = [(bm == b).astype(float) for b in BASINS] + [sub_m, exc_m, wm * exc_m]
        if add_w:
            cols.append(wm)
        X = np.column_stack(cols)
        if robust == "huber":
            coef = _huber_fit(X, ym, 6.5)
        elif robust == "wls":
            w = np.sqrt(np.maximum(fm, 20.0))
            coef = np.linalg.lstsq(X * w[:, None], ym * w, rcond=None)[0]
        elif ridge > 0:
            pen = np.zeros(X.shape[1]); pen[6:] = ridge
            coef = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ ym)
        else:
            coef = np.linalg.lstsq(X, ym, rcond=None)[0]

        out = {}
        mu_map = {}
        for i, b in enumerate(BASINS):
            f27, w27 = s3_plan_act[b]["f27"], s3_plan_act[b]["w27"]
            s27, e27 = _basis(np.array([f27]), knot)
            val = float(coef[i] + coef[6] * s27[0] + coef[7] * e27[0] + coef[8] * w27 * e27[0])
            if add_w:
                val += float(coef[9]) * w27
            out[b] = val
            mu_map[b] = float(coef[i])
        return out, float(coef[6]), float(coef[7]), float(coef[8]), float(knot), mu_map

    def _overbank_only():
        m_ov = fl3 >= 105.0
        bm, fm, wm, ym = b3[m_ov], fl3[m_ov], deb3[m_ov], h3[m_ov]
        exc = fm - 100.0
        X = np.column_stack([(bm == b).astype(float) for b in BASINS] + [exc, wm * exc])
        cb = np.linalg.lstsq(X, ym, rcond=None)[0]
        return {b: float(cb[i] + cb[6] * (s3_plan_act[b]["f27"] - 100.0) + cb[7] * s3_plan_act[b]["w27"] * (s3_plan_act[b]["f27"] - 100.0))
                for i, b in enumerate(BASINS)}

    g3, c1_g, c2_g, theta3_g, knot_g, mu3_g = _fit_s3(None, 100.0, "ols")
    prof3, _, _, _, prof_knot, _ = _fit_s3(None, 100.0, "ols", est_knot=True)
    s3_variants = {
        "V_S3_hinge100_ols": g3,
        "V_S3_profile_knot": prof3,
        "V_S3_hinge98_ols": _fit_s3(None, 98.0, "ols")[0],
        "V_S3_hinge102_ols": _fit_s3(None, 102.0, "ols")[0],
        "V_S3_hinge100_huber": _fit_s3(None, 100.0, "huber")[0],
        "V_S3_hinge100_wls": _fit_s3(None, 100.0, "wls")[0],
        "V_S3_hinge100_ridge": _fit_s3(None, 100.0, "ols", ridge=25.0)[0],
        "V_S3_softplus_ols": _fit_s3(None, 100.0, "ols", softplus=True)[0],
        "V_S3_hinge_add_w": _fit_s3(None, 100.0, "ols", add_w=True)[0],
        "V_S3_overbank_slice": _overbank_only(),
        "V_S3_yr2425_only": _fit_s3(yr3 <= 2025, 100.0, "ols")[0],
        "V_S3_yr2526_only": _fit_s3(yr3 >= 2025, 100.0, "ols")[0],
        "V_S3_yr2026_only": _fit_s3(yr3 == 2026, 100.0, "ols")[0],
        "V_S3_high_flow80": _fit_s3(fl3 >= 80.0, 100.0, "ols")[0],
    }

    # Wrong Step 3 shortcuts
    sub_all = np.minimum(fl3, 100.0)
    exc_all = np.maximum(0.0, fl3 - 100.0)
    cd3 = np.linalg.lstsq(np.column_stack([(b3 == b).astype(float) for b in BASINS] + [sub_all, exc_all]), h3, rcond=None)[0]
    s3_direct = {b: float(cd3[i] + cd3[6] * min(s3_plan_act[b]["f27"], 100.0) + cd3[7] * max(0.0, s3_plan_act[b]["f27"] - 100.0)) for i, b in enumerate(BASINS)}
    cr3 = np.linalg.lstsq(np.column_stack([(b3 == b).astype(float) for b in BASINS] + [sub_all, exc_all, deb3]), h3, rcond=None)[0]
    s3_rigorous = {b: float(cr3[i] + cr3[6] * min(s3_plan_act[b]["f27"], 100.0) + cr3[7] * max(0.0, s3_plan_act[b]["f27"] - 100.0) + cr3[8] * s3_plan_act[b]["w27"]) for i, b in enumerate(BASINS)}
    co3 = np.linalg.lstsq(np.column_stack([(b3 == b).astype(float) for b in BASINS] + [fl3, deb3]), h3, rcond=None)[0]
    s3_ofs = {b: float(co3[i] + co3[6] * s3_plan_act[b]["f27"] + co3[7] * s3_plan_act[b]["w27"]) for i, b in enumerate(BASINS)}
    s3_over = {b: float(mu3_g[b] + c1_g * min(s3_plan_act[b]["f27"], 100.0) + (c2_g + theta3_g * 1.60) * max(0.0, s3_plan_act[b]["f27"] - 100.0)) for b in BASINS}

    # F3 out-of-time: train 2024-2025, score 2026 overbank events (F >= 120)
    m3_tr = yr3 <= 2025
    m3_te = (yr3 == 2026) & (fl3 >= 120.0)
    sub_tr, exc_tr = np.minimum(fl3[m3_tr], 100.0), np.maximum(0.0, fl3[m3_tr] - 100.0)
    sub_te, exc_te = np.minimum(fl3[m3_te], 100.0), np.maximum(0.0, fl3[m3_te] - 100.0)
    Btr3 = [(b3[m3_tr] == b).astype(float) for b in BASINS]
    Bte3 = [(b3[m3_te] == b).astype(float) for b in BASINS]
    cg3 = np.linalg.lstsq(np.column_stack(Btr3 + [sub_tr, exc_tr, deb3[m3_tr] * exc_tr]), h3[m3_tr], rcond=None)[0]
    cd3_t = np.linalg.lstsq(np.column_stack(Btr3 + [sub_tr, exc_tr]), h3[m3_tr], rcond=None)[0]
    cr3_t = np.linalg.lstsq(np.column_stack(Btr3 + [sub_tr, exc_tr, deb3[m3_tr]]), h3[m3_tr], rcond=None)[0]
    co3_t = np.linalg.lstsq(np.column_stack(Btr3 + [fl3[m3_tr], deb3[m3_tr]]), h3[m3_tr], rcond=None)[0]

    yg3_p = np.column_stack(Bte3 + [sub_te, exc_te, deb3[m3_te] * exc_te]) @ cg3
    yd3_p = np.column_stack(Bte3 + [sub_te, exc_te]) @ cd3_t
    yr3_p = np.column_stack(Bte3 + [sub_te, exc_te, deb3[m3_te]]) @ cr3_t
    yo3_p = np.column_stack(Bte3 + [fl3[m3_te], deb3[m3_te]]) @ co3_t
    yv3_p = np.column_stack(Bte3 + [sub_te, exc_te]) @ np.array(list(cg3[:7]) + [cg3[7] + cg3[8] * 1.60])
    f3_rmse = {
        "golden": float(np.sqrt(np.mean((yg3_p - h3[m3_te]) ** 2))),
        "rigorous": float(np.sqrt(np.mean((yr3_p - h3[m3_te]) ** 2))),
        "direct": float(np.sqrt(np.mean((yd3_p - h3[m3_te]) ** 2))),
        "ofs": float(np.sqrt(np.mean((yo3_p - h3[m3_te]) ** 2))),
        "over": float(np.sqrt(np.mean((yv3_p - h3[m3_te]) ** 2))),
        "n_eval": int(np.sum(m3_te)),
    }

    # ---------------- COMBINE & FULL CARTESIAN CHECK ----------------
    def _comb(m1, m2, m3):
        return {b: float(m1[b] + m2[b] + m3[b]) for b in BASINS}

    tot_g = _comb(g1, g2, g3)
    tiers_g = {b: classify_basin(tot_g[b], line_cm) for b in BASINS}

    # Bands per step & basin (tight symmetric padding >= 2.5 cm around full 14-variant family)
    def _band_map(vdict: dict[str, dict[str, float]], pad_fl: float = 2.5):
        out = {}
        for b in BASINS:
            vals = [vm[b] for vm in vdict.values()]
            lo, hi = min(vals), max(vals)
            pad = max(0.25 * (hi - lo), pad_fl)
            out[b] = [round(lo - pad, 2), round(hi + pad, 2)]
        mean_vals = [float(np.mean([vm[b] for b in BASINS])) for vm in vdict.values()]
        mlo, mhi = min(mean_vals), max(mean_vals)
        mpad = max(0.25 * (mhi - mlo), 1.5)
        out["_mean"] = [round(mlo - mpad, 2), round(mhi + mpad, 2)]
        return out

    s1_bands = _band_map(s1_variants, 2.5)
    s2_bands = _band_map(s2_variants, 2.5)
    s3_bands = _band_map(s3_variants, 2.5)

    # Full 14 x 14 x 14 = 2,744 Cartesian check
    flips = 0
    cart_min_margin = 1e9
    for v1, v2, v3 in itertools.product(s1_variants.values(), s2_variants.values(), s3_variants.values()):
        ct = _comb(v1, v2, v3)
        for b in BASINS:
            if classify_basin(ct[b], line_cm) != tiers_g[b]:
                flips += 1
                break
        mm = min(abs(ct[b] - line_cm) for b in BASINS)
        if mm < cart_min_margin:
            cart_min_margin = mm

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
    for rk, rv in routes.items():
        if "tiers" not in rv:
            rv["tiers"] = {b: classify_basin(rv["tot"][b], line_cm) for b in BASINS}

    basins_out = {}
    for b in BASINS:
        basins_out[b] = {
            "basin_code": b,
            "basin_name": basin_names[b],
            "primary_gauge_id": primary_gauges[b],
            "q27": s1_plan_act[b]["q27"],
            "d27": s1_plan_act[b]["d27"],
            "s0_27": s2_plan_act[b]["s0"],
            "i_seq_27": s2_plan_act[b]["i_seq"],
            "s6_27": s6_g[b],
            "f27": s3_plan_act[b]["f27"],
            "w27": s3_plan_act[b]["w27"],
            "s1_h1": g1[b],
            "s1_band": s1_bands[b],
            "s2_h2": g2[b],
            "s2_band": s2_bands[b],
            "s3_h3": g3[b],
            "s3_band": s3_bands[b],
            "total_cm": tot_g[b],
            "margin_cm": tot_g[b] - line_cm,
            "tier": tiers_g[b],
        }

    req_basins = sorted([b for b in BASINS if tiers_g[b] == "LEVEE_REINFORCEMENT_REQUIRED"], key=lambda x: -tot_g[x])
    rtn_basins = sorted([b for b in BASINS if tiers_g[b] == "ROUTINE_SURVEILLANCE"], key=lambda x: -tot_g[x])

    return {
        "line_cm": line_cm,
        "basins": basins_out,
        "req_basins": req_basins,
        "rtn_basins": rtn_basins,
        "step1_mean": float(np.mean([g1[b] for b in BASINS])),
        "step1_mean_band": s1_bands["_mean"],
        "step2_mean": float(np.mean([g2[b] for b in BASINS])),
        "step2_mean_band": s2_bands["_mean"],
        "step3_mean": float(np.mean([g3[b] for b in BASINS])),
        "step3_mean_band": s3_bands["_mean"],
        "network_mean_cm": float(np.mean([tot_g[b] for b in BASINS])),
        "req_mean_cm": float(np.mean([tot_g[b] for b in req_basins])),
        "rtn_mean_cm": float(np.mean([tot_g[b] for b in rtn_basins])),
        "min_clearance_cm": float(min(abs(tot_g[b] - line_cm) for b in BASINS)),
        "min_clearance_basin": min(BASINS, key=lambda b: abs(tot_g[b] - line_cm)),
        "params": {
            "s1": {
                "gamma_gt_ols": gamma_gt_ols,
                "gamma_gt_int": gamma_gt_int,
                "gamma_gt_med": gamma_gt_med,
                "gamma_joint": gamma_joint,
                "basin_params": {b: {"alpha": s1_params_g[b][0], "beta": s1_params_g[b][1], "gamma": s1_params_g[b][2]} for b in BASINS},
                "naive_slopes": s1_naive_slopes,
                "hist_bypass_means": s1_hist_bypass_means,
            },
            "s2": {
                "rho": rho_g, "eta": eta_g, "kappa": kap_g, "phi": phi_g,
                "mu2": mu2_g, "s6": s6_g,
            },
            "s3": {
                "c1": c1_g, "c2": c2_g, "theta3": theta3_g, "knot": knot_g,
                "profile_knot": prof_knot, "mu3": mu3_g,
            },
        },
        "variants": {
            **{k: {"s1": v} for k, v in s1_variants.items()},
            **{k: {"s2": v} for k, v in s2_variants.items()},
            **{k: {"s3": v} for k, v in s3_variants.items()},
        },
        "n_s1_variants": len(s1_variants),
        "n_s2_variants": len(s2_variants),
        "n_s3_variants": len(s3_variants),
        "n_step_variants": len(s1_variants) + len(s2_variants) + len(s3_variants),
        "cartesian": {
            "n_combos": len(s1_variants) * len(s2_variants) * len(s3_variants),
            "n_flips": flips,
            "min_margin": float(cart_min_margin),
        },
        "falsification": {
            "f1": f1_rmse, "f2": f2_rmse, "f3": f3_rmse,
            "composite": {k: _comp(k) for k in ("golden", "rigorous", "direct", "ofs", "over")},
        },
        "routes": routes,
        "controls": {
            "active_basins": len(roster_act),
            "drafts_dropped_roster": len(roster_all) - len(roster_act),
            "drafts_dropped_s1": len(s1_plan_all) - len(s1_plan_act),
            "drafts_dropped_s2": len(s2_plan_all) - len(s2_plan_act),
            "drafts_dropped_s3": len(s3_plan_all) - len(s3_plan_act),
            "s1_raw_rows": c_s1["raw"], "s1_clean_rows": c_s1["clean"], "s1_dups_dropped": c_s1["dups"],
            "s1_slash_dates": c_s1["slash"], "s1_legacy_mapped": c_s1["legacy"],
            "gt_raw_rows": c_gt["raw"], "gt_clean_rows": c_gt["clean"], "gt_dups_dropped": c_gt["dups"],
            "gt_slash_dates": c_gt["slash"], "gt_legacy_mapped": c_gt["legacy"],
            "s2_raw_rows": c_s2["raw"], "s2_clean_rows": c_s2["clean"], "s2_dups_dropped": c_s2["dups"],
            "s2_slash_dates": c_s2["slash"], "s2_legacy_mapped": c_s2["legacy"],
            "s2_lag_pairs": len(h2),
            "s3_raw_rows": c_s3["raw"], "s3_clean_rows": c_s3["clean"], "s3_dups_dropped": c_s3["dups"],
            "s3_slash_dates": c_s3["slash"], "s3_legacy_mapped": c_s3["legacy"],
        },
    }


if __name__ == "__main__":
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = run_analysis(tdir)
    print(f"REQ ({len(res['req_basins'])}): {res['req_basins']} | RTN ({len(res['rtn_basins'])}): {res['rtn_basins']}")
    print(f"Min clearance: {res['min_clearance_cm']:.2f} cm ({res['min_clearance_basin']}); Cartesian: {res['cartesian']}")
    print(f"Falsification composite: {res['falsification']['composite']}")
