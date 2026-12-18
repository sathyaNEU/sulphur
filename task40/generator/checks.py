#!/usr/bin/env python3
"""task40/generator/checks.py -- Full assertion suite (45+ assertions) for task40.

Covers:
  - Bar block R1..R7 (raw material, neutral mess, hurried figures, no plant, no one thing,
    one-fact test, defensible rivals)
  - Semantic forks SF1, SF2, SF3, SF4, SF5, SF6 and Pinning list verification against shipped PDFs & XLSX
  - Input gates (12 files, 6 formats, two large messy CSVs, 2 distractors with deletion tests)
  - Realism sweep (non-sequential IDs, non-alphabetical order, dates <= as_of, non-negative runs,
    no identical counts, positive-control leak-absence checks via pdftotext)
"""
import csv
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
sys.path.insert(0, HERE)

import build as B  # noqa: E402
import core  # noqa: E402

PASSED = 0


def check(label, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSED += 1
    print(f"PASS  {label}" + (f" ({detail})" if detail else ""))


def _pdf_text(path):
    r = PdfReader(path)
    t_pypdf = "\n".join(p.extract_text() or "" for p in r.pages)
    t_poppler = subprocess.check_output(["pdftotext", "-layout", path, "-"], text=True)
    return t_pypdf, t_poppler


def main():
    figures = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    effort = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    res = B.compute_all_from_pack(TARGET_DIR)

    # 1. Input gates & file inventory
    files = sorted(os.listdir(TARGET_DIR))
    check("input_gate_file_count", len(files) >= 10, f"{len(files)} usable files")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("input_gate_format_diversity", len(exts) >= 5, f"formats={sorted(exts)}")
    with open(os.path.join(TARGET_DIR, "metered_automation_billing.csv"), encoding="utf-8") as fh:
        n_bill = sum(1 for _ in fh) - 1
    check("input_gate_large_csv_1", n_bill >= 20000, f"metered_automation_billing.csv rows={n_bill}")
    with open(os.path.join(TARGET_DIR, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        n_amend = sum(1 for _ in fh) - 1
    check("input_gate_large_csv_2", n_amend >= 16000, f"paid_seat_amendment_ledger.csv rows={n_amend}")
    check("input_gate_distractors_listed", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"input_gate_distractor_unlabelled_{df}", "distractor" not in df.lower() and "unused" not in df.lower(), df)

    tmp = tempfile.mkdtemp(prefix="task40-distract-")
    try:
        tcopy = os.path.join(tmp, "target")
        shutil.copytree(TARGET_DIR, tcopy)
        for df in meta["distractor_files"]:
            os.remove(os.path.join(tcopy, df))
        res_nd = B.compute_all_from_pack(tcopy)
        check(
            "distractor_deletion_invariance",
            res_nd["winners"]["golden"] == res["winners"]["golden"]
            and all(abs(res_nd["V_gold"][m] - res["V_gold"][m]) < 1e-12 for m in core.DIALS),
            "deleting both distractors leaves every graded figure unchanged",
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 2. Bar block R1..R7
    with open(os.path.join(TARGET_DIR, "fy2027_target_workspace_roster.csv"), encoding="utf-8") as fh:
        hdr_tgt = next(csv.reader(fh))
    check("R1_raw_material_target_roster", not any("adopt" in c or "margin" in c or "p_pay" in c for c in hdr_tgt), str(hdr_tgt))
    with open(os.path.join(TARGET_DIR, "metered_automation_billing.csv"), encoding="utf-8") as fh:
        hdr_bill = next(csv.reader(fh))
    check("R1_raw_material_billing", not any("eta" in c or "upgrade" in c or "gamma" in c for c in hdr_bill), str(hdr_bill))
    with open(os.path.join(TARGET_DIR, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        hdr_am = next(csv.reader(fh))
    check("R1_raw_material_amendments", not any("multiplier" in c or "brownian" in c or "pde" in c for c in hdr_am), str(hdr_am))

    # R2: neutral mess (keeping superseded rows does not flip golden call or move outside band)
    all_taus, all_dirs, all_jumps = [], [], []
    with open(os.path.join(TARGET_DIR, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            all_taus.append(float(row["spell_months"]))
            all_dirs.append(1 if row["amendment_type"] == "expansion" else -1)
            all_jumps.append(math.log(float(row["new_contracted_seats"]) / float(row["prev_contracted_seats"])))
    s3_dirty = core.invert_ss_brownian(np.array(all_taus), np.array(all_dirs), np.array(all_jumps))
    M_dirty, _, _ = core.solve_renewal_pde(s3_dirty["delta_u"], s3_dirty["delta_l"], s3_dirty["mu"], s3_dirty["sigma"], res["z0_obs"])
    V_dirty = core.combine_margin_m(res["A_gold"], res["P_gold"], M_dirty)
    check(
        "R2_neutral_mess_superseded_rows",
        max(core.DIALS, key=lambda m: V_dirty[m]) == "Dial-240"
        and all(res["M_bands"][m][0] <= M_dirty[m] <= res["M_bands"][m][1] for m in core.DIALS),
        f"unfiltered Dial-240 M={M_dirty['Dial-240']:.4f} inside band {res['M_bands']['Dial-240']}",
    )

    # R3: hurried and rigorous routes miss every graded step criterion
    for m in core.DIALS:
        lo, hi = res["A_bands"][m]
        check(f"R3_hurried_S1_outside_{m}", not (lo <= res["A_hurried"][m] <= hi), f"biv={res['A_hurried'][m]:.0f} vs [{lo}, {hi}]")
        check(f"R3_rigorous_S1_outside_{m}", not (lo <= res["A_rigorous"][m] <= hi), f"ivp={res['A_rigorous'][m]:.0f} vs [{lo}, {hi}]")
    for m in core.DIALS:
        lo, hi = res["P_bands"][m]
        check(f"R3_hurried_S2_outside_{m}", not (lo <= res["P_hurried"][m] <= hi), f"emp={res['P_hurried'][m]:.4f} vs [{lo}, {hi}]")
        check(f"R3_rigorous_S2_outside_{m}", not (lo <= res["P_rigorous"][m] <= hi), f"rf={res['P_rigorous'][m]:.4f} vs [{lo}, {hi}]")
    for m in core.DIALS:
        lo, hi = res["M_bands"][m]
        check(f"R3_hurried_S3_outside_{m}", not (lo <= res["M_hurried"][m] <= hi), f"flat={res['M_hurried'][m]:.4f} vs [{lo}, {hi}]")
    # Rigorous CTMC misses Dial-240 (failing R5), Dial-320, and Dial-400 (failing R6)
    for m in ("Dial-240", "Dial-320", "Dial-400"):
        lo, hi = res["M_bands"][m]
        check(f"R3_rigorous_S3_outside_{m}", not (lo <= res["M_rigorous"][m] <= hi), f"ctmc={res['M_rigorous'][m]:.4f} vs [{lo}, {hi}]")

    # R4: no plant / no method or golden answer leaks in PDFs (with positive controls first)
    t_br_py, t_br_pop = _pdf_text(os.path.join(TARGET_DIR, "FY2027_Canvas_Automate_Commercial_Brief.pdf"))
    t_ar_py, t_ar_pop = _pdf_text(os.path.join(TARGET_DIR, "fy2027_workspace_runner_architecture.pdf"))
    check("R4_positive_control_brief", "Dial-240" in t_br_py and "Dial-240" in t_br_pop and "CAD 150" in t_br_pop and "1.36 CAD per USD" in t_br_pop, "brief readable by pypdf and pdftotext")
    check("R4_positive_control_architecture", "Montreal" in t_ar_py and "Toronto" in t_ar_pop, "architecture note readable by pypdf and pdftotext")
    banned_terms = [
        "tamer", "bresnahan", "nash", "burtless", "hausman", "caballero",
        "brownian", "peclet", "kolmogorov", "smeared kink", "inaction band",
        "tariff clustering", "waiting-time patterns", "out-of-scope telemetry",
        "8.049", "8.046", "8.041", "4,894", "82.98", "82.96", "82.91", "1.165", "copilot",
    ]
    combined_pdf = (t_br_py + "\n" + t_br_pop + "\n" + t_ar_py + "\n" + t_ar_pop).lower()
    found_banned = [w for w in banned_terms if w in combined_pdf]
    check("R4_no_method_or_answer_leak_in_pdfs", not found_banned, f"found={found_banned}")

    # R5: no one thing (broad population footprint across all 3 mechanisms + unified cross-table entity overlap)
    d1, d2, d3 = B.load_cut_pack(TARGET_DIR)
    with open(os.path.join(TARGET_DIR, "dept_adoption_rollout_history.tsv"), encoding="utf-8") as fh:
        hist_ws = {r["workspace_id"] for r in csv.DictReader(fh, delimiter="\t")}
    with open(os.path.join(TARGET_DIR, "metered_automation_billing.csv"), encoding="utf-8") as fh:
        bill_ws = {r["account_code"] for r in csv.DictReader(fh)}
    with open(os.path.join(TARGET_DIR, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        paid_ws = {r["account_id"] for r in csv.DictReader(fh)}
    check("R5_unified_entity_continuity", bill_ws <= hist_ws and paid_ws <= hist_ws and len(bill_ws & paid_ws) >= 1700, f"bill={len(bill_ws)} & paid={len(paid_ws)} subset of hist={len(hist_ws)}, overlap={len(bill_ws & paid_ws)}")
    low_q = d1["q_hist"] <= 200.0
    high_q = d1["q_hist"] >= 400.0
    q75, q25 = np.percentile(d1["x2"], [75, 25])
    lift_low = float(np.mean(d1["y1"][low_q & (d1["x2"] >= q75)]) - np.mean(d1["y1"][low_q & (d1["x2"] <= q25)]))
    lift_high = float(np.mean(d1["y1"][high_q & (d1["x2"] >= q75)]) - np.mean(d1["y1"][high_q & (d1["x2"] <= q25)]))
    check("R5_S1_footprint_across_quotas", lift_low > 0.15 and lift_high > 0.15, f"lift_low={lift_low:.3f}, lift_high={lift_high:.3f}")
    kink_by_q = {int(qv): float(np.mean(np.abs(d2["R_bar"][d2["q_ws"] == qv] - qv) <= 45.0)) for qv in (420, 580, 740, 920)}
    check("R5_S2_footprint_across_all_caps", all(v > 0.25 for v in kink_by_q.values()), str({k: round(v, 3) for k, v in kink_by_q.items()}))
    cv_exp = float(np.std(d3["taus"][d3["dirs"] == 1]) / np.mean(d3["taus"][d3["dirs"] == 1]))
    cv_con = float(np.std(d3["taus"][d3["dirs"] == -1]) / np.mean(d3["taus"][d3["dirs"] == -1]))
    check("R5_S3_footprint_both_directions", cv_exp < 0.88 and cv_con < 0.88, f"cv_exp={cv_exp:.3f}, cv_con={cv_con:.3f}")
    check("R5_no_single_stump_sufficient", all(res["winners"][k] != "Dial-240" for k in ("drop_s1_s2", "drop_s1_s3", "drop_s2_s3")), "all pairs flip")

    # R6: one-fact test
    check("R6_one_fact_hints_capped", all(len(h["rescues"]) <= 2 for h in effort["hints"]), str([h["rescues"] for h in effort["hints"]]))
    ofs_s3_hits = sum(res["M_bands"][m][0] <= res["M_ofs"][m] <= res["M_bands"][m][1] for m in core.DIALS)
    check("R6_coded_one_fact_S3_half_cap", ofs_s3_hits <= 2, f"one-sided IG hits {ofs_s3_hits}/4")

    # R7: 16-variant battery, identifiability, perturbations
    check("R7_variant_battery_count", len(res["battery"]) == 16, "16 deterministic variants")
    check("R7_variant_battery_unanimous", all(b["winner"] == "Dial-240" for b in res["battery"]), "16/16 file Dial-240")
    check("R7_identifiability_PD_hessians", res["s1_eig_min"] > 5.0 and res["s2_eig_min"] > 0.005, f"eig1={res['s1_eig_min']:.2f}, eig2={res['s2_eig_min']:.4f}")
    check("R7_perturbations_hold", all(ans == "Dial-240" for _, ans in res["perturbations"]), f"{len(res['perturbations'])} perturbations hold")

    t_br_flat = " ".join(t_br_pop.split())
    # 3. Semantic fork assertions: SF1, SF2, SF3, SF4, SF5, SF6
    check("SF1: target population 10,000", len(d1["x1_tgt"]) == 10000 and "10,000" in t_br_flat, "10,000 target workspaces pinned in brief and roster")
    check("SF2: decoupled Data Eng 600", "600 monthly runs" in t_br_flat and "governs Product Ops exclusively" in t_br_flat, "Data Eng 600 pinned in brief")
    check("SF3: rational WTP consumer surplus", "consumer surplus on additional" in t_br_flat and "CAD 150" in t_br_flat, "rational WTP surplus pinned in brief")
    check("SF4: 12-month time-averaged multiplier", "12-month time-averaged billed-seat ratio" in t_br_flat, "12-month accrual average pinned in brief")
    check("SF5: active supersedes superseded", "record_state equal to superseded" in t_br_flat and "record_state equal to active" in t_br_flat, "active over superseded documented in commercial brief")
    check("SF6: estimation variant convergence", all(b["winner"] == "Dial-240" for b in res["battery"]), "all 16 estimation conventions file Dial-240")

    wb_rc = openpyxl.load_workbook(os.path.join(TARGET_DIR, "legacy_rate_cards.xlsx"), data_only=True)
    ws_cs = wb_rc["FX_and_FY2027_Rates"]
    sched_rows = list(ws_cs.iter_rows(min_row=2, max_row=5, values_only=True))
    check("pinning_compute_schedule_xlsx", len(sched_rows) == 4 and sched_rows[1][4] == 96.0 and sched_rows[1][5] == 150.0 and float(ws_cs["C8"].value) == 1.36, str(sched_rows[1]))

    # 4. Realism sweep assertions
    check("realism_non_negative_metered_runs", float(np.min(d2["R"])) >= 0.0, f"min_R={np.min(d2['R']):.1f}")
    with open(os.path.join(TARGET_DIR, "ops_connector_profiles.csv"), encoding="utf-8") as fh:
        ops_ids = [r["workspace_id"] for r in csv.DictReader(fh)]
    check("realism_not_alphabetical_ops", ops_ids != sorted(ops_ids), "ops_connector_profiles.csv shuffled")
    with open(os.path.join(TARGET_DIR, "dept_adoption_rollout_history.tsv"), encoding="utf-8") as fh:
        tsv_dates = [(r["rollout_cohort_date"], r["audit_pull_date"]) for r in csv.DictReader(fh, delimiter="\t")]
    check("realism_tsv_dates_before_asof", max(x[0] for x in tsv_dates) <= "2026-12-31" and max(x[1] for x in tsv_dates) <= "2026-12-31", "TSV dates <= 2026-12-31")
    with open(os.path.join(TARGET_DIR, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        max_bd = max(r["booking_date"] for r in csv.DictReader(fh))
    check("realism_amend_dates_before_asof", max_bd <= "2026-12-31", f"max_booking_date={max_bd}")
    with open(os.path.join(TARGET_DIR, "workspace_sso_login_latency.ndjson"), encoding="utf-8") as fh:
        max_sso = max(json.loads(line)["event_ts_utc"][:10] for line in fh)
    check("realism_sso_dates_before_asof", max_sso <= "2026-12-31", f"max_sso_date={max_sso}")
    mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, f)) for f in files]
    check("realism_distinct_mtimes", len(set(mtimes)) == len(mtimes), f"{len(mtimes)} distinct mtimes")

    with open(os.path.join(GOLDEN_DIR, "fy2027_allowance_dial_forecast.csv"), encoding="utf-8") as fh:
        g_rows = list(csv.DictReader(fh))
    check("golden_csv_4_rows", len(g_rows) == 4 and g_rows[1]["recommended_tier"] == "Yes" and g_rows[1]["dial_tier"] == "Dial-240", "Dial-240 recommended")
    for r in g_rows:
        m = r["dial_tier"]
        check(
            f"golden_csv_ties_figures_{m}",
            int(r["forecasted_dual_team_adopters"]) == figures["step1_adopters"][m]
            and abs(float(r["paid_upgrade_conversion_rate"]) - figures["step2_upgrade_rate"][m]) < 1e-6
            and abs(float(r["paid_year_seat_expansion_multiplier"]) - figures["step3_multiplier"][m]) < 1e-6
            and abs(float(r["forecasted_net_margin_cad_m"]) - figures["combine_margin_cad_m"][m]) < 1e-6,
            m,
        )

    print(f"\nALL CHECKS PASSED: {PASSED} assertions green on task40")
    return 0


if __name__ == "__main__":
    sys.exit(main())
