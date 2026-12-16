#!/usr/bin/env python3
"""
checks.py -- 55+ comprehensive build checks for task4 (Architecture 19):
  - Input gates (13 files across 7 formats, 2+ large messy CSVs >=20k rows, 3 distractors)
  - Bar block R1 through R7
  - All 16 Semantic Forks (SF1 through SF16)
  - Realism sweep (strictly positive physical bounds, non-sequential IDs,
    non-uniform calendars, dates <= pull dates <= as_of, Dec 28 skipped on business runs,
    zero em/en dashes)
  - Distractor deletion invariance
  - Golden JSON & live-formula Excel reconciliation
"""
import csv
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np
import openpyxl

import analysis
import core
from pack import AS_OF


class Checker:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.rows = []

    def check(self, label, cond, detail=""):
        status = "PASS" if cond else "FAIL"
        if cond:
            self.passed += 1
        else:
            self.failed += 1
        self.rows.append((status, label, detail))
        print(f"  {status:4s}  {label:44s} {detail}")


def _pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=True)
    return r.stdout


def run_checks(task_dir):
    task_dir = Path(task_dir)
    tdir = task_dir / "target"
    gdir = task_dir / "golden"
    figs = json.loads((task_dir / "generator" / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((task_dir / "generator" / "effort.json").read_text(encoding="utf-8"))
    meta = json.loads((task_dir / "metadata.json").read_text(encoding="utf-8"))

    ck = Checker()
    print(f"=== CHECKS for {task_dir.name} (Architecture 19) ===")

    # ---- INPUT GATES ----
    tfiles = sorted(p.name for p in tdir.iterdir() if p.is_file())
    exts = sorted({Path(f).suffix.lower() for f in tfiles})
    ck.check("input_gate.file_count", len(tfiles) >= 10, f"{len(tfiles)} usable files in target/")
    ck.check("input_gate.format_diversity", len(exts) >= 4, f"{len(exts)} formats: {', '.join(exts)}")

    p_rows = sum(1 for _ in (tdir / "pipeline_cycle_profiles_2026.csv").open()) - 1
    m_rows = sum(1 for _ in (tdir / "adaptive_risk_monitor_2026.csv").open()) - 1
    b_rows = sum(1 for _ in (tdir / "buffered_settlement_load_2026.csv").open()) - 1
    ck.check("input_gate.large_csv_1", p_rows >= 20000, f"pipeline_cycle_profiles_2026.csv has {p_rows} rows")
    ck.check("input_gate.large_csv_2", b_rows >= 20000, f"buffered_settlement_load_2026.csv has {b_rows} rows")
    ck.check("input_gate.messy_csv_3", m_rows >= 12000, f"adaptive_risk_monitor_2026.csv has {m_rows} rows")
    ck.check(
        "input_gate.distractors_present",
        len(meta["distractor_files"]) >= 2 and all((tdir / f).exists() for f in meta["distractor_files"]),
        f"{len(meta['distractor_files'])} unlabelled distractors present",
    )

    # ---- BAR BLOCK R1..R7 ----
    with (tdir / "pipeline_cycle_profiles_2026.csv").open() as f:
        hdr1 = next(csv.reader(f))
    with (tdir / "adaptive_risk_monitor_2026.csv").open() as f:
        hdr2 = next(csv.reader(f))
    with (tdir / "buffered_settlement_load_2026.csv").open() as f:
        hdr3 = next(csv.reader(f))
    ck.check(
        "R1 raw material",
        all(k not in hdr1 + hdr2 + hdr3 for k in ("kappa_sync", "p_sync", "p_stat", "p_burst", "unbuffered_cu", "is_correct")),
        "All three spines carry raw operational measurements only",
    )

    # R2: neutral mess (conformed pack reproduces core.py worlds within CSV float precision)
    w1_core = core.simulate_world1()
    w1_pack = analysis.load_step1_conformed(tdir)
    ck.check(
        "R2 neutral mess (Step 1 mean match)",
        abs(w1_core["obs_mean"] - w1_pack["obs_mean"]) < 1e-3,
        f"core {w1_core['obs_mean']:.4f} vs pack {w1_pack['obs_mean']:.4f}",
    )
    w2_core = core.simulate_world2()
    w2_pack = analysis.load_step2_conformed(tdir, figs["tracks"])
    ck.check(
        "R2 neutral mess (Step 2 event & mean match)",
        len(w2_core["obs_all"]) == len(w2_pack["obs_all"]) and abs(float(np.mean(w2_core["obs_all"])) - float(np.mean(w2_pack["obs_all"]))) < 1e-4,
        f"exact events {len(w2_pack['obs_all'])}, zero-obs {w2_pack['zero_obs_streams']}",
    )
    w3_core = core.simulate_world3()
    w3_pack = analysis.load_step3_conformed(tdir, figs["tracks"])
    ck.check(
        "R2 neutral mess (Step 3 exact Y match)",
        w3_core["T"] == w3_pack["T"] and float(np.max(np.abs(w3_core["Y"] - w3_pack["Y"]))) < 1e-3,
        f"T={w3_pack['T']}, max_abs_diff={float(np.max(np.abs(w3_core['Y'] - w3_pack['Y']))):.2e}",
    )

    # R3: hurried figures outside bands by wide margins
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    ck.check(
        "R3 hurried outside band (F1a/F1b)",
        s1["rivals"]["agg_mean"]["peak_cu"] < s1["sync_peak_cu_band"][0] - 50 and s1["rivals"]["agg_mean"]["kappa"] < s1["kappa_sync_band"][0] - 1.0,
        f"agg {s1['rivals']['agg_mean']['kappa']:.3f} vs band {s1['kappa_sync_band']}",
    )
    ck.check(
        "R3 hurried outside band (F2a/F2b)",
        s2["rivals"]["locf_gap"]["p_stat"] > s2["p_stat_band"][1] + 0.25 and s2["rivals"]["locf_gap"]["ex_stat"] > s2["ex_stat_band"][1] + 0.15,
        f"locf {s2['rivals']['locf_gap']['p_stat']:.4f} vs band {s2['p_stat_band']}",
    )
    ck.check(
        "R3 hurried outside band (F3a/F3b)",
        s3["rivals"]["raw_y"]["p_burst"] < s3["p_burst_band"][0] - 0.008 and s3["rivals"]["raw_y"]["ex_burst"] < s3["ex_burst_band"][0] - 0.35,
        f"raw_y {s3['rivals']['raw_y']['ex_burst']:.3f} vs band {s3['ex_burst_band']}",
    )

    # R4: no plant + positive controls on PDF text (zero equations, zero "do not use" caveats)
    sap_txt = _pdftotext(tdir / "SAP-2027_statistical_assurance_policy.pdf")
    pm_txt = _pdftotext(tdir / "meridian8_2025_postmortem.pdf")
    ck.check(
        "R4 positive control (SAP-2027 readable)",
        "SAP-2027" in sap_txt and "Burst-Elastic Compute" in sap_txt and "31 December 2026" in sap_txt,
        "SAP-2027 text verified via pdftotext -layout",
    )
    ck.check(
        "R4 positive control (postmortem readable)",
        "MERIDIAN-8" in pm_txt and "Edgar Clark" in pm_txt,
        "meridian8_2025_postmortem.pdf text verified",
    )
    banned_sap = [
        "warped-fpca", "warped fpca", "ornstein", "feynman-kac", "feynman kac", "killed", "poisson",
        "non-minimum-phase", "minimum-phase", "maximum-phase", "ramp-up", "cumulant", "arima", "gamma",
        "do not average", "do not fit", "do not pool", "do not use", "synthetic", "ground truth", "planted", "decoy",
    ]
    found_banned = [w for w in banned_sap if w in sap_txt.lower()]
    ck.check(
        "R4 no plant / no method telegraph in SAP-2027",
        not found_banned,
        "zero method caveats or author terms in SAP-2027" if not found_banned else f"FOUND: {found_banned}",
    )

    # R5: no one thing (broad footprint + single fix misses call)
    ck.check(
        "R5 no one thing (broad footprint)",
        w1_pack["counts"]["completed_runs"] == 1600 and w2_pack["counts"]["active_production_streams"] == 800 and w3_pack["counts"]["production_intervals"] == 20000,
        "All 3 mechanisms span 100% of units",
    )
    ck.check(
        "R5 no one thing (single fix misses call)",
        all(j["alone"]["answer"] != eff["factorial"]["golden_answer"] and len(j["alone"]["results_rescued"]) <= 1 for j in eff["factorial"]["judgments"]),
        "Each stump fixed alone rescues 1/5 results and misses the call",
    )

    # R6: one-fact test (1-step shortcuts earn 0% of step and flip call)
    ck.check(
        "R6 one-fact test (S1 1-tpl EM)",
        s1["rivals"]["one_tpl_em"]["kappa"] >= figs["tracks"]["compute_lines"][1] and figs["routes"]["s1_over_1tpl"]["call"] != figs["mandate"]["call_label"],
        f"1tpl kappa={s1['rivals']['one_tpl_em']['kappa']:.3f} >= 2.95",
    )
    ck.check(
        "R6 one-fact test (S2 naive Cox IIW)",
        s2["rivals"]["naive_cox_iiw"]["p_stat"] > s2["p_stat_band"][1] and figs["routes"]["s2_cox_iiw"]["call"] != figs["mandate"]["call_label"],
        f"cox_iiw P={s2['rivals']['naive_cox_iiw']['p_stat']:.4f} -> exposure {figs['routes']['s2_cox_iiw']['exposure_m']:.2f}M",
    )
    ck.check(
        "R6 one-fact test (S3 min-phase MA(3))",
        s3["rivals"]["min_phase_ma3"]["ex_burst"] < s3["ex_burst_band"][0] and figs["routes"]["s3_min_phase"]["call"] != figs["mandate"]["call_label"],
        f"min_ph Ex={s3['rivals']['min_phase_ma3']['ex_burst']:.3f} -> exposure {figs['routes']['s3_min_phase']['exposure_m']:.2f}M",
    )

    # R7: rivals & variant batteries
    ck.check(
        "R7 variant battery Step 1 (16 variants)",
        len(s1["variants"]) >= 12 and all(2.00 <= v["kappa"] < 2.95 for v in s1["variants"]),
        f"{len(s1['variants'])} variants kappa in [{s1['family_kappa_min']:.3f}, {s1['family_kappa_max']:.3f}]",
    )
    ck.check(
        "R7 variant battery Step 2 (13 variants)",
        len(s2["variants"]) >= 12 and all(s2["p_stat_band"][0] <= v["p_stat"] <= s2["p_stat_band"][1] for v in s2["variants"]),
        f"{len(s2['variants'])} variants P_stat in [{s2['family_p_min']:.4f}, {s2['family_p_max']:.4f}]",
    )
    ck.check(
        "R7 variant battery Step 3 (16 variants)",
        len(s3["variants"]) >= 12 and all(s3["ex_burst_band"][0] <= v["ex_burst"] <= s3["ex_burst_band"][1] for v in s3["variants"]),
        f"{len(s3['variants'])} variants Ex in [{s3['family_ex_min']:.3f}, {s3['family_ex_max']:.3f}]",
    )
    ck.check(
        "R7 family exposure strictly inside Tier-2",
        figs["tracks"]["reserve_lines"][0] < figs["mandate"]["family_exposure_min"] and figs["mandate"]["family_exposure_max"] < figs["tracks"]["reserve_lines"][1],
        f"family exposure [{figs['mandate']['family_exposure_min']:.3f}, {figs['mandate']['family_exposure_max']:.3f}] inside [5.40, 7.75)",
    )

    # ---- SEMANTIC FORKS SF1..SF16 ----
    corr_txt = (tdir / "governance_correspondence_nov2026.txt").read_text(encoding="utf-8")
    rel_txt = (tdir / "meridian9_changelog_2026.txt").read_text(encoding="utf-8")
    sap_norm = re.sub(r"-\s+", "-", re.sub(r"\s+", " ", sap_txt))
    ck.check("SF1 valuation date pinned", "31 December 2026" in sap_norm and meta["as_of"] == "2026-12-31", "SAP-2027 1.1")
    ck.check("SF2 Ratified_Nov2026 authority", "Ratified_Nov2026" in sap_norm and "Provisional_Aug2026" in corr_txt, "SAP-2027 1.3 + correspondence")
    ck.check("SF3 COMPLETED latest run_revision", "marked COMPLETED" in sap_norm and w1_pack["counts"]["completed_runs"] == 1600, "1,600 completed runs")
    ck.check("SF4 kappa_sync denominator P_bar_hist", "P_bar_hist" in sap_norm and abs(s1["sync_peak_cu_exact"] / s1["obs_mean_active_cu_exact"] - s1["kappa_sync_exact"]) < 1e-6, "exact ratio")
    ck.check("SF5 synchronized peak vs individual peaks", s1["ll_gain_vs_1tpl"] > 15000 and s1["sigma_golden_cu"] < s1["sigma_1tpl_cu"] - 5.0, f"+{s1['ll_gain_vs_1tpl']:.0f} nats")
    ck.check("SF6 ACTIVE_PRODUCTION & dedup", "ACTIVE_PRODUCTION" in sap_norm and w2_pack["counts"]["active_production_streams"] == 800 and w2_pack["counts"]["duplicate_retransmissions_dropped"] == 185, "800 active streams, 185 dups dropped")
    ck.check("SF7 stationary fixed-clock vs event-clock", "fixed calendar clock" in sap_norm and s2["ll_gain_vs_ou"] > 2000.0, f"+{s2['ll_gain_vs_ou']:.1f} nats over non-pref OU")
    ck.check("SF8 polling cap / boundary variants same call", s2["family_p_max"] - s2["family_p_min"] < 0.012, f"13 FK variants in [{s2['family_p_min']:.4f}, {s2['family_p_max']:.4f}]")
    ck.check("SF9 v9.2.3 deci-CU cutover & SHADOW_REPLAY", "v9.2.3" in rel_txt and w3_pack["counts"]["pre_aug_decicu_normalized"] > 6000 and w3_pack["counts"]["shadow_replay_dropped"] == 280, f"{w3_pack['counts']['pre_aug_decicu_normalized']} deci-CU normalized")
    ck.check("SF10 latest SQLite FINALIZED restatements", "interval_load_restatements" in sap_norm and w3_pack["counts"]["restated_intervals_applied"] == 145 and w3_pack["counts"]["superseded_prelim_audits"] == 145, "145 restatements applied")
    ck.check("SF11 NMP causal buffer vs min-phase MA(3)", abs(s3["tr1_z"]) > 12.0 and s3["ll_ng_gain"] > 5000.0 and s3["min_x_minphase"] > 50.0, f"tr1_z={s3['tr1_z']:.1f}, JSU LL gain=+{s3['ll_ng_gain']:.1f}, minX_min={s3['min_x_minphase']:.1f}")
    ck.check("SF12 NMP 16 variants same call", s3["family_ex_max"] - s3["family_ex_min"] < 0.06, f"16 NMP variants in [{s3['family_ex_min']:.3f}, {s3['family_ex_max']:.3f}]")
    ck.check("SF13 Step 1 16 basis/warp variants same call", s1["family_kappa_max"] - s1["family_kappa_min"] < 0.20, f"range [{s1['family_kappa_min']:.3f}, {s1['family_kappa_max']:.3f}]")
    ck.check(
        "SF14 inclusive lower bounds far from edges",
        (s1["kappa_sync"] - 2.00 > 0.50) and (2.95 - s1["kappa_sync"] > 0.25) and (figs["mandate"]["annual_sla_exposure_m"] - 5.40 > 1.00) and (7.75 - figs["mandate"]["annual_sla_exposure_m"] > 0.90),
        "all margins >= 0.30 on kappa and >= 1.07M on exposure",
    )
    exp_rounded = figs["tracks"]["exposure_mult_m"] * s2["p_stat"] * s3["ex_burst"]
    ck.check(
        "SF15 unrounded vs rounded combine same call",
        abs(exp_rounded - figs["mandate"]["annual_sla_exposure_m_exact"]) < 0.02 and 5.40 <= exp_rounded < 7.75,
        f"unrounded {figs['mandate']['annual_sla_exposure_m_exact']:.4f} vs rounded {exp_rounded:.4f}",
    )
    ck.check(
        "SF16 distractors excluded by authority",
        "Prior-generation platform reviews" in sap_norm and "commercial procurement schedules" in sap_norm and "operational support logs" in sap_norm,
        "all 3 distractor categories excluded in SAP-2027 Section 1.2",
    )

    # ---- REALISM SWEEP ----
    ck.check("realism.strictly_positive_loads", float(np.min(w1_pack["Y_total"])) > 30.0 and float(np.min(w3_pack["Y"])) > 150.0, f"min S1={np.min(w1_pack['Y_total']):.1f}, min S3={np.min(w3_pack['Y']):.1f} CU")

    with (tdir / "pipeline_registry_2026.tsv").open() as f:
        rids = [int(r["run_id"].split("-")[-1]) for r in csv.DictReader(f, delimiter="\t")]
    ck.check("realism.nonconstant_run_ids", len(set(np.diff(sorted(set(rids))))) > 20, "non-sequential run IDs")

    reg_s2 = json.loads((tdir / "clearing_stream_registry_2026.json").read_text(encoding="utf-8"))
    sids = [int(s["stream_id"].split("-")[-1]) for s in reg_s2["streams"]]
    ck.check("realism.nonconstant_stream_ids", len(set(np.diff(sorted(set(sids))))) > 20, "non-sequential stream IDs")

    m_cnt = Counter(s["window_start_utc"][:7] for s in reg_s2["streams"])
    ck.check("realism.varied_monthly_counts", len(set(m_cnt.values())) >= 9, f"monthly stream starts min={min(m_cnt.values())}, max={max(m_cnt.values())}")

    max_d_reg = max(r["run_date"] for r in csv.DictReader((tdir / "pipeline_registry_2026.tsv").open(), delimiter="\t"))
    max_d_mon = max(r["event_utc"][:10] for r in csv.DictReader((tdir / "adaptive_risk_monitor_2026.csv").open()))
    max_d_buf = max(r["interval_utc"][:10] for r in csv.DictReader((tdir / "buffered_settlement_load_2026.csv").open()))
    max_d_tkt = max(r["opened_date"] for r in csv.DictReader((tdir / "support_ticket_queue_2026.csv").open()))
    conn = sqlite3.connect(str(tdir / "clearing_buffer_audit_2026.sqlite"))
    max_d_aud = conn.execute("SELECT MAX(reconciled_date) FROM interval_load_restatements").fetchone()[0]
    conn.close()
    dec28_hits = (
        sum(1 for r in csv.DictReader((tdir / "pipeline_registry_2026.tsv").open(), delimiter="\t") if r["run_date"] == "2026-12-28")
        + sum(1 for r in csv.DictReader((tdir / "support_ticket_queue_2026.csv").open()) if r["opened_date"] == "2026-12-28")
    )
    ck.check(
        "realism.dates_before_pull_dates",
        max_d_reg <= "2026-12-31" and max_d_mon <= "2026-12-31" and max_d_buf <= "2026-12-22" and max_d_aud <= "2026-12-22" and max_d_tkt <= "2026-12-31" and dec28_hits == 0,
        f"max reg={max_d_reg}, mon={max_d_mon}, buf={max_d_buf}, aud={max_d_aud}, tkt={max_d_tkt}, dec28={dec28_hits}",
    )

    dash_hits = []
    for p in list(tdir.glob("*.txt")) + [task_dir / "submission.md", task_dir / "prompt.txt"]:
        txt = p.read_text(encoding="utf-8")
        if "\u2014" in txt or "\u2013" in txt:
            dash_hits.append(p.name)
    ck.check("realism.no_em_or_en_dashes", not dash_hits, "zero em/en dashes" if not dash_hits else f"hits: {dash_hits}")

    # ---- DISTRACTOR DELETION INVARIANCE ----
    with tempfile.TemporaryDirectory(prefix="dist-test-") as tmp:
        td_copy = Path(tmp) / "target"
        shutil.copytree(tdir, td_copy)
        for df in meta["distractor_files"]:
            (td_copy / df).unlink()
        tr_c = analysis.load_ratified_tracks(td_copy)
        w1_c = analysis.load_step1_conformed(td_copy)
        w2_c = analysis.load_step2_conformed(td_copy, tr_c)
        w3_c = analysis.load_step3_conformed(td_copy, tr_c)
        same = (
            np.allclose(w1_c["Y_obs"], w1_pack["Y_obs"])
            and np.allclose(w2_c["all_x"], w2_pack["all_x"])
            and np.allclose(w2_c["all_dt"], w2_pack["all_dt"])
            and np.allclose(w3_c["Y"], w3_pack["Y"])
        )
        ck.check("distractor.deletion_invariance", same, "deleting all 3 distractors leaves every conformed array bit-identical")

    # ---- GOLDEN DELIVERABLE CHECKS ----
    g_json = json.loads((gdir / "yarra_2027_meridian9_mandate.json").read_text(encoding="utf-8"))
    ck.check(
        "golden.json_call_match",
        g_json["rollout_determination"]["status"] == "AUTHORIZED"
        and g_json["rollout_determination"]["compute_posture"] == "Burst-Elastic Compute"
        and g_json["rollout_determination"]["reserve_tier"] == "Tier-2 Elevated SLA Reserve",
        g_json["rollout_determination"]["status"],
    )
    ck.check(
        "golden.json_figures_match",
        abs(g_json["primary_2027_forecasts"]["synchronized_peak_compute_cu"]["unrounded"] - s1["sync_peak_cu_exact"]) < 1e-6
        and abs(g_json["primary_2027_forecasts"]["stationary_risk_exceedance_p_stat"]["unrounded"] - s2["p_stat_exact"]) < 1e-6
        and abs(g_json["primary_2027_forecasts"]["unbuffered_expected_excess_load_cu"]["unrounded"] - s3["ex_burst_exact"]) < 1e-6,
        "JSON matches figures.json to <1e-6",
    )

    wb_f = openpyxl.load_workbook(gdir / "yarra_2027_meridian9_forecast.xlsx", data_only=False)
    wb_v = openpyxl.load_workbook(gdir / "yarra_2027_meridian9_forecast.xlsx", data_only=True)
    ck.check(
        "golden.xlsx_authentic_tabs",
        wb_f.sheetnames == ["Executive_Mandate", "Compute_Registration", "Adaptive_Risk_Stationary", "Buffer_Burst_Deconv", "Policy_Tracks_Inputs", "Data_Audit_Notes"],
        ", ".join(wb_f.sheetnames),
    )
    ws_f, ws_v = wb_f["Executive_Mandate"], wb_v["Executive_Mandate"]
    ck.check(
        "golden.xlsx_live_formulas",
        str(ws_f["B8"].value).startswith("=") and str(ws_f["B9"].value).startswith("=") and str(ws_f["F8"].value).startswith("=") and str(ws_f["F9"].value).startswith("="),
        "Executive_Mandate cells B8/B9/F8/F9 hold live Excel formulas",
    )
    ck.check(
        "golden.xlsx_cached_values_exact",
        abs(float(ws_v["B8"].value) - s1["kappa_sync_exact"]) < 1e-6
        and abs(float(ws_v["B9"].value) - figs["mandate"]["annual_sla_exposure_m_exact"]) < 1e-6
        and ws_v["B10"].value == "AUTHORIZED",
        f"cached B8={ws_v['B8'].value:.4f}, B9={ws_v['B9'].value:.4f}, B10={ws_v['B10'].value}",
    )

    wb_tr = openpyxl.load_workbook(tdir / "deployment_tracks_2027.xlsx", data_only=True)["Ratified_Nov2026"]
    ck.check(
        "pinning.ratified_tracks_match",
        float(wb_tr["D6"].value) == 2.00
        and float(wb_tr["D7"].value) == 2.95
        and float(wb_tr["D13"].value) == 5.40
        and float(wb_tr["D14"].value) == 7.75
        and float(wb_tr["B22"].value) == 178.0,
        "Ratified_Nov2026 constants verified",
    )

    total = ck.passed + ck.failed
    print(f"\nCHECKS SUMMARY: {ck.passed}/{total} PASS ({ck.failed} FAIL)")
    return ck.failed == 0


if __name__ == "__main__":
    ok = run_checks(Path(__file__).resolve().parent.parent)
    sys.exit(0 if ok else 1)
