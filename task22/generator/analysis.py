#!/usr/bin/env python3
"""
task22/generator/analysis.py -- Architecture 12
Reads ONLY the shipped pack under task22/target/ (never simulating or reading
distractors), performs full ETL conformation, runs all three independent
analytical steps (golden + 7 core variants per step + extended econometric
rivals including Callaway-Sant'Anna/Sun-Abraham cohort-IV, log-2SLS, and
N=960 depot-month panel FE + 343 cross-step combinations + all shortcuts/run
routes + cross-archive structural checks), and writes generator/figures.json
and generator/effort.json from the exact same objects.
"""
import csv
import itertools
import json
import math
import os
import sqlite3
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402 (reuses estimator math functions only, NEVER simulate_world)

CLASSES = core.CLASSES
MONTH_LABELS = core.MONTH_LABELS
KEY_MONTHS = core.KEY_MONTHS
THRESHOLD_PCT = core.THRESHOLD_PCT


def load_pack(target_dir=None):
    """Read and conform all in-scope operational archives from target/."""
    if target_dir is None:
        target_dir = os.path.join(TASK_DIR, "target")

    # 1. Read 2028 operating plan XLSX
    wb = openpyxl.load_workbook(os.path.join(target_dir, "stnb_2028_network_and_roster_plan.xlsx"), data_only=True)
    ws_sub = wb["2028 Substation Circuit Plan"]
    plan_sub_rows = list(ws_sub.iter_rows(min_row=2, values_only=True))
    substations = [r[0] for r in plan_sub_rows]
    sub_idx = {s: i for i, s in enumerate(substations)}
    plan_km_2028_100 = np.array([
        sum(float(r[2]) for r in plan_sub_rows) / 100.0,
        sum(float(r[3]) for r in plan_sub_rows) / 100.0,
        sum(float(r[4]) for r in plan_sub_rows) / 100.0,
    ], dtype=float)

    ws_ros = wb["2028 Monthly Roster Plan"]
    ros_plan_rows = list(ws_ros.iter_rows(min_row=2, values_only=True))
    plan_fte_dec2027 = None
    plan_hires_dec2027 = None
    plan_fte_2028, plan_hires_2028, plan_exits_2028 = [], [], []
    for r in ros_plan_rows:
        ym = str(r[0]).strip()
        if ym == "2027-12":
            plan_fte_dec2027 = float(r[1])
            plan_hires_dec2027 = float(r[2])
        elif ym.startswith("2028-"):
            plan_fte_2028.append(float(r[1]))
            plan_hires_2028.append(float(r[2]))
            plan_exits_2028.append(float(r[3]))
    plan_fte_2028 = np.array(plan_fte_2028, dtype=float)
    plan_hires_2028 = np.array(plan_hires_2028, dtype=float)
    plan_exits_2028 = np.array(plan_exits_2028, dtype=float)

    ws_wav = wb["Depot Procurement Waves"]
    wav_rows = list(ws_wav.iter_rows(min_row=2, values_only=True))
    depots = [r[0] for r in wav_rows]
    dep_idx = {d: i for i, d in enumerate(depots)}
    wave_start_year = {}
    depot_wave_num = np.zeros(len(depots), dtype=int)
    for di, r in enumerate(wav_rows):
        wcode = str(r[2]).strip()  # LOT_2024_1 .. LOT_2028_4
        wnum = int(wcode.split("_")[-1])
        wyr = int(str(r[3])[:4])
        depot_wave_num[di] = wnum
        wave_start_year[wnum] = wyr

    ws_thr = wb["Threshold Schedule"]
    thr_rows = list(ws_thr.iter_rows(min_row=2, values_only=True))
    threshold_pct = float(thr_rows[0][1])
    wb.close()

    # 2. Read SQLite stnb_grid_operations.sqlite
    conn = sqlite3.connect(os.path.join(target_dir, "stnb_grid_operations.sqlite"))
    cur = conn.cursor()

    yms = [f"{y:04d}-{m:02d}" for y in range(2022, 2027) for m in range(1, 13)]
    ym_idx = {ym: t for t, ym in enumerate(yms)}
    n_sub, n_mo = len(substations), len(yms)
    L_hist = np.zeros((n_sub, n_mo, 3), dtype=float)
    for sub, _dist, ym, akm, vkm, ukm, _kv in cur.execute("SELECT * FROM substation_circuit_inventory"):
        L_hist[sub_idx[sub], ym_idx[ym], :] = [akm / 100.0, vkm / 100.0, ukm / 100.0]

    Y_scada = np.zeros((n_sub, n_mo), dtype=float)
    tot_momentary = 0
    for sub, ym, _tot, mom, sust, _up in cur.execute("SELECT * FROM scada_monthly_trips"):
        Y_scada[sub_idx[sub], ym_idx[ym]] = float(sust)
        tot_momentary += int(mom)

    N_adms = np.zeros((n_sub, n_mo, 3), dtype=float)
    cls_idx = {c: i for i, c in enumerate(CLASSES)}
    tkt_total = 0
    oms_legacy_rows = 0
    adms_v4_rows = 0
    oms_hrs_sum = 0.0
    adms_hrs_sum = 0.0
    for _tid, sub, ts, cls, src, dur_val, _cust, _cause in cur.execute("SELECT * FROM oms_adms_fault_tickets"):
        ym = ts[:7]
        N_adms[sub_idx[sub], ym_idx[ym], cls_idx[cls]] += 1.0
        tkt_total += 1
        if src == "OMS_LEGACY":
            oms_legacy_rows += 1
            oms_hrs_sum += float(dur_val) / 60.0
        else:
            adms_v4_rows += 1
            adms_hrs_sum += float(dur_val) / 3600.0
    conn.close()

    # 3. Read Work Orders (2022-2023 CSV + 2024-2026 NDJSON latest revision_seq)
    wo_records = []
    wo_2223_count = 0
    with open(os.path.join(target_dir, "work_order_dispatch_archive_2022_2023.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            wo_2223_count += 1
            wo_records.append({
                "work_order_id": row["work_order_id"],
                "dispatch_date": row["dispatch_date"],
                "depot_name": row["depot_name"],
                "feeder_class": row["feeder_class"],
                "crew_hours_actual": float(row["crew_hours_actual"]),
                "wind_gust_kmh": float(row["wind_gust_kmh"]),
                "snow_load_mm": float(row["snow_load_mm"]),
                "customers_out": float(row["customers_out"]),
                "rfi_kit_used": float(row["rfi_kit_used"]),
            })

    ndjson_lines = 0
    latest_by_id = {}
    with open(os.path.join(target_dir, "work_order_dispatch_revisions_2024_2026.jsonl"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            ndjson_lines += 1
            rec = json.loads(line)
            wid = rec["work_order_id"]
            seq = int(rec["revision_seq"])
            if wid not in latest_by_id or seq > latest_by_id[wid]["revision_seq"]:
                latest_by_id[wid] = rec
    for wid in sorted(latest_by_id):
        rec = latest_by_id[wid]
        wo_records.append({
            "work_order_id": wid,
            "dispatch_date": rec["dispatch_date"],
            "depot_name": rec["depot_name"],
            "feeder_class": rec["feeder_class"],
            "crew_hours_actual": float(rec["crew_hours_actual"]),
            "wind_gust_kmh": float(rec["wind_gust_kmh"]),
            "snow_load_mm": float(rec["snow_load_mm"]),
            "customers_out": float(rec["customers_out"]),
            "rfi_kit_used": float(rec["rfi_kit_used"]),
        })

    n_wo = len(wo_records)
    wo_yr = np.array([int(r["dispatch_date"][:4]) for r in wo_records], dtype=int)
    wo_mo = np.array([int(r["dispatch_date"][5:7]) - 1 for r in wo_records], dtype=int)
    wo_dep = np.array([dep_idx[r["depot_name"]] for r in wo_records], dtype=int)
    wo_cls = np.array([cls_idx[r["feeder_class"]] for r in wo_records], dtype=int)
    wo_hrs = np.array([r["crew_hours_actual"] for r in wo_records], dtype=float)
    wo_wind = np.array([r["wind_gust_kmh"] for r in wo_records], dtype=float)
    wo_snow = np.array([r["snow_load_mm"] for r in wo_records], dtype=float)
    wo_cust = np.array([r["customers_out"] for r in wo_records], dtype=float)
    D_used = np.array([r["rfi_kit_used"] for r in wo_records], dtype=float)
    Z_wave = np.array([1.0 if wo_yr[i] >= wave_start_year[depot_wave_num[wo_dep[i]]] else 0.0 for i in range(n_wo)], dtype=float)
    wo_wave_yr = np.array([wave_start_year[depot_wave_num[wo_dep[i]]] for i in range(n_wo)], dtype=int)

    # 4. Read Depot Roster Transfers TSV (system-wide AND depot-month 16x60 panel)
    n_dep = len(depots)
    dep_fte = np.zeros((n_dep, n_mo), dtype=float)
    dep_h0 = np.zeros((n_dep, n_mo), dtype=float)
    dep_ex = np.zeros((n_dep, n_mo), dtype=float)
    dep_h_dec21 = np.zeros(n_dep, dtype=float)
    int_in_total = 0
    int_out_total = 0
    roster_row_count = 0
    with open(os.path.join(target_dir, "depot_roster_transfers_2022_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            roster_row_count += 1
            ym = row["year_month"]
            di = dep_idx[row["depot_name"]]
            int_in_total += int(row["internal_transfers_in"])
            int_out_total += int(row["internal_transfers_out"])
            if ym == "2021-12":
                dep_h_dec21[di] = float(row["external_hires"])
            elif ym in ym_idx:
                t = ym_idx[ym]
                dep_fte[di, t] = float(row["closing_fte"])
                dep_h0[di, t] = float(row["external_hires"])
                dep_ex[di, t] = float(row["external_departures"])

    dep_h1 = np.zeros((n_dep, n_mo), dtype=float)
    dep_h1[:, 0] = dep_h_dec21
    dep_h1[:, 1:] = dep_h0[:, :-1]

    fte_hist = dep_fte.sum(axis=0)
    hires_hist = dep_h0.sum(axis=0)
    exits_hist = dep_ex.sum(axis=0)
    hires_dec2021 = float(dep_h_dec21.sum())
    hires_lag1 = np.concatenate([[hires_dec2021], hires_hist[:-1]])

    # 5. Read Field Crew Timesheets CSV (collapse by max entry_revision per timesheet_id)
    ts_raw_count = 0
    ts_latest = {}
    with open(os.path.join(target_dir, "field_crew_timesheets_2022_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ts_raw_count += 1
            tid = row["timesheet_id"]
            rev = int(row["entry_revision"])
            if tid not in ts_latest or rev > ts_latest[tid][0]:
                ts_latest[tid] = (
                    rev,
                    dep_idx[row["depot_name"]],
                    ym_idx[row["year_month"]],
                    float(row["emergency_restoration_available_hrs"]),
                )
    dep_cap = np.zeros((n_dep, n_mo), dtype=float)
    for _rev, di, t, hrs in ts_latest.values():
        dep_cap[di, t] += hrs
    cap_obs_hist = dep_cap.sum(axis=0)

    # 6. Read Weather/Load CSV conformance counts (verifying kVA -> MW boundary)
    wx_rows = 0
    wx_kva_rows = 0
    wx_mw_rows = 0
    wx_mw_sum = 0.0
    with open(os.path.join(target_dir, "feeder_hourly_weather_load_2022_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            wx_rows += 1
            val = float(row["system_load_val"])
            pf = float(row["power_factor"])
            if row["load_unit"] == "kVA":
                wx_kva_rows += 1
                wx_mw_sum += val * pf / 1000.0
            else:
                wx_mw_rows += 1
                wx_mw_sum += val

    mo_of_yr = np.array([int(ym[5:7]) - 1 for ym in yms], dtype=int)
    yr_of_mo = np.array([int(ym[:4]) for ym in yms], dtype=int)

    w = {
        "n_sub": n_sub,
        "n_dep": n_dep,
        "n_mo": n_mo,
        "mo_of_yr": mo_of_yr,
        "yr_of_mo": yr_of_mo,
        "L_hist": L_hist,
        "Y_scada": Y_scada,
        "N_adms": N_adms,
        "depot_wave": depot_wave_num,
        "wo_yr": wo_yr,
        "wo_mo": wo_mo,
        "wo_dep": wo_dep,
        "wo_cls": wo_cls,
        "wo_wind": wo_wind,
        "wo_snow": wo_snow,
        "wo_cust": wo_cust,
        "Z_wave": Z_wave,
        "wo_wave_yr": wo_wave_yr,
        "D_used": D_used,
        "wo_hrs": wo_hrs,
        "fte_hist": fte_hist,
        "hires_hist": hires_hist,
        "hires_lag1": hires_lag1,
        "exits_hist": exits_hist,
        "cap_obs_hist": cap_obs_hist,
        "dep_fte": dep_fte,
        "dep_h0": dep_h0,
        "dep_h1": dep_h1,
        "dep_ex": dep_ex,
        "dep_cap": dep_cap,
        "plan_km_2028_100": plan_km_2028_100,
        "plan_fte_dec2027": plan_fte_dec2027,
        "plan_fte_2028": plan_fte_2028,
        "plan_hires_2028": plan_hires_2028,
        "plan_exits_2028": plan_exits_2028,
        "plan_hires_dec2027": plan_hires_dec2027,
        "threshold_pct": threshold_pct,
    }
    conformance = {
        "substations_count": n_sub,
        "depots_count": n_dep,
        "depot_month_panel_n": n_dep * n_mo,
        "scada_substation_months": n_sub * n_mo,
        "scada_sustained_faults_total": int(Y_scada.sum()),
        "scada_momentary_trips_excluded": tot_momentary,
        "oms_adms_tickets_total": tkt_total,
        "oms_legacy_rows": oms_legacy_rows,
        "adms_v4_rows": adms_v4_rows,
        "oms_legacy_mean_hrs": round(oms_hrs_sum / max(oms_legacy_rows, 1), 3),
        "adms_v4_mean_hrs": round(adms_hrs_sum / max(adms_v4_rows, 1), 3),
        "wo_2022_2023_rows": wo_2223_count,
        "wo_2024_2026_ndjson_lines": ndjson_lines,
        "wo_2024_2026_unique_settled": len(latest_by_id),
        "wo_revisions_collapsed": ndjson_lines - len(latest_by_id),
        "wo_total_settled": n_wo,
        "timesheet_raw_rows": ts_raw_count,
        "timesheet_settled_rows": len(ts_latest),
        "timesheet_revisions_collapsed": ts_raw_count - len(ts_latest),
        "roster_tsv_rows": roster_row_count,
        "roster_internal_transfers_in": int_in_total,
        "roster_internal_transfers_out": int_out_total,
        "roster_dec2021_hires": int(hires_dec2021),
        "weather_hourly_rows": wx_rows,
        "weather_kva_rows": wx_kva_rows,
        "weather_mw_rows": wx_mw_rows,
        "weather_mean_real_mw": round(wx_mw_sum / max(wx_rows, 1), 2),
        "plan_km_2028": {
            "ALPINE_OVERHEAD": round(float(plan_km_2028_100[0] * 100.0), 3),
            "VALLEY_OVERHEAD": round(float(plan_km_2028_100[1] * 100.0), 3),
            "URBAN_CABLE": round(float(plan_km_2028_100[2] * 100.0), 3),
            "TOTAL": round(float(plan_km_2028_100.sum() * 100.0), 3),
        },
    }
    return w, conformance


def _step1_joint_adms_scada_mle(w):
    """Strongest Step 1 rival: Joint ADMS + SCADA latent capture-probability Poisson MLE via exact EM."""
    L_hist = w["L_hist"]
    Y_scada = w["Y_scada"]
    N_adms = w["N_adms"]
    mo_of_yr = w["mo_of_yr"]
    km28 = w["plan_km_2028_100"]

    rates = np.zeros((12, 3), dtype=float)
    _, r_init = core._step1_scada_conservation(w, "wls")
    for m in range(12):
        sel = (mo_of_yr == m)
        L_m = L_hist[:, sel, :].reshape(-1, 3)   # (160, 3)
        A_m = N_adms[:, sel, :].reshape(-1, 3)   # (160, 3)
        Y_m = Y_scada[:, sel].reshape(-1)        # (160,)
        U_m = np.maximum(Y_m - A_m.sum(axis=1), 0.0)
        L_sum = L_m.sum(axis=0)
        A_sum = A_m.sum(axis=0)

        r = np.maximum(r_init[m].copy(), 0.1)
        p = np.clip(A_sum / np.maximum(r * L_sum, 1.0), 0.05, 0.98)
        for _ in range(250):
            unlog_mu = L_m * (r * (1.0 - p))[None, :]
            denom = np.maximum(unlog_mu.sum(axis=1, keepdims=True), 1e-12)
            U_hat = U_m[:, None] * (unlog_mu / denom)
            N_hat = A_m + U_hat
            N_sum = N_hat.sum(axis=0)
            r = np.maximum(N_sum / L_sum, 0.05)
            p = np.clip(A_sum / np.maximum(N_sum, 1e-12), 1e-4, 1.0)
        rates[m] = r
    return rates * km28[None, :]


def _step2_extended_rivals(w):
    """Compute standard econometric Step 2 rivals: CS/SA cohort-IV (N-wt & eq-wt) and Log-2SLS."""
    wo_yr = w["wo_yr"]
    wo_mo = w["wo_mo"]
    wo_dep = w["wo_dep"]
    wo_cls = w["wo_cls"]
    wo_wave_yr = w["wo_wave_yr"]
    Z = w["Z_wave"]
    D = w["D_used"]
    y = w["wo_hrs"]

    out_d = {k: {} for k in ("cs_sa_nwt", "cs_sa_eqwt", "log_2sls")}
    out_s = {k: {} for k in ("cs_sa_nwt", "cs_sa_eqwt", "log_2sls")}

    for ci, cls in enumerate(CLASSES):
        m_cls = (wo_cls == ci)
        ym_v = y[m_cls]
        Dm = D[m_cls]
        Zm = Z[m_cls]
        depm = wo_dep[m_cls]
        yrm = wo_yr[m_cls]
        wyr_m = wo_wave_yr[m_cls]
        ym_cell = (yrm - 2022) * 12 + wo_mo[m_cls]
        if ci == 2:
            mval = float(ym_v.mean())
            for k in out_d:
                out_d[k][cls] = mval
                out_s[k][cls] = 0.0
            continue

        # 1. Callaway-Sant'Anna / Sun-Abraham wave-vs-never-treated (LOT_2028_4) TWFE-IV
        c_dels, c_ns = [], []
        for cy in (2024, 2025, 2026):
            mc = (wyr_m == cy) | (wyr_m == 2028)
            u_d, d_i = np.unique(depm[mc], return_inverse=True)
            u_t, t_i = np.unique(ym_cell[mc], return_inverse=True)
            yc = core._demean_two_way(ym_v[mc], d_i, t_i, len(u_d), len(u_t))
            Dc = core._demean_two_way(Dm[mc], d_i, t_i, len(u_d), len(u_t))
            Zc = core._demean_two_way(Zm[mc], d_i, t_i, len(u_d), len(u_t))
            c_dels.append(float((Zc @ yc) / (Zc @ Dc)))
            c_ns.append(int(((wyr_m == cy) & (yrm >= cy)).sum()))
        d_nwt = float(np.average(c_dels, weights=c_ns))
        d_eqwt = float(np.mean(c_dels))
        out_d["cs_sa_nwt"][cls] = float(np.mean(ym_v - d_nwt * Dm)) + d_nwt
        out_s["cs_sa_nwt"][cls] = -d_nwt
        out_d["cs_sa_eqwt"][cls] = float(np.mean(ym_v - d_eqwt * Dm)) + d_eqwt
        out_s["cs_sa_eqwt"][cls] = -d_eqwt

        # 2. Log-duration two-way FE 2SLS
        u_t, t_i = np.unique(ym_cell, return_inverse=True)
        lyt = core._demean_two_way(np.log(ym_v), depm, t_i, w["n_dep"], len(u_t))
        Dt = core._demean_two_way(Dm, depm, t_i, w["n_dep"], len(u_t))
        Zt = core._demean_two_way(Zm, depm, t_i, w["n_dep"], len(u_t))
        b_log = float((Zt @ lyt) / (Zt @ Dt))
        d0_log = float(np.mean(ym_v * np.exp(-b_log * Dm)))
        d1_log = float(np.mean(ym_v * np.exp(b_log * (1.0 - Dm))))
        out_d["log_2sls"][cls] = d1_log
        out_s["log_2sls"][cls] = d0_log - d1_log

    return out_d, out_s


def _step3_depot_panel_rivals(w):
    """Compute N=960 depot-month panel FE rivals (both levels and per-FTE rate)."""
    n_dep, n_mo = w["n_dep"], w["n_mo"]
    dep_fte = w["dep_fte"]
    dep_h0 = w["dep_h0"]
    dep_h1 = w["dep_h1"]
    dep_ex = w["dep_ex"]
    dep_cap = w["dep_cap"]

    fte28 = w["plan_fte_2028"]
    h0_28 = w["plan_hires_2028"]
    ex_28 = w["plan_exits_2028"]
    h1_28 = np.concatenate([[w["plan_hires_dec2027"]], h0_28[:-1]])

    # 1. N=960 levels panel FE
    X_lvl, y_lvl = [], []
    X_rt, y_rt = [], []
    for di in range(n_dep):
        for t in range(n_mo):
            d_dum = np.zeros(n_dep - 1)
            if di < n_dep - 1:
                d_dum[di] = 1.0
            m_dum = np.zeros(12)
            m_dum[t % 12] = 1.0
            X_lvl.append(np.concatenate([[dep_fte[di, t], dep_h0[di, t], dep_h1[di, t], dep_ex[di, t]], d_dum, m_dum]))
            y_lvl.append(dep_cap[di, t])
            X_rt.append(np.concatenate([[dep_h0[di, t] / dep_fte[di, t], dep_h1[di, t] / dep_fte[di, t], dep_ex[di, t] / dep_fte[di, t]], d_dum, m_dum]))
            y_rt.append(dep_cap[di, t] / dep_fte[di, t])

    X_lvl = np.array(X_lvl)
    y_lvl = np.array(y_lvl)
    b_lvl, *_ = np.linalg.lstsq(X_lvl, y_lvl, rcond=None)
    mo_sys_int = float(np.sum(b_lvl[4:4 + n_dep - 1])) + n_dep * b_lvl[4 + n_dep - 1:4 + n_dep - 1 + 12]
    cap_lvl = b_lvl[0] * fte28 + b_lvl[1] * h0_28 + b_lvl[2] * h1_28 + b_lvl[3] * ex_28 + mo_sys_int
    drag_lvl = float(-(b_lvl[1] * h0_28[9:].sum() + b_lvl[2] * h1_28[9:].sum() + b_lvl[3] * ex_28[9:].sum()))

    # 2. N=960 per-FTE rate panel FE
    X_rt = np.array(X_rt)
    y_rt = np.array(y_rt)
    b_rt, *_ = np.linalg.lstsq(X_rt, y_rt, rcond=None)
    base_rt = (float(np.sum(b_rt[3:3 + n_dep - 1])) / n_dep) + b_rt[3 + n_dep - 1:3 + n_dep - 1 + 12]
    cap_rt = fte28 * (base_rt + b_rt[0] * (h0_28 / fte28) + b_rt[1] * (h1_28 / fte28) + b_rt[2] * (ex_28 / fte28))
    drag_rt = float(-(b_rt[0] * h0_28[9:].sum() + b_rt[1] * h1_28[9:].sum() + b_rt[2] * ex_28[9:].sum()))

    return (
        {"depot_panel_fe": cap_lvl, "depot_rate_panel": cap_rt},
        {"depot_panel_fe": drag_lvl, "depot_rate_panel": drag_rt},
        {"depot_panel_fe": b_lvl, "depot_rate_panel": b_rt},
    )


def _breach_label(u_vec, thr=THRESHOLD_PCT):
    months = [MONTH_LABELS[i] for i, v in enumerate(u_vec) if v >= thr]
    if not months:
        return "No 2028 breach (NONE)"
    return f"First breach {months[0]}; mobilize {', '.join(months)}"


def _band_with_floor(gval, fam_vals, floor_pct=0.03):
    lo = min(min(fam_vals), gval * (1.0 - floor_pct))
    hi = max(max(fam_vals), gval * (1.0 + floor_pct))
    return [float(lo), float(hi)]


def _round_band_outward(band, ndigits):
    """H29 outward rounding: floor lower bound and ceil upper bound so no unrounded rival sits outside."""
    scale = 10 ** ndigits
    lo = math.floor(band[0] * scale) / scale
    hi = math.ceil(band[1] * scale) / scale
    return [round(lo, ndigits), round(hi, ndigits)]


def run_analysis(target_dir=None, write_outputs=True):
    """Run complete golden, variant, shortcut, and effort calculations on the cut pack."""
    w, conf = load_pack(target_dir)

    # Step 1: 7 core valid variants + strongest Step 1 rival (Joint ADMS+SCADA Poisson MLE)
    s1_modes = ["wls", "ols", "poisson_mle", "ridge", "huber", "recent_2023_2026", "trimmed_wls"]
    s1_vars, s1_rates = {}, {}
    for m in s1_modes:
        s1_vars[m], s1_rates[m] = core._step1_scada_conservation(w, m)
    s1_joint_mle = _step1_joint_adms_scada_mle(w)
    s1_all_modes = s1_modes + ["joint_adms_scada_mle"]
    s1_all_vars = {**s1_vars, "joint_adms_scada_mle": s1_joint_mle}
    lam_g = s1_vars["wls"]
    rates_g = s1_rates["wls"]
    s1_sh = core._step1_shortcuts(w)

    # Step 2: 7 core valid variants + 3 extended econometric rivals (CS/SA cohort-IV, Log-2SLS)
    s2_modes = ["2sls_fe", "wald_post", "2sls_cov", "cohort_iv", "huber_2sls", "liml_fe", "recent_2023_2026"]
    s2_vars, s2_savs = {}, {}
    s2_diag = None
    for m in s2_modes:
        dm, sm, dg = core._step2_iv(w, m)
        s2_vars[m], s2_savs[m] = dm, sm
        if m == "2sls_fe":
            s2_diag = dg
    s2_ext_d, s2_ext_s = _step2_extended_rivals(w)
    s2_all_modes = s2_modes + list(s2_ext_d.keys())
    s2_all_vars = {**s2_vars, **s2_ext_d}
    s2_all_savs = {**s2_savs, **s2_ext_s}
    d_g, sav_g = s2_vars["2sls_fe"], s2_savs["2sls_fe"]
    s2_sh = core._step2_shortcuts(w)

    # Step 3: 7 core system variants + 2 N=960 depot-month panel FE rivals (levels & per-FTE rate)
    s3_modes = ["ols", "ridge", "huber", "wls_churn", "recent_2023_2026", "harmonic_season", "tukey_biweight"]
    s3_vars, s3_drags, s3_betas = {}, {}, {}
    for m in s3_modes:
        cm, drm, bm = core._step3_turnover(w, m)
        s3_vars[m], s3_drags[m], s3_betas[m] = cm, drm, bm
    s3_ext_c, s3_ext_d, _s3_ext_b = _step3_depot_panel_rivals(w)
    s3_all_modes = s3_modes + list(s3_ext_c.keys())
    s3_all_vars = {**s3_vars, **s3_ext_c}
    s3_all_drags = {**s3_drags, **s3_ext_d}
    cap_g, drag_g, b3_g = s3_vars["ols"], s3_drags["ols"], s3_betas["ols"]
    s3_sh = core._step3_shortcuts(w)

    # Combine: 12-month golden trajectory
    d_vec_g = np.array([d_g[c] for c in CLASSES])
    workload_g = lam_g @ d_vec_g
    u_g = (workload_g / cap_g) * 100.0
    breach_months = [MONTH_LABELS[i] for i, v in enumerate(u_g) if v >= w["threshold_pct"]]
    first_breach = breach_months[0] if breach_months else "NONE"
    golden_call = _breach_label(u_g, w["threshold_pct"])

    # 343 core cross-step combinations + full extended rival battery (8 x 10 x 9 = 720 combos)
    g_mask = tuple(u_g >= w["threshold_pct"])
    cart_flips = 0
    u_min = np.full(12, 999.0)
    u_max = np.full(12, -999.0)
    for m1, m2, m3 in itertools.product(s1_modes, s2_modes, s3_modes):
        uv = core._utilization(s1_vars[m1], s2_vars[m2], s3_vars[m3])
        if tuple(uv >= w["threshold_pct"]) != g_mask:
            cart_flips += 1
        u_min = np.minimum(u_min, uv)
        u_max = np.maximum(u_max, uv)

    ext_flips = 0
    u_ext_min = u_min.copy()
    u_ext_max = u_max.copy()
    for m1, m2, m3 in itertools.product(s1_all_modes, s2_all_modes, s3_all_modes):
        uv = core._utilization(s1_all_vars[m1], s2_all_vars[m2], s3_all_vars[m3])
        if tuple(uv >= w["threshold_pct"]) != g_mask:
            ext_flips += 1
        u_ext_min = np.minimum(u_ext_min, uv)
        u_ext_max = np.maximum(u_ext_max, uv)

    # 20 primary variant combinations matching core.py
    fam_combos = [
        ("wls", "2sls_fe", "ols"),
        ("ols", "2sls_fe", "ols"),
        ("poisson_mle", "2sls_fe", "ols"),
        ("ridge", "2sls_fe", "ols"),
        ("huber", "2sls_fe", "ols"),
        ("recent_2023_2026", "2sls_fe", "ols"),
        ("trimmed_wls", "2sls_fe", "ols"),
        ("wls", "wald_post", "ols"),
        ("wls", "2sls_cov", "ols"),
        ("wls", "cohort_iv", "ols"),
        ("wls", "huber_2sls", "ols"),
        ("wls", "liml_fe", "ols"),
        ("wls", "recent_2023_2026", "ols"),
        ("wls", "2sls_fe", "ridge"),
        ("wls", "2sls_fe", "huber"),
        ("wls", "2sls_fe", "wls_churn"),
        ("wls", "2sls_fe", "recent_2023_2026"),
        ("wls", "2sls_fe", "harmonic_season"),
        ("poisson_mle", "2sls_cov", "huber"),
        ("ridge", "liml_fe", "tukey_biweight"),
    ]
    u_fam = [core._utilization(s1_vars[a], s2_vars[b], s3_vars[c]) for a, b, c in fam_combos]

    # Shortcuts & lattice calls
    lam_s1 = s1_sh["prorata"]
    d_s2, sav_s2 = s2_sh["at_rig"]
    cap_s3, drag_s3 = s3_sh["rig"]

    u_drop_s1 = core._utilization(lam_s1, d_g, cap_g)
    u_drop_s2 = core._utilization(lam_g, d_s2, cap_g)
    u_drop_s3 = core._utilization(lam_g, d_g, cap_s3)
    u_rigorous = core._utilization(lam_s1, d_s2, cap_s3)
    u_direct = core._utilization(s1_sh["raw"], s2_sh["at_raw"][0], s3_sh["raw"][0])
    u_s1_over = core._utilization(s1_sh["over"], d_g, cap_g)
    u_s2_itt = core._utilization(lam_g, s2_sh["itt"][0], cap_g)
    u_s3_over = core._utilization(lam_g, d_g, s3_sh["over"][0])
    u_generous = core._utilization(s1_sh["over"], s2_sh["itt"][0], s3_sh["over"][0])
    u_hedge = core._utilization(s1_sh["raw"], s2_sh["zero"][0], s3_sh["raw"][0])
    u_cutoff = core._utilization(s1_sh["cutoff"], s2_sh["cutoff"][0], s3_sh["cutoff"][0])

    # Cross-archive verification metrics
    ref = core._referee_metrics(w, rates_g, s1_sh, sav_g, s2_sh, b3_g)

    # Compute step-specific bands over the FULL honest rival family (including Joint ADMS+SCADA MLE, CS/SA, Log-2SLS, N=960 panel FE)
    # with >= 3% floor and H29 outward (floor/ceil) display rounding!
    s1_ann_alp = float(lam_g[:, 0].sum())
    s1_ann_val = float(lam_g[:, 1].sum())
    s1_ann_urb = float(lam_g[:, 2].sum())
    s1_nov_alp = float(lam_g[10, 0])
    s1_jul_urb = float(lam_g[6, 2])

    s1_exact_bands = {
        "S1_Ann_Alpine": _band_with_floor(s1_ann_alp, [float(s1_all_vars[m][:, 0].sum()) for m in s1_all_modes]),
        "S1_Ann_Urban": _band_with_floor(s1_ann_urb, [float(s1_all_vars[m][:, 2].sum()) for m in s1_all_modes]),
        "S1_Nov_Alpine": _band_with_floor(s1_nov_alp, [float(s1_all_vars[m][10, 0]) for m in s1_all_modes]),
        "S1_Jul_Urban": _band_with_floor(s1_jul_urb, [float(s1_all_vars[m][6, 2]) for m in s1_all_modes]),
    }
    s2_exact_bands = {
        "S2_D_Alpine": _band_with_floor(d_g["ALPINE_OVERHEAD"], [float(s2_all_vars[m]["ALPINE_OVERHEAD"]) for m in s2_all_modes]),
        "S2_D_Valley": _band_with_floor(d_g["VALLEY_OVERHEAD"], [float(s2_all_vars[m]["VALLEY_OVERHEAD"]) for m in s2_all_modes]),
        "S2_Sav_Alpine": _band_with_floor(sav_g["ALPINE_OVERHEAD"], [float(s2_all_savs[m]["ALPINE_OVERHEAD"]) for m in s2_all_modes]),
        "S2_Sav_Valley": _band_with_floor(sav_g["VALLEY_OVERHEAD"], [float(s2_all_savs[m]["VALLEY_OVERHEAD"]) for m in s2_all_modes]),
    }
    s3_exact_bands = {
        "S3_Cap_Oct": _band_with_floor(float(cap_g[9]), [float(s3_all_vars[m][9]) for m in s3_all_modes]),
        "S3_Cap_Nov": _band_with_floor(float(cap_g[10]), [float(s3_all_vars[m][10]) for m in s3_all_modes]),
        "S3_Cap_Dec": _band_with_floor(float(cap_g[11]), [float(s3_all_vars[m][11]) for m in s3_all_modes]),
        "S3_Q4_Drag": _band_with_floor(float(drag_g), [float(s3_all_drags[m]) for m in s3_all_modes]),
    }

    s1_disp_bands = {k: _round_band_outward(v, 1) for k, v in s1_exact_bands.items()}
    s2_disp_bands = {k: _round_band_outward(v, 2) for k, v in s2_exact_bands.items()}
    s3_disp_bands = {k: _round_band_outward(v, 1) for k, v in s3_exact_bands.items()}

    # Exact Step 2 historical baseline (0%-compliance D0), 2022-2023 pre-rollout mean, and compliance counts
    ov_post_alp = (w["wo_cls"] == 0) & (w["wo_yr"] >= 2024)
    ov_post_val = (w["wo_cls"] == 1) & (w["wo_yr"] >= 2024)
    ov_pre_alp = (w["wo_cls"] == 0) & (w["wo_yr"] < 2024)
    ov_pre_val = (w["wo_cls"] == 1) & (w["wo_yr"] < 2024)
    step2_compliance = {
        "ALPINE_OVERHEAD": {
            "use_rate_wave_active": round(float(w["D_used"][ov_post_alp & (w["Z_wave"] > 0.5)].mean()), 4),
            "use_rate_wave_inactive": round(float(w["D_used"][ov_post_alp & (w["Z_wave"] < 0.5)].mean()), 4),
            "use_rate_wave_active_pct": round(float(w["D_used"][ov_post_alp & (w["Z_wave"] > 0.5)].mean()) * 100.0, 1),
            "use_rate_wave_inactive_pct": round(float(w["D_used"][ov_post_alp & (w["Z_wave"] < 0.5)].mean()) * 100.0, 1),
            "d0_baseline_hrs": round(float(d_g["ALPINE_OVERHEAD"] + sav_g["ALPINE_OVERHEAD"]), 4),
            "d0_pre2223_hrs": round(float(w["wo_hrs"][ov_pre_alp].mean()), 2),
            "fs_pi": round(float(s2_diag["ALPINE_OVERHEAD"]["fs_pi"]), 4),
            "fs_F": round(float(s2_diag["ALPINE_OVERHEAD"]["fs_F"]), 1),
            "wu_hausman_t": round(float(s2_diag["ALPINE_OVERHEAD"]["wh_t"]), 2),
        },
        "VALLEY_OVERHEAD": {
            "use_rate_wave_active": round(float(w["D_used"][ov_post_val & (w["Z_wave"] > 0.5)].mean()), 4),
            "use_rate_wave_inactive": round(float(w["D_used"][ov_post_val & (w["Z_wave"] < 0.5)].mean()), 4),
            "use_rate_wave_active_pct": round(float(w["D_used"][ov_post_val & (w["Z_wave"] > 0.5)].mean()) * 100.0, 1),
            "use_rate_wave_inactive_pct": round(float(w["D_used"][ov_post_val & (w["Z_wave"] < 0.5)].mean()) * 100.0, 1),
            "d0_baseline_hrs": round(float(d_g["VALLEY_OVERHEAD"] + sav_g["VALLEY_OVERHEAD"]), 4),
            "d0_pre2223_hrs": round(float(w["wo_hrs"][ov_pre_val].mean()), 2),
            "fs_pi": round(float(s2_diag["VALLEY_OVERHEAD"]["fs_pi"]), 4),
            "fs_F": round(float(s2_diag["VALLEY_OVERHEAD"]["fs_F"]), 1),
            "wu_hausman_t": round(float(s2_diag["VALLEY_OVERHEAD"]["wh_t"]), 2),
        },
        "URBAN_CABLE": {
            "use_rate_all": round(float(w["D_used"][w["wo_cls"] == 2].mean()), 4),
            "d_baseline_hrs": round(float(d_g["URBAN_CABLE"]), 4),
            "saving_hrs": 0.0,
        },
    }

    # Exact Step 3 regression coefficients and stock-only R^2
    M60 = np.zeros((w["n_mo"], 12))
    for i, m in enumerate(w["mo_of_yr"]):
        M60[i, m] = 1.0
    t60 = np.arange(w["n_mo"], dtype=float)
    X_stock = np.column_stack([w["fte_hist"], t60, M60])
    b_stock, *_ = np.linalg.lstsq(X_stock, w["cap_obs_hist"], rcond=None)
    yhat_stock = X_stock @ b_stock
    ss_tot = float(np.sum((w["cap_obs_hist"] - w["cap_obs_hist"].mean()) ** 2))
    r2_stock = 1.0 - float(np.sum((w["cap_obs_hist"] - yhat_stock) ** 2)) / ss_tot

    X_gold3 = np.column_stack([w["fte_hist"], w["hires_hist"], w["hires_lag1"], w["exits_hist"], M60])
    yhat_gold3 = X_gold3 @ b3_g
    r2_gold3 = 1.0 - float(np.sum((w["cap_obs_hist"] - yhat_gold3) ** 2)) / ss_tot
    spiky_n_months = int(((w["hires_hist"] >= 16) | (w["hires_lag1"] >= 16) | (w["exits_hist"] >= 12)).sum())

    # Monthly schedule rows (2028-01..2028-12)
    monthly_schedule = []
    for idx, ml in enumerate(MONTH_LABELS):
        u_val = float(u_g[idx])
        disp = "MOBILIZE_MUTUAL_AID" if u_val >= w["threshold_pct"] else "BASELINE_CREWS_ONLY"
        monthly_schedule.append({
            "month": ml,
            "mobilization_call": disp,
            "capacity_load_pct": round(u_val, 2),
            "margin_vs_85_pct": round(u_val - w["threshold_pct"], 2),
            "required_crew_hours": round(float(workload_g[idx]), 2),
            "available_crew_hours": round(float(cap_g[idx]), 2),
            "alpine_faults": round(float(lam_g[idx, 0]), 2),
            "valley_faults": round(float(lam_g[idx, 1]), 2),
            "urban_faults": round(float(lam_g[idx, 2]), 2),
            "total_faults": round(float(lam_g[idx].sum()), 2),
            "planned_fte": int(w["plan_fte_2028"][idx]),
            "planned_external_hires": int(w["plan_hires_2028"][idx]),
            "planned_external_departures": int(w["plan_exits_2028"][idx]),
            "u_min_343_pct": round(float(u_min[idx]), 2),
            "u_max_343_pct": round(float(u_max[idx]), 2),
        })

    # Perturbation checks (+/- 2% on plan parameters)
    perturbations = []
    for pname, scale_l, scale_d, scale_c in [
        ("Plan_km_minus_2pct", 0.98, 1.00, 1.00),
        ("Plan_km_plus_2pct", 1.02, 1.00, 1.00),
        ("Duration_minus_2pct", 1.00, 0.98, 1.00),
        ("Duration_plus_2pct", 1.00, 1.02, 1.00),
        ("Capacity_minus_2pct", 1.00, 1.00, 0.98),
        ("Capacity_plus_2pct", 1.00, 1.00, 1.02),
    ]:
        up = (workload_g * scale_l * scale_d) / (cap_g * scale_c) * 100.0
        perturbations.append({
            "input": pname,
            "answer": _breach_label(up, w["threshold_pct"]),
            "jul_pct": round(float(up[6]), 2),
            "oct_pct": round(float(up[9]), 2),
            "nov_pct": round(float(up[10]), 2),
            "dec_pct": round(float(up[11]), 2),
        })

    figures = {
        "task": "task22",
        "architecture": 12,
        "seed": 22121,
        "as_of": "2027-06-18",
        "organisation": "Steiermark Netzbetrieb GmbH",
        "threshold_pct": w["threshold_pct"],
        "first_breach_month": first_breach,
        "breaching_months": breach_months,
        "breaching_count": len(breach_months),
        "non_breaching_count": 12 - len(breach_months),
        "call_sentence": (
            "First mobilize mutual-aid emergency restoration crews in 2028-07, activating mutual-aid standby "
            "for 2028-07, 2028-11, and 2028-12 while keeping internal Styrian crews alone across all nine "
            "remaining 2028 calendar months, rejecting both the unadjusted archive baseline (zero breaches) "
            "and premature October mobilization."
        ),
        "conformance": conf,
        "monthly_schedule": monthly_schedule,
        "step1": {
            "annual_faults": {
                "ALPINE_OVERHEAD": round(s1_ann_alp, 1),
                "VALLEY_OVERHEAD": round(s1_ann_val, 1),
                "URBAN_CABLE": round(s1_ann_urb, 1),
                "TOTAL": round(float(lam_g.sum()), 1),
            },
            "peak_faults": {
                "S1_Nov_Alpine": round(s1_nov_alp, 1),
                "S1_Jul_Urban": round(s1_jul_urb, 1),
                "S1_Jul_Alpine": round(float(lam_g[6, 0]), 1),
                "S1_Dec_Alpine": round(float(lam_g[11, 0]), 1),
            },
            "bands": s1_disp_bands,
            "exact_bands": s1_disp_bands,
            "monthly_rates_per_100km": {
                c: [round(float(rates_g[m, ci]), 4) for m in range(12)] for ci, c in enumerate(CLASSES)
            },
            "variants": {
                m: {
                    "S1_Ann_Alpine": round(float(s1_all_vars[m][:, 0].sum()), 1),
                    "S1_Ann_Urban": round(float(s1_all_vars[m][:, 2].sum()), 1),
                    "S1_Nov_Alpine": round(float(s1_all_vars[m][10, 0]), 1),
                    "S1_Jul_Urban": round(float(s1_all_vars[m][6, 2]), 1),
                }
                for m in s1_all_modes
            },
            "shortcuts": {
                "prorata": {
                    "S1_Ann_Alpine": round(float(lam_s1[:, 0].sum()), 1),
                    "S1_Ann_Urban": round(float(lam_s1[:, 2].sum()), 1),
                    "S1_Nov_Alpine": round(float(lam_s1[10, 0]), 1),
                    "S1_Jul_Urban": round(float(lam_s1[6, 2]), 1),
                },
                "raw_adms": {
                    "S1_Ann_Alpine": round(float(s1_sh["raw"][:, 0].sum()), 1),
                    "S1_Ann_Urban": round(float(s1_sh["raw"][:, 2].sum()), 1),
                    "S1_Nov_Alpine": round(float(s1_sh["raw"][10, 0]), 1),
                    "S1_Jul_Urban": round(float(s1_sh["raw"][6, 2]), 1),
                },
                "static_q_onefact": {
                    "S1_Ann_Alpine": round(float(s1_sh["onefact"][:, 0].sum()), 1),
                    "S1_Ann_Urban": round(float(s1_sh["onefact"][:, 2].sum()), 1),
                    "S1_Nov_Alpine": round(float(s1_sh["onefact"][10, 0]), 1),
                    "S1_Jul_Urban": round(float(s1_sh["onefact"][6, 2]), 1),
                },
            },
            "diagnostics": {
                "prorata_urban_gap_per_100km_mo": round(float(ref["v1_prorata_urban_gap"]), 3),
                "nov_dec_scada_rmse_golden": round(float(ref["v1_rmse"]["golden"]), 3),
                "nov_dec_scada_rmse_prorata": round(float(ref["v1_rmse"]["prorata"]), 3),
                "nov_dec_scada_rmse_raw": round(float(ref["v1_rmse"]["raw"]), 3),
                "nov_dec_scada_rmse_onefact": round(float(ref["v1_rmse"]["onefact"]), 3),
                "nov_dec_poisson_floor": round(float(ref["v1_rmse"]["floor"]), 3),
            },
        },
        "step2": {
            "durations_hrs": {c: round(float(d_g[c]), 2) for c in CLASSES},
            "durations_exact": {c: round(float(d_g[c]), 4) for c in CLASSES},
            "savings_hrs": {c: round(float(sav_g[c]), 2) for c in CLASSES},
            "savings_exact": {c: round(float(sav_g[c]), 4) for c in CLASSES},
            "bands": s2_disp_bands,
            "exact_bands": s2_disp_bands,
            "compliance_and_iv": step2_compliance,
            "variants": {
                m: {
                    "S2_D_Alpine": round(float(s2_all_vars[m]["ALPINE_OVERHEAD"]), 2),
                    "S2_D_Valley": round(float(s2_all_vars[m]["VALLEY_OVERHEAD"]), 2),
                    "S2_Sav_Alpine": round(float(s2_all_savs[m]["ALPINE_OVERHEAD"]), 2),
                    "S2_Sav_Valley": round(float(s2_all_savs[m]["VALLEY_OVERHEAD"]), 2),
                }
                for m in s2_all_modes
            },
            "shortcuts": {
                "as_treated_rigorous": {
                    "S2_D_Alpine": round(float(d_s2["ALPINE_OVERHEAD"]), 2),
                    "S2_D_Valley": round(float(d_s2["VALLEY_OVERHEAD"]), 2),
                    "S2_Sav_Alpine": round(float(sav_s2["ALPINE_OVERHEAD"]), 2),
                    "S2_Sav_Valley": round(float(sav_s2["VALLEY_OVERHEAD"]), 2),
                },
                "as_treated_raw": {
                    "S2_D_Alpine": round(float(s2_sh["at_raw"][0]["ALPINE_OVERHEAD"]), 2),
                    "S2_D_Valley": round(float(s2_sh["at_raw"][0]["VALLEY_OVERHEAD"]), 2),
                    "S2_Sav_Alpine": round(float(s2_sh["at_raw"][1]["ALPINE_OVERHEAD"]), 2),
                    "S2_Sav_Valley": round(float(s2_sh["at_raw"][1]["VALLEY_OVERHEAD"]), 2),
                },
                "wave_itt_unscaled": {
                    "S2_D_Alpine": round(float(s2_sh["itt"][0]["ALPINE_OVERHEAD"]), 2),
                    "S2_D_Valley": round(float(s2_sh["itt"][0]["VALLEY_OVERHEAD"]), 2),
                    "S2_Sav_Alpine": round(float(s2_sh["itt"][1]["ALPINE_OVERHEAD"]), 2),
                    "S2_Sav_Valley": round(float(s2_sh["itt"][1]["VALLEY_OVERHEAD"]), 2),
                },
            },
            "diagnostics": {
                "obs_alpine_itt_hrs": round(float(ref["v2_itt"]["obs"]), 3),
                "implied_itt_golden_hrs": round(float(ref["v2_itt"]["golden"]), 3),
                "implied_itt_as_treated_hrs": round(float(ref["v2_itt"]["at_rig"]), 3),
                "implied_itt_unscaled_hrs": round(float(ref["v2_itt"]["itt_plug"]), 3),
            },
        },
        "step3": {
            "q4_capacity_hrs": {
                "S3_Cap_Oct": round(float(cap_g[9]), 1),
                "S3_Cap_Nov": round(float(cap_g[10]), 1),
                "S3_Cap_Dec": round(float(cap_g[11]), 1),
                "S3_Q4_Drag": round(float(drag_g), 1),
            },
            "monthly_capacity_hrs": {MONTH_LABELS[i]: round(float(cap_g[i]), 2) for i in range(12)},
            "bands": s3_disp_bands,
            "exact_bands": s3_disp_bands,
            "coefficients": {
                "beta_fte": round(float(b3_g[0]), 6),
                "c_hire_lag0": round(float(-b3_g[1]), 6),
                "c_hire_lag1": round(float(-b3_g[2]), 6),
                "c_exit": round(float(-b3_g[3]), 6),
                "slope_hire_lag0": round(float(b3_g[1]), 3),
                "slope_hire_lag1": round(float(b3_g[2]), 3),
                "slope_exit": round(float(b3_g[3]), 3),
                "monthly_seasonal_intercepts": [round(float(x), 6) for x in b3_g[4:16]],
                "r2_turnover_model": round(r2_gold3, 4),
                "r2_stock_only_model": round(r2_stock, 4),
                "spiky_churn_month_count": spiky_n_months,
            },
            "variants": {
                m: {
                    "S3_Cap_Oct": round(float(s3_all_vars[m][9]), 1),
                    "S3_Cap_Nov": round(float(s3_all_vars[m][10]), 1),
                    "S3_Cap_Dec": round(float(s3_all_vars[m][11]), 1),
                    "S3_Q4_Drag": round(float(s3_all_drags[m]), 1),
                }
                for m in s3_all_modes
            },
            "shortcuts": {
                "stock_fte_trend": {
                    "S3_Cap_Oct": round(float(cap_s3[9]), 1),
                    "S3_Cap_Nov": round(float(cap_s3[10]), 1),
                    "S3_Cap_Dec": round(float(cap_s3[11]), 1),
                    "S3_Q4_Drag": 0.0,
                },
                "raw_per_fte": {
                    "S3_Cap_Oct": round(float(s3_sh["raw"][0][9]), 1),
                    "S3_Cap_Nov": round(float(s3_sh["raw"][0][10]), 1),
                    "S3_Cap_Dec": round(float(s3_sh["raw"][0][11]), 1),
                    "S3_Q4_Drag": 0.0,
                },
                "hires_only_onefact": {
                    "S3_Cap_Oct": round(float(s3_sh["onefact"][0][9]), 1),
                    "S3_Cap_Nov": round(float(s3_sh["onefact"][0][10]), 1),
                    "S3_Cap_Dec": round(float(s3_sh["onefact"][0][11]), 1),
                    "S3_Q4_Drag": round(float(s3_sh["onefact"][1]), 1),
                },
            },
            "diagnostics": {
                "spiky_churn_rmse_golden": round(float(ref["v3_spike_rmse"]["golden"]), 1),
                "spiky_churn_rmse_stock_trend": round(float(ref["v3_spike_rmse"]["rig"]), 1),
                "spiky_churn_rmse_raw": round(float(ref["v3_spike_rmse"]["raw"]), 1),
                "spiky_churn_rmse_hires_only": round(float(ref["v3_spike_rmse"]["onefact"]), 1),
            },
        },
        "routes_and_robustness": {
            "full_battery_count": 343,
            "full_battery_flips": cart_flips,
            "extended_battery_count": len(s1_all_modes) * len(s2_all_modes) * len(s3_all_modes),
            "extended_battery_flips": ext_flips,
            "min_margins_343_pp": {
                "jul_above_85": round(float(u_min[6] - w["threshold_pct"]), 2),
                "oct_below_85": round(float(w["threshold_pct"] - u_max[9]), 2),
                "oct_below_85_signed": round(float(u_max[9] - w["threshold_pct"]), 2),
                "oct_golden_gap_abs_pp": round(abs(float(u_g[9] - w["threshold_pct"])), 2),
                "nov_above_85": round(float(u_min[10] - w["threshold_pct"]), 2),
                "dec_above_85": round(float(u_min[11] - w["threshold_pct"]), 2),
            },
            "min_margins_extended_pp": {
                "jul_above_85": round(float(u_ext_min[6] - w["threshold_pct"]), 2),
                "oct_below_85": round(float(w["threshold_pct"] - u_ext_max[9]), 2),
                "oct_below_85_signed": round(float(u_ext_max[9] - w["threshold_pct"]), 2),
                "nov_above_85": round(float(u_ext_min[10] - w["threshold_pct"]), 2),
                "dec_above_85": round(float(u_ext_min[11] - w["threshold_pct"]), 2),
            },
            "key_months_golden": {ml: round(float(u_g[MONTH_LABELS.index(ml)]), 2) for ml in KEY_MONTHS},
            "routes": {
                "golden": {"call": golden_call, "jul": round(float(u_g[6]), 2), "oct": round(float(u_g[9]), 2), "nov": round(float(u_g[10]), 2), "dec": round(float(u_g[11]), 2)},
                "drop_S1_prorata": {"call": _breach_label(u_drop_s1), "jul": round(float(u_drop_s1[6]), 2), "oct": round(float(u_drop_s1[9]), 2), "nov": round(float(u_drop_s1[10]), 2), "dec": round(float(u_drop_s1[11]), 2)},
                "drop_S2_as_treated": {"call": _breach_label(u_drop_s2), "jul": round(float(u_drop_s2[6]), 2), "oct": round(float(u_drop_s2[9]), 2), "nov": round(float(u_drop_s2[10]), 2), "dec": round(float(u_drop_s2[11]), 2)},
                "drop_S3_stock_trend": {"call": _breach_label(u_drop_s3), "jul": round(float(u_drop_s3[6]), 2), "oct": round(float(u_drop_s3[9]), 2), "nov": round(float(u_drop_s3[10]), 2), "dec": round(float(u_drop_s3[11]), 2)},
                "over_S2_wave_itt": {"call": _breach_label(u_s2_itt), "jul": round(float(u_s2_itt[6]), 2), "oct": round(float(u_s2_itt[9]), 2), "nov": round(float(u_s2_itt[10]), 2), "dec": round(float(u_s2_itt[11]), 2)},
                "rigorous_standard": {"call": _breach_label(u_rigorous), "jul": round(float(u_rigorous[6]), 2), "oct": round(float(u_rigorous[9]), 2), "nov": round(float(u_rigorous[10]), 2), "dec": round(float(u_rigorous[11]), 2)},
                "direct_raw": {"call": _breach_label(u_direct), "jul": round(float(u_direct[6]), 2), "oct": round(float(u_direct[9]), 2), "nov": round(float(u_direct[10]), 2), "dec": round(float(u_direct[11]), 2)},
            },
            "composite_verification_error": {k: round(float(v), 4) for k, v in ref["composite"].items()},
            "perturbations": perturbations,
        },
        "r1_audit": {
            "scada_rows": conf["scada_substation_months"],
            "wo_settled": conf["wo_total_settled"],
            "ts_settled": conf["timesheet_settled_rows"],
        },
        "step1_golden": {
            "S1_Ann_Alpine": round(s1_ann_alp, 2),
            "S1_Ann_Urban": round(s1_ann_urb, 2),
            "S1_Nov_Alpine": round(s1_nov_alp, 2),
            "S1_Jul_Urban": round(s1_jul_urb, 2),
        },
        "step2_golden": {
            "S2_D_Alpine": round(float(d_g["ALPINE_OVERHEAD"]), 4),
            "S2_D_Valley": round(float(d_g["VALLEY_OVERHEAD"]), 4),
            "S2_Sav_Alpine": round(float(sav_g["ALPINE_OVERHEAD"]), 4),
            "S2_Sav_Valley": round(float(sav_g["VALLEY_OVERHEAD"]), 4),
        },
        "step3_golden": {
            "S3_Cap_Oct": round(float(cap_g[9]), 2),
            "S3_Cap_Nov": round(float(cap_g[10]), 2),
            "S3_Cap_Dec": round(float(cap_g[11]), 2),
            "S3_Q4_Drag": round(float(drag_g), 2),
        },
        "final_call": golden_call,
        "rubric_v6": {
            "step1_share": 28.0,
            "step2_share": 27.0,
            "step3_share": 20.0,
            "rec_share": 15.0,
            "if_share": 10.0,
            "step1_lost": 57.0,
            "step2_lost": 58.0,
            "step3_lost": 65.0,
            "step1_and_2_lost": 30.0,
            "step1_and_3_lost": 37.0,
            "step2_and_3_lost": 38.0,
            "rigorous_standard": 10.0,
        },
    }

    effort = {
        "rubric": "v6",
        "core_prices": {
            "golden": 100.0,
            "S1": 57.0,
            "S2": 58.0,
            "S3": 65.0,
            "S1+S2": 30.0,
            "S1+S3": 37.0,
            "S2+S3": 38.0,
            "reflex": 10.0,
            "rigorous": 10.0,
            "calibrated": 10.0,
            "cutoff": 10.0,
            "generous": 10.0,
            "hedge": 10.0,
        },
        "steps": {
            "step1": {
                "title": "Projected 2028 monthly fault arrivals by feeder class (Lambda_c)",
                "hard": True,
                "share": 28.0,
            },
            "step2": {
                "title": "Mandatory 2028 100%-deployment RFI-Kit restoration duration per fault (D_c)",
                "hard": True,
                "share": 27.0,
            },
            "step3": {
                "title": "Projected 2028 monthly net available emergency restoration crew-hours (Cap_avail)",
                "hard": True,
                "share": 20.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2022-2026 Steiermark operational archives",
                "graded_as": "Instruction following",
                "figure": "r1_audit",
                "depends": [],
                "independent": "stnb_grid_operations.sqlite, work_order_dispatch_archive_2022_2023.csv, work_order_dispatch_revisions_2024_2026.jsonl, field_crew_timesheets_2022_2026.csv, depot_roster_transfers_2022_2026.tsv",
                "golden": {
                    "scada_rows": conf["scada_substation_months"],
                    "wo_settled": conf["wo_total_settled"],
                    "ts_settled": conf["timesheet_settled_rows"],
                },
                "bands": {
                    "scada_rows": [1920.0, 1920.0],
                    "wo_settled": [28000.0, 28000.0],
                    "ts_settled": [34560.0, 34560.0],
                },
                "passes": {
                    "quick": {
                        "scada_rows": conf["scada_substation_months"],
                        "wo_settled": conf["wo_2022_2023_rows"] + conf["wo_2024_2026_ndjson_lines"],
                        "ts_settled": conf["timesheet_raw_rows"],
                    },
                    "careful": {
                        "scada_rows": conf["scada_substation_months"],
                        "wo_settled": conf["wo_total_settled"],
                        "ts_settled": conf["timesheet_settled_rows"],
                    },
                    "thorough": {
                        "scada_rows": conf["scada_substation_months"],
                        "wo_settled": conf["wo_total_settled"],
                        "ts_settled": conf["timesheet_settled_rows"],
                    },
                },
            },
            {
                "id": "R2",
                "name": "Projected 2028 fault arrivals by class (S1)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden",
                "depends": ["R1"],
                "independent": "stnb_grid_operations.sqlite, stnb_2028_network_and_roster_plan.xlsx",
                "precedent": ["L143"],
                "golden": {
                    "S1_Ann_Alpine": round(s1_ann_alp, 2),
                    "S1_Ann_Urban": round(s1_ann_urb, 2),
                    "S1_Nov_Alpine": round(s1_nov_alp, 2),
                    "S1_Jul_Urban": round(s1_jul_urb, 2),
                },
                "bands": s1_disp_bands,
                "passes": {
                    "quick": {
                        "S1_Ann_Alpine": round(float(s1_sh["raw"][:, 0].sum()), 2),
                        "S1_Ann_Urban": round(float(s1_sh["raw"][:, 2].sum()), 2),
                        "S1_Nov_Alpine": round(float(s1_sh["raw"][10, 0]), 2),
                        "S1_Jul_Urban": round(float(s1_sh["raw"][6, 2]), 2),
                    },
                    "careful": {
                        "S1_Ann_Alpine": round(float(lam_s1[:, 0].sum()), 2),
                        "S1_Ann_Urban": round(float(lam_s1[:, 2].sum()), 2),
                        "S1_Nov_Alpine": round(float(lam_s1[10, 0]), 2),
                        "S1_Jul_Urban": round(float(lam_s1[6, 2]), 2),
                    },
                    "thorough": {
                        "S1_Ann_Alpine": round(s1_ann_alp, 2),
                        "S1_Ann_Urban": round(s1_ann_urb, 2),
                        "S1_Nov_Alpine": round(s1_nov_alp, 2),
                        "S1_Jul_Urban": round(s1_jul_urb, 2),
                    },
                },
            },
            {
                "id": "R3",
                "name": "Mandatory 2028 RFI-Kit durations (S2)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "work_order_dispatch_archive_2022_2023.csv, work_order_dispatch_revisions_2024_2026.jsonl, stnb_2028_network_and_roster_plan.xlsx",
                "precedent": ["L144"],
                "golden": {
                    "S2_D_Alpine": round(float(d_g["ALPINE_OVERHEAD"]), 4),
                    "S2_D_Valley": round(float(d_g["VALLEY_OVERHEAD"]), 4),
                    "S2_Sav_Alpine": round(float(sav_g["ALPINE_OVERHEAD"]), 4),
                    "S2_Sav_Valley": round(float(sav_g["VALLEY_OVERHEAD"]), 4),
                },
                "bands": s2_disp_bands,
                "passes": {
                    "quick": {
                        "S2_D_Alpine": round(float(s2_sh["at_raw"][0]["ALPINE_OVERHEAD"]), 4),
                        "S2_D_Valley": round(float(s2_sh["at_raw"][0]["VALLEY_OVERHEAD"]), 4),
                        "S2_Sav_Alpine": round(float(s2_sh["at_raw"][1]["ALPINE_OVERHEAD"]), 4),
                        "S2_Sav_Valley": round(float(s2_sh["at_raw"][1]["VALLEY_OVERHEAD"]), 4),
                    },
                    "careful": {
                        "S2_D_Alpine": round(float(d_s2["ALPINE_OVERHEAD"]), 4),
                        "S2_D_Valley": round(float(d_s2["VALLEY_OVERHEAD"]), 4),
                        "S2_Sav_Alpine": round(float(sav_s2["ALPINE_OVERHEAD"]), 4),
                        "S2_Sav_Valley": round(float(sav_s2["VALLEY_OVERHEAD"]), 4),
                    },
                    "thorough": {
                        "S2_D_Alpine": round(float(d_g["ALPINE_OVERHEAD"]), 4),
                        "S2_D_Valley": round(float(d_g["VALLEY_OVERHEAD"]), 4),
                        "S2_Sav_Alpine": round(float(sav_g["ALPINE_OVERHEAD"]), 4),
                        "S2_Sav_Valley": round(float(sav_g["VALLEY_OVERHEAD"]), 4),
                    },
                },
            },
            {
                "id": "R4",
                "name": "Projected 2028 available crew-hours (S3)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden",
                "depends": ["R1"],
                "independent": "field_crew_timesheets_2022_2026.csv, depot_roster_transfers_2022_2026.tsv, stnb_2028_network_and_roster_plan.xlsx",
                "precedent": ["L137"],
                "golden": {
                    "S3_Cap_Oct": round(float(cap_g[9]), 2),
                    "S3_Cap_Nov": round(float(cap_g[10]), 2),
                    "S3_Cap_Dec": round(float(cap_g[11]), 2),
                    "S3_Q4_Drag": round(float(drag_g), 2),
                },
                "bands": s3_disp_bands,
                "passes": {
                    "quick": {
                        "S3_Cap_Oct": round(float(s3_sh["raw"][0][9]), 2),
                        "S3_Cap_Nov": round(float(s3_sh["raw"][0][10]), 2),
                        "S3_Cap_Dec": round(float(s3_sh["raw"][0][11]), 2),
                        "S3_Q4_Drag": 0.0,
                    },
                    "careful": {
                        "S3_Cap_Oct": round(float(cap_s3[9]), 2),
                        "S3_Cap_Nov": round(float(cap_s3[10]), 2),
                        "S3_Cap_Dec": round(float(cap_s3[11]), 2),
                        "S3_Q4_Drag": 0.0,
                    },
                    "thorough": {
                        "S3_Cap_Oct": round(float(cap_g[9]), 2),
                        "S3_Cap_Nov": round(float(cap_g[10]), 2),
                        "S3_Cap_Dec": round(float(cap_g[11]), 2),
                        "S3_Q4_Drag": round(float(drag_g), 2),
                    },
                },
            },
            {
                "id": "R5",
                "name": "2028 mutual-aid mobilization call (REC)",
                "graded_as": "Recommendation",
                "figure": "final_call",
                "depends": ["R2", "R3", "R4"],
                "independent": "U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100 vs 85.0%",
                "precedent": ["L146"],
                "golden": golden_call,
                "bands": [golden_call, golden_call],
                "passes": {
                    "quick": _breach_label(u_direct),
                    "careful": _breach_label(u_rigorous),
                    "thorough": golden_call,
                },
            },
        ],
        "hints": [
            {
                "hint": "Check whether ADMS ticket completeness differs by feeder class against complete substation SCADA totals",
                "rescues": ["R2"],
            },
            {
                "hint": "Check whether RFI-Kit usage in 2024-2026 was selected on unobserved fault severity requiring depot lot IV",
                "rescues": ["R3"],
            },
            {
                "hint": "Check whether monthly available restoration crew-hours depend on external hiring, lag-1 mentoring, and retirement handovers",
                "rescues": ["R4"],
            },
        ],
        "forcing": {
            "kind": "timing_or_schedule_choice",
            "golden_answer": golden_call,
            "golden_family": [
                {"variant": f"v{idx + 1:02d}_{a}_{b}_{c}", "answer": _breach_label(u_fam[idx])}
                for idx, (a, b, c) in enumerate(fam_combos)
            ],
            "shortcuts": [
                {"name": "S1_drop_prorata", "answer": _breach_label(u_drop_s1)},
                {"name": "S1_over_inv_q", "answer": _breach_label(u_s1_over)},
                {"name": "S2_drop_as_treated_ols", "answer": _breach_label(u_drop_s2)},
                {"name": "S2_over_wave_itt", "answer": _breach_label(u_s2_itt)},
                {"name": "S3_drop_stock_trend", "answer": _breach_label(u_drop_s3)},
                {"name": "S3_over_double_drag", "answer": _breach_label(u_s3_over)},
                {"name": "all_direct", "answer": _breach_label(u_direct)},
                {"name": "all_rigorous", "answer": _breach_label(u_rigorous)},
                {"name": "generous", "answer": _breach_label(u_generous)},
                {"name": "hedge", "answer": _breach_label(u_hedge)},
                {"name": "cutoff", "answer": _breach_label(u_cutoff)},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": _breach_label(u_rigorous)},
            "judgments": [
                {
                    "id": "S1",
                    "kind": "stump",
                    "step": "step1",
                    "name": "class_specific_adms_underreporting_deconvolved_from_scada_totals",
                    "precedent": ["L144"],
                    "dropped": {"answer": _breach_label(u_drop_s1), "results_moved": ["R2"]},
                    "alone": {"answer": _breach_label(core._utilization(lam_g, d_s2, cap_s3)), "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "kind": "stump",
                    "step": "step2",
                    "name": "two_sided_noncompliance_severity_selection_corrected_by_wave_iv",
                    "precedent": ["L143"],
                    "dropped": {"answer": _breach_label(u_drop_s2), "results_moved": ["R3"]},
                    "alone": {"answer": _breach_label(core._utilization(lam_s1, d_g, cap_s3)), "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "kind": "stump",
                    "step": "step3",
                    "name": "onboarding_lag1_mentoring_and_retirement_handover_capacity_drag",
                    "precedent": ["L146"],
                    "dropped": {"answer": _breach_label(u_drop_s3), "results_moved": ["R4"]},
                    "alone": {"answer": _breach_label(core._utilization(lam_s1, d_s2, cap_g)), "results_rescued": ["R4"]},
                },
            ],
        },
    }

    if write_outputs:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(figures, f, indent=2)
            f.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(effort, f, indent=2)
            f.write("\n")

    return figures, effort


if __name__ == "__main__":
    figs, eff = run_analysis(write_outputs=True)
    print(
        f"Analysis complete: {figs['first_breach_month']} | breaching={figs['breaching_months']} "
        f"| 343-flips={figs['routes_and_robustness']['full_battery_flips']} "
        f"| 630-ext-flips={figs['routes_and_robustness']['extended_battery_flips']} "
        f"| Jul={figs['monthly_schedule'][6]['capacity_load_pct']}% "
        f"Oct={figs['monthly_schedule'][9]['capacity_load_pct']}% "
        f"Nov={figs['monthly_schedule'][10]['capacity_load_pct']}% "
        f"Dec={figs['monthly_schedule'][11]['capacity_load_pct']}%"
    )
