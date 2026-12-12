#!/usr/bin/env python3
"""task34/generator/metadata.py: Write task34/metadata.json outside target/ with per-file
source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms.
Zero graded figures, zero threshold numbers, and zero method or author vocabulary.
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
    "Generated deterministically by the Svealand Kredit- och Handelsbank AB Swedish regional "
    "SME commercial lending portfolio process simulator (no external or public downloads)."
)
LIC = "proprietary, internal banking credit risk governance and commercial lending simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            f"Allocating the SEK 900 million 2027 SME credit-expansion budget of {WD.ORG_NAME} "
            f"in three equal SEK 300 million sleeves across seven Swedish regional commercial desks "
            f"under {WD.BRIEF_CODE}"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["csv"],
            WD.GOLDEN_FILES["xlsx"],
            WD.GOLDEN_FILES["pptx"],
        ],
        "distractor_files": [WD.FILES[k] for k in WD.DISTRACTOR_KEYS],
        "stated_inputs": [
            "2022", "2023", "2024", "2025", "2026", "2027",
            "3", "7", "12", "100", "200", "200.0", "300", "300.0", "900", "900.0",
            "0.00", "0.30", "0.35", "0.56", "0.60", "0.65",
            "16.80", "21.00", "22.75",
            "391.2", "448.7", "491.1", "505.0", "603.9", "623.2", "753.7",
        ],
        "field_terms": [
            "Svealand", WD.BRIEF_CODE, "SEK", "LGD", "PD", "SME", "SPV", "UC",
            "LTV", "DSCR", "Nordic", "Skatteverket", "Uppsala", "Linkoping", "Malmo",
            "Umea", "Orebro", "Jonkoping", "Karlstad",
        ],
        "files": {
            F["brief_pdf"]: {
                "covers": f"Board credit allocation brief {WD.BRIEF_CODE} stating regional desk perimeter, budget placement rule, net credit spread identity, sub-book default definitions, and required deliverables",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["review_pdf"]: {
                "covers": "Operational year-end 2026 Regional Corporate Banking review summarizing historical realized regional default percentages and active facility counts alphabetically",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["params_xlsx"]: {
                "covers": "Approved 2027 regional net lending margins, commercial sub-book weights and LGDs, and baseline 2027 allocation parameters",
                "pulled": "2026-12-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["wc_closed_csv"]: {
                "covers": "2022 to 2025 year-end SME working-capital overdraft snapshots recording committed limits, year-end net drawn balances, credit scores, equity ratios, and next-year default status",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["wc_active_csv"]: {
                "covers": "31 December 2026 performing SME working-capital overdraft facilities across seven Swedish regional commercial desks",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["wc_flows_csv"]: {
                "covers": "2022 to 2026 dated commercial operating-account clearing entries recording supplier settlements, tax remittances, and customer operating receipts in SEK",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["macro_csv"]: {
                "covers": "Quarterly and annual Swedish SME credit-stress macroeconomic index from 2022 through 2026 alongside the approved 2027 neutral baseline",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["tl_hist_csv"]: {
                "covers": "2022 to 2025 annual cohort panel of active SME term loans recording quarterly internal credit grades G1 through G4 and realized next-year default status",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["tl_2026_csv"]: {
                "covers": "31 December 2026 active SME term-loan portfolio across seven regional desks recording 2026 Q1 through Q4 quarterly internal credit grades",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["cre_hist_csv"]: {
                "covers": "2022 to 2025 annual panel of Swedish commercial real estate SPV credit exposures with parent holding-group linkage, LTV, DSCR, own maturity indicator, and next-year default status",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["cre_book26_csv"]: {
                "covers": "31 December 2026 performing commercial real estate SPV loan book with parent holding-group identifiers, LTV, DSCR, and 2027 own-SPV maturity indicator",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["cre_parents_csv"]: {
                "covers": "2022 to 2026 year-end Swedish commercial property holding-group register recording consolidated property assets and liquidity capacity in SEK millions",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["cre_maturity_csv"]: {
                "covers": "Quarterly consolidated bank syndicate and Nordic corporate bond debt maturity schedule by parent holding group across eight forward quarters for each year-end snapshot",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_branch_csv"]: {
                "covers": "Year-end 2026 regional branch commercial and operations headcount, leased office area in square meters, annual premises costs, and lease expiry quarters",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_mortgage_xlsx"]: {
                "covers": "2026 Swedish retail residential home-loan arrears benchmark by region and consumer mortgage LTV band",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["cutover_txt"]: {
                "covers": "Internal Credit Risk Validation operational correspondence confirming year-end archive extraction and 12 January 2027 data-room freeze logistics",
                "pulled": "2027-01-12",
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
