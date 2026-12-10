#!/usr/bin/env python3
"""Comprehensive 60+ assertion suite for ag_task12 v5 (R1-R7 bar block, SF1-SF14, core fidelity,
3-extractor PDF checks with positive controls, distractor deletion test, realism sweep, Calc formulas).
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "valois_mandate_conversion_2027.xlsx")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "valois_conversion_schedule_2027.csv")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
PROMPT_PATH = os.path.join(TASK_DIR, "prompt.txt")
DESIGN_PATH = os.path.join(TASK_DIR, "DESIGN_NOTE.md")

DISTRACTORS = [
    "france_banque_sme_insolvency_index_2019_2026.csv",
    "external_dca_call_center_sla_2024_2026.csv",
    "paris_headquarters_it_licensing_budget_2027.xlsx",
]


def _extract_pdf_3ways(pdf_path):
    """Read a PDF via 3 independent extractors: pypdf (lenient), pypdf (strict), and pdftotext -layout."""
    import pypdf

    r_len = pypdf.PdfReader(pdf_path, strict=False)
    t_len = "\n".join(p.extract_text() or "" for p in r_len.pages)

    r_str = pypdf.PdfReader(pdf_path, strict=True)
    t_str = "\n".join(p.extract_text() or "" for p in r_str.pages)

    p = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True)
    t_txt = p.stdout
    return [("pypdf-lenient", t_len), ("pypdf-strict", t_str), ("pdftotext-layout", t_txt)]


def run_checks():
    n_assert = 0

    def chk(cond, msg):
        nonlocal n_assert
        assert cond, msg
        n_assert += 1

    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    eff = json.load(open(EFFORT_PATH, encoding="utf-8"))
    res = analysis.solve_all(TARGET_DIR, dedup=True)
    ctrl = res["data"]["controls"]

    # ==========================================================================
    # 1. Exact fidelity to frozen core.py (SEED = 5127)
    # ==========================================================================
    rng = np.random.default_rng(core.SEED)
    cs1 = core.run_step1(core.simulate_step1(rng))["golden"]
    cs2 = core.run_step2(core.simulate_step2(rng))["golden"]
    cs3 = core.run_step3(core.simulate_step3(rng))["golden"]
    csur = core.combine_eur_m(cs1, cs2, cs3)
    cqual = sorted([r for r in core.REGIONS if csur[r] >= core.HURDLE_EUR_M])

    for r in core.REGIONS:
        chk(abs(res["s1_gold"][r] - cs1[r]) < 0.08, f"S1 core drift on {r}: {res['s1_gold'][r]} vs {cs1[r]}")
        chk(abs(res["s2_gold"][r] - cs2[r]) < 0.08, f"S2 core drift on {r}: {res['s2_gold'][r]} vs {cs2[r]}")
        chk(abs(res["s3_gold"][r] - cs3[r]) < 0.08, f"S3 core drift on {r}: {res['s3_gold'][r]} vs {cs3[r]}")
        chk(abs(res["gold_surplus"][r] - csur[r]) < 0.05, f"Surplus core drift on {r}")
    chk(res["qualifying"] == cqual == ["BORD-NAQ", "LYON-ARA", "TOUL-OCC"], f"Qualifying mismatch: {res['qualifying']}")

    # ==========================================================================
    # 2. Bar Block R1 to R7 (dataset-generation §7.1)
    # ==========================================================================
    # R1: Raw material — no shipped column holds committee_date in outcomes or breakage_date in origination register
    with open(os.path.join(TARGET_DIR, "sme_workout_outcomes_2021_2026.csv"), encoding="utf-8") as f:
        h_s1 = next(csv.reader(f))
    chk("committee_date" not in h_s1 and "restructured_flag" not in h_s1, f"R1 bad columns in workout outcomes: {h_s1}")
    with open(os.path.join(TARGET_DIR, "arrangement_origination_register_2021_2026.csv"), encoding="utf-8") as f:
        h_s2 = next(csv.reader(f))
    chk(not any(k in c.lower() for c in h_s2 for k in ("break", "terminat", "default", "active", "status")), f"R1 leak col in origination: {h_s2}")

    # R2: Neutral mess — dedup=False keeps the exact same 3 conversions
    chk(fig["dedup_neutral_qualifying"] == fig["call_qualifying"], "R2 dedup changed conversion call")

    # R3: Hurried figures outside band on all 6 regions across all 3 steps (0/6 partial-credit leaks!)
    for step_lbl, bkey, rkey in [("S1", "S1", "s1"), ("S2", "S2", "s2"), ("S3", "S3", "s3")]:
        for route_nm in ("direct", "rigorous"):
            hits = []
            for r in core.REGIONS:
                lo, hi = fig["step_bands"][bkey][r]
                val = fig["routes"][route_nm][rkey][r]
                if lo <= val <= hi:
                    hits.append(r)
            chk(len(hits) == 0, f"R3 partial-credit leak on {step_lbl} {route_nm}: {hits}")

    # R4: No plant — zero forbidden naming or decoy terms across target/
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 13, f"R4 expected 13 files in target/, found {len(tfiles)}")
    for fn in tfiles:
        chk(not re.search(r"trap|decoy|distractor|golden|readme|dictionary|manifest|notes", fn, re.I), f"R4 bad filename {fn}")

    # R5: No one thing — each mechanism operates continuously across all 6 regions & single stump fixed still misses call
    for k in ("S1+S2", "S1+S3", "S2+S3"):
        chk(fig["lattice"][k]["qualifying"] != fig["call_qualifying"], f"R5 single stump fixed landed golden on {k}")
    for r in core.REGIONS:
        chk(fig["fitted_params"]["s1"][r]["median_enroll_m"] > 2.5, f"R5 S1 enroll missing in {r}")
        chk(fig["fitted_params"]["s2"][r]["matured_n"] > 100, f"R5 S2 matured missing in {r}")
        chk(abs(fig["fitted_params"]["s3"]["post_multipliers"][r] - 1.0) > 0.35, f"R5 S3 reform missing in {r}")

    # R6: One-fact test — all 3 coded OFS routes miss call and keep 0/6 regions in band on their own step
    for ofs_k, bkey, rkey in [("ofs_S1", "S1", "s1"), ("ofs_S2", "S2", "s2"), ("ofs_S3", "S3", "s3")]:
        chk(fig["routes"][ofs_k]["qualifying"] != fig["call_qualifying"], f"R6 {ofs_k} landed golden call!")
        in_b = [r for r in core.REGIONS if fig["step_bands"][bkey][r][0] <= fig["routes"][ofs_k][rkey][r] <= fig["step_bands"][bkey][r][1]]
        chk(len(in_b) == 0, f"R6 {ofs_k} leaked regions into band: {in_b}")

    # R7: Rivals — full 2,744 Cartesian combos (0 flips), all 6 perturbations (0 flips), falsification ratios > 2.5x
    chk(res["cart_n"] == 2744 and res["cart_flips"] == 0, f"R7 Cartesian flips: {res['cart_flips']}/{res['cart_n']}")
    chk(res["cart_min_clearance"] >= 0.80, f"R7 thin worst-case clearance: {res['cart_min_clearance']}")
    chk(fig["min_clearance_over_spread"] >= 2.5, f"R7 clearance/spread too low: {fig['min_clearance_over_spread']}")
    chk(fig["n_flips_perturbations"] == 0, "R7 perturbation flipped call")
    for rk in ("direct", "rigorous", "ofs", "cutoff", "over"):
        chk(fig["falsification"]["composite"][rk] >= 3.0, f"R7 weak falsification composite on {rk}")

    # ==========================================================================
    # 3. SF1-SF14 Semantic Fork Assertions
    # ==========================================================================
    chk(fig["hurdle_eur_m"] == 1.80 and fig["cap_regions"] == 3 and fig["call_count"] == 3, "SF1")
    chk(ctrl["active_regions"] == 6 and ctrl["drafts_dropped"] == 2, "SF2")
    chk(ctrl["s1_legacy_mapped"] > 8000 and ctrl["s2_orig_legacy_mapped"] > 4000 and ctrl["s3_legacy_mapped"] > 6000, "SF3")
    chk(fig["falsification"]["f1"]["rigorous"] / fig["falsification"]["f1"]["golden"] >= 4.5, "SF4")
    chk(fig["fitted_params"]["s1_sev"]["open_24m_base_pct"] > 38.0, "SF5")
    chk(all(fig["variants"][k]["qualifying"] == fig["call_qualifying"] for k in res["r1"]["variants"]), "SF6")
    chk(ctrl["s2_active_dec26"] == 6022, "SF7")
    chk(ctrl["s2_unmatured"] == 9228 and ctrl["s2_matured"] == 5772, "SF8")
    chk(all(fig["variants"][k]["qualifying"] == fig["call_qualifying"] for k in res["r2"]["variants"]), "SF9")
    chk(ctrl["s3_target_cases"] == 3600, "SF10")
    chk(fig["falsification"]["f3"]["ofs"] / fig["falsification"]["f3"]["golden"] >= 15.0, "SF11")
    chk(all(fig["variants"][k]["qualifying"] == fig["call_qualifying"] for k in res["r3"]["variants"]), "SF12")
    chk(abs(fig["variants"]["V_S3_ipcw_post_gamma"]["s3"]["NANT-PDL"] - fig["step3_cost_pct"]["NANT-PDL"]) < 0.30, "SF13")
    chk(set(DISTRACTORS).issubset(set(tfiles)), "SF14")

    # ==========================================================================
    # 4. Distractor Deletion Test (dataset-generation §8)
    # ==========================================================================
    with tempfile.TemporaryDirectory(prefix="nodist_ag12_") as td:
        for fn in tfiles:
            if fn not in DISTRACTORS:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(td, fn))
        res_nd = analysis.solve_all(td, dedup=True)
        chk(res_nd["qualifying"] == res["qualifying"], "Distractor deletion changed call!")
        for r in core.REGIONS:
            chk(abs(res_nd["gold_surplus"][r] - res["gold_surplus"][r]) < 1e-12, f"Distractor deletion moved {r}")

    # ==========================================================================
    # 5. Three-Extractor PDF Verification with Positive Controls (H25)
    # ==========================================================================
    charter_pdf = os.path.join(TARGET_DIR, "Valois_2027_Mandate_Conversion_Charter.pdf")
    manual_pdf = os.path.join(TARGET_DIR, "Valois_Collections_Operations_Manual_2026.pdf")
    for ename, raw_txt in _extract_pdf_3ways(charter_pdf):
        txt = re.sub(r"\s+", " ", raw_txt)
        chk("EUR 1.80 million" in txt and "at most three regional portfolios" in txt, f"Charter positive control failed ({ename})")
        chk("BINDING_2027" in txt and "DRAFT_2026" in txt, f"Charter binding rule missing ({ename})")
        chk(not re.search(r"immortal|survivor|Weibull|AIPW|Gamma GLM|multiplier", txt, re.I), f"Charter leaked method ({ename})")
        chk("\u2014" not in raw_txt and "\u2013" not in raw_txt, f"Charter contains em/en dash ({ename})")
    for ename, raw_txt in _extract_pdf_3ways(manual_pdf):
        txt = re.sub(r"\s+", " ", raw_txt)
        chk("case filing date" in txt and "VCR-R1 through VCR-R6" in txt, f"Manual positive control failed ({ename})")
        chk("ORDER_TO_PAY" in txt and "CONTESTED_COURT" in txt, f"Manual tracks missing ({ename})")
        chk(not re.search(r"immortal|survivor|Weibull|AIPW|Gamma GLM|multiplier|2\.24|0\.38", txt, re.I), f"Manual leaked method ({ename})")
        chk("\u2014" not in raw_txt and "\u2013" not in raw_txt, f"Manual contains em/en dash ({ename})")

    # ==========================================================================
    # 6. Realism Sweep & Date / Non-Constant ID Invariants (H37 + §7)
    # ==========================================================================
    as_of = dt.date(2026, 12, 31)
    for fn, id_col, d_col in [
        ("sme_workout_outcomes_2021_2026.csv", "workout_account_id", "default_date"),
        ("restructuring_committee_dockets_2021_2026.csv", "docket_id", "committee_date"),
        ("arrangement_origination_register_2021_2026.csv", "arrangement_plan_id", "origination_date"),
        ("active_arrangement_payments_2024_2026.csv", "payment_id", "plan_start_date"),
        ("judicial_enforcement_costs_2021_2026.csv", "litigation_case_id", "filing_date"),
        ("regional_court_registry_log_2021_2026.csv", "notice_id", "effective_date"),
        ("target_2027_enforcement_roster.csv", "target_case_id", None),
    ]:
        with open(os.path.join(TARGET_DIR, fn), encoding="utf-8") as f:
            rd = csv.DictReader(f)
            chk(not any(c.endswith("_flag") for c in rd.fieldnames), f"Sweep-8 _flag col in {fn}")
            ids_num = []
            for row in rd:
                m_num = re.search(r"(\d+)$", row[id_col])
                chk(m_num is not None, f"Bad ID in {fn}: {row[id_col]}")
                ids_num.append(int(m_num.group(1)))
                if d_col:
                    d_v = dt.date.fromisoformat(row[d_col])
                    chk(d_v <= as_of, f"Date past as_of in {fn}: {d_v}")
                for v in row.values():
                    chk(v not in ("nan", "NaN", "None", "True", "False"), f"Python sentinel {v!r} in {fn}")
            u_sorted = sorted(set(ids_num))
            diffs = set(u_sorted[i + 1] - u_sorted[i] for i in range(len(u_sorted) - 1))
            chk(len(diffs) >= 5, f"H37 constant ID step in {fn}: {diffs}")

    # Registry log must contain ZERO tariff multipliers or direction words
    reg_txt = open(os.path.join(TARGET_DIR, "regional_court_registry_log_2021_2026.csv"), encoding="utf-8").read()
    chk("TARIFF_SCHEDULE_UPDATE" in reg_txt, "Registry log positive control failed")
    chk(not re.search(r"\b(increase|decrease|cut|hike|surge|drop|lower|higher|multiplier|percent|%)\b", reg_txt, re.I), "Registry log leaked tariff direction!")

    # ==========================================================================
    # 7. Golden Workbook Calc Recalculation + CSV Exact Parity + Zero Dashes
    # ==========================================================================
    chk(os.path.exists(GOLDEN_XLSX) and os.path.exists(GOLDEN_CSV), "Missing golden deliverables")
    with tempfile.TemporaryDirectory(prefix="calc_ag12_") as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, GOLDEN_XLSX],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        recalc = os.path.join(td, os.path.basename(GOLDEN_XLSX))
        wb_v = openpyxl.load_workbook(recalc, data_only=True)
        wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_formulas = 0
        for sname in wb_f.sheetnames:
            ws_f, ws_v = wb_f[sname], wb_v[sname]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = ws_v[cell.coordinate].value
                        chk(val is not None, f"Null formula {sname}!{cell.coordinate}")
                        if isinstance(val, str):
                            chk(not val.startswith("#"), f"Formula error {sname}!{cell.coordinate}={val}")
        chk(n_formulas >= 100, f"Too few live formulas: {n_formulas}")

        ws_rec = wb_v["Conversion_Recommendation"]
        chk(int(ws_rec["K6"].value) == 3, f"Workbook K6 count mismatch: {ws_rec['K6'].value}")
        wb_rows = {}
        for r_i in range(10, 16):
            rc = ws_rec.cell(r_i, 1).value
            wb_rows[rc] = {
                "s1": float(ws_rec.cell(r_i, 5).value),
                "s2": float(ws_rec.cell(r_i, 7).value),
                "s3": float(ws_rec.cell(r_i, 10).value),
                "sur": float(ws_rec.cell(r_i, 14).value),
                "call": str(ws_rec.cell(r_i, 17).value),
            }
            chk(abs(wb_rows[rc]["sur"] - fig["regions"][rc]["net_surplus_eur_m"]) < 0.002, f"Workbook surplus drift on {rc}")
            chk(wb_rows[rc]["call"] == fig["regions"][rc]["conversion_call"], f"Workbook call mismatch on {rc}")

    # CSV-to-Workbook & CSV-to-figures parity
    with open(GOLDEN_CSV, encoding="utf-8") as f:
        c_rows = list(csv.DictReader(f))
    chk(len(c_rows) == 6, f"CSV row count != 6: {len(c_rows)}")
    for row in c_rows:
        rc = row["region_code"]
        rec = fig["regions"][rc]
        chk(row["conversion_call"] == rec["conversion_call"] == wb_rows[rc]["call"], f"CSV call mismatch on {rc}")
        chk(abs(float(row["restructuring_lift_pp"]) - rec["s1_lift_pp"]) < 0.01, f"CSV S1 mismatch on {rc}")
        chk(abs(float(row["active_plan_yield_pct"]) - rec["s2_yield_pct"]) < 0.01, f"CSV S2 mismatch on {rc}")
        chk(abs(float(row["enforcement_cost_rate_pct"]) - rec["s3_cost_pct"]) < 0.01, f"CSV S3 mismatch on {rc}")
        chk(abs(float(row["net_conversion_surplus_eur_m"]) - rec["net_surplus_eur_m"]) < 0.002, f"CSV surplus mismatch on {rc}")

    # Zero em/en dashes across text docs
    for p in (SUB_PATH, PROMPT_PATH, DESIGN_PATH):
        txt = open(p, encoding="utf-8").read()
        chk("\u2014" not in txt and "\u2013" not in txt, f"Em/en dash found in {p}")

    # Sanity on effort.json
    chk(eff["rubric"] == "v6" and eff["core_prices"]["reflex"] == 10.0, "effort.json rubric sanity")

    print(
        f"CHECKS PASS: {n_assert} assertions passed (R1-R7 bar block, SF1-SF14, {res['cart_n']} Cartesian 0 flips, "
        f"3-extractor PDFs, distractor deletion, realism sweep, {n_formulas} Calc formulas, CSV parity)."
    )


if __name__ == "__main__":
    run_checks()
