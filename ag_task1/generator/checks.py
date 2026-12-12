#!/usr/bin/env python3
"""Deterministic semantic-fork (SF1-SF12) and deliverable integrity assertions for ag_task1 v5."""
import csv
import json
import os
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!", "Err:")


def check_all():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    st = fig["strategies"]
    ranked = fig["ranking"]
    cart = fig["cartesian"]

    # SF1: Proposal perimeter — exact 6 active proposals, 1 withdrawn pilot excluded
    assert len(ranked) == 6 and fig["withdrawn_count"] == 1, "SF1 failed"
    assert "Consolacao Legacy Arb" not in st, "SF1 withdrawn leak"

    # SF2: Budget BRL 300M -> two equal BRL 150M Funded sleeves + #3 Reserve
    assert fig["budget_brl_m"] == 300.0 and fig["sleeve_capital_brl_m"] == 150.0, "SF2 failed"
    assert fig["funded_pair"] == ["Itaim Mean-Reversion", "Brooklin Pair-Arb"], f"SF2 Top2 mismatch: {fig['funded_pair']}"
    assert fig["reserve_strategy"] == "Faria Lima Dispersion", f"SF2 Reserve mismatch: {fig['reserve_strategy']}"

    # SF3: CY 2027 = exact 250 B3 trading sessions, cutoff 2026-12-31
    assert fig["trading_days_2027"] == 250 and fig["as_of"] == "2026-12-31", "SF3 failed"

    # SF4: Additive undiscounted BRL M identity & inclusive BRL 13.50M (9.00%) hurdle
    assert fig["hurdle_brl_m"] == 13.50 and fig["hurdle_pct"] == 9.0, "SF4 failed"
    for s in ranked:
        d = st[s]
        calc = d["gross_alpha_brl_m"] - d["adverse_selection_drag_brl_m"] - d["unfilled_opportunity_drag_brl_m"] - d["annual_platform_fee_brl_m"]
        assert abs(calc - d["net_return_2027_brl_m"]) < 0.01, f"SF4 identity error on {s}"

    # SF5: PCT_PER_DAY rows conformed before estimation
    assert fig["data_hygiene"]["pct_unit_audits"] > 1000, "SF5 unit conformance count missing"

    # SF6: Step 1 12-variant informative CTMC/HMM/IIW stability & F1 separation
    assert len(fig["step1"]["variants"]) == 12 and fig["step1"]["f1"]["delta_ll_2026"] > 500.0, "SF6 failed"

    # SF7: Step 2 4 BTC proxy families aligned within tight band
    s2v = fig["step2"]["variants"]
    assert abs(s2v["S2_v01_ratio_fy26_ols"]["Moema Earnings Drift"] - s2v["S2_v09_log_ls_fy26"]["Moema Earnings Drift"]) < 0.8, "SF7 failed"
    assert abs(s2v["S2_v01_ratio_fy26_ols"]["Moema Earnings Drift"] - s2v["S2_v12_sign_ls_fy26"]["Moema Earnings Drift"]) < 0.8, "SF7 failed"

    # SF8: Step 2 stationary 2026 window agreement (FY26 vs Q4-26 vs Dec-26)
    assert abs(s2v["S2_v01_ratio_fy26_ols"]["Moema Earnings Drift"] - s2v["S2_v02_ratio_q4_26"]["Moema Earnings Drift"]) < 0.5, "SF8 failed"

    # SF9: Step 2 31 Dec 2026 forward strip (-110 bps, 22% RV) & F2 separation
    assert fig["forward_di_curve_slope_bps"] == -110.0 and fig["implied_rv_20d_pct"] == 22.0, "SF9 failed"
    assert fig["step2"]["f2"]["ratio"] > 10.0, "SF9 F2 failed"

    # SF10: Step 3 12-variant reservoir replay stability & F3 separation
    assert len(fig["step3"]["variants"]) == 12 and fig["step3"]["f3"]["ratio_vs_lag1_gbdt"] > 10.0, "SF10 failed"

    # SF11: Step 3 excess-demand drift stability across pooled OLS/Huber/clipped/per-strat
    s3v = fig["step3"]["variants"]
    assert abs(s3v["S3_v01_nls_pool_ols_24_26"]["Bela Vista Momentum"] - s3v["S3_v02_nls_pool_huber"]["Bela Vista Momentum"]) < 0.5, "SF11 failed"

    # SF12: Zero Cartesian flips across 1,728 combinations + strong clearance margins
    assert cart["total"] == 1728 and cart["flips_top2"] == 0 and cart["flips_res3"] == 0 and cart["flips_elig"] == 0, "SF12 flips failed"
    assert cart["min_gap_23_brl_m"] >= 2.0 and cart["min_gap_34_brl_m"] >= 3.0, "SF12 clearance failed"

    # Audit golden Excel workbook (live formulas + Calc cached <v> values + zero errors)
    xlsx_fp = os.path.join(TASK_DIR, "golden", "pinheiros_2027_strategy_allocation_model.xlsx")
    wb_f = openpyxl.load_workbook(xlsx_fp, data_only=False)
    wb_v = openpyxl.load_workbook(xlsx_fp, data_only=True)
    assert len(wb_f.sheetnames) == 6, f"Expected 6 sheets, got {wb_f.sheetnames}"
    formula_count = 0
    for sn in wb_f.sheetnames:
        ws_f, ws_v = wb_f[sn], wb_v[sn]
        for row in ws_f.iter_rows():
            for cell in row:
                v_f = cell.value
                v_c = ws_v[cell.coordinate].value
                if isinstance(v_f, str) and v_f.startswith("="):
                    formula_count += 1
                    assert v_c is not None, f"Uncached formula at {sn}!{cell.coordinate}: {v_f}"
                    if isinstance(v_c, str):
                        for err in EXCEL_ERRORS:
                            assert err not in v_c, f"Formula error at {sn}!{cell.coordinate}: {v_c}"
    assert formula_count >= 75, f"Too few live formulas: {formula_count}"

    # Verify Capital Allocation cached values match figures.json
    ws1_v = wb_v["Capital Allocation"]
    for idx, s in enumerate(ranked):
        r = 6 + idx
        assert ws1_v.cell(r, 2).value == s
        assert ws1_v.cell(r, 3).value == st[s]["funding_status"]
        assert abs(float(ws1_v.cell(r, 9).value) - st[s]["net_return_2027_brl_m"]) < 0.02

    # Audit golden CSV deliverable
    csv_fp = os.path.join(TASK_DIR, "golden", "pinheiros_2027_strategy_funding_schedule.csv")
    with open(csv_fp, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 6, f"Expected 6 CSV rows, got {len(rows)}"
    for idx, s in enumerate(ranked):
        assert rows[idx]["strategy_name"] == s
        assert rows[idx]["funding_status"] == st[s]["funding_status"]
        assert abs(float(rows[idx]["net_return_2027_brl_m"]) - st[s]["net_return_2027_brl_m"]) < 0.015

    # Zero em/en dashes in core text files
    for fn in ("prompt.txt", "submission.md", "DESIGN_NOTE.md"):
        txt = open(os.path.join(TASK_DIR, fn), encoding="utf-8").read()
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {fn}"

    print(f"CHECKS PASS: SF1-SF12 verified, {formula_count} Calc-cached Excel formulas (0 errors), 6-row CSV matched, 0 em/en dashes.")


if __name__ == "__main__":
    check_all()
