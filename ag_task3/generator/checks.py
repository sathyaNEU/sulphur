#!/usr/bin/env python3
"""Full assertion suite for ag_task3 v2: core fidelity, R1-R7 bar, SF1-SF10 forks, 3-extractor PDF checks, Calc workbook & PPTX audit."""
from __future__ import annotations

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
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "irvep_2027_surveillance_triage_model.xlsx")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "irvep_2027_outbreak_alert_deck.pptx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
DISTRACTORS = {
    "irvep_cold_chain_fleet_audit_2026.pdf",
    "hospital_canteen_procurement_2026.csv",
    "clinic_auxiliary_power_tests_2026.xlsx",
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
    for d in core.DISTRICTS:
        chk(abs(res["s1_gold"][d] - c1["golden"][d]) < 0.05, f"S1 core drift {d}: {res['s1_gold'][d]} vs {c1['golden'][d]}")
        chk(abs(res["s2_gold"][d] - c2["golden"][d]) < 0.05, f"S2 core drift {d}: {res['s2_gold'][d]} vs {c2['golden'][d]}")
        chk(abs(res["s3_gold"][d] - c3["golden"][d]) < 0.05, f"S3 core drift {d}: {res['s3_gold'][d]} vs {c3['golden'][d]}")

    # 2. Bar R1-R7
    # R1: Layer 1 mess present
    chk(ctrl["s1_slash_dates"] > 4000 and ctrl["s2_slash_dates"] > 1000 and ctrl["s3_slash_dates"] > 3000, "R1 slash dates missing")
    chk(ctrl["s1_legacy_mapped"] > 5000 and ctrl["s2_legacy_mapped"] > 500 and ctrl["s3_legacy_mapped"] > 4000, "R1 legacy codes missing")
    # R2: Dedup neutral
    chk(fig["dedup_neutral_tiers"] == fig["call_tiers"], "R2 dedup flipped call")
    chk(ctrl["s1_dups_dropped"] == 160 and ctrl["s2_dups_dropped"] == 100 and ctrl["s3_dups_dropped"] == 160 and ctrl["rep_dups_dropped"] == 40, f"Dup counts mismatch: {ctrl}")
    # R3: Hurried misses open bands
    for st_l, d, bk, rk in [("S1", "LISB-TEJ", "S1", "s1"), ("S2", "ALGA-FAR", "S2", "s2"), ("S3", "BEIR-VIS", "S3", "s3")]:
        lo, hi = fig["step_bands"][bk][d]
        for rnm in ("direct", "rigorous"):
            val = fig["routes"][rnm][rk][d]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} inside {st_l} band on {d}: {val} in [{lo},{hi}]")
    # R4: 15 files, clean names
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 15, f"R4 expected 15 files, got {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad name {fn}")
    # R5: No one thing
    for lkey in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][lkey]["tiers"] != fig["call_tiers"], f"R5 single stump fixed landed call on {lkey}")

    # SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8, SF9, SF10
    chk(fig["line_alert"] == 90 and fig["min_clearance"] >= 8.0, "SF1 threshold clearance fail")
    for d in core.DISTRICTS:
        rec = fig["districts"][d]
        chk(abs(rec["s1_local_a1"] + rec["s2_washout_a2"] + rec["s3_sentinel_a3"] - rec["total_anomaly_index"]) < 1e-3, f"SF2 sum fail {d}")
    chk(ctrl["active_districts"] == 6 and ctrl["drafts_dropped_roster"] == 2 and ctrl["drafts_dropped_outlook"] == 2, f"SF3 draft filter fail: {ctrl}")
    s1_vs = [v for v in fig["variants"].values() if v["step"] == "Step1"]
    s2_vs = [v for v in fig["variants"].values() if v["step"] == "Step2"]
    s3_vs = [v for v in fig["variants"].values() if v["step"] == "Step3"]
    chk(len(s1_vs) == 15 and all(v["tiers"] == fig["call_tiers"] for v in s1_vs), "SF4 S1 variants fail")
    chk(len(s2_vs) == 15 and all(v["tiers"] == fig["call_tiers"] for v in s2_vs), "SF5/SF6 S2 variants fail")
    chk(len(s3_vs) == 15 and all(v["tiers"] == fig["call_tiers"] for v in s3_vs), "SF7/SF8 S3 variants fail")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 3375, f"SF9 Cartesian fail: {fig['cartesian']}")
    chk(fig["n_flips_perturbations"] == 0, f"Perturbation flips: {fig['n_flips_perturbations']}")

    # SF10: Distractor deletion invariance
    with tempfile.TemporaryDirectory(prefix="dist_ag3_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nd = analysis.solve_all(tmpd, dedup=True)
        chk(res_nd["gold_tiers"] == res["gold_tiers"], "SF10 distractor deletion changed call")
        for d in core.DISTRICTS:
            chk(abs(res_nd["gold_tot"][d] - res["gold_tot"][d]) < 1e-9, f"SF10 distractor changed {d}")

    # 3. 3-Extractor PDF checks
    std_p = os.path.join(TARGET_DIR, "IRVEP_Surveillance_Response_Standard_2027.pdf")
    ops_p = os.path.join(TARGET_DIR, "IRVEP_Surveillance_Systems_Guide_2026.pdf")
    dis_p = os.path.join(TARGET_DIR, "irvep_cold_chain_fleet_audit_2026.pdf")
    banned = [
        "spatial-lag", "varx", "huber", "weibull", "lognormal", "kaplan-meier", "regression calibration",
        "simex", "deming", "errors-in-variables", "attenuation", "ar(1)", "irvep_2027_surveillance_triage",
    ]
    for pdf_p, must in [
        (std_p, ["IRVEP-SURV-2027", "STAGE_2_RESPONSE", "STAGE_1_MONITORING", "ACTIVE_2027", "DRAFT_2026"]),
        (ops_p, ["IRVEP-SYS-2026", "ARS-01", "CHRONIC_HIGH", "FIELD_PORTABLE", "REGIONAL_LAB"]),
        (dis_p, ["IRVEP-FLEET-2026-10", "Jan-Oct 2026", "28 temperature-controlled"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must:
                chk(tok in txt, f"PDF missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned:
                chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # 4. Golden Workbook Calc recalculation + PPTX audit
    chk(os.path.isfile(GOLDEN_XLSX) and os.path.isfile(GOLDEN_PPTX), "Golden deliverables missing")
    with tempfile.TemporaryDirectory(prefix="calc_ag3_") as tmpc:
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
        chk(n_form >= 80, f"Expected >= 80 live formulas, got {n_form}")
        ws1c = wb_c["00_Triage_Decision"]
        for idx, d in enumerate(fig["ranked_districts"]):
            r = 6 + idx
            chk(ws1c.cell(r, 2).value == d, f"Sheet1 row {r} district mismatch")
            chk(abs(float(ws1c.cell(r, 8).value) - fig["districts"][d]["total_anomaly_index"]) < 0.02, f"Sheet1 total mismatch {d}")
            chk(ws1c.cell(r, 11).value == fig["districts"][d]["designation"], f"Sheet1 call mismatch {d}")

        # Verify PPTX renders cleanly via LibreOffice -> PDF with 6 slides and zero em/en dashes
        prs = Presentation(GOLDEN_PPTX)
        chk(len(prs.slides) == 6, f"Expected 6 PPTX slides, got {len(prs.slides)}")
        slide_text = "\n".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        chk("BEIR-VIS" in slide_text and "NORT-POR" in slide_text and "CENT-COI" in slide_text, "PPTX missing Stage 2 districts")
        chk("\u2014" not in slide_text and "\u2013" not in slide_text, "Em/en dash in PPTX")
        subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", tmpc, GOLDEN_PPTX], check=True, capture_output=True)
        pptx_pdf = os.path.join(tmpc, os.path.basename(GOLDEN_PPTX).replace(".pptx", ".pdf"))
        chk(os.path.isfile(pptx_pdf) and len(PdfReader(pptx_pdf).pages) == 6, "PPTX PDF render failed or wrong page count")

    print(f"CHECKS PASS ({n_chk} assertions, {n_form} Calc-verified formulas, 6 PPTX slides rendered, 0 errors).")


if __name__ == "__main__":
    run_checks()
