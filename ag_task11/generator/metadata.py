#!/usr/bin/env python3
"""Write ag_task11/metadata.json listing all 15 shipped files with neutral source/license records."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCRIPTIONS = {
    "SOLT_Brand_Campaign_Standard_2027.pdf": "Commercial standard SOLT-MKT-2027 setting active Spanish regional scope, the EUR 180 thousand rollout authorization line, and three campaign streams.",
    "SOLT_Commercial_Analytics_Manual_2026.pdf": "Commercial data warehouse operations manual documenting 2024 to 2026 feed conventions, legacy territory codes, and campaign archive schemas.",
    "region_code_crosswalk.csv": "One-to-one mapping between pre-2025 five-character legacy territory codes (ES-R1 to ES-R6) and canonical eight-character Solterra region codes.",
    "commercial_region_roster_2027.xlsx": "2027 Spanish commercial region roster listing active and preliminary draft territories, sales hubs, and active retail store counts.",
    "annual_commercial_activity_2024_2026.xlsx": "Annual regional commercial activity bulletin summarizing retail store counts, pallet deliveries, merchandising visits, and on-time fill rates.",
    "ctv_regional_panel_2024_2026.csv": "Monthly 2024 to 2026 store-cluster Connected-TV wave assignment, active status, and cluster gross margin panel across six Spanish regions.",
    "ctv_rollout_plan_2027.xlsx": "2027 Connected-TV regional cluster rollout counts, cohort tenure at January 2027, and approved annual CTV media fees across active and draft versions.",
    "weekly_sku_price_volume_2024_2026.csv": "Weekly 2024 to 2026 retail POS shelf prices, sister-SKU prices, pack volumes, and campaign tags across three coffee lines and three store tiers.",
    "sku_campaign_pricing_plan_2027.xlsx": "2027 12-week promotional baseline pack volumes and planned regional SKU prices across active and draft schedules.",
    "coffee_sku_cost_schedule_2027.xlsx": "2027 reference list prices and variable unit costs per pack across Espresso Capsules, Whole Bean Roast, and Cold-Brew RTD.",
    "shopper_campaign_panel_2025_2026.csv": "Household 2025 to 2026 digital campaign exposure panel carrying treatment/control arm assignments, store-panel behavioral scores, and receipt-scan adoption flags.",
    "digital_audience_plan_2027.xlsx": "2027 regional addressable household counts and contribution margin per adopted household across active and preliminary draft records.",
    "solt_roastery_safety_review_2026.pdf": "Facilities ten-month 2026 roastery dust-extraction ventilation and warehouse fire-safety audit summary across Iberian logistics sites.",
    "warehouse_forklift_service_2026.csv": "2026 electric forklift preventive maintenance and repair work orders across six Spanish logistics hubs.",
    "office_catering_invoices_2026.xlsx": "Monthly 2026 regional sales-office staff canteen and subsidized catering billing records.",
}


def write_metadata() -> None:
    files = sorted(os.listdir(TARGET_DIR))
    entries = []
    for fname in files:
        fpath = os.path.join(TARGET_DIR, fname)
        entries.append({
            "filename": fname,
            "size_bytes": os.path.getsize(fpath),
            "source": "Synthetic in-house generation (ag_task11/generator/pack.py and docs.py, seed 11031)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic)",
            "description": DESCRIPTIONS[fname],
        })
    payload = {
        "task": "ag_task11",
        "world": "Solterra Iberica de Bebidas S.A., Spain",
        "as_of_date": "2026-12-31",
        "source": "Synthetic in-house commercial campaign simulation (seed 11031)",
        "pull_date": "2026-12-31",
        "license": "CC0-1.0",
        "file_count": len(entries),
        "files": entries,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {META_PATH} ({len(entries)} files).")


if __name__ == "__main__":
    write_metadata()
