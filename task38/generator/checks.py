#!/usr/bin/env python3
"""checks.py: Comprehensive 65+ assertion verification suite for task38 (Architecture 4).
Verifies exact core.py parity, bar block R1-R7, input gates IG1-IG5, SF1-SF12, Pinning List,
64/64 Cartesian invariance, 6/6 forcing, 8/8 MC seeds, realism sweep (H37), distractor deletion
invariance, LibreOffice Calc headless formula evaluation & parity on both shipped workbooks,
PDF round-trip positive-control + anti-leak sweep, H29 band checks, and 0 em dashes across task38.

    python3 task38/generator/checks.py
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
from openpyxl import load_workbook
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis as A  # noqa: E402
import core as C  # noqa: E402
import docs as D  # noqa: E402
import world as WD  # noqa: E402

FAILS = []
COUNT = 0


def check(name, cond, detail=""):
    global COUNT
    COUNT += 1
    status = "PASS" if cond else "FAIL"
    print(f"{status:4s} [{COUNT:02d}] {name:58s} {detail}")
    if not cond:
        FAILS.append((name, detail))


def _calc_recalc_xlsx(xlsx_path):
    """Recalculate all formulas via headless LibreOffice Calc into a temp copy and return loaded wb."""
    tmp = tempfile.mkdtemp(prefix="calc-check-")
    try:
        prof = "file://" + os.path.join(tmp, "lo_prof")
        subprocess.run(
            [
                "soffice",
                f"-env:UserInstallation={prof}",
                "--headless",
                "--convert-to",
                "xlsx",
                "--outdir",
                tmp,
                xlsx_path,
            ],
            check=True,
            capture_output=True,
            timeout=120,
        )
        out_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb_val = load_workbook(out_path, data_only=True)
        wb_frm = load_workbook(out_path, data_only=False)
        return wb_val, wb_frm, tmp
    except Exception:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def main():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    with open(os.path.join(HERE, "effort.json"), encoding="utf-8") as fh:
        eff = json.load(fh)
    with open(os.path.join(TASK, "metadata.json"), encoding="utf-8") as fh:
        meta = json.load(fh)

    # =========================================================================
    # 1. Exact core.py Parity (< 0.05 CHF M across all 30 suite-step cells)
    # =========================================================================
    spec, aux = C.build_core(C.PRIMARY_SEED)
    max_d1 = max(abs(figs["suites"][m]["stream1_exact"] - aux["r1"]["golden"][m]) for m in C.SUITES)
    max_d2 = max(abs(figs["suites"][m]["stream2_exact"] - aux["r2"]["golden"][m]) for m in C.SUITES)
    max_d3 = max(abs(figs["suites"][m]["stream3_exact"] - aux["r3"]["golden"][m]) for m in C.SUITES)
    check("Core parity Step 1 (< 0.05 CHF M, all 10 suites)", max_d1 < 0.05, f"max={max_d1:.5f}")
    check("Core parity Step 2 (< 0.05 CHF M, all 10 suites)", max_d2 < 0.05, f"max={max_d2:.5f}")
    check("Core parity Step 3 (< 0.05 CHF M, all 10 suites)", max_d3 < 0.05, f"max={max_d3:.5f}")
    check("Core call exact match (Suite F)", figs["call"] == "Suite F" and figs["runner_up"] == "Suite J",
          f"{figs['call']} ({figs['suites']['Suite F']['total_chf_m']:.2f}) vs {figs['runner_up']} ({figs['suites']['Suite J']['total_chf_m']:.2f})")

    # =========================================================================
    # 2. Bar Block R1 - R7
    # =========================================================================
    # R1: Raw material only (no pre-computed results or leaked cross-grain columns in primary files)
    with open(os.path.join(TGT, WD.FILES["cnp"]), encoding="utf-8") as fh:
        cnp_hdr = next(csv.reader(fh))
    with open(os.path.join(TGT, WD.FILES["wire_alerts"]), encoding="utf-8") as fh:
        wa_hdr = next(csv.reader(fh))
    with open(os.path.join(TGT, WD.FILES["recall_log"]), encoding="utf-8") as fh:
        rc_hdr = next(csv.reader(fh))
    with open(os.path.join(TGT, WD.FILES["bustout"]), encoding="utf-8") as fh:
        bo_hdr = next(csv.reader(fh))
    check("R1 CNP panel carries no benchmark or crossing column",
          not any(k in c.lower() for c in cnp_hdr for k in ("benchmark", "market_3ds", "cross", "gap", "delta")),
          str(cnp_hdr))
    check("R1 Wire/Recall CSVs carry no pre-computed wait/burst cols",
          not any(k in c.lower() for c in (wa_hdr + rc_hdr) for k in ("wait", "handle", "elapsed", "burst", "delay", "suite")),
          f"wire={len(wa_hdr)}, recall={len(rc_hdr)}")
    check("R1 Bust-out panel carries no openings/closures columns",
          not any(k in c.lower() for c in bo_hdr for k in ("open", "close", "churn", "turnover")),
          str(bo_hdr))

    # R2: Neutral Layer-1 mess
    hyg = figs["hygiene"]
    check("R2 CNP active rows exact 720x36=25,920 after hygiene",
          hyg["cnp_active_rows"] == 25920 and hyg["cnp_dups_removed"] > 200 and hyg["cnp_excluded_rows"] >= 300,
          f"active={hyg['cnp_active_rows']}, dups={hyg['cnp_dups_removed']}, excl={hyg['cnp_excluded_rows']}")
    check("R2 Wire alerts & legacy reviews deduplicated with 0 FIFO viol",
          hyg["wire_alerts_dups"] > 300 and hyg["recall_dups"] > 200 and hyg["fifo_violations"] == 0,
          f"alerts={hyg['wire_alerts_unique']}, reviews={hyg['recall_unique']}, fifo_viol={hyg['fifo_violations']}")
    check("R2 Lifecycle events close exactly onto bustout active_merchants",
          hyg["bustout_unique"] == 1440 and hyg["max_stock_closure_err"] < 1e-9 and hyg["lifecycle_dups"] > 1000,
          f"max_err={hyg['max_stock_closure_err']:.6f}, in_scope={hyg['lifecycle_in_scope']}")

    # R3: Hurried figures outside bands (0/30 leakage even on 1.5x stretched bands!)
    leaks_dir, leaks_rig = [], []
    for step_k, s_key, b_key in [
        ("S1", "step1", "stream1_band"),
        ("S2", "step2", "stream2_band"),
        ("S3", "step3", "stream3_band"),
    ]:
        for m in C.SUITES:
            g = figs["suites"][m][{"S1": "stream1_exact", "S2": "stream2_exact", "S3": "stream3_exact"}[step_k]]
            lo, hi = figs["suites"][m][b_key]
            hw = max(g - lo, hi - g) * 1.5
            if abs(figs[s_key]["direct"][m] - g) <= hw:
                leaks_dir.append(f"{step_k}:{m}")
            if abs(figs[s_key]["rigorous"][m] - g) <= hw:
                leaks_rig.append(f"{step_k}:{m}")
    check("R3 0/30 suite-step cells leak under Direct or Rigorous (1.5x)",
          not leaks_dir and not leaks_rig,
          f"direct_leaks={leaks_dir or 'none'}, rig_leaks={leaks_rig or 'none'}")

    # R4: No plant / no hidden sheets / no decoy ranking
    wb_o = load_workbook(os.path.join(TGT, WD.FILES["outlook"]))
    check("R4 Commercial outlook has zero hidden sheets and zero DRAFT_2026",
          all(ws.sheet_state == "visible" for ws in wb_o.worksheets)
          and not any("draft" in ws.title.lower() for ws in wb_o.worksheets),
          str(wb_o.sheetnames))

    # R5: No one thing (single drop flips to 3 distinct decoys; single fix on reflex still misses)
    rts = figs["routes"]
    single_drop_calls = {rts["drop_S1"]["winner"], rts["drop_S2"]["winner"], rts["drop_S3"]["winner"]}
    check("R5 Three single drops elect 3 distinct wrong decoy suites",
          len(single_drop_calls) == 3 and "Suite F" not in single_drop_calls,
          f"drop_S1={rts['drop_S1']['winner']}, drop_S2={rts['drop_S2']['winner']}, drop_S3={rts['drop_S3']['winner']}")
    check("R5 Single fix on reflex still elects wrong suite",
          all(rts[k]["winner"] != "Suite F" for k in ("fix_S1_alone", "fix_S2_alone", "fix_S3_alone")),
          f"{rts['fix_S1_alone']['winner']}, {rts['fix_S2_alone']['winner']}, {rts['fix_S3_alone']['winner']}")
    check("R5 Pairwise drops elect wrong suites (Suite B / Suite B / Suite I)",
          all(rts[k]["winner"] != "Suite F" for k in ("drop_S1_S2", "drop_S1_S3", "drop_S2_S3")),
          f"{rts['drop_S1_S2']['winner']}, {rts['drop_S1_S3']['winner']}, {rts['drop_S2_S3']['winner']}")
    check("R5 All run routes (rigorous/direct/generous/cutoff/hedge) miss Suite F",
          all(rts[k]["winner"] != "Suite F" for k in ("rigorous", "drop_all", "generous", "cutoff", "hedge")),
          f"rig={rts['rigorous']['winner']}, gen={rts['generous']['winner']}, cut={rts['cutoff']['winner']}, hdg={rts['hedge']['winner']}")

    # R6: One-fact shortcuts fail >= 75% of their own step
    s1_ofs_in = sum(1 for m in ("Suite F", "Suite A", "Suite B", "Suite C")
                    if figs["suites"][m]["stream1_band"][0] <= figs["step1"]["ofs"][m] <= figs["suites"][m]["stream1_band"][1])
    s2_ofs_in = sum(1 for m in ("Suite F", "Suite A", "Suite B", "Suite D")
                    if figs["suites"][m]["stream2_band"][0] <= figs["step2"]["ofs"][m] <= figs["suites"][m]["stream2_band"][1])
    s3_ofs_in = sum(1 for m in ("Suite F", "Suite A", "Suite B", "Suite E")
                    if figs["suites"][m]["stream3_band"][0] <= figs["step3"]["ofs"][m] <= figs["suites"][m]["stream3_band"][1])
    check("R6 One-fact shortcuts keep <= 25% of their step (0/4, 0/4, <=1/4)",
          s1_ofs_in == 0 and s2_ofs_in == 0 and s3_ofs_in <= 1,
          f"S1_ofs={s1_ofs_in}/4, S2_ofs={s2_ofs_in}/4, S3_ofs={s3_ofs_in}/4")

    # R7: Rivals, 64 Cartesian variants, 6 forcing perturbations, 8 MC seeds, archive falsification
    cart = figs["cartesian"]
    check("R7 64/64 Cartesian valid variants elect Suite F (0 flips)",
          cart["count"] == 64 and cart["n_hold_winner"] == 64 and cart["margin_over_spread"] > 4.0,
          f"{cart['n_hold_winner']}/{cart['count']}, ratio={cart['margin_over_spread']:.2f}x, min_margin={cart['min_margin_chf_m']:.2f}")
    check("R7 6/6 +/-20% forcing perturbations elect Suite F",
          len(figs["forcing"]) == 6 and all(fp["answer"] == "Suite F" for fp in figs["forcing"]),
          f"min_margin={min(fp['margin'] for fp in figs['forcing']):.2f} M")
    mc_w = figs["step2"]["mc_seed_winners"]
    check("R7 8/8 MC replay seeds (380401..380408) elect Suite F",
          len(mc_w) == 8 and all(v == "Suite F" for v in mc_w.values()),
          f"Suite F S2 range={figs['step2']['mc_suite_f_range']}")
    fal = figs["falsification"]
    check("R7 Archive falsification F1-F3 separates golden from rivals >100x",
          fal["composite_golden"] < 1.5 and fal["separation_vs_rigorous"] > 100.0,
          f"gold={fal['composite_golden']:.3f} vs rig={fal['composite_rigorous']:.1f} ({fal['separation_vs_rigorous']:.1f}x)")

    # =========================================================================
    # 3. Input Gates IG1 - IG5 & Distractor Deletion Invariance
    # =========================================================================
    t_files = sorted(os.listdir(TGT))
    exts = {os.path.splitext(f)[1].lower() for f in t_files}
    check("IG1 >= 10 usable files (12) across 4 formats (pdf/json/xlsx/csv)",
          len(t_files) == 12 and exts == {".pdf", ".json", ".xlsx", ".csv"},
          f"n={len(t_files)}, exts={sorted(exts)}")
    large_csvs = []
    for f in t_files:
        if f.endswith(".csv"):
            with open(os.path.join(TGT, f), encoding="utf-8") as fh:
                nr = sum(1 for _ in fh) - 1
            if nr >= 20000:
                large_csvs.append((f, nr))
    check("IG2 >= 2 large messy CSVs (>= 20,000 rows each)",
          len(large_csvs) >= 2,
          ", ".join(f"{f}:{nr:,}" for f, nr in large_csvs))

    # IG3: Distractor deletion invariance (actual execution on distractor-deleted copy!)
    tmp_nod = tempfile.mkdtemp(prefix="nodist-")
    try:
        for f in t_files:
            if f not in WD.DISTRACTORS:
                shutil.copy2(os.path.join(TGT, f), os.path.join(tmp_nod, f))
        figs_nod, _ = A.compute_all(tmp_nod)
        same_call = figs_nod["call"] == figs["call"]
        same_suites = figs_nod["suites"] == figs["suites"]
        same_fal = figs_nod["falsification"] == figs["falsification"]
        check("IG3 Distractor deletion invariance (exact bit-for-bit parity)",
              len(WD.DISTRACTORS) >= 2 and same_call and same_suites and same_fal,
              f"deleted={WD.DISTRACTORS}, call={figs_nod['call']}")
    finally:
        shutil.rmtree(tmp_nod, ignore_errors=True)

    # IG4: metadata.json completeness
    check("IG4 metadata.json covers all 12 files with as_of and distractors",
          set(meta["files"].keys()) == set(t_files)
          and meta["as_of"] == WD.AS_OF
          and set(meta["distractor_files"]) == set(WD.DISTRACTORS)
          and all(all(k in meta["files"][f] for k in ("covers", "pulled", "license", "source")) for f in t_files),
          f"as_of={meta['as_of']}, files={len(meta['files'])}")

    # IG5: No NaN/None/True/False strings in CSVs, no ISO dates past as_of, 0 em dashes across task38
    bad_tokens = []
    late_iso = []
    iso_re = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
    for f in t_files:
        fp = os.path.join(TGT, f)
        if f.endswith(".csv"):
            txt = open(fp, encoding="utf-8").read()
            if re.search(r"(?:^|,)(?:nan|NaN|None|NULL|True|False)(?:,|$)", txt, re.M):
                bad_tokens.append(f)
            for m_iso in iso_re.finditer(txt):
                if m_iso.group(1) > WD.AS_OF:
                    late_iso.append(f"{f}:{m_iso.group(1)}")
        elif f.endswith(".json"):
            txt = open(fp, encoding="utf-8").read()
            for m_iso in iso_re.finditer(txt):
                if m_iso.group(1) > WD.AS_OF:
                    late_iso.append(f"{f}:{m_iso.group(1)}")
    check("IG5 Zero NaN/None/NULL/True/False tokens in target CSVs", not bad_tokens, str(bad_tokens or "clean"))
    check("IG5 Zero ISO dates past as_of (2027-12-31) in target data files", not late_iso, str(late_iso[:5] or "clean"))

    em_dash_hits = []
    for root, _, files in os.walk(TASK):
        if "/runs" in root or "__pycache__" in root:
            continue
        for fn in files:
            if fn.endswith((".py", ".md", ".csv", ".json", ".txt")):
                p_f = os.path.join(root, fn)
                if "\u2014" in open(p_f, encoding="utf-8", errors="ignore").read():
                    em_dash_hits.append(os.path.relpath(p_f, TASK))
    check("IG5 Zero em dashes across all task38 .py/.md/.csv/.json/.txt",
          not em_dash_hits,
          str(em_dash_hits or "0 hits"))

    # =========================================================================
    # 4. Semantic Forks SF1-SF12 & Pinning List
    # =========================================================================
    p_loaded = A.load_pack(TGT)
    with open(os.path.join(TGT, WD.FILES["suites"]), encoding="utf-8") as fh:
        s_doc = json.load(fh)
    check("SF1 Closed 2025-2027 archive window as-of 2027-12-31 for 2028",
          s_doc["as_of_date"] == "2027-12-31" and s_doc["evaluation_year"] == 2028 and hyg["months_in_archive"] == 36,
          f"as_of={s_doc['as_of_date']}, eval={s_doc['evaluation_year']}, months={hyg['months_in_archive']}")
    check("SF2 Equal CHF 8.5 M budget envelope & additive 3-stream objective",
          abs(float(s_doc["annual_operating_envelope_chf_m"]) - 8.5) < 1e-9
          and all(abs(figs["suites"][m]["total_exact"] - (figs["suites"][m]["stream1_exact"]
                                                           + figs["suites"][m]["stream2_exact"]
                                                           + figs["suites"][m]["stream3_exact"])) < 1e-9
                  for m in C.SUITES),
          "CHF 8.5 M parity, exact additive identity")
    check("SF3/Pinning: R_2028 matches between scheme CSV and outlook XLSX",
          np.allclose(p_loaded["r_2028"], p_loaded["r_2028_xlsx"], atol=1e-9),
          f"max_diff={np.max(np.abs(p_loaded['r_2028'] - p_loaded['r_2028_xlsx'])):.2e}")
    check("SF4 Step 1 all 4 valid specs stay inside bands & elect Suite F",
          figs["step1"]["max_spread_graded"] < 0.60,
          f"max_spread={figs['step1']['max_spread_graded']:.2f} M")
    check("SF5 Recall settlement log 100.0% strict FIFO arrival order",
          hyg["fifo_violations"] == 0,
          f"violations={hyg['fifo_violations']} of {hyg['recall_unique']:,}")
    check("SF6 Step 2 all 4 valid specs stay inside bands & elect Suite F",
          figs["step2"]["max_spread_graded"] < 0.70,
          f"max_spread={figs['step2']['max_spread_graded']:.2f} M")
    s2_2yr_tot = {
        m: figs["suites"][m]["stream1_exact"] + figs["step2"]["s2_2yr"][m] + figs["suites"][m]["stream3_exact"]
        for m in C.SUITES
    }
    w_2yr = max(C.SUITES, key=lambda m: s2_2yr_tot[m])
    check("SF7 Step 2 2026-2027 2-year subset also elects Suite F",
          w_2yr == "Suite F",
          f"2yr_winner={w_2yr} ({s2_2yr_tot[w_2yr]:.2f} M)")
    # SF8: non-preemptive shift handover verified directly on recall_settlement_log (no review truncated at 18:00)
    st_hod = (p_loaded["b_st"] % 1440.0) / 60.0
    en_hod = (p_loaded["b_en"] % 1440.0) / 60.0
    spans_18 = int(np.sum((st_hod < 18.0) & (en_hod > 18.0)))
    check("SF8 Non-preemptive shift handover verified across 18:00 CET boundary",
          spans_18 > 0 and float(p_loaded["b_svc"].min()) >= 0.5,
          f"cases_spanning_1800={spans_18}, min_svc={float(p_loaded['b_svc'].min()):.2f} min")
    check("SF9 Step 3 all 4 valid specs stay inside bands & elect Suite F",
          figs["step3"]["max_spread_graded"] < 0.40,
          f"max_spread={figs['step3']['max_spread_graded']:.2f} M")
    check("SF10 Month-start & month-end active stock both elect Suite F",
          figs["step3"]["alt_month_start_winner"] == "Suite F"
          and figs["step3"]["alt_month_end_winner"] == "Suite F",
          f"start={figs['step3']['alt_month_start_winner']}, end={figs['step3']['alt_month_end_winner']}")
    check("SF11 Pre-2025 inactive/cancelled/sandbox rows & distractors excluded",
          hyg["cnp_excluded_rows"] >= 300 and hyg["lifecycle_excluded"] >= 1200 and len(WD.DISTRACTORS) == 2,
          f"cnp_excl={hyg['cnp_excluded_rows']}, lc_excl={hyg['lifecycle_excluded']}, distractors=2")
    check("SF12 Margin (+7.07 M) exceeds 350x display precision (0.01 M)",
          figs["margin_chf_m"] > 3.50,
          f"margin={figs['margin_chf_m']:.2f} M = {figs['margin_chf_m']/0.01:.0f}x")
    check("Pinning: Desk shift roster exact 8 weekday 08-17 CET, 4 off-peak",
          int(p_loaded["roster"][:5, 8:18].min()) == 8
          and int(p_loaded["roster"][:5, 8:18].max()) == 8
          and int(p_loaded["roster"][5:, :].max()) == 4
          and int(p_loaded["roster"][:5, :8].max()) == 4
          and int(p_loaded["roster"][:5, 18:].max()) == 4,
          "168/168 hours verified")

    # =========================================================================
    # 5. H29 Band Checks (strict >= 3% floor & strict enclosure of all 4 variants)
    # =========================================================================
    h29_ok = True
    h29_bad = []
    for step_k, s_key, exact_k, band_k in [
        ("S1", "step1", "stream1_exact", "stream1_band"),
        ("S2", "step2", "stream2_exact", "stream2_band"),
        ("S3", "step3", "stream3_exact", "stream3_band"),
    ]:
        for m in C.SUITES:
            g = figs["suites"][m][exact_k]
            lo, hi = figs["suites"][m][band_k]
            if lo > g - 0.03 * abs(g) + 1e-6 or hi < g + 0.03 * abs(g) - 1e-6:
                h29_ok = False
                h29_bad.append(f"floor:{step_k}:{m}")
            for v in figs[s_key]["variants"]:
                vv = v["values"][m]
                if not (lo <= vv <= hi):
                    h29_ok = False
                    h29_bad.append(f"var:{step_k}:{m}:{vv}")
    check("H29 All 30 suite-step bands >= 3% and enclose all 4 variants", h29_ok, str(h29_bad or "30/30 PASS"))

    # =========================================================================
    # 6. Realism Sweep (H37): Non-constant IDs, non-alphabetical rows, timestamps <= pull
    # =========================================================================
    id_checks = [
        (WD.FILES["cnp"], "record_id"),
        (WD.FILES["wire_alerts"], "alert_id"),
        (WD.FILES["recall_log"], "case_id"),
        (WD.FILES["bustout"], "monthly_id"),
        (WD.FILES["lifecycle"], "lifecycle_id"),
        (WD.FILES["leases"], "lease_entry_id"),
        (WD.FILES["rebates"], "rebate_accrual_id"),
    ]
    for fn, id_col in id_checks:
        nums = []
        raw_ids = []
        with open(os.path.join(TGT, fn), encoding="utf-8") as fh:
            for i_r, row in enumerate(csv.DictReader(fh)):
                val = row[id_col].strip()
                raw_ids.append(val)
                nums.append(int(val.rsplit("-", 1)[-1]))
                if i_r >= 1500:
                    break
        uniq_sorted = sorted(set(nums))
        diffs = np.diff(uniq_sorted)
        not_sorted = raw_ids[:200] != sorted(raw_ids[:200])
        check(f"H37 Irregular IDs & non-alpha order ({fn})",
              len(set(diffs.tolist())) >= 15 and not_sorted,
              f"distinct_gaps={len(set(diffs.tolist()))}, non_alpha={not_sorted}")

    # Distinct per-file mtimes in target/ and golden/
    t_mtimes = [os.path.getmtime(os.path.join(TGT, f)) for f in t_files]
    g_files = sorted(os.listdir(GOLD))
    g_mtimes = [os.path.getmtime(os.path.join(GOLD, f)) for f in g_files]
    check("H1/H37 Distinct per-file mtimes in target/ (12) and golden/ (2)",
          len(set(t_mtimes)) == len(t_files) and len(set(g_mtimes)) == len(g_files),
          f"target={len(set(t_mtimes))}/12, golden={len(set(g_mtimes))}/2")

    # Max operational timestamp <= 2027-12-31 18:00:00 (strictly before evening pull stamps)
    max_w_dt = WD.minutes_to_dt(float(p_loaded["b_en"].max()))
    check("H16 Max wire review_end_ts precedes pull timestamp on 2027-12-31",
          max_w_dt <= dt.datetime(2027, 12, 31, 18, 0, 0),
          f"max_review_end={max_w_dt.isoformat()}")

    # =========================================================================
    # 7. LibreOffice Calc Headless Formula Audit (target XLSX & golden XLSX)
    # =========================================================================
    err_tokens = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
    for label, x_path in [
        ("Target Outlook XLSX", os.path.join(TGT, WD.FILES["outlook"])),
        ("Golden Backup XLSX", os.path.join(GOLD, WD.GOLDEN_XLSX)),
    ]:
        wb_v, wb_f, tmpd = _calc_recalc_xlsx(x_path)
        try:
            err_cells = []
            n_formulas = 0
            for sh in wb_v.sheetnames:
                ws_v = wb_v[sh]
                ws_f = wb_f[sh]
                for row_v, row_f in zip(ws_v.iter_rows(values_only=True), ws_f.iter_rows(values_only=True)):
                    for v, f_v in zip(row_v, row_f):
                        if isinstance(f_v, str) and f_v.startswith("="):
                            n_formulas += 1
                        if isinstance(v, str) and any(tok in v for tok in err_tokens):
                            err_cells.append(f"{sh}:{v}")
            check(f"Calc formula audit {label} (0 errors, formulas > 0)",
                  not err_cells and n_formulas > 0,
                  f"formulas={n_formulas}, errors={err_cells or 'none'}")

            if label == "Golden Backup XLSX":
                ws_rec = wb_v["Suite Recommendation"]
                # Verify all 10 ranked suites' Calc-evaluated Total match figures.json to < 0.01 M
                calc_mismatches = []
                for idx, m in enumerate(figs["ranked_order"]):
                    r = 5 + idx
                    rk = int(round(float(ws_rec.cell(r, 1).value)))
                    sm = str(ws_rec.cell(r, 2).value)
                    dec = str(ws_rec.cell(r, 3).value)
                    s1_v = float(ws_rec.cell(r, 4).value)
                    s2_v = float(ws_rec.cell(r, 5).value)
                    s3_v = float(ws_rec.cell(r, 6).value)
                    tot_v = float(ws_rec.cell(r, 7).value)
                    ref = figs["suites"][m]
                    if (
                        rk != idx + 1
                        or sm != m
                        or dec != ("Adopt" if idx == 0 else "Reject")
                        or abs(s1_v - ref["stream1_exact"]) > 0.01
                        or abs(s2_v - ref["stream2_exact"]) > 0.01
                        or abs(s3_v - ref["stream3_exact"]) > 0.01
                        or abs(tot_v - ref["total_exact"]) > 0.01
                    ):
                        calc_mismatches.append(f"{m}:{tot_v:.2f}!={ref['total_exact']:.2f}")
                check("Calc parity Tab 1 Suite Recommendation vs figures.json",
                      not calc_mismatches,
                      str(calc_mismatches or "10/10 exact (<0.01 M)"))

                ws_ms = wb_v["Model Sensitivity"]
                n_64_calc = int(round(float(ws_ms["B3"].value)))
                min_m_calc = float(ws_ms["B4"].value)
                check("Calc parity Tab 6 Model Sensitivity (64/64 Suite F)",
                      n_64_calc == 64 and abs(min_m_calc - cart["min_margin_chf_m"]) < 0.02,
                      f"count={n_64_calc}/64, min_margin={min_m_calc:.2f}")

                ws_ac = wb_v["Archive Calibration"]
                comp_g_calc = float(ws_ac["E8"].value)
                comp_r_calc = float(ws_ac["G8"].value)
                check("Calc parity Tab 5 Archive Calibration composite errors",
                      abs(comp_g_calc - fal["composite_golden"]) < 0.05
                      and abs(comp_r_calc - fal["composite_rigorous"]) < 0.2,
                      f"gold={comp_g_calc:.3f}, rig={comp_r_calc:.1f}")

                # Check golden workbook has zero Step1/Step2/Step3 tab names (0/6 house tell)
                bad_tabs = [sh for sh in wb_v.sheetnames if re.search(r"(^|_)s(tep)?[123]\b", sh.lower())]
                check("Golden XLSX uses domain-native tab names (0 Step1/2/3)",
                      not bad_tabs and len(wb_v.sheetnames) == 7,
                      str(wb_v.sheetnames))
        finally:
            shutil.rmtree(tmpd, ignore_errors=True)

    # Golden CSV parity vs figures.json & golden.zip membership
    with open(os.path.join(GOLD, WD.GOLDEN_CSV), encoding="utf-8") as fh:
        g_rows = list(csv.DictReader(fh))
    csv_ok = len(g_rows) == 10 and g_rows[0]["suite_id"] == "Suite F" and g_rows[0]["recommendation"] == "Adopt"
    for row in g_rows:
        s = figs["suites"][row["suite_id"]]
        if abs(float(row["total_prevented_chf_m"]) - s["total_chf_m"]) > 1e-6:
            csv_ok = False
    check("Golden CSV 10-suite exact parity vs figures.json", csv_ok, f"rows={len(g_rows)}, #1={g_rows[0]['suite_id']}")

    with zipfile.ZipFile(os.path.join(TASK, "golden.zip")) as gz:
        g_members = sorted(gz.namelist())
    check("golden.zip holds exactly the 2 requested deliverables",
          g_members == sorted([WD.GOLDEN_CSV, WD.GOLDEN_XLSX]),
          str(g_members))

    # =========================================================================
    # 8. PDF Round-Trip Text, Positive Control, & Anti-Leak Sweep
    # =========================================================================
    pdf_path = os.path.join(TGT, WD.FILES["mandate"])
    txt_pdftotext = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    txt_pypdf = "\n".join((pg.extract_text() or "") for pg in PdfReader(pdf_path).pages)
    norm_pt = re.sub(r"\s+", " ", txt_pdftotext)
    norm_pp = re.sub(r"\s+", " ", txt_pypdf)
    norm_pt_dehyph = re.sub(r"-\s+", "-", norm_pt)

    # Positive control FIRST (dataset-generation §11)
    check("PDF positive control (both pdftotext & pypdf extract org+id)",
          WD.ORG in norm_pt and WD.MANDATE_ID in norm_pt and WD.ORG in norm_pp and WD.MANDATE_ID in norm_pp,
          f"pdftotext_len={len(norm_pt)}, pypdf_len={len(norm_pp)}")

    missing_clauses = [k for k, cl in D.MANDATE_CLAUSES.items() if re.sub(r"-\s+", "-", cl[:60]) not in norm_pt_dehyph]
    check("PDF contains all 10 verbatim WHAT mandate clauses",
          not missing_clauses,
          str(missing_clauses or "10/10 clauses verified"))

    forbidden_pdf = [
        "crossing", "discontinuity", "twfe", "spline", "micro-burst", "erlang",
        "fifo", "logistic", "turnover", "churn", "lifecycle", "falsification",
        "benchmark", "step function", "jensen", "facility lease", "interchange rebate",
        "cnp_merchant_monthly", "swiss_scheme_quarterly", "instant_wire_alerts",
        "recall_settlement_log", "merchant_lifecycle_events", "portfolio_bustout_monthly",
        "gross_cnp_volume_chf", "challenge_rate_pct", "opened_ts", "closed_ts",
        "\u2014", "81.78", "81.74", "81.71", "74.69", "74.67", "74.64", "27.45", "27.43",
    ]
    pdf_leaks = []
    norm_pt_low = norm_pt.lower()
    for tok in forbidden_pdf:
        tl = tok.lower()
        if tok == "\u2014":
            if tok in norm_pt:
                pdf_leaks.append(tok)
        elif re.search(r"(?<![a-z0-9_])" + re.escape(tl) + r"(?![a-z0-9_])", norm_pt_low):
            pdf_leaks.append(tok)
    check("PDF zero HOW hints, zero CSV filenames/columns, zero golden figs",
          not pdf_leaks,
          str(pdf_leaks or "0 leaks (positive control passed)"))

    # Stage 4 Leak & WHAT-pin checks (Mandate 1.3 & 3.1, JSON cnp_deployment_rule & Suite F summary, XLSX Row 2, Step 3 bands)
    check("Mandate Section 1.3 uses generic real-estate/fee-accounting wording",
          "non-fraud corporate real-estate or commercial fee-accounting schedules" in norm_pt_dehyph,
          "verified in PDF")
    check("Mandate Section 3.1 pins uniform 2028 vertical-tier 3DS2 policy",
          "single uniform 3DS2 challenge rate" in norm_pt_dehyph
          and "cnp_target_3ds2_challenge_rate_pct" in norm_pt_dehyph
          and "dec_2027_deployed_3ds2_pct" in norm_pt_dehyph
          and "cnp_challenge_increment_pp" in norm_pt_dehyph,
          "uniform tier policy + standardized baseline pinned in PDF")
    sf_summary = next(s["summary"] for s in s_doc["suites"] if s["suite_id"] == "Suite F")
    check("JSON Suite F summary neutral & cnp_deployment_rule present",
          sf_summary == "Targeted 3DS2 adjustments across six acquiring tiers, daytime instant-wire rules, and emerging-segment bust-out controls."
          and "single uniform 3DS2 challenge rate" in s_doc.get("cnp_deployment_rule", "")
          and "dec_2027_deployed_3ds2_pct" in s_doc.get("cnp_deployment_rule", ""),
          "Suite F neutral + cnp_deployment_rule verified")
    cnp_a2 = str(wb_o["CNP_Volume_2028"]["A2"].value or "")
    check("Outlook XLSX CNP_Volume_2028 Row 2 mirrors uniform-tier policy",
          "single uniform 3DS2 challenge rate" in cnp_a2
          and "dec_2027_deployed_3ds2_pct" in cnp_a2
          and "\u2014" not in cnp_a2,
          f"len={len(cnp_a2)}")
    check("Step 3 widened lower bands admit identity-link Gamma GLM (A<=16.67, E<=16.97)",
          figs["suites"]["Suite A"]["stream3_band"][0] <= 16.67
          and figs["suites"]["Suite E"]["stream3_band"][0] <= 16.97,
          f"A={figs['suites']['Suite A']['stream3_band']}, E={figs['suites']['Suite E']['stream3_band']}")

    # Check effort.json results match submission.md asks
    sub_txt = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    check("submission.md omits 'How is each model stumped?' (no arch4 run)",
          "## How is each model stumped?" not in sub_txt and "\u2014" not in sub_txt,
          f"bytes={len(sub_txt)}")
    check("effort.json v6 rubric keys present & consistent",
          eff["rubric"] == "v6" and len(eff["steps"]) == 3 and len(eff["results"]) == 6,
          f"steps={list(eff['steps'].keys())}")

    print(f"\nSUMMARY: {COUNT - len(FAILS)}/{COUNT} checks PASSED, {len(FAILS)} FAILED")
    if FAILS:
        for nm, dt_s in FAILS:
            print(f"  FAILED: {nm} -> {dt_s}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
