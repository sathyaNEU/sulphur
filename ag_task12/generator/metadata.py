#!/usr/bin/env python3
"""Generate ag_task12/metadata.json recording provenance, format, license, and description for all 13 target files."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")


def write_metadata():
    files = [
        ("SKO_Recovery_Valuation_Standard_2027.pdf", "pdf", "usable", "Savo-Karjala Osuusluotto Credit Risk Standard SKO-2027-03 defining 24-month discounted recovery accounting, channel hurdles, and deliverable schemas."),
        ("Core_Banking_Migration_Note_2024.pdf", "pdf", "usable", "Systems Note IT-2024-06 documenting the 2024 identifier cutover across regional credit accounts, collateral, registry, and judicial feeds."),
        ("regional_credit_pool_master.xlsx", "xlsx", "usable", "Master regional credit pool register, identifier crosswalk, and Finnish district court directory."),
        ("delinquent_account_ledger_2021_2026.csv", "csv", "usable", "Delinquent loan account balance and historical snapshot ledger across Finnish regional portfolios (2022-2026)."),
        ("collateral_lien_registry_2024_2026.csv", "csv", "usable", "Pledged collateral asset registry recording Savo-Karjala and third-party facility security registrations by pledged asset."),
        ("foreclosure_liquidation_log_2024_2026.tsv", "tsv", "usable", "Closed 2024-2025 judicial foreclosure auction log recording gross collateral appraisals and net realized proceeds."),
        ("prh_employer_insolvency_register_2026.csv", "csv", "usable", "Finnish Patent and Registration Office (PRH) corporate Y-tunnus standing extract across regional employers."),
        ("payroll_garnishment_remittances_2025_2026.csv", "csv", "usable", "National Enforcement Authority (Ulosottolaitos) 2025-2026 payroll-garnishment remittance advices by employer business ID."),
        ("enforcement_remittance_ledger_2021_2026.csv", "csv", "usable", "Monthly Finnish district-office docket balance and remittance ledger spanning January 2021 through October 2026."),
        ("district_court_case_intake_2021_2026.csv", "csv", "usable", "Quarterly Finnish district-court enforcement case intake, closed dockets, pending backlog, and median disposition times (2021-Q1 to 2026-Q3)."),
        ("branch_atm_cash_servicing_2026.csv", "csv", "distractor", "Regional cooperative branch ATM cash replenishment and armored courier fee log (2026)."),
        ("member_shareholder_meetings_2026.csv", "csv", "distractor", "Regional chapter spring and autumn cooperative member assembly attendance and venue costs (2026)."),
        ("headquarters_it_licenses_2026.json", "json", "distractor", "Quarterly headquarters corporate software seat counts and license renewal invoices (2026)."),
    ]
    entries = []
    for fname, fmt, role, desc in files:
        fpath = os.path.join(TARGET_DIR, fname)
        assert os.path.exists(fpath), f"Missing target file: {fpath}"
        entries.append({
            "filename": fname,
            "format": fmt,
            "role": role,
            "size_bytes": os.path.getsize(fpath),
            "source": "Synthetic Finnish cooperative banking credit simulator (ag_task12/generator, Seed 1237)",
            "pull_date": "2026-10-31",
            "license": "CC0-1.0 (in-house synthetic)",
            "description": desc,
        })

    payload = {
        "task": "ag_task12",
        "organization": "Savo-Karjala Osuusluotto",
        "jurisdiction": "Finland",
        "currency": "EUR / % of Pool EAD",
        "timezone": "Europe/Helsinki",
        "as_of": "2026-10-31",
        "as_of_date": "2026-10-31",
        "usable_file_count": sum(1 for e in entries if e["role"] == "usable"),
        "distractor_file_count": sum(1 for e in entries if e["role"] == "distractor"),
        "total_file_count": len(entries),
        "files": entries,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(entries)} files).")


if __name__ == "__main__":
    write_metadata()
