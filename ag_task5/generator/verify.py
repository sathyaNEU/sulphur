#!/usr/bin/env python3
"""Independent verifier for ag_task5 v5: unzips target.zip and golden.zip into scratch and recomputes every figure."""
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
    with tempfile.TemporaryDirectory(prefix="verify_ag5_") as td:
        tdir = os.path.join(td, "target")
        gdir = os.path.join(td, "golden")
        with zipfile.ZipFile(TARGET_ZIP) as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            assert len(names) == 19, f"Expected 19 target files, got {len(names)}"
            zf.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as zf:
            gnames = [n for n in zf.namelist() if not n.endswith("/")]
            assert gnames == ["lpa_ergonomic_redesign_2027.xlsx"], f"Unexpected golden members: {gnames}"
            zf.extractall(gdir)

        res = analysis.run_all(tdir)
        for c in fig["desc_order"]:
            rec = fig["cells"][c]
            assert abs(res["s1_gold"][c] - rec["s1_msd_exact"]) < 1e-6
            assert abs(res["s2_gold"][c] - rec["s2_cog_exact"]) < 1e-6
            assert abs(res["s3_gold"][c] - rec["s3_vib_exact"]) < 1e-6
            assert abs(res["gold_tot"][c] - rec["total_risk_exact"]) < 1e-6
            des = "Mandatory Workstation Redesign" if res["gold_tot"][c] >= analysis.THRESHOLD_RATE else "Routine Ergonomic Monitoring"
            assert des == rec["designation"]
            pch = res["gold_channels"][c] if des == "Mandatory Workstation Redesign" else "Not Applicable"
            assert pch == rec["primary_channel"]

        wb = openpyxl.load_workbook(os.path.join(gdir, "lpa_ergonomic_redesign_2027.xlsx"), data_only=False)
        expected_sheets = [
            "Executive_Summary", "Cell_Designations_2027", "S1_MSD_Capture_Recap",
            "S2_Cognitive_Attrition", "S3_Tooling_A8_Tail", "Falsification_2026", "Sensitivity_Variants",
        ]
        assert wb.sheetnames == expected_sheets, f"Unexpected sheets: {wb.sheetnames}"
        assert len(wb["Executive_Summary"]._charts) == 1, "Missing chart on Executive_Summary"

    print("VERIFY PASS (target.zip 19 files + golden.zip exact match to figures.json).")


if __name__ == "__main__":
    verify()
