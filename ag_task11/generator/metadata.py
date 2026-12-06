#!/usr/bin/env python3
"""Generate ag_task11/metadata.json recording provenance, format, license, and description for all 13 target files."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")


def write_metadata():
    files = [
        ("AFG_Trade_Promo_Governance_2027.pdf", "pdf", "usable", "Alpenmilch & Feinkost Commercial Standard AFG-2027-01 defining 2027 trade-promotion contribution margin accounting, authorization tiers, and workbook deliverables."),
        ("ERP_Channel_Cutover_Note_2025.pdf", "pdf", "usable", "Systems Note ERP-2025-04 documenting the 2025 partner banner and chilled cold-store depot identifier cutover and operational feeds."),
        ("retail_partner_banner_master.xlsx", "xlsx", "usable", "Master retail partner register, identifier crosswalk, and regional warehouse capacity master."),
        ("retail_pos_weekly_scans_2024_2026.csv", "csv", "usable", "Store-level retail POS scanner export across four core Austrian branded dairy SKUs (2024-2026)."),
        ("wholesale_dairy_procurement_costs_2024_2026.csv", "csv", "usable", "Weekly store-level delivered dairy wholesale milk invoice costs and packaging-freight indices (2024-2026)."),
        ("dairy_sku_catalog_and_margins_2026.tsv", "tsv", "usable", "Branded dairy SKU pack weights, pallet configurations, shelf life, and regular wholesale margin schedule across retail partners."),
        ("store_panel_directory_2026.csv", "csv", "usable", "Active Austrian retail store panel directory recording store format, chilled linear display meters, and loyalty terminal status."),
        ("multichannel_shelftag_baskets_2025_2026.csv", "csv", "usable", "Matched-control checkout panel basket log recording promotional and matched baseline units across shopper tender types."),
        ("coldstore_historical_stockouts_2025_2026.csv", "csv", "usable", "Regional warehouse historical 2025-2026 inventory utilization and stockout log across Austrian depots."),
        ("coldstore_campaign_schedule_2027.csv", "csv", "usable", "2027 national campaign warehouse allocation plan and cancelled planning drafts by regional depot."),
        ("milk_tanker_maintenance_2026.csv", "csv", "distractor", "Cooperative raw-milk tanker fleet routine maintenance work orders across creamery collection depots (2026)."),
        ("alpine_trade_fair_expenses_2026.csv", "csv", "distractor", "Regional food-expo booth spend and product sampling counts across Austrian culinary trade fairs (2026-Q1 to Q3)."),
        ("canteen_catering_invoices_2026.json", "json", "distractor", "Monthly internal staff canteen meal counts and catering vendor invoices across cooperative creamery and administrative facilities (2026-01 to 2026-09)."),
    ]
    entries = []
    for fname, fmt, role, desc in files:
        fpath = os.path.join(TARGET_DIR, fname)
        assert os.path.exists(fpath), f"Missing target file: {fpath}"
        entries.append({
            "filename": fname,
            "format": fmt,
            "role": role,
            "size_bytes": os.path.getsize(fpath),
            "source": "Synthetic Austrian branded-dairy commercial simulator (ag_task11/generator, Seed 1129)",
            "pull_date": "2026-10-31",
            "license": "CC0-1.0 (in-house synthetic)",
            "description": desc,
        })

    payload = {
        "task": "ag_task11",
        "organization": "Alpenmilch & Feinkost Genossenschaft",
        "jurisdiction": "Austria",
        "currency": "EUR thousands (EUR k)",
        "timezone": "Europe/Vienna",
        "as_of": "2026-10-31",
        "as_of_date": "2026-10-31",
        "usable_file_count": sum(1 for e in entries if e["role"] == "usable"),
        "distractor_file_count": sum(1 for e in entries if e["role"] == "distractor"),
        "total_file_count": len(entries),
        "files": entries,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(entries)} files).")


if __name__ == "__main__":
    write_metadata()
