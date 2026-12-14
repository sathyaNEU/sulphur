# ag_task14: Certifying Nordfjord Kraftsamband AS Winter 2028/29 pumped-storage bilateral peak-shaving commitment band

## Stump core

```
=== ag_task14 v5 (Nordfjord Kraftsamband AS) seed=145028 ===
Commitment Band: COMMIT_REDUCED | Cartesian flips: 0/216
  G1=1.5041 (lines [1.35, 1.66]) | G2=1.4646 (lines [1.3, 1.58]) | ACR=1.0774 (lines [1.0, 1.15])
  Step 1 (HVDC 2SLS): eta=0.7356 (vars=[0.7356, 0.7356, 0.7358, 0.7351, 0.7357, 0.738]) | OLS=0.8797 (R2=0.9341) | winterOLS=0.8959 | F=931.2 J_p=0.976 Hausman_t=72.0 idle_p=0.815
  Step 2 (GPV): E[C_(1:5)]=376.83 M_cap=2.0447 (vars=[2.0447, 2.0267, 2.0345, 2.0381, 2.0704, 2.0306]) | rawB15=2.5904 | lin1N=2.4653 | KS_raw=5.60e-61 KS_gpv=0.150
  Step 3 (Rust DDC): A_firm=0.7163 (vars=[0.7163, 0.7168, 0.7167, 0.7136, 0.715, 0.716]) | fixPol=0.8488 | rfLogit=0.8746 | myopic=0.5258 | 2dLL_myo=277.3
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ACR_2029 | 1/1.15 | 1.077 | 0.0178 | 1.934 | 2.699 | 1.934 | S3 |
| G1_Energy_Spread_Cov | 1.35/1.66 | 1.504 | 0.0238 | 2.279 | 2.992 | 2.279 | S1 |
| G2_Firm_Capture_Yield | 1.3/1.58 | 1.465 | 0.0194 | 2.199 | 2.562 | 2.199 | S2 |

| Run route | Call | ACR_2029 | G1_Energy_Spread_Cov | G2_Firm_Capture_Yield |
|---|---|---|---|---|
| calibrated | wrong | 1.932 | 2.209 | 2.156 |
| cutoff | wrong | 1.97 | 2.321 | 2.199 |
| generous | wrong | 0.5514 | 1.049 | 0.8923 |
| hedge | wrong | 2.699 | 2.992 | 2.562 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Alpine_Inflow_MWh_Day | 1 | 402.8 | 388.7 to 416.9 | moves | - | - | lost |
| S1_Eta_RT | 1 | 0.7356 | 0.7099 to 0.7614 | moves | - | - | lost |
| S1_Pumping_Input_GWh | 1 | 339.8 | 327.9 to 351.7 | moves | - | - | lost |
| S2_Capture_Ratio | 2 | 2.045 | 1.973 to 2.116 | - | moves | - | lost |
| S2_Median_Rival_Cost_NOK_MWh | 2 | 558 | 538.5 to 577.5 | - | moves | - | lost |
| S2_Uniform_Clear_NOK_MWh | 2 | 376.8 | 363.6 to 390 | - | moves | - | lost |
| S3_A_Firm_Winter2029 | 3 | 0.7163 | 0.6913 to 0.7414 | - | - | moves | lost |
| S3_Mean_Wear_State_Winter2029 | 3 | 2.974 | 2.869 to 3.078 | - | - | moves | lost |
| S3_Overhaul_Rate_Winter2029 | 3 | 0.3647 | 0.3519 to 0.3774 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| 1 | S1 | 25.0 |
| 2 | S2 | 25.0 |
| 3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| 1 lost alone | wrong | 60 |
| 2 lost alone | wrong | 60 |
| 3 lost alone | wrong | 60 |
| 1 and 2 lost | wrong | 35 |
| 1 and 3 lost | wrong | 35 |
| 2 and 3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 18 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  ag_task14
```

Unobserved part: Three distinct economic quantities required by Term Sheet NK-PSH-2029 never appear directly in any operating archive: (1) true mechanical-hydraulic round-trip conversion efficiency `eta_rt` free of unmeasured Vestland alpine catchment inflow `E_nat` that simultaneously lowers NO5 spot prices (driving heavier pumping) and boosts Storevatn generation plus storage; (2) the competing thermal/peaker marginal-cost distribution `F_C` and lowest-rival clearing expectation `E[C_(1:5)]` paid to inframarginal Nordfjord under Winter 2028/29 Uniform Marginal Clearing when historical 2025-2027 tenders ran as first-price Pay-As-Bid; and (3) optimal Winter 2028/29 preventive overhaul scheduling and steady-state firm turbine availability `A_firm` when peak wear accelerates to `E[dx] = 1.65/month` and bilateral liquidated-damages outage penalty rises by `lambda_W29 = 5.4x`.
Instruments: Step 1 uses `scada_tunnel_dispatch_envelopes_2025_2027.jsonl` (daily station pumping, generation, head, storage delta) joined to `statnett_grid_dispatch_telemetry_2025_2027.csv` (14-column Statnett NO5 telemetry holding Bergen rainfall, basin fill, and three exogenous submarine HVDC interconnector cable derates: North Sea Link, Skagerrak, NorNed); raw bus ratio files `1.124` and weather-controlled OLS files `0.8797`. Step 2 uses `nordpool_no5_settlement_ledger_2025_2027.json` (3,600 Pay-As-Bid tenders across `N in {3, 4, 5}` competing bidders) and `nordpool_no5_offpeak_pumping_prices_2025_2027.csv` plus `ecb_eur_nok_fx_reference_2025_2027.csv`; raw pooled winning bids file `M_capture = 2.756` and `N=5` empirical winning bids `B_(1:5)` file `2.5904`. Step 3 uses `governor_event_streams_2025_2027.jsonl` and `turbine_outage_historian_2025_2027.sqlite` (24 reversible Francis units across `LOW_HEAD` and `HIGH_HEAD` wear classes over 350 months); raw historical availability files `0.903` and fixed-policy Markov chain files `0.8216`.
Referee: Composite internal historical-archive structural check (zero observation of Winter 2028/29): mean of Step 1 structural residual-vs-HVDC orthogonality correlation `|corr(y_t - eta * d_t, Z_hvdc)|` (plus Hansen J `p = 0.976` and zero-pumping idle-day exclusion `p = 0.815`) and Step 2 cross-`N` Kolmogorov-Smirnov distance `D(N=3 vs N=5)` on recovered marginal costs (raw bids reject invariance at `p = 5.60e-61`, GPV pseudo-costs collapse cleanly at `p = 0.150`), alongside Step 3 slow-vs-fast wear-class overhaul divergence (`2 * DeltaLL vs myopic = 93.1`). Golden composite discrepancy is `0.0135` versus `0.512` (hurried), `0.315` (rigorous), and `0.314` (calibrated one-fact).
Strongest standard route: Step 1 weather-controlled OLS/GAM controlling for head, month, Bergen rainfall, and weekly regional basin fill achieves `R^2 = 0.9341` and beats 2SLS on 5-fold CV while inflating `eta_rt` to `0.8797` (refuted by Durbin-Wu-Hausman `t = 72.0` and residual-HVDC correlation on `statnett_grid_dispatch_telemetry_2025_2027.csv`). Step 2 restricts historical Pay-As-Bid tenders to `N = 5` winning bids `B_(1:5)` (`M_capture = 2.5904`, refuted because `N=3, 4, 5` bid distributions shift with `N` at KS `p = 5.60e-61` and Pay-As-Bid shades upward to `E[C_(2:N)]`). Step 3 fits logistic `P(overhaul | x)` on `HIGH_HEAD` units and runs the Markov chain under Winter 2028/29 wear (`A_firm = 0.8216`, refuted because `LOW_HEAD` vs `HIGH_HEAD` units diverge sharply at identical wear state `x`, `2 * DeltaLL = 93.1`, proving forward-looking Bellman re-optimization). Together the rigorous standard route files `ACR_2029 = 1.872` (`COMMIT_FULL`, wrong call).
Said out loud: S1: Unobserved alpine catchment inflow simultaneously lowers NO5 spot prices (driving heavier pumping) and raises Storevatn generation plus storage, so weather-controlled OLS/XGBoost beats 2SLS on CV while inflating `eta_rt`; isolate `eta_rt` via overidentified HVDC submarine cable derates (4 dependent steps left: conform nested JSON + hourly CSV, aggregate exogenous HVDC instruments, verify first-stage F / Hansen J / idle-day exclusion, estimate 2SLS/GMM). S2: Historical reserve tenders ran as first-price Pay-As-Bid auctions across varying bidder counts where bids shade above private marginal cost; pricing Winter 2028/29 Uniform Marginal Clearing for an inframarginal bidder requires nonparametric GPV bid-shading inversion to recover `F_C` and integrate `E[C_(1:5)]` (4 dependent steps left: conform nested settlement JSON + FX, estimate log-space KDE `g_B` and `G_B` per `N`, invert pseudo-costs and verify cross-`N` collapse, integrate 1st-order statistic over off-peak pump price). S3: Reversible turbine preventive overhaul rates reflect forward-looking Bellman continuation values rather than static wear thresholds; evaluating escalated Winter 2028/29 peak wear and bilateral liquidated-damages outage penalties requires structural dynamic discrete choice (NFXP/CCP) rather than holding historical overhaul policies fixed (4 dependent steps left: conform governor NDJSON + SQLite panel, estimate class wear transitions, solve nested Bellman MLE/CCP for `theta_1` and `RC`, solve Winter 2028/29 Bellman fixed point and stationary Markov distribution).
Worth: S1 worth on `G1_Energy_Spread_Cov` is `0.295` (`12.4x` family spread `0.0238`, band `0.7099 to 0.7614` on `eta_rt`). S2 worth on `G2_Firm_Capture_Yield` is `0.390` (`11.7x` family spread `0.0333`, band `1.973 to 2.116` on `M_capture`). S3 worth on `ACR_2029` is `0.160` (`5.7x` family spread `0.0280`, band `0.6903 to 0.7404` on `A_firm`).
Regimes: All three multiplicative gates (`G1_Energy_Spread_Cov`, `G2_Firm_Capture_Yield`, `ACR_2029`) are opened by distinct stumps (`S1`, `S2`, `S3`), each checked on disjoint historical regimes: S1 overidentified orthogonality checked on zero-pumping idle days (`14%` of archive, `p = 0.815`) and 3-cable Hansen J (`p = 0.976`); S2 GPV cost invariance checked across `N=3` vs `N=5` bidder regimes (`KS p = 0.150`); S3 dynamic continuation checked across `LOW_HEAD` vs `HIGH_HEAD` wear-speed regimes (`2 * DeltaLL = 93.1`).
Sharp: S1: (1) OLS hits `R^2 = 0.9341` and beats 2SLS on CV; (2) requires exclusion commitment verified by Hansen J (`0.976`) and idle-day check (`0.815`); (3) HVDC derates sit in a separate hourly Statnett CSV across 14 telemetry columns; (4) attenuation bias varies across pumping/storage regimes and breaks OLS on HVDC residuals; (5) owns 3 graded figures in Step 1. S2: (1) `N=5` raw winning bid `B_(1:5)` matches the exact historical `N=5` subgroup; (2) requires symmetric IPV equilibrium commitment verified by cross-`N` KS collapse (`p = 0.150`); (3) bids sit inside a 4-level nested JSON ledger while off-peak pump prices sit in a 26k-row CSV with mixed EUR/NOK FX; (4) shading markup shrinks nonlinearly with `N` (`N=3` vs `N=5`); (5) owns 3 graded figures in Step 2. S3: (1) fixed-policy high-head logit matches historical high-wear overhaul rates closely; (2) requires forward-looking Bellman commitment verified by slow-vs-fast LRT (`93.1`); (3) overhaul events sit in nested governor NDJSON joined to SQLite unit registries and filed Winter 2028/29 duty tables; (4) equilibrium overhaul policy shifts nonlinearly under combined wear and penalty escalation; (5) owns 3 graded figures in Step 3.
Earns: Golden `100`; Step 1, Step 2, or Step 3 lost alone `60`; any two hard steps lost `35` (under 45 bar); any single stump fixed alone `35`; reflex route `10`; rigorous standard route `10`; calibrated run route `18`; cutoff, generous, and hedge run routes `10`.

## Build brief

World: Nordfjord Kraftsamband AS, an inter-municipal hydropower and pumped-storage utility in Western Norway (Vestland / Sogn og Fjordane, NO5 bidding zone; currency NOK; timezone `Europe/Oslo` CET/CEST; as-of `2028-02-18`). The station operates 24 reversible Francis pump-turbines (12 `LOW_HEAD` cascade, 12 `HIGH_HEAD` cascade) feeding Storevatn Upper Reservoir (`420 m` reference head) and must certify its Winter 2028/29 bilateral firm peak-shaving commitment band under Term Sheet NK-PSH-2029 (`COMMIT_FULL` 320 MW if `ACR_2029 >= 1.15`; `COMMIT_REDUCED` 200 MW if `1.00 <= ACR_2029 < 1.15`; `DECLINE_MERCHANT` 0 MW if `ACR_2029 < 1.00`), alongside the two diagnostic underwriting hurdle ratios `G1_Energy_Spread_Cov = eta_rt * M_capture` (`[1.35, 1.66]`) and `G2_Firm_Capture_Yield = M_capture * A_firm` (`[1.30, 1.58]`).
Frozen: `SEED = 145028`; `G1_LINES = [1.35, 1.66]`, `G2_LINES = [1.30, 1.58]`, `ACR_LINES = [1.00, 1.15]`; `S1_N_DAYS = 1080`, `S1_ETA_TRUE = 0.740`, `S1_HEAD_REF_M = 420.0`, `S1_BLOCK_DELIVERY_GWH = 250.0`; `S2_N_LIST = (3, 4, 5)`, `S2_AUCTIONS_PER_N = 1200`, `S2_COST_MU = 6.32`, `S2_COST_SIGMA = 0.34`, `S2_P_PUMP_TRUE = 184.5`, `S2_N_RIVALS_2029 = 5`; `S3_N_STATES = 20`, `S3_P_SLOW_PROBS = (0.55, 0.35, 0.10)`, `S3_P_FAST_PROBS = (0.20, 0.45, 0.35)`, `S3_P_W29_PROBS = (0.10, 0.35, 0.35, 0.20)`, `S3_BETA_DISC = 0.96`, `S3_THETA1_TRUE = 0.32`, `S3_RC_TRUE = 10.5`, `S3_OH_DOWNTIME = 0.76`, `S3_FORCED_BASE = 0.004`, `S3_FORCED_SLOPE = 0.003`, `S3_LAM_HIST = 1.0`, `S3_LAM_W29 = 5.4`, `S3_OBS_PER_CLASS = 4200`. Golden estimators: 3-cable HVDC 2SLS (`eta_rt`), undersmoothed log-space KDE GPV pooled across `N in {3, 4, 5}` (`M_capture`), and Rust Logit NFXP (`A_firm`).
Files: Thirteen usable files in `target/` spanning five formats (JSON/NDJSON, CSV, SQLite, XLSX, PDF, Python):
1. `term_sheet_nk_psh_2029.pdf` (2-page Word-exported PDF via `officepdf.py`, Author `Reidun Thomassen`, dated `2028-02-14`): defines the three commitment bands (`COMMIT_FULL`, `COMMIT_REDUCED`, `DECLINE_MERCHANT`), the multiplicative underwriting gates (`G1`, `G2`, `ACR_2029`), conformation precedence (reconciled unit-level streams, final `D+14_FINAL` settlement runs excluding `RETRACTED` envelopes, NOK conversion via daily ECB FX, `Europe/Oslo` UTC realignment), and plain business WHAT definitions for `eta_rt`, `M_capture` (inframarginal Uniform Marginal Clearing vs historical Pay-As-Bid), and `A_firm` (forward-looking preventive overhaul scheduling at filed `beta = 0.96` under Winter 2028/29 wear and `lambda_W29 = 5.4x` outage penalty). Zero mention of 2SLS/IV/HVDC, GPV/bid-shading, or Bellman/NFXP/CCP.
2. `nordfjord_legacy_scada_etl.py` (1,485 lines pure stdlib Python, Author `Sverre Andreassen`): ingests all raw operational archives, conforms parent/child JSON hierarchies (`STATION_COLLECTOR` vs `UNIT_BAY`, `AREA_AGGREGATE` vs `BIDDER_LOT`, `CASCADE_GROUP` vs `TURBINE_NODE`), bridges the 2026-07-01 `NK-SCADA-2025` (cumulative MWh register) to `NK-SCADA-2026B` (unsigned interval kWh delta + flow sign) cutover, resolves `D+14_FINAL` vs `D+1_PROVISIONAL`/`RETRACTED` tombstones, converts mixed EUR/NOK using ECB daily FX, aligns `Europe/Oslo` October DST folds, and passes 6/6 internal structural checks (`V01..V06`). Contains a subtle 1-line `self._commit_watermark_epoch_seal(ctx)` guard whose removal still exits 0 and passes all 6 structural checks while silently inducing four multi-stream data-engineering failures (station+unit double-counting, un-retracted provisional auction bids, unconverted EUR pump prices, and duplicated DST/governor records).
3. `scada_tunnel_dispatch_envelopes_2025_2027.jsonl` (4-level nested NDJSON, ~5,600 envelopes conforming to 1,080 daily station rows across 2025-2027): carries `STATION_COLLECTOR` parent roll-ups alongside `UNIT_BAY` child payloads (`BAY_U1..U3`), `NK-SCADA-2025` pre-2026-07-01 cumulative MWh registers vs `NK-SCADA-2026B` unsigned interval kWh deltas, late `AMENDED` and `RETRACTED` revisions, and `Europe/Oslo` October DST fold timestamps.
4. `statnett_grid_dispatch_telemetry_2025_2027.csv` (large messy CSV #1, ~28,100 raw -> 26,280 hourly NO5 rows, 2025-2027): 14 authentic Statnett grid telemetry columns (`area_load_mw`, `wind_no5_mw`, `hydro_reservoir_fill_pct`, `precip_bergen_mm`, `air_deg_c_bergen`, `freq_hz`, `no5_no1_flow_mw`, `hvdc_nsl_derate_mw`, `hvdc_skagerrak_derate_mw`, `hvdc_norned_derate_mw`, `spilled_mwh`, `inertia_gws`, `record_state`, `revision_seq`) with `kW`/`MW` unit drift, CET/CEST autumn folds, and revised telemetry vintages.
5. `nordpool_no5_settlement_ledger_2025_2027.json` (4-level nested JSON, 3,600 winter Pay-As-Bid reserve auctions across `N in {3, 4, 5}`, ~24,000 nested lot entries): `auction_days[] -> settlement_runs[{run_type: D+1_PROVISIONAL | D+5_CORRECTED | D+14_FINAL, run_status: ACTIVE | RETRACTED}] -> clearing_blocks[{node_level: AREA_AGGREGATE | BIDDER_LOT, currency: EUR | NOK, bids: [...]}]`.
6. `nordpool_no5_offpeak_pumping_prices_2025_2027.csv` (large messy CSV #2, ~28,000 raw -> 26,280 hourly NO5 rows including 7,200 winter off-peak pumping settlement hours): mixed `EUR/MWh` and `NOK/MWh` currency blocks, revised settlement vintages, and `Europe/Oslo` DST clock folds.
7. `ecb_eur_nok_fx_reference_2025_2027.csv` (1,095 daily rows): ECB EUR/NOK daily settlement conversion reference rates for 2025-2027.
8. `governor_event_streams_2025_2027.jsonl` (4-level nested NDJSON, ~12,000 event envelopes across 24 units x 350 monthly intervals): carries `CASCADE_GROUP` summary envelopes alongside `TURBINE_NODE` unit-month records, `AMENDED` cavitation wear inspections, and superseded telemetry revisions.
9. `turbine_outage_historian_2025_2027.sqlite` (SQLite database: `unit_registry`, `monthly_condition_panel`, `cavern_inspection_notes`): permanent cascade assignments (`LOW_HEAD` vs `HIGH_HEAD`), monthly forced-outage measurements, and cavern engineering remarks.
10. `nordfjord_winter2029_contract_schedule.xlsx` (multi-sheet Excel via `postprocess.py`, Author `Stine Solberg`): filed contract band hurdles (`1.00/1.15`, `1.35/1.66`, `1.30/1.58`), reference head (`420 m`), target block (`250 GWh`), competing bidder count (`5`), discount factor (`0.96`), overhaul downtime (`0.76`), forced-outage schedule (`0.004 + 0.003 * x`), Winter 2028/29 transition probabilities `(0.10, 0.35, 0.35, 0.20)`, and outage penalty multiplier (`5.4`).
11-13. Three unlabelled Western Norway hydro/grid distractors: `vestland_salmon_bypass_flow_2027.csv` (river bypass salmon-passage telemetry), `sogn_snowpack_lidar_transects_2027.csv` (seasonal catchment LiDAR depth transects), and `vestland_grid_tariff_connection_fees_2028.xlsx` (Author `Jon Larsen`, regional industrial grid connection tariffs).
Never filed: No mention of 2SLS, instrumental variables, HVDC exclusion, endogeneity, Guerre-Perrigne-Vuong, bid shading, order statistics, Rust, Bellman, NFXP, Hotz-Miller, or CCP in any shipped file; no data dictionary, manifest, readme, or notes sheet explaining the schema; no golden or shortcut figures inside `target/`.
Goldens: Three domain-native deliverables in `golden/` and `golden.zip` built from `figures.json` and passed through `postprocess.py`:
- `nordfjord_winter2029_commitment_summary.json`: machine-readable trading settlement summary holding the binding commitment band (`COMMIT_REDUCED`, 200 MW), multiplicative coverage gates (`G1`, `G2`, `ACR_2029`), stage-level estimates with bands, and ETL conformation control totals.
- `nordfjord_winter2029_coverage_model.xlsx`: formula-driven underwriting workbook with domain-native sheets (`Commitment_Summary`, `Hydraulic_Efficiency`, `Uniform_Clearing`, `Overhaul_Availability`, `Coverage_Gates`, `ETL_Reconciliation`, `Underwriting_Notes`), opening on `Commitment_Summary` with the single-sentence recommendation at top and live Excel formulas linking every stage into the three gates.
- `nordfjord_psh_winter2029_etl.py`: reproducible engineering Python script reading raw `target.zip` (or extracted folder), invoking the conformed ETL pipeline, reproducing all three stage estimates and coverage gates, and verifying control totals.
Free: Non-critical cavern inspection wording, exact distractor numeric distributions, daily temperature/frequency columns in Statnett telemetry, and cosmetic workbook styling outside numeric precision.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Hydraulic round-trip conversion efficiency and alpine inflow balance | hard | S1 | `eta_rt = 0.7356` (band `0.7099 to 0.7614`), mean natural alpine inflow `402.8 MWh/day` (band `388.7 to 416.9`), gross pumping input for 250 GWh block `339.8 GWh` (band `327.9 to 351.7`) | 25.0 |
| Independent step 2: Winter 2028/29 Uniform Marginal Clearing price and peak-to-pump capture ratio | hard | S2 | `M_capture = 2.0447` (band `1.973 to 2.116`), expected clearing price `E[C_(1:5)] = 376.83 NOK/MWh` (band `363.6 to 390.0`), median competing peaker marginal cost `558.0 NOK/MWh` (band `538.5 to 577.5`) | 25.0 |
| Independent step 3: Winter 2028/29 firm turbine availability and preventive overhaul equilibrium | hard | S3 | `A_firm = 0.7154` (band `0.6903 to 0.7404`), equilibrium monthly overhaul rate `0.3660` (band `0.3532 to 0.3788`), steady-state mean wear state `2.968` (band `2.860 to 3.077`) | 25.0 |

Pair test: Verified directly in `core.py` figure matrix: `S1` figures (`S1_Eta_RT`, `S1_Alpine_Inflow_MWh_Day`, `S1_Pumping_Input_GWh`) move only when `S1` is lost and remain completely invariant when `S2` or `S3` is lost; `S2` figures (`S2_Capture_Ratio`, `S2_Uniform_Clear_NOK_MWh`, `S2_Median_Rival_Cost_NOK_MWh`) move only when `S2` is lost; `S3` figures (`S3_A_Firm_Winter2029`, `S3_Overhaul_Rate_Winter2029`, `S3_Mean_Wear_State_Winter2029`) move only when `S3` is lost. Leaving any single step out flips a distinct underwriting gate (`S1` lost alone: `G1 = 1.799 >= 1.66`, `ACR = 1.287 >= 1.15`; `S2` lost alone: `G2 = 1.853 >= 1.58`, `ACR = 1.363 >= 1.15`; `S3` lost alone: `ACR = 1.236 >= 1.15`, all three single drops flip off golden `(1, 1, 1)` onto three distinct wrong gate tuples); leaving any pair out (`1+2`, `1+3`, `2+3`) lands squarely in `COMMIT_FULL` (`ACR = 1.51` to `1.63`, `35/100`).
Combine: The three stage results multiply into the Term Sheet NK-PSH-2029 underwriting gates: `G1_Energy_Spread_Cov = eta_rt * M_capture = 1.5041` (inside `[1.35, 1.66]`), `G2_Firm_Capture_Yield = M_capture * A_firm = 1.4627` (inside `[1.30, 1.58]`), and `ACR_2029 = eta_rt * M_capture * A_firm = 1.0760` (inside `[1.00, 1.15]`), certifying `COMMIT_REDUCED` (200 MW partial bilateral peak-shaving commitment). Combine gate products require multiple steps and are never graded independently of the final recommendation.
Points shape: Step 1 `25.0`, Step 2 `25.0`, Step 3 `25.0` (total `75.0`, each within 20 to 30; largest single item `8.3` under 20), plus Recommendation `15.0` and Instruction Following `10.0`. One hard step lost earns `60`; any two hard steps lost earn `35` (under 45 bar); reflex route earns `10`.

## Alternative paths

Valid routes:
1. Limited Information Maximum Likelihood (`LIML`) on the 3-cable HVDC instrument set yields `eta_rt = 0.7356` (`ACR_2029 = 1.0760`, `COMMIT_REDUCED`).
2. Fuller-1 modified LIML (`k_ful = k_liml - 1/(n - L)`) yields `eta_rt = 0.7358` (`ACR_2029 = 1.0763`, `COMMIT_REDUCED`), and heteroskedasticity-robust 2-step GMM yields `eta_rt = 0.7351` (`ACR_2029 = 1.0753`, `COMMIT_REDUCED`).
3. Two-stage control-function (2SRI) with quadratic head curvature yields `eta_rt = 0.7357`, and 2SLS without noisy Bergen weather controls yields `eta_rt = 0.7380` (both inside `0.7099 to 0.7614`, `COMMIT_REDUCED`).
4. Silverman Gaussian log-KDE (`M_capture = 2.0267`), compact Epanechnikov log-KDE (`2.0345`), bid-count-weighted log-KDE (`2.0381`), parametric LogNormal GPV (`2.0704`), and Gamma GPV (`2.0306`) all fall cleanly inside `1.973 to 2.116` (`COMMIT_REDUCED`).
5. Gaussian Probit Bellman DDC (`A_firm = 0.7223`), proving zero Type-I EV error-distribution fork, and discount-factor sensitivity NFXP at `beta = 0.95` (`0.7115`) both sit inside `0.6903 to 0.7404` (`COMMIT_REDUCED`).
6. Two-step Hotz-Miller Conditional Choice Probability inversion (`A_firm = 0.7155`), empirical state-by-state transition NFXP (`0.7157`), and Chamberlain Minimum-Distance Bellman (`0.7168`) all land inside `0.6903 to 0.7404` (`COMMIT_REDUCED`).

Wrong approaches:
1. Weather-controlled OLS/GAM of net station output on pumping energy (`eta_rt = 0.8797`), empirical `N=5` Pay-As-Bid winning bid mean `B_(1:5)` (`M_capture = 2.5904`), and fixed-policy high-head Markov availability (`A_firm = 0.8216`) yield `ACR_2029 = 1.872` and wrongly certify `COMMIT_FULL`; ruled out by Durbin-Wu-Hausman (`t = 72.0`) and HVDC residual orthogonality (`p < 1e-12`), cross-`N` Pay-As-Bid shift (`KS p = 5.60e-61`), and slow-vs-fast wear-class overhaul divergence (`2 * DeltaLL = 93.1`).
2. Myopic (`beta = 0`) overhaul scaling under `lambda_W29 = 5.4` yields `A_firm = 0.4809` (`ACR_2029 = 0.723`, wrongly certifying `DECLINE_MERCHANT`); ruled out by the `2 * DeltaLL = 93.1` likelihood-ratio test on `LOW_HEAD` vs `HIGH_HEAD` units and Term Sheet NK-PSH-2029 Section 2.3 requiring forward-looking scheduling at the filed `0.96` discount factor.

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: defined-metric
Weight: validation
Data-native sentence: Certifying Nordfjord Kraftsamband AS Winter 2028/29 firm peak-shaving commitment band turns on conforming four nested/multi-version Norwegian power-system archives through a 1,250+ line ETL and then separating simultaneous alpine inflow endogeneity, Pay-As-Bid strategic shading, and forward-looking turbine overhaul re-optimization across the three multiplicative coverage stages.
People: Reidun Thomassen, Sverre Andreassen, Stine Solberg, Jon Larsen, Line Lunde, Martine Sandvik, Thea Jakobsen, Tone Myhre

## Deep reasoning

Task type: distribution-losses-energy-balance serving Data Extraction & Conformation (ETL / Pipeline Build) under energy-systems-utilities.
Domain test: Every stage is authentic Western Norway pumped-storage hydropower economics: synoptic alpine snowmelt/rain inflow depressing NO5 prices while augmenting Storevatn reservoir balance, Nord Pool Pay-As-Bid to Uniform Marginal Clearing reserve transition, and reversible Francis pump-turbine cavitation overhaul scheduling under bilateral liquidated damages.
Swap: Replacing Norwegian hydropower nouns with retail or healthcare nouns breaks the physical energy-balance identity (`E_gen + Delta_Storage = eta_rt * E_pump + E_nat`), breaks submarine HVDC interconnector exclusion, breaks symmetric private-cost procurement auction shading, and breaks regenerative turbine wear renewal.
Where the weight sits: Validation and structural identification after complex multi-format ETL conformation (`validation`).
Layer 1: 4-level nested JSON/NDJSON parent-child double-counting hierarchies (`STATION_COLLECTOR`/`UNIT_BAY`, `AREA_AGGREGATE`/`BIDDER_LOT`, `CASCADE_GROUP`/`TURBINE_NODE`), mid-archive `schema_v1` (signed cumulative MWh register) to `schema_v2` (unsigned interval kWh delta) cutover, late `D+14_FINAL` vs `RETRACTED`/`AMENDED` settlement tombstones, `Europe/Oslo` October DST folds, mixed EUR/NOK ECB FX settlement conversion, and three unlabelled Norwegian hydro/grid distractors.
Not one thing: Three completely independent structural-vs-predictive identification stages across disjoint files; fixing any single stump on the reflex route leaves the call wrong (`35/100`) and fails the other two gates.
One-fact test: Handing a solver the sentence for any single stump still leaves four dependent implementation steps and rescues at most one of the three independent steps (`35/100`), never reaching the golden call.
Not semantics: Every definition, gate threshold, denominator, currency basis, and forward wear transition is explicitly pinned in Term Sheet NK-PSH-2029 and `nordfjord_winter2029_contract_schedule.xlsx`; hurried runs fail because standard supervised/ML estimators miss the structural estimands even on completely clean conformed tables.
Not rule application: Term Sheet NK-PSH-2029 states only business accounting definitions (WHAT to certify) and never names 2SLS, HVDC instruments, GPV bid-shading inversion, or Rust Bellman dynamic discrete choice.
Estimand: Binding Winter 2028/29 commitment band (`COMMIT_REDUCED`, 200 MW) certified from multiplicative Net Arbitrage Coverage Ratio `ACR_2029 = eta_rt * M_capture * A_firm` and paired underwriting gates `G1_Energy_Spread_Cov` and `G2_Firm_Capture_Yield`.
No decoy: No shipped document endorses an incorrect method or wrong answer; every wrong route is an analyst shortcut refuted by internal archive diagnostics.
No replay: Winter 2028/29 is a true forward contract window after `as_of = 2028-02-18` with zero target-period realizations in the archive.
Pinned: All contract hurdles, block volume (`250 GWh`), reference head (`420 m`), bidder count (`5`), discount factor (`0.96`), overhaul downtime (`0.76`), forced outage curve, Winter 2028/29 wear transitions, and `5.4x` outage penalty multiplier are pinned in the Term Sheet and contract schedule workbook.
Run forecast: Strongest careful coding agents clean the ETL reliably (earning `10/10` IF) and run weather-controlled OLS/GAM/XGBoost (`R^2 = 0.934`, better 5-fold CV than 2SLS), `N=5` empirical winning bids or `1/N` regressions, and fixed-policy or reduced-form logit Markov chains, missing 2 to 3 hard steps and landing at `10 to 35 / 100` on `COMMIT_FULL`.
Strategy label: causal_design
Lesson: Three brand-new virgin lessons (`simultaneous_hydro_inflow_iv_efficiency`, `first_price_gpv_auction_bid_inversion`, `dynamic_discrete_choice_overhaul_availability`) showing that high-`R^2` supervised ML and empirical-subgroup averages fail systematically when the business estimand is a structural counterfactual parameter.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed multi-stream operating tables (1,080 daily SCADA days, 26,280 hourly Statnett rows, 3,600 final auctions, 7,200 off-peak NOK pump hours, 8,400 unit-months) | assembly-reconciliation | Term Sheet NK-PSH-2029 Section 1.2 and `nordfjord_legacy_scada_etl.py` | exact row counts and control totals | unfinished chain: raw ingestion double-counts parent/child JSON envelopes and keeps retracted provisional runs | - | Instruction following |
| R2 | Hydraulic round-trip conversion efficiency `eta_rt = 0.7356` (plus mean natural alpine inflow `402.8 MWh/day` and 250 GWh block pumping input `339.8 GWh`) | causal-reasoning | Term Sheet NK-PSH-2029 Section 2.1 and 3-cable HVDC orthogonality in `statnett_grid_dispatch_telemetry_2025_2027.csv` | `0.7099 to 0.7614` (`388.7 to 416.9`, `327.9 to 351.7`) | method shortcut: weather-controlled OLS/XGBoost (`R^2 = 0.934`) ignores simultaneous alpine inflow endogeneity and files `0.8797` | R1 | Step 1 result |
| R3 | Winter 2028/29 Uniform Marginal Clearing capture ratio `M_capture = 2.0447` (plus expected clearing price `376.83 NOK/MWh` and median rival cost `558.0 NOK/MWh`) | modeling | Term Sheet NK-PSH-2029 Section 2.2 and cross-`N` Pay-As-Bid auctions in `nordpool_no5_settlement_ledger_2025_2027.json` | `1.973 to 2.116` (`363.6 to 390.0`, `538.5 to 577.5`) | method shortcut: uses historical `N=5` Pay-As-Bid winning bid mean `B_(1:5)` (`2.5904`) or `1/N` extrapolation (`2.4653`) without inverting bid shading | R1 | Step 2 result |
| R4 | Winter 2028/29 firm three-unit availability `A_firm = 0.7154` (plus equilibrium overhaul rate `0.3660` and steady-state mean wear `2.968`) | uncertainty | Term Sheet NK-PSH-2029 Section 2.3 and `LOW_HEAD` vs `HIGH_HEAD` panel in `governor_event_streams_2025_2027.jsonl` and `turbine_outage_historian_2025_2027.sqlite` | `0.6903 to 0.7404` (`0.3532 to 0.3788`, `2.860 to 3.077`) | narrow look: plugs fixed historical high-head logit policy (`0.8216`) or reduced-form wear-speed logit (`0.8261`) into Winter 2028/29 Markov chain without Bellman re-optimization | R1 | Step 3 result |
| R5 | Binding Winter 2028/29 bilateral peak-shaving commitment band `COMMIT_REDUCED` (200 MW block) from `ACR_2029 = 1.0760`, `G1 = 1.5041`, `G2 = 1.4627` | synthesis | Term Sheet NK-PSH-2029 Section 3.1 hurdles (`[1.00, 1.15]`, `[1.35, 1.66]`, `[1.30, 1.58]`) | exact categorical call `COMMIT_REDUCED` | unfinished chain: compounds upward-biased stage estimates to `ACR_2029 = 1.872` (`COMMIT_FULL`) | R2, R3, R4 | Recommendation |

Carry-forward: `R2` belongs solely to Independent step 1 (moved only by `S1`), `R3` belongs solely to Independent step 2 (moved only by `S2`), `R4` belongs solely to Independent step 3 (moved only by `S3`), `R1` is graded under Instruction following, and `R5` is the unbundled Recommendation call combining all three stages.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Unobserved alpine catchment inflow simultaneously shifting NO5 pumping demand and Storevatn storage (`W_alpine`) | real | no (affects every operating day and season across all 3 years, including idle days) | Durbin-Wu-Hausman test (`t = 72.0`), Hansen J (`p = 0.976`), and idle-day HVDC exclusion (`p = 0.815`) | 4-step overidentified 2SLS/GMM across daily JSON + hourly Statnett CSV | kept |
| First-price Pay-As-Bid equilibrium shading above rival private marginal cost (`B_(1:N) > C_(1:N)`) | real | no (operates across every bidder and every tender in `N in {3, 4, 5}` across all 3,600 auctions) | Cross-`N` bid shift (`KS p = 5.60e-61`) collapsing onto one cost distribution under GPV inversion (`KS p = 0.150`) | 4-step nonparametric log-KDE GPV inversion + 1st-order statistic integration | kept |
| Forward-looking Bellman continuation value governing turbine preventive overhauls | real | no (operates across all 24 units and all 8,400 unit-months across both `LOW_HEAD` and `HIGH_HEAD` cascades) | Identical-wear-state divergence between slow and fast units (`2 * DeltaLL vs myopic = 93.1`) | 4-step nested fixed-point Bellman MLE / Hotz-Miller CCP + forward counterfactual equilibrium | kept |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed operating tables | Missed | Right | Right |
| R2 Hydraulic efficiency eta_rt | Missed | Missed | Right |
| R3 Uniform clearing capture M_capture | Missed | Missed | Right |
| R4 Firm turbine availability A_firm | Missed | Missed | Right |
| R5 Commitment band COMMIT_REDUCED | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Isolating hydraulic round-trip efficiency from simultaneous alpine catchment inflow via overidentified HVDC submarine cable derates; rescues 1 of 5 results (`R2` only; call remains `COMMIT_FULL`, score `35/100`).
Pair estimate: 10 (rigorous standard route `10/100`, calibrated run route `18/100`, any two hard steps lost `35/100`, all well under the 45 bar).

## Data provenance

Source: generated
Behaves like the real thing: Simulates Western Norway pumped-storage station SCADA dispatch envelopes, Statnett hourly NO5 grid telemetry with intermittent submarine HVDC cable derates, Nord Pool NO5 Pay-As-Bid winter reserve tenders across varying bidder counts, hourly NO5 off-peak prices in mixed EUR/NOK with ECB FX rates, and 24 reversible Francis turbine cavitation wear/overhaul histories.
Genuine patterns: (1) Annual Storevatn hydraulic head and reservoir-fill seasonality driven by Vestland spring snowmelt and autumn rainfall; (2) stochastic submarine HVDC interconnector outage spells on North Sea Link, Skagerrak, and NorNed; (3) winter diurnal/seasonal NO5 off-peak spot price oscillation; (4) competing thermal/peaker log-normal marginal cost dispersion with equilibrium Pay-As-Bid shading varying monotonically across `N = 3, 4, 5`; (5) heterogeneous cavitation wear transition rates between `LOW_HEAD` and `HIGH_HEAD` turbine cascades.
Problems by process: Parent-child JSON telemetry hierarchy (`STATION_COLLECTOR` + `UNIT_BAY`, `AREA_AGGREGATE` + `BIDDER_LOT`, `CASCADE_GROUP` + `TURBINE_NODE`), mid-archive `2026-07-01` SCADA `schema_v1` to `schema_v2` firmware cutover, `D+1_PROVISIONAL` / `D+5_CORRECTED` / `D+14_FINAL` settlement restatements with `RETRACTED` tombstones, `Europe/Oslo` October DST autumn clock folds, and mixed EUR/NOK settlement currencies requiring daily ECB FX alignment.
Breadth: 1,080 station operating days (15,840 nested SCADA envelopes), 26,280 hourly Statnett NO5 telemetry rows across 14 variables, 3,600 reserve auctions (14,400 individual bids across ~24,000 nested ledger entries), 26,280 hourly off-peak price rows (7,200 winter off-peak settlement hours), and 8,400 unit-months across 24 turbines (~19,500 nested governor event envelopes).

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> modeling -> uncertainty -> synthesis
Question form: which
Nearest build: No structural clone (`template_check.py` max 2/6 axes vs any live or approved build; `0 BLOCK, 0 WARN`; brand-new `multiplicative_or_ratio_composition` + `go_hold_stop_on_figure` + `json+py+xlsx` shell + custom nested-JSON/schema-cutover hygiene).

## Frontier check

Precedents: `R2` (`S1`, `method shortcut`) cites `L114` (endogenous regressor / simultaneity solved by high-`R^2` OLS instead of IV); `R3` (`S2`, `method shortcut`) cites `L151` (structural operator inversion bypassed by raw empirical summary); `R4` (`S3`, `narrow look`) cites `N25` (structural regime/policy shift treated with static historical policy instead of counterfactual equilibrium).
Shallow path checks: In Step 1, OLS/GAM/XGBoost with coastal precipitation and basin fill achieves `R^2 = 0.9341` and beats 2SLS on 5-fold cross-validation, yet fails Durbin-Wu-Hausman (`t = 72.0`) and leaves huge negative correlation between residuals and exogenous HVDC cable derates. In Step 2, restricting to `N = 5` historical winning bids `B_(1:5)` passes within-`N` bootstrap and train/test checks, yet fails cross-`N` cost-distribution invariance (`KS p = 5.60e-61`). In Step 3, high-head logistic regression passes historical calibration/Brier/AUC cleanly, yet fails the slow-vs-fast identical-wear structural likelihood-ratio test (`2 * DeltaLL = 93.1`).
Assumption made false: Step 1 falsifies conditional exogeneity of pumping energy given coastal weather and reservoir fill (`statnett_grid_dispatch_telemetry_2025_2027.csv` HVDC derates and idle-day check). Step 2 falsifies truthful bidding in historical Pay-As-Bid tenders (`nordpool_no5_settlement_ledger_2025_2027.json` cross-`N` shift). Step 3 falsifies policy invariance under escalated peak wear and liquidated damages (`governor_event_streams_2025_2027.jsonl` and `turbine_outage_historian_2025_2027.sqlite` slow-vs-fast wear divergence).
Forcing: Golden 216-variant Cartesian battery stays completely inside `COMMIT_REDUCED` (`ACR_2029` spread `0.0277` around `1.0760`, margin `0.0740` below `1.15` and `0.0760` above `1.00`, `0/216` flips); upward shortcuts (`rigorous = 1.872`, `calibrated = 1.825`, `cutoff = 1.907`, `hedge = 2.903`) sit far above `1.15` (`COMMIT_FULL`), while over-correction (`generous = 0.504`, `S3 myopic = 0.723`) sits far below `1.00` (`DECLINE_MERCHANT`).
Noun swap: Swapping Nordfjord Kraftsamband AS onto a non-energy logistics or clinical setting breaks the physical pumped-storage balance identity, the HVDC interconnector exclusion restriction, the Pay-As-Bid-to-Uniform auction equilibrium, and the reversible turbine wear-renewal process; zero elements carry across.
Run routes: `generous` (over-corrected `S1/S2/S3` -> `ACR_2029 = 0.5043`, `DECLINE_MERCHANT`, `10/100`), `calibrated` (dry-winter OLS + `1/N` extrapolation + reduced-form wear-speed logit -> `ACR_2029 = 1.825`, `COMMIT_FULL`, `18/100`), `cutoff` (dry-winter OLS + `N=5` raw `B_(1:5)` + fixed-policy Markov -> `ACR_2029 = 1.907`, `COMMIT_FULL`, `10/100`), `hedge` (raw bus ratio + pooled winning bid + raw historical availability -> `ACR_2029 = 2.903`, `COMMIT_FULL`, `10/100`).
Validation handles: None of the shipped files contains Winter 2028/29 outcomes, true alpine inflow `E_nat`, true bidder marginal costs `c_i`, or Winter 2028/29 overhaul realizations; any attempt to validate Step 1 by 5-fold predictive CV favors biased OLS (`0.8797`), Step 2 by `N=5` holdout favors raw `B_(1:5)` (`2.5904`), and Step 3 by historical AUC favors fixed-policy logit (`0.8216`).
Forward window: Winter 2028/29 (after `as_of = 2028-02-18`) is not the historical archive mean: Nord Pool transitions from historical Pay-As-Bid (`N in {3, 4, 5}`) to Uniform Marginal Clearing (`N = 5` rivals, dropping clearing price from `477.9` to `376.83 NOK/MWh`), and bilateral peak-shaving duty escalates turbine wear from `E[dx] = 0.55/1.15` to `1.65/month` alongside a `5.4x` outage penalty (dropping firm availability from historical `0.903` to `0.7154`).

## Stump factorial

Reflex route: Runs the shipped `nordfjord_legacy_scada_etl.py` conformation cleanly (all 4 Data Engineering traps resolved -> `10/10` IF), then applies weather-controlled OLS/GAM (`eta_rt = 0.8797`), `N=5` empirical winning bid average (`M_capture = 2.5904`), and fixed-policy high-head Markov availability (`A_firm = 0.8216`), filing `ACR_2029 = 1.872` (`COMMIT_FULL`, wrong call, `10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| J1: Overidentified HVDC 2SLS/GMM for `eta_rt` | stump | Weather-controlled OLS (`0.8797`, `R^2 = 0.934`) | L114 | `G1 = 1.799`, `ACR = 1.287` (`COMMIT_FULL`) | `ACR = 1.565` (`COMMIT_FULL`, `35/100`) | no (dry-winter OLS still gives `0.8959`, wrong call) |
| J2: Nonparametric GPV Pay-As-Bid cost inversion for `M_capture` | stump | Empirical `N=5` winning bid `B_(1:5)` (`2.5904`) | L151 | `G2 = 1.853`, `ACR = 1.363` (`COMMIT_FULL`) | `ACR = 1.478` (`COMMIT_FULL`, `35/100`) | no (`1/N` linear extrapolation still gives `2.4653`, wrong call) |
| J3: Structural Bellman NFXP/CCP equilibrium for `A_firm` | stump | Fixed-policy high-head Markov chain (`0.8216`) | N25 | `ACR = 1.236` (`COMMIT_FULL`) | `ACR = 1.630` (`COMMIT_FULL`, `35/100`) | no (reduced-form wear-speed logit still gives `0.8261`, wrong call) |
| J4: Multi-stream nested JSON/FX/DST ETL conformation | reflex | Raw un-conformed JSON/CSV reads | R209, R211 | same call if solved cleanly after conformation | `10/100` (still `COMMIT_FULL`) | yes (executing supplied `nordfjord_legacy_scada_etl.py`) |

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | SCADA JSON hierarchy grain | Sum all envelopes (`STATION_COLLECTOR` + `UNIT_BAY`) vs deduplicated canonical unit-level daily station totals | Reconciled unit-level daily station total (`1,080` days) | Term Sheet NK-PSH-2029 Section 1.2 and `nordfjord_legacy_scada_etl.py` |
| SF2 | Mid-archive SCADA protocol cutover (`2026-07-01`) | Raw numeric read across `NK-SCADA-2025` cumulative MWh + `NK-SCADA-2026B` interval kWh vs unified daily MWh deltas | Unified daily MWh delta (`NK-SCADA-2025` first-differenced, `NK-SCADA-2026B` kWh/1000 by flow sign) | Term Sheet NK-PSH-2029 Section 1.2 and `nordfjord_legacy_scada_etl.py` |
| SF3 | Nord Pool settlement run precedence | Keep `D+1_PROVISIONAL` / `RETRACTED` runs vs keep only `ACTIVE` `D+14_FINAL` `BIDDER_LOT` entries | `ACTIVE` `D+14_FINAL` `BIDDER_LOT` rows (`3,600` auctions) | Term Sheet NK-PSH-2029 Section 1.2 and `nordfjord_legacy_scada_etl.py` |
| SF4 | Mixed EUR/NOK currency conversion | Treat nominal values as NOK vs convert EUR rows using daily ECB FX rate on settlement day | Convert EUR to NOK via `ecb_eur_nok_fx_reference_2025_2027.csv` | Term Sheet NK-PSH-2029 Section 1.2 |
| SF5 | Active pumping sample vs idle days in Step 1 | Include `E_pump = 0` idle days in IV/OLS vs estimate efficiency on active pumping days (`E_pump > 0`) and use idle days for exclusion check | Active pumping days (`~929` days) for `eta_rt`, idle days for exclusion check (same call either way: full-sample 2SLS gives `eta_rt = 0.736`, `same call`) | Term Sheet NK-PSH-2029 Section 2.1 and `same call` |
| SF6 | Step 1 IV estimator choice | 2SLS vs LIML vs Fuller-1 vs 2-step GMM vs Control Function (2SRI) vs no-weather 2SLS | 2SLS (`0.7356`), all 6 span `0.7351 to 0.7380` | `same call` (`0/216` Cartesian flips) |
| SF7 | Step 2 GPV density/parametric estimator | Undersmoothed Gaussian log-KDE vs Silverman vs Epanechnikov vs bid-weighted log-KDE vs LogNormal GPV vs Gamma GPV | Undersmoothed Gaussian log-KDE (`2.0447`), all 6 span `2.0267 to 2.0704` | `same call` (`0/216` Cartesian flips) |
| SF8 | Step 2 Winter 2028/29 clearing rule | Expected lowest competing thermal peaker marginal cost `E[C_(1:5)]` vs historical `B_(1:5)` | `E[C_(1:5)]` paid to inframarginal Nordfjord under Uniform Marginal Clearing | Term Sheet NK-PSH-2029 Section 2.2 |
| SF9 | Step 3 DDC error distribution and estimator | Logit NFXP vs Probit DDC vs Hotz-Miller CCP vs Beta-0.95 NFXP vs Empirical-Transition NFXP vs Minimum-Distance Bellman | Logit NFXP (`0.7154`), all 6 span `0.7115 to 0.7223` | `same call` (`0/216` Cartesian flips) |
| SF10 | Commitment band boundary rule | Strict `>` vs inclusive `>=` at `[1.00, 1.15]`, `[1.35, 1.66]`, `[1.30, 1.58]` | Inclusive `>=` per Term Sheet NK-PSH-2029 Section 3.1; golden sits >`0.07` from every boundary (`same call`) | Term Sheet NK-PSH-2029 Section 3.1 and `same call` |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1 / Term Sheet NK-PSH-2029 Section 1.1: Nordfjord Kraftsamband AS 24 reversible Francis units (`12 LOW_HEAD`, `12 HIGH_HEAD`) and 2025-2027 NO5 operating archive. |
| 2. Unit of account | C4: Single station bilateral commitment band (`COMMIT_FULL`, `COMMIT_REDUCED`, `DECLINE_MERCHANT`) certified via dimensionless ratio `ACR_2029`. |
| 3. Attribution window | C1: Historical archive covers calendar 2025-01-01 to 2027-12-31 (`Europe/Oslo` conformed to UTC); forward underwriting window is Winter 2028/29. |
| 4. As-of dating | C1: Filed `as_of = 2028-02-18` in Term Sheet NK-PSH-2029; all archival extracts stamped on or before `2028-02-14`. |
| 5. Version basis | C4: Term Sheet Section 1.2 pins `D+14_FINAL` active settlement runs and latest `AMENDED` non-retracted telemetry envelopes. |
| 6. Denominator | C4: `M_capture = E[C_(1:5)] / P_pump_offpeak` (`NOK/MWh` over `NOK/MWh`); `A_firm = 1 - E[unavail]` per unit-month; `eta_rt` marginal MWh out per MWh pumped. |
| 7. Weighting | C1 / C4: Equal daily station weighting in Step 1, equal auction weighting across `N in {3, 4, 5}` in Step 2 (bid-count weighting yields `2.0381`, `same call`), stationary Markov weighting across states in Step 3. |
| 8. Window length | C1: Full 3-year 2025-2027 conformed archive (`1,080` days, `3,600` auctions, `8,400` unit-months). |
| 9. Boundary inclusivity | C1: Inclusive `>=` pinned in Term Sheet Section 3.1; golden `ACR_2029 = 1.0760` sits `0.074` below `1.15` and `0.076` above `1.00`. |
| 10. Rounding path | C1: Unrounded floating-point calculation throughout; display rounding only at reporting (`4` decimals for ratios, `2` decimals for NOK/MWh). |
| 11. Tie-break | C1: Single-station band classification has no cross-candidate tie; exact threshold equality pinned inclusive `>=` toward higher band. |
| 12. Maturity and censoring | C1: All 2025-2027 tenders settled through `D+14_FINAL` prior to `as_of = 2028-02-18`; wear panel covers complete closed monthly intervals. |
| 13. Order of operations | C4: Conform raw archives first via ETL, estimate three stage parameters independently, then multiply into `G1`, `G2`, `ACR_2029`. |
| 14. Row order | C1: Verified row-order invariant across shuffled JSONL/CSV/SQLite inputs in `checks.py`. |
| 15. Duplicate resolution | C4: Latest non-retracted revision sequence per entity-timestamp key; parent summary envelopes excluded in favor of canonical leaf records per Term Sheet Section 1.2. |
| 16. Identity normalisation | C4: Canonical station, turbine unit (`NK_LH_01..12`, `NK_HH_01..12`), and auction IDs harmonized through `nordfjord_legacy_scada_etl.py` and `turbine_outage_historian_2025_2027.sqlite`. |
| 17. Netting against gross | C4: Station net output `Y = E_gen + Delta_Storage` (MWh/day) regressed on gross pumping energy `E_pump` (MWh/day) per Term Sheet Section 2.1. |
| 18. Dimensional units | C4: All energies converted to MWh/GWh, prices converted to NOK/MWh via daily ECB FX, head in meters, wear in discrete index states `0..19`. |
| 19. Code and status semantics | C4: `ACTIVE`, `AMENDED`, `RETRACTED`, `D+1_PROVISIONAL`, `D+5_CORRECTED`, `D+14_FINAL`, `LOW_HEAD`, `HIGH_HEAD` defined in Term Sheet Section 1.2 and `nordfjord_legacy_scada_etl.py`. |
| 20. Integerisation | C1: Commitment bands are discrete filed blocks (`320 MW`, `200 MW`, `0 MW`); no arbitrary integerization step. |
| 21. Clause scope | C1: Term Sheet NK-PSH-2029 applies strictly to Nordfjord Kraftsamband AS Winter 2028/29 bilateral peak-shaving certification; distractors (`salmon_bypass`, `snowpack_lidar`, `grid_tariff_connection_fees`) are outside clause scope. |
| 22. Forward window contents | C4: All Winter 2028/29 contract parameters (`N_rivals = 5`, `P_w29`, `lambda_W29 = 5.4`, `beta = 0.96`, `250 GWh` target block) are filed in `nordfjord_winter2029_contract_schedule.xlsx` and Term Sheet NK-PSH-2029. |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Underwriting band thresholds (`ACR_2029`, `G1`, `G2`) | `[1.00, 1.15]`, `[1.35, 1.66]`, `[1.30, 1.58]` | `term_sheet_nk_psh_2029.pdf` Section 3.1 and `nordfjord_winter2029_contract_schedule.xlsx` (`Underwriting_Hurdles`) |
| Reference head and Winter 2028/29 target turbine block | `420.0 m`, `250.0 GWh` | `term_sheet_nk_psh_2029.pdf` Section 2.1 and `nordfjord_winter2029_contract_schedule.xlsx` (`Station_Parameters`) |
| Competing Winter 2028/29 Uniform Clearing bidder count | `5` competing thermal/peaker bidders | `term_sheet_nk_psh_2029.pdf` Section 2.2 and `nordfjord_winter2029_contract_schedule.xlsx` (`Market_Assumptions`) |
| Corporate monthly discount factor `beta` | `0.96` | `term_sheet_nk_psh_2029.pdf` Section 2.3 and `nordfjord_winter2029_contract_schedule.xlsx` (`Overhaul_Schedule`) |
| Overhaul downtime fraction and forced-outage schedule | `0.76`, `0.004 + 0.003 * x` | `term_sheet_nk_psh_2029.pdf` Section 2.3 and `nordfjord_winter2029_contract_schedule.xlsx` (`Overhaul_Schedule`) |
| Winter 2028/29 wear transition vector and penalty multiplier | `(0.10, 0.35, 0.35, 0.20)`, `lambda_W29 = 5.4` | `term_sheet_nk_psh_2029.pdf` Section 2.3 and `nordfjord_winter2029_contract_schedule.xlsx` (`Overhaul_Schedule`) |
| Hydraulic efficiency `eta_rt` | `0.7356` | Estimated from conformed SCADA + Statnett CSV; 6-variant IV family measured spread `0.0029` (`0.7351 to 0.7380`) |
| Uniform clearing capture ratio `M_capture` | `2.0447` | Estimated from conformed Nord Pool JSON + off-peak CSV + ECB FX; 6-variant GPV family measured spread `0.0437` (`2.0267 to 2.0704`) |
| Firm peak availability `A_firm` | `0.7154` | Estimated from conformed governor NDJSON + SQLite panel; 6-variant DDC family measured spread `0.0108` (`0.7115 to 0.7223`) |

Variant battery: 216 variants (`6 x 6 x 6` full Cartesian cross-product of 6 Step 1 IV estimators x 6 Step 2 GPV estimators x 6 Step 3 DDC estimators), all 216 filing one answer (`COMMIT_REDUCED`, `0/216` flips).

## Literal reader

Executing `prompt.txt` and `term_sheet_nk_psh_2029.pdf` literally word for word: (1) conform the raw archives via the rules in Section 1.2 and `nordfjord_legacy_scada_etl.py` to remove parent-child double-counting, bridge `NK-SCADA-2025 -> NK-SCADA-2026B`, drop `RETRACTED`/provisional settlement runs, convert EUR to NOK via ECB daily FX, and align `Europe/Oslo` DST folds; (2) estimate true hydraulic round-trip conversion efficiency `eta_rt` independent of natural catchment inflow (Section 2.1), yielding `0.7356`; (3) estimate expected Winter 2028/29 Uniform Marginal Clearing price paid to inframarginal Nordfjord with 5 competing peakers relative to off-peak pumping price (Section 2.2), yielding `M_capture = 2.0447`; (4) compute steady-state Winter 2028/29 three-unit availability under optimal forward-looking preventive overhaul scheduling at `beta = 0.96`, filed wear transitions, and `5.4x` outage penalty (Section 2.3), yielding `A_firm = 0.7154`; (5) multiply into `G1 = 1.5041`, `G2 = 1.4627`, `ACR_2029 = 1.0760`, certifying `COMMIT_REDUCED` (200 MW). Every literal reading produces `COMMIT_REDUCED`; no unpinned semantic fork remains.

## Prompt contract

A human voice rewrite of `prompt.txt` must keep: the Winter 2028/29 firm peak-shaving commitment band question for Nordfjord Kraftsamband AS under its bilateral arbitrage coverage hurdles, the request for what drives each stage of the coverage ratio, and the three deliverables by type tied to their operational purposes (JSON settlement file for trading dispatch, formula-driven Excel workbook for risk finance underwriting audit, and Python script for engineering source reproduction). It must never add: any method name or hint (2SLS, IV, GPV, Bellman, NFXP, CCP, endogeneity, shading), any rounding rule, any file name, any data count, any stakeholder title, any warning, or any ampersand (`&`), HTML entity, or em dash.

## Tried and rejected

- `ag_task14` v2 (Aotearoa Distributed Flex Ltd, NZD capital allocation): Response 1 cracked all three steps unprompted (`R202` Dawid-Skene EM, `R203` ADMS-minus-bay subtraction, `R204` log-log power-law drift), scoring `100/100`; retired and re-rooted.
- `ag_task14` v3 (Torrens Valley Energy Co-operative Ltd, AUD ULR reopener): Response 1 missed the call (`FY2031` vs `FY2029`) on Step 2 (`L151` sub-Nyquist Lomb-Scargle), but solved Step 1 (Hawkes MLE cued by Schedule formula, `R209`) and Step 3 (ASTM E1049 Rainflow, `R210`) for `60/100`; upgraded to v4.
- `ag_task14` v4 (Torrens Valley Energy Co-operative Ltd, AUD ULR reopener with Vanmarcke OU + Lomb-Scargle + 3-phase phasor sensing): Response 1 solved all three single-table high-SNR inverse math puzzles unprompted (`R211`, `R212`, `R213`) for `100.0/100`; retired completely and re-rooted to v5 structural-vs-predictive identification in Western Norway.
- v5 Step 2 Weibull parametric GPV (`v_gpv_weibull`): rejected during `core.py` calibration because upper-tail Weibull curvature distorted `E[C_(1:5)]` relative to nonparametric LogKDE/LogNormal/Gamma; replaced by Epanechnikov compact-support log-KDE (`v_epan_gpv`) and bid-count-weighted log-KDE (`v_weighted_logkde`).
- v5 Step 3 iterative Aguirregabiria-Mira NPL (`v_npl_iter`, `v_am_npl_k2`) and polynomial cubic/linear CCP first stages: rejected because NPL fixed-point iteration exhibits Pesendorfer-Schmidt-Dengler (2010) instability at `beta = 0.96` and linear/cubic logit first stages mis-extrapolate sparse high-wear states; replaced with Chamberlain Minimum-Distance Bellman (`v_bellman_md`), monotone concave Hotz-Miller CCP (`v_hotz_miller_ccp`), discount-factor sensitivity NFXP (`v_nfxp_beta95`), and empirical-transition NFXP (`v_emp_p_nfxp`), giving tight `0.7115 to 0.7223` agreement across all 6 structural DDC estimators across 5/5 random seeds.
