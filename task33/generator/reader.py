#!/usr/bin/env python3
"""task33/generator/reader.py: Parse task33/target/ files strictly from disk into analysis arrays.

Reads ONLY the shipped pack under target_dir (never imports core.world() or latent ground truth).
Performs all Layer 1 conformance steps pinned in AURC_Recalibration_Governance_FY27.pdf §2.2:
  - early-2022 mW_cm2 spectral residuals x 10 -> W/m^2
  - mid-2024 SQLite cutover union: legacy_dome_checks (heater_power_kw x 1000) + v2_dome_checks (heater_power_w)
  - fixed Chilean Standard Time (UTC-04:00) + 4h -> UTC join on station_battery_reserve.tsv
  - early-2022 raw cavity thermopile mV / (active latest effective_date uv_per_wm2 / 1000) -> W/m^2
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def _read_ops_schedule(target_dir):
    path = os.path.join(target_dir, WD.TARGET_FILES["ops_schedule"])
    wb = openpyxl.load_workbook(path, data_only=True)

    # Station_Weights
    ws1 = wb["Station_Weights"]
    weights = {}
    tiers = {}
    elevations = {}
    for row in ws1.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        obs = str(row[0]).strip()
        elevations[obs] = int(row[2])
        tiers[obs] = str(row[3]).strip()
        weights[obs] = float(row[4])

    # Cycle_Miss_Curves
    ws2 = wb["Cycle_Miss_Curves"]
    m_up, m_down, q_cal = {}, {}, {}
    for row in ws2.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        k = int(row[0])
        q_cal[k] = str(row[1]).strip()
        m_up[k] = float(row[2])
        m_down[k] = float(row[3])

    # Spectral_Duty
    ws3 = wb["Spectral_Duty"]
    duty = {}
    for row in ws3.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        duty[str(row[0]).strip()] = float(row[2])

    # Heater_Upgrade_Plan
    ws4 = wb["Heater_Upgrade_Plan"]
    hist_mean_w, d_plan = {}, {}
    for row in ws4.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        obs = str(row[0]).strip()
        hist_mean_w[obs] = float(row[1])
        d_plan[obs] = float(row[2])

    # Cavity_Exposure_Schedule (planned_shutter_hr + Q01..Q12 exposure_qtr)
    ws5 = wb["Cavity_Exposure_Schedule"]
    max_q = max(core.QUARTERS)
    l_plan_map, k_sched_map = {}, {}
    for row in ws5.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        obs = str(row[0]).strip()
        l_plan_map[obs] = float(row[1])
        k_sched_map[obs] = [float(row[1 + k]) for k in range(1, max_q + 1)]

    wb.close()

    weights_arr = np.array([weights[o] for o in core.OBSERVATORIES], dtype=float)
    duty_arr = np.array([duty[o] for o in core.OBSERVATORIES], dtype=float)
    d_plan_arr = np.array([d_plan[o] for o in core.OBSERVATORIES], dtype=float)
    l_plan_arr = np.array([l_plan_map[o] for o in core.OBSERVATORIES], dtype=float)
    k_sched_arr = np.array([k_sched_map[o] for o in core.OBSERVATORIES], dtype=float)

    return {
        "weights": weights_arr,
        "tiers": tiers,
        "elevations": elevations,
        "m_up": m_up,
        "m_down": m_down,
        "q_cal": q_cal,
        "duty_2027": duty_arr,
        "hist_mean_w": hist_mean_w,
        "D_plan": d_plan_arr,
        "l_plan": l_plan_arr,
        "k_sched": k_sched_arr,
    }


def _read_spectral(target_dir, ops):
    csv_path = os.path.join(target_dir, WD.TARGET_FILES["spectral_resid"])
    slot_set = set()
    raw_rows = []
    n_mw = 0
    with open(csv_path, "r", encoding="utf-8") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            obs = row["observatory"].strip()
            ts = row["slot_utc"].strip()
            val = float(row["residual_val"])
            unit = row["unit"].strip()
            if unit == "mW_cm2":
                val *= 10.0
                n_mw += 1
            elif unit != "W_m2":
                raise ValueError(f"Unexpected spectral unit: {unit}")
            slot_set.add(ts)
            raw_rows.append((core.OBS_IDX[obs], ts, val))

    slots = sorted(slot_set)
    slot_to_idx = {ts: idx for idx, ts in enumerate(slots)}
    R_obs = np.full((core.N_OBS, len(slots)), np.nan, dtype=float)
    for obs_i, ts, val in raw_rows:
        R_obs[obs_i, slot_to_idx[ts]] = val
    assert not np.isnan(R_obs).any(), "Missing cells in spectral_irradiance_residuals_2022_2026.csv"

    ndjson_path = os.path.join(target_dir, WD.TARGET_FILES["spectral_alerts"])
    ep_map = {}
    n_alert_rows = 0
    with open(ndjson_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            n_alert_rows += 1
            ep_id = rec["episode_id"]
            obs_i = core.OBS_IDX[rec["observatory"]]
            onset_idx = slot_to_idx[rec["alert_onset_utc"]]
            dur_h = int(rec["episode_duration_h"])
            peak = float(rec["peak_residual_wm2"])
            sgn = 1 if rec["residual_polarity"] == "positive" else -1
            if ep_id not in ep_map:
                ep_map[ep_id] = {"ep_id": ep_id, "dur_h": dur_h, "alert_rows": []}
            else:
                assert ep_map[ep_id]["dur_h"] == dur_h, f"Episode duration mismatch on {ep_id}"
            ep_map[ep_id]["alert_rows"].append({
                "obs": obs_i,
                "alert_onset_h": onset_idx,
                "peak_wm2": peak,
                "peak_sign": sgn,
            })

    episodes = []
    for ep_id in sorted(ep_map.keys()):
        ep = ep_map[ep_id]
        ep["alert_rows"].sort(key=lambda r: (r["alert_onset_h"], r["obs"]))
        episodes.append(ep)

    return {
        "R_obs": R_obs,
        "episodes": episodes,
        "duty_2027": ops["duty_2027"].copy(),
        "n_mw_cm2": n_mw,
        "n_csv_rows": len(raw_rows),
        "n_alert_rows": n_alert_rows,
        "n_episodes": len(episodes),
        "slots": slots,
    }


def _read_dome_and_battery(target_dir, ops):
    # Parse station_battery_reserve.tsv (fixed CLT = UTC-04:00 -> +4h = UTC)
    tsv_path = os.path.join(target_dir, WD.TARGET_FILES["battery_tsv"])
    bat_map = {}
    with open(tsv_path, "r", encoding="utf-8") as fh:
        rdr = csv.DictReader(fh, delimiter="\t")
        for row in rdr:
            obs = row["observatory"].strip()
            clt_dt = dt.datetime.strptime(row["local_ts_clt"].strip(), "%Y-%m-%d %H:%M:%S")
            utc_str = (clt_dt + dt.timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
            key = (obs, utc_str)
            assert key not in bat_map, f"Duplicate battery key {key}"
            bat_map[key] = float(row["battery_reserve_idx"])

    db_path = os.path.join(target_dir, WD.TARGET_FILES["dome_db"])
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    leg = cur.execute(
        "SELECT observatory, check_utc, sky_cooling_idx, heater_power_kw * 1000.0, broadband_drift_wm2 "
        "FROM legacy_dome_checks"
    ).fetchall()
    v2 = cur.execute(
        "SELECT observatory, check_utc, sky_cooling_idx, heater_power_w, broadband_drift_wm2 "
        "FROM v2_dome_checks"
    ).fetchall()
    conn.close()

    combined = [(core.OBS_IDX[r[0]], r[1], r[0], float(r[2]), float(r[3]), float(r[4])) for r in (leg + v2)]
    combined.sort(key=lambda t: (t[0], t[1]))

    n = len(combined)
    obs_arr = np.zeros(n, dtype=int)
    X_amb = np.zeros(n, dtype=float)
    Z_bat = np.zeros(n, dtype=float)
    D = np.zeros(n, dtype=float)
    Y = np.zeros(n, dtype=float)

    for idx, (obs_i, ts_utc, obs_name, x_val, d_val, y_val) in enumerate(combined):
        key = (obs_name, ts_utc)
        assert key in bat_map, f"Missing battery reserve record for {key}"
        obs_arr[idx] = obs_i
        X_amb[idx] = x_val
        Z_bat[idx] = bat_map[key]
        D[idx] = d_val
        Y[idx] = y_val

    return {
        "obs": obs_arr,
        "X_amb": X_amb,
        "Z_bat": Z_bat,
        "D": D,
        "Y": Y,
        "D_plan": ops["D_plan"].copy(),
        "n_legacy": len(leg),
        "n_v2": len(v2),
        "n_battery": len(bat_map),
    }


def _read_cavity(target_dir, ops):
    certs_path = os.path.join(target_dir, WD.TARGET_FILES["cavity_certs"])
    with open(certs_path, "r", encoding="utf-8") as fh:
        certs = json.load(fh)
    active_uv = {}
    for entry in certs["cavity_instruments"]:
        obs = entry["observatory"]
        # Select latest effective_date strictly prior to 2022-01-01
        revs = [r for r in entry["calibration_revisions"] if r["effective_date"] < "2022-01-01"]
        latest = max(revs, key=lambda r: r["effective_date"])
        active_uv[obs] = float(latest["uv_per_wm2"])

    csv_path = os.path.join(target_dir, WD.TARGET_FILES["cavity_csv"])
    slot_set = set()
    raw_rows = []
    n_mv = 0
    with open(csv_path, "r", encoding="utf-8") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            obs = row["observatory"].strip()
            ts = row["block_utc"].strip()
            kv = float(row["window_exposure_qtr"])
            lv = float(row["shutter_open_hr"])
            mv = float(row["guard_heater_mw"])
            yv = float(row["cavity_drift_val"])
            unit = row["unit"].strip()
            if unit == "mV":
                yv = yv / (active_uv[obs] / 1000.0)
                n_mv += 1
            elif unit != "W_m2":
                raise ValueError(f"Unexpected cavity unit: {unit}")
            slot_set.add(ts)
            raw_rows.append((core.OBS_IDX[obs], ts, kv, lv, mv, yv))

    slots = sorted(slot_set)
    slot_to_idx = {ts: idx for idx, ts in enumerate(slots)}
    n_blocks = len(slots)
    K = np.full((core.N_OBS, n_blocks), np.nan, dtype=float)
    L = np.full((core.N_OBS, n_blocks), np.nan, dtype=float)
    M = np.full((core.N_OBS, n_blocks), np.nan, dtype=float)
    Y = np.full((core.N_OBS, n_blocks), np.nan, dtype=float)
    for obs_i, ts, kv, lv, mv, yv in raw_rows:
        t = slot_to_idx[ts]
        K[obs_i, t] = kv
        L[obs_i, t] = lv
        M[obs_i, t] = mv
        Y[obs_i, t] = yv
    for name, arr in (("K", K), ("L", L), ("M", M), ("Y", Y)):
        assert not np.isnan(arr).any(), f"Missing {name} cells in cavity_thermal_balance_2022_2026.csv"

    return {
        "K": K,
        "L": L,
        "M": M,
        "Y": Y,
        "k_sched": ops["k_sched"].copy(),
        "l_plan": ops["l_plan"].copy(),
        "active_uv": active_uv,
        "n_mv": n_mv,
        "n_csv_rows": len(raw_rows),
        "slots": slots,
    }


def read_pack(target_dir=None):
    target_dir = os.path.abspath(target_dir) if target_dir else WD.TARGET_DIR
    ops = _read_ops_schedule(target_dir)
    s1 = _read_spectral(target_dir, ops)
    s2 = _read_dome_and_battery(target_dir, ops)
    s3 = _read_cavity(target_dir, ops)
    return {
        "ops": ops,
        "s1": s1,
        "s2": s2,
        "s3": s3,
    }


if __name__ == "__main__":
    pack = read_pack()
    print(
        f"Read pack cleanly: s1={pack['s1']['R_obs'].shape} ({pack['s1']['n_episodes']} eps, "
        f"{pack['s1']['n_alert_rows']} alerts), s2={len(pack['s2']['Y'])} checks "
        f"({pack['s2']['n_legacy']} legacy + {pack['s2']['n_v2']} v2), "
        f"s3={pack['s3']['Y'].shape} ({pack['s3']['n_mv']} mV rows)"
    )
