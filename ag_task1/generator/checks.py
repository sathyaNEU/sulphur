#!/usr/bin/env python3
"""Mechanical verification checks for ag_task1 v4:
- Asserts all 12 semantic forks (SF1-SF12) from DESIGN_NOTE.md
- Verifies all 16 pack files, 1-page PDFs, and zero house-template tells
- Audits Excel golden workbook (formulas, non-null Calc cached values, zero errors, exact figures.json reconciliation)
- Audits PPTX golden deck (6 slides, headline figures, winner)
- Verifies zero em/en dashes across prompt, DESIGN_NOTE, submission, and PDFs
"""
import csv
import json
import os
import re
import sys
import zipfile

import openpyxl
from pptx import Presentation
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")

EXPECTED_PACK_FILES = {
    "IC_Mandate_Selection_Brief.pdf",
    "Trading_Desk_Architecture_Note.pdf",
    "trustee_grant_committee_summary_2026.pdf",
    "dealer_overlay_proposals.xlsx",
    "sgx_daily_realized_variance_2021_2026.csv",
    "asean_market_holidays_and_settlements_2021_2027.csv",
    "constituent_option_basis_2021_2026.csv",
    "constituent_dealer_gamma_2021_2026.csv",
    "macro_market_curves_2021_2026.csv",
    "market_data_feed_incidents_2024_2026.csv",
    "collar_roll_shadow_pilot_2026.csv",
    "collar_roll_session_executions_2024_2026.csv",
    "delta_hedge_session_fills_2024_2026.csv",
    "ccp_variation_margin_ledger_2024_2026.csv",
    "singapore_office_utilities_2026.csv",
    "foundation_grant_disbursements_2026.xlsx",
}

EXPECTED_SHEETS = [
    "Mandate_Ranking",
    "Variance_Carry_Forecast",
    "Skew_Basis_Model",
    "Feed_Outage_Cost",
    "Backtest_Checks",
    "Terms_And_Inputs",
]

EXCEL_ERRORS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")


def _read_pdf_text(path):
    reader = PdfReader(path)
    return len(reader.pages), "\n".join(p.extract_text() or "" for p in reader.pages)


def check_all():
    fig = json.loads(open(FIGURES_PATH, "r", encoding="utf-8").read())
    mdata = fig["mandates"]
    ranking = fig["ranking"]
    win = fig["recommended_mandate"]

    # 1. Pack completeness & target.zip parity
    actual_files = set(os.listdir(TARGET_DIR))
    assert actual_files == EXPECTED_PACK_FILES, f"Pack mismatch: extra={actual_files - EXPECTED_PACK_FILES}, missing={EXPECTED_PACK_FILES - actual_files}"
    with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
        z_files = set(zf.namelist())
    assert z_files == EXPECTED_PACK_FILES, f"target.zip mismatch: {z_files ^ EXPECTED_PACK_FILES}"

    # Zero house-template filename tells
    for fn in actual_files:
        low = fn.lower()
        assert "crosswalk" not in low, f"House-template tell crosswalk in {fn}"
        assert not (low.endswith(".pdf") and "2027" in low and ("standard" in low or "charter" in low)), f"House-template PDF tell in {fn}"

    # 2. PDF page counts, zero em/en dashes, and SF1-SF8 text checks
    pdf_texts = {}
    for pdf_fn in ("IC_Mandate_Selection_Brief.pdf", "Trading_Desk_Architecture_Note.pdf", "trustee_grant_committee_summary_2026.pdf"):
        n_pg, txt = _read_pdf_text(os.path.join(TARGET_DIR, pdf_fn))
        assert n_pg == 1, f"{pdf_fn} must be 1 page, got {n_pg}"
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {pdf_fn}"
        pdf_texts[pdf_fn] = txt

    brief_txt = pdf_texts["IC_Mandate_Selection_Brief.pdf"]
    arch_txt = pdf_texts["Trading_Desk_Architecture_Note.pdf"]

    # Explicit Semantic Fork Assertions (SF1 through SF12)
    # SF1: 5 BINDING_DEC_2026 proposals only; withdrawn Oct 2026 draft excluded
    wb_p = openpyxl.load_workbook(os.path.join(TARGET_DIR, "dealer_overlay_proposals.xlsx"), data_only=True)
    ws_t = wb_p["Mandate_Terms"]
    hdr_t = [c.value for c in ws_t[1]]
    statuses = [dict(zip(hdr_t, [c.value for c in row]))["proposal_status"] for row in ws_t.iter_rows(min_row=2)]
    assert statuses.count("BINDING_DEC_2026") == 5, f"SF1 failed: binding count={statuses.count('BINDING_DEC_2026')}"
    assert statuses.count("WITHDRAWN") == 1, f"SF1 failed: withdrawn count={statuses.count('WITHDRAWN')}"
    assert "DRAFT_2026" not in statuses, "House-template tell DRAFT_2026 found"
    assert fig["hygiene"]["binding_proposals"] == 5 and fig["hygiene"]["withdrawn_proposals_excluded"] == 1

    # SF2: Fixed SGD 480.0 million endowment notional base
    assert abs(fig["endowment_notional_sgd_m"] - 480.0) < 1e-9, "SF2 failed: notional != 480.0"
    assert "480" in brief_txt, "SF2 failed: 480M not pinned in brief"

    # SF3: Calendar year 1 Jan-31 Dec 2027, cutoff 31 Dec 2026
    assert "31 December 2026" in brief_txt and "2027" in brief_txt, "SF3 failed: evaluation dates missing in brief"

    # SF4: Additive undiscounted SGD M cost identity
    for mn in ranking:
        d = mdata[mn]
        re_sum = d["fixed_fee_sgd_m"] + d["var_carry_2027_sgd_m"] + d["skew_basis_2027_sgd_m"] + d["feed_drag_2027_sgd_m"]
        assert abs(re_sum - d["total_cost_2027_sgd_m"]) < 1e-5, f"SF4 failed on {mn}"

    # SF5: Contracted 2027 variance-carry scaling convention Var_Notional * sum(RV) / 1,000
    assert "1,000" in brief_txt, "SF5 failed: /1,000 convention missing in brief"
    ws_cw = wb_p["Coverage_Windows"]
    hdr_cw = [c.value for c in ws_cw[1]]
    cw_days = {}
    for row in ws_cw.iter_rows(min_row=2):
        rec = dict(zip(hdr_cw, [c.value for c in row]))
        cw_days[rec["mandate_name"]] = cw_days.get(rec["mandate_name"], 0) + int(rec["scheduled_trading_days"])
    for mn in ranking:
        assert mdata[mn]["scheduled_trading_days_2027"] == cw_days[mn], f"SF5 failed: trading days mismatch on {mn}"
    assert mdata["Straits Calendar Collar"]["scheduled_trading_days_2027"] == 49
    assert mdata["Harbour Dispersion Overlay"]["scheduled_trading_days_2027"] == 54

    # SF6: Q4 2026 entering dealer gamma positioning at 31 Dec 2026 closing forward strip (+128.0 bps, 18.5 VIX)
    assert abs(fig["step2"]["S_fwd_2027"] - 128.0) < 1e-6, "SF6 failed: S_fwd != 128.0"
    assert abs(fig["step2"]["V_fwd_2027"] - 18.5) < 1e-6, "SF6 failed: V_fwd != 18.5"
    assert "Q4 2026" in brief_txt and "31 December 2026" in brief_txt, "SF6 failed: brief missing Q4 2026/forward strip"

    # SF7: Full endowment-level direct financial losses across all three feed consumers
    assert "endowment-level" in brief_txt.lower() or "endowment" in brief_txt.lower(), "SF7 failed"
    assert fig["step3"]["total_3reader_k_hr"] > 85.0 and fig["step3"]["r1_rct_k_hr"] < 20.0, "SF7 failed: 3-reader magnitude"

    # SF8: T+1 morning CCP variation-margin settlement timing
    assert "T+1" in arch_txt, "SF8 failed: T+1 factual clearing timing missing in architecture note"
    assert abs(fig["step3"]["same_day_r3_tstat"]) < 1.5, f"SF8 failed: same-day t-stat={fig['step3']['same_day_r3_tstat']}"
    assert fig["step3"]["r3_t1_k_hr"] > 35.0, "SF8 failed: T+1 R3 rate"

    # SF9: Step 1 14 date-anchored variants all select Harbour; F1 >= 3.0x
    assert len(fig["cartesian"]["s1_variants"]) == 14, "SF9 failed: != 14 Step-1 variants"
    assert fig["step1"]["ratio_iso"] >= 3.0 and fig["step1"]["ratio_fourier"] >= 3.0, "SF9 failed: F1 ratio"

    # SF10: Step 2 14 gamma-signed variants all select Harbour; F2 >= 3.0x; pooled S t-stat near zero
    assert len(fig["cartesian"]["s2_variants"]) == 14, "SF10 failed: != 14 Step-2 variants"
    assert fig["step2"]["ratio_pooled"] >= 3.0, "SF10 failed: F2 ratio"
    assert abs(fig["step2"]["pooled_S_tstat"]) < 1.0, f"SF10 failed: pooled S t-stat={fig['step2']['pooled_S_tstat']}"

    # SF11: Step 3 14 three-consumer variants all select Harbour; F3 >= 5.0x
    assert len(fig["cartesian"]["s3_variants"]) == 14, "SF11 failed: != 14 Step-3 variants"
    assert fig["step3"]["ratio_rct"] >= 5.0 and fig["step3"]["ratio_r12"] >= 4.0, "SF11 failed: F3 ratio"

    # SF12: Zero Cartesian flips across all 2,744 combinations and unambiguous clearance (> 1.0 SGD M)
    assert fig["cartesian"]["total_combinations"] == 2744, "SF12 failed: != 2744 combos"
    assert fig["cartesian"]["flips"] == 0, f"SF12 failed: flips={fig['cartesian']['flips']}"
    assert fig["cartesian"]["min_margin_sgd_m"] > 1.0, f"SF12 failed: min margin={fig['cartesian']['min_margin_sgd_m']}"
    assert win == "Harbour Dispersion Overlay", f"SF12 failed: winner={win}"

    # 3. Verify 3 distinct wrong winners on single-stump drops
    sc = fig["shortcuts"]
    assert sc["drop_s1_winner"] == "Straits Calendar Collar", f"S1 drop winner={sc['drop_s1_winner']}"
    assert sc["drop_s2_winner"] == "Marina Variance Shield", f"S2 drop winner={sc['drop_s2_winner']}"
    assert sc["drop_s3_winner"] == "Equatorial Dynamic Corridor", f"S3 drop winner={sc['drop_s3_winner']}"
    assert sc["reflex_winner"] == "Equatorial Dynamic Corridor", f"Reflex winner={sc['reflex_winner']}"
    assert sc["rigorous_winner"] == "Equatorial Dynamic Corridor", f"Rigorous winner={sc['rigorous_winner']}"

    # 4. Audit Golden Excel Workbook (formulas + live Calc-cached values + exact reconciliation)
    xlsx_fp = os.path.join(GOLDEN_DIR, "telok_ayer_2027_overlay_cost_model.xlsx")
    assert os.path.isfile(xlsx_fp), f"Missing golden workbook: {xlsx_fp}"
    wb_f = openpyxl.load_workbook(xlsx_fp, data_only=False)
    wb_v = openpyxl.load_workbook(xlsx_fp, data_only=True)
    assert wb_f.sheetnames == EXPECTED_SHEETS, f"Unexpected sheetnames: {wb_f.sheetnames}"

    formula_count = 0
    for sname in EXPECTED_SHEETS:
        ws_f = wb_f[sname]
        ws_v = wb_v[sname]
        for row_f, row_v in zip(ws_f.iter_rows(), ws_v.iter_rows()):
            for cf, cv in zip(row_f, row_v):
                vf = cf.value
                vv = cv.value
                if isinstance(vf, str) and vf.startswith("="):
                    formula_count += 1
                    assert vv is not None, f"Uncached formula at {sname}!{cf.coordinate}: {vf}"
                if isinstance(vv, str):
                    for err in EXCEL_ERRORS:
                        assert err not in vv, f"Excel error {err} at {sname}!{cf.coordinate}: {vv}"
    assert formula_count >= 90, f"Too few live formulas in golden workbook: {formula_count}"

    ws0_v = wb_v["Mandate_Ranking"]
    for idx, mn in enumerate(ranking):
        r = 7 + idx
        d = mdata[mn]
        assert int(round(float(ws0_v.cell(r, 1).value))) == d["rank"], f"Rank mismatch row {r}"
        assert ws0_v.cell(r, 2).value == mn, f"Mandate name mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 3).value) - d["fixed_fee_sgd_m"]) < 1e-4, f"Fixed fee mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 4).value) - d["var_carry_2027_sgd_m"]) < 1e-3, f"VarCarry mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 5).value) - d["skew_basis_2027_sgd_m"]) < 1e-3, f"SkewBasis mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 6).value) - d["feed_drag_2027_sgd_m"]) < 1e-3, f"FeedDrag mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 7).value) - d["total_cost_2027_sgd_m"]) < 1e-3, f"Total mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 8).value) - d["total_cost_bps"]) < 1e-2, f"Bps mismatch row {r}"
        assert abs(float(ws0_v.cell(r, 9).value) - d["margin_vs_winner_sgd_m"]) < 1e-3, f"Spread mismatch row {r}"
        exp_lbl = "RECOMMENDED" if idx == 0 else "Do Not Award"
        assert ws0_v.cell(r, 10).value == exp_lbl, f"Award label mismatch row {r}"

    assert abs(float(ws0_v["C13"].value) - mdata[win]["total_cost_2027_sgd_m"]) < 1e-3
    assert abs(float(ws0_v["C15"].value) - fig["golden_margin_sgd_m"]) < 1e-3
    assert "0 flips / 2744 combos" in str(ws0_v["C16"].value), f"Unexpected C16: {ws0_v['C16'].value}"

    # 5. Audit Golden PPTX Deck
    pptx_fp = os.path.join(GOLDEN_DIR, "telok_ayer_2027_overlay_ic_deck.pptx")
    assert os.path.isfile(pptx_fp), f"Missing golden deck: {pptx_fp}"
    prs = Presentation(pptx_fp)
    assert len(prs.slides) == 6, f"Expected 6 slides, got {len(prs.slides)}"
    slide_texts = []
    for sl in prs.slides:
        parts = []
        for sh in sl.shapes:
            if sh.has_text_frame:
                parts.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        parts.append(cell.text)
        txt = "\n".join(parts)
        assert "\u2014" not in txt and "\u2013" not in txt, "Em/en dash found in PPTX slide"
        slide_texts.append(txt)
    assert win in slide_texts[0] and f"{mdata[win]['total_cost_2027_sgd_m']:.2f}" in slide_texts[0], "Slide 1 missing winner or total cost"
    full_deck_txt = "\n".join(slide_texts)
    for mn in ranking:
        assert mn in full_deck_txt, f"Deck missing mandate {mn}"

    # 6. Golden zip parity & text hygiene (zero em/en dashes)
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
        gz_names = set(zf.namelist())
    assert gz_names == {"telok_ayer_2027_overlay_cost_model.xlsx", "telok_ayer_2027_overlay_ic_deck.pptx"}, f"golden.zip mismatch: {gz_names}"

    for rel in ("prompt.txt", "DESIGN_NOTE.md", "submission.md"):
        txt = open(os.path.join(TASK_DIR, rel), "r", encoding="utf-8").read()
        assert "\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {rel}"

    # 7. Effort.json exists and aligns
    eff = json.loads(open(EFFORT_PATH, "r", encoding="utf-8").read())
    assert eff["rubric"] == "v6" and len(eff["results"]) == 6

    print(
        f"CHECKS PASS: 16 pack files, 3x 1-page PDFs, SF1-SF12 asserted, "
        f"{formula_count} live cached Excel formulas (0 errors), 6 PPTX slides, "
        f"winner={win} (SGD {mdata[win]['total_cost_2027_sgd_m']:.2f}M, +{fig['golden_margin_sgd_m']:.2f}M)."
    )


if __name__ == "__main__":
    check_all()
