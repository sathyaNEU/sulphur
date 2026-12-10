#!/usr/bin/env python3
"""Write ag_task12/metadata.json recording exact provenance, pull dates, licenses, and neutral file roles."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "Waitemata_Capital_Allocation_Policy_2027.pdf": (
        "governing_standard",
        "Board capital-allocation standard WMB-CAP-2027 governing the indivisible NZD 120.0M 2027 regional SME expansion decision, NZ IFRS 9 return identity, and reporting horizon.",
    ),
    "Waitemata_SME_Facility_Operations_Guide_2026.pdf": (
        "governing_standard",
        "Operations guide WMB-OPS-2026 documenting pre-2024 WMB-R1..R6 desk migration, risk-tier pricing schedule, commercial bureau monitoring, ancillary facilities, and recovery statuses.",
    ),
    "crown_buyout_winddown_notice_2026.pdf": (
        "governing_standard",
        "Operational bulletin WMB-GOV-2026-19 confirming permanent termination of the 2020-2026 Crown SME Co-Guarantee Buyout programme effective 1 January 2027.",
    ),
    "expansion_proposals_2027.xlsx": (
        "schedule_or_plan",
        "2027 regional SME expansion proposal schedule holding six BINDING_2027 regional proposals, two superseded DRAFT_2026 entries, and the published risk-tier pricing table.",
    ),
    "historical_book_credit_summary_2020_2026.xlsx": (
        "incumbent_figure_or_method",
        "Financial Control 2020-2026 regional SME operating summary reconciling matured 2021-2025 offer counts, taker default rates, primary and combined exposure ratios, and EAD-weighted settled recovery averages.",
    ),
    "regional_book_crosswalk.csv": (
        "reference_register",
        "Core-banking migration crosswalk mapping pre-2024 legacy regional book identifiers WMB-R1 through WMB-R6 to canonical regional book codes.",
    ),
    "rbnz_sector_wholesale_benchmarks_2021_2026.csv": (
        "second_grain_source",
        "Monthly RBNZ OCR base rates, regional sector funding margins, and combined wholesale SME funding benchmarks across six New Zealand lending books from January 2021 through December 2026.",
    ),
    "sme_credit_offer_outcomes_2021_2025.csv": (
        "primary_record",
        "Matured SME revolving offer register from January 2021 through December 2025 recording bureau scores, debt-to-EBITDA leverage, quoted interest rates, acceptance statuses, and matured 12-month commercial bureau outcomes.",
    ),
    "target_cohort_applicants_2027.csv": (
        "reference_register",
        "Pre-qualified 2027 regional SME expansion applicant roster across six New Zealand lending books carrying bureau scores and debt-to-EBITDA leverage.",
    ),
    "primary_overdraft_drawdowns_2022_2026.csv": (
        "primary_record",
        "Historical defaulted SME primary revolving overdraft ledger from 2022 through 2026 recording primary committed limits, 12-month prior utilization, and primary balances drawn at default.",
    ),
    "linked_subfacility_drawdowns_2022_2026.csv": (
        "second_grain_source",
        "Historical linked SME trade-finance and commercial purchasing-card sub-facility ledger matched on obligor_id recording sub-facility limits and default-date balances drawn.",
    ),
    "target_cohort_facility_profile_2027.csv": (
        "reference_register",
        "Target 2027 SME revolving facility profile roster across six regional books recording primary revolving limits, 12-month baseline utilization, and linked sub-facility limits.",
    ),
    "sme_workout_resolutions_2020_2026.csv": (
        "event_timeline",
        "Defaulted SME workout resolution register from January 2020 through December 2026 recording default dates, resolution dates, resolution statuses, exposure at default, and realized economic LGD.",
    ),
    "retail_term_deposit_rollovers_2026.csv": (
        "unused_distractor",
        "2026 New Zealand retail branch term-deposit monthly maturity and rollover volume log across six retail deposit tiers.",
    ),
    "branch_atm_cash_replenishments_2026.xlsx": (
        "unused_distractor",
        "2026 quarterly New Zealand retail branch ATM armoured-carrier cassette loads and terminal availability summary.",
    ),
    "Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf": (
        "unused_distractor",
        "2026 retail residential home-loan council-rates and dwelling-insurance escrow internal audit review.",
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
            "source": "Synthetic deterministic simulation (ag_task12 v4 generator, seed 4127, no external data)",
            "pull_date": "2026-12-31",
            "license": "Proprietary fictional organisation (CC0-1.0 synthetic)",
            "description": desc,
        })
    payload = {
        "task": "ag_task12",
        "architecture": "v4",
        "organization": "Waitemata Mutual Bank Ltd",
        "country": "New Zealand",
        "currency": "NZD",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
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
