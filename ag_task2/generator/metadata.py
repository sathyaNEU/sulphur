#!/usr/bin/env python3
"""Write ag_task2/metadata.json documenting provenance, pull date, license, and SHA256 for every shipped file."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

FILE_INFO = {
    "Dwelling_Register_Certification_Notice_2026.pdf": ("pdf", "governing_standard", "EMPDRO CY 2026 occupied dwelling census certification scope, additive error identity, 10.00% re-enumeration ceiling, component definitions, and deliverable specifications"),
    "Estonian_Register_Operations_Circular_2026.pdf": ("pdf", "governing_standard", "EMPDRO 2026 operational archive circular covering primary keys, mixed date conventions, field schedules, property tax schedules, and civil-registry alerts"),
    "Tallinn_Office_Facilities_Memo_2026.pdf": ("pdf", "unused_distractor", "2026 Tallinn headquarters lease renewal, regional office desks, vehicle pool, and scheduled 2027 building ventilation upgrades"),
    "county_dwelling_frame_2026.xlsx": ("xlsx", "reference_register", "Active CY 2026 occupied dwelling counts across Estonia's eight statistical counties alongside an excluded 2025 preliminary frame sheet"),
    "county_canvass_schedule_2026.xlsx": ("xlsx", "event_timeline", "Scheduled municipal canvass cycle lengths and latest full field canvass completion dates across all 96 Estonian municipalities"),
    "municipal_street_lighting_energy_2026.xlsx": ("xlsx", "unused_distractor", "2026 municipal LED street lighting luminaire counts, electricity consumption, and grid energy costs by county"),
    "municipal_canvass_audit_history_2020_2026.csv": ("csv", "primary_record", "2020-2026 municipal physical address-frame quality audit batches recording sampled dwellings and confirmed address errors"),
    "municipal_field_canvass_register_2016_2026.csv": ("csv", "event_timeline", "2016-2026 municipal register timeline of full physical field canvass completions and interim desk spot checks"),
    "dwelling_exemption_audits_2022_2026.csv": ("csv", "primary_record", "2022-2026 sampled parcel-batch primary-residence occupancy audits across 120 municipal tax districts"),
    "municipal_tax_parameters_2022_2026.csv": ("csv", "reference_register", "2022-2026 statutory annual municipal tax parameters including primary-residence exemption caps in EUR, land tax rates, and surcharges"),
    "parcel_valuation_roll_2026.csv": ("csv", "primary_record", "Active CY 2026 assessed parcel valuation roll across Estonia's eight statistical counties and 120 municipal tax districts"),
    "daily_district_duplicate_telemetry_2022_2026.csv": ("csv", "exogenous_long_record", "Five-year (2022-2026) daily duplicate-registration telemetry per 10,000 dwellings across all 40 Estonian civil-registry districts"),
    "duplication_incident_bulletins_2022_2026.csv": ("csv", "event_timeline", "2022-2026 certified duplication incident bulletins logging alert dates, primary alerting county, peak excess, and verified five-year cumulative error impacts"),
    "estonian_county_reference_2026.csv": ("csv", "reference_register", "Descriptive NUTS3 codes, administrative centers, and regional coordinator directory for Estonia's eight statistical counties"),
    "estonian_port_cargo_throughput_2026.csv": ("csv", "unused_distractor", "2026 monthly dry-bulk, ro-ro, and container cargo throughput across eight Estonian coastal ports"),
}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def write_metadata():
    tdir = os.path.join(TASK_DIR, "target")
    files_meta = []
    for fn in sorted(os.listdir(tdir)):
        fpath = os.path.join(tdir, fn)
        cat, role, desc = FILE_INFO[fn]
        files_meta.append({
            "filename": fn,
            "category": cat,
            "role": role,
            "bytes": os.path.getsize(fpath),
            "sha256": _sha256(fpath),
            "source": "Synthetic deterministic simulation (ag_task2/generator/core.py SEED=7409 + pack.py)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic benchmark data)",
            "description": desc,
        })
    meta = {
        "task": "ag_task2",
        "architecture": "v4",
        "organization": "Estonian Municipal Population and Dwelling Register Office (Tallinn, Estonia)",
        "currency": "EUR",
        "as_of_date": "2026-12-31",
        "pull_date": "2026-12-31",
        "source": "Synthetic deterministic simulation (ag_task2/generator/core.py SEED=7409)",
        "license": "CC0-1.0 (synthetic benchmark data)",
        "file_count": len(files_meta),
        "categories": sorted({f["category"] for f in files_meta}),
        "files": files_meta,
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote metadata.json ({len(files_meta)} files).")


if __name__ == "__main__":
    write_metadata()
