# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation

## Draw

Subdomain: Catastrophe Exposure & Accumulation
Analysis type: Opportunity Sizing & Decision Support
Answer shape: An allocation and its sensitivity (Shape 07)
Weight: Allocation: sizing projected 2027 Solvency-II 1-in-200-year net catastrophe capital margins (literal NOK millions) and pre-winter adequacy classification across seven western Norwegian coastal mutual underwriting zones through six interlinked storm-claims, catastrophe-treaty, policy-renewal, North Sea meteorological, statutory storm-scenario, and coastal zone-register feeds with zero artificial scoring weights; differs from recent builds (ag_task4 allocation uses healthcare staffing/capacity rather than actuarial reinsurance treaties, ag_task9 validation uses hydrology flood-frequency rather than insurance catastrophe capital).
Data-native sentence: Expiring 2026 zonal catastrophe margins across seven western Norwegian coastal underwriting zones misstate projected 2027 Solvency-II 1-in-200-year net capital margins because multi-year coastal policies reset insured replacement values and low-elevation storm-surge deductibles at staggered 2027 renewals, winter North Sea cyclones amplify losses nonlinearly across convex surge heights and 14-day saturated-foundation storm clusters, and early-winter outer-coast storms exhaust the shared regional aggregate treaty limit before late-winter inner-fjord storms arrive.
People: Sindre Solberg, Ingrid Haugen, Mads Lindholm, Astrid Nygaard, Hakon Brekke, Silje Kristiansen

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Staggered multi-year policy renewal inflation catch-up and low-elevation storm-surge deductible reset (`terms_reset_at_maturity`) | N03, N12, L09: applying zero renewal adjustment, a flat portfolio-average uplift, or vintage-age CPI indexation alone without low-elevation deductible resets predicts 2027 exposure uplift | `policy_renewal_endorsement_schedule_2024_2027.csv` paired to `coastal_zone_underwriting_register.xlsx` parcel elevations and validated on renewed 2026 cohorts (`F1`) | none | kept |
| S2 Convex power-law storm-surge severity and 14-day Rossby-wave storm-cluster saturation amplification (`unknown_generating_process`) | L34, L39, N31: extrapolating historical mean storm loss, fitting linear surge damage per centimetre, or fitting unclustered power-law severity without 14-day cluster saturation predicts 1-in-200 winter storm-cluster losses | `storm_claims_loss_ledger_2019_2026.csv` joined to `north_sea_storm_track_archive_2019_2026.csv` evaluated on `statutory_2027_winter_storm_scenario.csv` and validated on 2024-2026 severe storm clusters (`F2`) | none | kept |
| S3 Chronological cross-zone shared regional aggregate catastrophe treaty exhaustion and drop-down retention (`term_ended_by_another_units_event`) | L21, N22, L02: crediting standalone unexhausted per-zone recoveries, allocating the shared 185 NOK M regional cap pro rata across zones, or ordering events by storm severity instead of chronologically predicts 2027 treaty recoveries | `aggregate_treaty_bordereau_2019_2026.csv` replayed chronologically across the 7-zone winter storm sequence in `statutory_2027_winter_storm_scenario.csv` and validated against 2019-2026 actual bordereau recoveries (`F3`) | none | kept |
| S4 Annualized roof-age depreciation adjustment across timber dwellings | N01: uniform roof-age multiplier shifts all coastal zones evenly | `coastal_zone_underwriting_register.xlsx` | 9, 13, 15 (no open zone) | dropped |

## Deep reasoning

Task type: catastrophe-exposure-accumulation (Opportunity Sizing & Decision Support)
Domain test: Every decisive calculation is Norwegian coastal mutual catastrophe reinsurance actuarial science measured in literal `NOK` millions: staggered multi-year policy renewal replacement-cost indexation and low-elevation storm-surge deductible resets calibrated on 2024-2026 renewed policies (`C1`), nonlinear convex power-law surge-damage curves with 14-day saturated-foundation storm-cluster amplification calibrated on 2019-2026 property claims and North Sea barometric tracks (`C2`), and event-by-event chronological replay of the shared regional aggregate catastrophe treaty (`85.0 NOK M` deductible, `185.0 NOK M` regional limit) across winter storm arrivals (`C3`).
Swap: Replacing Norwegian coastal property storm-surge policies, low-elevation fjord parcels, North Sea barometric cyclones, 14-day Rossby-wave cluster saturation, and Solvency-II aggregate catastrophe treaty bordereaux with SaaS subscriptions or retail SKUs destroys every actuarial identity and physical unit in the pack.
Where the weight sits: Unwinding six tightly interlinked production datasets (`D1..D6`: `26,400+` granular 2019-2026 coastal storm-surge property claims with legacy `VK-Z` zone re-keying, `21,500+` North Sea barometric & tidal storm-track observations with legacy `NO-K` station re-keying, `3,900+` historical renewed and pending 2027 multi-year policy endorsement records with parcel elevation flags, `8` historical winter seasons of aggregate catastrophe treaty bordereau recoveries plus held-out 2026 renewal and 2024-2026 cluster diagnostics, the `21`-event statutory 2027 1-in-200 winter storm-cluster scenario, and the active 7-zone underwriting register workbook) through exact Solvency-II net capital margin accounting (`Margin_z = Allocated_Capital_z - Base_Loss_z - C1_z - C2_z + C3_z`), validated on three native-unit 2019-2026 diagnostics (`F1` renewed 2026 cohort uplift RMSE in `NOK M`, `F2` 2024-2026 severe storm-cluster loss RMSE in `NOK M`, `F3` 2019-2026 actual treaty recovery RMSE in `NOK M`), with zero artificial scoring weights.
Layer 1: Legacy pre-2024 zone codes (`VK-Z1`..`VK-Z7`) and meteorological station codes (`NO-K1`..`NO-K7`) across claims, barometric archives, policy endorsements, and treaty bordereaux resolved via `Zone_Station_Crosswalk` in `coastal_zone_underwriting_register.xlsx`, mixed European `DD-MM-YYYY` and ISO `YYYY-MM-DD` date strings across all operational CSVs (zero synthetic helper columns), superseded `DRAFT_2026` zone rows in `coastal_zone_underwriting_register.xlsx` (`register_status = ACTIVE`), and `SUPERSEDED`/`CANCELLED` endorsement drafts in `policy_renewal_endorsement_schedule_2024_2027.csv`; none decides any underwriting zone tier alone.
Not one thing: Even if a run executes exact staggered renewal & low-elevation deductible reset modeling (`S1`, worth `39.7 NOK M` on `SOGN-YTRE`), it still misses `BERGEN-S` (`S2`) and `HARD-FJORD` (`S3`), misses `C2` and `C3`, and scores `31/100` under v4-ECF.
One-fact test: Telling a run that `SOGN-YTRE` carries a concentrated cohort of pending multi-year low-elevation renewals (`S1`) rescues only R2 / `C1_sogn_renewal_uplift_nok_m` (1 of 8 results) and still leaves 4 analytical steps (reconcile legacy `VK-Z` zone codes and filter `ACTIVE` records, estimate zone-level vintage-age CPI slope and low-elevation deductible reset multiplier on renewed 2024-2026 policies, apply fitted uplift terms to each pending 2027 policy's exposure sum, and validate on the held-out 2026 renewed cohort `F1`); every coded one-fact shortcut (`ofs_cpi_only`, `ofs_unclustered_power`, `ofs_severity_desc`) fails both the tier call and its own component band.
Not semantics: Every figure is a literal Solvency-II capital margin, loss, uplift, or treaty recovery in `NOK` millions from exact capital balance (`Allocated_Capital - Base_Loss - C1 - C2 + C3`). Zero artificial scoring weights exist anywhere.
Not rule application: Solvency-II Catastrophe Capital Circular VKF-2027-02 states only the accounting definitions (adequacy hurdles at `0.0 NOK M` Capital Injection and `35.0 NOK M` Adequate, shared regional aggregate treaty `85.0 NOK M` deductible and `185.0 NOK M` limit, total capital shortfall `sum(max(0, -Margin_z))`, and capital margin identity) while prescribing zero regression estimator, damage-curve functional form, or smoothing rule.
Estimand: Projected 2027 Solvency-II 1-in-200-year net catastrophe capital margin (`NOK` millions) for each of the seven Vestland Kystgjensidig Forsikring coastal underwriting zones (`Margin_z = Allocated_Capital_z - Base_Loss_z - C1_z - C2_z + C3_z`), classified against `[0.0, 35.0] NOK M` and ordered ascending by net capital margin.
No decoy: No shipped document endorses a wrong zone capital schedule, recommends a flawed shortcut, or plants a defect; every claims record, barometric observation, policy renewal, and treaty bordereau reflects one actuarially consistent Norwegian coastal catastrophe portfolio.
No replay: No zone's 2027 net capital margin copies a historical 2026 reserve or single past storm; every figure combines staggered 2027 renewal resets, evaluates calibrated nonlinear clustered surge curves on the 2027 1-in-200 scenario, and replays the 21-event 2027 winter season through the shared aggregate treaty.
Pinned: Across 20 blind specification variants and all 294 Cartesian combinations (`7 S1 x 7 S2 x 6 S3`) spanning parametric and nonparametric estimators (S1: OLS no-intercept, OLS with intercept, WLS age-weighted, Huber robust, pooled OLS, stratified cell means, Ridge; S2: log-OLS with Duan smearing, raw log-OLS, direct nonlinear least squares, Gamma log-link GLM, Huber log-regression, surge-weighted WLS, high-surge log-OLS; S3: exact chronological replay, weekly-bucketed chronological replay, deductible +/- 2.5 NOK M, aggregate limit +/- 3.0 NOK M), every single combination (`294/294`) files the exact same 7-zone adequacy tier schedule AND exact same 7-zone ranking (`0/294` tier flips, `0/294` rank swaps) alongside `0/6` stream perturbation flips, while every rival shortcut fails native-unit 2019-2026 falsification F1-F3 by `37.9x` to `62.7x`.
Run forecast: Runs are expected to lose R2 via method shortcut (flat portfolio-average renewal uplift or CPI-only indexation omitting low-elevation deductible resets pushing `SOGN-YTRE` out of Capital Injection), R3 via method shortcut (linear surge damage or unclustered power-law curves pushing `BERGEN-S` out of Capital Injection and `NORD-FJORD` out of Watchlist), R4 via method shortcut / dismissed evidence (standalone unexhausted recoveries, pro-rata cap allocation, or severity-ordered replay pushing `HARD-FJORD` out of Capital Injection), and R5-R8 via unfinished chain across all seven zones and total capital shortfall.
Strategy label: WORKS IN FORM (six-table Norwegian coastal mutual catastrophe reinsurance capital reconciliation validated on renewed 2026 policy uplifts, 2024-2026 severe storm-cluster losses, and 2019-2026 actual treaty bordereau recoveries)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`when`, `what`, `against`) opening three distinct Capital Injection zones (`SOGN-YTRE`, `BERGEN-S`, `HARD-FJORD`), with 7 distinct wrong tier calls across the lattice and all 4 open zones missed by both direct and reflex routes.
Lesson: A model learns to estimate staggered multi-year renewal inflation plus low-elevation deductible resets from historical endorsement actuals, calibrate convex storm-surge power laws with 14-day Rossby-wave cluster saturation amplification, and replay shared regional aggregate catastrophe treaty exhaustion chronologically across the winter season; all three skeleton lessons (`terms_reset_at_maturity`, `unknown_generating_process`, `term_ended_by_another_units_event`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2019-2026 Vestland Kystgjensidig six-table catastrophe & treaty mesh: granular storm claims ledger (`D1`), North Sea barometric storm-track archive (`D4`), policy renewal & elevation endorsement schedule (`D3`), historical aggregate treaty bordereau (`D2`), 2027 statutory storm-cluster scenario (`D5`), and active 7-zone underwriting register (`D6`) | assembly-reconciliation | Active underwriting register & zone/station crosswalk | exact control totals | method shortcut: leaves legacy `VK-Z` / `NO-K` codes, mixed dates, `DRAFT_2026` zone rows, or `SUPERSEDED` endorsements unfiltered | - | Step-by-Step |
| R2 | Ytre Sogn (`SOGN-YTRE`) Pending 2027 Renewal Uplift (`C1 = 58.04 NOK M`) via staggered vintage-age CPI catch-up and low-elevation deductible reset | modeling | Active 2027 pending policies + 20-variant battery | 54.42 to 58.93 NOK M | method shortcut (N03, N12, L09): zero renewal adjustment, flat portfolio-average uplift, or CPI-only indexation omitting low-elevation deductible resets pushing SOGN-YTRE above 0.0 NOK M | R1 | Component 1 |
| R3 | Bergen South (`BERGEN-S`) 1-in-200 Winter Storm-Surge Cluster Loss (`C2 = 109.78 NOK M`) via convex power-law surge curve and 14-day cluster saturation amplification | modeling | 2027 statutory storm-cluster scenario + 20-variant battery | 108.70 to 112.40 NOK M | method shortcut (L34, L39, N31): historical average storm loss, linear surge damage, or unclustered power-law curve pushing BERGEN-S above 0.0 NOK M | R1 | Component 2 |
| R4 | Ytre Sogn Minus Hardanger Inner Fjord 2027 Aggregate Treaty Recovery Spread (`C3 Spread = 22.00 NOK M`) via chronological cross-zone aggregate exhaustion replay | uncertainty | Shared 85M ded / 185M limit treaty + 20-variant battery | 18.15 to 22.77 NOK M | dismissed own evidence (L21, N22, L02): standalone unexhausted recoveries, pro-rata cap allocation, or severity-ordered cap replay pushing HARD-FJORD above 0.0 NOK M | R1 | Component 3 |
| R5 | Native-Unit 2019-2026 Renewal, Storm-Cluster & Treaty Falsification Diagnostics (`F1` renewed 2026 cohort RMSE `0.43 NOK M`, `F2` 2024-2026 severe storm-cluster RMSE `1.32 NOK M`, `F3` 2019-2026 actual treaty recovery RMSE `0.29 NOK M`; composite `1.00x` vs rivals `37.9x-62.7x`) | validation | 2026 renewed policies, 2024-2026 severe clusters, 2019-2026 treaty bordereau | 0.0 to 1.8x composite | self-confirming check (L28): evaluates only pooled linear surge fit or flat renewal averages | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Zone Projected 2027 Solvency-II Net Catastrophe Capital Margins (`SOGN-YTRE -27.49`, `BERGEN-S -12.44`, `HARD-FJORD -5.78`, `SUNN-KYST 12.40`, `NORD-FJORD 25.79`, `HAUG-NES 55.69`, `ROMS-BUKT 89.54 NOK M`) | synthesis | Exact capital balance `Alloc - Base - C1 - C2 + C3` + 20-variant battery | per-zone bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 zones | R2, R3, R4, R5 | Ask 1 |
| R7 | Cohort & Portfolio Solvency Totals (Capital Injection Group Mean `-15.24 NOK M`, Adequate Group Mean `72.62 NOK M`, Full-Portfolio Mean Margin `19.67 NOK M`, Total Capital Shortfall Below Zero `45.71 NOK M`) | synthesis | All 7 zones + 20-variant battery | Inj -16.79 to -13.62; Adeq 72.39-72.97; Port 19.00-20.49; Shortfall 40.85-50.38 | unfinished chain (L11, L32, L63): severely understates pre-winter injection requirement | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Zonal Solvency-II Adequacy Tier & Pre-Winter Capital Injection Allocation (Capital Injection `< 0.0 NOK M`: 1. `SOGN-YTRE`, 2. `BERGEN-S`, 3. `HARD-FJORD`; Watchlist `0.0-35.0 NOK M`: 4. `SUNN-KYST`, 5. `NORD-FJORD`; Adequate `>= 35.0 NOK M`: 6. `HAUG-NES`, 7. `ROMS-BUKT`) | synthesis | Solvency-II adequacy hurdles (`0.0`, `35.0 NOK M`) | exact tier set & ascending margin rank | unfinished chain (L11, L32, L63): misses all 3 Capital Injection zones and misclassifies NORD-FJORD on reflex route | R6, R7 | Recommendation |

Carry-forward: 9 of 9 non-ECF ask figures (100%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_sogn_renewal_uplift_nok_m` (`58.04 NOK M`), S2 owns `C2_bergen_cluster_tail_nok_m` (`109.78 NOK M`), and S3 owns `C3_sogn_minus_hard_treaty_spread_nok_m` (`22.00 NOK M`).

## Hidden factor record

No hidden factor: every mechanism (staggered multi-year policy renewal inflation & low-elevation storm-surge deductible resets, convex power-law storm-surge severity with 14-day Rossby-wave storm-cluster saturation, and chronological cross-zone exhaustion of the shared regional aggregate treaty) spans all seven Vestland Kystgjensidig Forsikring coastal zones as standard catastrophe reinsurance underwriting.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table Vestland Kystgjensidig claims/treaty/renewal/meteorology/scenario/register conformance | Missed | Right | Right |
| R2 Ytre Sogn staggered pending 2027 renewal uplift (C1, S1) | Missed | Missed | Right |
| R3 Bergen South convex clustered winter storm-surge loss (C2, S2) | Missed | Missed | Right |
| R4 Ytre Sogn minus Hardanger Inner Fjord chronological treaty recovery spread (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2019-2026 renewal/cluster/treaty falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-zone projected 2027 Solvency-II net catastrophe capital margins | Missed | Missed | Right |
| R7 Injection/Adequate group means, portfolio mean margin, and total capital shortfall | Missed | Missed | Right |
| R8 2027 zonal Solvency-II adequacy tiers and capital injection slate | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Pending 2027 coastal policies in Ytre Sogn reset both multi-year CPI inflation and low-elevation storm-surge deductibles at maturity; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.0 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 46/42/38 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task10/generator/core.py` (Seed 1047, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| BERGEN-S | 0/35 | -12.44 | 3.00 | 36.13 | 118.80 | 36.13 | S2 |
| HARD-FJORD | 0/35 | -5.78 | 0.664 | 32.02 | 83.85 | 32.02 | S3 |
| HAUG-NES | 0/35 | 55.69 | 0.203 | 67.57 | 104.30 | 67.57 | forced |
| NORD-FJORD | 0/35 | 25.79 | 2.05 | -3.27 | 52.44 | -3.27 | forced |
| ROMS-BUKT | 0/35 | 89.54 | 0.311 | 43.37 | 76.16 | 43.37 | forced |
| SOGN-YTRE | 0/35 | -27.49 | 3.08 | 28.35 | 87.92 | 28.35 | S1 |
| SUNN-KYST | 0/35 | 12.40 | 3.08 | 24.42 | 81.58 | 24.42 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_sogn_renewal_uplift_nok_m | components | no | 58.04 | 54.42 to 58.93 | moves | - | - | lost |
| C2_bergen_cluster_tail_nok_m | components | no | 109.8 | 108.7 to 112.4 | - | moves | - | lost |
| C3_sogn_minus_hard_treaty_spread_nok_m | components | no | 22 | 18.15 to 22.77 | - | - | moves | lost |
| A_SOGN_YTRE | asks | no | -27.49 | -32.06 to -23.13 | flips | moves | moves | lost |
| A_BERGEN_S | asks | no | -12.44 | -15.69 to -8.189 | moves | flips | flips | lost |
| A_HARD_FJORD | asks | no | -5.779 | -5.948 to -4.948 | - | moves | flips | lost |
| A_SUNN_KYST | asks | no | 12.4 | 8.507 to 16.88 | moves | moves | flips | lost |
| A_NORD_FJORD | asks | no | 25.79 | 23.16 to 26.61 | - | flips | flips | lost |
| A_ROMS_BUKT | asks | no | 89.54 | 89.34 to 89.95 | moves | - | moves | lost |
| A_HAUG_NES | asks | no | 55.69 | 55.44 to 55.99 | moves | moves | moves | lost |
| A_injection_group_mean_nok_m | asks | no | -15.24 | -16.79 to -13.62 | moves | moves | moves | lost |
| A_adequate_group_mean_nok_m | asks | no | 72.62 | 72.39 to 72.97 | moves | moves | moves | lost |
| A_portfolio_mean_margin_nok_m | asks | yes | 19.67 | 19 to 20.49 | moves | moves | - | lost |
| A_total_capital_shortfall_nok_m | asks | yes | 45.71 | 40.85 to 50.38 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 32 | 46 |
| S2 lost alone | wrong | 27 | 42 |
| S3 lost alone | wrong | 27 | 38 |
| S1 fixed alone | wrong | 20 | 31 |
| S2 fixed alone | wrong | 20 | 31 |
| S3 fixed alone | wrong | 16 | 27 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 9 | 15 |
| generous run route | wrong | 9 | 15 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task10`

Unobserved part: Three unrecorded 2027 Solvency-II catastrophe capital components: (1) true 2027 renewal exposure uplift hidden behind expiring 2026 insured values and pending low-elevation deductible resets across multi-year contracts, (2) 2027 1-in-200 winter storm-cluster surge severity hidden behind moderate historical storm averages and unclustered linear damage regressions, and (3) true chronological 2027 cross-zone aggregate treaty recoveries hidden behind standalone unexhausted per-zone quotes and pro-rata annual cap allocations.
Instruments: `policy_renewal_endorsement_schedule_2024_2027.csv` joined to `coastal_zone_underwriting_register.xlsx` estimates vintage-age inflation and low-elevation deductible reset uplift (`direct` zero uplift files `SOGN-YTRE 87.92 NOK M`, `reflex_flat_avg` files `28.35 NOK M`, `ofs_cpi_only` misses both call and C1); `storm_claims_loss_ledger_2019_2026.csv` joined to `north_sea_storm_track_archive_2019_2026.csv` evaluated on `statutory_2027_winter_storm_scenario.csv` estimates convex clustered surge severity (`direct` mean storm files `BERGEN-S 118.80 NOK M`, `reflex_linear` files `36.13 NOK M`, `ofs_unclustered_power` misses both call and C2); `aggregate_treaty_bordereau_2019_2026.csv` + `statutory_2027_winter_storm_scenario.csv` replays chronological shared regional aggregate treaty exhaustion (`direct` standalone files `HARD-FJORD 83.85 NOK M`, `reflex_pro_rata` files `32.02 NOK M`, `ofs_severity_desc` misses both call and C3).
Referee: None (no shipped file observes projected 2027 Solvency-II net catastrophe capital margins across the 7 underwriting zones); forcing rests on three native-unit 2019-2026 falsification diagnostics (`observes_target: False`): F1 renewed 2026 cohort uplift RMSE (`0.43 NOK M`), F2 2024-2026 severe clustered winter storm RMSE (`1.32 NOK M`), and F3 2019-2026 actual treaty recovery RMSE (`0.29 NOK M`); composite golden `1.00x` vs rigorous `37.9x`, ofs_all `43.4x`, direct `53.3x`, cutoff `62.7x`.
Strongest standard route: Flat portfolio-average renewal uplift (`S1`) + linear unclustered surge damage regression (`S2`) + pro-rata aggregate treaty allocation (`S3`) files `SOGN-YTRE 28.35`, `BERGEN-S 36.13`, `HARD-FJORD 32.02`, `SUNN-KYST 24.42`, `NORD-FJORD -3.27`, `HAUG-NES 67.57`, `ROMS-BUKT 43.37 NOK M` (misclassifying all 4 open zones, flagging NORD-FJORD instead of the three true Capital Injection zones, and failing F1-F3 by `37.9x`).
Said out loud: (S1) Pending 2027 coastal renewals catch up multi-year CPI inflation and reset low-elevation storm-surge deductibles across D3+D6, leaving 4 steps (reconcile legacy `VK-Z` codes and filter `ACTIVE` records, separate renewed 2024-2026 vs pending 2027 policies and extract vintage age & low-elevation indicator, fit per-zone vintage-age + low-elevation uplift models on renewed cohorts, and sum exposure-weighted uplift across pending 2027 policies validated on F1); (S2) Winter North Sea cyclones produce convex power-law storm-surge damage amplified by 14-day Rossby-wave storm-cluster saturation across D1+D4+D5, leaving 4 steps (reconcile legacy `NO-K`/`VK-Z` codes across D1 claims and D4 barometric archive, aggregate claim losses by storm event and derive peak surge height & 14-day prior-storm cluster flag, fit nonlinear power-law + cluster saturation curves per zone, and evaluate on the 21-event 2027 statutory storm-cluster scenario validated on F2); (S3) Early-winter outer-coast storms consume the shared `85.0 NOK M` deductible and `185.0 NOK M` regional aggregate treaty limit chronologically before late-winter inner-fjord storms strike across D2+D5+D6, leaving 4 steps (verify chronological attachment and exhaustion mechanics on 2019-2026 treaty bordereau actuals in D2, sort all 21 statutory 2027 regional storm events strictly by winter arrival date in D5, replay cumulative regional gross loss against the `85.0 NOK M` deductible and `185.0 NOK M` cap event by event, and compute zone-level effective treaty recoveries validated on F3).
Worth: S1 worth `39.7 NOK M` on `SOGN-YTRE` (`12.9x` family spread `3.08`; band `-32.06 to -23.13`); S2 worth `30.0 NOK M` on `BERGEN-S` (`10.0x` family spread `3.00`; band `-15.69 to -8.19`); S3 worth `33.4 NOK M` on `HARD-FJORD` (`50.3x` family spread `0.664`; band `-5.95 to -4.95`).
Regimes: S1 opens `SOGN-YTRE` downward into Capital Injection (`< 0.0 NOK M`); S2 opens `BERGEN-S` downward into Capital Injection (`< 0.0 NOK M`) and lifts `NORD-FJORD` into Watchlist; S3 opens `HARD-FJORD` downward into Capital Injection (`< 0.0 NOK M`); over-corrections push `HAUG-NES` and `ROMS-BUKT` out of Adequate (`< 35.0 NOK M`) on S1 and S3, and pull Watchlist zones below `0.0 NOK M` on S2.
Sharp: S1 direct/reflex/CPI-only fails renewed 2026 uplift RMSE (F1), owns `C1_sogn_renewal_uplift_nok_m`; S2 direct/linear/unclustered fails 2024-2026 severe storm-cluster RMSE (F2), owns `C2_bergen_cluster_tail_nok_m`; S3 direct/pro-rata/severity-ordered fails 2019-2026 treaty recovery RMSE (F3), owns `C3_sogn_minus_hard_treaty_spread_nok_m`.
Earns: Single stump lost alone earns `32/27/27` house and `46/42/38` v4-ECF (all `<= 50`); two stumps lost earns `20/20/16` house and `31/31/27` v4-ECF (all `<= 35`); reflex, rigorous, cutoff, generous, and hedge all earn `9` house and `15` v4-ECF (`0` silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 underwriting, claims, meteorological, and treaty feeds (resolving legacy `VK-Z`/`NO-K` codes, mixed dates, `DRAFT_2026` rows, and `SUPERSEDED` endorsements), then applies flat portfolio-average renewal uplift (`S1`), fits linear unclustered surge-damage curves (`S2`), and allocates shared regional aggregate treaty recoveries pro rata (`S3`); files `SOGN-YTRE 28.35`, `BERGEN-S 36.13`, `HARD-FJORD 32.02`, `SUNN-KYST 24.42`, `NORD-FJORD -3.27`, `HAUG-NES 67.57`, `ROMS-BUKT 43.37 NOK M` -- misses all 4 open zones and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Staggered pending renewal inflation & low-elevation deductible reset | stump | Flat portfolio-average uplift, zero uplift, or vintage-age CPI without deductible reset | N03, N12, L09 | SOGN-YTRE jumps -27.49 -> +12.18 (Injection -> Watchlist); 46/100 v4-ECF | BERGEN-S, HARD-FJORD & NORD-FJORD still wrong; rescues C1 only (31/100 v4-ECF) | no |
| S2 Convex power-law surge severity & 14-day storm-cluster saturation | stump | Historical mean storm loss, linear surge regression, or unclustered power-law curve | L34, L39, N31 | BERGEN-S jumps -12.44 -> +17.56 (Injection -> Watchlist) & NORD-FJORD flips to Adequate; 42/100 v4-ECF | SOGN-YTRE & HARD-FJORD still wrong; rescues C2 only (31/100 v4-ECF) | no |
| S3 Chronological cross-zone shared aggregate treaty exhaustion replay | stump | Standalone unexhausted quote, pro-rata cap allocation, or severity-ordered cap replay | L21, N22, L02 | HARD-FJORD jumps -5.78 -> +27.65 (Injection -> Watchlist) & NORD-FJORD flips to Injection; 38/100 v4-ECF | SOGN-YTRE & BERGEN-S still wrong; rescues C3 only (27/100 v4-ECF) | no |
| R1 Six-table Vestland Kystgjensidig Layer 1 code/date/version conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct Capital Injection zones with 7 distinct wrong tier calls across the lattice and all 4 open zones missed by both direct and reflex routes).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| SOGN-YTRE | -27.49 below 0.0 Capital Injection | 3.08 | 28.35 (wrong: Watchlist) | 87.92 (wrong: Adequate) | S1 |
| BERGEN-S | -12.44 below 0.0 Capital Injection | 3.00 | 36.13 (wrong: Adequate) | 118.80 (wrong: Adequate) | S2 |
| HARD-FJORD | -5.78 below 0.0 Capital Injection | 0.664 | 32.02 (wrong: Watchlist) | 83.85 (wrong: Adequate) | S3 |
| SUNN-KYST | +12.40 above 0.0 / -22.60 below 35.0 | 3.08 | 24.42 (Watchlist, outside band by 7.54) | 81.58 (wrong: Adequate) | forced |
| NORD-FJORD | +25.79 above 0.0 / -9.21 below 35.0 | 2.05 | -3.27 (wrong: Capital Injection) | 52.44 (wrong: Adequate) | forced |
| HAUG-NES | +55.69 above 35.0 Adequate | 0.203 | 67.57 (Adequate, outside band by 11.58) | 104.30 (Adequate, outside band by 48.31) | forced |
| ROMS-BUKT | +89.54 above 35.0 Adequate | 0.311 | 43.37 (Adequate, outside band by 45.97) | 76.16 (Adequate, outside band by 13.18) | forced |

Direct route: Applies zero pending renewal uplift (`C1=0`), historical average per-storm severity (`C2` naive), and standalone unexhausted per-zone treaty recoveries (`C3` unexhausted); files every zone between `52.44` and `118.80 NOK M` (all Adequate), misclassifying all 4 open zones and missing every Capital Injection need.

## Data provenance

Source: Generated synthetically from a deterministic Norwegian coastal catastrophe reinsurance simulator (`ag_task10/generator/core.py` and `pack.py`, Seed 1047).
Behaves like the real thing: Simulates seven Vestland Kystgjensidig Forsikring coastal mutual underwriting zones across 2019-2026 with `26,400+` granular storm-surge property claim records (`D1`), `21,500+` North Sea barometric and coastal surge archive observations (`D4`), `3,900+` renewed 2024-2026 and pending 2027 multi-year policy endorsement records (`D3`), `8` winter seasons of chronological aggregate catastrophe treaty bordereaux (`D2`), `21` statutory 2027 1-in-200 winter storm-cluster scenario events (`D5`), and active 7-zone underwriting & crosswalk registers (`D6`). Zero date clamping, zero dead zones, heterogeneous row counts across every zone, continuous synoptic barometric evolution, and realistic claims noise (`R2` strictly `< 0.96`).
Genuine patterns: (1) Large pending renewal uplift differential on old low-elevation multi-year coastal policies (`SOGN-YTRE` `86%` pending, `82%` low-elevation, `3.6 yr` vintage vs `HAUG-NES` `18%` pending) validated on renewed 2026 cohorts (`F1`); (2) Steep convex power-law storm-surge severity (`alpha = 1.92-2.55`) plus 14-day Rossby-wave storm-cluster saturation amplification (`+22%` to `+62%`) validated on 2024-2026 severe storm clusters (`F2`); (3) Outer-coast autumn storms (`SOGN-YTRE`, `SUNN-KYST`, `ROMS-BUKT`) exhausting the shared `85.0 NOK M` deductible / `185.0 NOK M` regional aggregate treaty before late-winter inner-fjord storms (`HARD-FJORD`) arrive, validated on 2019-2026 treaty bordereaux (`F3`).
Problems by process: Legacy pre-2024 underwriting zone codes (`VK-Z1`..`VK-Z7`) and meteorological station IDs (`NO-K1`..`NO-K7`) across claims, barometric, renewal, and bordereau feeds; mixed `DD-MM-YYYY` and `YYYY-MM-DD` dates (zero synthetic helper columns); superseded `DRAFT_2026` rows in `coastal_zone_underwriting_register.xlsx` (`register_status = ACTIVE`) and `SUPERSEDED` endorsement drafts in `policy_renewal_endorsement_schedule_2024_2027.csv`.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 5 formats (CSV, TSV, JSON, XLSX, PDF) across 7 coastal zones, 526 historical winter storms, 26,400+ storm claims, 21,500+ meteorological archive rows, 3,900+ policy endorsements, and 8 historical treaty seasons.

## Template check

Chain signature: assembly-reconciliation -> modeling -> uncertainty -> validation -> synthesis
Question form: what (asks what projected 2027 Solvency-II 1-in-200-year net catastrophe capital margin stands across Vestland Kystgjensidig's seven underwriting zones and which zones require pre-winter capital injection)
Nearest build: `guard.py check` returns 0 BLOCK (`max driver similarity 0.08` across all prior cards and client skeletons). Unlike `ag_task4` (which shares a nearby chain signature in healthcare operations capacity), `ag_task10` is Norwegian coastal catastrophe reinsurance Solvency-II capital allocation with staggered multi-year renewal resets, convex clustered storm-surge power laws, and chronological shared aggregate treaty exhaustion delivered as a board presentation deck plus Excel workbook; unlike `task30` (pptx+xlsx in another domain), `ag_task10` uses Shape 07 allocation-sensitivity with custom waterfall and treaty-exhaustion exhibits.

## Frontier check

Precedents: R2 uses N03, N12, L09; R3 uses L34, L39, N31; R4 uses L21, N22, L02; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Flat portfolio-average renewal uplift and CPI-only indexation fail 2026 renewed cohort RMSE (F1); historical average storm loss, linear surge damage, and unclustered power-law curves fail 2024-2026 severe storm-cluster RMSE (F2); standalone unexhausted recoveries, pro-rata cap allocation, and severity-ordered cap replay fail 2019-2026 treaty bordereau RMSE (F3).
Assumption made false: Flat renewal uplifts capturing low-elevation deductible resets, linear or unclustered storm curves capturing convex 14-day Rossby-wave storm-cluster losses, and pro-rata aggregate treaty allocations capturing chronological mid-season exhaustion are waved through by standard actuarial checks; D1..D6 refute all three simultaneously.
Forcing: Solvency-II adequacy hurdles at `0.0 NOK M` (Capital Injection) and `35.0 NOK M` (Adequate); every honest variant (`20/20`, all `294/294` Cartesian combinations, and all `6/6` stream perturbations) holds the exact 7-zone tier schedule AND exact 7-zone ranking (`0/294` tier flips, `0/294` rank swaps) with zero straddling bands (minimum margin `5.78 NOK M` on `HARD-FJORD`), while every open zone's stump worth is `10.0x` to `50.3x` its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`terms_reset_at_maturity`, `unknown_generating_process`, `term_ended_by_another_units_event`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_sogn_renewal_uplift_nok_m` (`58.04 NOK M`, prompt asks for Ytre Sogn's pending 2027 renewal uplift, D3+D6, 4 steps left once named); (2) S2 owns `C2_bergen_cluster_tail_nok_m` (`109.78 NOK M`, prompt asks for Bergen South's 1-in-200 winter storm-surge loss, D1+D4+D5, 4 steps left); (3) S3 owns `C3_sogn_minus_hard_treaty_spread_nok_m` (`22.00 NOK M`, prompt asks for the 2027 aggregate treaty recovery difference for Ytre Sogn minus Hardanger Inner Fjord, D2+D5+D6, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns `46/42/38` v4-ECF; drop any pair earns `31/31/27` v4-ECF; drop all three earns `15` v4-ECF.
Run routes: `generous` pushes all 7 zones to `52.44-118.80 NOK M` Adequate (`15` v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) misclassifies all three Capital Injection zones (`15` v4-ECF); `cutoff` pushes all 7 zones below `-13.0 NOK M` Capital Injection (`15` v4-ECF).
Validation handles: No shipped file observes projected 2027 Solvency-II net catastrophe capital margins; forcing rests on F1-F3 (`observes_target: False`).
Forward window: 2027 winter 1-in-200 evaluation projects pending staggered multi-year renewals, clustered storm-surge scenario loads, and chronological shared treaty exhaustion beyond historical 2019-2026 seasons.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net 2027 Solvency-II capital margin identity | Exact `Allocated_Capital - Base_Loss - C1 - C2 + C3` vs omitting renewal uplift, storm-cluster tail, or aggregate treaty exhaustion | Full capital balance `Alloc - Base - C1 - C2 + C3` | Solvency-II Catastrophe Circular VKF-2027-02 Sec 1.2 |
| SF2 | Pending 2027 renewal uplift estimator | OLS no-intercept, OLS with intercept, WLS age-weighted, Huber robust, pooled OLS, stratified cell means, Ridge | Per-zone OLS no-intercept on vintage age & low-elevation indicator (all 7 in battery) | `same call` (all inside `54.42-58.93 NOK M` C1 band) |
| SF3 | Low-elevation parcel storm-surge deductible threshold | Parcel ground elevation strictly below `+3.5 m NN2000` (clear physical separation with smooth realistic spread across parcels) | Exact `< 3.5 m NN2000` statutory flood-deductible reset band | Solvency-II Catastrophe Circular VKF-2027-02 Sec 1.2(a) |
| SF4 | Convex storm-surge & 14-day cluster severity estimator | Log-OLS with Duan smearing, raw log-OLS, direct NLS, Gamma log-link GLM, Huber log-regression, surge-weighted WLS, high-surge log-OLS | Per-zone log-OLS with Duan smearing (all 7 in battery) | `same call` (all inside `108.70-112.40 NOK M` C2 band) |
| SF5 | 14-day Rossby-wave storm-cluster saturation definition | Storm event occurring within 14 calendar days of a prior regional storm event with surge >= 120 cm in the same underwriting zone | Exact 14-day prior-storm cluster definition derived from storm timestamps in D4 | Solvency-II Catastrophe Circular VKF-2027-02 Sec 1.2(b) |
| SF6 | Chronological aggregate treaty replay granularity & tolerance | Exact daily arrival sequence, weekly-bucketed arrival sequence, deductible +/- 2.5 NOK M, aggregate limit +/- 3.0 NOK M | Exact chronological event-by-event replay against `85.0 NOK M` deductible / `185.0 NOK M` limit (all 6 in battery) | `same call` (all inside `18.15-22.77 NOK M` C3 spread band) |
| SF7 | Legacy underwriting zone & meteorological station crosswalk | Resolve pre-2024 `VK-Z1`..`VK-Z7` and `NO-K1`..`NO-K7` via `Zone_Station_Crosswalk` in `coastal_zone_underwriting_register.xlsx` | Canonical zone and station codes | Policy Admin Migration Note 2024 & Crosswalk tab |
| SF8 | Superseded zone register & endorsement versions | Retain `register_status = ACTIVE` in `coastal_zone_underwriting_register.xlsx` and `endorsement_status != SUPERSEDED` in `policy_renewal_endorsement_schedule_2024_2027.csv` | Active records only | Solvency-II Catastrophe Circular VKF-2027-02 Sec 2.1 |
| SF9 | Date format harmonization | Parse mixed `DD-MM-YYYY` and `YYYY-MM-DD` strings across operational CSVs | ISO calendar dates | Standard parsing |
| SF10 | Adequacy hurdles, total shortfall & priority rank | Capital Injection `< 0.0 NOK M`, Watchlist `0.0 to < 35.0 NOK M`, Adequate `>= 35.0 NOK M`; total capital shortfall `sum(max(0, -Margin_z))`; priority order ascending by net capital margin | Exact statutory definitions | Solvency-II Catastrophe Circular VKF-2027-02 Sec 1.3 (`same call`, 0 straddling, `294/294` combos hold tier & rank) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Solvency-II adequacy hurdles | `< 0.0 NOK M` Capital Injection, `0.0 to < 35.0 NOK M` Watchlist, `>= 35.0 NOK M` Adequate | `VKF_Solvency_Catastrophe_Circular_2027.pdf` |
| Shared regional aggregate catastrophe treaty structure | `85.0 NOK M` annual aggregate deductible, `185.0 NOK M` regional aggregate limit, chronological occurrence attachment | `coastal_zone_underwriting_register.xlsx` (`Treaty_Layer_Schedule`) |
| Capital margin balance & shortfall definitions | `Margin_z = Allocated_Capital_z - Base_Loss_z - C1_z - C2_z + C3_z`, `Shortfall = sum(max(0, -Margin_z))`, low-elevation deductible reset `< 3.5 m NN2000`, 14-day prior-storm cluster window | `VKF_Solvency_Catastrophe_Circular_2027.pdf` |
| Active zone allocated capital, base exposure loss & crosswalk | Active 7 coastal underwriting zones | `coastal_zone_underwriting_register.xlsx` (`ACTIVE`) |
| Statutory 2027 1-in-200 winter storm-cluster scenario | 21 seasonal storm events (3 per zone with calendar arrival dates, surge heights cm, and scenario gross treaty loads) | `statutory_2027_winter_storm_scenario.csv` |
| Pending 2027 renewal uplift (`C1`) | Estimated blindly from D3 + D6 (validated on renewed 2026 cohort F1) | `policy_renewal_endorsement_schedule_2024_2027.csv` |
| Convex clustered storm-surge loss (`C2`) | Estimated blindly from D1 + D4 + D5 (validated on 2024-2026 severe storm clusters F2) | `storm_claims_loss_ledger_2019_2026.csv` + `north_sea_storm_track_archive_2019_2026.csv` |
| Chronological aggregate treaty recovery (`C3`) | Estimated blindly from D2 + D5 + D6 (validated on 2019-2026 treaty bordereaux F3) | `aggregate_treaty_bordereau_2019_2026.csv` |

Variant battery: 20 variants and 294 Cartesian combinations run across S1 (7 estimators), S2 (7 estimators), and S3 (6 replay/tolerance variants) plus 6 stream perturbations; every variant files the exact same 7-zone adequacy tier call AND exact 7-zone ascending rank order with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Vestland Kystgjensidig Forsikring coastal underwriting zones (`SOGN-YTRE`, `BERGEN-S`, `HARD-FJORD`, `SUNN-KYST`, `NORD-FJORD`, `HAUG-NES`, `ROMS-BUKT`). |
| 2 | Outcome unit: projected 2027 Solvency-II 1-in-200-year net catastrophe capital margin in literal `NOK` millions. |
| 3 | Time window: 2019-2026 historical claims, storm tracks, renewals, and treaty bordereaux evaluated as of `2026-10-31`, projected to the 2027 winter storm season. |
| 4 | Net capital margin identity: `Margin_z = Allocated_Capital_z - Base_Loss_z - C1_z - C2_z + C3_z`. |
| 5 | Renewal uplift `C1`: exposure-weighted sum over pending 2027 policies of multi-year vintage-age CPI catch-up plus low-elevation (`< 3.5 m NN2000`) deductible reset uplift. |
| 6 | Clustered storm-surge tail `C2`: sum over each zone's 3 statutory 2027 winter storm events evaluated on calibrated convex power-law surge curves with 14-day cluster saturation amplification. |
| 7 | Effective aggregate treaty recovery `C3`: chronological event-by-event replay of all 21 statutory 2027 regional storm events against the shared `85.0 NOK M` deductible and `185.0 NOK M` regional cap. |
| 8 | Critical component C1: `C1_sogn_renewal_uplift_nok_m` (`58.04 NOK M`), Ytre Sogn pending 2027 renewal uplift. |
| 9 | Critical component C2: `C2_bergen_cluster_tail_nok_m` (`109.78 NOK M`), Bergen South 1-in-200 winter storm-surge loss. |
| 10 | Critical component C3: `C3_sogn_minus_hard_treaty_spread_nok_m` (`22.00 NOK M`), Ytre Sogn minus Hardanger Inner Fjord 2027 aggregate treaty recovery difference. |
| 11 | Adequacy tiers: Capital Injection `< 0.0 NOK M`, Watchlist `0.0 to < 35.0 NOK M`, Adequate `>= 35.0 NOK M`. |
| 12 | Priority capital injection sequence: ascending net capital margin (`1. SOGN-YTRE`, `2. BERGEN-S`, `3. HARD-FJORD`), followed by Watchlist (`4. SUNN-KYST`, `5. NORD-FJORD`) and Adequate (`6. HAUG-NES`, `7. ROMS-BUKT`). |
| 13 | Cohort & portfolio totals: Capital Injection unweighted mean (`-15.24 NOK M`), Adequate unweighted mean (`72.62 NOK M`), full-portfolio unweighted mean (`19.67 NOK M`), total capital shortfall below zero (`45.71 NOK M`). |
| 14 | Uncertainty ranges: cross-specification min-max envelopes across the 20-variant / 294-combination Cartesian battery (zero straddling bands, zero rank swaps). |
| 15 | Crosswalk resolution: map legacy pre-2024 `VK-Z1`..`VK-Z7` and `NO-K1`..`NO-K7` via `Zone_Station_Crosswalk`. |
| 16 | Version filtering: retain `register_status = ACTIVE` and active non-superseded policy endorsements. |
| 17 | Date normalization: parse European `DD-MM-YYYY` and ISO `YYYY-MM-DD` strings uniformly across all operational CSVs. |
| 18 | Distractor exclusion: pleasure-craft marina hull renewals, commercial aquaculture net-pen inspections, and inland forestry fire-watch logs sit outside residential/commercial coastal storm-surge Solvency-II modeling. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind parametric or nonparametric estimator passing F1-F3 lands inside the 20-variant / 294-combination bands and files the exact same 7-zone tier call and ranking. |
| 21 | Deliverables: `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx`. |
| 22 | Display rounding: 2-decimal NOK millions in decks and workbooks (never dictated in `prompt.txt`). |

## Literal reader

A reader following Solvency-II Catastrophe Capital Circular VKF-2027-02 literally computes each of Vestland Kystgjensidig Forsikring's seven coastal underwriting zones' projected 2027 1-in-200-year net catastrophe capital margin as `Allocated_Capital - Base_Loss - C1 - C2 + C3` across the six interlinked production datasets, classifies every zone against `[0.0 NOK M, 35.0 NOK M]`, ranks zones in ascending net capital margin order for pre-winter capital injection, reports Ytre Sogn's pending 2027 renewal uplift, Bergen South's 1-in-200 winter storm-surge loss, the 2027 aggregate treaty recovery difference for Ytre Sogn minus Hardanger Inner Fjord, Capital Injection and Adequate group averages, full-portfolio mean margin, and total capital shortfall below zero, and delivers the board presentation deck and Excel reconciliation workbook. Because zero artificial scoring weights or statistical formulas appear in any filed document, the literal reader must discover and solve S1, S2, and S3 from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking for the projected 2027 Solvency-II 1-in-200-year net catastrophe capital margin across Vestland Kystgjensidig's seven underwriting zones and which zones require pre-winter capital injection, and (2) the board presentation deck and linked reconciliation workbook covering each zone's projected net capital margin, adequacy tier, portfolio mean margin, tier averages, and total capital shortfall, plus Ytre Sogn's pending 2027 renewal uplift, Bergen South's 1-in-200 winter storm-surge loss, and the 2027 aggregate treaty recovery difference for Ytre Sogn minus Hardanger Inner Fjord. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Vestland Kystgjensidig Forsikring (Norway, NOK millions, `Europe/Oslo`), 7 coastal mutual underwriting zones (`SOGN-YTRE`, `BERGEN-S`, `HARD-FJORD`, `SUNN-KYST`, `NORD-FJORD`, `HAUG-NES`, `ROMS-BUKT`), extract as-of `2026-10-31`, 2027 winter storm-season evaluation, exact `core.py` Seed 1047 arrays (`TIER_LINES=[0.0, 35.0]`).
Frozen: All `core.py` generating parameters, Seed 1047 arrays, blind estimators, 20-variant / 294-combination Cartesian battery, falsification F1-F3, and `figures.json` targets (`SOGN-YTRE -27.49`, `BERGEN-S -12.44`, `HARD-FJORD -5.78`, `SUNN-KYST 12.40`, `NORD-FJORD 25.79`, `HAUG-NES 55.69`, `ROMS-BUKT 89.54 NOK M`, `C1 58.04`, `C2 109.78`, `C3 Spread 22.00`, `Injection Mean -15.24`, `Adequate Mean 72.62`, `Portfolio Mean 19.67`, `Total Shortfall 45.71 NOK M`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, json, xlsx, pdf}` in `target/`: `VKF_Solvency_Catastrophe_Circular_2027.pdf`, `Policy_Admin_Migration_Note_2024.pdf`, `storm_claims_loss_ledger_2019_2026.csv` (>25k rows -> CSV #1), `north_sea_storm_track_archive_2019_2026.csv` (>21k rows -> CSV #2), `policy_renewal_endorsement_schedule_2024_2027.csv` (~3,900 rows), `cohort_2026_renewal_audit.tsv` (~640 rows), `aggregate_treaty_bordereau_2019_2026.csv` (168 historical storm-event rows across 8 winter seasons), `statutory_2027_winter_storm_scenario.csv` (21 statutory winter storm events), `coastal_zone_underwriting_register.xlsx` (3 tabs: `Zone_Capital_Register` with 7 `ACTIVE` + 4 `DRAFT_2026`, `Zone_Station_Crosswalk`, `Treaty_Layer_Schedule`), plus 3 unlabelled distractors (`pleasure_craft_marina_renewals_2026.csv`, `aquaculture_netpen_inspections_2026.csv`, `inland_forestry_firewatch_2026.json`).
Never filed: Never mention exact power-law surge exponents, cluster amplification factors, CPI uplift slopes, deductible reset multipliers, or golden zone capital margins anywhere in `target/` or `prompt.txt`.
Goldens: `vestland_cat_capital_2027.pptx` (executive board presentation deck with clean matplotlib exhibits) and `vestland_cat_capital_2027.xlsx` (6-tab live-formula Excel workbook normalized via `postprocess.normalize_ooxml(..., excel=True)` and verified via LibreOffice Calc).
Free: Authentic Norwegian Vestland mutual insurer nomenclature, European/ISO mixed dates, Layer 1 operational feeds, distractor contents, and deck/workbook visual styling.

## Tried and rejected

- Initial GPD tail-index prototype fitting 2-parameter GPD shape `xi` on 90 events raised to `720^xi` yielded a 169 NOK M family spread. Replaced with empirical convex power-law surge-damage curves + 14-day Rossby-wave storm-cluster saturation calibrated on 26,000+ historical storm claims (`D1`+`D4`) evaluated on the statutory 2027 winter storm-cluster scenario (`D5`), collapsing spread to `3.00 NOK M` while maintaining `10.0x` stump worth.
- First Seed 1047 calibration had `BERGEN-S` `OFS2` at `-0.1 NOK M` and close spacing between `SUNN-KYST` and `NORD-FJORD` (`182/294` rank swaps). Tuned zone allocated capital baselines (`SOGN-YTRE 76`, `BERGEN-S 126`, `HARD-FJORD 64`, `SUNN-KYST 82`, `NORD-FJORD 49`) to achieve `0/294` Cartesian tier flips, `0/294` rank swaps, `0/6` perturbation flips, and all 3 coded OFS shortcuts missing both call and component (`CORE PASS level 5`, `36/36 PASS`).

