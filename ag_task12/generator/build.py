#!/usr/bin/env python3
"""Build ag_task12 v2 target/ directory and deterministic target.zip with distinct timestamps."""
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

EET = ZoneInfo("Europe/Helsinki")

MTIMES = {
    "Core_Banking_Migration_Note_2024.pdf": dt.datetime(2026, 10, 26, 11, 20, 14, tzinfo=EET),
    "SKO_Recovery_Valuation_Standard_2027.pdf": dt.datetime(2026, 10, 22, 14, 30, 8, tzinfo=EET),
    "regional_credit_pool_master.xlsx": dt.datetime(2026, 10, 28, 14, 40, 22, tzinfo=EET),
    "delinquent_account_ledger_2022_2026.csv": dt.datetime(2026, 10, 31, 6, 12, 18, tzinfo=EET),
    "kiinteistorekisteri_mortgage_deeds_2021_2026.csv": dt.datetime(2026, 10, 30, 18, 5, 44, tzinfo=EET),
    "settlement_bundle_ledger_2022_2026.csv": dt.datetime(2026, 10, 30, 17, 14, 30, tzinfo=EET),
    "closed_bundle_loan_schedule_2022_2026.csv": dt.datetime(2026, 10, 30, 17, 16, 42, tzinfo=EET),
    "employer_garnishment_batches_2024_2026.csv": dt.datetime(2026, 10, 31, 7, 8, 10, tzinfo=EET),
    "ulosotto_creditor_docket_2024_2026.csv": dt.datetime(2026, 10, 31, 7, 22, 54, tzinfo=EET),
    "district_court_monthly_dockets_2022_2026.csv": dt.datetime(2026, 10, 31, 8, 4, 16, tzinfo=EET),
    "court_statutory_fee_ledger_2022_2026.tsv": dt.datetime(2026, 10, 31, 8, 19, 32, tzinfo=EET),
    "branch_atm_cash_servicing_2026.csv": dt.datetime(2026, 10, 29, 15, 22, 40, tzinfo=EET),
    "member_shareholder_meetings_2026.csv": dt.datetime(2026, 10, 27, 13, 10, 12, tzinfo=EET),
    "headquarters_it_licenses_2026.json": dt.datetime(2026, 10, 28, 10, 48, 26, tzinfo=EET),
}


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    pack.generate_pack(target_dir)
    docs.generate_docs(target_dir)
    postprocess.own_mtimes(target_dir, MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Helsinki")
        print(f"Built {zip_path} with {len(MTIMES)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(MTIMES)} files.")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
