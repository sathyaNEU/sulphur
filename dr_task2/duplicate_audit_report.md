# Duplicate, Anti-Template & Realism Audit Report — `dr_task2` (Architecture 9)

- **Verdict:** `Verdict: UNIQUE`
- **Mode:** `pack`
- **Date:** 2026-12-19
- **Task:** `dr_task2` (Vlaamse Industriele Emissie- en Saneringsraad — Antwerp-Ghent Industrial Corridor 2027 Mandatory Continuous Containment Order Certification)
- **Architecture:** `v9` (Architecture 9)
- **Fellow ID:** `d1b48eec-a3bc-463b-8b68-12075d238b7f`
- **Mechanical Gate Exit Codes:**
  - `portfolio_audit.py check dr_task2 --enforce`: `0` (`PASS`; nearest `ag_task4 v6` sim=`0.12`, jacc=`0.23`, cos=`0.05`)
  - `template_check.py dr_task2 --enforce`: `0` (`PASS`; nearest `task457 v1` `0/7` matches)
  - `skeleton.py check dr_task2 --enforce`: `0` (`PASS`; `0` overlap on lessons, mechanisms, moves, or decision form)
  - `construction_tells.py dr_task2`: `0` (`PASS`; `0` construction tells found)

## Stamped Final Artifact MD5s (Verified Directly on Disk)

- `target.zip md5: 312744c76732f3c5414fa19b38afc848` (`dr_task2/target.zip`, 12/12 files byte-identical to unpacked `dr_task2/target/`)
- `viesr_2027_containment_order_golden.zip md5: 56230057bb97c5009d6e354d879b7d15` (`dr_task2/viesr_2027_containment_order_golden.zip`, 3/3 files byte-identical to unpacked `dr_task2/golden/`)
- `generator/core.py md5: 166bcceedbd08d4332a483631174a0cf` (`dr_task2/generator/core.py`)
- `prompt.txt md5: 9101c3cec9d021c49703f3d519f9437e` (`dr_task2/prompt.txt`)
- `submission.md md5: a4613cd544be7eec749f5e6b3fdfdce4` (`dr_task2/submission.md`)

---

## Reconstructed 5-Line Domain-Free Solving Path (All Nouns Stripped)

1. **Data design & business realism:** One unified coupled 14-site operational universe over a closed 365-day calendar driven by a single shared 4-station 10-minute ambient environment telemetry spine (`210,240` rows with `1,825` organic single-station `TELEM_DROP` gaps, 34 storm rainfall totals, and diurnal/seasonal temperatures) and a single shared daily operational/outage schedule (`5,110` rows with `170` scheduled `MAINT_TURNAROUND` days coupling across Steps 1 and 3), joined to an HTML regulatory asset register (`14` sites, `18` perimeter sensors, `4` met masts, `14` distinct parcel/active-zone polygons), `310` perimeter event arrivals (`294` valid across `223` unique multi-sensor episodes, `16` `CAL_SPAN`), `8,844` irregular shuffled spatial elevation points (`569–701` non-round points per site across 6 zone classes including non-target courtyards/roads/parking), `28` NDJSON drainage-asset records, `488` storm-event aggregate catchment inflow logs (`476` valid, `12` `AUDIT_HOLD`), and `11,067` chronologically interleaved 5-variable shift telemetry records (`10,915` valid, `96` `CAL_SPAN`, `56` `MAINT_TURNAROUND`), plus two completely unlabelled domain-native non-CSV distractors (`.xlsx`, `.txt`).
2. **Governing document role:** Zero policy PDF and zero JSON/XLSX parameter/tier workbook. Governance is split authentically across three operational artifacts: a plain-text compliance memo (`viesr_permit_compliance_memos_2026.txt`) stating the archive cutoff, three physically incommensurable statutory ceilings, and logical-OR certification; a 4-message multi-author MIME email thread (`viesr_enforcement_counsel_thread_2026.eml`) resolving deduplication, outage exclusions, active-polygon scoping vs whole-parcel volumes, and CET/UTC timestamp conventions; and an HTML agency asset/permit register (`viesr_facility_permit_register.html`). No document prescribes an algorithm or sets up a model-selection contest.
3. **Actual step work (3 genuinely heterogeneous analytical disciplines):**
   - **Step 1:** Deterministic 2D backward kinematic advection integration through the interpolated 4-station 10-minute velocity field to link `223` deduplicated multi-sensor alarm episodes back to originating physical sites (zero regression, zero MLE/GMM), verified by two-sensor crossing consistency (`8.5%` vs `95.8%` disagreement) and scheduled-outage non-attribution (`0.00%` vs `4.04%`).
   - **Step 2:** Deterministic 2D terrain-surface interpolation from irregular elevation point clouds (`m TAW`), hydrological depression-overflow conditioning (Priority-Flood / Planchon-Darboux / breaching), and overland flow routing (D8 / D4 / MFD) scoped strictly to each site's legally defined active sub-polygon (excluding non-chemical aprons/courtyards), verified against observed 34-storm whole-parcel sump capture (`3.5%` vs `14.6–15.7%` relative RMSE; zero regression, zero MLE/GMM).
   - **Step 3:** High-breakdown joint multivariate regression and residual-scatter screening (Multivariate LTS / Joint-MCD / Multivariate S / MM — sole statistical estimation step) of 5 co-emitted physical-scale stack analytes on bounded shift load (`<= 98.0%`) and 8-hour regional ambient temperature against the statutory 99% `chi2(5) = 15.086` boundary, defeating high-leverage multivariate masking while clearing lawful high-load winter campaigns, verified via clean low-load (`<76%`) core covariance consistency (`0.148` vs `0.360–0.798`).
4. **Combine & decision mechanics:** **Logical OR (`multistatute_conjunctive_compliance_audit`)** evaluated unrounded with inclusive `>=` ceilings across three physically incommensurable statutory units (`events/yr`, `% active yard area`, `% off-regime shifts`) — zero cross-pathway addition, weighting, multiplication, scalar index, or tier-table substitution. Certifies exact 6-of-14 enforcement roster (`FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10`) and clears 8 sites including one dedicated false-positive guard per gate (`FAC-11`, `FAC-06`, `FAC-13`).
5. **Deliverables:** `csv + html + xlsx` — enforcement portal CSV register (`viesr_2027_facility_compliance_register.csv`), interactive filterable/sortable SVG-backed HTML inspection dossier (`viesr_2027_containment_order_dossier.html`), and 6-tab formula-driven Excel audit workbook (`viesr_2027_compliance_audit_workbook.xlsx`).

---

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` / `target.zip` / `submission.md` | Honest? | Underlying concept family |
|---|---|---|---|---|
| Step 1 | `reconciliation_or_entity_linkage` | 2D multi-mast kinematic back-trajectory ODE integration (`_integrate_wind_series`) linking `223` multi-station perimeter episodes to `14` facility coordinates after `TELEM_DROP` gap-filling and `corridor_episode_id` peak deduplication (`0` regression/MLE/GMM) | **YES** | 2D Lagrangian non-stationary advection source-to-receptor linkage (novel; 0 portfolio/closed hits) |
| Step 2 | `definition_or_measurement_judgment` | Irregular RTK/LiDAR surface interpolation (`griddata`), hydrological depression-overflow conditioning (`_priority_flood` / `_planchon_darboux`), and D8/D4/MFD overland catchment delineation restricted to active chemical-handling polygons vs whole-parcel sumps (`0` regression/MLE/GMM) | **YES** | 2D DEM depression-overflow watershed routing & statutory polygon scoping (novel; 0 portfolio/closed hits) |
| Step 3 | `model_or_estimator_choice` | High-breakdown joint multivariate regression and scatter estimation (`_mlts_fit` / `_joint_mcd_reg` / `_multivariate_s_reg` / `_multivariate_mm_reg`) on 5 EU IED analytes conditioned on `(steam_load_pct, ambient_temp_c)` at `chi2(5, 0.99) = 15.086` (**sole** statistical model step, `1 <= 1` cap) | **YES** | High-breakdown multivariate leverage/covariance masking resistance (MLTS/S/MM; novel; 0 portfolio/closed hits) |

---

## Final Pack Hygiene & Cross-Artifact Consistency Verification

All three requested post-resync polish checks were independently verified directly against `dr_task2/target.zip`, `dr_task2/target/`, `dr_task2/viesr_2027_containment_order_golden.zip`, `dr_task2/golden/`, `dr_task2/submission.md`, and `dr_task2/generator/figures.json`:

1. **Zero `venting_regime` leakage & 3-way `permit_class` sync:**
   - Full byte/XML sweep (including unpacked `.xlsx` `xl/sharedStrings.xml` and worksheet XMLs) across all 12 files in `target.zip` and all 3 files in `viesr_2027_containment_order_golden.zip` found **0 hits** for `venting_regime`, `NOCTURNAL_BATCH_VENT`, `NOCTURNAL_INVERSION_BASIN`, and `CONTINUOUS_3SHIFT`.
   - `permit_class` (`VLAREM_CLASS_1A` / `VLAREM_CLASS_1B`) matches **14/14 identically** across `viesr_facility_permit_register.html` Table 1, `viesr_2027_facility_compliance_register.csv`, and `viesr_2027_compliance_audit_workbook.xlsx` (`Corridor_Inputs` and `Perimeter_Plume_Linkage`).
2. **Exact Golden HTML Dossier Step 3 rival & 14-facility 4-way sync:**
   - Golden HTML dossier Gate 3 callout matches `submission.md`, `figures.json`, and golden XLSX (`CEMS_Regime_Screening` & `Alternative_Estimates`) identically: OLS+Mah `1.34% / 1.38%`, OLS+Fast-MCD `1.58% / 3.75%`, IRLS+Fast-MCD `2.07% / 9.25%`, Uncond. Fast-MCD FAC-13 `22.69%`, UniZ `0.97% / 2.12%` (independently recomputed on `target/facility_multiparameter_cems_2026.csv`: `FAC-01 = 0.97%`, `FAC-07 = 2.12%`), and clean low-load core discrepancy `0.148` vs `0.411` / `0.360` / `0.798`.
   - All 14 facilities' Gate 1, Gate 2, and Gate 3 metrics and MCCO statuses match with **0 mismatches** across golden CSV, golden HTML, golden XLSX, `submission.md`, and `figures.json`.
3. **Rule 10 pack hygiene & realism verification:**
   - **Unlabelled distractors:** `scheldt_berth_dredging_permits_2026.xlsx` (2 tabs: `Berth_Dredging_Permits` 42 rows, `Monthly_Rollup` 12 rows) and `antwerp_lock_barge_transits_2026.txt` (monthly Scheldt/Terneuzen lockage counts) contain **0** labelling cues (`distractor`, `out of scope`, `ignore`, etc.) and use non-CSV domain-native formats.
   - **CEMS `CEMS-*` IDs & `MAINT_TURNAROUND` zero-floor variation:** `shift_record_id` (`CEMS-300105`..) is strictly monotonically increasing with non-decreasing `shift_ts_utc`, interleaved across all 14 facilities (`11,046` facility transitions in `11,067` rows = `99.81%`). All `56` `MAINT_TURNAROUND` rows carry `steam_load_pct = 0.0` with **56/56 unique varied low-floor readings** across every analyte (`so2` `0.3709–1.3471`, `nox` `0.7288–2.1900`, `co` `0.2626–1.0484`, `hcl` `0.0693–0.3366`, `toc` `0.1045–0.4415 mg/Nm3`), and all `10,915` `VALID` rows have smooth bounded `steam_load_pct` in `[38.4147%, 98.0038%]`.
   - **LiDAR DEM shuffling, `ADMIN_COURTYARD`, and scoped remarks:** `8,844` irregular points (`569–701` per facility) are shuffled within west-to-east survey passes (`y_m` lag-1 autocorr `-0.035` to `-0.087`; `RETENTION_INLET` and `CANAL_CULVERT` shots buried at interior indices such as `222/695` & `530/695` on `FAC-01` and `226/629` & `597/629` on `FAC-04`, never appended as trailing rows), include `ADMIN_COURTYARD` (`1,013` points), and carry sparse (`88.7%` blank), strictly zone-scoped `rtk_remark` entries (`paved courtyard shot` and `surface grade check` strictly on `ADMIN_COURTYARD` / `PARKING_APR`; `concrete joint seam point`, `curb edge pick`, and `drain apron survey shot` strictly on `PROCESS_PAD` / `TANK_YARD` / `LOADING_BAY` / `ACCESS_ROAD`; `RTK fixed ambiguity <= 8 mm` across all 6 classes).
   - **Archive byte sync:** `target.zip` (12 files) and `viesr_2027_containment_order_golden.zip` (3 files) match unpacked `target/` and `golden/` 100% byte-for-byte.

---

## 7 Holistic Human-Reviewer Duplicate Tests

### Test 1 — Noun-Swap / Full-Skeleton Test (All Scenarios + Parallel Sessions) — **PASS**
- **vs Returned Gen-1 builds (`eb2d6d23`, `c6f70dbb`):** Gen-1 paired coded units + boilerplate cleaning quartet + 3–4 parallel additive channels summed vs flat threshold + F1/F2/F3 closeout + state-dependent observation intensity. `dr_task2 v9` has zero additive channel summation (three physically incommensurable statutory pathways combined by logical OR), zero boilerplate ISO/DD-MM-YYYY + batch-retry duplicates + TEST/SANDBOX quartet, zero F1/F2/F3 or drop-one lattice or Cartesian method grid in deliverables/writeup, and zero state-dependent observation intensity.
- **vs Returned Gen-2 builds (`f8e700dc` / `task4 v19`, `2d026b3c` / `ag_task13 v5`, `5f7affd1` / `ag_task4 v5`, `e10c0e38` / `ag_task15 v2`):** Gen-2 paired a Policy/Charter PDF + JSON/XLSX parameter file + 3 disjoint simulated streams each hiding 1 planted econometric/GMM/MLE parameter trick + tier/gate substitution into JSON/XLSX. `dr_task2 v9` eliminates the Policy PDF and JSON/XLSX parameter file entirely (using plain-text memo + `.eml` counsel thread + HTML permit register), couples all 3 steps on ONE 14-facility operational universe with shared meteorology and turnaround logs, uses zero statistical estimation in Steps 1 and 2 (2D advection ODE linkage + LiDAR Priority-Flood watershed routing), and certifies via logical OR into `csv+html+xlsx`.
- **vs Approved builds (`task23 v2`, `ag_task5 v5`, `task38 v5`, `task6 v22`, `task22 v19`, `ag_task2 v8`, `task26 v4`, `task34 v5`, `task39 v1`, `ag_task10 v4`, `task2 v6`, `task9 v6`, `task14 v3`, `task20 v6`, `task457 v1`):**
  - `task23 v2` [APPROVED, `physical-environmental-sciences`]: Policy PDF + 3 disjoint water-chemistry archives multiplying MVES/SISAL simplex unmixing, Cao power-law karst tomography, and DirectLiNGAM causal order into a ranked AUD efficiency score. Swapping nouns cannot map Lake Tallowmere onto Antwerp-Ghent plume advection, DEM Priority-Flood hydrology, MLTS multivariate masking, or logical-OR multi-statute certification.
  - `ag_task5 v5` [APPROVED, `human-factors-ergonomics`]: Policy PDF + param file + legacy code migration + 3 ergonomic injury-rate channels (`per_unit_diagnosis`). Completely different doc frame, cleaning layer, methods, and decision topology.
  - `task38 v5` [APPROVED, `banking-credit-financial-risk`, `anomaly-detection`]: Policy PDF + param file + 3 disjoint SGD loss streams summed against SGD 20M threshold. Opposite of logical-OR incommensurable statutes.
- **vs Parallel `physical-environmental-sciences`, `anomaly-detection`, and post-12-17 `RUNS`/`READY` builds (`ag_task9 v3`, `task11 v1`, `task28 v3`, `ag_task3 v2`, `ag_task13 v6`, `ag_task14 v15`, `ag_task4 v6`, `ag_task1 v7`, `ag_task15 v5`, `dr_task3 v6`, `task40 v4`, `dr_task1 v1`):**
  - `ag_task9 v3` [READY, `physical-environmental-sciences`]: Policy PDF + 3 additive cm flood-stage channels (`H1+H2+H3`) vs 320 cm (`xlsx+json`). Completely distinct.
  - `ag_task4 v6` [READY, `urban-regional-science`]: Closest mechanical neighbor (`sim=0.12`), shares HTML+XLSX output and memo-based governance, but solves a 2-phase 0-1 integer capital knapsack via 3-way screenline KL-IPF OD balancing, time-expanded Taktfahrplan transit routing, and Grundbuch SPV block-assembly holdout MLE — zero noun-swap overlap.
  - `ag_task13 v6` [RUNS], `ag_task1 v7` [READY], `ag_task15 v5` [READY], `dr_task3 v6` [READY]: All operate on completely unrelated solving paths (utility billing calendarization/AC Newton-Raphson, ASX FX alpha/franking carry, coworking floorplate/PIR payback, quartz-crucible cyclic clearing/etch-bay LP).

### Test 2 — Step-Kind Honesty & Anti-Estimator-Factory Test — **PASS**
- Direct code inspection of `dr_task2/generator/core.py` confirms Steps 1 and 2 contain **zero** statistical parameter estimation, regression, MLE, or GMM:
  - Step 1 (`_attribute_events_lagrangian`) executes purely deterministic 2D backward advection integration through observed 4-mast 10-minute wind fields (`reconciliation_or_entity_linkage`).
  - Step 2 (`_evaluate_yard_catchment` / `_priority_flood` / `_route_watershed_grid`) executes purely deterministic terrain interpolation, hydrological depression-overflow filling, and overland D8/D4/MFD routing over legally defined active chemical polygons (`definition_or_measurement_judgment`).
  - Step 3 (`_mlts_fit` / `_joint_mcd_reg` / `_multivariate_s_reg` / `_multivariate_mm_reg`) is the **sole** statistical estimation step (`model_or_estimator_choice`, `1 <= 1` cap), with 12 variants across 4 high-breakdown multivariate estimator classes converging tightly on the exact same roster.
- `0` disguised estimator-recovery steps.

### Test 3 — Business Realism vs Disjoint Planted-Puzzle Design Test — **PASS**
- Single coupled simulator (`simulate_antwerp_ghent_corridor`) builds one shared 14-facility Antwerp-Ghent operational world where `flanders_met_10min_2026.csv` drives all three pathways (10-min 4-mast wind, 34 storm rainfalls, 8-hr shift ambient temperatures) and `facility_operations_daily_2026.tsv` (`MAINT_TURNAROUND` outages) couples across Steps 1 and 3.
- Non-round organic volumes and physical Flemish/EU scales throughout: `223` unique episodes (`294` valid arrivals), `8,844` irregular shuffled RTK/LiDAR points (`569–701`/site across 6 orientations and 14 distinct parcel/chemical geometries in `m TAW`), `10,915` valid shifts (`722–847`/site, chronologically interleaved `CEMS-*` IDs, `56` varied zero-floor `MAINT_TURNAROUND` rows, smooth bounded `steam_load_pct <= 98.0%`, EU IED `mg/Nm3` stack concentrations), realistic lateral sea-breeze veering (`< 128 deg`, zero boomerangs, inter-mast SD ratio `~1.15x`), unlabelled non-CSV distractors, and `0` construction tells (`construction_tells.py` exit `0`).

### Test 4 — Concept / Method Family Closure Test (Fellow ID + 55 Closed Strategies) — **PASS**
- Checked all three underlying analytical concepts against `closed_strategies.json` (`BP-01`..`BP-20`, `own_banned_lessons`, `synonym_families`, `CS-01`, `OS-01`..`OS-55`) and every `APPROVED`, `SUBMITTED`, `RETURNED`, and `RUNS` build:
  - Step 1 (2D non-stationary Lagrangian back-trajectory advection linkage): `0` overlap with blind source unmixing/ICA/SOBI/SISAL/deconvolution (`BP-03`/`BP-07`/`BP-13`), wind-farm sector stops (`CS-01`), preferential polling (`BP-01`), or `OS-01`..`OS-55`.
  - Step 2 (2D geodetic DEM Priority-Flood depression-overflow watershed routing & statutory polygon scoping): `0` overlap with power-law network tomography (`BP-08`, `task23`) or `OS-01`..`OS-55`.
  - Step 3 (high-breakdown joint multivariate regression & scatter masking resistance via MLTS/Joint-MCD/S/MM): `0` overlap with ICP/EM/copula (`task6`), AKM/ICA (`ag_task2`), dynamic binary/g-formula/cumulant (`task22`), FOD-GMM/proximal/Euler (`ag_task4 v5`), DSC/bunching/Choo-Siow (`ag_task15 v2`), or `OS-01`..`OS-55`.

### Test 5 — Proactive Emergent Gen-N Portfolio Cap — **PASS**
- Live `portfolio_digest.md` count across all 49 active/committed Fellow-ID builds:
  - `(doc_frame, combine_archetype)` = `('contract_and_operational_memos', 'multistatute_conjunctive_compliance_audit')`: **0 prior copies** (this build is the 1st).
  - `(combine_archetype, deliverable_archetype)` = `('multistatute_conjunctive_compliance_audit', 'csv+html+xlsx')`: **0 prior copies** (this build is the 1st).
  - Full `(doc, actual_steps, combine, deliv)` solving skeleton: **0 prior copies** — well below the 3rd-copy emergent-template threshold.
- *Portfolio hygiene note (non-blocking):* `contract_and_operational_memos` now appears on 6 other READY/RUNS builds (`ag_task1`, `ag_task13`, `ag_task15`, `ag_task4`, `task30`, `task31`); while `dr_task2 v9` differentiates itself sharply via zero PDFs (`.txt` memo + `.eml` thread + `.html` register), logical-OR incommensurable statutes, and `csv+html+xlsx` outputs, future draws should continue varying governance document frames broadly.

### Test 6 — Planted Model-Selection Contest Check — **PASS**
- Direct full-text verification of `viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`, `viesr_facility_permit_register.html`, `DESIGN_NOTE.md`, `submission.md`, and all golden deliverables confirms **zero** holdout RMSE/MAPE/Brier, BIC, AIC, CV, or diagnostic-test contest prescribing a winning formula.
- Refutations rely strictly on independent cross-record physical/operational facts (two-station corridor crossing conflicts `95.8%` vs `8.5%`, turnaround offline conflicts `4.04%` vs `0.00%`, 34-storm physical retention-sump water-balance reconciliation `15.7%` vs `3.5%` relative RMSE, and clean low-load stoichiometric covariance consistency `0.411`/`0.360`/`0.798` vs `0.148`). Note: the sole case-insensitive `bic` substring inside golden XLSX `sharedStrings.xml` is inside `"TIN/Cubic/RBF/IDW"`.

### Test 7 — Client 19 Accepted Examples Reskin Check (`client_skeletons.json`) — **PASS**
- Checked against all 19 accepted client examples (`handbook:1`–`handbook:17`, `guide:fx-hedges`, `guide:retail-media`) plus `html:*` and `review:*`:
  - Nearest environmental example (`handbook:14` smelter sampling-calendar bias + re-entrained dust stock) shares zero mechanisms, lessons, or decision structure.
  - Nearest flagged-set examples (`handbook:8` TBE districts, `handbook:15` hospital transition claims, `html:grocer-bays`) share zero analytical mechanics (no Lagrangian advection, no DEM Priority-Flood watershed routing, no MLTS multivariate masking, no logical-OR multi-statute certification).
  - Mechanical `skeleton.py check dr_task2 --enforce`: `PASS` (`0` overlap).

---

## Nearest 3 Portfolio Neighbors

1. **`ag_task4 v6` [READY, `urban-regional-science` / `opportunity-sizing-decision`] (`portfolio_audit` sim=`0.12`):** Shares memo-based governance and an HTML+XLSX output family, but solves a 2-phase 0-1 integer capital knapsack across Basel transit corridors using 3-way screenline KL-IPF OD balancing, time-expanded Taktfahrplan shortest paths, and Grundbuch SPV block-assembly holdout MLE — zero shared analytical concepts, data physics, or combine topology.
2. **`ag_task1 v7` [READY, `quantitative-finance` / `forecasting`] (`portfolio_audit` sim=`0.11`):** Shares `contract_and_operational_memos` and a coupled entity spine, but forecasts quarterly AUD market-neutral excess returns against a +195 bps fee hurdle via FX-reconciled alpha, dividend/franking carry replay, and portfolio volatility (`csv+py+xlsx`) — completely unrelated solving path.
3. **`task23 v2` [APPROVED, `physical-environmental-sciences` / `comparative-explanation`] (domain neighbor):** Operates in environmental science, but uses a Policy PDF + 3 disjoint water-chemistry archives multiplying MVES/SISAL simplex unmixing, Cao power-law karst tomography, and DirectLiNGAM causal order to rank grant proposals (`csv+xlsx`) — zero shared data physics, estimation concepts, or logical-OR compliance structure.

---

## Required Changes

None. All 7 Holistic Human-Reviewer Duplicate Tests **PASS**, all 4 mechanical gates exit `0`, all 5 final artifact MD5s are verified and stamped, and every Rule 10 pack hygiene & cross-deliverable consistency check passes cleanly.

Verdict: UNIQUE
