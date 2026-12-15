#!/usr/bin/env python3
"""build.py: Master deterministic builder for task23 (Lake Tallowmere Basin Authority, architecture v2).

Usage:
    python3 task23/generator/build.py                 # builds target/, golden/, zips, figures/effort/metadata
    python3 task23/generator/build.py --out <dir>     # builds deterministic scratch copy for rebuild check
"""
import argparse
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core
import deliver
import docs
import pack
import postprocess

# Distinct per-file UTC save timestamps inside the fiction calendar (pack <= 2026-06-30; golden 2026-07-02..03)
TARGET_FALLBACK_STAMPS = {
    "weir_annual_load_summary_2021_2025.csv": dt.datetime(2026, 3, 27, 4, 12, 0, tzinfo=dt.timezone.utc),
    "lake_bathymetry_sediment_cores_2022.json": dt.datetime(2026, 5, 7, 2, 33, 0, tzinfo=dt.timezone.utc),
    "riparian_bird_transect_counts_2021_2025.csv": dt.datetime(2026, 6, 5, 5, 41, 0, tzinfo=dt.timezone.utc),
    "geochemistry_sensor_qa_log.json": dt.datetime(2026, 6, 8, 3, 19, 0, tzinfo=dt.timezone.utc),
    "tallowmere_station_register.sqlite": dt.datetime(2026, 6, 12, 1, 47, 0, tzinfo=dt.timezone.utc),
    "tallowmere_boat_ramp_counters_2023_2025.csv": dt.datetime(2026, 6, 15, 6, 25, 0, tzinfo=dt.timezone.utc),
    "subsurface_gauging_network_2019_2025.csv": dt.datetime(2026, 6, 18, 2, 54, 0, tzinfo=dt.timezone.utc),
    "main_weir_geochemistry_2021_2025.csv": dt.datetime(2026, 6, 21, 4, 38, 0, tzinfo=dt.timezone.utc),
    "arm_hydrochemistry_events_2016_2025.ndjson": dt.datetime(2026, 6, 23, 5, 11, 0, tzinfo=dt.timezone.utc),
}

GOLDEN_FALLBACK_STAMPS = {
    "tallowmere_abatement_ranking_fy27.csv": dt.datetime(2026, 7, 2, 6, 18, 0, tzinfo=dt.timezone.utc),
}


def build_all(out_dir=None):
    world = core.simulate_world(core.SEED)
    spec, diag = core.build_spec(world)

    if out_dir is not None:
        tdir = os.path.join(out_dir, "target")
        gdir = os.path.join(out_dir, "golden")
        if os.path.isdir(tdir):
            shutil.rmtree(tdir)
        if os.path.isdir(gdir):
            shutil.rmtree(gdir)
        pack.build_pack(tdir, world)
        docs.build_docs(tdir)
        deliver.build_deliverables(TASK_DIR, gdir, tdir, world, spec, diag, write_meta=False)
        postprocess.own_mtimes(tdir, TARGET_FALLBACK_STAMPS)
        postprocess.own_mtimes(gdir, GOLDEN_FALLBACK_STAMPS)
        postprocess.zip_folder(tdir, os.path.join(out_dir, "target.zip"), zone="Australia/Hobart")
        postprocess.zip_folder(gdir, os.path.join(out_dir, "golden.zip"), zone="Australia/Hobart")
        return

    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(tdir):
        shutil.rmtree(tdir)
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)

    pack.build_pack(tdir, world)
    docs.build_docs(tdir)
    _, ranked = deliver.build_deliverables(TASK_DIR, gdir, tdir, world, spec, diag, write_meta=True)

    postprocess.own_mtimes(tdir, TARGET_FALLBACK_STAMPS)
    postprocess.own_mtimes(gdir, GOLDEN_FALLBACK_STAMPS)
    postprocess.zip_folder(tdir, os.path.join(TASK_DIR, "target.zip"), zone="Australia/Hobart")
    postprocess.zip_folder(gdir, os.path.join(TASK_DIR, "golden.zip"), zone="Australia/Hobart")

    print("Built task23 v2 pack (%d files) and goldens (2 files):" % len(os.listdir(tdir)))
    for r in ranked:
        print("  #%d  %-26s  yield=%.4f ug/L per AUD M" % (
            r["rank"], r["proposal_name"], r["abatement_yield_ug_l_per_aud_m"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="Optional scratch directory for byte-identical rebuild verification")
    args = ap.parse_args()
    build_all(args.out)


if __name__ == "__main__":
    main()
