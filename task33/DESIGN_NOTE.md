# task33: Selecting the 2027 Instrumentation Upgrade and Monitoring Alerting Package for the Corinth-Peloponnese Rift Geodetic and Borehole Observatory (CPGBO)

## Draw

Analysis type: Data Quality, Monitoring & Alerting (`data-quality-monitoring`) in Physical & Environmental Sciences (`geophysical-retrieval-remote-sensing`)
Answer shape: `monitoring-rule` (`decision_form`: `monitoring_rule_with_alerts`; `combination_structure`: `policy_dial_or_rule_optimization`; `prompt_shape`: `08` rule-replayed-on-history)
Weight: `measurement` (`step_kinds`: `definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, `model_or_estimator_choice` -- max 1 estimation step)
Data-native sentence: Across 30 coupled Corinth-Peloponnese Rift geophysical observatory stations (2022-2026), certifying which rift segments breach 2027 EPOS monitoring tolerances requires resolving downhole wireline orientation, reseat epochs, wiring handedness, and 180-degree teleseismic P-wave polarity for 2026 N35E borehole tilt; linking borehole pore-pressure excursions to regional earthquakes via straddle-packer hydraulic diffusivity D_h = K / S_s and quadratic arrival timing t_peak = r^2 / (4 D_h) to isolate unexplained local leaks; and fitting monument-foundation long-memory White + Flicker (1/f) + Random-Walk (1/f^2) GNSS noise to certify velocity precision.
People: Nikos Papadakis, Eleni Stavrou, Kostas Petridis, Dimitris Makris, Sofia Karagianni, Vasilis Katsaros

## Stump core

Copied verbatim from `python3 task33/generator/core.py` (seed 3312; runtime 32.88s; 5/5 consecutive seeds `3312..3316` unanimous `CORE PASS level 5` on `Package P4`, `0/320` variant flips, `30/30` +/-20% forcing holds):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| S1_AW | 4.5 | 6.658 | 0.00261 | -2.319 | -2.319 | -2.734 | S1 |
| S1_GN | 4.5 | 1.867 | 0.0165 | 0.8984 | 0.8984 | -1.13 | forced |
| S1_LE | 4.5 | 1.906 | 0.0265 | -0.6463 | -0.6463 | -0.2675 | forced |
| S1_XS | 4.5 | 6.024 | 0.00769 | -1.727 | -1.727 | -3.102 | forced |
| S2_AW | 3 | 0.4286 | 0 | 1.571 | 1.571 | 4.286 | forced |
| S2_GN | 3 | 2.286 | 0 | 6.143 | 6.143 | 8.571 | S2 |
| S2_LE | 3 | 5.571 | 0 | 4.571 | 4.571 | 8.143 | forced |
| S2_XS | 3 | 4.143 | 0.286 | 3.571 | 3.571 | 6.714 | forced |
| S3_AW | 0.35 | 0.1388 | 0.0167 | 0.02467 | 0.02467 | 0.04447 | forced |
| S3_GN | 0.35 | 0.8338 | 0.116 | 0.02882 | 0.02882 | 0.1068 | forced |
| S3_LE | 0.35 | 0.1287 | 0.0244 | 0.0219 | 0.0219 | 0.0383 | forced |
| S3_XS | 0.35 | 0.8457 | 0.157 | 0.03198 | 0.03198 | 0.09444 | S3 |

| Run route | Call | S1_AW | S1_GN | S1_LE | S1_XS | S2_AW | S2_GN | S2_LE | S2_XS | S3_AW | S3_GN | S3_LE | S3_XS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calibrated | wrong | 2.355 | 1.141 | 0.6316 | 2.566 | 4.286 | 8.571 | 8.143 | 6.714 | 0.02874 | 0.04905 | 0.02569 | 0.05026 |
| cutoff | wrong | -2.734 | -1.13 | -0.2675 | -3.102 | 0.5714 | 4.571 | 2.857 | 1.714 | 0.02874 | 0.04905 | 0.02569 | 0.05026 |
| generous | wrong | 7.033 | 6.885 | 5.927 | 6.381 | 7.857 | 9.143 | 14.14 | 12.57 | 0.6516 | 0.632 | 0.6321 | 0.6547 |
| hedge | wrong | -2.526 | -0.1157 | -0.4569 | -2.415 | 2.929 | 7.357 | 6.357 | 5.143 | 0.03549 | 0.0647 | 0.03164 | 0.06613 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_AW | Step1 | 6.658 | 6.392 to 6.924 | flips | - | - | lost |
| S1_GN | Step1 | 1.867 | 1.793 to 1.942 | moves | - | - | lost |
| S1_LE | Step1 | 1.906 | 1.83 to 1.982 | moves | - | - | lost |
| S1_XS | Step1 | 6.024 | 5.783 to 6.265 | flips | - | - | lost |
| S2_AW | Step2 | 0.4286 | 0.4114 to 0.4457 | - | moves | - | lost |
| S2_GN | Step2 | 2.286 | 2.194 to 2.377 | - | flips | - | lost |
| S2_LE | Step2 | 5.571 | 5.349 to 5.794 | - | moves | - | lost |
| S2_XS | Step2 | 4.143 | 3.786 to 4.309 | - | moves | - | lost |
| S3_AW | Step3 | 0.1388 | 0.1283 to 0.161 | - | - | moves | lost |
| S3_GN | Step3 | 0.8338 | 0.6497 to 0.9066 | - | - | flips | lost |
| S3_LE | Step3 | 0.1287 | 0.1167 to 0.1603 | - | - | moves | lost |
| S3_XS | Step3 | 0.8457 | 0.6421 to 0.922 | - | - | flips | lost |

| Route | Call | Package | v6 rubric |
|---|---|---|---|
| golden | right | P4 (EUR 2.55 M) | 100 |
| Step1 lost alone | wrong | P3 (EUR 2.10 M) | 60 |
| Step2 lost alone | wrong | P5 (EUR 3.45 M) | 60 |
| Step3 lost alone | wrong | P2 (EUR 1.85 M) | 60 |
| Step1 and Step2 lost | wrong | P5 (EUR 3.45 M) | 35 |
| Step1 and Step3 lost | wrong | P2 (EUR 1.85 M) | 35 |
| Step2 and Step3 lost | wrong | P5 (EUR 3.45 M) | 35 |
| S1 fixed alone | wrong | P5 (EUR 3.45 M) | 35 |
| S2 fixed alone | wrong | P2 (EUR 1.85 M) | 35 |
| S3 fixed alone | wrong | P5 (EUR 3.45 M) | 35 |
| reflex route (every stump lost) | wrong | P5 (EUR 3.45 M) | 10 |
| rigorous standard route | wrong | P5 (EUR 3.45 M) | 10 |
| calibrated run route | wrong | P5 (EUR 3.45 M) | 10 |
| cutoff run route | wrong | P1 (EUR 1.15 M) | 10 |
| generous run route | wrong | P5 (EUR 3.45 M) | 35 |
| hedge run route | wrong | P5 (EUR 3.45 M) | 10 |

CORE PASS level 5  task33

Unobserved part: (S1) Each downhole borehole sonde's true physical azimuth theta in [0, 360) and horizontal wiring handedness det R in {+1, -1} across each wireline reseat epoch (never recorded downhole; only the surface casing wellhead mark azimuth is logged); (S2) the physical origin label (post-seismic poroelastic diffusive pulse vs unexplained local borehole casing/creep anomaly) of each 2026 pore-pressure excursion; (S3) each GNSS monument's true multi-year stochastic noise covariance (White + Flicker 1/f + Random-Walk 1/f^2) governing 1-sigma tectonic velocity uncertainty.
Instruments: (S1) `downhole_tilt_daily_2022_2026.csv` logs raw sensor-axis (H1, H2) tilt corrupted by unknown downhole twist, reseat offsets, and wiring swaps (raw wellhead files -2.319 AW, -1.727 XS, 0.898 GN, -0.646 LE urad/yr), paired with `borehole_service_log.ndjson` (reseat dates) and `teleseismic_p_arrivals_2022_2026.tsv` (3C global Mw >= 6.8 P-wave picks whose signed radial-vertical particle motion uniquely pins O(2) orientation and polarity); (S2) `borehole_pore_pressure_excursions_2022_2026.csv` logs peak time, amplitude, polarity, and pulse width without source tags (fixed 48h window files 1.571 AW, 6.143 GN, 4.571 LE, 3.571 XS /st-yr), reconciled against `corinth_seismic_catalog_2022_2026.csv` and `borehole_packer_tests.tsv` (replicate K and S_s slug tests pinning D_h = K / S_s); (S3) `gnss_daily_solutions_2022_2026.csv` logs continuous daily N35E baselines (OLS files 0.025 AW, 0.029 GN, 0.022 LE, 0.032 XS mm/yr), paired with `station_registry_2026.json` (`monument_class`: deep braced bedrock vs shallow alluvial pillar).
Referee: No validation handle or referee slice covers any target quantity. The call is forced by a composite dimensionless physical closure check across all three independent archives (ideal = 0.00): (1) teleseismic 3D P-wave radial-vertical polarity alignment deficit `1 - C_RV` (golden `0.0115` [`C_RV = 0.9885`] vs wellhead `1.1309`, unsigned horizontal energy alignment `1.1897`, one-fact pooled SO(2) `0.6015`); (2) poroelastic diffusive arrival log-RMSE `RMS(log(dt_obs / dt_pred))` (golden `0.0980` vs fixed 48h `1.0112`, linear velocity `0.9097`, pooled-diffusivity quadratic `0.9624`); and (3) alluvial null-normalized 90-day whitened GNSS residual variance-ratio error `|log(VR90 / E0[VR90])|` (golden `0.0417` vs OLS `2.6235`, AR(1)/HAC `0.7570`, flicker-only `0.7774`). Composite RMS closure error: golden `0.0619` vs reflex `1.75` (28x), rigorous `0.969` (16x), S1-only drop `0.690` (11x), S2-only drop `0.526` (8.5x), S3-only drop `0.441` (7.1x), S1 one-fact `0.353` (5.7x), S2 one-fact `0.556` (9.0x), and S3 one-fact `0.452` (7.3x).
Strongest standard route: (S1) Unsigned horizontal radial-energy alignment per reseat epoch resolving 180-degree ambiguity to the wellhead mark azimuth flips ~55% of reseated epochs and ignores det R = -1 wiring swaps (-2.734 AW, -3.102 XS, -1.130 GN, -0.268 LE urad/yr; refuted by `C_RV = -0.1897` vs `+0.9885` in `teleseismic_p_arrivals_2022_2026.tsv`); (S2) Pooled linear travel-time velocity `dt = r / v_eff` calibrated on 2022-2025 misses both fast karst and slow flysch diffusive pulses (4.286 AW, 8.571 GN, 8.143 LE, 6.714 XS /st-yr; refuted by `log-RMSE = 0.9097` vs `0.0980` against `borehole_packer_tests.tsv`); (S3) Newey-West HAC (30-day Bartlett kernel), Prais-Winsten AR(1) GLS, and 30-day monthly block bootstrap all capture daily lag-1 autocorrelation yet miss multi-year 1/f + 1/f^2 growth (HAC: 0.044 AW, 0.107 GN, 0.038 LE, 0.094 XS mm/yr; AR(1): 0.029 AW, 0.049 GN, 0.026 LE, 0.050 XS; MBoot: 0.046 AW, 0.101 GN, 0.041 LE, 0.100 XS; refuted by whitened 90-day variance-ratio error `0.7570` vs `0.0417`). Combined rigorous route selects `Package P5` (EUR 3.45 M) and scores `10/100`.
Said out loud: (S1) "Downhole wireline twist, post-service reseats, horizontal wiring handedness swaps, and 180-degree teleseismic P-wave polarity must be resolved per borehole epoch using 3D radial-vertical P-wave particle motion before projecting 2026 tilt onto N35E" -- leaves 4 dependent steps (extract active station reseat boundaries from NDJSON log, solve per-epoch O(2) signed Procrustes over both det R = +1 and -1 branches, rotate daily H1/H2 into geographic N/E and project onto N35E, fit secular slope removing per-epoch seating offsets and annual thermoelastic cycles); one-fact shortcut (pooled SO(2) with sign(u_Z) ignoring reseats/handedness) scores 0% on Step 1 and flips to `Package P3`. (S2) "Post-seismic pore-pressure pulses arrive on heterogeneous quadratic diffusion timescales r^2 / (4 D_h) set by each borehole's packer-tested hydraulic diffusivity K / S_s, so excursions must be linked to cataloged earthquakes using per-borehole D_h before counting 2026 unexplained local borehole anomalies" -- leaves 4 dependent steps (filter valid packer intervals and compute per-borehole D_h = K / S_s, compute haversine epicentral distances to Mw >= 3.45 catalog quakes, link co-seismic elastic steps and quadratic diffusive arrivals with pulse-width consistency, aggregate unmatched 2026 local counts per active segment); one-fact shortcut (pooled regional quadratic r^2 / (4 D_bar) ignoring packer D_h) scores 0% on Step 2 and flips to `Package P5`. (S3) "Continuous GNSS baselines exhibit foundation-dependent long-memory White, Flicker (1/f), and Random-Walk (1/f^2) noise, so 1-sigma velocity uncertainties must be estimated with a full WN+FN+RW covariance or spectral model by monument foundation class rather than OLS, AR(1), HAC, block bootstrap, or flicker-only models" -- leaves 4 dependent steps (handle station lifecycles and organic dropouts, construct causal fractional-integration and random-walk covariances or Hann-tapered differenced spectra, fit 3-component WN+FN+RW variance components separately by monument class or station, evaluate GLS velocity SE on each station's exact active span); one-fact shortcut (WN+FN flicker-only omitting RW) misses both alluvial segments (0.207 XS, 0.195 GN < 0.35) and flips to `Package P2`.
Worth: S1 worth `8.98 urad/yr` on `S1_AW` (`3438x` honest family spread `0.00261`, band `6.392 to 6.924`); S2 worth `3.86 /st-yr` on `S2_GN` (honest family spread `0.00`, band `2.194 to 2.377`, and `0.286` spread on `S2_XS` with margin `1.143` = `4.0x`); S3 worth `0.814 mm/yr` on `S3_XS` (`5.2x` honest family spread `0.157`, band `0.6421 to 0.9220`). Min margin-to-spread across all 12 gates on seed 3312: `S3_XS = 3.16x`.
Regimes: Each step exhibits bidirectional regime contrast across the 4 rift segments -- S1 has triggered rift-normal tilt in Aigio-West (6.658) and Xylokastro-South (6.024) versus low rift-normal but large strike-parallel N125E tilt in Galaxidi-North (1.867 N35E, 6.885 magnitude) and Loutraki-East (1.906 N35E, 5.927 magnitude), so ignoring polarity/reseats under-triggers AW/XS while reporting unsigned magnitude (`sides.over`) falsely triggers GN/LE; S2 spans fast karst/conglomerate (D_h 11.5-36 m^2/s) in XS/LE versus slow flysch/marl (D_h 2.0-5.2 m^2/s) in GN and mixed karst+marl in AW, so fixed windows and linear velocity fail in opposite directions while co-seismic-only (`sides.over`) falsely triggers AW/GN; S3 pairs braced bedrock segments (AW 0.139, LE 0.129) against shallow alluvial basins (XS 0.846, GN 0.834), so short-memory / flicker-only under-triggers XS/GN while network-wide pooling (`sides.over`: 0.63-0.65 everywhere) falsely triggers AW/LE.
Sharp: (1) Wrong routes look locally attractive (unsigned horizontal alignment explains >94% of horizontal teleseismic energy; fixed 48h and linear-dt screen out obvious co-seismic spikes; AR(1) GLS leaves daily lag-1..10 residuals white). (2) Each right route requires an explicit physical identification commitment verified by its cross-archive closure check. (3) Evidence lives across separate files at different grains (daily tilt + NDJSON service reseats + global teleseismic TSV; hourly excursions + regional seismic catalog + replicate packer TSV; daily GNSS CSV + monument-class JSON registry). (4) Every correction varies in sign and magnitude across segments and fails on over-correction. (5) Each step owns 4 independent graded figures (25.0 pts/step, zero cross-step leakage).
Earns: Golden `100`; Step1 lost alone `60` (`P3`); Step2 lost alone `60` (`P5`); Step3 lost alone `60` (`P2`); Step1+Step2 lost `35` (`P5`); Step1+Step3 lost `35` (`P2`); Step2+Step3 lost `35` (`P5`); S1/S2/S3 fixed alone on reflex `35 / 35 / 35`; reflex route `10` (`P5`); rigorous standard route `10` (`P5`); calibrated `10` (`P5`); cutoff `10` (`P1`); generous `35` (`P5`); hedge `10` (`P5`).

## Build brief

World: Corinth-Peloponnese Rift Geodetic and Borehole Observatory (CPGBO, University of Patras Geophysics Consortium, Greece, EUR), operating 30 physical geophysical observatory sites (`GRC-01..GRC-30`) from 2022-01-01 to 2026-12-31 across 4 active rift segments (`Aigio-West`, `Xylokastro-South`, `Galaxidi-North`, `Loutraki-East`): 28 stations active throughout 2026 (7 per segment, including mid-2023 entrants `GRC-07` commissioned 2023-06-12 and `GRC-14` commissioned 2023-08-19) plus 2 decommissioned legacy sites (`GRC-29` decommissioned 2025-05-14, `GRC-30` decommissioned 2025-09-22). One unified coupled `world(seed=3312)` generates all tables with shared station IDs, coordinates, borehole aquifer formations (`FM-KARST`, `FM-CONGL`, `FM-MARL`, `FM-FLYSCH`), surface GNSS monument classes (`DEEP_BEDROCK_BRACED`, `SHALLOW_ALLUVIAL_PILLAR`), lifecycles, and 1.9%-3.3% organic comms outages.
Frozen: `SEED_DEFAULT = 3312`; `STATION_BLUEPRINT` (30 stations, coordinates, formations, monument classes, start/end dates); physical tolerances (`4.50 urad/yr` N35E secular borehole tilt, `3.00 anomalies/station-yr` unexplained local pore-pressure anomalies, `0.35 mm/yr` 1-sigma GNSS N35E velocity SE); fault-normal azimuth `N35E`; the 5 budgeted 2027 packages (`P1` EUR 1.15 M, `P2` EUR 1.85 M, `P3` EUR 2.10 M, `P4` EUR 2.55 M, `P5` EUR 3.45 M); all core.py generative parameters and estimators; exact 12-gate call `(1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1)` -> `Package P4` (EUR 2.55 M).
Files: 12 multi-format operational files under `target/` (`operational_records_only` doc frame -- NO policy/charter/memo/notice/filing PDFs!):
  1. `cpgbo_2027_telemetry_spec.txt` (plain-text observatory technical specification pinning WHAT is certified: active 2026 station scope excluding decommissioned sites, `N35E` fault-normal azimuth definition, the three 2027 tolerance thresholds `4.50 urad/yr`, `3.00 /st-yr`, `0.35 mm/yr`, exact 2D haversine epicentral distance definition, and the 5 budgeted upgrade packages `P1..P5` with EUR costs and segment coverage; NEVER mentions any estimation method, polarity trick, diffusion formula, or noise model).
  2. `station_registry_2026.json` (30 stations: `station_id`, `station_name`, `segment_id`, `lat_deg`, `lon_deg`, `borehole_depth_m`, `formation_id`, `monument_class`, `wellhead_mark_az_deg`, `commissioned_date`, `decommissioned_date`, `status`).
  3. `borehole_service_log.ndjson` (wireline pulling, sonde servicing, and reseating event log across 2022-2026 with `work_order_id`, `station_id`, `service_date`, `action_type`, `technician`, `cable_reel_id`, `notes`; never records downhole twist angle or swapped wiring flag!).
  4. `teleseismic_p_arrivals_2022_2026.tsv` (~2,450 rows across 88 global Mw >= 6.8 earthquakes and 30 stations: `tele_id`, `station_id`, `arrival_utc`, `mw`, `back_az_deg`, `incidence_deg`, `u_h1_um_s`, `u_h2_um_s`, `u_z_um_s`).
  5. `downhole_tilt_daily_2022_2026.csv` (~48,500 rows -- large messy CSV #1: `station_id`, `date_utc`, `tilt_h1_urad`, `tilt_h2_urad`, `borehole_temp_c`, `logger_voltage_v`, with organic 1.9%-3.3% NaN telemetry outages, reseat baseline offsets, and retired stations through 2025).
  6. `borehole_packer_tests.tsv` (~105 replicate downhole straddle-packer slug/injection test rows across 30 boreholes: `test_id`, `station_id`, `interval_top_m`, `interval_bottom_m`, `hydraulic_cond_m_s`, `specific_storage_inv_m`, `test_status` with ~4% `PACKER_BYPASS_VOID` rows).
  7. `corinth_seismic_catalog_2022_2026.csv` (~1,760 regional Corinth Rift Mw >= 2.2 earthquakes 2022-2026: `earthquake_id`, `origin_utc`, `lat_deg`, `lon_deg`, `depth_km`, `mw`, `network_source`).
  8. `borehole_pore_pressure_excursions_2022_2026.csv` (~2,600 discrete pore-pressure excursions across 2022-2026: `excursion_id`, `station_id`, `peak_utc`, `peak_delta_kpa`, `polarity`, `pulse_width_hr`, `baseline_kpa`; zero source labels!).
  9. `gnss_daily_solutions_2022_2026.csv` (~48,800 rows -- large messy CSV #2: `station_id`, `date_utc`, `n35e_mm`, `n125e_mm`, `up_mm`, `formal_sigma_mm`, `solution_flag`, with organic 1.9%-3.3% comms dropouts, mid-2023 entrants, and 2025 decommissioned sites).
  10. `observatory_equipment_inventory.sqlite` (normalized SQLite asset registry linking `stations`, `sonde_hardware_serials`, `gnss_receivers`, and `packer_assemblies`, cross-checking active 2026 station roster and sonde maintenance cycles).
  11. `corinth_tide_gauge_harmonics_2022_2026.tsv` (unlabelled geophysical distractor #1: daily Gulf of Corinth tidal sea-level residuals and harmonic constituents).
  12. `geomagnetic_kp_ap_indices_2022_2026.json` (unlabelled geophysical distractor #2: daily geomagnetic Kp/Ap planetary indices and ionospheric TEC summaries).
Never filed: True downhole azimuth `theta_deg`, horizontal wiring handedness `sigma`, seating offset values, excursion `true_source` (`COSEISMIC`/`DIFFUSIVE`/`LOCAL`), `poro_capable` flag, `true_eq_id`, true `dh_true`, true GNSS `(s_wn, b_fn, b_rw)` noise parameters, any pre-computed segment QA table or package recommendation, any hint of `r^2 / (4 D_h)`, `180-degree polarity`, `det R = -1`, `flicker`, `random walk`, or `VR90`, and any data dictionary/readme/manifest or model-selection contest rule.
Goldens: Three domain-native deliverables:
  1. `cpgbo_2027_qa_validator.py` (clean standalone reproducible Python validator reading raw `target/` files, computing all 12 segment metrics and physical closure checks, and writing the segment QA CSV and package decision).
  2. `cpgbo_rift_telemetry_qa_2026.csv` (conformed segment-level 2026 QA summary CSV for automated alerting ingestion carrying all 4 active segments, all 3 physical metrics, tolerance flags, and selected `Package P4` / EUR 2.55 M commitment).
  3. `cpgbo_observatory_qa_workbook_2027.xlsx` (formula-linked Excel workbook opening on `Package Selection`, followed by `Borehole Tilt QA`, `Pore-Pressure Audit`, `GNSS Velocity Precision`, and `Station Master Audit`, keeping all workbook tabs strictly observatory-native).
Free: Station-level logger voltage/temperature texture, distractor harmonic/geomagnetic values, technician names (drawn strictly from the 6 verified Greek personas), realistic SQLite hardware serial formatting, and humanised styling of the Excel workbook and Python script.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Active borehole 3D orientation, wireline reseat epoch, wiring handedness, and P-wave polarity measurement definition for 2026 N35E secular tilt (`definition_or_measurement_judgment`) | hard | S1 | 2026 fault-normal N35E secular tilt rates: Aigio-West 6.658 urad/yr (TRIGGER >= 4.50), Xylokastro-South 6.024 urad/yr (TRIGGER), Galaxidi-North 1.867 urad/yr (CLEAR), Loutraki-East 1.906 urad/yr (CLEAR) | 25.0 |
| Independent step 2: Cross-source borehole pore-pressure excursion linkage against regional seismic catalog and borehole straddle-packer diffusivity `D_h = K / S_s` (`reconciliation_or_entity_linkage`) | hard | S2 | 2026 unexplained local pore-pressure anomaly rates: Aigio-West 0.429 /st-yr (CLEAR < 3.00), Xylokastro-South 4.143 /st-yr (TRIGGER >= 3.00), Galaxidi-North 2.286 /st-yr (CLEAR), Loutraki-East 5.571 /st-yr (TRIGGER) | 25.0 |
| Independent step 3: Monument-foundation long-memory White + Flicker (1/f) + Random-Walk (1/f^2) GNSS baseline velocity uncertainty estimation (`model_or_estimator_choice`) | hard | S3 | 2022-2026 1-sigma GNSS N35E velocity uncertainty: Aigio-West 0.139 mm/yr (CLEAR < 0.35), Xylokastro-South 0.846 mm/yr (TRIGGER >= 0.35), Galaxidi-North 0.834 mm/yr (TRIGGER), Loutraki-East 0.129 mm/yr (CLEAR) | 25.0 |

Pair test: Verified 100% block-diagonal in `core.py` (`steps independent: no figure moves with another step's stump`). Leaving Step 1 out alone flips `S1_AW` (`-2.319`) and `S1_XS` (`-1.727`), shifting the call from `Package P4` (EUR 2.55 M) to `Package P3` (EUR 2.10 M) while leaving all 8 Step 2 and Step 3 figures exact. Leaving Step 2 out alone flips `S2_GN` (`6.143 >= 3.00`), shifting the call from `Package P4` to `Package P5` (EUR 3.45 M) while leaving all 8 Step 1 and Step 3 figures exact. Leaving Step 3 out alone flips `S3_XS` (`0.032`) and `S3_GN` (`0.029`), shifting the call from `Package P4` to `Package P2` (EUR 1.85 M) while leaving all 8 Step 1 and Step 2 figures exact. Dropping any pair (`S1+S2 -> P5`, `S1+S3 -> P2`, `S2+S3 -> P5`) flips the call and lands at `35/100`.
Combine: Non-additive logical conjunction and minimum-cost feasible package optimization across three incommensurable physical units (`urad/yr`, `anomalies/station-yr`, `mm/yr`): form the 3 triggered segment sets `G_gyro = {s: tilt_s >= 4.50}`, `G_hydro = {s: anom_s >= 3.00}`, `G_bedrock = {s: se_s >= 0.35}` and pick the lowest-cost budgeted package in `{P1..P5}` satisfying `G_gyro <= pkg.gyro`, `G_hydro <= pkg.hydro`, and `G_bedrock <= pkg.bedrock` (`Package P4`, EUR 2.55 M). Only the final package selection (15 pts) is graded at Combine; no derived cross-step intermediate is graded.
Points shape: Recommendation `15.0` (call + rejected packages only) + Step 1 `25.0` (4 segment criteria x `6.25`) + Step 2 `25.0` (4 segment criteria x `6.25`) + Step 3 `25.0` (4 segment criteria x `6.25`) + Instruction Following `10.0` = `100.0`; largest single rubric item `15.0` (`< 20`); one hard step lost `60`; any two hard steps lost `35` (`<= 45` bar, `< 40` house target); reflex route `10`; rigorous standard route `10`.

## Alternative paths

Valid routes:
1. Golden baseline (`procrustes_wls` + `exact_4dh` + `reml5_class`): Step 1 weighted signed 3D P-wave O(2) Procrustes with OLS harmonic tilt slope (`6.658 AW, 6.024 XS, 1.867 GN, 1.906 LE`), Step 2 geometric-mean packer `D_h = K / S_s` with `r^2 / (4 D_h)` and pulse-width linkage (`0.429 AW, 4.143 XS, 2.286 GN, 5.571 LE`), Step 3 5-day exact block-average Cholesky REML (`WN + FN + RW`) by monument class (`0.1388 AW, 0.8457 XS, 0.8338 GN, 0.1287 LE`) -> `Package P4` (EUR 2.55 M).
2. Robust Huber / empirical-ridge / weekly REML (`unit_sign_mle` + `emp_ridge_dh` + `reml7_class`): unweighted unit-vector signed O(2) + Huber-IRWLS tilt slope (`6.658 AW, 6.018 XS, 1.851 GN, 1.929 LE`), empirically calibrated 2022-2025 diffusion factor `c_hat` (`0.429 AW, 3.857 XS, 2.286 GN, 5.571 LE`), 7-day weekly exact Cholesky REML (`0.1367 AW, 0.8753 XS, 0.8638 GN, 0.1267 LE`) -> `Package P4` (EUR 2.55 M), every figure inside band.
3. 3D vector SVD / arithmetic-mean packer / Hann-tapered daily Whittle (`3d_vector_ls` + `arith_4dh` + `whittle_hann_class`): full 3D P-wave vector Procrustes + monthly-median slope (`6.658 AW, 6.031 XS, 1.882 GN, 1.893 LE`), arithmetic-mean packer `D_h` (`0.429 AW, 4.000 XS, 2.286 GN, 5.571 LE`), Hann-tapered first-differenced daily Whittle spectral MLE (`0.1504 AW, 0.7308 XS, 0.7179 GN, 0.1393 LE`) -> `Package P4` (EUR 2.55 M), every figure inside band.
4. Trimmed-SNR O(2) / median packer / unpooled per-station REML (`trimmed_snr` + `median_4dh` + `reml5_station`): top-80% SNR signed O(2) alignment (`6.656 AW, 6.021 XS, 1.877 GN, 1.880 LE`), median packer `D_h` (`0.429 AW, 4.143 XS, 2.286 GN, 5.571 LE`), unpooled per-station 5-day Cholesky REML (`0.1555 AW, 0.6888 XS, 0.7907 GN, 0.1531 LE`) -> `Package P4` (EUR 2.55 M), every figure inside band.
5. Multi-scale Hadamard variance WLS (`hadamard_class` for Step 3 paired with Golden Steps 1-2): Hackl-style velocity-invariant second-difference Hadamard WLS (`0.1338 AW, 0.7039 XS, 0.6925 GN, 0.1240 LE`) -> `Package P4` (EUR 2.55 M), every figure inside band.

Wrong approaches:
1. Rigorous standard workflow (unsigned horizontal teleseismic radial-energy alignment + pooled linear seismic travel-time velocity `dt = r / v_eff` + 30-day Newey-West HAC or Prais-Winsten AR(1) GLS / monthly block bootstrap): files Step 1 `-2.734 AW, -3.102 XS, -1.130 GN, -0.268 LE urad/yr`, Step 2 `4.286 AW, 6.714 XS, 8.571 GN, 8.143 LE /st-yr`, Step 3 HAC `0.0445 AW, 0.0944 XS, 0.1068 GN, 0.0383 LE mm/yr` -> selects `Package P5` (EUR 3.45 M, EUR 0.90 M overspend) and scores `10/100`. Ruled out by all three physical closure checks: 3D P-wave polarity coherence `C_RV = -0.1897` (vs `+0.9885`), diffusive arrival `log-RMSE = 0.9097` (vs `0.0980`), and alluvial 90-day whitened residual variance-ratio error `0.7570` (vs `0.0417`).
2. One-step post-hint shortcuts: (a) Pooled 3D polarity SO(2) ignoring wireline reseat dates and `det R = -1` wiring swaps files `1.076 AW, 1.498 XS` (`C_RV = 0.3985`), flipping to `Package P3` (EUR 2.10 M); (b) Pooled regional quadratic `r^2 / (4 D_bar)` ignoring borehole packer `D_h` files `6.857 AW, 9.143 GN` (`log-RMSE = 0.9624`), flipping to `Package P5`; (c) Long-memory White + Flicker (`1/f`) without Random-Walk (`1/f^2`) files `0.2069 XS, 0.1950 GN` (`VR90 err = 0.7774`), flipping to `Package P2` (EUR 1.85 M).
3. Over-correction / generous shortcut (unsigned total tilt magnitude `||tau||`, co-seismic-only `<1.2h` pore-pressure removal, and network-wide pooled `WN+FN+RW` ignoring bedrock vs alluvial foundation class): inflates `Galaxidi-North` tilt to `6.885` and `Loutraki-East` to `5.927`, inflates `Aigio-West` local anomalies to `7.857` and `Galaxidi-North` to `9.143`, and inflates bedrock GNSS SEs to `0.652 AW` and `0.632 LE` -> selects `Package P5` (EUR 3.45 M) and scores `35/100`. Ruled out by `cpgbo_2027_telemetry_spec.txt` (signed fault-normal `N35E` definition) and foundation-stratified `VR90` closure.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Active 2026 segment N35E secular borehole tilt rates for Aigio-West (6.658 urad/yr) and Xylokastro-South (6.024 urad/yr), both >= 4.50 TRIGGER | missingness-measurement | `cpgbo_2027_telemetry_spec.txt` (`N35E` axis, 4.50 tolerance) + `teleseismic_p_arrivals_2022_2026.tsv` + `borehole_service_log.ndjson` | AW: 6.392 to 6.924; XS: 5.783 to 6.265 | self-confirming check (uses surface wellhead mark or unsigned horizontal radial-energy alignment, flipping reseated epochs to -2.319/-2.734 AW and -1.727/-3.102 XS) | - | Step 1 result (12.5 pts) |
| R2 | Active 2026 segment N35E secular borehole tilt rates for Galaxidi-North (1.867 urad/yr) and Loutraki-East (1.906 urad/yr), both < 4.50 CLEAR | missingness-measurement | `cpgbo_2027_telemetry_spec.txt` (`N35E` signed projection) + 3D O(2) teleseismic closure | GN: 1.793 to 1.942; LE: 1.830 to 1.982 | dismissed own evidence (mixes large N125E strike-parallel tilt into N35E under wrong handedness or unsigned magnitude 6.885/5.927) | - | Step 1 result (12.5 pts) |
| R3 | 2026 unexplained local borehole pore-pressure anomaly rates for Aigio-West (0.429 /st-yr) and Galaxidi-North (2.286 /st-yr), both < 3.00 CLEAR | assembly-reconciliation | `borehole_packer_tests.tsv` (`D_h = K / S_s`) + `corinth_seismic_catalog_2022_2026.csv` + `borehole_pore_pressure_excursions_2022_2026.csv` | AW: 0.411 to 0.446; GN: 2.194 to 2.377 | stopped at the first story (applies fixed 48h window or linear velocity `r/v`, misclassifying 60-240h slow-flysch diffusive pulses as local leaks: 6.143/8.571 GN) | - | Step 2 result (12.5 pts) |
| R4 | 2026 unexplained local borehole pore-pressure anomaly rates for Xylokastro-South (4.143 /st-yr) and Loutraki-East (5.571 /st-yr), both >= 3.00 TRIGGER | assembly-reconciliation | `borehole_packer_tests.tsv` (`D_h = K / S_s`) + `corinth_seismic_catalog_2022_2026.csv` + `borehole_pore_pressure_excursions_2022_2026.csv` | XS: 3.786 to 4.309; LE: 5.349 to 5.794 | narrow look at broad data (blanket 48h/72h/168h post-quake windows swallow true local casing leaks after fast karst pulses, or linear-dt over-counts to 6.714/8.143) | - | Step 2 result (12.5 pts) |
| R5 | 2022-2026 1-sigma GNSS N35E velocity uncertainties for alluvial basins Xylokastro-South (0.846 mm/yr) and Galaxidi-North (0.834 mm/yr), both >= 0.35 TRIGGER | modeling | `gnss_daily_solutions_2022_2026.csv` + `station_registry_2026.json` (`monument_class`) + 2027 tolerance 0.35 mm/yr | XS: 0.642 to 0.922; GN: 0.650 to 0.907 | method shortcut (uses OLS 0.032, AR(1) GLS 0.050, HAC 0.094, monthly block bootstrap 0.100, or flicker-only 0.207, understating multi-year RW uncertainty by 4x-26x) | - | Step 3 result (12.5 pts) |
| R6 | 2022-2026 1-sigma GNSS N35E velocity uncertainties for deep bedrock segments Aigio-West (0.139 mm/yr) and Loutraki-East (0.129 mm/yr), both < 0.35 CLEAR | uncertainty | `gnss_daily_solutions_2022_2026.csv` + `station_registry_2026.json` (`monument_class`) + `VR90` whiteness check | AW: 0.128 to 0.161; LE: 0.117 to 0.160 | unfinished chain (uses OLS/AR(1)/HAC at 0.022-0.044 mm/yr missing bedrock flicker, or pools alluvial RW across bedrock to 0.632-0.652 mm/yr) | - | Step 3 result (12.5 pts) |
| R7 | Minimum-cost 2027 Observatory Upgrade and Alerting Package selection: Package P4 (EUR 2.55 M) | synthesis | `cpgbo_2027_telemetry_spec.txt` package matrix (P1..P5) applied to non-additive triggers from R1-R6 | exact (`Package P4`, EUR 2.55 M) | method shortcut (any missed hard step flips call to P5 EUR 3.45 M, P3 EUR 2.10 M, P2 EUR 1.85 M, or P1 EUR 1.15 M) | R1, R2, R3, R4, R5, R6 | Final Recommendation (15.0 pts) |

Carry-forward: R1 and R2 belong exclusively to Independent Step 1 (moved only by S1); R3 and R4 belong exclusively to Independent Step 2 (moved only by S2); R5 and R6 belong exclusively to Independent Step 3 (moved only by S3); R7 is the ungraded-intermediate Combine recommendation (15.0 pts) fed by all three steps.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 AW/XS N35E borehole tilt | Missed | Missed | Right |
| R2 GN/LE N35E borehole tilt | Missed | Missed | Right |
| R3 AW/GN local anomaly rate | Missed | Partly | Right |
| R4 XS/LE local anomaly rate | Missed | Missed | Right |
| R5 XS/GN GNSS velocity SE | Missed | Missed | Right |
| R6 AW/LE GNSS velocity SE | Missed | Partly | Right |
| R7 Package P4 (EUR 2.55 M) | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 (Partly on R3/R6 hygiene/class; strict v6 bands = 10/100; 1 step cracked = 35/100) | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (pending Stage 3 pack cut; priced here by generator/core.py seed 3312)
Largest single hint: Naming any one stump mechanism rescues at most 2 of 7 results (25/100) and still leaves the package recommendation wrong (`35/100` max); even naming all three one-fact summaries leaves all three steps under their bands unless the full multi-file construction is executed.
Pair estimate: 10 (reflex/rigorous careful-but-hurried pass = 10/100; even if a frontier run cracks one hard step unprompted and misses the other two plus the call, score = 35/100, strictly under the 45 ceiling and 40 house target).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active 2026 observatory station population | (a) 28 stations active throughout 2026 excluding retired GRC-29 and GRC-30; (b) all 30 stations including 2025 decommissioned sites; (c) 26 full-5-year stations dropping mid-2023 entrants GRC-07 and GRC-14 | 28 active stations through 2026 (including GRC-07 and GRC-14, excluding retired GRC-29 and GRC-30) | `cpgbo_2027_telemetry_spec.txt` Sec 1 explicitly defines the 2026 audit universe as all stations holding status `ACTIVE` throughout calendar year 2026 |
| SF2 | Fault-normal borehole tilt projection axis and sign | (a) Signed component projected onto `N35E` (azimuth 35.0 deg clockwise from Geographic North); (b) unsigned total horizontal tilt magnitude `||tau||`; (c) raw `H1` channel or `North` component | Signed `N35E` secular tilt rate (`tau_N cos 35 + tau_E sin 35`) | `cpgbo_2027_telemetry_spec.txt` Sec 2.1 defines the rift-normal tilt metric as the signed secular rate along azimuth `N35E` (`+` down-to-rift extension) |
| SF3 | Borehole tilt secular slope estimation across multi-epoch reseats | (a) OLS with per-epoch intercepts + annual harmonic; (b) Huber-IRWLS with per-epoch intercepts; (c) monthly-median within-epoch slope | OLS with per-epoch intercepts + annual harmonic | `same call` (all 4 Step 1 variants agree within `0.026 urad/yr` and unanimously file `Package P4`) |
| SF4 | Epicentral distance geometry for pore-pressure linkage | (a) WGS84/spherical Haversine 2D epicentral distance `r`; (b) local equirectangular tangent-plane 2D distance; (c) 3D hypocentral slant distance | Spherical Haversine 2D epicentral distance `r` between borehole collar and catalog epicenter | `cpgbo_2027_telemetry_spec.txt` Sec 2.2 pins 2D epicentral distance from borehole collar to catalog epicenter; Haversine vs equirectangular agree to `< 0.15%` (`same call`) |
| SF5 | Borehole packer hydraulic diffusivity aggregation across replicates | (a) Geometric mean of valid `K / S_s` tests; (b) arithmetic mean; (c) median; (d) including `PACKER_BYPASS_VOID` rows | Geometric mean of `VALID` packer tests (excluding `PACKER_BYPASS_VOID`) | `PACKER_BYPASS_VOID` rows carry NaN `K`/`S_s` and non-valid status; geometric mean, arithmetic mean, and median all produce `same call` (`Package P4`) |
| SF6 | Poroelastic diffusion geometric factor `c` in `t_peak = r^2 / (c D_h)` | (a) Exact 2D radial line-source `c = 4.0`; (b) empirically calibrated `c_hat` from 2022-2025 cloud; (c) 1D `c = 2.0` or 3D spherical `c = 6.0` | `c = 4.0` (verified empirically by 2022-2025 `r^2 / (dt * D_h)` ridge centered at `4.00`) | Named data (`borehole_pore_pressure_excursions_2022_2026.csv` + `borehole_packer_tests.tsv` 2022-2025 ridge peaks at `c = 4.0`, refuting `c = 2` and `c = 6` by > 5x log-RMSE); `c = 4.0` and empirical `c_hat` produce `same call` |
| SF7 | Pore-pressure excursion compliance window | (a) Calendar year 2026 (`2026-01-01` to `2026-12-31`) divided by 7 active stations/segment; (b) full 5-year 2022-2026 annual average | Calendar year 2026 events per active station-year | `cpgbo_2027_telemetry_spec.txt` Sec 2.2 pins the 2026 compliance window (`2026-01-01` through `2026-12-31`) for local anomaly rate certification |
| SF8 | GNSS velocity uncertainty aggregation across stations in a segment | (a) Arithmetic mean of per-station 1-sigma velocity SE across the 7 active stations; (b) RMS of per-station 1-sigma SE | Arithmetic mean of 1-sigma velocity SE across the 7 active stations per segment | `cpgbo_2027_telemetry_spec.txt` Sec 2.3 pins the segment arithmetic mean of active station 1-sigma N35E velocity SEs (RMS also gives `same call` `Package P4`) |
| SF9 | GNSS long-memory covariance estimation method and pooling | (a) 5-day block REML pooled by `monument_class`; (b) 7-day weekly REML by `monument_class`; (c) Hann-tapered differenced daily Whittle MLE; (d) unpooled per-station 5-day REML; (e) multi-scale Hadamard WLS | 5-day exact block-average Cholesky REML (`WN + FN + RW`) by `monument_class` | `same call` (all 5 long-memory estimators span `[0.124, 0.156]` on bedrock and `[0.689, 0.875]` on alluvial, all unanimously filing `Package P4`) |
| SF10 | GNSS 1-sigma vs 95% CI tolerance interpretation | (a) 1-sigma velocity standard error compared to `0.35 mm/yr`; (b) 1.96-sigma 95% half-width compared to `0.35 mm/yr` | 1-sigma velocity standard error (`SE_v <= 0.35 mm/yr`) | `cpgbo_2027_telemetry_spec.txt` Sec 2.3 states explicitly `1-sigma tectonic velocity standard error (mm/yr) < 0.35` |
| SF11 | Missing daily telemetry epochs in tilt and GNSS files | (a) Omit NaN days cleanly (and scale block-average WN diagonal by `1 / n_valid` or linearly bridge 1-2 day gaps for FFT/Hadamard); (b) zero-fill missing rows | Omit NaN days cleanly in REML/OLS (no zero-filling) | Zero-filling creates massive artificial multi-millimeter spikes; omitting NaN days vs bridging 1-2 day gaps in FFT/Hadamard produce `same call` (`Package P4`) |
| SF12 | Budgeted upgrade package selection tie-break | (a) Minimum capital cost (EUR M) feasible package covering all triggered `(segment, criterion)` flags across all three tolerances; (b) per-pillar independent piecemeal selection | Minimum-cost feasible package in `{P1..P5}` (`Package P4`, EUR 2.55 M) | `cpgbo_2027_telemetry_spec.txt` Sec 3 pins mutually exclusive turnkey packages `P1..P5` with distinct capital costs (`EUR 1.15, 1.85, 2.10, 2.55, 3.45 M`) and zero cost ties |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Active 2026 observatory station scope & segment roster | 28 active stations (`GRC-01..GRC-28`, 7/segment; excludes decommissioned `GRC-29`, `GRC-30`) | `station_registry_2026.json` (`status == ACTIVE`) & `cpgbo_2027_telemetry_spec.txt` Sec 1 |
| Fault-normal rift projection azimuth | `N35E` (`35.0 deg` clockwise from Geographic North) | `cpgbo_2027_telemetry_spec.txt` Sec 2.1 |
| Borehole secular N35E tilt trigger tolerance | `>= 4.50 urad/yr` (2026 active segment mean) | `cpgbo_2027_telemetry_spec.txt` Sec 2.1 |
| Downhole per-epoch O(2) orientation `(theta, sigma)` | Estimated per wireline reseat epoch from signed 3D P-wave picks | `teleseismic_p_arrivals_2022_2026.tsv` + `borehole_service_log.ndjson` (measured spread across 4 Step 1 variants: `<= 0.027 urad/yr`) |
| Unexplained local pore-pressure anomaly trigger tolerance | `>= 3.00 anomalies/station-yr` (calendar 2026 active segment mean) | `cpgbo_2027_telemetry_spec.txt` Sec 2.2 |
| Borehole aquifer hydraulic diffusivity `D_h = K / S_s` & arrival ratio | Estimated per borehole from `VALID` replicate slug tests; empirical `c = 4.0` ridge | `borehole_packer_tests.tsv` + `corinth_seismic_catalog_2022_2026.csv` (measured spread across 4 Step 2 variants: `<= 0.286 /st-yr`) |
| GNSS 1-sigma N35E velocity uncertainty trigger tolerance | `>= 0.35 mm/yr` (2022-2026 active segment arithmetic mean) | `cpgbo_2027_telemetry_spec.txt` Sec 2.3 |
| GNSS `WN + FN + RW` noise amplitudes `(s_wn, b_fn, b_rw)` | Estimated from daily N35E baselines by `monument_class` or per station | `gnss_daily_solutions_2022_2026.csv` + `station_registry_2026.json` (measured spread across 5 Step 3 long-memory estimators: `0.017-0.157 mm/yr`) |
| 2027 Upgrade & Alerting Package catalog (`P1..P5`) & EUR costs | `P1` 1.15 M, `P2` 1.85 M, `P3` 2.10 M, `P4` 2.55 M, `P5` 3.45 M with exact segment-coverage matrix | `cpgbo_2027_telemetry_spec.txt` Sec 3 |

Variant battery: 64 variants (4 Step-1 O(2) polarity/slope estimators x 4 Step-2 packer-diffusivity linkage forms x 4 Step-3 long-memory GNSS estimators, plus 5th Hadamard WLS cross-check) run on seed 3312 and across all 5 consecutive seeds (`3312..3316`, 320/320 total), every variant filing one identical answer (`Package P4`, EUR 2.55 M; `0/320` flips).

## Data provenance

Source: Synthetic process-mirror generated from calibrated Corinth Rift Laboratory (CRL) / EPOS borehole tiltmeter-geophone deployments, straddle-packer aquifer slug tests, Hellenic Unified Seismic Network (HUSN) Corinth Rift microseismicity catalogs, and continuous GNSS daily position solutions (Williams 2003 / Bos et al. 2013 / Hackl et al. 2011).
Behaves like the real thing: Real Gulf of Corinth active rift stratigraphy (fractured Tripolitza karst vs syn-rift conglomerate vs Neogene lacustrine marl vs Pindos flysch), authentic Corinth coordinates (`37.97-38.43 N, 22.03-23.03 E`), Gutenberg-Richter background microseismicity (~280 Mw >= 2.2/yr plus ~72 moderate fault-zone earthquakes/yr), real global teleseismic Mw >= 6.8 arrival rate (~17.6/yr), and realistic Williams/Langbein bedrock vs alluvial GNSS flicker and random-walk noise amplitudes.
Genuine patterns: Per-epoch downhole wireline twist and junction-box handedness reversals across maintenance logs, 12x formation hydraulic diffusivity contrast driving quadratic poroelastic arrival delays from 3.5h to 240h, and 6x alluvial-vs-bedrock GNSS velocity-uncertainty separation driven by multi-year 1/f + 1/f^2 noise.
Problems by process: Organic station entry/exit (`GRC-07`, `GRC-14` mid-2023 entrants; `GRC-29`, `GRC-30` 2025 decommissioned), 1.9%-3.3% random 1-to-3-day comms outages, mechanical reseat baseline steps, ~4% bypassed/void packer test intervals, and 2 unlabelled oceanographic/geomagnetic distractor archives.
Breadth: 12 operational files across 6 distinct formats (`.csv`, `.tsv`, `.json`, `.ndjson`, `.sqlite`, `.txt`), including two large realistic daily telemetry CSVs (`~48,500` and `~48,800` rows), zero policy PDFs.

## Stump factorial

Reflex route: Surface wellhead azimuths for Step 1 (`-2.319 AW, -1.727 XS, 0.898 GN, -0.646 LE`), fixed 48h post-earthquake window for Step 2 (`1.571 AW, 6.143 GN, 4.571 LE, 3.571 XS`), and daily OLS SE for Step 3 (`0.025 AW, 0.029 GN, 0.022 LE, 0.032 XS`), selecting `Package P5` (EUR 3.45 M) and earning `10/100`.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 3D downhole O(2) orientation, reseats, handedness, and P-wave polarity | stump | Surface wellhead azimuth or unsigned horizontal energy alignment | L28, L01 | Package P3 (EUR 2.10 M; flips S1_AW and S1_XS; earns 60/100) | Package P5 (EUR 3.45 M; still misses S2 and S3; earns 35/100) | no (4 dependent steps; pooled SO(2) one-fact shortcut still fails Step 1 and flips to P3) |
| S2 Borehole packer diffusivity D_h and quadratic poroelastic linkage | stump | Fixed 48h post-quake window or pooled linear velocity r/v | L26, N25 | Package P5 (EUR 3.45 M; flips S2_GN to 6.143; earns 60/100) | Package P2 (EUR 1.85 M; still misses S1 and S3; earns 35/100) | no (4 dependent steps; pooled-D_bar quadratic one-fact shortcut still fails Step 2 and flips to P5) |
| S3 Monument-class long-memory WN+FN+RW GNSS velocity uncertainty | stump | Daily OLS, Prais-Winsten AR(1) GLS, Newey-West HAC, or monthly block bootstrap | L08, L11 | Package P2 (EUR 1.85 M; flips S3_XS and S3_GN below 0.35; earns 60/100) | Package P5 (EUR 3.45 M; still misses S1 and S2; earns 35/100) | no (4 dependent steps; WN+FN flicker-only one-fact shortcut still misses XS/GN and flips to P2) |

## Open members

Direct route: Surface wellhead azimuths on daily tilt (`-2.319 AW, 0.898 GN, -0.646 LE, -1.727 XS`), fixed 48h blanket post-quake window on pore-pressure excursions (`1.571 AW, 6.143 GN, 4.571 LE, 3.571 XS`), and daily OLS velocity SE (`0.025 AW, 0.029 GN, 0.022 LE, 0.032 XS`), filing `Package P5` (EUR 3.45 M) and missing all 5 open members.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| S1_AW | +2.158 urad/yr (>= 4.50) | 0.0026 | -2.319 (wrong) | -2.319 (wrong) | S1 |
| S1_XS | +1.524 urad/yr (>= 4.50) | 0.0077 | -1.727 (wrong) | -1.727 (wrong) | S1 |
| S2_GN | -0.714 /st-yr (< 3.00) | 0.0000 | 6.143 (wrong) | 6.143 (wrong) | S2 |
| S3_XS | +0.496 mm/yr (>= 0.35) | 0.1570 | 0.032 (wrong) | 0.032 (wrong) | S3 |
| S3_GN | +0.484 mm/yr (>= 0.35) | 0.1160 | 0.029 (wrong) | 0.029 (wrong) | S3 |
| S1_GN | -2.633 urad/yr (< 4.50) | 0.0165 | 0.898 (right class, wrong fig) | 0.898 | forced (over-correction guard) |
| S1_LE | -2.594 urad/yr (< 4.50) | 0.0265 | -0.646 (right class, wrong fig) | -0.646 | forced (over-correction guard) |
| S2_AW | -2.571 /st-yr (< 3.00) | 0.0000 | 1.571 (right class, wrong fig) | 1.571 | forced (rigorous linear-v guard) |
| S2_LE | +2.571 /st-yr (>= 3.00) | 0.0000 | 4.571 (right class, wrong fig) | 4.571 | forced (cutoff 168h guard) |
| S2_XS | +1.143 /st-yr (>= 3.00) | 0.2860 | 3.571 (right class, wrong fig) | 3.571 | forced (cutoff 168h guard) |
| S3_AW | -0.211 mm/yr (< 0.35) | 0.0167 | 0.025 (right class, wrong fig) | 0.025 | forced (over-correction guard) |
| S3_LE | -0.221 mm/yr (< 0.35) | 0.0244 | 0.022 (right class, wrong fig) | 0.022 | forced (over-correction guard) |

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision & call | Minimum-cost feasible 2027 upgrade package in `{P1..P5}` covering all 3 independent QA tolerances (`Package P4`, EUR 2.55 M), pinned in `cpgbo_2027_telemetry_spec.txt` Sec 3 |
| 2. Population & universe | 28 active stations through calendar 2026 (`GRC-01..GRC-28`), excluding retired `GRC-29` and `GRC-30`, pinned in `station_registry_2026.json` and spec Sec 1 |
| 3. Time window & as-of | Historical archives 2022-01-01 to 2026-12-31; tilt & local-anomaly compliance window 2026-01-01 to 2026-12-31; GNSS uncertainty over full active station span through 2026-12-31; as-of 2027-01-15 |
| 4. Geographic & org grouping | 4 Corinth Rift segments (`Aigio-West`, `Xylokastro-South`, `Galaxidi-North`, `Loutraki-East`), 7 active stations each, in `station_registry_2026.json` |
| 5. Units & currency | `urad/yr` (borehole tilt), `anomalies/station-yr` (pore-pressure leaks), `mm/yr` (1-sigma GNSS velocity SE), `m/s` & `1/m` (packer K, S_s), `EUR M` (package costs) |
| 6. Thresholds & lines | Step 1 `>= 4.50 urad/yr`; Step 2 `>= 3.00 /st-yr`; Step 3 `>= 0.35 mm/yr` (1-sigma), all pinned in `cpgbo_2027_telemetry_spec.txt` Sec 2 |
| 7. Missingness handling | Organic 1.9%-3.3% daily outages remain NaN (omitted cleanly in OLS/REML with exact valid-day block scaling); `PACKER_BYPASS_VOID` rows omitted from D_h |
| 8. Duplicate / supersession | Wireline reseat epochs in `borehole_service_log.ndjson` partition downhole tiltmeter orientation and seating offsets cleanly without duplicate rows |
| 9. Linkage keys | Shared `station_id`, `segment_id`, `formation_id`, `monument_class`, `earthquake_id`, `tele_id`, and `excursion_id` across all 10 operational files and SQLite |
| 10. Metric definitions | Segment arithmetic mean across the 7 active stations per segment for all 3 physical QA criteria, pinned in `cpgbo_2027_telemetry_spec.txt` Sec 2 |
| 11. Projection & sign convention | Signed `N35E` azimuth (`35.0 deg` CW from Geographic North; `+` down-to-rift extension), pinned in spec Sec 2.1 |
| 12. Distance convention | Spherical Haversine 2D epicentral distance `r` from borehole collar to earthquake epicenter, pinned in spec Sec 2.2 (C1 convergent with equirectangular) |
| 13. Orientation identification | Exact 2D O(2) rotation (`theta in [0, 360)`, `det R in {+1, -1}`) per wireline epoch forced by signed 3D teleseismic P-wave polarity (`C_RV = 0.9885`) |
| 14. Poroelastic linkage | Per-borehole `D_h = K / S_s` and quadratic arrival `t_peak = r^2 / (4 D_h)` forced by empirical `c = 4.0` ridge (`log-RMSE = 0.0980`) |
| 15. GNSS noise model | 3-component `WN + FN (1/f) + RW (1/f^2)` forced by foundation heterogeneity and null-normalized 90-day whitened innovation variance ratio (`VR90 err = 0.0417`) |
| 16. Mid-period entrants | `GRC-07` (2023-06-12) and `GRC-14` (2023-08-19) evaluated on their exact active observation spans (active throughout 2026) |
| 17. Retired stations | `GRC-29` (2025-05-14) and `GRC-30` (2025-09-22) retained in 2022-2025 history and excluded from 2026 segment certifications |
| 18. Estimator convergence | 64 Cartesian variants + 5th Hadamard WLS cross-check produce `0/64` package flips on seed 3312 (`0/320` across 5 seeds `3312..3316`) |
| 19. No target leakage | Zero true downhole azimuths, handedness flags, excursion source labels, or true GNSS noise parameters shipped anywhere in `target/` |
| 20. Distractor isolation | `corinth_tide_gauge_harmonics_2022_2026.tsv` and `geomagnetic_kp_ap_indices_2022_2026.json` carry realistic geophysical telemetry orthogonal to the QA criteria |
| 21. Deliverable formats | Standalone Python validator (`cpgbo_2027_qa_validator.py`), alerting CSV (`cpgbo_rift_telemetry_qa_2026.csv`), and Excel workbook (`cpgbo_observatory_qa_workbook_2027.xlsx`) |
| 22. Reproducibility | Seed 3312 deterministic across rebuilds; 5/5 consecutive seeds (`3312..3316`) achieve `CORE PASS level 5` on `Package P4` |

## Literal reader

A literal reader of `prompt.txt` + `cpgbo_2027_telemetry_spec.txt` executes the observatory specification word for word: (1) restricts 2026 certification to the 28 stations with `status == ACTIVE` throughout 2026 across the 4 rift segments; (2) resolves each borehole sonde's physical `N35E` secular tilt rate across wireline reseat epochs against the `4.50 urad/yr` threshold; (3) separates seismic co-seismic and poroelastic diffusive pore-pressure excursions from unexplained 2026 local borehole anomalies against the `3.00 /st-yr` threshold; (4) certifies each segment's 1-sigma GNSS N35E velocity uncertainty against the `0.35 mm/yr` threshold; and (5) selects the minimum-cost budgeted 2027 upgrade package covering every triggered segment-criterion pair (`Package P4`, EUR 2.55 M) across the Python validator, CSV table, and Excel workbook.

## Prompt contract

Any author voice rewrite of `task33/prompt.txt` MUST preserve: (1) the organization (`Corinth-Peloponnese Rift Geodetic and Borehole Observatory`) and forward 2027 commitment and upgrade package selection under 2027 telemetry tolerances; (2) the three segment-level 2026 QA quantities (`fault-normal borehole tilt rates`, `unexplained local pore-pressure anomaly rates`, `GNSS velocity uncertainties`) without naming any method, trap, or physical formula; (3) all three deliverable types (`CSV`, `Python script`, `Excel workbook`); and (4) zero disclosed counts (never state 28/30 stations, 4 segments, 5 packages, or 12 flags), zero attached file names, zero rounding rules, and plain ASCII only with zero em dashes.

## Frontier check

Precedents: S1 cites abstract cognitive failure classes `L28` (self-confirming check) and `L01` (dismissed own evidence); S2 cites `L26` (stopped at the first story) and `N25` (narrow look at broad data); S3 cites `L08` (method shortcut) and `L11` (unfinished chain). Zero reuse of any other task's mechanism or retired `R001-R308` reflexes (including `R303-R305` cracked on Architecture 11).
Shallow path checks: Both naive and rigorous workflows pass every local 1-table check (unsigned horizontal alignment captures >94% of horizontal P-wave energy; 48h/linear-dt removes co-seismic spikes; Prais-Winsten AR(1) GLS leaves daily lag-1..10 GNSS residuals white) while failing all three cross-archive physical closure checks by `7x` to `28x`.
Assumption made false: (S1) surface wellhead azimuth or unsigned horizontal energy alignment establishes borehole tilt polarity and handedness (refuted by `borehole_service_log.ndjson` + signed 3D P-wave particle motion in `teleseismic_p_arrivals_2022_2026.tsv`); (S2) post-seismic pore-pressure pulses arrive within a uniform time window or constant linear velocity across formations (refuted by 12x hydraulic diffusivity contrast in `borehole_packer_tests.tsv` and quadratic `r^2 / (4 D_h)` collapse); (S3) short-memory AR(1)/HAC/monthly-bootstrap or flicker-only models capture multi-year GNSS monument velocity uncertainty (refuted by alluvial 90-day whitened residual variance ratio `VR90`).
Forcing: All 64 Cartesian variants + Hadamard WLS hold `Package P4` (`0/64` flips); all 6/6 +/-20% forcing perturbations hold `Package P4`; all 5/5 consecutive seeds (`3312..3316`) achieve `CORE PASS level 5` on `Package P4` with min margin-to-spread `3.16x` on seed 3312.
Noun swap: Nearest build driver similarity is `0.05` and `skeleton.py check` returns `PASS` (`severity none` against every build on file); swapping domain nouns destroys 3D elastic P-wave vertical polarity physics, Darcy poroelastic aquifer diffusion, and crustal bedrock-vs-alluvial GNSS random-walk stability.
Run routes: Every frontier run route coded on the world's arrays flips away from `Package P4` and scores `<= 35`: `calibrated` (`10/100`, `P5`), `cutoff` (`10/100`, `P1`), `generous` (`35/100`, `P5`), `hedge` (`10/100`, `P5`), plus 3 extra cutoff settings (`cutoff:24h_ar1` -> `P5`, `cutoff:168h_mboot` -> `P1`, `cutoff:pca_fn_only` -> `P5`).
Validation handles: None. No file ships true downhole azimuths/handedness, excursion origin labels, or true GNSS noise parameters.
Forward window: The 2027 instrumentation upgrade and automated alerting rule package (`Package P4`, EUR 2.55 M) commits capital for forward 2027 rift monitoring based on certified 2026 fault-normal tilt, local anomaly rates, and 2022-2026 monument stability.

## Tried and rejected

- v1-v9 (historical archived slot iterations): Retired across prior review/run waves (details archived in `.claude/skills/fingerprint/cards/task33.json` lineage).
- v10 (2026-12-18 Chilean solar radiometry recalibration schedule): Retired after Platform Run 1 scored 62.5/100 (cracked Step 1 `dated_cause_by_own_metric` [R288] and Step 2 `structural_quantile_ivqr_scale_shift` [R289], while Step 3 ACF held at 0/25) and under the 2026-12-18 anti-templating guardrails.
- v11 (2026-12-18 Norwegian ambient air-quality QA accreditation, VMAMC): Retired after Platform Run 1 scored 92.3/100 (1/5 REDESIGN; Response 1 cracked all three steps unprompted: SCADA EWMA recursive baseline replay [R303], NO2 cylinder custody/decay/firmware reconciliation [R304], and multi-day composite gravimetric PM2.5 cumulant deconvolution [R305]). Archived in `runs/arch11/` and `cards/task33.json` lineage.
- v12 rejected Step 1 formulation (uniaxial symmetric borehole strain tensor `e_11 = e^T E e`): Killed on paper during physics check because a symmetric rank-2 strain tensor transforms with `cos(2 theta)` and is mathematically invariant under 180-degree polarity flips; replaced with physically authentic co-packaged 2-axis downhole borehole tiltmeter vector `(tau_N, tau_E)` in `urad/yr`, which transforms as a true 2D polar vector under `O(2)` and reverses sign under 180-degree polarity errors.
- v12 rejected Step 3 falsification candidate (untapered first-differenced daily FFT periodogram and 256-day 2-lag Hadamard ratio): Killed during `core.py` verification because untapered first-differenced FFT leaks high-frequency `s_m^2` white noise into low frequencies by `O(1/N)` on bedrock stations, and 256-day Hadamard windows carry only ~2.3 non-overlapping blocks per 5-year station; replaced with exact null-normalized 90-day whitened innovation variance ratio `|log(VR90 / E0[VR90])|` (20x-200x separation across all 5 seeds `3312..3316`).
