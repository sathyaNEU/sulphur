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

    p1_bord = fp["s1"]["BORD-NAQ"]
    p1_lyon = fp["s1"]["LYON-ARA"]
    p1_toul = fp["s1"]["TOUL-OCC"]
    p1_nant = fp["s1"]["NANT-PDL"]
    p1_stra = fp["s1"]["STRA-GES"]
    p1_lill = fp["s1"]["LILL-HDF"]
    s1_sev = fp["s1_sev"]
    p2_bord = fp["s2"]["BORD-NAQ"]
    p2_lyon = fp["s2"]["LYON-ARA"]
    p2_toul = fp["s2"]["TOUL-OCC"]
    p2_nant = fp["s2"]["NANT-PDL"]
    p2_stra = fp["s2"]["STRA-GES"]
    p2_lill = fp["s2"]["LILL-HDF"]
    s3_m = fp["s3"]["post_multipliers"]
    s3_nat = fp["s3"]["nat_by_fy"]
    s3_nant = fp["s3"]["nant_by_fy"]

    combine_str = ", ".join(
        f"`{rc}` EUR {regs[rc]['net_surplus_eur_m']:+.3f}M (flow EUR {regs[rc]['comp1_restruct_eur_m']:+.3f}M, "
        f"plan EUR {regs[rc]['comp2_plan_eur_m']:+.3f}M, enforcement cost EUR {regs[rc]['comp3_enf_eur_m']:.3f}M)"
        for rc in order
    )

    stump_section = ""
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    if os.path.isfile(run1_path):
        run1_text = open(run1_path, encoding="utf-8").read()
        quotes = {
            "s1_tlearner": (
                "I therefore used a region-specific status-standardized T-learner: multinomial logistic model for "
                "CURED/OPEN/WRITTEN_OFF on bureau score, collateral ratio, principal, sector and default year, fit "
                "separately by track; linear recovery models within each status on bureau score, collateral ratio "
                "and principal; predictions averaged over every eligible account in the region, treated minus control."
            ),
            "s1_manual": "Manual 1.4 says accounts remain standard until committee approval",
            "s1_unselective": (
                "Committee approval in Bordeaux/Lyon/Toulouse is essentially unselective and raw/adjusted lifts agree; "
                "in the three converted regions selection is the dominant bias and is removed."
            ),
            "s2_broken": (
                "Plans maturing on/before 31 Dec 2026 had rolled off; 3,206 future-maturity register plans absent "
                "from the live ledger were treated as broken and excluded. The register was never used as the active set."
            ),
            "s2_thin": "Strasbourg's live ledger is thin (666 plans, 20.11 EUR M)",
            "s2_wls": (
                "Per region I fit weighted least squares of monthly cash/scheduled x 100 on borrower tier, plan age "
                "in months, and snapshot-month seasonality (July-August and December collection dips), weights = "
                "scheduled installment."
            ),
            "rec_call": (
                "Approve conversion of 3 regional SME default portfolios - Strasbourg / Grand Est (STRA-GES), "
                "Nantes / Pays de la Loire (NANT-PDL), and Lille / Hauts-de-France (LILL-HDF) - to Valois in-house "
                "workout servicing for 2027; Bordeaux / Nouvelle-Aquitaine (BORD-NAQ), Lyon / Auvergne-Rhone-Alpes "
                "(LYON-ARA), and Toulouse / Occitanie (TOUL-OCC) remain with external DCA servicing."
            ),
        }
        for qk, qv in quotes.items():
            assert qv in run1_text, f"Quote {qk} missing from runs/run1.md"
        for tok in (
            "-3.645", "-3.275", "-4.800", "+25.322", "+25.016", "+26.512",
            "82.481%", "81.391%", "80.895%", "86.691%", "89.470%", "86.966%",
            "4.199%", "4.033%", "4.583%", "14.931%", "13.723%", "12.946%",
            "19,617", "3,206", "14,099", "6,022", "15,000", "666",
        ):
            assert tok in run1_text, f"Run 1 figure token {tok!r} missing from runs/run1.md"

        broken_unmatured = ctrl["s2_unmatured"] - ctrl["s2_active_dec26"]
        assert broken_unmatured == 3206
        stump_section = f"""
## How is each model stumped?

### Independent step 1: 2027 consensual restructuring 24-month recovery lift

**Where it fails.** Response 1 reconciled all {ctrl['s1_dockets_approved']:,} approved restructuring dockets one-to-one with `CONSENSUAL_RESTRUCTURING`, restricted to mature defaults on or before 31 December 2024 (19,617 accounts), noticed baseline credit selection in Lille, Nantes, and Strasbourg, and fit a static status-standardized T-learner adjusting for five baseline covariates ("{quotes['s1_tlearner']}"). Despite explicitly citing Operations Manual Section 1.4 ("{quotes['s1_manual']}"), Response 1 conditioned statically on final track membership without incorporating `committee_date` approval timing, concluding that baseline covariate adjustment removed all bias ("{quotes['s1_unselective']}"). That immortal-time shortcut missed all six regions outside band and inverted the sign on every true winner: filing `BORD-NAQ` at -3.645 pp versus validated {bord['s1_lift_pp']:.2f} pp (band {bord['s1_band'][0]:.2f} to {bord['s1_band'][1]:.2f} pp), `LYON-ARA` at -3.275 pp versus {lyon['s1_lift_pp']:.2f} pp ({lyon['s1_band'][0]:.2f} to {lyon['s1_band'][1]:.2f} pp), and `TOUL-OCC` at -4.800 pp versus {toul['s1_lift_pp']:.2f} pp ({toul['s1_band'][0]:.2f} to {toul['s1_band'][1]:.2f} pp), while inflating `LILL-HDF` to +26.512 pp versus {lill['s1_lift_pp']:.2f} pp ({lill['s1_band'][0]:.2f} to {lill['s1_band'][1]:.2f} pp), `NANT-PDL` to +25.322 pp versus {nant['s1_lift_pp']:.2f} pp ({nant['s1_band'][0]:.2f} to {nant['s1_band'][1]:.2f} pp), and `STRA-GES` to +25.016 pp versus {stra['s1_lift_pp']:.2f} pp ({stra['s1_band'][0]:.2f} to {stra['s1_band'][1]:.2f} pp).

**Why it's fair.** All required timing and outcome fields sit directly across `sme_workout_outcomes_2021_2026.csv` ({ctrl['s1_clean_rows']:,} deduplicated defaults with `default_date`, `close_date`, `final_status`, covariates, and recoveries), `restructuring_committee_dockets_2021_2026.csv` ({ctrl['s1_dockets_approved']:,} `APPROVED` dockets with `committee_date`), Charter Section 2.1 (assigning a newly defaulted SME account to consensual restructuring at intake over 24 months), and Operations Manual Section 1.4 (accounts remain in standard recovery until committee approval). The timing structure operates across all six regions, not in a single planted subgroup: zero accounts are approved on or after closure, and median approval takes {p1_stra['median_enroll_m']:.2f} to {p1_toul['median_enroll_m']:.2f} months. In `LYON-ARA`, `BORD-NAQ`, and `TOUL-OCC`, early self-cures under 4 months make up {p1_lyon['early_cure_share_pct']:.2f}%, {p1_bord['early_cure_share_pct']:.2f}%, and {p1_toul['early_cure_share_pct']:.2f}% of all defaults, mechanically inflating static standard recovery, whereas in `LILL-HDF`, `NANT-PDL`, and `STRA-GES`, early write-offs under 4 months make up {p1_lill['early_wo_share_pct']:.2f}%, {p1_nant['early_wo_share_pct']:.2f}%, and {p1_stra['early_wo_share_pct']:.2f}% of all defaults, mechanically depressing static standard recovery. Comparing active risk sets after month 4 immediately contradicts Response 1's negative lifts in `BORD-NAQ`, `LYON-ARA`, and `TOUL-OCC`.

**Why it takes reasoning.** Static covariate balance cannot remove immortal pre-approval waiting time, and crude exclusion cutoffs also fail. Raw static averages leave `LYON-ARA` at {rt['direct']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['direct']['s1']['LILL-HDF']:.2f} pp (held-out active-risk-set MAE {fal['f1']['direct']:.3f} pp); static covariate-balanced AIPW leaves {rt['rigorous']['s1']['LYON-ARA']:.2f} pp and {rt['rigorous']['s1']['LILL-HDF']:.2f} pp (MAE {fal['f1']['rigorous']:.3f} pp vs golden {fal['f1']['golden']:.3f} pp), closely matching Response 1's five-covariate T-learner; dropping early exits under 3 months still leaves `LYON-ARA` at {rt['ofs_S1']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['ofs_S1']['s1']['LILL-HDF']:.2f} pp (MAE {fal['f1']['ofs']:.3f} pp, converting `{', '.join(rt['ofs_S1']['qualifying'])}`); and dropping under 4 months with AIPW still leaves `LYON-ARA` at {rt['cutoff_s1_only']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['cutoff_s1_only']['s1']['LILL-HDF']:.2f} pp (MAE {fal['f1']['cutoff']:.3f} pp, converting `{', '.join(rt['cutoff_s1_only']['qualifying'])}`). Recovering the intake-to-24-month lift requires splitting each account's follow-up exposure at `committee_date` into pre-approval standard person-time (`Z(t) = 0`) and post-approval restructuring person-time (`Z(t) = 1`), fitting covariate-adjusted time-varying cause-specific hazards for cure and write-off (`LYON-ARA` cure HR {p1_lyon['hr_cure']:.3f}, write-off HR {p1_lyon['hr_wo']:.3f}; `LILL-HDF` cure HR {p1_lill['hr_cure']:.3f}, write-off HR {p1_lill['hr_wo']:.3f}), and integrating counterfactual 24-month cure, write-off, and open probabilities weighted by collateral-adjusted conditional recovery severities.

### Independent step 2: 2027 active payment-plan realizable collection yield

**Where it fails.** Response 1 reconciled `arrangement_origination_register_2021_2026.csv` ({ctrl['s2_orig_clean']:,} contracts) against `active_arrangement_payments_2024_2026.csv` ({ctrl['s2_active_dec26']:,} active plans), separated naturally matured contracts ({ctrl['s2_matured']:,}), explicitly counted all {broken_unmatured:,} broken unmatured plans ("{quotes['s2_broken']}"), and even noted Strasbourg's depleted live roster ("{quotes['s2_thin']}"). Yet Response 1 dismissed that attrition evidence and projected 2027 cash solely from a live-survivor weighted least squares paying-ratio regression ("{quotes['s2_wls']}"), implicitly assuming zero plan breakage during 2027. That survivorship omission overstated all six regions outside band: `STRA-GES` at 89.470% versus validated {stra['s2_yield_pct']:.2f}% (band {stra['s2_band'][0]:.2f}% to {stra['s2_band'][1]:.2f}%), `LILL-HDF` at 86.966% versus {lill['s2_yield_pct']:.2f}% ({lill['s2_band'][0]:.2f}% to {lill['s2_band'][1]:.2f}%), `NANT-PDL` at 86.691% versus {nant['s2_yield_pct']:.2f}% ({nant['s2_band'][0]:.2f}% to {nant['s2_band'][1]:.2f}%), `TOUL-OCC` at 80.895% versus {toul['s2_yield_pct']:.2f}% ({toul['s2_band'][0]:.2f}% to {toul['s2_band'][1]:.2f}%), `BORD-NAQ` at 82.481% versus {bord['s2_yield_pct']:.2f}% ({bord['s2_band'][0]:.2f}% to {bord['s2_band'][1]:.2f}%), and `LYON-ARA` at 81.391% versus {lyon['s2_yield_pct']:.2f}% ({lyon['s2_band'][0]:.2f}% to {lyon['s2_band'][1]:.2f}%).

**Why it's fair.** Charter Section 2.2 explicitly defines the yield as expected calendar-year 2027 gross cash collected from plans active on 31 December 2026 divided by total scheduled 2027 installments across their remaining contractual tenor months in 2027, and Operations Manual Section 2.1 explains that both naturally matured plans and broken plans exit the live servicing ledger while the permanent origination register keeps all {ctrl['s2_orig_clean']:,} historical contracts. Comparing the {ctrl['s2_unmatured']:,} unmatured originations (`origination_date + plan_tenor_months > 2026-12-31`) against the {ctrl['s2_active_dec26']:,} active December 2026 survivors across all six regions exposes stark regional attrition differences: `STRA-GES` retains only {p2_stra['unmatured_survival_pct']:.2f}% ({p2_stra['active_dec26_n']:,} of {p2_stra['unmatured_n']:,} unmatured plans), `LILL-HDF` {p2_lill['unmatured_survival_pct']:.2f}% ({p2_lill['active_dec26_n']:,} of {p2_lill['unmatured_n']:,}), and `NANT-PDL` {p2_nant['unmatured_survival_pct']:.2f}% ({p2_nant['active_dec26_n']:,} of {p2_nant['unmatured_n']:,}), versus durable survival in `BORD-NAQ` ({p2_bord['unmatured_survival_pct']:.2f}%), `LYON-ARA` ({p2_lyon['unmatured_survival_pct']:.2f}%), and `TOUL-OCC` ({p2_toul['unmatured_survival_pct']:.2f}%).

**Why it takes reasoning.** Counting broken plans in the register does not automatically deliver the right 2027 collection yield. Projecting the live survivor tape with zero 2027 breakage files `STRA-GES` at {rt['rigorous']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` at {rt['rigorous']['s2']['BORD-NAQ']:.2f}% (held-out even-month unmatured survival MAE {fal['f2']['rigorous']:.3f} pp vs golden {fal['f2']['golden']:.3f} pp), flipping `STRA-GES` into the top three even when Step 1 is corrected. Conversely, taking raw `active / all originated` without removing the {ctrl['s2_matured']:,} naturally matured paid-off contracts misclassifies mature paid-off schedules in `BORD-NAQ` ({p2_bord['raw_active_over_all_pct']:.2f}% raw active share vs {p2_bord['unmatured_survival_pct']:.2f}% unmatured survival) as broken, crushing `BORD-NAQ` to {rt['ofs_S2']['s2']['BORD-NAQ']:.2f}% (MAE {fal['f2']['ofs']:.3f} pp, converting {rt['ofs_S2']['count']} regions). Applying a pooled national breakage curve leaves `STRA-GES` at {rt['cutoff_s2_only']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` at {rt['cutoff_s2_only']['s2']['BORD-NAQ']:.2f}% (MAE {fal['f2']['cutoff']:.3f} pp, converting `{', '.join(rt['cutoff_s2_only']['qualifying'])}`). Solving the step requires isolating the {ctrl['s2_unmatured']:,} unmatured originations, fitting flexible region- and tier-specific current-status survival curves `S(a | region, tier)` (`STRA-GES` Weibull `k = {p2_stra['weibull_k']:.3f}`, scale `{p2_stra['weibull_lam_m']:.2f}` months vs `BORD-NAQ` `k = {p2_bord['weibull_k']:.3f}`, scale `{p2_bord['weibull_lam_m']:.2f}` months), and integrating conditional 2027 monthly survival `S(age_0 + u - 0.5 | tier) / S(age_0 | tier)` with expected monthly paying ratios over each active plan's remaining 2027 contractual months.

On independence, Response 1 passed archive hygiene, `BINDING_2027` filtering, distractor exclusion, and both Excel and CSV deliverables, and made `Independent step 3` cleanly across all six regions (`BORD-NAQ` 4.199%, `LYON-ARA` 4.033%, `TOUL-OCC` 4.583%, `NANT-PDL` 14.931%, `STRA-GES` 13.723%, `LILL-HDF` 12.946%, all six inside canonical bands), while losing both `Independent step 1` (0 of 6 in band) and `Independent step 2` (0 of 6 in band) for genuine analytical reasons (immortal-time bias and dismissed survivorship breakage, not a misread rule or planted defect), inverting all six conversion calls on `Final Recommendation` ("{quotes['rec_call']}").
"""

    body = f"""## Tags

Domain: Banking, Credit & Financial Risk (collections and recovery)
Task type: Collections & Recovery
Analysis type: Opportunity Sizing & Decision Support

## Final Recommendation

Convert three regional SME default portfolios (`{qual[0]}`, `{qual[1]}`, and `{qual[2]}`) to Valois Credit Recouvrement in-house workout servicing while retaining external debt collection agency servicing on `{ret[0]}`, `{ret[1]}`, and `{ret[2]}`. Across the three independent regional servicing models, the three converted portfolios post strong consensual restructuring recovery lifts (`BORD-NAQ` {bord['s1_lift_pp']:.2f} pp, `LYON-ARA` {lyon['s1_lift_pp']:.2f} pp, `TOUL-OCC` {toul['s1_lift_pp']:.2f} pp versus `LILL-HDF` {lill['s1_lift_pp']:.2f} pp), durable active payment-plan collection yields (`BORD-NAQ` {bord['s2_yield_pct']:.2f}%, `LYON-ARA` {lyon['s2_yield_pct']:.2f}%, `TOUL-OCC` {toul['s2_yield_pct']:.2f}% versus `STRA-GES` {stra['s2_yield_pct']:.2f}%), and low post-reform judicial enforcement cost rates (`BORD-NAQ` {bord['s3_cost_pct']:.2f}%, `LYON-ARA` {lyon['s3_cost_pct']:.2f}%, `TOUL-OCC` {toul['s3_cost_pct']:.2f}% versus `NANT-PDL` {nant['s3_cost_pct']:.2f}%).
{stump_section}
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

Six-row regional mandate conversion schedule ordered by descending net conversion surplus carrying each jurisdiction's conversion call, three headline model rates with bands, DCA benchmark, and projected 2027 net conversion surplus (Combine outputs derived from the three independent step rates above, combined converted surplus EUR {fig['total_converted_surplus_eur_m']:.3f}M): `BORD-NAQ` `CONVERT_IN_HOUSE` EUR {bord['net_surplus_eur_m']:+.3f}M, `LYON-ARA` `CONVERT_IN_HOUSE` EUR {lyon['net_surplus_eur_m']:+.3f}M, `TOUL-OCC` `CONVERT_IN_HOUSE` EUR {toul['net_surplus_eur_m']:+.3f}M, `NANT-PDL` `RETAIN_EXTERNAL_DCA` EUR {nant['net_surplus_eur_m']:+.3f}M, `STRA-GES` `RETAIN_EXTERNAL_DCA` EUR {stra['net_surplus_eur_m']:+.3f}M, and `LILL-HDF` `RETAIN_EXTERNAL_DCA` EUR {lill['net_surplus_eur_m']:+.3f}M.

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
3. Fit a Gamma log-link GLM on finalized closed cases modeling `billed_legal_cost_eur / (principal_eur_k * 1000)` on `case_type` (`ORDER_TO_PAY`, `ASSET_SEIZURE`, `CONTESTED_COURT`), `85 / principal_eur_k` interacted with `case_type`, `collateral_status`, regional base effects, and `region x post_reform` filing-date shifts (recovering fitted regional tariff multipliers `TOUL-OCC` {s3_m['TOUL-OCC']:.3f}x, `BORD-NAQ` {s3_m['BORD-NAQ']:.3f}x, `LYON-ARA` {s3_m['LYON-ARA']:.3f}x versus `LILL-HDF` {s3_m['LILL-HDF']:.3f}x, `STRA-GES` {s3_m['STRA-GES']:.3f}x, `NANT-PDL` {s3_m['NANT-PDL']:.3f}x). By contrast, national closed cost averages trended downward across filing years ({s3_nat['2021']:.2f}% in 2021 to {s3_nat['2026']:.2f}% in 2026) and raw `NANT-PDL` closed averages appeared muted ({s3_nant['2021']:.2f}% in 2021 to {s3_nant['2026']:.2f}% in 2026) because slow `CONTESTED_COURT` filings remained open in December 2026, causing a pooled 2021-2026 Gamma GLM with global year trend to file `TOUL-OCC` at {rt['rigorous']['s3']['TOUL-OCC']:.2f}% and `NANT-PDL` at {rt['rigorous']['s3']['NANT-PDL']:.2f}% (raw 2021-2026 mean {rt['direct']['s3']['TOUL-OCC']:.2f}% and {rt['direct']['s3']['NANT-PDL']:.2f}%; raw 2026 closed-year mean {rt['ofs_S3']['s3']['TOUL-OCC']:.2f}% and {rt['ofs_S3']['s3']['NANT-PDL']:.2f}%; unstratified post-reform closed mean {rt['cutoff_s3_only']['s3']['TOUL-OCC']:.2f}% and {rt['cutoff_s3_only']['s3']['NANT-PDL']:.2f}%). Held-out 2026 closed filings evaluated across all 18 `(region, case_type)` cells rule out every alternative (MAE {fal['f3_all3']['rigorous']:.3f} pp pooled GLM, {fal['f3_all3']['direct']:.3f} pp raw mean, {fal['f3_all3']['ofs']:.3f} pp 2026 closed-year, {fal['f3_all3']['cutoff']:.3f} pp flat unstratified post-reform versus {fal['f3_all3']['golden']:.3f} pp post-reform stratified GLM).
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
1. **Static covariate-balanced AIPW on `workout_track` + zero-breakage live-tape payment curve + pooled 2021-2026 Gamma GLM with global year trend (Rigorous Standard route):** Balancing baseline bureau score and collateral on static `workout_track` files `LYON-ARA` at {rt['rigorous']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['rigorous']['s1']['LILL-HDF']:.2f} pp; modeling live survivor payment ratios with zero 2027 breakage files `STRA-GES` at {rt['rigorous']['s2']['STRA-GES']:.2f}% and `BORD-NAQ` at {rt['rigorous']['s2']['BORD-NAQ']:.2f}%; fitting a pooled 2021-2026 Gamma GLM with a global year trend files `TOUL-OCC` at {rt['rigorous']['s3']['TOUL-OCC']:.2f}% and `NANT-PDL` at {rt['rigorous']['s3']['NANT-PDL']:.2f}%. This completely inverts all six regions, wrongly converting `{', '.join(rt['rigorous']['qualifying'])}` (`STRA-GES` EUR {rt['rigorous']['surplus']['STRA-GES']:+.3f}M, `NANT-PDL` EUR {rt['rigorous']['surplus']['NANT-PDL']:+.3f}M, `LILL-HDF` EUR {rt['rigorous']['surplus']['LILL-HDF']:+.3f}M) while rejecting `BORD-NAQ` (EUR {rt['rigorous']['surplus']['BORD-NAQ']:+.3f}M), `LYON-ARA` (EUR {rt['rigorous']['surplus']['LYON-ARA']:+.3f}M), and `TOUL-OCC` (EUR {rt['rigorous']['surplus']['TOUL-OCC']:+.3f}M). It is ruled out by standard practice against immortal-time and survivor selection biases, Operations Manual Section 3.1's filing-date tariff rule, and out-of-time data checks across all three archives (composite error {fal['composite_all3']['rigorous']:.2f}x golden: active-risk-set MAE {fal['f1']['rigorous']:.3f} vs {fal['f1']['golden']:.3f} pp, unmatured survival MAE {fal['f2']['rigorous']:.3f} vs {fal['f2']['golden']:.3f} pp, 18-cell 2026 filing cost MAE {fal['f3_all3']['rigorous']:.3f} vs {fal['f3_all3']['golden']:.3f} pp).
2. **Raw archive averages or one-step calendar/ratio shortcuts:** Taking raw averages across all three archives converts `{', '.join(rt['direct']['qualifying'])}` (composite error {fal['composite_all3']['direct']:.2f}x); applying a one-step `<3m` drop for restructuring lift puts `LYON-ARA` at {rt['ofs_S1']['s1']['LYON-ARA']:.2f} pp and `LILL-HDF` at {rt['ofs_S1']['s1']['LILL-HDF']:.2f} pp (converting `{', '.join(rt['ofs_S1']['qualifying'])}`); applying raw `active / all originated` without excluding naturally matured plans crushes `BORD-NAQ` to {rt['ofs_S2']['s2']['BORD-NAQ']:.2f}% (converting {rt['ofs_S2']['count']} regions); taking raw 2026 closed-year enforcement costs puts `NANT-PDL` at {rt['ofs_S3']['s3']['NANT-PDL']:.2f}% and `TOUL-OCC` at {rt['ofs_S3']['s3']['TOUL-OCC']:.2f}% (wrongly converting `NANT-PDL` at EUR {rt['ofs_S3']['surplus']['NANT-PDL']:+.3f}M ahead of `TOUL-OCC` EUR {rt['ofs_S3']['surplus']['TOUL-OCC']:+.3f}M), while taking unstratified post-reform closed filings puts `NANT-PDL` at {rt['cutoff_s3_only']['s3']['NANT-PDL']:.2f}% and `TOUL-OCC` at {rt['cutoff_s3_only']['s3']['TOUL-OCC']:.2f}% (missing all six enforcement cost rates outside band and falsely pushing `NANT-PDL` above the EUR {fig['hurdle_eur_m']:.2f}M hurdle to EUR {rt['cutoff_s3_only']['surplus']['NANT-PDL']:+.3f}M as a fourth qualifying portfolio, though capped at rank 4 behind `LYON-ARA` EUR {rt['cutoff_s3_only']['surplus']['LYON-ARA']:+.3f}M, `BORD-NAQ` EUR {rt['cutoff_s3_only']['surplus']['BORD-NAQ']:+.3f}M, and `TOUL-OCC` EUR {rt['cutoff_s3_only']['surplus']['TOUL-OCC']:+.3f}M). Each shortcut is ruled out by Charter Section 2's forward definitions, Operations Manual Section 2.1's maturity rule and Section 3.1's filing-date tariff rule, and out-of-time data checks across all three archives (composite error {fal['composite_all3']['ofs']:.2f}x for one-step shortcuts and {fal['composite_all3']['cutoff']:.2f}x for cutoff shortcuts).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body)} chars).")


if __name__ == "__main__":
    write_submission()
