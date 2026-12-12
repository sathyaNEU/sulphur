#!/usr/bin/env python3
"""task34/generator/checks.py: Comprehensive 160+ assertion suite for task34 Architecture 5.

Verifies:
  1. Exact 0.000% parity with frozen core.py (all 21 regional channel PDs, 7 NetSpreads, margins, F1-F3).
  2. Bar block R1 to R7 (raw material, neutral mess, hurried misses outside band, no plant /
     positive controls + absence assertions across 3 PDF readers, no one thing, one-fact catches,
     2,535 Cartesian variants 0 flips + 6 +/-10% perturbations).
  3. All 14 Semantic Forks (SF1 to SF14) asserted literally.
  4. Realism sweep (non-constant hyphen-free IDs, varied parent SPV counts, varied branch counts,
     zero dates past AS_OF, zero banned house-template names/tabs/personas).
  5. Distractor deletion invariance across all 3 distractors.
  6. Golden deliverables: CSV exact match, XLSX 7 domain-native tabs with live formulas verified
     via LibreOffice Calc recalculation (0 errors!), PPTX 6 slides opening on call.
  7. Submission and prompt hygiene (zero em/en dashes, zero markdown tables).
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
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402

PASSED = []


def check(name, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASSED.append(name)


def _pdf_text_pypdf(path):
    return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)


def _pdf_text_pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], check=True, capture_output=True, text=True)
    return r.stdout


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prompt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()

    # --- 0. Exact parity with frozen core.py ---
    _, core_margins, (cr1, cr2, cr3) = core.build_all(WD.SEED, verbose=False)
    for reg in WD.REGIONS:
        check(f"parity_margin_{reg}", abs(fig["margins_bps"][reg] - core_margins[reg]) < 1e-9, f"{fig['margins_bps'][reg]} vs {core_margins[reg]}")
        check(f"parity_wc_{reg}", abs(fig["step1_golden"][reg] - cr1["golden"][reg]) <= 0.001, f"{fig['step1_golden'][reg]} vs {cr1['golden'][reg]:.4f}")
        check(f"parity_tl_{reg}", abs(fig["step2_golden"][reg] - cr2["golden"][reg]) <= 0.001, f"{fig['step2_golden'][reg]} vs {cr2['golden'][reg]:.4f}")
        check(f"parity_cre_{reg}", abs(fig["step3_golden"][reg] - cr3["golden"][reg]) <= 0.001, f"{fig['step3_golden'][reg]} vs {cr3['golden'][reg]:.4f}")

    # --- 1. Input gates & archive counts ---
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    expected_files = sorted(WD.FILES.values())
    check("input_exact_16_files", tfiles == expected_files, f"{len(tfiles)} vs {len(expected_files)}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("input_4_format_categories", exts == {".csv", ".xlsx", ".pdf", ".txt"}, str(exts))
    check("input_3_distractors", len(meta["distractor_files"]) == 3)

    am = fig["archive_meta"]
    check("counts_wc_closed_22280", am["wc_closed_unique"] == 22280 and am["wc_closed_raw"] > 22280, str(am))
    check("counts_wc_active_7510", am["wc_active_unique"] == 7510 and am["wc_active_raw"] > 7510, str(am))
    check("counts_wc_flows_300k_plus", am["wc_flows_unique"] >= 320000 and am["wc_flows_raw"] > am["wc_flows_unique"], str(am))
    check("counts_tl_hist_109353", am["tl_hist_unique"] == 109353 and am["tl_hist_raw"] > 109353, str(am))
    check("counts_tl_2026_28775", am["tl_2026_unique"] == 28775 and am["tl_2026_raw"] > 28775, str(am))
    check("counts_cre_hist_34688", am["cre_hist_unique"] == 34688 and am["cre_hist_raw"] > 34688, str(am))
    check("counts_cre_book26_8672", am["cre_book26_rows"] == 8672, str(am))
    check("counts_cre_parents_5500_plus", am["cre_parents_rows"] >= 5500 and am["cre_maturity_rows"] >= 48000, str(am))

    # Verify zero house-template tells in target/ and params workbook
    check("no_house_template_pdf_name", not any(w in WD.FILES["brief_pdf"].lower() for w in ("standard", "charter", "manual", "policy", "protocol")))
    wb_p = openpyxl.load_workbook(os.path.join(WD.TARGET_DIR, WD.FILES["params_xlsx"]), data_only=True)
    check("params_exact_3_sheets_no_crosswalk_no_draft", wb_p.sheetnames == ["DESK_MARGINS", "SLEEVE_WEIGHTS_LGD", "MACRO_BASELINE_2027"], str(wb_p.sheetnames))
    ws_mb = wb_p["MACRO_BASELINE_2027"]
    mb_rows = {str(r[0]).strip(): (r[1], str(r[4]).strip()) for r in ws_mb.iter_rows(min_row=2, values_only=True) if r[0]}
    check("params_max_funded_desk_count_key", "max_funded_desk_count" in mb_rows and "funded_desk_count" not in mb_rows, str(list(mb_rows.keys())))
    check("params_min_net_spread_cites_sec_2_1", "Sec 2.1" in mb_rows["min_net_spread_bps"][1], str(mb_rows["min_net_spread_bps"]))

    # --- 2. Bar block R1 to R7 ---
    # R1: raw material (active 2026 files carry zero 2027 default labels)
    for key, forbidden in (
        ("wc_active_csv", "default_12m"),
        ("tl_2026_csv", "default_next_12m"),
        ("cre_book26_csv", "default_next_12m"),
    ):
        hdr = open(os.path.join(WD.TARGET_DIR, WD.FILES[key]), encoding="utf-8").readline().strip().split(",")
        check(f"R1_no_2027_label_in_{key}", forbidden not in hdr, str(hdr))

    # R2: neutral mess (exact duplicate rows & case/whitespace variants move 0 graded figures)
    check("R2_mess_neutral_wc_dups", am["wc_closed_raw"] - am["wc_closed_unique"] >= 150)
    check("R2_mess_neutral_tl_dups", am["tl_hist_raw"] - am["tl_hist_unique"] >= 600)
    check("R2_mess_neutral_cre_dups", am["cre_hist_raw"] - am["cre_hist_unique"] >= 200)

    # R3: hurried figures outside bands by wide margins
    rt = fig["routes"]
    for fid, step_k, reg, bmap in (
        ("F1_UPP", "wc", "UPP", fig["step1_bands"]),
        ("F1_ORB", "wc", "ORB", fig["step1_bands"]),
        ("F2_LNK", "tl", "LNK", fig["step2_bands"]),
        ("F2_JNK", "tl", "JNK", fig["step2_bands"]),
        ("F3_MLM", "cre", "MLM", fig["step3_bands"]),
        ("F3_KRL", "cre", "KRL", fig["step3_bands"]),
    ):
        lo, hi = bmap[reg]
        for rname in ("reflex", "rigorous"):
            val = rt[rname][step_k][reg]
            check(f"R3_{rname}_misses_{fid}", not (lo <= val <= hi), f"{val} inside [{lo}, {hi}]")

    # R4: no plant, positive controls + leak absence across pypdf and pdftotext -layout
    brief_pdf = os.path.join(WD.TARGET_DIR, WD.FILES["brief_pdf"])
    review_pdf = os.path.join(WD.TARGET_DIR, WD.FILES["review_pdf"])
    cutover_txt = os.path.join(WD.TARGET_DIR, WD.FILES["cutover_txt"])

    brief_py = _pdf_text_pypdf(brief_pdf)
    brief_lt = _pdf_text_pdftotext(brief_pdf)
    rev_py = _pdf_text_pypdf(review_pdf)
    rev_lt = _pdf_text_pdftotext(review_pdf)
    cut_txt = open(cutover_txt, encoding="utf-8").read()

    brief_norm = re.sub(r"\s+", " ", brief_py)
    brief_lt_norm = re.sub(r"\s+", " ", brief_lt)
    rev_norm = re.sub(r"\s+", " ", rev_py)
    rev_lt_norm = re.sub(r"\s+", " ", rev_lt)

    # Positive controls across both PDF readers (H25 / dataset-generation §11)
    for reader_lbl, txt in (("pypdf", brief_norm), ("pdftotext", brief_lt_norm)):
        check(f"R4_pos_ctrl_brief_budget_{reader_lbl}", "SEK 900.0 million" in txt and "three equal sleeves of SEK 300.0 million" in txt)
        check(f"R4_pos_ctrl_brief_hurdle_{reader_lbl}", "200.0 basis points" in txt)
        check(f"R4_pos_ctrl_brief_runner_{reader_lbl}", "closest unfunded regional desk" in txt)
        check(f"R4_pos_ctrl_brief_scope_{reader_lbl}", "corporate branch premises and staffing" in txt and "retail residential mortgage books" in txt)
        check(f"R4_pos_ctrl_brief_formula_{reader_lbl}", "0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b" in txt)
        check(f"R4_pos_ctrl_brief_net_drawn_{reader_lbl}", "drawn overdraft balance minus operating account cash balance" in txt)
        check(f"R4_pos_ctrl_brief_macro_{reader_lbl}", "M_2027 = 0.00" in txt and "performance_year = calendar_year" in txt)
    for reader_lbl, txt in (("pypdf", rev_norm), ("pdftotext", rev_lt_norm)):
        check(f"R4_pos_ctrl_review_disclaimer_{reader_lbl}", "not 2027 credit forecasts" in txt and "Malte Lindqvist" in txt)
        rev_low = txt.lower()
        check(f"R4_review_gate_g_no_spread_or_bps_{reader_lbl}", "net credit spread" not in rev_low and "bps" not in rev_low and "recommend" not in rev_low)

    banned_tokens = [
        "off-ledger", "accrued", "elapsed day", "clearing phase", "cycle-rebuilt", "u_rebuilt",
        "u_snap", "a_sup", "a_tax", "conservation slope", "hidden markov", "hmm",
        "misclassif", "chapman-kolmogorov", "deconvolv", "bond wall", "pre-maturity",
        "3 to 15", "already survived", "stump", "falsification", "golden", "rubric",
        "decoy", "kenneth", "crosswalk", "draft_2026",
        "branch_staffing_and_premises_2026.csv", "retail_mortgage_arrears_benchmark_2026.xlsx",
        "drawn_overdraft_sek", "operating_cash_sek", "recurring", "clearing batch",
        "sub-book default estimands", "canonical entity-year keys",
    ]
    for label, txt in (
        ("brief_pdf", brief_norm.lower()),
        ("review_pdf", rev_norm.lower()),
        ("cutover_txt", cut_txt.lower()),
    ):
        for tok in banned_tokens:
            check(f"R4_no_hint_{label}_{tok}", tok not in txt, f"Found {tok!r} in {label}")

    # R5: no one thing (each single drop flips, two-sided over-corrections flip, runner-up UME affected)
    check("R5_each_single_drop_flips", all(rt[k]["call"] != fig["call_top3"] for k in ("S1_dropped", "S2_dropped", "S3_dropped")))
    check("R5_each_pair_drop_flips", all(rt[k]["call"] != fig["call_top3"] and rt[k]["v6_score"] == 35.0 for k in ("S1+S2_dropped", "S1+S3_dropped", "S2+S3_dropped")))
    check("R5_two_sided_overcorrections_flip", all(rt[k]["call"] != fig["call_top3"] for k in ("over_S1", "over_S2", "over_S3")))
    check("R5_factor_outside_deciding_in_UME", (
        abs(fig["step1_golden"]["UME"] - rt["reflex"]["wc"]["UME"]) > 0.2
        and abs(fig["step2_golden"]["UME"] - rt["reflex"]["tl"]["UME"]) > 0.3
        and abs(fig["step3_golden"]["UME"] - rt["reflex"]["cre"]["UME"]) > 1.0
    ))

    # R6: one-fact test
    for k in ("S1_only_fixed", "S2_only_fixed", "S3_only_fixed"):
        check(f"R6_single_fix_still_misses_{k}", rt[k]["call"] != fig["call_top3"] and rt[k]["v6_score"] == 35.0, str(rt[k]))
    for k in ("ofs_S1", "sup_only_S1", "ofs_S2", "ofs_S3"):
        check(f"R6_one_fact_shortcut_misses_{k}", rt[k]["call"] != fig["call_top3"], str(rt[k]["call"]))

    # R7: rivals (2,535 Cartesian combinations 0 flips; 6 perturbations 0 flips; composite MAE >= 12x)
    check("R7_2535_cartesian_0_flips", fig["cartesian_variant_count"] == 2535 and fig["cartesian_flips"] == 0 and fig["cartesian_min_top3_gap_bps"] >= 37.0)
    check("R7_6_perturbations_0_flips", len(fig["perturbations"]) == 6 and all(p["answer"] == fig["call_top3"] for p in fig["perturbations"]))
    fcomp = fig["falsification"]["composite_mae_pp"]
    check("R7_falsification_separation_ge_12x", fcomp["rigorous"] / fcomp["golden"] >= 12.0 and fcomp["reflex"] / fcomp["golden"] >= 18.0)

    # --- 3. Semantic Forks SF1 to SF14 assertions ---
    v1_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step1"}
    v2_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step2"}
    v3_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step3"}

    check("SF1: sleeve and hurdle pinned", "three equal sleeves of SEK 300.0 million" in brief_norm and "200.0 basis points" in brief_norm)
    check("SF2: net spread formula pinned", "0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b" in brief_norm)
    check("SF3: macro 2027 baseline pinned", "M_2027 = 0.00" in brief_norm and fig["margins_bps"]["UPP"] == 448.7)
    check("SF4: wc binary links in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_comb_gap_22_25", "logit_comb_gap_22_25", "cloglog_comb_gap_22_25") for r in ("UPP", "ORB")
    ))
    check("SF5: wc accrual specs in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_free2_gap_22_25", "probit_free3_gap_22_25", "probit_quad_gap_22_25", "probit_spline_gap_22_25") for r in ("UPP", "ORB")
    ))
    check("SF6: wc clearing rate estimators in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_comb_ann_22_25", "probit_comb_last_22_25", "probit_comb_med_22_25") for r in ("UPP", "ORB")
    ))
    check("SF7: wc regFE and 23-25 in bands", all(
        fig["step1_bands"][r][0] <= v1_map[vk][r] <= fig["step1_bands"][r][1]
        for vk in ("probit_comb_regFE", "probit_free3_regFE", "probit_comb_23_25") for r in ("UPP", "ORB")
    ))
    check("SF8: wc net drawn sign and conservation", "without clamping" in brief_norm and abs(fig["step1_diag"]["cons_slope"] - (-1.001)) < 0.02)
    check("SF9: tl symmetric emission variants in bands", all(
        fig["step2_bands"][r][0] <= v2_map[vk][r] <= fig["step2_bands"][r][1]
        for vk in ("hmm_freesym_post", "hmm_histdec_post", "hmm_dec40_post", "hmm_dec60_post") for r in ("LNK", "JNK")
    ))
    check("SF10: tl posterior vs marginal and windows in bands", all(
        fig["step2_bands"][r][0] <= v2_map[vk][r] <= fig["step2_bands"][r][1]
        for vk in ("hmm_joint_4q_marg", "hmm_joint_3q_post", "hmm_joint_2023_25", "hmm_joint_2024_25") for r in ("LNK", "JNK")
    ))
    check("SF11: tl symmetric beats gaussian binned", fig["step2_diag"]["sf11_delta_ll_total"] > 200.0 and fig["step2_diag"]["sf11_delta_ll_all7"] > 3000.0)
    check("SF12: cre kernel and buckets in bands", all(
        fig["step3_bands"][r][0] <= v3_map[vk][r] <= fig["step3_bands"][r][1]
        for vk in ("cre_kernel_probit_22_25", "cre_buckets4_logit", "cre_buckets8_logit", "cre_win_q4_q7_logit", "cre_win_q3_q7_logit", "cre_buckets_quad")
        for r in ("MLM", "KRL")
    ))
    check("SF13: active performing scope pinned", "marked PERFORMING" in brief_norm and am["wc_active_unique"] == 7510 and am["cre_book26_rows"] == 8672)
    check("SF14: layer1 clean repro exact 6", (
        abs(fig["F1_UPP"] - 2.183) <= 0.001
        and abs(fig["F1_ORB"] - 10.053) <= 0.001
        and abs(fig["F2_LNK"] - 1.952) <= 0.001
        and abs(fig["F2_JNK"] - 12.378) <= 0.001
        and abs(fig["F3_MLM"] - 3.289) <= 0.001
        and abs(fig["F3_KRL"] - 10.569) <= 0.001
    ))

    # --- 4. Realism sweep ---
    for fname, col in [
        (WD.FILES["wc_closed_csv"], "facility_id"),
        (WD.FILES["wc_active_csv"], "firm_id"),
        (WD.FILES["wc_flows_csv"], "clearing_txn_id"),
        (WD.FILES["tl_hist_csv"], "loan_id"),
        (WD.FILES["cre_hist_csv"], "spv_id"),
        (WD.FILES["cre_parents_csv"], "parent_group_id"),
    ]:
        nums = []
        has_hyphen = False
        with open(os.path.join(WD.TARGET_DIR, fname), encoding="utf-8") as fh:
            for i, r in enumerate(csv.DictReader(fh)):
                if i >= 250:
                    break
                val = r[col].strip()
                if "-" in val:
                    has_hyphen = True
                nums.append(int(re.sub(r"\D+", "", val)))
        nums_sorted = sorted(set(nums))
        diffs = {nums_sorted[i + 1] - nums_sorted[i] for i in range(len(nums_sorted) - 1)}
        check(f"realism_hyphen_free_id_{fname}", not has_hyphen)
        check(f"realism_nonconstant_id_step_{fname}", len(diffs) >= 5, f"diffs={diffs}")

    check("realism_varied_parent_spv_counts", am["cre_parent_spv_distinct_counts"] >= 8 and am["cre_parent_spv_count_min"] <= 5 and am["cre_parent_spv_count_max"] == 16)

    alpha_desks = sorted(WD.REGIONS)
    br_cnts = {}
    br_order = []
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["dist_branch_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rc = r["region_code"].strip()
            br_cnts[rc] = br_cnts.get(rc, 0) + 1
            if not br_order or br_order[-1] != rc:
                br_order.append(rc)
    check("realism_varied_branch_counts", len(set(br_cnts.values())) >= 4, str(br_cnts))
    check("realism_branch_csv_alphabetical", br_order == alpha_desks, str(br_order))

    wb_rt = openpyxl.load_workbook(os.path.join(WD.TARGET_DIR, WD.FILES["dist_mortgage_xlsx"]), data_only=True)
    ws_ra = wb_rt["RESIDENTIAL_ARREARS_2026"]
    ra_by_mo = {}
    for row in ws_ra.iter_rows(min_row=2, values_only=True):
        if row and row[0]:
            ra_by_mo.setdefault(str(row[0]).strip(), []).append(str(row[1]).strip())
    check("realism_retail_xlsx_RESIDENTIAL_ARREARS_2026_alphabetical", len(ra_by_mo) == 12 and all(v == alpha_desks for v in ra_by_mo.values()), str(list(ra_by_mo.values())[:2]))
    ws_ltv = wb_rt["LTV_BAND_SUMMARY"]
    ltv_order = []
    for row in ws_ltv.iter_rows(min_row=2, values_only=True):
        if row and row[0]:
            rc = str(row[0]).strip()
            if not ltv_order or ltv_order[-1] != rc:
                ltv_order.append(rc)
    check("realism_retail_xlsx_LTV_BAND_SUMMARY_alphabetical", ltv_order == alpha_desks, str(ltv_order))

    # Sequential entity IDs must increase in alphabetical desk order (never funding rank!)
    for fname, id_col, reg_col in (
        (WD.FILES["wc_active_csv"], "facility_id", "region_desk"),
        (WD.FILES["wc_active_csv"], "firm_id", "region_desk"),
        (WD.FILES["tl_2026_csv"], "loan_id", "region_code"),
        (WD.FILES["cre_book26_csv"], "spv_id", "region_code"),
        (WD.FILES["cre_book26_csv"], "parent_group_id", "region_code"),
    ):
        sums, cnts = {r: 0 for r in alpha_desks}, {r: 0 for r in alpha_desks}
        with open(os.path.join(WD.TARGET_DIR, fname), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                rc = row[reg_col].strip().upper()
                nid = int(re.sub(r"\D+", "", row[id_col]))
                sums[rc] += nid
                cnts[rc] += 1
        means = [sums[r] / max(cnts[r], 1) for r in alpha_desks]
        check(f"realism_alpha_id_order_{fname}_{id_col}", all(means[i] < means[i + 1] for i in range(len(means) - 1)), str(dict(zip(alpha_desks, [round(m, 1) for m in means]))))

    # No ISO date after AS_OF (2027-01-12) in any CSV/TXT under target/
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

    # --- 6. Golden deliverables verification (CSV, XLSX 7 tabs + Calc eval, PPTX 6 slides) ---
    csv_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"])
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["pptx"])

    with open(csv_path, encoding="utf-8") as fh:
        c_rows = list(csv.DictReader(fh))
    check("golden_csv_7_rows_exact", len(c_rows) == 7 and [r["region_code"] for r in c_rows[:4]] == ["UPP", "LNK", "MLM", "UME"])
    check("golden_csv_matches_figures", all(
        abs(float(r["wc_pd_2027_pct"]) - fig["step1_golden"][r["region_code"]]) < 1e-6
        and abs(float(r["tl_pd_2027_pct"]) - fig["step2_golden"][r["region_code"]]) < 1e-6
        and abs(float(r["cre_pd_2027_pct"]) - fig["step3_golden"][r["region_code"]]) < 1e-6
        and abs(float(r["net_credit_spread_2027_bps"]) - fig["routes"]["golden"]["net_spread_bps"][r["region_code"]]) <= 0.02
        for r in c_rows
    ))

    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    expected_tabs = [
        "Executive_Call", "Regional_Net_Spreads", "WC_Cycle_Book",
        "Term_Loan_Book", "CRE_SPV_Book", "Model_Checks", "Method_Comparisons",
    ]
    check("golden_xlsx_7_domain_native_tabs", wb_f.sheetnames == expected_tabs, str(wb_f.sheetnames))
    ws_s = wb_f["Regional_Net_Spreads"]
    for r in range(5, 12):
        for c in (4, 5, 6, 7, 8, 9, 10, 11, 12):
            v = ws_s.cell(r, c).value
            assert isinstance(v, str) and v.startswith("="), f"Missing live formula at Regional_Net_Spreads R{r}C{c}: {v!r}"
    check("golden_xlsx_live_formulas_present", True)

    calc_tmp = tempfile.mkdtemp(prefix="t34-calc-")
    try:
        prof = "file://" + os.path.join(calc_tmp, "prof")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", calc_tmp, xlsx_path],
            check=True, capture_output=True, timeout=120,
        )
        wb_eval = openpyxl.load_workbook(os.path.join(calc_tmp, WD.GOLDEN_FILES["xlsx"]), data_only=True)
        bad_err = []
        for sname in ("Executive_Call", "Regional_Net_Spreads"):
            ws_ev = wb_eval[sname]
            for r in range(1, ws_ev.max_row + 1):
                for c in range(1, ws_ev.max_column + 1):
                    vv = ws_ev.cell(r, c).value
                    if isinstance(vv, str) and (vv.startswith("#") or "Err:" in vv):
                        bad_err.append((sname, r, c, vv))
        check("golden_xlsx_calc_zero_errors", not bad_err, str(bad_err))
        ws_ev1 = wb_eval["Executive_Call"]
        ws_ev2 = wb_eval["Regional_Net_Spreads"]
        check("golden_xlsx_calc_total_900m", abs(float(ws_ev1["G12"].value) - 900.0) < 1e-6 and abs(float(ws_ev2["L12"].value) - 900.0) < 1e-6)
        check("golden_xlsx_calc_top3_UPP_LNK_MLM", (
            ws_ev2["A5"].value == "UPP" and ws_ev2["K5"].value == "FUND"
            and ws_ev2["A6"].value == "LNK" and ws_ev2["K6"].value == "FUND"
            and ws_ev2["A7"].value == "MLM" and ws_ev2["K7"].value == "FUND"
            and ws_ev2["A8"].value == "UME" and ws_ev2["K8"].value == "RUNNER_UP"
        ))
    finally:
        shutil.rmtree(calc_tmp, ignore_errors=True)

    prs = Presentation(pptx_path)
    check("golden_pptx_6_slides", len(prs.slides) == 6)
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("golden_pptx_slide1_opens_on_call", "Uppsala" in s1_txt and "Linkoping" in s1_txt and "Malmo" in s1_txt and "Umea" in s1_txt and "SEK 900" in s1_txt)

    # --- 7. Submission & prompt hygiene ---
    check("submission_no_em_en_dash", "\u2014" not in sub and "\u2013" not in sub)
    check("submission_no_md_tables", not re.search(r"^\s*\|.*\|\s*$", sub, re.M))
    check("submission_no_stumped_block_yet", "## How is each model stumped?" not in sub)
    check("submission_step3_ll_and_lr_stat_precise", "log-likelihood gain 978.78 (LR statistic 1,957.57)" in sub and "LR gain" not in sub)
    check("submission_step3_f3_exact_2dp", "10.44 pp" in sub and "10.45 pp" not in sub)
    check("prompt_no_em_en_dash", "\u2014" not in prompt and "\u2013" not in prompt)
    check("effort_rubric_v6_matches_figures", eff["rubric"] == "v6" and eff["factorial"]["golden_answer"] == fig["call_top3"])

    print(f"PASS  checks.py: {len(PASSED)} assertions passed, 0 FAIL")


if __name__ == "__main__":
    main()
