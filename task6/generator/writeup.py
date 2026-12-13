#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 17): Emit task6/submission.md strictly from
task6/generator/figures.json in exact 2026-12-07 client paste order:
  - ## Tags (not pasted)
  - ## Final Recommendation (no figure in sentence 1; only single-step figures thereafter)
  - ## Supplementary Questions (4 multi-faceted asks grouped by golden file)
  - ## Step-by-Step (Independent step 1..4 ending on Result:, plus Combine)
  - ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)
Zero em/en dashes, zero markdown tables, zero filler words, 100% figures_check.py clean.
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

LINES = WD.LINES
LETTERS = ["a", "b", "c", "d", "e", "f"]


def _band_str(bd):
    return f"{bd[0]:.1f} to {bd[1]:.1f}"


def _format_result_list(vals, bands, unit):
    parts = [f"{ln} {vals[ln]:.1f} (band {_band_str(bands[ln])})" for ln in LINES]
    return f"{unit}: " + "; ".join(parts) + "."


def build_submission(fig):
    winner = fig["winner"]
    ordered = fig["ordered_lines"]
    runner_up = fig["runner_up"]
    rejected = ", ".join(ordered[1:-1]) + f", and {ordered[-1]}"

    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    s4 = fig["step4"]
    g1, g2, g3, g4 = s1["golden"], s2["golden"], s3["golden"], s4["golden"]
    b1, b2, b3, b4 = s1["bands"], s2["bands"], s3["bands"], s4["bands"]
    f1, f2, f3, f4 = s1["f1"], s2["f2"], s3["f3"], s4["f4"]
    fal = fig["falsification"]
    au = fig["audit"]
    rt = fig["routes"]
    lt = fig["lines"]
    cart = fig["cartesian"]

    # Pick representative valid variant values from figures.json
    v1_wls = s1["variants"]["v05_wls_e2"]
    v1_st = s1["variants"]["v11_student_t18"]
    v2_gam = s2["variants"]["v02_gamma_brittle"]
    v2_emp = s2["variants"]["v04_emp_duc_conv"]
    v3_sim = s3["variants"]["v07_simpson_M25"]
    v3_mc = s3["variants"]["v11_mc_ar1_3h"]
    v4_pca = s4["variants"]["v03_pca1_cm_mad"]
    v4_z40 = s4["variants"]["v09_z_thresh_40"]
    v1_emp = s1["variants"]["v12_empirical_std_resid"]
    v2_2425 = s2["variants"]["v11_window_24_25"]
    v3_2425 = s3["variants"]["v12_window_24_25"]
    v4_sd = s4["variants"]["v05_med_cm_sd"]

    lines = []

    # -------------------------------------------------------------------------
    # 0. Tags (not pasted)
    # -------------------------------------------------------------------------
    lines.extend([
        "## Tags",
        "Domain: General Statistics & Data Science",
        "Subdomain: Exploratory Data Analysis & Distribution Assessment",
        "Task type: Production-line quality distribution modeling and overhaul allocation",
        "Analysis type: Descriptive & Distribution",
        "",
    ])

    # -------------------------------------------------------------------------
    # 1. Final Recommendation (no figure in sentence 1; ONLY single-step figures after)
    # -------------------------------------------------------------------------
    lines.extend([
        "## Final Recommendation",
        f"Assign Krakowskie Zaklady Optyki Precyzyjnej's single 2026 metrology overhaul slot to {winner}, rejecting overhaul allocation to {rejected}.",
        f"Under the ratified 2026 production schedules, {winner} projects {g1[winner]:.1f} annealing birefringence rejects per 1,000 finished blanks, {g2[winner]:.1f} grinding sub-surface crack rejects per 1,000 finished blanks, {g3[winner]:.1f} sustained 3-hour wavefront exceedance hours per 1,000 active operating hours, and {g4[winner]:.1f} line-originated slurry-contamination scratch blanks per 1,000 planned blanks.",
        f"Across the five retained lines, Tarnow Flint posts {g2['Tarnow Flint']:.1f} grinding crack rejects alongside {g1['Tarnow Flint']:.1f} birefringence rejects and {g3['Tarnow Flint']:.1f} wavefront hours, Gdansk Fluorite posts {g4['Gdansk Fluorite']:.1f} originated scratch blanks alongside {g3['Gdansk Fluorite']:.1f} wavefront hours, Krakow Crown posts {g3['Krakow Crown']:.1f} wavefront hours alongside {g1['Krakow Crown']:.1f} birefringence rejects, Poznan Barium posts {g4['Poznan Barium']:.1f} originated scratch blanks alongside {g1['Poznan Barium']:.1f} birefringence rejects, and Lublin Zinc remains lowest across all four defect distributions.",
        "",
    ])

    # -------------------------------------------------------------------------
    # 1b. How is each model stumped? (mandatory once Response 1 is saved)
    # -------------------------------------------------------------------------
    run1_path = os.path.join(TASK_DIR, "runs", "arch17_round1_run1.md")
    if os.path.exists(run1_path):
        lines.extend([
            "## How is each model stumped?",
            "",
            "### Independent step 1: Projected 2026 annealing birefringence exceedance rates (> 18.0 nm/cm per 1,000 finished blanks)",
            "",
            f"**Where it fails.** Response 1 filed Gdansk Fluorite at 257.464270 per 1,000 blanks (golden {g1['Gdansk Fluorite']:.1f}, band {_band_str(b1['Gdansk Fluorite'])}) and Lublin Zinc at 7.625505 (golden {g1['Lublin Zinc']:.1f}, band {_band_str(b1['Lublin Zinc'])}), while landing the other four lines inside band (Wroclaw Silica 221.990596, Krakow Crown 40.202033, Tarnow Flint 20.339704, Poznan Barium 28.610934). Although Response 1 recognized predecessor-driven variance inflation inside Kiln A, it split Kiln B and Kiln C on soak temperature alone rather than applying the shared-chamber thermal-step mechanism uniformly across all three kilns: \"B/C split at 550 C (historical clusters end 545.33, resume 558.00); low B/C σ decreases log-linearly with soak; means carry soak/dwell slopes; apparent line-switch terms rejected as soak-cluster confounding.\" That inflated Gdansk Fluorite by +154.55 per 1,000 blanks and flipped the overhaul call from Wroclaw Silica (530.79 PLN k) to Gdansk Fluorite (556.160984 PLN k vs Wroclaw Silica 528.408226 PLN k).",
            "",
            f"**Why it's fair.** The physical shared-chamber layout across all three annealing chambers (Kiln A, Kiln B, Kiln C) sits openly in `kzop_2026_overhaul_notice.pdf` section 2.1, `krakow_metrology_review_minutes_dec2025.docx` section 2, `kiln_chamber_run_sequence_2023_2025.csv` (936 chamber runs), `annealing_birefringence_blanks_2023_2025.csv` (28,080 blanks), and `kiln_campaign_schedule_2026.csv` (312 ratified runs). However, post-run triage and Holistic Audit v6 also documented an identifiability defect in Kiln B history: because Kiln B alternated 568 C and 540 C across 2023-2025 with zero historical flat high-temperature runs (`corr(T, u_up) = 0.98864`), Response 1's 550 C regime split achieved nearly identical 2025 Gdansk holdout calibration (NLL 2.17523 vs golden 2.16803; Brier 0.19569 vs 0.19555) and diverged only when the 2026 schedule moved Gdansk Fluorite onto flat `dt = 0` runs, making the Step 1 call flip a `defensible_alternative` (`not_pinned`) rather than a clean analytical stump.",
            "",
            f"**Why it takes reasoning.** Identifying asymmetric cool-down variance inflation alongside warm-up mean shifts across interleaved shared-chamber schedules requires testing whether a single physical chamber-ramp law generalizes across all three chambers rather than fitting chamber-specific temperature cutoffs. Even after spotting \"predecessor-driven variance inflation, not a mean switch\" in Kiln A, stopping at a binary post-high indicator in Kiln A and a 550 C temperature split in Kiln B/C produces the wrong 2026 Gdansk projection (257.46 vs {g1['Gdansk Fluorite']:.1f}) and reverses the overhaul decision.",
            "",
            f"**Independence and overall outcome.** Response 1 landed Independent step 3 (6/6 in band via forward first-passage/survival Gaussian AR(1) MLE), Independent step 4 (6/6 exact to six decimals via unaffected-line common-mode stripping and maintenance-checked onset), and Independent step 2 (5/6 in band via ductile-limit profile-NLL additive jump and skew-normal residuals), and missed only Independent step 1 on Gdansk Fluorite and Lublin Zinc (calling Gdansk Fluorite at 556.160984 PLN k instead of Wroclaw Silica at {lt[winner]['B_pln_k']:.2f} PLN k). Because Response 1 solved three of four independent steps (0.63 strict / 0.95 fair on Holistic Audit v6, well above the 0.50 bar) and its sole call flip stemmed from Kiln B historical collinearity rather than a clean analytical stump, Architecture 17 does not meet the bar and routes to REDESIGN.",
            "",
        ])

    # -------------------------------------------------------------------------
    # 2. Supplementary Questions (grouped by golden file, 4 asks, single-step figures only)
    # -------------------------------------------------------------------------
    lines.extend([
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['workbook']}",
        "Nine-tab engineering workbook holding the line ranking, archive audit, four fitted 2026 distribution schedules, 2025 holdout checks, and sensitivity tables.",
        "",
        "1. Projected 2026 annealing birefringence exceedance rates strictly above 18.0 nm/cm per 1,000 finished blanks (sheet Kiln Annealing):",
    ])
    for ch, ln in zip(LETTERS, LINES):
        lines.append(f"   {ch}. {ln}: {g1[ln]:.1f} per 1,000 finished blanks (band {_band_str(b1[ln])}).")

    lines.extend([
        "",
        "2. Projected 2026 grinding sub-surface micro-crack exceedance rates strictly above 12.0 um per 1,000 finished blanks (sheet Grinding Cracks):",
    ])
    for ch, ln in zip(LETTERS, LINES):
        lines.append(f"   {ch}. {ln}: {g2[ln]:.1f} per 1,000 finished blanks (band {_band_str(b2[ln])}).")

    lines.extend([
        "",
        "3. Projected 2026 sustained 3-hour laser wavefront-RMS exceedance rates strictly above 43.0 nm per 1,000 active operating hours (sheet Wavefront Stability):",
    ])
    for ch, ln in zip(LETTERS, LINES):
        lines.append(f"   {ch}. {ln}: {g3[ln]:.1f} per 1,000 active operating hours (band {_band_str(b3[ln])}).")

    lines.extend([
        "",
        "4. Projected 2026 line-originated slurry-contamination scratch scrap rates per 1,000 planned finished blanks (sheet Slurry Loop Onset):",
    ])
    for ch, ln in zip(LETTERS, LINES):
        lines.append(f"   {ch}. {ln}: {g4[ln]:.1f} per 1,000 planned blanks (band {_band_str(b4[ln])}).")

    lines.extend([
        "",
        f"### {WD.GOLDEN_FILES['deck']}",
        "Seven-slide executive briefing deck opening on Slide 1 with the Wroclaw Silica overhaul call and charting all four fitted 2026 defect distributions, 2025 holdout verification checks, and sensitivity comparisons.",
        "",
    ])

    # -------------------------------------------------------------------------
    # 3. Step-by-Step (4 Independent steps + Combine; ZERO cross-step references inside 1..4)
    # -------------------------------------------------------------------------
    lines.extend([
        "## Step-by-Step",
        "",
        "Independent step 1: Projected 2026 annealing birefringence exceedance rates (> 18.0 nm/cm per 1,000 finished blanks)",
        f"1. Conformed `annealing_birefringence_blanks_2023_2025.csv` ({au['biref_blanks']['clean']:,} unique blank inspections after removing {au['biref_blanks']['dups']} duplicate `blank_id` rows) and `kiln_chamber_run_sequence_2023_2025.csv` ({au['kiln_seq']['clean']} unique chamber runs) in chronological `chamber_seq` order across Kiln A, Kiln B, and Kiln C, then filtered `kiln_campaign_schedule_2026.csv` to the {au['kiln_sched_2026']['ratified']} ratified 2026 runs ({52} runs per line) per `kzop_2026_overhaul_notice.pdf` section 1.2.",
        f"2. Computed physical inter-run thermal steps from the immediately preceding run in the same shared chamber (`u_up = max(0, T_curr - T_prev)` and `u_dn = max(0, T_prev - T_curr)`). While cool-down temperature drops produce no shift in mean birefringence, conditional residual variance expands asymmetrically with squared cool-down drop (`sig0^2 + phi_dn * u_dn^2`) whereas warm-up steps shift only the mean.",
        f"3. Fitted per-line asymmetric Gaussian location-scale MLEs across all {au['biref_blanks']['clean']:,} blanks and integrated exact tail probability strictly above 18.0 nm/cm across each line's 52 ratified 2026 runs. By contrast, hurried homoskedastic OLS drops cool-down steps and predicts {s1['shortcuts']['piecewise_mean_homosked']['Wroclaw Silica']:.1f} on Wroclaw Silica and {s1['shortcuts']['piecewise_mean_homosked']['Krakow Crown']:.1f} on Krakow Crown, while symmetric absolute-step variance inflates Krakow Crown to {s1['shortcuts']['symmetric_abs_dT_var']['Krakow Crown']:.1f}; the chronological 2023-2024 to 2025 chamber ramp-regime check rules out both rivals (RMSE {f1['golden_rmse']:.2f} vs {f1['homoskedastic_rmse']:.2f} homoskedastic, {f1['symmetric_var_rmse']:.2f} symmetric variance, and {f1['within_line_rmse']:.2f} within-line lag).",
        "4. Result: " + _format_result_list(g1, b1, "Expected 2026 annealing birefringence rejects (> 18.0 nm/cm) per 1,000 finished blanks"),
        "",
        "Independent step 2: Projected 2026 grinding sub-surface crack exceedance rates (> 12.0 um per 1,000 finished blanks)",
        f"1. Conformed `grinding_crack_runs_2023_2025.csv` ({au['crack_runs']['clean']:,} unique runs after removing {au['crack_runs']['dups']} duplicate `grind_run_id` rows), joined `slurry_lot_certificates_2023_2025.csv` ({au['slurry_certs']['clean']} certified lots) on `slurry_lot_id` to recover each batch's `ductile_limit_ms`, and filtered `grinding_slurry_schedule_2026.csv` to the {au['grind_sched_2026']['ratified']} ratified 2026 quarterly allocations per `kzop_2026_overhaul_notice.pdf` section 1.2.",
        "2. Partitioned historical runs into ductile operation (`wheel_speed_ms <= ductile_limit_ms`) and brittle-crossing operation (`wheel_speed_ms > ductile_limit_ms`). On ductile runs, crack depth follows a LogNormal baseline in downfeed and wheel speed; on crossing runs, brittle fracture convolves an additive Normal crack increment in microns onto the LogNormal ductile baseline rather than multiplying crack depth proportionally in log space.",
        f"3. Fitted per-line LogNormal ductile baselines and exact Gauss-Hermite additive convolution MLEs on crossing runs, then integrated exact probability strictly above 12.0 um equal-weighted across each line's four ratified 2026 quarters. By contrast, hurried multiplicative `log(Y)` crossing regression overstates high-downfeed Tarnow Flint at {s2['shortcuts']['multiplicative_log_Y']['Tarnow Flint']:.1f} (vs {g2['Tarnow Flint']:.1f}) and understates Wroclaw Silica at {s2['shortcuts']['multiplicative_log_Y']['Wroclaw Silica']:.1f} (vs {g2['Wroclaw Silica']:.1f}), while ignoring slurry crossing drops Wroclaw Silica to {s2['shortcuts']['no_crossing_smooth']['Wroclaw Silica']:.1f}; the chronological 2025 crossing downfeed-quartile check rules out both rivals (RMSE {f2['golden_rmse']:.2f} vs {f2['log_mult_rmse']:.2f} multiplicative and {f2['no_cross_rmse']:.2f} no-crossing).",
        "4. Result: " + _format_result_list(g2, b2, "Expected 2026 grinding sub-surface crack rejects (> 12.0 um) per 1,000 finished blanks"),
        "",
        "Independent step 3: Projected 2026 sustained 3-hour laser wavefront-RMS exceedance rates (> 43.0 nm per 1,000 active operating hours)",
        f"1. Conformed `wavefront_historian_events_2023_2025.csv` ({au['wavefront_events']['clean']:,} unique events after removing {au['wavefront_events']['dups']} duplicate `event_id` rows across 26,304 active operating hours per line over 1,096 days). Inspecting inter-event gaps reveals PLC deadband exception reporting paired with a 24-hour CompMax heartbeat: every gap strictly under 24 hours reflects a sharp line-specific deadband floor (`delta_g` ranging from {s3['params']['Wroclaw Silica']['inferred_delta_nm']:.1f} nm on Wroclaw Silica to {s3['params']['Gdansk Fluorite']['inferred_delta_nm']:.1f} nm on Gdansk Fluorite).",
        "2. Built the exact censored-Markov AR(1) likelihood via 21-point Gauss-Legendre quadrature over each unobserved deadband corridor `|X_t - anchor| < delta_g`, conditioning explicitly on the survival probability of staying inside the deadband through intermediate hours and either exiting on exception ticks or remaining inside on 24-hour heartbeat ticks.",
        f"3. Evaluated each line's exact stationary 3-consecutive-hour joint Gaussian exceedance probability `P(X_t > 43.0, X_{{t+1}} > 43.0, X_{{t+2}} > 43.0)` per 1,000 active operating hours per `kzop_2026_overhaul_notice.pdf` section 2.3. By contrast, hurried forward-fill/ZOH holds transient excursions flat across wide deadbands and inflates low-persistence Gdansk Fluorite from {g3['Gdansk Fluorite']:.1f} to {s3['shortcuts']['ffill_zoh_3h']['Gdansk Fluorite']:.1f}, linear interpolation inflates it to {s3['shortcuts']['linear_interp_3h']['Gdansk Fluorite']:.1f}, and uncensored irregular-time OU MLE distorts persistence across all lines (Krakow Crown {s3['shortcuts']['uncensored_ou_mle']['Krakow Crown']:.1f} vs {g3['Krakow Crown']:.1f}); the chronological 2025 inter-event wait duration check rules out both rivals (wait RMSE {f3['golden_wait_rmse']:.3f} hours vs {f3['uncens_ou_wait_rmse']:.3f} uncensored OU and {f3['ffill_ar1_wait_rmse']:.3f} forward-fill AR(1)).",
        "4. Result: " + _format_result_list(g3, b3, "Expected 2026 sustained 3-hour wavefront-RMS exceedances (> 43.0 nm) per 1,000 active operating hours"),
        "",
        "Independent step 4: Projected 2026 line-originated slurry-contamination scratch scrap rates (per 1,000 planned blanks)",
        f"1. Conformed `polishing_scratch_episodes_2023_2025.csv` ({au['scratch_episodes']['clean']} unique episodes), `slurry_loop_particle_telemetry_2023_2025.csv` ({au['particle_telemetry']['clean']:,} unique 2-hour inline particle readings across 13,152 ticks), and `polishing_maintenance_log_2023_2025.csv` ({au['maintenance_log']['clean']} scheduled isolation shutdowns), extracting ratified 2026 annual line volumes (`planned_blanks_k`) from `grinding_slurry_schedule_2026.csv` per `kzop_2026_overhaul_notice.pdf` section 2.4.",
        f"2. Masked active episode windows to isolate quiet-state loop ticks, removed line-specific quiet medians (ranging from {s4['params']['Wroclaw Silica']['quiet_median_ml']:.2f} /ml on Wroclaw Silica to {s4['params']['Poznan Barium']['quiet_median_ml']:.2f} /ml on Poznan Barium), stripped plant-wide common-mode supply drift via cross-line median at each 2-hour tick, and normalized each line's residual series by its quiet-tick MAD scale.",
        f"3. Attributed each episode's total loop-wide `scrapped_blanks` to the line showing the earliest sustained two-tick onset at `z >= 3.5` inside the pre-alarm propagation window, annualized over the 3-year archive, and normalized per 1,000 planned 2026 blanks. By contrast, hurried attribution to `initial_alarm_line` blames high-baseline downstream victim Poznan Barium at {s4['shortcuts']['initial_alarm_line']['Poznan Barium']:.1f} (vs {g4['Poznan Barium']:.1f}) and drops upstream source Wroclaw Silica to {s4['shortcuts']['initial_alarm_line']['Wroclaw Silica']:.1f} (vs {g4['Wroclaw Silica']:.1f}), while demeaned onset without common-mode stripping drops Wroclaw Silica to {s4['shortcuts']['demeaned_no_cm']['Wroclaw Silica']:.1f}; the observable 2025 scheduled-maintenance shutdown check rules out both rivals (loop clearance {f4['golden_clearance_pct']:.1f}% with {f4['golden_nonmatch_pct']:.1f}% false clearances and +{f4['golden_drop_z']:.2f} sigma drop vs {f4['alarm_clearance_pct']:.1f}% with {f4['alarm_nonmatch_pct']:.1f}% false clearances and +{f4['alarm_drop_z']:.2f} sigma drop for `initial_alarm_line`, and {f4['dem_clearance_pct']:.1f}% for demeaned unstripped onset).",
        "4. Result: " + _format_result_list(g4, b4, "Expected 2026 line-originated slurry-contamination scratch scrap per 1,000 planned blanks"),
        "",
        "Combine",
        f"1. Combined the four independent 2026 distributions using KZOP's contractual unit weights (`B_g = 0.48 * M1 + 0.55 * M2 + 0.50 * M3 + 0.48 * M4` PLN thousands per 1,000 finished blanks, excluding `polish_industrial_power_tariffs_2023_2025.csv` and `kzop_cullet_and_pad_inventory_2023_2025.xlsx` per `kzop_2026_overhaul_notice.pdf` section 3.1): {ordered[0]} {lt[ordered[0]]['B_pln_k']:.2f}, {ordered[1]} {lt[ordered[1]]['B_pln_k']:.2f}, {ordered[2]} {lt[ordered[2]]['B_pln_k']:.2f}, {ordered[3]} {lt[ordered[3]]['B_pln_k']:.2f}, {ordered[4]} {lt[ordered[4]]['B_pln_k']:.2f}, and {ordered[5]} {lt[ordered[5]]['B_pln_k']:.2f} PLN k.",
        f"2. Single-winner margin and independence: {winner} leads runner-up {runner_up} by +{fig['winner_margin_pln_k']:.2f} PLN k (the thinnest margin against any challenger). Dropping any single independent step flips the overhaul call to a different wrong line: dropping step 1 calls {rt['lattice']['S1']['winner']} ({rt['lattice']['S1']['burden'][rt['lattice']['S1']['winner']]:.2f} vs {winner} {rt['lattice']['S1']['burden'][winner]:.2f}), dropping step 2 calls {rt['lattice']['S2']['winner']} ({rt['lattice']['S2']['burden'][rt['lattice']['S2']['winner']]:.2f} vs {winner} {rt['lattice']['S2']['burden'][winner]:.2f}), dropping step 3 calls {rt['lattice']['S3']['winner']} ({rt['lattice']['S3']['burden'][rt['lattice']['S3']['winner']]:.2f} vs {winner} {rt['lattice']['S3']['burden'][winner]:.2f}), and dropping step 4 calls {rt['lattice']['S4']['winner']} ({rt['lattice']['S4']['burden'][rt['lattice']['S4']['winner']]:.2f} vs {winner} {rt['lattice']['S4']['burden'][winner]:.2f}); dropping any pair of steps or taking all four shortcuts also misses the call (rigorous shortcut route calls {rt['rigorous']['winner']} at {rt['rigorous']['burden'][rt['rigorous']['winner']]:.2f} vs {winner} {rt['rigorous']['burden'][winner]:.2f}).",
        f"3. Determinism and invariance: Across all 48 tested honest estimator variants (12 per stream) and all {cart['n_combinations']:,} Cartesian combinations, {winner} remains #1 with 0 flips and a worst-case margin of +{cart['min_margin_pln_k']:.2f} PLN k over {cart['worst_challenger']}. All 8 unit-weight +/- 10% perturbations hold {winner} #1, and the call holds across five independent generator seeds (61701 through 61705, fixed analysis seed {WD.SEED} for stochastic simulation sensitivity checks).",
        f"4. Composite observable 2025 falsification error confirms every model choice simultaneously: golden {fal['golden_composite']:.2f} vs direct shortcuts {fal['direct_composite']:.2f} ({fal['direct_ratio']:.2f}x worse) and rigorous shortcuts {fal['rigorous_composite']:.2f} ({fal['rigorous_ratio']:.2f}x worse).",
        "",
    ])

    # -------------------------------------------------------------------------
    # 4. Alternative Answers / Paths (<= 6 valid routes, exactly 2 tempting wrong approaches)
    # -------------------------------------------------------------------------
    lines.extend([
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Two-stage weighted least squares on squared annealing residuals (`sig0^2 + phi_dn * u_dn^2`) instead of joint location-scale MLE gives Wroclaw Silica {v1_wls['Wroclaw Silica']:.1f} and Krakow Crown {v1_wls['Krakow Crown']:.1f} per 1,000 blanks (inside step bands) and keeps {winner} #1.",
        f"2. Student-t location-scale annealing MLE gives Wroclaw Silica {v1_st['Wroclaw Silica']:.1f} and Gdansk Fluorite {v1_st['Gdansk Fluorite']:.1f} per 1,000 blanks (inside step bands) and keeps {winner} #1.",
        f"3. Fitting a Gamma brittle increment or empirical ductile-residual convolution in grinding gives Tarnow Flint {v2_gam['Tarnow Flint']:.1f} (Gamma) or {v2_emp['Tarnow Flint']:.1f} (empirical) and Wroclaw Silica {v2_gam['Wroclaw Silica']:.1f} or {v2_emp['Wroclaw Silica']:.1f} per 1,000 blanks (inside step bands) and keeps {winner} #1.",
        f"4. Using 25-point Simpson quadrature or 120,000-draw stochastic simulation (seed {WD.SEED}) for the censored-Markov wavefront AR(1) gives Gdansk Fluorite {v3_sim['Gdansk Fluorite']:.1f} (Simpson) or {v3_mc['Gdansk Fluorite']:.1f} (simulation) and Wroclaw Silica {v3_sim['Wroclaw Silica']:.1f} or {v3_mc['Wroclaw Silica']:.1f} per 1,000 active hours (inside step bands) and keeps {winner} #1.",
        f"5. Stripping slurry-loop common-mode drift via first principal component (`PCA-1`) or using a stricter `z >= 4.0` onset threshold gives Poznan Barium {v4_pca['Poznan Barium']:.1f} (`PCA-1`) or {v4_z40['Poznan Barium']:.1f} (`z >= 4.0`) and Wroclaw Silica {v4_pca['Wroclaw Silica']:.1f} or {v4_z40['Wroclaw Silica']:.1f} per 1,000 planned blanks (inside step bands) and keeps {winner} #1.",
        f"6. Combining empirical standardized annealing residuals ({v1_emp['Wroclaw Silica']:.1f}), 2024-2025 recency windows in grinding ({v2_2425['Wroclaw Silica']:.1f}) and wavefront ({v3_2425['Wroclaw Silica']:.1f}), and quiet-tick standard-deviation scaling in slurry onset ({v4_sd['Wroclaw Silica']:.1f}) places every Wroclaw Silica figure inside its step band and keeps {winner} #1 with zero flips across all {cart['n_combinations']:,} Cartesian crosses.",
        "",
        "Tempting wrong approaches:",
        f"1. Fitting homoskedastic annealing OLS (dropping zero-mean cool-down steps) or multiplicative `log(Y)` grinding crossing regression gives Wroclaw Silica {s1['shortcuts']['piecewise_mean_homosked']['Wroclaw Silica']:.1f} and Krakow Crown {s1['shortcuts']['piecewise_mean_homosked']['Krakow Crown']:.1f} in annealing (flipping the overhaul call to {rt['lattice']['S1']['winner']} at {rt['lattice']['S1']['burden'][rt['lattice']['S1']['winner']]:.2f} PLN k), or Tarnow Flint {s2['shortcuts']['multiplicative_log_Y']['Tarnow Flint']:.1f} and Wroclaw Silica {s2['shortcuts']['multiplicative_log_Y']['Wroclaw Silica']:.1f} in grinding (flipping the call to {rt['lattice']['S2']['winner']} at {rt['lattice']['S2']['burden'][rt['lattice']['S2']['winner']]:.2f} PLN k); both are ruled out by the chronological 2025 data checks pinned in `kzop_2026_overhaul_notice.pdf` section 3.2 (2025 ramp-regime RMSE {f1['homoskedastic_rmse']:.2f} vs golden {f1['golden_rmse']:.2f}, and 2025 downfeed-quartile RMSE {f2['log_mult_rmse']:.2f} vs golden {f2['golden_rmse']:.2f}).",
        f"2. Reconstructing irregular wavefront events by SCADA forward-fill/ZOH or attributing slurry scratch episodes to `initial_alarm_line` gives Gdansk Fluorite {s3['shortcuts']['ffill_zoh_3h']['Gdansk Fluorite']:.1f} sustained wavefront hours (flipping the call to {rt['lattice']['S3']['winner']} at {rt['lattice']['S3']['burden'][rt['lattice']['S3']['winner']]:.2f} PLN k) or Poznan Barium {s4['shortcuts']['initial_alarm_line']['Poznan Barium']:.1f} and Wroclaw Silica {s4['shortcuts']['initial_alarm_line']['Wroclaw Silica']:.1f} scratch scrap (flipping the call to {rt['lattice']['S4']['winner']} at {rt['lattice']['S4']['burden'][rt['lattice']['S4']['winner']]:.2f} PLN k, and {rt['rigorous']['burden'][rt['rigorous']['winner']]:.2f} PLN k when all four shortcuts combine); both are ruled out by `kzop_2026_overhaul_notice.pdf` sections 2.3, 2.4, and 3.2 and the observable 2025 data checks (inter-event wait RMSE {f3['ffill_ar1_wait_rmse']:.3f} and {f3['uncens_ou_wait_rmse']:.3f} vs golden {f3['golden_wait_rmse']:.3f} hours, and scheduled-maintenance shutdown loop clearance {f4['alarm_clearance_pct']:.1f}% with {f4['alarm_nonmatch_pct']:.1f}% false clearances vs golden {f4['golden_clearance_pct']:.1f}% with {f4['golden_nonmatch_pct']:.1f}% false clearances).",
        "",
    ])

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash found in submission.md"
    return text


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    txt = build_submission(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"Wrote {SUB_PATH} ({len(txt):,} bytes)")


if __name__ == "__main__":
    main()
