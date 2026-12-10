#!/usr/bin/env python3
"""Build ag_task12 v4 target/ directory and deterministic target.zip with distinct NZDT timestamps."""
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

NZDT = ZoneInfo("Pacific/Auckland")

MTIMES = {
    "Waitemata_SME_Facility_Operations_Guide_2026.pdf": dt.datetime(2026, 12, 10, 16, 45, 12, tzinfo=NZDT),
    "Waitemata_Capital_Allocation_Policy_2027.pdf": dt.datetime(2026, 12, 15, 15, 34, 20, tzinfo=NZDT),
    "expansion_proposals_2027.xlsx": dt.datetime(2026, 12, 17, 16, 40, 8, tzinfo=NZDT),
    "crown_buyout_winddown_notice_2026.pdf": dt.datetime(2026, 12, 18, 17, 22, 16, tzinfo=NZDT),
    "regional_book_crosswalk.csv": dt.datetime(2026, 12, 21, 10, 18, 34, tzinfo=NZDT),
    "Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf": dt.datetime(2026, 12, 22, 14, 18, 42, tzinfo=NZDT),
    "branch_atm_cash_replenishments_2026.xlsx": dt.datetime(2026, 12, 28, 13, 50, 14, tzinfo=NZDT),
    "historical_book_credit_summary_2020_2026.xlsx": dt.datetime(2026, 12, 29, 14, 42, 26, tzinfo=NZDT),
    "retail_term_deposit_rollovers_2026.csv": dt.datetime(2026, 12, 30, 11, 24, 52, tzinfo=NZDT),
    "rbnz_sector_wholesale_benchmarks_2021_2026.csv": dt.datetime(2026, 12, 31, 9, 12, 18, tzinfo=NZDT),
    "sme_credit_offer_outcomes_2021_2025.csv": dt.datetime(2026, 12, 31, 9, 44, 6, tzinfo=NZDT),
    "target_cohort_applicants_2027.csv": dt.datetime(2026, 12, 31, 10, 8, 30, tzinfo=NZDT),
    "primary_overdraft_drawdowns_2022_2026.csv": dt.datetime(2026, 12, 31, 10, 32, 48, tzinfo=NZDT),
    "linked_subfacility_drawdowns_2022_2026.csv": dt.datetime(2026, 12, 31, 10, 56, 14, tzinfo=NZDT),
    "target_cohort_facility_profile_2027.csv": dt.datetime(2026, 12, 31, 11, 19, 40, tzinfo=NZDT),
    "sme_workout_resolutions_2020_2026.csv": dt.datetime(2026, 12, 31, 11, 47, 22, tzinfo=NZDT),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Pacific/Auckland")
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
