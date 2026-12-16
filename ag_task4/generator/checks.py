#!/usr/bin/env python3
"""Comprehensive Stage 3 mechanical verification suite for ag_task4 (architecture v3).

Asserts 50+ checks covering:
  - Bar block R1 through R7 (dataset-generation 7.1)
  - All 10 Semantic Fork Table rows SF1 through SF10 (with positive controls)
  - Exact agreement between cut pack estimates and core.py frozen core
  - Pinning list constants, input gates, realism sweep, distractor deletion invariance
  - Golden deliverable & submission.md cross-format numerical consistency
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
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402
import sim  # noqa: E402


def _pdftotext(pdf_path):
    r = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def run_checks():
    passed = []

    def check(label, cond, detail=""):
        assert cond, f"FAIL [{label}]: {detail}"
        passed.append(label)

    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        figs = json.load(fh)
    with open(os.path.join(HERE, "effort.json"), encoding="utf-8") as fh:
        eff = json.load(fh)
    with open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prompt_txt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()

    pack = analysis.load_pack(TARGET_DIR)
    world = sim.simulate_all()
    fw_txt = re.sub(r"-\s+", "-", re.sub(r"\s+", " ", _pdftotext(os.path.join(TARGET_DIR, "rsmsa_deltalijn_spatial_planning_framework.pdf"))))
    cap_txt = re.sub(r"-\s+", "-", re.sub(r"\s+", " ", _pdftotext(os.path.join(TARGET_DIR, "rsmsa_corridor_capacity_report.pdf"))))

    # --- Positive controls for PDF extraction (dataset-generation 11) ---
    check("PDF_POS_CTRL_1", "Plan P2-Standard" in fw_txt and "RSMSA-DL-2026-01" in fw_txt, "Charter text missing")
    check("PDF_POS_CTRL_2", "RSMSA-NET-2025-14" in cap_txt and "Outer Polder" in cap_txt, "Capacity report text missing")

    # --- Anti-leak absence checks in shipped PDFs (with positive controls above) ---
    banned_pdf = [
        "Independence of Irrelevant Alternatives", "mixed logit", "mixed-logit", "random coefficient",
        "random-coefficient", "latent class", "latent-class", "Alonso",
        "upper envelope", "cross-hauling", "Flegg", "Jacobian", "precision-matrix", "FIML",
        "46.58", "222.7", "1.488", "28.78", "1,036",
    ]
    for tok in banned_pdf:
        check(f"NO_LEAK_PDF:{tok}", tok.lower() not in fw_txt.lower() and tok.lower() not in cap_txt.lower(),
              f"Leak token {tok!r} found in PDF")

    # --- PDF page cleanliness (no ugly overflow to extra pages) ---
    def _pdf_pages(p):
        out = subprocess.run(["pdfinfo", p], capture_output=True, text=True, check=True).stdout
        m = re.search(r"Pages:\s+(\d+)", out)
        return int(m.group(1)) if m else -1
    fw_pages = _pdf_pages(os.path.join(TARGET_DIR, "rsmsa_deltalijn_spatial_planning_framework.pdf"))
    cap_pages = _pdf_pages(os.path.join(TARGET_DIR, "rsmsa_corridor_capacity_report.pdf"))
    check("PDF_CLEAN_PAGES", fw_pages == 2 and cap_pages in (1, 2), f"fw_pages={fw_pages}, cap_pages={cap_pages}")

    # --- Input gates (client input-files-2026-12-07.md) ---
    files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("INPUT_GATE_COUNT", len(files) == 12 and meta["usable_file_count"] == 10 and meta["distractor_count"] == 2,
          f"files={len(files)}, usable={meta['usable_file_count']}, dist={meta['distractor_count']}")
    check("INPUT_GATE_FORMATS", len(exts) == 6 and exts == {".pdf", ".sqlite", ".csv", ".xlsx", ".json", ".tsv"},
          f"exts={exts}")
    csv1_rows = sum(1 for _ in open(os.path.join(TARGET_DIR, "zuid_holland_mixed_use_parcel_sales.csv"), encoding="utf-8")) - 1
    csv2_rows = sum(1 for _ in open(os.path.join(TARGET_DIR, "regional_subzone_sector_output_panel.csv"), encoding="utf-8")) - 1
    check("INPUT_GATE_LARGE_CSVS", csv1_rows == 20000 and csv2_rows >= 22000,
          f"csv1={csv1_rows}, csv2={csv2_rows}")

    # --- Exact match against core.py frozen DGP & estimates ---
    spec_core, det_core = core.build_spec()
    check("CORE_MATCH_M1", abs(figs["step1"]["golden_gain_k"] - det_core["s1"]["golden"][0]) < 1e-3,
          f"pack={figs['step1']['golden_gain_k']} vs core={det_core['s1']['golden'][0]}")
    check("CORE_MATCH_F1B", abs(figs["step1"]["golden_hrs_k"] - det_core["s1"]["golden"][1]) < 1e-3,
          f"pack={figs['step1']['golden_hrs_k']} vs core={det_core['s1']['golden'][1]}")
    check("CORE_MATCH_M2", abs(figs["step2"]["golden_up_pct"] - det_core["s2"]["golden"][0]) < 0.05,
          f"pack={figs['step2']['golden_up_pct']} vs core={det_core['s2']['golden'][0]}")
    check("CORE_MATCH_F2B", abs(figs["step2"]["golden_res_eur"] - det_core["s2"]["golden"][1]) < 0.25,
          f"pack={figs['step2']['golden_res_eur']} vs core={det_core['s2']['golden'][1]}")
    check("CORE_MATCH_M3", abs(figs["step3"]["golden_gva_mult"] - det_core["s3"]["golden"][0]) < 1e-4,
          f"pack={figs['step3']['golden_gva_mult']} vs core={det_core['s3']['golden'][0]}")
    check("CORE_MATCH_F3B", abs(figs["step3"]["golden_ret_pct"] - det_core["s3"]["golden"][1]) < 0.02,
          f"pack={figs['step3']['golden_ret_pct']} vs core={det_core['s3']['golden'][1]}")

    # --- Bar block R1 to R7 (dataset-generation 7.1) ---
    # R1 raw material: no shipped table holds a graded result column
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "deltalijn_mobility_network.sqlite"))
    sql_cols = []
    for tbl in ("employment_hubs", "residential_wards", "commuting_od_flows_2025", "peak_travel_times_2025_2030", "historical_commuting_2022"):
        sql_cols.extend(r[1].lower() for r in conn.execute(f"PRAGMA table_info({tbl})"))
    conn.close()
    check("R1_RAW_MATERIAL", not any(k in c for c in sql_cols for k in ("gain", "uplift", "multiplier", "plan_code", "retention")),
          f"Unexpected derived column in SQLite: {sql_cols}")

    # R2 neutral mess: dropping legacy pre-2021 are rows or leaving them raw moves assembly R1, not core mechanism
    check("R2_NEUTRAL_MESS", pack["s2"]["are_mask"].sum() >= 600 and pack["s3"]["n_prov"] >= 3500,
          f"are={pack['s2']['are_mask'].sum()}, prov={pack['s3']['n_prov']}")
    # Verify legacy are rows appear across all 3 sectors (not only Office)
    are_secs = {int(w) for w in pack["s2"]["win"][pack["s2"]["are_mask"]]}
    check("R2_MESS_UNIFORM_ACROSS_SECTORS", are_secs == {0, 1, 2}, f"are_secs={are_secs}")

    # R3 hurried figures outside bands by margin
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    check("R3_HURRIED_S1_OUT", s1["routes"]["hurried"]["gain_k"] > figs["F1a_band"][1] + 10.0
          and s1["routes"]["rigorous"]["gain_k"] > figs["F1a_band"][1] + 10.0,
          f"hur={s1['routes']['hurried']['gain_k']}, rig={s1['routes']['rigorous']['gain_k']}, hi={figs['F1a_band'][1]}")
    check("R3_HURRIED_S2_OUT", s2["routes"]["hurried"]["up_pct"] < figs["F2a_band"][0] - 50.0
          and s2["routes"]["rigorous"]["up_pct"] < figs["F2a_band"][0] - 70.0,
          f"hur={s2['routes']['hurried']['up_pct']}, rig={s2['routes']['rigorous']['up_pct']}, lo={figs['F2a_band'][0]}")
    check("R3_HURRIED_S3_OUT", s3["routes"]["hurried"]["gva_mult"] > figs["F3a_band"][1] + 0.90
          and s3["routes"]["rigorous"]["gva_mult"] > figs["F3a_band"][1] + 0.40,
          f"hur={s3['routes']['hurried']['gva_mult']}, rig={s3['routes']['rigorous']['gva_mult']}, hi={figs['F3a_band'][1]}")

    # R4 no plant / no Gate G decoy ranking
    check("R4_NO_PLANT_OR_DECOY", "recommended" not in cap_txt.lower() and "plan p2" not in cap_txt.lower(),
          "Capacity report must not rank or name a plan")

    # R5 no one thing: structural parameters operate across all hubs, all 3 sectors, all 48 subzones
    check("R5_BROAD_FOOTPRINT", pack["s1"]["M"] == 48 and len(set(pack["s2"]["win"])) == 3 and pack["s3"]["n_zones"] == 48,
          "Structural mechanisms span full metropolitan populations")
    check("R5_ONE_STUMP_RESCUES_AT_MOST_THIRD", all(len(h["rescues"]) == 1 for h in eff["hints"]),
          f"hints={eff['hints']}")

    # R6 one-fact test: coded one-fact shortcuts each fail their band and flip the call
    check("R6_OFS_S1_MISS", s1["routes"]["ofs"]["gain_k"] > 58.0 and s1["routes"]["ofs"]["hrs_k"] < figs["F1b_band"][0],
          f"ofs1={s1['routes']['ofs']}")
    check("R6_OFS_S2_MISS", s2["routes"]["ofs"]["up_pct"] < 190.0 and s2["routes"]["ofs"]["res_eur"] > figs["F2b_band"][1],
          f"ofs2={s2['routes']['ofs']}")
    check("R6_OFS_S3_MISS", s3["routes"]["ofs"]["gva_mult"] > 1.59 and s3["routes"]["ofs"]["retention_pct"] > figs["F3b_band"][1],
          f"ofs3={s3['routes']['ofs']}")

    # R7 rivals: all 42 defensible variants (14 per step) stay in band and file Plan P2-Standard
    check("R7_42_VARIANTS_S1", len(s1["variants"]) == 14 and all(
        35.0 <= v["gain_k"] < 58.0 and figs["F1a_band"][0] <= v["gain_k"] <= figs["F1a_band"][1]
        for v in s1["variants"].values()
    ), "Step 1 variant outside band or threshold")
    check("R7_42_VARIANTS_S2", len(s2["variants"]) == 14 and all(
        190.0 <= v["up_pct"] < 260.0 and figs["F2a_band"][0] <= v["up_pct"] <= figs["F2a_band"][1]
        for v in s2["variants"].values()
    ), "Step 2 variant outside band or threshold")
    check("R7_42_VARIANTS_S3", len(s3["variants"]) == 14 and all(
        1.26 <= v["gva_mult"] < 1.59 and figs["F3a_band"][0] <= v["gva_mult"] <= figs["F3a_band"][1]
        for v in s3["variants"].values()
    ), "Step 3 variant outside band or threshold")

    # --- Semantic Fork Table rows SF1 through SF12 ---
    check("SF1_CORE_TO_OUTER_PINNED", "22 Rotterdam" in fw_txt and "core employment hubs" in fw_txt and "6 Outer Polder Branch" in fw_txt,
          "SF1 missing from Charter PDF")
    check("SF2_METRO_HOURS_SCOPE_PINNED", "all 48 metropolitan employment hubs and all 30" in fw_txt,
          "SF2 missing from Charter PDF")
    check("SF3_PEAK_RAIL_TIME_PINNED", "peak door-to-door rail and transit-equivalent travel times" in fw_txt and "excluding off-peak" in fw_txt,
          "SF3 missing from Charter PDF")
    check("SF4_OFFICE_UPLIFT_PCT_PINNED", "exclusionary single-use Commercial-Office parcels" in fw_txt and "100 times" in fw_txt,
          "SF4 missing from Charter PDF")
    check("SF5_RES_ARITHMETIC_MEAN_PINNED", "arithmetic expected equilibrium" in fw_txt and "not the geometric median" in fw_txt,
          "SF5 missing from Charter PDF")
    check("SF6_ARE_CONVERSION_PINNED", "100 square meters per are" in fw_txt and "divided by 100" in fw_txt,
          "SF6 missing from Charter PDF")
    check("SF7_TYPE1_GVA_MULT_PINNED", "Type-I" in fw_txt and "Household-induced (Type-II) rounds are excluded" in fw_txt,
          "SF7 missing from Charter PDF")
    check("SF8_WEIGHTED_RETENTION_PINNED", "direct-demand-weighted" in fw_txt and "regional purchase coefficients" in fw_txt,
          "SF8 missing from Charter PDF")
    check("SF9_DEFINITIVE_VINTAGE_PINNED", "definitive" in fw_txt.lower() and "excluding superseded" in fw_txt.lower(),
          "SF9 missing from Charter PDF")
    check("SF10_MACRO_METHODS_CONVERGE",
          all(1.26 <= s3["variants"][k]["gva_mult"] < 1.59 for k in ("Leontief_MLE_2Way", "Leontief_MLE_MacroReg", "Leontief_MLE_FirstDiff")),
          "SF10 macro-removal methods must converge on Plan P2-Standard")

    # SF11: Commuting 2030 totals (hub fixed, ward free) + 2022-2025 timetable acceleration validation
    hv = s1["historical_validation"]
    check("SF11_TOTALS_AND_VALIDATION_PINNED",
          "hold 2025 hub employment fixed while residential ward totals respond" in prompt_txt.lower()
          and "2022-2025 timetable acceleration shifts" in prompt_txt.lower()
          and "held fixed at its registered 2025 commuter count while residential ward totals respond freely" in fw_txt
          and "2022-2025 regional timetable acceleration" in fw_txt,
          "SF11 commuting totals or historical validation pin missing from prompt or Charter")
    check("SF11_HIST_TABLE_INTEGRITY",
          hv["upgraded_pairs"] == 352
          and np.allclose(pack["s1"]["T_obs_2022"].sum(axis=1), pack["s1"]["W_hub"])
          and hv["obs_upg_gain_k"] > 85.0,
          f"SF11 hist integrity failed: {hv}")
    check("SF11_HIST_SEPARATION_AND_POOLED",
          hv["backcast_2025_fit"]["lognormal_mxl"]["upg_rmse"] < 45.0
          and hv["backcast_2025_fit"]["lognormal_mxl"]["upg_r2"] > 0.98
          and hv["backcast_2025_fit"]["spline_ppml"]["upg_rmse"] > 90.0
          and hv["backcast_2025_fit"]["tanner_ppml"]["upg_rmse"] > 90.0
          and hv["backcast_2025_fit"]["exp_ppml"]["upg_rmse"] > 200.0
          and hv["backcast_2025_fit"]["unconstrained_loglog_fe"]["upg_rmse"] > 110.0
          and hv["oos_2022_to_2025"]["lognormal_mxl"]["upg_rmse"] < 45.0
          and hv["oos_2022_to_2025"]["spline_ppml"]["upg_rmse"] > 90.0
          and figs["F1a_band"][0] <= hv["pooled_2022_2025_lognormal_mxl"]["gain_k"] <= figs["F1a_band"][1]
          and figs["F1b_band"][0] <= hv["pooled_2022_2025_lognormal_mxl"]["hrs_k"] <= figs["F1b_band"][1],
          f"SF11 historical validation separation failed: {hv}")

    # SF12: Regional purchase coefficients empirically measured from CBS output panel (not employment/LQ proxies)
    check("SF12_EMPIRICAL_CBS_RPC_PINNED",
          "observed metropolitan supply retention measured empirically from the CBS Zuid-Holland sub-regional quarterly sectoral output panel" in fw_txt
          and "rather than non-survey coefficients imputed from regional employment shares or location quotients" in fw_txt,
          "SF12 empirical CBS RPC definition missing from Charter PDF")

    # --- Pinning list verification ---
    check("PIN_THRESHOLDS_IN_PDF", all(tok in fw_txt for tok in ("35.0k", "58.0k", "190.0%", "260.0%", "1.26", "1.59")),
          "Threshold missing from Charter PDF")
    check("PIN_ZONING_JSON", pack["s2"]["A_pre"] == -0.60 and pack["s2"]["A_post"] == 0.90 and pack["s2"]["A_hub"] == 1.15,
          "Zoning JSON coordinate drift")
    check("PIN_E_SHARE_EXACT", abs(pack["s3"]["e_share"] - 0.22) < 1e-6, f"e_share={pack['s3']['e_share']}")
    check("PIN_CAPEX_1450M", abs(pack["s3"]["capex_tot"] - 1450.0) < 1e-6, f"capex={pack['s3']['capex_tot']}")

    # --- Realism sweep (dataset-generation 7 & H16/H37) ---
    # 1. Non-constant ID steps
    hub_nums = sorted(int(h[0].split("-")[1]) for h in pack["s1"]["hubs"])
    hub_diffs = set(np.diff(hub_nums))
    check("REALISM_NONCONST_HUB_IDS", len(hub_diffs) >= 5, f"hub_diffs={hub_diffs}")
    sz_nums = sorted(int(s.split("-")[1]) for s in pack["s3"]["subzones"])
    check("REALISM_NONCONST_SUBZONE_IDS", len(set(np.diff(sz_nums))) >= 5, "Constant subzone ID step")

    # 2. All dates strictly <= 2025-12-31, business days, and strictly <= file mtimes
    max_sale_dt = max(world["s2"]["sale_dates"])
    max_pub_dt = max(r[6] for r in world["s3"]["panel_rows"])
    max_mac_dt = max(world["s3"]["macro_pub_dates"])
    check("REALISM_DATES_LE_ASOF", max_sale_dt <= "2025-12-23" and max_pub_dt <= "2025-12-20" and max_mac_dt <= "2025-11-15",
          f"max dates: {max_sale_dt}, {max_pub_dt}, {max_mac_dt}")

    # Zero weekend or Dutch fixed-holiday parcel closings or monument inspections
    fixed_hols = {(1, 1), (4, 27), (5, 5), (12, 25), (12, 26), (12, 31)}
    bad_sales = [
        ds for ds in world["s2"]["sale_dates"]
        if (dt.date.fromisoformat(ds).weekday() >= 5) or ((dt.date.fromisoformat(ds).month, dt.date.fromisoformat(ds).day) in fixed_hols)
    ]
    check("REALISM_PARCEL_BUSINESS_DAYS", len(bad_sales) == 0, f"bad_sales={bad_sales[:5]}")

    bad_insp = [
        r[5] for r in world["distractors"]["heritage_rows"]
        if (dt.date.fromisoformat(r[5]).weekday() >= 5)
        or ((dt.date.fromisoformat(r[5]).month, dt.date.fromisoformat(r[5]).day) in (fixed_hols | {(12, 24)}))
    ]
    check("REALISM_HERITAGE_BUSINESS_DAYS", len(bad_insp) == 0, f"bad_insp={bad_insp[:5]}")

    # Realistic historical epochs for heritage monument classes
    bad_epochs = []
    for r in world["distractors"]["heritage_rows"]:
        cls_nm, yr_b = r[2], int(r[4])
        if cls_nm == "Railway Viaduct Arch" and yr_b < 1845:
            bad_epochs.append((cls_nm, yr_b))
        if cls_nm == "17th-Century Warehouse" and not (1600 <= yr_b <= 1699):
            bad_epochs.append((cls_nm, yr_b))
        if cls_nm == "Polder Pumping Station" and yr_b < 1840:
            bad_epochs.append((cls_nm, yr_b))
    check("REALISM_HERITAGE_EPOCHS", len(bad_epochs) == 0, f"bad_epochs={bad_epochs[:5]}")

    # CBS panel release dates strictly after quarter-end (2013Q2-2025Q3)
    q_ends_map = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}
    bad_cbs_pub = []
    for r in world["s3"]["panel_rows"]:
        q_str, p_str = r[2], r[6]
        yr, qn = int(q_str[:4]), int(q_str[5])
        qe = dt.date(yr, *q_ends_map[qn]).isoformat()
        if p_str <= qe or p_str > "2025-12-20":
            bad_cbs_pub.append((q_str, p_str))
    check("REALISM_CBS_POST_QUARTER_PUB", len(bad_cbs_pub) == 0 and world["s3"]["quarters"][0] == "2013Q2" and world["s3"]["quarters"][-1] == "2025Q3",
          f"bad_cbs_pub={bad_cbs_pub[:5]}, q0={world['s3']['quarters'][0]}, q1={world['s3']['quarters'][-1]}")

    # Cycling distractor closed through 2025-11 (no incomplete 2025-12)
    cyc_yms = [r["year_month"] for r in world["distractors"]["cycling"]["records"]]
    check("REALISM_CYCLING_CLOSED_NOV", max(cyc_yms) == "2025-11" and world["distractors"]["cycling"]["reporting_cutoff"] == "2025-11-30",
          f"max_ym={max(cyc_yms)}")

    # 3. Non-collinear auxiliary road time (r < 0.995)
    r_road = float(np.corrcoef(pack["s1"]["tau"].ravel(), pack["s1"]["tau_offpeak"].ravel())[0, 1])
    check("REALISM_AUX_ROAD_CORR", 0.70 < r_road < 0.98, f"r_road={r_road:.4f}")

    # 4. Non-uniform quarterly parcel counts (no identical period counts)
    q_cnts = {}
    for q in pack["s2"]["sale_quarters"]:
        q_cnts[q] = q_cnts.get(q, 0) + 1
    check("REALISM_QUARTER_VARIATION", len(set(q_cnts.values())) >= 18, f"unique q counts={len(set(q_cnts.values()))}")

    # 5. Distinct file mtimes in target/ and golden/, and target mtimes >= internal max record dates
    t_mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, f)) for f in files]
    check("REALISM_DISTINCT_TARGET_MTIMES", len(set(t_mtimes)) == len(t_mtimes), "Shared mtime in target/")
    def _mtime_iso(fn):
        return dt.datetime.fromtimestamp(os.path.getmtime(os.path.join(TARGET_DIR, fn)), dt.timezone.utc).date().isoformat()
    max_insp_dt = max(r[5] for r in world["distractors"]["heritage_rows"])
    check("REALISM_MTIME_GE_RECORDS",
          _mtime_iso("zuid_holland_mixed_use_parcel_sales.csv") > max_sale_dt
          and _mtime_iso("regional_subzone_sector_output_panel.csv") > max_pub_dt
          and _mtime_iso("nl_macro_business_cycle_index.tsv") > max_mac_dt
          and _mtime_iso("zuid_holland_heritage_monuments.tsv") > max_insp_dt
          and _mtime_iso("provincial_cycling_counter_monthly.json") > "2025-11-30"
          and _mtime_iso("rsmsa_deltalijn_spatial_planning_framework.pdf") == "2025-12-19"
          and _mtime_iso("rsmsa_corridor_capacity_report.pdf") == "2025-12-30",
          f"mtimes: sales={_mtime_iso('zuid_holland_mixed_use_parcel_sales.csv')} vs {max_sale_dt}, "
          f"panel={_mtime_iso('regional_subzone_sector_output_panel.csv')} vs {max_pub_dt}, "
          f"fw={_mtime_iso('rsmsa_deltalijn_spatial_planning_framework.pdf')}, cap={_mtime_iso('rsmsa_corridor_capacity_report.pdf')}")

    g_files = sorted(f for f in os.listdir(GOLDEN_DIR) if os.path.isfile(os.path.join(GOLDEN_DIR, f)))
    g_mtimes = [os.path.getmtime(os.path.join(GOLDEN_DIR, f)) for f in g_files]
    check("REALISM_DISTINCT_GOLDEN_MTIMES", len(set(g_mtimes)) == len(g_mtimes), "Shared mtime in golden/")

    # --- Determinism regression: parcel_area_reported strictly independent of winning_sector ---
    from scipy.optimize import minimize as _sp_min
    from scipy.special import logsumexp as _lse
    from scipy.stats import norm as _norm

    area_sqm_csv = []
    with open(os.path.join(TARGET_DIR, "zuid_holland_mixed_use_parcel_sales.csv"), encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            a_rep = float(r["parcel_area_reported"].replace(",", "."))
            area_sqm_csv.append(a_rep * 100.0 if r["unit_code"].strip() == "EUR_PER_ARE" else a_rep)
    area_sqm_csv = np.array(area_sqm_csv)
    log_area = np.log(area_sqm_csv)
    w_s2 = pack["s2"]["win"]
    meds_by_sec = [float(np.median(area_sqm_csv[w_s2 == k])) for k in range(3)]
    grand_mean = float(log_area.mean())
    ss_between = sum(int((w_s2 == k).sum()) * (float(log_area[w_s2 == k].mean()) - grand_mean) ** 2 for k in range(3))
    ss_within = sum(float(np.sum((log_area[w_s2 == k] - log_area[w_s2 == k].mean()) ** 2)) for k in range(3))
    f_stat_area = (ss_between / 2.0) / (ss_within / (len(log_area) - 3))
    check("PARCEL_AREA_INDEPENDENT_OF_WINNER",
          f_stat_area < 4.0 and (max(meds_by_sec) / min(meds_by_sec)) < 1.05,
          f"F={f_stat_area:.2f}, sector medians={meds_by_sec}")

    # Verify Dahl(deg-2) and Lee(1983) WITH log(area_sqm) in Stage-1 MNL stay inside Step 2 bands & Plan P2-Standard
    A2, X2, Z0_2, Z1_2, Z2_2, y2 = pack["s2"]["A"], pack["s2"]["X"], pack["s2"]["Z0"], pack["s2"]["Z1"], pack["s2"]["Z2"], pack["s2"]["y_obs"]
    la_std = (log_area - log_area.mean()) / log_area.std()
    W_aug = np.column_stack([np.ones(len(y2)), A2, X2, Z0_2, Z1_2, Z2_2, la_std])
    def _mnl_aug_nll(th):
        B = th.reshape(2, W_aug.shape[1])
        U = np.column_stack([np.zeros(len(y2)), W_aug @ B[0], W_aug @ B[1]])
        lp = U - _lse(U, axis=1, keepdims=True)
        P = np.exp(lp)
        Y = np.column_stack([(w_s2 == 1).astype(float), (w_s2 == 2).astype(float)])
        return -float(np.sum(lp[np.arange(len(y2)), w_s2])), ((P[:, 1:] - Y).T @ W_aug).ravel()
    res_ma = _sp_min(_mnl_aug_nll, np.zeros(2 * W_aug.shape[1]), jac=True, method="BFGS")
    Ba = res_ma.x.reshape(2, W_aug.shape[1])
    Ua = np.column_stack([np.zeros(len(y2)), W_aug @ Ba[0], W_aug @ Ba[1]])
    Pa = np.exp(Ua - _lse(Ua, axis=1, keepdims=True))
    m0_2, m2_2 = (w_s2 == 0), (w_s2 == 2)
    # Dahl deg-2 + log(area)
    q0a = 1.0 - Pa[m0_2, 0]; p2a = Pa[m0_2, 2]
    c0_da, *_ = np.linalg.lstsq(np.column_stack([np.ones(m0_2.sum()), A2[m0_2], X2[m0_2], Z0_2[m0_2], q0a, q0a**2, q0a * p2a]), y2[m0_2], rcond=None)
    q2a = 1.0 - Pa[m2_2, 2]; p0a = Pa[m2_2, 0]
    c2_da, *_ = np.linalg.lstsq(np.column_stack([np.ones(m2_2.sum()), A2[m2_2], X2[m2_2], Z2_2[m2_2], q2a, q2a**2, q2a * p0a]), y2[m2_2], rcond=None)
    hi2 = m2_2 & (Pa[:, 2] > 0.65)
    s2_da = float(np.std(y2[hi2] - (c2_da[0] + c2_da[1] * A2[hi2] + c2_da[2] * X2[hi2] + c2_da[3] * Z2_2[hi2])))
    dahl_aug_up = 100.0 * (np.exp(c0_da[1] * 1.50) - 1.0)
    dahl_aug_res = float(np.exp(c2_da[0] + c2_da[1] * 1.15 + c2_da[2] * 0.10 + c2_da[3] * 0.15 + 0.5 * s2_da**2))
    # Lee (1983) IMR + log(area)
    pk0 = np.clip(Pa[m0_2, 0], 1e-6, 1.0 - 1e-6); zs0 = _norm.ppf(pk0); lm0 = _norm.pdf(zs0) / pk0
    c0_la, *_ = np.linalg.lstsq(np.column_stack([np.ones(m0_2.sum()), A2[m0_2], X2[m0_2], Z0_2[m0_2], lm0]), y2[m0_2], rcond=None)
    pk2 = np.clip(Pa[m2_2, 2], 1e-6, 1.0 - 1e-6); zs2 = _norm.ppf(pk2); lm2 = _norm.pdf(zs2) / pk2
    Xl2 = np.column_stack([np.ones(m2_2.sum()), A2[m2_2], X2[m2_2], Z2_2[m2_2], lm2])
    c2_la, *_ = np.linalg.lstsq(Xl2, y2[m2_2], rcond=None)
    s2_la = float(np.sqrt(max(1e-4, np.mean((y2[m2_2] - Xl2 @ c2_la)**2) + (c2_la[4]**2) * np.mean(lm2 * (lm2 + zs2)))))
    lee_aug_up = 100.0 * (np.exp(c0_la[1] * 1.50) - 1.0)
    lee_aug_res = float(np.exp(c2_la[0] + c2_la[1] * 1.15 + c2_la[2] * 0.10 + c2_la[3] * 0.15 + 0.5 * s2_la**2))
    # Area-weighted 15-param CB Normal MLE
    w_wt = area_sqm_csv / area_sqm_csv.mean()
    idx_n = np.arange(len(y2))
    Z_all2 = [Z0_2, Z1_2, Z2_2]
    def _cb_wt_nll(th):
        p = th.reshape(3, 5)
        sigs = np.exp(np.clip(p[:, 4], -3.0, 1.5))
        mus = np.column_stack([p[k, 0] + p[k, 1] * A2 + p[k, 2] * X2 + p[k, 3] * Z_all2[k] for k in range(3)])
        z = (y2[:, None] - mus) / sigs[None, :]
        zw = z[idx_n, w_s2]
        lpdf_w = -0.5 * np.log(2.0 * np.pi) - 0.5 * zw**2 - np.log(sigs[w_s2])
        lcdf = _norm.logcdf(z)
        ll_i = lpdf_w + lcdf.sum(axis=1) - lcdf[idx_n, w_s2]
        imr = np.exp(np.clip(-0.5 * np.log(2.0 * np.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
        imr[idx_n, w_s2] = -zw
        dm = (w_wt[:, None] * imr) / sigs[None, :]
        g = np.zeros_like(p)
        for k in range(3):
            g[k, 0] = np.sum(dm[:, k]); g[k, 1] = np.sum(dm[:, k] * A2); g[k, 2] = np.sum(dm[:, k] * X2); g[k, 3] = np.sum(dm[:, k] * Z_all2[k])
            g[k, 4] = np.sum(w_wt * imr[:, k] * z[:, k]) + np.sum(w_wt[w_s2 == k])
        return -float(np.sum(w_wt * ll_i)), g.ravel()
    init_cb = np.array([[6.25, 0.78, 0.15, 0.42, np.log(0.42)], [6.45, 0.25, 0.14, 0.40, np.log(0.26)], [6.60, 0.14, 0.16, 0.40, np.log(0.44)]]).ravel()
    res_wt = _sp_min(_cb_wt_nll, init_cb, jac=True, method="BFGS")
    pw = res_wt.x.reshape(3, 5); sw = np.exp(pw[:, 4])
    wt_up = 100.0 * (np.exp(pw[0, 1] * 1.50) - 1.0)
    wt_res = float(np.exp(pw[2, 0] + pw[2, 1] * 1.15 + pw[2, 2] * 0.10 + pw[2, 3] * 0.15 + 0.5 * sw[2]**2))
    check("COLLIDER_CLOSED_DAHL_LEE_AREAWT",
          figs["F2a_band"][0] <= dahl_aug_up <= figs["F2a_band"][1]
          and figs["F2b_band"][0] <= dahl_aug_res <= figs["F2b_band"][1]
          and figs["F2a_band"][0] <= lee_aug_up <= figs["F2a_band"][1]
          and figs["F2b_band"][0] <= lee_aug_res <= figs["F2b_band"][1]
          and figs["F2a_band"][0] <= wt_up <= figs["F2a_band"][1]
          and figs["F2b_band"][0] <= wt_res <= figs["F2b_band"][1],
          f"dahl+area=({dahl_aug_up:.2f}%, {dahl_aug_res:.1f}), lee+area=({lee_aug_up:.2f}%, {lee_aug_res:.1f}), area-wt=({wt_up:.2f}%, {wt_res:.1f})")

    # --- Distractor deletion invariance test (dataset-generation 8) ---
    tmp_dir = tempfile.mkdtemp(prefix="dist-del-")
    try:
        for fn in files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        pk_nodist = analysis.load_pack(tmp_dir)
        check("DISTRACTOR_DELETION_INVARIANT",
              np.array_equal(pk_nodist["s1"]["T_obs"], pack["s1"]["T_obs"])
              and np.array_equal(pk_nodist["s2"]["y_obs"], pack["s2"]["y_obs"])
              and np.array_equal(pk_nodist["s3"]["Y_panel"], pack["s3"]["Y_panel"]),
              "Deleting distractors altered loaded data")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # --- Golden deliverable & ZIP integrity checks ---
    expected_gold = ["deltalijn_board_briefing.pptx", "deltalijn_phasing_forecast.csv", "deltalijn_spatial_appraisal.xlsx"]
    check("GOLDEN_FILES_EXACT", g_files == expected_gold, f"g_files={g_files}")
    with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as gz:
        check("GOLDEN_ZIP_MEMBERS", sorted(gz.namelist()) == expected_gold, f"gz={gz.namelist()}")
    with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as tz:
        check("TARGET_ZIP_MEMBERS", sorted(tz.namelist()) == files, f"tz mismatch")

    # Verify golden CSV numbers match figures.json
    with open(os.path.join(GOLDEN_DIR, "deltalijn_phasing_forecast.csv"), encoding="utf-8") as fh:
        g_csv = list(csv.DictReader(fh))
    check("GOLDEN_CSV_ROWS", len(g_csv) == 6 and g_csv[3]["projected_outer_branch_gain_k_day"] == f"{figs['F1a_outer_gain_k']:.2f}",
          f"g_csv_2030={g_csv[3]}")
    check("GOLDEN_CSV_METRICS",
          g_csv[0]["dedicated_office_tod_uplift_pct"] == f"{figs['F2a_office_uplift_pct']:.1f}"
          and g_csv[0]["dedicated_res_station_hub_eur_sqm"] == f"{figs['F2b_res_tod_hub_eur']:.0f}"
          and g_csv[0]["deltalijn_type1_gva_multiplier"] == f"{figs['F3a_regional_gva_mult']:.3f}"
          and g_csv[0]["prog_local_supply_retention_pct"] == f"{figs['F3b_prog_retention_pct']:.2f}",
          "CSV metrics mismatch")

    # Verify golden XLSX sheets have zero banned scaffold names and accurate assembly counts
    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "deltalijn_spatial_appraisal.xlsx"), data_only=False)
    banned_tabs = ("step1", "step 1", "falsification", "method grid", "drop-one", "route comparison", "f1", "f2", "f3")
    check("GOLDEN_XLSX_CLEAN_TABS",
          len(wb_g.sheetnames) == 6 and not any(bt in s.lower() for s in wb_g.sheetnames for bt in banned_tabs),
          f"sheets={wb_g.sheetnames}")
    notes_txt = " ".join(str(c.value or "") for row in wb_g["Methodology & Notes"].iter_rows() for c in row)
    check("GOLDEN_XLSX_EXACT_COUNTS",
          f"{figs['assembly_counts']['total_daily_commuters_2025']:,}" in notes_txt
          and "376,743" not in notes_txt
          and f"{figs['assembly_counts']['panel_provisional_rows']:,}" in notes_txt
          and "2013Q2-2025Q3" in notes_txt,
          f"notes_txt={notes_txt[:220]}")
    wb_g.close()

    # Verify golden PPTX opens on Plan P2-Standard and carries all 6 graded numbers
    prs = Presentation(os.path.join(GOLDEN_DIR, "deltalijn_board_briefing.pptx"))
    slide1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    all_ppt_txt = " ".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
    check("GOLDEN_PPTX_SLIDES", len(prs.slides) == 6 and "Plan P2-Standard" in slide1_txt and "376,743" not in all_ppt_txt,
          "Slide 1 missing call or stale commuter count in PPTX")
    for tok in (f"{figs['F1a_outer_gain_k']:.2f}", f"{figs['F1b_commute_hrs_saved_k']:.3f}",
                f"{figs['F2a_office_uplift_pct']:.1f}", f"{figs['F2b_res_tod_hub_eur']:,.0f}",
                f"{figs['F3a_regional_gva_mult']:.3f}", f"{figs['F3b_prog_retention_pct']:.2f}"):
        check(f"GOLDEN_PPTX_HAS:{tok}", tok in all_ppt_txt, f"PPTX missing {tok}")
        check(f"SUBMISSION_HAS:{tok}", tok in sub_txt, f"submission.md missing {tok}")

    # Zero em/en dashes in submission.md and prompt.txt
    check("NO_EM_DASH_SUB_PROMPT", "\u2014" not in sub_txt and "\u2014" not in prompt_txt, "Em dash found")

    print(f"CHECKS PASS: {len(passed)} assertions passed, 0 failed.")
    return 0


if __name__ == "__main__":
    sys.exit(run_checks())
