#!/usr/bin/env python3
"""Emit ag_task4/submission.md strictly from generator/figures.json in the 2026-12-07 v6 house style.

Enforced by construction:
- ## Tags block at top (not pasted).
- Zero markdown tables, zero em/en dashes, zero banned filler words, zero Critical Components.
- ## Final Recommendation: sentence 1 is pure call + deferred packages with zero digits; sentence 2 cites
  ONLY single-step figures at identical 2-decimal rounding (zero Combine net figures).
- ## Supplementary Questions: grouped under both golden deliverable files, 3 single-step asks (a.-f.).
- ## Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step refs and
  zero R1-R6 tokens inside any step), each ending on Result:, followed by Combine.
- ## Alternative Answers / Paths: Valid routes: (6 routes) and Tempting wrong approaches: (2 routes).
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

    order = fig["ranked_precincts"]
    pcs = fig["precincts"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    fnd_r = fig["call_funded_ranked"]
    dfd = fig["call_deferred"]
    letters = "abcdef"

    def _fmt_ask(key, band_key):
        lines = []
        for ch, p in zip(letters, order):
            rec = pcs[p]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {p} ({rec['corridor_name']}): AUD {rec[key]:.2f} million per year "
                f"(band AUD {lo:.2f} million to AUD {hi:.2f} million)."
            )
        return "\n".join(lines)

    def _fmt_res(key, band_key):
        parts = []
        for p in order:
            rec = pcs[p]
            lo, hi = rec[band_key]
            parts.append(f"`{p}` AUD {rec[key]:.2f} million (band {lo:.2f} to {hi:.2f})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    redc, spri, wynn = pcs["REDC-PEN"], pcs["SPRI-GRW"], pcs["WYNN-PRT"]
    loga, ipsw, caba = pcs["LOGA-HUB"], pcs["IPSW-COR"], pcs["CABA-INT"]
    p1, p2, p3 = fp["s1"], fp["s2"], fp["s3"]
    b1_tot = fig["step_bands"]["S1"]["PORTFOLIO_TOTAL"]
    b2_tot = fig["step_bands"]["S2"]["PORTFOLIO_TOTAL"]
    b3_tot = fig["step_bands"]["S3"]["PORTFOLIO_TOTAL"]

    combine_str = ", ".join(
        f"`{p}` AUD {pcs[p]['net_value_m']:+.2f} million per year "
        f"(corridor relief AUD {pcs[p]['s1_relief_m']:.2f} million, rebate value AUD {pcs[p]['s2_rebate_m']:+.2f} million, "
        f"drainage renewal AUD {pcs[p]['s3_renewal_m']:.2f} million, capex AUD {pcs[p]['capex_m']:.1f} million, "
        f"margin {pcs[p]['margin_vs_hurdle_m']:+.2f} million)"
        for p in order
    )

    body = f"""## Tags

Domain: Urban & Regional Science (municipal service demand & resource allocation)
Task type: Municipal Service Demand & Resource Allocation
Analysis type: Opportunity Sizing & Decision

## Final Recommendation

Fund `{fnd_r[0]}`, `{fnd_r[1]}`, and `{fnd_r[2]}` on the Moreton Bay Metropolitan Transport and Infrastructure Commission capital slate while deferring `{dfd[0]}`, `{dfd[1]}`, and `{dfd[2]}`. Across the three independent component schedules, the funded corridors preserve strong net traffic relief (`REDC-PEN` AUD {redc['s1_relief_m']:.2f} million, `SPRI-GRW` AUD {spri['s1_relief_m']:.2f} million, `WYNN-PRT` AUD {wynn['s1_relief_m']:.2f} million versus `IPSW-COR` AUD {ipsw['s1_relief_m']:.2f} million), positive voluntary commercial rebate value (`REDC-PEN` AUD {redc['s2_rebate_m']:.2f} million, `SPRI-GRW` AUD {spri['s2_rebate_m']:.2f} million, `WYNN-PRT` AUD {wynn['s2_rebate_m']:.2f} million versus `LOGA-HUB` AUD {loga['s2_rebate_m']:.2f} million), and manageable subsurface drainage renewal cost (`REDC-PEN` AUD {redc['s3_renewal_m']:.2f} million, `SPRI-GRW` AUD {spri['s3_renewal_m']:.2f} million, `WYNN-PRT` AUD {wynn['s3_renewal_m']:.2f} million versus `CABA-INT` AUD {caba['s3_renewal_m']:.2f} million).

## Supplementary Questions

### mbmtic_2027_capital_slate_model.xlsx

Linked seven-tab capital appraisal workbook connecting independent corridor schedules for net corridor travel-time relief, voluntary commercial mobility rebate economic value, and expected subsurface stormwater culvert renewal cost into the ranked 2027 funding slate, hurdle comparison chart, {fig['n_step_variants']}-variant sensitivity battery, and out-of-time falsification diagnostics.

1. **Projected 2027 net corridor travel-time relief (AUD millions per year) across all six precincts (six-precinct total AUD {fig['step1_total_m']:.2f} million per year, band AUD {b1_tot[0]:.2f} million to AUD {b1_tot[1]:.2f} million):**
{_fmt_ask('s1_relief_m', 's1_band')}

2. **Projected 2027 voluntary commercial mobility rebate economic value (AUD millions per year) across all six precincts (six-precinct total AUD {fig['step2_total_m']:.2f} million per year, band AUD {b2_tot[0]:.2f} million to AUD {b2_tot[1]:.2f} million):**
{_fmt_ask('s2_rebate_m', 's2_band')}

3. **Expected 2027 subsurface stormwater culvert renewal cost (AUD millions per year) across all six precincts (six-precinct total AUD {fig['step3_total_m']:.2f} million per year, band AUD {b3_tot[0]:.2f} million to AUD {b3_tot[1]:.2f} million):**
{_fmt_ask('s3_renewal_m', 's3_band')}

### mbmtic_2027_capital_slate_deck.pptx

Six-slide board presentation opening on the funded corridor packages (`REDC-PEN`, `SPRI-GRW`, and `WYNN-PRT` at AUD {fig['funded_total_capex_m']:.1f} million within the AUD 190 million cap) with all six packages' projected 2027 corridor relief, commercial rebate value, and subsurface drainage renewal figures, hurdle comparison chart, and cross-specification robustness summary.

## Step-by-Step

### Independent step 1: Net 2027 corridor and adjacent local feeder travel-time relief

1. Load `capital_upgrade_proposals_2027.xlsx` (`Capital_Proposals_2027`) and filter strictly on `status = PROPOSED_2027` to retain the {ctrl['active_precincts']} eligible packages while excluding {ctrl['drafts_dropped_proposals']} superseded `DRAFT_2026` proposals per `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Section 1.1; set aside the three municipal overhead distractors (`brisbane_depot_solar_sustainability_2026.pdf`, `seq_ferry_terminal_ticketing_2026.csv`, and `council_street_lighting_maintenance_2026.xlsx`) per Section 1.2.
2. Load `corridor_link_travel_times_2023_2026.csv` ({ctrl['s1_raw_rows']:,} raw link-week rows), remove {ctrl['s1_dups_dropped']:,} exact duplicate `obs_id` export replays to retain {ctrl['s1_clean_rows']:,} unique weekly observations across {fig['s1_n_links']} links and {fig['s1_n_weeks']} weeks, standardize {ctrl['s1_slash_dates']:,} Australian slash (`DD/MM/YYYY`) dates, and map {ctrl['s1_legacy_mapped']:,} pre-2025 legacy shire codes (`SEQ-P1` through `SEQ-P6`) via `precinct_code_crosswalk.csv`. Join `road_network_adjacency_2026.csv` and `signal_priority_rollout_log_2023_2026.csv` to link each arterial with its paired adjacent local feeder, distant non-adjacent regional control links, capacities, free-flow speeds, and pilot activation weeks.
3. Estimate arterial transit-priority travel-time savings with two-way link-and-week fixed-effects difference-in-differences comparing `ARTERIAL` links strictly against `DISTANT_ART` controls (giving {p1['art_save_min_km']:.3f} min/km saved, rather than {p1['art_save_sutva_min_km']:.3f} min/km when `ARTERIAL + ADJACENT_FEEDER + DISTANT_ART` are pooled and adjacent feeders contaminate the control group), and estimate through-traffic diversion from activated arterials onto paired `ADJACENT_FEEDER` links against `DISTANT_FEED` controls (diversion share {fig['s1_theta_divert_pct']:.2f}% of arterial pre-upgrade flow). Fit the two-way fixed-effects Bureau of Public Roads (BPR) volume-capacity delay curve (`t0 * alpha * (V/C)^gamma`) on the feeder panel by nonlinear least squares, recovering `alpha = {p1['bpr_alpha']:.3f}` and `gamma = {p1['bpr_gamma']:.2f}`.
4. Project 2027 arterial commuter savings minus extra peak person-hours incurred by all post-diversion vehicle occupants on paired adjacent feeders at AUD 32.00 per person-hour across 500 annual weekday peak hours and 1.24 persons per local-street vehicle per `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Section 2.1: `IPSW-COR` local feeders jump from average `V/C` {ipsw['s1_vc_pre']:.2f} to {ipsw['s1_vc_post']:.2f}, erasing AUD {ipsw['s1_feeder_penalty_m']:.2f} million of its AUD {ipsw['s1_art_gross_m']:.2f} million arterial savings (net AUD {ipsw['s1_relief_m']:.2f} million), whereas wide-capacity `REDC-PEN` feeders move from {redc['s1_vc_pre']:.2f} to {redc['s1_vc_post']:.2f} (net AUD {redc['s1_relief_m']:.2f} million). By contrast, ignoring spillover leaves `IPSW-COR` at AUD {rt['direct']['s1']['IPSW-COR']:.2f} million, fitting linear feeder spillover yields AUD {rt['rigorous']['s1']['IPSW-COR']:.2f} million, and applying a uniform {fig['s1_over_haircut_pct']}% spillover haircut crushes `REDC-PEN` to AUD {rt['over_S1']['s1']['REDC-PEN']:.2f} million. Validate out-of-time by training on 2023-2025 weeks and predicting held-out 2026 treated high-load adjacent feeder delay shifts relative to untreated baseline (`V/C >= {fig['s1_f1_vc_thresh']:.2f}`, F1 MAE {fal['f1']['golden']:.3f} min/km versus {fal['f1']['rigorous']:.3f} linear, {fal['f1']['direct']:.3f} zero-spillover, and {fal['f1']['over']:.3f} flat-multiplier).

Result: Projected 2027 net corridor travel-time relief is {_fmt_res('s1_relief_m', 's1_band')} (six-precinct total AUD {fig['step1_total_m']:.2f} million, band {b1_tot[0]:.2f} to {b1_tot[1]:.2f}).

### Independent step 2: Net 2027 voluntary commercial mobility rebate economic value

1. Load `commercial_mobility_rebate_pilot_2024_2026.csv` ({ctrl['s2_raw_rows']:,} raw parcel-wave rows), remove {ctrl['s2_dups_dropped']:,} exact `record_id` replays to keep {ctrl['s2_clean_rows']:,} unique observations across {fig['s2_n_parcels']:,} commercial parcels and six semi-annual waves, standardize {ctrl['s2_slash_dates']:,} Australian slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 `SEQ-P1` through `SEQ-P6` codes via `precinct_code_crosswalk.csv`. Load `precinct_rebate_schedule_2027.xlsx` (`Precinct_Rebate_Terms` and `Parcel_Employment_2027`), retaining the 6 `PROPOSED_2027` schedules while excluding {ctrl['drafts_dropped_rebates']} superseded `DRAFT_2026` rows.
2. Estimate the first-stage voluntary employer enrollment propensity score `p(Z, X)` on positive trial rebate tiers (`assigned_trial_rebate_aud > 0`, setting `p = 0` at `Z = 0`) using a probit model in trial rebate amount (in AUD thousands), distance to rail station, and commercial sector indicators.
3. Estimate the causal cumulative trip-reduction curve `K(p)` via Local Instrumental Variables (regressing annualized peak car trips per employee on rail distance, half-year indicator, commercial sector dummies, and `-K(p_hat) = -(b1 * p_hat + b2 * p_hat^2)`), recovering `b1 = {p2['poly2_b1']:.2f}` and `b2 = {p2['poly2_b2']:.2f}` trips per employee per year (exponential-MTE profile likelihood confirms initial MTE {p2['exp_mte_A']:.1f} decaying at rate {p2['exp_mte_lam']:.2f}). Positive selection on unobserved car dependence makes observational covariate-adjusted OLS read {p2['obs_ols_eff']:.1f} trips per employee (raw enrollment difference {p2['raw_diff_eff']:.1f}), while constant-effect linear 2SLS pools across all tiers at {p2['linear_2sls_late']:.1f} trips per employee.
4. Score every 2027 commercial parcel in `Parcel_Employment_2027` at its precinct's proposed 2027 rebate and compute `sum_i fte_i * (24.00 * K(p_i) - p_i * R_k)` per `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Section 2.2: `LOGA-HUB` (`R = AUD 1,760`, {loga['s2_takeup_pct']:.1f}% take-up) pays AUD {loga['s2_rebate_outlay_m']:.2f} million in rebates for AUD {loga['s2_gross_trip_val_m']:.2f} million of causal trip value (net AUD {loga['s2_rebate_m']:+.2f} million versus +AUD {rt['rigorous']['s2']['LOGA-HUB']:.2f} million observational OLS), whereas `WYNN-PRT` (`R = AUD 400`, {wynn['s2_takeup_pct']:.1f}% take-up) captures high-MTE compliers for AUD {wynn['s2_rebate_m']:+.2f} million (versus only +AUD {rt['over_S2']['s2']['WYNN-PRT']:.2f} million under constant-effect linear 2SLS). Validate out-of-time by fitting on 2024-2025 waves and predicting held-out 2026 randomized rebate-tier ITT trip reductions relative to the zero-rebate control arm across all five positive tiers (F2 MAE {fal['f2']['golden']:.2f} trips/emp versus {fal['f2']['rigorous']:.2f} OLS, {fal['f2']['direct']:.2f} raw diff, and {fal['f2']['over']:.2f} linear 2SLS).

Result: Projected 2027 net voluntary commercial mobility rebate economic value is {_fmt_res('s2_rebate_m', 's2_band')} (six-precinct total AUD {fig['step2_total_m']:.2f} million, band {b2_tot[0]:.2f} to {b2_tot[1]:.2f}).

### Independent step 3: Expected 2027 subsurface stormwater culvert renewal cost

1. Load `subsurface_culvert_register_2026.csv` ({ctrl['s3_culverts']:,} culverts: {ctrl['s3_active_intact']:,} `ACTIVE_INTACT` and {ctrl['s3_failed_historical']:,} `DECOMMISSIONED_FAILED` as of 31 December 2026) and join one-to-one on `culvert_id` to `cadastral_construction_archive_1997_2026.csv` to recover each culvert's true physical `original_install_date` alongside its `cmms_entry_date` (`2021-01-01` for pre-merger survivors or commissioning date post-2021).
2. Load `culvert_cctv_inspection_log_2021_2026.csv` ({ctrl['s3_cctv_raw_rows']:,} raw inspection rows), drop {ctrl['s3_cctv_dups_dropped']:,} exact `inspection_id` replays to keep {ctrl['s3_cctv_clean_rows']:,} unique inspections, standardize {ctrl['s3_cctv_slash_dates']:,} Australian slash dates, and map {ctrl['s3_cctv_legacy_mapped']:,} pre-2025 `SEQ-P1` through `SEQ-P6` codes. For each culvert, derive its left-truncation entry age `A_entry = max(0, cmms_entry_date - original_install_date)` and its CCTV inspection age interval `(A_L, A_R]` (where `A_L` is the last `INTACT` age or `A_entry`, and `A_R` is the `FAILED_COLLAPSE_RISK` age for failed assets or last `INTACT` age for right-censored assets).
3. Maximize the left-truncated, interval-censored soil-stratified Weibull AFT log-likelihood `sum [I_fail * log((S(A_L) - S(A_R)) / S(A_entry)) + (1 - I_fail) * log(S(A_R) / S(A_entry))]` across the three soil corrosion zones, recovering wear-out shape `k = {p3['weib_k']:.2f}` and scale parameters `eta = {p3['eta_coastal']:.2f}` years for `COASTAL_SULFATE`, `{p3['eta_clay']:.2f}` years for `ALLUVIAL_CLAY`, and `{p3['eta_inland']:.2f}` years for `INLAND_SANDSTONE`. Omitting `S(A_entry)` in a separate-shape per-zone right-censored Weibull biases the coastal scale to {p3['rc_eta_coastal']:.2f} years, understating `CABA-INT` renewal cost at AUD {rt['rigorous']['s3']['CABA-INT']:.2f} million (while pooling soil zones with left-truncation puts `CABA-INT` at AUD {rt['ofs_S3']['s3']['CABA-INT']:.2f} million, pooled-soil CMMS-entry-age survival gives AUD {rt['direct']['s3']['CABA-INT']:.2f} million, and applying coastal hazard uniformly pushes greenfield `SPRI-GRW` up to AUD {rt['over_S3']['s3']['SPRI-GRW']:.2f} million).
4. Compute each active intact culvert's start-of-2027 physical age `age_2027 = (2027-01-01 - original_install_date) / 365.25`, evaluate its 2027 conditional failure probability `1 - S(age_2027 + 1) / S(age_2027)` times `replacement_cost_aud` summed by precinct per `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Section 2.3, and validate out-of-time by training on 2021-2024 CCTV history and predicting 2-year (2025-2026) observed cumulative failure percentages across soil-by-age (`>= 15` vs `< 15` years at start of 2025) cells (F3 MAE {fal['f3']['golden']:.2f} pp versus {fal['f3']['rigorous']:.2f} pp right-censored without left-truncation, {fal['f3']['ofs']:.2f} pp pooled-soil LT, {fal['f3']['direct']:.2f} pp CMMS-entry age, and {fal['f3']['over']:.2f} pp uniform coastal).

Result: Expected 2027 subsurface stormwater culvert renewal costs are {_fmt_res('s3_renewal_m', 's3_band')} (six-precinct total AUD {fig['step3_total_m']:.2f} million, band {b3_tot[0]:.2f} to {b3_tot[1]:.2f}).

### Combine

Combine each precinct's three independent annual schedules using unrounded floating-point arithmetic per `MBMTIC_Capital_Appraisal_Standard_2027.pdf` Section 2 (`Net = Step1_Relief + Step2_Rebate - Step3_Renewal`), screen against the inclusive AUD 17.00 million per year viability floor, and fund eligible packages descending inside the hard AUD 190 million budget cap: {combine_str}. Exactly three packages (`REDC-PEN`, `SPRI-GRW`, and `WYNN-PRT`) clear AUD 17.00 million per year by at least +AUD {fig['min_clearance_m']:.2f} million and fit inside the budget envelope at AUD {fig['funded_total_capex_m']:.1f} million (leaving AUD {fig['funded_remaining_cap_m']:.1f} million unspent headroom); the three deferred packages (`LOGA-HUB`, `IPSW-COR`, and `CABA-INT`) all sit at least AUD {fig['min_defer_clearance_m']:.2f} million below floor. Across all {cart['n_combos']:,} Cartesian combinations of the 14 Step 1, 16 Step 2, and 14 Step 3 blind estimators, {cart['n_flips']} flip the funded slate (minimum Cartesian margin AUD {cart['min_margin_m']:.2f} million per year).

## Alternative Answers / Paths

Valid routes:
- Cubic B-spline in feeder volume-capacity ratio for Step 1 (`V_S1_cubic_spline`, matching natural cubic spline and precinct-specific DiD within the Step 1 band): places `IPSW-COR` at AUD {vr['V_S1_cubic_spline']['s1']['IPSW-COR']:.2f} million and `REDC-PEN` at AUD {vr['V_S1_cubic_spline']['s1']['REDC-PEN']:.2f} million, funding the exact same slate (`REDC-PEN`, `SPRI-GRW`, `WYNN-PRT`).
- Huber-robust nonlinear BPR regression for Step 1 (`V_S1_bpr_huber`): places `IPSW-COR` at AUD {vr['V_S1_bpr_huber']['s1']['IPSW-COR']:.2f} million and `REDC-PEN` at AUD {vr['V_S1_bpr_huber']['s1']['REDC-PEN']:.2f} million, keeping the exact same funded slate.
- Heckman bivariate-normal selection Local IV for Step 2 (`V_S2_heckman_norm`): places `LOGA-HUB` at AUD {vr['V_S2_heckman_norm']['s2']['LOGA-HUB']:+.2f} million and `WYNN-PRT` at AUD {vr['V_S2_heckman_norm']['s2']['WYNN-PRT']:+.2f} million, keeping the exact same funded slate.
- Exponential-MTE profile-likelihood Local IV and nonparametric six-tier ITT interpolation for Step 2 (`V_S2_liv_exp_mte`, `V_S2_binned_itt`, alongside direct heterogeneous six-tier ITT and random-forest reduced-form estimators inside the Step 2 band): place `LOGA-HUB` at AUD {vr['V_S2_liv_exp_mte']['s2']['LOGA-HUB']:+.2f} million to AUD {vr['V_S2_binned_itt']['s2']['LOGA-HUB']:+.2f} million and `WYNN-PRT` at AUD {vr['V_S2_liv_exp_mte']['s2']['WYNN-PRT']:+.2f} million to AUD {vr['V_S2_binned_itt']['s2']['WYNN-PRT']:+.2f} million, keeping the exact same funded slate.
- Soil-stratified Gamma left-truncated interval-censored survival for Step 3 (`V_S3_gamma_strat_lt_ic`): places `CABA-INT` at AUD {vr['V_S3_gamma_strat_lt_ic']['s3']['CABA-INT']:.2f} million and `SPRI-GRW` at AUD {vr['V_S3_gamma_strat_lt_ic']['s3']['SPRI-GRW']:.2f} million, keeping the exact same funded slate.
- Five-knot data-driven quantile piecewise-constant left-truncated hazard for Step 3 (`V_S3_pw5_lt_ic`, matching the joint robust corner `V_JOINT_robust` across all {cart['n_combos']:,} Cartesian combinations with zero flips): places `CABA-INT` at AUD {vr['V_S3_pw5_lt_ic']['s3']['CABA-INT']:.2f} million and `SPRI-GRW` at AUD {vr['V_S3_pw5_lt_ic']['s3']['SPRI-GRW']:.2f} million, funding `REDC-PEN`, `SPRI-GRW`, and `WYNN-PRT`.

Tempting wrong approaches:
- Standard rigorous workflow using two-way FE linear feeder spillover (Step 1), covariate-adjusted observational OLS on commercial rebate parcels (Step 2), and soil-stratified right-censored Weibull survival with true cadastral install dates and CCTV intervals omitting pre-2021 CMMS left-truncation (Step 3): places all six corridors above AUD 17.00 million per year (`LOGA-HUB` AUD {rt['rigorous']['net']['LOGA-HUB']:.2f} million, `IPSW-COR` AUD {rt['rigorous']['net']['IPSW-COR']:.2f} million, `CABA-INT` AUD {rt['rigorous']['net']['CABA-INT']:.2f} million) and allocates the capital cap to `{', '.join(rt['rigorous']['funded_ranked'])}`, ruled out by composite out-of-time falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.3f} vs {fal['f1']['golden']:.3f} min/km, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f} trips/emp, `F3` {fal['f3']['rigorous']:.2f} vs {fal['f3']['golden']:.2f} pp).
- Over-simplified corrections applying a flat {fig['s1_over_haircut_pct']}% spillover haircut (Step 1), constant-effect linear 2SLS across rebate tiers (Step 2), and uniform-coastal left-truncated survival (Step 3): falsely drop `REDC-PEN` (AUD {rt['over_S1']['net']['REDC-PEN']:.2f} million under Step 1 flat haircut), `WYNN-PRT` (AUD {rt['over_S2']['net']['WYNN-PRT']:.2f} million under Step 2 linear 2SLS, and AUD {rt['over_S3']['net']['WYNN-PRT']:.2f} million under Step 3 uniform coastal hazard while slashing `SPRI-GRW` to AUD {rt['over_S3']['net']['SPRI-GRW']:.2f} million), ruled out by composite out-of-time falsification F1-F3 ({fal['composite']['over']:.2f}x versus 1.00x golden).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
