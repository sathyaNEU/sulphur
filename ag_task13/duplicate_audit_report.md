# Cold Duplicate & Anti-Template Audit Report

Verdict: UNIQUE
Mode: pack
Date: 2026-12-18
Task: ag_task13
Architecture: v6
Mechanical portfolio_audit.py exit code: 0 (PASS; 0 BLOCKs, 0 WARNs; template_check.py ag_task13 also exits 0 PASS)
prompt.txt md5: 5fe17efd39ec1a75db22e0bedf943cc6
target.zip md5: 9bf64ad7e214fbb8bc772d050f18b9b7
submission.md md5: 8a863c2d8925b781040c8db436b8b94f

---

## Reconstructed 5-Line Domain-Free Solving Path

1. **Data design & business realism:** One unified 19-month multi-department operational archive (20 files across 8 formats: PDF, TXT, CSV, TSV, NDJSON, XML, JSON, XLSX) representing a single integrated organization over 580 days / 13,920 hours (`2026-07-01` to `2028-01-31`, auditing H2 2027 = 184 days / 4,416 fixed-UTC-5 hours). Every subsystem shares one coupled climate/demand/price timeline, one entity/network universe, and one exact First-Law conservation identity (`wholesale net supply = calendarized retail + distributed net delivery + high-voltage physical losses + certified downstream losses + unaccounted residual`). Counts are organic and non-round (67 staggered billing routes across 5 classes with 60/45/36-day cycles, 22,744 billing rows, 151,708 daily interval NDJSON reads with 2.4% winter-elevated dropouts, 318 distributed accounts with 186 modification/transfer work orders and 41 telemetry sites, 7-node/9-edge network with 25,902 hourly load rows at 2.2% omitted RTU gaps, 6 switching tickets including out-of-window and out-of-scope entries, MISO S7/S55/S105 settlement restatement vintages with mixed `-04:00`/`-05:00` DST offsets, and 3 unlabelled out-of-scope distractors). Zero disjoint per-step synthetic mini-worlds and zero sterile balanced grids.
2. **Governing document role:** One 2-page regulatory filing order (`iurc_cause_46182_filing_order.pdf`) paired with a routine internal department handover email thread (`wbmpa_metering_operations_memo.txt`). The order establishes fixed-EST clock scope, final settlement vintage precedence, retail tariff rates, statutory grandfathering-forfeiture and non-export rider exclusion clauses, incremental network-loss attribution rules, and four binding FY2028 statutory ratio triggers; the email notes file handoffs and omitted RTU gap conventions. It does NOT use the retired Gen-2 "charter PDF + Provisional-vs-Ratified Excel parameter file + SQLite registry" wrapper and sets up zero model-selection contests.
3. **Step 1, Step 2, Step 3 actual work:**
   - *Step 1 (Temporal cross-system reconciliation):* Normalize a 268-unit daily interval meter sample per customer class to build class-specific daily load-shape indices, then allocate straddling multi-month staggered billing cycles (67 routes) to the exact H2 2027 calendar window (defeating uniform calendar-day proration and utility-pooled daily weighting across opposing December heating surges and industrial shutdowns).
   - *Step 2 (Statutory rule classification & financial unbundling):* Join a 318-account master permit register with a 186-row modification/transfer log to enforce explicit statutory grandfathering forfeiture rules (`>10.0%` capacity expansion, exporting storage, ownership transfer) and exclude 19 wholesale-only Buy-All/Sell-All contracts; compute and strip separate non-export commercial demand-response and power-factor bonus credits from bundled ledger credits before inverting pure export dollars by `1.25 x monthly nodal price`; and reconcile a monthly rollover credit-bank journal into net delivery and retail-rate settlement liability.
   - *Step 3 (Deterministic nonlinear network physics modeling & counterfactual differencing):* Build hourly complex admittance matrices for an asymmetric 7-node, 9-edge physical network incorporating two dated autumn maintenance outages (filtering out H1 and lower-voltage switching tickets), interpolate 2.2% omitted hourly SCADA active/reactive loads and signed co-flow/counter-flow boundary transfers, solve coupled hourly nonlinear AC power flow (Newton-Raphson / Z-bus / FDLF) with and without the co-flow third-party exit, and price hourly incremental physical losses at hourly nodal prices.
4. **Combine & decision mechanics:** Heterogeneous outputs from the three steps (MWh retail accruals & revenue USD; MWh exports/credit-bank redemptions & settlement USD; MWh physical losses & incremental USD) enter four non-additive statutory ratio definitions for ONE single organization—two rate/cost-shift ratios, one third-party wheeling surcharge ratio, and one physical First-Law unaccounted-energy conservation percentage—each mapped against its own statutory trigger or deadband to yield a four-action FY2028 regulatory compliance profile (Rollover/Hold, Trigger Re-Pricing, Invoke Surcharge Addendum, Conformed/No Audit). Zero coded-unit grids, zero parallel additive channel sums, and zero discrete bid-tier lookup tables.
5. **Deliverables:** A repeatable standalone Python ETL pipeline (`wbmpa_h2_2027_conformance_etl.py`), a conformed agency system-balance CSV (`wbmpa_h2_2027_filing_conformance.csv`), and a formula-linked executive audit Excel workbook (`wbmpa_h2_2027_rate_audit.xlsx`). The tightened `prompt.txt` (445 chars, `md5: 5fe17efd39ec1a75db22e0bedf943cc6`) frames the FY2028 operational actions and recurring semi-annual ETL requirement naturally without leaking rules, methods, or template phrasing.

---

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` / `submission.md` | Honest? | Concept family |
|---|---|---|---|---|
| Step 1 | `reconciliation_or_entity_linkage` | `reconciliation_linkage` — Meter-normalized per-class daily AMI load-shape calendarization of 67 staggered CIS billing routes across boundary dates (`estimate_step1`, zero econometric/statistical parameter recovery) | **YES** | `staggered_billing_cycle_class_load_calendarization` |
| Step 2 | `definition_or_measurement_judgment` | `rule_definition_judgment` — Multi-register statutory tariff classification (grandfathering forfeiture, PURPA QF exclusion), non-export DR/PF financial rider unbundling, `1.25 x monthly LMP` export inversion, and Legacy NEM credit-bank journal reconciliation (`estimate_step2`, purely deterministic accounting & rule execution) | **YES** | `tariff_grandfathering_forfeiture_and_edg_rider_inversion` |
| Step 3 | `model_or_estimator_choice` | `other_analytical` / physics-based network simulation — Coupled hourly 7-bus, 9-branch 69 kV AC Newton-Raphson power flow across co-flow/counter-flow wheeling, reactive power, voltage sag, and two autumn line outages (`solve_ac_pf_nbus_vectorized`, `estimate_step3`; honestly declared sole modeling step, zero statistical estimator-recovery cues) | **YES** | `ac_loop_flow_superposition_wheeling_loss_replay` |

---

## Holistic Human-Reviewer Duplicate Tests (Tests 1–7)

### Test 1 — Noun-Swap / Full-Skeleton Test (All Scenarios + Parallel Sessions): **PASS**
- **Returned builds (`eb2d6d23`, `c6f70dbb`, `f8e700dc`, `2d026b3c`, `5f7affd1`, `e10c0e38`):**
  - `eb2d6d23` / `c6f70dbb` (Gen-1): Coded unit grid + boilerplate cleaning + parallel additive channels vs threshold + F1/F2/F3 closeout + preferential observation intensity. Completely unrelated to `ag_task13` v6.
  - `f8e700dc` (`task4` v19), `5f7affd1` (`ag_task4` v5), `e10c0e38` (`ag_task15` v2): Gen-2 policy-PDF + parameter-file + 3 disjoint simulated panels hiding 3 planted econometric/statistical estimator tricks (warped FPCA/killed OU/blind deconv; FOD-GMM/proximal negative control/storage Euler; DSC Slutsky/notch bunching/Choo-Siow matching). Even though `e10c0e38` shares the coarse `gate_band_go_hold_stop` label, noun-swapping fails completely: `ag_task13` v6 has 0 econometric estimator-recovery steps, 1 unified coupled operational utility database, and combines billing calendarization + statutory tariff unbundling + AC circuit physics into 4 heterogeneous regulatory ratios.
  - `2d026b3c` (`ag_task13` v5 — retired prior architecture of this slot): Was Bow Valley Hydrogen / AESO Firm FFR discrete Newsvendor tier sizing across 3 disjoint gap-free 26,280-hour streams hiding SOBI unmixing, HVDC 2SLS IV, and Ljung closed-loop gain switching. Architecture v6 is a complete ground-up replacement with zero shared world, data topology, step mechanics, or combine structure.
- **Approved builds (`task22` v19, `task26` v4, `task6` v22, `task23` v2, `ag_task2` v8, `ag_task10` v4, `ag_task5` v5, `task34` v5, `task38` v5, `task39` v1, `task2` v6, `task9` v6, `task14` v3, `task20` v6, `task457` v1):**
  - Same-domain `task22` v19 [APPROVED] allocates an NZD 32M capital budget across 3 workstreams using 3 disjoint econometric identification theorems (Heckman-Wooldridge RE MLE, Robins g-formula, non-Gaussian cumulant GMM). Zero overlap.
  - Same-domain `task26` v4 [APPROVED] schedules multi-substation MVA capacity relief across 2027–2029 using 15-min/60-min peak coincidence, winter capacitor reactive adjustment, and drifted GIS phase tags. Noun-swapping into `ag_task13` v6 breaks completely (different entity grain, different physics/accounting, different decision structure).
  - All other approved builds sit in distinct domains with non-overlapping solving paths.
- **RUNS & parallel READY builds (`ag_task14` v15 [RUNS], `task13` v7 [READY], `task7` v13 [READY], `task40` v2 [READY], `ag_task6` v2 [READY], `task1` v8 [READY], `task31` v3 [READY], `task4` v21 [READY], `dr_task1` v1 [READY], `dr_task2` v7 [READY]):**
  - Same-domain `ag_task14` v15 [RUNS] sizes North Island NZ winter bulk-generation peaking capacity against a 90% LOLE upper bound via gas deliverability closure, 31-year NOAA weather + curtailment reconstitution, and 8-station cascaded hydro dispatch. Completely different operational problem and decision.
  - Same-domain `task13` v7 [READY] conforms 69 kV relay fault records (IEEE 738 thermal sag, YNd1 ground-fault infeed, Z0m mutual coupling, IEC 60815 coastal fog flashovers, SCADA switching member-minutes) to fill a 36-crew-day work budget. Only the standard 69 kV voltage class overlaps; zero shared solving path, lessons, or decision structure.
  - Same-domain `task7` v13 [READY] evaluates a randomized 1-way paging AC load-control trial from 1-min feeder SCADA steps. Completely distinct.
  - `task40` v2 [READY] (`product-analytics` / `forecasting`) shares the post-12-17 3-step-kind diversity (`reconciliation` + `definition/rule` + `model`) and `contract_and_operational_memos` frame, but diverges sharply on solving path: SaaS opening-ARR seat-pool closure + contract ratchet recognition + mixture-cure NDR MLE forecasting a covenant-crossing quarter (`docx+xlsx`) vs municipal utility billing-cycle calendarization + tariff forfeiture/rider unbundling/NEM bank accounting + deterministic 7-bus AC power flow for 4 heterogeneous regulatory ratios (`csv+py+xlsx`).

### Test 2 — Step-Kind Honesty & Anti-Estimator-Factory Test: **PASS**
- Direct code inspection of `ag_task13/generator/core.py` and `ag_task13/submission.md` confirms **0** hidden econometric/statistical estimator-recovery steps (`portfolio_audit.py` independently scores `Est#=0` with `est_cues=-` on all three steps).
- Step 1 (`reconciliation_or_entity_linkage`) performs rate-class AMI load-shape normalization and temporal billing-cycle accrual allocation.
- Step 2 (`definition_or_measurement_judgment`) performs deterministic statutory tariff forfeiture classification, PURPA QF exclusion, commercial DR/PF rider unbundling, `1.25 x monthly LMP` inversion, and NEM credit-bank accounting.
- Step 3 (`model_or_estimator_choice` — the sole declared modeling step) solves deterministic 7-bus 69 kV AC circuit equations (Newton-Raphson / Z-bus / FDLF) across signed wheeling transfers and two autumn outages.
- Satisfies the 2026-12-17 mandate of 3 genuinely distinct step kinds with at most 1 `model_or_estimator_choice` step.

### Test 3 — Business Realism vs Disjoint Planted-Puzzle Design Test: **PASS**
- `generate_wbmpa_utility_database()` builds ONE unified, coupled single-agency operational database—not disjoint `_sim_step1/2/3` mini-worlds. One shared 19-month Indiana weather, irradiance, holiday, and MISO Zone 6 LMP spine drives retail class loads, DER hourly load/generation, 69 kV substation PQ loads, and MISO wholesale energy conservation (`Net_Native_Supply = Std_Retail + DER_Net + Total_69kV_Loss + Cert_12kV_Loss + UFE`).
- Verified inside `ag_task13/target.zip`: organic non-round row counts (`22,744` CIS rows across `67` routes; `151,708` AMI NDJSON reads with ~2.4% winter dropouts; `318` DER permits + `186` modification/transfer work orders + `246` telemetry logs; `25,902` substation load rows across `4,317/4,416` non-gap hours; `13,159` multi-vintage `S7/S55/S105` wholesale rows with `-04:00`/`-05:00` DST offsets; `6` switching tickets spanning H1/H2 and 12.47 kV/69 kV; `3` domain-authentic distractors across TSV/JSON/XLSX).
- Zero textbook `N(0,1)` latent indices, zero sterile round grids (`24,000`, `26,280`, `64,000`, `120,000`), and zero Gen-2 SQLite/Provisional-vs-Ratified wrappers. Winning methods reflect genuine North American electric utility rate-case accounting and power-systems engineering, not reverse-engineering generator code.

### Test 4 — Concept / Method Family Closure Test (Across Fellow ID + 55 Closed Strategies): **PASS**
- **Fellow-ID closed concepts (`BP-01`–`BP-20` & all Approved/Submitted/Returned/RUNS builds):** Zero use of blind source unmixing / ICA / SOBI / SISAL / deconvolution, state-dependent / preferential polling, dynamic panel GMM, proximal negative control, rational-expectations storage Euler, default-consideration Slutsky, notch/kink bunching, Choo-Siow matching, closed-loop controller gain switching, 2SLS supply-outage IV, ICP, latent-regime EM, shared-volatility copula, warped FPCA, DirectLiNGAM, power-law tomography, or AKM limited-mobility correction.
- **55 Overused Stumping Strategies (`OS-01`–`OS-55`) & `CS-01`:**
  - Not `CS-01` (Meadow Lake is merely a counter-flow wind boundary tie bus in the 69 kV network, not a wind-farm sector-curtailment study).
  - Step 1 (staggered billing-cycle calendarization via class AMI daily profiles) is temporal accrual reconciliation across heterogeneous 60/45/36-day meter-reading cadences, not demographic mix standardization (`OS-32`), causal transport (`OS-29`), or cohort drift (`OS-55`).
  - Step 2 (statutory grandfathering forfeiture + PURPA QF exclusion + DR/PF unbundling + `1.25 x LMP` inversion + NEM credit-bank rollover) is multi-register contractual/tariff accounting, not `OS-45` snapshot misuse or `OS-36` calibration (in fact, scaling by the 41-site telemetry sample is a failing rival route; the 41 sites serve strictly as a physical check).
  - Step 3 (7-bus AC Newton-Raphson power flow across reactive power, voltage sag, signed wheeling, and two N-1 outages) is coupled Kirchhoff circuit physics—not `OS-50` linear-vs-curved regression (the scalar quadratic contract-path formula `(P_base + P_coop)^2 R / V^2` already fails with 33.1% SCADA monitor MAE because it omits loop redistribution, Q, V-sag, and outages).

### Test 5 — Proactive Emergent Gen-N Portfolio Cap: **PASS**
- Candidate signature: `doc=contract_and_operational_memos` + `steps=other_analytical+reconciliation_linkage+rule_definition_judgment` + `combine=gate_band_go_hold_stop` + `deliv=tabular_plus_xlsx` (`csv+py+xlsx`).
- Exact `(doc + steps + combine)` count across ALL other `APPROVED`, `SUBMITTED`, `RUNS`, and `READY` builds in `portfolio_skeletons.md` / `portfolio_digest.md`: **0**.
- Loosening to `(doc + steps)` alone: only **1** other build (`task40 v2 [READY]`), which uses a different combine archetype (`multi_period_forecast`), different deliverable pack (`docx+xlsx`), statistical MLE in Step 3 vs AC physics here, and SaaS ARR vs municipal utility energy balance.
- Loosening to `combine=gate_band_go_hold_stop` alone: **0** `APPROVED`, **0** `RUNS`, and only 2 older pre-12-17 multi-unit `READY` builds (`ag_task6 v2`, `task1 v8`) with completely different doc frames, entity grain (coded clusters / 7 ad channels vs 1 integrated utility with 4 heterogeneous ratios), and step structures.
- Strictly below the 3-copy cap on every structural axis; not an emerging Gen-N template.

### Test 6 — Planted Model-Selection Contest Check: **PASS**
- Inspected full text of `iurc_cause_46182_filing_order.pdf`, `wbmpa_metering_operations_memo.txt`, `prompt.txt`, both operational XLSX registers, and `submission.md`.
- Zero holdout RMSE/MAPE/Brier, AIC/BIC, cross-validation, or statistical diagnostic-test contests appear anywhere in the governing documents or prompt.
- The three physical verification checks cited in `submission.md` (interior Nov 15–Dec 15 billing closure, 41-site inverter telemetry log, and 2-branch SCADA tie-line monitors) corroborate statutory accounting and Kirchhoff AC circuit fidelity rather than running a planted model-selection race across competing candidate formulas, and the three steps combine non-additively into four distinct statutory ratios rather than summing across streams against a single line.

### Test 7 — Client 19 Accepted Examples Reskin Check: **PASS**
- Checked against all 19 accepted client examples in `client_skeletons.json` (`handbook:1`–`handbook:17`, `guide:fx-hedges`, `guide:retail-media`) as well as `html:*` and `review:*` entries.
- Nearest domain neighbor `handbook:9` (winter top-up option contract pricing via correlated load/price forecast misses and heat-pump degree-day extrapolation) shares neither the deciding lessons, the resolving moves, the ETL conformance nature, nor the four-ratio regulatory compliance decision frame. Zero reskin of any client example.

---

## Nearest 3 Portfolio Neighbors

1. **`task26 v4 [APPROVED]` (`energy-systems-utilities` / `etl`, `portfolio_audit` sim=0.19):** Closest mechanical neighbor because both live in `energy-systems-utilities` / `etl` with coupled utility operational records and tabular+XLSX deliverables. Genuinely different because `task26` schedules multi-substation 2027–2029 MVA relief upgrades from 15-min/60-min peak synchronization, capacitor reactive adjustments, and drifted GIS phase tags (`budget_allocation_or_schedule`), whereas `ag_task13` v6 conforms one municipal utility's H2 2027 energy balance via staggered billing-cycle calendarization, SEA 309 DER tariff forfeiture/unbundling/NEM banks, and 7-bus 69 kV AC Newton-Raphson wheeling losses into 4 heterogeneous FY2028 regulatory ratios plus a recurring Python ETL script.
2. **`task40 v2 [READY]` (`product-analytics` / `forecasting`, `portfolio_audit` sim=0.14):** Shares the post-2026-12-17 3-distinct-step-kind architecture (`reconciliation_or_entity_linkage` + `definition_or_measurement_judgment` + `model_or_estimator_choice`) and `contract_and_operational_memos` doc frame. Genuinely different on decision/combine (`multi_period_forecast` covenant-crossing quarter vs 4-gate regulatory compliance profile), deliverables (`docx+xlsx` vs `csv+py+xlsx`), Step 3 work class (mixture-cure renewal-gate MLE vs deterministic AC power-flow circuit physics), and domain/accounting mechanics (SaaS seat-pool remittance & ratchet recognition vs utility AMI calendarization & DER tariff unbundling).
3. **`task31 v3 [READY]` (`supply-chain-logistics` / `comparative-explanation`, `portfolio_audit` sim=0.12):** Shares `contract_and_operational_memos` and `tabular_plus_xlsx` coarsely, but has an unrelated solving path: banding 6 road carriers on service-failure charges via arrival-stamp delay deconvolution and by-exception stock-count loss regression (`tier_or_dial_substitution`), sharing zero lessons, mechanics, or combine structure with `ag_task13` v6.

---

## Required Changes

None. All 7 holistic human-reviewer duplicate tests **PASS**, `portfolio_audit.py check ag_task13 --enforce` exits `0`, `template_check.py ag_task13` exits `0`, and the tightened `prompt.txt` (`5fe17efd39ec1a75db22e0bedf943cc6`), `target.zip` (`9bf64ad7e214fbb8bc772d050f18b9b7`), and `submission.md` (`8a863c2d8925b781040c8db436b8b94f`) are verified and stamped.
