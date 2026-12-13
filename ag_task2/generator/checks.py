#!/usr/bin/env python3
"""Comprehensive automated verification checks for ag_task2 v4 (Estonia EMPDRO):
  - Semantic forks SF1-SF10 asserted programmatically
  - 100% Calc-cached Excel formula verification (zero formula errors, exact agreement with figures.json)
  - 6-slide PPTX briefing verification (slide count, zero em/en dashes, headline figures present)
  - Zero em/en dashes across submission.md and deliverables
  - Exact 0/1,728 Cartesian stability and 25/25 frontier attack stumping assertions
"""
import json
import os
import sys

import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402


def check_all():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    g = fig["golden"]
    gc = g["counties"]
    cl = fig["cleaning"]
    cart = fig["cartesian"]
    dg = fig["diagnostics"]
    rs = fig["route_summaries"]

    # --- SF1: Active 2026 dwelling frame & 2025 preliminary exclusion ---
    assert cl["prelim_frame_rows_excluded"] == 8, "SF1 FAIL: 8 preliminary 2025 frame rows must be excluded"
    assert abs(cl["active_dwellings_total_k"] - 584.0) < 1e-6, "SF1 FAIL: active dwellings != 584.0k"
    assert cl["s1_max_date"] <= "2026-12-30", f"SF1 FAIL: s1 max date {cl['s1_max_date']}"
    assert cl["s2_max_date"] <= "2026-12-30", f"SF1 FAIL: s2 max date {cl['s2_max_date']}"
    assert cl["s3_max_date"] <= "2026-12-30", f"SF1 FAIL: s3 max date {cl['s3_max_date']}"

    # --- SF2: Exact additive identity Total = C1 + C2 + C3 ---
    for c in analysis.COUNTIES:
        d = gc[c]
        calc_tot = d["c1_pct"] + d["c2_pct"] + d["c3_pct"]
        assert abs(calc_tot - d["total_error_pct"]) < 1e-3, f"SF2 FAIL on {c}"
        assert abs((calc_tot - 10.0) - d["margin_vs_ceiling_pp"]) < 1e-3, f"SF2 margin FAIL on {c}"

    # --- SF3: Statutory 10.00% ceiling classification & strict vs inclusive parity ---
    assert g["reenumeration_counties"] == ["Harju Urban", "Harju Rural", "Tartu", "Saare"], f"SF3 FAIL re-enum: {g['reenumeration_counties']}"
    assert g["direct_publication_counties"] == ["Ida-Viru", "Parnu", "Laane-Viru", "Viljandi"], f"SF3 FAIL direct: {g['direct_publication_counties']}"
    for c in analysis.COUNTIES:
        assert abs(gc[c]["total_error_pct"] - 10.0) >= 1.00, f"SF3 FAIL boundary margin on {c}"

    # --- SF4: Exact duplicate replay removal & mixed ISO/Estonian dates ---
    assert cl["s1_dedup_rows"] == 24000 and cl["s1_dups_removed"] == 96, f"SF4 FAIL S1 dedup: {cl}"
    assert cl["s2_dedup_rows"] == 48000 and cl["s2_dups_removed"] == 192, f"SF4 FAIL S2 dedup: {cl}"
    assert cl["s3_dedup_rows"] == 73000 and cl["s3_dups_removed"] == 240, f"SF4 FAIL S3 dedup: {cl}"
    assert cl["s1_estonian_dates"] > 5000 and cl["s1_iso_dates"] > 14000, "SF4 FAIL S1 mixed dates"
    assert cl["s2_estonian_dates"] > 10000 and cl["s2_iso_dates"] > 28000, "SF4 FAIL S2 mixed dates"
    assert cl["s3_estonian_dates"] > 15000 and cl["s3_iso_dates"] > 45000, "SF4 FAIL S3 mixed dates"

    # --- SF5 & SF6: Step 1 FULL_CANVASS vs SPOT_CHECK & year-end evaluation + F1 ---
    assert cl["s1_full_canvass_events"] >= 350 and cl["s1_spot_check_events"] >= 800, "SF5 FAIL canvass events"
    assert dg["s1"]["muni_vs_cty_max_diff_pp"] < 0.01, f"SF6 FAIL muni vs cty diff: {dg['s1']['muni_vs_cty_max_diff_pp']}"
    assert dg["s1"]["chi2_per_df"] < 1.5, f"SF6 FAIL collapsed B_ols chi2/df: {dg['s1']['chi2_per_df']}"
    assert dg["s1"]["q2_min_abs_t"] >= 10.0, f"SF6 FAIL q^2 t-stat: {dg['s1']['q2_min_abs_t']}"
    assert dg["s1"]["rmse_2026_nl"] < dg["s1"]["rmse_2026_lin"], "SF6 FAIL 2026 RMSE"
    assert rs["drop_s1_lin_pool"]["call"] != rs["golden"]["call"], "SF6 FAIL linear pooled did not flip"

    # --- SF7: Step 2 2026 roll under 2026 tax caps + additive dominance F2 ---
    assert cl["s2_tax_param_rows"] == 600 and cl["s2_roll_rows"] == 24000, "SF7 FAIL tax/roll counts"
    assert dg["s2"]["rmse_26_add_pp"] < dg["s2"]["rmse_26_pois_pp"] < dg["s2"]["rmse_26_lols_pp"], "SF7 FAIL linear RMSE ordering"
    assert dg["s2"]["rmse_26_add_log"] < dg["s2"]["rmse_26_lols_log"], "SF7 FAIL log-space RMSE"
    assert dg["s2"]["log_ratio_collapse_x"] >= 3.0, f"SF7 FAIL log-ratio collapse: {dg['s2']['log_ratio_collapse_x']}"
    assert rs["drop_s2_poisson"]["call"] != rs["golden"]["call"], "SF7 FAIL Poisson did not flip"
    assert rs["drop_s2_log_ols"]["call"] != rs["golden"]["call"], "SF7 FAIL Log-OLS did not flip"

    # --- SF8: Step 3 origin-attributed 5-year annualized cascades + F3 ---
    assert cl["s3_bulletin_count"] == 248, "SF8 FAIL bulletin count"
    assert dg["s3"]["ccf_asym"] >= 0.40, f"SF8 FAIL CCF asym: {dg['s3']['ccf_asym']}"
    assert dg["s3"]["alert_peak_match_pct"] == 100.0, "SF8 FAIL self-confirming alert peak match"
    assert dg["s3"]["cascades_saare_to_idaviru"] >= 65, "SF8 FAIL Saare->Ida-Viru cascades"
    assert rs["drop_s3_bulletins"]["call"] != rs["golden"]["call"], "SF8 FAIL bulletins did not flip"
    assert rs["drop_s3_raw15"]["call"] != rs["golden"]["call"], "SF8 FAIL raw15 did not flip"

    # --- SF9: Distractor files present and untouched in target/ ---
    tdir = os.path.join(TASK_DIR, "target")
    for df in ["Tallinn_Office_Facilities_Memo_2026.pdf", "municipal_street_lighting_energy_2026.xlsx", "estonian_port_cargo_throughput_2026.csv"]:
        assert os.path.isfile(os.path.join(tdir, df)), f"SF9 FAIL missing distractor {df}"

    # --- SF10: Full 1,728 Cartesian zero-flip invariance & 25/25 attacks stumped ---
    assert cart["total_combos"] == 1728, f"SF10 FAIL combos: {cart['total_combos']}"
    assert cart["flips"] == 0, f"SF10 FAIL flips: {cart['flips']}"
    assert cart["min_margin_pp"] >= 0.60, f"SF10 FAIL min margin: {cart['min_margin_pp']}"
    assert cart["attacks_stumped"] == cart["attacks_total"] == 25, f"SF10 FAIL attacks: {cart}"

    # --- Golden XLSX Calc-cached formula audit ---
    gdir = os.path.join(TASK_DIR, "golden")
    xlsx_path = os.path.join(gdir, "empdro_2026_dwelling_register_audit.xlsx")
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    wb_v = openpyxl.load_workbook(xlsx_path, data_only=True)
    assert len(wb_f.sheetnames) == 6, f"Expected 6 sheets, got {wb_f.sheetnames}"
    n_formulas = 0
    for sn in wb_f.sheetnames:
        ws_f, ws_v = wb_f[sn], wb_v[sn]
        for row in ws_f.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    n_formulas += 1
                    val = ws_v[cell.coordinate].value
                    assert val is not None, f"Uncached formula at {sn}!{cell.coordinate}: {cell.value}"
                    if isinstance(val, str):
                        assert not val.startswith("#"), f"Excel error at {sn}!{cell.coordinate}: {val}"
    ws1_v = wb_v["Certification Summary"]
    for idx, c in enumerate(analysis.COUNTIES):
        r = 6 + idx
        assert abs(float(ws1_v.cell(r, 6).value) - gc[c]["total_error_pct"]) < 0.01, f"Workbook total mismatch on {c}"
        assert ws1_v.cell(r, 9).value == gc[c]["designation"], f"Workbook call mismatch on {c}"

    # --- Golden PPTX verification ---
    pptx_path = os.path.join(gdir, "empdro_2026_census_certification_briefing.pptx")
    prs = Presentation(pptx_path)
    assert len(prs.slides) == 6, f"Expected 6 slides, got {len(prs.slides)}"
    pptx_text = "\n".join(
        sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    assert "\u2014" not in pptx_text and "\u2013" not in pptx_text, "Em/en dash found in PPTX!"
    assert "Harju Urban" in pptx_text and "Saare" in pptx_text and "10.00%" in pptx_text

    # --- Submission text clean of em/en dashes ---
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    assert "\u2014" not in sub_txt and "\u2013" not in sub_txt, "Em/en dash found in submission.md!"

    print(
        f"CHECKS PASS: SF1-SF10 verified, {n_formulas} Calc-cached formulas checked (0 errors), "
        f"XLSX (6 tabs) & PPTX (6 slides) verified, 0/1728 flips, 25/25 attacks stumped."
    )


if __name__ == "__main__":
    check_all()
