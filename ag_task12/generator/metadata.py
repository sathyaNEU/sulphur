#!/usr/bin/env python3
"""ag_task12/generator/metadata.py: Write ag_task12/metadata.json outside target/ with per-file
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
    "Generated deterministically by the Laurentian Commercial Factoring Inc. Canadian commercial "
    "trade-receivables factoring operations simulator (no external or public downloads)."
)
LIC = "proprietary, internal Canadian commercial factoring operations and credit risk simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "Selecting a single FY2027/28 commercial trade-receivables portfolio buyout structure "
            "(Core Invoice Discounting, Cross-Border Export Factoring, Industrial Supply-Chain "
            "Confirming, or Pass) for Laurentian Commercial Factoring Inc. above a CAD 5.00M hurdle"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["xlsx"],
        ],
        "distractor_files": [WD.FILES[k] for k in WD.DISTRACTOR_KEYS],
        "stated_inputs": [
            "2021", "2022", "2023", "2024", "2025", "2026", "2027", "2028",
            "5.00", "5.0", "3.40", "3.60", "3.80",
            "16.8", "18.4", "17.8", "7.2", "7.8", "7.5",
            "475.0", "475", "120", "180", "160", "5.90", "5.9", "0.059",
            "21", "12", "18", "24", "36", "72", "25", "1000", "1,000",
            "375", "226", "244", "0.070", "0.362", "0.665", "5.38", "5.04", "5.06",
            "268", "270", "274", "280", "284", "272", "266",
            "400", "404", "410", "418", "424", "408",
            "504", "508", "518", "526", "536", "514",
            "250", "256", "264", "276", "262", "258", "248", "246",
            "328", "336", "350", "362", "370", "366", "356", "346", "330", "326", "324",
            "420", "430", "446", "462", "472", "468", "454", "444", "434", "424", "418", "416",
            "64", "70", "82", "96", "102", "100", "92", "84", "76", "68", "62",
            "72", "80", "110", "116", "114", "104", "94", "130", "136", "134", "124", "112",
        ],
        "field_terms": [
            "Laurentian", "CAD", "FY2027/28", "factoring", "buyout",
            "CORRA", "IFRS", "EAD", "ECL", "DSO", "tranche", "obligor",
            "stop-loss", "revolving", "deductible", "hurdle", "Montreal", "Toronto",
            "CORE_DISC", "XBDR_EXPT", "INDL_CONF",
        ],
        "files": {
            F["term_sheet_pdf"]: {
                "covers": "Investment Committee mandate and FY2027/28 buyout term sheet stating operating window, currency, hurdle, contracted commercial rates, fixed amortization, and stop-loss treaty terms",
                "pulled": "2027-05-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["facility_daily_csv"]: {
                "covers": "May 2021 to April 2027 daily revolving commercial factoring lines, drawn amounts, and daily fee accruals across 18 accounts",
                "pulled": "2027-05-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["import_lc_csv"]: {
                "covers": "May 2021 to April 2027 documentary trade letter-of-credit contract schedule with issue dates, expiry dates, CAD face values, currencies, and statuses",
                "pulled": "2027-05-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["fy28_lc_plan_csv"]: {
                "covers": "FY2027/28 planned revolving limits, scheduled documentary LC commitments, pipeline factoring demand, and annualized fee rates for all three buyout structures",
                "pulled": "2027-05-10",
                "source": SOURCE,
                "license": LIC,
            },
            F["monthly_funded_csv"]: {
                "covers": "May 2021 to April 2027 program factored volumes, daily sales volume, average funded receivables books, contractual DSO days, and buyer counts across 24 programs",
                "pulled": "2027-05-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["shipment_lots_csv"]: {
                "covers": "May 2021 to April 2027 daily program billing settlement batches recording enrolled trade lanes, billed lot counts, batch CAD face amounts, and invoice counts",
                "pulled": "2027-05-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["fy28_lot_plan_csv"]: {
                "covers": "FY2027/28 contracted trade lanes, billing-lot sizes, daily factored volume, and annual funding carry rates for all three buyout structures",
                "pulled": "2027-05-10",
                "source": SOURCE,
                "license": LIC,
            },
            F["obligor_loss_csv"]: {
                "covers": "Q1 2021 to Q1 2027 settled historical debtor-quarter loss records grouped by underwriting pool and sector with insured exposure and realized loss rates",
                "pulled": "2027-05-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["fy28_treaty_csv"]: {
                "covers": "FY2027/28 aggregate quarterly stop-loss insurance coverage schedule stating annual insured exposures, quarterly pool debtor counts, and deductible attachment rates",
                "pulled": "2027-05-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["ic_thread_txt"]: {
                "covers": "May 2027 internal Investment Committee coordination emails covering vote logistics, archive close sign-off, and Term Sheet release",
                "pulled": "2027-05-13",
                "source": SOURCE,
                "license": LIC,
            },
            F["pro_forma_xlsx"]: {
                "covers": "FY2027/28 pro forma commercial summary workbook tabulating fixed acquisition amortizations, contracted fee and carry rates, line plans, and insurance terms",
                "pulled": "2027-05-12",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_corra_csv"]: {
                "covers": "May 2021 to April 2027 Bank of Canada CORRA overnight and Government of Canada benchmark yield curve and CAD/USD exchange rate reference series",
                "pulled": "2027-05-03",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_staffing_csv"]: {
                "covers": "January 2024 to April 2027 Montreal and Toronto back-office operations staffing headcount, ticket counts, SLA hours, and overtime expenditure log",
                "pulled": "2027-05-04",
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
