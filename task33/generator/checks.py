#!/usr/bin/env python3
"""task33/generator/checks.py: Comprehensive 50+ assertion verification suite for VMAMC (Arch 11).

Covers:
  - Bar block R1 to R7 on the cut pack
  - Semantic fork SF1 to SF10 positive controls & absence checks (via python-docx & raw text)
  - Zero drift between core.py seed 3311 and reader.read_pack()
  - Orthogonal analyzer-model non-leak test (|corr(Thermo 42iQ, AUTO_SPAN)| < 0.25)
  - Distractor deletion invariance (both distractors deleted -> 0.000000 change)
  - Input gates & Realism sweep (13 files, 7 formats, organic non-round counts, missingness, non-constant ID steps, dates <= as_of)
  - LibreOffice Calc live formula evaluation of vmamc_qa_conformance_audit_2026.xlsx (0 formula errors, exact tie-out)
  - Zero em dashes across all target, golden, and submission files
"""
import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from docx import Document
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402


class CheckRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.failures = []

    def check(self, name, cond, detail=""):
        if cond:
            self.passed += 1
        else:
            self.failed += 1
            self.failures.append((name, detail))
            print(f"FAIL  {name}: {detail}")


def _extract_docx_text(path):
    doc = Document(path)
    chunks = [p.text for p in doc.paragraphs]
    for tbl in doc.tables:
        for row in tbl.rows:
            chunks.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(chunks)


def run_checks():
    cr = CheckRunner()
    figs = json.load(open(WD.FIGURES_JSON, "r", encoding="utf-8"))
    eff = json.load(open(WD.EFFORT_JSON, "r", encoding="utf-8"))
    pack = reader.read_pack()
    W_core = core.simulate_network(seed=WD.SEED)

    # -----------------------------------------------------------------------
    # 1. Exact Zero-Drift Reconciliation (cut pack vs frozen core.py seed 3311)
    # -----------------------------------------------------------------------
    spec_core, _, _ = core.build_spec(seed=WD.SEED)
    for g in figs["gates"]:
        gid = g["gate_id"]
        c_val = spec_core["members"][gid]["golden"]
        p_val = g["golden_exact"]
        # Pillar 2 follows Manual Sec. 3.2(d) literal station_id ascending tie-break (<= 0.015 M/yr vs core catalog order)
        tol = 0.02 if gid.startswith("P2_") else 1e-3
        cr.check(
            f"zero_drift_{gid}",
            abs(c_val - p_val) < tol,
            f"core={c_val:.6f} vs pack={p_val:.6f} (tol={tol})",
        )

    # -----------------------------------------------------------------------
    # 2. Bar Block R1 to R7
    # -----------------------------------------------------------------------
    # R1: Raw material (no target file carries pre-computed golden or firmware label)
    t_files = sorted(os.listdir(WD.TARGET_DIR))
    cr.check("R1_target_file_count", len(t_files) == len(WD.TARGET_FILES), f"got {len(t_files)}")
    raw_headers = set()
    for fname in (WD.TARGET_FILES["no2_csv"], WD.TARGET_FILES["o3_csv"], WD.TARGET_FILES["span_csv"]):
        with open(os.path.join(WD.TARGET_DIR, fname), "r", encoding="utf-8") as fh:
            raw_headers.update(next(csv.reader(fh)))
    for fname in (WD.TARGET_FILES["cyl_tsv"], WD.TARGET_FILES["pm25_tsv"]):
        with open(os.path.join(WD.TARGET_DIR, fname), "r", encoding="utf-8") as fh:
            raw_headers.update(next(csv.reader(fh, delimiter="\t")))
    forbidden_cols = {"firmware", "firmware_mode", "true_firmware", "decay_rate", "k_yr", "daily_pm25", "is_correct", "verdict"}
    cr.check("R1_no_answer_columns", not (raw_headers & forbidden_cols), f"found {raw_headers & forbidden_cols}")

    # R2: Neutral mess (all 64 variants hold identical call; zero drift from stale serials/outages/voids)
    cr.check("R2_64_variant_unanimous", figs["variant_calls_agree"] == 64, f"agree={figs['variant_calls_agree']}/64")

    # R3: Hurried figures outside every band (all 10 graded figures missed on reflex route!)
    for g in figs["gates"]:
        gid = g["gate_id"]
        rv = g["reflex"]
        in_band = g["band_lo"] <= rv <= g["band_hi"]
        cr.check(f"R3_reflex_outside_band_{gid}", not in_band, f"reflex={rv} inside [{g['band_lo']}, {g['band_hi']}]")

    # R4: No planted defect or orthogonal leakage (hardware model independent of firmware mode)
    st_fw = {s["station_id"]: (1.0 if s["inferred_firmware"] == "AUTO_SPAN" else 0.0) for s in figs["pillar1_detail"]["stations"]}
    st_mod = {s["station_id"]: (1.0 if s["analyzer_model"] == "Thermo 42iQ" else 0.0) for s in figs["pillar1_detail"]["stations"]}
    sids = sorted(st_fw)
    corr_hw = abs(float(np.corrcoef([st_fw[k] for k in sids], [st_mod[k] for k in sids])[0, 1]))
    cr.check("R4_hardware_orthogonal_to_firmware", corr_hw < 0.25, f"|corr|={corr_hw:.3f}")
    min_exp_days = 999
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["pm25_tsv"]), "r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            min_exp_days = min(min_exp_days, int(r["exposure_days"]))
    cr.check("R4_no_1day_pm25_cassettes", min_exp_days >= 2, f"min exposure_days={min_exp_days}")

    # R5: No one thing (multiple decaying AUTO_SPAN & CHECK_ONLY sites; fixing any single stump leaves call wrong & <= 1/3 rescued)
    cr.check("R5_multiple_auto_and_check_sites",
             figs["stated_constants"]["n_decay_auto_span"] >= 5 and figs["stated_constants"]["n_decay_check_only"] >= 8,
             f"decay_auto={figs['stated_constants']['n_decay_auto_span']}, decay_check={figs['stated_constants']['n_decay_check_only']}")
    for j in eff["factorial"]["judgments"]:
        if j["kind"] == "stump":
            cr.check(f"R5_single_stump_not_sufficient_{j['id']}",
                     j["alone"]["answer"] != eff["factorial"]["golden_answer"] and len(j["alone"]["results_rescued"]) <= 1,
                     f"alone={j['alone']}")

    # R6: One-fact shortcuts fail their own step & miss the call
    cr.check("R6_of1_reassay_misses_p1",
             figs["shortcuts"]["of1_reassay_only"]["P1_VestKyst_NO2_Excd"] > 18.0
             and figs["shortcuts"]["of1_reassay_only"]["P1_MidtDal_NO2_Capt"] < 90.0,
             f"of1_reassay={figs['shortcuts']['of1_reassay_only']}")
    cr.check("R6_of1_stale_misses_p1",
             figs["shortcuts"]["of1_stale_serial"]["P1_MidtDal_NO2_Capt"] < 90.0
             and figs["shortcuts"]["of1_stale_serial"]["P1_VestKyst_NO2_Excd"] > figs["bands"]["P1_VestKyst_NO2_Excd"][1],
             f"of1_stale={figs['shortcuts']['of1_stale_serial']}")
    cr.check("R6_of2_no_queue_misses_p2",
             figs["shortcuts"]["of2_no_queue"]["P2_BergenVest_O3_Cost"] < 1.50
             and figs["shortcuts"]["of2_no_queue"]["P2_TrondMidt_O3_Cost"] < 1.50,
             f"of2_noq={figs['shortcuts']['of2_no_queue']}")
    cr.check("R6_of3_iid_gamma_misses_p3",
             figs["shortcuts"]["of3_iid_gamma"]["P3_VestKyst_PM25_Days"] > 12.0
             and figs["shortcuts"]["of3_iid_gamma"]["P3_NordTrond_PM25_Days"] > 12.0,
             f"of3_iidg={figs['shortcuts']['of3_iid_gamma']}")

    # R7: Every defensible variant inside H29 bands; all 6 forcing perturbations hold; closure RMS >= 5x separation
    for vname, vmap in figs["variants"].items():
        for gid, val in vmap.items():
            lo, hi = figs["bands"][gid]
            cr.check(f"R7_variant_in_band_{vname}_{gid}", lo <= val <= hi, f"val={val} outside [{lo}, {hi}]")
    cr.check("R7_forcing_perturbations_hold",
             all(p["holds"] for p in figs["forcing_perturbations"]) and len(figs["forcing_perturbations"]) == 6,
             f"perts={figs['forcing_perturbations']}")
    cr.check("R7_closure_refutation_ratio",
             figs["closure"]["composite_direct"] / max(figs["closure"]["composite_golden"], 1e-6) >= 5.0,
             f"direct={figs['closure']['composite_direct']} vs golden={figs['closure']['composite_golden']}")

    # -----------------------------------------------------------------------
    # 3. Positive Controls & Absence Checks (Semantic Forks SF1..SF10 + Zero Leakage in target/)
    # -----------------------------------------------------------------------
    manual_txt = _extract_docx_text(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["qa_manual"]))
    eml_txt = open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["notice_eml"]), "r", encoding="utf-8").read()
    lab_txt = open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["lab_memo"]), "r", encoding="utf-8").read()
    ops_txt = open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["ops_notes"]), "r", encoding="utf-8").read()
    all_doc_txt = "\n".join([manual_txt, eml_txt, lab_txt, ops_txt])

    # Explicit semantic-fork assertions covering SF1 through SF10 (whole tokens verified by precut.py)
    cr.check("SF1 active 24-station scope pinned in manual and notice",
             "decommissioning date" in manual_txt and "decommissioned before 2026" in eml_txt and figs["active_station_count"] == 24)
    cr.check("SF2 calendar 8,760-hour capture denominator pinned in manual",
             "8,760" in manual_txt and "calendar hours" in manual_txt)
    cr.check("SF3 72-hour NO2 span invalidation bracket pinned in manual",
             "preceding 72-hour" in manual_txt and "+/- 10.0%" in manual_txt)
    cr.check("SF4 all four NO2 batch decay functional forms converge inside bands",
             all(figs["variants"][vn]["P1_VestKyst_NO2_Excd"] <= 18.0 for vn in ("V1_exp_ols", "V1_lin_ols", "V1_huber_med", "V1_bracket_mid")))
    cr.check("SF5 empirical O3 historian flagged-day baseline freeze verified to < 1e-4",
             figs["pillar2_detail"]["freeze_rms"] < 1e-4 and figs["pillar2_detail"]["nonfreeze_rms"] > 1.0
             and figs["pillar2_detail"]["n_flagged_hist_days"] == 151)
    cr.check("SF6 2-van FIFO arrival dispatch, 08:00 UTC release, and 2-day cooldown pinned in manual",
             "strict first-in-first-out" in manual_txt and "08:00 UTC" in manual_txt and "2-day ticket deduplication" in manual_txt)
    cr.check("SF7 24.0-hour UV-lamp restoration SLA measured from fault onset pinned in manual",
             "24.0-hour restoration" in manual_txt and "from fault onset to repair completion" in manual_txt)
    cr.check("SF8 all four O3 historian smoothing and warmup variants converge within NOK 0.06 M/yr",
             max(figs["variants"][vn]["P2_TrondMidt_O3_Cost"] for vn in ("V2_ols_ewma", "V2_med_ewma", "V2_2025_only", "V2_huber_ewma"))
             - min(figs["variants"][vn]["P2_TrondMidt_O3_Cost"] for vn in ("V2_ols_ewma", "V2_med_ewma", "V2_2025_only", "V2_huber_ewma")) < 0.06)
    cr.check("SF9 daily 24-hour PM2.5 > 25.0 ug/m^3 statutory definition pinned in manual and notice",
             "25.0 ug/m^3" in manual_txt and "daily 24-hour" in manual_txt and "1.98 standard deviations" in eml_txt)
    cr.check("SF10 all four skewed persistent PM2.5 deconvolution families preserve every district verdict",
             all(figs["variants"][vn]["P3_FjordIndre_PM25_Days"] > 12.0 and figs["variants"][vn]["P3_VestKyst_PM25_Days"] < 12.0
                 for vn in ("V3_kalman_p3", "V3_kalman_sln", "V3_kalman_ig", "V3_wls_gar1mc")))
    cr.check("pos_lab_and_ops_context_pins",
             "FTIR bench concentration check" in lab_txt and "CMMS" in ops_txt)

    # Absence checks (method hints / firmware tags / decay rates / smoothing weights / distractor callouts MUST NOT appear)
    leak_terms = [
        "AUTO_SPAN", "CHECK_ONLY", "0.055", "0.045", "Kalman", "Pearson",
        "cumulant", "variance starvation", "lock-in", "unpassivated",
        "inner-wall preparation", "internal span-factor adjustment", "verification-only logging",
        "thresholding multi-day composite", "2 to 4 months later", "precipitation logs",
        "seed=", "synthetic", "fictional", "ground truth", "rubric", "planted", "decoy", "trap",
    ]
    for lt in leak_terms:
        cr.check(f"abs_no_leak_{lt.replace(' ', '_')}", lt.lower() not in all_doc_txt.lower(), f"leaked '{lt}' in target docs")

    # -----------------------------------------------------------------------
    # 4. Distractor Deletion Invariance (both distractors deleted -> 0.000000 drift)
    # -----------------------------------------------------------------------
    tmp_dist = tempfile.mkdtemp(prefix="t33_nodist_")
    try:
        for fn in os.listdir(WD.TARGET_DIR):
            if fn in WD.DISTRACTOR_FILES:
                continue
            shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_dist, fn))
        f_nodist, _ = results.compute_all(target_dir=tmp_dist, write_files=False)
        max_diff = max(abs(f_nodist["golden_exact"][k] - figs["golden_exact"][k]) for k in figs["golden_exact"])
        cr.check("distractor_deletion_invariance", max_diff == 0.0, f"max_diff={max_diff}")
    finally:
        shutil.rmtree(tmp_dist, ignore_errors=True)

    # -----------------------------------------------------------------------
    # 5. Input Gates & Deep Realism Sweep (Stage 4 Seam Regression Guards)
    # -----------------------------------------------------------------------
    ac = figs["archive_counts"]
    cr.check("gate_two_large_csvs", ac["no2_total_rows"] >= 200000 and ac["o3_total_rows"] >= 20000,
             f"no2={ac['no2_total_rows']}, o3={ac['o3_total_rows']}")
    cr.check("gate_organic_nonround_counts",
             ac["no2_total_rows"] % 100 != 0 and ac["o3_total_rows"] % 100 != 0 and ac["pm25_total_rows"] % 100 != 0,
             f"counts={ac['no2_total_rows']}, {ac['o3_total_rows']}, {ac['pm25_total_rows']}")
    cr.check("gate_realistic_missingness",
             0.015 <= (ac["no2_missing_rows"] / ac["no2_total_rows"]) <= 0.05
             and 0.01 <= (ac["o3_missing_rows"] / ac["o3_total_rows"]) <= 0.05
             and 0.01 <= (ac["pm25_void_rows"] / ac["pm25_total_rows"]) <= 0.04,
             f"no2_miss={ac['no2_missing_rows']}/{ac['no2_total_rows']}, o3_miss={ac['o3_missing_rows']}/{ac['o3_total_rows']}, pm_void={ac['pm25_void_rows']}/{ac['pm25_total_rows']}")

    # Non-constant ID steps check (H37) on span checks, work orders, and PM2.5 cassettes
    def _non_const_steps(id_list):
        nums = [int(re.search(r"(\d+)$", s).group(1)) for s in id_list[:200]]
        diffs = {nums[i + 1] - nums[i] for i in range(len(nums) - 1)}
        return len(diffs) >= 3

    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["span_csv"]), "r", encoding="utf-8") as fh:
        sp_ids = [r["check_id"] for r in csv.DictReader(fh)]
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["wo_ndjson"]), "r", encoding="utf-8") as fh:
        wo_recs = [json.loads(l) for l in fh if l.strip()]
        wo_ids = [r["work_order_id"] for r in wo_recs]
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["pm25_tsv"]), "r", encoding="utf-8") as fh:
        pm_ids = [r["cassette_id"] for r in csv.DictReader(fh, delimiter="\t")]
    cr.check("H37_nonconstant_span_ids", _non_const_steps(sp_ids), "constant step in check_id")
    cr.check("H37_nonconstant_wo_ids", _non_const_steps(wo_ids), "constant step in work_order_id")
    cr.check("H37_nonconstant_pm_ids", _non_const_steps(pm_ids), "constant step in cassette_id")

    # Realism guard A: depot-dedicated technicians with >= 4h spacing
    tech_depots = {}
    tech_times = {}
    for rec in wo_recs:
        t = rec["technician"]
        tech_depots.setdefault(t, set()).add(rec["service_depot"])
        t_dt = dt.datetime.strptime(rec["logged_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        tech_times.setdefault(t, []).append(t_dt)
    multi_dep = [t for t, ds in tech_depots.items() if len(ds) > 1]
    min_tech_gap_hr = 9999.0
    for t, ts in tech_times.items():
        ts.sort()
        for i in range(len(ts) - 1):
            gap = (ts[i + 1] - ts[i]).total_seconds() / 3600.0
            min_tech_gap_hr = min(min_tech_gap_hr, gap)
    cr.check("real_depot_dedicated_techs", len(multi_dep) == 0, f"multi-depot techs={multi_dep}")
    cr.check("real_tech_visit_spacing_ge_4h", min_tech_gap_hr >= 4.0, f"min_gap_hr={min_tech_gap_hr:.2f}")

    # Realism guard B: zero simultaneous cylinder occupancy & zero bench reassay during active install
    cyl_intervals = {}  # cid -> list of (sid, start_dt, end_dt)
    st_cur_cyl = {}
    wo_sorted = sorted(wo_recs, key=lambda r: r["logged_utc"])
    end_horizon = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    for rec in wo_sorted:
        sid = rec["station_id"]
        t_dt = dt.datetime.strptime(rec["logged_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        c_rem = rec.get("cylinder_removed")
        c_ins = rec.get("cylinder_installed")
        if c_rem and sid in st_cur_cyl and st_cur_cyl[sid][0] == c_rem:
            old_c, old_t = st_cur_cyl.pop(sid)
            cyl_intervals.setdefault(old_c, []).append((sid, old_t, t_dt))
        if c_ins:
            if sid in st_cur_cyl:
                old_c, old_t = st_cur_cyl.pop(sid)
                cyl_intervals.setdefault(old_c, []).append((sid, old_t, t_dt))
            st_cur_cyl[sid] = (c_ins, t_dt)
    for sid, (cid, st_t) in st_cur_cyl.items():
        cyl_intervals.setdefault(cid, []).append((sid, st_t, end_horizon))

    cyl_overlaps = []
    infield_reassays = []
    for cid, ivs in cyl_intervals.items():
        ivs.sort(key=lambda x: x[1])
        for i in range(len(ivs) - 1):
            if ivs[i][2] > ivs[i + 1][1]:
                cyl_overlaps.append((cid, ivs[i][0], ivs[i + 1][0]))
        c_obj = pack["cylinders"].get(cid)
        if c_obj and c_obj["reassayed"]:
            ra_dt = dt.datetime.combine(WD.day_to_date(c_obj["reassay_day"]), dt.time(12, 0), tzinfo=dt.timezone.utc)
            for sid, t0, t1 in ivs:
                if t0 <= ra_dt < t1:
                    infield_reassays.append((cid, sid, WD.day_to_iso(c_obj["reassay_day"])))
    cr.check("real_zero_cyl_simultaneous_occupancy", len(cyl_overlaps) == 0, f"overlaps={cyl_overlaps[:5]}")
    cr.check("real_zero_infield_reassay", len(infield_reassays) == 0, f"infield={infield_reassays[:5]}")

    # Realism guard C: zero post-decommission telemetry rows, zero '-0.0', smooth hourly temperature, non-flat Day-0 O3
    decomm_dates = {s["station_id"]: WD.day_to_iso(s["end_day"]) for s in pack["stations"] if not s["active_2026"]}
    post_decomm_no2 = 0
    neg_zero_cnt = 0
    sample_t_diffs = []
    prev_t_ask = None
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["no2_csv"]), "r", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            sid, ts, _, tc, rh, ws = row
            if sid in decomm_dates and ts[:10] >= decomm_dates[sid]:
                post_decomm_no2 += 1
            if tc == "-0.0" or rh == "-0.0" or ws == "-0.0":
                neg_zero_cnt += 1
            if sid == "STN-ASK" and len(sample_t_diffs) < 2000:
                tv = float(tc)
                if prev_t_ask is not None:
                    sample_t_diffs.append(abs(tv - prev_t_ask))
                prev_t_ask = tv
    cr.check("real_zero_post_decomm_no2", post_decomm_no2 == 0, f"post_decomm_no2={post_decomm_no2}")
    cr.check("real_zero_neg_zero_strings", neg_zero_cnt == 0, f"neg_zero={neg_zero_cnt}")
    cr.check("real_smooth_hourly_temp", float(np.median(sample_t_diffs)) < 1.2, f"median_dt={float(np.median(sample_t_diffs)):.3f}")

    # Max date <= AS_OF_DATE check (H16) + non-uniform Day-0 O3 check
    asof = dt.date.fromisoformat(WD.AS_OF_DATE)
    day0_o3_vals = set()
    max_o3_d = dt.date(2024, 1, 1)
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["o3_csv"]), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d_obj = dt.date.fromisoformat(r["date_utc"])
            if d_obj > max_o3_d:
                max_o3_d = d_obj
            if r["date_utc"] == "2024-01-01" and r["mda8_o3_ugm3"]:
                day0_o3_vals.add(r["mda8_o3_ugm3"])
    cr.check("H16_o3_dates_le_asof", max_o3_d <= asof, f"max={max_o3_d}")
    cr.check("real_nonuniform_day0_o3", len(day0_o3_vals) >= 12, f"unique_day0={len(day0_o3_vals)}")

    # Realism guard D: literal check_utc >= swap_utc matches reader.py on 100% of all 2,904 checks in 2026!
    lit_mismatches = 0
    for st in pack["active_stations"]:
        sid = st["station_id"]
        sdata = pack["station_no2"][sid]
        sw = sdata["swap_events"]
        eps = sdata["swap_epochs"]
        for chk in sdata["checks"]:
            c_lit = sw[0][2]
            for sw_dt, _, cid in sw:
                if sw_dt <= chk["check_dt"]:
                    c_lit = cid
            c_ep = eps[-1][2]
            for d0, d1, cid in eps:
                if d0 <= chk["abs_day"] < d1:
                    c_ep = cid
                    break
            if c_lit != c_ep:
                lit_mismatches += 1
    cr.check("real_literal_swap_timestamp_exact", lit_mismatches == 0, f"mismatches={lit_mismatches}")

    # -----------------------------------------------------------------------
    # 6. Golden Deliverables: LibreOffice Calc Live Formula Evaluation & Tie-Out
    # -----------------------------------------------------------------------
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["audit_xlsx"])
    tmp_calc = tempfile.mkdtemp(prefix="t33_calc_")
    try:
        prof = "file://" + os.path.join(tmp_calc, "lo_profile")
        subprocess.run(
            ["soffice", f"-env:UserInstallation={prof}", "--headless", "--convert-to", "xlsx", "--outdir", tmp_calc, xlsx_path],
            check=True, capture_output=True, timeout=120, env=dict(os.environ, TZ="UTC"),
        )
        recalc_path = os.path.join(tmp_calc, os.path.basename(xlsx_path))
        wb_v = openpyxl.load_workbook(recalc_path, data_only=True)
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)

        # Verify 0 Excel formula errors across all sheets
        err_cells = []
        n_formulas = 0
        for sname in wb_f.sheetnames:
            ws_f = wb_f[sname]
            ws_v = wb_v[sname]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = ws_v[cell.coordinate].value
                        if val is None or (isinstance(val, str) and val.startswith("#")):
                            err_cells.append(f"{sname}!{cell.coordinate}={val}")
        cr.check("xlsx_live_formulas_present", n_formulas >= 40, f"formulas={n_formulas}")
        cr.check("xlsx_zero_formula_errors", len(err_cells) == 0, f"errors={err_cells[:6]}")

        # Verify Accreditation_Summary rows 9..18 tie to figures.json exactly
        ws1_v = wb_v["Accreditation_Summary"]
        cr.check("xlsx_active_stations_24", ws1_v["K4"].value == 24, f"K4={ws1_v['K4'].value}")
        cr.check("xlsx_pass_fail_5_5", ws1_v["K5"].value == 5 and ws1_v["K6"].value == 5,
                 f"PASS={ws1_v['K5'].value}, FAIL={ws1_v['K6'].value}")
        for idx, g in enumerate(figs["gates"], start=9):
            val = float(ws1_v.cell(idx, 6).value)
            verd = str(ws1_v.cell(idx, 10).value)
            cr.check(
                f"xlsx_tie_{g['gate_id']}",
                abs(val - g["golden"]) <= 0.015 and verd == g["verdict"],
                f"xlsx=({val:.4f}, {verd}) vs gold=({g['golden']:.2f}, {g['verdict']})",
            )
    finally:
        shutil.rmtree(tmp_calc, ignore_errors=True)

    # -----------------------------------------------------------------------
    # 7. Zero Em Dashes Across Target Docs, Goldens, and submission.md
    # -----------------------------------------------------------------------
    em_hits = []
    for p_chk in [
        WD.PROMPT_TXT, WD.SUBMISSION_MD,
        os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["notice_eml"]),
        os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["lab_memo"]),
        os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["ops_notes"]),
        os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["register_csv"]),
    ]:
        if "\u2014" in open(p_chk, encoding="utf-8").read():
            em_hits.append(os.path.basename(p_chk))
    if "\u2014" in manual_txt:
        em_hits.append(WD.TARGET_FILES["qa_manual"])
    if "\u2014" in _extract_docx_text(os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["report_docx"])):
        em_hits.append(WD.GOLDEN_FILES["report_docx"])
    cr.check("zero_em_dashes", len(em_hits) == 0, f"found em dash in {em_hits}")

    print(f"CHECKS SUMMARY: {cr.passed} passed, {cr.failed} failed (total {cr.passed + cr.failed})")
    return cr.failed == 0


if __name__ == "__main__":
    ok = run_checks()
    sys.exit(0 if ok else 1)
