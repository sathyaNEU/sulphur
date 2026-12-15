#!/usr/bin/env python3
"""metadata.py: Writes task4/metadata.json (outside target/) with file provenance,
pull dates, license, as_of, distractor_files, stated_inputs, and field_terms.

Strictly zero graded figures and zero author/method vocabulary (passes leak.py sweep 13).
"""
import json
import os


def build_metadata(out_path):
    meta = {
        "task": "task4",
        "organization": "Aldercrest Statistical Systems Inc.",
        "location": "Toronto, Ontario, Canada",
        "platform": "AtlasForecast 4",
        "domain": "general-statistics-data-science",
        "subdomain": "resampling-simulation-monte-carlo-methods",
        "objective": "forecasting",
        "as_of": "2026-12-31",
        "as_of_utc": "2026-12-31T18:00:00Z",
        "decision_summary": "Determine which semi-annual 2027 and 2028 review checkpoints require an SLA reserve override rather than standard automated operation under PRG-2027.",
        "deliverables": [
            "aldercrest_governance_brief_2027_2028.pptx",
            "aldercrest_predictive_risk_model_2027_2028.xlsx",
        ],
        "distractor_files": [
            "ab_console_latency_experiment_2026.tsv",
            "api_token_rate_tiers_2026.json",
        ],
        "stated_inputs": [
            "12", "72", "12.5", "595", "700", "120", "180", "365", "545", "730",
            "1000", "1.35", "0.45", "0.10", "8.0", "36.0", "28.0", "6.0",
            "0.70", "0.75", "1.05", "195.0", "418.0", "470.0", "300.0",
            "5844", "5,844", "2924", "2,924", "2920", "2,920", "21600", "21,600",
        ],
        "field_terms": [],
        "license": "CC-BY-4.0 (original process simulation created for Aldercrest Statistical Systems Inc. case package)",
        "files": [
            {
                "file": "predictive_risk_governance_standard_PRG-2027.pdf",
                "category": "document",
                "source": "Aldercrest Quantitative Risk Governance (Janice Bailey)",
                "pull_date": "2026-12-18",
                "license": "CC-BY-4.0",
                "creation": "Exported from Word document via LibreOffice Writer (officepdf.py) with PRG-2027 valuation definitions and ceilings."
            },
            {
                "file": "surge_index_6h_2023_2026.db",
                "category": "database",
                "source": "AtlasForecast 4 Telemetry Store",
                "pull_date": "2026-12-31",
                "license": "CC-BY-4.0",
                "creation": "SQLite operational archive holding six-hourly platform surge index readings across pre-2025 v1 and post-2025 v2 ingestion tables."
            },
            {
                "file": "telemetry_release_changelog_2024_2026.json",
                "category": "structured",
                "source": "AtlasForecast 4 Data Infrastructure Engineering (Deborah Cox)",
                "pull_date": "2026-12-15",
                "license": "CC-BY-4.0",
                "creation": "JSON platform release log documenting five production engineering deployments including the January 1, 2025 telemetry storage cutover."
            },
            {
                "file": "submodel_calibration_matrix_2024_2026.csv",
                "category": "spreadsheet",
                "source": "AtlasForecast 4 Calibration Pipeline",
                "pull_date": "2026-12-30",
                "license": "CC-BY-4.0",
                "creation": "Wide CSV calibration residual extract across all active forecasting sub-models spanning finalized and superseded provisional extraction cycles."
            },
            {
                "file": "submodel_registry_2026.xlsx",
                "category": "spreadsheet",
                "source": "AtlasForecast 4 Data Infrastructure Engineering (Deborah Cox)",
                "pull_date": "2026-12-22",
                "license": "CC-BY-4.0",
                "creation": "Multi-sheet Excel register listing all active sub-models and the finalized calibration run calendar entries."
            },
            {
                "file": "baseline_drift_streams_2025_2026.csv",
                "category": "spreadsheet",
                "source": "AtlasForecast 4 Drift Settlement Ledger",
                "pull_date": "2026-12-31",
                "license": "CC-BY-4.0",
                "creation": "Daily stream-level baseline forecast deviation ledger across all active workload streams carrying initial and restated settlement vintages."
            },
            {
                "file": "horizon_exposure_schedule_2027_2028.xlsx",
                "category": "spreadsheet",
                "source": "Aldercrest Quantitative Operations (Sabrina Robbins)",
                "pull_date": "2026-12-19",
                "license": "CC-BY-4.0",
                "creation": "Multi-sheet Excel schedule containing the December 2026 board-ratified checkpoint parameters beside the superseded Q3 2026 draft."
            },
            {
                "file": "prior_cycle_model_review_2025.pdf",
                "category": "document",
                "source": "Aldercrest Quantitative Methodology Group (Charles Anderson)",
                "pull_date": "2026-02-12",
                "license": "CC-BY-4.0",
                "creation": "Exported from Word document via LibreOffice Writer (officepdf.py) summarizing realized FY2025 operating metrics."
            },
            {
                "file": "workload_stream_registry_2026.json",
                "category": "structured",
                "source": "Aldercrest Quantitative Operations (Sabrina Robbins)",
                "pull_date": "2026-12-28",
                "license": "CC-BY-4.0",
                "creation": "JSON register cataloging all active workload streams, client verticals, regions, SLA tiers, and operating windows."
            },
            {
                "file": "ab_console_latency_experiment_2026.tsv",
                "category": "spreadsheet",
                "source": "AtlasForecast 4 Web Console Engineering",
                "pull_date": "2026-11-19",
                "license": "CC-BY-4.0",
                "creation": "Tab-separated frontend UI pagination rendering latency experiment export (unrelated operational distractor)."
            },
            {
                "file": "api_token_rate_tiers_2026.json",
                "category": "structured",
                "source": "AtlasForecast 4 Platform Reliability Engineering (Carrie Moran)",
                "pull_date": "2026-10-07",
                "license": "CC-BY-4.0",
                "creation": "JSON enterprise API authentication token quota and CAD rate tier schedule (unrelated operational distractor)."
            },
            {
                "file": "sla_governance_correspondence_2026.txt",
                "category": "document",
                "source": "Platform Reliability Engineering and Governance Operations (Carrie Moran, Jasmin Rivera)",
                "pull_date": "2026-12-21",
                "license": "CC-BY-4.0",
                "creation": "Plain-text internal email correspondence confirming December 2026 schedule ratification and pre-2025 telemetry storage scale."
            }
        ]
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out_path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.abspath(os.path.join(here, "..", "metadata.json"))
    build_metadata(out)
    print("metadata.json written:", out)
