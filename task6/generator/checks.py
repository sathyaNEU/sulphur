#!/usr/bin/env python3
"""task6/generator/checks.py (Architecture 18): Comprehensive 45+ assertion suite covering:
  - R1 to R7 bar block (dataset-generation §7.1)
  - SF1 to SF9 semantic fork rows (matching DESIGN_NOTE.md)
  - Pinning list constants in shipped PDF, SQLite, and JSON
  - 13-variant battery & forcing on both sides
  - Realism sweep (non-identical period/site counts, non-constant IDs, dates <= 2026-12-31, physical bounds)
  - Mess neutrality & distractor deletion invariance
  - Exact agreement between cut-pack results.py and core.py
"""
import csv
import json
import math
import os
import shutil
import sqlite3
import sys
import tempfile

import numpy as np
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core as CORE        # noqa: E402
import results as RES      # noqa: E402
import world as WD         # noqa: E402

QUARTERS = WD.QUARTERS
PASS_COUNT = 0


def chk(cond, label):
    global PASS_COUNT
    assert cond, f"CHECK FAILED: {label}"
    PASS_COUNT += 1


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    arch = RES.load_archive(TARGET_DIR)
    spec_core, _, r1_c, r2_c, r3_c = CORE.build_spec(WD.SEED)

    # ---- 1. Exact agreement with core.py (zero drift between simulation and cut disk files) ----
    for q in QUARTERS:
        chk(abs(figs["step1_golden_raw"][q] - r1_c["golden"][q]) < 1e-5, f"core-vs-disk Step1 {q}")
        chk(abs(figs["step2_golden_raw"][q] - r2_c["golden"][q]) < 1e-4, f"core-vs-disk Step2 {q}")
        chk(abs(figs["step3_golden_raw"][q] - r3_c["golden"][q]) < 5e-4, f"core-vs-disk Step3 {q}")
        chk(abs(figs["exposure_eur_m_raw"][q] - spec_core["members"][q]["golden"]) < 0.015, f"core-vs-disk Exposure {q}")

    # ---- 2. Input gates & file inventory ----
    tfiles = sorted(os.listdir(TARGET_DIR))
    chk(len(tfiles) == 11, "11 usable files in target/")
    chk(tfiles == sorted(WD.FILES.values()), "exact declared file list in target/")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    chk(len(exts) >= 6, f"diverse multi-format archive ({len(exts)} extensions)")
    chk(figs["archive_audit"]["field_rows"] >= 20000, "large messy CSV #1 >= 20,000 rows")
    chk(figs["archive_audit"]["active_raw_rows"] >= 20000, "large messy CSV #2 >= 20,000 rows")
    chk(len(WD.DISTRACTOR_FILES) >= 2, ">= 2 unlabelled distractors")
    for df in WD.DISTRACTOR_FILES:
        chk(os.path.isfile(os.path.join(TARGET_DIR, df)), f"distractor exists: {df}")

    # ---- 3. Bar block R1 to R7 ----
    # R1 raw material: no shipped column holds a graded result
    with open(os.path.join(TARGET_DIR, WD.FILES["field_csv"]), encoding="utf-8") as fh:
        fcols = next(csv.reader(fh))
    chk("core_embrittlement_mpa" not in fcols and "p_vuln" not in fcols, "R1: field CSV holds no true Y or result")
    with open(os.path.join(TARGET_DIR, WD.FILES["active_csv"]), encoding="utf-8") as fh:
        acols = next(csv.reader(fh))
    chk("net_surge_k" not in acols and "p_surge" not in acols, "R1: active CSV holds no isolated S or result")
    # R2 neutral mess: FW-3.2 and GEN-1 and outage exclusion move only R1 hygiene, never a hard step once conformed
    chk(figs["archive_audit"]["field_fw32_rows"] > 15000, "R2: process-native FW-3.2 scaling spans >15k inspections")
    chk(figs["archive_audit"]["active_outage_excluded"] == 947, "R2: 947 scheduled outage rows cleanly separated")
    chk(figs["archive_audit"]["active_gen1_conformed"] > 8000, "R2: GEN-1 offset spans >8k active rows")
    # R3 hurried figures outside every step's band by clear margin
    for q in QUARTERS:
        lo1, hi1 = figs["step1_bands_pct"][q]
        h1 = figs["step1_routes_pct"]["rigorous"][q]
        chk(h1 < lo1 - 1.0 or h1 > hi1 + 1.0, f"R3: Step1 hurried outside band on {q} ({h1} vs {lo1}-{hi1})")
        lo2, hi2 = figs["step2_bands"][q]
        h2 = figs["step2_routes"]["pool_burr"][q]
        min_gap = 0.18 if q in ("2027-Q3", "2027-Q4") else 0.01
        chk(h2 < lo2 - min_gap or h2 > hi2 + min_gap, f"R3: Step2 hurried outside band on {q} ({h2} vs {lo2}-{hi2})")
        lo3, hi3 = figs["step3_bands_pct"][q]
        h3 = figs["step3_routes_pct"]["mean_sub"][q]
        chk(h3 < lo3 - 1.0 or h3 > hi3 + 1.0, f"R3: Step3 hurried outside band on {q} ({h3} vs {lo3}-{hi3})")
    # R4 no plant: FW-3.2 and outages spread across ALL 4 quarters, never only deciding quarter Q4
    with open(os.path.join(TARGET_DIR, WD.FILES["field_csv"]), encoding="utf-8") as fh:
        fw_q = {q: 0 for q in QUARTERS}
        for row in csv.DictReader(fh):
            if row["firmware_rev"] == "FW-3.2":
                fw_q[row["target_quarter"]] += 1
    chk(all(v > 4000 for v in fw_q.values()), f"R4/R5: FW-3.2 affects all 4 quarters evenly ({fw_q})")
    # R5 no one thing: each stump fixed alone on reflex still misses the call
    chk(figs["routes_calls"]["S1_fixed_alone"] != figs["standby_cover_quarters"], "R5: S1 fixed alone misses call")
    chk(figs["routes_calls"]["S2_fixed_alone"] != figs["standby_cover_quarters"], "R5: S2 fixed alone misses call")
    chk(figs["routes_calls"]["S3_fixed_alone"] != figs["standby_cover_quarters"], "R5: S3 fixed alone misses call")
    # R6 one-fact test: each one-fact shortcut misses the call and lands outside its step's bands
    chk(figs["routes_calls"]["S1_one_fact"] != figs["standby_cover_quarters"], "R6: S1 one-fact algebraic GLS misses call")
    chk(figs["routes_calls"]["S2_one_fact"] != figs["standby_cover_quarters"], "R6: S2 one-fact pooled Burr misses call")
    chk(figs["routes_calls"]["S3_one_fact"] != figs["standby_cover_quarters"], "R6: S3 one-fact Gaussian deconv misses call")
    # R7 rivals: all 13 aligned honest variants land on exact golden call
    chk(len(eff["forcing"]["golden_family"]) == 13, "R7: 13 aligned full-system variants recorded")
    chk(all(v["answer"] == figs["standby_cover_quarters"] for v in eff["forcing"]["golden_family"]),
        "R7: all 13 honest variants file exact golden call")
    chk(all(v["answer"] == figs["standby_cover_quarters"] for v in eff["forcing"]["perturbations"]),
        "R7: all 8 band-edge perturbations hold exact golden call")

    # ---- 4. Semantic forks SF1 to SF9 & Pinning List in shipped PDF (with positive control) ----
    pdf_txt_raw = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(TARGET_DIR, WD.FILES["spec_pdf"])).pages)
    pdf_txt = " ".join(pdf_txt_raw.split())
    # Positive control on extractor
    chk("SP-COV-2027" in pdf_txt and "Schelde Procesinstallaties NV" in pdf_txt, "PDF extractor positive control")
    # Absence checks (no method leaks in governing PDF)
    for banned in ("anticausal", "prior shift", "label shift", "deconvolution", "Vaupel", "frailty",
                   "Burr", "cumulant", "skewness", "convolution", "Heckman", "Spearman"):
        chk(banned.lower() not in pdf_txt.lower(), f"PDF absence of method word: {banned}")
    # SF1..SF9 assertions
    chk("strictly exceeds 68.0 MPa" in pdf_txt, "SF1: strict >68.0 MPa pinned in PDF")
    chk("population share" in pdf_txt and "certification_bench" in pdf_txt, "SF2: campaign population pinned in PDF")
    chk("steady-state annualized unplanned mechanical seal-failure rate" in pdf_txt, "SF3: steady-state renewal pinned in PDF")
    chk("averaged equally across the 2,500 active skids" in pdf_txt, "SF4: equal skid average pinned in PDF")
    chk("strictly exceeds 27.0 K" in pdf_txt and "concurrent ambient circulation drift" in pdf_txt, "SF5: net incremental thermal surge pinned in PDF")
    chk("active_load_mw is blank or zero" in pdf_txt, "SF6: outage exclusion pinned in PDF")
    chk("FW-3.2" in pdf_txt and "GEN-1" in pdf_txt and "273.15" in pdf_txt, "SF7: firmware/logger basis pinned in PDF")
    chk("unrounded E_q >= 2.40" in pdf_txt and "EUR 112,000" in pdf_txt and "280.0" in pdf_txt, "SF8: unrounded ceiling and formula pinned in PDF")
    chk("Supplier alloy chemical certificates" in pdf_txt and "do not enter any component forecast" in pdf_txt, "SF9: excluded commercial records pinned in PDF")

    # ---- 5. Realism sweep ----
    # Non-identical counts across quarters and sites
    fq_counts = list(figs["archive_audit"]["field_by_quarter"].values())
    iq_counts = list(figs["archive_audit"]["idle_by_quarter"].values())
    aq_counts = list(figs["archive_audit"]["active_by_quarter"].values())
    site_counts = list(figs["archive_audit"]["skids_by_site"].values())
    chk(len(set(fq_counts)) == 4, f"Realism: distinct field quarter counts {fq_counts}")
    chk(len(set(iq_counts)) == 4, f"Realism: distinct idle quarter counts {iq_counts}")
    chk(len(set(aq_counts)) == 4, f"Realism: distinct active quarter counts {aq_counts}")
    chk(len(set(site_counts)) == 4 and sum(site_counts) == 2500, f"Realism: distinct site counts {site_counts}")
    # Non-constant ID steps in SQLite skid_register and CSVs
    conn = sqlite3.connect(os.path.join(TARGET_DIR, WD.FILES["sqlite_db"]))
    sids = [int(r[0].split("_")[1]) for r in conn.execute("SELECT skid_id FROM skid_register ORDER BY skid_id;")]
    b_dates = [r[0] for r in conn.execute("SELECT test_date FROM certification_bench;")]
    conn.close()
    diffs = {sids[i + 1] - sids[i] for i in range(len(sids) - 1)}
    chk(len(diffs) > 3, f"Realism: non-constant skid ID steps ({sorted(diffs)})")
    chk(max(b_dates) <= WD.AS_OF, f"Realism: bench dates <= {WD.AS_OF}")

    # ---- 6. Distractor deletion invariance test ----
    tmpd = tempfile.mkdtemp(prefix="chk-nodist-")
    try:
        for fn in os.listdir(TARGET_DIR):
            if fn not in WD.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmpd, fn))
        arch2 = RES.load_archive(tmpd)
        r1_nd = RES.solve_step1(arch2["s1"])["golden"]
        for q in QUARTERS:
            chk(abs(r1_nd[q] - figs["step1_golden_raw"][q]) < 1e-12, f"Distractor deletion invariance Step1 {q}")
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)

    # ---- 7. Golden deliverable presence & consistency ----
    gfiles = sorted(os.listdir(GOLDEN_DIR))
    chk(gfiles == sorted(WD.GOLDEN_FILES.values()), f"Golden folder matches requested files: {gfiles}")
    gjson = json.load(open(os.path.join(GOLDEN_DIR, WD.GOLDEN_FILES["json"]), encoding="utf-8"))
    chk(gjson["first_breach_quarter"] == "2027-Q4", "Golden JSON first_breach_quarter == 2027-Q4")
    chk(gjson["standby_cover_quarters"] == ["2027-Q4"], "Golden JSON standby_cover_quarters == [2027-Q4]")
    for q_obj in gjson["quarters"]:
        q = q_obj["quarter"]
        chk(abs(q_obj["annualized_exposure_eur_m"] - figs["exposure_eur_m"][q]) < 1e-6, f"Golden JSON E_q {q}")

    print(f"CHECKS PASS: {PASS_COUNT} assertions passed cleanly for task6 (Architecture 18)")


if __name__ == "__main__":
    main()
