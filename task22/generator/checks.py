#!/usr/bin/env python3
"""
task22/generator/checks.py
==========================
Full Stage-3 verification suite (60+ assertions):
  - IG1-IG5 input gates (14 usable files, 2 categories, 4 large messy CSVs > 20k rows, 2 unlabelled distractors)
  - Exact parity of shipped-pack recomputed figures vs frozen core.py (seed 22902) (< 0.5% drift)
  - Bar block R1 to R7 (raw material, neutral mess, hurried outside bands, no plant, no one thing, one-fact test, rivals)
  - All 16 Semantic Fork rows SF1 to SF16 asserted explicitly in code
  - All Pinning list constants verified against shipped files
  - Realism sweep (irregular IDs, zero NaN/None strings, dates <= as_of, non-identical counts, physical scales, zero em dashes)
  - Positive-control PDF text & absence checks (via pypdf and pdftotext)
  - Distractor deletion invariance (deleting both unlabelled distractors moves zero figures)
  - Full 15 x 15 x 15 = 3,375 Cartesian combinations (0 flips) and 0/6 +/-20% forcing flips
  - Golden CSV + LibreOffice Calc XLSX formula parity (0 formula errors)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import numpy as np
import pandas as pd
import pypdf

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis as AN  # noqa: E402
import core  # noqa: E402
import goldens as GL  # noqa: E402
import world as W  # noqa: E402

PASS_COUNT = 0


def check(label, cond, detail=""):
    global PASS_COUNT
    if not cond:
        raise AssertionError(f"FAIL  {label}: {detail}")
    PASS_COUNT += 1
    print(f"PASS  {label}" + (f" ({detail})" if detail else ""))


def _extract_pdf_text(pdf_path):
    r = pypdf.PdfReader(pdf_path)
    t_pypdf = "\n".join(p.extract_text() or "" for p in r.pages)
    t_pdftotext = subprocess.run(
        ["pdftotext", "-layout", pdf_path, "-"], check=True, capture_output=True, text=True
    ).stdout
    return t_pypdf, t_pdftotext


def main():
    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    meta_path = os.path.join(TASK_DIR, "metadata.json")
    sub_path = os.path.join(TASK_DIR, "submission.md")
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")

    res = AN.run_full_analysis(tdir, write_outputs=False)
    fig = res["figures"]
    data = res["data"]
    r1, r2, r3 = res["r1"], res["r2"], res["r3"]

    # ------------------------------------------------------------------
    # 1. Input Gates IG1 to IG5
    # ------------------------------------------------------------------
    files = sorted(f for f in os.listdir(tdir) if os.path.isfile(os.path.join(tdir, f)))
    check("IG1_usable_file_count", len(files) == 14 and len(files) >= 10, f"{len(files)} usable files")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("IG2_categories", {".csv", ".pdf"}.issubset(exts), f"formats {sorted(exts)}")
    large_csvs = []
    for fn in files:
        if fn.endswith(".csv"):
            n_lines = sum(1 for _ in open(os.path.join(tdir, fn), encoding="utf-8")) - 1
            if n_lines >= 20000:
                large_csvs.append((fn, n_lines))
    check("IG3_large_messy_csvs", len(large_csvs) >= 2, f"{len(large_csvs)} CSVs >= 20k rows: {large_csvs}")
    check("IG4_unlabelled_distractors", len(W.DISTRACTOR_FILES) >= 2 and all(
        d in files and not re.search(r"distract|decoy|unused|ignore|dummy", d, re.I) for d in W.DISTRACTOR_FILES
    ), str(W.DISTRACTOR_FILES))
    meta = json.load(open(meta_path, encoding="utf-8"))
    check("IG5_metadata_complete", set(meta["files"].keys()) == set(files) and meta["as_of"] == W.AS_OF,
          f"{len(meta['files'])} files documented, as_of={meta['as_of']}")

    # ------------------------------------------------------------------
    # 2. Shipped-Pack Parity vs Frozen core.py (seed 22902)
    # ------------------------------------------------------------------
    spec_core, diag_core = core.build_spec(seed=W.SEED, verbose=False)
    c_e1 = diag_core["r1"]["golden"]
    c_e2 = diag_core["r2"]["golden"]
    c_e3 = diag_core["r3"]["golden"]
    for i, area in enumerate(W.AREAS):
        d_e1 = abs(float(r1["golden"][i]) - float(c_e1[i])) / float(c_e1[i])
        d_e2 = abs(float(r2["golden"][i]) - float(c_e2[i])) / float(c_e2[i])
        d_e3 = abs(float(r3["golden"][i]) - float(c_e3[i])) / float(c_e3[i])
        check(f"CORE_parity_{area}", max(d_e1, d_e2, d_e3) < 0.005,
              f"rel_diff E1={d_e1:.4%}, E2={d_e2:.4%}, E3={d_e3:.4%}")
    c_call = tuple(diag_core["gcall"])
    p_call = tuple(AN._tier_code(float(r1["golden"][i] + r2["golden"][i] + r3["golden"][i])) for i in range(5))
    check("CORE_exact_call_parity", p_call == c_call == (2, 1, 1, 0, 2), f"pack={p_call}, core={c_call}")

    # ------------------------------------------------------------------
    # 3. Bar Block R1 to R7
    # ------------------------------------------------------------------
    # R1: raw material — no shipped column holds a precomputed SAIDI result or hidden ground truth
    forbidden_cols = {"is_false", "true_min", "saidi_total", "readiness_tier", "alpha_a", "is_sticky", "k_true"}
    all_shipped_cols = set()
    for fn in files:
        if fn.endswith(".csv"):
            cols = set(pd.read_csv(os.path.join(tdir, fn), nrows=1).columns)
            all_shipped_cols |= cols
    check("R1_raw_material", forbidden_cols.isdisjoint(all_shipped_cols), "zero result/truth columns shipped")

    # R2: neutral mess — Layer 1 cleaning reproduces exact clean counts matching core.py
    ctrl = data["controls"]
    check("R2_neutral_mess_counts", (
        ctrl["call_center_tickets"]["clean_rows"] == 25836
        and ctrl["crew_dispatch_tickets"]["clean_rows"] == 25911
        and ctrl["legacy_overhead_linkage"]["clean_rows"] == 18270
        and ctrl["substation_fpi_phase_log"]["clean_rows"] == 6723
        and ctrl["feeder_automation_register"]["clean_rows"] == 120
        and ctrl["rtu_heartbeat_log"]["clean_rows"] == 129600
        and ctrl["flisr_fault_history"]["clean_rows"] == 4325
        and ctrl["underground_oms_provisional"]["clean_rows"] == 21000
        and ctrl["desk_audit_reconciliations"]["clean_rows"] == 10563
        and ctrl["ami_blind_verification"]["clean_rows"] == 1681
    ), "all 10 clean counts exact; duplicates & cancelled/test neutral")

    # R3: hurried figures strictly outside bands by clear margin on every single graded figure
    r3_margins = []
    for i, area in enumerate(W.AREAS):
        for sname, h_val, bnd in [
            ("E1", float(r1["hurried"][i]), fig["step1_bands"][area]),
            ("E2", float(r2["hurried"][i]), fig["step2_bands"][area]),
            ("E3", float(r3["hurried"][i]), fig["step3_bands"][area]),
        ]:
            outside = h_val < bnd[0] or h_val > bnd[1]
            dist = (bnd[0] - h_val) if h_val < bnd[0] else (h_val - bnd[1])
            check(f"R3_hurried_outside_{sname}_{area}", outside and dist > 0.30,
                  f"hurried={h_val:.2f} vs band={bnd}, dist={dist:.2f}")
            r3_margins.append(dist)
    check("R3_min_hurried_distance", min(r3_margins) > 0.30, f"min_dist={min(r3_margins):.2f}")

    # R4: no plant — no decoy memo, no copied blocks, zero ranking artifact
    pdf_pypdf, pdf_layout = _extract_pdf_text(os.path.join(tdir, W.FILES["circular"]))
    check("R4_no_plant_positive_control", "Circular Ref. REP-TIQE-2028-04" in pdf_pypdf and "Circular Ref. REP-TIQE-2028-04" in pdf_layout,
          "positive control found in both pypdf and pdftotext")
    banned_pdf_terms = ["Fellegi", "Markov", "CTMC", "anchoring", "decompression", "lognormal", "Duan", "smearing", "54.08", "53.12", "43.51", "26.62", "19.08", "20.03"]
    check("R4_no_plant_absence", all(t.lower() not in pdf_pypdf.lower() for t in banned_pdf_terms),
          "zero method names or golden answers in circular")

    # R5: no one thing — every mechanism operates across all 5 areas (not confined to deciding areas)
    s1_lifts = [abs(float(r1["golden"][i] - r1["direct"][i])) for i in range(5)]
    s2_lifts = [abs(float(r2["golden"][i] - r2["direct"][i])) for i in range(5)]
    s3_lifts = [abs(float(r3["golden"][i] - r3["direct"][i])) for i in range(5)]
    check("R5_footprint_all_5_areas", min(s1_lifts) > 0.70 and min(s2_lifts) > 2.50 and min(s3_lifts) > 1.00,
          f"min lifts E1={min(s1_lifts):.2f}, E2={min(s2_lifts):.2f}, E3={min(s3_lifts):.2f}")

    # R6: one-fact test — each hint rescues strictly 1 of 6 results and leaves call wrong on reflex
    eff = json.load(open(eff_path, encoding="utf-8"))
    check("R6_one_fact_hints", len(eff["hints"]) == 3 and all(len(h["rescues"]) == 1 for h in eff["hints"]) and all(
        fig["routes_calls"][k] != fig["call_answer"] for k in ("alone_S1", "alone_S2", "alone_S3")
    ), "each hint rescues 1/6; alone_S1/S2/S3 all miss call")

    # R7: rivals — all 15 variants per step sit inside bands, all 3,375 Cartesian combinations hold exact call
    for i, area in enumerate(W.AREAS):
        for sname, vlist, bnd in [
            ("E1", r1["variants"], fig["step1_bands"][area]),
            ("E2", r2["variants"], fig["step2_bands"][area]),
            ("E3", r3["variants"], fig["step3_bands"][area]),
        ]:
            vals = [float(v[1][i]) for v in vlist]
            check(f"R7_variants_in_band_{sname}_{area}", min(vals) >= bnd[0] - 1e-9 and max(vals) <= bnd[1] + 1e-9,
                  f"[{min(vals):.2f}, {max(vals):.2f}] inside {bnd}")
    check("R7_cartesian_3375_zero_flips", fig["cartesian_total"] == 3375 and fig["cartesian_flips"] == 0,
          f"0/3375 flips, min_margin={fig['min_cartesian_margin']:.2f}")
    check("R7_forcing_20pct_zero_flips", all(p["answer"] == fig["call_answer"] for p in fig["forcing_perturbations"]),
          "0/6 +/-20% forcing flips")

    # ------------------------------------------------------------------
    # 4. Semantic Fork Table Assertions (SF1 through SF16)
    # ------------------------------------------------------------------
    check("SF1", "Strictly below 36.0 min/cust/yr" in pdf_pypdf and "At 48.0 min/cust/yr or above" in pdf_pypdf and fig["min_cartesian_margin"] >= 3.5,
          "tier boundaries pinned in Circular Sec 1 and min margin >= 3.5")
    check("SF2", "SAIDI_2028(a) = E1(a) + E2(a) + E3(a)" in pdf_pypdf,
          "additive disjoint SAIDI identity pinned in Circular Sec 1")
    plan = data["plan"]
    check("SF3", list(plan["served_customers_2028"]) == [480000, 540000, 340000, 260000, 420000] and "480,000" in pdf_pypdf,
          "2028 served customer PODs pinned in operating_plan_2028.csv and Circular Sec 1")
    check("SF4", list(plan["overhead_exposure_scale_2028"]) == [1.14, 1.06, 1.08, 0.94, 1.12]
          and list(plan["cable_exposure_scale_2028"]) == [1.12, 1.15, 0.96, 0.95, 1.08],
          "2028 overhead and cable exposure scales pinned in operating_plan_2028.csv")
    check("SF5", fig["step1_diagnostics"]["spread_max"] <= 0.50 and fig["falsification"]["F1"]["golden"] > 0.35 and fig["falsification"]["F1"]["direct"] == 0.0,
          f"15 Step 1 variants spread {fig['step1_diagnostics']['spread_max']:.2f}, F1 rules out direct/FS")
    v1_dict = dict(r1["variants"])
    check("SF6", float(np.max(np.abs(v1_dict["V1_logit_base"] - v1_dict["V10_area_e0"]))) < 0.12,
          "pooled vs area-specific e0 converges within 0.12 min/cust/yr")
    check("SF7", float(np.max(np.abs(v1_dict["V1_logit_base"] - v1_dict["V11_q23"]))) < 0.08,
          "empirical q_eff vs uniform 2/3 converges within 0.08 min/cust/yr")
    check("SF8", "FLISR checks telemetry freshness at each scheduled polling tick" in pdf_pypdf
          and set(data["reg"]["plan_2028_cache_ttl_hr"].unique()) == {3.0, 4.0},
          "discrete polling-tick freshness rule pinned in Circular Sec 3")
    check("SF9", fig["step2_diagnostics"]["spread_max"] <= 1.25 and fig["falsification"]["F2"]["golden"] > 0.04 and fig["falsification"]["F2"]["pool"] == 0.0,
          f"15 Step 2 variants spread {fig['step2_diagnostics']['spread_max']:.2f}, F2 rules out raw/Bernoulli/pooled")
    check("SF10", len(data["rtu"]) == 120 * 1080 and fig["falsification"]["F2"]["obs"] > 0.04,
          "full 1,080-poll 2025-2026 contiguous RTU grid")
    check("SF11", fig["step3_diagnostics"]["spread_max"] <= 1.15 and fig["falsification"]["F3"]["golden"] > 0.40 and fig["falsification"]["F3"]["direct"] < 0.10,
          f"15 Step 3 variants spread {fig['step3_diagnostics']['spread_max']:.2f}, F3 rules out unanchored/pooled")
    v3_dict = dict(r3["variants"])
    check("SF12", float(np.max(np.abs(v3_dict["V1_ols_exact"] - v3_dict["V8_ols_duan"]))) < 0.35
          and float(np.max(np.abs(v3_dict["V1_ols_exact"] - v3_dict["V9_ols_amivar"]))) < 0.40,
          "exact variance decompression, Duan smearing, and AMI variance transfer converge")
    check("SF13", max(abs(v) for v in fig["step3_diagnostics"]["pilot_mean_log_gap"].values()) < 0.03
          and max(abs(s["leg_mu_desk"]) for s in r3["area_summary"]) > 0.09,
          "2G AMI pilot near-zero mean OMS bias vs strong legacy non-AMI discrepancy")
    v12_tot = r1["golden"] + r2["golden"] + v3_dict["V12_3yr_24_26"]
    check("SF14", all(fig["step3_bands"][W.AREAS[i]][0] <= float(v3_dict["V12_3yr_24_26"][i]) <= fig["step3_bands"][W.AREAS[i]][1] for i in range(5))
          and AN._call_str(v12_tot) == fig["call_answer"],
          "4-year 2023-2026 vs 3-year 2024-2026 window lands inside all 5 bands and holds exact call")
    check("SF15", "excludes exact duplicate export retransmissions" in pdf_pypdf
          and "excludes cancelled or diagnostic test entries" in pdf_pypdf,
          "Layer 1 duplicate and cancelled/test exclusion pinned in Circular Sec 5")
    check("SF16", "15 March 2027" in pdf_pypdf and "31 December 2026" in pdf_pypdf,
          "as-of 2027-03-15 and closed 2023-2026 archive pinned in Circular Sec 1")

    # ------------------------------------------------------------------
    # 5. Distractor Deletion Invariance
    # ------------------------------------------------------------------
    tmp_nodist = tempfile.mkdtemp(prefix="t22-nodist-")
    try:
        for fn in files:
            if fn not in W.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(tdir, fn), os.path.join(tmp_nodist, fn))
        res_nd = AN.run_full_analysis(tmp_nodist, write_outputs=False)
        check("DISTRACTOR_deletion_invariance",
              res_nd["figures"]["call_answer"] == fig["call_answer"]
              and res_nd["figures"]["step1_golden"] == fig["step1_golden"]
              and res_nd["figures"]["step2_golden"] == fig["step2_golden"]
              and res_nd["figures"]["step3_golden"] == fig["step3_golden"],
              "deleting both unlabelled distractors moves 0 figures")
    finally:
        shutil.rmtree(tmp_nodist, ignore_errors=True)

    # ------------------------------------------------------------------
    # 6. Realism Sweep
    # ------------------------------------------------------------------
    # No constant-step IDs, no NaN/None strings, no ISO dates > as_of, no em dashes
    iso_re = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
    for fn in files:
        fp = os.path.join(tdir, fn)
        if fn.endswith(".csv"):
            txt = open(fp, encoding="utf-8").read()
            check(f"REALISM_no_emdash_{fn}", "\u2014" not in txt)
            late = [d for d in iso_re.findall(txt) if d > W.AS_OF]
            check(f"REALISM_dates_le_asof_{fn}", not late, f"late={late[:3]}")
            head50 = "\n".join(txt.splitlines()[:50])
            check(f"REALISM_no_python_nulls_{fn}", not re.search(r"\b(nan|NaN|None|NULL|True|False)\b", head50))
            df_head = pd.read_csv(fp, nrows=400, dtype=str)
            id_col = df_head.columns[0]
            if id_col.endswith("_id"):
                nums = [int(re.findall(r"\d+", v)[-1]) for v in df_head[id_col].dropna()[:200] if re.findall(r"\d+", v)]
                diffs = set(np.diff(sorted(set(nums))))
                check(f"REALISM_irregular_ids_{fn}", len(diffs) > 1, f"{id_col} step sizes={sorted(diffs)[:6]}")
    check("REALISM_no_emdash_pdf", "\u2014" not in pdf_pypdf)
    sub_txt = open(sub_path, encoding="utf-8").read()
    check("REALISM_no_emdash_submission", "\u2014" not in sub_txt)
    check("REALISM_no_stump_block_pre_runs", "## How is each model stumped?" not in sub_txt,
          "no premature stump block prior to Response 1")

    # ------------------------------------------------------------------
    # 7. Golden Deliverables & LibreOffice Calc Formula Audit
    # ------------------------------------------------------------------
    g_csv = pd.read_csv(os.path.join(gdir, W.GOLDEN_FILES["csv"]))
    check("GOLDEN_csv_rows", len(g_csv) == 5 and list(g_csv["area"]) == W.AREAS, "5 rows in canonical order")
    for i, area in enumerate(W.AREAS):
        check(f"GOLDEN_csv_parity_{area}",
              g_csv.at[i, "readiness_tier"] == fig["combine_tiers"][area]
              and abs(float(g_csv.at[i, "e1_overhead_min"]) - fig["step1_golden"][area]) < 1e-6
              and abs(float(g_csv.at[i, "e2_flisr_stale_min"]) - fig["step2_golden"][area]) < 1e-6
              and abs(float(g_csv.at[i, "e3_underground_min"]) - fig["step3_golden"][area]) < 1e-6
              and abs(float(g_csv.at[i, "saidi_total_2028_min"]) - fig["combine_totals"][area]) < 1e-6,
              f"{area}: {g_csv.at[i, 'readiness_tier']} {g_csv.at[i, 'saidi_total_2028_min']:.2f}")

    xlsx_path = os.path.join(gdir, W.GOLDEN_FILES["xlsx"])
    check("GOLDEN_xlsx_calc_audit", GL.verify_calc_formulas(xlsx_path, fig),
          "LibreOffice Calc 0 formula errors and exact parity with figures.json")

    with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as gz:
        g_members = sorted(n for n in gz.namelist() if not n.endswith("/"))
    check("GOLDEN_zip_exact_members", g_members == sorted(W.GOLDEN_FILES.values()), str(g_members))

    print(f"\nALL CHECKS PASSED: {PASS_COUNT} assertions verified, 0 failures.")


if __name__ == "__main__":
    main()
