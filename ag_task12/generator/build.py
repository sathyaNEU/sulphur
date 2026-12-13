#!/usr/bin/env python3
"""Cuts the ag_task12 data room (architecture 9): every file under target/, target.zip and metadata.json.

`--out <dir>` writes the files alone into a scratch folder, for the byte-identical rebuild check."""
import argparse
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world  # noqa: E402  (puts the writers on the path)
import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402
import sim  # noqa: E402

DESCRIPTIONS = {
    world.TERM_SHEET: ("document", "governing_standard",
                       "Coralhaven internal bid term sheet for the six Nordbrandt SME lots, issued 16 April 2027: "
                       "bid rule, definitions of the FY2028 credit figures, record rules, Schedules A and B"),
    world.PILOT_MEMO: ("document", "context_memo",
                       "Nordbrandt Business Banking Collections readout of the 2024 to 2025 LedgerLink alert pilot"),
    world.EMAIL: ("document", "notes_file_or_email",
                  "Data room question and answer thread between Coralhaven and Nordbrandt, April 2027"),
    world.PANEL: ("spreadsheet", "primary_record",
                  "Annual credit review panel of Nordbrandt SME borrowers, FY2014 to FY2026, with revenue, division, "
                  "lot and default flag"),
    world.SETTLE: ("spreadsheet", "second_grain_source",
                   "Borrower trade settlement statistics by financial year and currency flow, FY2014 to FY2027 "
                   "(FY2027 to the cut-off)"),
    world.FORWARDS: ("spreadsheet", "reference_register",
                     "Register of forward foreign exchange contracts written for SME borrowers, as at the cut-off"),
    world.VALUATIONS: ("spreadsheet", "primary_record",
                       "Collateral valuation history of the security properties, every valuation on file"),
    world.REALISATIONS: ("spreadsheet", "second_grain_source",
                         "Receiver sales of security properties after default, with gross price and sale month"),
    world.CRE_INDEX: ("spreadsheet", "exogenous_long_record",
                      "Quarterly commercial property capital value index by property type and state"),
    world.CRE_PROJ: ("spreadsheet", "schedule_or_plan",
                     "Projected commercial property capital value index, June 2027 to June 2029 quarters"),
    world.MACRO: ("spreadsheet", "exogenous_long_record",
                  "Australian financial-year macro series (GDP growth, cash rate change, trade-weighted index), with "
                  "the FY2028 Schedule B row"),
    world.CONSENTS: ("spreadsheet", "reference_register",
                     "LedgerLink data-sharing consent register by borrower, with connection and end dates"),
    world.FEEDLOG: ("spreadsheet", "second_grain_source",
                    "Monthly LedgerLink feed delivery log by accounting platform and consuming system"),
    world.PILOT: ("spreadsheet", "reference_register",
                  "Borrower arm list of the 2024 collections alert pilot"),
    world.DEFAULTED: ("spreadsheet", "primary_record",
                      "Revolving facilities that defaulted, with limit, drawn balances twelve months before default "
                      "and at default"),
    world.TAPE: ("spreadsheet", "primary_record",
                 "Cut-off loan tape of every facility offered, as at 31 March 2027"),
    world.DEPOSITS: ("spreadsheet", "unused_distractor",
                     "Monthly SME deposit balances by lot from July 2019"),
    world.COMPLAINTS: ("spreadsheet", "unused_distractor",
                       "Business banking complaints register from July 2025"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_pack(out_dir):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    w = sim.simulate_world()
    counts = pack.write_all(w, out_dir)
    docs.build_all(out_dir, w)
    names = sorted(os.listdir(out_dir))
    assert names == world.EXPECTED_TARGET_FILES, (names, world.EXPECTED_TARGET_FILES)
    postprocess.own_mtimes(out_dir, world.TARGET_FILE_STAMPS)
    return counts


def write_metadata(target_dir, path):
    files = []
    for name in sorted(os.listdir(target_dir)):
        cat, role, desc = DESCRIPTIONS[name]
        fp = os.path.join(target_dir, name)
        files.append({"filename": name, "category": cat, "role": role, "size_bytes": os.path.getsize(fp),
                      "sha256": sha256(fp), "source": "generated (ag_task12/generator, seed %d)" % world.SEED,
                      "pull_date": world.TARGET_FILE_STAMPS[name].strftime("%Y-%m-%d"), "license": "CC0-1.0",
                      "description": desc})
    meta = {"task": "ag_task12", "architecture": 9, "organization": world.ORG, "counterparty": world.SELLER,
            "geography": "Australia", "currency": "AUD", "as_of": world.TERM_SHEET_DATE.isoformat(), "data_cut_off": world.CUTOFF.isoformat(),
            "pull_date": "2027-04-16", "license": "CC0-1.0",
            "source": "generated: simulated SME lending records (ag_task12/generator/sim.py, seed %d)" % world.SEED,
            "decision": "which of the six Nordbrandt SME lots to bid for, each lot bid when its FY2028 expected "
                        "credit loss is below its Schedule A contribution",
            "deliverables": [world.GOLDEN_XLSX], "file_count": len(files),
            "categories": sorted({f["category"] for f in files}), "distractor_files": list(world.DISTRACTOR_FILES),
            "files": files}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.out:
        print(build_pack(os.path.abspath(a.out)))
        return 0
    target = os.path.join(world.TASK_DIR, "target")
    counts = build_pack(target)
    zpath = os.path.join(world.TASK_DIR, "target.zip")
    postprocess.zip_folder(target, zpath, prefix="", zone="Australia/Sydney")
    write_metadata(target, os.path.join(world.TASK_DIR, "metadata.json"))
    print("target/ %d files, target.zip %s bytes" % (len(os.listdir(target)), format(os.path.getsize(zpath), ",")))
    print(counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
