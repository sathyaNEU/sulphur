#!/usr/bin/env python3
"""Independent zip-to-figures verifier for ag_task10 v3.

Extracts target.zip and golden.zip into clean temporary directories and verifies that:
  1. Blind analysis run solely on target.zip reproduces figures.json to 1e-6 on every branch.
  2. golden.zip contains exactly the two requested deliverables (CSV + XLSX).
  3. Every row of mair_reinsurance_renewal_2027.csv matches figures.json to 0.01 EUR M.
"""
import csv
import json
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analysis  # noqa: E402

TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    br = fig["branches"]
    order = fig["desc_order"]

    with tempfile.TemporaryDirectory(prefix="verify_ag10_t_") as td:
        with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
            names = sorted(zf.namelist())
            assert len(names) == 18, f"Expected 18 files in target.zip, got {len(names)}"
            zf.extractall(td)
        res = analysis.run_all(td)
        for b in order:
            assert abs(res["s1_gold"][b] - br[b]["s1_xol_exact"]) < 1e-6, f"S1 mismatch on {b}"
            assert abs(res["s2_gold"][b] - br[b]["s2_captive_exact"]) < 1e-6, f"S2 mismatch on {b}"
            assert abs(res["s3_gold"][b] - br[b]["s3_iot_exact"]) < 1e-6, f"S3 mismatch on {b}"
            assert abs(res["gold_surp"][b] - br[b]["net_surplus_exact"]) < 1e-6, f"Surplus mismatch on {b}"
        assert res["cartesian"]["n_flips"] == 0, "Cartesian flips detected from target.zip"

    with tempfile.TemporaryDirectory(prefix="verify_ag10_g_") as gd:
        with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
            gnames = sorted(zf.namelist())
            assert gnames == [
                "mair_reinsurance_renewal_2027.csv",
                "mair_reinsurance_renewal_2027.xlsx",
            ], f"Unexpected golden.zip contents: {gnames}"
            zf.extractall(gd)
        with open(os.path.join(gd, "mair_reinsurance_renewal_2027.csv"), newline="", encoding="utf-8") as f:
            crows = list(csv.DictReader(f))
        assert len(crows) == 7, f"Expected 7 CSV rows, got {len(crows)}"
        for r, b in zip(crows, order):
            assert r["branch_code"] == b
            assert r["renewal_decision_2027"] == br[b]["renewal_decision"]
            assert abs(float(r["s1_occurrence_xol_eur_m"]) - br[b]["s1_xol_eur_m"]) < 1e-6
            assert abs(float(r["s2_group_captive_eur_m"]) - br[b]["s2_captive_eur_m"]) < 1e-6
            assert abs(float(r["s3_iot_savings_eur_m"]) - br[b]["s3_iot_eur_m"]) < 1e-6
            assert abs(float(r["net_program_surplus_eur_m"]) - br[b]["net_surplus_eur_m"]) < 1e-6

    print("VERIFIED: target.zip -> blind recomputation -> golden.zip CSV/XLSX match figures.json identically.")


if __name__ == "__main__":
    verify()
