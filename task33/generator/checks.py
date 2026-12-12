#!/usr/bin/env python3
"""task33/generator/checks.py: Comprehensive 100+ assertion verification suite for task33 Architecture 7.
Covers:
  - Exact parity with frozen core.evaluate(core.world(SEED)) across all 21 subsystem estimates, 7 totals, bands, and F1-F3
  - Input gates (14 usable files, 3 formats across 2+ categories, 2+ large messy CSVs, 2 unlabelled distractors, 0 dictionary/manifest names)
  - Bar Block R1 through R7
  - Every Semantic Fork row SF1 through SF12 (explicitly labelled for precut.py)
  - Positive + negative text controls via pdftotext -layout (PDF) and python-docx (DOCX), plus Gate G on observatory_network_bulletin.csv
  - Realism sweep (no ISO dates past AS_OF 2027-01-14, varied check counts, physical pressure bounds, zero em/en dashes, zero markdown tables)
  - Distractor deletion invariance (bit-for-bit identical figures & call with geomagnetic & seismic files deleted)
  - Golden CSV, 5-tab domain-native XLSX (live Excel formulas + headless LibreOffice Calc recalculation with 0 errors), and 6-slide PPTX
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
from docx import Document
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core as CORE  # noqa: E402
import reader as RD  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402

PASSED = []


def check(label, cond, detail=""):
    assert cond, f"FAIL [{label}]: {detail}"
    PASSED.append(label)


def _pdftotext(path):
    r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True)
    return r.stdout


def _docx_text(path):
    d = Document(path)
    return "\n".join(p.text for p in d.paragraphs if p.text.strip())


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    prompt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()

    # ------------------------------------------------------------------
    # 1. Exact parity with frozen core.py (world(SEED))
    # ------------------------------------------------------------------
    W = CORE.world(WD.SEED)
    spec, info = CORE.evaluate(W)
    r1_c, r2_c, r3_c = info["r1"], info["r2"], info["r3"]
    for obs in WD.OBSERVATORIES:
        check(f"parity_s1_{obs}", abs(fig["step1_golden"][obs] - r1_c["golden"][obs]) < 0.015, f"{fig['step1_golden'][obs]} vs {r1_c['golden'][obs]}")
        check(f"parity_s2_{obs}", abs(fig["step2_golden"][obs] - r2_c["golden"][obs]) < 0.015, f"{fig['step2_golden'][obs]} vs {r2_c['golden'][obs]}")
        check(f"parity_s3_{obs}", abs(fig["step3_golden"][obs] - r3_c["golden"][obs]) < 0.015, f"{fig['step3_golden'][obs]} vs {r3_c['golden'][obs]}")
        check(f"parity_tot_{obs}", abs(fig["total_golden"][obs] - info["golden"][obs]) < 0.02, f"{fig['total_golden'][obs]} vs {info['golden'][obs]}")
    check("parity_call_4_suspended", fig["call_suspended"] == ["Atacama Crest", "Elqui Ridge", "Huasco Bench", "Pampa Salar"])
    check("parity_call_3_certified", fig["call_certified"] == ["Copiapo Mesa", "Taltal Bluff", "Vallenar Basin"])

    # ------------------------------------------------------------------
    # 2. Input gates & manifest checks
    # ------------------------------------------------------------------
    tfiles = sorted(os.listdir(WD.TARGET_DIR))
    check("input_count_exact_14", len(tfiles) == 14, f"got {len(tfiles)}")
    check("input_exact_manifest", set(tfiles) == set(WD.TARGET_FILES.values()), f"diff={set(tfiles) ^ set(WD.TARGET_FILES.values())}")
    exts = {os.path.splitext(f)[1].lower() for f in tfiles}
    check("input_3_formats", {".csv", ".pdf", ".docx"} <= exts, str(exts))
    check("distractors_ge_2", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"distractor_unlabelled_{df}", all(w not in df.lower() for w in ("distract", "unused", "ignore", "decoy")), df)

    bad_dict_tokens = ("dictionary", "readme", "schema", "manifest", "notes", "glossary", "codebook", "crosswalk", "draft_2026")
    for fn in tfiles:
        check(f"no_dictionary_or_template_name_{fn}", all(tok not in fn.lower() for tok in bad_dict_tokens), fn)

    baro_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["barometry_csv"]), encoding="utf-8")) - 1
    res_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["residuals_csv"]), encoding="utf-8")) - 1
    pyr_n = sum(1 for _ in open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["pyranometer_csv"]), encoding="utf-8")) - 1
    check("large_csv_barometry_ge_58k", baro_n >= 58240, f"baro={baro_n}")
    check("large_csv_residuals_ge_76k", res_n >= 76650, f"res={res_n}")
    check("large_csv_pyranometer_ge_50k", pyr_n >= 50000, f"pyr={pyr_n}")

    # ------------------------------------------------------------------
    # 3. Bar Block R1 to R7
    # ------------------------------------------------------------------
    banned_cols = (
        "trigger_type", "delta_p", "pressurization_sign", "true_origin", "cascade_flag",
        "occupancy", "total_oot", "golden", "stump", "answer", "latent_state", "is_correct",
    )
    for fn in tfiles:
        if fn.endswith(".csv"):
            hdr = next(csv.reader(open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8")))
            hit = [c for c in hdr if any(tok in c.lower() for tok in banned_cols)]
            check(f"R1_no_answer_col_{fn}", not hit, str(hit))

    am = fig["archive_meta"]
    check("R1_archive_unique_counts", (
        am["drift_unique_rows"] == 5040
        and am["baro_unique_rows"] == 65520
        and am["residuals_unique_rows"] == 76650
        and am["manifest_rows"] == 140
    ), str(am))

    # Strict Pass 1 data-realism & archive integrity checks
    roster_rows = list(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["manifest_csv"]), encoding="utf-8")))
    roster_eids = [r["enclosure_id"].strip() for r in roster_rows]
    roster_prefix_ok = all(
        r["enclosure_id"].strip().startswith(f"ENC{WD.OBS_IDX[r['observatory'].strip()] + 1}")
        and 1 <= (int(r["enclosure_id"].strip().replace("ENC", "")) % 100) <= WD.N_ENC_HIST
        for r in roster_rows
    )
    obs_cnt_roster = {o: sum(1 for r in roster_rows if r["observatory"].strip() == o) for o in WD.OBSERVATORIES}
    check("R1_roster_140_unique_own_prefix", (
        len(roster_rows) == 140
        and len(set(roster_eids)) == 140
        and roster_prefix_ok
        and all(c == 20 for c in obs_cnt_roster.values())
    ), f"uniq={len(set(roster_eids))}, prefix={roster_prefix_ok}, counts={obs_cnt_roster}")

    P = RD.read_pack(WD.TARGET_DIR)
    check("R1_dust_aod_ge_015", float(np.min(P["s2"]["rows_D"])) >= 0.15, f"min_D={np.min(P['s2']['rows_D'])}")

    baro_csv_rows = list(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["barometry_csv"]), encoding="utf-8")))
    baro_dates = sorted({RD.parse_mixed_date(r["week_start_date"]) for r in baro_csv_rows})
    check("R1_baro_260_exact_mondays", (
        len(baro_dates) == 260
        and all(d.weekday() == 0 for d in baro_dates)
        and str(baro_dates[0]) == "2022-01-03"
        and str(baro_dates[-1]) == "2026-12-21"
    ), f"n={len(baro_dates)}, first={baro_dates[0]}, last={baro_dates[-1]}")

    # Reconcile instrument_mount_history installed_date against 2022 Q1 housing_age_yr
    mnt_rows = list(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["mounts_csv"]), encoding="utf-8")))
    earliest_inst = {}
    for r in mnt_rows:
        eid = r["enclosure_id"].strip()
        d_in = RD.parse_mixed_date(r["installed_date"])
        if eid not in earliest_inst or d_in < earliest_inst[eid]:
            earliest_inst[eid] = d_in
    q1_end = RD.dt.date(2022, 3, 31)
    max_age_diff_days = 0
    for k in range(len(P["s2"]["rows_enc"])):
        if int(P["s2"]["rows_q"][k]) == 0:
            eid = WD.enc_id(int(P["s2"]["rows_enc"][k]))
            exp_d = q1_end - RD.dt.timedelta(days=int(round(float(P["s2"]["rows_age"][k]) * 365.25)))
            max_age_diff_days = max(max_age_diff_days, abs((earliest_inst[eid] - exp_d).days))
    check("R1_mount_installed_reconciles_2022q1_age", len(earliest_inst) == 252 and max_age_diff_days <= 2, f"max_diff={max_age_diff_days}d")

    check("R1_step3_no_silent_tail", fig["step3_diag"]["trailing_gap_h"] <= 60, f"trailing_gap_h={fig['step3_diag']['trailing_gap_h']}")

    geo_rows = list(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["geomag_csv"]), encoding="utf-8")))
    geo_ts = sorted({r["timestamp_utc"].strip() for r in geo_rows})
    seis_rows = list(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["seismic_csv"]), encoding="utf-8")))
    seis_days = {RD.parse_mixed_date(r["survey_date"]).day for r in seis_rows}
    check("R1_distractors_realistic_campaign", (
        am["geomag_unique_rows"] == 5208
        and am["geomag_dup_rows"] > 0
        and len(geo_ts) == 744
        and geo_ts[0] == "2026-12-01T00:00:00Z"
        and geo_ts[-1] == "2026-12-31T23:00:00Z"
        and am["seismic_unique_rows"] == 420
        and am["seismic_dup_rows"] > 0
        and min(seis_days) >= 8 and max(seis_days) <= 23 and len(seis_days) >= 10
    ), f"geo_u={am['geomag_unique_rows']}, ts={geo_ts[0]}..{geo_ts[-1]}, seis_days={sorted(seis_days)}")

    check("R2_dups_present_and_cleaned", (
        am["pyranometer_dup_rows"] > 0 and am["drift_dup_rows"] > 0 and am["baro_dup_rows"] > 0
        and am["alerts_dup_rows"] > 0 and am["residuals_dup_rows"] > 0
    ))
    check("R2_hpa_rows_present_and_converted", am["baro_hpa_rows"] > 12000, str(am["baro_hpa_rows"]))

    rt = fig["routes"]
    for fid, obs, sk, bk in [
        ("F1_PampaSalar", "Pampa Salar", "s1", "step1_bands"),
        ("F2_VallenarBasin", "Vallenar Basin", "s1", "step1_bands"),
        ("F3_ElquiRidge", "Elqui Ridge", "s2", "step2_bands"),
        ("F4_CopiapoMesa", "Copiapo Mesa", "s2", "step2_bands"),
        ("F5_HuascoBench", "Huasco Bench", "s3", "step3_bands"),
        ("F6_TaltalBluff", "Taltal Bluff", "s3", "step3_bands"),
    ]:
        lo, hi = fig[bk][obs]
        rv = rt["reflex"][sk][obs]
        rgv = rt["rigorous"][sk][obs]
        check(f"R3_reflex_misses_{fid}", not (lo <= rv <= hi), f"reflex={rv} in [{lo}, {hi}]")
        check(f"R3_rigorous_misses_{fid}", not (lo <= rgv <= hi), f"rigorous={rgv} in [{lo}, {hi}]")
    check("R3_v6_scores_reflex_rigorous_10", rt["reflex"]["v6_score"] == 10.0 and rt["rigorous"]["v6_score"] == 10.0)

    # All-7-observatory rigorous band check: 0/7 in-band on every step
    for sk, bk in (("s1", "step1_bands"), ("s2", "step2_bands"), ("s3", "step3_bands")):
        in_b = sum(1 for o in WD.OBSERVATORIES if fig[bk][o][0] <= rt["rigorous"][sk][o] <= fig[bk][o][1])
        check(f"R3_rigorous_0of7_{sk}", in_b == 0, f"{in_b}/7 in-band")

    # R4: Positive + negative text controls on PDF & DOCX + Gate G on bulletin CSV
    pdf_txt = _pdftotext(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["terms_pdf"]))
    docx_txt = _docx_text(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["transmittal_docx"]))
    pdf_norm = re.sub(r"\s+", " ", pdf_txt)
    docx_norm = re.sub(r"\s+", " ", docx_txt)

    check("R4_pdf_pos_ctrl_terms", (
        "AURCC-ACC-2627" in pdf_norm
        and "420.0 hours per year" in pdf_norm
        and "15.0 W/m^2" in pdf_norm
        and "1 kPa = 10 hPa" in pdf_norm
        and "purge_operating_roster.csv" in pdf_norm
        and "solar_observing_calendar.csv" in pdf_norm
        and "spectral_duty_schedule.csv" in pdf_norm
        and "1,825 non-leap calendar days" in pdf_norm
        and "whether recorded at one observatory or across multiple observatories" in pdf_norm
        and "empirically consistent with the complete 2022 to 2026 observational archives" in pdf_norm
        and "David Jaramillo" in pdf_norm
    ), "Missing pinned clause in AURCC_Accreditation_Terms_FY26_27.pdf")
    check("R4_pdf_no_surface_summary_or_soft_hyphen", (
        "surface summary" not in pdf_norm.lower()
        and "\u00ad" not in pdf_txt
        and "\u2010" not in pdf_txt
        and "\u2011" not in pdf_txt
    ))
    check("R4_docx_pos_ctrl_transmittal", (
        "AURCC-ACC-2627" in docx_norm
        and "Francisco Almonacid" in docx_norm
        and "Paola C" in docx_norm
        and "DD-MM-YYYY" in docx_norm
        and "14 January 2027" in docx_norm
    ), "Missing transmittal control string in DOCX")

    forbidden_hints = [
        "mmpp", "expm", "markov", "poisson", "gamma", "glm", "barometric", "gauge pressure",
        "gauge-pressure", "altitude gradient", "altitude-masked", "elevation gradient", "synoptic",
        "own-norm", "cascade", "watchdog", "throttl", "huber", "cusum", "mad ", "stump", "golden",
        "decoy", "rubric", "falsification", "log-gap", "differential pressure", "pressuriz",
    ]
    for label, txt in (("terms_pdf", pdf_norm.lower()), ("transmittal_docx", docx_norm.lower())):
        for tok in forbidden_hints:
            check(f"R4_no_hint_{label}_{tok.strip()}", tok not in txt, f"Found {tok!r} in {label}")

    bul_rows = list(csv.DictReader(open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["bulletin_csv"]), encoding="utf-8")))
    bul_txt = open(os.path.join(WD.TARGET_DIR, WD.TARGET_FILES["bulletin_csv"]), encoding="utf-8").read()
    check("R4_bulletin_gate_g_alphabetical_no_call", (
        [r["observatory"] for r in bul_rows] == WD.OBSERVATORIES
        and "420" not in bul_txt and "SUSPEND" not in bul_txt and "CERTIFY" not in bul_txt
        and "surface summary" not in bul_txt.lower()
        and len({r["archive_note"] for r in bul_rows}) == 7
    ))

    # R5: No one thing (hidden factor outside deciding units + single drops & over-corrections flip)
    check("R5_factor_in_anchor_AtacamaCrest", (
        abs(fig["step1_golden"]["Atacama Crest"] - rt["reflex"]["s1"]["Atacama Crest"]) > 40.0
        and abs(fig["step2_golden"]["Atacama Crest"] - rt["reflex"]["s2"]["Atacama Crest"]) > 20.0
        and abs(fig["step3_golden"]["Atacama Crest"] - rt["reflex"]["s3"]["Atacama Crest"]) > 20.0
    ))
    check("R5_single_drops_flip_3_distinct", (
        all(rt[k]["call"] != fig["call_suspended"] for k in ("S1_dropped", "S2_dropped", "S3_dropped"))
        and len({tuple(rt[k]["call"]) for k in ("S1_dropped", "S2_dropped", "S3_dropped")}) == 3
    ))
    check("R5_overcorrections_flip", all(rt[k]["call"] != fig["call_suspended"] for k in ("over_S1", "over_S2", "over_S3")))

    # R6: One-fact test
    for k in ("S1_alone", "S2_alone", "S3_alone"):
        check(f"R6_single_fix_still_misses_{k}", rt[k]["call"] != fig["call_suspended"] and rt[k]["v6_score"] == 35.0, str(rt[k]))
    check("R6_one_fact_shortcut_ofs_S1", (
        rt["ofs_S1"]["call"] != fig["call_suspended"]
        and not (fig["step1_bands"]["Pampa Salar"][0] <= rt["ofs_S1"]["s1"]["Pampa Salar"] <= fig["step1_bands"]["Pampa Salar"][1])
        and not (fig["step1_bands"]["Vallenar Basin"][0] <= rt["ofs_S1"]["s1"]["Vallenar Basin"] <= fig["step1_bands"]["Vallenar Basin"][1])
    ))
    check("R6_one_fact_shortcut_ofs_S2", (
        rt["ofs_S2"]["call"] != fig["call_suspended"]
        and not (fig["step2_bands"]["Elqui Ridge"][0] <= rt["ofs_S2"]["s2"]["Elqui Ridge"] <= fig["step2_bands"]["Elqui Ridge"][1])
        and not (fig["step2_bands"]["Copiapo Mesa"][0] <= rt["ofs_S2"]["s2"]["Copiapo Mesa"] <= fig["step2_bands"]["Copiapo Mesa"][1])
    ))
    check("R6_one_fact_shortcut_ofs_S3", (
        rt["ofs_S3"]["call"] != fig["call_suspended"]
        and not (fig["step3_bands"]["Huasco Bench"][0] <= rt["ofs_S3"]["s3"]["Huasco Bench"] <= fig["step3_bands"]["Huasco Bench"][1])
        and not (fig["step3_bands"]["Taltal Bluff"][0] <= rt["ofs_S3"]["s3"]["Taltal Bluff"] <= fig["step3_bands"]["Taltal Bluff"][1])
    ))

    # R7: Rivals & falsification separation (96 Cartesian variants, min M/S >= 6.0x)
    check("R7_96_cartesian_0_flips", (
        fig["cartesian_variant_count"] == 96
        and fig["cartesian_flips"] == 0
        and fig["cartesian_min_clearance_h"] >= 40.0
        and fig["min_margin_to_spread_ratio"] >= 6.0
    ), f"count={fig['cartesian_variant_count']}, flips={fig['cartesian_flips']}, clr={fig['cartesian_min_clearance_h']}, ms={fig['min_margin_to_spread_ratio']}")
    check("R7_6_perturbations_0_flips", len(fig["perturbations"]) == 6 and all(p["holds"] for p in fig["perturbations"]))
    f_rat = fig["falsification"]["composite_rms_ratios"]
    check("R7_falsification_separation_ge_9x", f_rat["direct_over_golden"] >= 9.0 and f_rat["reflex_over_golden"] >= 11.0 and f_rat["rigorous_over_golden"] >= 11.0, str(f_rat))

    # ------------------------------------------------------------------
    # 4. Semantic Fork Assertions SF1 through SF12 (explicit labels for precut.py)
    # ------------------------------------------------------------------
    v1_m = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step1"}
    v2_m = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step2"}
    v3_m = {x["name"]: x["values"] for x in fig["single_step_variants"] if x["step"] == "step3"}

    check("SF1: 420.0 h/yr boundary equality pinned and >50 h margin", "greater than or equal to 420.0 hours per year" in pdf_norm and min(abs(r["margin_vs_420_h"]) for r in fig["observatory_table"]) >= 50.0)
    check("SF2: Step 1 occupancy x H_2027 pinned and F1 rules out shortcuts", "solar_observing_calendar.csv" in pdf_norm and abs(fig["falsification"]["F1_log_gap_ratio_contrast"]["golden"] - fig["falsification"]["F1_log_gap_ratio_contrast"]["obs"]) < 0.15)
    check("SF3: all 4 Step 1 MMPP variants inside bands", len(v1_m) == 4 and all(fig["step1_bands"][o][0] <= v1_m[vn][o] <= fig["step1_bands"][o][1] for vn in v1_m for o in WD.OBSERVATORIES))
    check("SF4: gap thinning fails call (long state-1 gaps informative)", rt["cutoff_gap_24h"]["call"] != fig["call_suspended"] and rt["cutoff_gap_6h"]["call"] != fig["call_suspended"])
    check("SF5: Layer 1 dedup, mixed date, and hPa->kPa clean with exact parity", am["baro_hpa_rows"] > 12000 and abs(fig["F1_PampaSalar_Pyranometer"] - r1_c["golden"]["Pampa Salar"]) < 0.01)
    check("SF6: Step 2 5-year quarterly climatology and age step pinned", "five-year (2022 to 2026) quarterly mean ambient temperature" in pdf_norm and "0.25 years" in pdf_norm)
    check("SF7: all 4 Step 2 directional-interaction variants inside bands", len(v2_m) == 4 and all(fig["step2_bands"][o][0] <= v2_m[vn][o] <= fig["step2_bands"][o][1] for vn in v2_m for o in WD.OBSERVATORIES))
    dp_wk = P["s2"]["supply_wk"] - P["s2"]["baro_wk"]
    check("SF8: every enclosure has constant physical gauge-pressure polarity across 260 weeks", bool(np.all((np.min(dp_wk, axis=1) > 0.0) | (np.max(dp_wk, axis=1) < 0.0))))
    check("SF9: Step 3 single episode_duration_h attributed once to origin", "attributed strictly once to the single observatory" in pdf_norm and "never double-counted" in pdf_norm)
    check("SF10: all 6 Step 3 de-synopted own-norm onset variants inside bands", len(v3_m) == 6 and all(fig["step3_bands"][o][0] <= v3_m[vn][o] <= fig["step3_bands"][o][1] for vn in v3_m for o in WD.OBSERVATORIES))
    check("SF11: geomagnetic and seismic pad logs excluded from scope", "geomagnetic fluxgate magnetometer logs and bedrock seismic microtremor surveys" in pdf_norm)
    check("SF12: unweighted sum E_total = E_pyranometer + E_enclosure + E_spectral pinned", "E_total = E_pyranometer + E_enclosure + E_spectral" in pdf_norm)

    # ------------------------------------------------------------------
    # 5. Realism sweep
    # ------------------------------------------------------------------
    check_counts = {o: fig["step1_diag"][o]["n_checks"] for o in WD.OBSERVATORIES}
    check("realism_varied_check_counts", len(set(check_counts.values())) == WD.N_OBS, str(check_counts))
    check("realism_baro_physical_bounds", float(np.min(P["s2"]["baro_wk"])) > 55.0 and float(np.max(P["s2"]["baro_wk"])) < 103.0)

    iso_re = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
    late_iso = []
    for fn in tfiles:
        if fn.endswith(".csv"):
            txt = open(os.path.join(WD.TARGET_DIR, fn), encoding="utf-8").read()
            for m in iso_re.finditer(txt):
                if m.group(1) > WD.AS_OF:
                    late_iso.append((fn, m.group(1)))
                    break
    check("realism_no_iso_date_after_asof", not late_iso, str(late_iso))
    check("realism_no_em_en_dash_docs", "\u2014" not in pdf_txt and "\u2013" not in pdf_txt and "\u2014" not in docx_txt and "\u2013" not in docx_txt)

    # ------------------------------------------------------------------
    # 6. Distractor deletion invariance
    # ------------------------------------------------------------------
    tmp_dir = tempfile.mkdtemp(prefix="t33-nodist-")
    try:
        for fn in tfiles:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(WD.TARGET_DIR, fn), os.path.join(tmp_dir, fn))
        for df in meta["distractor_files"]:
            open(os.path.join(tmp_dir, df), "w", encoding="utf-8").write("header\n")
        fig_nd, _ = results.compute_all(target_dir=tmp_dir, write_files=False)
        check("distractor_invariance_call", fig_nd["call_suspended"] == fig["call_suspended"])
        check("distractor_invariance_figures", (
            fig_nd["step1_golden"] == fig["step1_golden"]
            and fig_nd["step2_golden"] == fig["step2_golden"]
            and fig_nd["step3_golden"] == fig["step3_golden"]
        ))
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # 7. Golden deliverables reconciliation (CSV, XLSX + Calc, PPTX)
    # ------------------------------------------------------------------
    csv_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["csv"])
    xlsx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["xlsx"])
    pptx_path = os.path.join(WD.GOLDEN_DIR, WD.GOLDEN_FILES["pptx"])

    c_rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    exp_order = [r["observatory"] for r in fig["observatory_table"]]
    check("golden_csv_7_rows_descending", (
        len(c_rows) == 7
        and [r["observatory"] for r in c_rows] == exp_order
        and sorted([r["observatory"] for r in c_rows[:4]]) == fig["call_suspended"]
    ), str([r["observatory"] for r in c_rows]))
    check("golden_csv_exact_match_figures", all(
        abs(float(r["pyranometer_oot_h"]) - fig["step1_golden"][r["observatory"]]) < 1e-6
        and abs(float(r["enclosure_drift_oot_h"]) - fig["step2_golden"][r["observatory"]]) < 1e-6
        and abs(float(r["spectral_fault_oot_h"]) - fig["step3_golden"][r["observatory"]]) < 1e-6
        and abs(float(r["total_oot_h"]) - fig["total_golden"][r["observatory"]]) <= 0.02
        and r["certification_status"] == ("SUSPEND" if r["observatory"] in fig["call_suspended"] else "CERTIFY")
        for r in c_rows
    ))

    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    expected_tabs = [
        "Accreditation_Summary",
        "Pyranometer_Occupancy",
        "Enclosure_Thermal_Drift",
        "Spectral_Tracker_Faults",
        "Archive_Diagnostics",
    ]
    check("golden_xlsx_exact_5_domain_tabs", wb_f.sheetnames == expected_tabs, str(wb_f.sheetnames))
    ws_f = wb_f["Accreditation_Summary"]
    for r in range(5, 12):
        for c in (4, 5, 6, 7, 8, 9):
            v = ws_f.cell(r, c).value
            assert isinstance(v, str) and v.startswith("="), f"Missing live formula at R{r}C{c}: {v!r}"
    check("golden_xlsx_live_formulas_present", True)
    check("golden_xlsx_countif_formulas", str(ws_f["B16"].value).startswith("=COUNTIF") and str(ws_f["B17"].value).startswith("=COUNTIF"))

    # Headless LibreOffice Calc live formula evaluation -> 0 formula errors + exact match
    calc_tmp = tempfile.mkdtemp(prefix="t33-calc-")
    try:
        prof = "file://" + os.path.join(calc_tmp, "prof")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", calc_tmp, xlsx_path],
            check=True, capture_output=True, timeout=120,
        )
        wb_ev = openpyxl.load_workbook(os.path.join(calc_tmp, WD.GOLDEN_FILES["xlsx"]), data_only=True)
        ws_ev = wb_ev["Accreditation_Summary"]
        bad_err = []
        for sname in wb_ev.sheetnames:
            wsc = wb_ev[sname]
            for row in wsc.iter_rows(values_only=True):
                for vv in row:
                    if isinstance(vv, str) and (vv.startswith("#") or "Err:" in vv):
                        bad_err.append((sname, vv))
        check("golden_xlsx_calc_zero_errors", not bad_err, str(bad_err))
        check("golden_xlsx_calc_tally_4_3", int(round(float(ws_ev["B16"].value))) == 4 and int(round(float(ws_ev["B17"].value))) == 3)
        for idx, rec in enumerate(fig["observatory_table"]):
            ri = 5 + idx
            check(f"golden_xlsx_calc_row_{rec['observatory']}", (
                ws_ev.cell(ri, 1).value == rec["observatory"]
                and abs(float(ws_ev.cell(ri, 7).value) - rec["total_oot_h"]) <= 0.02
                and ws_ev.cell(ri, 9).value == rec["certification_status"]
            ), f"row {ri}: {ws_ev.cell(ri, 7).value} vs {rec['total_oot_h']}")
    finally:
        shutil.rmtree(calc_tmp, ignore_errors=True)

    # PPTX verification
    prs = Presentation(pptx_path)
    check("golden_pptx_6_slides", len(prs.slides) == 6)
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("golden_pptx_slide1_opens_on_call", all(o in s1_txt for o in WD.OBSERVATORIES) and "420.0" in s1_txt)
    pptx_all_txt = " ".join(
        sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
    )
    check("golden_pptx_no_em_en_dash", "\u2014" not in pptx_all_txt and "\u2013" not in pptx_all_txt)

    # ------------------------------------------------------------------
    # 8. Submission & prompt hygiene
    # ------------------------------------------------------------------
    check("submission_no_em_en_dash", "\u2014" not in sub and "\u2013" not in sub)
    check("submission_no_md_tables", not re.search(r"^\s*\|.*\|\s*$", sub, re.M))
    check("prompt_no_em_en_dash", "\u2014" not in prompt and "\u2013" not in prompt)
    check("effort_rubric_v6_matches_figures", eff["rubric"] == "v6" and eff["factorial"]["golden_answer"] == fig["call_suspended"])

    print(f"PASS  checks.py: {len(PASSED)} assertions passed, 0 FAIL")


if __name__ == "__main__":
    main()
