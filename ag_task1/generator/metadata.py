#!/usr/bin/env python3
"""Write ag_task1/metadata.json documenting provenance, pull date, license, and SHA256 for every shipped file."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

FILE_INFO = {
    "Investment_Committee_Allocation_Memo.pdf": ("pdf", "governing_standard", "Pinheiros Electronic Trading S.A. CY 2027 capital budget mandate, funding slot rules, hurdle definition, and net return identity"),
    "Trading_Operations_Desk_Briefing.pdf": ("pdf", "changeover_note", "B3 regular session clock, pod-level signal audit logging, unit labels, and institutional fill recording conventions"),
    "Sao_Paulo_Facilities_Review.pdf": ("pdf", "unused_distractor", "2026 Faria Lima office lease, HVAC maintenance, and workplace administration summary"),
    "strategy_allocation_proposals.xlsx": ("xlsx", "schedule_or_plan", "2027 strategy proposal terms, constituent target baskets, daily execution bar schedules, and year-end market curve assumptions"),
    "b3_market_turnover_benchmarks_2023_2026.xlsx": ("xlsx", "exogenous_long_record", "Published monthly B3 exchange-wide cash-equity turnover and closing-auction share series (2023-2026)"),
    "staff_commuter_vale_transporte_2026.xlsx": ("xlsx", "unused_distractor", "Monthly Sao Paulo staff commuter-benefit vouchers by department (2026)"),
    "b3_trading_calendar_2023_2027.csv": ("csv", "frame_or_roster", "Official B3 regular business dates across historical and plan calendar years"),
    "equity_sector_reference_2026.csv": ("csv", "frame_or_roster", "B3 equity ticker sector classifications, index tiers, average daily values, and listing years"),
    "strategy_signal_audit_log_2023_2026.csv": ("csv", "primary_record", "Pod-level signal-audit performance snapshots (2023-2026) with mixed timestamps, batch duplicates, and explicit unit labels"),
    "strategy_execution_fills_2023_2026.csv": ("csv", "primary_record", "Institutional equity execution fills (2023-2026) with five-minute post-fill markouts, 20-day realized volatility, mixed dates, and batch duplicates"),
    "b3_btc_lending_balances_2023_2026.csv": ("csv", "second_grain_source", "Monthly B3 BTC securities-lending margin long/short share counts and total pool by ticker (2023-2026)"),
    "brazil_macro_ois_rates_2023_2026.csv": ("csv", "exogenous_long_record", "Monthly Brazilian SELIC target, DI1 yields, curve slope, Ibovespa volatility, USD/BRL, IPCA, and CDI rates (2023-2026)"),
    "intraday_order_book_bars_2024_2026.csv": ("csv", "primary_record", "Eight-bar order-book execution records (2024-2026) with lit volume, volatility, slices, fills, unfilled volume, and post-bar drift"),
    "office_vendor_invoices_2026.csv": ("csv", "unused_distractor", "2026 Sao Paulo office vendor invoices for catering, cleaning, courier, stationery, and HVAC"),
    "it_workstation_asset_inventory_2026.csv": ("csv", "unused_distractor", "Sao Paulo office monitor, laptop, dock, and headset hardware inventory"),
}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def write_metadata():
    tdir = os.path.join(TASK_DIR, "target")
    files_meta = []
    for fn in sorted(os.listdir(tdir)):
        fpath = os.path.join(tdir, fn)
        cat, role, desc = FILE_INFO[fn]
        files_meta.append({
            "filename": fn,
            "category": cat,
            "role": role,
            "bytes": os.path.getsize(fpath),
            "sha256": _sha256(fpath),
            "source": "Synthetic deterministic simulation (ag_task1/generator/core.py SEED=5107 + pack.py)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic benchmark data)",
            "description": desc,
        })
    meta = {
        "task": "ag_task1",
        "architecture": "v5",
        "organization": "Pinheiros Electronic Trading S.A. (Sao Paulo, Brazil)",
        "currency": "BRL",
        "as_of_date": "2026-12-31",
        "pull_date": "2026-12-31",
        "source": "Synthetic deterministic simulation (ag_task1/generator/core.py SEED=5107)",
        "license": "CC0-1.0 (synthetic benchmark data)",
        "file_count": len(files_meta),
        "categories": sorted({f["category"] for f in files_meta}),
        "files": files_meta,
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote metadata.json ({len(files_meta)} files).")


if __name__ == "__main__":
    write_metadata()
