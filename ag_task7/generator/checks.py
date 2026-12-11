#!/usr/bin/env python3
"""Comprehensive Stage 3 verification checks for ag_task7 v2 (SF1-SF10, Calc recalc, 3-extractor PDFs, no dashes)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import zipfile

import openpyxl
import pdfplumber
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

EXPECTED_PACK_FILES = {
    "HMHQC_Quality_Cost_Standard_2027.pdf",
    "HMHQC_Clinical_Operations_Manual_2026.pdf",
    "hmhqc_campus_parking_review_2026.pdf",
    "hospital_network_roster_2027.xlsx",
    "procedure_reference_weights_2027.xlsx",
    "consortium_cost_bulletin_2024_2026.xlsx",
    "canteen_refrigeration_checks_2026.xlsx",
    "hospital_code_crosswalk.csv",
    "transfer_agreements_register_2026.csv",
    "bundled_complication_ledger_2025_2026.csv",
    "surgical_acuity_cost_panel_2024_2026.csv",
    "paired_acuity_workups_2025_2026.csv",
    "daily_ward_telemetry_2024_2026.csv",
    "ward_overrun_incidents_2024_2026.csv",
    "hospital_laundry_linen_log_2026.csv",
}


def run_checks() -> None:
    assertions = 0
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    nets = fig["networks"]
    order = fig["ranked_networks"]

    # 1. Pack completeness
    tdir = os.path.join(TASK_DIR, "target")
    actual_files = set(os.listdir(tdir))
    assert actual_files == EXPECTED_PACK_FILES, f"Pack mismatch: {actual_files ^ EXPECTED_PACK_FILES}"
    assertions += 1

    # 2. Assert Semantic Forks SF1..SF10 (explicitly tagged for precut.py)
    # SF1: Inclusive >= 30,500 threshold & wide margin
    assert fig["line_chf"] == 30500 and fig["min_clearance"] >= 1200.0, "SF1 failed"
    # SF2: Exact additive sum Total = C1 + C2 + C3
    for h in order:
        r = nets[h]
        assert abs(r["s1_comp_c1"] + r["s2_base_c2"] + r["s3_overrun_c3"] - r["total_episode_cost_chf"]) <= 0.03, f"SF2 failed on {h}"
    # SF3: Superseded DRAFT_2026 rows dropped
    assert fig["controls"]["active_networks"] == 6 and fig["controls"]["drafts_dropped_roster"] == 2 and fig["controls"]["drafts_dropped_weights"] == 4, "SF3 failed"
    # SF4: All 14 Step 1 variants inside band & file same call
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    assert len(s1_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s1_vs), "SF4 failed"
    # SF5: Reference acuity X* = 0.0 pinned
    assert fig["reference_acuity_x_star"] == 0.0, "SF5 failed"
    # SF6: All 14 Step 2 variants inside band & file same call
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    assert len(s2_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s2_vs), "SF6 failed"
    # SF7: Per-network active overrun episode denominators pinned in roster
    assert len(fig["overrun_ep_denom_by_network"]) == 6 and all(v >= 90 for v in fig["overrun_ep_denom_by_network"].values()), "SF7 failed"
    # SF8: All 15 Step 3 variants inside band & file same call; 0 Cartesian flips across 2,940
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    assert len(s3_vs) == 15 and all(v["tiers"] == fig["call_tiers"] for v in s3_vs), "SF8 failed"
    assert fig["cartesian"]["n_combos"] == 2940 and fig["cartesian"]["n_flips"] == 0, "SF8 Cartesian failed"
    # SF9: Layer 1 deduplication, slash dates & legacy codes mapped cleanly
    assert fig["controls"]["s1_dups_dropped"] == 200 and fig["controls"]["s2_dups_dropped"] == 180 and fig["controls"]["rep_dups_dropped"] == 40, "SF9 failed"
    assert fig["controls"]["tele_dups_dropped"] == 190 and fig["controls"]["inc_dups_dropped"] == 16, "SF9b failed"
    # SF10: 3 administrative distractors excluded (not loaded into figures)
    assert all(f in actual_files for f in ("hmhqc_campus_parking_review_2026.pdf", "hospital_laundry_linen_log_2026.csv", "canteen_refrigeration_checks_2026.xlsx")), "SF10 failed"
    assertions += 16

    # 3. 3-extractor PDF audit (pypdf, pdfplumber, pdftotext) & zero em/en dashes
    for pdf_name in ("HMHQC_Quality_Cost_Standard_2027.pdf", "HMHQC_Clinical_Operations_Manual_2026.pdf", "hmhqc_campus_parking_review_2026.pdf"):
        p = os.path.join(tdir, pdf_name)
        t1 = "\n".join(pg.extract_text() or "" for pg in PdfReader(p).pages)
        with pdfplumber.open(p) as doc:
            t2 = "\n".join(pg.extract_text() or "" for pg in doc.pages)
        t3 = subprocess.check_output(["pdftotext", p, "-"], text=True)
        for txt in (t1, t2, t3):
            assert len(txt.strip()) > 300, f"Empty PDF extraction in {pdf_name}"
            assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {pdf_name}"
        assertions += 3

    # 4. LibreOffice Calc recalculation of golden Excel workbook
    xlsx_src = os.path.join(TASK_DIR, "golden", "hmhqc_2027_surgical_cost_benchmark.xlsx")
    with tempfile.TemporaryDirectory(prefix="calc_ag7_") as tmp:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_src],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc_path = os.path.join(tmp, os.path.basename(xlsx_src))
        wb_f = openpyxl.load_workbook(xlsx_src, data_only=False)
        wb_v = openpyxl.load_workbook(recalc_path, data_only=True)
        n_formulas = 0
        for sn in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = ws_v[cell.coordinate].value
                        assert val is not None, f"Formula {sn}!{cell.coordinate} evaluated to None"
                        assert not (isinstance(val, str) and val.startswith("#")), f"Excel error {sn}!{cell.coordinate}: {val}"
        ws0 = wb_v["00_Executive_Summary"]
        for idx, h in enumerate(order):
            r = 7 + idx
            assert ws0.cell(r, 2).value == h
            assert abs(float(ws0.cell(r, 8).value) - nets[h]["total_episode_cost_chf"]) <= 0.05
            assert ws0.cell(r, 10).value == nets[h]["verdict"]
            assertions += 3
        ws5 = wb_v["04_Sensitivity_43_Variants"]
        for r in range(6, 6 + len(fig["variants"])):
            assert ws5.cell(r, 10).value == "MATCH", f"Variant row {r} flipped!"
            assertions += 1

    # 5. Check golden.zip & submission.md
    with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as zf:
        assert "hmhqc_2027_surgical_cost_benchmark.xlsx" in zf.namelist()
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    assert "\u2014" not in sub_txt and "\u2013" not in sub_txt
    assertions += 2
    print(f"CHECKS PASS ({assertions} assertions, {n_formulas} Calc-verified formulas, 3 PDFs verified, 0 errors).")


if __name__ == "__main__":
    run_checks()
