"""Emit ag_task5/metadata.json recording data provenance, file inventory, and synthetic license."""
import json


def write(path):
    meta = {
        "task": "ag_task5",
        "domain": "human-factors-ergonomics",
        "subdomain": "workload-fatigue-shift-analysis",
        "analysis_type": "root-cause",
        "organisation": "Tasman Rail Operations Control",
        "jurisdiction": "Melbourne & Regional Victoria, Australia",
        "currency": "AUD",
        "as_of": "2027-01-18",
        "as_of_date": "2027-01-18",
        "data_provenance": {
            "source": "Synthetic deterministic Victorian rail operations control-room simulator (ag_task5/generator/core.py & pack.py, Seed 5057)",
            "pull_date": "2027-01-18",
            "license": "CC0-1.0 (in-house synthetic)",
            "llm_generated_data": False,
        },
        "deliverables": [
            "tasman_control_fatigue_summary_2027.csv",
            "tasman_control_fatigue_reconciliation_2027.xlsx",
        ],
        "input_files": {
            "active": [
                "scada_alarm_acknowledgements_2026.csv",
                "roster_shift_chains_2026.csv",
                "night_console_amalgamation_log_2026.csv",
                "locomotive_atp_triggers_2026.csv",
                "desk_code_crosswalk.csv",
                "scada_gateway_diagnostics_2026.json",
                "console_topology_amalgamations_2026.xlsx",
                "timetable_2027_roster_plan.xlsx",
                "tasman_rail_2027_roster_brief.pdf",
                "scada_architecture_ops_note.pdf",
            ],
            "distractors": [
                "station_retail_leases_2026.csv",
                "regional_diesel_depot_stock_2026.xlsx",
                "passenger_kiosk_feedback_2026.pdf",
            ],
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
