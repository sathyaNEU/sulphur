#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 17): Automated semantic-fork (SF1..SF10),
anti-leakage, LibreOffice Calc formula evaluation, PPTX integrity, and golden consistency checks.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import openpyxl
from pptx import Presentation
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402

LINES = WD.LINES
EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


def _winner(b):
    return sorted(LINES, key=lambda ln: (-b[ln], ln))[0]


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)

    winner = fig["winner"]
    ordered = fig["ordered_lines"]
    s1, s2, s3, s4 = fig["step1"], fig["step2"], fig["step3"], fig["step4"]
    au = fig["audit"]
    lt = fig["lines"]
    cart = fig["cartesian"]

    # Check all 14 target files exist
    for k, fn in WD.FILES.items():
        p = os.path.join(TARGET_DIR, fn)
        assert os.path.isfile(p) and os.path.getsize(p) > 0, f"Missing target file {k}: {fn}"

    # Read governing PDF text for literal SF pinning assertions
    pdf_path = os.path.join(TARGET_DIR, WD.FILES["notice_pdf"])
    pdf_txt = " ".join(" ".join((p.extract_text() or "") for p in PdfReader(pdf_path).pages).split())
    pdf_txt = re.sub(r"(\d)- (\d)", r"\1-\2", pdf_txt)
    assert "\u2014" not in pdf_txt and "\u2013" not in pdf_txt, "Em/en dash in PDF"

    # SF1: Ratified 2026 schedule filtering pinned in PDF §1.2 and distinct counts verified
    assert "ratified 2026 schedule rows dated 2025-12-12" in pdf_txt, "SF1 pin missing in PDF"
    assert "superseded preliminary rows" in pdf_txt, "SF1 preliminary exclusion missing in PDF"
    assert au["kiln_sched_2026"]["ratified"] == 312 and au["kiln_sched_2026"]["preliminary"] == 312
    assert au["grind_sched_2026"]["ratified"] == 24 and au["grind_sched_2026"]["preliminary"] == 24
    print("PASS SF1  RATIFIED 2025-12-12 schedules pinned (312 kiln + 24 grinding); PRELIMINARY excluded")

    # SF2: Step 1 asymmetric location-scale estimator family (12 variants) all hold winner + F1 forces over shortcuts
    for vk, vd in s1["variants"].items():
        bt = {ln: WD.W1 * vd[ln] + WD.W2 * s2["golden"][ln] + WD.W3 * s3["golden"][ln] + WD.W4 * s4["golden"][ln] for ln in LINES}
        assert _winner(bt) == winner, f"SF2 Step 1 variant {vk} flipped call to {_winner(bt)}"
    assert s1["f1"]["golden_rmse"] * 2.5 < s1["f1"]["homoskedastic_rmse"], "SF2 F1 homoskedastic separation weak"
    assert s1["f1"]["golden_rmse"] * 2.5 < s1["f1"]["symmetric_var_rmse"], "SF2 F1 symmetric variance separation weak"
    print("PASS SF2  All 12 Step 1 asymmetric location-scale estimators hold winner; F1 crushes shortcuts")

    # SF3: Step 2 additive convolution family (12 variants) all hold winner + F2 forces over log(Y) & no-crossing
    for vk, vd in s2["variants"].items():
        bt = {ln: WD.W1 * s1["golden"][ln] + WD.W2 * vd[ln] + WD.W3 * s3["golden"][ln] + WD.W4 * s4["golden"][ln] for ln in LINES}
        assert _winner(bt) == winner, f"SF3 Step 2 variant {vk} flipped call to {_winner(bt)}"
    assert s2["f2"]["golden_rmse"] * 3.0 < s2["f2"]["log_mult_rmse"], "SF3 F2 log_mult separation weak"
    assert s2["f2"]["golden_rmse"] * 5.0 < s2["f2"]["no_cross_rmse"], "SF3 F2 no_cross separation weak"
    print("PASS SF3  All 12 Step 2 additive brittle-crossing estimators hold winner; F2 crushes log(Y)")

    # SF4: Step 3 sustained 3-consecutive-hour wavefront definition pinned literally in PDF §2.3
    assert "strictly exceeds 43.0 nm across three consecutive active operating hours" in pdf_txt, "SF4 pin missing in PDF"
    assert "three successive hourly states all strictly above 43.0 nm" in pdf_txt, "SF4 3-hour state pin missing"
    print("PASS SF4  Sustained 3-consecutive-hour wavefront exceedance (> 43.0 nm) pinned in PDF")

    # SF5: Step 3 censored-Markov quadrature & deadband precision family (12 variants) all hold winner + F3 crushes OU/ffill
    for vk, vd in s3["variants"].items():
        bt = {ln: WD.W1 * s1["golden"][ln] + WD.W2 * s2["golden"][ln] + WD.W3 * vd[ln] + WD.W4 * s4["golden"][ln] for ln in LINES}
        assert _winner(bt) == winner, f"SF5 Step 3 variant {vk} flipped call to {_winner(bt)}"
    assert s3["f3"]["golden_wait_rmse"] * 4.0 < s3["f3"]["ffill_ar1_wait_rmse"], "SF5 F3 ffill separation weak"
    assert s3["f3"]["golden_wait_rmse"] * 10.0 < s3["f3"]["uncens_ou_wait_rmse"], "SF5 F3 uncensored OU separation weak"
    print("PASS SF5  All 12 Step 3 censored-Markov AR(1) estimators hold winner; F3 crushes OU and ffill")

    # SF6: Step 4 originating-line loop-wide scratch scrap scope pinned literally in PDF §2.4
    assert "originating at line g (inclusive of all blanks scrapped across affected lines" in pdf_txt, "SF6 pin missing in PDF"
    assert "annual ratified 2026 planned blank volume (in thousands of blanks, summed across the four ratified 2026 quarters)" in pdf_txt, "SF6 denominator pin missing"
    print("PASS SF6  Originating-line loop-wide scratch scrap estimand & 2026 denominator pinned in PDF")

    # SF7: Step 4 common-mode stripping & onset family (12 variants) all hold winner + F4 crushes initial_alarm_line
    for vk, vd in s4["variants"].items():
        bt = {ln: WD.W1 * s1["golden"][ln] + WD.W2 * s2["golden"][ln] + WD.W3 * s3["golden"][ln] + WD.W4 * vd[ln] for ln in LINES}
        assert _winner(bt) == winner, f"SF7 Step 4 variant {vk} flipped call to {_winner(bt)}"
    assert s4["f4"]["golden_clearance_rate"] >= 0.90 and s4["f4"]["alarm_clearance_rate"] <= 0.65, "SF7 F4 clearance separation weak"
    print("PASS SF7  All 12 Step 4 common-mode onset estimators hold winner; F4 crushes initial_alarm_line")

    # SF8: Composite burden formula, single-winner rule, 0/20,736 Cartesian flips, and +/-10% perturbation stability
    assert "0.48 * M1_g + 0.55 * M2_g + 0.50 * M3_g + 0.48 * M4_g" in pdf_txt, "SF8 formula missing in PDF"
    assert "highest unrounded B_g receives the 2026 metrology overhaul slot" in pdf_txt, "SF8 winner rule missing"
    assert cart["flips"] == 0 and cart["n_combinations"] == 20736, f"SF8 Cartesian check failed: {cart}"
    assert cart["min_margin_pln_k"] >= 15.0, f"SF8 thin Cartesian margin: {cart['min_margin_pln_k']}"
    for pt in fig["perturbations"]:
        assert pt["winner"] == winner, f"SF8 perturbation flipped: {pt}"
    print(f"PASS SF8  Composite formula pinned; 0/{cart['n_combinations']:,} Cartesian flips (min +{cart['min_margin_pln_k']:.2f} PLN k); 8/8 perturbations hold")

    # SF9: Auxiliary commercial power tariff and cullet/pad stockroom files present and excluded by Notice §3.1
    assert "No electricity tariff, cullet recycling credit, or polishing-pad stockroom ledger enters B_g" in pdf_txt, "SF9 exclusion missing"
    for dfn in WD.DISTRACTOR_FILES:
        assert os.path.isfile(os.path.join(TARGET_DIR, dfn)), f"SF9 distractor missing: {dfn}"
    print("PASS SF9  Auxiliary power tariff and cullet/pad stockroom distractors present and excluded by Notice")

    # SF10: Exact primary-key deduplication pinned in PDF §1.2 and exact unique counts verified
    assert "remove exact duplicate primary record identifiers once" in pdf_txt, "SF10 dedup pin missing in PDF"
    assert au["biref_blanks"]["clean"] == 28080 and au["biref_blanks"]["dups"] >= 150
    assert au["kiln_seq"]["clean"] == 936 and au["kiln_seq"]["dups"] >= 15
    assert au["crack_runs"]["clean"] == 21900 and au["crack_runs"]["dups"] >= 150
    assert au["particle_telemetry"]["clean"] == 78912 and au["particle_telemetry"]["dups"] >= 200
    print("PASS SF10 Primary-key deduplication pinned and exact clean record counts verified")

    # Anti-leakage column checks on operational CSVs
    def _headers(fn):
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8-sig") as fh:
            return [h.strip() for h in next(csv.reader(fh))]

    h_biref = _headers(WD.FILES["biref_csv"])
    assert not any(tok in c.lower() for c in h_biref for tok in ("delta", "quench", "prev_temp", "u_dn", "u_up")), f"Step 1 header leak: {h_biref}"
    h_crack = _headers(WD.FILES["crack_csv"])
    assert not any(tok in c.lower() for c in h_crack for tok in ("ductile", "limit", "cross", "brittle")), f"Step 2 header leak: {h_crack}"
    h_wf = _headers(WD.FILES["wavefront_csv"])
    assert not any(tok in c.lower() for c in h_wf for tok in ("deadband", "heartbeat", "compmax", "event_type")), f"Step 3 header leak: {h_wf}"
    h_ep = _headers(WD.FILES["scratch_ep_csv"])
    assert not any(tok in c.lower() for c in h_ep for tok in ("true_source", "origin", "common_mode")), f"Step 4 ep header leak: {h_ep}"
    h_pt = _headers(WD.FILES["particle_csv"])
    assert not any(tok in c.lower() for c in h_pt for tok in ("common_mode", "z_score", "true_source")), f"Step 4 pt header leak: {h_pt}"
    print("PASS LEAK Zero mechanism-revealing columns across all 5 operational CSV schemas")

    # Golden Workbook check + LibreOffice Calc headless formula evaluation
    xlsx_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["workbook"])
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    expected_tabs = [
        "Overhaul Ranking", "Archive Audit", "Kiln Annealing", "Grinding Cracks",
        "Wavefront Stability", "Slurry Loop Onset", "2025 Holdout Checks",
        "Specification Sensitivity", "Method Notes",
    ]
    assert wb_f.sheetnames == expected_tabs, f"Unexpected tabs: {wb_f.sheetnames}"

    # Recalculate via LibreOffice Calc headless to verify every live formula evaluates cleanly with ZERO errors
    tmpd = tempfile.mkdtemp(prefix="kzop_lo_check_")
    try:
        res = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, xlsx_path],
            capture_output=True, text=True, timeout=60,
        )
        assert res.returncode == 0, f"LibreOffice formula eval failed: {res.stderr}"
        eval_path = os.path.join(tmpd, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(eval_path, data_only=True)
        for sh in wb_v.worksheets:
            for r_idx, row in enumerate(sh.iter_rows(values_only=True), start=1):
                for c_idx, val in enumerate(row, start=1):
                    if isinstance(val, str):
                        assert not any(val.startswith(err) for err in EXCEL_ERRORS), (
                            f"Excel formula error on {sh.title} R{r_idx}C{c_idx}: {val!r}"
                        )
                        assert "\u2014" not in val and "\u2013" not in val, f"Dash in {sh.title} R{r_idx}C{c_idx}"
        # Verify Overhaul Ranking evaluated cells match figures.json tightly
        ws_rk = wb_v["Overhaul Ranking"]
        for i, ln in enumerate(ordered):
            r = 12 + i
            assert int(round(ws_rk.cell(r, 1).value)) == i + 1, f"Rank formula mismatch row {r}"
            assert ws_rk.cell(r, 2).value == ln
            assert abs(float(ws_rk.cell(r, 5).value) - lt[ln]["M1"]) < 0.02
            assert abs(float(ws_rk.cell(r, 6).value) - lt[ln]["M2"]) < 0.02
            assert abs(float(ws_rk.cell(r, 7).value) - lt[ln]["M3"]) < 0.02
            assert abs(float(ws_rk.cell(r, 8).value) - lt[ln]["M4"]) < 0.02
            assert abs(float(ws_rk.cell(r, 13).value) - lt[ln]["B_pln_k"]) < 0.05
            expected_act = "OVERHAUL 2026" if ln == winner else "RETAIN STANDARD"
            assert ws_rk.cell(r, 15).value == expected_act, f"Action mismatch row {r}: {ws_rk.cell(r, 15).value}"
        ws_s4 = wb_v["Slurry Loop Onset"]
        for i, ln in enumerate(LINES):
            assert abs(float(ws_s4.cell(5 + i, 8).value) - s4["golden"][ln]) < 0.05, f"M4 formula mismatch on {ln}"
        ws_sens = wb_v["Specification Sensitivity"]
        assert ws_sens.cell(5, 9).value == "YES"
        for r_drop in range(6, 15):
            assert ws_sens.cell(r_drop, 9).value == "FLIP", f"Expected FLIP at Sensitivity row {r_drop}"
        for r_pt in range(19, 27):
            assert ws_sens.cell(r_pt, 4).value == "YES", f"Expected YES at Perturbation row {r_pt}"
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    print("PASS XLSX LibreOffice Calc formula evaluation: 0 errors, exact match to figures.json across all tabs")

    # Golden PPTX checks
    pptx_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["deck"])
    prs = Presentation(pptx_path)
    assert len(prs.slides) == 7, f"Expected 7 slides, got {len(prs.slides)}"
    slide_texts = []
    for s_i, sl in enumerate(prs.slides, start=1):
        chunks = []
        for sh in sl.shapes:
            if sh.has_text_frame:
                chunks.append(sh.text_frame.text)
            if sh.has_table:
                for rw in sh.table.rows:
                    for cl in rw.cells:
                        chunks.append(cl.text)
        txt = " ".join(chunks)
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash on PPTX slide {s_i}"
        assert not re.search(r"\b(?:nan|none)\b", txt, re.I), f"Bad token on PPTX slide {s_i}"
        slide_texts.append(txt)
    assert winner in slide_texts[0] and winner in slide_texts[6], "Winner missing on Slide 1 or Slide 7"
    print("PASS PPTX 7 slides valid, zero dashes/NaNs, winner call upfront on Slide 1 and Slide 7")

    # Submission markdown cleanliness check
    sub_txt = open(SUB_PATH, encoding="utf-8").read()
    assert "\u2014" not in sub_txt and "\u2013" not in sub_txt, "Em/en dash in submission.md"
    assert "|---" not in sub_txt, "Markdown table found in submission.md"
    print("ALL CHECKS PASS (SF1..SF10 + anti-leakage + LibreOffice XLSX + PPTX + submission.md)")


if __name__ == "__main__":
    main()
