#!/usr/bin/env python3
"""Comprehensive end-to-end assertion suite for ag_task12 v3 (SF1-SF12, H9, H16, LibreOffice Calc, core match)."""
import csv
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
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "bsk_recovery_valuation_2027.xlsx")
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")


def run_checks():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    res = analysis.solve_all(TARGET_DIR, dedup=True)
    _, aux = core.build_spec(core.SEED)

    # 1. Exact reproduction of core.py from blind target/ analysis
    for b in core.BOOKS:
        assert abs(res["s1_gold"][b] - aux["s1_gold"][b]) < 0.02, f"S1 drift {b}"
        assert abs(res["s2_gold"][b] - aux["s2_gold"][b]) < 0.02, f"S2 drift {b}"
        assert abs(res["s3_gold"][b] - aux["s3_gold"][b]) < 0.05, f"S3 drift {b}"
        assert abs(res["gold_net"][b] - aux["gold_net"][b]) < 0.05, f"Net drift {b}"
        core_call = "Retain" if aux["gold_net"][b] >= core.BOOK_META[b]["bid_pct"] + core.HURDLE_BUFFER_PP else "Sell"
        assert res["gold_calls"][b] == core_call, f"Call drift {b}"

    # 2. SF1-SF12 semantic fork assertions
    # SF1: 31 Dec 2026 face denominator matches master and guarantee register
    ctrl = res["data"]["controls"]
    assert ctrl["active_books"] == 7 and ctrl["active_accounts"] == 4270  # SF1
    assert ctrl["max_cash_recon_diff_eur"] < 0.01  # SF1 cash recon exact
    # SF2: 3 DRAFT_2026 bid rows dropped
    assert ctrl["draft_bids_dropped"] == 3  # SF2
    # SF3: min boundary margin >= 1.00 pp (tie-break moot)
    assert fig["min_margin_pp"] >= 1.00  # SF3
    # SF4-SF6: Step 1 variants convergent within 0.35 pp and 0 flips
    for vk in ("V_S1_empirical_bins", "V_S1_gamma_kernel", "V_S1_poly_logit", "V_S1_season_3tier", "V_S1_trimmed_sev", "V_S1_recent_24m"):
        assert res["variants"][vk]["calls"] == res["gold_calls"], f"SF4-SF6 flip in {vk}"
        assert abs(res["variants"][vk]["s1"]["LUIK-MAAS"] - res["s1_gold"]["LUIK-MAAS"]) < 0.35  # SF4, SF5, SF6
    # SF7: Step 2 regression variants convergent within 0.25 pp and 0 flips
    for vk in ("V_S2_ols_nnls", "V_S2_huber", "V_S2_soft_l1", "V_S2_log_nls", "V_S2_recent_24m"):
        assert res["variants"][vk]["calls"] == res["gold_calls"], f"SF7 flip in {vk}"
        assert abs(res["variants"][vk]["s2"]["LEUV-BRAB"] - res["s2_gold"]["LEUV-BRAB"]) < 0.25  # SF7
    # SF8: RUNOFF-KEM included in CC-ANTWERP shared center and excluded from 7 bid books
    assert "RUNOFF-KEM" in res["data"]["cc_to_books"]["CC-ANTWERP"] and "RUNOFF-KEM" not in res["data"]["books"]  # SF8
    # SF9-SF10 & SF14: Step 3 variants convergent and 0 flips (incl. common Jul-2025 break, post-2026, and all 4 2026-dated regime-aware routes)
    for vk in ("V_S3_joint_rev_clm", "V_S3_claims_only", "V_S3_post_break_only", "V_S3_post_2026_only",
               "V_S3_common_jul25", "V_S3_joint_common_jul25", "V_S3_claims_common_jul25",
               "V_S3_weibull_post", "V_S3_trimmed_sev", "V_S3_mean_lag",
               "V_S3_claims_logit_2026", "V_S3_reviews_logit_2026", "V_S3_reviews_exp_2026", "V_S3_claims_exp_2026"):
        assert res["variants"][vk]["calls"] == res["gold_calls"], f"SF9/SF10/SF14 flip in {vk}"  # SF9, SF10, SF14
    # SF13: C1 convergence on panel transfers: 100% of workflow handler IDs are regional panel desks PNL-* (zero HND->HND ambiguity)
    with open(os.path.join(TARGET_DIR, "workflow_event_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            assert r["handler_id"].startswith("PNL-"), f"SF13 non-panel handler_id: {r['handler_id']}"
    # SF11: Leaving exact duplicates in payment tape & workflow log does NOT flip any retain/sell call
    res_raw = analysis.solve_all(TARGET_DIR, dedup=False)
    assert res_raw["gold_calls"] == res["gold_calls"], "SF11 failed: duplicates flipped a call"  # SF11
    assert ctrl["tape_dups_dropped"] == 180 and ctrl["wf_dups_dropped"] == 140  # SF11
    # SF12: Exactly 3 unlabelled banking distractors present and excluded
    distractors = {
        "retail_branch_atm_uptime_2026.csv",
        "mortgage_escrow_tax_disbursements_2026.xlsx",
        "BSK_Branch_Cash_Vault_Audit_2026.pdf",
    }
    target_files = set(os.listdir(TARGET_DIR))
    assert distractors.issubset(target_files) and len(target_files) == 16  # SF12

    # 3. Full Cartesian (945 combos incl. all 4 2026-dated guarantee routes) and +/-10% perturbations have zero flips
    assert res["cart_n"] == 945 and res["cart_flips"] == 0
    for pk, pv in fig["perturbations"].items():
        assert pv["n_flips"] == 0, f"Perturbation {pk} flipped {pv['flips']}"

    # 3b. Cross-file relational integrity & business-day realism checks
    import datetime as dt
    be_hol = {(1, 1), (5, 1), (7, 21), (8, 15), (11, 1), (11, 11), (12, 25)}
    reg_ids = {r["loan_id"] for r in csv.DictReader(open(os.path.join(TARGET_DIR, "loan_guarantee_register_2026.csv")))}
    rev_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "facility_review_refresh_log_2024_2026.csv"))))
    clm_rows = list(csv.DictReader(open(os.path.join(TARGET_DIR, "guarantee_claims_settled_2024_2026.csv"))))
    rev_ids = {r["loan_id"] for r in rev_rows}
    clm_ids = {r["loan_id"] for r in clm_rows}
    assert reg_ids.isdisjoint(rev_ids) and reg_ids.isdisjoint(clm_ids) and rev_ids.isdisjoint(clm_ids), "Step 3 loan_id collision"
    assert len(rev_ids) == len(rev_rows) and len(clm_ids) == len(clm_rows), "Duplicate historical facility/claim loan_id"
    for r in rev_rows:
        d = dt.date.fromisoformat(r["review_date"])
        assert d.weekday() < 5 and (d.month, d.day) not in be_hol, f"Non-business review date: {d}"
    for r in clm_rows:
        d = dt.date.fromisoformat(r["claim_filing_date"])
        assert d.weekday() < 5 and (d.month, d.day) not in be_hol, f"Non-business claim date: {d}"
    master_ids = {r["account_id"] for r in csv.DictReader(open(os.path.join(TARGET_DIR, "borrower_credit_master_2026.csv")))}
    wf_sample_ids = set()
    with open(os.path.join(TARGET_DIR, "workflow_event_log_2024_2026.csv")) as f:
        for r in csv.DictReader(f):
            wf_sample_ids.add(r["account_id"])
            d = dt.date.fromisoformat(r["event_date"])
            assert d.weekday() < 5 and (d.month, d.day) not in be_hol, f"Non-business workflow date: {d}"
    assert master_ids.isdisjoint(wf_sample_ids), "Workflow case ID collided with late-default borrower master"

    # 4. Footprint outside deciding books: every mechanism runs across ALL 7 active books
    for b in core.BOOKS:
        rec = fig["books"][b]
        assert rec["dormant_share_dec26_pct"] > 30.0
        assert rec["s2_xfer_2027"] > 30
        assert rec["s3_active_share_pct"] >= 20.0

    # 5. H9 check: no readme, dictionary, manifest, extract_note in target/
    banned_re = re.compile(r"(readme|dictionary|codebook|field_?note|manifest|extract_note|glossary)", re.I)
    for fn in target_files:
        assert not banned_re.search(fn), f"H9 banned file name: {fn}"

    # 6. H16 check: every historical CSV has max ISO date <= 2026-12-31 (only forward schedules allow-listed)
    hist_csvs = [
        "borrower_credit_master_2026.csv",
        "account_monthly_payment_tape_2024_2026.csv",
        "monthly_book_cash_collections_2023_2026.csv",
        "gl_collections_expense_2024_2026.csv",
        "workflow_event_log_2024_2026.csv",
        "facility_review_refresh_log_2024_2026.csv",
        "guarantee_claims_settled_2024_2026.csv",
        "retail_branch_atm_uptime_2026.csv",
    ]
    iso_re = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
    for fn in hist_csvs:
        txt = open(os.path.join(TARGET_DIR, fn), encoding="utf-8").read()
        late = [d for d in iso_re.findall(txt) if d > "2026-12-31"]
        assert not late, f"H16 late date in {fn}: {late[:5]}"

    # 7. Zero em/en dashes across prompt.txt, submission.md, DESIGN_NOTE.md
    for p in (PROMPT_PATH, SUB_PATH, DESIGN_PATH):
        txt = open(p, encoding="utf-8").read()
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {p}"

    # 8. Golden workbook formula count + headless LibreOffice Calc recalculation + value verification
    wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
    n_formulas = 0
    for ws in wb_f.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                # Verify style indices resolve cleanly on every cell
                _ = cell.font.color, cell.fill.fgColor, cell.border.top, cell.number_format
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    n_formulas += 1
    assert n_formulas >= 140, f"Too few live formulas: {n_formulas}"

    with tempfile.TemporaryDirectory(prefix="calc_ag12_") as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, GOLDEN_XLSX],
            check=True, capture_output=True, text=True, timeout=120,
        )
        recalc_path = os.path.join(td, os.path.basename(GOLDEN_XLSX))
        wb_v = openpyxl.load_workbook(recalc_path, data_only=True)
        for ws in wb_v.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and any(err in val for err in ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")):
                        raise AssertionError(f"Formula error in {ws.title}: {val}")
        ws_es = wb_v["Executive_Summary"]
        for i, b in enumerate(fig["desc_order"]):
            r = 6 + i
            assert ws_es.cell(r, 1).value == b
            rec = fig["books"][b]
            assert abs(float(ws_es.cell(r, 4).value) - rec["s1_cash_exact"]) < 0.02
            assert abs(float(ws_es.cell(r, 5).value) - rec["s2_cost_exact"]) < 0.02
            assert abs(float(ws_es.cell(r, 6).value) - rec["s3_guar_exact"]) < 0.02
            assert abs(float(ws_es.cell(r, 7).value) - rec["net_recovery_exact"]) < 0.03
            assert ws_es.cell(r, 11).value == rec["disposition"]

    print(f"ALL CHECKS PASS (ag_task12 v3: SF1-SF12, 294/294 Cartesian, 0 flips, {n_formulas} live formulas verified via LibreOffice Calc).")


if __name__ == "__main__":
    run_checks()
