#!/usr/bin/env python3
"""Write ag_task1/metadata.json recording provenance, pull dates, licenses, and neutral file descriptions."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
META_PATH = os.path.join(TASK_DIR, "metadata.json")

DESCS = {
    "NSC_Sleeve_Deployment_Policy_2027.pdf": (
        "governing_standard",
        "Governance policy NSC-DEPLOY-2027 specifying the 2027 EUR 250 million dollar-neutral quantitative equity sleeve deployment hurdle, accounting definitions, and scope exclusions.",
    ),
    "NSC_Trading_Operations_Handbook_2026.pdf": (
        "governing_standard",
        "Operations handbook NSC-OPS-2026 describing legacy sleeve code migration, mixed date formats, extract replays, research trial archives, parent execution logs, fund capital flows, and prime-broker borrow and recall billing.",
    ),
    "sleeve_deployment_plan_2027.xlsx": (
        "schedule_or_plan",
        "2027 production sleeve deployment schedule listing pilot capital, EUR 250 million target capital, planned annual two-way turnover, target short gross exposure, and superseded 2026 preliminary drafts.",
    ),
    "historical_sleeve_cost_summary_2024_2026.xlsx": (
        "incumbent_figure_or_method",
        "Historical summary workbook reporting 2017-2026 champion annualized gross returns and 2024-2026 pilot-scale execution, ongoing borrow fee, and recall buy-in averages per sleeve.",
    ),
    "sleeve_code_crosswalk.csv": (
        "reference_register",
        "Mapping table connecting pre-2024 legacy numeric sleeve identifiers (NSC-S1 through NSC-S6) to canonical sleeve mnemonic codes.",
    ),
    "sleeve_champion_registry_2026.csv": (
        "test_or_trial_register",
        "Registry naming the designated 2026 champion strategy configuration, total candidate models evaluated, and 2017-2026 annualized gross return for each sleeve.",
    ),
    "research_backtest_trials_2017_2026.csv": (
        "primary_record",
        "Monthly historical gross active return archive from January 2017 through December 2026 across all 466 candidate strategy configurations evaluated across the six sleeves.",
    ),
    "execution_parent_orders_2024_2026.csv": (
        "primary_record",
        "Parent execution order blotter from 2024 through 2026 recording trade dates, sleeves, tickers, order notionals, stock average daily volumes, daily volatilities, quoted half-spreads, and realized implementation shortfall.",
    ),
    "fund_capital_flows_2024_2026.csv": (
        "exogenous_long_record",
        "Daily commingled fund accounting blotter from 2024 through 2026 reporting fund net asset value, institutional investor subscriptions, redemptions, and net capital flows.",
    ),
    "prime_broker_borrow_invoices_2024_2026.csv": (
        "second_grain_source",
        "Monthly prime-broker stock-loan invoice archive from 2024 through 2026 recording short notionals, market-wide utilization percentages, billed borrow fees, days billed, and position hold or mid-month recall status.",
    ),
    "prime_broker_recall_notices_2024_2026.csv": (
        "second_grain_source",
        "Historical prime-broker mandatory recall notice register from 2024 through 2026 recording recalled short notionals, market utilization, buy-in penalty basis points, and forced buy-in charges.",
    ),
    "stock_loan_availability_2026.csv": (
        "reference_register",
        "Year-end 31 December 2026 stock-loan market availability snapshot across 180 European and Nordic shortable equities reporting lendable supply, external market borrowed inventory, and pilot short positions.",
    ),
    "target_short_baskets_2027.csv": (
        "schedule_or_plan",
        "2027 target short-leg portfolio weights and EUR notional allocations across 180 equities summing to EUR 250 million short exposure per sleeve.",
    ),
    "office_facilities_sustainability_2026.pdf": (
        "unused_distractor",
        "Annual Copenhagen office occupancy, district heating, electricity consumption, staff commuting mode, and waste diversion facilities summary for 2026.",
    ),
    "copenhagen_vendor_market_data_invoices_2026.csv": (
        "unused_distractor",
        "Monthly 2026 market-data feed, corporate-actions wire, tick storage, and compliance surveillance vendor billing ledger for Copenhagen technology overhead.",
    ),
    "research_compute_cluster_usage_2026.xlsx": (
        "unused_distractor",
        "Monthly 2026 CPU core-hour, GPU-hour, object-storage, and hosting expense summary across Copenhagen research compute node pools.",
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
            "source": "Deterministic operational simulation (ag_task1 v2 generator, seed 2711, no external downloads)",
            "pull_date": "2026-12-31",
            "license": "CC0-1.0 (synthetic corporate archive)",
            "description": desc,
        })
    payload = {
        "task": "ag_task1",
        "architecture": "v2",
        "organization": "Nordhavn Systematic Capital A/S",
        "country": "Denmark",
        "currency": "EUR",
        "as_of": "2026-12-31",
        "reporting_cutoff": "2026-12-31",
        "stated_inputs": {
            "target_aum_per_sleeve_eur_m": 250.0,
            "net_active_return_hurdle_pct": 4.50,
            "valuation_as_of_date": "2026-12-31",
            "operating_year": 2027,
        },
        "field_terms": [
            "dollar-neutral equity sleeve",
            "implementation shortfall",
            "average daily volume",
            "stock-loan utilization",
            "mandatory recall buy-in",
            "two-way annual turnover",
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
