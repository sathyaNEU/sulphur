#!/usr/bin/env python3
"""task22/generator/world.py -- Architecture 18 operational data generator.

Imports simulate_step1, simulate_step2, simulate_step3 directly from core.py
(seed 22181) and writes the 9 operational, telemetry, register, meteorological,
and wholesale bulk-energy files into task22/target/ with zero drift against
core.py and authentic New Zealand South Island EDB operational structure.
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
REPO_ROOT = TASK_DIR.parent
WRITERS_DIR = REPO_ROOT / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

sys.path.insert(0, str(GEN_DIR))
sys.path.insert(0, str(WRITERS_DIR))

import core  # noqa: E402
import postprocess  # noqa: E402

CUTOVER_MONTH = "2024-04"

# Geographically coherent Canterbury & North Otago districts paired with NIWA stations
PLAINS_DISTRICTS = [
    ("Ashburton", "ASH", "NIWA-Ashburton-Aero"),
    ("Selwyn", "SLW", "NIWA-Darfield"),
    ("Waimakariri", "WMK", "NIWA-Rangiora"),
    ("Mid-Canterbury", "MCT", "NIWA-Lincoln-Broadfield"),
]
COASTAL_DISTRICTS = [
    ("Timaru", "TIM", "NIWA-Timaru-Aero"),
    ("Waimate", "WMT", "NIWA-Waimate"),
    ("Waitaki-Oamaru", "OAM", "NIWA-Oamaru-Aero"),
    ("Hurunui-Coastal", "HUR", "NIWA-Waipara-West"),
]
FOOTHILLS_DISTRICTS = [
    ("Timaru", "TIM", "NIWA-Timaru-Aero"),
    ("Waimate", "WMT", "NIWA-Waimate"),
    ("Waitaki-Oamaru", "OAM", "NIWA-Oamaru-Aero"),
    ("Mackenzie-Foothills", "MCK", "NIWA-Fairlie"),
    ("Hurunui-Coastal", "HUR", "NIWA-Waipara-West"),
]
IND_SUB_DISTRICTS = [
    ("Rolleston", "RLS", "NIWA-Darfield"),
    ("Ashburton", "ASH", "NIWA-Ashburton-Aero"),
    ("Timaru", "TIM", "NIWA-Timaru-Aero"),
    ("Waitaki-Oamaru", "OAM", "NIWA-Oamaru-Aero"),
]
SUB_MIX_DISTRICTS = [
    ("Rangiora", "RNG", "NIWA-Rangiora"),
    ("Kaiapoi", "KAI", "NIWA-Rangiora"),
    ("Hornby", "HRN", "NIWA-Lincoln-Broadfield"),
    ("Temuka", "TMK", "NIWA-Timaru-Aero"),
]


def _fy_months(start_ym, count):
    y, m = int(start_ym[:4]), int(start_ym[5:7])
    out = []
    for _ in range(count):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def _unique_codes(rng, n, lo, hi):
    vals = rng.choice(np.arange(lo, hi), size=n, replace=False)
    return [int(v) for v in vals]


def _make_asset_catalog(seed):
    rng = np.random.default_rng(seed + 8818)

    # 240 11 kV feeders: 120 Plains Rural, 120 Coastal Mixed (mixed non-sequential shapes)
    f_nums = _unique_codes(rng, 240, 1013, 9871)
    f_leg_nums = _unique_codes(rng, 240, 2104, 8992)
    feeder_shapes = [
        lambda dcode, num: f"FDR-{dcode}-{num}",
        lambda dcode, num: f"F11.{dcode}.{num}",
        lambda dcode, num: f"WC11-{dcode}{num}",
    ]
    feeders = []
    for idx in range(240):
        is_plains = idx < core.S1_N_CLASS
        cname = "Plains Rural" if is_plains else "Coastal Mixed"
        pool = PLAINS_DISTRICTS if is_plains else COASTAL_DISTRICTS
        dname, dcode, station = pool[int(rng.integers(0, len(pool)))]
        shape_fn = feeder_shapes[int(rng.integers(0, len(feeder_shapes)))]
        fid = shape_fn(dcode, f_nums[idx])
        leg_id = f"CG2-F{f_leg_nums[idx]}"
        length_km = round(float(rng.uniform(14.2, 68.7) if is_plains else rng.uniform(9.8, 52.4)), 2)
        comm_fy = f"FY{int(rng.integers(1984, 2020))}"
        feeders.append({
            "class_key": "plains" if is_plains else "coastal",
            "class_idx": idx if is_plains else idx - core.S1_N_CLASS,
            "feeder_id": fid,
            "legacy_feeder_id": leg_id,
            "feeder_class": cname,
            "district": dname,
            "niwa_station": station,
            "length_km": length_km,
            "commissioned_fy": comm_fy,
        })

    # 240 33/11 kV zone substations: 120 Industrial Baseload, 120 Suburban Mixed
    s_nums = _unique_codes(rng, 240, 117, 9643)
    s_leg_nums = _unique_codes(rng, 240, 1409, 8841)
    sub_shapes = [
        lambda dcode, num: f"ZSS-{dcode}-{num:04d}",
        lambda dcode, num: f"S33.{dcode}.{num:04d}",
        lambda dcode, num: f"ZN-{dcode}{num:04d}",
    ]
    substations = []
    for idx in range(240):
        is_ind = idx < core.S2_N_CLASS
        cname = "Industrial Baseload" if is_ind else "Suburban Mixed"
        pool = IND_SUB_DISTRICTS if is_ind else SUB_MIX_DISTRICTS
        dname, dcode, station = pool[int(rng.integers(0, len(pool)))]
        shape_fn = sub_shapes[int(rng.integers(0, len(sub_shapes)))]
        sid = shape_fn(dcode, s_nums[idx])
        leg_id = f"CG2-S{s_leg_nums[idx]}"
        rated_mva = float(rng.choice([45.0, 50.0, 60.0, 75.0]) if is_ind else rng.choice([45.0, 50.0, 60.0]))
        comm_fy = f"FY{int(rng.integers(1978, 2018))}"
        substations.append({
            "class_key": "ind" if is_ind else "sub",
            "class_idx": idx if is_ind else idx - core.S2_N_CLASS,
            "substation_id": sid,
            "legacy_substation_id": leg_id,
            "substation_class": cname,
            "district": dname,
            "niwa_station": station,
            "rated_mva": rated_mva,
            "commissioned_fy": comm_fy,
        })

    # 160 regional 66 kV / 11 kV circuits: 80 Canterbury Plains, 80 Foothills and Coastal
    c_nums = _unique_codes(rng, 160, 108, 9477)
    circ_shapes = [
        lambda dcode, num: f"CKT-{dcode}-{num}",
        lambda dcode, num: f"ST66.{dcode}.{num}",
        lambda dcode, num: f"LN-{dcode}{num}",
    ]
    conductors = ["ACSR_DOG", "ACSR_WOLF", "AAAC_NEON", "ACSR_PANTHER", "AAAC_OXYGEN"]
    circuits = []
    for idx in range(160):
        is_plains = idx < core.S3_N_CIRCUITS_ZONE
        zname = "Canterbury Plains" if is_plains else "Foothills and Coastal"
        pool = PLAINS_DISTRICTS if is_plains else FOOTHILLS_DISTRICTS
        dname, dcode, station = pool[int(rng.integers(0, len(pool)))]
        shape_fn = circ_shapes[int(rng.integers(0, len(circ_shapes)))]
        cid = shape_fn(dcode, c_nums[idx])
        voltage_kv = 66 if cid.startswith("ST66.") else int(rng.choice([66, 11], p=[0.65, 0.35]))
        span_km = round(float(rng.uniform(11.4, 74.6)), 2)
        cond = str(rng.choice(conductors))
        circuits.append({
            "zone_key": "plains" if is_plains else "foothills",
            "zone_idx": idx if is_plains else idx - core.S3_N_CIRCUITS_ZONE,
            "circuit_id": cid,
            "zone": zname,
            "district": dname,
            "voltage_kv": voltage_kv,
            "route_km": span_km,
            "conductor_type": cond,
        })

    return feeders, substations, circuits


def _write_sqlite_registry(target_dir, feeders, substations, seed):
    rng = np.random.default_rng(seed + 8821)
    db_path = target_dir / "wcgl_network_assets.sqlite"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE feeders (
            feeder_id TEXT PRIMARY KEY,
            legacy_feeder_id TEXT NOT NULL UNIQUE,
            feeder_class TEXT NOT NULL,
            district TEXT NOT NULL,
            length_km REAL NOT NULL,
            commissioned_fy TEXT NOT NULL
        );
        CREATE TABLE substations (
            substation_id TEXT PRIMARY KEY,
            legacy_substation_id TEXT NOT NULL UNIQUE,
            substation_class TEXT NOT NULL,
            district TEXT NOT NULL,
            rated_mva REAL NOT NULL,
            commissioned_fy TEXT NOT NULL
        );
        CREATE TABLE zones (
            zone TEXT PRIMARY KEY,
            icp_count INTEGER NOT NULL,
            circuit_count INTEGER NOT NULL,
            control_center TEXT NOT NULL
        );
        CREATE TABLE scada_cutover_log (
            system_name TEXT PRIMARY KEY,
            effective_from TEXT NOT NULL,
            effective_to TEXT,
            energy_unit TEXT NOT NULL,
            power_unit TEXT NOT NULL,
            duration_unit TEXT NOT NULL,
            notes TEXT NOT NULL
        );
    """)

    f_order = rng.permutation(len(feeders))
    for i in f_order:
        f = feeders[int(i)]
        cur.execute(
            "INSERT INTO feeders VALUES (?, ?, ?, ?, ?, ?)",
            (f["feeder_id"], f["legacy_feeder_id"], f["feeder_class"], f["district"], f["length_km"], f["commissioned_fy"]),
        )

    s_order = rng.permutation(len(substations))
    for i in s_order:
        s = substations[int(i)]
        cur.execute(
            "INSERT INTO substations VALUES (?, ?, ?, ?, ?, ?)",
            (s["substation_id"], s["legacy_substation_id"], s["substation_class"], s["district"], s["rated_mva"], s["commissioned_fy"]),
        )

    cur.executemany(
        "INSERT INTO zones VALUES (?, ?, ?, ?)",
        [
            ("Canterbury Plains", 78420, 80, "Ashburton-Rolleston Dispatch"),
            ("Foothills and Coastal", 61940, 80, "Timaru-Oamaru Dispatch"),
        ],
    )
    cur.executemany(
        "INSERT INTO scada_cutover_log VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            ("CanterGrid v2", "2016-04-01", "2024-03-31", "kWh", "kW", "seconds", "Legacy telemetry historian prior to FY2024/25 migration"),
            ("GridCore-NZ", "2024-04-01", None, "MWh", "MW", "minutes", "Active enterprise SCADA and DMS platform from FY2024/25"),
        ],
    )
    conn.commit()
    conn.close()


def _write_step1_csv(target_dir, s1_raw, feeders, seed):
    rng = np.random.default_rng(seed + 8831)
    months = _fy_months("2021-04", core.S1_T)  # 60 NZ financial months: 2021-04 .. 2026-03
    rows = []
    rec_nums = _unique_codes(rng, len(feeders) * core.S1_T, 100412, 989411)
    k = 0
    for f in feeders:
        d = s1_raw[f["class_key"]]
        i = f["class_idx"]
        for t, ym in enumerate(months):
            y_mwh = float(d["Y"][i, t])
            x_mw = float(d["X"][i, t])
            is_legacy = ym < CUTOVER_MONTH
            asset_code = f["legacy_feeder_id"] if is_legacy else f["feeder_id"]
            if is_legacy:
                e_val = f"{y_mwh * 1000.0:.3f}"
                e_unit = "kWh"
                l_val = f"{x_mw * 1000.0:.3f}"
                l_unit = "kW"
                sys_name = "CanterGrid v2"
            else:
                e_val = f"{y_mwh:.6f}"
                e_unit = "MWh"
                l_val = f"{x_mw:.6f}"
                l_unit = "MW"
                sys_name = "GridCore-NZ"
            fy_year = int(ym[:4]) if int(ym[5:7]) >= 4 else int(ym[:4]) - 1
            fy_label = f"FY{fy_year}/{str(fy_year + 1)[-2:]}"
            exp_day = int(rng.integers(12, 17))
            rows.append((
                f"FTR-{rec_nums[k]}",
                asset_code,
                ym,
                fy_label,
                e_val,
                e_unit,
                l_val,
                l_unit,
                sys_name,
                f"2026-04-{exp_day:02d}",
            ))
            k += 1

    # Realistic ordering: sorted by fy_month with randomized asset sequence inside each month
    order = np.lexsort((rng.random(len(rows)), [r[2] for r in rows]))
    out_path = target_dir / "feeder_monthly_transfer_outages_2021_2026.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "record_id", "asset_code", "fy_month", "financial_year",
            "outage_energy", "energy_unit", "transfer_load", "load_unit",
            "scada_system", "export_date",
        ])
        for idx in order:
            w.writerow(rows[int(idx)])


def _write_step2_files(target_dir, s2_raw, substations, seed):
    rng = np.random.default_rng(seed + 8841)
    months = _fy_months("2018-04", core.S2_T)  # 96 NZ financial months: 2018-04 .. 2026-03
    n_sub = len(substations)
    n_semi = n_sub * core.S2_T * 2

    # 1. Semi-monthly thermal telemetry CSV (46,080 rows)
    semi_ids = _unique_codes(rng, n_semi, 102001, 998901)
    semi_rows = []
    k = 0
    for s in substations:
        d = s2_raw[s["class_key"]]
        i = s["class_idx"]
        for t, ym in enumerate(months):
            y_tot = float(d["Y"][i, t])
            w1 = float(rng.uniform(0.39, 0.61))
            y1 = round(y_tot * w1, 6)
            y2 = round(y_tot - y1, 6)
            # Ensure exact sum y1 + y2 == round(y_tot, 6) and strict positivity
            is_legacy = ym < CUTOVER_MONTH
            asset_code = s["legacy_substation_id"] if is_legacy else s["substation_id"]
            fy_year = int(ym[:4]) if int(ym[5:7]) >= 4 else int(ym[:4]) - 1
            fy_label = f"FY{fy_year}/{str(fy_year + 1)[-2:]}"
            for half_idx, (day_s, half_tag, y_half) in enumerate((("01", "H1", y1), ("16", "H2", y2))):
                if is_legacy:
                    e_str = f"{y_half * 1000.0:.3f}"
                    e_unit = "kWh"
                    sys_name = "CanterGrid v2"
                else:
                    e_str = f"{y_half:.6f}"
                    e_unit = "MWh"
                    sys_name = "GridCore-NZ"
                exp_day = int(rng.integers(14, 19))
                semi_rows.append((
                    f"ZST-{semi_ids[k]}",
                    asset_code,
                    ym,
                    fy_label,
                    f"{ym}-{day_s}",
                    half_tag,
                    e_str,
                    e_unit,
                    sys_name,
                    f"2026-04-{exp_day:02d}",
                ))
                k += 1

    semi_order = np.lexsort((rng.random(len(semi_rows)), [r[4] for r in semi_rows]))
    csv_path = target_dir / "substation_semimonthly_thermal_telemetry_2018_2026.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "telemetry_id", "asset_code", "fy_month", "financial_year",
            "period_start", "half_period", "outage_energy", "energy_unit",
            "scada_system", "export_date",
        ])
        for idx in semi_order:
            w.writerow(semi_rows[int(idx)])

    # 2. Append-only NDJSON monthly base-load settlement revisions (~32,500 lines)
    jsonl_entries = []
    for s in substations:
        d = s2_raw[s["class_key"]]
        i = s["class_idx"]
        for t, ym in enumerate(months):
            x_mw = float(d["X"][i, t])
            is_legacy = ym < CUTOVER_MONTH
            asset_code = s["legacy_substation_id"] if is_legacy else s["substation_id"]
            # Base settlement posting timestamp: 3-6 days into the following calendar month
            yy, mm = int(ym[:4]), int(ym[5:7])
            ny, nm = (yy + 1, 1) if mm == 12 else (yy, mm + 1)
            base_day = int(rng.integers(3, 7))
            base_hr = int(rng.integers(0, 23))
            base_min = int(rng.integers(0, 60))
            base_dt = dt.datetime(ny, nm, base_day, base_hr, base_min, 0, tzinfo=dt.timezone.utc)

            has_rev2 = bool(rng.random() < 0.4106)  # ~9,460 superseded provisional rev_1 rows
            if has_rev2:
                # Provisional rev_1 with realistic metering revision error (+/- 1.6% to 4.4%)
                pert = float(rng.choice([-1.0, 1.0]) * rng.uniform(0.016, 0.044))
                x_prov = max(1.0, x_mw * (1.0 + pert))
                rev2_dt = base_dt + dt.timedelta(days=int(rng.integers(4, 12)), minutes=int(rng.integers(7, 53)))
                jsonl_entries.append((
                    base_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    {
                        "asset_code": asset_code,
                        "fy_month": ym,
                        "revision_no": 1,
                        "settlement_status": "PROVISIONAL",
                        "base_load": round(x_prov * 1000.0, 3) if is_legacy else round(x_prov, 6),
                        "load_unit": "kW" if is_legacy else "MW",
                        "posted_utc": base_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "source_system": "CanterGrid v2" if is_legacy else "GridCore-NZ",
                    },
                ))
                jsonl_entries.append((
                    rev2_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    {
                        "asset_code": asset_code,
                        "fy_month": ym,
                        "revision_no": 2,
                        "settlement_status": "SETTLED",
                        "base_load": round(x_mw * 1000.0, 3) if is_legacy else round(x_mw, 6),
                        "load_unit": "kW" if is_legacy else "MW",
                        "posted_utc": rev2_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "source_system": "CanterGrid v2" if is_legacy else "GridCore-NZ",
                    },
                ))
            else:
                jsonl_entries.append((
                    base_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    {
                        "asset_code": asset_code,
                        "fy_month": ym,
                        "revision_no": 1,
                        "settlement_status": "SETTLED",
                        "base_load": round(x_mw * 1000.0, 3) if is_legacy else round(x_mw, 6),
                        "load_unit": "kW" if is_legacy else "MW",
                        "posted_utc": base_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "source_system": "CanterGrid v2" if is_legacy else "GridCore-NZ",
                    },
                ))

    jsonl_entries.sort(key=lambda pair: (pair[0], pair[1]["asset_code"], pair[1]["revision_no"]))
    jsonl_path = target_dir / "substation_load_settlement_revisions.jsonl"
    with open(jsonl_path, "w", encoding="utf-8") as fh:
        for _, obj in jsonl_entries:
            fh.write(json.dumps(obj, separators=(",", ":")) + "\n")


def _write_weather_tsv(target_dir, s1_raw, s2_raw, feeders, substations, seed):
    rng = np.random.default_rng(seed + 8851)
    m_s1 = _fy_months("2021-04", core.S1_T)
    m_s2 = _fy_months("2018-04", core.S2_T)
    rows = []
    for f in feeders:
        d = s1_raw[f["class_key"]]
        i = f["class_idx"]
        for t, ym in enumerate(m_s1):
            rows.append((
                f["feeder_id"],
                "11kV_FEEDER",
                f["district"],
                f["niwa_station"],
                ym,
                f"{float(d['W'][i, t]):.6f}",
                f"{float(d['W_extra'][i, t]):.6f}",
            ))
    for s in substations:
        d = s2_raw[s["class_key"]]
        i = s["class_idx"]
        for t, ym in enumerate(m_s2):
            rows.append((
                s["substation_id"],
                "33_11kV_SUBSTATION",
                s["district"],
                s["niwa_station"],
                ym,
                f"{float(d['W'][i, t]):.6f}",
                f"{float(d['W_extra'][i, t]):.6f}",
            ))

    order = np.lexsort((rng.random(len(rows)), [r[4] for r in rows]))
    tsv_path = target_dir / "niwa_canterbury_otago_weather_2020_2026.tsv"
    with open(tsv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "asset_id", "asset_layer", "district", "niwa_station",
            "fy_month", "wind_severity_idx", "frost_days_idx",
        ])
        for idx in order:
            w.writerow(rows[int(idx)])


def _write_step3_files(target_dir, s3_raw, circuits, seed):
    rng = np.random.default_rng(seed + 8861)

    # 1. XML circuit register (160 circuits carrying exact z1_circ as overhead_exposure_idx)
    root = ET.Element("SubtransmissionCircuitRegister")
    root.set("operator", "Waitaki-Canterbury Grid Lines Ltd")
    root.set("register_version", "FY2025-26-CLOSED")
    root.set("extracted_date", "2026-04-12")
    c_order = rng.permutation(len(circuits))
    circ_by_zone = {"plains": [], "foothills": []}
    for c in circuits:
        circ_by_zone[c["zone_key"]].append(c)
    for zkey in ("plains", "foothills"):
        circ_by_zone[zkey].sort(key=lambda c: c["zone_idx"])

    for idx in c_order:
        c = circuits[int(idx)]
        z1_val = float(s3_raw[c["zone_key"]]["z1_circ"][c["zone_idx"]])
        el = ET.SubElement(root, "Circuit")
        ET.SubElement(el, "circuit_id").text = c["circuit_id"]
        ET.SubElement(el, "zone").text = c["zone"]
        ET.SubElement(el, "district").text = c["district"]
        ET.SubElement(el, "voltage_kv").text = str(c["voltage_kv"])
        ET.SubElement(el, "route_km").text = f"{c['route_km']:.2f}"
        ET.SubElement(el, "conductor_type").text = c["conductor_type"]
        ET.SubElement(el, "overhead_exposure_idx").text = f"{z1_val:.6f}"

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    xml_path = target_dir / "subtransmission_circuit_register.xml"
    tree.write(str(xml_path), encoding="utf-8", xml_declaration=True)

    # 2. Regional restoration tickets CSV (30,800 rows: 28,000 UNPLANNED_CONTINGENCY + 2,800 PLANNED_MAINTENANCE)
    start_d = dt.date(2022, 4, 1)
    n_days = (dt.date(2026, 3, 31) - start_d).days + 1  # 1,461 days across FY2022/23..FY2025/26
    total_rows = 2 * core.S3_N_ZONE + 2800
    tkt_nums = _unique_codes(rng, total_rows, 110041, 997812)
    rows = []
    k = 0

    for zkey, zlabel in (("plains", "Canterbury Plains"), ("foothills", "Foothills and Coastal")):
        d = s3_raw[zkey]
        zcircs = circ_by_zone[zkey]
        day_offsets = rng.integers(0, n_days, size=core.S3_N_ZONE)
        for j in range(core.S3_N_ZONE):
            ev_date = start_d + dt.timedelta(days=int(day_offsets[j]))
            ev_iso = ev_date.strftime("%Y-%m-%d")
            is_legacy = ev_iso < "2024-04-01"
            cid = zcircs[int(d["circuit_idx"][j])]["circuit_id"]
            y_min = float(d["Y"][j])
            dur_str = f"{y_min * 60.0:.2f}" if is_legacy else f"{y_min:.4f}"
            dur_unit = "seconds" if is_legacy else "minutes"
            sys_name = "CanterGrid v2" if is_legacy else "GridCore-NZ"
            doy = ev_date.timetuple().tm_yday
            temp_c = 14.5 + 4.8 * float(np.cos(2.0 * np.pi * (doy - 15.0) / 365.25)) + 2.2 * float(d["Z_extra"][j])
            rows.append((
                f"RST-{ev_date.strftime('%y%m')}-{tkt_nums[k]}",
                ev_iso,
                cid,
                zlabel,
                "UNPLANNED_CONTINGENCY",
                f"{float(d['X'][j]):.6f}",
                f"{float(d['Z2'][j]):.6f}",
                f"{temp_c:.2f}",
                dur_str,
                dur_unit,
                sys_name,
            ))
            k += 1

        # 1,400 PLANNED_MAINTENANCE tickets per zone (excluded per DPP4 standard)
        pm_offsets = rng.integers(0, n_days, size=1400)
        pm_circs = rng.integers(0, core.S3_N_CIRCUITS_ZONE, size=1400)
        for j in range(1400):
            ev_date = start_d + dt.timedelta(days=int(pm_offsets[j]))
            ev_iso = ev_date.strftime("%Y-%m-%d")
            is_legacy = ev_iso < "2024-04-01"
            cid = zcircs[int(pm_circs[j])]["circuit_id"]
            pm_x = float(np.clip(rng.normal(2.25, 0.58), 0.70, 3.60))
            pm_z2 = float(np.clip(rng.normal(-0.35, 0.72), -2.1, 1.8))
            pm_ze = float(rng.normal(0.0, 0.95))
            doy = ev_date.timetuple().tm_yday
            pm_temp_c = 14.5 + 4.8 * float(np.cos(2.0 * np.pi * (doy - 15.0) / 365.25)) + 2.2 * pm_ze
            pm_min = float(np.clip(rng.normal(132.0 if zkey == "plains" else 144.0, 34.0), 42.0, 265.0))
            dur_str = f"{pm_min * 60.0:.2f}" if is_legacy else f"{pm_min:.4f}"
            dur_unit = "seconds" if is_legacy else "minutes"
            sys_name = "CanterGrid v2" if is_legacy else "GridCore-NZ"
            rows.append((
                f"RST-{ev_date.strftime('%y%m')}-{tkt_nums[k]}",
                ev_iso,
                cid,
                zlabel,
                "PLANNED_MAINTENANCE",
                f"{pm_x:.6f}",
                f"{pm_z2:.6f}",
                f"{pm_temp_c:.2f}",
                dur_str,
                dur_unit,
                sys_name,
            ))
            k += 1

    order = np.lexsort((rng.random(len(rows)), [r[1] for r in rows]))
    csv_path = target_dir / "regional_restoration_tickets_2022_2026.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "ticket_id", "event_date", "circuit_id", "zone", "event_category",
            "automation_coverage_idx", "storm_gust_idx", "ambient_temp_c",
            "restoration_duration", "duration_unit", "scada_system",
        ])
        for idx in order:
            w.writerow(rows[int(idx)])


def _write_distractors(target_dir, seed):
    rng = np.random.default_rng(seed + 8871)

    # Distractor 1: Transpower South Island GXP daily wholesale spot prices (JSON)
    gxps = [
        ("BEN2201", "Benmore 220 kV", "Waitaki Valley"),
        ("ISL2201", "Islington 220 kV", "Canterbury"),
        ("WTK0111", "Waitaki 110 kV", "North Otago"),
    ]
    start_d = dt.date(2024, 4, 1)
    n_days = (dt.date(2026, 3, 31) - start_d).days + 1  # 730 days x 3 GXPs = 2,190 records
    records = []
    base_price = 132.0
    for d_off in range(n_days):
        cur_d = start_d + dt.timedelta(days=d_off)
        doy = cur_d.timetuple().tm_yday
        # NZ Southern Hemisphere winter peak around June-August (days 150-240)
        seasonal = 38.0 * np.cos(2.0 * np.pi * (doy - 200.0) / 365.25)
        base_price = 0.86 * base_price + 0.14 * (128.0 + seasonal) + float(rng.normal(0.0, 14.5))
        base_price = float(np.clip(base_price, 28.0, 395.0))
        hvdc_flow = round(float(rng.uniform(4.2, 18.6)), 2)
        for code, name, reg in gxps:
            nodal_adj = {"BEN2201": -2.4, "ISL2201": 4.8, "WTK0111": -1.1}[code]
            p_mean = max(18.0, base_price + nodal_adj + float(rng.normal(0.0, 3.2)))
            p_peak = p_mean * float(rng.uniform(1.18, 1.56))
            records.append({
                "trading_date": cur_d.strftime("%Y-%m-%d"),
                "gxp_node": code,
                "gxp_name": name,
                "region": reg,
                "mean_spot_nzd_per_mwh": round(p_mean, 2),
                "peak_period_nzd_per_mwh": round(p_peak, 2),
                "hvdc_northward_flow_gwh": hvdc_flow,
            })

    json_path = target_dir / "transpower_gxp_spot_prices_2024_2026.json"
    payload = {
        "source": "Transpower NZ Wholesale Nodal Price Archive (South Island GXPs)",
        "currency": "NZD",
        "extracted_utc": "2026-04-22T02:14:00Z",
        "record_count": len(records),
        "daily_gxp_prices": records,
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Distractor 2: NZ South Island hydro catchment storage weekly archive (XLSX)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Waitaki Catchment Storage"
    navy = PatternFill("solid", fgColor="1E3A5F")
    zebra = PatternFill("solid", fgColor="F3F6FA")
    h_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    b_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="D0D7DE")
    bdr = Border(bottom=thin)

    headers = [
        "Week Ending", "Financial Year", "Lake Pukaki (GWh)", "Lake Tekapo (GWh)",
        "Lake Ohau & Waitaki (GWh)", "Total Controlled Storage (GWh)", "Share of Long-Run Mean (%)",
    ]
    ws.append(headers)
    for c_i in range(1, len(headers) + 1):
        cell = ws.cell(1, c_i)
        cell.fill = navy
        cell.font = h_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22

    w_start = dt.date(2020, 4, 5)
    n_weeks = 313
    pukaki = 1340.0
    tekapo = 540.0
    ohau = 210.0
    for w_i in range(n_weeks):
        wk_d = w_start + dt.timedelta(days=7 * w_i)
        doy = wk_d.timetuple().tm_yday
        # Spring/summer snowmelt builds storage (Nov-Feb), winter drawdown (May-Aug)
        inflow_cyc = 32.0 * np.cos(2.0 * np.pi * (doy - 35.0) / 365.25)
        pukaki = float(np.clip(0.95 * pukaki + 0.05 * (1280.0 + 7.5 * inflow_cyc) + rng.normal(0.0, 38.0), 520.0, 1780.0))
        tekapo = float(np.clip(0.94 * tekapo + 0.06 * (510.0 + 3.2 * inflow_cyc) + rng.normal(0.0, 18.0), 190.0, 760.0))
        ohau = float(np.clip(0.92 * ohau + 0.08 * (195.0 + 1.1 * inflow_cyc) + rng.normal(0.0, 9.0), 95.0, 290.0))
        tot = pukaki + tekapo + ohau
        pct = 100.0 * tot / 1985.0
        fy_y = wk_d.year if wk_d.month >= 4 else wk_d.year - 1
        r_idx = w_i + 2
        ws.append([
            wk_d.strftime("%Y-%m-%d"), f"FY{fy_y}/{str(fy_y + 1)[-2:]}",
            round(pukaki, 1), round(tekapo, 1), round(ohau, 1), round(tot, 1), round(pct, 1),
        ])
        for c_i in range(1, 8):
            cell = ws.cell(r_idx, c_i)
            cell.font = b_font
            cell.border = bdr
            if r_idx % 2 == 1:
                cell.fill = zebra
            if c_i >= 3:
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right", indent=1)
            else:
                cell.alignment = Alignment(horizontal="center")

    widths = [14, 14, 20, 20, 25, 29, 26]
    for c_i, w_val in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(c_i)].width = w_val
    ws.freeze_panes = "A2"

    xlsx_path = target_dir / "nz_south_island_hydro_storage_2020_2026.xlsx"
    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Jonathan Sullivan",
        last_by="Jonathan Sullivan",
        created="2026-04-24T01:12:18Z",
        modified="2026-04-27T04:41:09Z",
        title="South Island Waitaki Hydro Catchment Storage FY2020-FY2026",
        excel=True,
        company="Waitaki-Canterbury Grid Lines Ltd",
    )


def build_world(target_dir, seed=core.DEFAULT_SEED):
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    s1_raw = core.simulate_step1(seed)
    s2_raw = core.simulate_step2(seed)
    s3_raw = core.simulate_step3(seed)
    feeders, substations, circuits = _make_asset_catalog(seed)

    _write_sqlite_registry(target_dir, feeders, substations, seed)
    _write_step1_csv(target_dir, s1_raw, feeders, seed)
    _write_step2_files(target_dir, s2_raw, substations, seed)
    _write_weather_tsv(target_dir, s1_raw, s2_raw, feeders, substations, seed)
    _write_step3_files(target_dir, s3_raw, circuits, seed)
    _write_distractors(target_dir, seed)
    return {
        "feeders": len(feeders),
        "substations": len(substations),
        "circuits": len(circuits),
    }


if __name__ == "__main__":
    info = build_world(TASK_DIR / "target", core.DEFAULT_SEED)
    print("world.py OK:", info)
