#!/usr/bin/env python3
"""Write ag_task10/metadata.json with full source provenance, pull dates, licenses, and SHA-256 digests."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

FILE_META = {
    "WTI_2027_Capital_Allocation_Standard.pdf": ("document", "governing_standard", "Solvency II 2027 fleet capacity allocation governance document WTI-CAP-2027"),
    "WTI_Underwriting_Charter_2026.pdf": ("document", "governing_charter", "Motor fleet administration and claims operations governance document WTI-OPS-2026"),
    "WTI_Office_Sustainability_Note_2026.pdf": ("document", "distractor", "Warsaw HQ 2026 building energy and staff vehicle sustainability review"),
    "tariff_and_capital_plan_2027.xlsx": ("spreadsheet", "schedule_or_plan", "2027 regional tariff schedules, fixed overhead, and Solvency II capital requirements"),
    "quarterly_underwriting_summary_2019_2026.xlsx": ("spreadsheet", "financial_reconciliation", "2019-2026 quarterly earned exposure and claims financial summary by regional book"),
    "company_pool_car_mileage_2026.xlsx": ("spreadsheet", "distractor", "2026 administrative staff vehicle mileage, fuel spend, and lease log"),
    "regional_book_crosswalk.csv": ("structured", "crosswalk", "1:1 identifier mapping table for pre-April 2024 regional numeric codes"),
    "fleet_vehicle_class_specs.csv": ("structured", "reference_register", "Polish road-freight vehicle weight classes and e-TOLL tariff categories"),
    "broker_agency_directory_2026.csv": ("structured", "reference_register", "Directory of 35 KNF-licensed Polish regional brokerage agencies"),
    "historical_earned_exposure_2019_2026.csv": ("structured", "exposure_summary", "Annual 2019-2026 earned vehicle-years, active contracts, premium, and third-party claimable totals"),
    "claim_lifecycle_transactions_2019_2026.csv": ("structured", "primary_record", "Raw 2019-2026 motor claim payment and reserve accounting transaction extract"),
    "claims_office_staffing_2019_2026.csv": ("structured", "operational_log", "Annual 2019-2026 regional claims office adjuster headcount and workload counts"),
    "policy_renewal_panel_2021_2026.csv": ("structured", "primary_record", "2021-2026 annual fleet contract offer register with vehicle counts, rate adjustments, and outcomes"),
    "midterm_endorsement_ledger_2021_2026.csv": ("structured", "event_timeline", "Raw 2021-2026 dated fleet schedule vehicle addition and removal transaction extract"),
    "expiring_fleet_roster_2026.csv": ("structured", "schedule_or_plan", "Expiring December 2026 active fleet contract roster across seven Polish regions"),
    "subrogation_recovery_cases_2021_2026.csv": ("structured", "primary_record", "2021-2026 third-party recovery case register with dates, statuses, and PLN amounts"),
    "counterparty_insolvency_notices_2021_2026.csv": ("structured", "operational_log", "2021-2026 Polish KRZ district-court restructuring and bankruptcy notices by region"),
    "warsaw_hq_utility_meters_2026.csv": ("structured", "distractor", "Monthly 2026 Warsaw headquarters electricity, heating, and water meter readings"),
}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_metadata():
    files = []
    for fname in sorted(FILE_META):
        fpath = os.path.join(TARGET_DIR, fname)
        assert os.path.exists(fpath), f"Missing target file: {fpath}"
        cat, role, desc = FILE_META[fname]
        files.append({
            "filename": fname,
            "category": cat,
            "role": role,
            "description": desc,
            "size_bytes": os.path.getsize(fpath),
            "sha256": _sha256(fpath),
            "source": "Synthetic in-house simulation (ag_task10/generator/pack.py + docs.py, Seed 1723)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (Synthetic)",
        })
    meta = {
        "task": "ag_task10",
        "architecture": "v4",
        "world": "Wisla Transport Indemnity S.A. (Warsaw, Poland, PLN)",
        "as_of_date": "2026-12-31",
        "seed": 1723,
        "source": "Synthetic in-house simulation (ag_task10/generator/core.py, pack.py, docs.py)",
        "pull_date": "2026-12-31",
        "license": "CC0-1.0 (Synthetic)",
        "file_count": len(files),
        "usable_file_count": sum(1 for x in files if x["role"] != "distractor"),
        "distractor_count": sum(1 for x in files if x["role"] == "distractor"),
        "categories": sorted(list({x["category"] for x in files})),
        "files": files,
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path} ({len(files)} files, {meta['usable_file_count']} usable, {meta['distractor_count']} distractors).")


if __name__ == "__main__":
    write_metadata()
