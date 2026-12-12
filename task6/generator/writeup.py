#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 16): Emit task6/submission.md strictly from
task6/generator/figures.json, conforming to submission-writeup (steps_block_check.py and
figures_check.py):
  - ## Tags
  - ## Final Recommendation (sentence 1 call only, zero figures; sentences 2-4 single-step
    figures only, zero Combine figures)
  - ## Supplementary Questions (grouped by deliverable filename, 4 asks, one step per figure)
  - ## Step-by-Step (Independent step 1..3 + Combine; zero cross-step mentions inside any step)
  - ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)
Zero em/en dashes, zero markdown tables, zero decimal-attached k/x, zero Clause, zero Monte Carlo.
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

STREAMS = WD.STREAMS


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def _join_and(items):
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + ", and " + items[-1]


def build_submission(fig):
    S = fig["streams"]
    CL = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    V1 = fig["variants_s1"]
    V2 = fig["variants_s2"]
    V3 = fig["variants_s3"]

    g = fig["dial_groups"]
    d30 = _join_and(g["EUR 30/kt"])
    d24 = _join_and(g["EUR 24/kt"])
    d18 = _join_and(g["EUR 18/kt"])

    call_sentence = (
        f"For 2026 under the {WD.SPEC_NAME}, set quality-guarantee surcharge dials to EUR 30 per "
        f"kilotonne for {d30}, EUR 24 per kilotonne for {d24}, and EUR 18 per kilotonne for {d18}, "
        f"with no mineral stream placed on the EUR 12 per kilotonne level."
    )

    lines = []
    # 0. Tags
    lines += [
        "## Tags",
        "Domain: General Statistics & Data Science",
        "Subdomain: Exploratory Data Analysis & Distribution Assessment",
        "Task type: Industrial Bulk-Mineral Quality Distribution Modeling and Surcharge Dial Setting",
        "Analysis type: Descriptive & Distribution",
        "",
    ]

    # 1. Final Recommendation (sentence 1 call only; sentences 2-4 single-step figures only, zero Combine figures!)
    lines += [
        "## Final Recommendation",
        (
            f"{call_sentence} "
            f"True 64-tonne commercial barge-lot impurity rejection above 14.0 reaches "
            f"{S['Quartz Sand']['s1_golden']:.2f} per 1,000 lots on Quartz Sand, "
            f"{S['Dolomite Gravel']['s1_golden']:.2f} on Dolomite Gravel, and "
            f"{S['Feldspar Fines']['s1_golden']:.2f} on Feldspar Fines. "
            f"Expected 2026 stale-certificate fallback exposure reaches "
            f"{S['Dolomite Gravel']['s2_golden']:.2f} hours per 1,000 analyzer operating hours on Dolomite Gravel and "
            f"{S['Apatite Concentrate']['s2_golden']:.2f} on Apatite Concentrate, dropping to "
            f"{S['Olivine Grit']['s2_golden']:.2f} on Olivine Grit under its lengthened 14.5-hour cache validity timer. "
            f"Expected 2026 silo-chute off-grade discharge reaches "
            f"{S['Talc Powder']['s3_golden']:.2f} per 1,000 kilotonnes on Talc Powder and "
            f"{S['Olivine Grit']['s3_golden']:.2f} on Olivine Grit, while falling to "
            f"{S['Apatite Concentrate']['s3_golden']:.2f} on Apatite Concentrate under the 2026 quarry bench feed."
        ),
        "",
    ]

    # 2. Supplementary Questions (grouped by deliverable filename, 4 asks, one step per figure)
    lines += [
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['json']}",
        "Machine-readable billing feed carrying the six mineral streams' 2026 surcharge dials, unrounded composite exposures, component 2026 distribution forecasts, specification bands, and 2025 chronological verification summary.",
        "",
        "1. Expected 2026 commercial 64-tonne barge-lot impurity rejection rate (true barge-lot impurity strictly above 14.0 per 1,000 shipped lots):",
    ]
    for ch, s in zip("abcdef", STREAMS):
        r = S[s]
        lines.append(f"   {ch}. {s}: {r['s1_golden']:.2f} per 1,000 lots (band {_fmt_band(r['s1_band'])}).")

    lines += [
        "",
        "2. Expected 2026 stale-certificate fallback hours (per 1,000 active inline analyzer operating hours under ratified 2026 cache timers):",
    ]
    for ch, s in zip("abcdef", STREAMS):
        r = S[s]
        lines.append(
            f"   {ch}. {s} (ratified 2026 timer {r['ratified_ttl_2026_h']:.1f} hours): "
            f"{r['s2_golden']:.2f} hours per 1,000 operating hours (band {_fmt_band(r['s2_band'])})."
        )

    lines += [
        "",
        f"### {WD.GOLDEN_FILES['xlsx']}",
        "Eight-sheet formula-linked Excel review workbook linking the Surcharge Dials decision sheet, Archive Audit reconciliation, Barge Lot Impurity, Analyzer Cache Fallback, Silo Chute Discharge, 2025 Holdout Checks, Specification Sensitivity across 36 defensible estimators and 14 routes, and Method Notes.",
        "",
        "3. Expected 2026 full-year silo-chute off-grade discharge rate (per 1,000 kilotonnes under the 2026 quarry bench feed profile):",
    ]
    for ch, s in zip("abcdef", STREAMS):
        r = S[s]
        lines.append(f"   {ch}. {s}: {r['s3_golden']:.2f} per 1,000 kilotonnes (band {_fmt_band(r['s3_band'])}).")

    f1 = FAL["F1_2025_v8_rmse_per_1k"]
    f2 = FAL["F2_2025_L4_rmse_per_1kh"]
    f3 = FAL["F3_2025_divlayer_rmse_per_1k"]
    lines += [
        "",
        f"4. Chronological 2023 to 2024 trained (first {fig['reference_constants']['day_split_train']} archive days), 2025 held-out (remaining {fig['reference_constants']['day_split_test']} days) validation checks across observable archive slices:",
        f"   a. Barge-lot 8-spear exceedance check (F1, trained on 2023 to 2024 1-to-4 spear grabs, six-stream RMSE per 1,000 lots): selected variance-component model {f1['golden']:.2f} versus raw empirical {f1['direct']:.2f}, 3-lot block-resampling {f1['rigorous']:.2f} (seed 61601), and pooled ICC {f1['pooled_icc']:.2f}.",
        f"   b. Cache-timer 4.0-hour fallback check (F2, trained on 2023 to 2024 windows at 6.0 hours or higher, six-stream RMSE hours per 1,000 operating hours): selected left-truncated renewal model {f2['golden']:.2f} versus pooled raw average {f2['direct']:.2f}, linear timer regression {f2['rigorous']:.2f}, and untruncated spell duration fit {f2['untruncated']:.2f}.",
        f"   c. Divergent density-layer chute check (F3, pooled six-stream RMSE on top 30 percent of 2025 days by absolute light-minus-dense stratum spread departure from 2023 to 2024 mean, per 1,000 kilotonnes): selected stratified receptor model {f3['golden']:.2f} versus raw mean {f3['direct']:.2f}, daily bulk seasonal OLS {f3['rigorous']:.2f}, bulk plus density OLS {f3['bulk_plus_rho']:.2f}, and pooled cross-stream layers {f3['pooled_layers']:.2f}.",
        "",
    ]

    # 3. Step-by-Step (strictly independent steps 1..3 + Combine; zero cross-step mentions inside any step!)
    lines += [
        "## Step-by-Step",
        "",
        "### Independent step 1: Commercial 64-tonne barge-lot impurity rejection rates",
        (
            f"1. Read lot_impurity_assays_2023_2025.csv ({CL['assays_raw_rows']:,} raw rows) and remove "
            f"{CL['assays_dups_removed']:,} exact duplicate lot_id rows once, retaining {CL['assays_unique_lots']:,} "
            f"unique shipped barge lots (9,000 per stream across January 2023 through September 2025). Read "
            f"field_sampling_logs_2023_2025.csv ({CL['sampling_raw_rows']:,} raw rows), strip the UTF-8 byte-order "
            f"mark and trailing whitespace, normalize {CL['sampling_fi_date_rows']:,} Finnish DD.MM.YYYY date strings "
            f"to ISO format, remove {CL['sampling_dups_removed']:,} duplicate lot_id rows, and join 1-to-1 on lot_id."
        ),
        (
            f"2. Audit impurity_index across probe_spears (v in 1, 2, 4, 8 standard 2-kilogram spears per composite jar). "
            f"Linear regressions of impurity_index on probe_spears confirm zero mean shift across all streams "
            f"(for example Feldspar Fines t-statistic {S['Feldspar Fines']['s1_params']['mean_slope_t']:.2f} and "
            f"Quartz Sand {S['Quartz Sand']['s1_params']['mean_slope_t']:.2f}), whereas sample variance falls sharply "
            f"with 1 divided by v (Feldspar Fines empirical variance drops from "
            f"{S['Feldspar Fines']['s1_params']['emp_var_v1']:.3f} at 1 spear to "
            f"{S['Feldspar Fines']['s1_params']['emp_var_v8']:.3f} at 8 spears; Quartz Sand drops from "
            f"{S['Quartz Sand']['s1_params']['emp_var_v1']:.3f} to {S['Quartz Sand']['s1_params']['emp_var_v8']:.3f})."
        ),
        (
            f"3. Fit a per-stream heteroskedastic Normal variance-component model Var(Y given v) = tau_g squared + "
            f"sigma_g squared divided by v by maximum likelihood, separating irreducible between-lot standard deviation "
            f"tau_g from single-spear sampling standard deviation sigma_g. Fitted parameters confirm distinct stream "
            f"intraclass correlations: Feldspar Fines mu {S['Feldspar Fines']['s1_params']['mu_hat']:.3f}, "
            f"tau {S['Feldspar Fines']['s1_params']['tau_hat']:.3f}, sigma {S['Feldspar Fines']['s1_params']['sigma_hat']:.3f} "
            f"(ICC {S['Feldspar Fines']['s1_params']['icc']:.3f}); Quartz Sand mu {S['Quartz Sand']['s1_params']['mu_hat']:.3f}, "
            f"tau {S['Quartz Sand']['s1_params']['tau_hat']:.3f}, sigma {S['Quartz Sand']['s1_params']['sigma_hat']:.3f} "
            f"(ICC {S['Quartz Sand']['s1_params']['icc']:.3f}); Dolomite Gravel mu {S['Dolomite Gravel']['s1_params']['mu_hat']:.3f}, "
            f"tau {S['Dolomite Gravel']['s1_params']['tau_hat']:.3f}, sigma {S['Dolomite Gravel']['s1_params']['sigma_hat']:.3f} "
            f"(ICC {S['Dolomite Gravel']['s1_params']['icc']:.3f})."
        ),
        (
            f"4. Verify specification accuracy on chronological 2025 held-out 8-spear lots from 2023 to 2024 1-to-4 spear "
            f"fits (RMSE {f1['golden']:.2f} per 1,000 lots versus {f1['direct']:.2f} raw empirical, "
            f"{f1['rigorous']:.2f} lot block-resampling, and {f1['pooled_icc']:.2f} pooled ICC), then evaluate upper-tail "
            f"exceedance above 14.0 at commercial 64-tonne barge support (32,000 2-kilogram spear equivalents, matching "
            f"the infinite-support tau_g limit to within 0.04 per 1,000)."
        ),
        (
            f"Result: Quartz Sand {S['Quartz Sand']['s1_golden']:.2f}, Dolomite Gravel {S['Dolomite Gravel']['s1_golden']:.2f}, "
            f"Feldspar Fines {S['Feldspar Fines']['s1_golden']:.2f}, Apatite Concentrate {S['Apatite Concentrate']['s1_golden']:.2f}, "
            f"Olivine Grit {S['Olivine Grit']['s1_golden']:.2f}, and Talc Powder {S['Talc Powder']['s1_golden']:.2f} "
            f"expected rejected commercial barge lots per 1,000 shipped lots."
        ),
        "",
        "### Independent step 2: Expected 2026 stale-certificate fallback hours",
        (
            f"1. Read operating_schedule_2026.csv ({CL['schedule_raw_rows']} raw rows), retain only the "
            f"{CL['schedule_ratified_rows']} RATIFIED (2025-10-14) stream rows, and exclude the "
            f"{CL['schedule_prelim_excluded']} superseded PRELIMINARY (2025-08-29) rows. Read "
            f"controller_cache_config_history_2023_2025.csv ({CL['cache_cfg_rows']} contiguous UTC windows across 4 "
            f"active parallel analyzers per stream, 96,384.0 analyzer operating hours per stream) and "
            f"controller_fallback_spells_2023_2025.csv ({CL['fallback_raw_rows']:,} raw rows), removing "
            f"{CL['fallback_dups_removed']} exact duplicate spell_id rows to retain {CL['fallback_unique_spells']:,} "
            f"unique fallback spells matched by spell_start_utc to their active cache_ttl_hours window."
        ),
        (
            f"2. Because each blending controller serves cached quality certificates across the configured cache_ttl_hours "
            f"window L_p (4.0, 6.0, 9.0, or 12.0 hours) before entering fallback, an observed spell duration W_i equals "
            f"D_i minus L_p strictly conditioned on upstream outage duration D_i exceeding L_p, leaving shorter outages "
            f"unlogged. Reconstruct full outage durations D_i = W_i + L_p alongside window exposure H_p and count N_p."
        ),
        (
            f"3. Fit a per-stream left-truncated Poisson-LogNormal renewal likelihood jointly over window counts N_p "
            f"with effective exposure H_p * S_D(L_p) and truncated spell densities f_D(W_i + L_p). Key fitted parameters: "
            f"Dolomite Gravel arrival rate {S['Dolomite Gravel']['s2_params']['lambda_per_1000h']:.2f} per 1,000 hours, "
            f"log-duration mean {S['Dolomite Gravel']['s2_params']['mu_log_D']:.3f}, SD {S['Dolomite Gravel']['s2_params']['sigma_log_D']:.3f}; "
            f"Olivine Grit arrival rate {S['Olivine Grit']['s2_params']['lambda_per_1000h']:.2f}, "
            f"mu {S['Olivine Grit']['s2_params']['mu_log_D']:.3f}, SD {S['Olivine Grit']['s2_params']['sigma_log_D']:.3f}; "
            f"Apatite Concentrate arrival rate {S['Apatite Concentrate']['s2_params']['lambda_per_1000h']:.2f}, "
            f"mu {S['Apatite Concentrate']['s2_params']['mu_log_D']:.3f}, SD {S['Apatite Concentrate']['s2_params']['sigma_log_D']:.3f}."
        ),
        (
            f"4. Verify chronological out-of-regime extrapolation by fitting on 2023 to 2024 windows with L at least 6.0 "
            f"hours and predicting 2025 4.0-hour fallback rates (RMSE {f2['golden']:.2f} hours per 1,000 hours versus "
            f"{f2['direct']:.2f} pooled average, {f2['rigorous']:.2f} linear TTL OLS, and {f2['untruncated']:.2f} "
            f"untruncated duration fit), then integrate expected 2026 fallback hours lambda_g * E[(D - L_2026)+] at each "
            f"stream's ratified 2026 timer."
        ),
        (
            f"Result: Dolomite Gravel {S['Dolomite Gravel']['s2_golden']:.2f} (at 2.0 hours), "
            f"Apatite Concentrate {S['Apatite Concentrate']['s2_golden']:.2f} (2.8 hours), "
            f"Talc Powder {S['Talc Powder']['s2_golden']:.2f} (4.8 hours), "
            f"Olivine Grit {S['Olivine Grit']['s2_golden']:.2f} (14.5 hours), "
            f"Quartz Sand {S['Quartz Sand']['s2_golden']:.2f} (6.4 hours), and "
            f"Feldspar Fines {S['Feldspar Fines']['s2_golden']:.2f} (5.8 hours) expected stale-certificate fallback "
            f"hours per 1,000 analyzer operating hours."
        ),
        "",
        "### Independent step 3: Expected 2026 silo-chute off-grade discharge rates",
        (
            f"1. Read silo_discharge_quality_2023_2025.csv ({CL['silo_raw_rows']:,} raw rows) and remove "
            f"{CL['silo_dups_removed']} duplicate discharge_day_id rows to obtain {CL['silo_unique_days']:,} unique "
            f"stream-days (1,004 days per stream). Read kiln_discharge_batches_2023_2025.csv ({CL['kiln_raw_rows']:,} "
            f"raw rows), remove {CL['kiln_dups_removed']} duplicate batch_id rows to retain {CL['kiln_unique_batches']:,} "
            f"kiln discharge batches, and confirm daily batch means reconcile to daily_bulk_contaminant_ppm and "
            f"daily_bulk_density_kg_m3. Read quarry_2026_bench_assays.csv ({CL['quarry_2026_cores']:,} cores, 1,800 per stream)."
        ),
        (
            f"2. Compare 2023 to 2025 kiln-batch distributions against 2026 quarry bench cores. One-dimensional marginal "
            f"distributions are unchanged (for example Talc Powder historical contaminant mean "
            f"{S['Talc Powder']['s3_marginals']['hist_ppm_mean']:.2f} ppm SD {S['Talc Powder']['s3_marginals']['hist_ppm_sd']:.2f} "
            f"versus 2026 mean {S['Talc Powder']['s3_marginals']['plan26_ppm_mean']:.2f} ppm SD "
            f"{S['Talc Powder']['s3_marginals']['plan26_ppm_sd']:.2f}, and historical density "
            f"{S['Talc Powder']['s3_marginals']['hist_rho_mean']:.1f} versus 2026 "
            f"{S['Talc Powder']['s3_marginals']['plan26_rho_mean']:.1f} kg/m3), but joint density-contaminant correlation "
            f"reverses from {S['Talc Powder']['s3_marginals']['hist_corr_rho_ppm']:+.3f} in 2023 to 2025 to "
            f"{S['Talc Powder']['s3_marginals']['plan26_corr_rho_ppm']:+.3f} in 2026."
        ),
        (
            f"3. Construct daily density-stratum feed concentrations across three vertical silo density bands "
            f"(below 1,300, 1,300 to 1,600, and 1,600 kg/m3 or above) from kiln_discharge_batches_2023_2025.csv and fit "
            f"per-stream non-negative least squares with annual Fourier seasonal terms. Stratified receptor models lift "
            f"explanatory R-squared sharply over bulk-only seasonal regressions: Talc Powder "
            f"{S['Talc Powder']['s3_params']['r2_stratified']:.3f} vs {S['Talc Powder']['s3_params']['r2_bulk_only']:.3f} "
            f"(light-stratum slope {S['Talc Powder']['s3_params']['beta_light']:.3f}), Apatite Concentrate "
            f"{S['Apatite Concentrate']['s3_params']['r2_stratified']:.3f} vs {S['Apatite Concentrate']['s3_params']['r2_bulk_only']:.3f} "
            f"(dense-stratum slope {S['Apatite Concentrate']['s3_params']['beta_dense']:.3f}), and Olivine Grit "
            f"{S['Olivine Grit']['s3_params']['r2_stratified']:.3f} vs {S['Olivine Grit']['s3_params']['r2_bulk_only']:.3f} "
            f"(light-stratum slope {S['Olivine Grit']['s3_params']['beta_light']:.3f})."
        ),
        (
            f"4. Verify chronological predictive power on 2025 divergent-layer days trained on 2023 to 2024 "
            f"(RMSE {f3['golden']:.2f} per 1,000 kilotonnes versus {f3['rigorous']:.2f} bulk OLS, "
            f"{f3['bulk_plus_rho']:.2f} bulk plus density OLS, and {f3['pooled_layers']:.2f} pooled cross-stream layers), "
            f"then evaluate annualized 2026 expected chute off-grade rates against the 2026 quarry bench density strata."
        ),
        (
            f"Result: Talc Powder {S['Talc Powder']['s3_golden']:.2f}, Quartz Sand {S['Quartz Sand']['s3_golden']:.2f}, "
            f"Olivine Grit {S['Olivine Grit']['s3_golden']:.2f}, Feldspar Fines {S['Feldspar Fines']['s3_golden']:.2f}, "
            f"Apatite Concentrate {S['Apatite Concentrate']['s3_golden']:.2f}, and Dolomite Gravel "
            f"{S['Dolomite Gravel']['s3_golden']:.2f} expected off-grade discharge units per 1,000 kilotonnes."
        ),
        "",
        "### Combine: 2026 composite exposure and surcharge dial assignment",
        (
            "1. Apply the tariff specification's additive exposure formula E_g = 0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g "
            "(unrounded EUR per kilotonne) independently to each stream and map against the boundary cuts 12.0, 18.0, "
            "and 24.0 EUR per kilotonne, excluding finnish_rail_freight_tariffs_2023_2025.csv and "
            "tampere_turku_energy_and_barge_costs_2023_2025.xlsx as separate logistics records."
        ),
        (
            f"2. Resulting 2026 composite exposures and surcharge dials: "
            f"Dolomite Gravel EUR {S['Dolomite Gravel']['composite_E_eur_kt']:.2f}/kt -> EUR 30/kt (margin {S['Dolomite Gravel']['boundary_margin_eur_kt']:.2f}); "
            f"Talc Powder EUR {S['Talc Powder']['composite_E_eur_kt']:.2f}/kt -> EUR 30/kt (margin {S['Talc Powder']['boundary_margin_eur_kt']:.2f}); "
            f"Quartz Sand EUR {S['Quartz Sand']['composite_E_eur_kt']:.2f}/kt -> EUR 24/kt (margin {S['Quartz Sand']['boundary_margin_eur_kt']:.2f}); "
            f"Apatite Concentrate EUR {S['Apatite Concentrate']['composite_E_eur_kt']:.2f}/kt -> EUR 18/kt (margin {S['Apatite Concentrate']['boundary_margin_eur_kt']:.2f}); "
            f"Olivine Grit EUR {S['Olivine Grit']['composite_E_eur_kt']:.2f}/kt -> EUR 18/kt (margin {S['Olivine Grit']['boundary_margin_eur_kt']:.2f}); "
            f"Feldspar Fines EUR {S['Feldspar Fines']['composite_E_eur_kt']:.2f}/kt -> EUR 18/kt (margin {S['Feldspar Fines']['boundary_margin_eur_kt']:.2f}). "
            f"All 1,728 Cartesian crosses across the 12x12x12 specification battery preserve the exact six-stream call with "
            f"0 dial flips and worst boundary margin {fig['cartesian_check']['worst_margin_eur_kt']:.2f} EUR per kilotonne."
        ),
        "",
    ]

    # 4. Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)
    lines += [
        "## Alternative Answers / Paths",
        "",
        "### Valid routes (all filing the identical six-stream 2026 dial vector)",
        f"1. Infinite-support and REML variance components on Step 1: using exact infinite-spear support (tau_g only) yields Feldspar Fines {V1[1]['values']['Feldspar Fines']:.2f}, Quartz Sand {V1[1]['values']['Quartz Sand']:.2f}, and Dolomite Gravel {V1[1]['values']['Dolomite Gravel']:.2f} per 1,000 lots (REML yields {V1[2]['values']['Feldspar Fines']:.2f}, {V1[2]['values']['Quartz Sand']:.2f}, {V1[2]['values']['Dolomite Gravel']:.2f}); every stream keeps its exact dial.",
        f"2. Method-of-moments WLS variance regression and Student-t MLE (df=25) on Step 1: WLS MoM yields Feldspar Fines {V1[3]['values']['Feldspar Fines']:.2f} and Quartz Sand {V1[3]['values']['Quartz Sand']:.2f} per 1,000 lots; Student-t MLE yields {V1[5]['values']['Feldspar Fines']:.2f} and {V1[5]['values']['Quartz Sand']:.2f}; zero dial flips.",
        f"3. Gamma and Inverse-Gaussian left-truncated renewal MLEs on Step 2: Gamma yields Dolomite Gravel {V2[1]['values']['Dolomite Gravel']:.2f}, Apatite Concentrate {V2[1]['values']['Apatite Concentrate']:.2f}, and Olivine Grit {V2[1]['values']['Olivine Grit']:.2f} hours per 1,000 hours; Inverse-Gaussian yields {V2[2]['values']['Dolomite Gravel']:.2f}, {V2[2]['values']['Apatite Concentrate']:.2f}, and {V2[2]['values']['Olivine Grit']:.2f}; zero dial flips.",
        f"4. Weibull, Log-Logistic, and joint Poisson-count plus excess-rate GMM on Step 2: Weibull yields Dolomite Gravel {V2[4]['values']['Dolomite Gravel']:.2f} and Olivine Grit {V2[4]['values']['Olivine Grit']:.2f}; joint GMM yields {V2[11]['values']['Dolomite Gravel']:.2f} and {V2[11]['values']['Olivine Grit']:.2f}; zero dial flips.",
        f"5. Empirical density-quantile bins (4, 5, or 6 bins) on Step 3: 4-bin quantile NNLS yields Talc Powder {V3[5]['values']['Talc Powder']:.2f}, Olivine Grit {V3[5]['values']['Olivine Grit']:.2f}, and Apatite Concentrate {V3[5]['values']['Apatite Concentrate']:.2f}; 6-bin NNLS yields {V3[7]['values']['Talc Powder']:.2f}, {V3[7]['values']['Olivine Grit']:.2f}, and {V3[7]['values']['Apatite Concentrate']:.2f}; zero dial flips.",
        f"6. Binless continuous Gaussian density kernel and smooth 3-center RBF density basis on Step 3: Gaussian kernel yields Talc Powder {V3[8]['values']['Talc Powder']:.2f}, Olivine Grit {V3[8]['values']['Olivine Grit']:.2f}, and Apatite Concentrate {V3[8]['values']['Apatite Concentrate']:.2f}; smooth RBF yields {V3[9]['values']['Talc Powder']:.2f}, {V3[9]['values']['Olivine Grit']:.2f}, and {V3[9]['values']['Apatite Concentrate']:.2f}; zero dial flips.",
        "",
        "### Tempting wrong approaches (ruled out by data and 2025 chronological checks)",
        (
            f"1. Rigorous single-file standard suite (20-lot block-resampling with seed 61601 on Step 1, linear TTL OLS on Step 2, and "
            f"daily bulk contaminant plus seasonal OLS on Step 3): collapses Feldspar Fines R1 to "
            f"{S['Feldspar Fines']['s1_boot']:.2f} and Quartz Sand to {S['Quartz Sand']['s1_boot']:.2f}, understates "
            f"Dolomite Gravel R2 at {S['Dolomite Gravel']['s2_linear']:.2f} and Olivine Grit at "
            f"{S['Olivine Grit']['s2_linear']:.2f}, and predicts zero 2026 shift on Step 3 (Talc Powder "
            f"{S['Talc Powder']['s3_bulk_ols']:.2f}, Apatite Concentrate {S['Apatite Concentrate']['s3_bulk_ols']:.2f}), "
            f"producing a wrong dial vector ({RT['rigorous']['call_summary']}) that misprices five of six streams. "
            f"Ruled out by all three 2025 chronological checks: F1 RMSE {f1['rigorous']:.2f} vs {f1['golden']:.2f}, "
            f"F2 RMSE {f2['rigorous']:.2f} vs {f2['golden']:.2f}, and F3 RMSE {f3['rigorous']:.2f} vs {f3['golden']:.2f} "
            f"(composite normalized error ratio {FAL['composite_ratios']['rigorous']:.2f} versus 1.00)."
        ),
        (
            f"2. Direct empirical archive rates and untruncated spell fits: raw assay exceedance inflates Feldspar Fines "
            f"R1 to {S['Feldspar Fines']['s1_emp']:.2f} and Quartz Sand to {S['Quartz Sand']['s1_emp']:.2f}; pooled "
            f"historical fallback rates understate Dolomite Gravel at {S['Dolomite Gravel']['s2_raw']:.2f} while "
            f"inflating Olivine Grit to {S['Olivine Grit']['s2_raw']:.2f} (untruncated LogNormal still collapses "
            f"Dolomite Gravel to {S['Dolomite Gravel']['s2_untruncated']:.2f}); and historical bulk means miss the "
            f"2026 quarry stratification reversal entirely, filing a wrong call ({RT['direct']['call_summary']}) that "
            f"misprices all six streams. Ruled out by 2025 checks F1 ({f1['direct']:.2f}), F2 ({f2['direct']:.2f}), "
            f"and F3 ({f3['direct']:.2f}; composite error ratio {FAL['composite_ratios']['direct']:.2f} versus 1.00)."
        ),
        "",
    ]

    txt = "\n".join(lines)
    assert "\u2014" not in txt and "\u2013" not in txt, "Em/en dash found in submission.md"
    assert "Clause" not in txt and "Monte Carlo" not in txt, "Forbidden phrase found in submission.md"
    return txt


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    txt = build_submission(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"Wrote {SUB_PATH} ({len(txt):,} bytes)")


if __name__ == "__main__":
    main()
