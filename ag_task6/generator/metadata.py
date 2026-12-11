#!/usr/bin/env python3
"""Write ag_task6/metadata.json recording provenance, pull dates, licenses, and neutral file descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "TREB_Regional_Renewal_Policy_2027.pdf": (
        "governing_standard",
        "Governance policy TREB-POL-2027 establishing the 2027 NOK 44 million full-renewal and NOK 28 million transition-support value-added thresholds, accounting definitions, and exclusions.",
    ),
    "TREB_Program_Data_Operations_Guide_2026.pdf": (
        "governing_standard",
        "Operations guide TREB-OPS-2026 documenting legacy cluster code migration, date formats, extract replays, the SME modernization grant lottery, the stabilization credit panel, and the export voucher establishment archive.",
    ),
    "cluster_renewal_proposals_2027.xlsx": (
        "schedule_or_plan",
        "2027 regional cluster renewal schedule listing active proposals, policy thresholds, scheduled 2027 participation counts, local market shares, and superseded 2026 preliminary drafts.",
    ),
    "cluster_code_crosswalk.csv": (
        "reference_register",
        "Mapping table connecting pre-2025 legacy county district codes (TRD-C1 through TRD-C6) to canonical Trondelag enterprise cluster codes.",
    ),
    "historical_cluster_program_summary_2024_2026.xlsx": (
        "incumbent_figure_or_method",
        "Descriptive 2024-2026 program monitoring summary reporting observed grant award gaps, post-enrollment quarterly changes, and monthly VAT value-added shifts across clusters.",
    ),
    "sme_modernization_grant_panel_2023_2026.csv": (
        "primary_record",
        "Annual SME modernization grant archive from 2023 through 2026 across 6,000 firms recording firm-size tiers, firm age, FTE employment, lottery award status, and annual value-added.",
    ),
    "cluster_firm_register_2027.xlsx": (
        "schedule_or_plan",
        "2027 eligible firm-size tier counts per regional cluster for the SME modernization grant program alongside superseded 2026 preliminary drafts.",
    ),
    "stabilization_credit_quarterly_panel_2024_2026.csv": (
        "primary_record",
        "Quarterly firm operating value-added panel from 2024-Q1 through 2026-Q2 across 10,000 enterprises recording capital intensity, eligibility dip scores, program enrollment status, and quarterly value-added.",
    ),
    "stabilization_eligibility_2027.xlsx": (
        "schedule_or_plan",
        "2027 regional stabilization credit eligible applicant schedule listing applicant identifiers, clusters, municipalities, industry divisions, and capital intensity indices.",
    ),
    "export_voucher_establishment_sales_2023_2026.csv": (
        "second_grain_source",
        "Monthly VAT value-added archive from January 2023 through December 2026 across 360 regional establishments.",
    ),
    "catchment_market_structure_2026.csv": (
        "reference_register",
        "Establishment register specifying municipality, catchment role, paired local establishment references, and local market revenue shares.",
    ),
    "voucher_rollout_schedule_2025_2026.csv": (
        "test_or_trial_register",
        "Rollout log recording 2025-2026 staggered export-marketing voucher activation dates for participating establishments.",
    ),
    "trondheim_office_facilities_report_2026.pdf": (
        "unused_distractor",
        "January through October 2026 year-to-date secretariat office utilization, district heating, electricity usage, staff commuting, and minor works summary.",
    ),
    "nordic_trade_fair_travel_expenses_2026.csv": (
        "unused_distractor",
        "Monthly 2026 delegation airfare, exhibition booth rental, and hotel per-diem ledger across Nordic and European trade fairs.",
    ),
    "regional_broadband_tower_uptime_2026.xlsx": (
        "unused_distractor",
        "Monthly 2026 regional broadband relay tower uptime percentages, outage minutes, and maintenance spend across eight coverage zones.",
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
            "source": "Deterministic operational simulation (ag_task6 v2 generator, seed 6021, no external downloads)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic regional board archive)",
            "description": desc,
        })
    payload = {
        "task": "ag_task6",
        "architecture": "v2",
        "organization": "Trondelag Regional Enterprise Board",
        "country": "Norway",
        "currency": "NOK",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "stated_inputs": {
            "full_renewal_threshold_nok_m": 44.0,
            "transition_threshold_nok_m": 28.0,
            "valuation_as_of_date": "2026-12-31",
            "operating_year": 2027,
        },
        "field_terms": [
            "regional enterprise cluster",
            "modernization grant",
            "stabilization credit",
            "export voucher",
            "annual regional value-added",
            "local trade catchment",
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
