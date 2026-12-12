#!/usr/bin/env python3
"""Build complete target/ pack (15 files: 3 PDF, 3 XLSX, 9 CSV) and deterministic target.zip for ag_task1 v5."""
import datetime as dt
import os
import shutil
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402

BRT = ZoneInfo("America/Sao_Paulo")

# Distinct deterministic pre-as-of file modification stamps (America/Sao_Paulo, all <= 2026-12-31)
FILE_STAMPS = {
    "Sao_Paulo_Facilities_Review.pdf": dt.datetime(2026, 11, 18, 14, 15, 0, tzinfo=BRT),
    "Investment_Committee_Allocation_Memo.pdf": dt.datetime(2026, 12, 18, 17, 5, 0, tzinfo=BRT),
    "strategy_allocation_proposals.xlsx": dt.datetime(2026, 12, 18, 18, 22, 0, tzinfo=BRT),
    "it_workstation_asset_inventory_2026.csv": dt.datetime(2026, 12, 22, 16, 45, 0, tzinfo=BRT),
    "staff_commuter_vale_transporte_2026.xlsx": dt.datetime(2026, 12, 22, 17, 40, 0, tzinfo=BRT),
    "Trading_Operations_Desk_Briefing.pdf": dt.datetime(2026, 12, 23, 11, 25, 0, tzinfo=BRT),
    "b3_market_turnover_benchmarks_2023_2026.xlsx": dt.datetime(2026, 12, 23, 14, 12, 0, tzinfo=BRT),
    "office_vendor_invoices_2026.csv": dt.datetime(2026, 12, 29, 15, 10, 0, tzinfo=BRT),
    "b3_trading_calendar_2023_2027.csv": dt.datetime(2026, 12, 30, 18, 5, 0, tzinfo=BRT),
    "equity_sector_reference_2026.csv": dt.datetime(2026, 12, 30, 18, 12, 0, tzinfo=BRT),
    "strategy_signal_audit_log_2023_2026.csv": dt.datetime(2026, 12, 30, 18, 25, 0, tzinfo=BRT),
    "strategy_execution_fills_2023_2026.csv": dt.datetime(2026, 12, 30, 18, 41, 0, tzinfo=BRT),
    "b3_btc_lending_balances_2023_2026.csv": dt.datetime(2026, 12, 30, 19, 14, 0, tzinfo=BRT),
    "brazil_macro_ois_rates_2023_2026.csv": dt.datetime(2026, 12, 30, 19, 22, 0, tzinfo=BRT),
    "intraday_order_book_bars_2024_2026.csv": dt.datetime(2026, 12, 30, 19, 36, 0, tzinfo=BRT),
}


def build_pack(target_dir, zip_path=None):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    docs.build_all_docs(target_dir)
    pack.build_pack_data(target_dir)

    for fn in sorted(os.listdir(target_dir)):
        assert fn in FILE_STAMPS, f"Missing FILE_STAMPS entry for {fn}"
        fp = os.path.join(target_dir, fn)
        ts = FILE_STAMPS[fn].timestamp()
        os.utime(fp, (ts, ts))

    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, prefix="", zone="America/Sao_Paulo")
    print(f"Built pack: {len(FILE_STAMPS)} files -> {zip_path}")


if __name__ == "__main__":
    build_pack(os.path.join(TASK_DIR, "target"), os.path.join(TASK_DIR, "target.zip"))
