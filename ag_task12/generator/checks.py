#!/usr/bin/env python3
"""Comprehensive end-to-end assertion suite for ag_task12 v4 (SF1-SF14, core match, Calc formulas, realism)."""
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "waitemata_sme_expansion_2027.xlsx")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "waitemata_flagship_credit_decision_2027.pptx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")


def run_checks():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    res = analysis.solve_all(TARGET_DIR, dedup=True)

    # 1. Exact reproduction of frozen core.py from blind target/ files
    s1_d, s1_27, s2_d, s2_27, s3_d = core.simulate_world(core.SEED)
    c1 = core.run_step1(s1_d, s1_27)["golden"]
    c2 = core.run_step2(s2_d, s2_27)["golden"]
    c3 = core.run_step3(s3_d)["golden"]
    c_net = core.combine_nzd_m(c1, c2, c3)
    c_win = max(core.BOOKS, key=lambda b: c_net[b])

    for bk in core.BOOKS:
        assert abs(res["s1_gold"][bk] - c1[bk]) < 0.05, f"S1 drift on {bk}: {res['s1_gold'][bk]} vs {c1[bk]}"
        assert abs(res["s2_gold"][bk] - c2[bk]) < 0.05, f"S2 drift on {bk}: {res['s2_gold'][bk]} vs {c2[bk]}"
        assert abs(res["s3_gold"][bk] - c3[bk]) < 0.15, f"S3 drift on {bk}: {res['s3_gold'][bk]} vs {c3[bk]}"
        assert abs(res["gold_net"][bk] - c_net[bk]) < 0.05, f"Net drift on {bk}: {res['gold_net'][bk]} vs {c_net[bk]}"
    assert res["winner"] == c_win == "WAIK-DAIRY", f"Winner mismatch: {res['winner']} vs {c_win}"

    # 2. SF1-SF14 Semantic fork assertions (every SF token asserted explicitly)
    ctrl = res["data"]["controls"]
    assert ctrl["budget_nzd_m"] == 120.0 and res["winner"] == "WAIK-DAIRY"  # SF1
    for bk in core.BOOKS:
        b = fig["books"][bk]
        calc_ecl = b["s1_pd_pct"] * (b["s2_ead_pct"] / 100.0) * (b["s3_lgd_pct"] / 100.0)
        calc_net = 120.0 * (b["pre_ecl_margin_pct"] - calc_ecl) / 100.0
        assert abs(calc_net - b["net_return_nzd_m"]) < 0.005, f"SF2 net identity drift on {bk}"  # SF2
    assert ctrl["active_books"] == 6 and ctrl["drafts_dropped"] == 2  # SF3
    assert fig["falsification"]["f1"]["rigorous"] / fig["falsification"]["f1"]["golden"] >= 5.0  # SF4
    for vk in res["r1"]["variants"]:
        assert fig["variants"][vk]["winner"] == "WAIK-DAIRY"  # SF5
    assert ctrl["s1_target_applicants"] == 9600  # SF6
    assert ctrl["s2_target_accounts"] == 3000  # SF7
    for vk in res["r2"]["variants"]:
        assert fig["variants"][vk]["winner"] == "WAIK-DAIRY"  # SF8
    assert abs(fig["variants"]["V_S2_struct_wls"]["s2"]["AUCK-TECH"] - fig["step2_ead_pct"]["AUCK-TECH"]) < 0.80  # SF9
    assert fig["variants"]["V_S3_weibull_24m"]["winner"] == "WAIK-DAIRY" and fig["variants"]["V_S3_weibull_48m"]["winner"] == "WAIK-DAIRY"  # SF10
    for vk in res["r3"]["variants"]:
        assert fig["variants"][vk]["winner"] == "WAIK-DAIRY"  # SF11
    assert ctrl["s1_dups_dropped"] == 240 and ctrl["s2_dups_dropped"] == 180  # SF12
    assert fig["dedup_neutral_winner"] == "WAIK-DAIRY"  # SF12 duplicate neutrality
    assert ctrl["s1_legacy_mapped"] > 10000 and ctrl["s2_legacy_mapped"] > 2000 and ctrl["s3_legacy_mapped"] > 5000  # SF13
    distractors = {
        "retail_term_deposit_rollovers_2026.csv",
        "branch_atm_cash_replenishments_2026.xlsx",
        "Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf",
    }
    tfiles = set(os.listdir(TARGET_DIR))
    assert distractors.issubset(tfiles) and len(tfiles) == 16  # SF14
    assert ctrl["max_ctrl_diff"] < 0.01, f"Control diff too large: {ctrl['max_ctrl_diff']}"

    # 3. Full 2,744 Cartesian battery & +/-10% perturbations
    assert res["cart_n"] == 2744 and res["cart_flips"] == 0, f"Cartesian flips: {res['cart_flips']}/{res['cart_n']}"
    assert res["cart_min_gap"] >= 0.30, f"Cartesian min gap too thin: {res['cart_min_gap']}"
    assert fig["gap_over_top2_spread"] >= 2.5, f"Gap/spread ratio too low: {fig['gap_over_top2_spread']}"
    assert fig["n_flips_perturbations"] == 0

    # 4. Date bounds & matured 12m window realism
    as_of = dt.date(2026, 12, 31)
    for fn, dcol, max_d in [
        ("sme_credit_offer_outcomes_2021_2025.csv", "offer_date", dt.date(2025, 12, 31)),
        ("primary_overdraft_drawdowns_2022_2026.csv", "default_date", as_of),
        ("sme_workout_resolutions_2020_2026.csv", "default_date", as_of),
    ]:
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                d = dt.date.fromisoformat(r[dcol])
                assert d <= max_d, f"Date after cap in {fn}: {d} > {max_d}"
                if fn == "sme_workout_resolutions_2020_2026.csv" and r["resolution_date"]:
                    rd = dt.date.fromisoformat(r["resolution_date"])
                    assert d < rd <= as_of and rd.weekday() < 5, f"Bad resolution_date in {fn}: {d} -> {rd}"

    # 5. Golden workbook LibreOffice Calc recalculation (zero formula errors!)
    assert os.path.exists(GOLDEN_XLSX) and os.path.exists(GOLDEN_PPTX)
    with tempfile.TemporaryDirectory(prefix="calc_ag12_") as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, GOLDEN_XLSX],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        recalc = os.path.join(td, os.path.basename(GOLDEN_XLSX))
        wb_v = openpyxl.load_workbook(recalc, data_only=True)
        wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_formulas = 0
        for sname in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sname], wb_v[sname]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = ws_v[cell.coordinate].value
                        assert val is not None, f"Null formula result {sname}!{cell.coordinate}"
                        if isinstance(val, str):
                            assert not val.startswith("#"), f"Formula error {sname}!{cell.coordinate}={val}"
        assert n_formulas >= 100, f"Too few live formulas: {n_formulas}"
        assert wb_v["Allocation_Recommendation"]["D15"].value == "WAIK-DAIRY"
        assert abs(float(wb_v["Allocation_Recommendation"]["D17"].value) - fig["books"]["WAIK-DAIRY"]["net_return_nzd_m"]) < 0.002

    # 6. Zero em/en dashes across submission.md, prompt.txt, DESIGN_NOTE.md
    for p in (SUB_PATH, PROMPT_PATH, DESIGN_PATH):
        txt = open(p, encoding="utf-8").read()
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {p}"

    print(f"CHECKS PASS: all SF1-SF14 assertions, {res['cart_n']} Cartesian combos (0 flips), {n_formulas} Calc formulas verified.")


if __name__ == "__main__":
    run_checks()
