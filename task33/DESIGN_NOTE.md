# task33: FY2027/28 AURC Automated Radiometry Watchdog Alert Threshold Optimization

## Draw

- **Task:** `task33` (Architecture 8, full non-templated rebuild after 2026-12-13 client audit Rebuild return on Architecture 7 `c6f70dbb`: replaced the retired additive-channels-vs-threshold per-site skeleton and retired MMPP lesson with a single-network policy-dial optimization `policy_dial_or_rule_optimization` / `monitoring_rule_with_alerts` carrying forward the two reviewer-praised open mechanisms plus a virgin third hard step on `response_at_crossing_point`)
- **Domain:** `physical-environmental-sciences` (`Physical & Environmental Sciences`)
- **Subdomain / Task type:** `sensor-calibration-measurement` (`Sensor calibration & measurement uncertainty`)
- **Analysis type:** `data-quality-monitoring` (`Data Quality, Monitoring & Alerting: a monitoring rule tuned on history, with the alert load it will produce`)
- **Answer shape:** `monitoring-rule` (`A monitoring rule with its expected alert count`)
- **Weight:** `metric-or-rule-design` (`Metric or rule design: choosing a monitoring threshold balancing alert load against missed degradation`)
- **Prompt shape:** `04` (`setting-one-dial`)
- **Decision form / Combination structure / Answer pattern:** `monitoring_rule_with_alerts` / `policy_dial_or_rule_optimization` / `figure_crosses_bar`
- **Decision type / Unit:** `dial_setting` / `named_option`
- **Gap / Pattern / Generators / Gate G:** `objective` (secondary `rule`) / `none` / `G3`, `G16`, `G12` / `decomposition_attribution`
- **Stump strategy / Calibration form / Context artifact:** `decomposition_attribution` / `none` / `monitoring_export`
- **Forum / Forcing event / Org family / Role family:** `operations_desk` / `season_or_peak` / `university_or_school` / `field_unit_lead`
- **World:** Andean University Radiometry Consortium (`AURC`), Chile (`CLP`, inter-university solar radiometry consortium operating six northern Chilean high-altitude observatories across Antofagasta, Atacama, and Coquimbo: `Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`; zero hyphenated regional codes).
- **People:** `Lucas Soto`, `Vicente Vidal`, `María Bustamante`, `Jorge Poblete`, `Tatiana López` (drawn via `guard.py names --geo Chile --seed 3308`).
- **Data-native sentence:** Every deciding parameter is estimated directly from six northern Chilean radiometry stations' physical telemetry (SQLite barometry-coupled pyrheliometer enclosure records, continuous hourly spectral irradiance residuals paired with NDJSON alert streams, and broadband pyranometer watchdog residuals paired with DC-bus telemetry and JSON hardware acceptance certificates).
- **Deliverables:** `aurc_watchdog_calibration_workbook.xlsx`, `aurc_watchdog_policy_brief.pptx` (`pptx+xlsx`, fresh against all recent builds and all prior `task33` lineage shells).

## Stump core

Exact output from `python3 task33/generator/core.py` (seed `3308`):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| T06 | top-k | -2566 | 42.9 | -3434 | -4844 | -3576 | forced |
| T07 | top-k | -2306 | 16.2 | -3165 | -4496 | -3321 | forced |
| T08 | top-k | -2127 | 33.4 | -2903 | -4101 | -3056 | forced |
| T09 | top-k | -2024 | 46.5 | -2653 | -3681 | -2793 | forced |
| T10 | top-k | -1965 | 50.7 | -2416 | -3231 | -2537 | S3 |
| T11 | top-k | -2026 | 37.5 | -2216 | -2806 | -2315 | forced |
| T12 | top-k | -2142 | 17.4 | -2031 | -2399 | -2103 | forced |
| T13 | top-k | -2267 | 21.8 | -1890 | -2078 | -1941 | forced |
| T14 | top-k | -2341 | 29.3 | -1768 | -1793 | -1802 | forced |
| T15 | top-k | -2364 | 34.9 | -1636 | -1568 | -1659 | forced |
| T16 | top-k | -2356 | 36.4 | -1533 | -1398 | -1549 | S1, S2 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_ElquiRidge_EnclosureDrift | R1 | 535.94 h | 515.00 to 552.01 h | moves | - | - | lost |
| F2_CopiapoMesa_EnclosureDrift | R1 | 70.15 h | 68.05 to 72.25 h | moves | - | - | lost |
| F3_HuascoBench_SpectralFaults | R2 | 305.76 h | 296.59 to 314.93 h | - | moves | - | lost |
| F4_TaltalBluff_SpectralFaults | R2 | 80.32 h | 77.91 to 94.48 h | - | moves | - | lost |
| F5_AtacamaCrest_FalseAlarms_08Wm2 | R3 | 88.93 | 82.80 to 105.50 | - | - | moves | lost |
| F6_HuascoBench_FalseAlarms_08Wm2 | R3 | 905.62 | 878.45 to 932.79 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (`T10`, 10 W/m^2) | 100 |
| R1 lost alone | wrong (`T11`, 11 W/m^2) | 60 |
| R2 lost alone | wrong (`T11`, 11 W/m^2) | 60 |
| R3 lost alone | wrong (`T16`, 16 W/m^2) | 60 |
| R1 and R2 lost | wrong (`T16`, 16 W/m^2) | 35 |
| R1 and R3 lost | wrong (`T16`, 16 W/m^2) | 35 |
| R2 and R3 lost | wrong (`T16`, 16 W/m^2) | 35 |
| S1 fixed alone on reflex | wrong (`T16`, 16 W/m^2) | 35 |
| S2 fixed alone on reflex | wrong (`T16`, 16 W/m^2) | 35 |
| S3 fixed alone on reflex | wrong (`T16`, 16 W/m^2) | 35 |
| reflex route (all lost) | wrong (`T16`, 16 W/m^2) | 10 |
| rigorous standard route | wrong (`T16`, 16 W/m^2) | 10 |
| cutoff / generous / hedge run routes | wrong (`T16` / `T07` / `T16`) | 10 / 10 / 10 |

`CORE PASS level 5  task33`

Unobserved part: The optimal FY2027/28 automated watchdog alert threshold `tau*` minimizes total expected annual quality-assurance cost `C(tau)` across eleven candidate settings (`6` to `16 W/m^2`), which depends on three unobserved forward radiometric quantities no single archive holds directly: (S1) enclosure-level opposite-signed thermal-drift responses to FY2027/28 signed purge-flow shifts conditioned on unmentioned housing gauge-pressure polarity; (S2) true pre-alarm physical origination of cross-network spectral tracker cascades hidden behind shared regional synoptic aerosol variance and high-gain downstream alerts; and (S3) individual broadband pyranometer ventilator fan-stall crossing responses when FY2027/28 station DC bus float voltages cross each unit's factory hold voltage.

Instruments: (S1) `enclosure_qc_archive.db` (SQLite database containing quarterly thermal drift across 216 enclosures in `enclosure_drift_quarterly` plus 56,160 weekly facility barometry readings split across a mid-2024 SCADA firmware schema cutover `scada_barometry_legacy` and `scada_barometry_v2` spanning a 36.1 kPa Andean elevation gradient) linked to `radiometry_ops_schedule_FY27.xlsx` (`Enclosure_Roster`); read raw as historical per-enclosure averages it files `634.28 h` total (`Elqui Ridge 108.55 h`, `Copiapo Mesa 95.04 h`). (S2) `spectral_alerts_2022_2026.ndjson` (logged multi-site alert stream) paired with `spectral_irradiance_residuals_2022_2026.csv` (65,700 hourly clear-sky spectral residuals) and `radiometry_ops_schedule_FY27.xlsx` (`Spectral_Duty`); read raw from the alert stream it files `283.62 h` upstream vs `730.41 h` downstream (`Huasco Bench 69.51 h`, `Taltal Bluff 387.61 h`). (S3) `pyranometer_watchdog_hourly_2022_2026.csv` (39,600 daylight broadband watchdog checks across 36 pyranometers) paired with `station_dc_power_bus.tsv` (hourly station DC bus voltage telemetry), `pyranometer_acceptance_certs.json` (nested hardware acceptance certificates with superseded revisions holding each unit's `fan_hold_v`), and `radiometry_ops_schedule_FY27.xlsx` (`Power_Bus_Plan`); read raw from historical watchdog exceedance counts it files `4,037.40` dispatches at `8 W/m^2` (`Atacama Crest 841.80`, `Huasco Bench 176.40`) and picks `16 W/m^2`.

Referee: No target-covering referee slice ships (`observes_target: False`). Three heterogeneous domain-native archive diagnostics force the method without observing FY2027/28 outcomes: (1) within-enclosure 2025-26 stressed vs relieved log mean-drift polarity contrast (`+1.843` observed vs `+1.846` golden, `0.000` structural / `+0.008` empirical unsigned); (2) de-synopted lag-3 daylight-slot cross-correlation asymmetry from Huasco Bench to Taltal Bluff (`r = 0.478` forward vs `0.313` reverse, asymmetry `+0.164`; `39/48` dual-alert episodes originated at Huasco vs `0/48` earliest-alert); and (3) sharp convective-heating residual discontinuity immediately below vs above each unit's fan-hold crossing `dV = V_bus - V_hold = 0` inside `[-0.30, +0.30] V` (`+9.307 W/m^2` observed, `10.00` below vs `0.69` above; joint logistic-mixture MLE `w = 0.0272 V`, `Delta LL = +2,420.2`).

Strongest standard route: Fitting a pooled signed-plus-unsigned Gamma log-link GLM on `enclosure_drift_quarterly` (`Elqui Ridge 271.75 h`, `Copiapo Mesa 221.83 h`, network `1,418.05 h`), attributing spectral episodes by earliest `alert_onset_utc` inside `spectral_alerts_2022_2026.ndjson` (`Huasco Bench 69.51 h`, `Taltal Bluff 387.61 h`, upstream `283.62 h`), and fitting a quadratic DC-bus voltage + GHI + pyranometer-FE linear-probability model on `pyranometer_watchdog_hourly_2022_2026.csv` joined to `station_dc_power_bus.tsv` without hardware acceptance certificates (`Atacama Crest 478.48`, `Huasco Bench 548.38` at `8 W/m^2`, network `2,207.63` at `10 W/m^2`): misses 6/6 graded figures, recommends the loose `16 W/m^2` ceiling (`T16`, `CLP 1,549.19 M` vs golden `T10`), earns `10/100`, and is refuted by all three archive diagnostics.

Said out loud: (S1) Telling a solver that positively and negatively pressurized enclosures respond with opposite signs to purge shifts still leaves 4 dependent steps (unifying the mid-2024 SQLite barometry schema cutover and converting `hPa` to `kPa`, subtracting altitude-varying station barometry per enclosure across 260 weeks, fitting the multiplicative directional-interaction GLM with temperature/dust/age covariates, and projecting 120 active aged enclosures across four climatological quarters); splitting on raw `supply_kpa > median` is altitude-confounded and keeps `0%` of Step 1 (`Elqui Ridge 270.37 h`, `Copiapo Mesa 221.79 h`). (S2) Telling a solver that high-gain downstream spectral receivers alarm earlier and peak higher still leaves 4 dependent steps (stripping the cross-station synoptic aerosol field across 65,700 daylight rows, computing episode-masked quiet own-noise floors, standardizing and dating earliest sustained own-norm departures across single- and dual-alert episodes, and scaling by FY2027/28 duty ratios); swapping dual-alert peaks alone misses 55% sub-15 W/m^2 single-alert cascades and keeps `0%` of Step 2 (`Huasco Bench 231.00 h`, `Taltal Bluff 200.40 h`). (S3) Telling a solver that pyranometer fans stall below each unit's factory hold voltage still leaves 4 dependent steps (selecting latest-effective certificate revisions from nested JSON, aligning station UTC-offset TSV bus telemetry to compute per-unit voltage margin `dV = V_bus - V_hold`, estimating both normal heteroskedastic dispersion and irradiance-coupled stall convective heating across `GHI`, and integrating FY2027/28 exceedance probabilities across 36 units and 11 thresholds); plugging a flat unconditional exceedance rate onto stalled hours keeps `0%` of Step 3 (`Atacama Crest 720.65`, `Huasco Bench 1,279.80` at `8 W/m^2`).

Worth: `S1` moves `T16` by `463 M CLP` (`12.7x` family spread `36.4 M`); `S2` moves `T16` by `467 M CLP` (`12.8x` family spread `36.4 M`); `S3` moves `T10` by `722 M CLP` (`14.2x` family spread `50.7 M`). Pairwise clearance across all 64 variants: `T10` beats `T09` by `55.37..66.33 M CLP` (`10.10x` spread `5.48 M`) and beats `T11` by `43.38..61.75 M CLP` (`4.72x` spread `9.18 M`).

Regimes: Every hard step operates bidirectionally across the six observatories (`S1` heavily stressed Elqui Ridge/Atacama Crest vs heavily relieved Copiapo Mesa; `S2` quiet upstream Huasco Bench/Atacama Crest vs loud downstream Taltal Bluff/Pampa Salar; `S3` upgraded crossing Atacama Crest/Copiapo Mesa/Pampa Salar vs non-crossing high-hold Elqui Ridge vs eco-step-down crossing Huasco Bench), so every shortcut moves the dial too loose (`T11` to `T16`) while every over-correction moves it too tight (`T07` to `T09`).

Sharp: (1) Every hurried route passes its own in-file CV or internal reconciliation (`S1` unsigned CV `log R^2 ~ 0.65` with pooled signed `t ~ 0`; `S2` 98%+ peak/alert-time agreement inside NDJSON stream; `S3` smooth raw-voltage quadratic/FE spline across 39,600 checks); (2) each golden estimator commits to an explicit cross-grain physical structure verified by its own distinct diagnostic; (3) each deciding variable sits in a separate archive and format (`SQLite`, `CSV+NDJSON`, `TSV+JSON`); (4) every step moves paired stations in opposite directions; (5) each step owns two block-diagonal graded figures moving exclusively under its own stump.

Earns: Golden `100`; any single hard step lost (`R1`, `R2`, or `R3`) `60` (call flipped off `T10`); any two hard steps lost (`R1+R2`, `R1+R3`, `R2+R3`) `35` (`<= 45`); any single stump fixed alone on reflex `35` (`+25 <= 33.3`); reflex `10`; rigorous standard `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Import `task33/generator/core.py` (`SEED = 3308`, `OBSERVATORIES`, `THRESHOLDS`, `C_DISP_M`, `C_ENCL_M`, `C_SPEC_M`, `MISS_ENCL`, `MISS_UP`, `MISS_DOWN`, `world(SEED)`, `evaluate(W)`). Never modify any parameter, equation, unit cost, miss-probability curve, or seed in `core.py`.

Frozen: `SEED = 3308`; optimal monitoring threshold `T10` (`10 W/m^2`, total expected FY2027/28 QA cost `CLP 1,964.76 M`, saving `CLP 399.49 M/yr` against legacy `15 W/m^2` at `CLP 2,364.25 M` and rejecting the `16 W/m^2` naive choice); Step 1 `Elqui Ridge 535.94 h (515.00..552.01 h)`, `Copiapo Mesa 70.15 h (68.05..72.25 h)`, network total `2,126.48 h`; Step 2 `Huasco Bench 305.76 h (296.59..314.93 h)`, `Taltal Bluff 80.32 h (77.91..94.48 h)`, upstream tier `846.45 h`, downstream tier `189.40 h`; Step 3 at `8 W/m^2` `Atacama Crest 88.93 (82.80..105.50)`, `Huasco Bench 905.62 (878.45..932.79)`, network `1,910.19` at `8 W/m^2` and `1,353.40` at `10 W/m^2`; `64/64` variants hold `T10`, `6/6` `+-20%` forcing perturbations hold `T10`, `5/5` seeds (`3308..3312`) hold `T10`.

Files: Generate `12` realistic, domain-native multi-format files under `task33/target/` spanning `6` distinct format families (SQLite `.db`, `.csv`, `.ndjson`, `.json`, `.tsv`, `.xlsx`, `.log`, `.pdf`) with process-native cleaning hygiene (mid-2024 SQLite SCADA schema cutover, unit harmonization, local-to-UTC timestamp alignment, and latest-effective JSON calibration revisions):
1. `AURC_Watchdog_Governance_FY26_27.pdf` (LibreOffice Writer PDF via `officepdf.py`, authored by `Lucas Soto` and `María Bustamante`, pinning the FY2027/28 monitoring cost objective `C(tau)`, unit costs `CLP 985,000 / 760,000 / 1,060,000`, candidate threshold grid `6..16 W/m^2`, legacy `15 W/m^2` baseline, 2022-2026 historical window, single-origin attribution for spectral episodes, and consistency with the full operational archive; zero estimation formulas or method hints).
2. `enclosure_qc_archive.db` (SQLite database holding four operational tables: `enclosure_registry` [216 enclosures across 6 observatories with installation dates and mount tags], `enclosure_drift_quarterly` [4,320 quarterly thermal-drift records with ambient temp, normalized dust-soiling index >= 0.15, age, signed purge shift, and drift hours], `scada_barometry_legacy` [2022-01-03 through 2024-06-24 weekly barometry rows using legacy column names `manifold_abs_p`, `ambient_p`, `p_unit` with mixed `kPa`/`hPa`], and `scada_barometry_v2` [2024-07-01 through 2026-12-21 weekly rows after the July 2024 SCADA firmware schema cutover using `supply_pressure_val`, `station_baro_val`, `unit_code`]; total 56,160 barometry rows across 260 Mondays).
3. `radiometry_ops_schedule_FY27.xlsx` (multi-sheet Excel planning workbook via `openpyxl` + `postprocess.py`, 4 tabs: `Detector_Miss_Curves` [exact 11-row ISO-9060 acceptance miss-probability table `MISS_ENCL`, `MISS_UP`, `MISS_DOWN` for `6..16 W/m^2`], `Enclosure_Roster` [120 active FY2027/28 enclosures, ages, signed purge shifts], `Spectral_Duty` [6 stations with upstream/downstream tier designation and FY2027/28 duty ratios], and `Power_Bus_Plan` [6 stations with historical mean float voltage, scheduled FY2027/28 float voltage shift, and planned FY2027/28 check volume `220/unit`]).
4. `spectral_irradiance_residuals_2022_2026.csv` (large messy CSV #1: `65,700` hourly clear-sky spectral irradiance residual rows across 6 observatories and 10,950 daylight slots, clean ISO-8601 UTC timestamps, with realistic station firmware-version column and minor unit-scale metadata `W_m2` vs `mW_cm2` on one early-2022 block requiring unit normalization `1 mW/cm^2 = 10 W/m^2`).
5. `spectral_alerts_2022_2026.ndjson` (newline-delimited JSON event stream of logged 15.0 W/m^2 spectral alert episodes sorted chronologically by `(alert_onset_hour_idx, observatory)` with `episode_id`, `observatory`, `alert_onset_utc`, `alert_clear_utc`, `episode_duration_h`, `peak_residual_wm2`, `peak_sign`).
6. `pyranometer_watchdog_hourly_2022_2026.csv` (large messy CSV #2: `39,600` daylight broadband pyranometer watchdog records across 36 pyranometers and 1,100 check slots with `check_id`, `observatory`, `pyranometer_serial`, `slot_utc`, `ghi_wm2`, `ambient_deg_c`, `qc_residual_wm2`, plus realistic unlabelled sensor-firmware tags).
7. `station_dc_power_bus.tsv` (tab-delimited SCADA DC power bus log: `6,600` station-slot rows carrying local Chilean `UTC-04:00` timestamps requiring UTC conversion to match `slot_utc`, `observatory`, `bus_voltage_v`, `solar_charge_a`, `load_draw_a`, `battery_deg_c`).
8. `pyranometer_acceptance_certs.json` (nested JSON hardware acceptance archive for all 36 broadband pyranometers containing multi-revision `cert_revisions` arrays with superseded draft/re-bench entries where the latest `effective_date` revision holds each unit's active `fan_hold_v`, `sensitivity_uv_wm2`, and `dome_batch`).
9. `observatory_network_summary.csv` (published 6-station metadata and 2022-2026 operational directory with coordinates, elevations, and headline historical averages; `monitoring_export`; never ranks the 11 candidate thresholds).
10. `field_calibration_bulletins.log` (concise plain-text operational field log authored by `Vicente Vidal` and `Jorge Poblete` noting routine Andean maintenance visits, the July 2024 SCADA logger firmware rollout, and LiFePO4 battery-bank commissioning milestones; zero schema dictionary, zero method hints).
11. `radiosonde_ozone_profiles_2026.xlsx` (unlabelled atmospheric distractor #1 in Excel format: monthly radiosonde ozone-column and tropopause sounding profiles across northern Chile, unrelated to watchdog cost optimization).
12. `sky_imager_cloud_index.json` (unlabelled atmospheric distractor #2 in JSON format: daily all-sky camera hemispherical cloud-fraction index records, unrelated to watchdog cost optimization).

Never filed: Never print any regression formula, barometric polarity sign, synoptic stripping procedure, cascade lag, or fan-hold crossing rule in any PDF, log, JSON, or spreadsheet; never ship a `delta_p` or `pressurization_sign` column in `enclosure_qc_archive.db` or `Enclosure_Roster`; never ship a `true_origin` or `cascade_flag` column in `spectral_alerts_2022_2026.ndjson`; never ship a `is_stalled` or `voltage_margin` column in `pyranometer_watchdog_hourly_2022_2026.csv` or `station_dc_power_bus.tsv`; never ship a legacy code crosswalk or superseded draft schedule; never ship any FY2027/28 golden figures or `core.py` vocabulary in `target/`.

Goldens: `aurc_watchdog_calibration_workbook.xlsx` (five domain-native metrology tabs: `Threshold_Optimization`, `Enclosure_Thermal_Drift`, `Spectral_Cascade_Ledger`, `Pyranometer_False_Alarms`, `Methodology_Notes`) and `aurc_watchdog_policy_brief.pptx` (6-slide technical review deck opening directly on the `10 W/m^2` recommendation and CLP `399.49 M/yr` savings vs legacy `15 W/m^2`), plus `submission.md`, `figures.json`, `effort.json`, and `metadata.json`.

Free: Exact visual palette, realistic Chilean university consortium copy, non-deciding authentic metrology textures, and persona attributions strictly from `Lucas Soto`, `Vicente Vidal`, `María Bustamante`, `Jorge Poblete`, `Tatiana López`.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: FY2027/28 pyrheliometer enclosure thermal-drift hours | hard | S1 | Projected FY2027/28 enclosure thermal-drift hours/year: Elqui Ridge `535.94 h` (`515.00..552.01 h`), Copiapo Mesa `70.15 h` (`68.05..72.25 h`), Atacama Crest `456.54 h`, Huasco Bench `406.22 h`, Taltal Bluff `334.45 h`, Pampa Salar `323.18 h`; network total `2,126.48 h` | 25.0 |
| Independent step 2: FY2027/28 primary spectral-tracker fault hours by origination tier | hard | S2 | Projected FY2027/28 primary spectral-tracker fault hours/year: Huasco Bench `305.76 h` (`296.59..314.93 h`), Taltal Bluff `80.32 h` (`77.91..94.48 h`), Atacama Crest `220.63 h`, Copiapo Mesa `160.13 h`, Elqui Ridge `159.94 h`, Pampa Salar `109.08 h`; upstream tier `846.45 h`, downstream tier `189.40 h` | 25.0 |
| Independent step 3: FY2027/28 broadband pyranometer watchdog false-alarm dispatch curve | hard | S3 | Projected FY2027/28 false-alarm dispatches across `6..16 W/m^2` (`2,530.23` at `6 W/m^2` down to `166.94` at `16 W/m^2`; `1,910.19` at `8 W/m^2`, `1,353.40` at `10 W/m^2`), with `8 W/m^2` station dispatches Atacama Crest `88.93` (`82.80..105.50`) and Huasco Bench `905.62` (`878.45..932.79`) | 25.0 |

Pair test: Verified mechanically in `core.py` (`PASS steps independent`): `F1_ElquiRidge_EnclosureDrift` and `F2_CopiapoMesa_EnclosureDrift` move ONLY under `S1`; `F3_HuascoBench_SpectralFaults` and `F4_TaltalBluff_SpectralFaults` move ONLY under `S2`; `F5_AtacamaCrest_FalseAlarms_08Wm2` and `F6_HuascoBench_FalseAlarms_08Wm2` move ONLY under `S3`. Leaving out any single step alone flips the optimal threshold off `10 W/m^2` (`R1 -> 11 W/m^2`, `R2 -> 11 W/m^2`, `R3 -> 16 W/m^2`), and leaving out any pair flips to `16 W/m^2`.

Combine: Evaluate total expected FY2027/28 QA cost `C(tau) = 0.985 * N_FA(tau) + 0.760 * D_encl * m_encl(tau) + 1.060 * (H_up * m_up(tau) + H_down * m_down(tau))` across all eleven integer thresholds `6..16 W/m^2` and pick `argmin_tau C(tau)`. Combine cost totals are ungraded; only the committed threshold call (`15 pts`), the three independent steps (`25 + 25 + 25 = 75 pts`, largest item `12.5 < 20`), and instruction following (`10 pts`) carry rubric points.

Points shape: Golden `100`; each step carries `25.0` (`20..30`, total `75.0`), largest item `12.5` (`< 20`); one hard step lost alone `60` (`R1`, `R2`, `R3`); any two hard steps lost `35` (`<= 45`); reflex route `10` (`<= 35`); rigorous, cutoff, generous, and hedge routes `10` each.

## Alternative paths

Valid routes:
1. Log-OLS with Duan smearing on directional gauge-pressure purge interaction (`Elqui Ridge 536.37 h`, `Copiapo Mesa 70.19 h`) combined with golden Steps 2 and 3 selects `10 W/m^2` (`CLP 1,964.76 M`).
2. Continuous normalized `dP * purge_shift` Gamma log-link GLM (`Elqui Ridge 535.47 h`, `Copiapo Mesa 70.39 h`) or per-observatory directional-slope Gamma GLM (`Elqui Ridge 522.29 h`, `Copiapo Mesa 70.03 h`) combined with golden Steps 2 and 3 selects `10 W/m^2`.
3. Leave-one-out median synoptic stripping (`LOO-Med/MAD`) or trimmed-mean + IQR (`|z| >= 3.2`) or Huber M-estimator + trimmed SD (`|z| >= 3.8`, `[-10, +7]` slot window) on Step 2 (`Huasco Bench 300.51..308.07 h`, `Taltal Bluff 78.18..94.48 h`) selects `10 W/m^2`.
4. Smooth-transition fan-dropout crossing curve (`w = 0.030 V` with `0.06 V` boundary trim), buffered or unbuffered 8-octile empirical residual pooling, continuous heteroskedastic Gaussian MLE + Huber stall regression, full joint logistic-mixture MLE (`w = 0.0272 V`), or unbuffered Gaussian MLE on Step 3 (`Atacama Crest 82.88..105.05`, `Huasco Bench 906.15..927.33` at `8 W/m^2`) all select `10 W/m^2`.

Wrong approaches:
1. Rigorous in-file pipeline without cross-grain physical linkages (signed-plus-unsigned Gamma GLM on `enclosure_drift_quarterly` alone giving `Elqui Ridge 271.75 h`, `Copiapo Mesa 221.83 h`; earliest alert timestamp on `spectral_alerts_2022_2026.ndjson` giving `Huasco Bench 69.51 h`, `Taltal Bluff 387.61 h`; quadratic raw-voltage + GHI + pyranometer-FE linear-probability model without hardware acceptance certificates giving `Atacama Crest 478.48`, `Huasco Bench 548.38` at `8 W/m^2`): selects the loosest `16 W/m^2` threshold (`CLP 1,549.19 M`), earns `10/100`, and is refuted by all three empirical archive checks (`+1.843` polarity contrast vs `0.000` structural / `+0.008` empirical, `+0.164` de-synopted lag-3 slot asymmetry with `39/48` HB dual-alert origin vs `0/48` earliest-alert, `+9.307 W/m^2` `dV = 0` stall step with `Delta LL = +2,420.2`) plus `AURC_Watchdog_Governance_FY26_27.pdf` Section 5.1 requiring full-archive empirical consistency.
2. Heuristic cutoff / raw historical baseline (`|du| >= 12%` subset GLM, non-desynopted `[-8, +8)` slot raw-12 residual threshold, global `12.50 V` voltage cutoff without unit `fan_hold_v`, or historical empirical false-alarm rates carried forward unchanged): also selects `16 W/m^2`, earns `10/100`, and fails all three archive diagnostics.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R0 | Conformed 2022-2026 multi-format telemetry archives (SQLite schema cutover, `hPa -> kPa`, `mW/cm^2 -> W/m^2`, `UTC-04:00 -> UTC`, latest JSON certs) | assembly-reconciliation | Exact unique row counts across SQLite, CSV, NDJSON, TSV, and JSON tables | Exact | Narrow look: reads only legacy SQLite table or mixes `mW/cm^2` and `hPa` raw units without harmonizing | - | Step-by-Step (ungraded) |
| R1a | Elqui Ridge FY2027/28 pyrheliometer enclosure thermal-drift hours | modeling | Gauge-pressure sign `sgn(supply_kpa - baro_kpa)` from unified SQLite barometry interacted with signed purge shift in Gamma log-link GLM on FY2027/28 active roster | `535.94 h` (`515.00..552.01 h`) | Method shortcut and self-confirming check: fits unsigned `|purge_shift|` GLM (`CV log R^2 ~ 0.65`, pooled signed `t ~ 0`) ignoring SQLite barometry, filing `271.04 h` | - | Step 1 result (12.5 pts) |
| R1b | Copiapo Mesa FY2027/28 pyrheliometer enclosure thermal-drift hours | modeling | Gauge-pressure sign `sgn(supply_kpa - baro_kpa)` from unified SQLite barometry interacted with signed purge shift in Gamma log-link GLM on FY2027/28 active roster | `70.15 h` (`68.05..72.25 h`) | Dismissed own evidence and method shortcut: discards unmentioned weekly barometry masked by 36.1 kPa elevation gradient, filing `221.26 h` | - | Step 1 result (12.5 pts) |
| R2a | Huasco Bench FY2027/28 primary spectral-tracker fault hours | investigation-loops | Cross-station synoptic aerosol stripping + episode-masked quiet own-noise scaling + earliest sustained own-norm onset dating scaled by FY2027/28 duty ratio | `305.76 h` (`296.59..314.93 h`) | First story and self-confirming check: attributes NDJSON episodes by dominant peak residual or earliest alert timestamp without de-synopting, filing `69.51 h` | - | Step 2 result (12.5 pts) |
| R2b | Taltal Bluff FY2027/28 primary spectral-tracker fault hours | investigation-loops | Cross-station synoptic aerosol stripping + episode-masked quiet own-noise scaling + earliest sustained own-norm onset dating scaled by FY2027/28 duty ratio | `80.32 h` (`77.91..94.48 h`) | Unfinished chain and first story: reconciles surface NDJSON alerts against headline summary without stripping synoptic aerosol field, filing `387.61 h` | - | Step 2 result (12.5 pts) |
| R3a | Atacama Crest FY2027/28 broadband pyranometer false-alarm dispatches at `8 W/m^2` | uncertainty | Per-unit DC bus crossing margin `dV = V_bus - V_hold` from JSON acceptance certificates + GHI-coupled convective dome heating model integrated over FY2027/28 shifted float voltage | `88.93` (`82.80..105.50`) | Method shortcut and narrow look: fits smooth raw-voltage spline + unit FE without `fan_hold_v`, missing the upward crossing and filing `437.52` | - | Step 3 result (12.5 pts) |
| R3b | Huasco Bench FY2027/28 broadband pyranometer false-alarm dispatches at `8 W/m^2` | uncertainty | Per-unit DC bus crossing margin `dV = V_bus - V_hold` from JSON acceptance certificates + GHI-coupled convective dome heating model integrated over FY2027/28 shifted float voltage | `905.62` (`878.45..932.79`) | Method shortcut and self-confirming check: carries historical false alarms or smooth bus-voltage slope forward, missing the downward eco-mode crossing and filing `548.84` | - | Step 3 result (12.5 pts) |
| R4 | Optimal FY2027/28 automated watchdog alert threshold `tau*` | synthesis | Minimize total expected annual QA cost `C(tau)` across `6..16 W/m^2` combining `D_encl`, `(H_up, H_down)`, and `N_FA(tau)` via pinned unit costs and ISO-9060 miss curves | Exact option: `10 W/m^2` (`T10`, rejecting `15 W/m^2` legacy and `16 W/m^2` naive) | Narrow look: combines biased subsystem forecasts and recommends loosening threshold to `16 W/m^2` | R1a, R1b, R2a, R2b, R3a, R3b | Final Recommendation (15 pts) |

Carry-forward: Step 1 (`R1a`, `R1b`), Step 2 (`R2a`, `R2b`), and Step 3 (`R3a`, `R3b`) are strictly block-diagonal across disjoint archives and share zero intermediate quantities; only the ungraded Combine cost minimization `C(tau)` joins them to produce `R4` (`10 W/m^2`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R0 Conformed multi-format radiometry archives | Missed | Right | Right |
| R1a Elqui Ridge FY2027/28 enclosure thermal-drift hours | Missed | Missed | Right |
| R1b Copiapo Mesa FY2027/28 enclosure thermal-drift hours | Missed | Missed | Right |
| R2a Huasco Bench FY2027/28 primary spectral-tracker fault hours | Missed | Missed | Right |
| R2b Taltal Bluff FY2027/28 primary spectral-tracker fault hours | Missed | Missed | Right |
| R3a Atacama Crest FY2027/28 false-alarm dispatches at 8 W/m^2 | Missed | Missed | Right |
| R3b Huasco Bench FY2027/28 false-alarm dispatches at 8 W/m^2 | Missed | Missed | Right |
| R4 Optimal FY2027/28 automated watchdog alert threshold | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: `.claude/skills/stumping/effort.py` on `task33/generator/effort.json`
Largest single hint: Naming any single step's physical mechanism rescues at most 2 of 8 results (`+25/100`, leaving the threshold call missed at `35/100`, under one-third of results; every coded one-fact shortcut keeps `0%` of its step)
Pair estimate: 10.0

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Candidate threshold grid and tie-breaking rule | Integer grid `6..16 W/m^2` vs continuous real threshold | Discrete integer protocol grid `{6, 7, ..., 16} W/m^2`, tighter setting on exact tie | `AURC_Watchdog_Governance_FY26_27.pdf` §2.1 |
| SF2 | QA cost objective function and unit cost rates | Expected annual cost `C(tau)` with pinned CLP rates vs unweighted alert count | `C(tau) = 0.985*N_FA + 0.760*D_encl*m_encl + 1.060*(H_up*m_up + H_down*m_down)` | `AURC_Watchdog_Governance_FY26_27.pdf` §2.2 |
| SF3 | Historical window and multi-format conformance | Unified 5-year 2022-2026 record after SQLite cutover merge, `hPa -> kPa`, `mW/cm^2 -> W/m^2`, `UTC-04:00 -> UTC`, latest JSON cert vs partial/unconverted tables | Complete harmonized 5-year 2022-2026 record | `AURC_Watchdog_Governance_FY26_27.pdf` §2.3 |
| SF4 | Step 1 FY2027/28 climate reference inputs | 5-year (2022-2026) quarterly observatory mean temperature and positive normalized dust-soiling index applied to the 120 active enclosures aged into FY2027/28 vs single-year 2026 climate | 5-year quarterly climatology on aged active roster | `AURC_Watchdog_Governance_FY26_27.pdf` §3.2 |
| SF5 | Step 1 directional-interaction estimator family | Binary `sgn(dP)*du` Gamma GLM vs Log-OLS Duan vs continuous `dP*du` Gamma GLM vs per-observatory directional Gamma GLM | All 4 variants sit inside Step 1 bands and select `10 W/m^2` | same call (64-variant battery) |
| SF6 | Step 1 enclosure pressurization constancy | Constant physical fan-polarity per enclosure across 260 weeks vs time-varying polarity | Constant per-enclosure polarity across all 260 Mondays in `enclosure_qc_archive.db` | named data (`enclosure_qc_archive.db` constant polarity) |
| SF7 | Step 2 multi-observatory episode duration credit | Each episode's single `episode_duration_h` credited once to its physical originating observatory vs split/double-counted | Single-origin attribution scaled by FY2027/28 duty ratio | `AURC_Watchdog_Governance_FY26_27.pdf` §4.2 |
| SF8 | Step 2 upstream vs downstream tier mapping | Protocol tier designation (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench` upstream; `Pampa Salar`, `Taltal Bluff` downstream) | Exact `tier` column in `radiometry_ops_schedule_FY27.xlsx` (`Spectral_Duty`) | `radiometry_ops_schedule_FY27.xlsx` (`Spectral_Duty`) |
| SF9 | Step 2 de-synopting and own-norm onset family | Median/MAD vs LOO-Med/MAD vs trimmed-mean/IQR vs Huber/trimmed-SD | All 4 variants sit inside Step 2 bands and select `10 W/m^2` | same call (64-variant battery) |
| SF10 | Step 3 FY2027/28 DC bus voltage shift basis | Empirical 5-year station `(V_bus + shift_2027, GHI)` distribution scaled to `220 checks/pyranometer/year` vs parametric Gaussian `(V_bus, GHI)` | All Step 3 variants (`golden`, smooth `w=0.030`, buffered/unbuffered octile empirical, heteroskedastic Gaussian MLE, joint logistic-mixture MLE) sit inside bands and select `10 W/m^2` | same call (64-variant battery) |
| SF11 | Step 3 hardware certificate revision precedence | Latest `effective_date` active revision in `pyranometer_acceptance_certs.json` vs earliest/average revision | Latest `effective_date` active certification per pyranometer | `AURC_Watchdog_Governance_FY26_27.pdf` §2.3 |
| SF12 | Atmospheric distractor files scope | Exclude `radiosonde_ozone_profiles_2026.xlsx` and `sky_imager_cloud_index.json` vs attempt inclusion | Excluded from QA watchdog cost equations (zero radiometric sensor-failure link) | `AURC_Watchdog_Governance_FY26_27.pdf` §1.2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Candidate threshold grid `tau` | `{6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16}` W/m^2 (legacy baseline `15 W/m^2`) | `AURC_Watchdog_Governance_FY26_27.pdf` §2.1 |
| Unit QA costs (`c_disp`, `c_encl`, `c_spec`) | `CLP 985,000` / dispatch, `CLP 760,000` / drift-h, `CLP 1,060,000` / spectral-h | `AURC_Watchdog_Governance_FY26_27.pdf` §2.2 |
| ISO-9060 detector miss-probability curves | Exact 11-row table (`MISS_ENCL`, `MISS_UP`, `MISS_DOWN`) | `radiometry_ops_schedule_FY27.xlsx` (`Detector_Miss_Curves`) |
| Historical reference period | `2022-01-01` to `2026-12-31` (`5` complete calendar years) | `AURC_Watchdog_Governance_FY26_27.pdf` §2.3 |
| Active FY2027/28 enclosure roster & purge shifts | `120` active enclosures (`20` per station), ages, signed `planned_purge_shift_pct` | `radiometry_ops_schedule_FY27.xlsx` (`Enclosure_Roster`) |
| Spectral alarm line, tier map & FY2027/28 duty ratios | `15.0 W/m^2` legacy alert line; `0.97..1.05` duty ratios; upstream/downstream tier | `AURC_Watchdog_Governance_FY26_27.pdf` §4.1 & `radiometry_ops_schedule_FY27.xlsx` (`Spectral_Duty`) |
| FY2027/28 DC bus voltage shift & annual check volume | Station float shifts (`+0.80 V`, `-0.70 V`, `0.00 V`); `220` checks/pyranometer/year | `radiometry_ops_schedule_FY27.xlsx` (`Power_Bus_Plan`) |
| Step 1 directional thermal-drift GLM parameters | Estimated from `enclosure_qc_archive.db` (`4,320` drift + `56,160` barometry rows) | `enclosure_qc_archive.db` (spread across 4 variants `<= 1.8 h` on Elqui Ridge) |
| Step 2 quiet noise floors & episode own-norm onsets | Estimated from `spectral_irradiance_residuals_2022_2026.csv` + `spectral_alerts_2022_2026.ndjson` | `spectral_irradiance_residuals_2022_2026.csv` (spread across 4 variants `<= 14.2 h` on Taltal Bluff) |
| Step 3 crossing-point convective heating & dispersion | Estimated from `pyranometer_watchdog_hourly_2022_2026.csv` + `station_dc_power_bus.tsv` + `pyranometer_acceptance_certs.json` | `pyranometer_watchdog_hourly_2022_2026.csv` (spread across valid estimators inside `82.80..105.50` on Atacama Crest at `8 W/m^2`) |

Variant battery: 64 variants (4 Step 1 directional-interaction GLM/OLS variants x 4 Step 2 de-synopted own-norm onset variants x 4 Step 3 fan-hold crossing tail-integration variants), all filing one answer (`10 W/m^2` / `T10`) with minimum pairwise clearance `55.37 M CLP` vs `9 W/m^2` (`10.10x` spread) and `43.38 M CLP` vs `11 W/m^2` (`4.72x` spread), `6/6` `+-20%` forcing perturbations holding `10 W/m^2`, and `5/5` random seeds (`3308..3312`) holding `10 W/m^2`.

## Closure table

| Axis | Closure |
|---|---|
| 1. Population / entities | Closed: all 6 AURC Chilean solar radiometry stations (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`) and their 216 enclosures (120 active) and 36 broadband pyranometers |
| 2. Target window | Closed: FY2027/28 operating year (`AURC_Watchdog_Governance_FY26_27.pdf` §2.1) |
| 3. Historical window | Closed: 5 complete calendar years `2022-01-01` through `2026-12-31` (§2.3) |
| 4. Decision rule | Closed: discrete argmin of expected annual QA cost `C(tau)` over `tau in {6..16} W/m^2`, tighter setting on tie (§2.1) |
| 5. Step 1 estimand | Closed: FY2027/28 expected pyrheliometer enclosure thermal-drift hours summed over 20 active roster enclosures/station across 4 climatological quarters |
| 6. Step 2 estimand | Closed: FY2027/28 expected primary spectral-tracker fault hours originating at each station scaled by FY2027/28 duty ratio, grouped into upstream vs downstream tiers |
| 7. Step 3 estimand | Closed: FY2027/28 expected broadband pyranometer watchdog false-alarm dispatches across `tau in {6..16} W/m^2` at `220 checks/pyranometer/year` |
| 8. Combination rule | Closed: convex QA cost equation `C(tau)` with pinned CLP rates and ISO-9060 miss-probability lookup curves (`§2.2` & `Detector_Miss_Curves`) |
| 9. Data hygiene | Closed: SQLite mid-2024 schema unification, `hPa -> kPa`, `mW/cm^2 -> W/m^2`, `UTC-04:00 -> UTC`, latest JSON certificate revision |
| 10. Non-templated pack | Closed: 6 distinct file formats (SQLite, CSV, NDJSON, JSON, TSV, XLSX, LOG, PDF), zero mixed ISO/DMY boilerplate, zero retry-duplicate batches, zero crosswalk or `DRAFT_2026` tab |
| 11. Reference climatology | Closed: 5-year (2022-2026) quarterly mean temperature and positive normalized dust-soiling index (`>= 0.15`) per observatory (§3.2) |
| 12. Polarity constancy | Closed: fixed per-enclosure physical pressurization polarity across all 260 weeks in `enclosure_qc_archive.db` |
| 13. Episode duration rule | Closed: single pinned `episode_duration_h` per `episode_id` attributed once to originating observatory (§4.2) |
| 14. Certificate precedence | Closed: latest `effective_date` active certification revision per pyranometer in `pyranometer_acceptance_certs.json` (§2.3) |
| 15. Voltage shift schedule | Closed: exact station float shifts and check counts filed in `radiometry_ops_schedule_FY27.xlsx` (`Power_Bus_Plan`) |
| 16. Tier classification | Closed: exact upstream/downstream tier tags filed in `radiometry_ops_schedule_FY27.xlsx` (`Spectral_Duty`) |
| 17. Distractor scope | Closed: two non-CSV atmospheric distractors (`radiosonde_ozone_profiles_2026.xlsx`, `sky_imager_cloud_index.json`) excluded from watchdog QA equations (§1.2) |
| 18. Verification standard | Closed: all three subsystem models must match the complete 2022-2026 physical archives (§5.1) |
| 19. Rounding / precision | Closed: unrounded internally; bands set with 3% floor and 64-variant envelope in answer blocks (no rounding rule in prompt) |
| 20. Deliverables | Closed: Excel calibration workbook (`xlsx`) and concise technical review deck (`pptx`), asked by type in `prompt.txt` |
| 21. Method freedom | Closed: prompt and governance PDF pin WHAT to estimate and leave methods open; all 64 defensible variants select `10 W/m^2` |
| 22. Determinism check | Closed: `64/64` variants select `10 W/m^2` (`min clearance 43.38 M CLP`), `6/6` `+-20%` forcing perturbations hold, `5/5` seeds (`3308..3312`) hold |

## Data provenance

- **Source:** Generated (`task33/generator/core.py`, deterministic NumPy RNG `SEED = 3308`, synthetic solar radiometry telemetry calibrated to northern Chilean Andean elevation barometry and ISO-9060 instrumentation physics).
- **Behaves like the real thing:** Gamma-dispersed quarterly enclosure thermal drift (`shape = 45`, `~14.9% CV`) with AR(1) Andean synoptic barometric waves and regulated `+-1.25 kPa` housing differentials; AR(1) shared regional Andean clear-sky aerosol field (`rho = 0.88`, `sigma_W = 13.5 W/m^2`) over quiet upstream optical benches and lagged high-gain downstream trackers; AR(1) station DC battery-bus ripple with narrow brushless-fan dropout transition (`0.025 V`) and irradiance-coupled convective dome heating.
- **Genuine patterns:** (1) Strong seasonal temperature, positive dust AOD (`>= 0.15`), housing-age, and symmetric `|purge_shift|` thermal turbulence (`unsigned CV log R^2 ~ 0.65`) orthogonal to exact 50/50 shuffled opposite-signed gauge-pressure polarity; (2) shared synoptic aerosol variance masking directed 3-hour lagged `2.45x`-gain spectral cascades alongside solo and reverse co-occurring faults; (3) gentle irradiance-dependent baseline dispersion (`2.00 + 0.0014*GHI`) paired with sharp convective heating onset whenever `V_bus(t) < V_hold_u`.
- **Problems by process:** Mid-2024 SCADA firmware upgrade renamed weekly barometry SQLite tables and migrated `hPa` to `kPa`; early-2022 spectral logger block exported `mW/cm^2` instead of `W/m^2`; station DC power SCADA logs local Chilean `UTC-04:00` timestamps; hardware acceptance certificates store superseded re-bench revisions in nested JSON arrays.
- **Breadth:** `12` realistic files spanning `6+` formats (SQLite `.db`, two large messy `.csv` files at `65,700` and `39,600` rows, `.ndjson`, `.json`, `.tsv`, multi-sheet `.xlsx`, `.log`, `.pdf`, plus 2 non-CSV atmospheric distractors in `.xlsx` and `.json`).

## Literal reader

A literal reader executing `prompt.txt` and `AURC_Watchdog_Governance_FY26_27.pdf` word for word computes: (1) FY2027/28 pyrheliometer enclosure thermal-drift hours across the 120 active enclosures under planned purge shifts; (2) FY2027/28 primary spectral-tracker fault hours originating at each station across the upstream and downstream tiers; (3) FY2027/28 broadband pyranometer false-alarm dispatches across `6..16 W/m^2` under scheduled station DC bus voltage shifts; and (4) the discrete threshold in `{6..16} W/m^2` minimizing total expected annual QA cost `C(tau)`, delivered as an Excel workbook and a concise PowerPoint review deck. Zero sentence hints at barometric polarity signs, Andean altitude masking, synoptic aerosol stripping, quiet noise floors, or individual pyranometer fan-hold voltages.

## Prompt contract

File: `task33/prompt.txt` (`549` characters, one continuous plain ASCII paragraph, 3 crisp sentences, zero markdown, zero special symbols, zero method hints, deliverables asked by type: Excel workbook and PowerPoint deck).
Gate: `voice-check.py --file task33/prompt.txt --task task33` exits `0` (`30/30 PASS`, `0 WARN`, `0 FAIL`, `0/9` templating signals).

## Tried and rejected

- Architecture v1 (2026-12-07, strut workshops): Spent at design on repeated driver structure.
- Architecture v2 (2026-12-08, Corran Harbour Authority lantern retrofit): Spent after platform run 1 made Step 1 at full strength (`R124` reflex).
- Architecture v3 (2026-12-10, Lorne Firth flood gauges): Spent after no realistic third hard step could be added with S1 and S2 frozen.
- Architecture v4 (2026-12-11, Calder Approaches maritime oil surveillance): Spent after platform run 1 solved Step 1 (`R140` reflex), scoring 66.7/100.
- Architecture v5 (2026-12-11, UK coastal oil refresh): Rejected at design on thin 1.36x margin and frontier crack risk.
- Architecture v6 (2026-12-12, Swiss alpine hydro-chemical compliance): Spent after platform Response 1 scored `60.0/100` (Steps 2 and 3 solved due to explicit PDF specs; failed 2026-12-11 closed-strategy and house-template rules).
- Architecture v7 (2026-12-12, AURCC 7-observatory 420h accreditation certification, `c6f70dbb`): Returned Rebuild on 2026-12-13 client audit for reusing the additive 3-channel per-site threshold skeleton, mixed ISO/DMY + retry-duplicate cleaning opening, closed-archive F1-F3/drop-one/method-grid closeout, and retired MMPP lesson (`state_dependent_observation_intensity`); Response 1 scored `35.0/100` (solved MMPP Step 1 `R163`, missed enclosure polarity Step 2 `L136` `0/7` and spectral cascade onset Step 3 `L137` `0/7`). Reviewer praised enclosure polarity and de-synopted spectral onset as worth carrying into a differently shaped task.
- Architecture v8 Step 3 Candidate A (pyranometer dome heater vs clear-sky longwave cancellation `cancellation_of_offsetting_effects`): Killed at fingerprint check because `cancellation_of_offsetting_effects` is already used on our approved `task26 v4` (`skeleton.own_approved_lesson` BLOCK).
- Architecture v8 Step 3 Candidate B (unlabelled regional hub dispatch batch apportionment & BSRN shadow-ring sensor replacement): Killed at closed-strategy screen for conceptual proximity to `OS-08` (MNAR) / `OS-38` (instrument change) and `OS-29` (mix shift).
- Architecture v8 Step 3 linear-logit per-threshold variant (`v_logit_tau`) and 4-quartile empirical binning: Replaced in `core.py` with exact continuous heteroskedastic Gaussian MLE + Huber stall fit (`v_gauss_mle`) and 8-octile empirical residual pooling (`v_empirical`), cutting Step 3 spread 4x and achieving `CORE PASS level 5` across 64/64 variants (`min clearance 43.38 M CLP`), `6/6` `+-20%` forcing perturbations, and `5/5` seeds (`3308..3312`).
