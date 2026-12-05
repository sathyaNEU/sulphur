# ag_task1: Limmat Clearing & Treasury AG 2027 5-Day ES95 Stress Liquidity Reserve Forecast and Credit-Line Facility Renewal

## Draw

Subdomain: Volatility & Derivatives Pricing
Analysis type: Forecasting & Predictive Modeling
Answer shape: A forecast path with bands, plus its drivers
Weight: Validation: proving that each nonlinear stress mechanism beats constant-rate, standalone-issuer, and linear-encumbrance rivals on out-of-regime 2026 native-unit checks before carrying them to the 2027 clearing schedule; differs from the last three builds (task13 measurement, task4 measurement, task7 attribution).
Data-native sentence: Clearing variation-margin peaks, wrong-way parent-guarantor haircuts, and omnibus cross-margin offsets sit on three separate operational grains (hourly calls vs twice-daily pool snapshots, multi-hop corporate guarantee chains vs weekly bond haircuts, and daily collateral-lot encumbrances vs realized offset ratios) whose nonlinear stress dynamics cannot be read off end-of-day summaries or normal-regime averages.
People: Deborah Frey, Yasmina Rüegg, Enis Hirt, Gökhan Baumgartner, Leila Näf, Jon Schumacher

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Intraday variation-margin stock-flow congestion: client wire clearance slows nonlinearly on high-volatility days while midday peaks occur between the 11:00 and 15:00 treasury snapshots (`stock_flow_accounting`) | L22, L28, N05: EOD net settlements or a constant-rate stock-flow fit calibrated across mostly calm days carry unchanged into 99% tail volatility | `treasury_pool_snapshots_2026.csv` (11:00/15:00 balances) vs `hourly_ccp_calls_2026.csv` and `market_volatility_regime_2026.csv` on top-15% volatility days | none | kept |
| S2 Ultimate parent guarantor wrong-way collateral haircut convexity: pledged SPV/covered bonds inherit consolidated leverage and book-factor alignment across 1-4 corporate guarantee hops (`inherited_attribute_from_other_unit`) | L08, L38, N04: standalone issuing-entity credit ratings or linear-in-volatility extrapolations price collateral haircuts at V=44 | `entity_guarantee_hierarchy.csv`, `guarantor_financials_2026.csv`, and `guarantor_factor_betas_2026.csv` against 2026 mini-stress weeks in `collateral_haircut_history_2026.csv` | none | kept |
| S3 Omnibus cross-margin offset saturation under planned delivery/IMM encumbrances (`capacity_held_for_planned_use`) | L15, L57, N02: 2026 full-year averages, delivery-day averages, or linear encumbrance regressions carry into 2027 peak overlap contention | `collateral_allocation_lots_2026.csv` daily encumbered headroom paired with `omnibus_offset_history_2026.csv` on tight-headroom days and `exchange_delivery_calendar_2026_2027.csv` | none | kept |
| S4 Static intraday call currency FX translation buffer | N01: flat FX translation misses intraday CHF/EUR volatility | `fx_spot_rates_2026.csv` | 9, 13, 15 (small effect, no own open member) | dropped |

## Deep reasoning

Task type: volatility-derivatives-pricing (Forecasting & Predictive Modeling)
Domain test: Every decisive quantity is a central-counterparty clearing and treasury liquidity risk calculation: 5-day 95% Expected Shortfall of hourly variation-margin stock-flow shortfalls under volatility-congested client-wire settlement, stressed wrong-way collateral haircut gaps driven by multi-hop ultimate-parent consolidated leverage and macro risk-factor cosine alignment at V=44, and Michaelis-Menten omnibus cross-margin pool saturation against scheduled delivery and IMM roll encumbrances.
Swap: Replacing clearing books, variation-margin calls, collateral haircuts, and omnibus cross-margin encumbrances with retail stores, inventory stockouts, supplier rebates, and warehouse bays breaks the hourly margin-call stock-flow queue, the wrong-way guarantor-to-derivative-book risk-factor alignment, and the CCP cross-margin contention equations.
Where the weight sits: Proving each nonlinear stress-transfer mechanism against 2026 out-of-regime native-unit falsification diagnostics (F1 high-volatility 15:00 snapshot residuals, F2 mini-stress wrong-way haircut residuals, F3 tight-headroom offset residuals) and verifying that a 15-variant blind estimation battery holds every book's renewal tier and reserve band.
Layer 1: Mixed date formats across legacy clearing exports (`DD.MM.YYYY`, `YYYY-MM-DD`, ISO timestamps), re-keyed clearing sub-account codes (`ACCT-` vs `BOOK-` crosswalk), superseded quarterly collateral schedule versions requiring latest-effective filtering, CHF thousand vs CHF million unit differences across treasury feeds, and dated corporate guarantee M&A re-parenting rows in `entity_guarantee_hierarchy.csv`; none of these decides a single book tier on its own.
Not one thing: Even if a run perfectly reconstructs S2 (ultimate-parent wrong-way haircuts, worth CHF 34.1M on ALPEN-IR), it still misclassifies NORD-EQ (S1) and JURA-CM (S3), misses C1 and C3, and loses all 6 book-level 2027 reserves and the Expand-tier subtotal, scoring 23/100 under v4-ECF.
One-fact test: Telling a run that intraday wire clearance slows under high volatility (S1) rescues only R2 / C1_intraday_draw_2027 alone (1 of 8 results) and still leaves 4 dependent modeling steps (estimating the congestion exponent, reconstructing unobserved midday peaks, applying 2027 volatility scaling, and combining with S2 and S3).
Not semantics: Reading every clause of Policy LCT-LR-2027, every column unit, and every hierarchy effective date literally still leaves the hurried analyst fitting constant-rate stock-flow (S1), standalone or linear-in-V haircuts (S2), and mean or linear-encumbrance cross-margin offsets (S3), misclassifying all three Expand-tier books.
Not rule application: Policy LCT-LR-2027 defines the reserve identity `R_b = D_{b,gross,2027} * (1 - theta_{b,eff,2027}) + H_{b,stress,2027}`, the ES95 rolling 5-day definition, `V_stress = 44.0`, `K_pool = CHF 240.0M`, and the renewal thresholds (`Expand >= CHF 60.0M`, `Maintain/Renew CHF 35.0M to < 60.0M`, `Step Down < CHF 35.0M`), while prescribing zero econometric model for clearance congestion, wrong-way haircut convexity, or omnibus contention saturation.
Estimand: Policy LCT-LR-2027 (`limmat_liquidity_reserve_policy_2027.pdf`, Sections 2.1-2.3 and 4.1) pins the population (all 6 active client clearing books: NORD-EQ, ALPEN-IR, RHEIN-FX, SUD-CR, JURA-CM, AARE-HY), outcome (2027 5-day ES95 stress liquidity reserve in CHF M and its three components), window (2027 projected clearing schedule and peak delivery overlap under 2026 calibrated dynamics), unit (CHF millions; offset in percent), and tier thresholds (35.0M and 60.0M).
No decoy: No document states a wrong reserve number, argues for a shortcut method, or ships a planted discrepancy; every 2026 clearing ledger, snapshot, haircut schedule, and omnibus log is internally consistent and generated from one coherent physical market simulation.
No replay: No target figure reproduces a published total or prior reserve report; every 2027 forecast and component must be estimated from the 2026 multi-grain raw records and projected onto the 2027 clearing and delivery calendars.
Pinned: Across 15 blind estimation variants (Huber/Cauchy losses, volatility-weighted NLS, Monte Carlo peak expectations, softplus-power vs free-v0 power haircuts, MV-weighted haircuts, inverse-WLS and free-exponent Hill omnibus curves, and 85% temporal subsamples), every single variant lands the identical 6-book tier call (`Expand`: ALPEN-IR, JURA-CM, NORD-EQ; `Maintain/Renew`: SUD-CR, RHEIN-FX; `Step Down`: AARE-HY) inside tight bands, while every rival fails native-unit falsification by 7.4x to 25.3x.
Run forecast: Runs are expected to lose R2 via method shortcut / self-confirming check (constant-rate stock-flow or EOD settlements passing normal-day R2), R3 via dismissed own evidence / method shortcut (ignoring multi-hop ultimate-parent leverage or fitting linear-in-V haircuts), R4 via method shortcut / unfinished chain (using 2026 mean or delivery-day averages instead of fitting saturation against 2027 encumbrances), and R5-R8 via unfinished chain carried into all 6 book reserves, pool totals, and tier calls.
Strategy label: WORKS IN FORM (nonlinear multi-grain stress-regime forecasting validated on native-unit 2026 residuals)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`when`, `who`, `against`) opening three distinct Expand books (NORD-EQ, ALPEN-IR, JURA-CM) with 7 distinct wrong tier calls across the full lattice (and 3 distinct wrong calls across single-stump drops).
Lesson: A model learns to separate unobserved stress-regime state dynamics from normal-day averages across three distinct structural processes (volatility-congested stock-flow accumulation, multi-hop inherited wrong-way credit convexity, and planned-encumbrance pool contention), verifying each on out-of-regime 2026 residuals before extrapolating to 2027; no build on file teaches any of these three open lessons.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 clearing sub-account call ledger (36,288 rows), 11:00/15:00 pool snapshots, 288-ISIN collateral inventory resolved through 1-3 hop guarantee chains to 24 ultimate parents, 14,976 weekly haircuts, and 21,420 daily omnibus collateral lots | assembly-reconciliation | Policy LCT-LR-2027 and entity crosswalks | exact control totals | method shortcut: leaves stale issuer ratings or unlinked sub-accounts unverified | - | Step-by-Step |
| R2 | 2027 Pool Gross 5-Day ES95 Intraday Variation-Margin Draw (C1 = CHF 278.08M) and book-level gross draws via nonlinear volatility-congested intraday stock-flow model | modeling | Policy LCT-LR-2027 Sec 2.1 + blind NLS family | 275.70 to 281.05 CHF M | method shortcut (L22, L28, N05): EOD net settlements or constant-rate stock-flow (kappa=0), dropping NORD-EQ below 60M | R1 | Component 1 |
| R3 | 2027 Pool Stressed Wrong-Way Collateral Haircut Gap at V=44 (C2 = CHF 126.67M) and book-level gaps via ultimate-parent leverage x risk-factor alignment convex fit | missingness-measurement | Policy LCT-LR-2027 Sec 2.2 + blind NLS family | 118.12 to 128.38 CHF M | dismissed own evidence (L08, L38, N04): standalone issuer OLS or linear-in-V parent fit, dropping ALPEN-IR below 60M | R1 | Component 2 |
| R4 | 2027 Delivery-Window Schedule-Weighted Effective Omnibus Cross-Margin Offset (C3 = 21.32%) and book-level offsets via hyperbolic pool-headroom saturation at H_avail = CHF 62.0M | forecasting | Policy LCT-LR-2027 Sec 2.3 + blind NLS family | 21.25 to 21.65% | method shortcut (L15, L57, N02): 2026 full-year average, delivery-day average, or linear encumbrance OLS, dropping JURA-CM below 60M | R1 | Component 3 |
| R5 | 2026 Native-Unit Out-of-Regime Falsification Diagnostics (F1 = 0.232 CHF M, F2 = 0.237 pp, F3 = 1.348 pp; composite 1.00x vs rivals 7.44x-25.27x) | validation | 2026 high-vol snapshots, mini-stress haircuts, tight-headroom offsets | 0.0 to 1.5x composite | self-confirming check (L28): checks only pooled full-year R2 that masks stress breakdown | R2, R3, R4 | Step-by-Step |
| R6 | 2027 Book-Level 5-Day ES95 Stress Liquidity Reserves (ALPEN-IR 78.99M, JURA-CM 74.18M, NORD-EQ 74.03M, SUD-CR 49.60M, RHEIN-FX 46.41M, AARE-HY 25.45M) | synthesis | Policy LCT-LR-2027 Sec 2.0 + 15-variant battery | per-book bands in Stump core | unfinished chain (L11, L32, L63): carries S1-S3 shortcuts into all 6 book reserves | R2, R3, R4, R5 | Ask 1 |
| R7 | 2027 Pool Reserve Totals (Total Pool 348.66M, Expand Subtotal 227.20M, Pool Net VM Draw 221.99M) | synthesis | Policy LCT-LR-2027 Sec 2.0 & 5.1 + 15-variant battery | Total 339.92-351.32M; Expand 220.82-231.70M | unfinished chain (L11, L32, L63): understates pool reserve by >150M | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Credit-Line Facility Renewal Tiers across Six Clearing Books (Expand: ALPEN-IR, JURA-CM, NORD-EQ; Renew: SUD-CR, RHEIN-FX; Step Down: AARE-HY) | synthesis | Policy LCT-LR-2027 Sec 4.1 (35M / 60M lines) | exact tier set | unfinished chain (L11, L32, L63): misclassifies 5 of 6 clearing books | R6, R7 | Recommendation |

Carry-forward: All 6 book-level reserves, the Expand-tier subtotal, and total pool reserve sit downstream of all three stumps (S1, S2, S3); Pool Net VM Draw sits downstream of S1 and S3 (100% of non-ECF asks move under 2+ stumps). Each stump owns exactly one independent critical component: S1 owns C1_intraday_draw_2027 (CHF 278.08M), S2 owns C2_haircut_gap_2027 (CHF 126.67M), and S3 owns C3_cross_margin_offset_pct (21.32%).

## Hidden factor record

No hidden factor: every observation mechanism (twice-daily pool snapshots alongside hourly calls, corporate guarantee chains alongside weekly bond haircuts, and daily collateral-lot encumbrances alongside realized offsets) is present across all 6 books and all 252 trading days as standard clearing-house operational data; nothing is planted or hidden in deciding books only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-grain clearing pack | Missed | Right | Right |
| R2 2027 gross intraday draw (C1, S1) | Missed | Missed | Right |
| R3 2027 wrong-way haircut gap (C2, S2) | Missed | Missed | Right |
| R4 2027 effective omnibus offset (C3, S3) | Missed | Missed | Right |
| R5 Out-of-regime 2026 falsification | Missed | Missed | Right |
| R6 2027 book-level stress reserves | Missed | Missed | Right |
| R7 2027 pool totals & Expand subtotal | Missed | Missed | Right |
| R8 2027 credit-line renewal tiers | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Intraday client-wire clearance slows nonlinearly under high volatility so 11:00/15:00 snapshots must be fitted with a volatility-dependent clearance rate; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.3 (careful but hurried reflex route earns 22.3/100 on effort.py's house rubric with R1 right and R2-R8 missed, 12/100 on corelib's v4-ECF rubric; losing any single stump alone earns 35-40/100 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task1/generator/core.py` (Seed 1011, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| AARE-HY | 35/60 | 25.45 | 0.583 | 15.00 | 13.69 | 15.35 | forced |
| ALPEN-IR | 35/60 | 78.99 | 2.82 | 33.86 | 31.82 | 35.07 | S2 |
| JURA-CM | 35/60 | 74.18 | 0.954 | 36.87 | 33.43 | 40.65 | S3 |
| NORD-EQ | 35/60 | 74.03 | 2.43 | 40.87 | 22.70 | 42.45 | S1 |
| RHEIN-FX | 35/60 | 46.41 | 1.47 | 28.30 | 23.93 | 28.98 | forced |
| SUD-CR | 35/60 | 49.60 | 0.917 | 30.10 | 24.65 | 31.61 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_intraday_draw_2027 | components | no | 278.1 | 275.7 to 281.0 | moves | - | - | lost |
| C2_haircut_gap_2027 | components | no | 126.7 | 118.1 to 128.4 | - | moves | - | lost |
| C3_cross_margin_offset_pct | components | no | 21.32 | 21.25 to 21.65 | - | - | moves | lost |
| A_NORD_EQ | asks | no | 74.03 | 72.43 to 77.27 | flips | moves | moves | lost |
| A_ALPEN_IR | asks | no | 78.99 | 75.43 to 79.86 | moves | flips | moves | lost |
| A_RHEIN_FX | asks | no | 46.41 | 44.53 to 46.99 | moves | moves | moves | lost |
| A_SUD_CR | asks | no | 49.60 | 48.41 to 50.03 | moves | moves | moves | lost |
| A_JURA_CM | asks | no | 74.18 | 72.90 to 74.82 | moves | moves | flips | lost |
| A_AARE_HY | asks | no | 25.45 | 24.69 to 25.73 | moves | moves | moves | lost |
| A_expand_tier_reserve | asks | no | 227.2 | 220.8 to 231.7 | moves | moves | moves | lost |
| A_pool_net_vm_draw | asks | no | 222.0 | 221.4 to 223.0 | moves | - | moves | lost |
| A_pool_total_reserve | asks | yes | 348.7 | 339.9 to 351.3 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 35 |
| S2 lost alone | wrong | 28 | 40 |
| S3 lost alone | wrong | 22 | 35 |
| S1 fixed alone | wrong | 16 | 23 |
| S2 fixed alone | wrong | 16 | 23 |
| S3 fixed alone | wrong | 16 | 23 |
| reflex route (every stump lost) | wrong | 9 | 12 |
| rigorous standard route | wrong | 9 | 12 |
| cutoff run route | wrong | 9 | 12 |
| generous run route | wrong | 9 | 12 |
| hedge run route | wrong | 9 | 12 |

`CORE PASS level 5  ag_task1`

Unobserved part: Three 2027 tail stress quantities held in no record: (1) unobserved midday hourly variation-margin funding peaks under 2027 volatility congestion (`V_2027 = 1.18 * V_2026`), (2) stressed wrong-way collateral haircuts at `V_stress = 44.0` above the 2026 maximum `V_w = 34`, and (3) effective omnibus cross-margin offsets at 2027 peak-overlap encumbrance `E_2027 = CHF 178.0M` (`H_avail = 62.0M`) concurrent with 2027 stress VM demand.
Instruments: `eod_margin_settlements_2026.csv` sees only netted 17:00 cash flows (files 22.70M on NORD-EQ); `treasury_pool_snapshots_2026.csv` sees balances only at 11:00 and 15:00 (raw snapshot max files 50.13M on NORD-EQ); `collateral_pledge_inventory_2026.csv` sees standalone issuer ratings only (standalone OLS files 35.07M on ALPEN-IR); `omnibus_offset_history_2026.csv` sees 2026 realized offsets mostly on light-encumbrance days (mean files 33.43M on JURA-CM).
Referee: None (no shipped file observes 2027 targets or unobserved midday peaks); forcing rests on three native-unit 2026 out-of-regime falsification checks (`observes_target: False`): F1 high-volatility 15:00 snapshot RMSE (golden 0.232 CHF M vs direct 2.856, rigorous 1.795, cutoff 2.257, over 7.113), F2 mini-stress high-WW bond haircut RMSE (golden 0.237 pp vs direct 2.316, rigorous 3.456, cutoff 2.403, over 3.966), and F3 tight-headroom daily omnibus offset RMSE (golden 1.348 pp vs direct 4.442, rigorous 4.221, cutoff 3.334, over 38.375); composite golden 1.00x vs rivals 7.44x to 25.27x.
Strongest standard route: Constant-rate intraday stock-flow (kappa=0) + standalone-issuer OLS haircuts + linear-encumbrance offset OLS files NORD-EQ 42.45M (wrong, Renew), ALPEN-IR 35.07M (wrong, Renew), JURA-CM 40.65M (wrong, Renew), RHEIN-FX 28.98M (wrong, Step Down), SUD-CR 31.61M (wrong, Step Down), AARE-HY 15.35M; refuted by F1 (7.7x), F2 (14.6x), and F3 (3.1x).
Said out loud: (S1) Client wire clearance slows nonlinearly with market volatility, still leaving 4 steps (profile-fit exponent p and book parameters on 11:00/15:00 snapshots, reconstruct hourly paths, project to 2027 schedule and volatility, compute 5-day ES95); (S2) Stress haircuts depend on ultimate-parent leverage and wrong-way factor alignment, still leaving 4 steps (traverse temporal multi-hop guarantee tree, compute book-parent factor cosine alignment, fit convex exponent q and v0 across 14,976 bond-weeks, aggregate MV-weighted gaps at V=44); (S3) Omnibus offsets saturate against unencumbered pool headroom, still leaving 4 steps (aggregate daily lot encumbrances, fit Michaelis-Menten parameters per book, extract 2027 peak overlap encumbrance from calendar, evaluate at 2027 stress demand).
Worth: S1 worth 16.4M on NORD-EQ (6.7x family spread 2.43M; band 72.43-77.27M); S2 worth 34.1M on ALPEN-IR (12.1x family spread 2.82M; band 75.43-79.86M); S3 worth 18.5M on JURA-CM (19.4x family spread 0.954M; band 72.90-74.82M).
Regimes: Each stump opens its own Expand book (S1 opens NORD-EQ, S2 opens ALPEN-IR, S3 opens JURA-CM) while shifting all 6 books outside band; over-corrections push Renew books SUD-CR and RHEIN-FX above 60M and Step-Down book AARE-HY above 35M.
Sharp: S1 wrong constant-rate fit passes full-year calm-day R2 (>0.92), right route commits to nonlinear volatility-dependent clearance fitted on 11:00/15:00 snapshots, evidence sits in `treasury_pool_snapshots_2026.csv` + `market_volatility_regime_2026.csv`, congestion kappa differs across books (0.22-1.85), owns `C1_intraday_draw_2027`; S2 wrong standalone/linear fit passes quiet-week R2, right route commits to multi-hop ultimate-parent wrong-way convexity, evidence sits in `entity_guarantee_hierarchy.csv` + `guarantor_financials_2026.csv` + `guarantor_factor_betas_2026.csv`, alignment and leverage differ sharply by book, owns `C2_haircut_gap_2027`; S3 wrong delivery-day average passes normal-day balance checks, right route commits to hyperbolic headroom-demand saturation, evidence sits in `collateral_allocation_lots_2026.csv` + `exchange_delivery_calendar_2026_2027.csv`, contention psi differs across books (2.6-12.0), owns `C3_cross_margin_offset_pct`.
Earns: Single stump lost alone earns 22/28/22 house rubric and 35/40/35 v4-ECF (all <= 50); two stumps lost (one fixed alone) earns 16/16/16 house and 23/23/23 v4-ECF (all <= 35); reflex, rigorous, cutoff, generous, and hedge all earn 9 house and 12 v4-ECF (<= 25); zero silent figures survive the reflex route.

## Stump factorial

Reflex route: Cleans all Layer 1 mess, resolves policy definitions and schedule scaling, fits constant-rate intraday stock-flow (kappa=0), standalone-issuer haircut OLS, and 2026 mean omnibus offset; files NORD-EQ 40.87M (Renew), ALPEN-IR 33.86M (Step Down), JURA-CM 36.87M (Renew), SUD-CR 30.10M (Step Down), RHEIN-FX 28.30M (Step Down), AARE-HY 15.00M (Step Down) -- misses 5 of 6 book tiers and earns 12/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Volatility-congested intraday stock-flow | stump | Constant-rate alpha (kappa=0) or EOD net settlement | L22, L28, N05 | NORD-EQ drops 74.03 -> 57.66M (flips Expand -> Renew); 35/100 v4-ECF | NORD-EQ still 53.6M (Renew), ALPEN-IR & JURA-CM still wrong; rescues C1 only (23/100 v4-ECF) | no |
| S2 Ultimate-parent wrong-way haircut convexity | stump | Standalone issuer rating OLS or linear-in-V parent fit | L08, L38, N04 | ALPEN-IR drops 78.99 -> 44.89M (flips Expand -> Renew); 40/100 v4-ECF | ALPEN-IR still 59.1M (Renew), NORD-EQ & JURA-CM still wrong; rescues C2 only (23/100 v4-ECF) | no |
| S3 Omnibus delivery-encumbrance contention saturation | stump | 2026 mean, delivery-day mean, or linear E_planned OLS | L15, L57, N02 | JURA-CM drops 74.18 -> 55.69M (flips Expand -> Renew); 35/100 v4-ECF | JURA-CM still 50.8M (Renew), NORD-EQ & ALPEN-IR still wrong; rescues C3 only (23/100 v4-ECF) | no |
| R1 Multi-source Layer 1 cleaning, crosswalks, superseded rows | reflex | Untrimmed raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct Expand books, producing 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ALPEN-IR | +18.99M above 60M Expand | 2.82M | 33.86M (wrong: Step Down) | 31.82M (wrong: Step Down) | S2 |
| JURA-CM | +14.18M above 60M Expand | 0.95M | 36.87M (wrong: Renew) | 33.43M (wrong: Step Down) | S3 |
| NORD-EQ | +14.03M above 60M Expand | 2.43M | 40.87M (wrong: Renew) | 22.70M (wrong: Step Down) | S1 |
| SUD-CR | +14.60M above 35M / -10.40M below 60M | 0.92M | 30.10M (wrong: Step Down) | 24.65M (wrong: Step Down) | forced |
| RHEIN-FX | +11.41M above 35M / -13.59M below 60M | 1.47M | 28.30M (wrong: Step Down) | 23.93M (wrong: Step Down) | forced |
| AARE-HY | -9.55M below 35M Step Down | 0.58M | 15.00M (right tier, wrong figure) | 13.69M (right tier, wrong figure) | forced |

Direct route: Reads 2026 EOD net settlements (`eod_margin_settlements_2026.csv`) scaled by 2027 notional, 2026 peak observed weekly bond haircuts (`collateral_haircut_history_2026.csv`), and 2026 full-year average cross-margin offsets (`omnibus_offset_history_2026.csv`), computed by `direct_asm` in `core.py`; lands wrong on 5 of 6 book tiers (all 3 Expand books and both Renew books).

## Data provenance

Source: Generated synthetically from a deterministic market-clearing and collateral simulation (`ag_task1/generator/core.py` and `pack.py`, Seed 1011).
Behaves like the real thing: Simulates Swiss/European CCP clearinghouse operations across 252 trading days of 2026 matching PFMI / Basel III liquidity dynamics: mean-reverting stochastic volatility with clustered stress episodes, diurnal European-US crossover variation-margin call waves that partially reverse before 17:00 EOD netting, multi-hop corporate funding-SPV guarantee trees with wrong-way financial-sector credit convexity, and monthly/quarterly IMM delivery encumbrance cycles on an omnibus cross-margin pool.
Genuine patterns: (1) Four organic multi-week volatility clusters (Feb, May, Aug, Oct 2026) driving correlated call surges and haircut expansion; (2) Diurnal intraday variation-margin wave peaking at 12:00-13:00 CET and partially reversing by 15:00-16:00 CET; (3) Monthly sovereign auction and quarterly IMM roll encumbrance surges reducing unencumbered pool headroom.
Problems by process: Legacy clearing sub-account re-keying after a mid-2025 platform cutover (`clearing_subaccount_crosswalk.csv`); quarterly collateral valuation schedule restatements carrying superseded versions; European `DD.MM.YYYY` vs ISO date exports across treasury vs clearing systems; CHF thousands in sub-account call exports vs CHF millions in treasury snapshots; dated 2026 corporate M&A re-parenting entries in `entity_guarantee_hierarchy.csv`.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 14 usable files spanning 4 formats (CSV, XLSX, PDF, JSON) across 6 clearing books, 18 sub-accounts (36,288 hourly call rows), 288 pledged ISINs (14,976 weekly haircut rows), 160 legal entities mapped to 24 ultimate parent guarantors, 21,420 daily omnibus collateral-lot rows, plus 3 unlabelled operational distractors (regulatory capital RWA summary, legacy SWIFT message latency log, and clearing fee schedule).

## Template check

Chain signature: assembly-reconciliation -> modeling -> missingness-measurement -> forecasting -> validation -> synthesis
Question form: how much (asks how much 2027 5-day ES95 stress liquidity reserve in CHF millions each clearing book requires and which credit-line renewal tier it belongs in)
Nearest build: Nearest by driver TF-IDF is task4 v12 lineage (0.05 cosine similarity) and task26 v3 (0.04); nearest by skeleton is severity none across all 28 cards and 17 client tasks. Differs in domain (quantitative finance), answer shape (`forecast-bands-drivers`), weight (`validation`), decision type (`renew_replace_lapse`), and all three open lessons (`stock_flow_accounting`, `inherited_attribute_from_other_unit`, `capacity_held_for_planned_use`).

## Frontier check

Precedents: R2 uses L22, L28, N05; R3 uses L08, L38, N04; R4 uses L15, L57, N02; R5 uses L28; R6, R7, and R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Constant-rate stock-flow achieves full-year snapshot R2 > 0.92 across calm days yet fails F1 high-volatility 15:00 residual by 7.7x; standalone-issuer haircut OLS fits quiet-week schedules cleanly yet fails F2 mini-stress wrong-way residual by 14.6x; linear encumbrance and delivery-day offset averages match normal-day pool totals yet fail F3 tight-headroom residual by 2.5x-3.3x.
Assumption made false: Calm-day settlement velocity, standalone issuing-entity credit independence, and flat/linear delivery-day cross-margin relief are waved through by standard clearing desk models; in Limmat's 2026-2027 clearing mechanics, volatility congestion slows client wires nonlinearly (`treasury_pool_snapshots_2026.csv`), funding SPVs inherit high-leverage wrong-way parent betas (`entity_guarantee_hierarchy.csv` + `guarantor_factor_betas_2026.csv`), and overlapping 2027 IMM/delivery schedules compress free headroom against surging stress demand (`collateral_allocation_lots_2026.csv` + `exchange_delivery_calendar_2026_2027.csv`).
Forcing: Tier lines at CHF 35.0M and 60.0M; golden nearest margin to any line is 9.55M (AARE-HY 25.45 vs 35.0; SUD-CR 49.60 vs 60.0 = 10.40M; NORD-EQ 74.03 vs 60.0 = 14.03M), while widest golden-family spread is 2.82M (ratio >= 4.9x). Shortcuts sit 2.3M to 37.3M on the wrong side of the lines; all six +/-20% independent perturbations on D_gross, H_stress, and theta_eff hold the exact 6-book tier call (`holds=True`).
Noun swap: Nearest skeleton on file by `skeleton.py check` is `task27` [spent] (`severity none`); swapping nouns carries over neither decision form (`forecast_figure_with_range` vs `ranked_causes_bridge`) nor mechanisms (0 overlap); PASS skeleton `ag_task1`.
Closed strategies: Deciding lessons (`stock_flow_accounting`, `inherited_attribute_from_other_unit`, `capacity_held_for_planned_use`) are all 100% OPEN with zero prior builds and zero closed-card overlap across all 45 closed cards in `overused-strategies-2026-11-21.md`; nearest closed cards (e.g. `reporting_lag_nowcast` or `composition_versus_behaviour`) operate on static lag factors or mix reweighting, whereas S1-S3 estimate continuous nonlinear stock-flow congestion, multi-hop inherited factor-aligned convexity, and hyperbolic pool-contention saturation. No closed lesson carries a deciding step.
Decisive steps: (1) S1 owns `C1_intraday_draw_2027` (CHF 278.08M, asked via workbook reserve breakdown & pool totals in `limmat_facility_renewal_model_2027.xlsx`, evidence in `hourly_ccp_calls_2026.csv` + `treasury_pool_snapshots_2026.csv` + `market_volatility_regime_2026.csv`, 4 steps left once named); (2) S2 owns `C2_haircut_gap_2027` (CHF 126.67M, in `limmat_facility_renewal_model_2027.xlsx`, evidence in `entity_guarantee_hierarchy.csv` + `guarantor_financials_2026.csv` + `guarantor_factor_betas_2026.csv` + `collateral_haircut_history_2026.csv`, 4 steps left once named); (3) S3 owns `C3_cross_margin_offset_pct` (21.32%, in `limmat_facility_renewal_model_2027.xlsx`, evidence in `collateral_allocation_lots_2026.csv` + `omnibus_offset_history_2026.csv` + `exchange_delivery_calendar_2026_2027.csv`, 4 steps left once named). Independence lattice: drop S1 alone loses C1 & NORD-EQ (call wrong, 35 v4-ECF); drop S2 alone loses C2 & ALPEN-IR (call wrong, 40 v4-ECF); drop S3 alone loses C3 & JURA-CM (call wrong, 35 v4-ECF); drop any pair loses both components & both books (23 v4-ECF); drop all three earns 12 v4-ECF.
Run routes: `generous` (full-strength stress over-correction across S1/S2/S3) files `(1, 2, 2, 2, 2, 2)` pushing RHEIN-FX (92.36M), SUD-CR (95.40M) above 60M and AARE-HY (51.83M) above 35M (12 v4-ECF); `calibrated` is `none` (no shipped file observes 2027 targets or unobserved midday peaks); `hedge` (35/65, 50/50, 20/80 blends of direct and golden) files `(0, 1, 1, 1, 0, 0)` dropping all 3 Expand books and both Renew books (12 v4-ECF); `cutoff` (empirical snapshot max + linear parent + 2026 delivery-day mean, and alt max-hc cutoff) files `(0, 1, 1, 1, 0, 0)` dropping all 3 Expand books and both Renew books (12 v4-ECF).
Validation handles: Matrix of all 14 shipped files x 3 stumps: no single file or pair observes unobserved midday non-snapshot peaks `max_h U`, 2027 `V=44` collateral haircuts, or 2027 peak-overlap `H_avail=62M` stress offsets (`no` across every target cell); every parameter is identified solely through out-of-regime 2026 native-unit dynamics validated by F1-F3 (`observes_target: False`).
Forward window: 2027 is never a restatement of 2026 history means: `clearing_schedule_2027.csv` raises notional scale (`1.06x-1.14x`), scales the volatility regime by `1.18x`, evaluates haircuts at `V_stress = 44.0` (vs 2026 peak 34), and `exchange_delivery_calendar_2026_2027.csv` increases peak concurrent delivery/IMM encumbrance to CHF 178.0M (`H_avail = 62.0M`), moving the 2026 history-mean/direct pool total (CHF 150.2M) by +198.5M to CHF 348.66M.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | 5-day ES95 rolling window count | Top 5% of 248 rolling 5-day windows = `ceil(0.05*248)=13` vs `floor=12` | Top 13 windows (mean of worst 13) | Policy LCT-LR-2027 Sec 2.1 pins `top 13 rolling 5-trading-day blocks` (`same call` under 12 or 13) |
| SF2 | Intraday peak evaluation hours | 8 hourly slots `09:00-16:00` CET vs snapshot hours only (`11:00, 15:00`) | All 8 hourly slots `09:00-16:00` CET | Policy LCT-LR-2027 Sec 2.1 pins full 8-hour intraday window; snapshots alone fail F1 |
| SF3 | Intraday stock overnight reset | Resets to 0 at 08:30 overnight settlement vs carries overnight | Resets to 0 each morning after EOD 17:00/08:30 settlement | Policy LCT-LR-2027 Sec 2.1 + `treasury_pool_snapshots_2026.csv` morning reconciliation |
| SF4 | Stressed collateral haircut baseline | Incremental haircut above `baseline_haircut_pct` vs total stressed haircut | Incremental `h(V=44) - baseline_haircut_pct` | Policy LCT-LR-2027 Sec 2.2 explicitly defines incremental stress haircut gap |
| SF5 | Guarantee hierarchy resolution date | Effective as-of `2026-12-31` vs first/historical parent row | Active guarantee chain as of `2026-12-31` | Policy LCT-LR-2027 Sec 2.2 pins year-end 2026 effective guarantee ownership |
| SF6 | Wrong-way book-parent alignment metric | Cosine similarity of normalized factor beta vectors vs unnormalized dot product | Cosine similarity clipped at `[0, 1]` | Policy LCT-LR-2027 Sec 2.2 pins normalized cosine alignment on `[0, 1]` |
| SF7 | Collateral MV basis for 2027 gap | 2027 projected pledged MV (`mv_2027`) vs 2026 year-end MV | 2027 projected MV from `clearing_schedule_2027.csv` | Policy LCT-LR-2027 Sec 2.2 pins 2027 scheduled collateral market value |
| SF8 | Omnibus pool capacity definition | Gross capacity CHF 240.0M less peak 2027 scheduled encumbrance CHF 178.0M = CHF 62.0M | Free headroom `H_avail = 62.0M` | Policy LCT-LR-2027 Sec 2.3 + `exchange_delivery_calendar_2026_2027.csv` |
| SF9 | C3 cross-margin weighting basis | Fixed 2027 scheduled notional weights vs dynamic S1 draw weights | Fixed 2027 scheduled weights (`sched_weight` in `clearing_schedule_2027.csv`) | Policy LCT-LR-2027 Sec 2.3 pins schedule-weighted average (ensuring C3 independence) |
| SF10 | Superseded collateral schedule versions | Latest `version_id` / `as_of_date` per ISIN vs average across versions | Latest active version per ISIN | Policy LCT-LR-2027 Sec 3.1 + standard clearing register semantics |
| SF11 | Sub-account call unit conversion | Convert legacy `CHF_k` sub-account rows (`/ 1000`) to CHF M before aggregating to book | All calls in CHF millions | Column `currency_unit` (`CHF_K` vs `CHF_M`) explicit in `hourly_ccp_calls_2026.csv` |
| SF12 | Renewal tier boundary inequality | Closed lower bound `>= 60.0` Expand, `35.0 <= R < 60.0` Renew, `< 35.0` Step Down | `>= 60.0` / `[35.0, 60.0)` / `< 35.0` | Policy LCT-LR-2027 Sec 4.1 (`same call`: nearest book is 9.55M from any line) |
| SF13 | Nonlinear stress functional form | Power-law vs softplus-power (S2); Michaelis-Menten vs Hill (S3); Huber vs OLS (S1-S3) | Blind NLS power / Michaelis-Menten | All 15 honest variants yield identical tier call and tight bands |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Tier lines (Step Down / Renew / Expand) | CHF 35.0M / CHF 60.0M | `limmat_liquidity_reserve_policy_2027.pdf` Section 4.1 |
| 2027 stress tail volatility index `V_stress` | 44.0 | `limmat_liquidity_reserve_policy_2027.pdf` Section 2.2 |
| 2027 market volatility scaling multiplier | 1.18 | `clearing_schedule_2027.csv` and Policy Section 2.1 |
| Omnibus pool gross capacity `K_pool` | CHF 240.0M | `limmat_liquidity_reserve_policy_2027.pdf` Section 2.3 |
| 2027 peak overlap delivery/IMM encumbrance | CHF 178.0M (`H_avail = 62.0M`) | Aggregated from `exchange_delivery_calendar_2026_2027.csv` |
| Rolling 5-day ES95 window count | Top 13 of 248 windows | `limmat_liquidity_reserve_policy_2027.pdf` Section 2.1 |
| S1 congestion exponent `p`, `(alpha0, kappa, gamma)` | Estimated blindly per book/pool | Fitted via profile NLS from 11:00/15:00 snapshots (family spread <= 2.43M) |
| S2 convexity `(q, v0, b_dur, b_lev, b_ww)` | Estimated blindly on 14,976 bond-weeks | Fitted via NLS on `collateral_haircut_history_2026.csv` (family spread <= 2.82M) |
| S3 saturation `(theta_max, psi)` | Estimated blindly per book | Fitted via NLS on `omnibus_offset_history_2026.csv` (family spread <= 0.95M) |

Variant battery: 15 variants of every modelled transport were run across S1 (Huber, Cauchy, volatility-weighted NLS, Monte Carlo innovation peak expectation, 85% subsample), S2 (Huber, smooth softplus-power, fixed-v0 power, MV-weighted NLS, 85% subsample), S3 (Huber, inverse-offset WLS, free-exponent Hill curve, 85% subsample), and joint Huber S1+S2+S3; every variant files the same call and lands inside each tight figure band.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 6 active client clearing books in `clearing_schedule_2027.csv` (Policy Sec 1.1). |
| 2 | Outcome unit: CHF millions for reserves, gross draw, and haircut gaps; percent for omnibus offset (Policy Sec 2.0). |
| 3 | Time window: 252 Swiss/Eurex trading days of 2026 (`2026-01-02` to `2026-12-30`), projected to 2027 schedule as-of `2027-01-12`. |
| 4 | Reserve identity: `R_b = D_{b,gross,2027} * (1 - theta_{b,eff,2027}) + H_{b,stress,2027}` (Policy Sec 2.0). |
| 5 | ES95 window definition: arithmetic mean of worst 13 rolling 5-trading-day cumulative daily peak draws (Policy Sec 2.1). |
| 6 | Intraday hours: 8 hourly slots `09:00-16:00` CET, morning reset after 08:30 overnight settlement (Policy Sec 2.1). |
| 7 | Snapshot timing: treasury pool balances measured at `11:00` and `15:00` CET daily (`treasury_pool_snapshots_2026.csv`). |
| 8 | 2027 call scaling: book-specific `sched_notional_2027` and market `vol_scale_2027 = 1.18` in `clearing_schedule_2027.csv`. |
| 9 | Haircut gap definition: sum over book's pledged ISINs of `mv_2027 * (h(V=44) - baseline_haircut_pct) / 100` (Policy Sec 2.2). |
| 10 | Corporate hierarchy: traverse active `effective_from <= 2026-12-31 <= effective_to` chains to root ultimate parent guarantor. |
| 11 | Wrong-way alignment: normalized cosine similarity between book and ultimate parent 6-factor beta vectors, clipped to `[0, 1]`. |
| 12 | Omnibus capacity: `K_pool = CHF 240.0M`, daily free headroom `H_avail_d = K_pool - E_planned_d` from `collateral_allocation_lots_2026.csv`. |
| 13 | 2027 stress encumbrance: peak overlapping scheduled delivery/IMM/auction encumbrance from `exchange_delivery_calendar_2026_2027.csv` (`CHF 178.0M`). |
| 14 | 2027 stress VM demand: `l_stress_2027` per book filed in `clearing_schedule_2027.csv`. |
| 15 | C3 weighting: fixed 2027 schedule weights `sched_weight` from `clearing_schedule_2027.csv` (independent of S1). |
| 16 | Tier thresholds: Expand `>= 60.0`, Maintain/Renew `35.0 to < 60.0`, Step Down `< 35.0` CHF M (Policy Sec 4.1). |
| 17 | Sub-account crosswalk: map legacy `ACCT-` codes via `clearing_subaccount_crosswalk.csv` and convert `CHF_K` rows by `/ 1000`. |
| 18 | Superseded versions: retain only highest `version_id` active on `2026-12-31` in `collateral_pledge_inventory_2026.csv`. |
| 19 | Missing/distractor files: RWA capital summary, SWIFT latency log, and clearing fee schedule are outside Policy LCT-LR-2027 scope. |
| 20 | Method freedom: any honest blind statistical specification passing F1-F3 lands inside the 15-variant band and files the same call. |
| 21 | Deliverables: `limmat_facility_renewal_model_2027.xlsx` and `limmat_liquidity_reserve_forecast_2027.csv` (columns pinned in Policy Sec 5). |
| 22 | Reporting precision: exact full-precision computation in model; display rounding in Policy Sec 5 (never in `prompt.txt`). |

## Literal reader

A reader executing Policy LCT-LR-2027 literally computes `R_b = D_{b,gross,2027} * (1 - theta_{b,eff,2027}) + H_{b,stress,2027}` for all 6 books, ranks each against `[35.0, 60.0]` CHF M, evaluates `C1`, `C2`, `C3` per Sections 2.1-2.3, and outputs the CSV columns listed in Section 5. Because the policy defines the WHAT (estimand and filing schema) without naming any econometric model, the literal reader still faces all three analytical modeling choices (S1-S3) and reaches the exact golden call only by validating nonlinear models against F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking for each Limmat Clearing client book's 2027 5-day ES95 stress liquidity reserve in CHF millions and its credit-line renewal tier (expansion, renewal, step-down), (2) the request for a workbook with book-level forecasts, uncertainty ranges, pool totals, a book comparison chart, and 2026-to-2027 reserve breakdown tabs, and (3) the matching book-level CSV for the treasury facility register. It must NEVER add rounding rules, attached filenames, data-gap hints, method names, warning words, or a requester title.

## Build brief

World: Limmat Clearing & Treasury AG (Zurich, Switzerland, CHF), 6 client clearing books (`NORD-EQ`, `ALPEN-IR`, `RHEIN-FX`, `SUD-CR`, `JURA-CM`, `AARE-HY`), 18 sub-accounts, 252 trading days of 2026 (`2026-01-02` to `2026-12-30`), as-of date `2027-01-12`, using exact `core.py` Seed 1011 arrays and dials (`TIER_LINES=[35,60]`, `V_STRESS_2027=44.0`, `V_VOL_SCALE_2027=1.18`, `K_POOL_CHF_M=240.0`, `E_PLANNED_2027_PEAK=178.0`).
Frozen: All `core.py` generating parameters, Seed 1011 simulation arrays, blind golden estimators (`fit_s1_golden`, `fit_s2_golden`, `fit_s3_golden`), 15-variant battery, falsification checks F1-F3, and `figures.json` targets (`ALPEN-IR 78.99M`, `JURA-CM 74.18M`, `NORD-EQ 74.03M`, `SUD-CR 49.60M`, `RHEIN-FX 46.41M`, `AARE-HY 25.45M`, `C1 278.08M`, `C2 126.67M`, `C3 21.32%`, `Expand 227.20M`, `Net VM 222.00M`, `Total 348.66M`).
Files: 14 usable files in `target/`: (1) `limmat_liquidity_reserve_policy_2027.pdf` (governing standard via `officepdf.py` pinning formulas, tier lines, and CSV schema); (2) `treasury_liquidity_committee_brief_2027.pdf` (context capacity report via `officepdf.py` summarizing 2026 facility utilization with zero wrong numbers and zero model hints); (3) `hourly_ccp_calls_2026.csv` (36,288 rows: 18 sub-accounts x 252 days x 8 hours, with legacy `ACCT-` codes and mixed `CHF_K`/`CHF_M` units); (4) `eod_margin_settlements_2026.csv` (1,512 rows: book x day EOD net VM); (5) `treasury_pool_snapshots_2026.csv` (3,024 rows: book x day x `{11:00, 15:00}` with mixed European/ISO dates); (6) `market_volatility_regime_2026.csv` (252 daily + 52 Friday flags of Swiss/Euro volatility index); (7) `clearing_subaccount_crosswalk.csv` (18 sub-account mappings + legacy re-keying); (8) `collateral_pledge_inventory_2026.csv` (~340 rows including 288 active ISINs + ~52 superseded draft versions); (9) `entity_guarantee_hierarchy.csv` (~220 rows mapping 160 issuers through 1-4 hops to 24 ultimate parents, with dated M&A re-parenting); (10) `guarantor_financials_2026.csv` (24 ultimate parent leverage & credit metrics + 160 standalone issuer metrics); (11) `guarantor_factor_betas_2026.csv` (24 ultimate parents + 6 clearing books across 6 macro risk factors); (12) `collateral_haircut_history_2026.csv` (14,976 rows: 288 ISINs x 52 weeks); (13) `collateral_allocation_lots_2026.csv` (21,420 rows: 252 days x 85 lots/day of encumbered vs free omnibus pool lots); (14) `omnibus_offset_history_2026.csv` (1,512 rows: book x day gross VM demand & realized offset ratio); (15) `exchange_delivery_calendar_2026_2027.csv` (scheduled delivery, auction, and IMM roll windows across 2026-2027 summing to peak overlap 178.0M in 2027); (16) `clearing_schedule_2027.xlsx` (2027 notional multipliers, `sched_weight`, `l_stress_2027`, `mv_2027` book targets, normalized via `postprocess.py`); plus 3 unlabelled distractors (`basel_rwa_capital_summary_2026.xlsx`, `swift_wire_ack_latency_2026.csv`, `clearing_venue_fee_schedule_2026.pdf`). No file may carry target 2027 reserves or unobserved midday peaks.
Never filed: Never mention volatility congestion exponent, power-law haircut convexity, Michaelis-Menten saturation, wrong-way parent trap, shortcut names, or any golden forecast figure anywhere in `target/` or `prompt.txt`; never ship a README, data dictionary, or notes sheet.
Goldens: `limmat_facility_renewal_model_2027.xlsx` (executive summary with live Excel formulas, reserve comparison bar chart, S1 stock-flow tab, S2 parent-hierarchy haircut tab, S3 omnibus contention tab, F1-F3 falsification tab, 15-variant & rival routes sensitivity tab; normalized via `postprocess.py`) and `limmat_liquidity_reserve_forecast_2027.csv` (exact Policy Section 5 schema, emitted strictly from `figures.json`).
Free: Realistic Zurich corporate issuer/SPV/guarantor names, Layer 1 formatting details, distractor contents, visual chart styling, and executive memo narrative tone.

## Tried and rejected

- Initial tier lines `[30, 45]` CHF M sat too low relative to simulated call/MV scale (leaving all 3 Expand books >74M so single-stump drops failed to cross 45M); recalibrated cleanly to `[35, 60]` CHF M with balanced margins holding full +/-20% perturbations.
- Fixed quadratic softplus (`sp**2`) in S2 variant widened ALPEN-IR family spread to 4.64M; replaced with free-exponent softplus-power, tightening family spread to 2.82M and raising coupled non-ECF asks to 100%.
