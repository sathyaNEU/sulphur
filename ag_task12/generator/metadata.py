#!/usr/bin/env python3
"""Write ag_task12/metadata.json recording provenance, pull dates, licenses, and neutral file descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "Valois_2027_Mandate_Conversion_Charter.pdf": (
        "governing_standard",
        "Corporate governance charter VCR-MC-2027 specifying the 2027 regional SME workout mandate conversion rules, annual net surplus threshold, onboarding capacity limit, and accounting definitions.",
    ),
    "Valois_Collections_Operations_Manual_2026.pdf": (
        "governing_standard",
        "Operational servicing manual VCR-OPS-2026 describing regional commercial jurisdictions, legacy branch code migration, extract hygiene, committee docket outcomes, installment tenors, and tribunal billing tracks.",
    ),
    "mandate_conversion_schedule_2027.xlsx": (
        "schedule_or_plan",
        "Regional SME mandate schedule listing binding 2027 contract volumes and contracted external-DCA yield benchmarks, superseded 2026 drafts, and the legacy-to-canonical regional branch crosswalk.",
    ),
    "sme_workout_outcomes_2021_2026.csv": (
        "primary_record",
        "Defaulted SME commercial workout ledger from January 2021 through December 2026 recording default dates, settlement dates, statuses, defaulted principal, cumulative recoveries, borrower scores, collateral ratios, sectors, and workout tracks.",
    ),
    "restructuring_committee_dockets_2021_2026.csv": (
        "event_timeline",
        "Regional consensual restructuring committee register recording application dates, committee review dates, approved tenors, and docket decision outcomes across 2021 through 2026.",
    ),
    "active_arrangement_payments_2024_2026.csv": (
        "primary_record",
        "Monthly installment payment extract from January 2024 through December 2026 for SME payment plans active on 31 December 2026, recording scheduled monthly installments, collected cash, borrower tiers, and sectors.",
    ),
    "arrangement_origination_register_2021_2026.csv": (
        "reference_register",
        "Permanent historical SME installment arrangement origination register from 2021 through 2026 recording origination dates, contractual tenors, initial balances, monthly installments, borrower tiers, and sectors.",
    ),
    "judicial_enforcement_costs_2021_2026.csv": (
        "primary_record",
        "Historical French commercial tribunal judicial enforcement ledger from 2021 through 2026 recording filing dates, resolution dates, case statuses, defaulted principal, statutory enforcement tracks, collateral status, and billed legal disbursements.",
    ),
    "regional_court_registry_log_2021_2026.csv": (
        "event_timeline",
        "Administrative commercial tribunal registry log covering clerk recesses, e-filing portal maintenance, counter hours, bailiff rotations, and published regional procedural circulars from 2021 through 2026.",
    ),
    "target_2027_enforcement_roster.csv": (
        "reference_register",
        "Projected 2027 regional SME judicial enforcement caseload listing case identifiers, jurisdictions, defaulted principal, statutory enforcement tracks, collateral status, and industry sectors.",
    ),
    "france_banque_sme_insolvency_index_2019_2026.csv": (
        "unused_distractor",
        "Monthly national French SME insolvency filing counts, 3-month Euribor rates, corporate credit spreads, and manufacturing PMI readings from 2019 through 2026.",
    ),
    "external_dca_call_center_sla_2024_2026.csv": (
        "unused_distractor",
        "Monthly regional external call-center outbound dialer attempts, right-party contact rates, average handle times, and call abandonment telemetry from 2024 through 2026.",
    ),
    "paris_headquarters_it_licensing_budget_2027.xlsx": (
        "unused_distractor",
        "FY 2027 Paris corporate headquarters enterprise software licensing, cloud hosting, office lease, facilities, and corporate insurance overhead schedule.",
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
            "source": "Deterministic operational simulation (ag_task12 v5 generator, seed 5127, no external downloads)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic corporate archive)",
            "description": desc,
        })
    payload = {
        "task": "ag_task12",
        "architecture": "v5",
        "organization": "Valois Credit Recouvrement SAS",
        "country": "France",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "stated_inputs": {
            "annual_net_surplus_hurdle_eur_m": 1.80,
            "onboarding_capacity_cap_regions": 3,
            "valuation_as_of_date": "2026-12-31",
            "operating_year": 2027,
        },
        "field_terms": [
            "consensual restructuring",
            "external DCA",
            "installment payment plan",
            "Tribunal de Commerce",
            "commissaires de justice",
            "mandate conversion surplus",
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
