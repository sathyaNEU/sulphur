#!/usr/bin/env python3
"""ag_task12/generator/checks.py: Comprehensive Stage-3 assertion suite (85+ assertions, Architecture v7):
  - IG1-IG4 client input gates (14 usable files, 4 formats, 3 large messy CSVs, 2+ unlabelled distractors)
  - Core parity against frozen core.py independent RNG streams (Step 1 <0.5%, Step 2 & Step 3 exact <0.002M)
  - Bar block R1-R7 (raw material, neutral mess, hurried & rigorous outside band, no plant, cross-sector
    footprint, one-fact hints, 800-variant Cartesian rivals)
  - Every semantic fork row SF1-SF14 from DESIGN_NOTE.md & pinning list with positive controls
  - Realism sweep (non-constant-step IDs, zero weekend/holiday dates, max date <= 2027-04-30, zero em dashes,
    unwrapped PDF Table 1 codes & agents, zero method/distractor leaks)
  - Distractor deletion invariance
  - Golden XLSX LibreOffice Calc zero-error check and submission.md parity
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

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import deliver  # noqa: E402
import results as RES  # noqa: E402
import world as WD  # noqa: E402

SECTORS = WD.SECTORS
TERMINAL_AGENTS = ("SYN_QC_NORD", "SYN_ATL_EX", "SYN_WEST_IND")
PASSED = []


def check(label, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSED.append(label)


def _pdf_text(path):
    r = PdfReader(path)
    raw = "\n".join((p.extract_text() or "") for p in r.pages)
    return re.sub(r"\s+", " ", raw)


def _pdftotext_layout(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def main():
    tdir = WD.TARGET_DIR
    gdir = WD.GOLDEN_DIR
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    sub_path = os.path.join(TASK_DIR, "submission.md")
    meta_path = os.path.join(TASK_DIR, "metadata.json")
    note_path = os.path.join(TASK_DIR, "DESIGN_NOTE.md")
    prompt_path = os.path.join(TASK_DIR, "prompt.txt")

    fig = json.load(open(fig_path, encoding="utf-8"))
    eff = json.load(open(eff_path, encoding="utf-8"))
    meta = json.load(open(meta_path, encoding="utf-8"))
    sub_txt = open(sub_path, encoding="utf-8").read()
    prompt_txt = open(prompt_path, encoding="utf-8").read()
    pdf_path = os.path.join(tdir, WD.FILES["term_sheet_pdf"])
    pdf_txt = _pdf_text(pdf_path)
    pdf_layout = _pdftotext_layout(pdf_path)

    # -------------------------------------------------------------------------
    # 1. Input Gates IG1-IG4 & Zero Em Dashes
    # -------------------------------------------------------------------------
    tfiles = sorted(os.listdir(tdir))
    check("IG1_file_count", len(tfiles) == 14 and len(tfiles) >= 10, f"got {len(tfiles)} files: {tfiles}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("IG1_formats_and_categories", exts == {".csv", ".xlsx", ".pdf", ".txt"}, f"exts={exts}")
    check("IG1_non_empty", all(os.path.getsize(os.path.join(tdir, f)) > 100 for f in tfiles), "empty target file")

    csv_counts = {}
    for k in ("facility_daily_csv", "syndicated_quotes_csv", "obligor_loss_csv", "import_lc_csv", "syndicate_register_csv", "buyout_legacy_spreads_csv"):
        p = os.path.join(tdir, WD.FILES[k])
        with open(p, encoding="utf-8") as fh:
            csv_counts[k] = sum(1 for _ in fh) - 1
    check("IG2_large_csv_facility", csv_counts["facility_daily_csv"] >= 27000, f"n={csv_counts['facility_daily_csv']}")
    check("IG2_large_csv_syndicated_quotes", csv_counts["syndicated_quotes_csv"] >= 24600, f"n={csv_counts['syndicated_quotes_csv']}")
    check("IG2_large_csv_obligor", csv_counts["obligor_loss_csv"] >= 33000, f"n={csv_counts['obligor_loss_csv']}")
    check("IG2_register_5900", csv_counts["syndicate_register_csv"] == 5900, f"n={csv_counts['syndicate_register_csv']}")
    check("IG2_buyout_legacy_90", csv_counts["buyout_legacy_spreads_csv"] == 90, f"n={csv_counts['buyout_legacy_spreads_csv']}")

    dists = meta.get("distractor_files", [])
    check("IG3_distractor_count", len(dists) >= 2 and all(os.path.exists(os.path.join(tdir, d)) for d in dists), str(dists))
    check("IG3_distractors_unlabelled", all("distractor" not in d.lower() and "unused" not in d.lower() for d in dists), str(dists))

    check("IG4_no_2027_std_or_crosswalk", all("crosswalk" not in f.lower() and "draft_2026" not in f.lower() for f in tfiles), str(tfiles))
    check("IG4_pdf_no_2027_in_name", "2027" not in WD.FILES["term_sheet_pdf"], WD.FILES["term_sheet_pdf"])
    check("IG4_xlsx_no_2027_in_name", "2027" not in WD.FILES["pro_forma_xlsx"], WD.FILES["pro_forma_xlsx"])

    for p_em in [prompt_path, sub_path, note_path, meta_path, os.path.join(tdir, WD.FILES["ic_thread_txt"])]:
        txt_em = open(p_em, encoding="utf-8").read()
        check(f"NO_EMDASH_{os.path.basename(p_em)}", "\u2014" not in txt_em, f"em dash found in {p_em}")
    check("NO_EMDASH_term_sheet_pdf", "\u2014" not in pdf_txt, "em dash in PDF")
    check("PDF_POSITIVE_CONTROL", "Laurentian Commercial Factoring Inc." in pdf_txt and "CAD 5.00M" in pdf_txt, "PDF missing positive control")
    check("PDF_LAYOUT_NO_CODE_WRAP", all(code in pdf_layout for code in SECTORS), "buyout code wrapped in PDF Table 1")
    check("PDF_LAYOUT_NO_AGENT_WRAP", all(ag in pdf_layout for ag in TERMINAL_AGENTS), "seller syndicate agent wrapped in PDF Table 1")

    # -------------------------------------------------------------------------
    # 2. Core Parity (Independent Child RNG Streams) & Mechanism Diagnostics
    # -------------------------------------------------------------------------
    c_rec1 = core.simulate_step1(np.random.default_rng(core.SEED))
    c_rec2 = core.simulate_step2(np.random.default_rng(core.SEED + 10007))
    c_rec3 = core.simulate_step3(np.random.default_rng(core.SEED + 20011))
    c_r1 = core.step1_all_estimates(c_rec1)
    c_r2 = core.step2_all_estimates(c_rec2)
    c_r3 = core.step3_all_estimates(c_rec3)

    for s in SECTORS:
        phi_pack = fig["step1_params"][s]["phi"]
        phi_core = c_r1["params"][s][1]
        check(f"CORE_S1_phi_parity_{s}", abs(phi_pack - phi_core) <= 0.02, f"pack={phi_pack:.4f}, core={phi_core:.4f}")
        f1_pack = fig["step1_golden"][s]
        f1_core = c_r1["golden"][s]
        check(f"CORE_S1_F1_parity_{s}", abs(f1_pack - f1_core) / f1_core < 0.005, f"pack={f1_pack}, core={f1_core}")

        f2_pack = fig["step2_golden"][s]
        f2_core = c_r2["golden"][s]
        check(f"CORE_S2_F2_exact_parity_{s}", abs(f2_pack - f2_core) < 0.002, f"pack={f2_pack}, core={f2_core}")

        f3_pack = fig["step3_golden"][s]
        f3_core = c_r3["golden"][s]
        check(f"CORE_S3_F3_exact_parity_{s}", abs(f3_pack - f3_core) < 0.002, f"pack={f3_pack}, core={f3_core}")

    check("CORE_clearance_spread_ratio", fig["cartesian"]["clearance_to_spread_ratio"] >= 2.5,
          f"ratio={fig['cartesian']['clearance_to_spread_ratio']}")

    # Step 1 pooled frontier & per-facility slope checks
    f1_d = fig["falsification"]["f1"]
    check("S1_pooled_flips_to_XBDR", fig["routes"]["pooled_S1"]["winner"] == "XBDR_EXPT", str(fig["routes"]["pooled_S1"]))
    check("S1_fac_slopes_refute_pooled",
          f1_d["fac_phi_ranges"]["XBDR_INDL"][0] >= 1.25 and f1_d["fac_phi_ranges"]["CORE_DISC"][1] <= 0.40,
          str(f1_d["fac_phi_ranges"]))

    # Step 2 multi-hop affine linking & TWFE / log-TWFE checks
    f2_d = fig["falsification"]["f2"]
    check("S2_zero_direct_overlap_3hops", all(f2_d["terminal_hops"][t] == 3 for t in TERMINAL_AGENTS), str(f2_d["terminal_hops"]))
    check("S2_twfe_deceptive_r2_zero_resid", f2_d["twfe_r2"] >= 0.99 and f2_d["twfe_max_agent_mean_resid_bps"] < 0.01, str(f2_d))
    check("S2_twfe_alone_flips_INDL", fig["routes"]["ofs_S2"]["winner"] == "INDL_CONF", str(fig["routes"]["ofs_S2"]))
    check("S2_f2_refutes_twfe_and_logtwfe",
          f2_d["ratios"]["additive_twfe"] >= 3.0 and f2_d["ratios"]["log_twfe_ratio"] >= 4.0,
          str(f2_d["ratios"]))
    for s in SECTORS:
        lt_v = fig["routes"]["log_twfe_S2"]["s2"][s]
        lo, hi = fig["step2_bands"][s]
        check(f"S2_log_twfe_outside_band_{s}", lt_v < lo or lt_v > hi, f"log_twfe={lt_v}, band=[{lo},{hi}]")

    # Step 3 pooled global (tau, se) outside bands & cross-sector tests
    for s in SECTORS:
        pol_v = fig["routes"]["ofs_S3"]["s3"][s]
        lo, hi = fig["step3_bands"][s]
        check(f"S3_pooled_outside_band_{s}", pol_v < lo or pol_v > hi, f"pooled={pol_v}, band=[{lo}, {hi}]")
    for vn, vm in fig["step3_variants"].items():
        for s in SECTORS:
            rel = abs(vm[s] - fig["step3_golden"][s]) / fig["step3_golden"][s]
            check(f"S3_variant_tight_{vn}_{s}", rel <= 0.0295, f"rel={rel:.4f}")
    f3_d = fig["falsification"]["f3"]
    check("S3_lrt_p_lt_1e30", f3_d["cross_sector_lrt_p"] < 1e-30, f"p={f3_d['cross_sector_lrt_p']}")
    check("S3_levene_p_lt_1e30", f3_d["cross_sector_levene_p"] < 1e-30, f"p={f3_d['cross_sector_levene_p']}")
    check("S3_submission_mentions_both", ("v = 8" in sub_txt and "1e-30" in sub_txt and "ANOVA" in sub_txt), "missing v=8 or LRT in submission.md")

    # -------------------------------------------------------------------------
    # 3. Bar Block R1-R7
    # -------------------------------------------------------------------------
    forbidden_cols = {
        "cap_hit", "lc_reserved", "lc_ratio", "true_theta", "a_j", "b_j",
        "hop_layer", "holdout_flag", "tau_s", "se_s", "is_correct",
    }
    for fname in tfiles:
        if fname.endswith(".csv"):
            with open(os.path.join(tdir, fname), encoding="utf-8") as fh:
                hdr = set(next(csv.reader(fh)))
            bad = hdr & forbidden_cols
            check(f"R1_no_result_cols_{fname}", not bad, f"forbidden cols {bad}")

    rec1, rec2, rec3, plan1, plan2, plan3, fixed_amort, hurdle, controls = RES.load_pack_inputs(tdir)
    check("R2_clean_daily_count", controls["daily_unique_rows"] == 27000, str(controls))
    check("R2_clean_final_quotes_count", controls["quote_final_rows"] == 12300, str(controls))
    check("R2_clean_register_count", controls["syndicate_register_rows"] == 5900, str(controls))
    check("R2_clean_settled_obligor_count", controls["loss_settled_rows"] == 33120, str(controls))

    for step_lbl, s_key, b_key in (("S1", "s1", "step1_bands"), ("S2", "s2", "step2_bands"), ("S3", "s3", "step3_bands")):
        for s in SECTORS:
            hv = fig["routes"]["reflex"][s_key][s]
            lo, hi = fig[b_key][s]
            check(f"R3_hurried_outside_{step_lbl}_{s}", hv < lo - 0.5 or hv > hi + 0.5, f"hurried={hv}, band=[{lo},{hi}]")
            rv = fig["routes"]["rigorous"][s_key][s]
            check(f"R3_rigorous_outside_{step_lbl}_{s}", rv < lo - 0.5 or rv > hi + 0.5, f"rigorous={rv}, band=[{lo},{hi}]")

    ic_txt = open(os.path.join(tdir, WD.FILES["ic_thread_txt"]), encoding="utf-8").read()
    check("R4_ic_thread_positive_control", "Matthew Tucker" in ic_txt and "CAD 5.00M" in ic_txt, "ic_thread missing positive control")
    check("R4_no_ranking_in_pdf_or_txt",
          all(w not in pdf_txt.lower() and w not in ic_txt.lower() for w in ("recommend acquiring", "best option is", "ranks first", "8.645", "8.653")),
          "ranking leak in PDF or TXT")

    check("R5_s1_non_deciding_sectors", fig["step1_params"]["XBDR_EXPT"]["phi"] > 1.2 and fig["step1_params"]["INDL_CONF"]["phi"] > 1.1, str(fig["step1_params"]))
    check("R5_s2_non_deciding_sectors", fig["step2_params"]["XBDR_EXPT"]["b_slope"] > 1.5 and fig["step2_params"]["INDL_CONF"]["b_slope"] < 0.45, str(fig["step2_params"]))
    check("R5_s3_non_deciding_sectors", fig["step3_params"]["XBDR_EXPT"]["tau"] > 0.015 and fig["step3_params"]["INDL_CONF"]["tau"] > 0.015, str(fig["step3_params"]))

    for j in eff["factorial"]["judgments"]:
        if j["kind"] == "stump":
            check(f"R6_alone_still_wrong_{j['id']}", j["alone"]["answer"] != fig["call"], str(j["alone"]))
            check(f"R6_alone_lte_third_{j['id']}", len(j["alone"]["results_rescued"]) <= len(eff["results"]) / 3.0, str(j["alone"]))
            check(f"R6_dropped_moves_call_{j['id']}", j["dropped"]["answer"] != fig["call"], str(j["dropped"]))

    check("R7_cartesian_zero_flips", fig["cartesian"]["total"] == 800 and fig["cartesian"]["flips"] == 0, str(fig["cartesian"]))
    for vdict, bdict, tag in (
        (fig["step1_variants"], fig["step1_bands"], "S1"),
        (fig["step2_variants"], fig["step2_bands"], "S2"),
        (fig["step3_variants"], fig["step3_bands"], "S3"),
    ):
        for vn, vm in vdict.items():
            for s in SECTORS:
                lo, hi = bdict[s]
                check(f"R7_variant_in_band_{tag}_{vn}_{s}", lo <= vm[s] <= hi, f"val={vm[s]}, band=[{lo},{hi}]")

    # -------------------------------------------------------------------------
    # 4. Semantic Fork Table SF1-SF14 & Pinning List Assertions
    # -------------------------------------------------------------------------
    check("SF1_window_pinned", "FY2027/28" in prompt_txt and "1 July 2027 to 30 June 2028" in pdf_txt, "SF1")
    check("SF2_asof_pinned", "April 2027" in prompt_txt and "30 April 2027" in pdf_txt and "14 May 2027" in pdf_txt, "SF2")
    check("SF3_currency_pinned", "CAD millions" in prompt_txt and "CAD M" in pdf_txt, "SF3")
    check("SF4_hurdle_pinned", "CAD 5.00M" in prompt_txt and "CAD 5.00M" in pdf_txt and fig["hurdle_cad_m"] == 5.0, "SF4")
    check("SF5_single_structure_pinned", "buyout option" in prompt_txt and "at most one buyout structure" in pdf_txt, "SF5")
    check("SF6_identity_pinned", all(f"{v:.2f}" in pdf_txt for v in (3.40, 3.60, 3.80)) and "Fixed Annual Acquisition Amortization" in pdf_txt, "SF6")
    check("SF7_cancelled_lc_pinned", "CANCELLED_PRE_ISSUE" in pdf_txt and "ISSUED or SETTLED" in pdf_txt, "SF7")
    check("SF8_standby_lc_policy_pinned",
          "standby-LC reserve blocks" in pdf_txt and "rather than uniform 1-to-1 face subtraction" in pdf_txt
          and "16.8%" in pdf_txt and "18.4%" in pdf_txt and "17.8%" in pdf_txt, "SF8")
    check("SF9_s1_variants_same_call", len(fig["step1_variants"]) == 10 and fig["cartesian"]["flips"] == 0, "SF9")
    check("SF10_s2_basis_pinned",
          "LAURENTIAN_REF" in pdf_txt and "VOID_SUPERSEDED" in pdf_txt and "FINAL" in pdf_txt
          and "3.80%" in pdf_txt and "135.0M" in pdf_txt and "225.0M" in pdf_txt and "315.0M" in pdf_txt, "SF10")
    for s in SECTORS:
        diff_w = abs(fig["step2_golden_share_w"][s] - fig["step2_golden"][s]) / fig["step2_golden"][s]
        check(f"SF10_share_vs_balance_invariant_{s}", diff_w < 1e-4, f"diff={diff_w:.6f}")
    check("SF11_s2_10_affine_variants", len(fig["step2_variants"]) == 10 and fig["cartesian"]["flips"] == 0, "SF11")
    check("SF12_s3_families_same_call", all(k in fig["step3_variants"] for k in ("anova_gamma", "anova_lognorm", "anova_beta", "anova_norm", "anova_invgauss")), "SF12")
    check("SF13_s3_vc_same_call", all(k in fig["step3_variants"] for k in ("anova_gamma", "reml_gamma", "wls_gamma", "recent4y_gamma")), "SF13")
    check("SF14_rounding_tiebreak_pinned", "full floating-point precision" in pdf_txt and "exact tie" in pdf_txt, "SF14")
    check("PIN_treaty_terms_pinned", "475.0M" in pdf_txt and "5.90%" in pdf_txt and "120 obligors" in pdf_txt and "180 obligors" in pdf_txt and "160 obligors" in pdf_txt, "treaty pins")

    # -------------------------------------------------------------------------
    # 5. Realism Sweep & Leak Guards
    # -------------------------------------------------------------------------
    for k, col in (
        ("import_lc_csv", "lc_id"),
        ("syndicate_register_csv", "facility_id"),
        ("syndicated_quotes_csv", "quote_id"),
        ("buyout_legacy_spreads_csv", "legacy_facility_id"),
        ("obligor_loss_csv", "obligor_qtr_id"),
    ):
        nums = []
        with open(os.path.join(tdir, WD.FILES[k]), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                m = re.search(r"(\d+)$", row[col].strip())
                if m:
                    nums.append(int(m.group(1)))
        u_nums = sorted(set(nums))
        diffs = set(np.diff(u_nums).tolist())
        check(f"REALISM_nonseq_ids_{k}", len(diffs) >= 5, f"only {len(diffs)} distinct ID steps")

    hols = set()
    for yr in range(2020, 2029):
        hols |= WD._canadian_holidays(yr)
    for k, col in (("facility_daily_csv", "obs_date"), ("syndicated_quotes_csv", "assessment_date")):
        dates = []
        with open(os.path.join(tdir, WD.FILES[k]), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                dates.append(RES.parse_date(row[col]))
        check(f"REALISM_no_weekends_or_holidays_{k}", all(d.weekday() < 5 and d not in hols for d in dates), k)
        check(f"REALISM_max_date_le_archive_close_{k}", max(dates) <= dt.date(2027, 4, 30), f"max={max(dates)}")

    q_counts = {}
    with open(os.path.join(tdir, WD.FILES["syndicated_quotes_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            aq = row["assessment_quarter"].strip()
            q_counts[aq] = q_counts.get(aq, 0) + 1
    check("REALISM_varying_quarterly_quote_counts", len(set(q_counts.values())) >= 15, f"distinct counts={len(set(q_counts.values()))}")

    # Zero method hints or distractor/mess leaks in Term Sheet & IC thread
    method_bans = (
        "affine", "quantile", "upper envelope", "check loss", "stochastic frontier",
        "phi_s", "slope", "intercept", "twfe", "two-way fixed", "log-twfe", "deming",
        "alternating least", "anova", "reml", "krige", "variance component", "multi-hop",
    )
    check("LEAK_term_sheet_zero_method_hints",
          all(tok not in pdf_txt.lower() for tok in method_bans),
          "method vocabulary leaked into Term Sheet PDF")
    check("LEAK_term_sheet_no_distractor_or_mess_hints",
          all(tok not in pdf_txt.lower() for tok in ("staffing", "yield curve", "retransmission", "mixed erp")),
          "Term Sheet must not label distractors or announce Layer-1 cleaning quirks")
    check("LEAK_ic_thread_no_distractor_or_mess_hints",
          all(tok not in ic_txt.lower() for tok in ("staffing", "corra", "retransmitted", "mixed canadian", ".csv", ".xlsx"))
          and "14:35:00 -0400" in ic_txt,
          "IC thread must not list filenames, label distractors, or announce Layer-1 mess")

    with open(os.path.join(tdir, WD.FILES["dist_corra_csv"]), encoding="utf-8") as fh:
        fx_vals = [float(row["cad_usd_month_end_fx"]) for row in csv.DictReader(fh)]
    check("REALISM_corra_fx_no_floor_clamp",
          min(fx_vals) >= 1.30 and max(fx_vals) <= 1.42 and sum(1 for x in fx_vals if x == min(fx_vals)) == 1,
          f"fx range=[{min(fx_vals)}, {max(fx_vals)}]")

    pool_seq, seen_p, pool_cnts, seen_oq = [], set(), {}, set()
    with open(os.path.join(tdir, WD.FILES["obligor_loss_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            oqid = row["obligor_qtr_id"].strip()
            if oqid in seen_oq or row["record_status"].strip().upper() != "SETTLED":
                continue
            seen_oq.add(oqid)
            key = (row["quarter"].strip(), row["pool_id"].strip())
            if key not in seen_p:
                seen_p.add(key)
                pool_seq.append(key)
            pool_cnts[key] = pool_cnts.get(key, 0) + 1
    first_20_sz = [pool_cnts[k] for k in pool_seq[:20]]
    check("REALISM_obligor_pool_sizes_not_cycling",
          first_20_sz[:10] != [2, 3, 4, 6, 8, 2, 3, 4, 6, 8],
          f"first 10 pool sizes cycled: {first_20_sz[:10]}")

    # -------------------------------------------------------------------------
    # 6. Distractor Deletion Invariance
    # -------------------------------------------------------------------------
    tmp_d = tempfile.mkdtemp(prefix="dist-invar-")
    try:
        shutil.copytree(tdir, os.path.join(tmp_d, "target"))
        for df in dists:
            os.remove(os.path.join(tmp_d, "target", df))
        fig_nodist, _ = RES.compute_all(os.path.join(tmp_d, "target"))
        check("DISTRACTOR_call_invariant", fig_nodist["call"] == fig["call"], "call moved")
        for key in ("step1_golden", "step2_golden", "step3_golden", "golden_nc"):
            check(f"DISTRACTOR_{key}_invariant", fig_nodist[key] == fig[key], f"{key} moved")
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)

    # -------------------------------------------------------------------------
    # 7. Golden Workbook Checks & submission.md Parity
    # -------------------------------------------------------------------------
    gfiles = sorted(os.listdir(gdir))
    check("GOLDEN_exact_single_file", gfiles == [WD.GOLDEN_FILES["xlsx"]], str(gfiles))
    gpath = os.path.join(gdir, WD.GOLDEN_FILES["xlsx"])
    wb_g = openpyxl.load_workbook(gpath, data_only=True)
    check("GOLDEN_no_step123_tabs", all(not re.search(r"(^|_)s(tep)?[123]_", t.lower()) for t in wb_g.sheetnames), str(wb_g.sheetnames))
    check("GOLDEN_opens_with_call", "Acquire Core Invoice Discounting" in str(wb_g["Buyout Recommendation"]["A2"].value), "missing call on sheet 1")

    n_f, calc_res = deliver.verify_calc_recalculation(gpath)
    check("GOLDEN_calc_zero_errors", n_f >= 250 and calc_res["CORE_CALL"] == "ACQUIRE", str(calc_res))
    for s in SECTORS:
        check(f"GOLDEN_calc_parity_{s}", abs(calc_res[s] - fig["golden_nc"][s]) < 0.002, f"calc={calc_res[s]}, fig={fig['golden_nc'][s]}")
        check(f"SUBMISSION_s1_present_{s}", f"{fig['step1_golden'][s]:.3f}" in sub_txt, s)
        check(f"SUBMISSION_s2_present_{s}", f"{fig['step2_golden'][s]:.3f}" in sub_txt, s)
        check(f"SUBMISSION_s3_present_{s}", f"{fig['step3_golden'][s]:.3f}" in sub_txt, s)

    check("SUBMISSION_no_stale_stump_block", "## How is each model stumped?" not in sub_txt, "stale stump block in v7 submission.md")
    fr_m = re.search(r"## Final Recommendation\n(.*?)\n## ", sub_txt, re.S)
    check("SUBMISSION_final_rec_found", fr_m is not None, "no Final Recommendation")
    fr_txt = fr_m.group(1)
    first_sent = fr_txt.strip().split(".")[0]
    check("SUBMISSION_first_sent_no_figures", not re.search(r"\d+\.\d+", first_sent), f"figure in first sentence: {first_sent}")
    for comb_v in (f"{fig['golden_nc']['CORE_DISC']:.3f}", f"{fig['golden_nc']['XBDR_EXPT']:.3f}", f"{fig['golden_nc']['INDL_CONF']:.3f}"):
        check(f"SUBMISSION_final_rec_has_headline_nc_{comb_v}", comb_v in fr_txt, f"Headline NEC {comb_v} missing from Final Recommendation")

    alt_m = re.search(r"## Alternative Answers / Paths\n(.*)", sub_txt, re.S)
    check("SUBMISSION_alt_box_found", alt_m is not None, "no Alternative Answers / Paths")
    alt_txt = alt_m.group(1)
    check("SUBMISSION_alt_has_pooled_and_twfe",
          ("pooled cross-sector" in alt_txt.lower() and "per-facility" in alt_txt.lower()
           and "additive" in alt_txt.lower() and "log-twfe" in alt_txt.lower()),
          "Alternative Answers / Paths missing pooled frontier or TWFE/log-TWFE")

    print(f"PASS  checks.py ({len(PASSED)}/{len(PASSED)} assertions passed)")


if __name__ == "__main__":
    main()
