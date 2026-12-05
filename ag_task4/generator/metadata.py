"""Emit ag_task4/metadata.json recording data provenance, file inventory, and synthetic license."""
import json


def write(path):
    meta = {
        "task": "ag_task4",
        "domain": "urban-regional-science",
        "subdomain": "municipal-service-demand-resource-allocation",
        "analysis_type": "opportunity-sizing-decision",
        "organisation": "Kattegat Metropolitan Mobility Agency",
        "jurisdiction": "Gothenburg, Vastra Gotaland, Sweden",
        "currency": "SEK",
        "as_of": "2027-01-20",
        "as_of_date": "2027-01-20",
        "data_provenance": {
            "source": "Synthetic deterministic Gothenburg municipal transit electrification simulator (ag_task4/generator/core.py & pack.py, Seed 4047)",
            "pull_date": "2027-01-20",
            "license": "CC0-1.0 (in-house synthetic)",
            "llm_generated_data": False,
        },
        "deliverables": [
            "kmma_capital_allocation_model_2027.xlsx",
        ],
        "input_files": {
            "active": [
                "fleet_battery_telemetry_2026.csv",
                "daily_fare_channel_boardings_2026.csv",
                "municipal_substation_works_2021_2026.csv",
                "regional_tariff_adjustments_2024_2025.csv",
                "corridor_code_crosswalk.csv",
                "corridor_ridership_summary_2026.csv",
                "capital_works_schedule_2027.xlsx",
                "kmma_capital_allocation_standard_2027.pdf",
                "kmma_electrification_board_brief_2027.pdf",
            ],
            "distractors": [
                "harbor_ferry_boardings_2026.tsv",
                "street_lighting_energy_2026.xlsx",
                "transit_shelter_ad_revenue_2026.pdf",
            ],
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
