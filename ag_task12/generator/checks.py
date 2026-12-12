#!/usr/bin/env python3
"""ag_task12/generator/checks.py: Comprehensive Stage-3 assertion suite (60+ assertions) covering:
  - IG1-IG4 client input gates (10+ usable files, 2+ categories, 3 large messy CSVs, 2+ distractors)
  - Bar block R1-R7 (raw material, neutral mess, hurried outside band, no plant, cross-sector footprint,
    one-fact hints, 640-variant rivals)
  - Every semantic fork row SF1-SF14 from DESIGN_NOTE.md
  - Pinning list verification against shipped PDF/XLSX/CSVs with positive controls
  - Realism sweep (no constant-step IDs, no weekend/holiday postings, no post-as-of archive obs,
    non-identical period counts, zero em dashes anywhere)
  - Step 1 LC active-interval reconstruction parity with core.py (phi within +/-0.02, clearance/spread >= 2.5x)
  - Step 3 exact core.py fidelity (pooled global tau,se strictly outside band on F3_INDL & F3_CORE, LRT p < 1e-30)
  - Distractor deletion invariance
  - Golden XLSX LibreOffice Calc zero-error check and submission.md parity
"""
import csv
import datetime as dt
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
    check("IG1_file_count", len(tfiles) == 13 and len(tfiles) >= 10, f"got {len(tfiles)} files")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("IG1_formats_and_categories", exts == {".csv", ".xlsx", ".pdf", ".txt"}, f"exts={exts}")
    check("IG1_non_empty", all(os.path.getsize(os.path.join(tdir, f)) > 100 for f in tfiles), "empty target file")

    # IG2: Large messy CSVs (>= 20,000 rows and >= 10-20 printed pages)
    csv_counts = {}
    for k in ("facility_daily_csv", "shipment_lots_csv", "obligor_loss_csv", "import_lc_csv", "monthly_funded_csv"):
        p = os.path.join(tdir, WD.FILES[k])
        with open(p, encoding="utf-8") as fh:
            csv_counts[k] = sum(1 for _ in fh) - 1
    check("IG2_large_csv_facility", csv_counts["facility_daily_csv"] >= 27000, f"n={csv_counts['facility_daily_csv']}")
    check("IG2_large_csv_shipments", csv_counts["shipment_lots_csv"] >= 36000, f"n={csv_counts['shipment_lots_csv']}")
    check("IG2_large_csv_obligor", csv_counts["obligor_loss_csv"] >= 33000, f"n={csv_counts['obligor_loss_csv']}")

    # IG3: 2+ unlabelled distractors declared only in metadata.json
    dists = meta.get("distractor_files", [])
    check("IG3_distractor_count", len(dists) >= 2 and all(os.path.exists(os.path.join(tdir, d)) for d in dists), str(dists))
    check("IG3_distractors_unlabelled", all("distractor" not in d.lower() and "unused" not in d.lower() for d in dists), str(dists))

    # IG4: Zero house-template tells & zero em dashes across all text artifacts
    check("IG4_no_2027_std_or_crosswalk", all("crosswalk" not in f.lower() and "draft_2026" not in f.lower() for f in tfiles), str(tfiles))
    check("IG4_pdf_no_2027_in_name", "2027" not in WD.FILES["term_sheet_pdf"], WD.FILES["term_sheet_pdf"])
    check("IG4_xlsx_no_2027_in_name", "2027" not in WD.FILES["pro_forma_xlsx"], WD.FILES["pro_forma_xlsx"])

    for p_em in [prompt_path, sub_path, note_path, meta_path, os.path.join(tdir, WD.FILES["ic_thread_txt"])]:
        txt_em = open(p_em, encoding="utf-8").read()
        check(f"NO_EMDASH_{os.path.basename(p_em)}", "\u2014" not in txt_em, f"em dash found in {p_em}")
    check("NO_EMDASH_term_sheet_pdf", "\u2014" not in pdf_txt, "em dash in PDF")
    # Positive control on PDF text extraction (H25 / dataset-generation §11)
    check("PDF_POSITIVE_CONTROL", "Laurentian Commercial Factoring Inc." in pdf_txt and "CAD 5.00M" in pdf_txt, "PDF missing positive control")
    check("PDF_LAYOUT_NO_CODE_WRAP", all(code in pdf_layout for code in SECTORS), "buyout code wrapped in PDF Table 1")

    # -------------------------------------------------------------------------
    # 2. Core Parity & Watch Items 1, 2, 3
    # -------------------------------------------------------------------------
    rng_c = np.random.default_rng(core.SEED)
    c_rec1 = core.simulate_step1(rng_c)
    c_rec2 = core.simulate_step2(rng_c)
    c_rec3 = core.simulate_step3(rng_c)
    c_r1 = core.step1_all_estimates(c_rec1)
    c_r2 = core.step2_all_estimates(c_rec2)
    c_r3 = core.step3_all_estimates(c_rec3)

    for s in SECTORS:
        phi_pack = fig["step1_params"][s]["phi"]
        phi_core = c_r1["params"][s][1]
        check(f"WATCH1_phi_parity_{s}", abs(phi_pack - phi_core) <= 0.02, f"pack={phi_pack:.4f}, core={phi_core:.4f}")
        f1_pack = fig["step1_golden"][s]
        f1_core = c_r1["golden"][s]
        check(f"WATCH1_F1_parity_{s}", abs(f1_pack - f1_core) / f1_core < 0.005, f"pack={f1_pack}, core={f1_core}")

    check("WATCH1_clearance_spread_ratio", fig["cartesian"]["clearance_to_spread_ratio"] >= 2.5,
          f"ratio={fig['cartesian']['clearance_to_spread_ratio']}")

    for s in SECTORS:
        f2_pack = fig["step2_golden"][s]
        f2_core = c_r2["golden"][s]
        check(f"WATCH2_F2_parity_{s}", abs(f2_pack - f2_core) / f2_core < 0.002, f"pack={f2_pack}, core={f2_core}")
        f3_pack = fig["step3_golden"][s]
        f3_core = c_r3["golden"][s]
        check(f"WATCH2_F3_exact_parity_{s}", abs(f3_pack - f3_core) < 0.002, f"pack={f3_pack}, core={f3_core}")

    # Watch Item 2: pooled global (tau, se) strictly outside 3% band on F3_INDL and F3_CORE
    for s in ("CORE_DISC", "INDL_CONF"):
        pol_v = fig["routes"]["ofs_S3"]["s3"][s]
        lo, hi = fig["step3_bands"][s]
        check(f"WATCH2_pooled_outside_band_{s}", pol_v < lo or pol_v > hi, f"pooled={pol_v}, band=[{lo}, {hi}]")
    # Watch Item 2: all 8 Step 3 variants within +/- 2.9% of golden
    for vn, vm in fig["step3_variants"].items():
        for s in SECTORS:
            rel = abs(vm[s] - fig["step3_golden"][s]) / fig["step3_golden"][s]
            check(f"WATCH2_s3_variant_tight_{vn}_{s}", rel <= 0.0295, f"rel={rel:.4f}")

    # Watch Item 3: Step 3 cross-sector LRT p < 1e-30 & Levene F p < 1e-30 & both reported in submission.md
    f3_d = fig["falsification"]["f3"]
    check("WATCH3_lrt_p_lt_1e30", f3_d["cross_sector_lrt_p"] < 1e-30, f"p={f3_d['cross_sector_lrt_p']}")
    check("WATCH3_levene_p_lt_1e30", f3_d["cross_sector_levene_p"] < 1e-30, f"p={f3_d['cross_sector_levene_p']}")
    check("WATCH3_submission_mentions_both",
          ("v = 8" in sub_txt and "1e-30" in sub_txt and "ANOVA" in sub_txt),
          "submission.md must report both held-out v=8 block-SD test and sector-stratified ANOVA/LRT p < 1e-30")

    # -------------------------------------------------------------------------
    # 3. Bar Block R1-R7
    # -------------------------------------------------------------------------
    # R1: Raw material only; no shipped CSV column holds a result or hidden flag
    forbidden_cols = {"cap_hit", "lc_reserved", "lc_ratio", "mean_lot_size", "cycle_exp", "shifted", "tau_s", "se_s", "is_correct"}
    for fname in tfiles:
        if fname.endswith(".csv"):
            with open(os.path.join(tdir, fname), encoding="utf-8") as fh:
                hdr = set(next(csv.reader(fh)))
            bad = hdr & forbidden_cols
            check(f"R1_no_result_cols_{fname}", not bad, f"forbidden cols {bad}")
    # Positive control for monthly_funded_balances.csv
    with open(os.path.join(tdir, WD.FILES["monthly_funded_csv"]), encoding="utf-8") as fh:
        m_hdr = set(next(csv.reader(fh)))
    check("R1_monthly_no_lot_or_lanes", ("active_lanes" not in m_hdr and "mean_lot_size" not in m_hdr and "avg_funded_ead_cad_m" in m_hdr), str(m_hdr))

    # R2: Neutral Layer-1 mess (checking dedup + void exclusion doesn't decide call vs clean truth)
    rec1, rec2, rec3, plan1, plan2, plan3, fixed_amort, hurdle, controls = RES.load_pack_inputs(tdir)
    check("R2_clean_daily_count", controls["daily_unique_rows"] == 27000, str(controls))
    check("R2_clean_monthly_count", controls["monthly_rows"] == 1728, str(controls))
    check("R2_clean_settled_obligor_count", controls["loss_settled_rows"] == 33120, str(controls))
    check("R2_vol_reconciliation_exact", controls["max_vol_recon_err_cad_m"] < 0.001, str(controls["max_vol_recon_err_cad_m"]))

    # R3: Hurried figures strictly outside bands by clear margin on all 3 hard steps
    for step_lbl, s_key, b_key in (("S1", "s1", "step1_bands"), ("S2", "s2", "step2_bands"), ("S3", "s3", "step3_bands")):
        for s in SECTORS:
            hv = fig["routes"]["reflex"][s_key][s]
            lo, hi = fig[b_key][s]
            check(f"R3_hurried_outside_{step_lbl}_{s}", hv < lo - 0.5 or hv > hi + 0.5, f"hurried={hv}, band=[{lo},{hi}]")
            rv = fig["routes"]["rigorous"][s_key][s]
            check(f"R3_rigorous_outside_{step_lbl}_{s}", rv < lo - 0.5 or rv > hi + 0.5, f"rigorous={rv}, band=[{lo},{hi}]")

    # R4: No plant / no decoy memo ranking candidates
    ic_txt = open(os.path.join(tdir, WD.FILES["ic_thread_txt"]), encoding="utf-8").read()
    check("R4_ic_thread_positive_control", "Matthew Tucker" in ic_txt and "CAD 5.00M" in ic_txt, "ic_thread missing positive control")
    check("R4_no_ranking_in_pdf_or_txt",
          all(w not in pdf_txt.lower() and w not in ic_txt.lower() for w in ("recommend acquiring", "best option is", "ranks first", "8.644", "8.653")),
          "ranking leak in PDF or TXT")

    # R5: Cross-sector footprint outside deciding option (CORE_DISC)
    check("R5_s1_non_deciding_sectors", fig["step1_params"]["XBDR_EXPT"]["phi"] > 1.2 and fig["step1_params"]["INDL_CONF"]["phi"] > 1.1, str(fig["step1_params"]))
    check("R5_s2_non_deciding_sectors", fig["step2_params"]["XBDR_EXPT"]["c0"] > 1.2 and fig["step2_params"]["INDL_CONF"]["c0"] > 2.0, str(fig["step2_params"]))
    check("R5_s3_non_deciding_sectors", fig["step3_params"]["XBDR_EXPT"]["tau"] > 0.015 and fig["step3_params"]["INDL_CONF"]["tau"] > 0.015, str(fig["step3_params"]))

    # R6: One-fact test (each single stump fixed on reflex leaves call wrong & rescues <= 1/3)
    for j in eff["factorial"]["judgments"]:
        if j["kind"] == "stump":
            check(f"R6_alone_still_wrong_{j['id']}", j["alone"]["answer"] != fig["call"], str(j["alone"]))
            check(f"R6_alone_lte_third_{j['id']}", len(j["alone"]["results_rescued"]) <= len(eff["results"]) / 3.0, str(j["alone"]))
            check(f"R6_dropped_moves_call_{j['id']}", j["dropped"]["answer"] != fig["call"], str(j["dropped"]))

    # R7: All 640 Cartesian rivals file CORE_DISC and all step variants stay inside bands
    check("R7_cartesian_zero_flips", fig["cartesian"]["total"] == 640 and fig["cartesian"]["flips"] == 0, str(fig["cartesian"]))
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
    check("SF1_window_pinned", "1 July 2027 to 30 June 2028" in prompt_txt and "1 July 2027 to 30 June 2028" in pdf_txt, "SF1")
    check("SF2_asof_pinned", "30 April 2027" in prompt_txt and "30 April 2027" in pdf_txt and "14 May 2027" in pdf_txt, "SF2")
    check("SF3_currency_pinned", "CAD millions" in prompt_txt and "CAD M" in pdf_txt, "SF3")
    check("SF4_hurdle_pinned", "CAD 5.00M" in prompt_txt and "CAD 5.00M" in pdf_txt and fig["hurdle_cad_m"] == 5.0, "SF4")
    check("SF5_single_structure_pinned", "Acquiring a single structure" in prompt_txt and "at most one buyout structure" in pdf_txt, "SF5")
    check("SF6_identity_pinned", all(f"{v:.2f}" in pdf_txt for v in (3.40, 3.60, 3.80)) and "Fixed Annual Acquisition Amortization" in pdf_txt, "SF6")
    check("SF7_cancelled_lc_pinned", "CANCELLED_PRE_ISSUE" in pdf_txt and "ISSUED or SETTLED" in pdf_txt, "SF7")
    check("SF8_monthly_capping_pinned", "12 fiscal months" in pdf_txt and "16.8%" in pdf_txt and "18.4%" in pdf_txt and "17.8%" in pdf_txt, "SF8")
    check("SF9_s1_variants_same_call", len(fig["step1_variants"]) == 10 and fig["cartesian"]["flips"] == 0, "SF9")
    # SF10: also assert unweighted daily mean lot size vs lot-weighted mean lot size parity (<0.1%)
    for s in SECTORS:
        diff_u = abs(fig["step2_golden_unw"][s] - fig["step2_golden"][s]) / fig["step2_golden"][s]
        check(f"SF10_lot_weighting_invariant_{s}", diff_u < 0.002, f"diff={diff_u:.5f}")
    check("SF11_all_24_programs_pinned", "All 24 commercial factoring programs" in pdf_txt and "7.2%" in pdf_txt and "7.8%" in pdf_txt and "7.5%" in pdf_txt, "SF11")
    check("SF12_s3_families_same_call", all(k in fig["step3_variants"] for k in ("anova_gamma", "anova_lognorm", "anova_beta", "anova_norm", "anova_invgauss")), "SF12")
    check("SF13_s3_vc_same_call", all(k in fig["step3_variants"] for k in ("anova_gamma", "reml_gamma", "wls_gamma", "recent4y_gamma")), "SF13")
    check("SF14_rounding_tiebreak_pinned", "full floating-point precision" in pdf_txt and "exact tie" in pdf_txt, "SF14")
    check("PIN_treaty_terms_pinned", "475.0M" in pdf_txt and "5.90%" in pdf_txt and "120 obligors" in pdf_txt and "180 obligors" in pdf_txt and "160 obligors" in pdf_txt, "treaty pins")

    # -------------------------------------------------------------------------
    # 5. Realism Sweep (IDs, Calendar, No Post-As-Of Obs, Non-Identical Period Counts)
    # -------------------------------------------------------------------------
    # Non-constant-step IDs on LC, Shipment Batches, and Obligor Loss records (H37)
    for k, col in (("import_lc_csv", "lc_id"), ("shipment_lots_csv", "settlement_batch_id"), ("obligor_loss_csv", "obligor_qtr_id")):
        nums = []
        with open(os.path.join(tdir, WD.FILES[k]), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                m = re.search(r"(\d+)$", row[col].strip())
                if m:
                    nums.append(int(m.group(1)))
        u_nums = sorted(set(nums))
        diffs = set(np.diff(u_nums).tolist())
        check(f"REALISM_nonseq_ids_{k}", len(diffs) >= 5, f"only {len(diffs)} distinct ID steps")

    # Zero weekend/holiday postings and max obs_date <= 2027-04-30 on facility_daily_balances.csv & shipment_lot_billings.csv
    hols = set()
    for yr in range(2020, 2029):
        hols |= WD._canadian_holidays(yr)
    for k, col in (("facility_daily_csv", "obs_date"), ("shipment_lots_csv", "billing_date")):
        dates = []
        with open(os.path.join(tdir, WD.FILES[k]), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                dates.append(RES.parse_date(row[col]))
        check(f"REALISM_no_weekends_or_holidays_{k}", all(d.weekday() < 5 and d not in hols for d in dates), k)
        check(f"REALISM_max_date_le_archive_close_{k}", max(dates) <= dt.date(2027, 4, 30), f"max={max(dates)}")
    # Non-identical monthly batch counts across calendar months in shipment_lot_billings.csv
    ym_counts = {}
    with open(os.path.join(tdir, WD.FILES["shipment_lots_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = RES.parse_date(row["billing_date"])
            ym = f"{d.year:04d}-{d.month:02d}"
            ym_counts[ym] = ym_counts.get(ym, 0) + 1
    check("REALISM_varying_monthly_counts", len(set(ym_counts.values())) >= 10, f"distinct monthly counts={len(set(ym_counts.values()))}")

    # Stage-4 Leak-Reader & CSV realism guards (unlabelled distractors, zero mess hints, FX no clamp, pool order)
    check(
        "LEAK_term_sheet_no_distractor_or_mess_hints",
        all(tok not in pdf_txt.lower() for tok in ("staffing", "yield curve", "retransmission", "mixed erp")),
        "Term Sheet must not label distractors or announce Layer-1 cleaning quirks",
    )
    check(
        "LEAK_ic_thread_no_distractor_or_mess_hints",
        all(tok not in ic_txt.lower() for tok in ("staffing", "corra", "retransmitted", "mixed canadian", ".csv", ".xlsx"))
        and "14:35:00 -0400" in ic_txt,
        "IC thread must not list filenames, label distractors, or announce Layer-1 mess, and must set Megan Hamilton at 14:35:00 -0400",
    )
    with open(os.path.join(tdir, WD.FILES["dist_corra_csv"]), encoding="utf-8") as fh:
        fx_vals = [float(row["cad_usd_month_end_fx"]) for row in csv.DictReader(fh)]
    check(
        "REALISM_corra_fx_no_floor_clamp",
        min(fx_vals) >= 1.30 and max(fx_vals) <= 1.42 and sum(1 for x in fx_vals if x == min(fx_vals)) == 1,
        f"fx range=[{min(fx_vals)}, {max(fx_vals)}]",
    )
    pool_seq = []
    seen_p = set()
    pool_cnts = {}
    with open(os.path.join(tdir, WD.FILES["obligor_loss_csv"]), encoding="utf-8") as fh:
        seen_oq = set()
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
    check(
        "REALISM_obligor_pool_sizes_not_cycling",
        first_20_sz[:10] != [2, 3, 4, 6, 8, 2, 3, 4, 6, 8],
        f"first 10 pool sizes cycled: {first_20_sz[:10]}",
    )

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
    # 7. Golden Workbook Checks (Single Requested File, Calc Recalc, Tab Names, Parity)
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

    # Check Final Recommendation contains zero Combine figures
    fr_m = re.search(r"## Final Recommendation\n(.*?)\n## ", sub_txt, re.S)
    check("SUBMISSION_final_rec_found", fr_m is not None, "no Final Recommendation")
    fr_txt = fr_m.group(1)
    first_sent = fr_txt.strip().split(".")[0]
    check("SUBMISSION_first_sent_no_figures", not re.search(r"\d+\.\d+", first_sent), f"figure in first sentence: {first_sent}")
    for comb_v in (f"{fig['golden_nc']['CORE_DISC']:.3f}", f"{fig['golden_nc']['XBDR_EXPT']:.3f}", f"{fig['golden_nc']['INDL_CONF']:.3f}"):
        check(f"SUBMISSION_final_rec_no_combine_{comb_v}", comb_v not in fr_txt, f"Combine figure {comb_v} in Final Recommendation")

    print(f"PASS  checks.py ({len(PASSED)}/{len(PASSED)} assertions passed)")


if __name__ == "__main__":
    main()
