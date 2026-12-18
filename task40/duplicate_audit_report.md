# Duplicate & Anti-Template Audit Report: task40 (v2, Pass 2)

Verdict: UNIQUE
Mode: design
Date: 2026-12-18
Task: task40
Architecture: v2
Mechanical portfolio_audit.py exit code: 0
Mechanical template_check.py exit code: 0

## Audited Artifact Digests

- `prompt.txt md5: f752f1f82a3318d505d523236e07c36d`
- `target.zip md5: none (Stage 2 design)`
- `DESIGN_NOTE.md md5: 796cc1349eda969d515aaa031a7ea606`
- `generator/core.py md5: ae9654d37210ea587124035d5cd9b785`
- `.claude/skills/fingerprint/cards/task40.json md5: 2ac7c822a5a4d6c8c11838c1de1d96ed`

## Reconstructed 5-Line Domain-Free Solving Path

- **Line 1 (Data design & business realism):** Single-organization unified 2022-2027 synthetic operational database mirroring production B2B SaaS records (`ORG-0001..3847` across 3,700 parent groups, 3,106 active Dec-2026 non-shadow orgs, 74 consolidated shadow shells with 0 shadow rows in renewals, 73 standalone subsidiaries, plus 518 fresh prospective FY2027 new-logo orgs `ORG-3848..4365`). Every existing org carries one non-contradictory corporate hierarchy, one domain-native bounded/count workspace telemetry profile (webhook counts, SSO/multi-region flags, bounded 6-month seat-utilization delta, sponsor turnover, escalated ticket counts), and one coherent longitudinal renewal history from signup through 2026-Q4 into FY2027, alongside right-skewed Gamma provisioning delays, 3.8% missing SSO domain hashes, and exact Q4 bank cash conservation (`GBP 8.9452M`), plus 2 unlabelled distractors.
- **Line 2 (Governing document role):** Contractual lender covenant memo (`series_c_covenant_and_arr_memo.pdf`), legal order-form terms extract (`enterprise_order_form_terms_extract.pdf`), engineering migration notice (`.txt`), and Q4 close-out email (`.eml`). No Provisional-vs-Ratified Excel parameter workbook and no numbered policy-tier forecast sheet.
- **Line 3 (Step 1, Step 2, Step 3 actual work):**
  - Step 1: Cross-ledger entity-ownership and bank wire cash-settlement reconciliation (strip 74 consolidated parent-subsidiary shadow billing shells via zero-cash closure and parent seat-pool caps while retaining 73 standalone subsidiaries; separate 371 one-time outage SLA credits from overlap reversals via incident log; day-count annualize 92 mid-December proration stubs) to establish opening recurring base `B0` (`GBP 36.92M`).
  - Step 2: Apply four contractual revenue-recognition rules across prospective new-logo order forms, existing multi-year ramps, JSONL side-letter amendments, historical deployment-lag records (simple 2-parameter architecture-by-queue OLS), and daily usage burst-cap telemetry (carve out bundled implementation fees, exclude unwaived 90-day break-clause ramps, shift start dates by architecture provisioning slippage, and compute sustained 3-month minimum API ratchets net of staging keys and burst caps at anniversary quarters) to compute cumulative additions `N(q)` for `q = 1..4`.
  - Step 3: Fit an unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Posterior-Embeddedness Expansion MLE on 3,298 completed 12-month and 24-month historical renewal gates across 2,079 unique non-shadow organizations (with all 6 workspace telemetry features entering both cure incidence and susceptible latency, requiring zero privileged covariate partition) to project cumulative installed-base retention ratios `R_net(q)` onto maturing 12m/24m/36m renewal walls for `q = 1..4`.
- **Line 4 (Combine & decision mechanics):** Stock-flow quarterly trajectory `ARR(q) = B0 * R_net(q) + N(q)` evaluated over four forward quarters against a single contractual covenant milestone line (`GBP 42.00M`) to pinpoint the exact first crossing quarter (`2027-Q3`, a `date_or_period` / `multi_period_forecast` call).
- **Line 5 (Deliverables):** Executive written covenant brief (`.docx`) paired with a 5-tab Excel workbook (`.xlsx`) (`written_brief_pack`).

## Step-by-Step Honesty Table

| Step | Declared step_kind | Actual work class observed in code/prose | Honest? | Concept family |
|---|---|---|---|---|
| Step 1 (`reconcile_opening_arr_step1`) | `reconciliation_or_entity_linkage` | Deterministic cross-ledger entity ownership, zero-cash bank wire closure (`GBP 8.9452M`), incident-log credit classification, and day-count proration annualization (zero econometric estimation) | YES | `multi_ledger_parent_child_cash_closure` (new to Fellow ID) |
| Step 2 (`compute_contracted_additions_step2`) | `definition_or_measurement_judgment` | Multi-clause contractual revenue-recognition rule replay across CSV/JSONL/telemetry records plus descriptive 2-parameter architecture-by-queue OLS provisioning lag | YES | `contractual_recognition_and_sustained_min_ratchet` (new to Fellow ID) |
| Step 3 (`fit_and_forecast_ndr_step3`) | `model_or_estimator_choice` | Unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Posterior-Embeddedness Expansion MLE (sole modeling/estimation step in the task) | YES | `mixture_cure_renewal_gate_screening` (new to Fellow ID) |

## Holistic Human-Reviewer Duplicate Tests (1 to 7)

### Test 1 - Noun-Swap / Full-Skeleton Test: PASS
- **Compared against all 6 returned builds (`eb2d6d23`, `c6f70dbb`, `f8e700dc` / `task4` v19, `2d026b3c` / `ag_task13` v5, `5f7affd1` / `ag_task4` v5, `e10c0e38` / `ag_task15` v2):** Every returned build used `policy_pdf_plus_param_file` + 3 parallel `estimator_recovery` tricks on disjoint streams + `additive_channel_threshold`, `tier_or_dial_substitution`, or `gate_band_go_hold_stop` + `tabular_plus_xlsx`. `task40` v2 uses `contract_and_operational_memos`, genuinely mixed step kinds (1 accounting/cash reconciliation + 1 contractual rule replay + 1 modeling step), a 4-quarter stock-flow crossing trajectory (`multi_period_forecast`), and `written_brief_pack` (`docx + xlsx`). Noun-swapping into any returned build fails completely.
- **Compared against same-domain builds (`product-analytics`):**
  - `ag_task15` v2 [RETURNED] (`product-analytics` / `opportunity-sizing-decision`): Charter PDF + parameter workbook + 3 structural estimation tricks (DSC Slutsky, notch bunching, Choo-Siow matching) into GO/HOLD/STOP gates (`csv + xlsx`). Zero skeleton overlap.
  - `task1` v8 [READY] (`product-analytics` / `forecasting`): Paid media channel band placement (`go_hold_stop_on_figure`) via store-charge recording inversion, unlabelled iOS pool mix regression, and ad-auction budget-delivery IV (`csv + xlsx`). Zero skeleton overlap.
  - `task40` v1 [VOIDED]: Toronto/CAD 4-package allowance ranking via Tamer game, Burtless-Hausman smeared kink, and (S,s) Brownian renewal PDE. Completely abandoned with zero carryover.
- **Compared against same-combine / same-doc / same-deliverable builds:**
  - `task14` v3 [APPROVED] (`multi_period_forecast`): Bond-register private-rent index for one target quarter via optional unlogged rises and reporting-lag nowcast (`xlsx + pptx`). Distinct solving path and decision.
  - `task33` v10 [RUNS] (`timing_or_schedule_choice`): Cost-minimizing radiometry recalibration quarter using `policy_pdf_plus_param_file` + ACF/IVQR + `xlsx/csv/pptx`. Distinct solving path.
  - `task4` v21 [READY] and `dr_task2` v7 [READY] (`contract_and_operational_memos`): ML segmentation error upper-bound certification (`act_if_interval_clears_line`) and coastal sulfur root-cause bridge (`ranked_causes_bridge`), both `deck_pack`. Distinct solving paths.
  - `task20` v6 [APPROVED], `task38` v5 [APPROVED], `task2` v6 [APPROVED], `task16` v4 [RUNS], `task457` v1 [APPROVED] (`written_brief_pack`): None combines parent-child cash closure, contractual recognition rule replay, and mixture-cure renewal forecasting into a quarterly covenant milestone crossing.

### Test 2 - Step-Kind Honesty & Anti-Estimator-Factory Test: PASS
- Audited `task40/generator/core.py` directly:
  - Step 1 (`reconcile_opening_arr_step1`, lines 633-737) contains zero econometric estimation; it is pure entity-ownership reconciliation, zero-cash bank wire closure (`GBP 8.9452M` exact tie), incident-log credit classification, and day-count proration.
  - Step 2 (`compute_contracted_additions_step2`, lines 743-883) applies four contractual covenant clauses across four linked operational tables; the only fitted component is a simple 2-parameter descriptive OLS of historical provisioning days on queue depth per architecture (`np.linalg.lstsq`, lines 746-750), which is elementary operational measurement rather than a disguised estimator-recovery puzzle.
  - Step 3 (`fit_and_forecast_ndr_step3`, lines 1038-1228) is the sole `model_or_estimator_choice` step (1 of 3, strictly respecting the max-1 cap).
- All 3 declared `skeleton.step_kinds` match actual code mechanics honestly.

### Test 3 - Business Realism vs Disjoint Planted-Puzzle Design Test: PASS
- Verified all four Pass-1 Test-3 findings are structurally resolved in `task40/generator/core.py`, `task40/DESIGN_NOTE.md`, and `.claude/skills/fingerprint/cards/task40.json`:
  1. **Zero unnamed `N(0,1)` latent indices (`core.py` lines 54-62, 224-266, 1158, 1173):** Replaced with 6 realistic domain-scaled RelayOps operational observables (`webhook_integrations_cnt` Gamma-Poisson 0..24, `sso_enforced_flag` 0/1, `multi_region_flag` 0/1, `seat_util_6m_delta` shifted Beta bounded in `[-0.45, +0.30]` with realized `-0.440..+0.264`, `sponsor_turnover_flag` 0/1, `escalated_tickets_qtr` Gamma-Poisson 0..12). Both the historical verification slice (`seat_util_6m_delta < -0.05`) and the cutoff grid (`-5%` to `-20%`) operate in authentic business units.
  2. **Unified non-contradictory 2022-2026 longitudinal entity universe (`core.py` lines 75-356, 532-541):** Eliminated all modulo ID assignment (`i % n_orgs`, `(i+500) % n_orgs`). Every existing organization (`ORG-0001..3847`) walks one coherent subscription lifecycle from signup quarter through `2026-Q4` into FY2027, generating 3,298 historical renewal gates across 2,079 unique non-shadow orgs (`0` shadow shells in renewals) and determining `active_2026` and FY2027 renewal walls directly from lifecycle survival.
  3. **Zero privileged covariate-partition dependency (`core.py` lines 914-1076):** Golden Step 3 itself (plus 10 of 12 variants in the battery) runs an **unpartitioned 6-feature Joint Mixture-Cure MLE** where all 6 workspace telemetry observables enter both cure incidence `pi` and susceptible latency `lam`, while 2 domain-partitioned variants confirm convergence inside the same tight band (`Q3 ARR GBP 42.95M to 43.49M`, all 12/12 call `2027-Q3`).
  4. **Clean Part B entity linkage, right-skewed lag noise, and reconciled counts (`core.py` lines 442-531):** All 518 FY2027 new-logo deals carry fresh prospective IDs (`ORG-3848..4365`), all 248 multi-year ramps and 1,142 historical provisioning deployments link strictly to valid non-shadow orgs with right-skewed Gamma lag noise (`gamma_k = 9.0 / 22.0`), and exact counts (`3,847` existing orgs, `3,700` parent groups, `3,106` active non-shadow, `74` shadow shells, `73` standalone subsidiaries, `518` prospective orgs) match identically across `core.py`, `DESIGN_NOTE.md`, and `task40.json`.

### Test 4 - Concept / Method Family Closure Test: PASS
- Audited all 3 hard steps against `returned_recipes.json`, `portfolio_skeletons.md`, `closed_strategies.json` (`BP-01`..`BP-20`, `synonym_families`, and `OS-01`..`OS-55`):
  - Step 1 (parent-subsidiary seat-pool shadow-shell stripping via bank wire cash closure + incident-log SLA credit separation + proration annualization): No Fellow-ID concept repeat and not in `OS-01`..`OS-55`.
  - Step 2 (SaaS contractual recognition boundary: SSP PS carve-out, 90-day unilateral break-clause lapse, architecture-by-queue provisioning slippage, sustained 3-month minimum burst-capped API ratchet at anniversary): No Fellow-ID concept repeat and not in `OS-01`..`OS-55`.
  - Step 3 (Unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Posterior-Embeddedness Expansion MLE separating cured embedded accounts from accelerating-hazard susceptible accounts across unscreened 36m renewal walls): Zero prior Fellow-ID tasks (Approved, Submitted, Returned, RUNS, or READY) use Mixture-Cure survival modeling, and it is distinct from `OS-03` (simple survivorship) and `OS-25` (young cohort completion) because non-cure Weibull PH fails alongside tenure logistic regression.

### Test 5 - Proactive Emergent Gen-N Portfolio Cap (3rd-Copy Cap): PASS
- Checked across all 50 rows in `portfolio_digest.md` and 30 full skeletons in `portfolio_skeletons.md`:
  - `combine_archetype = multi_period_forecast`: Only **1** other task (`task14` v3 [APPROVED], which uses `operational_records_only` and `deck_pack`). `task40` v2 is only the 2nd in the portfolio and the 1st milestone-crossing date call.
  - `doc_frame = contract_and_operational_memos` + `written_brief_pack`: **0** other tasks.
  - `step_kinds = reconciliation_or_entity_linkage + definition_or_measurement_judgment + model_or_estimator_choice`: **0** other tasks.
  - No 3-task emerging pattern exists.

### Test 6 - Planted Model-Selection Contest Check: PASS
- Zero holdout RMSE/MAPE/Brier, BIC, AIC, cross-validation, or diagnostic-test model-selection contests appear in `prompt.txt`, `DESIGN_NOTE.md`, or `core.py`.
- `DESIGN_NOTE.md` explicitly prohibits naming Mixture-Cure MLE, Farewell cure models, Gate-3 screening jumps, or model-selection metrics in any shipped document.
- The Step 3 historical verification (Gate-3 minus Gate-1 survival jump on 12-month contracts with `seat_util_6m_delta < -0.05`) is a substantive operational screening check rather than a metric contest, and all 12 diverse Mixture-Cure specifications (10 unpartitioned + 2 partitioned) confirm `2027-Q3`.

### Test 7 - Client 19 Accepted Examples Reskin Check: PASS
- Compared against all 17 `handbook:1`..`handbook:17` entries, both `guide:*` entries (`guide:fx-hedges`, `guide:retail-media`), and all `html:*`/`review:*` entries in `client_skeletons.json`.
- Closest partial touches (`handbook:3` queue pressure thinning hours, `handbook:7` 4-month go-live ramp) operate on completely different mechanisms, deciding lessons, and decision frames. Zero reskin risk.

## Nearest 3 Portfolio Neighbors

1. **`task4` v21 [READY]** (`general-statistics-data-science` / `forecasting`, `portfolio_audit` sim=0.12): Shares `contract_and_operational_memos` doc frame and `production_mirror_coupled` tag, but differs completely in step work (3 estimator-recovery steps: occupancy linkage MLE, pre-fusion AIPW/IV, 3-block Kruskal scaling law), combine (`uncertainty_interval_certification` across verticals), and deliverables (`deck_pack`).
2. **`task14` v3 [APPROVED]** (`survey-research-official-statistics` / `etl`, `portfolio_audit` sim=0.10, `template_check` 2/7 match): Shares `multi_period_forecast` / `forecast_figure_with_range` combine family, but forecasts a single-quarter YoY bond-register private-rent index from optional unlogged rent rises and reporting-lag nowcasting (`operational_records_only`, `deck_pack`) with zero overlap in steps or mechanisms.
3. **`task2` v6 [APPROVED]** (`general-statistics-data-science` / `descriptive-distribution`, `portfolio_audit` sim=0.11): Shares `written_brief_pack` (`pdf/docx + xlsx`) deliverable style, but sets a static hospital-dictation quality ceiling (`tier_or_dial_substitution`) via self-selection and mover transport on `operational_records_only`.

## Required Changes

None. All 7 Holistic Human-Reviewer Duplicate Tests PASS and both mechanical gates (`portfolio_audit.py check task40 --enforce` and `template_check.py task40`) exit `0`. Cleared to proceed to Stage 3 pack generation; re-invoke `duplicate-auditor` in `pack` mode at Stage 4 / `/approve` after `target.zip` and `submission.md` are built.
