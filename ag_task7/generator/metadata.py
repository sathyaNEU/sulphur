#!/usr/bin/env python3
"""Write ag_task7/metadata.json with clean neutral descriptions and zero stump/method leakage."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def write_metadata() -> None:
    meta = {
        "task_id": "ag_task7",
        "title": "Helvetic Mutual Hospital Quality Consortium 2027 Surgical Episode Cost Remediation Benchmark",
        "organization": "Helvetic Mutual Hospital Quality Consortium (HMHQC)",
        "geography": "Switzerland",
        "currency": "CHF",
        "as_of_date": "2026-12-31",
        "source": "Synthetic (in-house simulation of Swiss cantonal hospital quality and episode cost records)",
        "pull_date": "2026-12-31",
        "license": "CC0-1.0 (synthetic)",
        "files": [
            {
                "name": "HMHQC_Quality_Cost_Standard_2027.pdf",
                "category": "document",
                "format": "pdf",
                "description": "Governing consortium contracting standard defining episode cost components, active scope, and the CHF 30,500 remediation threshold.",
            },
            {
                "name": "HMHQC_Clinical_Operations_Manual_2026.pdf",
                "category": "document",
                "format": "pdf",
                "description": "Operational reference guide documenting member hospital networks, feed conventions, transfer workflows, intake channels, and ward systems.",
            },
            {
                "name": "hmhqc_campus_parking_review_2026.pdf",
                "category": "document",
                "format": "pdf",
                "description": "Administrative campus transport summary of hospital parking deck occupancy and staff shuttle operations through October 2026.",
            },
            {
                "name": "hospital_network_roster_2027.xlsx",
                "category": "spreadsheet",
                "format": "xlsx",
                "description": "2027 contracting roster of cantonal hospital networks, surgical bed capacity, episode denominators, and schedule status.",
            },
            {
                "name": "procedure_reference_weights_2027.xlsx",
                "category": "spreadsheet",
                "format": "xlsx",
                "description": "Consortium reference procedure weights and 2027 contracting benchmark parameters.",
            },
            {
                "name": "consortium_cost_bulletin_2024_2026.xlsx",
                "category": "spreadsheet",
                "format": "xlsx",
                "description": "Annual 2024 to 2026 cantonal hospital activity and patient volume summary across active member networks.",
            },
            {
                "name": "canteen_refrigeration_checks_2026.xlsx",
                "category": "spreadsheet",
                "format": "xlsx",
                "description": "Monthly hospital kitchen cold-room temperature and hygiene compliance logs for 2026.",
            },
            {
                "name": "hospital_code_crosswalk.csv",
                "category": "structured",
                "format": "csv",
                "description": "Identifier mapping table linking legacy cantonal registry codes to canonical hospital network identifiers.",
            },
            {
                "name": "transfer_agreements_register_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "Register of inter-cantonal hospital step-down and reciprocal transfer agreements.",
            },
            {
                "name": "bundled_complication_ledger_2025_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "Settled 2025 to 2026 post-operative bundled complication episode records with staging, discharge, procedure, and CHF spend fields.",
            },
            {
                "name": "surgical_acuity_cost_panel_2024_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "2024 to 2026 inpatient surgical case panel recording hospital, intake channel, clinical acuity score, and episode cost in CHF.",
            },
            {
                "name": "paired_acuity_workups_2025_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "2025 to 2026 dual-assessment clinical workup panel logging paired intake acuity scores and realized surgical episode costs.",
            },
            {
                "name": "daily_ward_telemetry_2024_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "Daily operational load index series across surgical theatre, pharmacy dispensing, and rehabilitation discharge units for 2024 to 2026.",
            },
            {
                "name": "ward_overrun_incidents_2024_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "2024 to 2026 inpatient length-of-stay overrun incident log with discharge date, CHF overrun spend, and signoff ward.",
            },
            {
                "name": "hospital_laundry_linen_log_2026.csv",
                "category": "structured",
                "format": "csv",
                "description": "Monthly hospital linen tonnage, laundry expenditure, and sterile turnaround records for 2026.",
            },
        ],
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path} ({len(meta['files'])} files).")


if __name__ == "__main__":
    write_metadata()
