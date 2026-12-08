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
        "Safety Standard LPA-ERG-2027 defining 2027 cell scope, additive ergonomic risk rate per 1,000 planned 2027 operator-hours, 20.00 Mandatory Workstation Redesign line, and inspection workbook requirements.",
    ),
    "LPA_Plant_Operations_Charter_2026.pdf": (
        "governing_standard",
        "Operations Charter LPA-OPS-2026 describing Gothenburg electromechanical assembly cell organization, Q1-2024 cell code migration, occupational-health intake, qualification registry, and capital tooling program.",
    ),
    "cell_code_crosswalk.csv": (
        "crosswalk_or_migration_map",
        "Legacy Q1-2024 cell identifier crosswalk mapping LPA-C1 through LPA-C7 to canonical assembly cell codes VALV-01 through SEAL-07 effective 2024-04-01.",
    ),
    "part_sku_engineering_specs.csv": (
        "reference_register",
        "Engineering CAD and BOM specifications for 42 electromechanical part SKUs including part mass, nominal mounting height, reach depth, nominal hourly output, and fastener count.",
    ),
    "operator_anthropometry_roster_2026.csv": (
        "frame_or_roster",
        "Occupational-health anthropometric intake roster for Gothenburg assembly technicians recording hire year, stature, acromial shoulder height, elbow height, functional reach, and handedness.",
    ),
    "mes_work_order_executions_2024_2026.csv": (
        "primary_record",
        "Manufacturing Execution System work-order completion log from January 2024 through December 2026 recording order ID, work date, assembly cell, operator ID, part SKU, assembled units, and order hours.",
    ),
    "ehs_ergonomic_incident_log_2024_2026.csv": (
        "event_timeline",
        "Environment, Health & Safety musculoskeletal overexertion incident register from January 2024 through December 2026 recording incident date, cell, operator ID, body region, severity tier, and lost-time flag.",
    ),
    "training_qualification_register_2026.csv": (
        "reference_register",
        "Cumulative HR training qualification register recording initial cell certification dates from 2022 through 2026 for all assembly technicians.",
    ),
    "badge_shift_attendance_log_2024_2026.csv": (
        "second_grain_source",
        "Daily shop-floor turnstile badge shift-attendance log from January 2024 through December 2026 recording shift ID, shift date, assembly cell, operator ID, shift code, and shift hours.",
    ),
    "qa_assembly_defect_log_2024_2026.csv": (
        "event_timeline",
        "End-of-line Quality Assurance cognitive assembly defect register from January 2024 through December 2026 recording defect date, cell, operator ID, defect type, and rework minutes.",
    ),
    "past_tooling_retrofit_log_2022_2026.csv": (
        "event_timeline",
        "Completed Gothenburg plant tooling retrofit project archive from 2022 through 2026 recording work category, electrical safety-interlock requirement, PLC revalidation step count, vendor tier, planned and actual commissioning dates, and capex.",
    ),
    "cell_tooling_exposure_2024_2026.csv": (
        "second_grain_source",
        "Monthly assembly cell equipment operating hours split between legacy pneumatic impact wrenches and zero-reaction DC nutrunners from January 2024 through December 2026.",
    ),
    "tool_vibration_incident_log_2024_2026.csv": (
        "event_timeline",
        "Hand-arm vibration and torque-reaction tooling incident log from January 2024 through December 2026 recording event date, cell, tool generation, operator ID, and measured trigger vibration.",
    ),
    "production_schedule_and_staffing_2027.xlsx": (
        "schedule_or_plan",
        "2027 Gothenburg plant production plan specifying cell planned operator-hours, 2027 staffing seat targets, workstation fixture height offsets effective 2027-01-01, and operator-to-SKU work allocations.",
    ),
    "capital_ergonomics_plan_2027.xlsx": (
        "schedule_or_plan",
        "2027 capital ergonomics tooling retrofit schedule holding seven APPROVED_2027 baseline and DC nutrunner retrofit records alongside three superseded DRAFT_2026 preliminary rows.",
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
            "source": "Synthetic deterministic simulation (ag_task5 v2 generator, seed 1547)",
            "pull_date": "2026-12-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task5",
        "architecture": "v2",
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
