# ag_task11: Alpenmilch & Feinkost Genossenschaft 2027 National Dairy Trade-Promotion Rollout

## Draw

Subdomain: Brand, Campaign & Ad-Effectiveness Measurement
Analysis type: Experiment Design & Causal Inference
Answer shape: A flagged set (Shape 05)
Weight: Measurement: measuring projected 2027 incremental net trade-promotion contribution margin (literal EUR thousands) and rollout authorization across seven Austrian branded-dairy retail partner banners through six interlinked POS scanner, commodity cost-shock, multi-channel shelf-tag, control-store audit, chilled cold-store staging, and banner-master feeds with zero artificial scoring weights; differs from recent builds (ag_task9 validation hydrology, ag_task10 allocation actuarial catastrophe reinsurance, task32 modeling).
Data-native sentence: Reported pilot promotional lift figures across seven Austrian retail partner banners misstate projected 2027 incremental net trade-promotion contribution margin because account teams deepen off-invoice trade discounts during positive demand spikes biasing OLS elasticity upward unless instrumented via farm-gate raw-milk and packaging cost shocks, brand-app cashback pilots omit shelf-tag margin dilution across loyalty and anonymous cash baskets, and chilled-dairy cold stores ring-fence staging bays for pre-booked seasonal exports capping peak promotional fulfillment.
People: Lukas Gruber, Katharina Bauer, Stefan Hofer, Miriam Pichler, Florian Leitner, Hannah Moser

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Endogenous promo-timing OLS bias unwound via farm-gate raw-milk and packaging resin cost-shock 2SLS IV (`endogenous_supply_instrument`) | L09, L10, N12: fitting OLS or seasonal fixed-effects regressions directly on endogenous trade discount depth predicts causal incremental promotional volume margin | `retail_pos_weekly_scans_2024_2026.csv` joined to `dairy_commodity_cost_shocks_2024_2026.csv` validated on exogenous wholesale pass-through test weeks (`F1`) | none | kept |
| S2 Multi-channel shelf-tag margin dilution across brand-app, retailer-loyalty, and anonymous cash/card POS baskets (`experiment_reaches_one_reader`) | L02, N03, L21: projecting brand-app cashback pilot economics or omitting anonymous cash shoppers measures banner-wide shelf-tag margin giveaway | `multichannel_shelftag_baskets_2025_2026.csv` combined with banner channel mix in `retail_partner_banner_master.xlsx` validated on 2026 shelf-tag control-store audits (`F2`) | none | kept |
| S3 Weekly chilled cold-store staging headroom net of ring-fenced pre-booked seasonal export bay holds (`capacity_held_for_planned_use`) | L34, L39, N31: measuring promotional fulfillment headroom against gross physical cold-store capacity or deducting flat annual-average export volume captures peak-week stockout shortfalls | `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv` replayed week by week over the 12-week 2027 campaign after deducting ring-fenced seasonal export bay holds, validated on 2025-2026 weekly stockout actuals (`F3`) | none | kept |
| S4 Regional delivery-fleet diesel surcharge variance across Alpine passes | N01: uniform alpine transport surcharge scales promo costs evenly | `retail_partner_banner_master.xlsx` | 9, 13, 15 (no open banner) | dropped |

## Deep reasoning

Task type: brand-campaign-ad-effectiveness-measurement (Experiment Design & Causal Inference)
Domain test: Every decisive calculation is quantitative consumer-packaged-goods trade-promotion causal analytics measured in literal `EUR` thousands: 2SLS instrumental-variable promotional demand elasticity using exogenous farm-gate raw-milk and packaging-resin cost shocks (`C1`), multi-channel inframarginal shelf-tag margin dilution spanning brand-app, retailer-loyalty, and anonymous cash POS shoppers (`C2`), and weekly chilled-dairy cold-store staging shortfall costs after deducting ring-fenced pre-booked seasonal export bay holds (`C3`).
Swap: Replacing Austrian dairy POS scanner lifts, raw-milk spot cost instruments, brand-app vs shelf-tag retail channel pass-through, and chilled cold-store export bay holds with software trials or bond yields destroys every economic identity and unit in the pack.
Where the weight sits: Unwinding six tightly interlinked production datasets (`D1..D6`: `25,700+` weekly retail POS scanner observations across 7 Austrian partner banners with legacy `AF-B` banner re-keying, `6,400+` exogenous farm-gate raw-milk spot and packaging resin cost-shock observations, `22,000+` multi-channel store-week shelf-tag basket dilution observations across brand-app, loyalty, and anonymous cash POS channels, `224` exogenous wholesale pass-through holdout weeks & `7` 2026 shelf-tag control-store audits, `448` historical 2025-2026 weekly chilled cold-store bay occupancy/export-hold/stockout logs plus `84` weekly 2027 campaign staging schedule rows, and the active 7-banner master workbook) through exact trade-promotion contribution margin accounting (`Net_Margin_b = C1_b - C2_b - C3_b - Fixed_Trade_Fee_b`), validated on three native-unit 2024-2026 diagnostics (`F1` exogenous cost-shock lift RMSE, `F2` 2026 control-store shelf-tag subsidy RMSE, `F3` 2025-2026 weekly stockout pallet RMSE), with zero artificial scoring weights.
Layer 1: Legacy pre-2025 partner banner codes (`AF-B1`..`AF-B7`) and regional cold-store depot IDs (`AT-W1`..`AT-W7`) across POS, cost-shock, channel, and staging feeds resolved via `Banner_Depot_Crosswalk` in `retail_partner_banner_master.xlsx`, mixed European `DD-MM-YYYY` and ISO `YYYY-MM-DD` date strings across all operational CSVs (zero synthetic helper columns), superseded `DRAFT_2026` rows in `retail_partner_banner_master.xlsx` (`register_status = ACTIVE`), and `CANCELLED` draft campaign rows in `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv`; none decides any partner banner tier alone.
Not one thing: Even if a run executes exact 2SLS commodity-cost IV demand elasticity (`S1`, worth `179.3 EUR k` on `WIEN-OST`), it still misses `GRAZ-STEI` (`S2`) and `INNS-TIR` (`S3`), misses `C2` and `C3`, and scores `27/100` under v4-ECF.
One-fact test: Telling a run that account managers time deep discounts onto positive demand spikes in `WIEN-OST` (`S1`) rescues only R2 / `C1_wien_iv_promo_margin_eur_k` (1 of 8 results) and still leaves 4 analytical steps (reconcile legacy `AF-B` codes across POS and commodity-cost logs, align store-week scanner lift and discount depth to exogenous raw-milk and packaging cost shocks, estimate 2SLS causal demand elasticity controlling for seasonal demand cycles, and translate causal lift into 12-week net promotional volume margin validated on `F1`); every coded one-fact shortcut (`ofs_ols_fe`, `ofs_no_cash`, `ofs_annual_avg_export`) fails both the rollout call and its own component band.
Not semantics: Every figure is a literal trade-promotion profit, margin, dilution, or shortfall cost in `EUR` thousands from exact promotional contribution balance (`C1 - C2 - C3 - Fixed_Fee`). Zero artificial scoring weights exist anywhere.
Not rule application: Trade-Promotion Rollout Governance Standard AFG-2027-01 states only the financial definitions (authorization hurdles at `0.0 EUR k` Hold and `120.0 EUR k` Authorize, 12-week campaign contribution margin balance, total positive-banner profit `sum(max(0, Net_Margin_b))`, and active register scope) while prescribing zero IV estimator, robust location estimator, or staging smoothing rule.
Estimand: Projected 2027 12-week incremental net trade-promotion contribution margin (`EUR` thousands) for each of Alpenmilch & Feinkost Genossenschaft's seven Austrian retail partner banners (`Net_Margin_b = C1_b - C2_b - C3_b - Fixed_Trade_Fee_b`), classified against `[0.0, 120.0] EUR k` (`Hold`, `Conditional Pilot`, `Authorize`).
No decoy: No shipped document endorses a wrong rollout slate, recommends a flawed shortcut, or plants a defect; every scanner record, commodity cost shock, basket channel audit, and cold-store staging log reflects one commercially consistent Austrian dairy portfolio.
No replay: No banner's 2027 net promotional contribution margin copies a 2026 app pilot report or raw POS lift; every figure combines 2SLS causal volume lift, full three-channel shelf-tag margin dilution, and weekly chilled cold-store staging replay net of seasonal export holds.
Pinned: Across 18 blind specification variants and all 216 Cartesian combinations (`6 S1 x 6 S2 x 6 S3`) spanning parametric and nonparametric estimators (S1: 2SLS 2-IV, 2SLS single raw-milk IV, 2SLS without seasonality, split-sample LIML approximation, reduced-form Wald ratio, control-function Huber; S2: three-channel mean, median, 10% trimmed mean, Huber robust, recent-30-store mean, time-weighted WLS; S3: exact weekly replay, biweekly smoothed replay, capacity +/- 3 pallets, empirical shortfall slope calibration, p75 occupancy buffer), every single combination (`216/216`) files the exact same 7-banner authorization tier call AND exact same 7-banner margin ranking (`0/216` tier flips, `0/216` rank swaps) alongside `0/6` stream perturbation flips, while every rival shortcut fails native-unit 2024-2026 falsification F1-F3 by `11.5x` to `25.8x`.
Run forecast: Runs are expected to lose R2 via method shortcut (OLS or seasonal fixed-effects regressions without commodity-cost IV pushing `WIEN-OST` out of Hold), R3 via dismissed own evidence / method shortcut (projecting app-only cashback dilution or omitting anonymous cash POS baskets pushing `GRAZ-STEI` out of Hold), R4 via method shortcut (using gross physical cold-store headroom or flat annual-average export holds pushing `INNS-TIR` out of Hold), and R5-R8 via unfinished chain across all seven banners and positive-banner profit totals.
Strategy label: WORKS IN FORM (six-table Austrian branded-dairy trade-promotion causal profitability audit validated on exogenous wholesale pass-through weeks, 2026 shelf-tag control-store audits, and 2025-2026 weekly cold-store stockout actuals)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`what`, `who`, `against`) opening three distinct Hold banners (`WIEN-OST`, `GRAZ-STEI`, `INNS-TIR`), with 7 distinct wrong authorization calls across the lattice and all 5 open banners missed by both direct and reflex routes.
Lesson: A model learns to unwind endogenous promotional timing bias with exogenous input-cost instruments, aggregate inframarginal shelf-tag dilution across brand-app, loyalty, and anonymous cash channels rather than extrapolating an app-only pilot, and replay weekly chilled cold-store staging net of ring-fenced seasonal export bay holds; all three skeleton lessons (`endogenous_supply_instrument`, `experiment_reaches_one_reader`, `capacity_held_for_planned_use`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 Alpenmilch & Feinkost six-table retail POS, commodity-cost, multi-channel, cold-store, and banner mesh | assembly-reconciliation | Active banner register & banner/depot crosswalk | exact control totals | method shortcut: leaves legacy `AF-B` / `AT-W` codes, mixed dates, `DRAFT_2026` banner rows, or `CANCELLED` staging records unfiltered | - | Step-by-Step |
| R2 | Wien Ost (`WIEN-OST`) 2SLS Causal Incremental Promotional Volume Margin (`C1 = 180.85 EUR k`) instrumented by farm-gate raw-milk and packaging cost shocks | causal-reasoning | Exogenous cost instruments + 18-variant battery | 155.40 to 193.40 EUR k | method shortcut (L09, L10, N12): direct OLS or seasonal fixed-effects regression without cost instruments pushing WIEN-OST above 0.0 EUR k | R1 | Component 1 |
| R3 | Graz Steiermark (`GRAZ-STEI`) Multi-Channel Shelf-Tag Margin Dilution (`C2 = 181.58 EUR k`) across brand-app, loyalty, and anonymous cash baskets | modeling | Banner 3-channel POS mix + 18-variant battery | 181.40 to 182.00 EUR k | dismissed own evidence (L02, N03, L21): projecting app-only cashback pilot economics or omitting anonymous cash dilution pushing GRAZ-STEI above 0.0 EUR k | R1 | Component 2 |
| R4 | Innsbruck Tirol (`INNS-TIR`) Weekly Chilled Cold-Store Staging Shortfall Cost (`C3 = 279.15 EUR k`) after ring-fenced seasonal export bay holds | uncertainty | 12-week 2027 campaign & export schedule + 18-variant battery | 254.10 to 300.40 EUR k | method shortcut (L34, L39, N31): measuring headroom from gross physical capacity or deducting flat annual-average exports pushing INNS-TIR above 0.0 EUR k | R1 | Component 3 |
| R5 | Native-Unit 2024-2026 IV, Channel & Stockout Falsification Diagnostics (`F1` exogenous pass-through lift RMSE `0.035`, `F2` 2026 control-store subsidy RMSE `0.23 EUR`, `F3` 2025-2026 weekly stockout RMSE `0.64 pallets`; composite `1.00x` vs rivals `11.5x-25.8x`) | validation | Exogenous test weeks, 2026 control stores, 2025-2026 stockout logs | 0.0 to 1.8x composite | self-confirming check (L28): evaluates only pooled OLS fit or app-pilot averages | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Banner Projected 2027 Net Trade-Promotion Contribution Margins (`INNS-TIR -186.92`, `WIEN-OST -60.97`, `GRAZ-STEI -43.30`, `LINZ-DON 80.51`, `SALZ-ALP 87.06`, `KLAG-KAR 217.40`, `POLT-NIED 270.38 EUR k`) | synthesis | Exact contribution balance `C1 - C2 - C3 - Fixed_Fee` + 18-variant battery | per-banner bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors across all 7 banners | R2, R3, R4, R5 | Ask 1 |
| R7 | Cohort & Chain Profitability Totals (Hold Group Mean `-97.06 EUR k`, Authorize Group Mean `243.89 EUR k`, Full-Chain Mean Margin `52.02 EUR k`, Total Positive-Banner Profit `655.35 EUR k`) | synthesis | All 7 banners + 18-variant battery | Hold -118.4 to -81.1; Auth 216.1-271.1; Chain 27.6-66.9; PosProfit 579.2-719.6 | unfinished chain (L11, L32, L63): severely overstates rollout profit | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Retail Partner Banner Rollout Authorization Table (Authorize `>= 120.0 EUR k`: `POLT-NIED`, `KLAG-KAR`; Conditional Pilot `0.0-120.0 EUR k`: `SALZ-ALP`, `LINZ-DON`; Hold `< 0.0 EUR k`: `GRAZ-STEI`, `WIEN-OST`, `INNS-TIR`) | synthesis | Governance hurdles (`0.0`, `120.0 EUR k`) | exact tier set & descending margin rank | unfinished chain (L11, L32, L63): authorizes all 7 banners on reflex and direct routes | R6, R7 | Recommendation |

Carry-forward: 9 of 9 non-ECF ask figures (100%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_wien_iv_promo_margin_eur_k` (`180.85 EUR k`), S2 owns `C2_graz_shelftag_dilution_eur_k` (`181.58 EUR k`), and S3 owns `C3_inns_staging_shortfall_eur_k` (`279.15 EUR k`).

## Hidden factor record

No hidden factor: every mechanism (endogenous promo-timing correlation with unobserved demand shocks unwound via raw-milk and packaging cost instruments, three-channel shelf-tag margin pass-through across app/loyalty/cash shoppers, and weekly chilled cold-store staging replay net of pre-booked seasonal export holds) spans all seven Alpenmilch & Feinkost Austrian retail partner banners as standard CPG trade-promotion analytics.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table Alpenmilch POS/commodity/channel/control/coldstore/banner conformance | Missed | Right | Right |
| R2 Wien Ost 2SLS commodity-cost-instrumented incremental volume margin (C1, S1) | Missed | Missed | Right |
| R3 Graz Steiermark multi-channel shelf-tag margin dilution (C2, S2) | Missed | Missed | Right |
| R4 Innsbruck Tirol weekly chilled-staging shortfall cost (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2024-2026 IV/channel/stockout falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-banner projected 2027 net trade-promotion contribution margins | Missed | Missed | Right |
| R7 Hold/Authorize group means, chain mean margin, and positive-banner profit | Missed | Missed | Right |
| R8 2027 retail partner banner rollout authorization table | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Account managers deepen off-invoice discounts during positive demand spikes in Wien Ost, requiring raw-milk and packaging cost instruments to identify causal lift; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 21.8 (careful but hurried reflex route earns 15/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 38/38/38 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task11/generator/core.py` (Seed 1129, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| GRAZ-STEI | 0/120 | -43.30 | 27.9 | 348.6 | 373.3 | 348.6 | S2 |
| INNS-TIR | 0/120 | -186.9 | 31.8 | 358.3 | 366.4 | 358.3 | S3 |
| KLAG-KAR | 0/120 | 217.4 | 26.9 | 469.0 | 510.2 | 469.0 | forced |
| LINZ-DON | 0/120 | 80.51 | 22.0 | 405.1 | 417.7 | 405.1 | forced |
| POLT-NIED | 0/120 | 270.4 | 30.1 | 526.1 | 563.0 | 526.1 | forced |
| SALZ-ALP | 0/120 | 87.06 | 13.8 | 394.4 | 413.8 | 394.4 | forced |
| WIEN-OST | 0/120 | -60.97 | 19.2 | 207.9 | 233.4 | 207.9 | S1 |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_wien_iv_promo_margin_eur_k | components | no | 180.9 | 155.4 to 193.4 | moves | - | - | lost |
| C2_graz_shelftag_dilution_eur_k | components | no | 181.6 | 181.4 to 182 | - | moves | - | lost |
| C3_inns_staging_shortfall_eur_k | components | no | 279.2 | 254.1 to 300.4 | - | - | moves | lost |
| A_WIEN_OST | asks | no | -60.97 | -86.46 to -48.46 | flips | flips | moves | lost |
| A_GRAZ_STEI | asks | no | -43.3 | -80.06 to -26.85 | flips | flips | moves | lost |
| A_INNS_TIR | asks | no | -186.9 | -231 to -157.3 | flips | moves | flips | lost |
| A_LINZ_DON | asks | no | 80.51 | 51.08 to 95.75 | flips | flips | flips | lost |
| A_SALZ_ALP | asks | no | 87.06 | 62.66 to 95.32 | flips | flips | flips | lost |
| A_KLAG_KAR | asks | no | 217.4 | 185.6 to 239.2 | moves | moves | moves | lost |
| A_POLT_NIED | asks | no | 270.4 | 246.5 to 303.0 | moves | moves | moves | lost |
| A_hold_group_mean_eur_k | asks | no | -97.06 | -118.4 to -81.1 | moves | moves | moves | lost |
| A_authorize_group_mean_eur_k | asks | no | 243.9 | 216.1 to 271.1 | moves | moves | moves | lost |
| A_chain_mean_margin_eur_k | asks | yes | 52.02 | 27.6 to 66.9 | moves | moves | moves | lost |
| A_authorized_chain_profit_eur_k | asks | yes | 655.4 | 579.2 to 719.6 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 38 |
| S2 lost alone | wrong | 22 | 38 |
| S3 lost alone | wrong | 22 | 38 |
| S1 fixed alone | wrong | 16 | 27 |
| S2 fixed alone | wrong | 16 | 27 |
| S3 fixed alone | wrong | 16 | 27 |
| reflex route (every stump lost) | wrong | 9 | 15 |
| rigorous standard route | wrong | 9 | 15 |
| cutoff run route | wrong | 9 | 15 |
| generous run route | wrong | 9 | 15 |
| hedge run route | wrong | 9 | 15 |

`CORE PASS level 5  ag_task11`

Unobserved part: Three unrecorded 2027 national rollout margin drivers: (1) true causal promotional price elasticity stripped of manager demand-timing endogeneity, (2) store-wide shelf-tag inframarginal margin giveaway spanning loyalty and anonymous cash shoppers omitted in the brand-app pilot, and (3) peak-week chilled cold-store staging shortfalls after deducting pre-booked seasonal export bay holds.
Instruments: `retail_pos_weekly_scans_2024_2026.csv` joined to `dairy_commodity_cost_shocks_2024_2026.csv` identifies causal lift via raw-milk spot and packaging-resin instruments (`direct` files `WIEN-OST 233.4 EUR k`, `reflex_ols` files `207.9 EUR k`, `ofs_ols_fe` misses both call and C1); `multichannel_shelftag_baskets_2025_2026.csv` + `retail_partner_banner_master.xlsx` measures three-channel dilution (`direct` zero dilution files `GRAZ-STEI 373.3`, `reflex_app_only` files `348.6`, `ofs_no_cash` misses both call and C2); `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv` replays weekly chilled staging net of export holds (`direct` zero shortfall files `INNS-TIR 366.4`, `reflex_phys_only` files `358.3`, `ofs_annual_avg_export` misses both call and C3).
Referee: None (no shipped file observes 2027 national shelf-tag promotional contribution margins); forcing rests on three native-unit 2024-2026 falsification diagnostics (`observes_target: False`): F1 exogenous wholesale pass-through lift RMSE (`0.035`), F2 2026 control-store shelf-tag subsidy RMSE (`0.23 EUR`), and F3 2025-2026 weekly cold-store stockout RMSE (`0.64 pallets`).
Strongest standard route: Endogenous OLS demand regression (`S1`) + brand-app pilot dilution projection (`S2`) + gross physical cold-store headroom (`S3`) authorizes all seven partner banners (`207.9` to `526.1 EUR k`), missing all five open banners (all three Hold and both Conditional Pilot banners).
Said out loud: (S1) Endogenous promo timing biases OLS demand elasticity upward unless instrumented by raw-milk and packaging cost shocks across D1+D2+D6, leaving 4 steps (harmonize legacy `AF-B` codes across POS and commodity cost logs, align weekly scanner lifts and discounts to raw-milk and resin shocks plus seasonality, estimate 2SLS causal elasticity per banner, and compute 12-week incremental volume margin validated on F1); (S2) Store-wide shelf-tag promotions subsidize loyalty and anonymous cash shoppers omitted in the brand-app pilot across D3+D4+D6, leaving 4 steps (reconcile legacy codes and filter active banner records, estimate inframarginal subsidy rates separately across brand-app, loyalty, and anonymous cash baskets, weight by each banner's POS channel shares, and compute 12-week shelf-tag dilution validated on F2); (S3) Regional cold stores ring-fence chilled staging bays for pre-booked seasonal exports capping peak promo fulfillment across D5+D6, leaving 4 steps (reconcile legacy `AT-W` depot codes and filter active 2027 schedules, deduct both baseline occupancy and weekly ring-fenced seasonal export bay holds from gross physical pallet capacity, replay weekly promo demand shortfalls across all 12 weeks, and value unfulfilled pallets at contractual penalty rates validated on F3).
Worth: S1 worth `179.3 EUR k` on `WIEN-OST` (`9.3x` family spread `19.2`); S2 worth `138.8 EUR k` on `GRAZ-STEI` (`5.0x` family spread `27.9`); S3 worth `279.2 EUR k` on `INNS-TIR` (`8.8x` family spread `31.8`).
Regimes: S1 opens `WIEN-OST` downward into Hold (`< 0.0 EUR k`); S2 opens `GRAZ-STEI` downward into Hold (`< 0.0 EUR k`); S3 opens `INNS-TIR` downward into Hold (`< 0.0 EUR k`); over-corrections collapse `KLAG-KAR` and `POLT-NIED` below Authorize (`< 120.0 EUR k`) and push every banner into Hold.
Sharp: S1 direct/OLS/OLS+FE fails exogenous pass-through RMSE (F1), owns `C1_wien_iv_promo_margin_eur_k`; S2 direct/app-only/no-cash fails 2026 control-store subsidy RMSE (F2), owns `C2_graz_shelftag_dilution_eur_k`; S3 direct/phys-only/annual-avg-export fails 2025-2026 stockout RMSE (F3), owns `C3_inns_staging_shortfall_eur_k`.
Earns: Single stump lost alone earns `22/22/22` house and `38/38/38` v4-ECF (all `<= 50`); two stumps lost earns `16/16/16` house and `27/27/27` v4-ECF (all `<= 35`); reflex, rigorous, cutoff, generous, and hedge all earn `9` house and `15` v4-ECF (`0` silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 POS, commodity-cost, channel, and staging feeds (resolving legacy `AF-B`/`AT-W` codes, mixed dates, `DRAFT_2026` banner rows, and `CANCELLED` staging records), then fits endogenous OLS lift regressions (`S1`), projects brand-app dilution across all channels (`S2`), and sizes cold-store headroom from gross physical capacity (`S3`); authorizes all seven banners (`207.9` to `526.1 EUR k`) and earns `15/100` v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 2SLS commodity-cost-instrumented trade-promo elasticity | stump | Direct ratio, endogenous OLS, or OLS with seasonal fixed effects | L09, L10, N12 | WIEN-OST jumps -60.97 -> +118.30 (Hold -> Pilot), GRAZ/INNS/LINZ/SALZ flip; 38/100 v4-ECF | Only C1 rescued; all 5 open banners still wrong (27/100 v4-ECF) | no |
| S2 Multi-channel shelf-tag margin dilution (app, loyalty, cash) | stump | Zero dilution, brand-app pilot rate alone, or omitting anonymous cash | L02, N03, L21 | GRAZ-STEI jumps -43.30 -> +95.49 (Hold -> Pilot), WIEN/LINZ/SALZ flip; 38/100 v4-ECF | Only C2 rescued; all 5 open banners still wrong (27/100 v4-ECF) | no |
| S3 Weekly chilled cold-store staging net of ring-fenced export holds | stump | Zero shortfall, gross physical headroom, or flat annual-average exports | L34, L39, N31 | INNS-TIR jumps -186.92 -> +92.23 (Hold -> Pilot), LINZ/SALZ flip; 38/100 v4-ECF | Only C3 rescued; all 5 open banners still wrong (27/100 v4-ECF) | no |
| R1 Six-table Alpenmilch Layer 1 code/date/version conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct Hold banners with 7 distinct wrong authorization calls across the lattice and all 5 open banners missed by both direct and reflex routes).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| INNS-TIR | -186.92 below 0.0 Hold | 31.8 | 358.34 (wrong: Authorize) | 366.45 (wrong: Authorize) | S3 |
| WIEN-OST | -60.97 below 0.0 Hold | 19.2 | 207.88 (wrong: Authorize) | 233.35 (wrong: Authorize) | S1 |
| GRAZ-STEI | -43.30 below 0.0 Hold | 27.9 | 348.58 (wrong: Authorize) | 373.26 (wrong: Authorize) | S2 |
| LINZ-DON | +80.51 above 0.0 / -39.49 below 120.0 | 22.0 | 405.06 (wrong: Authorize) | 417.74 (wrong: Authorize) | forced |
| SALZ-ALP | +87.06 above 0.0 / -32.94 below 120.0 | 13.8 | 394.36 (wrong: Authorize) | 413.83 (wrong: Authorize) | forced |
| KLAG-KAR | +217.40 above 120.0 Authorize | 26.9 | 468.99 (Authorize, outside band) | 510.24 (Authorize, outside band) | forced |
| POLT-NIED | +270.38 above 120.0 Authorize | 30.1 | 526.12 (Authorize, outside band) | 562.96 (Authorize, outside band) | forced |

Direct route: Uses raw unadjusted lift-to-discount ratios, zero shelf-tag channel dilution, and zero cold-store staging shortfalls; authorizes all seven partner banners between `233.35` and `562.96 EUR k`, missing every Hold and Conditional Pilot banner.

## Data provenance

Source: Generated synthetically from a deterministic Austrian branded-dairy trade-promotion causal simulator (`ag_task11/generator/core.py` and `pack.py`, Seed 1129).
Behaves like the real thing: Simulates seven Alpenmilch & Feinkost Austrian retail partner banners across 2024-2026 with `25,700+` granular store-week retail POS scan rows (`D1`), `6,400+` weekly regional farm-gate raw-milk and packaging resin commodity cost-shock observations (`D2`), `22,000+` multi-channel store-week shelf-tag basket dilution records spanning brand-app, loyalty, and anonymous cash shoppers (`D3`), `224` exogenous wholesale pass-through audit weeks (`D1b`) and `7` 2026 shelf-tag control-store margin audits (`D3b`), `448` historical 2025-2026 weekly cold-store occupancy/export-hold/stockout logs plus `84` weekly 2027 campaign staging schedule rows (`D5`), and active 7-banner master registers (`D6`). Heterogeneous row counts across every banner, smooth continuous seasonality, zero synthetic helper columns, and realistic retail scanner noise (`R2` strictly `< 0.96`).
Genuine patterns: (1) Strong positive promo-timing endogeneity in `WIEN-OST` (`rho=0.85`) unwinding via farm-gate raw-milk and packaging resin instruments validated on exogenous pass-through test weeks (`F1`); (2) Steep inframarginal subsidy divergence between brand-app cashback (`~18%`) and retailer-loyalty (`40%-78%`) / anonymous cash (`48%-92%`) baskets weighted by heterogeneous banner channel mix (`GRAZ-STEI` `12%` app vs `POLT-NIED` `48%` app) validated on 2026 control stores (`F2`); (3) Peak-week Alpine seasonal export holds in `INNS-TIR` (`168 pallets`) consuming chilled staging capacity during peak campaign weeks 4-9 validated on 2025-2026 weekly stockout actuals (`F3`).
Problems by process: Legacy pre-2025 partner banner codes (`AF-B1`..`AF-B7`) and regional cold-store depot IDs (`AT-W1`..`AT-W7`) across scanner, cost-shock, channel, and staging feeds; mixed `DD-MM-YYYY` and `YYYY-MM-DD` dates; superseded `DRAFT_2026` rows in `retail_partner_banner_master.xlsx` (`register_status = ACTIVE`) and `CANCELLED` draft campaign rows in `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv`.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 5 formats (CSV, TSV, JSON, XLSX, PDF) across 7 Austrian retail partner banners, 25,700+ POS scans, 22,000+ multi-channel basket records, 6,400+ commodity cost shocks, and 532 weekly cold-store staging records.

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> uncertainty -> validation -> synthesis
Question form: whether (asks whether Alpenmilch & Feinkost should authorize or hold the 2027 national dairy trade-promotion rollout across its Austrian retail partner banners and what net promotional contribution margin to budget)
Nearest build: `guard.py check` returns 0 BLOCK; Austrian dairy CPG trade-promotion 2SLS instrumental variables + multi-channel shelf-tag pass-through + ring-fenced cold-store staging capacity delivered as a single comprehensive Excel workbook (`xlsx`), completely distinct in domain, lessons, answer shape (`05` flagged-set), and deliverables from all prior builds.

## Frontier check

Precedents: R2 uses L09, L10, N12; R3 uses L02, N03, L21; R4 uses L34, L39, N31; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Direct ratio, OLS, and OLS with seasonal FE fail exogenous pass-through lift RMSE (F1); app-only pilot dilution and loyalty-only dilution omitting anonymous cash fail 2026 control-store shelf-tag subsidy RMSE (F2); gross physical cold-store headroom and flat annual-average export holds fail 2025-2026 weekly stockout RMSE (F3).
Assumption made false: Endogenous OLS discount regressions identifying causal lift, brand-app cashback economics representing banner-wide shelf-tag dilution, and gross cold-store occupancy reflecting net campaign staging headroom are waved through by standard trade-spend reviews; D1..D6 refute all three simultaneously.
Forcing: Governance authorization hurdles at `0.0 EUR k` (Hold) and `120.0 EUR k` (Authorize); every honest variant (`18/18`, all `216/216` Cartesian combinations, and all `6/6` stream perturbations) holds the exact 7-banner authorization tier call AND exact 7-banner ranking (`0/216` tier flips, `0/216` rank swaps) with zero straddling bands (minimum margin `32.94 EUR k` on `SALZ-ALP`), while every open banner's stump worth is `5.0x` to `9.3x` its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`endogenous_supply_instrument`, `experiment_reaches_one_reader`, `capacity_held_for_planned_use`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_wien_iv_promo_margin_eur_k` (`180.85 EUR k`, prompt asks for Wien Ost's incremental volume margin, D1+D2+D6, 4 steps left once named); (2) S2 owns `C2_graz_shelftag_dilution_eur_k` (`181.58 EUR k`, prompt asks for Graz Steiermark's shelf-tag margin dilution, D3+D4+D6, 4 steps left); (3) S3 owns `C3_inns_staging_shortfall_eur_k` (`279.15 EUR k`, prompt asks for Innsbruck Tirol's chilled-staging shortfall cost, D5+D6, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns `38/38/38` v4-ECF; drop any pair earns `27/27/27` v4-ECF; drop all three earns `15` v4-ECF.
Run routes: `generous` authorizes all 7 banners (`233.4-563.0 EUR k`, `15` v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) authorizes all 7 or misclassifies every Hold banner (`15` v4-ECF); `cutoff` pushes all 7 banners deeply into Hold (`< -380 EUR k`, `15` v4-ECF).
Validation handles: No shipped file observes projected 2027 national shelf-tag promotional contribution margins; forcing rests on F1-F3 (`observes_target: False`).
Forward window: 2027 12-week national campaign rollout projects causal shelf-tag volumes, three-channel dilution, and peak-season chilled cold-store staging beyond 2024-2026 historical POS and app-pilot windows.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net 2027 trade-promotion contribution margin identity | Exact `C1 - C2 - C3 - Fixed_Trade_Fee` vs omitting dilution, staging shortfall, or fixed trade fee | Full contribution balance `C1 - C2 - C3 - Fixed_Fee` | Trade-Promotion Governance Standard AFG-2027-01 Sec 1.2 |
| SF2 | Causal promotional elasticity IV estimator | 2SLS 2-IV, 2SLS single raw-milk IV, 2SLS without seasonality, split-sample LIML, reduced-form Wald, control-function Huber | 2SLS using raw-milk and packaging cost instruments with seasonal control (all 6 in battery) | `same call` (all inside `155.40-193.40 EUR k` C1 band) |
| SF3 | 12-week incremental promotional volume margin formula | `promo_weeks * base_wk_cases * (beta_iv * planned_disc) * unit_margin * (1 - planned_disc) * 0.25` (EUR k) | Exact commercial accounting formula | Trade-Promotion Governance Standard AFG-2027-01 Sec 1.2(a) |
| SF4 | Multi-channel inframarginal shelf-tag dilution estimator | 3-channel mean, median, 10% trimmed mean, Huber robust, recent-30 mean, WLS weighted by banner channel shares | 3-channel arithmetic mean weighted by banner POS channel shares (all 6 in battery) | `same call` (all inside `181.40-182.00 EUR k` C2 band) |
| SF5 | 12-week shelf-tag dilution cost formula | `promo_weeks * base_wk_cases * planned_disc * unit_margin * blend_rate * 0.42` (EUR k) | Exact commercial accounting formula | Trade-Promotion Governance Standard AFG-2027-01 Sec 1.2(b) |
| SF6 | Weekly chilled cold-store staging replay & tolerance | Exact weekly replay, biweekly smoothed replay, capacity +/- 3 pallets, empirical shortfall slope calibration, p75 occupancy buffer | Exact weekly net staging shortfall times contractual penalty rate (all 6 in battery) | `same call` (all inside `254.10-300.40 EUR k` C3 band) |
| SF7 | Legacy partner banner & cold-store depot crosswalk | Resolve pre-2025 `AF-B1`..`AF-B7` and `AT-W1`..`AT-W7` via `Banner_Depot_Crosswalk` in `retail_partner_banner_master.xlsx` | Canonical banner and depot codes | ERP Channel Cutover Note 2025 & Crosswalk tab |
| SF8 | Superseded banner master & staging schedule rows | Retain `register_status = ACTIVE` in `retail_partner_banner_master.xlsx` and `schedule_status = ACTIVE` in `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv` | Active 2027 records only | Trade-Promotion Governance Standard AFG-2027-01 Sec 2.1 |
| SF9 | Date format harmonization | Parse mixed `DD-MM-YYYY` and `YYYY-MM-DD` strings across operational CSVs | ISO calendar dates | Standard parsing |
| SF10 | Authorization hurdles, positive-banner profit & rank order | Hold `< 0.0 EUR k`, Conditional Pilot `0.0 to < 120.0 EUR k`, Authorize `>= 120.0 EUR k`; positive-banner total profit `sum(max(0, Net_Margin_b))`; descending net margin rank | Exact governance definitions | Trade-Promotion Governance Standard AFG-2027-01 Sec 1.3 (`same call`, 0 straddling, `216/216` combos hold tier & rank) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Trade-promotion rollout authorization hurdles | `< 0.0 EUR k` Hold, `0.0 to < 120.0 EUR k` Conditional Pilot, `>= 120.0 EUR k` Authorize | `AFG_Trade_Promo_Governance_2027.pdf` |
| Net contribution margin & sub-component commercial formulas | `Net_Margin = C1 - C2 - C3 - Fixed_Fee`, C1 case-margin conversion (`0.25` k-case scaling), C2 shelf-tag scaling (`0.42`), positive-banner total profit `sum(max(0, Net_Margin_b))` | `AFG_Trade_Promo_Governance_2027.pdf` |
| Active banner fixed trade fees, planned discount depths, unit margins, POS channel shares, physical cold-store capacities & shortfall penalties | Active 7 Austrian retail partner banners | `retail_partner_banner_master.xlsx` (`ACTIVE`) |
| 2027 12-week chilled cold-store staging & pre-booked export schedule | 84 active weekly rows (12 weeks x 7 depots) | `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv` |
| Causal promotional demand elasticity (`C1`) | Estimated blindly from D1 + D2 + D6 (validated on exogenous pass-through weeks F1) | `retail_pos_weekly_scans_2024_2026.csv` + `dairy_commodity_cost_shocks_2024_2026.csv` |
| Multi-channel shelf-tag dilution rates (`C2`) | Estimated blindly from D3 + D6 (validated on 2026 shelf-tag control-store audits F2) | `multichannel_shelftag_baskets_2025_2026.csv` |
| Weekly cold-store staging shortfall (`C3`) | Replayed blindly from D5 + D6 (validated on 2025-2026 weekly stockout logs F3) | `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv` |

Variant battery: 18 variants and 216 Cartesian combinations run across S1 (6 IV/control-function estimators), S2 (6 robust three-channel estimators), and S3 (6 weekly/tolerance staging estimators) plus 6 stream perturbations; every variant files the exact same 7-banner authorization tier call AND exact 7-banner ranking with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Alpenmilch & Feinkost Austrian retail partner banners (`WIEN-OST`, `GRAZ-STEI`, `INNS-TIR`, `LINZ-DON`, `SALZ-ALP`, `KLAG-KAR`, `POLT-NIED`). |
| 2 | Outcome unit: projected 2027 12-week incremental net trade-promotion contribution margin in literal `EUR` thousands. |
| 3 | Time window: 2024-2026 historical POS, commodity cost, channel, and cold-store records evaluated as of `2026-10-31`, projected to the 2027 12-week national campaign. |
| 4 | Net contribution identity: `Net_Margin_b = C1_b - C2_b - C3_b - Fixed_Trade_Fee_b`. |
| 5 | Causal volume margin `C1`: 2SLS commodity-cost-instrumented demand elasticity translated into 12-week net promotional volume margin. |
| 6 | Multi-channel dilution `C2`: 12-week shelf-tag inframarginal margin giveaway across brand-app, retailer-loyalty, and anonymous cash POS channels. |
| 7 | Chilled staging shortfall `C3`: 12-week cumulative unfulfilled promotional pallet shortfall net of baseline occupancy and ring-fenced seasonal export bay holds times contractual penalty rate. |
| 8 | Critical component C1: `C1_wien_iv_promo_margin_eur_k` (`180.85 EUR k`), Wien Ost causal incremental volume margin. |
| 9 | Critical component C2: `C2_graz_shelftag_dilution_eur_k` (`181.58 EUR k`), Graz Steiermark multi-channel shelf-tag margin dilution. |
| 10 | Critical component C3: `C3_inns_staging_shortfall_eur_k` (`279.15 EUR k`), Innsbruck Tirol chilled cold-store staging shortfall cost. |
| 11 | Authorization tiers: Hold `< 0.0 EUR k`, Conditional Pilot `0.0 to < 120.0 EUR k`, Authorize `>= 120.0 EUR k`. |
| 12 | Banner ordering: descending projected 2027 net contribution margin (`POLT-NIED`, `KLAG-KAR`, `SALZ-ALP`, `LINZ-DON`, `GRAZ-STEI`, `WIEN-OST`, `INNS-TIR`). |
| 13 | Cohort & chain totals: Hold unweighted mean (`-97.06 EUR k`), Authorize unweighted mean (`243.89 EUR k`), full-chain unweighted mean (`52.02 EUR k`), total positive-banner profit (`655.35 EUR k`). |
| 14 | Uncertainty ranges: cross-specification min-max envelopes across the 18-variant / 216-combination Cartesian battery (zero straddling bands, zero rank swaps). |
| 15 | Crosswalk resolution: map legacy pre-2025 `AF-B1`..`AF-B7` and `AT-W1`..`AT-W7` via `Banner_Depot_Crosswalk`. |
| 16 | Version filtering: retain `register_status = ACTIVE` and `schedule_status = ACTIVE`. |
| 17 | Date normalization: parse European `DD-MM-YYYY` and ISO `YYYY-MM-DD` strings uniformly across all operational CSVs. |
| 18 | Distractor exclusion: alpine cooperative milk-tanker maintenance logs, staff canteen catering invoices, and trade-fair booth expenses sit outside retail trade-promotion margin modeling. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind parametric or nonparametric estimator passing F1-F3 lands inside the 18-variant / 216-combination bands and files the exact same 7-banner authorization call and ranking. |
| 21 | Deliverable: `alpenmilch_promo_rollout_2027.xlsx`. |
| 22 | Display rounding: 2-decimal EUR thousands in workbook tables (never dictated in `prompt.txt`). |

## Literal reader

A reader following Trade-Promotion Governance Standard AFG-2027-01 literally computes each of Alpenmilch & Feinkost Genossenschaft's seven Austrian retail partner banners' projected 2027 12-week incremental net trade-promotion contribution margin as `C1 - C2 - C3 - Fixed_Trade_Fee` across the six interlinked production datasets, classifies every banner against `[0.0 EUR k, 120.0 EUR k]`, reports Wien Ost's incremental volume margin, Graz Steiermark's shelf-tag margin dilution, Innsbruck Tirol's chilled-staging shortfall cost, Hold and Authorize group averages, full-chain mean margin, and total profit across positive-margin banners, and delivers the Excel rollout reconciliation workbook. Because zero artificial scoring weights or statistical estimator names appear in any filed document, the literal reader must discover and solve S1, S2, and S3 from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking whether Alpenmilch & Feinkost should authorize or hold the 2027 national dairy trade-promotion rollout across its Austrian retail partner banners and what net promotional contribution margin to budget, and (2) the rollout reconciliation workbook covering each banner's projected net contribution margin, authorization tier, Hold and Authorize group averages, full-chain mean margin, and total profit across positive-margin banners, plus Wien Ost's incremental volume margin, Graz Steiermark's shelf-tag margin dilution, and Innsbruck Tirol's chilled-staging shortfall cost. Never add rounding rules, attached filenames, banner counts, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Alpenmilch & Feinkost Genossenschaft (Austria, EUR thousands, `Europe/Vienna`), 7 retail partner banners (`WIEN-OST`, `GRAZ-STEI`, `INNS-TIR`, `LINZ-DON`, `SALZ-ALP`, `KLAG-KAR`, `POLT-NIED`), extract as-of `2026-10-31`, 2027 12-week national campaign evaluation, exact `core.py` Seed 1129 arrays (`TIER_LINES=[0.0, 120.0]`).
Frozen: All `core.py` generating parameters, Seed 1129 arrays, blind estimators, 18-variant / 216-combination Cartesian battery, falsification F1-F3, and `figures.json` targets (`POLT-NIED 270.38`, `KLAG-KAR 217.40`, `SALZ-ALP 87.06`, `LINZ-DON 80.51`, `GRAZ-STEI -43.30`, `WIEN-OST -60.97`, `INNS-TIR -186.92 EUR k`, `C1 180.85`, `C2 181.58`, `C3 279.15`, `Hold Mean -97.06`, `Authorize Mean 243.89`, `Chain Mean 52.02`, `Positive Profit 655.35 EUR k`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, tsv, json, xlsx, pdf}` in `target/`: `AFG_Trade_Promo_Governance_2027.pdf`, `ERP_Channel_Cutover_Note_2025.pdf`, `retail_pos_weekly_scans_2024_2026.csv` (>25k rows -> CSV #1), `multichannel_shelftag_baskets_2025_2026.csv` (>21k rows -> CSV #2), `dairy_commodity_cost_shocks_2024_2026.csv`, `exogenous_passthrough_audit_2025_2026.tsv` (F1), `shelftag_control_store_audit_2026.csv` (F2), `coldstore_campaign_schedule_2027.csv` and `coldstore_historical_stockouts_2025_2026.csv` (52w historical stockouts + 12w 2027 schedule + cancelled drafts), `retail_partner_banner_master.xlsx` (3 tabs: `Banner_Commercial_Register` with 7 `ACTIVE` + 4 `DRAFT_2026`, `Banner_Depot_Crosswalk`, `Coldstore_Depot_Master`), plus 3 unlabelled distractors (`milk_tanker_maintenance_2026.csv`, `alpine_trade_fair_expenses_2026.csv`, `canteen_catering_invoices_2026.json`).
Never filed: Never mention exact true elasticities `beta_iv`, endogeneity correlations `rho_endog`, inframarginal loyalty/cash parameters, or golden banner margins anywhere in `target/` or `prompt.txt`.
Goldens: `alpenmilch_promo_rollout_2027.xlsx` (6-tab live-formula Excel workbook with native charts normalized via `postprocess.normalize_ooxml(..., excel=True)` and verified via LibreOffice Calc).
Free: Authentic Austrian cooperative dairy nomenclature, European/ISO mixed dates, Layer 1 operational feeds, distractor contents, and workbook visual styling.

## Tried and rejected

- Initial prototype with `n_w = 144` weekly observations per banner had wide 2SLS standard errors that blurred `WIEN-OST` bands. Expanded to granular store-week scanner records (`n_w = 866..954` banner-store-weeks, >25k SKU-store-week rows in `D1`) matching real supermarket scanner feeds, tightening bands cleanly to `0/216` Cartesian tier flips, `0/216` rank swaps, and `0/6` perturbation flips (`CORE PASS level 5`, `36/36 PASS`, all 3 coded OFS shortcuts missing both call and component).
