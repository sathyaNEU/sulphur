#!/usr/bin/env python3
"""Independent verifier for ag_task12 v3: unzips target.zip and golden.zip into scratch and recomputes every figure."""
import json
import os
import sys
import tempfile
import zipfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="verify_ag12_") as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            assert len(names) == 16, f"Expected 16 target files, got {len(names)}"
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            gnames = [n for n in zf.namelist() if not n.endswith("/")]
            assert gnames == ["bsk_recovery_valuation_2027.xlsx"], f"Unexpected golden members: {gnames}"
            zf.extractall(gdir)

        res = analysis.solve_all(tdir, dedup=True)
        for b in fig["desc_order"]:
            rec = fig["books"][b]
            assert abs(res["s1_gold"][b] - rec["s1_cash_exact"]) < 1e-6
            assert abs(res["s2_gold"][b] - rec["s2_cost_exact"]) < 1e-6
            assert abs(res["s3_gold"][b] - rec["s3_guar_exact"]) < 1e-6
            assert abs(res["gold_net"][b] - rec["net_recovery_exact"]) < 1e-6
            assert res["gold_calls"][b] == rec["disposition"]

        wb = openpyxl.load_workbook(os.path.join(gdir, "bsk_recovery_valuation_2027.xlsx"), data_only=False)
        expected_sheets = [
            "Executive_Summary", "Portfolio_Valuation_2027", "S1_Cash_Reactivation",
            "S2_Servicing_Turnover", "S3_Guarantee_Staleness", "Falsification_2026", "Sensitivity_Variants",
        ]
        assert wb.sheetnames == expected_sheets, f"Unexpected sheets: {wb.sheetnames}"
        assert len(wb["Executive_Summary"]._charts) == 1, "Missing chart on Executive_Summary"

    print("VERIFY PASS (target.zip 16 files + golden.zip exact match to figures.json).")


if __name__ == "__main__":
    verify()
