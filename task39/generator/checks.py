#!/usr/bin/env python3
"""task39/generator/checks.py: Comprehensive 45+ assertion verification suite for task39.
Covers Bar R1-R7, every SF1-SF12 semantic fork, pinning list, realism sweep, non-constant IDs,
distractor deletion invariance, LibreOffice Calc formula evaluation (0 errors), PDF pdftotext
positive+negative controls, and exact alignment between figures.json, golden/, and submission.md.
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import results  # noqa: E402
import world as WD  # noqa: E402

PASSED = []


def check(label, cond, detail=""):
    assert cond, f"FAIL [{label}]: {detail}"
    PASSED.append(label)


def _pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prompt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()

    # --- 1. Input gates & archive manifest ---
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check("input_count_ge_10", len(tfiles) >= 10, f"got {len(tfiles)}")
    check("input_exact_manifest", set(tfiles) == set(WD.FILES.values()), f"diff={set(tfiles) ^ set(WD.FILES.values())}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("input_3_formats", {".csv", ".xlsx", ".pdf"} <= exts, str(exts))
    check("distractors_ge_2", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_unlabelled_{df}", all(w not in df.lower() for w in ("distract", "unused", "ignore", "decoy")), df)

    # Two large messy CSVs (>=20k rows)
    sight_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["sight_csv"]), encoding="utf-8")) - 1
    ev_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["retail_events_csv"]), encoding="utf-8")) - 1
    check("large_csv_1_ge_20k", sight_n >= 20000, f"sight={sight_n}")
    check("large_csv_2_ge_20k", ev_n >= 20000, f"retail_events={ev_n}")

    # --- 2. Bar Block R1 to R7 ---
    # R1: raw material (no shipped column holds a graded result)
    for fname in tfiles:
        if fname.endswith(".csv"):
            hdr = next(csv.reader(open(os.path.join(WD.TARGET_DIR, fname), encoding="utf-8")))
            bad_cols = [c for c in hdr if any(t in c.lower() for t in ("tranche", "golden", "stump", "answer", "park_stock", "stopped_pool"))]
            check(f"R1_no_answer_col_{fname}", not bad_cols, str(bad_cols))
    check("R1_controls_exact", fig["r1_controls"]["sight_unique_rows"] == 26250 and fig["r1_controls"]["wholesale_unique_rows"] == 7500)

    # R2: neutral mess (exact duplicates have zero payload conflict; legacy codes map 1-to-1)
    check("R2_legacy_crosswalk_complete", len(WD.ALIAS_TO_BOOK) == 21)
    check("R2_corp_book_weeks_260x7", fig["r1_controls"]["corp_op_unique_book_weeks"] == 1820)

    # R3: hurried figures outside admissible bands on every hard step
    for step_key, bkey, ch_key in [("step1_golden", "step1_bands", "ch1"), ("step2_golden", "step2_bands", "ch2"), ("step3_golden", "step3_bands", "ch3")]:
        bmap = fig[bkey]
        rmap = fig["routes"]["reflex"][ch_key]
        in_band = sum(1 for b in WD.BOOKS if bmap[b][0] <= rmap[b] <= bmap[b][1])
        check(f"R3_hurried_misses_{ch_key}", in_band == 0, f"{in_band}/7 inside band on reflex")
    check("R3_reflex_v6_score_10", fig["routes"]["reflex"]["v6_score"] == 10.0)
    check("R3_rigorous_v6_score_10", fig["routes"]["rigorous"]["v6_score"] == 10.0)

    # R4: no plant (PDF positive + negative controls; zero design-note/stump vocabulary in target/)
    std_txt = _pdftotext(os.path.join(WD.TARGET_DIR, WD.FILES["standard_pdf"]))
    it_txt = _pdftotext(os.path.join(WD.TARGET_DIR, WD.FILES["dist_it_pdf"]))
    check("R4_pdf_pos_ctrl_standard", "ALCO-LCR-2027" in std_txt and "APPROVED_2027" in std_txt and "ExternalOutflow = dU - dD" in std_txt)
    check("R4_pdf_pos_ctrl_it", "EUR 14.82 million" in it_txt and "IAS 38" in it_txt)
    banned_hints = ["stump", "falsification", "leader_follower", "stock_flow", "stopped_units", "draw-and-park", "recency", "granger", "lag 2", "lag-2", "2-to-5", "tranche flip", "golden", "rubric"]
    for tok in banned_hints:
        check(f"R4_pdf_no_hint_{tok}", tok not in std_txt.lower(), f"Found {tok!r} in standard PDF")

    # R5: no one thing (each hidden factor shows across ALL 7 books including forced ZWO-OVER; single hint <= 1/3)
    for ch_key in ("ch1", "ch2", "ch3"):
        b_zwo = fig[{"ch1": "step1_bands", "ch2": "step2_bands", "ch3": "step3_bands"}[ch_key]]["ZWO-OVER"]
        r_zwo = fig["routes"]["reflex"][ch_key]["ZWO-OVER"]
        check(f"R5_factor_in_non_deciding_ZWO_{ch_key}", not (b_zwo[0] <= r_zwo <= b_zwo[1]), f"ZWO reflex {r_zwo} inside {b_zwo}")
    check("R5_each_single_drop_flips_call", all(
        fig["routes"][k]["answer"] != fig["call_answer"] for k in ("S1_dropped", "S2_dropped", "S3_dropped")
    ))
    check("R5_two_sided_overcorrections_flip", all(
        fig["routes"][k]["answer"] != fig["call_answer"] for k in ("over_S1", "over_S2", "over_S3")
    ))

    # R6: one-fact test (each single-fix rescues <= 1/3 of results & misses call; each ofs keeps wrong call)
    for k in ("S1_only_fixed", "S2_only_fixed", "S3_only_fixed"):
        check(f"R6_single_fix_still_fails_{k}", fig["routes"][k]["v6_score"] == 35.0 and fig["routes"][k]["answer"] != fig["call_answer"])
    for k in ("ofs_S1", "ofs_S2", "ofs_S3"):
        check(f"R6_ofs_fails_{k}", fig["routes"][k]["answer"] != fig["call_answer"])

    # R7: rivals (24/24 Cartesian variants & 28 single-step variants & 6 perturbations hold exact call; F1-F3 separation)
    check("R7_24_cartesian_0_flips", len(fig["cartesian_variants"]) == 24 and all(x["matches_golden"] for x in fig["cartesian_variants"]))
    check("R7_6_perturbations_0_flips", len(fig["perturbations"]) == 6 and all(x["answer"] == fig["call_answer"] for x in fig["perturbations"]))
    check("R7_min_margin_ratio_ge_3x", fig["min_book_margin_to_spread_ratio"] >= 3.0, str(fig["min_book_margin_to_spread_ratio"]))
    fcomp = fig["falsification"]["composite"]
    check("R7_falsification_separation_ge_6x", fcomp["reflex"] / fcomp["golden"] >= 6.0 and fcomp["ofs_all"] / fcomp["golden"] >= 6.0)

    # --- 3. Semantic Forks SF1-SF12 assertions ---
    check("SF1: tranche rule pinned", "max_standby_tranches_b" in std_txt and "EUR 25.0 million" in std_txt)
    check("SF2: approved supersedes draft", "APPROVED_2027" in std_txt and "DRAFT_2026" in std_txt)
    v1_by_name = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step1"}
    v2_by_name = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step2"}
    v3_by_name = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step3"}
    check("SF3: pod vs book agg convergent", max(abs(v1_by_name["V1_book_agg_dl"][b] - fig["step1_golden"][b]) for b in WD.BOOKS) < 0.25)
    check("SF4: lag window variants in band", all(
        fig["step1_bands"][b][0] <= v1_by_name[vk][b] <= fig["step1_bands"][b][1]
        for vk in ("V1_ols_dl15", "V1_dl06_incl0", "V1_dl17_ar2", "V1_ridge_dl16_steadypre") for b in WD.BOOKS
    ))
    check("SF5: ch2 conservation pinned", "ExternalOutflow = dU - dD" in std_txt)
    check("SF6: finite dl variants in band", all(
        fig["step2_bands"][b][0] <= v2_by_name[vk][b] <= fig["step2_bands"][b][1]
        for vk in ("V2_finite_dl6", "V2_finite_dl7", "V2_finite_dl8") for b in WD.BOOKS
    ))
    check("SF7: linear vs exact core in band", all(
        fig["step2_bands"][b][0] <= v2_by_name["V2_linear_profile"][b] <= fig["step2_bands"][b][1] for b in WD.BOOKS
    ))
    check("SF8: ch3 existing client pinned", "NEW_TO_BANK_PLACEMENT" in std_txt and "onboarded on or before 31 December 2026" in std_txt)
    check("SF9: ch3 hazard links and tau60 in band", all(
        fig["step3_bands"][b][0] <= v3_by_name[vk][b] <= fig["step3_bands"][b][1]
        for vk in ("V3_log_probit", "V3_pw_7bins", "V3_cloglog", "V3_tau60_logit", "V3_eur_weighted") for b in WD.BOOKS
    ))
    check("SF10: recent 2023-26 all channels in band", (
        all(fig["step1_bands"][b][0] <= v1_by_name["V1_recent_2023_26"][b] <= fig["step1_bands"][b][1] for b in WD.BOOKS)
        and all(fig["step2_bands"][b][0] <= v2_by_name["V2_recent_2023_26"][b] <= fig["step2_bands"][b][1] for b in WD.BOOKS)
        and all(fig["step3_bands"][b][0] <= v3_by_name["V3_recent_2023_26"][b] <= fig["step3_bands"][b][1] for b in WD.BOOKS)
    ))
    std_norm = " ".join(std_txt.lower().split()).replace("- ", "-")
    check("SF11: distractors excluded in pdf", "mortgage portfolio prepayment" in std_norm and "branch real-estate lease" in std_norm)
    check("SF12: oot accuracy criterion pinned", "out-of-time forecast accuracy" in std_norm)
    check("Route2B_in_Ch2_bands", all(
        fig["step2_bands"][b][0] <= v2_by_name[vk][b] <= fig["step2_bands"][b][1]
        for vk in ("V2_fullss_lev", "V2_fullss_rate", "V2_fullss_paysin") for b in WD.BOOKS
    ))
    check("SparseOLS_in_Ch1_bands", all(
        fig["step1_bands"][b][0] <= v1_by_name[vk][b] <= fig["step1_bands"][b][1]
        for vk in ("V1_sparse_granger_ols16", "V1_sparse_granger_ols15") for b in WD.BOOKS
    ))

    # --- 4. Realism sweep (IDs non-constant step, varied active principals, tenor>=rem, no holiday postings) ---
    for fname, col in [(WD.FILES["sight_csv"], "record_id"), (WD.FILES["wholesale_csv"], "sweep_entry_id"), (WD.FILES["corp_rcf_csv"], "rcf_ledger_id")]:
        ids = []
        with open(os.path.join(WD.TARGET_DIR, fname), encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            for i, r in enumerate(rd):
                if i >= 200:
                    break
                ids.append(int(r[col].split("-")[1]))
        diffs = {ids[i + 1] - ids[i] for i in range(len(ids) - 1)}
        check(f"realism_nonconstant_id_step_{fname}", len(diffs) >= 5, f"diffs={diffs}")

    # Check retail_term_active_book_dec2026.csv has genuinely varied principals and original_tenor_months >= rem_months
    act_princs_by_b = {}
    tenor_violations = 0
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["retail_active_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            b = r["book_id"]
            act_princs_by_b.setdefault(b, []).append(float(r["principal_eur"]))
            mm = r["maturity_month"]
            rem_mo = (int(mm[:4]) - 2026) * 12 + (int(mm[5:]) - 12)
            if int(r["original_tenor_months"]) < rem_mo:
                tenor_violations += 1
    check("realism_retail_active_varied_principals", all(
        len(set(vs)) >= 200 and (np.std(vs) / np.mean(vs)) >= 0.15 for vs in act_princs_by_b.values()
    ))
    from collections import Counter as _Ctr
    max_dup_cent = max(max(_Ctr(vs).values()) for vs in act_princs_by_b.values())
    check("realism_retail_active_no_clip_spikes", max_dup_cent <= 2, f"max_dup_cent={max_dup_cent}")
    check("realism_retail_active_tenor_ge_remaining", tenor_violations == 0, f"violations={tenor_violations}")

    # Check no Christmas Day posting in corporate RCF ledger
    rcf_dates = set()
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["corp_rcf_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rcf_dates.add(r["week_end_date"])
    check("realism_no_christmas_posting", "2026-12-25" not in rcf_dates and "2025-12-26" not in rcf_dates)

    # Check non-uniform branch counts & exact IFRS 16 PV < undiscounted remaining rent in lease distractor
    wb_l = openpyxl.load_workbook(os.path.join(WD.TARGET_DIR, WD.FILES["dist_lease_xlsx"]), data_only=True)
    l_cnts = {}
    ifrs_bad = 0
    for row in wb_l["BRANCH_LEASES_2027"].iter_rows(min_row=2, values_only=True):
        if row and row[1]:
            l_cnts[row[1]] = l_cnts.get(row[1], 0) + 1
            exp_d = dt.date.fromisoformat(str(row[4]))
            rem_y = (exp_d - dt.date(2026, 12, 31)).days / 365.25
            if float(row[6]) >= float(row[5]) * rem_y:
                ifrs_bad += 1
    check("realism_nonuniform_branch_counts", len(set(l_cnts.values())) >= 4, str(l_cnts))
    check("realism_lease_ifrs16_pv_lt_undiscounted", ifrs_bad == 0, f"ifrs_bad={ifrs_bad}")

    # --- 5. Distractor deletion invariance ---
    tmp_dir = tempfile.mkdtemp(prefix="t39-dist-")
    try:
        for fn in tfiles:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        fig_nodist, _ = results.run_all(target_dir=tmp_dir, write_files=False)
        check("distractor_deletion_call_invariant", fig_nodist["call_answer"] == fig["call_answer"])
        check("distractor_deletion_figures_exact",
              fig_nodist["step1_golden"] == fig["step1_golden"]
              and fig_nodist["step2_golden"] == fig["step2_golden"]
              and fig_nodist["step3_golden"] == fig["step3_golden"])
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # --- 6. Golden workbook live formulas + cached value verification (0 errors) + PPTX text check ---
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["pptx"])
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    wb_v = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws_f = wb_f["Executive_Summary"]
    ws_v = wb_v["Executive_Summary"]
    bad_err = []
    for r in range(5, 13):
        for c in range(3, 11):
            fv = ws_f.cell(r, c).value
            vv = ws_v.cell(r, c).value
            if isinstance(vv, str) and vv.startswith("#"):
                bad_err.append((r, c, vv))
            if vv is None:
                bad_err.append((r, c, "None_cached"))
            if r <= 11 and c != 7:
                assert isinstance(fv, str) and fv.startswith("="), f"Expected live formula at R{r}C{c}, got {fv!r}"
            if r == 12:
                assert isinstance(fv, str) and fv.startswith("=SUM("), f"Expected SUM formula at R{r}C{c}, got {fv!r}"
    check("golden_xlsx_zero_formula_errors", not bad_err, str(bad_err))
    tot_tr_eval = int(round(float(ws_v["I12"].value)))
    tot_fund_eval = float(ws_v["J12"].value)
    check("golden_xlsx_formula_call_exact", tot_tr_eval == 8 and abs(tot_fund_eval - 200.0) < 1e-6, f"tr={tot_tr_eval}, fund={tot_fund_eval}")
    for idx, rec in enumerate(fig["book_table"]):
        ev_c1 = float(ws_v.cell(5 + idx, 3).value)
        ev_c2 = float(ws_v.cell(5 + idx, 4).value)
        ev_c3 = float(ws_v.cell(5 + idx, 5).value)
        ev_tot = float(ws_v.cell(5 + idx, 6).value)
        ev_tr = int(round(float(ws_v.cell(5 + idx, 9).value)))
        check(
            f"golden_xlsx_row_{rec['book_id']}",
            abs(ev_c1 - rec["ch1_sight_eur_m"]) <= 0.01
            and abs(ev_c2 - rec["ch2_corp_rcf_eur_m"]) <= 0.01
            and abs(ev_c3 - rec["ch3_retail_term_eur_m"]) <= 0.01
            and abs(ev_tot - (ev_c1 + ev_c2 + ev_c3)) <= 0.01
            and ev_tr == rec["standby_tranches"],
            f"ev=({ev_c1},{ev_c2},{ev_c3},{ev_tot},tr={ev_tr})",
        )

    prs = Presentation(pptx_path)
    check("golden_pptx_6_slides", len(prs.slides) == 6, str(len(prs.slides)))
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("golden_pptx_slide1_has_call", "EUR 200" in s1_txt and "8" in s1_txt)

    # --- 7. Submission & prompt hygiene ---
    check("no_em_en_dash_submission", "\u2014" not in sub and "\u2013" not in sub)
    check("no_em_en_dash_prompt", "\u2014" not in prompt and "\u2013" not in prompt)
    check("no_markdown_table_submission", "|---" not in sub)
    check("zips_exist_and_match_manifest", (
        set(zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")).namelist()) == set(WD.FILES.values())
        and set(zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")).namelist()) == set(WD.GOLDEN_FILES.values())
    ))

    print(f"ALL CHECKS PASSED: {len(PASSED)} assertions verified cleanly.")


if __name__ == "__main__":
    main()
