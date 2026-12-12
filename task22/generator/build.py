#!/usr/bin/env python3
"""
task22/generator/build.py
=========================
Builds target/ cleanly with distinct, realistic per-file timestamps strictly
prior to the as-of date (2027-04-12) using house writers/postprocess.py.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import pack  # noqa: E402
import postprocess  # noqa: E402

import datetime as dt

# Distinct realistic Finnish weekday business-hour export timestamps (UTC, Mon-Fri,
# skipping Good Friday 2027-03-26 and Easter Monday 2027-03-29, interleaved across streams);
# the PDF takes its own container /ModDate (2027-04-06T09:15:00Z, Tue) via own_mtimes.
TARGET_TIMESTAMPS = {
    "district_asset_outlook_2028.csv":                dt.datetime(2027, 3, 17, 7, 14, 22, tzinfo=dt.timezone.utc),
    "xfmr_scada_provisional_2023_2026.csv":           dt.datetime(2027, 3, 24, 6, 42, 11, tzinfo=dt.timezone.utc),
    "xfmr_engineer_postmortem_2023_2026.csv":         dt.datetime(2027, 3, 25, 11, 19, 5, tzinfo=dt.timezone.utc),
    "xfmr_fiber_blind_audit_2023_2026.csv":           dt.datetime(2027, 3, 19, 9, 33, 48, tzinfo=dt.timezone.utc),
    "conductor_span_register.csv":                    dt.datetime(2027, 3, 16, 8, 5, 17, tzinfo=dt.timezone.utc),
    "conductor_span_panel_2021_2026.csv":             dt.datetime(2027, 3, 31, 10, 27, 40, tzinfo=dt.timezone.utc),
    "busbar_angle_telemetry_2021_2026.csv":           dt.datetime(2027, 3, 23, 7, 51, 9, tzinfo=dt.timezone.utc),
    "breaker_annual_cohorts_2022_2025.csv":           dt.datetime(2027, 3, 30, 12, 16, 33, tzinfo=dt.timezone.utc),
    "breaker_fleet_2026_12.csv":                      dt.datetime(2027, 3, 18, 13, 8, 54, tzinfo=dt.timezone.utc),
    "breaker_switching_pulse_log_2022_2026.csv":      dt.datetime(2027, 4, 1, 6, 22, 19, tzinfo=dt.timezone.utc),
    "cable_joint_cohorts_2022_2025.csv":              dt.datetime(2027, 3, 22, 8, 47, 2, tzinfo=dt.timezone.utc),
    "cable_joint_inspections_2026.csv":               dt.datetime(2027, 4, 2, 11, 11, 37, tzinfo=dt.timezone.utc),
    "substation_perimeter_patrol_2026.csv":           dt.datetime(2027, 4, 5, 12, 4, 15, tzinfo=dt.timezone.utc),
    "winter_access_road_clearing_2026.csv":           dt.datetime(2027, 3, 15, 10, 29, 44, tzinfo=dt.timezone.utc),
}


def build(target_dir=None):
    if target_dir is None:
        target_dir = os.path.join(os.path.dirname(HERE), "target")
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    counts, wdata = pack.write_pack(target_dir)
    postprocess.own_mtimes(target_dir, TARGET_TIMESTAMPS)
    return counts, wdata


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    c, _ = build(tdir)
    print(f"Built {len(c)} files in {tdir}")
    for k, v in sorted(c.items()):
        print(f"  {k:48s} {v:10d}")
