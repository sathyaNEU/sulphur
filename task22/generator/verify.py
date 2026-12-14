#!/usr/bin/env python3
"""verify.py: Zero-shared-code independent verifier for task22 Architecture 18.

Does NOT import core.py, world.py, analysis.py, goldens.py, or writeup.py.
Extracts target.zip and golden.zip independently, recalculates the golden workbook
via LibreOffice headless, and verifies all deliverables, formulas, and submission.md.
"""
from __future__ import annotations

import csv
import json
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import openpyxl
from pptx import Presentation

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent

ERR_TOKENS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


def assert_eq(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"VERIFY FAIL: {msg}")


def run_verify() -> int:
    tzip = TASK_DIR / "target.zip"
    gzip = TASK_DIR / "golden.zip"
    sub_path = TASK_DIR / "submission.md"
    prompt_path = TASK_DIR / "prompt.txt"

    assert_eq(tzip.exists(), "target.zip missing")
    assert_eq(gzip.exists(), "golden.zip missing")
    assert_eq(sub_path.exists(), "submission.md missing")
    assert_eq(prompt_path.exists(), "prompt.txt missing")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        t_out = tmp / "target_extract"
        g_out = tmp / "golden_extract"
        t_out.mkdir()
        g_out.mkdir()

        with zipfile.ZipFile(tzip) as zf:
            zf.extractall(t_out)
        with zipfile.ZipFile(gzip) as zf:
            zf.extractall(g_out)

        # Locate extracted target root (handles prefix='target/')
        t_root = t_out / "target" if (t_out / "target").is_dir() else t_out
        t_files = sorted(p.name for p in t_root.iterdir() if p.is_file())
        assert_eq(len(t_files) == 12, f"Expected 12 target files, got {len(t_files)}: {t_files}")

        # 1. Independently verify target archive structures
        conn = sqlite3.connect(t_root / "wcgl_network_assets.sqlite")
        assert_eq(conn.execute("SELECT COUNT(*) FROM feeders").fetchone()[0] == 240, "feeders != 240")
        assert_eq(conn.execute("SELECT COUNT(*) FROM substations").fetchone()[0] == 240, "substations != 240")
        assert_eq(conn.execute("SELECT COUNT(*) FROM zones").fetchone()[0] == 2, "zones != 2")
        conn.close()

        xml_root = ET.parse(t_root / "subtransmission_circuit_register.xml").getroot()
        assert_eq(len(xml_root.findall(".//Circuit")) == 160, "XML circuits != 160")

        with open(t_root / "feeder_monthly_transfer_outages_2021_2026.csv", encoding="utf-8") as fh:
            assert_eq(sum(1 for _ in csv.DictReader(fh)) == 14400, "feeder csv != 14400")
        with open(t_root / "substation_semimonthly_thermal_telemetry_2018_2026.csv", encoding="utf-8") as fh:
            assert_eq(sum(1 for _ in csv.DictReader(fh)) == 46080, "substation csv != 46080")
        with open(t_root / "regional_restoration_tickets_2022_2026.csv", encoding="utf-8") as fh:
            rows_t = list(csv.DictReader(fh))
            assert_eq(len(rows_t) == 30800, f"tickets csv != 30800 ({len(rows_t)})")
            assert_eq(sum(1 for r in rows_t if r["event_category"] == "UNPLANNED_CONTINGENCY") == 28000, "unplanned != 28000")
        with open(t_root / "niwa_canterbury_otago_weather_2020_2026.tsv", encoding="utf-8") as fh:
            assert_eq(sum(1 for _ in csv.DictReader(fh, delimiter="\t")) == 37440, "weather tsv != 37440")

        # Verify PDF extracts cleanly
        pdf_res = subprocess.run(
            ["pdftotext", str(t_root / "wcgl_amp_fy2029_capital_standard.pdf"), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
        assert_eq("WCGL-AMP-2028-04" in pdf_res.stdout, "PDF missing standard code")
        assert_eq("32.0" in pdf_res.stdout and "24,000" in pdf_res.stdout, "PDF missing governance numbers")

        # Verify workstream parameters xlsx
        p_wb = openpyxl.load_workbook(t_root / "wcgl_fy2029_workstream_parameters.xlsx", data_only=True)
        assert_eq(
            p_wb.sheetnames == ["Budget Governance", "Workstream Levers", "DPP4 Valuation Rates"],
            f"Unexpected parameter sheets: {p_wb.sheetnames}",
        )

        # 2. Independently verify golden deliverables
        g_root = g_out / "golden" if (g_out / "golden").is_dir() else g_out
        json_path = g_root / "wcgl_fy2029_reliability_allocation.json"
        xlsx_path = g_root / "wcgl_fy2029_capital_allocation_model.xlsx"
        pptx_path = g_root / "wcgl_fy2029_board_capital_briefing.pptx"
        assert_eq(json_path.exists() and xlsx_path.exists() and pptx_path.exists(), "Missing one or more golden files")

        # 2a. JSON arithmetic self-check
        g_json = json.loads(json_path.read_text(encoding="utf-8"))
        rec = g_json["recommendation"]
        ws_map = {w["workstream_id"]: w for w in g_json["workstream_allocation"]}
        sub_est = g_json["subclass_reliability_estimates"]
        assert_eq(rec["total_budget_cap_nzdm"] == 32.0, "JSON budget_cap != 32.0")
        assert_eq(ws_map["W1_Feeder"]["allocated_capex_nzdm"] == 8.0, "JSON W1 != 8.0")
        assert_eq(ws_map["W2_Substation"]["allocated_capex_nzdm"] == 8.0, "JSON W2 != 8.0")
        assert_eq(ws_map["W3_Automation"]["allocated_capex_nzdm"] == 8.0, "JSON W3 != 8.0")
        assert_eq(rec["total_committed_nzdm"] == 24.0, "JSON committed != 24.0")
        assert_eq(rec["contingency_reserve_nzdm"] == 8.0, "JSON reserve != 8.0")
        assert_eq(
            abs(
                ws_map["W1_Feeder"]["allocated_capex_nzdm"]
                + ws_map["W2_Substation"]["allocated_capex_nzdm"]
                + ws_map["W3_Automation"]["allocated_capex_nzdm"]
                + rec["contingency_reserve_nzdm"]
                - 32.0
            ) < 1e-9,
            "JSON budget identity failed",
        )

        # Recompute BCRs independently from JSON class estimates
        w1 = ws_map["W1_Feeder"]
        w2 = ws_map["W2_Substation"]
        w3 = ws_map["W3_Automation"]
        bcr1_calc = (sub_est["W1_Plains_Avoided_MWh"]["estimate"] + sub_est["W1_Coastal_Avoided_MWh"]["estimate"]) * 0.024 / 1.20
        bcr2_calc = (sub_est["W2_Industrial_Avoided_MWh"]["estimate"] + sub_est["W2_Suburban_Avoided_MWh"]["estimate"]) * 0.024 / 1.20
        bcr3_calc = (sub_est["W3_Plains_P90_Saved_Min"]["estimate"] * 0.088 + sub_est["W3_Foothills_P90_Saved_Min"]["estimate"] * 0.080) / 1.20
        assert_eq(abs(bcr1_calc - w1["base_bcr"]) < 0.002, f"W1 BCR mismatch: {bcr1_calc:.4f} vs {w1['base_bcr']}")
        assert_eq(abs(bcr2_calc - w2["base_bcr"]) < 0.002, f"W2 BCR mismatch: {bcr2_calc:.4f} vs {w2['base_bcr']}")
        assert_eq(abs(bcr3_calc - w3["base_bcr"]) < 0.002, f"W3 BCR mismatch: {bcr3_calc:.4f} vs {w3['base_bcr']}")
        assert_eq(1.25 <= bcr1_calc < 2.25 and 1.25 <= bcr2_calc < 2.25 and 1.25 <= bcr3_calc < 2.25, "BCRs not all in Base band")

        # 2b. LibreOffice headless recalculation of golden XLSX + zero formula errors
        recalc_dir = tmp / "recalc"
        recalc_dir.mkdir()
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", str(recalc_dir), str(xlsx_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        recalc_xlsx = recalc_dir / xlsx_path.name
        assert_eq(recalc_xlsx.exists(), "LibreOffice recalc failed to produce xlsx")

        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_v = openpyxl.load_workbook(recalc_xlsx, data_only=True)
        assert_eq(wb_f.active.title == "Executive Summary", f"Active sheet is {wb_f.active.title}")
        assert_eq(
            wb_f.sheetnames == [
                "Executive Summary",
                "Capital Schedule",
                "Feeder Hardening",
                "Zone Substations",
                "Restoration P90",
                "Conformation Notes",
            ],
            f"Unexpected golden sheets: {wb_f.sheetnames}",
        )

        n_formulas = 0
        for sname in wb_f.sheetnames:
            ws_f = wb_f[sname]
            ws_v = wb_v[sname]
            for r in range(1, ws_f.max_row + 1):
                for c in range(1, ws_f.max_column + 1):
                    fv = ws_f.cell(r, c).value
                    vv = ws_v.cell(r, c).value
                    if isinstance(fv, str) and fv.startswith("="):
                        n_formulas += 1
                        assert_eq(vv is not None, f"Formula returned None at {sname}!R{r}C{c}: {fv}")
                    if isinstance(vv, str):
                        for tok in ERR_TOKENS:
                            assert_eq(tok not in vv, f"Excel error {tok} at {sname}!R{r}C{c}: {vv}")
        assert_eq(n_formulas >= 50, f"Too few live formulas: {n_formulas}")

        # Verify recalculated Executive Summary cells match JSON exactly
        ws_es = wb_v["Executive Summary"]
        assert_eq(abs(float(ws_es["C8"].value) - w1["base_bcr"]) < 0.002, f"Exec Summary C8={ws_es['C8'].value} vs {w1['base_bcr']}")
        assert_eq(abs(float(ws_es["C9"].value) - w2["base_bcr"]) < 0.002, f"Exec Summary C9={ws_es['C9'].value} vs {w2['base_bcr']}")
        assert_eq(abs(float(ws_es["C10"].value) - w3["base_bcr"]) < 0.002, f"Exec Summary C10={ws_es['C10'].value} vs {w3['base_bcr']}")
        assert_eq(abs(float(ws_es["F8"].value) - 8.0) < 1e-6, f"Exec Summary F8={ws_es['F8'].value}")
        assert_eq(abs(float(ws_es["F9"].value) - 8.0) < 1e-6, f"Exec Summary F9={ws_es['F9'].value}")
        assert_eq(abs(float(ws_es["F10"].value) - 8.0) < 1e-6, f"Exec Summary F10={ws_es['F10'].value}")
        assert_eq(abs(float(ws_es["F11"].value) - 24.0) < 1e-6, f"Exec Summary F11={ws_es['F11'].value}")
        assert_eq(abs(float(ws_es["F12"].value) - 8.0) < 1e-6, f"Exec Summary F12={ws_es['F12'].value}")
        assert_eq(abs(float(ws_es["F13"].value) - 32.0) < 1e-6, f"Exec Summary F13={ws_es['F13'].value}")
        assert_eq(abs(float(ws_es["C17"].value) - sub_est["W1_Plains_Avoided_MWh"]["estimate"]) < 0.01, "C17 mismatch")
        assert_eq(abs(float(ws_es["C18"].value) - sub_est["W1_Coastal_Avoided_MWh"]["estimate"]) < 0.01, "C18 mismatch")
        assert_eq(abs(float(ws_es["C19"].value) - sub_est["W2_Industrial_Avoided_MWh"]["estimate"]) < 0.01, "C19 mismatch")
        assert_eq(abs(float(ws_es["C20"].value) - sub_est["W2_Suburban_Avoided_MWh"]["estimate"]) < 0.01, "C20 mismatch")
        assert_eq(abs(float(ws_es["C21"].value) - sub_est["W3_Plains_P90_Saved_Min"]["estimate"]) < 0.01, "C21 mismatch")
        assert_eq(abs(float(ws_es["C22"].value) - sub_est["W3_Foothills_P90_Saved_Min"]["estimate"]) < 0.01, "C22 mismatch")

        # 2c. PPTX check
        prs = Presentation(str(pptx_path))
        assert_eq(len(prs.slides) == 6, f"Expected 6 slides, got {len(prs.slides)}")
        all_ppt_text = []
        n_charts = 0
        for sl in prs.slides:
            for sh in sl.shapes:
                if sh.has_text_frame:
                    all_ppt_text.append(sh.text_frame.text)
                if sh.has_table:
                    for row in sh.table.rows:
                        for cell in row.cells:
                            all_ppt_text.append(cell.text)
                if sh.has_chart:
                    n_charts += 1
        ppt_blob = "\n".join(all_ppt_text)
        assert_eq(n_charts >= 4, f"Expected >= 4 native PowerPoint charts, got {n_charts}")
        for num_str in ("24.0", "8.0", "1.785", "1.465", "1.769", "49.02", "40.25", "38.58", "34.67", "12.83", "12.42"):
            assert_eq(num_str in ppt_blob, f"PPTX missing {num_str}")

        # 3. submission.md cross-check
        sub = sub_path.read_text(encoding="utf-8")
        for heading in (
            "## Final Recommendation",
            "## Supplementary Questions",
            "## Step-by-Step",
            "## Alternative Answers / Paths",
        ):
            assert_eq(heading in sub, f"submission.md missing {heading}")
        for num_str in ("24.0", "8.0", "32.0", "1.785", "1.465", "1.769", "49.02", "40.25", "38.58", "34.67", "12.83", "12.42"):
            assert_eq(num_str in sub, f"submission.md missing {num_str}")

    print(
        f"verify.py PASS: 12 target files verified, LibreOffice recalc verified "
        f"({n_formulas} live formulas, 0 errors), {n_charts} PPTX native charts, JSON + submission.md reconciled."
    )
    return 0


if __name__ == "__main__":
    sys.exit(run_verify())
