#!/usr/bin/env python3
"""Emit ag_task12/submission.md strictly from generator/figures.json in the 2026-12-07 house style.

Enforced by construction:
- ## Tags block at top (not pasted).
- Zero markdown tables, zero em/en dashes, zero banned filler words.
- ## Final Recommendation: sentence 1 is pure call + rejected options with zero digits; sentence 2 cites
  ONLY single-step result figures at identical rounding (zero Combine surplus figures).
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

    order = fig["ranked_regions"]
    regs = fig["regions"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    lat = fig["lattice"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    qual = fig["call_qualifying_ranked"]
    ret = fig["call_retained"]

    letters = "abcdef"

    def _fmt_ask(key, band_key, unit):
        lines = []
        for ch, rc in zip(letters, order):
            rec = regs[rc]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {rc} ({rec['jurisdiction_name']}): {rec[key]:.2f}{unit} (band {lo:.2f}{unit} to {hi:.2f}{unit})."
            )
        return "\n".join(lines)

    def _fmt_res(key, band_key, unit):
        parts = []
        for rc in order:
            rec = regs[rc]
            lo, hi = rec[band_key]
            parts.append(f"`{rc}` {rec[key]:.2f}{unit} (band {lo:.2f}{unit} to {hi:.2f}{unit})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    bord = regs["BORD-NAQ"]
    lyon = regs["LYON-ARA"]
    toul = regs["TOUL-OCC"]
    nant = regs["NANT-PDL"]
    stra = regs["STRA-GES"]
    lill = regs["LILL-HDF"]

    p1_lyon = fp["s1"]["LYON-ARA"]
    p1_lill = fp["s1"]["LILL-HDF"]
    s1_sev = fp["s1_sev"]
    p2_stra = fp["s2"]["STRA-GES"]
    p2_bord = fp["s2"]["BORD-NAQ"]
    s3_m = fp["s3"]["post_multipliers"]
    s3_nat = fp["s3"]["nat_by_fy"]
    s3_nant = fp["s3"]["nant_by_fy"]

    combine_str = ", ".join(
        f"`{rc}` EUR {regs[rc]['net_surplus_eur_m']:+.3f}M (flow EUR {regs[rc]['comp1_restruct_eur_m']:+.3f}M, "
        f"plan EUR {regs[rc]['comp2_plan_eur_m']:+.3f}M, enforcement cost EUR {regs[rc]['comp3_enf_eur_m']:.3f}M)"
        for rc in order
    )

    body = f"""## Tags

Domain: Banking, Credit & Financial Risk (collections and recovery)
Task type: Collections & Recovery
Analysis type: Opportunity Sizing & Decision Support

## Final Recommendation

Convert three regional SME default portfolios (`{qual[0]}`, `{qual[1]}`, and `{qual[2]}`) to Valois Credit Recouvrement in-house workout servicing while retaining external debt collection agency servicing on `{ret[0]}`, `{ret[1]}`, and `{ret[2]}`. Across the three independent regional servicing models, the three converted portfolios post strong consensual restructuring recovery lifts (`BORD-NAQ` {bord['s1_lift_pp']:.2f} pp, `LYON-ARA` {lyon['s1_lift_pp']:.2f} pp, `TOUL-OCC` {toul['s1_lift_pp']:.2f} pp versus `LILL-HDF` {lill['s1_lift_pp']:.2f} pp), durable active payment-plan collection yields (`BORD-NAQ` {bord['s2_yield_pct']:.2f}%, `LYON-ARA` {lyon['s2_yield_pct']:.2f}%, `TOUL-OCC` {toul['s2_yield_pct']:.2f}% versus `STRA-GES` {stra['s2_yield_pct']:.2f}%), and low post-reform judicial enforcement cost rates (`BORD-NAQ` {bord['s3_cost_pct']:.2f}%, `LYON-ARA` {lyon['s3_cost_pct']:.2f}%, `TOUL-OCC` {toul['s3_cost_pct']:.2f}% versus `NANT-PDL` {nant['s3_cost_pct']:.2f}%).

## Supplementary Questions

### valois_mandate_conversion_2027.xlsx

Linked seven-tab valuation workbook connecting independent regional schedules for consensual restructuring recovery lift, active payment-plan collection yield, and direct judicial enforcement cost rate into the 2027 regional mandate conversion bridge and sensitivity tables.

1. **Projected 2027 consensual restructuring 24-month recovery lift (percentage points of defaulted principal) across all six regional portfolios:**
{_fmt_ask('s1_lift_pp', 's1_band', ' pp')}

2. **Projected 2027 active payment-plan realizable collection yield (% of scheduled 2027 principal) across all six regional portfolios:**
{_fmt_ask('s2_yield_pct', 's2_band', '%')}

3. **Projected 2027 principal-weighted direct judicial and bailiff enforcement cost rate (% of defaulted principal) across all six regional portfolios:**
{_fmt_ask('s3_cost_pct', 's3_band', '%')}

### valois_conversion_schedule_2027.csv

Six-row regional mandate conversion schedule ordered by descending net conversion surplus carrying each jurisdiction's conversion call, three headline model rates with bands, DCA benchmark, and projected 2027 net conversion surplus.

## Step-by-Step

### Independent step 1: 2027 consensual restructuring 24-month recovery lift

1. Load `sme_workout_outcomes_2021_2026.csv` ({ctrl['s1_raw_rows']:,} raw rows), deduplicate {ctrl['s1_dups_dropped']:,} exact `workout_account_id` extract replays to keep {ctrl['s1_clean_rows']:,} unique defaulted SME accounts ({ctrl['s1_restructured']:,} on `CONSENSUAL_RESTRUCTURING`), trim incidental whitespace, parse `EUR` / comma currency strings, and map {ctrl['s1_legacy_mapped']:,} pre-2023 legacy branch aliases via the `Regional_Crosswalk` sheet of `mandate_conversion_schedule_2027.xlsx` per `Valois_Collections_Operations_Manual_2026.pdf` Sections 1.2 and 1.3.
2. Join `restructuring_committee_dockets_2021_2026.csv` ({ctrl['s1_dockets_raw']:,} raw rows; {ctrl['s1_dockets_dups']:,} duplicate `docket_id` rows removed; {ctrl['s1_dockets_nonapproved']:,} `REJECTED` and `WITHDRAWN` dockets filtered out) strictly on `decision_status = APPROVED` ({ctrl['s1_dockets_approved']:,} dockets matching approved workouts 1-to-1) to recover each restructured account's exact `committee_date` elapsed approval time (median {p1_lyon['median_enroll_m']:.2f} months in `LYON-ARA` and {p1_lill['median_enroll_m']:.2f} months in `LILL-HDF`).
3. Split each account's 24-month post-default observation interval at `committee_date` so pre-approval waiting time contributes person-time to standard collection (`Z(t) = 0`) and post-approval time contributes to consensual restructuring (`Z(t) = 1`), and fit regional 1-month time-varying piecewise-exponential cause-specific hazards for `CURED` and `WRITTEN_OFF` adjusting for standardized `bureau_score` and `collateral_ratio` (`LYON-ARA` cure HR {p1_lyon['hr_cure']:.3f}, write-off HR {p1_lyon['hr_wo']:.3f}; `LILL-HDF` cure HR {p1_lill['hr_cure']:.3f}, write-off HR {p1_lill['hr_wo']:.3f}). By contrast, static covariate-balanced AIPW on `workout_track` absorbs early self-cures ({p1_lyon['early_cure_share_pct']:.2f}% under 4 months in `LYON-ARA`) and early write-offs ({p1_lill['early_wo_share_pct']:.2f}% under 4 months in `LILL-HDF`) into immortal pre-approval waiting time, filing `LYON-ARA` at {rt['rigorous']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['rigorous']['s1']['LILL-HDF']:.2f} pp (raw static averages {rt['direct']['s1']['LYON-ARA']:.2f} pp and {rt['direct']['s1']['LILL-HDF']:.2f} pp; dropping exits under 3 months {rt['ofs_S1']['s1']['LYON-ARA']:.2f} pp and {rt['ofs_S1']['s1']['LILL-HDF']:.2f} pp), all ruled out on held-out 2024-2025 active-risk-set exits between months 2 and 18 (active-risk-set MAE {fal['f1']['rigorous']:.3f} pp for static AIPW, {fal['f1']['direct']:.3f} pp direct, {fal['f1']['ofs']:.3f} pp 3-month drop versus {fal['f1']['golden']:.3f} pp for time-varying PWE).
4. Integrate each account's counterfactual 24-month cumulative cure, write-off, and open-at-24-month probabilities under `Z = 1` versus `Z = 0` weighted by empirical collateral-adjusted conditional recovery severities (baseline `CURED` {s1_sev['cure_base_pct']:.2f}%, `WRITTEN_OFF` {s1_sev['wo_base_pct']:.2f}%, `OPEN` at month 24 {s1_sev['open_24m_base_pct']:.2f}% per `Valois_2027_Mandate_Conversion_Charter.pdf` Section 2.1) and average across each region's defaulted SME population.

Result: Projected 2027 consensual restructuring 24-month recovery lifts are {_fmt_res('s1_lift_pp', 's1_band', ' pp')}.

### Independent step 2: 2027 active payment-plan realizable collection yield

1. Load `active_arrangement_payments_2024_2026.csv` ({ctrl['s2_pay_raw']:,} raw monthly rows), deduplicate {ctrl['s2_pay_dups']:,} exact `payment_id` replay rows to keep {ctrl['s2_pay_clean']:,} monthly payment observations across {ctrl['s2_active_dec26']:,} installment plans active on 31 December 2026, and fit the active-survivor monthly paying ratio (`cash_collected_eur / scheduled_installment_eur`) on regional intercept, elapsed plan age, borrower tier (`TIER_A`, `TIER_B`, `TIER_C`), and calendar-month seasonality.
2. Load `arrangement_origination_register_2021_2026.csv` ({ctrl['s2_orig_raw']:,} raw rows; {ctrl['s2_orig_dups']:,} duplicate `arrangement_plan_id` rows removed to keep {ctrl['s2_orig_clean']:,} permanent historical originations; {ctrl['s2_orig_legacy_mapped']:,} legacy branch aliases mapped via `Regional_Crosswalk`), and exclude the {ctrl['s2_matured']:,} naturally matured paid-off plans whose `origination_date + plan_tenor_months <= 2026-12-31` per `Valois_Collections_Operations_Manual_2026.pdf` Section 2.1, isolating the {ctrl['s2_unmatured']:,} unmatured origination risk set (`BORD-NAQ` {p2_bord['unmatured_n']:,} unmatured vs {p2_bord['matured_n']:,} matured; `STRA-GES` {p2_stra['unmatured_n']:,} unmatured vs {p2_stra['matured_n']:,} matured).
3. Fit regional tier-specific Weibull current-status survival curves `S(a | region, tier)` on whether each unmatured plan remains active on 31 December 2026 (`STRA-GES` `k = {p2_stra['weibull_k']:.3f}`, scale `{p2_stra['weibull_lam_m']:.2f}` months, unmatured survival {p2_stra['unmatured_survival_pct']:.2f}%; `BORD-NAQ` `k = {p2_bord['weibull_k']:.3f}`, scale `{p2_bord['weibull_lam_m']:.2f}` months, unmatured survival {p2_bord['unmatured_survival_pct']:.2f}%). By contrast, projecting the live survivor payment-ratio curve with zero 2027 breakage files `STRA-GES` at {rt['rigorous']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` at {rt['rigorous']['s2']['BORD-NAQ']:.2f}% (live tape mean {rt['direct']['s2']['STRA-GES']:.2f}% and {rt['direct']['s2']['BORD-NAQ']:.2f}%), while taking raw `active / all originated` without removing matured plans crushes `BORD-NAQ` to {rt['ofs_S2']['s2']['BORD-NAQ']:.2f}% (`raw active / all` {p2_bord['raw_active_over_all_pct']:.2f}%). Held-out even-month unmatured survival across four age bins (`0-12`, `12-24`, `24-36`, `36-60` months) rules out every shortcut (MAE {fal['f2']['rigorous']:.3f} pp zero-breakage, {fal['f2']['ofs']:.3f} pp raw active/all, {fal['f2']['cutoff']:.3f} pp national pooled breakage versus {fal['f2']['golden']:.3f} pp regional current-status Weibull).
4. Project each active December 2026 plan over its remaining 2027 contractual tenor months `u = 1..min(12, ceil(tenor - age_0))`, multiplying scheduled installment by conditional survival `S(age_0 + u - 0.5 | tier) / S(age_0 | tier)` and expected monthly paying ratio, and divide total projected 2027 cash by total scheduled 2027 installments per `Valois_2027_Mandate_Conversion_Charter.pdf` Section 2.2.

Result: Projected 2027 active payment-plan realizable collection yields are {_fmt_res('s2_yield_pct', 's2_band', '%')}.

### Independent step 3: 2027 direct judicial and bailiff enforcement cost rate

1. Load `judicial_enforcement_costs_2021_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows), deduplicate {ctrl['s3_dups_dropped']:,} exact `litigation_case_id` replays to retain {ctrl['s3_clean_rows']:,} unique enforcement cases ({ctrl['s3_closed']:,} `CLOSED` with finalized disbursements and {ctrl['s3_open']:,} `IN_LITIGATION` carrying interim progress advances only per `Valois_Collections_Operations_Manual_2026.pdf` Section 3.2), and map {ctrl['s3_legacy_mapped']:,} pre-2023 legacy branch aliases through `Regional_Crosswalk`.
2. Align each case's `filing_date` against the regional commercial-tribunal `TARIFF_SCHEDULE_UPDATE` circular effective dates in `regional_court_registry_log_2021_2026.csv` ({ctrl['s3_registry_notices']} notices: `TOUL-OCC` `2025-08-01`, `BORD-NAQ` / `LYON-ARA` / `LILL-HDF` / `NANT-PDL` `2025-09-01`, `STRA-GES` `2025-10-01`) per Operations Manual Section 3.1 ("tariffs follow the regional schedule in effect on the case filing date"), identifying {ctrl['s3_post_closed']:,} closed post-reform filings across all six regions.
3. Fit a Gamma log-link GLM on finalized closed cases modeling `billed_legal_cost_eur / (principal_eur_k * 1000)` on `case_type` (`ORDER_TO_PAY`, `ASSET_SEIZURE`, `CONTESTED_COURT`), `85 / principal_eur_k` interacted with `case_type`, `collateral_status`, regional base effects, and `region x post_reform` filing-date shifts (recovering fitted regional tariff multipliers `TOUL-OCC` {s3_m['TOUL-OCC']:.3f}x, `BORD-NAQ` {s3_m['BORD-NAQ']:.3f}x, `LYON-ARA` {s3_m['LYON-ARA']:.3f}x versus `LILL-HDF` {s3_m['LILL-HDF']:.3f}x, `STRA-GES` {s3_m['STRA-GES']:.3f}x, `NANT-PDL` {s3_m['NANT-PDL']:.3f}x). By contrast, national closed cost averages trended downward across filing years ({s3_nat['2021']:.2f}% in 2021 to {s3_nat['2026']:.2f}% in 2026) and raw `NANT-PDL` closed averages appeared muted ({s3_nant['2021']:.2f}% in 2021 to {s3_nant['2026']:.2f}% in 2026) because slow `CONTESTED_COURT` filings remained open in December 2026, causing a pooled 2021-2026 Gamma GLM with global year trend to file `TOUL-OCC` at {rt['rigorous']['s3']['TOUL-OCC']:.2f}% and `NANT-PDL` at {rt['rigorous']['s3']['NANT-PDL']:.2f}% (raw 2021-2026 mean {rt['direct']['s3']['TOUL-OCC']:.2f}% and {rt['direct']['s3']['NANT-PDL']:.2f}%; raw 2026 closed-year mean {rt['ofs_S3']['s3']['TOUL-OCC']:.2f}% and {rt['ofs_S3']['s3']['NANT-PDL']:.2f}%; unstratified post-reform closed mean {rt['cutoff_s3_only']['s3']['TOUL-OCC']:.2f}% and {rt['cutoff_s3_only']['s3']['NANT-PDL']:.2f}%). Held-out 2026 closed filings evaluated by `(region, case_type)` rule out every alternative (MAE {fal['f3']['rigorous']:.3f} pp pooled GLM, {fal['f3']['direct']:.3f} pp raw mean, {fal['f3']['ofs']:.3f} pp 2026 closed-year, {fal['f3']['cutoff']:.3f} pp unstratified post-reform versus {fal['f3']['golden']:.3f} pp post-reform stratified GLM).
4. Score all {ctrl['s3_target_cases']:,} projected 2027 enforcement cases in `target_2027_enforcement_roster.csv` under `post_reform = 1` and compute each region's principal-weighted average enforcement cost rate per `Valois_2027_Mandate_Conversion_Charter.pdf` Section 2.3.

Result: Projected 2027 principal-weighted direct judicial and bailiff enforcement cost rates are {_fmt_res('s3_cost_pct', 's3_band', '%')}.

### Combine: 2027 regional SME workout mandate conversion decision

1. Filter `mandate_conversion_schedule_2027.xlsx` to `schedule_status = BINDING_2027` ({ctrl['active_regions']} binding regional mandates, dropping {ctrl['drafts_dropped']} superseded `DRAFT_2026` rows) and exclude all three corporate and context files (`paris_headquarters_it_licensing_budget_2027.xlsx`, `france_banque_sme_insolvency_index_2019_2026.csv`, `external_dca_call_center_sla_2024_2026.csv`) per Charter Sections 1.2 and 1.3.
2. Evaluate Charter Section 2's additive EUR millions identity (`Flow_Vol * Lift / 100 + Plan_Vol * (Yield - DCA_Benchmark) / 100 - Enf_Vol * Cost_Rate / 100`) across all six jurisdictions: {combine_str}.
3. Under Charter Section 1.1's EUR {fig['hurdle_eur_m']:.2f}M annual hurdle and {fig['cap_regions']}-region cap, exactly {fig['call_count']} regional portfolios qualify and convert in descending surplus order (`BORD-NAQ` EUR {bord['net_surplus_eur_m']:+.3f}M, `LYON-ARA` EUR {lyon['net_surplus_eur_m']:+.3f}M, `TOUL-OCC` EUR {toul['net_surplus_eur_m']:+.3f}M; combined surplus EUR {fig['total_converted_surplus_eur_m']:.3f}M), while `NANT-PDL` (EUR {nant['net_surplus_eur_m']:+.3f}M, EUR {nant['margin_vs_hurdle_eur_m']:.3f}M below hurdle), `STRA-GES` (EUR {stra['net_surplus_eur_m']:+.3f}M), and `LILL-HDF` (EUR {lill['net_surplus_eur_m']:+.3f}M) remain outsourced. Independence lattice: dropping Step 1 alone flips the call to `{', '.join(lat['S1']['qualifying'])}` (`LYON-ARA` EUR {lat['S1']['surplus']['LYON-ARA']:+.3f}M); dropping Step 2 alone flips to `{', '.join(lat['S2']['qualifying'])}` (`STRA-GES` EUR {lat['S2']['surplus']['STRA-GES']:+.3f}M); dropping Step 3 alone flips to `{', '.join(lat['S3']['qualifying'])}` (`TOUL-OCC` EUR {lat['S3']['surplus']['TOUL-OCC']:+.3f}M, `NANT-PDL` EUR {lat['S3']['surplus']['NANT-PDL']:+.3f}M); dropping any two steps flips to `{', '.join(lat['S1+S2']['qualifying'])}` or `{', '.join(lat['S2+S3']['qualifying'])}`. Across all {cart['total_combos']:,} blind cross-specification combinations (`14 x 14 x 14`), {cart['flips']} flips occur with worst-case hurdle clearance EUR {cart['min_clearance_eur_m']:.3f}M ({fig['min_clearance_over_spread']:.2f}x max family spread), and all six +/-10% single-stream perturbations keep the exact same 3 conversions.

## Alternative Answers / Paths

Valid routes:
1. **Parametric time-varying Weibull competing-risks hazard for restructuring lift (`V_S1_weibull_tv`):** Replacing 1-month PWE with continuous time-varying Weibull cause-specific hazards yields `LYON-ARA` {vr['V_S1_weibull_tv']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` {vr['V_S1_weibull_tv']['s1']['LILL-HDF']:.2f} pp (`BORD-NAQ` EUR {vr['V_S1_weibull_tv']['surplus']['BORD-NAQ']:+.3f}M, `LYON-ARA` EUR {vr['V_S1_weibull_tv']['surplus']['LYON-ARA']:+.3f}M, `TOUL-OCC` EUR {vr['V_S1_weibull_tv']['surplus']['TOUL-OCC']:+.3f}M), converting the exact same 3 regions.
2. **Discrete-time monthly logistic or complementary log-log hazard for restructuring lift (`V_S1_disc_logit` / `V_S1_disc_cloglog`):** Modeling monthly active-risk-set cure and write-off hazards via logistic regression yields `LYON-ARA` {vr['V_S1_disc_logit']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` {vr['V_S1_disc_logit']['s1']['LILL-HDF']:.2f} pp (cloglog {vr['V_S1_disc_cloglog']['s1']['LYON-ARA']:.2f} pp and {vr['V_S1_disc_cloglog']['s1']['LILL-HDF']:.2f} pp), converting the exact same 3 regions.
3. **Nonparametric isotonic PAVA current-status survival for payment-plan yield (`V_S2_isotonic_pava`):** Replacing parametric Weibull breakage with pool-adjacent-violators monotone survival over 3-month age bins yields `STRA-GES` {vr['V_S2_isotonic_pava']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` {vr['V_S2_isotonic_pava']['s2']['BORD-NAQ']:.2f}% (worst hurdle clearance EUR {vr['V_S2_isotonic_pava']['min_clearance_eur_m']:.3f}M), converting the exact same 3 regions.
4. **Piecewise-exponential or Log-Logistic current-status survival for payment-plan yield (`V_S2_pwe_6m` / `V_S2_loglogistic`):** Fitting 6-month PWE yields `STRA-GES` {vr['V_S2_pwe_6m']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` {vr['V_S2_pwe_6m']['s2']['BORD-NAQ']:.2f}% (Log-Logistic {vr['V_S2_loglogistic']['s2']['STRA-GES']:.2f}% and {vr['V_S2_loglogistic']['s2']['BORD-NAQ']:.2f}%), converting the exact same 3 regions.
5. **Uniform Q4-2025 or 2026 filing-date cutoff or IPCW post-reform GLM for enforcement cost (`V_S3_uniform_2025Q4` / `V_S3_uniform_2026` / `V_S3_ipcw_post_gamma`):** Applying a uniform `2025-10-01` filing cut without reading individual tribunal circular dates yields `TOUL-OCC` {vr['V_S3_uniform_2025Q4']['s3']['TOUL-OCC']:.2f}% and `NANT-PDL` {vr['V_S3_uniform_2025Q4']['s3']['NANT-PDL']:.2f}% (`2026-01-01` cut {vr['V_S3_uniform_2026']['s3']['TOUL-OCC']:.2f}% and {vr['V_S3_uniform_2026']['s3']['NANT-PDL']:.2f}%; IPCW strictly post-reform GLM {vr['V_S3_ipcw_post_gamma']['s3']['TOUL-OCC']:.2f}% and {vr['V_S3_ipcw_post_gamma']['s3']['NANT-PDL']:.2f}%), converting the exact same 3 regions.
6. **Joint alternative specification (`V_JOINT_robust`):** Combining time-varying Weibull (`V_S1_weibull_tv`), nonparametric isotonic PAVA (`V_S2_isotonic_pava`), and uniform Q4-2025 stratified GLM (`V_S3_uniform_2025Q4`) simultaneously yields `BORD-NAQ` EUR {vr['V_JOINT_robust']['surplus']['BORD-NAQ']:+.3f}M, `LYON-ARA` EUR {vr['V_JOINT_robust']['surplus']['LYON-ARA']:+.3f}M, and `TOUL-OCC` EUR {vr['V_JOINT_robust']['surplus']['TOUL-OCC']:+.3f}M (worst hurdle clearance EUR {vr['V_JOINT_robust']['min_clearance_eur_m']:.3f}M), converting the exact same 3 regions across all {cart['total_combos']:,} Cartesian combinations.

Tempting wrong approaches:
1. **Static covariate-balanced AIPW on `workout_track` + zero-breakage live-tape payment curve + pooled 2021-2026 Gamma GLM with global year trend (Rigorous Standard route):** Balancing baseline bureau score and collateral on static `workout_track` files `LYON-ARA` at {rt['rigorous']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['rigorous']['s1']['LILL-HDF']:.2f} pp; modeling live survivor payment ratios with zero 2027 breakage files `STRA-GES` at {rt['rigorous']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` at {rt['rigorous']['s2']['BORD-NAQ']:.2f}%; fitting a pooled 2021-2026 Gamma GLM with a global year trend files `TOUL-OCC` at {rt['rigorous']['s3']['TOUL-OCC']:.2f}% and `NANT-PDL` at {rt['rigorous']['s3']['NANT-PDL']:.2f}%. This completely inverts all six regions, wrongly converting `{', '.join(rt['rigorous']['qualifying'])}` (`STRA-GES` EUR {rt['rigorous']['surplus']['STRA-GES']:+.3f}M, `NANT-PDL` EUR {rt['rigorous']['surplus']['NANT-PDL']:+.3f}M, `LILL-HDF` EUR {rt['rigorous']['surplus']['LILL-HDF']:+.3f}M) while rejecting `BORD-NAQ` (EUR {rt['rigorous']['surplus']['BORD-NAQ']:+.3f}M), `LYON-ARA` (EUR {rt['rigorous']['surplus']['LYON-ARA']:+.3f}M), and `TOUL-OCC` (EUR {rt['rigorous']['surplus']['TOUL-OCC']:+.3f}M). It is ruled out by standard practice against immortal-time and survivor selection biases, Operations Manual Section 3.1's filing-date tariff rule, and out-of-time data checks across all three archives (composite error {fal['composite']['rigorous']:.2f}x golden: active-risk-set MAE {fal['f1']['rigorous']:.3f} vs {fal['f1']['golden']:.3f} pp, unmatured survival MAE {fal['f2']['rigorous']:.3f} vs {fal['f2']['golden']:.3f} pp, 2026 filing cost MAE {fal['f3']['rigorous']:.3f} vs {fal['f3']['golden']:.3f} pp).
2. **Raw archive averages or one-step calendar/ratio shortcuts:** Taking raw averages across all three archives converts `{', '.join(rt['direct']['qualifying'])}` (composite error {fal['composite']['direct']:.2f}x); applying a one-step `<3m` drop for restructuring lift puts `LYON-ARA` at {rt['ofs_S1']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['ofs_S1']['s1']['LILL-HDF']:.2f} pp (converting `{', '.join(rt['ofs_S1']['qualifying'])}`); applying raw `active / all originated` without excluding naturally matured plans crushes `BORD-NAQ` to {rt['ofs_S2']['s2']['BORD-NAQ']:.2f}% (converting {rt['ofs_S2']['count']} regions); taking raw 2026 closed-year enforcement costs or unstratified post-reform closed filings puts `NANT-PDL` at {rt['ofs_S3']['s3']['NANT-PDL']:.2f}% or {rt['cutoff_s3_only']['s3']['NANT-PDL']:.2f}% (wrongly converting `NANT-PDL` at EUR {rt['ofs_S3']['surplus']['NANT-PDL']:+.3f}M or EUR {rt['cutoff_s3_only']['surplus']['NANT-PDL']:+.3f}M). Each shortcut is ruled out by Charter Section 2's forward definitions, Operations Manual Section 2.1's maturity rule and Section 3.1's filing-date tariff rule, and out-of-time data checks across all three archives (composite error {fal['composite']['ofs']:.2f}x for one-step shortcuts and {fal['composite']['cutoff']:.2f}x for cutoff shortcuts).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body)} chars).")


if __name__ == "__main__":
    write_submission()
