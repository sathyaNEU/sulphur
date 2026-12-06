#!/usr/bin/env python3
"""Generate ag_task9/metadata.json recording provenance, license, setting clock (as_of), and inventory."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")


def generate_metadata():
    files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    payload = {
        "task": "ag_task9",
        "domain": "physical-environmental-sciences",
        "subdomain": "hydrology-flood-frequency",
        "objective": "forecasting",
        "organisation": "Rijn-Maas Waterschap (Netherlands)",
        "currency": "EUR",
        "as_of": "2026-10-31",
        "as_of_date": "2026-10-31",
        "source": "Synthetic in-house deterministic Dutch Rhine-Meuse estuarine polder hydrology simulator (ag_task9/generator/core.py & pack.py, Seed 9109)",
        "pull_date": "2026-10-31",
        "license": "CC0-1.0 (in-house synthetic)",
        "file_count": len(files),
        "usable_files": [
            "estuary_river_gauge_hydrographs_2022_2026.csv",
            "borehole_piezometer_stratigraphy_2022_2026.csv",
            "ditch_salinity_conductivity_2022_2026.tsv",
            "hourly_sluice_pump_scada_2022_2026.csv",
            "civil_works_closeout_ledger_2023_2026.csv",
            "capital_works_schedule_2026_2027.csv",
            "storm_design_hydrograph_72h.csv",
            "polder_hydraulic_asset_register.xlsx",
            "RMW_Delta_Safety_Standard_2027.pdf",
            "Telemetry_Station_Cutover_Note_2024.pdf",
        ],
        "distractor_files": [
            "recreational_lock_passages_2026.csv",
            "dike_grass_mowing_inspection_2026.csv",
            "agricultural_irrigation_permits_2026.json",
        ],
        "deliverables": [
            "rijnmaas_freeboard_schedule_2027.csv",
            "rijnmaas_hydraulic_reconciliation_2027.xlsx",
        ],
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(files)} files).")


if __name__ == "__main__":
    generate_metadata()
