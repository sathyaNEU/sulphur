#!/usr/bin/env python3
"""Independent end-to-end verifier for ag_task10 v2: target.zip -> recompute -> golden.zip (XLSX+PPTX) -> submission.md."""
import json
import os
import subprocess
import sys
import tempfile
import zipfile

import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")

sys.path.insert(0, HERE)
import analysis  # noqa: E402


def verify():
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    sub = open(SUB_PATH, encoding="utf-8").read()

    with tempfile.TemporaryDirectory(prefix="ver_ag10_") as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        res = analysis.run_all(tdir)
        rg = res["routes"]["golden"]
        for k, v in figs["golden"].items():
            assert abs(rg["figures"][k] - v) < 1e-6, f"Recompute mismatch on {k}: {rg['figures'][k]} vs {v}"

        # LibreOffice Calc formula evaluation on extracted golden XLSX
        xlsx_fp = os.path.join(gdir, "vestland_cat_capital_2027.xlsx")
        lo_dir = os.path.join(td, "lo")
        os.makedirs(lo_dir, exist_ok=True)
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", lo_dir, xlsx_fp],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        wb = openpyxl.load_workbook(os.path.join(lo_dir, "vestland_cat_capital_2027.xlsx"), data_only=True)
        ws_mod = wb["Zone_Capital_Model"]
        for idx, z in enumerate(figs["desc_order"], start=1):
            r = 4 + idx
            assert ws_mod.cell(r, 2).value == z
            assert abs(float(ws_mod.cell(r, 9).value) - figs["zones"][z]["net_margin_m"]) < 1e-3
            assert ws_mod.cell(r, 13).value == figs["zones"][z]["adequacy_tier"]

        # Verify PPTX contains key golden metrics
        prs = Presentation(os.path.join(gdir, "vestland_cat_capital_2027.pptx"))
        pptx_txt = "\n".join(
            sh.text for sl in prs.slides for sh in sl.shapes if getattr(sh, "has_text_frame", False)
        ) + "\n" + "\n".join(
            c.text for sl in prs.slides for sh in sl.shapes if getattr(sh, "has_table", False)
            for row in sh.table.rows for c in row.cells
        )
        for z in figs["desc_order"]:
            assert z in pptx_txt and f"{figs['zones'][z]['net_margin_m']:.2f}" in pptx_txt, f"Missing {z} in PPTX"
            assert f"{figs['zones'][z]['net_margin_m']:.2f}" in sub, f"Missing {z} in submission.md"
        for k in ("C1_sogn_dmg_ksqm", "C2_bergen_unit_cost_k", "C3_remaining_treaty_m", "A_portfolio_mean_margin_m", "A_total_shortfall_m"):
            s_val = f"{figs['golden'][k]:.2f}"
            assert s_val in pptx_txt, f"Missing {k}={s_val} in PPTX"
            assert s_val in sub, f"Missing {k}={s_val} in submission.md"

    print("VERIFIED ag_task10 v2: target.zip -> golden.zip (XLSX+PPTX) -> figures.json -> submission.md 100% consistent.")


if __name__ == "__main__":
    verify()
