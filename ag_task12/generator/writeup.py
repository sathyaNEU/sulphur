#!/usr/bin/env python3
"""Emit ag_task12/submission.md strictly from figures.json in the 2026-12-07 house style.

Rules enforced by construction:
- ## Tags block at top (not pasted).
- Zero markdown tables anywhere in submission.md.
- Final Recommendation: sentence 1 is the pure call + rejected options with zero figures; sentences 2-3 cite only
  single-step result figures at identical rounding (zero Combine figures).
- Supplementary Questions grouped by deliverable file with 3 single-step asks (zero Combine figures graded).
- Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step refs and zero R1-R6
  tokens inside any step), naming hurried figures, exact OOT cell cuts, and exact implementation details, ending
  on Result:, followed by Combine.
- Alternative Answers / Paths: Valid routes: (6 blind routes, specifying fixed-width uniform 8x4 binning) and
  Tempting wrong approaches: (2 routes with exact unweighted CSV vs EAD-weighted Excel provenance).
- Zero Critical Components, zero pre-run stump block, zero em/en dashes, zero banned filler words.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission(figures_path=None, out_path=None):
    fig = json.load(open(figures_path or FIGURES_PATH, encoding="utf-8"))
    out_path = out_path or SUB_PATH
    order = fig["ranked_books"]
    books = fig["books"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    ex_dir = fig["excel_direct_controls"]
    lat = fig["lattice"]
    vr = fig["variants"]
    cart = fig["cartesian"]

    winner = fig["call_winner"]
    others = [b for b in order if b != winner]
    letters = "abcdef"

    def _fmt_step(key, band_key, unit):
        lines = []
        for ch, bk in zip(letters, order):
            rec = books[bk]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {bk} ({rec['book_name']}): {rec[key]:.2f}{unit} (band {lo:.2f}{unit} to {hi:.2f}{unit})."
            )
        return "\n".join(lines)

    w_rec = books[winner]
    ru_rec = books[order[1]]
    cant = books["CANT-LOGI"]
    auck = books["AUCK-TECH"]
    tara = books["TARA-ENERGY"]

    s3_tara = fp["s3_books"]["TARA-ENERGY"]
    s3_waik = fp["s3_books"]["WAIK-DAIRY"]
    s3_sev = fp["s3_sev"]
    s2p = fp["s2"]

    combine_rank_str = ", ".join(
        f"{bk} NZD {books[bk]['net_return_nzd_m']:.3f}M (pre-ECL {books[bk]['pre_ecl_margin_pct']:.2f}% minus ECL {books[bk]['ecl_pct']:.2f}%)"
        for bk in order
    )

    body = f"""## Tags

Domain: Banking, Credit & Financial Risk (expected credit loss provisioning)
Task type: Expected Credit Loss Provisioning
Analysis type: Opportunity Sizing & Decision Support

## Final Recommendation

Allocate Waitemata Mutual Bank's entire flagship regional SME revolving credit-line expansion to {winner} ({w_rec['book_name']}), deferring {', '.join(others[:-1])}, and {others[-1]} and rejecting holding the funds unallocated. Under Waitemata's binding regional pricing, facility-mix, and post-buyout schedules, {winner} projects a marginal taker default rate of {w_rec['s1_pd_pct']:.2f}% (versus {cant['s1_pd_pct']:.2f}% for `CANT-LOGI`), a total obligor exposure-at-default multiple of {w_rec['s2_ead_pct']:.2f}% of primary revolving limit (versus {auck['s2_ead_pct']:.2f}% for `AUCK-TECH`), and a post-buyout economic loss given default of {w_rec['s3_lgd_pct']:.2f}% (versus {tara['s3_lgd_pct']:.2f}% for `TARA-ENERGY`). Together these three independent credit-loss advantages put {winner} clearly above every rival regional book and the unallocated hold baseline.

## Supplementary Questions

### waitemata_sme_expansion_2027.xlsx

Linked seven-tab valuation workbook connecting independent regional schedules for marginal taker default rate, total obligor exposure-at-default multiple, and post-buyout economic loss given default into the flagship capital allocation table.

1. **Projected 2027 marginal 12-month taker default rate (%) under proposed 2027 pricing across all six regional books:**
{_fmt_step('s1_pd_pct', 's1_band', '%')}

2. **Projected 2027 total obligor exposure-at-default multiple (% of primary committed revolving limit) across all six regional books:**
{_fmt_step('s2_ead_pct', 's2_band', '%')}

3. **Projected 2027 post-buyout economic loss given default (% of EAD) across all six regional books:**
{_fmt_step('s3_lgd_pct', 's3_band', '%')}

### waitemata_flagship_credit_decision_2027.pptx

Five-slide credit committee briefing opening on the recommended `{winner}` allocation on Slide 1 and presenting the same six-book taker PD, obligor EAD multiple, and post-buyout LGD schedules alongside out-of-time validations.

## Step-by-Step

### Independent step 1: Projected 2027 marginal 12-month taker default rate

1. Load `sme_credit_offer_outcomes_2021_2025.csv` ({ctrl['s1_raw_rows']:,} raw rows covering matured 2021-2025 offer cohorts whose 12-month bureau windows closed on or before 31 December 2026), drop {ctrl['s1_dups_dropped']:,} exact duplicate `offer_id` batch-replay records to retain {ctrl['s1_clean_rows']:,} unique offers ({ctrl['s1_takers']:,} accepted takers), and map {ctrl['s1_legacy_mapped']:,} pre-2024 legacy regional identifiers through `regional_book_crosswalk.csv`, reconciling exactly to `historical_book_credit_summary_2020_2026.xlsx`.
2. Join each offer's calendar month and canonical book to `rbnz_sector_wholesale_benchmarks_2021_2026.csv` (432 monthly rows covering 2021-2026) and subtract both the contemporaneous RBNZ OCR plus regional sector wholesale benchmark and Waitemata's published risk-tier credit grid add-on (`0.85%` per 100 bureau points below 700, `0.00%` at 700 or higher, per `Waitemata_SME_Facility_Operations_Guide_2026.pdf` and `expansion_proposals_2027.xlsx`) from `offered_rate_pct` to recover each historical offer's exact excess pricing spread in basis points.
3. Fit a joint bivariate probit selection model across all {ctrl['s1_clean_rows']:,} matured SME offers (offer acceptance on excess spread, bureau score, and debt-to-EBITDA leverage; 12-month commercial bureau default on book intercept, bureau score, and leverage, linked by unobserved selection correlation `rho = {fp['s1']['rho']:.3f}` and spread sensitivity `alpha_s = {fp['s1']['alpha_s']:.3f}` per 100 bps). By contrast, a hurried raw-rate Basel taker scorecard confounded by the 2021-2025 RBNZ OCR cycle and scored at the December 2026 wholesale benchmark projects `CANT-LOGI` at {rt['rigorous']['s1']['CANT-LOGI']:.2f}% and `WAIK-DAIRY` at {rt['rigorous']['s1']['WAIK-DAIRY']:.2f}% (or historical offered-pool averages {rt['direct']['s1']['CANT-LOGI']:.2f}% and {rt['direct']['s1']['WAIK-DAIRY']:.2f}%), which the out-of-time validation trained on 2021-2023 offers and evaluated on 2024-2025 book-standardized excess-spread bands (`<= 50`, `50-100`, `> 100` bps) rules out at {fal['f1']['rigorous']:.3f} pp MAE (and {fal['f1']['direct']:.3f} pp direct, {fal['f1']['ofs']:.3f} pp book taker average) against {fal['f1']['golden']:.3f} pp for the excess-spread selection model.
4. Score all {ctrl['s1_target_applicants']:,} pre-qualified 2027 regional applicants in `target_cohort_applicants_2027.csv` (1,600 per book) at each book's filed `BINDING_2027` excess spread in `expansion_proposals_2027.xlsx` (`WAIK-DAIRY` 15.0 bps, `HAWK-FOOD` 30.0 bps, `BOPL-HORT` 38.0 bps, `TARA-ENERGY` 62.0 bps, `AUCK-TECH` 70.0 bps, `CANT-LOGI` 118.0 bps, excluding 2 superseded `DRAFT_2026` rows) and take each book's acceptance-weighted marginal taker PD `sum(P(accept=1, default=1)) / sum(P(accept=1))`.

Result: Projected 2027 marginal 12-month taker default rates are `WAIK-DAIRY` {w_rec['s1_pd_pct']:.2f}% (band {w_rec['s1_band'][0]:.2f}% to {w_rec['s1_band'][1]:.2f}%), `BOPL-HORT` {books['BOPL-HORT']['s1_pd_pct']:.2f}% (band {books['BOPL-HORT']['s1_band'][0]:.2f}% to {books['BOPL-HORT']['s1_band'][1]:.2f}%), `AUCK-TECH` {auck['s1_pd_pct']:.2f}% (band {auck['s1_band'][0]:.2f}% to {auck['s1_band'][1]:.2f}%), `HAWK-FOOD` {books['HAWK-FOOD']['s1_pd_pct']:.2f}% (band {books['HAWK-FOOD']['s1_band'][0]:.2f}% to {books['HAWK-FOOD']['s1_band'][1]:.2f}%), `TARA-ENERGY` {tara['s1_pd_pct']:.2f}% (band {tara['s1_band'][0]:.2f}% to {tara['s1_band'][1]:.2f}%), and `CANT-LOGI` {cant['s1_pd_pct']:.2f}% (band {cant['s1_band'][0]:.2f}% to {cant['s1_band'][1]:.2f}%).

### Independent step 2: Projected 2027 total obligor exposure-at-default multiple

1. Load `primary_overdraft_drawdowns_2022_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), drop {ctrl['s2_dups_dropped']:,} exact duplicate `drawdown_record_id` replay rows, map {ctrl['s2_legacy_mapped']:,} pre-2024 legacy regional book codes via `regional_book_crosswalk.csv`, and join 1-to-1 on `obligor_id` to `linked_subfacility_drawdowns_2022_2026.csv` ({ctrl['s2_clean_obligors']:,} defaulted revolving obligors), confirming exact control totals against `historical_book_credit_summary_2020_2026.xlsx`.
2. Express each defaulted obligor's primary overdraft draw (`primary_drawn_at_default_nzd_k / primary_limit_nzd_k`), linked sub-facility limit (`r_sub = subfacility_limit_nzd_k / primary_limit_nzd_k`), and linked sub-facility draw (`subfacility_drawn_at_default_nzd_k / primary_limit_nzd_k`) as multiples of primary committed revolving limit alongside 12-month prior utilization `baseline_util_12m`.
3. Fit a joint two-channel capped drawdown and post-plateau spillover model via 9-point Gauss-Hermite quadrature across all {ctrl['s2_clean_obligors']:,} obligors, separating primary overdraft capping near `cap1 = {s2p['cap1']:.3f}` from distress overflow past `tau = {s2p['tau']:.3f}` (mean liquidity shock `mu_z = {s2p['mu_z']:.3f}`, SD `sd_z = {s2p['sd_z']:.3f}`) spilling at pass-through `kappa = {s2p['kappa']:.3f}` into linked trade-finance and commercial-card sub-facilities up to `cap2 = {s2p['cap2']:.3f}` of `r_sub`. Hurried historical book combined EAD averages put `AUCK-TECH` at {rt['rigorous']['s2']['AUCK-TECH']:.2f}% and `WAIK-DAIRY` at {rt['rigorous']['s2']['WAIK-DAIRY']:.2f}% (primary-only averages {rt['direct']['s2']['AUCK-TECH']:.2f}% and {rt['direct']['s2']['WAIK-DAIRY']:.2f}%; additive linear OLS {rt['cutoff_s2_only']['s2']['AUCK-TECH']:.2f}% and {rt['cutoff_s2_only']['s2']['WAIK-DAIRY']:.2f}%), all ruled out on the out-of-time check trained on 2022-2024 defaults and evaluated on 2025-2026 defaults across the four quadrants cut at `baseline_util_12m = 0.68` and `r_sub = 0.28` ({fal['f2']['rigorous']:.3f} pp book mean, {fal['f2']['direct']:.3f} pp primary-only, {fal['f2']['ofs']:.3f} pp flat CCF, {fal['f2']['cutoff']:.3f} pp additive OLS versus {fal['f2']['golden']:.3f} pp for the capped spillover model).
4. Evaluate the fitted dual-channel expectation across all {ctrl['s2_target_accounts']:,} target 2027 SME accounts in `target_cohort_facility_profile_2027.csv` (500 per book, where `AUCK-TECH` averages `baseline_util_12m = {auck['target_2027_u0_mean']:.3f}` and `r_sub = {auck['target_2027_rsub_mean']:.3f}` versus `WAIK-DAIRY` `baseline_util_12m = {w_rec['target_2027_u0_mean']:.3f}` and `r_sub = {w_rec['target_2027_rsub_mean']:.3f}`).

Result: Projected 2027 total obligor exposure-at-default multiples are `WAIK-DAIRY` {w_rec['s2_ead_pct']:.2f}% (band {w_rec['s2_band'][0]:.2f}% to {w_rec['s2_band'][1]:.2f}%), `BOPL-HORT` {books['BOPL-HORT']['s2_ead_pct']:.2f}% (band {books['BOPL-HORT']['s2_band'][0]:.2f}% to {books['BOPL-HORT']['s2_band'][1]:.2f}%), `AUCK-TECH` {auck['s2_ead_pct']:.2f}% (band {auck['s2_band'][0]:.2f}% to {auck['s2_band'][1]:.2f}%), `HAWK-FOOD` {books['HAWK-FOOD']['s2_ead_pct']:.2f}% (band {books['HAWK-FOOD']['s2_band'][0]:.2f}% to {books['HAWK-FOOD']['s2_band'][1]:.2f}%), `TARA-ENERGY` {tara['s2_ead_pct']:.2f}% (band {tara['s2_band'][0]:.2f}% to {tara['s2_band'][1]:.2f}%), and `CANT-LOGI` {cant['s2_ead_pct']:.2f}% (band {cant['s2_band'][0]:.2f}% to {cant['s2_band'][1]:.2f}%).

### Independent step 3: Projected 2027 post-buyout economic loss given default

1. Load `sme_workout_resolutions_2020_2026.csv` ({ctrl['s3_workouts']:,} workout spells across 2020-2026: {ctrl['s3_cured']:,} `CURED`, {ctrl['s3_liq']:,} `RECEIVERSHIP_LIQ`, {ctrl['s3_buyout']:,} `CROWN_BUYOUT`, and {ctrl['s3_open']:,} `IN_WORKOUT`), map {ctrl['s3_legacy_mapped']:,} pre-2024 legacy regional book codes via `regional_book_crosswalk.csv`, compute workout durations in months (`max(0.05, (resolution_date - default_date) / 30.4375)`, or right-censored at `min(36.0, max(0.05, (2026-12-31 - default_date) / 30.4375))` for `IN_WORKOUT` files), and reconcile EAD-weighted closed-workout LGD controls against `historical_book_credit_summary_2020_2026.xlsx`.
2. Estimate cause-specific Weibull hazard parameters separately for borrower cure (`k1, lam1`) and forced receivership liquidation (`k2, lam2`) in each regional book while treating both `CROWN_BUYOUT` and `IN_WORKOUT` spells as right-censored competing exits at their observed exit times (`TARA-ENERGY` shows early cures `k1 = {s3_tara['k1']:.2f}` against steep late receiverships `k2 = {s3_tara['k2']:.2f}, lam2 = {s3_tara['lam2']:.2f}m`; `WAIK-DAIRY` shows early unviable-farm liquidations `k2 = {s3_waik['k2']:.2f}` against strong mid-workout seasonal cures `k1 = {s3_waik['k1']:.2f}, lam1 = {s3_waik['lam1']:.2f}m`). By contrast, hurried EAD-weighted closed non-buyout averages in `historical_book_credit_summary_2020_2026.xlsx` drop buyout rows and put `TARA-ENERGY` at {rt['rigorous']['s3']['TARA-ENERGY']:.2f}% and `WAIK-DAIRY` at {rt['rigorous']['s3']['WAIK-DAIRY']:.2f}% (EAD-weighted all-closed averages in that workbook are {ex_dir['s3_ead_wt']['TARA-ENERGY']:.2f}% and {ex_dir['s3_ead_wt']['WAIK-DAIRY']:.2f}%; unweighted all-closed CSV averages across `sme_workout_resolutions_2020_2026.csv` are {rt['direct']['s3']['TARA-ENERGY']:.2f}% and {rt['direct']['s3']['WAIK-DAIRY']:.2f}%), all ruled out on the out-of-time validation trained on 2020-2023 defaults and evaluated on 2024-2026 conditional receivership shares across four duration windows (`[0, 4]`, `(4, 8]`, `(8, 14]`, `(14, 36]` months on `WAIK-DAIRY` and `TARA-ENERGY`: {fal['f3']['rigorous']:.3f} pp MAE non-buyout and {fal['f3']['direct']:.3f} pp all-closed versus {fal['f3']['golden']:.3f} pp for cause-specific hazards).
3. Set the discontinued Crown SME Co-Guarantee Buyout hazard to zero effective 1 January 2027 (per `crown_buyout_winddown_notice_2026.pdf` and `Waitemata_Capital_Allocation_Policy_2027.pdf` Section 2.3), integrate post-buyout 36-month cumulative cure and receivership exit shares on a 1,000-point trapezoid grid over `[0.001, 36.0]` months (`TARA-ENERGY` receivership {s3_tara['p_liq_post_pct']:.1f}% vs cure {s3_tara['p_cure_post_pct']:.1f}%; `WAIK-DAIRY` cure {s3_waik['p_cure_post_pct']:.1f}% vs receivership {s3_waik['p_liq_post_pct']:.1f}%), and weight by empirical conditional route severities (`CURED` {s3_sev['lgd_cure_mean']:.2f}%, `RECEIVERSHIP_LIQ` {s3_sev['lgd_liq_mean']:.2f}%).

Result: Projected 2027 post-buyout economic loss given default rates are `WAIK-DAIRY` {w_rec['s3_lgd_pct']:.2f}% (band {w_rec['s3_band'][0]:.2f}% to {w_rec['s3_band'][1]:.2f}%), `BOPL-HORT` {books['BOPL-HORT']['s3_lgd_pct']:.2f}% (band {books['BOPL-HORT']['s3_band'][0]:.2f}% to {books['BOPL-HORT']['s3_band'][1]:.2f}%), `AUCK-TECH` {auck['s3_lgd_pct']:.2f}% (band {auck['s3_band'][0]:.2f}% to {auck['s3_band'][1]:.2f}%), `HAWK-FOOD` {books['HAWK-FOOD']['s3_lgd_pct']:.2f}% (band {books['HAWK-FOOD']['s3_band'][0]:.2f}% to {books['HAWK-FOOD']['s3_band'][1]:.2f}%), `TARA-ENERGY` {tara['s3_lgd_pct']:.2f}% (band {tara['s3_band'][0]:.2f}% to {tara['s3_band'][1]:.2f}%), and `CANT-LOGI` {cant['s3_lgd_pct']:.2f}% (band {cant['s3_band'][0]:.2f}% to {cant['s3_band'][1]:.2f}%).

### Combine: 2027 Flagship NZD 120.0 Million Capital Allocation

1. Filter `expansion_proposals_2027.xlsx` to `schedule_status = BINDING_2027` (6 active books, dropping 2 `DRAFT_2026` rows) and exclude all three non-SME retail files (`retail_term_deposit_rollovers_2026.csv`, `branch_atm_cash_replenishments_2026.xlsx`, `Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf`) per `Waitemata_Capital_Allocation_Policy_2027.pdf` Sections 1.1 and 1.2.
2. Combine each book's three independent 2027 loss parameters under Policy Section 2 (`ECL_Pct = PD_Pct * (EAD_Multiple_Pct / 100) * (LGD_Pct / 100)` and `Net_Return_NZD_M = 120.0 * (Pre_ECL_Margin_Pct - ECL_Pct) / 100`): {combine_rank_str}.
3. Allocate the indivisible NZD 120.0 million flagship 2027 expansion to `{winner}` (NZD {w_rec['net_return_nzd_m']:.3f}M, beating runner-up `{order[1]}` at NZD {ru_rec['net_return_nzd_m']:.3f}M by NZD {fig['gap_1_2_nzd_m']:.3f}M, or {fig['gap_over_top2_spread']:.2f}x the top-2 family spread of NZD {fig['top2_max_spread_nzd_m']:.3f}M; note that deferred books `#2` through `#4` cluster closely between NZD {books['HAWK-FOOD']['net_return_nzd_m']:.3f}M and NZD {books['BOPL-HORT']['net_return_nzd_m']:.3f}M well behind `#1`, so the flagship decision turns strictly on `#1 {winner}` and the 18 regional loss schedules). Independence check: dropping Step 1 alone flips the call to `{lat['S1']['winner']}` (NZD {lat['S1']['net'][lat['S1']['winner']]:.3f}M vs `WAIK-DAIRY` NZD {lat['S1']['net']['WAIK-DAIRY']:.3f}M); dropping Step 2 alone flips to `{lat['S2']['winner']}` (NZD {lat['S2']['net'][lat['S2']['winner']]:.3f}M vs `WAIK-DAIRY` NZD {lat['S2']['net']['WAIK-DAIRY']:.3f}M); dropping Step 3 alone flips to `{lat['S3']['winner']}` (NZD {lat['S3']['net'][lat['S3']['winner']]:.3f}M vs `WAIK-DAIRY` NZD {lat['S3']['net']['WAIK-DAIRY']:.3f}M); dropping any two steps flips to `{lat['S1+S2']['winner']}` or `{lat['S1+S3']['winner']}`. Across all {cart['total_combos']:,} Cartesian cross-specification combinations (`14 x 14 x 14`), {cart['flips']} flips occur (thinnest #1-#2 margin NZD {cart['min_gap_nzd_m']:.3f}M), and all six +/-10% single-stream perturbations keep `{winner}` #1.

## Alternative Answers / Paths

Valid routes:
1. **Taker-only Heckman inverse Mills ratio control-function logit (`V_S1_cf_imr_logit`):** Fitting offer acceptance by probit and a taker-only logistic default model with the inverse Mills ratio yields `CANT-LOGI` {vr['V_S1_cf_imr_logit']['s1']['CANT-LOGI']:.2f}% and `WAIK-DAIRY` {vr['V_S1_cf_imr_logit']['s1']['WAIK-DAIRY']:.2f}% PD (`WAIK-DAIRY` net NZD {vr['V_S1_cf_imr_logit']['waik_net_nzd_m']:.3f}M, margin NZD {vr['V_S1_cf_imr_logit']['gap_nzd_m']:.3f}M), selecting `{winner}`.
2. **Taker-only reduced-form quadratic excess-spread logit (`V_S1_rf_quad_logit`):** Regressing taker defaults directly on excess spread and squared excess spread with score, leverage, and book intercepts gives `CANT-LOGI` {vr['V_S1_rf_quad_logit']['s1']['CANT-LOGI']:.2f}% and `WAIK-DAIRY` {vr['V_S1_rf_quad_logit']['s1']['WAIK-DAIRY']:.2f}% PD (`WAIK-DAIRY` net NZD {vr['V_S1_rf_quad_logit']['waik_net_nzd_m']:.3f}M), selecting `{winner}`.
3. **Cubic interaction regression on `(baseline_util_12m, r_sub)` (`V_S2_cubic_inter`):** Replacing the structural Gauss-Hermite model with a full cubic polynomial interaction surface gives `AUCK-TECH` {vr['V_S2_cubic_inter']['s2']['AUCK-TECH']:.2f}% and `WAIK-DAIRY` {vr['V_S2_cubic_inter']['s2']['WAIK-DAIRY']:.2f}% EAD (`WAIK-DAIRY` net NZD {vr['V_S2_cubic_inter']['waik_net_nzd_m']:.3f}M), selecting `{winner}`.
4. **Nonparametric fixed-width uniform 8x4 binned `(baseline_util_12m, r_sub)` surface (`V_S2_nonparam_8x4`):** Averaging realized total obligor EAD inside fixed-width uniform utilization-by-sublimit grid cells (not coarse quantile bins, which pool high-utilization spillover accounts across the threshold) yields `AUCK-TECH` {vr['V_S2_nonparam_8x4']['s2']['AUCK-TECH']:.2f}% and `WAIK-DAIRY` {vr['V_S2_nonparam_8x4']['s2']['WAIK-DAIRY']:.2f}% EAD (`WAIK-DAIRY` net NZD {vr['V_S2_nonparam_8x4']['waik_net_nzd_m']:.3f}M), selecting `{winner}`.
5. **Nonparametric Nelson-Aalen competing-risks cumulative hazard (`V_S3_na_exact`):** Replacing parametric Weibull hazards with exact nonparametric Nelson-Aalen cause-specific increments (with Crown buyout jumps removed) yields `TARA-ENERGY` {vr['V_S3_na_exact']['s3']['TARA-ENERGY']:.2f}% and `WAIK-DAIRY` {vr['V_S3_na_exact']['s3']['WAIK-DAIRY']:.2f}% LGD (`WAIK-DAIRY` net NZD {vr['V_S3_na_exact']['waik_net_nzd_m']:.3f}M), selecting `{winner}`.
6. **Joint nonparametric and reduced-form specification (`V_JOINT_nonparam`):** Combining `V_S1_cf_imr_logit`, `V_S2_nonparam_8x4`, and `V_S3_na_exact` simultaneously yields `WAIK-DAIRY` net NZD {vr['V_JOINT_robust']['waik_net_nzd_m']:.3f}M (margin NZD {vr['V_JOINT_robust']['gap_nzd_m']:.3f}M over #2 `{vr['V_JOINT_robust']['runner_up']}`), confirming `{winner}` across all {cart['total_combos']:,} Cartesian combinations.

Tempting wrong approaches:
1. **Standard Basel raw-rate taker scorecard + historical book combined EAD average + EAD-weighted closed non-buyout workout LGD:** Fitting a taker logistic scorecard on raw `offered_rate_pct` (confounded by the 2021-2025 RBNZ OCR hump and scored at the December 2026 benchmark) puts `CANT-LOGI` PD at {rt['rigorous']['s1']['CANT-LOGI']:.2f}% and `WAIK-DAIRY` at {rt['rigorous']['s1']['WAIK-DAIRY']:.2f}%; taking historical book combined EAD puts `AUCK-TECH` at {rt['rigorous']['s2']['AUCK-TECH']:.2f}% and `WAIK-DAIRY` at {rt['rigorous']['s2']['WAIK-DAIRY']:.2f}%; dropping `CROWN_BUYOUT` rows and taking EAD-weighted closed non-buyout LGD from `historical_book_credit_summary_2020_2026.xlsx` puts `TARA-ENERGY` at {rt['rigorous']['s3']['TARA-ENERGY']:.2f}% and `WAIK-DAIRY` at {rt['rigorous']['s3']['WAIK-DAIRY']:.2f}%. This allocates NZD 120.0 million to `{rt['rigorous']['winner']}` (NZD {rt['rigorous']['net'][rt['rigorous']['winner']]:.3f}M) while ranking `WAIK-DAIRY` last at NZD {rt['rigorous']['net']['WAIK-DAIRY']:.3f}M. It is ruled out by commercial credit standard practice (macro funding rates cannot proxy borrower spread selection, primary overdraft caps force nonlinear sub-facility spillover, and dropping a finite-window competing exit biases residual cure/receivership ratios) and by out-of-time data checks (spread-band PD MAE {fal['f1']['rigorous']:.3f} vs {fal['f1']['golden']:.3f} pp, quadrant EAD MAE {fal['f2']['rigorous']:.3f} vs {fal['f2']['golden']:.3f} pp, time-window receivership share MAE {fal['f3']['rigorous']:.3f} vs {fal['f3']['golden']:.3f} pp; composite {fal['composite']['rigorous']:.2f}x).
2. **Historical summary averages (offered-pool PD + primary-only EAD + all-closed LGD) or additive linear EAD OLS:** Reading EAD-weighted historical book controls directly from `historical_book_credit_summary_2020_2026.xlsx` puts `CANT-LOGI` PD at {rt['direct']['s1']['CANT-LOGI']:.2f}%, `AUCK-TECH` EAD at {rt['direct']['s2']['AUCK-TECH']:.2f}%, and `TARA-ENERGY` all-closed LGD at {ex_dir['s3_ead_wt']['TARA-ENERGY']:.2f}% (`WAIK-DAIRY` {ex_dir['s3_ead_wt']['WAIK-DAIRY']:.2f}%), awarding `AUCK-TECH` at NZD {ex_dir['net']['AUCK-TECH']:.3f}M (unweighted CSV all-closed averages across `sme_workout_resolutions_2020_2026.csv` put `TARA-ENERGY` at {rt['direct']['s3']['TARA-ENERGY']:.2f}% and `WAIK-DAIRY` at {rt['direct']['s3']['WAIK-DAIRY']:.2f}%, awarding `{rt['direct']['winner']}` at NZD {rt['direct']['net'][rt['direct']['winner']]:.3f}M; both ruled out by Policy Section 2 forward scope and out-of-time data checks at composite error {fal['composite']['direct']:.2f}x); similarly, using accurate PD and LGD estimates alongside an additive linear OLS on `(baseline_util_12m, r_sub)` puts `AUCK-TECH` EAD at {rt['cutoff_s2_only']['s2']['AUCK-TECH']:.2f}% (versus {auck['s2_ead_pct']:.2f}%) and still wrongly allocates NZD 120.0 million to `{rt['cutoff_s2_only']['winner']}` (NZD {rt['cutoff_s2_only']['net'][rt['cutoff_s2_only']['winner']]:.3f}M vs `WAIK-DAIRY` NZD {rt['cutoff_s2_only']['net']['WAIK-DAIRY']:.3f}M), ruled out by the 2025-2026 quadrant EAD data check ({fal['f2']['cutoff']:.3f} vs {fal['f2']['golden']:.3f} pp).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body)} chars).")


if __name__ == "__main__":
    write_submission()
