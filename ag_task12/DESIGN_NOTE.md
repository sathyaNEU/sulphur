# ag_task12 (v3): Brabant-Schelde Kredietbank NV 2027 Distressed-Credit Portfolio Retain-vs-Sell Valuation

## Draw

Subdomain: Banking, Credit & Financial Risk (collections and distressed-debt recovery)
Analysis type: Opportunity Sizing & Decision Support
Answer shape: An allocation plus its sensitivity (`allocation-sensitivity`)
Weight: Validation: out-of-time 2026 full-book backtests, held-out 2026 shared cost-center GL tests, and 2026 staleness-stratified claim approval diagnostics decide among competing operational models across seven Belgian distressed installment-credit portfolios.
Data-native sentence: Official trailing cash summaries, stock-allocated center budgets, and cached ACTIVE credit-guarantee flags misprice seven Belgian distressed portfolios because silent borrowers reactivate on non-monotonic silence-duration and seasonal bailiff-intercept cycles, collections servicing costs scale with legal-entry and handler-handoff turnover rather than open stock, and unrefreshed guarantee certificates decay silently between periodic reviews under tightened post-July-2025 regional scheme enforcement.
People: Martine Martens, Anne Janssens, Wouter Maertens, Magda Verbist, Nathalie Deckers, Thomas Devos

## Stump screen

Three strictly independent raw-operations estimation subsystems screened against all 22 tests (off the 45 closed cards of 2026-11-21, not a reflex in `precedents.json` R01-R109, nothing filed in policy, clean-data test, two records, waved-through assumption with precedent, plausible shallower story passing within-file checks, spans all 7 portfolios, worth >= 3x family spread, rival refuted by 2026 native-unit checks, golden fits blindly, no easier route, own open member, said out loud leaves >= 4 steps, rigorous standard route wrong, zero 2027 target observed, one-fact shortcut keeps 0%, two-sided over-correction fails, four run routes miss on both sides, forward window moves past history mean, zero construction tells).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Silent/dormant borrower non-monotonic silence-duration x seasonal reactivation (`stopped_units_return`) | N33, L60, L48: accounts labeled `WRITTEN_OFF_INACTIVE` after 6 silent months stay absorbed at zero or pay a flat duration-blind drip | 36-month `account_monthly_payment_tape_2024_2026.csv` (~128k rows) + out-of-time 2026 full-book cash backtest (F1 MAE 0.38 pp vs 4.90 pp absorbing Markov and 0.94 pp trailing-12m) | none | kept |
| S2 Shared-center workflow turnover & handler-handoff servicing cost (`turnover_not_stock_driver`) | L22, N03, L49: Finance's stock-allocated center budget (`collections_budget_allocation_2026.xlsx`) or stock-only GL regression prices 2027 servicing cost | 85k-row `workflow_event_log_2024_2026.csv` chronological `handler_id` transfers & legal/broken-promise flows joined to 144 shared-center `gl_collections_expense_2024_2026.csv` invoices (F2 2026 holdout MAPE 6.27% vs 22.44% stock-allocated and 22.63% stock OLS) | none | kept |
| S3 Interval-censored stale credit-guarantee certificate lapse (`served_state_outlives_source_failure`) | N11, N13, L46: cached `guarantee_status = ACTIVE` flags in `loan_guarantee_register_2026.csv` or flat raw review-lapse shares represent true live 2027 coverage | 6,800-row `facility_review_refresh_log_2024_2026.csv` across varying review intervals `Delta_t` and post-July-2025 scheme enforcement + 2,400-row `guarantee_claims_settled_2024_2026.csv` staleness-stratified approval rates (F3 RMSE 3.53 pp vs 43.68 pp nominal ACTIVE and 20.08 pp raw scheme lapse) | none | kept |
| S4 Branch calendar holiday delay on December cash cutoffs | N12: year-end bank holidays shift 3 days of December receipts into January | `monthly_book_cash_collections_2023_2026.csv` | 9, 13 (immaterial < 0.2 pp, no open book) | dropped |

## Deep reasoning

Task type: collections-recovery (Opportunity Sizing & Decision Support)
Domain test: Every graded quantity is Belgian distressed retail and micro-SME credit recovery economics in % of 31 Dec 2026 face balance: expected 2027 external unsecured borrower cash recovery (reconstructing silence-duration wage-attachment reactivation and Belgian `vakantiegeld`/year-end sweeps), expected 2027 direct servicing and legal handling cost (separating routine statement hosting from legal-notice entries, broken-promise rework, and bailiff-panel handoffs across shared regional cost centers), and expected 2027 third-party credit-guarantee payout recovery (integrating interval-censored certificate lapse hazards across Belgian regional schemes `VLAIO-KMO`, `SOWALFIN-REG`, and `FED-GARANTIE`).
Swap: Replacing Belgian installment-credit books, judicial wage-attachment reactivation spells, bailiff-panel workflow transfers, and cached SME guarantee certificates with hotel rooms or software tickets breaks every banking, legal-enforcement, and credit-guarantee relationship in the data.
Where the weight sits: Reconstructing three un-pre-digested operational states from raw bank logs (`account_monthly_payment_tape_2024_2026.csv`, `workflow_event_log_2024_2026.csv`, `facility_review_refresh_log_2024_2026.csv`) and proving each model against native-unit 2026 out-of-time and staleness-stratified falsification checks (F1-F3) without a single structural equation or shortcut column given in the policy or schemas.
Layer 1: Q1-2024 legacy regional book codes (`BSK-R1`..`BSK-R7`) mapped via `book_code_crosswalk.csv`, 320 duplicate batch rows in the raw payment tape and workflow log, 3 superseded `DRAFT_2026` rows in `portfolio_bids_and_schedules_2027.xlsx` (`schedule_status = BINDING_2027`), and 3 unlabelled non-collections banking distractors (`retail_branch_atm_uptime_2026.csv`, `mortgage_escrow_tax_disbursements_2026.xlsx`, `BSK_Branch_Cash_Vault_Audit_2026.pdf`); all dates are clean ISO `YYYY-MM-DD` (zero date-format parsing traps) and no cleaning item flips any retain-or-sell call.
Not one thing: Three completely disjoint subsystems on distinct axes (`when`, `what`, `against`) open distinct portfolios (`LUIK-MAAS`/`CHAR-SAMB` by S1, `LEUV-BRAB`/`GENT-LEIE` by S2, `BRUG-KUST`/`NAMU-ARDE` by S3); fixing any one stump alone on the reflex route lifts score from 10 to only 35/100 and still misclassifies 4 to 5 of 7 portfolios.
One-fact test: The single most helpful hint ("accounts labeled WRITTEN_OFF_INACTIVE reactivate on a silence-duration and seasonal curve") rescues only Step 1 (1 of 3 hard steps, 25 points) while leaving Steps 2 and 3 wrong; moreover, the coded one-fact shortcut on every step (`ofs_S1` flat silent return, `ofs_S2` total-event GL regression, `ofs_S3` raw post-Jul-2025 review lapse) keeps 0% of its step and misses the call.
Not semantics: Every term in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` is a literal accounting definition (`Net Economic Recovery = Unsecured Cash Recovery + Third-Party Guarantee Recovery - Direct Servicing & Legal Cost`, Retain iff `Net >= External Bid + 2.50 pp`); zero synthetic policy rules or ambiguous clauses exist.
Not rule application: The valuation policy defines only the three accounting streams and the 2.50 pp retention spread; it names zero reactivation hazard, zero cost-driver regression, zero handler-handoff detection rule, and zero interval-censored survival curve.
Estimand: For each of BSK's seven active regional distressed credit books as of 2026-12-31, expected Jan-Dec 2027 external unsecured borrower cash recovery (% face), direct servicing and legal handling cost (% face), third-party credit-guarantee payout recovery (% face), combined net economic recovery (% face), and Retain-versus-Sell disposition against `External_Bid_Pct + 2.50 pp` (`BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sections 1-2).
No decoy: No shipped document endorses a wrong call or states a flawed formula; Finance's `collections_budget_allocation_2026.xlsx` and `monthly_book_cash_collections_2023_2026.csv` are genuine, arithmetically exact historical accounting extracts that simply reflect stock-based allocation and trailing cash rather than forward 2027 economic flows.
No replay: Every 2027 figure is a forward out-of-sample projection from Dec-2026 operational states (`d_dec26` silence-age mix, 2027 scheduled legal/forbearance/panel-rotation workload, and Dec-2026 certificate staleness integrated into 2027 filing dates).
Pinned: Across 21 blind cross-specification variants (parametric log-normal, empirical 8-bin, gamma-kernel, cubic-logit, 3-tier seasonal, recent-24m, trimmed-severity S1; relative-NLS, OLS-NNLS, Huber, soft-L1, log-NLS, recent-24m S2; reviews-only, joint review+claims, claims-only, post-break-only, Weibull-post, trimmed-severity, mean-lag S3; plus 4 joint combinations), all 21 variants produce the exact same 7-book Retain-vs-Sell call (`RETAIN: LUIK-MAAS, CHAR-SAMB, GENT-LEIE`; `SELL: ANTW-NOORD, LEUV-BRAB, BRUG-KUST, NAMU-ARDE`), clearing every hurdle by >= 1.08 pp while every rival fails native-unit 2026 falsification F1-F3 by 3.65x to 15.80x.
Run forecast: Frontier runs are expected to lose Step 1 via method shortcut / dismissed own evidence (using trailing-12m book cash or an active-only absorbing Markov chain that treats `WRITTEN_OFF_INACTIVE` as dead), Step 2 via method shortcut (using Finance's stock-allocated cost table or stock/total-event GL regression without reconstructing handler transfers and legal-entry turnover), and Step 3 via method shortcut / unfinished chain (multiplying cached `ACTIVE` guarantee caps by historical payout rates or applying flat raw review-lapse shares without continuous interval-censored staleness integration).
Strategy label: WORKS IN FORM (three-subsystem raw banking operations valuation validated by 2026 out-of-time cash backtest, 2026 held-out center GL invoices, and 2026 staleness-stratified claim approvals)
Depth level: 5 on the client depth scale: three strictly independent hard steps on distinct axes (`when`, `what`, `against`) opening six of seven portfolios (`LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`) with 6 distinct wrong calls across the lattice and 3 distinct wrong calls across single-step drops.
Lesson: A model learns to reconstruct non-monotonic dormant-payer reactivation hazards from raw account payment histories, separate shared-center transition-turnover and handler-handoff costs from open stock in raw workflow logs, and invert interval-censored staleness decay on cached eligibility flags; all three deciding lessons (`stopped_units_return`, `turnover_not_stock_driver`, `served_state_outlives_source_failure`) are 100% open off the 45 closed cards of 2026-11-21 with zero accepted tasks on file.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 BSK raw banking archive (4,270 active Dec-2026 accounts across 7 books, 111,543 clean tape rows & 226,633 clean workflow events, legacy `BSK-R1..R8` mapped, 3 `DRAFT_2026` rows & 3 banking distractors dropped) | assembly-reconciliation | Valuation policy & crosswalk | exact control totals | method shortcut: leaves duplicate extract rows or draft bids in scope | - | Step-by-Step |
| R2 | Projected 2027 external unsecured borrower cash recovery (% face) for all 7 books via silence-duration x seasonal reactivation rollout (`LUIK-MAAS 14.40%`, `CHAR-SAMB 14.46%`, `ANTW-NOORD 5.96%`, `BRUG-KUST 10.20%`, `NAMU-ARDE 9.67%`, `LEUV-BRAB 9.62%`, `GENT-LEIE 9.03%`) | modeling | 28-variant battery & F1 2026 backtest | LUIK 13.96-14.84; CHAR 14.02-14.90; ANTW 5.71-6.15 | unfinished chain (N33, L60): trailing-12m cash or absorbing active-only Markov chain drops LUIK to 4.70% and CHAR to 4.54% | R1 | Step 1 (Ask 1) |
| R3 | Projected 2027 direct servicing & legal handling cost (% face) for all 7 books via shared-center stock + legal-entry + broken-promise + handler-handoff regression (`LEUV-BRAB 10.54%`, `GENT-LEIE 1.40%`, `CHAR-SAMB 4.06%`, `BRUG-KUST 3.75%`, `LUIK-MAAS 3.70%`, `NAMU-ARDE 3.70%`, `ANTW-NOORD 3.34%`) | modeling | 28-variant battery & F2 2026 GL holdout | LEUV 10.22-10.86; GENT 1.31-1.68 | method shortcut (L22, N03): Finance stock-allocated center cost or stock-only OLS puts LEUV at 3.88-4.48% and GENT at 4.91-6.38% | R1 | Step 2 (Ask 2) |
| R4 | Projected 2027 third-party credit-guarantee recovery (% face) for all 7 books via continuous interval-censored staleness survival by scheme (`BRUG-KUST 3.77%`, `NAMU-ARDE 3.20%`, `LEUV-BRAB 7.36%`, `ANTW-NOORD 6.02%`, `GENT-LEIE 4.87%`, `LUIK-MAAS 3.08%`, `CHAR-SAMB 2.92%`) | missingness-measurement | 28-variant battery & F3 2026 staleness claims | BRUG 3.48-4.40; NAMU 2.86-3.99 | dismissed own evidence (N11, N13, L46): nominal ACTIVE * payout or flat raw review-lapse puts BRUG at 11.91-17.19% and NAMU at 11.64-16.57% | R1 | Step 3 (Ask 3) |
| R5 | Native-unit 2026 falsification diagnostics (F1 2026 cash MAE 0.38 pp, F2 2026 GL MAPE 6.27%, F3 2026 staleness claim RMSE 4.84 pp; composite 1.00x vs rivals 3.27x-14.45x) | validation | 2026 held-out book cash, center GL & claims | composite <= 1.80x | dismissed own evidence (L48): tests active-payer accuracy and stock GL reconciliation rather than stratifying dormant silence age, shared-center turnover waves, and certificate staleness bins | R2, R3, R4 | Step-by-Step |
| R6 | Seven-portfolio 2027 Retain-vs-Sell recommendation (`RETAIN`: `LUIK-MAAS 13.78% vs 11.30%`, `CHAR-SAMB 13.31% vs 10.90%`, `GENT-LEIE 12.50% vs 10.60%`; `SELL`: `ANTW-NOORD 8.64% vs 12.30%`, `LEUV-BRAB 6.43% vs 8.60%`, `BRUG-KUST 10.22% vs 11.30%`, `NAMU-ARDE 9.17% vs 10.40%`) | synthesis | `Net = S1 + S3 - S2` vs `Bid + 2.50 pp` | exact Retain/Sell slate | unfinished chain (L49): misclassifies 6 of 7 books on both direct and rigorous routes | R2, R3, R4, R5 | Recommendation |

Carry-forward: Zero graded figures sit across steps. Step 1 (25 pts) owns `S1_LUIK_cash_pct`, `S1_CHAR_cash_pct`, `S1_ANTW_cash_pct` (moved solely by S1); Step 2 (25 pts) owns `S2_LEUV_cost_pct`, `S2_GENT_cost_pct` (moved solely by S2); Step 3 (25 pts) owns `S3_BRUG_guar_pct`, `S3_NAMU_guar_pct` (moved solely by S3); Final Recommendation (15 pts) grades only the Retain-vs-Sell slate; Instruction following (10 pts) grades workbook presence and structure. Combined Net Recovery (`S1 + S3 - S2`) lives in Combine and the workbook and is never double-graded across steps.

## Hidden factor record

No hidden factor: all three operational processes (dormant borrower wage-attachment reactivation, shared-center transition-turnover and handler-handoff costs, and silent interval-censored decay of cached credit-guarantee certificates) run uniformly across all seven portfolios (plus the legacy runoff book in Step 2) under single universal laws with realistic empirical noise (`F2` 6.27% MAPE, `F3` 3.53 pp RMSE, account-month `R^2 ~ 0.12`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance & deduplication | Missed | Right | Right |
| R2 Step 1 2027 unsecured cash recovery (S1) | Missed | Missed | Right |
| R3 Step 2 2027 direct servicing cost (S2) | Missed | Missed | Right |
| R4 Step 3 2027 third-party guarantee recovery (S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-book Retain-vs-Sell call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Silent accounts labeled WRITTEN_OFF_INACTIVE reactivate on a non-monotonic silence-duration and Belgian seasonal sweep curve; rescues 1 of 6 results (R2 / Step 1 alone, +25 pts).
Pair estimate: 10.0 (careful but hurried reflex route earns 10.0/100 on the 2026-12-07 Holistic Audit v6 rubric: 10 instruction following and 0 across all three hard steps and Recommendation; missing any two hard steps earns 35/100, strictly under the bar of 50).

## Stump core

All figures below come directly from `python3 ag_task12/generator/core.py` (Seed 1273, `rubric="v6"`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ANTW-NOORD | 12.30 | 8.64 | 0.353 | 6.39 | 12.02 | 6.39 | forced |
| BRUG-KUST | 11.30 | 10.22 | 0.406 | 12.05 | 24.36 | 12.05 | S3 |
| CHAR-SAMB | 10.90 | 13.31 | 0.216 | 2.57 | 6.79 | 2.57 | forced |
| GENT-LEIE | 10.60 | 12.50 | 0.149 | 3.07 | 10.47 | 3.07 | forced |
| LEUV-BRAB | 8.60 | 6.43 | 0.342 | 9.13 | 17.50 | 9.13 | S2 |
| LUIK-MAAS | 11.30 | 13.78 | 0.211 | 3.18 | 7.57 | 3.18 | S1 |
| NAMU-ARDE | 10.40 | 9.17 | 0.487 | 11.33 | 22.73 | 11.33 | forced |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  ag_task12`

Unobserved part: Three unrecorded 2027 operational quantities: (1) 2027 external cash recovery from Dec-2026 active and silent borrower cohorts whose wage-attachment sweeps have not yet landed, (2) 2027 book-level servicing and legal handling cost concealed inside shared regional cost-center GL totals, and (3) true surviving 2027 credit-guarantee coverage behind cached `ACTIVE` servicing flags whose underlying regional certificates lapse silently between reviews.
Instruments: `monthly_book_cash_collections_2023_2026.csv` reports trailing cash (`direct` puts `LUIK-MAAS` 7.57% Sell, `CHAR-SAMB` 6.79% Sell); `collections_budget_allocation_2026.xlsx` reports stock-allocated center expense (`direct` puts `GENT-LEIE` 10.47% Sell, `LEUV-BRAB` 17.50% Retain); `loan_guarantee_register_2026.csv` reports cached `ACTIVE` flags (`direct` puts `BRUG-KUST` 24.36% Retain, `NAMU-ARDE` 22.73% Retain).
Referee: None (no shipped file observes 2027 outcomes); forcing rests solely on three native-unit 2026 falsification checks (`observes_target: False`): F1 out-of-time 2026 full-book cash recovery MAE (0.376 pp vs 0.935-8.372 pp), F2 out-of-time 2026 shared cost-center GL monthly MAPE (6.267% vs 20.117-62.016%), and F3 2026 formal claim approval-rate RMSE across scheme x staleness bins (3.533 pp vs 14.298-53.758 pp); composite golden 1.00x vs ofs 3.65x, direct 6.14x, rigorous 7.45x, cutoff 7.45x, over_all 15.80x.
Strongest standard route: Active-only absorbing Markov roll-rate (S1) + stock-only GL regression (S2) + raw scheme review-lapse discount (S3) misclassifies 6 of 7 portfolios (`LUIK-MAAS 3.18`, `CHAR-SAMB 2.57`, `GENT-LEIE 3.07` wrongly Sell; `LEUV-BRAB 9.13`, `BRUG-KUST 12.05`, `NAMU-ARDE 11.33` wrongly Retain), earns 10/100 v6, and fails F1-F3 by 7.45x.
Said out loud: (S1) Accounts labeled `WRITTEN_OFF_INACTIVE` reactivate on a non-monotonic silence-duration x seasonal curve, leaving 4 steps (reconstruct exact silence spells from 36-month payment tape + pre-2024 last-pay dates, fit duration-by-segment x calendar-season hazard & lump-sum severity, propagate Dec-2026 silence-age mix across Jan-Dec 2027, validate on out-of-time 2026 cash); (S2) Shared-center GL cost is driven by workflow turnover and handler handoffs rather than open stock, leaving 4 steps (sort raw workflow events per account to detect `handler_id` transfers & separate routine statements from legal/broken-promise flows, aggregate to shared regional cost centers, fit joint stock+flow+handoff cost regression against noisy monthly GL invoices, project 2027 book workload schedules); (S3) Cached `ACTIVE` guarantee flags decay silently between periodic reviews under a continuous scheme-specific hazard that tightened in July 2025, leaving 4 steps (extract varying review intervals `Delta_t` across `facility_review_refresh_log_2024_2026.csv`, fit continuous two-regime interval-censored survival per scheme, validate on 2026 claim rejections by staleness bin, integrate Dec-2026 staleness into 2027 filing lags).
Worth: S1 worth 9.70 pp on `LUIK-MAAS` (46.0x family spread 0.211); S2 worth 6.07 pp on `LEUV-BRAB` (17.7x family spread 0.342); S3 worth 8.14 pp on `BRUG-KUST` (20.1x family spread 0.406).
Regimes: S1 opens `LUIK-MAAS` and `CHAR-SAMB` upward (Sell -> Retain) while over-correction pushes `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, and `NAMU-ARDE` upward into Retain; S2 opens `LEUV-BRAB` downward (Retain -> Sell) and `GENT-LEIE` upward (Sell -> Retain) while over-correction pushes `LUIK-MAAS` and `CHAR-SAMB` downward into Sell; S3 opens `BRUG-KUST` and `NAMU-ARDE` downward (Retain -> Sell) while over-correction pushes `GENT-LEIE` and `LUIK-MAAS` downward into Sell.
Sharp: S1 active-only Markov passes active-payer in-sample checks yet fails 2026 full-book backtest F1 (4.90 vs 0.38 pp) and owns Step 1 (`LUIK-MAAS 14.40%`, `CHAR-SAMB 14.46%`, `ANTW-NOORD 5.96%`); S2 stock-allocated budget closes 2026 GL totals to 0.00 EUR yet fails 2026 holdout center MAPE F2 (22.44% vs 6.27%) and owns Step 2 (`LEUV-BRAB 10.54%`, `GENT-LEIE 1.40%`); S3 nominal ACTIVE/raw-lapse matches freshly refreshed claims yet fails 2026 staleness-bin RMSE F3 (20.08-43.68 vs 3.53 pp) and owns Step 3 (`BRUG-KUST 3.77%`, `NAMU-ARDE 3.20%`).
Earns: Under Holistic Audit v6: Step 1, Step 2, or Step 3 lost alone earns 60/60/60; any two hard steps lost earns 35/35/35 (<= 45, bar 50); reflex, rigorous, cutoff, generous, and hedge all earn 10; fixing one stump alone on reflex earns 35 (+25); every coded `one_fact_shortcut` keeps 0% of its step and misses the call.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2027 external unsecured borrower cash recovery (% face) via silence-duration reactivation | hard | S1 | Per-book 2027 unsecured cash recovery (% face): `LUIK-MAAS 14.40%` (band 14.10 to 14.60), `CHAR-SAMB 14.46%` (14.16 to 14.64), `ANTW-NOORD 5.96%` (5.61 to 6.22) | 25.0 |
| Independent step 2: Projected 2027 direct servicing and legal handling cost (% face) via shared-center workflow turnover | hard | S2 | Per-book 2027 servicing and legal cost (% face): `LEUV-BRAB 10.54%` (band 10.35 to 10.72), `GENT-LEIE 1.40%` (1.27 to 1.56) | 25.0 |
| Independent step 3: Projected 2027 third-party credit-guarantee recovery (% face) via interval-censored staleness survival | hard | S3 | Per-book 2027 third-party guarantee recovery (% face): `BRUG-KUST 3.77%` (band 3.31 to 4.35), `NAMU-ARDE 3.20%` (2.85 to 3.86) | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Losing any two steps drops score to 35/100 (strictly under 50).
Combine: Evaluates `Net_2027 = Step1_Cash + Step3_Guarantee - Step2_Cost` against each portfolio's binding `External_Bid_Pct + 2.50 pp` hurdle to produce the 15-point Retain-vs-Sell recommendation (`RETAIN`: `LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`; `SELL`: `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`); combined net figures sit in Combine and the workbook and are not double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest single item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three steps reach the exact same 7-portfolio Retain-vs-Sell slate inside every band: (1) Non-parametric 8-bin silence-duration hazard (`V_S1_empirical_bins`), (2) Gamma-kernel silence-duration hazard (`V_S1_gamma_kernel`), (3) Huber-loss shared-center GL turnover regression (`V_S2_huber`), (4) Log-NLS shared-center GL turnover regression (`V_S2_log_nls`), (5) Joint review-plus-claims interval-censored survival (`V_S3_joint_rev_clm`), and (6) Joint robust cross-specification (`V_J1_bins_huber_joint`).
Wrong approaches: (1) Active-only absorbing Markov chain + stock-only GL OLS + raw scheme review-lapse discount (`rigorous` route) misclassifies 6 of 7 books (`LUIK-MAAS 3.18`, `CHAR-SAMB 2.57`, `GENT-LEIE 3.07` wrongly Sell; `LEUV-BRAB 9.13`, `BRUG-KUST 12.05`, `NAMU-ARDE 11.33` wrongly Retain), ruled out by 2026 native-unit checks (`F1 = 4.90 pp` vs `0.38 pp`, `F2 = 22.63%` vs `6.27%`, `F3 = 20.08 pp` vs `3.53 pp`, composite `7.45x`); (2) Trailing-12m book cash + Finance stock-allocated center cost + nominal ACTIVE guarantee payout (`direct` route) misclassifies 6 of 7 books (`LUIK-MAAS 7.57`, `CHAR-SAMB 6.79`, `GENT-LEIE 10.47` Sell; `LEUV-BRAB 17.50`, `BRUG-KUST 24.36`, `NAMU-ARDE 22.73` Retain), ruled out by 2026 native-unit checks (`F1 = 0.94 pp`, `F2 = 22.44%`, `F3 = 43.68 pp`, composite `6.14x`).

## Stump factorial

Reflex route: Cleans all Layer 1 logs, maps legacy `BSK-R1..R7` codes, drops duplicates and `DRAFT_2026` rows, then fits an active-only absorbing Markov chain (S1), stock-only GL regression (S2), and raw scheme review-lapse discount (S3); misclassifies 6 of 7 portfolios and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Non-monotonic silence-duration x seasonal reactivation rollout | stump | Trailing-12m cash or absorbing active-only Markov | N33, L60, L48 | LUIK-MAAS drops 13.78 -> 4.08 (Sell), CHAR-SAMB drops 13.31 -> 3.40 (Sell); 60/100 v6 | LUIK/CHAR fixed, LEUV/GENT/BRUG/NAMU still wrong; 35/100 v6 | no |
| S2 Shared-center workflow turnover & handler-handoff cost regression | stump | Finance stock-allocated budget or stock-only GL OLS | L22, N03, L49 | LEUV-BRAB jumps 6.43 -> 12.50 (Retain), GENT-LEIE drops 12.50 -> 7.64 (Sell); 60/100 v6 | LEUV/GENT fixed, LUIK/CHAR/BRUG/NAMU still wrong; 35/100 v6 | no |
| S3 Continuous two-regime interval-censored stale guarantee survival | stump | Nominal ACTIVE * payout or flat raw review lapse | N11, N13, L46 | BRUG-KUST jumps 10.22 -> 18.36 (Retain), NAMU-ARDE jumps 9.17 -> 17.61 (Retain); 60/100 v6 | BRUG/NAMU fixed, LUIK/CHAR/LEUV/GENT still wrong; 35/100 v6 | no |
| R1 Raw archive deduplication & legacy code mapping | reflex | Uncleaned join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent hard steps on distinct axes opening six of seven portfolios with 6 distinct wrong calls across the lattice and 3 across single drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ANTW-NOORD | -3.66 below 12.30 (Sell) | 0.353 | 6.39 (right class, wrong S1) | 12.02 (right class, near line) | forced |
| BRUG-KUST | -1.08 below 11.30 (Sell) | 0.406 | 12.05 (wrong: Retain) | 24.36 (wrong: Retain) | S3 |
| CHAR-SAMB | +2.41 above 10.90 (Retain) | 0.216 | 2.57 (wrong: Sell) | 6.79 (wrong: Sell) | forced |
| GENT-LEIE | +1.90 above 10.60 (Retain) | 0.149 | 3.07 (wrong: Sell) | 10.47 (wrong: Sell) | forced |
| LEUV-BRAB | -2.17 below 8.60 (Sell) | 0.342 | 9.13 (wrong: Retain) | 17.50 (wrong: Retain) | S2 |
| LUIK-MAAS | +2.48 above 11.30 (Retain) | 0.211 | 3.18 (wrong: Sell) | 7.57 (wrong: Sell) | S1 |
| NAMU-ARDE | -1.23 below 10.40 (Sell) | 0.487 | 11.33 (wrong: Retain) | 22.73 (wrong: Retain) | forced |

Direct route: Trailing-12m cash recovery + Finance stock-allocated center expense + nominal ACTIVE guarantee payout misclassifies 6 of 7 books (`LUIK-MAAS 7.57`, `CHAR-SAMB 6.79`, `GENT-LEIE 10.47` Sell; `LEUV-BRAB 17.50`, `BRUG-KUST 24.36`, `NAMU-ARDE 22.73` Retain).

## Data provenance

Source: Generated deterministically in-house from `ag_task12/generator/core.py` and `pack.py` (Seed 1273), simulating Brabant-Schelde Kredietbank NV Belgian distressed installment-credit operations.
Behaves like the real thing: Produces realistic account-month binary payment sequences with log-normal payment sizes (`CV ~ 0.48`, account-month `R^2 ~ 0.12`), shared regional cost-center GL invoices with `CV ~ 8.8%` multiplicative noise across 85k+ raw workflow events, and binary interval-censored review/claim outcomes with `CV ~ 0.14` payout dispersion.
Genuine patterns: (1) Belgian judicial wage-attachment peak around 12-13 months of silence amplified by May-June `vakantiegeld` and Nov-Dec 13th-month sweeps; (2) front-loaded legal-notice, broken-promise, and bailiff-panel transfer cost bursts inside shared regional centers; (3) post-July-2025 audit tightening across Flemish and Walloon SME guarantee schemes (`VLAIO-KMO`, `SOWALFIN-REG`) versus stable federal `FED-GARANTIE`.
Problems by process: Legacy pre-2024 book codes (`BSK-R1..R7`) in Q1-2024 extracts, duplicate batch feeds across month-end replays, and 3 superseded `DRAFT_2026` rows in the bid schedule; all dates clean ISO `YYYY-MM-DD`.
License: Synthetic (in-house CC0).
Used as is: Synthetic raw operational banking simulation; no external files altered.
Breadth: 13 usable files + 3 unlabelled banking distractors = 16 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large operational CSVs (`account_monthly_payment_tape_2024_2026.csv` > 120,000 rows and `workflow_event_log_2024_2026.csv` > 85,000 rows).

## Template check

Chain signature: assembly-reconciliation -> modeling -> missingness-measurement -> validation -> synthesis
Question form: whether ("Should Brabant-Schelde Kredietbank retain each regional distressed installment-credit portfolio...")
Nearest build: `ag_task12 v2` (this slot, retired after runs scored 0.68 mean) and `task24 v1` (0.04 max driver similarity); differs in geography (Belgium), deliverable (`xlsx` alone), weight (`validation`), answer shape (`allocation-sensitivity`), and all three open mechanisms (`stopped_units_return`, `turnover_not_stock_driver`, `served_state_outlives_source_failure`).

## Frontier check

Precedents: S1 cites N33 (stopped units taken as gone), L60 (stream extrapolated without cohort state), L48 (reconciliation check blind to silent stock); S2 cites L22 (incumbent allocation rule assumed), N03 (turnover workload assumed stationary), L49 (unfinished workflow-event chain); S3 cites N11 (cached pass/active status taken as live), N13 (latest raw average carried to stale stock), L46 (review timing assumed uniform).
Shallow path checks: S1 absorbing active-only Markov passes active-payer in-sample fit yet misses 2026 full-book backtest F1 (4.90 vs 0.38 pp); S2 stock-allocated budget closes 2026 GL totals to 0.00 EUR yet misses 2026 holdout center MAPE F2 (22.44% vs 6.27%); S3 nominal ACTIVE/raw-lapse matches fresh claims yet misses 2026 staleness-bin RMSE F3 (20.08-43.68 vs 3.53 pp).
Assumption made false: (1) accounts labeled `WRITTEN_OFF_INACTIVE` remain permanently at zero cash recovery; (2) regional center servicing cost scales proportionally with open account stock; (3) cached `ACTIVE` guarantee certificates remain valid until their next periodic review regardless of elapsed staleness or post-July-2025 regional scheme tightening.
Forcing: All 21 blind variants hold the exact 7-book Retain-vs-Sell call with >= 1.08 pp boundary margin (2.7x-12.8x family spread); composite 2026 falsification F1-F3 rejects every rival by 3.65x to 15.80x.
Noun swap: Swapping Belgian installment-credit books, judicial wage-attachment reactivation spells, bailiff-panel transfers, and cached SME guarantee certificates to software subscriptions or retail stores breaks the non-monotonic 12-month judicial sweep timing, legal-notice workflow costs, and statutory guarantee enforcement mechanics.
Closed strategies: None of the 45 closed cards (2026-11-21) decides any step or the call. All three deciding lessons (`stopped_units_return`, `turnover_not_stock_driver`, `served_state_outlives_source_failure`) are 100% open on `skeleton.py open` (0 accepted tasks). Nearest cards: `stopped_units_return` differs from `completion_of_young_cohorts` because every cohort is followed across 36 months and the estimand is reactivation of `WRITTEN_OFF_INACTIVE` accounts; `turnover_not_stock_driver` differs from `marginal_not_average` because cost is linear in transition flow rather than curved in volume; `served_state_outlives_source_failure` differs from `source_bias_calibrated_on_checked_cases` because zero paired double-checked items exist and lapse is continuous interval-censored survival over elapsed staleness `Delta_t`.
Decisive steps: Step 1 owns 2027 unsecured cash recovery (% face; asked as "projected 2027 unsecured cash collections", evidence in `account_monthly_payment_tape_2024_2026.csv`, dropping alone flips `LUIK-MAAS` 13.78->4.08 and `CHAR-SAMB` 13.31->3.40); Step 2 owns 2027 direct servicing cost (% face; asked as "direct servicing costs", evidence in `workflow_event_log_2024_2026.csv` + `gl_collections_expense_2024_2026.csv`, dropping alone flips `LEUV-BRAB` 6.43->12.50 and `GENT-LEIE` 12.50->7.64); Step 3 owns 2027 credit-guarantee recovery (% face; asked as "credit-guarantee recoveries", evidence in `facility_review_refresh_log_2024_2026.csv` + `guarantee_claims_settled_2024_2026.csv`, dropping alone flips `BRUG-KUST` 10.22->18.36 and `NAMU-ARDE` 9.17->17.61). Any pair dropped leaves score at 35/100 (strictly under 50).
Run routes: All four frontier run routes implemented in `core.py` fail the call and earn 10/100 v6: `generous` flips 4 books into Retain (1,1,1,1,0,1,1); `calibrated` has none (zero 2027 outcomes observed); `hedge` and `hedge:45_55` flip BRUG/NAMU into Retain and LUIK/CHAR/GENT into Sell; `cutoff` flips LEUV into Retain and LUIK/CHAR/GENT into Sell.
Validation handles: None; zero shipped files observe 2027 borrower payments, 2027 center GL costs, or 2027 guarantee claim settlements; F1-F3 test solely on 2026 out-of-time and staleness-stratified history (`observes_target: False`).
Forward window: Every open book moves past its 2026 trailing mean in 2027: `LUIK-MAAS` cash rises from 7.57% trailing to 14.40% (net 13.78% vs 11.30% line), `LEUV-BRAB` cost rises from 3.88% stock-allocated to 10.54% (net 6.43% vs 8.60% line), and `BRUG-KUST` guarantee drops from 17.19% nominal to 3.77% (net 10.22% vs 11.30% line).

## Semantic fork table

| Fork | Alternative reading | Pin or resolution |
|---|---|---|
| SF1 | Denominator of all % face rates: 31 Dec 2026 active face balance vs original disbursed principal | Pinned in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.1: 31 Dec 2026 active face balance |
| SF2 | Include vs drop `DRAFT_2026` bid rows in `portfolio_bids_and_schedules_2027.xlsx` | Pinned in Sec 1.1: retain `schedule_status = BINDING_2027` only (7 active regional books) |
| SF3 | Retain threshold inclusive (`>= bid + 2.50 pp`) vs strict (`>`) | Pinned in Sec 1.2: inclusive lower bound (`>=`); minimum boundary margin is 1.08 pp |
| SF4 | Step 1 duration hazard form: parametric log-normal vs 8-bin empirical vs gamma kernel vs cubic logit | Convergent: all 6 S1 variants sit within 0.25 pp and preserve 7/7 Retain/Sell calls |
| SF5 | Step 1 seasonality: 12-month empirical vs 3-tier Belgian sweep (`May-Jun`, `Nov-Dec`, `Other`) | Convergent: moves LUIK/CHAR by < 0.08 pp, same 7/7 calls |
| SF6 | Step 1 severity trimming: mean vs 2-98% trimmed reactivation lump-sum | Convergent: moves LUIK/CHAR by < 0.14 pp, same 7/7 calls |
| SF7 | Step 2 GL regression loss: relative-NLS vs OLS-NNLS vs Huber vs soft-L1 vs log-NLS vs recent-24m | Convergent: all 6 S2 variants sit within 0.19 pp and preserve 7/7 calls |
| SF8 | Step 2 `RUNOFF-KEM` legacy book in `CC-ANTWERP`: include in center GL calibration vs exclude from 7-book decision | Pinned in `BSK_Collections_Operations_Charter_2026.pdf`: `RUNOFF-KEM` shares `CC-ANTWERP` operating expense during 2024-2026 and is excluded from the 7 active 2027 bid books |
| SF9 | Step 3 survival calibration data: reviews-only vs joint reviews+claims vs claims-only vs post-Jul-2025-only | Convergent: all 6 S3 variants sit within 0.55 pp and preserve 7/7 calls |
| SF10 | Step 3 post-break shape: exponential vs Weibull hazard & individual vs mean 2027 filing lag | Convergent: moves BRUG/NAMU by < 0.35 pp, same 7/7 calls |
| SF11 | Duplicate extract rows in payment tape & workflow log: deduplicate on primary key (`tape_id` / `event_id`) | Standard primary-key deduplication; leaving duplicates does not flip any call |
| SF12 | Non-collections banking distractors (`retail_branch_atm_uptime_2026.csv`, `mortgage_escrow_tax_disbursements_2026.xlsx`, `BSK_Branch_Cash_Vault_Audit_2026.pdf`) | Excluded by scope (`BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.1) |
| SF13 | What counts as a panel transfer in `workflow_event_log_2024_2026.csv` (all handler changes vs moves to `BPN-*`) | C1 converged + pinned in `BSK_Collections_Operations_Charter_2026.pdf` Sec 2.2: every center operates 20 accredited regional panels (`PNL-*`), so all handler changes are panel transfers (`5,826 == 5,826`, zero `HND->HND` ambiguity) |
| SF14 | Step 3 regime-aware 2026-dated guarantee estimators (`claims_logit_2026`, `reviews_logit_2026`, `reviews_exp_2026`, `claims_exp_2026`) vs calendar-split piecewise survival | Convergent on call with zero method spoon-feeding: updated `BRUG-KUST` (9.20% bid / 11.70% hurdle) and `NAMU-ARDE` (8.55% bid / 11.05% hurdle) keep all 4 2026-dated routes strictly Sell even at worst-case S1/S2 corners (`0/945` Cartesian flips) while preserving every lattice and shortcut failure |

## Closure table

| Axis | Status | Closure |
|---|---|---|
| 1. Population | Closed | 4,270 active delinquent accounts across 7 `BINDING_2027` regional books as of 2026-12-31 (`BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.1) |
| 2. Outcome definition | Closed | `Net_2027 = Unsecured_Cash_2027 + Guarantee_Recovery_2027 - Servicing_Cost_2027` in `% of Dec-2026 face` (Sec 1.2) |
| 3. Forecast horizon | Closed | Jan-Dec 2027 (12 calendar months, undiscounted 12-month cash flow per Sec 1.2) |
| 4. Hurdle & tie-break | Closed | Retain iff `Net_2027 >= External_Bid_Pct + 2.50 pp` (Sec 1.2); min clearance 1.48 pp |
| 5. Currency & scale | Closed | EUR and percentage points of 31 Dec 2026 face balance (`% face`) |
| 6. Date convention | Closed | Uniform ISO `YYYY-MM-DD` across every file (zero mixed date formats) |
| 7. Legacy IDs | Closed | Q1-2024 `BSK-R1..R7` mapped via `book_code_crosswalk.csv` |
| 8. Duplicate rows | Closed | Deduplicated on exact primary key (`tape_id` / `event_id`) |
| 9. Superseded versions | Closed | Filter `schedule_status = BINDING_2027` (3 `DRAFT_2026` rows dropped) |
| 10. Distractors | Closed | 3 non-collections banking files excluded by Sec 1.1 scope |
| 11. Step 1 left-censoring | Closed | Pre-tape silence age initialized from `last_payment_date_prior_transfer` in `borrower_credit_master_2026.csv` |
| 12. Step 1 estimator family | Closed | 6 blind specifications convergent within 0.25 pp, all 7/7 calls identical |
| 13. Step 1 rollout determinism | Closed | Exact Markov expectation rollout (zero Monte Carlo seed variance) |
| 14. Step 2 center mapping | Closed | 4 shared regional centers mapped to 8 books (7 active + `RUNOFF-KEM`) in `collections_budget_allocation_2026.xlsx` and `BSK_Collections_Operations_Charter_2026.pdf` |
| 15. Step 2 handoff detection | Closed | Chronological `handler_id` transition across uniform `PNL-*` regional panel desks in `workflow_event_log_2024_2026.csv` (C1 converged with charter Sec 2.2) |
| 16. Step 2 estimator family | Closed | 9 blind non-negative regression specs convergent within 0.19 pp, all 7/7 calls identical |
| 17. Step 3 interval definition | Closed | `Delta_t = (review_date - prev_refresh_date) / 30.4375` months; continuous survival |
| 18. Step 3 break detection | Closed | Profile log-likelihood over months 17-21 selects July 2025 break blindly; all 15 S3 routes (incl. 4 2026-dated logit/exp routes) preserve 7/7 calls |
| 19. Step 3 2027 filing lag | Closed | Account-level expected 2027 claim filing date in `loan_guarantee_register_2026.csv` (mean-lag variant agrees within 0.22 pp) |
| 20. Step 3 severity | Closed | Historical settled payout ratio `settled_payout_eur / claimed_amount_eur` on `PAID` claims (trimmed variant agrees) |
| 21. Deliverable scope | Closed | Single linked workbook `bsk_recovery_valuation_2027.xlsx` with live Excel formulas |
| 22. Independence & rubric | Closed | 3 strictly disjoint steps (`25/25/25`), figure-free Rec (`15`), IF (`10`), zero cross-step Combine grading |

## Literal reader

A literal reader who cleans all 13 operational files, drops the 3 `DRAFT_2026` rows and 3 banking distractors, and reads `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` word for word finds every accounting term (`Unsecured Cash Recovery`, `Direct Servicing & Legal Cost`, `Third-Party Guarantee Recovery`, `Net Economic Recovery`, and `Bid + 2.50 pp`) pinned with zero ambiguity and zero method hints. Taking the official trailing-12m cash table, Finance's stock-allocated center budget, and cached `ACTIVE` guarantee caps produces 6/7 wrong Retain-vs-Sell calls (`direct` F1-F3 error 6.14x); upgrading to an active-only absorbing Markov chain, stock-only GL regression, and raw review-lapse discount still produces 6/7 wrong calls (`rigorous` F1-F3 error 7.45x); only reconstructing silence-duration reactivation, shared-center workflow-turnover costs, and interval-censored certificate staleness closes all three 2026 checks and lands the uniquely forced Retain-vs-Sell slate across all 945 Cartesian combinations.

## Prompt contract

One plain paragraph, 429 characters (61 words), question-first (`whether`), zero rounding rules, zero attached filenames, zero method or comparison hints. Names Brabant-Schelde Kredietbank, the 2027 retain-versus-sell decision across regional distressed installment-credit portfolios, the single linked Excel workbook for credit operations, and the three independent step outputs (`projected 2027 unsecured cash collections`, `direct servicing costs`, and `credit-guarantee recoveries`) alongside net recovery against the buyer's offer.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Retention spread buffer | 2.50 pp above binding external bid | Filed in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.2 |
| Forecast horizon | 12 calendar months (Jan-Dec 2027, undiscounted) | Filed in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.2 |
| Evaluation denominator | 31 Dec 2026 active face balance per book | Filed in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.1 |
| Active bid schedule scope | `schedule_status = BINDING_2027` (7 regional books) | Filed in `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sec 1.1 & `portfolio_bids_and_schedules_2027.xlsx` |
| Panel transfer definition | Reassignment across the 20 accredited regional panels (`PNL-*`) per center | Filed in `BSK_Collections_Operations_Charter_2026.pdf` Sec 2.2 (C1 converged on `workflow_event_log_2024_2026.csv`) |
| Step 1 reactivation hazard & seasonality | Fitted blindly on 2024-2026 payment tape | Estimated blindly (7-variant family spread <= 0.25 pp) |
| Step 2 shared-center unit cost rates | Fitted blindly on 144 center-month GL rows | Estimated blindly (9-variant family spread <= 0.19 pp) |
| Step 3 two-regime interval-censored lapse hazards & severity | Fitted blindly on 6,800 review checks & 2,400 claims | Estimated blindly (15-variant family spread <= 1.25 pp, 0/945 Cartesian flips) |

Variant battery: 32 variants across all three modelled subsystems (7 S1 duration/season/severity estimators, 9 S2 GL loss/window estimators, 15 S3 review/claim/Weibull/lag/2026-dated estimators, plus 4 joint cross-combinations; 945 Cartesian combinations) run blindly; every variant files one answer (`RETAIN`: `LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`; `SELL`: `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`) with >= 1.48 pp golden boundary clearance.

## Tried and rejected

- `ag_task12 v2` (Savo-Karjala Osuusluotto Finnish distressed-credit recovery: parcel-deed waterfall NLS, employer-batch super-priority `ETUOIK` NLS, and two-stage district-court stock-flow conservation; archived under `runs/arch2_*`): both platform runs nailed 7/7 exact workout channels (Holistic Audit v6 mean `0.68`, Run 1 `0.50`, Run 2 `0.86`, triage counterfactual `0.875`). Root causes eliminated in v3: v2 disclosed exact structural waterfall equations verbatim in the governing PDF, placed `stage_a_pending`/`stage_b_pending` beside statutory fee columns in the census sheet, used ultra-high SNR (`SE ~ 0.0025`) around exact 2-decimal constants, and mixed `DD-MM-YYYY`/`YYYY-MM-DD` date strings in an edge-window file. All three v2 mechanisms are logged as reflexes `R107-R109` in `precedents.json`.
- `ag_task12 v3` (initial upload returned by client Holistic Audit v6 for determinism only; archived under `runs/arch3_*`, substantive run scores 0.34 / 0.59, mean 0.465, 3/3 hard independent steps passed): closed two unpinned forks without spoon-feeding any method: (1) SF13: replaced the mixed `HND`/`BPN` handler prefix split with uniform accredited regional panel desks `PNL-*` plus one pure-WHAT sentence in `BSK_Collections_Operations_Charter_2026.pdf` Sec 2.2 so every handler move is literally a panel transfer (`5,826 == 5,826`); (2) SF14: widened `BRUG-KUST` (8.80% -> 9.20% bid / 11.70% hurdle) and `NAMU-ARDE` (7.90% -> 8.55% bid / 11.05% hurdle) boundary clearance rather than disclosing the 2025 break or calendar-time exposure method, so all 4 regime-aware 2026-dated guarantee routes (`claims_logit_2026`, `reviews_logit_2026`, `reviews_exp_2026`, `claims_exp_2026`) hold 7/7 Sell calls even at worst-case S1/S2 corners (`0/945` Cartesian flips) while every shortcut and lattice route stays flipped, and documented those routes in `Alternative Answers / Paths`.
- `ag_task12 v3 reship` (single-response platform rollout, 2026-12-09; `runs/run1.md`, `runs/triage.md`, `runs/holistic_check_v6.md`): **NOT STUMPED / `REDESIGN`** (`correctness: passed`, `determinism: pinned`, Holistic Audit v6 `failed`, score `2`, Run 1 `0.60 >= 0.50`). Once SF13 pinned uniform `PNL-*` handler transfers, Run 1 solved Step 2 (shared-center servicing cost) 7/7 inside band on the first pass via 144-row no-intercept OLS (`25/25`, reflex candidate), AND reverse-engineered Step 1's core `stopped_units_return` reactivation stump with a 120-state duration-dependent Markov chain (`25/25` on fair bands, `0/7` call flips; only missing Belgian `2.97x` sweep seasonality by `+0.02` to `+0.36 pp` on 4/7 books). Only Step 3 (mid-2025 regional guarantee hazard jump) cleanly stumped Run 1 (`0/25`, flipping `BRUG-KUST` and `NAMU-ARDE` to false Retain, `0/15` Rec). Under v6, Step 2 is spent as a reflex and Step 1's silence-duration reactivation needs replacement or structural hardening in v4 so at least 2 of 3 independent hard steps hold on clean pinned inputs.

## Build brief

World: Brabant-Schelde Kredietbank NV (`BSK`, Belgium, EUR), 7 active regional distressed installment-credit portfolios (`LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`, `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`) plus 1 legacy runoff book (`RUNOFF-KEM`) in shared cost center `CC-ANTWERP`, as of `2026-12-31`, Seed `1273`.
Frozen: `core.py` mathematical laws (`S1_TRUE`, `S2_TRUE`, `S3_TRUE`, `BOOK_META`, `HURDLE_BUFFER_PP = 2.50`), golden 7-book Retain/Sell call (`RETAIN`: `LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`; `SELL`: `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, `NAMU-ARDE`), and v6 rubric shares (`25/25/25 + 15 + 10`).
Files: 13 usable operational files (`BSK_Credit_Recovery_Valuation_Policy_2027.pdf`, `BSK_Collections_Operations_Charter_2026.pdf`, `portfolio_bids_and_schedules_2027.xlsx`, `collections_budget_allocation_2026.xlsx`, `book_code_crosswalk.csv`, `borrower_credit_master_2026.csv`, `account_monthly_payment_tape_2024_2026.csv`, `monthly_book_cash_collections_2023_2026.csv`, `gl_collections_expense_2024_2026.csv`, `workflow_event_log_2024_2026.csv`, `loan_guarantee_register_2026.csv`, `facility_review_refresh_log_2024_2026.csv`, `guarantee_claims_settled_2024_2026.csv`) + 3 unlabelled banking distractors (`retail_branch_atm_uptime_2026.csv`, `mortgage_escrow_tax_disbursements_2026.xlsx`, `BSK_Branch_Cash_Vault_Audit_2026.pdf`) = 16 files in `target.zip` across 3 categories (document, spreadsheet, structured).
Never filed: No structural hazard/regression/survival equations in any PDF; no data dictionary, readme, or extract note describing pack schemas (H9); no pre-computed `months_dormant`, `reactivated_flag`, `handoff_count`, `cert_staleness_months`, or `post_2025_regime` columns; no hint of `vakantiegeld` seasonality, stock-vs-turnover cost, or July-2025 guarantee tightening.
Goldens: Single linked workbook `ag_task12/golden/bsk_recovery_valuation_2027.xlsx` (bundled into `ag_task12/golden.zip`) with live Excel formulas (`Executive_Summary`, `Portfolio_Valuation_2027`, `S1_Cash_Reactivation`, `S2_Servicing_Turnover`, `S3_Guarantee_Staleness`, `Falsification_2026`, `Sensitivity_Variants`) scrubbed via `postprocess.py`, plus `ag_task12/submission.md` in the clean 2026-12-07 house style.
Free: Narrative wording of `BSK_Collections_Operations_Charter_2026.pdf`, distractor row details, workbook visual palette/layout, and exact Excel cell coordinates (verified via LibreOffice Calc recalculation in `checks.py`).

