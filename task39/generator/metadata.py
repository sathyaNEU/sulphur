#!/usr/bin/env python3
"""task39/generator/metadata.py: Write task39/metadata.json outside target/ with per-file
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
    "Generated deterministically by the Rijnveld Spaar- en Handelsbank N.V. Dutch regional "
    "deposit-liquidity and ALM treasury process simulator (no external or public downloads)."
)
LIC = "proprietary, internal banking liquidity risk and ALCO treasury operations simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "Sizing discrete EUR 25 million standby covered-bond Level-1 HQLA liquidity tranches "
            "(if any) to pre-fund across seven Dutch regional deposit books of Rijnveld Spaar- en "
            "Handelsbank N.V. for the January 2027 severe liquidity stress under ALCO-LCR-2027"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["xlsx"],
            WD.GOLDEN_FILES["pptx"],
        ],
        "distractor_files": [WD.FILES[k] for k in WD.DISTRACTOR_KEYS],
        "stated_inputs": [
            "2022", "2023", "2024", "2025", "2026", "2027",
            "25", "25.0", "30", "31", "4", "5", "5.0", "5.5", "6", "7", "60", "75", "85", "90", "90.0",
            "100", "110", "115", "115.0", "260", "999", "1000", "1,000", "1249", "2.10", "0.30", "0.10", "0.48",
        ],
        "field_terms": [
            "Rijnveld", "ALCO", "LCR", "HQLA", "ALCO-LCR-2027", "EUR",
            "RCF", "CDS", "Euribor", "OIS", "IFRS",
        ],
        "files": {
            F["standard_pdf"]: {
                "covers": "Binding internal liquidity stress standard ALCO-LCR-2027 defining regional book perimeter, three liquidity channels, baseline reserve rules, and discrete EUR 25M standby tranche sizing",
                "pulled": "2026-12-15",
                "source": SOURCE,
                "license": LIC,
            },
            F["policy_xlsx"]: {
                "covers": "ALCO approved 2027 baseline Level-1 HQLA reserves (APPROVED_2027), superseded 2026 draft schedule (DRAFT_2026), legacy regional crosswalk, and 2027 corporate/retail stress horizon parameters",
                "pulled": "2026-12-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["scenario_csv"]: {
                "covers": "Approved January 2027 30-business-day severe-stress macro market and national wholesale desk sweep scenario schedule",
                "pulled": "2026-12-22",
                "source": SOURCE,
                "license": LIC,
            },
            F["sight_csv"]: {
                "covers": "2022 to 2026 daily regional sight-deposit pod net cash outflows and daily market liquidity indicators across Dutch provincial books",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["wholesale_csv"]: {
                "covers": "2022 to 2026 daily national wholesale institutional treasury desk sweep outflows across six vertical desks",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["corp_legacy_csv"]: {
                "covers": "2022 to 2024 weekly legacy treasury system corporate operational deposit balances by provincial code and sector pool",
                "pulled": "2025-01-14",
                "source": SOURCE,
                "license": LIC,
            },
            F["corp_sap_csv"]: {
                "covers": "2025 to 2026 weekly SAP ALM corporate operational deposit balances by regional book and client sector",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["corp_rcf_csv"]: {
                "covers": "2022 to 2026 weekly committed corporate revolving credit facility limits, drawn balances, gross drawdowns, repayments, and undrawn headroom",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["corp_bs_csv"]: {
                "covers": "31 December 2026 closing corporate operational deposit balances and post-renewal committed RCF limits and undrawn headroom per regional book",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["retail_summary_csv"]: {
                "covers": "2022 to 2026 monthly regional retail fixed-term deposit roll-forward summary covering active balances, maturities, withdrawals, early redemptions, and placements",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["retail_events_csv"]: {
                "covers": "2022 to 2026 customer-level retail fixed-term deposit lifecycle event register covering rollovers, maturity withdrawals, early redemptions, existing-client placements, and new-to-bank placements",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["retail_active_csv"]: {
                "covers": "31 December 2026 active retail fixed-term deposit tranche register by regional book and contractual maturity date",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_mortgage_csv"]: {
                "covers": "2022 to 2026 monthly Dutch residential mortgage portfolio prepayment and CPR tracking panel by province and LTV/NHG band",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_lease_xlsx"]: {
                "covers": "2027 regional retail and commercial branch network IFRS 16 lease obligations and annual occupancy rent schedule",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_it_pdf"]: {
                "covers": "2027 Treasury IT and core-banking platform capital budget allocation memorandum across technology workstreams",
                "pulled": "2026-11-27",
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
