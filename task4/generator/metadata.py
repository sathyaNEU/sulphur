#!/usr/bin/env python3
"""
metadata.py -- Writes task4/metadata.json with complete provenance, licenses,
as_of date, distractor list, stated_inputs, and field_terms (zero method or
answer leaks) for Architecture 19.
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
        ("adaptive_risk_monitor_2026.csv", "MERIDIAN-9 Adaptive Risk Telemetry Collector", "Event-driven continuous-time risk monitor readings across 2026 clearing streams"),
        ("clearing_stream_registry_2026.json", "MERIDIAN-9 Clearing Stream Governance Catalog", "Active, test, and decommissioned clearing stream roster and 160-hour window metadata"),
        ("buffered_settlement_load_2026.csv", "MERIDIAN-9 Clearing Buffer Gateway", "Consecutive 15-minute buffered clearing-load telemetry across 2026 production intervals"),
        ("clearing_buffer_audit_2026.sqlite", "MERIDIAN-9 Buffer Settlement Audit Store", "Interval-level finalized and superseded preliminary clearing-load restatements plus clearing hub reference table"),
        ("meridian9_changelog_2026.txt", "MERIDIAN-9 Platform Engineering", "2026 release changelog documenting run revision logging, duplicate packet semantics, August deci-CU scale cutover, and audit versioning"),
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
            "2.00", "2.95", "5.40", "7.75", "5.0", "7.5", "0.0089", "8900", "8,900", "178.0", "178",
            "20000", "20,000", "160", "160.0", "1.40", "405.0", "405", "15", "10", "10.0", "60",
            "128.0", "122.0", "116.0", "112.0", "2026", "2027", "164", "22", "1.80", "2.50", "4.20", "6.10", "0.0078", "7800", "7,800",
        ],
        "field_terms": [
            "meridian", "sap-2027", "yarra", "melbourne", "compute", "standby",
            "adaptive", "stream", "risk", "buffer", "buffered", "unbuffered", "burst", "settlement",
            "breach", "excess", "reserve", "containment", "posture", "clearing",
            "telemetry", "provisional", "ratified", "postmortem", "tariff", "restatement",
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
