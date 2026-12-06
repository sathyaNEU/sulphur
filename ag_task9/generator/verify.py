#!/usr/bin/env python3
"""Independent verifier for ag_task9: recomputes from target.zip alone and checks golden.zip, figures.json, and submission.md."""
import csv
import io
import json
import os
import sys
import zipfile

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analysis  # noqa: E402

TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")


def verify():
    res = analysis.solve_all(TARGET_ZIP)
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    # 1. Verify every figure in figures.json matches fresh zip-only recomputation
    for k, val in res["figures"].items():
        assert abs(fig["golden"][k] - val) < 1e-6, f"figures.json mismatch on {k}: {fig['golden'][k]} vs {val}"
    assert res["cart_flips"] == 0, f"Cartesian flips != 0: {res['cart_flips']}"

    # 2. Verify CSV inside golden.zip matches recomputed values & exact column schema
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
        with io.TextIOWrapper(zf.open("rijnmaas_freeboard_schedule_2027.csv"), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 7, f"Expected 7 CSV rows, got {len(rows)}"
        prev_fb = -999.0
        for rank_i, row in enumerate(rows, start=1):
            c = row["compartment_code"]
            assert int(row["priority_rank"]) == rank_i
            fb_csv = float(row["net_freeboard_2027_cm"])
            assert fb_csv >= prev_fb, "CSV not sorted in ascending freeboard priority order"
            prev_fb = fb_csv
            assert abs(fb_csv - res["freeboard"][c]) < 0.015, f"CSV freeboard mismatch {c}"
            assert abs(float(row["seepage_head_rise_cm"]) - res["c1"][c]) < 0.015
            assert abs(float(row["pump_storage_rise_cm"]) - res["c2"][c]) < 0.015
            assert abs(float(row["expected_capex_gain_cm"]) - res["c3"][c]) < 0.015
            assert row["statutory_tier"] == res["tiers"][c]

        # 3. Verify XLSX tabs exist and contain live formulas
        wb = load_workbook(io.BytesIO(zf.read("rijnmaas_hydraulic_reconciliation_2027.xlsx")), data_only=False)
        expected_tabs = [
            "Executive_Schedule", "S1_Aquifer_Seepage", "S2_Storm_Storage",
            "S3_Capex_Slippage", "Falsification_Diagnostics", "Sensitivity_Variants",
        ]
        assert wb.sheetnames == expected_tabs, f"Unexpected tabs: {wb.sheetnames}"
        ws1 = wb["Executive_Schedule"]
        assert str(ws1["H5"].value).startswith("="), "Executive_Schedule H5 missing live formula"
        assert str(ws1["K5"].value).startswith("="), "Executive_Schedule K5 missing live formula"

    # 4. Verify submission.md carries all key numbers and zero em/en dashes
    with open(SUBMISSION_PATH, encoding="utf-8") as f:
        sub = f.read()
    assert "\u2014" not in sub and "\u2013" not in sub, "Em/en dash in submission.md"
    for k in ("C1_albl_seepage_head_cm", "C2_krim_pump_storage_cm", "C3_voor_minus_putt_capex_spread_cm",
              "A_network_mean_freeboard_cm", "A_total_compliance_deficit_cm"):
        tok = f"{res['figures'][k]:.2f}"
        assert tok in sub, f"Missing golden figure {k}={tok} in submission.md"

    print("VERIFIED ag_task9: target.zip -> golden.zip -> figures.json -> submission.md 100% consistent.")


if __name__ == "__main__":
    verify()
