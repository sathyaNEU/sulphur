# Duplicate & Anti-Template Audit Report — `ag_task4` (Architecture `v6`)

- **Verdict: UNIQUE**
- **Mode:** `design` (Stage 2, pre-pack generation)
- **Date:** `2026-12-18` (UTC `2026-12-19T00:39Z`)
- **Task:** `ag_task4` (`urban-regional-science` / `accessibility-agglomeration-location-analysis` / `opportunity-sizing-decision`)
- **World:** Nordwestschweizer Verkehrs- und Raumplanungsdirektion (NVRD), Basel & Nordwestschweiz, Switzerland (`CHF`)
- **Architecture:** `v6`
- **Fellow ID:** `d1b48eec-a3bc-463b-8b68-12075d238b7f`
- **Mechanical Gate Exit Codes (all run live):**
  - `portfolio_audit.py digest`: exit `0` (31 full task skeletons refreshed in `.claude/skills/fingerprint/corpus/portfolio_skeletons.md`)
  - `portfolio_audit.py check ag_task4 --enforce`: exit `0` (`PASS`; max sim `0.16` vs `ag_task1 v7`)
  - `template_check.py ag_task4`: exit `0` (`PASS`; nearest match `1/7` `unit_grain` only)
  - `skeleton.py check ag_task4`: exit `0` (`PASS`; severity `none` across all cards and client library)
  - `guard.py heart ag_task4`: exit `0` (`PASS`; max driver sim `0.04`)
  - `voice-check.py ag_task4`: exit `0` (`PASS`; 31/31 checks, 553 chars, 0/9 anti-templating signals, `where | summary | html+xlsx`)
  - `precut.py ag_task4`: exit `0` (`PASS`; 125 checks, 0 FAIL, 2 expected pre-Stage-3 WARNs for `checks.py` and `effort.json`)
  - `ag_task4/generator/core.py`: exit `0` (`CORE PASS level 5`; 12/12 binding knapsack flips, 0/1,728 Cartesian flips, 96.3% Phase-1 cap utilization)

## Stamped Artifact MD5s

- `prompt.txt md5: 07b54f51dcc01f24171d7c5b31beb2b7`
- `DESIGN_NOTE.md md5: 4e70ce928506f52a5f3a25555912274c`
- `generator/core.py md5: 3096309cff86a834025cf87b69ae1722`
- `cards/ag_task4.json md5: 020e77c5f7c61e2534147e08d601266d`
- `pipeline.json md5: 35659562e435e8b5052f4e0e9841e3b2`
- `target.zip md5: none (Stage 2 design)`
- `submission.md md5: none (Stage 2 design)`

---

## Reconstructed 5-Line Domain-Free Solving Path

1. **Data design & business realism:** One unified synthetic regional process-mirror archive (`build_basel_universe`) spanning six radial infrastructure corridors, twelve origin sub-zones, six destination districts, six physical crossing-count screenlines observed over 214 operating weekdays (`>46k` count rows + `>42k` timetable trip rows), 36 catchment neighborhoods on a directed physical-barrier pedestrian edge graph with 180 baseline journey-time field audits, and organic non-round cadastral inventories (`4,092` historical and `2,416` candidate parcels across 10 overlapping station zones) linked to a JSON multi-tier corporate ownership tree, plus two unlabelled regional distractors.
2. **Governing document role:** Authentic operational/appropriation artifacts — regional council appropriation minutes (PDF) pinning statutory valuation/discounting/levy definitions, the `BCR >= 1.35` viability floor, and binding Phase-1/Phase-2 net public capital ceilings (`CHF 432.0M` each), paired with a corridor engineering scope dossier (DOCX) and inter-cantonal correspondence (EML) — with zero Gen-2 parameter workbook, zero numbered "3 required forecast targets" checklist, and zero analytical method or model-selection rules filed.
3. **Actual Step 1, Step 2, Step 3 work:**
   - *Step 1:* Zero-parameter convex 3-way matrix balancing (KL-IPF / chi-square GLS / Hellinger) reconciling a 2020 prior origin-destination matrix to complete 2026 origin and destination totals plus six interior physical crossing-count constraints (`0.000%` screenline MAPE vs `20.92%` under standard 2-way IPF).
   - *Step 2:* Zero-parameter, zero-queue deterministic time-expanded multimodal shortest-path routing over published clock-face timetables and a directed physical-barrier pedestrian edge graph (evaluating whether corridor upgrades + hub underpasses cross discrete clock-face transfer pulses, verified against 180 baseline field timings at `0.304 min` vs `11.748 min` RMSE under `IVT + H/2` + Euclidean walk).
   - *Step 3:* Corporate subsidiary-to-ultimate-parent graph traversal over JSON ownership trees coupled with a parametric parcel-redevelopment binary choice model capturing small-lot contiguous city-block anti-commons holdout (`K_ult` interacting with buildable lot footprint across 12 convergent functional forms) integrated over eligible unused floor area.
4. **Combine & decision mechanics:** Non-additive appraisal ratio (`PV_Net_c = 17.41315 * ((N_c * dT_c * 500 * 36 / 60e6) - O_c)`, `K_net_c = K_gross_c - F_c`, `BCR_c = PV_Net_c / K_net_c`) screening out corridors below `BCR >= 1.35` (`Ergolz`, `Leimental`), followed by an exact two-phase 0-1 integer capital knapsack maximizing `sum_{P1} NPV_c + 0.9426 * sum_{P2} NPV_c` under a genuinely binding Phase-1 cap (`CHF 432.0M` ceiling vs `CHF 707.3M` across four viable corridors, allocating `Birstal` + `Rheinfelden` to Phase 1 at `CHF 416.2M = 96.3%` utilization and `Laufental` + `Wiesental` to Phase 2 at `CHF 291.1M`).
5. **Deliverables:** Interactive HTML spatial phasing dashboard (`basel_corridor_phasing_dashboard.html`) and linked multi-tab Excel appraisal workbook (`basel_corridor_appraisal_schedule.xlsx`), requested by type in a crisp 553-character `Where` prompt (`0/9` templating signals).

---

## Step-by-Step Honesty Table

| Step | Declared `skeleton.step_kinds` | Actual work class observed in `core.py` / `DESIGN_NOTE.md` | Honest? | Underlying concept family |
|---|---|---|---|---|
| **Step 1** | `reconciliation_or_entity_linkage` | **0-parameter cross-source conservation reconciliation:** 3-way Bregman/Furness KL-IPF (or chi-square GLS / Hellinger) balancing 2020 OD prior against complete 2026 `(O_i, D_j)` margins and 6 physical Rhine/Birs screenline totals (`evaluate_step1_od`, lines 535-680; 0 fitted parameters, 0 regression). | **YES** | Constrained 3-way biproportional OD matrix balancing (`screenline_constrained_biproportional_od_reconciliation`) — **VIRGIN** |
| **Step 2** | `definition_or_measurement_judgment` | **0-parameter, 0-queue spatial-temporal accessibility measurement:** stateless deterministic time-expanded Swiss *Taktfahrplan* multimodal shortest-path routing over directed rail/river pedestrian-barrier edges (`evaluate_step2_taktfahrplan`, lines 687-820; 0 fitted parameters, 0 queues, 0 capacity carry-forward, 0 `OS-49`). | **YES** | Clock-face timetable synchronization + physical pedestrian-barrier network accessibility (`taktfahrplan_timetable_pulse_and_barrier_walkshed_routing`) — **VIRGIN** |
| **Step 3** | `model_or_estimator_choice` | **SOLE parametric modeling step (1/3):** Swiss *Handelsregister* SPV corporate tree consolidation to distinct ultimate parents per city block (`K_ult`) feeding a footprint-gated block-fragmentation redevelopment choice model (`evaluate_step3_cofin`, lines 827-1022; 12 diverse functional forms converge). | **YES** | Brooks-Lutz anti-commons contiguous city-block lot-assembly holdout + corporate SPV beneficial-ownership consolidation (`contiguous_block_assembly_spv_holdout_fragmentation`) — **VIRGIN** |

**Estimator-factory check:** Exactly **1** of 3 steps (`Step 3`) fits statistical parameters (`<= 1` limit strictly honored). Both Step 1 (0-parameter convex conservation balancing) and Step 2 (0-parameter deterministic network shortest-path measurement) require zero regression, zero MLE, and zero GMM.

---

## Verification of Prior `DUPLICATE_BLOCK` Remediations

| Prior Defect / Watch-Item | Current `v6` Evidence (`core.py` & `DESIGN_NOTE.md`) | Status |
|---|---|---|
| `OS-49` queue/wait carry-forward in Step 2 | Completely removed. `evaluate_step2_taktfahrplan` (lines 687-820) has zero passenger queues, zero vehicle load/crowding feedback, and zero dependence on Step 1 ridership `N_c`. | **ELIMINATED** |
| Emergent Gen-3 `{reconciliation + chronological queue-replay + model}` triad | Completely removed. Zero stateful chronological replay across epochs or days; Step 2 is stateless deterministic timetable + pedestrian-graph shortest-path routing. | **ELIMINATED** |
| Western Norway geographic saturation (`task26 v4`, `task33 v11`, `ag_task6 v2`) | Completely removed. Re-rooted from Bergen/Vestland (`NOK`) to Basel & Nordwestschweiz (`CHF`). Active Switzerland count is only 2 (`dr_task1 v1` Zurich equity quant finance + `ag_task4 v6` Basel regional transit; legacy `ag_task7 v2` from 2026-12-11 is multi-canton hospital risk adjustment). | **ELIMINATED** |
| Non-binding capex caps hiding a flat 3-band threshold lookup | Completely fixed. Live `core.py` confirms 4 corridors clear `BCR >= 1.35` (`CHF 707.3M >> CHF 432.0M` cap); Phase 1 selects `['Birstal', 'Rheinfelden']` at `CHF 416.2M / 432.0M = 96.3%` utilization; dropping S3 alone breaches the cap (`244M + 258M = 502M > 432M`) and evicts `Rheinfelden` to Phase 2; `12/12` drop/OFS/route flips and `0/1,728` Cartesian flips (`0` non-binding cases). | **ELIMINATED** |
| Step 1 hidden OLS/FE regression | Completely removed. Step 1 (`evaluate_step1_od`) is pure 0-parameter 3-way convex matrix balancing (KL-IPF, chi-square GLS, Hellinger). | **ELIMINATED** |
| Urban & Regional Science Domains Fit + prompt cleanliness | Canonical Basel urban/regional-science spatial-network and land-economics problem; `prompt.txt` passes `voice-check.py` 31/31 (`553` chars, `0/9` anti-templating signals, `where | summary | html+xlsx`). | **VERIFIED** |

---

## Seven Holistic Human-Reviewer Duplicate Tests

### Test 1 — Noun-Swap / Full-Skeleton Test: **PASS**
Comparing the 5-line domain-free solving path cold against EVERY returned, approved, `RUNS`, and active `READY` build in `portfolio_skeletons.md`:
- **All 6 Returned Builds (`eb2d6d23`, `c6f70dbb`, `f8e700dc` / `task4 v19`, `2d026b3c` / `ag_task13 v5`, `5f7affd1` / `ag_task4 v5`, `e10c0e38` / `ag_task15 v2`):** Zero structural, doc-frame, step-kind, or methodological overlap. Specifically vs prior `ag_task4 v5` (`5f7affd1`, Prague/CZK water-surcharge Gen-2 charter PDF + param JSON + 3 disjoint GMM panels + 8 statutory tiers): complete clean re-root on geography, subdomain, doc frame, step kinds, algorithms, combine mechanics, question form (`where` vs `how-much`), and deliverables (`html+xlsx` vs `csv+xlsx`).
- **All Approved Builds (`ag_task10 v4`, `task34 v5`, `task38 v5`, `task39 v1`, `task22 v19`, `task26 v4`, `task2 v6`, `task6 v22`, `task9 v6`, `ag_task5 v5`, `task23 v2`, `task20 v6`, `ag_task2 v8`, `task14 v3`, `task457 v1`):** Swapping nouns into `task22 v19` (3 disjoint econometric ID theorems allocated across grid workstreams) or `task26 v4` (Norwegian substation 15-min peak/MVAr/GIS phase timing schedule) transfers zero steps, zero lessons, and zero knapsack optimization mechanics.
- **All Active `RUNS` & Parallel `READY` Builds (`ag_task15 v3`, `dr_task2 v7`, `dr_task3 v4`, `task33 v11`, `ag_task6 v2`, `ag_task1 v7`, `dr_task1 v1`, `ag_task13 v6`, `ag_task14 v15`, `task40 v2`, `task27 v2`, `task13 v7`, `ag_task7 v2`, `task3 v3 [PAUSED]`):** Zero noun-swap collision. Even against the only other `urban-regional-science` card (`task3 v3`, `PAUSED`, Canadian bus door-counter miss & fare-inspection recording effects), zero solving-path or concept overlap exists.

### Test 2 — Step-Kind Honesty & Anti-Estimator-Factory Test: **PASS**
Code inspection of `ag_task4/generator/core.py` proves genuine step-kind heterogeneity:
- Step 1 (`evaluate_step1_od`) is pure 0-parameter convex matrix reconciliation (`reconciliation_or_entity_linkage`).
- Step 2 (`evaluate_step2_taktfahrplan`) is pure 0-parameter, 0-queue deterministic multimodal timetable & pedestrian-barrier shortest-path measurement (`definition_or_measurement_judgment`).
- Step 3 (`evaluate_step3_cofin`) is the **sole** parametric estimation step (`model_or_estimator_choice`), combining *Handelsregister* SPV corporate tree linkage with a footprint-gated block-assembly redevelopment model.
No step disguises a second econometric parameter-recovery trick under a non-modeling label.

### Test 3 — Business Realism vs Disjoint Planted-Puzzle Design Test: **PASS** (with Stage-3 Watch-Items)
- **Unified operational universe:** All three steps operate on one Basel metropolitan geography sharing the six corridors (`Birstal`, `Rheinfelden`, `Laufental`, `Wiesental`, `Ergolz`, `Leimental`), physical rail hubs (`Muttenz_SBB`, `Pratteln_SBB`, `Dornach_Arlesheim`, `Basel_Bad_Bf`, `Liestal_Muttenz`, `Basel_SBB_West`), and overlapping station/employment districts (`Dreispitz`, `St_Johann`, `Muttenz`, `Pratteln`).
- **Non-sterile counts & non-reverse-engineered methods:** Organic 214 operating weekdays (`S_daily` with realistic seasonality and ~2.8% daily variance), non-round cadastral counts (`4,092` historical and `2,416` candidate parcels across blocks of `5-10` lots), zero textbook `N(0,1)` latent indices, and zero reliance on reverse-engineering one author-chosen formula (Step 1: KL-IPF, chi-square GLS, Hellinger all converge; Step 2: deterministic network routing across 12 grid/window/walk-speed/buffer variants converges; Step 3: sigmoid, binary step logit/probit/cloglog, hinge ramp, HHI, and area-spline models all converge with `0/1,728` knapsack flips).
- **Stage-3 Build Watch-Items (non-blocking at Stage 2; MUST be audited strictly in Stage-4 `pack` mode):**
  1. Replace the uniform `6 x 6 x 5 = 180` baseline mystery-rider audit layout (`core.py` lines 344 & 369) with organic per-corridor neighborhood/run counts and ~2-3% realistic incomplete/aborted field audit records in Stage-3 `generate.py`.
  2. Ensure `rhine_birs_screenline_counts_2026.csv` and `timetable_trips_2026.csv` have non-round organic row counts (with authentic weekday/snow/holiday gaps and Swiss Layer-1 mess) and explicit shared relational keys (`service_date`, `corridor_id`, `hub_id`, `line_id`, `screenline_id`, `zone_id`, `block_id`).
  3. Keep `nvrd_council_appropriation_minutes_2026_11.pdf` and `basel_corridor_engineering_dossier.docx` authentic Swiss council minutes / engineering briefs — never a numbered Gen-2 "Three Required Forecast Streams" checklist.

### Test 4 — Concept / Method Family Closure Test (Fellow ID + `OS-01..OS-55` + `BP-01..BP-20`): **PASS**
- **All 20 Closed Concept Families (`BP-01..BP-20`):** Zero matches. Specifically verified that Step 1 (0-parameter deterministic 3-way KL-IPF/GLS updating a 2020 OD prior to mean 2026 margins and screenline totals) is wholly distinct from `BP-08` (`task23 v2` Cao variance-mean power-law network tomography on stochastic fluctuations) and `BP-13` (blind source unmixing: ICA/SOBI/SISAL/deconvolution).
- **All 55 Closed Overused Strategies (`OS-01..OS-55`):** Zero deciding overlaps. Specifically verified:
  - *Step 1 vs `OS-37` / `OS-45`:* `O_2026` and `D_2026` are 100% complete (`O_2026 = T_true.sum(axis=1)` includes cross-border *Grenzganger*, zero differential under-coverage `OS-37`; not current-frame-applied-to-past `OS-45`).
  - *Step 2 vs `OS-49` / `OS-50`:* Zero queues or endogenous ridership congestion (`0% OS-49`); relies jointly on published clock-face timetable synchronization AND physical rail/river pedestrian-barrier graph geometry (not Jensen's inequality on random forecast shocks `OS-50` — even exact nonlinear time-expanded *Taktfahrplan* routing with Euclidean walks earns 0% of Step 2).
  - *Step 3 vs `OS-29` / `OS-32`:* A rich 10-feature parcel-level classifier controlling for every parcel covariate still fails completely because it omits city-block anti-commons lot-assembly holdout (`Brooks & Lutz 2016`) and *Handelsregister* SPV corporate tree consolidation; also distinct from `task40 v2` Step 1 (B2B SaaS billing seat-pool/credit accounting closure vs urban land-assembly anti-commons negotiating-counterparty fragmentation).

### Test 5 — Proactive Emergent Gen-N Portfolio Cap: **PASS**
Audited all 50 active/committed (`APPROVED`, `SUBMITTED`, `RUNS`, `READY`) builds plus `ag_task4 v6`:
- **Full solving-skeleton triple `(doc_frame, declared_step_kinds, combine_archetype)`:** `('contract_and_operational_memos', {reconciliation, definition/measurement, model}, 'budget_allocation_or_schedule')` occurs **1x (UNIQUE)** across the entire portfolio.
- **Deliverable shell (`where | summary | html+xlsx`):** `0` prior occurrences across the entire portfolio (`ag_task15 v3` uses `what | product | csv+html+xlsx`).
- **Portfolio-level diversification note (non-blocking):** The pair `(doc_frame='contract_and_operational_memos', declared_step_kinds={reconciliation, definition/measurement, model})` also appears on `ag_task13 v6 [RUNS]` and `task40 v2 [READY]`. However, a human reviewer inspecting all three side-by-side sees three completely different solving paths, combines, and deliverable families:
  - `ag_task13 v6`: Indiana electric utility billing calendarization + NEM grandfathering forfeiture + 69 kV AC Newton-Raphson loop flow -> `go_hold_stop_on_figure` (`csv+py+xlsx`).
  - `task40 v2`: UK SaaS ARR parent-subsidiary seat-pool closure + contract milestone/ratchet recognition + mixture-cure NRR MLE -> first-quarter covenant crossing forecast (`docx+xlsx`).
  - `ag_task4 v6`: Basel 3-way screenline KL-IPF OD balancing + time-expanded *Taktfahrplan* pedestrian-barrier routing + *Grundbuch* SPV block-assembly holdout -> binding 2-phase 0-1 integer capital knapsack (`html+xlsx`).
  This is NOT a 3rd copy of an emerging template. (Future draws after `ag_task4` should rotate away from `contract_and_operational_memos` + `{reconciliation, definition, model}` toward `operational_records_only` and `attribution_or_causal_analysis` / `decision_or_tradeoff_analysis`.)

### Test 6 — Planted Model-Selection Contest Check: **PASS**
Neither `prompt.txt`, `DESIGN_NOTE.md`, nor any planned governing file in `target/` prescribes a holdout RMSE/MAPE/Brier, BIC, CV, or diagnostic-test contest (`Never filed` explicitly bans any RMSE/BIC/CV selection rule in `target/`). Step 1 enforces physical conservation identities with 0 parameters, Step 2 measures deterministic clock-face timetable + pedestrian-network travel times with 0 parameters (refuting `H/2 + Euclidean` empirically against baseline 2026 field timings), and Step 3's naive rigorous rival actually wins parcel-level 5-fold CV while 12 diverse block-assembly specifications converge without any contest rule.

### Test 7 — Client 19 Accepted Examples Reskin Check: **PASS**
Compared against all 17 handbook examples (`handbook:1..17`), both Dec-7 review guide examples (`guide:fx-hedges`, `guide:retail-media`), and all `html:*` / `review:*` entries in `client_skeletons.json` (specifically checking transit-domain `handbook:5` Bus Service Recovery Fund and `handbook:3` Nominate Band 5). `skeleton.py check ag_task4` passes with `severity: none`, and manual inspection confirms zero reskin of any deciding lesson, resolving move, or decision frame.

---

## Nearest 3 Portfolio Neighbors

1. **`ag_task1 v7 [READY]`** (`quantitative-finance` / `forecasting`, Sydney `AUD`, `portfolio_audit sim=0.16`, `jacc=0.32, cos=0.06`):
   - *Shared coarse tags:* `contract_and_operational_memos`, `budget_allocation_or_schedule` coarse combine bucket.
   - *Why genuinely different:* `ag_task1` forecasts 4 quarterly volatility-targeted ASX market-neutral fund returns (reconciled AUD trading alpha + dividend/franking carry + forward active volatility) against a +195 bps performance-fee hurdle (`csv+py+xlsx`), sharing zero spatial-network, matrix-balancing, timetable, land-economics, or 0-1 integer knapsack structure with `ag_task4`.
2. **`dr_task1 v1 [READY]`** (`quantitative-finance` / `opportunity-sizing-decision`, Zurich `CHF`, `portfolio_audit sim=0.15`, `jacc=0.32, cos=0.05`):
   - *Shared coarse tags:* Switzerland/`CHF`, `constrained_allocation_or_schedule` card tag.
   - *Why genuinely different:* `dr_task1` sizes a single institutional equity mandate across 5 discrete AUM tiers clearing a 95% LCB floor via prime-broker omnibus fill stripping, exogenous peer-flow cross-impact tensors, and asymmetric VRP dispersion (`operational_records_only`, `pptx+xlsx`). Zero step, doc-frame, combine, or deliverable overlap with Basel corridor mobility-hub phasing.
3. **`task26 v4 [APPROVED]`** (`energy-systems-utilities` / `etl`, Western Norway `NOK`, `portfolio_audit sim=0.14`, `jacc=0.29, cos=0.07`):
   - *Shared coarse tags:* `budget_allocation_or_schedule` coarse combine bucket (multi-unit infrastructure capital timing).
   - *Why genuinely different:* `task26` schedules Norwegian distribution substation firm-capacity relief by threshold-exceedance year from 15-min coincident peak MW, switched-capacitor MVAr, and drifted GIS phase imbalance (`policy_pdf_plus_param_file`, `csv+xlsx`), whereas `ag_task4` solves a binding 2-phase 0-1 integer capital knapsack in Basel driven by 3-way screenline KL-IPF, clock-face *Taktfahrplan*/pedestrian-barrier routing, and *Grundbuch* SPV block-assembly holdout (`html+xlsx`).

---

## Required Changes

None required at Stage 2 (`Verdict: UNIQUE`). Observe the three non-blocking Stage-3 build watch-items listed under Test 3 above (organic non-uniform baseline mystery-rider audit counts, non-round messy large CSVs with shared relational keys, and authentic non-Gen-2 council minutes prose), and run `duplicate-auditor` again in **`pack` mode** at Stage 4 on the cut `target.zip` and `submission.md` before `READY`/upload.

**Verdict: UNIQUE**
