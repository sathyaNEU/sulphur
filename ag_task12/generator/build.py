#!/usr/bin/env python3
"""Build all 14 target/ pack files, cut target.zip, and write metadata.json for ag_task12 (v8).

Supports `--out <dir>` for byte-identical scratch rebuilds (used by gates.py).
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import world  # noqa: E402

WRITERS_DIR = os.path.join(world.REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS_DIR not in sys.path:
    sys.path.insert(0, WRITERS_DIR)

import postprocess  # noqa: E402


FILE_META_DESCRIPTIONS = {
    "Laurentian_FY28_Buyout_Term_Sheet.pdf": (
        "document", "governing_standard",
        "Laurentian Commercial Factoring Inc. FY2027/28 Investment Committee buyout term sheet stating mandate window, hurdle, commercial schedules, and valuation scope",
    ),
    "ic_closeout_brief_may2027.txt": (
        "document", "notes_file_or_email",
        "Internal May 2027 close-out correspondence confirming April 2027 archive freeze, locked FY2027/28 CORRA swap rate, and open six-portfolio mandate",
    ),
    "buyout_pro_forma_summary_fy28.xlsx": (
        "spreadsheet", "schedule_or_plan",
        "Deal-team commercial schedule workbook summarizing contracted FY2027/28 turnover, fee rates, acquisition amortizations, funded balances, and stop-loss treaty terms",
    ),
    "factoring_fee_ledger.csv": (
        "spreadsheet", "primary_record",
        "Monthly seller factoring billing ledger covering 36 active sellers across May 2021 to April 2027 with gross invoice volume, booked fee revenue, credit disputes, and credit memos",
    ),
    "bank_lockbox_clearings.csv": (
        "spreadsheet", "second_grain_source",
        "Daily regional bank EFT lockbox clearing wire extract across twelve regional clearing desks from May 2021 to April 2027",
    ),
    "seller_reserve_settlements.csv": (
        "spreadsheet", "reference_register",
        "Monthly seller cash-reserve settlement statements across 36 sellers from May 2021 to April 2027 logging holdback contributions, commercial rebate chargebacks, and releases",
    ),
    "fy28_portfolio_turnover_plan.csv": (
        "spreadsheet", "schedule_or_plan",
        "Contracted FY2027/28 planned invoice turnover and gross factoring fee schedule across the six candidate buyout portfolios",
    ),
    "portfolio_funding_carry_monthly.csv": (
        "spreadsheet", "primary_record",
        "Warehouse borrowing-base balance and spread extract across 36 credit facilities from May 2019 to April 2027",
    ),
    "canadian_anchor_buyer_credit_monitor.csv": (
        "spreadsheet", "exogenous_long_record",
        "Refinancing credit-stress index extract for 18 Tier-1 counterparties across realized May 2019 to April 2027 history and scheduled May 2027 to June 2028 maturity calendars",
    ),
    "fy28_buyout_funding_schedules.csv": (
        "spreadsheet", "schedule_or_plan",
        "Contracted FY2027/28 funded receivables balances and locked 3.80% CORRA benchmark across the six candidate buyout books",
    ),
    "obligor_loss_records.csv": (
        "spreadsheet", "second_grain_source",
        "Quarterly counterparty credit loss extract across six books and 25 closed quarters from Q1 2021 to Q1 2027 with underwriting pool identifiers, insured exposures, and realized loss rates",
    ),
    "fy28_tranche_treaty_terms.csv": (
        "spreadsheet", "schedule_or_plan",
        "Contractual FY2027/28 aggregate stop-loss credit-insurance exposure, quarterly tranche obligor block sizes, and 5.90% attachment deductible rate",
    ),
    "boc_corra_cad_yield_curve_2021_2027.csv": (
        "spreadsheet", "unused_distractor",
        "Monthly Bank of Canada CORRA, Government of Canada yield curve, and CAD/USD exchange-rate reference table for May 2021 to April 2027",
    ),
    "montreal_toronto_backoffice_staffing_2024_2027.csv": (
        "spreadsheet", "unused_distractor",
        "Monthly Montreal and Toronto commercial factoring back-office headcount, SLA ticket throughput, and overtime summary for May 2024 to April 2027",
    ),
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_pack(out_dir, seed=world.SEED):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    rec1, rec2, rec3, corra_96 = world.build_world_data(seed=seed)
    csv_counts = pack.generate_all_csvs(out_dir, rec1, rec2, rec3, corra_96, seed=seed)
    docs.generate_all_docs(out_dir)
    postprocess.own_mtimes(out_dir, world.TARGET_FILE_STAMPS)
    return csv_counts


def write_metadata(target_dir, meta_path):
    entries = []
    for fname in sorted(os.listdir(target_dir)):
        fpath = os.path.join(target_dir, fname)
        if not os.path.isfile(fpath):
            continue
        cat, role, desc = FILE_META_DESCRIPTIONS[fname]
        stamp = world.TARGET_FILE_STAMPS[fname]
        entries.append({
            "filename": fname,
            "category": cat,
            "role": role,
            "size_bytes": os.path.getsize(fpath),
            "sha256": sha256_file(fpath),
            "source": "In-house operational archive simulation (ag_task12/generator/core.py, pack.py, docs.py)",
            "pull_date": stamp.strftime("%Y-%m-%d"),
            "license": "CC0-1.0",
            "description": desc,
        })

    meta = {
        "task": "ag_task12",
        "architecture": 8,
        "organization": world.ORG_NAME,
        "geography": "Canada (Montreal and Toronto)",
        "currency": "CAD",
        "as_of": world.AS_OF_DATE,
        "archive_close": world.ARCHIVE_CLOSE,
        "pull_date": world.AS_OF_DATE,
        "license": "CC0-1.0",
        "source": "In-house operational archive simulation (ag_task12/generator/core.py, pack.py, docs.py)",
        "decision": "FY2027/28 single commercial trade-receivables portfolio buyout selection against a CAD 5.00M net economic contribution hurdle",
        "deliverables": ["laurentian_buyout_valuation_fy28.xlsx"],
        "file_count": len(entries),
        "categories": sorted({e["category"] for e in entries}),
        "distractor_files": list(world.DISTRACTOR_FILES),
        "field_terms": [],
        "stated_inputs": {
            "hurdle_cad_m": world.HURDLE_CAD_M,
            "fy28_corra_pct": world.FY28_CORRA_PCT,
            "stop_loss_deductible_rate": 0.059,
            "fixed_acq_amort_cad_m": dict(world.FIXED_ACQ_AMORT),
        },
        "files": entries,
    }
    with open(meta_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Optional output folder for isolated rebuild checks")
    args = ap.parse_args(argv)

    if args.out:
        counts = build_pack(os.path.abspath(args.out), seed=world.SEED)
        print(f"Built isolated pack into {args.out}: {counts}")
        return 0

    target_dir = os.path.join(world.TASK_DIR, "target")
    target_zip = os.path.join(world.TASK_DIR, "target.zip")
    meta_path = os.path.join(world.TASK_DIR, "metadata.json")

    counts = build_pack(target_dir, seed=world.SEED)
    postprocess.zip_folder(target_dir, target_zip, prefix="", zone="America/Toronto")
    write_metadata(target_dir, meta_path)

    print(f"Built target/ ({len(os.listdir(target_dir))} files), cut target.zip ({os.path.getsize(target_zip):,} bytes), wrote metadata.json")
    print(f"Row counts: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
