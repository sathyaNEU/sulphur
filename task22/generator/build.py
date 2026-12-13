#!/usr/bin/env python3
"""
task22/generator/build.py
=========================
Builds task22/target/ (15 CSVs + 1 LibreOffice Writer Directive PDF), applies
distinct weekday file timestamps strictly before the 2027-05-14 as-of date via
postprocess.own_mtimes, and packages task22/target.zip via zip_folder.
"""
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402


# Distinct weekday timestamps strictly before as-of 2027-05-14
FILE_STAMPS = {
    "retn_2028_priority_grant_directive.pdf":     dt.datetime(2027, 5, 7, 10, 30, 0, tzinfo=dt.timezone.utc),
    "operating_plan_2028.csv":                    dt.datetime(2027, 4, 28, 14, 12, 0, tzinfo=dt.timezone.utc),
    "bay_thermal_register.csv":                   dt.datetime(2027, 4, 19, 9, 45, 0, tzinfo=dt.timezone.utc),
    "bay_occupant_bookings_2022_2026.csv":        dt.datetime(2027, 4, 21, 16, 18, 0, tzinfo=dt.timezone.utc),
    "substation_busbar_metering_2022_2026.csv":   dt.datetime(2027, 4, 22, 11, 24, 0, tzinfo=dt.timezone.utc),
    "tie_contingency_events_2022_2026.csv":       dt.datetime(2027, 4, 23, 15, 36, 0, tzinfo=dt.timezone.utc),
    "planned_bay_bookings_2028.csv":              dt.datetime(2027, 5, 4, 13, 52, 0, tzinfo=dt.timezone.utc),
    "subtransmission_corridors.csv":              dt.datetime(2027, 4, 15, 10, 8, 0, tzinfo=dt.timezone.utc),
    "subtransmission_outage_log_2024_2026.csv":   dt.datetime(2027, 4, 26, 17, 4, 0, tzinfo=dt.timezone.utc),
    "grid_bus_voltage_hourly_2024_2026.csv":      dt.datetime(2027, 4, 27, 8, 42, 0, tzinfo=dt.timezone.utc),
    "mv_feeder_outage_reclose_2022_2026.csv":     dt.datetime(2027, 4, 29, 12, 16, 0, tzinfo=dt.timezone.utc),
    "grid_export_dg_registry_2022_2026.csv":      dt.datetime(2027, 4, 30, 14, 58, 0, tzinfo=dt.timezone.utc),
    "circuit_automation_panel_2022_2026.csv":     dt.datetime(2027, 5, 3, 9, 28, 0, tzinfo=dt.timezone.utc),
    "segment_outage_panel_2022_2026.csv":         dt.datetime(2027, 5, 5, 16, 40, 0, tzinfo=dt.timezone.utc),
    "substation_vegetation_contracts_2026.csv":   dt.datetime(2027, 5, 6, 11, 14, 0, tzinfo=dt.timezone.utc),
    "regional_fleet_fuel_log_2026.csv":           dt.datetime(2027, 5, 10, 15, 22, 0, tzinfo=dt.timezone.utc),
}


def build_target(seed=core.SEED, out_dir=None, write_zip=True):
    target_dir = os.path.abspath(out_dir) if out_dir else os.path.join(TASK_DIR, "target")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    pack.write_pack(target_dir, seed=seed)
    docs.write_directive(target_dir)

    # Stamp each file with its distinct weekday timestamp before as-of
    postprocess.own_mtimes(target_dir, fallback=FILE_STAMPS)

    zip_path = None
    if write_zip:
        zip_path = os.path.join(TASK_DIR, "target.zip")
        if os.path.exists(zip_path):
            os.remove(zip_path)
        postprocess.zip_folder(target_dir, zip_path, zone="Europe/Lisbon")
    return target_dir, zip_path


if __name__ == "__main__":
    out_arg = None
    if "--out" in sys.argv:
        idx = sys.argv.index("--out")
        out_arg = sys.argv[idx + 1]
    tdir, zp = build_target(core.SEED, out_dir=out_arg, write_zip=(out_arg is None))
    if zp:
        print(f"Built {tdir} ({len(os.listdir(tdir))} files) -> {zp} ({os.path.getsize(zp):,} bytes)")
    else:
        print(f"Built {tdir} ({len(os.listdir(tdir))} files)")
