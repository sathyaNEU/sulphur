#!/usr/bin/env python3
"""task33/generator/checks.py: Comprehensive Stage 3 & Stage 5 verification suite for Architecture 10.

Asserts:
  - Bar block R1..R7 (raw material, neutral mess, hurried failures, no plants, no one thing, one-fact test, rivals)
  - All semantic fork rows SF1..SF8
  - Positive-control absence checks on AURC_Recalibration_Governance_FY27.pdf and scada_logger_audit_2022_2026.log
  - Distractor deletion invariance test
  - Input gates, realism sweep, H37 non-constant ID/timestamp checks, zero em dashes, zero leak columns
  - Live LibreOffice Calc recalculation on aurc_recalibration_trajectory.xlsx (0 formula errors, exact tie-out)
  - Exact tie-out across aurc_recalibration_schedule.csv, aurc_recalibration_trajectory.xlsx,
    aurc_recalibration_brief.pptx, submission.md, figures.json, and effort.json
"""
import csv
import datetime as dt
import json
import math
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
from pypdf import PdfReader
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402


class CheckRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warns = 0

    def ok(self, label, cond, detail=""):
        if cond:
            self.passed += 1
        else:
            self.failed += 1
            print(f"FAIL  {label}: {detail}")

    def warn(self, label, detail=""):
        self.warns += 1
        print(f"WARN  {label}: {detail}")

    def summary(self):
        print(f"CHECKS SUMMARY: {self.passed} PASS, {self.failed} FAIL, {self.warns} WARN")
        return self.failed == 0


def _pdf_text(pdf_path):
    r = PdfReader(pdf_path)
    pypdf_txt = "\n".join(pg.extract_text() or "" for pg in r.pages)
    res = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True)
    return pypdf_txt, res.stdout


def main():
    ck = CheckRunner()
    with open(WD.FIGURES_JSON, "r", encoding="utf-8") as fh:
        figs = json.load(fh)
    with open(WD.EFFORT_JSON, "r", encoding="utf-8") as fh:
        eff = json.load(fh)
    with open(WD.METADATA_JSON, "r", encoding="utf-8") as fh:
        meta = json.load(fh)
    with open(WD.SUBMISSION_MD, "r", encoding="utf-8") as fh:
        sub_txt = fh.read()
    with open(WD.PROMPT_TXT, "r", encoding="utf-8") as fh:
        prompt_txt = fh.read()

    P = reader.read_pack(WD.TARGET_DIR)
    W = core.world(WD.SEED)

    # ------------------------------------------------------------------
    # 1. Input gates & manifest
    # ------------------------------------------------------------------
    target_files = sorted(os.listdir(WD.TARGET_DIR))
    ck.ok("IG1_file_count", len(target_files) >= 10, f"got {len(target_files)}")
    ck.ok("IG2_exact_manifest", set(target_files) == set(WD.TARGET_FILES.values()), str(set(target_files) ^ set(WD.TARGET_FILES.values())))
    exts = {os.path.splitext(f)[1].lower() for f in target_files}
    ck.ok("IG3_format_diversity", len(exts) >= 6, f"exts={sorted(exts)}")
    ck.ok("IG4_large_csv_1", P["s1"]["n_csv_rows"] >= 20000, str(P["s1"]["n_csv_rows"]))
    ck.ok("IG5_large_csv_2", P["s3"]["n_csv_rows"] >= 20000, str(P["s3"]["n_csv_rows"]))
    ck.ok("IG6_two_distractors", len(meta["distractor_files"]) == 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        ck.ok(f"IG7_distractor_present_{df}", os.path.exists(os.path.join(WD.TARGET_DIR, df)), df)

    # ------------------------------------------------------------------
    # 2. Pack-to-core round-trip fidelity (zero serialization drift)
    # ------------------------------------------------------------------
    ck.ok("RT1_s1_R_obs", float(np.max(np.abs(W["s1"]["R_obs"] - P["s1"]["R_obs"]))) < 1e-4, "R_obs drift")
    ck.ok("RT2_s1_episodes", len(W["s1"]["episodes"]) == len(P["s1"]["episodes"]), "episode count")
    ck.ok("RT3_s2_X_amb", float(np.max(np.abs(W["s2"]["X_amb"] - P["s2"]["X_amb"]))) < 1e-5, "X_amb drift")
    ck.ok("RT4_s2_Z_bat", float(np.max(np.abs(W["s2"]["Z_bat"] - P["s2"]["Z_bat"]))) < 1e-5, "Z_bat drift")
    ck.ok("RT5_s2_D", float(np.max(np.abs(W["s2"]["D"] - P["s2"]["D"]))) < 1e-4, "D drift")
    ck.ok("RT6_s2_Y", float(np.max(np.abs(W["s2"]["Y"] - P["s2"]["Y"]))) < 1e-5, "Y drift")
    ck.ok("RT7_s3_K", float(np.max(np.abs(W["s3"]["K"] - P["s3"]["K"]))) < 1e-5, "K drift")
    ck.ok("RT7_s3_L", float(np.max(np.abs(W["s3"]["L"] - P["s3"]["L"]))) < 1e-5, "L drift")
    ck.ok("RT7_s3_M", float(np.max(np.abs(W["s3"]["M"] - P["s3"]["M"]))) < 1e-4, "M drift")
    ck.ok("RT7_s3_Y", float(np.max(np.abs(W["s3"]["Y"] - P["s3"]["Y"]))) < 1e-5, "Y drift")
    ck.ok("RT8_s3_k_sched", float(np.max(np.abs(W["s3"]["k_sched"] - P["s3"]["k_sched"]))) < 1e-3, "k_sched drift")
    ck.ok("RT8_s3_l_plan", float(np.max(np.abs(W["s3"]["l_plan"] - P["s3"]["l_plan"]))) < 1e-5, "l_plan drift")

    # ------------------------------------------------------------------
    # 3. Bar Block R1..R7
    # ------------------------------------------------------------------
    # R1: Raw material (no shipped column holds any graded result)
    leak_cols = {"true_origin", "victim", "cascade_flag", "is_cascade", "w_latent", "v_endog", "q90_hat", "alpha_s", "lambda_2", "is_correct", "omega", "fouling_w", "eta_markov"}
    for fname in ("spectral_resid", "cavity_csv", "dist_baro"):
        with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES[fname]), "r", encoding="utf-8") as fh:
            hdr = [h.lower() for h in next(csv.reader(fh))]
        ck.ok(f"R1_clean_hdr_{fname}", not (set(hdr) & leak_cols) and not any("_temp_" in h for h in hdr), str(hdr))
    for fname in ("battery_tsv", "dist_coupons"):
        with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES[fname]), "r", encoding="utf-8") as fh:
            hdr = [h.lower() for h in next(csv.reader(fh, delimiter="\t"))]
        ck.ok(f"R1_clean_hdr_{fname}", not (set(hdr) & leak_cols) and not any("_temp_" in h for h in hdr), str(hdr))
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["spectral_alerts"]), "r", encoding="utf-8") as fh:
        first_rec = json.loads(fh.readline())
    ck.ok("R1_clean_ndjson_keys", not (set(k.lower() for k in first_rec.keys()) & leak_cols), str(first_rec.keys()))

    # R2: Neutral mess / Layer 1 conformance exact counts
    ck.ok("R2_mw_cm2_rows", P["s1"]["n_mw_cm2"] == 4320, str(P["s1"]["n_mw_cm2"]))
    ck.ok("R2_sqlite_union", P["s2"]["n_legacy"] + P["s2"]["n_v2"] == 12000 and P["s2"]["n_legacy"] > 5000 and P["s2"]["n_v2"] > 5000,
          f"legacy={P['s2']['n_legacy']} v2={P['s2']['n_v2']}")
    ck.ok("R2_battery_join", P["s2"]["n_battery"] == 12000, str(P["s2"]["n_battery"]))
    ck.ok("R2_cavity_mv_rows", P["s3"]["n_mv"] == 2880, str(P["s3"]["n_mv"]))

    # R3: Hurried figures outside every graded band by wide margin
    for r_item in eff["results"]:
        if "band" not in r_item:
            continue
        lo, hi = r_item["band"]
        g = r_item["golden"]
        h = r_item["passes"]["careful"]
        ck.ok(f"R3_golden_in_band_{r_item['id']}", lo <= g <= hi, f"g={g} band=[{lo},{hi}]")
        ck.ok(f"R3_hurried_out_band_{r_item['id']}", (h < lo - 0.5) or (h > hi + 0.5), f"h={h} band=[{lo},{hi}]")

    # R4: No plant / no swapped series / opposite-direction multi-site footprint
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    ck.ok("R4_s1_footprint_all_upstream", all(s1["golden_by_obs"][o] > s1["shortcuts"]["hurried"]["by_obs"][o] + 40.0 for o in core.UPSTREAM_TIER),
          str(s1["golden_by_obs"]))
    ck.ok("R4_s2_footprint_all_upgraded", all(s2["golden_by_obs"][o] < s2["shortcuts"]["hurried"][o] - 10.0 for o in ("Atacama Crest", "Elqui Ridge", "Huasco Bench", "Pampa Salar")),
          str(s2["golden_by_obs"]))
    ck.ok("R4_s3_footprint_high_alt", all(s3["golden_q6_by_obs"][o] > s3["shortcuts_q6"]["hurried"][o] + 25.0 for o in ("Atacama Crest", "Elqui Ridge", "Huasco Bench", "Pampa Salar")),
          str(s3["golden_q6_by_obs"]))
    ck.ok("R4_s3_footprint_coastal", all(s3["golden_q6_by_obs"][o] < s3["shortcuts_q6"]["hurried"][o] - 25.0 for o in ("Copiapo Mesa", "Taltal Bluff")),
          str(s3["golden_q6_by_obs"]))

    # R5: No one thing (each single stump fixed alone on reflex stays wrong call & <= 35/100)
    for j in eff["factorial"]["judgments"]:
        ck.ok(f"R5_necessary_{j['id']}", j["dropped"]["answer"] != eff["factorial"]["golden_answer"], str(j["dropped"]))
        ck.ok(f"R5_not_sufficient_{j['id']}", j["alone"]["answer"] != eff["factorial"]["golden_answer"] and len(j["alone"]["results_rescued"]) <= 2, str(j["alone"]))

    # R6: One-fact shortcuts (OFS) miss 100% of own step (and S1/S2 + S3 Poly3+M/2SLS/Dyn-AR1/OLS flip call)
    for sid, r_key in (("S1", "ofs_s1"), ("S2", "ofs_s2"), ("S3_poly3m", "poly3m_s3"), ("S3_2sls", "twosls_s3"), ("S3_dynar1", "dynar1_s3")):
        ck.ok(f"R6_shortcut_call_{sid}", figs["routes_summary"][r_key]["quarter"] != figs["recommended_quarter"], str(figs["routes_summary"][r_key]))
    ck.ok("R6_ofs_s1_miss", not (s1["bands_by_obs"]["Huasco Bench"][0] <= s1["shortcuts"]["ofs"]["by_obs"]["Huasco Bench"] <= s1["bands_by_obs"]["Huasco Bench"][1]), "S1 OFS in band")
    ck.ok("R6_ofs_s2_miss", not (s2["bands_by_obs"]["Atacama Crest"][0] <= s2["shortcuts"]["ofs"]["Atacama Crest"] <= s2["bands_by_obs"]["Atacama Crest"][1]), "S2 OFS in band")
    ck.ok(
        "R6_ofs_s3_miss_all6",
        all(not (s3["bands_q6_by_obs"][o][0] <= s3["shortcuts_q6"]["ofs"][o] <= s3["bands_q6_by_obs"][o][1]) for o in core.OBSERVATORIES),
        f"S3 OFS in band: {s3['shortcuts_q6']['ofs']}",
    )

    # R7: All 64 defensible rivals unanimous on 2029-Q1, all 6 +/-20% perturbations hold, archive diagnostics strong
    ck.ok("R7_64_variants_unanimous", figs["n_variants_battery"] == 64 and figs["n_variants_unanimous"] == 64,
          f"{figs['n_variants_unanimous']}/{figs['n_variants_battery']}")
    ck.ok("R7_6_forcing_hold", all(p["answer"] == figs["recommended_quarter"] for p in figs["forcing_perturbations"]),
          str(figs["forcing_perturbations"]))
    ck.ok("R7_diag_s1_asym", s1["hb_tb_lag3_asym"] > 0.10, str(s1["hb_tb_lag3_asym"]))
    ck.ok("R7_diag_s2_excl", s2["diagnostics"]["excl_t_golden"] < 0.5 and s2["diagnostics"]["excl_t_naive_qr"] > 20.0 and s2["diagnostics"]["excl_t_2sls"] > 15.0,
          str(s2["diagnostics"]))
    s3d = s3["diagnostics"]
    ck.ok(
        "R7_diag_s3_acf",
        (
            s3d["s1_r2"] > 0.75
            and abs(s3d["s1_resid_ac1"]) < 0.05
            and s3d["ols_resid_ac1"] > 0.25
            and s3d["m_norm_golden"] < 0.03
            and s3d["m_norm_add_acf"] > 0.15
            and s3d["m_norm_ols"] > 0.40
            and s3d["corr_w2_L_add"] > 0.25
            and s3d["corr_w2_L_gold"] < 0.15
            and s3d["twosls_fs_f"] > 1000.0
        ),
        str(s3d),
    )

    # ------------------------------------------------------------------
    # 4. Semantic Fork assertions SF1..SF8 & Positive-Control Absence Checks
    # ------------------------------------------------------------------
    pdf_pypdf, pdf_layout = _pdf_text(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["governance_pdf"]))
    for label, raw_txt in (("pypdf", pdf_pypdf), ("pdftotext", pdf_layout)):
        txt = re.sub(r"\s+", " ", raw_txt)
        # Positive controls first (SF1..SF7)
        ck.ok(f"SF1_pos_horizon_{label}", "2027-Q4" in txt and "2030-Q2" in txt, "missing SF1 horizon")
        ck.ok(f"SF2_pos_rates_{label}", "1,820.0" in txt and "1.32" in txt and "2.02" in txt and "1.16" in txt, "missing SF2 rates")
        ck.ok(f"SF3_pos_single_origin_{label}", "physically originated" in txt and "double-counted" in txt, "missing SF3")
        ck.ok(f"SF4_pos_xamb0_{label}", "X_amb = 0" in txt and "90th-percentile" in txt, "missing SF4")
        ck.ok(f"SF5_pos_bsrn_{label}", "(-12.2, +12.2)" in txt and "365" in txt and "two-sided" in txt and "BSRN Continuous-Duty Protocol" in txt, "missing SF5")
        ck.ok(f"SF6_pos_units_{label}", "milliwatts per square centimeter" in txt and "millivolt" in txt, "missing SF6")
        ck.ok(f"SF7_pos_kw_{label}", "kilowatts" in txt and "Coordinated Universal Time" in txt, "missing SF7")
        # Absence checks (after positive control confirmed)
        for bad in (
            "IVQR", "Matern", "Rice", "Whittle", "CAR(2)", "de-synopt", "endogenous", "instrumental",
            "Ackerberg", "Caves", "Frazer", "Markov", "proxy", "GMM", "collider", "non-separable",
            "distractor", "observatory_barometric_precip", "domes_uv_transmittance_coupons",
            "heater_power_kw", "battery_reserve_idx", "sky_cooling_idx", "broadband_drift_wm2",
            "guard_heater_mw", "shutter_open_hr", "window_exposure_qtr",
        ):
            pat = r"\b" + re.escape(bad) + r"\b" if bad == "Rice" else re.escape(bad)
            ck.ok(f"ABS_pdf_{label}_{bad}", re.search(pat, txt, re.I) is None, f"found {bad} in PDF")

    log_txt = open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["audit_log"]), "r", encoding="utf-8").read()
    ck.ok("SF7_log_pos_control", "2024-07-01" in log_txt and "UTC-04:00" in log_txt, "log missing SF7 cutover/timezone")
    ck.ok(
        "SF8_log_heater_dispatch",
        (
            "throttles pyranometer dome-heater power from available battery reserve" in log_txt
            and "ground-level inverter shelters separate from the rooftop radiometer platforms" in log_txt
            and "feed only the DC power bus" in log_txt
            and "dew or frost" in log_txt
        ),
        "log missing SF8 heater-dispatch and isolation operational pin",
    )
    ck.ok(
        "SF5_log_cavity_protocol",
        (
            "2021-12-29T15:30:00Z" in log_txt
            and "2023-06-09T13:05:00Z" in log_txt
            and "trim aperture-open shutter duration automatically when optical-window dust or frost builds up" in log_txt
            and "steps up guard-heater milliwatts directly with current window fouling" in log_txt
            and "carries over across consecutive sunlit blocks with fresh deposition governed by passing Andean weather and wind" in log_txt
            and "window fouling magnifies cavity thermal error across all six Suprasil-300 units" in log_txt
        ),
        "log missing SF5 PMO6 hardware protocol pin",
    )
    for bad in (
        "IVQR", "Matern", "Rice", "Whittle", "endogenous", "instrumental", "instrument", "2SLS",
        "quantile", "confound", "Ackerberg", "Caves", "Frazer", "Markov", "proxy", "GMM", "collider",
        "non-separable", "monoton", "independently of", "uniquely and strictly", "rather than earlier",
        "heater_power_kw", "battery_reserve_idx",
        "guard_heater_mw", "shutter_open_hr", "window_exposure_qtr",
    ):
        ck.ok(f"ABS_log_{bad}", bad.lower() not in log_txt.lower(), f"found {bad} in log")

    # ------------------------------------------------------------------
    # 5. Distractor deletion invariance test
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as td:
        for fn in os.listdir(WD.TARGET_DIR):
            if fn in meta["distractor_files"]:
                continue
            shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(td, fn))
        P_nodist = reader.read_pack(td)
        s1_nd = core.estimate_step1(P_nodist["s1"], "golden")
        s2_nd = core.estimate_step2(P_nodist["s2"], "golden")
        s3_nd_mat, s3_nd_q6 = core.estimate_step3(P_nodist["s3"], "golden")
        ck.ok("DIST_s1_inv", abs(s1_nd["Huasco Bench"] - s1["golden_by_obs"]["Huasco Bench"]) < 0.01, "S1 moved")
        ck.ok("DIST_s2_inv", abs(s2_nd["Atacama Crest"] - s2["golden_by_obs"]["Atacama Crest"]) < 0.01, "S2 moved")
        ck.ok("DIST_s3_inv", abs(s3_nd_q6["Atacama Crest"] - s3["golden_q6_by_obs"]["Atacama Crest"]) < 0.01, "S3 moved")

    # ------------------------------------------------------------------
    # 6. Realism sweep & H37 checks (no leap day, non-constant IDs/times, unsorted certs, zero em dashes)
    # ------------------------------------------------------------------
    ck.ok("REAL1_no_leap_s1", all("2024-02-29" not in ts for ts in P["s1"]["slots"]), "leap day in s1")
    ck.ok("REAL2_no_leap_s3", all("2024-02-29" not in ts for ts in P["s3"]["slots"]), "leap day in s3")

    conn = sqlite3.connect(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["dome_db"]))
    cur = conn.cursor()
    ac_ts = [r[0] for r in cur.execute("SELECT check_utc FROM legacy_dome_checks WHERE observatory='Atacama Crest' ORDER BY check_utc").fetchall()]
    ac_ids = [r[0] for r in cur.execute("SELECT check_id FROM legacy_dome_checks WHERE observatory='Atacama Crest' ORDER BY check_utc").fetchall()]
    all_ts_db = [r[0] for r in cur.execute("SELECT check_utc FROM legacy_dome_checks UNION ALL SELECT check_utc FROM v2_dome_checks").fetchall()]
    conn.close()
    ck.ok("REAL3_no_leap_db", all("2024-02-29" not in ts for ts in all_ts_db), "leap day in db")
    ck.ok("REAL4_db_max_date", max(all_ts_db) <= "2026-12-31T23:59:59Z", max(all_ts_db))
    ts_deltas = set()
    for a, b in zip(ac_ts[:-1], ac_ts[1:]):
        ta = dt.datetime.strptime(a, "%Y-%m-%dT%H:%M:%SZ")
        tb = dt.datetime.strptime(b, "%Y-%m-%dT%H:%M:%SZ")
        ts_deltas.add(int((tb - ta).total_seconds()))
    ck.ok("H37_nonconstant_db_ts", len(ts_deltas) > 50, f"unique deltas={len(ts_deltas)}")
    id_nums = [int(x.split("-")[-1]) for x in ac_ids]
    id_steps = {b - a for a, b in zip(id_nums[:-1], id_nums[1:])}
    ck.ok("H37_nonconstant_db_ids", len(id_steps) > 3, f"id_steps={id_steps}")

    # Certs unsorted & cert_id year aligned to effective_date year
    with open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["cavity_certs"]), "r", encoding="utf-8") as fh:
        certs = json.load(fh)
    unsorted_cnt = 0
    year_aligned = True
    for entry in certs["cavity_instruments"]:
        dates = [r["effective_date"] for r in entry["calibration_revisions"]]
        if dates != sorted(dates):
            unsorted_cnt += 1
        for r in entry["calibration_revisions"]:
            cid_yr = r["cert_id"].split("-")[2]
            eff_yr = r["effective_date"][:4]
            if cid_yr != eff_yr:
                year_aligned = False
    ck.ok("REAL5_certs_unsorted", unsorted_cnt >= 4, f"unsorted={unsorted_cnt}")
    ck.ok("REAL6_cert_id_year_aligned", year_aligned, "cert_id year mismatch")

    # Zero em dashes across text artifacts
    for name, txt in (
        ("submission.md", sub_txt),
        ("prompt.txt", prompt_txt),
        ("metadata.json", json.dumps(meta)),
        ("pdf_text", pdf_pypdf),
        ("audit_log", log_txt),
    ):
        ck.ok(f"HYG_no_emdash_{name}", "\u2014" not in txt, f"em dash in {name}")
    ck.ok("HYG_prompt_ascii", all(ord(c) < 128 for c in prompt_txt), "non-ASCII in prompt.txt")

    # ------------------------------------------------------------------
    # 7. Golden Deliverables & Live LibreOffice Calc Formula Audit
    # ------------------------------------------------------------------
    # CSV tie-out
    csv_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["schedule_csv"])
    with open(csv_path, "r", encoding="utf-8") as fh:
        csv_rows = list(csv.DictReader(fh))
    ck.ok("GOLD1_csv_11_rows", len(csv_rows) == 11, str(len(csv_rows)))
    for cr, fr in zip(csv_rows, figs["cost_trajectory"]):
        ck.ok(f"GOLD1_csv_tie_{fr['quarter']}",
              cr["campaign_quarter"] == fr["quarter"] and abs(float(cr["total_annualized_qa_cost_clp_m"]) - fr["total_cost_m"]) < 0.015,
              f"csv={cr['total_annualized_qa_cost_clp_m']} fig={fr['total_cost_m']}")

    # XLSX live LibreOffice Calc recalculation
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["workbook"])
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_path],
            capture_output=True, text=True, check=True,
        )
        recalc_path = os.path.join(td, os.path.basename(xlsx_path))
        wb_calc = openpyxl.load_workbook(recalc_path, data_only=True)
        err_cells = []
        for sname in wb_calc.sheetnames:
            ws = wb_calc[sname]
            for row in ws.iter_rows(values_only=False):
                for cell in row:
                    v = cell.value
                    if isinstance(v, str) and any(tok in v for tok in ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")):
                        err_cells.append(f"{sname}!{cell.coordinate}={v}")
        ck.ok("GOLD2_calc_zero_errors", len(err_cells) == 0, str(err_cells[:10]))

        # Verify live calculated values against figures.json
        ws_ex = wb_calc["Executive_Summary"]
        ck.ok("GOLD2_exec_call", ws_ex["B8"].value == figs["recommended_quarter"], str(ws_ex["B8"].value))
        ck.ok("GOLD2_exec_cost", abs(float(ws_ex["B9"].value) - figs["cost_optimal_m"]) < 0.02, f"{ws_ex['B9'].value} vs {figs['cost_optimal_m']}")
        ck.ok("GOLD2_exec_hup", abs(float(ws_ex["B12"].value) - s1["H_up_golden"]) < 0.02, f"{ws_ex['B12'].value} vs {s1['H_up_golden']}")
        ck.ok("GOLD2_exec_bb_camp", abs(float(ws_ex["B14"].value) - s2["bb_campaign_cost_m"]) < 0.05, f"{ws_ex['B14'].value} vs {s2['bb_campaign_cost_m']}")
        ck.ok("GOLD2_exec_q6_disp", abs(float(ws_ex["B15"].value) - s3["network_q6_golden"]) < 0.05, f"{ws_ex['B15'].value} vs {s3['network_q6_golden']}")

        ws_tr = wb_calc["Renewal_Cost_Trajectory"]
        for idx, fr in enumerate(figs["cost_trajectory"]):
            r = 5 + idx
            val = float(ws_tr.cell(row=r, column=7).value)
            ck.ok(f"GOLD2_traj_calc_{fr['quarter']}", abs(val - fr["total_cost_m"]) < 0.05, f"calc={val:.2f} fig={fr['total_cost_m']:.2f}")

        ws_bb = wb_calc["Broadband_Heater_Q90"]
        for i, obs in enumerate(core.OBSERVATORIES):
            val = float(ws_bb.cell(row=7 + i, column=6).value)
            ck.ok(f"GOLD2_bb_calc_{obs}", abs(val - s2["golden_by_obs"][obs]) < 0.02, f"calc={val:.3f} fig={s2['golden_by_obs'][obs]:.2f}")

        ws_cv = wb_calc["Cavity_Watchdog_Dispatches"]
        for i, obs in enumerate(core.OBSERVATORIES):
            val = float(ws_cv.cell(row=7 + i, column=7).value)
            ck.ok(f"GOLD2_cav_calc_{obs}", abs(val - s3["golden_q6_by_obs"][obs]) < 0.02, f"calc={val:.3f} fig={s3['golden_q6_by_obs'][obs]:.2f}")
        wb_calc.close()

    # PPTX check
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["briefing"])
    prs = Presentation(pptx_path)
    ck.ok("GOLD3_pptx_6_slides", len(prs.slides) == 6, str(len(prs.slides)))
    all_pptx_txt = "\n".join(
        sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    ck.ok("GOLD3_pptx_call", figs["recommended_quarter"] in all_pptx_txt and f"{figs['cost_optimal_m']:,.2f}" in all_pptx_txt, "missing call/cost in pptx")
    ck.ok("GOLD3_pptx_no_emdash", "\u2014" not in all_pptx_txt, "em dash in pptx")

    # Zips manifest check
    if os.path.exists(WD.TARGET_ZIP):
        with zipfile.ZipFile(WD.TARGET_ZIP, "r") as zf:
            ck.ok("ZIP1_target_members", set(zf.namelist()) == set(WD.TARGET_FILES.values()), str(zf.namelist()))
    if os.path.exists(WD.GOLDEN_ZIP):
        with zipfile.ZipFile(WD.GOLDEN_ZIP, "r") as zf:
            ck.ok("ZIP2_golden_members", set(zf.namelist()) == set(WD.GOLDEN_FILES.values()), str(zf.namelist()))

    if not ck.summary():
        sys.exit(1)


if __name__ == "__main__":
    main()
