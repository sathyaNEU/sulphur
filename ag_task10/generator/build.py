#!/usr/bin/env python3
"""Build ag_task10/target/ (13 files) and zip ag_task10/target.zip with distinct Europe/Oslo CET mtimes."""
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
CET = dt.timezone(dt.timedelta(hours=1))

FILE_MTIMES = {
    "inland_forestry_firewatch_2026.json": dt.datetime(2026, 10, 18, 14, 12, 8, tzinfo=CET),
    "pleasure_craft_marina_renewals_2026.csv": dt.datetime(2026, 10, 20, 11, 28, 34, tzinfo=CET),
    "aquaculture_netpen_inspections_2026.csv": dt.datetime(2026, 10, 22, 16, 44, 18, tzinfo=CET),
    "statutory_2027_winter_storm_scenario.csv": dt.datetime(2026, 10, 24, 10, 16, 42, tzinfo=CET),
    "storm_event_claims_register_2019_2026.csv": dt.datetime(2026, 10, 26, 13, 35, 14, tzinfo=CET),
    "storm_claims_loss_ledger_2019_2026.csv": dt.datetime(2026, 10, 28, 15, 22, 26, tzinfo=CET),
    "north_sea_storm_track_archive_2019_2026.csv": dt.datetime(2026, 10, 28, 17, 48, 12, tzinfo=CET),
    "broker_renewal_bordereau_2026.tsv": dt.datetime(2026, 10, 29, 9, 32, 46, tzinfo=CET),
    "aggregate_treaty_bordereau_2019_2026.csv": dt.datetime(2026, 10, 29, 11, 54, 18, tzinfo=CET),
    "coastal_zone_underwriting_register.xlsx": dt.datetime(2026, 10, 29, 14, 52, 22, tzinfo=CET),
    "Policy_Admin_Migration_Note_2024.pdf": dt.datetime(2026, 10, 29, 16, 18, 10, tzinfo=CET),
    "policy_renewal_endorsement_schedule_2024_2027.csv": dt.datetime(2026, 10, 30, 15, 10, 36, tzinfo=CET),
    "VKF_Solvency_Catastrophe_Circular_2027.pdf": dt.datetime(2026, 10, 31, 9, 48, 24, tzinfo=CET),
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
        postprocess.zip_folder(dest, TARGET_ZIP, zone="Europe/Oslo")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(dest))} files.")
    else:
        print(f"Built scratch pack in {dest} with {len(os.listdir(dest))} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    build_target(out_dir=args.out)
