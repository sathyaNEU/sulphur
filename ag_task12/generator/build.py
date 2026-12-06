#!/usr/bin/env python3
"""Build ag_task12/target/ (13 files) and zip ag_task12/target.zip with distinct Europe/Helsinki EET mtimes."""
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
EET = dt.timezone(dt.timedelta(hours=2))

FILE_MTIMES = {
    "headquarters_it_licenses_2026.json": dt.datetime(2026, 10, 18, 16, 10, 22, tzinfo=EET),
    "member_shareholder_meetings_2026.csv": dt.datetime(2026, 10, 20, 11, 28, 14, tzinfo=EET),
    "branch_atm_cash_servicing_2026.csv": dt.datetime(2026, 10, 23, 14, 42, 36, tzinfo=EET),
    "foreclosure_liquidation_log_2024_2026.tsv": dt.datetime(2026, 10, 25, 10, 14, 18, tzinfo=EET),
    "district_court_case_intake_2021_2026.csv": dt.datetime(2026, 10, 26, 15, 22, 40, tzinfo=EET),
    "prh_employer_insolvency_register_2026.csv": dt.datetime(2026, 10, 27, 13, 36, 12, tzinfo=EET),
    "collateral_lien_registry_2024_2026.csv": dt.datetime(2026, 10, 28, 11, 18, 28, tzinfo=EET),
    "payroll_garnishment_remittances_2025_2026.csv": dt.datetime(2026, 10, 28, 16, 44, 52, tzinfo=EET),
    "regional_credit_pool_master.xlsx": dt.datetime(2026, 10, 29, 13, 25, 16, tzinfo=EET),
    "Core_Banking_Migration_Note_2024.pdf": dt.datetime(2026, 10, 29, 15, 44, 10, tzinfo=EET),
    "enforcement_remittance_ledger_2021_2026.csv": dt.datetime(2026, 10, 30, 10, 50, 34, tzinfo=EET),
    "delinquent_account_ledger_2021_2026.csv": dt.datetime(2026, 10, 30, 15, 12, 46, tzinfo=EET),
    "SKO_Recovery_Valuation_Standard_2027.pdf": dt.datetime(2026, 10, 31, 9, 18, 24, tzinfo=EET),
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
        postprocess.zip_folder(dest, TARGET_ZIP, zone="Europe/Helsinki")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(dest))} files.")
    else:
        print(f"Built scratch pack in {dest} with {len(os.listdir(dest))} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    build_target(out_dir=args.out)
