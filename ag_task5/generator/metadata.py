#!/usr/bin/env python3
"""Write ag_task5/metadata.json recording exact provenance, checksums, and neutral file roles (v5)."""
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
        "Operations Charter LPA-OPS-2026 describing Gothenburg assembly cell organization, Q1-2024 cell code migration, independent EHS intake and occupational health clinic musculoskeletal records, qualification registry, and pneumatic tooling maintenance and accelerometer monitoring.",
    ),
    "cell_code_crosswalk.csv": (
        "crosswalk_or_migration_map",
        "Legacy Q1-2024 cell identifier crosswalk mapping LPA-C1 through LPA-C7 to canonical assembly cell codes VALV-01 through SEAL-07 effective 2024-04-01.",
    ),
    "plant_safety_calendar_2024_2026.csv": (
        "reference_register",
        "Quarterly Gothenburg plant safety-KPI reporting calendar from 2024 through 2026 listing reporting lock dates, audit scope, and review authorities.",
    ),
    "ehs_officer_roster_2024_2026.csv": (
        "frame_or_roster",
        "Weekly cell-level safety intake officer assignment roster across 2024 through 2026 mapping week start dates and assembly cells to assigned intake officers.",
    ),
    "mes_batch_run_log_2024_2026.csv": (
        "primary_record",
        "Manufacturing Execution System batch run log from January 2024 through December 2026 recording batch run ID, date, cell, shift code, housing class, operator hours, pneumatic tool trigger hours, and completed units.",
    ),
    "ehs_ergonomic_incident_log_2024_2026.csv": (
        "event_timeline",
        "Environment, Health & Safety musculoskeletal overexertion intake register from January 2024 through December 2026 recording incident ID, date, cell, operator ID, intake officer, body region, severity tier, and lost-time flag.",
    ),
    "occupational_clinic_referrals_2024_2026.csv": (
        "second_grain_source",
        "Lindholmen Occupational Health Clinic triage and visit register from January 2024 through December 2026 recording visit ID, visit date, onset date, cell, operator ID, reason code, visit type, clinical severity, and disposition.",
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
    "tool_maintenance_work_orders_2024_2026.csv": (
        "event_timeline",
        "Plant Maintenance work-order archive for serialized pneumatic assembly tools from late 2023 through December 2026 recording preventive overhauls, routine lubrication, trigger-switch checks, technician ID, and downtime.",
    ),
    "tool_vibration_spot_checks_2024_2026.csv": (
        "second_grain_source",
        "Periodic handheld triaxial accelerometer spot-check register from January 2024 through December 2026 recording check date, cell, tool ID, measured vibration amplitude (m/s^2), and meter serial number.",
    ),
    "tool_vibration_incident_log_2024_2026.csv": (
        "event_timeline",
        "Hand-arm vibration and torque-reaction tooling incident log from January 2024 through December 2026 recording event date, cell, tool ID, operator ID, and reported symptom.",
    ),
    "production_schedule_and_staffing_2027.xlsx": (
        "schedule_or_plan",
        "2027 Gothenburg plant production plan specifying cell planned operator hours, 2027 staffing seat targets, active Dec-2026 seats, and approved 2027 heavy-housing production mix shares.",
    ),
    "capital_ergonomics_plan_2027.xlsx": (
        "schedule_or_plan",
        "2027 capital ergonomics tooling maintenance and campaign schedule holding seven APPROVED_2027 cell plans and weekly overhaul/trigger schedules alongside three superseded DRAFT_2026 preliminary schedules.",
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
            "source": "Synthetic deterministic simulation (ag_task5 v5 generator, seed 2113)",
            "pull_date": "2026-12-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task5",
        "architecture": "v5",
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
