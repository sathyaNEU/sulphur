#!/usr/bin/env python3
"""Write task4/metadata.json (outside target/) with full provenance, pull dates, licenses, and distractors.

Never names any statistical method, estimator, or graded figure (leak.py sweep 13).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


def write_metadata():
    meta = {
        "task": "task4",
        "architecture": 17,
        "as_of": "2026-12-31",
        "organization": "Rheinbogen Analytics AG",
        "jurisdiction": "Basel, Switzerland",
        "currency": "CHF",
        "decision": "Authorize one mutually exclusive 2027 KRONOS-7 deployment blueprint (BP-1 through BP-8) under Platform Expansion Policy PEP-2027",
        "deliverables": [
            "rheinbogen_2027_blueprint_decision.pptx",
            "rheinbogen_2027_statistical_audit.xlsx",
        ],
        "distractor_files": [
            "api_gateway_latency_2026.csv",
            "vendor_license_schedule_2026.xlsx",
        ],
        "stated_inputs": {
            "policy_standard": "PEP-2027_platform_expansion_policy.pdf",
            "blueprint_schedule": "deployment_blueprints_2027.xlsx (Ratified_Nov2026)",
            "effective_date": "2027-01-01",
            "activity_reference_params": {"shift": 1.0, "eta_ref": 2.5, "mu_0": 2.0, "horizon_quarters": 5},
        },
        "field_terms": [
            "KRONOS-7",
            "PEP-2027",
            "Gate_Scale",
            "Gate_Load",
            "Gate_Fabric",
            "TRANCHE_1",
            "TRANCHE_2",
            "R^2_pop",
            "sigma_irred",
            "M_5q",
            "E_within",
            "E_between",
        ],
        "files": {
            "labeled_benchmark_2026.csv": {
                "source": "KRONOS-7 QA Benchmark Export (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-29",
                "license": "Proprietary internal institutional telemetry extract (CC0-1.0 for benchmark redistribution)",
                "how_made": "Generated from operational scoring benchmark process with QA staging and revision timestamps",
            },
            "production_feature_stream_2026.csv": {
                "source": "KRONOS-7 Production Telemetry Feature Stream (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-30",
                "license": "Proprietary internal institutional telemetry extract (CC0-1.0 for benchmark redistribution)",
                "how_made": "Generated from 2026 unlabeled 460-feature telemetry stream process",
            },
            "account_activity_panel_2026.csv": {
                "source": "KRONOS-7 Quarterly Account Activity Ledger (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-31",
                "license": "Proprietary internal operational ledger extract (CC0-1.0 for benchmark redistribution)",
                "how_made": "Generated from quarterly institutional partner activity process with staging and restatement sequences",
            },
            "core_interaction_graph_2026.tsv": {
                "source": "KRONOS-7 Core Partner Interconnect Archive (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-30",
                "license": "Proprietary internal network topology extract (CC0-1.0 for benchmark redistribution)",
                "how_made": "Generated from active and decommissioned core partner interconnect records",
            },
            "partner_onboarding_2026.sqlite": {
                "source": "KRONOS-7 2027 Partner Onboarding & Probe Store (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-30",
                "license": "Proprietary internal provisioning database (CC0-1.0 for benchmark redistribution)",
                "how_made": "Generated from 2026 partner directory, 2027 tranche schedules, and onboarding handshake probe logs",
            },
            "deployment_blueprints_2027.xlsx": {
                "source": "Executive Capacity Allocation Committee Blueprint Register (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-11-25",
                "license": "Internal governance schedule (CC0-1.0 for benchmark redistribution)",
                "how_made": "Multi-sheet Excel schedule holding ratified November 2026 blueprints and archived July 2026 draft",
            },
            "PEP-2027_platform_expansion_policy.pdf": {
                "source": "Executive Capacity Allocation Committee Policy Office (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-11-24",
                "license": "Internal governance policy (CC0-1.0 for benchmark redistribution)",
                "how_made": "Word-exported PDF via LibreOffice Writer specifying PEP-2027 scope, estimands, and blueprint rules",
            },
            "kronos7_2025_capacity_review.pdf": {
                "source": "Platform Capacity Operations (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-02-19",
                "license": "Internal retrospective operations report (CC0-1.0 for benchmark redistribution)",
                "how_made": "Word-exported PDF via LibreOffice Writer summarizing historical 2025 infrastructure utilization",
            },
            "kronos7_changelog_2026.txt": {
                "source": "Platform Engineering Changelog (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-21",
                "license": "Internal engineering changelog (CC0-1.0 for benchmark redistribution)",
                "how_made": "Plain-text 2026 platform deployment changelog covering operational releases and archive conventions",
            },
            "allocation_correspondence_dec2026.txt": {
                "source": "Internal Governance Email Archive (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-14",
                "license": "Internal institutional correspondence (CC0-1.0 for benchmark redistribution)",
                "how_made": "Plain-text email thread confirming Ratified_Nov2026 schedule authority and 2025 review scope",
            },
            "api_gateway_latency_2026.csv": {
                "source": "Edge Network Operations Telemetry (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-28",
                "license": "Internal operations monitoring extract (CC0-1.0 for benchmark redistribution)",
                "how_made": "Generated monthly European/Swiss PoP RPC latency percentiles across 16 regional gateways",
            },
            "vendor_license_schedule_2026.xlsx": {
                "source": "IT Procurement & Software Asset Register (Rheinbogen Analytics AG, Basel)",
                "pull_date": "2026-12-11",
                "license": "Internal procurement schedule (CC0-1.0 for benchmark redistribution)",
                "how_made": "Excel schedule of 2026 third-party infrastructure and cloud software license tiers",
            },
        },
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"metadata.json written to {out_path}")


if __name__ == "__main__":
    write_metadata()
