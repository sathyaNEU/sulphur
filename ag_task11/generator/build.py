#!/usr/bin/env python3
"""Build ag_task11/target/ (13 files) and zip ag_task11/target.zip with distinct Europe/Vienna CET mtimes."""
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
    "canteen_catering_invoices_2026.json": dt.datetime(2026, 10, 19, 15, 14, 12, tzinfo=CET),
    "alpine_trade_fair_expenses_2026.csv": dt.datetime(2026, 10, 21, 10, 42, 26, tzinfo=CET),
    "milk_tanker_maintenance_2026.csv": dt.datetime(2026, 10, 23, 14, 18, 40, tzinfo=CET),
    "dairy_sku_catalog_and_margins_2026.tsv": dt.datetime(2026, 10, 26, 11, 22, 16, tzinfo=CET),
    "store_panel_directory_2026.csv": dt.datetime(2026, 10, 27, 16, 10, 32, tzinfo=CET),
    "retail_pos_weekly_scans_2024_2026.csv": dt.datetime(2026, 10, 28, 14, 36, 48, tzinfo=CET),
    "wholesale_dairy_procurement_costs_2024_2026.csv": dt.datetime(2026, 10, 28, 16, 12, 14, tzinfo=CET),
    "multichannel_shelftag_baskets_2025_2026.csv": dt.datetime(2026, 10, 29, 10, 28, 22, tzinfo=CET),
    "retail_partner_banner_master.xlsx": dt.datetime(2026, 10, 29, 13, 45, 18, tzinfo=CET),
    "ERP_Channel_Cutover_Note_2025.pdf": dt.datetime(2026, 10, 29, 16, 5, 10, tzinfo=CET),
    "coldstore_historical_stockouts_2025_2026.csv": dt.datetime(2026, 10, 30, 11, 24, 16, tzinfo=CET),
    "coldstore_campaign_schedule_2027.csv": dt.datetime(2026, 10, 30, 14, 18, 34, tzinfo=CET),
    "AFG_Trade_Promo_Governance_2027.pdf": dt.datetime(2026, 10, 31, 9, 52, 20, tzinfo=CET),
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
        postprocess.zip_folder(dest, TARGET_ZIP, zone="Europe/Vienna")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(dest))} files.")
    else:
        print(f"Built scratch pack in {dest} with {len(os.listdir(dest))} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    build_target(out_dir=args.out)
