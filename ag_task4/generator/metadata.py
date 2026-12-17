#!/usr/bin/env python3
"""Generate ag_task4/metadata.json (outside target/) with full provenance and zero leaks."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

FILE_ROLES = {
    "rsmsa_deltalijn_spatial_planning_framework.pdf": (
        "governing_standard",
        "RSMSA Deltalijn Corridor Spatial Planning and Capital Authorization Charter specifying the 2027-2032 plan options, statutory benchmark tiers, operational definitions, accounting conventions, and scope exclusions.",
    ),
    "rsmsa_corridor_capacity_report.pdf": (
        "context_report",
        "Baseline 2025 metropolitan corridor capacity and station-precinct land inventory brief summarizing tracked hubs, wards, historical auction volume, and Zuid-Holland employment scale.",
    ),
    "deltalijn_mobility_network.sqlite": (
        "primary_record",
        "SQLite relational metropolitan mobility database holding 48 Zuid-Holland employment hubs, 30 residential wards, 2025 weekday origin-destination commuting counts, 2025 baseline plus 2030 proposed rapid-rail peak travel times, and the 2022-2025 historical timetable acceleration OD archive.",
    ),
    "zuid_holland_mixed_use_parcel_sales.csv": (
        "primary_record",
        "Semicolon-delimited European comma-decimal municipal cadastral ledger of 20,000 unrestricted 2020-2025 mixed-use land auction transactions across Office, Logistics, and Residential uses, including pre-2021 Dutch are entries.",
    ),
    "regional_subzone_sector_output_panel.csv": (
        "second_grain_source",
        "Quarterly Statistics Netherlands (CBS) output growth panel across 48 Zuid-Holland economic sub-regions, 50 closed quarters (2013Q2-2025Q3), and 8 Eurostat NACE industry groups with definitive and superseded provisional release vintages.",
    ),
    "cbs_national_io_and_accounts.xlsx": (
        "reference_register",
        "Multi-sheet Eurostat NACE national supply-use technical table, Zuid-Holland versus Netherlands employment and Location Quotients, and the EUR 1,450M Deltalijn capital spending allocation.",
    ),
    "deltalijn_station_precinct_zoning_plan.json": (
        "schedule_or_plan",
        "Structured station-precinct zoning specification recording target pre-rail, post-rail, and station-hub accessibility coordinates, reference lot attributes, statutory LVC capture parameters, and annual capital phasing weights.",
    ),
    "deltalijn_engineering_cost_schedule.json": (
        "schedule_or_plan",
        "Structured 2027-2032 engineering capital cost schedules for the three corridor mode options and national co-financing grant horizons in 2025 constant EUR millions.",
    ),
    "nl_macro_business_cycle_index.tsv": (
        "exogenous_long_record",
        "Tab-separated quarterly Dutch national macroeconomic business-cycle index spanning 2013Q2 through 2025Q3.",
    ),
    "zuid_holland_subzone_directory.tsv": (
        "reference_register",
        "Tab-separated Zuid-Holland municipal sub-region directory linking the 48 economic sub-region codes to six Eurostat COROP statistical regions.",
    ),
    "provincial_cycling_counter_monthly.json": (
        "unused_distractor",
        "Monthly 2023-01 through 2025-11 Zuid-Holland recreational bicycle path counter readings and e-bike share statistics across twelve provincial leisure routes.",
    ),
    "zuid_holland_heritage_monuments.tsv": (
        "unused_distractor",
        "Municipal listed-monument conservation register recording structure classes, protection grades, inspection dates, and annual heritage maintenance grants.",
    ),
}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_metadata():
    files_meta = []
    usable = 0
    distractors = []
    for fn in sorted(os.listdir(TARGET_DIR)):
        p = os.path.join(TARGET_DIR, fn)
        if not os.path.isfile(p):
            continue
        role, desc = FILE_ROLES[fn]
        if role == "unused_distractor":
            distractors.append(fn)
        else:
            usable += 1
        files_meta.append({
            "filename": fn,
            "role": role,
            "size_bytes": os.path.getsize(p),
            "sha256": _sha256(p),
            "source": "Deterministic spatial-economic operational simulation (RSMSA Deltalijn generator, seeds 4041-4043 & 24041, no external downloads)",
            "pull_date": "2025-12-31",
            "license": "CC0-1.0 (in-house municipal spatial dataset)",
            "description": desc,
        })

    meta = {
        "task": "ag_task4",
        "architecture": "v4",
        "organization": "Rijn-Schie Metropolitan Spatial Planning Authority",
        "country": "Netherlands",
        "currency": "EUR",
        "as_of": "2025-12-31",
        "reporting_cutoff": "2025-12-31",
        "decision": "Authorize one integrated 2027-2032 Deltalijn corridor phasing, station-precinct zoning, and national co-financing plan.",
        "deliverables": [
            "deltalijn_phasing_forecast.csv",
            "deltalijn_spatial_appraisal.xlsx",
            "deltalijn_board_briefing.pptx",
        ],
        "stated_inputs": [
            "1,450.0", "1450.0", "1.45",
            "35.0", "58.0", "190.0", "260.0", "1.26", "1.59",
            "100", "22.0", "55", "5,000", "6,085", "8,915",
            "20,000", "19,200", "48", "30", "22", "13", "6", "50", "352", "93,527",
        ],
        "field_terms": [
            "Deltalijn",
            "Outer Polder Branch",
            "Suburban Ring",
            "station-precinct zoning",
            "open ascending public auctions",
            "openbare veiling bij opbod",
            "land-value capture",
            "Type-I gross value added multiplier",
            "regional purchase coefficient",
            "Eurostat NACE",
            "COROP",
            "Dutch are",
        ],
        "file_count": len(files_meta),
        "usable_file_count": usable,
        "distractor_count": len(distractors),
        "distractor_files": sorted(distractors),
        "files": files_meta,
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out_path


if __name__ == "__main__":
    p = write_metadata()
    print(f"METADATA OK: {p}")
