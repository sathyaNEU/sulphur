#!/usr/bin/env python3
"""Independent end-to-end verifier for ag_task11: target.zip -> blind analysis -> golden.zip -> figures.json -> submission.md."""
import json
import os
import subprocess
import sys
import tempfile
import zipfile

import openpyxl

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

    with tempfile.TemporaryDirectory(prefix="ver_ag11_") as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        os.makedirs(tdir)
        os.makedirs(gdir)
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        res = analysis.solve_all(tdir)
        for fid, exp in figs["golden"].items():
            got = res["figures"][fid]
            assert abs(got - exp) < 1e-6, f"Blind recompute mismatch on {fid}: {got} vs {exp}"
            assert f"{exp:.2f}" in sub, f"Figure {fid}={exp:.2f} missing from submission.md"

        xlsx_path = os.path.join(gdir, "alpenmilch_promo_rollout_2027.xlsx")
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        wb = openpyxl.load_workbook(os.path.join(td, "alpenmilch_promo_rollout_2027.xlsx"), data_only=True)
        ws = wb["Executive_Summary"]
        for idx, b in enumerate(figs["desc_order"], start=6):
            assert ws[f"B{idx}"].value == b
            assert abs(float(ws[f"H{idx}"].value) - res["margins"][b]) < 0.02
            assert ws[f"I{idx}"].value == res["tiers"][b]

    print("VERIFIED ag_task11: target.zip -> golden.zip -> figures.json -> submission.md 100% consistent.")


if __name__ == "__main__":
    verify()
