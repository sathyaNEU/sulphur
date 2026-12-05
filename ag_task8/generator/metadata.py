#!/usr/bin/env python3
"""Generate ag_task8/metadata.json recording provenance, license, setting clock (as_of), and inventory."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")


def generate_metadata():
    files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    payload = {
        "task": "ag_task8",
        "domain": "pharmacology-pharmacoepidemiology-safety",
        "subdomain": "medication-adherence-persistence",
        "objective": "descriptive-distribution",
        "organisation": "Chesapeake Specialty Pharmacy Network (Maryland, USA)",
        "currency": "USD",
        "as_of": "2027-01-21",
        "as_of_date": "2027-01-21",
        "source": "Synthetic in-house deterministic Maryland specialty pharmacy pharmacoepidemiology simulator (ag_task8/generator/core.py & pack.py, Seed 8087)",
        "pull_date": "2027-01-21",
        "license": "CC0-1.0 (in-house synthetic)",
        "file_count": len(files),
        "usable_files": [
            "pharmacy_dispense_claims_2025_2026.csv",
            "ehr_prescribing_titrations_2026.csv",
            "inpatient_ed_admissions_2026.csv",
            "post_gap_outreach_register_2026.csv",
            "hub_code_crosswalk.csv",
            "autorefill_rts_log_2026.json",
            "drug_trough_lab_panels_2026.tsv",
            "ndc_dosing_payer_schedule.xlsx",
            "chesapeake_2027_star_rating_circular.pdf",
            "specialty_dispensing_systems_note.pdf",
        ],
        "distractor_files": [
            "otc_front_store_sales_2026.csv",
            "delivery_courier_mileage_2026.xlsx",
            "clinic_waiting_room_survey_2026.pdf",
        ],
        "deliverables": [
            "chesapeake_persistence_funnel_2027.csv",
            "chesapeake_adherence_briefing_2027.pptx",
            "chesapeake_adherence_reconciliation_2027.xlsx",
        ],
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    generate_metadata()
