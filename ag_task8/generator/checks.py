#!/usr/bin/env python3
"""Full assertion suite for ag_task8 v2: core parity, R1-R7 bar, SF1-SF8 forks, 3-extractor PDFs, Calc XLSX + CSV + PPTX."""
from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import openpyxl
import pdfplumber
from pptx import Presentation
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "drpdn_2027_nonpersistence_model.xlsx")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "drpdn_2027_regional_interventions.csv")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "drpdn_2027_safety_board_deck.pptx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
DISTRACTORS = {
    "drpdn_depot_courier_audit_2026.pdf",
    "pharmacy_packaging_supplies_2026.csv",
    "warehouse_hvac_energy_2026.xlsx",
}


def _extract_pdf_3ways(path: str):
    out = []
    out.append(("pypdf", "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)))
    with pdfplumber.open(path) as pdf:
        out.append(("pdfplumber", "\n".join(p.extract_text() or "" for p in pdf.pages)))
    res = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, check=True)
    out.append(("pdftotext", res.stdout))
    return out


def run_checks():
    n_chk = 0

    def chk(cond, msg):
        nonlocal n_chk
        n_chk += 1
        assert cond, msg

    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    res = analysis.solve_all(TARGET_DIR, dedup=True)
    ctrl = fig["controls"]

    # 1. Core parity check
    d1, d2, d3 = core.generate_step1_data(), core.generate_step2_data(), core.generate_step3_data()
    c1, c2, c3 = core.solve_step1(d1), core.solve_step2(d2), core.solve_step3(d3)
    for r in core.REGIONS:
        chk(abs(res["s1_gold"][r] - c1["golden"][r]) < 0.05, f"S1 core drift {r}: {res['s1_gold'][r]} vs {c1['golden'][r]}")
        chk(abs(res["s2_gold"][r] - c2["golden"][r]) < 0.05, f"S2 core drift {r}: {res['s2_gold'][r]} vs {c2['golden'][r]}")
        chk(abs(res["s3_gold"][r] - c3["golden"][r]) < 0.05, f"S3 core drift {r}: {res['s3_gold'][r]} vs {c3['golden'][r]}")

    # 2. Bar R1-R7
    chk(ctrl["s1_slash_dates"] > 7000 and ctrl["s2_slash_dates"] > 30 and ctrl["s3_slash_dates"] > 7000, "R1 slash dates missing")
    chk(ctrl["s1_legacy_mapped"] > 10000 and ctrl["s2_legacy_mapped"] == 72 and ctrl["s3_legacy_mapped"] > 10000, f"R1 legacy codes mismatch: {ctrl}")
    chk(fig["dedup_neutral_tiers"] == fig["call_tiers"], "R2 dedup flipped call")
    chk(ctrl["s1_dups_dropped"] == 180 and ctrl["s2_dups_dropped"] == 12 and ctrl["s3_dups_dropped"] == 180, f"Dup counts mismatch: {ctrl}")
    for st_l, r, bk, rk in [("S1", "ROSK-SJA", "S1", "s1"), ("S2", "ODEN-SYD", "S2", "s2"), ("S3", "ESBJ-VES", "S3", "s3")]:
        lo, hi = fig["step_bands"][bk][r]
        for rnm in ("direct", "rigorous"):
            val = fig["routes"][rnm][rk][r]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} inside {st_l} band on {r}: {val} in [{lo},{hi}]")
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 15, f"R4 expected 15 files, got {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad name {fn}")
    for lkey in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][lkey]["tiers"] != fig["call_tiers"], f"R5 single stump fixed landed call on {lkey}")

    # SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8
    chk(fig["line_rate"] == 160 and fig["min_clearance"] >= 10.0, "SF1 threshold clearance fail")
    for r in core.REGIONS:
        rec = fig["regions"][r]
        chk(abs(rec["s1_adverse_f1"] + rec["s2_lapsing_f2"] + rec["s3_formulary_f3"] - rec["total_nonpersistence_rate"]) < 1e-3, f"SF2 sum fail {r}")
    chk(ctrl["active_regions"] == 6 and ctrl["drafts_dropped_total"] == 8, f"SF3 draft filter fail: {ctrl}")
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    chk(len(s1_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s1_vs), "SF4 S1 variants fail")
    chk(len(s2_vs) == 16 and all(v["tiers"] == fig["call_tiers"] for v in s2_vs), "SF5 S2 variants fail")
    chk(len(s3_vs) == 14 and all(v["tiers"] == fig["call_tiers"] for v in s3_vs), "SF6 S3 variants fail")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 3136, f"SF7 Cartesian fail: {fig['cartesian']}")
    chk(fig["n_flips_perturbations"] == 0, f"Perturbation flips: {fig['n_flips_perturbations']}")

    # SF8: Distractor deletion invariance
    with tempfile.TemporaryDirectory(prefix="dist_ag8_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nd = analysis.solve_all(tmpd, dedup=True)
        chk(res_nd["gold_tiers"] == res["gold_tiers"], "SF8 distractor deletion changed call")
        for r in core.REGIONS:
            chk(abs(res_nd["gold_tot"][r] - res["gold_tot"][r]) < 1e-9, f"SF8 distractor changed {r}")

    # 3. 3-Extractor PDF checks
    std_p = os.path.join(TARGET_DIR, "DRPDN_Adherence_Intervention_Standard_2027.pdf")
    man_p = os.path.join(TARGET_DIR, "DRPDN_Dispensing_Registry_Manual_2026.pdf")
    dis_p = os.path.join(TARGET_DIR, "drpdn_depot_courier_audit_2026.pdf")
    banned = [
        "poisson", "huber", "hinge spline", "ridge", "difference-in-differences", "wls",
        "nonlinear", "fixed absolute count", "1/enrolled", "drpdn_2027_nonpersistence_model",
    ]
    for pdf_p, must in [
        (std_p, ["DRPDN-ADH-2027", "INTERVENTION_REQUIRED", "STANDARD_MONITORING", "ACTIVE_2027", "DRAFT_2026"]),
        (man_p, ["DRPDN-REG-2026", "DK-R1", "renewal anniversary"]),
        (dis_p, ["DRPDN-LOG-2026-10", "Jan-Oct 2026", "34 insulated"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must:
                chk(tok in txt, f"PDF missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned:
                chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # 4. Golden CSV + Calc-verified XLSX + LibreOffice PDF-rendered PPTX audit
    chk(os.path.isfile(GOLDEN_XLSX) and os.path.isfile(GOLDEN_CSV) and os.path.isfile(GOLDEN_PPTX), "Golden deliverables missing")
    csv_rows = list(csv.DictReader(open(GOLDEN_CSV, encoding="utf-8")))
    chk(len(csv_rows) == 6, f"Expected 6 CSV rows, got {len(csv_rows)}")
    for row in csv_rows:
        rc = row["region_code"]
        chk(abs(float(row["combined_nonpersistence_rate_2027"]) - fig["regions"][rc]["total_nonpersistence_rate"]) < 0.02, f"CSV mismatch {rc}")
        chk(row["classification_2027"] == fig["regions"][rc]["classification"], f"CSV call mismatch {rc}")

    with tempfile.TemporaryDirectory(prefix="calc_ag8_") as tmpc:
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpc, GOLDEN_XLSX], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(tmpc, os.path.basename(GOLDEN_XLSX)), data_only=True)
        wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_form = 0
        for sn in wb_c.sheetnames:
            for rc, rf in zip(wb_c[sn].iter_rows(values_only=True), wb_f[sn].iter_rows(values_only=True)):
                for vc, vf in zip(rc, rf):
                    if isinstance(vf, str) and vf.startswith("="):
                        n_form += 1
                        chk(vc is not None, f"Formula None in {sn}: {vf}")
                        chk(not (isinstance(vc, str) and vc.startswith("#")), f"Formula error {vc} in {sn}: {vf}")
        chk(n_form >= 90, f"Expected >= 90 live formulas, got {n_form}")
        ws1c = wb_c["00_Intervention_Summary"]
        for idx, r in enumerate(fig["ranked_regions"]):
            row_i = 6 + idx
            chk(ws1c.cell(row_i, 2).value == r, f"Sheet1 row {row_i} region mismatch")
            chk(abs(float(ws1c.cell(row_i, 8).value) - fig["regions"][r]["total_nonpersistence_rate"]) < 0.02, f"Sheet1 total mismatch {r}")
            chk(ws1c.cell(row_i, 11).value == fig["regions"][r]["classification"], f"Sheet1 call mismatch {r}")

        prs = Presentation(GOLDEN_PPTX)
        chk(len(prs.slides) == 6, f"Expected 6 PPTX slides, got {len(prs.slides)}")
        slide_text = "\n".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        chk("AARH-MID" in slide_text and "KOBE-HOV" in slide_text and "ESBJ-VES" in slide_text and "ODEN-SYD" in slide_text, "PPTX missing flagged regions")
        chk("\u2014" not in slide_text and "\u2013" not in slide_text, "Em/en dash in PPTX")
        subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", tmpc, GOLDEN_PPTX], check=True, capture_output=True)
        pptx_pdf = os.path.join(tmpc, os.path.basename(GOLDEN_PPTX).replace(".pptx", ".pdf"))
        chk(os.path.isfile(pptx_pdf) and len(PdfReader(pptx_pdf).pages) == 6, "PPTX PDF render failed or wrong page count")

    print(f"CHECKS PASS ({n_chk} assertions, {n_form} Calc-verified formulas, 6 CSV rows, 6 PPTX slides rendered, 0 errors).")


if __name__ == "__main__":
    run_checks()
