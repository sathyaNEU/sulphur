#!/usr/bin/env python3
"""Build complete target/ pack (13 multi-format files: 1 PDF, 2 JSON, 2 XLSX, 6 CSV, 1 TSV, 1 SQLITE)
and byte-deterministic target.zip for ag_task2 v5."""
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

LJU = ZoneInfo("Europe/Ljubljana")

# Distinct deterministic pre-as-of file modification stamps (Europe/Ljubljana, all <= 2026-12-31)
FILE_STAMPS = {
    "public_library_circulation_2025.json": dt.datetime(2026, 11, 18, 10, 14, 0, tzinfo=LJU),
    "slovenia_vineyard_census_2025.csv": dt.datetime(2026, 12, 4, 15, 22, 0, tzinfo=LJU),
    "Parliamentary_Resolution_2027_Housing_Equalization.pdf": dt.datetime(2026, 12, 14, 10, 30, 0, tzinfo=LJU),
    "statutory_appropriation_bands_2027.json": dt.datetime(2026, 12, 14, 14, 12, 0, tzinfo=LJU),
    "industrial_producer_price_index_2024_2026.xlsx": dt.datetime(2026, 12, 22, 14, 15, 0, tzinfo=LJU),
    "tax_verification_calibration_2025.csv": dt.datetime(2026, 12, 23, 11, 40, 0, tzinfo=LJU),
    "field_residency_audits_2024_2025.csv": dt.datetime(2026, 12, 26, 16, 18, 0, tzinfo=LJU),
    "cadastral_dwelling_frame_2027.xlsx": dt.datetime(2026, 12, 28, 11, 20, 0, tzinfo=LJU),
    "housing_entitlement_interviews_2026.tsv": dt.datetime(2026, 12, 29, 9, 52, 0, tzinfo=LJU),
    "slovenia_permit_registry_2024_2026.sqlite": dt.datetime(2026, 12, 29, 15, 44, 0, tzinfo=LJU),
    "e_uprava_signs_of_life_2026.csv": dt.datetime(2026, 12, 30, 10, 26, 0, tzinfo=LJU),
    "utility_occupancy_snapshots_2025_2026.csv": dt.datetime(2026, 12, 30, 14, 38, 0, tzinfo=LJU),
    "municipal_utility_postings_2025_2026.csv": dt.datetime(2026, 12, 30, 17, 12, 0, tzinfo=LJU),
}


def build_pack(target_dir, zip_path=None):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    docs.build_all_docs(target_dir)
    pack.build_pack_data(target_dir)

    found = sorted(os.listdir(target_dir))
    assert set(found) == set(FILE_STAMPS.keys()), f"Pack mismatch: {set(found) ^ set(FILE_STAMPS.keys())}"
    for fn in found:
        fp = os.path.join(target_dir, fn)
        ts = FILE_STAMPS[fn].timestamp()
        os.utime(fp, (ts, ts))

    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, prefix="", zone="Europe/Ljubljana")
    print(f"Built pack: {len(found)} files -> {zip_path}")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
