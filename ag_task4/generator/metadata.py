#!/usr/bin/env python3
"""Write ag_task4/metadata.json recording provenance, pull dates, licenses, and neutral file descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "MBMTIC_Capital_Appraisal_Standard_2027.pdf": (
        "governing_standard",
        "Governance standard MBMTIC-CAP-2027 specifying the 2027 AUD 190 million capital budget envelope, inclusive AUD 17 million per year net value hurdle, accounting identities, unit values, and exclusions.",
    ),
    "MBMTIC_Engineering_Data_Operations_Manual_2026.pdf": (
        "governing_standard",
        "Operations manual MBMTIC-OPS-2026 documenting legacy shire code migration, date formats, extract replays, road corridor telemetry, the commercial mobility rebate pilot, and tri-council stormwater CMMS onboarding.",
    ),
    "capital_upgrade_proposals_2027.xlsx": (
        "schedule_or_plan",
        "2027 corridor capital upgrade proposals workbook listing capital cost, hurdle rate, budget envelope, valuation parameters, and superseded 2026 preliminary drafts.",
    ),
    "historical_corridor_appraisal_summary_2024_2026.xlsx": (
        "incumbent_figure_or_method",
        "Historical corridor summary workbook reporting observed 2023-2026 arterial travel-time drops, raw commercial rebate opt-in trip differences, active culvert counts, and post-2021 CMMS annual failure rates by precinct.",
    ),
    "precinct_code_crosswalk.csv": (
        "reference_register",
        "Mapping table connecting pre-2025 legacy regional shire precinct identifiers (SEQ-P1 through SEQ-P6) to canonical corridor precinct codes.",
    ),
    "road_network_adjacency_2026.csv": (
        "reference_register",
        "Network topology register across 144 road links listing road names, precinct assignments, arterial/adjacent-feeder/distant-monitor roles, paired links, lengths, free-flow times, capacities, and 2027 forecast volumes and commuters.",
    ),
    "signal_priority_rollout_log_2023_2026.csv": (
        "test_or_trial_register",
        "Rollout log recording 2023-2026 staggered transit-priority pilot activation dates and signal controller vendors on corridor arterial links.",
    ),
    "corridor_link_travel_times_2023_2026.csv": (
        "primary_record",
        "Weekly weekday-peak traffic telemetry archive from 2023 through 2026 recording link throughput in vehicles per hour and observed link travel time in minutes per kilometre across 144 road links.",
    ),
    "commercial_mobility_rebate_pilot_2024_2026.csv": (
        "primary_record",
        "Six-wave semi-annual commercial mobility rebate pilot register from 2024 through 2026 across 6,000 commercial parcels recording sector, rail distance, headcount, assigned trial rebate tier, opt-in status, and peak car trips per employee.",
    ),
    "precinct_rebate_schedule_2027.xlsx": (
        "schedule_or_plan",
        "2027 commercial mobility rebate schedule specifying each precinct's proposed annual rebate per participating employee, 2027 parcel FTE employment base, and superseded 2026 drafts.",
    ),
    "subsurface_culvert_register_2026.csv": (
        "second_grain_source",
        "Unified digital CMMS subsurface stormwater culvert register as of 31 December 2026 recording precinct, soil corrosion zone, CMMS onboarding date, diameter, replacement cost, and year-end status.",
    ),
    "cadastral_construction_archive_1997_2026.csv": (
        "exogenous_long_record",
        "Municipal cadastral construction archive dating back to 1997 recording original physical installation dates, lot-plan references, original shires, and lining materials for stormwater culverts.",
    ),
    "culvert_cctv_inspection_log_2021_2026.csv": (
        "second_grain_source",
        "Periodic CCTV camera inspection archive from 2021 through 2026 logging inspection dates, camera crews, silt depth, and intact or structural-collapse condition findings.",
    ),
    "brisbane_depot_solar_sustainability_2026.pdf": (
        "unused_distractor",
        "Annual 2026 bus-depot rooftop photovoltaic generation, wash-bay water recycling, and workshop minor works sustainability report.",
    ),
    "seq_ferry_terminal_ticketing_2026.csv": (
        "unused_distractor",
        "Monthly 2026 Brisbane River CityCat ferry terminal boarding, concession share, fare revenue, and vessel docking ledger.",
    ),
    "council_street_lighting_maintenance_2026.xlsx": (
        "unused_distractor",
        "Monthly 2026 municipal LED luminaire replacement, control-box fault response, maintenance spend, and electricity savings log across eight districts.",
    ),
}


def write_metadata():
    files = []
    for fn in sorted(DESCS):
        fp = os.path.join(TARGET_DIR, fn)
        raw = open(fp, "rb").read()
        role, desc = DESCS[fn]
        files.append({
            "filename": fn,
            "role": role,
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "source": "Deterministic operational simulation (ag_task4 v2 generator, seed 4021, no external downloads)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic municipal archive)",
            "description": desc,
        })
    payload = {
        "task": "ag_task4",
        "architecture": "v2",
        "organization": "Moreton Bay Metropolitan Transport and Infrastructure Commission",
        "country": "Australia",
        "currency": "AUD",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "stated_inputs": {
            "capital_budget_envelope_aud_m": 190.0,
            "net_value_hurdle_aud_m_per_yr": 17.0,
            "vot_aud_per_person_hr": 32.0,
            "annual_weekday_peak_hours": 500,
            "feeder_vehicle_occupancy": 1.24,
            "peak_car_trip_social_value_aud": 24.0,
            "valuation_as_of_date": "2026-12-31",
            "operating_year": 2027,
        },
        "field_terms": [
            "corridor upgrade package",
            "transit-priority gating",
            "adjacent local feeder street",
            "commercial mobility rebate",
            "subsurface stormwater culvert",
            "CMMS asset register",
        ],
        "file_count": len(files),
        "usable_file_count": sum(1 for f in files if f["role"] != "unused_distractor"),
        "distractor_count": sum(1 for f in files if f["role"] == "unused_distractor"),
        "distractor_files": sorted(k for k, (r, _) in DESCS.items() if r == "unused_distractor"),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    write_metadata()
