#!/usr/bin/env python3
"""Build ag_task11 v3 target/ directory and deterministic target.zip (Europe/Madrid)."""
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
        "region_code_crosswalk.csv": dt.datetime(2026, 12, 11, 8, 22, 14, tzinfo=UTC),
        "ctv_regional_panel_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 15, 30, tzinfo=UTC),
        "weekly_sku_price_volume_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 28, 12, tzinfo=UTC),
        "shopper_campaign_panel_2025_2026.csv": dt.datetime(2026, 12, 31, 8, 42, 47, tzinfo=UTC),
        "warehouse_forklift_service_2026.csv": dt.datetime(2026, 12, 29, 13, 19, 5, tzinfo=UTC),
    }
    postprocess.own_mtimes(out_dir, csv_stamps)
    if write_zip:
        postprocess.zip_folder(out_dir, TARGET_ZIP, zone="Europe/Madrid")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(out_dir))} files.")
    else:
        print(f"Built scratch pack in {out_dir} with {len(os.listdir(out_dir))} files.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build_target(sys.argv[1], write_zip=False)
    else:
        build_target(TARGET_DIR, write_zip=True)
