#!/usr/bin/env python3
"""Comprehensive verification suite (45+ assertions) for ag_task1 v6:
- Bar block R1..R7
- All 12 semantic forks SF1..SF12
- Input gates & realism sweep (non-uniform month counts, variable-step IDs, physical bounds, dates <= as_of)
- Distractor deletion invariance test
- Positive-controlled PDF text checks (via fitz/PyMuPDF)
- Calc-cached Excel formula audit (0 errors, exact match to figures.json) + PPTX 7-slide audit
- Zero em/en dashes across all text artifacts
"""
import csv
import json
import os
import shutil
import sqlite3
import sys
import tempfile

import pymupdf as fitz
import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

EXCEL_ERRORS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")


def run_all_checks():
    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)
    with open(os.path.join(HERE, "effort.json"), encoding="utf-8") as f:
        eff = json.load(f)

    passed = 0
    def ok(label, cond, detail=""):
        nonlocal passed
        if not cond:
            raise AssertionError(f"CHECK FAIL [{label}]: {detail}")
        passed += 1

    # ---- Input Gates ----
    files = sorted(os.listdir(tdir))
    ok("IG1_file_count", len(files) >= 12, f"got {len(files)}")
    exts = {os.path.splitext(fn)[1].lower() for fn in files}
    ok("IG2_format_diversity", len(exts) >= 6, f"exts={sorted(exts)}")
    with open(os.path.join(tdir, "b3_institutional_fills_2023_2026.csv"), encoding="utf-8") as f:
        n_fills = sum(1 for _ in f) - 1
    with open(os.path.join(tdir, "b3_intraday_resting_book_2022_2026.csv"), encoding="utf-8") as f:
        n_book = sum(1 for _ in f) - 1
    ok("IG3_large_csv_1", n_fills >= 20000, f"n_fills={n_fills}")
    ok("IG4_large_csv_2", n_book >= 15000, f"n_book={n_book}")
    ok("IG5_no_readme_or_dict", not any(k in fn.lower() for fn in files for k in ("readme", "dictionary", "manifest", "glossary", "schema")), f"files={files}")

    # ---- Semantic Forks SF1..SF12 ----
    cnt = fig["counts"]
    gb = fig["graded_bands"]
    diag = fig["diagnostics"]
    tt = {r["tier"]: r for r in fig["tier_table"]}
    rt = fig["routes"]
    sw = fig["sweep"]

    # SF1: CVM CDA FINAL_AUDITED vs PROVISIONAL filing vintages
    ok("SF1_cvm_vintages", cnt["n_cvm_final"] == 4800 and cnt["n_cvm_provisional"] == 240, f"{cnt}")
    # SF2: 12 B3 corporate-action ticker migrations resolved across fills & BTC
    ok("SF2_ticker_migrations", cnt["n_ticker_migrations"] == 12 and cnt["n_fills_ticker_migrated"] > 100 and cnt["n_btc_ticker_migrated"] > 100, f"{cnt}")
    # SF3: Pre-July-2024 PUMA OMS PCT -> BPS unit cutover
    ok("SF3_puma_unit_cutover", cnt["n_fills_pct_scaled"] > 10000 and cnt["n_book_pct_scaled"] > 9000, f"{cnt}")
    # SF4: Ash Wednesday 4-bar half-sessions invariance (< 0.05 bps)
    ok("SF4_ash_wednesday_neutral", cnt["n_book_ash_rows"] == 40 and diag["sf4_ash_max_diff_bps"] < 0.05, f"diff={diag['sf4_ash_max_diff_bps']}")
    # SF5: Step 1 QMLE / GLM / WLS / Huber / flow-var family spread < 60 bps (within +/-3% band)
    ok("SF5_s1_estimator_spread", gb["S1_Vol_350M"]["spread"] < 60.0 and gb["S1_Vol_400M"]["spread"] < 60.0, f"{gb['S1_Vol_350M']}")
    # SF6: Step 1 entering-2027 peer holdings window stability (all 12 variants hold 0 flips)
    ok("SF6_s1_holdings_window", sw["flips"] == 0, f"flips={sw['flips']}")
    # SF7: Step 2 BTC lending positioning proxies agree (< 10 bps spread)
    ok("SF7_s2_btc_proxy_spread", gb["S2_AdvSel_250M"]["spread"] < 10.0 and gb["S2_AdvSel_400M"]["spread"] < 10.0, f"{gb['S2_AdvSel_250M']}")
    # SF8: Step 2 FY26 stationary positioning vs 4-year average shortcut ruled out
    ok("SF8_s2_fy26_vs_4yr", abs(fig["shortcuts"]["s2"]["one_fact_4yr_m"]["BRL_250M"] - gb["S2_AdvSel_250M"]["golden"]) > 150.0, "4yr must diverge")
    # SF9: Step 2 forward curve assumptions (-110.0 bps slope, 22.0% Ibov & basket RV) pinned in capacity plan
    ok("SF9_forward_curve_pinned",
       float(fig["policy"]["forward_di1_selic_slope_bps"]) == -110.0
       and float(fig["policy"]["forward_ibov_rv_20d_pct"]) == 22.0
       and float(fig["policy"]["forward_basket_rv_20d_pct"]) == 22.0,
       f"{fig['policy']}")
    # SF9b: Step 2 RV evaluation convention convergence (empirical mean, per-ticker mean, ratio-scaled, macro-aligned OLS all in-band)
    p_data = analysis.load_pack_inputs(tdir)
    s2p, s1p = p_data["s2"], p_data["s1"]
    g2_ref = core.fit_s2_three_way(s2p, proxy="ratio", fit_start_mo=0, eval_window="fy26", robust="ols")
    b2_ref = g2_ref["beta"]
    M_ref = core._proxy_m(s2p, "ratio")
    m26_ref = core._m_2027_est(M_ref, "fy26")
    ibov_23_26 = s1p["rv_ibov_mo"][12:]
    f_ibov_p = ibov_23_26[s2p["f_mo"]]
    glob_rv = float(np.mean(s2p["f_rv"]))
    tk_rv = np.full(core.S2_N_STOCKS, glob_rv)
    for k in range(core.S2_N_STOCKS):
        mk_k = (s2p["f_stk"] == k)
        if np.any(mk_k):
            tk_rv[k] = float(np.mean(s2p["f_rv"][mk_k]))
    ratio_rv = glob_rv * 22.0 / float(np.mean(ibov_23_26))
    X_m_p = np.column_stack([np.ones(len(s2p["f_rv"])), f_ibov_p, np.abs(s2p["slope_mo"][s2p["f_mo"]]),
                             M_ref[s2p["f_stk"], s2p["f_mo"]] * s2p["f_side"] * s2p["slope_mo"][s2p["f_mo"]]])
    b_m_p = np.linalg.lstsq(X_m_p, s2p["f_markout"], rcond=None)[0]
    conv_ok = True
    conv_detail = []
    for lbl, rv_fn, b_use in [
        ("emp_mean", lambda stks: np.full(len(stks), glob_rv), b2_ref),
        ("per_ticker", lambda stks: tk_rv[stks], b2_ref),
        ("ratio_scaled", lambda stks: np.full(len(stks), ratio_rv), b2_ref),
        ("macro_ols", lambda stks: np.full(len(stks), 22.0), b_m_p),
    ]:
        for m_k, b_key in (("BRL_250M", "S2_AdvSel_250M"), ("BRL_400M", "S2_AdvSel_400M")):
            stks, sides, wts = s2p["baskets_2027"][m_k]
            val = float(core.TURNOVER_MULT * np.sum(wts * (
                b_use[0] + b_use[1] * rv_fn(stks) + b_use[2] * abs(core.SLOPE_2027_FWD)
                + b_use[3] * (m26_ref[stks] * sides * core.SLOPE_2027_FWD)
            )))
            if not (gb[b_key]["band_lo"] <= val <= gb[b_key]["band_hi"]):
                conv_ok = False
                conv_detail.append(f"{lbl}:{m_k}={val:.2f} not in [{gb[b_key]['band_lo']:.2f},{gb[b_key]['band_hi']:.2f}]")
    ok("SF9b_s2_rv_convention_convergence", conv_ok, "; ".join(conv_detail))
    # SF10: Step 3 intraday reservoir fitting loss/pooling/horizon spread < 25 bps (within +-3% band)
    ok("SF10_s3_reservoir_spread", gb["S3_Unfill_300M"]["spread"] < 25.0 and gb["S3_Unfill_400M"]["spread"] < 25.0, f"{gb['S3_Unfill_300M']}")
    # SF11: Step 3 excess-demand drift vs unconditional mean drift ruled out
    ok("SF11_s3_convex_drift", abs(fig["shortcuts"]["s3"]["one_fact_mean_drift"]["BRL_300M"] - gb["S3_Unfill_300M"]["golden"]) > 200.0, "mean drift must diverge")
    # SF12: Ceiling inclusivity clearance & non-equity exclusions
    ok("SF12_ceiling_clearance", fig["golden_dial"] == "BRL_250M" and sw["min_clearance_250M"] > 0.10 and sw["max_clearance_300M"] < -0.08, f"{sw}")
    # SF13: Exact algebraic identity between 250-session wave replay and 12.0x annual gross turnover scaling
    wave_ident_ok = all(
        abs(core.TRADING_DAYS_2027 * 2.0 * float(np.sum(core.WAVES_2027[m])) - core.TURNOVER_MULT * core.TIER_OF[m]) < 1e-9
        for m in core.MEMBERS
    )
    ok("SF13_step3_turnover_wave_identity", wave_ident_ok and diag["sf13_turnover_wave_max_diff_bps"] < 1e-6,
       f"wave_ident={wave_ident_ok}, max_diff={diag['sf13_turnover_wave_max_diff_bps']}")
    # HARD1..HARD3: Step 1 full-rank W & N_eff decoupling, Step 2 smooth fills & BTC realism, monotonic tiers
    ok("HARD1_s1_full_rank_and_neff_decoupled",
       diag["s1_rank_w_combined"] == 67 and abs(diag["s1_corr_neff_phi"]) < 0.20,
       f"rank={diag['s1_rank_w_combined']}, corr_neff_phi={diag['s1_corr_neff_phi']}")
    ok("HARD2_s2_smooth_fills_and_btc_corr",
       diag["s2_max_fill_gap_le_150"] < 10 and diag["s2_btc_corr_23_26"] > -0.85,
       f"max_gap={diag['s2_max_fill_gap_le_150']}, btc_corr={diag['s2_btc_corr_23_26']}")
    wave_sums = [float(np.sum(core.WAVES_2027[m])) for m in core.MEMBERS]
    s1_vals = [tt[m]["s1_active_vol_bps"] for m in core.MEMBERS]
    s2_vals = [tt[m]["s2_adv_sel_bps"] for m in core.MEMBERS]
    s3_vals = [tt[m]["s3_unfill_bps"] for m in core.MEMBERS]
    ok("HARD3_monotonic_waves_and_channels",
       all(wave_sums[i] < wave_sums[i + 1] for i in range(len(wave_sums) - 1))
       and all(s1_vals[i] <= s1_vals[i + 1] + 1e-6 for i in range(len(s1_vals) - 1))
       and all(s2_vals[i] <= s2_vals[i + 1] + 1e-6 for i in range(len(s2_vals) - 1))
       and all(s3_vals[i] <= s3_vals[i + 1] + 1e-6 for i in range(len(s3_vals) - 1)),
       f"waves={wave_sums}, s3={s3_vals}")

    # ---- Bar Block R1..R7 ----
    # R1: Raw material — no shipped column holds forward 2027 vol/drag/Net IR
    plan_wb = openpyxl.load_workbook(os.path.join(tdir, "pinheiros_2027_capacity_plan.xlsx"), data_only=True)
    plan_headers = " ".join(
        str(c.value or "").lower()
        for sn in plan_wb.sheetnames for c in plan_wb[sn][1]
    )
    plan_wb.close()
    ok("R1_raw_material", not any(k in plan_headers for k in ("net_ir", "active_vol", "adverse_sel", "unfill_drag", "fragility")), plan_headers)

    # R2: Neutral mess verified via exact conformed counts & SF1..SF4
    ok("R2_neutral_mess", cnt["n_daily_returns"] == len(core._REGS_22_26) and cnt["n_monthly_weights"] == 12000 and cnt["n_fills"] == 32000, f"{cnt}")

    # R3: Hurried & rigorous ML figures outside bands by wide margins
    sh1, sh2, sh3 = fig["shortcuts"]["s1"], fig["shortcuts"]["s2"], fig["shortcuts"]["s3"]
    ok("R3_s1_hurried_out", sh1["rolling_2026"]["BRL_350M"] < gb["S1_Vol_350M"]["band_lo"] - 200.0 and sh1["gbdt"]["BRL_350M"] < gb["S1_Vol_350M"]["band_lo"] - 100.0, "S1 hurried")
    ok("R3_s2_hurried_out", sh2["main_ols"]["BRL_250M"] > gb["S2_AdvSel_250M"]["band_hi"] + 200.0 and sh2["gbdt"]["BRL_250M"] > gb["S2_AdvSel_250M"]["band_hi"] + 100.0, "S2 hurried")
    ok("R3_s3_hurried_out", sh3["marginal"]["BRL_300M"] < gb["S3_Unfill_300M"]["band_lo"] - 250.0 and sh3["gbdt_1lag"]["BRL_300M"] < gb["S3_Unfill_300M"]["band_lo"] - 150.0, "S3 hurried")
    ok("R3_calls_wrong", rt["reflex"]["dial"] == "BRL_400M" and rt["rigorous_ml"]["dial"] == "BRL_400M" and rt["direct"]["dial"] == "BRL_400M", f"{rt['reflex']['dial']}")

    # R4: No plant — zero DRAFT_2026, zero answer key columns, zero ranking in pack
    ok("R4_no_plant", "draft" not in plan_headers and "is_correct" not in plan_headers and "ranking" not in plan_headers, plan_headers)

    # R5: No one thing — factors present across non-deciding tiers too & single-drop distinct wrong calls
    ok("R5_factors_broad", tt["BRL_100M"]["s1_phi_2027"] > 0.0 and tt["BRL_100M"]["s2_adv_sel_bps"] > 100.0, "factors broad")
    ok("R5_single_drops_distinct", len({rt["drop_S1"]["dial"], rt["drop_S2"]["dial"], rt["drop_S3"]["dial"]}) == 3 and fig["golden_dial"] not in {rt["drop_S1"]["dial"], rt["drop_S2"]["dial"], rt["drop_S3"]["dial"]},
       f"{rt['drop_S1']['dial']}, {rt['drop_S2']['dial']}, {rt['drop_S3']['dial']}")

    # R6: One-fact test — each 1-step post-hint shortcut misses call and its step's graded band
    ok("R6_one_fact_S1", rt["one_fact_S1_unwt"]["dial"] != "BRL_250M" and sh1["unweighted"]["BRL_350M"] < gb["S1_Vol_350M"]["band_lo"], "OF S1")
    ok("R6_one_fact_S2", rt["one_fact_S2_4yr"]["dial"] != "BRL_250M" and sh2["one_fact_4yr_m"]["BRL_250M"] > gb["S2_AdvSel_250M"]["band_hi"], "OF S2")
    ok("R6_one_fact_S3", rt["one_fact_S3_mdr"]["dial"] != "BRL_250M" and sh3["one_fact_mean_drift"]["BRL_300M"] < gb["S3_Unfill_300M"]["band_lo"], "OF S3")

    # R7: Rivals — all 1,728 model variants hold BRL_250M and all 3 historical diagnostics separate cleanly
    ok("R7_variants_zero_flips", sw["flips"] == 0 and sw["n_combinations"] == 1728, f"{sw}")
    ok("R7_diagnostics", diag["s1_placebo"]["r2_full_fragility"] > 0.90 and diag["s1_placebo"]["r2_unweighted_overlap"] < 0.25
       and diag["s2_rmse_ratio"] > 50.0 and diag["s3_burst_rmse_ratio"] > 10.0, f"{diag}")

    # ---- Realism Sweep ----
    # Non-uniform monthly session counts (17..23) in SQLite DB
    conn = sqlite3.connect(os.path.join(tdir, "pinheiros_mandate_backtest_2022_2026.db"))
    mo_counts = [r[1] for r in conn.execute("SELECT year_month, COUNT(*) FROM daily_active_returns GROUP BY year_month").fetchall()]
    max_ret_date = conn.execute("SELECT MAX(trading_date) FROM daily_active_returns").fetchone()[0]
    conn.close()
    ok("REAL1_nonuniform_months", len(set(mo_counts)) >= 5 and min(mo_counts) >= 17 and max(mo_counts) <= 23, f"counts={set(mo_counts)}")
    ok("REAL2_dates_le_asof", max_ret_date <= "2026-12-31", f"max_ret_date={max_ret_date}")

    # Non-constant ID steps and same-day same-ticker RV consistency in fills CSV
    same_day_rv = {}
    rv_conflicts = 0
    with open(os.path.join(tdir, "b3_institutional_fills_2023_2026.csv"), encoding="utf-8") as f:
        r = csv.DictReader(f)
        fill_nums = []
        max_fill_d = ""
        for idx, row in enumerate(r):
            if row["trade_date"] > max_fill_d:
                max_fill_d = row["trade_date"]
            if idx < 200:
                fill_nums.append(int(row["fill_id"].split("-")[1]))
            key = (row["trade_date"], row["ticker"])
            prev_rv = same_day_rv.get(key)
            if prev_rv is not None and prev_rv != row["rv_20d_pct"]:
                rv_conflicts += 1
            same_day_rv[key] = row["rv_20d_pct"]
    diffs_f = np.diff(sorted(fill_nums))
    ok("REAL3_nonconstant_fill_ids", len(set(diffs_f.tolist())) > 5, f"unique steps={len(set(diffs_f.tolist()))}")
    ok("REAL4_fills_le_asof", max_fill_d <= "2026-12-31", f"max_fill_d={max_fill_d}")
    ok("REAL6_same_day_rv_unique", rv_conflicts == 0, f"rv_conflicts={rv_conflicts}")

    # B3 Christmas Eve closed, authentic float cap, and weekday-only CVM/FII dates
    import datetime as _dt
    with open(os.path.join(tdir, "b3_trading_calendar_2022_2027.csv"), encoding="utf-8") as f:
        cal_dates = {row["trade_date"] for row in csv.DictReader(f)}
    ok("REAL7_dec24_closed", not any(d.endswith("-12-24") for d in cal_dates), "Dec 24 must be closed on B3")
    with open(os.path.join(tdir, "b3_btc_securities_lending_2023_2026.tsv"), encoding="utf-8") as f:
        max_pool = max(int(row["lender_pool_shares"]) for row in csv.DictReader(f, delimiter="\t"))
    ok("REAL8_btc_pool_cap", max_pool <= 4_500_000_000, f"max_pool={max_pool}")
    wknd_cvm = 0
    with open(os.path.join(tdir, "cvm_peer_fund_disclosures_2022_2026.ndjson"), encoding="utf-8") as f:
        for line in f:
            fd = json.loads(line)["filed_date"]
            if _dt.date.fromisoformat(fd).weekday() >= 5:
                wknd_cvm += 1
    fii_wb = openpyxl.load_workbook(os.path.join(tdir, "b3_fii_dividend_calendar_2026.xlsx"), data_only=True)
    wknd_fii = sum(
        1 for row in fii_wb.active.iter_rows(min_row=2, values_only=True)
        if _dt.date.fromisoformat(str(row[3])).weekday() >= 5 or _dt.date.fromisoformat(str(row[4])).weekday() >= 5
    )
    fii_wb.close()
    ok("REAL9_no_weekend_cvm_fii_dates", wknd_cvm == 0 and wknd_fii == 0, f"wknd_cvm={wknd_cvm}, wknd_fii={wknd_fii}")

    # Physical bounds on intraday resting book CSV
    with open(os.path.join(tdir, "b3_intraday_resting_book_2022_2026.csv"), encoding="utf-8") as f:
        bad_phys = 0
        max_book_d = ""
        for row in csv.DictReader(f):
            if row["trade_date"] > max_book_d:
                max_book_d = row["trade_date"]
            V = float(row["lit_volume_brl_m"])
            vol = float(row["intraday_vol_pct"])
            Q = float(row["submitted_qty_brl_m"])
            F = float(row["executed_fill_brl_m"])
            U = float(row["unfilled_qty_brl_m"])
            if V <= 0 or vol <= 0 or F < -1e-9 or U < -1e-9 or F > Q + 1e-5 or abs((F + U) - Q) > 1e-4:
                bad_phys += 1
    ok("REAL5_book_physics", bad_phys == 0 and max_book_d <= "2026-12-31", f"bad_phys={bad_phys}, max_d={max_book_d}")

    # ---- Distractor Deletion Invariance Test ----
    with tempfile.TemporaryDirectory(prefix="ag1v6_nodist_") as td_no:
        for fn in files:
            if fn in ("Tesouro_Direto_Yield_Bulletin_2026.pdf", "b3_fii_dividend_calendar_2026.xlsx"):
                continue
            shutil.copy2(os.path.join(tdir, fn), os.path.join(td_no, fn))
        res_no = analysis.run_analysis(td_no)
        max_ir_diff = max(
            abs(a["net_ir"] - b["net_ir"])
            for a, b in zip(fig["tier_table"], res_no["tier_table"])
        )
        ok("DIST1_deletion_invariance", res_no["golden_dial"] == fig["golden_dial"] and max_ir_diff < 1e-12, f"diff={max_ir_diff}")

    # ---- Positive-Controlled PDF Text Audit ----
    def _pdf_text(fn):
        doc = fitz.open(os.path.join(tdir, fn))
        txt = "\n".join(pg.get_text() for pg in doc)
        pages = len(doc)
        doc.close()
        return txt, pages

    pol_txt, pol_pg = _pdf_text("Mandate_Capacity_Policy_2027.pdf")
    oms_txt, oms_pg = _pdf_text("B3_PUMA_OMS_Release_Note_2024.pdf")
    tes_txt, tes_pg = _pdf_text("Tesouro_Direto_Yield_Bulletin_2026.pdf")
    ok("PDF1_one_page_each", pol_pg == 1 and oms_pg == 1 and tes_pg == 1, f"pages={(pol_pg, oms_pg, tes_pg)}")
    ok("PDF2_policy_pos_control", "Pinheiros IBrX-Alpha Master FIM" in pol_txt and "1,600.0 bps/yr" in pol_txt and "12.0x AUM/yr" in pol_txt, "positive control")
    ok("PDF3_policy_no_leaks", not any(w in pol_txt.lower() for w in ("greenwood", "fragility", "btc", "lending", "reservoir", "three-way", "1,143", "1,183", "228.2", "327.3", "454.3", "594.9")), "policy leak check")
    ok("PDF4_oms_pos_control", "1 July 2024" in oms_txt and "1 PCT = 100 BPS" in oms_txt and "Ash Wednesday" in oms_txt and "mandate research database" in oms_txt, "OMS positive control")
    ok("PDF5_oms_no_leaks", not any(w in oms_txt.lower() for w in ("securities-lending", "btc", "cvm", "fragility", "reservoir", "three-way")), "OMS leak check")
    ok("PDF6_tesouro_pos_control", "Tesouro Selic 2029" in tes_txt, "Tesouro positive control")

    # ---- Golden XLSX Calc-Cached Formula & Value Audit ----
    g_xlsx = os.path.join(gdir, "pinheiros_2027_capacity_model.xlsx")
    wb_f = openpyxl.load_workbook(g_xlsx, data_only=False)
    wb_v = openpyxl.load_workbook(g_xlsx, data_only=True)
    ok("XLSX1_five_domain_tabs", wb_f.sheetnames == [
        "Executive Capacity Decision", "Active Risk & Fragility",
        "Execution Markout Model", "Intraday Liquidity Replay", "Tier Inputs & Policy",
    ], f"{wb_f.sheetnames}")
    n_formulas = 0
    bad_cached = []
    for sn in wb_f.sheetnames:
        wsf, wsv = wb_f[sn], wb_v[sn]
        for row in wsf.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    n_formulas += 1
                    val = wsv[cell.coordinate].value
                    if val is None or (isinstance(val, str) and any(e in val for e in EXCEL_ERRORS)):
                        bad_cached.append((sn, cell.coordinate, cell.value, val))
    ok("XLSX2_formulas_cached_zero_errors", n_formulas >= 80 and not bad_cached, f"n={n_formulas}, bad={bad_cached[:5]}")

    ws1v = wb_v["Executive Capacity Decision"]
    for idx, row in enumerate(fig["tier_table"]):
        r = 8 + idx
        xl_ir = float(ws1v.cell(row=r, column=9).value)
        xl_vol = float(ws1v.cell(row=r, column=8).value)
        ok(f"XLSX3_tier_{row['tier']}", abs(xl_ir - row["net_ir"]) < 1e-4 and abs(xl_vol - row["s1_active_vol_bps"]) < 0.05,
           f"xl_ir={xl_ir} vs {row['net_ir']}, xl_vol={xl_vol} vs {row['s1_active_vol_bps']}")
    ok("XLSX4_ceiling_kpi", int(round(float(ws1v["D17"].value))) == 250, f"D17={ws1v['D17'].value}")
    wb_f.close()
    wb_v.close()

    # ---- Golden PPTX 7-Slide Audit ----
    g_pptx = os.path.join(gdir, "pinheiros_2027_capacity_committee_deck.pptx")
    prs = Presentation(g_pptx)
    ok("PPTX1_seven_slides", len(prs.slides) == 7, f"slides={len(prs.slides)}")
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    ok("PPTX2_slide1_call", "BRL 250" in s1_txt and "300M" in s1_txt, "slide 1 call")
    all_pptx_txt = "\n".join(
        sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    ok("PPTX3_no_scaffold_terms", not any(w in all_pptx_txt.lower() for w in ("cartesian", "drop-one", "falsification", "f1/f2/f3")), "pptx scaffold check")

    # ---- Zero Em/En Dashes Across All Text Artifacts ----
    for rel in ("prompt.txt", "DESIGN_NOTE.md", "submission.md", "metadata.json"):
        txt = open(os.path.join(TASK_DIR, rel), encoding="utf-8").read()
        ok(f"DASH_{rel}", "\u2014" not in txt and "\u2013" not in txt, f"dash in {rel}")
    ok("DASH_pdfs", "\u2014" not in (pol_txt + oms_txt + tes_txt) and "\u2013" not in (pol_txt + oms_txt + tes_txt), "dash in PDFs")
    ok("DASH_pptx", "\u2014" not in all_pptx_txt and "\u2013" not in all_pptx_txt, "dash in PPTX")

    print(f"ALL CHECKS PASS: {passed} assertions passed (0 failures; {n_formulas} Calc-cached Excel formulas verified).")
    return passed


if __name__ == "__main__":
    run_all_checks()
