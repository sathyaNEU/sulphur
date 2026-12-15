#!/usr/bin/env python3
"""Write task4/metadata.json with full file provenance, pull dates, licenses,
distractor declarations, and as-of date. Strictly leak-free: names no estimation
method and no graded figure.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


def write_metadata():
    payload = {
        "task": "task4",
        "architecture": 16,
        "domain": "general-statistics-data-science",
        "subdomain": "regression-classification-model-diagnostics",
        "objective": "forecasting",
        "organization": "Stichting Rijnwaard Statistiek",
        "geography": "Netherlands (Utrecht)",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "decision": "Select the 2027 RASE-4 monitoring rule profile across Gate_Cls, Gate_Nov, Gate_Tail and the overarching Systemic Reserve Escalation Dial under Monitoring Rule Standard MRS-2027.",
        "deliverables": [
            "rijnwaard_monitoring_rule_2027.json",
            "rijnwaard_statistical_calibration_2027.xlsx"
        ],
        "distractor_files": [
            "clearing_latency_sla_2026.csv",
            "participant_fee_tiers_2026.xlsx"
        ],
        "stated_inputs": {
            "as_of_date": "2026-12-31",
            "rollout_date": "2027-01-01",
            "primary_velocity_feature": "VEL_SIG_01",
            "expansion_multiples": [2.0, 3.0],
            "marginal_tail_level": 0.0002,
            "planned_windows_2027": 1000000
        },
        "field_terms": [
            "RASE-4",
            "MRS-2027",
            "Gate_Cls",
            "Gate_Nov",
            "Gate_Tail",
            "Dial_Sys",
            "VEL_SIG_01",
            "SEPA_INST",
            "TARGET2_NL",
            "bp100"
        ],
        "files": {
            "benchmark_cohort_2026.csv": {
                "source": "Stichting Rijnwaard Statistiek RASE-4 Model Validation Warehouse (synthetic process simulation)",
                "pull_date": "2026-12-30",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "spreadsheet",
                "description": "Year-end labelled and provisional scoring cohort extract across 544 deployed standardized indicators."
            },
            "signature_event_log_2026.csv": {
                "source": "Stichting Rijnwaard Statistiek RASE-4 Clearing Event Bus (synthetic process simulation)",
                "pull_date": "2026-12-31",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "spreadsheet",
                "description": "Full-year 2026 anomaly-signature event log spanning production and shadow replay streams."
            },
            "dual_channel_stress_telemetry.sqlite": {
                "source": "Stichting Rijnwaard Statistiek Clearing Stress Historian (synthetic process simulation)",
                "pull_date": "2026-12-31",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "database",
                "description": "Two-year paired dual-channel clearing stress window database covering 2025 v1 and 2026 v2 schemas."
            },
            "signature_crosswalk_2026.tsv": {
                "source": "Stichting Rijnwaard Statistiek Schema Operations Registry (synthetic)",
                "pull_date": "2026-12-20",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "spreadsheet",
                "description": "Legacy pre-v4 signature prefix to canonical 8-character code crosswalk."
            },
            "feature_registry_2026.json": {
                "source": "Stichting Rijnwaard Statistiek Feature Governance Service (synthetic)",
                "pull_date": "2026-12-28",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "code",
                "description": "JSON registry of all 544 deployed RASE-4 standardized predictors and block memberships."
            },
            "monitoring_dial_schedule_2027.xlsx": {
                "source": "Stichting Rijnwaard Statistiek Supervisory Methodology Panel (synthetic)",
                "pull_date": "2026-12-18",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "spreadsheet",
                "description": "Multi-sheet monitoring dial threshold register holding ratified December 2026 parameters and superseded Q2 draft."
            },
            "MRS-2027_monitoring_rule_standard.pdf": {
                "source": "Stichting Rijnwaard Statistiek Supervisory Methodology Panel (synthetic)",
                "pull_date": "2026-12-18",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "text",
                "description": "Authoritative Monitoring Rule Standard MRS-2027 (Rev. 2) governing 2027 RASE-4 calibration."
            },
            "rase4_retrospective_review_2025.pdf": {
                "source": "Stichting Rijnwaard Statistiek Statistical Infrastructure Group (synthetic)",
                "pull_date": "2026-03-19",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "text",
                "description": "Retrospective 2025 operations review archived as non-binding historical context."
            },
            "rase4_deployment_notes_2026.txt": {
                "source": "Stichting Rijnwaard Statistiek Data Platform Operations (synthetic)",
                "pull_date": "2026-12-22",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "text",
                "description": "2026 engineering release notes recording schema unit cutover, deduplication precedence, and stream tagging."
            },
            "governance_correspondence_dec2026.txt": {
                "source": "Stichting Rijnwaard Statistiek Monitoring Governance Archive (synthetic)",
                "pull_date": "2026-12-21",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "text",
                "description": "December 2026 governance correspondence confirming ratified schedule authority and 2027 window volume."
            },
            "clearing_latency_sla_2026.csv": {
                "source": "Stichting Rijnwaard Statistiek Network Gateway Telemetry (synthetic distractor)",
                "pull_date": "2026-12-29",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "spreadsheet",
                "description": "Monthly message latency SLA telemetry across 18 Dutch clearing gateway nodes."
            },
            "participant_fee_tiers_2026.xlsx": {
                "source": "Stichting Rijnwaard Statistiek Clearing Administration (synthetic distractor)",
                "pull_date": "2026-11-12",
                "license": "CC-BY-4.0 (internal synthetic statistical archive)",
                "category": "spreadsheet",
                "description": "2026 interbank clearing participant fee tiers and rebate schedule."
            }
        }
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
    print(f"metadata.py: wrote {out}")
    return out


if __name__ == "__main__":
    write_metadata()
