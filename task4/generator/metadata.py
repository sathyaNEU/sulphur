#!/usr/bin/env python3
"""
metadata.py -- Writes task4/metadata.json with complete provenance, licenses,
as_of date, distractor list, stated_inputs, and field_terms (zero method or
answer leaks).
"""
import json
from pathlib import Path

from pack import AS_OF, PACK_TIMESTAMPS


def write_metadata(task_dir):
    task_dir = Path(task_dir)
    file_entries = [
        ("SAP-2027_statistical_assurance_policy.pdf", "Yarra Predictive Systems Pty Ltd (Risk Assurance)", "Governing policy defining scope, archive eligibility, operational forecast targets, and rollout authorization rules"),
        ("deployment_tracks_2027.xlsx", "Yarra Predictive Systems Pty Ltd (Risk Governance)", "Ratified November 2026 compute posture and SLA reserve track boundaries alongside archived August provisional draft"),
        ("pipeline_cycle_profiles_2026.csv", "MERIDIAN-9 Compute Telemetry Collector", "Per-step compute-load observations across 2026 pipeline executions"),
        ("pipeline_registry_2026.tsv", "MERIDIAN-9 Run Lifecycle Registry", "Run status, revision history, hub assignment, standby overhead, and engine build log"),
        ("shadow_triple_scores_2026.csv", "MERIDIAN-9 Shadow Evaluation Harness", "Rotating 3-model shadow probability evaluations and settled anomaly indicators across 2026"),
        ("model_calibration_registry_2026.json", "MERIDIAN-9 Model Governance Catalog", "Active calibrated anomaly model metadata across M01 through M09"),
        ("batch_transaction_features_2026.csv", "MERIDIAN-9 Settlement Clearing Gateway", "Individual transaction covariates for 2026 settled settlement batches"),
        ("batch_settlement_audits_2026.sqlite", "MERIDIAN-9 Settlement Audit Store", "Batch-level finalized and superseded preliminary settlement exception counts plus clearing hub reference table"),
        ("scheduled_2027_stress_batches.csv", "MERIDIAN-9 2027 Stress Roster", "Transaction-level covariates for scheduled 2027 clearing stress batches"),
        ("meridian9_changelog_2026.txt", "MERIDIAN-9 Platform Engineering", "2026 release changelog documenting run revision logging, April probability scale cutover, and audit versioning"),
        ("governance_correspondence_nov2026.txt", "Yarra Predictive Systems Pty Ltd", "November 2026 governance sign-off correspondence confirming ratified schedule authority and review exclusions"),
        ("meridian8_2025_postmortem.pdf", "Yarra Predictive Systems Pty Ltd (Operations)", "Historical 2025 legacy MERIDIAN-8 capacity and incident retrospective"),
        ("compute_vendor_tariffs_2026.xlsx", "Yarra Predictive Systems Pty Ltd (Procurement)", "2026 Australian cloud compute vendor rate cards and reserved instance pricing"),
        ("support_ticket_queue_2026.csv", "Yarra Predictive Systems Pty Ltd (Service Desk)", "2026 operational clearing helpdesk ticket log across hubs"),
    ]

    meta = {
        "task": "task4",
        "domain": "general-statistics-data-science",
        "subdomain": "bayesian-modeling-posterior-inference",
        "objective": "forecasting",
        "as_of": AS_OF,
        "decision": "Authorize or hold the January 2027 MERIDIAN-9 settlement screening rollout under SAP-2027, and determine the applicable compute posture and SLA reserve tier.",
        "deliverables": [
            "yarra_2027_meridian9_mandate.json",
            "yarra_2027_meridian9_forecast.xlsx",
        ],
        "distractor_files": [
            "meridian8_2025_postmortem.pdf",
            "compute_vendor_tariffs_2026.xlsx",
            "support_ticket_queue_2026.csv",
        ],
        "stated_inputs": [
            "2.00", "2.95", "5.40", "7.75", "5.0", "7.5", "0.25", "250000", "250,000",
            "0.10", "10%", "0.09", "60", "45", "44", "75%", "84", "200", "128.0", "122.0", "116.0", "112.0",
            "100.0", "100", "2026", "2027", "164", "22", "1.80", "2.50", "4.20", "6.10", "0.22",
        ],
        "field_terms": [
            "meridian", "sap-2027", "yarra", "melbourne", "compute", "standby",
            "shadow", "brier", "capture", "anomaly", "settlement", "stress", "batch",
            "breach", "exception", "reserve", "containment", "posture", "clearing",
            "telemetry", "provisional", "ratified", "calibration", "postmortem", "tariff",
        ],
        "files": [
            {
                "name": name,
                "source": src,
                "pull_date": PACK_TIMESTAMPS[name].strftime("%Y-%m-%d"),
                "license": "CC0-1.0",
                "how_made": "Process-simulated operational extract generated deterministically for the MERIDIAN-9 2026 clearing archive",
                "description": desc,
            }
            for name, src, desc in file_entries
        ],
    }

    out_path = task_dir / "metadata.json"
    out_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


if __name__ == "__main__":
    write_metadata(Path(__file__).resolve().parent.parent)
    print("Wrote metadata.json")
