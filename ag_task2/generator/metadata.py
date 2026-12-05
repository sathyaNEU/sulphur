"""Write ag_task2/metadata.json outside target/: provenance, as_of date, stated inputs, and unlabelled distractors."""
import json

import docs
import pack as PK


def write(path):
    F = PK.FILES
    DF = docs.FILES
    sim_src = (
        "generated deterministically by the build's Austrian provincial statistical business-register simulator "
        "(Landesamt Steiermark-Nord, seed 2022; synthetic data)"
    )
    meta = {
        "task": "ag_task2",
        "as_of": PK.AS_OF,
        "organisation": "Landesamt Steiermark-Nord (fictional Austrian provincial statistical office in Graz, Styria)",
        "decision": "2027 Official Active Enterprise Register counts and Municipal Economic Grant Tier assignments across seven Styrian districts under Standard STMK-REG-2027",
        "deliverables": [
            "a workbook",
            "a slide deck",
            "a CSV",
        ],
        "stated_inputs": [
            "7000",
            "7,000",
            "10000",
            "10,000",
            "2026",
            "2027",
            "2022-2025",
            "STMK-REG-2027",
        ],
        "distractor_files": [
            F["dist_tour"],
            F["dist_tax"],
            DF["fleet"],
        ],
        "files": {
            F["court"]: {
                "covers": "2026 Commercial Court business register filings across incorporation cohorts including active year-end snapshots and superseded mid-year draft amendments",
                "pulled": "2027-01-08",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["canvass"]: {
                "covers": "2026 partial area-frame postal-block field canvass physical inspection records across Styrian districts",
                "pulled": "2027-01-09",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["cand"]: {
                "covers": "2026 unkeyed cross-register enterprise candidate pairs matched on surname soundex, trade sector, and postal prefix with industrial-park zone and auxiliary conflict markers",
                "pulled": "2027-01-11",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["ver_fb"]: {
                "covers": "2026 verified national commercial-ID cross-register duplicate pairs with auxiliary identifier conflict flags",
                "pulled": "2027-01-11",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["unlk"]: {
                "covers": "2026 unlinked distinct enterprise comparison pairs stratified by district and industrial-park zone",
                "pulled": "2027-01-11",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["tr_hist"]: {
                "covers": "2022-2025 longitudinal social-security payroll dormancy-to-next-year reactivation transition archive across sectors and districts",
                "pulled": "2027-01-07",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["dorm26"]: {
                "covers": "Year-end 2026 temporarily dormant social-security payroll enterprise pool by district, sector, prior spells, and dormancy duration",
                "pulled": "2027-01-10",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["xwalk"]: {
                "covers": "Official municipal statistical district crosswalk mapping legacy ST- codes to canonical seven-district identifiers and NUTS-3 codes",
                "pulled": "2025-06-12",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["lic_sum"]: {
                "covers": "Published 2026 district summary of raw Commercial Court filings, municipal trade licenses, and year-end dormant payroll counts",
                "pulled": "2027-01-12",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["macro_xlsx"]: {
                "covers": "2027 provincial district economic outlook containing projected new incorporations, district macro demand growth indices, and grant tier thresholds",
                "pulled": "2027-01-14",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            DF["standard"]: {
                "covers": "Governing Official Register Standard STMK-REG-2027 defining register identity, grant thresholds, and portal filing schema",
                "pulled": "2026-11-20",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            DF["brief"]: {
                "covers": "Provincial statistical bulletin detailing territorial profiles and the 2027 budget appropriation publication schedule",
                "pulled": "2027-01-11",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["dist_tour"]: {
                "covers": "2026 monthly Styrian district tourist arrivals and overnight bed-night statistics",
                "pulled": "2027-01-13",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            F["dist_tax"]: {
                "covers": "2026 quarterly municipal property tax and local administrative fee receipts by district",
                "pulled": "2027-01-12",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
            DF["fleet"]: {
                "covers": "2026 provincial commercial light van and heavy freight vehicle fleet registration summary",
                "pulled": "2027-01-06",
                "license": "proprietary, fictional organisation",
                "source": sim_src,
            },
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
