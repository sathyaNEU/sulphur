#!/usr/bin/env python3
"""Build complete target/ pack (15 files: 3 PDF, 3 XLSX, 9 CSV) and deterministic target.zip for ag_task2 v3."""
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

CPH = ZoneInfo("Europe/Copenhagen")

# Distinct deterministic pre-as-of file modification stamps (Europe/Copenhagen, all <= 2026-12-31)
FILE_STAMPS = {
    "Aarhus_Office_Lease_Summary.pdf": dt.datetime(2026, 12, 22, 14, 28, 0, tzinfo=CPH),
    "municipal_district_heating_tariff_2026.xlsx": dt.datetime(2026, 12, 9, 16, 33, 0, tzinfo=CPH),
    "Official_Labour_Register_Methodology.pdf": dt.datetime(2026, 12, 14, 11, 42, 0, tzinfo=CPH),
    "Provincial_Field_Operations_Manual.pdf": dt.datetime(2026, 12, 18, 10, 55, 0, tzinfo=CPH),
    "census_2021_nonpayroll_joint.csv": dt.datetime(2026, 12, 21, 9, 14, 0, tzinfo=CPH),
    "danish_province_reference_2026.csv": dt.datetime(2026, 12, 22, 13, 47, 0, tzinfo=CPH),
    "danish_coastal_ferry_traffic_2026.csv": dt.datetime(2026, 12, 26, 15, 22, 0, tzinfo=CPH),
    "provincial_household_frame_2026.xlsx": dt.datetime(2026, 12, 27, 17, 5, 0, tzinfo=CPH),
    "provincial_payroll_summary_2026.xlsx": dt.datetime(2026, 12, 28, 15, 18, 0, tzinfo=CPH),
    "voluntary_nonpayroll_subregister_2025.csv": dt.datetime(2026, 12, 29, 11, 30, 0, tzinfo=CPH),
    "tax_nonpayroll_sector_marginals_2025_2026.csv": dt.datetime(2026, 12, 30, 14, 12, 0, tzinfo=CPH),
    "social_nonpayroll_age_marginals_2025_2026.csv": dt.datetime(2026, 12, 30, 14, 28, 0, tzinfo=CPH),
    "voluntary_nonpayroll_subregister_2026.csv": dt.datetime(2026, 12, 30, 16, 5, 0, tzinfo=CPH),
    "agency_validation_screens_2026.csv": dt.datetime(2026, 12, 30, 17, 42, 0, tzinfo=CPH),
    "household_informal_diary_2025_2026.csv": dt.datetime(2026, 12, 30, 18, 19, 0, tzinfo=CPH),
}


def build_pack(target_dir, zip_path=None):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    docs.build_all_docs(target_dir)
    pack.build_pack_data(target_dir)

    for fn in sorted(os.listdir(target_dir)):
        assert fn in FILE_STAMPS, f"Missing FILE_STAMPS entry for {fn}"
        fp = os.path.join(target_dir, fn)
        ts = FILE_STAMPS[fn].timestamp()
        os.utime(fp, (ts, ts))

    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, prefix="", zone="Europe/Copenhagen")
    print(f"Built pack: {len(FILE_STAMPS)} files -> {zip_path}")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
