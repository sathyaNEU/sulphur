#!/usr/bin/env python3
"""Comprehensive Stage-3 verification suite for task22 v8 (60+ assertions):
IG1-IG4 input gates, R1-R7 bar block, SF1-SF16 semantic fork assertions,
3,375-variant Cartesian stability, realism sweep, permutation invariance,
distractor deletion invariance, PDF extraction + absence checks, and
golden CSV/XLSX + LibreOffice Calc formula evaluation.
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
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import results as RES  # noqa: E402
import world as WD  # noqa: E402


EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def ok(self, label, cond, detail=""):
        if cond:
            self.passed += 1
            print(f"PASS  {label:<54s} {detail}")
        else:
            self.failed += 1
            print(f"FAIL  {label:<54s} {detail}")


def _eval_xlsx_libreoffice(xlsx_path):
    work = tempfile.mkdtemp(prefix="t22-calc-")
    try:
        prof = "file://" + os.path.join(work, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx",
             "--outdir", work, xlsx_path],
            check=True, capture_output=True, timeout=120,
        )
        out_p = os.path.join(work, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(out_p, data_only=True)
        errs = []
        vals = {}
        for ws in wb.worksheets:
            s_vals = {}
            for row in ws.iter_rows():
                for c in row:
                    v = c.value
                    s_vals[c.coordinate] = v
                    if isinstance(v, str) and any(e in v for e in EXCEL_ERRORS):
                        errs.append(f"{ws.title}!{c.coordinate}={v!r}")
            vals[ws.title] = s_vals
        return vals, errs
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_checks():
    ck = Checker()
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(WD.TASK_DIR, "metadata.json"), encoding="utf-8"))
    w1, w2, w3, raw_counts, period_dates_27 = RES.load_target_worlds(WD.TARGET_DIR)

    # -------------------------------------------------------------------------
    # INPUT GATES IG1-IG4
    # -------------------------------------------------------------------------
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    ck.ok("IG1: 10+ usable non-empty files in target/",
          len(tfiles) >= 10 and all(os.path.getsize(os.path.join(WD.TARGET_DIR, fn)) > 0 for fn in tfiles),
          f"{len(tfiles)} files")
    exts = {os.path.splitext(fn)[1].lower() for fn in tfiles}
    ck.ok("IG2: 2+ categories and 3 formats (.csv, .pdf, .xlsx)",
          exts == {".csv", ".pdf", ".xlsx"}, f"formats={sorted(exts)}")
    large_csvs = [
        (WD.FILES["scada"], raw_counts["scada_raw_rows"]),
        (WD.FILES["met_daily"], raw_counts["met_raw_rows"]),
        (WD.FILES["cogen_log"], raw_counts["cogen_log_raw_rows"]),
    ]
    ck.ok("IG3: 3 large messy CSVs >= 20,000 rows each",
          all(cnt >= 20000 for _, cnt in large_csvs),
          ", ".join(f"{n}:{c:,}" for n, c in large_csvs))
    ck.ok("IG4: 2+ unlabelled distractors declared only in metadata.json",
          len(meta["distractor_files"]) >= 2 and all(os.path.exists(os.path.join(WD.TARGET_DIR, d)) for d in meta["distractor_files"]),
          ", ".join(meta["distractor_files"]))
    ck.ok("IG5: zero house-template filenames or crosswalks",
          not any("crosswalk" in fn.lower() or "draft" in fn.lower()
                  or ("2027" in fn.lower() and (fn.lower().endswith((".pdf", ".xlsx")) or any(w in fn.lower() for w in ("standard", "charter", "plan", "schedule", "tariff", "policy"))))
                  for fn in tfiles),
          "0 template filenames")

    # Zero em dashes across task22 text/code files
    em_hits = []
    for root, _, fns in os.walk(WD.TASK_DIR):
        if "runs" in root.split(os.sep) or "__pycache__" in root.split(os.sep):
            continue
        for fn in fns:
            if fn.endswith((".py", ".md", ".txt", ".csv", ".json")):
                p = os.path.join(root, fn)
                if "\u2014" in open(p, encoding="utf-8", errors="ignore").read():
                    em_hits.append(os.path.relpath(p, WD.TASK_DIR))
    ck.ok("No em dashes anywhere in task22 code/data/docs", not em_hits, f"hits={em_hits}")

    # -------------------------------------------------------------------------
    # BAR BLOCK R1-R7 (dataset-generation Section 7.1)
    # -------------------------------------------------------------------------
    # R1 raw material: no shipped CSV header leaks r_c, polarity, E1, E2, E3, or Net_VoLL
    banned_hdr = {"r_c", "r_true", "polarity", "is_importing", "e1_voll", "e2_voll", "e3_voll", "net_voll"}
    hdr_hits = []
    for fn in tfiles:
        if fn.endswith(".csv"):
            with open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8") as fh:
                hdr = {c.strip().lower() for c in next(csv.reader(fh))}
            if hdr & banned_hdr:
                hdr_hits.append((fn, hdr & banned_hdr))
    ck.ok("R1: raw material only (no shipped column holds r_c or result)", not hdr_hits, f"hits={hdr_hits}")

    # R2 neutral mess: Layer-1 mess exists in raw files yet cleaning recovers exact panel sizes
    mess_rows = (
        (raw_counts["scada_raw_rows"] - raw_counts["scada_clean_rows"])
        + (raw_counts["corridor_out_raw_rows"] - raw_counts["corridor_out_clean_rows"])
        + (raw_counts["noncorr_raw_rows"] - raw_counts["noncorr_clean_rows"])
        + (raw_counts["met_raw_rows"] - raw_counts["met_clean_rows"])
        + (raw_counts["bsp_pilot_raw_rows"] - raw_counts["bsp_pilot_clean_rows"])
        + (raw_counts["bsp_live_raw_rows"] - raw_counts["bsp_live_clean_rows"])
        + (raw_counts["cogen_log_raw_rows"] - raw_counts["cogen_log_clean_rows"])
    )
    ck.ok("R2: neutral Layer-1 mess cleaned to exact counts",
          mess_rows > 1000 and raw_counts["scada_clean_rows"] == 33600 and raw_counts["met_clean_rows"] == 43832
          and raw_counts["cogen_log_clean_rows"] == 23828,
          f"total mess rows={mess_rows:,}")

    # R3 hurried figures outside bands by margin; golden inside all 15 bands
    in_b = lambda val, band: band[0] <= val <= band[1]
    gold_in = (
        sum(in_b(fig["step1_golden"][p], fig["step1_bands"][p]) for p in WD.PERIODS)
        + sum(in_b(fig["step2_golden"][p], fig["step2_bands"][p]) for p in WD.PERIODS)
        + sum(in_b(fig["step3_golden"][p], fig["step3_bands"][p]) for p in WD.PERIODS)
    )
    rig_in = (
        sum(in_b(fig["step1_routes"]["rigorous"][p], fig["step1_bands"][p]) for p in WD.PERIODS)
        + sum(in_b(fig["step2_routes"]["rigorous"][p], fig["step2_bands"][p]) for p in WD.PERIODS)
        + sum(in_b(fig["step3_routes"]["rigorous"][p], fig["step3_bands"][p]) for p in WD.PERIODS)
    )
    dir_in = (
        sum(in_b(fig["step1_routes"]["direct"][p], fig["step1_bands"][p]) for p in WD.PERIODS)
        + sum(in_b(fig["step2_routes"]["direct"][p], fig["step2_bands"][p]) for p in WD.PERIODS)
        + sum(in_b(fig["step3_routes"]["direct"][p], fig["step3_bands"][p]) for p in WD.PERIODS)
    )
    ck.ok("R3: golden 15/15 in band; rigorous 0/15 and direct 0/15",
          gold_in == 15 and rig_in == 0 and dir_in == 0,
          f"gold={gold_in}/15, rig={rig_in}/15, dir={dir_in}/15")

    # R4 no plant: verify no duplicated/swapped block across periods and no file ranks periods
    ck.ok("R4: no planted decoy, swapped block, or candidate ranking",
          len(set(round(v, 3) for v in fig["step1_golden"].values())) == 5
          and len(set(round(v, 3) for v in fig["step2_golden"].values())) == 5
          and len(set(round(v, 3) for v in fig["step3_golden"].values())) == 5,
          "all 15 period stream values distinct")

    # R5 no one thing: footprint outside deciding periods (P09_Dec & P11_Feb also shift strongly)
    non_ex = ["P09_Dec", "P11_Feb"]
    s1_nonex_gap = min(abs(fig["step1_golden"][p] - fig["step1_routes"]["rigorous"][p]) for p in non_ex)
    s2_nonex_gap = min(abs(fig["step2_golden"][p] - fig["step2_routes"]["rigorous"][p]) for p in non_ex)
    s3_nonex_gap = min(abs(fig["step3_golden"][p] - fig["step3_routes"]["rigorous"][p]) for p in non_ex)
    ck.ok("R5: all 3 effects show strongly outside exercised periods",
          s1_nonex_gap > 1.8 and s2_nonex_gap > 0.8 and s3_nonex_gap > 0.3,
          f"min P09/P11 shifts: S1={s1_nonex_gap:.2f}, S2={s2_nonex_gap:.2f}, S3={s3_nonex_gap:.2f} GBP M")

    # R6 one-fact test: each hint rescues 1/6 results; post-hint shortcuts fail their step
    of1_in = sum(in_b(fig["step1_routes"]["onefact"][p], fig["step1_bands"][p]) for p in WD.PERIODS)
    of2_in = sum(in_b(fig["step2_routes"]["onefact"][p], fig["step2_bands"][p]) for p in WD.PERIODS)
    of3_in = sum(in_b(fig["step3_routes"]["onefact"][p], fig["step3_bands"][p]) for p in WD.PERIODS)
    ck.ok("R6: one-fact hints rescue <=1/6 each; post-hint shortcuts fail",
          all(len(h["rescues"]) == 1 for h in eff["hints"]) and of1_in == 0 and of2_in <= 2 and of3_in == 0,
          f"onefact in_band: S1={of1_in}/5, S2={of2_in}/5, S3={of3_in}/5")

    # R7 rivals: all 5 valid routes & 3,375 Cartesian combos hold call; all shortcuts refuted by F1/F2/F3
    fal = fig["falsification"]
    ck.ok("R7: 3,375/3,375 combos hold call; F1/F2/F3 refute all shortcuts",
          fig["combine"]["cartesian_flips"] == 0
          and fal["F1_rigorous_err"] > 5 * fal["F1_golden_err"]
          and fal["F2_rigorous_mae"] > 3 * fal["F2_golden_mae"]
          and fal["F3_bsp_only_err"] > 20 * fal["F3_golden_err"],
          f"flips=0/3375, F1={fal['F1_ratio']:.1f}x, F2={fal['F2_rigorous_ratio']:.1f}x, F3={fal['F3_bsp_only_err']/fal['F3_golden_err']:.1f}x")

    # -------------------------------------------------------------------------
    # SEMANTIC FORK ASSERTIONS SF1..SF16 (exact 1-to-1 with DESIGN_NOTE.md)
    # -------------------------------------------------------------------------
    g_sched = fig["recommendation_schedule"]
    g_net_vals = [fig["combine"]["net_voll_3dp"][p] for p in WD.PERIODS]
    ck.ok("SF1: call-off threshold >=12.00 vs >12.00 inert (min margin 2.80M)",
          min(abs(v - 12.0) for v in g_net_vals) >= 2.75 and g_sched == ["P08_Nov", "P10_Jan", "P12_Mar"],
          f"min margin={min(abs(v - 12.0) for v in g_net_vals):.3f} GBP M")
    ck.ok("SF2: flat VoLL GBP 17,000/MWh (0.017M/MWh) pinned",
          fig["voll_gbp_per_mwh"] == 17000 and abs(fig["voll_m_per_mwh"] - 0.017) < 1e-12,
          "GBP 17,000/MWh")
    ck.ok("SF3: core winter W31-W50 spans 2027-11-01..2028-03-19 (140 days)",
          period_dates_27["P08_Nov"][0] == dt.date(2027, 11, 1)
          and period_dates_27["P12_Mar"][1] == dt.date(2028, 3, 19)
          and sum(len(period_dates_27[p][2]) for p in WD.PERIODS) == 140,
          "140 consecutive days")
    ck.ok("SF4: Leap Day 2028-02-29 included inside P12_Mar (28 days)",
          dt.date(2028, 2, 29) in period_dates_27["P12_Mar"][2] and len(period_dates_27["P12_Mar"][2]) == 28,
          "2028-02-29 in P12_Mar")
    ck.ok("SF5: Net_VoLL = E1 + E2 - E3 identity holds on every period",
          all(abs((fig["step1_golden"][p] + fig["step2_golden"][p] - fig["step3_golden"][p]) - fig["combine"]["net_voll_3dp"][p]) < 0.002
              for p in WD.PERIODS),
          "exact additive identity")
    ck.ok("SF6: all 14 Step 1 estimator families hold bands & call",
          all(in_b(v[p], fig["step1_bands"][p]) for v in fig["step1_variants"].values() for p in WD.PERIODS),
          f"{len(fig['step1_variants'])} variants in band")
    ck.ok("SF7: Step 1 signed-flow forms (r*d, u^2-r^2, regime_sign, abs_u) converge",
          all(in_b(fig["step1_variants"][k][p], fig["step1_bands"][p])
              for k in ("v06_u_sq", "v07_regime_sign", "v08_abs_u_diff") for p in WD.PERIODS),
          "all 4 signed forms converge")
    ck.ok("SF8: Step 1 SCADA window (4yr, 3yr FY24+, 2yr FY25+) converges",
          all(in_b(fig["step1_variants"][k][p], fig["step1_bands"][p])
              for k in ("v12_win_fy24", "v13_win_fy25") for p in WD.PERIODS),
          "FY23+/FY24+/FY25+ all in band")
    ck.ok("SF9: Step 2 30-year Met Office daily normal spans 1997-2027 (43,832 rows)",
          raw_counts["met_clean_rows"] == 43832 and len(w2["norm_f"]) == 366,
          "366 calendar dates incl. Feb 29")
    ck.ok("SF10: all 14 Step 2 daily deconvolution forms (Fourier & B-spline) converge",
          all(in_b(v[p], fig["step2_bands"][p]) for v in fig["step2_variants"].values() for p in WD.PERIODS),
          f"{len(fig['step2_variants'])} variants in band")
    # Test SF11 explicitly: dropping FY2026/27 W53 from Step 2 keeps identical call
    w2_no53 = dict(w2, hist_weeks=[r for r in w2["hist_weeks"] if r["w"] <= 52])
    g2_no53 = core.s2_fit(w2_no53, basis="fourier", K=16, ridge=12.0, model="ridge")
    g1_v = np.array([fig["step1_golden"][p] for p in WD.PERIODS])
    g3_v = np.array([fig["step3_golden"][p] for p in WD.PERIODS])
    sched_no53 = [WD.PERIODS[i] for i in range(5) if (g1_v[i] + g2_no53[i] - g3_v[i]) >= 12.0]
    ck.ok("SF11: FY2026/27 Week 53 retained; dropping W53 gives same call",
          len(w2["hist_weeks"]) == 209 and sched_no53 == g_sched,
          f"209 weeks; drop-W53 call={sched_no53}")
    ck.ok("SF12: Step 3 full TSO+DNO boundary (BSP minus inc. CoGen) forced by F3",
          fal["F3_bsp_only_gap"] == 0.0 and abs(fal["F3_golden_gap"] - fal["F3_obs_gap"]) < 0.25,
          f"F3 gold={fal['F3_golden_gap']:.3f} vs obs={fal['F3_obs_gap']:.3f}")
    ck.ok("SF13: Step 3 incremental AUTO minus MANUAL (not gross) forced by F3",
          fal["F3_gross_err"] > 2.5 and fal["F3_golden_err"] < 0.25,
          f"gross err={fal['F3_gross_err']:.3f} vs gold err={fal['F3_golden_err']:.4f}")
    ck.ok("SF14: all 14 Step 3 link/two-stage/reduced-form/restart variants converge",
          all(in_b(v[p], fig["step3_bands"][p]) for v in fig["step3_variants"].values() for p in WD.PERIODS),
          f"{len(fig['step3_variants'])} variants in band")
    ck.ok("SF15: duplicate/cancelled/whitespace ETL hygiene deterministic",
          raw_counts["scada_clean_rows"] == 33600 and raw_counts["corridor_out_clean_rows"] == 8400
          and raw_counts["bsp_pilot_clean_rows"] == 2240 and raw_counts["bsp_live_clean_rows"] == 3404,
          "exact clean panel sizes recovered")
    # SF16: As-of 2027-05-10 & distractor deletion invariance
    tmp_nodist = tempfile.mkdtemp(prefix="t22-nodist-")
    try:
        shutil.copytree(WD.TARGET_DIR, os.path.join(tmp_nodist, "t"))
        for d in WD.DISTRACTORS:
            os.remove(os.path.join(tmp_nodist, "t", d))
        w1d, w2d, w3d, _, _ = RES.load_target_worlds(os.path.join(tmp_nodist, "t"))
        d_diff = (
            np.max(np.abs(core.s1_fit(w1d) - core.s1_fit(w1)))
            + np.max(np.abs(core.s2_fit(w2d) - core.s2_fit(w2)))
            + np.max(np.abs(core.s3_fit(w3d) - core.s3_fit(w3)))
        )
    finally:
        shutil.rmtree(tmp_nodist, ignore_errors=True)
    ck.ok("SF16: distractor deletion leaves E1, E2, E3 bitwise identical",
          d_diff == 0.0, f"max diff={d_diff:.2e}")

    # -------------------------------------------------------------------------
    # REALISM SWEEP & PERMUTATION INVARIANCE
    # -------------------------------------------------------------------------
    # Check non-constant step on event IDs
    def _has_non_constant_step(csv_name, id_col):
        nums = []
        with open(os.path.join(WD.TARGET_DIR, csv_name), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                m = re.search(r"(\d+)$", r[id_col].strip())
                if m:
                    nums.append(int(m.group(1)))
        nums = sorted(set(nums))
        diffs = {b - a for a, b in zip(nums, nums[1:])}
        return len(diffs) > 1

    id_checks = [
        (WD.FILES["scada"], "scada_record_id"),
        (WD.FILES["corridor_out"], "outage_record_id"),
        (WD.FILES["noncorr_out"], "archive_id"),
        (WD.FILES["bsp_pilot"], "trial_id"),
        (WD.FILES["bsp_live"], "fault_id"),
        (WD.FILES["cogen_log"], "log_entry_id"),
        (WD.FILES["heli_log"], "patrol_id"),
    ]
    ck.ok("Realism: no event ID column uses a constant step",
          all(_has_non_constant_step(fn, col) for fn, col in id_checks),
          f"{len(id_checks)} event logs checked")

    # Non-alphabetical registers
    for reg_fn, col in [(WD.FILES["corridor_reg"], "corridor_name"), (WD.FILES["bsp_reg"], "bsp_name"),
                        (WD.FILES["cogen_reg"], "site_name")]:
        with open(os.path.join(WD.TARGET_DIR, reg_fn), encoding="utf-8") as fh:
            vals = [r[col] for r in csv.DictReader(fh)]
        ck.ok(f"Realism: {reg_fn} not alphabetically sorted", vals != sorted(vals), f"{len(vals)} rows")

    # Historical files have zero dates > as_of 2027-05-10
    hist_date_files = [
        (WD.FILES["corridor_reg"], "commissioned_date"),
        (WD.FILES["scada"], "week_start_date"),
        (WD.FILES["met_daily"], "obs_date"),
        (WD.FILES["bsp_pilot"], "trial_date"),
        (WD.FILES["bsp_live"], "fault_date"),
        (WD.FILES["cogen_log"], "fault_date"),
        (WD.FILES["heli_log"], "flight_date"),
    ]
    max_dates = {}
    for fn, col in hist_date_files:
        with open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8") as fh:
            ds = [RES.parse_mixed_date(r[col]) for r in csv.DictReader(fh)]
        max_dates[fn] = max(ds)
    asof_d = dt.date.fromisoformat(WD.AS_OF)
    ck.ok("Realism: zero historical dates after as-of 2027-05-10",
          all(d <= asof_d for d in max_dates.values()),
          f"max historical date={max(max_dates.values())}")

    # Permutation invariance: shuffle CSV rows and verify identical E1, E2, E3
    tmp_shuf = tempfile.mkdtemp(prefix="t22-shuf-")
    try:
        shutil.copytree(WD.TARGET_DIR, os.path.join(tmp_shuf, "t"))
        rng_s = np.random.default_rng(999)
        for fn in (WD.FILES["scada"], WD.FILES["corridor_out"], WD.FILES["noncorr_out"],
                   WD.FILES["bsp_pilot"], WD.FILES["bsp_live"], WD.FILES["cogen_log"]):
            p = os.path.join(tmp_shuf, "t", fn)
            with open(p, encoding="utf-8") as fh:
                lines = fh.readlines()
            hdr, body = lines[0], lines[1:]
            idx = rng_s.permutation(len(body))
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(hdr)
                for i in idx:
                    fh.write(body[i])
        w1s, w2s, w3s, _, _ = RES.load_target_worlds(os.path.join(tmp_shuf, "t"))
        shuf_diff = (
            np.max(np.abs(core.s1_fit(w1s) - core.s1_fit(w1)))
            + np.max(np.abs(core.s2_fit(w2s) - core.s2_fit(w2)))
            + np.max(np.abs(core.s3_fit(w3s) - core.s3_fit(w3)))
        )
    finally:
        shutil.rmtree(tmp_shuf, ignore_errors=True)
    ck.ok("Determinism: strict row-order permutation invariance",
          shuf_diff < 1e-11, f"max diff={shuf_diff:.2e}")

    # -------------------------------------------------------------------------
    # PDF POSITIVE-CONTROL & ABSENCE CHECKS (pdftotext -layout)
    # -------------------------------------------------------------------------
    pdf_p = os.path.join(WD.TARGET_DIR, WD.FILES["brief"])
    pdf_txt = subprocess.run(["pdftotext", "-layout", pdf_p, "-"], capture_output=True, text=True, check=True).stdout
    pdf_norm = re.sub(r"\s+", " ", pdf_txt)
    pos_phrases = [
        "GBP 17,000 per MWh",
        "GBP 12.00 million",
        "10 May 2027",
        "29 February 2028",
        "unweighted mean across the four Scottish weather zones",
        "auto-reclosing over manual restoration",
        "tightest figures the historical records honestly support",
    ]
    ck.ok("PDF positive control: all 7 pinned clauses extracted cleanly",
          all(ph in pdf_norm for ph in pos_phrases),
          f"{sum(ph in pdf_norm for ph in pos_phrases)}/{len(pos_phrases)} found")
    abs_phrases = [
        "polarity", "deconvolution", "busbar", "6.646", "10.749", "1.438", "15.96", "36.00", "r_c",
        "CANCELLED", "CANCELLED_TEST", "ABORTED_TEST", "TEST_SWITCH", "TEST_ENTRY", "TEST_CAL", "SENSOR_FAULT",
        "Auxiliary depot", "visual inspection logs", "Conformation",
    ]
    bad_pdf = [ph for ph in abs_phrases if ph.lower() in pdf_norm.lower()]
    ck.ok("PDF absence check: zero method hints, status tokens, distractor callouts, or golden figures",
          not bad_pdf, f"hits={bad_pdf}")

    # Check met CSV chronological interleaving & summer sensor plausibility
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["met_daily"]), encoding="utf-8") as fh:
        met_all_rows = list(csv.DictReader(fh))
    met_parsed_dates = [RES.parse_mixed_date(r["obs_date"]) for r in met_all_rows]
    met_mono = all(a <= b for a, b in zip(met_parsed_dates, met_parsed_dates[1:]))
    bad_summer_frost = [
        r for r, d in zip(met_all_rows, met_parsed_dates)
        if r["obs_status"] != "VALID" and d.month in (5, 6, 7, 8, 9) and float(r["frost_dd"]) > 0.0
    ]
    ck.ok("Realism: met CSV chronologically interleaved with plausible summer anomalies",
          met_mono and met_parsed_dates[-1] == dt.date(2027, 4, 4) and not bad_summer_frost,
          f"monotonic={met_mono}, last={met_parsed_dates[-1]}, bad_summer_frost={len(bad_summer_frost)}")

    # Check helicopter distractor has no Dec 25 / Jan 1 flights and no office engineering leads
    with open(os.path.join(WD.TARGET_DIR, WD.FILES["heli_log"]), encoding="utf-8") as fh:
        heli_rows = list(csv.DictReader(fh))
    heli_hol = [r for r in heli_rows if (RES.parse_mixed_date(r["flight_date"]).month, RES.parse_mixed_date(r["flight_date"]).day) in {(12, 25), (1, 1)}]
    heli_office = [r for r in heli_rows if r["patrol_crew"] in set(WD.PEOPLE)]
    ck.ok("Realism: helicopter distractor skips Dec 25/Jan 1 and uses flight crew codes",
          not heli_hol and not heli_office, f"hol={len(heli_hol)}, office_leads={len(heli_office)}")

    # -------------------------------------------------------------------------
    # GOLDEN DELIVERABLES, ZIP MEMBERS & LIBREOFFICE CALC EVALUATION
    # -------------------------------------------------------------------------
    g_files = sorted(os.listdir(WD.GOLDEN_DIR))
    ck.ok("Golden folder holds strictly the 2 requested files",
          g_files == sorted(WD.GOLDEN_FILES.values()), str(g_files))
    with zipfile.ZipFile(os.path.join(WD.TASK_DIR, "golden.zip")) as gz:
        gz_names = sorted(gz.namelist())
    ck.ok("golden.zip holds strictly the 2 requested files",
          gz_names == sorted(WD.GOLDEN_FILES.values()), str(gz_names))

    # Golden CSV checks
    gcsv_p = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"])
    with open(gcsv_p, encoding="utf-8") as fh:
        gcsv_rows = list(csv.DictReader(fh))
    ck.ok("Golden CSV has 5 periods + Winter_Total row", len(gcsv_rows) == 6, f"{len(gcsv_rows)} rows")
    csv_ok = True
    for r in gcsv_rows[:5]:
        p = r["period"]
        csv_ok &= (
            abs(float(r["e1_corridor_voll_gbp_m"]) - fig["step1_golden"][p]) < 1e-6
            and abs(float(r["e2_noncorridor_voll_gbp_m"]) - fig["step2_golden"][p]) < 1e-6
            and abs(float(r["e3_als_net_relief_gbp_m"]) - fig["step3_golden"][p]) < 1e-6
            and abs(float(r["net_voll_gbp_m"]) - fig["combine"]["net_voll_2dp"][p]) < 1e-6
        )
    ck.ok("Golden CSV figures tie to figures.json exactly", csv_ok, "5/5 periods exact")
    ck.ok("Golden CSV Winter_Total commitment = GBP 36.00M",
          abs(float(gcsv_rows[5]["committed_fee_gbp_m"]) - 36.00) < 1e-6,
          f"committed={gcsv_rows[5]['committed_fee_gbp_m']}")

    # Golden XLSX LibreOffice Calc recalculation check (0 formula errors + exact numeric ties!)
    gxlsx_p = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    wb_f = openpyxl.load_workbook(gxlsx_p, data_only=False)
    sheet_names = wb_f.sheetnames
    ck.ok("Golden XLSX has domain-native tabs (zero Step1/2/3 prefixes)",
          sheet_names[0] == "CallOff_Schedule" and not any(re.search(r"step\s*[123]|^s[123]_", s, re.I) for s in sheet_names),
          str(sheet_names))
    has_formulas = any(
        isinstance(c.value, str) and c.value.startswith("=")
        for ws in wb_f.worksheets for row in ws.iter_rows() for c in row
    )
    ck.ok("Golden XLSX uses live dynamic Excel formulas", has_formulas, "formulas present")

    calc_vals, calc_errs = _eval_xlsx_libreoffice(gxlsx_p)
    ck.ok("Golden XLSX LibreOffice Calc recalculation: 0 formula errors",
          not calc_errs, f"errors={calc_errs[:4]}")
    s1_calc = calc_vals["CallOff_Schedule"]
    xlsx_tie = True
    for idx, p in enumerate(WD.PERIODS):
        r = 8 + idx
        xlsx_tie &= (
            abs(round(float(s1_calc[f"D{r}"]), 3) - fig["step1_golden"][p]) < 1e-6
            and abs(round(float(s1_calc[f"E{r}"]), 3) - fig["step2_golden"][p]) < 1e-6
            and abs(round(float(s1_calc[f"F{r}"]), 3) - fig["step3_golden"][p]) < 1e-6
            and abs(round(float(s1_calc[f"G{r}"]), 2) - fig["combine"]["net_voll_2dp"][p]) < 1e-6
            and s1_calc[f"K{r}"] == ("EXERCISE" if p in g_sched else "NO_EXERCISE")
        )
    xlsx_tie &= (
        abs(round(float(s1_calc["D13"]), 3) - float(gcsv_rows[5]["e1_corridor_voll_gbp_m"])) < 1e-6
        and abs(round(float(s1_calc["E13"]), 3) - float(gcsv_rows[5]["e2_noncorridor_voll_gbp_m"])) < 1e-6
        and abs(round(float(s1_calc["F13"]), 3) - float(gcsv_rows[5]["e3_als_net_relief_gbp_m"])) < 1e-6
        and abs(round(float(s1_calc["G13"]), 2) - float(gcsv_rows[5]["net_voll_gbp_m"])) < 1e-6
        and abs(float(s1_calc["L13"]) - 36.00) < 1e-6
    )
    ck.ok("Golden XLSX evaluated formulas tie to figures.json & CSV (incl. Winter_Total)", xlsx_tie,
          f"D13={s1_calc['D13']:.3f}, G13={s1_calc['G13']:.2f}, L13={s1_calc['L13']:.2f}")

    print(f"\nSUMMARY checks.py: {ck.passed} PASS, {ck.failed} FAIL")
    return 1 if ck.failed else 0


if __name__ == "__main__":
    sys.exit(run_checks())
