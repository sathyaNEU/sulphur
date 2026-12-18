#!/usr/bin/env python3
"""Stage 3 submission.md generator for task4 v20 (Unified Conserved Edition).

Conforms strictly to 2026-12-07 answer blocks, zero template boilerplate (Rule 8),
exact entity attribution on all diagnostics (Gate A), and full figures.json parity.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def render_submission(figures):
    w = figures["winner"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]
    d = figures["diagnostics"]
    ps = figures["panel_stats"]
    slate = figures["slate"]
    routes = figures["routes"]

    table_lines = [
        "| Rank | Laboratory | Prefecture | Capex (JPY M) | FY2027 Organic Demand | FY2027 Effective Capacity | FY2027 Overflow | FY2027 Net Spread (JPY) | Avoided Spend (JPY M) | Priority Yield | Award Status | T1 Oncology Share | Tariff Growth (%/yr) |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    for r in slate:
        table_lines.append(
            f"| {r['rank']} | {r['lab_name']} | {r['prefecture']} | {r['capex_jpy_m']:.1f} | "
            f"{r['fy2027_organic_demand']:,} | {r['fy2027_effective_capacity']:,} | "
            f"{r['fy2027_overflow_specimens']:,} | {r['fy2027_net_spread_jpy']:,} | "
            f"{r['fy2027_avoided_spend_jpy_m']:.2f} | {r['priority_yield_jpy_m_per_100m']:.2f} | "
            f"{r['award_status']} | {r['t1_oncology_share']:.4f} | {r['annual_tariff_inflation_pct']:.2f}% |"
        )
    slate_md = "\n".join(table_lines)

    s1_low_osaka, s1_hi_osaka = int(s1["variant_Osaka_D27_range"][0]), int(s1["variant_Osaka_D27_range"][1])
    s1_low_toy, s1_hi_toy = int(s1["variant_Toyonaka_D27_range"][0]), int(s1["variant_Toyonaka_D27_range"][1])
    s2_low_kyo, s2_hi_kyo = int(s2["variant_Kyoto_u27_range"][0]), int(s2["variant_Kyoto_u27_range"][1])
    s2_low_kob, s2_hi_kob = int(s2["variant_Kobe_u27_range"][0]), int(s2["variant_Kobe_u27_range"][1])
    s3_low_sak, s3_hi_sak = int(s3["variant_Sakai_C27_range"][0]), int(s3["variant_Sakai_C27_range"][1])
    s3_low_sp, s3_hi_sp = s3["variant_Sp_range"][0], s3["variant_Sp_range"][1]
    relays = ", ".join(ps["relay_hubs"])

    text = f"""\
## Tags

- Domain: General Statistics & Data Science
- Subdomain: Regression, classification & model diagnostics
- Analysis Type: Forecasting & Predictive Modeling
- Answer Shape: Allocation under constraints with sensitivity
- Deliverables: `kansai_fy2027_lab_slate.csv`, `kansai_fy2027_capital_brief.pptx`

## Final Recommendation

Award the FY2027 flagship automated molecular-assay core installation to {w['lab_name']} under KMDN Capital Charter KMDN-CAP-2027-01.

{w['lab_name']} sits within the JPY {figures['budget_cap_jpy_m']:.1f} million capital ceiling at a JPY {w['capex_jpy_m']:.1f} million turnkey quote, pairing {w['kyoto_demand']:,} forecasted FY2027 organic specimens against {w['kyoto_capacity']:,} specimens of in-house effective screening capacity at a mid-FY2027 net marginal outsourcing spread of JPY {w['kyoto_net_spread_jpy']:,} per specimen. Runner-up {w['runner_up']} requires JPY {w['runner_up_capex_jpy_m']:.1f} million of turnkey capital and trails {w['lab_name']} across every tested ecological routing, multilateral or SKU-level constant-quality pricing, and imperfect-assay pooled screening specification under both Priority Yield and gross avoided outsourcing spend.

## Supplementary Questions

### kansai_fy2027_lab_slate.csv

The procurement CSV ranks all 11 KMDN member laboratories in descending Priority Yield order (`AWARDED` for {w['lab_name']}; `NOT_AWARDED` for all remaining sites), including each site's baseline Tertiary Oncology share, constant-quality annualized tariff growth rate, and consortium Stage-1 assay specificity ({s3['Assay_Sp']:.4f}):

{slate_md}

### kansai_fy2027_capital_brief.pptx

The 6-slide executive briefing deck opens directly on the {w['lab_name']} capital award and documents the quantitative basis for the ranking:

1. Slide 1 (Recommendation): Opens on awarding the FY2027 flagship installation to {w['lab_name']} (Capex JPY {w['capex_jpy_m']:.1f} million, Priority Yield {w['priority_yield']:.2f}, avoided spend JPY {w['avoided_spend_jpy_m']:.2f} million, leading #2 Priority Yield site {w['runner_up']} by {w['yield_margin']:.2f} Priority Yield points and leading #2 gross avoided spend site {w['gross_runner_up']} at JPY {w['gross_runner_up_avoided_spend_jpy_m']:.2f} million by JPY {w['gross_margin_jpy_m']:.2f} million), paired with a top-five site table.
2. Slide 2 (11-Site Ranking): Dual horizontal bar chart of Priority Yield and gross avoided FY2027 outsourcing spend across all 11 laboratories, confirming convergence on {w['lab_name']} under both criteria (minimum Priority Yield lead {w['single_step_min_yield_margin']:.2f} points across single-step listed valid specifications and {w['cartesian_min_yield_margin']:.2f} points across joint multi-step combinations).
3. Slide 3 (Organic Demand Reconciliation): Compares FY2027 organic demand against in-house screening capacity for the top five sites, summarizing latest `pull_date` intake closure ({ps['cleaned_intake_total']:,} specimens), multi-hop courier relay netting ({ps['cleaned_transfer_total']:,} transferred specimens across relay hubs {relays}), shared-district specialization (volume-weighted WAPE {d['s1_wape_golden_pct']:.2f}% versus {d['s1_wape_proportional_pct']:.2f}% under proportional allocation), Osaka-Kita demand ({s1['Osaka_Kita_D27']:,}), Toyonaka demand ({s1['Toyonaka_D27']:,}), and Osaka-Kita Tertiary Oncology share ({s1['Osaka_Kita_T1_share']:.4f}).
4. Slide 4 (Tariff Inflation and Rebate Netting): Displays Kyoto-Sakyo's 24-month continuous core circularity test ({d['s2_circ_kyo_geks_pct']:.2f}% under transitive GEKS-Fisher versus {d['s2_circ_kyo_chained_fisher_pct']:.2f}% under monthly chained Fisher and {d['s2_circ_kyo_chained_tornqvist_pct']:.2f}% under monthly chained Tornqvist; 11-laboratory consortium mean {d['s2_circ_mean_geks_pct']:.2f}% versus {d['s2_circ_mean_chained_fisher_pct']:.2f}% and {d['s2_circ_mean_chained_tornqvist_pct']:.2f}%), establishing rebate-netted mid-FY2027 spreads of JPY {s2['Kyoto_Sakyo_u27']:,} ({w['lab_name']}, annualized tariff growth {s2['Kyoto_Sakyo_r_pct']:.2f}%/yr) and JPY {s2['Kobe_Chuo_u27']:,} ({w['runner_up']}).
5. Slide 5 (Pooled Screening Capacity): Displays the low-risk pool-size 8 Stage-1 positivity closure check (mean `ward_acuity_score < {figures['low_risk_ward_acuity_cutoff']:.2f}`, zero urgent triage flags, `n = {d['s3_low_k8_n_pools']:,}` pools: observed {d['s3_low_k8_obs']:.4f} versus {d['s3_low_k8_golden']:.4f} predicted by imperfect-assay individual group-testing MLE, compared with {d['s3_low_k8_perfect']:.4f} under perfect-assay MLE and {d['s3_low_k8_cloglog']:.4f} under pool-average cloglog GLM), reporting assay sensitivity {s3['Assay_Se']:.4f}, specificity {s3['Assay_Sp']:.4f}, Sakai-Minami capacity ({s3['Sakai_Minami_C27']:,}), and Toyonaka capacity ({s3['Toyonaka_C27']:,}).
6. Slide 6 (Complete Slate and Governance): Reconciles all 11 member laboratories identically to `kansai_fy2027_lab_slate.csv` and summarizes charter compliance and specification robustness.

## Step-by-Step

### Independent step 1: Reconcile multi-hop courier transfers, clinic mergers, and shared-district clinical-tier routing to forecast FY2027 organic assay demand

1. Resolve operational feed hygiene per Capital Charter Section 4: read `lab_specimen_intakes_fy24_fy26.csv` ({ps['raw_intake_rows']:,} rows), normalize full-width Roman prefecture prefixes inside both `prefecture_code` and `district_id` ({ps['fullwidth_pref_rows']:,} affected rows) via NFKC alignment so zero batches drop on district joins, and retain the latest `pull_date` record per `batch_id` ({ps['cleaned_intake_batches']:,} settled batches totaling {ps['cleaned_intake_total']:,} received specimens). Apply the latest `pull_date` rule per `transfer_id` to `interlab_courier_transfers_fy24_fy26.csv` ({ps['raw_transfer_rows']:,} rows; {ps['cleaned_transfer_trips']:,} settled courier trips totaling {ps['cleaned_transfer_total']:,} transferred specimens across direct and multi-hop relay legs through {relays}). Join the 18 FY2025 clinic consolidations in `prefectural_clinic_mergers_fy25.tsv` onto `prefectural_clinic_referrals_fy24_fy26.tsv` ({ps['referral_rows']:,} clinic-month rows across {ps['surviving_clinic_count']} surviving clinics totaling {ps['cleaned_referral_total']:,} referred specimens) to recover the clinical service tier on all {ps['legacy_clinic_rows']:,} pre-merger `UNASSIGNED_LEGACY` records.
2. Restore organic catchment intake volumes `N_org(i, d, t)` by crediting every courier transfer leg back to `origin_lab` and subtracting it from `receiving_lab` within each municipal district `d` and calendar month `t` (`2024-04` through `2026-11`). Because multi-hop relay legs cancel identically at intermediate laboratories (`origin_lab` credit minus `receiving_lab` debit), summed organic intake across participating laboratories equals prefectural clinic referrals identically in every one of the 576 district-months ({ps['cleaned_intake_total']:,} total specimens, zero discrepancy).
3. Estimate each shared municipal district's unobserved 3-tier-to-laboratory routing probability matrix `Pi_d` across all {figures['n_months']} calendar months by solving the column-simplex-constrained longitudinal ecological least-squares problem minimizing `||N_org(d, :) - Pi_d * V_dist(d, :)||_F^2` subject to `Pi_d >= 0` and column sums equal to 1. Verify empirical fit on the consortium's district-month intake records: constrained ecological routing reduces district-month conservation volume-weighted WAPE from {d['s1_wape_proportional_pct']:.2f}% (under proportional trailing-12-month district allocation) to {d['s1_wape_golden_pct']:.2f}%.
4. Allocate the {ps['commitment_rows']} confirmed FY2027 prefectural district-by-tier volume commitments in `prefectural_fy27_referral_commitments.csv` to member laboratories using `Pi_d` per Capital Charter Section 3.1(b), and compute trailing-12-month (`2025-12` through `2026-11`) baseline clinical-tier shares per Section 3.1(c).
**Result:** FY2027 organic specimen demand is {s1['Osaka_Kita_D27']:,} for Osaka-Kita (band {s1['Osaka_Kita_D27_band'][0]:,} to {s1['Osaka_Kita_D27_band'][1]:,}), {s1['Toyonaka_D27']:,} for Toyonaka (band {s1['Toyonaka_D27_band'][0]:,} to {s1['Toyonaka_D27_band'][1]:,}), {s1['Kyoto_Sakyo_D27']:,} for Kyoto-Sakyo, {s1['Kobe_Chuo_D27']:,} for Kobe-Chuo, and {s1['Sakai_Minami_D27']:,} for Sakai-Minami; Osaka-Kita's trailing-12-month Tertiary Oncology share is {s1['Osaka_Kita_T1_share']:.4f} (band {s1['Osaka_Kita_T1_band'][0]:.4f} to {s1['Osaka_Kita_T1_band'][1]:.4f}).

### Independent step 2: Net monthly vendor rebate credit memos and measure drift-free constant-quality commercial tariff inflation across 24 assay SKUs to forecast mid-FY2027 net outsourcing spread

1. Aggregate `external_reference_invoices_fy24_fy26.jsonl` ({ps['invoice_lines']:,} total settlement lines comprising gross `ASSAY_CHARGE` billings and {ps['rebate_credit_lines']:,} monthly retrospective `REBATE_CREDIT` adjustment memos) joined to `kmdn_assay_catalog_fy24_fy26.csv` (14 continuous core assays, 6 entering multiplex/NGS assays, and 4 discontinued legacy single-plex assays). Per Capital Charter Section 3.2(a), compute each laboratory-SKU-month effective net external tariff as `(gross assay spend + rebate credit adjustments) / billed specimens`, paired with volume-weighted internal reagent cost `C(i, k, t)` and billed specimens `Q(i, k, t)` across `2024-04` through `2026-11`.
2. Compute each laboratory's realized FY2026 year-to-date specimen-weighted net marginal outsourcing spread (`effective net tariff - reagent cost` over `2026-04` through `2026-11` per Capital Charter Section 3.2(b)): JPY {s2['Kyoto_Sakyo_u26_ytd']:,.1f} per specimen at Kyoto-Sakyo and JPY {s2['Kobe_Chuo_u26_ytd']:,.1f} per specimen at Kobe-Chuo.
3. Diagnose bilateral chain drift using the 24-month matched-SKU circularity test (`2024-04` to `2026-04`) on continuous core assays: on Kyoto-Sakyo, monthly chained Fisher deviates from direct matched-SKU Fisher by {d['s2_circ_kyo_chained_fisher_pct']:.2f}% and monthly chained Tornqvist deviates by {d['s2_circ_kyo_chained_tornqvist_pct']:.2f}% (11-laboratory consortium mean circularity gap: {d['s2_circ_mean_chained_fisher_pct']:.2f}% chained Fisher and {d['s2_circ_mean_chained_tornqvist_pct']:.2f}% chained Tornqvist). Construct the transitive multilateral GEKS-Fisher index across the full {figures['n_months']}-month billing ledger (`2024-04` through `2026-11` per Capital Charter Section 3.2(c), covering active, entering, and discontinued assays), cutting Kyoto-Sakyo's 24-month core circularity gap to {d['s2_circ_kyo_geks_pct']:.2f}% (11-laboratory mean {d['s2_circ_mean_geks_pct']:.2f}%).
4. Estimate each laboratory's constant-quality annualized effective net tariff growth rate `r_i` from the log-linear trend of its 32-month transitive multilateral index (`exp(12 * slope) - 1`) and compound realized FY2026 YTD net outsourcing spread forward by {figures['horizon_months']} months (`14/12` years, from the FY2026 YTD midpoint to mid-FY2027 per Capital Charter Section 3.2(c)).
**Result:** Mid-FY2027 net marginal outsourcing spread is JPY {s2['Kyoto_Sakyo_u27']:,} per specimen for Kyoto-Sakyo (band JPY {s2['Kyoto_Sakyo_u27_band'][0]:,} to {s2['Kyoto_Sakyo_u27_band'][1]:,}) and JPY {s2['Kobe_Chuo_u27']:,} per specimen for Kobe-Chuo (band JPY {s2['Kobe_Chuo_u27_band'][0]:,} to {s2['Kobe_Chuo_u27_band'][1]:,}); Kyoto-Sakyo's constant-quality annualized commercial tariff growth rate is {s2['Kyoto_Sakyo_r_pct']:.2f}%/yr (band {s2['Kyoto_Sakyo_r_pct_band'][0]:.2f}% to {s2['Kyoto_Sakyo_r_pct_band'][1]:.2f}%).

### Independent step 3: Estimate imperfect-assay individual positivity risk from Stage-1 variable-size pool outcomes to forecast FY2027 risk-ordered two-stage Dorfman effective capacity

1. Load `analyzer_screening_batches_fy24_fy26.parquet` ({ps['parquet_specimen_rows']:,} individual specimens grouped into {ps['parquet_pool_count']:,} variable-size Stage-1 PCR pools across all 11 laboratories) containing only Stage-1 pool flags `Z_g` and pre-test clinical accession fields (`patient_age_years`, `ward_acuity_score`, `regional_ili_index`, `urgent_triage_flag`), together with each laboratory's FY2027 annual PCR reaction-well budget and maximum pool size `{figures['max_dorfman_pool_size']}` from `consortium_equipment_quotes_fy27.json`.
2. Fit the Vansteelandt-Xie individual-level imperfect-assay group-testing maximum likelihood estimator jointly over individual logit risk parameters `beta` (on standardized `patient_age_years`, `ward_acuity_score`, `regional_ili_index`, and `urgent_triage_flag`) and shared Stage-1 physical pool sensitivity `Se` and specificity `Sp`, maximizing the exact pool-level log-likelihood where `P(Z_g = 1) = Se * (1 - prod_{{m in g}} (1 - p_m)) + (1 - Sp) * prod_{{m in g}} (1 - p_m)` with `p_m = expit(x_m' beta)`. The joint MLE recovers `Se = {s3['Assay_Se']:.4f}` and `Sp = {s3['Assay_Sp']:.4f}`.
3. Verify assay-imperfection closure directly on low-risk Stage-1 pools of size 8 (mean `ward_acuity_score < {figures['low_risk_ward_acuity_cutoff']:.2f}`, zero urgent triage flags; `n = {d['s3_low_k8_n_pools']:,}` pools): empirical Stage-1 pool positivity is {d['s3_low_k8_obs']:.4f}, closely matched by the imperfect-assay MLE prediction of {d['s3_low_k8_golden']:.4f} (absolute error {d['s3_low_k8_err_golden']:.4f}), whereas perfect-assay `Se = Sp = 1` MLE predicts {d['s3_low_k8_perfect']:.4f} and a pool-average complementary log-log GLM predicts {d['s3_low_k8_cloglog']:.4f}.
4. Evaluate each laboratory's optimal risk-ordered two-stage Dorfman screening throughput under Capital Charter Section 3.3 (`max_k = {figures['max_dorfman_pool_size']}`): for each predicted specimen risk `p_m`, compute the minimum expected reaction wells per specimen `min_{{k in 1..12}} [1/k + Se * (1 - (1 - p_m)^k) + (1 - Sp) * (1 - p_m)^k]` (with individual testing `k = 1` requiring 1 well), average across each laboratory's empirical accession case-mix, and divide `annual_reaction_wells_fy27` by mean optimal wells per specimen.
**Result:** FY2027 risk-ordered two-stage Dorfman effective capacity is {s3['Sakai_Minami_C27']:,} specimens for Sakai-Minami (band {s3['Sakai_Minami_C27_band'][0]:,} to {s3['Sakai_Minami_C27_band'][1]:,}), {s3['Toyonaka_C27']:,} specimens for Toyonaka (band {s3['Toyonaka_C27_band'][0]:,} to {s3['Toyonaka_C27_band'][1]:,}), {s3['Kyoto_Sakyo_C27']:,} for Kyoto-Sakyo, {s3['Kobe_Chuo_C27']:,} for Kobe-Chuo, and {s3['Osaka_Kita_C27']:,} for Osaka-Kita; consortium Stage-1 assay specificity is {s3['Assay_Sp']:.4f} (band {s3['Assay_Sp_band'][0]:.4f} to {s3['Assay_Sp_band'][1]:.4f}).

### Combine

Assemble each laboratory's three independent FY2027 site forecasts under Capital Charter Section 2 (`K_i <= JPY {figures['budget_cap_jpy_m']:.1f} million`): compute overflow specimens `max(0, D_{{i,2027}} - C_{{i,2027}})`, gross avoided outsourcing spend `overflow * u_{{i,2027}} / 1,000,000`, and Priority Yield `100 * Avoided_Spend_i / K_i`. All 11 member laboratories sit below the JPY {figures['budget_cap_jpy_m']:.1f} million ceiling; {w['lab_name']} ranks #1 with {w['kyoto_overflow']:,} overflow specimens, JPY {w['avoided_spend_jpy_m']:.2f} million avoided FY2027 outsourcing spend, and a Priority Yield of {w['priority_yield']:.2f} on JPY {w['capex_jpy_m']:.1f} million turnkey capital, clearing #2 Priority Yield site {w['runner_up']} (Priority Yield {w['runner_up_priority_yield']:.2f}, avoided spend JPY {w['runner_up_avoided_spend_jpy_m']:.2f} million) by {w['yield_margin']:.2f} Priority Yield points and leading #2 gross avoided spend site {w['gross_runner_up']} (JPY {w['gross_runner_up_avoided_spend_jpy_m']:.2f} million) by JPY {w['gross_margin_jpy_m']:.2f} million.

## Alternative Answers / Paths

**Valid routes:**

1. Constrained ecological routing specifications using WLS, Huber, L1, Poisson/EM, ridge-regularized QP, quarterly aggregation, odd/even calendar-month splits, or trailing 24-month windows: Osaka-Kita FY2027 organic demand spans {s1_low_osaka:,} to {s1_hi_osaka:,}, Toyonaka spans {s1_low_toy:,} to {s1_hi_toy:,}, and every specification selects {w['lab_name']} (Priority Yield {w['variant_kyoto_yield_min']:.2f} to {w['variant_kyoto_yield_max']:.2f}).
2. Rebate-netted constant-quality pricing specifications across GEKS-Fisher (32-month log-OLS, endpoint, 20-pair full-ledger mean YoY, or trailing 24-month log-OLS), CCDI-Tornqvist, GEKS-Walsh, Weighted or Unweighted Time-Product Dummy (WTPD/TPD), Geary-Khamis, RYGEKS (19-month window or movement splice and 25-month mean splice), and FY2026 YTD spend- or specimen-weighted per-SKU log-OLS: Kyoto-Sakyo mid-FY2027 net spread spans JPY {s2_low_kyo:,} to {s2_hi_kyo:,}, Kobe-Chuo spans JPY {s2_low_kob:,} to {s2_hi_kob:,}, and every specification selects {w['lab_name']}.
3. Imperfect-assay individual group-testing MLE across Logit, Probit, and Cloglog links evaluated via pointwise risk ordering, exact within-stratum averaging across 10/20/40 risk strata, exact Hwang dynamic programming, odd/even pool splits, or regional fits: Sakai-Minami capacity spans {s3_low_sak:,} to {s3_hi_sak:,}, consortium specificity spans {s3_low_sp:.4f} to {s3_hi_sp:.4f}, and every specification selects {w['lab_name']}.
4. Ranking eligible sites under the JPY {figures['budget_cap_jpy_m']:.1f} million ceiling by total gross FY2027 avoided outsourcing spend instead of Priority Yield: {w['lab_name']} (JPY {w['avoided_spend_jpy_m']:.2f} million) still leads #2 {w['gross_runner_up']} (JPY {w['gross_runner_up_avoided_spend_jpy_m']:.2f} million) by JPY {w['gross_margin_jpy_m']:.2f} million and #3 {w['runner_up']} (JPY {w['runner_up_avoided_spend_jpy_m']:.2f} million) by JPY {w['gross_margin_vs_py_runner_up_jpy_m']:.2f} million (minimum gross lead JPY {w['single_step_min_gross_margin']:.2f} million across single-step listed valid specifications and JPY {w['cartesian_min_gross_margin']:.2f} million across joint multi-step combinations).

**Tempting wrong approaches:**

1. Allocating shared-district commitments proportionally to total lab intake after transfer netting, omitting monthly `REBATE_CREDIT` memos while chaining monthly bilateral superlative Fisher or Tornqvist tariff indices, and evaluating homogeneous Dorfman pooling (or fitting a pool-average cloglog GLM assuming perfect `Se = Sp = 1`): drops {w['lab_name']} Priority Yield to {routes['rigorous']['kyoto_yield']:.2f} to {routes['reflex']['kyoto_yield']:.2f} and selects {routes['reflex']['winner']} ({routes['rigorous']['sakai_yield']:.2f} to {routes['reflex']['sakai_yield']:.2f}) instead of {w['lab_name']} (omitting monthly rebate credit memos alone with transitive GEKS lifts {routes['unnetted_S2_only']['winner']} to {routes['unnetted_S2_only']['winner_yield']:.2f} ahead of {w['lab_name']}). Ruled out by Capital Charter Section 3.2(a) (which pins effective net tariff inclusive of vendor rebate credits) and three empirical data checks on the consortium's own archives: proportional allocation leaves {d['s1_wape_proportional_pct']:.2f}% versus {d['s1_wape_golden_pct']:.2f}% district-month conservation WAPE; monthly chained bilateral indices exhibit {d['s2_circ_kyo_chained_fisher_pct']:.2f}% to {d['s2_circ_kyo_chained_tornqvist_pct']:.2f}% 24-month core circularity drift on {w['lab_name']} versus {d['s2_circ_kyo_geks_pct']:.2f}% under transitive GEKS-Fisher; and pool-average cloglog GLM predicts {d['s3_low_k8_cloglog']:.4f} low-risk pool-size 8 positivity versus {d['s3_low_k8_obs']:.4f} observed (`n = {d['s3_low_k8_n_pools']:,}` pools).
2. Extrapolating raw unnetted YoY specimen intakes, compounding unnetted raw unit-value shifts across all SKUs (conflating mid-history multiplex NGS entry with price inflation), and applying historical FIFO throughput: yields {routes['direct']['winner_yield']:.2f} for {routes['direct']['winner']} and {routes['direct']['kobe_yield']:.2f} for {w['runner_up']}, selecting {routes['direct']['winner']} instead of {w['lab_name']} (and compounding raw unit-value shifts alone lifts {routes['direct_S2_only']['winner']} to {routes['direct_S2_only']['winner_yield']:.2f} ahead of {w['lab_name']}). Ruled out by the Capital Charter pins in `kmdn_fy2027_capital_charter.txt` Section 3, which explicitly require transfer-netted organic catchment allocation of the FY2027 prefectural commitments, rebate-netted constant-quality commercial tariff growth across the full 32-month catalog, and FY2027 two-stage Dorfman pooled screening capacity up to pool size {figures['max_dorfman_pool_size']}.
"""
    return text


def write_submission(figures, out_dir=None):
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    out_path = odir / "submission.md"
    out_path.write_text(render_submission(figures), encoding="utf-8")
    print(f"writeup.py wrote {out_path} ({len(out_path.read_text(encoding='utf-8'))} chars)")
    return out_path


if __name__ == "__main__":
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    write_submission(figs)
