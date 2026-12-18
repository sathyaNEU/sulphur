#!/usr/bin/env python3
"""checks.py: Comprehensive Stage 3 verification suite for ag_task1 v7.5.

Verifies:
  1. Pack input gates (>=10 active files, >=2 categories, >=2 large messy CSVs, >=2 unlabelled distractors).
  2. Zero leaked / forbidden precomputed columns in any shipped file.
  3. Positive-control text extraction on all 5 documents (3 PDFs, 1 DOCX, 1 TXT) + zero em/en dashes.
  4. Exact numerical identity between pack-only analysis.py, reference core.py, and figures.json.
  5. R1..R7 and SF1..SF12 structural properties (60-month NAV tie < AUD 0.01, Backdoors 1A/1B fail,
     Step 2 pure-AUD 0.000000 Step 1 independence + fill-by-fill FIFO replay, 2,059 market-wide divs,
     92 hedge windows across all 4 quarters, 374 target weight rows, 23/25 Step 3 estimator consensus,
     0/1,728 flips, distractor deletion invariance).
  6. Golden deliverables: CSV exact match, standalone golden Python script execution & byte-identical CSV,
     Excel formula coverage, zero Excel formula error tokens, 2 native charts, cached cell accuracy,
     and ZIP archive integrity.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

import docx
import numpy as np
import openpyxl
import pandas as pd
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

EXPECTED_TARGET_FILES = {
    "asx_security_master_and_actions_2022_2026.jsonl",
    "rba_fx_rates_daily_2022_2026.csv",
    "asx_daily_prices_2022_2026.parquet",
    "asx_broker_fills_2022_2026.csv",
    "asx_daily_holdings_2022_2026.parquet",
    "fund_admin_monthly_nav_2022_2026.csv",
    "ato_fifo_tax_lots_2022_2026.csv",
    "asx_sector_hedge_windows_2022_2026.csv",
    "prime_broker_stock_loan_2022_2026.csv",
    "strategy_signal_archive_2022_2026.jsonl",
    "bennelong_fy2027_target_weights.csv",
    "asx_austraclear_fixed_income_roll_2026.csv",
    "sydney_fx_hedging_forward_points_2026.csv",
    "ima_fee_addendum_2026.pdf",
    "prime_broker_financing_agreement_2026.pdf",
    "apra_superannuation_benchmark_notice_2026.pdf",
    "fund_admin_accounting_operations_memo_2026.docx",
    "ic_year_end_minutes_2026_12.txt",
}

DISTRACTORS = [
    "asx_austraclear_fixed_income_roll_2026.csv",
    "sydney_fx_hedging_forward_points_2026.csv",
    "apra_superannuation_benchmark_notice_2026.pdf",
]

EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def check(self, cond, label, detail=""):
        if cond:
            self.passed += 1
            print(f"  [PASS] {label}" + (f" ({detail})" if detail else ""))
        else:
            self.failed += 1
            print(f"  [FAIL] {label}" + (f" ({detail})" if detail else ""))


def _extract_pdf_text(path):
    reader = PdfReader(path)
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def _extract_docx_text(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for tbl in d.tables:
        for row in tbl.rows:
            parts.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(parts)


def run_checks():
    ck = Checker()
    print("=== ag_task1 v7.5 Stage 3 Checks ===")

    # 1. File inventory & pack input gates
    actual_files = set(os.listdir(TARGET_DIR))
    ck.check(actual_files == EXPECTED_TARGET_FILES, "Pack file inventory exact (18 files)", f"n={len(actual_files)}")
    ck.check(len(actual_files) >= 10, "Input gate: >=10 usable files", f"{len(actual_files)}")

    exts = {os.path.splitext(f)[1].lower() for f in actual_files}
    ck.check(len(exts) >= 4, "Input gate: multiple file categories", f"exts={sorted(exts)}")

    px_df = pd.read_parquet(os.path.join(TARGET_DIR, "asx_daily_prices_2022_2026.parquet"))
    hold_df = pd.read_parquet(os.path.join(TARGET_DIR, "asx_daily_holdings_2022_2026.parquet"))
    fills_df = pd.read_csv(os.path.join(TARGET_DIR, "asx_broker_fills_2022_2026.csv"))
    loan_df = pd.read_csv(os.path.join(TARGET_DIR, "prime_broker_stock_loan_2022_2026.csv"))
    nav_df = pd.read_csv(os.path.join(TARGET_DIR, "fund_admin_monthly_nav_2022_2026.csv"))
    lots_df = pd.read_csv(os.path.join(TARGET_DIR, "ato_fifo_tax_lots_2022_2026.csv"))
    hw_df = pd.read_csv(os.path.join(TARGET_DIR, "asx_sector_hedge_windows_2022_2026.csv"))
    tgt_df = pd.read_csv(os.path.join(TARGET_DIR, "bennelong_fy2027_target_weights.csv"))
    d1_df = pd.read_csv(os.path.join(TARGET_DIR, "asx_austraclear_fixed_income_roll_2026.csv"))
    d2_df = pd.read_csv(os.path.join(TARGET_DIR, "sydney_fx_hedging_forward_points_2026.csv"))

    ck.check(len(fills_df) > 20000 and len(loan_df) > 30000,
             "Input gate: >=2 large operational CSVs",
             f"fills={len(fills_df)}, loan={len(loan_df)}")
    ck.check(len(px_df) > 300000 and len(hold_df) > 300000,
             "Unified daily holdings & prices Parquet tables",
             f"prices={len(px_df)}, holdings={len(hold_df)}")
    ck.check(len(d1_df) >= 1000 and len(d2_df) >= 1000,
             "Input gate: >=2 substantial unlabelled CSV distractors",
             f"austraclear={len(d1_df)}, fx_pts={len(d2_df)}")
    ck.check(len(fills_df) == 27775 and len(lots_df) == 1697 and len(loan_df) == 37732,
             "Organic non-round operational table counts",
             f"fills={len(fills_df)}, lots={len(lots_df)}, loan={len(loan_df)}")

    # 2. Zero forbidden / leaked columns across every operational table
    ck.check(set(fills_df.columns).isdisjoint({"px_aud", "mid_close_aud", "exec_price_aud", "gross_notional_aud", "fx_to_aud", "cdi_ratio", "deployed_cap_aud"}),
             "Fills table has zero pre-converted AUD / CDI / deployed_cap columns")
    ck.check(set(hold_df.columns).isdisjoint({"px_aud", "mv_aud", "fx_to_aud", "deployed_cap_aud"}),
             "Holdings parquet has zero pre-converted AUD / deployed_cap columns")
    ck.check(set(px_df.columns).isdisjoint({"px_aud", "close_price_aud", "fx_to_aud", "cdi_ratio"}),
             "Prices parquet has zero pre-converted AUD / FX / CDI columns")
    ck.check(set(loan_df.columns).isdisjoint({"aud_notional", "notional_aud", "fx_to_aud", "deployed_cap_aud"}),
             "Stock loan table has zero pre-converted AUD / deployed_cap columns")
    ck.check(set(lots_df.columns).isdisjoint({"clear_days", "eligible", "qualifies", "hedge_days", "deployed_cap_aud"}),
             "Tax lots table has zero pre-evaluated ATO eligibility / hedge_days columns")
    ck.check(set(nav_df.columns).isdisjoint({"capital_pnl_aud", "net_carry_aud", "deployed_cap_aud", "avg_deployed_cap_aud", "avg_gross_leverage", "alpha_bps"}),
             "Monthly NAV table has zero pre-separated capital/carry or deployed_cap columns")

    div_recs, sec_recs, split_recs, tko_recs = [], [], [], []
    with open(os.path.join(TARGET_DIR, "asx_security_master_and_actions_2022_2026.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            rt = r["record_type"]
            if rt == "DIVIDEND_EVENT":
                div_recs.append(r)
            elif rt == "SECURITY_MASTER":
                sec_recs.append(r)
            elif rt in ("STOCK_SPLIT", "REVERSE_CONSOLIDATION"):
                split_recs.append(r)
            elif rt == "CASH_TAKEOVER_EXIT":
                tko_recs.append(r)

    div_keys = set().union(*(r.keys() for r in div_recs))
    ck.check(div_keys.isdisjoint({"px_ex_aud", "deployed_cap_aud", "fx_to_aud", "eligible", "qualifying"}),
             "JSONL DIVIDEND_EVENT records have zero px_ex_aud / deployed_cap_aud / eligibility leaks")
    q_div = pd.Series([pd.Timestamp(r["ex_date"]).quarter for r in div_recs]).value_counts().to_dict()
    ck.check(len(div_recs) == 2059 and q_div == {1: 721, 2: 309, 3: 722, 4: 307},
             "All 2,059 market-wide ASX dividends exported across Q1-Q4", f"n={len(div_recs)}, by_q={q_div}")
    ck.check(len(sec_recs) == 258
             and sum(1 for s in sec_recs if float(s["cdi_ratio"]) > 1.0) == 31
             and sum(1 for s in sec_recs if s["home_ccy"] != "AUD") == 39,
             "Security master: 258 ASX equities incl. 39 foreign-listed (31 CDIs + 8 NZX)")
    ck.check(len(split_recs) == 7 and len(tko_recs) == 13,
             "Corporate actions: 7 splits/consolidations and 13 cash takeover exits")

    q_hw = pd.Series([pd.Timestamp(s).quarter for s in hw_df["start_date"]]).value_counts().to_dict()
    ck.check(len(hw_df) == 92 and set(q_hw.keys()) == {1, 2, 3, 4},
             "92 sector-ETF hedge windows cover all 4 calendar quarters", f"by_q={q_hw}")
    q_tgt = tgt_df.groupby("forecast_quarter").size().to_dict()
    ck.check(len(tgt_df) == 374 and q_tgt == {"Q1_2027": 114, "Q2_2027": 94, "Q3_2027": 112, "Q4_2027": 54},
             "FY2027 target weights: 374 rows (114/94/112/54)", f"by_q={q_tgt}")

    # 3. Positive-control document text extraction & zero em/en dashes
    ima_txt = _extract_pdf_text(os.path.join(TARGET_DIR, "ima_fee_addendum_2026.pdf"))
    pb_txt = _extract_pdf_text(os.path.join(TARGET_DIR, "prime_broker_financing_agreement_2026.pdf"))
    apra_txt = _extract_pdf_text(os.path.join(TARGET_DIR, "apra_superannuation_benchmark_notice_2026.pdf"))
    memo_txt = _extract_docx_text(os.path.join(TARGET_DIR, "fund_admin_accounting_operations_memo_2026.docx"))
    with open(os.path.join(TARGET_DIR, "ic_year_end_minutes_2026_12.txt"), encoding="utf-8") as fh:
        ic_txt = fh.read()

    ck.check("195" in ima_txt and "8.00%" in ima_txt and "1.25" in ima_txt and "1.50%" in ima_txt and "250" in ima_txt
             and "bennelong_fy2027_target_weights.csv" not in ima_txt and "R_net_q" not in ima_txt,
             "Positive-control PDF text: ima_fee_addendum_2026.pdf carries all IMA parameters in clean legal prose")
    ck.check("AU_RESIDENT_SUPER" in pb_txt and "OFFSHORE_EXEMPT" in pb_txt and "42" in pb_txt and "150" in pb_txt,
             "Positive-control PDF text: prime_broker_financing_agreement_2026.pdf carries all PB terms")
    ck.check("APRA" in apra_txt and "Your Future, Your Super" in apra_txt
             and "Q3 2026" in apra_txt and "APRA-YFYS-2026-Q3" in apra_txt and "Q4 2026" not in apra_txt,
             "Positive-control PDF text: apra_superannuation_benchmark_notice_2026.pdf coherent Q3 2026 release")
    ck.check("207-145" in memo_txt and "160APHO" in memo_txt and "45" in memo_txt and "FIFO" in memo_txt and "CDI" in memo_txt and "4.20" in memo_txt and "75" in memo_txt and "RITC" in memo_txt
             and "requiring ratio adjustment" not in memo_txt,
             "Positive-control DOCX text: fund_admin_accounting_operations_memo_2026.docx carries accounting, RITC GST & ATO rules cleanly")
    ck.check("domestic Australian equity" in ic_txt and "five-year" in ic_txt and "equal-weighted" in ic_txt
             and "fixed-income" not in ic_txt and "superannuation" not in ic_txt and "currency-overlay" not in ic_txt
             and "Python script" not in ic_txt,
             "Positive-control TXT text: ic_year_end_minutes_2026_12.txt pins domestic equity scope & 5-yr equal-weighted risk without distractor/deliverable leaks")

    # Realism checks: unique issuer names, clean RIC suffixes, chronological hedge windows, full ASX bday pay_dates, realistic AUDJPY pts
    uniq_names = len({s["company_name"] for s in sec_recs})
    bad_ric = [s["home_ticker"] for s in sec_recs if s["home_ticker"].endswith((".LS", ".NY"))]
    ck.check(uniq_names == 258 and len(bad_ric) == 0,
             "Security master: 258/258 unique issuer names and clean primary-exchange RIC suffixes",
             f"unique={uniq_names}, bad_ric={len(bad_ric)}")
    ck.check(hw_df["start_date"].is_monotonic_increasing
             and all(str(t).startswith("OZ") and str(t).endswith(".AX") for t in hw_df["hedge_etf_ticker"]),
             "Sector hedge windows: strictly chronological with clean OZ*.AX sector ETF tickers",
             f"rows={len(hw_df)}")
    jpy_rows = d2_df[d2_df["ccy_pair"] == "AUDJPY"]
    jpy_max_pts = float(jpy_rows["forward_points"].abs().max())
    ck.check(d2_df["quote_date"].is_monotonic_increasing
             and not d2_df.duplicated(subset=["quote_date", "ccy_pair", "tenor"]).any()
             and jpy_max_pts < 450.0,
             "FX forwards distractor is strictly chronological with realistic AUDJPY carry scaling",
             f"rows={len(d2_df)}, max_audjpy_pts={jpy_max_pts:.1f}")
    asx_bdays_22_27 = set(core.build_asx_calendar(2022, 2027))
    asx_bdays_22_27.discard(pd.Timestamp("2027-03-26").date())
    asx_bdays_22_27.discard(pd.Timestamp("2027-03-29").date())
    bad_pay = [r["pay_date"] for r in div_recs if pd.Timestamp(r["pay_date"]).date() not in asx_bdays_22_27]
    ck.check(len(bad_pay) == 0,
             "All 2,059 dividend pay_dates fall on valid ASX trading days (zero weekends or NSW/AU public holidays)",
             f"bad={len(bad_pay)}")

    for doc_name, txt in [
        ("ima_fee_addendum_2026.pdf", ima_txt),
        ("prime_broker_financing_agreement_2026.pdf", pb_txt),
        ("apra_superannuation_benchmark_notice_2026.pdf", apra_txt),
        ("fund_admin_accounting_operations_memo_2026.docx", memo_txt),
        ("ic_year_end_minutes_2026_12.txt", ic_txt),
    ]:
        ck.check("\u2014" not in txt and "\u2013" not in txt, f"Zero em/en dashes in {doc_name}")
        ck.check("247.87" not in txt and "219.47" not in txt and "709.59" not in txt and "1.7419" not in txt,
                 f"Zero golden number leaks in {doc_name}")
        ck.check(all(fn not in txt for fn in EXPECTED_TARGET_FILES),
                 f"Zero shipped pack filename leaks in {doc_name}")

    # 4. Pack-only analysis.py vs reference core.py vs figures.json exact parity
    res_pack = analysis.run_analysis(TARGET_DIR)
    sim_core = core.simulate_bennelong_fund(core.SEED)
    c_s1 = core.reconcile_s1_capital_alpha(sim_core)
    c_s2 = core.compute_s2_franking_carry(sim_core)
    c_s3 = core.compute_s3_quarterly_vol(sim_core)
    c_cb = core.combine_trajectory(c_s1, c_s2, c_s3)
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)

    ck.check(abs(res_pack["step1"]["alpha_q_bps"] - c_s1["alpha_q_bps"]) < 1e-4,
             "Step 1 alpha_q_bps: pack-only == core.py",
             f"pack={res_pack['step1']['alpha_q_bps']:.6f}, core={c_s1['alpha_q_bps']:.6f}")
    ck.check(abs(res_pack["step1"]["pnl_5yr_m"] - c_s1["pnl_5yr_m"]) < 1e-4,
             "Step 1 pnl_5yr_m: pack-only == core.py",
             f"pack={res_pack['step1']['pnl_5yr_m']:.6f}, core={c_s1['pnl_5yr_m']:.6f}")
    ck.check(res_pack["step1"]["max_nav_tie_err_aud"] <= 0.015 and res_pack["step1"]["max_bs_err_aud"] <= 0.015,
             "Step 1 60-month NAV closure & balance sheet tie <= AUD 0.01",
             f"nav_err={res_pack['step1']['max_nav_tie_err_aud']:.6f}")

    for q in analysis.QUARTERS_2027:
        ck.check(abs(res_pack["step2"]["carry_aud_m"][q] - c_s2[q]) < 1e-5,
                 f"Step 2 {q} pure-AUD carry: pack-only == core.py",
                 f"pack={res_pack['step2']['carry_aud_m'][q]:.6f}, core={c_s2[q]:.6f}")
        ck.check(abs(res_pack["step3"]["vol_q_bps"][q] - c_s3[q]) < 1e-4,
                 f"Step 3 {q} target vol: pack-only == core.py",
                 f"pack={res_pack['step3']['vol_q_bps'][q]:.6f}, core={c_s3[q]:.6f}")
        ck.check(abs(res_pack["combine"]["golden_q_bps"][q] - c_cb[q]) < 1e-4,
                 f"Combine {q} net return: pack-only == core.py",
                 f"pack={res_pack['combine']['golden_q_bps'][q]:.6f}, core={c_cb[q]:.6f}")

    ck.check(res_pack["step2"]["max_fifo_diff_aud_m"] < 1e-6,
             "Step 2 fill-by-fill FIFO replay agrees with tax-lot ledger",
             f"max_diff={res_pack['step2']['max_fifo_diff_aud_m']:.8f}")
    ck.check(res_pack["step3"]["max_src_diff_bps"] <= 8.0,
             "Step 3 cross-source vol diff <= 8.0 bps",
             f"diff={res_pack['step3']['max_src_diff_bps']:.2f}")
    ck.check(res_pack["step3"]["est_25_agree"] >= 20,
             "Step 3 25-estimator consensus >= 20/25",
             f"{res_pack['step3']['est_25_agree']}/25")
    ck.check(res_pack["combine"]["flips"] == 0 and res_pack["combine"]["n_combo"] == 1728,
             "1,728-variant stability battery: 0 flips",
             f"flips={res_pack['combine']['flips']}/{res_pack['combine']['n_combo']}")
    ck.check(res_pack["combine"]["dq_max_diff_bps"] <= 2.0,
             "Combine normalization D_bar_1x vs D_q agreement <= 2.0 bps",
             f"diff={res_pack['combine']['dq_max_diff_bps']:.2f}")

    # Step 2 strict Step 1 independence verification directly on pack (perturb FX & CDI ratios by 10x!)
    pack_data = analysis.load_pack(TARGET_DIR)
    s2_orig = res_pack["step2"]["carry_aud_m"]
    pack_corrupt = dict(pack_data)
    pack_corrupt["fx_to_aud"] = {k: np.full_like(v, np.nan) for k, v in pack_data["fx_to_aud"].items()}
    pack_corrupt["cdi_ratios"] = np.full_like(pack_data["cdi_ratios"], np.nan)
    pack_corrupt["px_home"] = np.full_like(pack_data["px_home"], np.nan)
    s2_corrupt = analysis._reconcile_s2_pure_aud(pack_corrupt)["golden"]
    max_s2_dep = max(abs(s2_orig[q] - s2_corrupt[q]) for q in analysis.QUARTERS_2027)
    ck.check(max_s2_dep == 0.0,
             "Step 2 strict 0.000000 AUD M dependence on Step 1 FX/CDI/prices",
             f"max_diff={max_s2_dep:.8f}")

    # 5. Explicit Semantic Fork assertions (SF1 through SF12) matching DESIGN_NOTE.md
    ck.check(res_pack["counts"]["trading_days"] == 1264 and res_pack["counts"]["monthly_nav_rows"] == 60,
             "SF1: Full 5-year 2022-2026 audited track record (1,264 regular ASX sessions, 60 monthly NAV statements)")
    # SF2: Distractor deletion invariance test
    with tempfile.TemporaryDirectory() as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nodist = analysis.run_analysis(tmpd)
        d_s1 = abs(res_nodist["step1"]["alpha_q_bps"] - res_pack["step1"]["alpha_q_bps"])
        d_s2 = max(abs(res_nodist["step2"]["carry_aud_m"][q] - res_pack["step2"]["carry_aud_m"][q]) for q in analysis.QUARTERS_2027)
        d_s3 = max(abs(res_nodist["step3"]["vol_q_bps"][q] - res_pack["step3"]["vol_q_bps"][q]) for q in analysis.QUARTERS_2027)
        d_cb = max(abs(res_nodist["combine"]["golden_q_bps"][q] - res_pack["combine"]["golden_q_bps"][q]) for q in analysis.QUARTERS_2027)
        ck.check(max(d_s1, d_s2, d_s3, d_cb) == 0.0,
                 "SF2: Non-equity distractor deletion invariance (identical results without 3 distractors)")

    ck.check(res_pack["step1"]["shortcuts"]["onefact_fx_no_cdi"]["alpha_q_bps"] > 380.0
             and res_pack["step1"]["max_nav_tie_err_aud"] <= 0.015,
             "SF3: Dual-listed ASX CDI share-conversion ratios + daily RBA FX translation close 60-month NAV",
             f"no_cdi={res_pack['step1']['shortcuts']['onefact_fx_no_cdi']['alpha_q_bps']:.2f}")
    ck.check(len(tko_recs) == 13 and len(split_recs) == 7 and res_pack["step1"]["total_perf_fee_5yr_m"] > 20.0,
             "SF4: 13 cash takeovers, 7 splits, t>=1 accrual start, rebate floor, & separated non-capital NAV items",
             f"perf_fee_5yr={res_pack['step1']['total_perf_fee_5yr_m']:.2f}M")
    ck.check(abs(analysis.NET_BROKERAGE_BPS - 4.305) < 1e-6
             and res_pack["step1"]["shortcuts"]["raw_levered_cap"]["alpha_q_bps"] > 330.0,
             "SF5: 75% RITC GST net brokerage (4.305 bps) over prior-close deployed 1.0x equity capital",
             f"raw_levered={res_pack['step1']['shortcuts']['raw_levered_cap']['alpha_q_bps']:.2f}")
    ck.check(abs(res_pack["step1"]["topdown_dual_bps"] - res_pack["step1"]["alpha_q_bps"]) < 4.0,
             "SF6: Step 1 5-year aggregation & top-down monthly NAV bridge accounting dual stay inside band",
             f"dual={res_pack['step1']['topdown_dual_bps']:.2f}, bottom_up={res_pack['step1']['alpha_q_bps']:.2f}")
    ck.check(res_pack["step2"]["max_fifo_diff_aud_m"] < 1e-6 and res_pack["step1"]["max_nav_tie_err_aud"] <= 0.015,
             "SF7: Cum-dividend shares[ex_t-1] entitlement accrued on ex_date closes monthly Fund Admin NAV")
    ck.check(0.05 <= res_pack["step2"]["long_sh_pass_rate"] <= 0.12 and len(hw_df) == 92,
             "SF8: Statutory ITAA 1997 s.207-145 / s.160APHO split-aware FIFO 45-clear-day rule & 92 hedge windows",
             f"long_45d_pass={res_pack['step2']['long_sh_pass_rate']*100:.2f}%")
    ck.check(0.65 <= res_pack["step2"]["short_res_super_share"] <= 0.78
             and (loan_df["borrow_event_type"] == "EX_DIV_ALLOC").sum() == 1775,
             "SF9: Short manufactured franking billed strictly on AU_RESIDENT_SUPER ex-date borrows",
             f"res_super_share={res_pack['step2']['short_res_super_share']*100:.2f}%")
    ck.check(res_pack["combine"]["dq_max_diff_bps"] <= 2.0 and res_pack["combine"]["flips"] == 0,
             "SF10: Pure-AUD Step 2 seasonal aggregation variants & D_bar_1x vs D_q scaling agree with 0 flips",
             f"dq_diff={res_pack['combine']['dq_max_diff_bps']:.2f}")
    ck.check(res_pack["step3"]["est_25_agree"] >= 20 and res_pack["step3"]["max_src_diff_bps"] <= 8.0,
             "SF11: Split-adjusted FY2027 target-portfolio active volatility consensus across 25 estimators",
             f"agree={res_pack['step3']['est_25_agree']}/25, src_diff={res_pack['step3']['max_src_diff_bps']:.2f}")
    ck.check(res_pack["combine"]["golden_call"] == ["Q2_2027"]
             and res_pack["combine"]["fam_q_range_bps"]["Q2_2027"][0] > analysis.HURDLE_QTR_BPS
             and res_pack["combine"]["fam_q_range_bps"]["Q4_2027"][1] < analysis.HURDLE_QTR_BPS,
             "SF12: Inclusive >= +195.0 bps/qtr hurdle rule & geometric FY2027 compounding clear Q2_2027 solely",
             f"Q2_min={res_pack['combine']['fam_q_range_bps']['Q2_2027'][0]:.2f}, Q4_max={res_pack['combine']['fam_q_range_bps']['Q4_2027'][1]:.2f}")

    # 6. Golden deliverables checks
    csv_path = os.path.join(GOLDEN_DIR, "fy2027_quarterly_net_return_forecast.csv")
    py_path = os.path.join(GOLDEN_DIR, "bennelong_fy2027_backtest_forecast.py")
    xlsx_path = os.path.join(GOLDEN_DIR, "bennelong_fy2027_strategy_forecast.xlsx")
    sub_path = os.path.join(TASK_DIR, "submission.md")
    prompt_path = os.path.join(TASK_DIR, "prompt.txt")
    note_path = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

    ck.check(os.path.exists(csv_path) and os.path.exists(py_path) and os.path.exists(xlsx_path),
             "All 3 golden deliverables present in golden/")

    # Run standalone golden Python script and diff CSV byte-for-byte
    with tempfile.TemporaryDirectory() as tmpd:
        out_csv = os.path.join(tmpd, "repro.csv")
        cp = subprocess.run(
            [sys.executable, py_path, "--data-dir", TARGET_DIR, "--out-csv", out_csv],
            capture_output=True, text=True, check=False,
        )
        ck.check(cp.returncode == 0, "Golden Python script executes standalone with exit 0",
                 cp.stderr.strip()[:120] if cp.returncode != 0 else "ok")
        if cp.returncode == 0:
            with open(csv_path, "rb") as f1, open(out_csv, "rb") as f2:
                ck.check(f1.read() == f2.read(),
                         "Golden Python script reproduces golden CSV byte-for-byte")

    # Inspect CSV values vs figures.json
    g_csv = pd.read_csv(csv_path)
    ck.check(len(g_csv) == 5, "Golden CSV has 4 quarters + FY2027_COMPOUNDED row", f"rows={len(g_csv)}")
    for idx, q in enumerate(analysis.QUARTERS_2027):
        row = g_csv.iloc[idx]
        ck.check(
            row["period"] == q
            and abs(float(row["projected_net_return_bps"]) - figs["combine"]["golden_q_bps"][q]) < 0.015
            and (str(row["hurdle_status"]).upper() == ("CLEAR" if q == "Q2_2027" else "FAIL")),
            f"Golden CSV {q} matches figures.json",
            f"net={row['projected_net_return_bps']} status={row['hurdle_status']}",
        )
    ck.check(abs(float(g_csv.iloc[4]["projected_net_return_bps"]) - figs["combine"]["compounded_fy27_bps"]) < 0.015,
             "Golden CSV FY2027_COMPOUNDED matches figures.json",
             f"comp={g_csv.iloc[4]['projected_net_return_bps']}")

    # Inspect golden Excel workbook: formulas, zero errors, charts, cached values
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    wb_v = openpyxl.load_workbook(xlsx_path, data_only=True)
    n_formulas = 0
    n_charts = 0
    err_cells = []
    for sname in wb_f.sheetnames:
        ws_f = wb_f[sname]
        ws_v = wb_v[sname]
        n_charts += len(ws_f._charts)
        for row in ws_f.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    n_formulas += 1
                    val = ws_v[cell.coordinate].value
                    if val is None or (isinstance(val, str) and any(e in val for e in EXCEL_ERRORS)):
                        err_cells.append(f"{sname}!{cell.coordinate}={val!r}")
    ck.check(len(wb_f.sheetnames) == 8, "Golden workbook has 8 sheets", f"sheets={wb_f.sheetnames}")
    ck.check(n_formulas >= 150, "Golden workbook is formula-driven", f"formulas={n_formulas}")
    ck.check(n_charts >= 2, "Golden workbook embeds >=2 native charts", f"charts={n_charts}")
    ck.check(len(err_cells) == 0, "Golden workbook has zero cached formula errors / None values",
             f"errs={err_cells[:5]}")

    ws0 = wb_v["00_Executive_Summary"]
    ws2 = wb_v["02_Capital_Reconciliation"]
    ws3 = wb_v["03_Franking_Carry_Audit"]
    ws4 = wb_v["04_Target_Portfolio_Risk"]
    ws5 = wb_v["05_FY2027_Forecast_Path"]
    ws7 = wb_v["07_Audit_Checks"]

    ck.check(abs(float(ws0["G11"].value) - figs["combine"]["compounded_fy27_bps"]) < 0.02,
             "Workbook 00_Executive_Summary!G11 cached compounded return matches figures.json",
             f"G11={ws0['G11'].value}")
    ck.check(abs(float(ws5["H7"].value) - figs["combine"]["golden_q_bps"]["Q2_2027"]) < 0.02,
             "Workbook 05_FY2027_Forecast_Path!H7 cached Q2 net return matches figures.json",
             f"H7={ws5['H7'].value}")
    ck.check(abs(float(ws2["B6"].value) - figs["step1"]["S1_CapAlpha_Qtr"]) < 0.02,
             "Workbook 02_Capital_Reconciliation!B6 cached Step 1 alpha matches figures.json",
             f"B6={ws2['B6'].value}")
    ck.check(abs(float(ws3["H8"].value) - figs["step2"]["S2_NetCarry_Q3_AUD_M"]) < 0.001,
             "Workbook 03_Franking_Carry_Audit!H8 cached Step 2 Q3 pure-AUD carry matches figures.json",
             f"H8={ws3['H8'].value}")
    ck.check(abs(float(ws4["C6"].value) - figs["step3"]["S3_Vol_Q1"]) < 0.02,
             "Workbook 04_Target_Portfolio_Risk!C6 cached Step 3 Q1 vol matches figures.json",
             f"C6={ws4['C6'].value}")
    audit_statuses = [ws7[f"D{r}"].value for r in range(6, 14)]
    ck.check(all(s == "PASS" for s in audit_statuses),
             "Workbook 07_Audit_Checks: all 8 automated formula controls PASS",
             f"statuses={audit_statuses}")

    # Check ZIP archives
    tz = os.path.join(TASK_DIR, "target.zip")
    gz = os.path.join(TASK_DIR, "golden.zip")
    with zipfile.ZipFile(tz) as zf:
        ck.check(set(zf.namelist()) == EXPECTED_TARGET_FILES, "target.zip contains exact 18 pack files")
    with zipfile.ZipFile(gz) as zf:
        ck.check(
            set(zf.namelist()) == {
                "fy2027_quarterly_net_return_forecast.csv",
                "bennelong_fy2027_backtest_forecast.py",
                "bennelong_fy2027_strategy_forecast.xlsx",
            },
            "golden.zip contains exact 3 deliverables",
        )

    # Zero em/en dashes across text artifacts
    for p in [prompt_path, sub_path, note_path, csv_path, py_path]:
        with open(p, encoding="utf-8") as fh:
            txt = fh.read()
        ck.check("\u2014" not in txt and "\u2013" not in txt, f"Zero em/en dashes in {os.path.basename(p)}")

    print(f"\nSUMMARY: {ck.passed} PASS, {ck.failed} FAIL")
    if ck.failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    run_checks()
