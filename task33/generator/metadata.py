#!/usr/bin/env python3
"""task33/generator/metadata.py: Emit clean, leak-free task33/metadata.json for Architecture 8.

Names the decision, deliverables, distractors, provenance, and stated inputs only.
Zero author vocabulary, zero golden figures, zero method descriptions.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402


def build_metadata(archive_meta=None):
    archive_meta = archive_meta or {}
    # Stated numeric inputs present in governance PDF or operations schedule (never graded outputs)
    stated_inputs = [
        "2022", "2023", "2024", "2025", "2026", "2027", "28",
        "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16",
        "15.0", "20", "36", "52", "120", "216", "220", "260", "365", "1825", "1,825",
        "0.15", "0.25", "0.70", "0.80", "12.05", "12.15", "12.85",
        "9060", "320", "1920", "1,920", "2190", "2,190", "2680", "2,680",
        "3840", "3,840", "4120", "4,120",
        "985000", "985,000", "760000", "760,000", "1060000", "1,060,000",
        "0.985", "0.760", "1.060",
    ]
    for d in (core.MISS_ENCL, core.MISS_UP, core.MISS_DOWN):
        for v in d.values():
            stated_inputs.append(f"{v:.4f}")
    stated_inputs = sorted(set(stated_inputs))

    files_meta = [
        {
            "file": WD.TARGET_FILES["governance_pdf"],
            "category": "document",
            "date": "2027-01-08",
            "author": WD.PERSONAS["director"],
            "description": "FY2027/28 automated radiometry watchdog calibration governance and annual cost objective.",
            "source": "Synthetic institutional operations document calibrated to Andean University Radiometry Consortium workflow.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["enclosure_db"],
            "category": "database",
            "date": "2027-01-13",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Operational database holding station pyrheliometer housing records across six observatories.",
            "source": "Synthetic telemetry generated from northern Chilean Andean elevation barometry and radiometer thermal-drift physics.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["ops_schedule"],
            "category": "spreadsheet",
            "date": "2027-01-12",
            "author": WD.PERSONAS["ops_planner"],
            "description": "Multi-sheet FY2027/28 operations workbook with ISO-9060 miss-probability curves, active enclosure roster, spectral duty ratios, and station DC power bus plan.",
            "source": "Synthetic operational planning workbook for FY2027/28.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["spectral_resid"],
            "category": "spreadsheet",
            "date": "2027-01-13",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Five-year hourly clear-sky spectral irradiance residual telemetry across six northern Chilean observatories.",
            "source": "Synthetic hourly clear-sky spectral irradiance residual series.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["spectral_alerts"],
            "category": "structured",
            "date": "2027-01-14",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Chronological newline-delimited JSON stream of logged spectral tracker alert episodes.",
            "source": "Synthetic spectral alert event stream.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["pyr_watchdog"],
            "category": "spreadsheet",
            "date": "2027-01-14",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Five-year clear-sky broadband pyranometer automated watchdog check telemetry across 36 deployed instruments.",
            "source": "Synthetic broadband pyranometer watchdog telemetry.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["dc_bus_tsv"],
            "category": "spreadsheet",
            "date": "2027-01-14",
            "author": WD.PERSONAS["field_engineer"],
            "description": "Tab-delimited station DC battery and power-bus telemetry logged in Chilean Standard Time.",
            "source": "Synthetic station power-bus SCADA log.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["pyr_certs"],
            "category": "structured",
            "date": "2027-01-09",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Nested JSON archive of ISO-9060 broadband pyranometer factory acceptance and bench re-certification records.",
            "source": "Synthetic instrument bench acceptance catalog.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["network_summary"],
            "category": "spreadsheet",
            "date": "2027-01-15",
            "author": WD.PERSONAS["ops_planner"],
            "description": "Six-station observatory directory with coordinates, elevations, and 2022-2026 headline operational summaries.",
            "source": "Synthetic station network summary export.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["field_log"],
            "category": "document",
            "date": "2027-01-12",
            "author": WD.PERSONAS["field_engineer"],
            "description": "Chronological operational field maintenance and firmware rollout log covering 2022-2026.",
            "source": "Synthetic field engineering bulletin log.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["dist_ozone"],
            "category": "spreadsheet",
            "date": "2027-01-06",
            "author": WD.PERSONAS["atmos_scientist"],
            "description": "Monthly northern Chile radiosonde total-column ozone and tropopause profiles (unlabelled distractor).",
            "source": "Synthetic atmospheric upper-air archive.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["dist_sky"],
            "category": "structured",
            "date": "2027-01-07",
            "author": WD.PERSONAS["atmos_scientist"],
            "description": "Monthly hemispherical all-sky camera cloud-fraction and clear-sky index quicklook archive (unlabelled distractor).",
            "source": "Synthetic all-sky camera climatology export.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
    ]

    meta = {
        "task": "task33",
        "as_of": WD.AS_OF_DATE,
        "pull_date": WD.AS_OF_DATE,
        "organization": WD.ORG_NAME,
        "domain": "Physical & Environmental Sciences",
        "subdomain": "Sensor calibration & measurement uncertainty",
        "analysis_type": "Data Quality, Monitoring & Alerting",
        "decision": (
            "Select the single network-wide FY2027/28 automated quality-control watchdog irradiance residual "
            "threshold minimizing total expected annual quality-assurance cost across six northern Chilean "
            "solar radiometry observatories."
        ),
        "deliverables": [
            WD.GOLDEN_FILES["workbook"],
            WD.GOLDEN_FILES["briefing"],
        ],
        "distractor_files": [
            WD.TARGET_FILES["dist_ozone"],
            WD.TARGET_FILES["dist_sky"],
        ],
        "stated_inputs": stated_inputs,
        "provenance": {
            "source": "Generated synthetic northern Chilean solar radiometry telemetry and operational archives",
            "pull_date": WD.AS_OF_DATE,
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        "files": files_meta,
    }

    with open(WD.METADATA_JSON, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return meta


if __name__ == "__main__":
    build_metadata()
    print("Wrote", WD.METADATA_JSON)
