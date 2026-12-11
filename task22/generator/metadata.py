#!/usr/bin/env python3
"""task22/generator/metadata.py (Architecture 6): Write task22/metadata.json outside target/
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
    "Generated deterministically by the regional electricity distribution operational process "
    "simulator for Sjeverojadranska Distribucija d.o.o. (no external or public datasets)."
)
LIC = "proprietary, internal distribution operations and loss procurement simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "2027 forward commercial-loss energy cover procurement in whole half-megawatt annual "
            "baseload lots (4.38 GWh each) across Sjeverojadranska Distribucija d.o.o.'s six supply "
            "districts under Loss Cover Procedure LC-27"
        ),
        "deliverables": [
            "a CSV summary",
            "a supporting Excel spreadsheet",
        ],
        "distractor_files": [
            F["dist_tx"],
            F["dist_cc"],
            F["dist_fleet"],
        ],
        "stated_inputs": [
            "2021", "2022", "2023", "2024", "2025", "2026", "2027",
            "0.5", "4.38", "8760", "8,760", "365",
            "14", "45", "24", "48", "288", "1096", "1,096",
            "6.0", "14.0", "32.0", "11.04", "11.05", "34.50",
            "560", "600", "1150", "1,150", "420", "750", "520",
            "6720", "6,720", "7200", "7,200", "13800", "13,800",
            "5040", "5,040", "9000", "9,000", "6240", "6,240", "48000", "48,000",
            "11.3", "24.0", "4124.5", "4,124.5", "4123.66", "4,123.66", "4636.34", "4,636.34",
            "70", "83", "100", "116", "150", "172", "250", "283",
            "118",
        ],
        "field_terms": [
            "Sjeverojadranska", "Distribucija", "baseload", "photocell", "luminaire",
            "luminaires", "lantern", "lanterns", "LC-27", "Karlovac", "Pula", "Rijeka",
            "Sisak", "Varazdin", "Zadar", "HPS-70", "HPS-100", "HPS-150", "HPS-250",
        ],
        "files": {
            F["lc27_pdf"]: {
                "covers": "Loss Cover Procedure LC-27 defining the three commercial-loss lines, 4.38 GWh baseload lot rule, planning conventions, and tender deliverables",
                "pulled": "2026-11-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["fs_plan_pdf"]: {
                "covers": "2027 Field Services Operations Plan setting district crew-day allocations, suspension of the vacant-supply disconnection round, monthly inspection quotas, and queue rules",
                "pulled": "2026-12-03",
                "source": SOURCE,
                "license": LIC,
            },
            F["order_pdf"]: {
                "covers": "Statutory Order NN-2024/118 on Assessed Unauthorised Consumption setting assessed annual MWh quantities by low-voltage connection class",
                "pulled": "2024-09-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["spells"]: {
                "covers": "2023 to 2026 Customer Accounts register of no-contract supply spells by district and premise class",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk"]: {
                "covers": "July 2024 billing migration crosswalk mapping legacy pre-migration supply identifiers to canonical identifiers",
                "pulled": "2024-07-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["rounds"]: {
                "covers": "2023 to 2026 monthly vacant-supply disconnection round log by district",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["ledger"]: {
                "covers": "2024 to 2026 Revenue Assurance field inspection ledger with visit dates, risk scores, crews, and inspection outcomes",
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["watchlist"]: {
                "covers": "December 2026 Revenue Assurance watch list of low-voltage supplies with risk scores, connection classes, and latest visit records",
                "pulled": "2026-12-31",
                "source": SOURCE,
                "license": LIC,
            },
            F["visits"]: {
                "covers": "2021 to 2026 Public Lighting attended visit and work-order log covering fault attendances and scheduled group rounds",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["lanterns"]: {
                "covers": "Master register of unmetered public street lanterns by district, maintenance route, lamp class, circuit watts, and control type",
                "pulled": "2026-12-30",
                "source": SOURCE,
                "license": LIC,
            },
            F["rota"]: {
                "covers": "Three-year (1,096-day) scheduled group replacement maintenance rota across all 288 public lighting routes",
                "pulled": "2026-11-25",
                "source": SOURCE,
                "license": LIC,
            },
            F["led_plan"]: {
                "covers": "2027 LED central-control street-lantern conversion plan by route and planned conversion date",
                "pulled": "2026-12-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["lit_table"]: {
                "covers": "2027 daily public street lighting-up table of scheduled lit and unlit hours",
                "pulled": "2026-10-15",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_tx"]: {
                "covers": "2026 monthly MV/LV distribution substation transformer peak loading and top-oil temperature extract",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_cc"]: {
                "covers": "2026 daily customer contact-centre inbound volume and average handle time extract by district and inquiry category",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_fleet"]: {
                "covers": "2026 monthly district depot field-services fleet mileage, fuel expenditure, and maintenance hours workbook",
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
