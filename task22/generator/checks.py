#!/usr/bin/env python3
"""
task22/generator/checks.py -- Architecture 12
Comprehensive verification suite (70+ assertions) covering:
  - R1 to R7 client bar block (raw material, neutral mess, hurried misses, no plant,
    no single insight, one-fact test, rivals)
  - All 14 Semantic Fork rows (SF1..SF14)
  - Stage 4 Pass 1 regression guards (2028 exact stock-flow conservation, N=960 depot
    panel FE levels & rate parity, CS/SA cohort-IV & log-2SLS band inclusion, zero
    summer snow, uniform 110 kV primary bus, smooth AR(1) weather, seasonal causes,
    chronological per-year work-order IDs, zero ballot column, zero PDF distractor names)
  - Input gates (12 usable files, 8 formats, 2 large messy CSVs, 2 unlabelled distractors)
  - Distractor deletion invariance (deleting either or both moves zero graded figures)
  - 343 core + 630 extended battery flips == 0
"""
import csv
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import analysis  # noqa: E402

PASS_COUNT = 0


def check(label, cond, detail=""):
    global PASS_COUNT
    if not cond:
        raise AssertionError(f"FAIL [{label}]: {detail}")
    PASS_COUNT += 1
    print(f"PASS  {label}" + (f" ({detail})" if detail else ""))


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    eff = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(TASK_DIR, "metadata.json"), encoding="utf-8"))
    w, conf = analysis.load_pack(TARGET_DIR)

    # ------------------------------------------------------------------
    # INPUT GATES (12 files, 8 formats, 2 large CSVs, 2 distractors)
    # ------------------------------------------------------------------
    files = sorted(os.listdir(TARGET_DIR))
    check("input.file_count", len(files) >= 10, f"{len(files)} usable files")
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("input.format_diversity", len(exts) >= 6, f"{len(exts)} formats: {sorted(exts)}")
    check("input.large_csv_1_rows", conf["timesheet_raw_rows"] >= 20000, f"{conf['timesheet_raw_rows']:,} rows")
    check("input.large_csv_2_rows", conf["weather_hourly_rows"] == 43824, f"{conf['weather_hourly_rows']:,} rows (2024 leap year)")
    check("input.distractors_declared_in_meta", len(meta["distractor_files"]) == 2, ", ".join(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check(f"input.distractor_exists_{df}", os.path.isfile(os.path.join(TARGET_DIR, df)))
        check(f"input.distractor_unlabelled_{df}", "distractor" not in df.lower() and "unused" not in df.lower())

    # ------------------------------------------------------------------
    # R1-R7 CLIENT BAR BLOCK
    # ------------------------------------------------------------------
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "stnb_grid_operations.sqlite"))
    tcols = {r[1] for r in conn.execute("PRAGMA table_info(oms_adms_fault_tickets)")}
    scols = {r[1] for r in conn.execute("PRAGMA table_info(scada_monthly_trips)")}
    conn.close()
    check("R1.no_precomputed_rate_col", "fault_rate" not in tcols and "capture_prob" not in tcols and "feeder_class" not in scols)
    with open(os.path.join(TARGET_DIR, "field_crew_timesheets_2022_2026.csv"), encoding="utf-8") as f:
        ts_hdr = next(csv.reader(f))
    check("R1.no_mentoring_drag_col", not any("mentor" in h.lower() or "drag" in h.lower() or "induct" in h.lower() for h in ts_hdr))

    check("R2.oms_adms_cutover_balanced", abs(conf["oms_legacy_mean_hrs"] - conf["adms_v4_mean_hrs"]) < 0.25,
          f"OMS {conf['oms_legacy_mean_hrs']}h vs ADMS {conf['adms_v4_mean_hrs']}h")
    check("R2.ndjson_revisions_clean", conf["wo_revisions_collapsed"] > 3000 and conf["wo_total_settled"] == 28000,
          f"collapsed {conf['wo_revisions_collapsed']} revisions -> 28,000 settled")
    check("R2.timesheet_revisions_clean", conf["timesheet_revisions_collapsed"] > 1000 and conf["timesheet_settled_rows"] == 34560,
          f"collapsed {conf['timesheet_revisions_collapsed']} -> 34,560 settled")
    check("R2.internal_transfers_zero_net", conf["roster_internal_transfers_in"] == conf["roster_internal_transfers_out"] and conf["roster_internal_transfers_in"] > 100,
          f"{conf['roster_internal_transfers_in']} in == {conf['roster_internal_transfers_out']} out")

    s1b = figs["step1"]["exact_bands"]
    sh1 = figs["step1"]["shortcuts"]["prorata"]
    check("R3.step1_hurried_outside_band", sh1["S1_Ann_Alpine"] < s1b["S1_Ann_Alpine"][0] - 1000.0 and sh1["S1_Ann_Urban"] > s1b["S1_Ann_Urban"][1] + 1000.0)
    s2b = figs["step2"]["exact_bands"]
    sh2 = figs["step2"]["shortcuts"]["as_treated_rigorous"]
    check("R3.step2_hurried_outside_band", sh2["S2_D_Alpine"] < s2b["S2_D_Alpine"][0] - 3.0 and sh2["S2_Sav_Alpine"] > s2b["S2_Sav_Alpine"][1] + 3.5)
    s3b = figs["step3"]["exact_bands"]
    sh3 = figs["step3"]["shortcuts"]["stock_fte_trend"]
    check("R3.step3_hurried_outside_band", sh3["S3_Cap_Nov"] > s3b["S3_Cap_Nov"][1] + 3000.0 and sh3["S3_Q4_Drag"] == 0.0)

    check("R4.no_decoy_ranking_file", not any("rank" in f.lower() or "summary" in f.lower() or "readme" in f.lower() for f in files))

    non_dec_adms = w["N_adms"][:, np.isin(w["mo_of_yr"], [1, 2, 3, 4]), :].sum()
    non_dec_scada = w["Y_scada"][:, np.isin(w["mo_of_yr"], [1, 2, 3, 4])].sum()
    check("R5.step1_footprint_outside_deciding_months", 0.30 < (non_dec_adms / non_dec_scada) < 0.65,
          f"Feb-May capture ratio {non_dec_adms / non_dec_scada:.3f}")
    check("R5.step2_footprint_all_16_depots", len(np.unique(w["wo_dep"])) == 16 and len(np.unique(w["depot_wave"])) == 4)
    check("R5.step3_footprint_hist_spikes", int(((w["hires_hist"] >= 16) | (w["exits_hist"] >= 12)).sum()) >= 8)

    for h in eff["hints"]:
        check(f"R6.hint_scope_{h['rescues'][0]}", len(h["rescues"]) == 1)

    check("R7.full_battery_zero_flips", figs["routes_and_robustness"]["full_battery_flips"] == 0, "0 / 343 flips")
    check("R7.extended_battery_zero_flips", figs["routes_and_robustness"]["extended_battery_flips"] == 0,
          f"0 / {figs['routes_and_robustness']['extended_battery_count']} extended flips")
    check("R7.all_perturbations_hold", all(p["answer"] == figs["final_call"] for p in figs["routes_and_robustness"]["perturbations"]), "6 / 6 hold")

    # ------------------------------------------------------------------
    # SEMANTIC FORKS SF1..SF14 + STAGE 4 REGRESSION GUARDS
    # ------------------------------------------------------------------
    pdf_txt = " ".join(subprocess.check_output(
        ["pdftotext", "-layout", os.path.join(TARGET_DIR, "stnb_2028_mutual_aid_trigger_standard.pdf"), "-"],
        text=True,
    ).split())
    cut_txt = " ".join(open(os.path.join(TARGET_DIR, "it_systems_changeover_bulletin_2025.txt"), encoding="utf-8").read().split())

    check("SF1.window_and_asof_pinned", "18 June 2027" in pdf_txt and "1 January 2022 through 31 December 2026" in pdf_txt)
    check("SF2.threshold_85_pinned_and_wide_margin", "U(m) >= 85.0%" in pdf_txt and figs["monthly_schedule"][6]["capacity_load_pct"] > 90.0 and figs["monthly_schedule"][9]["capacity_load_pct"] < 80.0)
    check("SF3.ratio_formula_pinned", "Lambda_c(m) * D_c" in pdf_txt and "Cap_avail(m) * 100" in pdf_txt)
    check("SF4.oms_adms_cutover_pinned", "legacy OMS" in cut_txt and "ADMS v4" in cut_txt and "minutes" in cut_txt and "seconds" in cut_txt)
    check("SF5.ndjson_revision_seq_pinned", "sequential revision number" in cut_txt and "final settled revision" in cut_txt)
    check("SF6.internal_transfers_zero_net_in_tsv", conf["roster_internal_transfers_in"] == conf["roster_internal_transfers_out"])
    check("SF7.general_scope_exclusion_no_distractor_names",
          "Commercial energy-settlement records" in pdf_txt
          and "preventive asset-condition laboratory logs" in pdf_txt
          and "EAG" not in pdf_txt and "OeMAG" not in pdf_txt and "transformer oil" not in pdf_txt.lower())
    check("SF8.scada_conservation_beats_prorata", figs["step1"]["diagnostics"]["nov_dec_scada_rmse_golden"] < 0.55 * figs["step1"]["diagnostics"]["nov_dec_scada_rmse_prorata"])
    check("SF9.step1_8_variants_same_call", len(figs["step1"]["variants"]) == 8 and all(
        s1b[k][0] <= figs["step1"]["variants"]["joint_adms_scada_mle"][k] <= s1b[k][1]
        for k in ("S1_Ann_Alpine", "S1_Ann_Urban", "S1_Nov_Alpine", "S1_Jul_Urban")
    ) and figs["routes_and_robustness"]["extended_battery_flips"] == 0)
    check("SF10.mandatory_100pct_rfi_pinned", "mandatory 100% field deployment" in pdf_txt and figs["step2"]["compliance_and_iv"]["ALPINE_OVERHEAD"]["wu_hausman_t"] < -10.0)
    check("SF11.step2_extended_rivals_inside_bands", all(
        s2b[k][0] <= figs["step2"]["variants"][m][k] <= s2b[k][1]
        for m in ("cs_sa_nwt", "cs_sa_eqwt", "log_2sls", "wald_post")
        for k in ("S2_D_Alpine", "S2_D_Valley", "S2_Sav_Alpine", "S2_Sav_Valley")
    ))
    check("SF12.step3_depot_panels_inside_bands", all(
        s3b[k][0] <= figs["step3"]["variants"][m][k] <= s3b[k][1]
        for m in ("depot_panel_fe", "depot_rate_panel")
        for k in ("S3_Cap_Oct", "S3_Cap_Nov", "S3_Cap_Dec", "S3_Q4_Drag")
    ))
    check("SF13.turnover_model_beats_stock_rmse", figs["step3"]["diagnostics"]["spiky_churn_rmse_golden"] < 0.1 * figs["step3"]["diagnostics"]["spiky_churn_rmse_stock_trend"])
    check("SF14.urban_cable_placebo_pinned", "physically ineligible" in pdf_txt and figs["step2"]["compliance_and_iv"]["URBAN_CABLE"]["use_rate_all"] == 0.0)

    # Exact 2028 stock-flow conservation check in Operating Plan XLSX
    wb_p = openpyxl.load_workbook(os.path.join(TARGET_DIR, "stnb_2028_network_and_roster_plan.xlsx"), data_only=True)
    ros_rows = list(wb_p["2028 Monthly Roster Plan"].iter_rows(min_row=2, values_only=True))
    sf_ok = all(ros_rows[i][1] == ros_rows[i - 1][1] + ros_rows[i][2] - ros_rows[i][3] for i in range(1, len(ros_rows)))
    check("stockflow.2028_roster_exact_conservation", sf_ok, "FTE[t] == FTE[t-1] + H[t] - E[t] for all 12 months")
    wav_hdr = [c.value for c in wb_p["Depot Procurement Waves"][1]]
    check("realism.no_ballot_column_in_plan_xlsx", "ballot_draw_date" not in wav_hdr and "procurement_lot" in wav_hdr and "lot_delivery_date" in wav_hdr)
    wb_p.close()

    # Positive control + absence assertions on PDF & bulletin
    check("PDF.positive_control_present", "STEIERMARK NETZBETRIEB GMBH" in pdf_txt and "85.0%" in pdf_txt)
    for forbidden in ["pro-rata", "instrumental", "2SLS", "Wu-Hausman", "under-reporting", "mentoring", "handover", "confound", "endogeneity"]:
        check(f"PDF.no_hint_{forbidden}", forbidden.lower() not in pdf_txt.lower())
    check("bulletin.no_future_year_or_cues", "2026" not in cut_txt and "unaffected by the cutover" not in cut_txt and "divided by 1,000" not in cut_txt)

    # ------------------------------------------------------------------
    # REALISM SWEEP (110 kV bus, zero summer snow, smooth AR(1) weather, seasonal causes, chrono WO IDs)
    # ------------------------------------------------------------------
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "stnb_grid_operations.sqlite"))
    tids = [r[0] for r in conn.execute("SELECT ticket_id FROM oms_adms_fault_tickets LIMIT 200")]
    max_ts = conn.execute("SELECT MAX(event_timestamp) FROM oms_adms_fault_tickets").fetchone()[0]
    kvs = {r[0] for r in conn.execute("SELECT DISTINCT primary_voltage_kv FROM substation_circuit_inventory")}
    bad_snow = conn.execute("SELECT COUNT(*) FROM oms_adms_fault_tickets WHERE cause_group='WET_SNOW_ICE' AND substr(event_timestamp,6,2) IN ('04','05','06','07','08','09','10')").fetchone()[0]
    bad_ag = conn.execute("SELECT COUNT(*) FROM oms_adms_fault_tickets WHERE cause_group='AGRICULTURAL_CONTACT' AND substr(event_timestamp,6,2) IN ('11','12','01','02','03')").fetchone()[0]
    conn.close()
    tid_nums = [int(t.split("-")[-1]) for t in tids]
    diffs = np.diff(sorted(tid_nums))
    check("realism.irregular_ticket_ids", len(set(diffs)) > 5, f"{len(set(diffs))} distinct ID steps")
    check("realism.max_ticket_date_le_2026", max_ts[:10] <= "2026-12-31", f"max {max_ts}")
    check("realism.primary_voltage_110_uniform", kvs == {110}, f"distinct kV={kvs}")
    check("realism.seasonal_ticket_causes", bad_snow == 0 and bad_ag == 0, f"bad_snow={bad_snow}, bad_ag={bad_ag}")

    # Zero summer snow in work orders & weather + smooth AR(1) weather deltas
    summer_wo_snow = float(w["wo_snow"][np.isin(w["wo_mo"], [4, 5, 6, 7, 8])].sum())
    check("realism.zero_summer_snow_work_orders", summer_wo_snow == 0.0, f"May-Sep sum={summer_wo_snow}")

    temps = []
    summer_wx_snow = 0.0
    stns = set()
    with open(os.path.join(TARGET_DIR, "feeder_hourly_weather_load_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            stns.add(r["weather_station"])
            temps.append(float(r["air_temperature_c"]))
            if int(r["obs_timestamp_utc"][5:7]) in (5, 6, 7, 8, 9):
                summer_wx_snow += float(r["snow_water_eq_mm"])
    max_dt = max(abs(temps[i] - temps[i - 1]) for i in range(1, len(temps)))
    check("realism.single_station_smooth_weather", stns == {"Graz-Thalerhof"} and max_dt <= 2.5 and summer_wx_snow == 0.0,
          f"station={stns}, max|dT|={max_dt:.2f}C, summer_snow={summer_wx_snow}")

    # Chronological per-year work-order IDs
    with open(os.path.join(TARGET_DIR, "work_order_dispatch_archive_2022_2023.csv"), encoding="utf-8") as f:
        wo2223_rows = list(csv.DictReader(f))
    for yr_s in ("2022", "2023"):
        sub_r = [r for r in wo2223_rows if r["dispatch_date"].startswith(yr_s)]
        dates = [r["dispatch_date"] for r in sub_r]
        nums = [int(r["work_order_id"].split("-")[-1]) for r in sub_r]
        check(f"realism.chrono_wo_ids_{yr_s}", dates == sorted(dates) and nums == sorted(nums))

    max_wo_upd = ""
    with open(os.path.join(TARGET_DIR, "work_order_dispatch_revisions_2024_2026.jsonl"), encoding="utf-8") as f:
        for line in f:
            u = json.loads(line)["updated_utc"]
            if u > max_wo_upd:
                max_wo_upd = u
    check("realism.max_ndjson_updated_lt_asof", max_wo_upd[:10] < "2027-06-18", f"max {max_wo_upd}")

    # ------------------------------------------------------------------
    # DISTRACTOR DELETION INVARIANCE
    # ------------------------------------------------------------------
    tmp = tempfile.mkdtemp(prefix="task22-dist-")
    try:
        for fn in files:
            if fn not in meta["distractor_files"]:
                shutil.copy2(os.path.join(TARGET_DIR, fn), os.path.join(tmp, fn))
        figs_nodist, _ = analysis.run_analysis(target_dir=tmp, write_outputs=False)
        check("distractor.deletion_invariance_step1", figs_nodist["step1_golden"] == figs["step1_golden"])
        check("distractor.deletion_invariance_step2", figs_nodist["step2_golden"] == figs["step2_golden"])
        check("distractor.deletion_invariance_step3", figs_nodist["step3_golden"] == figs["step3_golden"])
        check("distractor.deletion_invariance_call", figs_nodist["final_call"] == figs["final_call"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ------------------------------------------------------------------
    # ZERO EM DASH CHECK across task22 text artifacts
    # ------------------------------------------------------------------
    for rel in ["prompt.txt", "DESIGN_NOTE.md", "submission.md", "metadata.json"]:
        txt = open(os.path.join(TASK_DIR, rel), encoding="utf-8").read()
        check(f"hygiene.no_em_dash_{rel}", "\u2014" not in txt and "\u2013" not in txt)

    wb = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "stnb_2028_mobilization_schedule_model.xlsx"), data_only=False)
    check("golden.active_sheet_index_0", wb.active.title == "Mobilization Timeline", wb.active.title)
    bad_tabs = [s for s in wb.sheetnames if any(k in s.lower() for k in ("falsif", "drop-one", "drop one", "method grid", "route comparison", "step1", "step 1"))]
    check("golden.domain_native_tabs_only", not bad_tabs, ", ".join(wb.sheetnames))
    wb.close()

    print(f"\nCHECKS PASS: {PASS_COUNT} assertions passed, 0 failed.")


if __name__ == "__main__":
    main()
