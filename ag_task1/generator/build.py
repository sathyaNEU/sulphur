#!/usr/bin/env python3
"""Build complete target/ pack (12 files across 6 formats: 3 PDF, 1 SQLite DB, 1 NDJSON, 3 CSV, 2 TSV, 2 XLSX)
and deterministic target.zip for ag_task1 v6."""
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

BRT = ZoneInfo("America/Sao_Paulo")

# Distinct deterministic pre-as-of file modification stamps (America/Sao_Paulo, all <= 2026-12-31)
FILE_STAMPS = {
    "B3_PUMA_OMS_Release_Note_2024.pdf": dt.datetime(2024, 6, 14, 11, 5, 0, tzinfo=BRT),
    "Tesouro_Direto_Yield_Bulletin_2026.pdf": dt.datetime(2026, 12, 15, 15, 3, 0, tzinfo=BRT),
    "b3_fii_dividend_calendar_2026.xlsx": dt.datetime(2026, 12, 17, 12, 36, 0, tzinfo=BRT),
    "Mandate_Capacity_Policy_2027.pdf": dt.datetime(2026, 12, 18, 16, 44, 0, tzinfo=BRT),
    "pinheiros_2027_capacity_plan.xlsx": dt.datetime(2026, 12, 30, 19, 22, 0, tzinfo=BRT),
    "b3_trading_calendar_2022_2027.csv": dt.datetime(2026, 12, 28, 16, 12, 0, tzinfo=BRT),
    "b3_macro_di1_ibov_2022_2026.tsv": dt.datetime(2026, 12, 30, 17, 42, 0, tzinfo=BRT),
    "b3_btc_securities_lending_2023_2026.tsv": dt.datetime(2026, 12, 30, 18, 5, 0, tzinfo=BRT),
    "b3_institutional_fills_2023_2026.csv": dt.datetime(2026, 12, 30, 18, 19, 0, tzinfo=BRT),
    "b3_intraday_resting_book_2022_2026.csv": dt.datetime(2026, 12, 30, 18, 34, 0, tzinfo=BRT),
    "pinheiros_mandate_backtest_2022_2026.db": dt.datetime(2026, 12, 30, 18, 52, 0, tzinfo=BRT),
    "cvm_peer_fund_disclosures_2022_2026.ndjson": dt.datetime(2026, 12, 30, 19, 14, 0, tzinfo=BRT),
}


def build_pack(target_dir, zip_path=None):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    docs.build_all_docs(target_dir)
    pack.build_data_files(target_dir)
    actual = sorted(os.listdir(target_dir))
    expected = sorted(FILE_STAMPS.keys())
    assert actual == expected, f"Pack file mismatch: actual={actual} vs expected={expected}"
    postprocess.own_mtimes(target_dir, FILE_STAMPS)
    if zip_path:
        if os.path.exists(zip_path):
            os.remove(zip_path)
        postprocess.zip_folder(target_dir, zip_path, zone="America/Sao_Paulo")
    return actual


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Build ag_task1 v6 input pack")
    ap.add_argument("--out", default=None, help="Output directory (if given, writes pack files there without touching target/ or target.zip)")
    args = ap.parse_args()
    if args.out:
        files = build_pack(args.out, zip_path=None)
        print(f"Built {len(files)} pack files in {args.out}")
    else:
        tdir = os.path.join(TASK_DIR, "target")
        zpath = os.path.join(TASK_DIR, "target.zip")
        files = build_pack(tdir, zpath)
        print(f"Built {len(files)} pack files in {tdir} and {zpath} ({os.path.getsize(zpath):,} bytes)")
