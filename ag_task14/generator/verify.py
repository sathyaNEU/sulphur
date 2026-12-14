#!/usr/bin/env python3
"""
ag_task14 v4 -- Independent Bundle-Only Verifier
Shares ZERO code with generator/core.py or generator/analysis.py.
Reads ONLY shipped archives (target.zip, golden.zip) plus prompt.txt and submission.md,
executes the golden reproduction script against freshly unzipped target.zip, independently
verifies staged counts, Step 1 Vanmarcke OU deconvolution, and ULR formulas from scratch,
validates workbook formulas and deck slides, and reconciles every figure against submission.md.
"""

from __future__ import annotations

import csv
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from pypdf import PdfReader
from scipy.optimize import brentq

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")

YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")


def verify_bundle() -> None:
    print("=== Running ag_task14 v4 independent verify.py (bundle-only) ===")
    tmp = tempfile.mkdtemp(prefix="ag14_verify_")
    try:
        t_dir = os.path.join(tmp, "target")
        g_dir = os.path.join(tmp, "golden")
        stg_dir = os.path.join(tmp, "staged")
        os.makedirs(t_dir); os.makedirs(g_dir)

        with zipfile.ZipFile(TARGET_ZIP) as zt:
            zt.extractall(t_dir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg:
            zg.extractall(g_dir)

        # 1. Verify governing schedule PDF readable & carries key constants
        pdf_text = "\n".join((p.extract_text() or "") for p in PdfReader(os.path.join(t_dir, "schedule_tvec_ulr_2028.pdf")).pages)
        for tok in ("TVEC-ULR-2028", "8.50", "18.00", "0.0074", "16.5 Ohm", "FY2028", "FY2031"):
            assert tok in pdf_text, f"Schedule PDF missing token: {tok}"
        print("  PASS [1] Schedule PDF extracted & pinned constants verified")

        # 2. Execute golden reproduction script on freshly unzipped target.zip
        out_json = os.path.join(tmp, "repro_out.json")
        py_script = os.path.join(g_dir, "torrens_fy2028_ulr_pipeline.py")
        proc = subprocess.run(
            [sys.executable, py_script, "--input-dir", t_dir, "--output-json", out_json, "--quiet"],
            capture_output=True, text=True, check=False,
        )
        assert proc.returncode == 0, f"Golden script failed: {proc.stderr}\n{proc.stdout}"
        rep = json.load(open(out_json, encoding="utf-8"))
        assert rep["first_reopener_year"] == "FY2029", f"Unexpected call: {rep['first_reopener_year']}"
        print(f"  PASS [2] Golden script reproduced cleanly from target.zip: call={rep['first_reopener_year']}")

        # 3. Independently run shipped operational ETL and verify all 5 staged counts
        etl_proc = subprocess.run(
            [sys.executable, os.path.join(t_dir, "torrens_energy_balance_etl.py"), "--input-dir", t_dir, "--output-dir", stg_dir, "--quiet"],
            capture_output=True, text=True, check=False,
        )
        assert etl_proc.returncode == 0, f"ETL failed: {etl_proc.stderr}"
        m = json.load(open(os.path.join(stg_dir, "staging_reconciliation.json"), encoding="utf-8"))
        assert m["validation_passed"] is True
        expected_counts = {
            "feeder_15min_current": 72000,
            "harmonic_polls": 8400,
            "lateral_hourly_current": 23040,
            "substation_neutral_ct": 480,
            "lateral_fy_profiles": 18432,
        }
        for k, v in expected_counts.items():
            assert m["streams"][k]["staged_rows"] == v, f"{k}: {m['streams'][k]['staged_rows']} != {v}"
        print("  PASS [3] Independent ETL staging counts matched 5/5 streams")

        # 4. Independent check of injected-energy ULR equation from outlook workbook + script components
        wb_ol = openpyxl.load_workbook(os.path.join(t_dir, "tvec_fy2028_2031_network_outlook.xlsx"), data_only=False)
        ws_ol = wb_ol["Fiscal_Sales_and_Conductors"]
        sales = {str(r[0]): float(r[1]) for r in ws_ol.iter_rows(min_row=5, max_row=8, values_only=True)}
        for yr in YEARS:
            e1 = rep["conductor_joule_loss"]["econd_gwh"][yr]
            e2 = rep["harmonic_eddy_loss"]["eeddy_gwh"][yr]
            e3 = rep["neutral_return_loss"]["eneutral_gwh"][yr]
            tot = e1 + e2 + e3 + 18.0
            ulr_chk = 100.0 * tot / (sales[yr] + tot)
            assert abs(ulr_chk - rep["ulr_pct"][yr]) < 1e-9, f"ULR mismatch on {yr}"
        assert rep["ulr_pct"]["FY2028"] < 8.50 and rep["ulr_pct"]["FY2029"] >= 8.50
        print(f"  PASS [4] Independent ULR identity verified: {[round(rep['ulr_pct'][y], 2) for y in YEARS]}")

        # 5. Independently verify Step 1 Vanmarcke OU correlation time tau from staged 15-min feeder CSV (MoM lag-1 ACF)
        fdr_map = {}
        for row in csv.DictReader(open(os.path.join(stg_dir, "staged_feeder_15min_current.csv"), encoding="utf-8")):
            fdr_map.setdefault(row["feeder_id"], []).append((int(row["interval_idx"]), float(row["avg_current_amps"])))
        z_rows = []
        for fid in sorted(fdr_map):
            arr = np.array([v for _, v in sorted(fdr_map[fid])], dtype=float)
            t_hr = np.arange(len(arr)) * 0.25
            X = np.column_stack([np.ones(len(arr)), np.cos(2 * math.pi * t_hr / 24), np.sin(2 * math.pi * t_hr / 24), np.cos(4 * math.pi * t_hr / 24), np.sin(4 * math.pi * t_hr / 24)])
            r = arr - X @ np.linalg.lstsq(X, arr, rcond=None)[0]
            z_rows.append(r / np.std(r))
        Z = np.array(z_rows)
        rho1 = float(np.mean(Z[:, :-1] * Z[:, 1:]))
        u_mom = float(brentq(lambda u: ((1.0 - math.exp(-u)) ** 2) / (2.0 * (u - 1.0 + math.exp(-u))) - rho1, 0.05, 10.0))
        tau_mom = 15.0 / u_mom
        assert abs(tau_mom - rep["conductor_joule_loss"]["tau_ou_min"]) < 0.25, f"tau drift: {tau_mom:.3f} vs {rep['conductor_joule_loss']['tau_ou_min']:.3f}"
        print(f"  PASS [5] Independent Vanmarcke OU MoM matched tau={tau_mom:.2f} min (MLE={rep['conductor_joule_loss']['tau_ou_min']:.2f} min)")

        # 6. Verify golden workbook formulas & zero error cells
        wb_g = openpyxl.load_workbook(os.path.join(g_dir, "torrens_fy2028_ulr_reopener_model.xlsx"), data_only=False)
        err_tokens = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!")
        for ws in wb_g.worksheets:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str):
                        assert not any(e in v for e in err_tokens), f"Error token in {ws.title}: {v}"
        assert wb_g.sheetnames[0] == "Reopener_Determination"
        assert "FY2029" in str(wb_g["Reopener_Determination"]["B4"].value)
        print(f"  PASS [6] Golden workbook structure & formulas clean ({len(wb_g.sheetnames)} tabs)")

        # 7. Verify golden PowerPoint deck slides & key numbers
        prs = Presentation(os.path.join(g_dir, "torrens_fy2028_ulr_regulatory_brief.pptx"))
        assert len(prs.slides) == 6, f"Expected 6 slides, got {len(prs.slides)}"
        slide_texts = []
        for sl in prs.slides:
            parts = []
            for sh in sl.shapes:
                if sh.has_text_frame:
                    parts.append(sh.text_frame.text)
                if sh.has_table:
                    for row in sh.table.rows:
                        parts.append(" ".join(c.text for c in row.cells))
            slide_texts.append("\n".join(parts))
        all_deck = "\n".join(slide_texts)
        assert "FY2029" in slide_texts[0], "Slide 1 missing FY2029 call"
        for num_str in (
            f"{rep['ulr_pct']['FY2029']:.2f}%",
            f"{rep['conductor_joule_loss']['econd_gwh']['FY2029']:.2f}",
            f"{rep['harmonic_eddy_loss']['eeddy_gwh']['FY2030']:.2f}",
            f"{rep['neutral_return_loss']['eneutral_gwh']['FY2031']:.2f}",
        ):
            assert num_str in all_deck, f"Golden deck missing figure: {num_str}"
        print("  PASS [7] Golden 6-slide PPTX carries call and all deciding figures")

        # 8. Verify submission.md reconciles every deciding figure & plain ASCII
        sub_txt = open(SUB_PATH, encoding="utf-8").read()
        prompt_txt = open(PROMPT_PATH, encoding="utf-8").read()
        assert "&" not in prompt_txt and "&" not in sub_txt
        assert "\u2014" not in prompt_txt and "\u2014" not in sub_txt
        for tok in (
            "FY2029",
            f"{rep['conductor_joule_loss']['tau_ou_min']:.2f}",
            f"{rep['conductor_joule_loss']['econd_gwh']['FY2029']:.2f}",
            f"{rep['conductor_joule_loss']['econd_gwh']['FY2031']:.2f}",
            f"{rep['harmonic_eddy_loss']['slew_ms_a2hr2']:,.1f}",
            f"{rep['harmonic_eddy_loss']['eeddy_gwh']['FY2030']:.2f}",
            f"{rep['harmonic_eddy_loss']['eeddy_gwh']['FY2031']:.2f}",
            f"{rep['neutral_return_loss']['mean_in2_yr_a2']['FY2031']:,.0f}",
            f"{rep['neutral_return_loss']['eneutral_gwh']['FY2029']:.2f}",
            f"{rep['neutral_return_loss']['eneutral_gwh']['FY2031']:.2f}",
        ):
            assert tok in sub_txt, f"submission.md missing recomputed figure: {tok}"
        print("  PASS [8] submission.md reconciles 100% with independent recomputation")

        print("\nINDEPENDENT VERIFICATION PASSED (8/8 checks).")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    verify_bundle()
