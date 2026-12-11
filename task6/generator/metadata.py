#!/usr/bin/env python3
"""task6/generator/metadata.py (Architecture 12): Write task6/metadata.json outside target/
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
    "Generated deterministically by the Swiss regional optical-fiber backbone operations "
    "and reliability process simulator for Helvetia Glasfaser AG (no external or public datasets)."
)
LIC = "proprietary, internal optical backbone reliability and capital reinforcement simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 Mandatory Backbone Reinforcement versus Routine Maintenance designations "
            "across Helvetia Glasfaser AG's seven Swiss regional optical backbone rings "
            "under Charter HGF-SLA-2027"
        ),
        "deliverables": [
            "a JSON file",
            "an accompanying Excel workbook",
        ],
        "distractor_files": [
            F["dist_power"],
            F["dist_duct"],
            F["dist_freight"],
        ],
        "stated_inputs": [
            "2024", "2025", "2026", "2027",
            "240", "240.0", "240.00", "240,000", "100",
            "12.50", "5.00", "52", "10", "21", "0.65", "0.26", "10.0",
        ],
        "field_terms": [
            "DWDM", "OTDR", "FEC", "SLA", "NOC", "transponder", "microbend", "HGF-SLA-2027",
        ],
        "files": {
            F["charter_pdf"]: {
                "covers": "2027 Optical Backbone SLA Reliability Charter HGF-SLA-2027 defining seven-ring scope, archive conformance, statutory reliability-cost weights, reinforcement threshold, and submission deliverables",
                "pulled": "2026-12-16",
                "source": SOURCE,
                "license": LIC,
            },
            F["minutes_docx"]: {
                "covers": "December 2026 Monthly National Backbone Operations Review minutes covering winter patrols, bridge conduit relocation, APPROVED_2027 schedule ratification, and year-end archive freeze",
                "pulled": "2026-12-15",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "Master crosswalk mapping legacy Q1 2024 Swiss cantonal ERP ring identifiers to canonical regional optical backbone ring codes and NOC depot hubs",
                "pulled": "2026-10-16",
                "source": SOURCE,
                "license": LIC,
            },
            F["schedule_xlsx"]: {
                "covers": "2027 backbone operating schedule workbook holding APPROVED_2027 and superseded DRAFT_2026 ring targets, route lengths, and statutory unit cost factors",
                "pulled": "2026-12-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["sla_shifts"]: {
                "covers": "2024 to 2026 eight-hour shift SLA-breach protection-switching outage log, protection capacity allocation in Tbps, traffic load, and Alpine weather index across all seven rings",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["depot_avail"]: {
                "covers": "2024 to 2026 daily regional NOC depot planned optical capacity in Tbps, scheduled rack readiness percentage, and firmware cycle roster",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["amp_ber"]: {
                "covers": "2024 to 2026 daily DWDM optical-amplifier drive power, weekly-equivalent FEC-degradation event rate per 100 route-km, vault thermal anomaly, and optical spectrum utilization across all seven rings",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["otdr_checks"]: {
                "covers": "2024 to 2026 individual field OTDR fiber-splice check log across regional access nodes and Swiss municipal feeder districts",
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["node_repairs"]: {
                "covers": "2024 to 2026 annual access-node emergency fiber-splice repair expenditure ledger with distribution node age and cabinet class",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_power"]: {
                "covers": "2024 to 2026 monthly cantonal electricity utility peak, off-peak, and grid surcharge tariff schedules for repeater huts",
                "pulled": "2027-01-03",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_duct"]: {
                "covers": "2024 to 2026 quarterly Swiss cantonal municipal fiber duct lease rates and right-of-way cost indices",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_freight"]: {
                "covers": "2024 to 2026 historical Swiss rail and courier spare optical line-card freight tariff schedule workbook",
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
