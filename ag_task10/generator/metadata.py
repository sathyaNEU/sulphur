#!/usr/bin/env python3
"""Write ag_task10/metadata.json recording exact provenance, checksums, as_of date, and neutral descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "VKF_ORSA_Catastrophe_Standard_2027.pdf": ("policy_standard", "Vestland Kystgjensidig Actuarial Standard VKF-2027-02 governing 2027 Solvency-II 1-in-200 capital margin definitions and adequacy tiers."),
    "Actuarial_Data_Cutover_Note_2024.pdf": ("systems_note", "Actuarial Systems cutover note IT-2024-03 covering 2024 legacy zone identifiers, date formats, and October 2026 archival extracts."),
    "zone_underwriting_register.xlsx": ("reference_register", "Regional underwriting register workbook holding active 2027 and draft 2026 zone parameters, code crosswalk, Norsk Naturskadepool stage-damage table, and aggregate reinsurance program terms."),
    "active_policy_register_2026.csv": ("policy_register", "Annual October 2023-2026 property policy snapshots and active 2026-10-31 coastal mutual policies with floor area, sum insured, and deductibles."),
    "historical_storm_claims_2014_2025.csv": ("primary_claims", "Closed and settled 2014-2025 coastal property claim records with repaired floor area and paid settlement amounts across 64 winter weather events."),
    "coastal_storm_surge_gauges_2014_2025.csv": ("meteorology", "Met Norway coastal tide-gauge peak water level, barometric pressure, and peak gust observations across 2014-2025 winter events."),
    "municipal_cadastre_elevation_2026.csv": ("cadastre", "Kartverket municipal building stock summaries by coastal elevation stratum across western Norwegian municipalities."),
    "north_atlantic_nao_monthly_2008_2026.tsv": ("synoptic_index", "Monthly 2008/09-2025/26 North Atlantic atmospheric index, western Norway precipitation, and soil saturation series."),
    "inland_peril_claims_2008_2026.csv": ("inland_claims", "Settled 2008/09-2025/26 autumn and early-winter inland windstorm, landslide, and debris-flow claim payouts."),
    "branch_office_leases_2026.csv": ("distractor", "2026 monthly regional office rental, utilities, and branch staff counts."),
    "mutual_member_dividends_2025.csv": ("distractor", "2025 regional mutual policyholder rebate disbursement schedule."),
    "bergen_hq_fleet_mileage_2026.json": ("distractor", "2026 Bergen headquarters electric vehicle mileage and scheduled maintenance register."),
}


def write_metadata():
    files = []
    for fn in sorted(DESCS):
        fp = os.path.join(TARGET_DIR, fn)
        raw = open(fp, "rb").read()
        role, desc = DESCS[fn]
        files.append({
            "filename": fn,
            "role": role,
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "source": "Synthetic deterministic simulation (ag_task10 v2 generator, seed 1091)",
            "pull_date": "2026-10-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task10",
        "architecture": "v2",
        "organization": "Vestland Kystgjensidig Forsikring",
        "country": "Norway",
        "currency": "NOK",
        "as_of": "2026-10-31",
        "reporting_cutoff": "2026-10-31",
        "file_count": len(files),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
