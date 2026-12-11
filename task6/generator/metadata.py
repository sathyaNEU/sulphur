#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 11): Write task6/metadata.json outside target/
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
    "Generated deterministically by the Italian regional turbine MRO and engine warranty pool "
    "process simulator for Veltro AeroPropulsion S.p.A. (no external or public datasets)."
)
LIC = "proprietary, internal engine reliability and warranty reserve planning simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 statutory engine warranty reserve funding and fleet-level reserve tier allocation "
            "(Standard, Enhanced, Intensive) across Veltro AeroPropulsion S.p.A.'s seven Italian "
            "regional operator fleets under Charter VAP-WRP-2027"
        ),
        "deliverables": [
            "a CSV summary",
            "an accompanying Excel workbook",
        ],
        "distractor_files": [
            F["dist_fuel"],
            F["dist_weather"],
            F["dist_haulage"],
        ],
        "stated_inputs": [
            "2024", "2025", "2026", "2027",
            "80", "80.0", "80.00", "130", "130.0", "130.00",
            "220", "220,000", "50", "50,000", "325", "325,000",
            "1.2", "2.6", "4.5", "20", "0.40", "2.2", "1.0", "1.3", "1000", "1,000",
        ],
        "field_terms": [
            "NDI", "borescope", "AOG", "turboprop", "metallurgical", "spalling", "VAP-WRP-2027", "OEM",
        ],
        "files": {
            F["charter_pdf"]: {
                "covers": "2027 Warranty Reserve Pool Charter VAP-WRP-2027 defining seven-fleet scope, statutory cost weights, tier cuts, lease-swap pool expiry, freeze status rules, and deliverables",
                "pulled": "2026-11-17",
                "source": SOURCE,
                "license": LIC,
            },
            F["minutes_docx"]: {
                "covers": "November 2026 Engine Warranty Reserve Committee minutes confirming OEM lease-swap expiry, teardown reference lab scope, and APPROVED_2027 operating plan approval",
                "pulled": "2026-11-25",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "Master crosswalk mapping legacy Q1 2024 maintenance-ERP fleet codes to canonical Italian operator fleet and OEM teardown lab identifiers",
                "pulled": "2026-10-19",
                "source": SOURCE,
                "license": LIC,
            },
            F["oem_ref"]: {
                "covers": "2024 to 2026 OEM teardown reference cell three-channel blade NDI readings paired with destructive metallurgical sectioning classifications",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["ndi_comm"]: {
                "covers": "2024 to 2026 commercial operator fleet three-channel hot-section blade NDI telemetry extract by operating duty regime",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["work_orders"]: {
                "covers": "2024 to 2026 sequential shop maintenance work-order roster by operator fleet and engine module class",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["audit_results"]: {
                "covers": "2024 to 2026 floor borescope audit inspection outcomes keyed by work_order_id",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["aog_ledger"]: {
                "covers": "2024 to 2026 unscheduled AOG fault status and resolution ledger across all seven Italian regional operator fleets through the 31 December 2026 freeze",
                "pulled": "2027-01-10",
                "source": SOURCE,
                "license": LIC,
            },
            F["plan_xlsx"]: {
                "covers": "2027 fleet operating plan workbook carrying APPROVED_2027 and superseded DRAFT_2026 duty-regime mixes, module-class mixes, insured engine counts, and statutory exposure constants",
                "pulled": "2026-12-17",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_fuel"]: {
                "covers": "2024 to 2026 monthly Italian airport Jet-A1 fuel and synthetic turbine lubricant vendor index prices",
                "pulled": "2027-01-03",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_weather"]: {
                "covers": "2024 to 2026 daily airfield runway crosswind, relative humidity, and barometric pressure readings across the seven hubs",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_haulage"]: {
                "covers": "2024 to 2026 historical air-ride heavy-haulage spare engine transport tariff and customs bond schedule workbook",
                "pulled": "2026-12-22",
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
