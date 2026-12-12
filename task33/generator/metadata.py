#!/usr/bin/env python3
"""task33/generator/metadata.py: Emit task33/metadata.json outside target.zip with source,
pull date, license, as_of, distractor_files, stated_inputs, field_terms, and plain neutral
descriptions of all 14 input files.

Leak guard: zero method vocabulary, zero golden figures, zero 3-word stump-vocab overlap.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

SIM_SOURCE = (
    "Generated deterministically by the Andean University Radiometry & Calibration Consortium "
    "(AURCC) northern Chilean solar radiometry observatory process simulator (no external downloads)."
)
SIM_LICENSE = "proprietary, internal academic metrology consortium accreditation simulation"


def build_metadata(archive_meta=None):
    del archive_meta  # provenance metadata carries no archive figure leaks
    files = {
        WD.TARGET_FILES["terms_pdf"]: {
            "covers": "Biennial Class-A solar radiometry accreditation terms defining station perimeter, subsystem obligations, archive conformance rules, and audit deliverables",
            "pulled": "2026-10-16",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["transmittal_docx"]: {
            "covers": "Pre-audit transmittal correspondence communicating archive freeze dates, logger export conventions, and committee milestones",
            "pulled": "2026-11-18",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["bulletin_csv"]: {
            "covers": "Station directory with coordinates, elevations, and archived five-year historical logger totals",
            "pulled": "2027-01-12",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["pyranometer_csv"]: {
            "covers": "Five-year broadband pyranometer inspection log recording cumulative operating hours, status outcomes, irradiance, and upload batches",
            "pulled": "2027-01-05",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["calendar_csv"]: {
            "covers": "Station annual solar observing hours across the historical archive period and the upcoming observing season",
            "pulled": "2026-12-14",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["drift_csv"]: {
            "covers": "Quarterly ventilated pyrheliometer housing thermal-drift log with air temperature, atmospheric dust index, housing age, and purge adjustments",
            "pulled": "2027-01-06",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["barometry_csv"]: {
            "covers": "Periodic enclosure manifold supply pressure and station atmospheric pressure log exported from campus SCADA terminals",
            "pulled": "2027-01-07",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["manifest_csv"]: {
            "covers": "Roster of active ventilated pyrheliometer enclosures scheduled for the upcoming season with housing ages and planned purge adjustments",
            "pulled": "2026-12-16",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["alerts_csv"]: {
            "covers": "Five-year log of tracker alert episodes grouped by episode identifier with onset times, episode durations, and peak readings",
            "pulled": "2027-01-08",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["residuals_csv"]: {
            "covers": "Five-year clear-sky irradiance residual telemetry archive exported across all seven consortium stations",
            "pulled": "2027-01-11",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["duty_csv"]: {
            "covers": "Scheduled clear-sky monitoring duty ratios and uniform alarm threshold for the upcoming season by station",
            "pulled": "2026-12-18",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["mounts_csv"]: {
            "covers": "Optical mount installation and replacement maintenance history across station enclosures",
            "pulled": "2027-01-04",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["geomag_csv"]: {
            "covers": "December 2026 contiguous three-axis fluxgate magnetometer campaign export from co-located station geophysical pads",
            "pulled": "2027-01-11",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
        WD.TARGET_FILES["seismic_csv"]: {
            "covers": "Monthly bedrock microtremor velocity survey logs archived from co-located station geophysical pads",
            "pulled": "2027-01-12",
            "source": SIM_SOURCE,
            "license": SIM_LICENSE,
        },
    }

    doc = {
        "as_of": WD.AS_OF,
        "decision": (
            "Determining which northern Chilean solar radiometry stations of the Andean University "
            "Radiometry & Calibration Consortium require Class-A accreditation suspension for the "
            "2027/28 observing season under the consortium biennial accreditation terms"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["csv"],
            WD.GOLDEN_FILES["xlsx"],
            WD.GOLDEN_FILES["pptx"],
        ],
        "distractor_files": [
            WD.TARGET_FILES["geomag_csv"],
            WD.TARGET_FILES["seismic_csv"],
        ],
        "stated_inputs": [
            "2022", "2023", "2024", "2025", "2026", "2027", "28", "2627",
            "4", "5", "7", "10", "15", "15.0", "18", "20", "36", "52", "252", "260", "365", "744", "1825", "1,825",
            "0.15", "0.25", "420", "420.0", "17025", "9060",
            "320", "1450", "1,450", "1920", "1,920", "2190", "2,190", "2680", "2,680", "3840", "3,840", "4120", "4,120",
            "4310", "4320", "4,320.0", "4330", "4340", "4,340.0", "4350", "4370", "4380", "4,380.0",
            "4390", "4,390.0", "4410", "4440", "4,440.0", "4480", "4,480.0", "4520", "4,520.0",
            "0.97", "0.98", "0.99", "1.01", "1.02", "1.03", "1.04",
        ],
        "field_terms": [
            "AURCC", "ISO/IEC", "Class-A", "CLP", "SCADA",
            "pyranometer", "pyrheliometer", "radiometry", "irradiance", "kilopascals", "hectopascals",
            "kPa", "hPa", "Atacama Crest", "Copiapo Mesa", "Elqui Ridge", "Huasco Bench",
            "Pampa Salar", "Taltal Bluff", "Vallenar Basin", "Antofagasta", "Atacama", "Coquimbo",
        ],
        "files": files,
    }
    out_path = os.path.join(WD.TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")
    return out_path


if __name__ == "__main__":
    p = build_metadata()
    print(f"Wrote {p}")
