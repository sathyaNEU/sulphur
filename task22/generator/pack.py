#!/usr/bin/env python3
"""
task22/generator/pack.py -- Architecture 12
Writes all 12 multi-format input files under target/ (SQLite, CSV, JSONL, TSV,
XLSX, TXT, JSON, PDF) deterministically with distinct pre-as-of file timestamps,
and cuts target.zip via postprocess.zip_folder.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import docs  # noqa: E402
import postprocess  # noqa: E402
import world  # noqa: E402

# Distinct per-file timestamps strictly before as_of (2027-06-18), authentic Vienna business times
FILE_STAMPS = {
    "stnb_grid_operations.sqlite": dt.datetime(2027, 2, 11, 14, 22, 18, tzinfo=dt.timezone.utc),
    "work_order_dispatch_archive_2022_2023.csv": dt.datetime(2024, 3, 14, 9, 41, 12, tzinfo=dt.timezone.utc),
    "work_order_dispatch_revisions_2024_2026.jsonl": dt.datetime(2027, 2, 4, 16, 15, 44, tzinfo=dt.timezone.utc),
    "field_crew_timesheets_2022_2026.csv": dt.datetime(2027, 2, 18, 11, 33, 6, tzinfo=dt.timezone.utc),
    "feeder_hourly_weather_load_2022_2026.csv": dt.datetime(2027, 1, 29, 8, 47, 52, tzinfo=dt.timezone.utc),
    "depot_roster_transfers_2022_2026.tsv": dt.datetime(2027, 2, 22, 13, 12, 30, tzinfo=dt.timezone.utc),
    "austrian_shift_calendar_2022_2028.csv": dt.datetime(2027, 5, 6, 10, 8, 24, tzinfo=dt.timezone.utc),
    "it_systems_changeover_bulletin_2025.txt": dt.datetime(2025, 2, 14, 15, 26, 40, tzinfo=dt.timezone.utc),
    "stnb_2028_network_and_roster_plan.xlsx": dt.datetime(2027, 5, 21, 16, 45, 0, tzinfo=dt.timezone.utc),
    "stnb_2028_mutual_aid_trigger_standard.pdf": dt.datetime(2027, 6, 10, 14, 38, 0, tzinfo=dt.timezone.utc),
    "pv_feedin_tariff_settlements_2026.xlsx": dt.datetime(2027, 3, 19, 11, 40, 0, tzinfo=dt.timezone.utc),
    "transformer_dissolved_gas_lab_assays_2026.json": dt.datetime(2027, 4, 8, 13, 52, 10, tzinfo=dt.timezone.utc),
}


def _write_sqlite(path, data):
    if os.path.exists(path):
        os.remove(path)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = DELETE;")
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("""
        CREATE TABLE substation_circuit_inventory (
            substation_name TEXT NOT NULL,
            municipality_district TEXT NOT NULL,
            year_month TEXT NOT NULL,
            alpine_overhead_km REAL NOT NULL,
            valley_overhead_km REAL NOT NULL,
            urban_cable_km REAL NOT NULL,
            primary_voltage_kv INTEGER NOT NULL,
            PRIMARY KEY (substation_name, year_month)
        )
    """)
    cur.execute("""
        CREATE TABLE scada_monthly_trips (
            substation_name TEXT NOT NULL,
            year_month TEXT NOT NULL,
            total_breaker_trips INTEGER NOT NULL,
            momentary_reclose_trips INTEGER NOT NULL,
            sustained_fault_trips INTEGER NOT NULL,
            scada_telemetry_uptime_pct REAL NOT NULL,
            PRIMARY KEY (substation_name, year_month)
        )
    """)
    cur.execute("""
        CREATE TABLE oms_adms_fault_tickets (
            ticket_id TEXT PRIMARY KEY,
            substation_name TEXT NOT NULL,
            event_timestamp TEXT NOT NULL,
            feeder_class TEXT NOT NULL,
            source_system TEXT NOT NULL,
            duration_val REAL NOT NULL,
            customers_affected INTEGER NOT NULL,
            cause_group TEXT NOT NULL
        )
    """)
    cur.executemany(
        "INSERT INTO substation_circuit_inventory VALUES (?, ?, ?, ?, ?, ?, ?)",
        data["inv_rows"],
    )
    cur.executemany(
        "INSERT INTO scada_monthly_trips VALUES (?, ?, ?, ?, ?, ?)",
        data["scada_rows"],
    )
    cur.executemany(
        "INSERT INTO oms_adms_fault_tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        data["ticket_rows"],
    )
    cur.execute("CREATE INDEX idx_tkt_sub_ts ON oms_adms_fault_tickets(substation_name, event_timestamp)")
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()


def _write_csv_dicts(path, rows, fieldnames, delimiter=","):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _write_csv_tuples(path, rows, header):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def build_pack(out_dir=None, zip_path=None, seed=world.SEED):
    if out_dir is None:
        out_dir = os.path.join(TASK_DIR, "target")
    os.makedirs(out_dir, exist_ok=True)
    # Remove any stray files inside out_dir
    for fn in os.listdir(out_dir):
        fp = os.path.join(out_dir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    data = world.build_world_records(seed)

    # 1. SQLite database
    _write_sqlite(os.path.join(out_dir, "stnb_grid_operations.sqlite"), data)

    # 2. Pre-rollout 2022-2023 work orders CSV
    _write_csv_dicts(
        os.path.join(out_dir, "work_order_dispatch_archive_2022_2023.csv"),
        data["wo_2223"],
        ["work_order_id", "dispatch_date", "depot_name", "feeder_class",
         "crew_hours_actual", "wind_gust_kmh", "snow_load_mm", "customers_out",
         "rfi_kit_used", "closure_status"],
    )

    # 3. 2024-2026 append-only NDJSON work-order revision stream
    with open(os.path.join(out_dir, "work_order_dispatch_revisions_2024_2026.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for rec in data["wo_2426_events"]:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # 4. Large messy CSV #1: field crew timesheets (>35k rows)
    _write_csv_dicts(
        os.path.join(out_dir, "field_crew_timesheets_2022_2026.csv"),
        data["timesheet_rows"],
        ["timesheet_id", "entry_revision", "depot_name", "year_month", "week_of_month",
         "shift_tier", "crew_squad", "depot_fte_allocated", "total_paid_crew_hrs",
         "emergency_restoration_available_hrs", "planned_maintenance_and_overhead_hrs",
         "payroll_posted_date"],
    )

    # 5. Large messy CSV #2: hourly weather & feeder load (43,824 rows, kVA -> MW cutover)
    _write_csv_tuples(
        os.path.join(out_dir, "feeder_hourly_weather_load_2022_2026.csv"),
        data["weather_rows"],
        ["obs_timestamp_utc", "weather_station", "air_temperature_c", "wind_gust_kmh",
         "snow_water_eq_mm", "system_load_val", "load_unit", "power_factor"],
    )

    # 6. Tab-separated monthly depot roster transfers (2021-12 + 2022-01..2026-12)
    _write_csv_dicts(
        os.path.join(out_dir, "depot_roster_transfers_2022_2026.tsv"),
        data["roster_rows"],
        ["year_month", "depot_name", "opening_fte", "external_hires", "external_departures",
         "internal_transfers_in", "internal_transfers_out", "closing_fte", "hr_extract_date"],
        delimiter="\t",
    )

    # 7. Austrian shift calendar CSV
    _write_csv_dicts(
        os.path.join(out_dir, "austrian_shift_calendar_2022_2028.csv"),
        data["cal_rows"],
        ["year_month", "calendar_days", "styria_public_holidays", "net_working_days",
         "weekend_standby_shifts", "seasonal_leave_tier"],
    )

    # 8. IT systems changeover bulletin TXT
    docs.write_cutover_notes(os.path.join(out_dir, "it_systems_changeover_bulletin_2025.txt"))

    # 9. 4-sheet 2028 operating plan XLSX
    docs.write_operating_plan_xlsx(os.path.join(out_dir, "stnb_2028_network_and_roster_plan.xlsx"), data)

    # 10. Governing standard PDF (LibreOffice Writer)
    docs.write_governing_pdf(os.path.join(out_dir, "stnb_2028_mutual_aid_trigger_standard.pdf"))

    # 11. Distractor #1: EAG PV feed-in tariff settlements XLSX
    docs.write_distractor_pv_xlsx(os.path.join(out_dir, "pv_feedin_tariff_settlements_2026.xlsx"), seed)

    # 12. Distractor #2: 110 kV transformer DGA oil assays JSON
    docs.write_distractor_dga_json(os.path.join(out_dir, "transformer_dissolved_gas_lab_assays_2026.json"), seed)

    # Set distinct deterministic pre-as-of mtimes on every file
    for fn, stamp in FILE_STAMPS.items():
        fp = os.path.join(out_dir, fn)
        ts = stamp.timestamp()
        os.utime(fp, (ts, ts))

    if zip_path:
        postprocess.zip_folder(out_dir, zip_path, zone="Europe/Vienna")

    return data


if __name__ == "__main__":
    target_dir = os.path.join(TASK_DIR, "target")
    target_zip = os.path.join(TASK_DIR, "target.zip")
    build_pack(target_dir, target_zip, world.SEED)
    print(f"Built 12-file pack under {target_dir} and cut {target_zip}")
