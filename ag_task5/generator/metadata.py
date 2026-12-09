#!/usr/bin/env python3
"""Write ag_task5/metadata.json recording exact provenance, checksums, and neutral file roles."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "LPA_Ergonomic_Safety_Standard_2027.pdf": (
        "governing_standard",
        "Safety Standard LPA-ERG-2027 defining 2027 cell scope, additive ergonomic risk rate per 1,000 planned 2027 operator-hours, 20.00 Mandatory Workstation Redesign line, primary risk channel definition, and workbook filing requirements.",
    ),
    "LPA_Plant_Operations_Charter_2026.pdf": (
        "governing_standard",
        "Operations Charter LPA-OPS-2026 describing Gothenburg assembly cell organization, Q1-2024 cell code migration, wearable lumbar-strain monitoring, qualification registry, and 2027 tooling fleet and CMMS governance.",
    ),
    "cell_code_crosswalk.csv": (
        "crosswalk_or_migration_map",
        "Legacy Q1-2024 cell identifier crosswalk mapping LPA-C1 through LPA-C7 to canonical assembly cell codes VALV-01 through SEAL-07 effective 2024-04-01.",
    ),
    "workstation_fixture_catalog_2026.csv": (
        "reference_register",
        "Gothenburg assembly workstation and fixture register covering 84 stations across seven cells with fixture family, mounting height, balancer capacity, and calibration dates.",
    ),
    "ergo_imu_shift_telemetry_2024_2026.csv": (
        "primary_record",
        "Shop-floor ergonomic IMU sensor log from January 2024 through December 2026 recording sensor reading ID, session ID, shift date, cell, workstation, shift code, sensor role, unit code, shift hours, and strain index.",
    ),
    "ehs_ergonomic_incident_log_2024_2026.csv": (
        "event_timeline",
        "Environment, Health & Safety musculoskeletal overexertion incident register from January 2024 through December 2026 recording incident ID, session ID, incident date, cell, workstation, operator ID, body region, severity tier, and lost-time flag.",
    ),
    "training_qualification_register_2026.csv": (
        "reference_register",
        "Cumulative HR training qualification register recording permanent initial cell certification dates from 2022 through 2026 for all assembly technicians.",
    ),
    "badge_shift_attendance_log_2024_2026.csv": (
        "second_grain_source",
        "Daily shop-floor turnstile badge shift-attendance log from January 2024 through December 2026 recording shift ID, shift date, assembly cell, operator ID, shift code, and shift hours.",
    ),
    "qa_assembly_defect_log_2024_2026.csv": (
        "event_timeline",
        "End-of-line Quality Assurance cognitive assembly defect register from January 2024 through December 2026 recording defect date, cell, operator ID, defect type, and rework minutes.",
    ),
    "cell_tool_fleet_register_2026.csv": (
        "frame_or_roster",
        "Serialized Gothenburg shop-floor torque tool fleet register as of 2026-12-31 recording tool ID, assembly cell, tool generation, CMMS entry date, entry hours and cycles, cumulative hours and impact cycles as of December 2026, station code, and active status.",
    ),
    "tool_overhaul_and_failure_log_2024_2026.csv": (
        "event_timeline",
        "Digital CMMS maintenance overhaul and removal log for pneumatic impact wrenches removed between January 2024 and December 2026 recording removal ID, tool ID, cell, CMMS entry date, removal date, removal reason, entry odometers, and cumulative hours and impact cycles at removal.",
    ),
    "cell_tooling_exposure_2024_2026.csv": (
        "second_grain_source",
        "Monthly assembly cell equipment operating hours split between legacy pneumatic impact wrenches and zero-reaction DC nutrunners alongside total fastener impact cycles from January 2024 through December 2026.",
    ),
    "tool_vibration_incident_log_2024_2026.csv": (
        "event_timeline",
        "Hand-arm vibration and torque-reaction tooling incident log from January 2024 through December 2026 recording event date, cell, tool generation, operator ID, and measured trigger vibration.",
    ),
    "production_schedule_and_staffing_2027.xlsx": (
        "schedule_or_plan",
        "2027 Gothenburg plant production plan specifying cell planned working hours, 2027 staffing seat targets, and approved 2027 workstation engineering load adjustments.",
    ),
    "capital_ergonomics_plan_2027.xlsx": (
        "schedule_or_plan",
        "2027 capital ergonomics tooling modernization plan holding seven APPROVED_2027 cell tooling policy rows (planned annual duty hours and fastener-cycle rates) alongside three superseded DRAFT_2026 preliminary schedules.",
    ),
    "plant_compressed_air_telemetry_2026.csv": (
        "unused_distractor",
        "2026 daily Gothenburg compressed-air ring main pressure, flow, dew point, and compressor electricity log (plant utilities telemetry).",
    ),
    "gothenburg_warehouse_pallet_shipments_2026.xlsx": (
        "unused_distractor",
        "2026 monthly outbound Nordic warehouse pallet shipments, gross weight, and road freight expenditure.",
    ),
    "LPA_Facility_Energy_Audit_2026.pdf": (
        "unused_distractor",
        "2026 ISO 50001 Gothenburg plant compressed-air, rooftop HVAC heat-recovery, and high-bay LED lighting energy audit.",
    ),
}


def write_metadata():
    files = []
    for fn in sorted(DESCS):
        fp = os.path.join(TARGET_DIR, fn)
        raw = open(fp, "rb").read()
        role, desc = DESCS[fn]
        files.append({
            "filename": fn,
            "role": role,
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "source": "Synthetic deterministic simulation (ag_task5 v4 generator, seed 1759)",
            "pull_date": "2026-12-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task5",
        "architecture": "v4",
        "organization": "Lindholmen Precision Assembly AB",
        "country": "Sweden",
        "currency": "SEK",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "file_count": len(files),
        "usable_file_count": sum(1 for f in files if f["role"] != "unused_distractor"),
        "distractor_count": sum(1 for f in files if f["role"] == "unused_distractor"),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
