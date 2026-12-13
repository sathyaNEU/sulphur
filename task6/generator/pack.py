#!/usr/bin/env python3
"""Generate all 9 structured data files in task6/target/ for Architecture 18:
  - metrology_and_skid_register.sqlite (SQLite 3 DB: certification_bench, skid_register, sensor_firmware_revisions)
  - field_inline_sensor_inspections_2026.csv (40,158 rows, FW-3.2 tenth-unit scaling from 2026-07-01)
  - seal_replacement_lifecycle_2022_2026.csv (~16,900 recurrent right-censored spells across 2,500 skids)
  - ambient_circulation_baseline_2023_2026.tsv (29,925 tab-separated idle circulation baseline rows)
  - active_thermal_telemetry_2023_2026.csv (40,196 active + 947 scheduled outage rows; GEN-1 +273.15 offset)
  - covenant_2027_schedule.json (ratified 2027 quarterly T_PM_days, campaigns, and seasonal windows)
  - flanders_alloy_supplier_certificates.json (unlabelled distractor)
  - operator_pressure_vessel_certifications.xlsx (unlabelled distractor, normalized via postprocess)
  - antwerp_port_cryogenic_tariff_bulletin.txt (unlabelled distractor)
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
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as CORE        # noqa: E402
import postprocess as PP   # noqa: E402
import world as WD         # noqa: E402

SEASON_TEMP_MEAN = {"Q1": 8.50, "Q2": 14.50, "Q3": 20.50, "Q4": 12.50}
SEASON_TEMP_SD = 3.20

SEASON_MONTHS = {
    "Q1": (1, 2, 3),
    "Q2": (4, 5, 6),
    "Q3": (7, 8, 9),
    "Q4": (10, 11, 12),
}


def _nonconst_ids(rng, prefix, n, start=1040, max_step=13):
    """Structured identifiers with strictly non-constant random increments (H37 / realism sweep)."""
    steps = rng.integers(1, max_step + 1, size=n)
    nums = start + np.cumsum(steps)
    return [f"{prefix}{int(v):06d}" for v in nums]


def _rand_date_in_year(rng, year, months=None, max_date=dt.date(2026, 12, 29)):
    if months is None:
        d0 = dt.date(year, 1, 2)
        d1 = min(dt.date(year, 12, 29), max_date)
    else:
        m_lo, m_hi = min(months), max(months)
        d0 = dt.date(year, m_lo, 1)
        if m_hi == 12:
            d1 = min(dt.date(year, 12, 29), max_date)
        else:
            d1 = min(dt.date(year, m_hi + 1, 1) - dt.timedelta(days=1), max_date)
    span = max(1, (d1 - d0).days)
    return (d0 + dt.timedelta(days=int(rng.integers(0, span + 1)))).isoformat()


def _site_array(rng):
    arr = []
    for site, cnt in WD.SITES:
        arr.extend([site] * cnt)
    arr = np.array(arr, dtype=object)
    rng.shuffle(arr)
    return arr


def _write_sqlite(out_dir, w, skid_ids, skid_sites, rng):
    db_path = os.path.join(out_dir, WD.FILES["sqlite_db"])
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA page_size = 4096;")
    cur.execute("PRAGMA journal_mode = DELETE;")

    cur.execute("""
        CREATE TABLE certification_bench (
            bench_test_id TEXT PRIMARY KEY,
            test_date TEXT NOT NULL,
            test_year INTEGER NOT NULL,
            wall_thickness_mm REAL NOT NULL,
            eddy_current_index REAL NOT NULL,
            ultrasonic_atten_index REAL NOT NULL,
            core_embrittlement_mpa REAL NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE skid_register (
            skid_id TEXT PRIMARY KEY,
            plant_site TEXT NOT NULL,
            commission_year INTEGER NOT NULL,
            operating_pressure_bar REAL NOT NULL,
            duty_cycle_pct REAL NOT NULL,
            load_stress_index REAL NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE sensor_firmware_revisions (
            revision_code TEXT PRIMARY KEY,
            instrument_family TEXT NOT NULL,
            effective_from TEXT NOT NULL,
            effective_to TEXT NOT NULL,
            scale_divisor REAL NOT NULL,
            additive_offset REAL NOT NULL,
            engineering_notes TEXT NOT NULL
        );
    """)

    # Populate certification_bench (3,184 rows)
    s1 = w["s1"]
    n_cal = len(s1["Y_cal"])
    bench_ids = _nonconst_ids(rng, "BN_", n_cal, start=1013, max_step=9)
    bench_rows = []
    for i in range(n_cal):
        yr = int(s1["yr_cal"][i])
        tdate = _rand_date_in_year(rng, yr)
        bench_rows.append((
            bench_ids[i],
            tdate,
            yr,
            float(s1["W_cal"][i]),
            float(s1["Z_cal"][i, 0]),
            float(s1["Z_cal"][i, 1]),
            float(s1["Y_cal"][i]),
        ))
    bench_rows.sort(key=lambda r: (r[1], r[0]))
    cur.executemany(
        "INSERT INTO certification_bench VALUES (?, ?, ?, ?, ?, ?, ?);",
        bench_rows,
    )

    # Populate skid_register (2,500 rows)
    x_skid = w["s2"]["x_skid"]
    comm_years = rng.choice([2017, 2018, 2019, 2020, 2021], size=CORE.N_FLEET, p=[0.14, 0.23, 0.27, 0.22, 0.14])
    op_press = np.round(np.clip(48.2 + 4.4 * x_skid + rng.normal(0.0, 2.8, size=CORE.N_FLEET), 32.0, 68.5), 2)
    duty_pct = np.round(np.clip(78.5 + 3.1 * x_skid + rng.normal(0.0, 5.2, size=CORE.N_FLEET), 55.0, 96.8), 1)
    skid_rows = [
        (skid_ids[i], str(skid_sites[i]), int(comm_years[i]), float(op_press[i]), float(duty_pct[i]), float(x_skid[i]))
        for i in range(CORE.N_FLEET)
    ]
    cur.executemany("INSERT INTO skid_register VALUES (?, ?, ?, ?, ?, ?);", skid_rows)

    # Populate sensor_firmware_revisions (6 rows)
    fw_rows = [
        ("FW-2.8", "inline_nd_probe", "2023-01-01", "2024-06-30", 1.0, 0.0,
         "Baseline dual-probe output in bench MPa-equivalent units for both eddy_current_index and ultrasonic_atten_index."),
        ("FW-3.0", "inline_nd_probe", "2024-07-01", "2026-06-30", 1.0, 0.0,
         "Synchronized dual-channel sampling in bench MPa-equivalent units; no scale change."),
        ("FW-3.2", "inline_nd_probe", "2026-07-01", "2026-12-31", 10.0, 0.0,
         "High-resolution tenth-unit encoding on eddy_current_index (divide raw eddy_current_index by 10.0 to match bench scale; ultrasonic_atten_index unchanged)."),
        ("GEN-1", "outlet_thermistor", "2023-01-01", "2024-03-31", 1.0, 273.15,
         "Legacy outlet logger writes active_delta_t_raw shifted by +273.15; subtract 273.15 to obtain net thermal rise in Kelvin."),
        ("GEN-2", "outlet_thermistor", "2024-04-01", "2025-09-30", 1.0, 0.0,
         "Direct Kelvin thermal rise output in active_delta_t_raw."),
        ("GEN-3", "outlet_thermistor", "2025-10-01", "2026-12-31", 1.0, 0.0,
         "Direct Kelvin thermal rise output with 15-second moving average filter."),
    ]
    cur.executemany("INSERT INTO sensor_firmware_revisions VALUES (?, ?, ?, ?, ?, ?, ?);", fw_rows)

    conn.commit()
    cur.execute("VACUUM;")
    conn.close()
    return len(bench_rows), len(skid_rows), len(fw_rows)


def _write_field_csv(out_dir, w, rng):
    path = os.path.join(out_dir, WD.FILES["field_csv"])
    site_names = [s for s, _ in WD.SITES]
    site_probs = np.array([c for _, c in WD.SITES], dtype=float)
    site_probs /= site_probs.sum()

    rows = []
    tot_n = sum(len(w["s1"]["field"][q]["W"]) for q in WD.QUARTERS)
    insp_ids = _nonconst_ids(rng, "IN26_", tot_n, start=2017, max_step=7)
    idx = 0
    fw32_count = 0

    for q in WD.QUARTERS:
        fd = w["s1"]["field"][q]
        nq = len(fd["W"])
        camp = WD.CAMPAIGN_META[q]["campaign_code"]
        sites_q = rng.choice(site_names, size=nq, p=site_probs)
        # Pre-campaign inspections run across 2026 (Jan-Jun under FW-3.0, Jul-Dec under FW-3.2)
        d0 = dt.date(2026, 1, 5)
        span_days = (dt.date(2026, 12, 29) - d0).days
        day_offs = rng.integers(0, span_days + 1, size=nq)
        for j in range(nq):
            idate = d0 + dt.timedelta(days=int(day_offs[j]))
            is_fw32 = idate >= dt.date(2026, 7, 1)
            fw = "FW-3.2" if is_fw32 else "FW-3.0"
            z1 = float(fd["Z"][j, 0])
            z2 = float(fd["Z"][j, 1])
            if is_fw32:
                fw32_count += 1
                z1_str = f"{round(z1 * 10.0, 1):.1f}"
            else:
                z1_str = f"{z1:.2f}"
            rows.append((
                insp_ids[idx],
                idate.isoformat(),
                q,
                camp,
                str(sites_q[j]),
                fw,
                f"{float(fd['W'][j]):.2f}",
                z1_str,
                f"{z2:.2f}",
            ))
            idx += 1

    # Sort chronologically by inspection_date, inspection_id (realistic historian dump, non-grouped by quarter)
    rows.sort(key=lambda r: (r[1], r[0]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "inspection_id", "inspection_date", "target_quarter", "campaign_code",
            "plant_site", "firmware_rev", "wall_thickness_mm",
            "eddy_current_index", "ultrasonic_atten_index",
        ])
        wr.writerows(rows)
    return len(rows), fw32_count


def _write_seals_csv(out_dir, w, skid_ids, skid_sites, rng):
    path = os.path.join(out_dir, WD.FILES["seals_csv"])
    s2 = w["s2"]
    n_sp = len(s2["dur"])
    rec_ids = _nonconst_ids(rng, "SL_", n_sp, start=3005, max_step=9)
    origin = dt.date(2022, 1, 1)
    close = dt.date(2026, 12, 31)

    rows = []
    for i in range(n_sp):
        u = int(s2["uid"][i])
        t0 = float(s2["t_start"][i])
        dur = float(s2["dur"][i])
        evt = int(s2["evt"][i])
        sp = int(s2["spell"][i])
        d_inst = min(close, origin + dt.timedelta(days=int(math.floor(t0))))
        if evt == 0:
            d_end = close
            disp = "ACTIVE_AT_ARCHIVE_CLOSE"
        else:
            d_end = min(close, origin + dt.timedelta(days=int(math.floor(t0 + dur))))
            if d_end < d_inst:
                d_end = d_inst
            disp = "UNPLANNED_SEAL_FAILURE"
        rows.append((
            rec_ids[i],
            skid_ids[u],
            str(skid_sites[u]),
            sp,
            d_inst.isoformat(),
            d_end.isoformat(),
            f"{dur:.2f}",
            evt,
            disp,
        ))

    rows.sort(key=lambda r: (r[4], r[1], r[3]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "seal_record_id", "skid_id", "plant_site", "spell_number",
            "install_date", "end_date", "duration_days", "failure_event", "end_disposition",
        ])
        wr.writerows(rows)
    return n_sp, int(s2["evt"].sum())


def _write_thermal_files(out_dir, w, rng):
    idle_path = os.path.join(out_dir, WD.FILES["idle_tsv"])
    act_path = os.path.join(out_dir, WD.FILES["active_csv"])
    site_names = [s for s, _ in WD.SITES]
    site_probs = np.array([c for _, c in WD.SITES], dtype=float)
    site_probs /= site_probs.sum()

    # --- Idle ambient circulation baseline TSV ---
    tot_idle = sum(len(w["s3"][q]["X_idle"]) for q in WD.QUARTERS)
    idle_ids = _nonconst_ids(rng, "IB_", tot_idle, start=4101, max_step=7)
    idle_rows = []
    idx = 0
    for q in WD.QUARTERS:
        sw = WD.CAMPAIGN_META[q]["season_window"]
        d = w["s3"][q]
        ni = len(d["X_idle"])
        sites_q = rng.choice(site_names, size=ni, p=site_probs)
        t_mean = SEASON_TEMP_MEAN[sw]
        for j in range(ni):
            yr = int(d["yr_idle"][j])
            odate = _rand_date_in_year(rng, yr, months=SEASON_MONTHS[sw])
            t_c = round(t_mean + SEASON_TEMP_SD * float(d["X_idle"][j]), 4)
            idle_rows.append((
                idle_ids[idx],
                odate,
                yr,
                sw,
                str(sites_q[j]),
                f"{t_c:.4f}",
                f"{float(d['B_idle'][j]):.2f}",
            ))
            idx += 1

    idle_rows.sort(key=lambda r: (r[1], r[0]))
    with open(idle_path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, delimiter="\t")
        wr.writerow([
            "baseline_id", "obs_date", "obs_year", "season_window",
            "plant_site", "intake_water_celsius", "idle_delta_t_k",
        ])
        wr.writerows(idle_rows)

    # --- Active thermal telemetry CSV (+ 947 scheduled maintenance outage rows, GEN-1 +273.15 offset) ---
    tot_act = sum(len(w["s3"][q]["X_act"]) for q in WD.QUARTERS)
    n_outage = 947
    act_ids = _nonconst_ids(rng, "TH_", tot_act + n_outage, start=5019, max_step=7)
    act_rows = []
    idx = 0
    gen1_count = 0

    for q in WD.QUARTERS:
        sw = WD.CAMPAIGN_META[q]["season_window"]
        d = w["s3"][q]
        na = len(d["X_act"])
        sites_q = rng.choice(site_names, size=na, p=site_probs)
        loads_q = np.round(np.clip(rng.normal(26.4, 5.1, size=na), 12.4, 41.8), 2)
        t_mean = SEASON_TEMP_MEAN[sw]
        for j in range(na):
            yr = int(d["yr_act"][j])
            odate = _rand_date_in_year(rng, yr, months=SEASON_MONTHS[sw])
            if odate <= "2024-03-31":
                lgen = "GEN-1"
                w_raw = float(d["W_act"][j]) + 273.15
                gen1_count += 1
            elif odate <= "2025-09-30":
                lgen = "GEN-2"
                w_raw = float(d["W_act"][j])
            else:
                lgen = "GEN-3"
                w_raw = float(d["W_act"][j])
            t_c = round(t_mean + SEASON_TEMP_SD * float(d["X_act"][j]), 4)
            act_rows.append((
                act_ids[idx],
                odate,
                yr,
                sw,
                str(sites_q[j]),
                lgen,
                "ACTIVE_PRODUCTION",
                f"{float(loads_q[j]):.2f}",
                f"{t_c:.4f}",
                f"{w_raw:.2f}",
            ))
            idx += 1

    # Add 947 scheduled maintenance outage rows (blank or 0.00 active_load_mw) spread across 2023-2026 & seasons
    out_seasons = rng.choice(["Q1", "Q2", "Q3", "Q4"], size=n_outage, p=[0.27, 0.24, 0.22, 0.27])
    out_years = rng.choice([2023, 2024, 2025, 2026], size=n_outage, p=[0.24, 0.26, 0.25, 0.25])
    out_sites = rng.choice(site_names, size=n_outage, p=site_probs)
    for k in range(n_outage):
        sw = str(out_seasons[k])
        yr = int(out_years[k])
        odate = _rand_date_in_year(rng, yr, months=SEASON_MONTHS[sw])
        t_c = round(SEASON_TEMP_MEAN[sw] + float(rng.normal(0.0, 2.9)), 4)
        base_dt = max(1.2, round(float(rng.normal(6.8, 2.4)), 2))
        if odate <= "2024-03-31":
            lgen = "GEN-1"
            w_raw = base_dt + 273.15
        elif odate <= "2025-09-30":
            lgen = "GEN-2"
            w_raw = base_dt
        else:
            lgen = "GEN-3"
            w_raw = base_dt
        load_str = "" if rng.uniform() < 0.54 else "0.00"
        act_rows.append((
            act_ids[idx],
            odate,
            yr,
            sw,
            str(out_sites[k]),
            lgen,
            "SCHEDULED_OUTAGE",
            load_str,
            f"{t_c:.4f}",
            f"{w_raw:.2f}",
        ))
        idx += 1

    act_rows.sort(key=lambda r: (r[1], r[0]))
    with open(act_path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "telemetry_id", "obs_date", "obs_year", "season_window", "plant_site",
            "logger_gen", "operating_state", "active_load_mw",
            "intake_water_celsius", "active_delta_t_raw",
        ])
        wr.writerows(act_rows)
    return len(idle_rows), len(act_rows), n_outage, gen1_count


def _write_schedule_json(out_dir):
    path = os.path.join(out_dir, WD.FILES["schedule_json"])
    payload = {
        "document_ref": "SP-SCHED-2027-RATIFIED",
        "organization": WD.ORG,
        "plan_year": WD.PLAN_YEAR,
        "ratified_date": "2026-12-15",
        "approved_by": WD.PEOPLE["director"],
        "active_skids_total": CORE.N_FLEET,
        "covenant_ceiling_eur_m": CORE.CEILING_EUR_M,
        "severe_shutdown_cost_eur": int(round(CORE.C_EVENT_EUR_M * 1_000_000)),
        "quarters": [
            {
                "quarter": q,
                "campaign_code": WD.CAMPAIGN_META[q]["campaign_code"],
                "alloy_grade": WD.CAMPAIGN_META[q]["alloy_grade"],
                "thermal_regime": WD.CAMPAIGN_META[q]["thermal_regime"],
                "season_window": WD.CAMPAIGN_META[q]["season_window"],
                "T_PM_days": WD.CAMPAIGN_META[q]["pm_interval_days"],
            }
            for q in WD.QUARTERS
        ],
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    return len(payload["quarters"])


def _write_distractors(out_dir, rng):
    # 1. Flanders alloy supplier batch certificates JSON
    mills = ["Gent Staalwerken NV", "Charleroi Special Alloys SA", "Krefeld Edelstahl GmbH", "Dunkerque Inox SAS"]
    grades = ["316Ti-CR1", "316Ti-CR2", "321H-CR3", "347H-CR4"]
    certs = []
    cert_ids = _nonconst_ids(rng, "MILL_", 48, start=7103, max_step=19)
    for i in range(48):
        yr = int(rng.choice([2024, 2025, 2026], p=[0.28, 0.34, 0.38]))
        certs.append({
            "certificate_id": cert_ids[i],
            "mill_supplier": str(mills[i % len(mills)]),
            "alloy_grade": str(grades[int(rng.integers(0, len(grades)))]),
            "delivery_date": _rand_date_in_year(rng, yr),
            "batch_mass_tonnes": round(float(rng.uniform(14.5, 42.8)), 2),
            "chromium_wt_pct": round(float(rng.normal(17.2, 0.38)), 2),
            "nickel_wt_pct": round(float(rng.normal(11.1, 0.45)), 2),
            "molybdenum_wt_pct": round(float(rng.normal(2.12, 0.14)), 2),
            "yield_strength_mpa": round(float(rng.normal(248.0, 14.5)), 1),
            "en_10204_type": "3.1",
        })
    certs.sort(key=lambda r: (r["delivery_date"], r["certificate_id"]))
    with open(os.path.join(out_dir, WD.FILES["alloy_json"]), "w", encoding="utf-8") as fh:
        json.dump({"organization": WD.ORG, "as_of": "2026-12-21", "certificates": certs}, fh, indent=2)

    # 2. Belgian statutory pressure-vessel technician licensing roster XLSX
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "PED Licensing Roster"
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111111")
    thin = Side(border_style="thin", color="CCCCCC")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers = [
        "Licence Code", "Site Assignment", "PED Category", "VCA Level",
        "Issue Date", "Renewal Due Date", "Status", "Completed Audits 2026",
    ]
    ws.append(headers)
    for j in range(1, len(headers) + 1):
        c = ws.cell(1, j)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = bdr

    lic_ids = _nonconst_ids(rng, "BE_PED_", 64, start=8201, max_step=17)
    site_list = [s for s, _ in WD.SITES]
    for i in range(64):
        iss_yr = int(rng.choice([2023, 2024, 2025, 2026], p=[0.20, 0.30, 0.30, 0.20]))
        iss_dt = _rand_date_in_year(rng, iss_yr, max_date=dt.date(2026, 12, 15))
        d_obj = dt.date.fromisoformat(iss_dt)
        # Keep renewal dates strictly <= 2026-12-31? No, licences renew in 2027-2029 — WAIT: leak.py sweep 9 flags dates > as_of!
        # Let's store "Validity Years" (3 or 4) instead of future expiry dates so zero dates > 2026-12-31 appear!
        val_yrs = int(rng.choice([3, 4]))
        row_vals = [
            lic_ids[i],
            site_list[int(rng.integers(0, len(site_list)))],
            str(rng.choice(["CAT-III", "CAT-IV"], p=[0.35, 0.65])),
            str(rng.choice(["VCA-Basis", "VCA-VOL"], p=[0.30, 0.70])),
            iss_dt,
            f"{val_yrs} years",
            str(rng.choice(["CURRENT", "RENEWAL_QUEUED"], p=[0.92, 0.08])),
            int(rng.integers(4, 23)),
        ]
        ws.append(row_vals)
        for j in range(1, len(headers) + 1):
            c = ws.cell(i + 2, j)
            c.font = body_font
            c.border = bdr
            if j == 8:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right")

    # Replace header 6 to "Validity Term"
    ws.cell(1, 6).value = "Validity Term"
    widths = [18, 16, 15, 13, 14, 14, 18, 22]
    for j, wd in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = wd
    ws.freeze_panes = "A2"
    op_path = os.path.join(out_dir, WD.FILES["operator_xlsx"])
    wb.save(op_path)
    PP.normalize_ooxml(
        op_path,
        creator=WD.PEOPLE["seals"],
        last_by=WD.PEOPLE["seals"],
        created=WD.OP_XLSX_CREATED_UTC,
        modified=WD.OP_XLSX_MODIFIED_UTC,
        title="Belgian Statutory Pressure-Vessel Technician Licensing Register",
        excel=True,
        company=WD.ORG,
    )

    # 3. Antwerp port cryogenic nitrogen tariff bulletin TXT
    months = [
        ("2026-01", 148.40, 14.20), ("2026-02", 151.15, 14.20), ("2026-03", 144.80, 14.20),
        ("2026-04", 139.65, 13.85), ("2026-05", 136.90, 13.85), ("2026-06", 134.25, 13.85),
        ("2026-07", 132.70, 13.50), ("2026-08", 135.10, 13.50), ("2026-09", 141.30, 13.50),
        ("2026-10", 146.55, 14.10), ("2026-11", 153.80, 14.10), ("2026-12", 158.25, 14.60),
    ]
    lines = [
        "ANTWERP CHEMICAL CLUSTER - CRYOGENIC INDUSTRIAL GAS TERMINAL BULLETIN",
        "Publication Date: 2026-12-22  |  Reference: ACC-LN2-2026-12",
        "Distribution: Schelde Basin Industrial Pipeline Subscribers",
        "",
        "Monthly Bulk Liquid Nitrogen (LN2) Wholesale Spot Reference and Pipeline Compression Surcharges (2026):",
        "",
        "Month     Spot LN2 (EUR/tonne)   Pipeline Surcharge (EUR/tonne)",
        "----------------------------------------------------------------",
    ]
    for ym, sp, sur in months:
        lines.append(f"{ym}   {sp:18.2f}   {sur:28.2f}")
    lines.extend([
        "",
        "Notes:",
        "- Quoted rates apply to bulk cryogenic purge supply across Beveren, Zwijndrecht, and Antwerp Right Bank.",
        "- Figures exclude Belgian excise duties and seasonal barge demurrage adjustments.",
    ])
    with open(os.path.join(out_dir, WD.FILES["tariff_txt"]), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return 48, 64, len(months)


def generate_pack(out_dir):
    """Build all 9 data files inside out_dir deterministically from core.simulate_world(SEED)."""
    w = CORE.simulate_world(WD.SEED)
    rng = np.random.default_rng(WD.SEED + 1800)

    skid_ids = _nonconst_ids(rng, "SK_", CORE.N_FLEET, start=10003, max_step=11)
    skid_sites = _site_array(rng)

    n_bench, n_skids, n_fw = _write_sqlite(out_dir, w, skid_ids, skid_sites, rng)
    n_field, n_fw32 = _write_field_csv(out_dir, w, rng)
    n_spells, n_fails = _write_seals_csv(out_dir, w, skid_ids, skid_sites, rng)
    n_idle, n_act_tot, n_outage, n_gen1 = _write_thermal_files(out_dir, w, rng)
    n_q = _write_schedule_json(out_dir)
    n_certs, n_lic, n_tar = _write_distractors(out_dir, rng)

    return {
        "bench": n_bench, "skids": n_skids, "fw_revs": n_fw,
        "field": n_field, "field_fw32": n_fw32,
        "spells": n_spells, "seal_failures": n_fails,
        "idle": n_idle, "active_total": n_act_tot, "active_outage": n_outage, "active_gen1": n_gen1,
        "schedule_quarters": n_q,
        "distractors": {"alloy_certs": n_certs, "licenses": n_lic, "tariff_months": n_tar},
    }


import math  # noqa: E402
