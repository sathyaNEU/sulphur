#!/usr/bin/env python3
"""Generate ag_task7/metadata.json recording provenance, license, and file inventory."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")


def generate_metadata():
    files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    payload = {
        "task": "ag_task7",
        "domain": "healthcare-delivery-health-economics",
        "subdomain": "provider-quality-risk-adjustment",
        "objective": "comparative-explanation",
        "organisation": "Pacific Cascade Health Authority (British Columbia, Canada)",
        "currency": "CAD",
        "as_of": "2027-01-20",
        "as_of_date": "2027-01-20",
        "source": "Synthetic in-house deterministic hospital cost-accounting simulator (ag_task7/generator/core.py & pack.py, Seed 7077)",
        "pull_date": "2026-12-05",
        "license": "CC0-1.0 (in-house synthetic)",
        "file_count": len(files),
        "usable_files": [
            "inpatient_episode_abstracts_2026.csv",
            "shared_diagnostic_orders_2026.csv",
            "interhospital_transfer_chains_2026.csv",
            "regional_diagnostic_hub_gl_2026.csv",
            "travelling_auditor_chart_reviews_2026.tsv",
            "hospital_code_crosswalk.csv",
            "auditor_panel_roster_2026.csv",
            "pcha_2027_hospital_gl_and_capacity.xlsx",
            "pcha_2027_benchmarking_circular.pdf",
            "regional_clinical_systems_note.pdf",
        ],
        "distractor_files": [
            "hospital_parking_passes_2026.csv",
            "cafeteria_food_service_2026.xlsx",
            "volunteer_auxiliary_report_2026.pdf",
        ],
        "deliverables": [
            "pcha_hospital_benchmarking_model_2027.xlsx",
        ],
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    generate_metadata()
