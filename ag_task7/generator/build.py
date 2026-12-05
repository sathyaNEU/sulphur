#!/usr/bin/env python3
"""Build ag_task7/target/ (13 files) and zip ag_task7/target.zip with distinct Pacific PST mtimes."""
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
PST = dt.timezone(dt.timedelta(hours=-8))

FILE_MTIMES = {
    "hospital_code_crosswalk.csv": dt.datetime(2027, 1, 6, 9, 15, 12, tzinfo=PST),
    "auditor_panel_roster_2026.csv": dt.datetime(2027, 1, 6, 14, 52, 34, tzinfo=PST),
    "hospital_parking_passes_2026.csv": dt.datetime(2027, 1, 7, 14, 22, 18, tzinfo=PST),
    "cafeteria_food_service_2026.xlsx": dt.datetime(2027, 1, 13, 13, 5, 14, tzinfo=PST),
    "inpatient_episode_abstracts_2026.csv": dt.datetime(2027, 1, 9, 16, 12, 26, tzinfo=PST),
    "shared_diagnostic_orders_2026.csv": dt.datetime(2027, 1, 10, 11, 34, 50, tzinfo=PST),
    "regional_diagnostic_hub_gl_2026.csv": dt.datetime(2027, 1, 11, 15, 8, 16, tzinfo=PST),
    "interhospital_transfer_chains_2026.csv": dt.datetime(2027, 1, 12, 13, 47, 28, tzinfo=PST),
    "travelling_auditor_chart_reviews_2026.tsv": dt.datetime(2027, 1, 13, 17, 25, 42, tzinfo=PST),
    "volunteer_auxiliary_report_2026.pdf": dt.datetime(2027, 1, 14, 10, 45, 10, tzinfo=PST),
    "regional_clinical_systems_note.pdf": dt.datetime(2027, 1, 16, 13, 18, 22, tzinfo=PST),
    "pcha_2027_hospital_gl_and_capacity.xlsx": dt.datetime(2027, 1, 18, 11, 42, 38, tzinfo=PST),
    "pcha_2027_benchmarking_circular.pdf": dt.datetime(2027, 1, 20, 8, 35, 14, tzinfo=PST),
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
        postprocess.zip_folder(dest, TARGET_ZIP, zone="America/Vancouver")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(dest))} files.")
    else:
        print(f"Built scratch pack in {dest} with {len(os.listdir(dest))} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    build_target(out_dir=args.out)
