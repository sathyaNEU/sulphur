#!/usr/bin/env python3
"""Write ag_task9/metadata.json listing all 15 shipped files with neutral source/license records."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCRIPTIONS = {
    "BCRBFA_Freshet_Levee_Standard_2027.pdf": "Statutory circular BCRBFA-FLD-2027 setting active sub-basin scope, the 320 cm levee reinforcement threshold, and three hydraulic stage components.",
    "BCRBFA_Hydrometric_Operations_Manual_2026.pdf": "Hydrometric telemetry and registry operations manual documenting 2024 to 2026 feed conventions, legacy station codes, and archive schemas.",
    "basin_code_crosswalk.csv": "One-to-one mapping between pre-2025 five-character legacy sub-basin codes (BC-B1 to BC-B6) and canonical eight-character BCRBFA identifiers.",
    "basin_levee_roster_2027.xlsx": "2027 provincial sub-basin levee compliance roster listing active and preliminary draft sub-basin records, watershed areas, and active gauges.",
    "annual_hydrometric_bulletin_2024_2026.xlsx": "Annual basin gauging activity summary covering active station counts, telemetry uptime percentages, field inspections, and service days.",
    "daily_storm_gauge_bypass_2024_2026.csv": "Daily 2024 to 2026 sub-basin storm inflow, emergency spillway bypass diversion, downstream compliance gauge stage, and gate operational status log.",
    "bypass_channel_rating_log_2024_2026.csv": "Scheduled 2024 to 2026 off-storm bypass channel calibration releases recording test bypass discharges and measured downstream stage drawdowns.",
    "design_storm_bypass_plan_2027.xlsx": "2027 sub-basin design-storm inflow and permitted emergency bypass allowance schedule across active and preliminary draft versions.",
    "daily_catchment_storage_2024_2026.csv": "Daily 2024 to 2026 catchment rainfall-snowmelt inflow, end-of-day soil-and-channel storage index, and detention gauge stage records.",
    "freshet_inflow_scenario_2027.xlsx": "2027 spring freshet 6-day design inflow profiles and Day-0 antecedent catchment storage baselines across active and draft schedules.",
    "bridge_pier_backwater_log_2024_2026.csv": "Event-level 2024 to 2026 cross-section hydraulic survey log of channel discharge, surface woody-debris index, and bridge-pier water stage.",
    "watershed_debris_outlook_2027.xlsx": "2027 watershed peak flow and timber-salvage woody-debris loading outlook across active and preliminary draft planning records.",
    "bcrbfa_vehicle_fleet_review_2026.pdf": "Administrative ten-month 2026 district yard 4x4 utility vehicle utilization, mileage, and workshop maintenance summary.",
    "depot_fuel_invoices_2026.csv": "2026 administrative vehicle fuel purchase invoices across six provincial district yards.",
    "station_office_utilities_2026.xlsx": "Monthly 2026 regional depot office electricity and natural gas utility billing records.",
}


def write_metadata() -> None:
    files = sorted(os.listdir(TARGET_DIR))
    entries = []
    for fname in files:
        fpath = os.path.join(TARGET_DIR, fname)
        entries.append({
            "filename": fname,
            "size_bytes": os.path.getsize(fpath),
            "source": "Synthetic in-house generation (ag_task9/generator/pack.py and docs.py, seed 9031)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic)",
            "description": DESCRIPTIONS[fname],
        })
    payload = {
        "task": "ag_task9",
        "world": "British Columbia River Basin Flood Authority (BCRBFA), Canada",
        "as_of_date": "2026-12-31",
        "source": "Synthetic in-house hydrometric simulation (seed 9031)",
        "pull_date": "2026-12-31",
        "license": "CC0-1.0",
        "file_count": len(entries),
        "files": entries,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(entries)} files).")


if __name__ == "__main__":
    write_metadata()
