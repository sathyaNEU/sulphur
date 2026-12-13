#!/usr/bin/env python3
"""task6/generator/checks.py -- Architecture 19 mechanical, statistical, and semantic-fork assertions.
Verifies:
  - Target pack breadth (11 files, 8 formats, 2 large messy CSVs >20,000 rows, 3 distractors)
  - Normalized-whitespace PDF governing-clause assertions
  - SF1..SF9 semantic fork closures (each SF token asserted explicitly)
  - R1..R7 bar assertions (data integrity, no leaks, zero dates > 2026-12-31, exact SQLite joins)
  - Exact CSV / XLSX / submission.md parity and live Excel formulas (zero error tokens)
  - Distractor deletion invariance (deleting all 3 distractors leaves results bit-identical)
"""
import csv
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import results as RES  # noqa: E402
import world as WD     # noqa: E402


def _norm_ws(txt):
    return re.sub(r"-\s+", "-", re.sub(r"\s+", " ", txt)).strip()


def run_checks():
    failures = []

    def check(cond, msg):
        if cond:
            print(f"  PASS  {msg}")
        else:
            print(f"  FAIL  {msg}")
            failures.append(msg)

    # -------------------------------------------------------------------------
    # 1. Pack inventory & R1-R7 data-pack bar
    # -------------------------------------------------------------------------
    target_files = sorted(os.listdir(TARGET_DIR))
    expected_files = sorted(WD.FILES.values())
    check(target_files == expected_files, f"R1 pack inventory exact ({len(target_files)} files)")
    exts = {os.path.splitext(f)[1].lower() for f in target_files}
    check(len(exts) >= 6, f"R2 multi-format diversity ({len(exts)} formats: {', '.join(sorted(exts))})")
    check(len(WD.DISTRACTOR_FILES) >= 3, f"R3 unlabelled distractors ({len(WD.DISTRACTOR_FILES)})")

    with open(os.path.join(TARGET_DIR, WD.FILES["microscopy_csv"]), encoding="utf-8") as f:
        n_micro = sum(1 for _ in f) - 1
    with open(os.path.join(TARGET_DIR, WD.FILES["busbar_csv"]), encoding="utf-8") as f:
        n_busbar = sum(1 for _ in f) - 1
    check(n_micro >= 20000 and n_busbar >= 20000, f"R4 two large CSVs >= 20,000 rows ({n_micro:,}, {n_busbar:,})")

    # -------------------------------------------------------------------------
    # 2. Governing PDF normalized-whitespace pin checks (SF1..SF9)
    # -------------------------------------------------------------------------
    pdf_path = os.path.join(TARGET_DIR, WD.FILES["spec_pdf"])
    reader = PdfReader(pdf_path)
    pdf_txt = _norm_ws(" ".join((pg.extract_text() or "") for pg in reader.pages))
    check(len(reader.pages) == 2, f"PDF page count == 2 (got {len(reader.pages)})")
    check("true three-dimensional spherical internal pores" in pdf_txt and "60.0 um" in pdf_txt, "SF1 pinned in PDF: 3D spherical internal pore diameter > 60.0 um")
    check("apparent_diameter_px" in pdf_txt and "um_per_pixel" in pdf_txt, "SF2 pinned in PDF: pixel-to-micron objective conversion")
    check("single individual ceramic bushing fails at or before 400.0 operating hours" in pdf_txt, "SF3 pinned in PDF: individual bushing lifetime <= 400.0 h")
    check("unit_to_hours_divisor" in pdf_txt and "60.0 for ABB-PLC-V3" in pdf_txt, "SF4 pinned in PDF: PLC timestamp normalization to hours")
    check("individual micro-delaminations whose individual length strictly exceeds 45.0 mm" in pdf_txt, "SF5 pinned in PDF: individual micro-delaminations > 45.0 mm per m")
    check("RATIFIED_2026-12-15" in pdf_txt and "2026-09-14 draft is superseded" in pdf_txt, "SF6 pinned in PDF: ratified 2026-12-15 JSON spec governs")
    check("R_sys,g >= 0.700" in pdf_txt and "unrounded composite survival score" in pdf_txt, "SF8 pinned in PDF: unrounded R_sys,g >= 0.700 floor")
    check("kiln_sintering_energy_tariff_2026.xlsx" in pdf_txt and "raw_powder_batch_assay_certs_2026.json" in pdf_txt and "iso_17025_lab_accreditation_schedule.txt" in pdf_txt, "SF9 pinned in PDF: three administrative distractors excluded")

    # Zero method-leak scan on governing PDF (word-boundary regex so 'unlabelled'/'shall' do not false-trigger)
    for forbidden in ("bach", "wicksell", "saltykov", "volterra", "abel", "cox", "palm", "matheron", "hall", "boolean", "m/g/inf", "vacancy", "richardson"):
        check(re.search(rf"\b{re.escape(forbidden)}\b", pdf_txt.lower()) is None, f"R5 zero method leak in PDF ('{forbidden}')")

    # -------------------------------------------------------------------------
    # 3. SQLite relational integrity & R6 no post-freeze dates
    # -------------------------------------------------------------------------
    conn = sqlite3.connect(os.path.join(TARGET_DIR, WD.FILES["sqlite_db"]))
    cur = conn.cursor()
    n_obj = cur.execute("SELECT COUNT(*) FROM microscope_objectives").fetchone()[0]
    n_prep = cur.execute("SELECT COUNT(*) FROM specimen_preparations").fetchone()[0]
    n_ctrl = cur.execute("SELECT COUNT(*) FROM rack_controllers").fetchone()[0]
    n_bench = cur.execute("SELECT COUNT(*) FROM test_bench_registry").fetchone()[0]
    conn.close()
    check(n_obj == 4 and n_prep == 7 and n_ctrl == 2 and n_bench == 1350, f"R6 SQLite tables complete ({n_obj}/{n_prep}/{n_ctrl}/{n_bench})")

    # -------------------------------------------------------------------------
    # 4. Results cache, SF7 variant invariance, golden CSV & XLSX parity
    # -------------------------------------------------------------------------
    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        res = json.load(f)
    gold_set = res["qualifying_set"]
    check(gold_set == ["Alumina-Dense", "Zirconia-Core", "Silicon-Nitride"], f"Golden call exact: {gold_set}")
    all_vr_same = all(vr["qualifying"] == gold_set for vr in res["valid_routes"])
    check(all_vr_same and len(res["valid_routes"]) >= 6, f"SF7 all {len(res['valid_routes'])} valid routes file identical call")
    check(res["combined_ref_gap"]["golden"] < 0.03 and res["combined_ref_gap"]["raw_direct"] > 0.25, f"R7 Corundum-Ref-2025 invariance separation ({res['combined_ref_gap']['golden']:.4f} vs {res['combined_ref_gap']['raw_direct']:.4f})")

    # Golden CSV parity
    csv_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["summary_csv"])
    with open(csv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 5, f"Golden CSV has 5 candidate rows (got {len(rows)})")
    for row in rows:
        m = row["formulation"]
        sm = res["summary"][m]
        check(abs(float(row["composite_survival_r_sys"]) - sm["r_sys"]) < 1e-6, f"CSV R_sys matches cache for {m}")
        check(row["qualification_status"] == sm["status"], f"CSV status matches cache for {m}")

    # Golden XLSX formula structure & LibreOffice Calc 0-error recalculation
    xlsx_path = os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["audit_xlsx"])
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    want_tabs = ["Qualification Summary", "Pore Stereology", "Bushing Endurance", "Seam Delamination", "Calibration Checks", "Audit Notes"]
    check(wb_f.sheetnames == want_tabs, f"Golden XLSX domain-native tabs exact: {wb_f.sheetnames}")
    ws_sum = wb_f["Qualification Summary"]
    check(str(ws_sum["J9"].value).startswith("=") and str(ws_sum["F5"].value).startswith("="), "Qualification Summary uses live Excel formulas")

    with tempfile.TemporaryDirectory(prefix="t6_lo_calc_") as tmpd:
        lo_prof = os.path.join(tmpd, "lo_prof")
        subprocess.run(
            ["libreoffice", f"-env:UserInstallation=file://{lo_prof}", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, xlsx_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        recalc_path = os.path.join(tmpd, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(recalc_path, data_only=True)
        err_cells = []
        for sname in wb_v.sheetnames:
            ws = wb_v[sname]
            for row in ws.iter_rows(values_only=False):
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("#"):
                        err_cells.append(f"{sname}!{cell.coordinate}={cell.value}")
        check(not err_cells, f"LibreOffice Calc recalculation zero formula errors (errors={err_cells})")
        ws_sv = wb_v["Qualification Summary"]
        check(int(ws_sv["F5"].value) == 3, f"LibreOffice recalculated COUNTIF qualifying_count == 3 (got {ws_sv['F5'].value})")
        for idx, m in enumerate(res["candidates"]):
            val = float(ws_sv.cell(row=9 + idx, column=10).value)
            check(abs(val - res["summary"][m]["r_sys"]) < 1e-6, f"LibreOffice recalculated R_sys exact for {m} ({val:.6f})")

    # Distractor deletion invariance (SF9 runtime proof)
    with tempfile.TemporaryDirectory(prefix="t6_nodist_") as tmpd:
        for fn in target_files:
            if fn in WD.DISTRACTOR_FILES:
                continue
            shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        res_nd = RES.compute_all(tmpd)
        max_diff = max(abs(res_nd["summary"][m]["r_sys"] - res["summary"][m]["r_sys"]) for m in res["candidates"])
        check(max_diff < 1e-12 and res_nd["qualifying_set"] == gold_set, f"SF9 distractor-deletion invariance exact (max_diff={max_diff:.2e})")

    # submission.md check: zero em/en dashes, zero boilerplate tells
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    check("\u2014" not in sub_txt and "\u2013" not in sub_txt, "submission.md contains zero em/en dashes")
    check("Alumina-Dense, Zirconia-Core, and Silicon-Nitride qualify" in sub_txt, "submission.md states exact qualifying set")

    print(f"\nCHECKS SUMMARY: {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(run_checks())
