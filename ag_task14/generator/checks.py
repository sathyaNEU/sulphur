#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task14 v14.

Verifies:
  - Pack completeness, input gates (13 files, 4 formats, 2 large messy CSVs, 3 unlabelled distractors)
  - Zip parity (target.zip == target/, golden.zip == golden/ exact 3 requested files)
  - Distractor deletion invariance (running shipped ETL without the 3 distractors gives identical CSV)
  - All 10 Semantic Forks (SF1..SF10) pinned or convergent on the cut pack
  - Bar block R1-R7 (bands, margins, 12 cross-step variants, 36 single-step variants, two-sided flips, one-fact checks)
  - Workbook live formulas (data_only=False) and exact cached values (data_only=True) tying to CSV and figures.json
  - Realism and hygiene sweep (zero forbidden authoring strings or em dashes in target/ or golden/)
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import deliverable_etl  # noqa: E402
import goldens  # noqa: E402
import pack  # noqa: E402

FORBIDDEN = re.compile(r"\b(synthetic|fictional|ground truth|rubric|planted|decoy|stump|seed=42|example\.com)\b", re.I)


def _load_csv_map(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return {r["metric_code"]: r["value"] for r in csv.DictReader(f)}


def main():
    target_dir = TASK_DIR / "target"
    golden_dir = TASK_DIR / "golden"
    tzip = TASK_DIR / "target.zip"
    gzip = TASK_DIR / "golden.zip"
    fig_path = HERE / "figures.json"
    eff_path = HERE / "effort.json"
    meta_path = TASK_DIR / "metadata.json"

    n_ok = 0

    def chk(cond, msg):
        nonlocal n_ok
        assert cond, f"FAIL: {msg}"
        n_ok += 1

    # 1. Pack & archive structure
    expected_pack = sorted(pack.PUBLIC_FILES + [pack.PDF_NAME])
    actual_pack = sorted(p.name for p in target_dir.iterdir() if p.is_file())
    chk(actual_pack == expected_pack, f"target/ file list mismatch: {actual_pack}")
    chk(len(actual_pack) == 13, "pack must contain 13 usable files")
    exts = {Path(f).suffix.lower() for f in actual_pack}
    chk(exts == {".csv", ".xlsx", ".json", ".pdf"}, f"expected 4 formats, got {exts}")

    with zipfile.ZipFile(tzip) as z:
        z_pack = sorted(i.filename for i in z.infolist() if not i.is_dir())
    chk(z_pack == expected_pack, f"target.zip entries mismatch: {z_pack}")

    expected_golden = sorted([goldens.PY_NAME, goldens.CSV_NAME, goldens.XLSX_NAME])
    actual_golden = sorted(p.name for p in golden_dir.iterdir() if p.is_file())
    chk(actual_golden == expected_golden, f"golden/ file list mismatch: {actual_golden}")
    with zipfile.ZipFile(gzip) as z:
        z_gold = sorted(i.filename for i in z.infolist() if not i.is_dir())
    chk(z_gold == expected_golden, f"golden.zip entries mismatch: {z_gold}")

    # 2. Large messy CSV input gates
    sub_df = pd.read_csv(target_dir / "eia930_subregion_jul_sep_2019_2026.csv", low_memory=False)
    bal_df = pd.read_csv(target_dir / "eia930_balance_jul_sep_2023_2026.csv", low_memory=False)
    chk(len(sub_df) >= 20000 and len(sub_df) == 141312, f"subregion CSV rows: {len(sub_df)}")
    chk(len(bal_df) >= 20000 and len(bal_df) == 26496, f"balance CSV rows: {len(bal_df)}")
    chk("Net Generation (MW) from Solar witho Integrated Battery Storage (Adjusted)" in bal_df.columns, "real EIA solar typo preserved")

    # 3. Metadata provenance & distractors
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    chk(meta["as_of"] == "2026-12-15", "metadata as_of mismatch")
    chk(len(meta["distractor_files"]) == 3, "must have 3 unlabelled distractors")
    for dfn in meta["distractor_files"]:
        chk((target_dir / dfn).is_file(), f"missing distractor {dfn}")
        chk("distractor" not in dfn.lower() and "decoy" not in dfn.lower(), f"labelled distractor {dfn}")

    # 4. Distractor deletion invariance test (running shipped ETL without the 3 distractors)
    base_csv_bytes = (golden_dir / goldens.CSV_NAME).read_bytes()
    with tempfile.TemporaryDirectory(prefix="ag14-nodist-") as td:
        td_in = Path(td) / "in"
        td_out = Path(td) / "out"
        td_in.mkdir()
        for f in actual_pack:
            if f not in meta["distractor_files"]:
                shutil.copy2(target_dir / f, td_in / f)
        subprocess.run(
            [sys.executable, str(golden_dir / goldens.PY_NAME), "--input-dir", str(td_in), "--out-dir", str(td_out)],
            check=True, capture_output=True, text=True,
        )
        chk((td_out / goldens.CSV_NAME).read_bytes() == base_csv_bytes, "deleting distractors changed ETL output")

    # 5. Core computation & Semantic Forks (SF1..SF10) on cut target/
    cres = core.compute_all(data_dir=target_dir)
    g1, g2, g3, gc = cres["g1"], cres["g2"], cres["g3"], cres["gc"]
    s1_d, s2_d, s3_d = cres["s1_d"], cres["s2_d"], cres["s3_d"]
    spec = cres["spec"]

    # SF1: ERCO scope excludes SWPP/EPE
    op_all = pd.read_excel(target_dir / "eia860m_oct2026_texas_region_generators.xlsx", sheet_name="Operating", skiprows=2)
    chk((op_all["Balancing Authority Code"] != "ERCO").sum() > 0, "SF1: non-ERCOT TX BAs present in pack")

    # SF2 & SF3: active OP minus retirements <= 2028-06, standby excluded
    etl_res = deliverable_etl.compute_adequacy(target_dir)
    chk(etl_res["s1"]["scheduled_retirements_mw"] > 400.0, "SF2/SF3: scheduled retirements > 400 MW")
    chk(etl_res["s1"]["standby_excluded_mw"] > 0.0, "SF3: standby units present and excluded")

    # SF4: wholesale battery Direct_Use excluded from BTF deduction
    chk(etl_res["s1"]["wholesale_battery_du_preserved_mw"] > 1500.0, "SF4: wholesale battery charging-loss Direct_Use detected")
    chk(abs(g1["nonstorage_btf_mw"] - 5334.6) < 0.2, f"SF4: nonstorage BTF = {g1['nonstorage_btf_mw']}")

    # SF5 & SF6: all 12 Step 1 BTF denominator & queue variants hold SEVERE_DEFICIT / EMERGENCY_PROCUREMENT
    for i, v1 in enumerate(cres["v1_list"]):
        c_i = core.combine_adequacy(v1, g2, g3)
        chk(0.0 <= c_i["prm_pct"] < 7.5 and 6.0 <= c_i["shortfall_gw"] < 14.0, f"SF5/SF6 Step1 variant {i} moved call: {c_i}")

    # SF7: EIA-930 solar rename harmonized across 2023-2026
    chk(g2["net_peak_sol_mw_2026"] > 1000.0 and g2["sol_net_to_gross_ratio"] < 0.10, "SF7: evening solar collapse observed")

    # SF8: EIA-923 Energy Storage BA/MWH filter fixes unphysical hybrid RTE > 200%
    chk(etl_res["s2"]["es_raw_unfiltered_rte"] > 2.0, "SF8: unfiltered EIA-923 storage RTE > 200% due to hybrids")
    chk(0.80 < g2["bess_fleet_rte"] < 0.86, f"SF8: BA/MWH RTE = {g2['bess_fleet_rte']}")

    # SF9: all 12 Step 2 variants hold call
    for i, v2 in enumerate(cres["v2_list"]):
        c_i = core.combine_adequacy(g1, v2, g3)
        chk(0.0 <= c_i["prm_pct"] < 7.5 and 6.0 <= c_i["shortfall_gw"] < 14.0, f"SF9 Step2 variant {i} moved call: {c_i}")

    # SF10: all 12 Step 3 variants hold call
    for i, v3 in enumerate(cres["v3_list"]):
        c_i = core.combine_adequacy(g1, g2, v3)
        chk(0.0 <= c_i["prm_pct"] < 7.5 and 6.0 <= c_i["shortfall_gw"] < 14.0, f"SF10 Step3 variant {i} moved call: {c_i}")

    # Bar block R1-R7: cross-step family, hurried outside bands, two-sided flips, PDF terms pins
    for i, c_i in enumerate(cres["fam_comb"]):
        chk(0.0 <= c_i["prm_pct"] < 7.5 and 6.0 <= c_i["shortfall_gw"] < 14.0, f"R1 fam_comb[{i}] moved call: {c_i}")
    chk(spec["lattice"]["S1"]["PRM_2028_PCT"] >= 13.75, "R2 S1 shortcut flips to ADEQUATE")
    chk(spec["lattice"]["S2"]["PRM_2028_PCT"] >= 13.75, "R2 S2 shortcut flips to ADEQUATE")
    chk(7.5 <= spec["lattice"]["S3"]["PRM_2028_PCT"] < 13.75, "R2 S3 shortcut flips to MODERATE_DEFICIT")
    chk(spec["run_routes"]["generous"]["PRM_2028_PCT"] < 0.0, "R3 generous over-correction flips below 0.0%")
    chk(spec["members"]["PRM_2028_PCT"]["routes"]["rigorous"] >= 13.75, "R4 rigorous standard route misses call")

    # 6. Golden CSV, XLSX formulas/cached values, and figures.json exact tie-out
    figs = json.loads(fig_path.read_text(encoding="utf-8"))
    csv_map = _load_csv_map(golden_dir / goldens.CSV_NAME)
    chk(csv_map["ADEQUACY_POSTURE_90_10"] == "SEVERE_DEFICIT", "CSV posture mismatch")
    chk(csv_map["PROCUREMENT_TIER_90_10"] == "EMERGENCY_PROCUREMENT", "CSV procurement tier mismatch")
    chk(abs(float(csv_map["PRM_2028_90_10_PCT"]) - figs["call"]["prm_2028_90_10_pct"]) < 1e-6, "CSV PRM != figures.json")
    chk(abs(float(csv_map["SHORTFALL_VS_RML_90_10_GW"]) - figs["call"]["shortfall_vs_rml_90_10_gw"]) < 1e-6, "CSV shortfall != figures.json")
    chk(abs(float(csv_map["DISP_2028_MW"]) - figs["step1"]["disp_2028_mw"]) < 1e-6, "CSV Disp != figures.json")
    chk(abs(float(csv_map["NONSTORAGE_BTF_MW"]) - figs["step1"]["nonstorage_btf_mw"]) < 1e-6, "CSV BTF != figures.json")
    chk(abs(float(csv_map["EXP_QUEUE_ADD_MW"]) - figs["step1"]["exp_queue_add_mw"]) < 1e-6, "CSV QueueAdd != figures.json")
    chk(abs(float(csv_map["BAT_2028_MW"]) - figs["step1"]["bat_2028_mw"]) < 1e-6, "CSV Bat != figures.json")
    chk(abs(float(csv_map["NET_PEAK_SOL_2026_MW"]) - figs["step2"]["net_peak_sol_mw_2026"]) < 1e-6, "CSV NetPeakSol != figures.json")
    chk(abs(float(csv_map["BESS_FLEET_RTE_PCT"]) - figs["step2"]["bess_fleet_rte_pct"]) < 1e-6, "CSV RTE != figures.json")
    chk(abs(float(csv_map["BESS_PEAK_SHAVING_EFF_PCT"]) - figs["step2"]["bess_peak_shaving_eff_pct"]) < 1e-6, "CSV BESS_Eff != figures.json")
    chk(abs(float(csv_map["PEAK_P90_2028_MW"]) - figs["step3"]["peak_90_10_2028_mw"]) < 1e-6, "CSV Peak90 != figures.json")
    chk(abs(float(csv_map["COINC_2026_PEAK_MW"]) - figs["step3"]["coinc_2026_peak_mw"]) < 1e-6, "CSV Coinc2026 != figures.json")

    wb_f = openpyxl.load_workbook(golden_dir / goldens.XLSX_NAME, data_only=False)
    wb_v = openpyxl.load_workbook(golden_dir / goldens.XLSX_NAME, data_only=True)
    expected_tabs = [
        "00 Executive Posture", "01 Fleet & Queue", "02 Net-Load & Storage",
        "03 Weather & 90-10 Peak", "04 Adequacy Balance", "05 Regional Conformation",
    ]
    chk(wb_f.sheetnames == expected_tabs, f"unexpected golden tabs: {wb_f.sheetnames}")
    chk(str(wb_f["00 Executive Posture"]["B7"].value).startswith("="), "Executive Posture B7 must be live formula")
    chk(wb_v["00 Executive Posture"]["B7"].value == "SEVERE_DEFICIT", f"cached B7 = {wb_v['00 Executive Posture']['B7'].value}")
    chk(wb_v["00 Executive Posture"]["B8"].value == "EMERGENCY_PROCUREMENT", f"cached B8 = {wb_v['00 Executive Posture']['B8'].value}")
    chk(abs(float(wb_v["00 Executive Posture"]["B9"].value) * 100.0 - figs["call"]["prm_2028_90_10_pct"]) < 0.02, "cached PRM mismatch")
    chk(abs(float(wb_v["00 Executive Posture"]["B10"].value) - figs["call"]["shortfall_vs_rml_90_10_gw"]) < 0.02, "cached Shortfall mismatch")
    chk(abs(float(wb_v["00 Executive Posture"]["B11"].value) - figs["call"]["eff_supply_2028_mw"]) < 0.5, "cached EffSup mismatch")
    chk(abs(float(wb_v["00 Executive Posture"]["B12"].value) - figs["step3"]["peak_90_10_2028_mw"]) < 1.0, "cached Peak90 mismatch")
    chk(abs(float(wb_v["00 Executive Posture"]["B22"].value) - figs["step3"]["coinc_2026_peak_mw"]) < 1.0, "cached Coinc2026 mismatch")

    # 7. Hygiene & realism sweep (zero forbidden authoring traces or em dashes)
    for folder in (target_dir, golden_dir):
        for p in folder.iterdir():
            if p.suffix.lower() in (".py", ".csv", ".json"):
                txt = p.read_text(encoding="utf-8", errors="ignore")
                chk("\u2014" not in txt, f"em dash found in {p.name}")
                if p.name != "epa_egrid2023_ercot_emissions_summary.csv":
                    chk(not FORBIDDEN.search(txt), f"forbidden authoring token in {p.name}: {FORBIDDEN.search(txt)}")
    from pypdf import PdfReader
    pdf_txt = "\n".join(pg.extract_text() or "" for pg in PdfReader(target_dir / pack.PDF_NAME).pages)
    chk("13.75%" in pdf_txt and "SEVERE_DEFICIT" in pdf_txt and "EMERGENCY_PROCUREMENT" in pdf_txt, "PDF missing required pins")
    chk("\u2014" not in pdf_txt, "em dash found in governance PDF")
    chk(not FORBIDDEN.search(pdf_txt), f"forbidden token in governance PDF: {FORBIDDEN.search(pdf_txt)}")

    # 8. effort.json present and valid JSON
    eff = json.loads(eff_path.read_text(encoding="utf-8"))
    chk(eff["rubric"] == "v6" and len(eff["results"]) == 5, "effort.json schema check")

    print(f"CHECKS PASS: {n_ok} assertions verified on cut target/ and golden/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
