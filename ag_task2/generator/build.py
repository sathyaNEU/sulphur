#!/usr/bin/env python3
"""Build ag_task2 v2 target/ directory and deterministic target.zip with distinct Europe/Helsinki timestamps."""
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

HELSINKI = ZoneInfo("Europe/Helsinki")

CSV_MTIMES = {
    "municipal_winter_road_salt_tonnage_2026.csv": dt.datetime(2026, 12, 22, 13, 18, 12, tzinfo=HELSINKI),
    "district_code_crosswalk.csv": dt.datetime(2026, 12, 27, 9, 24, 38, tzinfo=HELSINKI),
    "workplace_establishment_directory_2024_2026.csv": dt.datetime(2026, 12, 28, 11, 42, 16, tzinfo=HELSINKI),
    "site_workforce_reconciliation_2025_2026.csv": dt.datetime(2026, 12, 29, 10, 14, 52, tzinfo=HELSINKI),
    "incomes_register_payroll_2024_2026.csv": dt.datetime(2026, 12, 30, 14, 32, 20, tzinfo=HELSINKI),
    "municipal_treasury_headcount_totals_2024_2026.csv": dt.datetime(2026, 12, 30, 16, 10, 44, tzinfo=HELSINKI),
    "micro_labour_panel_survey_2024_2026.csv": dt.datetime(2026, 12, 31, 9, 28, 14, tzinfo=HELSINKI),
    "public_hr_detailed_subregister_2024_2026.csv": dt.datetime(2026, 12, 31, 11, 52, 36, tzinfo=HELSINKI),
}


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    pack.generate_pack(target_dir)
    docs.build_all_pdfs(target_dir)
    stamps = postprocess.own_mtimes(target_dir, CSV_MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Helsinki")
        print(f"Built {zip_path} with {len(stamps)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(stamps)} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.out:
        build_pack(args.out, None)
    else:
        build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
