#!/usr/bin/env python3
"""Build ag_task10 v3 target/ directory and deterministic target.zip with distinct France CET timestamps."""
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

CET = ZoneInfo("Europe/Paris")

MTIMES = {
    "MAIR_Underwriting_Operations_Charter_2026.pdf": dt.datetime(2026, 12, 14, 16, 22, 14, tzinfo=CET),
    "branch_endorsement_rollout_2027.xlsx": dt.datetime(2026, 12, 15, 16, 45, 22, tzinfo=CET),
    "MAIR_Reinsurance_Capital_Standard_2027.pdf": dt.datetime(2026, 12, 16, 14, 18, 10, tzinfo=CET),
    "reinsurance_program_quotes_2027.xlsx": dt.datetime(2026, 12, 16, 15, 30, 44, tzinfo=CET),
    "MAIR_ESG_Commuting_Survey_2026.pdf": dt.datetime(2026, 12, 18, 15, 5, 18, tzinfo=CET),
    "lyon_hq_it_helpdesk_tickets_2026.xlsx": dt.datetime(2026, 12, 19, 14, 15, 36, tzinfo=CET),
    "branch_code_crosswalk.csv": dt.datetime(2026, 12, 21, 9, 18, 12, tzinfo=CET),
    "xol_treaty_terms_2027.csv": dt.datetime(2026, 12, 21, 11, 42, 28, tzinfo=CET),
    "group_captive_terms_2026.csv": dt.datetime(2026, 12, 22, 10, 14, 46, tzinfo=CET),
    "pilot_subsidy_waves_2021_2026.csv": dt.datetime(2026, 12, 23, 14, 8, 52, tzinfo=CET),
    "mair_real_estate_office_leases_2026.csv": dt.datetime(2026, 12, 28, 15, 24, 16, tzinfo=CET),
    "insured_site_schedule_2019_2027.csv": dt.datetime(2026, 12, 29, 9, 46, 30, tzinfo=CET),
    "corporate_group_hierarchy_2019_2027.csv": dt.datetime(2026, 12, 29, 13, 12, 8, tzinfo=CET),
    "machinery_plant_register_2026.csv": dt.datetime(2026, 12, 30, 11, 28, 40, tzinfo=CET),
    "captive_settlement_ledger_2019_2026.csv": dt.datetime(2026, 12, 31, 6, 32, 18, tzinfo=CET),
    "site_property_claims_2019_2026.csv": dt.datetime(2026, 12, 31, 7, 14, 54, tzinfo=CET),
    "subsidiary_working_losses_2019_2026.csv": dt.datetime(2026, 12, 31, 7, 52, 26, tzinfo=CET),
    "machinery_breakdown_pilot_2021_2026.csv": dt.datetime(2026, 12, 31, 8, 28, 10, tzinfo=CET),
}


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    pack.generate_pack(target_dir)
    docs.generate_docs(target_dir)
    postprocess.own_mtimes(target_dir, MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Paris")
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
