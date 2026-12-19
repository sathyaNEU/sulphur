# Cold Fellow-Portfolio Duplicate & Gen-N Recipe Audit Report

- **Verdict:** `Verdict: UNIQUE`
- **Mode:** `pack` (Stage-4 Pass-3 cold audit on cut bundle)
- **Date:** `2026-12-19`
- **Fellow ID:** `d1b48eec-a3bc-463b-8b68-12075d238b7f`
- **Task:** `ag_task4` (Basel-Nordwestschweiz Corridor Mobility Hub Capital Phasing)
- **Architecture:** `v6` (Pass-3)
- **Mechanical `portfolio_audit.py check ag_task4 --enforce` exit code:** `0` (`PASS`, max similarity `0.18` vs `ag_task1 v7 [READY]`)
- **Mechanical `template_check.py ag_task4` exit code:** `0` (`PASS`)
- **Supplemental mechanical audits:** `guard.py check` exit `0` (max driver cosine `0.04`), `skeleton.py check` exit `0` (`severity: none`), `construction_tells.py` exit `0` (`0` tells), `audit_containers.py` exit `0` (`0 FAIL, 0 WARN`)

## Stamped Pass-3 MD5 Hashes (Verified Directly on Disk)

- `prompt.txt md5: 07b54f51dcc01f24171d7c5b31beb2b7`
- `target.zip md5: 77916a01a68bb3d57a5b45389021fe79`
- `golden.zip md5: aaa3ed2128771d12cff9ae03608d896e`
- `submission.md md5: afbc89d56fef23e6218747468c1025e3`
- `DESIGN_NOTE.md md5: 0b8a0a77820803ae24ce723256e8d5c6`
- `.claude/skills/fingerprint/cards/ag_task4.json md5: 32071fb91396522a426af01f9d17b2b1`

## Reconstructed 5-Line Domain-Free Solving Path (All Nouns Stripped)

1. **Line 1 — Data design & business realism:** One unified, multi-format operational dataset (15 files across 8 formats: `.pdf`, `.docx`, `.eml`, `.csv`, `.tsv`, `.sqlite`, `.xlsx`, `.json`) built on one coupled 6-corridor metropolitan universe (12 origin zones, 6 destination districts, 6 physical cordon counters across an organic 214-weekday operating calendar, 36 spatial neighborhood catchments on a directed street/barrier graph, 194 field journey-time runs with 5 aborted tickets, 7,018 raw / 6,508 eligible cadastral land parcels linked to a 6,902-entity shuffled-UID 3-tier corporate ownership DAG, and 2 unlabelled regional distractors). Non-round organic counts (`45,877` and `42,922` rows in the two large messy CSVs, `194` field runs, `4,396`/`2,622` parcels, `6,902` entities) and process-native hygiene (umlaut/ASCII normalization, UID punctuation/whitespace normalization, calendar filtering, APC status/retry cleanup, aborted run exclusion, heritage and >=60% built-out parcel screening). Zero disjoint `simulate_world1/2/3` panels, zero sterile balanced round grids, zero textbook `N(0,1)` latent risk indices.
2. **Line 2 — Governing document role:** A 2-page inter-cantonal appropriation resolution PDF, an engineering feasibility DOCX dossier, and a 2-message operational data-close email chain. Documents define ONLY statutory appraisal WHAT estimands, appraisal constants, accounting-cycle horizon (Section 2.3), viability hurdle, binding phase budget ceilings, and engineering package parameters. Zero numbered estimator targets, zero Provisional-vs-Ratified Excel parameter workbook, zero model-selection contest.
3. **Line 3 — Step 1, Step 2, Step 3 actual work:**
   - *Step 1:* Clean operational cordon logs, harmonize zone labels, and solve a **0-parameter convex 3-way matrix-balancing problem** (KL-IPF / non-negative weighted GLS QP / minimum Hellinger distance) reconciling an outdated 12x6 origin-destination baseline to updated origin totals, destination totals, and 6 physical screenline cordon totals simultaneously.
   - *Step 2:* Build a directed pedestrian-barrier network from SQLite edges (`EXISTING_2026` vs `POST_UPGRADE_NEW`), join core-weekday clock-face timetables (`WEEKDAY_CORE`), validate baseline scheduled door-to-door timings against 189 complete pre-upgrade field timings, and evaluate exact **0-parameter, 0-queue** time-expanded scheduled door-to-door travel-time savings across morning-peak departure ticks.
   - *Step 3:* Filter eligible non-heritage under-utilized parcels (`<60%` built-out), normalize corporate IDs and recursively traverse a 3-tier corporate ownership DAG (`6,902` entities) to compute distinct ultimate-parent owner counts (`K_ult`) per contiguous city block, verify the historical small-lot single-parent vs fragmented redevelopment gap, and fit a footprint-gated block-assembly binary regression (sole parametric model in the task) to project full-cycle co-financing across candidate blocks.
4. **Line 4 — Combine & decision mechanics:** Compute each corridor's non-additive ratio (`PV_Net / (K_gross - F_c)`) against a single viability hurdle (`1.35`), then solve an **exact 0-1 integer two-phase capital knapsack** maximizing discounted Program NPV (`sum_{P1} NPV + 0.94260 * sum_{P2} NPV`) under a genuinely binding Phase-1 net public capital ceiling (`CHF 432.0M` where 4 viable corridors total `CHF 707.3M`; optimal Phase 1 uses `CHF 416.2M` = `96.3%` capacity).
5. **Line 5 — Deliverables:** One self-contained interactive HTML spatial phasing dashboard (`basel_corridor_phasing_dashboard.html`) and one live formula-driven 5-tab Excel appraisal workbook (`basel_corridor_appraisal_schedule.xlsx`).

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` / `pack.py` / `submission.md` | Honest? | Concept family |
|---|---|---|---|---|
| Step 1 | `reconciliation_or_entity_linkage` | 0-parameter convex 3-way `(O, D, S)` matrix balancing (`_ipf_3way_kl` / `_reconcile_chi2_gls` / `_reconcile_hellinger`) after APC log and umlaut/ASCII cleanup (`Est#=0`) | **Yes** | `screenline_biproportional_od_reconciliation` (virgin) |
| Step 2 | `definition_or_measurement_judgment` | 0-parameter, 0-queue exact time-expanded clock-face timetable & directed pedestrian-barrier Dijkstra measurement (`_door_to_door_transfer_time`) validated against 189 complete baseline field audits (`Est#=0`) | **Yes** | `time_expanded_clockface_barrier_routing` (virgin) |
| Step 3 | `model_or_estimator_choice` | Sole parametric step: Swiss `CHE` UID corporate SPV DAG ultimate-parent resolution (`6,902` entities) + footprint-gated contiguous city-block lot-assembly binary regression (`_fit_joint_sigmoid_mle`, with step-logit, probit, cloglog, hinge, HHI, and spline variants; `Est#=1`). *(Note: mechanical `portfolio_audit.py` tagged Step 3 as `rule_definition_judgment` due to RPG Art. 5 statutory wording; human audit confirms the author's card honestly declares Step 3 as the sole `model_or_estimator_choice` step.)* | **Yes** | `contiguous_block_spv_assembly_holdout` (virgin) |

## Pass-3 Specific Pack & Golden Deliverable Verification

1. **`nvrd_council_appropriation_minutes_2026_11.pdf` Section 2.3 accounting pin:** Inspected in full from `target.zip`. Section 2.3 pins strictly a statutory accounting-horizon WHAT rule: crediting the full post-rezoning buildout redevelopment cycle (matching the 8-year 2016-2024 historical buildout window without pro-rata 4-year cash-receipt truncation) as an upfront credit against gross capital outlay (`K_net_c = K_gross_c - F_c`). It contains **zero** model-selection contest cues (no RMSE/MAPE/Brier/BIC/CV prescription), **zero** method hints, and **zero** Gen-2 template signature (no numbered estimator forecast table, no provisional-vs-ratified parameter sheet, no discrete tier-lookup table).
2. **`basel_handelsregister_holdings.json` integrity and realism:** Inspected directly from `target.zip`. Contains exactly **`6,902` unique authentic Swiss corporate entities** (`6,902` unique UIDs, `6,902` unique realistic German/Swiss real-estate company names, `0` placeholder tokens such as `SPV_1` or `Entity 123`), forming a 3-tier corporate ownership DAG (`3,305` depth-0 ultimate holding roots, `2,740` depth-1 subsidiaries, `857` depth-2 SPVs). UIDs are uniformly shuffled across the 9-digit range `CHE-101.003.825` to `CHE-497.949.762`: all 10 historical/candidate zones span `~101M..497M` (zone medians `276M..315M`) and `Child UID < Parent UID` occurs `1,816` times vs `Child UID > Parent UID` `1,781` times (`50.5% / 49.5%`), proving zero block-order or hierarchy-order numeric leakage.
3. **Pass-3 golden deliverables (`golden.zip` — `html+xlsx`):** Both deliverables inspected in full.
   - `basel_corridor_appraisal_schedule.xlsx`: 5 executive tabs (`Executive Phasing`, `Corridor Demand Base`, `Taktfahrplan Time Savings`, `Station-Area Co-Financing`, `Appraisal Inputs`), live cross-sheet Excel formulas linking demand, time savings, co-financing, statutory constants, Public BCR, and binding two-phase capital/NPV totals (`CHF 416.2M / CHF 432.0M = 96.3%`, discounted Program NPV `CHF 698.4M`), passing `audit_containers.py` with `0 FAIL, 0 WARN`.
   - `basel_corridor_phasing_dashboard.html`: 12,567-byte self-contained interactive executive spatial phasing dashboard displaying phase summary KPIs, BCR vs ARE floor comparison, binding capital envelope gauges, interactive corridor filter table, and three concise domain appraisal takeaways.
   - **Zero** retired template closeout devices (`F1`/`F2`/`F3` closed-archive tables, drop-one lattices, Cartesian `0/N` method grids) appear in either deliverable.

## Holistic Human-Reviewer Duplicate Tests (1 to 7)

### Test 1 — Noun-Swap / Full-Skeleton Test (All Scenarios + Parallel Sessions): **PASS**
- **vs Returned Gen-1 & Gen-2 Builds (`eb2d6d23`, `c6f70dbb`, `f8e700dc` / `task4 v19`, `2d026b3c` / `ag_task13 v5`, `5f7affd1` / `ag_task4 v5`, `e10c0e38` / `ag_task15 v2`):** Complete structural departure. Every returned Gen-2 build (including retired `ag_task4 v5` / `5f7affd1` in Prague/CZK) used a policy PDF + parameter file + 3 disjoint simulated econometric panels (`estimator_recovery x 3`) substituted into a discrete tier table or GO/HOLD/STOP gates (`csv/json+xlsx`). `ag_task4 v6` replaces every element: unified Basel multi-modal pack, 0-param 3-way OD matrix balancing + 0-param time-expanded directed-graph timetable routing + 1 corporate-DAG lot-assembly model -> binding 2-phase 0-1 integer capital knapsack -> `html+xlsx`.
- **vs Approved Builds (`ag_task10 v4`, `task34 v5`, `task38 v5`, `task39 v1`, `task22 v19`, `task26 v4`, `task2 v6`, `task6 v22`, `task9 v6`, `ag_task5 v5`, `task23 v2`, `task20 v6`, `ag_task2 v8`, `task14 v3`, `task457 v1`):** No approved build combines 3-way screenline KL-IPF, clock-face *Taktfahrplan* pedestrian-barrier routing, corporate SPV block-assembly holdout, or a binding two-phase discounted-NPV 0-1 knapsack. Capital-allocation approved builds (`ag_task10 v4`, `task34 v5`, `task22 v19`, `task26 v4`) operate on completely different mechanisms (chain-ladder/competing risks, credit PD states, 3 econometric identification estimators, substation load/MVAr/phase shares).
- **vs Parallel `READY`/`RUNS` Builds (`ag_task1 v7`, `ag_task13 v6`, `ag_task15 v3`, `dr_task1 v1`, `dr_task2 v7`, `dr_task3 v4`, `task33 v11`, `task40 v4`, `ag_task14 v15`):** Maximum mechanical portfolio similarity across all 50 active/committed peers is `0.18` (`ag_task1 v7`), and `guard.py` max driver cosine is `0.04`. Although `dr_task1 v1` shares Switzerland/CHF geography (Zurich financial endowment), its domain (`quantitative-finance`), mechanisms (omnibus execution fills, peer-flow cross-impact tensor, VRP dispersion), combine (`max_tier_clearing_floor`), and deliverables (`pptx+xlsx`) share zero solving path with `ag_task4 v6`. Swapping industry nouns into any portfolio task fails completely.

### Test 2 — Step-Kind Honesty & Anti-Estimator-Factory Test: **PASS**
- Direct code inspection of `ag_task4/generator/core.py` confirms strictly **1** parametric statistical estimation step (Step 3: `_fit_joint_sigmoid_mle` / block-assembly binary regression) alongside **2** genuinely 0-parameter spatial/operational steps: Step 1 (3-way constrained convex OD balancing `_ipf_3way_kl`) and Step 2 (deterministic time-expanded clock-face timetable & directed pedestrian-barrier shortest-path routing `_door_to_door_transfer_time`).
- All three declared `skeleton.step_kinds` (`reconciliation_or_entity_linkage`, `definition_or_measurement_judgment`, `model_or_estimator_choice`) are 100% honest and distinct. Zero disguised estimator-recovery factory.

### Test 3 — Business Realism vs Disjoint Planted-Puzzle Design Test: **PASS**
- All 15 files across 8 formats (`pdf`, `docx`, `eml`, `csv`, `tsv`, `sqlite`, `xlsx`, `json`) are cut from ONE coupled Basel-Nordwestschweiz urban universe (`build_basel_universe`) with realistic Swiss benchmarks (*VSS SN 641 820*, *SN 640 070*, *ARE*, *RPG Art. 5*, *LV95* coordinates, authentic Basel/BL/AG/SO/DE place names and corporate legal forms).
- Non-round organic counts (`45,877` APC rows across `214` Basel holidays-excluded weekdays, `42,922` timetable rows across 3 calendars, `194` uneven mystery-rider runs with `5` aborted field tickets, `4,396`/`2,622` cadastral parcels with `102`/`69` heritage and `202`/`137` built-out exclusions, `6,902` shuffled-UID corporate entities) and zero sterile round grids or `N(0,1)` latent risk indices.
- Minor observation (non-blocking): `rhine_birs_screenline_counts_2026.csv` includes `TEST_RUN`/`CALIBRATION_FAULT` rows and `400` retry duplicate `vehicle_run_id`s, but date formats are uniformly ISO (zero `DD/MM/YYYY` boilerplate), there is no Provisional-vs-Ratified Excel sheet or dated unit cutover, and Layer-1 hygiene is dominated by domain-authentic Swiss cadastre/umlaut/calendar/UID/audit-status realism (`construction_tells.py`: `0` tells; `template_check.py`: `PASS`).

### Test 4 — Concept / Method Family Closure Test (Across Fellow ID + OS-01..55 + BP-01..20): **PASS**
- Checked all three steps against all 20 banned concept families (`BP-01`..`BP-20`), all 12 Fellow-ID retired lessons, all approved/runs concepts, and all 55 client Overused Stumping Strategies (`OS-01`..`OS-55`):
  - **Step 1 (3-way screenline KL-IPF OD balancing):** Zero overlap with `BP-01..20` or `OS-01..55` (complete 2026 origin totals including *Grenzganger* border gates -> not `OS-37`; physical conservation balancing -> not `OS-36`, `OS-42`, `OS-45`).
  - **Step 2 (0-queue time-expanded *Taktfahrplan* + directed pedestrian-barrier routing):** Zero overlap with `BP-01..20` or `OS-01..55` (explicitly zero queues, zero vehicle loads, zero endogenous capacity feedback -> `0% OS-49`; not `OS-20` or `OS-50`).
  - **Step 3 (Brooks-Lutz contiguous city-block lot-assembly holdout + recursive *Handelsregister* SPV tree):** Zero overlap with `BP-01..20` or `OS-01..55` (anti-commons multi-owner holdout over corporate ownership DAG -> distinct from `OS-01..14`, `OS-29..35`, `OS-53`, and `BP-18..20`).
- Mechanical `portfolio_audit.py` reports `concept_families: []` and `skeleton.py` reports `severity: none`.

### Test 5 — Proactive Emergent Gen-N Portfolio Cap: **PASS**
- Audited across all 50 `APPROVED`, `SUBMITTED`, `RUNS`, and `READY` builds in `portfolio_skeletons.md`:
  - Exact `(doc_frame, step_work_multiset, combine_archetype)` tuple: **0 peer matches** across all 50 builds.
  - Exact deliverable archetype (`html+xlsx`): **0 peer matches** across all 50 builds.
  - `(doc_frame, combine_archetype)` (`contract_and_operational_memos` + `multi_period_forecast`): only **1 peer match** (`dr_task3 v4`, a lab technician staffing forecast using signed-graph clustering + ISO 2859-1 OC curve + Fork-Join queue replay + `py+xlsx`).
  - Importantly, `ag_task4 v6` breaks explicitly away from the recent post-2026-12-17 chronological-replay cluster (`ag_task13 v6`, `ag_task15 v3`, `dr_task2 v7`, `dr_task3 v4`, `task33 v11`, `task40 v4`): `ag_task4 v6` uses **zero chronological event/queue/wallet/DAG replay** and introduces a genuinely unique **binding two-phase 0-1 integer capital knapsack** combine structure.
  - Although mechanical `portfolio_audit.py` lists 3 peers (`ag_task1 v7`, `ag_task13 v6`, `ag_task15 v3`) on `(doc_frame, step_work_multiset)` because its heuristic mis-tagged Step 3 as `rule_definition_judgment`, human audit confirms `ag_task4 v6` has `Est#=1` (vs `Est#=0` on all three peers), a completely different combine structure, zero chronological replay, and unique `html+xlsx` deliverables — not a 3rd copy of any emerging pattern.

### Test 6 — Planted Model-Selection Contest Check: **PASS**
- Inspected `nvrd_council_appropriation_minutes_2026_11.pdf` (including Pass-3 Section 2.3), `basel_corridor_engineering_dossier.docx`, `nvrd_planning_correspondence.eml`, `DESIGN_NOTE.md`, `submission.md`, and both deliverables in `golden.zip`.
- Zero governing documents or memos prescribe an RMSE, MAPE, Brier, BIC, AIC, CV, or diagnostic-test contest to pick an author's planted formula.
- All three verification diagnostics are grounded empirical/physical checks (Step 1 exact screenline conservation identity, Step 2 pre-upgrade baseline field-audit timing validation of published timetables & pedestrian paths, Step 3 empirical historical multi-SPV single-parent vs fragmented redevelopment gap), and 12 diverse defensible specifications per step (1,728 Cartesian triples) all file the identical binding knapsack schedule with 0 flips. `template_check.py` exits `0`.

### Test 7 — Client 19 Accepted Examples Reskin Check: **PASS**
- Compared against all 19 accepted client examples in `client_skeletons.json` (`handbook:1`..`handbook:17`, `guide:fx-hedges`, `guide:retail-media`) plus all `html:*` and `review:*` entries.
- None of the 19 client examples use 3-way screenline-constrained OD balancing, time-expanded clock-face transit pulse + pedestrian-barrier routing, corporate SPV tree ultimate-parent lot-assembly holdout, or a binding two-phase 0-1 integer capital knapsack. Superficial thematic neighbors (`handbook:5` bus elasticity IV, `handbook:13` two-winter bed sizing via closure diversion) share zero deciding lessons, resolving moves, or decision frames (`skeleton.py` `severity: none`).

## Nearest 3 Portfolio Neighbors

1. **`ag_task1 v7 [READY]`** (mechanical `sim=0.18`, `jacc=0.37`, `cos=0.07`; `quantitative-finance` / `forecasting`):
   - *Why mechanically nearest:* Shares `contract_and_operational_memos` document style and a multi-period appraisal horizon, plus 2/7 coarse template tags (`combination_structure`, `unit_grain`).
   - *Why genuinely different:* Single Australian ASX market-neutral equity fund reconciling trading alpha, franking-credit dividend carry, and active volatility against a quarterly +195 bps fee hurdle (`csv+py+xlsx`), vs Basel regional urban corridor OD matrix balancing, clock-face timetable/pedestrian-barrier routing, corporate SPV land-assembly MLE, and a binding two-phase 0-1 integer capital knapsack (`html+xlsx`). Zero overlapping steps, data structures, or combine mechanics.
2. **`task31 v3 [READY]`** (mechanical `sim=0.13`, `jacc=0.25`, `cos=0.06`; `supply-chain-logistics`):
   - *Why mechanically nearest:* Shares `contract_and_operational_memos` document style and coupled operational records.
   - *Why genuinely different:* Supply-chain logistics tier/dial substitution packaged as `tabular_plus_xlsx`; zero overlap in spatial OD reconciliation, clock-face transit pulse routing, corporate SPV lot-assembly holdout, or two-phase integer knapsack capital sequencing.
3. **`task33 v11 [RUNS]`** (mechanical `sim=0.13`, `jacc=0.23`, `cos=0.07`; `physical-environmental-sciences` / `data-quality-monitoring`):
   - *Why mechanically nearest:* Shares `contract_and_operational_memos` and one reconciliation step.
   - *Why genuinely different:* Norwegian air-quality telemetry accreditation across 10 conformance gates (`docx+csv+xlsx`) using span-gas cylinder decay, watchdog depot queue replay, and AR(1) block cumulant deconvolution — completely orthogonal to Basel corridor phasing (`html+xlsx`) with zero queues and zero cumulant deconvolution.
- *(Note on geography & `doc+combine` peers: `dr_task3 v4 [RUNS]` at `sim=0.12` is a US laboratory staffing forecast with Fork-Join queue replay and `py+xlsx`; `dr_task1 v1 [READY]` shares Switzerland/CHF geography in Zurich quantitative finance but differs completely in domain, all 3 mechanisms, combine structure, and `pptx+xlsx` deliverables.)*

## Required Changes

None. All 7 holistic human-reviewer duplicate, anti-template, Gen-N, OS-01..55, BP-01..20, and planted-contest tests **PASS**, and all mechanical gates exit `0`. Approved for Stage-4 sign-off as `Verdict: UNIQUE`.
