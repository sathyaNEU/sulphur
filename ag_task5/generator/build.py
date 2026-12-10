#!/usr/bin/env python3
"""Build ag_task5 v5 target/ directory and deterministic target.zip with distinct CET timestamps."""
import argparse
import datetime as dt
import os
import shutil
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

CET = ZoneInfo("Europe/Stockholm")

MTIMES = {
    "LPA_Plant_Operations_Charter_2026.pdf": dt.datetime(2026, 12, 14, 15, 28, 12, tzinfo=CET),
    "production_schedule_and_staffing_2027.xlsx": dt.datetime(2026, 12, 16, 16, 18, 24, tzinfo=CET),
    "LPA_Ergonomic_Safety_Standard_2027.pdf": dt.datetime(2026, 12, 17, 14, 42, 16, tzinfo=CET),
    "capital_ergonomics_plan_2027.xlsx": dt.datetime(2026, 12, 18, 17, 5, 32, tzinfo=CET),
    "LPA_Facility_Energy_Audit_2026.pdf": dt.datetime(2026, 12, 18, 13, 12, 8, tzinfo=CET),
    "gothenburg_warehouse_pallet_shipments_2026.xlsx": dt.datetime(2026, 12, 30, 15, 22, 44, tzinfo=CET),
    "cell_code_crosswalk.csv": dt.datetime(2026, 12, 22, 9, 14, 18, tzinfo=CET),
    "plant_safety_calendar_2024_2026.csv": dt.datetime(2026, 12, 22, 11, 26, 34, tzinfo=CET),
    "ehs_officer_roster_2024_2026.csv": dt.datetime(2026, 12, 23, 10, 36, 40, tzinfo=CET),
    "training_qualification_register_2026.csv": dt.datetime(2026, 12, 29, 14, 12, 10, tzinfo=CET),
    "plant_compressed_air_telemetry_2026.csv": dt.datetime(2026, 12, 30, 16, 8, 28, tzinfo=CET),
    "tool_maintenance_work_orders_2024_2026.csv": dt.datetime(2026, 12, 30, 17, 18, 14, tzinfo=CET),
    "tool_vibration_spot_checks_2024_2026.csv": dt.datetime(2026, 12, 30, 17, 44, 36, tzinfo=CET),
    "mes_batch_run_log_2024_2026.csv": dt.datetime(2026, 12, 30, 18, 15, 22, tzinfo=CET),
    "ehs_ergonomic_incident_log_2024_2026.csv": dt.datetime(2026, 12, 30, 18, 38, 48, tzinfo=CET),
    "occupational_clinic_referrals_2024_2026.csv": dt.datetime(2026, 12, 30, 19, 4, 16, tzinfo=CET),
    "badge_shift_attendance_log_2024_2026.csv": dt.datetime(2026, 12, 30, 19, 28, 6, tzinfo=CET),
    "qa_assembly_defect_log_2024_2026.csv": dt.datetime(2026, 12, 30, 19, 52, 30, tzinfo=CET),
    "tool_vibration_incident_log_2024_2026.csv": dt.datetime(2026, 12, 30, 20, 15, 54, tzinfo=CET),
}


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    pack.generate_pack(target_dir)
    docs.generate_docs(target_dir)
    postprocess.own_mtimes(target_dir, MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Stockholm")
        print(f"Built {zip_path} with {len(MTIMES)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(MTIMES)} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Optional scratch directory for deterministic rebuild tests")
    args = ap.parse_args()
    if args.out:
        build_pack(args.out, None)
    else:
        build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
