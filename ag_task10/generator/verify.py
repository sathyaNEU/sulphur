#!/usr/bin/env python3
"""Independent verifier for ag_task10: recomputes from target.zip alone and verifies golden.zip, figures.json, and submission.md."""
import io
import json
import os
import sys
import zipfile

from openpyxl import load_workbook
from pptx import Presentation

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

    for k, val in res["figures"].items():
        assert abs(fig["golden"][k] - val) < 1e-6, f"figures.json mismatch on {k}: {fig['golden'][k]} vs {val}"
    assert res["cart_flips"] == 0 and res["cart_rank_swaps"] == 0, "Cartesian instability detected"

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
        # 1. Verify XLSX tabs & live formulas
        wb = load_workbook(io.BytesIO(zf.read("vestland_cat_capital_2027.xlsx")), data_only=False)
        expected_tabs = [
            "Executive_Capital", "S1_Renewal_Uplift", "S2_Surge_Cluster",
            "S3_Treaty_Replay", "Falsification_Diagnostics", "Sensitivity_Variants",
        ]
        assert wb.sheetnames == expected_tabs, f"Unexpected tabs: {wb.sheetnames}"
        ws1 = wb["Executive_Capital"]
        assert str(ws1["I5"].value).startswith("="), "Executive_Capital I5 missing live formula"
        assert str(ws1["L5"].value).startswith("="), "Executive_Capital L5 missing live formula"
        assert str(ws1["C23"].value).startswith("="), "Executive_Capital shortfall missing live formula"

        # 2. Verify PPTX has 5 slides and embeds key recomputed figures
        prs = Presentation(io.BytesIO(zf.read("vestland_cat_capital_2027.pptx")))
        assert len(prs.slides) == 5, f"Expected 5 slides, got {len(prs.slides)}"
        ppt_txt = []
        for sl in prs.slides:
            for sh in sl.shapes:
                if sh.has_text_frame:
                    ppt_txt.append(sh.text_frame.text)
                if sh.has_table:
                    for row in sh.table.rows:
                        for cell in row.cells:
                            ppt_txt.append(cell.text)
        joined_ppt = "\n".join(ppt_txt)
        for k in ("C1_sogn_renewal_uplift_nok_m", "C2_bergen_cluster_tail_nok_m",
                  "C3_sogn_minus_hard_treaty_spread_nok_m", "A_total_capital_shortfall_nok_m"):
            tok = f"{res['figures'][k]:.2f}"
            assert tok in joined_ppt, f"Missing golden figure {k}={tok} in PPTX"

    # 3. Verify submission.md carries all key numbers and zero em/en dashes
    with open(SUBMISSION_PATH, encoding="utf-8") as f:
        sub = f.read()
    assert "\u2014" not in sub and "\u2013" not in sub, "Em/en dash in submission.md"
    for k in ("C1_sogn_renewal_uplift_nok_m", "C2_bergen_cluster_tail_nok_m",
              "C3_sogn_minus_hard_treaty_spread_nok_m", "A_portfolio_mean_margin_nok_m",
              "A_total_capital_shortfall_nok_m"):
        tok = f"{res['figures'][k]:.2f}"
        assert tok in sub, f"Missing golden figure {k}={tok} in submission.md"

    print("VERIFIED ag_task10: target.zip -> golden.zip (PPTX+XLSX) -> figures.json -> submission.md 100% consistent.")


if __name__ == "__main__":
    verify()
