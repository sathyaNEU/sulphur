#!/usr/bin/env python3
"""Stage 3 metadata.json writer for task4 v20 (Unified Conserved Edition)."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def build_metadata(out_dir=None):
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    meta = {
        "task": "task4",
        "architecture": 20,
        "world": "Kansai Molecular Diagnostics and Biobank Consortium (KMDN)",
        "jurisdiction": "Japan (Kansai region: Osaka, Kyoto, Hyogo, Nara, Shiga, Wakayama)",
        "currency": "JPY",
        "as_of": "2026-12-04",
        "planning_window": "2027-04-01 to 2028-03-31 (FY2027)",
        "data_source": "generated_operational_mirror",
        "license": "CC0-1.0 (consortium operational simulation built in task4/generator/core.py and pack.py)",
        "pull_date": "2026-12-04",
        "construction": (
            "Single unified, operationally conserved simulation calibrated to Japanese hospital "
            "molecular-diagnostics consortium workflows across 11 member laboratories, 18 municipal "
            "districts, 334 surviving clinics, 24 molecular assay SKUs, and 32 calendar months "
            "(2024-04 through 2026-11), conserving monthly intakes, screening volumes, and overflow billing."
        ),
        "categories": ["spreadsheet", "structured", "document"],
        "formats": ["csv", "tsv", "jsonl", "json", "parquet", "xml", "html", "txt"],
        "files": [
            {"name": "lab_specimen_intakes_fy24_fy26.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-02", "source": "KMDN LIS weekly accession extracts (FY2024-FY2026)", "role": "core_data"},
            {"name": "interlab_courier_transfers_fy24_fy26.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-02", "source": "KMDN cold-chain inter-laboratory relay logs (FY2024-FY2026)", "role": "core_data"},
            {"name": "prefectural_clinic_referrals_fy24_fy26.tsv", "category": "spreadsheet", "format": "tsv", "date": "2026-12-02", "source": "Prefectural health bureau monthly clinic referral tallies (FY2024-FY2026)", "role": "core_data"},
            {"name": "prefectural_clinic_mergers_fy25.tsv", "category": "spreadsheet", "format": "tsv", "date": "2026-11-26", "source": "Prefectural hospital clinic consolidation register (FY2025)", "role": "reference"},
            {"name": "prefectural_fy27_referral_commitments.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-03", "source": "Prefectural health bureaus FY2027 contracted district-tier referral volumes", "role": "governing_schedule"},
            {"name": "kmdn_assay_catalog_fy24_fy26.csv", "category": "spreadsheet", "format": "csv", "date": "2026-11-25", "source": "KMDN molecular diagnostics assay catalog (24 active/discontinued SKUs)", "role": "reference"},
            {"name": "external_reference_invoices_fy24_fy26.jsonl", "category": "structured", "format": "jsonl", "date": "2026-12-03", "source": "KMDN Finance external reference-lab billing and monthly rebate credit ledger", "role": "core_data"},
            {"name": "analyzer_screening_batches_fy24_fy26.parquet", "category": "structured", "format": "parquet", "date": "2026-12-03", "source": "KMDN automated liquid-handler Stage-1 pooled PCR batch archive", "role": "core_data"},
            {"name": "consortium_equipment_quotes_fy27.json", "category": "structured", "format": "json", "date": "2026-11-26", "source": "KMDN Capital Planning FY2027 turnkey equipment quotes and PCR well budgets", "role": "governing_schedule"},
            {"name": "kmdn_fy2027_capital_charter.txt", "category": "document", "format": "txt", "date": "2026-12-04", "source": "KMDN Capital Planning and Operations Committee Charter KMDN-CAP-2027-01", "role": "governing_document"},
            {"name": "consortium_ops_correspondence_2026.html", "category": "document", "format": "html", "date": "2026-12-04", "source": "KMDN Intranet operational staging correspondence archive", "role": "correspondence"},
            {"name": "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv", "category": "spreadsheet", "format": "csv", "date": "2026-12-01", "source": "KMDN Facilities cryobank LN2 dewar refill tickets (FY2025-FY2026)", "role": "unlabelled_distractor"},
            {"name": "biosafety_cabinet_certifications_fy25_fy26.xml", "category": "structured", "format": "xml", "date": "2026-12-01", "source": "KMDN Facilities annual biosafety cabinet HEPA certification records (FY2025-FY2026)", "role": "unlabelled_distractor"},
        ],
        "distractor_files": [
            "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv",
            "biosafety_cabinet_certifications_fy25_fy26.xml",
        ],
        "stated_inputs": [
            "single_facility_capital_ceiling_jpy_m = 250.0",
            "FY2027 planning window 2027-04-01 through 2028-03-31",
            "54 prefectural FY2027 district-by-tier contracted referral commitments",
            "trailing 12-month baseline diagnostic window 2025-12 through 2026-11",
            "net effective external tariff inclusive of monthly vendor rebate credit memos",
            "FY2026 YTD realized outsourcing spread window 2026-04 through 2026-11 compounded 14/12 years at 32-month constant-quality tariff growth rate",
            "two-stage Dorfman pooled PCR confirmation protocol with max_dorfman_pool_size = 12",
            "latest pull_date resolution for restated intake and courier transfer batches",
        ],
        "field_terms": [
            "KMDN", "Priority Yield", "Dorfman", "Stage-1 PCR", "NGS", "multiplex",
            "prefecture", "turnkey", "thermocycler", "cryobank", "HEPA", "pull_date", "rebate",
        ],
    }
    out_path = odir / "metadata.json"
    out_path.write_text(json.dumps(meta, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"metadata.py wrote {out_path}")
    return out_path


if __name__ == "__main__":
    build_metadata()
