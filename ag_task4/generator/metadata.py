#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/metadata.py -- Writes metadata.json with full source provenance.

Contains zero method hints, zero graded figures, and exact pre-as_of provenance for all 12 files.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))


def write_metadata(out_path):
    meta = {
        "task": "ag_task4",
        "architecture": "v5",
        "domain": "urban-regional-science",
        "subdomain": "municipal-service-demand-resource-allocation",
        "analysis_type": "opportunity-sizing-decision",
        "authority": "Vltava-Labe Metropolitan Water and Urban Resilience Authority",
        "geography": "Prague and Central Bohemia, Czech Republic",
        "currency": "CZK (2025 constant)",
        "as_of": "2026-01-12",
        "policy_window": "2027-2031",
        "source": "Synthetic municipal utility and hydrology microdata calibrated to Prague and Central Bohemia water operations (CC-BY-4.0 / synthetic benchmark release).",
        "pull_date": "2026-01-12",
        "license": "CC-BY-4.0 (synthetic metropolitan utility microdata)",
        "deliverables": [
            "vltava_tariff_schedule.csv",
            "vltava_resilience_appraisal.xlsx",
        ],
        "files": [
            {
                "name": "vlmura_water_security_surcharge_charter.pdf",
                "category": "governing_document",
                "format": "pdf",
                "source": "VLMURA Metropolitan Water Tariff Committee",
                "pull_date": "2026-01-05",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Governing statutory tariff charter defining tiers, welfare equation, weights, and operational parameter definitions.",
            },
            {
                "name": "vlmura_operations_context_log.pdf",
                "category": "governing_document",
                "format": "pdf",
                "source": "VLMURA Water Operations Directorate",
                "pull_date": "2026-01-02",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Annual water infrastructure operations bulletin covering trunk main relining, flood-gate readiness, and drinking-water compliance.",
            },
            {
                "name": "vltava_service_block_billing_panel.csv",
                "category": "municipal_billing_microdata",
                "format": "csv",
                "source": "VLMURA Metered Billing System",
                "pull_date": "2026-01-08",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Five-year service-block fiscal billing panel with semicolon separator and Czech decimal commas.",
            },
            {
                "name": "vltava_service_block_directory.json",
                "category": "municipal_billing_microdata",
                "format": "json",
                "source": "VLMURA Customer Registry",
                "pull_date": "2026-01-07",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Service-block district, customer class, and registered connection assignments.",
            },
            {
                "name": "parcel_stormwater_retrofits.csv",
                "category": "urban_stormwater_registry",
                "format": "csv",
                "source": "Prague-Central Bohemia Stormwater Engineering Office",
                "pull_date": "2026-01-08",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Urban cadastral parcel retrofit expenditure, storm-flood damage, and physical site records.",
            },
            {
                "name": "legacy_pipe_utility_archive.tsv",
                "category": "urban_stormwater_registry",
                "format": "tsv",
                "source": "Municipal Water-Main Maintenance Archive (1985-2010)",
                "pull_date": "2026-01-02",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Historical clay-main break and street opening permit parcel records.",
            },
            {
                "name": "dry_weather_subsidence_log.sqlite",
                "category": "urban_stormwater_registry",
                "format": "sqlite",
                "source": "Municipal Road-Surface Inspection Registry",
                "pull_date": "2026-01-09",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Non-storm dry-season road-surface settling and cellar dampness parcel inspection records.",
            },
            {
                "name": "bulk_water_market_monthly.xlsx",
                "category": "regional_hydrology_clearing",
                "format": "xlsx",
                "source": "VLMURA Bulk Supply Clearing Desk",
                "pull_date": "2026-01-09",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Monthly wholesale bulk-water clearing prices and aggregate supply anomalies across regional supply nodes.",
            },
            {
                "name": "basin_hydrology_components_monthly.tsv",
                "category": "regional_hydrology_clearing",
                "format": "tsv",
                "source": "Vltava-Labe Basin Hydrology Monitoring Network",
                "pull_date": "2026-01-09",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Monthly surface runoff, inter-basin transfer, and aquifer yield anomaly records across regional supply nodes.",
            },
            {
                "name": "vlmura_tariff_engineering_parameters.json",
                "category": "governing_document",
                "format": "json",
                "source": "VLMURA Metropolitan Water Tariff Committee",
                "pull_date": "2026-01-05",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Machine-readable statutory tier schedule, baseline volume, ring-fence share, friction parameter, and statutory weights.",
            },
            {
                "name": "central_bohemia_river_ferry_ridership.json",
                "category": "regional_transport_register",
                "format": "json",
                "source": "Central Bohemia River Navigation Statistics",
                "pull_date": "2026-01-06",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Monthly river ferry passenger boardings across regional river landings (out-of-scope municipal register).",
            },
            {
                "name": "vltava_municipal_park_tree_inventory.tsv",
                "category": "urban_parks_register",
                "format": "tsv",
                "source": "Metropolitan Parks and Arboriculture Office",
                "pull_date": "2026-01-06",
                "license": "CC-BY-4.0 (synthetic)",
                "role": "Annual park tree-species stem counts and trunk diameters across municipal districts (out-of-scope municipal register).",
            },
        ],
        "distractor_files": [
            "central_bohemia_river_ferry_ridership.json",
            "vltava_municipal_park_tree_inventory.tsv",
        ],
        "stated_inputs": [
            "180.0", "0.30", "30.0", "0.00190",
            "0.70", "70.0", "0.30", "0.65", "65.0", "0.35", "35.0",
            "1,000", "1,000,000", "700,000", "300,000",
            "24,000", "4,800", "3,000", "1,800", "22,000", "5,760",
            "240", "24", "18", "12", "1.2",
        ],
        "field_terms": [
            "volumetric water-security surcharge",
            "service block",
            "cooling-degree index",
            "permeable pavement and bioswale retrofit",
            "cadastral parcel",
            "wholesale bulk-water clearing price",
            "surface runoff",
            "inter-basin pipeline transfer",
            "aquifer yield",
        ],
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2)
    return out_path


if __name__ == "__main__":
    p = write_metadata(os.path.join(TASK, "metadata.json"))
    print("Wrote", p)
