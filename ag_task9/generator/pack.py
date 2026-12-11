#!/usr/bin/env python3
"""Generate the 12 data files (6 CSV + 6 XLSX) for ag_task9 v3 (BCRBFA Canada) from core.py DGP."""
from __future__ import annotations

import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

BASINS = core.BASINS
BASIN_NAMES = core.BASIN_NAMES
LEGACY_MAP = {
    "FRAS-LOW": "BC-B1",
    "THOM-KAM": "BC-B2",
    "SKEE-TER": "BC-B3",
    "COLU-REV": "BC-B4",
    "PEAC-FSJ": "BC-B5",
    "NECH-PRG": "BC-B6",
}
HYD_ZONES = {
    "FRAS-LOW": "Lower Mainland",
    "THOM-KAM": "Thompson-Okanagan",
    "SKEE-TER": "North Coast",
    "COLU-REV": "Kootenay-Columbia",
    "PEAC-FSJ": "Peace River",
    "NECH-PRG": "Central Interior",
}
PRIMARY_GAUGES = {
    "FRAS-LOW": "HYD-08MH-024",
    "THOM-KAM": "HYD-08LF-051",
    "SKEE-TER": "HYD-08EF-001",
    "COLU-REV": "HYD-08ND-011",
    "PEAC-FSJ": "HYD-07FA-004",
    "NECH-PRG": "HYD-08JC-001",
}
WATERSHED_KM2 = {
    "FRAS-LOW": 21840,
    "THOM-KAM": 16420,
    "SKEE-TER": 19150,
    "COLU-REV": 14880,
    "PEAC-FSJ": 24610,
    "NECH-PRG": 17390,
}
ACTIVE_STATIONS = {
    "FRAS-LOW": 24,
    "THOM-KAM": 19,
    "SKEE-TER": 17,
    "COLU-REV": 16,
    "PEAC-FSJ": 21,
    "NECH-PRG": 15,
}
CUTOVER_DATE = dt.date(2025, 1, 1)
BASE_DATE = dt.date(2024, 1, 2)  # 2024-01-02 + t (0..1094) -> exact 365 days/yr through 2026-12-31!


def _fmt_date(d: dt.date, rng: np.random.Generator) -> str:
    if rng.random() < 0.22:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")


def _encode_basin(b: str, d: dt.date) -> str:
    return LEGACY_MAP[b] if d < CUTOVER_DATE else b


def _style_xlsx(wb: openpyxl.Workbook, ws, headers: list[str], rows: list[list], widths: list[int] | None = None) -> None:
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1E293B")
    ws.append(headers)
    for ci in range(1, len(headers) + 1):
        c = ws.cell(1, ci)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
    for r in rows:
        ws.append(r)
    for ri in range(2, len(rows) + 2):
        for ci in range(1, len(headers) + 1):
            ws.cell(ri, ci).font = body_font
    ws.freeze_panes = "A2"
    if widths:
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    else:
        for ci, h in enumerate(headers, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = max(14, len(h) + 4)


def _save_xlsx(path: str, sheet_name: str, headers: list[str], rows: list[list],
               creator: str, created: dt.datetime, modified: dt.datetime, widths: list[int] | None = None) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    _style_xlsx(wb, ws, headers, rows, widths)
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator=creator,
        last_by=creator,
        created=created.strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=modified.strftime("%Y-%m-%dT%H:%M:%SZ"),
        company="British Columbia River Basin Flood Authority",
        excel=True,
    )


def _write_csv(path: str, headers: list[str], rows: list[list]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def generate_pack(target_dir: str) -> None:
    os.makedirs(target_dir, exist_ok=True)
    d1 = core.generate_step1_data(core.SEED + 101)
    d2 = core.generate_step2_data(core.SEED + 202)
    d3 = core.generate_step3_data(core.SEED + 303)
    rng_m = np.random.default_rng(core.SEED + 777)

    # 1. basin_code_crosswalk.csv
    xwalk_rows = [
        [LEGACY_MAP[b], b, BASIN_NAMES[b], HYD_ZONES[b], PRIMARY_GAUGES[b], "2025-01-01"]
        for b in BASINS
    ]
    _write_csv(
        os.path.join(target_dir, "basin_code_crosswalk.csv"),
        ["legacy_basin_code", "canonical_basin_code", "basin_name", "hydrometric_zone", "primary_gauge_id", "cutover_date"],
        xwalk_rows,
    )

    # 2. basin_levee_roster_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    roster_rows = []
    for idx, b in enumerate(BASINS, start=1):
        roster_rows.append([
            f"LEV-2027-0{idx}", b, BASIN_NAMES[b], "ACTIVE_2027", HYD_ZONES[b],
            PRIMARY_GAUGES[b], WATERSHED_KM2[b], ACTIVE_STATIONS[b], 320.0,
        ])
    # Superseded DRAFT_2026 rows (excluded by standard Sec 1.1)
    roster_rows.append([
        "LEV-2026-D1", "FRAS-LOW", BASIN_NAMES["FRAS-LOW"], "DRAFT_2026", HYD_ZONES["FRAS-LOW"],
        PRIMARY_GAUGES["FRAS-LOW"], 21400, 22, 345.0,
    ])
    roster_rows.append([
        "LEV-2026-D2", "PEAC-FSJ", BASIN_NAMES["PEAC-FSJ"], "DRAFT_2026", HYD_ZONES["PEAC-FSJ"],
        PRIMARY_GAUGES["PEAC-FSJ"], 24100, 19, 290.0,
    ])
    _save_xlsx(
        os.path.join(target_dir, "basin_levee_roster_2027.xlsx"),
        "Basin_Roster_2027",
        ["roster_id", "basin_code", "basin_name", "status", "hydrometric_zone",
         "primary_gauge_id", "watershed_area_km2", "active_gauge_count", "statutory_threshold_cm"],
        roster_rows,
        creator="Christine Owen",
        created=dt.datetime(2026, 12, 18, 10, 12, 0),
        modified=dt.datetime(2026, 12, 29, 16, 40, 0),
        widths=[14, 13, 32, 14, 20, 16, 20, 18, 22],
    )

    # 3. annual_hydrometric_bulletin_2024_2026.xlsx (purely factual monitoring counts, alphabetically sorted, zero stage/rank)
    bul_rows = []
    rng_bul = np.random.default_rng(core.SEED + 881)
    for b in sorted(BASINS):
        base_st = ACTIVE_STATIONS[b]
        for yr in (2024, 2025, 2026):
            st_cnt = base_st - (1 if yr == 2024 and b in ("FRAS-LOW", "SKEE-TER") else 0)
            uptime = round(float(rng_bul.uniform(97.8, 99.6)), 2)
            insp = int(st_cnt * rng_bul.uniform(3.2, 4.7))
            maint_days = int(rng_bul.integers(11, 29))
            bul_rows.append([b, BASIN_NAMES[b], yr, WATERSHED_KM2[b], st_cnt, uptime, insp, maint_days])
    _save_xlsx(
        os.path.join(target_dir, "annual_hydrometric_bulletin_2024_2026.xlsx"),
        "Basin_Monitoring_2024_2026",
        ["basin_code", "basin_name", "calendar_year", "watershed_area_km2",
         "active_stations", "telemetry_uptime_pct", "field_inspections", "scheduled_service_days"],
        bul_rows,
        creator="Sherri Brown",
        created=dt.datetime(2026, 12, 20, 11, 5, 0),
        modified=dt.datetime(2026, 12, 30, 9, 45, 0),
        widths=[13, 32, 14, 19, 16, 20, 17, 22],
    )

    # 4. daily_storm_gauge_bypass_2024_2026.csv (6,570 unique + 130 exact duplicate replays = 6,700 rows)
    s1_rows = []
    for idx in range(len(d1["yr"])):
        t = int(d1["day"][idx])
        obs_d = BASE_DATE + dt.timedelta(days=t)
        assert obs_d.year == int(d1["yr"][idx]), f"Year mismatch at t={t}: {obs_d} vs {d1['yr'][idx]}"
        b = str(d1["basin"][idx])
        oid = f"SGB-{idx + 1:05d}"
        status = "GATE_MAINTENANCE" if int(d1["outage"][idx]) == 1 else "NORMAL_OPS"
        s1_rows.append([
            oid, _fmt_date(obs_d, rng_m), _encode_basin(b, obs_d),
            f"{float(d1['q'][idx]):.3f}", f"{float(d1['d'][idx]):.3f}",
            f"{float(d1['y_rec'][idx]):.3f}", status,
        ])
    dup_idx1 = rng_m.choice(len(s1_rows), size=130, replace=False)
    for di in dup_idx1:
        s1_rows.append(list(s1_rows[int(di)]))
    perm1 = rng_m.permutation(len(s1_rows))
    s1_rows = [s1_rows[int(i)] for i in perm1]
    _write_csv(
        os.path.join(target_dir, "daily_storm_gauge_bypass_2024_2026.csv"),
        ["gauge_obs_id", "obs_date", "basin_code", "storm_inflow_m3s",
         "bypass_diversion_m3s", "recorded_stage_cm", "gate_ops_status"],
        s1_rows,
    )

    # 5. bypass_channel_rating_log_2024_2026.csv (480 unique + 12 exact duplicate replays = 492 rows)
    gt_rows = []
    for idx in range(len(d1["gt_yr"])):
        yr = int(d1["gt_yr"][idx])
        # Off-storm dry-season / shoulder calibration dates within yr (2024-01-02..2026-12-31)
        mo = int(rng_m.choice([2, 3, 7, 8, 9, 10]))
        day_m = int(rng_m.integers(2, 28))
        td = dt.date(yr, mo, day_m)
        b = str(d1["gt_basin"][idx])
        gt_rows.append([
            f"BGT-{idx + 1:04d}", _fmt_date(td, rng_m), _encode_basin(b, td),
            f"{float(d1['gt_d'][idx]):.3f}", f"{float(d1['gt_drop'][idx]):.3f}", "OFF_STORM_CALIBRATION",
        ])
    dup_gt = rng_m.choice(len(gt_rows), size=12, replace=False)
    for di in dup_gt:
        gt_rows.append(list(gt_rows[int(di)]))
    perm_gt = rng_m.permutation(len(gt_rows))
    gt_rows = [gt_rows[int(i)] for i in perm_gt]
    _write_csv(
        os.path.join(target_dir, "bypass_channel_rating_log_2024_2026.csv"),
        ["gate_test_id", "test_date", "basin_code", "test_bypass_m3s",
         "measured_stage_drop_cm", "test_protocol"],
        gt_rows,
    )

    # 6. design_storm_bypass_plan_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    p27_s1 = d1["plan_2027"]
    hab_refs = {
        "FRAS-LOW": "BC-HAB-2027-01",
        "THOM-KAM": "BC-HAB-2027-02 (Chinook Minimum Pool)",
        "SKEE-TER": "BC-HAB-2027-03",
        "COLU-REV": "BC-HAB-2027-04",
        "PEAC-FSJ": "BC-HAB-2027-05 (Floodway Reserve)",
        "NECH-PRG": "BC-HAB-2027-06",
    }
    s1_plan_rows = []
    for idx, b in enumerate(BASINS, start=1):
        s1_plan_rows.append([
            f"DSP-2027-0{idx}", b, "ACTIVE_2027",
            float(p27_s1[b]["q27"]), float(p27_s1[b]["d27"]), hab_refs[b],
        ])
    s1_plan_rows.append(["DSP-2026-D1", "THOM-KAM", "DRAFT_2026", 315.0, 165.0, "PRELIM-2026-DRAFT"])
    s1_plan_rows.append(["DSP-2026-D2", "PEAC-FSJ", "DRAFT_2026", 295.0, 55.0, "PRELIM-2026-DRAFT"])
    _save_xlsx(
        os.path.join(target_dir, "design_storm_bypass_plan_2027.xlsx"),
        "Design_Storm_Plan_2027",
        ["plan_id", "basin_code", "status", "design_inflow_2027_m3s",
         "approved_bypass_cap_2027_m3s", "habitat_rule_ref"],
        s1_plan_rows,
        creator="Cheryl Price",
        created=dt.datetime(2026, 12, 19, 9, 30, 0),
        modified=dt.datetime(2026, 12, 29, 15, 10, 0),
        widths=[14, 13, 14, 24, 28, 36],
    )

    # 7. daily_catchment_storage_2024_2026.csv (6,570 unique + 130 duplicates = 6,700 rows)
    s2_rows = []
    for idx in range(len(d2["yr"])):
        t = int(d2["day"][idx])
        obs_d = BASE_DATE + dt.timedelta(days=t)
        assert obs_d.year == int(d2["yr"][idx])
        b = str(d2["basin"][idx])
        s2_rows.append([
            f"CST-{idx + 1:05d}", _fmt_date(obs_d, rng_m), _encode_basin(b, obs_d),
            f"{float(d2['inflow'][idx]):.3f}", f"{float(d2['storage'][idx]):.3f}",
            f"{float(d2['h2'][idx]):.3f}",
        ])
    dup_idx2 = rng_m.choice(len(s2_rows), size=130, replace=False)
    for di in dup_idx2:
        s2_rows.append(list(s2_rows[int(di)]))
    perm2 = rng_m.permutation(len(s2_rows))
    s2_rows = [s2_rows[int(i)] for i in perm2]
    _write_csv(
        os.path.join(target_dir, "daily_catchment_storage_2024_2026.csv"),
        ["storage_obs_id", "obs_date", "basin_code", "daily_inflow_mm",
         "catchment_storage_mm", "detention_stage_cm"],
        s2_rows,
    )

    # 8. freshet_inflow_scenario_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    seq27 = d2["seq_2027"]
    s2_plan_rows = []
    for idx, b in enumerate(BASINS, start=1):
        iv = seq27[b]["i_seq"]
        s2_plan_rows.append([
            f"FRS-2027-0{idx}", b, "ACTIVE_2027", float(seq27[b]["s0"]),
            float(iv[0]), float(iv[1]), float(iv[2]), float(iv[3]), float(iv[4]), float(iv[5]),
        ])
    s2_plan_rows.append(["FRS-2026-D1", "SKEE-TER", "DRAFT_2026", 44.0, 18.0, 18.0, 20.0, 20.0, 22.0, 24.0])
    s2_plan_rows.append(["FRS-2026-D2", "NECH-PRG", "DRAFT_2026", 54.0, 46.0, 48.0, 50.0, 50.0, 52.0, 54.0])
    _save_xlsx(
        os.path.join(target_dir, "freshet_inflow_scenario_2027.xlsx"),
        "Freshet_Scenario_2027",
        ["scenario_id", "basin_code", "status", "day0_antecedent_storage_mm",
         "day1_inflow_mm", "day2_inflow_mm", "day3_inflow_mm",
         "day4_inflow_mm", "day5_inflow_mm", "day6_inflow_mm"],
        s2_plan_rows,
        creator="Jimmy Mueller",
        created=dt.datetime(2026, 12, 21, 13, 15, 0),
        modified=dt.datetime(2026, 12, 30, 11, 20, 0),
        widths=[14, 13, 14, 26, 15, 15, 15, 15, 15, 15],
    )

    # 9. bridge_pier_backwater_log_2024_2026.csv (9,600 unique + 150 duplicates = 9,750 rows)
    s3_rows = []
    for idx in range(len(d3["yr"])):
        yr = int(d3["yr"][idx])
        day_off = int(rng_m.integers(1 if yr == 2024 else 0, 365))
        sd = dt.date(yr, 1, 1) + dt.timedelta(days=day_off)
        b = str(d3["basin"][idx])
        s3_rows.append([
            f"BPW-{idx + 1:05d}", _fmt_date(sd, rng_m), _encode_basin(b, sd),
            f"{float(d3['flow'][idx]):.3f}", f"{float(d3['debris'][idx]):.4f}",
            f"{float(d3['h3'][idx]):.3f}",
        ])
    dup_idx3 = rng_m.choice(len(s3_rows), size=150, replace=False)
    for di in dup_idx3:
        s3_rows.append(list(s3_rows[int(di)]))
    perm3 = rng_m.permutation(len(s3_rows))
    s3_rows = [s3_rows[int(i)] for i in perm3]
    _write_csv(
        os.path.join(target_dir, "bridge_pier_backwater_log_2024_2026.csv"),
        ["survey_event_id", "survey_date", "basin_code", "channel_flow_m3s",
         "woody_debris_index", "bridge_stage_cm"],
        s3_rows,
    )

    # 10. watershed_debris_outlook_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026; NO bankfull hint column!)
    o27 = d3["outlook_2027"]
    salv_zones = {
        "FRAS-LOW": "Zone-LM (Mixed Riparian)",
        "THOM-KAM": "Zone-TK (Interior Dry)",
        "SKEE-TER": "Zone-SK (Coastal Cedar)",
        "COLU-REV": "Zone-CR (2025-26 Burn Scar & Salvage)",
        "PEAC-FSJ": "Zone-PF (Boreal Foothills)",
        "NECH-PRG": "Zone-NP (Granite Shield)",
    }
    s3_plan_rows = []
    for idx, b in enumerate(BASINS, start=1):
        s3_plan_rows.append([
            f"WDO-2027-0{idx}", b, "ACTIVE_2027",
            float(o27[b]["f27"]), float(o27[b]["w27"]), salv_zones[b],
        ])
    s3_plan_rows.append(["WDO-2026-D1", "COLU-REV", "DRAFT_2026", 155.0, 0.25, "PRELIM-2026-DRAFT"])
    s3_plan_rows.append(["WDO-2026-D2", "NECH-PRG", "DRAFT_2026", 185.0, 1.35, "PRELIM-2026-DRAFT"])
    _save_xlsx(
        os.path.join(target_dir, "watershed_debris_outlook_2027.xlsx"),
        "Debris_Outlook_2027",
        ["outlook_id", "basin_code", "status", "forecast_peak_flow_2027_m3s",
         "forecast_debris_index_2027", "timber_salvage_zone"],
        s3_plan_rows,
        creator="Alison Williams",
        created=dt.datetime(2026, 12, 22, 10, 40, 0),
        modified=dt.datetime(2026, 12, 30, 14, 15, 0),
        widths=[14, 13, 14, 28, 26, 34],
    )

    # 11. Distractor CSV: depot_fuel_invoices_2026.csv (varied monthly counts, natural dates, realistic BC CAD prices)
    depots = ["Mission", "Kamloops", "Terrace", "Revelstoke", "Fort Nelson", "Prince George"]
    fuel_types = [
        ("CLEAR_DIESEL", 1.78, 1.96),
        ("REGULAR_UNLEADED", 1.66, 1.84),
        ("PREMIUM_UNLEADED", 1.88, 2.08),
        ("DIESEL_EXHAUST_FLUID", 1.12, 1.34),
    ]
    rng_f = np.random.default_rng(core.SEED + 991)
    fuel_rows = []
    inv_no = 1
    for mo in range(1, 13):
        n_mo = int(rng_f.integers(16, 27))
        max_day = 28 if mo == 2 else (30 if mo in (4, 6, 9, 11) else 31)
        for _ in range(n_mo):
            day_i = int(rng_f.integers(1, max_day + 1))
            if mo == 12 and day_i > 29:
                day_i = int(rng_f.integers(1, 29))
            d_inv = dt.date(2026, mo, day_i)
            dep = depots[int(rng_f.integers(0, len(depots)))]
            ft_i = int(rng_f.choice([0, 0, 0, 1, 1, 2, 3]))
            ftype, p_lo, p_hi = fuel_types[ft_i]
            litres = round(float(rng_f.uniform(18.0, 96.0) if ftype != "DIESEL_EXHAUST_FLUID" else rng_f.uniform(10.0, 40.0)), 1)
            unit_p = round(float(rng_f.uniform(p_lo, p_hi)), 3)
            total_cad = round(litres * unit_p, 2)
            fuel_rows.append([
                f"FLT-2026-{inv_no:04d}", d_inv.strftime("%Y-%m-%d"), dep, ftype,
                f"{litres:.1f}", f"{unit_p:.3f}", f"{total_cad:.2f}",
            ])
            inv_no += 1
    _write_csv(
        os.path.join(target_dir, "depot_fuel_invoices_2026.csv"),
        ["invoice_id", "invoice_date", "district_yard", "fuel_grade",
         "volume_litres", "unit_price_cad", "invoice_total_cad"],
        fuel_rows,
    )

    # 12. Distractor XLSX: station_office_utilities_2026.xlsx (72 monthly depot utility rows scaled by office area)
    office_m2 = {"Mission": 420, "Kamloops": 360, "Terrace": 340, "Revelstoke": 280, "Fort Nelson": 310, "Prince George": 350}
    winter_fac = [1.45, 1.38, 1.18, 0.92, 0.76, 0.68, 0.72, 0.74, 0.85, 1.05, 1.28, 1.48]
    rng_u = np.random.default_rng(core.SEED + 992)
    util_rows = []
    for dep in depots:
        area = office_m2[dep]
        for mo in range(1, 13):
            kwh = int(round(area * rng_u.uniform(11.5, 14.2) * (0.85 + 0.25 * winter_fac[mo - 1])))
            gj = round(float(area * 0.042 * winter_fac[mo - 1] * rng_u.uniform(0.88, 1.12)), 1)
            bill_cad = round(kwh * 0.132 + gj * 11.45 + 48.0, 2)
            util_rows.append([f"2026-{mo:02d}", dep, area, kwh, gj, bill_cad])
    _save_xlsx(
        os.path.join(target_dir, "station_office_utilities_2026.xlsx"),
        "Office_Utilities_2026",
        ["billing_month", "district_yard", "office_area_m2", "electricity_kwh",
         "natural_gas_gj", "total_utility_cad"],
        util_rows,
        creator="Rebecca Adams",
        created=dt.datetime(2026, 12, 23, 11, 45, 0),
        modified=dt.datetime(2026, 12, 30, 15, 30, 0),
        widths=[14, 18, 16, 17, 16, 19],
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated 12 CSV/XLSX files for ag_task9.")
