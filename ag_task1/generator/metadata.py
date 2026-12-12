#!/usr/bin/env python3
"""Write ag_task1/metadata.json listing all 16 pack files, provenance, pull date, and license."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCRIPTIONS = {
    "IC_Mandate_Selection_Brief.pdf": ("governance", "Investment Committee evaluation memo defining 2027 mandate scope, SGD 480M notional, additive economic cost identity, and award rule."),
    "Trading_Desk_Architecture_Note.pdf": ("operations", "Quantitative trading and clearing operations briefing describing the volatility-surface market-data bus, 2026 collar-roll shadow exercise, intraday sessions, and T+1 CCP settlement."),
    "trustee_grant_committee_summary_2026.pdf": ("distractor", "2026 civic grantmaking and community fellowship digest unrelated to derivatives pricing."),
    "dealer_overlay_proposals.xlsx": ("proposals", "Five binding December 2026 dealer volatility-overlay submissions (plus one withdrawn October RFP draft), 2027 coverage date windows, and contracted equity sleeve weights."),
    "sgx_daily_realized_variance_2021_2026.csv": ("market_data", "Daily Singapore equity-index realized variance, bipower variation, returns, and turnover from 2021 through 2026."),
    "asean_market_holidays_and_settlements_2021_2027.csv": ("reference", "2021-2027 Singapore exchange market holiday reopenings, MAS policy statements, semi-annual index rebalances, and quarterly futures rolls."),
    "constituent_option_basis_2021_2026.csv": ("market_data", "Semi-monthly single-name and ETF option skew-basis quotes across 160 equity constituents in 8 regional sleeves (2021-2026)."),
    "constituent_dealer_gamma_2021_2026.csv": ("positioning", "Quarterly dealer call/put open interest, net dealer gamma balances, and constituent market capitalizations (2021Q1-2026Q4)."),
    "macro_market_curves_2021_2026.csv": ("market_data", "Semi-monthly regional interest-rate, FX, volatility, credit, and commodity curves (2021-2026) plus closing 31 December 2026 2027 forward strip."),
    "market_data_feed_incidents_2024_2026.csv": ("operations", "Monitored live volatility-surface feed interruption log across all four feed tiers (2024-2026)."),
    "collar_roll_shadow_pilot_2026.csv": ("experiment", "Q2-Q3 2026 randomized 2-hour fallback shadow exercise conducted on the collar-roll execution desk."),
    "collar_roll_session_executions_2024_2026.csv": ("executions", "Natural production collar-roll session execution slippage log (2024-2026)."),
    "delta_hedge_session_fills_2024_2026.csv": ("executions", "Intraday automated delta-hedging fills across four daily sessions and eight equity sleeves (2024-2026)."),
    "ccp_variation_margin_ledger_2024_2026.csv": ("clearing", "Daily T+1 settled CCP variation-margin calls and fallback valuation add-ons across three clearing accounts (2024-2026)."),
    "singapore_office_utilities_2026.csv": ("distractor", "Secretariat office electricity, chilled-water, and potable-water meter log for 2026."),
    "foundation_grant_disbursements_2026.xlsx": ("distractor", "2026 philanthropic grant disbursement ledger across Singapore community districts."),
}


def write_metadata():
    files = []
    for fn in sorted(os.listdir(TARGET_DIR)):
        fp = os.path.join(TARGET_DIR, fn)
        if not os.path.isfile(fp):
            continue
        raw = open(fp, "rb").read()
        cat, desc = DESCRIPTIONS.get(fn, ("other", fn))
        files.append({
            "filename": fn,
            "category": cat,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "description": desc,
        })
    meta = {
        "task": "ag_task1",
        "architecture": "v4",
        "organization": "Telok Ayer Endowment Foundation (Singapore, fictional)",
        "domain": "quantitative-finance",
        "subdomain": "volatility-derivatives-pricing",
        "objective": "forecasting",
        "source": "Synthetic institutional derivatives, market-curve, execution, and clearing archives generated deterministically by ag_task1/generator/core.py and pack.py (seed 4109).",
        "pull_date": "2026-12-31",
        "as_of_date": "2026-12-31",
        "license": "CC-BY-4.0 (synthetic benchmark data)",
        "file_count": len(files),
        "files": files,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    return meta


if __name__ == "__main__":
    write_metadata()
