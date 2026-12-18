#!/usr/bin/env python3
"""task33/generator/pack.py: Cut the 10 non-PDF multi-format input files under task33/target/ for Architecture 10.

Generates strictly from frozen core.py (SEED = 3309):
  1. radiometry_ops_schedule_FY27.xlsx (5-sheet operational schedule via postprocess.normalize_ooxml)
  2. spectral_irradiance_residuals_2022_2026.csv (65,700 hourly clear-sky rows, early-2022 mW_cm2 block)
  3. spectral_alerts_2022_2026.ndjson (chronologically ordered >= 15.0 W/m^2 spectral alert stream)
  4. pyranometer_dome_calibration.db (SQLite mid-2024 schema cutover: legacy_dome_checks kW + v2_dome_checks W)
  5. station_battery_reserve.tsv (12,000-row fixed UTC-04:00 solar-battery reserve SCADA log)
  6. cavity_thermal_balance_2022_2026.csv (43,800 contiguous 3-hour sunlit daytime blocks, early-2022 mV block)
  7. cavity_calibration_certs.json (nested multi-revision cavity thermopile calibration certificates)
  8. scada_logger_audit_2022_2026.log (plain-text commissioning, hardware protocol SF5/SF8, and SCADA cutover log)
  9. observatory_barometric_precip_2022_2026.csv (unlabelled distractor #1: daily pressure & precip)
 10. domes_uv_transmittance_coupons.tsv (unlabelled distractor #2: quarterly UV transmittance coupons)
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


def _style_ops_sheet(ws, col_widths, num_fmts=None):
    num_fmts = num_fmts or {}
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    alt_fill = PatternFill("solid", fgColor="F8FAFC")
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for c_idx in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=c_idx)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"

    for r_idx in range(2, ws.max_row + 1):
        for c_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=r_idx, column=c_idx)
            cell.font = body_font
            cell.border = border
            if r_idx % 2 == 1:
                cell.fill = alt_fill
            if c_idx in num_fmts:
                cell.number_format = num_fmts[c_idx]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    for c_idx, width in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(c_idx)].width = width


def _write_ops_schedule_xlsx(out_dir, W):
    path = os.path.join(out_dir, WD.TARGET_FILES["ops_schedule"])
    wb = openpyxl.Workbook()

    # Tab 1: Station_Weights
    ws1 = wb.active
    ws1.title = "Station_Weights"
    ws1.append(["observatory", "region", "elevation_m", "spectral_tier", "solar_capacity_weight"])
    for i, obs in enumerate(core.OBSERVATORIES):
        m = WD.STATION_META[obs]
        ws1.append([obs, m["region"], int(m["elevation_m"]), m["tier"], float(core.STATION_WEIGHTS[i])])
    _style_ops_sheet(ws1, [18, 16, 14, 15, 22], {3: "#,##0", 5: "0.00"})

    # Tab 2: Cycle_Miss_Curves (k = 1..12)
    ws2 = wb.create_sheet("Cycle_Miss_Curves")
    ws2.append(["cycle_quarter", "calendar_quarter", "m_up", "m_down"])
    q_labels_all = {1: "2027-Q3"}
    q_labels_all.update(core.QUARTER_LABELS)
    for k in range(1, max(core.QUARTERS) + 1):
        ws2.append([int(k), q_labels_all[k], float(core.M_UP_K[k]), float(core.M_DOWN_K[k])])
    _style_ops_sheet(ws2, [15, 18, 12, 12], {1: "0", 3: "0.000", 4: "0.000"})

    # Tab 3: Spectral_Duty
    ws3 = wb.create_sheet("Spectral_Duty")
    ws3.append(["observatory", "spectral_tier", "fy27_duty_ratio"])
    for i, obs in enumerate(core.OBSERVATORIES):
        ws3.append([obs, WD.STATION_META[obs]["tier"], float(core.S1_DUTY_2027[i])])
    _style_ops_sheet(ws3, [18, 15, 18], {3: "0.00"})

    # Tab 4: Heater_Upgrade_Plan (historical_mean_duty_w computed from actual 2022-2026 archive!)
    ws4 = wb.create_sheet("Heater_Upgrade_Plan")
    ws4.append(["observatory", "historical_mean_duty_w", "planned_duty_w", "program_note"])
    obs_arr = W["s2"]["obs"]
    d_arr = W["s2"]["D"]
    for i, obs in enumerate(core.OBSERVATORIES):
        hist_mean = round(float(np.mean(d_arr[obs_arr == i])), 2)
        ws4.append([
            obs,
            hist_mean,
            float(core.S2_D_PLAN_2027[i]),
            WD.STATION_META[obs]["heater_program"],
        ])
    _style_ops_sheet(ws4, [18, 22, 16, 46], {2: "0.00", 3: "0.0"})

    # Tab 5: Cavity_Exposure_Schedule (planned BSRN shutter load L_plan_s + 6x12 cumulative window exposure K_s(k))
    ws5 = wb.create_sheet("Cavity_Exposure_Schedule")
    max_q = max(core.QUARTERS)
    ws5.append(["observatory", "planned_shutter_hr"] + [f"Q{k:02d}_exposure_qtr" for k in range(1, max_q + 1)])
    for i, obs in enumerate(core.OBSERVATORIES):
        row = [obs, round(float(core.S3_L_PLAN_2027[i]), 2)] + [
            round(float(core.s3_k_exposure_quarter(i, k)), 4) for k in range(1, max_q + 1)
        ]
        ws5.append(row)
    exp_fmts = {2: "0.00"}
    exp_fmts.update({c: "0.0000" for c in range(3, max_q + 3)})
    _style_ops_sheet(ws5, [18, 18] + [16] * max_q, exp_fmts)

    wb.save(path)
    created, modified = WD.CONTAINER_STAMPS["ops_schedule"]
    postprocess.normalize_ooxml(
        path,
        creator=WD.PERSONAS["ops_planner"],
        last_by=WD.PERSONAS["ops_planner"],
        created=created,
        modified=modified,
        excel=True,
        company=WD.ORG_NAME,
    )
    return path


def _write_spectral_files(out_dir, W):
    s1 = W["s1"]
    slots = WD.s1_daylight_slots()
    R_obs = s1["R_obs"]
    n_slots = len(slots)

    # 1. spectral_irradiance_residuals_2022_2026.csv (65,700 rows, early-2022 mW_cm2 block)
    csv_path = os.path.join(out_dir, WD.TARGET_FILES["spectral_resid"])
    mw_cut = "2022-05-01T00:00:00Z"
    fw34_cut = "2025-01-01T00:00:00Z"
    mw_count = 0
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["observatory", "slot_utc", "residual_val", "unit", "logger_firmware"])
        for t in range(n_slots):
            ts = slots[t]
            is_mw = ts < mw_cut
            unit = "mW_cm2" if is_mw else "W_m2"
            fw = "CR6-2.4" if is_mw else ("CR6-3.1" if ts < fw34_cut else "CR6-3.4")
            for i, obs in enumerate(core.OBSERVATORIES):
                val = float(R_obs[i, t])
                if is_mw:
                    mw_count += 1
                    w.writerow([obs, ts, f"{val / 10.0:.6f}", unit, fw])
                else:
                    w.writerow([obs, ts, f"{val:.5f}", unit, fw])

    # 2. spectral_alerts_2022_2026.ndjson (globally chronological alert stream, zero origin leak)
    ndjson_path = os.path.join(out_dir, WD.TARGET_FILES["spectral_alerts"])
    alert_records = []
    for ep in s1["episodes"]:
        for r in ep["alert_rows"]:
            ts_utc = slots[int(r["alert_onset_h"])]
            alert_records.append((
                ts_utc,
                core.OBSERVATORIES[int(r["obs"])],
                ep["ep_id"],
                {
                    "episode_id": ep["ep_id"],
                    "observatory": core.OBSERVATORIES[int(r["obs"])],
                    "alert_onset_utc": ts_utc,
                    "episode_duration_h": int(ep["dur_h"]),
                    "peak_residual_wm2": round(float(r["peak_wm2"]), 4),
                    "residual_polarity": "positive" if int(r["peak_sign"]) > 0 else "negative",
                    "alert_threshold_wm2": float(core.ALERT_THRESH_WM2),
                },
            ))
    alert_records.sort(key=lambda tup: (tup[0], tup[1], tup[2]))
    with open(ndjson_path, "w", encoding="utf-8") as fh:
        for _, _, _, rec in alert_records:
            fh.write(json.dumps(rec, separators=(", ", ": ")) + "\n")

    return {
        "spectral_csv_rows": n_slots * core.N_OBS,
        "spectral_mw_cm2_rows": mw_count,
        "spectral_alert_rows": len(alert_records),
        "spectral_episodes": len(s1["episodes"]),
    }


def _write_dome_and_battery_files(out_dir, W):
    s2 = W["s2"]
    sched = WD.s2_check_schedule(WD.SEED)

    db_path = os.path.join(out_dir, WD.TARGET_FILES["dome_db"])
    if os.path.exists(db_path):
        os.remove(db_path)

    tsv_path = os.path.join(out_dir, WD.TARGET_FILES["battery_tsv"])

    legacy_rows = []
    v2_rows = []
    bat_rows = []

    obs_arr = s2["obs"]
    X_arr = s2["X_amb"]
    Z_arr = s2["Z_bat"]
    D_arr = s2["D"]
    Y_arr = s2["Y"]

    rng_bat = np.random.default_rng(WD.SEED + 5511)
    bat_id_counter = 20110
    for i, obs_name in enumerate(core.OBSERVATORIES):
        idxs = np.where(obs_arr == i)[0]
        assert len(idxs) == core.N_CHECKS_S2_PER_OBS
        st_sched = sched[obs_name]
        pyr_model = WD.STATION_META[obs_name]["pyranometer_model"]
        for k, raw_idx in enumerate(idxs):
            sc = st_sched[k]
            x_val = round(float(X_arr[raw_idx]), 6)
            z_val = round(float(Z_arr[raw_idx]), 6)
            d_val = float(D_arr[raw_idx])
            y_val = round(float(Y_arr[raw_idx]), 6)
            if sc["is_v2"]:
                v2_rows.append((
                    sc["check_utc"],
                    obs_name,
                    sc["check_id"],
                    obs_name,
                    sc["check_utc"],
                    x_val,
                    round(d_val, 5),
                    y_val,
                    pyr_model,
                ))
            else:
                legacy_rows.append((
                    sc["check_utc"],
                    obs_name,
                    sc["check_id"],
                    obs_name,
                    sc["check_utc"],
                    x_val,
                    round(d_val / 1000.0, 8),
                    y_val,
                    pyr_model,
                ))
            bat_id_counter += int(rng_bat.integers(3, 11))
            fw_rev = "MPPT-4.1" if sc["check_utc"] < "2024-07-01T00:00:00Z" else "MPPT-4.3"
            bat_rows.append((
                sc["local_ts_clt"],
                obs_name,
                f"BAT-{sc['local_ts_clt'][:4]}-{bat_id_counter:06d}",
                obs_name,
                sc["local_ts_clt"],
                f"{z_val:.6f}",
                fw_rev,
            ))

    legacy_rows.sort(key=lambda r: (r[0], r[1]))
    v2_rows.sort(key=lambda r: (r[0], r[1]))
    bat_rows.sort(key=lambda r: (r[0], r[1]))

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096")
    cur.execute("PRAGMA journal_mode = DELETE")
    cur.execute(
        """
        CREATE TABLE station_dome_registry (
            observatory TEXT PRIMARY KEY,
            region TEXT NOT NULL,
            elevation_m INTEGER NOT NULL,
            pyranometer_model TEXT NOT NULL,
            ventilation_unit TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE legacy_dome_checks (
            check_id TEXT PRIMARY KEY,
            observatory TEXT NOT NULL,
            check_utc TEXT NOT NULL,
            sky_cooling_idx REAL NOT NULL,
            heater_power_kw REAL NOT NULL,
            broadband_drift_wm2 REAL NOT NULL,
            pyranometer_model TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE v2_dome_checks (
            check_id TEXT PRIMARY KEY,
            observatory TEXT NOT NULL,
            check_utc TEXT NOT NULL,
            sky_cooling_idx REAL NOT NULL,
            heater_power_w REAL NOT NULL,
            broadband_drift_wm2 REAL NOT NULL,
            pyranometer_model TEXT NOT NULL
        )
        """
    )

    cur.executemany(
        "INSERT INTO station_dome_registry VALUES (?, ?, ?, ?, ?)",
        [
            (
                obs,
                WD.STATION_META[obs]["region"],
                int(WD.STATION_META[obs]["elevation_m"]),
                WD.STATION_META[obs]["pyranometer_model"],
                WD.STATION_META[obs]["ventilation_unit"],
            )
            for obs in core.OBSERVATORIES
        ],
    )
    cur.executemany(
        "INSERT INTO legacy_dome_checks VALUES (?, ?, ?, ?, ?, ?, ?)",
        [r[2:] for r in legacy_rows],
    )
    cur.executemany(
        "INSERT INTO v2_dome_checks VALUES (?, ?, ?, ?, ?, ?, ?)",
        [r[2:] for r in v2_rows],
    )
    cur.execute("CREATE INDEX idx_legacy_obs_ts ON legacy_dome_checks (observatory, check_utc)")
    cur.execute("CREATE INDEX idx_v2_obs_ts ON v2_dome_checks (observatory, check_utc)")
    conn.commit()
    conn.close()

    with open(tsv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["station_log_id", "observatory", "local_ts_clt", "battery_reserve_idx", "charge_controller_rev"])
        for r in bat_rows:
            w.writerow(r[2:])

    return {
        "dome_legacy_rows": len(legacy_rows),
        "dome_v2_rows": len(v2_rows),
        "battery_tsv_rows": len(bat_rows),
    }


def _write_cavity_files(out_dir, W):
    s3 = W["s3"]
    K, L, M, Y = s3["K"], s3["L"], s3["M"], s3["Y"]
    slots = WD.s3_sunlit_block_slots()
    n_blocks = len(slots)
    uv_map = WD.active_cavity_uv_map()

    # 1. cavity_calibration_certs.json
    certs_path = os.path.join(out_dir, WD.TARGET_FILES["cavity_certs"])
    certs_doc = {
        "schema_version": "2.1",
        "consortium": WD.ORG_NAME,
        "issued_utc": "2027-01-09T15:33:18Z",
        "calibration_authority": WD.PERSONAS["lead_metrologist"],
        "cavity_instruments": WD.CAVITY_CERT_HISTORY,
    }
    with open(certs_path, "w", encoding="utf-8") as fh:
        json.dump(certs_doc, fh, indent=2)
        fh.write("\n")

    # 2. cavity_thermal_balance_2022_2026.csv (43,800 sunlit 3-hour daytime block rows, early-2022 raw mV block)
    csv_path = os.path.join(out_dir, WD.TARGET_FILES["cavity_csv"])
    mv_cut = "2022-05-01T00:00:00Z"
    mv_count = 0
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "observatory",
            "block_utc",
            "window_exposure_qtr",
            "shutter_open_hr",
            "guard_heater_mw",
            "cavity_drift_val",
            "unit",
        ])
        for t in range(n_blocks):
            ts = slots[t]
            is_mv = ts < mv_cut
            unit = "mV" if is_mv else "W_m2"
            for i, obs in enumerate(core.OBSERVATORIES):
                kv = float(K[i, t])
                lv = float(L[i, t])
                mv = float(M[i, t])
                yv = float(Y[i, t])
                if is_mv:
                    mv_count += 1
                    mv_val = yv * (uv_map[obs] / 1000.0)
                    w.writerow([obs, ts, f"{kv:.6f}", f"{lv:.6f}", f"{mv:.5f}", f"{mv_val:.8f}", unit])
                else:
                    w.writerow([obs, ts, f"{kv:.6f}", f"{lv:.6f}", f"{mv:.5f}", f"{yv:.6f}", unit])

    return {
        "cavity_csv_rows": n_blocks * core.N_OBS,
        "cavity_mv_rows": mv_count,
    }


def _write_audit_log(out_dir):
    log_path = os.path.join(out_dir, WD.TARGET_FILES["audit_log"])
    lines = [
        f"2021-12-20T14:10:00Z | {WD.PERSONAS['lead_metrologist']} | COMMISSIONING | "
        "Filed post-intercomparison absolute cavity calibration certificates across all six Andean observatories ahead of the 2022 observing year.",
        f"2021-12-28T16:20:00Z | {WD.PERSONAS['field_engineer']} | POWER | "
        "Verified off-grid MPPT charge-controller dome-heater setup across all six observatories ahead of the 2022 observing year: battery banks are housed in ground-level inverter shelters separate from the rooftop radiometer platforms and feed only the DC power bus; the controller throttles pyranometer dome-heater power from available battery reserve, and field technicians also raise heater power by hand on mornings with dew or frost on the quartz dome.",
        f"2021-12-29T15:30:00Z | {WD.PERSONAS['lead_metrologist']} | COMMISSIONING | "
        "Commissioned identical PMO6 Suprasil-300 active cavity control firmware for daytime sunlit observing blocks (12, 15, 18, and 21 UTC) across all six observatories: station controllers trim aperture-open shutter duration automatically when optical-window dust or frost builds up while otherwise following clear-sky campaign demand, and the closed-loop electrical-substitution bridge steps up guard-heater milliwatts directly with current window fouling across operating shutter durations and window ages.",
        f"2022-02-14T15:05:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Inspected quartz-dome O-ring seals and ventilator blower bearings at Atacama Crest and Pampa Salar following high-altitude dust gusts.",
        f"2022-04-28T16:40:00Z | {WD.PERSONAS['field_engineer']} | FIRMWARE | "
        "Scheduled Campbell CR6-3.1 telemetry firmware cutover effective 2022-05-01T00:00:00Z: spectral channels switch export units from milliwatts per square centimeter to W/m^2, and cavity balance channels switch from raw thermopile millivolts to calibrated W/m^2.",
        f"2022-08-03T13:18:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Replaced sun-tracker azimuth drive belts and verified encoder zero-stops at Elqui Ridge and Huasco Bench.",
        f"2022-11-15T14:22:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Completed seasonal silica-gel desiccant cartridge replacement and intake screen cleaning at Atacama Crest, Pampa Salar, and Elqui Ridge.",
        f"2023-03-19T11:42:00Z | {WD.PERSONAS['field_engineer']} | POWER | "
        "Performed quarterly solar array wash and string current balance check at Copiapo Mesa and Taltal Bluff.",
        f"2023-06-09T13:05:00Z | {WD.PERSONAS['lead_metrologist']} | AUDIT | "
        "Annual PMO6 absolute cavity bench verification completed across all six observatories; existing thermopile sensitivities retained. Bench inspection confirmed optical-window dust and frost film carries over across consecutive sunlit blocks with fresh deposition governed by passing Andean weather and wind; under higher solar aperture heat load, window fouling magnifies cavity thermal error across all six Suprasil-300 units.",
        f"2023-09-24T17:15:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Cleared salt-mist optical film on coastal pyranometer domes at Taltal Bluff and replaced worn ventilator intake mesh.",
        f"2023-12-11T15:30:00Z | {WD.PERSONAS['field_engineer']} | POWER | "
        "Completed battery-bank impedance testing and terminal torque inspection across all six inverter cabinets.",
        f"2024-02-27T17:30:00Z | {WD.PERSONAS['field_engineer']} | OUTAGE_NOTICE | "
        "Planned 24-hour SCADA server rack and UPS transfer switch maintenance outage on 2024-02-29 (00:00 to 23:59 UTC); automated telemetry polling suspended network-wide during window.",
        f"2024-06-26T15:12:00Z | {WD.PERSONAS['lead_metrologist']} | SCHEMA_CUTOVER | "
        "Pyranometer dome calibration database migrates on 2024-07-01T00:00:00Z from legacy kilowatt logging table to version-2 watt logging table; legacy table retained in place for archive continuity.",
        f"2024-07-02T10:45:00Z | {WD.PERSONAS['field_engineer']} | FIRMWARE | "
        "Completed MPPT-4.3 charge-controller firmware rollout across all six observatories effective 2024-07-01; solar-battery SCADA logs remain stamped in fixed Chilean Standard Time (UTC-04:00, no daylight saving shift).",
        f"2024-10-08T14:55:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Repainted radiation shields and replaced desiccant canisters at Atacama Crest, Copiapo Mesa, and Huasco Bench.",
        f"2024-12-19T18:10:00Z | {WD.PERSONAS['field_engineer']} | FIRMWARE | "
        "Rolled out CR6-3.4 telemetry patch effective 2025-01-01T00:00:00Z across spectral trackers; W/m^2 irradiance scaling unchanged.",
        f"2025-04-16T13:20:00Z | {WD.PERSONAS['lead_metrologist']} | AUDIT | "
        "Completed mid-cycle optical alignment audit on upstream spectral benches at Atacama Crest, Copiapo Mesa, Elqui Ridge, and Huasco Bench.",
        f"2025-08-29T16:05:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Replaced anemometer cups and inspected satellite telemetry uplink antennas at Pampa Salar and Elqui Ridge after winter windstorm.",
        f"2025-10-11T12:50:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Completed lightning-arrestor grounding inspection and backup diesel alternator load-bank verification at Huasco Bench, Copiapo Mesa, and Taltal Bluff.",
        f"2026-05-14T15:40:00Z | {WD.PERSONAS['field_engineer']} | MAINTENANCE | "
        "Executed annual pyranometer dome leveling check and heater-relay contact inspection across all six observatories.",
        f"2026-10-22T14:00:00Z | {WD.PERSONAS['ops_planner']} | PLANNING | "
        "Initiated FY2027/28-FY2029/30 primary reference transfer logistics review ahead of the scheduled 2027-Q2 baseline certification.",
        f"2027-01-06T16:15:00Z | {WD.PERSONAS['lead_metrologist']} | CLOSEOUT | "
        "Completed 2022-2026 five-year archive checksum verification across all six observatories following year-end 2026 telemetry ingestion.",
    ]
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return {"audit_log_entries": len(lines)}


def _write_distractors(out_dir):
    # Independent RNG stream strictly decoupled from core.py simulation
    rng = np.random.default_rng(WD.SEED + 88421)
    dates = WD.non_leap_dates()

    # Distractor 1: observatory_barometric_precip_2022_2026.csv (10,950 daily rows)
    baro_path = os.path.join(out_dir, WD.TARGET_FILES["dist_baro"])
    with open(baro_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["observatory", "obs_date", "station_pressure_hpa", "precip_mm", "sensor_grade"])
        for d_idx, d in enumerate(dates):
            doy = d.timetuple().tm_yday
            season = np.cos(2.0 * np.pi * (doy - 18) / 365.0)
            for i, obs in enumerate(core.OBSERVATORIES):
                base_p = WD.STATION_META[obs]["baro_mean_hpa"]
                p_hpa = base_p + 2.4 * season + float(rng.normal(0.0, 2.8))
                # Arid Atacama/Coquimbo precipitation: mostly 0.0, occasional trace or austral winter shower
                rain_prob = 0.015 if i in (0, 4) else (0.045 if i == 2 else 0.025)
                precip = round(float(rng.exponential(3.2)), 1) if rng.random() < rain_prob else 0.0
                grade = "WMO-Class-A" if i in (0, 2, 4) else "WMO-Class-B"
                w.writerow([obs, d.isoformat(), f"{p_hpa:.2f}", f"{precip:.1f}", grade])

    # Distractor 2: domes_uv_transmittance_coupons.tsv (120 quarterly laboratory coupon rows)
    coup_path = os.path.join(out_dir, WD.TARGET_FILES["dist_coupons"])
    analysts = ["T. Lopez", "M. Bustamante", "V. Vidal", "J. Poblete"]
    batch_num = 410
    with open(coup_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["coupon_batch_id", "observatory", "quarter", "uv_transmittance_pct", "optical_haze_pct", "lab_analyst"])
        for yr in range(2022, 2027):
            for qn in range(1, 5):
                q_str = f"{yr}-Q{qn}"
                for i, obs in enumerate(core.OBSERVATORIES):
                    batch_num += int(rng.integers(2, 7))
                    uv_pct = float(np.clip(93.1 - 0.08 * (yr - 2022) + rng.normal(0.0, 0.42), 90.8, 94.6))
                    haze = float(np.clip(0.42 + 0.03 * (yr - 2022) + rng.normal(0.0, 0.09), 0.18, 0.95))
                    analyst = str(analysts[int(rng.integers(0, len(analysts)))])
                    w.writerow([f"UVC-{yr}-{batch_num:04d}", obs, q_str, f"{uv_pct:.2f}", f"{haze:.2f}", analyst])

    return {
        "dist_baro_rows": len(dates) * core.N_OBS,
        "dist_coupons_rows": 20 * core.N_OBS,
    }


def build_data_pack(out_dir=None):
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    W = WD.load_core_world()

    meta = {}
    _write_ops_schedule_xlsx(out_dir, W)
    meta.update(_write_spectral_files(out_dir, W))
    meta.update(_write_dome_and_battery_files(out_dir, W))
    meta.update(_write_cavity_files(out_dir, W))
    meta.update(_write_audit_log(out_dir))
    meta.update(_write_distractors(out_dir))
    return meta, W


if __name__ == "__main__":
    m, _ = build_data_pack()
    print("Cut data pack:", json.dumps(m, indent=2))
