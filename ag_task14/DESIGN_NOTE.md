# ag_task14: Reseau Sambre-Meuse S.A. FY2028/29 Regional Distribution Loss Balance and 50 MVA Substation Reinforcement Package Sizing

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| BAY_YIELD_G2028 | 32.1675/42.89 | 35.97 | 1.25 | 47.45 | 105.4 | 47.45 | S2 |
| TECH_LOSS_E2028 | 202.46/225.587 | 215.8 | 1.5 | 175.8 | 175.8 | 171.2 | S1 |
| WINTER_CASCADE_K2028 | 1.4593/1.626 | 1.555 | 0.0293 | 1.31 | 1.334 | 1.31 | S3 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_BETA_PV | step1 | 1.725 | 1.713 to 1.773 | moves | - | - | lost |
| F1_E_TECH | step1 | 215.8 | 215.3 to 217.7 | flips | - | - | lost |
| F2_G_PKG | step2 | 35.97 | 34.36 to 36.52 | - | flips | - | lost |
| F2_PER_MVA | step2 | 0.7195 | 0.6872 to 0.7304 | - | moves | - | lost |
| F3_KAPPA | step3 | 1.555 | 1.519 to 1.563 | - | - | flips | lost |
| F3_RATE_2028 | step3 | 0.2525 | 0.2359 to 0.2558 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (4 packages) | 100 |
| step1 lost alone | wrong (2 packages) | 60 |
| step2 lost alone | wrong (3 packages) | 60 |
| step3 lost alone | wrong (2 packages) | 60 |
| step1 and step2 lost | wrong (2 packages) | 35 |
| step1 and step3 lost | wrong (1 package) | 35 |
| step2 and step3 lost | wrong (2 packages) | 35 |
| S1 fixed alone | wrong (1 package) | 35 |
| S2 fixed alone | wrong (1 package) | 35 |
| S3 fixed alone | wrong (2 packages) | 35 |
| reflex route (every stump lost) | wrong (1 package) | 10 |
| rigorous standard route | wrong (1 package) | 10 |
| cutoff run route | wrong (1 package) | 10 |
| generous run route | wrong (22 packages) | 10 |
| hedge run route | wrong (1 package) | 10 |

CORE PASS level 5  ag_task14 v13

Unobserved part: Sizing the integer number of standardized 50 MVA primary substation reinforcement packages (`N_pkg = ceil(max(0, E_tech_2028 * kappa_winter - L_cap) / G_pkg) = 4` packages, continuous `X* = 3.577` against `L_cap = 207.0 GWh = 4.50%` of `4,600 GWh`) turns on three physical structural quantities no single raw archive directly observes: (1) true structural AC load-voltage elasticity `beta_PV` separated from simultaneous Ohm's-law feeder voltage droop `beta_VP` without excluded instruments or variance shifters; (2) the unweighted regional fleet-average Average Structural Function (ASF) annual distribution loss-reduction yield `G_pkg` per 50 MVA package net of correlated random-coefficient civil-works scaling; and (3) FY2028/29 winter equilibrium feeder thermal-overload cascade rate `R_2028` across 3-regular 8-feeder 20 kV tie-switch zones separating local electrical tie-switch coupling `J` from shared regional cold-front shocks `u_t`.
Instruments: (1) `scada_feeder_voltage_load_2027.csv` (43,800 conformed hourly feeder records) observes reduced-form `(ln P, ln V, x)`, whose direct OLS (`beta_PV = 0.545`, `E_tech = 175.76 GWh`, `R^2 = 0.9929`) and cubic spline (`171.17 GWh`) mix load response with voltage droop; (2) `bay_reinforcement_work_orders_2022_2027.csv` (10,000 conformed work orders) observes realized capacity `D`, procurement shifters `(Z1, Z2)`, feeder length `W`, and loss reduction `Y`, whose direct OLS (`105.43 GWh/pkg`) and overidentified 2SLS (`47.45 GWh/pkg`, `F = 749`, Hansen `J = 5.40`, `p = 0.249`) overstate fleet-average yield via `exp(eta)` weighting; (3) `winter_feeder_overload_events_2022_2027.csv` (72,000 conformed feeder-winter-day records) plus `sambre_meuse_grid_topology.sqlite` (12 isolated 3-regular 8-feeder zones) observes daily binary overloads, whose marginal logit (`kappa = 1.3344`) and shared-day-shock GLMM (`1.3096`) omit tie-switch cascade feedback while naive Besag pseudo-likelihood (`2.1297`) omits shared cold-front shock `u_t`.
Referee: Joint non-target structural falsification check combining Step 1 standardized fourth-order cross-cumulant `|k22|` (`0.00` truth), Step 2 Imbens-Newey residual interaction slope on `D * eta_hat` (`0.00` truth), and Step 3 adjacent-vs-non-adjacent same-zone pair co-overload mismatch (`x100`): golden total error is `0.0203` against direct `2.35`, rigorous `3.12`, cutoff `2.24`, and one-fact `1.39` (`68x` to `154x` cleaner without observing any target quantity).
Strongest standard route: Step 1 cubic-spline / OLS with full weather and feeder controls (`171.17` to `175.76 GWh`, `R^2 = 0.9929`, Lewbel `r = 0.0000`, refuted by fourth-order cross-cumulants and Laplace LRT `2*dLL = 9,221.5`); Step 2 overidentified 2SLS / LIML / GMM on `(Z1, Z2, Z1^2, Z2^2, Z1*Z2)` (`47.45 GWh/pkg`, `F = 749`, Hansen `J p = 0.249`, `Z1-IV = 47.25`, `Z2-IV = 47.70`, refuted by Imbens-Newey `D * eta_hat` interaction `t = 107.6`); Step 3 shared-day-shock Gauss-Hermite GLMM (`kappa = 1.3096`, reproducing historical day-total variance, refuted by exact 256-state Ising-Gibbs LRT `2*dLL = 1,083.3` and adjacent-vs-non-adjacent pair excess).
Said out loud: (S1) "Hourly feeder load and bus voltage satisfy simultaneous resistive load elasticity and Ohm's-law voltage droop under independent non-Gaussian shocks" still leaves 4 dependent steps (ETL conformation, control partial-out, non-Gaussian cumulant/ICA/MLE joint estimation pinned by physical signs `beta_PV > 0, beta_VP < 0`, and Ohm's-law copper-loss voltage transport `V^{2(beta_PV - 1)}`); (S2) "Historical bay loss reductions follow a random-coefficient outcome with a multiplicative capacity first stage" still leaves 4 dependent steps (ETL revision conformation, scale-invariant log/conditional-CDF control-function extraction, interacted outcome estimation, and marginal integration over `V` to obtain fleet-average ASF `G_pkg`); (S3) "Winter overloads propagate through 3-regular 8-feeder tie-switch couplings alongside shared regional cold-front shocks" still leaves 4 dependent steps (ETL + SQLite topology assembly, exact 256-state partition-function + Gauss-Hermite joint MLE for `(a, b, J, sigma_u)`, forward FY2028/29 equilibrium Gibbs expectation under `Delta_x`, and emergency-backfeed loss scaling).
Worth: S1 worth `40.04 GWh` (`26.6x` honest family spread `1.50 GWh`, band `[215.3, 217.7]` stretched to Rule 15 `>= 3%`); S2 worth `11.48 GWh/pkg` (`9.2x` spread `1.25 GWh/pkg`, band `[34.36, 36.52]` stretched to `>= 3%`); S3 worth `0.246` (`8.4x` spread `0.0293`, band `[1.519, 1.563]` stretched to `>= 3%`).
Regimes: Second stump on disjoint systems and records; all three physical mechanisms operate uniformly across every Hainaut-Namur feeder, work order, and tie-switch zone rather than sitting in any deciding subset.
Sharp: (S1) Missing structural identification parameter: `beta_VP` simultaneous voltage droop; Default: `beta_VP = 0` (OLS/spline); Refuted by: 4th-order cross-cumulant `|k22|` and Laplace LRT `9,221.5`; Golden vs shortcut: `215.80` vs `175.76 GWh`; One-fact shortcut: orthogonal Deming regression (`336.88 GWh`, 0% of Step 1). (S2) Missing structural parameter: non-separable `D * eta` slope heterogeneity in ASF; Default: additive constant-slope 2SLS; Refuted by: `D * eta_hat` interaction `t = 107.6`; Golden vs shortcut: `35.97` vs `47.45 GWh/pkg`; One-fact shortcut: naive additive control function `D - D_hat_OLS` (`41.64 GWh/pkg`, 0% of Step 2). (S3) Missing structural parameters: joint `(J, sigma_u)` Ising-Gibbs equilibrium cascade; Default: `J = 0` shared-shock GLMM or `sigma_u = 0` Besag PL; Refuted by: `2*dLL = 1,083.3` vs GLMM and cross-zone day correlation `0.380` vs Besag PL; Golden vs shortcut: `1.5555` vs `1.3096` (GLMM) and `2.1297` (Besag PL); One-fact shortcut: static-neighbor plug-in (`1.2826`, 0% of Step 3).
Earns: Each hard step lost alone earns `60`; any two hard steps lost + call earns `35` (`<= 45` bar, `< 40` house target); reflex, rigorous, cutoff, generous, and hedge routes all earn `10`; fixing any one stump alone on the reflex route earns `35` (`<= 33.3%` added above IF).

## Build brief

World: Reseau Sambre-Meuse S.A. (Wallonia, Belgium: Hainaut and Namur regional MV/LV electricity distribution operator, EUR, `Europe/Brussels`, as-of `2028-04-18`, planning window FY2028/29 `2028-07-01` to `2029-06-30`). Fixed physical benchmarks in `standard_rsm_eb_2028.pdf` and `rsm_fy2028_capital_plan.xlsx`: `E_base_copper = 189.20 GWh` at reference winter bus voltage `V0 = 19.60 kV`, FY2028/29 EN 50160 voltage ratio `V_2028 / V0 = 1.095` (`21.462 kV`), standardized package size `50.0 MVA`, regional delivery forecast `4,600.0 GWh`, statutory loss ceiling `4.50%` (`L_cap = 207.0 GWh`), emergency tie-switch ring-backfeed resistance increment `2.20`, and FY2028/29 winter load-stress shift `DX_2028 = +1.08`.
Frozen: Exact `core.py` seed `141328` DGP laws, exact 3-regular 8-feeder Wagner-ring zone graph across 12 zones (96 feeders), all three structural estimators and honest variant families (`13+` per step), exact non-additive sizing formula `N_pkg = ceil(max(0, E_tech * kappa - 207.0) / G_pkg) = 4`, and all `core.py` shortcut separations.
Files: (1) `standard_rsm_eb_2028.pdf` (2-page Word/LibreOffice governing standard pinning WHAT definitions, scope, FY2028/29 equation, and exclusion of external generation/LNG/refinery feeds, zero method hints); (2) `sambre_meuse_energy_balance_etl.py` (~1,650-line pure-stdlib production ETL v2.1.0 with an active 1-line revision-cutover and DST latch, zero estimation hints); (3) `rsm_fy2028_capital_plan.xlsx` (multi-sheet FY2028/29 planning parameters, reference voltage, package specs, loss ceiling); (4) `sambre_meuse_grid_topology.sqlite` (96 feeders, 12 3-regular 8-feeder tie-switch zones, substation assets, conductor specs, and 144 tie-switch edges); (5) `scada_feeder_voltage_load_2027.csv` (~45,100 raw rows -> 43,800 conformed hourly SCADA rows with mixed kW/MW units, CET/CEST DST boundaries, RTU heartbeat frames); (6) `bay_reinforcement_work_orders_2022_2027.csv` (~10,600 raw semicolon/comma-decimal European rows -> 10,000 active highest-revision work orders with `(Z1, Z2, W, D, Y)`); (7) `winter_feeder_overload_events_2022_2027.csv` (72,000 conformed feeder-winter-day overload records across 750 winter days x 96 feeders, plus ~1,800 RTU offline-sentinel heartbeat rows filtered by ETL); (8) `substation_weather_calendar_2022_2027.json` (winter peak calendar and regional HDD metadata); (9-11) three unlabelled Belgian energy distractors (`meuse_hydro_lock_generation_2027.csv`, `zeebrugge_lng_sendout_2027.xlsx`, `antwerp_refinery_chp_2027.tsv`).
Never filed: Never mention Darmois-Skitovich, ICA, fourth-order cumulants, Laplace/Student-t shock assumptions, Imbens-Newey, control functions, random-coefficient `D * eta`, Ising, Gibbs, Markov Random Fields, partition functions, Gauss-Hermite quadrature, or any method/estimator name in `prompt.txt`, `standard_rsm_eb_2028.pdf`, or `sambre_meuse_energy_balance_etl.py`. Never include giveaway single-use columns or validation handles.
Goldens: `golden.zip` holds exactly the three deliverables requested in `prompt.txt`: (1) `sambre_meuse_energy_balance_etl.py` (upgraded CLI executing end-to-end conformation + all three structural estimators + CSV/XLSX output); (2) `sambre_meuse_fy2028_bay_sizing_summary.csv` (machine-readable capital-budget intake summary table); (3) `sambre_meuse_fy2028_loss_balance_workbook.xlsx` (multi-sheet engineering workbook opening on the executive call `4 packages` with formula-linked physical estimation schedules, diagnostic checks, and conformed totals).
Free: Belgian Wallonia substation/feeder names (Hainaut/Namur municipalities), realistic SCADA/work-order notes, exact CSV mess formatting, and distractor physical profiles.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Estimate structural load-voltage elasticity and FY2028/29 voltage-adjusted copper loss | hard | S1 | `beta_PV = 1.7247` (`beta_VP = -0.482`), `E_tech_2028 = 215.80 GWh` | 25.0 |
| Independent step 2: Estimate fleet-average 50 MVA substation reinforcement package loss-reduction yield | hard | S2 | `G_pkg = 35.97 GWh/pkg` (`0.7195 GWh/MVA`) | 25.0 |
| Independent step 3: Estimate FY2028/29 winter tie-switch thermal-overload cascade rate and loss multiplier | hard | S3 | `R_2028 = 0.2525`, `kappa_winter = 1.5555` (`J = 1.181`, `sigma_u = 0.804`) | 25.0 |

Pair test: Every figure in Step 1 (`F1_E_TECH`, `F1_BETA_PV`) stays invariant when S2 or S3 is lost; every figure in Step 2 (`F2_G_PKG`, `F2_PER_MVA`) stays invariant when S1 or S3 is lost; every figure in Step 3 (`F3_KAPPA`, `F3_RATE_2028`) stays invariant when S1 or S2 is lost. Dropping S1 alone moves `N_pkg` from `4` to `2` (`60/100`); dropping S2 alone moves `N_pkg` to `3` (`60/100`); dropping S3 alone moves `N_pkg` to `2` (`60/100`). Dropping any pair `(S1+S2, S1+S3, S2+S3)` lands on `2, 1, 2` packages and scores `35/100`.
Combine: Non-additive physical bay-sizing ratio `X* = max(0, E_tech_2028 * kappa_winter - L_cap) / G_pkg = max(0, 215.80 * 1.5555 - 207.0) / 35.97 = 3.577 -> N_pkg = ceil(3.577) = 4` packages (only the integer recommendation `4 packages` is graded as Recommendation 15 pts; intermediate Combine products `E_tech * kappa` and `X*` are not graded across steps).
Points shape: Recommendation `15`, Step 1 `25`, Step 2 `25`, Step 3 `25` (total steps `75`, each in `20..30`), Instruction Following & ETL conformation `10`, largest single criterion `13.8` (`< 20`). One hard step lost `60`, any two hard steps lost + call `35`, reflex/rigorous/cutoff/generous/hedge routes `10`.

## Alternative paths

Valid routes: Step 1 admits Non-Gaussian Simultaneous Laplace QMLE (`215.80 GWh`, `beta_PV = 1.7247`), 4th-Order Cross-Cumulant GMM (`216.1–217.3 GWh`), FastICA log-cosh/exp/kurtosis (`215.7–216.5 GWh`), Student-t Simultaneous MLE (`215.8–216.1 GWh`), and Generalized-Gaussian MLE (`215.7–216.3 GWh`), all in `[215.72, 217.30]`. Step 2 admits Imbens-Newey log-first-stage Control Function (`35.97 GWh/pkg`), quadratic/cubic sieve CF, WLS CF, trimmed CF, LAD-log CF, Huber CF, and probit-transformed conditional-CDF CF, all in `[34.72, 36.16]`. Step 3 admits Exact 256-State Ising-Gibbs + GH MLE across 11/13/15/17/21/25 quadrature nodes, Student-t(8)/t(12) shared shocks, L2-regularized MLE, 3 Monte Carlo Gibbs evaluation seeds, and 90% block-jackknife fits, all in `[1.5262, 1.5555]`. Across all `2,730` Cartesian triples, `X*` spans `[3.381, 3.773]` -> unanimously `4` packages.
Wrong approaches: (1) Feeder voltage-load OLS (`175.76 GWh`, `R^2 = 0.9929`) or cubic spline (`171.17 GWh`) -> `N_pkg = 2` (or `1` combined), ruled out by physical Ohm's-law droop `beta_VP < 0`, 4th-order cross-cumulant violation `|k22| = 1.16`, and Laplace LRT `2*dLL = 9,221.5`; (2) Overidentified 2SLS / LIML / GMM on `(Z1, Z2)` (`47.45 GWh/pkg`, `F = 749`, Hansen `J p = 0.249`) or naive additive CF (`41.64 GWh/pkg`) -> `N_pkg = 3`, ruled out by Imbens-Newey `D * eta_hat` interaction `t = 107.6` and fleet-average ASF estimand in Standard RSM-EB-2028; (3) Marginal logit (`1.3344`) or Shared-Day-Shock GLMM (`1.3096`) -> `N_pkg = 2`, ruled out by exact Ising-Gibbs LRT `2*dLL = 1,083.3` and adjacent-vs-non-adjacent tie-switch pair excess; naive Besag pseudo-likelihood (`2.1297`, `N_pkg = 6`) ruled out by cross-zone day correlation `0.380`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Wallonian SCADA (`43,800` h), work orders (`10,000`), winter overload panel (`72,000`), and 96-feeder 12-zone SQLite topology with active revision/DST latch and verified control seal | assembly-reconciliation | `standard_rsm_eb_2028.pdf` Sec. 1 and `sambre_meuse_energy_balance_etl.py` | exact | method shortcut: skips revision supersession or breaks active DST latch | - | Instruction following |
| R2 | Structural AC load-voltage elasticity `beta_PV = 1.7247` (`beta_VP = -0.482`) and FY2028/29 voltage-adjusted base technical copper loss `E_tech_2028 = 215.80 GWh` | causal-reasoning | `scada_feeder_voltage_load_2027.csv`, `rsm_fy2028_capital_plan.xlsx`, `standard_rsm_eb_2028.pdf` Sec. 2.1 | `beta_PV: [1.673, 1.776]`, `E_tech: [209.3, 222.3]` (`>= 3%` floor) | self-confirming check: fits `R^2 = 0.9929` OLS/spline/Huber (`beta_PV = 0.545`, `E_tech = 175.76 GWh`) after confirming zero Lewbel heteroskedasticity and flat residuals | R1 | Step 1 result |
| R3 | Fleet-average annual distribution loss-reduction yield `G_pkg = 35.97 GWh/pkg` (`0.7195 GWh/MVA`) per standardized 50 MVA reinforcement package | modeling | `bay_reinforcement_work_orders_2022_2027.csv`, `standard_rsm_eb_2028.pdf` Sec. 2.2 | `G_pkg: [34.36, 37.05]`, `per_MVA: [0.687, 0.741]` (`>= 3%` floor) | method shortcut: runs OLS (`105.43`) or overidentified 2SLS/LIML/GMM (`47.45 GWh/pkg`, `F = 749`, Hansen `J p = 0.249`) or naive additive CF (`41.64`) ignoring non-separable multiplicative scaling | R1 | Step 2 result |
| R4 | FY2028/29 winter equilibrium thermal-overload cascade rate `R_2028 = 0.2525` and emergency-rerouting loss multiplier `kappa_winter = 1.5555` (`J = 1.181`, `sigma_u = 0.804`) | forecasting | `winter_feeder_overload_events_2022_2027.csv`, `sambre_meuse_grid_topology.sqlite`, `standard_rsm_eb_2028.pdf` Sec. 2.3 | `R_2028: [0.2359, 0.2601]`, `kappa: [1.509, 1.602]` (`>= 3%` floor) | stopped at the first story: fits marginal logit (`1.3344`) or shared-day-shock GLMM (`1.3096`) matching historical day-total variance, or static-neighbor plug-in (`1.2826`), or naive Besag PL (`2.1297`) omitting shared cold-front shock | R1 | Step 3 result |
| R5 | Authoritative FY2028/29 reinforcement call: energize `4` modular 50 MVA primary substation reinforcement packages (`X* = 3.577` against `4.50%` / `207.0 GWh` ceiling) | synthesis | `standard_rsm_eb_2028.pdf` Sec. 3 non-additive sizing formula | exact (`4 packages`) | unfinished chain: plugs biased step outputs into sizing ratio and recommends `1`, `2`, `3`, or `6+` packages | R2, R3, R4 | Recommendation |

Carry-forward: `F1_E_TECH` and `F1_BETA_PV` belong solely to Step 1 (moved only by S1); `F2_G_PKG` and `F2_PER_MVA` belong solely to Step 2 (moved only by S2); `F3_KAPPA` and `F3_RATE_2028` belong solely to Step 3 (moved only by S3); `N_pkg = 4` is graded solely as Recommendation (15 pts).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed Belgian DSO archives | Missed | Right | Right |
| R2 Voltage-adjusted technical copper loss `E_tech_2028` | Missed | Missed | Right |
| R3 Fleet-average 50 MVA bay loss-reduction yield `G_pkg` | Missed | Missed | Right |
| R4 Winter tie-switch overload cascade multiplier `kappa_winter` | Missed | Missed | Right |
| R5 FY2028/29 50 MVA package sizing call `N_pkg = 4` | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming the structural identification method of any single step rescues at most 1 of 5 results (`<= 25 pts`, still leaving `N_pkg` wrong at `35/100`).
Pair estimate: 10 (reflex/rigorous standard route) to 35 (if one hard step is cracked unprompted), well below the 45 paper ceiling and 50 platform bar.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Scope of external Belgian energy archives (Meuse hydro, Zeebrugge LNG, Antwerp CHP) | Include external generation/fuel streams vs exclude non-distribution assets | Exclude all three external archives; conform only Hainaut-Namur 20 kV distribution SCADA, reinforcement work orders, and tie-switch overload records | `standard_rsm_eb_2028.pdf` Sec. 1.1 |
| SF2 | Work-order revision duplicates and SCADA kW/MW unit tags & CET/CEST DST | Keep all raw revisions or treat kW as MW vs latest active revision and SI MW/kV UTC alignment | Active highest revision per work order; exact kW/1000 scaling and UTC epoch alignment via ETL latch | `standard_rsm_eb_2028.pdf` Sec. 1.2 and `sambre_meuse_energy_balance_etl.py` |
| SF3 | Physical voltage scaling of technical copper loss `E_tech_2028` | Linear `V^beta_PV` load scaling vs Ohm's-law `I^2 R` scaling `V^{2(beta_PV - 1)}` | Exact Ohm's-law copper loss scaling `E_base * (V_2028 / V_0)^{2(beta_PV - 1)}` | `standard_rsm_eb_2028.pdf` Sec. 2.1 |
| SF4 | Sign/permutation root of simultaneous `(P, V)` identification | Positive load elasticity `beta_PV > 0` with negative voltage droop `beta_VP < 0` vs swapped unphysical root `(-2.08, +0.58)` | Physical root `beta_PV > 0, beta_VP < 0` (resistive/motor load rises with voltage; higher load drops bus voltage across line impedance) | `standard_rsm_eb_2028.pdf` Sec. 2.1 and Ohm's law |
| SF5 | Non-Gaussian density family for Step 1 simultaneous estimation | Laplace QMLE vs Student-t MLE vs Generalized-Gaussian MLE vs 4th-order cross-cumulant GMM vs FastICA | All 13 variants span `[215.72, 217.30] GWh`, all filing `N_pkg = 4` | same call |
| SF6 | Target estimand for 50 MVA reinforcement bay yield `G_pkg` | Overrun-weighted 2SLS local slope (`47.45`) vs unweighted regional fleet-average Average Structural Function (`35.97`) | Unweighted regional fleet-average expected annual loss reduction for a standardized 50 MVA package (`ASF(50) - ASF(0)`) | `standard_rsm_eb_2028.pdf` Sec. 2.2 |
| SF7 | Control-function functional form for Step 2 | Linear/quadratic/cubic log-CF vs WLS vs LAD vs Huber vs probit-rank conditional-CDF CF | All 15 continuous Imbens-Newey variants span `[34.72, 36.16] GWh/pkg`, all filing `N_pkg = 4` | same call |
| SF8 | Tie-switch adjacency normalization in Step 3 | Sum of overloaded neighbors vs average of overloaded neighbors | Identical up to constant factor 3 because every feeder in all 12 zones has exact degree 3 (3-regular Wagner ring) | `sambre_meuse_grid_topology.sqlite` |
| SF9 | Shared regional winter shock density and quadrature resolution in Step 3 | Normal GH (11..25 nodes) vs Student-t(8)/t(12) vs Monte Carlo Gibbs seeds vs block jackknife | All 14 variants span `kappa in [1.5262, 1.5555]`, all filing `N_pkg = 4` | same call |
| SF10 | Integer rounding rule for discrete 50 MVA reinforcement packages | Round to nearest integer vs ceiling to guarantee compliance at or below 4.50% ceiling | Smallest integer `N_pkg >= 0` holding post-reinforcement loss at or below `207.0 GWh` (`ceil(X*) = 4`; note even nearest integer `round(3.577) = 4`) | `standard_rsm_eb_2028.pdf` Sec. 3 and same call |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Baseline copper technical loss `E_base_copper` at `V_0 = 19.60 kV` | `189.20 GWh` | `standard_rsm_eb_2028.pdf` Sec. 2.1 and `rsm_fy2028_capital_plan.xlsx` |
| FY2028/29 DER voltage ratio `V_2028 / V_0` (`21.462 / 19.60 kV`) | `1.095` | `standard_rsm_eb_2028.pdf` Sec. 2.1 and `rsm_fy2028_capital_plan.xlsx` |
| Standardized primary substation reinforcement package rating | `50.0 MVA` | `standard_rsm_eb_2028.pdf` Sec. 2.2 and `rsm_fy2028_capital_plan.xlsx` |
| Filed FY2028/29 regional energy delivery forecast and 4.50% ceiling | `4,600.0 GWh` / `207.0 GWh` | `standard_rsm_eb_2028.pdf` Sec. 3 and `rsm_fy2028_capital_plan.xlsx` |
| Emergency tie-switch ring-backfeed resistance increment | `2.20` | `standard_rsm_eb_2028.pdf` Sec. 2.3 and `rsm_fy2028_capital_plan.xlsx` |
| Filed FY2028/29 winter load-stress shift `DX_2028` | `+1.08` | `standard_rsm_eb_2028.pdf` Sec. 2.3 and `rsm_fy2028_capital_plan.xlsx` |
| Step 1 structural load-voltage elasticity `beta_PV` and `E_tech_2028` | `1.7247` / `215.80 GWh` | Measured spread `1.50 GWh` across 13 non-Gaussian ICA/MLE variants on `scada_feeder_voltage_load_2027.csv` |
| Step 2 fleet-average 50 MVA package yield `G_pkg` | `35.97 GWh/pkg` | Measured spread `1.25 GWh/pkg` across 15 Imbens-Newey CF variants on `bay_reinforcement_work_orders_2022_2027.csv` |
| Step 3 winter equilibrium overload rate `R_2028` and `kappa_winter` | `0.2525` / `1.5555` | Measured spread `0.0293` across 14 exact 256-state Ising-Gibbs + GH variants on `winter_feeder_overload_events_2022_2027.csv` and `sambre_meuse_grid_topology.sqlite` |

Variant battery: 42 variants (13 Step 1 + 15 Step 2 + 14 Step 3, across 2,730 combined triples spanning `X* in [3.381, 3.773]`), all filing one answer (`N_pkg = 4` packages).

## Tried and rejected

- v2 (Aotearoa Distributed Flex): Dawid-Skene EM + ADMS switching hold + log-log drift solved cleanly by platform Response 1 (100/100; logged as R202-R204) -> retired and re-rooted.
- v3/v4 (Torrens Valley ULR): Hawkes + Lomb-Scargle + Rainflow / Vanmarcke OU + Burer-Monteiro solved cleanly by platform Response 1 (100/100; logged as R211-R213) -> retired and re-rooted.
- v5/v6 (Nordfjord Pumped Storage): 2SLS + GPV auction + Rust DDC solved cleanly by platform Response 1 (100/100) -> retired and re-rooted.
- v7-v10 (IberRed Meseta Norte): continuous-time OU + UC-UR Kalman MLE + SVJ/SV-HMM + Maddala-Nelson failed holistic robustness or cracked via JAX Kalman/SV when PDF carried model-selection gates -> retired and re-rooted.
- v11 (Mittelland Netzwerke AG): 3-way CP/PARAFAC + Kleven-Waseem 500 kW notch + non-homogeneous `M_t/G/inf` outage tail did not stump platform Response 1 -> wiped completely and freshly re-rooted to v12 (Warta-Baltyk Sieci S.A., Poland, PLN).
- v12 (Warta-Baltyk Sieci S.A., Poland): platform Response 1 (43m, 216 resources, `ag_task14/runs/v12_run1.md`) cracked Gate A via interior-pair Pontryagin KKT OLS (`R259`: `180.16` vs `180.80`) and Gate B via 4,000-draw MC Borusyak-Hull 2SLS (`R260`: `160.65` vs `153.95`); Gate C Hortacsu-Puller stumped the estimator via flat high-wind base-shift OLS (`L173`: `352.93` vs `333.52`, `+19.4 PLN/MWh` outside band) yet landed inside the overly wide `+-40` Tier-2 cushion `[295, 375)` for `DIAL_220MW` -> retired completely and freshly re-rooted to v13 (Reseau Sambre-Meuse S.A., Wallonia Belgium, EUR).
- v13 abandoned candidate (reactive-power `Q^2` vs active-power `P^2` copper-loss separation): killed on paper because adding `sum(P^2)` alongside `sum(I^2)` in one line of OLS separates the two slopes immediately -> replaced with Darmois-Skitovich non-Gaussian simultaneous `(P, V)` identification where OLS, splines, XGBoost, and Lewbel IV all converge cleanly to `+0.545` (`R^2 = 0.9929`).
- v13 abandoned candidate (coarse 10-bin/20-bin stratified Imbens-Newey control-function variants): dropped because within-decile residual `eta` correlation biased coarse bins up to `40.61` -> replaced with continuous trimmed/cubic/probit/WLS/Huber/LAD Imbens-Newey control-function variants spanning `[34.72, 36.16]`.

## Draw

Analysis type: etl (Data Extraction & Conformation)
Answer shape: forecast-bands-drivers
Weight: attribution
Data-native sentence: Sizing Reseau Sambre-Meuse's FY2028/29 50 MVA primary substation reinforcement packages across Hainaut and Namur turns on conforming raw Wallonian SCADA, reinforcement work-order, and winter tie-switch overload archives and recovering simultaneous AC load-voltage elasticity, fleet-average bay loss-reduction yield, and 3-regular 8-feeder Ising-Gibbs thermal-overload cascade amplification.
People: Hanna Callens, Jozef Janssens, Paul Hendrickx, Carmen Staelens, Rosa Denys, Sandra Vermeulen, Thibaut Broeckx, Patricia Verheyden

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> modeling -> forecasting -> synthesis (unique against corpus)
Question form: how-many (count 0 in last 12 builds; never used in ag_task14 lineage; deliverable set csv+py+xlsx)
Nearest build: task22 v18 lineage at 0.09 driver similarity (zero shared lessons, moves, geography, or combination structure)

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Darmois-Skitovich non-Gaussian simultaneous `(P, V)` identification (S1) | High-`R^2` (`0.9929`) OLS/spline/Huber with dead Lewbel IV (`r = 0.000`) measures structural `beta_PV` (`L28`, `L08`) | Standardized 4th-order cross-cumulant `|k22|` (`1.16` vs `0.01`) and Laplace simultaneous LRT (`2*dLL = 9,221.5`) | None (0/5 failed) | Kept |
| Imbens-Newey non-separable triangular control-function ASF (S2) | Overidentified 2SLS/LIML/GMM (`F = 749`, Hansen `J p = 0.249`) or additive CF measures fleet-average bay yield (`L01`, `L08`) | Scale-invariant `D * eta_hat` interaction test (`t = 107.6`) refuting constant-slope 2SLS | None (0/5 failed) | Kept |
| Exact 256-state Ising-Gibbs MRF + shared-shock GH cascade (S3) | Shared-day-shock GLMM matching historical day-total variance (`J = 0`) or naive Besag PL (`sigma_u = 0`) predicts FY2028/29 overloads (`L26`, `L08`) | Exact 256-state Ising-Gibbs LRT (`2*dLL = 1,083.3`), adjacent-vs-non-adjacent pair excess, and cross-zone correlation (`0.380`) | None (0/5 failed) | Kept |
