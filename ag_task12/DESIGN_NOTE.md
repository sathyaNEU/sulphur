# ag_task12: 2027 Distressed-Credit 24-Month Net Discounted Cash Recovery and Workout Channel Allocation (Savo-Karjala Osuusluotto)

## Draw

Subdomain: Collections & Recovery
Analysis type: Opportunity Sizing & Decision Support
Answer shape: A reconciled table with component schedules and channel designations
Weight: Synthesis and multi-source structural deconvolution (unobserved parcel-level liquidation proceeds inside multi-loan settlement bundles, unobserved worker-level payroll garnishments inside pooled employer batches, and unobserved two-stage district-court backlogs behind total pending dockets); differs from the prior builds by having zero loan-level, worker-level, or case-level outcome tables anywhere in the pack.
Data-native sentence: No shipped file records individual loan auction prices, individual employee garnishment receipts, or individual court case durations, so every regional pool's projected 2027 24-month net discounted cash recovery rate can only be recovered by jointly deconvolving multi-loan settlement bundles against Land Registry bearer mortgage deeds, pooled employer remittance batches against super-priority enforcement dockets, and total district-court pending backlogs against statutory auction-order fee invoices.
People: Mikko Korhonen, Sanna Virtanen, Jari Makinen, Laura Heikkinen, Antti Laine, Kaisa Nieminen

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Nonlinear parcel-level bearer mortgage-deed waterfall inside multi-loan closed workout bundles (S1: KUOP-SAVO) | Pooled closed-bundle averages or linear net-equity OLS `alpha * max(0, V - P_prior)` scale onto active high-encumbrance loans (`N02`, `L07`, `L19`) | `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` joined with `closed_bundle_loan_schedule_2022_2026.csv` and `settlement_bundle_ledger_2022_2026.csv` (high-encumbrance bundle bias 36.84 pp raw / 7.14 pp RMSE linear vs 0.11 pp / 4.31 pp nonlinear waterfall) | none | kept |
| Super-priority `ETUOIK` first-cut clipping inside pooled employer monthly payroll-garnishment batches (S2: JOEN-KARJ) | Historical pooled employer garnishment rates or ordinary-creditor-only pro-rata OLS hold after a 2026 super-priority maintenance/tax surge (`N05`, `L14`, `L27`) | `ulosotto_creditor_docket_2024_2026.csv` joined by `employer_ytunnus` and quarter to `employer_garnishment_batches_2024_2026.csv` (heavy-`ETUOIK` employer-batch bias 67.76% linear / 61.27% pro-rata vs 0.20% super-priority first-cut) | none | kept |
| Two-stage sequential district-court queue stock-flow conservation hiding a Stage-A writ choke behind brisk Stage-B settlements (S3: TAMP-PIRK) | Single-stage recent court settlement velocity (`final_auctions_settled / total_pending_eom`) reflects end-to-end 24-month clearing for newly filed writs (`N11`, `L33`, `L41`) | `court_statutory_fee_ledger_2022_2026.tsv` (`AUCTION_ORDER` 540 EUR count) plus `Court_2021_Baseline_Census` closing `Q_A(t) + Q_B(t) = Q_total(t)` across 406 court-months (TAMP-PIRK Stage A->B transition error 75.75% 5y reflex / 4.43% 12m single-stage vs 2.30% two-stage) | none | kept |
| Legacy numeric pool code and pre-2024 date format migration across ledgers | Routine identifier crosswalk and date normalization (`R01`, `R04`) | `Core_Banking_Migration_Note_2024.pdf` and `regional_credit_pool_master.xlsx` | 2 (reflex) | supporting Layer 1 only |

## Deep reasoning

Task type: Distressed-credit workout valuation and portfolio-channel allocation (Collections & Recovery)
Domain test: Every core calculation is literal European distressed-credit recovery analytics expressed in EUR and % EAD: Finnish Kiinteistorekisteri bearer mortgage deed waterfall clipping (`min(EAD, max(0, alpha_class * V - P_prior)) + u * deficiency`) inside closed multi-loan bundles, Finnish Enforcement Code (Ulosottokaari) super-priority maintenance/tax first-cut garnishment clipping (`max(0, gamma_sector * W - ETUOIK) * Savo/(Savo + OtherOrd)`) inside pooled employer monthly batches, and continuous-time two-stage district-court enforcement PV discounting (`E[exp(-r * T) * 1{T <= 24}]` at `r = 0.005/mo`, `H = 24m`).
Swap: Replacing Finnish credit pools, bearer mortgage deeds, Ulosotto employer batches, and district-court auction orders with retail stores, inventory SKUs, loyalty coupons, and warehouse bays breaks every physical identity: retail stores do not satisfy prior-ranking bearer liens before deficiency claims, employers do not remit statutory maintenance-first wage shares across competing creditors, and statutory 540 EUR auction orders do not conserve two-compartment judicial dockets.
Where the weight sits: Jointly conforming eight operational tables across legacy/canonical codes and mixed date formats, then solving three separate unobserved-process inverse problems (nonlinear 5-parameter bundle deconvolution over 4,200 bundles and 25,122 loans, nonlinear 4-parameter employer-batch deconvolution over 19,040 employer-months and 60,320 debtor dockets, and exact 58-month two-compartment queue stock-flow conservation over 406 court-months and 3,654 statutory fee invoices) and carrying all three outputs into the multiplicative-plus-additive 24-month PV valuation across seven pools.
Layer 1: (1) Legacy numeric pool codes (`SK-P1`..`SK-P7`) and legacy court codes (`KO-01`..`KO-07`) on pre-2024 ledger/bundle/docket records produced by the January 2024 core banking migration; (2) mixed European `DD-MM-YYYY` (pre-2024) and ISO `YYYY-MM-DD` (2024+) date stamps from the same cutover; (3) superseded `DRAFT_2026` rows in `regional_credit_pool_master.xlsx` and semi-annual historical snapshots (`2022-06-30` through `2026-06-30`) in `delinquent_account_ledger_2022_2026.csv` from regular archive retention; (4) three unrelated banking administration files (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`). None decides any result on its own.
Not one thing: The strongest single step is S2 (super-priority `ETUOIK` deconvolution on `JOEN-KARJ`, worth 27.4 pp); a run that nails S2 alone still misses `KUOP-SAVO` (S1, +14.7 pp error flipping External Sale to Hybrid Agency), `TAMP-PIRK` (S3, +8.95 pp error flipping External Sale to Hybrid Agency), C1, C3, portfolio mean recovery, total shortfall, and the workout-channel slate (earning only 33 on v4-ECF rubric / 22 on house rubric).
One-fact test: Telling a solver "Multi-loan settlement bundles clip each parcel's gross auction value by prior bearer deeds before Savo-Karjala collects" rescues at most 1 of 8 results (R2) and still fails both the one-fact shortcut check (because deconvolving asset-class realization factors without nonlinear clipping or prior deeds still misclassifies `KUOP-SAVO`) and leaves `JOEN-KARJ` and `TAMP-PIRK` wrong.
Not semantics: Reading every statutory rule in `SKO_Recovery_Valuation_Standard_2027.pdf` and every code in `Core_Banking_Migration_Note_2024.pdf` verbatim still leaves every hurried route wrong, because no file records loan-level liquidation proceeds, worker-level garnishments, or case-level court stage durations; all three must be structurally deconvolved from aggregate archives.
Not rule application: `SKO_Recovery_Valuation_Standard_2027.pdf` states only the statutory valuation formula (`Coll_Realization_Pct * Court_PV_24m + Garn_PV_24m_Pct`), the continuous monthly discount rate `r = 0.005`, the `H = 24` month horizon, the legal priority order of Finnish mortgage deeds and Ulosotto maintenance claims, and the `52% / 32%` channel hurdles. No filed procedure tells the analyst how to invert multi-loan settlement bundles, invert pooled employer batches, or discover and reconstruct the two-stage district-court queue from statutory fee invoices.
Estimand: `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.1-1.3 and Sec 2.1-2.2 pin the exact population (active distressed accounts as of 2026-10-31 across all seven `ACTIVE` 2027 pools), outcome (24-month net discounted cash recovery rate in `% EAD`), discounting convention (`r = 0.005/mo` continuous, `H = 24` months, zero terminal credit past month 24), channel hurdles (`Internal Legal >= 52.0%`, `Hybrid Agency 32.0% to < 52.0%`, `External Sale < 32.0%`), unweighted portfolio mean, and shortfall below 52.0% (`sum max(0, 52 - Net_Recovery)` in pp).
No decoy: Zero documents carry a wrong answer, draft estimate, or competing recommendation. All 14 files are neutral operational exports or governing standards.
No replay: No result re-derives a published recovery figure; no published valuation exists in the pack.
Pinned: Every graded figure's band comes from the 216-combo Cartesian variant battery (6 S1 loss/weighting/period specs x 6 S2 loss/weighting/period specs x 6 S3 window/estimator specs) with 0/216 tier flips, 0/216 rank swaps, and 0/6 +/-5% to +/-10% perturbation flips; every rival route outside the band is refuted by indirect stratified falsification (`F1`, `F2`, `F3`: golden total error `2.61` vs strongest linear `71.59`, one-fact shortcuts `102.37`, pooled reflex `177.04`).
Run forecast: R2 (`method shortcut` linear net-equity OLS or pool bundle average), R3 (`method shortcut` historical pooled employer rate or competing-creditor OLS without `ETUOIK` first-cut), R4 (`dismissed own evidence` single-stage recent court velocity ignoring `AUCTION_ORDER` fee conservation), R5 (`self-confirming check` global R^2 without stratified high-encumbrance/heavy-ETUOIK/Stage-A->B checks), R6-R8 (`unfinished chain` carrying S1/S2/S3 errors into pool net recoveries, portfolio rollups, and workout channels).
Strategy label: UNTESTED (triple unobserved-process nonlinear deconvolution + two-compartment queue stock-flow conservation)
Depth level: 5 (3 necessary and independent unobserved-process judgments across `what`, `who`, and `when`, producing 7 distinct wrong calls across the factorial lattice and 12 distinct wrong answers over 15 shortcuts).
Lesson: A model learns to invert nonlinear statutory waterfalls (`min`/`max` clipping) from pooled multi-unit settlements and payroll remittances and to reconstruct hidden sequential compartment backlogs via mass conservation on billing-fee transitions when no unit-level outcome table exists. No build on file teaches this triple unobserved-process deconvolution combination.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2026 eight-table Savo-Karjala recovery archive (26,000 ledger rows, 4,900 active Oct-2026 accounts, 40,619 deeds, 4,200 bundles, 25,122 schedule loans, 19,040 employer batches, 60,320 creditor dockets, 406 court-months, 3,654 fee invoices) | Assembly & Reconciliation | `Core_Banking_Migration_Note_2024.pdf` and `regional_credit_pool_master.xlsx` | Exact | Unfinished chain: quick pass drops pre-2024 legacy codes or keeps superseded `DRAFT_2026` rows; careful pass conforms cleanly | - | Step-by-Step |
| R2 | Kuopio North Savo (`KUOP-SAVO`) gross collateral realization rate (`15.79%` EAD) via nonlinear parcel-deed waterfall deconvolution across 4,200 closed bundles | Decomposition & Attribution | Nonlinear least-squares bundle deconvolution + Land Registry prior bearer deeds | `15.61%` to `15.85%` | Method shortcut: linear net-equity OLS (`30.50%`) or pool bundle average (`47.00%`) | R1 | Component 1 |
| R3 | Joensuu North Karelia (`JOEN-KARJ`) 24-month discounted payroll-garnishment recovery (`3.63%` EAD) via nonlinear `ETUOIK` super-priority first-cut deconvolution across 19,040 employer batches | Modeling | Nonlinear employer-batch deconvolution + Oct-2026 Ulosotto creditor docket | `3.59%` to `3.63%` | Method shortcut: competing-creditor OLS without `ETUOIK` first-cut (`31.02%`) or historical pooled employer rate (`31.95%`) | R1 | Component 2 |
| R4 | Tampere Pirkanmaa (`TAMP-PIRK`) 24-month judicial PV realization factor (`25.28%`) via two-stage court stock-flow conservation (`Q_A + Q_B = Q_total`) from 2021 census and `AUCTION_ORDER` fees | Modeling | Continuous-time two-stage hypoexponential PV at `r=0.005/mo`, `H=24m` from exact `Q_A, Q_B` conservation | `23.58%` to `27.00%` | Dismissed own evidence: single-stage recent court settlement velocity (`out / Q_total`, `39.46%` or 5-year `45.32%`) | R1 | Component 3 |
| R5 | Indirect stratified falsification diagnostics (`F1` high-encumbrance bundle bias `0.11 pp`, `F2` heavy-ETUOIK batch bias `0.20%`, `F3` TAMP-PIRK Stage A->B transition error `2.30%`, sum `2.61` vs rigorous `71.59` / reflex `177.04`) | Validation | Out-of-stratum conservation and residual checks across three aggregate files | Exact per route | Self-confirming check: validates only global R^2 or pooled averages without stratified residual tests | R2, R3, R4 | Step-by-Step |
| R6 | Seven-pool projected 2027 24-month net discounted cash recovery schedule (`KOUV-KYMI 65.09%`, `VAAS-POHJ 57.02%`, `PORI-SATA 42.40%`, `JYVA-KESK 38.98%`, `TAMP-PIRK 25.36%`, `JOEN-KARJ 24.15%`, `KUOP-SAVO 21.86%`) | Synthesis | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2 formula (`Coll * Court_PV + Garn_PV`) | `216-combo` bands per pool (max half-width `0.91 pp`) | Unfinished chain: misstates all seven pools and puts `KUOP-SAVO`, `JOEN-KARJ`, `TAMP-PIRK` above `32.0%` | R2, R3, R4 | Ask 1 |
| R7 | Full-portfolio unweighted mean recovery (`39.27%` EAD) and total shortfall below the `52.0%` internal-legal hurdle (`107.24 pp`) | Synthesis | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 2.1 | Mean `38.91%` to `39.55%`; Shortfall `105.30` to `109.40 pp` | Unfinished chain: overstates portfolio mean (`47.17%` reflex / `50.29%` rigorous) and understates shortfall by `40+ pp` | R6 | Ask 2 |
| R8 | 2027 distressed-credit workout-channel mandate: `Internal Legal` (`KOUV-KYMI`, `VAAS-POHJ`), `Hybrid Agency` (`PORI-SATA`, `JYVA-KESK`), `External Sale` (`TAMP-PIRK`, `JOEN-KARJ`, `KUOP-SAVO`) | Synthesis | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.3 (`>=52%`, `32%-<52%`, `<32%`) | Exact (0/216 flips, 0/6 pert flips) | Unfinished chain: puts zero pools in `External Sale` (reflex puts all three open pools in `Hybrid Agency`) | R6, R7 | Recommendation |

Carry-forward: Six of seven non-ECF pool asks (`86%`) sit downstream of two or more independent stumps (`JOEN-KARJ`, `JYVA-KESK`, `KUOP-SAVO`, `PORI-SATA` move under all three; `KOUV-KYMI` under S1+S2; `TAMP-PIRK` under S2+S3); both ECF rollups (`A_portfolio_mean_recovery_pct`, `A_total_shortfall_pp`) move under all three stumps. Each stump owns one strictly independent critical component: S1 owns `C1_kuop_coll_realization_pct` (`15.79%`), S2 owns `C2_joen_garn_pv_pct` (`3.63%`), and S3 owns `C3_tamp_court_pv_pct` (`25.28%`).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Nonlinear prior bearer mortgage-deed waterfall clipping inside multi-loan settlement bundles (S1) | Constructed process (Finnish Kiinteistorekisteri statutory priority) | No: prior deeds appear across all 7 pools (20% to 78% of EAD) and all 4,200 closed bundles; high LTV + heavy prior deeds concentrate in `KUOP-SAVO` | Modeling (bundle residual check against parcel prior-deed ratios) | Modeling (nonlinear 5-parameter bundle deconvolution) | Keep |
| Super-priority `ETUOIK` first-cut garnishment clipping inside pooled employer batches (S2) | Constructed process (Finnish Ulosottokaari Ch. 4 priority) | No: `ETUOIK` orders appear across all 7 pools and all 19,040 employer batches; late-2026 surge is strongest in `JOEN-KARJ` | Modeling (employer-batch residual check by `ETUOIK` share) | Modeling (nonlinear 4-parameter employer-batch deconvolution) | Keep |
| Two-stage sequential court queue choke (`Stage A` writ-to-auction-order vs `Stage B` auction-order-to-settlement, S3) | Constructed process (district-court two-compartment conservation) | No: all 7 district courts run two-stage queues tracked in 2021 census and statutory fee invoices; Stage A slowed markedly in `CAR-TMP` (`TAMP-PIRK`) while Stage B drained its buffer | Modeling (exact mass conservation `Q_A + Q_B = Q_total` using `AUCTION_ORDER` fees) | Modeling (two-compartment stock-flow reconstruction + hypoexponential 24m PV) | Keep |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 2021-2026 eight-table archive | Missed | Right | Right |
| R2 KUOP-SAVO collateral realization (C1) | Missed | Missed | Right |
| R3 JOEN-KARJ garnishment PV recovery (C2) | Missed | Missed | Right |
| R4 TAMP-PIRK 24m judicial PV factor (C3) | Missed | Missed | Right |
| R5 Indirect stratified falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-pool projected 2027 net recoveries | Missed | Missed | Right |
| R7 Full-portfolio mean & total shortfall | Missed | Missed | Right |
| R8 2027 workout-channel allocation slate | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Multi-loan settlement bundles clip each parcel's gross auction value by prior bearer deeds before Savo-Karjala collects; rescues 1 of 8 results
Pair estimate: 9.0 (careful but hurried rubric score; conservative Step-by-Step-as-ask reading 22.2; target <= 50, bar 60)

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| JOEN-KARJ | 32/52 | 24.15 | 0.523 | 44.32 | 121.4 | 44.32 | S2 |
| JYVA-KESK | 32/52 | 38.98 | 0.419 | 47.5 | 122.1 | 47.5 | forced |
| KOUV-KYMI | 32/52 | 65.09 | 0.23 | 66.21 | 118.9 | 66.21 | forced |
| KUOP-SAVO | 32/52 | 21.86 | 0.325 | 41.14 | 128.4 | 41.14 | S1 |
| PORI-SATA | 32/52 | 42.4 | 0.776 | 51.46 | 118.1 | 51.46 | forced |
| TAMP-PIRK | 32/52 | 25.36 | 0.914 | 36.94 | 115.5 | 36.94 | S3 |
| VAAS-POHJ | 32/52 | 57.02 | 1.25 | 62.57 | 119.4 | 62.57 | forced |

| Run route | Call | JOEN-KARJ | JYVA-KESK | KOUV-KYMI | KUOP-SAVO | PORI-SATA | TAMP-PIRK | VAAS-POHJ |
|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 57.04 | 47.42 | 71.77 | 45.39 | 52.46 | 27.33 | 66.11 |
| generous | wrong | 3.973 | 7.165 | 13.31 | 4.82 | 7.188 | 2.842 | 10.64 |
| hedge | wrong | 41.2 | 42.92 | 56.96 | 38.67 | 45.71 | 37.3 | 51.56 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_kuop_coll_realization_pct | components | no | 15.79 | 15.61 to 15.85 | moves | - | - | lost |
| C2_joen_garn_pv_pct | components | no | 3.626 | 3.589 to 3.633 | - | moves | - | lost |
| C3_tamp_court_pv_pct | components | no | 25.28 | 23.58 to 27 | - | - | moves | lost |
| A_JOEN_KARJ | asks | no | 24.15 | 23.43 to 24.62 | moves | flips | moves | lost |
| A_JYVA_KESK | asks | no | 38.98 | 38.46 to 39.59 | moves | moves | moves | lost |
| A_KOUV_KYMI | asks | no | 65.09 | 64.77 to 65.3 | moves | moves | - | lost |
| A_KUOP_SAVO | asks | no | 21.86 | 21.44 to 22.05 | flips | moves | moves | lost |
| A_PORI_SATA | asks | no | 42.4 | 41.3 to 43.29 | moves | moves | moves | lost |
| A_TAMP_PIRK | asks | no | 25.36 | 24.01 to 26.73 | - | moves | flips | lost |
| A_VAAS_POHJ | asks | no | 57.02 | 56.44 to 58.64 | - | moves | - | lost |
| A_portfolio_mean_recovery_pct | asks | yes | 39.27 | 38.91 to 39.55 | moves | moves | moves | lost |
| A_total_shortfall_pp | asks | yes | 107.2 | 105.3 to 109.4 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 34 | 50 |
| S2 lost alone | wrong | 22 | 40 |
| S3 lost alone | wrong | 34 | 50 |
| S1 fixed alone | wrong | 16 | 28 |
| S2 fixed alone | wrong | 22 | 33 |
| S3 fixed alone | wrong | 16 | 28 |
| reflex route (every stump lost) | wrong | 9 | 17 |
| rigorous standard route | wrong | 9 | 17 |
| cutoff run route | wrong | 15 | 22 |
| generous run route | wrong | 9 | 17 |
| hedge run route | wrong | 9 | 17 |

CORE PASS level 5
```

Unobserved part: Projected 2027 24-month net discounted cash recovery rate (`% EAD`) for active Oct-2026 accounts, where (1) no file observes individual loan auction liquidation proceeds or unsecured deficiency payouts, (2) no file observes individual employee monthly payroll-garnishment receipts, and (3) no file observes individual court case Stage-A/Stage-B durations or current split backlogs (`Q_A`, `Q_B`).
Instruments: `settlement_bundle_ledger_2022_2026.csv` + `closed_bundle_loan_schedule_2022_2026.csv` + `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` see only 4,200 multi-loan bundle cash totals (blind to loan-level proceeds; raw pool bundle average files `KUOP-SAVO` collateral at `47.00%`); `employer_garnishment_batches_2024_2026.csv` + `ulosotto_creditor_docket_2024_2026.csv` see only 19,040 pooled employer monthly cash totals (blind to worker-level shares; raw historical pool garnishment rate files `JOEN-KARJ` at `31.95%`); `district_court_monthly_dockets_2022_2026.csv` + `court_statutory_fee_ledger_2022_2026.tsv` + `Court_2021_Baseline_Census` see only aggregate pending dockets and periodic statutory billing counts (blind to case durations; raw recent single-stage velocity files `TAMP-PIRK` 24m PV factor at `39.46%`).
Referee: Indirect stratified falsification across three held-out/extreme aggregate slices (`F1` high-encumbrance bundles, `F2` heavy-`ETUOIK` employer batches, `F3` TAMP-PIRK Stage A->B flow) rather than a calibration slice observing targets; golden total error is `2.33` (`core.py`) / `2.61` (native pack) versus rivals `46.6` (`rigorous`), `77.7` (`one-fact shortcuts`), `154` (`reflex`), `171` (`generous`), `173` (`cutoff`), and `423` (`direct`). None of the three slices can be read raw as an active-pool answer.
Strongest standard route: On `KUOP-SAVO`, strongest linear net-equity OLS (`alpha * max(0, V - P_prior) + u * defic`) files `41.14%` net recovery (Hybrid Agency, wrong) and is refuted by high-encumbrance bundle residuals (`F1` RMSE `7.14 pp` vs `4.31 pp`); on `JOEN-KARJ`, competing-creditor OLS without `ETUOIK` first-cut files `44.32%` (Hybrid Agency, wrong) and is refuted by heavy-`ETUOIK` employer-batch bias (`F2` `67.76%` vs `0.20%`); on `TAMP-PIRK`, recent 2026 1-stage EWMA (`out / Q_total`) files `36.94%` (Hybrid Agency, wrong) and is refuted by `AUCTION_ORDER` fee conservation showing Stage A collapsed to `mu_A = 0.0258/mo` (`F3` vs `75.75%` 5y / `4.43%` 12m single-stage).
Said out loud: (S1) "Multi-loan settlement bundles clip each parcel's gross auction value by prior bearer deeds before Savo-Karjala collects" -> still leaves nonlinear 5-parameter bundle deconvolution (`alpha_class`, `u`) plus active parcel aggregation and S2/S3 untouched; (S2) "Super-priority maintenance/tax orders take first cut from monthly garnishable wages before ordinary creditors split the residual" -> still leaves nonlinear 4-parameter employer-batch deconvolution (`gamma_sector`) over 19,040 batches plus Oct-2026 debtor projection and S1/S3 untouched; (S3) "District courts clear writ intake and auction settlement sequentially across two queues whose transition is billed as a 540 EUR AUCTION_ORDER fee" -> still leaves 58-month exact `Q_A`/`Q_B` mass conservation from 2021 census, rate estimation, and two-stage discounted PV integration plus S1/S2 untouched.
Worth: S1 worth `14.7 pp` on `KUOP-SAVO` (`45.1x` family spread `0.325 pp`, band `21.44` to `22.05%`); S2 worth `27.4 pp` on `JOEN-KARJ` (`52.3x` family spread `0.523 pp`, band `23.43` to `24.62%`); S3 worth `8.95 pp` on `TAMP-PIRK` (`9.8x` family spread `0.914 pp`, band `24.01` to `26.73%`).
Regimes: S1 opens `KUOP-SAVO` (heavy second/third-rank parcel encumbrance in active Oct-2026 accounts); S2 opens `JOEN-KARJ` (late-2026 regional surge in super-priority `ETUOIK` orders); S3 opens `TAMP-PIRK` (2023-2026 Stage-A writ choke masked by Stage-B buffer drain). `KOUV-KYMI`, `VAAS-POHJ`, `PORI-SATA`, `JYVA-KESK` are forced across all 216 variants while still shifting numerically under 1-3 stumps.
Sharp:
- S1: Wrong linear net-equity OLS passes global bundle R^2 (~0.94); right route commits to nonlinear `min(EAD, max(0, alpha_c * V - P_prior)) + u * defic` bundle deconvolution; evidence sits in `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` + `closed_bundle_loan_schedule_2022_2026.csv` + `settlement_bundle_ledger_2022_2026.csv`; differs across pools by active parcel prior-deed ratios (`KUOP-SAVO` drops `-14.7 pp` vs linear); owns `C1_kuop_coll_realization_pct` (`15.79%`).
- S2: Wrong competing-creditor OLS passes historical 2024-2025 `JOEN-KARJ` batch fit when `ETUOIK` was low; right route commits to nonlinear `max(0, gamma_s * W - ETUOIK) * Savo/(Savo + OtherOrd)` employer-batch deconvolution; evidence sits in `ulosotto_creditor_docket_2024_2026.csv` + `employer_garnishment_batches_2024_2026.csv`; differs across pools by active Oct-2026 `ETUOIK` saturation (`JOEN-KARJ` drops `-27.4 pp`); owns `C2_joen_garn_pv_pct` (`3.63%`).
- S3: Wrong 1-stage EWMA passes recent 2026 final auction counts; right route commits to exact 2-compartment mass balance `Q_A(t) + Q_B(t) = Q_total(t)` and 2-stage hypoexponential PV; evidence sits in `court_statutory_fee_ledger_2022_2026.tsv` + `Court_2021_Baseline_Census` + `district_court_monthly_dockets_2022_2026.csv`; differs across courts by Stage-A vs Stage-B backlog split (`TAMP-PIRK` drops `-8.95 pp`); owns `C3_tamp_court_pv_pct` (`25.28%`).
Earns: Under v4-ECF (split 1-check + worst-case ECF): S1 lost alone `50` (house `34`), S2 lost alone `40` (house `22`), S3 lost alone `50` (house `34`); S1 fixed alone `28` (house `16`), S2 fixed alone `33` (house `22`), S3 fixed alone `28` (house `16`); reflex route `17` (house `9`), rigorous linear route `17` (house `9`), cutoff `22` (house `15`), generous `17` (house `9`), hedge `17` (house `9`). Figures landed by reflex route: `none` (`0` silent figures).

## Stump factorial

Reflex route: Every Layer 1 move set right (legacy pool/court crosswalks, pre-2024 date parsing, `ACTIVE` pool filter, Oct-2026 active account filter), with S1 estimated by linear net-equity OLS (or pool bundle average), S2 by competing-creditor OLS without `ETUOIK` first-cut (or pool rate), and S3 by recent 1-stage `out / Q_total`; files `JOEN-KARJ`, `KUOP-SAVO`, and `TAMP-PIRK` in `Hybrid Agency` instead of `External Sale`, earning `9` (house) / `17` (v4-ECF).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Nonlinear parcel-deed waterfall bundle deconvolution | stump | Linear net-equity OLS `alpha * max(0, V - P_prior)` or pool bundle average | `N02`, `L07`, `L19` | `KUOP-SAVO` flips from `External Sale` (`21.86%`) to `Hybrid Agency` (`36.56%`) | Fixes `KUOP-SAVO` only; `JOEN-KARJ` and `TAMP-PIRK` stay wrong (`1` of `8` results rescued) | no |
| S2 Nonlinear super-priority `ETUOIK` employer-batch deconvolution | stump | Competing-creditor OLS ignoring `ETUOIK` first-cut or historical pool garnishment rate | `N05`, `L14`, `L27` | `JOEN-KARJ` flips from `External Sale` (`24.15%`) to `Hybrid Agency` (`51.55%`) | Fixes `JOEN-KARJ` only; `KUOP-SAVO` and `TAMP-PIRK` stay wrong (`1` of `8` results rescued) | no |
| S3 Two-stage court stock-flow conservation from statutory fees | stump | Single-stage recent settlement velocity (`out / Q_total`) | `L34`, `L39`, `L48` | `TAMP-PIRK` flips from `External Sale` (`25.36%`) to `Hybrid Agency` (`34.31%`) | Fixes `TAMP-PIRK` only; `KUOP-SAVO` and `JOEN-KARJ` stay wrong (`1` of `8` results rescued) | no |
| R4 Legacy pool/court crosswalk & `ACTIVE`/Oct-2026 snapshot filtering | reflex | Drop pre-2024 rows or include `DRAFT_2026` / historical snapshots | `R01`, `R04`, `SKO-2027-03` | Same golden methodology applied to corrupted base | - | - |

Level: Level 5 (3 necessary stumps, none sufficient alone, 3 distinct wrong calls when dropped singly and 7 distinct wrong calls across the factorial lattice).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| `KUOP-SAVO` | `10.14 pp` below `32.0%` (`21.86%`) | `0.325 pp` | `41.14%` (Hybrid Agency, wrong) | `128.4%` (raw undiscounted bundle+wage sum, wrong) | S1 |
| `JOEN-KARJ` | `7.85 pp` below `32.0%` (`24.15%`) | `0.523 pp` | `44.32%` (Hybrid Agency, wrong) | `121.4%` (wrong) | S2 |
| `TAMP-PIRK` | `6.64 pp` below `32.0%` (`25.36%`) | `0.914 pp` | `36.94%` (Hybrid Agency, wrong) | `115.5%` (wrong) | S3 |
| `JYVA-KESK` | `6.98 pp` above `32.0%` (`38.98%`) | `0.419 pp` | `47.50%` (Hybrid Agency) | `122.1%` (wrong) | forced |
| `PORI-SATA` | `9.60 pp` below `52.0%` (`42.40%`) | `0.776 pp` | `51.46%` (Hybrid Agency) | `118.1%` (wrong) | forced |
| `VAAS-POHJ` | `5.02 pp` above `52.0%` (`57.02%`) | `1.250 pp` | `62.57%` (Internal Legal) | `119.4%` (wrong) | forced |
| `KOUV-KYMI` | `13.09 pp` above `52.0%` (`65.09%`) | `0.230 pp` | `66.21%` (Internal Legal) | `118.9%` (wrong) | forced |

Direct route: Reading raw parcel appraised LTV, raw historical debtor wages, and raw 100% undiscounted realization directly from the ledgers without bundle deconvolution, `ETUOIK` priority clipping, or court PV discounting files `115.5%` to `128.4%` across all seven pools (`Internal Legal` everywhere, falsification error `423`).

## Data provenance

Source: Generated deterministically (`Seed 1239`) by `ag_task12/generator/pack.py` from a coupled synthetic Finnish distressed-credit portfolio, Land Registry mortgage register, Ulosotto payroll-garnishment batch, and district-court two-stage queue simulation.
Behaves like the real thing: Simulates real Finnish banking credit recovery under `Kiinteistorekisteri` bearer mortgage deed priority, `Ulosottokaari` statutory maintenance/tax super-priority payroll garnishment, and two-stage district-court foreclosure processing with realistic Finnish business-day invoice schedules (zero Finnish public holidays).
Genuine patterns: (1) Asset-class auction discounts (`RESIDENTIAL_APT 74%`, `TIMBERLAND 66%`, `COMMERCIAL_RETAIL 58%`, `LIGHT_INDUSTRIAL 48%`) and `6%` unsecured deficiency realization; (2) sector garnishable wage fractions (`PUBLIC_SERVICES 30%`, `MANUFACTURING 24%`, `TIMBER_FORESTRY 19%`, `RETAIL_HOSPITALITY 16%`) with realistic employer size distributions and late-2026 North Karelia `ETUOIK` stress; (3) seasonal winter/summer district-court filing waves and multi-year Stage-A bottleneck dynamics in Pirkanmaa (`CAR-TMP`).
Problems by process: Legacy `SK-P1..P7` / `KO-01..07` codes and `DD-MM-YYYY` dates arise from the January 2024 core banking cutover; multi-loan bundle aggregation arises from closed workout portfolio accounting; pooled employer remittance batches arise from Ulosotto employer-level monthly wire transfers; combined pending dockets arise from district-court monthly summary reporting while billing systems itemize `WRIT_INTAKE`, `AUCTION_ORDER`, and `ADMIN_COPY` fees separately.
Breadth: 14 shipped files across 4 formats (9 CSV, 1 TSV, 1 XLSX, 2 PDF, 1 JSON), 179,000+ total operational rows across 8 linked analytical tables plus 3 neutral corporate-operations distractors.

## Template check

Chain signature: `assembly-reconciliation -> decomposition-attribution -> modeling -> validation -> synthesis`
Question form: `what` (with `csv+xlsx` deliverables, second-sentence opener `load`)
Nearest build: `ag_task12` v1 (retired in place); among active cards, `guard.py heart ag_task12` reports `WARN` (`0 BLOCK`), zero templated pairs, zero reskins.

## Frontier check

Precedents: R2 cites `N02`, `L07`, `L19` (linear/pooled scaling over nonlinear clipped aggregate outcomes); R3 cites `N05`, `L14`, `L27` (ignoring statutory super-priority structural shift inside pooled aggregates); R4 cites `N11`, `L33`, `L41` (single-compartment throughput ratio hiding upstream bottleneck in sequential queue); R5-R8 inherit upstream misses.
Shallow path checks: Linear net-equity OLS (S1) passes global bundle R^2 (~0.94) but fails stratified high-encumbrance bundle residuals (`kiinteistorekisteri_mortgage_deeds_2021_2026.csv`); competing-creditor OLS (S2) passes 2024-2025 `JOEN-KARJ` employer-batch fit when `ETUOIK` was low but fails heavy-`ETUOIK` batch residuals (`ulosotto_creditor_docket_2024_2026.csv`, `67.76%` bias vs `0.20%`); recent 2026 1-stage court EWMA (S3) matches recent `final_auctions_settled` counts but fails `AUCTION_ORDER` transition conservation (`court_statutory_fee_ledger_2022_2026.tsv` + `Court_2021_Baseline_Census`).
Assumption made false: (1) Linear equity scaling (`alpha * max(0, V - P_prior)`) fails because auction discount applies to gross parcel value `V` BEFORE subtracting prior bearer deeds `P_prior`; (2) linear/pooled garnishment rates fail because `ETUOIK` subtracts at the top of each debtor's garnishable surplus `max(0, gamma_s * W - ETUOIK)`; (3) single-compartment exponential clearing (`out / Q_total`) fails because Stage B is still draining its pre-2023 buffer while Stage A choked to `mu_A = 0.0258/mo`.
Forcing: Hurdles `32.0%` and `52.0%`; nearest golden margin is `5.02 pp` (`VAAS-POHJ` at `57.02%`), widest family spread is `1.25 pp` (4x clearance on nearest forced pool; 9.8x to 52.3x worth/spread on open pools); all 216 Cartesian variants hold 0 tier flips and 0 rank swaps; all 6 +/-5% to +/-10% fitted-input perturbations hold 0 flips.
Noun swap: `guard.py heart ag_task12` passes with `0 BLOCK` across all client skeletons, approved ledger builds, and active cards (`severity: none` on reskin/templated checks).
Closed strategies: Zero closed strategies from `overused-strategies-2026-11-21.md` decide the call. Nearest closed cards: `old basis` (differs: S1 estimates nonlinear parcel-level clipped auction parameters from multi-loan bundles where no loan-level proceeds exist), `pooled effect mix transport` (differs: S2 solves nonlinear super-priority threshold clipping from pooled employer batches with zero worker-level payouts), `settled post-change court level` / `censoring` (differs: S3 has zero right-censored duration table; it closes two-compartment stock-flow mass conservation from statutory billing fees). Legacy code/date normalization is Layer 1 only (`reflex` route fixes all Layer 1 and still earns only `9` house / `17` v4-ECF).
Decisive steps:
- S1 owns `C1_kuop_coll_realization_pct = 15.79%` (asked via "each pool's ... gross collateral realization rate" in `savokarjala_recovery_review_2027.csv` & `savokarjala_recovery_model_2027.xlsx`; evidence in `settlement_bundle_ledger_2022_2026.csv` + `closed_bundle_loan_schedule_2022_2026.csv` + `kiinteistorekisteri_mortgage_deeds_2021_2026.csv`; naming it still leaves nonlinear 5-parameter deconvolution and active aggregation).
- S2 owns `C2_joen_garn_pv_pct = 3.63%` (asked via "24-month discounted payroll-garnishment recovery rate" in CSV & XLSX; evidence in `employer_garnishment_batches_2024_2026.csv` + `ulosotto_creditor_docket_2024_2026.csv`; naming it still leaves nonlinear 4-parameter employer-batch deconvolution and active Oct-2026 projection).
- S3 owns `C3_tamp_court_pv_pct = 25.28%` (asked via "24-month judicial PV realization factor" in CSV & XLSX; evidence in `district_court_monthly_dockets_2022_2026.csv` + `court_statutory_fee_ledger_2022_2026.tsv` + `Court_2021_Baseline_Census`; naming it still leaves 58-month exact `Q_A`/`Q_B` mass conservation and 2-stage hypoexponential PV).
- Independence lattice: Golden `(0,1,2,0,1,0,2)`; drop S1 -> `KUOP-SAVO` flips to `1` (`36.56%`); drop S2 -> `JOEN-KARJ` flips to `1` (`51.55%`); drop S3 -> `TAMP-PIRK` flips to `1` (`34.31%`); drop pairs flip two pools; drop all flips all three open pools.
Run routes: `generous` (over-correcting every stump simultaneously) files all 7 pools in `External Sale` (`2.84%` to `13.31%`, earns `9`/`17`); `calibrated` is `none` because zero shipped files observe the target or any stump's unit-level parameter directly; `hedge` (averaging face value and structural correction) files `JOEN-KARJ 41.20%`, `KUOP-SAVO 38.67%`, `TAMP-PIRK 37.30%` in `Hybrid Agency` and `VAAS-POHJ 51.56%` in `Hybrid Agency` (earns `9`/`17`); `cutoff` (dropping encumbered bundles, dropping `ETUOIK` batches, and using hard 2026 filter) files `JOEN-KARJ 57.04%`, `PORI-SATA 52.46%` in `Internal Legal` and `KUOP-SAVO 45.39%` in `Hybrid Agency` (earns `15`/`22`).
Validation handles:

| Shipped File | S1 (`alpha_c, u`) directly observed or 1-file/2-file fittable? | S2 (`gamma_s`) directly observed or 1-file/2-file fittable? | S3 (`mu_A, mu_B`) directly observed or 1-file/2-file fittable? | Target (`Net_Recovery`) observed? |
|---|---|---|---|---|
| `delinquent_account_ledger_2022_2026.csv` | No (EAD/rank/parcel only, zero prices) | No (wage/employer only, zero remittances) | No | No |
| `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` | No (deed face & appraisal only, zero proceeds) | No | No | No |
| `settlement_bundle_ledger_2022_2026.csv` | No (multi-loan bundle totals only; needs 3-table nonlinear join + manifest + deeds) | No | No | No |
| `closed_bundle_loan_schedule_2022_2026.csv` | No (loan-to-bundle mapping only, zero cash) | No | No | No |
| `employer_garnishment_batches_2024_2026.csv` | No | No (pooled employer sums only; needs nonlinear docket deconvolution) | No | No |
| `ulosotto_creditor_docket_2024_2026.csv` | No | No (creditor balances & `ETUOIK` only, zero remittances) | No | No |
| `district_court_monthly_dockets_2022_2026.csv` | No | No | No (only `Q_total = Q_A + Q_B` & final settlements; unidentifiable without `AUCTION_ORDER` fees + 2021 census) | No |
| `court_statutory_fee_ledger_2022_2026.tsv` | No | No | No (billing counts only; no backlogs without dockets + 2021 census) | No |
| `regional_credit_pool_master.xlsx` | No (pool metadata & crosswalk only) | No | No (2021 initial split only, zero monthly flows) | No |
| `SKO_Recovery_Valuation_Standard_2027.pdf` | No | No | No | No |
| `Core_Banking_Migration_Note_2024.pdf` | No | No | No | No |
| 3 corporate distractors (`branch_atm`, `member_shareholder`, `headquarters_it`) | No | No | No | No |

Forward window: Projected 2027 recovery is not any historical pool average restated because (1) active Oct-2026 `KUOP-SAVO` parcels carry far higher prior bearer-deed encumbrance than historical closed bundles, (2) active Oct-2026 `JOEN-KARJ` debtors reflect a late-2026 surge in super-priority `ETUOIK` orders absent in 2024-2025 batches, and (3) `TAMP-PIRK` new 2027 writs enter a choked Stage-A backlog (`mu_A = 0.0258/mo`) whereas 2022-2026 settlements drained an older Stage-B buffer. The history-mean / reflex route files `JOEN-KARJ 44.32%`, `KUOP-SAVO 41.14%`, `TAMP-PIRK 36.94%` vs golden `24.15%`, `21.86%`, `25.36%`.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active valuation base (`2026-10-31` vs all snapshots / `DRAFT_2026`) | Include superseded `DRAFT_2026` or historical snapshots vs `ACTIVE` 2027 pools and `2026-10-31` active accounts | `ACTIVE` 2027 pools & `2026-10-31` active accounts | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.1 |
| SF2 | Discounting convention (`r = 0.005/mo`, `H = 24m`) | Discrete monthly vs continuous exponential discounting, terminal credit past month 24 vs hard 24m cutoff | Continuous `exp(-r * T) * 1{T <= 24}` and annuity `(1 - exp(-24r))/r = 22.615913` | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2(b)-(c) |
| SF3 | Portfolio mean & hurdle shortfall | EAD-weighted vs unweighted arithmetic mean; net excess vs shortfall `sum max(0, 52 - R)` | Unweighted arithmetic mean across 7 pools; `sum max(0, 52 - R)` in pp | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 2.1 |
| SF4 | S1 loss function, weighting, & bundle window | NLS vs Huber/weighted NLS, all 2022-2026 vs 2023-2026 / 2024-2026 bundles | Nonlinear bundle least squares (2022-2026), all 6 variants inside band | `same call` (0/216 flips; max S1 spread `0.24 pp`) |
| SF5 | S2 loss function, weighting, & batch window | NLS vs Huber/weighted NLS, all 2024-2026 vs 2025-2026 / last-18m batches | Nonlinear employer-batch least squares (2024-2026), all 6 variants inside band | `same call` (0/216 flips; max S2 spread `0.04 pp`) |
| SF6 | S3 Stage-A/B rate window & continuous vs discrete | 12m/18m/24m/EWMA rate window, continuous hypoexponential vs discrete monthly simulation | 18m pooled Stage-A/B rates + continuous hypoexponential `E[exp(-rT)1{T<=24}]` | `same call` (0/216 flips; discrete monthly within `0.4 pp`, inside band) |
| SF7 | Legacy pool & court codes / date formats | Drop legacy `SK-P*`/`KO-*` and `DD-MM-YYYY` vs normalize via crosswalk | Normalize all pre-2024 records via `Core_Banking_Migration_Note_2024.pdf` & master workbook | `Core_Banking_Migration_Note_2024.pdf` Sec 1.1-1.2 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Monthly statutory discount rate `r` | `0.005` per month | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2 & `regional_credit_pool_master.xlsx` |
| Workout horizon `H` | `24` months | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2 |
| 24-month continuous garnishment annuity factor | `22.615913` months (`(1 - exp(-24*0.005))/0.005`) | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2(c) |
| Workout-channel hurdles | `52.0%` (Internal Legal), `32.0%` (Hybrid Agency / External Sale) | `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.3 |
| Asset-class auction realization factors `alpha_c` & unsecured rate `u` | Fitted (`0.739, 0.578, 0.483, 0.659; 0.060`) | Estimated strictly from `settlement_bundle_ledger`, `closed_bundle_loan_schedule`, `kiinteistorekisteri_mortgage_deeds` (spread `0.24 pp`) |
| Sector garnishable wage fractions `gamma_s` | Fitted (`0.240, 0.190, 0.160, 0.301`) | Estimated strictly from `employer_garnishment_batches` + `ulosotto_creditor_docket` (spread `0.04 pp`) |
| Court Stage-A / Stage-B clearing rates `mu_A, mu_B` | Fitted per court (e.g., `CAR-TMP: 0.0258 / 0.0880`) | Estimated strictly from `district_court_monthly_dockets`, `court_statutory_fee_ledger`, `Court_2021_Baseline_Census` (spread `1.7 pp` PV / `0.91 pp` net) |

Variant battery: 216 variants (6 S1 specs x 6 S2 specs x 6 S3 specs including continuous hypoexponential and discrete monthly queue simulation) plus 6 +/-5% to +/-10% fitted-parameter perturbations were run and file one answer (0/216 tier flips, 0/216 rank swaps, 0/6 perturbation flips).

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population pinned to active accounts on `2026-10-31` in the seven `ACTIVE` 2027 pools (`SKO-2027-03` Sec 1.1). |
| 2 | Outcome pinned to 24-month net discounted cash recovery rate in `% EAD` (`SKO-2027-03` Sec 1.2). |
| 3 | Valuation identity pinned: `Coll_Realization_Pct * Court_PV_24m + Garn_PV_24m_Pct` (`SKO-2027-03` Sec 1.2). |
| 4 | Discount rate `r = 0.005/mo` and horizon `H = 24` months pinned in `SKO-2027-03` Sec 1.2 and master register. |
| 5 | Continuous-time discounting (`E[exp(-rT)1{T<=24}]` and `(1-exp(-24r))/r`) pinned in `SKO-2027-03` Sec 1.2(b)-(c). |
| 6 | Zero terminal credit past month 24 pinned in `SKO-2027-03` Sec 1.2(b). |
| 7 | Finnish mortgage priority (prior bearer deeds satisfied before Savo-Karjala; unpaid deficiency enters unsecured pool) pinned in `SKO-2027-03` Sec 1.2(a). |
| 8 | Finnish Ulosottokaari garnishment priority (super-priority maintenance/tax orders satisfied before ordinary pro-rata split) pinned in `SKO-2027-03` Sec 1.2(c). |
| 9 | Workout-channel hurdles (`>=52.0%` Internal Legal, `32.0% to <52.0%` Hybrid Agency, `<32.0%` External Sale) pinned in `SKO-2027-03` Sec 1.3. |
| 10 | Portfolio mean pinned as unweighted arithmetic mean across the 7 active pools (`SKO-2027-03` Sec 2.1). |
| 11 | Total shortfall pinned as `sum max(0, 52.0 - Net_Recovery)` in pp (`SKO-2027-03` Sec 2.1). |
| 12 | Superseded `DRAFT_2026` pool rows and historical pre-Oct-2026 ledger snapshots explicitly excluded (`SKO-2027-03` Sec 1.1). |
| 13 | Legacy `SK-P1..P7` and `KO-01..07` crosswalk pinned in `Core_Banking_Migration_Note_2024.pdf` and master workbook. |
| 14 | Pre-2024 `DD-MM-YYYY` vs 2024+ `YYYY-MM-DD` date format cutover pinned in `Core_Banking_Migration_Note_2024.pdf` Sec 1.1. |
| 15 | Pool-to-court assignment pinned 1-to-1 in master workbook and migration note. |
| 16 | Statutory fee tariff codes (`WRIT_INTAKE` 270 EUR, `AUCTION_ORDER` 540 EUR, `ADMIN_COPY` 45 EUR) self-evident in `court_statutory_fee_ledger_2022_2026.tsv` and 2021 census. |
| 17 | Active vs historical creditor docket rows keyed by `docket_quarter` and `snapshot_date` (`2026-10-31` active vs quarterly historical). |
| 18 | Deliverable ordering (descending projected net recovery rate) and CSV/XLSX schedules pinned in `SKO-2027-03` Sec 2.2. |
| 19 | S1 estimator choice (NLS / Huber / weighted / window) closed by 216-combo band (`0` call flips). |
| 20 | S2 estimator choice (NLS / Huber / weighted / window) closed by 216-combo band (`0` call flips). |
| 21 | S3 rate window (12m/18m/24m/EWMA) and continuous vs discrete simulation closed by 216-combo band (`0` call flips). |
| 22 | No unfiled constants: every structural parameter is estimated purely from shipped files with exact pack-native precision. |

## Literal reader

- `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.1: Drops 4 `DRAFT_2026` rows in `regional_credit_pool_master.xlsx` and filters `delinquent_account_ledger_2022_2026.csv` to `2026-10-31` active accounts (`4,900` accounts across 7 pools).
- `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2: Evaluates `Net_Recovery = Coll_Realization * Court_PV_24m + Garn_PV_24m` at `r = 0.005/mo`, `H = 24m` with continuous discounting and legal mortgage/Ulosotto priority waterfalls.
- `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.3 & 2.1-2.2: Assigns `Internal Legal` (`>=52%`), `Hybrid Agency` (`32%-<52%`), `External Sale` (`<32%`), computes unweighted portfolio mean (`39.27%`) and total shortfall (`107.24 pp`), and orders CSV/XLSX descending.
- `Core_Banking_Migration_Note_2024.pdf` Sec 1.1-1.2: Maps `SK-P1..P7` and `KO-01..07` and parses pre-2024 `DD-MM-YYYY` dates cleanly across all operational CSVs/TSV.

## Prompt contract

Keep the question-first opening ("What 24-month net discounted cash recovery rate (% EAD) should Savo-Karjala Osuusluotto book across our regional distressed-credit pools for 2027..."), the three workout-channel categories, the linked Excel workbook showing supporting calculations, full-portfolio mean recovery, and total shortfall below the internal-legal hurdle, and the CSV deliverable referencing each pool's 2027 recovery review figures and channel assignment (exact CSV filing columns and component definitions remain pinned in `SKO_Recovery_Valuation_Standard_2027.pdf` Sections 1.2 and 2.2). Never enumerate sub-metrics or column lists in `prompt.txt`, never disclose the pool count, never add rounding rules, never name specific pools (`KUOP-SAVO`, `JOEN-KARJ`, `TAMP-PIRK`) or specific traps/stumps, never name attached files, and never hint at nonlinear deconvolution, `ETUOIK`, or two-stage queues.

## Build brief

World: Savo-Karjala Osuusluotto (Kuopio, Finland), 7 regional distressed-credit pools mapped 1-to-1 to 7 Finnish district courts (`Seed 1239`).
Frozen: `ag_task12/generator/core.py` parameters, seed `1239`, `216`-variant battery, `52%/32%` hurdles, `r=0.005/mo`, `H=24m`, zero validation handles.
Files:
- `SKO_Recovery_Valuation_Standard_2027.pdf`: Pure statutory WHAT standard (`officepdf.build`, zero Stage A/B or estimation hints).
- `Core_Banking_Migration_Note_2024.pdf`: Pure IT crosswalk & neutral archive description covering all operational feeds (`officepdf.build`).
- `regional_credit_pool_master.xlsx`: 3 tabs (`Credit_Pool_Register` with 7 `ACTIVE` + 4 `DRAFT_2026` rows, `Legacy_Code_Crosswalk`, `Court_2021_Baseline_Census`).
- `delinquent_account_ledger_2022_2026.csv`: 26,000 rows (`4,900` active Oct-2026 + historical snapshots; zero liquidation/garnishment targets).
- `kiinteistorekisteri_mortgage_deeds_2021_2026.csv`: 40,619 parcel bearer mortgage deeds (appraisals & deed faces only).
- `settlement_bundle_ledger_2022_2026.csv`: 4,200 closed multi-loan bundle totals (zero loan-level sale prices).
- `bundle_loan_manifest_2022_2026.csv`: 25,122 closed loan-to-bundle manifest rows (zero loan-level cash).
- `employer_garnishment_batches_2024_2026.csv`: 19,040 pooled employer monthly wire remittances (zero worker-level payouts).
- `ulosotto_creditor_docket_2024_2026.csv`: 60,320 quarterly debtor creditor-docket rows (active + historical).
- `district_court_monthly_dockets_2022_2026.csv`: 406 court-month rows (new writs, final settlements, combined `month_end_total_pending_dockets` only).
- `court_statutory_fee_ledger_2022_2026.tsv`: 3,654 periodic billing invoices (`WRIT_INTAKE`, `AUCTION_ORDER`, `ADMIN_COPY`; zero holidays).
- 3 corporate distractors: `branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`.
Never filed: No loan-level liquidation proceeds, no worker-level garnishment payouts, no case-level court stage durations, no Stage A/B formula in the PDF, no data dictionary or readme, no `Base - C1 - C2 - C3` decomposition, no stump names in prompts or filenames.
Goldens: `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` (6 tabs with live Excel formulas verified via LibreOffice Calc, 100% sourced from `figures.json`).
Free: Distractor table texture, formatting polish, and authentic Finnish business-day timestamps.

## Tried and rejected

- `ag_task12` v1 (Labeled-Table 3-Term Subtraction with PRH employer insolvency lookup table and direct court duration file): Rejected in v2 audit because individual outcomes/lookup tables created trivial validation handles and failed Test 0 / Test 18.
- Single-stage court backlog with late 2025 break: Rejected in v2 core tuning because late break gave insufficient separation between 1-stage EWMA and 2-stage hypoexponential PV; moving Stage-A choke to 2023 while Stage B drains its pre-2023 buffer achieved 9.8x worth/spread separation on `TAMP-PIRK`.
- Four ECF portfolio rollups: Rejected because extra ECF rollups pushed worst-case v4-ECF free floor above 50; keeping two portfolio rollups (`A_portfolio_mean_recovery_pct`, `A_total_shortfall_pp`) brought v4-ECF scores to `50/40/50` (one lost), `28/33/28` (two lost), and `17` (reflex).
