# task40: Forecasting Alderbrook Systems Ltd FY2027 Quarterly Contracted Net ARR Covenant Crossing

## Stump core

Printed verbatim from `python3 task40/generator/core.py` (seed `4042026`, unified Alderbrook Systems Ltd production SaaS database: 3,847 existing organisations across 2022-2026 [3,106 active Dec-2026 non-shadow] plus 518 prospective FY2027 new-logo organisations `ORG-3848` to `ORG-4365`, 74 consolidated parent-subsidiary shadow shells with 24 mapped in the partial crosswalk and 0 shadow rows in renewals, 73 standalone subsidiaries, 371 one-time P1 SLA credits, 3,298 historical completed renewal gates across 2,079 unique non-shadow organisations, 1,142 historical provisioning deployments with right-skewed Gamma lag noise; domain-native workspace telemetry ranges: `webhook_integrations_cnt` 0..24, `seat_util_6m_delta` -0.440..+0.264, `escalated_tickets_qtr` 0..12):

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| 2027-Q1 | 42 | 37.17 | 0.152 | 43.19 | 43.19 | 42.3 | S2 |
| 2027-Q2 | 42 | 38.71 | 0.225 | 45.98 | 45.98 | 44.38 | S1, S3 |
| 2027-Q3 | 42 | 43.22 | 0.271 | 54.77 | 54.77 | 50.44 | forced |
| 2027-Q4 | 42 | 46.96 | 0.426 | 57.66 | 57.66 | 53.63 | forced |

| Run route | Call | 2027-Q1 | 2027-Q2 | 2027-Q3 | 2027-Q4 |
|---|---|---|---|---|---|
| calibrated | wrong | 40.74 | 42.44 | 49.58 | 52.68 |
| cutoff | wrong | 30.42 | 28.37 | 29.72 | 29.48 |
| generous | wrong | 27.42 | 23.59 | 22.4 | 22.43 |
| hedge | wrong | 43.19 | 45.98 | 54.77 | 57.66 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_B0_enterprise | Step1 | 14.71 | 14.71 to 14.71 | moves | - | - | lost |
| S1_B0_total | Step1 | 36.92 | 36.91 to 36.92 | moves | - | - | lost |
| S1_overlap_stripped | Step1 | 3.045 | 2.992 to 3.058 | moves | - | - | lost |
| S2_N_Q1 | Step2 | 1.741 | 1.707 to 1.783 | - | moves | - | lost |
| S2_N_Q2 | Step2 | 4.92 | 4.867 to 5.015 | - | moves | - | lost |
| S2_N_Q3 | Step2 | 10.23 | 9.935 to 10.43 | - | moves | - | lost |
| S2_N_Q4 | Step2 | 14.8 | 14.7 to 14.85 | - | moves | - | lost |
| S3_NDR_Q1 | Step3 | 0.9597 | 0.9546 to 0.9609 | - | - | - | earned |
| S3_NDR_Q2 | Step3 | 0.9154 | 0.9055 to 0.9176 | - | - | moves | lost |
| S3_NDR_Q3 | Step3 | 0.8939 | 0.8815 to 0.8965 | - | - | moves | lost |
| S3_NDR_Q4 | Step3 | 0.8712 | 0.8559 to 0.8746 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | right | 75 |
| Step2 lost alone | right | 75 |
| Step3 lost alone | right | 75 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 35 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  task40`

Unobserved part: Alderbrook Systems Ltd FY2027 quarterly Recognized Contracted Net ARR (`2027-Q1` through `2027-Q4`) and the exact quarter it first crosses the GBP 42.00M Series C Tranche B covenant milestone; no single table holds (S1) which unmapped legacy v1 subsidiary billing shells are double-counted under consolidated parent MSA seat pools versus standalone subsidiary contracts or which generic Q4 credit adjustments are overlap reversals versus one-time P1 SLA outage credits, (S2) realized FY2027 production go-live quarters and qualifying sustained-minimum API ratchet step-ups net of bundled implementation fees and unwaived 90-day break clauses, or (S3) first-renewal retention and post-renewal expansion outcomes for the maturing 2024 wave of 36-month contracts whose first renewal gates occur in FY2027.

Instruments: (S1) `billing_ledger_2024_2026.csv` sees all gross billed subscriptions and generic credit adjustments (raw active run-rate GBP 39.74M, overstating opening base by GBP 2.82M because 74 consolidated shadow shells remain active on the discrete quarterly seat-pack price grid where 14 to 61 lines collide per price point), while `billing_migration_map.csv` covers only 24 of 74 shadow shells (32%); joining `crm_account_hierarchy_2026.csv`, `workspace_usage_snapshots_2024_2026.tsv` (persistent SSO domain hashes), `bank_ar_settlements_2026.csv` (cash wire closure of GBP 8.9452M Q4 settled recurring cash), and `cluster_outage_incident_log_2026.json` uniquely separates consolidated shadow shells (GBP 3.045M stripped) from 73 standalone subsidiaries and 371 one-time `uk-man-02` P1 SLA credits; (S2) `crm_order_forms_2024_2027.csv` sees headline multi-year TCV and scheduled start dates for 518 prospective new-logo organisations (`ORG-3848`..`ORG-4365`) and 248 multi-year ramps on existing accounts (raw Q1-Q4 additions GBP 4.00M / 7.32M / 16.49M / 19.76M), while `signed_enterprise_amendments.jsonl`, `implementation_provisioning_log_2024_2026.csv` (1,142 completed deployments on valid non-shadow 2024-2026 signups), and `api_daily_burst_log_2026.csv` govern bundled PS carve-outs, unwaived 90-day convenience break clauses, architecture-and-queue provisioning lags, and sustained 3-month minimum API ratchets; (S3) `subscription_renewals_2024_2026.csv` (3,298 completed renewal gates across 2,079 unique non-shadow organisations on 12-month and 24-month contracts, zero shadow rows, zero completed 36-month renewals) and `workspace_usage_snapshots_2024_2026.tsv` (6 observed domain-native workspace telemetry fields: `webhook_integrations_cnt`, `sso_enforced_flag`, `multi_region_flag`, `seat_util_6m_delta`, `sponsor_turnover_flag`, `escalated_tickets_qtr`) identify platform-embedded cure incidence separately from accelerating susceptible disengagement latency and posterior-weighted renewal expansion in an unpartitioned 6-feature Joint Mixture-Cure MLE (raw 12m seasoned trailing NDR reads 0.9864 / 0.9730 / 0.9634 / 0.9537 across Q1-Q4).

Referee: Operational verification check on observable 2024-2026 historical records with zero FY2027 target coverage: on 12-month contracts experiencing more than a 5-percentage-point 6-month drop in active seat utilization (`seat_util_6m_delta < -0.05`, `n_g1 = 1,064`, `n_g3 = 197`), the observed Gate-3 minus Gate-1 conditional renewal-survival screening jump is `+0.2784` (+27.84 pp); the golden unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Expansion MLE predicts `+0.2960` (error `0.0176`), whereas every rival misses by 4.4x to 15.8x golden error (`weibull_ph_nocure` `+0.2005`, error `0.0779`; `rigorous_tenure_logit` `+0.1731`, error `0.1053`; `generous_nocure` `+0.0319`, error `0.2465`; `reflex_flat` `0.000`, error `0.2784`). Independently, Step 1 closes Q4-2026 implied recurring cash exactly to bank wire settlements (`GBP 8.9452M` vs `GBP 8.9452M`), and Step 2 closes historical Q4-2026 provisioning lag by deployment architecture.

Strongest standard route: Rigorous standard workflow applies the partial 32% migration crosswalk (missing 50 unmapped shadow shells -> `B0 = GBP 39.06M`), strips bundled PS fees and staging API keys with a flat overall mean onboarding lag and immediate Q1 ratchet booking (`N_contracted = GBP 3.91M / 6.86M / 13.53M / 17.26M`), and fits discrete-time tenure survival logistic regression plus pooled renewal-only OLS expansion across all 6 workspace telemetry features (`R_net = 0.9829 / 0.9606 / 0.9449 / 0.9310`), filing `2027-Q1 = GBP 42.30M` and `2027-Q2 = GBP 44.38M` (wrong call `2027-Q1`, 10/100 on v6 rubric), refuted by Q4 bank remittance closure (Step 1), Q4 architecture provisioning lag and anniversary-quarter covenant memo terms (Step 2), and the operational 12-month Gate-3 minus Gate-1 survival screening jump (`+0.1731` vs observed `+0.2784`, Step 3).

Said out loud: (S1) "Unlinked post-migration subsidiary billing shells are double-counted inside consolidated parent MSA seat pools while Q4 credit memos mix overlap reversals with one-time P1 SLA outage credits" still leaves 4 dependent reconciliation steps (corporate hierarchy resolution, SSO/bank-remittance zero-cash separation of consolidated vs standalone subsidiaries, cluster-outage separation of SLA vs overlap credits, and day-count annualization of mid-December proration stubs), and the 1-step post-hint shortcut (`B0 = GBP 34.58M`) keeps 0% of Step 1; (S2) "Recognized FY2027 contracted additions must exclude bundled implementation fees and unwaived break-clause ramps, shift scheduled starts by architecture provisioning lag, and compute annual API ratchets on sustained 3-month minimums net of burst waivers" still leaves 4 dependent covenant-replay steps across order forms, JSONL side letters, provisioning logs, and daily burst telemetry, and the 1-step post-hint shortcut keeps 0% of Step 2; (S3) "Maturing 24-month and 36-month contracts hit unscreened first renewal walls governed by separate platform-embedded cure incidence and accelerating discretionary disengagement latency with posterior-weighted expansion" still leaves 4 dependent modeling steps (joint likelihood specification across all 6 workspace observables, cure-vs-latency parameter separation, posterior embeddedness weighting, and cohort renewal-wall propagation), and the 1-step post-hint Weibull PH shortcut keeps only 50% of Step 3.

Worth: S1 worth `GBP 2.58M` on `2027-Q2` (`11.4x` family spread `0.225M`, `S1_B0_total` band `36.91 to 36.92M` / 3% floor `35.81 to 38.02M`); S2 worth `GBP 2.26M` on `2027-Q1` (`14.8x` family spread `0.152M`, `S2_N_Q1` band `1.707 to 1.783M`); S3 worth `GBP 2.12M` on `2027-Q2` (`9.4x` family spread `0.225M`, `S3_NDR_Q2` band `0.9055 to 0.9176` / 3% floor `0.8879 to 0.9429`).

Regimes: Second stump structure under `profile = pairs`: every single shortcut holds `2027-Q3` with 3.9x to 5.2x honest spread of room below GBP 42.00M in `2027-Q2` (`S1 = 41.29M`, `S2 = 41.12M`, `S3 = 40.84M`), while every pair of lost hard steps crosses GBP 42.00M prematurely (`S1+S2` -> `2027-Q1`, `S1+S3` -> `2027-Q2`, `S2+S3` -> `2027-Q2`), and over-correction routes (`generous`, `cutoff` across utilization drops `-5%` to `-20%`) drop `2027-Q3` and `2027-Q4` below GBP 42.00M (`No FY2027 Trigger`).

Sharp: (1) Observation-process estimand: true FY2027 Recognized Contracted Net ARR crossing quarter is absent from every single file; (2) No validation handle: zero shipped files contain FY2027 actual ARR or post-2026 renewal outcomes; (3) Two-sided forcing: upward shortcuts flip to `2027-Q1` or `2027-Q2` while downward over-corrections flip to `No FY2027 Trigger`; (4) Clean-data persistence: all three traps survive perfectly formatted, deduplicated tables with every memo read and without requiring any privileged covariate partition; (5) Honest variant stability: all 12 coupled specifications (10 unpartitioned 6-feature and 2 domain-partitioned Mixture-Cure variants) confirm `2027-Q3` (`GBP 42.95M to 43.49M`, nearest approach `1.22M` above GBP 42.00M = `4.50x` honest spread).

Earns: Golden `100`; each single hard step lost alone `75` (call holds under `profile = pairs`); every pair of hard steps lost `35` (`Step1+Step2 = 35`, `Step1+Step3 = 35`, `Step2+Step3 = 35`); each single stump fixed alone on reflex `35`; reflex route `10`; rigorous standard route `10`; calibrated `35`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Alderbrook Systems Ltd (Manchester, London, and Edinburgh, UK; reporting currency GBP; as-of 31 December 2026), operating the RelayOps B2B SaaS workflow and API observability platform across Enterprise, Growth, and Core subscription plans. Key internal stakeholders (`guard.py names --geo uk --seed 4042`): Anna Thomas (VP Finance and Commercial Planning), Francesca Edwards (Head of Revenue Operations), Roger Burgess (Director of Billing Engineering), Kirsty Harrison (Enterprise Legal Counsel), Joe Pearson (Lead Product Analytics Manager), Vincent Walters (Customer Success Director). ONE unified coupled database (`build_production_saas_database(seed=4042026)`) links 3,847 existing 2022-2026 organisations (`ORG-0001`..`ORG-3847`, 3,700 corporate parent groups, 3,106 active Dec-2026 non-shadow organisations) plus 518 prospective FY2027 new-logo organisations (`ORG-3848`..`ORG-4365`) across billing, workspace telemetry, bank settlements, order forms, provisioning logs, and completed renewal gates, with zero modulo collisions and zero shadow-shell renewal rows.

Frozen: Exact `core.py` seed `4042026`, `MILESTONE_GBP_M = 42.00`, unified database counts (3,847 existing orgs, 3,106 active Dec-2026 non-shadow, 518 prospective FY2027 new-logo orgs, 74 consolidated shadow shells with 24 in `billing_migration_map.csv` and 0 in renewals, 73 standalone subsidiaries, 371 one-time P1 SLA outage credits on `uk-man-02`, 92 mid-December proration stubs, 518 FY2027 signed new-logo order forms, 248 multi-year ramps linked to valid active multi-year orgs, 248 API-tiered contracts with 158 `COMMIT_RATCHET` vs 90 `FLEX_CAP`, 1,142 historical provisioning records on valid 2024-2026 non-shadow signups with right-skewed Gamma lag noise, 3,298 completed historical renewal gates across 2,079 unique non-shadow orgs), golden figures (`B0 = GBP 36.9159M`, `B0_ent = GBP 14.7092M`, `overlap_stripped = GBP 3.0450M`; `N_contracted = GBP 1.7413M / 4.9197M / 10.2250M / 14.7956M`; `R_net = 0.9597 / 0.9154 / 0.8939 / 0.8712`; combined `ARR = GBP 37.169M / 38.713M / 43.224M / 46.957M`; call = `2027-Q3`), and all rival/variant/verification margins.

Files: All generated from `build_production_saas_database(seed=4042026)` with shared keys (`org_id`, `workspace_id`, `subscription_id`, `invoice_id`), organic non-round row counts, and 2.8% to 4.5% realistic operational missingness on optional CRM/SSO fields plus a 4-day Oct-2025 billing-gateway ingestion gap:
- `series_c_covenant_and_arr_memo.pdf` (contractual covenant memo by Anna Thomas and Kirsty Harrison pinning the GBP 42.00M Series C Tranche B crossing test across FY2027 Q1-Q4, the exact combine identity `ARR(q) = B0 * R_net(q) + N_contracted(q)`, the RevOps Recognized Contracted ARR definitions including one-time SLA credit exclusion, bundled PS carve-out, unwaived 90-day convenience break-clause exclusion, live-provisioning recognition trigger, and Annual Committed-Minimum API Ratchet Reset rules; states WHAT only, never HOW to model or link)
- `enterprise_order_form_terms_extract.pdf` (legal terms extract defining `COMMIT_RATCHET` vs `FLEX_CAP` schedules, burst-waiver cap rules, staging-key exclusions, and standalone-selling-price PS allocation rules)
- `billing_v2_migration_engineering_notice.txt` (engineering notice from Roger Burgess documenting the Q2-Q3 2026 v1-to-v2 billing consolidation cutover, discrete quarterly seat-pack pricing grid, and partial automated crosswalk coverage)
- `revops_q4_2026_closeout_notes.eml` (close-out correspondence between Francesca Edwards and Joe Pearson noting Q4 2026 close timing and FY2027 forecast handoff)
- `billing_ledger_2024_2026.csv` (~63,418 rows, large messy CSV #1: monthly invoices, partial-month prorations, annual prepays, legacy v1 shadow shells, and generic `CREDIT_ADJUSTMENT` memos)
- `workspace_usage_snapshots_2024_2026.tsv` (~26,140 rows, large messy TSV #2: monthly workspace seats, persistent `sso_domain_hash` with 3.8% missingness, `webhook_integrations_cnt`, `sso_enforced_flag`, `multi_region_flag`, `seat_util_6m_delta`, `sponsor_turnover_flag`, `escalated_tickets_qtr`)
- `api_daily_burst_log_2026.csv` (~38,412 rows: Oct-Dec 2026 daily API calls by environment `production` vs `staging` and daily burst-waiver cap telemetry)
- `bank_ar_settlements_2026.csv` (~19,284 rows: bank wire remittances, remittance batch IDs, and AR timing settlement dates closing Q4 2026 cash to GBP 8.9452M)
- `crm_account_hierarchy_2026.csv` (3,847 existing orgs mapped to 3,700 corporate legal parent groups and parent MSA seat-pool caps)
- `crm_order_forms_2024_2027.csv` (multi-year signed order forms for 518 prospective FY2027 new-logo orgs `ORG-3848`..`ORG-4365` plus 248 scheduled Year-2/3 ramps on existing active multi-year orgs)
- `signed_enterprise_amendments.jsonl` (side-letter JSONL overrides: PS carve-out allocations, unilateral 90-day break clauses, `COMMIT_RATCHET` vs `FLEX_CAP` designations)
- `implementation_provisioning_log_2024_2026.csv` (1,142 completed deployments linked to valid 2024-2026 non-shadow signups with right-skewed Gamma lag distribution, architecture, and quarterly queue depth)
- `billing_migration_map.csv` (partial 32% automated v1-to-v2 migration crosswalk covering 24 of 74 shadow shells)
- `subscription_renewals_2024_2026.csv` (3,298 completed renewal/churn gate outcomes across 2,079 unique non-shadow organisations on 12m and 24m contracts with post-renewal ARR ratios; zero shadow rows)
- `cluster_outage_incident_log_2026.json` (P1 routing outage log documenting the 14-15 Nov 2026 `uk-man-02` incident)
- Two domain-native unlabelled product-operations files: `relayops_webinar_pipeline_2026.csv` and `engineering_sprint_velocity_2026.csv`.

Never filed: Never label shadow shells as `is_shadow_duplicate` or credit memos as `is_sla_credit` vs `is_overlap_reversal`; never file FY2027 realized provisioning dates or FY2027 renewal outcomes; never mention Mixture-Cure MLE, Farewell cure models, Gate-3 screening jumps, or model-selection metrics in any shipped memo; never ship a data dictionary or readme narrating traps.

Goldens: Two deliverables matching the lender covenant filing brief (`written_brief_pack`):
- `alderbrook_fy2027_arr_forecast_memo.docx` (executive lender covenant forecast brief opening on the `2027-Q3` milestone crossing call, GBP 43.22M point forecast and GBP 42.95M to 43.49M honest range, with concise sections on year-end ARR closure, contractual FY2027 additions, installed-base retention trajectory, and covenant headroom)
- `alderbrook_fy2027_arr_model.xlsx` with five domain-native sheets (first sheet opens on the `2027-Q3` call): `Executive Covenant Summary`, `Opening ARR Reconciliation`, `Contracted Additions & Ratchets`, `Installed-Base Retention`, and `Quarterly ARR Trajectory`. Every number synced from `figures.json`.

Free: Prose tone in memos/emails, formatting polish of the `.docx` brief and `.xlsx` tabs, non-decisive CRM metadata columns (industry vertical, account executive region), and distractor row content.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Reconcile 31 Dec 2026 Installed-Base Opening ARR across billing, hierarchy, SSO, bank settlement, and outage logs (entity linkage and accounting closure) | hard | S1 | Reconciled opening base ARR GBP 36.92M (Enterprise GBP 14.71M; double-counted parent-child shadow-shell ARR stripped GBP 3.05M) | 25.0 |
| Independent step 2: Apply Series C covenant and RevOps ARR recognition rules to FY2027 signed order forms, side-letter amendments, provisioning logs, and daily API burst telemetry (contractual rule and measurement judgment) | hard | S2 | Cumulative FY2027 recognized contracted additions Q1 GBP 1.74M, Q2 GBP 4.92M, Q3 GBP 10.23M, Q4 GBP 14.80M | 25.0 |
| Independent step 3: Forecast FY2027 installed-base cumulative net dollar retention across maturing 12m, 24m, and 36m renewal walls via unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Expansion MLE (single modeling and estimation step) | hard | S3 | Cumulative FY2027 installed-base NDR ratio Q1 0.9597, Q2 0.9154, Q3 0.8939, Q4 0.8712 | 25.0 |

Pair test: Verified in `task40/generator/core.py` (`no figure moves with another step's stump`): dropping S1 moves only Step 1 figures (`S1_B0_total`, `S1_B0_enterprise`, `S1_overlap_stripped`) while all Step 2 and Step 3 figures remain exact; dropping S2 moves only Step 2 figures (`S2_N_Q1`..`S2_N_Q4`); dropping S3 moves only Step 3 figures (`S3_NDR_Q1`..`S3_NDR_Q4`). Under `profile = pairs`, dropping any single step alone leaves the milestone call at `2027-Q3` (`S1 = 41.29M` Q2, `S2 = 41.12M` Q2, `S3 = 40.84M` Q2; all < GBP 42.00M with >= 3.9x honest spread of room), whereas dropping any pair flips the call (`Step1+Step2` -> `2027-Q1` at `42.13M`, `Step1+Step3` -> `2027-Q2` at `43.58M`, `Step2+Step3` -> `2027-Q2` at `43.24M`).

Combine: For each FY2027 quarter `q in {2027-Q1, 2027-Q2, 2027-Q3, 2027-Q4}`, `ARR(q) = B0 * R_net(q) + N_contracted(q)`, yielding GBP 37.17M (`2027-Q1`), GBP 38.71M (`2027-Q2`), GBP 43.22M (`2027-Q3`), and GBP 46.96M (`2027-Q4`), crossing the GBP 42.00M Series C Tranche B covenant milestone first in `2027-Q3`. Combined quarterly ARR figures require multiple steps and are never graded as standalone criteria (only the `2027-Q3` milestone crossing call is graded under Recommendation = 15 points).

Points shape: Recommendation 15.0 + Step 1 25.0 (3 items at 8.33 pts) + Step 2 25.0 (2 items at 12.5 pts) + Step 3 25.0 (2 items at 12.5 pts) + Instruction following 10.0 = 100.0; largest single item 12.5 (< 20.0 cap). One hard step lost alone earns 75; any two hard steps lost plus call flip earn 35; reflex, rigorous standard, cutoff, generous, and hedge routes each earn 10; calibrated earns 35.

## Alternative paths

Valid routes: Twelve coupled defensible specifications across all three steps (including 10 unpartitioned 6-feature Mixture-Cure specifications and 2 domain-partitioned Mixture-Cure specifications) all cross GBP 42.00M in `2027-Q3` (Q3 range GBP 42.95M to 43.49M, Q2 range GBP 38.49M to 38.94M): (1) Golden (365-day proration + bank closure; OLS architecture-and-queue provisioning lag; unpartitioned 6-feature Weibull-latency logit-cure Joint MLE -> `2027-Q3`, GBP 43.22M); (2) Unpartitioned L2-penalized (`0.10` / `0.40`) Mixture-Cure MLE + 365.25-day proration (`2027-Q3`); (3) Unpartitioned Log-logistic susceptible latency Mixture-Cure MLE + 91.25-day quarters (`2027-Q3`); (4) Unpartitioned Log-normal susceptible latency Mixture-Cure MLE + 360-day proration (`2027-Q3`); (5) Unpartitioned Probit and Cloglog cure-incidence links + 2025-2026 / 2026-only provisioning windows (`2027-Q3`); (6) Unpartitioned Huber-robust and 1%-trimmed expansion MLE + L1 median provisioning regression (`2027-Q3`); (7) Domain-partitioned (3 embeddedness in cure, 3 friction in latency) Weibull+logit and Log-logistic+probit Mixture-Cure MLEs (`2027-Q3`, proving unpartitioned and partitioned analysts converge inside the same band); plus cluster bootstrap resamples (all 12/12 file `2027-Q3`).

Wrong approaches: (1) Reflex / Direct / Hedge route (raw active billing `B0 = GBP 39.74M`, unslipped headline CRM TCV/term + all ramps + raw mean ratchets `N = GBP 4.00M / 7.32M / 16.49M / 19.76M`, trailing 12-month seasoned NDR `0.9864 / 0.9730 / 0.9634 / 0.9537`) calls `2027-Q1` (`GBP 43.19M`, 10/100), ruled out by Q4 bank remittance closure (`GBP 8.95M` settled cash vs `GBP 9.93M` raw billed), covenant memo PS/break-clause/ratchet exclusions, and the observable Gate-3 minus Gate-1 screening survival jump on workspaces with `seat_util_6m_delta < -0.05` (`0.000` vs observed `+0.2784`); (2) Rigorous Standard route (32% crosswalk only `B0 = GBP 39.06M`, flat average onboarding lag + immediate Q1 mean-ratchet booking `N = GBP 3.91M / 6.86M / 13.53M / 17.26M`, discrete-time tenure logistic regression + renewal OLS across all 6 workspace observables `R_net = 0.9829 / 0.9606 / 0.9449 / 0.9310`) calls `2027-Q1` (`GBP 42.30M`, Q2 `GBP 44.38M`, 10/100), ruled out by the 50 unmapped zero-cash shadow shells in `bank_ar_settlements_2026.csv`, anniversary-quarter covenant wording, and the operational Gate-3 screening jump check (`+0.1731` vs observed `+0.2784`); (3) Over-correction routes (`generous` stripping all 73 standalone subsidiaries, all SLA credits, all ramps/ratchets, and setting cure fraction to zero; `cutoff` dropping missing-SSO accounts, VPC backlog, and multi-year accounts with `seat_util_6m_delta < -0.05 / -0.10 / -0.15 / -0.20`) call `No FY2027 Trigger` (`2027-Q3 = GBP 22.40M` / `29.72M`, 10/100), ruled out by separate subsidiary bank wires, `cluster_outage_incident_log_2026.json`, and collapsed Gate-3 jump (`+0.0319` vs `+0.2784`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Reconciled 31 Dec 2026 total opening base ARR B0 (GBP 36.92M) and Enterprise opening ARR (GBP 14.71M) | assembly-reconciliation | `billing_ledger_2024_2026.csv` closed to `bank_ar_settlements_2026.csv`, `crm_account_hierarchy_2026.csv`, `workspace_usage_snapshots_2024_2026.tsv`, `cluster_outage_incident_log_2026.json` | 35.81M to 38.02M (total); 14.27M to 15.15M (Enterprise) (3% floor; variant spread 0.01M) | method shortcut: sums raw active billing run-rates (GBP 39.74M) or applies partial 32% crosswalk only (GBP 39.06M) without bank-remittance parent-child closure | - | Step 1 result |
| R2 | Total double-counted parent-child shadow-shell ARR stripped via bank-settlement and seat-pool closure (GBP 3.05M) | assembly-reconciliation | Zero-cash shadow-shell closure in `bank_ar_settlements_2026.csv` plus parent MSA seat-pool caps in `crm_account_hierarchy_2026.csv` | 2.95M to 3.14M (3% floor; variant spread 0.05M) | narrow look: strips GBP 0.00M raw, strips only GBP 0.90M from partial crosswalk, or over-strips GBP 5.98M by dropping standalone subsidiaries | - | Step 1 result |
| R3 | Cumulative FY2027 Q1 and Q2 contractually recognized new-logo, ramp, and API ratchet additions (GBP 1.74M Q1; GBP 4.92M Q2) | framing | `series_c_covenant_and_arr_memo.pdf`, `enterprise_order_form_terms_extract.pdf`, `crm_order_forms_2024_2027.csv`, `signed_enterprise_amendments.jsonl`, `implementation_provisioning_log_2024_2026.csv`, `api_daily_burst_log_2026.csv` | 1.69M to 1.79M (Q1); 4.77M to 5.07M (Q2) | unfinished chain: books headline CRM TCV/term on scheduled start dates without PS carve-outs, break-clause exclusions, architecture provisioning lag, or sustained-minimum anniversary ratchets (GBP 4.00M Q1; GBP 7.32M Q2) | - | Step 2 result |
| R4 | Cumulative FY2027 Q3 and Q4 contractually recognized new-logo, ramp, and API ratchet additions (GBP 10.23M Q3; GBP 14.80M Q4) | framing | Same contractual covenant rules and empirical provisioning/burst-cap records as R3 | 9.92M to 10.53M (Q3); 14.35M to 15.24M (Q4) | method shortcut: applies flat average provisioning lag and 3-month mean API usage without burst-waiver cap stripping (GBP 13.53M Q3; GBP 17.26M Q4) | - | Step 2 result |
| R5 | FY2027 Q1 and Q2 cumulative installed-base net dollar retention ratio (0.9597 Q1; 0.9154 Q2) | modeling | Unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Posterior-Embeddedness Expansion MLE on `subscription_renewals_2024_2026.csv` and `workspace_usage_snapshots_2024_2026.tsv` | 0.9309 to 0.9885 (Q1); 0.8879 to 0.9429 (Q2) (3% floor; variant spread 0.010) | self-confirming check: extrapolates trailing 12-month seasoned NDR (0.9864 Q1; 0.9730 Q2) or discrete-time tenure logistic regression (0.9829 Q1; 0.9606 Q2) onto unscreened 36-month renewal walls | - | Step 3 result |
| R6 | FY2027 Q3 and Q4 cumulative installed-base net dollar retention ratio (0.8939 Q3; 0.8712 Q4) and Gate-3 minus Gate-1 operational screening verification (+0.2960 vs observed +0.2784) | validation | Same unpartitioned 6-feature Joint Mixture-Cure MLE and observable 2024-2026 12-month Gate-3 minus Gate-1 check on `seat_util_6m_delta < -0.05` | 0.8671 to 0.9207 (Q3); 0.8451 to 0.8973 (Q4) | dismissed own evidence: fits proportional-hazards Weibull without cure fraction (0.8669 Q3; 0.8384 Q4) or tenure logistic regression (0.9449 Q3; 0.9310 Q4) despite failing the observable +27.84 pp Gate-3 screening jump | - | Step 3 result |
| R7 | First FY2027 quarter reaching GBP 42.00M Series C Tranche B covenant milestone (`2027-Q3`, projected GBP 43.22M, honest range GBP 42.95M to 43.49M) | forecasting | Combine identity `ARR(q) = B0 * R_net(q) + N_contracted(q)` vs GBP 42.00M threshold in `series_c_covenant_and_arr_memo.pdf` | Exact quarter `2027-Q3` | first story: calls `2027-Q1` (reflex/rigorous/hedge), `2027-Q2` (calibrated), or `No FY2027 Trigger` (generous/cutoff) | R1, R3, R4, R5, R6 | Recommendation |

Carry-forward: Step 1 owns R1 (`S1_B0_total`, `S1_B0_enterprise`) and R2 (`S1_overlap_stripped`), moved only by S1; Step 2 owns R3 (`S2_N_Q1`, `S2_N_Q2`) and R4 (`S2_N_Q3`, `S2_N_Q4`), moved only by S2; Step 3 owns R5 (`S3_NDR_Q1`, `S3_NDR_Q2`) and R6 (`S3_NDR_Q3`, `S3_NDR_Q4`), moved only by S3; R7 (`2027-Q3` call) combines all three steps and is graded solely as the 15-point Recommendation.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Reconciled opening base ARR B0 and Enterprise ARR | Missed | Missed | Right |
| R2 Double-counted parent-child shadow-shell ARR stripped | Missed | Missed | Right |
| R3 FY2027 Q1-Q2 recognized contracted additions | Missed | Missed | Right |
| R4 FY2027 Q3-Q4 recognized contracted additions | Missed | Right | Right |
| R5 FY2027 Q1-Q2 cumulative installed-base NDR | Missed | Missed | Right |
| R6 FY2027 Q3-Q4 cumulative installed-base NDR | Missed | Missed | Right |
| R7 First FY2027 quarter crossing GBP 42.00M covenant milestone | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any single step mechanism rescues at most 2 of 7 results (1 step = 25 points, leaving reflex + 1 fixed step at 35/100); rescues 2 of 7 results
Pair estimate: 35

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | One-time P1 SLA outage credits on `uk-man-02` | Deducted from Contracted ARR vs excluded from ARR reduction | Excluded from Contracted ARR reduction | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 2.2 ("One-time SLA service-level credits for documented platform incidents do not reduce Contracted Recurring ARR") |
| SF2 | Unlinked subsidiary billing shells under consolidated parent MSA | Included at face billing vs stripped where covered by parent MSA seat pool with zero incremental cash | Stripped where parent MSA covers seats and bank settlement shows zero incremental cash; standalone subsidiaries retained | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 2.1 + exact GBP 8.9452M cash closure in `bank_ar_settlements_2026.csv` |
| SF3 | Mid-December seat-expansion proration stubs | Annualized at Q4 sum x 4 vs exact `(billed_stub / days_covered) * 365` | Exact `(billed_stub / days_covered) * 365` (365 vs 365.25 vs 360 all `same call`) | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 2.3 + `same call` across day-count variants |
| SF4 | Bundled non-recurring implementation / PS fees in multi-year TCV | Annualized inside `tcv / term_years` vs carved out on standalone-selling-price basis | Carved out on standalone-selling-price basis per `signed_enterprise_amendments.jsonl` | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 3.1 |
| SF5 | Multi-year Year-2/3 ramps with unilateral 90-day convenience break clauses | Counted unconditionally vs excluded unless 90-day notice window has lapsed by 31 Dec 2026 without termination | Excluded unless 90-day notice window lapsed by 31 Dec 2026 | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 3.2 + `enterprise_order_form_terms_extract.pdf` |
| SF6 | Recognition quarter for signed FY2027 new-logo order forms | Scheduled `contract_start_date` vs production-provisioned go-live quarter (`provisioned_live`) | Empirical production-provisioned go-live quarter by architecture and queue depth | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 3.3 + `implementation_provisioning_log_2024_2026.csv` |
| SF7 | Annual Committed-Minimum API Ratchet Reset calculation | Trailing 3-month mean gross usage vs 80% of sustained trailing 3-month minimum production usage net of burst waivers and staging keys, >=15% threshold, booked at anniversary quarter | 80% of sustained 3-month minimum production usage (burst-capped, staging-stripped), >=15% threshold, anniversary quarter | Filed sentence in `enterprise_order_form_terms_extract.pdf` Section 4 + `series_c_covenant_and_arr_memo.pdf` Section 3.4 |
| SF8 | Multi-year renewal retention and covariate specification | Trailing 12m NDR vs tenure logistic regression vs Weibull PH vs Joint Mixture-Cure Renewal-Gate & Expansion MLE (unpartitioned 6-feature or domain-partitioned) | Unpartitioned 6-feature Joint Mixture-Cure Renewal-Gate & Expansion MLE (all 10 unpartitioned + 2 partitioned variants `same call`) | Observable 2024-2026 Gate-3 minus Gate-1 operational survival screening jump on `seat_util_6m_delta < -0.05` (`+0.2960` vs observed `+0.2784`; rivals `0.000` to `+0.2005`) |
| SF9 | Covenant crossing rule and tie-break | Strict `>` vs `>=` GBP 42.00M; quarterly cumulative vs standalone quarter | First FY2027 quarter with quarter-end cumulative `ARR(q) >= GBP 42.00M` (or `No FY2027 Trigger` if none) | Filed sentence in `series_c_covenant_and_arr_memo.pdf` Section 1 + `same call` (`2027-Q3` = GBP 43.22M) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Series C Tranche B covenant milestone threshold | GBP 42.00M | `series_c_covenant_and_arr_memo.pdf` Section 1 |
| As-of reporting date and forecast quarters | 31 December 2026; FY2027 Q1 to Q4 | `series_c_covenant_and_arr_memo.pdf` Section 1 |
| Combine identity | `ARR(q) = B0 * R_net(q) + N_contracted(q)` | `series_c_covenant_and_arr_memo.pdf` Section 1.3 |
| Unilateral break-clause notice window | 90 calendar days prior to ramp effective date | `enterprise_order_form_terms_extract.pdf` Section 2 |
| Annual API Ratchet trigger threshold & reset share | >= 15% over prior floor; reset to 80% of sustained 3-month minimum | `enterprise_order_form_terms_extract.pdf` Section 4 |
| Day-count basis for mid-month proration annualization | 365 days/year | `series_c_covenant_and_arr_memo.pdf` Section 2.3 (variant spread 0.01M across 360/364/365/365.25) |
| Empirical architecture provisioning lag parameters | `standard_cloud` 7.5+0.04*q; `sso_onprem_bridge` 34.0+0.22*q; `dedicated_uk_vpc` 58.0+0.36*q days (right-skewed Gamma lag) | Estimated from `implementation_provisioning_log_2024_2026.csv` (12-variant spread <= 0.25M on Q3 additions) |
| Unpartitioned 6-feature Mixture-Cure Renewal-Gate & Expansion parameters | `g=[-0.110, 0.949, 1.040, 0.566, 0.020, 0.101, 0.012]`, `b=[-0.764, 0.070, -0.049, -0.068, 0.711, 0.634, 0.422]`, `k=1.927`, `mu_e=0.078`, `mu_s=-0.170` | Estimated from `subscription_renewals_2024_2026.csv` + `workspace_usage_snapshots_2024_2026.tsv` (12-variant spread <= 0.015 on Q4 NDR across unpartitioned and partitioned fits) |

Variant battery: 12 variants of every modelled transport and reconciliation convention (day-count 360/364/365/365.25, AR timing haircuts, OLS/L1/trimmed/recent provisioning lag windows, and 10 unpartitioned 6-feature plus 2 domain-partitioned Mixture-Cure specifications across Weibull/log-logistic/log-normal latencies, logit/probit/cloglog links, L2 regularization, 1% trimming, Huber robust loss, and cluster bootstrap), all filing one answer (`2027-Q3`, Q3 range GBP 42.95M to 43.49M).

## Draw

Analysis type: Forecasting and predictive modeling (`forecasting`)
Answer shape: A forecast path with bands, plus its drivers (`forecast-bands-drivers`)
Weight: Assembly (`assembly`)
Data-native sentence: Alderbrook Systems Ltd must pinpoint which FY2027 quarter its RelayOps subscription book first reaches GBP 42.00M in Recognized Contracted Net ARR for its Series C Tranche B lender covenant filing, requiring a formal written covenant forecast memo (`.docx`, justified because the Series C facility agent requires a signed written brief alongside the supporting Excel model `.xlsx`).
People: Anna Thomas, Francesca Edwards, Roger Burgess, Kirsty Harrison, Joe Pearson, Vincent Walters (`guard.py names --geo uk --seed 4042`).

## Data provenance

Source: Real-world-mirroring unified operational SaaS database (`process_mirror`: calibrated to UK B2B enterprise SaaS billing, multi-year contract order-form, and subscription renewal benchmarks) generated deterministically by `build_production_saas_database(seed=4042026)`.
Behaves like the real thing: Heavy-tailed lognormal enterprise/growth/core ARR distributions, organic non-round counts (3,847 existing 2022-2026 orgs across 3,700 parent groups, 3,106 active Dec-2026 non-shadow orgs, 518 prospective FY2027 new-logo orgs, 63,418 billing lines), discrete quarterly seat-pack price grid collisions (14 to 61 lines per price point), domain-native bounded/count workspace telemetry (`webhook_integrations_cnt` 0..24, `seat_util_6m_delta` -0.440..+0.264, `escalated_tickets_qtr` 0..12), right-skewed Gamma provisioning lags, 3.8% missing SSO domain hashes, and exact cross-table GBP 8.9452M Q4 bank cash settlement conservation.
Genuine patterns: (1) Parent-subsidiary consolidated seat-pool shadow shells coexisting with standalone subsidiary contracts and one-time cluster SLA outage credits; (2) Deployment-architecture and queue-driven enterprise provisioning delays plus sustained 3-month minimum API ratchet qualification; (3) Observable workspace embeddedness (`webhook_integrations_cnt`, `sso_enforced_flag`, `multi_region_flag`) driving platform cure incidence separately from utilization/support friction (`seat_util_6m_delta`, `sponsor_turnover_flag`, `escalated_tickets_qtr`) driving accelerating susceptible disengagement latency across 12-month, 24-month, and maturing 36-month renewal walls.
Problems by process: Q2-Q3 2026 v1-to-v2 billing migration left 68% of consolidated shadow shells absent from `billing_migration_map.csv`; side-letter amendments in `signed_enterprise_amendments.jsonl` override CRM CSV headers; daily incident bursts and staging API keys contaminate gross monthly API totals.
Breadth: 17 shipped files across 5 formats (CSV, TSV, JSON/JSONL, PDF, TXT/EML) including 2 large messy tables (>26k and >63k rows) and 2 unlabelled domain-native distractors.

## Tried and rejected

- v1 (2026-12-18, voided, `runs/v1_void/run1.md`): Four-package allowance optimization in Toronto/CAD (Vervain Canvas Automate) using three separate estimator-recovery steps (Tamer simultaneous binary-game MLE, Burtless-Hausman smeared-kink metered-tariff MLE, and two-sided (S,s) Brownian renewal PDE) on disjoint `_draw_*_panel` streams. Rejected because Run 1 cracked Burtless-Hausman Step 2 unprompted (logged as reflex `R292`), landed the recommended package at 0.48 holistic / 50.0 strict triage, and failed the upgraded 2026-12-18 `portfolio_audit.py` gate on 6/6 blocks (3x `estimator_recovery`, disjoint stream generators, policy-PDF + parameter-file doc frame, and saturated combine archetype). Completely abandoned and redesigned from scratch as v2 (Alderbrook Systems Ltd, UK/GBP, unified coupled database, 3 honest distinct step kinds with max 1 modeling step).
