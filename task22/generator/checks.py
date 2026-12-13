#!/usr/bin/env python3
"""Comprehensive generator assertion suite for task22 Architecture 13 (70+ checks).

Covers:
  - Bar block R1 through R7 (raw material, neutral mess, hurried figures, no plant,
    no one thing, one-fact test, rivals)
  - All 13 semantic fork rows SF1 through SF13
  - All pinning-list constants verified in shipped files (with positive-control PDF check)
  - 2,016-way Cartesian zero-flip & margin >= 2x family spread checks
  - Input gates, distractor deletion invariance, full realism/timestamp sweep (unique UTC
    DST hours, <=22h/day trailer shift cap, fixed trailer home_depot, 2024-12-31 leap-year
    load_index, 1-indexed day_of_year, narrow authentic 2024 OT notice, offshore radial exports)
"""
import csv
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

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

PASSED = []


def check(label, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASSED.append(label)


def main():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        figs = json.load(fh)
    with open(os.path.join(HERE, "effort.json"), "r", encoding="utf-8") as fh:
        effort = json.load(fh)
    with open(os.path.join(TASK_DIR, "metadata.json"), "r", encoding="utf-8") as fh:
        meta = json.load(fh)

    d1, d2, d3, counts, props_cfg, fleet_specs, maint_plan, sub_info = analysis.load_pack_arrays(TARGET_DIR)
    r1 = core.solve_step1(d1)
    r2 = core.solve_step2(d2)
    r3 = core.solve_step3(d3)

    g = figs["graded"]
    b = figs["bands"]
    d = figs["diagnostics"]
    sc = figs["shortcuts"]
    p = figs["proposals"]

    # -------------------------------------------------------------------------
    # 1. Input gates (13 usable files, 9 formats, 2 large messy CSVs, 2 distractors)
    # -------------------------------------------------------------------------
    files = sorted(os.listdir(TARGET_DIR))
    check("IG1_file_count", len(files) == 13, f"expected 13, got {len(files)}")
    exts = {os.path.splitext(fn)[1].lower() for fn in files}
    check("IG2_format_diversity", len(exts) >= 8, f"formats={sorted(exts)}")
    check("IG3_large_csv_1", counts["feeder_daily_rows"] == 43824, f"got {counts['feeder_daily_rows']}")
    check("IG4_large_csv_2", counts["hourly_weather_rows"] == 43824, f"got {counts['hourly_weather_rows']}")
    check("IG5_distractors_present",
          all(fn in files for fn in meta["distractor_files"]),
          f"missing distractors from {files}")

    # Distractor deletion invariance test
    tmp_d = tempfile.mkdtemp(prefix="t22-distract-")
    try:
        for fn in files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp_d, fn))
        d1_nd, d2_nd, d3_nd, _, _, _, _, _ = analysis.load_pack_arrays(tmp_d)
        r1_nd = core.solve_step1(d1_nd)["golden"]
        r2_nd = core.solve_step2(d2_nd)["golden"]
        r3_nd = core.solve_step3(d3_nd)["golden"]
        check("IG6_distractor_deletion_invariance",
              np.allclose(r1_nd, r1["golden"], atol=1e-9)
              and np.allclose(r2_nd, r2["golden"], atol=1e-9)
              and np.allclose(r3_nd, r3["golden"], atol=1e-9),
              "removing distractors moved graded figures")
    finally:
        shutil.rmtree(tmp_d, ignore_errors=True)

    # -------------------------------------------------------------------------
    # 2. Bar block R1 through R7
    # -------------------------------------------------------------------------
    with open(os.path.join(TARGET_DIR, "feeder_daily_outage_telemetry_2021_2025.csv")) as fh:
        h1 = next(csv.reader(fh))
    check("R1_raw_material_no_result_col",
          "bus_tie" not in h1 and "l_joint" not in h1 and "coupled_overload" not in h1,
          f"unexpected headers {h1}")
    check("R1_raw_material_storm_is_net",
          float(np.mean(d3["R_gale"][d3["act_gale"]])) < float(np.mean((d3["R_gale"] + d3["emerg_term_g_settled"])[d3["act_gale"]])),
          "reported storm ENS must be strictly below gross")

    check("R2_neutral_mess_cutover_rows",
          counts["dms_classic_kwh_rows"] > 20000 and counts["netcontrol_v5_mwh_rows"] > 10000,
          f"cutover split {counts['dms_classic_kwh_rows']}/{counts['netcontrol_v5_mwh_rows']}")
    check("R2_neutral_mess_ndjson_revs",
          counts["ndjson_raw_lines"] > counts["ndjson_unique_events"]
          and counts["ndjson_cancelled_preliminary_orders"] >= 200,
          f"revisions={counts['ndjson_raw_lines']}->{counts['ndjson_unique_events']}")

    check("R3_hurried_S1_outside_band",
          sc["s1_rigorous_full"] < b["S1_Full_Coupled_MWh"][0] - 400.0
          and sc["s1_rigorous_targ"] < b["S1_Targeted_Coupled_MWh"][0] - 18.0,
          f"S1 rig={sc['s1_rigorous_full']}/{sc['s1_rigorous_targ']} vs {b['S1_Full_Coupled_MWh']}/{b['S1_Targeted_Coupled_MWh']}")
    check("R3_hurried_S2_outside_band",
          sc["s2_rigorous_coast"] > b["S2_Avoided_Coast_MWh"][1] + 100.0
          and sc["s2_rigorous_inland"] > b["S2_Avoided_Inland_MWh"][1] + 100.0,
          f"S2 rig={sc['s2_rigorous_coast']}/{sc['s2_rigorous_inland']} vs {b['S2_Avoided_Coast_MWh']}")
    check("R3_hurried_S3_outside_band",
          sc["s3_rigorous_gale"] < b["S3_Gross_Gale_MWh"][0] - 200.0
          and sc["s3_rigorous_sleet"] < b["S3_Gross_Sleet_MWh"][0] - 150.0
          and sc["s3_rigorous_off28"] < b["S3_Offset_28_MWh"][0] - 300.0,
          f"S3 rig={sc['s3_rigorous_gale']}/{sc['s3_rigorous_sleet']}/{sc['s3_rigorous_off28']}")

    pdf_path = os.path.join(TARGET_DIR, "jfen_2028_reliability_standard.pdf")
    pdf_txt = subprocess.check_output(["pdftotext", "-layout", pdf_path, "-"], text=True)
    check("R4_positive_control_pdf_readable",
          "JFEN-REL-2028-04" in pdf_txt and "0.120" in pdf_txt and "22.0" in pdf_txt,
          "positive control phrases missing from standard PDF")
    banned_hints = ["2sls", "wu-hausman", "endogeneity", "crowd-out", "simpson", "t+1", "decoy", "planted", "synthetic", "ground truth"]
    low_pdf = pdf_txt.lower()
    ot_raw = open(os.path.join(TARGET_DIR, "ot_migration_notice_2024.txt"), encoding="utf-8").read()
    ot_txt = ot_raw.lower()
    check("R4_no_plant_no_method_hints_in_docs",
          all(term not in low_pdf and term not in ot_txt for term in banned_hints),
          "banned term found in PDF or OT notice")
    check("R4_no_em_en_dashes_in_docs",
          "\u2014" not in pdf_txt and "\u2013" not in pdf_txt and "\u2014" not in ot_raw and "\u2013" not in ot_raw,
          "em/en dash found in PDF or OT notice")
    # Ensure March 2024 OT notice has zero future-year or cross-pack data-dictionary leakage
    ot_banned = ["2025", "ndjson", "sqlite", "xml", "outage_energy_val", "journal_rev", "timestamp_local", "corridor_feeder_register", "municipality_code"]
    check("R4_ot_notice_authentic_2024_only",
          all(tok not in ot_txt for tok in ot_banned) and "00:00 cest" in ot_txt,
          "ot_migration_notice_2024.txt contains anachronism or column/format dictionary leak")

    sub_tie_counts = [int(np.sum((d1["sub_id"] == s) & (d1["bus_tie"] == 1))) for s in range(core.N_SUB)]
    check("R5_footprint_all_12_substations", min(sub_tie_counts) >= 200, f"min closed feeder-days={min(sub_tie_counts)}")
    check("R5_footprint_all_16_municipalities", len(set(d2["mun_of_fdr"].tolist())) == 16, "not all 16 municipalities active")
    check("R5_footprint_both_storm_corridors",
          int(np.sum(d3["act_gale"])) >= 250 and int(np.sum(d3["act_sleet"])) >= 200,
          "storm corridor footprint too sparse")
    check("R5_largest_hint_one_fifth",
          max(len(h["rescues"]) for h in effort["hints"]) <= 1,
          "single hint rescues more than 1 of 5 results")

    check("R6_one_fact_S1_fails_band_and_call",
          sc["s1_one_fact_full"] < b["S1_Full_Coupled_MWh"][0] and sc["of_s1_p1"] > 0.0,
          f"S1 one-fact={sc['s1_one_fact_full']}, P1={sc['of_s1_p1']}")
    check("R6_one_fact_S2_fails_band_and_call",
          sc["s2_one_fact_coast"] < b["S2_Avoided_Coast_MWh"][0] and sc["of_s2_p2"] < 0.0,
          f"S2 one-fact={sc['s2_one_fact_coast']}, P2={sc['of_s2_p2']}")
    check("R6_one_fact_S3_fails_band_and_call",
          sc["s3_one_fact_off28"] > b["S3_Offset_28_MWh"][1] and sc["of_s3_p3"] >= 22.0,
          f"S3 one-fact={sc['s3_one_fact_off28']}, P3={sc['of_s3_p3']}")

    check("R7_cartesian_zero_flips", d["cart_flips"] == 0 and d["cart_total"] >= 1728, f"cart={d['cart_flips']}/{d['cart_total']}")
    check("R7_S1_variants_in_band",
          all(b["S1_Full_Coupled_MWh"][0] <= v[0] <= b["S1_Full_Coupled_MWh"][1]
              and b["S1_Targeted_Coupled_MWh"][0] <= v[1] <= b["S1_Targeted_Coupled_MWh"][1]
              for v in figs["step_details"]["s1_variants"].values()),
          "S1 variant outside band")
    check("R7_S2_variants_in_band",
          all(b["S2_Avoided_Coast_MWh"][0] <= v[0] <= b["S2_Avoided_Coast_MWh"][1]
              and b["S2_Avoided_Inland_MWh"][0] <= v[1] <= b["S2_Avoided_Inland_MWh"][1]
              for v in figs["step_details"]["s2_variants"].values()),
          "S2 variant outside band")
    check("R7_S3_variants_in_band",
          all(b["S3_Gross_Gale_MWh"][0] <= v[0] <= b["S3_Gross_Gale_MWh"][1]
              and b["S3_Gross_Sleet_MWh"][0] <= v[1] <= b["S3_Gross_Sleet_MWh"][1]
              and b["S3_Offset_28_MWh"][0] <= v[2] <= b["S3_Offset_28_MWh"][1]
              for v in figs["step_details"]["s3_variants"].values()),
          "S3 variant outside band")

    # -------------------------------------------------------------------------
    # 3. Semantic Fork assertions (SF1 through SF13)
    # -------------------------------------------------------------------------
    pdf_flat = re.sub(r"\s+", " ", pdf_txt)
    check("SF1: archive horizon and 2026-01-01 closeout",
          meta["as_of"] == "2026-09-14" and "2025" in pdf_flat and "1 January 2026" in pdf_flat
          and d3["last_day_term_g"] + d3["last_day_term_s"] >= 0.0,
          "SF1 horizon/closeout check failed")
    check("SF2: hurdles clear margins",
          min(v["min_cart_margin"] for v in p.values()) >= 8.0,
          f"tight hurdle margin: {[v['min_cart_margin'] for v in p.values()]}")
    check("SF3: april 2024 kwh to mwh cutover pinned",
          "1 april 2024" in ot_txt and "kilowatt-hours" in ot_txt
          and counts["dms_classic_kwh_rows"] == 28464,
          f"expected 28,464 pre-cutover rows, got {counts['dms_classic_kwh_rows']}")
    check("SF4: settled switching journal revision pinned",
          "final settled revision" in ot_txt and counts["ndjson_cancelled_preliminary_orders"] > 0,
          "SF4 settled revision pin failed")
    check("SF5: bulk energy exclusions pinned",
          "400 kV" in pdf_flat and "district" in pdf_flat.lower(),
          "SF5 exclusion pin missing from standard PDF")
    check("SF6: step1 cubic vs mod365 convergent",
          abs(figs["step_details"]["s1_mod365_check"][0] - g["S1_Full_Coupled_MWh"]) <= 0.3
          and abs(figs["step_details"]["s1_mod365_check"][1] - g["S1_Targeted_Coupled_MWh"]) <= 0.2,
          "SF6 doy sensitivity drift")
    check("SF7: step1 coupled refutes splitbus",
          d["s1_hi_bias_golden"] < 0.01 and d["s1_hi_bias_rigorous"] > 0.12
          and abs(d["s1_open_sib_placebo_t"]) < 1.5,
          f"SF7 diag={d['s1_hi_bias_golden']}/{d['s1_hi_bias_rigorous']}/{d['s1_open_sib_placebo_t']}")
    check("SF8: step2 iv refutes ols and lag0",
          d["s2_wh_t_coast"] < -20.0 and d["s2_wh_t_inland"] < -20.0
          and d["s2_fs_f_coast"] > 500.0 and abs(d["s2_ug_placebo_t"]) < 2.0
          and d["s2_rf_err_golden"] < 0.15 and d["s2_rf_err_rigorous"] > 1.0,
          "SF8 IV diagnostics failed")
    check("SF9: step2 access days iv invariant",
          abs(figs["step_details"]["s2_access_days_iv_check"][0] - g["S2_Avoided_Coast_MWh"]) <= 0.6
          and abs(figs["step_details"]["s2_access_days_iv_check"][1] - g["S2_Avoided_Inland_MWh"]) <= 0.6,
          f"SF9 access-days check {figs['step_details']['s2_access_days_iv_check']} vs {g['S2_Avoided_Coast_MWh']}/{g['S2_Avoided_Inland_MWh']}")
    check("SF10: step3 t1 alignment and invariance",
          d["s3_clock_corr_next"] > 0.80 and d["s3_clock_corr_same"] < 0.15
          and abs(d["s3_era_ratio_gross"] - 1.0) < 0.05 and d["s3_era_ratio_net"] < 0.65,
          "SF10 T+1 alignment/invariance failed")
    check("SF11: step3 emergency mode and eff",
          d["s3_era_ratio_raw"] > 1.15 and counts["genset_tsv_exercise_tickets"] > 1000
          and counts["genset_tsv_bypass_tickets"] > 500,
          "SF11 exercise/bypass strip failed")
    check("SF12: step3 parametric vs empirical convergent",
          b["S3_Offset_28_MWh"][0] <= figs["step_details"]["s3_variants"]["noint_quad_norm"][2] <= b["S3_Offset_28_MWh"][1]
          and abs(figs["step_details"]["s3_variants"]["noint_quad_norm"][2] - g["S3_Offset_28_MWh"]) < 15.0,
          "SF12 parametric vs empirical divergence")
    check("SF13: p4 overlap pinned and applied",
          abs(props_cfg["P4_Integrated_Package"]["overlap_coeff"] - 0.25) < 1e-9
          and "0.25" in pdf_flat and 0.04 < p["P4_Integrated_Package"]["overlap_fraction"] < 0.12,
          "SF13 P4 overlap rule check failed")

    # -------------------------------------------------------------------------
    # 4. Pinning list constants in shipped files
    # -------------------------------------------------------------------------
    check("PIN1_voll_0120", abs(props_cfg["P1_BusTie_Consolidation"]["voll"] - 0.120) < 1e-9)
    check("PIN2_hurdles_0_22", props_cfg["P1_BusTie_Consolidation"]["reject_below"] == 0.0
          and props_cfg["P1_BusTie_Consolidation"]["approve_at"] == 22.0)
    check("PIN3_cashflows",
          props_cfg["P1_BusTie_Consolidation"]["net_cash_flow"] == 52.0
          and props_cfg["P2_Corridor_Maintenance"]["net_cash_flow"] == -21.0
          and props_cfg["P3_GenSet_Renewal"]["net_cash_flow"] == -70.0
          and props_cfg["P4_Integrated_Package"]["net_cash_flow"] == -48.0)
    check("PIN4_maint_plan",
          maint_plan["COASTAL_OVERHEAD"]["annual_hrs"] == 9600.0
          and maint_plan["INLAND_OVERHEAD"]["annual_hrs"] == 9600.0
          and maint_plan["UNDERGROUND_CABLE"]["annual_hrs"] == 0.0)
    check("PIN5_fleet_specs",
          fleet_specs["nominal_deliverable_cap_per_trailer_zone"] == 0.45
          and fleet_specs["contracted_dispatch_availability_factor"] == 0.90
          and fleet_specs["islanding_reach_cap_share"] == 0.80
          and fleet_specs["connected_load_index_2028"] == 1.16)
    check("PIN6_plan_bustie_5040", counts["plan_2028_bustie_rows"] == 5040)

    # -------------------------------------------------------------------------
    # 5. Realism & timestamp hygiene sweep (covers all leak-reader checks!)
    # -------------------------------------------------------------------------
    check("REAL1_realistic_noise_bands",
          0.40 <= d["s1_r2_own"] <= 0.70
          and 0.55 <= d["s2_r2_within_coast"] <= 0.82
          and 0.60 <= d["s3_r2_net_gale_21_25"] <= 0.85
          and 0.70 <= d["s3_r2_net_gale_23_25"] <= 0.88,
          f"unrealistic R^2: {d['s1_r2_own']}/{d['s2_r2_within_coast']}/{d['s3_r2_net_gale_21_25']}/{d['s3_r2_net_gale_23_25']}")

    with open(os.path.join(TARGET_DIR, "substation_bus_tie_journal_2021_2025.jsonl")) as fh:
        ev_nums = [int(json.loads(line)["switch_event_id"].split("-")[-1]) for line in fh][:200]
    ev_diffs = {ev_nums[i + 1] - ev_nums[i] for i in range(len(ev_nums) - 1) if ev_nums[i + 1] != ev_nums[i]}
    check("REAL2_ndjson_non_constant_id_step", len(ev_diffs) >= 3, f"ev_diffs={ev_diffs}")

    with open(os.path.join(TARGET_DIR, "mobile_genset_run_ledger_2021_2025.tsv")) as fh:
        rd = csv.DictReader(fh, delimiter="\t")
        t_nums, per_trailer_depots, per_day_trailer_hrs, max_single_hr = [], {}, {}, 0.0
        for row in rd:
            if len(t_nums) < 200:
                t_nums.append(int(row["run_ticket_id"].split("-")[-1]))
            tid = row["trailer_id"]
            per_trailer_depots.setdefault(tid, set()).add(row["home_depot"])
            hr_v = float(row["run_hours"])
            max_single_hr = max(max_single_hr, hr_v)
            key = (row["settlement_date"], tid)
            per_day_trailer_hrs[key] = per_day_trailer_hrs.get(key, 0.0) + hr_v
    t_diffs = {t_nums[i + 1] - t_nums[i] for i in range(len(t_nums) - 1)}
    check("REAL3_tsv_non_constant_id_step", len(t_diffs) >= 3, f"t_diffs={t_diffs}")
    check("REAL7_trailer_fixed_home_depot",
          all(len(ds) == 1 for ds in per_trailer_depots.values()),
          "trailer home_depot varies across tickets")
    check("REAL8_trailer_daily_hours_under_22h",
          max_single_hr <= 16.51 and max(per_day_trailer_hrs.values()) <= 22.01,
          f"max single={max_single_hr}, max daily per trailer={max(per_day_trailer_hrs.values())}")

    # Real Europe/Copenhagen DST: 43,824 strictly unique monotonic UTC timestamps
    with open(os.path.join(TARGET_DIR, "feeder_hourly_storm_weather_2021_2025.csv")) as fh:
        utc_ts = [r["timestamp_utc"] for r in csv.DictReader(fh)]
    check("REAL9_unique_monotonic_utc_dst_hours",
          len(utc_ts) == 43824 and len(set(utc_ts)) == 43824 and utc_ts == sorted(utc_ts),
          f"unique utc={len(set(utc_ts))}/{len(utc_ts)}")

    # 2024-12-31 leap year load_index == 1.03
    with open(os.path.join(TARGET_DIR, "storm_outage_regulatory_ledger_2021_2025.csv")) as fh:
        dec31_24 = [float(r["connected_load_index"]) for r in csv.DictReader(fh) if r["storm_date"] == "2024-12-31"]
    check("REAL10_leap_year_2024_12_31_load_idx",
          len(dec31_24) == 2 and all(abs(v - 1.03) < 1e-9 for v in dec31_24),
          f"2024-12-31 load_idx={dec31_24}")

    # 2028 plan day_of_year 1-indexed 1..366 covering December 31
    wb_p = openpyxl.load_workbook(os.path.join(TARGET_DIR, "jfen_2028_restructuring_plan.xlsx"), data_only=True)
    p28_doys = [int(r[3]) for r in wb_p["2028 Bus-Tie Load Forecast"].iter_rows(min_row=2, values_only=True)]
    wb_p.close()
    check("REAL11_plan_2028_doy_1_to_366",
          min(p28_doys) == 1 and max(p28_doys) == 366,
          f"min={min(p28_doys)}, max={max(p28_doys)}")

    # Offshore wind radial link physically non-negative / small aux draw only
    ic_data = json.load(open(os.path.join(TARGET_DIR, "offshore_wind_interconnector_flows_2025.json")))
    hr_min = min(r["net_scheduled_exchange_mwh"] for r in ic_data["records"] if r["interconnector_id"] == "HORNS_REV_400KV")
    check("REAL12_offshore_radial_realistic", hr_min >= -50.0, f"HORNS_REV min={hr_min}")

    conn = sqlite3.connect(os.path.join(TARGET_DIR, "jfen_grid_telemetry.sqlite"))
    s_order = [r[0] for r in conn.execute("SELECT substation_id FROM substation_transformer_register ORDER BY rowid")]
    f_order = [r[0] for r in conn.execute("SELECT feeder_code FROM corridor_feeder_register ORDER BY rowid")]
    conn.close()
    check("REAL4_substations_not_alphabetical", s_order != sorted(s_order), "substations sorted alphabetically")
    check("REAL5_feeders_not_alphabetical", f_order != sorted(f_order), "feeders sorted alphabetically")

    t_mtimes = [os.path.getmtime(os.path.join(TARGET_DIR, fn)) for fn in files]
    check("REAL6_distinct_target_mtimes", len(set(t_mtimes)) == len(t_mtimes), "duplicate target mtimes")

    # -------------------------------------------------------------------------
    # 6. Golden deliverables parity, live Excel formulas, and domain-native tabs
    # -------------------------------------------------------------------------
    g_files = sorted(os.listdir(GOLDEN_DIR))
    expected_g = sorted(meta["deliverables"])
    check("GOLD1_exact_deliverable_list", g_files == expected_g, f"{g_files} != {expected_g}")

    with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as z:
        check("GOLD2_golden_zip_members", sorted(z.namelist()) == expected_g, f"{z.namelist()}")

    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "jfen_2028_reliability_restructuring_model.xlsx"), data_only=False)
    check("GOLD3_workbook_opens_on_board_verdict", wb_g.active.title == "Board Verdict", f"active={wb_g.active.title}")
    banned_tabs = ["step1", "step2", "step3", "falsification", "method grid", "drop-one", "robustness"]
    check("GOLD4_domain_native_tabs_only",
          all(bt not in sn.lower() for sn in wb_g.sheetnames for bt in banned_tabs),
          f"tabs={wb_g.sheetnames}")
    ws_ec = wb_g["2028 Proposal Economics"]
    check("GOLD5_live_excel_formulas",
          str(ws_ec["G12"].value).startswith("=") and str(ws_ec["I15"].value).startswith("="),
          f"G12={ws_ec['G12'].value}, I15={ws_ec['I15'].value}")
    wb_g.close()

    with open(os.path.join(GOLDEN_DIR, "jfen_2028_proposal_verdicts.csv")) as fh:
        csv_rows = {r["proposal_id"]: r for r in csv.DictReader(fh)}
    check("GOLD6_csv_parity",
          len(csv_rows) == 4
          and all(csv_rows[k]["verdict"] == p[k]["verdict"]
                  and abs(float(csv_rows[k]["net_annual_value_dkk_m"]) - p[k]["net_value_dkk_m"]) < 1e-6
                  for k in p),
          "CSV values diverge from figures.json")

    for k in p:
        spread = p[k]["cart_range"][1] - p[k]["cart_range"][0]
        check(f"MARGIN_{k}", abs(p[k]["margin_dkk_m"]) > 2.0 * spread and p[k]["min_cart_margin"] >= 8.0,
              f"margin {abs(p[k]['margin_dkk_m'])} vs 2*spread {2*spread:.2f}, min_cart {p[k]['min_cart_margin']}")

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    check("SUB1_no_em_en_dashes", "\u2014" not in sub_txt and "\u2013" not in sub_txt, "dash in submission.md")

    print(f"CHECKS PASS ({len(PASSED)}/{len(PASSED)} assertions passed, 0 FAIL)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
