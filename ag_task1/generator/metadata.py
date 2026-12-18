#!/usr/bin/env python3
"""Write ag_task1/metadata.json documenting provenance, pull date, license, distractor files,
stated inputs, field terms, and SHA256 for every shipped file in target/."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

FILE_INFO = {
    "Mandate_Capacity_Policy_2027.pdf": (
        "text", "governing_standard",
        "Pinheiros Asset Management S.A. CY 2027 mandate capacity ceiling policy, authorized AUM tiers, Net Information Ratio standard, and direct equity scope",
    ),
    "B3_PUMA_OMS_Release_Note_2024.pdf": (
        "text", "changeover_note",
        "July 2024 B3 PUMA OMS post-trade export unit transition (PCT to BPS), Ash Wednesday afternoon half-session schedule, and B3 corporate-action ticker register reference",
    ),
    "Tesouro_Direto_Yield_Bulletin_2026.pdf": (
        "text", "unused_distractor",
        "Q4 2026 Brazilian federal sovereign bond (Tesouro Direto) indicative yield curve and retail custody reference bulletin",
    ),
    "pinheiros_mandate_backtest_2022_2026.db": (
        "database", "primary_record",
        "SQLite mandate research warehouse holding 2022-2026 daily active returns, monthly dollar-neutral equity weights, and 12 B3 corporate-action ticker migrations",
    ),
    "cvm_peer_fund_disclosures_2022_2026.ndjson": (
        "database", "second_grain_source",
        "Monthly CVM CDA institutional peer-fund holdings and net-flow disclosures (2022-2026) including provisional and final audited filing vintages",
    ),
    "b3_institutional_fills_2023_2026.csv": (
        "spreadsheet", "primary_record",
        "Institutional B3 PUMA equity execution fills (2023-2026) with five-minute post-fill markouts, 20-day realized volatility, and pre/post-cutover unit tags",
    ),
    "b3_intraday_resting_book_2022_2026.csv": (
        "spreadsheet", "primary_record",
        "Eight-bar BUY/SELL intraday resting-book execution logs (2022-2026) across regular and Ash Wednesday half-sessions with post-bar drift unit tags",
    ),
    "b3_btc_securities_lending_2023_2026.tsv": (
        "spreadsheet", "second_grain_source",
        "Monthly B3 BTC exchange securities-lending pool, margin long/short share balances, and average borrow fees across 500 Brazilian equities (2023-2026)",
    ),
    "b3_macro_di1_ibov_2022_2026.tsv": (
        "spreadsheet", "exogenous_long_record",
        "Monthly Brazilian SELIC target, DI1 2-year yield, DI1-SELIC curve slope, Ibovespa 20-day realized volatility, and USD/BRL PTAX rates (2022-2026)",
    ),
    "pinheiros_2027_capacity_plan.xlsx": (
        "spreadsheet", "schedule_or_plan",
        "CY 2027 mandate capacity schedule workbook holding charter economic terms, 30 Dec 2026 close market curve benchmarks, seven authorized AUM tiers, target portfolio allocations, execution baskets, and bar-level child-order wave schedules",
    ),
    "b3_trading_calendar_2022_2027.csv": (
        "spreadsheet", "calendar_or_closures",
        "Official B3 equity trading session calendar (2022-2027) distinguishing regular 8-bar sessions and Ash Wednesday 4-bar half-sessions",
    ),
    "b3_fii_dividend_calendar_2026.xlsx": (
        "spreadsheet", "unused_distractor",
        "Monthly 2026 B3 listed real-estate investment fund (FII) ex-dividend dates, payment dates, and quota distributions",
    ),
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
            "source": "Deterministic simulation of Pinheiros Asset Management S.A. B3 equity operations (ag_task1/generator/pack.py)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0",
            "description": desc,
        })
    meta = {
        "task": "ag_task1",
        "architecture": "v6",
        "organization": "Pinheiros Asset Management S.A. (Sao Paulo, Brazil)",
        "currency": "BRL",
        "as_of": "2026-12-31",
        "as_of_date": "2026-12-31",
        "pull_date": "2026-12-31",
        "source": "Deterministic institutional market simulation (ag_task1/generator/core.py + pack.py)",
        "license": "CC0-1.0",
        "deliverables": [
            "pinheiros_2027_capacity_model.xlsx",
            "pinheiros_2027_capacity_committee_deck.pptx",
        ],
        "distractor_files": [
            "Tesouro_Direto_Yield_Bulletin_2026.pdf",
            "b3_fii_dividend_calendar_2026.xlsx",
        ],
        "stated_inputs": [
            "1600", "1600.0", "1,600.0", "16.00", "2.00", "20000", "20,000",
            "12.0", "6.0", "250", "1.00", "100", "150", "200", "250", "300", "350", "400",
            "-110", "-110.0", "22.0", "2026-12-31", "2024-07-01", "8", "4", "12",
        ],
        "field_terms": [
            "B3", "PUMA", "OMS", "CVM", "CDA", "IBrX", "SMLL", "FIM", "EFPC", "FIA",
            "SELIC", "DI1", "PTAX", "BTC", "FII", "Tesouro Direto", "markout", "bps",
            "volatility", "turnover", "Net Information Ratio", "Ash Wednesday",
        ],
        "file_count": len(files_meta),
        "categories": sorted({f["category"] for f in files_meta}),
        "files": files_meta,
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote metadata.json ({len(files_meta)} files, categories={meta['categories']}).")
    return meta


if __name__ == "__main__":
    write_metadata()
