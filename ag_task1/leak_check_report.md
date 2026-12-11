# leak check, ag_task1

**Verdict: REVIEW.** 16 files read, 55 golden figures and 10 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: borrow, balt-car, recall, nord-mom, skag-rev, oren-val, katt-vol, rigorous, champion, invoices, post-footprint, cutoff, correlated, utilization, approves, shortcut, jyll-qual, direct, parent, orders, missed, native-unit, annualized, production, forced

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `NSC_Sleeve_Deployment_Policy_2027.pdf`: 9 of 25 stump-paragraph terms appear (borrow, recall, champion, utilization, direct, parent); read whether the document names the move
- **REVIEW** `NSC_Trading_Operations_Handbook_2026.pdf`: 14 of 25 stump-paragraph terms appear (borrow, balt-car, recall, nord-mom, skag-rev, oren-val); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `historical_sleeve_cost_summary_2024_2026.xlsx`: names 9 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `sleeve_deployment_plan_2027.xlsx`: names 9 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `sleeve_champion_registry_2026.csv`: names 9 of 10 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `sleeve_code_crosswalk.csv`: names 9 of 10 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `sleeve_deployment_plan_2027.xlsx`: 6 ISO dates after 2026-12-31, e.g. 2027-01-01
- **REVIEW** `target_short_baskets_2027.csv`: 180 ISO dates after 2026-12-31, e.g. 2027-01-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 4)
- **REVIEW** `metadata.json`: files[1].description shares the design note's stump vocabulary (borrow, recall, parent): say what the task decides, not how
- **REVIEW** `metadata.json`: files[5].description shares the design note's stump vocabulary (borrow, recall, champion, annualized): say what the task decides, not how
- **REVIEW** `metadata.json`: files[7].description shares the design note's stump vocabulary (borrow, recall, utilization): say what the task decides, not how
- **REVIEW** `metadata.json`: files[8].description shares the design note's stump vocabulary (recall, utilization, forced): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated Stage 4 `leak-reader` read strictly on scratch copy (`/tmp/leak-ag_task1-v2/` holding `prompt.txt` and `target/`):

### Questions 1 to 6
1. **A method or step announced.** None for any analytical or econometric estimation method (no mention of multiple-testing/selection-bias shrinkage, order-size endogeneity or IV estimation with LP flows, nonlinear/convex stock-loan utilization pricing, recall hazard modeling, or day-count annualization). Scope, exclusions, data hygiene, and estimand counterfactual definitions are filed in `NSC_Sleeve_Deployment_Policy_2027.pdf` (Sec. 1.1, 1.2, 2.1, 2.2, 2.3) and `NSC_Trading_Operations_Handbook_2026.pdf` (Sec. 1.1-1.2).
2. **Candidates already ranked (Gate G).** none.
3. **A helper-only artifact.** none. All 16 shipped files serve plausible organisational functions.
4. **An answer leak.** none. No projected 2027 gross return, 2027 execution cost, 2027 short-leg financing cost, 2027 net expected active return, or Approve/Hold call appears anywhere in the pack.
5. **A filed sentence read literally.** Policy Sec. 1.1 (`PROPOSED_2027` in scope, `DRAFT_2026` excluded, inclusive 4.50% binary threshold allowing zero approvals), Sec. 1.2 (firm-wide overhead excluded), Sec. 2 / 2.1 / 2.2 / 2.3 (additive net-return identity, arithmetic 12x annualization, proportional EUR 250M order scaling + 2027 notional weighting * planned two-way turnover, post-deployment utilization including ongoing borrow + forced recall buy-ins), and Handbook Sec. 1.2 (retain one record per unique ID).
6. **One thing.** No single shortcut makes the prompt routine; the three rate components turn on independent analytical problems (multiple-testing/correlation selection bias, LP-flow-identified concave execution impact, and post-footprint stock-loan specialness/recall buy-ins).

### REVIEW verdicts
- `NSC_Sleeve_Deployment_Policy_2027.pdf`: `harmless` (governance policy pinning scope, hurdle, and estimand definitions without naming analytical methods).
- `NSC_Trading_Operations_Handbook_2026.pdf`: `harmless` (internal systems/operations handbook documenting code migration, mixed dates/replays, and archive schemas neutrally).
- `historical_sleeve_cost_summary_2024_2026.xlsx`: `harmless` (historical raw champion/pilot summary in desk-code order; no 2027 forecast, net return, ranking, or call).
- `sleeve_deployment_plan_2027.xlsx`: `harmless` (proposal register in proposal-ID order; no cost/return estimates, scores, or approval calls; `effective_date = 2027-01-01` is scheduled launch start).
- `target_short_baskets_2027.csv`: `harmless` (`effective_date = 2027-01-01` is planned 2027 deployment start, not realized post-cutoff data).
- `metadata.json` (`files[1,5,7,8].description`): `harmless` (factual table-content descriptions without naming analytical moves).

Verdict: CLEAR

### Pass 2 read (domain-fit prompt rewrite, `prompt.txt` md5 `77441d2ac00b23790295d23c2c1b815e`, `target.zip` md5 `cc73b79afbf95216c2a075299fc26e01`)

Isolated Stage 4 `leak-reader` Pass 2 read strictly on scratch copy holding rewritten `prompt.txt` and unpacked `target/` (plus plain-text Office/PDF dumps inside the scratch copy):

1. **A method or step announced.** None of the three core quantitative methods (multi-trial selection-bias/shrinkage debiasing, market-impact functional form or LP-flow IV correction, or nonlinear stock-loan fee/recall-hazard/partial-month modeling) is announced anywhere. `prompt.txt` sentence 3 uses `"market-impact execution cost"` (mild domain framing without naming any impact law or IV step); scope, exclusions, accounting identities, and data hygiene are pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` (Sec. 1.1, 1.2, 2.1, 2.2, 2.3) and `NSC_Trading_Operations_Handbook_2026.pdf` (Sec. 1.1-1.2).
2. **Candidates already ranked (Gate G).** none.
3. **A helper-only artifact.** none.
4. **An answer leak.** none. Zero 2027 forecasts, net active returns, approval/hold calls, hidden sheets/rows/cols, comments, defined names, or PDF annotations appear anywhere in the pack.
5. **A filed sentence read literally.** All policy and handbook rules read literally; reader flagged one mild literal nuance on `prompt.txt` sentence 3 (`"market-impact execution cost"` vs Policy Sec. 2.2 `"total execution and implementation-shortfall cost"`). Main-thread ruling: cleared by isolated `determinism-judge` Pass 2 (`determinism_check_report_pass2.md`, CLEAN PASS 6/6 on literal prompt-sentence replay, `prompt.txt` edits: none), since Policy Sec. 2.2 pins total implementation shortfall and sentence 6 names `"execution cost"`.
6. **One thing.** No single file, sentence, column, or pattern makes the ask routine; every core part turns on genuine Quantitative Finance analysis (post-selection alpha modeling across 20-200 trials per sleeve, causal market-impact modeling across 33,600 parent orders with external LP flows, and nonlinear post-footprint stock-loan borrow and recall modeling across 21,600 invoices and 1,519 recall notices).

### Pass 2 Realism and dates notes
- Reader noted pre-existing v2 pack characteristics (2026-12-28 / 2026-12-30 workbook save stamps on full-December files, 252-weekday flow calendar, `EU030-EU599` non-target historical stock-loan tickers, and Policy Sec. 1.2 naming the facilities distractor). Main-thread ruling: all pre-existing v2 pack items passed `audit_containers.py` (0 FAIL, 0 WARN) and `determinism-judge` Pass 2 (`target.zip: None`, zero giveaways, zero unpinned forks); `target.zip` kept byte-identical (`cc73b79afbf95216c2a075299fc26e01`).

### Pass 2 REVIEW verdicts
- `NSC_Sleeve_Deployment_Policy_2027.pdf` (sweep 4, main-thread ruling): `harmless` (governance policy pinning scope, hurdle, and estimand definitions without naming analytical methods).
- `NSC_Trading_Operations_Handbook_2026.pdf` (sweep 4, main-thread ruling): `harmless` (operations handbook documenting code migration, mixed dates/replays, and archive schemas neutrally).
- `historical_sleeve_cost_summary_2024_2026.xlsx` (sweep 6): `harmless` (historical backtest and pilot-scale cost summary in fixed `NSC-S1..S6` order; no 2027 forecasts, net returns, or rankings).
- `sleeve_deployment_plan_2027.xlsx` (sweeps 6 & 9): `harmless` (proposal register listing planning inputs only; `effective_date = 2027-01-01` is planned calendar-year 2027 launch start).
- `target_short_baskets_2027.csv` (sweep 9): `harmless` (`effective_date = 2027-01-01` is planned 2027 target short basket start, not realized post-cutoff data).
- `metadata.json` (`files[1,5,7,8].description`, sweep 13, main-thread ruling): `harmless` (factual table-content descriptions without naming analytical moves).

Verdict: CLEAR (Pass 2, zero leaks; all 6 REVIEW groups ruled harmless; prompt.txt sentence 3 literal compliance verified 6/6 by determinism-judge Pass 2)
