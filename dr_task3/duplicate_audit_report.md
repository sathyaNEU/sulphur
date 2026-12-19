# Fellow-Portfolio Duplicate & Anti-Template Audit Report

- **Verdict: UNIQUE**
- **Mode:** design
- **Date:** 2026-12-19
- **Task:** dr_task3 (Hanbit Quartz and Silicon-Carbide Materials Corp., South Korea)
- **Architecture:** v6 (Arch 6, revised after Stage 2 `REVISE` audit)
- **Fellow ID:** `d1b48eec-a3bc-463b-8b68-12075d238b7f`
- **Mechanical `portfolio_audit.py check dr_task3 --enforce` exit code:** `0` (`PASS`)
- **Mechanical `template_check.py dr_task3` exit code:** `0` (`PASS`)
- **Mechanical `skeleton.py check dr_task3` exit code:** `0` (`PASS`)
- **Stamped MD5s:**
  - `prompt.txt md5: f835272a80a3f48cf2233708552d39a0`
  - `target.zip md5: none (Stage 2 design)`

---

## Executive Summary

Following the Stage 2 `REVISE` audit, all four required structural realism and coupling fixes were implemented in `dr_task3/generator/core.py`, `dr_task3/DESIGN_NOTE.md`, `dr_task3/prompt.txt`, and `.claude/skills/fingerprint/cards/dr_task3.json` and independently verified in Python:

1. **Physical 300mm fungibility, zero phantom depot-line caps, and balanced LP delivery:** All four product classes are physically interchangeable 32-inch (300mm-bore) UHP quartz crucible shells (`300mm-EUV`, `300mm-NAND`, `300mm-Logic`, `300mm-Power`, `0` occurrences of `200mm`), `depot_grade_intake_cap_by_h` has `0` phantom depot-grade caps across all 5 depots and 4 half-years, and Step 3 LP grade ratios stay physically balanced (`0.394-1.335` vs Step 2 demand, eliminating the prior `2.6x-3.3x` Logic flooding).
2. **Genuinely binding ISO-4/ISO-5 cleanroom shuttles:** Comparing full-network LP vs `shuttle_corridors=[]` independently confirms `+30.24`, `+31.57`, `+30.45`, and `+29.05` crucibles/half-year of shuttle lift across `2028-H1..2029-H2`, with `36.00`, `37.62`, `39.19`, and `38.03` ISO-4 EUV shuttle transfers and `145.89-153.52` total shuttle units per half-year.
3. **Realistic Step 1 hub leverage, organic non-round swap obligations, seed-varying floor, and `0/26` accidental golden calls:** Active non-outage swap hubs (`W1_Yongin`, `W4_Pohang`, `W5_Anseong`, `W6_Osong`) sit cleanly inside `3.06x-3.18x` leverage (down from `16.7x-26.4x`), `pool_L` contains `0` multiples of 5 or 10, ending physical floor varies organically across seeds (`1,089-1,101` across seeds `202961-202965`) with exact 0-error conservation (`1,014 + 2,797 - 2,715 = 1,096` on seed `202961`), and `step1_one_fact` (`S_0 = 1,651.5`) yields `Reserve(2028-H2) = 1,192.5 > 1,190.0` (`0 / 26` accidental golden crossings).
4. **Full date-window and card sync:** Zero stale `2023` or `200mm` strings across `core.py`, `DESIGN_NOTE.md`, and `cards/dr_task3.json`, with all graded figures, conservation totals, and `1,190.0` floor synced verbatim.

All 7 Holistic Human-Reviewer Duplicate Tests **PASS** (0 FAIL, 0 WARN) and mechanical `portfolio_audit.py check dr_task3 --enforce` exits `0`. Arch 6 (`dr_task3 v6`) clears Stage 2 design audit with **`Verdict: UNIQUE`**.

---

## Reconstructed 5-Line Domain-Free Solving Path

Stripping every industry noun, geographic label, currency, and organization name from `dr_task3 v6`:

1. **Line 1 (Data design & business realism):** One unified, physically conserving synthetic operational database spanning 5 asymmetric locations, 17 operating lines, and 4 finish tiers of one fungible physical hardware shell over 72 continuous months (`2022-01` to `2027-12`), asserting exact seed-varying integer conservation (`Opening + Receipts - Consumed + ZeroSumTransfers == Floor`, `1,014 + 2,797 - 2,715 = 1,096` on seed `202961`) linking historical receipts directly to 1,730+ completed multi-unit operating runs, paired with a year-end 7-node bilateral lending/clearing ring (`3.06x-3.18x` non-outage hub leverage, zero round multiples of 5/10) and a coupled 4-supplier / 5-location / 8-corridor forward qualification and shuttle network with zero phantom location-tier caps and genuinely binding transfer corridors (`+29.1` to `+31.6` lift), plus 2 unrelated admin distractors and 5-6% optional comment gaps.
2. **Line 2 (Governing document role):** `operational_records_only` -- one internal operations handbook (`.docx`, no regulatory policy PDF and no Provisional-vs-Ratified parameter workbook) pinning the continuity floor (`1,190.0`), the 4 semi-annual windows (`2028-H1..2029-H2`), physical blank fungibility across finish tiers, cumulative stock-flow reserve balance, third-party bailment exclusion, pro-rata pool clearing settlement, full-charge multi-unit abort scrap physics, and capacity/shuttle eligibility rules with zero methodology names.
3. **Line 3 (Step 1, Step 2, Step 3 actual work):**
   - **Step 1 (0 MLE / 0 regression):** Close exact 2022-2027 physical stock conservation across 5 locations (`1,096`), deduct customer bailment (`117` -> `979` own stock), and solve the unique pro-rata multilateral fixed-point clearing vector (`p = min(p_bar, e + Pi^T p)`) on a 7-node cyclic bilateral obligation graph where one non-adjacent outage cascades through paper-solvent direct counterparties (`773.5` realized vs `1,012.0` gross inflow, `S_0 = 1,581.5`).
   - **Step 2 (SOLE statistical model):** From completed `k=1` and `k=2` bimodal failure-time records across 4 finish tiers, estimate expected series minimum lifetime `E[min(T_1..T_k)] = integral S_g(t)^k dt` via any bimodal-preserving nonparametric, Bayesian-bootstrap, Monte Carlo, log-KDE, life-table piecewise-hazard, or 2-component mixture estimator (empirically verified on closed `k=2` 40-hour survival: `0.4706` obs vs `0.4483` ECDF vs `0.7686` single-Weibull) and project forward renewal consumption `k / E[min]` under scheduled migrations to `k=3, 4` (`752.5` in `2028-H2`, `810.9` in `2029-H1`).
   - **Step 3 (0 MLE / 0 regression):** Solve a deterministic multi-commodity capacitated linear program maximizing deliverable qualified supply across 4 suppliers, 5 line-matched certified locations with shared tier-weighted processing-bay slots (`1.85, 1.35, 1.05, 0.85`), genuinely binding shared inter-location shuttle corridors (including cleanroom-grade restrictions), and zero-phantom location-tier intake ceilings (`533.6` in `2028-H2`, `557.3` in `2029-H1`).
4. **Line 4 (Combine & decision mechanics):** Accumulate the ungraded physically conserving stock-flow reserve trajectory `Reserve(h) = S_0 + sum_{tau <= h} R_eff(tau) - sum_{tau <= h} D(tau)` over 4 sequential half-years (`1341.4, 1122.5, 868.9, 866.2`) and determine the first review window dropping to or below the `1,190.0` continuity floor (`2028-H2`; `first_crossing_period_forecast` / `stopping_time_crossing_horizon`).
5. **Line 5 (Deliverables):** One structured forecast table (`.csv`) and one self-contained interactive executive operations dashboard (`.html`) (`csv+html`).

---

## Step-by-Step Honesty Table

| Step | Declared `step_kind` | Actual work class observed in `core.py` and `DESIGN_NOTE.md` | Honest? | Concept family |
|---|---|---|---|---|
| Step 1 (`R1`) | `reconciliation_or_entity_linkage` | Cross-ledger 2022-2027 stock conservation (`1,014 + 2,797 - 2,715 = 1,096`), customer bailment exclusion (`-117 -> 979`), and deterministic Eisenberg-Noe pro-rata cyclic clearing fixed point (`0` MLE, `0` regression; 5 deterministic solvers agree `773.3-773.5` inflow, `1,581.3-1,581.5` `S_0`). | **Yes** | `multilateral_cyclic_clearing_fixed_point` (0 prior Fellow uses; 0 closed `OS-01..OS-55` overlap) |
| Step 2 (`R2`) | `model_or_estimator_choice` | Sole statistical modeling step: bimodal empirical survival order-statistic minimum-lifetime renewal integration `r_g(k) = k / int S_g(t)^k dt` verified on observed `k=2` 40h survival (`0.4706` obs vs `0.4483` ECDF vs `0.7686` single-Weibull); 8 distinct non-planted estimators (ECDF, Rubin Bayesian bootstrap, MC resample, log-KDE, 5h piecewise hazard, 2-comp Log-Normal/Gamma EM, composite k=1+k=2) all pass (`724.2-766.5` in `2028-H2`). | **Yes** | `bimodal_series_order_statistic_renewal` (0 prior Fellow uses; distinct from `task4 v23` pair-masked competing-cause attribution and outside `OS-01..OS-55`) |
| Step 3 (`R3`) | `decision_or_tradeoff_analysis` | Deterministic multi-commodity capacitated network flow LP (`_solve_lp_max`, `0` MLE, `0` regression) optimizing shared tier-weighted depot etch-bay capacity and binding ISO-4/ISO-5 shuttle corridors across 4 melters and 5 line-matched depots (5 LP/tie-break/MILP variants agree `533.0-533.6` in `2028-H2`). | **Yes** | `multicommodity_weighted_capacity_network_lp` (0 prior Fellow uses; 0 closed `OS-01..OS-55` overlap) |

---

## Holistic Human-Reviewer Duplicate Tests (1 to 7)

### Test 1 -- Noun-Swap / Full-Skeleton Test: **PASS**
- **Against Returned Gen-1 (`eb2d6d23`, `c6f70dbb`):** Zero overlap. No coded unit grid scored across parallel additive channels, no boilerplate cleaning quartet, no `F1/F2/F3` closeout, no additive threshold rule.
- **Against Returned Gen-2 (`f8e700dc` / `task4 v19`, `2d026b3c` / `ag_task13 v5`, `5f7affd1` / `ag_task4 v5`, `e10c0e38` / `ag_task15 v2`):** Zero overlap. No governing policy PDF with numbered targets, no Provisional-vs-Ratified parameter workbook, no 3-of-3 estimator-recovery factory (0 MLE in Steps 1 and 3), no ratified tier/gate lookup table, and `csv+html` instead of `json/csv+xlsx`.
- **Against All Committed Approved / RUNS / READY Builds (`task6 v22`, `task22 v19`, `task23 v2`, `ag_task2 v8`, `task39 v1`, `task20 v6`, `task26 v4`, `task33 v11`, `dr_task2 v7`, `task40 v4`, `ag_task13 v6`, `ag_task14 v15`, `ag_task15 v3`, `dr_task1 v1`, `ag_task1 v7`):** Swapping nouns from `dr_task3 v6` into any portfolio task yields zero shared solving path. Mechanical `portfolio_audit.py` max similarity across all 30 full skeletons is `0.13` (`task33 v11`), `template_check.py` max overlap is `1/7` (`dr_task2 v7` format mix only), and `skeleton.py` reports `severity none` against every card.
- **Against Parallel Same-Lane Build `task4 v23` (`DESIGN`, `general-statistics-data-science / forecasting`):** Although both occupy the client-assigned `(general-statistics-data-science / forecasting)` lane (`guard.py ban.pairing`), a strict noun-swap test confirms zero shared solving path: `task4 v23` audits ECN v4.3 rework and 24-month elastomer BOM kitting, fits Miyakawa/Usher-Hodgson asymmetric pair-masked 3-component competing-cause EM/MLE over 10 FMI winters, prices reman core-scrap and >48h temporary-boiler emergency cascades, and solves a discrete convex Newsvendor integral (`how-many` 120-kit containers, `csv+png+xlsx`); `dr_task3 v6` solves a cyclic Eisenberg-Noe clearing fixed point, integrates unmasked bimodal order-statistic survival `int S(t)^k dt`, solves a multi-commodity capacitated network LP with binding ISO-4 shuttles, and evaluates a cumulative reserve-exhaustion stopping time (`when`, `2028-H2`, `csv+html`).

### Test 2 -- Step-Kind Honesty & Anti-Estimator-Factory Test: **PASS**
- Direct code verification of `dr_task3/generator/core.py` confirms strictly **1 of 3** statistical modeling steps:
  - Step 1 (`_solve_eisenberg_noe`, lines 484-559): 0 MLE, 0 regression; pure conservation + deterministic fixed-point clearing.
  - Step 2 (`step2_golden`, lines 603-795): SOLE statistical model; 8 distinct non-planted estimators (ECDF, Rubin Bayesian bootstrap, MC resample, log-KDE, 5h piecewise hazard, 2-comp Log-Normal/Gamma EM, composite k=1+k=2) all land inside the graded bands without reverse-engineering a planted generator formula.
  - Step 3 (`_solve_step3_multicommodity_lp`, lines 866-975): 0 MLE, 0 regression; pure deterministic primal-dual multi-commodity capacitated LP.
- All three declared `skeleton.step_kinds` are genuinely distinct and honest.

### Test 3 -- Business Realism vs Disjoint Planted-Puzzle Design Test: **PASS**
- Independent Python verification of revised `dr_task3/generator/core.py` confirms all four prior `WARN` defects are resolved cleanly:
  1. **Fungible 300mm finish tiers & zero phantom depot-line caps:** `GRADES = ['300mm-EUV', '300mm-NAND', '300mm-Logic', '300mm-Power']` (all identical 32-inch / 300mm-bore shells differing only in cleanroom etch-liner qualification intensity `[1.85, 1.35, 1.05, 0.85]`). Zero phantom intake caps across all 5 depots and 4 half-years (`active_lines_dg[d][g] == 0 => intake_cap == 0`). Delivered grade ratios against Step 2 demand remain physically balanced across all 4 half-years (`2028-H1`: `[0.417, 0.892, 0.987, 0.920]`; `2028-H2`: `[0.394, 0.982, 1.314, 1.261]`; `2029-H1`: `[0.409, 0.918, 1.304, 0.824]`; `2029-H2`: `[0.687, 1.202, 1.335, 1.325]`).
  2. **Binding ISO-4/ISO-5 shuttle network:** Full LP vs no-shuttle LP across `2028-H1..2029-H2`: `507.95 vs 477.71 (+30.24, ISO-4 EUV 36.00)`, `533.62 vs 502.05 (+31.57, ISO-4 EUV 37.62)`, `557.30 vs 526.85 (+30.45, ISO-4 EUV 39.19)`, `580.70 vs 551.65 (+29.05, ISO-4 EUV 38.03)` (`145.89-153.52` total shuttle units/half-year).
  3. **Realistic Step 1 hub leverage, organic non-round obligations, seed-varying conservation, and `0/26` accidental golden calls:** Non-outage active swap hub leverages sit in `[3.06x, 3.18x]` (`W1_Yongin 3.10x`, `W4_Pohang 3.07x`, `W5_Anseong 3.18x`, `W6_Osong 3.06x`; `HQSM 0.17x`; `W2_Asan 0.09x`), `pool_L` contains `0` multiples of 5 or 10, ending physical floor varies organically by seed (`1,096, 1,089, 1,094, 1,094, 1,101` across seeds `202961-202965`) while closing exact 0-error integer conservation (`1,014 + 2,797 - 2,715 = 1,096` on seed `202961`), and `step1_one_fact` (`S_0 = 1,651.5`) produces `Reserve = [1411.4, 1192.5, 938.9, 936.2]` (`1,192.5 > 1,190.0` in `2028-H2`; `0 / 26` accidental golden crossings).
  4. **Internal date and card consistency:** Zero `2023` or `200mm` leftovers across `core.py`, `DESIGN_NOTE.md`, and `cards/dr_task3.json`; every figure in `cards/dr_task3.json` and `DESIGN_NOTE.md` matches `core.py` verbatim.
- *Stage 3/4 build-hygiene note (non-blocking):* Multi-seed truth holds `2028-H2` on 5/5 seeds (`202961-202965`), while golden holds `2028-H2` on 3/5 seeds (`202961, 202962, 202964`) with frozen build seed `202961` holding cleanly across all 20 crossed variants (`-67.5` below `1,190.0` in `2028-H2`, `+151.4` above in `2028-H1`).

### Test 4 -- Concept / Method Family Closure Test (Across Fellow ID + 55 Closed Strategies): **PASS**
- Zero overlap with Fellow-ID closed concept families (`BP-01..BP-20`) or any Approved, Submitted, Returned, RUNS, or READY build's analytical mechanisms.
- Zero deciding reliance on any of the 55 closed strategies (`OS-01..OS-55`): Steps 1 and 3 lie outside `OS-01..OS-55`, and Step 2's rigorous rival (`step2_single_weibull`) already applies exact nonlinear order-statistic scaling `k^(-1/beta)` and fails in-range on observed `k=2` 40-hour survival (`0.7686` vs `0.4706` observed) due to unimodal parametric misspecification of a bimodal survival distribution.

### Test 5 -- Proactive Emergent Gen-N Portfolio Cap (2-Copy Max Across Approved/Submitted/RUNS/READY): **PASS**
- Across all 50 active/committed builds in `portfolio_digest.md` and all 10 post-2026-12-17 cards declaring `skeleton.step_kinds`, `dr_task3 v6`'s solving skeleton (`doc=operational_records_only` + `step_kinds={reconciliation_or_entity_linkage, model_or_estimator_choice, decision_or_tradeoff_analysis}` + `combine=stopping_time_crossing_horizon` + `decision_form=first_crossing_period_forecast` + `deliv=csv+html`) has **0 prior copies** (copy #1 of 2 max).

### Test 6 -- Planted Model-Selection Contest Check: **PASS**
- Zero holdout RMSE/MAPE/Brier, BIC, AIC, CV, LRT, or diagnostic-test contests in `DESIGN_NOTE.md`, `prompt.txt`, `core.py`, or `cards/dr_task3.json`. Step 2's observed `k=2` 40-hour survival check is an unprescribed physical consistency check satisfied by 8 genuinely distinct nonparametric, Bayesian-bootstrap, Monte Carlo, KDE, life-table hazard, and mixture families.

### Test 7 -- Client 19 Accepted Examples Reskin Check: **PASS**
- Zero overlap with any of the 19 accepted client examples (`handbook:1..17`, `guide:fx-hedges`, `guide:retail-media`) or the 5 `html:*` template pairs in `client_skeletons.json`.

---

## Nearest 3 Portfolio Neighbors

1. **`task4 v23` (`DESIGN`, `general-statistics-data-science / forecasting` -- Pohjola Lampo Oy, Finland):**
   - Closest conceptual neighbor solely because both occupy the client-assigned `(general-statistics-data-science / forecasting)` lane with `operational_records_only` industrial reserve framing. Genuinely distinct on every solving step, combine structure, decision form, and deliverable (`ECN v4.3 + elastomer BOM + pair-masked competing-cause EM + reman/boiler Newsvendor lot-sizing [how-many, csv+png+xlsx]` vs `Eisenberg-Noe cyclic clearing + complete-lifetime bimodal order-statistic renewal + binding-shuttle multi-commodity LP + stopping-time crossing [when, csv+html]`).
2. **`task33 v11` (`RUNS`, `physical-environmental-sciences / data-quality-monitoring` -- VMAMC, Norway; mechanical `portfolio_audit.py` sim=0.13):**
   - Shares the declared `step_kinds` multiset `{reconciliation_or_entity_linkage, model_or_estimator_choice, decision_or_tradeoff_analysis}`, but diverges completely in domain, doc frame (`contract_and_operational_memos`), combine (`entity_or_schema_conformance_audit`), deliverables (`docx+csv+xlsx`), and mechanisms (NO2 cylinder custody + recursive O3 FIFO depot queue + AR(1) PM2.5 block cumulant deconvolution).
3. **`dr_task2 v7` (`READY`, `physical-environmental-sciences / anomaly-detection` -- Ise-Mikawa Bay, Japan; `template_check.py` nearest at 1/7 format mix only):**
   - Shares the declared `step_kinds` multiset and mixed operational file formats, but diverges completely in domain, doc frame (`contract_and_operational_memos`), combine (`root_cause_reconciled_bridge`), deliverables (`xlsx+docx`), and mechanisms (front-door stack dispersion + two-tank bunker dispatch + absorbing-chain waste-manifest reagent recycling).

---

## Required Changes

None. All 7 Holistic Human-Reviewer Duplicate Tests pass (`0 FAIL`, `0 WARN`) and mechanical `portfolio_audit.py check dr_task3 --enforce` exits `0`. Cleared for Stage 3 pack generation (`Verdict: UNIQUE`). Remember to re-run `duplicate-auditor` in `pack` mode at Stage 4 / `/approve` once `target.zip` and `submission.md` are cut.
