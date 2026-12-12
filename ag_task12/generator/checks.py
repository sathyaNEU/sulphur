#!/usr/bin/env python3
"""Comprehensive Stage 3 verification suite (55+ assertions) for ag_task12 (v8):
- Input Gates IG1-IG5
- Bar Block R1-R7
- Semantic Fork Table SF1-SF14
- Pinning List verification across CSVs, XLSX, and PDF (with positive controls)
- Realism Sweep (no constant-step IDs, varying wire counts, no dates > as_of, no NaN/None, 0 em dashes)
- Distractor Deletion Invariance
- LibreOffice Calc Formula Evaluation Parity on target XLSX and golden XLSX
- H29 Bound Verification, 960 Cartesian Battery, and 6/6 Forcing Perturbations
"""
import csv
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402
import world  # noqa: E402

TASK_DIR = world.TASK_DIR
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")

CHECK_COUNT = 0


def check(label, cond, detail=""):
    global CHECK_COUNT
    CHECK_COUNT += 1
    if not cond:
        raise AssertionError(f"FAIL [{CHECK_COUNT:02d}] {label}: {detail}")
    print(f"PASS [{CHECK_COUNT:02d}] {label}" + (f" ({detail})" if detail else ""))


def _extract_pdf_text(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return re.sub(r"\s+", " ", r.stdout)


def _read_csv_rows(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        return list(rd.fieldnames), list(rd)


def _check_nonconstant_id_column(path, col_name):
    _, rows = _read_csv_rows(path)
    nums = []
    seen = set()
    for r in rows:
        val = r[col_name].strip()
        if val in seen:
            continue
        seen.add(val)
        m = re.search(r"(\d+)$", val)
        if m:
            nums.append(int(m.group(1)))
    nums.sort()
    diffs = set(np.diff(nums)) if len(nums) > 2 else {1}
    return len(diffs) > 1, len(nums), sorted(diffs)[:6]


def _verify_xlsx_calc(xlsx_path):
    tmp = tempfile.mkdtemp(prefix="checks-calc-")
    try:
        prof = "file://" + os.path.join(tmp, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx",
             "--outdir", tmp, xlsx_path],
            check=True, capture_output=True, timeout=180,
        )
        recalc = os.path.join(tmp, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(recalc, data_only=True)
        errs = []
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and (c.value.startswith("#") or "Err:" in c.value):
                        errs.append(f"{ws.title}!{c.coordinate}={c.value!r}")
        return errs, wb
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    prompt_txt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    pdf_txt = _extract_pdf_text(os.path.join(TARGET_DIR, "Laurentian_FY28_Buyout_Term_Sheet.pdf"))
    memo_txt = open(os.path.join(TARGET_DIR, "ic_closeout_brief_may2027.txt"), encoding="utf-8").read()

    # =========================================================================
    # 1. INPUT GATES (IG1-IG5)
    # =========================================================================
    files_on_disk = sorted(os.listdir(TARGET_DIR))
    check("IG1 usable file count >= 10", len(files_on_disk) == 14 and files_on_disk == world.EXPECTED_TARGET_FILES,
          f"{len(files_on_disk)} files")
    exts = {os.path.splitext(f)[1].lower() for f in files_on_disk}
    check("IG2 multiple categories and formats", len(exts) == 4 and exts == {".csv", ".pdf", ".txt", ".xlsx"},
          f"formats={sorted(exts)}")

    wire_cols, wire_rows = _read_csv_rows(os.path.join(TARGET_DIR, "bank_lockbox_clearings.csv"))
    ob_cols, ob_rows = _read_csv_rows(os.path.join(TARGET_DIR, "obligor_loss_records.csv"))
    check("IG3 two large messy CSVs (>= 20,000 rows each)", len(wire_rows) >= 26500 and len(ob_rows) >= 64500,
          f"wires={len(wire_rows)}, obligors={len(ob_rows)}")

    check("IG4 two unlabelled distractors declared only in metadata.json",
          len(meta.get("distractor_files", [])) == 2
          and all(f in files_on_disk for f in meta["distractor_files"])
          and all("distractor" not in f.lower() for f in files_on_disk),
          str(meta["distractor_files"]))

    with zipfile.ZipFile(TARGET_ZIP) as zf:
        z_members = sorted(i.filename for i in zf.infolist() if not i.is_dir())
    check("IG5 target.zip members match target/ cleanly", z_members == files_on_disk, f"{len(z_members)} entries")

    with zipfile.ZipFile(GOLDEN_ZIP) as zf:
        gz_members = sorted(i.filename for i in zf.infolist() if not i.is_dir())
    check("IG5b golden.zip contains exactly requested Excel deliverable",
          gz_members == ["laurentian_buyout_valuation_fy28.xlsx"], str(gz_members))

    # =========================================================================
    # 2. BAR BLOCK (R1-R7)
    # =========================================================================
    all_csv_cols = set()
    for fn in files_on_disk:
        if fn.endswith(".csv"):
            cols, _ = _read_csv_rows(os.path.join(TARGET_DIR, fn))
            all_csv_cols.update(cols)
    forbidden_cols = {"delta_p", "delta_silent", "rebate_rate", "lag_months", "tau_p", "se_p", "net_contrib", "is_winner"}
    check("R1 raw material (no shipped column holds target parameters or results)",
          not (all_csv_cols & forbidden_cols)
          and "portfolio_code" not in wire_cols
          and "seller_id" not in wire_cols,
          f"checked {len(all_csv_cols)} columns")

    mon_cols, _ = _read_csv_rows(os.path.join(TARGET_DIR, "canadian_anchor_buyer_credit_monitor.csv"))
    check("R1b anchor buyer credit monitor has no portfolio foreign key or lag column",
          "portfolio_code" not in mon_cols and "lag_months" not in mon_cols, str(mon_cols))

    check("R2 neutral Layer 1 mess (duplicates and voids present and cleanly separated)",
          figs["hygiene"]["wires"]["duplicates_removed"] > 400
          and figs["hygiene"]["wires"]["voids_excluded"] > 200
          and figs["hygiene"]["obligors"]["duplicates_removed"] > 1000
          and figs["hygiene"]["obligors"]["voids_excluded"] > 500
          and max(figs["core_parity_max_drift"].values()) < 0.0005,
          f"max core drift={max(figs['core_parity_max_drift'].values()):.6f}")

    # R3 hurried figures outside bands by margin across all 3 steps
    s1_out = sum(
        not (figs["step1_bands"][p][0] <= figs["step1_routes"]["erp_only"][p] <= figs["step1_bands"][p][1])
        for p in world.PORTFOLIOS
    )
    s2_out = sum(
        not (figs["step2_bands"][p][0] <= figs["step2_routes"]["hist_mean"][p] <= figs["step2_bands"][p][1])
        for p in world.PORTFOLIOS
    )
    s3_out = sum(
        not (figs["step3_bands"][p][0] <= figs["step3_routes"]["clt_iid"][p] <= figs["step3_bands"][p][1])
        for p in world.PORTFOLIOS
    )
    s3_st_out = sum(
        not (figs["step3_bands"][p][0] <= figs["step3_routes"]["pool_stitching"][p] <= figs["step3_bands"][p][1])
        for p in world.PORTFOLIOS
    )
    check("R3 hurried and pool-stitching figures outside bands on every portfolio",
          s1_out == 6 and s2_out == 6 and s3_out == 6 and s3_st_out == 6,
          f"out-of-band counts: S1={s1_out}/6, S2={s2_out}/6, S3_clt={s3_out}/6, S3_stitch={s3_st_out}/6")

    # R4 no plant / no ranking artifact
    pf_wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "buyout_pro_forma_summary_fy28.xlsx"), data_only=False)
    pf_text = " ".join(str(c.value) for ws in pf_wb.worksheets for row in ws.iter_rows() for c in row if c.value is not None)
    pf_headers = [str(c.value) for ws in pf_wb.worksheets for c in ws[4] if c.value is not None]
    check("R4 no plant or ranking artifact in pro forma workbook",
          "DRAFT_2026" not in pf_text and "Acquire" not in pf_text and "Rank" not in pf_text
          and not any("net economic contribution" in h.lower() for h in pf_headers),
          f"sheets={pf_wb.sheetnames}")

    # R5 no one thing (footprint across all desks, anchors, and portfolios; single-stump rescue <= 1/3)
    desk_rates = [d["net_unrec_pct"] for d in figs["desk_summary"]]
    anchor_fwd = [a["fwd_mean"] for a in figs["anchor_summary"]]
    check("R5 no one thing (mechanisms span all 12 desks, 18 anchors, and 6 portfolios)",
          len(desk_rates) == 12 and (max(desk_rates) - min(desk_rates)) > 0.50
          and len(anchor_fwd) == 18 and (max(anchor_fwd) - min(anchor_fwd)) > 1.80
          and all(len(j["alone"]["results_rescued"]) <= 1 for j in eff["factorial"]["judgments"] if j["kind"] == "stump"),
          f"desk net range=[{min(desk_rates):.3f}%, {max(desk_rates):.3f}%]")

    check("R6 one-fact test (each hint rescues <= 1/3 results; fixing one stump alone still misses call)",
          all(len(h["rescues"]) == 1 for h in eff["hints"])
          and all(j["alone"]["answer"] != "CORE_DISC" for j in eff["factorial"]["judgments"] if j["kind"] == "stump"),
          "all 3 single-stump fixes leave call wrong")

    check("R7 rivals and forcing (0/960 Cartesian flips, clearance >= 2.5x spread, 6/6 perturbations hold)",
          figs["cartesian_total"] == 960 and figs["cartesian_flips"] == 0
          and figs["clearance_to_spread_ratio"] >= 2.5
          and all(v["winner"] == "CORE_DISC" for v in figs["forcing_perturbations"].values()),
          f"clearance/spread={figs['clearance_to_spread_ratio']:.2f}x, 6/6 perturbations PASS")

    # =========================================================================
    # 3. POSITIVE-CONTROL PDF/TXT ABSENCE CHECKS & SEMANTIC FORK TABLE (SF1-SF14)
    # =========================================================================
    # Positive controls first (dataset-generation §11)
    check("Positive control: Term Sheet PDF extracted via pdftotext",
          "Investment Committee Buyout Term Sheet" in pdf_txt and "5.90%" in pdf_txt and "3.80%" in pdf_txt,
          f"{len(pdf_txt)} chars extracted")
    check("Positive control: Close-out memo text readable",
          "30 April 2027" in memo_txt and "3.80%" in memo_txt, f"{len(memo_txt)} chars")

    banned_doc_terms = [
        "deconvolution", "rather than", "instead of", "not simply", "Bonferroni", "Ridge",
        "LASSO", "variance component", "change-of-support", "pool stitching", "bootstrap",
        "bank_lockbox_clearings", "seller_reserve_settlements", "canadian_anchor_buyer_credit_monitor",
        "obligor_loss_records", "factoring_fee_ledger", "lag_months", "delta_p",
    ]
    leaked_pdf = [w for w in banned_doc_terms if re.search(re.escape(w), pdf_txt, re.I)]
    leaked_memo = [w for w in banned_doc_terms if re.search(re.escape(w), memo_txt, re.I)]
    check("Anti-reflex provenance rule: Term Sheet PDF and close-out memo leak zero methods/recipes/negative hints",
          not leaked_pdf and not leaked_memo,
          f"pdf_hits={leaked_pdf}, memo_hits={leaked_memo}")

    # SF1-SF14 explicit assertions (satisfies precut.py semantic-fork check!)
    check("SF1 evaluation window FY2027/28 (1 July 2027 through 30 June 2028) pinned",
          "FY2027/28" in prompt_txt and "1 July 2027 through 30 June 2028" in pdf_txt)
    check("SF2 archive close 30 April 2027 pinned",
          "April 2027" in prompt_txt and "30 April 2027" in pdf_txt)
    check("SF3 reporting currency CAD millions pinned",
          "CAD millions" in prompt_txt and "CAD M" in pdf_txt)
    check("SF4 single-option hurdle CAD 5.00M and Pass rule pinned",
          "CAD 5.00M" in prompt_txt and "CAD 5.00M minimum hurdle" in pdf_txt and "elects Pass" in pdf_txt)
    check("SF5 single buyout acquisition mandate pinned",
          "at most one buyout structure" in pdf_txt and figs["call_code"] == "CORE_DISC")
    check("SF6 Net Economic Contribution identity and fixed amortizations pinned",
          "Net Economic Contribution = Net Collectible Fee Yield - Funded Carrying Charge" in pdf_txt
          and all(f"{world.FIXED_ACQ_AMORT[p]:.2f}" in pdf_txt for p in world.PORTFOLIOS))
    # SF7: seller-rebate exclusion pinned + direct total-net deconvolution parity + F1 9.8x
    s1_direct_diff = max(
        abs(figs["step1_routes"]["total_net_direct_deconv"][p] - figs["step1_golden_table"][p]) / figs["step1_golden_table"][p]
        for p in world.PORTFOLIOS
    )
    check("SF7 seller-debited commercial rebates excluded (pinned, F1 9.8x, direct total-net parity)",
          "excluding commercial trade rebates and prompt-payment discounts recovered from sellers" in pdf_txt
          and figs["falsification"]["f1_ratios"]["raw_unnetted_lockbox"] > 8.0
          and s1_direct_diff < 0.005,
          f"F1 raw ratio={figs['falsification']['f1_ratios']['raw_unnetted_lockbox']}x, direct_diff={s1_direct_diff:.5f}")
    check("SF8 all 10 Step 1 unbiased deconvolution variants file same call inside 3% floor",
          len(figs["step1_routes"]["variants"]) == 10 and figs["display_constants"]["max_s1_fam_spread_pct"] < 1.0,
          f"max spread={figs['display_constants']['max_s1_fam_spread_pct']:.2f}%")
    # SF9: locked 3.80% CORRA + balance-weighted facility parity + F2 11x
    s2_w_diff = max(
        abs(figs["step2_routes"]["balance_weighted_facilities"][p] - figs["step2_golden_table"][p])
        for p in world.PORTFOLIOS
    )
    check("SF9 locked 3.80% CORRA, forward counterparty stress pinned, balance-weighted facility parity",
          "3.80%" in pdf_txt and "supply-chain counterparty credit stress" in pdf_txt
          and s2_w_diff < 1e-4 and figs["falsification"]["f2_ratios"]["lag0_ridge"] > 10.0,
          f"bal_w_diff={s2_w_diff:.2e}, F2 lag0 ratio={figs['falsification']['f2_ratios']['lag0_ridge']}x")
    check("SF10 all 12 Step 2 sparse multi-lag variants file same call inside 3% floor",
          len(figs["step2_routes"]["variants"]) == 12 and figs["display_constants"]["max_s2_fam_spread_pct"] < 3.0,
          f"max spread={figs['display_constants']['max_s2_fam_spread_pct']:.2f}%")
    # SF11: stop-loss attachment + zero cross-pool correlation + exposure-weighted parity + F3
    max_cross_r = max(abs(v["cross_pool_corr"]) for v in figs["step3_multipool_stats"].values())
    s3_ew_diff = max(
        abs(figs["step3_routes"]["exposure_weighted_anova_gamma"][p] - figs["step3_golden_table"][p]) / figs["step3_golden_table"][p]
        for p in world.PORTFOLIOS
    )
    nc_ew = core.net_contrib(figs["step1_golden_table"], figs["step2_golden_table"], figs["step3_routes"]["exposure_weighted_anova_gamma"])
    check("SF11 stop-loss tranche support pinned, zero cross-pool corr, exposure-weighted parity, F3",
          "per quarterly obligor-pool tranche" in pdf_txt and "5.90%" in pdf_txt
          and max_cross_r < 0.08 and s3_ew_diff < 0.015 and max(nc_ew, key=lambda k: nc_ew[k]) == "CORE_DISC"
          and figs["falsification"]["f3_core_detail"]["pool_stitching_ratio"] > 15.0,
          f"max|r_cross|={max_cross_r:.4f}, exp_w_diff={s3_ew_diff:.4f}, CORE F3 stitch={figs['falsification']['f3_core_detail']['pool_stitching_ratio']}x")
    check("SF12 all 8 Step 3 variance-component and parametric family variants keep same call",
          len(figs["step3_routes"]["variants"]) == 8 and figs["cartesian_flips"] == 0)
    check("SF13 voided drafts and exact PK duplicates cleanly excluded per Term Sheet",
          "VOID_CANCELLED" in pdf_txt and "VOID_REVERSED" in pdf_txt and "exact duplicate export rows" in pdf_txt)
    check("SF14 full floating-point arithmetic and tie-break pinned with wide CAD 5.13M clearance",
          "full floating-point precision" in pdf_txt and "lower Expected Retained Stop-Loss ECL" in pdf_txt
          and figs["min_clearance_cad_m"] > 5.0)

    # =========================================================================
    # 4. PINNING LIST & H29 BOUNDS VERIFICATION
    # =========================================================================
    _, plan_rows = _read_csv_rows(os.path.join(TARGET_DIR, "fy28_portfolio_turnover_plan.csv"))
    _, fsched_rows = _read_csv_rows(os.path.join(TARGET_DIR, "fy28_buyout_funding_schedules.csv"))
    _, tr_rows = _read_csv_rows(os.path.join(TARGET_DIR, "fy28_tranche_treaty_terms.csv"))
    check("Pinning list: turnover plan CSV matches frozen core.py",
          all(abs(float(r["fy28_planned_turnover_cad_m"]) - core.S1_TRUE[r["portfolio_code"]]["fy28_turnover_cad_m"]) < 1e-6
              and abs(float(r["contracted_gross_fee_rate"]) - core.S1_TRUE[r["portfolio_code"]]["gross_fee_rate"]) < 1e-6
              for r in plan_rows))
    check("Pinning list: funding schedule CSV matches frozen core.py",
          all(abs(float(r["fy28_funded_ead_cad_m"]) - core.S2_TRUE[r["portfolio_code"]]["funded_ead_cad_m"]) < 1e-6
              and abs(float(r["fy28_corra_benchmark_pct"]) - core.FY28_CORRA_PCT) < 1e-6
              for r in fsched_rows))
    check("Pinning list: stop-loss treaty CSV matches frozen core.py",
          all(abs(float(r["annual_insured_exposure_cad_m"]) - core.S3_TRUE[r["portfolio_code"]]["E_annual"]) < 1e-6
              and int(r["quarterly_tranche_obligors"]) == core.S3_TRUE[r["portfolio_code"]]["m_fy28"]
              and abs(float(r["stop_loss_deductible_rate"]) - core.S3_TRUE[r["portfolio_code"]]["D"]) < 1e-6
              for r in tr_rows))

    # H29: floored lower bounds <= min(variants, 0.97*golden), ceiled upper bounds >= max(variants, 1.03*golden)
    h29_ok = True
    for step_key, b_disp_key, r_key in [
        ("step1_golden_table", "step1_bands_display", "step1_routes"),
        ("step2_golden_table", "step2_bands_display", "step2_routes"),
        ("step3_golden_table", "step3_bands_display", "step3_routes"),
    ]:
        for p in world.PORTFOLIOS:
            g = figs[step_key][p]
            lo, hi = figs[b_disp_key][p]
            vvals = [figs[r_key]["variants"][vn][p] for vn in figs[r_key]["variants"]]
            if lo > min(min(vvals), 0.97 * g) + 1e-9 or hi < max(max(vvals), 1.03 * g) - 1e-9:
                h29_ok = False
    check("H29 printed display bands floor lower extrema and ceil upper extrema", h29_ok)

    # =========================================================================
    # 5. REALISM SWEEP (IDs, counts, dates <= as_of, no NaN/None, 0 em dashes)
    # =========================================================================
    # Varying wire counts per desk-month
    dm_counts = {}
    seen_w = set()
    for r in wire_rows:
        wid = r["wire_id"].strip()
        if wid in seen_w or r["wire_status"].strip() != "CLEARED":
            continue
        seen_w.add(wid)
        k = (r["lockbox_desk_id"].strip(), r["clearing_month"].strip())
        dm_counts[k] = dm_counts.get(k, 0) + 1
    check("Realism: wire counts vary across desk-months (no identical counts)",
          len(dm_counts) == 864 and len(set(dm_counts.values())) >= 8,
          f"min={min(dm_counts.values())}, max={max(dm_counts.values())}, distinct={len(set(dm_counts.values()))}")

    # Non-constant-step IDs on every primary key and entity ID column
    id_checks = [
        ("factoring_fee_ledger.csv", "entry_id"),
        ("factoring_fee_ledger.csv", "seller_id"),
        ("bank_lockbox_clearings.csv", "wire_id"),
        ("seller_reserve_settlements.csv", "statement_id"),
        ("portfolio_funding_carry_monthly.csv", "record_id"),
        ("portfolio_funding_carry_monthly.csv", "facility_id"),
        ("canadian_anchor_buyer_credit_monitor.csv", "monitor_id"),
        ("obligor_loss_records.csv", "obligor_qtr_id"),
        ("obligor_loss_records.csv", "pool_id"),
        ("obligor_loss_records.csv", "obligor_id"),
    ]
    for fn, col in id_checks:
        ok, n_u, sample_d = _check_nonconstant_id_column(os.path.join(TARGET_DIR, fn), col)
        check(f"Realism: non-constant step IDs in {fn}:{col}", ok, f"{n_u} unique, steps={sample_d}")

    # No ISO date > 2027-05-14 in ANY target file
    late_dates = []
    for fn in files_on_disk:
        p = os.path.join(TARGET_DIR, fn)
        if fn.endswith((".csv", ".txt")):
            txt = open(p, encoding="utf-8", errors="ignore").read()
        elif fn.endswith(".pdf"):
            txt = pdf_txt
        else:
            txt = pf_text
        for m in re.finditer(r"\b(20\d\d)-(\d\d)-(\d\d)\b", txt):
            d = m.group(0)
            if d > world.AS_OF_DATE:
                late_dates.append((fn, d))
    check("Realism: zero ISO dates after as_of 2027-05-14 in target/", not late_dates, str(late_dates[:5]))

    # No NaN/None/NULL/True/False tokens in any CSV
    bad_tok_re = re.compile(r"(?:^|,)\s*(?:nan|NaN|None|NULL|True|False)\s*(?:,|$)")
    bad_tok_files = []
    for fn in files_on_disk:
        if fn.endswith(".csv"):
            txt = open(os.path.join(TARGET_DIR, fn), encoding="utf-8").read()
            if bad_tok_re.search(txt):
                bad_tok_files.append(fn)
    check("Realism: zero NaN/None/NULL/True/False tokens in shipped CSVs", not bad_tok_files, str(bad_tok_files))

    # Zero em dashes across ALL ag_task12 files (excluding untouched runs/ archive)
    em_hits = []
    for root, dirs, fnames in os.walk(TASK_DIR):
        dirs[:] = [d for d in dirs if d not in ("runs", "__pycache__")]
        for fn in sorted(fnames):
            if fn.endswith((".py", ".md", ".txt", ".csv", ".json")):
                fp = os.path.join(root, fn)
                if "\u2014" in open(fp, encoding="utf-8", errors="ignore").read():
                    em_hits.append(os.path.relpath(fp, TASK_DIR))
    if "\u2014" in pdf_txt:
        em_hits.append("target/Laurentian_FY28_Buyout_Term_Sheet.pdf")
    check("Realism: zero em dashes across all ag_task12 .py/.md/.txt/.csv/.json/.pdf files", not em_hits, str(em_hits))

    # Multi-pool obligor participation realistic (~14%-22%)
    rep_shares = [v["repeat_share"] for v in figs["step3_multipool_stats"].values()]
    check("Realism: multi-pool obligor participation ~15%-20% with zero cross-pool correlation",
          all(0.14 <= s <= 0.22 for s in rep_shares),
          f"repeat shares={[round(s, 3) for s in rep_shares]}")

    # Forward anchor buyer stress strictly inside historical support
    inside_support = all(a["hist_min"] <= a["fy28_mean"] <= a["hist_max"] for a in figs["anchor_summary"])
    check("Realism: all 18 anchor buyers FY2027/28 stress strictly inside historical support (zero OS-52)",
          inside_support)

    # =========================================================================
    # 6. DISTRACTOR DELETION INVARIANCE
    # =========================================================================
    tmp_d = tempfile.mkdtemp(prefix="distractor-inv-")
    try:
        shutil.copytree(TARGET_DIR, os.path.join(tmp_d, "target"))
        for df in world.DISTRACTOR_FILES:
            os.remove(os.path.join(tmp_d, "target", df))
        figs_nod, _ = analysis.run_analysis(os.path.join(tmp_d, "target"), write_outputs=False)
        max_diff = max(
            abs(figs_nod[k][p] - figs[k][p])
            for k in ("step1_golden_table", "step2_golden_table", "step3_golden_table", "net_contrib_golden")
            for p in world.PORTFOLIOS
        )
        check("Distractor deletion invariance: deleting both distractors changes zero graded figures",
              max_diff == 0.0 and figs_nod["call_code"] == figs["call_code"], f"max_diff={max_diff}")
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)

    # =========================================================================
    # 7. LIBREOFFICE CALC FORMULA PARITY (TARGET XLSX + GOLDEN XLSX)
    # =========================================================================
    pf_errs, _ = _verify_xlsx_calc(os.path.join(TARGET_DIR, "buyout_pro_forma_summary_fy28.xlsx"))
    check("Calc parity: target/buyout_pro_forma_summary_fy28.xlsx evaluates with 0 formula errors", not pf_errs, str(pf_errs))

    g_errs, g_wb = _verify_xlsx_calc(os.path.join(GOLDEN_DIR, "laurentian_buyout_valuation_fy28.xlsx"))
    check("Calc parity: golden/laurentian_buyout_valuation_fy28.xlsx evaluates with 0 formula errors", not g_errs, str(g_errs))
    ws_call = g_wb["Buyout Call"]
    check("Calc parity: Buyout Call tab evaluates Core Invoice Discounting = Acquire at CAD 10.13M",
          ws_call["A6"].value == "CORE_DISC" and ws_call["I6"].value == "Acquire"
          and abs(float(ws_call["G6"].value) - figs["net_contrib_golden"]["CORE_DISC"]) < 0.015,
          f"G6={ws_call['G6'].value:.4f}, I6={ws_call['I6'].value}")

    # =========================================================================
    # 8. SUBMISSION WRITEUP CONSISTENCY
    # =========================================================================
    check("Submission has no How is each model stumped? block before first arch 8 run",
          "## How is each model stumped?" not in sub_txt)
    check("Submission Final Recommendation opens on call without figures and states all 3 steps cleanly",
          "Acquire Core Invoice Discounting" in sub_txt and "Independent step 3:" in sub_txt)

    print(f"\nALL {CHECK_COUNT} CHECKS PASSED (ag_task12 v8)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
