#!/usr/bin/env python3
"""Build ag_task10 v2 target/ directory and deterministic target.zip with distinct timestamps."""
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

CET = ZoneInfo("Europe/Oslo")

MTIMES = {
    "VKF_ORSA_Catastrophe_Standard_2027.pdf": dt.datetime(2026, 10, 21, 14, 10, 12, tzinfo=CET),
    "Actuarial_Data_Cutover_Note_2024.pdf": dt.datetime(2026, 10, 25, 11, 45, 28, tzinfo=CET),
    "zone_underwriting_register.xlsx": dt.datetime(2026, 10, 27, 14, 25, 18, tzinfo=CET),
    "active_policy_register_2026.csv": dt.datetime(2026, 10, 31, 6, 14, 22, tzinfo=CET),
    "historical_storm_claims_2014_2025.csv": dt.datetime(2026, 10, 30, 17, 18, 40, tzinfo=CET),
    "coastal_storm_surge_gauges_2014_2025.csv": dt.datetime(2026, 10, 30, 16, 42, 10, tzinfo=CET),
    "municipal_cadastre_elevation_2026.csv": dt.datetime(2026, 10, 29, 13, 12, 34, tzinfo=CET),
    "north_atlantic_nao_monthly_2008_2026.tsv": dt.datetime(2026, 10, 30, 11, 20, 46, tzinfo=CET),
    "inland_peril_claims_2008_2026.csv": dt.datetime(2026, 10, 31, 7, 10, 52, tzinfo=CET),
    "branch_office_leases_2026.csv": dt.datetime(2026, 10, 28, 15, 22, 14, tzinfo=CET),
    "mutual_member_dividends_2025.csv": dt.datetime(2026, 10, 26, 10, 35, 48, tzinfo=CET),
    "bergen_hq_fleet_mileage_2026.json": dt.datetime(2026, 10, 26, 16, 8, 26, tzinfo=CET),
}


def build_pack(out_dir=None, zip_path=None):
    target_dir = out_dir or os.path.join(TASK_DIR, "target")
    pack.generate_pack(target_dir)
    docs.generate_docs(target_dir)
    postprocess.own_mtimes(target_dir, MTIMES)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Oslo")
        print(f"Built {zip_path} with {len(MTIMES)} files.")
    else:
        print(f"Built scratch pack in {target_dir} with {len(MTIMES)} files.")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
