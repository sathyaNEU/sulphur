#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 16): Emit task6/metadata.json outside target/
with source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms
(never naming any statistical method or graded figure).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402


def write_metadata():
    meta = {
        "task": "task6",
        "architecture": 16,
        "organization": WD.ORG,
        "geography": "Finland",
        "currency": "EUR",
        "plan_year": WD.PLAN_YEAR,
        "as_of": WD.AS_OF,
        "archive_window": f"{WD.ARCHIVE_START} to {WD.ARCHIVE_END}",
        "decision_summary": (
            "Set the 2026 contractual quality-guarantee surcharge dial (EUR 12, 18, 24, or 30/kt) "
            "for each of Pohjola Massatutkimus Oy's six Finnish bulk mineral streams on closed "
            "January 2023 through September 2025 operating archives."
        ),
        "deliverables": list(WD.GOLDEN_FILES.values()),
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "0.042", "0.055", "2.0", "2.8", "4", "4.0", "4.8", "5.8", "6.0", "6.4", "9.0",
            "12", "12.0", "14.0", "14.5", "18", "18.0", "24", "24.0", "30", "30.0",
            "64", "1000", "1,000", "1004", "1,004", "32000", "32,000",
            "2023", "2024", "2025", "2026",
        ],
        "field_terms": [
            "surcharge dial",
            "barge-lot impurity",
            "sampling spears",
            "stale-certificate fallback",
            "cache_ttl_hours",
            "off-grade discharge",
            "kiln discharge batches",
            "quarry bench assays",
            "kilotonne",
        ],
        "files": [
            {
                "filename": WD.FILES["spec_pdf"],
                "category": "document",
                "format": "pdf",
                "source": "Simulated internal tariff specification authored for Pohjola Massatutkimus Oy",
                "pull_date": "2025-10-15",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Governing 2026 quality-guarantee surcharge dial specification, tariff weights, definitions, and deliverables.",
            },
            {
                "filename": WD.FILES["memo_docx"],
                "category": "document",
                "format": "docx",
                "source": "Simulated Tampere Operations and Quality Assurance Committee note",
                "pull_date": "2025-10-16",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Operations committee note confirming ratified 2026 schedule, archive close date, and auxiliary finance files.",
            },
            {
                "filename": WD.FILES["lot_assays"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated laboratory barge-lot composite impurity assay archive",
                "pull_date": "2025-10-13",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Primary laboratory composite jar impurity readings for shipped 64-tonne barge lots across 2023 to 2025.",
            },
            {
                "filename": WD.FILES["sampling_logs"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated Tampere and Turku barge-loading field sampling log",
                "pull_date": "2025-10-13",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Lot-level field sampling operational records logging rig, shift, probe_spears, outdoor temperature, and moisture.",
            },
            {
                "filename": WD.FILES["fallback"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated inline blending controller stale-certificate fallback spell log",
                "pull_date": "2025-10-09",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Timestamped controller stale-certificate fallback spells logged across four inline analyzers per stream.",
            },
            {
                "filename": WD.FILES["cache_cfg"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated controller firmware and cache validity configuration history",
                "pull_date": "2025-10-09",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Contiguous operating window configuration log carrying active analyzers, operating hours, and cache_ttl_hours.",
            },
            {
                "filename": WD.FILES["silo_daily"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated daily silo-chute off-grade discharge log",
                "pull_date": "2025-10-10",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Daily per-stream chute off-grade discharge rates per 1,000 kt alongside daily bulk feed averages.",
            },
            {
                "filename": WD.FILES["kiln_batches"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated kiln discharge batch telemetry archive",
                "pull_date": "2025-10-10",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Individual kiln discharge batch records logging bulk density, contaminant ppm, kiln line, and batch tonnage.",
            },
            {
                "filename": WD.FILES["schedule_2026"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated 2026 stream operating schedule export",
                "pull_date": "2025-10-14",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Ratified 2025-10-14 operating schedule with 2026 cache_ttl_hours and volumes, plus superseded PRELIMINARY rows.",
            },
            {
                "filename": WD.FILES["quarry_2026"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated 2026 quarry bench exploration core assay archive",
                "pull_date": "2025-10-07",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Core-level bulk density and contaminant ppm assays characterizing the 2026 quarry bench feed profile.",
            },
            {
                "filename": WD.FILES["dist_rail"],
                "category": "tabular",
                "format": "csv",
                "source": "Simulated Finnish bulk-mineral rail corridor freight tariff index",
                "pull_date": "2025-10-06",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Unlabelled distractor: monthly VR corridor rail freight tariffs unused in quality-guarantee surcharge exposure.",
            },
            {
                "filename": WD.FILES["dist_energy"],
                "category": "spreadsheet",
                "format": "xlsx",
                "source": "Simulated Tampere Works and Turku Terminal power and coastal bunker cost ledger",
                "pull_date": "2025-10-08",
                "license": "CC-BY-4.0 (original authored benchmark asset)",
                "role": "Unlabelled distractor: facility electricity and coastal bunker cost workbook unused in quality-guarantee exposure.",
            },
        ],
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    txt = json.dumps(meta, indent=2) + "\n"
    assert "\u2014" not in txt and "\u2013" not in txt
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"Wrote {out_path} ({len(txt):,} bytes)")
    return out_path


if __name__ == "__main__":
    write_metadata()
