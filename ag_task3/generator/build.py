#!/usr/bin/env python3
"""Build ag_task3 v2 target/ directory and deterministic target.zip with distinct Europe/Lisbon timestamps."""
from __future__ import annotations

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

LIS = ZoneInfo("Europe/Lisbon")

CSV_MTIMES = {
    "hospital_canteen_procurement_2026.csv": dt.datetime(2026, 12, 23, 16, 14, 22, tzinfo=LIS),
    "district_code_crosswalk.csv": dt.datetime(2026, 12, 28, 9, 12, 34, tzinfo=LIS),
    "interdistrict_referral_flow_matrix_2026.csv": dt.datetime(2026, 12, 28, 14, 48, 10, tzinfo=LIS),
    "ehr_platform_cutover_log_2026.csv": dt.datetime(2026, 12, 29, 10, 26, 44, tzinfo=LIS),
    "paired_assay_qc_panel_2025_2026.csv": dt.datetime(2026, 12, 30, 11, 32, 18, tzinfo=LIS),
    "ehr_patient_encounter_history_2020_2026.csv": dt.datetime(2026, 12, 30, 15, 50, 36, tzinfo=LIS),
    "clinic_weekly_syndromic_panel_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 22, 12, tzinfo=LIS),
    "sentinel_exposure_surveillance_2024_2026.csv": dt.datetime(2026, 12, 31, 9, 44, 54, tzinfo=LIS),
}


def build_pack(out_dir: str | None = None, zip_path: str | None = None) -> None:
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    pack.generate_pack(target_dir)
    docs.build_all_pdfs(target_dir)
    stamps = postprocess.own_mtimes(target_dir, CSV_MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Lisbon")
        print(f"Built {zip_path} with {len(stamps)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(stamps)} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Optional scratch directory for deterministic rebuild tests")
    args = ap.parse_args()
    if args.out:
        build_pack(args.out, None)
    else:
        build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
