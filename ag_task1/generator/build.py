#!/usr/bin/env python3
"""Build target/ directory and deterministic target.zip with distinct Asia/Singapore timestamps."""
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

SGT = ZoneInfo("Asia/Singapore")

# Distinct realistic pre-as-of file timestamps (Nov 12 - Dec 31, 2026 SGT)
FILE_STAMPS = {
    "Trading_Desk_Architecture_Note.pdf": dt.datetime(2026, 12, 31, 16, 5, 0, tzinfo=SGT),
    "trustee_grant_committee_summary_2026.pdf": dt.datetime(2026, 12, 4, 14, 50, 0, tzinfo=SGT),
    "foundation_grant_disbursements_2026.xlsx": dt.datetime(2026, 12, 4, 11, 45, 0, tzinfo=SGT),
    "dealer_overlay_proposals.xlsx": dt.datetime(2026, 12, 17, 17, 25, 0, tzinfo=SGT),
    "IC_Mandate_Selection_Brief.pdf": dt.datetime(2026, 12, 18, 15, 42, 0, tzinfo=SGT),
    "asean_market_holidays_and_settlements_2021_2027.csv": dt.datetime(2026, 12, 22, 10, 14, 0, tzinfo=SGT),
    "collar_roll_shadow_pilot_2026.csv": dt.datetime(2026, 10, 15, 18, 5, 0, tzinfo=SGT),
    "sgx_daily_realized_variance_2021_2026.csv": dt.datetime(2026, 12, 31, 17, 35, 0, tzinfo=SGT),
    "constituent_option_basis_2021_2026.csv": dt.datetime(2026, 12, 31, 17, 42, 0, tzinfo=SGT),
    "constituent_dealer_gamma_2021_2026.csv": dt.datetime(2026, 12, 31, 17, 48, 0, tzinfo=SGT),
    "macro_market_curves_2021_2026.csv": dt.datetime(2026, 12, 31, 17, 55, 0, tzinfo=SGT),
    "market_data_feed_incidents_2024_2026.csv": dt.datetime(2026, 12, 31, 18, 2, 0, tzinfo=SGT),
    "collar_roll_session_executions_2024_2026.csv": dt.datetime(2026, 12, 31, 18, 8, 0, tzinfo=SGT),
    "delta_hedge_session_fills_2024_2026.csv": dt.datetime(2026, 12, 31, 18, 14, 0, tzinfo=SGT),
    "ccp_variation_margin_ledger_2024_2026.csv": dt.datetime(2026, 12, 31, 18, 21, 0, tzinfo=SGT),
    "singapore_office_utilities_2026.csv": dt.datetime(2026, 12, 31, 16, 40, 0, tzinfo=SGT),
}


def build_pack(out_dir, zip_path=None):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    docs.build_pdfs(out_dir)
    pack.build_data_files(out_dir)

    # Apply distinct deterministic file modification times before zipping
    for fn, stamp in FILE_STAMPS.items():
        fp = os.path.join(out_dir, fn)
        if os.path.isfile(fp):
            ts = stamp.timestamp()
            os.utime(fp, (ts, ts))

    if zip_path:
        postprocess.zip_folder(out_dir, zip_path, prefix="", zone="Asia/Singapore")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
