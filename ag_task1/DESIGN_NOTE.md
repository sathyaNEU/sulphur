# ag_task1 (v2): Nordhavn Systematic Capital A/S 2027 Quantitative Equity Sleeve Live-Deployment Review

## Draw

Subdomain: Quantitative Finance (strategy backtesting evaluation, `strategy-backtesting-evaluation`)
Analysis type: Forecasting & Predictive Modeling
Answer shape: Defined metric with its properties (`defined-metric`)
Weight: Attribution: decomposing each quantitative equity sleeve's projected 2027 net annualized active return at EUR 250 million production scale into three independent unobservable components across disjoint operational archives (selection-adjusted gross active return, causal execution and market-impact drag, and post-footprint short-leg stock-loan and mandatory recall buy-in drag).
Data-native sentence: Raw champion backtest returns, observational slippage regressions, and pilot-scale stock-loan carry schedules misclassify three of six Nordhavn Systematic Capital equity sleeves against the 4.50 percent EUR 250 million launch hurdle because champion models suffer Winner's Curse across varying numbers of correlated search trials (`NORD-MOM` 200 low-correlation trials vs `OREN-VAL` 120 highly correlated trials), smart-router participation throttling during toxic liquidity days attenuates observational slippage curves until instrumented with external LP capital flows and integrated concavely over skewed production clips (`SKAG-REV` vs `KATT-VOL`), and deploying EUR 250 million short books pushes crowded mid-cap shorts across the prime-broker specialness cliff where mandatory recalls censor ongoing borrow invoices (`BALT-CAR` vs `JYLL-QUAL`).
People: Tine Bech, Gert Schultz, Jonna Nilsson, Sofie Lauritsen, Helge Nørgaard, Laust Ravn

## Stump screen

Three candidate estimation traps screened on paper through all 22 tests of `stump-screen.md` (all three deciding lessons are zero-build open lessons on `skeleton.py open`, zero overlap with `precedents.json` reflexes R01-R125, zero policy disclosure, clean-data test, two records each, waved-through assumption with precedent, plausible shallower story passing within-file checks, spans all six sleeves, worth >= 4.4x family spread, rivals refuted by native-unit out-of-time checks F1-F3, golden fits blindly, no easier route, distinct open sleeves and single-drop calls, said out loud leaves 4 dependent steps, rigorous standard route wrong, zero 2027 target observed, coded one-fact shortcuts fail the call, two-sided over-corrections flip the call, all run routes land wrong, forward window moves past history mean, zero construction tells, 12/12 `ae23e84` scalar setting-grid PASS).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Correlated multi-trial Winner's Curse selection shrinkage (`scored_on_selection_data`) | L13, L14, L39: a selected champion's 2017-2026 backtest return (or raw-M independent-trial DSR haircut ignoring cross-trial correlation) carries forward to 2027 live gross alpha | 55,920-row `research_backtest_trials_2017_2026.csv` (466 candidate configurations x 120 months across 6 sleeves) joined to `sleeve_champion_registry_2026.csv` (F1 5-block OOS selected-champion excess MAE 1.768 pp vs 2.627-2.714 pp raw/robust champion and 3.326-3.989 pp raw-M independent DSR) | none | kept |
| S2 Endogenous smart-router throttling and concave square-root impact scaling to EUR 250M (`marginal_not_average`) | L17, L64, L82: observational OLS/NLS slippage regressions (yielding a plausible positive slope attenuated by smart-router throttling) or linear-in-POV IV extrapolate accurately to EUR 250M clips | 33,600-row `execution_parent_orders_2024_2026.csv` linked by date to `fund_capital_flows_2024_2026.csv` and scaled via `sleeve_deployment_plan_2027.xlsx` (F2 2026 exogenous LP-flow-bin IS MAE 0.627 bps vs 3.447 bps OLS/NLS, 4.327 bps pilot carry, 0.982-1.001 bps linear-IV) | none | kept |
| S3 Post-footprint lendable-supply specialness crossing and recall buy-in survivorship censoring (`response_at_crossing_point`) | L21, L03, L118: 2026 pilot borrow carry, invoice-only nonlinear curves ignoring forced recall buy-ins, or linear utilization fits price a EUR 250M short book crossing the ~78% specialness cliff | 21,600-row `prime_broker_borrow_invoices_2024_2026.csv` linked to `prime_broker_recall_notices_2024_2026.csv`, `stock_loan_availability_2026.csv`, and `target_short_baskets_2027.csv` (F3 2026 high-utilization total borrow+recall bin MAE 0.320 pp vs 4.146 pp pilot carry, 3.406 pp invoice-only, 3.351 pp flat-recall, 2.999 pp linear) | none | kept |
| S4 Quarter-end FX hedging rollover timing on EUR/DKK sleeve cash collateral | L46: small short-rate forward points spread shifts annual cash collateral yield by 6 bps | `sleeve_deployment_plan_2027.xlsx` | 9, 13 (immaterial < 0.08 pp, zero open sleeves) | dropped |

## Deep reasoning

Task type: strategy-backtesting-evaluation (Forecasting & Predictive Modeling)
Domain test: Every graded calculation is institutional quantitative equity asset management in EUR millions and annualized percentage points of sleeve capital: covariance-aware post-selection alpha shrinkage across correlated backtest strategy search grids, external investor-flow-instrumented square-root market-impact scaling from pilot AUM to EUR 250 million production execution clips, and prime-broker short-leg lendable-supply utilization crossing and forced recall buy-in hazard.
Swap: Replacing systematic equity sleeves, multi-trial monthly return covariance matrices, smart-router participation throttling against fund subscriptions and redemptions, and prime-broker stock-loan utilization cliffs with hospital wards, factories, or delivery trucks destroys every financial microstructure mechanism.
Where the weight sits: Attributing each sleeve's forward 2027 net active return across three strictly disjoint operational archives (`research_backtest_trials_2017_2026.csv`, `execution_parent_orders_2024_2026.csv` + `fund_capital_flows_2024_2026.csv`, and `prime_broker_borrow_invoices_2024_2026.csv` + `prime_broker_recall_notices_2024_2026.csv`) and validating all three against held-out native-unit diagnostics F1-F3 with zero model equations stated in policy.
Layer 1: Legacy pre-2024 sleeve identifiers (`NSC-S1..NSC-S6`) mapped through `sleeve_code_crosswalk.csv`, mixed ISO (`YYYY-MM-DD`) and European slash (`DD/MM/YYYY`) dates in operational logs, exact duplicate batch-export rows (~220 in parent orders and ~140 in borrow invoices), 2 superseded `DRAFT_2026` sleeve proposals beside the 6 `PROPOSED_2027` rows in `sleeve_deployment_plan_2027.xlsx`, and 3 unlabelled fund-operations distractors (`office_facilities_sustainability_2026.pdf`, `copenhagen_vendor_market_data_invoices_2026.csv`, `research_compute_cluster_usage_2026.xlsx`); no hygiene step flips the launch set.
Not one thing: Three strictly independent hard steps sit on distinct axes (`who`, `what`, `against`) in disjoint archives, opening three distinct sleeves on single-step drops (`NORD-MOM` by S1, `SKAG-REV` by S2, `BALT-CAR` by S3); fixing any one stump alone on the reflex route lifts score from 10 to only 35/100 and still approves two Hold sleeves.
One-fact test: The single most useful hint ("champion backtests inflate returns across uncorrelated search grids while correlated grids retain genuine alpha") rescues only Step 1 (1 of 6 results, +25 pts) while leaving Steps 2 and 3 and the launch set wrong; moreover, the coded one-fact shortcut on every step (`ofs_S1` raw-M independent-trial DSR crushing `OREN-VAL`, `ofs_S2` causal linear-in-POV IV crushing `KATT-VOL`, `ofs_S3` post-footprint invoice spline with flat historical recall approving `BALT-CAR`) fails the call and keeps at most 50% (S1) or 0% (S2, S3) of its own step.
Not semantics: Every accounting convention in `NSC_Sleeve_Deployment_Policy_2027.pdf` is a literal portfolio-accounting identity (`Net_Active_Return_Pct = Gross_Alpha_Pct - Execution_Cost_Pct - Short_Financing_Cost_Pct`, arithmetic annualized 12x monthly active return, two-way annual traded notional turnover, 100% long / 100% short dollar-neutral EUR 250M sleeve capital, inclusive `>= 4.50%` launch hurdle); zero hidden clauses or ambiguous definitions exist.
Not rule application: The deployment policy states only the EUR 250M production capital basis, the three-component net return identity, the inclusive 4.50% approval hurdle, the `PROPOSED_2027` population filter, and that short-leg financing cost includes both ongoing borrow fees and forced recall buy-in charges; it names zero Empirical Bayes shrinkage formula, zero IV or control-function estimator, zero square-root exponent, and zero utilization cliff or recall hazard equation.
Estimand: For each of Nordhavn Systematic Capital's six `PROPOSED_2027` quantitative equity sleeves (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`, `NORD-MOM`, `SKAG-REV`, `BALT-CAR`) evaluated independently at EUR 250 million 2027 production scale as of 31 December 2026: expected 2027 annualized gross active return (%), expected 2027 annualized execution and market-impact cost (%), expected 2027 annualized short-leg stock-loan and recall buy-in cost (%), combined net expected 2027 active return (%), and the Approve (`>= 4.50%`) versus Hold in Research (`< 4.50%`) launch call.
No decoy: No shipped file endorses a wrong sleeve or states a flawed formula; `sleeve_champion_registry_2026.csv` and `historical_sleeve_cost_summary_2024_2026.xlsx` report arithmetically exact historical 2017-2026 backtest champions and 2024-2026 pilot-scale execution and borrow averages rather than EUR 250M forward live expectations.
No replay: Every 2027 estimate is a forward production projection combining out-of-sample post-selection alpha shrinkage, EUR 250M clip-size scale-up (`2.78x` to `10.0x` pilot AUM), and post-deployment EUR 250M short-basket lendable-supply utilization.
Pinned: Across 16 S1 variants x 15 S2 variants x 14 S3 variants = 3,360 blind Cartesian cross-specification combinations, 100% (`3,360 / 3,360`, 0 flips) approve `OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL` and hold `NORD-MOM`, `SKAG-REV`, and `BALT-CAR`, with a minimum golden margin to 4.50% of 1.890 pp (`2.61x` minimum per-sleeve margin-to-spread ratio, worst-case Cartesian margin `1.002 pp`), while rivals fail composite F1-F3 by 4.65x to 7.11x.
Run forecast: Frontier runs are expected to lose Step 1 via method shortcut (trusting the champion's 2017-2026 or Winsorized return on `NORD-MOM`, or applying raw-M independent-trial DSR that crushes correlated `OREN-VAL`), Step 2 via method shortcut / unfinished chain (fitting observational OLS/NLS/GBDT on parent orders whose positive attenuated slope looks completely textbook-plausible and passes random CV while underpricing `SKAG-REV`, or applying linear-in-POV IV that kills `KATT-VOL`), and Step 3 via method shortcut / dismissed own evidence (carrying pilot borrow cost, fitting nonlinear curves on borrow invoices alone without forced recall buy-ins, or fitting linear utilization curves that underprice `BALT-CAR`).
Strategy label: WORKS IN FORM (three-subsystem quantitative equity live-deployment review forced by native-unit out-of-time falsification diagnostics F1-F3)
Depth level: 5 on the client depth scale: three strictly independent all-hard steps on distinct axes (`who`, `what`, `against`) with three distinct wrong single-drop launch sets, two-sided traps on every step, and 12/12 `ae23e84` multi-unit scalar setting-grid checks passing.
Lesson: A model learns to adjust selected strategy backtests using covariance-aware post-selection shrinkage rather than trusting champions or raw-trial-count haircuts, separate causal concave square-root market impact from endogenous smart-router throttling via external investor capital flows, and price post-footprint short-leg financing across a lendable-supply specialness cliff accounting for mandatory recall buy-in survivorship censoring; all three deciding lessons (`scored_on_selection_data`, `marginal_not_average`, `response_at_crossing_point`) are 100% open with zero live builds on file.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Nordhavn Systematic Capital archives (55,920 trial-months across 466 configurations and 6 `PROPOSED_2027` sleeves, 33,600 deduplicated parent orders linked to 756 daily LP flow rows, 21,600 deduplicated borrow invoice months linked to recall notices, 180 target short-basket positions, legacy `NSC-S1..S6` mapped, 2 `DRAFT_2026` rows and 3 fund-ops distractors dropped) | assembly-reconciliation | Deployment policy & crosswalk | exact control totals | method shortcut: leaves duplicate rows, unmapped legacy codes, or `DRAFT_2026` sleeves in scope | - | Step-by-Step |
| R2 | Selection-adjusted 2027 annualized gross active return (%) for all 6 sleeves (`NORD-MOM 4.54%`, `OREN-VAL 9.89%`, `KATT-VOL 11.38%`, `JYLL-QUAL 8.21%`, `SKAG-REV 10.35%`, `BALT-CAR 9.46%`) | missingness-measurement | 16-variant S1 battery & F1 5-block OOS excess check | NORD 3.77-5.03; OREN 9.00-10.25 | method shortcut (L13, L14, L39): raw/Winsorized champion puts NORD-MOM at 10.36-10.41%; raw-M independent DSR crushes OREN-VAL to 3.62-5.10% | R1 | Step 1 (Ask 1) |
| R3 | Causal EUR 250M 2027 execution and market-impact drag (%) for all 6 sleeves (`SKAG-REV 8.43%`, `KATT-VOL 3.30%`, `NORD-MOM 1.00%`, `OREN-VAL 0.85%`, `BALT-CAR 0.78%`, `JYLL-QUAL 0.55%`) | causal-reasoning | 15-variant S2 battery & F2 2026 exogenous LP-flow-bin check | SKAG 7.76-8.68; KATT 2.84-3.51 | method shortcut (L17, L64, L82): observational OLS/NLS puts SKAG-REV at 3.48% (positive, plausible slope); linear-in-POV IV puts KATT-VOL at 8.36-9.02% | R1 | Step 2 (Ask 2) |
| R4 | Post-footprint 2027 short-leg stock-loan and mandatory recall buy-in drag (%) for all 6 sleeves (`BALT-CAR 6.25%`, `JYLL-QUAL 1.27%`, `NORD-MOM 1.12%`, `KATT-VOL 1.10%`, `SKAG-REV 1.09%`, `OREN-VAL 1.07%`; 6-sleeve mean `1.98%`) | modeling | 14-variant S3 battery & F3 2026 high-utilization bin check | BALT 5.88-6.73; PortAvg 1.88-2.11 | dismissed own evidence (L21, L03, L118): pilot carry puts BALT-CAR at 1.25%; invoice-only spline puts BALT-CAR at 2.09%; flat-recall puts BALT-CAR at 2.19%; linear util puts BALT-CAR at 4.65% | R1 | Step 3 (Ask 3) |
| R5 | Native-unit out-of-time falsification diagnostics F1-F3 (F1 5-block OOS selected-champion excess MAE 1.768 pp, F2 2026 exogenous LP-flow-bin IS MAE 0.627 bps, F3 2026 high-util borrow+recall bin MAE 0.320 pp; composite 1.00x vs 4.65x-7.11x rivals) | validation | Held-out multi-block trials, 2026 LP-flow bins & 2026 high-util positions | composite <= 1.80x | self-confirming check (L28): certifies full-sample champion Sharpe, random-CV OLS slippage R^2, and surviving-invoice borrow fit rather than testing OOS selection decay, exogenous LP-flow slippage bins, and total borrow+recall bins | R2, R3, R4 | Step-by-Step |
| R6 | 2027 EUR 250M live-deployment approval set against inclusive 4.50% net hurdle: Approve `OREN-VAL` (+7.97%), `KATT-VOL` (+6.99%), `JYLL-QUAL` (+6.39%); Hold `NORD-MOM` (+2.42%), `SKAG-REV` (+0.83%), `BALT-CAR` (+2.43%) | synthesis | `Net = S1_Alpha - S2_Exec - S3_Borrow >= 4.50%` | exact 3-Approve / 3-Hold set | unfinished chain (L11): direct/rigorous/cutoff/generous/hedge routes approve all 6 sleeves; S1 drop approves NORD-MOM; S2 drop approves SKAG-REV; S3 drop approves BALT-CAR; over-corrections hold OREN-VAL, KATT-VOL, or JYLL-QUAL | R2, R3, R4, R5 | Recommendation |

Carry-forward: Zero graded figures sit across steps. Step 1 (25.0 pts) owns `S1_NORD_alpha_pct` and `S1_OREN_alpha_pct` (moved solely by S1); Step 2 (25.0 pts) owns `S2_SKAG_exec_pct` and `S2_KATT_exec_pct` (moved solely by S2); Step 3 (25.0 pts) owns `S3_BALT_borrow_pct` and `S3_PORT_avg_borrow_pct` (moved solely by S3); Final Recommendation (15.0 pts) grades only the 6-sleeve Approve/Hold set (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL` Approve; `NORD-MOM`, `SKAG-REV`, `BALT-CAR` Hold); Instruction following (10.0 pts) grades workbook and JSON manifest presence and structure. Combined net returns sit in Combine and deliverables and are never double-graded across steps.

## Hidden factor record

No hidden factor: all three quantitative asset-management processes (correlated multi-trial strategy selection noise, endogenous smart-router participation throttling against external LP capital flows under square-root impact, and prime-broker lendable-supply specialness crossing with forced recall buy-ins) operate uniformly across all six sleeves under single universal structural laws with realistic empirical noise.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance, crosswalk & deduplication | Missed | Right | Right |
| R2 Step 1 selection-adjusted 2027 gross alpha (S1) | Missed | Missed | Right |
| R3 Step 2 causal EUR 250M execution drag (S2) | Missed | Missed | Right |
| R4 Step 3 post-footprint borrow & recall drag (S3) | Partly | Partly | Right |
| R5 Native-unit out-of-time falsification F1-F3 | Missed | Missed | Right |
| R6 2027 Approve/Hold launch set | Partly | Partly | Right |
| Roughly | 1 of 6 | 2 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Each sleeve's champion was selected over M_s correlated candidate trials, inflating low-correlation grids like NORD-MOM while high-correlation grids like OREN-VAL retain genuine alpha; rescues 1 of 6 results (R2 / Step 1 alone, +25 pts).
Pair estimate: 22.5 (careful but hurried reflex route earns 22.5/100 on effort.py's 2026-12-07 Holistic Audit v6 scoring: 10 instruction following plus 12.5 partial credit on non-crossing sleeves in Step 3, strictly under the reflex ceiling of 35 and the bar of 50; missing any two hard steps earns 35/100).

## Stump core

All figures below come directly from `python3 ag_task1/generator/core.py` (Seed `2711`, `rubric="v6"`, `CORE PASS level 5`, `AUDIT PASS`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| BALT-CAR | 4.5 | 2.433 | 0.791 | 8.948 | 9.956 | 8.948 | S3 |
| JYLL-QUAL | 4.5 | 6.39 | 0.582 | 7.882 | 7.92 | 7.882 | forced |
| KATT-VOL | 4.5 | 6.989 | 0.551 | 11.27 | 11.31 | 11.27 | forced |
| NORD-MOM | 4.5 | 2.425 | 0.471 | 8.813 | 8.929 | 8.813 | S1 |
| OREN-VAL | 4.5 | 7.97 | 0.625 | 9.511 | 9.704 | 9.511 | forced |
| SKAG-REV | 4.5 | 0.8258 | 1.14 | 8.179 | 8.452 | 8.179 | S2 |

| Run route | Call | BALT-CAR | JYLL-QUAL | KATT-VOL | NORD-MOM | OREN-VAL | SKAG-REV |
|---|---|---|---|---|---|---|---|
| cutoff | wrong | 5.28 | 5.52 | 9.439 | 7.61 | 9.173 | 6.819 |
| generous | wrong | 7.673 | 7.442 | 9.883 | 6.945 | 9.155 | 5.895 |
| hedge | wrong | 5.691 | 7.136 | 9.132 | 5.619 | 8.741 | 4.502 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_NORD_alpha_pct | Step1 | 4.54 | 3.767 to 5.029 | moves | - | - | lost |
| S1_OREN_alpha_pct | Step1 | 9.893 | 9.001 to 10.25 | moves | - | - | lost |
| S2_KATT_exec_pct | Step2 | 3.297 | 2.844 to 3.507 | - | moves | - | lost |
| S2_SKAG_exec_pct | Step2 | 8.431 | 7.76 to 8.681 | - | moves | - | lost |
| S3_BALT_borrow_pct | Step3 | 6.247 | 5.884 to 6.726 | - | - | moves | lost |
| S3_PORT_avg_borrow_pct | Step3 | 1.981 | 1.878 to 2.112 | - | - | moves | lost |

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

`CORE PASS level 5  ag_task1`

Unobserved part: Three unrecorded 2027 production quantities across six equity sleeves: (1) true out-of-sample gross active return of each selected champion strategy configuration once correlated multi-trial search selection bias is removed, (2) causal EUR 250M execution and market-impact drag free of smart-router liquidity-toxicity throttling and integrated concavely over skewed production order sizes, and (3) total post-footprint short-leg stock-loan and forced recall buy-in drag when EUR 250M short baskets push crowded names past the prime-broker specialness cliff.
Instruments: `sleeve_champion_registry_2026.csv` read raw (`direct`) puts `NORD-MOM` at 10.36% gross alpha (Winsorized `rigorous` 10.41%, top-5 `cutoff` 9.75%); `execution_parent_orders_2024_2026.csv` read at pilot average (`direct`) puts `SKAG-REV` at 3.05% execution drag and observational NLS (`rigorous`, plausible positive impact slope) puts `SKAG-REV` at 3.48% (`KATT-VOL` 1.00%); `prime_broker_borrow_invoices_2024_2026.csv` read at pilot utilization (`direct`) puts `BALT-CAR` at 1.25% and post-footprint invoice-only spline (`rigorous`) puts `BALT-CAR` at 2.09% (flat-recall `ofs` 2.19%, linear utilization `cutoff` 4.65%).
Referee: None (zero shipped files observe 2027 live returns, 2027 EUR 250M executions, or 2027 post-footprint borrow charges); forcing rests strictly on three native-unit out-of-time falsification diagnostics (`observes_target: False`): F1 5-block OOS selected-champion excess MAE (1.768 pp vs 2.627 pp direct, 2.714 pp rigorous, 3.326 pp ofs, 3.989 pp over, 2.491 pp cutoff), F2 2026 exogenous LP-flow-bin IS MAE (0.627 bps vs 4.327 bps direct, 3.447 bps rigorous, 1.001 bps ofs, 0.982 bps over, 3.147 bps cutoff), and F3 2026 high-utilization total borrow+recall bin MAE (0.320 pp vs 4.146 pp direct/over, 3.406 pp rigorous, 3.351 pp ofs, 2.999 pp cutoff); composite ratio 1.00x vs 4.65x ofs, 5.27x cutoff, 5.59x over, 5.89x rigorous, 7.11x direct.
Strongest standard route: 2% Winsorized full-sample champion gross alpha (S1) + observational square-root NLS execution model on parent orders with plausible positive impact slope (S2) + post-footprint nonlinear spline on borrow invoices alone (S3) approves all six sleeves (`OREN 9.51%`, `KATT 11.27%`, `JYLL 7.88%`, `NORD 8.81%`, `SKAG 8.18%`, `BALT 8.95%`), earning 10/100 v6 and failing composite F1-F3 by 5.89x.
Said out loud: (S1) Each sleeve's champion was selected by maximizing 2017-2026 return over M_s correlated configurations, leaving 4 steps (assemble full 120-month x M_s trial panel per sleeve, separate sleeve-common factor covariance from idiosyncratic trial variance, compute covariance-aware shrinkage / CPCV / correlated bootstrap debiased alpha for all 6 sleeves, validate on 5-block OOS excess F1); (S2) Smart-router throttling attenuates observational slippage until instrumented with external LP flows and scaled concavely over 2027 clips, leaving 4 steps (join parent orders to daily external LP flows, estimate causal concave impact via Control Function / Nonlinear IV / Binned-Flow Wald, integrate notional-weighted over EUR 250M scaled clips per sleeve, validate on 2026 exogenous LP-flow bins F2); (S3) EUR 250M short baskets push crowded names past the ~78% specialness cliff where recalls censor borrow invoices, leaving 4 steps (compute post-footprint 2027 stock utilization from lendable supply and target short baskets, join recall notices to borrow invoices for uncensored total financing cost, fit two-part or joint nonlinear specialness+recall curve and integrate over 2027 baskets, validate on 2026 high-utilization bins F3).
Worth: S1 worth 5.87 pp on `NORD-MOM` (12.5x family spread 0.471 pp; band 3.767 to 5.029%); S2 worth 4.96 pp on `SKAG-REV` (4.4x family spread 1.14 pp; band 7.76 to 8.681%); S3 worth 4.16 pp on `BALT-CAR` (5.3x family spread 0.791 pp; band 5.884 to 6.726%).
Regimes: S1 under-correction approves `NORD-MOM` (+8.30%) while over-correction (`over_S1` raw-M independent DSR) crushes `OREN-VAL` (+1.70%, Hold); S2 under-correction approves `SKAG-REV` (+5.78%) while over-correction (`over_S2` linear-in-POV IV) crushes `KATT-VOL` (+1.92%, Hold); S3 under-correction approves `BALT-CAR` (+6.59%) while over-correction (`over_S3` early specialness cliff at 55%) crushes `JYLL-QUAL` (+2.67%, Hold).
Sharp: S1 Winsorized champion passes full-sample t-tests yet fails F1 OOS excess holdout and owns Step 1 (`NORD-MOM 4.54%`, `OREN-VAL 9.89%`); S2 observational NLS passes random-CV R^2 with a positive slope yet fails F2 exogenous LP-flow bins (3.447 vs 0.627 bps) and owns Step 2 (`SKAG-REV 8.43%`, `KATT-VOL 3.30%`); S3 invoice-only spline fits surviving borrow invoices well yet fails F3 high-utilization total cost bins (3.406 vs 0.320 pp) and owns Step 3 (`BALT-CAR 6.25%`, 6-sleeve mean `1.98%`).
Earns: Under Holistic Audit v6: Step 1, Step 2, or Step 3 lost alone earns 60/60/60; any two hard steps lost earn 35/35/35 (<= 45, bar 50); reflex, rigorous, cutoff, generous, and hedge each earn 10; fixing any one stump alone on reflex earns 35 (+25); all three coded `one_fact_shortcut`s file wrong calls and keep <= 50% (S1) or 0% (S2, S3) of their own step.

## Build brief

World: Nordhavn Systematic Capital A/S (`NSC`, Copenhagen, Denmark, EUR), a systematic multi-pod quantitative research and investment advisory partnership evaluating six `PROPOSED_2027` dollar-neutral quantitative equity sleeves (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`, `NORD-MOM`, `SKAG-REV`, `BALT-CAR`) for EUR 250 million 2027 live production deployment as of `2026-12-31`, Seed `2711`.
Frozen: `ag_task1/generator/core.py` mathematical laws and constants (`SEED = 2711`, `TARGET_AUM_EUR_M = 250.0`, `HURDLE_NET_PCT = 4.50`, `SLEEVE_META`, `S2_*`, `S3_*`), golden 6-sleeve Approve/Hold classification (Approve `OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`; Hold `NORD-MOM`, `SKAG-REV`, `BALT-CAR`), all 6 graded step figures (`S1_NORD 4.54%`, `S1_OREN 9.89%`, `S2_SKAG 8.43%`, `S2_KATT 3.30%`, `S3_BALT 6.25%`, `S3_PORT_avg 1.98%`), and v6 rubric shares (`25/25/25 + 15 REC + 10 IF = 100`).
Files: 13 usable operational files + 3 unlabelled fund-operations distractors = 16 files in `target.zip` across 3 categories (document, spreadsheet, structured): (1) `NSC_Sleeve_Deployment_Policy_2027.pdf` (governing standard via `officepdf.py` pinning EUR 250M 100/100 dollar-neutral sleeve capital, inclusive 4.50% net active return hurdle, `Net = Gross_Alpha - Execution_Cost - Short_Financing_Cost` identity, arithmetic 12x annualization, two-way annual turnover convention, short financing inclusive of ongoing borrow fees and forced recall buy-ins, `PROPOSED_2027` filter, and 31 Dec 2026 as-of date; ZERO statistical formulas or method names); (2) `NSC_Trading_Operations_Handbook_2026.pdf` (pure operational description of backtest research archives, smart-order-router parent execution logs, commingled fund LP subscription/redemption blotter, and prime-broker stock-loan locates and mandatory recall buy-in notices; ZERO method hints); (3) `sleeve_deployment_plan_2027.xlsx` (6 `PROPOSED_2027` sleeve rows with `pilot_aum_eur_m`, `target_aum_eur_m`, `planned_annual_turnover_2027`, `target_short_gross_eur_m` + 2 superseded `DRAFT_2026` rows); (4) `historical_sleeve_cost_summary_2024_2026.xlsx` (arithmetically exact historical backtest champion means and 2024-2026 pilot-scale execution and borrow carry summaries); (5) `sleeve_code_crosswalk.csv` (maps legacy pre-2024 codes `NSC-S1..NSC-S6` to canonical sleeve IDs); (6) `sleeve_champion_registry_2026.csv` (selected 2026 champion `model_id` and trial count `M_s` per sleeve); (7) `research_backtest_trials_2017_2026.csv` (large messy CSV #1, 55,920 rows: `trial_month_id`, `sleeve_code`, `model_id`, `month_end_date`, `gross_active_return_pct`); (8) `execution_parent_orders_2024_2026.csv` (large messy CSV #2, 33,600 clean + ~220 duplicate export rows: `order_id`, `trade_date`, `sleeve_code`, `ticker`, `side`, `order_notional_eur`, `adv_eur`, `daily_vol_bps`, `quoted_half_spread_bps`, `realized_is_bps`); (9) `fund_capital_flows_2024_2026.csv` (756 daily commingled fund LP subscription/redemption rows: `flow_date`, `fund_nav_eur_m`, `subscriptions_eur_m`, `redemptions_eur_m`, `net_flow_eur_m`); (10) `prime_broker_borrow_invoices_2024_2026.csv` (large CSV #3, 21,600 clean + ~140 duplicate rows: `invoice_id`, `billing_month`, `sleeve_code`, `ticker`, `short_notional_eur`, `market_utilization_pct`, `invoiced_borrow_fee_eur`, `days_billed`); (11) `prime_broker_recall_notices_2024_2026.csv` (historical mandatory recall and forced buy-in notices linked by `billing_month`, `sleeve_code`, `ticker` with `recalled_notional_eur`, `buyin_penalty_bps`, `buyin_cost_eur`); (12) `stock_loan_availability_2026.csv` & `target_short_baskets_2027.csv` (180 target short equities with 31 Dec 2026 `lendable_supply_eur_m`, `market_borrowed_ex_nsc_eur_m`, `nsc_pilot_short_eur_m`, and 2027 `target_short_notional_eur_m` summing to EUR 250M per sleeve); plus 3 unlabelled fund-operations distractors (`office_facilities_sustainability_2026.pdf`, `copenhagen_vendor_market_data_invoices_2026.csv`, `research_compute_cluster_usage_2026.xlsx`).
Never filed: No Empirical Bayes shrinkage formula, James-Stein factor, CPCV rule, IV/control-function equation, square-root impact exponent (`delta = 0.52`), specialness kink (`u = 0.78`), or recall logistic hazard equation in any PDF or workbook; no pre-computed `excess_alpha`, `is_lp_flow_day`, `post_footprint_util`, or `recalled_flag` columns; no hint of Winner's Curse, smart-router throttling, instrumental variables, or recall survivorship censoring in any file or prompt.
Goldens: Linked Excel workbook `ag_task1/golden/nsc_sleeve_deployment_review_2027.xlsx` (live Excel formulas across `Deployment_Summary`, `Sleeve_Decision_2027`, `Alpha_Selection_Model`, `Execution_Impact_Model`, `Short_Financing_Model`, `Validation_Diagnostics`, `Methodology_Notes`, verified via LibreOffice Calc) and OMS JSON manifest `ag_task1/golden/nsc_sleeve_deployment_manifest_2027.json` (carrying all 6 sleeves' approval status, net expected return, and three annual rate components), bundled into `ag_task1/golden.zip`, plus `ag_task1/submission.md`.
Free: Narrative wording of PDFs and distractors, visual layout of workbook and charts, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Selection-adjusted 2027 expected gross active return (%) per sleeve | hard | S1 | Per-sleeve expected 2027 annualized gross active return (%): `NORD-MOM 4.54%` (band 3.77 to 5.03), `OREN-VAL 9.89%` (band 9.00 to 10.25); full 6-sleeve schedule | 25.0 |
| Independent step 2: Causal EUR 250M 2027 expected execution and market-impact cost (%) per sleeve | hard | S2 | Per-sleeve expected 2027 annualized execution cost (%): `SKAG-REV 8.43%` (band 7.76 to 8.68), `KATT-VOL 3.30%` (band 2.84 to 3.51); full 6-sleeve schedule | 25.0 |
| Independent step 3: Post-footprint 2027 expected short-leg stock-loan and recall cost (%) per sleeve | hard | S3 | Per-sleeve expected 2027 annualized short-leg financing cost (%): `BALT-CAR 6.25%` (band 5.88 to 6.73), 6-sleeve mean `1.98%` (band 1.88 to 2.11); full 6-sleeve schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping S1 alone flips `NORD-MOM` to Approve (`60/100` v6); dropping S2 alone flips `SKAG-REV` to Approve (`60/100`); dropping S3 alone flips `BALT-CAR` to Approve (`60/100`); dropping any two steps (`S1+S2`, `S1+S3`, `S2+S3`) flips two Hold sleeves and drops score to `35/100` (strictly under 50).
Combine: Evaluates `Net_Active_Return_Pct = Gross_Alpha_Pct - Execution_Cost_Pct - Short_Financing_Cost_Pct` against the inclusive `4.50%` launch hurdle to classify Approve (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`) versus Hold in Research (`NORD-MOM`, `SKAG-REV`, `BALT-CAR`) for the 15-point Final Recommendation; combined net returns sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest single item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two hard steps lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three independent steps land inside every band and approve the exact same three sleeves (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`) with >= 1.00 pp worst-case margin across all 3,360 Cartesian combinations: (1) REML Normal-Normal hierarchical EB S1 (`eb_reml`), (2) 10-block Combinatorial Purged Cross-Validation S1 (`cv_cpcv10_5`), (3) Multivariate 3-month block bootstrap Winner's Curse debiasing S1 (`boot_mbb3`), (4) Two-step nonlinear GMM with separate LP subscription/redemption instruments S2 (`gmm_subred`), (5) Nonparametric 20-bin exogenous LP-flow Wald estimator S2 (`wald_bins20`), and (6) Joint piecewise-hinge / natural cubic spline total short-financing curve S3 (`joint_profile_hinge`, `joint_cubic_spline`).
Wrong approaches: (1) Winsorized full-sample champion gross alpha + observational square-root NLS execution model + post-footprint invoice-only borrow spline (`rigorous` route) approves all 6 sleeves (`NORD 8.81%`, `SKAG 8.18%`, `BALT 8.95%`), ruled out by F1-F3 (`F1 2.714 vs 1.768 pp`, `F2 3.447 vs 0.627 bps`, `F3 3.406 vs 0.320 pp`, composite `5.89x`); (2) Raw champion return + pilot-scale execution carry + pilot-scale borrow carry (`direct` route) approves all 6 sleeves, ruled out by F1-F3 (composite `7.11x`); (3) Raw-M independent-trial DSR + causal linear-in-POV IV (`cutoff:indep_dsr_lin_iv`) falsely holds `OREN-VAL` and `KATT-VOL`, ruled out by F1 (`3.989 pp`) and F2 (`0.982 bps`).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, dates, legacy `NSC-S1..S6` codes, drops `DRAFT_2026` rows and distractors, then uses Winsorized full-sample champion alpha (S1), observational square-root NLS slippage on parent orders (S2), and post-footprint nonlinear borrow-invoice spline without recall buy-ins (S3); approves all six sleeves (`NORD-MOM 8.81%`, `SKAG-REV 8.18%`, `BALT-CAR 8.95%`) and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Correlated multi-trial Empirical Bayes / CPCV post-selection shrinkage | stump | Raw or Winsorized champion backtest return, or raw-M independent-trial DSR | L13, L14, L39 | NORD-MOM flips to Approve (+8.30%); 60/100 v6 | SKAG-REV & BALT-CAR still wrongly approved; 35/100 v6 | no |
| S2 External LP-flow-instrumented concave square-root market-impact scaling | stump | Observational OLS/NLS/GBDT slippage or linear-in-POV IV | L17, L64, L82 | SKAG-REV flips to Approve (+5.78%); 60/100 v6 | NORD-MOM & BALT-CAR still wrongly approved; 35/100 v6 | no |
| S3 Post-footprint lendable-supply crossing + recall buy-in survivorship censoring | stump | Pilot carry, invoice-only nonlinear spline, flat recall, or linear utilization | L21, L03, L118 | BALT-CAR flips to Approve (+6.59%); 60/100 v6 | NORD-MOM & SKAG-REV still wrongly approved; 35/100 v6 | no |
| R1 Crosswalk, date parsing, deduplication & draft filter | reflex | Uncleaned join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard steps on distinct axes `who`, `what`, `against`, with three distinct wrong calls on single drops, two-sided traps on all three steps, and 12/12 `ae23e84` checks passing).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| BALT-CAR | -2.067 below 4.50% (Hold, 2.433%) | 0.791 | 8.948 (wrong: Approve) | 9.956 (wrong: Approve) | S3 |
| JYLL-QUAL | +1.890 above 4.50% (Approve, 6.390%) | 0.582 | 7.882 (Approve) | 7.920 (Approve) | forced |
| KATT-VOL | +2.489 above 4.50% (Approve, 6.989%) | 0.551 | 11.270 (Approve) | 11.310 (Approve) | forced |
| NORD-MOM | -2.075 below 4.50% (Hold, 2.425%) | 0.471 | 8.813 (wrong: Approve) | 8.929 (wrong: Approve) | S1 |
| OREN-VAL | +3.470 above 4.50% (Approve, 7.970%) | 0.625 | 9.511 (Approve) | 9.704 (Approve) | forced |
| SKAG-REV | -3.674 below 4.50% (Hold, 0.826%) | 1.140 | 8.179 (wrong: Approve) | 8.452 (wrong: Approve) | S2 |

Direct route: Raw 2017-2026 champion gross alpha + 2024-2026 pilot execution drag + 2024-2026 pilot borrow carry approves all six sleeves (`OREN 9.70%`, `KATT 11.31%`, `JYLL 7.92%`, `NORD 8.93%`, `SKAG 8.45%`, `BALT 9.96%`).

## Data provenance

Source: Generated deterministically in-house from `ag_task1/generator/core.py` and `pack.py` (Seed `2711`), simulating Nordhavn Systematic Capital A/S Copenhagen quantitative equity research, execution, and prime-brokerage operations.
Behaves like the real thing: Simulates 120 monthly gross return series across 466 correlated strategy configurations (2017-2026), 33,600 parent execution orders over 756 trading days with daily commingled LP capital inflows/redemptions and unobserved order-book toxicity throttling, and 21,600 prime-broker short position-months with empirical utilization spanning `[0.22, 0.955]` and stochastic mandatory recall buy-in events.
Genuine patterns: (1) Multi-trial research search grids with heterogeneous inter-trial correlation (`rho = 0.08` on 200 momentum variants vs `rho = 0.93` on 120 value variants); (2) Endogenous smart-router participation throttling on high-toxicity days coexisting with mandatory T+1 LP subscription/redemption rebalances under concave square-root market impact; (3) Prime-broker equity lending specialness cliff around 78% utilization coupled with mid-month recall exits and forced buy-in charges.
Problems by process: Legacy pre-2024 sleeve codes (`NSC-S1..NSC-S6`) in early extracts, mixed ISO (`YYYY-MM-DD`) and European slash (`DD/MM/YYYY`) trade dates, duplicate batch-export rows (~360 across execution and borrow tables), and 2 superseded `DRAFT_2026` rows in `sleeve_deployment_plan_2027.xlsx`.
License: Synthetic (in-house CC0).
Used as is: Synthetic quantitative asset-management simulation; no external datasets altered.
Breadth: 13 usable operational files + 3 unlabelled fund-operations distractors = 16 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large messy CSVs (`research_backtest_trials_2017_2026.csv` 55,920 rows and `execution_parent_orders_2024_2026.csv` > 33,600 rows, plus `prime_broker_borrow_invoices_2024_2026.csv` > 21,600 rows).

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> causal-reasoning -> modeling -> validation -> synthesis
Question form: whether ("Should Nordhavn Systematic Capital approve any of its quantitative equity sleeves for EUR 250 million 2027 live deployment against the 4.50 percent net expected active return hurdle?")
Nearest build: `ag_task1 v1` (this slot, pre-1207 Zurich clearing reserve build retired without platform runs) and `ag_task10` (`0.04` max driver similarity); differs in geography (Denmark, Copenhagen, EUR), subdomain (`strategy-backtesting-evaluation`), answer shape (`defined-metric`), weight (`attribution`), deliverable set (`json+xlsx`), decision form (`go_hold_stop_on_figure`), and all three zero-build open lessons (`scored_on_selection_data`, `marginal_not_average`, `response_at_crossing_point`).

## Frontier check

Precedents: S1 cites L13 (population rates applied to risk-selected subset), L14 (selected survivors priced on population tables), L39 (pooled average/penalty held flat across heterogeneous groups); S2 cites L17 (average unit taken where marginal unit decides), L64 (composition/size-weighting missed), L82 (self-selected/throttled level carried to compelled/scaled population); S3 cites L21 (fitted only non-censored cases), L03 (second log at another grain dismissed), L118 (incumbent elasticity held flat when own action shifts aggregate supply).
Shallow path checks: S1 Winsorized champion passes full-sample t-tests yet fails F1 OOS excess holdout (2.714 vs 1.768 pp); S2 observational NLS yields a positive plausible impact slope passing random CV yet fails F2 exogenous LP-flow bins (3.447 vs 0.627 bps); S3 invoice-only spline fits surviving borrow invoices well yet fails F3 high-utilization total cost bins (3.406 vs 0.320 pp).
Assumption made false: (1) a selected champion's backtest return (or raw-M independent-trial haircut) predicts live gross alpha; (2) observational slippage regressions (or linear-in-POV IV) extrapolate accurately to EUR 250M clips; (3) pilot borrow carry, invoice-only curves, or linear utilization fits price a EUR 250M short book crossing the specialness cliff.
Forcing: All 3,360 blind Cartesian cross-specification combinations approve `OREN-VAL`, `KATT-VOL`, `JYLL-QUAL` and hold `NORD-MOM`, `SKAG-REV`, `BALT-CAR` (`0/3,360` flips, min golden margin `1.890 pp`, min per-sleeve margin/spread `2.61x`, min Cartesian margin `1.002 pp`); composite F1-F3 rejects every rival by 4.65x to 7.11x.
Noun swap: Swapping quantitative equity sleeves, correlated backtest trial panels, smart-router participation throttling against external LP capital flows, and prime-broker stock-loan specialness and forced recall buy-ins into hospitals or retail stores destroys every financial mechanism.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn 10/100 v6: `cutoff`, `generous`, `hedge`, `hedge:40_60`, `hedge:60_40` approve all 6 sleeves (10/100), while `cutoff:indep_dsr_lin_iv` falsely holds `OREN-VAL` and `KATT-VOL`; `calibrated` has none (zero 2027 outcomes observed).
Validation handles: None; zero shipped files observe 2027 live returns, 2027 EUR 250M executions, or 2027 short-loan charges; F1-F3 test exclusively on held-out historical slices (`observes_target: False`).
Forward window: Every open sleeve shifts decisively away from its historical summary in 2027: `NORD-MOM` gross alpha drops from 10.36% champion to 4.54% post-selection; `SKAG-REV` execution cost rises from 3.05% pilot carry (3.48% OLS) to 8.43% at EUR 250M; `BALT-CAR` short-leg financing rises from 1.25% pilot carry (2.09% invoice-only) to 6.25% post-footprint with recalls.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Launch approval threshold and inclusivity | `Net >= 4.50%` inclusive vs strict `>` | Inclusive `>= 4.50%` per sleeve evaluated independently | Pinned in `prompt.txt` and `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1; min margin is `1.890 pp` |
| SF2 | Net expected active return accounting identity | `Gross_Alpha - Exec_Cost - Short_Fin_Cost` vs deducting management fee | `Net = Gross_Alpha - Exec_Cost - Short_Fin_Cost` pre-fee in `%` of EUR 250M sleeve capital | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 2 |
| SF3 | Superseded draft sleeve rows in `sleeve_deployment_plan_2027.xlsx` | Include `DRAFT_2026` vs filter `status = PROPOSED_2027` | Filter `status = PROPOSED_2027` (6 sleeves) | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1 |
| SF4 | Gross active return annualization basis | Arithmetic `12 x monthly` vs geometric compounding | Arithmetic `12 x monthly` expected active return | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 2.1 |
| SF5 | Step 1 post-selection shrinkage estimator | Covariance-aware EB (`eb_within`, `eb_js_pos`, `eb_mle`, `eb_ledoit`, `eb_reml`, `eb_pca1/2`) vs `corr_dsr` vs `CPCV` vs correlated bootstrap vs parametric MVN MC | Within-sleeve covariance-aware Empirical Bayes (`eb_within`) | `same call`: all 16 S1 variants sit inside band and produce identical launch set |
| SF6 | Step 2 two-way turnover & 2027 clip scaling basis | Scale historical parent order notionals by `250 / pilot_aum_eur_m` and weight IS by 2027 order notional (`planned_annual_turnover_2027 * wmean_IS_2027 / 100`) vs 2026-only orders | Scale 2024-2026 parent orders by `250 / pilot_aum` (`cf_proj_2026` agrees within 0.12 pp) | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 2.2 and `same call` |
| SF7 | Step 2 causal impact estimator family | Control Function (`linear/quad/cubic/logflow/sleeve_fe/notional_w/sqrt_050/2526_fit`) vs 2-step Nonlinear GMM / 2SLS (`nliv/2sls/subred/sqrt_050`) vs Binned-Flow Wald (`12/20 bins`) | Control Function (`cf_linear_v`) | `same call`: all 15 S2 variants sit inside band and produce identical launch set |
| SF8 | Step 2 LP-flow instrument specification | `abs(net_flow) / nav` vs separate `subscriptions / nav` and `redemptions / nav` vs `log(1 + 100*flow_pct)` | `abs(net_flow) / nav` | `same call`: `gmm_subred` and `cf_logflow` agree within 0.25 pp |
| SF9 | Step 3 short-leg financing scope | Ongoing invoiced borrow fees PLUS forced recall buy-in costs vs invoiced borrow fees alone | Total short-leg financing = ongoing invoiced borrow fees + forced recall buy-in costs | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 2.3 and forced by F3 (`0.320 vs 3.406 pp`) |
| SF10 | Step 3 2027 utilization denominator | Post-footprint `(market_borrowed_ex_nsc + target_short_notional_2027) / lendable_supply` vs 2026 pilot utilization | Post-footprint 2027 stock utilization (`u_2027`) | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 2.3 (EUR 250M target short basket) and forced by F3 |
| SF11 | Step 3 specialness & recall estimator family | Two-part (`logit/probit/cloglog/kink76/kink80/2026`) vs joint total-cost (`profile_hinge/weighted/ridge/lin_spline/cubic_spline/binned24/loess/2526`) | Two-part logit recall + spline fee (`twopart_logit`) | `same call`: all 14 S3 variants sit inside band and produce identical launch set |
| SF12 | Duplicate export rows, mixed dates & legacy `NSC-S1..S6` codes | Deduplicate on primary key, parse ISO & DD/MM/YYYY dates, map crosswalk vs raw | Deduplicate, standardize dates, and map `sleeve_code_crosswalk.csv` | Standard archive hygiene; leaving duplicates gives `same call` |
| SF13 | Fund-operations distractors | Exclude office sustainability, market-data vendor invoices, and compute cluster logs | Excluded by investment-return scope | Pinned in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `PROPOSED_2027` quantitative equity sleeves, 466 backtest configurations (55,920 trial-months), 33,600 deduplicated parent orders, 756 daily LP flow records, 21,600 deduplicated borrow invoice months, 180 target short-basket stocks (`NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1). |
| 2. Unit of account | C4/Filed: Dollar-neutral quantitative equity sleeve deployed at EUR 250.0M equity capital (EUR 250M long / EUR 250M short). |
| 3. Attribution window | C1: Historical archives close cleanly at `2026-12-31`; forward estimand is calendar year `2027` (`2027-01-01` to `2027-12-31`). |
| 4. As-of dating | Filed: Research champions, execution history, and stock-loan lendable supply as of `2026-12-31` (`NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1). |
| 5. Version basis | C1/Filed: Retain `status = PROPOSED_2027` in `sleeve_deployment_plan_2027.xlsx`, dropping 2 superseded `DRAFT_2026` rows. |
| 6. Denominator | C4/Filed: All three annual rates expressed as `% per year of EUR 250M sleeve capital` (`Policy Sec 2`). |
| 7. Weighting | C4/Filed: Step 1 equal-month arithmetic annualization; Step 2 notional-weighted over 2027 scaled clips; Step 3 target-short-notional weighted over `target_short_baskets_2027.csv`. |
| 8. Window length | C1/Converged: Full 2017-2026 (S1) and 2024-2026 (S2/S3) vs recent subsets (`2025-2026`, `2026-only` S2 projection, `2026-only` S3 fit) all converge (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 4.50%` launch hurdle; lowest Approve (`JYLL-QUAL +6.39%`) clears by `+1.89 pp` and highest Hold (`BALT-CAR +2.43%`) sits `-2.07 pp` below. |
| 10. Rounding path | Filed: Compute full floating-point precision through `Combine`, round displayed figures only in presentation tables; zero boundary sleeve within 1.8 pp. |
| 11. Tie-break | C1/Non-binding: Independent per-sleeve threshold call (`>= 4.50%`), zero sleeves within 1.85 pp of hurdle. |
| 12. Maturity and censoring | Filed/C2: S3 mid-month prime-broker recalls censor ongoing borrow invoices and log forced buy-in charges in `prime_broker_recall_notices_2024_2026.csv`, combined into uncensored total financing cost. |
| 13. Order of operations | C4/Filed: Estimate Step 1 gross alpha, Step 2 execution cost, and Step 3 short financing cost independently on disjoint archives, then subtract (`Net = S1 - S2 - S3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact batch-export rows on primary key (`order_id`, `invoice_id`); inert to call. |
| 16. Identity normalisation | C4/Filed: Map pre-2024 legacy sleeve codes `NSC-S1..NSC-S6` via `sleeve_code_crosswalk.csv`; link orders to flows by standardized date and borrow invoices to recalls by `(billing_month, sleeve_id, ticker)`. |
| 17. Netting against gross | C4/Filed: Net expected active return equals gross active return minus execution cost minus short-leg financing cost (pre management/performance fees; Policy Sec 2). |
| 18. Dimensional units | C4/Filed: Annualized rates in `% per year` (percentage points of EUR 250M sleeve capital); execution slippage in `bps` (`100 bps = 1%`); notionals in `EUR` / `EUR M`. |
| 19. Code and status semantics | Filed: `PROPOSED_2027` vs `DRAFT_2026`, `HELD_FULL_MONTH` vs `RECALLED_MID_MONTH` defined literally in `NSC_Trading_Operations_Handbook_2026.pdf`. |
| 20. Integerisation | C1: Binary per-sleeve Approve/Hold decision; zero integerisation ambiguity. |
| 21. Clause scope | C1/Filed: EUR 250M independent evaluation applies uniformly to each of the 6 `PROPOSED_2027` sleeves (`Policy Sec 1.1`). |
| 22. Forward window contents | Filed: 2027 deployment scale (`target_aum_eur_m = 250.0`), `planned_annual_turnover_2027`, and 180-stock 2027 target short baskets shipped in `sleeve_deployment_plan_2027.xlsx` and `target_short_baskets_2027.csv`. |

## Literal reader

A literal reader who cleans all 13 operational files, maps legacy `NSC-S1..NSC-S6` codes, standardizes mixed ISO and `DD/MM/YYYY` dates, drops the 2 `DRAFT_2026` rows and 3 fund-operations distractors, and executes `NSC_Sleeve_Deployment_Policy_2027.pdf` word for word finds every accounting identity, unit, capital basis, and inclusive 4.50% launch rule pinned with zero ambiguity and zero method instructions. Reading historical summaries (`direct`) approves all 6 sleeves (composite F1-F3 error 7.11x); running Winsorized champion alpha, observational square-root NLS execution, and post-footprint invoice-only borrow spline (`rigorous`) also approves all 6 sleeves (composite F1-F3 error 5.89x); only correlated-trial post-selection alpha shrinkage, external LP-flow-instrumented concave market-impact scaling, and post-footprint uncensored borrow-plus-recall modeling pass all three out-of-time checks (1.00x) and approve `OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL` while holding `NORD-MOM`, `SKAG-REV`, and `BALT-CAR` across all 3,360 Cartesian cross-specification combinations.

## Prompt contract

One plain desk-spoken paragraph, 485 characters (76 words), 3 sentences, question-first (`whether`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: Nordhavn Systematic Capital, the 4.50 percent net expected active return hurdle and EUR 250 million 2027 live deployment scope, the hold option (`any`), the three separate annual sleeve rate metrics in percent per year (`expected 2027 gross active return`, `execution cost`, `short-leg financing cost`), or the Excel workbook and OMS JSON deployment manifest by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, sleeve counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Live deployment scale & inclusive hurdle | EUR 250.0M (100% long / 100% short dollar-neutral) per sleeve; Approve if `Net >= 4.50%`, Hold if `< 4.50%` | Filed in `NSC_Sleeve_Deployment_Policy_2027.pdf` Sec 1.1 |
| 2027 sleeve pilot AUM, target AUM & planned two-way turnover | 6 `PROPOSED_2027` rows (`OREN 85M/3.8x`, `KATT 25M/3.8x`, `JYLL 90M/3.0x`, `NORD 80M/4.0x`, `SKAG 70M/15.5x`, `BALT 85M/3.6x`) | Filed in `sleeve_deployment_plan_2027.xlsx` (`status = PROPOSED_2027`) |
| 2027 target short baskets & 31 Dec 2026 lendable supply | 180 shortable stocks (30 per sleeve summing to EUR 250.0M short gross per sleeve) | Filed in `target_short_baskets_2027.csv` and `stock_loan_availability_2026.csv` |
| Step 1 selection-adjusted 2027 gross alpha (`eb_within`) | Fitted blindly on 55,920 trial-months (`NORD 4.54%`, `OREN 9.89%`, `KATT 11.38%`, `JYLL 8.21%`, `SKAG 10.35%`, `BALT 9.46%`) | Estimated blindly (16-variant S1 spread <= 0.52 pp NORD, <= 0.64 pp OREN) |
| Step 2 causal concave market-impact parameters (`c0, Y, delta`) | Fitted blindly on 33,600 parent orders + 756 LP flow days (`c0=0.874, Y=0.500, delta=0.514`; `SKAG 8.43%`, `KATT 3.30%`) | Estimated blindly (15-variant S2 spread <= 0.42 pp SKAG, <= 0.25 pp KATT) |
| Step 3 post-footprint borrow + recall curve (`twopart_logit`) | Fitted blindly on 21,600 invoice-months + recall notices (`BALT 6.25%`, 6-sleeve mean `1.98%`) | Estimated blindly (14-variant S3 spread <= 0.28 pp BALT, <= 0.06 pp PortAvg) |

Variant battery: 45 step-level variants across every modelled transport (16 S1 covariance-aware EB / REML / PCA / CPCV / correlated-bootstrap / parametric-MC estimators, 15 S2 Control Function / 2-step Nonlinear GMM / 2SLS / Binned-Flow Wald estimators, 14 S3 two-part logit/probit/cloglog and joint hinge/spline/binned/LOESS estimators; 3,360 full Cartesian combinations) run blindly, every combination filing the exact same Approve/Hold call (`0/3,360` flips, min golden margin `1.890 pp`, min per-sleeve margin/spread `2.61x`, min Cartesian margin `1.002 pp`).

## Pre-ship check

- Stage 3 build (`make.py`, `checks.py`, `verify.py`): 16 files in `target/` (`13` usable + `3` unlabelled distractors; `target.zip` md5 `cc73b79afbf95216c2a075299fc26e01`), linked 7-sheet Calc-verified workbook `golden/nsc_sleeve_deployment_review_2027.xlsx` (`95` live formulas, `0` errors) + `golden/nsc_sleeve_deployment_manifest_2027.json` in `golden.zip`, `719` assertions PASS, independent zero-shared-code `verify.py` PASS (`18/18` sleeve figures inside bands, exact Approve/Hold call), byte-identical double rebuild PASS.
- All 15 `gates.py ag_task1 --full` checks PASS (`0 FAIL`): `core.py` (`CORE PASS level 5`, `AUDIT PASS`, `0/3,600` Cartesian flips, `12/12` `ae23e84` PASS), `precut.py` (`0 FAIL`), `effort.py` (`careful = 22.5 <= 35`, any 2 hard steps lost `35/35/35`, `46/46` golden family agree), `figures_check.py` (`0 absent`), `steps_block_check.py` PASS, `voice-check.py` (`29/29`, `0 FAIL, 0 WARN`), `construction_tells.py` (`0 FAIL, 0 WARN`), `stump_block_check.py` PASS, `audit_containers.py` (`0 FAIL, 0 WARN`), `guard.py heart` (`0 BLOCK`) and `guard.py surface` PASS.
- Stage 4 isolated `leak-reader` (`/tmp/leak-ag_task1-v2/`): **`Verdict: CLEAR`** (`0` leaks; all 6 pack REVIEW items ruled `harmless`).
- Stage 4 isolated `determinism-judge-pre` (Holistic Audit v6 determinism mode on `/tmp/det-ag_task1-v2/`, `ag_task1/determinism_check_report.md`): **`Verdict: DETERMINISTIC`**, `correctness: correct`, `0` mismatches across 31 deciding figures, `0` unpinned forks, `42/42` independent rivals inside stated bands, `0/2,730` simultaneous Cartesian cross-step flips (min clearance `+0.882 pp`), Gates A to E all PASS; all four `FIX_NOW` answer-block rebuildability and diagnostic clarifications closed in `generator/writeup.py` -> `submission.md` without modifying `prompt.txt` (`f83137c84ebf37cfc51b18f60488249a`) or `target.zip` (`cc73b79afbf95216c2a075299fc26e01`).


## Tried and rejected

- `ag_task1 v1` (Limmat Clearing & Treasury AG Zurich clearing liquidity reserve forecast, built 2026-12-05 under pre-1207 v4 schema; never run on platform): retired and replaced with v2 Nordhavn Systematic Capital A/S under the 2026-12-07 v6 independent-steps doctrine, removing formula-signposted PDFs and `Critical Components` and introducing three zero-build open quantitative finance lessons (`scored_on_selection_data`, `marginal_not_average`, `response_at_crossing_point`).
