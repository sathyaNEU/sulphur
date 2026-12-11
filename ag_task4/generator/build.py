#!/usr/bin/env python3
"""Build ag_task4 v2 target/ directory and deterministic target.zip with distinct Australia/Brisbane timestamps."""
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

BNE = ZoneInfo("Australia/Brisbane")

CSV_MTIMES = {
    "seq_ferry_terminal_ticketing_2026.csv": dt.datetime(2026, 12, 24, 15, 12, 18, tzinfo=BNE),
    "precinct_code_crosswalk.csv": dt.datetime(2026, 12, 28, 9, 18, 40, tzinfo=BNE),
    "road_network_adjacency_2026.csv": dt.datetime(2026, 12, 29, 10, 42, 14, tzinfo=BNE),
    "signal_priority_rollout_log_2023_2026.csv": dt.datetime(2026, 12, 29, 14, 15, 36, tzinfo=BNE),
    "cadastral_construction_archive_1997_2026.csv": dt.datetime(2026, 12, 30, 11, 28, 52, tzinfo=BNE),
    "subsurface_culvert_register_2026.csv": dt.datetime(2026, 12, 30, 16, 44, 10, tzinfo=BNE),
    "corridor_link_travel_times_2023_2026.csv": dt.datetime(2026, 12, 31, 9, 16, 24, tzinfo=BNE),
    "commercial_mobility_rebate_pilot_2024_2026.csv": dt.datetime(2026, 12, 31, 10, 38, 48, tzinfo=BNE),
    "culvert_cctv_inspection_log_2021_2026.csv": dt.datetime(2026, 12, 31, 11, 54, 12, tzinfo=BNE),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Australia/Brisbane")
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
