#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 9): Emit task6/submission.md strictly from
task6/generator/figures.json in the 2026-12-07 v6 answer-block format:
  ## Tags
  ## Final Recommendation          (call sentence with zero figures + single-step deciding figures only)
  [## How is each model stumped?]  (preserved once triage-runs writes it after platform runs)
  ## Supplementary Questions       (grouped under ### spp_2027_line_qualification.xlsx; 3 asks)
  ## Step-by-Step                  (Independent step 1..3 ending on Result: + Combine)
  ## Alternative Answers / Paths   (Valid routes + Tempting wrong approaches)

Zero em dashes, zero markdown tables, zero typed figures outside figures.json.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
LINES = ["AMA-06", "HIM-04", "KOB-03", "KYO-02", "NAR-07", "OSA-01", "SAK-05"]
LETTERS = "abcdefg"


def fmt(x, dp=2):
    return f"{float(x):,.{dp}f}"


def fmt_int(x):
    return f"{int(round(float(x))):,}"


def band_str(fig, step_key, lc):
    lo, hi = fig["bands"][step_key][lc]
    return f"{fmt(lo, 2)} to {fmt(hi, 2)}"


def var_range(vmap, lc):
    vals = [float(v[lc]) for v in vmap.values()]
    return f"{fmt(min(vals), 2)} to {fmt(max(vals), 2)}"


def existing_stump_block():
    if not os.path.exists(SUB_PATH):
        return ""
    text = open(SUB_PATH, encoding="utf-8").read()
    m = re.search(r"^## How is each model stumped\?.*?(?=^## )", text, re.S | re.M)
    return m.group(0) if m and "Response 1" in m.group(0) else ""


def build_blocks(fig):
    L = fig["lines"]
    C = fig["cleaning"]
    S1M = fig["s1_model"]
    S2M = fig["s2_model"]
    S3M = fig["s3_model"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    VS1 = fig["variants_s1"]
    VS2 = fig["variants_s2"]
    VS3 = fig["variants_s3"]

    st_by_key = {row["streak"]: row for row in S2M["streak_summary"]}
    st0 = st_by_key["0"]
    st6 = st_by_key["6+"]

    out = []
    w = out.append

    # 0. Tags
    w("## Tags\n")
    w("Domain: General Statistics & Data Science (descriptive statistics, measurement error, and adaptive sampling).")
    w("Analytical objective: Descriptive & Distribution Analysis.")
    w("Task type: Multi-stream statistical distribution assessment and line qualification under SPP-QA-2027.\n")

    # 1. Final Recommendation (call sentence has ZERO figures; follow-on sentences use ONLY single-step Result figures)
    w("## Final Recommendation\n")
    w(
        "Require Mandatory Line Remediation in 2027 for AMA-06, HIM-04, and SAK-05 and grant Full Grade-1 Renewal "
        "to KOB-03, KYO-02, NAR-07, and OSA-01 under SPP-QA-2027, rejecting the unadjusted reading that places all "
        "seven Kansai wafer fabrication lines on remediation. "
        f"Expected 2027 assay out-of-specification rates are {fmt(L['OSA-01']['s1_golden'])} per 1,000 lots on "
        f"OSA-01, {fmt(L['HIM-04']['s1_golden'])} on HIM-04, and {fmt(L['SAK-05']['s1_golden'])} on SAK-05. "
        f"Expected 2027 visual-inspection rejection rates under the approved product-grade mix are "
        f"{fmt(L['KYO-02']['s2_golden'])} per 1,000 lots on KYO-02, {fmt(L['SAK-05']['s2_golden'])} on SAK-05, and "
        f"{fmt(L['OSA-01']['s2_golden'])} on OSA-01. "
        f"Expected 2027 burn-in stress fault rates under the approved shift schedules and reference ambient profile "
        f"are {fmt(L['KOB-03']['s3_golden'])} per 1,000 lots on KOB-03, {fmt(L['OSA-01']['s3_golden'])} on OSA-01, "
        f"and {fmt(L['AMA-06']['s3_golden'])} on AMA-06.\n"
    )

    # 2. How is each model stumped? (preserved once written by triage-runs)
    keep = existing_stump_block()
    if keep:
        w(keep.rstrip() + "\n")

    # 3. Supplementary Questions
    w("## Supplementary Questions\n")
    w("### spp_2027_line_qualification.xlsx\n")
    w(
        "One Excel workbook presenting the 2027 qualification call across all seven Kansai lines, the three "
        "independent exception-rate schedules, 2026 historical verification checks, and alternative-route comparisons.\n"
    )

    w(
        f"1. Expected 2027 assay out-of-specification lots per 1,000 lots against the "
        f"{fmt(fig['spec_2027_ppm'], 1)} ppm Automotive Grade-1 impurity limit by line:"
    )
    for k, lc in enumerate(LINES):
        w(f"   {LETTERS[k]}. {lc}: {fmt(L[lc]['s1_golden'])} per 1,000 lots (band {band_str(fig, 'step1', lc)})")
    w("")

    w("2. Expected 2027 visual-inspection rejected lots per 1,000 lots under the approved 2027 grade mix by line:")
    for k, lc in enumerate(LINES):
        w(f"   {LETTERS[k]}. {lc}: {fmt(L[lc]['s2_golden'])} per 1,000 lots (band {band_str(fig, 'step2', lc)})")
    w("")

    w(
        "3. Expected 2027 burn-in stress fault lots per 1,000 lots under the approved 2027 shift schedules and "
        "Kansai reference ambient conditions by line:"
    )
    for k, lc in enumerate(LINES):
        w(f"   {LETTERS[k]}. {lc}: {fmt(L[lc]['s3_golden'])} per 1,000 lots (band {band_str(fig, 'step3', lc)})")
    w("")

    # 4. Step-by-Step (strictly independent: never name another step or R-number inside Independent step 1..3)
    w("## Step-by-Step\n")

    # Independent step 1
    w("### Independent step 1: 2027 expected assay out-of-specification lots per 1,000 lots by line\n")
    w(
        f"1. Read `lot_assay_readings_2024_2026.csv`, `analyzer_calibration_log_2024_2026.csv`, and "
        f"`line_code_crosswalk.csv` per SPP-QA-2027 Section 3.1: dropped {fmt_int(C['assay_dups_dropped'])} exact "
        f"duplicate readings and remapped {fmt_int(C['assay_legacy_remapped'])} legacy Q1 2024 line codes to retain "
        f"{fmt_int(C['assay_clean_rows'])} replicate readings across {fmt_int(C['assay_unique_lots'])} lots, and "
        f"filtered the service log to {fmt_int(C['cal_reset_epochs'])} `CALIBRATION_RESET` epoch boundaries across "
        f"{fmt_int(S1M['n_analyzers'])} analyzers (excluding {fmt_int(C['cal_non_reset_rows'])} non-calibration "
        f"maintenance rows)."
    )
    w(
        f"2. Assigned each reading to its active calibration epoch using `service_timestamp <= assay_timestamp`. "
        f"Because {fmt(S1M['same_epoch_lot_pct'], 0)} per cent of lots have all replicates measured within one "
        f"calibration epoch, a standard one-way Empirical Bayes variance model removes only within-lot repeatability "
        f"and leaves the shared calibration-epoch gain error inside the apparent lot variance, filing OSA-01 at "
        f"{fmt(L['OSA-01']['s1_rigorous'])} per 1,000 lots (raw replicate exceedance {fmt(L['OSA-01']['s1_direct'])}). "
        f"Held-out 2026 verification refutes the one-way model: observed 2026 same-epoch cross-lot residual ICC is "
        f"{fmt(FAL['f1_obs_icc_2026'], 4)}, whereas the one-way model predicts {fmt(FAL['f1_rival_icc'], 4)} "
        f"({fmt(FAL['f1_ratio'], 2)}x larger error than the crossed fit at {fmt(FAL['f1_gold_icc_2026'], 4)})."
    )
    w(
        f"3. Fitted a cross-classified random-effects REML model on log impurity separating line means, shared "
        f"calibration-epoch gain dispersion (sigma_cal {fmt(S1M['sigma_cal_hat'], 4)}), within-lot repeatability "
        f"(sigma_eps {fmt(S1M['sigma_eps_hat'], 4)}), and true per-line lot dispersion sigma_X, then integrated the "
        f"deconvolved exceedance probability above {fmt(fig['spec_2027_ppm'], 1)} ppm per SPP-QA-2027 Section 2.1 "
        f"(avoiding plug-in shrunken point-estimate counts, which compress posterior variance and under-count HIM-04 "
        f"at {fmt(L['HIM-04']['s1_over'])} per 1,000 lots)."
    )
    s1_res = "; ".join(f"{lc} {fmt(L[lc]['s1_golden'])} (band {band_str(fig, 'step1', lc)})" for lc in LINES)
    w(f"4. Result: expected 2027 assay out-of-specification lots per 1,000 lots, {s1_res}.\n")

    # Independent step 2
    w("### Independent step 2: 2027 expected visual-inspection rejected lots per 1,000 lots by line\n")
    w(
        f"1. Read `production_batch_roster_2024_2026.csv`, `visual_qc_inspections_2024_2026.csv`, "
        f"`production_plan_2027.xlsx`, and `line_code_crosswalk.csv` per SPP-QA-2027 Section 3.1: remapped "
        f"{fmt_int(C['roster_legacy_remapped'])} legacy Q1 2024 roster codes across {fmt_int(C['roster_rows'])} "
        f"sequential lots, removed {fmt_int(C['insp_dups_dropped'])} exact duplicate inspections to retain "
        f"{fmt_int(C['insp_clean_rows'])} unique inspections, and filtered the 2027 grade mix to `APPROVED_2027` "
        f"(excluding {fmt_int(C['draft_plan_rows_excluded'])} `DRAFT_2026` rows)."
    )
    w(
        f"2. Joined inspections onto the complete sequential production roster ordered by `lot_seq` within each "
        f"line and tracked pre-lot consecutive clean inspections (`streak_clean` capped at {fmt_int(S2M['k_clear'])}). "
        f"Empirical inspection probability surges from {fmt(st6['pi_hat'], 4)} at `streak_clean >= 6` (inspected "
        f"reject rate {fmt(st6['reject_rate_insp_per_1k'], 2)} per 1,000) to {fmt(st0['pi_hat'], 4)} immediately "
        f"after a rejected lot (inspected reject rate {fmt(st0['reject_rate_insp_per_1k'], 2)} per 1,000). A "
        f"grade-stratified logistic GLM ignoring adaptive surveillance projects KYO-02 at "
        f"{fmt(L['KYO-02']['s2_rigorous'])} per 1,000 lots (raw inspected {fmt(L['KYO-02']['s2_direct'])}) and "
        f"SAK-05 at {fmt(L['SAK-05']['s2_rigorous'])}; held-out 2026 clean-streak verification refutes the flat "
        f"grade GLM at RMSE {fmt(FAL['f2_rigor_rmse'], 4)} versus {fmt(FAL['f2_gold_rmse'], 4)} for sequential IPW "
        f"({fmt(FAL['f2_ratio'], 2)}x worse)."
    )
    w(
        f"3. Computed sequential missing-at-random Hajek inverse-probability-weighted rejection rates within each "
        f"(line, grade, `streak_clean`) cell and weighted `STANDARD` and `HIGH_DENSITY` rates by each line's "
        f"`APPROVED_2027` grade mix per SPP-QA-2027 Section 2.2 (avoiding one-step previous-reject weighting, which "
        f"leaves KYO-02 at {fmt(L['KYO-02']['s2_ofs'])}, and forward-gap weighting, which under-counts SAK-05 at "
        f"{fmt(L['SAK-05']['s2_over'])})."
    )
    s2_res = "; ".join(f"{lc} {fmt(L[lc]['s2_golden'])} (band {band_str(fig, 'step2', lc)})" for lc in LINES)
    w(f"4. Result: expected 2027 visual-inspection rejected lots per 1,000 lots, {s2_res}.\n")

    # Independent step 3
    w("### Independent step 3: 2027 expected burn-in stress fault lots per 1,000 lots by line\n")
    w(
        f"1. Read `daily_burnin_faults_2024_2026.csv`, `hourly_line_load_2024_2026.csv`, "
        f"`hourly_ambient_temp_2024_2026.csv`, `operating_schedules_2027.xlsx`, `reference_ambient_2027.csv`, and "
        f"`line_code_crosswalk.csv`: dropped {fmt_int(C['load_hourly_dups_dropped'])} duplicate hourly load ticks "
        f"to align {fmt_int(C['load_hourly_clean_rows'])} historical load and ambient hours across "
        f"{fmt_int(C['burnin_daily_rows'])} line-days ({fmt_int(S3M['n_hist_days'])} days per line), and filtered "
        f"2027 schedules to `APPROVED_2027` ({fmt_int(S3M['n_2027_hours'])} hourly cells per line, excluding "
        f"{fmt_int(C['draft_sched_hourly_excluded'])} `DRAFT_2026` hourly rows)."
    )
    w(
        f"2. Fitted a profiled daily-sum hourly Poisson maximum-likelihood model whose hourly fault intensity is "
        f"proportional to `rho0 + exp(alpha*(T - 18) + gamma*(L - 0.55))` (fitted alpha {fmt(S3M['alpha_hat'], 4)}, "
        f"gamma {fmt(S3M['gamma_hat'], 4)}, mechanical baseline floor rho0 {fmt(S3M['rho0_hat'], 4)}). A daily "
        f"summary Poisson GLM on `mean_T`, `max_T`, `mean_L`, `max_L`, and `mean_T * mean_L` is blind to intra-day "
        f"diurnal phase covariance `Cov_h(T_h, L_h)` because daytime and overnight shifts share identical daily "
        f"marginals, filing KOB-03 at {fmt(L['KOB-03']['s3_rigorous'])} per 1,000 lots (trailing 2026 "
        f"{fmt(L['KOB-03']['s3_direct'])}) and AMA-06 at {fmt(L['AMA-06']['s3_rigorous'])}. Held-out 2026 "
        f"diurnal-phase quartile verification refutes the daily GLM: observed Q1 to Q4 rates rise from "
        f"{fmt(FAL['f3_quartiles_obs'][0])} to {fmt(FAL['f3_quartiles_obs'][3])} per 1,000 lots, matched by the "
        f"hourly fit at RMSE {fmt(FAL['f3_gold_rmse'])} versus {fmt(FAL['f3_rigor_rmse'])} for the daily GLM "
        f"({fmt(FAL['f3_ratio_rigor'], 2)}x worse)."
    )
    w(
        f"3. Integrated the fitted hourly hazard across all {fmt_int(S3M['n_2027_hours'])} hours of each line's "
        f"`APPROVED_2027` shift schedule and Kansai reference ambient profile per SPP-QA-2027 Section 2.3 (retaining "
        f"the mechanical floor rho0 rather than forcing zero floor, which over-steepens thermal sensitivity and "
        f"over-counts NAR-07 at {fmt(L['NAR-07']['s3_over'])} per 1,000 lots)."
    )
    s3_res = "; ".join(f"{lc} {fmt(L[lc]['s3_golden'])} (band {band_str(fig, 'step3', lc)})" for lc in LINES)
    w(f"4. Result: expected 2027 burn-in stress fault lots per 1,000 lots, {s3_res}.\n")

    # Combine (ungraded)
    w("### Combine\n")
    tot_line = "; ".join(
        f"{lc} {fmt(L[lc]['total_golden'])} ({L[lc]['status']})" for lc in LINES
    )
    w(
        f"Per SPP-QA-2027 Section 1.3, each line's projected 2027 total quality-exception rate is the additive sum "
        f"of the three independent streams evaluated unrounded against the {fmt(fig['threshold'], 1)} per 1,000 "
        f"lots ceiling: {tot_line}. The seven-line sum is {fmt(fig['sum_golden_7lines'])} per 1,000 lots, compared "
        f"with {fmt(fig['sum_rigor_7lines'])} under the rigorous standard route ({fmt(fig['overcount_ratio_rigor'], 2)}x "
        f"over-count) and {fmt(fig['sum_direct_7lines'])} under the direct unadjusted route "
        f"({fmt(fig['overcount_ratio_direct'], 2)}x over-count)."
    )
    w(
        f"The three steps draw on disjoint operational records and are strictly independent. Leaving step 1 on "
        f"one-way Empirical Bayes alone flips OSA-01 ({fmt(RT['drop_S1']['totals']['OSA-01'])}) and NAR-07 "
        f"({fmt(RT['drop_S1']['totals']['NAR-07'])}) to Mandatory Remediation (five lines remediated); leaving step 2 "
        f"on a flat grade GLM alone flips KYO-02 ({fmt(RT['drop_S2']['totals']['KYO-02'])}) and NAR-07 "
        f"({fmt(RT['drop_S2']['totals']['NAR-07'])}) to Mandatory Remediation (five lines remediated); leaving step 3 "
        f"on a daily summary GLM alone flips KOB-03 up to {fmt(RT['drop_S3']['totals']['KOB-03'])} and AMA-06 down "
        f"to {fmt(RT['drop_S3']['totals']['AMA-06'])} (three wrong lines remediated). Losing any pair of steps flips "
        f"either all seven lines (step 1 and step 2, or step 1 and step 3) or five lines (step 2 and step 3) onto "
        f"remediation."
    )
    w(
        f"Why this answer and no other: SPP-QA-2027 pins the additive total definition, the {fmt(fig['threshold'], 1)} "
        f"remediation ceiling, the {fmt(fig['spec_2027_ppm'], 1)} ppm 2027 assay threshold, the `APPROVED_2027` "
        f"grade mix and hourly shift schedules, and the Kansai reference ambient file. Held-out 2026 native-unit "
        f"verification favors the golden deconvolution across all three streams (composite normalized error ratio "
        f"{fmt(FAL['composite_gold'], 2)} versus {fmt(FAL['composite_rigor'], 2)} for rigorous standard, "
        f"{fmt(FAL['composite_direct'], 2)} for direct, and {fmt(FAL['composite_ofs'], 2)} for one-fact shortcuts). "
        f"All {fmt_int(fig['named_variants_count'])} named variants and all {fmt_int(fig['cartesian_combos'])} "
        f"Cartesian cross-combinations agree on the exact same three-line remediation set ({fmt_int(fig['cartesian_flips'])} "
        f"flips). The thinnest margin to the {fmt(fig['threshold'], 1)} ceiling is {fig['nearest_margin_line']} at "
        f"{fmt(fig['nearest_margin'])} per 1,000 lots ({fmt(fig['nearest_margin_spread_ratio'], 2)}x its family "
        f"spread, with worst Cartesian margin {fmt(fig['worst_cartesian_margin'])} on {fig['worst_cartesian_line']}).\n"
    )

    # 5. Alternative Answers / Paths
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w(
        f"1. Step 1 assay deconvolution via BLUP posterior probability integration, Henderson pair-covariance "
        f"Method of Moments, two-way OLS fixed effects with hat-matrix degrees-of-freedom debiasing, cross-epoch "
        f"same-lot retest variance, per-analyzer calibration variance, 2025 to 2026 recent window, single-epoch "
        f"lots only, or nonparametric rescaled deconvolution: OSA-01 {var_range(VS1, 'OSA-01')}, HIM-04 "
        f"{var_range(VS1, 'HIM-04')}, SAK-05 {var_range(VS1, 'SAK-05')} per 1,000 lots; all inside band and "
        f"preserving the exact same three-line remediation call."
    )
    w(
        f"2. Step 2 visual surveillance adjustment via Horvitz-Thompson IPW, globally pooled propensity IPW, "
        f"extended streak-8 IPW, 2025 to 2026 recent-window IPW, direct sequential post-stratification, logistic "
        f"propensity-score IPW, or doubly-robust Augmented IPW (AIPW): KYO-02 {var_range(VS2, 'KYO-02')}, SAK-05 "
        f"{var_range(VS2, 'SAK-05')}, OSA-01 {var_range(VS2, 'OSA-01')} per 1,000 lots; all inside band and "
        f"preserving the exact same call."
    )
    w(
        f"3. Step 2 exact grade-crossing ignorable-MAR two-state Hidden Markov Model MLE stepping across "
        f"uninspected gaps: KYO-02 {fmt(VS2['S2_v9_mar_hmm_mle']['KYO-02'])}, SAK-05 "
        f"{fmt(VS2['S2_v9_mar_hmm_mle']['SAK-05'])}, OSA-01 {fmt(VS2['S2_v9_mar_hmm_mle']['OSA-01'])} per 1,000 "
        f"lots; inside band and preserving the exact same call."
    )
    w(
        f"4. Step 3 burn-in hourly joint MLE using an interacted temperature-load term, reciprocal-Kelvin "
        f"Arrhenius form, quadratic load/temperature terms, Arrhenius-Peck power-law load form, or smooth "
        f"softplus hinge: KOB-03 {var_range(VS3, 'KOB-03')}, OSA-01 {var_range(VS3, 'OSA-01')}, AMA-06 "
        f"{var_range(VS3, 'AMA-06')} per 1,000 lots; all inside band and preserving the exact same call."
    )
    w(
        f"5. Step 3 nonparametric 60-cell two-dimensional binned hourly hazard MLE, 2025 to 2026 recent-window "
        f"hourly MLE, or independently fitted per-line hourly MLE: KOB-03 "
        f"{fmt(VS3['S3_v7_2d_binned_nonparam']['KOB-03'])} (nonparametric) and "
        f"{fmt(VS3['S3_v9_per_line_hourly']['KOB-03'])} (per-line), AMA-06 "
        f"{fmt(VS3['S3_v7_2d_binned_nonparam']['AMA-06'])} and {fmt(VS3['S3_v9_per_line_hourly']['AMA-06'])}; "
        f"all inside band and preserving the exact same call."
    )
    w(
        f"6. Jointly restricting all three streams to the recent 2025 to 2026 window or combining any of the "
        f"nine valid estimators per stream across all {fmt_int(fig['cartesian_combos'])} Cartesian combinations: "
        f"zero call flips (minimum Remediation total stays above {fmt(fig['threshold'], 1)} with worst margin "
        f"{fmt(fig['worst_cartesian_margin'])} on {fig['worst_cartesian_line']}).\n"
    )

    w("Tempting wrong approaches:")
    w(
        f"1. Standard rigorous pipeline without cross-record deconvolution (one-way Empirical Bayes on assay lots "
        f"with analyzer fixed effects, grade-stratified visual inspection logistic GLM, and daily summary Poisson "
        f"GLM on `mean_T`, `max_T`, `mean_L`, `max_L`, `mean_T * mean_L`): files OSA-01 at "
        f"{fmt(RT['rigorous']['totals']['OSA-01'])}, KYO-02 at {fmt(RT['rigorous']['totals']['KYO-02'])}, KOB-03 "
        f"at {fmt(RT['rigorous']['totals']['KOB-03'])}, and NAR-07 at {fmt(RT['rigorous']['totals']['NAR-07'])} "
        f"per 1,000 lots, falsely placing all seven lines on Mandatory Remediation (total sum "
        f"{fmt(fig['sum_rigor_7lines'])} versus golden {fmt(fig['sum_golden_7lines'])}). Ruled out by the three "
        f"held-out 2026 native-unit data checks: same-epoch cross-lot assay ICC is {fmt(FAL['f1_obs_icc_2026'], 4)} "
        f"against the one-way prediction of {fmt(FAL['f1_rival_icc'], 4)}, clean-streak visual RMSE is "
        f"{fmt(FAL['f2_rigor_rmse'], 4)} versus {fmt(FAL['f2_gold_rmse'], 4)}, and diurnal-phase quartile burn-in "
        f"RMSE is {fmt(FAL['f3_rigor_rmse'])} versus {fmt(FAL['f3_gold_rmse'])} (composite error ratio "
        f"{fmt(FAL['composite_rigor'], 2)} versus {fmt(FAL['composite_gold'], 2)})."
    )
    w(
        f"2. Over-correction route (counting plug-in shrunken Empirical Bayes lot estimates on assay readings, "
        f"weighting visual rejections by forward inter-inspection gaps, and fitting a zero-floor exponential thermal "
        f"hazard on burn-in faults): files HIM-04 at {fmt(RT['generous']['totals']['HIM-04'])}, SAK-05 at "
        f"{fmt(RT['generous']['totals']['SAK-05'])}, and NAR-07 at {fmt(RT['generous']['totals']['NAR-07'])} per "
        f"1,000 lots, falsely renewing HIM-04 and SAK-05 while falsely remediating NAR-07. Ruled out by standard "
        f"practice and the 2026 data checks: plug-in shrunken point estimates omit posterior variance and compress "
        f"upper-tail probabilities, forward gaps condition on future inspection outcomes and violate sequential MAR, "
        f"and forcing zero mechanical baseline mispredicts the 2026 anti-phase Q1 burn-in rate of "
        f"{fmt(FAL['f3_quartiles_obs'][0])} per 1,000 lots."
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
