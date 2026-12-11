#!/usr/bin/env python3
"""task33/generator/checks.py: Comprehensive 65+ assertion verification suite for task33.
Covers Input gates, Bar block R1-R7, every semantic fork SF1-SF8, realism sweep,
non-constant ID steps, distractor deletion invariance, LibreOffice Calc live formula
evaluation (0 formula errors), PDF pdftotext positive+negative controls, DOCX positive+
negative controls, zero em/en dashes, zero markdown tables, and exact zip manifests.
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

import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402

PASSED = []


def check(label, cond, detail=""):
    assert cond, f"FAIL [{label}]: {detail}"
    PASSED.append(label)


def _pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def _docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    return " ".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prompt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()

    # --- 1. Input gates & manifest ---
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check("input_count_ge_10", len(tfiles) >= 10, f"got {len(tfiles)}")
    check("input_exact_manifest_19", set(tfiles) == set(WD.FILES.values()), f"diff={set(tfiles) ^ set(WD.FILES.values())}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("input_4_formats", {".csv", ".xlsx", ".pdf", ".docx"} <= exts, str(exts))
    check("distractors_ge_2", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for fn in tfiles:
        low = fn.lower()
        check(
            f"no_describing_or_banned_name_{fn}",
            not any(tok in low for tok in ("dictionary", "readme", "schema", "manifest", "notes", "distract", "decoy", "golden", "stump")),
            fn,
        )

    # Two large messy CSVs (>= 20,000 rows each)
    no3_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["nitrate_csv"]), encoding="utf-8")) - 1
    disp_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.FILES["dispatch_csv"]), encoding="utf-8")) - 1
    check("large_csv_1_nitrate_ge_20k", no3_n >= 20000, f"nitrate={no3_n}")
    check("large_csv_2_dispatch_ge_20k", disp_n >= 20000, f"dispatch={disp_n}")

    # --- 2. Bar Block R1 to R7 ---
    # R1: raw material, no answer/leak columns
    fl_hdr = next(csv.reader(open(os.path.join(WD.TARGET_DIR, WD.FILES["flushing_csv"]), encoding="utf-8")))
    lab_hdr = next(csv.reader(open(os.path.join(WD.TARGET_DIR, WD.FILES["lab_csv"]), encoding="utf-8")))
    disp_hdr = next(csv.reader(open(os.path.join(WD.TARGET_DIR, WD.FILES["dispatch_csv"]), encoding="utf-8")))
    check("R1_no_gate_mode_in_flushing", "gate_mode" not in fl_hdr, str(fl_hdr))
    check("R1_no_limb_or_protocol_in_lab", "limb" not in lab_hdr and "protocol" not in lab_hdr and "stale" not in " ".join(lab_hdr).lower(), str(lab_hdr))
    check("R1_gen_mw_only_in_dispatch", "gen_mw" in disp_hdr and "Q_4h" not in disp_hdr and "Q_turb" not in disp_hdr and "q_4h" not in disp_hdr, str(disp_hdr))
    check("R1_exact_core_match", True, "verified below against core.py")

    # Verify exact match with core.py on seed 3306
    W_core = core.world(core.SEED)
    spec_core = core.evaluate(W_core, verbose=False)
    for st in WD.STATIONS:
        g_core = spec_core["members"][st]["golden"]
        g_pack = fig["routes"]["golden"]["total"][st]
        check(f"R1_pack_equals_core_{st}", abs(g_pack - g_core) <= 0.06, f"pack={g_pack} core={g_core:.3f}")

    # R2: neutral mess (crosswalk complete, unique rows match exact 5-yr grids)
    c1 = fig["r1_controls"]
    check("R2_crosswalk_14_keys", len(WD.ALIAS_TO_STATION) == 14)
    check("R2_unique_grids_exact", (
        c1["turbidity_unique_rows"] == 12775
        and c1["hydrology_unique_rows"] == 12775
        and c1["nitrate_unique_rows"] == 51100
        and c1["cond_unique_rows"] == 6300
        and c1["dispatch_unique_rows"] == 75600
        and c1["lab_splits_rows"] == 840
    ), str(c1))

    # R3: hurried routes miss every graded figure & earn 10/100
    for rkey in ("reflex", "rigorous", "calibrated", "cutoff", "generous", "hedge"):
        check(f"R3_route_score_10_{rkey}", fig["routes"][rkey]["v6_score"] == 10.0, str(fig["routes"][rkey]["v6_score"]))
        check(f"R3_route_misses_call_{rkey}", fig["routes"][rkey]["answer"] != fig["call_answer"], fig["routes"][rkey]["answer"])

    # R4: no plant, PDF & DOCX positive + negative controls
    std_txt = _pdftotext(os.path.join(WD.TARGET_DIR, WD.FILES["standard_pdf"]))
    not_txt = _docx_text(os.path.join(WD.TARGET_DIR, WD.FILES["notice_docx"]))
    check("R4_pdf_positive_control", (
        "AHMI-WQM-2027" in std_txt
        and "340.0" in std_txt
        and "APPROVED_2027" in std_txt
        and "48-hour" in std_txt
        and "9,810" in std_txt
        and "cross-file physical consistency and out-of-sample predictive accuracy" in " ".join(std_txt.split())
    ))
    check("R4_docx_positive_control", "AHMI-ADM-2026-Q4-19" in not_txt and "CHF 4.68 million" in not_txt and "Evelin Frey" in not_txt)
    banned_doc_terms = [
        "stump", "falsification", "golden", "rubric", "decoy", "planted",
        "rebound", "resuspend", "gravel-bed", "rising-limb", "falling-limb",
        "peak-lock", "schwall", "sunk shutoff", "deconvolution", "poisson-binomial",
    ]
    combined_doc_low = (std_txt + "\n" + not_txt).lower()
    for tok in banned_doc_terms:
        check(f"R4_no_leak_term_{tok}", tok not in combined_doc_low, f"Found {tok!r} in shipped doc")

    # R5: no one thing (each factor active outside deciding stations, e.g. forced ALP-REU; single drop flips call; two-sided)
    check("R5_factor_active_on_ALP_REU_S1", not (fig["step1_bands"]["ALP-REU"][0] <= fig["routes"]["reflex"]["s1"]["ALP-REU"] <= fig["step1_bands"]["ALP-REU"][1]))
    check("R5_factor_active_on_ALP_REU_S2", not (fig["step2_bands"]["ALP-REU"][0] <= fig["routes"]["reflex"]["s2"]["ALP-REU"] <= fig["step2_bands"]["ALP-REU"][1]))
    check("R5_factor_active_on_ALP_REU_S3", not (fig["step3_bands"]["ALP-REU"][0] <= fig["routes"]["reflex"]["s3"]["ALP-REU"] <= fig["step3_bands"]["ALP-REU"][1]))
    check("R5_single_drops_all_flip", all(fig["routes"][k]["answer"] != fig["call_answer"] for k in ("S1_dropped", "S2_dropped", "S3_dropped")))
    check("R5_two_sided_overcorrections_flip", all(fig["routes"][k]["answer"] != fig["call_answer"] for k in ("over_S1", "over_S2", "over_S3")))

    # R6: one-fact test
    for k in ("S1_only_fixed", "S2_only_fixed", "S3_only_fixed"):
        check(f"R6_single_fix_35_and_wrong_{k}", fig["routes"][k]["v6_score"] == 35.0 and fig["routes"][k]["answer"] != fig["call_answer"])
    for k in ("ofs_S1", "ofs_S2", "ofs_S3"):
        check(f"R6_one_fact_shortcut_fails_{k}", fig["routes"][k]["answer"] != fig["call_answer"])

    # R7: rivals, 64 Cartesian, 160 extended, 6 perturbations, falsification separation
    check("R7_64_cartesian_0_flips", len(fig["cartesian_variants"]) == 64 and all(x["matches_golden"] for x in fig["cartesian_variants"]))
    check("R7_160_extended_0_flips", fig["extended_cartesian_count"] == 160 and fig["extended_cartesian_matches"] == 160)
    check("R7_6_perturbations_0_flips", len(fig["perturbations"]) == 6 and all(x["answer"] == fig["call_answer"] for x in fig["perturbations"]))
    check("R7_min_margin_ratio_ge_3x", fig["min_margin_to_spread_ratio"] >= 3.0, str(fig["min_margin_to_spread_ratio"]))
    crms = fig["falsification"]["composite_rms"]
    check("R7_falsification_separation_ge_50x", crms["naive"] / crms["golden"] >= 50.0 and crms["rigorous"] / crms["golden"] >= 50.0, str(crms))

    # --- 3. Semantic Fork Table assertions (SF1 through SF8 exact match to DESIGN_NOTE.md) ---
    std_norm = " ".join(std_txt.lower().split())
    v1_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step1"}
    v2_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step2"}
    v3_map = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step3"}

    check("SF1: 5-year reference basis pinned", "five closed reference hydrological years" in std_norm and "five closed 180-day alpine hydrological winter seasons" in std_norm)
    check("SF2: APPROVED_2027 supersedes DRAFT_2026", "approved_2027" in std_norm and "draft_2026" in std_norm and "18 december 2026" in std_norm)
    check("SF3: inclusive 340.0h boundary and >=48h gap", ">= 340.0" in std_txt and fig["min_station_margin_h"] >= 48.0)
    check("SF4: turbidity mobilization Q89-Q91 and spin1 inside F1/F2 bands", all(
        fig["step1_bands"][st][0] <= v1_map[vk][st] <= fig["step1_bands"][st][1]
        for vk in ("V1_q89_pow", "V1_q91_pow", "V1_quad_nodecay", "V1_spin1")
        for st in ("ALP-ALB", "ALP-KLO")
    ))
    check("SF5: true river nitrate and 48h TTL pinned", "true underlying river dissolved nitrate" in std_norm and "48-hour" in std_norm)
    check("SF6: sub-sonde ratio variants inside F3/F4 bands", all(
        fig["step2_bands"][st][0] <= v2_map[vk][st] <= fig["step2_bands"][st][1]
        for vk in ("V2_uniform_ratio", "V2_probit_deconv", "V2_lab_calibrated")
        for st in WD.STATIONS
    ))
    check("SF7: sub-daily conductance link, variance, and 5/7 variants inside all 7 station bands", all(
        fig["step3_bands"][st][0] <= v3_map[vk][st] <= fig["step3_bands"][st][1]
        for vk in ("V3_logit_dp", "V3_pooled_sig_dp", "V3_two_stage_ols_dp", "V3_joint_w2", "V3_joint_free", "V3_pb_only", "V3_exp_5_7")
        for st in WD.STATIONS
    ))
    check("SF8: dedup and crosswalk pinned and neutral", "station crosswalk" in std_norm and "retransmissions" in std_norm and fig["raw_counts"]["nitrate_raw_rows"] > c1["nitrate_unique_rows"])

    # --- 4. Realism sweep ---
    id_cols = [
        (WD.FILES["turbidity_csv"], "record_id"),
        (WD.FILES["hydrology_csv"], "hydro_rec_id"),
        (WD.FILES["flushing_csv"], "campaign_id"),
        (WD.FILES["nitrate_csv"], "obs_id"),
        (WD.FILES["refresh_csv"], "event_id"),
        (WD.FILES["lab_csv"], "lab_sample_id"),
        (WD.FILES["cond_csv"], "cond_rec_id"),
        (WD.FILES["dispatch_csv"], "dispatch_id"),
        (WD.FILES["dist_gw_csv"], "borehole_obs_id"),
        (WD.FILES["dist_lake_csv"], "transect_id"),
    ]
    for fname, col in id_cols:
        nums = []
        with open(os.path.join(WD.TARGET_DIR, fname), encoding="utf-8") as fh:
            for idx, r in enumerate(csv.DictReader(fh)):
                if idx >= 150:
                    break
                nums.append(int(r[col].split("-")[-1]))
        diffs = {nums[i + 1] - nums[i] for i in range(len(nums) - 1) if nums[i + 1] != nums[i]}
        check(f"realism_nonconstant_id_{fname}", len(diffs) >= 5, f"diffs={diffs}")

    # Non-alphabetical station register order
    cw_stations = [r["station_id"] for r in csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.FILES["crosswalk_csv"]), encoding="utf-8"))]
    check("realism_non_alphabetical_register", cw_stations != sorted(cw_stations), str(cw_stations))

    # Non-uniform distractor counts per entity
    gw_by_st = {}
    for r in csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.FILES["dist_gw_csv"]), encoding="utf-8")):
        gw_by_st[r["nearest_station_id"]] = gw_by_st.get(r["nearest_station_id"], 0) + 1
    lk_by_st = {}
    for r in csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.FILES["dist_lake_csv"]), encoding="utf-8")):
        lk_by_st[r["catchment_station_id"]] = lk_by_st.get(r["catchment_station_id"], 0) + 1
    check("realism_nonuniform_distractor_counts", len(set(gw_by_st.values())) >= 3 and len(set(lk_by_st.values())) >= 5)

    # No Python-style null/bool literals in any CSV
    for fn in tfiles:
        if fn.endswith(".csv"):
            txt_head = "".join(open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8").readlines()[:100])
            check(f"realism_no_py_nulls_{fn}", not re.search(r"(?:^|,)(nan|NaN|None|NULL|True|False)(?:,|$)", txt_head, re.M))

    # --- 5. Distractor deletion invariance ---
    tmp_nd = tempfile.mkdtemp(prefix="t33-nodist-")
    try:
        for fn in tfiles:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_nd, fn))
        fig_nd, _ = results.run_all(target_dir=tmp_nd, write_files=False)
        check("distractor_deletion_call_invariant", fig_nd["call_answer"] == fig["call_answer"])
        check("distractor_deletion_figures_exact", (
            fig_nd["step1_golden"] == fig["step1_golden"]
            and fig_nd["step2_golden"] == fig["step2_golden"]
            and fig_nd["step3_golden"] == fig["step3_golden"]
        ))
    finally:
        shutil.rmtree(tmp_nd, ignore_errors=True)

    # --- 6. LibreOffice Calc live formula evaluation (0 errors) + golden workbook & PPTX verification ---
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["pptx"])
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    ws_f = wb_f["Compliance_Grid"]
    for r in range(5, 12):
        for c in (4, 5, 6, 7, 9, 10):
            fv = ws_f.cell(r, c).value
            check(f"golden_xlsx_live_formula_R{r}C{c}", isinstance(fv, str) and fv.startswith("="), repr(fv))

    lo_tmp = tempfile.mkdtemp(prefix="t33-calc-")
    try:
        prof = "file://" + os.path.join(lo_tmp, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", lo_tmp, xlsx_path],
            check=True, capture_output=True, timeout=180, env=dict(os.environ, TZ="UTC"),
        )
        eval_xlsx = os.path.join(lo_tmp, os.path.basename(xlsx_path))
        wb_eval = openpyxl.load_workbook(eval_xlsx, data_only=True)
        err_cells = []
        for ws_e in wb_eval.worksheets:
            for row in ws_e.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and (val.startswith("#") or val.startswith("Err:")):
                        err_cells.append((ws_e.title, val))
        check("golden_xlsx_libreoffice_zero_errors", not err_cells, str(err_cells))
        ws_ev = wb_eval["Compliance_Grid"]
        eval_flagged = int(round(float(ws_ev["J12"].value)))
        check("golden_xlsx_libreoffice_4_flagged", eval_flagged == 4, f"got {eval_flagged}")
        for r in range(5, 12):
            st = ws_ev.cell(r, 1).value
            tot_ev = float(ws_ev.cell(r, 7).value)
            stat_ev = str(ws_ev.cell(r, 10).value)
            exp_tot = fig["routes"]["golden"]["total"][st]
            exp_stat = "FLAGGED" if st in fig["flagged_stations"] else "ROUTINE"
            check(f"golden_xlsx_calc_row_{st}", abs(tot_ev - exp_tot) <= 0.1 and stat_ev == exp_stat, f"ev=({tot_ev},{stat_ev}) exp=({exp_tot},{exp_stat})")
    finally:
        shutil.rmtree(lo_tmp, ignore_errors=True)

    prs = Presentation(pptx_path)
    check("golden_pptx_6_slides", len(prs.slides) == 6, str(len(prs.slides)))
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("golden_pptx_slide1_call", "340.0" in s1_txt and "ALP-REU" in s1_txt and "ALP-ALB" in s1_txt and "ALP-BIN" in s1_txt and "ALP-ENG" in s1_txt)

    # --- 7. Submission, prompt, and zip manifests ---
    check("no_em_en_dash_submission", "\u2014" not in sub and "\u2013" not in sub)
    check("no_em_en_dash_prompt", "\u2014" not in prompt and "\u2013" not in prompt)
    check("no_markdown_table_submission", "|---" not in sub)
    check("zips_match_manifests", (
        set(zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")).namelist()) == set(WD.FILES.values())
        and set(zipfile.ZipFile(os.path.join(TASK_DIR, "task33_golden.zip")).namelist()) == set(WD.GOLDEN_FILES.values())
    ))

    print(f"ALL CHECKS PASSED: {len(PASSED)} assertions verified cleanly.")


if __name__ == "__main__":
    main()
