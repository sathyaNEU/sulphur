#!/usr/bin/env python3
"""task34/generator/metadata.py: Write task34/metadata.json outside target/ with per-file
source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms.
Zero graded figures and zero method or author vocabulary (leak.py sweep 13 clean).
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
            "Allocating the SEK 900 million 2027 SME credit-expansion budget of Svealand Kredit- och "
            "Handelsbank AB in three equal SEK 300 million sleeves across seven Swedish regional "
            "commercial desks under SKH-CRD-2027"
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
            "400.0", "459.5", "507.1", "534.6", "590.8", "621.8", "784.6",
        ],
        "field_terms": [
            "Svealand", "SKH-CRD-2027", "SEK", "LGD", "PD", "SME", "SPV", "UC",
            "LTV", "DSCR", "IRB", "Nordic", "Uppsala", "Linkoping", "Malmo",
            "Umea", "Orebro", "Jonkoping", "Karlstad",
        ],
        "files": {
            F["standard_pdf"]: {
                "covers": "Binding commercial credit governance standard SKH-CRD-2027 establishing regional desk perimeter, SEK 900M equal-sleeve allocation rule, net credit spread formula, and sub-book default definitions",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["closeout_pdf"]: {
                "covers": "Operational year-end 2026 Regional Corporate Banking memorandum summarizing historical realized regional default rates and year-end exposure counts alphabetically",
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["audit_txt"]: {
                "covers": "Internal credit audit correspondence confirming the 31 December 2026 books-close date, 12 January 2027 archive freeze, policy version sign-off, and Board deliverable timetable",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["params_xlsx"]: {
                "covers": "Approved 2027 regional net lending margins, sub-book weights and LGDs (APPROVED_2027), superseded 2026 draft schedule (DRAFT_2026), 2027 working-capital cohort counts, and regional desk crosswalk",
                "pulled": "2026-12-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["wc_waves_csv"]: {
                "covers": "2022 to 2026 loan-level SME working-capital origination ledger with UC credit tier, standardized credit score, equity ratio, origination date, and realized 12-month default flag",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["wc_universe_csv"]: {
                "covers": "31 December 2026 regional SME commercial deposit universe counts by region and UC credit tier across legacy banked, 2022 to 2026 originated, and unbanked segments",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["wc_unbanked_csv"]: {
                "covers": "31 December 2026 account-level roster of unbanked eligible Swedish SME commercial deposit clients with UC tier, standardized UC score, equity ratio, and average deposit balance",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["macro_csv"]: {
                "covers": "Quarterly and annual Swedish SME credit-stress macroeconomic index from 2022 through 2026 alongside the approved 2027 neutral policy baseline",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["tl_hist_csv"]: {
                "covers": "2022 to 2025 closed annual cohort panel of active SME term loans with quarterly internal credit grades G1 through G4 and realized next-12-month default indicator",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["tl_2026_csv"]: {
                "covers": "31 December 2026 active SME term-loan portfolio across seven regional desks recording 2026 Q1 through Q4 quarterly internal credit grades",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["cre_hist_csv"]: {
                "covers": "2022 to 2025 closed annual panel of Swedish commercial real estate SPV credit exposures with parent holding-group linkage, LTV, DSCR, own maturity flag, and realized 12-month default indicator",
                "pulled": "2027-01-09",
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
                "pulled": "2027-01-09",
                "source": SOURCE,
                "license": LIC,
            },
            F["cre_maturity_csv"]: {
                "covers": "Quarterly consolidated bank syndicate and Nordic corporate bond debt maturity schedule by parent holding group across eight forward quarters for each year-end snapshot",
                "pulled": "2027-01-10",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_branch_csv"]: {
                "covers": "Year-end 2026 regional branch commercial and operations headcount, leased office area in square meters, annual premises costs, and lease expiry quarters",
                "pulled": "2027-01-12",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_mortgage_xlsx"]: {
                "covers": "2026 Swedish retail residential home-loan arrears benchmark by region and consumer mortgage LTV band",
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
