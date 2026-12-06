#!/usr/bin/env python3
"""Build ag_task9/target/ (13 files) and zip ag_task9/target.zip with distinct Europe/Amsterdam CET mtimes."""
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
CET = dt.timezone(dt.timedelta(hours=1))

# Distinct mtimes, every PDF and XLSX mtime strictly at or after its internal modified metadata stamp
FILE_MTIMES = {
    "agricultural_irrigation_permits_2026.json": dt.datetime(2026, 10, 15, 16, 12, 10, tzinfo=CET),
    "recreational_lock_passages_2026.csv": dt.datetime(2026, 10, 19, 11, 24, 32, tzinfo=CET),
    "dike_grass_mowing_inspection_2026.csv": dt.datetime(2026, 10, 21, 14, 18, 44, tzinfo=CET),
    "storm_design_hydrograph_72h.csv": dt.datetime(2026, 10, 23, 10, 5, 18, tzinfo=CET),
    "estuary_river_gauge_hydrographs_2022_2026.csv": dt.datetime(2026, 10, 28, 17, 14, 26, tzinfo=CET),
    "borehole_piezometer_stratigraphy_2022_2026.csv": dt.datetime(2026, 10, 28, 18, 32, 12, tzinfo=CET),
    "ditch_salinity_conductivity_2022_2026.tsv": dt.datetime(2026, 10, 29, 9, 45, 50, tzinfo=CET),
    "hourly_sluice_pump_scada_2022_2026.csv": dt.datetime(2026, 10, 29, 12, 18, 8, tzinfo=CET),
    "polder_hydraulic_asset_register.xlsx": dt.datetime(2026, 10, 29, 15, 4, 22, tzinfo=CET),
    "Telemetry_Station_Cutover_Note_2024.pdf": dt.datetime(2026, 10, 29, 16, 40, 14, tzinfo=CET),
    "capital_works_schedule_2026_2027.csv": dt.datetime(2026, 10, 30, 13, 22, 36, tzinfo=CET),
    "civil_works_closeout_ledger_2023_2026.csv": dt.datetime(2026, 10, 31, 8, 50, 16, tzinfo=CET),
    "RMW_Delta_Safety_Standard_2027.pdf": dt.datetime(2026, 10, 31, 9, 42, 28, tzinfo=CET),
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
        postprocess.zip_folder(dest, TARGET_ZIP, zone="Europe/Amsterdam")
        print(f"Built {TARGET_ZIP} with {len(os.listdir(dest))} files.")
    else:
        print(f"Built scratch pack in {dest} with {len(os.listdir(dest))} files.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    build_target(out_dir=args.out)
