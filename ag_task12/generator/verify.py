#!/usr/bin/env python3
"""Independent verifier: unpacks target.zip and golden.zip into scratch and recomputes every shipped golden figure."""
import csv
import json
import os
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

    with tempfile.TemporaryDirectory(prefix="ver_ag12_") as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            zf.extractall(gdir)

        # Re-solve completely from unpacked target.zip
        res = analysis.solve_all(tdir)
        for p in analysis.POOLS:
            assert abs(res["margins"][p] - figs["pools"][p]["net_recovery_pct"]) < 1e-6, f"Margin mismatch on {p}"
        for fid, val in figs["golden"].items():
            assert abs(res["figures"][fid] - val) < 1e-6, f"Figure mismatch on {fid}"

        # Check golden CSV exact match
        with open(os.path.join(gdir, "savokarjala_recovery_review_2027.csv"), newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 7
        assert [r["pool_code"] for r in rows] == figs["desc_order"]
        for r in rows:
            p = r["pool_code"]
            pd = figs["pools"][p]
            assert abs(float(r["projected_net_recovery_pct"]) - round(pd["net_recovery_pct"], 2)) < 1e-6
            assert abs(float(r["gross_collateral_realization_pct"]) - round(pd["coll_realization_pct"], 2)) < 1e-6
            assert abs(float(r["judicial_pv_24m_factor_pct"]) - round(pd["court_pv_24m_pct"], 2)) < 1e-6
            assert abs(float(r["garnishment_pv_24m_pct"]) - round(pd["garn_pv_24m_pct"], 2)) < 1e-6
            assert r["workout_channel"] == pd["workout_channel"]

        # Check golden XLSX structure
        wb = openpyxl.load_workbook(os.path.join(gdir, "savokarjala_recovery_model_2027.xlsx"), data_only=False)
        assert len(wb.sheetnames) == 6
        ws2 = wb["Pool_Recovery_Model"]
        for idx in range(1, 8):
            assert str(ws2.cell(4 + idx, 8).value).startswith("=")

        # Check submission.md carries every golden figure
        for fid, val in figs["golden"].items():
            s = f"{val:.2f}"
            assert s in sub, f"Missing golden figure {fid}={s} in submission.md"

    print("VERIFIED ag_task12 v2: target.zip -> golden.zip (CSV+XLSX) -> figures.json -> submission.md 100% consistent.")


if __name__ == "__main__":
    verify()
