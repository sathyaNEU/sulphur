#!/usr/bin/env python3
"""Comprehensive assertions for ag_task9 v3 (SF1-SF8, Calc-verified Excel formulas, JSON agreement, containers)."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import zipfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
XLSX_PATH = os.path.join(GOLDEN_DIR, "bcrbfa_2027_freshet_stage_model.xlsx")
JSON_PATH = os.path.join(GOLDEN_DIR, "bcrbfa_2027_levee_mandates.json")

ERR_TOKENS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


def run_checks() -> None:
    n_asserts = 0

    def chk(cond: bool, msg: str):
        nonlocal n_asserts
        assert cond, f"CHECK FAIL: {msg}"
        n_asserts += 1

    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["req_basins"] + fig["rtn_basins"]
    bs = fig["basins"]
    cart = fig["cartesian"]
    ctrl = fig["controls"]

    # SF1: inclusive >= 320.0 cm threshold with wide clearance
    chk(abs(fig["line_cm"] - 320.0) < 1e-9, "SF1 threshold must be 320.0 cm")
    chk(fig["min_clearance_cm"] >= 20.0, f"SF1 min clearance too small: {fig['min_clearance_cm']}")

    # SF2: exact additive identity Total = H1 + H2 + H3
    for code in order:
        b = bs[code]
        chk(abs((b["s1_h1"] + b["s2_h2"] + b["s3_h3"]) - b["total_cm"]) < 1e-9, f"SF2 additive mismatch on {code}")

    # SF3: ACTIVE_2027 scope filter (6 active, 8 draft rows dropped across 4 workbooks)
    chk(ctrl["active_basins"] == 6, "SF3 active basin count == 6")
    chk(ctrl["drafts_dropped_roster"] == 2 and ctrl["drafts_dropped_s1"] == 2
        and ctrl["drafts_dropped_s2"] == 2 and ctrl["drafts_dropped_s3"] == 2, "SF3 drafts dropped")

    # SF4 / SF5 / SF6: 14 blind variants per step, 0/2,744 Cartesian flips
    chk(fig["n_s1_variants"] == 14, "SF4 14 S1 variants")
    chk(fig["n_s2_variants"] == 14, "SF5 14 S2 variants")
    chk(fig["n_s3_variants"] == 14, "SF6 14 S3 variants")
    chk(cart["n_combos"] == 2744 and cart["n_flips"] == 0, f"SF4-SF6 Cartesian flips={cart['n_flips']}")
    chk(cart["min_margin"] >= 18.0, f"SF4-SF6 Cartesian min_margin={cart['min_margin']}")

    # SF7: Layer 1 deduplication, slash dates, and legacy code mapping
    chk(ctrl["s1_dups_dropped"] == 130 and ctrl["gt_dups_dropped"] == 12
        and ctrl["s2_dups_dropped"] == 130 and ctrl["s3_dups_dropped"] == 150, "SF7 dedup counts")
    chk(ctrl["s1_legacy_mapped"] > 0 and ctrl["s2_legacy_mapped"] > 0 and ctrl["s3_legacy_mapped"] > 0, "SF7 legacy mapped")
    chk(ctrl["s1_slash_dates"] > 0 and ctrl["s2_slash_dates"] > 0 and ctrl["s3_slash_dates"] > 0, "SF7 slash dates")

    # SF8: Pack has 15 files including 3 unlabelled non-hydrometric distractors
    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        t_names = sorted(zt.namelist())
    chk(len(t_names) == 15, f"SF8 target.zip must contain 15 files, got {len(t_names)}")
    for dist in ("bcrbfa_vehicle_fleet_review_2026.pdf", "depot_fuel_invoices_2026.csv", "station_office_utilities_2026.xlsx"):
        chk(dist in t_names, f"SF8 distractor missing: {dist}")

    # Verify JSON mandate register
    jdata = json.load(open(JSON_PATH, encoding="utf-8"))
    chk(len(jdata["basins"]) == 6, "JSON must list 6 active basins")
    chk(jdata["summary"]["required_basins"] == fig["req_basins"], "JSON required_basins match")
    chk(jdata["summary"]["routine_basins"] == fig["rtn_basins"], "JSON routine_basins match")
    for idx, rec in enumerate(jdata["basins"]):
        code = order[idx]
        b = bs[code]
        chk(rec["basin_code"] == code, f"JSON order mismatch at {idx}")
        chk(abs(rec["h1_storm_bypass_cm"] - round(b["s1_h1"], 2)) < 1e-6, f"JSON H1 mismatch {code}")
        chk(abs(rec["h2_storage_routing_cm"] - round(b["s2_h2"], 2)) < 1e-6, f"JSON H2 mismatch {code}")
        chk(abs(rec["h3_overbank_debris_cm"] - round(b["s3_h3"], 2)) < 1e-6, f"JSON H3 mismatch {code}")
        chk(abs(rec["projected_peak_stage_cm"] - round(b["total_cm"], 2)) < 1e-6, f"JSON Total mismatch {code}")
        chk(rec["classification"] == b["tier"], f"JSON tier mismatch {code}")

    # Verify Excel workbook cached values AND fresh LibreOffice Calc recalculation
    wb_f = openpyxl.load_workbook(XLSX_PATH, data_only=False)
    wb_c = openpyxl.load_workbook(XLSX_PATH, data_only=True)
    n_formulas = 0
    with tempfile.TemporaryDirectory(prefix="chk_calc_") as tmp:
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, XLSX_PATH],
                       capture_output=True, text=True, check=True)
        wb_lo = openpyxl.load_workbook(os.path.join(tmp, os.path.basename(XLSX_PATH)), data_only=True)
        for sn in wb_f.sheetnames:
            ws_f, ws_c, ws_lo = wb_f[sn], wb_c[sn], wb_lo[sn]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        cv = ws_c[cell.coordinate].value
                        lv = ws_lo[cell.coordinate].value
                        chk(cv is not None, f"Null cached value at {sn}!{cell.coordinate}")
                        chk(lv is not None, f"Null Calc value at {sn}!{cell.coordinate}")
                        for tok in ERR_TOKENS:
                            chk(tok not in str(cv) and tok not in str(lv), f"Excel error at {sn}!{cell.coordinate}: {cv}/{lv}")
                        if isinstance(cv, (int, float)) and isinstance(lv, (int, float)):
                            chk(abs(float(cv) - float(lv)) < 1e-5, f"Cache vs Calc mismatch {sn}!{cell.coordinate}: {cv} vs {lv}")
                        else:
                            chk(str(cv) == str(lv), f"String cache mismatch {sn}!{cell.coordinate}: {cv} vs {lv}")

        ws0 = wb_lo["00_Executive_Decision"]
        for idx, code in enumerate(order):
            r = 8 + idx
            b = bs[code]
            chk(ws0.cell(r, 2).value == code, f"Excel row {r} basin mismatch")
            chk(abs(float(ws0.cell(r, 5).value) - b["s1_h1"]) < 1e-3, f"Excel H1 mismatch {code}")
            chk(abs(float(ws0.cell(r, 6).value) - b["s2_h2"]) < 1e-3, f"Excel H2 mismatch {code}")
            chk(abs(float(ws0.cell(r, 7).value) - b["s3_h3"]) < 1e-3, f"Excel H3 mismatch {code}")
            chk(abs(float(ws0.cell(r, 8).value) - b["total_cm"]) < 1e-3, f"Excel Total mismatch {code}")
            chk(ws0.cell(r, 10).value == b["tier"], f"Excel tier mismatch {code}")

        ws4 = wb_lo["04_Sensitivity_42_Variants"]
        for r in range(6, 6 + fig["n_step_variants"]):
            chk(ws4.cell(r, 10).value == "MATCH", f"Sensitivity row {r} not MATCH")

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        g_names = sorted(zg.namelist())
    chk(g_names == sorted([os.path.basename(XLSX_PATH), os.path.basename(JSON_PATH)]), f"golden.zip mismatch: {g_names}")

    print(f"CHECKS PASS ({n_asserts} assertions, {n_formulas} Calc-verified formulas, 6 JSON basins, 0 errors).")


if __name__ == "__main__":
    run_checks()
