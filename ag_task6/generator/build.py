#!/usr/bin/env python3
"""Build ag_task6 v2 target/ directory and deterministic target.zip with distinct Europe/Oslo timestamps."""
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

OSLO = ZoneInfo("Europe/Oslo")

CSV_MTIMES = {
    "nordic_trade_fair_travel_expenses_2026.csv": dt.datetime(2026, 12, 23, 14, 22, 10, tzinfo=OSLO),
    "cluster_code_crosswalk.csv": dt.datetime(2026, 12, 28, 9, 15, 34, tzinfo=OSLO),
    "catchment_market_structure_2026.csv": dt.datetime(2026, 12, 29, 10, 48, 12, tzinfo=OSLO),
    "voucher_rollout_schedule_2025_2026.csv": dt.datetime(2026, 12, 29, 14, 16, 44, tzinfo=OSLO),
    "sme_modernization_grant_panel_2023_2026.csv": dt.datetime(2026, 12, 31, 9, 12, 26, tzinfo=OSLO),
    "stabilization_credit_quarterly_panel_2024_2026.csv": dt.datetime(2026, 12, 31, 10, 34, 50, tzinfo=OSLO),
    "export_voucher_establishment_sales_2023_2026.csv": dt.datetime(2026, 12, 31, 11, 46, 18, tzinfo=OSLO),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Oslo")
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
