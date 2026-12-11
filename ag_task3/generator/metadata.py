#!/usr/bin/env python3
"""Write ag_task3/metadata.json listing all 15 shipped files with factual, leak-free descriptions."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
OUT_PATH = os.path.join(TASK_DIR, "metadata.json")


def write_metadata(out_path: str | None = None) -> None:
    out_path = out_path or OUT_PATH
    meta = {
        "task_id": "ag_task3",
        "title": "IRVEP Portugal 2027 Winter-Spring Outbreak Surveillance Triage",
        "domain": "epidemiology-public-health",
        "subdomain": "disease-surveillance-outbreak-anomaly-detection",
        "analysis_type": "anomaly-detection",
        "organization": "Instituto Regional de Vigilancia Epidemiologica de Portugal (IRVEP)",
        "geography": "Portugal",
        "as_of_date": "2026-12-31",
        "source": "Synthetic regional public-health surveillance archive generated deterministically in-house",
        "pull_date": "2026-12-31",
        "license": "CC0-1.0",
        "files": [
            {
                "name": "IRVEP_Surveillance_Response_Standard_2027.pdf",
                "category": "document",
                "description": "Governing 2027 winter-spring surveillance response standard setting active roster scope, the 90 excess episodes per 100,000 resident-months Stage 2 activation line, the three additive component definitions, and required filing deliverables.",
            },
            {
                "name": "IRVEP_Surveillance_Systems_Guide_2026.pdf",
                "category": "document",
                "description": "Data warehouse operations guide covering the January 2025 ARS-to-IRVEP code transition, mixed date encoding, batch replay deduplication, clinic syndromic feeds, EHR platform cutover dates, and sentinel analyzer quality assurance records.",
            },
            {
                "name": "clinic_auxiliary_power_tests_2026.xlsx",
                "category": "spreadsheet",
                "description": "Monthly 2026 diesel backup generator load-bank test and maintenance availability log across six regional technical annexes.",
            },
            {
                "name": "clinic_weekly_syndromic_panel_2024_2026.csv",
                "category": "structured",
                "description": "Weekly sentinel clinic syndromic excess consultation rates per 100,000 resident-months across 144 clinics over 156 epidemiological weeks (2024 through 2026).",
            },
            {
                "name": "district_code_crosswalk.csv",
                "category": "structured",
                "description": "One-to-one mapping between pre-2025 Regional Health Authority codes (ARS-01 through ARS-06) and canonical IRVEP regional health district identifiers.",
            },
            {
                "name": "ehr_patient_encounter_history_2020_2026.csv",
                "category": "structured",
                "description": "Patient-level clinical encounter log (2020 through 2026) recording encounter dates, district codes, patient risk tiers, and syndrome groups.",
            },
            {
                "name": "ehr_platform_cutover_log_2026.csv",
                "category": "structured",
                "description": "Regional hospital electronic health record warehouse onboarding schedule listing each district's platform cutover date, month index, and enrolled sentinel catchment population.",
            },
            {
                "name": "environmental_outlook_2027.xlsx",
                "category": "spreadsheet",
                "description": "Regional 2027 winter-spring standardized environmental sentinel load outlooks by district, including approved active schedules and superseded preliminary 2026 drafts.",
            },
            {
                "name": "historical_surveillance_bulletin_2024_2026.xlsx",
                "category": "spreadsheet",
                "description": "Annual descriptive surveillance monitoring bulletin summarizing observed 2024-2026 syndromic means, total 2026 EHR patient counts, and mean sentinel readings by district.",
            },
            {
                "name": "hospital_canteen_procurement_2026.csv",
                "category": "structured",
                "description": "Regional hospital staff canteen food and dry-goods supplier invoice ledger for calendar year 2026 in euros.",
            },
            {
                "name": "interdistrict_referral_flow_matrix_2026.csv",
                "category": "structured",
                "description": "Directed inter-district commuter and tertiary hospital-referral flow weights pairing upstream origin districts with downstream destination districts.",
            },
            {
                "name": "irvep_cold_chain_fleet_audit_2026.pdf",
                "category": "document",
                "description": "Administrative logistics summary of regional refrigerated courier van workshop visits, odometer mileage, and fuel consumption through October 2026.",
            },
            {
                "name": "sentinel_exposure_surveillance_2024_2026.csv",
                "category": "structured",
                "description": "Routine 2024-2026 weekly environmental sentinel exposure readings and local excess incidence records across mobile field-portable and stationary regional-lab analyzers.",
            },
            {
                "name": "paired_assay_qc_panel_2025_2026.csv",
                "category": "structured",
                "description": "Blinded split-sample quality assurance archive recording paired duplicate aliquot readings and observed excess incidence across portable and laboratory analyzers.",
            },
            {
                "name": "surveillance_district_roster_2027.xlsx",
                "category": "spreadsheet",
                "description": "Approved 2027 regional health district surveillance roster listing active clinic counts, enrolled catchment populations, and the 90 excess episodes per 100,000 resident-months Stage 2 activation line.",
            },
        ],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path} ({len(meta['files'])} files).")


if __name__ == "__main__":
    write_metadata()
