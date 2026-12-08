#!/usr/bin/env python3
"""Comprehensive SF1-SF12, relational integrity, H9/H16, stability, and LibreOffice Calc formula checks for ag_task10 v3."""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run_checks():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    br = fig["branches"]
    order = fig["desc_order"]
    ctrl = fig["controls"]

    # SF1: Decision metric & inclusive >= 0.00 EUR M threshold clearance
    assert fig["threshold_surplus_eur_m"] == 0.00, "SF1 threshold must be 0.00 EUR M"
    assert fig["min_margin_val"] >= 1.50, f"SF1 min margin too thin: {fig['min_margin_val']}"
    for b, rec in br.items():
        expected_call = "Switch to Proposed Program" if rec["net_surplus_exact"] >= 0.00 else "Retain Existing Treaty"
        assert rec["renewal_decision"] == expected_call, f"SF1 call mismatch on {b}"

    # SF2: Binding FIRM_2027 quote scope (3 INDICATIVE_2026 rows dropped)
    assert ctrl["firm_quotes_retained"] == 7, "SF2 must retain exactly 7 FIRM_2027 quotes"
    assert ctrl["indicative_quotes_dropped"] == 3, "SF2 must drop exactly 3 INDICATIVE_2026 quotes"

    # SF3: Legacy Q1-2024 branch codes mapped 1-to-1 via crosswalk
    xwalk = _read_csv(os.path.join(TARGET_DIR, "branch_code_crosswalk.csv"))
    assert len(xwalk) == 7 and len({r["legacy_branch_code"] for r in xwalk}) == 7, "SF3 crosswalk incomplete"
    leg_codes = {r["legacy_branch_code"] for r in xwalk}
    prop_raw = _read_csv(os.path.join(TARGET_DIR, "site_property_claims_2019_2026.csv"))
    assert any(r["branch_code"] in leg_codes for r in prop_raw), "SF3 expected legacy codes in property claims"

    # SF4: Exact duplicate batch replay rows deduplicated cleanly on primary keys
    assert ctrl["prop_dups_dropped"] == 68, f"SF4 prop dups {ctrl['prop_dups_dropped']}"
    assert ctrl["wcl_dups_dropped"] == 195, f"SF4 wcl dups {ctrl['wcl_dups_dropped']}"
    assert ctrl["mbp_dups_dropped"] == 165, f"SF4 mbp dups {ctrl['mbp_dups_dropped']}"

    # SF5: Step 1 72-hour occurrence hours clause and 48h/72h/96h/single-linkage agreement
    assert fig["xol_terms"]["hours_clause"] == 72, "SF5 hours clause must be 72"
    for vk in ("V_S1_window_48h", "V_S1_window_96h", "V_S1_single_linkage_72h"):
        max_d = max(abs(fig["variants"][vk]["s1"][b] - br[b]["s1_xol_eur_m"]) for b in order)
        assert max_d <= 0.15, f"SF5 {vk} diverged by {max_d}"

    # SF6: Step 1 8+ blind estimator family holds 7/7 calls inside bands
    for vk, vobj in fig["variants"].items():
        if vk.startswith("V_S1_"):
            for b in order:
                lo, hi = br[b]["s1_band"]
                assert lo - 1e-6 <= vobj["s1"][b] <= hi + 1e-6, f"SF6 {vk} {b} outside S1 band"

    # SF7: Step 2 working-layer claims capped <= 250 kEUR and reconcile 100% to captive_settlement_ledger
    wcl_raw = _read_csv(os.path.join(TARGET_DIR, "subsidiary_working_losses_2019_2026.csv"))
    seen_w = set()
    wcl_by_ys = {}
    for r in wcl_raw:
        if r["working_claim_id"] in seen_w:
            continue
        seen_w.add(r["working_claim_id"])
        amt = float(r["settled_loss_keur"])
        assert 0.0 < amt <= 250.0, f"SF7 claim cap violated: {amt}"
        assert r["claim_layer"] == "WORKING_GL", "SF7 unexpected claim_layer"
        k = (int(r["policy_year"]), r["subsidiary_id"])
        wcl_by_ys[k] = wcl_by_ys.get(k, 0.0) + amt / 1000.0
    hier = _read_csv(os.path.join(TARGET_DIR, "corporate_group_hierarchy_2019_2027.csv"))
    sub_to_grp = {(int(r["effective_year"]), r["subsidiary_id"]): r["parent_group_id"] for r in hier}
    grp_yr_sum = {}
    for (yr, sid), val in wcl_by_ys.items():
        g = sub_to_grp[(yr, sid)]
        grp_yr_sum[(yr, g)] = grp_yr_sum.get((yr, g), 0.0) + val
    led = _read_csv(os.path.join(TARGET_DIR, "captive_settlement_ledger_2019_2026.csv"))
    for r in led:
        k = (int(r["settlement_year"]), r["parent_group_id"])
        diff = abs(grp_yr_sum.get(k, 0.0) - float(r["group_working_loss_eur_m"]))
        assert diff <= 0.001, f"SF7 ledger mismatch on {k}: {diff}"

    # SF8: Step 2 effective 2027 ownership & exact pro-rata MC agreement
    max_prorata_diff = max(abs(fig["variants"]["V_S2_exact_prorata_mc"]["s2"][b] - br[b]["s2_captive_eur_m"]) for b in order)
    assert max_prorata_diff <= 0.15, f"SF8 exact pro-rata MC diff too large: {max_prorata_diff}"

    # SF9: Step 2 8+ blind volatility estimators hold 7/7 calls inside bands
    for vk, vobj in fig["variants"].items():
        if vk.startswith("V_S2_"):
            for b in order:
                lo, hi = br[b]["s2_band"]
                assert lo - 1e-6 <= vobj["s2"][b] <= hi + 1e-6, f"SF9 {vk} {b} outside S2 band"

    # SF10: Step 3 incremental compliance netting (P_2027 - P_2026) vs over-correction
    assert br["GREN-ELEC"]["p2026_compliance_pct"] >= 65.0, "SF10 GREN-ELEC baseline compliance too low"
    assert br["TOUL-AERO"]["p2026_compliance_pct"] <= 30.0, "SF10 TOUL-AERO baseline compliance too high"
    assert fig["routes"]["over_S3"]["surp"]["GREN-ELEC"] > 0.0, "SF10 over_S3 must flip GREN-ELEC"

    # SF11: Step 3 9+ blind IV estimators (including plant-quarter & plant-count P_2026) hold 7/7 calls inside bands
    for vk, vobj in fig["variants"].items():
        if vk.startswith("V_S3_"):
            for b in order:
                lo, hi = br[b]["s3_band"]
                assert lo - 1e-6 <= vobj["s3"][b] <= hi + 1e-6, f"SF11 {vk} {b} outside S3 band"
    max_qtr_diff = max(abs(fig["variants"]["V_S3_plant_quarter_2sls"]["s3"][b] - br[b]["s3_iot_eur_m"]) for b in order)
    assert max_qtr_diff <= 0.02, f"SF11 plant-quarter vs plant-year diff: {max_qtr_diff}"

    # SF12: Unlabelled corporate distractors present in target.zip and zero hints/file-lists (H9/H16)
    target_files = sorted(os.listdir(TARGET_DIR))
    assert len(target_files) == 18, f"SF12 expected 18 files, found {len(target_files)}"
    for dist in ("mair_real_estate_office_leases_2026.csv", "lyon_hq_it_helpdesk_tickets_2026.xlsx", "MAIR_ESG_Commuting_Survey_2026.pdf"):
        assert dist in target_files, f"SF12 missing distractor {dist}"

    # Full Cartesian & perturbation stability
    assert fig["cartesian"]["n_combos"] >= 1000 and fig["cartesian"]["n_flips"] == 0, "Cartesian stability failed"
    assert fig["perturbations_5pct"]["n_tests"] == 6 and fig["perturbations_5pct"]["n_flips"] == 0, "Perturbation stability failed"

    # Zero em/en dashes and zero -0.00 formatting in prompt, submission, and golden CSV
    for path in (PROMPT_PATH, SUB_PATH, os.path.join(GOLDEN_DIR, "mair_reinsurance_renewal_2027.csv")):
        txt = open(path, encoding="utf-8").read()
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {path}"
        assert "-0.00" not in txt, f"-0.00 formatting found in {path}"

    # Submission format checks: zero markdown tables, zero Critical Components
    sub_txt = open(SUB_PATH, encoding="utf-8").read()
    assert "\n|---" not in sub_txt and "## Critical Components" not in sub_txt, "Submission format rule violated"

    # LibreOffice Calc headless formula evaluation on golden workbook!
    xlsx_src = os.path.join(GOLDEN_DIR, "mair_reinsurance_renewal_2027.xlsx")
    with tempfile.TemporaryDirectory(prefix="calc_ag10_") as tmpd:
        res = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, xlsx_src],
            capture_output=True, text=True, check=True,
        )
        eval_path = os.path.join(tmpd, os.path.basename(xlsx_src))
        wb_eval = openpyxl.load_workbook(eval_path, data_only=True)
        for sname in wb_eval.sheetnames:
            ws = wb_eval[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and any(err in val for err in ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")):
                        raise AssertionError(f"Calc formula error in {sname}: {val}")

        ws_br = wb_eval["Branch_Renewal_2027"]
        for idx_b, b in enumerate(order):
            r_i = 5 + idx_b
            rec = br[b]
            assert ws_br.cell(row=r_i, column=2).value == b
            assert abs(float(ws_br.cell(row=r_i, column=4).value) - rec["s1_xol_exact"]) < 1e-4, f"Calc S1 {b}"
            assert abs(float(ws_br.cell(row=r_i, column=5).value) - rec["s2_captive_exact"]) < 1e-4, f"Calc S2 {b}"
            assert abs(float(ws_br.cell(row=r_i, column=6).value) - rec["s3_iot_exact"]) < 1e-4, f"Calc S3 {b}"
            assert abs(float(ws_br.cell(row=r_i, column=7).value) - rec["gross_benefit_exact"]) < 1e-4, f"Calc Gross {b}"
            assert abs(float(ws_br.cell(row=r_i, column=9).value) - rec["net_surplus_exact"]) < 1e-4, f"Calc Surplus {b}"
            assert ws_br.cell(row=r_i, column=10).value == rec["renewal_decision"], f"Calc Decision {b}"

        ws_ex = wb_eval["Executive_Summary"]
        assert int(ws_ex["B5"].value) == 4, f"Calc Switch count {ws_ex['B5'].value}"
        assert int(ws_ex["B6"].value) == 3, f"Calc Retain count {ws_ex['B6'].value}"
        assert abs(float(ws_ex["B7"].value) - fig["portfolio_totals"]["switch_group_net_surplus_eur_m"]) < 0.02
        assert abs(float(ws_ex["B10"].value) - fig["min_margin_val"]) < 0.02
        wb_eval.close()

    print("ALL ag_task10 v3 CHECKS PASSED (SF1-SF12, relational integrity, 0/1,000 Cartesian flips, Calc formula audit).")


if __name__ == "__main__":
    run_checks()
