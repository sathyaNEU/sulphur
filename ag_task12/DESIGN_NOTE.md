# ag_task12: Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Valuation & Workout Allocation

## Draw

Subdomain: Collections & Recovery
Analysis type: Opportunity Sizing & Decision Support
Answer shape: A reconciled table (Shape 10)
Weight: Synthesis: synthesizing projected 2027 24-month net discounted cash recovery rates (% of pool EAD) and workout-channel designations across seven Finnish regional cooperative-bank distressed-credit pools through six interlinked account-ledger, collateral-lien, employer-insolvency, district-court remittance, audit, and credit-pool master feeds with zero artificial scoring weights; differs from recent builds (ag_task9 validation hydrology, ag_task10 allocation actuarial catastrophe reinsurance, ag_task11 measurement Austrian dairy trade promotions, task32 modeling).
Data-native sentence: Book recovery ratios across seven Finnish regional distressed-credit pools misstate projected 2027 24-month net discounted cash recoveries and workout-channel allocation across six interlinked account, collateral, employer-insolvency, court-docket, audit, and pool feeds: standalone loan valuations ignore senior cross-collateralized co-obligor liens encumbering shared pledges, wage-garnishment flows collapse where a borrowers linked employer entered bankruptcy or court restructuring, and statutory debt-restructuring reforms slowed district-court enforcement remittance velocity well below multi-year historical averages.
People: Mikko Korhonen, Sanna Virtanen, Jari Makinen, Laura Heikkinen, Antti Laine, Kaisa Nieminen

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Cross-collateralized co-obligor master-facility senior lien waterfall inheritance (`inherited_attribute_from_other_unit`) | L02, L09, L10: pricing collateral recovery from standalone loan-level liens or applying flat portfolio collateral haircuts predicts net collateral recovery | `delinquent_account_ledger_2021_2026.csv` linked via `pledged_asset_id` to `collateral_lien_registry_2024_2026.csv` and `foreclosure_liquidation_log_2024_2026.tsv` (2025H2 lot holdout `F1`) | none | kept |
| S2 Linked employer-business-ID (`Y-tunnus`) bankruptcy (`KONKURSSI`) and court restructuring (`SANEERAUS`) payroll-garnishment priority loss (`exposure_seen_only_in_linked_record`) | N03, L21, N12: forecasting payroll garnishment from borrower origination employment or flagging only `KONKURSSI` bankruptcy while ignoring `SANEERAUS` restructuring stays captures garnishment losses | `delinquent_account_ledger_2021_2026.csv` joined on `employer_ytunnus` to `prh_employer_insolvency_register_2026.csv` and `payroll_garnishment_remittances_2025_2026.csv` (2026 remittance holdout `F2`) | none | kept |
| S3 Recency-weighted post-reform district-court enforcement remittance velocity drift (`recency_weighted_training_turnover`) | L34, L39, N31: extrapolating 6-year 2021-2026 pooled district-court enforcement speeds or simply dropping 2021-2022 captures post-2024 urban Pirkanmaa docket backlogs | `enforcement_remittance_ledger_2021_2026.csv` aggregated across 70 monthly court cohorts (2021-01 to 2026-10) cross-checked on `district_court_case_intake_2021_2026.csv` (2026-05..10 walk-forward holdout `F3`) | none | kept |
| S4 Regional branch ATM servicing cost differences across Finnish provinces | N01: uniform branch overhead scales credit recoveries | `branch_atm_cash_servicing_2026.csv` | 9, 13, 15 (no open pool) | dropped |

## Deep reasoning

Task type: collections-recovery (Opportunity Sizing & Decision Support)
Domain test: Every decisive calculation is quantitative banking collections and distressed-debt workout risk measured in literal `% of Pool EAD` (`EUR` discounted cash recovery percentage): cross-collateralized co-obligor master-facility senior lien liquidation haircuts (`C1`), linked employer-insolvency (`KONKURSSI` + `SANEERAUS`) payroll-garnishment priority losses (`C2`), and 24-month discounted present-value recovery losses from recency-weighted post-reform district-court enforcement velocity drift (`C3`).
Swap: Replacing Finnish distressed-credit EADs, cross-collateralized co-obligor pledged-asset liens, Finnish `Y-tunnus` `KONKURSSI`/`SANEERAUS` insolvency filings, and district-court enforcement remittance hazards with retail SKUs or hospital beds destroys every financial identity and unit in the pack.
Where the weight sits: Unwinding six tightly interlinked production datasets (`D1..D6`: `25,200+` delinquent account & monthly payment ledger rows across 7 Finnish regional credit pools with legacy `SK-P` re-keying, `22,000+` monthly district-court enforcement docket and remittance records across 7 Finnish judicial districts spanning 70 months, master-facility collateral lien schedules and 2024-2025 liquidated-loan haircut logs, Finnish `Y-tunnus` employer-insolvency registries and 2025-2026 garnishment remittance records, native-unit 2025-2026 audit files `F1..F3`, and the active 7-pool credit register workbook) through exact 24-month discounted recovery accounting (`Net_Recovery_Pct_p = Gross_Book_Potential_p - C1_p - C2_p - C3_p`), validated on three native-unit 2025-2026 diagnostics (`F1` liquidated pool haircut RMSE, `F2` payroll garnishment loss RMSE, `F3` Q2-Q3 2026 closed court velocity RMSE), with zero artificial scoring weights.
Layer 1: Legacy pre-2024 credit pool codes (`SK-P1`..`SK-P7`) and legacy district court IDs (`KO-01`..`KO-07`) across account, collateral, garnishment, and enforcement feeds resolved via `Pool_Court_Crosswalk` in `regional_credit_pool_master.xlsx`, mixed European `DD-MM-YYYY` and ISO `YYYY-MM-DD` dates confined to the pre-cutover window (zero synthetic helper columns), and superseded `DRAFT_2026` rows in `regional_credit_pool_master.xlsx` (`register_status = ACTIVE`); none decides any pool designation alone.
Not one thing: Even if a run unwinds exact cross-collateralized co-obligor senior lien waterfalls (`S1`, worth `26.7 pp` on `KUOP-SAVO`), it still misses `JOEN-KARJ` (`S2`) and `TAMP-PIRK` (`S3`), misses `C2` and `C3`, and scores `27/100` under v4-ECF.
One-fact test: Telling a run that shared co-obligor loans carry senior liens on pledged assets in `KUOP-SAVO` (`S1`) rescues only R2 / `C1_kuop_lien_haircut_pct` (1 of 8 results) and still leaves 4 analytical steps (reconcile legacy `SK-P` codes across account and collateral tables, join active distressed loans to `collateral_lien_registry_2024_2026.csv` across both same-borrower and co-obligor `pledged_asset_id` links, estimate EAD-weighted collateral haircuts from 2024-2025 liquidated accounts across all three lien states, and validate pool-level haircuts against `F1`); every coded one-fact shortcut (`ofs_same_borrower_only`, `ofs_konkurssi_only`, `ofs_drop_2021_22`) fails both the workout-channel call and its own component band.
Not semantics: Every figure is a literal 24-month discounted cash recovery rate or recovery deduction in `% of Pool EAD` (`pp`) from exact credit recovery accounting (`Gross_Book_Potential - C1 - C2 - C3`). Zero artificial scoring weights exist anywhere.
Not rule application: Distressed-Credit Recovery Valuation Standard SKO-2027-03 states only the valuation definitions (channel hurdles at `35%` External Sale and `58%` Internal Legal, 24-month exponential present-value discount factor at `0.5%` per month, total shortfall `sum(max(0, 58 - Net_Recovery_Pct_p))`, active pool scope, and CSV/XLSX filing columns) while prescribing zero lien classification heuristic, insolvency stay rule, or recency half-life.
Estimand: Projected 2027 24-month net discounted cash recovery rate (`% of Pool EAD`) for each of Savo-Karjala Osuusluotto's seven Finnish regional distressed-credit pools (`Net_Recovery_Pct_p = Gross_Book_Potential_p - C1_p - C2_p - C3_p`), designated against `[35%, 58%]` (`External Sale`, `Hybrid Agency`, `Internal Legal`).
No decoy: No shipped document endorses a wrong workout slate, recommends a flawed shortcut, or plants a defect; every delinquent account, collateral pledge, employer registry filing, and district-court remittance reflects one credit-consistent Finnish banking portfolio.
No replay: No pool's 2027 net discounted cash recovery rate copies a historical book recovery ratio; every figure combines cross-collateral co-obligor lien inheritance, linked employer-insolvency garnishment survival, and recency-weighted post-reform court enforcement discounting.
Pinned: Across 18 blind specification variants and all 216 Cartesian combinations (`6 S1 x 6 S2 x 6 S3`) spanning parametric and nonparametric estimators (S1: pool-stratum mean, median, trimmed mean, pooled category mean, Huber robust, unweighted pool mean; S2: pool-stratum mean, median, trimmed mean, pooled employer-status mean, Huber robust, unweighted pool mean; S3: EWMA half-life 4/6/8 months, recent 12m/18m averages, weighted 24m local-linear trend), every single combination (`216/216`) files the exact same 7-pool workout channel call AND exact same 7-pool recovery ranking (`0/216` tier flips, `0/216` rank swaps) alongside `0/6` stream perturbation flips, while every rival shortcut fails native-unit 2025-2026 falsification F1-F3 by `7.8x` to `24.3x`.
Run forecast: Runs are expected to lose R2 via method shortcut (using flat portfolio collateral haircuts or same-borrower liens alone without tracing co-obligor pledges pushing `KUOP-SAVO` out of External Sale), R3 via dismissed own evidence / method shortcut (ignoring linked employer `Y-tunnus` insolvency filings or omitting `SANEERAUS` court restructurings pushing `JOEN-KARJ` out of External Sale), R4 via method shortcut (extrapolating 6-year pooled court speeds or dropping only 2021-2022 pushing `TAMP-PIRK` out of External Sale), and R5-R8 via unfinished chain across all seven pools and recovery shortfall totals.
Strategy label: WORKS IN FORM (six-table Finnish cooperative-bank distressed-credit recovery audit validated on 2025-2026 liquidated pool haircuts, 2026 payroll-garnishment audits, and Q2-Q3 2026 closed district-court enforcement velocities)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`what`, `who`, `when`) opening three distinct External Sale pools (`KUOP-SAVO`, `JOEN-KARJ`, `TAMP-PIRK`), with 7 distinct wrong workout calls across the lattice and all 5 open pools missed by both direct and reflex routes.
Lesson: A model learns to inherit senior collateral encumbrances across linked co-obligor master facilities sharing pledged assets, trace payroll-garnishment default exposure through linked employer `Y-tunnus` bankruptcy and restructuring dockets, and weight post-reform court enforcement remittance velocity by recency rather than pooling across pre-reform regimes; all three skeleton lessons (`inherited_attribute_from_other_unit`, `exposure_seen_only_in_linked_record`, `recency_weighted_training_turnover`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2026 Savo-Karjala Osuusluotto six-table account, collateral-lien, employer-insolvency, court-remittance, audit, and credit-pool mesh | assembly-reconciliation | Active credit-pool register & pool/court crosswalk | exact control totals | method shortcut: leaves legacy `SK-P` / `KO-0` codes, mixed dates, or `DRAFT_2026` pool rows unfiltered | - | Step-by-Step |
| R2 | Kuopio North Savo (`KUOP-SAVO`) Cross-Collateralized Co-Obligor Lien Haircut (`C1 = 39.20%`) tracing shared `pledged_asset_id` senior liens | decomposition-attribution | Active pool EADs + 2024-2025 liquidations + 18-variant battery | 33.74 to 40.65% | method shortcut (L02, L09, L10): applies flat collateral haircuts or same-borrower liens alone without co-obligor links pushing KUOP-SAVO above 35% | R1 | Component 1 |
| R3 | Joensuu North Karelia (`JOEN-KARJ`) Linked Employer-Insolvency Garnishment Loss (`C2 = 31.05%`) spanning `KONKURSSI` and `SANEERAUS` employers | modeling | Active pool `employer_ytunnus` links + 2025-2026 garnishments + 18-variant battery | 29.55 to 31.49% | dismissed own evidence (N03, L21, N12): uses origination employment or omits `SANEERAUS` court restructurings pushing JOEN-KARJ above 35% | R1 | Component 2 |
| R4 | Tampere Pirkanmaa (`TAMP-PIRK`) Recency-Weighted Post-Reform Court Velocity Discount (`C3 = 45.18%`) over 24-month discounted recovery horizon | modeling | 70-month district-court docket series + 24m PV formula + 18-variant battery | 40.86 to 52.08% | method shortcut (L34, L39, N31): extrapolates 6-year pooled velocity or drops only 2021-2022 pushing TAMP-PIRK above 35% | R1 | Component 3 |
| R5 | Native-Unit 2025-2026 Liquidation, Garnishment & Court-Velocity Falsification (`F1` haircut RMSE `1.34 pp`, `F2` garnishment RMSE `0.65 pp`, `F3` velocity RMSE `1.48 per 1000/mo`; composite `1.00x` vs rivals `7.8x-24.3x`) | validation | 2025-2026 liquidated pools, 2026 garnishment audits, Q2-Q3 2026 closed court velocity | 0.0 to 1.8x composite | self-confirming check (L28): evaluates only multi-year pooled averages | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Pool Projected 2027 24-Month Net Discounted Cash Recovery Rates (`KOUV-KYMI 74.42%`, `VAAS-POHJ 65.39%`, `PORI-SATA 51.45%`, `JYVA-KESK 39.70%`, `TAMP-PIRK 30.24%`, `JOEN-KARJ 21.07%`, `KUOP-SAVO 10.73%`) | synthesis | Exact recovery balance `Gross_Book_Potential - C1 - C2 - C3` + 18-variant battery | per-pool bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 pools | R2, R3, R4, R5 | Ask 1 |
| R7 | Channel & Portfolio Recovery Totals (External Sale Mean `20.68%`, Internal Legal Mean `69.90%`, Portfolio Mean Recovery `41.86%`, Total Recovery Shortfall Below 58% Hurdle `136.81 pp`) | synthesis | All 7 pools + 18-variant battery | Sale 17.86-22.96; Legal 69.51-70.10; Port 40.18-42.95; Shortfall 129.10-148.40 | unfinished chain (L11, L32, L63): severely understates recovery shortfall | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Distressed-Credit Pool Workout-Channel Allocation Table (Internal Legal `>= 58%`: `KOUV-KYMI`, `VAAS-POHJ`; Hybrid Agency `35% to < 58%`: `PORI-SATA`, `JYVA-KESK`; External Sale `< 35%`: `TAMP-PIRK`, `JOEN-KARJ`, `KUOP-SAVO`) | synthesis | Valuation hurdles (`35%`, `58%`) | exact channel set & descending recovery rank | unfinished chain (L11, L32, L63): places all 7 pools into Hybrid/Internal Legal on reflex and direct routes | R6, R7 | Recommendation |

Carry-forward: 7 of 9 non-ECF ask figures (78%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_kuop_lien_haircut_pct` (`39.20%`), S2 owns `C2_joen_insolvency_loss_pct` (`31.05%`), and S3 owns `C3_tamp_velocity_discount_pct` (`45.18%`).

## Hidden factor record

No hidden factor: every mechanism (cross-collateralized co-obligor senior lien inheritance across linked master facilities, payroll-garnishment priority loss from linked employer `KONKURSSI` bankruptcy and `SANEERAUS` court restructuring filings, and post-reform district-court enforcement remittance velocity drift) spans all seven Savo-Karjala Osuusluotto Finnish regional distressed-credit pools as standard credit-workout analytics.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table account/lien/employer/court/audit/pool conformance | Missed | Right | Right |
| R2 Kuopio North Savo co-obligor collateral lien haircut (C1, S1) | Missed | Missed | Right |
| R3 Joensuu North Karelia linked employer-insolvency loss (C2, S2) | Missed | Missed | Right |
| R4 Tampere Pirkanmaa recency-weighted court velocity discount (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2025-2026 liquidation/garnishment/court falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-pool projected 2027 24-month net discounted cash recovery rates | Missed | Missed | Right |
| R7 External-Sale/Internal-Legal means, portfolio mean, and recovery shortfall | Missed | Missed | Right |
| R8 2027 distressed-credit pool workout-channel allocation table | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Shared co-obligor loans carry senior liens on pledged assets in Kuopio North Savo, requiring cross-facility pledged-asset tracing; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.2 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 42/46/42 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task12/generator/core.py` (Seed 1237, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| JOEN-KARJ | 35/58 | 21.07 | 1.17 | 53.70 | 86.20 | 53.70 | S2 |
| JYVA-KESK | 35/58 | 39.70 | 1.75 | 61.21 | 97.00 | 61.21 | forced |
| KOUV-KYMI | 35/58 | 74.42 | 0.375 | 70.73 | 98.00 | 70.73 | forced |
| KUOP-SAVO | 35/58 | 10.73 | 4.30 | 48.35 | 81.50 | 48.35 | S1 |
| PORI-SATA | 35/58 | 51.45 | 0.731 | 64.57 | 98.00 | 64.57 | forced |
| TAMP-PIRK | 35/58 | 30.24 | 5.03 | 55.96 | 98.00 | 55.96 | S3 |
| VAAS-POHJ | 35/58 | 65.39 | 0.264 | 63.15 | 91.50 | 63.15 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_kuop_lien_haircut_pct | components | no | 39.2 | 33.74 to 40.65 | moves | - | - | lost |
| C2_joen_insolvency_loss_pct | components | no | 31.05 | 29.55 to 31.49 | - | moves | - | lost |
| C3_tamp_velocity_discount_pct | components | no | 45.18 | 40.86 to 52.08 | - | - | moves | lost |
| A_KUOP_SAVO | asks | no | 10.73 | 9.159 to 16.21 | flips | - | - | lost |
| A_JOEN_KARJ | asks | no | 21.07 | 20.15 to 22.66 | moves | flips | moves | lost |
| A_TAMP_PIRK | asks | no | 30.24 | 23.34 to 34.55 | - | flips | flips | lost |
| A_JYVA_KESK | asks | no | 39.7 | 37.31 to 41.16 | moves | moves | moves | lost |
| A_PORI_SATA | asks | no | 51.45 | 50.41 to 52.25 | moves | moves | moves | lost |
| A_VAAS_POHJ | asks | no | 65.39 | 65.05 to 65.77 | moves | moves | moves | lost |
| A_KOUV_KYMI | asks | no | 74.42 | 73.94 to 74.58 | moves | moves | moves | lost |
| A_sale_group_mean_pct | asks | no | 20.68 | 17.86 to 22.96 | moves | moves | moves | lost |
| A_legal_group_mean_pct | asks | no | 69.9 | 69.51 to 70.1 | moves | moves | moves | lost |
| A_portfolio_mean_recovery_pct | asks | yes | 41.86 | 40.18 to 42.95 | moves | moves | moves | lost |
| A_total_recovery_shortfall_pp | asks | yes | 136.8 | 129.1 to 148.4 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 27 | 42 |
| S2 lost alone | wrong | 32 | 46 |
| S3 lost alone | wrong | 27 | 42 |
| S1 fixed alone | wrong | 16 | 27 |
| S2 fixed alone | wrong | 16 | 27 |
| S3 fixed alone | wrong | 20 | 31 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 16 | 27 |
| generous run route | wrong | 9 | 15 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task12`

Unobserved part: Three unrecorded 2027 distressed-pool cash recovery losses: (1) cross-collateralized co-obligor senior lien encumbrance inherited through shared pledged assets, (2) payroll-garnishment priority loss from linked employer bankruptcy and restructuring dockets, and (3) forward post-reform district-court enforcement velocity slowing 24-month discounted recovery.
Instruments: `delinquent_account_ledger_2021_2026.csv` linked to `collateral_lien_registry_2024_2026.csv` traces cross-collateral senior liens (`direct` files `KUOP-SAVO 81.5%`, `reflex_flat` files `48.35%`, `ofs_same_borrower_only` misses both call and C1); `delinquent_account_ledger_2021_2026.csv` joined on `employer_ytunnus` to `employer_insolvency_docket_2025_2026.csv` captures `KONKURSSI` and `SANEERAUS` losses (`direct` files `JOEN-KARJ 86.2%`, `reflex_flat` files `53.70%`, `ofs_konkurssi_only` misses both call and C2); `enforcement_remittance_ledger_2021_2026.csv` tracks 70 monthly court velocity cohorts (`direct` files `TAMP-PIRK 98.0%`, `reflex_pooled_6yr` files `55.96%`, `ofs_drop_2021_22` misses both call and C3).
Referee: None (no shipped file observes projected 2027 24-month net discounted cash recovery rates); forcing rests on three native-unit 2025-2026 falsification diagnostics (`observes_target: False`): F1 liquidated pool haircut RMSE (`1.34 pp`), F2 payroll-garnishment loss RMSE (`0.65 pp`), and F3 Q2-Q3 2026 closed court velocity RMSE (`1.48 per 1000/mo`).
Strongest standard route: Flat portfolio collateral haircut (`S1`) + baseline payroll garnishment rate (`S2`) + 6-year 2021-2026 pooled district-court enforcement speed (`S3`) places zero pools into External Sale (`48.35%` to `70.73%`), missing all five open pools (all three External Sale and both Hybrid Agency pools).
Said out loud: (S1) Shared co-obligor master-facility senior liens absorb first liquidation proceeds across linked accounts in D1+D2+D6, leaving 4 steps (harmonize legacy `SK-P` codes and filter active pools, link distressed accounts via `facility_group_id` and `pledged_asset_id` to detect co-obligor senior liens, estimate three-category liquidation haircuts from 2024-2025 liquidated accounts, and aggregate EAD-weighted pool haircuts validated on F1); (S2) Linked employer bankruptcies and court restructurings wipe out projected payroll-garnishment flows in D1+D3+D4, leaving 4 steps (harmonize legacy codes and join active accounts on `employer_ytunnus` to PRH insolvency dockets, classify `SOLVENT`, `KONKURSSI`, and `SANEERAUS` exposures, estimate empirical garnishment loss rates from 2025-2026 remittance actuals, and compute EAD-weighted pool garnishment loss validated on F2); (S3) Post-reform urban district-court docket backlogs slow remittance velocity well below 6-year averages in D5+D4+D6, leaving 4 steps (harmonize legacy `KO-0` court codes across 22,000+ remittance records, compute 70 monthly court enforcement hazard rates 2021-01 to 2026-10, fit recency-weighted post-reform enforcement velocity per district, and compute 24-month discounted PV recovery shortfalls validated on F3).
Worth: S1 worth `26.7 pp` on `KUOP-SAVO` (`6.2x` family spread `4.30`); S2 worth `25.7 pp` on `JOEN-KARJ` (`21.9x` family spread `1.17`); S3 worth `19.6 pp` on `TAMP-PIRK` (`3.9x` family spread `5.03`).
Regimes: S1 opens `KUOP-SAVO` downward into External Sale (`< 35%`); S2 opens `JOEN-KARJ` downward into External Sale (`< 35%`); S3 opens `TAMP-PIRK` downward into External Sale (`< 35%`); over-corrections collapse `VAAS-POHJ` and `KOUV-KYMI` below Internal Legal (`< 58%`) and push the portfolio into External Sale.
Sharp: S1 direct/flat/same-borrower-only fails liquidated haircut RMSE (F1), owns `C1_kuop_lien_haircut_pct`; S2 direct/flat/konkurssi-only fails garnishment loss RMSE (F2), owns `C2_joen_insolvency_loss_pct`; S3 direct/6yr-pooled/drop-2021-22 fails Q2-Q3 2026 closed court velocity RMSE (F3), owns `C3_tamp_velocity_discount_pct`.
Earns: Single stump lost alone earns `27/32/27` house and `42/46/42` v4-ECF (all `<= 50`); two stumps lost earns `16/16/20` house and `27/27/31` v4-ECF (all `<= 35`); reflex, rigorous, generous, and hedge earn `9` house and `15` v4-ECF (`0` silent figures); cutoff earns `16` house / `27` v4-ECF.

## Stump factorial

Reflex route: Cleans all Layer 1 account, collateral, employer, and court feeds (resolving legacy `SK-P`/`KO-0` codes, pre-cutover European dates, and `DRAFT_2026` pool rows), then applies flat portfolio collateral haircuts (`S1`), pooled baseline garnishment loss (`S2`), and 6-year 2021-2026 pooled court velocity (`S3`); assigns zero pools to External Sale (`48.35%` to `70.73%`) and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Cross-collateralized co-obligor senior lien waterfall inheritance | stump | Zero haircut, flat portfolio haircut, or same-borrower liens alone | L02, L09, L10 | KUOP-SAVO jumps 10.73% -> 37.47% (Sale -> Hybrid), JYVA/PORI flip; 42/100 v4-ECF | Only C1 rescued; all 5 open pools still wrong (27/100 v4-ECF) | no |
| S2 Linked employer bankruptcy (`KONKURSSI`) & restructuring (`SANEERAUS`) garnishment loss | stump | Zero loss, baseline rate, or `KONKURSSI` bankruptcy alone | N03, L21, N12 | JOEN-KARJ jumps 21.07% -> 46.75% (Sale -> Hybrid), TAMP/JYVA/PORI flip; 46/100 v4-ECF | Only C2 rescued; all 5 open pools still wrong (27/100 v4-ECF) | no |
| S3 Recency-weighted post-reform district-court enforcement velocity | stump | Instant recovery, 6-year pooled velocity, or unweighted 2023-2026 mean | L34, L39, N31 | TAMP-PIRK jumps 30.24% -> 49.81% (Sale -> Hybrid), JYVA/PORI flip; 42/100 v4-ECF | Only C3 rescued; all 5 open pools still wrong (31/100 v4-ECF) | no |
| R1 Six-table Savo-Karjala Layer 1 code/date/version conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct External Sale pools with 7 distinct wrong workout calls across the lattice and all 5 open pools missed by both direct and reflex routes).

## Open members

| Member | Golden recovery | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| KUOP-SAVO | 10.73% below 35% External Sale | 4.30 | 48.35% (wrong: Hybrid Agency) | 81.50% (wrong: Internal Legal) | S1 |
| JOEN-KARJ | 21.07% below 35% External Sale | 1.17 | 53.70% (wrong: Hybrid Agency) | 86.20% (wrong: Internal Legal) | S2 |
| TAMP-PIRK | 30.24% below 35% External Sale | 5.03 | 55.96% (wrong: Hybrid Agency) | 98.00% (wrong: Internal Legal) | S3 |
| JYVA-KESK | 39.70% Hybrid (35-58%) | 1.75 | 61.21% (wrong: Internal Legal) | 97.00% (wrong: Internal Legal) | forced |
| PORI-SATA | 51.45% Hybrid (35-58%) | 0.731 | 64.57% (wrong: Internal Legal) | 98.00% (wrong: Internal Legal) | forced |
| VAAS-POHJ | 65.39% above 58% Internal Legal | 0.264 | 63.15% (Internal Legal, outside band) | 91.50% (Internal Legal, outside band) | forced |
| KOUV-KYMI | 74.42% above 58% Internal Legal | 0.375 | 70.73% (Internal Legal, outside band) | 98.00% (Internal Legal, outside band) | forced |

Direct route: Uses gross contractual book recovery potential with zero collateral lien haircuts, zero employer-insolvency garnishment losses, and zero court enforcement velocity discounting; assigns all seven pools to Internal Legal between `81.50%` and `98.00%`, missing every External Sale and Hybrid Agency pool.

## Data provenance

Source: Generated synthetically from a deterministic Finnish cooperative-bank distressed-credit recovery simulator (`ag_task12/generator/core.py` and `pack.py`, Seed 1237).
Behaves like the real thing: Simulates seven Savo-Karjala Osuusluotto Finnish regional distressed-credit pools across 2021-2026 with `25,200+` delinquent loan account & monthly delinquency history rows (`D1`), `22,000+` monthly district-court enforcement docket and remittance records spanning 70 monthly cohorts (`D5`), master-facility collateral lien schedules and 2024-2025 liquidated-loan haircut actuals (`D2`), Finnish `Y-tunnus` employer-insolvency dockets and 2025-2026 payroll-garnishment remittance actuals (`D3`), three native-unit 2025-2026 audit files (`F1..F3`), and active 7-pool master registers (`D6`). Heterogeneous counts per pool, smooth logistic post-2024 reform velocity drift, zero synthetic helper columns, and realistic stochastic recovery variance (`R2` strictly `< 0.96`).
Genuine patterns: (1) Heavy cross-collateralized co-obligor senior lien encumbrance in `KUOP-SAVO` (`58%` of active pool accounts sharing pledged assets with a senior co-obligor facility) validated on 2025-2026 liquidated pool haircuts (`F1`); (2) Concentrated regional forestry/sawmill employer `KONKURSSI` (`38%`) and `SANEERAUS` (`44%`) filings in `JOEN-KARJ` wiping out payroll-garnishment priority validated on 2026 payroll-garnishment audits (`F2`); (3) Steep post-2024 statutory reform backlog in urban Pirkanmaa (`TAMP-PIRK`, monthly enforcement velocity falling from `0.056` to `0.009`) validated on Q2-Q3 2026 closed district-court velocity audits (`F3`).
Problems by process: Legacy pre-2024 credit pool codes (`SK-P1`..`SK-P7`) and district court IDs (`KO-01`..`KO-07`) across pre-2024 rows of account, collateral, garnishment, and enforcement feeds; pre-cutover European `DD-MM-YYYY` dates alongside post-cutover ISO `YYYY-MM-DD` dates; superseded `DRAFT_2026` rows in `regional_credit_pool_master.xlsx` (`register_status = ACTIVE`).
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 5 formats (CSV, TSV, JSON, XLSX, PDF) across 7 Finnish regional credit pools, 25,200+ delinquent account ledger rows, 22,000+ district-court remittance rows, 1,266 liquidated collateral records, and 1,252 payroll garnishment remittance records.

## Template check

Chain signature: assembly-reconciliation -> decomposition-attribution -> modeling -> validation -> synthesis
Question form: what (asks what 24-month net discounted cash recovery rate Savo-Karjala Osuusluotto should book across its distressed-credit pools for 2027 and how each pool should be assigned across internal legal workout, hybrid agency placement, and external debt sale)
Nearest build: `guard.py check` returns 0 BLOCK; Finnish cooperative-bank distressed-credit recovery valuation combining cross-collateralized co-obligor lien waterfall inheritance, linked `Y-tunnus` employer insolvency garnishment priority loss, and recency-weighted district-court velocity drift delivered as CSV + Excel workbook (`csv+xlsx`), completely distinct in domain, lessons, answer shape (`10` reconciled-table), and weight (`synthesis`) from all prior builds.

## Frontier check

Precedents: R2 uses L02, L09, L10; R3 uses N03, L21, N12; R4 uses L34, L39, N31; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Direct gross book, flat portfolio haircut, and same-borrower-only lien checks fail 2025-2026 liquidated pool haircut RMSE (F1); zero loss, baseline garnishment rate, and `KONKURSSI`-only checks omitting `SANEERAUS` fail 2026 payroll-garnishment loss RMSE (F2); instantaneous recovery, 6-year pooled velocity, and dropping only 2021-2022 fail Q2-Q3 2026 closed court velocity RMSE (F3).
Assumption made false: Standalone borrower lien flags representing full collateral encumbrance, origination employment or bankruptcy-only scans capturing payroll-garnishment risk, and 6-year pooled enforcement averages reflecting post-reform court speed are waved through by standard workout reviews; D1..D6 refute all three simultaneously.
Forcing: Valuation channel hurdles at `35%` (External Sale) and `58%` (Internal Legal); every honest variant (`18/18`, all `216/216` Cartesian combinations, and all `6/6` stream perturbations) holds the exact 7-pool channel call AND exact 7-pool ranking (`0/216` tier flips, `0/216` rank swaps) with zero straddling bands (minimum margin `4.70 pp` on `JYVA-KESK`), while every open pool's stump worth is `3.9x` to `21.9x` its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`inherited_attribute_from_other_unit`, `exposure_seen_only_in_linked_record`, `recency_weighted_training_turnover`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_kuop_lien_haircut_pct` (`39.20%`, prompt asks for Kuopio North Savo's collateral lien haircut, D1+D2+D6, 4 steps left once named); (2) S2 owns `C2_joen_insolvency_loss_pct` (`31.05%`, prompt asks for Joensuu North Karelia's employer-insolvency garnishment loss, D1+D3+D4, 4 steps left); (3) S3 owns `C3_tamp_velocity_discount_pct` (`45.18%`, prompt asks for Tampere Pirkanmaa's court-velocity discount, D5+D4+D6, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns `42/46/42` v4-ECF; drop any pair earns `27/27/31` v4-ECF; drop all three earns `15` v4-ECF.
Run routes: `generous` puts all 7 pools in Internal Legal (`81.5%-98.0%`, `15` v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) puts zero pools in External Sale (`15` v4-ECF); `cutoff` pushes all 7 pools below 1% into External Sale (`27` v4-ECF).
Validation handles: No shipped file observes projected 2027 24-month net discounted cash recovery rates; forcing rests on F1-F3 (`observes_target: False`).
Forward window: 2027 24-month workout horizon projects net discounted cash recoveries beyond 2021-2026 historical liquidation, garnishment, and district-court enforcement records.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net 2027 24-month discounted recovery balance | Exact `Gross_Book_Potential - C1 - C2 - C3` (% of Pool EAD) vs omitting collateral haircut, garnishment loss, or velocity discount | Full balance `Gross_Book_Potential - C1 - C2 - C3` | Recovery Valuation Standard SKO-2027-03 Sec 1.2 |
| SF2 | Cross-collateralized co-obligor collateral haircut estimator | Stratum mean, median, trimmed mean, pooled category mean, Huber robust, unweighted pool average | EAD-weighted 3-state pool-stratum mean (all 6 in battery) | `same call` (all inside `33.74-40.65%` C1 band) |
| SF3 | Linked employer-insolvency garnishment loss estimator | Stratum mean, median, trimmed mean, pooled employer-status mean, Huber robust, unweighted pool average | EAD-weighted 3-state pool-stratum mean times garnishment share (all 6 in battery) | `same call` (all inside `29.55-31.49%` C2 band) |
| SF4 | Post-reform court enforcement velocity estimator | EWMA half-life 4/6/8 months, recent 12m/18m averages, weighted 24m local-linear trend | EWMA half-life 6 months over 70 monthly cohorts (all 6 in battery) | `same call` (all inside `40.86-52.08%` C3 band) |
| SF5 | 24-month discounted present-value enforcement shortfall formula | `court_share_pct * (1 - (v / (v + r)) * (1 - exp(-24 * (v + r))))` with `r = 0.005`/month | Exact continuous-hazard 24m PV formula | Recovery Valuation Standard SKO-2027-03 Sec 1.2(c) |
| SF6 | Legacy pool and district-court identifier crosswalk | Resolve pre-2024 `SK-P1`..`SK-P7` and `KO-01`..`KO-07` via `Pool_Court_Crosswalk` | Canonical pool and court codes | Core Banking Migration Note 2024 & Crosswalk tab |
| SF7 | Superseded pool register version hygiene | Retain `register_status = ACTIVE` in `regional_credit_pool_master.xlsx` | Active 2027 pools only | Recovery Valuation Standard SKO-2027-03 Sec 1.1 |
| SF8 | Date format harmonization | Parse pre-cutover `DD-MM-YYYY` and post-cutover `YYYY-MM-DD` strings uniformly | ISO calendar dates | Standard parsing |
| SF9 | Channel hurdles, recovery shortfall & rank order | External Sale `< 35%`, Hybrid Agency `35% to < 58%`, Internal Legal `>= 58%`; shortfall `sum(max(0, 58 - Net_Recovery_Pct))`; descending net recovery rank | Exact valuation definitions | Recovery Valuation Standard SKO-2027-03 Sec 1.3 (`same call`, 0 straddling, `216/216` combos hold tier & rank) |
| SF10 | Unweighted group & portfolio means | Unweighted arithmetic means across pools within each channel and across all 7 active pools | Exact unweighted means | Recovery Valuation Standard SKO-2027-03 Sec 2.1 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Workout-channel valuation hurdles | `< 35%` External Sale, `35% to < 58%` Hybrid Agency, `>= 58%` Internal Legal | `SKO_Recovery_Valuation_Standard_2027.pdf` |
| 24-month PV discount rate & net recovery balance | `r = 0.5%`/month (`0.005`), `Net_Recovery = Gross_Book - C1 - C2 - C3`, `Shortfall = sum(max(0, 58 - Net_Recovery))` | `SKO_Recovery_Valuation_Standard_2027.pdf` |
| Active pool EADs, gross book recovery potentials, garnishment base shares & court enforcement shares | Active 7 Finnish regional distressed-credit pools | `regional_credit_pool_master.xlsx` (`ACTIVE`) |
| Cross-collateralized co-obligor lien haircuts (`C1`) | Estimated blindly from D1 + D2 + D6 (validated on 2025-2026 liquidated pools F1) | `delinquent_account_ledger_2021_2026.csv` + `collateral_lien_registry_2024_2026.csv` |
| Linked employer-insolvency garnishment losses (`C2`) | Estimated blindly from D1 + D3 + D6 (validated on 2026 garnishment audit F2) | `delinquent_account_ledger_2021_2026.csv` + `employer_insolvency_docket_2025_2026.csv` |
| Post-reform court velocity discount (`C3`) | Estimated blindly from D5 + D6 (validated on Q2-Q3 2026 closed court velocity F3) | `enforcement_remittance_ledger_2021_2026.csv` |

Variant battery: 18 variants and 216 Cartesian combinations run across S1 (6 lien haircut estimators), S2 (6 employer-insolvency loss estimators), and S3 (6 recency-weighted court velocity estimators) plus 6 stream perturbations; every variant files the exact same 7-pool channel call AND exact 7-pool ranking with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Savo-Karjala Osuusluotto Finnish regional distressed-credit pools (`KUOP-SAVO`, `JOEN-KARJ`, `TAMP-PIRK`, `JYVA-KESK`, `PORI-SATA`, `VAAS-POHJ`, `KOUV-KYMI`). |
| 2 | Outcome unit: projected 2027 24-month net discounted cash recovery rate in literal `% of Pool EAD` (percentage points, `pp`). |
| 3 | Time window: 2021-2026 historical account, collateral, employer-insolvency, and district-court remittance records as of `2026-10-31`, projected across the 2027 24-month recovery horizon. |
| 4 | Recovery balance identity: `Net_Recovery_Pct_p = Gross_Book_Potential_p - C1_p - C2_p - C3_p`. |
| 5 | Co-obligor collateral haircut `C1`: EAD-weighted liquidation haircut across clean, same-borrower senior-lien, and co-obligor cross-collateralized senior-lien accounts. |
| 6 | Linked employer-insolvency loss `C2`: EAD-weighted payroll-garnishment priority loss across `SOLVENT`, `KONKURSSI`, and `SANEERAUS` employers times pool garnishment base share. |
| 7 | Court enforcement velocity discount `C3`: 24-month continuous-hazard discounted PV shortfall (`r = 0.005`/month) from recency-weighted district-court velocity times pool court-enforcement share. |
| 8 | Critical component C1: `C1_kuop_lien_haircut_pct` (`39.20%`), Kuopio North Savo collateral lien haircut. |
| 9 | Critical component C2: `C2_joen_insolvency_loss_pct` (`31.05%`), Joensuu North Karelia employer-insolvency garnishment loss. |
| 10 | Critical component C3: `C3_tamp_velocity_discount_pct` (`45.18%`), Tampere Pirkanmaa court-velocity discount. |
| 11 | Workout channels: External Sale `< 35%`, Hybrid Agency `35% to < 58%`, Internal Legal `>= 58%`. |
| 12 | Pool ordering: descending projected 2027 net discounted cash recovery rate (`KOUV-KYMI`, `VAAS-POHJ`, `PORI-SATA`, `JYVA-KESK`, `TAMP-PIRK`, `JOEN-KARJ`, `KUOP-SAVO`). |
| 13 | Channel & portfolio totals: External Sale unweighted mean (`20.68%`), Internal Legal unweighted mean (`69.90%`), full-portfolio unweighted mean (`41.86%`), total shortfall below `58%` (`136.81 pp`). |
| 14 | Uncertainty ranges: cross-specification min-max envelopes across the 18-variant / 216-combination Cartesian battery (zero straddling bands, zero rank swaps). |
| 15 | Crosswalk resolution: map legacy pre-2024 `SK-P1`..`SK-P7` and `KO-01`..`KO-07` via `Pool_Court_Crosswalk`. |
| 16 | Version filtering: retain `register_status = ACTIVE` in `regional_credit_pool_master.xlsx`. |
| 17 | Date normalization: parse pre-cutover `DD-MM-YYYY` and post-cutover `YYYY-MM-DD` strings uniformly across all operational CSVs. |
| 18 | Distractor exclusion: branch ATM cash servicing logs, member shareholder meeting records, and headquarters IT software licenses sit outside distressed-credit recovery valuation. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind parametric or nonparametric estimator passing F1-F3 lands inside the 18-variant / 216-combination bands and files the exact same 7-pool channel call and ranking. |
| 21 | Deliverables: `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx`. |
| 22 | Display rounding: 2-decimal `%` / `pp` in CSV and workbook tables (never dictated in `prompt.txt`). |

## Literal reader

A reader following Distressed-Credit Recovery Valuation Standard SKO-2027-03 literally computes each of Savo-Karjala Osuusluotto's seven Finnish regional distressed-credit pools' projected 2027 24-month net discounted cash recovery rate as `Gross_Book_Potential - C1 - C2 - C3` across the six interlinked production datasets, classifies every pool against `[35%, 58%]`, reports Kuopio North Savo's collateral lien haircut, Joensuu North Karelia's employer-insolvency garnishment loss, Tampere Pirkanmaa's court-velocity discount, External Sale and Internal Legal group averages, portfolio mean recovery, and total recovery shortfall against the internal-legal hurdle, and delivers the CSV review and linked Excel recovery model workbook. Because zero artificial scoring weights or analytical estimator names appear in any filed document, the literal reader must discover and solve S1, S2, and S3 from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking what 24-month net discounted cash recovery rate Savo-Karjala Osuusluotto should book across its distressed-credit pools for 2027 and how each pool should be assigned across internal legal workout, hybrid agency placement, and external debt sale, and (2) the CSV recovery review and linked Excel workbook covering each pool's projected net recovery rate, workout channel, External Sale and Internal Legal group averages, portfolio mean recovery, and total recovery shortfall against the internal-legal hurdle, plus Kuopio North Savo's collateral lien haircut, Joensuu North Karelia's employer-insolvency garnishment loss, and Tampere Pirkanmaa's court-velocity discount. Never add rounding rules, attached filenames, pool counts, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Savo-Karjala Osuusluotto (Finland, EUR / % EAD, `Europe/Helsinki`), 7 distressed-credit pools (`KUOP-SAVO`, `JOEN-KARJ`, `TAMP-PIRK`, `JYVA-KESK`, `PORI-SATA`, `VAAS-POHJ`, `KOUV-KYMI`), extract as-of `2026-10-31`, 2027 24-month workout horizon, exact `core.py` Seed 1237 arrays (`TIER_LINES=[35.0, 58.0]`, `r=0.005`/mo).
Frozen: All `core.py` generating parameters, Seed 1237 arrays, blind estimators, 18-variant / 216-combination Cartesian battery, falsification F1-F3, and `figures.json` targets (`KOUV-KYMI 74.42%`, `VAAS-POHJ 65.39%`, `PORI-SATA 51.45%`, `JYVA-KESK 39.70%`, `TAMP-PIRK 30.24%`, `JOEN-KARJ 21.07%`, `KUOP-SAVO 10.73%`, `C1 39.20%`, `C2 31.05%`, `C3 45.18%`, `Sale Mean 20.68%`, `Legal Mean 69.90%`, `Portfolio Mean 41.86%`, `Shortfall 136.81 pp`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, json, xlsx, pdf}` in `target/`: `SKO_Recovery_Valuation_Standard_2027.pdf`, `Core_Banking_Migration_Note_2024.pdf`, `delinquent_account_ledger_2021_2026.csv` (>25k rows -> CSV #1), `enforcement_remittance_ledger_2021_2026.csv` (>22k rows -> CSV #2), `collateral_lien_registry_2024_2026.csv`, `liquidated_pool_haircut_audit_2025_2026.tsv` (F1), `employer_insolvency_docket_2025_2026.csv`, `payroll_garnishment_audit_2026.csv` (F2), `court_remittance_closeout_audit_2026.csv` (F3), `regional_credit_pool_master.xlsx` (3 tabs: `Credit_Pool_Register` with 7 `ACTIVE` + 4 heterogeneous `DRAFT_2026`, `Pool_Court_Crosswalk`, `District_Court_Directory`), plus 3 unlabelled distractors (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`).
Never filed: Never mention exact true lien severity parameters, employer insolvency loss rates, court velocity shift parameters, or golden pool recovery rates anywhere in `target/` or `prompt.txt`.
Goldens: `savokarjala_recovery_review_2027.csv` + `savokarjala_recovery_model_2027.xlsx` (6-tab live-formula Excel workbook with native charts normalized via `postprocess.normalize_ooxml(..., excel=True)` and verified via LibreOffice Calc).
Free: Authentic Finnish cooperative banking nomenclature, pre-cutover European/ISO dates, Layer 1 operational feeds, distractor contents, and workbook visual styling.

## Tried and rejected

- Initial prototype with independent account EAD draws for S1 and S2 and closer External Sale margins (`23.8%` vs `25.2%`) produced 56/216 Cartesian rank swaps. Unified active distressed accounts so every account links simultaneously to its co-obligor facility (`S1`) and employer `Y-tunnus` (`S2`), separated External Sale margins (`10.73%`, `21.07%`, `30.24%`), and sharpened post-reform Pirkanmaa drift -> `0/216` Cartesian tier flips, `0/216` rank swaps, `0/6` pert flips, `CORE PASS level 5` (`36/36 PASS`), all 3 coded OFS checks missing both call and component.
