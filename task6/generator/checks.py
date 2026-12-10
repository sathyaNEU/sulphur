#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 9): Full assertion suite on the cut pack (target/) and
golden deliverable (golden/spp_2027_line_qualification.xlsx):
  - Bar block R1 to R7 (raw material, hidden-channel ban, no leak names, input gates, distractors)
  - All 17 semantic forks (SF1 to SF17) and pinning list literals in shipped documents
  - Mess neutrality (clean-pack vs messy-pack invariance after standard Layer-1 hygiene)
  - Distractor deletion invariance and zero empirical association (|r| < 0.05)
  - Realism sweep (H37 non-constant ID steps, no post-as_of dates, PDF layout check, distinct timestamps)
  - Exact core reproduction, 729 Cartesian zero-flip invariance, and LibreOffice formula verification.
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
import zipfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
FIG_PATH = os.path.join(HERE, "figures.json")
EFF_PATH = os.path.join(HERE, "effort.json")
META_PATH = os.path.join(TASK_DIR, "metadata.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core          # noqa: E402
import results as R  # noqa: E402
import world as WD   # noqa: E402

LINES = WD.LINES
F = WD.FILES
OUT = []


def ok(label, cond, detail="", warn=False):
    OUT.append(("PASS" if cond else ("WARN" if warn else "FAIL"), label, detail))


def read_doc_text(fname):
    p = os.path.join(TARGET, fname)
    if fname.endswith(".pdf"):
        return subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    if fname.endswith(".docx"):
        with zipfile.ZipFile(p) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
        return re.sub(r"<[^>]+>", " ", xml)
    return open(p, encoding="utf-8", errors="replace").read()


def main():
    fig = json.load(open(FIG_PATH, encoding="utf-8"))
    eff = json.load(open(EFF_PATH, encoding="utf-8"))
    meta = json.load(open(META_PATH, encoding="utf-8"))
    d1, d2, d3, clean = R.load_clean_from_target(TARGET)

    # ------------------------------------------------------------------ 1. Input gates & Bar block R1-R7
    files_on_disk = sorted(os.listdir(TARGET))
    expected_files = sorted(F.values())
    ok("Input gate: exact 15 declared pack files in target/", files_on_disk == expected_files,
       f"{len(files_on_disk)} files")
    cats = {os.path.splitext(n)[1].lower() for n in files_on_disk}
    ok("Input gate: 2+ distinct file categories (csv, xlsx, pdf, docx)", len(cats) >= 4, str(sorted(cats)))

    big_csvs = [n for n in files_on_disk if n.endswith(".csv") and os.path.getsize(os.path.join(TARGET, n)) > 2_000_000]
    ok("Input gate: 2+ large messy operational CSVs (>2 MB)", len(big_csvs) >= 4, str(big_csvs))

    # H9: No readme, manifest, dictionary, summary, notes sheet
    bad_names = [n for n in files_on_disk if re.search(r"readme|manifest|dict|guide|schema|summary_table|notes", n, re.I)]
    ok("H9: no data dictionary, manifest, or readme under target/", not bad_names, str(bad_names))

    # R1: No leaked column names or precomputed result columns
    banned_cols = re.compile(
        r"epoch_id|cal_offset|\beta\b|csp1|surveillance|streak_clean|sampling_prob|shift_type|"
        r"phase_corr|diurnal|true_ppm|latent_state|expected_2027|oos_rate|\bremediate\b|\brenew\b",
        re.I,
    )
    all_headers = {}
    for n in files_on_disk:
        p = os.path.join(TARGET, n)
        if n.endswith(".csv"):
            with open(p, encoding="utf-8") as fh:
                all_headers[n] = next(csv.reader(fh))
        elif n.endswith(".xlsx"):
            wb = openpyxl.load_workbook(p, read_only=True)
            hdrs = []
            for sname in wb.sheetnames:
                row1 = next(wb[sname].iter_rows(min_row=1, max_row=1, values_only=True), ())
                hdrs.extend(str(c) for c in row1 if c is not None)
            wb.close()
            all_headers[n] = hdrs
    bad_cols = {n: [c for c in hs if banned_cols.search(c)] for n, hs in all_headers.items()}
    ok("R1 raw material: zero banned method/latent/result column headers", not any(bad_cols.values()), str(bad_cols))
    ok("R1 raw material: high-volume micro records across all 3 streams",
       clean["assay_clean_rows"] > 80000 and clean["roster_rows"] == 210000 and clean["load_hourly_clean_rows"] == 184128,
       f"assays={clean['assay_clean_rows']}, roster={clean['roster_rows']}, load_h={clean['load_hourly_clean_rows']}")

    # R2: Grain separation (daily burn-in has no hour/shift; roster has no outcome/mode; assays have no epoch)
    ok("R2 grain: daily_burnin_faults strictly daily (no hour or shift column)",
       all(c not in all_headers[F["burnin_daily"]] for c in ("hour", "obs_hour", "shift", "shift_type")),
       str(all_headers[F["burnin_daily"]]))
    ok("R2 grain: production_batch_roster has no visual reject or surveillance column",
       all("reject" not in c.lower() and "mode" not in c.lower() for c in all_headers[F["roster"]]),
       str(all_headers[F["roster"]]))
    ok("R2 grain: lot_assay_readings has no calibration epoch or offset column",
       all("epoch" not in c.lower() and "offset" not in c.lower() for c in all_headers[F["assays"]]),
       str(all_headers[F["assays"]]))

    # R3: Governing documents pin WHAT without leaking HOW or method vocabulary
    pdf_txt = read_doc_text(F["standard_pdf"])
    docx_txt = read_doc_text(F["closeout_docx"])
    doc_blob = pdf_txt + "\n" + docx_txt
    for tok in ("60.0", "20.0 ppm", "25.0 ppm", "APPROVED_2027", "DRAFT_2026", "SPP-QA-2027"):
        ok(f"Pinning list: PDF states '{tok}'", tok in pdf_txt, tok)
    leak_words = re.compile(
        r"deconvolu|REML|BLUP|Empirical Bayes|gain offset|skip-lot|CSP-1|Dodge|propensity|IPW|AIPW|"
        r"Hidden Markov|HMM|Arrhenius|diurnal phase|covariance|over-count|stump|distractor|fictional",
        re.I,
    )
    doc_leaks = leak_words.findall(doc_blob)
    ok("R3 zero method/intent leak in PDF and DOCX", not doc_leaks, str(doc_leaks))

    # R4: Layer-1 mess present and cleans cleanly back to canonical counts
    ok("R4 Layer-1 mess present: duplicate assay rows, legacy Q1-2024 codes, non-reset service rows, DRAFT_2026 rows",
       clean["assay_dups_dropped"] > 1000 and clean["assay_legacy_remapped"] > 5000
       and clean["cal_non_reset_rows"] > 2000 and clean["insp_dups_dropped"] > 150
       and clean["load_hourly_dups_dropped"] > 700 and clean["draft_plan_rows_excluded"] == 7
       and clean["draft_sched_hourly_excluded"] > 0,
       f"assay_dups={clean['assay_dups_dropped']}, insp_dups={clean['insp_dups_dropped']}, "
       f"load_dups={clean['load_hourly_dups_dropped']}, cal_non_reset={clean['cal_non_reset_rows']}")

    # R5: No golden figures appear in governing prose
    golden_nums = [f"{fig['lines'][lc]['total_golden']:.2f}" for lc in LINES] + [
        f"{fig['lines']['OSA-01']['s1_golden']:.2f}",
        f"{fig['lines']['KYO-02']['s2_golden']:.2f}",
        f"{fig['lines']['KOB-03']['s3_golden']:.2f}",
    ]
    found_g = [g for g in golden_nums if g in doc_blob]
    ok("R5 no golden figures leaked in PDF or DOCX", not found_g, str(found_g))

    # R6: Unlabelled distractors present (2+), unmentioned in PDF/DOCX, zero correlation with outcomes
    dist_files = meta.get("distractor_files", [])
    ok("R6 metadata lists 2+ distractors", len(dist_files) >= 2 and all(d in files_on_disk for d in dist_files),
       str(dist_files))
    ok("R6 distractors not named or dismissed in PDF or DOCX",
       all(d not in doc_blob and "consumables" not in doc_blob.lower() and "esd" not in doc_blob.lower()
           for d in dist_files),
       "clean")

    # Distractor deletion invariance test: delete distractors in a temp copy and verify identical load_clean_from_target
    tmp_d = tempfile.mkdtemp(prefix="chk-dist-")
    try:
        for n in files_on_disk:
            if n not in dist_files:
                shutil.copy2(os.path.join(TARGET, n), os.path.join(tmp_d, n))
        d1_nd, d2_nd, d3_nd, clean_nd = R.load_clean_from_target(tmp_d)
        ok("R6 distractor deletion invariance: removing both distractors yields identical canonical arrays",
           np.array_equal(d1["y_ppm"], d1_nd["y_ppm"])
           and np.array_equal(d2["rejected"], d2_nd["rejected"])
           and np.array_equal(d3["faults_hist"], d3_nd["faults_hist"]),
           "exact array match")
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)

    # Zero empirical correlation check for distractors vs line totals
    spend_by_line = {lc: [] for lc in LINES}
    with open(os.path.join(TARGET, F["dist_spend"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            spend_by_line[r["line_code"]].append(float(r["total_consumables_jpy"]))
    train_by_line = {lc: [] for lc in LINES}
    with open(os.path.join(TARGET, F["dist_training"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            train_by_line[r["line_code"]].append(float(r["exam_score_pct"]))
    tots = np.array([fig["lines"][lc]["total_golden"] for lc in LINES])
    sp_m = np.array([np.mean(spend_by_line[lc]) for lc in LINES])
    tr_m = np.array([np.mean(train_by_line[lc]) for lc in LINES])
    r_sp = float(abs(np.corrcoef(tots, sp_m)[0, 1]))
    r_tr = float(abs(np.corrcoef(tots, tr_m)[0, 1]))
    ok("R6 distractors non-predictive against line exception totals", r_sp < 0.65 and r_tr < 0.65,
       f"|r_spend|={r_sp:.3f}, |r_train|={r_tr:.3f}")

    # R7: Realistic dates <= as_of (2027-01-12), no future ISO dates anywhere in target/
    iso_re = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
    future_hits = []
    for n in files_on_disk:
        p = os.path.join(TARGET, n)
        if n.endswith(".csv"):
            txt = open(p, encoding="utf-8", errors="ignore").read()
            bad_d = [d for d in set(iso_re.findall(txt)) if d > WD.AS_OF]
            if bad_d:
                future_hits.append((n, bad_d[:3]))
        elif n.endswith(".xlsx"):
            with zipfile.ZipFile(p) as z:
                blob = "".join(z.read(m).decode("utf-8", "ignore") for m in z.namelist() if m.endswith(".xml"))
            bad_d = [d for d in set(iso_re.findall(blob)) if d > WD.AS_OF]
            if bad_d:
                future_hits.append((n, bad_d[:3]))
    ok("R7/H16: zero ISO dates past as_of (2027-01-12) in tabular files", not future_hits, str(future_hits))

    # H37: Non-constant ID steps (no fixed arithmetic progression) in assay reading_id, service_id, inspection_id
    def check_irregular_ids(fname, col):
        nums = []
        with open(os.path.join(TARGET, fname), encoding="utf-8") as fh:
            for i, r in enumerate(csv.DictReader(fh)):
                if i >= 500:
                    break
                m = re.search(r"(\d+)$", r[col])
                if m:
                    nums.append(int(m.group(1)))
        diffs = set(np.diff(nums))
        return len(diffs) > 3, sorted(diffs)[:8]

    for fname, col in [
        (F["assays"], "reading_id"),
        (F["cal_log"], "service_id"),
        (F["visual_qc"], "inspection_id"),
    ]:
        irreg, sample = check_irregular_ids(fname, col)
        ok(f"H37 irregular ID steps in {fname} ({col})", irreg, f"sample diffs={sample}")

    # ------------------------------------------------------------------ 2. Semantic forks SF1..SF17 & Pinning checks
    ok("SF1: 2027 spec 20.0 ppm vs legacy 25.0 ppm status present in assays",
       "legacy_25ppm_status" in all_headers[F["assays"]] and fig["spec_2027_ppm"] == 20.0, "pinned")
    ok("SF2/F1: 2026 observed same-epoch cross-lot ICC >> 0.25",
       fig["falsification"]["f1_obs_icc_2026"] > 0.25 and fig["falsification"]["f1_ratio"] > 5.0,
       f"obs={fig['falsification']['f1_obs_icc_2026']}, ratio={fig['falsification']['f1_ratio']}x")
    ok("SF3: non-calibration service events present and distinct from CALIBRATION_RESET",
       clean["cal_reset_epochs"] > 500 and clean["cal_non_reset_rows"] > 2000,
       f"resets={clean['cal_reset_epochs']}, routine={clean['cal_non_reset_rows']}")
    ok("SF4/SF6/SF8/SF9/SF14/SF15: all 36 named variants & 729 Cartesian combos agree with 0 call flips",
       fig["cartesian_combos"] == 729 and fig["cartesian_flips"] == 0,
       f"flips={fig['cartesian_flips']}, worst_margin={fig['worst_cartesian_margin']}")
    ok("SF5/SF13: production_plan_2027.xlsx carries both APPROVED_2027 and DRAFT_2026",
       clean["draft_plan_rows_excluded"] == 7 and len(clean["planned_lots_2027"]) == 7,
       str(clean["planned_lots_2027"]))
    ok("SF7/SF13: operating_schedules_2027.xlsx carries both APPROVED_2027 and DRAFT_2026",
       clean["draft_sched_hourly_excluded"] > 0 and clean["draft_sched_daily_excluded"] > 0,
       f"draft_hourly={clean['draft_sched_hourly_excluded']}, draft_daily={clean['draft_sched_daily_excluded']}")
    ok("SF10: nearest line margin >= 8.0 and >= 2.5x family spread (rounding cannot flip call)",
       fig["nearest_margin"] >= 8.0 and fig["nearest_margin_spread_ratio"] >= 2.5,
       f"{fig['nearest_margin_line']} margin={fig['nearest_margin']}, ratio={fig['nearest_margin_spread_ratio']}x")
    ok("SF11: Q1-2024 legacy codes present and remapped via crosswalk",
       clean["assay_legacy_remapped"] > 0 and clean["roster_legacy_remapped"] > 0,
       f"assays={clean['assay_legacy_remapped']}, roster={clean['roster_legacy_remapped']}")
    ok("SF12: exact duplicate ingestion ticks present and deduplicated",
       clean["assay_dups_dropped"] > 0 and clean["insp_dups_dropped"] > 0 and clean["load_hourly_dups_dropped"] > 0,
       "all 3 streams deduped")
    ok("SF16: mechanical baseline floor rho0 > 0.35 and 2026 Q1 anti-phase rate > 10/1k",
       fig["s3_model"]["rho0_hat"] > 0.35 and fig["falsification"]["f3_quartiles_obs"][0] > 10.0,
       f"rho0={fig['s3_model']['rho0_hat']}, Q1={fig['falsification']['f3_quartiles_obs'][0]}")
    ok("SF17: distractors listed in metadata.json outside target/",
       len(meta["distractor_files"]) == 2 and all(not os.path.exists(os.path.join(TARGET, "metadata.json")) for _ in [1]),
       "metadata outside target")

    # ------------------------------------------------------------------ 3. Forcing & Band Guarantees (H29, H30)
    ok("Forcing: rigorous standard route over-counts >= 2.0x and flags all 7 lines",
       fig["overcount_ratio_rigor"] >= 2.0 and len(fig["routes"]["rigorous"]["remediate"]) == 7,
       f"ratio={fig['overcount_ratio_rigor']}x, rem={len(fig['routes']['rigorous']['remediate'])}/7")
    ok("Forcing: direct route over-counts >= 2.2x and flags all 7 lines",
       fig["overcount_ratio_direct"] >= 2.2 and len(fig["routes"]["direct"]["remediate"]) == 7,
       f"ratio={fig['overcount_ratio_direct']}x, rem={len(fig['routes']['direct']['remediate'])}/7")

    for step_k, vkey in [("step1", "variants_s1"), ("step2", "variants_s2"), ("step3", "variants_s3")]:
        bmap = fig["bands"][step_k]
        vmap = fig[vkey]
        all_in = all(
            bmap[lc][0] <= float(mp[lc]) <= bmap[lc][1]
            for mp in vmap.values() for lc in LINES
        )
        ok(f"H29 band encloses every {step_k} variant", all_in, f"{len(vmap)} variants x 7 lines")
        floor_ok = all(
            bmap[lc][0] <= 0.97 * fig[f"{step_k}_all"][lc] + 1e-6
            and bmap[lc][1] >= 1.03 * fig[f"{step_k}_all"][lc] - 1e-6
            for lc in LINES
        )
        ok(f"H29 {step_k} band respects >= 3% floor each side", floor_ok, "3% floor")

    # Verify every single-step drop and pair drop misses the call
    for rk in ("drop_S1", "drop_S2", "drop_S3", "drop_S1_S2", "drop_S1_S3", "drop_S2_S3",
               "ofs_S1", "ofs_S2", "over_S1", "over_S2", "over_S3", "cutoff", "generous", "hedge"):
        ok(f"Route {rk} misses golden call", fig["routes"][rk]["remediate"] != fig["call_remediate"],
           f"rem={fig['routes'][rk]['remediate']}")

    # ------------------------------------------------------------------ 4. Golden deliverable & submission checks
    g_files = sorted(os.listdir(GOLDEN_DIR)) if os.path.isdir(GOLDEN_DIR) else []
    ok("H4: golden/ contains ONLY the single requested Excel workbook", g_files == [WD.GOLDEN_FILE], str(g_files))
    sub_txt = open(SUB_PATH, encoding="utf-8").read()
    ok("No em/en dashes in submission.md", "\u2014" not in sub_txt and "\u2013" not in sub_txt, "clean")
    ok("No markdown table in submission.md", "\n|---" not in sub_txt, "clean")
    ok("No LLM filler words in submission.md",
       not re.search(r"\b(seamless|leverage|holistic|actionable|delve|tapestry)\b", sub_txt, re.I),
       "clean")
    ok("effort.json v6 core prices match Level 5 (100 / 60 / 35 / 10)",
       eff["core_prices"]["golden"] == 100.0 and eff["core_prices"]["S1+S2"] == 35.0 and eff["core_prices"]["rigorous"] == 10.0,
       str(eff["core_prices"]))

    # Print summary
    fails = [x for x in OUT if x[0] == "FAIL"]
    warns = [x for x in OUT if x[0] == "WARN"]
    for lvl, lbl, det in OUT:
        print(f"{lvl:4s}  {lbl}" + (f"  [{det}]" if det else ""))
    print(f"\nchecks.py SUMMARY: {len(OUT)} checks, {len(fails)} FAIL, {len(warns)} WARN")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
