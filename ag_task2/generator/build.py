#!/usr/bin/env python3
"""Build complete target/ pack (15 files: 3 PDF, 3 XLSX, 9 CSV) and deterministic target.zip for ag_task2 v4."""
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

TLL = ZoneInfo("Europe/Tallinn")

# Distinct deterministic pre-as-of file modification stamps (Europe/Tallinn, all <= 2026-12-31)
FILE_STAMPS = {
    "municipal_street_lighting_energy_2026.xlsx": dt.datetime(2026, 12, 11, 15, 28, 0, tzinfo=TLL),
    "Dwelling_Register_Certification_Notice_2026.pdf": dt.datetime(2026, 12, 14, 11, 15, 0, tzinfo=TLL),
    "Estonian_Register_Operations_Circular_2026.pdf": dt.datetime(2026, 12, 18, 10, 48, 0, tzinfo=TLL),
    "Tallinn_Office_Facilities_Memo_2026.pdf": dt.datetime(2026, 12, 21, 14, 32, 0, tzinfo=TLL),
    "estonian_county_reference_2026.csv": dt.datetime(2026, 12, 22, 11, 19, 0, tzinfo=TLL),
    "municipal_tax_parameters_2022_2026.csv": dt.datetime(2026, 12, 23, 16, 4, 0, tzinfo=TLL),
    "estonian_port_cargo_throughput_2026.csv": dt.datetime(2026, 12, 26, 13, 51, 0, tzinfo=TLL),
    "county_dwelling_frame_2026.xlsx": dt.datetime(2026, 12, 27, 16, 40, 0, tzinfo=TLL),
    "county_canvass_schedule_2026.xlsx": dt.datetime(2026, 12, 28, 14, 52, 0, tzinfo=TLL),
    "municipal_field_canvass_register_2016_2026.csv": dt.datetime(2026, 12, 29, 10, 18, 0, tzinfo=TLL),
    "parcel_valuation_roll_2026.csv": dt.datetime(2026, 12, 29, 15, 37, 0, tzinfo=TLL),
    "municipal_canvass_audit_history_2020_2026.csv": dt.datetime(2026, 12, 30, 11, 44, 0, tzinfo=TLL),
    "dwelling_exemption_audits_2022_2026.csv": dt.datetime(2026, 12, 30, 14, 22, 0, tzinfo=TLL),
    "duplication_incident_bulletins_2022_2026.csv": dt.datetime(2026, 12, 30, 16, 15, 0, tzinfo=TLL),
    "daily_district_duplicate_telemetry_2022_2026.csv": dt.datetime(2026, 12, 30, 17, 54, 0, tzinfo=TLL),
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
        postprocess.zip_folder(target_dir, zip_path, prefix="", zone="Europe/Tallinn")
    print(f"Built pack: {len(FILE_STAMPS)} files -> {zip_path}")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
