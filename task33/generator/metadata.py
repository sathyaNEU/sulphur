#!/usr/bin/env python3
"""task33/generator/metadata.py: Emit clean, leak-free task33/metadata.json for Architecture 10.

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
    # Stated numeric inputs present in governance PDF, operations schedule, or calibration certificates
    # (never graded golden figures)
    stated_inputs = [
        "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027", "2028", "2029", "2030",
        "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "15", "15.0",
        "-12.2", "12.2", "18.0", "20.0", "72.0", "74.0", "76.0", "78.0",
        "0.08", "0.18", "0.20", "0.22", "0.24", "0.25", "1.00",
        "0.97", "0.98", "1.01", "1.02", "1.03", "1.05",
        "1.16", "1.32", "2.02", "1820", "1820.0", "1,820", "1,820.0",
        "1.50", "0.68", "0.72", "2.40", "2.48", "2.50", "2.55",
        "91.25", "365", "1825", "1,825", "2880", "2,880", "7300", "7,300", "43800", "43,800",
        "1000", "1,000", "9060", "320", "1920", "1,920", "2680", "2,680",
        "3840", "3,840", "4120", "4,120",
        "2000", "2,000", "10950", "10,950", "12000", "12,000", "65700", "65,700",
        "90", "0.90", "0.0", "1", "3.0", "4.0",
    ]
    for d in (core.M_UP_K, core.M_DOWN_K):
        for v in d.values():
            stated_inputs.append(f"{v:.3f}")
    for i in range(core.N_OBS):
        for k in range(1, max(core.QUARTERS) + 1):
            stated_inputs.append(f"{core.s3_k_exposure_quarter(i, k):.4f}")
    for entry in WD.CAVITY_CERT_HISTORY:
        for rev in entry["calibration_revisions"]:
            stated_inputs.append(f"{rev['uv_per_wm2']:.3f}")
            stated_inputs.append(f"{rev['zero_offset_uv']:.2f}")
    stated_inputs = sorted(set(stated_inputs))

    files_meta = [
        {
            "file": WD.TARGET_FILES["governance_pdf"],
            "category": "document",
            "date": "2027-01-08",
            "author": WD.PERSONAS["director"],
            "description": "Primary reference campaign schedule policy, candidate horizon, and annualized quality-assurance cost objective.",
            "source": "Synthetic institutional operations policy document for Andean University Radiometry Consortium.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["ops_schedule"],
            "category": "spreadsheet",
            "date": "2027-01-12",
            "author": WD.PERSONAS["ops_planner"],
            "description": "Multi-sheet FY2027/28-FY2029/30 operations schedule workbook with station weights, optical-miss curves, duty ratios, planned dome power levels, and cavity exposure schedules.",
            "source": "Synthetic multi-quarter radiometry operational planning workbook.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["spectral_resid"],
            "category": "spreadsheet",
            "date": "2027-01-13",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Five-year hourly clear-sky irradiance residual telemetry across six northern Chilean observatories.",
            "source": "Synthetic hourly clear-sky irradiance residual series.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["spectral_alerts"],
            "category": "structured",
            "date": "2027-01-14",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Chronological newline-delimited JSON stream of logged tracker excursion alerts across 2022-2026.",
            "source": "Synthetic tracker alert event stream.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["dome_db"],
            "category": "database",
            "date": "2027-01-13",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Operational relational database storing five years of clear-sky broadband pyranometer dome checks across six observatories.",
            "source": "Synthetic broadband pyranometer check archive.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["battery_tsv"],
            "category": "spreadsheet",
            "date": "2027-01-14",
            "author": WD.PERSONAS["field_engineer"],
            "description": "Tab-delimited station solar-battery reserve SCADA log recorded in Chilean Standard Time.",
            "source": "Synthetic observatory power-system SCADA reserve log.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["cavity_csv"],
            "category": "spreadsheet",
            "date": "2027-01-14",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Five-year sunlit daytime observing-block absolute radiometer telemetry archive across six northern Chilean observatories.",
            "source": "Synthetic absolute radiometer observing-block series.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["cavity_certs"],
            "category": "structured",
            "date": "2027-01-09",
            "author": WD.PERSONAS["lead_metrologist"],
            "description": "Nested JSON catalog of revision-dated absolute cavity radiometer thermopile sensitivity certificates.",
            "source": "Synthetic cavity radiometer calibration certificate archive.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["audit_log"],
            "category": "document",
            "date": "2027-01-12",
            "author": WD.PERSONAS["field_engineer"],
            "description": "Chronological SCADA commissioning, firmware upgrade, schema migration, and maintenance audit log for 2022-2026.",
            "source": "Synthetic station engineering and logger audit log.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["dist_baro"],
            "category": "spreadsheet",
            "date": "2027-01-06",
            "author": WD.PERSONAS["atmos_scientist"],
            "description": "Daily northern Chilean station barometric pressure and trace precipitation meteorology archive.",
            "source": "Synthetic Andean surface meteorology archive.",
            "license": "CC0-1.0 (synthetic task bundle)",
        },
        {
            "file": WD.TARGET_FILES["dist_coupons"],
            "category": "spreadsheet",
            "date": "2027-01-07",
            "author": WD.PERSONAS["atmos_scientist"],
            "description": "Quarterly laboratory quartz-dome ultraviolet transmittance and optical haze witness coupon measurements.",
            "source": "Synthetic optical witness coupon laboratory log.",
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
            "Select the single scheduled network-wide primary reference recalibration campaign quarter "
            "between 2027-Q4 and 2030-Q2 minimizing annualized equivalent quality-assurance cost across "
            "six northern Chilean solar radiometry observatories."
        ),
        "deliverables": [
            WD.GOLDEN_FILES["schedule_csv"],
            WD.GOLDEN_FILES["workbook"],
            WD.GOLDEN_FILES["briefing"],
        ],
        "distractor_files": [
            WD.TARGET_FILES["dist_baro"],
            WD.TARGET_FILES["dist_coupons"],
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
