#!/usr/bin/env python3
"""Comprehensive assertion suite for ag_task1 (bar block, semantic forks SF1-SF13, LibreOffice Calc
formula evaluation, exact CSV & XLSX conformance, and pack vs core.py consistency).
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl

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
    spec_core, diag_core = C.build_spec(C.SEED)

    # 1. Exact agreement between pack-parsed analysis and core.py truth/golden
    for b in C.BOOKS:
        g_pack = res["gold_asm"]["members"][b]
        g_core = diag_core["gold_asm"]["members"][b]
        assert abs(g_pack - g_core) < 0.05, f"Pack vs core mismatch on {b}: {g_pack} vs {g_core}"
        assert abs(fig["book_reserves_chf_m"][b] - round(g_pack, 2)) < 1e-6

    # 2. Bar block: R1-R6, falsification, forcing perturbations, and one-fact shortcuts
    fal = fig["falsification"]
    for rk in ("direct", "rigorous", "reflex", "cutoff", "over_all"):
        assert fal[rk]["composite"] >= 3.0 * fal["golden"]["composite"], f"Falsification too close for {rk}"
    assert all(p["holds"] for p in fig["forcing"]), "Forcing +/-20% perturbation failed"
    for sk in ("S1_lost", "S2_lost", "S3_lost", "direct", "rigorous", "reflex", "generous", "hedge", "cutoff",
               "over_S1", "over_S2", "over_S3", "ofs_S1", "ofs_S2", "ofs_S3"):
        assert fig["routes"][sk]["tier_call"] != fig["tier_call"], f"Shortcut/rival {sk} landed golden call!"
    for v in fig["variants"]:
        assert v["answer"] == fig["tier_call"], f"Honest variant {v['name']} broke tier call!"

    # 3. Semantic Fork assertions (SF1 through SF13 matching DESIGN_NOTE.md)
    data = res["data"]
    # SF1: top-13 vs top-12 ES95 rolling 5-day windows give the same tier call
    def _es_top_k(daily_peaks, k):
        c = np.convolve(daily_peaks, np.ones(C.ES_WINDOW), mode="valid")
        return float(np.mean(np.sort(c)[-k:]))
    d_top12 = {}
    for b in C.BOOKS:
        sp = res["s1_par"][b]
        vr27 = (data["V"] * C.V_VOL_SCALE_2027) / data["v_med"]
        alp27 = sp["alpha0"] / (1.0 + sp["kappa"] * (vr27 ** sp["p"]))
        m27 = C.BOOK_PARAMS[b]["sched_notional_2027"]
        U27 = C._sim_stock_path(data["s1"][b]["c_pos"] * m27, data["s1"][b]["c_neg"] * m27, alp27, sp["gamma"])
        d_top12[b] = _es_top_k(np.max(U27, axis=1), 12)
    asm_sf1 = C.assemble(d_top12, res["h_g"], res["th_g"])
    assert [f"{b}: {AN.tier_label(asm_sf1['members'][b])}" for b in sorted(C.BOOKS)] == fig["tier_call"], "SF1 failed"

    # SF2: 8 hourly slots 09:00-16:00 CET vs snapshot-only (snapshots fail F1 by >7x)
    assert data["s1"]["NORD-EQ"]["c_pos"].shape[1] == 8, "SF2 hourly slots != 8"
    assert fal["cutoff"]["f1_chf_m"] > 5.0 * fal["golden"]["f1_chf_m"], "SF2 snapshot-only did not fail F1"

    # SF3: intraday stock morning reset (U starts at 0 each day; verified via F1 < 0.35 CHF M)
    assert fal["golden"]["f1_chf_m"] < 0.35, "SF3 morning reset check failed"

    # SF4: incremental haircut above baseline (all observed haircuts >= baseline)
    base_arr = np.array([x["base_hc"] for x in data["bonds"]])[:, None]
    assert float(np.min(data["hc_obs"] - base_arr)) >= -1e-6, "SF4 haircut below baseline"

    # SF5: guarantee hierarchy effective as of 2026-12-31 (expired pre-M&A rows excluded)
    assert data["pack_stats"]["expired_hierarchy_rows"] >= 20, "SF5 expired M&A rows missing"
    assert all(x["ult_id"].startswith("ULT-") for x in data["bonds"]), "SF5 unresolved ultimate parent"

    # SF6: normalized cosine alignment clipped to [0, 1]
    assert all(0.0 <= x["rho"] <= 1.0 for x in data["bonds"]), "SF6 alignment out of [0,1]"

    # SF7: 2027 projected MV basis matches clearing_schedule_2027.xlsx per book
    for b in C.BOOKS:
        s_mv = sum(x["mv_2027"] for x in data["bonds"] if x["book"] == b)
        assert abs(s_mv - data["sched"][b]["mv_2027"]) < 1e-2, f"SF7 MV mismatch for {b}"

    # SF8: omnibus pool free headroom H_avail = K_pool - E_planned == 240 - 178 = 62.0 CHF M
    assert abs(np.max(np.abs((data["E_planned"] + data["H_avail"]) - 240.0))) < 1e-2, "SF8 daily lots != 240M"
    assert abs(data["pack_stats"]["h_avail_2027_chf_m"] - 62.0) < 1e-6, "SF8 2027 H_avail != 62.0M"

    # SF9: C3 fixed schedule weights sum to 1.0000 and are independent of S1
    assert abs(sum(data["sched"][b]["sched_weight"] for b in C.BOOKS) - 1.0) < 1e-6, "SF9 sched_weight sum != 1"
    assert abs(fig["routes"]["S1_lost"]["c3"] - fig["c3_cross_margin_offset_pct"]) < 1e-6, "SF9 C3 not S1-independent"

    # SF10: superseded pledge versions excluded cleanly
    assert data["pack_stats"]["superseded_pledge_rows"] >= 25 and data["pack_stats"]["active_bonds"] == 288, "SF10 superseded count"

    # SF11: CHF_K rows converted cleanly (1/3 of 36,288 = 12,096 rows) and daily EOD matches hourly sum
    assert data["pack_stats"]["chf_k_converted_rows"] == 12096, "SF11 CHF_K count mismatch"
    for b in C.BOOKS:
        eod_calc = np.sum(data["s1"][b]["c_pos"] - data["s1"][b]["c_neg"], axis=1)
        assert float(np.max(np.abs(eod_calc - data["s1"][b]["eod_net"]))) < 1e-4, f"SF11 EOD recon failed on {b}"

    # SF12: tier boundary margin >= 9.0M from both 35.0 and 60.0 (boundary inequality immaterial)
    min_margin = min(min(abs(fig["book_reserves_chf_m"][b] - ln) for ln in C.TIER_LINES) for b in C.BOOKS)
    assert min_margin >= 9.0, f"SF12 margin too small: {min_margin}"

    # SF13: 22 nonlinear functional-form, robust & profile-CI estimation variants all file identical call
    assert len(fig["variants"]) == 22, "SF13 variant count != 22"

    # 4. Golden CSV schema & exact value verification
    csv_path = os.path.join(GOLDEN, DL.FILES["csv"])
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    expected_cols = [
        "book_id", "gross_intraday_draw_2027_chf_m", "effective_offset_2027_pct",
        "net_vm_draw_2027_chf_m", "stressed_haircut_gap_2027_chf_m", "stress_reserve_2027_chf_m",
        "reserve_band_low_chf_m", "reserve_band_high_chf_m", "renewal_tier",
    ]
    assert list(rows[0].keys()) == expected_cols, "Golden CSV schema mismatch"
    assert len(rows) == 6
    bmap = {r["book_id"]: r for r in fig["book_rows"]}
    for r in rows:
        b = r["book_id"]
        assert abs(float(r["stress_reserve_2027_chf_m"]) - bmap[b]["stress_reserve_2027_chf_m"]) < 1e-6
        assert r["renewal_tier"] == bmap[b]["renewal_tier"]

    # 5. Golden XLSX live formula verification via LibreOffice Calc recalculation
    wb_path = os.path.join(GOLDEN, DL.FILES["wb"])
    tmp_dir = tempfile.mkdtemp(prefix="ag1-calc-")
    try:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp_dir, wb_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc_path = os.path.join(tmp_dir, os.path.basename(wb_path))
        wb_eval = openpyxl.load_workbook(recalc_path, data_only=True)
        wb_form = openpyxl.load_workbook(wb_path, data_only=False)
        # Ensure zero Excel formula errors across all sheets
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
        assert formula_count >= 40, f"Too few live formulas: {formula_count}"
        ws_es = wb_eval["Executive_Summary"]
        assert abs(float(ws_es["B5"].value) - fig["pool_total_reserve_chf_m"]) < 0.05
        assert abs(float(ws_es["B6"].value) - fig["expand_tier_reserve_chf_m"]) < 0.05
        assert abs(float(ws_es["B7"].value) - fig["pool_net_vm_draw_chf_m"]) < 0.05
        assert abs(float(ws_es["B8"].value) - fig["c1_intraday_draw_2027_chf_m"]) < 0.05
        assert abs(float(ws_es["B9"].value) - fig["c2_haircut_gap_2027_chf_m"]) < 0.05
        assert abs(float(ws_es["B10"].value) * 100.0 - fig["c3_cross_margin_offset_pct"]) < 0.05
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    print(
        f"PASS checks (ag_task1): pack==core, SF1-SF13 asserted, "
        f"LibreOffice Calc verified {formula_count} live formulas with 0 errors, "
        f"Total={fig['pool_total_reserve_chf_m']:.2f}M, min_margin={min_margin:.2f}M"
    )


if __name__ == "__main__":
    main()
