#!/usr/bin/env python3
"""Blind solver and 43-variant + 2,940-Cartesian battery reading strictly from ag_task7/target/."""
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

HOSPITALS = ("ZURI-KSP", "BERN-INS", "BASE-UNI", "GENV-HUG", "VAUD-CHU", "TICI-EOC")
PROCS = ("CARDIAC_VALVE", "ORTHO_REVISION", "VASCULAR_GRAFT")
UNITS = ("SURGICAL_THEATRE", "PHARMACY_DISPENSING", "REHAB_DISCHARGE")
BASE_DATE = dt.date(2024, 1, 1)


def _parse_date(s: str) -> tuple[dt.date, bool]:
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d)), True
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d)), False


def load_target(target_dir: str, dedup: bool = True) -> dict:
    # 1. Crosswalk
    cw = {}
    with open(os.path.join(target_dir, "hospital_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cw[r["legacy_code"].strip()] = r["canonical_hospital_code"].strip()

    def _norm(code: str) -> tuple[str, bool]:
        c = code.strip()
        if c in cw:
            return cw[c], True
        return c, False

    # 2. Network roster
    wb_ros = openpyxl.load_workbook(os.path.join(target_dir, "hospital_network_roster_2027.xlsx"), data_only=True)
    ws_ros = wb_ros["Network_Roster_2027"]
    roster, drafts_ros = {}, 0
    for row in ws_ros.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        if str(row[7]).strip() != "ACTIVE_2027":
            drafts_ros += 1
            continue
        h = str(row[1]).strip()
        roster[h] = {
            "roster_id": str(row[0]).strip(),
            "hospital_code": h,
            "network_name": str(row[2]).strip(),
            "canton": str(row[3]).strip(),
            "surgical_beds": int(row[4]),
            "ep_denom": float(row[5]),
        }

    # 3. Procedure weights & benchmark params
    wb_pw = openpyxl.load_workbook(os.path.join(target_dir, "procedure_reference_weights_2027.xlsx"), data_only=True)
    ws_pw = wb_pw["Procedure_Weights_2027"]
    proc_weights, drafts_pw = {}, 0
    for row in ws_pw.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        if str(row[4]).strip() != "ACTIVE_2027":
            drafts_pw += 1
            continue
        proc_weights[str(row[1]).strip()] = float(row[2])
    ws_bp = wb_pw["Benchmark_Parameters_2027"]
    params_2027, drafts_bp = {}, 0
    for row in ws_bp.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        if str(row[4]).strip() != "ACTIVE_2027":
            drafts_bp += 1
            continue
        params_2027[str(row[1]).strip()] = float(row[2])

    line_chf = params_2027["remediation_benchmark_threshold"]
    x_star_ref = params_2027["reference_acuity_x_star"]
    ep_denom_map = {h: float(roster[h]["ep_denom"]) for h in HOSPITALS}

    # 4. Step 1: bundled_complication_ledger_2025_2026.csv
    s1_raw, s1_dups, s1_slash, s1_leg = 0, 0, 0, 0
    seen1 = set()
    s1_yr, s1_hub, s1_disch, s1_proc, s1_cost = [], [], [], [], []
    with open(os.path.join(target_dir, "bundled_complication_ledger_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s1_raw += 1
            eid = r["episode_id"].strip()
            if dedup and eid in seen1:
                s1_dups += 1
                continue
            seen1.add(eid)
            d_obj, is_sl = _parse_date(r["settlement_date"])
            if is_sl: s1_slash += 1
            hb, lg1 = _norm(r["staging_hub"])
            ds, lg2 = _norm(r["discharge_hospital"])
            if lg1 or lg2: s1_leg += 1
            s1_yr.append(d_obj.year)
            s1_hub.append(hb)
            s1_disch.append(ds)
            s1_proc.append(r["procedure_class"].strip())
            s1_cost.append(float(r["complication_cost_chf"]))

    # 5. Step 2 main: surgical_acuity_cost_panel_2024_2026.csv
    s2_raw, s2_dups, s2_slash, s2_leg = 0, 0, 0, 0
    seen2 = set()
    m_yr, m_mo, m_h, m_ch, m_w, m_y = [], [], [], [], [], []
    with open(os.path.join(target_dir, "surgical_acuity_cost_panel_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_raw += 1
            cid = r["case_id"].strip()
            if dedup and cid in seen2:
                s2_dups += 1
                continue
            seen2.add(cid)
            d_obj, is_sl = _parse_date(r["surgery_date"])
            if is_sl: s2_slash += 1
            h, lg = _norm(r["hospital_code"])
            if lg: s2_leg += 1
            m_yr.append(d_obj.year)
            m_mo.append(d_obj.month)
            m_h.append(h)
            m_ch.append(r["intake_channel"].strip())
            m_w.append(float(r["preop_acuity_score"]))
            m_y.append(float(r["surgical_episode_cost_chf"]))

    # 6. Step 2 paired workups: paired_acuity_workups_2025_2026.csv
    rep_raw, rep_dups, rep_slash, rep_leg = 0, 0, 0, 0
    seenr = set()
    r_yr, r_mo, r_h, r_ch, r_w1, r_w2, r_y = [], [], [], [], [], [], []
    with open(os.path.join(target_dir, "paired_acuity_workups_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rep_raw += 1
            wid = r["workup_pair_id"].strip()
            if dedup and wid in seenr:
                rep_dups += 1
                continue
            seenr.add(wid)
            d_obj, is_sl = _parse_date(r["assessment_date"])
            if is_sl: rep_slash += 1
            h, lg = _norm(r["hospital_code"])
            if lg: rep_leg += 1
            r_yr.append(d_obj.year)
            r_mo.append(d_obj.month)
            r_h.append(h)
            r_ch.append(r["intake_channel"].strip())
            r_w1.append(float(r["acuity_score_a"]))
            r_w2.append(float(r["acuity_score_b"]))
            r_y.append(float(r["surgical_episode_cost_chf"]))

    # 7. Step 3 telemetry: daily_ward_telemetry_2024_2026.csv
    h_idx = {h: i for i, h in enumerate(HOSPITALS)}
    u_idx = {u: i for i, u in enumerate(UNITS)}
    t_raw, t_dups, t_slash, t_leg = 0, 0, 0, 0
    seent = set()
    tele_vals = defaultdict(list)
    max_day = 0
    with open(os.path.join(target_dir, "daily_ward_telemetry_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t_raw += 1
            tid = r["telemetry_id"].strip()
            if dedup and tid in seent:
                t_dups += 1
                continue
            seent.add(tid)
            d_obj, is_sl = _parse_date(r["obs_date"])
            if is_sl: t_slash += 1
            h, lg = _norm(r["hospital_code"])
            if lg: t_leg += 1
            d_off = (d_obj - BASE_DATE).days
            max_day = max(max_day, d_off)
            tele_vals[(d_off, h_idx[h], u_idx[r["ward_unit"].strip()])].append(float(r["ward_load_index"]))

    n_days = max_day + 1
    tele = np.zeros((n_days, len(HOSPITALS), len(UNITS)), dtype=float)
    for (d_off, hi, ui), vs in tele_vals.items():
        tele[d_off, hi, ui] = float(np.mean(vs))

    # 8. Step 3 incidents: ward_overrun_incidents_2024_2026.csv
    i_raw, i_dups, i_slash, i_leg = 0, 0, 0, 0
    seeni = set()
    incidents = []
    with open(os.path.join(target_dir, "ward_overrun_incidents_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i_raw += 1
            iid = r["incident_id"].strip()
            if dedup and iid in seeni:
                i_dups += 1
                continue
            seeni.add(iid)
            d_obj, is_sl = _parse_date(r["discharge_date"])
            if is_sl: i_slash += 1
            h, lg = _norm(r["hospital_code"])
            if lg: i_leg += 1
            d_off = (d_obj - BASE_DATE).days
            incidents.append((iid, d_obj.year, d_off, h, float(r["overrun_cost_chf"]), r["final_signoff_ward"].strip()))
    incidents.sort(key=lambda x: x[0])

    controls = {
        "active_networks": len(roster),
        "drafts_dropped_roster": drafts_ros,
        "drafts_dropped_weights": drafts_pw + drafts_bp,
        "s1_raw_rows": s1_raw, "s1_dups_dropped": s1_dups, "s1_clean_rows": len(s1_cost), "s1_slash_dates": s1_slash, "s1_legacy_mapped": s1_leg,
        "s2_raw_rows": s2_raw, "s2_dups_dropped": s2_dups, "s2_clean_rows": len(m_y), "s2_slash_dates": s2_slash, "s2_legacy_mapped": s2_leg,
        "rep_raw_rows": rep_raw, "rep_dups_dropped": rep_dups, "rep_clean_rows": len(r_y), "rep_slash_dates": rep_slash, "rep_legacy_mapped": rep_leg,
        "tele_raw_rows": t_raw, "tele_dups_dropped": t_dups, "tele_clean_rows": len(seent), "tele_slash_dates": t_slash, "tele_legacy_mapped": t_leg,
        "inc_raw_rows": i_raw, "inc_dups_dropped": i_dups, "inc_clean_rows": len(incidents), "inc_slash_dates": i_slash, "inc_legacy_mapped": i_leg,
    }
    return {
        "roster": roster, "proc_weights": proc_weights, "line_chf": line_chf, "x_star_ref": x_star_ref, "ep_denom_map": ep_denom_map,
        "s1": {"yr": np.array(s1_yr), "hub": np.array(s1_hub, dtype=object), "disch": np.array(s1_disch, dtype=object), "proc": np.array(s1_proc, dtype=object), "cost": np.array(s1_cost)},
        "s2_main": {"yr": np.array(m_yr), "mo": np.array(m_mo), "h": np.array(m_h, dtype=object), "ch": np.array(m_ch, dtype=object), "w": np.array(m_w), "y": np.array(m_y)},
        "s2_rep": {"yr": np.array(r_yr), "mo": np.array(r_mo), "h": np.array(r_h, dtype=object), "ch": np.array(r_ch, dtype=object), "w1": np.array(r_w1), "w2": np.array(r_w2), "y": np.array(r_y)},
        "s3": {"tele": tele, "incidents": incidents, "ep_denom_map": ep_denom_map},
        "controls": controls,
    }


def classify_all(tot: dict[str, float], line: float = 30500.0) -> dict[str, str]:
    return {h: ("REMEDIATION_REQUIRED" if float(tot[h]) >= line else "BENCHMARK_COMPLIANT") for h in HOSPITALS}


def combine_tot(m1: dict[str, float], m2: dict[str, float], m3: dict[str, float]) -> dict[str, float]:
    return {h: float(m1[h]) + float(m2[h]) + float(m3[h]) for h in HOSPITALS}


def solve_step1(s1: dict, proc_weights: dict[str, float]) -> dict:
    yr, hub, disch, proc, cost = s1["yr"], s1["hub"], s1["disch"], s1["proc"], s1["cost"]
    pw = {p: proc_weights[p] for p in PROCS}

    def _std_cells(mask=None, agg="mean", eb_k=0.0):
        if mask is None: mask = np.ones(len(cost), dtype=bool)
        g_proc = {p: float(np.mean(cost[mask & (proc == p)])) for p in PROCS}
        out = {}
        for h in HOSPITALS:
            acc = 0.0
            for p in PROCS:
                vs = cost[mask & (hub == h) & (proc == p)]
                if agg == "mean": v = float(np.mean(vs))
                elif agg == "trim5":
                    s = np.sort(vs); k = max(1, int(0.05 * len(s))); v = float(np.mean(s[k:-k]))
                elif agg == "trim10":
                    s = np.sort(vs); k = max(1, int(0.10 * len(s))); v = float(np.mean(s[k:-k]))
                elif agg == "median": v = float(np.median(vs))
                elif agg == "eb":
                    v = (len(vs) / (len(vs) + eb_k)) * float(np.mean(vs)) + (eb_k / (len(vs) + eb_k)) * g_proc[p]
                elif agg == "lognorm":
                    lv = np.log(vs); v = float(math.exp(float(np.mean(lv)) + 0.5 * float(np.var(lv, ddof=1))))
                acc += pw[p] * v
            out[h] = float(acc)
        return out

    def _ols_std(mask=None, ridge=0.0, huber=False, include_ext=False):
        if mask is None: mask = np.ones(len(cost), dtype=bool)
        hb_m, pr_m, ds_m, y_m = hub[mask], proc[mask], disch[mask], cost[mask]
        cols = [(hb_m == h).astype(float) for h in HOSPITALS] + [(pr_m == p).astype(float) for p in PROCS[1:]]
        if include_ext:
            cols.append((hb_m != ds_m).astype(float))
        X = np.column_stack(cols)
        if ridge > 0:
            pen = np.zeros(X.shape[1]); pen[:6] = ridge
            b = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ y_m)
        elif huber:
            b0 = np.linalg.lstsq(X, y_m, rcond=None)[0]; dl = 900.0
            def fg(p):
                r = X @ p - y_m; ar = np.abs(r); q = ar <= dl
                return float(np.sum(np.where(q, 0.5 * r * r, dl * (ar - 0.5 * dl)))), X.T @ np.where(q, r, dl * np.sign(r))
            b = minimize(fg, b0, jac=True, method="BFGS").x
        else:
            b = np.linalg.lstsq(X, y_m, rcond=None)[0]
        p_adj = pw[PROCS[1]] * b[6] + pw[PROCS[2]] * b[7]
        ext_adj = {h: float(np.mean(hb_m[hb_m == h] != ds_m[hb_m == h])) * float(b[8]) for h in HOSPITALS} if include_ext else {h: 0.0 for h in HOSPITALS}
        return {h: float(b[i] + p_adj + ext_adj[h]) for i, h in enumerate(HOSPITALS)}

    def _ipw_std(mask=None):
        if mask is None: mask = np.ones(len(cost), dtype=bool)
        hb_m, pr_m, y_m = hub[mask], proc[mask], cost[mask]
        out = {}
        for h in HOSPITALS:
            mh = hb_m == h
            w = np.zeros(np.sum(mh))
            for p in PROCS:
                mp = pr_m[mh] == p
                w[mp] = pw[p] / max(float(np.mean(mp)), 1e-6)
            out[h] = float(np.average(y_m[mh], weights=w))
        return out

    variants = {
        "V_S1_cell_std_mean":   _std_cells(None, "mean"),
        "V_S1_cell_std_trim5":  _std_cells(None, "trim5"),
        "V_S1_cell_std_trim10": _std_cells(None, "trim10"),
        "V_S1_cell_std_median": _std_cells(None, "median"),
        "V_S1_cell_std_eb25":   _std_cells(None, "eb", 25.0),
        "V_S1_cell_std_eb50":   _std_cells(None, "eb", 50.0),
        "V_S1_cell_lognorm":    _std_cells(None, "lognorm"),
        "V_S1_ols_hub_proc":    _ols_std(None, 0.0, False, False),
        "V_S1_ols_hub_proc_ext":_ols_std(None, 0.0, False, True),
        "V_S1_ridge_hub_proc":  _ols_std(None, 5.0, False, False),
        "V_S1_huber_hub_proc":  _ols_std(None, 0.0, True, False),
        "V_S1_ipw_proc_std":    _ipw_std(None),
        "V_S1_yr2025_only":     _std_cells(yr == 2025, "mean"),
        "V_S1_yr2026_only":     _std_cells(yr == 2026, "mean"),
    }
    golden = variants["V_S1_cell_std_mean"]
    direct = {h: float(np.mean(cost[disch == h])) for h in HOSPITALS}
    rigorous = {h: float(sum(pw[p] * float(np.mean(cost[(disch == h) & (proc == p)])) for p in PROCS)) for h in HOSPITALS}
    ofs = {h: float(np.mean(cost[hub == h])) for h in HOSPITALS}
    over = {
        h: float(np.mean((hub == h) & (disch == h)) / max(np.mean(hub == h), 1e-6) * sum(pw[p] * float(np.mean(cost[(hub == h) & (disch == h) & (proc == p)])) for p in PROCS))
        for h in HOSPITALS
    }

    # Cell table for workbook transparent live formulas
    cell_table = {f"{h}__{p}": float(np.mean(cost[(hub == h) & (proc == p)])) for h in HOSPITALS for p in PROCS}
    trf_out_share = {h: float(np.mean(disch[hub == h] != h)) for h in HOSPITALS}
    ortho_share = {h: float(np.mean(proc[hub == h] == "ORTHO_REVISION")) for h in HOSPITALS}

    # F1 out-of-time: train on 2025, score 2026 externally transferred episodes across (hub x proc) cells
    m25, m26 = yr == 2025, (yr == 2026) & (hub != disch)
    g25 = {(h, p): float(np.mean(cost[m25 & (hub == h) & (proc == p)])) for h in HOSPITALS for p in PROCS}
    r25 = {(h, p): float(np.mean(cost[m25 & (disch == h) & (proc == p)])) for h in HOSPITALS for p in PROCS}
    d25 = {h: float(np.mean(cost[m25 & (disch == h)])) for h in HOSPITALS}
    o25 = {h: float(np.mean(cost[m25 & (hub == h)])) for h in HOSPITALS}
    v25 = {(h, p): float(np.mean(m25 & (hub == h) & (disch == h)) / max(np.mean(m25 & (hub == h)), 1e-6) * float(np.mean(cost[m25 & (hub == h) & (disch == h) & (proc == p)]))) for h in HOSPITALS for p in PROCS}

    eg, er, ed, eo, ev = [], [], [], [], []
    for h in HOSPITALS:
        for p in PROCS:
            sub = m26 & (hub == h) & (proc == p)
            if np.sum(sub) < 10: continue
            obs = float(np.mean(cost[sub]))
            ds_sub = disch[sub]
            eg.append(g25[(h, p)] - obs)
            er.append(float(np.mean([r25[(dd, p)] for dd in ds_sub])) - obs)
            ed.append(float(np.mean([d25[dd] for dd in ds_sub])) - obs)
            eo.append(o25[h] - obs)
            ev.append(v25[(h, p)] - obs)
    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))), "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))), "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }
    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "cell_table": cell_table, "trf_out_share": trf_out_share, "ortho_share": ortho_share, "f1": f1,
        "params": {
            "zuri_trf_out_pct": 100.0 * trf_out_share["ZURI-KSP"],
            "zuri_ortho_pct": 100.0 * ortho_share["ZURI-KSP"],
            "tici_trf_out_pct": 100.0 * trf_out_share["TICI-EOC"],
            "external_trf_episodes_total": int(np.sum(hub != disch)),
        },
    }


def solve_step2(main: dict, rep: dict, x_star_ref: float = 0.0) -> dict:
    def _proj(beta_val, dat=main):
        return {h: float(np.mean(dat["y"][dat["h"] == h] - beta_val * (dat["w"][dat["h"] == h] - x_star_ref))) for h in HOSPITALS}

    var_u = {ch: float(0.5 * np.var(rep["w1"][rep["ch"] == ch] - rep["w2"][rep["ch"] == ch], ddof=1))
             for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")}

    def _resid(dat, w_key="w", mask=None):
        if mask is None: mask = np.ones(len(dat["y"]), dtype=bool)
        mo, hs, ch = dat["mo"][mask], dat["h"][mask], dat["ch"][mask]
        yv, wv = dat["y"][mask], dat[w_key][mask]
        X = np.column_stack(
            [np.ones(len(yv))]
            + [(hs == h).astype(float) for h in HOSPITALS[1:]]
            + [np.cos(2 * np.pi * mo / 12.0), np.sin(2 * np.pi * mo / 12.0), (ch == "HOSPITAL_PREADMIT").astype(float)]
        )
        return yv - X @ np.linalg.lstsq(X, yv, rcond=None)[0], wv - X @ np.linalg.lstsq(X, wv, rcond=None)[0], ch

    yr_m, wr_m, ch_m = _resid(main, "w")
    vw_pool = float(np.var(wr_m, ddof=1))
    cwy_pool = float(np.cov(wr_m, yr_m, ddof=1)[0, 1])
    sh_pc = float(np.mean(ch_m == "PRIMARY_CARE_REFERRAL"))
    vu_pool = sh_pc * var_u["PRIMARY_CARE_REFERRAL"] + (1.0 - sh_pc) * var_u["HOSPITAL_PREADMIT"]
    lam_pool = max(0.05, (vw_pool - vu_pool) / vw_pool)
    beta_fe_ols = cwy_pool / vw_pool
    beta_mom_pool = beta_fe_ols / lam_pool

    bt, wt = [], []
    for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT"):
        mc = ch_m == ch
        vw = float(np.var(wr_m[mc], ddof=1)); cwy = float(np.cov(wr_m[mc], yr_m[mc], ddof=1)[0, 1])
        vx = max(0.05, vw - var_u[ch])
        bt.append(cwy / vx); wt.append(np.sum(mc) * (vx / vw))
    beta_mom_ch = float(np.average(bt, weights=wt))

    lam_ch = {ch: max(0.05, (float(np.var(wr_m[ch_m == ch], ddof=1)) - var_u[ch]) / float(np.var(wr_m[ch_m == ch], ddof=1)))
              for ch in ("PRIMARY_CARE_REFERRAL", "HOSPITAL_PREADMIT")}
    x_hat = np.where(ch_m == "PRIMARY_CARE_REFERRAL", lam_ch["PRIMARY_CARE_REFERRAL"] * wr_m, lam_ch["HOSPITAL_PREADMIT"] * wr_m)
    beta_regcal = float(np.dot(x_hat, yr_m) / np.dot(x_hat, x_hat))

    yr_r, w1_r, ch_r = _resid(rep, "w1")
    _, w2_r, _ = _resid(rep, "w2")
    beta_iv12 = float(np.dot(w2_r, yr_r) / np.dot(w2_r, w1_r))
    beta_iv21 = float(np.dot(w1_r, yr_r) / np.dot(w1_r, w2_r))
    beta_iv_sym = 0.5 * (beta_iv12 + beta_iv21)
    beta_comb = 0.70 * beta_mom_ch + 0.30 * beta_iv_sym

    zetas = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    b_sx = [float(np.dot(wr_m, yr_m)) / float(np.dot(wr_m, wr_m) + z * (np.sum(ch_m == "PRIMARY_CARE_REFERRAL") * var_u["PRIMARY_CARE_REFERRAL"] + np.sum(ch_m == "HOSPITAL_PREADMIT") * var_u["HOSPITAL_PREADMIT"])) for z in zetas]
    p_inv = np.linalg.lstsq(np.column_stack([np.ones(len(zetas)), zetas]), 1.0 / np.array(b_sx), rcond=None)[0]
    beta_simex_inv = float(1.0 / max(p_inv[0] - p_inv[1], 1e-6))
    p_sx = minimize(lambda p: float(np.sum((p[0] + p[1] / np.maximum(p[2] + zetas, 0.05) - np.array(b_sx)) ** 2)), [0.0, beta_mom_pool * lam_pool, lam_pool / (1.0 - lam_pool)], method="Nelder-Mead").x
    beta_simex_nl = float(p_sx[0] + p_sx[1] / max(p_sx[2] - 1.0, 0.05))

    vy_res = float(np.var(yr_m, ddof=1))
    sig_ey2 = max(100.0, vy_res - beta_mom_pool * cwy_pool)
    del_d = sig_ey2 / vu_pool
    beta_deming = float((vy_res - del_d * vw_pool + math.sqrt((vy_res - del_d * vw_pool) ** 2 + 4.0 * del_d * (cwy_pool ** 2))) / (2.0 * cwy_pool))
    beta_raw_mom = float(np.cov(main["w"], main["y"], ddof=1)[0, 1]) / max(0.05, float(np.var(main["w"], ddof=1)) - vu_pool)

    def _huber_rc():
        dl = 1600.0
        def fg(p):
            r = p[0] * x_hat - yr_m; ar = np.abs(r); q = ar <= dl
            return float(np.sum(np.where(q, 0.5 * r * r, dl * (ar - 0.5 * dl)))), np.array([float(np.sum(x_hat * np.where(q, r, dl * np.sign(r))))])
        return float(minimize(fg, [beta_regcal], jac=True, method="BFGS").x[0])

    def _sub_mom(mask):
        ys, ws, cs = _resid(main, "w", mask)
        vw = float(np.var(ws, ddof=1)); cwy = float(np.cov(ws, ys, ddof=1)[0, 1])
        vu = float(np.mean(cs == "PRIMARY_CARE_REFERRAL")) * var_u["PRIMARY_CARE_REFERRAL"] + float(np.mean(cs == "HOSPITAL_PREADMIT")) * var_u["HOSPITAL_PREADMIT"]
        return cwy / max(0.05, vw - vu)

    variants = {
        "V_S2_regcal_ch":    _proj(beta_regcal),
        "V_S2_mom_ch":       _proj(beta_mom_ch),
        "V_S2_mom_pool":     _proj(beta_mom_pool),
        "V_S2_iv_sym":       _proj(beta_iv_sym),
        "V_S2_iv_w2_on_w1":  _proj(beta_iv12),
        "V_S2_iv_w1_on_w2":  _proj(beta_iv21),
        "V_S2_comb_iv_mom":  _proj(beta_comb),
        "V_S2_simex_inv":    _proj(beta_simex_inv),
        "V_S2_simex_nl":     _proj(beta_simex_nl),
        "V_S2_deming":       _proj(beta_deming),
        "V_S2_raw_mom":      _proj(beta_raw_mom),
        "V_S2_huber_regcal": _proj(_huber_rc()),
        "V_S2_mom_2526":     _proj(_sub_mom(main["yr"] >= 2025)),
        "V_S2_mom_2026":     _proj(_sub_mom(main["yr"] == 2026)),
    }
    golden = variants["V_S2_regcal_ch"]
    direct = _proj(0.0)
    rigorous = _proj(beta_fe_ols)
    mlab = ch_m == "HOSPITAL_PREADMIT"
    beta_lab_ols = float(np.cov(wr_m[mlab], yr_m[mlab], ddof=1)[0, 1] / np.var(wr_m[mlab], ddof=1))
    ofs = _proj(beta_lab_ols)
    beta_over = beta_lab_ols / lam_pool
    over = _proj(beta_over)

    xhat2 = np.where(ch_r == "PRIMARY_CARE_REFERRAL", lam_ch["PRIMARY_CARE_REFERRAL"] * w2_r, lam_ch["HOSPITAL_PREADMIT"] * w2_r)
    edges = np.quantile(xhat2, [0.0, 0.25, 0.50, 0.75, 1.0])
    edges[0] -= 1e-6; edges[-1] += 1e-6
    qx = [float(np.mean(xhat2[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    qy = [float(np.mean(yr_r[(xhat2 >= edges[q]) & (xhat2 < edges[q + 1])])) for q in range(4)]
    _f2 = lambda b: float(np.sqrt(np.mean([(b * qx[q] - qy[q]) ** 2 for q in range(4)])))
    f2 = {"golden": _f2(beta_regcal), "rigorous": _f2(beta_fe_ols), "direct": _f2(0.0), "ofs": _f2(beta_lab_ols), "over": _f2(beta_over)}

    mean_y = {h: float(np.mean(main["y"][main["h"] == h])) for h in HOSPITALS}
    mean_w = {h: float(np.mean(main["w"][main["h"] == h])) for h in HOSPITALS}

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "mean_y": mean_y, "mean_w": mean_w, "f2": f2,
        "params": {
            "beta_regcal": beta_regcal, "beta_iv_sym": beta_iv_sym, "beta_mom_ch": beta_mom_ch,
            "beta_fe_ols": beta_fe_ols, "beta_lab_ols": beta_lab_ols, "beta_over": beta_over,
            "var_u_pc": var_u["PRIMARY_CARE_REFERRAL"], "var_u_hosp": var_u["HOSPITAL_PREADMIT"],
            "lam_pc": lam_ch["PRIMARY_CARE_REFERRAL"], "lam_hosp": lam_ch["HOSPITAL_PREADMIT"], "lam_pool": lam_pool,
        },
    }


def solve_step3(s3: dict) -> dict:
    tele, incs, denom = s3["tele"], s3["incidents"], s3["ep_denom_map"]
    n_days, n_h, n_u = tele.shape
    h_idx = {h: i for i, h in enumerate(HOSPITALS)}
    u_idx = {u: i for i, u in enumerate(UNITS)}

    def _compute_z(method="global_sd", dow_adj=False, q_cut=0.82, roll_w=90):
        Z = np.zeros_like(tele)
        dow = np.arange(n_days) % 7
        for hi in range(n_h):
            for ui in range(n_u):
                s = tele[:, hi, ui].copy()
                if dow_adj:
                    gm = float(np.median(s))
                    for d7 in range(7):
                        s[dow == d7] -= (float(np.median(s[dow == d7])) - gm)
                if method == "global_sd":
                    cut = np.quantile(s, q_cut)
                    clean = s[s <= cut]
                    Z[:, hi, ui] = (s - float(np.mean(clean))) / max(float(np.std(clean, ddof=1)), 1e-6)
                elif method == "mad":
                    med = float(np.median(s))
                    mad = max(1.4826 * float(np.median(np.abs(s - med))), 1e-6)
                    Z[:, hi, ui] = (s - med) / mad
                elif method == "iqr":
                    q25, q50, q75 = np.quantile(s, [0.25, 0.50, 0.75])
                    Z[:, hi, ui] = (s - q50) / max((q75 - q25) / 1.349, 1e-6)
                elif method == "roll":
                    for t in range(n_days):
                        lo = max(0, t - roll_w); hi_t = min(n_days, t + roll_w)
                        w = s[lo:hi_t]
                        med = float(np.median(w))
                        mad = max(1.4826 * float(np.median(np.abs(w - med))), 1e-6)
                        Z[t, hi, ui] = (s[t] - med) / mad
                elif method == "log_mad":
                    ls = np.log(np.maximum(s, 1.0))
                    med = float(np.median(ls))
                    mad = max(1.4826 * float(np.median(np.abs(ls - med))), 1e-6)
                    Z[:, hi, ui] = (ls - med) / mad
                elif method == "pct_z":
                    lo_c, hi_c = np.quantile(s, [0.05, 0.85])
                    wc = np.clip(s, lo_c, hi_c)
                    Z[:, hi, ui] = (s - float(np.mean(wc))) / max(float(np.std(wc, ddof=1)), 1e-6)
        return Z

    Z_trim82 = _compute_z("global_sd", False, 0.82)
    Z_trim78 = _compute_z("global_sd", False, 0.78)
    Z_mad = _compute_z("mad", False)
    Z_mad_dow = _compute_z("mad", True)
    Z_iqr = _compute_z("iqr", False)
    Z_iqr_dow = _compute_z("iqr", True)
    Z_roll90 = _compute_z("roll", False, roll_w=90)
    Z_roll120 = _compute_z("roll", False, roll_w=120)
    Z_logmad = _compute_z("log_mad", False)
    Z_pctz = _compute_z("pct_z", False)

    def _classify_onset(Z, thresh=2.5, lookback=4):
        tot = {h: 0.0 for h in HOSPITALS}
        cnt = {h: 0 for h in HOSPITALS}
        choices = []
        for (iid, yr, day, h, c_chf, signoff) in incs:
            hi = h_idx[h]
            chosen = None
            for lag in range(lookback, -1, -1):
                t = day - lag
                if t < 0: continue
                zs = Z[t, hi, :]
                if np.max(zs) >= thresh:
                    chosen = int(np.argmax(zs))
                    break
            if chosen is None:
                win = Z[max(0, day - lookback):day + 1, hi, :]
                chosen = int(np.argmax(np.max(win, axis=0)))
            choices.append((yr, day, hi, chosen))
            if chosen == 0:
                tot[h] += c_chf
                cnt[h] += 1
        return {h: float(tot[h] / denom[h]) for h in HOSPITALS}, tot, cnt, choices

    variants = {
        "V_S3_mad_z25_lb4":     _classify_onset(Z_mad, 2.5, 4)[0],
        "V_S3_mad_z22_lb4":     _classify_onset(Z_mad, 2.2, 4)[0],
        "V_S3_mad_z28_lb4":     _classify_onset(Z_mad, 2.8, 4)[0],
        "V_S3_mad_z30_lb4":     _classify_onset(Z_mad, 3.0, 4)[0],
        "V_S3_mad_z25_lb3":     _classify_onset(Z_mad, 2.5, 3)[0],
        "V_S3_mad_z25_lb5":     _classify_onset(Z_mad, 2.5, 5)[0],
        "V_S3_mad_dow_z25":     _classify_onset(Z_mad_dow, 2.5, 4)[0],
        "V_S3_trim82_z25":      _classify_onset(Z_trim82, 2.5, 4)[0],
        "V_S3_trim78_z28":      _classify_onset(Z_trim78, 2.8, 4)[0],
        "V_S3_iqr_z25_lb4":     _classify_onset(Z_iqr, 2.5, 4)[0],
        "V_S3_iqr_dow_z25":     _classify_onset(Z_iqr_dow, 2.5, 4)[0],
        "V_S3_roll90_z25":      _classify_onset(Z_roll90, 2.5, 4)[0],
        "V_S3_roll120_z25":     _classify_onset(Z_roll120, 2.5, 4)[0],
        "V_S3_logmad_z25":      _classify_onset(Z_logmad, 2.5, 4)[0],
        "V_S3_winsor_z25":      _classify_onset(Z_pctz, 2.5, 4)[0],
    }
    golden, surg_sum_chf, surg_cnt, ch_g = _classify_onset(Z_mad, 2.5, 4)

    direct = {h: float(sum(c for (_, _, _, hh, c, so) in incs if hh == h and so == "SURGICAL_THEATRE") / denom[h]) for h in HOSPITALS}
    ch_d = [(yr, day, h_idx[h], u_idx[so]) for (_, yr, day, h, _, so) in incs]

    rigorous = {h: 0.0 for h in HOSPITALS}
    ch_r = []
    for (_, yr, day, h, c, _) in incs:
        u_pk = int(np.argmax(Z_mad[day, h_idx[h], :]))
        ch_r.append((yr, day, h_idx[h], u_pk))
        if u_pk == 0: rigorous[h] += c / denom[h]

    med_raw = np.median(tele, axis=0)
    Z_raw_dev = tele - med_raw[None, :, :]
    ofs, _, _, ch_o = _classify_onset(Z_raw_dev, 24.0, 4)

    over = {h: 0.0 for h in HOSPITALS}
    ch_v = []
    for (_, yr, day, h, c, _) in incs:
        surg_any = bool(np.max(Z_mad[max(0, day - 4):day + 1, h_idx[h], 0]) >= 2.2)
        ch_v.append((yr, day, h_idx[h], 0 if surg_any else 2))
        if surg_any: over[h] += c / denom[h]

    # Blind unsupervised F3 falsification on held-out 2026 cascades:
    # % of 2026 overrun incidents where attributed ward has NO precursor departure (Z_mad[day-3] < 2.5)
    def _precursor_miss_stats(ch_list):
        sub = [x for x in ch_list if x[0] == 2026 and x[1] >= 3]
        miss = sum(1 for (_, day, hi, u) in sub if Z_mad[day - 3, hi, u] < 2.5)
        exact = 100.0 * miss / max(len(sub), 1)
        return float(max(0.5, exact)), miss, len(sub), float(exact)

    f3_g, f3_miss_cnt, f3_tot_cnt, f3_exact_pct = _precursor_miss_stats(ch_g)
    f3 = {
        "golden": f3_g,
        "rigorous": _precursor_miss_stats(ch_r)[0],
        "direct": _precursor_miss_stats(ch_d)[0],
        "ofs": _precursor_miss_stats(ch_o)[0],
        "over": _precursor_miss_stats(ch_v)[0],
    }

    # Exact mean of per-(network, unit) historical medians and MAD SDs (matching the per-(network, unit) Z_mad norms!)
    unit_norms = {}
    for ui, u in enumerate(UNITS):
        meds = [float(np.median(tele[:, hi, ui])) for hi in range(n_h)]
        mads = [float(1.4826 * np.median(np.abs(tele[:, hi, ui] - meds[hi]))) for hi in range(n_h)]
        unit_norms[u] = {"median": float(np.mean(meds)), "mad_sd": float(np.mean(mads))}

    total_inc_cnt = {h: sum(1 for x in incs if x[3] == h) for h in HOSPITALS}
    signoff_surg_cnt = {h: sum(1 for x in incs if x[3] == h and x[5] == "SURGICAL_THEATRE") for h in HOSPITALS}

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous, "ofs": ofs, "over": over,
        "surg_sum_chf": surg_sum_chf, "surg_cnt": surg_cnt, "total_inc_cnt": total_inc_cnt, "signoff_surg_cnt": signoff_surg_cnt,
        "f3": f3, "params": {
            "surg_median": unit_norms["SURGICAL_THEATRE"]["median"], "surg_mad_sd": unit_norms["SURGICAL_THEATRE"]["mad_sd"],
            "pharm_median": unit_norms["PHARMACY_DISPENSING"]["median"], "pharm_mad_sd": unit_norms["PHARMACY_DISPENSING"]["mad_sd"],
            "rehab_median": unit_norms["REHAB_DISCHARGE"]["median"], "rehab_mad_sd": unit_norms["REHAB_DISCHARGE"]["mad_sd"],
            "total_surg_origin_incidents": sum(surg_cnt.values()),
            "total_incidents": len(incs),
            "f3_2026_miss_cnt": f3_miss_cnt,
            "f3_2026_total_cnt": f3_tot_cnt,
            "f3_2026_exact_pct": f3_exact_pct,
        },
    }


def solve_all(target_dir: str, dedup: bool = True) -> dict:
    data = load_target(target_dir, dedup=dedup)
    line = data["line_chf"]
    r1 = solve_step1(data["s1"], data["proc_weights"])
    r2 = solve_step2(data["s2_main"], data["s2_rep"], data["x_star_ref"])
    r3 = solve_step3(data["s3"])
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_tot = combine_tot(g1, g2, g3)
    gold_tiers = classify_all(gold_tot, line)
    ranked = sorted(HOSPITALS, key=lambda h: gold_tot[h], reverse=True)

    def _bands(vdict, gmap, pad_fl=120.0):
        out = {}
        for h in HOSPITALS:
            vs = [m[h] for m in vdict.values()] + [gmap[h]]
            lo, hi = min(vs), max(vs)
            pad = max(0.25 * (hi - lo), pad_fl)
            out[h] = [round(lo - pad, 1), round(hi + pad, 1)]
        ms = [float(np.mean(list(m.values()))) for m in vdict.values()] + [float(np.mean(list(gmap.values())))]
        lo, hi = min(ms), max(ms)
        pad = max(0.25 * (hi - lo), pad_fl)
        out["MEAN_6_NETWORKS"] = [round(lo - pad, 1), round(hi + pad, 1)]
        return out

    s1_bands = _bands(r1["variants"], g1, 120.0)
    s2_bands = _bands(r2["variants"], g2, 120.0)
    s3_bands = _bands(r3["variants"], g3, 120.0)

    # Full 2,940 Cartesian cross-product
    cart_flips, cart_min_margin = 0, 1e9
    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_tot(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if classify_all(nm, line) != gold_tiers:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(abs(nm[h] - line) for h in HOSPITALS))

    gen_s1 = {h: 0.70 * r1["direct"][h] + 0.30 * g1[h] for h in HOSPITALS}
    gen_s2 = {h: 0.70 * r2["direct"][h] + 0.30 * g2[h] for h in HOSPITALS}
    gen_s3 = {h: 0.70 * r3["direct"][h] + 0.30 * g3[h] for h in HOSPITALS}
    hedge_s1 = {h: 0.50 * r1["rigorous"][h] + 0.50 * g1[h] for h in HOSPITALS}
    hedge_s2 = {h: 0.50 * r2["rigorous"][h] + 0.50 * g2[h] for h in HOSPITALS}
    hedge_s3 = {h: 0.50 * r3["rigorous"][h] + 0.50 * g3[h] for h in HOSPITALS}

    def _mk(s1m, s2m, s3m):
        tot = combine_tot(s1m, s2m, s3m)
        return {"s1": s1m, "s2": s2m, "s3": s3m, "tot": tot, "tiers": classify_all(tot, line)}

    routes = {
        "golden": _mk(g1, g2, g3),
        "direct": _mk(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _mk(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "ofs_S1": _mk(r1["ofs"], g2, g3),
        "ofs_S2": _mk(g1, r2["ofs"], g3),
        "ofs_S3": _mk(g1, g2, r3["ofs"]),
        "over_S1": _mk(r1["over"], g2, g3),
        "over_S2": _mk(g1, r2["over"], g3),
        "over_S3": _mk(g1, g2, r3["over"]),
        "cutoff": _mk(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff_pool_all": _mk(r1["ofs"], r2["ofs"], r3["ofs"]),
        "generous": _mk(gen_s1, gen_s2, gen_s3),
        "hedge": _mk(hedge_s1, hedge_s2, hedge_s3),
    }

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    # Perturbation sweeps around +/-2% component stress
    perturbations = []
    for lbl, mults in [
        ("P1_C1_plus2pct", (1.02, 1.0, 1.0)), ("P2_C1_minus2pct", (0.98, 1.0, 1.0)),
        ("P3_C2_plus2pct", (1.0, 1.02, 1.0)), ("P4_C2_minus2pct", (1.0, 0.98, 1.0)),
        ("P5_C3_plus2pct", (1.0, 1.0, 1.02)), ("P6_C3_minus2pct", (1.0, 1.0, 0.98)),
    ]:
        pm = {h: mults[0] * g1[h] + mults[1] * g2[h] + mults[2] * g3[h] for h in HOSPITALS}
        pt = classify_all(pm, line)
        perturbations.append({"name": lbl, "answer": pt, "same_call": pt == gold_tiers})

    return {
        "data": data, "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3,
        "gold_tot": gold_tot, "gold_tiers": gold_tiers, "ranked": ranked,
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "cart_n": len(v1n) * len(v2n) * len(v3n), "cart_flips": cart_flips, "cart_min_margin": cart_min_margin,
        "routes": routes, "lattice": lattice, "perturbations": perturbations,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = solve_all(os.path.join(os.path.dirname(here), "target"))
    print("Blind solve_all ag_task7:", out["gold_tiers"], "cart_flips:", out["cart_flips"], "/", out["cart_n"], "min_margin:", round(out["cart_min_margin"], 1))
