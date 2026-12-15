# task23: FY2027/28 Lake Tallowmere dissolved reactive phosphorus remediation proposal selection

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Cinder-North Diversion | top-k | 1.929 | 0.0691 | 1.793 | 6.13 | 1.8 | forced |
| Gorse-East Wetland | top-k | 1.949 | 0.0459 | 1.083 | 0.9423 | 1.071 | S2 |
| Gorse-South Bioreactor | top-k | 2.294 | 0.0597 | 0.5306 | 1.77 | 0.5256 | S3 |
| Kestrel-North Interceptor | top-k | 1.886 | 0.0604 | 2.92 | 2.31 | 2.932 | S1 |

| Run route | Call | Cinder-North Diversion | Gorse-East Wetland | Gorse-South Bioreactor | Kestrel-North Interceptor |
|---|---|---|---|---|---|
| cutoff | wrong | 2.302 | 1.808 | 0.7373 | 2.399 |
| generous | wrong | 2.118 | 1.774 | 0.685 | 2.361 |
| hedge | wrong | 6.667 | 0.8669 | 1.628 | 2.746 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| L_cinder | R1 | 80.91 | 76.87 to 84.96 | moves | - | - | lost |
| L_gorse | R1 | 121.7 | 115.6 to 127.7 | moves | - | - | lost |
| L_kestrel | R1 | 82.33 | 78.21 to 86.45 | moves | - | - | lost |
| f_cinder_north | R2 | 30.51 | 28.99 to 32.04 | - | moves | - | lost |
| f_gorse_east | R2 | 62.97 | 59.82 to 66.12 | - | moves | - | lost |
| f_gorse_south | R2 | 22.64 | 21.51 to 23.78 | - | moves | - | lost |
| f_kestrel_north | R2 | 75.12 | 71.37 to 78.88 | - | moves | - | lost |
| beta_east | R3 | 1.26 | 1.197 to 1.323 | - | - | moves | lost |
| beta_north | R3 | 0.625 | 0.5938 to 0.6563 | - | - | - | earned |
| beta_south | R3 | 1.212 | 1.151 to 1.272 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 25.0 |
| R2 | S2 | 25.0 |
| R3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 60 |
| R2 lost alone | wrong | 60 |
| R3 lost alone | wrong | 68 |
| R1 and R2 lost | wrong | 35 |
| R1 and R3 lost | wrong | 43 |
| R2 and R3 lost | wrong | 43 |
| S1 fixed alone | wrong | 43 |
| S2 fixed alone | wrong | 43 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 18 |
| rigorous standard route | wrong | 18 |
| cutoff run route | wrong | 27 |
| generous run route | wrong | 27 |
| hedge run route | wrong | 33 |

CORE PASS level 5  task23

Unobserved part: Each FY2027/28 Lake Tallowmere capital remediation proposal's compliance-zone dissolved reactive phosphorus (DRP) abatement yield (ug/L DRP reduction per AUD million) multiplies three physical quantities that no instrument in the basin measures directly: (1) pure-source annual DRP load L_s (t P/yr) from each upstream land-use sector, because dilution at Tallowmere Main Weir prevents any pure-source water sample from arriving; (2) subsurface origin-destination karst conduit delivery share f_{a->b} (%) connecting each upstream recharge sub-basin to each receiving lake arm, because only the 3 upstream inflow gauges and 3 downstream spring-outlet gauges exist (5 independent conservation equations for 9 conduits); and (3) each lake arm's interventional causal DRP concentration response slope beta_b = dE[Y | do(U)] / dU (ug/L per t/yr), because no arm-level controlled load-injection experiment exists and only observational synoptic hydrochemistry events are logged.
Instruments: (a) Main Weir 4-tracer stream geochemistry archive (`main_weir_geochemistry_2021_2025.csv`, 10,000 samples + 400 blind lab duplicate splits) plus the metered 380.0 t P/yr baseline (`weir_annual_load_summary_2021_2025.csv`): sees mixed 4-tracer water signatures on the 3D simplex and pins lab precision sigma_lab = 0.08, but never observes pure-source end-members because dilution caps hold Kestrel <= 0.46, Cinder <= 0.56, Gorse <= 0.80, Alpine <= 0.72; read via standard EPA PMF/NMF it files Kestrel 103.32, Cinder 97.89, Gorse 92.01 t P/yr (and VCA/EMMA files 83.42, 123.55, 148.32) against golden 82.33, 80.91, 121.66. (b) Subsurface karst gauging archive (`subsurface_gauging_network_2019_2025.csv`, 20,000 3-hourly intervals across 3 upstream inflows and 3 downstream spring outlets): sees exact hydraulic totals and the full 5x5 margin covariance matrix, never individual conduits; read via constrained mass-balance NNLS it files Gorse-South 18.27%, Gorse-East 80.63%, Cinder-North 23.45%, Kestrel-North 92.71% (and proportional IPFP files 21.25%, 37.03%, 41.73%, 41.73%) against golden 22.64%, 62.97%, 30.51%, 75.12%. (c) Lake-arm synoptic hydrochemistry archive (`arm_hydrochemistry_events_2016_2025.ndjson`, 18,000 events across North, East, and South arms): sees identical 3-variable zero-skew triples (`arm_inflow_drp_load_t_yr`, `specific_conductance_us_cm`, `outlet_drp_conc_ug_l`) with twin R^2 gains when adding conductance in all three arms (0.734 -> 0.871 North, 0.704 -> 0.932 East, 0.708 -> 0.873 South), never causal direction labels; read via standard multiple OLS/GAM adjusting for conductance it files North 0.625, East 0.723, South 0.459 ug/L per t/yr (and bivariate OLS files 1.306, 1.260, 1.212) against golden 0.625, 1.260, 1.212.
Referee: Relative Frobenius reconstruction error of the observed 5x5 inflow-outflow gauge covariance matrix S_obs (purely on observed recharge and spring-outlet gauges, zero unobserved conduit flows read): golden Cao power-law Gaussian quasi-MLE (c = 2.0125) achieves 0.00802 relative Frobenius error, while constrained mass-balance NNLS errs by 0.101, Vardi Poisson c=1 tomography errs by 0.265 (and loses likelihood ratio chi^2 = 4,624.8, df = 1), and proportional IPFP errs by 0.465. In parallel, on Step 1 the 400 blind duplicate splits certify sigma_lab = 0.08 so the 4D data cloud's 4th singular value equals pure lab noise while NMF/VCA leave severe systematic negative-weight or boundary-facet misfits; on Step 3 all three arms exhibit zero skewness (|skew| <= 0.11) with strong excess kurtosis (+1.10 to +3.43), giving 6-DAG Laplace structural log-likelihood gaps of +650.0 (North W->U->Y), +586.8 (East U->Y->W), and +641.7 (South U->W->Y) plus 4th-order k22 residual independence diagnostics at 6+ sigma.
Strongest standard route: Per open member, the rigorous standard design runs EPA PMF/NMF on the cleaned 4-tracer stream geochemistry, constrained mass-balance NNLS (exact non-negative flow conservation, R^2 ~ 0.72) on the 20,000-row karst gauging network, and Huber robust multiple regression controlling for specific conductance across all three lake arms (supported by 5-fold CV and R^2 gain in every arm). That route scores Gorse-South Bioreactor at 0.5256 ug/L per AUD M (vs golden 2.2945) and Kestrel-North Interceptor at 2.932 (vs golden 1.8856), selecting Kestrel-North Interceptor and earning 18/100 on the v6 rubric. Each error is refuted directly in the archive: NMF violates the affine simplex facet support of `main_weir_geochemistry_2021_2025.csv`, constrained NNLS yields 0.101 covariance Frobenius error (12.6x Cao's 0.00802) on `subsurface_gauging_network_2019_2025.csv`, and adjusting for conductance in East and South arms fails the 6-DAG non-Gaussian likelihood and k22 cumulant independence test on `arm_hydrochemistry_events_2016_2025.ndjson`.
Said out loud:
- S1: "No pure-source geochemical sample exists at the mixing weir because asymmetric dilution caps keep every source below 100%, so exterior end-members must be recovered from the minimum-volume enclosing simplex facets rather than NMF/PMF or extreme samples." Dependent steps left (4): project cleaned 4-tracer matrix onto its 3D affine PCA subspace certified by blind duplicates; formulate and optimize the minimum-volume enclosing simplex (SISAL/MVES) with lab-noise hinge tolerance over all 4 oblique facet hyperplanes; map vertices back to 4-tracer space and match each source by qualitative dominant tracer; invert M_hat against the mean composition and scale by 380.0 t P/yr.
- S2: "Unobserved karst conduit flows obey super-linear constant-CV variance scaling, so margin regression recovers squared variance shares rather than mean flow shares and the conduit matrix must be inverted jointly with the scaling exponent c." Dependent steps left (4): reconcile unit cutovers and datum shifts to form the conserved 5-gauge margin series Y_t; compute the empirical 5-vector mean and 5x5 covariance matrix S_obs; jointly maximize the Cao-Davis-Vander Wiel-Yu power-law Gaussian quasi-log-likelihood (or minimize cross-covariance margin closure) over all 9 conduit means, dispersion phi, and exponent c; verify covariance reconstruction against c=1 Poisson and normalize each row to delivery shares f_{a->b}.
- S3: "Although specific conductance boosts R^2 and cross-validation in every lake arm, it has a different causal role in each arm (confounder, collider, or mediator), so full 3-node non-Gaussian causal-order discovery is required before choosing each arm's adjustment set." Dependent steps left (4): standardize pre-2020 stoichiometric basis shifts across all 18,000 arm events; evaluate all 6 candidate causal orderings per arm via non-Gaussian structural log-likelihood (Laplace/Student-t/GenNorm) or 4th-order k22 residual independence across all 3 structural equations; classify W's causal role per arm (confounder in North, collider in East, mediator in South); fit the total causal slope beta_b adjusting for W solely in North Arm and omitting W in East and South Arms.
Worth: S1 is worth 0.481 ug/L per AUD M on Kestrel-North Interceptor (8.0x the honest family spread of 0.0604; step bands +/-5% on L_kestrel [78.21, 86.45], L_cinder [76.87, 84.96], L_gorse [115.6, 127.7]); S2 is worth 0.547 ug/L per AUD M on Gorse-East Wetland (11.9x the honest family spread of 0.0459; step bands +/-5% on f_gorse_south [21.51, 23.78]%, f_gorse_east [59.82, 66.12]%, f_cinder_north [28.99, 32.04]%, f_kestrel_north [71.37, 78.88]%); S3 is worth 1.43 ug/L per AUD M on Gorse-South Bioreactor (23.9x the honest family spread of 0.0597; step bands +/-5% on beta_north [0.5938, 0.6563], beta_east [1.197, 1.323], beta_south [1.151, 1.272]).
Regimes: Second stump (each of the three stumps operates on its own disjoint archive and moves a different proposal past the golden leader when dropped alone: S1 flips Kestrel-North Interceptor to #1, S2 flips Gorse-East Wetland to #1, S3 flips Cinder-North Diversion to #1). Within Step 3, the three lake arms themselves form three distinct causal regimes: North Arm (confounder where adjusting for W succeeds), East Arm (collider where adjusting for W fails via endogenous selection bias), and South Arm (mediator where adjusting for W blocks the indirect path even though the Y~U+W residual remains independent of W).
Sharp:
- S1: (1) Why standard practice fails: EPA PMF/NMF and VCA/EMMA assume pure or near-pure end-member vertices lie inside the observed point cloud, so asymmetric dilution caps pull estimated vertices asymmetrically inward and distort mean sector shares by 21% to 25%. (2) What refutes it in the archive: projecting `main_weir_geochemistry_2021_2025.csv` onto its 3D affine plane (whose 4th singular value matches blind-duplicate lab SD 0.08) reveals a cleanly truncated 3D tetrahedron whose 4 flat bounding facets extrapolate to exterior end-members far outside the observed hull. (3) Why two-sided: under-extrapolating (NMF/PMF) flips the call to Kestrel-North Interceptor; over-extrapolating pure zero-background coordinate axes onto the mixing plane drops Gorse to 72.65 t P/yr and also flips the call to Kestrel-North Interceptor. (4) Why naming it leaves work: a one-fact box-corner quantile extrapolation misses all 3 sector loads (0% of R1) and still picks Kestrel-North Interceptor. (5) Variant invariance: 12 quadratic, Huber, softplus, multi-init, and split-half SISAL/MVES fits span +/-1.8% and hold Gorse-South Bioreactor #1.
- S2: (1) Why standard practice fails: constrained mass-balance NNLS and OLS assume additive homoscedastic flow fluctuations, but under constant-CV Gamma conduit flows Var(X_ab) scales with lam_ab^2 so Cov(R_a, C_b) scales with lam_ab^2 and regression recovers squared variance shares lam_ab^2 / sum_j lam_aj^2 instead of mean flow shares. (2) What refutes it in the archive: exact 5x5 covariance reconstruction on `subsurface_gauging_network_2019_2025.csv` gives 0.00802 Frobenius error for Cao QMLE (c = 2.0125) vs 0.101 for NNLS, 0.265 for Vardi c=1 Poisson (LR chi^2 = 4,624.8), and 0.465 for IPFP. (3) Why two-sided: under-smoothing (NNLS/Vardi c=1) over-concentrates big conduits and flips the call to Gorse-East Wetland; over-smoothing (c -> 12 IPFP limit) inflates Cinder-North from 30.5% to 39.8% and flips the call to Cinder-North Diversion. (4) Why naming it leaves work: fixing only covariance usage with Vardi Poisson c=1 keeps 0% of R2 and still picks Gorse-East Wetland. (5) Variant invariance: 12 Cao QMLE (free c, c=1.95/2.00/2.05, split halves) and power-law margin-closure variants (raw and IPFP-polished) span +/-2.1% and hold Gorse-South Bioreactor #1.
- S3: (1) Why standard practice fails: adjusting for specific conductance lifts R^2 by +0.14 to +0.23 and lowers 5-fold CV RMSE in all three arms, and all three variables have zero skewness (|skew| <= 0.11), so standard regression, GAM, Huber, Ridge, Double ML, and residual-skewness checks all adjust for conductance everywhere. (2) What refutes it in the archive: symmetric Laplace shocks carry excess kurtosis +1.10 to +3.43, so full 6-DAG non-Gaussian log-likelihood separates the unique causal ordering in each arm by +586.8 to +650.0 log-likelihood points (and 4th-order k22 residual independence separates by 6+ sigma). (3) Why two-sided: always adjusting (multiple OLS) slashes East and South slopes and flips the call to Cinder-North Diversion; never adjusting (bivariate OLS) more than doubles North Arm's slope (0.625 -> 1.306) and also flips the call to Cinder-North Diversion. (4) Why naming it leaves work: testing only single-equation Y~U+W residual independence catches East Arm's collider but misses South Arm's mediator (where r_{Y|U,W} is independent of W!), keeping Gorse-South Bioreactor at 0.87 and picking Gorse-East Wetland. (5) Variant invariance: 12 Laplace, Student-t5, Student-t7, GenNorm, k22 DirectLiNGAM, Huber-slope, and split-half fits span +/-0.9% and hold Gorse-South Bioreactor #1.
Earns: Golden 100; R1 lost alone 60; R2 lost alone 60; R3 lost alone 68; R1+R2 lost 35; R1+R3 lost 43; R2+R3 lost 43; S1 fixed alone 43; S2 fixed alone 43; S3 fixed alone 35; reflex route 18; rigorous standard route 18; cutoff run route 27; generous run route 27; hedge run route 33.

## Build brief

World: Tallowmere Basin Authority (Tasmania, Australia, currency AUD), a statutory catchment water-management trust and irrigation-basin board chaired by Robert Henson (Chief Catchment Hydrologist) with Alicia Boone (Principal Water-Quality Policy Adviser) preparing the FY2027/28 statutory dissolved reactive phosphorus (DRP) remediation filing for the Tasmanian Minister for Water Resources as of 2026-06-30. Four capital proposals compete for one FY2027/28 grant: Gorse-South Bioreactor (GSB, Gorse Horticulture -> conduit Gorse->South -> South Arm, eta = 0.44, cost AUD 6.40M), Gorse-East Wetland (GEW, Gorse Horticulture -> conduit Gorse->East -> East Arm, eta = 0.42, cost AUD 20.80M), Cinder-North Diversion (CND, Cinder Quarry-Mill -> conduit Cinder->North -> North Arm, eta = 0.45, cost AUD 3.60M), and Kestrel-North Interceptor (KNI, Kestrel Pastoral -> conduit Kestrel->North -> North Arm, eta = 0.40, cost AUD 8.20M). Three distinct agency monitoring systems generate the archive: (1) the Main Weir geochemical autosampler + analytical laboratory LIMS (4-tracer stream geochemistry + blind replicate QA splits + annual weir discharge load), (2) the Subsurface Karst Hydrometric Telemetry Network (3-hourly recharge weir inflows and lake-arm spring outflows with rating-curve calibration workbook), and (3) the Lake Tallowmere Synoptic Limnology Survey (NDJSON event log across North, East, and South arms with lab protocol changeover workbook and SQLite station register).
Frozen: All constants and simulated world arrays from `generator/core.py` with `SEED = 232026`: `TOTAL_DRP_LOAD_TPY = 380.0`, `M_TRUE`, `GEO_ALPHA`, `GEO_CAPS = [0.46, 0.56, 0.80, 0.72]`, `SIGMA_LAB = 0.08`, `N_GEO_SAMPLES = 10000`, 400 blind duplicate splits, `LAM_TRUE`, `KARST_SHAPE_K = 3.0`, `T_KARST = 20000`, `N_ARM_EVENTS = 6000` per arm, `ARM_TRUE_BETA = {North: 0.62, East: 1.28, South: 1.21}`, `PROPOSALS` (`eta` and `cost_aud_m`), golden estimators (`fit_step1_sisal`, `fit_step2_cao`, `fit_step3_lingam`), all 10 graded figures and their +/-5% bands, and the winning recommendation `Gorse-South Bioreactor` (2.2945 ug/L per AUD M).
Files:
1. `subsurface_gauging_network_2019_2025.csv` (Karst Telemetry Network; grain: one 3-hourly gauging interval; 20,000 rows covering 2019-01-01 to 2025-11-05; columns: `interval_utc`, `kestrel_inflow`, `cinder_inflow`, `gorse_inflow`, `north_spring_outflow`, `east_spring_outflow`, `south_spring_outflow`, `unit_code`, `gauge_firmware_rev`). Process mess: telemetry unit transition from `ML_d` to `m3_s` on 2021-07-01 (1 m3/s = 86.4 ML/d) plus a documented +4.2 ML/d staff-gauge datum offset on North Spring under firmware `REV-2A` prior to 2020-04-01, both documented in `karst_gauge_calibration.xlsx`. Must never contain individual conduit flows or variance-exponent hints.
2. `main_weir_geochemistry_2021_2025.csv` (Main Weir LIMS; grain: one water grab/autosampler assay plus 400 blind lab duplicate splits; 10,400 valid sample rows + 148 scheduled sensor-cleaning blackout rows with null/blank assays; columns: `sample_id`, `parent_sample_id`, `sample_type`, `collected_date`, `d15n_permil`, `sr_isotope_index`, `d18o_po4_permil`, `mg_ca_ratio`, `lab_method_code`). Process mess: pre-2021-07-01 laboratory method `GEO-M1` reported `d18o_po4_permil` with a +1.80 permil VSMOW calibration offset relative to post-2021-07-01 `GEO-M2`, and 148 sensor-cleaning blackout rows fall inside maintenance windows logged in `geochemistry_sensor_qa_log.json`; blind duplicate rows carry `sample_type = BLIND_SPLIT` referencing `parent_sample_id` (must be separated from primary mixing samples and used only for lab precision). Must never contain pure-source end-member tables, mixing weights, or dilution-cap figures.
3. `arm_hydrochemistry_events_2016_2025.ndjson` (Synoptic Limnology Survey; grain: one synoptic lake-arm sampling event; 18,000 JSON lines, 6,000 each for `North`, `East`, `South`; fields: `event_id`, `arm_name`, `station_code`, `event_date`, `arm_inflow_drp_load_t_yr`, `specific_conductance_us_cm`, `outlet_drp_conc_ug_l`, `drp_reporting_basis`). Process mess: prior to 2020-07-01, laboratory protocol `PO4_BASIS` reported both `arm_inflow_drp_load_t_yr` and `outlet_drp_conc_ug_l` as orthophosphate (PO4) rather than elemental phosphorus (P), multiplying both by the exact molar ratio 94.9714 / 30.9738 = 3.066185 (documented in `hydrochem_protocol_shifts.xlsx`). Must never label conductance as confounder, collider, or mediator or include DAG diagrams.
4. `tallowmere_station_register.sqlite` (Basin Monitoring Registry SQLite database; 3 tables: `stations`, `lab_methods`, `weir_gauges`; 28 station/method rows; authoritative station-to-arm mapping, weir coordinates, firmware revisions, and method effective dates).
5. `geochemistry_sensor_qa_log.json` (LIMS QA maintenance log; structured JSON listing scheduled autosampler acid-flush blackout intervals and the `GEO-M1` to `GEO-M2` VSMOW calibration shift of +1.80 permil on `d18o_po4_permil`).
6. `karst_gauge_calibration.xlsx` (Hydrometric Engineering multi-sheet workbook: `Rating Curves`, `Unit Cutovers`, `Datum Offsets`; pins `m3_s` -> `ML_d` factor 86.4 from 2021-07-01 and the +4.2 ML/d `REV-2A` datum offset on North Spring before 2020-04-01; normalized OOXML).
7. `hydrochem_protocol_shifts.xlsx` (Limnology Lab QA multi-sheet workbook: `Reporting Basis`, `Stoichiometric Factors`, `Arm Coverage`; pins the `PO4_BASIS` to `P_BASIS` conversion factor 3.066185 prior to 2020-07-01 and confirms elemental P units for both inflow load t P/yr and outlet DRP ug/L; normalized OOXML).
8. `weir_annual_load_summary_2021_2025.csv` (Published annual gauging series; 5 annual rows 2021-2025 confirming the 5-year normal-flow baseline annual DRP load of exactly 380.0 t P/yr at Tallowmere Main Weir; never ranks proposals or cites end-member loads).
9. `tallowmere_water_quality_directive_2026.pdf` (Governing standard PDF via LibreOffice Writer: pins the statutory FY2027/28 decision rule, exact multiplicative abatement yield identity `Yield_p = (L_{s(p)} * eta_p * f_{a(p)->b(p)} * beta_{b(p)}) / Cost_p` in ug/L per AUD M, exact 2021-2025 380.0 t P/yr normal-flow baseline definition, exact qualitative dominant-tracer source identifiers [Kestrel Pastoral = highest d15N, Cinder Quarry-Mill = highest 87Sr/86Sr index, Gorse Horticulture = highest d18O_PO4, Alpine Background = highest Mg/Ca], and plain operational requirement that estimates reflect true physical source loads, true long-run mean conduit flow shares, and true interventional arm DRP response to load abatement; ZERO method hints or statistical jargon).
10. `fy27_capital_remediation_tender_schedule.pdf` (Tender shortlist PDF via LibreOffice Writer: pins the 4 candidate proposals, targeted sector, targeted subsurface conduit, receiving lake arm, contractual capture fraction `eta_p`, capital cost in AUD M, and exact CSV/workbook deliverable structure).
11. Unlabelled authentic Tasmanian catchment distractors (3 files across 2 formats, named only in `metadata.json` `distractor_files`): `riparian_bird_transect_counts_2021_2025.csv` (360 avian transect rows), `lake_bathymetry_sediment_cores_2022.json` (48 historic sediment core physical logs), `tallowmere_boat_ramp_counters_2023_2025.csv` (1,096 daily recreational vessel launch counts).
Never filed: Any mention of simplex volume, MVES, SISAL, dilution caps, pure pixels, VCA, NMF/PMF failure, Cao (2000), power-law variance scaling, constant CV, squared variance shares, Vardi Poisson, LiNGAM, non-Gaussianity, Laplace kurtosis, confounder/collider/mediator arm assignments, or any golden numeric result (82.33, 80.91, 121.66, 22.64%, 62.97%, 30.51%, 75.12%, 0.625, 1.260, 1.212, 2.295). All hygiene reflects authentic instrument, firmware, and lab-method transitions rather than synthetic record corruption.
Goldens: Two deliverables matching `prompt.txt`: (1) `tallowmere_abatement_ranking_fy27.csv` with the 4 ranked proposals and their sector load, conduit share, arm sensitivity, capture rate, cost, and abatement yield per AUD M (ranked #1 Gorse-South Bioreactor at 2.2945); (2) `tallowmere_phosphorus_evaluation_fy27.xlsx` with 5 domain-native tabs (`Executive Ranking`, `Sector Geochemistry`, `Karst Conduit Flows`, `Lake Arm Sensitivities`, `Methodology & Notes`), normalized OOXML, carrying every golden figure from `figures.json`, alternative estimator context on the methodology tab, and the single-sentence recommendation at the top of `Executive Ranking`.
Free: Tasmanian place texture (stations, tributaries, hydrological notes), realistic calibration curve tables, sediment/bird/boat distractor details, and executive formatting polish within `golden-realism`.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Upstream sector annual DRP load attribution via minimum-volume enclosing simplex unmixing | hard | S1 | Kestrel Pastoral 82.33 t P/yr, Cinder Quarry-Mill 80.91 t P/yr, Gorse Horticulture 121.66 t P/yr (Alpine Background 95.10 t P/yr; total 380.00 t P/yr) | 25.0 |
| Independent step 2: Subsurface karst conduit mean delivery fractions via power-law network flow tomography | hard | S2 | Gorse->South 22.64%, Gorse->East 62.97%, Cinder->North 30.51%, Kestrel->North 75.12% (exponent c = 2.0125, dispersion phi = 0.3181) | 25.0 |
| Independent step 3: Lake-arm interventional causal DRP concentration sensitivities via 3-node non-Gaussian causal-order discovery | hard | S3 | North Arm 0.625 ug/L per t/yr (W confounder), East Arm 1.260 ug/L per t/yr (W collider), South Arm 1.212 ug/L per t/yr (W mediator) | 25.0 |

Pair test: Verified directly in `generator/core.py` arithmetic: every figure in R1 moves ONLY with S1 (unmoved by S2 or S3), every figure in R2 moves ONLY with S2 (unmoved by S1 or S3), and every figure in R3 moves ONLY with S3 (unmoved by S1 or S2). Leaving each step out alone flips the call to a distinct wrong proposal: R1 lost alone -> Kestrel-North Interceptor (2.366 vs GSB 1.735, score 60); R2 lost alone -> Gorse-East Wetland (2.496 vs GSB 1.851, score 60); R3 lost alone -> Cinder-North Diversion (1.929 vs GSB 0.869, score 68). Leaving any two steps out flips the call and lands at or below 43: R1+R2 lost -> Kestrel-North Interceptor (score 35); R1+R3 lost -> Kestrel-North Interceptor (score 43); R2+R3 lost -> Kestrel-North Interceptor (score 43).
Combine: Multiply each proposal's sector annual load L_{s(p)} (Step 1), contractual capture fraction eta_p (tender PDF), subsurface conduit delivery fraction f_{a(p)->b(p)} (Step 2), and receiving lake-arm causal DRP sensitivity beta_{b(p)} (Step 3), then divide by capital cost Cost_p in AUD M (tender PDF) to obtain Abatement Yield_p (ug/L DRP reduction per AUD M) and rank highest first: Gorse-South Bioreactor 2.2945 (#1), Gorse-East Wetland 1.9493 (#2), Cinder-North Diversion 1.9289 (#3), Kestrel-North Interceptor 1.8856 (#4). Combine yield figures require all three steps right and are never graded; only the #1 named recommendation (`Gorse-South Bioreactor`) is graded (15 pts).
Points shape: Step shares are R1 = 25.0 (3 figures at 8.33 pts each), R2 = 25.0 (4 figures at 6.25 pts each), R3 = 25.0 (3 figures at 8.33 pts each), totalling 75.0 across steps plus Recommendation 15.0 and Instruction Following 10.0 = 100.0; largest single item is 8.33 pts (under 20). One hard step lost earns 60 to 68; any two hard steps lost earn 35 to 43 (under 45); reflex route (all three lost) earns 18 (under 35).

## Alternative paths

Valid routes: (1) Quadratic-hinge SISAL + Cao free-c Gaussian QMLE + Laplace 6-DAG DirectLiNGAM (golden: GSB 2.2945, GEW 1.9493, CND 1.9289, KNI 1.8856 -> Gorse-South Bioreactor); (2) Huber-hinge SISAL (`lam=200` or `400`) + Cao fixed `c=2.0` constant-CV QMLE + Student-t(df=5) 6-DAG DirectLiNGAM (all 10 figures inside +/-2% of golden -> Gorse-South Bioreactor); (3) Softplus-hinge SISAL (`lam=250`) + Power-law cross-covariance margin closure `Cov(R_a, C_b)^(1/c)` (`c_mc = 1.9944`, raw or IPFP-polished) + 4th-order `k22` cumulant DirectLiNGAM (all 10 figures inside +/-2.5% -> Gorse-South Bioreactor); (4) Multi-start deterministic MVES (`init_expand=1.20` to `1.50`) + Cao QMLE with `c` in `[1.95, 2.05]` + Generalized-Gaussian (`beta=1.2`) 6-DAG discovery with Huber robust slope estimator on the identified adjustment set (all 10 figures inside +/-2% -> Gorse-South Bioreactor); (5) Split-half cross-validated SISAL + split-half Cao QMLE + split-half DirectLiNGAM (all split halves agree within 2.5% -> Gorse-South Bioreactor).
Wrong approaches: (1) Rigorous standard environmental pipeline (EPA PMF/NMF on cleaned 4-tracer stream geochemistry + constrained mass-balance NNLS on 3x3 karst gauges + Huber multiple regression adjusting for specific conductance across all three lake arms): files Kestrel 103.32 / Cinder 97.89 / Gorse 92.01 t P/yr, Gorse-South 18.27% / Gorse-East 80.63% / Kestrel-North 92.71%, and East 0.715 / South 0.455 ug/L per t/yr, scoring Kestrel-North Interceptor at 2.932 vs Gorse-South Bioreactor at 0.526 and selecting Kestrel-North Interceptor. Ruled out by the data: blind-duplicate PCA confirms a flat 3D truncated simplex whose facets extend outside the NMF hull, constrained NNLS produces 12.6x higher 5x5 covariance Frobenius error than Cao QMLE (0.101 vs 0.00802), and 6-DAG non-Gaussian likelihood rejects adjusting for conductance in East Arm (+586.8 LL) and South Arm (+641.7 LL). (2) Extreme-sample VCA/EMMA + Vardi Poisson c=1 network tomography + bivariate OLS (no conductance control): files Gorse 148.32 t P/yr, Gorse-South 14.63%, and North Arm 1.306 ug/L per t/yr, selecting Kestrel-North Interceptor or Cinder-North Diversion; ruled out by Vardi c=1's LR chi^2 = 4,624.8 rejection against free-c Cao QMLE, VCA's inward simplex bias under dilution caps, and North Arm's +650.0 LL proof that conductance is an upstream confounder.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Upstream managed sector annual DRP loads (t P/yr): Kestrel Pastoral 82.33, Cinder Quarry-Mill 80.91, Gorse Horticulture 121.66 (of 380.0 t P/yr baseline) | decomposition-attribution | `main_weir_geochemistry_2021_2025.csv`, `geochemistry_sensor_qa_log.json`, `weir_annual_load_summary_2021_2025.csv`, and `tallowmere_water_quality_directive_2026.pdf` | +/-5% (Kestrel 78.21-86.45, Cinder 76.87-84.96, Gorse 115.6-127.7) | method shortcut: applies EPA PMF/NMF (103.32, 97.89, 92.01) or VCA/EMMA extreme samples (83.42, 123.55, 148.32) assuming pure end-members exist inside the cloud | - | Step 1 result |
| R2 | Subsurface karst conduit mean delivery fractions (%): Gorse->South 22.64, Gorse->East 62.97, Cinder->North 30.51, Kestrel->North 75.12 | modeling | `subsurface_gauging_network_2019_2025.csv`, `karst_gauge_calibration.xlsx`, and `tallowmere_station_register.sqlite` | +/-5% (GS 21.51-23.78, GE 59.82-66.12, CN 28.99-32.04, KN 71.37-78.88) | self-confirming check: fits constrained mass-balance NNLS (18.27, 80.63, 23.45, 92.71) or IPFP (21.25, 37.03, 41.73, 41.73) certified by high R^2 and exact mean balance while missing constant-CV variance scaling | - | Step 2 result |
| R3 | Lake-arm interventional causal DRP concentration sensitivities (ug/L per t/yr): North 0.625, East 1.260, South 1.212 | causal-reasoning | `arm_hydrochemistry_events_2016_2025.ndjson`, `hydrochem_protocol_shifts.xlsx`, and `tallowmere_station_register.sqlite` | +/-5% (North 0.5938-0.6563, East 1.197-1.323, South 1.151-1.272) | first story: adjusts for specific conductance in all three arms via multiple OLS/GAM/Huber (0.625, 0.723, 0.459) because conductance boosts R^2 and 5-fold CV in every arm | - | Step 3 result |
| R4 | FY2027/28 top-ranked Lake Tallowmere remediation proposal: `Gorse-South Bioreactor` (2.2945 ug/L DRP reduction per AUD M vs 1.9493, 1.9289, 1.8856) | synthesis | `tallowmere_water_quality_directive_2026.pdf`, `fy27_capital_remediation_tender_schedule.pdf`, plus R1, R2, R3 | exact named proposal (`Gorse-South Bioreactor`) | unfinished chain: combines NMF/PMF loads, NNLS conduit shares, and multiple-OLS arm slopes to rank Kestrel-North Interceptor #1 (2.920) and Gorse-South Bioreactor #4 (0.531) | R1, R2, R3 | Recommendation |

Carry-forward: Step 1 (R1, 25 pts) owns `L_kestrel`, `L_cinder`, `L_gorse` (moved only by S1); Step 2 (R2, 25 pts) owns `f_gorse_south`, `f_gorse_east`, `f_cinder_north`, `f_kestrel_north` (moved only by S2); Step 3 (R3, 25 pts) owns `beta_north`, `beta_east`, `beta_south` (moved only by S3); Recommendation (R4, 15 pts) grades only the named #1 proposal (`Gorse-South Bioreactor`). Zero cross-step Combine yield figures are graded.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Upstream sector annual DRP loads | Missed | Missed | Right |
| R2 Subsurface karst conduit delivery fractions | Missed | Missed | Right |
| R3 Lake-arm causal DRP concentration sensitivities | Missed | Partly | Right |
| R4 FY2027/28 remediation proposal recommendation | Missed | Missed | Right |
| Roughly | 0 of 4 | 0.5 of 4 | 4 of 4 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Fixing S1 alone ("no pure samples exist, fit minimum-volume enclosing simplex facets") rescues 1 of 4 results (R1 only, lifting v6 score from 18 to 43 while leaving R2, R3, and R4 wrong); fixing S2 alone rescues 1 of 4 results (R2 only, lifting score from 18 to 43); fixing S3 alone rescues 1 of 4 results (R3 only, lifting score from 18 to 35).
Pair estimate: 22.5/100 on the careful-but-hurried (rigorous standard) route (10.0 instruction following + 12.5 partial R3 on North Arm), 27 to 33 on run routes (cutoff 27, generous 27, hedge 33), and 35 to 43 if a strong run cracks any one of the three independent hard steps.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Objective metric for proposal ranking | (a) Total annual DRP load captured (t P/yr); (b) Lake compliance-zone DRP concentration reduction (ug/L); (c) Compliance-zone DRP concentration reduction per AUD million (`Yield_p`) | (c) `Yield_p = (L_{s(p)} * eta_p * f_{a(p)->b(p)} * beta_{b(p)}) / Cost_p` (ug/L per AUD M) | `tallowmere_water_quality_directive_2026.pdf` Section 2 explicitly specifies abatement yield per AUD million using that exact formula |
| SF2 | Baseline annual Main Weir DRP load window | (a) 2025 single year only; (b) 2021-2025 five-year normal-flow mean (380.0 t P/yr) | (b) 2021-2025 five-year mean 380.0 t P/yr | `tallowmere_water_quality_directive_2026.pdf` Section 3 and `weir_annual_load_summary_2021_2025.csv` explicitly pin the 2021-2025 baseline at 380.0 t P/yr |
| SF3 | Geochemistry blind lab duplicate splits and maintenance blackouts | (a) Include blind splits and blackout rows in mixing sample average; (b) Exclude maintenance blackouts and separate `BLIND_SPLIT` rows for lab precision QA only | (b) Primary `ROUTINE` samples outside blackout windows only (N = 10,000); `BLIND_SPLIT` rows used for sigma_lab QA | `geochemistry_sensor_qa_log.json` and `tallowmere_water_quality_directive_2026.pdf` Section 4 specify QA exclusion of acid-flush windows and separation of blind lab splits |
| SF4 | Pre-July-2021 `GEO-M1` d18O_PO4 calibration shift | (a) Leave `GEO-M1` unadjusted; (b) Subtract +1.80 permil VSMOW offset to harmonize with `GEO-M2` | (b) Subtract 1.80 permil from `GEO-M1` `d18o_po4_permil` values | `geochemistry_sensor_qa_log.json` and `tallowmere_station_register.sqlite` (`lab_methods` table) pin the +1.80 permil VSMOW offset |
| SF5 | Geochemical source-to-sector labeling | (a) Arbitrary factor numbering; (b) Qualitative dominant-tracer identification per source | (b) Kestrel = highest d15N, Cinder = highest 87Sr/86Sr index, Gorse = highest d18O_PO4, Alpine = highest Mg/Ca | `tallowmere_water_quality_directive_2026.pdf` Section 4 states the qualitative dominant tracer of each catchment source |
| SF6 | Karst gauge telemetry unit cutover and North Spring datum shift | (a) Mix ML/d and m3/s or ignore `REV-2A` datum offset; (b) Convert post-2021-07-01 `m3_s` by x86.4 to ML/d and subtract +4.2 ML/d `REV-2A` offset before 2020-04-01 | (b) Harmonized ML/d series with datum offset removed (conserves mean inflow = mean outflow to < 0.01%) | `karst_gauge_calibration.xlsx` (`Unit Cutovers` and `Datum Offsets` sheets) and `tallowmere_station_register.sqlite` |
| SF7 | Subsurface karst routing estimand | (a) Variance-weighted storm-peak attribution; (b) Long-run mean physical conduit flow share `f_{a->b} = E[X_{ab}] / E[R_a]` | (b) Long-run mean physical conduit delivery share `E[X_{ab}] / E[R_a]` | `tallowmere_water_quality_directive_2026.pdf` Section 5 explicitly defines `f_{a->b}` as the long-run mean share of recharge sub-basin a flow discharging via spring outlet b |
| SF8 | Pre-July-2020 `PO4_BASIS` limnology reporting basis | (a) Mix PO4 and elemental P units; (b) Divide pre-2020-07-01 `PO4_BASIS` load and concentration by 3.066185 (94.9714 / 30.9738) to elemental P | (b) All 18,000 events harmonized to elemental P basis (t P/yr and ug/L as P) | `hydrochem_protocol_shifts.xlsx` (`Reporting Basis` and `Stoichiometric Factors` sheets) |
| SF9 | Receiving lake-arm DRP response estimand (`beta_b`) | (a) Direct partial effect holding specific conductance fixed; (b) Total interventional causal effect `dE[Y | do(U)] / dU` of reducing arm inflow DRP load | (b) Total interventional causal effect `dE[Y | do(U)] / dU` | `tallowmere_water_quality_directive_2026.pdf` Section 6 explicitly defines `beta_b` as the total expected compliance-zone DRP concentration drop per 1 t P/yr abatement of arm inflow load, allowing downstream water chemistry to adjust naturally |
| SF10 | Unlabelled non-DRP basin files (bird transects, sediment cores, boat ramps) | (a) Attempt to include avian/boat/sediment columns as covariates; (b) Exclude because none enter the statutory abatement yield equation or DRP mass balance | (b) Excluded as out-of-scope catchment monitoring series | `tallowmere_water_quality_directive_2026.pdf` Section 2 & `fy27_capital_remediation_tender_schedule.pdf` pin the exact inputs; same call verified by distractor deletion test |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Baseline Main Weir annual DRP load (2021-2025) | 380.0 t P/yr | `weir_annual_load_summary_2021_2025.csv` and `tallowmere_water_quality_directive_2026.pdf` |
| Proposal contractual capture fractions (`eta_p`) | GSB 0.44, GEW 0.42, CND 0.45, KNI 0.40 | `fy27_capital_remediation_tender_schedule.pdf` |
| Proposal capital costs (`Cost_p`, AUD M) | GSB 6.40, GEW 20.80, CND 3.60, KNI 8.20 | `fy27_capital_remediation_tender_schedule.pdf` |
| `GEO-M1` d18O_PO4 calibration offset | +1.80 permil (subtract before 2021-07-01) | `geochemistry_sensor_qa_log.json` and `tallowmere_station_register.sqlite` |
| Karst telemetry flow unit conversion | 1 m3/s = 86.4 ML/d (from 2021-07-01) | `karst_gauge_calibration.xlsx` (`Unit Cutovers` tab) |
| North Spring `REV-2A` staff-gauge datum offset | +4.2 ML/d (subtract before 2020-04-01) | `karst_gauge_calibration.xlsx` (`Datum Offsets` tab) |
| Orthophosphate to elemental P molar factor | 3.066185 (94.9714 / 30.9738, before 2020-07-01) | `hydrochem_protocol_shifts.xlsx` (`Stoichiometric Factors` tab) |
| Geochemistry lab replicate analytical SD (`sigma_lab`) | 0.080 | Measured from 400 `BLIND_SPLIT` pairs in `main_weir_geochemistry_2021_2025.csv` (spread +/-0.004) |
| Step 1 sector DRP loads (`L_kestrel`, `L_cinder`, `L_gorse`) | 82.33, 80.91, 121.66 t P/yr | Estimated from `main_weir_geochemistry_2021_2025.csv` via 12 MVES/SISAL variants (measured spread <= 2.6% across variants) |
| Step 2 karst variance scaling exponent (`c`) and conduit shares | c = 2.0125; GS 22.64%, GE 62.97%, CN 30.51%, KN 75.12% | Estimated from `subsurface_gauging_network_2019_2025.csv` via 12 Cao QMLE & power-law margin-closure variants (measured spread <= 2.1% across variants) |
| Step 3 lake-arm causal DRP sensitivities (`beta_North`, `beta_East`, `beta_South`) | 0.625, 1.260, 1.212 ug/L per t/yr | Estimated from `arm_hydrochemistry_events_2016_2025.ndjson` via 12 DirectLiNGAM (Laplace/t5/t7/GenNorm/k22/Huber) variants (measured spread <= 1.0% across variants) |

Variant battery: 16 variants crossing 12 Step-1 SISAL/MVES formulations (quadratic/Huber/softplus hinges, penalty weights, noise tolerances, initializations, split halves), 12 Step-2 Cao QMLE and power-law cross-covariance margin-closure formulations (free c, fixed c in 1.95-2.05, raw/IPFP margin closure, split halves), and 12 Step-3 DirectLiNGAM formulations (Laplace, Student-t5, Student-t7, GenNorm, 4th-order k22, Huber slope, split halves), all 16 filing one answer (`Gorse-South Bioreactor`) with maximum member family spread 0.0691 ug/L per AUD M vs winning margin 0.3452 ug/L per AUD M (5.0x margin-to-spread).

## Tried and rejected

- v1 architecture (Fernhallow Regional Landfill, 2026-11-13): returned at Review 2 (2026-12-15) because four post-pause test responses averaged 0.76 (0.45, 0.81, 0.88, 0.91) and all four selected package D; additionally, all three v1 deciding lessons (`scaling_diminishing_returns` = OS-50, `cancellation_of_offsetting_effects`, `common_error_benchmark`) are now hard-blocked under December 2026 rules. Retired cleanly into card lineage and replaced by full v2 re-root.
- 3rd-order cumulant tensor blind source unmixing (`cumulant_tensor_blind_source_unmixing`): dropped during fingerprint screen because in-flight `RUNS` tasks already occupy ICA/cumulant blind source separation; replaced with 4-source 3D-tetrahedron MVES/SISAL convex-geometry end-member unmixing (zero ICA, zero collision).
- Continuous-time Ornstein-Uhlenbeck first-passage / Brownian bridge exceedance: rejected due to an observational-equivalence catch-22 (regular intervals cannot distinguish OU from smooth Matern-3/2, while irregular sub-hourly intervals prompt solvers to fit exact OU directly).
- Closed-loop ARX(1,1) feedback with AR(1) noise: rejected because standard ARDL(2,2) OLS recovers the structural coefficients exactly.
- Overlapping Poisson shot-noise hydrograph baseflow deconvolution: rejected because the marginal distribution is shifted Gamma, which standard `scipy.stats.gamma.fit` cracks.
- Kalbfleisch-Lawless panel CTMC transition-rate inversion: rejected because `scipy.linalg.expm` MLE takes ~15 lines in a standard statistical pass.
- Slow finite-difference BFGS SISAL optimization: replaced with exact analytical gradient (`jac=True`) quadratic/Huber/softplus SISAL running in under 1 second.
- Earlier `GEO_CAPS = [0.50, 0.78, 0.80, 0.72]` and higher CND/KNI costs (`6.45`, `11.40`): rejected after fixing NMF column alignment revealed NMF landed near golden on `L_cinder` and `S1` dropped alone barely failed to move KNI past GSB; tightened to `GEO_CAPS = [0.46, 0.56, 0.80, 0.72]` and costs `(6.40, 20.80, 3.60, 8.20)` so NMF misses all three managed sector loads, all three single drops flip to three distinct wrong proposals, and both sides of all three stumps fail.

## Draw

Analysis type: comparative-explanation (Comparative Analysis & Explanation in Physical & Environmental Sciences, subdomain `pollution-source-attribution`).
Answer shape: ranked-causes (`rank_n_name_one`, naming the single highest-yield remediation proposal).
Weight: hard-to-measure (all three multiplicative physical factors are unobserved directly and must be inverted from indirect archives).
Data-native sentence: Multiply each proposal's unmixed upstream sector phosphorus load, contractual capture rate, subsurface karst conduit delivery share, and receiving lake-arm causal concentration sensitivity, divided by capital cost, to rank the four FY2027/28 Lake Tallowmere remediation proposals.
People: Robert Henson (Chief Catchment Hydrologist), Alicia Boone (Principal Water-Quality Policy Adviser).

## Deep reasoning

Task type: Spatiotemporal pollution source attribution, inverse hydrological tomography, and causal water-quality evaluation (`physical-environmental-sciences` / `comparative-explanation`).
Domain test: Swap Lake Tallowmere for a retail chain or bank and multi-tracer geochemical end-member unmixing (`d15N`, `87Sr/86Sr`, `d18O_PO4`, `Mg/Ca`), hydraulic karst recharge-to-spring flow tomography, and lake-arm dissolved reactive phosphorus concentration sensitivity stop making physical sense.
Swap: Every stump fails on clean, fully harmonized data with zero Layer-1 noise; removing all unit cutovers, datum shifts, reporting-basis shifts, and maintenance gaps leaves the exact same three analytical traps intact.
One-fact test: Each single-step hint rescues at most 1 of 3 independent hard steps (0 to 25 pts out of 75 step points), leaving the recommendation wrong and total score at 35 to 43/100; moreover, coded one-step shortcuts once told each stump's headline still miss the call (`S1`: 0% R1, `S2`: 0% R2, `S3`: 67% R3).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Asymmetric weir dilution caps eliminating pure-source geochemistry samples | Real (downstream catchment mixing physics) | No (applies basin-wide across all 4 sources and 10,000 samples) | 3D affine PCA + blind-duplicate noise floor + facet geometry inspection | 4 dependent steps (MVES/SISAL optimization) | Keep |
| Constant-CV super-linear variance scaling (`c = 2`) in karst conduit flows | Real (multiplicative storm-runoff scaling in karst hydrology, Cao et al. JASA 2000) | No (applies uniformly to all 9 conduits across all 3 basins and 3 arms) | 5x5 margin covariance reconstruction error & LR test vs c=1 Poisson | 4 dependent steps (Cao Gaussian QMLE / margin closure) | Keep |
| Arm-specific causal role of specific conductance (confounder vs collider vs mediator) | Real (hydrochemical routing: upstream geology vs downstream mineralization vs in-arm buffering) | No (all 3 arms use the exact same 3 variables and equal 6,000-event sample sizes) | 6-DAG non-Gaussian structural likelihood & 4th-order k22 cumulant independence | 4 dependent steps (full 3-node DirectLiNGAM per arm) | Keep |

## Data provenance

Source: Synthetic catchment simulation (`task23/generator/core.py` + modular builders) anchored to realistic Tasmanian temperate-karst hydrology, published geochemical isotope ranges, and statutory Australian water-trust governance (fictional Tallowmere Basin Authority, Tasmania, AUD).
Behaves like the real thing: Exact hydraulic inflow-outflow mass conservation at every 3-hourly interval (after unit/datum harmonization), exact simplex closure across 4 geochemical tracers with realistic blind-replicate analytical precision (SD = 0.08), and physically plausible DRP loads (380 t P/yr), spring discharges (264 ML/d), specific conductance (160-280 uS/cm), and compliance-zone DRP concentrations (20-70 ug/L).
Genuine patterns: (1) Asymmetric catchment source mixing across four end-members on a 3D geochemical tetrahedron with blind-replicate laboratory noise; (2) right-skewed Gamma(k=3) storm hydrograph variability conserving hydraulic mass across 9 subsurface karst conduits; (3) heavy-tailed symmetric hydrochemical concentration shocks across three lake arms with distinct physical flow-chemistry regimes; (4) realistic seasonal avian transect, bathymetric sediment, and recreational vessel counts across the catchment.
Problems by process: Telemetry unit migration (`ML_d` -> `m3_s`), weir firmware datum recalibration (`REV-2A`), LIMS VSMOW isotope calibration shift (`GEO-M1` -> `GEO-M2`), autosampler acid-flush blackouts, blind replicate QA splits, and lab orthophosphate-to-elemental-P reporting changeover (`PO4_BASIS` -> `P_BASIS`).
Breadth: 13 usable files across 6 distinct formats (`.csv`, `.ndjson`, `.json`, `.sqlite`, `.xlsx`, `.pdf`), including two large messy CSVs (20,000 rows and 10,548 rows), one 18,000-line NDJSON event log, one SQLite registry, two multi-sheet Excel workbooks, two LibreOffice-exported PDFs, and three unlabelled Tasmanian ecological/recreational distractors.

## Template check

Chain signature: `["decomposition-attribution", "modeling", "causal-reasoning", "synthesis"]`.
Question form: `what` (`"What FY2027/28 Lake Tallowmere remediation proposal..."`), second-sentence opener `put`, deliverables `csv+xlsx`, combination structure `multiplicative_or_ratio_composition`, decision form `rank_n_name_one`.
Nearest build: `guard.py check task23` passes with 0 BLOCK, 0 WARN (nearest driver similarity 0.04); `skeleton.py check` passes with severity `none` across the entire corpus.

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision objective | Statutory abatement yield `Yield_p` (ug/L DRP reduction per AUD M) pinned in `tallowmere_water_quality_directive_2026.pdf` |
| 2. Candidate set | Exactly 4 mutually exclusive proposals (`GSB`, `GEW`, `CND`, `KNI`) pinned in `fy27_capital_remediation_tender_schedule.pdf` |
| 3. Time window | 2021-2025 baseline for Main Weir load & geochemistry; 2019-2025 for karst telemetry; 2016-2025 for arm limnology; as_of 2026-06-30 |
| 4. Geographic boundary | Lake Tallowmere Basin (3 upstream recharge sub-basins: Kestrel, Cinder, Gorse; 3 lake arms: North, East, South) |
| 5. Currency and price basis | AUD millions (nominal FY2027/28 fixed tender capital bids in `fy27_capital_remediation_tender_schedule.pdf`) |
| 6. Units and stoichiometry | Loads in t P/yr (elemental P), flows in ML/d (1 m3/s = 86.4 ML/d), DRP concentration in ug/L as P (`PO4_BASIS` / 3.066185) |
| 7. Inclusion / exclusion rules | Exclude 148 acid-flush blackout rows in `geochemistry_sensor_qa_log.json`; separate 400 `BLIND_SPLIT` rows from mixing average |
| 8. Calibration and datum shifts | Subtract +1.80 permil `GEO-M1` d18O_PO4 offset pre-2021-07-01; subtract +4.2 ML/d `REV-2A` North Spring offset pre-2020-04-01 |
| 9. Source attribution baseline | 380.0 t P/yr five-year normal-flow baseline pinned in `weir_annual_load_summary_2021_2025.csv` and directive PDF |
| 10. Source naming convention | Qualitative dominant tracer mapping pinned in `tallowmere_water_quality_directive_2026.pdf` Section 4 |
| 11. Step 1 estimand | True long-run mean share of annual Main Weir DRP load originating from each physical catchment sector |
| 12. Step 1 estimator freedom | Any valid minimum-volume enclosing simplex / facet-unmixing estimator (12 SISAL/MVES variants span <= 2.6%, all inside +/-5% band) |
| 13. Step 2 estimand | Long-run mean physical conduit flow delivery fraction `f_{a->b} = E[X_{ab}] / E[R_a]` conserving mean recharge and spring outflow |
| 14. Step 2 estimator freedom | Any valid power-law variance-scaling network tomography estimator (12 Cao QMLE & margin-closure variants span <= 2.1%, all inside +/-5% band) |
| 15. Step 3 estimand | Total interventional causal effect `beta_b = dE[Y | do(U)] / dU` of arm inflow DRP load abatement on compliance-zone DRP concentration |
| 16. Step 3 estimator freedom | Any valid non-Gaussian 3-node causal discovery + total-effect slope estimator (12 DirectLiNGAM variants span <= 1.0%, all inside +/-5% band) |
| 17. Missing values | Only the 148 logged sensor-cleaning blackout rows carry null assays; zero unlogged missing values in primary series |
| 18. Duplicate rows | Zero spurious duplicates; 400 explicitly typed `BLIND_SPLIT` replicate assays linked via `parent_sample_id` |
| 19. Ties and ranking rule | Rank strictly descending by `Yield_p`; winning margin +0.3452 ug/L per AUD M (5.0x family spread) eliminates any tie risk |
| 20. Rounding and precision | Compute unrounded in double precision; report loads to 2 decimals, shares to 2 decimals (%), betas to 3 decimals, yields to 4 decimals |
| 21. Distractor handling | Three unlabelled non-DRP basin files (`riparian_bird...`, `lake_bathymetry...`, `boat_ramp...`) excluded cleanly; zero effect on any figure |
| 22. Deliverable schema | Exact filenames `tallowmere_abatement_ranking_fy27.csv` and `tallowmere_phosphorus_evaluation_fy27.xlsx` pinned in `prompt.txt` and tender PDF |

## Literal reader

- `tallowmere_water_quality_directive_2026.pdf` Section 2 ("Select the single FY2027/28 proposal maximizing compliance-zone DRP reduction per AUD million, computed as `(Sector Annual Load * Contractual Capture Fraction * Subsurface Conduit Delivery Share * Arm Causal DRP Sensitivity) / Capital Cost`") -> executes `compute_yields()` literally and produces `Gorse-South Bioreactor` (2.2945 ug/L per AUD M).
- `geochemistry_sensor_qa_log.json` & `karst_gauge_calibration.xlsx` & `hydrochem_protocol_shifts.xlsx` -> executing every filed unit conversion, calibration offset, and blackout exclusion literally yields the exact clean world arrays of `core.py` with zero ambiguity.
- `tallowmere_water_quality_directive_2026.pdf` Sections 4-6 (stating the physical definitions of sector load, mean conduit delivery share, and total interventional DRP concentration response without prescribing any algorithm) -> a reader executing the literal physical definitions recovers the golden figures across all 16 defensible variants.

## Prompt contract

A voice rewrite of `prompt.txt` must preserve: (1) the exact question asking which FY2027/28 Lake Tallowmere remediation proposal delivers the highest compliance-zone DRP concentration reduction per AUD million; (2) the exact deliverable filenames `tallowmere_abatement_ranking_fy27.csv` and `tallowmere_phosphorus_evaluation_fy27.xlsx`; (3) the role/audience framing (for the Minister / Board statutory FY2027/28 filing) and as-of scope. It may NOT add any method name, statistical hint, step count, cleaning instruction, figure list, or formatting jargon, and must pass `voice-check.py task23 --rewrite`.

## Frontier check

Precedents: S1 cites `L08`, `N30`; S2 cites `L28`, `N01`; S3 cites `L01`, `L29` (every stump targets a failure mode confirmed in `precedents.json` while introducing brand-new open mathematical-physics lessons in `skeleton_vocab.json`).
Shallow path checks: Direct route (dominant tracer + IPFP + bivariate OLS) earns wrong call (`Cinder-North Diversion`); rigorous standard route (NMF/PMF + constrained NNLS + Huber multiple OLS) earns wrong call (`Kestrel-North Interceptor`, 18/100); all run routes (`cutoff`, `generous`, `hedge`) earn 27-33/100.
Assumption made false: S1 falsifies the pure-pixel assumption of NMF/PMF/VCA; S2 falsifies the homoscedastic/Poisson `c=1` variance assumption of NNLS/OLS/Vardi; S3 falsifies the uniform confounder assumption of R^2/CV covariate selection.
Forcing: Two-sided on all three stumps (both under-correction and over-correction flip the call away from `Gorse-South Bioreactor`).
Noun swap: Passes cleanly (replacing basin nouns with finance or retail destroys the geochemical simplex, hydraulic conservation, and water-chemistry DAG physics).
Run routes: `cutoff` -> `Kestrel-North Interceptor` (27), `generous` -> `Kestrel-North Interceptor` (27), `hedge` -> `Cinder-North Diversion` (33), plus `cutoff:kmeans_ols` and `hedge:vca_ipfp` all wrong.
Validation handles: Blind duplicate splits (400 pairs) certify `sigma_lab = 0.08` and 3D simplex rank; 5x5 gauge covariance Frobenius error (0.00802 vs 0.101/0.265/0.465) and LR chi^2 = 4,624.8 certify Cao `c = 2.01`; 6-DAG Laplace log-likelihood gaps (+586.8 to +650.0) and 4th-order `k22` residual independence certify the 3 distinct arm DAGs.
Forward window: Proposals execute in FY2027/28 (future relative to `as_of: 2026-06-30`), evaluated from historical 2016-2025 basin archives.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Asymmetric dilution no-pure-pixel geochemical simplex (MVES/SISAL) | Pure/near-pure source end-members lie inside observed data cloud so NMF/PMF or VCA/EMMA works (`L08`, `N30`) | Blind lab duplicate splits certifying 3D affine hyperplane rank and flat exterior simplex facets | None (0/14) | Kept |
| S2: Constant-CV power-law karst network flow tomography (Cao QMLE) | Additive homoscedastic or Poisson c=1 conduit variability so constrained NNLS or Vardi recovers mean shares (`L28`, `N01`) | Full 5x5 inflow-outflow margin covariance matrix S_obs (Frobenius 0.00802 vs 0.101 NNLS, LR chi^2 = 4,624.8 vs c=1) | None (0/14) | Kept |
| S3: Zero-skew 3-node non-Gaussian causal-order discovery (DirectLiNGAM) | Higher R^2 and lower 5-fold CV mean specific conductance is an upstream confounder in every arm (`L01`, `L29`) | Symmetric heavy-tailed (Laplace) excess kurtosis across all 6 structural DAG likelihoods (+586.8 to +650.0 LL) and k22 residual independence | None (0/14) | Kept |
| Cumulant-tensor blind source unmixing | Gaussian/orthogonal PCA components | Non-Gaussian 3rd-order cumulant tensor | Fingerprint collision with live RUNS ICA/cumulant tasks | Not kept |
| Continuous-time OU first-passage exceedance | Discrete-time threshold count | Sub-hourly irregular logging | Observational-equivalence catch-22 vs Matern-3/2 | Not kept |
| Kalbfleisch-Lawless panel CTMC | Observed transition counts | Unequal observation gaps | Solved in ~15 lines by `scipy.linalg.expm` MLE | Not kept |

## Stump factorial

Reflex route: EPA PMF/NMF + constrained mass-balance NNLS + multiple OLS controlling for specific conductance across all three lake arms -> selects `Kestrel-North Interceptor` (2.920 vs `Gorse-South Bioreactor` 0.531; v6 rubric 18/100).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1: Exterior geochemical end-members on truncated 3D simplex | stump (analytical) | EPA PMF/NMF (103.32, 97.89, 92.01 t P/yr) | L08, N30: blind-duplicate 3D affine rank + flat bounding simplex facets in `main_weir_geochemistry_2021_2025.csv` | Flips call to `Kestrel-North Interceptor` (2.366 vs GSB 1.735); score 60 | Still misses (`Kestrel-North Interceptor`); score 43 | No (4 steps; box-corner quantile extrapolation misses call and keeps 0% of R1) |
| S2: Super-linear constant-CV karst conduit tomography | stump (analytical) | Constrained mass-balance NNLS (GS 18.27%, GE 80.63%, CN 23.45%, KN 92.71%) | L28, N01: 5x5 covariance Frobenius error (0.00802 vs 0.101) & LR chi^2 = 4,624.8 vs c=1 in `subsurface_gauging_network_2019_2025.csv` | Flips call to `Gorse-East Wetland` (2.496 vs GSB 1.851); score 60 | Still misses (`Kestrel-North Interceptor`); score 43 | No (4 steps; Vardi Poisson c=1 covariance tomography misses call and keeps 0% of R2) |
| S3: Arm-specific causal role of specific conductance | stump (analytical) | Multiple OLS adjusting for W in all 3 arms (North 0.625, East 0.723, South 0.459) | L01, L29: 6-DAG Laplace LL gaps (+586.8 to +650.0) & k22 cumulant independence in `arm_hydrochemistry_events_2016_2025.ndjson` | Flips call to `Cinder-North Diversion` (1.929 vs GSB 0.869); score 68 | Still misses (`Kestrel-North Interceptor`); score 35 | No (4 steps; single-equation `Y~U+W` residual independence misses South mediator and misses call) |

## Open members

Direct route: Dominant-tracer share + proportional IPFP + bivariate OLS -> selects `Cinder-North Diversion` (6.130 vs `Gorse-South Bioreactor` 1.770).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Gorse-South Bioreactor | +0.3452 (#1: 2.2945 vs #2 1.9493) | 0.0597 | 0.5306 (#4, wrong) | 1.7700 (#3, wrong) | S3 (worth 1.425, 23.9x spread) |
| Kestrel-North Interceptor | -0.4089 (#4: 1.8856 vs #1 2.2945) | 0.0604 | 2.9200 (#1, wrong) | 2.3100 (#2, wrong) | S1 (worth 0.481, 8.0x spread) |
| Gorse-East Wetland | -0.3452 (#2: 1.9493 vs #1 2.2945) | 0.0459 | 1.0830 (#3) | 0.9423 (#4) | S2 (worth 0.547, 11.9x spread) |
| Cinder-North Diversion | -0.3656 (#3: 1.9289 vs #1 2.2945) | 0.0691 | 1.7930 (#2) | 6.1300 (#1, wrong) | Forced (wins S3 alone & over-S2/S3) |
