#!/usr/bin/env python3
"""Build ag_task12 v3 target/ directory and deterministic target.zip with distinct CET timestamps."""
import argparse
import datetime as dt
import os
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

CET = ZoneInfo("Europe/Brussels")

MTIMES = {
    "BSK_Collections_Operations_Charter_2026.pdf": dt.datetime(2026, 12, 14, 16, 48, 12, tzinfo=CET),
    "BSK_Credit_Recovery_Valuation_Policy_2027.pdf": dt.datetime(2026, 12, 18, 14, 26, 20, tzinfo=CET),
    "BSK_Branch_Cash_Vault_Audit_2026.pdf": dt.datetime(2026, 12, 21, 13, 15, 8, tzinfo=CET),
    "portfolio_bids_and_schedules_2027.xlsx": dt.datetime(2026, 12, 22, 15, 10, 34, tzinfo=CET),
    "book_code_crosswalk.csv": dt.datetime(2026, 12, 23, 9, 22, 40, tzinfo=CET),
    "collections_budget_allocation_2026.xlsx": dt.datetime(2026, 12, 28, 16, 42, 18, tzinfo=CET),
    "mortgage_escrow_tax_disbursements_2026.xlsx": dt.datetime(2026, 12, 29, 11, 18, 44, tzinfo=CET),
    "retail_branch_atm_uptime_2026.csv": dt.datetime(2026, 12, 30, 14, 5, 16, tzinfo=CET),
    "borrower_credit_master_2026.csv": dt.datetime(2026, 12, 31, 6, 14, 22, tzinfo=CET),
    "account_monthly_payment_tape_2024_2026.csv": dt.datetime(2026, 12, 31, 6, 48, 10, tzinfo=CET),
    "monthly_book_cash_collections_2023_2026.csv": dt.datetime(2026, 12, 31, 7, 12, 36, tzinfo=CET),
    "gl_collections_expense_2024_2026.csv": dt.datetime(2026, 12, 31, 7, 38, 50, tzinfo=CET),
    "workflow_event_log_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 6, 14, tzinfo=CET),
    "loan_guarantee_register_2026.csv": dt.datetime(2026, 12, 31, 8, 29, 42, tzinfo=CET),
    "facility_review_refresh_log_2024_2026.csv": dt.datetime(2026, 12, 31, 8, 51, 28, tzinfo=CET),
    "guarantee_claims_settled_2024_2026.csv": dt.datetime(2026, 12, 31, 9, 17, 4, tzinfo=CET),
}


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    pack.generate_pack(target_dir)
    docs.generate_docs(target_dir)
    postprocess.own_mtimes(target_dir, MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Brussels")
        print(f"Built {zip_path} with {len(MTIMES)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(MTIMES)} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Optional scratch directory for deterministic rebuild tests")
    args = ap.parse_args()
    if args.out:
        build_pack(args.out, None)
    else:
        build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
