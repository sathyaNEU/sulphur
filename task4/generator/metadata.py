#!/usr/bin/env python3
"""Stage 3 metadata.json writer for task4 v21 (Alouette Geospatial AI Inc.)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def build_metadata(out_dir=None):
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    meta = {
        "task": "task4",
        "architecture": 21,
        "world": "Alouette Geospatial AI Inc. (Montreal, Quebec, Canada)",
        "jurisdiction": "Canada (Quebec, Saskatchewan, Alberta, Manitoba, Ontario, British Columbia, Northwest Territories, New Brunswick)",
        "currency": "CAD",
        "as_of": "2026-12-08",
        "planning_window": "2027-04-01 to 2028-03-31 (FY2027)",
        "data_source": "generated_operational_mirror",
        "license": "CC0-1.0 (unified Earth-observation operational simulation built in task4/generator/core.py and pack.py)",
        "pull_date": "2026-12-08",
        "construction": (
            "Single unified, coupled Earth-observation operational dataset for Alouette Geospatial AI Inc. "
            "covering four contracted Canadian segments, three ground stations, six orbital sensors, "
            "and 32 calendar months (2024-04 through 2026-11) to support the FY2027 GeoFormer-v5 rollout decision."
        ),
        "categories": ["spreadsheet", "structured", "document"],
        "formats": ["csv", "tsv", "parquet", "json", "jsonl", "xml", "html", "txt"],
        "files": [
            {"name": "v4_swath_ingest_ledger_2024_2026.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-05", "source": "Alouette orbital training swath ingest ledger (2024-04 through 2026-11)", "role": "core_data"},
            {"name": "v4_eval_parcel_scores_2025_2026.parquet", "category": "structured", "format": "parquet", "date": "2026-12-05", "source": "Alouette client parcel segmentation evaluation extracts (FY2025-FY2026)", "role": "core_data"},
            {"name": "cadastral_parcel_density_2026.tsv", "category": "spreadsheet", "format": "tsv", "date": "2026-11-27", "source": "Provincial cadastral parcel population register by MGRS stratum (2026)", "role": "reference"},
            {"name": "municipal_amalgamations_2025.csv", "category": "spreadsheet", "format": "csv", "date": "2026-11-26", "source": "Provincial municipal boundary consolidation crosswalk (FY2025)", "role": "reference"},
            {"name": "specfuse_shadow_telemetry_2025_2026.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-06", "source": "Alouette SpecFuse-v2 shadow production QA telemetry feed (2025-04 through 2026-11)", "role": "core_data"},
            {"name": "l1b_raw_downlink_radiometry_2025_2026.tsv", "category": "spreadsheet", "format": "tsv", "date": "2026-12-06", "source": "Ground-station raw Level-1B satellite downlink radiometry archive (2025-04 through 2026-11)", "role": "core_data"},
            {"name": "ground_station_fpga_schedule_2025_2026.json", "category": "structured", "format": "json", "date": "2026-12-04", "source": "Alouette Satellite Operations ground-station FPGA reservation schedule", "role": "reference"},
            {"name": "geoformer_training_benchmarks_2024_2026.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-07", "source": "Alouette ML Research GeoFormer 318-run multi-scale benchmark archive (2024-04 through 2026-11)", "role": "core_data"},
            {"name": "model_compute_registry_2024_2026.jsonl", "category": "structured", "format": "jsonl", "date": "2026-12-07", "source": "Alouette Montreal compute cluster run registry (NDJSON)", "role": "reference"},
            {"name": "benchmark_rater_panels_2025_2026.parquet", "category": "structured", "format": "parquet", "date": "2026-12-07", "source": "Alouette Operations cross-modality 4-rater anchor QA evaluation panels", "role": "core_data"},
            {"name": "alouette_fy27_release_charter.txt", "category": "document", "format": "txt", "date": "2026-12-08", "source": "Alouette Model Release Engineering Standard ALOUETTE-REL-2027-01", "role": "governing_document"},
            {"name": "pipeline_stage_audit_2026.html", "category": "document", "format": "html", "date": "2026-11-24", "source": "Alouette EO Data Engineering pipeline stage and schema bulletin ENG-OPS-2026-114", "role": "correspondence"},
            {"name": "cluster_power_pue_2025_2026.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-03", "source": "Alouette Montreal datacentre monthly metered IT power and Hydro-Quebec PUE log", "role": "unlabelled_distractor"},
            {"name": "ground_station_antenna_maintenance_2025_2026.xml", "category": "structured", "format": "xml", "date": "2026-12-04", "source": "Alouette Satellite Operations RF dish calibration and preventive maintenance log", "role": "unlabelled_distractor"},
        ],
        "distractor_files": [
            "cluster_power_pue_2025_2026.csv",
            "ground_station_antenna_maintenance_2025_2026.xml",
        ],
        "stated_inputs": [
            "SLA ceilings: Prairie-Wheat 5.40%, Laurentian-Flood 6.20%, Boreal-Timber 7.50%, Coastal-Delta 6.85%",
            "Incumbent GeoFormer-v4 scale (1.8B params, 16.0B tokens) vs target FY2027 GeoFormer-v5 scale (12.0B params, 96.0B tokens)",
            "Multiplicative forecast E_{m,2027} = 100 * e_base * rho_pipe * phi_scale and 90% upper bound U_90 = E * exp(1.28155 * SE_log)",
            "Qualification rule: DEPLOY iff U_90 <= ceiling, else HOLD",
            "Latest ingest_timestamp / pull_timestamp deduplication and ABORTED_CLOUD pass exclusion",
            "MGRS canonicalization (strip whitespace/hyphens) and 14 FY2025 municipal amalgamations",
            "As-of date 2026-12-08; FY2027 service window 2027-04-01 through 2028-03-31",
        ],
        "field_terms": [
            "Alouette", "GeoFormer", "SpecFuse", "MGRS", "cadastral", "L1B", "radiometry",
            "FPGA", "SAR", "LiDAR", "swath", "PUE", "Sentinel-2", "Radarsat-C",
        ],
    }
    out_path = odir / "metadata.json"
    out_path.write_text(json.dumps(meta, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"metadata.py wrote {out_path}")
    return out_path


if __name__ == "__main__":
    build_metadata()
