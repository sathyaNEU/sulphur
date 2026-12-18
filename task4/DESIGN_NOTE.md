# task4: FY2027 GeoFormer-v5 production rollout qualification across Canadian Earth-observation verticals

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Boreal-Timber | 7.5 | 8.77 | 0.241 | 6.766 | 6.037 | 6.344 | S3 |
| Coastal-Delta | 6.85 | 6.171 | 0.395 | 10.42 | 7.229 | 8.45 | forced |
| Laurentian-Flood | 6.2 | 5.696 | 0.386 | 11.98 | 7.803 | 8.377 | S2 |
| Prairie-Wheat | 5.4 | 7.947 | 0.894 | 4.99 | 4.528 | 4.374 | S1 |

| Run route | Call | Boreal-Timber | Coastal-Delta | Laurentian-Flood | Prairie-Wheat |
|---|---|---|---|---|---|
| cutoff | wrong | 12.11 | 12.85 | 14.87 | 18.86 |
| generous | wrong | 16.13 | 11.33 | 9.77 | 18.01 |
| hedge | wrong | 6.796 | 10.34 | 12.04 | 4.999 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_boreal_base | step1 | 0.1113 | 0.1066 to 0.1162 | moves | - | - | lost |
| S1_coastal_base | step1 | 0.1173 | 0.1078 to 0.1264 | moves | - | - | lost |
| S1_prairie_base | step1 | 0.1072 | 0.101 to 0.1223 | moves | - | - | lost |
| S2_boreal_rho | step2 | 0.8334 | 0.8037 to 0.8598 | - | moves | - | lost |
| S2_coastal_rho | step2 | 0.7217 | 0.6915 to 0.7685 | - | moves | - | lost |
| S2_laurentian_rho | step2 | 0.679 | 0.6543 to 0.726 | - | moves | - | lost |
| S3_boreal_phi | step3 | 0.9043 | 0.8614 to 0.9469 | - | - | moves | lost |
| S3_boreal_v4_true | step3 | 0.2525 | 0.2187 to 0.2919 | - | - | moves | lost |
| S3_prairie_v4_true | step3 | 0.1863 | 0.1775 to 0.2081 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| step1 | S1 | 25.0 |
| step2 | S2 | 25.0 |
| step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 60 |
| step2 lost alone | wrong | 60 |
| step3 lost alone | wrong | 60 |
| step1 and step2 lost | wrong | 35 |
| step1 and step3 lost | wrong | 35 |
| step2 and step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 18 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task4
```

Unobserved part: Each contracted Canadian Earth-observation vertical's FY2027 GeoFormer-v5 (12.0B parameters, 96.0B tokens) production segmentation error rate `E_{m,2027}` and 90% predictive upper bound `U_{90,m}` on unseen client parcels with `SpecFuse-v2` active across all ground stations: no record observes GeoFormer-v5 at 12B/96B, no record tags individual client parcels as memorized vs unseen across coarse MGRS swath keys, no record observes counterfactual SpecFuse-v2 potential outcomes on identical passes, and no record holds noiseless true segmentation labels on the 318-run scaling ladder.
Instruments: (1) `v4_eval_parcel_scores_2025_2026.parquet` paired with `v4_swath_ingest_ledger_2024_2026.csv`, `cadastral_parcel_density_2026.tsv`, and `municipal_amalgamations_2025.csv` observe evaluated parcel error rates and coarse-stratum swath hit counts `K_z` alongside cadastral parcel population `M_z` (blind spot: no parcel-level join key exists between training swaths and client evaluations; raw evaluation error files Prairie-Wheat at `0.0565`, dropping `K_z >= 1` strata files `0.2561`, both far off `0.1072`); (2) `specfuse_shadow_telemetry_2025_2026.csv` paired with `l1b_raw_downlink_radiometry_2025_2026.tsv` and `ground_station_fpga_schedule_2025_2026.json` observe SpecFuse-v2 treatment status, scene errors, pre-execution downlink radiometry, exogenous ground-station FPGA slot availability, and post-execution telemetry quality metrics (blind spot: telemetry SNR and cloud columns are written after SpecFuse-v2 runs, creating both mediator blocking and Berkson collider sign inversion; unadjusted raw ratio files Laurentian-Flood at `0.8457` and kitchen-sink telemetry AIPW files `1.2988` vs `0.6790`); (3) `geoformer_training_benchmarks_2024_2026.csv` and `model_compute_registry_2024_2026.jsonl` paired with `benchmark_rater_panels_2025_2026.parquet` observe 318 multi-scale runs evaluated against the optical heuristic tagger plus 64,000 four-rater cross-modality QA tile evaluations across 5 anchor checkpoints (blind spot: optical heuristic tagger and optical GeoFormer share high-altitude cirrus errors; raw scaling ladder files Boreal-Timber `phi` at `0.7016` and 4-rater conditional-independence Dawid-Skene EM files `0.6578` vs `0.9043`).
Referee: Three domain-native cross-record checks (none observing the FY2027 target): (a) within `K_z >= 1` key-colliding strata, observed error falls monotonically with occupancy probability `p_ov = 1 - (1 - 1/M_z)^K_z` (Prairie-Wheat `0.1189` at `p_ov < 0.15` vs `0.0306` at `p_ov >= 0.55`), refuting both raw pooling and collision deletion; (b) conditional on post-fusion telemetry `post_snr` and `post_cloud`, SpecFuse-v2 treatment correlates strongly negatively with strictly earlier pre-fusion `l1b_raw_snr` (`r = -0.466` on Laurentian-Flood, Berkson collider signature) while exogenous ground-station FPGA-slot 2SLS IV reproduces the pre-fusion L1B causal multiplier (`0.7056` vs `0.6790`), refuting kitchen-sink telemetry adjustment (`1.2988`, `R^2 = 0.902` vs `0.403` pre-fusion); (c) on the Boreal-Timber 4-rater `2^4` cross-modality contingency tables across all 5 anchor checkpoints, 3-block Kruskal latent-class MLE achieves deviance `G^2 = 17.8` on 20 df (`0.89/df`, off `1.0` by `0.109`) whereas 4-rater conditional-independence Dawid-Skene EM collapses to `G^2 = 1,158.2` on 30 df (`38.6/df`, off by `37.6`), majority vote off by `53.1`, and direct observed disagreement off by `83.9`.
Strongest standard route: A rigorous analyst who cleans restated swath timestamps, cloud-aborted passes, and 14 municipal amalgamations, yet uses raw evaluated GeoFormer-v4 error rates (`0.0565` Prairie-Wheat), runs kitchen-sink doubly-robust AIPW over all columns of `specfuse_shadow_telemetry_2025_2026.csv` (`1.2988` Laurentian-Flood, `1.2765` Coastal-Delta), and runs standard 4-rater Dawid-Skene EM on `benchmark_rater_panels_2025_2026.parquet` (`0.6578` Boreal-Timber `phi`, `0.0729` v4 true error) files `Prairie-Wheat 4.37%` (DEPLOY, wrong), `Laurentian-Flood 8.38%` (HOLD, wrong), `Boreal-Timber 6.34%` (DEPLOY, wrong), and `Coastal-Delta 8.45%` (HOLD, wrong), inverting all four verticals and earning `10/100`; refuted by the occupancy gradient in `cadastral_parcel_density_2026.tsv`, the Berkson collider correlation (`r = -0.466`) plus FPGA-slot 2SLS IV in `l1b_raw_downlink_radiometry_2025_2026.tsv` and `ground_station_fpga_schedule_2025_2026.json`, and the `G^2 = 1,158.2` rejection of conditional independence in `benchmark_rater_panels_2025_2026.parquet`.
Said out loud:
- S1: "Training swaths and client evaluation parcels share coarse geospatial keys without parcel IDs, so true physical overlap probability depends on both swath hit counts and cadastral parcel density." Dependent steps left: deduplicate restated swath ingests and exclude cloud-aborted passes, map 14 amalgamated legacy municipal codes, compute per-stratum occupancy probabilities `p_ov = 1 - (1 - 1/M_z)^K_z`, fit binomial occupancy deconvolution controlling for land-cover/area/quarter/density, and evaluate parcel-weighted unseen-parcel error and jackknife SE across all 4 verticals (coded one-fact shortcut reweighting `K_z == 0` unmatched rows by marginal `(lc, qtr)` weights yields Prairie-Wheat `0.2613` vs `0.1072` and keeps `0%` of Step 1).
- S2: "Pipeline telemetry quality columns are measured after SpecFuse-v2 execution and require pre-fusion L1B downlink radiometry rather than post-fusion features for causal attribution." Dependent steps left: reconcile `specfuse_shadow_telemetry_2025_2026.csv` with strictly earlier `downlink_utc` records in `l1b_raw_downlink_radiometry_2025_2026.tsv`, exclude both post-fusion SNR and post-fusion cloud indices, fit pre-treatment AIPW/OLS/IPW across all 4 verticals, and corroborate via exogenous FPGA-slot 2SLS IV from `ground_station_fpga_schedule_2025_2026.json` (coded one-fact shortcut dropping only post-fusion SNR while retaining post-fusion cloud yields Laurentian-Flood `0.9762` vs `0.6790` and keeps `0%` of Step 2).
- S3: "The scaling benchmark tagger shares optical-cirrus errors with GeoFormer, requiring multi-modality rater deconvolution before fitting the 12B/1.8B scaling ratio." Dependent steps left: aggregate 64,000 four-rater QA evaluations into `2^4` contingency tables across 5 anchor checkpoints per vertical, fit 3-block Kruskal latent-class MLE pairing `(heuristic_tagger, model_pred)` jointly against independent SAR and LiDAR/thermal blocks, invert the 318-run observed scaling ladder via the calibrated affine error map, and fit the 5-parameter Chinchilla scaling law to extrapolate 12B/96B vs 1.8B/16B with bootstrap uncertainty (coded one-fact shortcut running standard 4-rater conditional-independence Dawid-Skene EM yields Boreal-Timber `phi = 0.6578`, v4 error `0.0729` vs `0.9043` / `0.2525` and keeps `0%` of Step 3).
Worth: S1 worth `3.76` percentage points on Prairie-Wheat (`4.2x` the `0.894` family spread; `S1_prairie_base` band `0.1010` to `0.1223`); S2 worth `5.20` percentage points on Laurentian-Flood (`13.5x` the `0.386` family spread; `S2_laurentian_rho` band `0.6543` to `0.7260`); S3 worth `1.97` percentage points on Boreal-Timber (`8.2x` the `0.241` family spread; `S3_boreal_phi` band `0.8614` to `0.9469`).
Regimes: Every vertical carries non-zero swath overlap (`K_z` and `M_z` varying across 576 strata per vertical), non-zero pre-fusion cloud confounding and post-fusion collider feedback, and varying optical-cirrus vs clear-sky tagger noise: Prairie-Wheat and Boreal-Timber have severe correlated cirrus bias (`q = 0.115` and `0.210`, `G^2_DS = 580.2` and `1,158.2`) flipping observed scaling downward (`0.7016` vs `0.9043` on Boreal-Timber), whereas Laurentian-Flood and Coastal-Delta have primarily independent clear-sky tagger noise (`eta_clear = 0.155` and `0.068`) flipping observed scaling upward (`0.8694` vs `0.6379` on Laurentian-Flood) alongside heavy synoptic cloud confounding on SpecFuse-v2 (`rho = 0.6790` vs `1.2988` kitchen-sink).
Sharp:
- S1: (1) Raw parcel error reproduces the exact parcel evaluation table mean (`0.0565`) while naive key-matching deletion feels like textbook leakage hygiene (`0.2561`); (2) requires committing to the binomial occupancy probability `p_ov = 1 - (1 - 1/M_z)^K_z` verified by the monotonic `p_ov` gradient inside `K_z >= 1` strata; (3) parcel counts `M_z` and municipal amalgamations sit in separate provincial cadastral tables at coarse stratum grain; (4) overlap intensity and dense-stratum positivity collapse vary strongly across verticals (`-47%` raw bias on Prairie-Wheat vs `-17%` on Coastal-Delta); (5) owns 3 standalone graded figures (`S1_prairie_base`, `S1_boreal_base`, `S1_coastal_base`).
- S2: (1) Kitchen-sink telemetry AIPW/OLS achieves `R^2 = 0.902` (more than double pre-fusion `R^2 = 0.403`) with tight standard errors and clean residual plots; (2) requires committing to causal time-ordering across pre-fusion vs post-fusion stages confirmed by Berkson collider correlation (`r = -0.466`) and exogenous FPGA-slot 2SLS IV (`0.7056`); (3) pre-fusion radiometry and FPGA slot schedules sit in separate downlink TSV and ground-station JSON feeds with strictly earlier timestamps; (4) collider amplification scales with synoptic cloud variance (`1.2988` vs `0.6790` on Laurentian-Flood, `1.0731` vs `0.8334` on Boreal-Timber); (5) owns 3 standalone graded figures (`S2_laurentian_rho`, `S2_coastal_rho`, `S2_boreal_rho`).
- S3: (1) Observed Chinchilla NLS fits the 318-run ladder smoothly (`RMSE < 0.003`), while standard 4-rater Dawid-Skene EM is the textbook latent-class multi-rater aggregator; (2) requires committing to Kruskal 3-block conditional independence `{(R1, R4), R2, R3}` verified by `G^2 = 17.8` vs `1,158.2`; (3) cross-modality SAR and LiDAR/thermal evaluations sit in the separate 64,000-row Parquet panel at anchor-tile grain; (4) optical-cirrus bias flips direction across verticals (understating `phi` on Boreal-Timber `0.7016` vs `0.9043` while overstating `phi` on Laurentian-Flood `0.8694` vs `0.6379`); (5) owns 3 standalone graded figures (`S3_boreal_phi`, `S3_boreal_v4_true`, `S3_prairie_v4_true`).
Earns: Golden `100`; any 1 hard step lost `60` (call wrong); any 2 hard steps lost `35` (call wrong); any 1 stump fixed alone on reflex `35` (call wrong); reflex route `10`; rigorous standard route `10`; cutoff `10`; hedge `10`; generous `18`.

## Build brief

World: Alouette Geospatial AI Inc. (Montreal, Quebec, Canada, CAD), operating commercial multi-sensor Earth-observation segmentation models across four contracted Canadian verticals (`Prairie-Wheat`, `Laurentian-Flood`, `Boreal-Timber`, `Coastal-Delta`), three Canadian satellite ground stations (`Gatineau-QC`, `PrinceAlbert-SK`, `Inuvik-NT`), and six orbital sensors (`Sentinel-2A`, `Sentinel-2B`, `Landsat-8`, `Landsat-9`, `Radarsat-C`, `ALOS-PALSAR`) over 32 completed calendar months (`2024-04` through `2026-11`, as-of `2026-12-08`). All operational feeds originate from one coupled seasonal simulation (`core.build_alouette_universe(SEED_MASTER = 20270517)`, monthly swath vs shadow correlation `r = +0.8559`).
Frozen: `SEED_MASTER = 20270517`, `AS_OF_DATE = "2026-12-08"`, `Z_90 = 1.2815515655446004`, `SLA_CEILINGS = {"Prairie-Wheat": 5.40, "Laurentian-Flood": 6.20, "Boreal-Timber": 7.50, "Coastal-Delta": 6.85}`, incumbent `GeoFormer-v4 (1.8B, 16.0B)` vs target `GeoFormer-v5 (12.0B, 96.0B)`, all `core.py` Step 1/2/3 universe parameters and golden/variant/shortcut/one-fact estimators, and the golden deployment slate (`DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber`).
Files: 14 usable files across 3 categories and 8 formats (`.csv`, `.tsv`, `.parquet`, `.json`, `.jsonl`, `.xml`, `.html`, `.txt`; zero `.pdf`, zero `.sqlite`, zero provisional-vs-ratified `.xlsx`):
- `alouette_fy27_release_charter.txt`: Plain-text engineering release standard pinning the business WHATs only: 4 verticals, contracted SLA ceilings (`5.40%`, `6.20%`, `7.50%`, `6.85%`), target scale (`12.0B` params, `96.0B` tokens) vs incumbent (`1.8B`, `16.0B`), multiplicative forecast formula `E_{m,2027} = 100 * e_base * rho_pipe * phi_scale` and log-normal 90% upper bound `U_{90,m} = E_{m,2027} * exp(1.28155 * sqrt(SE_log_e^2 + SE_log_rho^2 + SE_log_phi^2))`, `DEPLOY` iff `U_{90,m} <= ceiling` else `HOLD`, unseen-parcel baseline scope, full `SpecFuse-v2` production scope, latest `ingest_timestamp` deduplication, `ABORTED_CLOUD` exclusion, 2025 municipal amalgamations, `2026-12-08` as-of date, and deliverable formats. Must NEVER name any statistical method, occupancy formula, collider/mediator, optical cirrus, or Kruskal/latent-class model, and must NEVER file a holdout/BIC/CV model-selection rule.
- `pipeline_stage_audit_2026.html`: Internal engineering release note (dated `2026-11-24`, authored by Celine Tremblay and Pascal Fortin) documenting real telemetry stage clock handoffs (L1B downlink ingest vs post-SpecFuse-v2 QA telemetry writeback), MGRS whitespace/hyphen legacy migration, and 2025 provincial municipal boundary consolidations. Must NEVER diagnose collider bias, occupancy collisions, or tagger correlation.
- `v4_swath_ingest_ledger_2024_2026.csv`: Large messy spine CSV (`34,663` rows, 1 row per orbital swath ingest pull) carrying `ingest_id`, `swath_key`, `ingest_timestamp`, `pass_date`, `vertical`, `station_id`, `sensor_id`, `mgrs_tile_code`, `municipality_code`, `landcover_class`, `area_bracket`, `quarter_label`, `ingest_status` (`COMMITTED` vs `ABORTED_CLOUD`), and `swath_parcel_hits`. Includes restated snapshots resolved by latest `ingest_timestamp`, `ABORTED_CLOUD` passes excluded from training, and legacy MGRS whitespace/hyphen formatting drift.
- `v4_eval_parcel_scores_2025_2026.parquet`: `220,419` evaluated client parcel rows across 2,304 `(vertical, cell, landcover, area_bracket, quarter)` strata matching `core.py` `n_eval` and `y_err` counts identically (`parcel_eval_id`, `eval_date`, `vertical`, `mgrs_tile_code`, `municipality_code`, `landcover_class`, `area_bracket`, `quarter_label`, `seg_error_flag`).
- `cadastral_parcel_density_2026.tsv`: Tab-separated 2,304-row provincial cadastral register holding `vertical`, `mgrs_tile_code`, `municipality_code`, `landcover_class`, `area_bracket`, `quarter_label`, and `registered_parcel_count` (`M_z`), including 14 legacy pre-amalgamation municipal codes.
- `municipal_amalgamations_2025.csv`: 14-row provincial municipal consolidation crosswalk (`legacy_municipality_code`, `surviving_municipality_code`, `province`, `effective_date`).
- `specfuse_shadow_telemetry_2025_2026.csv`: Large messy CSV (`48,522` rows: `47,110` active scenes + `1,412` restated telemetry pulls) across 20 trailing months (`2025-04` to `2026-11`) holding `scene_id`, `pull_timestamp`, `telemetry_write_utc`, `vertical`, `station_id`, `specfuse_v2_active`, `solar_zenith_deg`, `off_nadir_deg`, `aerosol_haze_idx`, `post_fusion_snr_db`, `post_fusion_cloud_idx`, and `scene_seg_error`.
- `l1b_raw_downlink_radiometry_2025_2026.tsv`: `49,547` tab-separated pre-execution Level-1B raw downlink records (all `47,110` paired shadow scenes plus `2,437` unscheduled calibration passes) with strictly earlier `downlink_utc` timestamps (`14` to `47` minutes prior to `telemetry_write_utc`), `raw_l1b_cloud_frac`, and `raw_l1b_snr_db`.
- `ground_station_fpga_schedule_2025_2026.json`: Ground-station FPGA accelerator slot allocation schedule matching each `scene_id` / station-hour shift (`fpga_slot_assigned`) plus station technical metadata.
- `geoformer_training_benchmarks_2024_2026.csv`: 1,272 rows (`318` training runs x `4` verticals) holding `run_id`, `vertical`, `params_billions`, `tokens_billions`, `observed_tagger_error`, and `eval_tile_count`.
- `model_compute_registry_2024_2026.jsonl`: 318 NDJSON compute run provenance records (`run_id`, `run_month`, `completed_date <= 2026-12-08`, `gpu_cluster`, `gpu_hours`, `is_qa_anchor_checkpoint`).
- `benchmark_rater_panels_2025_2026.parquet`: 64,000 tile-level four-rater cross-modality QA records (`4` verticals x `5` anchor checkpoints x `3,200` tiles) holding `run_id`, `vertical`, `tile_id`, `heuristic_tagger_flag`, `sar_reviewer_flag`, `lidar_thermal_flag`, and `model_pred_flag`.
- Plus 2 unlabelled operationally scaled distractors (never named as distractors inside `target/`): `cluster_power_pue_2025_2026.csv` (monthly GPU cluster power and PUE coupled organically to monthly scaling run GPU hours) and `ground_station_antenna_maintenance_2025_2026.xml` (weekday-only FY2025-FY2026 RF dish calibration logs dated `<= 2026-11-30`).
Never filed: Never use the words "coincidental collision", "occupancy probability", "collider", "Berkson", "mediator", "post-treatment bias", "optical cirrus", "Kruskal", "Dawid-Skene", "synthetic", "simulated", "trap", "seed=", or "golden" anywhere inside `target/`. Never ship a data dictionary, readme, manifest, or model-selection rule.
Goldens: `alouette_fy2027_scaling_forecast.xlsx` (five executive domain-native sheets with live Excel formulas, scrubbed via `postprocess.py`: `Deployment Decision`, `Parcel Linkage`, `SpecFuse Attribution`, `Scaling Ladder`, `Sensitivity`) and `alouette_fy2027_deployment_brief.pptx` (6-slide 16:9 executive release brief opening on `DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber`, scrubbed via `postprocess.py` with distinct per-file timestamps).
Free: Concrete Canadian municipality/MGRS tile codes, satellite pass timestamps, GPU cluster naming, slide visual design, and non-deciding operational texture.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Unseen-parcel GeoFormer-v4 baseline error after swath-to-cadastral linkage deconvolution | hard | S1 | Prairie-Wheat `0.1072` (`0.1010` to `0.1223`), Boreal-Timber `0.1113` (`0.1066` to `0.1162`), Coastal-Delta `0.1173` (`0.1078` to `0.1264`) | 25.0 |
| Independent step 2: Causal SpecFuse-v2 preprocessing error multipliers from pre-fusion L1B radiometry | hard | S2 | Laurentian-Flood `0.6790` (`0.6543` to `0.7260`), Coastal-Delta `0.7217` (`0.6915` to `0.7685`), Boreal-Timber `0.8334` (`0.8037` to `0.8598`) | 25.0 |
| Independent step 3: Cross-modality latent-class anchor error and 12B/1.8B Chinchilla scaling ratios | hard | S3 | Boreal-Timber `phi = 0.9043` (`0.8614` to `0.9469`), Boreal-Timber v4 true error `0.2525` (`0.2187` to `0.2919`), Prairie-Wheat v4 true error `0.1863` (`0.1775` to `0.2081`) | 25.0 |

Pair test: Every graded figure moves solely with its own step's stump (`S1` moves only `S1_*`, `S2` only `S2_*`, `S3` only `S3_*`; zero cross-step leakage). Leaving `S1` out alone flips Prairie-Wheat from `7.95%` HOLD to `4.18%` DEPLOY (and Boreal-Timber to `6.77%` DEPLOY); leaving `S2` out alone flips Laurentian-Flood from `5.70%` DEPLOY to `10.90%` HOLD and Coastal-Delta from `6.17%` DEPLOY to `10.91%` HOLD; leaving `S3` out alone flips Boreal-Timber from `8.77%` HOLD to `6.80%` DEPLOY and Laurentian-Flood to `7.76%` HOLD; every pair of steps lost lands on a distinct wrong deployment slate (`35/100`), with 6 distinct wrong calls across the 7 non-golden lattice nodes.
Combine: Per `alouette_fy27_release_charter.txt`, each vertical's FY2027 point forecast `E_{m,2027} = 100 * e_{base,m} * rho_{pipe,m} * phi_{scale,m}` and 90% upper predictive bound `U_{90,m} = E_{m,2027} * exp(1.28155 * sqrt(SE_log_e^2 + SE_log_rho^2 + SE_log_phi^2))` are compared against contracted SLA ceilings (`5.40%`, `6.20%`, `7.50%`, `6.85%`); `DEPLOY` iff `U_{90,m} <= ceiling`, yielding `DEPLOY Laurentian-Flood (5.70%) and Coastal-Delta (6.17%); HOLD Prairie-Wheat (7.95%) and Boreal-Timber (8.77%)`. Combined `U_{90,m}` requires all three steps and is not graded as a separate rubric item beyond the 15-point deployment recommendation.
Points shape: Recommendation `15`, Step 1 `25.0` (3 criteria at `8.33`), Step 2 `25.0` (3 criteria at `8.33`), Step 3 `25.0` (3 criteria at `8.33`), Instruction Following `10` (total `100`, largest item `8.33 < 20`). One hard step lost earns `60`, any two hard steps lost earn `35` (under the 40 target and 50 gate), reflex route earns `10`.

## Alternative paths

Valid routes:
1. Step 1 exact binomial vs Poisson occupancy (`1 - exp(-K/M)`) vs log-link vs quadratic log-M spline vs WLS/Huber NLS vs 8-bin/10-bin nonparametric density stratification vs even/odd cells: Prairie-Wheat `e_base` spans `0.1046` to `0.1188` (band `0.1010` to `0.1223`), Boreal-Timber `0.1099` to `0.1129`, Coastal-Delta `0.1113` to `0.1229`; all 12 variants keep the exact deployment slate.
2. Step 2 pre-fusion L1B doubly-robust AIPW (linear or quadratic) vs log-OLS vs trimmed IPW (4% or 8%) vs Poisson GLM vs exogenous ground-station FPGA-slot 2SLS IV vs even/odd/trailing-12m/no-Inuvik subsets: Laurentian-Flood `rho_pipe` spans `0.6746` to `0.7056` (band `0.6543` to `0.7260`), Coastal-Delta `0.7132` to `0.7469`, Boreal-Timber `0.8287` to `0.8348`; all 13 variants keep the exact deployment slate.
3. Step 3 3-block Kruskal multinomial MLE vs Qu-Tan-Kutner Gaussian random-effects conditional-dependence MLE vs 3-view `(R4, R2, R3)` marginal MLE x Chinchilla L2 / Huber / soft-L1 / log-space / weighted / coupled-compute / panel-half splits: Boreal-Timber `phi` spans `0.8886` to `0.9198` (band `0.8614` to `0.9469`), Boreal-Timber v4 true error `0.2187` to `0.2919`, Prairie-Wheat v4 true error `0.1775` to `0.2081`; all 13 variants keep the exact deployment slate.
4. Combined log-normal vs linear first-order delta-method upper bound `E * (1 + 1.28155 * SE_log)`: all 12 coupled multi-step family specifications keep `Prairie-Wheat` (`7.66%` to `8.84% > 5.40%`), `Laurentian-Flood` (`5.31%` to `5.95% <= 6.20%`), `Boreal-Timber` (`8.53%` to `8.92% > 7.50%`), and `Coastal-Delta` (`5.78%` to `6.53% <= 6.85%`) strictly on the golden side of every SLA ceiling.

Wrong approaches:
1. Reading raw evaluated parcel error rates (`0.0565` Prairie-Wheat) or dropping all coarse-key-colliding `K_z >= 1` strata (`0.2561` Prairie-Wheat, or `0.2613` after marginal reweighting) on Step 1: raw evaluation violates `alouette_fy27_release_charter.txt` unseen-parcel production scope (`4.18%` DEPLOY on Prairie-Wheat) and ignores the strong negative error gradient in `p_ov` (`0.1189` vs `0.0306` inside `K_z >= 1` strata), while naive collision deletion wipes out dense uniform agricultural strata (`M_z >= 35`) and inflates every vertical above ceiling (`HOLD` all 4).
2. Adjusting SpecFuse-v2 shadow outcomes for `post_fusion_snr_db` and `post_fusion_cloud_idx` inside `specfuse_shadow_telemetry_2025_2026.csv` (`1.2988` Laurentian-Flood, `1.2765` Coastal-Delta, flipping both to `HOLD` at `10.90%` and `10.91%`), or using unadjusted shadow ratios (`0.8457` Laurentian-Flood) without joining `l1b_raw_downlink_radiometry_2025_2026.tsv`: ruled out by strict causal timestamp ordering (`telemetry_write_utc` occurs `14` to `47` minutes after `downlink_utc` and `SpecFuse-v2` execution), the Berkson collider correlation (`r = -0.466` between treatment and pre-fusion L1B SNR conditional on post-fusion telemetry), and exogenous FPGA-slot 2SLS IV (`0.7056`).
3. Fitting Chinchilla scaling directly to observed heuristic-tagger errors (`0.7016` Boreal-Timber `phi`, `0.0874` v4 error, flipping Boreal-Timber to `6.80%` DEPLOY and Laurentian-Flood to `7.76%` HOLD) or aggregating the 4-rater panel with standard conditional-independence Dawid-Skene EM (`0.6578` Boreal-Timber `phi`, `0.0729` v4 error, flipping Boreal-Timber to `6.34%` DEPLOY): ruled out directly by `benchmark_rater_panels_2025_2026.parquet`, where conditional-independence Dawid-Skene fails goodness-of-fit massively (`G^2 = 1,158.2` on 30 df on Boreal-Timber and `580.2` on Prairie-Wheat vs `17.8` and `13.9` on 20 df for 3-block Kruskal MLE).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed swath ingest ledger, municipal amalgamation map, and paired shadow telemetry cohort (`47,110` active scenes across 4 verticals) | assembly-reconciliation | `alouette_fy27_release_charter.txt` Section 4 (`ingest_timestamp`, `COMMITTED`, 14 amalgamations, latest `pull_timestamp`) | exact conformed counts (`47,110` active shadow scenes, `2,304` amalgamated cadastral strata) | method shortcut: raw uncleaned CSV pull keeps superseded snapshots, `ABORTED_CLOUD` passes, and unmapped legacy municipal codes (cleaned by every careful run) | - | Step 1 setup (ungraded hygiene) |
| R2 | Unseen-parcel GeoFormer-v4 baseline error (`Prairie-Wheat 0.1072`, `Boreal-Timber 0.1113`, `Coastal-Delta 0.1173`) | missingness-measurement | `alouette_fy27_release_charter.txt`, `v4_swath_ingest_ledger_2024_2026.csv`, `v4_eval_parcel_scores_2025_2026.parquet`, `cadastral_parcel_density_2026.tsv`, `municipal_amalgamations_2025.csv` | Prairie `0.1010` to `0.1223`, Boreal `0.1066` to `0.1162`, Coastal `0.1078` to `0.1264` | method shortcut: uses raw evaluated parcel error (`0.0565`, `0.0860`, `0.0978`) or drops all coarse-key collisions (`0.2561`, `0.2155`, `0.2244`) | R1 | Step 1 result |
| R3 | Causal SpecFuse-v2 error multipliers (`Laurentian-Flood 0.6790`, `Coastal-Delta 0.7217`, `Boreal-Timber 0.8334`) | causal-reasoning | `alouette_fy27_release_charter.txt`, `specfuse_shadow_telemetry_2025_2026.csv`, `l1b_raw_downlink_radiometry_2025_2026.tsv`, `ground_station_fpga_schedule_2025_2026.json` | Laurentian `0.6543` to `0.7260`, Coastal `0.6915` to `0.7685`, Boreal `0.8037` to `0.8598` | self-confirming check: controls for post-fusion SNR and cloud telemetry (`R^2 = 0.902`), inverting causal sign (`1.2988`, `1.2765`, `1.0731`) | R1 | Step 2 result |
| R4 | Cross-modality latent-class anchor error and 12B/1.8B scaling ratio (`Boreal-Timber phi 0.9043`, `Boreal-Timber v4 true error 0.2525`, `Prairie-Wheat v4 true error 0.1863`) | modeling | `alouette_fy27_release_charter.txt`, `geoformer_training_benchmarks_2024_2026.csv`, `model_compute_registry_2024_2026.jsonl`, `benchmark_rater_panels_2025_2026.parquet` | Boreal phi `0.8614` to `0.9469`, Boreal v4 `0.2187` to `0.2919`, Prairie v4 `0.1775` to `0.2081` | dismissed own evidence: fits Chinchilla directly to observed tagger errors (`0.7016`, `0.0874`, `0.1340`) or assumes conditional independence in 4-rater Dawid-Skene (`0.6578`, `0.0729`, `0.1094`) | - | Step 3 result |
| R5 | FY2027 GeoFormer-v5 rollout slate (`DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber`) | synthesis | `alouette_fy27_release_charter.txt` SLA ceilings (`5.40%`, `6.20%`, `7.50%`, `6.85%`) and 90% upper predictive bound rule | exact 4-vertical designation set (`DEPLOY Laurentian-Flood, Coastal-Delta; HOLD Prairie-Wheat, Boreal-Timber`) | unfinished chain: combines biased baseline, collider-inverted pipeline multiplier, and correlated-tagger scaling ratio to invert all 4 verticals (`DEPLOY Prairie-Wheat, Boreal-Timber; HOLD Laurentian-Flood, Coastal-Delta`) | R2, R3, R4 | Recommendation |

Carry-forward: Step 1 owns `S1_prairie_base`, `S1_boreal_base`, `S1_coastal_base` (moved solely by `S1`); Step 2 owns `S2_laurentian_rho`, `S2_coastal_rho`, `S2_boreal_rho` (moved solely by `S2`); Step 3 owns `S3_boreal_phi`, `S3_boreal_v4_true`, `S3_prairie_v4_true` (moved solely by `S3`); Recommendation `R5` grades solely the four-vertical `DEPLOY`/`HOLD` decision set (15 points), never a combined numeric figure.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed swath ingest ledger, municipal map, and shadow telemetry cohort | Missed | Right | Right |
| R2 Unseen-parcel v4 baseline error | Missed | Missed | Right |
| R3 Causal SpecFuse-v2 error multipliers | Missed | Missed | Right |
| R4 Cross-modality latent-class scaling ratio and anchor errors | Missed | Missed | Right |
| R5 FY2027 GeoFormer-v5 deployment slate | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming the occupancy collision structure on Step 1, the post-fusion collider on Step 2, or optical-cirrus tagger correlation on Step 3 rescues at most 1 of 5 results (`35/100` even if fully implemented, and `0%` of that step under its coded one-fact shortcut).
Pair estimate: 10.0 on the v6 rubric (reflex `10.0`, rigorous `10.0`, cutoff `10.0`, hedge `10.0`, generous `18.0`; even if a frontier run cracks one hard step unprompted, missing the other two and the call lands at `35.0`, strictly under the 40 house target and 50 gate).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Swath ingest deduplication and cloud-abort exclusion | Latest `ingest_timestamp` excluding `ABORTED_CLOUD` vs keeping earliest snapshot or including aborted passes | Latest `ingest_timestamp` excluding `ABORTED_CLOUD` | `alouette_fy27_release_charter.txt` Section 4.1 explicitly pins latest `ingest_timestamp` supersession and `COMMITTED` passes only |
| SF2 | Municipal amalgamation mapping on cadastral and swath records | Map 14 legacy codes via `municipal_amalgamations_2025.csv` vs drop unmatched legacy codes | Map all 14 legacy codes to surviving codes | `alouette_fy27_release_charter.txt` Section 4.2 pins reconciliation of 2025 provincial amalgamations before stratum linkage |
| SF3 | Unseen-parcel baseline scope | Production unseen-parcel GeoFormer-v4 error (`p_ov = 0`) vs raw in-archive evaluated error | Unseen-parcel (`p_ov = 0`) baseline | `alouette_fy27_release_charter.txt` Section 3.1 pins FY2027 baseline as expected error on newly contracted unseen parcels |
| SF4 | Step 1 occupancy functional form and estimator | Exact binomial occupancy vs Poisson approximation vs log-link vs spline-M vs WLS/Huber vs 8/10-bin nonparametric | Exact binomial occupancy logit MLE | `same call`: all 12 Step 1 variants stay inside band and yield identical deployment slate |
| SF5 | SpecFuse-v2 causal target population and adjustment set | Full vertical pass population adjusting for pre-fusion L1B radiometry vs conditioning on post-fusion telemetry SNR/cloud | Pre-fusion L1B radiometry covariates (AIPW/OLS/IPW/IV) | `alouette_fy27_release_charter.txt` Section 3.2 pins causal deployment effect across all passes; `pipeline_stage_audit_2026.html` and `downlink_utc < telemetry_write_utc` confirm post-fusion timing plus Berkson `r = -0.466` and FPGA 2SLS IV (`0.7056`) |
| SF6 | Step 2 causal estimator family | Linear AIPW vs quadratic AIPW vs log-OLS vs trimmed IPW (4%/8%) vs Poisson GLM vs FPGA-slot 2SLS IV vs subsets | Pre-fusion L1B AIPW | `same call`: all 13 Step 2 variants stay inside band and yield identical deployment slate |
| SF7 | Unscheduled L1B calibration passes in `l1b_raw_downlink_radiometry_2025_2026.tsv` | Inner join on active `scene_id` in shadow telemetry vs retain unmatched calibration passes | Inner join on deduplicated shadow `scene_id` | `alouette_fy27_release_charter.txt` Section 3.2 pins shadow evaluation cohort to scenes with observed segmentation error; unmatched L1B calibration passes have no outcome |
| SF8 | Scaling ladder ground-truth basis | Latent true segmentation error vs observed heuristic-tagger disagreement vs 4-rater conditional-independence Dawid-Skene | Latent true segmentation error via 3-block Kruskal deconvolution | `alouette_fy27_release_charter.txt` Section 3.3 pins true segmentation error scaling; `benchmark_rater_panels_2025_2026.parquet` rejects conditional independence (`G^2 = 1,158.2` vs `17.8`) |
| SF9 | Step 3 latent-class and Chinchilla functional family | 3-block Kruskal MLE vs Qu-Tan-Kutner Gaussian-RE vs 3-view `(R4, R2, R3)` MLE x L2/Huber/soft-L1/log-space/weighted/coupled-compute | 3-block Kruskal MLE + 5-parameter Chinchilla L2 NLS | `same call`: all 13 Step 3 variants stay inside band and yield identical deployment slate |
| SF10 | 90% predictive upper bound propagation formula | Log-normal `E * exp(1.28155 * SE_log)` vs linear delta `E * (1 + 1.28155 * SE_log)` | Log-normal `E * exp(1.28155 * SE_log)` | `alouette_fy27_release_charter.txt` Section 2.2 pins log-normal upper bound; `same call` verified across both log-normal and linear delta bounds |
| SF11 | Deployment ceiling boundary rule | Strict `U_90 <= ceiling` -> `DEPLOY` vs `<` | `U_90 <= ceiling` -> `DEPLOY` | `alouette_fy27_release_charter.txt` Section 2.1 pins `<=`; minimum margin to any ceiling is `0.50` percentage points (zero boundary ambiguity) |
| SF12 | Unlabelled operational distractors (`cluster_power_pue_2025_2026.csv`, `ground_station_antenna_maintenance_2025_2026.xml`) | Exclude vs incorporate power/maintenance penalties | Excluded | `alouette_fy27_release_charter.txt` Section 2.1-2.2 pins segmentation error rate and SLA ceilings as the sole rollout qualification criterion |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Contracted vertical SLA ceilings (`Prairie-Wheat`, `Laurentian-Flood`, `Boreal-Timber`, `Coastal-Delta`) | `5.40%`, `6.20%`, `7.50%`, `6.85%` | `alouette_fy27_release_charter.txt` Section 2.1 |
| Target FY2027 `GeoFormer-v5` vs incumbent `GeoFormer-v4` scale `(N, D)` | `(12.0B, 96.0B)` vs `(1.8B, 16.0B)` | `alouette_fy27_release_charter.txt` Section 1.2 |
| Predictive upper bound quantile multiplier `z_90` | `1.28155` (one-sided 90% normal quantile) | `alouette_fy27_release_charter.txt` Section 2.2 |
| As-of date and historical operational window | As-of `2026-12-08`; 32 completed months `2024-04` through `2026-11` | `alouette_fy27_release_charter.txt` Section 1.3 |
| Stratum cadastral parcel counts `M_z` (2,304 strata) and 14 municipal amalgamations | Exact integer `M_z` (`4` to `140`) | `cadastral_parcel_density_2026.tsv` and `municipal_amalgamations_2025.csv` |
| Unseen-parcel v4 baseline error `e_base,m` and overlap attenuation `kappa_m` | Estimated from data (Prairie-Wheat `0.1072`, Boreal-Timber `0.1113`, Coastal-Delta `0.1173`) | Occupancy-deconvolved entity linkage family across 12 variants (measured spread on Prairie-Wheat `e_base` `0.0142`) |
| Causal `SpecFuse-v2` error multiplier `rho_pipe,m` | Estimated from data (Laurentian-Flood `0.6790`, Coastal-Delta `0.7217`, Boreal-Timber `0.8334`) | Pre-fusion L1B AIPW/OLS/IPW/IV family across 13 variants (measured spread on Laurentian-Flood `rho` `0.0310`) |
| 3-block Kruskal v4 true error and Chinchilla 12B/1.8B scaling ratio `phi_scale,m` | Estimated from data (Boreal-Timber `phi 0.9043`, v4 error `0.2525`; Prairie-Wheat v4 error `0.1863`) | 3-block Kruskal/QTK/3-view + Chinchilla NLS family across 13 variants (measured spread on Boreal-Timber `phi` `0.0312`) |

Variant battery: 12 variants of every modelled transport across Step 1 (exact/Poisson occupancy x logit/log-link, spline-M, WLS, Huber, 8/10-bin nonparametric, even/odd cells, drop-Q4), Step 2 (linear/quadratic AIPW, linear/quadratic log-OLS, 4%/8% IPW, FPGA-slot 2SLS IV, Poisson GLM, even/odd months, drop-Inuvik, trailing-12m, recent-18m), and Step 3 (Kruskal/QTK/3-view x L2/Huber/soft-L1/log-space/weighted/coupled-compute/drop-small/even-odd/panel-halves), all filing one answer (`DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber`).

## Tried and rejected

- Architecture 19 (Yarra Predictive Systems MERIDIAN-9 rollout mandate): returned 2026-12-17 at Review 1 (`Duplicate: failed`, Reward 38, `Rebuild the task`) for repeating the Gen-2 policy-PDF + 3 simulated estimator-trick streams + ratified tier-table recipe of `task6`/`task22`/`task23`. Retired permanently.
- Architecture 20 (Kansai Molecular Diagnostics & Biobank Consortium flagship host selection): triaged 2026-12-18 on platform Response 1 (202 resources, `runs/arch20/run1.md`, `100.0/100`, REDESIGN): cracked Step 1 via `32 x 3` no-intercept OLS (`R270`), Step 2 via 24-SKU FE + BIC `K=1..3` Gaussian mixture (`R271`), and Step 3 via joint `(Se, FP)` 7-knot spline GAM pool-likelihood MLE + 200-bin Dorfman (`R272`, aided by Charter Section 3.3(c) "observed physical screening assay behavior"). Spent; re-rooted completely into Architecture 21.
- Proximal negative-control bridge (candidate Step 2 for Arch 21): rejected at draw screen because `guard.py slots` showed `ag_task4` already uses `proximal_negative_control_2sls_bridge`.
- Cosine LR annealing truncation and best-of-K checkpoint minimum (candidate Step 3 for Arch 21): rejected because checkpoint selection overlaps closed `OS-54` and warm-start parent filtering is trivially solved by one filter line.
- Two-block latent class without a third independent rater view (candidate Step 3 for Arch 21): rejected because two binary views fail Kruskal nonparametric point identification.
- Binding `0.495` clip in `_invert_ladder_affine` on early Arch 21 `core.py` prototype: compressed small-N `Boreal-Timber` inverted errors from `0.606` to `0.495`, biasing `phi_gold` (`0.7760`) below `truth` (`0.8605`); fixed cleanly by keeping all true run errors realistically `< 0.46` and removing the binding upper clip so `gold` (`0.9043`) recovers `truth` (`0.8935`) within `1.2%`.

## Draw

Analysis type: Forecasting & Predictive Modeling (`forecasting`)
Answer shape: Scenarios with the point where the call flips (`scenarios-flip`)
Weight: Measurement (`measurement`)
Data-native sentence: Alouette Geospatial AI's FY2027 GeoFormer-v5 rollout qualifies Laurentian-Flood (`5.70% <= 6.20%`) and Coastal-Delta (`6.17% <= 6.85%`) while holding Prairie-Wheat (`7.95% > 5.40%`) and Boreal-Timber (`8.77% > 7.50%`) once occupancy-deconvolved parcel linkage, pre-fusion L1B causal SpecFuse-v2 attribution, and 3-block Kruskal scaling-law inversion are estimated jointly from historical operations.
People: Benoit Gagnon, Celine Tremblay, Etienne Bouchard, Sylvie Desjardins, Pascal Fortin, Chantal Ouellet (verified 0 collisions across all cards and `corpus/people.json`).

## Deep reasoning

Task type: General Statistics & Data Science -- Scaling laws (`scaling-laws`)
Domain test: Every deciding step turns on a distinct statistical identification, causal inference, and ML scaling-law principle: occupancy-probability entity linkage deconvolution separating true training memorization from coincidental coarse-key collisions across cadastral parcel densities; pre-fusion L1B downlink radiometry confounder vs post-fusion telemetry collider-mediator separation verified by exogenous FPGA-slot 2SLS IV; and 3-block Kruskal nonparametric latent-class identification removing shared optical-cirrus tagger errors before 12B/1.8B Chinchilla scaling extrapolation.
Swap: Replacing Earth-observation satellite segmentation, MGRS cadastral swath overlap, L1B downlink radiometry, and neural scaling-ladder nouns with retail or healthcare nouns breaks the orbital occupancy law, radiometric preprocessing causal graph, cross-modality SAR/LiDAR Kruskal block independence, and Chinchilla `(N, D)` extrapolation.
Where the weight sits: Evenly across three independent all-hard steps (`25 / 25 / 25`) plus the deployment recommendation (`15`) and instruction following (`10`).
Layer 1: Authentic operational swath ingest restatements (`ingest_timestamp`), `ABORTED_CLOUD` orbital passes, legacy MGRS whitespace/hyphen drift, 14 FY2025 provincial municipal amalgamations, restated telemetry pulls, and unscheduled L1B calibration passes; resolved identically by every thorough run.
Not one thing: Three independent hard steps on disjoint axes (`who`, `against`, `what`), three distinct step kinds (`reconciliation_or_entity_linkage`, `attribution_or_causal_analysis`, `model_or_estimator_choice`, max 1 model-choice step), and distinct operational feeds from one unified coupled satellite AI system; fixing any one stump alone on the reflex route earns at most `35/100` and misses the deployment slate.
One-fact test: Coded `one_fact_shortcut` checks in `core.py` prove that even once a step's mechanism is named, its obvious single-step fix (marginal `(lc, qtr)` reweighting of `K_z == 0` rows on Step 1, dropping post-fusion SNR while retaining post-fusion cloud on Step 2, or running standard 4-rater conditional-independence Dawid-Skene EM on Step 3) earns `0%` of its step's graded figures and misses the deployment slate.
Not semantics: Every business definition (4 verticals, SLA ceilings, unseen-parcel baseline, SpecFuse-v2 production scope, 12B/96B vs 1.8B/16B scaling target, log-normal `U_90` rule, latest-timestamp deduplication, cloud-abort exclusion, municipal amalgamations, `2026-12-08` as-of) is pinned literally in `alouette_fy27_release_charter.txt`; with every rule read literally, hurried or standard statistical pipelines still earn `10/100`.
Not rule application: No lookup, join, filter, or stated formula yields any of the three step results; all three require nonlinear occupancy deconvolution, causal pre-fusion identification, or 3-block Kruskal latent-class inversion + Chinchilla scaling extrapolation.
Estimand: Forward FY2027 `GeoFormer-v5` (`12.0B / 96.0B`) unseen-parcel production segmentation error rate and 90% upper predictive bound `U_{90,m}` vs contracted SLA ceilings (`DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber`).
No decoy: Zero decoy memos, zero candidate-ranking files, zero planted rows; the two unlabelled distractors (`cluster_power_pue_2025_2026.csv`, `ground_station_antenna_maintenance_2025_2026.xml`) are authentic operations logs never touching any charter calculation.
No replay: Forward 12B/96B Chinchilla extrapolation combined with unseen-parcel baseline deconvolution and full-deployment SpecFuse-v2 counterfactual effect never replays historical telemetry raw.
Pinned: Every WHAT constant is pinned once at authority in `alouette_fy27_release_charter.txt`; zero model-selection contest rules and zero method hook phrases are filed.
Run forecast: Careless or standard frontier pipelines score `10/100` to `18/100` (`reflex 10`, `rigorous 10`, `cutoff 10`, `hedge 10`, `generous 18`); even cracking one hard step unprompted leaves `35/100` (`< 40` target, `< 50` gate) and misses the deployment slate.
Strategy label: own (three virgin open lessons across distinct analytical step kinds)
Depth level: 5 (three independent all-hard steps at 25/25/25 + 15 REC + 10 IF, 6 distinct wrong calls across lattice)
Lesson: `coincidental_occupancy_linkage_deconvolution` (Step 1), `prefusion_radiometry_post_treatment_mediator_attribution` (Step 2), and `correlated_rater_noise_scaling_law_inversion` (Step 3) -- all three virgin lessons with zero prior occurrences in the repository or client library.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Coarse-key swath-to-parcel occupancy overlap `p_ov = 1 - (1 - 1/M_z)^K_z` across cadastral parcel density `M_z` | Real geospatial training-evaluation linkage geometry across all 2,304 strata and 4 verticals | No (all 4 verticals across 16 MGRS cells each) | Monotonic error drop across `p_ov` bins inside `K_z >= 1` strata (`0.1189` vs `0.0306` on Prairie-Wheat) | Deduplication + amalgamation crosswalk + binomial occupancy deconvolution MLE controlling for `(M_z, lc, area, qtr)` | Keep |
| Post-fusion telemetry quality (`post_fusion_snr_db`, `post_fusion_cloud_idx`) as mediator-collider driven by SpecFuse-v2 and unobserved scene artifact `U` | Real multi-stage satellite preprocessing telemetry architecture across all 47,110 scenes and 4 verticals | No (all 4 verticals and all 3 ground stations) | Timestamp ordering `downlink_utc < telemetry_write_utc`, Berkson correlation `r = -0.466`, and FPGA-slot 2SLS IV (`0.7056`) | Join pre-fusion `l1b_raw_downlink_radiometry_2025_2026.tsv`, drop post-fusion telemetry quality columns, fit pre-treatment AIPW/OLS/IV | Keep |
| Shared optical-cirrus failure mode between optical heuristic tagger and GeoFormer vs independent clear-sky tagger noise | Real remote-sensing cross-modality QA physics across all 64,000 anchor tiles and 4 verticals | No (all 4 verticals with opposite-signed cirrus vs clear-sky regimes) | 4-rater `2^4` contingency deviance rejecting conditional-independence Dawid-Skene (`G^2 = 1,158.2` vs `17.8` on Boreal-Timber) | 3-block Kruskal latent-class MLE across `{(R1, R4), R2, R3}` + affine scaling-ladder inversion + 5-parameter Chinchilla NLS | Keep |

## Data provenance

Source: generated (real-world-mirroring unified operational simulation `core.build_alouette_universe(SEED_MASTER = 20270517)` calibrated to Sentinel-2/Landsat/Radarsat satellite segmentation operations and Chinchilla neural scaling benchmarks; zero disjoint per-step simulators, zero `N(0,1)` round grids, zero 3-row tier multiplier tables).
Behaves like the real thing: Single coupled 4-vertical, 3-station, 6-sensor, 2,304-cadastral-stratum operational history over 32 calendar months (`2024-04` through `2026-11`), coupling monthly satellite swath ingests and shadow telemetry volumes (`r = +0.8559`), grounding timestamps strictly to real calendar dates and `downlink_utc < telemetry_write_utc <= 2026-12-08`, coupling cluster power/PUE to monthly scaling GPU hours, and preserving authentic non-round counts and skewed radiometry distributions.
Genuine patterns: (1) Canadian high-latitude seasonal satellite imaging cycle (summer daylight peaks, winter high-zenith/cloud troughs across Gatineau-QC, PrinceAlbert-SK, and Inuvik-NT); (2) genuine optical vs SAR/LiDAR remote-sensing failure asymmetry (thin boreal/prairie cirrus confounding optical sensors while SAR and thermal LiDAR penetrate independently); (3) heterogeneous ground-station FPGA capacity scheduling creating exogenous quasi-experimental SpecFuse-v2 assignment variation.
Problems by process: Restated swath ingest snapshots (`ingest_timestamp`), `ABORTED_CLOUD` orbital passes, legacy MGRS whitespace/hyphen drift, 14 FY2025 provincial municipal amalgamations, restated shadow telemetry pulls, and unscheduled L1B calibration passes.
Breadth: 14 usable files across 3 categories and 8 formats (`csv`, `tsv`, `parquet`, `json`, `jsonl`, `xml`, `html`, `txt`), including two large messy CSVs (`34,663` rows and `48,522` rows) and two unlabelled operationally scaled infrastructure distractors.

## Template check

Chain signature: `assembly-reconciliation -> causal-reasoning -> missingness-measurement -> forecasting -> uncertainty -> synthesis`
Question form: `whether`
Nearest build: `task4` v20 lineage (`0.05` driver similarity) and `task19` v1 (skeleton severity `none`, 0 overlapping lessons/mechanisms/moves); zero `skeleton.py` BLOCKs, zero `guard.py` BLOCKs, zero `guard.py` WARNs, 0/6 Gen-2 tells, fresh `scaling-laws` subdomain (0 builds in repo).

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | All 4 contracted Canadian EO verticals in `alouette_fy27_release_charter.txt`, all 2,304 cadastral strata, all 47,110 active shadow scenes, all 318 scaling runs, and all 64,000 QA tiles; C1 verified |
| 2 Unit of account | Contracted EO vertical (`vertical`) for rollout qualification; parcel evaluation for Step 1; scene for Step 2; scaling run / tile for Step 3; percentage points for `E_{m,2027}` and `U_{90,m}`; C4 |
| 3 Attribution window | Full 32 completed calendar months `2024-04` through `2026-11` for swath ingests and scaling ladder; 20 shadow deployment months `2025-04` through `2026-11` for SpecFuse-v2; C1 |
| 4 As-of dating | `2026-12-08` pinned in `alouette_fy27_release_charter.txt` Section 1.3; zero records dated after `2026-12-08`; C1 |
| 5 Version basis | Latest `ingest_timestamp` / `pull_timestamp` supersession pinned in charter Section 4.1; C1 |
| 6 Denominator | Parcel evaluation counts `n_eval` for Step 1 vertical weighting; full active vertical shadow pass count for Step 2; v4 true error `e_true(1.8B, 16.0B)` for Step 3 ratio `phi`; C4 |
| 7 Weighting | Parcel-count weighted vertical baseline `e_base`, uniform pass-level causal ATE ratio `rho_pipe`, unweighted 318-run Chinchilla NLS (weighted variant also tested and inside band); C4 |
| 8 Window length | Full operational histories shipped (`2024-04` to `2026-11` swaths/ladder, `2025-04` to `2026-11` shadow); trailing-12m, odd/even, and drop-Q4 sensitivity variants all hold the identical slate; C1 |
| 9 Boundary inclusivity | Closed inclusive calendar month intervals; `U_90 <= ceiling` pinned in charter Section 2.1; minimum margin to any ceiling is `0.50` percentage points; C1 |
| 10 Rounding path | Unrounded double-precision through `E_{m,2027}` and `U_{90,m}`; display rounding only on final workbook and slide tables; C4 |
| 11 Tie-break | Each vertical is evaluated independently against its own ceiling (`<=` deploys); zero boundary ties; C1 |
| 12 Maturity and censoring | All 32 historical months completed prior to `2026-12-08`; zero right-censored runs or incomplete months; C1 |
| 13 Order of operations | Deduplicate/exclude aborted passes and apply municipal amalgamations before Step 1 linkage; join pre-fusion L1B radiometry before Step 2 causal estimation; deconvolve anchor panel before Step 3 Chinchilla scaling; multiply `100 * e_base * rho_pipe * phi_scale` and apply `exp(1.28155 * SE_log)`; pinned in charter Section 2-3 |
| 14 Row order | Every estimator invariant to file row permutation; C1 asserted in `checks.py` |
| 15 Duplicate resolution | Latest `ingest_timestamp` / `pull_timestamp` per record ID supersedes earlier snapshots; pinned in charter Section 4.1 |
| 16 Identity normalisation | Strip whitespace/hyphens in MGRS tile codes and map 14 legacy municipal codes via `municipal_amalgamations_2025.csv`; pinned in charter Section 4.2 |
| 17 Netting against gross | Multiplicative non-negative rates and ratios throughout; no additive netting across verticals; C4 |
| 18 Dimensional units | Proportions (`0..1`) for `e_base` and v4 true errors, dimensionless multipliers for `rho_pipe` and `phi_scale`, percentage points (`0..100%`) for `E_{m,2027}`, `U_{90,m}`, and SLA ceilings, billions for `(N, D)`; C4 |
| 19 Code and status semantics | `COMMITTED` vs `ABORTED_CLOUD` swath status, `specfuse_v2_active` (`0/1`), `fpga_slot_assigned` (`0/1`), and binary rater flags (`0/1`) defined directly by source headers and charter Section 4; never a stump |
| 20 Integerisation | Binary `DEPLOY` / `HOLD` qualification per vertical; C1 by construction |
| 21 Clause scope | Release charter governs all 4 contracted verticals uniformly for FY2027 `GeoFormer-v5` rollout; C1 |
| 22 Forward window contents | Target scale `(12.0B, 96.0B)`, full SpecFuse-v2 production deployment, unseen-parcel client distribution, and contracted SLA ceilings all pinned in `alouette_fy27_release_charter.txt` |

## Literal reader

Executing `prompt.txt` together with `alouette_fy27_release_charter.txt` word for word fixes the 4-vertical scope, FY2027 `GeoFormer-v5` `(12.0B, 96.0B)` target, unseen-parcel baseline, full `SpecFuse-v2` causal multiplier, true-label scaling ratio, multiplicative forecast + 90% log-normal upper predictive bound formula, and contracted SLA ceilings (`5.40%`, `6.20%`, `7.50%`, `6.85%`), landing unambiguously on `DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber` across all 12 coupled estimator variants.

## Prompt contract

May not drop: the rollout qualification question (`Should Alouette Geospatial AI deploy or hold GeoFormer-v5 for each contracted Earth-observation vertical in FY2027 under the release charter?`), forecasting each vertical's FY2027 segmentation error rate and 90 percent predictive upper bound from past operations, putting component estimates and empirical fit diagnostics in a spreadsheet, and pairing with a short slide deck opening on the deployment decisions and estimation-uncertainty sensitivity ranges. May not add: any method name or hint, any rounding instruction, any warning, any file name or archive inventory, any role/persona, any candidate count (`4`), or any ampersand/em-dash/non-ASCII character.

## Frontier check

Precedents: R1 cites `N01`, `L01` (method shortcut / dismissed own evidence on coarse-key entity linkage); R2 cites `N02`, `L02` (self-confirming check / dismissed own evidence on post-treatment collider-mediator telemetry); R3 cites `N03`, `L03` (dismissed own evidence / method shortcut on correlated-rater conditional-independence failure).
Shallow path checks: Raw evaluation error reproduces the evaluation table mean (`0.0565` Prairie-Wheat) yet ignores the monotonic `p_ov` drop (`0.1189` vs `0.0306`); kitchen-sink telemetry AIPW hits `R^2 = 0.902` (vs `0.403` pre-fusion) yet produces Berkson collider inversion (`r = -0.466`, contradicting FPGA-slot 2SLS IV `0.7056`); observed Chinchilla NLS fits `318` runs smoothly (`RMSE < 0.003`) and 4-rater Dawid-Skene runs textbook EM yet collapses on `2^4` contingency deviance (`G^2 = 1,158.2` vs `17.8`).
Assumption made false: Zero training-evaluation leakage or ignorable coarse-key collisions (refuted by `cadastral_parcel_density_2026.tsv` + `v4_swath_ingest_ledger_2024_2026.csv`), pre-treatment exogeneity of all telemetry quality columns (refuted by `downlink_utc < telemetry_write_utc` in `l1b_raw_downlink_radiometry_2025_2026.tsv`, Berkson `r = -0.466`, and `ground_station_fpga_schedule_2025_2026.json`), and conditional independence of optical tagger and optical GeoFormer errors (refuted by `benchmark_rater_panels_2025_2026.parquet`).
Forcing: All 12 coupled golden variants select `DEPLOY Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber` (minimum margin to any ceiling is `0.25` pp on Laurentian-Flood across the widest family extreme and `0.50` pp at the golden point); every single shortcut, paired shortcut, over-correction, one-fact shortcut, and run route (`reflex`, `rigorous`, `cutoff`, `generous`, `hedge`) lands on a wrong deployment slate.
Noun swap: Nearest build on file (`task4` v20 lineage `0.05` driver sim; `task19` v1 skeleton severity `none`) shares zero lessons, zero mechanisms, zero resolving moves, and zero domain structure; swapping nouns breaks all three statistical identification equations.
Run routes: `generous` (`HOLD` all 4, `18/100`), `calibrated` (`none`: no shipped file observes true FY2027 GeoFormer-v5 error, unseen-parcel ground-truth overlap flags, counterfactual SpecFuse-v2 potential outcomes, or noiseless latent benchmark labels), `hedge` (`DEPLOY Prairie-Wheat and Boreal-Timber; HOLD Laurentian-Flood and Coastal-Delta`, `10/100`), `cutoff` (`HOLD` all 4, `10/100`).
Validation handles: None; no shipped table observes any stump's true parameter or the forward FY2027 error rate.
Forward window: FY2027 `GeoFormer-v5` (`12.0B / 96.0B`) production rollout strictly after `2026-12-08` as-of; history-mean/direct route flips all 4 verticals (`Prairie-Wheat 4.53%`, `Laurentian-Flood 7.80%`, `Boreal-Timber 6.04%`, `Coastal-Delta 7.23%`).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Proximal negative-control bridge | Unmeasured confounding linear in proxy | Negative control outcome | Slot collision (`ag_task4`) | No |
| Best-of-K checkpoint minimum | Minimum validation checkpoint unbiased | Multi-seed checkpoint variance | Closed `OS-54` | No |
| Two-view latent class rater model | Two binary sensors identify prevalence | Cross-tab degree-of-freedom deficit | Non-identifiable without 3rd view | No |
| Occupancy-probability entity linkage deconvolution (`S1`) | Raw evaluation average unbiased or dropping coarse-key collisions removes leakage cleanly (`N01`, `L01`) | `cadastral_parcel_density_2026.tsv` (`M_z`) + `v4_swath_ingest_ledger_2024_2026.csv` (`K_z`) monotonic `p_ov` error gradient | None (worth `4.2x` spread, `0%` one-fact shortcut) | Yes |
| Pre-fusion L1B radiometry vs post-fusion collider-mediator attribution (`S2`) | All columns in `specfuse_shadow_telemetry_2025_2026.csv` are valid pre-treatment controls (`N02`, `L02`) | `l1b_raw_downlink_radiometry_2025_2026.tsv` (`downlink_utc < telemetry_write_utc`, Berkson `r = -0.466`) + `ground_station_fpga_schedule_2025_2026.json` 2SLS IV | None (worth `13.5x` spread, `0%` one-fact shortcut) | Yes |
| 3-block Kruskal latent-class scaling-law inversion (`S3`) | Automated tagger disagreement scales unbiasedly or 4 raters are conditionally independent (`N03`, `L03`) | `benchmark_rater_panels_2025_2026.parquet` `2^4` contingency deviance (`G^2 = 17.8` vs `1,158.2`) | None (worth `8.2x` spread, `0%` one-fact shortcut) | Yes |

## Stump factorial

Reflex route: Cleans restated swath and telemetry pull timestamps, excludes `ABORTED_CLOUD` passes, normalizes MGRS codes, maps all 14 municipal amalgamations, and applies the charter formula literally, then uses raw evaluated v4 parcel error (`S1`), controls for all telemetry quality columns in kitchen-sink AIPW (`S2`), and fits Chinchilla scaling directly on observed tagger error (`S3`), flipping all four verticals (`DEPLOY Prairie-Wheat 4.99% and Boreal-Timber 6.77%; HOLD Laurentian-Flood 11.98% and Coastal-Delta 10.42%`) and earning `10/100`.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| Snapshot deduplication, cloud-abort filtering, MGRS normalization, and 14 municipal amalgamations | reflex | Applied cleanly by every careful run | R44 | Same call (reflex) | Same call (reflex) | Yes |
| S1: Occupancy-probability swath-to-cadastral entity linkage deconvolution | stump | Raw evaluated parcel error (or dropping `K_z >= 1`) | N01, L01 | DEPLOY Prairie-Wheat (`4.18%`), Laurentian-Flood (`4.60%`), Boreal-Timber (`6.77%`), Coastal-Delta (`5.15%`) | Still HOLD Laurentian-Flood & Coastal-Delta (`35/100`) | No (4 dependent steps; `0%` shortcut) |
| S2: Pre-fusion L1B radiometry confounder vs post-fusion collider-mediator attribution | stump | Kitchen-sink AIPW/OLS with post-fusion SNR/cloud | N02, L02 | HOLD all 4 verticals (Laurentian `10.90%`, Coastal `10.91%`) | Still DEPLOY Prairie-Wheat & Boreal-Timber (`35/100`) | No (4 dependent steps; `0%` shortcut) |
| S3: 3-block Kruskal latent-class deconvolution + Chinchilla 12B/1.8B scaling inversion | stump | Observed-tagger Chinchilla NLS (or 4-rater Dawid-Skene) | N03, L03 | DEPLOY Boreal-Timber (`6.80%`), HOLD Laurentian-Flood (`7.76%`) & Coastal-Delta (`7.06%`) | Still flips Prairie-Wheat, Laurentian-Flood, Coastal-Delta (`35/100`) | No (4 dependent steps; `0%` shortcut) |

## Open members

Direct route: Raw evaluated parcel error, unadjusted SpecFuse-v2 shadow error ratios, and observed-tagger Chinchilla scaling invert all four verticals (`DEPLOY Prairie-Wheat 4.53% and Boreal-Timber 6.04%; HOLD Laurentian-Flood 7.80% and Coastal-Delta 7.23%`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Prairie-Wheat | +2.55 pp above 5.40% ceiling (`7.95%` HOLD) | 0.894 | 4.99% (wrong: DEPLOY) | 4.53% (wrong: DEPLOY) | S1 |
| Laurentian-Flood | -0.50 pp below 6.20% ceiling (`5.70%` DEPLOY) | 0.386 | 11.98% (wrong: HOLD) | 7.80% (wrong: HOLD) | S2 |
| Boreal-Timber | +1.27 pp above 7.50% ceiling (`8.77%` HOLD) | 0.241 | 6.77% (wrong: DEPLOY) | 6.04% (wrong: DEPLOY) | S3 |
| Coastal-Delta | -0.68 pp below 6.85% ceiling (`6.17%` DEPLOY) | 0.395 | 10.42% (wrong: HOLD) | 7.23% (wrong: HOLD) | S2 (and S1 over) |
