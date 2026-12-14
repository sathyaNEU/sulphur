#!/usr/bin/env python3
"""Serialize all 12 input pack files under target/ and cut target.zip cleanly (byte-identical) for Arch 17."""
import csv
import datetime as dt
import json
import os
import shutil
import sqlite3
import sys
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import docs  # noqa: E402
import postprocess  # noqa: E402
import world  # noqa: E402

VILNIUS_TZ = ZoneInfo("Europe/Vilnius")

# Distinct per-file issuer modification timestamps for non-container exports (all strictly <= 2026-06-14 < as_of 2026-06-15).
# PDF and XLSX container files automatically take their own internal modified timestamp via postprocess.own_mtimes().
EXPORT_MTIMES = {
    "gridpulse_migration_release_note.txt":               dt.datetime(2023, 6, 19, 11, 22, 8, tzinfo=dt.timezone.utc),
    "bto_asset_registry.sqlite":                          dt.datetime(2026, 2, 9, 9, 14, 32, tzinfo=dt.timezone.utc),
    "grid_110kv_corridor_register.xml":                   dt.datetime(2026, 2, 12, 14, 40, 18, tzinfo=dt.timezone.utc),
    "county_winter_weather_2021_2025.tsv":                dt.datetime(2026, 2, 17, 7, 53, 44, tzinfo=dt.timezone.utc),
    "feeder_annual_outages_2021_2025.csv":                dt.datetime(2026, 2, 20, 11, 27, 10, tzinfo=dt.timezone.utc),
    "der_inverter_reverse_flow_2022_2025.jsonl":          dt.datetime(2026, 2, 22, 6, 11, 54, tzinfo=dt.timezone.utc),
    "substation_weekly_der_outages_2022_2025.csv":        dt.datetime(2026, 2, 24, 15, 4, 26, tzinfo=dt.timezone.utc),
    "grid_110kv_corridor_contingencies_2022_2025.csv":    dt.datetime(2026, 2, 26, 13, 39, 12, tzinfo=dt.timezone.utc),
    "nordbalt_hvdc_market_flows_2022_2025.json":          dt.datetime(2026, 3, 6, 10, 18, 40, tzinfo=dt.timezone.utc),
}


def _write_sqlite(db_path, bw):
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript("""
        PRAGMA journal_mode = DELETE;
        PRAGMA page_size = 4096;
        CREATE TABLE feeders (
            feeder_id TEXT PRIMARY KEY,
            legacy_dms_code TEXT NOT NULL UNIQUE,
            feeder_class TEXT NOT NULL,
            county TEXT NOT NULL,
            line_km REAL NOT NULL,
            served_customers INTEGER NOT NULL,
            commissioned_year INTEGER NOT NULL
        );
        CREATE TABLE substations (
            substation_id TEXT PRIMARY KEY,
            legacy_dms_code TEXT NOT NULL UNIQUE,
            substation_class TEXT NOT NULL,
            county TEXT NOT NULL,
            rated_mva REAL NOT NULL,
            der_interconnected_mw REAL NOT NULL,
            primary_kv INTEGER NOT NULL
        );
        CREATE TABLE buses_110kv (
            bus_id TEXT PRIMARY KEY,
            legacy_dms_code TEXT NOT NULL UNIQUE,
            county TEXT NOT NULL,
            voltage_kv INTEGER NOT NULL,
            thermal_rating_mw REAL NOT NULL,
            commissioned_year INTEGER NOT NULL
        );
        CREATE TABLE corridors_110kv (
            corridor_id TEXT PRIMARY KEY,
            legacy_dms_code TEXT NOT NULL UNIQUE,
            parent_bus_id TEXT NOT NULL,
            county TEXT NOT NULL,
            commissioned_year INTEGER NOT NULL
        );
        CREATE TABLE schema_cutover_log (
            system_version TEXT PRIMARY KEY,
            effective_from TEXT NOT NULL,
            effective_to TEXT NOT NULL,
            outage_energy_unit TEXT NOT NULL,
            unit_divisor_to_mwh REAL NOT NULL,
            power_load_unit TEXT NOT NULL,
            load_divisor_to_mw REAL NOT NULL,
            timestamp_tz TEXT NOT NULL,
            asset_id_scheme TEXT NOT NULL,
            change_ticket TEXT NOT NULL
        );
    """)
    f_rows = sorted(bw["feeders"], key=lambda r: (r["commissioned_year"], r["line_km"], r["feeder_id"]))
    cur.executemany(
        "INSERT INTO feeders VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(r["feeder_id"], r["legacy_dms_code"], r["feeder_class"], r["county"],
          r["line_km"], r["served_customers"], r["commissioned_year"]) for r in f_rows],
    )
    s_rows = sorted(bw["substations"], key=lambda r: (r["der_interconnected_mw"], r["substation_id"]))
    cur.executemany(
        "INSERT INTO substations VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(r["substation_id"], r["legacy_dms_code"], r["substation_class"], r["county"],
          r["rated_mva"], r["der_interconnected_mw"], r["primary_kv"]) for r in s_rows],
    )
    b_rows = sorted(bw["buses"], key=lambda r: (r["commissioned_year"], r["thermal_rating_mw"], r["bus_id"]))
    cur.executemany(
        "INSERT INTO buses_110kv VALUES (?, ?, ?, ?, ?, ?)",
        [(r["bus_id"], r["legacy_dms_code"], r["county"], r["voltage_kv"],
          r["thermal_rating_mw"], r["commissioned_year"]) for r in b_rows],
    )
    c_rows = sorted(bw["corridors"], key=lambda r: (r["commissioned_year"], r["corridor_length_km"], r["corridor_id"]))
    cur.executemany(
        "INSERT INTO corridors_110kv VALUES (?, ?, ?, ?, ?)",
        [(r["corridor_id"], r["legacy_dms_code"], r["parent_bus_id"], r["county"], r["commissioned_year"]) for r in c_rows],
    )
    cur.executemany(
        "INSERT INTO schema_cutover_log VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("DMS-Legacy", "2016-01-01", "2023-06-30", "kWh", 1000.0, "kW", 1000.0, "Europe/Vilnius", "legacy_dms_code", "CHG-2023-0701-GP4"),
            ("GridPulse v4", "2023-07-01", "2026-06-15", "MWh", 1.0, "MW", 1.0, "UTC", "canonical_id", "CHG-2023-0701-GP4"),
        ],
    )
    conn.commit()
    conn.close()


def _write_csv(path, rows, fieldnames, delimiter=","):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, delimiter=delimiter, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _write_xml_corridor_register(path, bw):
    root = ET.Element("bto_110kv_corridor_register", {
        "operator": "Baltijos Tinklo Operavimas AB",
        "network": "Lithuania-110kV-Transmission",
        "effective_date": "2025-12-31",
        "bus_count": str(len(bw["buses"])),
        "corridor_count": str(len(bw["corridors"])),
    })
    corrs_el = ET.SubElement(root, "corridors")
    for corr in bw["corridors_xml"]:
        ET.SubElement(corrs_el, "corridor", {
            "corridor_id": corr["corridor_id"],
            "parent_bus_id": corr["parent_bus_id"],
            "corridor_class": corr["corridor_class"],
            "county": corr["county"],
            "corridor_length_km": f"{corr['corridor_length_km']:.2f}",
            "rated_mva": f"{corr['rated_mva']:.1f}",
            "conductor_type": corr["conductor_type"],
            "commissioned_year": str(corr["commissioned_year"]),
        })
    ET.indent(root, space="  ")
    tree = ET.ElementTree(root)
    with open(path, "wb") as fh:
        tree.write(fh, encoding="utf-8", xml_declaration=True)
        fh.write(b"\n")


def _write_jsonl(path, records):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")


def _write_nordbalt_json(path, bw):
    payload = {
        "source": "Litgrid / Nord Pool Baltic Cross-Border Exchange Bulletin",
        "interconnector": "NordBalt 700 MW HVDC (Klaipeda LT - Nybro SE4)",
        "compiled_by": world.PERSONAS["market_analyst"],
        "compiled_date": "2026-03-06",
        "coverage": "2022-01-01 to 2025-12-31",
        "daily_flows": bw["nordbalt_days"],
    }
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def build_pack(target_dir, zip_path=None, seed=core.SEED_DEFAULT):
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    bw = world.build_world(seed=seed)

    # 1. SQLite registry
    _write_sqlite(os.path.join(target_dir, "bto_asset_registry.sqlite"), bw)

    # 2. Step 1 annual feeder outages + Q4-committed transfer loading CSV (12,000 rows) + weather TSV (12,000 rows)
    _write_csv(
        os.path.join(target_dir, "feeder_annual_outages_2021_2025.csv"),
        bw["f_annual_rows"],
        ["record_id", "asset_code", "calendar_year", "annual_outage_val", "energy_unit",
         "q4_committed_transfer_load_val", "load_unit", "interruption_count", "source_system", "export_stamp"],
    )
    _write_csv(
        os.path.join(target_dir, "county_winter_weather_2021_2025.tsv"),
        bw["f_weather_rows"],
        ["obs_key", "feeder_id", "county", "calendar_year", "winter_wind_icing_idx",
         "peak_gust_ms", "freezing_rain_hours", "station_network"],
        delimiter="\t",
    )

    # 3. Step 2 large messy CSV #1 (30,720 weekly rows) + NDJSON inverter log (~9,850 lines)
    _write_csv(
        os.path.join(target_dir, "substation_weekly_der_outages_2022_2025.csv"),
        bw["sub_weekly_rows"],
        ["telemetry_seq", "asset_code", "year_month", "week_period", "period_start_date",
         "period_end_date", "outage_severity_val", "severity_unit", "weather_load_idx",
         "source_system", "pull_date"],
    )
    _write_jsonl(os.path.join(target_dir, "der_inverter_reverse_flow_2022_2025.jsonl"), bw["ndjson_records"])

    # 4. Step 3 large messy CSV #2 (15,360 monthly corridor rows) + XML 110 kV corridor register (320 corridors)
    _write_csv(
        os.path.join(target_dir, "grid_110kv_corridor_contingencies_2022_2025.csv"),
        bw["corridor_monthly_rows"],
        ["corridor_record_id", "year_month", "peak_cycle_ts", "asset_code", "outage_energy_val",
         "energy_unit", "corridor_peak_load_val", "load_unit", "monthly_weather_idx",
         "source_system", "export_date"],
    )
    _write_xml_corridor_register(os.path.join(target_dir, "grid_110kv_corridor_register.xml"), bw)

    # 5. Documents & Workbooks
    docs.write_standard_pdf(os.path.join(target_dir, "bto_2028_adequacy_standard.pdf"))
    docs.write_migration_note_txt(os.path.join(target_dir, "gridpulse_migration_release_note.txt"))
    docs.write_adequacy_plan_xlsx(os.path.join(target_dir, "bto_2028_adequacy_plan.xlsx"), bw)

    # 6. Two authentic unlabelled Baltic energy distractors (JSON + XLSX)
    _write_nordbalt_json(os.path.join(target_dir, "nordbalt_hvdc_market_flows_2022_2025.json"), bw)
    docs.write_chp_distractor_xlsx(os.path.join(target_dir, "vilnius_kaunas_chp_district_heating_2022_2025.xlsx"), bw)

    # 7. Distinct per-file timestamps (containers from own headers, exports from EXPORT_MTIMES) + zip
    postprocess.own_mtimes(target_dir, EXPORT_MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, prefix="target/", zone="Europe/Vilnius")
    return bw


if __name__ == "__main__":
    task_dir = os.path.abspath(os.path.join(HERE, ".."))
    bw = build_pack(os.path.join(task_dir, "target"), os.path.join(task_dir, "target.zip"))
    print("pack.py OK: 12 files written to task22/target/ and task22/target.zip")
