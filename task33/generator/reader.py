#!/usr/bin/env python3
"""task33/generator/reader.py: Parse the shipped multi-format pack under task33/target/ back into exact core arrays.

Proves complete round-trip fidelity from SQLite, XLSX, CSV, NDJSON, TSV, and JSON files
without reading any generator-internal state.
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


def _parse_utc(ts_str):
    s = ts_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    return dt.datetime.fromisoformat(s).astimezone(dt.timezone.utc)


def read_pack(target_dir=None):
    """Read all 10 data/schedule files from target_dir and return a dict compatible with core.py estimators."""
    tdir = os.path.abspath(target_dir) if target_dir else WD.TARGET_DIR

    # ------------------------------------------------------------------
    # 1. Read radiometry_ops_schedule_FY27.xlsx
    # ------------------------------------------------------------------
    ops_path = os.path.join(tdir, WD.TARGET_FILES["ops_schedule"])
    wb = openpyxl.load_workbook(ops_path, data_only=True)

    ws_miss = wb["Detector_Miss_Curves"]
    miss_encl, miss_up, miss_down = {}, {}, {}
    for row in ws_miss.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        tau = int(row[0])
        miss_encl[tau] = float(row[1])
        miss_up[tau] = float(row[2])
        miss_down[tau] = float(row[3])

    ws_roster = wb["Enclosure_Roster"]
    roster_rows = [row for row in ws_roster.iter_rows(min_row=2, values_only=True) if row[0] is not None]

    ws_duty = wb["Spectral_Duty"]
    duty_2027 = np.zeros(core.N_OBS)
    tiers = {}
    for row in ws_duty.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        obs = str(row[0]).strip()
        oi = core.OBS_IDX[obs]
        tiers[obs] = str(row[1]).strip()
        duty_2027[oi] = float(row[2])

    ws_bus = wb["Power_Bus_Plan"]
    vbus_shift_by_obs = np.zeros(core.N_OBS)
    checks_fy27 = None
    for row in ws_bus.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        obs = str(row[0]).strip()
        oi = core.OBS_IDX[obs]
        vbus_shift_by_obs[oi] = float(row[3])
        checks_fy27 = int(row[4])
    wb.close()

    # ------------------------------------------------------------------
    # 2. Read enclosure_qc_archive.db (Step 1)
    # ------------------------------------------------------------------
    db_path = os.path.join(tdir, WD.TARGET_FILES["enclosure_db"])
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    reg = cur.execute(
        "SELECT enclosure_id, observatory, installed_date FROM enclosure_registry ORDER BY enclosure_id"
    ).fetchall()
    enc_ids = [r[0] for r in reg]
    enc_id_to_idx = {eid: idx for idx, eid in enumerate(enc_ids)}
    enc_obs = np.array([core.OBS_IDX[r[1]] for r in reg], dtype=int)
    n_enc = len(enc_ids)

    # Unify scada_barometry_legacy (convert hPa -> kPa) and scada_barometry_v2
    leg = cur.execute(
        "SELECT sample_week, enclosure_id, manifold_abs_p, ambient_p, p_unit FROM scada_barometry_legacy"
    ).fetchall()
    v2 = cur.execute(
        "SELECT week_commencing, enclosure_id, supply_pressure_val, station_baro_val, unit_code FROM scada_barometry_v2"
    ).fetchall()

    weeks_set = sorted({r[0] for r in leg} | {r[0] for r in v2})
    wk_to_idx = {w: idx for idx, w in enumerate(weeks_set)}
    n_weeks = len(weeks_set)
    supply_wk = np.full((n_enc, n_weeks), np.nan)
    baro_wk = np.full((n_enc, n_weeks), np.nan)

    for w_str, eid, sup, baro, unit in leg:
        scale = 0.1 if unit.strip() == "hPa" else 1.0
        ei, wi = enc_id_to_idx[eid], wk_to_idx[w_str]
        supply_wk[ei, wi] = float(sup) * scale
        baro_wk[ei, wi] = float(baro) * scale
    for w_str, eid, sup, baro, unit in v2:
        scale = 0.1 if unit.strip() == "hPa" else 1.0
        ei, wi = enc_id_to_idx[eid], wk_to_idx[w_str]
        supply_wk[ei, wi] = float(sup) * scale
        baro_wk[ei, wi] = float(baro) * scale

    assert not np.isnan(supply_wk).any(), "Missing supply_wk values after SQLite union"
    assert not np.isnan(baro_wk).any(), "Missing baro_wk values after SQLite union"

    drift_recs = cur.execute(
        """SELECT quarter_label, enclosure_id, observatory, ambient_temp_c, dust_soiling_index,
                  enclosure_age_yr, purge_shift_pct, thermal_drift_h
           FROM enclosure_drift_quarterly
           ORDER BY record_id"""
    ).fetchall()
    conn.close()

    q_labels = sorted({r[0] for r in drift_recs})
    q_to_idx = {ql: idx for idx, ql in enumerate(q_labels)}
    n_dr = len(drift_recs)
    rows_obs = np.zeros(n_dr, dtype=int)
    rows_enc = np.zeros(n_dr, dtype=int)
    rows_q = np.zeros(n_dr, dtype=int)
    rows_T = np.zeros(n_dr)
    rows_D = np.zeros(n_dr)
    rows_age = np.zeros(n_dr)
    rows_du = np.zeros(n_dr)
    drift_h = np.zeros(n_dr)

    for idx, (ql, eid, obs, t_c, d_aod, age, du, dr_h) in enumerate(drift_recs):
        rows_q[idx] = q_to_idx[ql]
        rows_enc[idx] = enc_id_to_idx[eid]
        rows_obs[idx] = core.OBS_IDX[obs]
        rows_T[idx] = float(t_c)
        rows_D[idx] = float(d_aod)
        rows_age[idx] = float(age)
        rows_du[idx] = float(du)
        drift_h[idx] = float(dr_h)

    # 5-year quarterly climatology directly from enclosure_drift_quarterly
    T_clim_2027 = np.zeros((core.N_OBS, 4))
    D_clim_2027 = np.zeros((core.N_OBS, 4))
    for i in range(core.N_OBS):
        for q4 in range(4):
            sel = (rows_obs == i) & ((rows_q % 4) == q4)
            T_clim_2027[i, q4] = float(np.mean(rows_T[sel]))
            D_clim_2027[i, q4] = float(np.mean(rows_D[sel]))

    manifest_enc = np.array([enc_id_to_idx[str(r[0]).strip()] for r in roster_rows], dtype=int)
    manifest_obs = np.array([core.OBS_IDX[str(r[1]).strip()] for r in roster_rows], dtype=int)
    manifest_age27 = np.array([float(r[2]) for r in roster_rows], dtype=float)
    manifest_du = np.array([float(r[3]) for r in roster_rows], dtype=float)

    s1 = {
        "enc_obs": enc_obs,
        "baro_wk": baro_wk,
        "supply_wk": supply_wk,
        "rows_obs": rows_obs,
        "rows_enc": rows_enc,
        "rows_q": rows_q,
        "rows_T": rows_T,
        "rows_D": rows_D,
        "rows_age": rows_age,
        "rows_du": rows_du,
        "drift_h": drift_h,
        "T_clim_2027": T_clim_2027,
        "D_clim_2027": D_clim_2027,
        "manifest_enc": manifest_enc,
        "manifest_obs": manifest_obs,
        "manifest_du": manifest_du,
        "manifest_age27": manifest_age27,
        "n_baro_legacy": len(leg),
        "n_baro_v2": len(v2),
    }

    # ------------------------------------------------------------------
    # 3. Read spectral_irradiance_residuals_2022_2026.csv + spectral_alerts_2022_2026.ndjson (Step 2)
    # ------------------------------------------------------------------
    spec_csv = os.path.join(tdir, WD.TARGET_FILES["spectral_resid"])
    ts_list = []
    ts_to_idx = {}
    spec_rows_raw = []
    mw_converted = 0
    with open(spec_csv, "r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            ts = row["timestamp_utc"].strip()
            if ts not in ts_to_idx:
                ts_to_idx[ts] = len(ts_list)
                ts_list.append(ts)
            val = float(row["residual_val"])
            unit = row["unit"].strip()
            if unit == "mW_cm2":
                val *= 10.0
                mw_converted += 1
            spec_rows_raw.append((core.OBS_IDX[row["observatory"].strip()], ts_to_idx[ts], val))

    R_obs = np.full((core.N_OBS, len(ts_list)), np.nan)
    for oi, ti, val in spec_rows_raw:
        R_obs[oi, ti] = val
    assert not np.isnan(R_obs).any(), "Missing R_obs values"

    alerts_path = os.path.join(tdir, WD.TARGET_FILES["spectral_alerts"])
    ep_map = {}
    n_alert_rows = 0
    with open(alerts_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            n_alert_rows += 1
            rec = json.loads(line)
            eid = rec["episode_id"]
            if eid not in ep_map:
                ep_map[eid] = {"ep_id": eid, "dur_h": int(rec["episode_duration_h"]), "alert_rows": []}
            ep_map[eid]["alert_rows"].append({
                "obs": core.OBS_IDX[rec["observatory"]],
                "alert_onset_h": ts_to_idx[rec["alert_onset_utc"]],
                "peak_wm2": float(rec["peak_residual_wm2"]),
                "peak_sign": 1 if rec["peak_sign"] == "positive" else -1,
            })
    episodes = [ep_map[k] for k in sorted(ep_map.keys())]

    s2 = {
        "R_obs": R_obs,
        "episodes": episodes,
        "duty_2027": duty_2027,
        "n_residual_rows": len(spec_rows_raw),
        "n_mw_converted": mw_converted,
        "n_alert_rows": n_alert_rows,
    }

    # ------------------------------------------------------------------
    # 4. Read pyranometer_acceptance_certs.json, station_dc_power_bus.tsv, pyranometer_watchdog_hourly_2022_2026.csv (Step 3)
    # ------------------------------------------------------------------
    cert_path = os.path.join(tdir, WD.TARGET_FILES["pyr_certs"])
    cert_doc = json.load(open(cert_path, encoding="utf-8"))
    instruments = sorted(cert_doc["instruments"], key=lambda x: x["pyranometer_serial"])
    pyr_serials = [inst["pyranometer_serial"] for inst in instruments]
    pyr_id_to_idx = {ser: idx for idx, ser in enumerate(pyr_serials)}
    pyr_obs = np.array([core.OBS_IDX[inst["observatory"]] for inst in instruments], dtype=int)
    pyr_vhold = np.zeros(len(instruments))
    for u, inst in enumerate(instruments):
        latest = max(inst["cert_revisions"], key=lambda r: r["effective_date"])
        pyr_vhold[u] = float(latest["fan_hold_v"])

    tsv_path = os.path.join(tdir, WD.TARGET_FILES["dc_bus_tsv"])
    bus_lookup = {}
    slot_dt_set = set()
    n_bus_rows = 0
    with open(tsv_path, "r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        for row in rd:
            n_bus_rows += 1
            utc_dt = _parse_utc(row["local_clt_time"])
            utc_key = utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            slot_dt_set.add(utc_key)
            oi = core.OBS_IDX[row["observatory"].strip()]
            bus_lookup[(oi, utc_key)] = float(row["bus_voltage_v"])

    slots_sorted = sorted(slot_dt_set)
    slot_to_idx = {s: idx for idx, s in enumerate(slots_sorted)}
    n_slots = len(slots_sorted)
    vbus_station_logged = np.full((core.N_OBS, n_slots), np.nan)
    for (oi, utc_key), vb in bus_lookup.items():
        vbus_station_logged[oi, slot_to_idx[utc_key]] = vb
    assert not np.isnan(vbus_station_logged).any(), "Missing DC bus voltage values"

    pyr_csv = os.path.join(tdir, WD.TARGET_FILES["pyr_watchdog"])
    n_pyr = len(pyr_serials)
    ghi_station = np.full((core.N_OBS, n_slots), np.nan)
    temp_station = np.full((core.N_OBS, n_slots), np.nan)
    resid_grid = np.full((n_pyr, n_slots), np.nan)
    n_pyr_rows = 0
    with open(pyr_csv, "r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            n_pyr_rows += 1
            u = pyr_id_to_idx[row["pyranometer_serial"].strip()]
            oi = core.OBS_IDX[row["observatory"].strip()]
            si = slot_to_idx[row["slot_utc"].strip()]
            ghi_station[oi, si] = float(row["ghi_wm2"])
            temp_station[oi, si] = float(row["ambient_deg_c"])
            resid_grid[u, si] = float(row["qc_residual_wm2"])
    assert not np.isnan(resid_grid).any(), "Missing pyranometer watchdog residuals"

    rows_pyr = np.repeat(np.arange(n_pyr), n_slots)
    rows_obs = pyr_obs[rows_pyr]
    rows_slot = np.tile(np.arange(n_slots), n_pyr)
    rows_vbus_log = vbus_station_logged[rows_obs, rows_slot]
    rows_ghi = ghi_station[rows_obs, rows_slot]
    rows_temp = temp_station[rows_obs, rows_slot]
    resid = resid_grid.reshape(-1)

    s3 = {
        "pyr_obs": pyr_obs,
        "pyr_vhold": pyr_vhold,
        "vbus_station_logged": vbus_station_logged,
        "ghi_station": ghi_station,
        "temp_station": temp_station,
        "rows_pyr": rows_pyr,
        "rows_obs": rows_obs,
        "rows_slot": rows_slot,
        "rows_vbus_log": rows_vbus_log,
        "rows_ghi": rows_ghi,
        "rows_temp": rows_temp,
        "resid": resid,
        "vbus_shift_by_obs": vbus_shift_by_obs,
        "checks_fy27": checks_fy27,
        "n_pyr_rows": n_pyr_rows,
        "n_bus_rows": n_bus_rows,
        "n_cert_units": n_pyr,
    }

    conformed_total_rows = (
        len(leg) + len(v2) + n_dr + len(spec_rows_raw) + n_alert_rows + n_pyr_rows + n_bus_rows
    )

    return {
        "s1": s1,
        "s2": s2,
        "s3": s3,
        "miss_encl": miss_encl,
        "miss_up": miss_up,
        "miss_down": miss_down,
        "tiers": tiers,
        "conformed_total_rows": conformed_total_rows,
    }


if __name__ == "__main__":
    P = read_pack()
    print("Read pack cleanly. Conformed telemetry rows:", P["conformed_total_rows"])
