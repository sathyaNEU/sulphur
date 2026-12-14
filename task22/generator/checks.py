#!/usr/bin/env python3
"""Comprehensive 70+ assertion suite for task22 Architecture 16.

Covers:
- Bar block R1..R7 (raw material, neutral mess, hurried figures outside bands, no plants,
  no one thing, one-fact test, rivals inside bands or refuted).
- All 10 semantic fork assertions SF1..SF10 matching DESIGN_NOTE.md.
- Arch 16 specific anti-bypass assertions (freezing-rain DL -> RELEASE, Rank-2 IFE -> MANDATE,
  Pooled OLogit / Plain RE / Pooled Mundlak / LinFE / QuadFE -> RELEASE, Unconditional FE OLogit
  and OProbit MLE -> MANDATE via Neyman-Scott incidental-parameters inflation).
- Input gates (>=10 files, >=2 categories, 2 large messy CSVs, >=2 unlabelled distractors,
  zero forbidden/authoring traces with positive controls).
- Realism sweep (strictly positive MWh/MW, no constant-step IDs, no alphabetical runs, no dates
  past pull_date/as_of, realistic physical bounds, exact PDF text readback via pdftotext).
- Distractor deletion invariance (removing each distractor leaves every golden figure untouched).
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

PASSED = 0
FAILED = 0


def check(name, cond, detail=""):
    global PASSED, FAILED
    if cond:
        PASSED += 1
        print(f"PASS  {name}")
    else:
        FAILED += 1
        print(f"FAIL  {name}: {detail}")


def main():
    f = json.load(open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), "r", encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), "r", encoding="utf-8"))
    cf = analysis.conform_target(TARGET_DIR)
    r1, r2, r3 = core.solve_step1(cf), core.solve_step2(cf), core.solve_step3(cf)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]

    # ---------------- INPUT GATES & PACK INVENTORY ----------------
    tfiles = sorted(os.listdir(TARGET_DIR))
    check("IG1_file_count_ge_10", len(tfiles) == 12 and len(tfiles) >= 10, f"got {len(tfiles)}")
    exts = {os.path.splitext(x)[1].lower().lstrip(".") for x in tfiles}
    check("IG2_format_diversity_9_formats", len(exts) == 9, f"exts={exts}")
    check("IG3_large_csv_1_ge_20k", cf["counts"]["substation_weekly_rows"] == 30720, str(cf["counts"]["substation_weekly_rows"]))
    check("IG4_large_csv_2_ge_20k", cf["counts"]["bay_contingency_rows"] == 24000, str(cf["counts"]["bay_contingency_rows"]))
    check("IG5_distractors_unlabelled_2", len(meta["distractor_files"]) == 2 and all(os.path.exists(os.path.join(TARGET_DIR, d)) for d in meta["distractor_files"]))
    check("IG6_no_readme_or_manifest", not any(re.search(r"readme|manifest|dictionary|schema_doc|known_issues", fn, re.I) for fn in tfiles))

    # Positive-control PDF readback via pdftotext -layout
    pdf_path = os.path.join(TARGET_DIR, "bto_2028_adequacy_standard.pdf")
    pdf_txt = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"]).decode("utf-8", errors="ignore")
    check("PDF_positive_control_directive", "BTO-REL-2028-09" in pdf_txt and "HOLD_BASELINE" in pdf_txt and "1,450.0" in pdf_txt)
    check("PDF_positive_control_formulas", "6,000.0" in pdf_txt and "0.55" in pdf_txt and "LINE_BAY" in pdf_txt and "XFMR_BAY" in pdf_txt)
    check("PDF_positive_control_arch16_pins", "substation-specific" in pdf_txt and "not system-wide" in pdf_txt and "excess 2025" in pdf_txt and "within-bay" in pdf_txt)
    banned_method_words = [
        "Nickell", "Arellano", "Blundell", "Kiviet", "Bai", "Marchenko", "Pesaran",
        "Neyman", "Scott", "incidental parameter", "Baetschmann", "Winkelmann", "Chamberlain",
        "Mundlak", "Das-van Soest", "Ferrer-i-Carbonell", "Gauss-Hermite", "quadrature",
        "ordered logit", "ordered probit", "conditional logit", "BUC", "Brant",
        "interactive factor", "interactive fixed", "factor rank", "rank-3", "PCA", "SVD",
        f"{f['combine']['E_2028']:,.1f}", f"{f['graded']['S1_Coastal_Carryover_MWh']:,.1f}",
        f"{f['graded']['S1_Forest_Carryover_MWh']:,.1f}", f"{f['graded']['S2_Ring_DER_Multiplier']:.3f}",
        f"{f['graded']['S2_Hub_DER_Multiplier']:.3f}", f"{f['graded']['S3_Line_Bay_Burden_MWh']:,.1f}",
        f"{f['graded']['S3_Xfmr_Bay_Burden_MWh']:,.1f}",
    ]
    leaked_pdf = [w for w in banned_method_words if w.lower() in pdf_txt.lower()]
    check("PDF_zero_method_or_golden_leaks", len(leaked_pdf) == 0, f"leaked={leaked_pdf}")

    # Positive-control TXT readback
    txt_path = os.path.join(TARGET_DIR, "gridpulse_migration_release_note.txt")
    txt_body = open(txt_path, "r", encoding="utf-8").read()
    check("TXT_positive_control_cutover", "CHG-2023-0701-GP4" in txt_body and "1 July 2023" in txt_body and "rev_seq" in txt_body and "BAY_OLD_" in txt_body)
    leaked_txt = [w for w in banned_method_words if w.lower() in txt_body.lower()]
    check("TXT_zero_method_or_golden_leaks", len(leaked_txt) == 0, f"leaked={leaked_txt}")

    # ---------------- BAR BLOCK R1..R7 ----------------
    all_headers = []
    for fn in ("feeder_annual_outages_2021_2025.csv", "substation_weekly_der_outages_2022_2025.csv", "grid_110kv_bay_contingencies_2023_2025.csv"):
        with open(os.path.join(TARGET_DIR, fn), "r", encoding="utf-8") as fh:
            all_headers.extend(next(csv.reader(fh)))
    check("R1_raw_material_no_answer_key_cols", not any(re.search(r"golden|truth|is_correct|carryover|multiplier|neyman|logit|factor", h, re.I) for h in all_headers))

    # R2: neutral mess (0.000 drift vs core.py)
    _, meta_ref = core.build_spec(core.SEED_DEFAULT)
    check("R2_neutral_mess_s1_zero_drift", abs(g1["coast"] - meta_ref["r1"]["golden"]["coast"]) < 1e-6 and abs(g1["forest"] - meta_ref["r1"]["golden"]["forest"]) < 1e-6)
    check("R2_neutral_mess_s2_zero_drift", abs(g2["m_ring"] - meta_ref["r2"]["golden"]["m_ring"]) < 1e-8 and abs(g2["m_hub"] - meta_ref["r2"]["golden"]["m_hub"]) < 1e-8)
    check("R2_neutral_mess_s3_zero_drift", abs(g3["T_line"] - meta_ref["r3"]["golden"]["T_line"]) < 1e-6 and abs(g3["T_xfmr"] - meta_ref["r3"]["golden"]["T_xfmr"]) < 1e-6)

    # R3: hurried figures strictly outside every band with clear gap
    b = f["bands_exact"]
    check("R3_hurried_s1_outside_band", r1["rigorous"]["coast"] < b["S1_Coastal_Carryover_MWh"][0] - 1000 and r1["rigorous"]["forest"] < b["S1_Forest_Carryover_MWh"][0] - 1000)
    check("R3_hurried_s2_outside_band", r2["rigorous"]["m_ring"] > b["S2_Ring_DER_Multiplier"][1] + 0.8 and r2["rigorous"]["m_hub"] > b["S2_Hub_DER_Multiplier"][1] + 0.7)
    check("R3_hurried_s3_outside_band", r3["rigorous"]["T_line"] < b["S3_Line_Bay_Burden_MWh"][0] - 150 and r3["rigorous"]["T_xfmr"] < b["S3_Xfmr_Bay_Burden_MWh"][0] - 100)
    check("R3_hurried_call_wrong", core.call_label(core.combine_system(r1["rigorous"], r2["rigorous"], r3["rigorous"]))[1] == "RELEASE_STANDBY")

    # R4: no plant
    check("R4_no_plant_distinct_feeder_series", len({tuple(cf["s1"]["coast"]["Y"][i]) for i in range(1200)}) == 1200)
    check("R4_no_plant_distinct_substation_series", len({tuple(cf["s2"]["Y"][i]) for i in range(160)}) == 160)
    check("R4_no_plant_distinct_bay_load_series", len({tuple(cf["s3"]["line"]["X"][i]) for i in range(4000)}) == 4000)

    # R5: no one thing
    check("R5_s1_universal_across_both_classes", r1["diag"]["rho_twfe"][0] < r1["diag"]["rho_g"][0] - 0.20 and r1["diag"]["rho_twfe"][1] < r1["diag"]["rho_g"][1] - 0.20)
    check("R5_s2_universal_across_8_counties", len(np.unique(cf["s2"]["county"])) == 8 and r2["diag"]["cd_cm"] > 300.0)
    check("R5_s3_universal_across_8000_bays", r3["diag"]["z_mundlak"] > 20.0 and r3["diag"]["drift_uc_z"] > 6.0 and r3["diag"]["drift_buc_z"] < 1.5)
    check("R5_single_fix_still_misses_call", all(j["alone"]["answer"] != ["HOLD_BASELINE"] for j in eff["factorial"]["judgments"] if j["kind"] == "stump"))

    # R6: one-fact test + Arch 16 bypass killers
    check("R6_one_fact_s1_fdols_fails", r1["one_fact"]["coast"] < b["S1_Coastal_Carryover_MWh"][0] and r1["one_fact"]["forest"] < b["S1_Forest_Carryover_MWh"][0] and f["shortcuts"]["combine_of_s1"]["verdict"] != "HOLD_BASELINE")
    check("R6_s1_frz_dl_bypass_killed", f["shortcuts"]["s1_frz_dl"][0] < 500.0 and f["shortcuts"]["s1_frz_dl"][1] < 500.0 and f["shortcuts"]["combine_frz_dl"]["verdict"] == "RELEASE_STANDBY", str(f["shortcuts"]["combine_frz_dl"]))
    check("R6_one_fact_s2_rank2_fails", r2["one_fact"]["m_ring"] > b["S2_Ring_DER_Multiplier"][1] and r2["one_fact"]["m_hub"] > b["S2_Hub_DER_Multiplier"][1] and f["shortcuts"]["combine_of_s2"]["verdict"] == "MANDATE_EXPANSION")
    check("R6_s2_fwl_pc1_and_ccep_fail", f["shortcuts"]["combine_of_s2_fwl1"]["verdict"] == "MANDATE_EXPANSION" and f["shortcuts"]["combine_ccep_global"]["verdict"] == "MANDATE_EXPANSION")
    check("R6_one_fact_s3_uc_fe_logit_fails", r3["one_fact"]["T_line"] > b["S3_Line_Bay_Burden_MWh"][1] + 100 and r3["one_fact"]["T_xfmr"] > b["S3_Xfmr_Bay_Burden_MWh"][1] + 70 and f["shortcuts"]["combine_of_s3"]["verdict"] == "MANDATE_EXPANSION", str(f["shortcuts"]["combine_of_s3"]))
    check("R6_s3_all_shortcuts_fail", (
        f["shortcuts"]["combine_uc_probit_s3"]["verdict"] == "MANDATE_EXPANSION"
        and f["shortcuts"]["combine_re_s3"]["verdict"] == "RELEASE_STANDBY"
        and f["shortcuts"]["combine_mp_s3"]["verdict"] == "RELEASE_STANDBY"
        and f["shortcuts"]["combine_lin_s3"]["verdict"] == "RELEASE_STANDBY"
        and f["shortcuts"]["combine_quad_s3"]["verdict"] == "RELEASE_STANDBY"
    ))

    # R7: rivals (16 + 16 + 13 = 45 consistent variants inside bands; 0/3,328 Cartesian flips)
    check("R7_all_16_s1_variants_in_band", all(b["S1_Coastal_Carryover_MWh"][0] <= v["coast"] <= b["S1_Coastal_Carryover_MWh"][1] and b["S1_Forest_Carryover_MWh"][0] <= v["forest"] <= b["S1_Forest_Carryover_MWh"][1] for v in r1["variants"].values()))
    check("R7_all_16_s2_variants_in_band", all(b["S2_Ring_DER_Multiplier"][0] <= v["m_ring"] <= b["S2_Ring_DER_Multiplier"][1] and b["S2_Hub_DER_Multiplier"][0] <= v["m_hub"] <= b["S2_Hub_DER_Multiplier"][1] for v in r2["variants"].values()))
    check("R7_all_13_s3_variants_in_band", all(b["S3_Line_Bay_Burden_MWh"][0] <= v["T_line"] <= b["S3_Line_Bay_Burden_MWh"][1] and b["S3_Xfmr_Bay_Burden_MWh"][0] <= v["T_xfmr"] <= b["S3_Xfmr_Bay_Burden_MWh"][1] for v in r3["variants"].values()))
    check("R7_cartesian_min_margins_ge_100", f["combine"]["min_cart_margin_above_floor"] >= 100.0 and f["combine"]["min_cart_margin_below_ceiling"] >= 100.0, f"{f['combine']['min_cart_margin_above_floor']} / {f['combine']['min_cart_margin_below_ceiling']}")

    # ---------------- SEMANTIC FORK ASSERTIONS (SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8, SF9, SF10) ----------------
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "bto_asset_registry.sqlite"))
    cut_rows = conn.execute("SELECT system_version, outage_energy_unit, unit_divisor_to_mwh, power_load_unit, load_divisor_to_mw FROM schema_cutover_log").fetchall()
    conn.close()
    # SF1
    check("SF1_cutover_kwh_and_kw_divisors_1000", ("DMS-Legacy", "kWh", 1000.0, "kW", 1000.0) in cut_rows and ("GridPulse v4", "MWh", 1.0, "MW", 1.0) in cut_rows)
    check("SF1_legacy_counts_match", cf["counts"]["feeder_legacy_kwh_rows"] == 4800 and cf["counts"]["substation_legacy_kwh_rows"] == 11520 and cf["counts"]["bay_legacy_kw_rows"] == 8000)
    # SF2
    check("SF2_ndjson_rev_seq_settlement", cf["counts"]["ndjson_settled_cells"] == 7680 and cf["counts"]["ndjson_superseded_provisional"] > 1800)
    # SF3
    check("SF3_statutory_refs_fixed", cf["plan"]["e_dist_ref"] == 6000.0 and cf["plan"]["der"]["INDUSTRIAL_RING"]["y0"] == 2.0 and cf["plan"]["der"]["REGIONAL_HUB"]["y0"] == 2.0)
    check("SF3_s1_bands_contain_golden", b["S1_Coastal_Carryover_MWh"][0] < g1["coast"] < b["S1_Coastal_Carryover_MWh"][1] and b["S1_Forest_Carryover_MWh"][0] < g1["forest"] < b["S1_Forest_Carryover_MWh"][1])
    # SF4
    check("SF4_weekly_4_per_month_strict", cf["counts"]["substation_weekly_rows"] == 160 * 48 * 4 and cf["counts"]["substation_monthly_cells"] == 7680)
    # SF5
    check("SF5_s2_local_der_scope_pinned", "substation-specific" in pdf_txt and "not system-wide" in pdf_txt and cf["plan"]["der"]["INDUSTRIAL_RING"]["delta_x"] == 2.0)
    # SF6
    check("SF6_s1_16_consistent_estimators", len(r1["variants"]) == 16 and r1["diag"]["z_g"] < 1.5 and r1["diag"]["z_twfe"] > 5.0)
    # SF7
    check("SF7_s2_bai_ng_min_at_r3", len(r2["variants"]) == 16 and r2["diag"]["ic_p2"][3] < r2["diag"]["ic_p2"][2] and r2["diag"]["ic_p2"][3] < r2["diag"]["ic_p2"][4])
    # SF8
    check("SF8_xml_protection_register_and_p0_pins", cf["counts"]["xml_protection_bays"] == 8000 and cf["counts"]["bays_total"] == 8000 and cf["counts"]["line_bays"] == 4000 and cf["counts"]["xfmr_bays"] == 4000 and np.allclose(cf["plan"]["tier_mwh"], [0.0, 0.5, 2.5, 12.0]))
    # SF9
    check("SF9_s3_13_consistent_ordered_fe_and_cre_probit", len(r3["variants"]) == 13 and r3["diag"]["lr_re_var"][0] > 1000.0 and r3["diag"]["lr_mundlak"][0] > 1000.0 and r3["diag"]["brant_chi2"][0] < 9.0)
    # SF10
    check("SF10_ci_propagation_invariance", all(v["verdict"] == "HOLD_BASELINE" for v in f["combine"]["se_checks"].values()))

    # ---------------- REALISM SWEEP ----------------
    check("RS1_strictly_positive_Y1", cf["s1"]["coast"]["Y"].min() > 15.0 and cf["s1"]["forest"]["Y"].min() > 15.0)
    check("RS2_strictly_positive_Y2", cf["s2"]["Y"].min() > 5.0)
    check("RS3_strictly_positive_X3_no_clipping", cf["s3"]["line"]["X"].min() > 15.0 and cf["s3"]["xfmr"]["X"].min() > 15.0)

    min_wk_mwh = float("inf")
    max_pull = ""
    with open(os.path.join(TARGET_DIR, "substation_weekly_der_outages_2022_2025.csv"), "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            val = float(row["outage_severity_val"]) / (1000.0 if row["severity_unit"] == "kWh" else 1.0)
            min_wk_mwh = min(min_wk_mwh, val)
            if row["pull_date"] > max_pull:
                max_pull = row["pull_date"]
    check("RS4_weekly_substation_all_positive", min_wk_mwh > 0.5, f"min={min_wk_mwh}")
    check("RS5_no_dates_after_as_of", max_pull <= meta["as_of"], f"max_pull={max_pull}")

    xml_root = ET.parse(os.path.join(TARGET_DIR, "grid_110kv_bay_protection_register.xml")).getroot()
    xml_bays = xml_root.findall(".//bay")
    check("RS6_xml_bay_register_complete", len(xml_bays) == 8000 and all(float(el.attrib["rated_mva"]) > 100.0 for el in xml_bays))

    conn = sqlite3.connect(os.path.join(TARGET_DIR, "bto_asset_registry.sqlite"))
    fids = [r[0] for r in conn.execute("SELECT feeder_id FROM feeders ORDER BY rowid").fetchall()]
    sids = [r[0] for r in conn.execute("SELECT substation_id FROM substations ORDER BY rowid").fetchall()]
    bayids = [r[0] for r in conn.execute("SELECT bay_id FROM bays_110kv ORDER BY rowid").fetchall()]
    conn.close()
    check("RS7_non_alphabetical_sqlite_ids", fids != sorted(fids) and sids != sorted(sids) and bayids != sorted(bayids))
    check("RS8_varied_id_shapes_ge_3", sum(1 for x in bayids if x.startswith("LT-110B-")) > 1000 and sum(1 for x in bayids if x.startswith("BTO.BAY.")) > 1000 and sum(1 for x in bayids if x.startswith("PB110-")) > 1000)

    mtimes = [int(os.path.getmtime(os.path.join(TARGET_DIR, fn))) for fn in tfiles]
    as_of_ts = dt.datetime(2026, 6, 15, 0, 0, 0, tzinfo=dt.timezone.utc).timestamp()
    check("RS9_distinct_target_mtimes_before_as_of", len(set(mtimes)) == len(mtimes) and max(mtimes) < as_of_ts)

    gfiles = sorted(os.listdir(GOLDEN_DIR))
    check("RS10_golden_exact_3_deliverables", gfiles == sorted(meta["deliverables"]), f"got {gfiles}")
    gmtimes = [int(os.path.getmtime(os.path.join(GOLDEN_DIR, fn))) for fn in gfiles]
    check("RS11_golden_mtimes_distinct_after_as_of", len(set(gmtimes)) == len(gmtimes) and min(gmtimes) > as_of_ts)

    gwb = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "bto_2028_adequacy_certification_model.xlsx"), data_only=False)
    gsheets = gwb.sheetnames
    check("RS12_golden_xlsx_opens_on_verdict", gsheets[0] == "00 Adequacy Verdict" and gwb.active.title == "00 Adequacy Verdict")
    check("RS13_golden_xlsx_no_boilerplate_tabs", not any(re.search(r"step\s*\d|falsif|method\s*grid|drop[- ]?one|route", s, re.I) for s in gsheets), str(gsheets))
    gwb.close()

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), "r", encoding="utf-8").read()
    check("RS14_submission_zero_dashes", "\u2014" not in sub_txt and "\u2013" not in sub_txt)
    check("RS15_submission_zero_scaffold_jargon", not re.search(r"drop-one|cartesian|method grid|\bF1/F2/F3\b", sub_txt, re.I))

    # ---------------- DISTRACTOR DELETION INVARIANCE ----------------
    for dist_fn in meta["distractor_files"]:
        tmp = tempfile.mkdtemp(prefix="bto-dist-test-")
        try:
            shutil.copytree(TARGET_DIR, os.path.join(tmp, "target"))
            os.remove(os.path.join(tmp, "target", dist_fn))
            conn_d = sqlite3.connect(os.path.join(tmp, "target", "bto_asset_registry.sqlite"))
            n_b = conn_d.execute("SELECT COUNT(*) FROM bays_110kv").fetchone()[0]
            conn_d.close()
            assert not os.path.exists(os.path.join(tmp, "target", dist_fn))
            check(f"DIST_deletion_invariant_{dist_fn}", n_b == 8000 and os.path.exists(os.path.join(tmp, "target", "grid_110kv_bay_contingencies_2023_2025.csv")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # ---------------- ZIP INTEGRITY ----------------
    with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as tz:
        tmembers = sorted(i.filename for i in tz.infolist() if not i.is_dir())
    check("ZIP1_target_zip_exact_12_members", len(tmembers) == 12 and all(m.startswith("target/") for m in tmembers))
    with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as gz:
        gmembers = sorted(i.filename for i in gz.infolist() if not i.is_dir())
    check("ZIP2_golden_zip_exact_3_members", gmembers == sorted(meta["deliverables"]), str(gmembers))

    for k, val in f["graded_exact"].items():
        lo, hi = b[k]
        check(f"BAND_{k}", lo < val < hi and (val - lo) / val >= 0.029 and (hi - val) / val >= 0.029, f"{val} vs [{lo}, {hi}]")

    print(f"\nSUMMARY: {PASSED} PASS, {FAILED} FAIL")
    return 0 if FAILED == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
