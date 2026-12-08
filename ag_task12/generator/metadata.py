#!/usr/bin/env python3
"""Write ag_task12/metadata.json recording exact provenance, checksums, and neutral file roles."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "BSK_Credit_Recovery_Valuation_Policy_2027.pdf": (
        "governing_standard",
        "Credit Risk Standard BSK-CRV-2027 setting 2027 portfolio valuation scope, accounting recovery identity, 2.50 pp retain hurdle buffer, and workbook requirements.",
    ),
    "BSK_Collections_Operations_Charter_2026.pdf": (
        "governing_standard",
        "Operations Charter BSK-OPS-2026-11 setting regional collections center portfolio assignments (including RUNOFF-KEM in CC-ANTWERP) and Belgian public credit-guarantee partners.",
    ),
    "portfolio_bids_and_schedules_2027.xlsx": (
        "schedule_or_plan",
        "External debt-buyer offer schedule holding seven BINDING_2027 portfolio bids and three superseded DRAFT_2026 indicative rows.",
    ),
    "collections_budget_allocation_2026.xlsx": (
        "incumbent_figure_or_method",
        "Regional collections center mapping, monthly open account stock (2024-2026), Finance 2026 stock-allocated budget reconciliation, and 2027 planned servicing workload schedule.",
    ),
    "book_code_crosswalk.csv": (
        "reference_register",
        "Legacy Q1-2024 regional portfolio code crosswalk mapping BSK-R1 through BSK-R8 to canonical portfolio identifiers and cost centers.",
    ),
    "borrower_credit_master_2026.csv": (
        "reference_register",
        "Active distressed installment-credit account master as of 2026-12-31 across seven Belgian regional portfolios with origination, default, prior-transfer payment date, segment, and face balance.",
    ),
    "account_monthly_payment_tape_2024_2026.csv": (
        "primary_record",
        "Monthly account-level borrower payment tape from January 2024 through December 2026 with face balance, cash received, and core ledger status.",
    ),
    "monthly_book_cash_collections_2023_2026.csv": (
        "incumbent_figure_or_method",
        "Monthly portfolio-level cash collection summary from January 2023 through December 2026 reconciling to deduplicated payment tape receipts.",
    ),
    "gl_collections_expense_2024_2026.csv": (
        "second_grain_source",
        "Monthly shared regional cost-center general ledger direct servicing and legal handling expense from January 2024 through December 2026.",
    ),
    "workflow_event_log_2024_2026.csv": (
        "event_timeline",
        "Chronological case-workflow event log across eight serviced portfolios from January 2024 through December 2026 recording statement postings, legal notices, promise follow-ups, case reviews, and handler assignments.",
    ),
    "loan_guarantee_register_2026.csv": (
        "reference_register",
        "Year-end 2026 credit-guarantee register recording cached guarantee status, public guarantee agency, last certificate refresh date, cover cap, and scheduled 2027 claim filing date.",
    ),
    "facility_review_refresh_log_2024_2026.csv": (
        "event_timeline",
        "Periodic credit-guarantee compliance review log from 2024 through 2026 recording previous certificate refresh date, review date, and status before and after review.",
    ),
    "guarantee_claims_settled_2024_2026.csv": (
        "second_grain_source",
        "Formal credit-guarantee claim submissions and settlements from 2024 through 2026 recording certificate refresh date at filing, filing date, claimed cap, status, and settled payout.",
    ),
    "retail_branch_atm_uptime_2026.csv": (
        "unused_distractor",
        "2026 Belgian retail branch ATM uptime, cassette refill count, and cash dispensed log (non-collections retail operations).",
    ),
    "mortgage_escrow_tax_disbursements_2026.xlsx": (
        "unused_distractor",
        "2026 quarterly property-tax and insurance escrow disbursements for performing Belgian residential mortgages.",
    ),
    "BSK_Branch_Cash_Vault_Audit_2026.pdf": (
        "unused_distractor",
        "2026 retail branch physical cash-vault count audit summary across eighteen Belgian retail branches.",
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
            "source": "Synthetic deterministic simulation (ag_task12 v3 generator, seed 1273)",
            "pull_date": "2026-12-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task12",
        "architecture": "v3",
        "organization": "Brabant-Schelde Kredietbank NV",
        "country": "Belgium",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "file_count": len(files),
        "usable_file_count": sum(1 for f in files if f["role"] != "unused_distractor"),
        "distractor_count": sum(1 for f in files if f["role"] == "unused_distractor"),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
