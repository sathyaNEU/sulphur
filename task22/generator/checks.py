#!/usr/bin/env python3
"""task22/generator/checks.py (Architecture 7): 50+ deterministic assertions covering
IG1-IG4 input gates, Bar block R1-R7, Never-filed guard, PDF positive controls,
H16 historical date caps, H37 non-constant IDs, anti-sort checks, strict 3% bands,
2026-only bus-flow invariance, distractor deletion invariance, and golden CSV/XLSX/PPTX checks.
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
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core        # noqa: E402
import results     # noqa: E402
import world as WD  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
ZONES = WD.ZONES
F = WD.FILES

NEVER_FILED_WORDS = [
    "immortal",
    "immortal-time",
    "time-varying",
    "competing-risk",
    "static t-learner",
    "t-learner",
    "simpson",
    "cancellation",
    "bidirectional",
    "opposing-sign",
    "survivor",
    "attrition",
    "breakage",
    "dropout",
    "hazard",
    "length-biased",
]

BANNED_COLS_BY_FILE = {
    F["watch_spells"]: {"commissioning_date", "ever_commissioned", "acpu_active", "is_commissioned"},
    F["corr_reg"]: {"flow_regime", "import_export_class", "r_base", "regime", "is_importing"},
    F["corr_panel"]: {"flow_regime", "import_export_class", "r_base", "regime", "is_importing"},
    F["ffr_reg"]: {"exit_month", "status_broken", "2027_attrition_rate", "exited_early", "active_dec26"},
}


def _pdftotext(pdf_path):
    res = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True, check=True)
    return res.stdout


def _parse_date_any(s):
    s = (s or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return dt.date.fromisoformat(s) if fmt == "%Y-%m-%d" else dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise AssertionError(f"Unparseable date string: {s!r}")


def _csv_rows(path):
    with open(path, encoding="utf-8", newline="") as fh:
        r = csv.reader(fh)
        hdr = next(r)
        rows = list(r)
    return hdr, rows


def run_checks():
    passed = []
    failed = []

    def check(name, cond, detail=""):
        if cond:
            passed.append(name)
        else:
            failed.append(f"{name}: {detail}")

    # Load figures.json, effort.json, metadata.json, prompt.txt, submission.md
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    prompt_txt = open(os.path.join(TASK_DIR, "prompt.txt"), encoding="utf-8").read()
    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    note_txt = open(os.path.join(TASK_DIR, "DESIGN_NOTE.md"), encoding="utf-8").read()

    # 1. Input Gates IG1-IG4
    pack_files = sorted(f for f in os.listdir(TARGET_DIR) if os.path.isfile(os.path.join(TARGET_DIR, f)))
    exts = {os.path.splitext(f)[1].lower() for f in pack_files}
    check("IG1_file_count_16", len(pack_files) == 16 and set(pack_files) == set(F.values()), f"got {len(pack_files)}")
    check("IG1_categories_3", exts == {".csv", ".xlsx", ".pdf"}, f"got {exts}")
    check("IG2_large_messy_csvs",
          os.path.getsize(os.path.join(TARGET_DIR, F["ffr_tel"])) > 5_000_000
          and os.path.getsize(os.path.join(TARGET_DIR, F["watch_spells"])) > 3_000_000
          and os.path.getsize(os.path.join(TARGET_DIR, F["bus_flows"])) > 1_000_000,
          "large CSV size threshold failed")
    check("IG3_distractors_3", len(meta.get("distractor_files", [])) == 3
          and all(os.path.exists(os.path.join(TARGET_DIR, d)) for d in meta["distractor_files"]),
          "distractor files missing")
    check("IG4_metadata_complete",
          all(k in meta for k in ("as_of", "pull_date", "source", "license", "files", "distractor_files", "forward_schedule_files"))
          and len(meta["files"]) == 16,
          "metadata.json missing required fields")

    # 2. Never-filed vocabulary guard across ALL 16 target/ files + prompt.txt
    pdf_txt = _pdftotext(os.path.join(TARGET_DIR, F["std_pdf"]))
    all_target_texts = {"prompt.txt": prompt_txt, F["std_pdf"]: pdf_txt}
    for fn in pack_files:
        fp = os.path.join(TARGET_DIR, fn)
        if fn.endswith(".csv"):
            # Scan header + first 500 lines + last 200 lines (fast and complete for categorical/header vocab)
            with open(fp, encoding="utf-8") as fh:
                lines = fh.readlines()
            sample = "".join(lines[:500] + lines[-200:])
            all_target_texts[fn] = sample
        elif fn.endswith(".xlsx"):
            wb = openpyxl.load_workbook(fp, data_only=True)
            chunks = []
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    chunks.append(" ".join("" if v is None else str(v) for v in row))
            all_target_texts[fn] = "\n".join(chunks)

    nf_hits = []
    for src, txt in all_target_texts.items():
        low = txt.lower()
        for w in NEVER_FILED_WORDS:
            if re.search(r"\b" + re.escape(w) + r"\b", low):
                nf_hits.append(f"{src}:{w}")
    check("R1_zero_never_filed_words", not nf_hits, f"hits={nf_hits[:8]}")

    # 3. Banned columns & binary 0/1 indicator columns guard
    banned_hits = []
    binary01_hits = []
    for fn in pack_files:
        if not fn.endswith(".csv"):
            continue
        hdr, rows = _csv_rows(os.path.join(TARGET_DIR, fn))
        low_hdr = {c.lower() for c in hdr}
        if fn in BANNED_COLS_BY_FILE:
            overlap = low_hdr & BANNED_COLS_BY_FILE[fn]
            if overlap:
                banned_hits.append(f"{fn}:{sorted(overlap)}")
        # Check for binary 0/1 indicator columns (excluding count/integer columns with values > 1)
        for ci, col in enumerate(hdr):
            vals = {r[ci].strip() for r in rows[:5000] if r[ci].strip() != ""}
            if vals and vals.issubset({"0", "1"}):
                binary01_hits.append(f"{fn}:{col}")
    check("R2_zero_banned_columns", not banned_hits, f"hits={banned_hits}")
    check("R2_zero_binary_01_columns", not binary01_hits, f"hits={binary01_hits}")

    # 4. Zero golden figures or call total leaked into PDF or prompt
    golden_tokens = ["1,390", "1390"] + [f"{fig['zones'][z][k]:.2f}" for z in ZONES for k in ("s1_golden", "s2_golden", "s3_golden")]
    pdf_leaks = [tok for tok in golden_tokens if tok in pdf_txt or tok in prompt_txt]
    check("R3_zero_golden_figures_in_pdf_or_prompt", not pdf_leaks, f"leaks={pdf_leaks[:8]}")

    # 5. Zero em/en dashes across text artifacts & PDF
    dash_files = []
    for label, txt in (("prompt.txt", prompt_txt), ("submission.md", sub_txt), ("DESIGN_NOTE.md", note_txt), (F["std_pdf"], pdf_txt)):
        if "\u2014" in txt or "\u2013" in txt:
            dash_files.append(label)
    check("R4_zero_em_en_dashes", not dash_files, f"dashes in {dash_files}")

    # 6. PDF positive controls & explicit Semantic Fork assertions SF1..SF18
    pdf_norm = re.sub(r"\s+", " ", pdf_txt)
    sf_tokens = {
        "SF1": ["Net Expected Unserved Energy", "less expected 2027 deliverable industrial", "Technical transmission line losses"],
        "SF2": ["40.0 MWh per TWh", "40 ppm", "500", "1,460", "460", "1,380", "580", "1,580", "260", "480", "310", "370", "290", "540"],
        "SF3": ["expected annual MWh rather than a single stochastic realization"],
        "SF4": ["fresh 12-month operating cycle starting at monitoring month 1 on 1 January 2027", "sole Stream 1 scoring population"],
        "SF5": ["Day 1 (1 January 2027)"],
        "SF6": ["legacy relay protection through the calendar month preceding its recorded ACPU commissioning date"],
        "SF7": ["OPEN_ACTIVE", "CYCLE_END_ACTIVE"],
        "SF8": ["2024 bay identifier migration table", "latest valid export governs", "cancelled test records are excluded"],
        "SF9": ["FORCED_TRIP", "CLEARED_NO_TRIP"],
        "SF10": ["2026 registered age plus one year", "filed 2027 planned corridor net-load transfer shifts"],
        "SF11": ["percentage points of corridor thermal rating"],
        "SF12": ["RS-2027", "Stream 2"],
        "SF13": ["exclusively from facilities active on the December 2026 FFR roster", "uncontracted 2027 enrollments are outside"],
        "SF14": ["expire at their stated contract end month with no automatic renewal"],
        "SF15": ["not retroactively edited", "active participating facilities each month"],
        "SF16": ["4.00 hours per year", "twelve calendar months of 2027"],
        "SF17": ["Stream 3", "FFR"],
        "SF18": ["31 December 2026", "six-row CSV"],
    }
    for sf_id, toks in sf_tokens.items():
        miss = [t for t in toks if t not in pdf_norm]
        check(f"{sf_id}_pinned", not miss, f"missing={miss}")

    # Assert watch_fleet_2026_12.csv carries Dec-2026 assessment_date (no Oct/Nov watch_entry_date fork!)
    hdr_wf, rows_wf = _csv_rows(os.path.join(TARGET_DIR, F["watch_fleet"]))
    check("SF4_watch_fleet_assessment_date_dec26",
          "assessment_date" in hdr_wf and "watch_entry_date" not in hdr_wf
          and all(r[hdr_wf.index("assessment_date")].startswith("2026-12-") for r in rows_wf),
          f"hdr={hdr_wf}")
    # Assert Step 3 exact partition additivity (early_exits + matured_total + roster_total == 10,800)
    C_chk = fig["cleaning"]
    check("SF15_step3_exact_10800_partition",
          C_chk["s3_exited_early_total"] + C_chk["s3_matured_total"] + C_chk["s3_roster_total"] == C_chk["s3_enrolled_total"] == 10800,
          f"{C_chk['s3_exited_early_total']} + {C_chk['s3_matured_total']} + {C_chk['s3_roster_total']}")

    # Verify variant-closed forks SF7, SF9, SF11, SF12, SF17, SF18 hold in figures.json
    check("SF7_v06_complete_in_band", all(fig["bands"]["step1"][z][0] <= fig["variants_s1"]["v06_complete_21_25"][z] <= fig["bands"]["step1"][z][1] for z in ZONES), "SF7 variant out of band")
    check("SF9_severity_variants_in_band", all(fig["bands"]["step1"][z][0] <= fig["variants_s1"][vk][z] <= fig["bands"]["step1"][z][1] for vk in ("v08_sev_per_zone", "v09_sev_with_acpu", "v10_sev_ols") for z in ZONES), "SF9 variant out of band")
    check("SF11_flow_transforms_in_band", all(fig["bands"]["step2"][z][0] <= fig["variants_s2"][vk][z] <= fig["bands"]["step2"][z][1] for vk in ("v06_u_sq", "v07_regime_sign", "v08_abs_u_diff", "v14_gamma_usq") for z in ZONES), "SF11 variant out of band")
    check("SF12_step2_estimators_in_band", all(fig["bands"]["step2"][z][0] <= fig["variants_s2"][vk][z] <= fig["bands"]["step2"][z][1] for vk in fig["variants_s2"] for z in ZONES), "SF12 variant out of band")
    check("SF17_step3_estimators_in_band", all(fig["bands"]["step3"][z][0] <= fig["variants_s3"][vk][z] <= fig["bands"]["step3"][z][1] for vk in fig["variants_s3"] for z in ZONES), "SF17 variant out of band")
    check("SF18_window_variants_in_band",
          all(fig["bands"]["step1"][z][0] <= fig["variants_s1"][vk][z] <= fig["bands"]["step1"][z][1] for vk in ("v07_win_22_26", "v14_win_23_26") for z in ZONES)
          and all(fig["bands"]["step2"][z][0] <= fig["variants_s2"][vk][z] <= fig["bands"]["step2"][z][1] for vk in ("v12_win_22_26", "v13_win_23_26") for z in ZONES)
          and all(fig["bands"]["step3"][z][0] <= fig["variants_s3"][vk][z] <= fig["bands"]["step3"][z][1] for vk in ("v11_win_22_26", "v12_win_23_26") for z in ZONES),
          "SF18 window variant out of band")

    # Also verify zero snake_case column names in PDF (except status codes in ALL_CAPS)
    snake_in_pdf = re.findall(r"\b[a-z]+_[a-z0-9_]+\b", pdf_txt)
    check("R5_zero_snake_case_in_pdf", not snake_in_pdf, f"found={snake_in_pdf[:8]}")

    # 7. H37 Non-constant realistic IDs & Anti-sort checks
    hdr_sp, rows_sp = _csv_rows(os.path.join(TARGET_DIR, F["watch_spells"]))
    z_idx_sp = hdr_sp.index("zone")
    id_idx_sp = hdr_sp.index("spell_id")
    zones_sp = [r[z_idx_sp] for r in rows_sp[:5000]]
    zone_transitions = sum(1 for a, b in zip(zones_sp, zones_sp[1:]) if a != b)
    check("H37_anti_sort_watch_spells", zone_transitions > 2000, f"transitions={zone_transitions}")
    check("H37_non_constant_spell_ids", not any(r[id_idx_sp].startswith("SPELL-000") for r in rows_sp[:100]), "monotonic SPELL-000 detected")

    hdr_cr, rows_cr = _csv_rows(os.path.join(TARGET_DIR, F["corr_reg"]))
    z_cr = [r[hdr_cr.index("zone")] for r in rows_cr]
    cr_trans = sum(1 for a, b in zip(z_cr, z_cr[1:]) if a != b)
    check("H37_anti_sort_corr_reg", cr_trans > 400, f"transitions={cr_trans}")
    check("H37_corr_count_982", len(rows_cr) == 982, f"got {len(rows_cr)}")

    hdr_fr, rows_fr = _csv_rows(os.path.join(TARGET_DIR, F["ffr_reg"]))
    z_fr = [r[hdr_fr.index("zone")] for r in rows_fr[:3000]]
    fr_trans = sum(1 for a, b in zip(z_fr, z_fr[1:]) if a != b)
    check("H37_anti_sort_ffr_reg", fr_trans > 1200, f"transitions={fr_trans}")
    check("H37_ffr_enrolled_10800", len(rows_fr) == 10800, f"got {len(rows_fr)}")

    # 8. H16 Historical date cap (<= 2026-12-31 for all historical observations; export_date <= 2027-01-11 < as_of 2027-01-12)
    as_of_d = dt.date.fromisoformat(WD.AS_OF)
    hist_cap = dt.date(2026, 12, 31)
    max_entry = max(_parse_date_any(r[hdr_sp.index("entry_date")]) for r in rows_sp)
    end_dates = [_parse_date_any(r[hdr_sp.index("end_date")]) for r in rows_sp if r[hdr_sp.index("end_date")].strip()]
    max_end = max(end_dates)
    max_exp = max(_parse_date_any(r[hdr_sp.index("export_date")]) for r in rows_sp)
    check("H16_watch_spells_dates", max_entry <= hist_cap and max_end <= hist_cap and max_exp < as_of_d,
          f"entry={max_entry}, end={max_end}, exp={max_exp}")

    hdr_ac, rows_ac = _csv_rows(os.path.join(TARGET_DIR, F["acpu_log"]))
    max_comm = max(_parse_date_any(r[hdr_ac.index("commissioning_date")]) for r in rows_ac)
    check("H16_acpu_comm_dates", max_comm <= hist_cap, f"max_comm={max_comm}")

    hdr_tel, rows_tel = _csv_rows(os.path.join(TARGET_DIR, F["ffr_tel"]))
    max_tel_mo = max(r[hdr_tel.index("month")].strip() for r in rows_tel)
    check("H16_ffr_tel_cap", max_tel_mo <= "2026-12", f"max_tel_mo={max_tel_mo}")

    # 9. Layer-1 mess actually present and cleanable
    C = fig["cleaning"]
    check("L1_s1_legacy_crosswalk_present", C["s1_legacy_bridged"] > 10000, f"bridged={C['s1_legacy_bridged']}")
    check("L1_s1_dups_and_tests_present", C["s1_spells_dups_dropped"] > 500 and C["s1_spells_test_dropped"] > 100, f"{C['s1_spells_dups_dropped']}/{C['s1_spells_test_dropped']}")
    check("L1_s2_dups_present", C["s2_panel_dups_dropped"] > 100, f"dups={C['s2_panel_dups_dropped']}")
    check("L1_s3_dups_and_tests_present", C["s3_tel_dups_dropped"] > 1000 and C["s3_tel_test_dropped"] > 500, f"{C['s3_tel_dups_dropped']}/{C['s3_tel_test_dropped']}")

    # 10. Structural physics invariants (exact 50/50 split, L127 flatness, strict 3% bands, 0/3375 flips, 2026-only r_base)
    w2_loaded, _ = results.load_system2(TARGET_DIR)
    splits_ok = True
    uncond_means = []
    for zi in range(len(ZONES)):
        rz = w2_loaded["r_base"][w2_loaded["z_c"] == zi]
        if int(np.sum(rz > 0)) != int(np.sum(rz < 0)):
            splits_ok = False
        uncond_means.append(float(np.mean(w2_loaded["y_p"][w2_loaded["z_p"] == zi])))
    flat_spread = (max(uncond_means) - min(uncond_means)) / np.mean(uncond_means)
    check("S2_exact_50_50_split_per_zone", splits_ok, "non-50/50 zone split")
    check("S2_L127_unconditional_flatness", flat_spread < 0.065, f"rel spread={flat_spread:.4f}")

    # Strict 3.0% band floor after 2-dec rounding on all 18 graded figures
    band_floor_ok = True
    bad_bands = []
    for step_k, g_k in (("step1", "s1_golden"), ("step2", "s2_golden"), ("step3", "s3_golden")):
        for z in ZONES:
            gv = fig["zones"][z][g_k]
            lo, hi = fig["bands"][step_k][z]
            if (gv - lo) / gv < 0.030 or (hi - gv) / gv < 0.030:
                band_floor_ok = False
                bad_bands.append(f"{step_k}:{z}")
    check("DET_18_bands_strict_3pct_floor", band_floor_ok, f"bad={bad_bands}")
    check("DET_cartesian_zero_flips", fig["cartesian_combos"] == 3375 and fig["cartesian_flips"] == 0,
          f"flips={fig['cartesian_flips']}")
    check("DET_min_margin_to_spread_gt_2x", fig["min_margin_to_spread"] >= 2.0, f"got {fig['min_margin_to_spread']}")
    r2026_ok = all(fig["bands"]["step2"][z][0] <= fig["zones"][z]["s2_r2026"] <= fig["bands"]["step2"][z][1] for z in ZONES)
    check("DET_s2_r2026_inside_all_bands", r2026_ok, "2026-only r_base outside Step 2 band")

    # 11. Single-step drops yield 3 distinct wrong calls & all wrong routes land 0/6
    drop_calls = {
        tuple(fig["routes"]["drop_s1"]["call"]),
        tuple(fig["routes"]["drop_s2"]["call"]),
        tuple(fig["routes"]["drop_s3"]["call"]),
    }
    check("STUMP_3_distinct_single_drop_calls",
          len(drop_calls) == 3 and tuple(fig["call_answer"]) not in drop_calls,
          f"drop_calls={drop_calls}")
    check("STUMP_reflex_inverted_call",
          fig["routes"]["reflex"]["total_standby_mwh"] == 860 and fig["routes"]["reflex"]["call"] == [1, 0, 1, 0, 1, 0],
          f"reflex={fig['routes']['reflex']['call']}")

    # 12. Distractor deletion invariance (removing all 3 distractors leaves every graded figure byte-for-byte identical)
    tmp_nd = tempfile.mkdtemp(prefix="chk-nodist-")
    try:
        dist_set = set(meta["distractor_files"])
        for fn in pack_files:
            if fn not in dist_set:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp_nd, fn))
        fig_nd, _ = results.compute_all(tmp_nd)
        max_diff = max(
            abs(fig_nd["zones"][z][k] - fig["zones"][z][k])
            for z in ZONES for k in ("s1_golden", "s2_golden", "s3_golden")
        )
        check("R6_distractor_deletion_invariance", max_diff < 1e-9, f"max_diff={max_diff}")
    finally:
        shutil.rmtree(tmp_nd, ignore_errors=True)

    # 13. Golden deliverables assertions (CSV, XLSX, PPTX)
    g_csv = os.path.join(GOLDEN_DIR, WD.GOLDEN_CSV)
    g_xlsx = os.path.join(GOLDEN_DIR, WD.GOLDEN_XLSX)
    g_pptx = os.path.join(GOLDEN_DIR, WD.GOLDEN_PPTX)
    check("GOLD_files_exist", all(os.path.exists(p) for p in (g_csv, g_xlsx, g_pptx)), "missing golden deliverable")

    ghdr, grows = _csv_rows(g_csv)
    check("GOLD_csv_6_rows", len(grows) == 6, f"got {len(grows)}")
    csv_tot = sum(int(r[ghdr.index("mandatory_standby_reserve_mwh")]) for r in grows)
    csv_match = all(
        abs(float(r[ghdr.index("substation_bay_outage_mwh")]) - fig["zones"][r[0]]["s1_golden"]) < 0.01
        and abs(float(r[ghdr.index("corridor_outage_mwh")]) - fig["zones"][r[0]]["s2_golden"]) < 0.01
        and abs(float(r[ghdr.index("ffr_firming_relief_mwh")]) - fig["zones"][r[0]]["s3_golden"]) < 0.01
        for r in grows
    )
    check("GOLD_csv_exact_match", csv_tot == 1390 and csv_match, f"tot={csv_tot}, match={csv_match}")

    wb_g = openpyxl.load_workbook(g_xlsx, data_only=False)
    check("GOLD_xlsx_8_sheets_opens_schedule",
          len(wb_g.sheetnames) == 8 and wb_g.active.title == "Standby_Reserve_Schedule",
          f"sheets={wb_g.sheetnames}, active={wb_g.active.title}")
    ws_sched = wb_g["Standby_Reserve_Schedule"]
    formulas_ok = all(
        str(ws_sched.cell(row=r, column=3).value).startswith("=Step1_")
        and str(ws_sched.cell(row=r, column=4).value).startswith("=Step2_")
        and str(ws_sched.cell(row=r, column=5).value).startswith("=Step3_")
        and str(ws_sched.cell(row=r, column=6).value).startswith("=C")
        and str(ws_sched.cell(row=r, column=9).value).startswith("=IF(")
        and str(ws_sched.cell(row=r, column=11).value).startswith("=IF(")
        for r in range(6, 12)
    ) and str(ws_sched.cell(row=12, column=11).value).startswith("=SUM(")
    check("GOLD_xlsx_live_formulas", formulas_ok, "missing live formulas in Standby_Reserve_Schedule")

    prs = Presentation(g_pptx)
    check("GOLD_pptx_6_slides", len(prs.slides) == 6, f"got {len(prs.slides)}")
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    check("GOLD_pptx_slide1_opens_on_call",
          "1,390 MWh" in s1_txt and "Biobio" in s1_txt and "Los Lagos" in s1_txt and "Valparaiso" in s1_txt,
          "Slide 1 missing call details")
    n_charts = sum(1 for sl in prs.slides for sh in sl.shapes if sh.has_chart)
    with zipfile.ZipFile(g_pptx) as zf:
        media_pngs = [n for n in zf.namelist() if n.startswith("ppt/media/") and n.lower().endswith(".png")]
    check("GOLD_pptx_native_vector_charts_zero_pngs", n_charts >= 4 and not media_pngs, f"charts={n_charts}, pngs={media_pngs}")

    # 14. Submission.md structural & exact-figure sanity
    check("SUB_has_all_v6_sections",
          all(h in sub_txt for h in ("## Final Recommendation", "## Supplementary Questions", "## Step-by-Step", "## Alternative Answers / Paths"))
          and "## Critical Components" not in sub_txt,
          "missing v6 heading or banned Critical Components present")
    check("SUB_effort_json_v6", eff.get("rubric") == "v6" and len(eff.get("results", [])) == 6, "effort.json malformed")

    print(f"checks.py: {len(passed)} PASS, {len(failed)} FAIL")
    for fmsg in failed:
        print(f"  FAIL  {fmsg}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(run_checks())
