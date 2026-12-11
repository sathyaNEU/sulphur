#!/usr/bin/env python3
"""Full assertion suite for ag_task11 v3: core parity, R1-R7 bar, SF1-SF8 forks, 3-extractor PDFs, Calc XLSX + 6-slide PPTX."""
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
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "solterra_2027_campaign_eval_model.xlsx")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "solterra_2027_brand_board_deck.pptx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
DISTRACTORS = {
    "solt_roastery_safety_review_2026.pdf",
    "warehouse_forklift_service_2026.csv",
    "office_catering_invoices_2026.xlsx",
}


def _extract_pdf_3ways(path: str):
    out = []
    out.append(("pypdf", "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)))
    with pdfplumber.open(path) as pdf:
        out.append(("pdfplumber", "\n".join(p.extract_text() or "" for p in pdf.pages)))
    res = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, check=True)
    out.append(("pdftotext", res.stdout))
    return out


def run_checks() -> None:
    n_chk = 0

    def chk(cond, msg):
        nonlocal n_chk
        n_chk += 1
        assert cond, msg

    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    res = analysis.run_analysis(TARGET_DIR)
    ctrl = fig["controls"]
    rt = fig["routes"]
    rg = fig["regions"]
    order = fig["auth_regions"] + fig["hold_regions"]

    # 1. Core parity check against generator/core.py
    d1, d2, d3 = core.generate_step1_data(), core.generate_step2_data(), core.generate_step3_data()
    c1, c2, c3 = core.solve_step1(d1), core.solve_step2(d2), core.solve_step3(d3)
    for r in core.REGIONS:
        chk(abs(rg[r]["s1_c1"] - c1["golden"][r]) < 0.15, f"S1 core drift {r}: {rg[r]['s1_c1']} vs {c1['golden'][r]}")
        chk(abs(rg[r]["s2_c2"] - c2["golden"][r]) < 0.15, f"S2 core drift {r}: {rg[r]['s2_c2']} vs {c2['golden'][r]}")
        chk(abs(rg[r]["s3_c3"] - c3["golden"][r]) < 0.15, f"S3 core drift {r}: {rg[r]['s3_c3']} vs {c3['golden'][r]}")

    # 2. Bar R1-R7
    chk(ctrl["s1_slash_dates"] > 1200 and ctrl["s2_slash_dates"] > 1600 and ctrl["s3_slash_dates"] > 6000, f"R1 slash dates low: {ctrl}")
    chk(ctrl["s1_legacy_mapped"] > 1800 and ctrl["s2_legacy_mapped"] > 2400, f"R1 legacy codes low: {ctrl}")
    chk(ctrl["s1_dups_dropped"] == 120 and ctrl["s2_dups_dropped"] == 160 and ctrl["s3_dups_dropped"] == 220, f"Dup counts mismatch: {ctrl}")
    for st_l, r, bk, rk in [("S1", "BARC-CAT", "s1_band", "s1"), ("S2", "VALE-LEV", "s2_band", "s2"), ("S3", "SEVI-AND", "s3_band", "s3")]:
        lo, hi = rg[r][bk]
        for rnm in ("direct", "rigorous"):
            val = rt[rnm][rk][r]
            chk(not (lo <= val <= hi), f"R3 hurried {rnm} inside {st_l} band on {r}: {val} in [{lo},{hi}]")
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 15, f"R4 expected 15 files, got {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad name {fn}")
    for dk in ("drop_S1", "drop_S2", "drop_S3"):
        chk(rt[dk]["tiers"] != rt["golden"]["tiers"], f"R5 single stump drop did not flip call on {dk}")

    # SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8
    chk(fig["line_eurk"] == 180.0 and fig["min_clearance_eurk"] >= 15.0, "SF1 threshold clearance fail")
    for r in core.REGIONS:
        rec = rg[r]
        chk(abs(rec["s1_c1"] + rec["s2_c2"] + rec["s3_c3"] - rec["total_eurk"]) < 1e-3, f"SF2 sum fail {r}")
    chk(ctrl["active_regions"] == 6 and fig["r1_controls"]["drafts_dropped_total"] >= 10, f"SF3 draft filter fail: {ctrl}")
    chk(fig["n_s1_variants"] == 14 and fig["n_s2_variants"] == 14 and fig["n_s3_variants"] == 14, "SF4/SF5/SF6 variant counts fail")
    chk(fig["cartesian"]["n_flips"] == 0 and fig["cartesian"]["n_combos"] == 2744, f"SF4-SF6 Cartesian fail: {fig['cartesian']}")
    chk(ctrl["s1_clean_rows"] == 6480 and ctrl["s2_clean_rows"] == 8424 and ctrl["s3_clean_rows"] == 30000, f"SF7 clean row counts fail: {ctrl}")

    # SF8: Distractor deletion invariance
    with tempfile.TemporaryDirectory(prefix="dist_ag11_") as tmpd:
        for fn in os.listdir(TARGET_DIR):
            if fn in DISTRACTORS:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nd = analysis.run_analysis(tmpd)
        chk(res_nd["routes"]["golden"]["tiers"] == res["routes"]["golden"]["tiers"], "SF8 distractor deletion changed call")
        for r in core.REGIONS:
            chk(abs(res_nd["regions"][r]["total_eurk"] - res["regions"][r]["total_eurk"]) < 1e-9, f"SF8 distractor changed {r}")

    # 3. 3-Extractor PDF checks
    std_p = os.path.join(TARGET_DIR, "SOLT_Brand_Campaign_Standard_2027.pdf")
    man_p = os.path.join(TARGET_DIR, "SOLT_Commercial_Analytics_Manual_2026.pdf")
    dis_p = os.path.join(TARGET_DIR, "solt_roastery_safety_review_2026.pdf")
    banned = [
        "goodman-bacon", "callaway", "sun-abraham", "twfe", "difference-in-differences",
        "elasticity matrix", "cross-price", "gaussian-mixture", "prior-shift", "bbse",
        "saerens", "solterra_2027_campaign_eval_model",
    ]
    for pdf_p, must in [
        (std_p, ["SOLT-MKT-2027", "AUTHORIZE_ROLLOUT", "HOLD_CAMPAIGN", "ACTIVE_2027", "DRAFT_2026", "180"]),
        (man_p, ["SOLT-OPS-2026-12", "ES-R1", "BUNDLE_TRIAL_2026", "UNLABELLED"]),
        (dis_p, ["FAC-EHS-2026-10", "Jan-Oct 2026", "109"]),
    ]:
        for ename, txt in _extract_pdf_3ways(pdf_p):
            for tok in must:
                chk(tok in txt, f"PDF missing '{tok}' via {ename} in {os.path.basename(pdf_p)}")
            low = txt.lower()
            for bad in banned:
                chk(bad not in low, f"PDF leak '{bad}' via {ename} in {os.path.basename(pdf_p)}")
            chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash in {os.path.basename(pdf_p)}")

    # 4. Golden Calc-verified XLSX + LibreOffice PDF-rendered PPTX audit
    chk(os.path.isfile(GOLDEN_XLSX) and os.path.isfile(GOLDEN_PPTX), "Golden deliverables missing")
    wb_cached = openpyxl.load_workbook(GOLDEN_XLSX, data_only=True)
    wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
    n_cached = 0
    for sn in wb_f.sheetnames:
        for rc, rf in zip(wb_cached[sn].iter_rows(values_only=True), wb_f[sn].iter_rows(values_only=True)):
            for vc, vf in zip(rc, rf):
                if isinstance(vf, str) and vf.startswith("="):
                    n_cached += 1
                    chk(vc is not None, f"Null cached formula value in {sn}: {vf}")
                    chk(not (isinstance(vc, str) and vc.startswith("#")), f"Cached formula error {vc} in {sn}: {vf}")
    chk(n_cached >= 150, f"Expected >= 150 cached formulas, got {n_cached}")

    with tempfile.TemporaryDirectory(prefix="calc_ag11_") as tmpc:
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpc, GOLDEN_XLSX], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(tmpc, os.path.basename(GOLDEN_XLSX)), data_only=True)
        n_form = 0
        for sn in wb_c.sheetnames:
            for rc, rf in zip(wb_c[sn].iter_rows(values_only=True), wb_f[sn].iter_rows(values_only=True)):
                for vc, vf in zip(rc, rf):
                    if isinstance(vf, str) and vf.startswith("="):
                        n_form += 1
                        chk(vc is not None, f"Calc None in {sn}: {vf}")
                        chk(not (isinstance(vc, str) and vc.startswith("#")), f"Calc error {vc} in {sn}: {vf}")
        ws1c = wb_c["00_Rollout_Summary"]
        for idx, r in enumerate(order):
            row_i = 6 + idx
            chk(ws1c.cell(row_i, 2).value == r, f"Sheet1 row {row_i} region mismatch")
            chk(abs(float(ws1c.cell(row_i, 5).value) - rg[r]["s1_c1"]) < 0.03, f"Sheet1 C1 mismatch {r}")
            chk(abs(float(ws1c.cell(row_i, 6).value) - rg[r]["s2_c2"]) < 0.03, f"Sheet1 C2 mismatch {r}")
            chk(abs(float(ws1c.cell(row_i, 7).value) - rg[r]["s3_c3"]) < 0.03, f"Sheet1 C3 mismatch {r}")
            chk(abs(float(ws1c.cell(row_i, 8).value) - rg[r]["total_eurk"]) < 0.03, f"Sheet1 Total mismatch {r}")
            chk(ws1c.cell(row_i, 11).value == rg[r]["tier"], f"Sheet1 Call mismatch {r}")

        prs = Presentation(GOLDEN_PPTX)
        chk(len(prs.slides) == 6, f"Expected 6 PPTX slides, got {len(prs.slides)}")
        slide_text = "\n".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        for r in fig["auth_regions"]:
            chk(r in slide_text, f"PPTX missing authorized region {r}")
        chk("\u2014" not in slide_text and "\u2013" not in slide_text, "Em/en dash in PPTX")
        subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", tmpc, GOLDEN_PPTX], check=True, capture_output=True)
        pptx_pdf = os.path.join(tmpc, os.path.basename(GOLDEN_PPTX).replace(".pptx", ".pdf"))
        chk(os.path.isfile(pptx_pdf) and len(PdfReader(pptx_pdf).pages) == 6, "PPTX PDF render failed or wrong page count")

    print(f"CHECKS PASS ({n_chk} assertions, {n_form} Calc-verified formulas, 0 null cached values, 6 PPTX slides rendered, 0 errors).")


if __name__ == "__main__":
    run_checks()
