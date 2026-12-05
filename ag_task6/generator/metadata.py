"""Emit ag_task6/metadata.json recording data provenance, file inventory, and synthetic license."""
import json


def write(path):
    meta = {
        "task": "ag_task6",
        "domain": "economics-econometrics",
        "subdomain": "panel-data-estimation",
        "analysis_type": "experiment-causal",
        "organisation": "Straits Industrial Park Authority",
        "jurisdiction": "Singapore",
        "currency": "SGD",
        "as_of": "2027-01-19",
        "as_of_date": "2027-01-19",
        "data_provenance": {
            "source": "Synthetic deterministic Singapore industrial district-cooling utility simulator (ag_task6/generator/core.py & pack.py, Seed 6067)",
            "pull_date": "2027-01-19",
            "license": "CC0-1.0 (in-house synthetic)",
            "llm_generated_data": False,
        },
        "deliverables": [
            "sipa_district_cooling_evaluation_2027.pptx",
            "sipa_cooling_valuation_model_2027.xlsx",
        ],
        "input_files": {
            "active": [
                "estate_chilled_water_meters_2025_2026.csv",
                "chiller_plant_daily_dispatch_2026.csv",
                "estate_curtailment_events_2026.csv",
                "grant_lottery_enrolment_log_2026.csv",
                "tenant_electric_subbills_2026.csv",
                "estate_code_crosswalk.csv",
                "loop_bypass_valve_inspections_2026.txt",
                "sipa_2027_tariff_and_dr_schedule.xlsx",
                "sipa_cooling_program_board_memo_2027.pdf",
                "district_cooling_network_ops_note.pdf",
            ],
            "distractors": [
                "tuas_port_gate_volumes_2026.csv",
                "industrial_shuttle_bus_logs_2026.xlsx",
                "rooftop_solar_lease_notice_2026.pdf",
            ],
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
