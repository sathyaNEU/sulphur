#!/usr/bin/env python3
"""task22/generator/writeup.py (Architecture 6): Emit task22/submission.md strictly from
task22/generator/figures.json in the 2026-12-07 v6 answer-block format:
  ## Tags
  ## Final Recommendation          (call + single-step Result figures only)
  [## How is each model stumped?]  (preserved once triage-runs writes it after platform runs)
  ## Supplementary Questions       (grouped under CSV and XLSX deliverables; 3 asks)
  ## Step-by-Step                  (Independent step 1..3 ending on Result: + Combine)
  ## Alternative Answers / Paths   (6 Valid routes + 2 Tempting wrong approaches)

Every figure, shortcut, rival, seed, check, and band is emitted from figures.json and verified by
figures_check.py. Zero em dashes, zero markdown tables, zero cross-step references inside steps 1..3.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
DIST = ["Karlovac", "Pula", "Rijeka", "Sisak", "Varazdin", "Zadar"]
LETTERS = "abcdef"


def fmt(x, dp=2):
    return f"{float(x):,.{dp}f}"


def fmt_int(x):
    return f"{int(round(float(x))):,}"


def band_str(fig, step_key, d):
    lo, hi = fig["bands"][step_key][d]
    return f"{fmt(lo, 2)} to {fmt(hi, 2)}"


def var_range(vmap, d):
    vals = [float(v[d]) for v in vmap.values()]
    return f"{fmt(min(vals), 2)} to {fmt(max(vals), 2)}"


def dist_list_vals(D, field):
    return ", ".join(f"{d} {fmt(D[d][field])}" for d in DIST)


def dist_lots_str(lots_dict):
    return ", ".join(f"{d} {lots_dict[d]}" for d in DIST)


def existing_stump_block():
    if not os.path.exists(SUB_PATH):
        return ""
    text = open(SUB_PATH, encoding="utf-8").read()
    m = re.search(r"^## How is each model stumped\?.*?(?=^## )", text, re.S | re.M)
    return m.group(0) if m and "Response 1" in m.group(0) else ""


def build_blocks(fig):
    D = fig["districts"]
    C = fig["cleaning"]
    M = fig["models"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    VS1 = fig["variants_s1"]
    VS2 = fig["variants_s2"]
    VS3 = fig["variants_s3"]
    LC = M["line_c_fit"]
    BETA = M["line_b_glm_beta"]
    RATE_M = M["line_a_daily_kwh_annual_mean"]

    out = []
    w = out.append

    # 0. Tags (not pasted)
    w("## Tags\n")
    w("Domain: Energy Systems & Utilities (distribution losses and energy balance).")
    w("Analytical objective: Data Extraction & Conformation (ETL / Pipeline Build).")
    w("Task type: Conforming three operational distribution record sets into a 2027 commercial-loss energy cover schedule under Loss Cover Procedure LC-27.\n")

    # 1. Final Recommendation (call sentence first, then single-step deciding Result figures only; zero Combine figures)
    w("## Final Recommendation\n")
    call_lots = ", ".join(f"{d} {D[d]['lots']}" for d in DIST[:-1]) + f", and {DIST[-1]} {D[DIST[-1]]['lots']}"
    ref_lots = ", ".join(str(RT["reflex"]["lots"][d]) for d in DIST)
    rig_lots = ", ".join(str(RT["rigorous"]["lots"][d]) for d in DIST)
    w(
        f"Buy {fig['total_lots']} half-megawatt 2027 annual baseload lots ({fmt(fig['total_mw'], 1)} MW) for "
        f"Sjeverojadranska Distribucija d.o.o. commercial-loss cover across the six supply districts ({call_lots}), "
        f"rejecting both the {RT['reflex']['total_lots']} lots ({ref_lots}) implied by carrying 2026 recorded levels "
        f"flat and the {RT['rigorous']['total_lots']} lots ({rig_lots}) implied by standard unadjusted models. "
        f"Expected 2027 no-contract supply energy is {fmt(D['Karlovac']['s1_golden'])} GWh in Karlovac, "
        f"{fmt(D['Pula']['s1_golden'])} GWh in Pula, {fmt(D['Rijeka']['s1_golden'])} GWh in Rijeka, "
        f"{fmt(D['Sisak']['s1_golden'])} GWh in Sisak, {fmt(D['Varazdin']['s1_golden'])} GWh in Varazdin, "
        f"and {fmt(D['Zadar']['s1_golden'])} GWh in Zadar. "
        f"Expected 2027 watch-list bypass energy is {fmt(D['Karlovac']['s2_golden'])} GWh in Karlovac, "
        f"{fmt(D['Pula']['s2_golden'])} GWh in Pula, {fmt(D['Rijeka']['s2_golden'])} GWh in Rijeka, "
        f"{fmt(D['Sisak']['s2_golden'])} GWh in Sisak, {fmt(D['Varazdin']['s2_golden'])} GWh in Varazdin, "
        f"and {fmt(D['Zadar']['s2_golden'])} GWh in Zadar. "
        f"Expected 2027 street-lantern energy burned outside the lighting-up table is "
        f"{fmt(D['Karlovac']['s3_golden'])} GWh in Karlovac, {fmt(D['Pula']['s3_golden'])} GWh in Pula, "
        f"{fmt(D['Rijeka']['s3_golden'])} GWh in Rijeka, {fmt(D['Sisak']['s3_golden'])} GWh in Sisak, "
        f"{fmt(D['Varazdin']['s3_golden'])} GWh in Varazdin, and {fmt(D['Zadar']['s3_golden'])} GWh in Zadar.\n"
    )

    # 2. How is each model stumped? (preserved once written by triage-runs)
    keep = existing_stump_block()
    if keep:
        w(keep.rstrip() + "\n")

    # 3. Supplementary Questions (grouped under CSV and XLSX deliverables; all 3 asks sit in the CSV)
    w("## Supplementary Questions\n")

    w("### commercial_loss_cover_2027.csv\n")
    w(
        "Tender upload CSV carrying one row per supply district with all three 2027 commercial-loss lines in GWh, "
        f"the district total in GWh, and the whole 0.5 MW baseload lots ({fig['total_lots']} lots total).\n"
    )

    w("1. Expected 2027 energy drawn at supplies with no contract in force by supply district (GWh):")
    for k, d in enumerate(DIST):
        w(f"   {LETTERS[k]}. {d}: {fmt(D[d]['s1_golden'])} GWh (band {band_str(fig, 'step1', d)} GWh)")
    w("")

    w("2. Expected 2027 bypass energy on supplies sitting on the December 2026 watch list by supply district (GWh):")
    for k, d in enumerate(DIST):
        w(f"   {LETTERS[k]}. {d}: {fmt(D[d]['s2_golden'])} GWh (band {band_str(fig, 'step2', d)} GWh)")
    w("")

    w("3. Expected 2027 energy street lanterns will burn outside the lighting-up table by supply district (GWh):")
    for k, d in enumerate(DIST):
        w(f"   {LETTERS[k]}. {d}: {fmt(D[d]['s3_golden'])} GWh (band {band_str(fig, 'step3', d)} GWh)")
    w("")

    w("### sjd_2027_commercial_loss_cover.xlsx\n")
    w(
        "Supporting spreadsheet opening on the district baseload lot allocation table with live formulas referencing "
        "all three commercial-loss lines, line build sheets, route comparisons, historical record checks, and the "
        f"{fmt_int(fig['extended_cartesian_combos'])}-combination variant battery.\n"
    )

    # 4. Step-by-Step (strictly independent: zero cross-step references inside Independent step 1..3)
    w("## Step-by-Step\n")

    # Independent step 1
    w("### Independent step 1: 2027 expected energy drawn at supplies with no contract in force (GWh) by district\n")
    w(
        f"1. Read `no_contract_spells_2023_2026.csv`, `supply_id_crosswalk_2024.csv`, `disconnection_rounds_2023_2026.csv`, "
        f"`loss_cover_procedure_LC-27.pdf`, and `field_services_plan_2027.pdf` per LC-27 Section 3: bridged "
        f"{fmt_int(C['spells_legacy_remapped'])} legacy pre-July 2024 supply identifiers via the "
        f"{fmt_int(C['crosswalk_pairs'])}-row crosswalk, parsed mixed Croatian and ISO dates, excluded "
        f"{fmt_int(C['spells_admin_reopen_dropped'])} same-day `admin_reopen` clerical reversals, and collapsed "
        f"{fmt_int(C['spells_dups_snapshots_dropped'])} re-export and pre-migration open snapshots retaining the latest "
        f"extract date to obtain {fmt_int(C['spells_clean_rows'])} clean spells ({fmt_int(C['spells_sign_up'])} sign-ups, "
        f"{fmt_int(C['spells_round_disc'])} round disconnections reconciling exactly with `disconnection_rounds_2023_2026.csv`, "
        f"and {fmt_int(C['spells_open_total'])} spells open on 1 January 2027: Karlovac {fmt_int(D['Karlovac']['s1_open_spells'])}, "
        f"Pula {fmt_int(D['Pula']['s1_open_spells'])}, Rijeka {fmt_int(D['Rijeka']['s1_open_spells'])}, "
        f"Sisak {fmt_int(D['Sisak']['s1_open_spells'])}, Varazdin {fmt_int(D['Varazdin']['s1_open_spells'])}, "
        f"and Zadar {fmt_int(D['Zadar']['s1_open_spells'])})."
    )
    w(
        f"2. Evaluated the hurried shortcuts on the cleaned register: carrying 2026 recorded no-contract kWh flat files "
        f"Karlovac {fmt(D['Karlovac']['s1_hurried'])}, Pula {fmt(D['Pula']['s1_hurried'])}, Rijeka {fmt(D['Rijeka']['s1_hurried'])}, "
        f"Sisak {fmt(D['Sisak']['s1_hurried'])}, Varazdin {fmt(D['Varazdin']['s1_hurried'])}, and Zadar {fmt(D['Zadar']['s1_hurried'])} GWh; "
        f"fitting time to any exit by district and premise class (pooling sign-ups with round disconnections, which ended "
        f"{fmt(D['Zadar']['s1_share_round_pct'], 1)}% to {fmt(D['Varazdin']['s1_share_round_pct'], 1)}% of spells across districts) files "
        f"{fmt(D['Karlovac']['s1_rigorous'])} to {fmt(D['Zadar']['s1_rigorous'])} GWh (Varazdin {fmt(D['Varazdin']['s1_rigorous'])} GWh); "
        f"deleting round-ended rows files {fmt(D['Sisak']['s1_cutoff'])} to {fmt(D['Rijeka']['s1_cutoff'])} GWh; and multiplying censored "
        f"mean duration by 2026 closures (assuming immediate steady state) overstates every district at {fmt(D['Sisak']['s1_onefact'])} to "
        f"{fmt(D['Rijeka']['s1_onefact'])} GWh. Per `field_services_plan_2027.pdf`, zero disconnection rounds operate in 2027 while reminder "
        f"letters continue unchanged, and the 2026 sign-up check on spells open on 1 January 2026 (fitting pre-2026 survival curves and "
        f"holding each district's 2026 competing monthly disconnection rounds fixed across eligible post-45-day rounds before each day) "
        f"refutes both any-exit pooling and round deletion (observed {fmt_int(FAL['a_signups_2026_obs'])} sign-ups against "
        f"{fmt(FAL['a_signups_2026_golden'], 1)} implied by the censored sign-up fit, versus {fmt(FAL['a_signups_2026_rigorous'], 1)} "
        f"for any-exit pooling and {fmt(FAL['a_signups_2026_cutoff'], 1)} for deleting round rows)."
    )
    w(
        f"3. Treated round-disconnected and open spells as right-censored sign-up times, estimated pooled integer-day Kaplan-Meier sign-up "
        f"survival curves by premise class (`flat`, `house`, `small_business`) with a constant hazard tail over the last 365 well-supported "
        f"days (at-risk floor 200), fitted daily kWh rates by premise class and calendar month via weighted least squares on completed spell "
        f"kWh (unweighted 12-month means: flat {fmt(RATE_M['flat'])}, house {fmt(RATE_M['house'])}, small_business "
        f"{fmt(RATE_M['small_business'])} kWh/day), and replayed calendar 2027 by combining conditional survival of the 1 January 2027 open "
        f"stock with daily 2026 account closures convolved forward through 31 December 2027 per LC-27 Section 3.2."
    )
    w(
        "4. Result: expected 2027 no-contract energy by district, "
        + "; ".join(f"{d} {fmt(D[d]['s1_golden'])} GWh (band {band_str(fig, 'step1', d)} GWh)" for d in DIST)
        + "."
    )
    w("")

    # Independent step 2
    w("### Independent step 2: 2027 expected bypass energy on the December 2026 watch list (GWh) by district\n")
    w(
        f"1. Read `inspection_ledger_2024_2026.csv`, `watch_list_2026_12.csv`, `field_services_plan_2027.pdf`, "
        f"`loss_cover_procedure_LC-27.pdf`, and `order_assessed_unauthorised_consumption.pdf` per LC-27 Section 4: removed "
        f"{fmt_int(C['ledger_dups_dropped'])} duplicate re-export ledger rows on `visit_id` keeping the latest extract date to retain "
        f"{fmt_int(C['ledger_clean_rows'])} clean historical visits across {fmt_int(C['watchlist_rows'])} December 2026 watch-list "
        f"supplies. Sorted each supply's ledger visits chronologically to reconstruct its prior visit status (`never_visited`, "
        f"`cleared`, or `bypass_confirmed`) before each historical visit and at 31 December 2026 (never-visited share by district: "
        f"Karlovac {fmt(C['watchlist_never_visited_pct']['Karlovac'], 1)}%, Pula {fmt(C['watchlist_never_visited_pct']['Pula'], 1)}%, "
        f"Rijeka {fmt(C['watchlist_never_visited_pct']['Rijeka'], 1)}%, Sisak {fmt(C['watchlist_never_visited_pct']['Sisak'], 1)}%, "
        f"Varazdin {fmt(C['watchlist_never_visited_pct']['Varazdin'], 1)}%, and Zadar {fmt(C['watchlist_never_visited_pct']['Zadar'], 1)}%)."
    )
    w(
        f"2. Evaluated the hurried shortcuts: applying each district's raw ledger hit rate ({fmt(D['Rijeka']['s2_ledger_hit_rate_pct'])}% "
        f"in Rijeka to {fmt(D['Zadar']['s2_ledger_hit_rate_pct'])}% in Zadar) across the whole December 2026 watch list files "
        f"Karlovac {fmt(D['Karlovac']['s2_hurried'])}, Pula {fmt(D['Pula']['s2_hurried'])}, Rijeka {fmt(D['Rijeka']['s2_hurried'])}, "
        f"Sisak {fmt(D['Sisak']['s2_hurried'])}, Varazdin {fmt(D['Varazdin']['s2_hurried'])}, and Zadar {fmt(D['Zadar']['s2_hurried'])} GWh; "
        f"fitting score and district effects without visit history (even with the 2027 queue replayed) files {fmt(D['Varazdin']['s2_rigorous'])} "
        f"to {fmt(D['Zadar']['s2_rigorous'])} GWh (Sisak {fmt(D['Sisak']['s2_rigorous'])} GWh); applying visit-history hit rates without "
        f"score or queue replay files {fmt(D['Varazdin']['s2_onefact'])} to {fmt(D['Zadar']['s2_onefact'])} GWh; and thresholding scores at "
        f"0.70 files {fmt(D['Sisak']['s2_cut70'])} to {fmt(D['Rijeka']['s2_cut70'])} GWh. The 2026 return-visit check on previously cleared "
        f"supplies refutes ignoring visit history: observed hit rate is {fmt(FAL['b_return_hit_obs'], 4)} against "
        f"{fmt(FAL['b_return_hit_golden'], 4)} from the score-and-history fit, versus {fmt(FAL['b_return_hit_rigorous'], 4)} for score and "
        f"district without history, {fmt(FAL['b_return_hit_score_only'], 4)} for score only, and {fmt(FAL['b_return_hit_district_rate'], 4)} "
        f"for district rates."
    )
    w(
        f"3. Fitted a pooled logistic regression on the {fmt_int(C['ledger_clean_rows'])} historical visits predicting `bypass_confirmed` "
        f"from `risk_score` and prior visit status (fitted log-odds: intercept {fmt(BETA['intercept'], 4)}, risk score "
        f"{fmt(BETA['risk_score'], 4)}, prior cleared {fmt(BETA['prior_cleared'], 4)}, prior regularised "
        f"{fmt(BETA['prior_regularised'], 4)}). Replayed the 2027 monthly inspection queue month by month (January through December 2027, "
        f"December scores descending, 24-month rest rule, monthly quotas 560, 600, 1,150, 420, 750, and 520 reaching "
        f"{fmt_int(D['Karlovac']['s2_planned_2027_visits'])}, {fmt_int(D['Pula']['s2_planned_2027_visits'])}, "
        f"{fmt_int(D['Rijeka']['s2_planned_2027_visits'])}, {fmt_int(D['Sisak']['s2_planned_2027_visits'])}, "
        f"{fmt_int(D['Varazdin']['s2_planned_2027_visits'])}, and {fmt_int(D['Zadar']['s2_planned_2027_visits'])} supplies), "
        f"and valued each supply's predicted bypass probability at Order NN-2024/118 Article 6 assessed quantities (6.0, 14.0, and "
        f"32.0 MWh/year) times its active 2027 share (`(m - 0.5)/12` if inspected in month `m`, else `1.0`) per LC-27 Section 4.2."
    )
    w(
        "4. Result: expected 2027 watch-list bypass energy by district, "
        + "; ".join(f"{d} {fmt(D[d]['s2_golden'])} GWh (band {band_str(fig, 'step2', d)} GWh)" for d in DIST)
        + "."
    )
    w("")

    # Independent step 3
    w("### Independent step 3: 2027 expected street-lantern energy burned outside the lighting-up table (GWh) by district\n")
    w(
        f"1. Read `lighting_visit_log_2021_2026.csv`, `lantern_register.csv`, `maintenance_rota.csv`, "
        f"`led_conversion_plan_2027.xlsx`, `lighting_up_table_2027.csv`, `loss_cover_procedure_LC-27.pdf`, and "
        f"`field_services_plan_2027.pdf` per LC-27 Section 5: excluded {fmt_int(C['visits_cancelled_excluded'])} cancelled "
        f"and {fmt_int(C['visits_test_excluded'])} test work orders and dropped {fmt_int(C['visits_resync_dups_dropped'])} "
        f"handheld re-sync duplicate rows on `visit_id` to retain {fmt_int(C['visits_clean_completed'])} completed attended "
        f"visits across {fmt_int(C['lantern_register_rows'])} lanterns, yielding {fmt_int(C['visits_closed_intervals'])} closed "
        f"consecutive intervals (using `fault_report_date` minus prior `visit_date` on fault attendances and `visit_date` minus "
        f"prior `visit_date` on scheduled rounds) and {fmt_int(C['visits_open_intervals'])} open spells from each lantern's last "
        f"visit to 1 January 2027."
    )
    w(
        f"2. Evaluated the hurried shortcuts: pricing 2026 `failed_on` finds at half their visit interval files "
        f"Karlovac {fmt(D['Karlovac']['s3_hurried'])}, Pula {fmt(D['Pula']['s3_hurried'])}, Rijeka {fmt(D['Rijeka']['s3_hurried'])}, "
        f"Sisak {fmt(D['Sisak']['s3_hurried'])}, Varazdin {fmt(D['Varazdin']['s3_hurried'])}, and Zadar {fmt(D['Zadar']['s3_hurried'])} GWh "
        f"(full interval files {fmt(D['Sisak']['s3_fullspan'])} to {fmt(D['Zadar']['s3_fullspan'])} GWh); fitting current-status "
        f"photocell failure on all visits with calendar-day lamp life files {fmt(D['Sisak']['s3_rigorous'])} to "
        f"{fmt(D['Zadar']['s3_rigorous'])} GWh (Rijeka {fmt(D['Rijeka']['s3_rigorous'])} GWh); reading rounds only understates "
        f"at {fmt(D['Sisak']['s3_onefact'])} to {fmt(D['Zadar']['s3_onefact'])} GWh; reading fault visits only inflates to "
        f"{fmt(D['Sisak']['s3_over'])} to {fmt(D['Zadar']['s3_over'])} GWh; omitting 2027 LED conversions files "
        f"{fmt(D['Sisak']['s3_noconv'])} to {fmt(D['Zadar']['s3_noconv'])} GWh; and dropping post-visit 2027 renewals files "
        f"{fmt(D['Sisak']['s3_firstonly'])} to {fmt(D['Zadar']['s3_firstonly'])} GWh. The fault-visit interval contrast "
        f"(cell-failed share on intervals under 600 days minus 900 days or more) refutes every visit-blind current-status "
        f"reading: observed contrast is {FAL['c_fault_contrast_obs']:+.4f} against {FAL['c_fault_contrast_golden']:+.4f} from "
        f"the joint burn-hour fit, versus {FAL['c_fault_contrast_rigorous']:+.4f} (all visits), "
        f"{FAL['c_fault_contrast_round_only']:+.4f} (rounds only), and {FAL['c_fault_contrast_fault_only']:+.4f} (fault visits only)."
    )
    w(
        f"3. Fitted the joint interval likelihood across all {fmt_int(C['visits_closed_intervals'])} closed consecutive intervals "
        f"and {fmt_int(C['visits_open_intervals'])} right-censored open spells, integrating photocell failure onset out via 24-node "
        f"Gauss-Legendre quadrature under burn-hour lamp ageing (11.3 h/day normal operation per LC-27 Section 5.1, 24.0 h/day when "
        f"failed on), recovering Weibull lamp life (shape {fmt(LC['lamp_weibull_shape'], 2)}, scale "
        f"{fmt(LC['lamp_weibull_scale_hours'], 1)} burn hours; lognormal life rejected with log-likelihood "
        f"{fmt(LC['ll_diff_vs_golden']['lognormal life'], 1)} below Weibull, filing {fmt(D['Sisak']['s3_lognormal'])} to "
        f"{fmt(D['Zadar']['s3_lognormal'])} GWh) and district photocell MTTF of Karlovac {fmt(D['Karlovac']['s3_mttf_years'])}, "
        f"Pula {fmt(D['Pula']['s3_mttf_years'])}, Rijeka {fmt(D['Rijeka']['s3_mttf_years'])}, Sisak {fmt(D['Sisak']['s3_mttf_years'])}, "
        f"Varazdin {fmt(D['Varazdin']['s3_mttf_years'])}, and Zadar {fmt(D['Zadar']['s3_mttf_years'])} years. Evaluated every lantern's "
        f"expected 2027 excess burn deterministically via daily renewal dynamic programming from its last visit (conditioned on lamp "
        f"survival to 1 January 2027) through its 2027 rota date, planned LED conversion date ({fmt_int(C['converted_routes_total'])} "
        f"routes converted), and empirical fault-repair lag (mean {fmt(C['fault_lag_mean_days'], 2)} days on closed fault intervals; "
        f"{fmt(C['fault_lag_mean_all_days'], 2)} days across all {fmt_int(C['fault_visits_total'])} completed fault attendances), pricing "
        f"day-burn intervals at daily unlit hours from `lighting_up_table_2027.csv` ({fmt(C['unlit_hours_2027_sum'])} unlit h) times "
        f"`circuit_w`. Verified against Monte Carlo renewal replay using NumPy `default_rng([22601, 4, di, 0])` across seeds 1 to 3 "
        f"(5 replicates, 4 renewal passes), shuffled lantern ordering, and re-fitting the joint likelihood on exact day-by-day lighting-up "
        f"burn hours (which files {fmt(D['Sisak']['s3_sf16_day_by_day'])} to {fmt(D['Zadar']['s3_sf16_day_by_day'])} GWh)."
    )
    w(
        "4. Result: expected 2027 street-lantern day-burn excess by district, "
        + "; ".join(f"{d} {fmt(D[d]['s3_golden'])} GWh (band {band_str(fig, 'step3', d)} GWh)" for d in DIST)
        + "."
    )
    w("")

    # Combine
    w("### Combine\n")
    tot_parts = "; ".join(
        f"{d} {fmt(D[d]['total_gwh'])} GWh ({D[d]['lots']} lots, margin {fmt(D[d]['margin_gwh'])} GWh)"
        for d in DIST
    )
    w(
        f"Per LC-27 Section 2, summing the three unrounded independent line estimates yields district expected 2027 commercial "
        f"losses and whole 4.38 GWh baseload lot counts: {tot_parts}. Total SJD procurement is {fig['total_lots']} half-megawatt "
        f"lots ({fmt(fig['total_mw'], 1)} MW, {fmt(fig['total_contracted_gwh'])} GWh contracted against "
        f"{fmt(fig['total_expected_gwh'])} GWh total expected commercial loss).\n"
    )
    w(
        f"The three lines come from completely disjoint operational records and share neither keys nor estimators. Dropping any "
        f"single step onto its hurried shortcut flips the lot schedule immediately: losing step 1 alone drops the call to "
        f"{RT['drop_S1']['total_lots']} lots ({dist_lots_str(RT['drop_S1']['lots'])}); losing step 2 alone inflates it to "
        f"{RT['drop_S2']['total_lots']} lots ({dist_lots_str(RT['drop_S2']['lots'])}); and losing step 3 alone raises Pula, Rijeka, "
        f"and Zadar to {RT['drop_S3']['total_lots']} lots ({dist_lots_str(RT['drop_S3']['lots'])}). Losing pairs likewise produces "
        f"distinct wrong calls (steps 1 and 2: {RT['drop_S1_S2']['total_lots']} lots; steps 1 and 3: {RT['drop_S1_S3']['total_lots']} lots; "
        f"steps 2 and 3: {RT['drop_S2_S3']['total_lots']} lots).\n"
    )
    w(
        f"Why this answer and no other: `prompt.txt`, `loss_cover_procedure_LC-27.pdf`, `field_services_plan_2027.pdf`, and "
        f"`order_assessed_unauthorised_consumption.pdf` pin every scope, population, closure basis, assessed quantity, queue rule, "
        f"mid-month convention, normal burn clock, circuit wattage, conversion schedule, and lot-rounding rule. Every defensible "
        f"modeling variant in the 14 aligned/corner joint sweeps, all {fmt_int(fig['cartesian_combos'])} core Cartesian combinations "
        f"(12 x 12 x 12), all {fmt_int(fig['extended_cartesian_combos'])} extended Cartesian combinations including per-district logits "
        f"and two-wave panel GLMM (12 x 14 x 12), seeds 1 to 3, shuffled replay order, and the day-by-day lighting-up burn clock "
        f"reproduces the exact {fig['total_lots']}-lot allocation (0 flips). The thinnest golden distance to any 4.38 GWh boundary is "
        f"{fmt(fig['nearest_margin_gwh'])} GWh on {fig['nearest_margin_dist']} (minimum margin-to-spread ratio "
        f"{fmt(fig['nearest_ratio'])}x on {fig['nearest_ratio_dist']}; worst core Cartesian margin "
        f"{fmt(fig['worst_cartesian_margin_gwh'])} GWh on {fig['worst_cartesian_dist']}; worst extended Cartesian margin "
        f"{fmt(fig['worst_extended_cartesian_margin_gwh'])} GWh on {fig['worst_extended_cartesian_dist']}).\n"
    )

    # 5. Alternative Answers / Paths
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w(
        f"1. Step 1 parametric sign-up mixture (prompt exponential plus slow Weibull fitted by maximum likelihood on censored spell days) "
        f"or Kaplan-Meier with Weibull tail, 180-day/730-day tail windows, support floor 500, two-group or per-district strata, and "
        f"seasonal or flat daily kWh rates: Karlovac {var_range(VS1, 'Karlovac')}, Pula {var_range(VS1, 'Pula')}, "
        f"Rijeka {var_range(VS1, 'Rijeka')}, Sisak {var_range(VS1, 'Sisak')}, Varazdin {var_range(VS1, 'Varazdin')}, "
        f"and Zadar {var_range(VS1, 'Zadar')} GWh; every variant stays inside band and preserves the {fig['total_lots']}-lot call."
    )
    w(
        f"2. Step 2 empirical hit rates binned by risk-score decile and prior visit history (with model fallback below 200 visits per cell): "
        f"Karlovac {fmt(VS2['binned_deciles_hist']['Karlovac'])}, Pula {fmt(VS2['binned_deciles_hist']['Pula'])}, "
        f"Rijeka {fmt(VS2['binned_deciles_hist']['Rijeka'])}, Sisak {fmt(VS2['binned_deciles_hist']['Sisak'])}, "
        f"Varazdin {fmt(VS2['binned_deciles_hist']['Varazdin'])}, and Zadar {fmt(VS2['binned_deciles_hist']['Zadar'])} GWh; "
        f"inside every band and preserving the exact call."
    )
    VS2_EXT = fig["variants_s2_extended"]
    PD_B = VS2_EXT["per_district_logit"]
    GLMM_B = VS2_EXT["panel_glmm_re"]
    w(
        f"3. Step 2 alternative parametric links, stratified, and full-history longitudinal panel specifications (logit-transformed score, "
        f"quadratic score, probit link, district fixed effects, 2025 to 2026 fit window, calendar-year controls, or history-by-score "
        f"interaction: Karlovac {var_range(VS2, 'Karlovac')}, Pula {var_range(VS2, 'Pula')}, Rijeka {var_range(VS2, 'Rijeka')}, "
        f"Sisak {var_range(VS2, 'Sisak')}, Varazdin {var_range(VS2, 'Varazdin')}, Zadar {var_range(VS2, 'Zadar')} GWh; per-district "
        f"separate logistic regressions borrowing pooled history shifts for Sisak: Karlovac {fmt(PD_B['Karlovac'])}, Pula "
        f"{fmt(PD_B['Pula'])}, Rijeka {fmt(PD_B['Rijeka'])}, Sisak {fmt(PD_B['Sisak'])}, Varazdin {fmt(PD_B['Varazdin'])}, Zadar "
        f"{fmt(PD_B['Zadar'])} GWh; full-history two-wave random-intercept GLMM panel model: Karlovac {fmt(GLMM_B['Karlovac'])}, Pula "
        f"{fmt(GLMM_B['Pula'])}, Rijeka {fmt(GLMM_B['Rijeka'])}, Sisak {fmt(GLMM_B['Sisak'])}, Varazdin {fmt(GLMM_B['Varazdin'])}, "
        f"Zadar {fmt(GLMM_B['Zadar'])} GWh): all inside band and preserving the exact call."
    )
    w(
        f"4. Step 3 joint burn-hour MLE fitted district by district, with a free Weibull onset shape, or restricted to intervals "
        f"starting in 2023 to 2026 (log-likelihood gains of only +{fmt(LC['ll_diff_vs_golden']['free onset shape'], 1)} for free shape "
        f"and +{fmt(LC['ll_diff_vs_golden']['per district'], 1)} for six separate fits): "
        f"Karlovac {var_range(VS3, 'Karlovac')}, Pula {var_range(VS3, 'Pula')}, Rijeka {var_range(VS3, 'Rijeka')}, "
        f"Sisak {var_range(VS3, 'Sisak')}, Varazdin {var_range(VS3, 'Varazdin')}, and Zadar {var_range(VS3, 'Zadar')} GWh; "
        f"all inside band and preserving the exact call."
    )
    w(
        f"5. Step 3 Monte Carlo renewal replay on alternate RNG seeds (seeds 1 to 3 with NumPy `default_rng([22601, 4, di, 0])` family) "
        f"or shuffled lantern order, or re-fitting the joint likelihood on exact day-by-day lighting-up table burn hours instead of the "
        f"11.3 h/day normal clock: day-by-day MLE files Karlovac {fmt(D['Karlovac']['s3_sf16_day_by_day'])}, "
        f"Pula {fmt(D['Pula']['s3_sf16_day_by_day'])}, Rijeka {fmt(D['Rijeka']['s3_sf16_day_by_day'])}, "
        f"Sisak {fmt(D['Sisak']['s3_sf16_day_by_day'])}, Varazdin {fmt(D['Varazdin']['s3_sf16_day_by_day'])}, "
        f"and Zadar {fmt(D['Zadar']['s3_sf16_day_by_day'])} GWh; all inside band and preserving the exact call."
    )
    w(
        f"6. Combining any of the valid estimators across all {fmt_int(fig['cartesian_combos'])} core Cartesian combinations "
        f"({fmt_int(fig['cartesian_flips'])} lot flips, worst margin {fmt(fig['worst_cartesian_margin_gwh'])} GWh on "
        f"{fig['worst_cartesian_dist']}) and all {fmt_int(fig['extended_cartesian_combos'])} extended Cartesian combinations including "
        f"per-district logits and two-wave panel GLMM ({fmt_int(fig['extended_cartesian_flips'])} lot flips, worst margin "
        f"{fmt(fig['worst_extended_cartesian_margin_gwh'])} GWh on {fig['worst_extended_cartesian_dist']}).\n"
    )
    w("Tempting wrong approaches:")
    w(
        f"1. Carrying 2026 recorded levels flat on each line (2026 ended no-contract kWh at {fmt(D['Sisak']['s1_hurried'])} to "
        f"{fmt(D['Zadar']['s1_hurried'])} GWh, each district's raw ledger hit rate across the whole watch list at "
        f"{fmt(D['Varazdin']['s2_hurried'])} to {fmt(D['Zadar']['s2_hurried'])} GWh, and 2026 day-burn finds at half their visit "
        f"interval at {fmt(D['Sisak']['s3_hurried'])} to {fmt(D['Zadar']['s3_hurried'])} GWh): files "
        f"{RT['reflex']['total_lots']} lots ({dist_lots_str(RT['reflex']['lots'])}), wrong in every district. Ruled out by the "
        f"2027 Field Services Plan (zero disconnection rounds in 2027 where rounds ended {fmt(D['Zadar']['s1_share_round_pct'], 1)}% "
        f"to {fmt(D['Varazdin']['s1_share_round_pct'], 1)}% of spells, and 48,000 top-score 2027 inspections), by the 2026 return-visit "
        f"data check ({fmt(FAL['b_return_hit_obs'], 4)} hit rate on cleared supplies against {fmt(FAL['b_return_hit_district_rate'], 4)} "
        f"district rates), and by the fault-visit interval contrast ({FAL['c_fault_contrast_obs']:+.4f} positive contrast contradicted "
        f"by visit-blind assumptions)."
    )
    w(
        f"2. Standard unadjusted modeling pipeline (any-exit duration fit on no-contract spells filing {fmt(D['Karlovac']['s1_rigorous'])} "
        f"to {fmt(D['Zadar']['s1_rigorous'])} GWh, quadratic score-and-district logit on the ledger without visit history replayed "
        f"through the 2027 queue filing {fmt(D['Varazdin']['s2_rigorous'])} to {fmt(D['Zadar']['s2_rigorous'])} GWh, and current-status "
        f"photocell failure on all visits with calendar-day lamp life filing {fmt(D['Sisak']['s3_rigorous'])} to "
        f"{fmt(D['Zadar']['s3_rigorous'])} GWh): files {RT['rigorous']['total_lots']} lots ({dist_lots_str(RT['rigorous']['lots'])}), "
        f"wrong in every district. Ruled out by all three historical record data checks and standard practice: 2026 open-stock sign-ups "
        f"({fmt(FAL['a_signups_2026_rigorous'], 1)} implied against {fmt_int(FAL['a_signups_2026_obs'])} observed), 2026 return-visit hit "
        f"rate ({fmt(FAL['b_return_hit_rigorous'], 4)} implied against {fmt(FAL['b_return_hit_obs'], 4)} observed), and fault-visit "
        f"cell-failed interval contrast ({FAL['c_fault_contrast_rigorous']:+.4f} implied against {FAL['c_fault_contrast_obs']:+.4f} observed)."
    )

    return "\n".join(out) + "\n"


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_blocks(fig)
    assert "\u2014" not in text, "Em dash found in submission.md!"
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("Wrote", SUB_PATH, f"({len(text):,} bytes)")


if __name__ == "__main__":
    main()
