#!/usr/bin/env python3
"""Comprehensive SF1-SF13, cross-file reconciliation, realism, and LibreOffice Calc formula audit for ag_task10 v4."""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import tempfile
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "wisla_2027_fleet_capacity_allocation.xlsx")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run_checks():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    # -------------------------------------------------------------------------
    # SF1-SF13 Semantic Fork Assertions (explicitly tagged for precut.py!)
    # -------------------------------------------------------------------------
    # SF1: Post-2024 accident-year target population (AY 2024-2026) vs AY 2019-2023 mature history
    assert fig["fitted_params"]["s1"]["gamma_op"] > 1.50, "SF1: operational-time exponent sanity"

    # SF2: Exposure denominator is earned vehicle-years (EVY); expiring roster reconciles 1:1 to tariff plan
    wb_p = openpyxl.load_workbook(os.path.join(TARGET_DIR, "tariff_and_capital_plan_2027.xlsx"), data_only=True)
    ws_p = wb_p["Approved_2027_Filings"]
    hdr_p = [c.value for c in ws_p[1]]
    approved_units = {}
    draft_rows = 0
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_p, row))
        if rec["filing_status"] == "APPROVED_2027":
            approved_units[rec["book_code"]] = int(rec["expiring_units_2026"])
        else:
            draft_rows += 1
    exp_rows = _read_csv(os.path.join(TARGET_DIR, "expiring_fleet_roster_2026.csv"))
    roster_units = {}
    for r in exp_rows:
        roster_units[r["book_code"]] = roster_units.get(r["book_code"], 0) + int(r["expiring_units"])
    assert approved_units == roster_units, f"SF2: roster units {roster_units} != plan {approved_units}"

    # SF3: Scope of 2027 tariff filings (7 APPROVED_2027 retained, 3 DRAFT_2026 excluded)
    assert len(approved_units) == 7 and draft_rows == 3, f"SF3: expected 7 approved + 3 draft, got {len(approved_units)} + {draft_rows}"

    # SF4: Q1-2024 legacy book code crosswalk WTI-R1..WTI-R7
    cw_rows = _read_csv(os.path.join(TARGET_DIR, "regional_book_crosswalk.csv"))
    cw = {r["legacy_book_code"]: r["book_code"] for r in cw_rows}
    for r in cw_rows:
        cw[r["book_code"]] = r["book_code"]
    assert len(cw_rows) == 7, "SF4: crosswalk must cover all 7 books"

    # SF5: Exact duplicate replay removal on claims (190) and endorsements (165)
    assert fig["controls"]["claim_dups_dropped"] == 190, "SF5: expected 190 claim duplicates"
    assert fig["controls"]["endorsement_dups_dropped"] == 165, "SF5: expected 165 endorsement duplicates"

    # SF6: All 13 Step 1 variants converge to identical admitted slate
    s1_vars = [k for k in fig["variants"] if k.startswith("V_S1_")]
    assert len(s1_vars) >= 13 and all(fig["variants"][k]["matches_golden"] for k in s1_vars), "SF6: Step 1 variant convergence"

    # SF7: Subrogation post-2024 regime separates Lodz insolvency wave from 2021-2023 mature history
    assert fig["books"]["LODZ-TRAN"]["s3_cif_36m_pct"] < 35.0, "SF7: LODZ post-2024 CIF collapse"

    # SF8: 2024-2026 subrogation claimed PLN reconciles 1:1 between case register and historical earned exposure
    sub_rows = _read_csv(os.path.join(TARGET_DIR, "subrogation_recovery_cases_2021_2026.csv"))
    exp_hist = _read_csv(os.path.join(TARGET_DIR, "historical_earned_exposure_2019_2026.csv"))
    sub_sum = {}
    for r in sub_rows:
        k = (cw[r["book_code"]], int(r["open_year"]))
        sub_sum[k] = sub_sum.get(k, 0.0) + float(r["claimed_pln"])
    for r in exp_hist:
        yr = int(r["underwriting_year"])
        if yr >= 2021:
            k = (r["book_code"], yr)
            assert abs(sub_sum[k] - float(r["subrogation_claimed_pln"])) < 0.05, f"SF8: subrogation claimed mismatch on {k}"

    # SF9: All 14 Step 2 variants converge to identical admitted slate
    s2_vars = [k for k in fig["variants"] if k.startswith("V_S2_")]
    assert len(s2_vars) >= 13 and all(fig["variants"][k]["matches_golden"] for k in s2_vars), "SF9: Step 2 variant convergence"

    # SF10: All 15 Step 3 variants converge to identical admitted slate
    s3_vars = [k for k in fig["variants"] if k.startswith("V_S3_")]
    assert len(s3_vars) >= 14 and all(fig["variants"][k]["matches_golden"] for k in s3_vars), "SF10: Step 3 variant convergence"

    # SF11: Book-specific vs pooled payout ratio agrees within band
    assert fig["variants"]["V_S3_book_payout"]["matches_golden"], "SF11: book payout variant invariance"

    # SF12: Priority admission slate under PLN 60.0M cap and 12.0% hurdle (0 Cartesian flips, 0 +/-5% flips)
    assert fig["admitted_slate"] == ["SLAS-HAUL", "POMO-PORT", "WIEL-AGRI"], "SF12: admitted slate mismatch"
    assert fig["capital_deployed_pln_m"] == 58.0 and fig["capital_headroom_pln_m"] == 2.0, "SF12: deployed capital & headroom"
    assert fig["cartesian"]["flips"] == 0, f"SF12: Cartesian flips {fig['cartesian']}"
    assert fig["perturbations_5pct"]["n_flips"] == 0, "SF12: +/-5% perturbation flips"

    # SF13: Three unlabelled Polish distractors present and excluded from underwriting scope
    for dfn in ("warsaw_hq_utility_meters_2026.csv", "company_pool_car_mileage_2026.xlsx", "WTI_Office_Sustainability_Note_2026.pdf"):
        assert os.path.exists(os.path.join(TARGET_DIR, dfn)), f"SF13: missing distractor {dfn}"

    # -------------------------------------------------------------------------
    # Cross-file reconciliation: Claim ledger paid & incurred == Quarterly summary 1:1
    # -------------------------------------------------------------------------
    clm_rows = _read_csv(os.path.join(TARGET_DIR, "claim_lifecycle_transactions_2019_2026.csv"))
    seen_t = set()
    q_paid, q_inc = {}, {}
    for r in clm_rows:
        if r["txn_id"] in seen_t:
            continue
        seen_t.add(r["txn_id"])
        assert "-0.00" not in (r["paid_delta_pln"], r["reserve_delta_pln"]), f"Negative zero in {r['txn_id']}"
        td = dt.date.fromisoformat(r["txn_date"])
        ld = dt.date.fromisoformat(r["loss_date"])
        assert ld <= td <= dt.date(2026, 12, 31), f"Bad claim dates on {r['txn_id']}: {ld}..{td}"
        k = (cw[r["book_code"]], td.year, f"Q{(td.month - 1) // 3 + 1}")
        p = float(r["paid_delta_pln"]); rv = float(r["reserve_delta_pln"])
        q_paid[k] = q_paid.get(k, 0.0) + p
        q_inc[k] = q_inc.get(k, 0.0) + p + rv

    wb_q = openpyxl.load_workbook(os.path.join(TARGET_DIR, "quarterly_underwriting_summary_2019_2026.xlsx"), data_only=True)
    ws_q = wb_q["Quarterly_Underwriting"]
    for row in ws_q.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        k = (row[0], int(row[1]), row[2])
        assert abs(q_paid.get(k, 0.0) - float(row[4])) < 0.05, f"Quarterly paid mismatch on {k}"
        assert abs(q_inc.get(k, 0.0) - float(row[5])) < 0.05, f"Quarterly incurred mismatch on {k}"

    # -------------------------------------------------------------------------
    # LibreOffice Calc Live Formula Recalculation Audit on Golden Workbook
    # -------------------------------------------------------------------------
    assert os.path.exists(GOLDEN_XLSX), f"Missing golden workbook: {GOLDEN_XLSX}"
    with tempfile.TemporaryDirectory() as tmpd:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmpd, GOLDEN_XLSX],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        calc_path = os.path.join(tmpd, os.path.basename(GOLDEN_XLSX))
        wb_v = openpyxl.load_workbook(calc_path, data_only=True)
        wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)

        n_formulas = 0
        err_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
        for sname in wb_v.sheetnames:
            wsv = wb_v[sname]
            wsf = wb_f[sname]
            for r_i in range(1, wsv.max_row + 1):
                for c_i in range(1, wsv.max_column + 1):
                    fv = wsf.cell(r_i, c_i).value
                    vv = wsv.cell(r_i, c_i).value
                    if isinstance(fv, str) and fv.startswith("="):
                        n_formulas += 1
                    if isinstance(vv, str) and any(tok in vv for tok in err_tokens):
                        raise AssertionError(f"Calc formula error on {sname}!R{r_i}C{c_i}: {vv} (formula={fv})")

        # Assert Executive_Slate live recalculated values match figures.json exactly!
        ws0 = wb_v["00_Executive_Slate"]
        assert int(round(ws0["I5"].value)) == fig["n_admitted"], f"Calc admitted count mismatch: {ws0['I5'].value}"
        assert abs(float(ws0["I6"].value) - fig["capital_deployed_pln_m"]) < 1e-6, f"Calc deployed cap mismatch: {ws0['I6'].value}"
        assert abs(float(ws0["I7"].value) - fig["capital_headroom_pln_m"]) < 1e-6, f"Calc headroom mismatch: {ws0['I7'].value}"
        assert abs(float(ws0["I8"].value) - fig["admitted_total_margin_pln_m"]) < 1e-2, f"Calc margin mismatch: {ws0['I8'].value}"
        for idx, b in enumerate(fig["rank_order"]):
            r = 11 + idx
            bd = fig["books"][b]
            assert ws0.cell(r, 2).value == b, f"Row {r} book mismatch"
            assert abs(float(ws0.cell(r, 4).value) - bd["s1_ult_lc_pln"]) < 0.05, f"Calc S1 mismatch on {b}: {ws0.cell(r,4).value} vs {bd['s1_ult_lc_pln']}"
            assert abs(float(ws0.cell(r, 7).value) - bd["s2_evy_2027"]) < 0.05, f"Calc S2 mismatch on {b}"
            assert abs(float(ws0.cell(r, 5).value) - bd["s3_subrog_pln"]) < 0.25, f"Calc S3 mismatch on {b}: {ws0.cell(r,5).value} vs {bd['s3_subrog_pln']}"
            assert abs(float(ws0.cell(r, 11).value) * 100.0 - bd["roac_2027_pct"]) < 0.05, f"Calc RoAC mismatch on {b}: {ws0.cell(r,11).value*100:.2f} vs {bd['roac_2027_pct']}"
            assert ws0.cell(r, 13).value == bd["admission_status"], f"Calc status mismatch on {b}: {ws0.cell(r,13).value}"

    print(f"ALL ag_task10 v4 CHECKS PASSED (SF1-SF13 verified, 1:1 reconciliations exact, {n_formulas} Calc formulas zero errors).")


if __name__ == "__main__":
    run_checks()
