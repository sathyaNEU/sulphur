# Duplicate and Anti-Template Audit Report: task40 (v2)

Verdict: UNIQUE
Mode: pack
Date: 2026-12-18
Task: task40 (Alderbrook Systems Ltd / RelayOps FY2027 Recognized Contracted Net ARR Covenant Milestone Forecast)
Architecture: v2
Mechanical portfolio_audit.py exit code: 0 (PASS, --enforce)
Mechanical template_check.py exit code: 0 (PASS)

## Stamped MD5 Checksums (Final Post-Cleanup Pack Artifacts)

- `target.zip md5`: `0b2e876b255fe6d545bf1e3b695ecd74`
- `prompt.txt md5`: `f752f1f82a3318d505d523236e07c36d`
- `submission.md md5`: `adf338f5564f1b2d67b9424c52ef1228`
- `DESIGN_NOTE.md md5`: `d3a35b68c6380b379b7c540e8a5dbaf2`
- `generator/core.py md5`: `ae9654d37210ea587124035d5cd9b785`
- `.claude/skills/fingerprint/cards/task40.json md5`: `2ac7c822a5a4d6c8c11838c1de1d96ed`
- `metadata.json md5`: `3f037d617d5cd9909ca21d885575116b`
- `generator/build.py md5`: `2df6871c70464929f4adcf6d38133c91`

## Reconstructed 5-Line Domain-Free Solving Path

1. **Data design and business realism:** One unified, coupled operational database (`build_production_saas_database(seed=4042026)`) exported as 17 files across 7 formats (CSV, TSV, JSON, JSONL, PDF, TXT, EML), sharing entity keys (`org_id`, `workspace_id`, `subscription_id`, `corporate_group_id`) across 3,847 existing organisations (3,700 parent corporate groups, 3,180 active including 3,106 active non-shadow, 74 zero-cash consolidated shadow shells, 73 independently settled standalone subsidiaries, and 667 churned) plus 518 prospective new-logo organisations (`ORG-3848` to `ORG-4365`). Verified row counts in the final cut `target.zip` are organic and non-round (28,792 billing lines, 28,693 telemetry snapshots, 36,200 daily API logs, 11,307 bank wire rows, 3,298 renewal gates across 2,079 non-shadow orgs, 1,142 deployment logs, 1,014 order forms, 501 JSONL riders, 2,418 webinar rows, 1,647 sprint rows, 24 crosswalk rows), with 2.90% to 6.74% realistic missingness on optional fields (plus 20.22% missing post-renewal ratios on churned gates), exact cross-table Q4 cash closure (GBP 8.945178M), zero shadow-shell overlap in bank wires or renewal gates, and zero disjoint per-step mini-world generators.
2. **Governing document role:** Four authentic business documents (`contract_and_operational_memos`: facility covenant memo PDF, commercial order-form terms extract PDF, billing engineering cutover notice TXT, and operations closeout handoff EML) defining contractual eligibility boundaries, revenue-recognition clauses, planned forward queue depths, and the quarterly reporting identity. No policy-charter plus parameter-file tier table, no model-selection contest rules, and no method hints.
3. **Step 1, Step 2, Step 3 actual work:**
   - Step 1 performs multi-ledger accounting and entity-linkage closure (reconciling billing invoices, corporate parent hierarchy, partial 32% crosswalk, bank wire settlements, P1 outage incident logs, and 365-day proration stubs) with zero statistical estimators.
   - Step 2 applies four contractual revenue-recognition rules across order forms, JSONL side letters, historical deployment logs, and daily API usage logs (non-recurring PS fee carve-out, 90-day break-clause notice cutoff, straightforward 2-parameter OLS architecture-by-queue provisioning lead-time shift, and burst-capped staging-stripped sustained 3-month minimum anniversary ratchets).
   - Step 3 (the sole modeling/estimation step) fits an unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate and Posterior-Embeddedness Expansion MLE on historical 12-month and 24-month renewal gates to separate cured/embedded accounts from accelerating susceptible disengagement across maturing 12m, 24m, and first-time 36m renewal walls.
4. **Combine and decision mechanics:** Quarterly multi-period trajectory `ARR(q) = B0 * R_net(q) + N_contracted(q)` across four forward quarters (`2027-Q1` to `2027-Q4`) to identify the first calendar quarter reaching or exceeding a single covenant milestone (`GBP 42.00M`), producing a milestone quarter call (`2027-Q3`) with a forecast point and honest range (`GBP 43.22M`, range `GBP 42.95M to GBP 43.34M`).
5. **Deliverables:** Executive written forecast brief plus supporting five-sheet Excel workbook (`alderbrook_fy2027_arr_forecast_memo.docx` and `alderbrook_fy2027_arr_model.xlsx`, `written_brief_pack`).

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` / `build.py` / `submission.md` | Honest? | Concept family |
|---|---|---|---|---|
| Step 1 | `reconciliation_or_entity_linkage` | Multi-ledger accounting and entity closure: billing invoices vs corporate hierarchy, 32% migration crosswalk, bank wire zero-cash settlement closure (74 zero-cash shadow shells stripped vs 73 bank-settled standalone subsidiaries retained), P1 incident log credit separation (371 SLA credits), 365-day stub annualization. Zero estimators. | Yes (`reconciliation_linkage`) | `parent_subsidiary_seat_pool_and_credit_closure` (accounting/entity control-total closure) |
| Step 2 | `definition_or_measurement_judgment` | Contractual rule and recognition boundary replay: JSONL SSP PS carve-out, 90-day break-clause notice deadline exclusion, burst-capped staging-stripped sustained 3-month minimum anniversary API ratchet, plus straightforward 2-parameter OLS architecture-by-queue provisioning lag lookup (L1/trimmed/recent windows identical). Zero hidden structural estimators. | Yes (`rule_definition_judgment`) | `contractual_milestone_and_ratchet_recognition_boundary` (commercial contract rule replay) |
| Step 3 | `model_or_estimator_choice` | Single quantitative modeling step (1 of 3, meeting <= 1 cap): unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate and Posterior-Embeddedness Expansion MLE separating cure incidence from accelerating Weibull susceptible latency across 12m/24m/36m renewal walls (12 variants across Weibull/log-logistic/log-normal and logit/probit/cloglog converge inside band). | Yes (`model_or_estimator_choice`, sole modeling step) | `mixture_cure_embeddedness_renewal_gate_forecast` (split-population mixture-cure survival and expansion) |

## Holistic Human-Reviewer Duplicate Tests (1 to 7)

### Test 1: Noun-Swap / Full-Skeleton Test (All Portfolio Builds + Parallel Sessions)
- **Result: PASS**
- **Evidence:** Compared the 5-line domain-free solving path against all 6 returned builds (`eb2d6d23`, `c6f70dbb`, `f8e700dc` / `task4 v19`, `2d026b3c` / `ag_task13 v5`, `5f7affd1` / `ag_task4 v5`, `e10c0e38` / `ag_task15 v2`), all 15 approved builds (`ag_task10 v4`, `task34 v5`, `task38 v5`, `task39 v1`, `task22 v19`, `task26 v4`, `task2 v6`, `task6 v22`, `task9 v6`, `ag_task5 v5`, `task23 v2`, `task20 v6`, `ag_task2 v8`, `task14 v3`, `task457 v1`), all 4 RUNS builds (`ag_task14 v15`, `task16 v4`, `task33 v10`, `ag_task1 v6`), and active READY builds including same-domain `task1 v8` (`product-analytics` / `forecasting`).
  - **Returned same-domain build (`e10c0e38` / `ag_task15 v2`):** Used Gen-2 `policy_pdf_plus_param_file` + 3 disjoint estimator streams (DSC Slutsky MLE + notch bunching + Choo-Siow matching) into a 3-gate Go/Hold/Stop relaunch table (`tabular_plus_xlsx`). Zero overlap with `task40 v2`.
  - **Parallel same-domain READY build (`task1 v8`):** Evaluates paid acquisition channels (`gate_band_go_hold_stop`, `tabular_plus_xlsx`, `operational_records_only`, `supply_endogeneity_2sls_iv`). Swapping nouns fails completely against `task40 v2`'s quarterly covenant crossing trajectory.
  - **Voided `task40 v1`:** Abandoned completely (v1 was a 3-estimator dial-ranking task on disjoint `_draw_*_panel` streams using Tamer game MLE, Burtless-Hausman smeared-kink MLE, and (S,s) renewal PDE).
  - **Mechanical nearest neighbor:** `portfolio_audit.py` reports max similarity `sim=0.12` (`task4 v21`), and `template_check.py` reports max shape match `2/7` (`task14 v3`).

### Test 2: Step-Kind Honesty and Anti-Estimator-Factory Test
- **Result: PASS**
- **Evidence:** Direct inspection of `task40/generator/core.py` (`reconcile_opening_arr_step1`, `compute_contracted_additions_step2`, `fit_and_forecast_ndr_step3`), `task40/generator/build.py`, and `task40/submission.md` confirms the three steps genuinely execute three different work classes:
  - Step 1 is pure accounting and entity-linkage reconciliation (zero econometric estimation).
  - Step 2 is contractual revenue-recognition rule replay across CRM CSVs, JSONL side letters, and daily API burst logs, with a plain 2-parameter linear OLS lag lookup on historical deployments (one sub-component of four, with L1/trimmed/recent windows giving identical calls; not an advanced econometric trick).
  - Step 3 is the **only** statistical estimation step (1 of 3 <= 1 max), honestly declared as `model_or_estimator_choice` in `cards/task40.json`. Zero disguised estimator-recovery steps.

### Test 3: Business Realism vs Disjoint Planted-Puzzle Design Test
- **Result: PASS**
- **Evidence:** Inspected `task40/generator/core.py`, `task40/generator/build.py`, and the final cut `task40/target.zip` (`0b2e876b255fe6d545bf1e3b695ecd74`, 17 files):
  - **Zero disjoint mini-world generators:** Only one database constructor `build_production_saas_database(seed=4042026)` exists in `core.py` (and one table exporter `_build_pack_tables` in `build.py`); zero `_draw_*_panel`, `simulate_step1/2/3`, or `build_step1/2/3` functions.
  - **Verified cross-table entity continuity in final `target.zip`:** All 3,847 orgs in `billing_ledger_2024_2026.csv` and `workspace_usage_snapshots_2024_2026.tsv` match `crm_account_hierarchy_2026.csv` 100% (0 outside); `bank_ar_settlements_2026.csv` covers exactly the 3,106 active non-shadow orgs (0 overlap with the 74 zero-cash shadow shells; 73/73 standalone subsidiaries settled); `subscription_renewals_2024_2026.csv` covers 2,079 unique non-shadow orgs (0 overlap with the 74 shadow shells); `implementation_provisioning_log_2024_2026.csv` covers 1,142 valid existing orgs (0 outside); `api_daily_burst_log_2026.csv` covers 248 valid active orgs (0 outside); `crm_order_forms_2024_2027.csv` covers 447 existing active orgs (ramps/ratchets) plus 518 fresh prospective FY2027 new-logo orgs (`ORG-3848`..`ORG-4365`).
  - **Organic non-round counts and authentic missingness (zero sterile exact-round 0%-missingness grids):** `billing_ledger_2024_2026.csv` (28,792 rows; `po_reference` 5.87% missing, `billing_contact_dept` 3.83% missing), `workspace_usage_snapshots_2024_2026.tsv` (28,693 rows; `sso_domain_hash` 4.67% missing, `optional_apm_tier` 4.82% missing), `api_daily_burst_log_2026.csv` (36,200 rows; `ingest_region` 2.90% missing), `bank_ar_settlements_2026.csv` (11,307 rows; `remittance_memo` 5.40% missing; Q4 settled cash GBP 8.945178M), `crm_account_hierarchy_2026.csv` (3,847 rows; `account_region_pod` 4.81% missing), `implementation_provisioning_log_2024_2026.csv` (1,142 rows; `engineer_notes` 6.57% missing), `subscription_renewals_2024_2026.csv` (3,298 rows; `post_renewal_arr_ratio` 20.22% missing on 667 churns), `relayops_webinar_pipeline_2026.csv` (2,418 rows; `utm_campaign` 6.74% missing), `engineering_sprint_velocity_2026.csv` (1,647 rows; `retro_note` 5.40% missing).
  - **Domain-native distributions (zero textbook `N(0,1)` latent indices):** Overdispersed counts (`webhook_integrations_cnt` 0..25, `escalated_tickets_qtr` 0..13), shifted Beta utilization deltas (`[-0.4500..+0.3000]`), binary governance flags, Gamma provisioning lags, heavy-tailed lognormal ARR, and discrete seat-pack price grid collisions.

### Test 4: Concept / Method Family Closure Test (Fellow ID + 55 Closed Strategies)
- **Result: PASS**
- **Evidence:** Checked all three steps against all 6 returned builds' closed concept families (`preferential_state_dependent_sampling`, `warped_fpca_registration`, `blind_source_unmixing_or_deconvolution`, `supply_endogeneity_2sls_iv`, `closed_loop_feedback_control`, `dynamic_panel_predetermined_gmm`, `proximal_negative_control_bridge`, `rational_expectations_storage_euler`, `default_attention_slutsky_choice`, `notch_or_kink_bunching_friction`, `two_sided_matching_equilibrium`), all Approved/Submitted/RUNS portfolio lessons in `portfolio_skeletons.md`, and all 55 client overused strategies (`OS-01`..`OS-55`):
  - Step 1 (`parent_subsidiary_seat_pool_and_credit_closure`): Corporate seat-pool shadow-shell cash closure plus P1 outage SLA credit separation. Zero overlap with returned builds, prior portfolio lessons, or `OS-01`..`OS-55`.
  - Step 2 (`contractual_milestone_and_ratchet_recognition_boundary`): Commercial SaaS covenant revenue-recognition replay (PS carve-out, 90-day break-clause notice cutoff, provisioning lag shift, sustained 3-month minimum API ratchet). Zero overlap with returned builds, prior portfolio lessons, or `OS-01`..`OS-55`.
  - Step 3 (`mixture_cure_embeddedness_renewal_gate_forecast`): Joint Mixture-Cure Renewal-Gate and Posterior-Embeddedness Expansion MLE. Zero prior Fellow-ID builds (Approved, Submitted, Returned, or RUNS) use a split-population mixture-cure survival/expansion model. Distinct from `OS-03` (missing dead records: all 667 historical churns are logged in `subscription_renewals_2024_2026.csv`), `OS-15` (open censoring), and `OS-25` (cohort completion), because identification turns on separating a platform-embedded zero-hazard cure subpopulation from an accelerating Weibull susceptible subpopulation before projecting unscreened 36-month first renewal walls.

### Test 5: Proactive Emergent Gen-N Portfolio Cap (3-Task Cap)
- **Result: PASS**
- **Evidence:** Audited the live 50-task `portfolio_digest.md` and 30-skeleton `portfolio_skeletons.md` across all `APPROVED`, `SUBMITTED`, `RUNS`, and `READY` tasks:
  - Full solving skeleton `(doc=contract_and_operational_memos, steps=reconciliation+rule_definition+single_model, combine=multi_period_forecast, deliv=written_brief_pack)`: **0 prior copies** in the portfolio (`task40 v2` is copy #1, well below the 3-copy cap).
  - `combine=multi_period_forecast`: Only **1** other build in the entire portfolio (`task14 v3` [APPROVED], which uses `operational_records_only` + `deck_pack` + completely different mechanisms), making 2 total across the portfolio.
  - `doc=contract_and_operational_memos`: Appears on 4 READY builds (`dr_task2 v7`, `task30 v3`, `task31 v3`, `task4 v21`), none of which use `multi_period_forecast`, `written_brief_pack`, or `task40 v2`'s step-kind composition.

### Test 6: Planted Model-Selection Contest Check
- **Result: PASS**
- **Evidence:** Full text extraction and regex audit of all 5 shipped document/JSON files inside the final `target.zip` (`series_c_covenant_and_arr_memo.pdf`, `enterprise_order_form_terms_extract.pdf`, `billing_v2_migration_engineering_notice.txt`, `revops_q4_2026_closeout_notes.eml`, `cluster_outage_incident_log_2026.json`) returned **zero hits** for RMSE, MAPE, Brier, BIC, AIC, R-squared, cross-validation, holdout contest, model selection, Mixture-Cure, Weibull, log-logistic, probit, cloglog, or Gate-3 screening jump. `prompt.txt` also contains zero contest instructions. The observable 2024-2026 Gate-3 minus Gate-1 screening verification in `submission.md` is an empirical falsification diagnostic against naive rivals, never a planted contest in a governing document, and all 12 defensible Mixture-Cure specifications converge inside the same band on `2027-Q3`.

### Test 7: Client 19 Accepted Examples Reskin Check
- **Result: PASS**
- **Evidence:** Checked against all 17 handbook examples (`handbook:1`..`handbook:17`), both review-guide examples (`guide:fx-hedges`, `guide:retail-media`), and all `html:*` / `review:*` entries in `client_skeletons.json`:
  - `handbook:3` (Band 5 nomination; queue pressure thins case hours, returning clients decay by cohort): Different lessons, resolving moves, and decision frame (`banded_call_on_figure` vs quarterly covenant crossing milestone).
  - `review:2d1b99c1` (subscription price change Wave 4 go/hold/stop via non-parallel pre-trend and 6-piece bridge): Different decision form (`go_hold_stop_on_figure`) and mechanisms.
  - Zero overlap with any of the 19 accepted examples' deciding lessons, resolving moves, or decision frames.

## Nearest 3 Portfolio Neighbors

1. **`task4 v21` [READY] (`general-statistics-data-science` / `forecasting`, mechanical `sim=0.12`):** Shares only `doc=contract_and_operational_memos` and `objective=forecasting`. Differs fundamentally in step work (3 statistical estimator steps vs 1 modeling + 1 accounting closure + 1 contract rule replay), combine archetype (`uncertainty_interval_certification` vs `multi_period_forecast`), deliverables (`deck_pack` vs `written_brief_pack`), and domain mechanisms.
2. **`task2 v6` [APPROVED] (`general-statistics-data-science` / `descriptive-distribution`, mechanical `sim=0.11`):** Shares only `written_brief_pack` deliverables. Differs completely in doc frame (`operational_records_only`), combine archetype (`tier_or_dial_substitution` ceiling choice vs quarterly milestone crossing forecast), and mechanisms (clinical dictation self-selection and effect-modifier transport).
3. **`task14 v3` [APPROVED] (`survey-research-official-statistics` / `etl`, mechanical `sim=0.10`, shape `2/7`):** Shares `combine=multi_period_forecast` and `decision_form=forecast_figure_with_range`. Differs completely in doc frame (`operational_records_only`), deliverables (`deck_pack`), data provenance/mechanisms (unlogged small-landlord rent rises and reporting-lag nowcast on tenancy bond registers vs corporate SaaS parent-subsidiary cash closure, contractual PS/break-clause/API-ratchet replay, and mixture-cure renewal walls).

## Non-Blocking Pack Documentation Observation (Informational Only)

- `DESIGN_NOTE.md` and `.claude/skills/fingerprint/cards/task40.json` list preliminary draft row counts for four tables (`63,418` billing rows, `26,140` workspace rows, `38,412` API rows, `19,284` bank rows), whereas the final cut `target.zip` contains `28,792` billing rows, `28,693` workspace rows, `36,200` API rows, and `11,307` bank rows. All actual counts in `target.zip` remain organic, non-round, coupled, and above the two-large-messy-tables bar (>28k and >36k rows), so this has zero impact on the duplicate/anti-template verdict.

## Required Changes

None. All 7 Holistic Human-Reviewer Duplicate Tests PASS, and `portfolio_audit.py check task40 --enforce`, `template_check.py task40`, and `portfolio_audit.py dup-gate task40` all exit 0. Cleared for Stage 4 / `/approve`.
