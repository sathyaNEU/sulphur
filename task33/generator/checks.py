#!/usr/bin/env python3
"""task33/generator/checks.py: Exhaustive assertion suite for Architecture 8 (Bar Block R1..R7, SF1..SF12, Calc audit).

Asserts exact round-trip fidelity against frozen core.py, every semantic fork SF1..SF12 in DESIGN_NOTE.md,
distractor deletion invariance, process-native hygiene, live LibreOffice Calc recalculation (0 formula errors),
and realism/container hygiene.
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402


PASSED = 0


def check(cond, label, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSED += 1


def _pdf_text(pdf_path):
    r = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True)
    return re.sub(r"\s+", " ", r.stdout)


def _calc_recalc_audit(xlsx_path, figs):
    """Run headless LibreOffice Calc recalculation and assert 0 formula errors and exact value match."""
    tmp = tempfile.mkdtemp(prefix="calc-audit-")
    try:
        prof = "file://" + os.path.join(tmp, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            check=True, capture_output=True, timeout=180,
        )
        out_xlsx = os.path.join(tmp, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(out_xlsx, data_only=True)
        err_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
        errors = []
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and any(tok in cell.value for tok in err_tokens):
                        errors.append(f"{ws.title}!{cell.coordinate}={cell.value!r}")
        check(not errors, "R6 Calc zero formula errors", f"Found errors: {errors[:5]}")

        ws1 = wb["Threshold_Optimization"]
        check(int(ws1["B4"].value) == figs["recommended_threshold_wm2"], "R6 Calc optimal dial B4", str(ws1["B4"].value))
        check(abs(float(ws1["B5"].value) - figs["cost_optimal_m"]) < 0.05, "R6 Calc optimal cost B5", str(ws1["B5"].value))
        check(abs(float(ws1["B6"].value) - figs["cost_legacy_15_m"]) < 0.05, "R6 Calc legacy cost B6", str(ws1["B6"].value))
        check(abs(float(ws1["B7"].value) - figs["cost_saving_vs_legacy_m"]) < 0.05, "R6 Calc saving B7", str(ws1["B7"].value))
        check(abs(float(ws1["H5"].value) - figs["step1_total_golden_h"]) < 0.05, "R6 Calc linked D_encl H5", str(ws1["H5"].value))
        check(abs(float(ws1["H6"].value) - figs["step2_upstream_golden_h"]) < 0.05, "R6 Calc linked H_up H6", str(ws1["H6"].value))
        check(abs(float(ws1["H7"].value) - figs["step2_downstream_golden_h"]) < 0.05, "R6 Calc linked H_down H7", str(ws1["H7"].value))
        check(abs(float(ws1["H8"].value) - figs["step3_fa_network_t10"]) < 0.05, "R6 Calc linked N_FA(10) H8", str(ws1["H8"].value))

        for idx, tau in enumerate(core.THRESHOLDS):
            r = 13 + idx
            got_cost = float(ws1.cell(row=r, column=10).value)
            want_cost = figs["cost_curve"][str(tau)]["total_cost_m"]
            check(abs(got_cost - want_cost) < 0.05, f"R6 Calc cost row tau={tau}", f"got={got_cost} want={want_cost}")
        wb.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    global PASSED
    PASSED = 0

    figs = json.load(open(WD.FIGURES_JSON, encoding="utf-8"))
    eff = json.load(open(WD.EFFORT_JSON, encoding="utf-8"))
    P = reader.read_pack(WD.TARGET_DIR)
    W_core = core.world(core.SEED)
    spec_core, aux_core = core.evaluate(W_core)

    # ------------------------------------------------------------------
    # R1: Pack vs frozen core.py exact reproduction
    # ------------------------------------------------------------------
    check(figs["recommended_threshold_wm2"] == 10, "R1 optimal dial == 10 W/m^2", str(figs["recommended_threshold_wm2"]))
    check(aux_core["g_best"] == "T10", "R1 core.py g_best == T10", aux_core["g_best"])
    check(abs(figs["s1_elqui_ridge_h"] - aux_core["s1_m"]["golden"]["Elqui Ridge"]) < 0.05, "R1 Elqui Ridge fidelity")
    check(abs(figs["s1_copiapo_mesa_h"] - aux_core["s1_m"]["golden"]["Copiapo Mesa"]) < 0.05, "R1 Copiapo Mesa fidelity")
    check(abs(figs["s2_huasco_bench_h"] - aux_core["s2_m"]["golden"]["Huasco Bench"]) < 0.05, "R1 Huasco Bench fidelity")
    check(abs(figs["s2_taltal_bluff_h"] - aux_core["s2_m"]["golden"]["Taltal Bluff"]) < 0.05, "R1 Taltal Bluff fidelity")
    check(abs(figs["s3_atacama_crest_fa_08"] - aux_core["s3_m"]["golden"]["fa_by_obs_t08"]["Atacama Crest"]) < 0.05, "R1 Atacama Crest fidelity")
    check(abs(figs["s3_huasco_bench_fa_08"] - aux_core["s3_m"]["golden"]["fa_by_obs_t08"]["Huasco Bench"]) < 0.05, "R1 Huasco Bench FA fidelity")
    check(abs(figs["cost_optimal_m"] - aux_core["gold_costs"]["T10"]) < 0.15, "R1 T10 cost fidelity")

    # ------------------------------------------------------------------
    # R2: Zero leak columns, zero forbidden boilerplate, zero em dashes
    # ------------------------------------------------------------------
    db_path = os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["enclosure_db"])
    conn = sqlite3.connect(db_path)
    for tbl in ("enclosure_registry", "enclosure_drift_quarterly", "scada_barometry_legacy", "scada_barometry_v2"):
        cols = [r[1].lower() for r in conn.execute(f"PRAGMA table_info({tbl})").fetchall()]
        for bad in ("delta_p", "pressurization_sign", "polarity", "true_sign", "gauge_sign"):
            check(bad not in cols, f"R2 no leak column {bad} in {tbl}", str(cols))
    conn.close()

    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["spectral_alerts"]), encoding="utf-8") as fh:
        first_alert = json.loads(fh.readline())
        for bad in ("true_origin", "cascade_flag", "victim", "kind"):
            check(bad not in first_alert, f"R2 no leak key {bad} in spectral_alerts NDJSON")

    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["pyr_watchdog"]), encoding="utf-8") as fh:
        pyr_cols = [c.strip().lower() for c in next(csv.reader(fh))]
        for bad in ("is_stalled", "voltage_margin", "fan_hold_v", "bus_voltage_v", "p_stall"):
            check(bad not in pyr_cols, f"R2 no leak column {bad} in pyranometer CSV")

    # Zero em dashes across submission.md, prompt.txt, field log, JSONs
    for p in [
        WD.SUBMISSION_MD,
        WD.PROMPT_TXT,
        os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["field_log"]),
        os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["pyr_certs"]),
    ]:
        txt = open(p, encoding="utf-8").read()
        check("\u2014" not in txt, f"R2 no em dash in {os.path.basename(p)}")

    # ------------------------------------------------------------------
    # R3: 64-variant determinism battery + 6 +/-20% forcing perturbations
    # ------------------------------------------------------------------
    fam = eff["forcing"]["golden_family"]
    check(len(fam) == 64, "R3 64 variants run on cut pack", str(len(fam)))
    check(all(x["answer"] == "10 W/m^2" for x in fam), "R3 64/64 variants select 10 W/m^2")
    check(figs["min_variant_margin_t09_m"] >= 45.0, "R3 min margin vs 9 W/m^2", str(figs["min_variant_margin_t09_m"]))
    check(figs["min_variant_margin_t11_m"] >= 40.0, "R3 min margin vs 11 W/m^2", str(figs["min_variant_margin_t11_m"]))
    perts = eff["forcing"]["perturbations"]
    check(len(perts) == 6 and all(x["answer"] == "10 W/m^2" for x in perts), "R3 6/6 +/-20% forcing perturbations hold 10 W/m^2")

    # ------------------------------------------------------------------
    # R4: Distractor deletion invariance
    # ------------------------------------------------------------------
    tmp_nodist = tempfile.mkdtemp(prefix="nodist-")
    try:
        shutil.copytree(WD.TARGET_DIR, os.path.join(tmp_nodist, "target"))
        tcopy = os.path.join(tmp_nodist, "target")
        os.remove(os.path.join(tcopy, WD.TARGET_FILES["dist_ozone"]))
        os.remove(os.path.join(tcopy, WD.TARGET_FILES["dist_sky"]))
        figs_nodist, _ = results.compute_all(target_dir=tcopy, write_files=False)
        check(figs_nodist["recommended_threshold_label"] == figs["recommended_threshold_label"], "R4 distractor deletion call invariant")
        check(figs_nodist["cost_optimal_m"] == figs["cost_optimal_m"], "R4 distractor deletion cost exact match")
        check(figs_nodist["s1_elqui_ridge_h"] == figs["s1_elqui_ridge_h"], "R4 distractor deletion S1 exact match")
        check(figs_nodist["s2_huasco_bench_h"] == figs["s2_huasco_bench_h"], "R4 distractor deletion S2 exact match")
        check(figs_nodist["s3_atacama_crest_fa_08"] == figs["s3_atacama_crest_fa_08"], "R4 distractor deletion S3 exact match")
    finally:
        shutil.rmtree(tmp_nodist, ignore_errors=True)

    # ------------------------------------------------------------------
    # R5: Process-native hygiene neutrality (SQLite union, units, UTC, JSON certs)
    # ------------------------------------------------------------------
    check(P["s1"]["n_baro_legacy"] == 130 * 216, "R5 legacy barometry rows == 28,080")
    check(P["s1"]["n_baro_v2"] == 130 * 216, "R5 v2 barometry rows == 28,080")
    check(P["s2"]["n_mw_converted"] == 120 * 6 * 6, "R5 early-2022 mW/cm^2 converted rows == 4,320")
    check(P["s3"]["n_bus_rows"] == 6 * 1100 and P["s3"]["n_pyr_rows"] == 36 * 1100, "R5 UTC-04:00 -> UTC 1-to-1 alignment")

    # ------------------------------------------------------------------
    # R6: Live LibreOffice Calc recalculation audit + PPTX text consistency
    # ------------------------------------------------------------------
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["workbook"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["briefing"])
    _calc_recalc_audit(xlsx_path, figs)

    prs = Presentation(pptx_path)
    check(len(prs.slides) == 6, "R6 PPTX has 6 slides", str(len(prs.slides)))
    ppt_text = "\n".join(
        sh.text_frame.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    check("10 W/m^2" in ppt_text, "R6 PPTX names 10 W/m^2 call")
    check(f"{figs['cost_optimal_m']:,.2f}" in ppt_text, "R6 PPTX names optimal cost")
    check(f"{figs['cost_saving_vs_legacy_m']:,.2f}" in ppt_text, "R6 PPTX names saving vs legacy")

    # ------------------------------------------------------------------
    # R7: Input gates, realism sweep, and PDF verification
    # ------------------------------------------------------------------
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check(len(tfiles) == 12, "R7 exactly 12 target files", str(len(tfiles)))
    check(np.min(P["s1"]["rows_D"]) >= 0.15, "R7 dust AOD >= 0.15", str(np.min(P["s1"]["rows_D"])))
    check(34.0 <= figs["baro_span_kpa"] <= 38.0, "R7 Andean elevation barometry span ~36.1 kPa", str(figs["baro_span_kpa"]))

    # Verify chronological sort order and valid non-leap-day timestamps in NDJSON
    prev_key = None
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["spectral_alerts"]), encoding="utf-8") as fh:
        for ln in fh:
            rec = json.loads(ln)
            check("2024-02-29" not in rec["alert_onset_utc"] and "2024-02-29" not in rec["alert_clear_utc"], "R7 no leap-day bug in NDJSON")
            check(rec["alert_clear_utc"][:10] <= WD.AS_OF_DATE, "R7 alert_clear_utc <= as_of")
            key = (rec["alert_onset_utc"], rec["observatory"], rec["episode_id"])
            if prev_key is not None:
                check(key >= prev_key, "R7 NDJSON sorted chronologically", f"{key} < {prev_key}")
            prev_key = key

    # Verify enclosure installed_date reconciles with 2022-Q1 age
    conn = sqlite3.connect(db_path)
    reg_dates = dict(conn.execute("SELECT enclosure_id, installed_date FROM enclosure_registry").fetchall())
    q0_ages = conn.execute("SELECT enclosure_id, enclosure_age_yr FROM enclosure_drift_quarterly WHERE quarter_label='2022-Q1'").fetchall()
    conn.close()
    ref_2022 = dt.date(2022, 1, 1)
    for eid, age_q0 in q0_ages:
        inst_d = dt.date.fromisoformat(reg_dates[eid])
        implied_age = (ref_2022 - inst_d).days / 365.25
        check(abs(implied_age - float(age_q0)) < 0.02, "R7 installed_date reconciles with 2022-Q1 age", f"{eid}: {implied_age:.3f} vs {age_q0}")

    # ------------------------------------------------------------------
    # Explicit Semantic Fork Assertions: SF1 through SF12 (1-to-1 with DESIGN_NOTE.md)
    # ------------------------------------------------------------------
    pdf_txt = _pdf_text(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["governance_pdf"]))

    # SF1: Discrete integer threshold grid 6..16 W/m^2 and tighter setting on exact tie
    check("6, 7, 8, 9, 10, 11, 12, 13, 14, 15, and 16 W/m^2" in pdf_txt and "tighter" in pdf_txt.lower(), "SF1 threshold grid & tie-break pinned in PDF")

    # SF2: Cost objective C(tau) and CLP unit rates (985,000 / 760,000 / 1,060,000)
    check("985,000" in pdf_txt and "760,000" in pdf_txt and "1,060,000" in pdf_txt, "SF2 QA cost rates pinned in PDF")

    # SF3: 5-year 2022-01-01..2026-12-31 baseline & multi-format harmonization
    check("2022-01-01" in pdf_txt and "2026-12-31" in pdf_txt and "July 2024" in pdf_txt and "UTC-04:00" in pdf_txt, "SF3 5-yr conformance pinned in PDF")

    # SF4: 5-year quarterly climatology on 120 aged active enclosures
    check("five-year (2022-2026) quarterly mean" in pdf_txt and "120 active" in pdf_txt, "SF4 Step 1 climatology pinned in PDF")

    # SF5: Step 1 directional-interaction estimator family (4 variants inside bands & select 10 W/m^2)
    for rk in ("s1_logols", "s1_contdp", "s1_perobs"):
        r_elq = figs["valid_routes"][rk]["elqui_ridge_h"]
        r_cop = figs["valid_routes"][rk]["copiapo_mesa_h"]
        check(figs["bands"]["s1_elqui_ridge_h"][0] <= r_elq <= figs["bands"]["s1_elqui_ridge_h"][1], f"SF5 {rk} Elqui inside band")
        check(figs["bands"]["s1_copiapo_mesa_h"][0] <= r_cop <= figs["bands"]["s1_copiapo_mesa_h"][1], f"SF5 {rk} Copiapo inside band")

    # SF6: Constant per-enclosure physical pressurization polarity across all 260 Mondays
    dp_all = P["s1"]["supply_wk"] - P["s1"]["baro_wk"]
    signs_all = np.sign(dp_all)
    const_enc = np.all(signs_all == signs_all[:, :1], axis=1)
    check(bool(np.all(const_enc)), "SF6 constant enclosure polarity across all 260 weeks")

    # SF7: Single-origin episode duration attribution pinned in PDF
    check("credited once to the single physical originating observatory" in pdf_txt, "SF7 single-origin attribution pinned in PDF")

    # SF8: Upstream vs downstream tier mapping pinned in Spectral_Duty tab
    check(set(k for k, v in P["tiers"].items() if v == "Upstream") == set(core.UPSTREAM_TIER), "SF8 upstream tier exact match")
    check(set(k for k, v in P["tiers"].items() if v == "Downstream") == set(core.DOWNSTREAM_TIER), "SF8 downstream tier exact match")

    # SF9: Step 2 de-synopting & own-norm onset family (4 variants inside bands & select 10 W/m^2)
    for rk in ("s2_loo", "s2_trimmed", "s2_huber"):
        r_hua = figs["valid_routes"][rk]["huasco_bench_h"]
        r_tal = figs["valid_routes"][rk]["taltal_bluff_h"]
        check(figs["bands"]["s2_huasco_bench_h"][0] <= r_hua <= figs["bands"]["s2_huasco_bench_h"][1], f"SF9 {rk} Huasco inside band")
        check(figs["bands"]["s2_taltal_bluff_h"][0] <= r_tal <= figs["bands"]["s2_taltal_bluff_h"][1], f"SF9 {rk} Taltal inside band")

    # SF10: Step 3 crossing-point estimator family (4 variants inside bands & select 10 W/m^2)
    for rk in ("s3_smooth", "s3_empirical", "s3_gauss_mle"):
        r_ata = figs["valid_routes"][rk]["atacama_crest_08"]
        r_hua = figs["valid_routes"][rk]["huasco_bench_08"]
        check(figs["bands"]["s3_atacama_crest_fa_08"][0] <= r_ata <= figs["bands"]["s3_atacama_crest_fa_08"][1], f"SF10 {rk} Atacama inside band")
        check(figs["bands"]["s3_huasco_bench_fa_08"][0] <= r_hua <= figs["bands"]["s3_huasco_bench_fa_08"][1], f"SF10 {rk} Huasco inside band")

    # SF11: Latest effective_date certification precedence pinned in PDF & mixed ordering in JSON
    check("latest effective date governs" in pdf_txt, "SF11 latest effective-date cert precedence pinned in PDF")
    cert_doc = json.load(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["pyr_certs"]), encoding="utf-8"))
    n_non_last_latest = sum(
        1 for inst in cert_doc["instruments"]
        if max(inst["cert_revisions"], key=lambda r: r["effective_date"])["cert_id"] != inst["cert_revisions"][-1]["cert_id"]
    )
    check(n_non_last_latest >= 12, "SF11 JSON cert_revisions order genuinely mixed", str(n_non_last_latest))

    # SF12: Atmospheric distractor files scoped out in PDF Section 1.2
    check("upper-air atmospheric sounding" in pdf_txt.lower() and "outside automated watchdog cost accounting" in pdf_txt.lower(), "SF12 distractor scope pinned in PDF")

    print(f"PASS  checks.py (task33 arch v8): {PASSED} assertions passed, 0 failed")


if __name__ == "__main__":
    main()
