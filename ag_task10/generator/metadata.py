#!/usr/bin/env python3
"""Write ag_task10/metadata.json recording provenance, license, pull date, and file inventory."""
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

ROLES = {
    "VKF_Solvency_Catastrophe_Circular_2027.pdf": ("document", "governing_standard", "Solvency-II Catastrophe Capital Circular VKF-2027-02"),
    "Policy_Admin_Migration_Note_2024.pdf": ("document", "reference_memo", "2024 legacy zone/station crosswalk and systems cutover note"),
    "coastal_zone_underwriting_register.xlsx": ("spreadsheet", "reference_register", "Active 7-zone capital register, crosswalk, and aggregate treaty layer schedule"),
    "storm_claims_loss_ledger_2019_2026.csv": ("structured", "primary_record", "2019-2026 granular coastal storm-surge property claims ledger (>26k rows)"),
    "north_sea_storm_track_archive_2019_2026.csv": ("structured", "exogenous_long_record", "2019-2026 6-hourly North Sea barometric pressure and coastal surge archive (>21k rows)"),
    "policy_renewal_endorsement_schedule_2024_2027.csv": ("structured", "second_grain_source", "2024-2027 coastal property endorsement ledger with valuation dates and ground elevations"),
    "broker_renewal_bordereau_2026.tsv": ("structured", "second_grain_source", "2026 regional broker-placed coastal property renewal bordereau"),
    "storm_event_claims_register_2019_2026.csv": ("structured", "validation_record", "2019-2026 catastrophe storm event claims closeout register"),
    "aggregate_treaty_bordereau_2019_2026.csv": ("structured", "validation_record", "2019-2026 historical aggregate catastrophe treaty bordereau"),
    "statutory_2027_winter_storm_scenario.csv": ("structured", "schedule_or_plan", "2027 statutory 1-in-200 winter coastal cyclone event table (21 events)"),
    "pleasure_craft_marina_renewals_2026.csv": ("structured", "unused_distractor", "2026 recreational marina hull renewals (out of scope)"),
    "aquaculture_netpen_inspections_2026.csv": ("structured", "unused_distractor", "2026 commercial aquaculture net-pen inspections (out of scope)"),
    "inland_forestry_firewatch_2026.json": ("structured", "unused_distractor", "2026 inland timber firewatch patrol log (out of scope)"),
}


def write_metadata():
    files = []
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        for info in sorted(zf.infolist(), key=lambda x: x.filename):
            cat, role, desc = ROLES[info.filename]
            files.append({
                "filename": info.filename,
                "category": cat,
                "role": role,
                "bytes": info.file_size,
                "description": desc,
                "source": "Synthetic (Vestland Kystgjensidig Forsikring catastrophe simulator, Seed 1047)",
                "pull_date": "2026-10-31",
                "license": "CC0-1.0 (generated in-house)",
            })
    payload = {
        "task": "ag_task10",
        "domain": "actuarial-science-insurance",
        "subdomain": "catastrophe-exposure-accumulation",
        "analysis_type": "opportunity-sizing-decision",
        "geography": "Norway (Vestland & More og Romsdal fjord coast)",
        "currency": "NOK",
        "as_of": "2026-10-31",
        "extract_date": "2026-10-31",
        "source": "Synthetic deterministic generator (ag_task10/generator/pack.py, Seed 1047)",
        "pull_date": "2026-10-31",
        "license": "CC0-1.0",
        "file_count": len(files),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
