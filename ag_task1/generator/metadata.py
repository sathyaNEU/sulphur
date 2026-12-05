"""Write ag_task1/metadata.json outside target/: provenance, as_of date, stated inputs, and unlabelled distractors."""
import json

import docs
import pack as PK


def write(path):
    F = PK.FILES
    DF = docs.FILES
    sim_src = (
        "generated deterministically by the build's Swiss/European CCP clearing and treasury simulator "
        "(Limmat Clearing & Treasury AG, seed 1011; synthetic data)"
    )
    meta = {
        "task": "ag_task1",
        "as_of": PK.AS_OF,
        "organisation": "Limmat Clearing & Treasury AG (fictional institutional derivatives clearing member in Zurich, Switzerland)",
        "decision": "2027 5-day ES95 stress liquidity reserves (CHF M) and credit-line renewal dispositions across six client clearing books under Policy LCT-LR-2027",
        "deliverables": [
            "a workbook",
            "a CSV",
        ],
        "stated_inputs": [
            "35.0",
            "60.0",
            "44.0",
            "240.0",
            "1.18",
            "13",
            "2026",
            "2027",
            "5-day",
            "ES95",
        ],
        "distractor_files": [
            F["dist_rwa"],
            F["dist_swift"],
            DF["fees"],
        ],
        "files": {
            F["calls"]: {
                "covers": "2026 hourly sub-account gross CCP variation-margin call outflows and mark-to-market return notices",
                "pulled": "2027-01-04",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["eod"]: {
                "covers": "2026 daily end-of-day (17:00 CET) netted variation-margin cash settlements by clearing book",
                "pulled": "2027-01-04",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["snaps"]: {
                "covers": "2026 twice-daily (11:00 and 15:00 CET) verified treasury pool uncollected variation-margin balances",
                "pulled": "2027-01-05",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["vol"]: {
                "covers": "2026 daily Swiss/European market volatility stress index and weekly Friday haircut-valuation schedule dates",
                "pulled": "2027-01-04",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["xwalk"]: {
                "covers": "Clearing sub-account to book crosswalk including legacy ACCT- identifiers after the July 2025 settlement migration",
                "pulled": "2026-10-14",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["pledge"]: {
                "covers": "Pledged collateral bond inventory across active clearing-pool ISINs and superseded quarterly draft schedules",
                "pulled": "2027-01-06",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["hier"]: {
                "covers": "Dated corporate parent-guarantee hierarchy linking issuing subsidiaries and funding SPVs to ultimate parent groups",
                "pulled": "2027-01-06",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["gfin"]: {
                "covers": "Standalone issuer and ultimate parent guarantor consolidated leverage, credit ratings, and equity buffers as of year-end 2026",
                "pulled": "2027-01-07",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["gbeta"]: {
                "covers": "Normalized six-factor macro risk sensitivity vectors for ultimate parent guarantors and client clearing books",
                "pulled": "2027-01-07",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["hc_hist"]: {
                "covers": "2026 weekly Friday observed clearinghouse collateral haircuts across pledged ISINs",
                "pulled": "2027-01-05",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["lots"]: {
                "covers": "2026 daily omnibus cross-margin pool lot allocations distinguishing encumbered delivery, IMM, and auction lots from free pool headroom",
                "pulled": "2027-01-05",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["offset"]: {
                "covers": "2026 daily book-level gross variation-margin demand and realized omnibus cross-margin offset ratios",
                "pulled": "2027-01-05",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["deliv"]: {
                "covers": "2026 and 2027 scheduled exchange physical-delivery, sovereign-auction, and quarterly IMM roll encumbrance windows",
                "pulled": "2026-12-18",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["sched_xlsx"]: {
                "covers": "2027 client clearing book schedule parameters (notional multipliers, schedule weights, projected collateral MV, stress VM demand) and Policy macro parameters",
                "pulled": "2027-01-09",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            DF["policy"]: {
                "covers": "Governing Policy LCT-LR-2027 defining reserve equations, renewal tier thresholds, and filing register schema",
                "pulled": "2026-11-15",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            DF["brief"]: {
                "covers": "Operational briefing summarizing existing 2026 committed facilities and 2027 syndicate renewal calendar",
                "pulled": "2027-01-08",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["dist_rwa"]: {
                "covers": "2026 quarterly Basel III credit, market, and CVA risk-weighted assets summary by clearing book",
                "pulled": "2027-01-07",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["dist_swift"]: {
                "covers": "2026 SWIFT gateway MT202 acknowledgment latency statistics by session block",
                "pulled": "2027-01-08",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            DF["fees"]: {
                "covers": "2026 exchange clearing transaction and securities custody fee tariff schedule",
                "pulled": "2026-02-19",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
