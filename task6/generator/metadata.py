#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 13): Write task6/metadata.json outside target/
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
    "Generated deterministically by the Canadian regional rail-port intermodal terminal "
    "operations simulator for Boreal Intermodal Freight Corp. (no external or public datasets)."
)
LIC = "proprietary, internal intermodal terminal operations and capital rollout simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 Wave-1 modernization sequence within the national engineering crew-week capacity cap "
            "across Boreal Intermodal Freight Corp.'s seven Canadian regional rail-port terminals "
            "under Standard BIF-OPS-2027"
        ),
        "deliverables": [
            "a JSON file",
            "an Excel workbook",
        ],
        "distractor_files": [
            F["dist_diesel"],
            F["dist_tolls"],
            F["dist_snow"],
        ],
        "stated_inputs": [
            "2024", "2025", "2026", "2027", "2028",
            "110", "1,000", "72", "72.0", "450", "250",
            "1.00", "0.45", "0.25", "34", "35", "36", "38",
        ],
        "field_terms": [
            "TEU", "EDI", "RTG", "PRIORITY_LANE", "RAIL_CUTOFF_MISS", "EXTENDED_STORAGE",
            "EXPRESS_REEFER", "HEAVY_BULK", "BIF-OPS-2027", "drayage", "demurrage",
        ],
        "files": {
            F["charter_pdf"]: {
                "covers": "2027 Terminal Modernization Sequencing Standard BIF-OPS-2027 defining seven-terminal scope, archive conformance, statutory exposure weights, national engineering crew-week Wave-1 cap, and reporting deliverables",
                "pulled": "2026-12-16",
                "source": SOURCE,
                "license": LIC,
            },
            F["minutes_docx"]: {
                "covers": "December 2026 Monthly National Terminal Operations Review minutes covering winter crane de-icing, Montreal chassis staging, APPROVED_2027 schedule ratification, and year-end archive freeze",
                "pulled": "2026-12-15",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "Master terminal crosswalk mapping legacy Q1 2024 Canadian regional yard codes to canonical terminal codes, provinces, freight corridors, and rail partners",
                "pulled": "2026-10-19",
                "source": SOURCE,
                "license": LIC,
            },
            F["plan_xlsx"]: {
                "covers": "2027 terminal operating plan workbook holding Board-ratified APPROVED_2027 and superseded DRAFT_2026 crew-week allocations, rail-window compression schedules, shipper-class mixes, and three-window gate surcharge tables",
                "pulled": "2026-12-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["dwell_csv"]: {
                "covers": "2024 to 2026 import container dwell spell export recording discharge and exit timestamps, dwell hours, final handling lane, exit disposition, penalty charges, customs risk score, and vessel delay across all seven terminals",
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["activations_csv"]: {
                "covers": "2024 to 2026 terminal operating system log of PRIORITY_LANE activation timestamps, elapsed hours since discharge, and dispatch channel by container spell",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["turnaround_csv"]: {
                "covers": "2024 to 2026 yard crane turnaround event log recording agreement reference, shipper class, ambient temperature, yard utilization, and rehandle-overrun hours per 1,000 lifts across all seven terminals",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["agreements_csv"]: {
                "covers": "2024 to 2026 annual shipper service agreement register recording contract year, shipper cargo class, rail-window compression percentage, and contract tier by terminal",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["gate_vol_csv"]: {
                "covers": "2024 to 2026 daily terminal gate appointment volume export across PEAK_DAY, EVENING, and OVERNIGHT windows with regional rail freight index and statutory holiday flag",
                "pulled": "2027-01-12",
                "source": SOURCE,
                "license": LIC,
            },
            F["tariffs_csv"]: {
                "covers": "2024 to 2026 effective-dated three-window drayage gate appointment surcharge tariff schedules and notice references by terminal",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_diesel"]: {
                "covers": "2024 to 2026 monthly Canadian regional rack diesel prices and Class I rail fuel surcharge indices by province",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_tolls"]: {
                "covers": "2024 to 2026 quarterly provincial five-axle drayage bridge and freight corridor peak and off-peak toll schedules",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_snow"]: {
                "covers": "2024 to 2026 seasonal winter yard snow-clearing contractor event counts, plow hours, and invoice totals workbook",
                "pulled": "2027-01-03",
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
