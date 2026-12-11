#!/usr/bin/env python3
"""Write ag_task8/metadata.json listing all 15 shipped files with factual, leak-free descriptions."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
OUT_PATH = os.path.join(TASK_DIR, "metadata.json")


def write_metadata(out_path: str | None = None) -> None:
    out_path = out_path or OUT_PATH
    meta = {
        "task_id": "ag_task8",
        "title": "DRPDN Denmark 2027 Chronic Therapy Non-Persistence Intervention Review",
        "domain": "pharmacology-pharmacoepidemiology-safety",
        "subdomain": "medication-adherence-persistence",
        "analysis_type": "descriptive-distribution",
        "organization": "Danish Regional Pharmacovigilance and Dispensing Network (DRPDN)",
        "geography": "Denmark",
        "as_of_date": "2026-12-31",
        "source": "Synthetic regional pharmacovigilance and dispensing archive generated deterministically in-house",
        "pull_date": "2026-12-31",
        "license": "CC0-1.0",
        "files": [
            {
                "name": "DRPDN_Adherence_Intervention_Standard_2027.pdf",
                "category": "document",
                "description": "Governing 2027 national adherence intervention standard defining active regional scope, the inclusive 160.0 discontinuations per 1,000 patient-years line, the three additive channel definitions, and required filing deliverables.",
            },
            {
                "name": "DRPDN_Dispensing_Registry_Manual_2026.pdf",
                "category": "document",
                "description": "National dispensing registry operations manual documenting regional identifier mapping, recording conventions, clinical team structure, and dispensing archive schemas.",
            },
            {
                "name": "annual_persistence_bulletin_2024_2026.xlsx",
                "category": "spreadsheet",
                "description": "Descriptive annual registry activity summary listing participating pharmacies, average enrolled chronic patients across 2024-2026, total 2026 chronic prescriptions filled, and logged outreach callbacks by region.",
            },
            {
                "name": "clinical_outreach_activity_log_2026.csv",
                "category": "structured",
                "description": "Weekly 2026 clinical pharmacist outreach team desk log recording overdue refill callbacks and resolved lapse cases by regional team.",
            },
            {
                "name": "cohort_cycle_mix_plan_2027.xlsx",
                "category": "spreadsheet",
                "description": "Projected 2027 regional cohort patient-year shares across consecutive titrated refill cycles 1 through 6, covering approved active plans and superseded preliminary 2026 drafts.",
            },
            {
                "name": "drpdn_depot_courier_audit_2026.pdf",
                "category": "document",
                "description": "Administrative logistics inspection summary of regional pharmacy parcel courier vans covering mileage, workshop visits, and fuel economy through October 2026.",
            },
            {
                "name": "formulary_renewal_discontinuations_2024_2026.csv",
                "category": "structured",
                "description": "Patient-level 2024-2026 formulary discontinuation registry logging observation date, annual prescription renewal anniversary month, patient-years of exposure, and formulary discontinuation counts.",
            },
            {
                "name": "formulary_transition_schedule_2027.xlsx",
                "category": "spreadsheet",
                "description": "Regional branded-to-biosimilar multi-dose pen transition effective dates across Denmark, including approved 2027 schedules and superseded 2026 working drafts.",
            },
            {
                "name": "monthly_outreach_lapsing_panel_2024_2026.csv",
                "category": "structured",
                "description": "Monthly 2024-2026 regional chronic panel extract recording enrolled patients in thousands, assigned clinical pharmacist outreach teams, monthly patient-year exposure, and routine therapy lapses.",
            },
            {
                "name": "outreach_staffing_plan_2027.xlsx",
                "category": "spreadsheet",
                "description": "Approved 2027 regional enrolled chronic panel projections and assigned clinical pharmacist outreach team allocations alongside superseded 2026 preliminary drafts.",
            },
            {
                "name": "pharmacy_packaging_supplies_2026.csv",
                "category": "structured",
                "description": "Calendar year 2026 regional pharmacy depot purchasing ledger for cartons, thermal labels, blister sleeves, and insulated pouches in Danish kroner.",
            },
            {
                "name": "region_code_crosswalk.csv",
                "category": "structured",
                "description": "One-to-one crosswalk mapping pre-2025 legacy Danish dispensing board codes (DK-R1 through DK-R6) to canonical DRPDN regional network identifiers.",
            },
            {
                "name": "regional_pharmacy_roster_2027.xlsx",
                "category": "spreadsheet",
                "description": "Approved 2027 regional pharmacy network roster listing active community pharmacy counts and the 160.0 discontinuations per 1,000 patient-years intervention line alongside superseded 2026 drafts.",
            },
            {
                "name": "titration_cycle_adverse_events_2024_2026.csv",
                "category": "structured",
                "description": "Patient-level 2024-2026 titration adverse-event registry recording consecutive refill cycle number (1 through 6), patient-years of exposure, and confirmed adverse therapy discontinuations.",
            },
            {
                "name": "warehouse_hvac_energy_2026.xlsx",
                "category": "spreadsheet",
                "description": "Monthly 2026 regional depot HVAC electricity consumption, unit tariffs, and inspection status across six administrative storage facilities.",
            },
        ],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path} ({len(meta['files'])} files).")


if __name__ == "__main__":
    write_metadata()
