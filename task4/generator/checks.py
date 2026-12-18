#!/usr/bin/env python3
"""Stage 3 verification suite for task4 v21 (Alouette Geospatial AI Inc.).

Asserts 50+ deterministic, realism, anti-leak, bar-block (R1..R7), semantic-fork (SF1..SF12),
pinning-list, distractor-deletion, row-permutation, and deliverable-consistency checks.
"""
import datetime as dt
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from pptx import Presentation

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import core  # noqa: E402

FORBIDDEN_TARGET_TERMS = [
    "coincidental collision", "occupancy probability", "berkson", "collider",
    "mediator", "post-treatment bias", "optical cirrus", "kruskal", "dawid-skene",
    "synthetic", "simulated", "seed=", "random_state", "ground truth", "planted",
    "decoy", "trap", "rubric", "example.com", "golden",
]


def run_checks():
    tdir = TASK_DIR / "target"
    gdir = TASK_DIR / "golden"
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((HERE / "effort.json").read_text(encoding="utf-8"))
    meta = json.loads((TASK_DIR / "metadata.json").read_text(encoding="utf-8"))
    sub_txt = (TASK_DIR / "submission.md").read_text(encoding="utf-8")
    charter_txt = (tdir / "alouette_fy27_release_charter.txt").read_text(encoding="utf-8")
    html_txt = (tdir / "pipeline_stage_audit_2026.html").read_text(encoding="utf-8")

    passed = 0
    failed = []

    def check(label, cond, detail=""):
        nonlocal passed
        if cond:
            passed += 1
        else:
            failed.append(f"FAIL {label}: {detail}")

    # -------------------------------------------------------------------------
    # Input gates & file inventory (14 usable files, 3 categories, 8 formats)
    # -------------------------------------------------------------------------
    target_files = sorted(f.name for f in tdir.iterdir() if f.is_file())
    check("IG1_file_count", len(target_files) == 14, f"got {len(target_files)}: {target_files}")
    exts = {Path(f).suffix.lower().lstrip(".") for f in target_files}
    check("IG2_format_diversity", len(exts) >= 8 and {"csv", "tsv", "parquet", "json", "jsonl", "xml", "html", "txt"}.issubset(exts), f"exts={exts}")
    check("IG3_no_pdf_sqlite_xlsx_in_target", not any(e in exts for e in ("pdf", "sqlite", "db", "xlsx")), f"exts={exts}")
    check("IG4_two_large_messy_csvs", figs["panel_stats"]["raw_swath_rows"] >= 20000 and figs["panel_stats"]["raw_shadow_rows"] >= 20000, str(figs["panel_stats"]))
    check("IG5_metadata_files_match", sorted(f["name"] for f in meta["files"]) == target_files, "metadata.json mismatch")
    check("IG6_two_unlabelled_distractors", len(meta["distractor_files"]) == 2 and all((tdir / fn).is_file() for fn in meta["distractor_files"]))
    check("IG7_no_dictionary_or_readme", not any(any(w in f.lower() for w in ("readme", "dictionary", "manifest", "schema", "known_issues")) for f in target_files))

    # Positive-control absence checks (H15 / dataset-generation §11)
    check("PC1_charter_positive_control", "ALOUETTE-REL-2027-01" in charter_txt and "5.40%" in charter_txt and "1.28155" in charter_txt)
    check("PC2_html_positive_control", "ENG-OPS-2026-114" in html_txt and "Raw Level-1B Acquisition" in html_txt and "Post-Preprocessing QA Telemetry Writeback" in html_txt)
    text_blob = "\n".join(
        (tdir / fn).read_text(encoding="utf-8", errors="ignore")
        for fn in target_files
        if not fn.endswith(".parquet")
    ).lower()
    for term in FORBIDDEN_TARGET_TERMS:
        check(f"NOLEAK_{term.replace(' ', '_')}", term not in text_blob, f"found forbidden '{term}' in target/")

    # Zero em-dashes in submission, prompt, charter, html
    prompt_txt = (TASK_DIR / "prompt.txt").read_text(encoding="utf-8")
    check("NO_EMDASH", all("\u2014" not in s for s in (sub_txt, prompt_txt, charter_txt, html_txt)))
    check("PROMPT_PURE_ASCII", all(ord(ch) < 128 for ch in prompt_txt) and "&" not in prompt_txt)

    # -------------------------------------------------------------------------
    # Semantic forks SF1..SF12 asserted explicitly (standalone SFn tokens)
    # -------------------------------------------------------------------------
    ps = figs["panel_stats"]
    check("SF1: swath dedup and abort", ps["superseded_swath_rows"] == 1142 and ps["aborted_swath_rows"] == 940 and "ABORTED_CLOUD" in charter_txt)
    check("SF2: municipal amalgamations", ps["amalgamation_count"] == 14 and ps["cadastral_amalgamated_rows"] > 0 and ps["swath_amalgamated_rows"] > 0)
    check("SF3: unseen parcel scope", "newly contracted FY2027 client parcels" in charter_txt and figs["step1"]["Prairie_e_base"] > figs["verticals"][0]["e_base_raw"] * 1.5)
    check("SF4: step1 variants converge", all(v["call"] == figs["call"] for v in figs["sensitivity"]["coupled_variants"]))
    check("SF5: prefusion vs postfusion timing", ps["min_stage_lag_min"] >= 14.0 and ps["max_stage_lag_min"] <= 49.0 and figs["diagnostics"]["s2_laurentian_berkson_corr"] < -0.35)
    check("SF6: step2 iv matches aipw", abs(figs["diagnostics"]["s2_laurentian_iv_rho"] - figs["step2"]["Laurentian_rho"]) < 0.04)
    check("SF7: unscheduled l1b excluded", ps["calibration_l1b_rows"] == 2437 and ps["active_shadow_scenes"] == 47110)
    check("SF8: kruskal rejects ds", figs["diagnostics"]["s3_boreal_g2_ds"] > 500.0 and figs["diagnostics"]["s3_boreal_g2_kruskal"] < 35.0)
    check("SF9: step3 variants converge", figs["sensitivity"]["full_sample_match"] == figs["sensitivity"]["full_sample_total"] and figs["sensitivity"]["full_sample_total"] == 648)
    check("SF10: lognormal and linear agree", all(v["call"] == figs["call"] for v in figs["sensitivity"]["coupled_variants"] if v["bound_type"] == "linear_delta"))
    check("SF11: ceiling margins nonknife", min(abs(r["ceiling_headroom_pp"]) for r in figs["verticals"]) >= 0.45)
    check("SF12: distractors excluded", "sole qualification basis" in charter_txt)

    # -------------------------------------------------------------------------
    # Pinning list & Bar block R1..R7
    # -------------------------------------------------------------------------
    for v, ceil in core.SLA_CEILINGS.items():
        check(f"PIN_ceiling_{v}", f"{ceil:.2f}%" in charter_txt)
    check("PIN_scale_targets", "1.8 billion" in charter_txt and "16.0 billion" in charter_txt and "12.0 billion" in charter_txt and "96.0 billion" in charter_txt)
    check("PIN_as_of_date", "2026-12-08" in charter_txt)

    # R1 raw material (no answer column in any shipped file)
    sw_cols = set(pd.read_csv(tdir / "v4_swath_ingest_ledger_2024_2026.csv", nrows=5).columns)
    sh_cols = set(pd.read_csv(tdir / "specfuse_shadow_telemetry_2025_2026.csv", nrows=5).columns)
    check("R1_raw_material", "e_base" not in sw_cols and "rho_pipe" not in sh_cols and "is_correct" not in sw_cols and "is_correct" not in sh_cols)

    # R2 neutral mess (clean data still yields identical golden & hurried failures)
    check("R2_mess_present_and_resolved", ps["drifted_mgrs_rows"] > 1000 and ps["superseded_shadow_rows"] == 1412 and ps["cadastral_strata"] == 2304)

    # R3 hurried figures strictly outside every graded band
    b1p, b1b, b1c = figs["step1"]["Prairie_band"], figs["step1"]["Boreal_band"], figs["step1"]["Coastal_band"]
    verts = {r["vertical"]: r for r in figs["verticals"]}
    check("R3_s1_hurried_outside", verts["Prairie-Wheat"]["e_base_raw"] < b1p[0] and verts["Boreal-Timber"]["e_base_raw"] < b1b[0] and verts["Coastal-Delta"]["e_base_raw"] < b1c[0])
    b2l, b2c, b2b = figs["step2"]["Laurentian_band"], figs["step2"]["Coastal_band"], figs["step2"]["Boreal_band"]
    check("R3_s2_hurried_outside", verts["Laurentian-Flood"]["rho_pipe_ks_aipw"] > b2l[1] and verts["Coastal-Delta"]["rho_pipe_ks_aipw"] > b2c[1] and verts["Boreal-Timber"]["rho_pipe_ks_aipw"] > b2b[1])
    b3p, b3b4, b3p4 = figs["step3"]["Boreal_phi_band"], figs["step3"]["Boreal_v4_band"], figs["step3"]["Prairie_v4_band"]
    check("R3_s3_hurried_outside", verts["Boreal-Timber"]["phi_scale_direct_obs"] < b3p[0] and verts["Boreal-Timber"]["v4_ds_error"] < b3b4[0] and verts["Prairie-Wheat"]["v4_ds_error"] < b3p4[0])

    # R4 no plant & cross-table coupling
    check("R4_no_plant_coupled_universe", figs["panel_stats"]["r_swath_shadow_20m"] > 0.70)

    # R5 hidden factors present across all 4 verticals (not just deciding units)
    check("R5_factors_across_all_verticals", all(r["e_base"] > r["e_base_raw"] * 1.15 for r in figs["verticals"]) and all(r["berkson_corr"] < -0.35 for r in figs["verticals"]))

    # R6 one-fact shortcuts miss call and miss graded bands
    check("R6_one_fact_S1_fails", figs["routes"]["one_fact_S1"]["call"] != figs["call"] and verts["Prairie-Wheat"]["e_base_marginal_reweight"] > b1p[1])
    check("R6_one_fact_S2_fails", figs["routes"]["one_fact_S2"]["call"] != figs["call"] and verts["Laurentian-Flood"]["rho_pipe_drop_snr_only"] > b2l[1])
    check("R6_one_fact_S3_fails", figs["routes"]["one_fact_S3"]["call"] != figs["call"] and verts["Boreal-Timber"]["phi_scale_dawid_skene"] < b3p[0])

    # R7 rivals & perturbations all hold golden call
    check("R7_perturbations_hold", all(p["answer"] == figs["call"] for p in figs["perturbations"]))
    check("R7_all_shortcuts_wrong", all(figs["routes"][k]["call"] != figs["call"] for k in ("reflex", "rigorous", "direct", "generous", "hedge", "cutoff", "drop_S1", "drop_S2", "drop_S3", "over_S1", "over_S2", "over_S3")))

    # -------------------------------------------------------------------------
    # Realism sweep: dates <= as-of, weekday-only XML, non-constant IDs, distractor GPU coupling
    # -------------------------------------------------------------------------
    sw_all = pd.read_csv(tdir / "v4_swath_ingest_ledger_2024_2026.csv")
    check("REAL1_swath_dates_le_asof", sw_all["pass_date"].max() <= "2026-11-30" and sw_all["ingest_timestamp"].max()[:10] <= core.AS_OF_DATE)
    check("REAL7_swath_ingest_after_pass", bool((sw_all["ingest_timestamp"].str[:10] >= sw_all["pass_date"]).all()))
    check("REAL8_aborted_cloud_optical_only", bool(set(sw_all.loc[sw_all["ingest_status"] == "ABORTED_CLOUD", "sensor_id"]).issubset({"Sentinel-2A", "Sentinel-2B", "Landsat-8", "Landsat-9"})))
    sh_all = pd.read_csv(tdir / "specfuse_shadow_telemetry_2025_2026.csv")
    check("REAL2_shadow_dates_le_asof", sh_all["telemetry_write_utc"].max()[:10] <= core.AS_OF_DATE and sh_all["pull_timestamp"].max()[:10] <= core.AS_OF_DATE)
    check("REAL9_shadow_pull_after_write", bool((sh_all["pull_timestamp"] > sh_all["telemetry_write_utc"]).all()))
    reg_dates = [json.loads(ln)["completed_date"] for ln in (tdir / "model_compute_registry_2024_2026.jsonl").read_text().splitlines() if ln.strip()]
    check("REAL3_registry_dates_le_asof", max(reg_dates) <= "2026-11-30")
    xml_root = ET.parse(tdir / "ground_station_antenna_maintenance_2025_2026.xml").getroot()
    xml_dates = [el.text for el in xml_root.findall(".//ServiceDate")]
    check("REAL4_xml_weekday_only_and_le_asof", len(xml_dates) == 87 and max(xml_dates) <= "2026-11-30" and all(dt.date.fromisoformat(d).weekday() < 5 for d in xml_dates))
    # Non-constant ID steps (H37)
    sw_nums = [int(x.split("-")[1]) for x in sw_all["ingest_id"].head(500)]
    check("REAL5_nonconstant_id_steps", len(set(np.diff(sw_nums))) > 15)
    # Distractor PUE table coupled to cluster scale
    pue_df = pd.read_csv(tdir / "cluster_power_pue_2025_2026.csv")
    check("REAL6_distractor_pue_scale", len(pue_df) == 51 and pue_df["hydro_quebec_pue"].min() >= 1.07 and pue_df["hydro_quebec_pue"].max() <= 1.29)

    # -------------------------------------------------------------------------
    # Golden deliverables parity (workbook formulas + PPTX text + ZIP members)
    # -------------------------------------------------------------------------
    wb = openpyxl.load_workbook(gdir / "alouette_fy2027_scaling_forecast.xlsx", data_only=False)
    check("GOLD1_xlsx_tabs_authentic", wb.sheetnames == ["Deployment Decision", "Parcel Linkage", "SpecFuse Attribution", "Scaling Ladder", "Sensitivity"], str(wb.sheetnames))
    ws1 = wb["Deployment Decision"]
    check("GOLD2_xlsx_live_formulas", all(str(ws1.cell(r, 9).value).startswith("=100*") and str(ws1.cell(r, 11).value).startswith("=I") and str(ws1.cell(r, 13).value).startswith("=IF(") for r in range(5, 9)))
    prs = Presentation(str(gdir / "alouette_fy2027_deployment_brief.pptx"))
    check("GOLD3_pptx_slide_count", len(prs.slides) == 6, f"got {len(prs.slides)}")
    sl1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("GOLD4_pptx_opens_on_call", "DEPLOY GeoFormer-v5 for Laurentian-Flood and Coastal-Delta" in sl1_txt and "HOLD Prairie-Wheat and Boreal-Timber" in sl1_txt)
    with zipfile.ZipFile(TASK_DIR / "golden.zip") as zf:
        check("GOLD5_golden_zip_exact_members", sorted(zf.namelist()) == ["alouette_fy2027_deployment_brief.pptx", "alouette_fy2027_scaling_forecast.xlsx"])
    with zipfile.ZipFile(TASK_DIR / "target.zip") as zf:
        check("GOLD6_target_zip_exact_members", sorted(zf.namelist()) == target_files)

    # Effort file sanity
    check("EFF1_effort_results_count", len(eff["results"]) == 5 and len(eff["steps"]) == 3)

    if failed:
        for line in failed:
            print(line)
        print(f"checks.py FAILED: {passed} PASS, {len(failed)} FAIL")
        return 1
    print(f"checks.py PASS: {passed}/{passed} assertions passed (0 FAIL)")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
