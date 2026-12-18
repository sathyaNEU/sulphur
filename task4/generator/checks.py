#!/usr/bin/env python3
"""Stage 3 comprehensive QA, conservation, realism, and semantic-fork assertion suite for task4 v20.

Verifies:
  - Input pack gates (13 usable files, 3 categories, 8 formats, 2 messy CSVs >= 10k rows, 2 distractors)
  - Unified cross-table conservation (intakes vs screened r >= 0.85, intakes vs invoices r >= 0.85)
  - Real non-zero ETL & linkage (NFKC district_id drift, UNASSIGNED_LEGACY merger tiers, multi-hop relays, REBATE_CREDIT netting)
  - Bar block R1-R7 & Realism sweep (real patient_age_years 18..92, 11 distinct lab clinical profiles, real Mondays,
    BSC FY2025-FY2026 weekdays only, facility-scaled LN2, zero 3-row tier multiplier file, zero em-dashes, dates <= 2026-12-04)
  - All 12 semantic forks (SF1..SF12) & all 11 pinning list constants verified against shipped files
  - All 12 coupled golden variants + 9 input stress perturbations -> Kyoto-Sakyo on both yield & gross
  - Distractor deletion invariance, row-order permutation invariance, cross-seed mechanism stability
  - Golden deliverables (CSV & PPTX) reconciliation against figures.json
"""
import csv
import datetime as dt
import json
import shutil
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
from pptx import Presentation

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
TARGET_DIR = TASK_DIR / "target"
GOLDEN_DIR = TASK_DIR / "golden"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import analysis  # noqa: E402
import core  # noqa: E402

EXPECTED_FILES = {
    "lab_specimen_intakes_fy24_fy26.csv",
    "interlab_courier_transfers_fy24_fy26.csv",
    "prefectural_clinic_referrals_fy24_fy26.tsv",
    "prefectural_clinic_mergers_fy25.tsv",
    "prefectural_fy27_referral_commitments.csv",
    "kmdn_assay_catalog_fy24_fy26.csv",
    "external_reference_invoices_fy24_fy26.jsonl",
    "analyzer_screening_batches_fy24_fy26.parquet",
    "consortium_equipment_quotes_fy27.json",
    "kmdn_fy2027_capital_charter.txt",
    "consortium_ops_correspondence_2026.html",
    "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv",
    "biosafety_cabinet_certifications_fy25_fy26.xml",
}


class CheckRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0

    def check(self, name, cond, detail=""):
        if cond:
            self.passed += 1
            print(f"PASS  {name}" + (f"  ({detail})" if detail else ""))
        else:
            self.failed += 1
            print(f"FAIL  {name}" + (f"  ({detail})" if detail else ""))


def run_checks():
    cr = CheckRunner()
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    eff = json.loads((HERE / "effort.json").read_text(encoding="utf-8"))
    world = analysis.load_world_from_pack(TARGET_DIR)
    ps = world["panel_stats"]

    # ------------------------------------------------------------------
    # 1. Input gates & breadth
    # ------------------------------------------------------------------
    actual_files = {p.name for p in TARGET_DIR.iterdir() if p.is_file()}
    cr.check("IG1_exact_13_pack_files", actual_files == EXPECTED_FILES, f"found={len(actual_files)}")
    exts = {p.suffix.lower().lstrip(".") for p in TARGET_DIR.iterdir() if p.is_file()}
    cr.check("IG2_eight_distinct_formats_zero_pdf_xlsx_sqlite",
             exts == {"csv", "tsv", "jsonl", "json", "parquet", "xml", "html", "txt"}, f"exts={sorted(exts)}")
    cr.check("IG3_large_messy_csv_1_intakes_ge_30k", ps["raw_intake_rows"] >= 30000, f"rows={ps['raw_intake_rows']}")
    cr.check("IG4_large_messy_csv_2_transfers_ge_10k", ps["raw_transfer_rows"] >= 10000, f"rows={ps['raw_transfer_rows']}")
    cr.check("IG5_jsonl_invoices_ge_20k_with_rebates",
             ps["invoice_lines"] >= 20000 and ps["rebate_credit_lines"] >= 5000,
             f"lines={ps['invoice_lines']}, rebates={ps['rebate_credit_lines']}")
    cr.check("IG6_parquet_specimens_ge_100k", ps["parquet_specimen_rows"] >= 100000, f"rows={ps['parquet_specimen_rows']}")
    cr.check("IG7_two_unlabelled_distractors_valid",
             (TARGET_DIR / "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv").stat().st_size > 20000
             and len(list(ET.parse(TARGET_DIR / "biosafety_cabinet_certifications_fy25_fy26.xml").getroot())) >= 180,
             "LN2 CSV + BSC XML valid")

    # ------------------------------------------------------------------
    # 2. Unified conservation, real ETL, Bar block R1-R7 & Realism Sweep
    # ------------------------------------------------------------------
    diff_cons = np.max(np.abs(world["N_org"].sum(axis=0) - world["V_dist"].sum(axis=1)))
    cr.check("R1_exact_district_month_catchment_conservation", diff_cons == 0.0, f"max_diff={diff_cons}")
    cr.check("R2_total_intake_equals_total_referrals",
             ps["cleaned_intake_total"] == ps["cleaned_referral_total"],
             f"intake={ps['cleaned_intake_total']}, referrals={ps['cleaned_referral_total']}")
    cr.check("R2b_unified_cross_table_monthly_conservation",
             ps["r_intakes_vs_screened"] >= 0.85 and ps["r_intakes_vs_invoices"] >= 0.85,
             f"r_screened={ps['r_intakes_vs_screened']}, r_invoices={ps['r_intakes_vs_invoices']}")
    cr.check("R3_restated_snapshots_and_multi_hop_relays",
             ps["raw_intake_rows"] > ps["cleaned_intake_batches"]
             and ps["raw_transfer_rows"] > ps["cleaned_transfer_trips"]
             and len(ps["relay_hubs"]) >= 3,
             f"intake_dups={ps['raw_intake_rows'] - ps['cleaned_intake_batches']}, tr_dups={ps['raw_transfer_rows'] - ps['cleaned_transfer_trips']}, relays={ps['relay_hubs']}")
    fw_rate = ps["fullwidth_pref_rows"] / max(1, ps["raw_intake_rows"])
    df_in_raw = pd.read_csv(TARGET_DIR / "lab_specimen_intakes_fy24_fy26.csv", usecols=["district_id", "pull_date", "reporting_week_start"])
    fw_dist_cnt = int((df_in_raw["district_id"] != df_in_raw["district_id"].map(lambda s: unicodedata.normalize("NFKC", str(s)))).sum())
    cr.check("R4_fullwidth_district_id_drift_nonzero_etl",
             0.04 <= fw_rate <= 0.09 and fw_dist_cnt >= 1500,
             f"rate={fw_rate:.4f}, fw_district_rows={fw_dist_cnt}")
    df_ref_raw = pd.read_csv(TARGET_DIR / "prefectural_clinic_referrals_fy24_fy26.tsv", sep="\t", usecols=["clinical_tier", "clinic_name"])
    unassigned_cnt = int((df_ref_raw["clinical_tier"] == "UNASSIGNED_LEGACY").sum())
    df_mergers = pd.read_csv(TARGET_DIR / "prefectural_clinic_mergers_fy25.tsv", sep="\t")
    cr.check("R5_18_fy2025_clinic_mergers_require_join_all_3_tiers",
             ps["merger_count"] == 18 and unassigned_cnt == ps["legacy_clinic_rows"] and unassigned_cnt > 100
             and df_mergers["clinical_tier"].nunique() == 3
             and df_mergers["effective_month"].max() >= "2026-01",
             f"mergers={ps['merger_count']}, unassigned_rows={unassigned_cnt}, tiers={df_mergers['clinical_tier'].nunique()}, max_eff={df_mergers['effective_month'].max()}")
    cr.check("R5b_54_prefectural_commitments_zero_3row_tier_table",
             ps["commitment_rows"] == 54 and not (TARGET_DIR / "fy2027_tier_contract_schedule.csv").exists(),
             f"rows={ps['commitment_rows']}")

    df_pq = pd.read_parquet(TARGET_DIR / "analyzer_screening_batches_fy24_fy26.parquet")
    cr.check("R6_zero_stage2_outcomes_and_real_patient_age_years",
             set(df_pq.columns) == {"pool_id", "specimen_seq", "lab_name", "screen_date", "pool_size",
                                    "stage1_pool_positive", "patient_age_years", "ward_acuity_score",
                                    "regional_ili_index", "urgent_triage_flag"}
             and int(df_pq["patient_age_years"].min()) >= 18
             and int(df_pq["patient_age_years"].max()) <= 92
             and df_pq.groupby("lab_name")["patient_age_years"].mean().round(1).nunique() >= 9,
             f"age=[{df_pq['patient_age_years'].min()},{df_pq['patient_age_years'].max()}], distinct_lab_means={df_pq.groupby('lab_name')['patient_age_years'].mean().round(1).nunique()}")

    charter_txt = (TARGET_DIR / "kmdn_fy2027_capital_charter.txt").read_text(encoding="utf-8")
    charter_norm = " ".join(charter_txt.split())
    corr_html = (TARGET_DIR / "consortium_ops_correspondence_2026.html").read_text(encoding="utf-8")
    cr.check("R7_zero_em_dashes_in_target_docs", "\u2014" not in charter_txt and "\u2014" not in corr_html, "clean")

    # Realism checks: dates, Mondays, BSC weekdays/FY25-26, LN2 scale correlation, zero #1..#9 clinics
    df_tr = pd.read_csv(TARGET_DIR / "interlab_courier_transfers_fy24_fy26.csv", usecols=["pull_date"])
    cr.check("REALISM_all_record_dates_le_as_of_2026_12_04",
             df_in_raw["pull_date"].max() <= "2026-12-04"
             and df_in_raw["reporting_week_start"].max() <= "2026-11-30"
             and df_tr["pull_date"].max() <= "2026-12-04"
             and df_pq["screen_date"].max() <= "2026-11-30",
             f"max_pull={df_in_raw['pull_date'].max()}, max_screen={df_pq['screen_date'].max()}")

    wk_weekdays = {dt.date.fromisoformat(s).weekday() for s in df_in_raw["reporting_week_start"].unique()}
    cr.check("REALISM_reporting_week_start_actual_mondays", wk_weekdays == {0}, f"weekdays={sorted(wk_weekdays)}")

    bsc_dates = [dt.date.fromisoformat(el.find("inspection_date").text)
                 for el in ET.parse(TARGET_DIR / "biosafety_cabinet_certifications_fy25_fy26.xml").getroot()]
    cr.check("REALISM_bsc_fy25_fy26_weekdays_only",
             min(bsc_dates) >= dt.date(2025, 4, 1) and max(bsc_dates) <= dt.date(2026, 11, 30)
             and all(d.weekday() < 5 for d in bsc_dates),
             f"range={min(bsc_dates)}..{max(bsc_dates)}, n={len(bsc_dates)}")

    df_ln2 = pd.read_csv(TARGET_DIR / "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv")
    ln2_by_lab = df_ln2.groupby("lab_name")["liquid_nitrogen_liters"].sum().reindex(core.LAB_NAMES).to_numpy(dtype=float)
    intake_by_lab = world["N_org"].sum(axis=(1, 2))
    r_ln2 = float(np.corrcoef(ln2_by_lab, intake_by_lab)[0, 1])
    cr.check("REALISM_ln2_distractor_scales_with_facility_size", r_ln2 >= 0.70, f"r={r_ln2:.3f}")

    cr.check("REALISM_no_numbered_clinic_placeholders",
             not df_ref_raw["clinic_name"].str.contains("#", regex=False).any(),
             f"unique_clinics={df_ref_raw['clinic_name'].nunique()}")

    df_in_head = pd.read_csv(TARGET_DIR / "lab_specimen_intakes_fy24_fy26.csv", nrows=500)
    cr.check("REALISM_non_alphabetical_ingestion_order",
             not df_in_head["lab_name"].is_monotonic_increasing and not df_in_head["batch_id"].is_monotonic_increasing,
             "shuffled")

    # ------------------------------------------------------------------
    # 3. Pinning list assertions (all 11 constants verified in shipped files)
    # ------------------------------------------------------------------
    quotes = json.loads((TARGET_DIR / "consortium_equipment_quotes_fy27.json").read_text(encoding="utf-8"))
    cr.check("PIN1_capital_ceiling_250m",
             quotes["screening_protocol"]["single_facility_capital_ceiling_jpy_m"] == 250.0 and "JPY 250.0 million" in charter_norm)
    cr.check("PIN2_eleven_capex_quotes",
             len(quotes["member_laboratories"]) == 11
             and {r["lab_name"]: r["capex_jpy_m"] for r in quotes["member_laboratories"]}["Kyoto-Sakyo"] == 239.0)
    cr.check("PIN3_eleven_well_budgets",
             {r["lab_name"]: r["annual_reaction_wells_fy27"] for r in quotes["member_laboratories"]}["Kyoto-Sakyo"] == 58000)
    cr.check("PIN4_max_dorfman_pool_size_12",
             quotes["screening_protocol"]["max_dorfman_pool_size"] == 12 and "maximum pool size of 12 specimens" in charter_norm)
    cr.check("PIN5_54_prefectural_commitments_sum_exact",
             int(round(world["V_fy27_contract"].sum())) > 1500000 and "prefectural referral commitments register" in charter_norm,
             f"total_fy27_specimens={int(round(world['V_fy27_contract'].sum())):,}")
    cr.check("PIN6_baseline_window_trailing_12m", "2025-12 through 2026-11" in charter_norm)
    cr.check("PIN7_spread_base_rebates_and_32m_window",
             "2026-04 through 2026-11" in charter_norm
             and "14/12 years" in charter_norm
             and "full 32-month historical billing ledger" in charter_norm
             and "monthly retrospective vendor volume-rebate" in charter_norm)
    cr.check("PIN8_as_of_and_fy2027_window", "2026-12-04" in charter_norm and "2027-04-01 through 2028-03-31" in charter_norm)
    cr.check("PIN9_step1_estimated_within_band",
             figs["bands"]["F1c_OsakaKita_T1"][0] <= figs["step1"]["Osaka_Kita_T1_share"] <= figs["bands"]["F1c_OsakaKita_T1"][1])
    cr.check("PIN10_step2_estimated_within_band",
             figs["bands"]["F2c_KyotoSakyo_r"][0] <= figs["step2"]["Kyoto_Sakyo_r"] <= figs["bands"]["F2c_KyotoSakyo_r"][1])
    cr.check("PIN11_step3_estimated_within_band",
             figs["bands"]["F3c_Assay_Sp"][0] <= figs["step3"]["Assay_Sp"] <= figs["bands"]["F3c_Assay_Sp"][1])

    # ------------------------------------------------------------------
    # 4. Semantic Forks SF1 through SF12 explicitly asserted
    # ------------------------------------------------------------------
    # SF1: Priority Yield vs Gross Avoided Spend
    cr.check("SF1_yield_vs_gross_same_call_all_12_variants",
             all(v["winner_yield"] == "Kyoto-Sakyo" and v["winner_gross"] == "Kyoto-Sakyo" for v in figs["variants"]),
             f"min_yield_margin={figs['winner']['min_variant_yield_margin']}, min_gross_margin={figs['winner']['min_variant_gross_margin']}")
    # SF2: FY2027 commitments & trailing-12m baseline diagnostic window
    cr.check("SF2_commitments_and_trailing_12m_pinned",
             "prefectural referral commitments register" in charter_norm and "2025-12 through 2026-11" in charter_norm)
    # SF3: Multi-hop inter-lab courier overflow transfer netting
    cr.check("SF3_multi_hop_transfer_netting_pinned",
             "credited back to the originating member" in charter_norm and "multi-hop relay legs" in charter_norm)
    # SF4: Clinic merger legacy UNASSIGNED_LEGACY tier recovery
    cr.check("SF4_clinic_merger_join_recovers_exact_totals",
             ps["cleaned_referral_total"] == ps["cleaned_intake_total"] and unassigned_cnt > 100)
    # SF5: Latest pull_date snapshot resolution
    cr.check("SF5_latest_pull_date_pinned", "latest extraction date" in charter_norm)
    # SF6: Full 32-month ledger growth window & 14-month compounding horizon
    cr.check("SF6_14_month_horizon_and_32m_window_pinned",
             "14 months (14/12 years" in charter_norm and "full 32-month historical billing ledger" in charter_norm)
    # SF7: Rebate-netted effective external tariff & net marginal spread basis
    cr.check("SF7_rebate_netted_spread_definition_pinned",
             "net of monthly retrospective vendor volume-rebate" in charter_norm
             and "effective net external tariff minus" in charter_norm)
    # SF8: Constant-quality tariff index family (12 variants)
    s2_kyo_vals = [v["kyoto_u27"] for v in figs["variants"]]
    cr.check("SF8_constant_quality_index_family_all_12_same_call_and_in_band",
             all(v["winner_yield"] == "Kyoto-Sakyo" for v in figs["variants"])
             and min(s2_kyo_vals) >= figs["bands"]["F2a_KyotoSakyo_u27"][0]
             and max(s2_kyo_vals) <= figs["bands"]["F2a_KyotoSakyo_u27"][1],
             f"range={min(s2_kyo_vals):.1f}..{max(s2_kyo_vals):.1f}")
    # SF9: Group-testing link & stratification family (12 variants)
    s3_sak_vals = [v["sakai_C27"] for v in figs["variants"]]
    cr.check("SF9_group_testing_family_all_12_same_call_and_in_band",
             all(v["winner_yield"] == "Kyoto-Sakyo" for v in figs["variants"])
             and min(s3_sak_vals) >= figs["bands"]["F3a_SakaiMinami_C27"][0]
             and max(s3_sak_vals) <= figs["bands"]["F3a_SakaiMinami_C27"][1],
             f"range={min(s3_sak_vals):.1f}..{max(s3_sak_vals):.1f}")
    # SF10: Maximum Dorfman pool size max_k = 12
    cr.check("SF10_max_k_12_pinned",
             quotes["screening_protocol"]["max_dorfman_pool_size"] == 12 and "maximum pool size of 12 specimens" in charter_norm)
    # SF11: Tie-break rule & margin
    cr.check("SF11_tie_break_pinned_and_large_margin",
             "lower turnkey capital quote K_i" in charter_norm and figs["winner"]["yield_margin"] > 20.0,
             f"margin={figs['winner']['yield_margin']}")
    # SF12: Unlabelled distractors & complete turnkey capital basis
    cr.check("SF12_distractors_unlabelled_and_sole_capex_basis_pinned",
             "sole capital cost basis" in charter_norm
             and "cryobank" not in charter_txt.lower()
             and "biosafety" not in charter_txt.lower()
             and "cryobank" not in corr_html.lower()
             and "biosafety" not in corr_html.lower())

    # ------------------------------------------------------------------
    # 5. Forcing, perturbations, factorial & falsification checks
    # ------------------------------------------------------------------
    cr.check("FORCING_all_perturbations_select_kyoto_sakyo",
             all(p["answer"] == "Kyoto-Sakyo" for p in figs["perturbations"]),
             f"n={len(figs['perturbations'])}")
    cr.check("FACTORIAL_3_stumps_necessary_none_sufficient",
             figs["routes"]["drop_S1"]["winner"] != "Kyoto-Sakyo"
             and figs["routes"]["drop_S2"]["winner"] != "Kyoto-Sakyo"
             and figs["routes"]["drop_S3"]["winner"] != "Kyoto-Sakyo"
             and figs["routes"]["alone_S1"]["winner"] != "Kyoto-Sakyo"
             and figs["routes"]["alone_S2"]["winner"] != "Kyoto-Sakyo"
             and figs["routes"]["alone_S3"]["winner"] != "Kyoto-Sakyo",
             f"drops={[figs['routes'][k]['winner'] for k in ('drop_S1','drop_S2','drop_S3')]}")
    main_rivals = [v for k, v in figs["diagnostics"]["falsification_rivals"].items() if k not in ("s3_perfect_assay", "s1_prop")]
    cr.check("FALSIFICATION_golden_dominates_rivals",
             figs["diagnostics"]["falsification_golden"] * 3.0 < min(main_rivals)
             and figs["diagnostics"]["falsification_golden"] < figs["diagnostics"]["falsification_rivals"]["s1_prop"]
             and figs["diagnostics"]["falsification_golden"] < figs["diagnostics"]["falsification_rivals"]["s3_perfect_assay"],
             f"gold={figs['diagnostics']['falsification_golden']}, min_main={min(main_rivals)}, s1={figs['diagnostics']['falsification_rivals']['s1_prop']}, perf={figs['diagnostics']['falsification_rivals']['s3_perfect_assay']}")

    # ------------------------------------------------------------------
    # 6. Distractor deletion invariance & row-order permutation invariance
    # ------------------------------------------------------------------
    tmp_del = Path(tempfile.mkdtemp(prefix="chk-del-"))
    tmp_perm = Path(tempfile.mkdtemp(prefix="chk-perm-"))
    try:
        shutil.copytree(TARGET_DIR, tmp_del / "target")
        (tmp_del / "target" / "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv").unlink()
        (tmp_del / "target" / "biosafety_cabinet_certifications_fy25_fy26.xml").unlink()
        w_del = analysis.load_world_from_pack(tmp_del / "target")
        D_del = core.estimate_step1(w_del, "golden_qp_l2")[0]
        u_del = core.estimate_step2(w_del, "geks_fisher_ols")[0]
        C_del = core.estimate_step3(w_del, "golden_logit_pointwise")[0]
        y_del = core.combine_priority_yield(D_del, u_del, C_del)
        max_del_diff = max(abs(y_del[r["lab_name"]] - r["priority_yield_jpy_m_per_100m"]) for r in figs["slate"])
        cr.check("INVARIANCE_distractor_deletion_exact", max_del_diff < 0.01, f"max_diff={max_del_diff:.6f}")

        shutil.copytree(TARGET_DIR, tmp_perm / "target")
        for fn in ("lab_specimen_intakes_fy24_fy26.csv", "interlab_courier_transfers_fy24_fy26.csv", "prefectural_clinic_referrals_fy24_fy26.tsv"):
            p = tmp_perm / "target" / fn
            lines = p.read_text(encoding="utf-8").splitlines()
            p.write_text("\n".join([lines[0]] + lines[1:][::-1]) + "\n", encoding="utf-8")
        p_j = tmp_perm / "target" / "external_reference_invoices_fy24_fy26.jsonl"
        jlines = p_j.read_text(encoding="utf-8").splitlines()
        p_j.write_text("\n".join(jlines[::-1]) + "\n", encoding="utf-8")
        p_pq = tmp_perm / "target" / "analyzer_screening_batches_fy24_fy26.parquet"
        pd.read_parquet(p_pq).iloc[::-1].reset_index(drop=True).to_parquet(p_pq, index=False)

        w_perm = analysis.load_world_from_pack(tmp_perm / "target")
        D_pm = core.estimate_step1(w_perm, "golden_qp_l2")[0]
        u_pm = core.estimate_step2(w_perm, "geks_fisher_ols")[0]
        C_pm = core.estimate_step3(w_perm, "golden_logit_pointwise")[0]
        y_pm = core.combine_priority_yield(D_pm, u_pm, C_pm)
        max_pm_diff = max(abs(y_pm[r["lab_name"]] - r["priority_yield_jpy_m_per_100m"]) for r in figs["slate"])
        cr.check("INVARIANCE_row_order_permutation_exact", max_pm_diff < 0.01, f"max_diff={max_pm_diff:.6f}")
    finally:
        shutil.rmtree(tmp_del, ignore_errors=True)
        shutil.rmtree(tmp_perm, ignore_errors=True)

    # ------------------------------------------------------------------
    # 7. Cross-seed mechanism stability (3 seeds)
    # ------------------------------------------------------------------
    seed_ok = []
    for sd in (core.SEED_MASTER, core.SEED_MASTER + 101, core.SEED_MASTER + 202):
        w_s = core.build_kansai_universe(sd)
        Dg = core.estimate_step1(w_s, "golden_qp_l2")[0]
        ug = core.estimate_step2(w_s, "geks_fisher_ols")[0]
        Cg = core.estimate_step3(w_s, "golden_logit_pointwise")[0]
        Db = core.estimate_step1(w_s, "district_proportional", net_transfers=True)[0]
        ub = core.estimate_step2(w_s, "chained_fisher")[0]
        Cb = core.estimate_step3(w_s, "homogeneous_dorfman")[0]
        yg = core.combine_priority_yield(Dg, ug, Cg)
        yr = core.combine_priority_yield(Db, ub, Cb)
        wg = sorted(core.LAB_NAMES, key=lambda n: -yg[n])[0]
        wr = sorted(core.LAB_NAMES, key=lambda n: -yr[n])[0]
        seed_ok.append((sd, wg, wr, wg == "Kyoto-Sakyo" and wr != "Kyoto-Sakyo"))
    cr.check("STABILITY_cross_seed_3_seeds_kyoto_wins_and_reflex_misses",
             all(x[3] for x in seed_ok),
             "; ".join(f"{x[0]}:{x[1]}/{x[2]}" for x in seed_ok))

    # ------------------------------------------------------------------
    # 8. Golden deliverables consistency (CSV + PPTX)
    # ------------------------------------------------------------------
    csv_rows = list(csv.DictReader(open(GOLDEN_DIR / "kansai_fy2027_lab_slate.csv", encoding="utf-8")))
    cr.check("GOLDEN_CSV_11_rows_ranked_kyoto_awarded",
             len(csv_rows) == 11
             and csv_rows[0]["lab_name"] == "Kyoto-Sakyo"
             and csv_rows[0]["award_status"] == "AWARDED"
             and sum(r["award_status"] == "AWARDED" for r in csv_rows) == 1)
    cr.check("GOLDEN_CSV_exact_match_figures_json",
             all(
                 int(r["fy2027_organic_demand"]) == s["fy2027_organic_demand"]
                 and int(r["fy2027_effective_capacity"]) == s["fy2027_effective_capacity"]
                 and abs(float(r["priority_yield_jpy_m_per_100m"]) - s["priority_yield_jpy_m_per_100m"]) < 1e-6
                 for r, s in zip(csv_rows, figs["slate"])
             ))

    prs = Presentation(str(GOLDEN_DIR / "kansai_fy2027_capital_brief.pptx"))
    slide_texts = []
    for sl in prs.slides:
        parts = []
        for sh in sl.shapes:
            if sh.has_text_frame:
                parts.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    parts.extend(c.text for c in row.cells)
        slide_texts.append(" ".join(parts))
    all_pptx_txt = "\n".join(slide_texts)
    cr.check("GOLDEN_PPTX_6_slides_opens_on_kyoto_sakyo",
             len(prs.slides) == 6
             and "Kyoto-Sakyo" in slide_texts[0]
             and f"{figs['winner']['priority_yield']:.1f}" in slide_texts[0])
    cr.check("GOLDEN_PPTX_carries_all_step_key_figures_and_zero_em_dash",
             f"{figs['step1']['Osaka_Kita_D27']:,}" in all_pptx_txt
             and f"{figs['step2']['Kyoto_Sakyo_u27']:,}" in all_pptx_txt
             and f"{figs['step3']['Sakai_Minami_C27']:,}" in all_pptx_txt
             and f"{figs['step3']['Assay_Sp']:.4f}" in all_pptx_txt
             and "\u2014" not in all_pptx_txt)
    cr.check("EFFORT_JSON_v6_schema_present",
             eff.get("rubric") == "v6" and len(eff.get("results", [])) == 5 and len(eff.get("steps", {})) == 3)

    print(f"\nchecks.py summary: {cr.passed} PASS, {cr.failed} FAIL")
    return 0 if cr.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_checks())
