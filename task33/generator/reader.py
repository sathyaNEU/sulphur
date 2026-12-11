#!/usr/bin/env python3
"""task33/generator/reader.py: Conforming data ingestion layer reading ONLY task33/target/.

Performs all Layer-1 archive conformance strictly from the shipped files:
  - Maps pre-2024 legacy cantonal station aliases via station_code_crosswalk.csv
  - Normalizes mixed Swiss DD.MM.YYYY and ISO YYYY-MM-DD dates and timestamps
  - Deduplicates exact SCADA batch retransmissions on natural operational keys
  - Reads APPROVED_2027 tabs from the three 2027 permit workbooks (ignoring DRAFT_2026)
  - Never reads core.world() and never reads the two unlabelled distractor CSVs.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

F = WD.FILES
STATIONS = WD.STATIONS
ST_IDX = {st: i for i, st in enumerate(STATIONS)}
HOURS_6H = {0: 0, 6: 1, 12: 2, 18: 3}
HOURS_4H = {0: 0, 4: 1, 8: 2, 12: 3, 16: 4, 20: 5}


def parse_date(s):
    s = s.strip()
    if len(s) == 10 and s[2] == "." and s[5] == ".":
        d, m, y = s.split(".")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s[:10])


def parse_ts(s):
    s = s.strip()
    parts = s.split(" ")
    d = parse_date(parts[0])
    hm = parts[1].split(":")
    return d, int(hm[0])


def _read_sheet_dicts(xlsx_path, sheet_name):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb[sheet_name]
    hdr = [c.value for c in ws[1]]
    out = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and any(v is not None for v in row):
            out.append(dict(zip(hdr, row)))
    return out


def read_pack(target_dir=WD.TARGET_DIR):
    """Read and conform every modeling series strictly from target_dir."""
    # 1. Crosswalk
    xwalk = {}
    station_info = {}
    with open(os.path.join(target_dir, F["crosswalk_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            st = r["station_id"].strip()
            leg = r["legacy_cantonal_code"].strip()
            xwalk[st] = st
            xwalk[leg] = st
            station_info[st] = r

    # 2. Stream 1: daily hydrology, turbidity, flushing log, APPROVED_2027 flushing plan
    hydro_raw_n = 0
    hydro_map = {}
    with open(os.path.join(target_dir, F["hydrology_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hydro_raw_n += 1
            st = xwalk[r["station_code"].strip()]
            d = parse_date(r["obs_date"])
            hydro_map[(st, d)] = float(r["discharge_m3s"])

    hist_dates = sorted({d for (_, d) in hydro_map})
    date_to_idx = {d: idx for idx, d in enumerate(hist_dates)}
    n_st = len(STATIONS)
    n_days = len(hist_dates)

    Q = np.zeros((n_st, n_days), dtype=float)
    for (st, d), qv in hydro_map.items():
        Q[ST_IDX[st], date_to_idx[d]] = qv

    turb_raw_n = 0
    turb_map = {}
    with open(os.path.join(target_dir, F["turbidity_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            turb_raw_n += 1
            st = xwalk[r["station_code"].strip()]
            d = parse_date(r["obs_date"])
            turb_map[(st, d)] = float(r["turbidity_exc_hours"])
    exc_hrs = np.zeros((n_st, n_days), dtype=float)
    for (st, d), ev in turb_map.items():
        exc_hrs[ST_IDX[st], date_to_idx[d]] = ev

    fl_raw_n = 0
    fl_seen = {}
    with open(os.path.join(target_dir, F["flushing_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            fl_raw_n += 1
            st = xwalk[r["station_code"].strip()]
            res_id = r["reservoir_id"].strip()
            d0 = parse_date(r["start_date"])
            d1 = parse_date(r["end_date"])
            key = (st, res_id, d0)
            if key in fl_seen:
                continue
            fl_seen[key] = {
                "station_idx": ST_IDX[st],
                "station": st,
                "reservoir_id": res_id,
                "year": d0.year,
                "start_day": date_to_idx[d0],
                "dur": (d1 - d0).days + 1,
                "mass": float(r["sediment_mass_tonnes"]),
                "q_flush": float(r["flush_outflow_m3s"]),
            }
    flushes = sorted(fl_seen.values(), key=lambda x: (x["station_idx"], x["start_day"]))
    in_flush = np.zeros((n_st, n_days), dtype=bool)
    for fl in flushes:
        in_flush[fl["station_idx"], fl["start_day"]:fl["start_day"] + fl["dur"]] = True
    Q_med = np.array([float(np.median(Q[i, ~in_flush[i]])) for i in range(n_st)])

    flush_plan_path = os.path.join(target_dir, F["flush_plan_xlsx"])
    plan_2027 = {st: [] for st in STATIONS}
    for rec in _read_sheet_dicts(flush_plan_path, "APPROVED_2027"):
        st = rec["station_id"].strip()
        sd = parse_date(str(rec["start_date"]))
        doy0 = (sd - dt.date(2027, 1, 1)).days
        plan_2027[st].append((
            doy0, int(rec["duration_days"]),
            float(rec["planned_sediment_tonnes"]), float(rec["permitted_outflow_m3s"]),
        ))
    for st in STATIONS:
        plan_2027[st].sort(key=lambda x: x[0])

    # 3. Stream 2: sub-sonde weights, 6h nitrate, refresh events, IC lab splits, APPROVED_2027 N-load
    weights = np.zeros((n_st, 6), dtype=float)
    sonde_ratio = np.zeros((n_st, 6), dtype=float)
    with open(os.path.join(target_dir, F["weights_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            i = ST_IDX[r["station_id"].strip()]
            k = int(r["sonde_id"].strip()[1:]) - 1
            weights[i, k] = float(r["flow_weight"])
            sonde_ratio[i, k] = float(r["relative_conc_ratio"])

    n_blk = n_days * 4
    no3_raw_n = 0
    no3_map = {}
    with open(os.path.join(target_dir, F["nitrate_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            no3_raw_n += 1
            st = xwalk[r["station_code"].strip()]
            d, hr = parse_ts(r["block_timestamp"])
            tb = date_to_idx[d] * 4 + HOURS_6H[hr]
            no3_map[(st, tb)] = float(r["composite_no3_mg_l"])
    X_served = np.zeros((n_st, n_blk), dtype=float)
    for (st, tb), xv in no3_map.items():
        X_served[ST_IDX[st], tb] = xv

    ref_raw_n = 0
    ev_by_sonde = {(i, k): {} for i in range(n_st) for k in range(6)}
    with open(os.path.join(target_dir, F["refresh_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ref_raw_n += 1
            i = ST_IDX[xwalk[r["station_code"].strip()]]
            k = int(r["sonde_id"].strip()[1:]) - 1
            d, hr = parse_ts(r["event_timestamp"])
            tb = date_to_idx[d] * 4 + HOURS_6H[hr]
            ev_by_sonde[(i, k)][tb] = r["event_status"].strip()

    # Replay 48-hour (8 six-hour blocks) SCADA cache TTL per sub-sonde
    fail_tick = np.zeros((n_st, 6, n_blk), dtype=bool)
    refresh_ok = np.ones((n_st, 6, n_blk), dtype=bool)
    ref_unique_n = 0
    for (i, k), ev_map in ev_by_sonde.items():
        ref_unique_n += len(ev_map)
        stale_age = 0
        is_stale = False
        for tb in range(n_blk):
            ev = ev_map.get(tb)
            if ev == "REFRESH_FAIL":
                fail_tick[i, k, tb] = True
                is_stale = True
                stale_age = 1
            elif ev == "REFRESH_OK":
                is_stale = False
                stale_age = 0
            elif is_stale:
                stale_age += 1
                if stale_age > 8:  # 48h TTL hard ceiling
                    is_stale = False
                    stale_age = 0
            refresh_ok[i, k, tb] = not is_stale

    lab_splits = []
    with open(os.path.join(target_dir, F["lab_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            i = ST_IDX[xwalk[r["station_code"].strip()]]
            d, hr = parse_ts(r["sample_timestamp"])
            tb = date_to_idx[d] * 4 + HOURS_6H[hr]
            lab_splits.append((i, tb, float(r["lab_no3_n_mg_l"])))
    lab_splits.sort(key=lambda x: (x[0], x[1]))

    load_2027 = np.zeros(n_st, dtype=float)
    for rec in _read_sheet_dicts(os.path.join(target_dir, F["nitrate_plan_xlsx"]), "APPROVED_2027"):
        load_2027[ST_IDX[rec["station_id"].strip()]] = float(rec["n_load_index_2027"])

    # 4. Stream 3: powerhouse register, winter daily conductivity, 4h powerhouse dispatch, APPROVED_2027 peaking
    ph_head = np.zeros((n_st, 2), dtype=float)
    ph_eta = np.zeros((n_st, 2), dtype=float)
    ph_slot = {}
    with open(os.path.join(target_dir, F["powerhouse_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            st = r["station_id"].strip()
            ph_id = r["powerhouse_id"].strip()
            p_idx = 0 if ph_id.endswith("-PH1") else 1
            ph_head[ST_IDX[st], p_idx] = float(r["rated_head_m"])
            ph_eta[ST_IDX[st], p_idx] = float(r["rated_efficiency"])
            ph_slot[ph_id] = (ST_IDX[st], p_idx)

    cond_raw_n = 0
    cond_map = {}
    with open(os.path.join(target_dir, F["cond_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cond_raw_n += 1
            st = xwalk[r["station_code"].strip()]
            d = parse_date(r["obs_date"])
            cond_map[(st, d)] = (
                float(r["q_daily_mean_m3s"]),
                float(r["road_salt_load_kg"]),
                float(r["cond_daily_mean_us_cm"]),
                float(r["cond_exc_hours"]),
            )
    winter_dates = sorted({d for (_, d) in cond_map})
    w_to_idx = {d: idx for idx, d in enumerate(winter_dates)}
    n_w = len(winter_dates)
    winter_is_wkdy = np.array([d.weekday() < 5 for d in winter_dates], dtype=bool)

    Q_daily_mean = np.zeros((n_st, n_w), dtype=float)
    salt_kg = np.zeros((n_st, n_w), dtype=float)
    cond_daily_mean = np.zeros((n_st, n_w), dtype=float)
    cond_exc_hrs = np.zeros((n_st, n_w), dtype=float)
    for (st, d), (qm, sk, cm, ce) in cond_map.items():
        i, j = ST_IDX[st], w_to_idx[d]
        Q_daily_mean[i, j] = qm
        salt_kg[i, j] = sk
        cond_daily_mean[i, j] = cm
        cond_exc_hrs[i, j] = ce

    disp_raw_n = 0
    disp_seen = set()
    gen_mw = np.zeros((n_st, 2, n_w, 6), dtype=float)
    with open(os.path.join(target_dir, F["dispatch_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            disp_raw_n += 1
            i, p_idx = ph_slot[r["powerhouse_id"].strip()]
            d, hr = parse_ts(r["block_start_ts"])
            j = w_to_idx[d]
            b = HOURS_4H[hr]
            disp_seen.add((i, p_idx, j, b))
            gen_mw[i, p_idx, j, b] = float(r["gen_mw"])

    sunk_2027 = np.zeros(n_st, dtype=float)
    nsunk_2027 = np.zeros(n_st, dtype=int)
    wknd_sunk_2027 = 0.88
    wknd_nsunk_2027 = 2
    for rec in _read_sheet_dicts(os.path.join(target_dir, F["peaking_plan_xlsx"]), "APPROVED_2027"):
        i = ST_IDX[rec["station_id"].strip()]
        sunk_2027[i] = float(rec["weekday_sunk_flow_ratio"])
        nsunk_2027[i] = int(rec["weekday_sunk_blocks_4h"])
        wknd_sunk_2027 = float(rec["weekend_sunk_flow_ratio"])
        wknd_nsunk_2027 = int(rec["weekend_sunk_blocks_4h"])

    controls = {
        "turbidity_unique_rows": len(turb_map),
        "hydrology_unique_rows": len(hydro_map),
        "flushing_unique_campaigns": len(flushes),
        "nitrate_unique_rows": len(no3_map),
        "refresh_unique_events": ref_unique_n,
        "lab_splits_rows": len(lab_splits),
        "cond_unique_rows": len(cond_map),
        "dispatch_unique_rows": len(disp_seen),
        "approved_2027_campaigns": sum(len(v) for v in plan_2027.values()),
    }
    raw_counts = {
        "turbidity_raw_rows": turb_raw_n,
        "hydrology_raw_rows": hydro_raw_n,
        "flushing_raw_rows": fl_raw_n,
        "nitrate_raw_rows": no3_raw_n,
        "refresh_raw_rows": ref_raw_n,
        "cond_raw_rows": cond_raw_n,
        "dispatch_raw_rows": disp_raw_n,
    }

    return {
        "stations": list(STATIONS),
        "station_info": station_info,
        "hist_dates": hist_dates,
        "winter_dates": winter_dates,
        "winter_is_wkdy": winter_is_wkdy,
        "controls": controls,
        "raw_counts": raw_counts,
        "s1": {
            "Q": Q,
            "Q_med": Q_med,
            "exc_hrs": exc_hrs,
            "flushes": flushes,
            "in_flush": in_flush,
            "plan_2027": plan_2027,
        },
        "s2": {
            "weights": weights,
            "sonde_ratio": sonde_ratio,
            "X_served": X_served,
            "fail_tick": fail_tick,
            "refresh_ok": refresh_ok,
            "lab_splits": lab_splits,
            "load_2027": load_2027,
        },
        "s3": {
            "ph_head": ph_head,
            "ph_eta": ph_eta,
            "Q_daily_mean": Q_daily_mean,
            "salt_kg": salt_kg,
            "cond_daily_mean": cond_daily_mean,
            "cond_exc_hrs": cond_exc_hrs,
            "gen_mw": gen_mw,
            "sunk_2027": sunk_2027,
            "nsunk_2027": nsunk_2027,
            "wknd_sunk_2027": wknd_sunk_2027,
            "wknd_nsunk_2027": wknd_nsunk_2027,
        },
    }
