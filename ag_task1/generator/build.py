#!/usr/bin/env python3
"""build.py: Cut the complete byte-deterministic 18-file ag_task1 v7.5 input pack.

Usage:
    python3 ag_task1/generator/build.py                # cuts ag_task1/target/, metadata.json, and target.zip
    python3 ag_task1/generator/build.py --out <dir>    # cuts into <dir> only (used by gates.py rebuild_twice)
"""
import argparse
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import docs  # noqa: E402
import metadata  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

SYD_TZ = dt.timezone(dt.timedelta(hours=11))  # AEDT (UTC+11)


def _export_stamps():
    """Distinct in-fiction Sydney export timestamps (all <= 2026-12-31 18:00 AEDT)."""
    return {
        "asx_austraclear_fixed_income_roll_2026.csv":      dt.datetime(2026, 12, 30, 17, 14, 22, tzinfo=SYD_TZ),
        "sydney_fx_hedging_forward_points_2026.csv":       dt.datetime(2026, 12, 30, 17, 29, 10, tzinfo=SYD_TZ),
        "rba_fx_rates_daily_2022_2026.csv":                dt.datetime(2026, 12, 30, 17, 48, 36, tzinfo=SYD_TZ),
        "asx_daily_prices_2022_2026.parquet":              dt.datetime(2026, 12, 30, 18, 12, 44, tzinfo=SYD_TZ),
        "asx_daily_holdings_2022_2026.parquet":            dt.datetime(2026, 12, 30, 18, 27, 18, tzinfo=SYD_TZ),
        "asx_broker_fills_2022_2026.csv":                  dt.datetime(2026, 12, 30, 18, 41, 52, tzinfo=SYD_TZ),
        "asx_security_master_and_actions_2022_2026.jsonl": dt.datetime(2026, 12, 30, 18, 55, 8, tzinfo=SYD_TZ),
        "prime_broker_stock_loan_2022_2026.csv":           dt.datetime(2026, 12, 30, 19, 16, 30, tzinfo=SYD_TZ),
        "asx_sector_hedge_windows_2022_2026.csv":          dt.datetime(2026, 12, 30, 19, 34, 12, tzinfo=SYD_TZ),
        "ato_fifo_tax_lots_2022_2026.csv":                 dt.datetime(2026, 12, 31, 8, 22, 40, tzinfo=SYD_TZ),
        "fund_admin_monthly_nav_2022_2026.csv":            dt.datetime(2026, 12, 31, 9, 10, 16, tzinfo=SYD_TZ),
        "strategy_signal_archive_2022_2026.jsonl":         dt.datetime(2026, 12, 31, 9, 44, 54, tzinfo=SYD_TZ),
        "bennelong_fy2027_target_weights.csv":             dt.datetime(2026, 12, 31, 10, 52, 26, tzinfo=SYD_TZ),
        "ic_year_end_minutes_2026_12.txt":                 dt.datetime(2026, 12, 31, 11, 35, 0, tzinfo=SYD_TZ),
    }


def build_pack(out_dir, write_zip_and_meta=True):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    counts, w = pack.write_pack(out_dir)
    doc_stamps = docs.write_docs(out_dir)
    fallback = _export_stamps()
    # own_mtimes reads internal timestamps for PDFs/DOCX and uses fallback for CSV/Parquet/JSONL/TXT
    postprocess.own_mtimes(out_dir, fallback)

    if write_zip_and_meta:
        metadata.write_metadata(TASK_DIR, counts)
        zip_path = os.path.join(TASK_DIR, "target.zip")
        postprocess.zip_folder(out_dir, zip_path, zone="Australia/Sydney")
    return counts, doc_stamps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Output folder (default: ag_task1/target)")
    args = ap.parse_args()
    if args.out:
        counts, _ = build_pack(os.path.abspath(args.out), write_zip_and_meta=False)
        print(f"Built {len(os.listdir(args.out))} files into {args.out}")
    else:
        target_dir = os.path.join(TASK_DIR, "target")
        counts, _ = build_pack(target_dir, write_zip_and_meta=True)
        print(f"Built {len(os.listdir(target_dir))} files into {target_dir}, metadata.json, and target.zip")
        for k, v in sorted(counts.items()):
            print(f"  {k:52s} {v:>8,d} rows")


if __name__ == "__main__":
    main()
