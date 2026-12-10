#!/usr/bin/env python3
"""Build ag_task12 v5 target/ directory and deterministic target.zip with distinct Europe/Paris timestamps."""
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

PARIS = ZoneInfo("Europe/Paris")

# Container files (.pdf, .xlsx) inherit their exact internal CreationDate/ModDate/dcterms:modified stamps;
# CSV operational extracts take distinct Europe/Paris pull timestamps <= 2026-12-31.
CSV_MTIMES = {
    "france_banque_sme_insolvency_index_2019_2026.csv": dt.datetime(2026, 12, 28, 11, 14, 22, tzinfo=PARIS),
    "external_dca_call_center_sla_2024_2026.csv": dt.datetime(2026, 12, 29, 15, 36, 48, tzinfo=PARIS),
    "regional_court_registry_log_2021_2026.csv": dt.datetime(2026, 12, 30, 10, 42, 16, tzinfo=PARIS),
    "target_2027_enforcement_roster.csv": dt.datetime(2026, 12, 30, 16, 18, 4, tzinfo=PARIS),
    "sme_workout_outcomes_2021_2026.csv": dt.datetime(2026, 12, 31, 9, 12, 34, tzinfo=PARIS),
    "restructuring_committee_dockets_2021_2026.csv": dt.datetime(2026, 12, 31, 9, 48, 10, tzinfo=PARIS),
    "arrangement_origination_register_2021_2026.csv": dt.datetime(2026, 12, 31, 10, 26, 52, tzinfo=PARIS),
    "active_arrangement_payments_2024_2026.csv": dt.datetime(2026, 12, 31, 11, 19, 28, tzinfo=PARIS),
    "judicial_enforcement_costs_2021_2026.csv": dt.datetime(2026, 12, 31, 12, 5, 44, tzinfo=PARIS),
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
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Paris")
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
