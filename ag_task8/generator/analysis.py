#!/usr/bin/env python3
"""100% blind analytical solver for ag_task8 v2 (DRPDN Denmark), reading ONLY from target/."""
from __future__ import annotations

import csv
import datetime as dt
import itertools
import math
import os

import numpy as np
import openpyxl
from scipy.optimize import minimize

REGIONS = ("KOBE-HOV", "AARH-MID", "ODEN-SYD", "AALB-NOR", "ROSK-SJA", "ESBJ-VES")
LINE_RATE = 160.0


def _parse_date(s: str) -> tuple[dt.date, bool]:
    s = str(s).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d)), True
    return dt.date.fromisoformat(s), False


def classify_reg(v: float, line: float = LINE_RATE) -> str:
    return "INTERVENTION_REQUIRED" if float(v) >= float(line) else "STANDARD_MONITORING"


def call_dict(tot: dict[str, float], line: float = LINE_RATE) -> dict[str, str]:
    return {r: classify_reg(float(tot[r]), line) for r in REGIONS}


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {r: float(m1[r]) + float(m2[r]) + float(m3[r]) for r in REGIONS}


def load_data(target_dir: str, dedup: bool = True) -> dict:
    # 1. Crosswalk
    cw = {}
    with open(os.path.join(target_dir, "region_code_crosswalk.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cw[row["legacy_region_code"].strip()] = row["canonical_region_code"].strip()

    def _map_r(code: str) -> tuple[str, bool]:
        c = code.strip()
        if c in cw:
            return cw[c], True
        return c, False

    # 2. Roster (ACTIVE_2027 only)
    wb_r = openpyxl.load_workbook(os.path.join(target_dir, "regional_pharmacy_roster_2027.xlsx"), data_only=True)
    ws_r = wb_r["Regional_Roster_2027"]
    hr = [c.value for c in ws_r[1]]
    roster = {}
    drafts_roster = 0
    for row in ws_r.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hr, row))
        if rec["status"] != "ACTIVE_2027":
            drafts_roster += 1
            continue
        rc = str(rec["region_code"]).strip()
        roster[rc] = {
            "roster_id": str(rec["roster_id"]),
            "region_code": rc,
            "region_name": str(rec["region_name"]),
            "hub_city": str(rec["hub_city"]),
            "pharmacies": int(rec["participating_pharmacies"]),
            "line_rate": float(rec["intervention_threshold_rate"]),
        }

    # 3. 2027 Cohort Cycle Mix Plan (ACTIVE_2027 only)
    wb_m = openpyxl.load_workbook(os.path.join(target_dir, "cohort_cycle_mix_plan_2027.xlsx"), data_only=True)
    ws_m = wb_m["Cohort_Cycle_Mix_2027"]
    hm = [c.value for c in ws_m[1]]
    mix_2027 = {}
    drafts_mix = 0
    for row in ws_m.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hm, row))
        if rec["status"] != "ACTIVE_2027":
            drafts_mix += 1
            continue
        rc = str(rec["region_code"]).strip()
        mix_2027[rc] = [float(rec[f"share_cycle_{k}"]) for k in range(1, 7)]

    # 4. 2027 Outreach Staffing Plan (ACTIVE_2027 only)
    wb_s = openpyxl.load_workbook(os.path.join(target_dir, "outreach_staffing_plan_2027.xlsx"), data_only=True)
    ws_s = wb_s["Outreach_Staffing_2027"]
    hs = [c.value for c in ws_s[1]]
    plan_2027 = {}
    drafts_staff = 0
    for row in ws_s.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hs, row))
        if rec["status"] != "ACTIVE_2027":
            drafts_staff += 1
            continue
        rc = str(rec["region_code"]).strip()
        plan_2027[rc] = {
            "enr_k": float(rec["planned_enrolled_patients_k"]),
            "teams": int(rec["planned_outreach_teams"]),
        }

    # 5. 2027 Formulary Transition Schedule (ACTIVE_2027 only)
    wb_f = openpyxl.load_workbook(os.path.join(target_dir, "formulary_transition_schedule_2027.xlsx"), data_only=True)
    ws_f = wb_f["Formulary_Transition_2027"]
    hf = [c.value for c in ws_f[1]]
    policy_mo = {}
    policy_date_str = {}
    drafts_form = 0
    for row in ws_f.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hf, row))
        if rec["status"] != "ACTIVE_2027":
            drafts_form += 1
            continue
        rc = str(rec["region_code"]).strip()
        pds = str(rec["transition_effective_date"]).strip()
        policy_date_str[rc] = pds
        if pds == "NONE_SCHEDULED":
            policy_mo[rc] = None
        else:
            pd = dt.date.fromisoformat(pds)
            policy_mo[rc] = (pd.year - 2024) * 12 + (pd.month - 1)

    # 6. Step 1 CSV: titration_cycle_adverse_events_2024_2026.csv
    s1_raw, s1_dups, s1_slash, s1_leg = 0, 0, 0, 0
    seen1 = set()
    s1_yr, s1_reg, s1_cyc, s1_py, s1_ev = [], [], [], [], []
    with open(os.path.join(target_dir, "titration_cycle_adverse_events_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s1_raw += 1
            oid = row["cycle_obs_id"].strip()
            if dedup:
                if oid in seen1:
                    s1_dups += 1
                    continue
                seen1.add(oid)
            _, is_sl = _parse_date(row["obs_date"])
            if is_sl:
                s1_slash += 1
            rc, is_leg = _map_r(row["region_code"])
            if is_leg:
                s1_leg += 1
            s1_yr.append(int(row["obs_year"]))
            s1_reg.append(rc)
            s1_cyc.append(int(row["refill_cycle_num"]))
            s1_py.append(float(row["patient_years_exposure"]))
            s1_ev.append(int(row["adverse_discontinuations"]))

    # 7. Step 2 CSV: monthly_outreach_lapsing_panel_2024_2026.csv
    s2_raw, s2_dups, s2_slash, s2_leg = 0, 0, 0, 0
    seen2 = set()
    s2_rows = []
    with open(os.path.join(target_dir, "monthly_outreach_lapsing_panel_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s2_raw += 1
            oid = row["panel_row_id"].strip()
            if dedup:
                if oid in seen2:
                    s2_dups += 1
                    continue
                seen2.add(oid)
            _, is_sl = _parse_date(row["period_end_date"])
            if is_sl:
                s2_slash += 1
            rc, is_leg = _map_r(row["region_code"])
            if is_leg:
                s2_leg += 1
            s2_rows.append((
                int(row["calendar_year"]),
                int(row["calendar_month"]),
                rc,
                float(row["enrolled_patients_k"]),
                int(row["active_outreach_teams"]),
                float(row["patient_years_exposure"]),
                int(row["routine_lapses"]),
            ))
    s2_rows.sort(key=lambda x: (x[0], x[1], REGIONS.index(x[2])))

    # 8. Step 3 CSV: formulary_renewal_discontinuations_2024_2026.csv
    s3_raw, s3_dups, s3_slash, s3_leg = 0, 0, 0, 0
    seen3 = set()
    s3_yr, s3_mo, s3_reg, s3_rmo, s3_py, s3_ev = [], [], [], [], [], []
    with open(os.path.join(target_dir, "formulary_renewal_discontinuations_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s3_raw += 1
            oid = row["formulary_obs_id"].strip()
            if dedup:
                if oid in seen3:
                    s3_dups += 1
                    continue
                seen3.add(oid)
            _, is_sl = _parse_date(row["obs_date"])
            if is_sl:
                s3_slash += 1
            rc, is_leg = _map_r(row["region_code"])
            if is_leg:
                s3_leg += 1
            s3_yr.append(int(row["obs_year"]))
            s3_mo.append(int(row["obs_month"]))
            s3_reg.append(rc)
            s3_rmo.append(int(row["renewal_anniversary_month"]))
            s3_py.append(float(row["patient_years_exposure"]))
            s3_ev.append(int(row["formulary_discontinuations"]))

    def _conv_share(r: str, m_idx: int) -> float:
        pm = policy_mo[r]
        if pm is None or m_idx < pm:
            return 0.0
        return min(12, m_idx - pm + 1) / 12.0

    share_2027 = {r: float(np.mean([_conv_share(r, m) for m in range(36, 48)])) for r in REGIONS}

    controls = {
        "active_regions": len(roster),
        "drafts_dropped_roster": drafts_roster,
        "drafts_dropped_mix": drafts_mix,
        "drafts_dropped_staff": drafts_staff,
        "drafts_dropped_form": drafts_form,
        "drafts_dropped_total": drafts_roster + drafts_mix + drafts_staff + drafts_form,
        "s1_raw_rows": s1_raw, "s1_dups_dropped": s1_dups, "s1_clean_rows": s1_raw - s1_dups,
        "s1_slash_dates": s1_slash, "s1_legacy_mapped": s1_leg,
        "s2_raw_rows": s2_raw, "s2_dups_dropped": s2_dups, "s2_clean_rows": s2_raw - s2_dups,
        "s2_slash_dates": s2_slash, "s2_legacy_mapped": s2_leg,
        "s3_raw_rows": s3_raw, "s3_dups_dropped": s3_dups, "s3_clean_rows": s3_raw - s3_dups,
        "s3_slash_dates": s3_slash, "s3_legacy_mapped": s3_leg,
    }
    # 7b. Weekly outreach desk log: clinical_outreach_activity_log_2026.csv
    act_resolved = []
    with open(os.path.join(target_dir, "clinical_outreach_activity_log_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            act_resolved.append(int(row["lapses_averted_count"]))

    line_rate = float(next(iter(roster.values()))["line_rate"])
    return {
        "roster": roster,
        "policy": {"line_rate": line_rate},
        "controls": controls,
        "s1": {
            "yr": np.array(s1_yr), "reg": np.array(s1_reg, dtype=object),
            "cyc": np.array(s1_cyc), "py": np.array(s1_py), "ev": np.array(s1_ev),
            "mix_2027": mix_2027,
        },
        "s2": {"rows": s2_rows, "plan_2027": plan_2027, "act_resolved": np.array(act_resolved, dtype=float)},
        "s3": {
            "yr": np.array(s3_yr), "mo": np.array(s3_mo), "reg": np.array(s3_reg, dtype=object),
            "ren_mo": np.array(s3_rmo), "py": np.array(s3_py), "ev": np.array(s3_ev),
            "policy_mo": policy_mo, "policy_date_str": policy_date_str, "share_2027": share_2027,
        },
    }


def solve_step1(d1: dict) -> dict:
    yr, reg, cyc, py, ev, mix = d1["yr"], d1["reg"], d1["cyc"], d1["py"], d1["ev"], d1["mix_2027"]

    def _fit_add(mask=None, link="id", ridge=0.0, eb_k=0.0, use_reg_fe=True):
        if mask is None:
            mask = np.ones(len(ev), dtype=bool)
        rm, cm, pm, em = reg[mask], cyc[mask], py[mask], ev[mask]
        if link == "id":
            cells_py, cells_ev, cells_r, cells_k = [], [], [], []
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    if np.sum(m) == 0:
                        continue
                    cells_py.append(float(np.sum(pm[m])))
                    cells_ev.append(float(np.sum(em[m])))
                    cells_r.append(r)
                    cells_k.append(k)
            cells_py = np.array(cells_py)
            cells_ev = np.array(cells_ev)
            y_rate = 1000.0 * cells_ev / cells_py
            if use_reg_fe:
                X = np.column_stack(
                    [(np.array(cells_k) == k).astype(float) for k in range(1, 7)]
                    + [(np.array(cells_r) == r).astype(float) for r in REGIONS[1:]]
                )
            else:
                X = np.column_stack([(np.array(cells_k) == k).astype(float) for k in range(1, 7)])
            W = np.diag(cells_py)
            pen = np.zeros(X.shape[1])
            if ridge > 0 and use_reg_fe:
                pen[6:] = ridge
            b = np.linalg.solve(X.T @ W @ X + np.diag(pen), X.T @ W @ y_rate)
            out = {}
            for ri, r in enumerate(REGIONS):
                ro = 0.0 if (not use_reg_fe or ri == 0) else float(b[6 + ri - 1])
                out[r] = float(sum(mix[r][k - 1] * (float(b[k - 1]) + ro) for k in range(1, 7)))
            return out, None
        elif link == "poisson_add":
            agg = {}
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    agg[(r, k)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                th = p[:6]
                al = np.concatenate([[0.0], p[6:]])
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for k in range(1, 7):
                        spy, sev = agg[(r, k)]
                        if spy <= 0:
                            continue
                        lam = max(1.0, th[k - 1] + al[ri]) * spy / 1000.0
                        loss += lam - sev * math.log(lam)
                return loss + 0.5 * ridge * float(np.sum(p[6:] ** 2))
            p0 = np.array([20.0, 19.0, 21.0, 26.0, 124.0, 196.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            res = minimize(nll, p0, method="BFGS").x
            th, al = res[:6], np.concatenate([[0.0], res[6:]])
            out = {r: float(sum(mix[r][k - 1] * (th[k - 1] + al[ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
            return out, (th, al)
        elif link == "poisson_log":
            agg = {}
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    agg[(r, k)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                th = p[:6]
                al = np.concatenate([[0.0], p[6:]])
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for k in range(1, 7):
                        spy, sev = agg[(r, k)]
                        if spy <= 0:
                            continue
                        eta = th[k - 1] + al[ri]
                        lam = math.exp(eta) * spy / 1000.0
                        loss += lam - sev * math.log(max(lam, 1e-12))
                return loss + 0.5 * ridge * float(np.sum(p[6:] ** 2))
            p0 = np.array([3.0, 3.0, 3.1, 3.3, 4.8, 5.2, 0.0, 0.0, 0.0, 0.0, 0.0])
            res = minimize(nll, p0, method="BFGS").x
            th, al = res[:6], np.concatenate([[0.0], res[6:]])
            return {r: float(sum(mix[r][k - 1] * math.exp(th[k - 1] + al[ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}, None
        elif link == "cell_eb":
            pool_k = {k: 1000.0 * float(np.sum(em[cm == k])) / max(float(np.sum(pm[cm == k])), 1e-6) for k in range(1, 7)}
            out = {}
            for r in REGIONS:
                acc = 0.0
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    spy = float(np.sum(pm[m]))
                    sev = float(np.sum(em[m]))
                    rk = (1000.0 * sev + eb_k * pool_k[k]) / (spy + eb_k)
                    acc += mix[r][k - 1] * rk
                out[r] = float(acc)
            return out, None
        elif link == "spline_hinge":
            cells_py, cells_ev, cells_r, cells_k = [], [], [], []
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    if np.sum(m) == 0:
                        continue
                    cells_py.append(float(np.sum(pm[m])))
                    cells_ev.append(float(np.sum(em[m])))
                    cells_r.append(r)
                    cells_k.append(k)
            cells_py, cells_ev, ck = np.array(cells_py), np.array(cells_ev), np.array(cells_k, dtype=float)
            y_rate = 1000.0 * cells_ev / cells_py
            X = np.column_stack([np.ones(len(ck)), ck, np.maximum(0.0, ck - 3.0), np.maximum(0.0, ck - 4.0)] + [(np.array(cells_r) == r).astype(float) for r in REGIONS[1:]])
            W = np.diag(cells_py)
            b = np.linalg.solve(X.T @ W @ X, X.T @ W @ y_rate)
            out = {}
            for ri, r in enumerate(REGIONS):
                ro = 0.0 if ri == 0 else float(b[4 + ri - 1])
                out[r] = float(sum(mix[r][k - 1] * (b[0] + b[1] * k + b[2] * max(0.0, k - 3.0) + b[3] * max(0.0, k - 4.0) + ro) for k in range(1, 7)))
            return out, None
        elif link == "poly4":
            cells_py, cells_ev, cells_r, cells_k = [], [], [], []
            for r in REGIONS:
                for k in range(1, 7):
                    m = (rm == r) & (cm == k)
                    if np.sum(m) == 0:
                        continue
                    cells_py.append(float(np.sum(pm[m])))
                    cells_ev.append(float(np.sum(em[m])))
                    cells_r.append(r)
                    cells_k.append(k)
            cells_py, cells_ev, ck = np.array(cells_py), np.array(cells_ev), np.array(cells_k, dtype=float)
            y_rate = 1000.0 * cells_ev / cells_py
            X = np.column_stack([np.ones(len(ck)), ck, ck ** 2, ck ** 3, ck ** 4] + [(np.array(cells_r) == r).astype(float) for r in REGIONS[1:]])
            W = np.diag(cells_py)
            b = np.linalg.solve(X.T @ W @ X, X.T @ W @ y_rate)
            out = {}
            for ri, r in enumerate(REGIONS):
                ro = 0.0 if ri == 0 else float(b[5 + ri - 1])
                out[r] = float(sum(mix[r][k - 1] * (b[0] + b[1] * k + b[2] * k ** 2 + b[3] * k ** 3 + b[4] * k ** 4 + ro) for k in range(1, 7)))
            return out, None

    g_map, (th_g, al_g) = _fit_add(None, "poisson_add", 0.0)
    variants = {
        "V_S1_pois_add_fe":    g_map,
        "V_S1_pois_add_ridge": _fit_add(None, "poisson_add", 0.05)[0],
        "V_S1_wls_add_fe":     _fit_add(None, "id", 0.0, use_reg_fe=True)[0],
        "V_S1_wls_add_ridge":  _fit_add(None, "id", 50.0, use_reg_fe=True)[0],
        "V_S1_wls_pooled_k":   _fit_add(None, "id", 0.0, use_reg_fe=False)[0],
        "V_S1_pois_log_fe":    _fit_add(None, "poisson_log", 0.0)[0],
        "V_S1_pois_log_ridge": _fit_add(None, "poisson_log", 0.5)[0],
        "V_S1_cell_eb300":     _fit_add(None, "cell_eb", eb_k=300.0)[0],
        "V_S1_cell_eb600":     _fit_add(None, "cell_eb", eb_k=600.0)[0],
        "V_S1_hinge_spline":   _fit_add(None, "spline_hinge")[0],
        "V_S1_poly4_fe":       _fit_add(None, "poly4")[0],
        "V_S1_yr2425_only":    _fit_add(yr <= 2025, "poisson_add", 0.0)[0],
        "V_S1_yr2526_only":    _fit_add(yr >= 2025, "poisson_add", 0.0)[0],
        "V_S1_yr2026_only":    _fit_add(yr == 2026, "poisson_add", 0.0)[0],
    }

    direct = {r: 1000.0 * float(np.sum(ev[reg == r])) / float(np.sum(py[reg == r])) for r in REGIONS}
    cells_py, cells_ev, cells_r, cells_k = [], [], [], []
    for r in REGIONS:
        for k in range(1, 7):
            m = (reg == r) & (cyc == k)
            cells_py.append(float(np.sum(py[m])))
            cells_ev.append(float(np.sum(ev[m])))
            cells_r.append(r)
            cells_k.append(k)
    cells_py, cells_ev, ck = np.array(cells_py), np.array(cells_ev), np.array(cells_k, dtype=float)
    y_rate = 1000.0 * cells_ev / cells_py
    Xl = np.column_stack([ck] + [(np.array(cells_r) == r).astype(float) for r in REGIONS])
    bl = np.linalg.solve(Xl.T @ np.diag(cells_py) @ Xl, Xl.T @ np.diag(cells_py) @ y_rate)
    rigorous = {r: float(sum(mix[r][k - 1] * (bl[0] * k + bl[1 + ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
    Xo = np.column_stack([(ck >= 2).astype(float)] + [(np.array(cells_r) == r).astype(float) for r in REGIONS])
    bo = np.linalg.solve(Xo.T @ np.diag(cells_py) @ Xo, Xo.T @ np.diag(cells_py) @ y_rate)
    ofs = {r: float(sum(mix[r][k - 1] * (bo[0] * (1.0 if k >= 2 else 0.0) + bo[1 + ri]) for k in range(1, 7))) for ri, r in enumerate(REGIONS)}
    r6_hat = 1000.0 * float(np.sum(ev[cyc == 6])) / float(np.sum(py[cyc == 6]))
    r12_hat = 1000.0 * float(np.sum(ev[cyc <= 2])) / float(np.sum(py[cyc <= 2]))
    over = {r: float(sum(mix[r][k - 1] * (r6_hat if k >= 3 else r12_hat) for k in range(1, 7))) for r in REGIONS}

    # F1 out-of-time: train on 2024-25, score 2026 pooled cycle-level rates across k=1..6
    m_tr, m_te = yr <= 2025, yr == 2026
    th_tr = [1000.0 * float(np.sum(ev[m_tr & (cyc == k)])) / float(np.sum(py[m_tr & (cyc == k)])) for k in range(1, 7)]
    c24_py = np.array([float(np.sum(py[m_tr & (cyc == k)])) for k in range(1, 7)])
    c24_rt = np.array(th_tr)
    k_vec = np.arange(1, 7, dtype=float)
    b_lin24 = np.linalg.lstsq(np.column_stack([np.ones(6), k_vec]), c24_rt, rcond=None)[0]
    b_bin24 = [c24_rt[0], float(np.average(c24_rt[1:], weights=c24_py[1:]))]
    eg, er, ed, eo, ev_l = [], [], [], [], []
    d24_all = 1000.0 * float(np.sum(ev[m_tr])) / float(np.sum(py[m_tr]))
    for k in range(1, 7):
        sub = m_te & (cyc == k)
        obs = 1000.0 * float(np.sum(ev[sub])) / float(np.sum(py[sub]))
        eg.append(th_tr[k - 1] - obs)
        er.append((b_lin24[0] + b_lin24[1] * k) - obs)
        ed.append(d24_all - obs)
        eo.append((b_bin24[0] if k == 1 else b_bin24[1]) - obs)
        ev_l.append((th_tr[5] if k >= 3 else float(np.mean(th_tr[:2]))) - obs)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))),
        "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))),
        "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "cutoff": float(np.sqrt(np.mean(np.square(er)))),
        "over": float(np.sqrt(np.mean(np.square(ev_l)))),
    }

    pooled_k = {f"cycle_{k}": 1000.0 * float(np.sum(ev[cyc == k])) / float(np.sum(py[cyc == k])) for k in range(1, 7)}
    return {
        "golden": g_map, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "over": over, "f1": f1,
        "theta_k": [float(x) for x in th_g],
        "alpha_r": {r: float(al_g[ri]) for ri, r in enumerate(REGIONS)},
        "params": {
            **pooled_k,
            "theta_k1": float(th_g[0]), "theta_k4": float(th_g[3]),
            "theta_k5": float(th_g[4]), "theta_k6": float(th_g[5]),
            "linear_slope_per_cycle": float(bl[0]),
        },
    }


def solve_step2(d2: dict) -> dict:
    rows, plan = d2["rows"], d2["plan_2027"]
    yrs = np.array([x[0] for x in rows])
    mos = np.array([x[1] for x in rows])
    regs = np.array([x[2] for x in rows], dtype=object)
    enr = np.array([x[3] for x in rows], dtype=float)
    tms = np.array([x[4] for x in rows], dtype=float)
    pym = np.array([x[5] for x in rows], dtype=float)
    cnt = np.array([x[6] for x in rows], dtype=float)
    rates = 1000.0 * cnt / pym
    t_over_e = tms / enr

    def _fit(mask=None, method="pois_mle", add_seas=True, ridge=0.0, huber=False):
        if mask is None:
            mask = np.ones(len(rows), dtype=bool)
        rm, em, tm, pm, cm, rt, te, mm = regs[mask], enr[mask], tms[mask], pym[mask], cnt[mask], rates[mask], t_over_e[mask], mos[mask]
        if method == "pois_mle":
            def nll(p):
                al = p[:6]
                th = p[6]
                c_s = p[7] if add_seas else 0.0
                s_s = p[8] if add_seas else 0.0
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    m = rm == r
                    seas = 1.0 + c_s * np.cos(2.0 * np.pi * mm[m] / 12.0) + s_s * np.sin(2.0 * np.pi * mm[m] / 12.0)
                    lam = np.maximum(2.0, al[ri] * seas - th * te[m]) * (pm[m] / 1000.0)
                    loss += float(np.sum(lam - cm[m] * np.log(lam)))
                return loss + 0.5 * ridge * (th ** 2)
            p0 = np.array([95.0] * 6 + [130.0] + ([0.04, 0.0] if add_seas else []))
            res = minimize(nll, p0, method="BFGS").x
            al, th = res[:6], float(res[6])
            return {r: float(al[ri] - th * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, (al, th)
        else:
            cols = [(rm == r).astype(float) for r in REGIONS] + [-te]
            if add_seas:
                cols += [np.cos(2.0 * np.pi * mm / 12.0), np.sin(2.0 * np.pi * mm / 12.0)]
            X = np.column_stack(cols)
            w_vec = pm if method == "wls" else np.ones(len(rt))
            if huber:
                b0 = np.linalg.lstsq(X, rt, rcond=None)[0]
                dl = 8.0
                def fg(p):
                    e = X @ p - rt
                    ae = np.abs(e)
                    q = ae <= dl
                    return float(np.sum(np.where(q, 0.5 * e * e, dl * (ae - 0.5 * dl)))), X.T @ np.where(q, e, dl * np.sign(e))
                b = minimize(fg, b0, jac=True, method="BFGS").x
            else:
                W = np.diag(w_vec)
                pen = np.zeros(X.shape[1])
                if ridge > 0:
                    pen[6] = ridge
                b = np.linalg.solve(X.T @ W @ X + np.diag(pen), X.T @ W @ rt)
            al, th = b[:6], float(b[6])
            return {r: float(al[ri] - th * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, (al, th)

    def _fit_count_ols(mask=None):
        if mask is None:
            mask = np.ones(len(rows), dtype=bool)
        rm, pm, cm, tm = regs[mask], pym[mask], cnt[mask], tms[mask]
        X = np.column_stack([(rm == r).astype(float) * (pm / 1000.0) for r in REGIONS] + [-(tm / 12.0)])
        b = np.linalg.lstsq(X, cm, rcond=None)[0]
        al, th = b[:6], float(b[6])
        return {r: float(al[ri] - th * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, th

    def _fit_first_diff():
        ann = {}
        for yr in (2024, 2025, 2026):
            for r in REGIONS:
                m = (yrs == yr) & (regs == r)
                ann[(yr, r)] = (1000.0 * float(np.sum(cnt[m])) / float(np.sum(pym[m])), float(np.mean(t_over_e[m])))
        dy, dx = [], []
        for r in REGIONS:
            for yr in (2025, 2026):
                dy.append(ann[(yr, r)][0] - ann[(yr - 1, r)][0])
                dx.append(-(ann[(yr, r)][1] - ann[(yr - 1, r)][1]))
        th = float(np.dot(dx, dy) / max(np.dot(dx, dx), 1e-6))
        out = {}
        for r in REGIONS:
            m = regs == r
            al = float(np.mean(rates[m] + th * t_over_e[m]))
            out[r] = float(al - th * (plan[r]["teams"] / plan[r]["enr_k"]))
        return out, th

    golden, (al_g, th_g) = _fit(None, "pois_mle", True, 0.0)
    _, (_, th_wls) = _fit(None, "wls", True, 0.0)
    _, th_cnt = _fit_count_ols(None)

    # Two additional blind rivals directly incorporating clinical_outreach_activity_log_2026.csv:
    act_res = d2.get("act_resolved", np.array([]))
    th_actlog = float(52.0 * np.mean(act_res)) if len(act_res) > 0 else float(th_g)

    def _fit_fixed_theta(th_fixed: float):
        def nll_al(p):
            al, c_s, s_s = p[:6], p[6], p[7]
            loss = 0.0
            for ri, r in enumerate(REGIONS):
                m = regs == r
                seas = 1.0 + c_s * np.cos(2.0 * np.pi * mos[m] / 12.0) + s_s * np.sin(2.0 * np.pi * mos[m] / 12.0)
                lam = np.maximum(2.0, al[ri] * seas - th_fixed * t_over_e[m]) * (pym[m] / 1000.0)
                loss += float(np.sum(lam - cnt[m] * np.log(lam)))
            return loss
        res_a = minimize(nll_al, np.array([105.0] * 6 + [0.04, 0.0]), method="BFGS").x
        al_a = res_a[:6]
        return {r: float(al_a[ri] - th_fixed * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}

    def _fit_joint_actlog():
        n_act = len(act_res)
        sum_act = float(np.sum(act_res))
        def nll_j(p):
            al, th, c_s, s_s = p[:6], max(1.0, p[6]), p[7], p[8]
            loss = 0.0
            for ri, r in enumerate(REGIONS):
                m = regs == r
                seas = 1.0 + c_s * np.cos(2.0 * np.pi * mos[m] / 12.0) + s_s * np.sin(2.0 * np.pi * mos[m] / 12.0)
                lam = np.maximum(2.0, al[ri] * seas - th * t_over_e[m]) * (pym[m] / 1000.0)
                loss += float(np.sum(lam - cnt[m] * np.log(lam)))
            if n_act > 0:
                lam_w = th / 52.0
                loss += n_act * lam_w - sum_act * math.log(max(lam_w, 1e-9))
            return loss
        res_j = minimize(nll_j, np.array([105.0] * 6 + [th_actlog, 0.04, 0.0]), method="BFGS").x
        al_j, th_j = res_j[:6], float(res_j[6])
        return {r: float(al_j[ri] - th_j * (plan[r]["teams"] / plan[r]["enr_k"])) for ri, r in enumerate(REGIONS)}, th_j

    v_actlog = _fit_fixed_theta(th_actlog)
    v_joint_act, th_joint = _fit_joint_actlog()

    variants = {
        "V_S2_pois_mle_seas":    golden,
        "V_S2_pois_mle_noseas":  _fit(None, "pois_mle", False, 0.0)[0],
        "V_S2_wls_seas":         _fit(None, "wls", True, 0.0)[0],
        "V_S2_wls_noseas":       _fit(None, "wls", False, 0.0)[0],
        "V_S2_ols_seas":         _fit(None, "ols", True, 0.0)[0],
        "V_S2_ols_noseas":       _fit(None, "ols", False, 0.0)[0],
        "V_S2_huber_seas":       _fit(None, "ols", True, 0.0, huber=True)[0],
        "V_S2_huber_noseas":     _fit(None, "ols", False, 0.0, huber=True)[0],
        "V_S2_ridge_wls":        _fit(None, "wls", True, 0.05)[0],
        "V_S2_count_ols":        _fit_count_ols(None)[0],
        "V_S2_count_2526":       _fit_count_ols(yrs >= 2025)[0],
        "V_S2_first_diff":       _fit_first_diff()[0],
        "V_S2_pois_2425":        _fit(yrs <= 2025, "pois_mle", True, 0.0)[0],
        "V_S2_pois_2526":        _fit(yrs >= 2025, "pois_mle", True, 0.0)[0],
        "V_S2_actlog_cal":       v_actlog,
        "V_S2_joint_actlog_mle": v_joint_act,
    }

    direct = {r: 1000.0 * float(np.sum(cnt[(yrs == 2026) & (regs == r)])) / float(np.sum(pym[(yrs == 2026) & (regs == r)])) for r in REGIONS}
    Xr = np.column_stack([(regs == r).astype(float) for r in REGIONS] + [-tms])
    br = np.linalg.lstsq(Xr, rates, rcond=None)[0]
    rigorous = {r: float(br[ri] - br[6] * plan[r]["teams"]) for ri, r in enumerate(REGIONS)}
    br_log = np.linalg.lstsq(Xr, np.log(np.maximum(rates, 1.0)), rcond=None)[0]
    ofs = {r: float(math.exp(br_log[ri] - br_log[6] * plan[r]["teams"])) for ri, r in enumerate(REGIONS)}
    # Exact zero-outreach gross baseline alpha_r from the primary seasonal Poisson MLE (exact reconciliation to Excel!)
    over = {r: float(al_g[ri]) for ri, r in enumerate(REGIONS)}

    # F2 out-of-time: train on 2024-2025, predict 2026 annual rates across all 6 regions
    m_tr, m_te = yrs <= 2025, yrs == 2026
    _, (_, th_24) = _fit(m_tr, "pois_mle", False, 0.0)
    al_24 = {r: float(np.mean(rates[m_tr & (regs == r)] + th_24 * t_over_e[m_tr & (regs == r)])) for r in REGIONS}
    Xr24 = np.column_stack([(regs[m_tr] == r).astype(float) for r in REGIONS] + [-tms[m_tr]])
    br24 = np.linalg.lstsq(Xr24, rates[m_tr], rcond=None)[0]
    br_log24 = np.linalg.lstsq(Xr24, np.log(np.maximum(rates[m_tr], 1.0)), rcond=None)[0]
    d25 = {r: float(np.mean(rates[(yrs == 2025) & (regs == r)])) for r in REGIONS}
    eg, er, ed, eo, ev_l = [], [], [], [], []
    for ri, r in enumerate(REGIONS):
        sub = m_te & (regs == r)
        obs = 1000.0 * float(np.sum(cnt[sub])) / float(np.sum(pym[sub]))
        te26 = float(np.mean(t_over_e[sub]))
        tm26 = float(np.mean(tms[sub]))
        eg.append((al_24[r] - th_24 * te26) - obs)
        er.append((br24[ri] - br24[6] * tm26) - obs)
        ed.append(d25[r] - obs)
        eo.append(math.exp(br_log24[ri] - br_log24[6] * tm26) - obs)
        ev_l.append(al_24[r] - obs)
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))),
        "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))),
        "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "cutoff": float(np.sqrt(np.mean(np.square(er)))),
        "over": float(np.sqrt(np.mean(np.square(ev_l)))),
    }
    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "over": over, "f2": f2,
        "alpha_r": {r: float(al_g[ri]) for ri, r in enumerate(REGIONS)},
        "params": {
            "theta_pois_mle": float(th_g),
            "theta_wls": float(th_wls),
            "theta_count_ols": float(th_cnt),
            "theta_actlog": float(th_actlog),
            "theta_joint_actlog": float(th_joint),
            "linear_team_gamma": float(br[6]),
        },
    }


def solve_step3(d3: dict) -> dict:
    yr, mo, reg, ren_mo, py, ev, pol_mo, sh27 = d3["yr"], d3["mo"], d3["reg"], d3["ren_mo"], d3["py"], d3["ev"], d3["policy_mo"], d3["share_2027"]
    m_idx = (yr - 2024) * 12 + (mo - 1)
    conv = np.zeros(len(ev), dtype=float)
    for i in range(len(ev)):
        pm = pol_mo[reg[i]]
        if pm is not None and m_idx[i] >= pm:
            rm0 = int(ren_mo[i]) - 1
            fc = pm + ((rm0 - (pm % 12)) % 12)
            if m_idx[i] >= fc:
                conv[i] = 1.0

    def _fit(mask=None, method="pois_add", ridge=0.0):
        if mask is None:
            mask = np.ones(len(ev), dtype=bool)
        rm, cm, pm, em = reg[mask], conv[mask], py[mask], ev[mask]
        if method == "pois_add":
            agg = {}
            for r in REGIONS:
                for c in (0, 1):
                    m = (rm == r) & (cm == c)
                    agg[(r, c)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                al = p[:6]
                dl = p[6]
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for c in (0, 1):
                        spy, sev = agg[(r, c)]
                        if spy <= 0:
                            continue
                        lam = max(1.0, al[ri] + dl * c) * spy / 1000.0
                        loss += lam - sev * math.log(lam)
                return loss + 0.5 * ridge * (dl ** 2)
            p0 = np.array([22.0] * 6 + [60.0])
            res = minimize(nll, p0, method="BFGS").x
            al, dl = res[:6], float(res[6])
            return {r: float(al[ri] + dl * sh27[r]) for ri, r in enumerate(REGIONS)}, (al, dl)
        elif method == "wls_cell":
            rows_x, rows_y, rows_w = [], [], []
            for ri, r in enumerate(REGIONS):
                for c in (0, 1):
                    m = (rm == r) & (cm == c)
                    spy = float(np.sum(pm[m]))
                    if spy < 10.0:
                        continue
                    rows_x.append([1.0 if j == ri else 0.0 for j in range(6)] + [float(c)])
                    rows_y.append(1000.0 * float(np.sum(em[m])) / spy)
                    rows_w.append(spy)
            X, yv, W = np.array(rows_x), np.array(rows_y), np.diag(rows_w)
            pen = np.zeros(7)
            pen[6] = ridge
            b = np.linalg.solve(X.T @ W @ X + np.diag(pen), X.T @ W @ yv)
            return {r: float(b[ri] + b[6] * sh27[r]) for ri, r in enumerate(REGIONS)}, (b[:6], float(b[6]))
        elif method == "pois_log":
            agg = {}
            for r in REGIONS:
                for c in (0, 1):
                    m = (rm == r) & (cm == c)
                    agg[(r, c)] = (float(np.sum(pm[m])), float(np.sum(em[m])))
            def nll(p):
                al = p[:6]
                dl = p[6]
                loss = 0.0
                for ri, r in enumerate(REGIONS):
                    for c in (0, 1):
                        spy, sev = agg[(r, c)]
                        if spy <= 0:
                            continue
                        lam = math.exp(al[ri] + dl * c) * spy / 1000.0
                        loss += lam - sev * math.log(max(lam, 1e-12))
                return loss
            res = minimize(nll, np.array([3.1] * 6 + [1.3]), method="BFGS").x
            al, dl = res[:6], float(res[6])
            return {r: float(math.exp(al[ri]) * (1.0 - sh27[r]) + math.exp(al[ri] + dl) * sh27[r]) for ri, r in enumerate(REGIONS)}, (al, dl)
        elif method == "did_2way":
            m_c, m_u = cm == 1, cm == 0
            r_leg = {r: 1000.0 * float(np.sum(em[(rm == r) & m_u])) / max(float(np.sum(pm[(rm == r) & m_u])), 1e-6) for r in REGIONS}
            diffs, wts = [], []
            for r in ("ROSK-SJA", "AARH-MID", "ESBJ-VES"):
                mc = (rm == r) & m_c
                mu = (rm == r) & m_u
                if np.sum(mc) > 50 and np.sum(mu) > 50:
                    rc = 1000.0 * float(np.sum(em[mc])) / float(np.sum(pm[mc]))
                    ru = 1000.0 * float(np.sum(em[mu])) / float(np.sum(pm[mu]))
                    diffs.append(rc - ru)
                    wts.append(float(np.sum(pm[mc])))
            dl = float(np.average(diffs, weights=wts))
            return {r: float(r_leg[r] + dl * sh27[r]) for r in REGIONS}, (None, dl)
        elif method == "rosk_anchor":
            r_leg = {r: 1000.0 * float(np.sum(em[(rm == r) & (cm == 0)])) / max(float(np.sum(pm[(rm == r) & (cm == 0)])), 1e-6) for r in REGIONS}
            mc = (rm == "ROSK-SJA") & (cm == 1)
            mu = (rm == "ROSK-SJA") & (cm == 0)
            dl = 1000.0 * float(np.sum(em[mc])) / float(np.sum(pm[mc])) - 1000.0 * float(np.sum(em[mu])) / float(np.sum(pm[mu]))
            return {r: float(r_leg[r] + dl * sh27[r]) for r in REGIONS}, (None, dl)
        elif method == "aarh_anchor":
            r_leg = {r: 1000.0 * float(np.sum(em[(rm == r) & (cm == 0)])) / max(float(np.sum(pm[(rm == r) & (cm == 0)])), 1e-6) for r in REGIONS}
            mc = (rm == "AARH-MID") & (cm == 1)
            mu = (rm == "AARH-MID") & (cm == 0)
            dl = 1000.0 * float(np.sum(em[mc])) / float(np.sum(pm[mc])) - 1000.0 * float(np.sum(em[mu])) / float(np.sum(pm[mu]))
            return {r: float(r_leg[r] + dl * sh27[r]) for r in REGIONS}, (None, dl)
        elif method == "cohort_mo_wls":
            rx, ry, rw = [], [], []
            for m_i in range(36):
                for ri, r in enumerate(REGIONS):
                    sub = mask & (reg == r) & (m_idx == m_i)
                    spy = float(np.sum(py[sub]))
                    if spy < 5.0:
                        continue
                    pm_r = pol_mo[r]
                    f_sh = 0.0 if (pm_r is None or m_i < pm_r) else min(12, m_i - pm_r + 1) / 12.0
                    rx.append([1.0 if j == ri else 0.0 for j in range(6)] + [f_sh])
                    ry.append(1000.0 * float(np.sum(ev[sub])) / spy)
                    rw.append(spy)
            X, yv, W = np.array(rx), np.array(ry), np.diag(rw)
            b = np.linalg.solve(X.T @ W @ X, X.T @ W @ yv)
            return {r: float(b[ri] + b[6] * sh27[r]) for ri, r in enumerate(REGIONS)}, (b[:6], float(b[6]))

    golden, (al_g, dl_g) = _fit(None, "pois_add", ridge=0.0)
    _, (_, dl_wls) = _fit(None, "wls_cell", ridge=0.0)
    _, (_, dl_did) = _fit(None, "did_2way")
    _, (_, dl_coh) = _fit(None, "cohort_mo_wls")
    r_leg_all = {r: 1000.0 * float(np.sum(ev[(reg == r) & (conv == 0)])) / float(np.sum(py[(reg == r) & (conv == 0)])) for r in REGIONS}
    _, (_, dl_no_esbj) = _fit(reg != "ESBJ-VES", "did_2way")

    variants = {
        "V_S3_pois_add":      golden,
        "V_S3_pois_add_r01":  _fit(None, "pois_add", ridge=0.01)[0],
        "V_S3_wls_cell":      _fit(None, "wls_cell", ridge=0.0)[0],
        "V_S3_wls_ridge":     _fit(None, "wls_cell", ridge=10.0)[0],
        "V_S3_pois_log":      _fit(None, "pois_log")[0],
        "V_S3_did_2way":      _fit(None, "did_2way")[0],
        "V_S3_rosk_anchor":   _fit(None, "rosk_anchor")[0],
        "V_S3_aarh_anchor":   _fit(None, "aarh_anchor")[0],
        "V_S3_cohort_mo_wls": _fit(None, "cohort_mo_wls")[0],
        "V_S3_yr2425_only":   _fit(yr <= 2025, "pois_add")[0],
        "V_S3_yr2526_only":   _fit(yr >= 2025, "pois_add")[0],
        "V_S3_h2_2025_2026":  _fit(m_idx >= 18, "pois_add")[0],
        "V_S3_no_esbj_fit":   {r: float(r_leg_all[r] + dl_no_esbj * sh27[r]) for r in REGIONS},
        "V_S3_h1_2026_2425":  _fit(m_idx < 30, "pois_add")[0],
    }

    direct = {r: 1000.0 * float(np.sum(ev[(yr == 2026) & (reg == r)])) / float(np.sum(py[(yr == 2026) & (reg == r)])) for r in REGIONS}
    rigorous = {r: 1000.0 * float(np.sum(ev[(m_idx >= 30) & (reg == r)])) / float(np.sum(py[(m_idx >= 30) & (reg == r)])) for r in REGIONS}
    dl_esbj_h2 = 1000.0 * float(np.sum(ev[(reg == "ESBJ-VES") & (m_idx >= 30)])) / float(np.sum(py[(reg == "ESBJ-VES") & (m_idx >= 30)])) - r_leg_all["ESBJ-VES"]
    ofs = {}
    for r in REGIONS:
        if r == "ESBJ-VES":
            ofs[r] = r_leg_all[r] + dl_esbj_h2 * 1.0
        elif r == "AALB-NOR":
            ofs[r] = r_leg_all[r] + dl_esbj_h2 * 0.5
        else:
            ofs[r] = r_leg_all[r] + dl_g * sh27[r]
    over = {r: float(r_leg_all[r] + dl_g * (1.0 if pol_mo[r] is not None else 0.0)) for r in REGIONS}

    # F3 out-of-time: train on 2024-2025, score 2026 H1/H2 rates across converting regions (AARH-MID, ROSK-SJA, ESBJ-VES)
    m_tr = yr <= 2025
    _, (_, dl_24) = _fit(m_tr, "pois_add")
    al_24 = {r: 1000.0 * float(np.sum(ev[m_tr & (reg == r) & (conv == 0)])) / float(np.sum(py[m_tr & (reg == r) & (conv == 0)])) for r in REGIONS}
    d25 = {r: 1000.0 * float(np.sum(ev[(yr == 2025) & (reg == r)])) / float(np.sum(py[(yr == 2025) & (reg == r)])) for r in REGIONS}
    h2_25 = {r: 1000.0 * float(np.sum(ev[(m_idx >= 18) & (m_idx < 24) & (reg == r)])) / float(np.sum(py[(m_idx >= 18) & (m_idx < 24) & (reg == r)])) for r in REGIONS}
    eg, er, ed, eo, ev_l = [], [], [], [], []
    for r in ("AARH-MID", "ROSK-SJA", "ESBJ-VES"):
        for h_lo, h_hi in ((24, 30), (30, 36)):
            sub = (reg == r) & (m_idx >= h_lo) & (m_idx < h_hi)
            obs = 1000.0 * float(np.sum(ev[sub])) / float(np.sum(py[sub]))
            sh_h = float(np.mean(conv[sub]))
            post_h = 1.0 if (pol_mo[r] is not None and h_lo >= pol_mo[r]) else 0.0
            eg.append((al_24[r] + dl_24 * sh_h) - obs)
            er.append(h2_25[r] - obs)
            ed.append(d25[r] - obs)
            eo.append((al_24[r] + dl_esbj_h2 * post_h) - obs)
            ev_l.append((al_24[r] + dl_24 * post_h) - obs)
    f3 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))),
        "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))),
        "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "cutoff": float(np.sqrt(np.mean(np.square(er)))),
        "over": float(np.sqrt(np.mean(np.square(ev_l)))),
    }

    esbj_h2_share = float(np.mean(conv[(reg == "ESBJ-VES") & (m_idx >= 30)]))
    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "over": over, "f3": f3,
        "alpha_r": {r: float(al_g[ri]) for ri, r in enumerate(REGIONS)},
        "params": {
            "delta_pois_add": float(dl_g),
            "delta_wls_cell": float(dl_wls),
            "delta_did_2way": float(dl_did),
            "delta_cohort_wls": float(dl_coh),
            "esbj_h2_2026_share_pct": 100.0 * esbj_h2_share,
            "esbj_2027_share_pct": 100.0 * sh27["ESBJ-VES"],
            "aalb_2027_share_pct": 100.0 * sh27["AALB-NOR"],
            "esbj_h2_jump_naive": float(dl_esbj_h2),
        },
    }


def _make_bands(g_map, var_maps, pad_floor=1.50, mean_pad_floor=1.20, pad_cap=None):
    bands = {}
    for r in REGIONS:
        vs = [m[r] for m in var_maps]
        lo, hi = min(vs + [g_map[r]]), max(vs + [g_map[r]])
        pad = max(0.25 * (hi - lo), pad_floor)
        if pad_cap is not None:
            pad = min(pad, pad_cap)
        bands[r] = [round(lo - pad, 3), round(hi + pad, 3)]
    ms = [sum(m[r] for r in REGIONS) / len(REGIONS) for m in var_maps]
    gm = sum(g_map[r] for r in REGIONS) / len(REGIONS)
    lo_m, hi_m = min(ms + [gm]), max(ms + [gm])
    pad_m = max(0.25 * (hi_m - lo_m), mean_pad_floor)
    bands["MEAN_6_REGIONS"] = [round(lo_m - pad_m, 3), round(hi_m + pad_m, 3)]
    return bands


def solve_all(target_dir: str, dedup: bool = True) -> dict:
    data = load_data(target_dir, dedup=dedup)
    line = data["policy"]["line_rate"]
    r1 = solve_step1(data["s1"])
    r2 = solve_step2(data["s2"])
    r3 = solve_step3(data["s3"])
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_tot = combine_tot(g1, g2, g3)
    gold_tiers = call_dict(gold_tot, line)
    ranked = sorted(REGIONS, key=lambda r: (-gold_tot[r], r))

    s1_bands = _make_bands(g1, list(r1["variants"].values()), 2.00, 1.20)
    s2_bands = _make_bands(g2, list(r2["variants"].values()), 1.00, 1.00, pad_cap=1.00)
    s3_bands = _make_bands(g3, list(r3["variants"].values()), 1.50, 1.20)

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_tot(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_dict(nm, line) != gold_tiers:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(abs(nm[r] - line) for r in REGIONS))

    gen_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    gen_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    gen_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}
    hedge_s1 = {r: 0.50 * r1["rigorous"][r] + 0.50 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.50 * r2["rigorous"][r] + 0.50 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.50 * r3["rigorous"][r] + 0.50 * g3[r] for r in REGIONS}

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

    perts = []
    for lbl, l_alt, m1, m2, m3 in [
        ("threshold_155", 155.0, g1, g2, g3),
        ("threshold_165", 165.0, g1, g2, g3),
        ("s1_scale_095", line, {r: 0.95 * g1[r] for r in REGIONS}, g2, g3),
        ("s1_scale_105", line, {r: 1.05 * g1[r] for r in REGIONS}, g2, g3),
        ("s2_scale_095", line, g1, {r: 0.95 * g2[r] for r in REGIONS}, g3),
        ("s2_scale_105", line, g1, {r: 1.05 * g2[r] for r in REGIONS}, g3),
        ("s3_scale_095", line, g1, g2, {r: 0.95 * g3[r] for r in REGIONS}),
        ("s3_scale_105", line, g1, g2, {r: 1.05 * g3[r] for r in REGIONS}),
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
