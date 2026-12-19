# Duplicate and Anti-Templating Audit Report: task33 (Architecture 12)

Verdict: UNIQUE
Mode: design
Date: 2026-12-19
Task: task33
Architecture: v12 (Architecture 12, Corinth-Peloponnese Rift Geodetic and Borehole Observatory, Greece)
Mechanical portfolio_audit.py exit code: 0 (PASS; template_check.py: 0, skeleton.py: 0, guard.py heart: 0)
prompt.txt md5: b9ae42cbb39887f512d486a5686c9594
target.zip md5: none (Stage 2 design)
submission.md md5: none (Stage 2 design)

---

## Mechanical Gate Summary

All four live mechanical fingerprint gates were executed cold after regenerating `corpus/portfolio_digest.md` and `corpus/portfolio_skeletons.md` and refreshing `prompt.txt` (`b9ae42cbb39887f512d486a5686c9594`):

- `python3 .claude/skills/fingerprint/portfolio_audit.py check task33 --enforce`: **PASS (exit 0)**
  - Extracted signature: `doc=operational_records_only | steps=other_analytical+other_analytical+reconciliation_linkage | data=production_mirror_coupled | combine=policy_dial_or_rule_optimization | deliv=tabular_plus_xlsx`
  - Nearest committed/active similarities: `task28 v3 [READY]` (`sim=0.21`), `ag_task9 v3 [READY]` (`sim=0.18`), `task23 v2 [APPROVED]` (`sim=0.17`), `task26 v4 [APPROVED]` (`sim=0.14`) -- all strictly below the `0.27` WARN and `0.33` BLOCK cutoffs.
- `python3 .claude/skills/fingerprint/template_check.py task33`: **PASS (exit 0)**
  - Nearest shape overlap: `ag_task3 v2 [READY]` (`2/7`: `decision_form`, `unit_grain`) and `ag_task8 v2 [LIVE]` (`2/7`: `decision_form`, `unit_grain`).
- `python3 .claude/skills/fingerprint/skeleton.py check task33 --enforce`: **PASS (exit 0)** (`severity none` against every active, approved, spent, and client skeleton on file).
- `python3 .claude/skills/fingerprint/guard.py heart task33`: **WARN (exit 0, 0 BLOCK)** (max driver similarity `0.05` against retired `task4 v15` lineage; 0/10 Architecture 12 house-template tells -- the single `coded_unit_grid` match flagged in `cards/task33.json` comes solely from archived `v6` lineage text `ALP-ALB/ALP-BIN`; single non-blocking `repeat.question_form` WARN for `what` opener vs `ag_task15 v3`).

---

## Reconstructed 5-Line Domain-Free Solving Path

Stripping every geophysical noun, Greek region name, and EUR label from `prompt.txt`, `DESIGN_NOTE.md`, `generator/core.py`, and `cards/task33.json`:

1. **Data design and business realism:** One unified coupled 30-entity monitoring database (`world(seed=3312)`, 28 active entities across 4 named groups including 2 mid-period entrants plus 2 decommissioned legacy entities, spanning 5 calendar years) stored across 12 multi-format operational files (`.csv`, `.tsv`, `.json`, `.ndjson`, `.sqlite`, `.txt`), including two large daily telemetry CSVs (~48.5k and ~48.8k rows) with organic 1.9%-3.3% multi-day communications outages, ~4% voided lab-test rows, equipment service logs, and 2 unlabelled external-environment distractor archives. No disjoint per-step synthetic mini-worlds and no sterile 0%-missingness round balanced grids.
2. **Governing document role:** One plain-text technical tolerance specification (`operational_records_only`, zero policy/charter PDFs and zero provisional-vs-ratified parameter workbooks) pinning active scope, signed directional axis, 2D geographic distance definition, three physical QA tolerance thresholds in three incommensurable units, and five turnkey capital upgrade packages with distinct costs and subsystem-by-group coverage matrices; zero method hints and zero model-selection contest rules.
3. **Actual analytical work across the 3 independent steps:**
   - **Step 1:** Segment each active entity's 2-axis vector series by equipment reseat dates from the service NDJSON log, resolve per-epoch 2D rigid-body orientation and wiring reflection (`O(2)`, `det R in {+1, -1}`) with 180-degree polarity closure from an independent 3-component directional event log, rotate raw sensor readings to the geographic reference frame, and measure each group's signed directional linear rate against Tolerance 1.
   - **Step 2:** Clean replicate physical-property lab tests to compute each entity's propagation parameter (`K / S_s`), compute 2D pairwise spatial distances to a regional event catalog, link observed event excursions to triggering external events via a quadratic spatial-diffusion arrival law (`r^2 / (4 D_h)`) plus pulse-width checks, and count unmatched residual local events per active entity-year against Tolerance 2.
   - **Step 3:** Fit a 3-component long-memory power-law noise model (White + `1/f` Flicker + `1/f^2` Random-Walk) by entity foundation class (or unpooled per entity) via exact block Cholesky REML, Hann-tapered differenced Whittle spectral MLE, or multi-scale Hadamard WLS on each entity's active span to estimate 1-sigma linear-rate uncertainty against Tolerance 3.
4. **Combine and decision mechanics:** Non-additive logical set-cover across three incommensurable units (`urad/yr`, `events/entity-yr`, `mm/yr`): form three independent triggered group sets (`G1`, `G2`, `G3`) and select the minimum-cost feasible turnkey package from 5 mutually exclusive options covering all triggered `(group, subsystem)` pairs.
5. **Deliverables:** Standalone reproducible Python QA validator script (`cpgbo_2027_qa_validator.py`), automated-alerting summary CSV (`cpgbo_rift_telemetry_qa_2026.csv`), and formula-linked Excel workbook (`cpgbo_observatory_qa_workbook_2027.xlsx`) (`csv+py+xlsx`).

---

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` / `DESIGN_NOTE.md` | Honest? | Concept family |
|---|---|---|---|---|
| Step 1 | `definition_or_measurement_judgment` | Physical instrument coordinate-frame calibration and measurement definition: filtering active 2026 entities, segmenting wireline reseat epochs from `borehole_service_log.ndjson`, solving closed-form 2D `O(2)` Procrustes (`atan2` over `sigma in {+1, -1}`) from 3C compressional P-wave vertical polarity `sign(u_z)`, and projecting onto the signed `N35E` axis rather than unsigned magnitude. Zero iterative econometric MLE/GMM; family spread `0.0026 to 0.0265 urad/yr`. | YES | `borehole_3c_orientation_polarity_closure` (physical 3C P-wave `O(2)` calibration; open/virgin) |
| Step 2 | `reconciliation_or_entity_linkage` | Cross-source discrete event linkage across 4 tables (`borehole_pore_pressure_excursions_2022_2026.csv`, `corinth_seismic_catalog_2022_2026.csv`, `borehole_packer_tests.tsv`, `station_registry_2026.json`): removing `PACKER_BYPASS_VOID` rows, computing per-borehole `D_h = K / S_s`, computing 2D haversine epicentral distances, linking co-seismic steps and quadratic diffusive arrivals `t_peak = r^2 / (4 D_h)` with pulse-width consistency, and counting unmatched 2026 local anomalies. Zero parametric estimation; family spread `0.000` on 3 of 4 segments. | YES | `poroelastic_diffusivity_arrival_linkage` (Darcy/poroelastic quadratic arrival matching; open/virgin) |
| Step 3 | `model_or_estimator_choice` | Single statistical estimation step (honestly declared): fitting 3-component `WN + FN (1/f) + RW (1/f^2)` long-memory noise covariance/spectrum (5-day/7-day block Cholesky REML, Hann-tapered differenced daily Whittle MLE, unpooled per-station REML, or Hackl multi-scale Hadamard WLS) to estimate 1-sigma tectonic velocity uncertainty across bedrock vs alluvial monuments. | YES | `flicker_randomwalk_geodetic_velocity_mle` (Williams/Langbein/Bos long-memory geodetic noise; open/virgin) |

**Actual estimation step count:** **1** (Step 3 only; strictly complies with the 2026-12-17 max-1 `model_or_estimator_choice` rule).

---

## Holistic Human-Reviewer Duplicate Tests (1 to 7)

### Test 1 -- Noun-Swap / Full-Skeleton Test (All Scenarios + Parallel Sessions): **PASS**

- **Against all 6 Returned Builds (`eb2d6d23`, `c6f70dbb`, `f8e700dc`, `2d026b3c`, `5f7affd1`, `e10c0e38`):**
  - Unlike Gen-1 returns (`eb2d6d23`, `c6f70dbb`), `task33 v12` has zero additive per-unit channel summation, zero boilerplate cleaning quartet (no mixed ISO/DD-MM-YYYY dates, no batch-retry duplicate replays, no TEST/CANCELLED status rows), zero `F1/F2/F3` or drop-one-lattice closeouts, and zero state-dependent polling.
  - Unlike all four Gen-2 returns (`f8e700dc` / `task4 v19`, `2d026b3c` / `ag_task13 v5`, `5f7affd1` / `ag_task4 v5`, `e10c0e38` / `ag_task15 v2`), `task33 v12` has NO governing Charter/Policy PDF paired with a Provisional-vs-Ratified parameter file, NO 3 disjoint sterile balanced synthetic streams, NO algebraic scalar-parameter welfare/tier substitution formula, and only 1 statistical estimation step instead of 3 parallel econometric/inverse-problem estimators.
- **Against all Approved Builds (`task6 v22`, `task22 v19`, `task23 v2`, `ag_task2 v8`, `task26 v4`, `task2 v6`, `task9 v6`, `task14 v3`, `task20 v6`, `task34 v5`, `task38 v5`, `task39 v1`, `task457 v1`, `ag_task5 v5`, `ag_task10 v4`):**
  - Nearest approved neighbor is `task23 v2 [APPROVED]` (`physical-environmental-sciences`, `sim=0.17`), which multiplies three disjoint inverse-problem estimators (MVES/SISAL simplex unmixing, Cao power-law network flow tomography, DirectLiNGAM causal order) to rank abatement proposals (`rank_n_name_one`, `csv+xlsx`). Swapping nouns from `task33 v12` into `task23 v2` (or `task6 v22`, `task22 v19`, `ag_task2 v8`, `task26 v4`) completely breaks both the solving path and the physics.
- **Against parallel `READY` / `RUNS` builds in the same domain (`physical-environmental-sciences`) and decision shape:**
  - `task28 v3 [READY]` (`sim=0.21`): SWRO desalination `per_unit_diagnosis` via composite boron deconvolution, bimodal short-circuit mixing, and post-CIP regrowth LCA. Completely different solving path.
  - `ag_task9 v3 [READY]` (`sim=0.18`): BC flood `set_over_threshold` via endogenous bypass drawdown rating curves, 6-day antecedent storage routing, and floodplain woody-debris backwater. Completely different solving path.
  - `dr_task2 v7 [READY]` (`sim=0.085`): Ise-Mikawa Bay `ranked_causes_bridge` via front-door plume dispersion mediation, chronological two-tank bunker dispatch replay, and closed-loop waste-manifest brine recycling. Completely different solving path.
  - `task11 v1 [READY]` (`sim=0.124`): stratified lake receiving-body thermal layering (`rank_n_name_one`). Completely different solving path.
  - `ag_task3 v2 [READY]` (`sim=0.099`, same `decision_form=monitoring_rule_with_alerts`): Portuguese epidemiological outbreak alert triage (`policy_pdf_only`, `pptx+xlsx`, additive/threshold excess episodes across inter-district lag waves, washout equalisation, and EIV assay attenuation). Completely different solving path.

### Test 2 -- Step-Kind Honesty and Anti-Estimator-Factory Test: **PASS**

- Code-level audit of `task33/generator/core.py` confirms all three declared `skeleton.step_kinds` (`definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, `model_or_estimator_choice`) are genuinely honest:
  - Step 1 (`eval_step1`, lines 750-1019) is deterministic 2D rigid-body sensor-frame orientation calibration (`atan2(B, A)` over `sigma in {+1, -1}` using 3C P-wave radial-vertical polarity) across wireline reseat dates from `borehole_service_log.ndjson`, followed by signed `N35E` secular slope projection (`<= 0.027 urad/yr` spread across 4 variants). It is NOT an econometric estimator-recovery puzzle.
  - Step 2 (`eval_step2`, lines 1026-1178) is discrete cross-source event linkage matching 2026 pore-pressure excursions to regional catalog earthquakes via straddle-packer `D_h = K / S_s` and quadratic arrival timing `t_peak = r^2 / (4 D_h)` (`0.000` spread on 3 of 4 segments). Zero statistical estimation.
  - Step 3 (`eval_step3`, lines 1185-1572) is the sole statistical estimation step (`WN + FN + RW` long-memory GNSS velocity SE).
- No disguised 2nd or 3rd econometric parameter-recovery step exists anywhere in `core.py` or `DESIGN_NOTE.md`.

### Test 3 -- Business Realism vs Disjoint Planted-Puzzle Design Test: **PASS**

- `core.py` uses ONE unified coupled `world(seed=3312)` function (lines 252-743), with zero disjoint `_sim_step1/2/3` or `_draw_*_panel` sub-generators.
- All 30 stations (`GRC-01..GRC-30`) share real Gulf of Corinth coordinates (`37.97-38.43 N, 22.03-23.03 E`), authentic Greek town names (`Selianitika`, `Diakopto`, `Akrata`, `Derveni`, `Kiaton`, `Itea`, `Kirra`, `Perachora`, `Schinos`, `Loutraki`), authentic Corinth Rift geology (`FM-KARST`, `FM-CONGL`, `FM-MARL`, `FM-FLYSCH`), shared active/retired station lifecycles (mid-2023 entrants `GRC-07`, `GRC-14`; 2025 retired sites `GRC-29`, `GRC-30`), and station-level 1.9%-3.3% random 1-3 day comms outages plus ~4% `PACKER_BYPASS_VOID` lab rows.
- Row counts are organic and non-round (`~48,500` daily tilt rows, `~48,800` daily GNSS rows, `~2,450` teleseismic picks, `~105` packer tests, `~1,760` earthquakes, `~2,600` pore-pressure excursions across 12 multi-format files in `.csv`, `.tsv`, `.json`, `.ndjson`, `.sqlite`, `.txt`), with zero sterile 0%-missingness grids and zero `N(0,1)` latent risk indices.
- Every physical relationship in `world()` is an authentic textbook geophysical law (compressional P-wave radial-vertical polarity `u_R * sign(u_Z) > 0`, 2D radial Darcy/poroelastic diffusion `t_peak = r^2 / (4 D_h)`, and Williams/Langbein/Bos `WN + FN + RW` continuous-GNSS monument noise), NOT an author-invented puzzle formula.

### Test 4 -- Concept / Method Family Closure Test (Fellow ID + 55 Closed Strategies): **PASS**

- **Fellow-ID closed concept families (20 families checked):** Zero overlap with any Approved, Submitted, Returned, or RUNS build across `blind_source_unmixing_or_deconvolution`, `preferential_state_dependent_sampling`, `warped_fpca_registration`, `dynamic_panel_predetermined_gmm`, `proximal_negative_control_bridge`, `rational_expectations_storage_euler`, `default_attention_slutsky_choice`, `notch_or_kink_bunching_friction`, `two_sided_matching_equilibrium`, `closed_loop_feedback_control`, `supply_endogeneity_2sls_iv`, `icp_anticausal_ood`, `latent_regime_prior_shift_em`, `shared_volatility_tail_copula`, `power_law_network_tomography`, `direct_lingam_causal_order`, `dynamic_binary_initial_conditions`, `time_varying_confounder_gformula`, `simultaneous_nongaussian_cumulant`, or `twoway_fe_limited_mobility_akm`.
- **Explicit check vs `task23 v2 [APPROVED]` (karst mention):** `task23` used Cao power-law variance-mean scaling network tomography on 3-hourly spring discharge; `task33 v12` Step 2 links borehole pore-pressure excursions to catalog earthquakes via straddle-packer Darcy diffusivity `D_h = K / S_s` and quadratic arrival timing `r^2 / (4 D_h)`. Zero shared mathematical mechanism or fix.
- **Explicit check of Step 3 (`WN + FN + RW` GNSS velocity SE) vs `OS-53`, `OS-11`, `OS-12`:**
  - **Not `OS-53` (`serial_or_common_shock_dependence` / two variables moving together):** In `core.py` (lines 1380-1466), standard serial-correlation fixes -- Prais-Winsten `AR(1)` GLS (`0.050 XS, 0.049 GN`), 30-day Bartlett `Newey-West HAC` (`0.094 XS, 0.107 GN`), and 30-day monthly block bootstrap (`0.100 XS, 0.101 GN`) -- ALL strictly FAIL by 8x-17x (`< 0.35`, flipping the call away from `P4` and scoring `10/100`). Even 2-component long-memory `WN + FN` flicker-only (`one_fact_flicker_only`) FAILS on both alluvial basins (`0.207 XS, 0.195 GN < 0.35`, flipping to `P2`), because shallow alluvial monuments carry non-stationary Random-Walk (`1/f^2`) drift whose velocity variance scales as `b_rw^2 / T` rather than `1/T^2` or `1/T^3`. Per client rules ("same lesson means same fix"), Step 3 is NOT `OS-53`.
  - **Not `OS-11` (`uncertainty_at_shared_unit`):** Step 3 operates on each individual station's 1D continuous time series (unpooled per-station `reml5_station` passes cleanly on `Package P4`), and block resampling fails.
  - **Not `OS-12` (`variance_beyond_sampling_noise`):** Empirical OLS/AR(1)/HAC/block-bootstrap SEs computed from the data still under-flag by 8x-26x (opposite direction and mechanism to cross-unit binomial overdispersion + multiple-testing bars).
- **Explicit check of Step 1 vs `OS-36`, `OS-38`, `OS-45` and Step 2 vs `OS-14`, `OS-20`:**
  - Step 1 is NOT `OS-36` (no checked-tilt reference exists; orientation comes from 3C P-wave particle-motion vectors), NOT `OS-38` (even removing exact reseat step offsets via per-epoch intercepts leaves `raw_wellhead` and `unsigned_pca` failing at `-2.319/-2.734` because 2D `O(2)` rotation/reflection and 180-deg polarity are unresolved), and NOT `OS-45` (downhole orientation is never stored in any past or current register).
  - Step 2 is NOT `OS-14` (subtracting a shifted-date placebo coincidence rate on a fixed 48h window still misclassifies all 60-240h slow-flysch diffusive pulses as local leaks and fails Step 2) and NOT `OS-20` (uses heterogeneous aquifer diffusivity `D_h = K / S_s` in a 2D diffusion PDE arrival law, not a usage-vs-calendar clock swap).
- **Zero retired reflex reuse:** Zero reuse of `R001-R308`, including `task33` v10/v11 retired mechanisms (`R288`, `R289`, `R303-R305`).

### Test 5 -- Proactive Emergent Gen-N Portfolio Cap: **PASS**

Audited all `APPROVED`, `SUBMITTED`, `RUNS`, and `READY` tasks in `portfolio_skeletons.md` and `cards/*.json`:

- Exact `(doc_frame, step_kinds, combine_archetype)` solving skeleton (`operational_records_only` + `[definition_or_measurement_judgment, reconciliation_or_entity_linkage, model_or_estimator_choice]` + `policy_dial_or_rule_optimization`) appears **0 times** elsewhere across the entire portfolio.
- `combine_archetype == policy_dial_or_rule_optimization` appears **0 times** across all other committed/ready builds.
- `decision_form == monitoring_rule_with_alerts` appears on only 1 `READY` build (`ag_task3 v2`, `policy_pdf_only` + `pptx+xlsx`, Portuguese outbreak triage) plus legacy `ag_task8 v2` (`csv+pptx+xlsx`, Danish pharmacy non-persistence), both with completely different doc frames, step mechanics, and deliverables.
- The unordered `step_kinds` triple `[definition_or_measurement_judgment, reconciliation_or_entity_linkage, model_or_estimator_choice]` appears on only two other active builds (`ag_task13 v6 [RUNS]`: `contract_and_operational_memos` + `go_hold_stop_on_figure` / `multigate_banded_rule_profile`; `task40 v4 [READY]`: `operational_records_only` + `timing_or_schedule_choice` / `constrained_allocation_or_schedule` + `md+xlsx`), neither of which shares `task33 v12`'s combine/decision pattern (and `ag_task13` uses a different doc frame). Thus `task33 v12` is NOT the 3rd copy of any emerging Fellow-ID pattern.

### Test 6 -- Planted Model-Selection Contest Check: **PASS**

- Scanned `task33/prompt.txt`, `task33/DESIGN_NOTE.md`, and `task33/generator/core.py`: zero holdout RMSE/MAPE/Brier, BIC, AIC, cross-validation, or diagnostic-test contest is prescribed in `prompt.txt` or in the planned plain-text `cpgbo_2027_telemetry_spec.txt` (`DESIGN_NOTE.md` lines 88, 100).
- The three physical closure quantities (`1 - C_RV`, diffusive arrival `log-RMSE`, and alluvial whitened `VR90`) are strictly internal `corelib` falsification proofs verifying physical consistency across archives and are explicitly excluded from `target/`.

### Test 7 -- Client 19 Accepted Examples Reskin Check: **PASS**

- Audited all 19 accepted examples (`handbook:1` through `handbook:17`, `guide:fx-hedges`, `guide:retail-media`) plus `html:*` and `review:*` entries in `client_skeletons.json`.
- Closest superficial touchpoints are cleanly separated:
  - `guide:fx-hedges` resolves residual autocorrelation via Newey-West HAC (`lead_lag_sum_with_robust_errors`), whereas `task33 v12` Step 3 explicitly refutes 30-day Newey-West HAC (`0.094/0.107` vs `0.846/0.834 mm/yr`) via non-stationary `WN + FN + RW` long-memory noise.
  - `handbook:16`, `handbook:17`, and `html:snowpack-trend` address cross-unit overdispersion or shared-unit clustering, whereas `task33 v12` Step 3 is a single-series continuous-time `1/f + 1/f^2` spectral process (unpooled per-station REML passes; block resampling fails).
- Neither `borehole_3c_orientation_polarity_closure`, `poroelastic_diffusivity_arrival_linkage`, nor `flicker_randomwalk_geodetic_velocity_mle`, nor the 3-subsystem minimum-cost turnkey package set-cover, reskins any of the 19 accepted examples.

---

## Nearest 3 Portfolio Neighbors

1. **`task28 v3 [READY]` (`physical-environmental-sciences`, `sim=0.21`):**
   - *Shared surface only:* Same client domain, `production_mirror_coupled` data topology, `tabular_plus_xlsx` deliverables, and `layout_or_physics` / `second_source_at_other_grain` detection tags.
   - *Why genuinely different:* `task28` is a desalination-plant `per_unit_diagnosis` under `policy_pdf_only` driven by Spiegler-Kedem composite boron deconvolution, bimodal hydraulic short-circuit mixing, and post-CIP regrowth kinetic LCA. Zero overlap in doc frame, decision/combine mechanics, step kinds, or physical concepts.
2. **`ag_task9 v3 [READY]` (`physical-environmental-sciences`, `sim=0.18`):**
   - *Shared surface only:* Same client domain, `production_mirror_coupled` topology, `tabular_plus_xlsx` deliverables (`json+xlsx`), and `residual_by_subgroup` detection tag.
   - *Why genuinely different:* `ag_task9` is a river-basin flood `set_over_threshold` forecast under `policy_pdf_only` using endogenous bypass drawdown rating curves, 6-day antecedent catchment storage routing, and floodplain woody-debris backwater. Zero overlap in doc frame, decision mechanics, step kinds, or physical concepts.
3. **`task23 v2 [APPROVED]` (`physical-environmental-sciences`, `sim=0.17`):**
   - *Shared surface only:* Same client domain, `tabular_plus_xlsx` (`csv+xlsx`), `layout_or_physics` detection tag, and mention of karst geology.
   - *Why genuinely different:* `task23` multiplies three disjoint inverse-problem estimators (MVES/SISAL simplex unmixing, Cao power-law variance-mean network tomography, DirectLiNGAM causal order) under `policy_pdf_only` to pick one highest-efficiency proposal (`rank_n_name_one`). `task33 v12` has `operational_records_only`, 1 max estimation step (paired with 3C `O(2)` instrument calibration and straddle-packer Darcy diffusivity `r^2 / (4 D_h)` event linkage), `csv+py+xlsx` deliverables, and a non-additive 3-subsystem minimum-cost turnkey package set-cover (`Package P4`).

*(Note on decision-form neighbor: `ag_task3 v2 [READY]`, `sim=0.099`, shares `monitoring_rule_with_alerts`, but sits in `epidemiology-public-health` under `policy_pdf_only` with `pptx+xlsx` deliverables and three epidemiological rate-adjustment mechanisms completely unrelated to `task33 v12`.)*

---

## Required Changes

None -- `Verdict: UNIQUE` clears Stage 2 design mode for `/build`.

### Non-Blocking Stage 3 Build Guardrails (To Preserve `UNIQUE` at Stage 4 Pack-Mode Audit)

1. Keep `cpgbo_2027_telemetry_spec.txt` strictly an operational tolerance specification (plain `.txt`, no policy-charter PDF framing, no method hints, and zero mention of `C_RV`, `log-RMSE`, `VR90`, or any model-selection rule).
2. In `submission.md` and `cpgbo_observatory_qa_workbook_2027.xlsx`, present Step 1 as instrument coordinate-frame orientation and polarity calibration (not an econometric estimator) and frame `C_RV`, empirical `r^2 / (4 D_h)` ridge collapse, and whitened `VR90` strictly as physical verification checks refuting invalid assumptions, never as a selection contest or Gen-1 `F1/F2/F3` closeout table.
3. Re-invoke `duplicate-auditor` in `pack` mode at Stage 4 once `target.zip` and `submission.md` are built so their live MD5s are stamped for `gates.py dup_audit`.
