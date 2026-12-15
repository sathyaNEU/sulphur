#!/usr/bin/env python3
"""task22/generator/writeup.py -- Architecture 19 submission.md and metadata.json emitter.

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

    def f2(x):
        return f"{x:,.2f}"

    def f3(x):
        return f"{x:,.3f}"

    s1_v = {v["name"]: v for v in s1["variants"]}
    s2_v = {v["name"]: v for v in s2["variants"]}
    s3_v = {v["name"]: v for v in s3["variants"]}

    submission = f"""## Final Recommendation

Allocate NZD 8.0M each to Feeder Hardening, Substation Thermal Reconditioning, and Fault-Isolation Automation as three Base Tranches and retain NZD 8.0M in Contingency Reserve, rejecting workstream deferrals and rejecting Full Expansion of any workstream. Under the FY2028/29 11 kV feeder hardening plan, avoided annual unplanned outage energy reaches {f2(gr['W1_Plains_Avoided_MWh'])} MWh/yr on Plains Rural feeders and {f2(gr['W1_Coastal_Avoided_MWh'])} MWh/yr on Coastal Mixed feeders (Base BCR {f3(ws['W1_Feeder']['bcr'])}). Under the 33/11 kV transformer-bay thermal reconditioning plan, avoided annual thermal outage energy reaches {f2(gr['W2_Industrial_Avoided_MWh'])} MWh/yr on Industrial Baseload bays and {f2(gr['W2_Suburban_Avoided_MWh'])} MWh/yr on Suburban Mixed bays (Base BCR {f3(ws['W2_Substation']['bcr'])}). Under the 66 kV regional fault-isolation rollout, expected restoration-duration savings reach {f2(gr['W3_Plains_Saved_Min'])} minutes on Canterbury Plains circuits and {f2(gr['W3_Foothills_Saved_Min'])} minutes on Foothills and Coastal circuits (Base BCR {f3(ws['W3_Automation']['bcr'])}).

## Supplementary Questions

### wcgl_fy2029_reliability_allocation.json
Commerce Commission AMP register JSON schedule reporting the recommended FY2028/29 NZD 8.0M tranche split across the three workstreams and NZD 8.0M Contingency Reserve, each workstream's Base BCR, and all six sub-class reliability estimates.

### wcgl_fy2029_capital_allocation_model.xlsx
Six-tab live formula-linked investment workbook opening on Executive Summary, supported by Capital Schedule, Feeder Hardening, Bay Reconditioning, Restoration Automation, and Conformation Notes.

### wcgl_fy2029_board_capital_briefing.pptx
Six-slide executive board presentation opening on Slide 1 with the recommended FY2028/29 capital split across the three workstreams and Contingency Reserve.

1. Projected FY2028/29 avoided annual unplanned outage energy from 11 kV feeder load-transfer hardening (MWh/yr):
a. Plains Rural feeders: {f2(gr['W1_Plains_Avoided_MWh'])} MWh/yr (SE {f2(se['W1_Plains_Avoided_MWh'])}; band {f2(bd['W1_Plains_Avoided_MWh'][0])} to {f2(bd['W1_Plains_Avoided_MWh'][1])}).
b. Coastal Mixed feeders: {f2(gr['W1_Coastal_Avoided_MWh'])} MWh/yr (SE {f2(se['W1_Coastal_Avoided_MWh'])}; band {f2(bd['W1_Coastal_Avoided_MWh'][0])} to {f2(bd['W1_Coastal_Avoided_MWh'][1])}).

2. Projected FY2028/29 avoided annual thermal outage energy from 33/11 kV transformer-bay post-trip reconditioning (MWh/yr):
a. Industrial Baseload bays: {f2(gr['W2_Industrial_Avoided_MWh'])} MWh/yr (SE {f2(se['W2_Industrial_Avoided_MWh'])}; band {f2(bd['W2_Industrial_Avoided_MWh'][0])} to {f2(bd['W2_Industrial_Avoided_MWh'][1])}).
b. Suburban Mixed bays: {f2(gr['W2_Suburban_Avoided_MWh'])} MWh/yr (SE {f2(se['W2_Suburban_Avoided_MWh'])}; band {f2(bd['W2_Suburban_Avoided_MWh'][0])} to {f2(bd['W2_Suburban_Avoided_MWh'][1])}).

3. Projected FY2028/29 expected restoration-duration savings from 66 kV regional two-stage fault-isolation automation (minutes saved):
a. Canterbury Plains circuits: {f2(gr['W3_Plains_Saved_Min'])} minutes saved (SE {f2(se['W3_Plains_Saved_Min'])}; band {f2(bd['W3_Plains_Saved_Min'][0])} to {f2(bd['W3_Plains_Saved_Min'][1])}).
b. Foothills and Coastal circuits: {f2(gr['W3_Foothills_Saved_Min'])} minutes saved (SE {f2(se['W3_Foothills_Saved_Min'])}; band {f2(bd['W3_Foothills_Saved_Min'][0])} to {f2(bd['W3_Foothills_Saved_Min'][1])}).

## Step-by-Step

### Independent step 1: 11 kV feeder load-transfer avoided outage energy
1. Conformed all {cf['step1_rows']['raw']:,} feeder-month records in `feeder_monthly_transfer_outages_2021_2026.csv` across FY2021/22 to FY2025/26 using `wcgl_network_assets.sqlite` and `scada_cutover_notice_fy2024.txt`, dividing {cf['step1_rows']['legacy']:,} pre-1 April 2024 CanterGrid v2 kWh and kW rows by 1,000, mapping legacy `CG2-F*` identifiers to 120 Plains Rural and 120 Coastal Mixed canonical feeders, joining monthly `wind_severity_idx` from `niwa_canterbury_otago_weather_2019_2026.tsv`, and reading uniform FY2028/29 transfer relief levers (0.19 MW Plains Rural, 0.18 MW Coastal Mixed) and VoLL (NZD 24,000/MWh) from `wcgl_fy2029_workstream_parameters.xlsx`.
2. Diagnosed contemporaneous bidirectional simultaneity between unplanned outages and feeder transfer load after removing feeder fixed effects, month fixed effects, and regional wind severity: textbook two-way fixed-effects OLS attains high within-R^2 ({f3(s1['r2_twfe_plains'])} Plains / {f3(s1['r2_twfe_coastal'])} Coastal) with flat singular-value ratio s1/s2 ({s1['sv1_sv2_plains']:.2f} / {s1['sv1_sv2_coastal']:.2f}) on the 120 x 60 two-way demeaned feeder-month transfer-load matrix, yet attenuates avoided outage energy downward to {f2(s1['twfe_plains_mwh'])} Plains / {f2(s1['twfe_coastal_mwh'])} Coastal MWh/yr (BCR {f3(s1['twfe_bcr'])}, deferring the workstream). Standardized 4th-order residual-regressor cross-cumulant norms reject exogenous TWFE decisively ({f3(s1['k_twfe_plains'])} / {f3(s1['k_twfe_coastal'])} vs {f3(s1['k_gold_plains'])} / {f3(s1['k_gold_coastal'])}), as do simultaneous likelihood-ratio tests against both homoskedastic exogenous Student-t MLE (LR +{s1['lr_vs_hom_plains']:.1f} / +{s1['lr_vs_hom_coastal']:.1f}) and heteroskedastic exogenous Student-t MLE with log-scale variance link log(s_eps) = s0 + c * log(1 + x^2) ({f2(s1['het_plains_mwh'])} / {f2(s1['het_coastal_mwh'])} MWh/yr, BCR {f3(s1['het_bcr'])}, LR +{s1['lr_vs_het_plains']:.1f} / +{s1['lr_vs_het_coastal']:.1f}); First-Differenced OLS ({f2(s1['fd_plains_mwh'])} / {f2(s1['fd_coastal_mwh'])}, BCR {f3(s1['fd_bcr'])}) retains the same contemporaneous bias.
3. Maximized the joint simultaneous Student-t pseudo-maximum likelihood with structural Jacobian log|1 - beta * delta| per feeder class on the two-way and weather-residualized series (unique positive causal load-to-outage root beta = {s1['beta_plains']:.4f} Plains and {s1['beta_coastal']:.4f} Coastal MWh/month per MW; reverse shedding root delta = {s1['delta_plains']:.4f} / {s1['delta_coastal']:.4f}), computed standard errors ({f2(se['W1_Plains_Avoided_MWh'])} / {f2(se['W1_Coastal_Avoided_MWh'])} MWh/yr) via deterministic 20-block feeder-cluster jackknife, and multiplied by 120 feeders x 12 months x uniform relief levers per Standard `WCGL-AMP-2028-04`, yielding Base BCR {f3(ws['W1_Feeder']['bcr'])} (annual benefit NZD {f3(ws['W1_Feeder']['annual_benefit_nzdm'])}M/yr).
4. Result: Projected FY2028/29 avoided annual unplanned outage energy is {f2(gr['W1_Plains_Avoided_MWh'])} MWh/yr on Plains Rural feeders (band {f2(bd['W1_Plains_Avoided_MWh'][0])} to {f2(bd['W1_Plains_Avoided_MWh'][1])}) and {f2(gr['W1_Coastal_Avoided_MWh'])} MWh/yr on Coastal Mixed feeders (band {f2(bd['W1_Coastal_Avoided_MWh'][0])} to {f2(bd['W1_Coastal_Avoided_MWh'][1])}).

### Independent step 2: 33/11 kV transformer-bay post-trip reconditioning avoided outage energy
1. Conformed all {cf['step2_trips']['raw']:,} annual thermal-trip records in `substation_bay_thermal_trips_2019_2026.csv` across FY2019/20 to FY2025/26 (mapping {cf['step2_trips']['legacy']:,} pre-1 April 2024 `CG2-B*` identifiers via `wcgl_network_assets.sqlite` into a balanced 7-year panel of 3,000 Industrial Baseload and 3,000 Suburban Mixed bays), collapsed {cf['step2_jsonl']['raw']:,} append-only lines in `bay_load_settlement_revisions.jsonl` to maximum `revision_no` ({cf['step2_jsonl']['superseded']:,} superseded provisional postings excluded; pre-cutover kW divided by 1,000 to MW), and read filed outage-energy-per-trip parameters (0.172 MWh/trip Industrial, 0.164 MWh/trip Suburban) and VoLL (NZD 24,000/MWh) from `wcgl_fy2029_workstream_parameters.xlsx`.
2. Tested standard dynamic binary and linear panel estimators against initial-conditions and distant-lag recurrence diagnostics: Pooled Dynamic Logit conflates permanent bay fragility with true post-trip state dependence ({f2(s2['pool_ind_mwh'])} Industrial / {f2(s2['pool_sub_mwh'])} Suburban MWh/yr, BCR {f3(s2['pool_bcr'])}); Naive Random-Effects Dynamic Logit GLMM (omitting FY2019/20 initial condition Y_0) converges cleanly to an interior random-effect standard deviation ({s2['nre_sig_ind']:.2f} / {s2['nre_sig_sub']:.2f}) beating Pooled Logit by LR +{s2['lr_nre_vs_pool_ind']:.1f} / +{s2['lr_nre_vs_pool_sub']:.1f}, yet still strongly overstates state dependence at {f2(s2['nre_ind_mwh'])} / {f2(s2['nre_sub_mwh'])} MWh/yr (BCR {f3(s2['nre_bcr'])}, falsely triggering Full Expansion). Similarly, Linear Arellano-Bond FD-2SLS overweights mid-propensity switchers ({f2(s2['ab_ind_mwh'])} / {f2(s2['ab_sub_mwh'])}, BCR {f3(s2['ab_bcr'])}), whereas Linear TWFE OLS ({f2(s2['twfe_ind_mwh'])} / {f2(s2['twfe_sub_mwh'])}, BCR {f3(s2['twfe_bcr'])}) and Static Conditional FE Logit BUC ({f2(s2['buc_ind_mwh'])} / {f2(s2['buc_sub_mwh'])}, BCR {f3(s2['buc_bcr'])}, dynamic gamma collapsed to {f3(s2['buc_g_ind'])} / {f3(s2['buc_g_sub'])}) collapse downward into Defer. Initial-conditions likelihood-ratio tests reject Naive RE decisively (LR +{s2['lr_wl_vs_nre_ind']:.1f} / +{s2['lr_wl_vs_nre_sub']:.1f}), observed distant-lag recurrence P(Y_t = 1 | Y_t-1 = 0, Y_0 = 1) = {f3(s2['p_dl_obs_ind'])} / {f3(s2['p_dl_obs_sub'])} matches the initial-conditions model ({f3(s2['p_dl_gold_ind'])} / {f3(s2['p_dl_gold_sub'])}) against Naive RE ({f3(s2['p_dl_nre_ind'])} / {f3(s2['p_dl_nre_sub'])}), and Honore-Kyriazidou (2000) semiparametric conditional dynamic logit corroborates true state dependence (gamma = {f3(s2['gamma_hk_ind'])} / {f3(s2['gamma_hk_sub'])}).
3. Fitted Heckman (1981) joint initial-conditions dynamic random-effects logit MLE (20-point Gauss-Hermite quadrature jointly modeling FY2019/20 initial trip status and FY2020/21-FY2025/26 transitions at settled annual peak bay load MW; state dependence gamma = {s2['gamma_ind']:.4f} Industrial and {s2['gamma_sub']:.4f} Suburban), integrated the exact bay-level posterior avoided-trip rate E[Y_t-1 * (P_1 - P_0)] (algebraically identical in the stationary chain to the marginal steady-state reduction E[Y_t] - E[P(gamma = 0)]), scaled by 3,000 bays per class ({f2(s2['avoid_trips_ind'])} Industrial and {f2(s2['avoid_trips_sub'])} Suburban trips avoided annually) and filed MWh/trip factors (0.172 / 0.164), and computed standard errors ({f2(se['W2_Industrial_Avoided_MWh'])} / {f2(se['W2_Suburban_Avoided_MWh'])} MWh/yr) via deterministic 20-block bay-cluster jackknife, yielding Base BCR {f3(ws['W2_Substation']['bcr'])} (annual benefit NZD {f3(ws['W2_Substation']['annual_benefit_nzdm'])}M/yr).
4. Result: Projected FY2028/29 avoided annual thermal outage energy is {f2(gr['W2_Industrial_Avoided_MWh'])} MWh/yr on Industrial Baseload bays (band {f2(bd['W2_Industrial_Avoided_MWh'][0])} to {f2(bd['W2_Industrial_Avoided_MWh'][1])}) and {f2(gr['W2_Suburban_Avoided_MWh'])} MWh/yr on Suburban Mixed bays (band {f2(bd['W2_Suburban_Avoided_MWh'][0])} to {f2(bd['W2_Suburban_Avoided_MWh'][1])}).

### Independent step 3: 66 kV/11 kV two-stage regional automation expected restoration-time savings
1. Conformed all {cf['step3_tickets']['raw']:,} tickets in `regional_restoration_tickets_2022_2026.csv` across FY2022/23 to FY2025/26, excluding {cf['step3_tickets']['planned_excluded']:,} `PLANNED_MAINTENANCE` tickets per DPP4 scope rules, converting {cf['step3_tickets']['legacy_seconds']:,} pre-1 April 2024 duration rows from seconds to minutes (dividing by 60), verifying strict chronological operational order `stage1_isolation_min < backlog_reading_min < stage2_backfeed_min < restoration_duration` on all {cf['step3_tickets']['unplanned']:,} unplanned tickets, joining `overhead_exposure_idx` for all {cf['circuits']} circuits (80 Canterbury Plains, 80 Foothills and Coastal) from `subtransmission_circuit_register.xml`, and reading DPP4 expected restoration-minute tariffs (NZD 0.0298M/yr Plains, NZD 0.0284M/yr Foothills per expected minute saved) from `wcgl_fy2029_workstream_parameters.xlsx`.
2. Diagnosed chronological time-varying treatment-confounder and collider feedback through `post_isolation_backlog_idx` (L2): Stage 1 automated isolation sharply lowers post-isolation backlog (t = {s3['t_a1_L2_plains']:.1f} Plains / {s3['t_a1_L2_foothills']:.1f} Foothills), higher backlog strongly locks out Stage 2 automated backfeed switching (t = {s3['t_L2_a2_plains']:.1f} / {s3['t_L2_a2_foothills']:.1f}), and backlog strongly predicts final restoration duration conditional on both switching stages and baseline covariates (t = +{s3['t_L2_Y_plains']:.1f} / +{s3['t_L2_Y_foothills']:.1f}). Consequently, standard single-stage regressions fail on both sides: careful all-covariate OLS controlling for L2 attains R^2 = {f3(s3['r2_olsL_plains'])} / {f3(s3['r2_olsL_foothills'])} with strictly positive total savings yet collider-biases Stage 1 downward to {f2(s3['ols_L2_plains_min'])} / {f2(s3['ols_L2_foothills_min'])} min (BCR {f3(s3['ols_L2_bcr'])}, deferring automation; identical under Quadratic OLS with L2 at {f2(s3['ols_qL2_plains_min'])} / {f2(s3['ols_qL2_foothills_min'])}, BCR {f3(s3['ols_qL2_bcr'])}, and QuantReg q = 0.50 at {f2(s3['qr50_L2_plains_min'])} / {f2(s3['qr50_L2_foothills_min'])}, BCR {f3(s3['qr50_L2_bcr'])}). Conversely, omitting post-Stage-1 L2 leaves Stage 2 confounded and inflates savings to {f2(s3['ols_noL2_plains_min'])} / {f2(s3['ols_noL2_foothills_min'])} min (BCR {f3(s3['ols_noL2_bcr'])}, falsely triggering Full Expansion), as do single-stage IPW on baseline covariates ({f2(s3['ipw_1stage_plains_min'])} / {f2(s3['ipw_1stage_foothills_min'])}, BCR {f3(s3['ipw_1stage_bcr'])}) and raw (0,0)-(1,1) comparisons ({f2(s3['raw_plains_min'])} / {f2(s3['raw_foothills_min'])}, BCR {f3(s3['raw_bcr'])}).
3. Evaluated the counterfactual joint two-stage automation regime (1, 1) versus manual baseline (0, 0) per zone via Robins (1986) sequential iterated conditional expectations (ICE) with full interactions (Stage 2 outcome regression on L2, circuit overhead exposure Z1, storm gust Z2, and pairwise interactions within each joint arm, followed by Stage 1 regression of predicted Q2 on Z1, Z2, and Z1 * Z2 within each Stage 1 arm, averaged over the empirical baseline covariate distribution; manual regime E[Y(0,0)] = {f2(s3['ey00_plains_r2'])} / {f2(s3['ey00_foothills_r2'])} min shifting to full-automation E[Y(1,1)] = {f2(s3['ey11_plains_r2'])} / {f2(s3['ey11_foothills_r2'])} min; Stage 2 propensities bounded strictly in [{f3(s3['p2_min_plains'])}, {f3(s3['p2_max_plains'])}] Plains and [{f3(s3['p2_min_foothills'])}, {f3(s3['p2_max_foothills'])}] Foothills), computed standard errors ({f2(se['W3_Plains_Saved_Min'])} / {f2(se['W3_Foothills_Saved_Min'])} min) via deterministic 20-block jackknife, and applied filed DPP4 tariffs, yielding Base BCR {f3(ws['W3_Automation']['bcr'])} (annual benefit NZD {f3(ws['W3_Automation']['annual_benefit_nzdm'])}M/yr).
4. Result: Projected FY2028/29 expected restoration-duration savings are {f2(gr['W3_Plains_Saved_Min'])} minutes on Canterbury Plains circuits (band {f2(bd['W3_Plains_Saved_Min'][0])} to {f2(bd['W3_Plains_Saved_Min'][1])}) and {f2(gr['W3_Foothills_Saved_Min'])} minutes on Foothills and Coastal circuits (band {f2(bd['W3_Foothills_Saved_Min'][0])} to {f2(bd['W3_Foothills_Saved_Min'][1])}).

### Combine
Excluding out-of-scope bulk wholesale GXP spot prices (`transpower_gxp_spot_prices_2024_2026.json`, 2,190 daily node records) and South Island hydro storage (`nz_south_island_hydro_storage_2020_2026.xlsx`, 313 weekly catchment records) per Standard `WCGL-AMP-2028-04` Section 1, the three independent workstreams yield annualized benefits of NZD {f3(ws['W1_Feeder']['annual_benefit_nzdm'])}M/yr (W1_Feeder BCR {f3(ws['W1_Feeder']['bcr'])}, headroom +{f3(ws['W1_Feeder']['headroom_floor'])} above 1.25 and +{f3(ws['W1_Feeder']['headroom_expansion'])} below 2.25), NZD {f3(ws['W2_Substation']['annual_benefit_nzdm'])}M/yr (W2_Substation BCR {f3(ws['W2_Substation']['bcr'])}, headroom +{f3(ws['W2_Substation']['headroom_floor'])} above 1.25 and +{f3(ws['W2_Substation']['headroom_expansion'])} below 2.25), and NZD {f3(ws['W3_Automation']['annual_benefit_nzdm'])}M/yr (W3_Automation BCR {f3(ws['W3_Automation']['bcr'])}, headroom +{f3(ws['W3_Automation']['headroom_floor'])} above 1.25 and +{f3(ws['W3_Automation']['headroom_expansion'])} below 2.25) against the NZD 1.20M/yr Base Tranche charge. Every workstream qualifies cleanly for exactly one NZD 8.0M Base Tranche under the NZD 32.0M cap, committing NZD 24.0M across three tranches and retaining NZD 8.0M in Contingency Reserve, with every consistent estimator variant across all three workstreams holding the identical allocation.

## Alternative Answers / Paths

Valid routes:
1. Alternative consistent simultaneous non-Gaussian feeder estimators: Laplace Simultaneous PML ({f2(s1_v['Laplace Simultaneous PML']['plains_mwh'])} Plains / {f2(s1_v['Laplace Simultaneous PML']['coastal_mwh'])} Coastal MWh/yr, BCR {f3(s1_v['Laplace Simultaneous PML']['bcr'])}), Generalized Gaussian PML at p = 1.15 ({f2(s1_v['Generalized Gaussian PML (p=1.15)']['plains_mwh'])} / {f2(s1_v['Generalized Gaussian PML (p=1.15)']['coastal_mwh'])}) and p = 1.30 ({f2(s1_v['Generalized Gaussian PML (p=1.30)']['plains_mwh'])} / {f2(s1_v['Generalized Gaussian PML (p=1.30)']['coastal_mwh'])}), Hyperbolic-Secant PML ({f2(s1_v['Hyperbolic-Secant PML']['plains_mwh'])} / {f2(s1_v['Hyperbolic-Secant PML']['coastal_mwh'])}), Skew-t PML ({f2(s1_v['Skew-t Simultaneous PML']['plains_mwh'])} / {f2(s1_v['Skew-t Simultaneous PML']['coastal_mwh'])}), 2-step and CUE 4th-order cumulant GMM ({f2(s1_v['2-Step 4th-Order Cumulant GMM']['plains_mwh'])} / {f2(s1_v['2-Step 4th-Order Cumulant GMM']['coastal_mwh'])} and {f2(s1_v['CUE 4th-Order Cumulant GMM']['plains_mwh'])} / {f2(s1_v['CUE 4th-Order Cumulant GMM']['coastal_mwh'])}), FastICA logcosh ({f2(s1_v['FastICA (logcosh)']['plains_mwh'])} / {f2(s1_v['FastICA (logcosh)']['coastal_mwh'])}) and cube ({f2(s1_v['FastICA (cube/kurtosis)']['plains_mwh'])} / {f2(s1_v['FastICA (cube/kurtosis)']['coastal_mwh'])}), global-month-FE, Huber-weighted, extra-weather, and 48-month/42-month subperiod Student-t PML all land inside the feeder bands (W1 BCR {f3(ws['W1_Feeder']['bcr_family_min'])} to {f3(ws['W1_Feeder']['bcr_family_max'])}) and fund one NZD 8.0M Base Tranche.
2. Alternative consistent initial-conditions dynamic binary transformer-bay estimators: Heckman Joint RE Logit at Q = 32 ({f2(s2_v['Heckman Joint RE Logit MLE Q=32']['ind_mwh'])} Industrial / {f2(s2_v['Heckman Joint RE Logit MLE Q=32']['sub_mwh'])} Suburban MWh/yr), Heckman marginal steady-state identity ({f2(s2_v['Heckman Joint RE Logit Marginal Identity']['ind_mwh'])} / {f2(s2_v['Heckman Joint RE Logit Marginal Identity']['sub_mwh'])}), Heckman FY2025/26 final-year evaluation ({f2(s2_v['Heckman Joint RE Logit FY2025/26 Final Year']['ind_mwh'])} / {f2(s2_v['Heckman Joint RE Logit FY2025/26 Final Year']['sub_mwh'])}), Heckman Joint RE Probit ({f2(s2_v['Heckman Joint RE Probit MLE']['ind_mwh'])} / {f2(s2_v['Heckman Joint RE Probit MLE']['sub_mwh'])}), Wooldridge (2005) Dynamic RE Logit CMLE ({f2(s2_v['Wooldridge Dynamic RE Logit CMLE Q=20']['ind_mwh'])} / {f2(s2_v['Wooldridge Dynamic RE Logit CMLE Q=20']['sub_mwh'])}, BCR {f3(s2_v['Wooldridge Dynamic RE Logit CMLE Q=20']['bcr'])}), Wooldridge Probit and heteroskedastic-variance CMLE, Rabe-Hesketh-Skrondal (2013) constrained CMLE ({f2(s2_v['Rabe-Hesketh-Skrondal Constrained CMLE']['ind_mwh'])} / {f2(s2_v['Rabe-Hesketh-Skrondal Constrained CMLE']['sub_mwh'])}), Full-Mundlak CMLE, 2-Component Gaussian-Mixture RE ({f2(s2_v['2-Component Gaussian-Mixture RE CMLE']['ind_mwh'])} / {f2(s2_v['2-Component Gaussian-Mixture RE CMLE']['sub_mwh'])}), Heckman-Singer (1984) K = 5 discrete-mass nonparametric MLE ({f2(s2_v['Heckman-Singer K=5 Discrete-Mass MLE']['ind_mwh'])} / {f2(s2_v['Heckman-Singer K=5 Discrete-Mass MLE']['sub_mwh'])}), Year-FE plus extra-weather CMLE, and T-1 subperiod CMLE all land inside the bay bands (W2 BCR {f3(ws['W2_Substation']['bcr_family_min'])} to {f3(ws['W2_Substation']['bcr_family_max'])}) and fund one NZD 8.0M Base Tranche.
3. Alternative consistent Robins two-stage restoration G-methods: linear, quadratic, Ridge, spline, extra-covariate, and 75% subperiod Sequential ICE, linear/quadratic/interacted Parametric G-Computation ({f2(s3_v['Parametric G-Computation Linear']['plains_min'])} Plains / {f2(s3_v['Parametric G-Computation Linear']['foothills_min'])} Foothills min, BCR {f3(s3_v['Parametric G-Computation Linear']['bcr'])}), linear and interacted Robins SNMM G-Estimation ({f2(s3_v['Robins SNMM G-Estimation Linear']['plains_min'])} / {f2(s3_v['Robins SNMM G-Estimation Linear']['foothills_min'])}), Logit Hajek, Logit stabilized, Probit Hajek, and 1-99% trimmed MSM-IPTW ({f2(s3_v['MSM-IPTW Logit Hajek']['plains_min'])} / {f2(s3_v['MSM-IPTW Logit Hajek']['foothills_min'])}, BCR {f3(s3_v['MSM-IPTW Logit Hajek']['bcr'])}), Logit and Probit Sequential DR-AIPW ({f2(s3_v['Sequential DR-AIPW Logit']['plains_min'])} / {f2(s3_v['Sequential DR-AIPW Logit']['foothills_min'])}), and Sequential 1-Step TMLE ({f2(s3_v['Sequential 1-Step TMLE']['plains_min'])} / {f2(s3_v['Sequential 1-Step TMLE']['foothills_min'])}) all land inside the restoration bands (W3 BCR {f3(ws['W3_Automation']['bcr_family_min'])} to {f3(ws['W3_Automation']['bcr_family_max'])}) and fund one NZD 8.0M Base Tranche.

Tempting wrong approaches:
1. Standard textbook panel, random-effects, and regression models on cleanly conformed data: Two-Way FE OLS on 11 kV feeders ({f2(s1['twfe_plains_mwh'])} / {f2(s1['twfe_coastal_mwh'])} MWh/yr, W1 BCR {f3(s1['twfe_bcr'])} DEFER), Naive RE Dynamic Logit GLMM omitting FY2019/20 initial condition Y_0 on 33/11 kV bays ({f2(s2['nre_ind_mwh'])} / {f2(s2['nre_sub_mwh'])} MWh/yr, W2 BCR {f3(s2['nre_bcr'])} FULL EXPANSION), and all-covariate OLS controlling for post-isolation backlog L2 on restoration tickets ({f2(s3['ols_L2_plains_min'])} / {f2(s3['ols_L2_foothills_min'])} min, W3 BCR {f3(s3['ols_L2_bcr'])} DEFER). Taken together, this standard route commits NZD 0.0M to feeders, NZD 16.0M to bay reconditioning, NZD 0.0M to automation, and NZD 16.0M to reserve; it is ruled out by 4th-order cross-cumulants ({f3(s1['k_twfe_plains'])} / {f3(s1['k_twfe_coastal'])} vs {f3(s1['k_gold_plains'])} / {f3(s1['k_gold_coastal'])}) and simultaneous LR (+{s1['lr_vs_hom_plains']:.1f} / +{s1['lr_vs_hom_coastal']:.1f}), initial-conditions LR (+{s2['lr_wl_vs_nre_ind']:.1f} / +{s2['lr_wl_vs_nre_sub']:.1f}) and distant-lag recurrence ({f3(s2['p_dl_nre_ind'])} / {f3(s2['p_dl_nre_sub'])} vs observed {f3(s2['p_dl_obs_ind'])} / {f3(s2['p_dl_obs_sub'])}), and chronological collider-confounder triad t-statistics ({s3['t_a1_L2_plains']:.1f} / {s3['t_L2_a2_plains']:.1f} / +{s3['t_L2_Y_plains']:.1f}).
2. Alternative single-equation repairs and opposite-side shortcuts: Heteroskedastic Exogenous Student-t MLE ({f2(s1['het_plains_mwh'])} / {f2(s1['het_coastal_mwh'])}, BCR {f3(s1['het_bcr'])}) or First-Differenced OLS ({f2(s1['fd_plains_mwh'])} / {f2(s1['fd_coastal_mwh'])}, BCR {f3(s1['fd_bcr'])}) on feeders, Linear Arellano-Bond FD-2SLS ({f2(s2['ab_ind_mwh'])} / {f2(s2['ab_sub_mwh'])}, BCR {f3(s2['ab_bcr'])} FULL), Pooled Logit plus Y_0 without random effects ({f2(s2['onefact_ind_mwh'])} / {f2(s2['onefact_sub_mwh'])}, BCR {f3(s2['onefact_bcr'])} FULL), Linear TWFE ({f2(s2['twfe_ind_mwh'])} / {f2(s2['twfe_sub_mwh'])}, BCR {f3(s2['twfe_bcr'])} DEFER), or Static Conditional FE BUC ({f2(s2['buc_ind_mwh'])} / {f2(s2['buc_sub_mwh'])}, BCR {f3(s2['buc_bcr'])} DEFER) on bays, and omitting L2 ({f2(s3['ols_noL2_plains_min'])} / {f2(s3['ols_noL2_foothills_min'])}, BCR {f3(s3['ols_noL2_bcr'])} FULL), single-stage IPW ({f2(s3['ipw_1stage_plains_min'])} / {f2(s3['ipw_1stage_foothills_min'])}, BCR {f3(s3['ipw_1stage_bcr'])} FULL), or summing marginal Stage 1 with conditional Stage 2 ({f2(s3['onefact_plains_min'])} / {f2(s3['onefact_foothills_min'])}, BCR {f3(s3['onefact_bcr'])} FULL) on restoration tickets. Each flips its workstream tranche and is ruled out by the same data checks: simultaneous LR (+{s1['lr_vs_het_plains']:.1f} / +{s1['lr_vs_het_coastal']:.1f} vs heteroskedastic exogenous), initial-conditions LR (+{s2['lr_wl_vs_nre_ind']:.1f} / +{s2['lr_wl_vs_nre_sub']:.1f}) and distant-lag recurrence ({f3(s2['p_dl_gold_ind'])} / {f3(s2['p_dl_gold_sub'])} vs observed {f3(s2['p_dl_obs_ind'])} / {f3(s2['p_dl_obs_sub'])}), and chronological collider-confounder triad t-statistics ({s3['t_a1_L2_plains']:.1f} / {s3['t_L2_a2_plains']:.1f} / +{s3['t_L2_Y_plains']:.1f}).
"""
    (TASK_DIR / "submission.md").write_text(submission, encoding="utf-8")

    metadata = {
        "task": "task22",
        "architecture": 19,
        "domain": "energy-systems-utilities",
        "subdomain": "grid-reliability-outage-analysis",
        "objective": "etl",
        "organisation": "Waitaki-Canterbury Grid Lines Ltd",
        "geography": "South Island, New Zealand (Canterbury and North Otago)",
        "currency": "NZD",
        "as_of": "2026-06-30",
        "planning_year": "FY2028/29",
        "decision": "Allocate Waitaki-Canterbury Grid Lines Ltd's binding FY2028/29 NZD 32.0M reliability capital budget across Feeder Hardening, Substation Thermal Reconditioning, Fault-Isolation Automation, and Contingency Reserve.",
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
            "11 kV",
            "33/11 kV",
            "66 kV",
            "NZD",
        ],
        "files": [
            {"name": "wcgl_amp_fy2029_capital_standard.pdf", "source": "WCGL Regulatory Affairs (WCGL-AMP-2028-04)", "pull_date": "2026-05-19", "license": "Internal governance standard (synthetic)", "how_made": "Generated via LibreOffice Writer from ODT/DOCX story"},
            {"name": "scada_cutover_notice_fy2024.txt", "source": "WCGL OT Systems Architecture (CHG-2024-0401-GCNZ)", "pull_date": "2024-03-14", "license": "Internal OT notice (synthetic)", "how_made": "Plain-text engineering changeover bulletin"},
            {"name": "wcgl_network_assets.sqlite", "source": "WCGL Enterprise Asset Register", "pull_date": "2026-04-11", "license": "Internal operational database (synthetic)", "how_made": "SQLite 3 relational export of 240 feeders, 6,000 transformer bays, 2 zones, and cutover log"},
            {"name": "feeder_monthly_transfer_outages_2021_2026.csv", "source": "WCGL SCADA Outage and Transfer Historian", "pull_date": "2026-04-18", "license": "Internal operational extract (synthetic)", "how_made": "Simulated 240-feeder x 60-month panel spanning FY2024/25 SCADA cutover"},
            {"name": "substation_bay_thermal_trips_2019_2026.csv", "source": "WCGL Zone-Substation Transformer-Bay Outage Archive", "pull_date": "2026-04-20", "license": "Internal operational extract (synthetic)", "how_made": "Simulated 6,000-bay x 7-FY binary thermal-trip panel across FY2019/20 to FY2025/26"},
            {"name": "bay_load_settlement_revisions.jsonl", "source": "WCGL Annual Bay Peak-Load Settlement Feed", "pull_date": "2026-04-21", "license": "Internal settlement stream (synthetic)", "how_made": "Append-only NDJSON annual peak bay-load postings with provisional and settled revisions"},
            {"name": "regional_restoration_tickets_2022_2026.csv", "source": "WCGL Control Room Outage Management System", "pull_date": "2026-04-23", "license": "Internal OMS extract (synthetic)", "how_made": "Regional OMS outage dispatch archive covering 28,000 unplanned incidents and 2,800 scheduled maintenance entries"},
            {"name": "niwa_canterbury_otago_weather_2019_2026.tsv", "source": "NIWA Canterbury and North Otago Climate Feed", "pull_date": "2026-04-22", "license": "Regional meteorological extract (synthetic)", "how_made": "Tab-delimited monthly feeder wind severity and annual bay weather anomaly archive"},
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
    print("writeup.py OK (Arch 19): wrote task22/submission.md and task22/metadata.json")
