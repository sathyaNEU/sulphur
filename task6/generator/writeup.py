#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 13): Emit task6/submission.md strictly from
task6/generator/figures.json, conforming to submission-writeup (steps_block_check.py & figures_check.py):
  - ## Tags
  - ## Final Recommendation (sentence 1 call only, zero figures; sentences 2-4 single-step figures only, zero Combine figures)
  - ## Supplementary Questions (grouped by deliverable filename, 4 multi-faceted asks, one step per figure)
  - ## Step-by-Step (Independent step 1..3 + Combine; zero cross-step mentions inside any step)
  - ## Alternative Answers / Paths (6 valid routes + 3 tempting wrong approaches)
Zero em dashes, zero markdown tables.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402

TERMINALS = WD.TERMINALS


def _load_figures():
    with open(FIG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def build_submission(fig):
    T = fig["terminals"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    V1 = fig["variants_s1"]
    V2 = fig["variants_s2"]
    V3 = fig["variants_s3"]

    def _join_and(names):
        if len(names) <= 1:
            return "".join(names)
        return ", ".join(names[:-1]) + ", and " + names[-1]

    w1_names = _join_and([f"{g} {WD.TERMINAL_META[g]['name']}" for g in fig["wave1_ordered"]])
    w2_names = _join_and([f"{g} {WD.TERMINAL_META[g]['name']}" for g in fig["wave2_ordered"]])
    call_sentence = (
        f"Sequence {w1_names} into 2027 Wave-1 modernization under Standard {WD.STANDARD_ID}, "
        f"deferring {w2_names} to 2028 Wave 2."
    )

    lines = []
    # 0. Tags
    lines += [
        "## Tags",
        "Domain: General Statistics & Data Science",
        "Subdomain: Exploratory Data Analysis & Distribution Assessment",
        "Task type: Operational Distribution Assessment and Capacity Sequencing",
        "Analysis type: Descriptive & Distribution",
        "",
    ]

    # 1. Final Recommendation (sentence 1 call only, zero Combine figures!)
    lines += [
        "## Final Recommendation",
        (
            f"{call_sentence} "
            f"Under Day-0 continuous PRIORITY_LANE enrollment, projected 2027 residual container demurrage and rail-cutoff penalty is highest at PRU-02 Prince Rupert at CAD {T['PRU-02']['s1_golden']:.2f} thousand per 1,000 lifts, compared with CAD {T['MTL-06']['s1_golden']:.2f} thousand at MTL-06 Montreal and CAD {T['VAN-01']['s1_golden']:.2f} thousand at VAN-01 Vancouver. "
            f"Under the approved 2027 rail-window compression and shipper-class schedules, projected yard crane rehandle-overrun hours peak at TOR-05 Toronto-Vaughan at {T['TOR-05']['s2_golden']:.2f} hours per 1,000 lifts, versus {T['MTL-06']['s2_golden']:.2f} hours at MTL-06 Montreal and {T['CGY-03']['s2_golden']:.2f} hours at CGY-03 Calgary. "
            f"Under the approved simultaneous three-window 2027 gate surcharge schedule, projected diverted gate volume peaks at HAL-07 Halifax at {T['HAL-07']['s3_golden']:.2f} TEUs per 1,000 baseline lifts, versus {T['MTL-06']['s3_golden']:.2f} TEUs at MTL-06 Montreal and {T['WPG-04']['s3_golden']:.2f} TEUs at WPG-04 Winnipeg."
        ),
        "",
    ]

    # 2. Supplementary Questions
    lines += [
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['json']}",
        "Structured rollout-tracker JSON holding the 2027 Wave-1 modernization sequence, 110 crew-week utilization, and all seven terminals' expected 2027 stream estimates with bands and wave assignments.",
        "",
        "1. Expected 2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff penalty per 1,000 lifts (CAD thousands per 1,000 lifts):",
    ]
    for ch, g in zip("abcdefg", TERMINALS):
        rec = T[g]
        lines.append(f"   {ch}. {g} ({rec['terminal_name']}): CAD {rec['s1_golden']:.2f} thousand (band CAD {_fmt_band(rec['s1_band'])} thousand).")

    lines += [
        "",
        "2. Expected 2027 yard crane rehandle-overrun hours per 1,000 lifts under APPROVED_2027 rail-window compression and shipper-class mix:",
    ]
    for ch, g in zip("abcdefg", TERMINALS):
        rec = T[g]
        lines.append(f"   {ch}. {g} ({rec['terminal_name']}): {rec['s2_golden']:.2f} hours (band {_fmt_band(rec['s2_band'])} hours).")

    lines += [
        "",
        "3. Expected 2027 diverted gate TEUs per 1,000 baseline lifts under APPROVED_2027 simultaneous multi-window gate surcharges:",
    ]
    for ch, g in zip("abcdefg", TERMINALS):
        rec = T[g]
        lines.append(f"   {ch}. {g} ({rec['terminal_name']}): {rec['s3_golden']:.2f} TEUs (band {_fmt_band(rec['s3_band'])} TEUs).")

    lines += [
        "",
        f"### {WD.GOLDEN_FILES['xlsx']}",
        "Eight-sheet formula-driven Excel workbook backing up the Wave-1 decision, statutory exposure build, fitted terminal models, chronological 2026 verification checks, rival routes, and archive reconciliation.",
        "",
        "4. Chronological 2024 to 2025 trained, observable 2026 verification RMSEs across all three streams:",
        f"   a. Held-out 2026 Day-0 activated cohort penalty RMSE: fitted time-dependent hazard CAD {FAL['f1_golden']:.2f} thousand per 1,000 lifts versus static final-lane T-learner CAD {FAL['f1_rigorous_tlearner']:.2f} thousand, static IPW CAD {FAL['f1_static_ipw']:.2f} thousand, direct final-lane mean CAD {FAL['f1_direct']:.2f} thousand, and pooled-slope time-dependent hazard CAD {FAL['f1_pooled_td']:.2f} thousand.",
        f"   b. Held-out 2026 outer-tail compression agreement turnaround RMSE (absolute compression at least 10%): fitted per-class curved model {FAL['f2_golden']:.2f} hours per 1,000 lifts versus historical class-mix reweighting {FAL['f2_rigorous_clsmix']:.2f} hours, additive linear compression {FAL['f2_additive_lin']:.2f} hours, and class-pooled quadratic compression {FAL['f2_pooled_quad']:.2f} hours.",
        f"   c. Held-out late-2026 simultaneous multi-window surcharge total-TEU RMSE: fitted 3x3 cross-price system {FAL['f3_golden']:.2f} TEUs per 1,000 baseline lifts versus own-price quadratic-controlled regression {FAL['f3_rigorous_ownquad']:.2f} TEUs, direct own-price log-log regression {FAL['f3_direct_own']:.2f} TEUs, and pooled cross-window elasticity {FAL['f3_pooled_cross']:.2f} TEUs.",
        f"   d. Composite normalized 2026 verification error ratio (fitted model = 1.00): rigorous standard defaults {FAL['comp_rigorous']:.2f} times, direct raw defaults {FAL['comp_direct']:.2f} times, pooled one-step adjustments {FAL['comp_pooled']:.2f} times, and uniform over-corrections {FAL['comp_over_all']:.2f} times.",
        "",
    ]

    # 3. Step-by-Step (STRICT zero cross-step citations inside steps 1, 2, 3!)
    lines += [
        "## Step-by-Step",
        "",
        "Independent step 1: Expected 2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff penalty per 1,000 lifts",
        (
            f"1. Reconciled `import_container_dwell_2024_2026.csv` ({C['dwell_raw_rows']:,} raw rows; {C['dwell_dups_dropped']:,} exact `spell_id` duplicates removed leaving {C['dwell_clean_rows']:,} container stays, {C['dwell_legacy_remapped']:,} legacy Q1 2024 codes mapped via `terminal_code_crosswalk.csv`) and joined `priority_lane_activations_2024_2026.csv` ({C['activations_rows']:,} activation events) on `spell_id` per Standard {WD.STANDARD_ID} Section 1.2."
        ),
        (
            f"2. Checked the hurried static final-lane estimators conditioned on `final_lane == PRIORITY_LANE` over the four container covariates (`customs_risk_score`, `vessel_delay_hrs`, `container_equipment`, `operating_season`): despite a clean passive 2026 cross-validation R^2 of {FAL['s1_static_cv26_r2']:.3f}, the quadratic T-learner projects VAN-01 at CAD {T['VAN-01']['s1_rigorous']:.2f} thousand, PRU-02 at CAD {T['PRU-02']['s1_rigorous']:.2f} thousand, and MTL-06 at CAD {T['MTL-06']['s1_rigorous']:.2f} thousand (direct final-lane mean: CAD {T['VAN-01']['s1_direct']:.2f} thousand, CAD {T['PRU-02']['s1_direct']:.2f} thousand, CAD {T['MTL-06']['s1_direct']:.2f} thousand; static IPW: CAD {T['VAN-01']['s1_static_ipw']:.2f} thousand, CAD {T['PRU-02']['s1_static_ipw']:.2f} thousand, CAD {T['MTL-06']['s1_static_ipw']:.2f} thousand). Joining activation timestamps proves why those static fits are inverted: most priority activations occur mid-stay after hour 28 to 36 while early `EXPRESS_CLEAR` exits at VAN-01 and early `RAIL_CUTOFF_MISS` exits at PRU-02 leave under `STANDARD` beforehand, creating two-way immortal-time bias. On observable 2026 Day-0 activated cohorts (`hours_since_discharge < 4`), the static T-learner suffers RMSE CAD {FAL['f1_rigorous_tlearner']:.2f} thousand versus CAD {FAL['f1_golden']:.2f} thousand for the time-dependent model."
        ),
        (
            f"3. Expanded every container stay into 4-hour person-period intervals across the 72-hour dwell horizon (`hours_since_discharge` coding exact fractional priority-lane exposure in each bin) and fitted per-terminal three-outcome multinomial discrete-time competing-risks hazard models (`EXPRESS_CLEAR` vs `RAIL_CUTOFF_MISS` vs stay, surviving past 72 hours to `EXTENDED_STORAGE`) using 18 one-hot 4-hour bin indicators (no separate intercept) and z-score standardized continuous covariates (`customs_risk_score`, `vessel_delay_hrs`) with L2 penalty 0.0001 and L-BFGS-B maxiter 85 (full convergence sits tightly inside every Step 1 band), alongside per-terminal OLS penalty severity models on `RAIL_CUTOFF_MISS` and `EXTENDED_STORAGE` outcomes. Pooling the priority-lane hazard slope across terminals fails because treatment benefit varies sharply by yard (PRU-02 clearance log-odds {T['PRU-02']['s1_b_clr_dt']:.3f} vs VAN-01 {T['VAN-01']['s1_b_clr_dt']:.3f} and MTL-06 {T['MTL-06']['s1_b_clr_dt']:.3f}), mispricing PRU-02 at CAD {T['PRU-02']['s1_ofs']:.2f} thousand and failing the 2026 Day-0 check (RMSE CAD {FAL['f1_pooled_td']:.2f} thousand). Dropping the priority-lane effect altogether inflates MTL-06 to CAD {T['MTL-06']['s1_over']:.2f} thousand (2026 RMSE CAD {FAL['f1_over_noprio']:.2f} thousand)."
        ),
        (
            f"4. Integrated each terminal's fitted cause-specific hazards continuously from hour 0 under continuous PRIORITY_LANE assignment across all 6,000 terminal container covariate profiles (per Section 2.1) and verified convergence across 12 time-dependent estimators (4-hour, 6-hour, 8-hour, and 12-hour discrete-time multinomial, complementary log-log, binary logit, cubic time spline, 4-hour discrete-bin Breslow counting-process Cox PH, continuous-time piecewise-exponential MLE, doubly-robust Clone-Censor-Weight target-trial estimation, quadratic covariates, and Huber penalty severity)."
        ),
        (
            "5. Result: expected 2027 Day-0 PRIORITY_LANE residual penalty (CAD thousands per 1,000 lifts) is "
            + "; ".join(f"{g} {T[g]['s1_golden']:.2f} (band {_fmt_band(T[g]['s1_band'])})" for g in TERMINALS)
            + "."
        ),
        "",
        "Independent step 2: Expected 2027 yard crane rehandle-overrun hours per 1,000 lifts",
        (
            f"1. Reconciled `yard_turnaround_events_2024_2026.csv` ({C['turnaround_raw_rows']:,} raw rows; {C['turnaround_dups_dropped']:,} exact `turnaround_id` duplicates removed leaving {C['turnaround_clean_rows']:,} turnaround events, {C['turnaround_legacy_remapped']:,} legacy Q1 2024 codes mapped via `terminal_code_crosswalk.csv`), joined `shipper_service_agreements_2024_2026.csv` ({C['agreements_rows']:,} contract-year rows) on `agreement_id`, and read the ratified `APPROVED_2027` compression percentages and shipper-class shares from `terminal_operating_plan_2027.xlsx` (excluding `DRAFT_2026` per Section 1.2)."
        ),
        (
            f"2. Evaluated the hurried historical summaries: annual terminal rehandle means appear nearly flat across 2024 to 2026 (max annual span {FAL['s2_max_yr_mean_span_hrs']:.2f} hours) and historical terminal mean `window_compression_pct` sits tightly balanced between +{min(T[g]['s2_hist_comp_mean'] for g in TERMINALS):.2f}% and +{max(T[g]['s2_hist_comp_mean'] for g in TERMINALS):.2f}% in every yard, so reweighting historical `terminal x shipper_class` means to `APPROVED_2027` shares leaves TOR-05 at {T['TOR-05']['s2_rigorous']:.2f} hours, CGY-03 at {T['CGY-03']['s2_rigorous']:.2f} hours, and MTL-06 at {T['MTL-06']['s2_rigorous']:.2f} hours (unconditional terminal means: {T['TOR-05']['s2_direct']:.2f}, {T['CGY-03']['s2_direct']:.2f}, {T['MTL-06']['s2_direct']:.2f}). Even adding a pooled linear compression term yields an almost flat mean pooled slope ({FAL['s2_mean_pooled_lin_beta']:.2f} hours per 10 pct points) and mispredicts TOR-05 ({T['TOR-05']['s2_additive']:.2f}), CGY-03 ({T['CGY-03']['s2_additive']:.2f}), and MTL-06 ({T['MTL-06']['s2_additive']:.2f}), while a class-pooled quadratic mispredicts TOR-05 ({T['TOR-05']['s2_ofs']:.2f}), CGY-03 ({T['CGY-03']['s2_ofs']:.2f}), and MTL-06 ({T['MTL-06']['s2_ofs']:.2f}) because `EXPRESS_REEFER` (strongly positive convex response) and `HEAVY_BULK` (strongly negative response) cancel in pooled regressions. On observable 2026 outer-tail agreements (`|window_compression_pct| >= 10%`), historical class-mix reweighting and class-pooled quadratic suffer RMSE {FAL['f2_rigorous_clsmix']:.2f} and {FAL['f2_pooled_quad']:.2f} hours versus {FAL['f2_golden']:.2f} hours for per-class curved fits."
        ),
        (
            f"3. Fitted per-terminal, per-shipper-class quadratic response regressions (`rehandle_overrun_hrs_per_1k ~ 1 + c + c^2 + air_celsius + yard_util_pct`, where `c = window_compression_pct / 10`), evaluated each class at its terminal's `APPROVED_2027` compression (`TOR-05 +16.0%`, `CGY-03 -14.0%`, `MTL-06 +16.0%`, all strictly inside observed historical agreement support `[{fig['constants']['s2_hist_comp_min_pct']:.1f}%, +{fig['constants']['s2_hist_comp_max_pct']:.1f}%]`) and 2024 to 2026 mean weather/utilization, and weighted by `APPROVED_2027` shipper-class shares per Section 2.2. Per-class linear fits omit the convex surge (`TOR-05 {T['TOR-05']['s2_cls_lin']:.2f}` hours), while applying the `EXPRESS_REEFER` curve uniformly across all cargo classes inflates `HEAVY_BULK`-dominated MTL-06 to {T['MTL-06']['s2_over']:.2f} hours (2026 tail RMSE {FAL['f2_over_exp_all']:.2f} hours)."
        ),
        (
            f"4. Verified convergence across 12 per-class nonlinear estimators (quadratic, cubic, hinge, B-spline, quartic OLS, Huber IRLS, Ridge, agreement-grain quadratic and cubic, local-quadratic kernel, inverse-variance WLS, and 2025 to 2026 subsample), all agreeing within {fig['constants']['s2_max_family_spread']:.2f} hours per 1,000 lifts."
        ),
        (
            "5. Result: expected 2027 yard crane rehandle-overrun hours per 1,000 lifts is "
            + "; ".join(f"{g} {T[g]['s2_golden']:.2f} (band {_fmt_band(T[g]['s2_band'])})" for g in TERMINALS)
            + "."
        ),
        "",
        "Independent step 3: Expected 2027 diverted gate TEUs per 1,000 baseline lifts",
        (
            f"1. Reconciled `terminal_gate_volumes_2024_2026.csv` ({C['gate_raw_rows']:,} raw rows; {C['gate_dups_dropped']:,} exact `gate_obs_id` duplicates removed leaving {C['gate_clean_rows']:,} daily terminal-window observations, {C['gate_legacy_remapped']:,} legacy Q1 2024 codes mapped via `terminal_code_crosswalk.csv`), expanded `gate_surcharge_tariffs_2024_2026.csv` ({C['tariffs_rows']:,} effective-dated schedule intervals) onto every terminal-date-window row to assemble the full three-window daily price vector `(PEAK_DAY, EVENING, OVERNIGHT)`, and read baseline and `APPROVED_2027` three-window tariffs from `terminal_operating_plan_2027.xlsx`."
        ),
        (
            f"2. Audited single-window own-price log-log regressions (`log(teu_volume_k) ~ log(fee_k) + controls`): because 2024 to 2025 tariffs moved staggered one window at a time, single-window regressions appear textbook-healthy (mean R^2 = {FAL['s3_own_mean_r2']:.3f}, minimum |t| = {FAL['s3_own_min_t']:.1f}) yet predict WPG-04 at {T['WPG-04']['s3_rigorous']:.2f} TEUs, HAL-07 at {T['HAL-07']['s3_rigorous']:.2f} TEUs, and MTL-06 at {T['MTL-06']['s3_rigorous']:.2f} TEUs (direct own-price: {T['WPG-04']['s3_direct']:.2f}, {T['HAL-07']['s3_direct']:.2f}, {T['MTL-06']['s3_direct']:.2f}; own-price Poisson GLM: {T['WPG-04']['s3_own_pois']:.2f}, {T['HAL-07']['s3_own_pois']:.2f}, {T['MTL-06']['s3_own_pois']:.2f}). Across the 6 lockstep simultaneous multi-window surcharge episodes in late 2026 (2026-09-23 to 2026-12-18, scaled per 1,000 2024 to 2025 mean daily TEUs), own-price regression fails catastrophically (RMSE {FAL['f3_rigorous_ownquad']:.2f} TEUs vs {FAL['f3_golden']:.2f} TEUs for the 3x3 system) because WPG-04 drayage shifts strongly between windows (mean cross-elasticity +{T['WPG-04']['s3_cross_eta']:.3f}) while HAL-07 exhibits strong dual-turn complementarity (mean cross-elasticity {T['HAL-07']['s3_cross_eta']:.3f})."
        ),
        (
            f"3. Fitted per-terminal multivariate 3x3 log-log demand systems regressing each window's `log(teu_volume)` jointly on all three log window surcharges plus `rail_freight_index`, `holiday_status`, and annual Fourier seasonality (`sin` and `cos` on elapsed day index `(obs_date - 2024-01-01).days / 365.25`). Pooling cross-window elasticity across terminals averages WPG-04 substitutes against HAL-07 complements and fails badly (`WPG-04 {T['WPG-04']['s3_ofs']:.2f}`, `HAL-07 {T['HAL-07']['s3_ofs']:.2f}`, `MTL-06 {T['MTL-06']['s3_ofs']:.2f}`, 2026 simultaneous RMSE {FAL['f3_pooled_cross']:.2f}), while imposing HAL-07 complementarity across all yards over-corrects MTL-06 to {T['MTL-06']['s3_over']:.2f} TEUs (2026 RMSE {FAL['f3_over_hal_comp']:.2f})."
        ),
        (
            "4. Evaluated baseline versus `APPROVED_2027` total daily TEUs across all three windows at each terminal's 2024 to 2026 mean covariates per Section 2.3 and verified stability across 12 multivariate 3x3 estimators (log-log OLS, weighted SUR, Poisson GLM, Gamma GLM, Huber IRLS, Ridge, first-differenced log-log, Slutsky-symmetric constrained 3x3, volume-weighted WLS, 12-quarter fixed effects added alongside annual Fourier seasonality, quadratic controls, and 2025 to 2026 subsample)."
        ),
        (
            "5. Result: expected 2027 diverted gate TEUs per 1,000 baseline lifts is "
            + "; ".join(f"{g} {T[g]['s3_golden']:.2f} (band {_fmt_band(T[g]['s3_band'])})" for g in TERMINALS)
            + "."
        ),
        "",
        "Combine",
        (
            f"Per Standard {WD.STANDARD_ID} Section 1.3, each terminal's unrounded 2027 annual operational exposure per 1,000 lifts combines the three independent step outputs linearly as `E_g = 1.00 * S1_g + 0.45 * S2_g + 0.25 * S3_g`: "
            f"TOR-05 CAD {T['TOR-05']['total_exposure_cad_k']:.2f} thousand ({T['TOR-05']['crew_weeks']} crew-weeks), "
            f"HAL-07 CAD {T['HAL-07']['total_exposure_cad_k']:.2f} thousand ({T['HAL-07']['crew_weeks']} crew-weeks), "
            f"PRU-02 CAD {T['PRU-02']['total_exposure_cad_k']:.2f} thousand ({T['PRU-02']['crew_weeks']} crew-weeks), "
            f"MTL-06 CAD {T['MTL-06']['total_exposure_cad_k']:.2f} thousand ({T['MTL-06']['crew_weeks']} crew-weeks), "
            f"CGY-03 CAD {T['CGY-03']['total_exposure_cad_k']:.2f} thousand ({T['CGY-03']['crew_weeks']} crew-weeks), "
            f"WPG-04 CAD {T['WPG-04']['total_exposure_cad_k']:.2f} thousand ({T['WPG-04']['crew_weeks']} crew-weeks), and "
            f"VAN-01 CAD {T['VAN-01']['total_exposure_cad_k']:.2f} thousand ({T['VAN-01']['crew_weeks']} crew-weeks). "
            f"Greedy descending sequencing under the {fig['wave1_cap_crew_weeks']} crew-week national cap selects TOR-05, HAL-07, and PRU-02 ({fig['wave1_crew_weeks_used']} crew-weeks utilized, {fig['wave1_crew_weeks_slack']} remaining; any fourth terminal requires at least 34 more crew-weeks, exceeding 110) and defers MTL-06, CGY-03, WPG-04, and VAN-01 to 2028 Wave 2."
        ),
        (
            f"Independence and robustness checks confirm every single step is required and no reasonable variant moves the schedule: dropping only Step 1 to the static T-learner flips Wave 1 to {', '.join(RT['drop_S1']['wave1_ordered'])}; dropping only Step 2 to class-mix reweighting flips Wave 1 to {', '.join(RT['drop_S2']['wave1_ordered'])}; dropping only Step 3 to single-window own-price regression flips Wave 1 to {', '.join(RT['drop_S3']['wave1_ordered'])}; dropping all three defaults together flips Wave 1 completely to {', '.join(RT['rigorous']['wave1_ordered'])}. "
            f"Uniform over-corrections also break the schedule: dropping the Step 1 priority-lane benefit inflates MTL-06 to CAD {RT['over_S1']['totals']['MTL-06']:.2f} thousand ({', '.join(RT['over_S1']['wave1_ordered'])}); applying the Step 2 EXPRESS_REEFER curve uniformly inflates MTL-06 to CAD {RT['over_S2']['totals']['MTL-06']:.2f} thousand ({', '.join(RT['over_S2']['wave1_ordered'])}); imposing Step 3 HAL-07 complementarity uniformly raises MTL-06 to CAD {RT['over_S3']['totals']['MTL-06']:.2f} thousand and WPG-04 into Wave 1 ({', '.join(RT['over_S3']['wave1_ordered'])}). "
            f"Across all {fig['cartesian_combos']:,} Cartesian crosses of the 12 valid estimators per step (36 single-step variants), 0 flips occur: the golden Rank-3 to Rank-4 gap is CAD {fig['golden_gap34_cad_k']:.2f} thousand (PRU-02 vs MTL-06), the worst Cartesian gap is CAD {fig['worst_cartesian_margin']:.2f} thousand, and the tightest terminal margin-to-maximum-Cartesian-deviation ratio is {fig['nearest_margin_ratio_maxdev']:.2f} times ({fig['nearest_margin_terminal']}). All deterministic L-BFGS-B, OLS, WLS, and IRLS fits require no random sampling seed."
        ),
        "",
    ]

    # 4. Alternative Answers / Paths
    lines += [
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Step 1 4-hour discrete-bin Breslow counting-process Cox PH (L2 penalty 0.0001): VAN-01 CAD {V1['ag_cox_td']['VAN-01']:.2f} thousand, PRU-02 CAD {V1['ag_cox_td']['PRU-02']:.2f} thousand, MTL-06 CAD {V1['ag_cox_td']['MTL-06']:.2f} thousand (all inside Step 1 bands; continuous-time Breslow or Efron Cox PH sits even closer to the primary fit and preserves the exact Wave-1 sequence TOR-05, HAL-07, PRU-02).",
        f"2. Step 1 continuous-time piecewise-exponential cause-specific hazard MLE (6 intervals of 12 hours split at exact activation timestamps): VAN-01 CAD {V1['pwe_td_mle']['VAN-01']:.2f} thousand, PRU-02 CAD {V1['pwe_td_mle']['PRU-02']:.2f} thousand, MTL-06 CAD {V1['pwe_td_mle']['MTL-06']:.2f} thousand (inside bands; exact Wave-1 sequence).",
        f"3. Step 1 doubly-robust Clone-Censor-Weight target-trial estimation (augmenting the fitted discrete-time hazard outcome model over Day-0 activations under 4 hours, with propensity scores clipped to 0.01 to 0.99 and IPW weights capped at 30) or 8-hour and 12-hour fractional-exposure discrete-time multinomial fits: PRU-02 CAD {V1['ccw_dr']['PRU-02']:.2f} / {V1['dt_logit_8h']['PRU-02']:.2f} / {V1['dt_logit_12h']['PRU-02']:.2f} thousand, VAN-01 CAD {V1['ccw_dr']['VAN-01']:.2f} / {V1['dt_logit_8h']['VAN-01']:.2f} / {V1['dt_logit_12h']['VAN-01']:.2f} thousand (inside bands; exact Wave-1 sequence).",
        f"4. Step 2 per-class cubic B-spline OLS, agreement-grain quadratic OLS, or local-quadratic kernel regression: TOR-05 {V2['cls_bspline_ols']['TOR-05']:.2f} / {V2['cls_quad_agr']['TOR-05']:.2f} / {V2['cls_local_quad']['TOR-05']:.2f} hours, CGY-03 {V2['cls_bspline_ols']['CGY-03']:.2f} / {V2['cls_quad_agr']['CGY-03']:.2f} / {V2['cls_local_quad']['CGY-03']:.2f} hours, MTL-06 {V2['cls_bspline_ols']['MTL-06']:.2f} / {V2['cls_quad_agr']['MTL-06']:.2f} / {V2['cls_local_quad']['MTL-06']:.2f} hours (inside bands; exact Wave-1 sequence).",
        f"5. Step 3 multivariate 3x3 Poisson GLM, Gamma GLM, or Slutsky share-weighted symmetric 3x3 log-log: HAL-07 {V3['poisson_glm_3p']['HAL-07']:.2f} / {V3['gamma_glm_3p']['HAL-07']:.2f} / {V3['sym_cross_3p']['HAL-07']:.2f} TEUs, WPG-04 {V3['poisson_glm_3p']['WPG-04']:.2f} / {V3['gamma_glm_3p']['WPG-04']:.2f} / {V3['sym_cross_3p']['WPG-04']:.2f} TEUs, MTL-06 {V3['poisson_glm_3p']['MTL-06']:.2f} / {V3['gamma_glm_3p']['MTL-06']:.2f} / {V3['sym_cross_3p']['MTL-06']:.2f} TEUs (inside bands; exact Wave-1 sequence).",
        f"6. Step 3 12-quarter fixed-effects 3x3 log-log (added alongside annual Fourier seasonality) or first-differenced 3x3 log-log: HAL-07 {V3['quarterly_fe_3p']['HAL-07']:.2f} / {V3['first_diff_3p']['HAL-07']:.2f} TEUs, WPG-04 {V3['quarterly_fe_3p']['WPG-04']:.2f} / {V3['first_diff_3p']['WPG-04']:.2f} TEUs, MTL-06 {V3['quarterly_fe_3p']['MTL-06']:.2f} / {V3['first_diff_3p']['MTL-06']:.2f} TEUs (all 1,728 Cartesian crosses preserve exact Wave-1 call TOR-05, HAL-07, PRU-02).",
        "",
        "Tempting wrong approaches:",
        f"1. Static covariate-adjusted final-lane T-learner or IPW on Step 1 (PRU-02 CAD {T['PRU-02']['s1_rigorous']:.2f} thousand, VAN-01 CAD {T['VAN-01']['s1_rigorous']:.2f} thousand, MTL-06 CAD {T['MTL-06']['s1_rigorous']:.2f} thousand; flips Wave 1 to {', '.join(RT['drop_S1']['wave1_ordered'])}): ruled out by Standard {WD.STANDARD_ID} Section 2.1 (Day-0 gate-in continuous PRIORITY_LANE estimand), `priority_lane_activations_2024_2026.csv` proving mid-stay activation timing after early exits into STANDARD, and 2026 Day-0 verification RMSE CAD {FAL['f1_rigorous_tlearner']:.2f} thousand vs CAD {FAL['f1_golden']:.2f} thousand.",
        f"2. Historical shipper-class mix reweighting on Step 2 (TOR-05 {T['TOR-05']['s2_rigorous']:.2f} hours, CGY-03 {T['CGY-03']['s2_rigorous']:.2f} hours, MTL-06 {T['MTL-06']['s2_rigorous']:.2f} hours; flips Wave 1 to {', '.join(RT['drop_S2']['wave1_ordered'])}) or single-window own-price regression on Step 3 (WPG-04 {T['WPG-04']['s3_rigorous']:.2f} TEUs, HAL-07 {T['HAL-07']['s3_rigorous']:.2f} TEUs; flips Wave 1 to {', '.join(RT['drop_S3']['wave1_ordered'])}): ruled out by Standard {WD.STANDARD_ID} Sections 2.2 and 2.3 (approved 2027 rail-window compression and simultaneous multi-window surcharge schedules) and 2026 verification RMSEs ({FAL['f2_rigorous_clsmix']:.2f} vs {FAL['f2_golden']:.2f} hours; {FAL['f3_rigorous_ownquad']:.2f} vs {FAL['f3_golden']:.2f} TEUs).",
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md"
    return text


def main():
    fig = _load_figures()
    txt = build_submission(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"Wrote {SUB_PATH} ({len(txt):,} bytes)")


if __name__ == "__main__":
    main()
