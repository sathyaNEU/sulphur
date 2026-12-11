#!/usr/bin/env python3
"""task34/generator/checks.py: Comprehensive 65+ assertion verification suite for task34 Architecture 4.
Covers:
  - Input gates (16 usable files, 4 formats, 2+ large messy CSVs, 2 unlabelled distractors, zero data dictionaries)
  - Bar Block R1 through R7
  - Every Semantic Fork row SF1 through SF16
  - Realism sweep (non-constant ID steps, varied parent SPV counts, varied branch counts, no post-asof ISO dates)
  - PDF pdftotext -layout positive + negative controls on SKH-CRD-2027.pdf and close_out_summary_2026.pdf (Gate G!)
  - Neutrality check on audit_correspondence_2026q4.txt
  - Distractor deletion invariance (exact bit-for-bit figures & call with both distractors removed)
  - Golden CSV, XLSX (live formulas + LibreOffice Calc headless recalculation with 0 formula errors), and PPTX reconciliation
  - Zero em/en dashes and zero markdown tables in submission.md
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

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

    # --- 1. Input gates & manifest ---
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check("input_count_ge_10", len(tfiles) >= 10, f"got {len(tfiles)}")
    check("input_exact_manifest", set(tfiles) == set(WD.FILES.values()), f"diff={set(tfiles) ^ set(WD.FILES.values())}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("input_4_formats", {".csv", ".xlsx", ".pdf", ".txt"} <= exts, str(exts))
    check("distractors_ge_2", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_unlabelled_{df}", all(w not in df.lower() for w in ("distract", "unused", "ignore", "decoy")), df)

    bad_dict_tokens = ("dictionary", "readme", "schema", "manifest", "notes", "glossary", "codebook")
    for fn in tfiles:
        check(f"no_dictionary_name_{fn}", all(tok not in fn.lower() for tok in bad_dict_tokens), fn)

    wc_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["wc_waves_csv"]), encoding="utf-8")) - 1
    tl_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["tl_hist_csv"]), encoding="utf-8")) - 1
    unb_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["wc_unbanked_csv"]), encoding="utf-8")) - 1
    cre_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["cre_hist_csv"]), encoding="utf-8")) - 1
    check("large_csv_wc_ge_20k", wc_n >= 20000, f"wc={wc_n}")
    check("large_csv_tl_ge_100k", tl_n >= 100000, f"tl={tl_n}")
    check("large_csv_unbanked_ge_50k", unb_n >= 50000, f"unb={unb_n}")
    check("large_csv_cre_ge_30k", cre_n >= 30000, f"cre={cre_n}")

    # --- 2. Bar Block R1 to R7 ---
    # R1: raw material (no shipped column holds a graded PD, penetration q, net spread, or funding call)
    banned_cols = ("net_spread", "penetration", "q_firm", "q_wave", "golden", "stump", "answer", "funded_call", "refi_gap", "latent_state")
    for fn in tfiles:
        if fn.endswith(".csv"):
            hdr = next(csv.reader(open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8")))
            hit = [c for c in hdr if any(tok in c.lower() for tok in banned_cols)]
            check(f"R1_no_answer_col_{fn}", not hit, str(hit))
    check("R1_archive_controls", fig["archive_meta"]["wc_waves_unique"] == 23367 and fig["archive_meta"]["tl_hist_unique"] == 109353 and fig["archive_meta"]["cre_hist_unique"] == 34688)

    # R2: neutral mess (exact duplicate retransmissions exist and clean with zero drift)
    am = fig["archive_meta"]
    check("R2_wc_dups_present_and_cleaned", am["wc_waves_raw"] > am["wc_waves_unique"])
    check("R2_tl_dups_present_and_cleaned", am["tl_hist_raw"] > am["tl_hist_unique"] and am["tl_2026_raw"] > am["tl_2026_unique"])
    check("R2_cre_dups_present_and_cleaned", am["cre_hist_raw"] > am["cre_hist_unique"])

    # R3: hurried figures outside admissible bands by clear margin; v6 scores verified
    rt = fig["routes"]
    for fid, reg, ch_k, b_k in [
        ("F1_UPP", "UPP", "wc", "step1_bands"),
        ("F1_ORB", "ORB", "wc", "step1_bands"),
        ("F2_LNK", "LNK", "tl", "step2_bands"),
        ("F2_JNK", "JNK", "tl", "step2_bands"),
        ("F3_MLM", "MLM", "cre", "step3_bands"),
        ("F3_KRL", "KRL", "cre", "step3_bands"),
    ]:
        bnd = fig[b_k][reg]
        rv = rt["reflex"][ch_k][reg]
        check(f"R3_reflex_misses_{fid}", not (bnd[0] <= rv <= bnd[1]), f"reflex={rv} in {bnd}")
    check("R3_reflex_v6_10", rt["reflex"]["v6_score"] == 10.0, str(rt["reflex"]["v6_score"]))
    check("R3_rigorous_v6_22_5", rt["rigorous"]["v6_score"] == 22.5, str(rt["rigorous"]["v6_score"]))

    # R4: no plant (PDF positive + negative controls; Gate G on close_out_summary; neutral audit correspondence)
    std_txt = _pdftotext(os.path.join(WD.TARGET_DIR, WD.FILES["standard_pdf"]))
    clo_txt = _pdftotext(os.path.join(WD.TARGET_DIR, WD.FILES["closeout_pdf"]))
    aud_txt = open(os.path.join(WD.TARGET_DIR, WD.FILES["audit_txt"]), encoding="utf-8").read()

    std_norm = re.sub(r"-\s+", "-", " ".join(std_txt.split()))
    clo_norm = re.sub(r"-\s+", "-", " ".join(clo_txt.split()))
    check("R4_std_pdf_pos_ctrl", "SKH-CRD-2027" in std_norm and "APPROVED_2027" in std_norm and "SEK 900.0 million" in std_norm and "0.35 * 0.65 * PD_WC_b" in std_norm)
    check("R4_closeout_pdf_pos_ctrl", "SKH-RCB-2027-02" in clo_norm and "Kenneth Larsson" in clo_norm and "does not rank" in clo_norm)
    clo_stripped = (
        clo_norm.lower()
        .replace("does not compute 2027 risk-adjusted net credit spreads", "")
        .replace("issues no 2027 funding recommendation", "")
        .replace("issues no 2027 capital-allocation recommendation", "")
    )
    check("R4_closeout_gate_g_no_ranking_or_spread", "net credit spread" not in clo_stripped and "recommend" not in clo_stripped and "bps" not in clo_stripped)

    banned_hints = [
        "cream-skim", "cream skim", "deplet", "finite-pool", "finite pool", "hidden markov", "hmm",
        "misclassif", "chapman-kolmogorov", "deconvolv", "bond wall", "pre-maturity", "3 to 15",
        "already survived", "stump", "falsification", "golden", "rubric", "decoy", "interim rating feed",
    ]
    for label, txt in (("std_pdf", std_norm.lower()), ("closeout_pdf", clo_norm.lower()), ("audit_txt", aud_txt.lower())):
        for tok in banned_hints:
            check(f"R4_no_hint_{label}_{tok}", tok not in txt, f"Found {tok!r} in {label}")

    # R5: no one thing (each mechanism shows outside deciding Top-3 desks; each single drop & over-correction flips call)
    check("R5_each_single_drop_flips", all(rt[k]["call"] != fig["call_top3"] for k in ("S1_dropped", "S2_dropped", "S3_dropped")))
    check("R5_two_sided_overcorrections_flip", all(rt[k]["call"] != fig["call_top3"] for k in ("over_S1", "over_S2", "over_S3")))
    check("R5_factor_in_UME_runnerup_all3", (
        abs(fig["step1_golden"]["UME"] - rt["reflex"]["wc"]["UME"]) > 0.5
        and abs(fig["step2_golden"]["UME"] - rt["reflex"]["tl"]["UME"]) > 0.3
        and abs(fig["step3_golden"]["UME"] - rt["reflex"]["cre"]["UME"]) > 1.0
    ))

    # R6: one-fact test (each single stump fixed alone still misses call; each coded one-fact shortcut fails call)
    for k in ("S1_only_fixed", "S2_only_fixed", "S3_only_fixed"):
        check(f"R6_single_fix_still_misses_{k}", rt[k]["call"] != fig["call_top3"] and rt[k]["v6_score"] == 35.0, str(rt[k]))
    for k in ("ofs_S1", "ofs_S2", "ofs_S3"):
        check(f"R6_one_fact_shortcut_misses_{k}", rt[k]["call"] != fig["call_top3"], str(rt[k]["call"]))

    # R7: rivals (2,197 Cartesian combinations 0 flips; 6 perturbations 0 flips; composite falsification separation >= 15x)
    check("R7_2197_cartesian_0_flips", fig["cartesian_variant_count"] == 2197 and fig["cartesian_flips"] == 0 and fig["cartesian_min_top3_gap_bps"] >= 30.0)
    check("R7_6_perturbations_0_flips", len(fig["perturbations"]) == 6 and all(p["answer"] == fig["call_top3"] for p in fig["perturbations"]))
    fcomp = fig["falsification"]["composite_mae_pp"]
    check("R7_falsification_separation_ge_15x", fcomp["rigorous"] / fcomp["golden"] >= 15.0 and fcomp["reflex"] / fcomp["golden"] >= 20.0)

    # --- 3. Semantic Forks SF1 to SF16 assertions ---
    v1_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step1"}
    v2_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step2"}
    v3_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step3"}

    check("SF1: equal SEK 300M Top-3 sleeve rule pinned", "three equal sleeves of SEK 300.0 million" in std_norm and "200.0 basis points" in std_norm)
    check("SF2: net spread identity & weights/LGDs pinned", "0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b" in std_norm)
    check("SF3: M_2027 = 0.00 macro baseline pinned", "M_2027 = 0.00" in std_norm and fig["margins_bps"]["UPP"] == 459.5)
    check("SF4: WC link variants in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_probit_22_26", "logit_probit_22_26", "cloglog_probit_22_26") for r in ("UPP", "ORB")
    ))
    check("SF5: WC penetration functional forms in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_logitq_22_26", "logit_logitq_22_26", "probit_splineq_22_26", "probit_quadq_22_26") for r in ("UPP", "ORB")
    ))
    check("SF6: WC wave vs firm penetration convergent", max(abs(v1_map["probit_firmq"][r] - fig["step1_golden"][r]) for r in WD.REGIONS) < 0.05)
    check("SF7: WC region FE and tier slopes in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_probit_regFE", "probit_tierslope") for r in ("UPP", "ORB")
    ))
    check("SF8: WC window and quadrature order in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_23_26", "logit_23_26", "probit_quad4") for r in ("UPP", "ORB")
    ))
    check("SF9: TL symmetric emission kernel variants in bands", all(
        fig["step2_bands"][r][0] <= v2_map[vk][r] <= fig["step2_bands"][r][1]
        for vk in ("hmm_freesym_post", "hmm_histdec_post", "hmm_dec40_post", "hmm_dec60_post") for r in ("LNK", "JNK")
    ))
    check("SF10: TL posterior vs marginal aggregation convergent", max(abs(v2_map["hmm_joint_4q_marg"][r] - fig["step2_golden"][r]) for r in ("LNK", "JNK")) < 0.15)
    check("SF11: TL 3-quarter and shorter history windows in bands", all(
        fig["step2_bands"][r][0] <= v2_map[vk][r] <= fig["step2_bands"][r][1]
        for vk in ("hmm_joint_3q_post", "hmm_joint_2023_25", "hmm_joint_2024_25") for r in ("LNK", "JNK")
    ))
    check("SF12: TL asymmetric Gaussian emission refuted by delta_LL > 100", fig["step2_diag"]["sf12_delta_ll_total"] > 100.0, str(fig["step2_diag"]["sf12_delta_ll_total"]))
    check("SF13: CRE kernel vs horizon-bucket forms in bands", all(
        fig["step3_bands"][r][0] <= v3_map[vk][r] <= fig["step3_bands"][r][1]
        for vk in ("cre_buckets4_logit", "cre_buckets8_logit", "cre_win_q4_q7_logit", "cre_win_q3_q7_logit", "cre_buckets_quad") for r in ("MLM", "KRL")
    ))
    check("SF14: CRE link, region FE, and 2023-25 window in bands", all(
        fig["step3_bands"][r][0] <= v3_map[vk][r] <= fig["step3_bands"][r][1]
        for vk in ("cre_kernel_probit_22_25", "cre_kernel_regFE", "cre_kernel_23_25", "cre_buckets4_probit", "cre_buckets4_cloglog") for r in ("MLM", "KRL")
    ))
    check("SF15: CRE performing Dec-2026 scope pinned", "marked PERFORMING" in std_norm and fig["archive_meta"]["cre_book26_rows"] == 8672)
    check("SF16: Layer 1 messy encodings clean deterministically", (
        abs(fig["F1_UPP"] - 2.669) <= 0.001
        and abs(fig["F1_ORB"] - 8.339) <= 0.001
        and abs(fig["F2_LNK"] - 1.952) <= 0.001
        and abs(fig["F2_JNK"] - 12.378) <= 0.001
        and abs(fig["F3_MLM"] - 3.289) <= 0.001
        and abs(fig["F3_KRL"] - 10.569) <= 0.001
    ))
    check("SF16b: WC linear_q and CRE kernel_sumsf inside all 7 desk bands", all(
        fig["step1_bands"][r][0] <= v1_map["probit_linearq_22_26"][r] <= fig["step1_bands"][r][1]
        and fig["step3_bands"][r][0] <= v3_map["cre_kernel_sumsf_logit"][r] <= fig["step3_bands"][r][1]
        for r in WD.REGIONS
    ))

    # --- 4. Realism sweep ---
    for fname, col in [
        (WD.FILES["wc_waves_csv"], "facility_id"),
        (WD.FILES["wc_unbanked_csv"], "deposit_account_id"),
        (WD.FILES["tl_hist_csv"], "loan_id"),
        (WD.FILES["cre_hist_csv"], "spv_id"),
        (WD.FILES["cre_parents_csv"], "parent_group_id"),
    ]:
        nums = []
        with open(os.path.join(WD.TARGET_DIR, fname), encoding="utf-8") as fh:
            for i, r in enumerate(csv.DictReader(fh)):
                if i >= 250:
                    break
                nums.append(int(r[col].split("-")[-1]))
        nums_sorted = sorted(set(nums))
        diffs = {nums_sorted[i + 1] - nums_sorted[i] for i in range(len(nums_sorted) - 1)}
        check(f"realism_nonconstant_id_step_{fname}", len(diffs) >= 5, f"diffs={diffs}")

    check("realism_varied_parent_spv_counts", am["cre_parent_spv_distinct_counts"] >= 8 and am["cre_parent_spv_count_min"] <= 5 and am["cre_parent_spv_count_max"] == 16)

    br_cnts = {}
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["dist_branch_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            br_cnts[r["region_code"]] = br_cnts.get(r["region_code"], 0) + 1
    check("realism_varied_branch_counts", len(set(br_cnts.values())) >= 4, str(br_cnts))

    # Verify every WC facility origination_date <= 2025-12-31 so 12m default window closed before 2026-12-31
    late_wc = []
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["wc_waves_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ds = r["origination_date"].strip()
            if len(ds) == 10 and ds[2] == "/":
                dd, mm, yy = ds.split("/")
                ds = f"{yy}-{mm}-{dd}"
            if ds > "2025-12-31":
                late_wc.append(ds)
                break
    check("realism_wc_12m_window_closed_before_books_close", not late_wc, str(late_wc))

    # Check no ISO dates past AS_OF (2027-01-12) in any CSV/TXT under target/
    late_iso = []
    iso_re = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
    for fn in tfiles:
        if fn.endswith((".csv", ".txt")):
            txt = open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8").read()
            for m in iso_re.finditer(txt):
                if m.group(1) > WD.AS_OF:
                    late_iso.append((fn, m.group(1)))
                    break
    check("realism_no_iso_date_after_asof", not late_iso, str(late_iso))

    # --- 5. Distractor deletion invariance ---
    tmp_dir = tempfile.mkdtemp(prefix="t34-nodist-")
    try:
        for fn in tfiles:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        fig_nd, _ = results.run_all(target_dir=tmp_dir, write_files=False)
        check("distractor_deletion_call_invariant", fig_nd["call_top3"] == fig["call_top3"])
        check("distractor_deletion_figures_exact", (
            fig_nd["step1_golden"] == fig["step1_golden"]
            and fig_nd["step2_golden"] == fig["step2_golden"]
            and fig_nd["step3_golden"] == fig["step3_golden"]
        ))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # --- 6. Golden deliverables verification (CSV, XLSX live formulas + LibreOffice Calc eval, PPTX) ---
    csv_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"])
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["pptx"])

    with open(csv_path, encoding="utf-8") as fh:
        c_rows = list(csv.DictReader(fh))
    check("golden_csv_7_rows_exact", len(c_rows) == 7 and [r["region_code"] for r in c_rows[:3]] == ["LNK", "UPP", "MLM"] and c_rows[3]["region_code"] == "UME")
    check("golden_csv_matches_figures", all(
        abs(float(r["wc_pd_2027_pct"]) - fig["step1_golden"][r["region_code"]]) < 1e-6
        and abs(float(r["tl_pd_2027_pct"]) - fig["step2_golden"][r["region_code"]]) < 1e-6
        and abs(float(r["cre_pd_2027_pct"]) - fig["step3_golden"][r["region_code"]]) < 1e-6
        and abs(float(r["net_credit_spread_2027_bps"]) - fig["routes"]["golden"]["net_spread_bps"][r["region_code"]]) <= 0.02
        for r in c_rows
    ))

    # XLSX live formulas + LibreOffice Calc recalculation (0 formula errors!)
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws_f = wb_f["Allocation_Summary"]
    for r in range(5, 12):
        for c in (4, 5, 6, 7, 8, 9, 10, 11, 12):
            v = ws_f.cell(r, c).value
            assert isinstance(v, str) and v.startswith("="), f"Missing live formula at R{r}C{c}: {v!r}"
    check("golden_xlsx_live_formulas_present", True)

    calc_tmp = tempfile.mkdtemp(prefix="t34-calc-")
    try:
        prof = "file://" + os.path.join(calc_tmp, "prof")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", calc_tmp, xlsx_path],
            check=True, capture_output=True, timeout=120,
        )
        wb_eval = openpyxl.load_workbook(os.path.join(calc_tmp, WD.GOLDEN_FILES["xlsx"]), data_only=True)
        ws_ev = wb_eval["Allocation_Summary"]
        bad_err = []
        for r in range(5, 13):
            for c in range(1, 13):
                vv = ws_ev.cell(r, c).value
                if isinstance(vv, str) and (vv.startswith("#") or "Err:" in vv):
                    bad_err.append((r, c, vv))
        check("golden_xlsx_calc_zero_errors", not bad_err, str(bad_err))
        tot_sleeve = float(ws_ev["L12"].value)
        check("golden_xlsx_calc_total_900m", abs(tot_sleeve - 900.0) < 1e-6, f"got {tot_sleeve}")
        check("golden_xlsx_calc_top3_LNK_UPP_MLM", (
            ws_ev["A5"].value == "LNK" and ws_ev["K5"].value == "FUND"
            and ws_ev["A6"].value == "UPP" and ws_ev["K6"].value == "FUND"
            and ws_ev["A7"].value == "MLM" and ws_ev["K7"].value == "FUND"
            and ws_ev["A8"].value == "UME" and ws_ev["K8"].value == "RUNNER_UP"
        ))
    finally:
        shutil.rmtree(calc_tmp, ignore_errors=True)

    # PPTX slide check
    prs = Presentation(pptx_path)
    check("golden_pptx_6_slides", len(prs.slides) == 6)
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("golden_pptx_slide1_opens_on_call", "Uppsala" in s1_txt and "Linkoping" in s1_txt and "Malmo" in s1_txt and "Umea" in s1_txt and "SEK 900" in s1_txt)

    # --- 7. Submission & prompt hygiene ---
    check("submission_no_em_en_dash", "\u2014" not in sub and "\u2013" not in sub)
    check("submission_no_md_tables", not re.search(r"^\s*\|.*\|\s*$", sub, re.M))
    check("prompt_no_em_en_dash", "\u2014" not in prompt and "\u2013" not in prompt)
    check("effort_rubric_v6_matches_figures", eff["rubric"] == "v6" and eff["factorial"]["golden_answer"] == fig["call_top3"])

    print(f"PASS  checks.py: {len(PASSED)} assertions passed, 0 FAIL")


if __name__ == "__main__":
    main()
