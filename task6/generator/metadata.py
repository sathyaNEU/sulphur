#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 14): Write task6/metadata.json outside target/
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
    "Generated deterministically by the New Zealand regional industrial sensor-network "
    "operations simulator for Tasman Precision Instruments Ltd. (no external or public datasets)."
)
LIC = "proprietary, internal industrial sensor reliability and fleet quality simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 priority intervention triage (top three clearing regional sensor networks "
            "plus fourth-ranked runner-up) across Tasman Precision Instruments Ltd.'s seven "
            "New Zealand networks under Standard TPI-RM-2027"
        ),
        "deliverables": [
            "a CSV file",
            "an Excel workbook",
            "an executive slide deck",
        ],
        "distractor_files": [
            F["dist_power"],
            F["dist_fleet"],
            F["dist_freight"],
        ],
        "stated_inputs": [
            "2024", "2025", "2026", "2027",
            "1,000", "100", "100.0", "340", "340.0", "250", "750", "4.0",
            "1.00", "0.70", "0.65", "20", "52", "155",
            "62", "88", "72", "66", "64",
        ],
        "field_terms": [
            "NZD", "mV", "TPI-RM-2027", "EDI", "NZDT", "LOAD_CELL_ARRAY",
            "TORQUE_TRANSDUCER", "PROCESS_WEIGH_BRIDGE", "APPROVED_2027",
            "DRAFT_2026", "SEVERE_FAULT", "UNRETURNED", "BENCH_REZERO",
        ],
        "files": {
            F["basis_pdf"]: {
                "covers": "2027 Regional Sensor-Network Reliability Measurement Basis TPI-RM-2027 defining seven-network scope, archive conformance, exposure weights, priority screen, and reporting deliverables",
                "pulled": "2026-12-16",
                "source": SOURCE,
                "license": LIC,
            },
            F["minutes_docx"]: {
                "covers": "December 2026 National Field Reliability Review Committee minutes covering North Island load-cell staging, Cook Strait rig transfers, APPROVED_2027 ratification, and year-end archive freeze",
                "pulled": "2026-12-15",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "Master network crosswalk mapping legacy Q1 2024 New Zealand depot codes to canonical network codes, islands, industrial corridors, regional depots, and active rig counts",
                "pulled": "2026-10-22",
                "source": SOURCE,
                "license": LIC,
            },
            F["plan_xlsx"]: {
                "covers": "2027 network calibration plan workbook holding Board-ratified APPROVED_2027 and superseded DRAFT_2026 active rig counts, operating-day calibration cadences, thresholds, and exposure weights",
                "pulled": "2026-12-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["brackets_csv"]: {
                "covers": "2024 to 2026 field repair severity assessment export recording incident date, six fixed NZD severity brackets, asset class, and crew response tier across all seven regional networks",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["dispatch_csv"]: {
                "covers": "2024 to 2026 field assessment dispatch packet log recording assessment identifier, dispatch date, protocol form code, opening reference band, and regional desk",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["telemetry_csv"]: {
                "covers": "2024 to 2026 daily active rig telemetry export recording millivolt sensor readings, air celsius temperature, and operating shift across 308 rigs and 750 active operating days",
                "pulled": "2027-01-10",
                "source": SOURCE,
                "license": LIC,
            },
            F["resets_csv"]: {
                "covers": "2024 to 2026 zero-point calibration reset log recording rig identifier, reset date, calibration team, and service mode across all seven regional networks",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["verif_csv"]: {
                "covers": "2024 to 2026 newly commissioned sensor module verification export recording commission date, baseline risk index, module family, verification status, and audit outcome",
                "pulled": "2027-01-12",
                "source": SOURCE,
                "license": LIC,
            },
            F["outreach_csv"]: {
                "covers": "2024 to 2026 commissioning audit outreach schedule log recording module identifier, scheduled outreach date, contact tier, scheduled retry rounds, and contact channel",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_power"]: {
                "covers": "2024 to 2026 monthly New Zealand regional industrial electricity tariffs and peak demand charges by island grid zone",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_fleet"]: {
                "covers": "2024 to 2026 quarterly regional service-van fleet lease and diesel expenditure ledger workbook by depot",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_freight"]: {
                "covers": "2024 to 2026 monthly domestic and Cook Strait spare sensor parcel freight log recording shipment counts, median transit hours, and freight spend",
                "pulled": "2027-01-05",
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
