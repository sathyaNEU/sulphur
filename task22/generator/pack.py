#!/usr/bin/env python3
"""Serialize all 12 input pack files under target/ and cut target.zip cleanly (byte-identical)."""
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

# Distinct per-file issuer modification timestamps (all strictly <= 2026-06-14 < as_of 2026-06-15)
FILE_MTIMES = {
    "gridpulse_migration_release_note.txt":           "2023-06-19T14:22:08+03:00",
    "bto_asset_registry.sqlite":                      "2026-02-09T11:14:32+02:00",
    "grid_110kv_bay_protection_register.xml":         "2026-02-12T16:40:18+02:00",
    "county_winter_weather_2021_2025.tsv":            "2026-02-17T09:53:44+02:00",
    "feeder_annual_outages_2021_2025.csv":            "2026-02-20T13:27:10+02:00",
    "der_inverter_reverse_flow_2022_2025.jsonl":      "2026-02-22T08:11:54+02:00",
    "substation_weekly_der_outages_2022_2025.csv":    "2026-02-24T17:04:26+02:00",
    "grid_110kv_bay_contingencies_2023_2025.csv":     "2026-02-26T15:39:12+02:00",
    "nordbalt_hvdc_market_flows_2022_2025.json":      "2026-03-06T12:18:40+02:00",
    "vilnius_kaunas_chp_district_heating_2022_2025.xlsx": "2026-03-14T16:41:09+02:00",
    "bto_2028_adequacy_standard.pdf":                 "2026-05-18T14:15:37+03:00",
    "bto_2028_adequacy_plan.xlsx":                    "2026-06-04T15:32:18+03:00",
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
        CREATE TABLE bays_110kv (
            bay_id TEXT PRIMARY KEY,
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
    # Insert in realistic non-alphabetical order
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
    bay_rows = sorted(bw["bays"], key=lambda r: (r["commissioned_year"], r["rated_mva"], r["bay_id"]))
    cur.executemany(
        "INSERT INTO bays_110kv VALUES (?, ?, ?, ?, ?)",
        [(r["bay_id"], r["legacy_dms_code"], r["parent_bus_id"], r["county"], r["commissioned_year"]) for r in bay_rows],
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


def _write_xml_protection_register(path, bw):
    root = ET.Element("bto_110kv_protection_register", {
        "operator": "Baltijos Tinklo Operavimas AB",
        "network": "Lithuania-110kV-Transmission",
        "effective_date": "2025-12-31",
        "bus_count": str(len(bw["buses"])),
        "protection_bay_count": str(len(bw["bays"])),
    })
    bays_el = ET.SubElement(root, "protection_bays")
    for bay in bw["bays_xml"]:
        ET.SubElement(bays_el, "bay", {
            "bay_id": bay["bay_id"],
            "parent_bus_id": bay["parent_bus_id"],
            "bay_class": bay["bay_class"],
            "county": bay["county"],
            "rated_mva": f"{bay['rated_mva']:.1f}",
            "relay_generation": bay["relay_generation"],
            "commissioned_year": str(bay["commissioned_year"]),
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


def _apply_mtimes(target_dir):
    for fn, iso_ts in FILE_MTIMES.items():
        fp = os.path.join(target_dir, fn)
        if os.path.exists(fp):
            ts = dt.datetime.fromisoformat(iso_ts).timestamp()
            os.utime(fp, (ts, ts))


def build_pack(target_dir, zip_path=None, seed=core.SEED_DEFAULT):
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    bw = world.build_world(seed=seed)

    # 1. SQLite registry
    _write_sqlite(os.path.join(target_dir, "bto_asset_registry.sqlite"), bw)

    # 2. Step 1 annual feeder outages CSV (12,000 rows) + winter weather TSV (12,000 rows)
    _write_csv(
        os.path.join(target_dir, "feeder_annual_outages_2021_2025.csv"),
        bw["f_annual_rows"],
        ["record_id", "asset_code", "calendar_year", "outage_energy_val", "energy_unit",
         "interruption_count", "source_system", "export_stamp"],
    )
    _write_csv(
        os.path.join(target_dir, "county_winter_weather_2021_2025.tsv"),
        bw["f_weather_rows"],
        ["obs_key", "feeder_id", "county", "calendar_year", "winter_wind_icing_idx",
         "peak_gust_ms", "freezing_rain_hours", "station_network"],
        delimiter="\t",
    )

    # 3. Step 2 large messy CSV #1 (30,720 weekly rows) + NDJSON inverter log (~9,860 lines)
    _write_csv(
        os.path.join(target_dir, "substation_weekly_der_outages_2022_2025.csv"),
        bw["sub_weekly_rows"],
        ["telemetry_seq", "asset_code", "year_month", "week_period", "period_start_date",
         "period_end_date", "outage_severity_val", "severity_unit", "weather_load_idx",
         "source_system", "pull_date"],
    )
    _write_jsonl(os.path.join(target_dir, "der_inverter_reverse_flow_2022_2025.jsonl"), bw["ndjson_records"])

    # 4. Step 3 large messy CSV #2 (24,000 bay-winter rows) + XML 110 kV protection register (8,000 bays)
    _write_csv(
        os.path.join(target_dir, "grid_110kv_bay_contingencies_2023_2025.csv"),
        bw["bay_winter_rows"],
        ["event_record_id", "winter_year", "peak_cycle_ts", "asset_code", "bay_peak_load_val",
         "load_unit", "winter_ice_load_idx", "contingency_severity_tier", "severity_code",
         "source_system", "export_date"],
    )
    _write_xml_protection_register(os.path.join(target_dir, "grid_110kv_bay_protection_register.xml"), bw)

    # 5. Documents & Workbooks
    docs.write_standard_pdf(os.path.join(target_dir, "bto_2028_adequacy_standard.pdf"))
    docs.write_migration_note_txt(os.path.join(target_dir, "gridpulse_migration_release_note.txt"))
    docs.write_adequacy_plan_xlsx(os.path.join(target_dir, "bto_2028_adequacy_plan.xlsx"), bw)

    # 6. Two authentic unlabelled Baltic energy distractors (JSON + XLSX)
    _write_nordbalt_json(os.path.join(target_dir, "nordbalt_hvdc_market_flows_2022_2025.json"), bw)
    docs.write_chp_distractor_xlsx(os.path.join(target_dir, "vilnius_kaunas_chp_district_heating_2022_2025.xlsx"), bw)

    # 7. Distinct per-file timestamps + zip
    _apply_mtimes(target_dir)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, prefix="target/", zone="Europe/Vilnius")
    return bw


if __name__ == "__main__":
    task_dir = os.path.abspath(os.path.join(HERE, ".."))
    tdir = os.path.join(task_dir, "target")
    zpath = os.path.join(task_dir, "target.zip")
    build_pack(tdir, zpath)
    print(f"Cut {len(os.listdir(tdir))} files into {tdir} and {zpath}")
