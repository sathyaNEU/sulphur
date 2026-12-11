#!/usr/bin/env python3
"""Build ag_task8 v2 target/ directory and deterministic target.zip (Europe/Copenhagen)."""
from __future__ import annotations

import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
UTC = dt.timezone.utc


def build_target(out_dir: str | None = None, write_zip: bool = True) -> None:
    out_dir = out_dir or TARGET_DIR
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    pack.generate_pack(out_dir)
    docs.build_all_pdfs(out_dir)
    csv_stamps = {
        "region_code_crosswalk.csv": dt.datetime(2026, 12, 10, 9, 14, 22, tzinfo=UTC),
        "titration_cycle_adverse_events_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 12, 4, tzinfo=UTC),
        "monthly_outreach_lapsing_panel_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 26, 41, tzinfo=UTC),
        "clinical_outreach_activity_log_2026.csv": dt.datetime(2026, 12, 31, 8, 41, 18, tzinfo=UTC),
        "formulary_renewal_discontinuations_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 55, 33, tzinfo=UTC),
        "pharmacy_packaging_supplies_2026.csv": dt.datetime(2026, 12, 27, 14, 22, 9, tzinfo=UTC),
    }
    postprocess.own_mtimes(out_dir, csv_stamps)
    if write_zip:
        postprocess.zip_folder(out_dir, TARGET_ZIP, zone="Europe/Copenhagen")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(out_dir))} files.")
    else:
        print(f"Built scratch pack in {out_dir} with {len(os.listdir(out_dir))} files.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build_target(sys.argv[1], write_zip=False)
    else:
        build_target(TARGET_DIR, write_zip=True)
