#!/usr/bin/env python3
"""ag_task13/generator/build.py: Top-level deterministic builder for ag_task13.

Supports `--out <dir>` for gates.py --full byte-identical scratch rebuilds.
Without `--out`: cuts target/, target.zip, metadata.json, runs analysis.py (figures.json & effort.json),
and cuts golden/, golden.zip, and submission.md.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import analysis
import core
import goldens
import pack
import postprocess

FILE_META = {
    "nordfjord_tariff_protocol_nk2028.pdf":         ("document", "governing_standard", "Nordfjord Kraftsamvirke BA Tariff Framework NK-2028-B4 (May 2027)"),
    "nordfjord_elhub_staging_etl.py":               ("code", "operational_etl", "Production Elhub operational telemetry staging module (v4.12.3)"),
    "elhub_feeder_daily_telemetry_2021_2026.csv":   ("spreadsheet", "primary_record", "Daily 22 kV feeder load and resistive energy telemetry (2021-2026)"),
    "fjord_maritime_dispatch_log_2021_2026.csv":    ("spreadsheet", "second_grain_source", "Daily maritime and aquaculture cold-storage berth dispatch export (2021-2026)"),
    "fjord_maritime_contracts_2028.csv":            ("spreadsheet", "schedule_or_plan", "Contracted 2028 daily maritime and aquaculture dispatch commitments"),
    "ci_meter_monthly_reconciliation_2023_2026.csv": ("spreadsheet", "primary_record", "Monthly transformer-rated C&I revenue-meter sub-bus export (2023-2026)"),
    "ct_calibration_field_register_2023_2026.csv":  ("spreadsheet", "second_grain_source", "Field CT/VT maintenance visit archive (2023-2026)"),
    "calibration_schedule_2028.csv":                ("spreadsheet", "schedule_or_plan", "Active 2028 C&I meter roster and mandatory 2028 maintenance plan"),
    "hourly_imbalance_settlement_2025_2026.csv":    ("spreadsheet", "primary_record", "Sixty-minute Elhub balancing settlement deviation extract (2025-2026)"),
    "substation_pq_5min_samples_2025_2026.csv":     ("spreadsheet", "second_grain_source", "Periodic 24-hour high-frequency substation active-power campaigns (2025-2026)"),
    "elhub_zone_registry.json":                     ("structured", "reference_register", "Elhub balancing district asset registry and substation metadata"),
    "nordfjord_2026_capacity_review.xlsx":          ("spreadsheet", "context_artifact", "2026 winter peak substation transformer thermal utilization review"),
    "substation_snow_clearing_invoices_2024_2026.csv": ("spreadsheet", "unused_distractor", "Substation access-road winter snow-clearing contractor invoices (2024-2026)"),
    "cooperative_member_dividend_ledger_2023_2026.xlsx": ("spreadsheet", "unused_distractor", "Annual cooperative member patronage dividend distributions (2023-2026)"),
}


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 18), b""):
            h.update(chunk)
    return h.hexdigest()


def write_metadata(target_dir: str, out_path: str) -> None:
    files = []
    for name in sorted(os.listdir(target_dir)):
        cat, role, desc = FILE_META[name]
        fp = os.path.join(target_dir, name)
        files.append({
            "filename": name,
            "category": cat,
            "role": role,
            "size_bytes": os.path.getsize(fp),
            "sha256": _sha256(fp),
            "source": f"generated (ag_task13/generator/pack.py, seed {core.SEED})",
            "pull_date": pack.TARGET_STAMPS[name].strftime("%Y-%m-%d"),
            "license": "CC0-1.0",
            "description": desc,
        })
    meta = {
        "task": "ag_task13",
        "architecture": 1,
        "organization": pack.ORG,
        "geography": "Western Norway (Vestland and More og Romsdal)",
        "currency": "NOK",
        "as_of": pack.AS_OF.isoformat(),
        "pull_date": "2027-06-18",
        "license": "CC0-1.0",
        "source": f"generated: Western Norway regional electric cooperative settlement records (seed {core.SEED})",
        "decision": "which of the six balancing districts to certify as compliant for the 2028 Elhub transition and which to place on statutory reserve hold",
        "deliverables": [
            "nordfjord_2028_loss_reserve_schedule.csv",
            "nordfjord_2028_settlement_conformation.xlsx",
            "nordfjord_2028_conformation_pipeline.py",
        ],
        "stated_inputs": [
            "5840", "4780", "4120", "3180", "3950", "2940",
            "5.05", "5.40", "4.45", "4.75", "6.05", "3.65",
            "366", "35136", "35,136", "2028", "70", "420",
        ],
        "field_terms": ["tolerance", "seal", "quarantine"],
        "file_count": len(files),
        "categories": sorted({f["category"] for f in files}),
        "distractor_files": list(pack.DISTRACTOR_FILES),
        "files": files,
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Write only target/ files into a scratch directory (for byte-identical rebuild check).")
    a = ap.parse_args(argv)
    if a.out:
        out_dir = os.path.abspath(a.out)
        if os.path.isdir(out_dir):
            shutil.rmtree(out_dir)
        names = pack.write_all_target_files(out_dir)
        print(f"Built {len(names)} scratch target files in {out_dir}")
        return 0

    target_dir = os.path.join(TASK_DIR, "target")
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    names = pack.write_all_target_files(target_dir)
    zpath = os.path.join(TASK_DIR, "target.zip")
    postprocess.zip_folder(target_dir, zpath, prefix="", zone="Europe/Oslo")
    write_metadata(target_dir, os.path.join(TASK_DIR, "metadata.json"))
    figs, eff = analysis.run_full_analysis(target_dir)
    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figs, fh, indent=2); fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(eff, fh, indent=2); fh.write("\n")
    goldens.build_goldens_and_submission(figs)
    print(f"ag_task13 full build complete: {len(names)} target files, target.zip, golden.zip, figures.json, effort.json, submission.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
