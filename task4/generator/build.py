#!/usr/bin/env python3
"""Deterministic one-shot build pipeline for task4 Architecture 16
(Stichting Rijnwaard Statistiek, Utrecht, Netherlands).

Runs:
  1. pack.py       -> 10 non-PDF files in target/
  2. docs.py       -> 2 Word-exported PDFs in target/ via officepdf.py
  3. analysis.py   -> figures.json & effort.json from cut target/
  4. deliver.py    -> golden/rijnwaard_monitoring_rule_2027.json & .xlsx
  5. writeup.py    -> submission.md strictly from figures.json
  6. metadata.py   -> metadata.json
  7. Distinct per-file mtimes & deterministic zip_folder -> target.zip, golden.zip
  8. checks.py     -> 45+ assertions (R1-R7, SF1-SF12, realism, distractors)
  9. verify.py     -> independent zero-drift verification from zips
"""
import datetime as dt
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

import pack
import docs
import analysis
import deliver
import writeup
import metadata
import postprocess
import checks
import verify

# Distinct authentic per-file mtimes (all target/ <= 2026-12-31; all golden/ > 2026-12-31)
TARGET_MTIMES = {
    "rase4_retrospective_review_2025.pdf":    dt.datetime(2026, 3, 19, 11, 29, 18, tzinfo=dt.timezone.utc),
    "participant_fee_tiers_2026.xlsx":        dt.datetime(2026, 11, 12, 9, 44, 2, tzinfo=dt.timezone.utc),
    "monitoring_dial_schedule_2027.xlsx":     dt.datetime(2026, 12, 18, 14, 25, 44, tzinfo=dt.timezone.utc),
    "MRS-2027_monitoring_rule_standard.pdf":  dt.datetime(2026, 12, 18, 15, 14, 38, tzinfo=dt.timezone.utc),
    "signature_crosswalk_2026.tsv":           dt.datetime(2026, 12, 20, 16, 42, 11, tzinfo=dt.timezone.utc),
    "governance_correspondence_dec2026.txt":  dt.datetime(2026, 12, 21, 9, 45, 20, tzinfo=dt.timezone.utc),
    "rase4_deployment_notes_2026.txt":        dt.datetime(2026, 12, 22, 13, 18, 49, tzinfo=dt.timezone.utc),
    "feature_registry_2026.json":             dt.datetime(2026, 12, 28, 10, 5, 33, tzinfo=dt.timezone.utc),
    "clearing_latency_sla_2026.csv":          dt.datetime(2026, 12, 29, 17, 12, 4, tzinfo=dt.timezone.utc),
    "benchmark_cohort_2026.csv":              dt.datetime(2026, 12, 30, 19, 34, 26, tzinfo=dt.timezone.utc),
    "signature_event_log_2026.csv":           dt.datetime(2026, 12, 31, 8, 11, 52, tzinfo=dt.timezone.utc),
    "dual_channel_stress_telemetry.sqlite":   dt.datetime(2026, 12, 31, 8, 24, 15, tzinfo=dt.timezone.utc),
}

GOLDEN_MTIMES = {
    "rijnwaard_monitoring_rule_2027.json":          dt.datetime(2027, 1, 2, 9, 18, 10, tzinfo=dt.timezone.utc),
    "rijnwaard_statistical_calibration_2027.xlsx":  dt.datetime(2027, 1, 2, 9, 22, 15, tzinfo=dt.timezone.utc),
}


def _apply_mtimes(folder, table):
    for fname, stamp in table.items():
        fpath = os.path.join(folder, fname)
        assert os.path.isfile(fpath), f"Expected file missing for mtime: {fpath}"
        ts = stamp.timestamp()
        os.utime(fpath, (ts, ts))


def _hashes(path):
    raw = open(path, "rb").read()
    return hashlib.md5(raw).hexdigest(), hashlib.sha256(raw).hexdigest()[:16], len(raw)


def build_all():
    print("=== task4 Architecture 16 Build ===")
    pack.build_pack()
    docs.build_docs()
    analysis.run_analysis()
    deliver.build_deliverables()
    writeup.write_submission()
    metadata.write_metadata()

    _apply_mtimes(TARGET_DIR, TARGET_MTIMES)
    _apply_mtimes(GOLDEN_DIR, GOLDEN_MTIMES)

    postprocess.zip_folder(TARGET_DIR, TARGET_ZIP, zone="Europe/Amsterdam")
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Amsterdam")

    t_md5, t_sha, t_sz = _hashes(TARGET_ZIP)
    g_md5, g_sha, g_sz = _hashes(GOLDEN_ZIP)
    print(f"target.zip: {t_sz:,} bytes | md5={t_md5} | sha256_16={t_sha}")
    print(f"golden.zip: {g_sz:,} bytes | md5={g_md5} | sha256_16={g_sha}")

    rc_c = checks.run_checks()
    if rc_c != 0:
        return rc_c
    rc_v = verify.run_verify()
    return rc_v


if __name__ == "__main__":
    sys.exit(build_all())
