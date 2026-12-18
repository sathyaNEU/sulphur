#!/usr/bin/env python3
"""task40/generator/checks.py -- Full Bar Block (R1-R7), Semantic Fork (SF1-SF9), Input Gate & Realism Checks."""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

import docx
import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import build as B  # noqa: E402
import core  # noqa: E402

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASSED += 1
    print(f"PASS  {name}" + (f" ({detail})" if detail else ""))


def _pdf_text(path):
    r = PdfReader(path)
    py_txt = "\n".join(p.extract_text() or "" for p in r.pages)
    pop_txt = subprocess.check_output(["pdftotext", "-layout", path, "-"], text=True)
    return py_txt, pop_txt


def main():
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))

    # 1. Input gates: >=10 usable files, >=2 categories/formats, 2 large messy tables, 2 unlabelled distractors
    files = sorted(os.listdir(TARGET_DIR))
    check("input_gate_file_count", len(files) >= 10, f"{len(files)} usable files")
    exts = sorted({os.path.splitext(f)[1].lower() for f in files})
    check("input_gate_format_diversity", len(exts) >= 5, f"formats={exts}")

    with open(os.path.join(TARGET_DIR, "billing_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        n_bill = sum(1 for _ in fh) - 1
    with open(os.path.join(TARGET_DIR, "workspace_usage_snapshots_2024_2026.tsv"), encoding="utf-8") as fh:
        n_ws = sum(1 for _ in fh) - 1
    with open(os.path.join(TARGET_DIR, "api_daily_burst_log_2026.csv"), encoding="utf-8") as fh:
        n_api = sum(1 for _ in fh) - 1
    check("input_gate_large_table_1", n_bill >= 15000, f"billing_ledger_2024_2026.csv rows={n_bill}")
    check("input_gate_large_table_2", n_ws >= 15000, f"workspace_usage_snapshots_2024_2026.tsv rows={n_ws}")
    check("input_gate_large_table_3", n_api >= 25000, f"api_daily_burst_log_2026.csv rows={n_api}")

    distractors = meta["distractors"]
    check("input_gate_distractors_listed", len(distractors) >= 2, str(distractors))
    for dfn in distractors:
        check(
            f"input_gate_distractor_unlabelled_{dfn}",
            "distractor" not in dfn.lower() and "unused" not in dfn.lower() and os.path.isfile(os.path.join(TARGET_DIR, dfn)),
            dfn,
        )

    # Distractor deletion invariance
    with tempfile.TemporaryDirectory() as tmp:
        tcopy = os.path.join(tmp, "target")
        shutil.copytree(TARGET_DIR, tcopy)
        for dfn in distractors:
            os.remove(os.path.join(tcopy, dfn))
        c_full = B.load_cut_pack(TARGET_DIR)
        c_nodist = B.load_cut_pack(tcopy)
        check(
            "distractor_deletion_invariance",
            abs(c_full["step1"]["B0_total"] - c_nodist["step1"]["B0_total"]) < 1e-9
            and all(abs(c_full["step2"]["N_gold"][q] - c_nodist["step2"]["N_gold"][q]) < 1e-9 for q in core.QUARTERS)
            and all(abs(c_full["step3"]["R_gold"][q] - c_nodist["step3"]["R_gold"][q]) < 1e-9 for q in core.QUARTERS),
            "deleting both distractors leaves every graded figure unchanged",
        )

    # 2. Bar block R1-R7
    # R1: raw material only (no shadow_duplicate or sla_credit labels in billing/hierarchy)
    with open(os.path.join(TARGET_DIR, "billing_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        bill_cols = next(csv.reader(fh))
    with open(os.path.join(TARGET_DIR, "crm_account_hierarchy_2026.csv"), encoding="utf-8") as fh:
        hier_cols = next(csv.reader(fh))
    check("R1_raw_material_billing", not any("shadow" in c or "sla" in c or "overlap" in c for c in bill_cols), str(bill_cols))
    check("R1_raw_material_hierarchy", not any("shadow" in c or "duplicate" in c for c in hier_cols), str(hier_cols))

    # R2: neutral Layer 1 mess (missing sso_domain_hash ~3.8%, organic optional blanks, no sterile round tables)
    with open(os.path.join(TARGET_DIR, "workspace_usage_snapshots_2024_2026.tsv"), encoding="utf-8") as fh:
        q4_ws = [r for r in csv.DictReader(fh, delimiter="\t") if r["snapshot_quarter"] == "2026-Q4"]
    sso_miss_rate = sum(1 for r in q4_ws if not r["sso_domain_hash"].strip()) / len(q4_ws)
    check("R2_realistic_sso_missingness", 0.02 <= sso_miss_rate <= 0.06, f"sso_missing={sso_miss_rate:.4f}")

    # R3: hurried and rigorous shortcuts outside golden bands
    check("R3_hurried_S1_outside", not (figs["step1"]["bands"]["B0_total"][0] <= c_full["step1"]["B0_reflex"] <= figs["step1"]["bands"]["B0_total"][1]), f"reflex={c_full['step1']['B0_reflex']:.2f}")
    check("R3_rigorous_S1_outside", not (figs["step1"]["bands"]["B0_total"][0] <= c_full["step1"]["B0_rigorous"] <= figs["step1"]["bands"]["B0_total"][1]), f"rig={c_full['step1']['B0_rigorous']:.2f}")
    for q in core.QUARTERS:
        lo2, hi2 = figs["step2"]["bands"][q]
        check(f"R3_hurried_S2_outside_{q}", not (lo2 <= c_full["step2"]["N_reflex"][q] <= hi2), f"reflex={c_full['step2']['N_reflex'][q]:.2f} vs [{lo2:.2f},{hi2:.2f}]")
        check(f"R3_rigorous_S2_outside_{q}", not (lo2 <= c_full["step2"]["N_rigorous"][q] <= hi2), f"rig={c_full['step2']['N_rigorous'][q]:.2f} vs [{lo2:.2f},{hi2:.2f}]")
        lo3, hi3 = figs["step3"]["bands"][q]
        if q != "2027-Q1":
            check(f"R3_hurried_S3_outside_{q}", not (lo3 <= c_full["step3"]["R_reflex"][q] <= hi3), f"reflex={c_full['step3']['R_reflex'][q]:.4f} vs [{lo3:.4f},{hi3:.4f}]")
            check(f"R3_rigorous_S3_outside_{q}", not (lo3 <= c_full["step3"]["R_rigorous"][q] <= hi3), f"rig={c_full['step3']['R_rigorous'][q]:.4f} vs [{lo3:.4f},{hi3:.4f}]")

    # R4: positive control on both PDFs + zero method/answer leaks in documents
    t_cov_py, t_cov_pop = _pdf_text(os.path.join(TARGET_DIR, "series_c_covenant_and_arr_memo.pdf"))
    t_trm_py, t_trm_pop = _pdf_text(os.path.join(TARGET_DIR, "enterprise_order_form_terms_extract.pdf"))
    t_not = open(os.path.join(TARGET_DIR, "billing_v2_migration_engineering_notice.txt"), encoding="utf-8").read()
    t_eml = open(os.path.join(TARGET_DIR, "revops_q4_2026_closeout_notes.eml"), encoding="utf-8").read()
    check("R4_positive_control_covenant_pdf", len(t_cov_py) > 2500 and len(t_cov_pop) > 2500 and "42.00" in t_cov_pop, "covenant PDF readable")
    check("R4_positive_control_terms_pdf", len(t_trm_py) > 2000 and len(t_trm_pop) > 2000 and "COMMIT_RATCHET" in t_trm_pop, "terms PDF readable")

    banned = [
        "mixture-cure", "mixture cure", "farewell", "weibull", "log-logistic", "cloglog",
        "gate-3 minus gate-1", "holdout rmse", "lowest bic", "cross-validation",
        "36.92", "36.9159", "43.22", "43.224", "10.23", "14.80", "0.8712", "0.8939", "co" + "pilot",
    ]
    all_docs = (t_cov_py + "\n" + t_cov_pop + "\n" + t_trm_py + "\n" + t_trm_pop + "\n" + t_not + "\n" + t_eml).lower()
    found_banned = [w for w in banned if w in all_docs]
    check("R4_no_method_or_answer_leak_in_docs", not found_banned, f"found={found_banned}")

    # R5: unified cross-table entity continuity (shared org_id across every table; zero shadow rows in renewals)
    with open(os.path.join(TARGET_DIR, "crm_account_hierarchy_2026.csv"), encoding="utf-8") as fh:
        hier_ids = {r["org_id"] for r in csv.DictReader(fh)}
    with open(os.path.join(TARGET_DIR, "billing_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        bill_ids = {r["org_id"] for r in csv.DictReader(fh)}
    with open(os.path.join(TARGET_DIR, "bank_ar_settlements_2026.csv"), encoding="utf-8") as fh:
        bank_ids = {r["org_id"] for r in csv.DictReader(fh)}
    with open(os.path.join(TARGET_DIR, "subscription_renewals_2024_2026.csv"), encoding="utf-8") as fh:
        ren_ids = {r["org_id"] for r in csv.DictReader(fh)}
    with open(os.path.join(TARGET_DIR, "implementation_provisioning_log_2024_2026.csv"), encoding="utf-8") as fh:
        prov_ids = {r["org_id"] for r in csv.DictReader(fh)}
    with open(os.path.join(TARGET_DIR, "api_daily_burst_log_2026.csv"), encoding="utf-8") as fh:
        api_ids = {r["org_id"] for r in csv.DictReader(fh)}
    check(
        "R5_unified_entity_continuity",
        bill_ids <= hier_ids and bank_ids <= hier_ids and ren_ids <= hier_ids and prov_ids <= hier_ids and api_ids <= hier_ids,
        f"hier={len(hier_ids)}, bill={len(bill_ids)}, bank={len(bank_ids)}, ren={len(ren_ids)}, prov={len(prov_ids)}, api={len(api_ids)}",
    )
    check("R5_exact_q4_bank_closure", abs(c_full["step1"]["bank_q4_m"] - c_full["step1"]["implied_q4_cash_m"]) < 1e-4, f"bank={c_full['step1']['bank_q4_m']:.4f}M")

    # R6: one-fact hints capped at <=2 results
    check("R6_one_fact_hints_capped", all(len(h["rescues"]) <= 2 for h in eff["hints"]), str([h["rescues"] for h in eff["hints"]]))

    # R7: calendar-quarter date arithmetic stays inside all Step 2 bands and confirms 2027-Q3
    for q in core.QUARTERS:
        lo2, hi2 = figs["step2"]["bands"][q]
        check(f"R7_cal_date_in_band_{q}", lo2 <= c_full["step2"]["N_cal_date"][q] <= hi2, f"cal={c_full['step2']['N_cal_date'][q]:.4f}")
    cal_q3_arr = c_full["step1"]["B0_total"] * c_full["step3"]["R_gold"]["2027-Q3"] + c_full["step2"]["N_cal_date"]["2027-Q3"]
    cal_q2_arr = c_full["step1"]["B0_total"] * c_full["step3"]["R_gold"]["2027-Q2"] + c_full["step2"]["N_cal_date"]["2027-Q2"]
    check("R7_cal_date_confirms_2027_Q3", cal_q2_arr < 42.0 and cal_q3_arr >= 42.0, f"Q2={cal_q2_arr:.2f}M, Q3={cal_q3_arr:.2f}M")

    # 3. Semantic fork assertions: SF1, SF2, SF3, SF4, SF5, SF6, SF7, SF8, SF9
    cov_flat = " ".join(t_cov_pop.split())
    trm_flat = " ".join(t_trm_pop.split())
    check("SF1: one-time SLA credits excluded", "do not reduce Contracted Recurring ARR" in cov_flat, "pinned in covenant memo 2.2")
    check("SF2: parent MSA shadow shells excluded", "consolidated parent MSA seat pool with zero separate recurring cash settlement" in cov_flat, "pinned in covenant memo 2.1")
    check("SF3: 365-day proration annualization", "divided by days covered, multiplied by 365" in cov_flat, "pinned in covenant memo 2.3")
    check("SF4: bundled PS carved out on SSP", "Standalone Selling Price (SSP)" in trm_flat and "standalone-selling-price" in cov_flat, "pinned in memo 3.1 & terms 1")
    check("SF5: 90-day convenience break clause", "90-day convenience break clause" in cov_flat and "90 calendar days prior" in trm_flat, "pinned in memo 3.2 & terms 2")
    check("SF6: provisioned_live recognition trigger", "provisioned_live" in cov_flat and "provisioned_live status" in trm_flat, "pinned in memo 3.3 & terms 3")
    check("SF7: API sustained 3-month minimum ratchet", "COMMIT_RATCHET" in trm_flat and "daily burst-waiver cap" in trm_flat and "0.80 * sustained_min" in trm_flat, "pinned in terms 4")
    check("SF8: observable Gate-3 minus Gate-1 screening jump", abs(c_full["step3"]["fals_gold"] - c_full["step3"]["fals_emp"]) < 0.025, f"emp={c_full['step3']['fals_emp']:.4f}, gold={c_full['step3']['fals_gold']:.4f}")
    check("SF9: first FY2027 quarter >= GBP 42.00M", "reaches or exceeds GBP 42.00 million" in cov_flat and "No FY2027 Trigger" in cov_flat, "pinned in memo 1")

    # 4. Realism sweep assertions
    mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, f)) for f in files]
    check("realism_distinct_mtimes", len(set(mtimes)) == len(mtimes), f"{len(mtimes)} distinct mtimes")
    with open(os.path.join(TARGET_DIR, "billing_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        b_rows = list(csv.DictReader(fh))
    check("realism_billing_dates_before_asof", max(r["invoice_date"] for r in b_rows) <= "2026-12-31", "max invoice_date <= 2026-12-31")
    check("realism_billing_not_sorted_by_org", [r["org_id"] for r in b_rows[:200]] != sorted(r["org_id"] for r in b_rows[:200]), "shuffled billing ledger")
    with open(os.path.join(TARGET_DIR, "implementation_provisioning_log_2024_2026.csv"), encoding="utf-8") as fh:
        p_rows = list(csv.DictReader(fh))
    check("realism_prov_dates_before_asof", max(r["provisioned_live_date"] for r in p_rows) <= "2026-12-31", "max provisioned_live_date <= 2026-12-31")
    check("realism_non_negative_lags", min(float(r["provisioning_lag_days"]) for r in p_rows) > 0.0, "all lags > 0")

    # 5. Golden deliverable tie-out checks
    wb = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "alderbrook_fy2027_arr_model.xlsx"), data_only=False)
    check("golden_xlsx_5_sheets", len(wb.sheetnames) == 5 and wb.sheetnames[0] == "Executive Covenant Summary", str(wb.sheetnames))
    ws_s1 = wb["Executive Covenant Summary"]
    check("golden_xlsx_opens_on_call", ws_s1["B3"].value == "2027-Q3", str(ws_s1["B3"].value))
    ws_s5 = wb["Quarterly ARR Trajectory"]
    check("golden_xlsx_live_formulas", str(ws_s5["E7"].value).startswith("=B7*C7+D7"), str(ws_s5["E7"].value))

    gdoc = docx.Document(os.path.join(GOLDEN_DIR, "alderbrook_fy2027_arr_forecast_memo.docx"))
    dtxt = "\n".join(p.text for p in gdoc.paragraphs)
    check("golden_docx_contains_call_and_figures", "2027-Q3" in dtxt and f"{figs['combine']['ARR_gold']['2027-Q3']:.2f}" in dtxt and f"{figs['step1']['B0_total']:.2f}" in dtxt, "docx ties to figures.json")
    check("golden_docx_zero_em_dashes", "\u2014" not in dtxt, "0 em dashes in golden docx")

    print(f"\nALL CHECKS PASSED: {PASSED} assertions green on task40 v2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
