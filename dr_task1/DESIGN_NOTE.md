# Design Note: dr_task1 (Architecture v1)

## Draw

- **Analysis type:** Opportunity Sizing & Decision Support (`opportunity-sizing-decision`)
- **Answer shape:** Scenarios with the point where the call flips (`scenarios-flip`)
- **Weight:** Synthesis (`synthesis`): combining a reconciled multi-sleeve prime-broker performance ledger, a causally attributed cross-stock execution impact model, and an asymmetric variance-risk-premium forward dispersion bound into one interval-clearing capital commitment call.
- **Domain & task type:** Quantitative Finance (`quantitative-finance`) / Portfolio Construction & Risk (`portfolio-construction-risk`).
- **World & decision:** Limmat Education and Heritage Foundation (Zurich, Switzerland, CHF) evaluates its live 2022-2026 Alpine Systematic Equity (130/30 active-extension) mandate at FY2026 period close to authorize the largest FY2027 capital commitment tier among CHF 140M, CHF 235M, CHF 285M, and CHF 340M (or hold at its current CHF 84M pilot scale) whose 95% one-sided lower confidence bound on annualized net active return strictly clears +200 bps/yr.
- **Golden call:** Authorize the **CHF 140M** commitment tier (reject CHF 235M, CHF 285M, CHF 340M, and Hold at CHF 84M). At CHF 140M, point net active return is +602.1 bps/yr and the 95% lower confidence bound is **+270.4 bps/yr** (>= +200 bps floor). At CHF 235M, point net active return is +470.7 bps/yr (> +200 bps), yet the honest 95% lower confidence bound falls to **+139.0 bps/yr** (< +200 bps), with CHF 285M at +58.9 bps/yr and CHF 340M at -37.0 bps/yr.

## Deep reasoning

- **Task type:** Quantitative Finance / `portfolio-construction-risk` serves `opportunity-sizing-decision` directly by sizing the binding institutional AUM capacity of an active-extension equity mandate under an interval-clearing return floor.
- **Domain test:** Every deciding step relies on institutional equity portfolio construction and market microstructure (omnibus prime-broker fill-slice average-price re-attribution, internal short-locate boxing against long-only sleeves, Benzaquen-Bouchaud cross-stock market impact identified from exogenous sibling-sleeve cash-flow orders, and Driessen-Maenhout-Vilkov asymmetric index-versus-constituent VRP dispersion deconvolution); swapping the nouns to another field breaks the prime-brokerage, order-book, and option-pricing identities.
- **Swap:** Replacing equities, prime-broker omnibus locates, intraday fill slices, and Eurex strike smiles with retail stores or power feeders destroys both the internal short-boxing mechanism and the index-minus-constituent variance identity `Disp^2 = V_stk - V_idx`.
- **Where the weight sits:** Equally across three genuinely different analytical steps: (R1, 25 pts) multi-sleeve omnibus execution and daily short-locate reconciliation (`reconciliation_or_entity_linkage`), (R2, 25 pts) causal cross-stock execution impact attribution (`attribution_or_causal_analysis`), and (R3, 25 pts) forward physical cross-sectional dispersion and uncertainty estimation (`model_or_estimator_choice`, the sole model-choice step).
- **Layer 1:** Process-native institutional market hygiene across the unified trading system: corporate-action split/consolidation and ticker/ISIN remapping across 2022-2026 (`corporate_actions_registry.xml`), T+2 settlement alignment bridging trade blotters to 60 month-end custodian snapshots, and strike-grid OTM put/call boundary alignment on Eurex option chains.
- **Not one thing:** Three independent analytical errors move separate candidate commitment tiers (`S1` flips CHF 235M, `S3` flips CHF 285M, `S2` flips CHF 340M), and any single error fixed alone on the reflex route leaves two other errors intact and scores 35/100 on a wrong call.
- **One-fact test:** Even when each step's mechanism is stated aloud in one sentence, the obvious one-step shortcut (`arrival_px - omnibus_avg_px` plus month-end holdings for S1; naive total-sector peer regression for S2; symmetric index-VRP deflation of raw risk-neutral dispersion for S3) misses both the commitment call and 100% of its step's graded bands.
- **Not semantics:** Every column, currency, day-count convention (ACT/360), confidence level (95% one-sided normal LCB over the 5-year evaluation basis), and standalone mandate definition is filed explicitly in `ic_mandate_review_fy2027.docx` and `pb_master_fee_schedule.txt`; reading every definition perfectly still fails under standard methodology.
- **Not rule application:** Applying the +200 bps LCB authorization rule is one line of arithmetic; the hardness sits entirely in reconstructing standalone gross alpha, identifying causal cross-stock execution impact, and recovering physical forward dispersion.
- **Estimand:** For each candidate tier `Q in {CHF 140M, 235M, 285M, 340M}`, the FY2027 95% one-sided lower confidence bound `LCB_95(Q) = Alpha_standalone - DeltaC_scale(Q) - H_95`, evaluated against the +200 bps/yr floor.
- **No decoy:** No memo, summary, or officer recommends a wrong tier or wrong method; `custodian_daily_nav_2022_2026.csv` is an accurate audited custodian accounting ledger on an omnibus basis rather than a planted error.
- **No replay:** All three deciding mechanisms (`omnibus_fill_and_boxed_borrow_reattribution`, `exogenous_flow_cross_impact_attribution`, `asymmetric_vrp_implied_dispersion_risk`) are virgin open lessons absent from all 55 closed strategies and all committed, approved, and in-flight cards.
- **Pinned:** Every business WHAT (candidate tiers, +200 bps hurdle, 95% one-sided LCB formula on 5-year active tracking-error basis, standalone no-cross-subsidy basis, ACT/360 stock-loan basis, FY2027 target rebalance blueprint) is filed in `ic_mandate_review_fy2027.docx`, `pb_master_fee_schedule.txt`, and `fy2027_target_rebalance_blueprint.xlsx`.
- **Run forecast:** Frontier runs are projected to lose on `method shortcut` (accepting custodian omnibus NAV / month-end snapshots in R1, fitting single-stock nonlinear Almgren-Chriss in R2, using block-bootstrap or flat index IV in R3) and `self-confirming check` (passing month-end NAV tie-out, single-stock 5-fold CV, and white-noise daily/monthly return diagnostics), landing at 10-35/100 on Authorize CHF 340M or CHF 235M.
- **Strategy label:** Multi-mechanism institutional capacity sizing across reconciliation, causal market-impact attribution, and option-implied dispersion risk (open, not measured dead).
- **Lesson:** Real institutional strategy capacity cannot be sized from omnibus-level accounting returns, diagonal single-stock TCA, or index-level volatility; standalone alpha, causal cross-stock execution impact, and asymmetric index-versus-constituent VRP dispersion each shift the binding commitment tier by over 115 bps.
- **Depth level:** 5 (three genuinely independent all-hard steps of three distinct analytical kinds at 25/25/25 + 15 REC + 10 IF = 100, three distinct open members opened by three different stumps, three distinct wrong calls among single drops, 0/756 cross-product variant flips).

## Stump screen

| Candidate | Kind | Clean-data & 2.5h-solver screen | One-fact test | Kept |
|---|---|---|---|---|
| S1: Omnibus pre-arrival average-price fill replay + daily rebuilt short-locate boxing | `reconciliation_or_entity_linkage` | Passes: aggregate slippage (+7 bps) masks +26 bps solo vs -23 bps co-traded cross-subsidy; month-end snapshots tie to NAV while missing intra-month special-borrow turnover (82.7% billing closure error) | Passes: raw arrival-gap + month-end holdings misses both call and 100% of R1 | Kept |
| S2: Causal cross-stock peer impact identified via exogenous Legacy cash-flow orders | `attribution_or_causal_analysis` | Passes: single-stock nonlinear Almgren-Chriss fits right positive sign and passes 5-fold CV; naive total-sector peer regression confounds upward by +85% via informed alpha drift | Passes: total-sector peer regression misses both call and 100% of R2 | Kept |
| S3: Forward physical cross-sectional dispersion via asymmetric index vs constituent VRP MFIV | `model_or_estimator_choice` | Passes: 2022-2026 daily/monthly/quarterly active returns are stationary white noise and Dec-2026 index MFIV is flat (20.02% vs 20.53%), masking a +9.75 pt constituent MFIV surge | Passes: symmetric index-VRP deflation misses both call and 100% of R3 | Kept |
| C4: Time-weighted vs money-weighted return (Dietz/IRR) on custodian flows | `reconciliation_or_entity_linkage` | Fails: standard CFA reflex implemented immediately by any 2.5-hour solver | Fails: one-line TWR formula recovers exact figure | Not kept |
| C5: Bid-ask Roll negative lag-1 autocorrelation masking multi-week variance persistence | `model_or_estimator_choice` | Fails: a 2.5-hour solver computes monthly and quarterly active return volatility immediately and detects variance-ratio inflation in minutes | Fails: checking monthly return std recovers the figure | Not kept |

## Stump core

- **Unobserved part:** Three unprinted economic quantities in the unified 2022-2026 Limmat trading system: (S1) Alpine Systematic's standalone post-release fill prices and daily intra-month external street borrow cost absent Legacy-sleeve cross-subsidies, (S2) mechanical cross-stock market-impact coefficient `lam_cross` free of informed sector alpha drift, and (S3) forward FY2027 physical cross-sectional dispersion `Disp_2027^P` stripped of asymmetric index vs constituent variance risk premiums.
- **Instruments:** (S1) Chronological 6-slice intraday omnibus fill ledger (`pb_omnibus_executions_2022_2026.csv`), OMS release timestamps (`oms_order_staging_2022_2026.csv`), corporate actions (`corporate_actions_registry.xml`), 60 month-end holdings snapshots (`custodian_holdings_monthend.parquet`), and SIX/DataLend daily external borrow rates (`six_slb_market_rates_2022_2026.parquet`); (S2) solo-ticker fills paired with overlapping-window exogenous Legacy-sleeve donor/grant cash-flow trades (`endowment_sleeve_cashflows.csv`) and afternoon non-overlapping placebo trades; (S3) 60-month 3m/6m/12m Eurex strike-by-strike index and constituent option quotes (`eurex_option_surface_2022_2026.parquet`) paired with `market_daily_bars_2022_2026.parquet`.
- **Referee:** Three distinct operational falsification and accounting closure checks (composite normalized discrepancy = `0.229` on Golden vs `6.67` to `11.9` across all rivals, >29x separation, never observing the forward target): (a) Prime-broker omnibus external stock-loan billing closure error against `pb_omnibus_borrow_billing.tsv` (`0.00%` daily-rebuilt Golden vs `82.70%` month-end holdings Rigorous/Calibrated), (b) Non-overlapping afternoon Legacy cash-flow placebo cross-impact slope (`0.0249` Golden vs `0.4690` Rigorous single-stock miss and `0.5253` naive total-peer confounding error; Legacy 5-day post-trade return `-0.42 bps` vs Alpine directional peer `+37.99 bps`), and (c) Historical 12-month realized-vs-projected physical dispersion calibration bias (`0.19%` Golden vs `10.60%` Rigorous Index-IV route).
- **Strongest standard route:** Reconciles custodian NAV to month-end holdings (accepting custodian-booked `omnibus_avg_px` and pricing borrow boxing on 60 month-end snapshots -> `742.52 bps/yr`), fits multi-factor nonlinear single-stock Almgren-Chriss NLS with sector fixed effects (`12.99 / 30.16 / 37.82 / 45.52 bps/yr`), and applies Newey-West/block-bootstrap active SE scaled by the flat Dec-2026 Eurex index IV ratio (`176.17 bps/yr`), filing Authorize CHF 340M (`LCB = +536.8 bps`) and earning **10/100** on the v6 rubric.
- **Said out loud:** (S1) Removing omnibus average-price and internal short-boxing subsidies still requires 4 dependent steps (corporate-action linkage, chronological remaining-open fill-slice replay, daily T+2 position rebuild closing 60 month-end snapshots and omnibus billing, and daily street-rate accrual); (S2) Accounting for sector cross-impact still requires 4 dependent steps (separating solo executions, joining exogenous Legacy cash-flow orders by overlapping intraday window, estimating power-law self + cross impact with afternoon placebo verification, and projecting over the FY2027 blueprint); (S3) Using Eurex options for forward dispersion still requires 4 dependent steps (strike-level Breeden-Litzenberger MFIV integration, separate index vs constituent multi-maturity Q-to-P VRP calibration, physical dispersion inversion `sqrt(V_stk_P - V_idx_P)`, and active-risk-to-dispersion elasticity mapping).
- **Worth:** `S1` worth `116.7 bps` on `CHF_235M` (`4.4x` honest family spread `26.2`); `S2` worth `328.6 bps` on `CHF_340M` (`7.0x` honest family spread `46.7`); `S3` worth `156.2 bps` on `CHF_285M` (`4.4x` honest family spread `35.2`).
- **Regimes:** Golden `(1, 0, 0, 0)` (Authorize CHF 140M: `CHF_140M = +270.4`, `CHF_235M = +139.0`, `CHF_285M = +58.9`, `CHF_340M = -37.0`); `S1` dropped alone -> `(1, 1, 0, 0)` (Authorize CHF 235M); `S3` dropped alone -> `(1, 1, 1, 0)` (Authorize CHF 285M); `S2` dropped alone -> `(1, 1, 1, 1)` (Authorize CHF 340M); `S1/S2/S3` over-corrected alone and `generous` -> `(0, 0, 0, 0)` (Hold at CHF 84M).
- **Sharp:** All 15 paired battery specifications and all **756/756** full cross-product combinations (`7 S1 x 9 S2 x 12 S3`) file `(1, 0, 0, 0)` (`0/756 flips`; `min(CHF_140M) = +255.47 bps`, `max(CHF_235M) = +193.83 bps`); 5/5 independent simulation seeds land on the identical call `(1, 0, 0, 0)`.
- **Earns:** Golden `100`; any 1 hard step lost alone `60`; any 2 hard steps lost (`R1+R2`, `R1+R3`, `R2+R3`) `35`; any 1 stump fixed alone on reflex `35`; reflex `10`; rigorous `10`; calibrated `10`; cutoff `10`; generous `10`; hedge `10`. Verified by `dr_task1/generator/core.py` (`CORE PASS level 5`).

## Build brief

- **World:** Unified 2022-2026 Swiss/DACH institutional endowment trading, custody, stock-loan, and Eurex listed-option operational system for Limmat Education and Heritage Foundation (Zurich, CHF): 1,257 realistic trading days across 60 months, 238 equities across 8 sectors with 14 IPOs, 11 delistings, 18 stock splits, 4 equity sleeves (`ALPINE_SYS` at CHF 84M pilot scale, `HELVETIA_CORE` CHF 310M, `DACH_QUALITY` CHF 220M, `RHEIN_INCOME` CHF 175M) sharing omnibus prime-broker account `PB_MASTER_CH04`.
- **Frozen:** `dr_task1/generator/core.py` seed `20261218`, all physical microstructure/VRP/subsidy equations, the +200 bps 95% one-sided LCB floor, the four candidate commitment tiers (`CHF 140M, 235M, 285M, 340M`), the seven graded step figures (`F1_alpha`, `F1_subsidy`, `F2_drag140`, `F2_drag235`, `F2_drag340`, `F3_disp27`, `F3_h95`), and the Golden Call (**Authorize CHF 140M**).
- **Files:** 14 domain-authentic files across 7 formats (ZERO SQLite, ZERO Policy PDF): `custodian_daily_nav_2022_2026.csv`, `pb_omnibus_executions_2022_2026.csv` (large messy CSV ~36,400 rows), `oms_order_staging_2022_2026.csv` (large messy CSV ~24,860 rows), `endowment_sleeve_cashflows.csv`, `custodian_holdings_monthend.parquet`, `market_daily_bars_2022_2026.parquet`, `six_slb_market_rates_2022_2026.parquet`, `eurex_option_surface_2022_2026.parquet`, `pb_omnibus_borrow_billing.tsv`, `fy2027_target_rebalance_blueprint.xlsx`, `corporate_actions_registry.xml`, `ic_mandate_review_fy2027.docx` (internal Investment Committee review memo pinning WHAT definitions), `pb_master_fee_schedule.txt` (prime-broker omnibus fee and netting notice), plus three unlabelled endowment distractors (`endowment_grant_disbursements_2022_2026.csv`, `swiss_sovereign_bond_ladder_coupons.tsv`, `cantonal_scholarship_stipends.json`).
- **Never filed:** Any pre-computed standalone return table, any per-day holdings table, any cross-impact regression parameter, any pre-computed MFIV or VRP multiplier, any hint toward omnibus slice replay, sibling-sleeve cash-flow identification, or asymmetric VRP, and any model-selection contest rule.
- **Goldens:** `alpine_capacity_analysis.xlsx` (tabs: `Mandate Decision Summary`, `Omnibus Return Reconciliation`, `Cross-Impact Execution Cost`, `Eurex Dispersion Uncertainty`, `Tier Sizing Schedule`) and `fy2027_mandate_sizing_deck.pptx` (6 executive slides opening with the CHF 140M commitment call).
- **Free:** Exact ticker symbols, Zurich custodian/broker legal phrasing, slide visual layout, and benign domain-native formatting quirks (non-deciding Swiss date stamps in operational logs, exchange venue codes, quote precision rounding) provided every golden figure reproduces identically from `target/`.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Standalone gross active return and omnibus cross-subsidy reconciliation (`reconciliation_or_entity_linkage`) | hard | S1 | Standalone gross active return `668.8 bps/yr` (`F1_alpha`, band `652.7 to 695.6`) and stripped omnibus cross-subsidy `116.7 bps/yr` (`F1_subsidy`, band `113.1 to 128.1`: `37.5 bps` fill + `79.2 bps` short-boxing) | 25.0 |
| Independent step 2: Causal scale-up execution and cross-impact capacity drag (`attribution_or_causal_analysis`) | hard | S2 | Incremental annualized scale-up drag above CHF 84M pilot: `66.8 bps/yr` at CHF 140M (`F2_drag140`, band `59.6 to 72.6`), `198.1 bps/yr` at CHF 235M (`F2_drag235`, band `173.7 to 212.3`), and `374.1 bps/yr` at CHF 340M (`F2_drag340`, band `321.8 to 404.8`) | 25.0 |
| Independent step 3: Forward FY2027 physical dispersion and 95% active-return uncertainty half-width (`model_or_estimator_choice`) | hard | S3 | Forward FY2027 physical cross-sectional dispersion `29.79%` (`F3_disp27`, band `27.89% to 30.40%`) and 95% one-sided lower-bound half-width `331.7 bps/yr` (`F3_h95`, band `309.6 to 338.9`) | 25.0 |

- **Pair test:** Verified arithmetically in `core.py`: `F1_alpha` and `F1_subsidy` depend strictly on R1 (0.00 bps shift when S2 or S3 is lost); `F2_drag140`, `F2_drag235`, and `F2_drag340` sit on disjoint solo-ticker fills and depend strictly on R2 (0.00 bps shift when S1 or S3 is lost); `F3_disp27` and `F3_h95` depend strictly on R3 (<0.2% sensitivity to Step 1 mean adjustment, 0.00 bps shift when S1 or S2 is lost).
- **Combine:** For each tier `Q`, `LCB_95(Q) = F1_alpha - DeltaC_scale(Q) - F3_h95`, evaluated against the +200 bps/yr authorization floor (`CHF 140M = +270.4 bps >= 200` CLEARS; `CHF 235M = +139.0 bps < 200` FAILS; `CHF 285M = +58.9 bps < 200` FAILS; `CHF 340M = -37.0 bps < 200` FAILS). Combine figures are ungraded; only the resulting commitment call carries the 15-point Recommendation item.
- **Points shape:** Recommendation 15.0 + R1 25.0 (2 items x 12.5) + R2 25.0 (3 items x 8.33) + R3 25.0 (2 items x 12.5) + Instruction Following 10.0 = 100.0 (largest single criterion 12.5 < 20.0). One hard step lost alone earns 60; any two hard steps lost earn 35; reflex, rigorous, and all four run routes earn 10.

## Alternative paths

- **Valid routes:** Fifteen full end-to-end methodological specifications (and all 756 cross-product combinations) hold the exact Authorize CHF 140M call (`CHF_140M` spans `+255.5 to +292.2 bps`; `CHF_235M` spans `+109.1 to +193.8 bps`): in R1, remaining-open pro-rata (`668.8 bps`), target-weighted FIFO (`684.6 bps`), equal post-release slice weighting (`664.2 bps`), ACT/365 borrow day-count (`670.0 bps`), corporate-action-day exclusion (`669.1 bps`), and geometric compounding (`666.0 bps`); in R2, profile-fitted power-law (`198.1 bps` at 235M), fixed exponent 0.55 (`196.4 bps`) or 0.60 (`207.8 bps`), sector fixed effects (`198.5 bps`), notional-weighted WLS (`199.3 bps`), inverse-variance WLS (`197.2 bps`), exogenous-days-only estimation (`201.4 bps`), and 1%-trimmed robust regression (`198.8 bps`); in R3, pooled 3m/6m/12m proportional VRP (`29.79%`, `331.7 bps`), 12m-only (`29.62%`), 6m-only (`29.88%`), 3m-only (`29.51%`), median VRP (`29.40%`), log-ratio VRP (`29.74%`), affine OLS VRP (`29.11%`), Simpson/trimmed MFIV integration (`29.75%`), and non-overlapping quarterly windows (`28.45%`).
- **Wrong approaches:** (1) Standard institutional shortcut (month-end custodian reconciliation `742.5 bps`, nonlinear single-stock Almgren-Chriss `30.2 bps` at 235M / `45.5 bps` at 340M, and flat index-IV scaled historical SE `176.2 bps`) authorizes CHF 340M (`+536.8 bps` LCB), refuted by 82.7% omnibus billing closure error, `0.469` unmodeled exogenous peer cross-impact, and `10.60%` historical dispersion calibration bias; (2) Naive conservative over-correction (worst-slice fill penalty + p88 special borrow `549.7 bps`, confounded total-sector peer regression `153.6 bps` at 140M, and unnetted raw constituent MFIV `435.4 bps`) wrongly holds at CHF 84M (`-26.2 bps` LCB at 140M), refuted by `58%` billing error, `0.525` informed-drift confounding bias (`+38.0 bps` Alpine 5-day alpha vs `-0.4 bps` Legacy), and `+12 pt` historical dispersion over-prediction.

## Results chain

| ID | Result | Area | Pinned by | Band | Hurried failure | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| C1 | Standalone pilot gross active return (`668.8 bps/yr`) and stripped omnibus cross-subsidy (`116.7 bps/yr`) | assembly-reconciliation | `ic_mandate_review_fy2027.docx` standalone return definition and double-entry closure to `pb_omnibus_borrow_billing.tsv` | `652.7-695.6` / `113.1-128.1` bps/yr | `self-confirming` check: month-end holdings tie to custodian NAV and aggregate slippage looks benign (+7 bps), masking pre-arrival fill subsidy and intra-month special-borrow boxing | independent: custodian NAV, OMS staging, omnibus fills, corporate actions, month-end holdings, SLB rates | Step 1 result (`F1_alpha`, `F1_subsidy`, 25.0 pts) |
| C2 | Causal cross-stock peer impact parameter and incremental scale-up execution drag (`66.8 / 198.1 / 374.1 bps/yr` at 140M / 235M / 340M) | causal-reasoning | Overlapping-window exogenous Legacy cash-flow peer orders in `endowment_sleeve_cashflows.csv` and FY2027 blueprint | `59.6-72.6` / `173.7-212.3` / `321.8-404.8` bps/yr | `method shortcut`: fits single-stock nonlinear Almgren-Chriss omitting correlated sector cross-impact, or `first story` naive total-peer regression confounded by informed sector alpha drift | independent: solo fills, Legacy cash-flow orders, market daily bars, FY2027 rebalance blueprint | Step 2 result (`F2_drag140`, `F2_drag235`, `F2_drag340`, 25.0 pts) |
| C3 | Forward FY2027 physical cross-sectional return dispersion (`29.79%`) | modeling | Discrete Breeden-Litzenberger MFIV on `eurex_option_surface_2022_2026.parquet` and separate index vs constituent Q-to-P variance ratio closure | `27.89%-30.40%` | `narrow look` at flat index MFIV (20.02% vs 20.53%) or `method shortcut` symmetric index-VRP deflation ignoring crash-correlation asymmetry | independent: Eurex 3m/6m/12m option chains and realized daily stock/index bars | Step 3 result (`F3_disp27`, 12.5 pts) |
| C4 | Forward FY2027 95% one-sided active-return lower-bound half-width (`331.7 bps/yr`) | uncertainty | Empirical active-tracking-error-to-dispersion elasticity and 5-year 95% one-sided confidence definition in `ic_mandate_review_fy2027.docx` | `309.6-338.9` bps/yr | `unfinished chain`: stops at trailing 2022-2026 daily/monthly active volatility (175.4 bps) without propagating forward physical dispersion | C3 | Step 3 result (`F3_h95`, 12.5 pts) |
| C5 | Binding FY2027 commitment authorization (**Authorize CHF 140M**; reject CHF 235M, 285M, 340M, and Hold) | synthesis | Largest tier clearing +200 bps 95% LCB floor (`LCB_95 = C1 - C2 - C4`) | exact call (`CHF 140M`) | `dismissed own evidence`: retains headline/rigorous point returns (+471 bps at 235M) instead of binding interval-clearing call | C1, C2, C4 | Recommendation (15.0 pts; Combine LCBs ungraded) |

- **Carry-forward:** Each graded figure in C1 (Step 1), C2 (Step 2), and C3-C4 (Step 3) sits inside exactly one independent step and moves exclusively with its own step's stump (`corelib.py` pair test: 0 cross-step moves); C5's Combine LCB values are ungraded and only the final commitment call carries the 15-point Recommendation item.

## Hidden factor record

- **No hidden factor:** Every mechanism is a documented, real-world institutional quantitative-finance process running continuously across all 1,257 trading days, all 238 listed equities, and all four endowment sleeves (omnibus average-price fill booking and internal short-locate netting in `pb_master_fee_schedule.txt`, cross-stock market-maker hedging impact across correlated sectors, and option-implied correlation risk premiums on Eurex), with zero constructed defects or unit-specific plants.

## Effort test

| Result | Quick | Careful but hurried | Thorough |
|---|---|---|---|
| C1 | Missed | Missed | Right |
| C2 | Missed | Missed | Right |
| C3 | Missed | Partly | Right |
| C4 | Missed | Missed | Right |
| C5 | Missed | Missed | Right |

- **Measured by:** `effort.py` on `generator/effort.json` (computed at Stage 3 from the cut pack; paper rubric proof already verified by `dr_task1/generator/core.py`).
- **Largest single hint:** Rescues 1 of 5 results (at most one independent step worth 25 points; fixing any single stump alone on the reflex route lands at 35/100 on a wrong call).
- **Pair estimate:** 35 (target <= 45, client bar strictly under 50; reflex and rigorous standard routes score 10/100, and losing any two of three hard steps lands at 35/100).

## Data provenance

- **Source:** Generated by `dr_task1/generator/core.py` (and Stage 3 pack builder) as one unified, real-world-mirroring institutional Swiss/DACH trading, custody, stock-loan, and Eurex option operational universe calibrated to empirical SIX/Xetra mid-cap liquidity, DataLend special-borrow distributions, and Driessen-Maenhout-Vilkov option VRP ratios.
- **Behaves like the real thing:** Exact 1,257-day Swiss/DACH trading calendar across 60 months (18-23 days/month), heavy-tailed Student-t(df=7) factor returns across 8 sectors and 238 stocks with 14 organic IPOs, 11 acquisitions, and 18 stock splits, lognormal market-cap/ADV dispersion, exact double-entry share/fill/cash/omnibus-billing conservation, and Black-Scholes skewed smile option chains across 15 strikes and 3 maturities.
- **Genuine patterns:** (1) Heavy-tailed equity volatility clustering and correlated sector factor structure across 2022-2026; (2) Intra-month hard-to-borrow special-short turnover cycling down into liquid general-collateral shorts before month-end index rebalances; (3) Negative equity crash-put skew steepening index OTM wings relative to single-stock options alongside asymmetric correlation risk premiums; (4) Non-informational donor gift and quarterly grant-payout cash flows generating exogenous pro-rata Legacy-sleeve trading waves across randomized intraday windows.
- **Problems by process:** Split/consolidation share-basis breaks and ticker/ISIN re-keying at corporate-action dates (`corporate_actions_registry.xml`), T+2 settlement lag between execution blotters and custodian month-end snapshots, and strike-grid boundary quoting on Eurex option chains; all realistic institutional operational texture, never planted traps.
- **Breadth:** 14 operational files spanning 7 distinct domain-native formats (`.csv`, `.parquet`, `.tsv`, `.xml`, `.html`, `.txt`, `.json`), two large messy execution/order CSVs (~36,400 and ~24,860 rows), and three unlabelled endowment distractors.

## Template check

- **Chain signature:** `assembly-reconciliation -> causal-reasoning -> modeling -> uncertainty -> synthesis`
- **Question form:** `whether` ("Should the Limmat Foundation expand its Alpine Systematic Equity mandate to CHF 140 million, CHF 235 million, CHF 285 million, or CHF 340 million for FY2027, or hold at CHF 84 million?")
- **Nearest build:** Zero builds share this chain signature, zero committed builds share `act_if_interval_clears_line` + `single_figure_and_uncertainty_bound` + `point_says_act_interval_says_no`, and highest TF-IDF driver similarity across the entire card corpus is 0.07.

## Frontier check

- **Precedents:** S1 cites `L08` (method shortcut accepting reconciled headline summary) and `L28` (self-confirming tie-out to month-end snapshots); S2 cites `L10` (method shortcut diagonal model omitting cross-unit transmission) and `L30` (self-confirming in-sample/CV single-unit residual fit); S3 cites `L09` (method shortcut historical SE / flat index proxy) and `L37` (self-confirming stationary time-series diagnostic).
- **Shallow path checks:** The hurried/rigorous route passes (1) exact month-end custodian NAV reconciliation to CHF 0.00, (2) 5-fold cross-validation and white residuals on single-stock nonlinear Almgren-Chriss slippage, and (3) white-noise Ljung-Box/ARCH diagnostics on daily and monthly active returns plus flat Dec-2026 Eurex index IV; it is refuted by three independent cross-record operational checks (82.7% omnibus borrow-billing closure error, `0.469` unmodeled exogenous Legacy peer cross-impact, and `10.60%` historical 12-month dispersion calibration bias).
- **Assumption made false:** (S1) That custodian-reconciled omnibus NAV and month-end holdings reflect standalone execution and intra-month special-borrow economics, tested directly against `pb_omnibus_executions_2022_2026.csv` slice timestamps and `pb_omnibus_borrow_billing.tsv`; (S2) That single-stock participation captures total portfolio scaling cost, tested directly on solo executions co-occurring with exogenous Legacy cash-flow orders in `endowment_sleeve_cashflows.csv`; (S3) That index implied volatility or trailing active volatility governs a beta-neutral active-extension book's forward risk, tested directly on `eurex_option_surface_2022_2026.parquet` constituent vs index MFIV chains.
- **Forcing:** Golden 95% LCBs (`+270.4 / +139.0 / +58.9 / -37.0 bps`) sit cleanly across the `+200 bps` floor with `0/756` cross-product variant flips (`min CHF 140M = +255.5`, `max CHF 235M = +193.8`); each single stump moves its target tier by 3.9x-7.0x the honest family spread, and over-correction pushes CHF 140M below +200 bps (Hold at CHF 84M).
- **Noun swap:** Nearest live build on `act_if_interval_clears_line` (`task19`) shares 0 lessons, 0 mechanisms, 0 resolving moves, and 0.00 driver overlap; nearest live build on `single_figure_and_uncertainty_bound` (`ag_task14`) uses `forecast_figure_with_range` in grid reliability with 0 shared lessons, 0 shared moves, and different deliverable/format mix.
- **Run routes:** All four recorded frontier run routes are coded in `dr_task1/generator/core.py` and file wrong calls earning 10/100 each: `generous` (`-26.2 bps` at 140M -> Hold at CHF 84M), `calibrated` (`+536.8 bps` at 340M -> Authorize CHF 340M), `hedge` (`+565.3 bps` at 340M -> Authorize CHF 340M), and `cutoff` plus 3 additional filter combinations (`+536.9 bps` at 340M -> Authorize CHF 340M).
- **Validation handles:** No shipped file observes Alpine's standalone return, standalone borrow cost, mechanical cross-impact slope, or forward FY2027 dispersion; `pb_omnibus_borrow_billing.tsv` records only aggregate omnibus net external borrow (not standalone Alpine borrow), providing exact accounting closure without leaking the target.
- **Forward window:** FY2027 differs structurally from the 2022-2026 historical mean on all three dimensions: standalone scaling loses Legacy-sleeve fill and locate cross-subsidies (`-116.7 bps`), FY2027 liquidity-capped scaled baskets raise correlated sector co-trading breadth (`+66.8 to +374.1 bps` incremental drag), and Dec-2026 Eurex constituent options price a +68% surge in FY2027 physical cross-sectional dispersion (`29.79%` vs `16.4%` historical, lifting 95% half-width from `175.4` to `331.7 bps`).

## Stump factorial

- **Reflex route:** Clean corporate actions and dates, read audited daily custodian NAV active return (`785.5 bps/yr`), fit single-stock square-root slippage (`12.4 / 28.7 / 35.9 / 43.1 bps/yr`), and compute 5-year historical active SE (`175.4 bps/yr`), filing **Authorize CHF 340M** (`LCB = +565.3 bps`, score `10/100`).
- **Profile:** each

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 (Standalone omnibus fill-slice and daily short-boxing reconciliation) | stump | Use audited custodian NAV / month-end snapshots | L08, L28 | Authorize CHF 235M (`+255.7 bps` LCB) | Authorize CHF 340M (`35/100`) | No: arrival-px gap + month-end holdings misses call and 100% of R1 (`740.9 bps`) |
| S2 (Causal cross-stock impact via exogenous Legacy cash-flow peer orders) | stump | Single-stock nonlinear Almgren-Chriss | L10, L30 | Authorize CHF 340M (`+292.7 bps` LCB) | Authorize CHF 340M (`35/100`) | No: naive total-sector peer regression confounds upward by +85% and misses call and 100% of R2 |
| S3 (Forward FY2027 physical dispersion via asymmetric index vs constituent VRP MFIV) | stump | Trailing active SE / flat Dec-2026 index IV | L09, L37 | Authorize CHF 285M (`+215.1 bps` LCB) | Authorize CHF 340M (`35/100`) | No: symmetric index-VRP deflation gives `21.52%` / `235.5 bps` and misses call and 100% of R3 |

## Open members

| Member | Line (bps) | Golden (bps) | Reflex (bps) | Direct (bps) | Rigorous (bps) | Opened by |
|---|---|---|---|---|---|---|
| CHF_140M | 200.0 | +270.4 (Clear) | +597.2 (Clear) | +597.2 (Clear) | +553.5 (Clear) | forced (flipped below 200 on generous / sides.over) |
| CHF_235M | 200.0 | +139.0 (Fail) | +580.3 (Clear) | +580.3 (Clear) | +536.2 (Clear) | S1 |
| CHF_285M | 200.0 | +58.9 (Fail) | +572.8 (Clear) | +572.8 (Clear) | +528.5 (Clear) | S3 |
| CHF_340M | 200.0 | -37.0 (Fail) | +565.3 (Clear) | +565.3 (Clear) | +520.8 (Clear) | S2 |

- **Direct route:** Reading audited Custodian daily active return (`785.5 bps/yr`), historical average single-stock execution slippage scaling (`12.4 / 28.7 / 35.9 / 43.1 bps/yr`), and historical 5-year active tracking-error half-width (`175.4 bps/yr`) directly from the primary logs files Authorize CHF 340M (`LCB = +597.2 / +580.3 / +572.8 / +565.3 bps`), missing every open member (`CHF_235M`, `CHF_285M`, `CHF_340M`).

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Net active return authorization floor | +200.0 bps/yr | `ic_mandate_review_fy2027.docx` (Mandate Authorization Standard) |
| Candidate FY2027 commitment tiers | CHF 140M, 235M, 285M, 340M (vs CHF 84M Hold) | `ic_mandate_review_fy2027.docx` (Capital Allocation Ladder) |
| Confidence level and evaluation horizon | 95% one-sided normal LCB (`z = 1.6449`), `T = 5.0` years | `ic_mandate_review_fy2027.docx` (Risk-Adjusted Hurdle Convention) |
| Prime-broker internal crossing locate fee | 15.0 bps/yr, ACT/360 accrual | `pb_master_fee_schedule.txt` (Omnibus Netting & Stock-Loan Terms) |
| Swiss risk-free discount rate (Dec 2026) | 1.15% annualized continuous | `ic_mandate_review_fy2027.docx` & `eurex_option_surface_2022_2026.parquet` |
| FY2027 planned rebalance turnover & basket schedule | 5.20x annual one-way turnover across 1,200 blueprint baskets | `fy2027_target_rebalance_blueprint.xlsx` |
| Impact exponent `delta`, self/cross slopes, VRP multipliers `theta_idx`/`theta_stk`, dispersion elasticity `psi` | Measured from shipped archives (`delta ~ 0.56`, `lam_self ~ 0.58`, `lam_cross ~ 0.44`, `theta_idx ~ 1.72`, `theta_stk ~ 1.07`) | Estimated from `pb_omnibus_executions_2022_2026.csv`, `endowment_sleeve_cashflows.csv`, `eurex_option_surface_2022_2026.parquet`, and `market_daily_bars_2022_2026.parquet` (15-variant spread <= 21.5 bps on CHF 140M) |

- **Variant battery:** 15 variants of every modelled convention (plus all 756 cross-product combinations across 7 R1 variants, 9 R2 variants, and 12 R3 variants) were run in `dr_task1/generator/core.py` and file one answer (**Authorize CHF 140M**, `0/756` flips).

## Semantic fork table

| ID | Potential ambiguity | Defensible alternative | Ruled out by |
|---|---|---|---|
| SF1 | Gross vs net of management fee and financing in Step 1 | Deduct external management fees or keep omnibus internal crossing fee | `ic_mandate_review_fy2027.docx` pins internal sleeve return as gross of endowment overhead, net of standalone external execution and standalone external street stock-loan financing with zero cross-sleeve subsidy |
| SF2 | One-sided 95% (`z = 1.6449`) vs two-sided 95% (`z = 1.96`) LCB | Use `1.96` instead of `1.6449` | `ic_mandate_review_fy2027.docx` explicitly specifies the 95% one-sided lower confidence bound (`z_0.95 = 1.6449`) on the 5-year annualized active return estimate; checked convergent under `1.96` only for CHF 140M vs 235M boundary (pinned explicitly) |
| SF3 | Stock-loan accrual day-count ACT/360 vs ACT/365 | Divide annual SLB fee by 365 instead of 360 | `pb_master_fee_schedule.txt` specifies Swiss money-market ACT/360; ACT/365 variant included in variant battery (`+1.2 bps`, convergent on Authorize CHF 140M) |
| SF4 | Arithmetic vs geometric daily active-return annualization | Compound daily active returns geometrically | Included in 15-variant battery (`-2.8 bps`, convergent on Authorize CHF 140M) |
| SF5 | Chronological post-release fill tie-breaking (remaining-open pro-rata vs target-weighted FIFO vs equal post-release slice) | Allocate post-release omnibus slices by initial target weight or equal slice rate | All three conventions included in the 15-variant battery and 756-way cross-product (`0/756` flips) |
| SF6 | Fixed square-root exponent `delta = 0.55 / 0.60` vs profile-fitted `delta` in Step 2 | Fix impact exponent instead of fitting it | Fixed `0.55`, fixed `0.60`, sector FE, WLS, and Huber-trimmed specs all included in the 15-variant battery (`0/756` flips) |
| SF7 | Single-maturity (3m/6m/12m) vs pooled multi-maturity Q-to-P VRP calibration and trapezoidal vs Simpson MFIV integration | Calibrate VRP on 3m, 6m, or 12m alone, or use affine OLS / median / log-ratio VRP | All 12 defensible R3 specifications included in the 15-variant battery and 756-way cross-product (`0/756` flips) |
| SF8 | Fitting active-tracking-error-to-dispersion elasticity `psi` on custodian vs Step-1-reconciled standalone daily returns | Use standalone vs custodian monthly active vol in Step 3 | Tested explicitly (`var_standalone_vol_psi`): differs by `<0.2%` (`<0.5 bps`), zero cross-step bleed and convergent |

## Closure table

| Axis | Dimension | Closure move |
|---|---|---|
| 1 | Target population | Alpine Systematic Equity (`ALPINE_SYS`) 130/30 mandate across all 238 listed Swiss/DACH mid-cap equities (active listed dates only) |
| 2 | Historical window | Exact 5-year live history: 1,257 trading days across 60 calendar months (Jan 2022 through Dec 2026) |
| 3 | Forward window | FY2027 (12 months forward from 31 December 2026 Eurex option surface and FY2027 rebalance blueprint) |
| 4 | Reporting currency | Swiss Francs (CHF), CHF-hedged benchmark basis stated in `ic_mandate_review_fy2027.docx` |
| 5 | Decision metric | 95% one-sided lower confidence bound on FY2027 annualized net active return (`bps/yr`) |
| 6 | Hurdle / threshold | Strictly greater than `+200.0 bps/yr` (`LCB_95(Q) >= 200.0`) |
| 7 | Candidate option set | Discrete ladder: Hold at CHF 84M, Authorize CHF 140M, CHF 235M, CHF 285M, or CHF 340M |
| 8 | Selection rule | Authorize the single largest candidate tier clearing `+200.0 bps/yr`; Hold at CHF 84M if none clears |
| 9 | Standalone accounting basis | Gross of foundation overhead, net of standalone post-release execution fills and standalone street stock-loan rates (zero cross-sleeve subsidy) |
| 10 | Borrow accrual basis | ACT/360 daily accrual per `pb_master_fee_schedule.txt`; internal omnibus crossing fee 15.0 bps/yr |
| 11 | Corporate actions | Split/consolidation ratios and IPO/delisting effective dates from `corporate_actions_registry.xml` applied chronologically |
| 12 | Settlement lag | T+2 trade-to-settlement alignment closing daily positions identically to 60 month-end snapshots in `custodian_holdings_monthend.parquet` |
| 13 | Step 1 vs Step 2 boundary | Step 1 operates on co-traded same-ticker omnibus blocks + daily short-boxing; Step 2 estimates incremental drag strictly above CHF 84M pilot on solo-ticker orders |
| 14 | Turnover & scale schedule | 5.20x annual one-way turnover and tier-specific sector basket breadth pinned in `fy2027_target_rebalance_blueprint.xlsx` |
| 15 | Exogenous flow definition | Non-informational donor gift and quarterly grant-payout redemptions in `endowment_sleeve_cashflows.csv` executed by Legacy sleeves |
| 16 | Intraday overlap rule | Same-window overlapping Legacy peer orders vs post-completion afternoon non-overlapping orders defined by execution timestamps |
| 17 | Option risk-free rate | Continuous CHF rate 1.15% filed in `ic_mandate_review_fy2027.docx` and option surface metadata |
| 18 | MFIV integration convention | Discrete Breeden-Litzenberger trapezoidal OTM integration; Simpson and wing-trimmed variants proven convergent |
| 19 | Dispersion identity | Cap-weighted cross-sectional return dispersion `Disp = sqrt(V_stk - V_idx)` matching `market_daily_bars_2022_2026.parquet` |
| 20 | Confidence bound horizon | `H_95 = 1.6449 * sigma_active_2027 / sqrt(5.0)` pinned in `ic_mandate_review_fy2027.docx` |
| 21 | Non-deciding distractors | Three endowment administrative/bond/scholarship files clearly outside the equity prime-brokerage mandate scope |
| 22 | Deliverable reconciliation | Every figure in `alpine_capacity_analysis.xlsx` and `fy2027_mandate_sizing_deck.pptx` reproduces identically from `target/` |

## Literal reader

Reading `prompt.txt` alongside `ic_mandate_review_fy2027.docx` and `pb_master_fee_schedule.txt` literally: the Investment Committee asks which FY2027 commitment tier (`CHF 140M, 235M, 285M, 340M`, or `Hold at CHF 84M`) maximizes authorized capital while keeping the 95% one-sided lower confidence bound on standalone FY2027 annualized net active return above `+200 bps/yr`. Every business WHAT is stated explicitly, zero methods or adjustments are hinted, and the literal reading uniquely yields **Authorize CHF 140M** (`+270.4 bps` LCB) backed by the exact seven single-step schedules in the workbook and opening call in the deck.

## Prompt contract

- `prompt.txt` is 548 characters, one plain-ASCII paragraph, question first (`whether`), no persona/title, no attached file names, no method words or hints, no solver warnings, no count disclosures, no rounding instructions, and asks for a workbook (`xlsx`) and an accompanying slide deck (`pptx`) opening on the commitment call. Gated by `voice-check.py dr_task1` with 31/31 PASS (0 FAIL, 0 WARN).

## Tried and rejected

- **Time-weighted vs money-weighted return (TWR vs MWR) in Step 1:** Rejected during stump screening because computing exact daily TWR from custodian cash flows is a standard textbook reflex that every frontier solver performs automatically.
- **Swiss 35% withholding-tax reclaim lag in Step 1:** Rejected because once noticed it reduces to a one-step statutory rate multiplication, failing the one-fact test.
- **Single-stock 2SLS with an obvious wrong-signed OLS slippage slope in Step 2:** Rejected because frontier solvers run 2SLS unprompted whenever single-variable OLS carries a counter-intuitive sign (`R146`, `R221`, `R255`); replaced with Benzaquen-Bouchaud cross-impact where single-stock nonlinear Almgren-Chriss fits the exact right positive sign and passes 5-fold CV while omitting correlated peer flow.
- **Bid-ask bounce / Roll lag-1 cancellation masking multi-week variance persistence in Step 3:** Rejected because computing monthly or quarterly active return standard deviation immediately exposes variance-ratio growth within minutes; replaced with flat Dec-2026 index implied volatility masking a constituent dispersion surge that requires asymmetric Driessen-Maenhout-Vilkov index-versus-constituent VRP deconvolution.
