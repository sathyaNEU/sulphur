#!/usr/bin/env python3
"""Build ag_task7 v2 target/ directory and deterministic target.zip with distinct Europe/Zurich timestamps."""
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

ZUR = ZoneInfo("Europe/Zurich")

CSV_MTIMES = {
    "hospital_laundry_linen_log_2026.csv": dt.datetime(2026, 12, 23, 15, 18, 12, tzinfo=ZUR),
    "hospital_code_crosswalk.csv": dt.datetime(2026, 12, 27, 8, 42, 18, tzinfo=ZUR),
    "transfer_agreements_register_2026.csv": dt.datetime(2026, 12, 28, 13, 24, 40, tzinfo=ZUR),
    "paired_acuity_workups_2025_2026.csv": dt.datetime(2026, 12, 29, 10, 14, 26, tzinfo=ZUR),
    "ward_overrun_incidents_2024_2026.csv": dt.datetime(2026, 12, 29, 16, 48, 32, tzinfo=ZUR),
    "bundled_complication_ledger_2025_2026.csv": dt.datetime(2026, 12, 30, 11, 22, 14, tzinfo=ZUR),
    "surgical_acuity_cost_panel_2024_2026.csv": dt.datetime(2026, 12, 30, 17, 10, 48, tzinfo=ZUR),
    "daily_ward_telemetry_2024_2026.csv": dt.datetime(2026, 12, 31, 9, 16, 22, tzinfo=ZUR),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Zurich")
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
