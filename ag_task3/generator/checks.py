#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task3: pack==core, bar block, SF1-SF13, LibreOffice Calc formula check, PPTX check."""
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
    for c in C.CATCHMENTS:
        gp = res["gold_asm"]["members"][c]
        gc = diag_core["gold_asm"]["members"][c]
        assert abs(gp - gc) < 0.05, f"Pack vs core mismatch on {c}: {gp} vs {gc}"

    # 2. Bar block: falsification >= 3x, forcing holds, shortcuts fail call, all 20 variants match call
    fal = fig["falsification"]
    for rk in ("direct", "rigorous", "cutoff", "over_all"):
        assert fal[rk]["composite"] >= 3.0 * fal["golden"]["composite"], f"Falsification too close: {rk}"
    assert all(p["holds"] for p in fig["forcing"]), "Forcing perturbation failed"
    for sk in ("S1_lost", "S2_lost", "S3_lost", "direct", "rigorous", "reflex", "generous", "over_all",
               "hedge", "cutoff", "over_S1", "over_S2", "over_S3", "ofs_S1", "ofs_S2", "ofs_S3"):
        assert fig["routes"][sk]["tier_call"] != fig["tier_call"], f"Shortcut/rival {sk} matched golden call!"
    for v in fig["variants"]:
        assert v["answer"] == fig["tier_call"], f"Honest variant {v['name']} broke tier call!"

    # 3. Semantic Fork assertions (SF1-SF13)
    ps = res["data"]["pack_stats"]
    # SF1: Three-stream identity holds on every catchment row
    for r in fig["catchment_rows"]:
        assert abs(r["clinical_incidence_2027"] + r["wastewater_incidence_2027"] + r["serology_incidence_2027"] - r["total_incidence_2027"]) <= 0.02
    # SF2: Population-weighted regional mean equals sum(w_c * I_c)
    w_mean = sum(r["pop_weight"] * r["total_incidence_2027"] for r in fig["catchment_rows"])
    assert abs(w_mean - fig["regional_mean_incidence"]) <= 0.05
    # SF3 & SF4: Dirichlet MAP EM and weighted Rogan-Gladen variants match golden call
    vmap = {v["name"]: v for v in fig["variants"]}
    assert vmap["V01_S1_Dirichlet_05"]["answer"] == fig["tier_call"]
    assert vmap["V03_S1_Weighted_RG"]["answer"] == fig["tier_call"]
    # SF5: Wastewater copies/L rows converted cleanly (2 plants x 180 days = 360 rows)
    assert ps["wastewater_converted_rows"] == 360 and ps["wastewater_rows"] == 1260
    # SF6 & SF7: Gamma kernel and Tikhonov penalty variants match golden call
    assert vmap["V11_S2_Gamma_Kernel"]["answer"] == fig["tier_call"]
    assert vmap["V08_S2_Tikhonov_Low"]["answer"] == fig["tier_call"]
    assert vmap["V09_S2_Tikhonov_High"]["answer"] == fig["tier_call"]
    # SF8: Nonlinear storm-water dilution beats linear ratio by > 2.5x on F2 (direct > 8x)
    assert fal["rigorous"]["f2_pct"] > 2.5 * fal["golden"]["f2_pct"]
    assert fal["direct"]["f2_pct"] > 8.0 * fal["golden"]["f2_pct"]
    # SF9 & SF10: Affine per-lab beats additive offset by > 4.5x on F3 (direct > 9x); Deming & Huber variants match call
    assert fal["rigorous"]["f3_iu100"] > 4.5 * fal["golden"]["f3_iu100"]
    assert fal["direct"]["f3_iu100"] > 9.0 * fal["golden"]["f3_iu100"]
    assert fal["rigorous"]["composite"] > 5.0
    assert vmap["V17_S3_Deming_Orthog"]["answer"] == fig["tier_call"]
    assert vmap["V13_S3_Huber_Affine"]["answer"] == fig["tier_call"]
    # SF11: Superseded INTERIM rows removed cleanly
    assert ps["interim_swab_rows"] > 1000 and ps["final_swab_rows"] == 29400
    assert ps["interim_serology_rows"] > 450 and ps["final_serology_rows"] == 12600
    # SF12: Legacy DHB codes resolved
    assert ps["legacy_swab_rows"] > 6000
    # SF13: Boundary margin >= 10.0, alert weekly cases matches, and >= 24 blind variants present
    min_m = min(min(abs(r["total_incidence_2027"] - ln) for ln in C.TIER_LINES) for r in fig["catchment_rows"])
    assert min_m >= 10.0 and len(fig["variants"]) >= 24
    alert_wk = sum(r["total_incidence_2027"] * r["pop_k"] / 100.0 for r in fig["catchment_rows"] if r["intervention_tier"] == "Outbreak Alert")
    assert abs(alert_wk - fig["alert_weekly_cases"]) <= 0.2

    # 4. Golden XLSX live formula verification via LibreOffice Calc
    wb_path = os.path.join(GOLDEN, DL.FILES["wb"])
    tmp_dir = tempfile.mkdtemp(prefix="ag3-calc-")
    try:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_dir, wb_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc = os.path.join(tmp_dir, os.path.basename(wb_path))
        wb_e = openpyxl.load_workbook(recalc, data_only=True)
        wb_f = openpyxl.load_workbook(wb_path, data_only=False)
        bad = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
        fcount = 0
        for sname in wb_e.sheetnames:
            wse, wsf = wb_e[sname], wb_f[sname]
            for r_i, row in enumerate(wse.iter_rows(values_only=True), 1):
                for c_i, val in enumerate(row, 1):
                    fv = wsf.cell(row=r_i, column=c_i).value
                    if isinstance(fv, str) and fv.startswith("="):
                        fcount += 1
                    if isinstance(val, str) and any(tok in val for tok in bad):
                        raise AssertionError(f"Formula error {val!r} in {sname}!R{r_i}C{c_i}")
        assert fcount >= 65, f"Too few live formulas: {fcount}"
        wses = wb_e["Executive_Summary"]
        assert abs(float(wses["B5"].value) - fig["regional_mean_incidence"]) < 0.05
        assert abs(float(wses["B6"].value) - fig["alert_mean_incidence"]) < 0.05
        assert abs(float(wses["B7"].value) - fig["alert_weekly_cases"]) < 0.2
        assert abs(float(wses["B8"].value) - fig["weekly_community_cases"]) < 0.2
        assert abs(float(wses["B9"].value) - fig["c1_clinical_incidence"]) < 0.05
        assert abs(float(wses["B10"].value) - fig["c2_wastewater_incidence"]) < 0.05
        assert abs(float(wses["B11"].value) - fig["c3_serology_incidence"]) < 0.05
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # 5. Golden PPTX verification
    prs = Presentation(os.path.join(GOLDEN, DL.FILES["pptx"]))
    assert len(prs.slides) == 5
    txts = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                txts.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    txts.extend(c.text for c in row.cells)
    deck = "\n".join(txts)
    assert f"{fig['regional_mean_incidence']:.2f}" in deck
    assert f"{fig['weekly_community_cases']:.1f}" in deck
    assert "\u2014" not in deck and "\u2013" not in deck

    print(
        f"PASS checks (ag_task3): pack==core, SF1-SF13 asserted, "
        f"LibreOffice Calc verified {fcount} live formulas with 0 errors, "
        f"PPTX 5 slides verified, Regional={fig['regional_mean_incidence']:.2f}/100k, min_margin={min_m:.2f}"
    )


if __name__ == "__main__":
    main()
