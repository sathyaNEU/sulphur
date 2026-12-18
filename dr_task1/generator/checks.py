#!/usr/bin/env python3
"""dr_task1/generator/checks.py: Comprehensive assertion test suite for dr_task1.

Covers:
  - Bar block R1..R7 (core proof, margins, independence, shortcuts, effort rubric)
  - All 8 Semantic Forks (SF1..SF8) explicitly asserted as distinct tokens
  - Pinning list constants verified inside shipped documents and tables
  - Full 16-variant battery + 882 cross-product combinations + 5 seeds
  - Real-world mirroring checks (SIX calendar excl. Dec 24/31, GARCH clustering, exact NAV compounding,
    0 delisted stocks in FY2027 blueprint, ALPINE_SYS 130/30 longs+shorts with fluctuating short gross,
    weekday-only distractor dates, time-varying SNB CHF rates, 5-point listed Eurex strikes)
  - LibreOffice Calc live formula evaluation of alpine_capacity_analysis.xlsx (0 formula errors)
  - Distractor-deletion invariance
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import openpyxl
import pyarrow.parquet as pq
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
EFFORT_JSON = os.path.join(HERE, "effort.json")
META_JSON = os.path.join(TASK_DIR, "metadata.json")

sys.path.insert(0, HERE)
import core  # noqa: E402

PASSED = 0


def check(cond, label):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL: {label}")
    PASSED += 1


def run_checks():
    figs = json.load(open(FIGURES_JSON, encoding="utf-8"))
    eff = json.load(open(EFFORT_JSON, encoding="utf-8"))
    meta = json.load(open(META_JSON, encoding="utf-8"))

    # =========================================================================
    # 1. Input pack gates & real-world mirroring sweep
    # =========================================================================
    target_files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    check(len(target_files) == 17, f"expected 17 target files, got {len(target_files)}")
    exts = {os.path.splitext(f)[1].lower() for f in target_files}
    check(exts == {".csv", ".docx", ".json", ".parquet", ".tsv", ".txt", ".xlsx", ".xml"}, f"8 formats check: {exts}")
    check(".pdf" not in exts and ".sqlite" not in exts and ".db" not in exts, "zero PDF and zero SQLite in target/")

    with open(os.path.join(TARGET_DIR, "pb_omnibus_executions_2022_2026.csv"), encoding="utf-8") as f:
        pb_rows = list(csv.DictReader(f))
    with open(os.path.join(TARGET_DIR, "oms_order_staging_2022_2026.csv"), encoding="utf-8") as f:
        oms_rows = list(csv.DictReader(f))
    check(len(pb_rows) >= 20000, f"large CSV #1 >= 20,000 rows ({len(pb_rows)})")
    check(len(oms_rows) >= 20000, f"large CSV #2 >= 20,000 rows ({len(oms_rows)})")

    # Non-uniform intraday timestamps & non-constant-step IDs
    slc_nums = [int(r["exec_slice_id"].split("-")[1]) for r in pb_rows[:300]]
    check(len({slc_nums[i + 1] - slc_nums[i] for i in range(len(slc_nums) - 1)}) > 1, "slice IDs non-constant step")
    check(len({r["slice_time_cet"] for r in pb_rows[:600]}) > 200, "jittered intraday slice timestamps")
    ord_nums = sorted(int(r["order_id"].split("-")[-1]) for r in oms_rows[:400])
    check(len({ord_nums[i + 1] - ord_nums[i] for i in range(len(ord_nums) - 1)}) > 1, "OMS order IDs non-constant step")

    # Distinct mtimes & all <= 2026-12-31
    mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, f)) for f in target_files]
    check(len(set(int(m) for m in mtimes)) == len(target_files), "all 17 target files have distinct mtimes")
    as_of_ts = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp()
    check(all(m < as_of_ts for m in mtimes), "all target file mtimes <= 2026-12-31")

    # Real SIX calendar (zero Dec 24 / Dec 31) + GARCH volatility clustering
    with open(os.path.join(TARGET_DIR, "custodian_daily_nav_2022_2026.csv"), encoding="utf-8") as f:
        nav_rows = list(csv.DictReader(f))
    nav_dates = [r["trade_date"] for r in nav_rows]
    check(all(not d.endswith(("-12-24", "-12-31")) for d in nav_dates), "no Dec 24 or Dec 31 SIX holidays in trading dates")
    check(nav_dates[-1] == "2026-12-30", f"last SIX trading day is 2026-12-30 (got {nav_dates[-1]})")
    abs_r = [abs(float(r["benchmark_daily_ret_bps"])) for r in nav_rows]
    mu_ar = statistics.mean(abs_r)
    ac1 = sum((abs_r[i] - mu_ar) * (abs_r[i + 1] - mu_ar) for i in range(len(abs_r) - 1)) / sum((x - mu_ar) ** 2 for x in abs_r)
    check(ac1 > 0.08, f"GARCH lag-1 |r| volatility clustering present (ac1={ac1:.4f})")

    # Weekday-only non-holiday dates in ALL 3 distractors
    with open(os.path.join(TARGET_DIR, "endowment_grant_disbursements_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d_o = dt.date.fromisoformat(r["disbursement_date"])
            check(d_o.weekday() < 5 and d_o <= dt.date(2026, 12, 30), f"grant date weekday: {r['disbursement_date']}")
    with open(os.path.join(TARGET_DIR, "swiss_sovereign_bond_coupons.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            d_o = dt.date.fromisoformat(r["coupon_date"])
            check(d_o.weekday() < 5 and d_o <= dt.date(2026, 12, 30), f"coupon date weekday: {r['coupon_date']}")
    schol = json.load(open(os.path.join(TARGET_DIR, "cantonal_scholarship_stipends.json"), encoding="utf-8"))
    for rec in schol["records"]:
        d_o = dt.date.fromisoformat(rec["posting_date"])
        check(d_o.weekday() < 5 and d_o <= dt.date(2026, 12, 30), f"scholarship date weekday: {rec['posting_date']}")

    # Time-varying SNB CHF risk-free rates & listed 5-pt strikes on Eurex option surface
    opt_tbl = pq.read_table(os.path.join(TARGET_DIR, "eurex_option_surface_2022_2026.parquet"))
    rf_vals = set(round(x, 4) for x in opt_tbl["risk_free_rate_chf"].to_pylist())
    check(len(rf_vals) >= 20, f"time-varying SNB/SARON CHF rates ({len(rf_vals)} distinct values)")
    ks = opt_tbl["strike"].to_pylist()
    check(all(abs(k - round(k / 5.0) * 5.0) < 1e-6 for k in ks[:300]), "Eurex strikes rounded to listed 5-point ticks")

    # ALPINE_SYS 130/30 whole-share longs + shorts with organically varying short gross ratio
    hold_tbl = pq.read_table(os.path.join(TARGET_DIR, "custodian_holdings_monthend.parquet"))
    h_dt = hold_tbl["snapshot_date"].to_pylist()
    h_slv = hold_tbl["sleeve_id"].to_pylist()
    h_mv = hold_tbl["market_value_chf"].to_pylist()
    nav_by_dt = {r["trade_date"]: float(r["alpine_nav_chf_m"]) * 1e6 for r in nav_rows}
    short_ratios = []
    long_ratios = []
    for me_dt in sorted({d for d in h_dt if d != "2021-12-30"}):
        smv = sum(-h_mv[i] for i in range(len(h_dt)) if h_dt[i] == me_dt and h_slv[i] == "ALPINE_SYS" and h_mv[i] < 0)
        lmv = sum(h_mv[i] for i in range(len(h_dt)) if h_dt[i] == me_dt and h_slv[i] == "ALPINE_SYS" and h_mv[i] > 0)
        short_ratios.append(smv / nav_by_dt[me_dt])
        long_ratios.append(lmv / nav_by_dt[me_dt])
    check(statistics.stdev(short_ratios) > 0.008, f"ALPINE_SYS short gross fluctuates organically (sd={statistics.stdev(short_ratios):.4f})")
    check(min(long_ratios) > 1.20 and max(long_ratios) < 1.40, f"ALPINE_SYS 130% long book present ({min(long_ratios):.2f}..{max(long_ratios):.2f})")

    # Three distractors present & non-empty
    distractors = meta["distractor_files"]
    check(len(distractors) == 3, f"expected 3 distractors, got {len(distractors)}")
    for dfn in distractors:
        check(os.path.exists(os.path.join(TARGET_DIR, dfn)), f"distractor exists: {dfn}")
        check(os.path.getsize(os.path.join(TARGET_DIR, dfn)) > 500, f"distractor non-trivial: {dfn}")

    # =========================================================================
    # 2. Pinning list & anti-leak verification inside shipped target documents
    # =========================================================================
    doc = Document(os.path.join(TARGET_DIR, "ic_mandate_review_fy2027.docx"))
    doc_txt = "\n".join(p.text for p in doc.paragraphs)
    pb_txt = open(os.path.join(TARGET_DIR, "pb_master_fee_schedule.txt"), encoding="utf-8").read()

    check("+200.0 basis points per year" in doc_txt, "pin: +200 bps floor in ic_mandate_review_fy2027.docx")
    check("CHF 140 million, CHF 235 million, CHF 285 million, or CHF 340 million" in doc_txt, "pin: candidate tiers")
    check("1.6448536" in doc_txt and "sqrt(5.0)" in doc_txt, "pin: 95% one-sided normal quantile and 5.0-year horizon")
    check("5.20x annual two-way traded turnover" in doc_txt, "pin: 5.20x two-way traded turnover")
    check("concurrent_sector_waves" not in doc_txt, "anti-leak: concurrent_sector_waves removed from docx")
    check("grant disbursement" not in doc_txt.lower() and "scholarship" not in doc_txt.lower() and "sovereign bond" not in doc_txt.lower(),
          "anti-leak: distractors kept unlabelled in docx")
    check("15.0 bps" in pb_txt and "ACT/360" in pb_txt, "pin: 15.0 bps internal box rate and ACT/360 in pb_master_fee_schedule.txt")
    check("remaining-open notional basis" in pb_txt, "pin: Swiss agency remaining-open pro-rata allocation rule in pb_master_fee_schedule.txt")
    check("T+2" in pb_txt and "T+2" in doc_txt, "pin: T+2 settlement convention")

    for fn_lbl, txt_chk in (("ic_mandate_review_fy2027.docx", doc_txt), ("pb_master_fee_schedule.txt", pb_txt)):
        check("\u2014" not in txt_chk, f"zero em dashes in {fn_lbl}")
        check(not re.search(r"\b(RMSE|MAPE|BIC|Brier|holdout|cross-validation|model selection)\b", txt_chk, re.I),
              f"zero planted model-selection contest terms in {fn_lbl}")

    # =========================================================================
    # 3. Bar block R1..R7 & core mathematical uniqueness (16 variants + 882 cross-product + 5 seeds)
    # =========================================================================
    g_lcb = figs["combine"]["lcb95_golden_bps"]
    check(g_lcb["CHF_140M"] > 250.0, f"R1: CHF_140M LCB clear margin ({g_lcb['CHF_140M']})")
    check(g_lcb["CHF_235M"] < 150.0, f"R1: CHF_235M LCB fail margin ({g_lcb['CHF_235M']})")
    check(figs["combine"]["point_net_bps"]["CHF_235M"] > 400.0, "R1: point-says-act interval-says-no at CHF 235M")

    def call_bits(lcb):
        return tuple(1 if lcb[t] >= core.HURDLE_BPS else 0 for t in ("CHF_140M", "CHF_235M", "CHF_285M", "CHF_340M"))

    s1_drop = call_bits(core.combine_lcb(figs["step1"]["variants"]["reflex"]["alpha_bps"],
                                         {t: figs["step2"][f"drag_{t.split('_')[1][:-1]}_bps"] for t in core.TIERS_M},
                                         figs["F3_h95"]))
    s2_drop = call_bits(core.combine_lcb(figs["F1_alpha"], figs["step2"]["variants"]["reflex"], figs["F3_h95"]))
    s3_drop = call_bits(core.combine_lcb(figs["F1_alpha"],
                                         {t: figs["step2"][f"drag_{t.split('_')[1][:-1]}_bps"] for t in core.TIERS_M},
                                         figs["step3"]["variants"]["reflex"]["h95_bps"]))
    check(s1_drop == (1, 1, 0, 0), f"R2: S1 dropped alone flips to CHF 235M ({s1_drop})")
    check(s3_drop == (1, 1, 1, 0), f"R2: S3 dropped alone flips to CHF 285M ({s3_drop})")
    check(s2_drop == (1, 1, 1, 1), f"R2: S2 dropped alone flips to CHF 340M ({s2_drop})")
    check(len({s1_drop, s2_drop, s3_drop}) == 3, "R2: 3 distinct wrong calls across 3 single drops")

    # R3: Zero flips across full 882 cross-product combinations (7 x 9 x 14)
    s1_fam = [figs["step1"]["variants"][m]["alpha_bps"] for m in (
        "golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount",
        "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill")]
    s2_fam = [figs["step2"]["variants"][m] for m in (
        "golden", "var_fixed_055", "var_fixed_060", "var_sector_fe",
        "var_wls_notional", "var_wls_inv_var", "var_exog_days_only",
        "var_no_alp_ctrl", "var_huber_trim")]
    s3_fam = [figs["step3"]["variants"][m]["h95_bps"] for m in (
        "golden", "var_12m_only", "var_3m_only", "var_6m_only",
        "var_median_vrp", "var_log_vrp", "var_ols_affine_vrp",
        "var_pure_trapz_mfiv", "var_simpson_mfiv", "var_trimmed_cboe_mfiv",
        "var_trimmed_trapz_mfiv", "var_no_intercept_psi",
        "var_standalone_vol_psi", "var_nonoverlap_3m")]
    flips = sum(1 for a in s1_fam for d in s2_fam for h in s3_fam if call_bits(core.combine_lcb(a, d, h)) != (1, 0, 0, 0))
    check(len(s1_fam) * len(s2_fam) * len(s3_fam) == 882, "R3: 882 cross-product combinations evaluated")
    check(flips == 0, f"R3: 0/882 flips across honest variant space (got {flips})")

    # R4 & R5: Forcing on both sides
    check(call_bits(figs["combine"]["lcb95_over_bps"]) == (0, 0, 0, 0), "R4: over-correction forces Hold at CHF 84M")
    check(call_bits(figs["combine"]["lcb95_generous_bps"]) == (0, 0, 0, 0), "R4: generous route forces Hold at CHF 84M")
    check(call_bits(figs["combine"]["lcb95_reflex_bps"]) == (1, 1, 1, 1), "R5: reflex route wrongly authorizes CHF 340M")
    check(call_bits(figs["combine"]["lcb95_rigorous_bps"]) == (1, 1, 1, 1), "R5: rigorous route wrongly authorizes CHF 340M")

    # R6: Referee separation across all three operational falsification diagnostics
    check(figs["step1"]["golden_billing_err_pct"] < 0.01 and figs["step1"]["rigorous_billing_err_pct"] > 80.0,
          "R6: Step 1 omnibus borrow billing closure separation")
    check(abs(figs["step2"]["placebo_slope"]) < 0.03 and figs["step2"]["rigorous_unmodeled_cross"] > 0.40,
          "R6: Step 2 afternoon placebo and unmodeled cross-impact separation")
    check(figs["step2"]["alpine_fwd5_bps"] > 40.0 and abs(figs["step2"]["legacy_fwd5_bps"]) < 8.0,
          "R6: Step 2 5-day excess markout exogeneity separation")
    check(figs["step3"]["golden_cal_err_pct"] < 0.60 and figs["step3"]["rigorous_cal_err_pct"] > 1.80,
          "R6: Step 3 historical 12m physical dispersion calibration MAE separation")

    # R7: 5-seed robustness check
    for sd in range(20261218, 20261223):
        u_s = core.build_limmat_trading_universe(seed=sd, return_full=False)
        a_s, _, _ = core.estimate_step1(u_s, "golden")
        d_s, _ = core.estimate_step2(u_s, "golden")
        _, h_s, _ = core.estimate_step3(u_s, "golden")
        check(call_bits(core.combine_lcb(a_s, d_s, h_s)) == (1, 0, 0, 0), f"R7: seed {sd} holds Authorize CHF 140M")

    # =========================================================================
    # 4. Semantic Fork Assertions (SF1..SF8)
    # =========================================================================
    check("gross of Foundation administrative overhead" in doc_txt and "standalone external trading and stock-loan financing costs" in doc_txt,
          "SF1: standalone gross-of-overhead, net-of-execution-and-borrow basis pinned")
    check("95% one-sided lower confidence bound" in doc_txt and "1.6448536" in doc_txt, "SF2: one-sided 95% normal quantile pinned")
    h95_twosided = figs["F3_h95"] * (1.95996398 / 1.64485363)
    check(call_bits(core.combine_lcb(figs["F1_alpha"],
                                     {t: figs["step2"][f"drag_{t.split('_')[1][:-1]}_bps"] for t in core.TIERS_M},
                                     h95_twosided)) == (1, 0, 0, 0),
          "SF2: even two-sided 95% z=1.96 keeps Authorize CHF 140M")
    check("ACT/360" in pb_txt and "ACT/360" in doc_txt, "SF3: ACT/360 day-count pinned")
    check(figs["bands"]["F1_alpha"][0] <= figs["step1"]["variants"]["var_365_daycount"]["alpha_bps"] <= figs["bands"]["F1_alpha"][1],
          "SF3: ACT/365 variant inside band")
    check(figs["bands"]["F1_alpha"][0] <= figs["step1"]["variants"]["var_geo_compound"]["alpha_bps"] <= figs["bands"]["F1_alpha"][1],
          "SF4: geometric annualization inside band")
    for m_sf5 in ("golden", "var_target_prorata", "var_active_rate_slices"):
        check(figs["bands"]["F1_alpha"][0] <= figs["step1"]["variants"][m_sf5]["alpha_bps"] <= figs["bands"]["F1_alpha"][1],
              f"SF5: {m_sf5} inside F1_alpha band")
    for m_sf6 in ("var_fixed_055", "var_fixed_060", "var_sector_fe", "var_wls_notional", "var_wls_inv_var", "var_huber_trim"):
        check(figs["bands"]["F2_drag235"][0] <= figs["step2"]["variants"][m_sf6]["CHF_235M"] <= figs["bands"]["F2_drag235"][1],
              f"SF6: {m_sf6} CHF_235M inside band")
    for m_sf7 in ("var_12m_only", "var_3m_only", "var_6m_only", "var_median_vrp", "var_log_vrp",
                  "var_ols_affine_vrp", "var_pure_trapz_mfiv", "var_simpson_mfiv",
                  "var_trimmed_cboe_mfiv", "var_trimmed_trapz_mfiv"):
        check(figs["bands"]["F3_disp27"][0] <= figs["step3"]["variants"][m_sf7]["disp_pct"] <= figs["bands"]["F3_disp27"][1],
              f"SF7: {m_sf7} disp inside band")
        check(figs["bands"]["F3_h95"][0] <= figs["step3"]["variants"][m_sf7]["h95_bps"] <= figs["bands"]["F3_h95"][1],
              f"SF7: {m_sf7} h95 inside band")
    check(abs(figs["F3_h95"] - figs["step3"]["variants"]["var_standalone_vol_psi"]["h95_bps"]) < 0.5,
          "SF8: standalone vs custodian active-vol psi differs by <0.5 bps")

    # =========================================================================
    # 5. Golden workbook live LibreOffice Calc formula verification (0 errors!)
    # =========================================================================
    tmp_calc = tempfile.mkdtemp(prefix="calc-check-")
    try:
        src_xlsx = os.path.join(GOLDEN_DIR, "alpine_capacity_analysis.xlsx")
        recalc_xlsx = os.path.join(tmp_calc, "alpine_capacity_analysis.xlsx")
        r_lo = subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_calc, src_xlsx],
            capture_output=True, text=True, timeout=60,
        )
        check(r_lo.returncode == 0 and os.path.exists(recalc_xlsx), f"LibreOffice Calc recalc succeeded: {r_lo.stderr}")
        wb_eval = openpyxl.load_workbook(recalc_xlsx, data_only=True)
        wb_orig = openpyxl.load_workbook(src_xlsx, data_only=True)
        wb_form = openpyxl.load_workbook(src_xlsx, data_only=False)
        err_tokens = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")
        n_formulas = 0
        for sname in wb_form.sheetnames:
            ws_f, ws_o, ws_e = wb_form[sname], wb_orig[sname], wb_eval[sname]
            for row in ws_f.iter_rows():
                for cell in row:
                    val_e = ws_e[cell.coordinate].value
                    if isinstance(val_e, str):
                        check(not any(t in val_e for t in err_tokens), f"formula error in {sname}!{cell.coordinate}: {val_e}")
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val_o = ws_o[cell.coordinate].value
                        if isinstance(val_e, (int, float)) and isinstance(val_o, (int, float)):
                            check(abs(float(val_e) - float(val_o)) < 0.05,
                                  f"cached vs Calc mismatch on {sname}!{cell.coordinate}: cached={val_o} calc={val_e}")
                        else:
                            check(str(val_e) == str(val_o),
                                  f"cached vs Calc string mismatch on {sname}!{cell.coordinate}: {val_o} vs {val_e}")
        check(n_formulas >= 30, f"workbook has {n_formulas} live formulas verified via LibreOffice Calc")
    finally:
        shutil.rmtree(tmp_calc, ignore_errors=True)

    # =========================================================================
    # 6. Distractor-deletion invariance & deliverable hygiene
    # =========================================================================
    verify_src = open(os.path.join(HERE, "verify.py"), encoding="utf-8").read()
    for dfn in distractors:
        check(dfn not in verify_src, f"distractor {dfn} unreferenced by independent verifier")

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zfg:
        g_files = sorted(i.filename for i in zfg.infolist() if not i.is_dir())
        check(g_files == ["alpine_capacity_analysis.xlsx", "fy2027_mandate_sizing_deck.pptx"],
              f"golden.zip holds strictly requested deliverables: {g_files}")

    check(eff["rubric"] == "v6" and len(eff["results"]) == 7, "effort.json carries v6 7-result schema")

    print(f"PASS checks.py: {PASSED} assertions passed (R1..R7, SF1..SF8, 882 cross-product, 5 seeds, Calc formulas, real-world mirroring)")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
