#!/usr/bin/env python3
"""Write ag_task2/metadata.json documenting provenance, pull date, license, stated_inputs, and SHA256."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

FILE_INFO = {
    "Parliamentary_Resolution_2027_Housing_Equalization.pdf": ("document", "governing_standard", "Parliamentary resolution establishing CY 2027 housing equalization scope, accounting identity, grant rule, ceiling brackets, and required deliverables"),
    "statutory_appropriation_bands_2027.json": ("structured", "governing_standard", "Official CY 2027 parliamentary reserve ceiling brackets, statutory household grant rule, and NUTS-2 cohesion treasury registry"),
    "cadastral_dwelling_frame_2027.xlsx": ("spreadsheet", "reference_register", "Certified CY 2027 Slovenian regional and NUTS-2 cadastral housing stock table"),
    "e_uprava_signs_of_life_2026.csv": ("spreadsheet", "primary_record", "CY 2026 administrative activity register extract by filing channel across Slovenian regions"),
    "field_residency_audits_2024.csv": ("spreadsheet", "panel_or_survey_sample", "CY 2024 field residency verification sample linked to administrative activity indicators"),
    "field_residency_audits_2025.csv": ("spreadsheet", "panel_or_survey_sample", "CY 2025 field residency verification sample linked to administrative activity indicators"),
    "linked_household_employer_panel_2025_2026.tsv": ("spreadsheet", "panel_or_survey_sample", "CY 2025-2026 longitudinal linked household-employer annual equivalized income panel extract across Slovenian regions"),
    "municipal_utility_meters_2026.csv": ("spreadsheet", "primary_record", "CY 2026 annual residential water, district heating, and electricity metering extract"),
    "municipal_meter_registry_2026.sqlite": ("database", "second_grain_source", "Relational database mapping meter identifiers to residential premises, NUTS-2 regions, and local network operators"),
    "municipal_occupancy_inspections_2026.json": ("structured", "panel_or_survey_sample", "CY 2026 housing-inspectorate block-aggregated field verification records linked to cadastral meter premises"),
    "slovenia_vineyard_census_2025.csv": ("spreadsheet", "unused_distractor", "2025 national viticulture and vineyard parcel census across Slovenian wine regions"),
    "industrial_producer_price_index_2024_2026.xlsx": ("spreadsheet", "unused_distractor", "2024-2026 monthly Slovenian industrial producer price indices across NACE Rev. 2 manufacturing divisions"),
    "public_library_circulation_2025.json": ("structured", "unused_distractor", "2025 annual Slovenian public library registered borrowers, holdings, and loan statistics"),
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
            "source": "Synthetic deterministic simulation (ag_task2/generator/core.py SEED=9427 + pack.py)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic benchmark data)",
            "description": desc,
        })
    meta = {
        "task": "ag_task2",
        "architecture": "v8",
        "organization": "Statistical Office of Slovenia - Register Transition Directorate (Ljubljana, Slovenia)",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "as_of_date": "2026-12-31",
        "pull_date": "2026-12-31",
        "source": "Synthetic deterministic simulation (ag_task2/generator/core.py SEED=9427)",
        "license": "CC0-1.0 (synthetic benchmark data)",
        "stated_inputs": ["420.0", "440.0", "860.0", "110.0", "185.0", "295.0", "370.0", "35000", "35,000", "1800", "1,800", "418"],
        "file_count": len(files_meta),
        "categories": sorted({f["category"] for f in files_meta}),
        "distractors": [
            "slovenia_vineyard_census_2025.csv",
            "industrial_producer_price_index_2024_2026.xlsx",
            "public_library_circulation_2025.json",
        ],
        "files": files_meta,
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote metadata.json ({len(files_meta)} files).")


if __name__ == "__main__":
    write_metadata()
