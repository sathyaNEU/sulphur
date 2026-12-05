"""Emit ag_task3/metadata.json recording data provenance, file inventory, and synthetic license."""
import json


def write(path):
    meta = {
        "task": "ag_task3",
        "domain": "epidemiology-public-health",
        "subdomain": "disease-surveillance-outbreak-anomaly-detection",
        "analysis_type": "anomaly-detection",
        "organisation": "Otago & Southland Public Health Directorate",
        "jurisdiction": "Dunedin, Otago & Southland, New Zealand",
        "currency": "NZD",
        "as_of": "2027-02-01",
        "as_of_date": "2027-02-01",
        "data_provenance": {
            "source": "Synthetic deterministic southern New Zealand respiratory surveillance simulator (ag_task3/generator/core.py & pack.py, Seed 3033)",
            "pull_date": "2027-02-01",
            "license": "CC0-1.0 (in-house synthetic)",
            "llm_generated_data": False,
        },
        "deliverables": [
            "osph_winter_surveillance_model_2027.xlsx",
            "osph_winter_preparedness_briefing_2027.pptx",
        ],
        "input_files": {
            "active": [
                "clinical_swab_register_2026.csv",
                "serology_dbs_survey_2026.csv",
                "tripartite_paired_swabs_2026.csv",
                "wastewater_daily_surveillance_2026.csv",
                "interlab_transfer_aliquots_2026.csv",
                "catchment_code_crosswalk.csv",
                "clinic_testing_summary_2026.csv",
                "winter_surveillance_outlook_2027.xlsx",
                "osph_surveillance_standard_2027.pdf",
                "osph_winter_preparedness_brief_2027.pdf",
            ],
            "distractors": [
                "hospital_bed_occupancy_2026.xlsx",
                "ambulance_response_times_2026.csv",
                "immunization_clinic_schedule_2026.pdf",
            ],
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
