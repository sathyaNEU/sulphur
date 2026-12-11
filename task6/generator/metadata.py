#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 10): Write task6/metadata.json outside target/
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
    "Generated deterministically by the Patagonian marine aquaculture biosecurity process simulator "
    "for Consorcio Acuicola Austral S.A. (no external or public datasets)."
)
LIC = "proprietary, internal biosecurity and reserve planning simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 statutory biosecurity reserve funding and zone-level reserve tier allocation "
            "(Standard, Enhanced, Intensive) across Consorcio Acuicola Austral S.A.'s seven "
            "Chilean fjord salmonid production zones under Charter CAA-BIO-2027"
        ),
        "deliverables": [
            "a CSV summary",
            "a supporting Excel workbook",
        ],
        "distractor_files": [
            F["dist_feed"],
            F["dist_buoys"],
            F["dist_tariffs"],
        ],
        "stated_inputs": [
            "2024", "2025", "2026", "2027",
            "75", "75.0", "75.00", "125", "125.0", "125.00",
            "200", "1000", "1,000", "1200", "1,200",
            "0.8", "2.0", "3.8", "0.10", "1.0", "1.2",
        ],
        "field_terms": [
            "qPCR", "eDNA", "Patagonian", "fjord", "salmonid", "wellboat", "hydrographic", "CAA-BIO-2027",
        ],
        "files": {
            F["charter_pdf"]: {
                "covers": "Statutory biosecurity reserve charter CAA-BIO-2027 defining 2027 commercial zone scope, reserve burden weights, tier cuts, permit expiry, and deliverable requirements",
                "pulled": "2026-11-19",
                "source": SOURCE,
                "license": LIC,
            },
            F["minutes_docx"]: {
                "covers": "November 2026 Biosecurity and Reserve Committee minutes confirming permit expiry, sentinel program scope, and APPROVED_2027 deployment plan sign-off",
                "pulled": "2026-11-27",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "Master crosswalk mapping legacy Q1 2024 ERP zone codes to canonical production zone and sentinel station identifiers",
                "pulled": "2026-10-22",
                "source": SOURCE,
                "license": LIC,
            },
            F["sentinel_pcr"]: {
                "covers": "2024 to 2026 Valdivia Reference Pathology Institute sentinel station three-channel bio-screening readings paired with destructive qPCR assay outcomes",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["bioscreen"]: {
                "covers": "2024 to 2026 commercial fjord cage three-channel optical and eDNA bio-screening extract by hydrographic mooring regime",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["roster"]: {
                "covers": "2024 to 2026 sequential commercial harvest batch roster by fjord zone and salmonid stock strain",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["bioaudit"]: {
                "covers": "2024 to 2026 floor visual bio-audit inspection outcomes keyed by harvest batch identifier",
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["stress_ledger"]: {
                "covers": "2024 to 2026 acute environmental stress episode status and resolution ledger across all seven commercial fjord zones",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["plan_xlsx"]: {
                "covers": "2027 zone deployment plan workbook carrying APPROVED_2027 and superseded DRAFT_2026 hydrographic mooring mixes, stock-strain mixes, and planned cages",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_feed"]: {
                "covers": "2024 to 2026 monthly commercial extruded salmonid feed supplier prices, lipid content, and biological FCR by zone",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_buoys"]: {
                "covers": "2024 to 2026 daily coastal oceanographic buoy wind speed, wave height, precipitation, and pressure readings",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_tariffs"]: {
                "covers": "2024 to 2026 historical live-wellboat vessel charter day-rate and coastal port surcharge tariff workbook",
                "pulled": "2026-12-21",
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
