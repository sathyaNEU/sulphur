#!/usr/bin/env python3
"""task38/generator/metadata.py: Write task38/metadata.json outside target/ with per-file
source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms.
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
    "Generated deterministically by the Kattegat PayRail A/S Danish instant-clearing "
    "AML and payment-fraud operational process simulator (no external or public downloads)."
)
LIC = "proprietary, internal financial-crime clearing operations simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "Selection of three regional clearing hubs (or none if projected exposure is zero) "
            "for Group Internal Audit's 2027 Mandatory Onsite AML and Payment-Fraud Examinations "
            "for the 1 January 2027 operating cutover under internal audit standard KPR-AML-2027"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["csv"],
            WD.GOLDEN_FILES["xlsx"],
            WD.GOLDEN_FILES["pptx"],
        ],
        "distractor_files": [
            F["drop_b7"],
            F["drop_b8"],
            F["dist_cards"],
            F["dist_atm"],
        ],
        "stated_inputs": [
            "2023", "2024", "2025", "2026", "2027",
            "3", "31", "120", "100000", "100,000", "10000", "10,000",
            "15", "60", "90", "275", "365", "5", "300",
        ],
        "field_terms": [
            "Kattegat", "PayRail", "DKK", "bps",
            "Hvidvasksekretariatet", "KPR-AML-2027", "pKYC", "APP", "BEC", "SEPA",
        ],
        "files": {
            F["standard_pdf"]: {
                "covers": "Binding internal audit examination standard KPR-AML-2027 defining perimeter, channel definitions, capacity cap, and planning supersession for the 1 January 2027 cutover",
                "pulled": "2026-11-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["plan_xlsx"]: {
                "covers": "Regional hub legacy code crosswalk, 2027 cleared volume and activity plans (approved and draft), and 2027 clearing ops schedule",
                "pulled": "2026-12-16",
                "source": SOURCE,
                "license": LIC,
            },
            F["tm_alerts"]: {
                "covers": "2024 to 2026 automated transaction-monitoring structuring alert register across Danish clearing hubs",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["fiu_rfis"]: {
                "covers": "2024 to 2026 external correspondent bank and Hvidvasksekretariatet Section 26 post-clearing inquiry log",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["ops_cal"]: {
                "covers": "2024 to 2026 clearing platform IT maintenance and statutory close-freeze operations calendar",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["app_disputes"]: {
                "covers": "2023 to 2026 matured instant-rail APP and BEC push-payment dispute case adjudication register",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["pkyc_reviews"]: {
                "covers": "2024 to 2026 event-triggered perpetual-KYC commercial wallet review archive",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["pkyc_roster"]: {
                "covers": "2024 to 2026 monitored commercial wallet register carrying active panel and closed pre-2024 accounts",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["nb_bench"]: {
                "covers": "2023 to 2026 quarterly Kattegat instant-rail clearing gateway operational throughput and p99 settlement latency SLA log",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["etl_script"]: {
                "covers": "Kattegat clearing surveillance nightly S3 batch ETL ingestion script (version 4.18.2)",
                "pulled": "2026-11-24",
                "source": SOURCE,
                "license": LIC,
            },
            F["s3_log"]: {
                "covers": "Q4 2026 S3 clearing landing bucket audit log tracking upload timestamps, cycle starts, dwell times, and ingest statuses",
                "pulled": "2027-01-02",
                "source": SOURCE,
                "license": LIC,
            },
            F["drop_a1"]: {
                "covers": "18 December 2026 daily S3 clearing batch header drop a1 for commercial instant-rail alerts",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["drop_b5"]: {
                "covers": "18 December 2026 companion S3 commercial instant-rail alert payload shard b5",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["drop_b7"]: {
                "covers": "18 December 2026 S3 internal treasury nostro FX sweep staging drop b7",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["drop_b8"]: {
                "covers": "18 December 2026 S3 legacy pension-custody sandbox staging drop b8",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_cards"]: {
                "covers": "2025 to 2026 monthly retail debit-card issuance and replacement fee billing ledger",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_atm"]: {
                "covers": "2026 weekly branch ATM armoured-courier cash replenishment operations ledger",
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
