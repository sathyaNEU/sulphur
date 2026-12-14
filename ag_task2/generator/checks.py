#!/usr/bin/env python3
"""Comprehensive post-build audit for ag_task2 v8 HLE:
  - Asserts all 9 semantic forks SF1..SF9 explicitly
  - Asserts strict unimodality on every continuous data column in target/ (signs-of-life, log panel income, raw & log utility meters)
  - Asserts 100% single 2-edge-connected (0-bridge) bipartite household-employer network per treasury
  - Asserts zero em/en dashes across prompt.txt, submission.md, target/ JSON & PDF, and golden/ deliverables
  - Asserts every formula in golden/slovenia_2027_housing_equalization_model.xlsx has a Calc-cached <v> with zero errors
  - Asserts exact reconciliation between figures.json, golden XLSX, and golden JSON manifest
  - Asserts distractor-deletion invariance across the 3 excluded Slovenian statistical releases
"""
import csv
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import zipfile
import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402

EXCEL_ERRORS = {"#REF!", "#NAME?", "#VALUE!", "#N/A", "#DIV/0!", "#NUM!", "Err:"}


def _assert_unimodal(vals, name, bins=30):
    arr = np.asarray(vals, dtype=np.float64)
    lo, hi = np.quantile(arr, 0.01), np.quantile(arr, 0.99)
    hist, _ = np.histogram(arr[(arr >= lo) & (arr <= hi)], bins=bins)
    sm = np.convolve(hist.astype(float), [0.25, 0.5, 0.25], mode="same")
    pk = float(sm.max())
    modes = [
        i for i in range(1, len(sm) - 1)
        if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > 0.15 * pk
    ]
    assert len(modes) <= 1, f"Bimodal histogram detected in {name}: modes at bins {modes}, hist={hist.tolist()}"


def check_all():
    with tempfile.TemporaryDirectory(prefix="chk_ag2v8_") as tdir:
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip"), "r") as zf:
            zf.extractall(tdir)
        _check_with_dir(tdir)


def _check_with_dir(tdir):
    gdir = os.path.join(TASK_DIR, "golden")
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)

    # SF1: Active NUTS-2 cohesion treasury dwelling stock closed 2026-12-31
    assert fig["frame_k"]["Zahodna Slovenija"] == 420.0, "SF1 Zahodna frame mismatch"
    assert fig["frame_k"]["Vzhodna Slovenija"] == 440.0, "SF1 Vzhodna frame mismatch"
    assert len(fig["municipalities"]) == 16, "SF1 municipality count mismatch"

    # SF2: Exact 3-factor multiplicative demographic-fiscal formula
    for t in analysis.TREASURIES:
        tr = fig["treasuries"][t]
        ek_chk = tr["dwellings_k"] * (tr["primary_share_pct"] / 100.0) * (tr["active_occupancy_pct"] / 100.0)
        lb_chk = ek_chk * tr["entitlement_eur"] / 1000.0
        assert abs(ek_chk - tr["eligible_households_k"]) < 0.05, f"SF2 eligible mismatch on {t}"
        assert abs(lb_chk - tr["liability_eur_m"]) < 0.05, f"SF2 liability mismatch on {t}"

    # SF3: Left-inclusive ceiling tier assignment & wide headroom
    assert fig["treasuries"]["Zahodna Slovenija"]["tier_code"] == "Tier II", "SF3 Zahodna tier"
    assert fig["treasuries"]["Vzhodna Slovenija"]["tier_code"] == "Tier III", "SF3 Vzhodna tier"
    assert fig["stability"]["min_margin_eur_m"] >= 10.0, f"SF3 margin too thin: {fig['stability']}"

    # SF4: Exact deduplication counts & mixed date retention
    d1, d2, d3 = fig["diagnostics"]["S1"], fig["diagnostics"]["S2"], fig["diagnostics"]["S3"]
    assert d1["aud_dedup_rows"] == 48000 and d1["aud_raw_rows"] > 48000, "SF4 audits"
    assert d1["reg_dedup_rows"] == 100000 and d1["reg_raw_rows"] > 100000, "SF4 signs"
    assert d2["panel_dedup_rows"] == 64000 and d2["panel_raw_rows"] > 64000, "SF4 linked panel"
    assert d3["meters_dedup_rows"] == 108000 and d3["meters_raw_rows"] > 108000, "SF4 utility meters"
    assert d3["dwellings_db"] == 36000, "SF4 SQLite dwellings"

    # SF5: Step 1 arm rotation & 2024->2025 transfer MAE
    assert d1["arm_rotation_deg"] > 45.0, "SF5 arm rotation"
    assert d1["bt25_mae_arm_em_pp"] < 0.6 and d1["bt25_mae_pooled_em_pp"] > 1.8 and d1["bt25_mae_arm_disc_pp"] > 2.0, "SF5 transfer check"

    # SF6: Step 2 100% biconnected bipartite panel (0 bridges), >3.5x plug-in variance inflation & assortative sign flip
    for t in analysis.TREASURIES:
        ts2 = d2["treasury_stats"][t]
        assert ts2["connected_components"] == 1 and ts2["graph_bridges"] == 0, f"SF6 non-biconnected graph on {t}"
        assert ts2["var_inflation_ratio"] > 3.5, f"SF6 weak plug-in variance inflation on {t}"
        assert ts2["corr_ap_plug"] < 0.0 and ts2["corr_ap_kss"] > 0.65, f"SF6 assortative sign flip missing on {t}"

    # SF7: Step 3 non-Gaussian ICA unmixing vs GMM2 & within-LCA residual correlation refutation
    for t in analysis.TREASURIES:
        ts3 = d3["treasury_stats"][t]
        assert ts3["marg_modes_log"] == [1, 1, 1], f"SF7 log marginals not unimodal on {t}"
        assert ts3["ica_comp_modes"] == [1, 1, 2], f"SF7 ICA modes not [1,1,2] on {t}: {ts3['ica_comp_modes']}"
        assert ts3["delta_ll_ica_vs_gmm2"] > 5000.0, f"SF7 ICA vs GMM2 delta LL weak on {t}"
        assert ts3["corr_wh_within_lca"] > 0.50, f"SF7 within-LCA correlation weak on {t}"

    # SF8: Distractor-deletion invariance across 3 excluded Slovenian releases
    distractors = [
        "slovenia_vineyard_census_2025.csv",
        "industrial_producer_price_index_2024_2026.xlsx",
        "public_library_circulation_2025.json",
    ]
    with tempfile.TemporaryDirectory(prefix="sf8_ag2v8_") as tmp:
        for fn in os.listdir(tdir):
            if fn not in distractors:
                shutil.copy2(os.path.join(tdir, fn), os.path.join(tmp, fn))
        res_nodist = analysis.run_full_analysis(tmp)
        for t in analysis.TREASURIES:
            assert abs(res_nodist["treasuries"][t]["liability_eur_m"] - fig["treasuries"][t]["liability_eur_m"]) < 1e-6, "SF8 distractor leakage"

    # SF9: Full 1,728-combination stability & all 27 shortcut scenarios miss golden tiers
    assert fig["stability"]["total_combinations"] == 1728, "SF9 combo count"
    assert fig["stability"]["tier_flips"] == 0, f"SF9 flips={fig['stability']['tier_flips']}"
    assert len(fig["scenarios"]) == 27, f"SF9 expected 27 scenarios, got {len(fig['scenarios'])}"
    for sname, sc in fig["scenarios"].items():
        assert sc["matches_golden_tiers"] is False, f"SF9 unstumped scenario: {sname}"

    # Unimodality audit on continuous shipped columns
    x1, x2, x3 = [], [], []
    with open(os.path.join(tdir, "e_uprava_signs_of_life_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            x1.append(float(r["postal_receipt_index"]))
            x2.append(float(r["digital_tax_health_index"]))
            x3.append(float(r["municipal_service_index"]))
    _assert_unimodal(x1, "e_uprava.postal_receipt_index")
    _assert_unimodal(x2, "e_uprava.digital_tax_health_index")
    _assert_unimodal(x3, "e_uprava.municipal_service_index")

    inc_by_tr = {t: [] for t in analysis.TREASURIES}
    with open(os.path.join(tdir, "linked_household_employer_panel_2025_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            inc_by_tr[r["treasury"]].append(float(r["annual_equivalized_income_eur"]))
    for t in analysis.TREASURIES:
        _assert_unimodal(np.log(inc_by_tr[t]), f"linked_panel_log_income.{t}")

    conn = sqlite3.connect(os.path.join(tdir, "municipal_meter_registry_2026.sqlite"))
    mmap = {m: (tr_n, us) for m, tr_n, us in conn.execute("SELECT m.meter_id, d.treasury, m.utility_system FROM meters m JOIN dwellings d ON m.dwelling_id=d.dwelling_id")}
    conn.close()
    u_vals = {(t, u): [] for t in analysis.TREASURIES for u in ("WATER_SUPPLY", "DISTRICT_HEATING", "ELECTRIC_GRID")}
    with open(os.path.join(tdir, "municipal_utility_meters_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tr_n, us = mmap[r["meter_id"]]
            val = float(r["annual_consumption_value"])
            assert val > 0.0, f"Non-positive physical utility reading: {val}"
            u_vals[(tr_n, us)].append(val)
    for (t, us), vals in u_vals.items():
        _assert_unimodal(np.log(vals), f"utility_meters_log.{t}.{us}")

    # Zero em/en dashes across prose, PDF, JSON, XLSX
    bad_dash = ("\u2014", "\u2013")
    for fp in [
        os.path.join(TASK_DIR, "prompt.txt"),
        os.path.join(TASK_DIR, "submission.md"),
        os.path.join(tdir, "statutory_appropriation_bands_2027.json"),
        os.path.join(gdir, "slovenia_2027_equalization_filing.json"),
    ]:
        txt = open(fp, encoding="utf-8").read()
        for ch in bad_dash:
            assert ch not in txt, f"Em/en dash found in {fp}"
    pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(tdir, "Parliamentary_Resolution_2027_Housing_Equalization.pdf")).pages)
    for ch in bad_dash:
        assert ch not in pdf_txt, "Em/en dash found in resolution PDF"

    # Golden Excel formula cache & error audit + JSON reconciliation
    xl_path = os.path.join(gdir, "slovenia_2027_housing_equalization_model.xlsx")
    wb_f = openpyxl.load_workbook(xl_path, data_only=False)
    wb_v = openpyxl.load_workbook(xl_path, data_only=True)
    n_formulas = 0
    for sn in wb_f.sheetnames:
        ws_f, ws_v = wb_f[sn], wb_v[sn]
        for row in ws_f.iter_rows():
            for cell in row:
                val = cell.value
                if isinstance(val, str):
                    for ch in bad_dash:
                        assert ch not in val, f"Em/en dash in XLSX {sn}!{cell.coordinate}"
                if isinstance(val, str) and val.startswith("="):
                    n_formulas += 1
                    cv = ws_v[cell.coordinate].value
                    assert cv is not None, f"Uncached formula at {sn}!{cell.coordinate}: {val}"
                    if isinstance(cv, str):
                        for err in EXCEL_ERRORS:
                            assert not cv.startswith(err), f"Excel error at {sn}!{cell.coordinate}: {cv}"

    ws1 = wb_v["Equalization Summary"]
    assert abs(float(ws1["H8"].value) - fig["treasuries"]["Zahodna Slovenija"]["liability_eur_m"]) < 0.02
    assert abs(float(ws1["H9"].value) - fig["treasuries"]["Vzhodna Slovenija"]["liability_eur_m"]) < 0.02
    assert ws1["I8"].value == "Tier II" and ws1["I9"].value == "Tier III"
    assert abs(float(ws1["H10"].value) - fig["national_liability_eur_m"]) < 0.02
    wb_f.close()
    wb_v.close()

    with open(os.path.join(gdir, "slovenia_2027_equalization_filing.json"), encoding="utf-8") as f:
        man = json.load(f)
    assert man["cohesion_treasuries"][0]["assigned_tier_code"] == "Tier II"
    assert man["cohesion_treasuries"][1]["assigned_tier_code"] == "Tier III"
    assert abs(man["national_summary"]["projected_liability_eur_m"] - round(fig["national_liability_eur_m"], 2)) < 1e-6

    print(
        f"CHECKS PASS: SF1-SF9 verified (27/27 scenarios stumped), continuous archives strictly unimodal, "
        f"{n_formulas} Calc-cached formulas with 0 errors, JSON+XLSX reconciled, 0 em/en dashes."
    )


if __name__ == "__main__":
    check_all()
