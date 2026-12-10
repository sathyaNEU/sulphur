#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 9): Write task6/metadata.json outside target/
with per-file source, pull date, license, distractor list, as_of, stated_inputs, and field_terms.
Zero graded figures and zero method vocabulary (leak.py sweep 13 clean).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

F = WD.FILES
SOURCE = (
    "Generated deterministically by the Kansai wafer fabrication operational process simulator "
    "for Setouchi Precision Photonics K.K. (no external or public datasets)."
)
LIC = "proprietary, internal manufacturing quality simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 Automotive Grade-1 qualification status (Full Grade-1 Renewal vs Mandatory Line "
            "Remediation) across Setouchi Precision Photonics K.K.'s Kansai wafer fabrication lines "
            "under engineering quality standard SPP-QA-2027"
        ),
        "deliverables": [
            "a single Excel workbook",
        ],
        "distractor_files": [
            F["dist_spend"],
            F["dist_training"],
        ],
        "stated_inputs": [
            "2024", "2025", "2026", "2027",
            "60", "60.0", "20", "20.0", "25", "25.0", "1000", "1,000",
        ],
        "field_terms": [
            "ICP-MS", "wafer", "Kansai", "Grade-1", "ppm", "burn-in", "SCADA", "ESD", "SPP-QA-2027",
        ],
        "files": {
            F["standard_pdf"]: {
                "covers": "Engineering quality standard SPP-QA-2027 defining 2027 Grade-1 qualification scope, ceiling, component definitions, and reporting requirements",
                "pulled": "2026-11-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["closeout_docx"]: {
                "covers": "Q4 2026 internal pre-audit data freeze and closeout memorandum from Quality Engineering",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["assays"]: {
                "covers": "2024 to 2026 central Kansai metrology laboratory ICP-MS replicate lot trace-impurity assay readings",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["cal_log"]: {
                "covers": "2024 to 2026 central metrology laboratory analyzer equipment maintenance and calibration service register",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["roster"]: {
                "covers": "2024 to 2026 sequential wafer fabrication production batch roster with product grade and wafer count",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["visual_qc"]: {
                "covers": "2024 to 2026 floor visual quality-control lot inspection outcomes keyed by batch identifier",
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["burnin_daily"]: {
                "covers": "2024 to 2026 daily end-of-line burn-in stress tested lot counts and fault lot tallies by line",
                "pulled": "2027-01-10",
                "source": SOURCE,
                "license": LIC,
            },
            F["load_hourly"]: {
                "covers": "2024 to 2026 hourly facility SCADA equipment utilization load factors by fabrication line",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["ambient_hourly"]: {
                "covers": "2024 to 2026 hourly Kansai fabrication campus ambient temperature historian records",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["prod_plan"]: {
                "covers": "2027 production plan workbook carrying approved and draft product-grade mixes and campus crosswalk",
                "pulled": "2026-12-19",
                "source": SOURCE,
                "license": LIC,
            },
            F["schedules"]: {
                "covers": "2027 operating schedules workbook carrying hourly load profiles and daily lot throughput plans",
                "pulled": "2026-12-22",
                "source": SOURCE,
                "license": LIC,
            },
            F["ref_ambient"]: {
                "covers": "Kansai Reference Meteorological Year hourly ambient temperature profile by campus",
                "pulled": "2026-11-26",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "Master crosswalk mapping legacy Q1 2024 line codes, canonical Kansai line codes, site codes, and metrology hubs",
                "pulled": "2026-10-29",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_spend"]: {
                "covers": "2024 to 2026 monthly cleanroom consumables expenditure summary in JPY by fabrication campus",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_training"]: {
                "covers": "2026 annual cleanroom safety and ESD operator recertification register by fabrication line",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
        },
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out


if __name__ == "__main__":
    p = write_metadata()
    print("metadata.json written:", p)
