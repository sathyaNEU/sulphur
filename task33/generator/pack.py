#!/usr/bin/env python3
"""task33/generator/pack.py: Build the 11 non-PDF input files in task33/target/ for Architecture 8.

Multi-format domain-native input pack (SQLite .db, Excel .xlsx, CSV, NDJSON, TSV, JSON, LOG)
with zero boilerplate opening tells (no mixed ISO/DMY dates, no exact batch-retry duplicates,
no TEST/CANCELLED/SANDBOX rows, no administrative CSV distractors).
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

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


# Styling helpers for input Excel workbooks (clean domain-native institutional tables)
HEADER_FILL = PatternFill("solid", fgColor="1E3A5F")
ALT_FILL = PatternFill("solid", fgColor="F2F5F9")
HEADER_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10, color="111827")
THIN_SIDE = Side(style="thin", color="CBD5E1")
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def _style_sheet(ws, col_widths, num_fmts=None):
    num_fmts = num_fmts or {}
    ws.freeze_panes = "A2"
    ws.views.sheetView[0].showGridLines = True
    for col_idx, width in enumerate(col_widths, 1):
        col_letter = openpyxl.utils.get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = width
    for r_idx, row in enumerate(ws.iter_rows(), 1):
        ws.row_dimensions[r_idx].height = 22 if r_idx == 1 else 19
        for c_idx, cell in enumerate(row, 1):
            cell.border = GRID_BORDER
            if r_idx == 1:
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                if r_idx % 2 == 1:
                    cell.fill = ALT_FILL
                cell.font = BODY_FONT
                if c_idx in num_fmts:
                    cell.number_format = num_fmts[c_idx]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")


def _write_enclosure_sqlite(out_dir, bundle):
    """Build deterministic SQLite database enclosure_qc_archive.db with mid-2024 SCADA schema cutover."""
    db_path = os.path.join(out_dir, WD.TARGET_FILES["enclosure_db"])
    if os.path.exists(db_path):
        os.remove(db_path)

    W = bundle["core"]
    s1 = W["s1"]
    enc_ids = bundle["enc_ids"]
    mondays = bundle["mondays"]
    quarters = bundle["quarters"]
    n_enc = len(enc_ids)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=DELETE;")
    cur.execute("PRAGMA page_size=4096;")
    cur.execute("PRAGMA synchronous=OFF;")

    cur.execute("""
        CREATE TABLE enclosure_registry (
            enclosure_id TEXT PRIMARY KEY,
            observatory TEXT NOT NULL,
            installed_date TEXT NOT NULL,
            mount_assembly TEXT NOT NULL,
            last_serviced_by TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE enclosure_drift_quarterly (
            record_id INTEGER PRIMARY KEY,
            quarter_label TEXT NOT NULL,
            enclosure_id TEXT NOT NULL,
            observatory TEXT NOT NULL,
            ambient_temp_c REAL NOT NULL,
            dust_soiling_index REAL NOT NULL,
            enclosure_age_yr REAL NOT NULL,
            purge_shift_pct REAL NOT NULL,
            thermal_drift_h REAL NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE scada_barometry_legacy (
            sample_id INTEGER PRIMARY KEY,
            sample_week TEXT NOT NULL,
            enclosure_id TEXT NOT NULL,
            observatory TEXT NOT NULL,
            manifold_abs_p REAL NOT NULL,
            ambient_p REAL NOT NULL,
            p_unit TEXT NOT NULL
        );
    """)
    cur.execute("""
        CREATE TABLE scada_barometry_v2 (
            reading_id INTEGER PRIMARY KEY,
            week_commencing TEXT NOT NULL,
            enclosure_id TEXT NOT NULL,
            observatory TEXT NOT NULL,
            supply_pressure_val REAL NOT NULL,
            station_baro_val REAL NOT NULL,
            unit_code TEXT NOT NULL
        );
    """)

    # 1. enclosure_registry (216 rows)
    reg_rows = []
    for e_i in range(n_enc):
        oi = int(s1["enc_obs"][e_i])
        reg_rows.append((
            enc_ids[e_i],
            core.OBSERVATORIES[oi],
            bundle["enc_installed"][e_i],
            bundle["enc_mounts"][e_i],
            bundle["enc_techs"][e_i],
        ))
    cur.executemany("INSERT INTO enclosure_registry VALUES (?, ?, ?, ?, ?);", reg_rows)

    # 2. enclosure_drift_quarterly (4,320 rows)
    drift_rows = []
    for r_i in range(len(s1["drift_h"])):
        e_i = int(s1["rows_enc"][r_i])
        oi = int(s1["rows_obs"][r_i])
        qi = int(s1["rows_q"][r_i])
        drift_rows.append((
            r_i + 1,
            quarters[qi],
            enc_ids[e_i],
            core.OBSERVATORIES[oi],
            round(float(s1["rows_T"][r_i]), 4),
            round(float(s1["rows_D"][r_i]), 4),
            round(float(s1["rows_age"][r_i]), 4),
            round(float(s1["rows_du"][r_i]), 4),
            round(float(s1["drift_h"][r_i]), 5),
        ))
    cur.executemany("INSERT INTO enclosure_drift_quarterly VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);", drift_rows)

    # 3. scada_barometry_legacy (weeks 0..129, 2022-01-03..2024-06-24; weeks 0..64 in hPa, 65..129 in kPa)
    # 4. scada_barometry_v2 (weeks 130..259, 2024-07-01..2026-12-21; all kPa)
    legacy_rows = []
    v2_rows = []
    leg_id = 0
    v2_id = 0
    for w_i, w_date in enumerate(mondays):
        w_str = w_date.isoformat()
        if w_i < 130:
            use_hpa = w_i < 65  # 2022-01-03 through 2023-03-27 exported in hPa before firmware 2.4 patch
            scale = 10.0 if use_hpa else 1.0
            unit = "hPa" if use_hpa else "kPa"
            dp = 3 if use_hpa else 4
            for e_i in range(n_enc):
                leg_id += 1
                oi = int(s1["enc_obs"][e_i])
                legacy_rows.append((
                    leg_id,
                    w_str,
                    enc_ids[e_i],
                    core.OBSERVATORIES[oi],
                    round(float(s1["supply_wk"][e_i, w_i]) * scale, dp),
                    round(float(s1["baro_wk"][e_i, w_i]) * scale, dp),
                    unit,
                ))
        else:
            for e_i in range(n_enc):
                v2_id += 1
                oi = int(s1["enc_obs"][e_i])
                v2_rows.append((
                    v2_id,
                    w_str,
                    enc_ids[e_i],
                    core.OBSERVATORIES[oi],
                    round(float(s1["supply_wk"][e_i, w_i]), 4),
                    round(float(s1["baro_wk"][e_i, w_i]), 4),
                    "kPa",
                ))
    cur.executemany("INSERT INTO scada_barometry_legacy VALUES (?, ?, ?, ?, ?, ?, ?);", legacy_rows)
    cur.executemany("INSERT INTO scada_barometry_v2 VALUES (?, ?, ?, ?, ?, ?, ?);", v2_rows)

    cur.execute("CREATE INDEX idx_drift_enc_q ON enclosure_drift_quarterly(enclosure_id, quarter_label);")
    cur.execute("CREATE INDEX idx_leg_enc ON scada_barometry_legacy(enclosure_id, sample_week);")
    cur.execute("CREATE INDEX idx_v2_enc ON scada_barometry_v2(enclosure_id, week_commencing);")
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()
    return {
        "enclosure_registry_rows": len(reg_rows),
        "enclosure_drift_quarterly_rows": len(drift_rows),
        "scada_barometry_legacy_rows": len(legacy_rows),
        "scada_barometry_v2_rows": len(v2_rows),
        "scada_barometry_hpa_rows": 65 * n_enc,
    }


def _write_ops_schedule_xlsx(out_dir, bundle):
    """Build radiometry_ops_schedule_FY27.xlsx (4 operational planning tabs, postprocessed)."""
    path = os.path.join(out_dir, WD.TARGET_FILES["ops_schedule"])
    W = bundle["core"]
    s1 = W["s1"]
    s2 = W["s2"]
    s3 = W["s3"]
    enc_ids = bundle["enc_ids"]

    wb = openpyxl.Workbook()

    # Tab 1: Detector_Miss_Curves
    ws1 = wb.active
    ws1.title = "Detector_Miss_Curves"
    ws1.append([
        "threshold_wm2",
        "miss_prob_enclosure",
        "miss_prob_spectral_upstream",
        "miss_prob_spectral_downstream",
    ])
    for tau in core.THRESHOLDS:
        ws1.append([
            int(tau),
            round(float(core.MISS_ENCL[tau]), 4),
            round(float(core.MISS_UP[tau]), 4),
            round(float(core.MISS_DOWN[tau]), 4),
        ])
    _style_sheet(ws1, [16, 22, 28, 30], {1: "0", 2: "0.0000", 3: "0.0000", 4: "0.0000"})

    # Tab 2: Enclosure_Roster (120 active FY2027/28 enclosures; zero polarity or delta_p column!)
    ws2 = wb.create_sheet("Enclosure_Roster")
    ws2.append([
        "enclosure_id",
        "observatory",
        "fy27_start_age_yr",
        "planned_purge_shift_pct",
        "maintenance_window",
    ])
    for k in range(len(s1["manifest_enc"])):
        e_i = int(s1["manifest_enc"][k])
        oi = int(s1["manifest_obs"][k])
        obs_name = core.OBSERVATORIES[oi]
        ws2.append([
            enc_ids[e_i],
            obs_name,
            round(float(s1["manifest_age27"][k]), 4),
            round(float(s1["manifest_du"][k]), 2),
            WD.STATION_META[obs_name]["maint_window"],
        ])
    _style_sheet(ws2, [15, 18, 18, 24, 20], {3: "0.0000", 4: "0.00"})

    # Tab 3: Spectral_Duty
    ws3 = wb.create_sheet("Spectral_Duty")
    ws3.append([
        "observatory",
        "network_tier",
        "fy27_duty_ratio",
        "reference_band_nm",
    ])
    for i, obs_name in enumerate(core.OBSERVATORIES):
        ws3.append([
            obs_name,
            WD.STATION_META[obs_name]["tier"],
            round(float(s2["duty_2027"][i]), 4),
            WD.STATION_META[obs_name]["ref_band_nm"],
        ])
    _style_sheet(ws3, [18, 16, 18, 18], {3: "0.0000"})

    # Tab 4: Power_Bus_Plan
    ws4 = wb.create_sheet("Power_Bus_Plan")
    ws4.append([
        "observatory",
        "hist_float_v_nominal",
        "fy27_float_v_target",
        "planned_v_shift_v",
        "fy27_planned_checks_per_unit",
        "bus_upgrade_program",
    ])
    for i, obs_name in enumerate(core.OBSERVATORIES):
        ws4.append([
            obs_name,
            round(float(core.S3_VBUS_HIST_MEAN[i]), 2),
            round(float(core.S3_VBUS_2027_MEAN[i]), 2),
            round(float(s3["vbus_shift_by_obs"][i]), 2),
            int(core.CHECKS_FY27),
            WD.STATION_META[obs_name]["bus_program"],
        ])
    _style_sheet(ws4, [18, 20, 20, 18, 28, 38], {2: "0.00", 3: "0.00", 4: "+0.00;-0.00;0.00", 5: "#,##0"})

    wb.save(path)
    created, modified = WD.CONTAINER_STAMPS["ops_schedule"]
    postprocess.normalize_ooxml(
        path,
        creator=WD.PERSONAS["ops_planner"],
        last_by=WD.PERSONAS["ops_planner"],
        created=created,
        modified=modified,
        title="AURC FY2027/28 Radiometry Operations Schedule",
        excel=True,
        company=WD.ORG_NAME,
    )
    return {"ops_roster_rows": len(s1["manifest_enc"])}


def _write_spectral_files(out_dir, bundle):
    """Write spectral_irradiance_residuals_2022_2026.csv (65,700 rows) and spectral_alerts_2022_2026.ndjson."""
    W = bundle["core"]
    s2 = W["s2"]
    R_obs = s2["R_obs"]
    stamps = bundle["s2_timestamps"]

    csv_path = os.path.join(out_dir, WD.TARGET_FILES["spectral_resid"])
    mw_rows = 0
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["timestamp_utc", "observatory", "residual_val", "unit", "tracker_fw"])
        # Early 2022 block (first 120 days = 720 hours, Jan-Apr 2022) exported in mW/cm^2 (1 mW/cm^2 = 10 W/m^2)
        for t in range(core.N_HOURS_S2):
            ts_str = stamps[t].strftime("%Y-%m-%dT%H:%M:%SZ")
            is_mw = t < (120 * core.HOURS_PER_DAY_S2)
            unit = "mW_cm2" if is_mw else "W_m2"
            fw = "FW-3.2" if is_mw else ("FW-4.1" if t < (1095 * core.HOURS_PER_DAY_S2) else "FW-4.3")
            for i, obs_name in enumerate(core.OBSERVATORIES):
                val = float(R_obs[i, t])
                if is_mw:
                    mw_rows += 1
                    w.writerow([ts_str, obs_name, f"{val / 10.0:.5f}", unit, fw])
                else:
                    w.writerow([ts_str, obs_name, f"{val:.4f}", unit, fw])

    # NDJSON alert stream sorted strictly chronologically by (alert_onset_hour_idx, observatory)
    ndjson_path = os.path.join(out_dir, WD.TARGET_FILES["spectral_alerts"])
    alert_records = []
    for ep in s2["episodes"]:
        ep_id = ep["ep_id"]
        dur_h = int(ep["dur_h"])
        for row in ep["alert_rows"]:
            oi = int(row["obs"])
            onset_h = int(row["alert_onset_h"])
            onset_dt = stamps[onset_h]
            # Map alert clear timestamp onto the real non-leap calendar cleanly (<= 2026-12-31)
            clear_idx = min(core.N_HOURS_S2 - 1, onset_h + dur_h)
            clear_dt = stamps[clear_idx]
            if clear_dt <= onset_dt:
                clear_dt = onset_dt + dt.timedelta(hours=dur_h)
            alert_records.append((
                onset_h,
                core.OBSERVATORIES[oi],
                ep_id,
                {
                    "episode_id": ep_id,
                    "observatory": core.OBSERVATORIES[oi],
                    "alert_onset_utc": onset_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "alert_clear_utc": clear_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "episode_duration_h": dur_h,
                    "peak_residual_wm2": round(float(row["peak_wm2"]), 3),
                    "peak_sign": "positive" if int(row["peak_sign"]) > 0 else "negative",
                },
            ))

    alert_records.sort(key=lambda x: (x[0], x[1], x[2]))
    with open(ndjson_path, "w", encoding="utf-8") as fh:
        for _, _, _, rec in alert_records:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    return {
        "spectral_residual_rows": core.N_HOURS_S2 * core.N_OBS,
        "spectral_mw_cm2_rows": mw_rows,
        "spectral_alert_rows": len(alert_records),
        "spectral_unique_episodes": len(s2["episodes"]),
    }


def _write_pyranometer_files(out_dir, bundle):
    """Write pyranometer_watchdog_hourly_2022_2026.csv, station_dc_power_bus.tsv, and pyranometer_acceptance_certs.json."""
    W = bundle["core"]
    s3 = W["s3"]
    stamps = bundle["s3_timestamps"]
    pyr_serials = bundle["pyr_serials"]
    aux_rng = bundle["aux_rng"]

    # 1. pyranometer_watchdog_hourly_2022_2026.csv (39,600 rows, sorted chronologically by slot then serial)
    csv_path = os.path.join(out_dir, WD.TARGET_FILES["pyr_watchdog"])
    fw_by_year = {2022: "PYR-2.1", 2023: "PYR-2.1", 2024: "PYR-2.4", 2025: "PYR-2.6", 2026: "PYR-2.6"}
    # Build lookup index from (pyr, slot) -> row index in s3 arrays
    # In core.py: rows_pyr = repeat(0..35, 1100), rows_slot = tile(0..1099, 36) -> idx = u * N_CHECKS_HIST + k
    n_chk = core.N_CHECKS_HIST
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "check_id",
            "observatory",
            "pyranometer_serial",
            "slot_utc",
            "ghi_wm2",
            "ambient_deg_c",
            "qc_residual_wm2",
            "sensor_fw",
        ])
        chk_num = 0
        for k in range(n_chk):
            ts_dt = stamps[k]
            ts_str = ts_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            fw = fw_by_year[ts_dt.year]
            for u in range(core.N_PYR_TOT):
                idx = u * n_chk + k
                oi = int(s3["rows_obs"][idx])
                chk_num += 1
                w.writerow([
                    f"WCHK{chk_num:06d}",
                    core.OBSERVATORIES[oi],
                    pyr_serials[u],
                    ts_str,
                    f"{float(s3['rows_ghi'][idx]):.3f}",
                    f"{float(s3['rows_temp'][idx]):.2f}",
                    f"{float(s3['resid'][idx]):.4f}",
                    fw,
                ])

    # 2. station_dc_power_bus.tsv (6,600 station-slot rows in Chilean Standard Time UTC-04:00)
    tsv_path = os.path.join(out_dir, WD.TARGET_FILES["dc_bus_tsv"])
    clt_tz = dt.timezone(dt.timedelta(hours=-4))
    with open(tsv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "local_clt_time",
            "observatory",
            "bus_voltage_v",
            "solar_charge_a",
            "load_draw_a",
            "battery_deg_c",
        ])
        for k in range(n_chk):
            loc_str = stamps[k].astimezone(clt_tz).strftime("%Y-%m-%d %H:%M:%S-04:00")
            for oi, obs_name in enumerate(core.OBSERVATORIES):
                vb = float(s3["vbus_station_logged"][oi, k])
                ghi = float(s3["ghi_station"][oi, k])
                amb = float(s3["temp_station"][oi, k])
                # Realistic auxiliary DC bus telemetry with moderate independent noise (|r| << 0.95)
                solar_a = max(0.8, 3.2 + 0.011 * ghi + float(aux_rng.normal(0.0, 1.45)))
                load_a = max(1.5, 4.8 + float(aux_rng.normal(0.0, 0.72)))
                batt_c = amb + 5.8 + float(aux_rng.normal(0.0, 2.35))
                w.writerow([
                    loc_str,
                    obs_name,
                    f"{vb:.5f}",
                    f"{solar_a:.2f}",
                    f"{load_a:.2f}",
                    f"{batt_c:.2f}",
                ])

    # 3. pyranometer_acceptance_certs.json (nested multi-revision hardware acceptance certificates)
    cert_path = os.path.join(out_dir, WD.TARGET_FILES["pyr_certs"])
    cert_doc = {
        "consortium": WD.ORG_NAME,
        "archive_scope": "Broadband pyranometer ISO-9060 factory acceptance and bench re-certification catalog",
        "catalog_as_of": "2026-12-31",
        "instrument_count": len(bundle["pyr_meta"]),
        "instruments": bundle["pyr_meta"],
    }
    with open(cert_path, "w", encoding="utf-8") as fh:
        json.dump(cert_doc, fh, indent=2)
        fh.write("\n")

    return {
        "pyranometer_check_rows": core.N_PYR_TOT * n_chk,
        "dc_power_bus_rows": core.N_OBS * n_chk,
        "pyranometer_cert_units": len(bundle["pyr_meta"]),
        "pyranometer_cert_revisions": sum(len(u["cert_revisions"]) for u in bundle["pyr_meta"]),
    }


def _write_network_summary_and_log(out_dir, bundle):
    """Write observatory_network_summary.csv and field_calibration_bulletins.log (zero method hints or column listings)."""
    W = bundle["core"]
    s1, s2, s3 = W["s1"], W["s2"], W["s3"]

    # 1. observatory_network_summary.csv (historical 2022-2026 headline directory; never ranks thresholds)
    sum_path = os.path.join(out_dir, WD.TARGET_FILES["network_summary"])
    with open(sum_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "observatory",
            "region_chile",
            "latitude_deg",
            "longitude_deg",
            "elevation_m",
            "mean_baro_kpa_5yr",
            "active_enclosures_fy27",
            "pyranometers_deployed",
            "hist_encl_drift_h_per_yr",
            "hist_logged_alert_h_per_yr",
            "hist_watchdog_exceed_15wm2_yr",
        ])
        for i, obs_name in enumerate(core.OBSERVATORIES):
            meta = WD.STATION_META[obs_name]
            baro_m = float(np.mean(s1["baro_wk"][s1["enc_obs"] == i]))
            encl_h_yr = float(np.sum(s1["drift_h"][s1["rows_obs"] == i]) / core.N_YEARS)
            # Logged raw alert-stream hours per year (for operational reporting context only)
            logged_h = 0.0
            for ep in s2["episodes"]:
                for r in ep["alert_rows"]:
                    if int(r["obs"]) == i:
                        logged_h += float(ep["dur_h"])
            logged_h_yr = logged_h / core.N_YEARS
            # Historical legacy 15 W/m^2 exceedance count per year
            m_obs = s3["rows_obs"] == i
            exc15_yr = float(np.sum(np.abs(s3["resid"][m_obs]) >= 15.0) / core.N_YEARS)
            w.writerow([
                obs_name,
                meta["region"],
                f"{meta['lat']:.3f}",
                f"{meta['lon']:.3f}",
                meta["elevation_m"],
                f"{baro_m:.2f}",
                core.N_ENC_ACTIVE,
                core.N_PYR_PER_OBS,
                f"{encl_h_yr:.2f}",
                f"{logged_h_yr:.2f}",
                f"{exc15_yr:.1f}",
            ])

    # 2. field_calibration_bulletins.log (authentic field ops log; zero column names, zero method hints)
    log_path = os.path.join(out_dir, WD.TARGET_FILES["field_log"])
    entries = [
        ("2022-04-28", "Vicente Vidal", "Atacama Crest / Network",
         "Completed spring tracker firmware rollout across all six observatories. Spectral data loggers switched from milliwatt-per-square-centimetre export scaling to standard watt-per-square-metre output starting 2022-05-01."),
        ("2022-09-14", "Jorge Poblete", "Copiapo Mesa",
         "Replaced desiccant cartridges on pyrheliometer pedestals and verified optical alignment after winter dust storm passage. No mount reseating required."),
        ("2023-03-29", "Vicente Vidal", "Elqui Ridge / Network",
         "Applied SCADA pressure logger patch across northern stations. Weekly barometric pressure extracts transitioned from hectopascals to kilopascals beginning April 2023."),
        ("2023-08-19", "Jorge Poblete", "Pampa Salar",
         "Cleaned broadband pyranometer quartz domes and inspected 12V battery enclosure heaters after nocturnal frost spell at 3,840 m."),
        ("2024-02-11", "Jorge Poblete", "Huasco Bench",
         "Completed annual sun-tracker encoder backlash check and replaced worn azimuth belt on pedestal bay 3."),
        ("2024-06-28", "Vicente Vidal", "Network Operations",
         "Cut over weekly facility barometry ingestion to the second-generation SCADA telemetry store effective Monday 2024-07-01. Historical records through late June 2024 remain archived in the legacy table."),
        ("2024-11-06", "Jorge Poblete", "Taltal Bluff",
         "Salt-spray rinse on coastal radiometer housings and visual check of ventilator air-intake screens. DC regulator held nominal float output throughout inspection."),
        ("2025-04-17", "Vicente Vidal", "Atacama Crest",
         "Reviewed multi-station dust-plume clearance intervals with university consortium partners. Spectral residual baselines returned to normal seasonal bands within 48 hours of front passage."),
        ("2025-10-09", "Jorge Poblete", "Copiapo Mesa / Huasco Bench",
         "Performed routine pyrheliometer purge-manifold flow calibration and logged scheduled FY2027/28 purge operating shifts with operations planning."),
        ("2026-03-22", "Vicente Vidal", "Elqui Ridge",
         "Cleaned sun-tracker collimator mirrors, inspected pyrheliometer quartz window desiccant seals, and logged routine spring optical alignment verification across station bays."),
        ("2026-07-30", "Jorge Poblete", "Pampa Salar / Atacama Crest",
         "Civil works completed for FY2027/28 LiFePO4 battery bank and DC converter upgrades at Atacama Crest, Copiapo Mesa, Elqui Ridge, and Pampa Salar."),
        ("2026-11-18", "Vicente Vidal", "Huasco Bench",
         "Finalized AGM battery life-extension schedule lowering nominal float output by 0.70 V for FY2027/28 while Taltal Bluff retains its existing regulated 12.85 V supply."),
        ("2026-12-29", "Vicente Vidal", "Network Operations",
         "Closed five-year 2022-2026 radiometric telemetry archive in UTC (station DC power logs archived in Chilean Standard Time UTC-04:00) ahead of the FY2027/28 watchdog calibration review."),
    ]
    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("AURC NORTHERN CHILE SOLAR RADIOMETRY NETWORK - FIELD CALIBRATION BULLETINS (2022-2026)\n")
        fh.write("=====================================================================================\n\n")
        for d_str, author, site, body in entries:
            fh.write(f"[{d_str}] {author} | {site}\n{body}\n\n")


def _write_distractors(out_dir, bundle):
    """Write 2 unlabelled non-CSV atmospheric distractors (.xlsx and .json) unrelated to watchdog QA equations."""
    aux_rng = bundle["aux_rng"]

    # Distractor 1: radiosonde_ozone_profiles_2026.xlsx (Excel format)
    oz_path = os.path.join(out_dir, WD.TARGET_FILES["dist_ozone"])
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Monthly_Ozone_Dobson"
    ws1.append([
        "month_2026",
        "observatory",
        "total_ozone_du",
        "tropopause_height_km",
        "t50hpa_deg_c",
        "soundings_launched",
    ])
    for m_idx in range(1, 13):
        m_str = f"2026-{m_idx:02d}"
        cyc = np.sin(2.0 * np.pi * (m_idx - 1) / 12.0)
        for oi, obs_name in enumerate(core.OBSERVATORIES):
            du = round(258.0 + 16.5 * cyc + 2.4 * oi + float(aux_rng.normal(0.0, 5.2)), 1)
            trop = round(16.2 - 0.8 * cyc - 0.12 * oi + float(aux_rng.normal(0.0, 0.35)), 2)
            t50 = round(-62.5 + 3.4 * cyc + float(aux_rng.normal(0.0, 1.8)), 1)
            n_l = int(aux_rng.integers(4, 6))
            ws1.append([m_str, obs_name, du, trop, t50, n_l])
    _style_sheet(ws1, [14, 18, 16, 22, 15, 20], {3: "0.0", 4: "0.00", 5: "0.0", 6: "0"})

    ws2 = wb.create_sheet("Sounding_Metadata")
    ws2.append(["observatory", "balloon_sonde_type", "launch_cadence", "receiving_station"])
    sondes = ["ECC-6A", "ECC-6A", "RS41-SG", "RS41-SG", "ECC-6A", "RS41-SG"]
    for oi, obs_name in enumerate(core.OBSERVATORIES):
        ws2.append([obs_name, sondes[oi], "Weekly synoptic launch", f"{WD.STATION_META[obs_name]['region']} Upper-Air Desk"])
    _style_sheet(ws2, [18, 20, 24, 28])

    wb.save(oz_path)
    created, modified = WD.CONTAINER_STAMPS["dist_ozone"]
    postprocess.normalize_ooxml(
        oz_path,
        creator=WD.PERSONAS["atmos_scientist"],
        last_by=WD.PERSONAS["atmos_scientist"],
        created=created,
        modified=modified,
        title="Northern Chile Radiosonde Ozone Profiles 2026",
        excel=True,
        company=WD.ORG_NAME,
    )

    # Distractor 2: sky_imager_cloud_index.json (JSON format)
    sky_path = os.path.join(out_dir, WD.TARGET_FILES["dist_sky"])
    monthly_records = []
    for m_idx in range(1, 13):
        m_str = f"2026-{m_idx:02d}"
        cyc = np.cos(2.0 * np.pi * (m_idx - 1) / 12.0)
        for oi, obs_name in enumerate(core.OBSERVATORIES):
            base_cf = 0.08 if WD.STATION_META[obs_name]["elevation_m"] > 2000 else 0.24
            cf = round(float(np.clip(base_cf + 0.05 * cyc + aux_rng.normal(0.0, 0.025), 0.01, 0.65)), 3)
            csi = round(float(np.clip(1.0 - 0.85 * cf + aux_rng.normal(0.0, 0.015), 0.30, 0.99)), 3)
            monthly_records.append({
                "month": m_str,
                "observatory": obs_name,
                "camera_id": f"ASI{301 + oi}",
                "mean_cloud_fraction": cf,
                "clear_sky_index": csi,
                "usable_daylight_frames": int(aux_rng.integers(4100, 4850)),
            })
    sky_doc = {
        "program": "AURC Atmospheric Climatology All-Sky Imager Archive",
        "reporting_year": 2026,
        "compiled_by": WD.PERSONAS["atmos_scientist"],
        "records": monthly_records,
    }
    with open(sky_path, "w", encoding="utf-8") as fh:
        json.dump(sky_doc, fh, indent=2)
        fh.write("\n")


def build_data_pack(out_dir=None):
    """Build all 11 non-PDF files into out_dir and return (archive_meta, bundle)."""
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    bundle = WD.build_world()

    meta = {}
    meta.update(_write_enclosure_sqlite(out_dir, bundle))
    meta.update(_write_ops_schedule_xlsx(out_dir, bundle))
    meta.update(_write_spectral_files(out_dir, bundle))
    meta.update(_write_pyranometer_files(out_dir, bundle))
    _write_network_summary_and_log(out_dir, bundle)
    _write_distractors(out_dir, bundle)
    return meta, bundle


if __name__ == "__main__":
    m, _ = build_data_pack()
    print("Built non-PDF pack files:", json.dumps(m, indent=2))
