#!/usr/bin/env python3
"""Build ag_task8/target/ (13 files) and zip ag_task8/target.zip with distinct Eastern EST mtimes (supports --out)."""
import argparse
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
EST = dt.timezone(dt.timedelta(hours=-5))

FILE_MTIMES = {
    "hub_code_crosswalk.csv": dt.datetime(2027, 1, 6, 10, 14, 22, tzinfo=EST),
    "otc_front_store_sales_2026.csv": dt.datetime(2027, 1, 7, 15, 28, 10, tzinfo=EST),
    "delivery_courier_mileage_2026.xlsx": dt.datetime(2027, 1, 15, 17, 45, 20, tzinfo=EST),
    "pharmacy_dispense_claims_2025_2026.csv": dt.datetime(2027, 1, 10, 16, 12, 44, tzinfo=EST),
    "ehr_prescribing_titrations_2026.csv": dt.datetime(2027, 1, 11, 14, 35, 18, tzinfo=EST),
    "inpatient_ed_admissions_2026.csv": dt.datetime(2027, 1, 12, 11, 18, 36, tzinfo=EST),
    "post_gap_outreach_register_2026.csv": dt.datetime(2027, 1, 13, 17, 42, 12, tzinfo=EST),
    "clinic_waiting_room_survey_2026.pdf": dt.datetime(2027, 1, 14, 14, 18, 30, tzinfo=EST),
    "autorefill_rts_log_2026.json": dt.datetime(2027, 1, 15, 13, 22, 50, tzinfo=EST),
    "drug_trough_lab_panels_2026.tsv": dt.datetime(2027, 1, 16, 16, 5, 24, tzinfo=EST),
    "specialty_dispensing_systems_note.pdf": dt.datetime(2027, 1, 17, 15, 42, 10, tzinfo=EST),
    "ndc_dosing_payer_schedule.xlsx": dt.datetime(2027, 1, 19, 13, 12, 40, tzinfo=EST),
    "chesapeake_2027_star_rating_circular.pdf": dt.datetime(2027, 1, 21, 9, 24, 18, tzinfo=EST),
}


def build_target(out_dir=None):
    dest = out_dir or TARGET_DIR
    os.makedirs(dest, exist_ok=True)
    pack.TARGET_DIR = dest
    docs.TARGET_DIR = dest
    pack.generate_pack()
    docs.generate_docs()
    postprocess.own_mtimes(dest, FILE_MTIMES)
    if out_dir is None:
        postprocess.zip_folder(dest, TARGET_ZIP, zone="America/New_York")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(dest))} files.")
    else:
        print(f"Built scratch pack in {dest} with {len(os.listdir(dest))} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    build_target(out_dir=args.out)
