#!/usr/bin/env python3
"""Write ag_task2/metadata.json recording provenance, pull dates, licenses, and neutral file descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "FMSRO_Register_Equalization_Standard_2027.pdf": (
        "governing_standard",
        "Statutory standard FMSRO-REG-2027 setting out the EUR 300 million 2027 Municipal Register Equalization Fund formula, inclusive 120 thousand and 85 thousand FTE grant tier cutoffs, three-block accounting definitions, and exclusions.",
    ),
    "FMSRO_Administrative_Register_Guide_2026.pdf": (
        "governing_standard",
        "Operations guide FMSRO-OPS-2026 documenting pre-2025 legacy district codes, mixed date formats, extract replays, the corporate payroll and workplace directory, the rotating-panel micro-enterprise survey, and the Treasury and e-HR public employment extracts.",
    ),
    "equalization_district_plan_2027.xlsx": (
        "schedule_or_plan",
        "2027 regional district equalization schedule listing approved districts, fund totals, statutory grant tier cutoffs, and superseded 2026 draft records.",
    ),
    "district_code_crosswalk.csv": (
        "reference_register",
        "Crosswalk linking pre-2025 legacy statistical area identifiers (FI-D1 through FI-D6) to canonical Finnish regional district codes.",
    ),
    "historical_register_monitoring_summary_2024_2026.xlsx": (
        "incumbent_figure_or_method",
        "Published 2024-2026 register monitoring table summarizing filed corporate payroll FTEs, observed micro-enterprise survey rates, and onboarded e-HR core FTE counts by regional district.",
    ),
    "incomes_register_payroll_2024_2026.csv": (
        "primary_record",
        "Annual corporate Incomes Register payroll filings from 2024 through 2026 across 2,650 employers recording industry sector, payroll filing channel, filing district, and annual active FTEs.",
    ),
    "workplace_establishment_directory_2024_2026.csv": (
        "reference_register",
        "National workplace establishment directory listing premises by employer, district, site role, active or closed operational status, and floor area in square metres.",
    ),
    "site_workforce_reconciliation_2025_2026.csv": (
        "test_or_trial_register",
        "2025-2026 stratified field workplace reconciliation archive reporting audited 2026 physical-workplace FTE counts by establishment for sampled multi-site employers.",
    ),
    "micro_labour_panel_survey_2024_2026.csv": (
        "primary_record",
        "Quarterly rotating-panel enumeration-area household micro-enterprise survey from 2024-Q1 through 2026-Q4 recording geographic stratum, collection mode, rotation wave, households interviewed, and active micro-enterprise FTE counts.",
    ),
    "household_frame_2027.xlsx": (
        "schedule_or_plan",
        "Approved 2027 working-age household population frame in thousands by regional district and urbanicity stratum alongside superseded 2026 draft figures.",
    ),
    "municipal_treasury_headcount_totals_2024_2026.csv": (
        "second_grain_source",
        "Complete quarterly Municipal Treasury public-sector headcount frame from 2024 through 2026 across all six regional districts and four institutional groups.",
    ),
    "public_hr_detailed_subregister_2024_2026.csv": (
        "primary_record",
        "Agency-level quarterly public e-HR detailed employment sub-register from 2024 through 2026 breaking onboarded agency FTEs into core statutory, fixed-term project, and external contractor components.",
    ),
    "finnish_public_library_circulation_2026.pdf": (
        "unused_distractor",
        "January through October 2026 year-to-date municipal public library physical loan, digital e-book checkout, mobile bookmobile, and reading-room summary.",
    ),
    "municipal_winter_road_salt_tonnage_2026.csv": (
        "unused_distractor",
        "Monthly 2026 winter and shoulder-season highway depot road salt tonnage, brine volume, and snowplow kilometres across eight Finnish road maintenance depots.",
    ),
    "archipelago_commuter_ferry_fuel_2026.xlsx": (
        "unused_distractor",
        "Monthly 2026 scheduled crossings, passenger counts, marine diesel fuel consumption, and fuel spend across six Finnish archipelago and inland commuter ferry lines.",
    ),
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
            "source": "Deterministic operational simulation (ag_task2 v2 generator, seed 2021, no external downloads)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic official statistics archive)",
            "description": desc,
        })
    payload = {
        "task": "ag_task2",
        "architecture": "v2",
        "organization": "Finnish Municipal Statistics and Register Office",
        "country": "Finland",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "stated_inputs": {
            "equalization_fund_eur_m": 300.0,
            "tier1_expansion_cutoff_k_fte": 120.0,
            "tier2_standard_cutoff_k_fte": 85.0,
            "valuation_as_of_date": "2026-12-31",
            "equalization_year": 2027,
        },
        "field_terms": [
            "regional statistical district",
            "equalization fund",
            "physical workplace employment",
            "rotating-panel enumeration survey",
            "municipal treasury headcount frame",
            "core-statutory public employment",
        ],
        "file_count": len(files),
        "usable_file_count": sum(1 for f in files if f["role"] != "unused_distractor"),
        "distractor_count": sum(1 for f in files if f["role"] == "unused_distractor"),
        "distractor_files": sorted(k for k, (r, _) in DESCS.items() if r == "unused_distractor"),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
