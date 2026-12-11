#!/usr/bin/env python3
"""Build ag_task1 v2 target/ directory and deterministic target.zip with distinct Europe/Copenhagen timestamps."""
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

CPH = ZoneInfo("Europe/Copenhagen")

CSV_MTIMES = {
    "copenhagen_vendor_market_data_invoices_2026.csv": dt.datetime(2026, 12, 27, 14, 18, 12, tzinfo=CPH),
    "sleeve_code_crosswalk.csv": dt.datetime(2026, 12, 28, 9, 44, 30, tzinfo=CPH),
    "stock_loan_availability_2026.csv": dt.datetime(2026, 12, 30, 16, 52, 8, tzinfo=CPH),
    "target_short_baskets_2027.csv": dt.datetime(2026, 12, 30, 17, 14, 42, tzinfo=CPH),
    "sleeve_champion_registry_2026.csv": dt.datetime(2026, 12, 31, 9, 10, 16, tzinfo=CPH),
    "research_backtest_trials_2017_2026.csv": dt.datetime(2026, 12, 31, 9, 38, 54, tzinfo=CPH),
    "fund_capital_flows_2024_2026.csv": dt.datetime(2026, 12, 31, 10, 15, 22, tzinfo=CPH),
    "execution_parent_orders_2024_2026.csv": dt.datetime(2026, 12, 31, 10, 52, 40, tzinfo=CPH),
    "prime_broker_borrow_invoices_2024_2026.csv": dt.datetime(2026, 12, 31, 11, 24, 18, tzinfo=CPH),
    "prime_broker_recall_notices_2024_2026.csv": dt.datetime(2026, 12, 31, 11, 49, 6, tzinfo=CPH),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Copenhagen")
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
