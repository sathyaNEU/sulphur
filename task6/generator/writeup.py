#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 10): Emit task6/submission.md strictly from
task6/generator/figures.json in the 2026-12-07 v6 answer-block format:
  ## Tags
  ## Final Recommendation          (call + single-step Result figures only)
  [## How is each model stumped?]  (preserved once triage-runs writes it after platform runs)
  ## Supplementary Questions       (grouped under CSV and XLSX deliverables; 4 asks)
  ## Step-by-Step                  (Independent step 1..3 ending on Result: + Combine)
  ## Alternative Answers / Paths   (6 Valid routes + 2 Tempting wrong approaches)

Every figure, ablation, rival, seed, cutoff, tail-closure rule, and band is emitted from
figures.json and verified by figures_check.py. Zero em dashes, zero markdown tables, zero
cross-step references inside Independent step 1..3.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
ZONES = ["CAL-01", "ANC-02", "QUE-03", "CHA-04", "MEL-05", "CIS-06", "AYS-07"]
LETTERS = "abcdefg"


def fmt(x, dp=2):
    return f"{float(x):,.{dp}f}"


def fmt_int(x):
    return f"{int(round(float(x))):,}"


def band_str(fig, step_key, g):
    lo, hi = fig["bands"][step_key][g]
    return f"{fmt(lo, 2)} to {fmt(hi, 2)}"


def var_range(vmap, g):
    vals = [float(v[g]) for v in vmap.values()]
    return f"{fmt(min(vals), 2)} to {fmt(max(vals), 2)}"


def existing_stump_block():
    if not os.path.exists(SUB_PATH):
        return ""
    text = open(SUB_PATH, encoding="utf-8").read()
    m = re.search(r"^## How is each model stumped\?.*?(?=^## )", text, re.S | re.M)
    return m.group(0) if m and "Response 1" in m.group(0) else ""


def build_blocks(fig):
    Z = fig["zones"]
    C = fig["cleaning"]
    S1M = fig["s1_model"]
    S2M = fig["s2_model"]
    S3M = fig["s3_model"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    VS1 = fig["variants_s1"]
    VS2 = fig["variants_s2"]
    VS3 = fig["variants_s3"]
    PAJ = fig["s3_pure_aj_pct"]
    TSV = fig["s3_tail_surv_pct"]
    SLN = fig["s3_lognormal_pct"]

    st_by_key = {row["streak"]: row for row in S2M["streak_summary"]}
    st0 = st_by_key["0"]
    st6 = st_by_key["6+"]
    s_by_id = {row["station_id"]: row for row in S1M["sentinel_summary"]}

    out = []
    w = out.append

    # 0. Tags
    w("## Tags\n")
    w("Domain: General Statistics & Data Science (robustness analysis, distribution shift, adaptive sampling, and competing-risks survival).")
    w("Analytical objective: Descriptive & Distribution Analysis.")
    w("Task type: Multi-stream statistical distribution assessment and 2027 statutory biosecurity reserve allocation under CAA-BIO-2027.\n")

    # 1. Final Recommendation (call sentence first, then single-step deciding Result figures only)
    w("## Final Recommendation\n")
    w(
        f"Appropriate USD {fmt(fig['total_alloc_m'], 1)} million in 2027 statutory biosecurity reserve funding across "
        "Consorcio Acuicola Austral S.A.'s seven Chilean fjord production zones under CAA-BIO-2027, placing CAL-01 "
        "and CIS-06 in Standard Tier, ANC-02, QUE-03, and MEL-05 in Enhanced Tier, and CHA-04 and AYS-07 in "
        "Intensive Tier, rejecting both the unadjusted standard allocation that mis-tiers four zones and the "
        "day-aggregated alternative that mis-tiers three zones. "
        f"Expected 2027 subclinical qPCR-positive pathogen prevalence is {fmt(Z['CAL-01']['s1_golden'])} per cent "
        f"on CAL-01, {fmt(Z['QUE-03']['s1_golden'])} per cent on QUE-03, and {fmt(Z['CHA-04']['s1_golden'])} per "
        f"cent on CHA-04. "
        f"Expected 2027 visual bio-audit rejection rates under the approved stock-strain mix are "
        f"{fmt(Z['ANC-02']['s2_golden'])} per 1,000 batches on ANC-02, {fmt(Z['MEL-05']['s2_golden'])} on MEL-05, "
        f"and {fmt(Z['AYS-07']['s2_golden'])} on AYS-07. "
        f"Projected 2027 post-closure acute-stress mortality probabilities per alert episode are "
        f"{fmt(Z['QUE-03']['s3_golden'])} per cent on QUE-03, {fmt(Z['CAL-01']['s3_golden'])} per cent on CAL-01, "
        f"and {fmt(Z['MEL-05']['s3_golden'])} per cent on MEL-05.\n"
    )

    # 2. How is each model stumped? (preserved once written by triage-runs)
    keep = existing_stump_block()
    if keep:
        w(keep.rstrip() + "\n")

    # 3. Supplementary Questions (grouped by deliverable; independent step asks + verification)
    w("## Supplementary Questions\n")

    w("### caa_2027_reserve_allocation.csv\n")
    tot_csv_line = "; ".join(
        f"{g} USD {fmt(Z[g]['total_burden_usd'])} ({Z[g]['reserve_tier']}, USD {fmt(Z[g]['reserve_alloc_usd_m'], 1)}M)"
        for g in ZONES
    )
    w(
        "One summary CSV carrying one row per commercial fjord zone plus the consortium total row with all three "
        f"component projections, statutory per-cage burdens, tiers, and allocations ({tot_csv_line}; consortium "
        f"total USD {fmt(fig['total_alloc_m'], 1)}M).\n"
    )

    w("1. Expected 2027 subclinical qPCR-positive pathogen prevalence (%) under the approved 2027 hydrographic mooring mix by zone:")
    for k, g in enumerate(ZONES):
        w(f"   {LETTERS[k]}. {g}: {fmt(Z[g]['s1_golden'])}% (band {band_str(fig, 'step1', g)}%)")
    w("")

    w("2. Expected 2027 visual bio-audit rejection rate per 1,000 harvest batches under the approved 2027 stock-strain mix by zone:")
    for k, g in enumerate(ZONES):
        w(f"   {LETTERS[k]}. {g}: {fmt(Z[g]['s2_golden'])} per 1,000 batches (band {band_str(fig, 'step2', g)})")
    w("")

    w("### caa_2027_biosecurity_reserve_model.xlsx\n")
    w(
        "One formula-driven Excel workbook housing the executive allocation table, all three component build "
        "schedules, the post-closure acute-stress mortality schedule below, 2026 verification checks, and the "
        f"zone tier sensitivity across all {fmt_int(fig['cartesian_combos'])} valid modeling combinations "
        f"({fmt_int(fig['cartesian_flips'])} tier flips; worst Cartesian margin USD "
        f"{fmt(fig['worst_cartesian_margin'])} on {fig['worst_cartesian_zone']}).\n"
    )

    w("3. Projected 2027 post-closure acute-stress mortality probability (%) per alert episode after the 31 December 2026 wellboat diversion expiry by zone:")
    for k, g in enumerate(ZONES):
        w(f"   {LETTERS[k]}. {g}: {fmt(Z[g]['s3_golden'])}% (band {band_str(fig, 'step3', g)}%)")
    w("")

    w("4. Held-out 2026 native-unit verification checks scored strictly on observable records:")
    w(
        f"   a. Pathogen prevalence check: leave-one-sentinel-station-out RMSE across the full 2024 to 2026 sentinel "
        f"archive is {fmt(FAL['f1_loso_gold_pct'])}% (versus {fmt(FAL['f1_loso_rigor_pct'])}% for calibrated "
        f"discriminative scoring), and 2026 commercial unlabeled E[z_1 | zone, regime] cell RMSE (with commercial "
        f"cell prevalences estimated on 2024 to 2025 screenings using full-archive sentinel reference parameters) "
        f"is {fmt(FAL['f1_z2026_gold'], 4)} (versus {fmt(FAL['f1_z2026_rigor'], 4)} discriminative and "
        f"{fmt(FAL['f1_z2026_ofs'], 4)} unconditional label-shift EM)."
    )
    w(
        f"   b. Visual bio-audit check (2024 to 2025 fit scored on 2026): clean-streak propensity and rejection RMSE "
        f"is {fmt(FAL['f2_streak_gold'], 4)} (versus {fmt(FAL['f2_streak_rigor'], 4)} strain GLM and "
        f"{fmt(FAL['f2_streak_hmm'], 4)} joint `(N_insp,d, R_d)` day-level Binomial HMM), with 2026 same-day "
        f"inspection probability jumping {fmt(FAL['f2_jump_ratio'])}x from {fmt(FAL['f2_pre_reject_pi'], 4)} "
        f"before a day's first rejection to {fmt(FAL['f2_post_reject_pi'], 4)} on the next six batches."
    )
    w(
        f"   c. Acute-stress mortality check (2024 to 2025 fit scored on 2026): duration-quartile conditional "
        f"mortality RMSE is {fmt(FAL['f3_q2026_gold_pct'])}% (versus {fmt(FAL['f3_q2026_rigor_pct'])}% for "
        f"complete-case diversion deletion and {fmt(FAL['f3_q2026_ofs_pct'])}% for a two-bin median split), "
        f"yielding a composite normalized error ratio of {fmt(FAL['composite_gold'])} versus "
        f"{fmt(FAL['composite_frontier'])} for the frontier combined trap and {fmt(FAL['composite_rigor'])} "
        "for the rigorous standard route.\n"
    )

    # 4. Step-by-Step (strictly independent: zero cross-step labels or R-numbers inside Independent step 1..3)
    w("## Step-by-Step\n")

    # Independent step 1
    w("### Independent step 1: 2027 expected subclinical qPCR-positive pathogen prevalence (%) by zone\n")
    w(
        f"1. Read `sentinel_pcr_reference_2024_2026.csv`, `cage_bioscreening_2024_2026.csv`, "
        f"`zone_code_crosswalk.csv`, and `deployment_plan_2027.xlsx` per CAA-BIO-2027 Section 1.2: loaded "
        f"{fmt_int(C['sentinel_rows'])} destructive sentinel qPCR specimens across {fmt_int(fig['n_sentinels'])} "
        f"Valdivia reference stations (SENT-NOR {fmt(s_by_id['SENT-NOR']['pcr_positive_pct'])}%, SENT-CEN "
        f"{fmt(s_by_id['SENT-CEN']['pcr_positive_pct'])}%, SENT-SUR {fmt(s_by_id['SENT-SUR']['pcr_positive_pct'])}%; "
        f"pooled sentinel prior {fmt(S1M['pooled_prior_pct'])}%), dropped {fmt_int(C['bioscreen_dups_dropped'])} "
        f"exact duplicate commercial screenings, remapped {fmt_int(C['bioscreen_legacy_remapped'])} Q1 2024 legacy "
        f"zone codes to retain {fmt_int(C['bioscreen_clean_rows'])} clean commercial screenings, and filtered the "
        f"2027 mooring mix to `APPROVED_2027` (excluding {fmt_int(C['draft_plan_rows_excluded'])} `DRAFT_2026` rows)."
    )
    w(
        f"2. Evaluated a standard calibrated discriminative logistic classifier `P_ref(D | Z, C)` fitted on the "
        f"sentinel stations (5-fold sentinel CV with random seed {fmt_int(fig['sentinel_cv_seed'])}: AUC "
        f"{fmt(S1M['cv_auc'], 3)}, ECE {fmt(S1M['cv_ece'], 4)}, invariant across alternate seeds). "
        f"Applying `P_ref(D | Z, C)` directly to commercial zones shrinks every zone toward the pooled sentinel "
        f"prior ({fmt(S1M['pooled_prior_pct'])}%), inflating CAL-01 to {fmt(Z['CAL-01']['s1_rigorous'])}% and "
        f"compressing CHA-04 to {fmt(Z['CHA-04']['s1_rigorous'])}% (raw optical thresholding at the sentinel "
        f"{fmt(fig['z1_ref_quantile_pct'])}th percentile `z_1 > {fmt(fig['z1_ref_thresh'], 4)}` weighted by "
        f"`APPROVED_2027` hydrographic shares files CAL-01 at {fmt(Z['CAL-01']['s1_direct'])}%). Both "
        f"leave-one-sentinel-station-out validation (RMSE {fmt(FAL['f1_loso_rigor_pct'])}% versus "
        f"{fmt(FAL['f1_loso_gold_pct'])}%) and 2026 commercial unlabeled `E[z_1 | zone, regime]` verification "
        f"(RMSE {fmt(FAL['f1_z2026_rigor'], 4)} versus {fmt(FAL['f1_z2026_gold'], 4)}) refute covariate-shift "
        "discriminative transfer and confirm conditional label-shift invariance `P(Z | D, C)`."
    )
    w(
        f"3. Within each hydrographic regime (`ESTUARINE_LOW_SAL`, `MIXED_SHELF`, `OCEANIC_HIGH_SAL`), fitted "
        f"sentinel base posteriors and solved the Saerens-Latinne-Decaestecker prior-shift EM fixed point per "
        f"`(zone, regime)` cell (avoiding unconditional SLD-EM ignoring hydrography, which conflates salinity shifts "
        f"with infection and files CAL-01 at {fmt(Z['CAL-01']['s1_ofs'])}% and CHA-04 at "
        f"{fmt(Z['CHA-04']['s1_ofs'])}% with 2026 cell RMSE {fmt(FAL['f1_z2026_ofs'], 4)}, and avoiding "
        f"sensitivity-only gross-up, which inflates CAL-01 to {fmt(Z['CAL-01']['s1_over'])}%), then weighted each "
        "zone's three regime prevalences by its `APPROVED_2027` hydrographic mooring mix per CAA-BIO-2027 Section 2.1."
    )
    s1_res = "; ".join(f"{g} {fmt(Z[g]['s1_golden'])}% (band {band_str(fig, 'step1', g)}%)" for g in ZONES)
    w(f"4. Result: expected 2027 subclinical qPCR-positive pathogen prevalence, {s1_res}.\n")

    # Independent step 2
    w("### Independent step 2: 2027 expected visual bio-audit rejection rate per 1,000 harvest batches by zone\n")
    w(
        f"1. Read `harvest_batch_roster_2024_2026.csv`, `visual_bioaudit_log_2024_2026.csv`, "
        f"`zone_code_crosswalk.csv`, and `deployment_plan_2027.xlsx` per CAA-BIO-2027 Section 1.2: removed "
        f"{fmt_int(C['roster_dups_dropped'])} duplicate roster rows and remapped "
        f"{fmt_int(C['roster_legacy_remapped'])} Q1 2024 legacy zone codes to retain "
        f"{fmt_int(C['roster_clean_rows'])} sequential batches ({fmt_int(S2M['n_days'])} days, "
        f"{fmt_int(S2M['lots_per_day'])} batches per day per zone), removed {fmt_int(C['audit_dups_dropped'])} "
        f"duplicate bio-audit rows to retain {fmt_int(C['audit_clean_rows'])} inspections (joining on `batch_id` "
        f"to production-date sequence rather than `audit_date`, where {fmt(C['audit_next_day_pct'])}% are logged "
        "the following day), and loaded `APPROVED_2027` stock-strain shares."
    )
    w(
        f"2. Ordered all batches by `lot_seq` within each zone and reconstructed pre-lot consecutive clean "
        f"inspections (`streak_clean`, initialized at {fmt_int(S2M['k_clear'])} and capped at "
        f"{fmt_int(S2M['k_clear'])}). Empirical inspection probability jumps from {fmt(st6['pi_hat'], 4)} at "
        f"`streak_clean >= 6` (inspected reject rate {fmt(st6['reject_rate_insp_per_1k'])} per 1,000) to "
        f"{fmt(st0['pi_hat'], 4)} immediately after a rejected batch (inspected reject rate "
        f"{fmt(st0['reject_rate_insp_per_1k'])} per 1,000). A strain-stratified GLM on inspected batches ignores "
        f"adaptive intensification and inflates ANC-02 to {fmt(Z['ANC-02']['s2_rigorous'])} per 1,000 (raw "
        f"{fmt(Z['ANC-02']['s2_direct'])}) and AYS-07 to {fmt(Z['AYS-07']['s2_rigorous'])}. Conversely, collapsing "
        "the sequence to production-day grain in a joint `(N_insp,d, R_d)` two-state Binomial HMM (jointly "
        "modeling daily inspection count `N_insp,d` and rejections `R_d` under daily exchangeability) or a "
        "day-weighted ratio `E[R_d / N_insp,d]` conditions on endogenous post-reject inspection counts and "
        f"attenuates every zone, collapsing ANC-02 to {fmt(Z['ANC-02']['s2_day_hmm'])} (nonparametric "
        f"{fmt(Z['ANC-02']['s2_day_nonparam'])}), MEL-05 to {fmt(Z['MEL-05']['s2_day_hmm'])}, and AYS-07 to "
        f"{fmt(Z['AYS-07']['s2_day_hmm'])}. Held-out 2026 verification refutes both shortcuts: clean-streak RMSE "
        f"is {fmt(FAL['f2_streak_gold'], 4)} versus {fmt(FAL['f2_streak_rigor'], 4)} (strain GLM) and "
        f"{fmt(FAL['f2_streak_hmm'], 4)} (joint day-level HMM), and same-day inspection probability on calm-start "
        f"reject days jumps {fmt(FAL['f2_jump_ratio'])}x from {fmt(FAL['f2_pre_reject_pi'], 4)} before the first "
        f"rejection to {fmt(FAL['f2_post_reject_pi'], 4)} across the next six batches."
    )
    w(
        f"3. Estimated sequential missing-at-random inspection propensities `pi_hat(zone, streak_clean)` over the "
        f"full six-clean clearing depth and computed Hajek inverse-probability-weighted rejection rates per "
        f"`(zone, stock_strain)` stratum (avoiding one-step previous-reject weighting, which leaves ANC-02 at "
        f"{fmt(Z['ANC-02']['s2_ofs'])} and AYS-07 at {fmt(Z['AYS-07']['s2_ofs'])}, and avoiding forward-gap "
        f"weighting, which conditions on future outcomes and collapses ANC-02 to {fmt(Z['ANC-02']['s2_over'])}), "
        "then weighted `ATLANTIC_STD` and `COHO_HIGH_SENS` rates onto each zone's `APPROVED_2027` strain mix per "
        "CAA-BIO-2027 Section 2.2."
    )
    s2_res = "; ".join(f"{g} {fmt(Z[g]['s2_golden'])} (band {band_str(fig, 'step2', g)})" for g in ZONES)
    w(f"4. Result: expected 2027 visual bio-audit rejection rate per 1,000 batches, {s2_res}.\n")

    # Independent step 3
    w("### Independent step 3: 2027 expected post-closure acute-stress mortality probability (%) per alert episode by zone\n")
    w(
        f"1. Read `stress_episode_ledger_2024_2026.csv` and `zone_code_crosswalk.csv` per CAA-BIO-2027 Section 1.2 "
        f"and Section 2.3: remapped {fmt_int(C['ledger_legacy_remapped'])} Q1 2024 legacy zone codes across the "
        f"ledger ({fmt_int(C['ledger_terminal_legacy_remapped'])} among retained terminal exits) and excluded "
        f"{fmt_int(C['ledger_holds_excluded'])} interim `MONITORING_HOLD` status updates to retain "
        f"{fmt_int(C['ledger_terminal_rows'])} unique terminal stress episodes ({fmt_int(S3M['n_episodes_per_zone'])} "
        "per zone) resolving as `RECOVERED`, `MORTALITY_LOSS`, or `EMERGENCY_WELLBOAT_DIVERSION`."
    )
    w(
        f"2. Audited baseline balance between wellboat-diverted and non-diverted episodes across biomass, water "
        f"depth, and resolution year: all {fmt_int(fig['n_balance_tests'])} zone-level KS and chi-square tests are "
        f"non-significant (minimum p-value {fmt(fig['min_balance_p'], 3)}), confirming conditional independence of "
        "diversion from baseline covariates. However, deleting diverted episodes (`MORTALITY_LOSS` divided by "
        "`RECOVERED + MORTALITY_LOSS`) assumes proportional hazards across spell duration and severely misstates "
        "post-closure mortality in opposite directions across zones: Late-Loss QUE-03 (fitted Weibull shapes "
        f"k_REC {fmt(S3M['zone_detail']['QUE-03']['weibull_k_rec'])}, k_LOSS "
        f"{fmt(S3M['zone_detail']['QUE-03']['weibull_k_loss'])}) collapses to {fmt(Z['QUE-03']['s3_rigorous'])}% "
        f"(raw `LOSS / all` {fmt(Z['QUE-03']['s3_direct'])}%), whereas Early-Loss MEL-05 (k_REC "
        f"{fmt(S3M['zone_detail']['MEL-05']['weibull_k_rec'])}, k_LOSS "
        f"{fmt(S3M['zone_detail']['MEL-05']['weibull_k_loss'])}) inflates to {fmt(Z['MEL-05']['s3_rigorous'])}%. "
        f"Held-out 2026 duration-quartile conditional mortality verification refutes deletion at RMSE "
        f"{fmt(FAL['f3_q2026_rigor_pct'])}% versus {fmt(FAL['f3_q2026_gold_pct'])}% for non-proportional "
        "cause-specific hazards."
    )
    w(
        f"3. Treated expired `EMERGENCY_WELLBOAT_DIVERSION` spells as independent right-censoring at observed "
        f"diversion duration `t_W` and computed exact 0.1-day event-time Aalen-Johansen cause-specific hazards "
        f"`h_REC(t)` and `h_LOSS(t)` per zone, integrating post-closure mortality `sum S_noW(t^-) h_LOSS(t)` with "
        f"`h_W = 0` per CAA-BIO-2027 Section 2.3. On the three zones whose longest episode ends in diversion "
        f"(leaving residual survival `S_noW(t_max)` of {fmt(TSV['ANC-02'])}% on ANC-02, {fmt(TSV['QUE-03'])}% on "
        f"QUE-03, and {fmt(TSV['CIS-06'])}% on CIS-06), residual tail survival is closed using the empirical "
        f"`MORTALITY_LOSS` share over the last {fmt_int(fig['s3_tail_window_k'])} non-diverted event times "
        f"(leaving `S_noW(t_max)` unclosed gives ANC-02 {fmt(PAJ['ANC-02'])}%, QUE-03 {fmt(PAJ['QUE-03'])}%, and "
        f"CIS-06 {fmt(PAJ['CIS-06'])}%, all inside band). This avoids a coarse two-bin median-duration split "
        f"(QUE-03 {fmt(Z['QUE-03']['s3_ofs'])}%, MEL-05 {fmt(Z['MEL-05']['s3_ofs'])}%) and avoids the Manski upper "
        f"bound (MEL-05 {fmt(Z['MEL-05']['s3_over'])}%)."
    )
    s3_res = "; ".join(f"{g} {fmt(Z[g]['s3_golden'])}% (band {band_str(fig, 'step3', g)}%)" for g in ZONES)
    w(f"4. Result: expected 2027 post-closure acute-stress mortality probability per alert episode, {s3_res}.\n")

    # Combine (ungraded)
    w("### Combine\n")
    tot_line = "; ".join(
        f"{g} USD {fmt(Z[g]['total_burden_usd'])} ({Z[g]['reserve_tier']}, USD {fmt(Z[g]['reserve_alloc_usd_m'], 1)}M)"
        for g in ZONES
    )
    w(
        f"Per CAA-BIO-2027 Section 1.3, each zone's projected 2027 reserve burden per stocked cage sums the three "
        f"independent components using the statutory indemnity weights (`{fmt(fig['cost_s1_per_pct'], 1)} * S1_% + "
        f"{fmt(fig['cost_s2_per_1k'], 1)} * S2_/1k + {fmt(fig['cost_s3_per_pct'], 1)} * S3_%`) and assigns tiers "
        f"unrounded against USD {fmt(fig['tier_low_usd'])} and USD {fmt(fig['tier_high_usd'])}: {tot_line}. "
        f"Summing the seven zone allocations ({fmt_int(fig['n_standard_zones'])} Standard at USD "
        f"{fmt(fig['alloc_standard_m'], 1)}M, {fmt_int(fig['n_enhanced_zones'])} Enhanced at USD "
        f"{fmt(fig['alloc_enhanced_m'], 1)}M, {fmt_int(fig['n_intensive_zones'])} Intensive at USD "
        f"{fmt(fig['alloc_intensive_m'], 1)}M) yields total consortium 2027 statutory biosecurity reserve funding "
        f"of USD {fmt(fig['total_alloc_m'], 1)} million."
    )
    w(
        f"The three steps rest on disjoint operational archives and are strictly independent. Dropping step 1 onto "
        f"calibrated `P_ref(D | Z, C)` alone flips CAL-01 up to USD {fmt(RT['drop_S1']['totals']['CAL-01'])} "
        f"(Enhanced) and CHA-04 down to USD {fmt(RT['drop_S1']['totals']['CHA-04'])} (Enhanced, total USD "
        f"{fmt(RT['drop_S1']['total_alloc_m'], 1)}M). Dropping step 2 onto a strain GLM alone flips ANC-02 up to "
        f"USD {fmt(RT['drop_S2']['totals']['ANC-02'])} (Intensive, total USD "
        f"{fmt(RT['drop_S2']['total_alloc_m'], 1)}M), while aggregating step 2 into a joint `(N_insp,d, R_d)` "
        f"day-level Binomial HMM alone flips CHA-04 down to USD {fmt(RT['frontier_s2_hmm_only']['totals']['CHA-04'])} "
        f"(Enhanced, total USD {fmt(RT['frontier_s2_hmm_only']['total_alloc_m'], 1)}M). Dropping step 3 onto "
        f"complete-case diversion deletion alone flips QUE-03 down to USD {fmt(RT['drop_S3']['totals']['QUE-03'])} "
        f"(Standard) and MEL-05 up to USD {fmt(RT['drop_S3']['totals']['MEL-05'])} (Intensive, total USD "
        f"{fmt(RT['drop_S3']['total_alloc_m'], 1)}M). Losing any pair of steps produces a distinct wrong tier "
        f"allocation (step 1 and step 2 USD {fmt(RT['drop_S1_S2']['total_alloc_m'], 1)}M; step 1 and step 3 USD "
        f"{fmt(RT['drop_S1_S3']['total_alloc_m'], 1)}M; step 2 and step 3 USD "
        f"{fmt(RT['drop_S2_S3']['total_alloc_m'], 1)}M)."
    )
    w(
        f"Why this answer and no other: CAA-BIO-2027 pins the seven-zone commercial scope, the indemnity weights "
        f"(USD {fmt_int(fig['unit_s1_usd'])}, USD {fmt_int(fig['unit_s2_usd'])}, USD {fmt_int(fig['unit_s3_usd'])} "
        f"times {fmt(fig['alert_exposure_per_cage'])}), the unrounded USD {fmt(fig['tier_low_usd'])} and USD "
        f"{fmt(fig['tier_high_usd'])} tier thresholds, the 31 December 2026 expiry of emergency wellboat diversions, "
        f"and the `APPROVED_2027` schedules. All {fmt_int(fig['named_variants_count'])} named variants and all "
        f"{fmt_int(fig['cartesian_combos'])} Cartesian combinations across the {fmt_int(fig['n_variants_per_step'])} "
        f"valid estimators per step preserve the exact seven-zone tier vector and USD {fmt(fig['total_alloc_m'], 1)}M "
        f"total ({fmt_int(fig['cartesian_flips'])} flips). The thinnest absolute golden margin is "
        f"{fig['thinnest_abs_margin_zone']} at USD {fmt(fig['thinnest_abs_margin_usd'])} (followed by ANC-02 at "
        f"USD {fmt(Z['ANC-02']['margin_usd'])}, CAL-01 at USD {fmt(Z['CAL-01']['margin_usd'])}, QUE-03 at USD "
        f"{fmt(Z['QUE-03']['margin_usd'])}, and MEL-05 at USD {fmt(Z['MEL-05']['margin_usd'])}); the thinnest "
        f"margin-to-spread ratio is {fig['nearest_margin_zone']} at {fmt(fig['nearest_margin_spread_ratio'])}x "
        f"its 48-variant family half-spread, and the worst Cartesian margin across all "
        f"{fmt_int(fig['cartesian_combos'])} crosses is USD {fmt(fig['worst_cartesian_margin'])} on "
        f"{fig['worst_cartesian_zone']} ({fig['worst_cartesian_combo']}).\n"
    )

    # 5. Alternative Answers / Paths
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w(
        f"1. Step 1 conditional label-shift quantification via quadratic or ridge-regularized SLD-EM, recent-window "
        f"(2025 to 2026) SLD-EM, soft Black-Box Shift Estimation (BBSE), hard BBSE at probability cutoff "
        f"`p >= {fmt(fig['hard_bbse_thresh'])}`, or 4-bin / 8-bin / 12-bin overdetermined GLS BBSE within each "
        f"hydrographic regime: CAL-01 {var_range(VS1, 'CAL-01')}%, QUE-03 {var_range(VS1, 'QUE-03')}%, CHA-04 "
        f"{var_range(VS1, 'CHA-04')}%; all inside band and preserving the exact USD {fmt(fig['total_alloc_m'], 1)}M "
        "seven-zone tier allocation."
    )
    w(
        f"2. Step 1 generative conditional mixture estimation per `(zone, regime)` using 3D Multivariate-Gaussian "
        f"Mixture MLE, nonparametric Fisher-score KDE Mixture MLE, or conditional moment-matching: CAL-01 "
        f"{fmt(VS1['v7_cond_mvn_mle']['CAL-01'])}% (MVN) and {fmt(VS1['v8_cond_kde_mle']['CAL-01'])}% (KDE), "
        f"QUE-03 {fmt(VS1['v7_cond_mvn_mle']['QUE-03'])}% and {fmt(VS1['v8_cond_kde_mle']['QUE-03'])}%, CHA-04 "
        f"{fmt(VS1['v7_cond_mvn_mle']['CHA-04'])}% and {fmt(VS1['v8_cond_kde_mle']['CHA-04'])}%; all inside band "
        "and preserving the exact call."
    )
    w(
        f"3. Step 2 sequential-MAR adjustment via Horvitz-Thompson IPW, globally pooled propensity IPW, extended "
        f"streak-7 or streak-8 IPW, 2025 to 2026 recent-window IPW, direct sequential post-stratification, "
        f"strain-cell IPW, year-stratified IPW, logistic propensity-score IPW, or doubly-robust AIPW: ANC-02 "
        f"{var_range(VS2, 'ANC-02')}, MEL-05 {var_range(VS2, 'MEL-05')}, AYS-07 {var_range(VS2, 'AYS-07')} per "
        "1,000 batches; all inside band and preserving the exact call."
    )
    w(
        f"4. Step 2 batch-sequence ignorable-MAR two-state Hidden Markov Model MLE stepping transition powers "
        f"across uninspected `lot_seq` gaps: ANC-02 {fmt(VS2['v9_mar_hmm_lot']['ANC-02'])}, MEL-05 "
        f"{fmt(VS2['v9_mar_hmm_lot']['MEL-05'])}, AYS-07 {fmt(VS2['v9_mar_hmm_lot']['AYS-07'])} per 1,000 batches; "
        "inside every Step 2 band and preserving the exact call."
    )
    s3_q_lo = min(min(float(v["QUE-03"]) for v in VS3.values()), float(SLN["QUE-03"]), float(PAJ["QUE-03"]))
    s3_q_hi = max(max(float(v["QUE-03"]) for v in VS3.values()), float(SLN["QUE-03"]), float(PAJ["QUE-03"]))
    s3_c_lo = min(min(float(v["CAL-01"]) for v in VS3.values()), float(SLN["CAL-01"]), float(PAJ["CAL-01"]))
    s3_c_hi = max(max(float(v["CAL-01"]) for v in VS3.values()), float(SLN["CAL-01"]), float(PAJ["CAL-01"]))
    s3_m_lo = min(min(float(v["MEL-05"]) for v in VS3.values()), float(SLN["MEL-05"]), float(PAJ["MEL-05"]))
    s3_m_hi = max(max(float(v["MEL-05"]) for v in VS3.values()), float(SLN["MEL-05"]), float(PAJ["MEL-05"]))
    w(
        f"5. Step 3 non-proportional cause-specific survival estimation via pure unclosed 0.1-day Aalen-Johansen, "
        f"daily product-limit, daily exponential hazard, 3-day / 5-day / 7-day piecewise-constant hazards, 12-bin "
        f"quantile piecewise-exponential, recent 2025 to 2026 Aalen-Johansen, per-zone parametric Weibull, "
        f"Log-logistic, or Log-normal MLE (Log-normal QUE-03 {fmt(SLN['QUE-03'])}%, CAL-01 {fmt(SLN['CAL-01'])}%, "
        f"MEL-05 {fmt(SLN['MEL-05'])}%), covariate-adjusted Weibull AFT MLE, or smooth log-time spline Poisson "
        f"hazard GLM: QUE-03 {fmt(s3_q_lo)} to {fmt(s3_q_hi)}%, CAL-01 {fmt(s3_c_lo)} to {fmt(s3_c_hi)}%, MEL-05 "
        f"{fmt(s3_m_lo)} to {fmt(s3_m_hi)}%; all inside band and preserving the exact call."
    )
    w(
        f"6. Combining any of the {fmt_int(fig['n_variants_per_step'])} core valid estimators per step across all "
        f"{fmt_int(fig['cartesian_combos'])} Cartesian combinations: {fmt_int(fig['cartesian_flips'])} tier flips "
        f"with worst Cartesian margin USD {fmt(fig['worst_cartesian_margin'])} on {fig['worst_cartesian_zone']}.\n"
    )

    w("Tempting wrong approaches:")
    w(
        f"1. Rigorous standard pipeline without distribution-shift deconvolution (calibrated sentinel discriminative "
        f"`P_ref(D | Z, C)` on commercial zones, strain-stratified GLM on inspected bio-audits, and complete-case "
        f"deletion of discontinued wellboat diversions after verifying baseline covariate balance `min p = "
        f"{fmt(fig['min_balance_p'], 3)}`): files CAL-01 at USD {fmt(RT['rigorous']['totals']['CAL-01'])} (Enhanced), "
        f"ANC-02 at USD {fmt(RT['rigorous']['totals']['ANC-02'])} (Intensive), MEL-05 at USD "
        f"{fmt(RT['rigorous']['totals']['MEL-05'])} (Intensive), and QUE-03 at USD "
        f"{fmt(RT['rigorous']['totals']['QUE-03'])} (Standard), mis-tiering four of seven zones at USD "
        f"{fmt(fig['rigorous_alloc_m'], 1)}M instead of USD {fmt(fig['total_alloc_m'], 1)}M. Ruled out by standard "
        f"practice and all three 2026 data checks: F1 sentinel LOSO RMSE {fmt(FAL['f1_loso_rigor_pct'])}% versus "
        f"{fmt(FAL['f1_loso_gold_pct'])}%, F2 clean-streak RMSE {fmt(FAL['f2_streak_rigor'], 4)} versus "
        f"{fmt(FAL['f2_streak_gold'], 4)}, and F3 duration-quartile RMSE {fmt(FAL['f3_q2026_rigor_pct'])}% versus "
        f"{fmt(FAL['f3_q2026_gold_pct'])}% (composite error ratio {fmt(FAL['composite_rigor'])} versus "
        f"{fmt(FAL['composite_gold'])})."
    )
    w(
        f"2. Frontier-solver combined trap (`P_ref(D | Z, C)` on commercial zones, joint `(N_insp,d, R_d)` "
        f"production-day exchangeable two-state Binomial HMM corroborated by day-weighted `E[R_d / N_insp,d]` on "
        f"visual bio-audits, and complete-case wellboat deletion): collapses every Step 2 graded zone (ANC-02 "
        f"{fmt(Z['ANC-02']['s2_day_hmm'])}, MEL-05 {fmt(Z['MEL-05']['s2_day_hmm'])}, AYS-07 "
        f"{fmt(Z['AYS-07']['s2_day_hmm'])} per 1,000; joint day-level HMM alone flips CHA-04 down to USD "
        f"{fmt(RT['frontier_s2_hmm_only']['totals']['CHA-04'])} Enhanced) and mis-tiers three zones together "
        f"(QUE-03 USD {fmt(RT['frontier_combined']['totals']['QUE-03'])} Standard, CHA-04 USD "
        f"{fmt(RT['frontier_combined']['totals']['CHA-04'])} Enhanced, AYS-07 USD "
        f"{fmt(RT['frontier_combined']['totals']['AYS-07'])} Enhanced; total USD "
        f"{fmt(fig['frontier_alloc_m'], 1)}M instead of USD {fmt(fig['total_alloc_m'], 1)}M). Ruled out by the "
        f"within-day causal data check showing a {fmt(FAL['f2_jump_ratio'])}x post-reject inspection jump "
        f"({fmt(FAL['f2_pre_reject_pi'], 4)} to {fmt(FAL['f2_post_reject_pi'], 4)}) contradicting day-level "
        f"exchangeability (1.00x), plus F1/F2/F3 composite error ratio {fmt(FAL['composite_frontier'])} versus "
        f"{fmt(FAL['composite_gold'])}."
    )

    text = "\n".join(out) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    return text


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_blocks(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"submission.md written ({len(text):,} bytes)")


if __name__ == "__main__":
    main()
