# Fellow-Portfolio Duplicate & Anti-Template Audit Report

- **Verdict:** `Verdict: UNIQUE`
- **Mode:** `design` (Stage 2, pre-pack generation)
- **Date:** `2026-12-18`
- **Task:** `ag_task15` (**Klangwerk Audio GmbH**, Vienna & Graz, Austria, EUR, as of `2026-09-30`; `product-analytics` / `opportunity-sizing-decision`)
- **Architecture:** `v3` (full re-root after Review 1 Send-Back of `ag_task15 v2` / portal `e10c0e38` and Stage-2 rejection of the early Alderwick/Baggot draft)
- **Fellow ID:** `d1b48eec-a3bc-463b-8b68-12075d238b7f`
- **Mechanical Gate Exit Codes:**
  - `portfolio_audit.py check ag_task15 --enforce`: `0` (`PASS`; max similarity `0.11`)
  - `template_check.py ag_task15`: `0` (`PASS`; max overlap `2/7`)
  - `guard.py heart ag_task15`: `0` (`PASS`; max driver/stump overlap `0.04`)
  - `skeleton.py check ag_task15`: `0` (`PASS`; `severity none` across all cards, lineages, and client examples)

## Stamped Artifact MD5 Hashes

- `prompt.txt md5: 2202bdc81fff16469c9105a2b941199b`
- `DESIGN_NOTE.md md5: 66d1cf21956924c0980b3909de233c81`
- `generator/core.py md5: 4017eb445bf10525a26f27007a3d177e`
- `.claude/skills/fingerprint/cards/ag_task15.json md5: d9c66e1ae62d308ecf0fb06c63d72f5e`
- `target.zip md5: none (Stage 2 design)`
- `submission.md md5: none (Stage 2 design)`

---

## Reconstructed 5-Line Domain-Free Solving Path (Nouns Stripped)

1. **Data design & business realism:** One coupled synthetic operational platform database representing `18,420` active subscribers partitioned into three behavioral usage segments (`50%` light, `26%` steady, `24%` heavy) and two pricing tiers (`14,857` standard, `3,563` plus) across `2,400` catalog items in four supplier groups. A single generator (`simulate_klangwerk_platform`) couples (a) 18 months of playback logs (~64,812 rows with ~6.2% offline-sync duplicates, `<30 sec` skips, a mid-year 28-sub-brand ownership transfer, and logged zero-balance unlock attempts) plus 18 monthly supplier settlement invoices, (b) production-grain aggregated `(week, layout, slot, item)` screen-impression and start counts collapsing `58,195` user-weighted sessions across 14 six-slot layouts with zero row-level click flags, and (c) 24 closed months of standard-tier expiring monthly credit-lot ledgers across the same `14,857` accounts, alongside three unlabelled operational distractors (`.tsv`, `.ndjson`, `.json`).
2. **Governing document role:** Decentralized `contract_and_operational_memos` frame — a bilateral supplier licensing contract PDF (purely commercial settlement terms, VAT basis, per-hour minimums, per-credit settlement fee), a 3-message internal product-planning email thread (commercial scope of five FY2027 roadmap candidates, binding upfront cash cap allowing at most one option, and binding `42.0%` gross contribution margin floor), and a finance/legal credit-expiry notice, plus two operational `.tsv` schedules (ownership transfers and 6-slot layout templates). Zero centralized policy-charter PDF + provisional/ratified Excel parameter workbook listing three forecast targets.
3. **Actual step work (Steps 1, 2, 3):**
   - **Step 1:** Deduplicate mobile sync retries and `<30 sec` skips, strip 10% reduced VAT, apply the Q2 28-sub-brand ownership transfer, compute bipartite subscriber-level User-Centric revenue-pool settlements with supplier-level Greater-Of per-hour minimums (`sum_u (pool_u / H_u) * H_{u,g}` vs `H_g * floor_g`), tie out against 6 post-transfer monthly invoices (`RMSE EUR 0.31k/mo` vs `EUR 17.32k/mo` aggregate pro-rata), and evaluate a proposed heavy-user pass whose incremental royalty surge (`EUR 545.7k`) pushes gross margin to `40.46%` (violating the binding `42.0%` floor). **Zero statistical parameter fitting.**
   - **Step 2:** Join aggregated layout-slot-item impression logs to the 14 layout templates, verify that Slot-2 start rate for group 3 drops `23.2%` beneath group 0 vs group 2 (`ratio = 0.768`, directly refuting Fixed-Position PBM's exact `1.000` invariance despite PBM's `R^2 = 0.9878`), fit a 9-parameter top-to-bottom Cascading examination & click-stopping model (`p_{l,k} = a[g_{l,k}] * prod_{j<k} q*(1 - a[g_{l,j}]*s[g_{l,j}])`) via nonlinear MLE/WLS/NLS across the 84 `(layout, slot)` cells, and attribute counterfactual 6-slot start lifts and supplier mix for two candidate UI features. **One process-grounded parametric attribution/estimation step.**
   - **Step 3:** Link stockout-capped monthly credit redemptions (`credit_wallet_monthly_2024_2026.csv`) to logged zero-balance unlock attempts (`listening_sessions_2025_2026.csv`) for the same `14,857` standard accounts to reconstruct uncensored 24-month demand traces (`median Fano = 4.12`, observed `cap = 3` expiry `49.99%`), then replay an exact nonparametric stateful FIFO credit-lot aging queue (`cap = 3 -> cap = 9`, `burn_in >= 12`) preserving observed multi-month burst-and-drought clustering to measure unlocked paid redemptions (`47.53k/yr`, `EUR 306.6k` cost) versus failing redeemed-only replay (`14.52k`), stationary Poisson FIFO (`14.00k`), and i.i.d. Negative Binomial FIFO (`29.94k`). **Zero statistical parameter fitting.**
4. **Combine & decision mechanics:** Constrained single-option commercial selection (`pick_one_of_few_options` / `option_comparison`): evaluate all five candidate initiatives' 12-month net incremental contribution (`Gross_Inc_Rev_ex_VAT - Inc_Royalties - Upfront_Cost`) subject to `Upfront_Cost <= EUR 240,000` (each option is `EUR 120k–165k`, every pair `>= EUR 255k`, binding to at most one option) and binding `Gross_Contribution_Margin >= 42.0%` (disqualifying `Unlimited_Backlist_Pass` at `40.46%`). Each single missed step flips the apparent winner to a distinct wrong option (`S1 -> Unlimited_Backlist_Pass`, `S2 -> Frontlist_Spotlight_Shelf`, `S3 -> Rollover_Credit_Plus`; over-corrections -> `Podcast_AdFree_Club`).
5. **Deliverables:** `csv+html+xlsx` (`klangwerk_fy2027_unit_economics.csv`, `klangwerk_fy2027_roadmap_brief.html`, `klangwerk_fy2027_option_sizing.xlsx`).

---

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` & `DESIGN_NOTE.md` | Honest? | Concept family |
|---|---|---|---|---|
| **Step 1** | `definition_or_measurement_judgment` | Deterministic bipartite User-Centric revenue-pool + contractual Greater-Of per-hour accounting settlement, Q2 imprint-transfer application, session dedup/VAT netting, and monthly publisher statement tie-out (`0` fitted statistical parameters; `portfolio_audit` detects `reconciliation_linkage`). | **YES** (genuinely non-estimator contractual accounting definition & cross-ledger reconciliation) | `bipartite_user_centric_greater_of_royalty_settlement` (OPEN; 0 portfolio or OS matches) |
| **Step 2** | `attribution_or_causal_analysis` | Aggregated `(layout, slot)` top-to-bottom Cascading Home-Shelf examination & click-stopping attribution vs Fixed-Position PBM (`R^2 = 0.9878`), verified via Slot-2 cross-layout contrast (`0.768` vs `1.000`) and estimated via 9-parameter `L-BFGS-B` Binomial MLE / WLS / NLS / Poisson deviance (`_fit_cascade_from_agg`). | **PASS WITH CANDOR NOTE** — genuinely causal/structural slot-stopping attribution, **but** functionally also the task's **1 of 3** parametric estimation/model-specification step (not "0/3" parametric estimation as loosely phrased in `DESIGN_NOTE.md` line 127). Strictly satisfies `<= 1` model-fitting step and remains 0-copy under either label. | `cascading_shelf_examination_attribution` (OPEN; 0 portfolio, BP, or OS matches) |
| **Step 3** | `decision_or_tradeoff_analysis` | Cross-table stockout reconstruction (`credits_redeemed + zero_balance_unlock_attempts`) + nonparametric empirical stateful FIFO credit-lot aging queue replay (`_run_fifo_wallet_matrix`, `cap = 3 -> 9`, `burn_in >= 12`) preserving multi-month burst-and-drought traces (`0` fitted statistical parameters; parametric Poisson & i.i.d. NB are the *failing* shortcuts). | **YES** (genuinely non-estimator operational state-machine inventory trade-off replay) | `stateful_bursty_fifo_credit_wallet_breakage` (OPEN; 0 portfolio or OS matches) |

---

## 7 Holistic Human-Reviewer Duplicate Tests

### Test 1 — Noun-Swap / Full-Skeleton Test (All Scenarios + Parallel Sessions): **PASS**
- **Checked against all 6 Returned builds:**
  - `eb2d6d23` & `c6f70dbb` (Gen-1 additive channels + `state_dependent_observation_intensity`): zero structural or conceptual overlap.
  - `f8e700dc` (`task4 v19`), `2d026b3c` (`ag_task13 v5`), `5f7affd1` (`ag_task4 v5`), and `e10c0e38` (`ag_task15 v2`): all four were Gen-2 `policy_pdf_plus_param_file` + 3 disjoint synthetic estimator-recovery streams (`estimator_recovery x 3`) substituted into a tier/gate table. `ag_task15 v3` eliminates every Gen-2 hallmark: decentralized `contract_and_operational_memos`, one coupled user/catalog platform, only 1 parametric estimation step (`Step 2`) alongside deterministic contractual accounting (`Step 1`) and nonparametric stateful FIFO queue replay (`Step 3`), constrained 5-option selection under binding cash & margin screens, and `csv+html+xlsx`. Specifically vs returned `ag_task15 v2` (`e10c0e38`), DSC Slutsky MLE, Kleven-Waseem notch bunching, Choo-Siow matching, and GO/HOLD/STOP charter gates are 100% excised.
- **Checked against same-domain (`product-analytics`) parallel builds:**
  - `task40 v2` (`READY`, `product-analytics / forecasting`): multi-period FY2027 ARR covenant quarter-crossing forecast (`parent_subsidiary_seat_pool_and_credit_closure` + `contractual_milestone_and_ratchet_recognition_boundary` + `mixture_cure_embeddedness_renewal_gate_forecast`; `docx+xlsx`). Completely different decision form, combine topology, deliverables, and all 3 analytical mechanisms.
  - `task1 v8` (`READY`, `product-analytics / forecasting`): Go/Hold/Stop paid-channel spend evaluation (`unlabelled_pool_apportioned_by_varying_mix` + `endogenous_supply_instrument` + `record_algorithm_inversion`; `csv+xlsx`). Zero overlap (all `source_rates_fitted_to_pool_totals` overlap from the rejected Alderwick/Baggot draft is gone).
- **Checked against all 15 Approved, 4 `RUNS`, and remaining `READY` builds** (including `ag_task13 v6`, `task33 v11`, `dr_task1 v1`, `dr_task2 v7`, `dr_task3 v4`, `ag_task1/2/5/10/14`, `task6/16/20/22/23`):
  - `task20 v6` (`APPROVED`, `quantitative-finance`, `option_comparison`): endowment commitment-program liquidity stress test (`term_ended_by_another_units_event` + `terms_reset_at_maturity`, `operational_records_only`, `docx+xlsx`). Swapping nouns does not yield anything resembling bipartite User-Centric Greater-Of royalty pools, Cascading shelf attribution, or expiring FIFO credit-wallet breakage.
  - `task16 v4` (`RUNS`, `general-statistics-data-science`, `option_comparison`): patient record-linkage rule selection (`coincidental_agreement_joint_frequencies` + `record_algorithm_inversion` + `frame_population_mismatch`, `pdf+xlsx`). Zero noun-swap similarity.
  - `ag_task13 v6` (`RUNS`, `energy-systems-utilities`): municipal utility rate conformance (`staggered billing calendarization` + `DER NEM grandfathering forfeiture` + `69 kV AC Newton-Raphson loop losses`, `csv+py+xlsx`). Despite superficial words like "credit-bank" in NEM grandfathering, `ag_task13 v6` has no expiring FIFO credit-lot aging queue, no zero-balance stockout reconstruction, no bipartite user-centric pools, and no cascade click model.
  - `task33 v11` (`READY`, `physical-environmental-sciences`): telemetry conformance audit (`span-gas cylinder custody/decay` + `watchdog baseline lock-in & depot queue` + `AR(1) composite block cumulant`). Zero noun-swap similarity.
  - `dr_task1 v1`, `dr_task2 v7`, `dr_task3 v4`, `ag_task1 v6`, `ag_task14 v15`, `task4 v21`: zero mechanical or conceptual noun-swap similarity (max `portfolio_audit` similarity `0.11`, max `guard.py heart` similarity `0.04`).

### Test 2 — Step-Kind Honesty & Anti-Estimator-Factory Test: **PASS**
- Direct code inspection of `ag_task15/generator/core.py` confirms **at most 1 parametric estimation step** across the 3 independent steps:
  - **Step 1** (`_settle_royalties`, lines 389–615): 100% deterministic contractual accounting & ledger reconciliation (`0` fitted statistical parameters; `0` optimization calls).
  - **Step 2** (`_fit_cascade_from_agg`, lines 672–832): The task's **sole** parametric behavioral attribution/estimation step (`L-BFGS-B` over 84 `(layout, slot)` cells fitting 9 `(a_g, s_g, q)` parameters via Binomial MLE / WLS / NLS / Poisson deviance vs Fixed-Position PBM). Note: `DESIGN_NOTE.md` line 127's phrasing `"0/3 model_or_estimator_choice"` relies on classifying Step 2 under `attribution_or_causal_analysis`; a skeptical reviewer will recognize Step 2 as 1 process-grounded parametric estimation/attribution step, which **still strictly passes** the `<= 1` estimator-step cap and does NOT trigger the `>= 2` estimator-factory failure rule.
  - **Step 3** (`_run_fifo_wallet_matrix`, `_estimate_wallet_replay`, lines 145–181 & 845–972): 100% nonparametric stateful FIFO lot-aging queue replay on reconstructed observed user traces (`red3_obs + unmet3_obs`; `0` fitted statistical parameters; zero deterministic pinned-constant arithmetic). The failing rivals (`rigorous` stationary Poisson and `calibrated` i.i.d. Negative Binomial) are the ones that fit parametric distributions and fail.
- Genuine 3-way work diversity: contractual bipartite accounting & statement reconciliation + structural click-stopping attribution + cross-table censoring reconstruction & stateful inventory queue replay.

### Test 3 — Unified Business Realism vs Disjoint Planted-Puzzle Design Test: **PASS**
- **Single coupled platform universe:** `simulate_klangwerk_platform(seed)` generates ONE coupled population of `18,420` subscribers (organic non-round) and `2,400` titles across 4 publisher groups:
  - Step 1 listening hours (`H_user_pub`), Step 2 shelf session openings (`u_open_w` weighted by the same subscriber archetypes `arch`, `n_sessions = 58,195` organic non-round), and Step 3 Standard-plan credit-wallet demand (`std_idx = ~is_plus`, `n_std = 14,857` organic non-round, Markov burst/quiet transitions coupled to the same `arch`) all live on the exact same `user_id` & `title_id` universe.
  - `listening_sessions_2025_2026.csv` (~64,812 rows with ~6.2% mobile offline-sync duplicates, `<30 sec` skips, and `zero_balance_unlock_attempts`) physically bridges Step 1 and Step 3; `catalog_titles.csv` bridges Step 1 and Step 2.
- **Production-grain Shelf telemetry:** `home_shelf_slot_metrics_2026.csv` aggregates sessions to `(week_start, layout_id, slot_pos, title_id, impressions, starts)` — ZERO row-level `click_1..click_6` synthetic giveaway.
- **Binding commercial constraints:**
  - `EUR 240,000` upfront cash cap binds the roadmap to at most ONE option (individual costs `EUR 120k–165k <= 240k`; every pair `>= EUR 255k > 240k`).
  - `42.0%` gross contribution margin floor genuinely disqualifies `Unlimited_Backlist_Pass` (`40.46% < 42.0%` across all 5 seeds and all `792/792` Cartesian combinations, whereas pro-rata yields `76.17%` and pro-rata+floor yields `44.13%`).
- **Zero sterile synthetic tells:** No `_sim_step1/2/3` disjoint mini-worlds, no exact round balanced grids (`24,000`, `26,280`, `64,000`, `120,000` with 0% missingness), no `N(0,1)` latent risk indices, and no inline unexplained magic multipliers in golden or shipped formulas. (Minor non-blocking `core.py` note: line 995 uses `ret_roy_mult = 2.05` strictly inside the `over`/`generous` failure-mode simulation, approximating `12.7 hr/mo * EUR 0.52/hr` — never in golden or shipped docs.)

### Test 4 — Concept / Method Family Closure Test (`OS-01..OS-55` & `BP-01..BP-20`): **PASS**
- **All 20 Fellow-ID closed econometric concept families (`BP-01..BP-20`) + portfolio families (`supply_endogeneity_2sls_iv`, `twoway_fe_limited_mobility_akm`):** **0 overlaps.**
  - Explicitly checked Step 2 (`cascading_shelf_examination_attribution`) vs `BP-18` (`default_specific_consideration_slutsky_asymmetry` on returned `ag_task15 v2`): completely distinct mechanism (ranked-list sequential top-to-bottom click-stopping & scroll abandonment `Craswell/DBN` vs discrete-choice default-option price-asymmetry Slutsky inattention).
- **All 55 Client Closed Overused Stumping Strategies (`OS-01..OS-55`):** **0 deciding overlaps across all three independent steps.**
  - **Step 1 (`bipartite_user_centric_greater_of_royalty_settlement`):**
    - Clear of `OS-09` (adverse selection): taker eligibility (`>= 12 hr/mo`) and `65%` uptake are pinned and applied identically by both failing pro-rata (`76.17%`) and golden User-Centric+Greater-Of (`40.46%`).
    - Clear of `OS-29` / `OS-32` (mix transport / composition standardization): User-Centric vs Pro-Rata is a bilateral contractual accounting identity shifting baseline FY2026 `Major_Frontlist` payout by `+63%` (`EUR 490.7k -> EUR 801.0k`) on the exact same subscriber population.
    - Clear of `OS-45` (current register applied to past): Q2 2026 imprint transfer is secondary Layer-1 hygiene; pro-rata fails post-transfer (`F1a = 490.7k`, `F1b = 218.4k`, `F1c = 76.17%`) even with updated imprints.
    - Clear of `OS-50` (curved/threshold margin vs straight line): applying Greater-Of floors directly to aggregate pro-rata (`pro_rata_with_floor`) still misses all 3 Step 1 bands (`526.2k`, `512.1k`, `44.13%` passing `42.0%` floor).
  - **Step 2 (`cascading_shelf_examination_attribution`):**
    - Clear of `OS-31` (neighbor displacement/cannibalization): no untreated neighbor spillover or DiD control contamination; models within-screen top-to-bottom ranked-list sequential examination & click-stopping vs Fixed-Position PBM (`gamma_k * a_g`).
    - Clear of `OS-49` (projection holding moving intermediate fixed across periods): no multi-period state feedback; Fixed-Position PBM is already falsified on static historical layouts by the `23.2%` Slot-2 drop (`ratio = 0.768` vs `1.000`).
    - Clear of `OS-26` (longitudinal repeated-exposure fatigue) and `OS-19` (competing-risks survival censoring).
  - **Step 3 (`stateful_bursty_fifo_credit_wallet_breakage`):**
    - Clear of `OS-22` (censored limit treated as exact value): exact zero-balance attempts are directly observed in the coupled session table (cross-file linkage, not Tobit censoring), AND crucially both `rigorous` (stationary Poisson FIFO) and `calibrated` (i.i.d. Negative Binomial FIFO matching every user's exact mean AND exact variance `Fano = 4.12`) use 100% uncensored demand `red3 + unmet3` yet STILL miss all Step 3 bands (`14.00k` and `29.94k` vs `47.53k`) and flip the winner to `Rollover_Credit_Plus` (`+EUR 454.7k` and `+EUR 351.9k` vs `Commuter_Audio_Companion`)!
    - Clear of `OS-53` (cross-variable correlation), `OS-17` (distributed-lag adstock), `OS-49` (rivals already run full dynamic `cap = 3 -> 9` FIFO state updates), and `OS-50` (rivals already evaluate the exact nonlinear FIFO expiry cutoff per user).

### Test 5 — Proactive Emergent Gen-N Portfolio Cap (3-Task Fellow-ID Pattern Check): **PASS**
Exact frequency audit across all **49** active/committed peer builds (`15 APPROVED`, `4 RUNS`, `30 READY`) in the freshly regenerated `portfolio_digest.md` / `portfolio_skeletons.md`:
- `doc_frame = contract_and_operational_memos`: `7` peers (`ag_task13 v6`, `dr_task2 v7`, `task30 v3`, `task31 v3`, `task33 v11`, `task4 v21`, `task40 v2`), **each** using a distinct `combine_archetype` (`1` each of 7 different combine types; `0` using `option_comparison`).
- `combine_archetype = option_comparison`: `2` peers (`task16 v4` [RUNS, `operational_records_only`, `pdf+xlsx`], `task20 v6` [APPROVED, `operational_records_only`, `docx+xlsx`]).
- **`(doc_frame, combine_archetype)` = `(contract_and_operational_memos, option_comparison)`:** **`0` peers** (`ag_task15 v3` is the **1st copy**).
- **`(doc_frame, actual_step_work)` = `(contract_and_operational_memos, other_analytical+other_analytical+reconciliation_linkage)`:** **`0` peers** (**1st copy**).
- **`(doc_frame, step_kinds triad, combine_archetype)`:** **`0` peers** (**1st copy**).
- **Declared `step_kinds` triad** (`attribution_or_causal_analysis + decision_or_tradeoff_analysis + definition_or_measurement_judgment`): **`0` peers** across all 50 cards (and even if Step 2 were labelled `model_or_estimator_choice`, `decision + definition + model` also has **`0` peers**!).
- **`combination_structure = constrained_option_contribution_comparison`:** **`0` peers** (**1st copy**).
- **Deliverable set `csv+html+xlsx`:** **`0` peers** across the entire portfolio (**1st copy**; avoids saturated `pptx+xlsx` / `deck_pack` and `docx+xlsx` clusters).
- **Result:** Zero 3-task emerging pattern collision on any solving skeleton tuple.

### Test 6 — Planted Model-Selection Contest Check: **PASS**
- `prompt.txt`, `DESIGN_NOTE.md`, and all three planned shipped commercial documents (`publisher_licensing_agreement.pdf`, `fy2027_product_proposals_email.txt`, `wallet_rollover_addendum.txt`) prescribe **zero** holdout RMSE/MAPE/Brier, AIC/BIC, CV, or statistical diagnostic-test contests.
- Step 1's monthly publisher statement check (`EUR 0.31k/mo` vs `EUR 17.32k/mo`) is an accounting remittance tie-out against audited supplier invoices, not a model-selection contest.
- Step 2 rejects Fixed-Position PBM via direct structural falsification (Slot-2 drop ratio `0.768` beneath Frontlist vs Indie, despite PBM's `R^2 = 0.9878`), and all 9 Cascade objectives (Binomial MLE, WLS, unweighted NLS, Poisson deviance, shared-`s` MLE/WLS, drop layout 0/1, H1 split) agree inside the band.
- Step 3 uses nonparametric FIFO replay (all 8 steady-state replay variants agree inside the band), verified against actual observed `cap = 3` expiry (`49.99%` vs Poisson `23.43%`) and logged zero-balance attempts.
- Mechanical `template_check.py ag_task15` exits `0`.

### Test 7 — Client 19 Accepted Examples Reskin Check (`client_skeletons.json`): **PASS**
- Audited against all 17 accepted handbook examples (`handbook:1..17`), both December 7 accepted review-guide examples (`guide:fx-hedges`, `guide:retail-media`), and all `html:*` and `review:*` entries in `client_skeletons.json`.
- Closest domain/form analogs checked explicitly:
  - `handbook:4` (home feed holiday decision, `pick_one_of_few_options`): turns on render-exit deterrence (`projection_holds_moving_intermediate`), holdout transport (`transport_effect_modifiers`), and holiday load (`seasonal_shift_calibration`) — zero overlap with `ag_task15 v3`.
  - `handbook:2` (`Try First` subscription CM2) & `review:2d1b99c1` (subscription price change): turn on `composition_versus_behaviour`, `reporting_lag_nowcast`, `non_parallel_pre_trend`, `treatment_changes_who_is_observed` — zero overlap.
  - `html:recipe-app-home-card` (weekly Home card): turns on `uncertainty_at_shared_unit` (family plans) and `self_selection_into_treatment` — zero overlap.
  - `handbook:3` (Band 5 queue/cohort): nearest mechanical entry in `skeleton.py check` at `severity none` (`lessons new`, `mechanisms new`, `moves new`).

---

## Nearest 3 Portfolio Neighbors

1. **`task40 v2` (`READY`, `product-analytics` / `forecasting` — same domain, same `contract_and_operational_memos` frame):**
   - *Why genuinely different:* Forecasts the first FY2027 fiscal quarter in which a B2B SaaS book crosses a GBP 42M ARR lender covenant via parent-subsidiary seat-pool remittance closure, ASC 606 milestone/ratchet recognition, and mixture-cure renewal MLE (`multi_period_forecast`, `docx+xlsx`). `ag_task15 v3` picks one of five consumer audio product roadmap options under binding cash and gross margin screens via bipartite User-Centric Greater-Of royalty pools, Cascading Home-Shelf attribution, and bursty FIFO credit-wallet breakage (`option_comparison`, `csv+html+xlsx`).
2. **`task20 v6` (`APPROVED`, `quantitative-finance` / `forecasting` — nearest mechanical neighbor `sim = 0.11`, shared `option_comparison` / `pick_one_of_few_options`):**
   - *Why genuinely different:* Tests which endowment commitment program survives a liquidity policy under stressed capital calls (`term_ended_by_another_units_event` + `terms_reset_at_maturity`, `operational_records_only`, `docx+xlsx`). Completely different data structure, document frame, deliverables, and all three analytical mechanisms.
3. **`dr_task2 v7` (`READY`, `physical-environmental-sciences` / `anomaly-detection` — tied mechanical nearest `sim = 0.11`, shared `contract_and_operational_memos`):**
   - *Why genuinely different:* Builds a ranked regulatory exceedance bridge across coastal sulfur source sectors using front-door dispersion mediation, fuzzy regression kink IV, and closed-loop reagent mass-balance (`reconciled_bridge_or_audit`, `pptx+xlsx`). Zero structural, conceptual, or domain overlap.

---

## Required Changes (Stage 2) & Non-Blocking Stage-3 Pack Guardrails

- **Required Stage-2 Changes:** **None** (`Verdict: UNIQUE` — clear to proceed to Stage 3 pack generation).
- **Non-blocking Stage-3 Build Guardrails (verified again in Stage-4 `pack` mode):**
  1. Emit full account-month rows (`user_id, year_month`) for `credit_wallet_monthly_2024_2026.csv` (matching the `14,857` Standard subscribers in `subscribers_2025_2026.csv` and linking directly to `zero_balance_unlock_attempts` in `listening_sessions_2025_2026.csv`) rather than a compressed cohort summary, so Step 3 nonparametric FIFO replay executes organically on the shipped tables.
  2. Keep `publisher_licensing_agreement.pdf`, `fy2027_product_proposals_email.txt`, and `wallet_rollover_addendum.txt` 100% free of any model-selection language, diagnostic contest rules, or `DESIGN_NOTE` terms (`User-Centric vs Pro-Rata divergence`, `Cascade`, `PBM`, `Fano`, `Markov`, `stockout truncation`), and preserve authentic production mess without zero-missingness sterile grids.
  3. Re-run `duplicate-auditor` in `pack` mode at Stage 4 once `target.zip` and `submission.md` are built so exact `target.zip` and `submission.md` MD5s are verified against the shipped files.
