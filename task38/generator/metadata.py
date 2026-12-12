#!/usr/bin/env python3
"""task38/generator/metadata.py: Write task38/metadata.json outside target/ (Architecture v3)
with source, pull date, license, distractor_files, stated_inputs, and field_terms
(zero golden figures or author vocabulary).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def write_metadata():
    sim_source = (
        "Generated deterministically by the CoralPay Instant Clearing Pty Ltd Australian NPP "
        "real-time wallet clearing, endpoint compliance audit, and customer dispute operations "
        "simulator (no external or public downloads)."
    )
    sim_license = "proprietary, internal Australian NPP payments risk and AML operations simulation"

    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "Selecting CoralPay Instant Clearing Pty Ltd's least-disruptive FY2027/28 NPP real-time "
            "AML monitoring rule keeping projected annual unmitigated illicit outflows below the "
            "AUD 50 million safeguarding ceiling under Board Risk Committee Minute CP-RC-FY28-04, "
            "or initiating an emergency platform throttle if none qualifies."
        ),
        "deliverables": [
            WD.GOLDEN_FILES["csv"],
            WD.GOLDEN_FILES["pptx"],
        ],
        "distractor_files": list(WD.DISTRACTOR_FILES),
        "stated_inputs": [
            "2024",
            "2025",
            "2026",
            "2027",
            "2028",
            "30",
            "50",
            "50.0",
            "50.00",
            "52",
            "156",
            "160",
            "640",
            "1500",
            "1,500",
            "6000",
            "6,000",
            "5000",
            "5,000",
            "20000",
            "20,000",
            "18400",
            "18,400",
            "24800",
            "24,800",
            "33500",
            "33,500",
            "46200",
            "46,200",
        ],
        "field_terms": [
            "CoralPay",
            "NPP",
            "Osko",
            "PayID",
            "AML",
            "pKYC",
            "ATO",
            "APP",
            "AUD",
            "CP-RC-FY28-04",
            "Barangaroo",
            "Docklands",
        ],
        "files": {
            WD.FILES["minute_pdf"]: {
                "covers": "Board Risk Committee Minute CP-RC-FY28-04 dated 30 June 2027 setting FY2027/28 evaluation scope, safeguarding ceiling, candidate rule order, and exposure layer definitions",
                "pulled": "2027-06-30",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["rule_json"]: {
                "covers": "FY2027/28 NPP real-time AML monitoring rule catalogue listing candidate rules, estimated annual alert budgets, rail velocity cap schedules, endpoint API screening schedules, and disputed transfer control efficiencies",
                "pulled": "2027-06-28",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["forecast_xlsx"]: {
                "covers": "FY2027/28 Treasury and Clearing Operations volume workbook covering projected active wallets per NPP rail, active commercial API endpoint counts, and rail dispute volume growth multipliers",
                "pulled": "2027-06-27",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["registry_csv"]: {
                "covers": "CoralPay monitored NPP digital-wallet registry spanning active FY2024/25 to FY2026/27 accounts alongside pre-FY25 closed wallets across all four wallet rails",
                "pulled": "2027-06-30",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["reviews_csv"]: {
                "covers": "FY2024/25 to FY2026/27 event-triggered perpetual-KYC wallet review export recording review timestamps, verified wallet status, annualised illicit outflow amounts, and trigger channels",
                "pulled": "2027-06-30",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["ep_audits_csv"]: {
                "covers": "FY2024/25 to FY2026/27 periodic forensic endpoint security audit log across 640 commercial API endpoints recording audit week dates, verified compromised-endpoint scam outflows, and audit team references",
                "pulled": "2027-06-29",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["ep_claims_csv"]: {
                "covers": "FY2024/25 to FY2026/27 continuous weekly commercial-endpoint claims and settlement ledger across 640 commercial endpoints and 156 clearing weeks recording total unauthorised claims, settled volume, and commercial billing disputes",
                "pulled": "2027-06-29",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["disputes_csv"]: {
                "covers": "FY2024/25 to FY2026/27 confirmed disputed NPP instant-transfer customer loss ledger across 6,000 clearing accounts recording claim dates, financial quarters, AUD amounts, and claimant-reported dispute categories",
                "pulled": "2027-06-30",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["auth_posture_csv"]: {
                "covers": "FY2024/25 to FY2026/27 quarterly authentication-platform operational posture telemetry across 6,000 clearing accounts recording cleared NPP turnover, legacy SMS session share, auth latency, MFA challenge counts, and registered devices",
                "pulled": "2027-06-30",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["gateway_csv"]: {
                "covers": "FY2024/25 to FY2026/27 monthly NPP clearing-gateway availability, Osko p99 latency, settled message volumes, and planned maintenance durations across all four rails",
                "pulled": "2027-06-30",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["office_csv"]: {
                "covers": "FY2026/27 daily Sydney and Melbourne operations-centre staff badge-in attendance, visitor passes, and meeting room utilisation log",
                "pulled": "2027-06-29",
                "source": sim_source,
                "license": sim_license,
            },
            WD.FILES["rebates_csv"]: {
                "covers": "FY2026/27 monthly NPP wholesale settlement scheme interchange fee rebates and liquidity sweep ledger across settlement corridors",
                "pulled": "2027-06-28",
                "source": sim_source,
                "license": sim_license,
            },
        },
    }
    out_path = os.path.join(WD.TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    print(f"Wrote {out_path} ({len(meta['files'])} files documented)")
    return out_path


if __name__ == "__main__":
    write_metadata()
