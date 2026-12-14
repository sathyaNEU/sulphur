#!/usr/bin/env python3
"""task22/generator/writeup.py -- Architecture 18 submission.md and metadata.json emitter.

Emits all four platform answer blocks strictly from task22/generator/figures.json
(zero typed figures, zero Combine figures in Final Recommendation, zero cross-step
references, zero template closeout buzzwords, zero em/en dashes).
"""
import json
from pathlib import Path

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent


def write_submission_and_metadata():
    figs = json.loads((GEN_DIR / "figures.json").read_text(encoding="utf-8"))
    gr = figs["graded"]
    se = figs["se"]
    bd = figs["bands"]
    ws = figs["workstreams"]
    sd = figs["step_details"]
    cf = figs["conformation"]

    s1 = sd["step1"]
    s2 = sd["step2"]
    s3 = sd["step3"]

    # Format helpers
    def f2(x):
        return f"{x:,.2f}"

    def f3(x):
        return f"{x:,.3f}"

    s1_v = {v["name"]: v for v in s1["variants"]}
    s2_v = {v["name"]: v for v in s2["variants"]}
    s3_v = {v["name"]: v for v in s3["variants"]}

    submission = f"""## Final Recommendation

Allocate NZD 8.0M each to Feeder Hardening, Zone-Substation Upgrades, and Fault-Isolation Automation as three Base Tranches and retain NZD 8.0M in Contingency Reserve, rejecting workstream deferrals and rejecting Full Expansion of Fault-Isolation Automation. Under the FY2028/29 11 kV feeder hardening plan, avoided annual unplanned outage energy reaches {f2(gr['W1_Plains_Avoided_MWh'])} MWh/yr on Plains Rural feeders and {f2(gr['W1_Coastal_Avoided_MWh'])} MWh/yr on Coastal Mixed feeders (Base BCR {f3(ws['W1_Feeder']['bcr'])}). Under the 33/11 kV zone-substation thermal upgrade plan, steady-state avoided thermal outage energy reaches {f2(gr['W2_Industrial_Avoided_MWh'])} MWh/yr on Industrial Baseload substations and {f2(gr['W2_Suburban_Avoided_MWh'])} MWh/yr on Suburban Mixed substations (Base BCR {f3(ws['W2_Substation']['bcr'])}). Under the 66 kV regional fault-isolation rollout, system-wide unconditional P90 restoration-duration savings reach {f2(gr['W3_Plains_P90_Saved_Min'])} minutes on Canterbury Plains circuits and {f2(gr['W3_Foothills_P90_Saved_Min'])} minutes on Foothills and Coastal circuits (Base BCR {f3(ws['W3_Automation']['bcr'])}).

## Supplementary Questions

### wcgl_fy2029_reliability_allocation.json
Commerce Commission AMP register JSON schedule reporting the recommended FY2028/29 NZD 8.0M tranche split across the three workstreams and NZD 8.0M Contingency Reserve, each workstream's Base BCR, and all six sub-class reliability estimates.

### wcgl_fy2029_capital_allocation_model.xlsx
Six-tab live formula-linked investment workbook opening on Executive Summary, supported by Capital Schedule, Feeder Hardening, Zone Substations, Restoration P90, and Conformation Notes.

### wcgl_fy2029_board_capital_briefing.pptx
Six-slide executive board presentation opening on Slide 1 with the recommended FY2028/29 capital split across the three workstreams and Contingency Reserve.

1. Projected FY2028/29 avoided annual unplanned outage energy from 11 kV feeder load-transfer hardening (MWh/yr):
a. Plains Rural feeders: {f2(gr['W1_Plains_Avoided_MWh'])} MWh/yr (SE {f2(se['W1_Plains_Avoided_MWh'])}; band {f2(bd['W1_Plains_Avoided_MWh'][0])} to {f2(bd['W1_Plains_Avoided_MWh'][1])}).
b. Coastal Mixed feeders: {f2(gr['W1_Coastal_Avoided_MWh'])} MWh/yr (SE {f2(se['W1_Coastal_Avoided_MWh'])}; band {f2(bd['W1_Coastal_Avoided_MWh'][0])} to {f2(bd['W1_Coastal_Avoided_MWh'][1])}).

2. Projected FY2028/29 steady-state avoided annual thermal outage energy from 33/11 kV zone-substation upgrades (MWh/yr):
a. Industrial Baseload substations: {f2(gr['W2_Industrial_Avoided_MWh'])} MWh/yr (SE {f2(se['W2_Industrial_Avoided_MWh'])}; band {f2(bd['W2_Industrial_Avoided_MWh'][0])} to {f2(bd['W2_Industrial_Avoided_MWh'][1])}).
b. Suburban Mixed substations: {f2(gr['W2_Suburban_Avoided_MWh'])} MWh/yr (SE {f2(se['W2_Suburban_Avoided_MWh'])}; band {f2(bd['W2_Suburban_Avoided_MWh'][0])} to {f2(bd['W2_Suburban_Avoided_MWh'][1])}).

3. Projected FY2028/29 system-wide unconditional P90 restoration-duration savings from 66 kV regional fault-isolation automation (minutes saved):
a. Canterbury Plains circuits: {f2(gr['W3_Plains_P90_Saved_Min'])} minutes saved (SE {f2(se['W3_Plains_P90_Saved_Min'])}; band {f2(bd['W3_Plains_P90_Saved_Min'][0])} to {f2(bd['W3_Plains_P90_Saved_Min'][1])}).
b. Foothills and Coastal circuits: {f2(gr['W3_Foothills_P90_Saved_Min'])} minutes saved (SE {f2(se['W3_Foothills_P90_Saved_Min'])}; band {f2(bd['W3_Foothills_P90_Saved_Min'][0])} to {f2(bd['W3_Foothills_P90_Saved_Min'][1])}).

## Step-by-Step

### Independent step 1: 11 kV feeder load-transfer avoided outage energy
1. Conformed all {cf['step1_rows']['raw']:,} feeder-month records in `feeder_monthly_transfer_outages_2021_2026.csv` across FY2021/22 to FY2025/26 using `wcgl_network_assets.sqlite` and `scada_cutover_notice_fy2024.txt`, dividing {cf['step1_rows']['legacy']:,} pre-1 April 2024 CanterGrid v2 kWh and kW rows by 1,000, mapping legacy `CG2-F*` identifiers to 120 Plains Rural and 120 Coastal Mixed canonical feeders, joining monthly `wind_severity_idx` from `niwa_canterbury_otago_weather_2020_2026.tsv`, and reading the uniform FY2028/29 transfer relief levers (0.19 MW Plains Rural, 0.18 MW Coastal Mixed) and VoLL (NZD 24,000/MWh) from `wcgl_fy2029_workstream_parameters.xlsx`.
2. Diagnosed contemporaneous bidirectional simultaneity between unplanned outages and feeder transfer load after removing feeder fixed effects, month fixed effects, and regional wind severity: textbook two-way fixed-effects OLS attains high within-R^2 ({f3(s1['r2_twfe_plains'])} Plains / {f3(s1['r2_twfe_coastal'])} Coastal) with flat singular-value ratio s1/s2 ({s1['sv1_sv2_plains']:.2f} / {s1['sv1_sv2_coastal']:.2f}) on the 120 x 60 two-way demeaned feeder-month transfer-load matrix, yet attenuates avoided outage energy downward to {f2(s1['twfe_plains_mwh'])} Plains / {f2(s1['twfe_coastal_mwh'])} Coastal MWh/yr (BCR {f3(s1['twfe_bcr'])}, deferring the workstream). Standardized 4th-order residual-regressor cross-cumulant norms reject exogenous TWFE decisively ({f3(s1['k_twfe_plains'])} / {f3(s1['k_twfe_coastal'])} vs {f3(s1['k_gold_plains'])} / {f3(s1['k_gold_coastal'])}), as do simultaneous likelihood-ratio tests against both homoskedastic exogenous Student-t MLE (LR +{s1['lr_vs_hom_plains']:.1f} / +{s1['lr_vs_hom_coastal']:.1f}) and heteroskedastic exogenous Student-t MLE with log-scale variance link log(s_eps) = s0 + c * log(1 + x^2) ({f2(s1['het_plains_mwh'])} / {f2(s1['het_coastal_mwh'])} MWh/yr, BCR {f3(s1['het_bcr'])}, LR +{s1['lr_vs_het_plains']:.1f} / +{s1['lr_vs_het_coastal']:.1f}); First-Differenced OLS ({f2(s1['fd_plains_mwh'])} / {f2(s1['fd_coastal_mwh'])}, BCR {f3(s1['fd_bcr'])}) retains the same contemporaneous bias.
3. Maximized the joint simultaneous Student-t pseudo-maximum likelihood with structural Jacobian log|1 - beta * delta| per feeder class on the two-way and weather-residualized series (unique positive causal load-to-outage root beta = {s1['beta_plains']:.4f} Plains and {s1['beta_coastal']:.4f} Coastal MWh/month per MW; reverse shedding root delta = {s1['delta_plains']:.4f} / {s1['delta_coastal']:.4f}), computed standard errors ({f2(se['W1_Plains_Avoided_MWh'])} / {f2(se['W1_Coastal_Avoided_MWh'])} MWh/yr) via deterministic 20-block feeder-cluster jackknife, and multiplied by 120 feeders x 12 months x uniform relief levers per Standard `WCGL-AMP-2028-04`, yielding Base BCR {f3(ws['W1_Feeder']['bcr'])} (annual benefit NZD {f3(ws['W1_Feeder']['annual_benefit_nzdm'])}M/yr).
4. Result: Projected FY2028/29 avoided annual unplanned outage energy is {f2(gr['W1_Plains_Avoided_MWh'])} MWh/yr on Plains Rural feeders (band {f2(bd['W1_Plains_Avoided_MWh'][0])} to {f2(bd['W1_Plains_Avoided_MWh'][1])}) and {f2(gr['W1_Coastal_Avoided_MWh'])} MWh/yr on Coastal Mixed feeders (band {f2(bd['W1_Coastal_Avoided_MWh'][0])} to {f2(bd['W1_Coastal_Avoided_MWh'][1])}).

### Independent step 2: 33/11 kV zone-substation steady-state thermal avoided outage energy
1. Conformed all {cf['step2_semimonthly']['raw']:,} semi-monthly records in `substation_semimonthly_thermal_telemetry_2018_2026.csv` across FY2018/19 to FY2025/26 (dividing {cf['step2_semimonthly']['legacy']:,} pre-cutover kWh rows by 1,000, mapping legacy `CG2-S*` codes via `wcgl_network_assets.sqlite`, and summing H1 and H2 windows into {cf['step2_monthly_balanced']:,} balanced monthly totals across 120 Industrial Baseload and 120 Suburban Mixed substations), collapsed {cf['step2_jsonl']['raw']:,} lines in `substation_load_settlement_revisions.jsonl` to maximum `revision_no` ({cf['step2_jsonl']['superseded']:,} superseded provisional postings excluded; pre-cutover kW divided by 1,000), joined monthly `wind_severity_idx` from `niwa_canterbury_otago_weather_2020_2026.tsv`, and read permanent relief levers (0.090 MW Industrial, 0.099 MW Suburban) from `wcgl_fy2029_workstream_parameters.xlsx`.
2. Tested pooled static and dynamic specifications against cross-substation dynamic homogeneity diagnostics: Static TWFE omits cumulative thermal memory ({f2(s2['stat_twfe_ind_mwh'])} Industrial / {f2(s2['stat_twfe_sub_mwh'])} Suburban MWh/yr, BCR {f3(s2['stat_twfe_bcr'])}), while Pooled Dynamic TWFE ARDL(1,0) attains R^2 = {f3(s2['r2_dyn_ind'])} / {f3(s2['r2_dyn_sub'])} with near-zero correlation between unit persistence and marginal load dispersion ({f3(s2['corr_rho_sdx_ind'])} / {f3(s2['corr_rho_sdx_sub'])}) yet suffers Pesaran-Smith dynamic pooling inconsistency, falling to {f2(s2['dyn_twfe_ind_mwh'])} / {f2(s2['dyn_twfe_sub_mwh'])} MWh/yr (BCR {f3(s2['dyn_twfe_bcr'])}). Including matching lags of `wind_severity_idx` alongside load lags, Pooled ARDL(2,2) ({f2(s2['ardl2_ind_mwh'])} / {f2(s2['ardl2_sub_mwh'])}, BCR {f3(s2['ardl2_bcr'])}), Pooled ARDL(4,4) ({f2(s2['ardl4_ind_mwh'])} / {f2(s2['ardl4_sub_mwh'])}, BCR {f3(s2['ardl4_bcr'])}), and Pooled Distributed-Lag OLS at lag 18 ({f2(s2['dl18_ind_mwh'])} / {f2(s2['dl18_sub_mwh'])}, BCR {f3(s2['dl18_bcr'])}) all fail below the 1.25 hurdle. Dynamic slope-persistence homogeneity is rejected at F = {s2['f_hom_ind']:.1f} Industrial / {s2['f_hom_sub']:.1f} Suburban, and pooled dynamic residuals retain strong serial correlation (AR(1) = +{f3(s2['ar1_dyn_ind'])} / +{f3(s2['ar1_dyn_sub'])}) that vanishes under Mean Group estimation ({f3(s2['ar1_mg_ind'])} / {f3(s2['ar1_mg_sub'])}).
3. Estimated unit-specific ARDL(1,0) models per substation over all 96 financial months controlling for monthly wind severity, computed each substation's steady-state multiplier beta_i / (1 - rho_i) prior to averaging across each class (Pesaran-Smith Mean Group long-run multipliers {s2['lr_ind']:.4f} Industrial and {s2['lr_sub']:.4f} Suburban MWh/month per MW; Mean Group cross-substation SEs {f2(se['W2_Industrial_Avoided_MWh'])} / {f2(se['W2_Suburban_Avoided_MWh'])} MWh/yr from sample standard deviation divided by sqrt(120)), and scaled by 120 substations x 12 months x uniform permanent relief per Standard `WCGL-AMP-2028-04`, yielding Base BCR {f3(ws['W2_Substation']['bcr'])} (annual benefit NZD {f3(ws['W2_Substation']['annual_benefit_nzdm'])}M/yr).
4. Result: Projected FY2028/29 steady-state avoided annual thermal outage energy is {f2(gr['W2_Industrial_Avoided_MWh'])} MWh/yr on Industrial Baseload substations (band {f2(bd['W2_Industrial_Avoided_MWh'][0])} to {f2(bd['W2_Industrial_Avoided_MWh'][1])}) and {f2(gr['W2_Suburban_Avoided_MWh'])} MWh/yr on Suburban Mixed substations (band {f2(bd['W2_Suburban_Avoided_MWh'][0])} to {f2(bd['W2_Suburban_Avoided_MWh'][1])}).

### Independent step 3: 66 kV regional automation unconditional P90 restoration-duration reduction
1. Conformed all {cf['step3_tickets']['raw']:,} tickets in `regional_restoration_tickets_2022_2026.csv` across FY2022/23 to FY2025/26, excluding {cf['step3_tickets']['planned_excluded']:,} `PLANNED_MAINTENANCE` tickets per DPP4 scope rules, converting {cf['step3_tickets']['legacy_seconds']:,} pre-1 April 2024 duration rows from seconds to minutes (dividing by 60), joining `overhead_exposure_idx` for all {cf['circuits']} circuits (80 Canterbury Plains, 80 Foothills and Coastal) from `subtransmission_circuit_register.xml`, and reading the uniform +0.55 automation coverage shift and DPP4 P90 tariffs (NZD 88,000/yr Plains, NZD 80,000/yr Foothills per P90-minute saved) from `wcgl_fy2029_workstream_parameters.xlsx`.
2. Tested standard quantile and mean shortcuts against exact counterfactual marginal CDF inversion: Univariate QuantReg at q = 0.90 flips sign to {f2(s3['uqr_plains_min'])} Plains / {f2(s3['uqr_foothills_min'])} Foothills minutes saved (BCR {f3(s3['uqr_bcr'])}) by omitting circuit exposure and storm severity; Mean OLS homoskedastic shift ignores strong dispersion compression (absolute-residual scale regression |e_ols| ~ 1 + X slope t = {s3['bp_t_plains']:.1f} / {s3['bp_t_foothills']:.1f}) and understates P90 savings at {f2(s3['ols_plains_min'])} / {f2(s3['ols_foothills_min'])} minutes (BCR {f3(s3['ols_bcr'])}, deferring automation; counterfactual CDF F_Y* = {s3['f_ols_plains']:.4f} / {s3['f_ols_foothills']:.4f} vs 0.9000). Conversely, Koenker-Bassett Conditional Quantile Regression at q = 0.90 (and Quadratic CQR) conflates conditional tail slopes with unconditional policy shifts, overstating savings at {f2(s3['cqr_plains_min'])} / {f2(s3['cqr_foothills_min'])} minutes (BCR {f3(s3['cqr_bcr'])}, triggering Full Expansion; counterfactual CDF F_Y* = {s3['f_cqr_plains']:.4f} / {s3['f_cqr_foothills']:.4f} vs 0.9000).
3. Fitted heteroskedastic linear-scale Gaussian location-scale MLE per zone with mean mu(X, Z_1, Z_2) linear in automation coverage, circuit overhead exposure, and storm gust severity and linear standard deviation sigma(X) = gamma_0 + gamma_1 * X (joint-covariate scale sigma(X, Z) produces virtually identical estimates inside the same bands), integrated the counterfactual conditional CDF under X + 0.55 over the empirical joint covariate distribution, computed standard errors ({f2(se['W3_Plains_P90_Saved_Min'])} / {f2(se['W3_Foothills_P90_Saved_Min'])} min) via deterministic 20-block jackknife, and inverted F_Y*(Q) = 0.9000 (exact check {s3['f_gold_plains']:.4f} / {s3['f_gold_foothills']:.4f}; baseline P90 {f2(s3['q0_mod_plains'])} / {f2(s3['q0_mod_foothills'])} min shifting to {f2(s3['q1_mod_plains'])} / {f2(s3['q1_mod_foothills'])} min), yielding Base BCR {f3(ws['W3_Automation']['bcr'])} (annual benefit NZD {f3(ws['W3_Automation']['annual_benefit_nzdm'])}M/yr).
4. Result: Projected FY2028/29 system-wide unconditional P90 restoration-duration savings are {f2(gr['W3_Plains_P90_Saved_Min'])} minutes on Canterbury Plains circuits (band {f2(bd['W3_Plains_P90_Saved_Min'][0])} to {f2(bd['W3_Plains_P90_Saved_Min'][1])}) and {f2(gr['W3_Foothills_P90_Saved_Min'])} minutes on Foothills and Coastal circuits (band {f2(bd['W3_Foothills_P90_Saved_Min'][0])} to {f2(bd['W3_Foothills_P90_Saved_Min'][1])}).

### Combine
Excluding out-of-scope bulk wholesale GXP spot prices (`transpower_gxp_spot_prices_2024_2026.json`, 2,190 daily node records) and South Island hydro storage (`nz_south_island_hydro_storage_2020_2026.xlsx`, 313 weekly catchment records) per Standard `WCGL-AMP-2028-04` Section 1, the three independent workstreams yield annualized benefits of NZD {f3(ws['W1_Feeder']['annual_benefit_nzdm'])}M/yr (W1_Feeder BCR {f3(ws['W1_Feeder']['bcr'])}, headroom +{f3(ws['W1_Feeder']['headroom_floor'])} above 1.25 and +{f3(ws['W1_Feeder']['headroom_expansion'])} below 2.25), NZD {f3(ws['W2_Substation']['annual_benefit_nzdm'])}M/yr (W2_Substation BCR {f3(ws['W2_Substation']['bcr'])}, headroom +{f3(ws['W2_Substation']['headroom_floor'])} above 1.25 and +{f3(ws['W2_Substation']['headroom_expansion'])} below 2.25), and NZD {f3(ws['W3_Automation']['annual_benefit_nzdm'])}M/yr (W3_Automation BCR {f3(ws['W3_Automation']['bcr'])}, headroom +{f3(ws['W3_Automation']['headroom_floor'])} above 1.25 and +{f3(ws['W3_Automation']['headroom_expansion'])} below 2.25) against the NZD 1.20M/yr Base Tranche charge. Every workstream qualifies cleanly for exactly one NZD 8.0M Base Tranche under the NZD 32.0M cap, committing NZD 24.0M across three tranches and retaining NZD 8.0M in Contingency Reserve, with every consistent estimator variant across all three workstreams holding the identical allocation.

## Alternative Answers / Paths

Valid routes:
1. Alternative consistent simultaneous non-Gaussian feeder estimators: Laplace Simultaneous PML ({f2(s1_v['Laplace Simultaneous PML']['plains_mwh'])} Plains / {f2(s1_v['Laplace Simultaneous PML']['coastal_mwh'])} Coastal MWh/yr, BCR {f3(s1_v['Laplace Simultaneous PML']['bcr'])}), Generalized Gaussian PML at p = 1.15 ({f2(s1_v['Generalized Gaussian PML (p=1.15)']['plains_mwh'])} / {f2(s1_v['Generalized Gaussian PML (p=1.15)']['coastal_mwh'])}) and p = 1.30 ({f2(s1_v['Generalized Gaussian PML (p=1.30)']['plains_mwh'])} / {f2(s1_v['Generalized Gaussian PML (p=1.30)']['coastal_mwh'])}), Hyperbolic-Secant PML ({f2(s1_v['Hyperbolic-Secant PML']['plains_mwh'])} / {f2(s1_v['Hyperbolic-Secant PML']['coastal_mwh'])}), Skew-t PML ({f2(s1_v['Skew-t Simultaneous PML']['plains_mwh'])} / {f2(s1_v['Skew-t Simultaneous PML']['coastal_mwh'])}), 2-step and CUE 4th-order cumulant GMM ({f2(s1_v['2-Step 4th-Order Cumulant GMM']['plains_mwh'])} / {f2(s1_v['2-Step 4th-Order Cumulant GMM']['coastal_mwh'])} and {f2(s1_v['CUE 4th-Order Cumulant GMM']['plains_mwh'])} / {f2(s1_v['CUE 4th-Order Cumulant GMM']['coastal_mwh'])}), FastICA logcosh ({f2(s1_v['FastICA (logcosh)']['plains_mwh'])} / {f2(s1_v['FastICA (logcosh)']['coastal_mwh'])}) and cube ({f2(s1_v['FastICA (cube/kurtosis)']['plains_mwh'])} / {f2(s1_v['FastICA (cube/kurtosis)']['coastal_mwh'])}), global-month-FE, Huber-weighted, extra-weather, and 48-month/42-month subperiod Student-t PML all land inside the feeder bands (W1 BCR {f3(ws['W1_Feeder']['bcr_family_min'])} to {f3(ws['W1_Feeder']['bcr_family_max'])}) and fund one NZD 8.0M Base Tranche.
2. Alternative consistent heterogeneous dynamic substation estimators: Pesaran (2006) CCE-MG ARDL(1,0) ({f2(s2_v['Pesaran (2006) CCE-MG ARDL(1,0)']['ind_mwh'])} Industrial / {f2(s2_v['Pesaran (2006) CCE-MG ARDL(1,0)']['sub_mwh'])} Suburban MWh/yr, BCR {f3(s2_v['Pesaran (2006) CCE-MG ARDL(1,0)']['bcr'])}), cross-sectionally demeaned MG ({f2(s2_v['Cross-Sectionally Demeaned MG ARDL(1,0)']['ind_mwh'])} / {f2(s2_v['Cross-Sectionally Demeaned MG ARDL(1,0)']['sub_mwh'])}), global-month-demeaned MG ({f2(s2_v['Global-Month-Demeaned MG ARDL(1,0)']['ind_mwh'])} / {f2(s2_v['Global-Month-Demeaned MG ARDL(1,0)']['sub_mwh'])}), Mean Group ARDL(1,1), ARDL(2,1), and ARDL(2,2) ({f2(s2_v['Mean Group ARDL(2,2)']['ind_mwh'])} / {f2(s2_v['Mean Group ARDL(2,2)']['sub_mwh'])}), Half-Panel Jackknife MG ({f2(s2_v['Half-Panel Jackknife MG ARDL(1,0)']['ind_mwh'])} / {f2(s2_v['Half-Panel Jackknife MG ARDL(1,0)']['sub_mwh'])}), per-unit 1-lag and 2-lag IV-ARDL MG ({f2(s2_v['Per-Unit 1-Lag IV-ARDL MG']['ind_mwh'])} / {f2(s2_v['Per-Unit 1-Lag IV-ARDL MG']['sub_mwh'])}), extra-weather, linear-trend, lagged-weather, and 84-month/72-month subperiod MG all land inside the substation bands (W2 BCR {f3(ws['W2_Substation']['bcr_family_min'])} to {f3(ws['W2_Substation']['bcr_family_max'])}) and fund one NZD 8.0M Base Tranche.
3. Alternative consistent unconditional P90 restoration estimators: empirical-residual distribution-free G-computation ({f2(s3_v['Empirical-Residual G-Comp']['plains_min'])} Plains / {f2(s3_v['Empirical-Residual G-Comp']['foothills_min'])} Foothills min), empirical-Q0 hybrid G-computation, exponential-scale and quadratic-scale Location-Scale MLE, 2-step OLS plus Harvey log-variance ({f2(s3_v['2-Step OLS + Harvey Log-Var G-Comp']['plains_min'])} / {f2(s3_v['2-Step OLS + Harvey Log-Var G-Comp']['foothills_min'])}) and linear absolute-residual scale G-computation, CFVM Logit ({f2(s3_v['CFVM Logit Distribution Regression']['plains_min'])} / {f2(s3_v['CFVM Logit Distribution Regression']['foothills_min'])}) and Probit Distribution Regression, Student-t Location-Scale MLE, Machado-Mata 19-quantile and 39-quantile integration ({f2(s3_v['Machado-Mata 39-Quantile Integration']['plains_min'])} / {f2(s3_v['Machado-Mata 39-Quantile Integration']['foothills_min'])}), textbook Firpo-Fortin-Lemieux Linear RIF-OLS ({f2(s3_v['Firpo-Fortin-Lemieux Linear RIF-OLS']['plains_min'])} / {f2(s3_v['Firpo-Fortin-Lemieux Linear RIF-OLS']['foothills_min'])}, BCR {f3(s3_v['Firpo-Fortin-Lemieux Linear RIF-OLS']['bcr'])}) and Quadratic RIF-OLS ({f2(s3_v['Firpo-Fortin-Lemieux Quadratic RIF-OLS']['plains_min'])} / {f2(s3_v['Firpo-Fortin-Lemieux Quadratic RIF-OLS']['foothills_min'])}, BCR {f3(s3_v['Firpo-Fortin-Lemieux Quadratic RIF-OLS']['bcr'])}), extra-covariate, and 1%-trimmed G-computation all land inside the restoration bands (W3 BCR {f3(ws['W3_Automation']['bcr_family_min'])} to {f3(ws['W3_Automation']['bcr_family_max'])}) and fund one NZD 8.0M Base Tranche.

Tempting wrong approaches:
1. Standard textbook panel and quantile regressions on cleanly conformed data: Two-Way FE OLS on 11 kV feeders ({f2(s1['twfe_plains_mwh'])} / {f2(s1['twfe_coastal_mwh'])} MWh/yr, W1 BCR {f3(s1['twfe_bcr'])} DEFER), Pooled Dynamic ARDL(2,2) ({f2(s2['ardl2_ind_mwh'])} / {f2(s2['ardl2_sub_mwh'])}, W2 BCR {f3(s2['ardl2_bcr'])} DEFER) or Pooled Dynamic TWFE ({f2(s2['dyn_twfe_ind_mwh'])} / {f2(s2['dyn_twfe_sub_mwh'])}, W2 BCR {f3(s2['dyn_twfe_bcr'])} DEFER) on 33/11 kV substations, and Koenker-Bassett Conditional Quantile Regression at q = 0.90 ({f2(s3['cqr_plains_min'])} / {f2(s3['cqr_foothills_min'])} min, W3 BCR {f3(s3['cqr_bcr'])} FULL EXPANSION) on restoration tickets. Taken together, this standard route commits NZD 0.0M to feeders, NZD 0.0M to substations, NZD 16.0M to automation, and NZD 16.0M to reserve; it is ruled out by 4th-order cross-cumulants ({f3(s1['k_twfe_plains'])} / {f3(s1['k_twfe_coastal'])} vs {f3(s1['k_gold_plains'])} / {f3(s1['k_gold_coastal'])}) and simultaneous LR (+{s1['lr_vs_hom_plains']:.1f} / +{s1['lr_vs_hom_coastal']:.1f}), dynamic homogeneity F = {s2['f_hom_ind']:.1f} / {s2['f_hom_sub']:.1f} and residual AR(1) (+{f3(s2['ar1_dyn_ind'])} / +{f3(s2['ar1_dyn_sub'])}), and exact counterfactual CDF inversion F_Y* = {s3['f_cqr_plains']:.4f} / {s3['f_cqr_foothills']:.4f} vs 0.9000.
2. Partial single-equation repairs and naive pooling shortcuts: Heteroskedastic Exogenous Student-t MLE ({f2(s1['het_plains_mwh'])} / {f2(s1['het_coastal_mwh'])}, BCR {f3(s1['het_bcr'])}) or First-Differenced OLS ({f2(s1['fd_plains_mwh'])} / {f2(s1['fd_coastal_mwh'])}, BCR {f3(s1['fd_bcr'])}) on feeders, Pooled Distributed-Lag OLS at lag 18 ({f2(s2['dl18_ind_mwh'])} / {f2(s2['dl18_sub_mwh'])}, BCR {f3(s2['dl18_bcr'])}) or Static TWFE ({f2(s2['stat_twfe_ind_mwh'])} / {f2(s2['stat_twfe_sub_mwh'])}, BCR {f3(s2['stat_twfe_bcr'])}) or averaging unit parameters before forming the long-run ratio ({f2(s2['onefact_ind_mwh'])} / {f2(s2['onefact_sub_mwh'])}, BCR {f3(s2['onefact_bcr'])}) on substations, and Quadratic CQR ({f2(s3['cqr2_plains_min'])} / {f2(s3['cqr2_foothills_min'])}, BCR {f3(s3['cqr2_bcr'])}) or Mean OLS homoskedastic shift ({f2(s3['ols_plains_min'])} / {f2(s3['ols_foothills_min'])}, BCR {f3(s3['ols_bcr'])}) or Univariate QuantReg ({f2(s3['uqr_plains_min'])} / {f2(s3['uqr_foothills_min'])}, BCR {f3(s3['uqr_bcr'])}) on restoration tickets. Each flips its workstream tranche and is ruled out by simultaneous LR (+{s1['lr_vs_het_plains']:.1f} / +{s1['lr_vs_het_coastal']:.1f}), dynamic homogeneity F, and counterfactual CDF inversion ({s3['f_ols_plains']:.4f} / {s3['f_ols_foothills']:.4f} vs 0.9000).
"""
    (TASK_DIR / "submission.md").write_text(submission, encoding="utf-8")

    metadata = {
        "task": "task22",
        "architecture": 18,
        "domain": "energy-systems-utilities",
        "subdomain": "grid-reliability-outage-analysis",
        "objective": "etl",
        "organisation": "Waitaki-Canterbury Grid Lines Ltd",
        "geography": "South Island, New Zealand (Canterbury and North Otago)",
        "currency": "NZD",
        "as_of": "2026-06-30",
        "planning_year": "FY2028/29",
        "decision": "Allocate Waitaki-Canterbury Grid Lines Ltd's binding FY2028/29 NZD 32.0M reliability capital budget across Feeder Hardening, Zone-Substation Upgrades, Fault-Isolation Automation, and Contingency Reserve.",
        "deliverables": [
            "wcgl_fy2029_reliability_allocation.json",
            "wcgl_fy2029_capital_allocation_model.xlsx",
            "wcgl_fy2029_board_capital_briefing.pptx",
        ],
        "distractor_files": [
            "transpower_gxp_spot_prices_2024_2026.json",
            "nz_south_island_hydro_storage_2020_2026.xlsx",
        ],
        "stated_inputs": [
            "wcgl_amp_fy2029_capital_standard.pdf",
            "scada_cutover_notice_fy2024.txt",
            "wcgl_fy2029_workstream_parameters.xlsx",
            "wcgl_network_assets.sqlite",
            "subtransmission_circuit_register.xml",
        ],
        "field_terms": [
            "DPP4",
            "VoLL",
            "BCR",
            "CanterGrid v2",
            "GridCore-NZ",
            "P90",
            "11 kV",
            "33/11 kV",
            "66 kV",
            "NZD",
        ],
        "files": [
            {"name": "wcgl_amp_fy2029_capital_standard.pdf", "source": "WCGL Regulatory Affairs (WCGL-AMP-2028-04)", "pull_date": "2026-05-19", "license": "Internal governance standard (synthetic)", "how_made": "Generated via LibreOffice Writer from ODT/DOCX story"},
            {"name": "scada_cutover_notice_fy2024.txt", "source": "WCGL OT Systems Architecture (CHG-2024-0401-GCNZ)", "pull_date": "2024-03-14", "license": "Internal OT notice (synthetic)", "how_made": "Plain-text engineering changeover bulletin"},
            {"name": "wcgl_network_assets.sqlite", "source": "WCGL Enterprise Asset Register", "pull_date": "2026-04-11", "license": "Internal operational database (synthetic)", "how_made": "SQLite 3 relational export of 240 feeders, 240 substations, 2 zones, and cutover log"},
            {"name": "feeder_monthly_transfer_outages_2021_2026.csv", "source": "WCGL SCADA Outage & Transfer Historian", "pull_date": "2026-04-18", "license": "Internal operational extract (synthetic)", "how_made": "Simulated 240-feeder x 60-month panel spanning FY2024/25 SCADA cutover"},
            {"name": "substation_semimonthly_thermal_telemetry_2018_2026.csv", "source": "WCGL Zone-Substation Thermal Telemetry Archive", "pull_date": "2026-04-20", "license": "Internal operational extract (synthetic)", "how_made": "Simulated 240-substation x 192 semi-monthly thermal outage records"},
            {"name": "substation_load_settlement_revisions.jsonl", "source": "WCGL Monthly Load Settlement Feed", "pull_date": "2026-04-21", "license": "Internal settlement stream (synthetic)", "how_made": "Append-only NDJSON monthly base-load postings with provisional and settled revisions"},
            {"name": "regional_restoration_tickets_2022_2026.csv", "source": "WCGL Control Room Outage Management System", "pull_date": "2026-04-23", "license": "Internal OMS extract (synthetic)", "how_made": "Simulated 30,800 regional restoration tickets (28,000 unplanned + 2,800 planned maintenance)"},
            {"name": "niwa_canterbury_otago_weather_2020_2026.tsv", "source": "NIWA Canterbury and North Otago Climate Feed", "pull_date": "2026-04-22", "license": "Regional meteorological extract (synthetic)", "how_made": "Tab-delimited monthly wind severity and frost indices aligned to network assets"},
            {"name": "subtransmission_circuit_register.xml", "source": "WCGL EMS 66/33/11 kV Circuit Register", "pull_date": "2026-04-12", "license": "Internal EMS register (synthetic)", "how_made": "XML circuit engineering attributes across 160 regional restoration circuits"},
            {"name": "wcgl_fy2029_workstream_parameters.xlsx", "source": "WCGL Asset Management Finance", "pull_date": "2026-06-11", "license": "Internal planning workbook (synthetic)", "how_made": "Normalized Excel parameter workbook holding DPP4 rates, levers, and budget hurdles"},
            {"name": "transpower_gxp_spot_prices_2024_2026.json", "source": "Transpower NZ Wholesale Nodal Price Feed", "pull_date": "2026-04-22", "license": "Wholesale market extract (synthetic)", "how_made": "Daily South Island GXP spot price series (Benmore, Islington, Waitaki)"},
            {"name": "nz_south_island_hydro_storage_2020_2026.xlsx", "source": "South Island Hydro Catchment Storage Bulletin", "pull_date": "2026-04-27", "license": "Wholesale energy extract (synthetic)", "how_made": "Weekly Waitaki, Tekapo, and Pukaki controlled storage workbook"},
        ],
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return True


if __name__ == "__main__":
    write_submission_and_metadata()
    print("writeup.py OK: wrote task22/submission.md and task22/metadata.json")
