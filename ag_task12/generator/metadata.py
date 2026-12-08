#!/usr/bin/env python3
"""Write ag_task12/metadata.json recording exact provenance, checksums, and neutral schema descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "SKO_Recovery_Valuation_Standard_2027.pdf": ("policy_standard", "Savo-Karjala Osuusluotto Credit Risk Valuation Standard SKO-2027-03 governing 2027 24-month net discounted cash recovery accounting definitions and workout channel hurdles."),
    "Core_Banking_Migration_Note_2024.pdf": ("systems_note", "Enterprise Data & Core Systems cutover note IT-2024-06 documenting pre-2024 legacy pool and court identifiers, date formats, and archive extracts."),
    "regional_credit_pool_master.xlsx": ("reference_register", "Regional credit pool master workbook holding active 2027 and draft 2026 pool registers, legacy code crosswalk, and 2021 Ministry of Justice baseline court census."),
    "delinquent_account_ledger_2022_2026.csv": ("primary_ledger", "Semi-annual 2022-2026 delinquent loan snapshots and active distressed accounts as of 2026-10-31 with parcel, wage, employer, and EAD attributes."),
    "kiinteistorekisteri_mortgage_deeds_2021_2026.csv": ("collateral_registry", "Finnish Land Registry bearer mortgage deed filings by parcel with priority ranks, face amounts, registration dates, and parcel appraisals."),
    "settlement_bundle_ledger_2022_2026.csv": ("settlement_archive", "Closed distressed workout package cash receipts and total EAD recorded across 2022 to 2026."),
    "closed_bundle_loan_schedule_2022_2026.csv": ("settlement_schedule", "Constituent closed loan records mapped to workout packages, pledged parcels, asset classes, deed ranks, and EAD."),
    "employer_garnishment_batches_2024_2026.csv": ("remittance_archive", "National Enforcement Authority payroll-deduction cash transfers received by business identifier from 2024 through October 2026."),
    "ulosotto_creditor_docket_2024_2026.csv": ("creditor_docket", "Quarterly National Enforcement Authority debtor claim extracts listing cooperative claims, competing ordinary claims, and statutory priority orders."),
    "district_court_monthly_dockets_2022_2026.csv": ("judicial_docket", "Regional district-court civil enforcement filings, finalized foreclosure sales, and month-end pending caseloads from 2022 through October 2026."),
    "court_statutory_fee_ledger_2022_2026.tsv": ("judicial_fees", "Periodic district-court statutory tariff fee invoices by court office, billing date, and tariff fee category from 2022 through October 2026."),
    "branch_atm_cash_servicing_2026.csv": ("distractor", "2026 branch ATM cash replenishment and armoured-courier service log across cooperative branches."),
    "member_shareholder_meetings_2026.csv": ("distractor", "2026 regional cooperative member-assembly attendance and venue expense records."),
    "headquarters_it_licenses_2026.json": ("distractor", "2026 Kuopio headquarters workplace software and managed-print license schedule."),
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
            "source": "Synthetic deterministic simulation (ag_task12 v2 generator, seed 1239)",
            "pull_date": "2026-10-31",
            "license": "Synthetic benchmark data (CC0-1.0)",
            "description": desc,
        })
    payload = {
        "task": "ag_task12",
        "architecture": "v2",
        "organization": "Savo-Karjala Osuusluotto",
        "country": "Finland",
        "currency": "EUR",
        "as_of": "2026-10-31",
        "reporting_cutoff": "2026-10-31",
        "file_count": len(files),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
