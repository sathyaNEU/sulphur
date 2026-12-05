#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task2 (bar block, semantic forks SF1-SF13, LibreOffice Calc
formula evaluation, CSV + XLSX + PPTX golden checks, and pack vs core.py consistency).
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
sys.path.insert(0, HERE)
import analysis as AN  # noqa: E402
import core as C  # noqa: E402
import deliver as DL  # noqa: E402


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    res = AN.run_from_pack(TARGET)
    _, diag_core = C.build_spec(C.SEED)

    # 1. Exact agreement between pack-parsed analysis and core.py golden
    for d in C.DISTRICTS:
        g_pack = res["gold_asm"]["members"][d]
        g_core = diag_core["gold_asm"]["members"][d]
        assert abs(g_pack - g_core) < 1.0, f"Pack vs core mismatch on {d}: {g_pack} vs {g_core}"
        assert abs(fig["district_active_2027"][d] - round(g_pack)) <= 2

    # 2. Bar block: falsification >= 3x, forcing +/-20% holds, all rivals & shortcuts miss call, 15 variants match
    fal = fig["falsification"]
    for rk in ("direct", "rigorous", "reflex", "cutoff", "over_all"):
        assert fal[rk]["composite"] >= 3.0 * fal["golden"]["composite"], f"Falsification too close for {rk}"
    assert all(p["holds"] for p in fig["forcing"]), "Forcing +/-20% perturbation failed"
    for sk in ("S1_lost", "S2_lost", "S3_lost", "direct", "raw_reg", "rigorous", "reflex", "generous",
               "hedge", "cutoff", "over_S1", "over_S2", "over_S3", "ofs_S1", "ofs_S2", "ofs_S3"):
        assert fig["routes"][sk]["tier_call"] != fig["tier_call"], f"Shortcut/rival {sk} landed golden call!"
    for v in fig["variants"]:
        assert v["answer"] == fig["tier_call"], f"Honest variant {v['name']} broke tier call!"

    # 3. Semantic Fork assertions (SF1 through SF13 matching DESIGN_NOTE.md)
    ps = res["data"]["pack_stats"]
    # SF1: Full 3-term identity E_d = N_surv - Delta_dup + R_react holds identically for every district
    for r in fig["district_rows"]:
        assert r["surviving_registered_2027"] - r["true_duplicates_removed"] + r["reactivated_enterprises_2027"] == r["official_active_enterprises_2027"]
    # SF2: 2027 cohort aging + scheduled new incorporations included
    assert sum(r["new_incorporations_2027"] for r in fig["district_rows"]) == sum(C.DIST_PARAMS[d]["new_2027"] for d in C.DISTRICTS)
    # SF3: Canvass visibility separation beats raw canvass hit / pooled visibility
    assert fal["rigorous"]["f1_pp"] > 2.0 * fal["golden"]["f1_pp"]
    assert fal["cutoff"]["f1_pp"] > 5.0 * fal["golden"]["f1_pp"]
    # SF4: Verified FB_NR typo rate empirically measured & +/-50bps variants preserve call
    assert 0.015 <= fig["s2_params"]["eps_hat"] <= 0.05
    # SF5: Stratified district x park conflict-marker beats regional pooling
    assert fal["cutoff"]["f2_pp"] > 10.0 * fal["golden"]["f2_pp"]
    # SF6: Unlinked distinct random conflict baseline measured per district x park stratum
    assert ps["unlinked_distinct_rows"] == 14 * 1400
    # SF7: Keyed FB_NR duplicates included alongside unkeyed duplicates
    assert ps["verified_fbnr_rows"] == sum(C.DIST_PARAMS[d]["n_keyed_dup"] for d in C.DISTRICTS)
    # SF8 & SF9: sqrt-duration and cloglog variants in battery match call
    vmap = {v["name"]: v for v in fig["variants"]}
    assert vmap["S3_sqrt_duration"]["answer"] == fig["tier_call"]
    assert vmap["S3_cloglog_link"]["answer"] == fig["tier_call"]
    # SF10: Superseded Q2 drafts cleanly removed
    exp_active = sum(C.DIST_PARAMS[d]["reg_total"] for d in C.DISTRICTS)
    assert ps["superseded_court_rows"] > 3000 and ps["active_court_rows"] == exp_active
    # SF11: Legacy ST-01..ST-07 codes resolved across court & spell history
    assert ps["legacy_court_rows"] > 20000 and ps["legacy_spell_rows"] > 10000
    # SF12: Grant tier boundary margin >= 850 enterprises
    min_margin = min(min(abs(r["official_active_enterprises_2027"] - ln) for ln in C.TIER_LINES) for r in fig["district_rows"])
    assert min_margin >= 850, f"SF12 margin too small: {min_margin}"
    # SF13: 22 cross-specification variants present
    assert len(fig["variants"]) == 22

    # 4. Golden CSV schema & exact match
    csv_path = os.path.join(GOLDEN, DL.FILES["csv"])
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    expected_cols = [
        "district_id", "surviving_registered_2027", "true_duplicates_removed",
        "reactivated_enterprises_2027", "official_active_enterprises_2027",
        "count_band_low", "count_band_high", "grant_tier",
    ]
    assert list(rows[0].keys()) == expected_cols, "Golden CSV schema mismatch"
    assert len(rows) == 7
    dmap = {r["district_id"]: r for r in fig["district_rows"]}
    for r in rows:
        d = r["district_id"]
        assert int(r["official_active_enterprises_2027"]) == dmap[d]["official_active_enterprises_2027"]
        assert r["grant_tier"] == dmap[d]["grant_tier"]

    # 5. Golden XLSX live formula verification via LibreOffice Calc recalculation
    wb_path = os.path.join(GOLDEN, DL.FILES["wb"])
    tmp_dir = tempfile.mkdtemp(prefix="ag2-calc-")
    try:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_dir, wb_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc_path = os.path.join(tmp_dir, os.path.basename(wb_path))
        wb_eval = openpyxl.load_workbook(recalc_path, data_only=True)
        wb_form = openpyxl.load_workbook(wb_path, data_only=False)
        bad_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
        formula_count = 0
        for sname in wb_eval.sheetnames:
            ws_e = wb_eval[sname]
            ws_f = wb_form[sname]
            for r_i, row in enumerate(ws_e.iter_rows(values_only=True), 1):
                for c_i, val in enumerate(row, 1):
                    fv = ws_f.cell(row=r_i, column=c_i).value
                    if isinstance(fv, str) and fv.startswith("="):
                        formula_count += 1
                    if isinstance(val, str) and any(tok in val for tok in bad_tokens):
                        raise AssertionError(f"Formula error {val!r} in {sname}!R{r_i}C{c_i}")
        assert formula_count >= 55, f"Too few live formulas: {formula_count}"
        ws_es = wb_eval["Executive_Summary"]
        assert abs(float(ws_es["B5"].value) - fig["total_active_enterprises"]) < 1.0
        assert abs(float(ws_es["B6"].value) - fig["expansion_tier_enterprises"]) < 1.0
        assert abs(float(ws_es["B7"].value) - fig["net_dedup_survivors"]) < 1.0
        assert abs(float(ws_es["B8"].value) - fig["c1_surviving_registered_2027"]) < 1.0
        assert abs(float(ws_es["B9"].value) - fig["c2_true_duplicates_removed"]) < 1.0
        assert abs(float(ws_es["B10"].value) - fig["c3_reactivated_enterprises_2027"]) < 1.0
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # 6. Golden PPTX slide count & key figures check
    pptx_path = os.path.join(GOLDEN, DL.FILES["pptx"])
    prs = Presentation(pptx_path)
    assert len(prs.slides) == 5, f"Expected 5 slides, got {len(prs.slides)}"
    all_text = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                all_text.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    all_text.extend(cell.text for cell in row.cells)
    deck_str = "\n".join(all_text)
    assert f"{fig['total_active_enterprises']:,}" in deck_str, "Total active missing from PPTX"
    assert f"{fig['expansion_tier_enterprises']:,}" in deck_str, "Expansion subtotal missing from PPTX"
    assert "\u2014" not in deck_str and "\u2013" not in deck_str, "Em/en dash found in PPTX"

    print(
        f"PASS checks (ag_task2): pack==core, SF1-SF13 asserted, "
        f"LibreOffice Calc verified {formula_count} live formulas with 0 errors, "
        f"PPTX 5 slides verified, Total={fig['total_active_enterprises']:,}, min_margin={min_margin:,}"
    )


if __name__ == "__main__":
    main()
