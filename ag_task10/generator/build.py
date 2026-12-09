#!/usr/bin/env python3
"""Build ag_task10 v4 target/ directory and deterministic target.zip with distinct Warsaw CET timestamps."""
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

CET = ZoneInfo("Europe/Warsaw")

MTIMES = {
    "WTI_Underwriting_Charter_2026.pdf": dt.datetime(2026, 12, 11, 16, 48, 34, tzinfo=CET),
    "WTI_2027_Capital_Allocation_Standard.pdf": dt.datetime(2026, 12, 16, 14, 24, 18, tzinfo=CET),
    "tariff_and_capital_plan_2027.xlsx": dt.datetime(2026, 12, 16, 16, 18, 22, tzinfo=CET),
    "regional_book_crosswalk.csv": dt.datetime(2026, 12, 17, 9, 12, 44, tzinfo=CET),
    "fleet_vehicle_class_specs.csv": dt.datetime(2026, 12, 18, 10, 40, 16, tzinfo=CET),
    "broker_agency_directory_2026.csv": dt.datetime(2026, 12, 19, 13, 22, 8, tzinfo=CET),
    "warsaw_hq_utility_meters_2026.csv": dt.datetime(2026, 12, 31, 10, 18, 26, tzinfo=CET),
    "company_pool_car_mileage_2026.xlsx": dt.datetime(2026, 12, 31, 10, 42, 18, tzinfo=CET),
    "WTI_Office_Sustainability_Note_2026.pdf": dt.datetime(2026, 12, 31, 11, 15, 42, tzinfo=CET),
    "quarterly_underwriting_summary_2019_2026.xlsx": dt.datetime(2026, 12, 30, 15, 40, 12, tzinfo=CET),
    "expiring_fleet_roster_2026.csv": dt.datetime(2026, 12, 31, 6, 14, 20, tzinfo=CET),
    "historical_earned_exposure_2019_2026.csv": dt.datetime(2026, 12, 31, 6, 38, 42, tzinfo=CET),
    "claims_office_staffing_2019_2026.csv": dt.datetime(2026, 12, 31, 7, 2, 14, tzinfo=CET),
    "counterparty_insolvency_notices_2021_2026.csv": dt.datetime(2026, 12, 31, 7, 28, 50, tzinfo=CET),
    "policy_renewal_panel_2021_2026.csv": dt.datetime(2026, 12, 31, 7, 54, 12, tzinfo=CET),
    "midterm_endorsement_ledger_2021_2026.csv": dt.datetime(2026, 12, 31, 8, 20, 36, tzinfo=CET),
    "subrogation_recovery_cases_2021_2026.csv": dt.datetime(2026, 12, 31, 8, 46, 58, tzinfo=CET),
    "claim_lifecycle_transactions_2019_2026.csv": dt.datetime(2026, 12, 31, 9, 12, 24, tzinfo=CET),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Warsaw")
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
