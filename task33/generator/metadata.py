#!/usr/bin/env python3
"""task33/generator/metadata.py: Emit task33/metadata.json cleanly (zero method hints or golden figures)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def build_metadata(counts=None):
    counts = counts or {}
    meta = {
        "task": "task33",
        "architecture": 11,
        "organisation": WD.ORG_NAME,
        "domain": "physical-environmental-sciences",
        "subdomain": "process-control-measurement-systems",
        "analysis_type": "data-quality-monitoring",
        "as_of": WD.AS_OF_DATE,
        "currency": WD.CURRENCY,
        "license": "CC0-1.0",
        "provenance_mode": "process_mirror",
        "provenance_note": (
            "Unified production-mirroring Norwegian ambient air-quality monitoring network database "
            "(2024-01-01 to 2026-12-31) calibrated to EN-14211, EN-14625, EN-12341, and EU Directive 2024/2881 "
            "telemetry, calibration, CMMS dispatch, and gravimetric cassette operations."
        ),
        "decision": (
            "FY2027 Statutory AUTO-QA Accreditation Determination (PASS/FAIL across ten independent "
            "regional airshed compliance gates and service depots)."
        ),
        "deliverables": [
            WD.GOLDEN_FILES["report_docx"],
            WD.GOLDEN_FILES["register_csv"],
            WD.GOLDEN_FILES["audit_xlsx"],
        ],
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "200.0", "200", "18.0", "90.0", "8,760", "8760", "400.0", "10.0", "72",
            "1.98", "3.10", "1.50", "1,500,000", "2,400", "2400", "1,450", "1450",
            "24.0", "6.5", "25.0", "12.0", "2024", "2025", "2026", "2027",
        ],
        "field_terms": [
            "Vest-Midt Airshed Monitoring Cooperative",
            "VMAMC",
            "Vest-Kyst",
            "Fjord-Indre",
            "Midt-Dal",
            "Nord-Trondelag",
            "Bergen-Vest",
            "Trondheim-Midt",
            "Sogn-Indre",
            "MDA8",
            "EN-14211",
            "EN-12341",
            "EU Directive 2024/2881",
        ],
        "files": [
            {
                "name": WD.TARGET_FILES["qa_manual"],
                "category": "document",
                "format": "docx",
                "source": "VMAMC Quality Assurance Operations (internal standard, Rev. 4)",
                "pull_date": "2026-12-09",
                "license": "CC0-1.0",
                "description": "Operational QA accreditation manual defining compliance ceilings, dispatch SLA terms, and archive scope.",
            },
            {
                "name": WD.TARGET_FILES["notice_eml"],
                "category": "document",
                "format": "eml",
                "source": "Regional Environmental Inspectorate (Vest-Midt Miljotilsyn)",
                "pull_date": "2027-01-05",
                "license": "CC0-1.0",
                "description": "Statutory FY2027 accreditation filing request listing the ten regional compliance gates and required deliverables.",
            },
            {
                "name": WD.TARGET_FILES["lab_memo"],
                "category": "document",
                "format": "txt",
                "source": "VMAMC Calibration Laboratory",
                "pull_date": "2025-12-16",
                "license": "CC0-1.0",
                "description": "Laboratory memorandum documenting 2026 calibration consumables, specialty gas lots, analyzer spares, and bench QA rotation.",
            },
            {
                "name": WD.TARGET_FILES["ops_notes"],
                "category": "document",
                "format": "txt",
                "source": "VMAMC Field Operations",
                "pull_date": "2027-01-08",
                "license": "CC0-1.0",
                "description": "Field operations winter handoff log covering site access, regional depot vans, and CMMS/SCADA maintenance.",
            },
            {
                "name": WD.TARGET_FILES["no2_csv"],
                "category": "structured",
                "format": "csv",
                "source": "VMAMC SCADA Telemetry Historian",
                "pull_date": "2027-01-06",
                "license": "CC0-1.0",
                "description": "Hourly continuous nitrogen dioxide and ambient meteorological telemetry across 2024-2026.",
            },
            {
                "name": WD.TARGET_FILES["o3_csv"],
                "category": "structured",
                "format": "csv",
                "source": "VMAMC SCADA Watchdog Historian",
                "pull_date": "2027-01-06",
                "license": "CC0-1.0",
                "description": "Daily MDA8 ozone telemetry and automated watchdog baseline historian across 2024-2026.",
            },
            {
                "name": WD.TARGET_FILES["span_csv"],
                "category": "structured",
                "format": "csv",
                "source": "VMAMC Analyzer Span Logger",
                "pull_date": "2027-01-06",
                "license": "CC0-1.0",
                "description": "Automated 72-hour nitrogen dioxide zero and span verification records across 2024-2026.",
            },
            {
                "name": WD.TARGET_FILES["wo_ndjson"],
                "category": "structured",
                "format": "ndjson",
                "source": "VMAMC CMMS Field Dispatch System",
                "pull_date": "2027-01-07",
                "license": "CC0-1.0",
                "description": "Field service work-order ledger recording cylinder swaps, portable reference audits, UV-lamp repairs, and sampler service.",
            },
            {
                "name": WD.TARGET_FILES["cyl_tsv"],
                "category": "structured",
                "format": "tsv",
                "source": "VMAMC Calibration Laboratory Inventory",
                "pull_date": "2027-01-07",
                "license": "CC0-1.0",
                "description": "Specialty gas cylinder metrology ledger with supplier batch IDs, fill dates, and FTIR bench stability checks.",
            },
            {
                "name": WD.TARGET_FILES["pm25_tsv"],
                "category": "structured",
                "format": "tsv",
                "source": "VMAMC Gravimetric Reference Laboratory",
                "pull_date": "2027-01-09",
                "license": "CC0-1.0",
                "description": "Co-located multi-day gravimetric PM2.5 quartz filter cassette results across 2024-2026.",
            },
            {
                "name": WD.TARGET_FILES["registry_json"],
                "category": "structured",
                "format": "json",
                "source": "VMAMC Network Asset Registry",
                "pull_date": "2027-01-04",
                "license": "CC0-1.0",
                "description": "Master station and regional service depot registry covering active and decommissioned monitoring sites.",
            },
            {
                "name": WD.TARGET_FILES["dist_meteo"],
                "category": "structured",
                "format": "tsv",
                "source": "VMAMC Site Weather Stations",
                "pull_date": "2027-01-08",
                "license": "CC0-1.0",
                "description": "Daily site barometric pressure, precipitation, wind gust, and solar radiation archive.",
            },
            {
                "name": WD.TARGET_FILES["dist_hvac"],
                "category": "structured",
                "format": "json",
                "source": "VMAMC Facilities Telemetry",
                "pull_date": "2027-01-09",
                "license": "CC0-1.0",
                "description": "Monthly monitoring shelter climate control, rack humidity, and UPS power load summaries.",
            },
        ],
    }
    with open(WD.METADATA_JSON, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return meta


if __name__ == "__main__":
    build_metadata()
    print("Wrote", WD.METADATA_JSON)
