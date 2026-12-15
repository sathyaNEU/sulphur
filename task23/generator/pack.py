#!/usr/bin/env python3
"""pack.py: Cut the target/ data archive for task23 (Lake Tallowmere Basin Authority, Tasmania, AUD).

Generates 11 deterministic data, calibration, registry, and distractor files from core.py's world arrays:
  1. subsurface_gauging_network_2019_2025.csv   (20,000 rows, 3-hourly karst telemetry with unit & datum shifts)
  2. main_weir_geochemistry_2021_2025.csv       (10,548 rows: 10,000 routine + 400 blind splits + 148 maint blackouts)
  3. arm_hydrochemistry_events_2016_2025.ndjson (18,000 JSON lines across North, East, South arms; PO4->P shift)
  4. tallowmere_station_register.sqlite         (SQLite station, gauge, and laboratory method registry)
  5. geochemistry_sensor_qa_log.json            (Autosampler maintenance blackout schedule & GEO-M1 VSMOW offset)
  6. karst_gauge_calibration.xlsx               (Multi-sheet hydrometric rating, unit cutover & datum offset workbook)
  7. hydrochem_protocol_shifts.xlsx             (Multi-sheet limnology reporting-basis & stoichiometric workbook)
  8. weir_annual_load_summary_2021_2025.csv     (Published 5-year Main Weir DRP annual load series, mean 380.0 t P/yr)
  9. riparian_bird_transect_counts_2021_2025.csv (Unlabelled catchment ecological distractor)
 10. lake_bathymetry_sediment_cores_2022.json   (Unlabelled catchment bathymetry/sediment distractor)
 11. tallowmere_boat_ramp_counters_2023_2025.csv (Unlabelled catchment recreational distractor)
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import core
import postprocess

ORG = "Tallowmere Basin Authority"

# Physical & operational process constants (every cutover pinned in shipped calibration/protocol files)
MLD_PER_M3S = 86.4
NORTH_SPRING_REV2A_OFFSET_MLD = 4.2
KARST_DATUM_CUTOVER_UTC = dt.datetime(2020, 4, 1, 0, 0, tzinfo=dt.timezone.utc)
KARST_UNIT_CUTOVER_UTC = dt.datetime(2021, 7, 1, 0, 0, tzinfo=dt.timezone.utc)

GEO_M1_D18O_OFFSET = 1.80
GEO_METHOD_CUTOVER = dt.date(2021, 7, 1)

PO4_TO_P_FACTOR = 94.9714 / 30.9738  # 3.0661849692320605
LIMNO_BASIS_CUTOVER = dt.date(2020, 7, 1)

# Six scheduled Main Weir autosampler acid-flush / manifold-replacement blackout windows (2021-2025)
MAINT_WINDOWS = [
    ("QA-MW-2021-02", "2021-05-11", "2021-05-14", "Autosampler manifold acid flush and peristaltic tube change"),
    ("QA-MW-2022-01", "2022-02-18", "2022-02-21", "Annual optical turbidity wiper and intake strainer overhaul"),
    ("QA-MW-2022-04", "2022-10-06", "2022-10-09", "Autosampler refrigeration compressor replacement"),
    ("QA-MW-2023-03", "2023-08-14", "2023-08-17", "Scheduled silica-line decontamination and blank verification"),
    ("QA-MW-2024-02", "2024-06-03", "2024-06-06", "Main Weir intake gantry structural maintenance"),
    ("QA-MW-2025-01", "2025-03-22", "2025-03-25", "Annual autosampler manifold acid flush and flowmeter check"),
]

# Five-year Main Weir annual DRP load series (exact mean = 380.00 t P/yr)
ANNUAL_WEIR_LOADS = [
    (2021, 1482.4, 374.2, "Normal", 99.2),
    (2022, 1544.8, 386.5, "Normal", 98.9),
    (2023, 1506.1, 378.8, "Normal", 99.4),
    (2024, 1529.0, 383.1, "Normal", 99.1),
    (2025, 1495.7, 377.4, "Normal", 99.3),
]


def _style_sheet(ws, col_widths, header_row=1):
    navy = PatternFill("solid", fgColor="1B3A5C")
    zebra = PatternFill("solid", fgColor="F2F6FA")
    thin = Side(border_style="thin", color="CFD8E3")
    med = Side(border_style="medium", color="1B3A5C")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1A1A1A")
    for c_idx, width in enumerate(col_widths, start=1):
        col_letter = openpyxl.utils.get_column_letter(c_idx)
        ws.column_dimensions[col_letter].width = width
    for r_idx, row in enumerate(ws.iter_rows(min_row=header_row), start=header_row):
        for cell in row:
            if r_idx == header_row:
                cell.font = hdr_font
                cell.fill = navy
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                cell.border = Border(bottom=med, top=thin, left=thin, right=thin)
            else:
                cell.font = body_font
                if (r_idx - header_row) % 2 == 0:
                    cell.fill = zebra
                cell.border = Border(bottom=thin, top=thin, left=thin, right=thin)
    ws.views.sheetView[0].showGridLines = True
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1).coordinate


def write_karst_csv(target_dir, world):
    path = os.path.join(target_dir, "subsurface_gauging_network_2019_2025.csv")
    R = world["R_karst"]
    C = world["C_karst"]
    t0 = dt.datetime(2019, 1, 1, 0, 0, tzinfo=dt.timezone.utc)
    fields = [
        "interval_utc", "kestrel_inflow", "cinder_inflow", "gorse_inflow",
        "north_spring_outflow", "east_spring_outflow", "south_spring_outflow",
        "unit_code", "gauge_firmware_rev",
    ]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for i in range(core.T_KARST):
            ts = t0 + dt.timedelta(hours=3 * i)
            r0, r1, r2 = float(R[0, i]), float(R[1, i]), float(R[2, i])
            c0, c1, c2 = float(C[0, i]), float(C[1, i]), float(C[2, i])
            if ts < KARST_DATUM_CUTOVER_UTC:
                c0 += NORTH_SPRING_REV2A_OFFSET_MLD
                fw = "REV-2A"
            else:
                fw = "REV-2B"
            if ts >= KARST_UNIT_CUTOVER_UTC:
                scale = 1.0 / MLD_PER_M3S
                unit = "m3_s"
            else:
                scale = 1.0
                unit = "ML_d"
            w.writerow([
                ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                f"{r0 * scale:.6f}", f"{r1 * scale:.6f}", f"{r2 * scale:.6f}",
                f"{c0 * scale:.6f}", f"{c1 * scale:.6f}", f"{c2 * scale:.6f}",
                unit, fw,
            ])
    return path


def write_geochemistry_csv(target_dir, world):
    path = os.path.join(target_dir, "main_weir_geochemistry_2021_2025.csv")
    Y = world["Y_geo"]
    dup_idx = world["dup_idx"]
    Y_dup = world["Y_geo_dup"]
    rng = np.random.default_rng(core.SEED + 101)

    # Build valid dates spanning 2021-01-04 to 2025-12-29 excluding the 6 maintenance windows
    blocked = set()
    maint_days = []
    for _, d_s, d_e, _ in MAINT_WINDOWS:
        cur = dt.date.fromisoformat(d_s)
        end = dt.date.fromisoformat(d_e)
        while cur <= end:
            blocked.add(cur)
            maint_days.append(cur)
            cur += dt.timedelta(days=1)

    start_d = dt.date(2021, 1, 4)
    end_d = dt.date(2025, 12, 29)
    valid_days = []
    cur = start_d
    while cur <= end_d:
        if cur not in blocked:
            valid_days.append(cur)
        cur += dt.timedelta(days=1)

    # Assign monotonic dates to the 10,000 primary samples
    day_pos = np.linspace(0, len(valid_days) - 1, core.N_GEO_SAMPLES)
    prim_dates = [valid_days[int(round(p))] for p in day_pos]

    records = []
    for i in range(core.N_GEO_SAMPLES):
        d = prim_dates[i]
        mcode = "GEO-M1" if d < GEO_METHOD_CUTOVER else "GEO-M2"
        d18_raw = float(Y[2, i]) + (GEO_M1_D18O_OFFSET if mcode == "GEO-M1" else 0.0)
        sid = f"MWG-{i + 1:05d}"
        records.append((
            d.isoformat(), 0, sid, "", "ROUTINE",
            f"{float(Y[0, i]):.5f}", f"{float(Y[1, i]):.5f}", f"{d18_raw:.5f}", f"{float(Y[3, i]):.5f}",
            mcode,
        ))

    # Add 400 blind duplicate lab splits linked to their parent primary sample
    for k, pidx in enumerate(dup_idx):
        pidx = int(pidx)
        d = prim_dates[pidx]
        mcode = "GEO-M1" if d < GEO_METHOD_CUTOVER else "GEO-M2"
        d18_raw = float(Y_dup[2, k]) + (GEO_M1_D18O_OFFSET if mcode == "GEO-M1" else 0.0)
        sid = f"MWG-S{k + 1:04d}"
        parent_id = f"MWG-{pidx + 1:05d}"
        records.append((
            d.isoformat(), 1, sid, parent_id, "BLIND_SPLIT",
            f"{float(Y_dup[0, k]):.5f}", f"{float(Y_dup[1, k]):.5f}", f"{d18_raw:.5f}", f"{float(Y_dup[3, k]):.5f}",
            mcode,
        ))

    # Add 148 scheduled maintenance blackout rows inside MAINT_WINDOWS (empty assay strings, chronological IDs)
    n_blk = 148
    blk_dates = sorted(maint_days[b % len(maint_days)] for b in range(n_blk))
    for b, d in enumerate(blk_dates):
        mcode = "GEO-M1" if d < GEO_METHOD_CUTOVER else "GEO-M2"
        sid = f"MWG-B{b + 1:03d}"
        records.append((
            d.isoformat(), 2, sid, "", "MAINT_FLUSH",
            "", "", "", "", mcode,
        ))

    # Sort chronologically by date, then type order, then sample_id
    records.sort(key=lambda r: (r[0], r[1], r[2]))
    fields = [
        "sample_id", "parent_sample_id", "sample_type", "collected_date",
        "d15n_permil", "sr_isotope_index", "d18o_po4_permil", "mg_ca_ratio", "lab_method_code",
    ]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for d_iso, _, sid, pid, stype, t0, t1, t2, t3, mcode in records:
            w.writerow([sid, pid, stype, d_iso, t0, t1, t2, t3, mcode])
    return path


def write_arm_hydrochem_ndjson(target_dir, world):
    path = os.path.join(target_dir, "arm_hydrochemistry_events_2016_2025.ndjson")
    start_d = dt.date(2016, 1, 4)
    end_d = dt.date(2025, 12, 28)
    span_days = (end_d - start_d).days
    arm_stations = {"North": "TM-ARM-N01", "East": "TM-ARM-E02", "South": "TM-ARM-S03"}

    events = []
    for arm_idx, arm in enumerate(core.ARMS):
        U, W, Y = world["arms_data"][arm]
        for i in range(core.N_ARM_EVENTS):
            offset = int(round(i * span_days / (core.N_ARM_EVENTS - 1)))
            ev_d = start_d + dt.timedelta(days=offset)
            if ev_d < LIMNO_BASIS_CUTOVER:
                basis = "PO4_BASIS"
                u_val = float(U[i]) * PO4_TO_P_FACTOR
                y_val = float(Y[i]) * PO4_TO_P_FACTOR
            else:
                basis = "P_BASIS"
                u_val = float(U[i])
                y_val = float(Y[i])
            events.append((
                ev_d.isoformat(),
                arm_idx,
                i,
                {
                    "event_id": f"SYN-{arm[:1]}-{i + 1:05d}",
                    "arm_name": arm,
                    "station_code": arm_stations[arm],
                    "event_date": ev_d.isoformat(),
                    "arm_inflow_drp_load_t_yr": round(u_val, 5),
                    "specific_conductance_us_cm": round(float(W[i]), 4),
                    "outlet_drp_conc_ug_l": round(y_val, 5),
                    "drp_reporting_basis": basis,
                },
            ))
    events.sort(key=lambda x: (x[0], x[1], x[2]))
    with open(path, "w", encoding="utf-8") as fh:
        for _, _, _, obj in events:
            fh.write(json.dumps(obj, separators=(",", ":")) + "\n")
    return path


def write_station_register_sqlite(target_dir):
    path = os.path.join(target_dir, "tallowmere_station_register.sqlite")
    if os.path.exists(path):
        os.remove(path)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096")
    cur.execute("""
        CREATE TABLE stations (
            station_code TEXT PRIMARY KEY,
            station_name TEXT NOT NULL,
            catchment_zone TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            elevation_m REAL NOT NULL,
            commissioning_date TEXT NOT NULL,
            program TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE lab_methods (
            method_code TEXT PRIMARY KEY,
            program TEXT NOT NULL,
            effective_from TEXT NOT NULL,
            effective_to TEXT,
            analyte_parameter TEXT NOT NULL,
            basis_or_reference TEXT NOT NULL,
            adjustment_to_current REAL NOT NULL,
            adjustment_type TEXT NOT NULL,
            laboratory TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE weir_gauges (
            gauge_id TEXT PRIMARY KEY,
            station_code TEXT NOT NULL,
            role TEXT NOT NULL,
            sub_basin_or_arm TEXT NOT NULL,
            firmware_rev TEXT NOT NULL,
            effective_from TEXT NOT NULL,
            effective_to TEXT,
            datum_offset_mld REAL NOT NULL,
            FOREIGN KEY (station_code) REFERENCES stations(station_code)
        )
    """)

    stations = [
        ("TM-WEIR-01", "Tallowmere Main Weir", "Main Outlet", -42.1482, 146.4821, 412.5, "2014-03-10", "Main Weir Geochemistry & Load"),
        ("TM-IN-K01", "Kestrel Upper Recharge Weir", "Kestrel", -42.0614, 146.3910, 568.0, "2015-06-01", "Karst Telemetry"),
        ("TM-IN-C02", "Cinder Gorge Recharge Weir", "Cinder", -42.0885, 146.4402, 521.4, "2015-06-01", "Karst Telemetry"),
        ("TM-IN-G03", "Gorse Valley Recharge Weir", "Gorse", -42.1190, 146.5298, 494.2, "2015-06-01", "Karst Telemetry"),
        ("TM-SP-N01", "North Arm Karst Spring Gauge", "North", -42.1301, 146.4584, 418.1, "2015-09-15", "Karst Telemetry"),
        ("TM-SP-E02", "East Arm Karst Spring Gauge", "East", -42.1418, 146.5066, 417.8, "2015-09-15", "Karst Telemetry"),
        ("TM-SP-S03", "South Arm Karst Spring Gauge", "South", -42.1642, 146.4912, 417.2, "2015-09-15", "Karst Telemetry"),
        ("TM-ARM-N01", "Lake Tallowmere North Arm Compliance Buoy", "North", -42.1335, 146.4620, 414.0, "2015-11-01", "Synoptic Limnology"),
        ("TM-ARM-E02", "Lake Tallowmere East Arm Compliance Buoy", "East", -42.1445, 146.5015, 414.0, "2015-11-01", "Synoptic Limnology"),
        ("TM-ARM-S03", "Lake Tallowmere South Arm Compliance Buoy", "South", -42.1608, 146.4865, 414.0, "2015-11-01", "Synoptic Limnology"),
    ]
    cur.executemany("INSERT INTO stations VALUES (?,?,?,?,?,?,?,?)", stations)

    methods = [
        ("GEO-M1", "Main Weir Geochemistry", "2021-01-01", "2021-06-30", "d18o_po4_permil",
         "VSMOW-Legacy-Ag3PO4 (+1.80 permil high vs GEO-M2)", -1.80, "additive_permil", "Hobart Isotope Services"),
        ("GEO-M2", "Main Weir Geochemistry", "2021-07-01", None, "d18o_po4_permil",
         "VSMOW-Current-TC/EA (reference standard)", 0.0, "additive_permil", "Hobart Isotope Services"),
        ("PO4_BASIS", "Synoptic Limnology", "2016-01-01", "2020-06-30", "arm_inflow_drp_load_t_yr;outlet_drp_conc_ug_l",
         "Orthophosphate (PO4) mass basis (molar mass 94.9714 g/mol)", 30.9738 / 94.9714, "multiplicative_factor", "TasWater Analytical"),
        ("P_BASIS", "Synoptic Limnology", "2020-07-01", None, "arm_inflow_drp_load_t_yr;outlet_drp_conc_ug_l",
         "Elemental phosphorus (P) mass basis (atomic mass 30.9738 g/mol)", 1.0, "multiplicative_factor", "TasWater Analytical"),
    ]
    cur.executemany("INSERT INTO lab_methods VALUES (?,?,?,?,?,?,?,?,?)", methods)

    gauges = [
        ("G-IN-KES", "TM-IN-K01", "inflow", "Kestrel", "REV-2A", "2019-01-01", "2020-03-31", 0.0),
        ("G-IN-KES-2", "TM-IN-K01", "inflow", "Kestrel", "REV-2B", "2020-04-01", None, 0.0),
        ("G-IN-CIN", "TM-IN-C02", "inflow", "Cinder", "REV-2A", "2019-01-01", "2020-03-31", 0.0),
        ("G-IN-CIN-2", "TM-IN-C02", "inflow", "Cinder", "REV-2B", "2020-04-01", None, 0.0),
        ("G-IN-GOR", "TM-IN-G03", "inflow", "Gorse", "REV-2A", "2019-01-01", "2020-03-31", 0.0),
        ("G-IN-GOR-2", "TM-IN-G03", "inflow", "Gorse", "REV-2B", "2020-04-01", None, 0.0),
        ("G-SP-NOR-1", "TM-SP-N01", "outflow", "North", "REV-2A", "2019-01-01", "2020-03-31", NORTH_SPRING_REV2A_OFFSET_MLD),
        ("G-SP-NOR-2", "TM-SP-N01", "outflow", "North", "REV-2B", "2020-04-01", None, 0.0),
        ("G-SP-EAS-1", "TM-SP-E02", "outflow", "East", "REV-2A", "2019-01-01", "2020-03-31", 0.0),
        ("G-SP-EAS-2", "TM-SP-E02", "outflow", "East", "REV-2B", "2020-04-01", None, 0.0),
        ("G-SP-SOU-1", "TM-SP-S03", "outflow", "South", "REV-2A", "2019-01-01", "2020-03-31", 0.0),
        ("G-SP-SOU-2", "TM-SP-S03", "outflow", "South", "REV-2B", "2020-04-01", None, 0.0),
    ]
    cur.executemany("INSERT INTO weir_gauges VALUES (?,?,?,?,?,?,?,?)", gauges)
    conn.commit()
    conn.close()
    return path


def write_qa_log_json(target_dir):
    path = os.path.join(target_dir, "geochemistry_sensor_qa_log.json")
    payload = {
        "station_code": "TM-WEIR-01",
        "station_name": "Tallowmere Main Weir",
        "issuing_unit": "Catchment Laboratory QA Office, Tallowmere Basin Authority",
        "coverage_period": "2021-01-01 to 2025-12-31",
        "method_calibration_shifts": [
            {
                "legacy_code": "GEO-M1",
                "current_code": "GEO-M2",
                "cutover_date": "2021-07-01",
                "affected_column": "d18o_po4_permil",
                "legacy_bias_permil": GEO_M1_D18O_OFFSET,
                "reference_standard": "VSMOW",
                "summary": "Inter-laboratory cross-check during July 2021 spectrometer upgrade established that GEO-M1 silver-phosphate assays read 1.80 permil above GEO-M2 TC/EA reference values; subtracting 1.80 permil places pre-cutover assays on the GEO-M2 scale.",
            }
        ],
        "sample_type_codes": {
            "ROUTINE": "Primary stream composite assay collected during normal weir flow",
            "BLIND_SPLIT": "Blind laboratory replicate split paired to parent_sample_id for analytical precision QA",
            "MAINT_FLUSH": "Autosampler log entry recorded during scheduled manifold maintenance blackout (no valid water assay)",
        },
        "scheduled_blackout_windows": [
            {
                "window_id": wid,
                "start_date": d_s,
                "end_date": d_e,
                "activity": desc,
            }
            for wid, d_s, d_e, desc in MAINT_WINDOWS
        ],
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return path


def write_karst_calibration_xlsx(target_dir):
    path = os.path.join(target_dir, "karst_gauge_calibration.xlsx")
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "Rating Curves"
    ws1.append(["Gauge ID", "Station Code", "Zone", "Weir Type", "Stage Exponent", "Discharge Coeff", "Last Survey Date"])
    rows1 = [
        ["G-IN-KES", "TM-IN-K01", "Kestrel", "Compound Crump", 1.50, 1.982, "2025-09-14"],
        ["G-IN-CIN", "TM-IN-C02", "Cinder", "Sharp-Crested V-Notch", 2.48, 1.378, "2025-09-16"],
        ["G-IN-GOR", "TM-IN-G03", "Gorse", "Flat-V Weir", 1.52, 1.845, "2025-09-18"],
        ["G-SP-NOR", "TM-SP-N01", "North", "Submerged Acoustic Doppler", 1.00, 1.000, "2025-10-02"],
        ["G-SP-EAS", "TM-SP-E02", "East", "Submerged Acoustic Doppler", 1.00, 1.000, "2025-10-03"],
        ["G-SP-SOU", "TM-SP-S03", "South", "Submerged Acoustic Doppler", 1.00, 1.000, "2025-10-04"],
    ]
    for r in rows1:
        ws1.append(r)
    _style_sheet(ws1, [14, 14, 14, 28, 16, 16, 18])

    ws2 = wb.create_sheet("Unit Cutovers")
    ws2.append(["Effective From (UTC)", "Effective To (UTC)", "Unit Code", "Reported Unit", "Factor to ML/d", "Telemetry Change Ref"])
    ws2.append(["2019-01-01T00:00:00Z", "2021-06-30T21:00:00Z", "ML_d", "Megalitres per day", 1.0, "SCADA-2018-BASE"])
    ws2.append(["2021-07-01T00:00:00Z", "Open", "m3_s", "Cubic metres per second", MLD_PER_M3S, "SCADA-2021-SI-MIGRATION"])
    _style_sheet(ws2, [24, 24, 14, 26, 18, 26])

    ws3 = wb.create_sheet("Datum Offsets")
    ws3.append(["Gauge Column", "Firmware Rev", "Effective From (UTC)", "Effective To (UTC)", "Recorded Offset (ML/d)", "Correction Formula (ML/d)"])
    ws3.append(["north_spring_outflow", "REV-2A", "2019-01-01T00:00:00Z", "2020-03-31T21:00:00Z", NORTH_SPRING_REV2A_OFFSET_MLD, "True ML/d = Recorded ML/d - 4.2"])
    ws3.append(["north_spring_outflow", "REV-2B", "2020-04-01T00:00:00Z", "Open", 0.0, "True ML/d = Recorded ML/d"])
    ws3.append(["all_other_gauges", "REV-2A / REV-2B", "2019-01-01T00:00:00Z", "Open", 0.0, "True ML/d = Recorded ML/d"])
    _style_sheet(ws3, [24, 18, 24, 24, 22, 32])

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Robert Henson",
        last_by="Robert Henson",
        created="2025-11-18T03:14:00Z",
        modified="2026-02-11T04:27:00Z",
        title="Lake Tallowmere Karst Hydrometric Gauge Calibration Schedule",
        excel=True,
        company=ORG,
    )
    return path


def write_hydrochem_protocol_xlsx(target_dir):
    path = os.path.join(target_dir, "hydrochem_protocol_shifts.xlsx")
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "Reporting Basis"
    ws1.append(["Protocol Code", "Effective From", "Effective To", "Inflow Load Unit", "Outlet DRP Unit", "Chemical Reporting Basis"])
    ws1.append(["PO4_BASIS", "2016-01-01", "2020-06-30", "t PO4/yr", "ug PO4/L", "Orthophosphate ion mass (PO4)"])
    ws1.append(["P_BASIS", "2020-07-01", "Open", "t P/yr", "ug P/L", "Elemental phosphorus mass (P)"])
    _style_sheet(ws1, [16, 16, 16, 18, 18, 32])

    ws2 = wb.create_sheet("Stoichiometric Factors")
    ws2.append(["Conversion", "Molar Mass Numerator (g/mol)", "Atomic Mass Denominator (g/mol)", "Exact Divisor (to P)", "Exact Multiplier (to P)", "Affected Parameters"])
    ws2.append(["PO4_BASIS to P_BASIS", 94.9714, 30.9738, round(PO4_TO_P_FACTOR, 6), round(1.0 / PO4_TO_P_FACTOR, 8), "Inflow DRP load; Outlet DRP concentration"])
    ws2.append(["P2O5_LEGACY to P_BASIS", 141.9445, 61.9476, round(141.9445 / 61.9476, 6), round(61.9476 / 141.9445, 8), "Archived pre-2015 fertiliser audit schedules"])
    _style_sheet(ws2, [24, 28, 30, 24, 26, 44])

    ws3 = wb.create_sheet("Arm Coverage")
    ws3.append(["Arm Name", "Station Code", "Sampling Span", "Nominal Depth (m)", "Compliance Zone Area (km2)", "Active Status"])
    ws3.append(["North", "TM-ARM-N01", "2016-01 to 2025-12", 18.4, 14.2, "Active"])
    ws3.append(["East", "TM-ARM-E02", "2016-01 to 2025-12", 21.6, 16.8, "Active"])
    ws3.append(["South", "TM-ARM-S03", "2016-01 to 2025-12", 15.9, 11.5, "Active"])
    _style_sheet(ws3, [14, 16, 22, 18, 26, 16])

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Alicia Boone",
        last_by="Alicia Boone",
        created="2025-12-09T01:42:00Z",
        modified="2026-03-04T05:19:00Z",
        title="Lake Tallowmere Synoptic Limnology Protocol Changeover Register",
        excel=True,
        company=ORG,
    )
    return path


def write_annual_weir_summary_csv(target_dir):
    path = os.path.join(target_dir, "weir_annual_load_summary_2021_2025.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["calendar_year", "station_code", "annual_discharge_gl", "metered_drp_load_t_p_yr", "hydrologic_regime", "telemetry_uptime_pct"])
        for yr, gl, load, regime, up in ANNUAL_WEIR_LOADS:
            w.writerow([yr, "TM-WEIR-01", f"{gl:.1f}", f"{load:.1f}", regime, f"{up:.1f}"])
    return path


def write_distractors(target_dir):
    rng = np.random.default_rng(core.SEED + 505)

    # 1. Riparian bird transect counts (360 rows across 2021-2025)
    p1 = os.path.join(target_dir, "riparian_bird_transect_counts_2021_2025.csv")
    species = ["Tasmanian Native-hen", "Azure Kingfisher", "Dusky Robin", "Green Rosella", "Black Currawong", "White-faced Heron"]
    reaches = ["Upper Kestrel Reach", "Cinder Gorge Reach", "Gorse Flats Reach"]
    with open(p1, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["survey_quarter", "reach_name", "species_common", "individuals_counted", "transect_km", "observer_code"])
        for yr in range(2021, 2026):
            for q in ("Q1", "Q2", "Q3", "Q4"):
                for rch in reaches:
                    for sp in species:
                        cnt = int(rng.poisson(lam=11.0 if "Native-hen" in sp else 5.5))
                        w.writerow([f"{yr}-{q}", rch, sp, cnt, "2.5", f"OBS-{1 + (yr % 3):02d}"])

    # 2. Lake bathymetry sediment cores (48 core logs in JSON)
    p2 = os.path.join(target_dir, "lake_bathymetry_sediment_cores_2022.json")
    cores = []
    arm_draws = rng.choice(core.ARMS, size=48, p=[0.35, 0.38, 0.27])
    for idx in range(48):
        arm = str(arm_draws[idx])
        cores.append({
            "core_id": f"SED-2022-{idx + 1:03d}",
            "lake_arm": arm,
            "water_depth_m": round(float(rng.uniform(11.0, 24.5)), 2),
            "core_length_cm": round(float(rng.uniform(32.0, 58.0)), 1),
            "dry_bulk_density_g_cm3": round(float(rng.uniform(0.48, 0.92)), 3),
            "silt_clay_fraction_pct": round(float(rng.uniform(54.0, 86.0)), 1),
            "loss_on_ignition_pct": round(float(rng.uniform(8.5, 19.4)), 1),
        })
    with open(p2, "w", encoding="utf-8") as fh:
        json.dump({"survey_year": 2022, "vessel": "RV Derwent Surveyor", "cores": cores}, fh, indent=2)
        fh.write("\n")

    # 3. Recreational boat ramp counters (full calendar 2023-01-01 to 2025-12-31, 1,096 days including leap day)
    p3 = os.path.join(target_dir, "tallowmere_boat_ramp_counters_2023_2025.csv")
    ramps = ["North Point Ramp", "East Cove Slipway", "South Jetty Ramp"]
    d0 = dt.date(2023, 1, 1)
    n_days = (dt.date(2025, 12, 31) - d0).days + 1  # 1096
    ramp_draws = rng.choice(ramps, size=n_days, p=[0.40, 0.34, 0.26])
    with open(p3, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["count_date", "ramp_name", "trailer_launches", "kayak_launches", "wind_advisory"])
        for day_i in range(n_days):
            cur = d0 + dt.timedelta(days=day_i)
            ramp = str(ramp_draws[day_i])
            wknd = 1.8 if cur.weekday() >= 5 else 1.0
            summer = 1.5 if cur.month in (12, 1, 2) else 0.7
            tr = int(rng.poisson(lam=8.0 * wknd * summer))
            ky = int(rng.poisson(lam=5.0 * wknd * summer))
            wind = "Y" if rng.random() < 0.08 else "N"
            w.writerow([cur.isoformat(), ramp, tr, ky, wind])
    return [p1, p2, p3]


def build_pack(target_dir, world):
    os.makedirs(target_dir, exist_ok=True)
    paths = [
        write_karst_csv(target_dir, world),
        write_geochemistry_csv(target_dir, world),
        write_arm_hydrochem_ndjson(target_dir, world),
        write_station_register_sqlite(target_dir),
        write_qa_log_json(target_dir),
        write_karst_calibration_xlsx(target_dir),
        write_hydrochem_protocol_xlsx(target_dir),
        write_annual_weir_summary_csv(target_dir),
    ]
    paths.extend(write_distractors(target_dir))
    return paths
