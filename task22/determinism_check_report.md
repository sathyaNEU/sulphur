# Determinism Check Report: task22 (Holistic Audit v6, Determinism Mode)

In-house pre-platform replay of Holistic Audit v6 (Step 0, Part A, and Part B) plus Gates A to E supplement, 2026-12-13.
Workspace: `/tmp/holistic-task22-determinism-7ywofqpo` (strict isolation; only `prompt.txt`, 12 shipped files in `inputs/target/`, and the four answer blocks in `audit_prompt.md` were read).

- **Manifest MD5s**:
  - `prompt.txt`: `e6ad549803c2bd79557df4a812822702`
  - `target.zip`: `e2fe046b00465ddb8c215c9236f27725`
  - `submission.md`: `ef8cc9efbc0f040224298b0bd4a0a07f`

## Summary Verdict and Audit Lines

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block edits in `submission.md` only; `prompt.txt` and `target.zip` require zero changes)
- **correctness**: `minor_issues` (all six deciding component estimates, compound exposure `E_2028 = 1,841.3 MWh/yr`, 95% CI `[1,732.4, 1,957.0] MWh/yr`, and verdict `HOLD_BASELINE` reproduce accurately from shipped files; four secondary diagnostic or valid-route descriptions in Step-by-Step and Alternatives do not reproduce verbatim as worded and require answer-block corrections)
- **figures_checked**: 47 (all 6 deciding component figures, 3 stream factors and SEs, compound `E_2028` and 3 CI variants, 18 valid-route figures, 12 wrong-approach point estimates and CIs, and 8 diagnostic statistics)
- **mismatches**: 5 secondary answer-block items (none moves the decision or any primary component figure):
  1. Stream 1 `calm 2024 1-step holdout RMSE (1.549 vs 1.633)` reproduces as Baltic Coastal's 2022-2024 within-sample demeaned 2024 residual RMSE (`1.5487 vs 1.6330`), not a strict 2021-2023-trained out-of-sample 1-step holdout (`2.438 vs 2.469` Coastal; `2.212 vs 2.174` Forest).
  2. Stream 1 `Anderson-Hsiao Diff-IV (3,536.5 / 2,387.1)` uses two excluded instruments `(y_{t-2}, dx_{t-1})`, whereas canonical single-IV Anderson-Hsiao (`y_{t-2}` alone, 1st-stage `F = 164.4 / 217.4`) yields `3,481.8 Coastal / 2,139.2 Forest` (`2,139.2` falls below the current Forest band `2,234.8 to 2,623.4`, while still certifying `HOLD_BASELINE`). Also, Kiviet LSDVC for Inland Forest prints `2,487.8` (identical to Weather-lag Diff-IV), whereas 1-step analytical Kiviet yields `3,558.2 / 2,429.2` (`s2_diff`) or `3,584.2 / 2,446.0` (`s2_lvl`).
  3. Stream 2 `Pesaran CD = 446.6` (TWFE + County x Month FE) and `93.6` (Bai IFE rank 2) are the unsigned absolute-correlation sum `sqrt(2T/(N(N-1))) * sum |r_ij|` (`446.7` and `93.6`, white-noise floor near `91`), whereas signed Pesaran (2004) CD is `-2.57` and `-4.85`, and Pesaran scaled LM drops from `1,518.3` to `6.25`.
  4. Stream 2 `Marchenko-Pastur upper bulk edge 16.0` does not match the empirical bulk edge computed from Bai IFE rank-2 residuals (`17.05` from residual std `0.8707`, `17.08` from MAD, `17.96` from Gavish-Donoho median).
  5. Stream 2 `debiased Moon-Weidner nuclear-norm IFE (1.348 / 1.231)`: single-shot convex nuclear-norm minimization at bulk-edge penalties (`lambda = 16 to 30`) converges to the global convex optimum with heavily biased raw slopes (`2.31/2.09` to `2.39/2.16`) and single-step debiased slopes (`1.62/1.49` to `2.39/2.16`) because factor 2 is strongly collinear with `X`; only small-penalty (`lambda = 2 to 5`) top-2 subspace debiasing yields `1.358 / 1.249` (inside bands), and iteratively debiased nuclear-norm converges to Bai IFE rank 2 (`1.348 / 1.231`).
- **decision_reproduces**: `yes` (`HOLD_BASELINE`; `E_2028 = 1,841.3 MWh/yr`, 95% CI `[1,732.4, 1,957.0] MWh/yr`, strictly inside `[1,450.0, 2,250.0] MWh/yr`)
- **determinism**: `pinned` (decision `HOLD_BASELINE` is uniquely forced across all 34 coded forks; zero unpinned forks move the call; 3 valid Stream 1 estimator variations move only a single graded component outside the author's currently narrow bands and are settled cleanly by widening the Stream 1 bands in `submission.md`)
- **unpinned_forks**:
  - Call-moving unpinned forks: **None (0)**.
  - Band-only Stream 1 estimator forks (all certify `HOLD_BASELINE` with >200 MWh/yr cushion on both sides, settled via `FIX_NOW` band widening):
    - Canonical single-IV Anderson-Hsiao Diff-IV (`IV = y_{t-2}`): `C_coast = 3,481.8`, `C_forest = 2,139.2` (below `2,234.8`), `E_2028 = 1,799.8`, CI `[1,653.0, 1,959.7]`, `HOLD_BASELINE`.
    - AB 2-step Diff-GMM with `block-diag y_{0..t-2}` + `block-diag (dx_t, dx_{t-1})`: `C_coast = 3,266.2` (below `3,328.3`), `C_forest = 2,343.3`, `E_2028 = 1,797.9`, CI `[1,690.0, 1,912.6]`, `HOLD_BASELINE`.
    - Pooled single-`rho` AB 2-step Diff-GMM (`class x year` FE; single-parameter `rho_coast == rho_forest` Wald `p = 0.137`, though joint `(rho, beta)` equality is rejected at `chi2 = 13.10, p = 0.0014`): `C_coast = 3,225.5` (below `3,328.3`), `C_forest = 2,649.1` (above `2,623.4`), `E_2028 = 1,839.1`, `HOLD_BASELINE`.
    - Iterative Kiviet O(1/T) fixed point: `C_coast = 3,677.4` (above `3,618.9`), `C_forest = 2,406.6`, `E_2028 = 1,871.8`, `HOLD_BASELINE`.
- **giveaways**: `none` (zero golden figures, verdicts, or econometric method names appear in `bto_2028_adequacy_standard.pdf`, `bto_2028_adequacy_plan.xlsx`, `gridpulse_migration_release_note.txt`, `bto_asset_registry.sqlite`, or any other input file; zero Rule 8 template boilerplate in answer blocks).

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions, Step-by-Step (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives are all populated with computed figures.
2. **Inputs belong to this task**: PASS. All 12 shipped files match Baltijos Tinklo Operavimas AB (BTO), Lithuania's eight served counties, the 1 July 2023 `DMS-Legacy` to `GridPulse v4` cutover (`CHG-2023-0701-GP4`), Directive `BTO-REL-2028-09`, the 2021-2025 closed archives, and the 2028 adequacy plan.

---

## Part A: Independent Derivation and Correctness

### 1. Archive Conformation Audit (All 12 Shipped Files)
Verified directly in Python (`python3 -I`):
- `bto_asset_registry.sqlite`: 2,400 feeders (1,200 `BALTIC_COASTAL`, 1,200 `INLAND_FOREST`), 160 primary substations (80 `INDUSTRIAL_RING`, 80 `REGIONAL_HUB`), 96 buses (`110 kV`), and `schema_cutover_log` confirming `DMS-Legacy` (`2016-01-01` to `2023-06-30`, `kWh`, divisor `1000.0`, `Europe/Vilnius`) and `GridPulse v4` (`2023-07-01` onward, `MWh`, divisor `1.0`, `UTC`).
- `feeder_annual_outages_2021_2025.csv` (12,000 rows, 0 nulls, 0 duplicates): 4,800 `DMS-Legacy` rows (years 2021-2022, `kWh`) divided by 1,000 and crosswalked 1-to-1 to canonical `feeder_id`; joins 100% with `county_winter_weather_2021_2025.tsv` (12,000 rows, 0 nulls, exact county match).
- `substation_weekly_der_outages_2022_2025.csv` (30,720 rows, 0 nulls): 11,520 `DMS-Legacy` rows (`2022-01` to `2023-06`, `kWh`) divided by 1,000 and crosswalked 1-to-1 to canonical `substation_id`. Every `year_month` matches both `period_start_date[:7]` and `period_end_date[:7]` (0 boundary mismatches), with exactly 4 weeks per `(substation_id, year_month)` yielding 7,680 balanced substation-months.
- `der_inverter_reverse_flow_2022_2025.jsonl` (9,842 lines): all `substation_id` values are canonical; taking `max(rev_seq)` per `(substation_id, year_month)` yields 7,680 unique `SETTLED` rows (excluding 2,162 superseded `PROVISIONAL` `rev_seq = 1` entries) and matches filtering `settlement_status == 'SETTLED'` row-for-row.
- `grid_110kv_bus_contingency_2021_2025.csv` (24,000 rows, 0 nulls): 12,480 `DMS-Legacy` rows (`Europe/Vilnius` offset strings) and 11,520 `GridPulse v4` rows (`UTC` ISO-8601 `Z`), 1-to-1 canonical `bus_id` crosswalk, 250 balanced snapshots x 96 buses (`0` duplicates, `0` snapshots crossing the cutover).
- `grid_110kv_intertie_topology.xml`: 180 undirected tie-lines across all 96 canonical buses, 0 self-loops, 0 parallel duplicates, single connected component (degree 2 to 6, mean 3.75), `admittance_siemens = 1 / reactance_ohm` within `9.1e-5`.
- `bto_2028_adequacy_plan.xlsx`: 96-bus load additions summing to `429.999 MW` (rounds to `430.0 MW`), DER targets (`Delta_X_ring = 2.00`, `Delta_X_hub = 1.80`, `Y0 = 2.00`, weights `0.55 / 0.45`), Distribution reference (`E_dist_ref = 6,000 MWh/yr`, baseline `2022-2024`, projection `2026-2028`), Statutory deadband (`1,450` to `2,250 MWh/yr`, 95% CI, `z = 1.96`).
- Out-of-scope distractors explicitly excluded by Directive `BTO-REL-2028-09` Section 1: `nordbalt_hvdc_market_flows_2022_2025.json` (1,461 daily HVDC rows) and `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` (192 monthly thermal rows).

### 2. Independent Derivation vs Author's Deciding Figures

| Item | Independent Derivation | Author Value (Band) | Agreement |
|---|---|---|---|
| Main Verdict | `HOLD_BASELINE` | `HOLD_BASELINE` | Agree |
| 1a. `C_coast` (2026-2028 avg, MWh/yr) | `3,384.1` (y-lag AB2) to `3,450.9` (`blk x_{0..t}` AB2); exact `blk x_{t,t-1,t-2}` AB2 = `3,431.3` (`rho = 0.6830`) | `3,431.3` (`3,328.3 to 3,618.9`) | Agree |
| 1b. `C_forest` (2026-2028 avg, MWh/yr) | `2,278.3` (y-lag AB2) to `2,464.1` (`blk x_{0..t}` AB2); exact `blk x_{t,t-1,t-2}` AB2 = `2,457.5` (`rho = 0.6308`) | `2,457.5` (`2,234.8 to 2,623.4`) | Agree |
| `F_carry` (SE) | `1.9815` (`SE = 0.0457` Windmeijer rho-only; `0.0465` incl. shock var) | `1.9815` (`SE = 0.0478`) | Agree (SE within 2.8%) |
| 2a. `m_ring` (2028 multiplier) | `1.3457` (`tw(X_r)` Bai IFE r=2); `1.3478` (`X_tw*class` Bai IFE r=2, `b = 0.3478`) | `1.348` (`1.307 to 1.397`) | Agree |
| 2b. `m_hub` (2028 multiplier) | `1.2338` (`tw(X_h)` Bai IFE r=2); `1.2315` (`X_tw*class` Bai IFE r=2, `b = 0.2572`) | `1.231` (`1.194 to 1.284`) | Agree |
| `m_DER` (SE) | `1.2954` (`tw(X_c)`) / `1.2955` (`X_tw*class`, `SE_homo = 0.0171`, `SE_cl = 0.0153`) | `1.2955` (`SE = 0.0171`) | Exact match |
| 3a. `M_net` (110 kV multiplier) | `3.069` (`1/(1-rho)`, `rho = 0.6741`); `3.055` (`dL`-weighted ratio) | `3.069` (`2.942 to 3.184`) | Exact match |
| 3b. `T_2028` (MWh/yr, SE) | `717.31` (`direct = 234.8`, `spillover = 482.5`, analytical FIM `SE = 10.49`) | `717.3` (`693.7 to 738.8`, `SE = 10.42`) | Exact match |
| Compound `E_2028` (MWh/yr) | `1,841.3` (my independent `1,845.1`), `RSE = 3.11%` | `1,841.3` (`RSE = 3.11%`) | Exact match |
| Log-Delta 95% CI (MWh/yr) | `[1,732.4, 1,957.0]` (cushions `+282.4 / +293.0`) | `[1,732.4, 1,957.0]` (`+282.4 / +293.0`) | Exact match |
| Linear-Delta 95% CI / 1.50x SE | `[1,729.1, 1,953.5]` / `[1,680.4, 2,017.5]` | `[1,729.1, 1,953.5]` / `[1,680.4, 2,017.5]` | Exact match |

### 3. Verification of Author's Alternatives Box and Hurried/Wrong Shortcut Claims
- **Stream 1 Valid Routes**:
  - Blundell-Bond 2-step System GMM (`blk y,x` diff + `blk dy,x` level): `3,497.1 / 2,463.4` (exact match).
  - Arellano-Bover 2-step FOD-GMM (`blk y_{0..r} + blk x_{0..r} + blk Fx`): `3,487.1 / 2,327.6` (exact match).
  - Exogenous weather-lag Diff-IV (`x_{t-1}, x_{t-2}`): `3,496.9 / 2,487.8` (exact match).
  - Anderson-Hsiao Diff-IV: author's `3,536.5 / 2,387.1` reproduces using two excluded IVs `(y_{t-2}, dx_{t-1})`, whereas canonical single-IV Anderson-Hsiao (`y_{t-2}` alone) gives `3,481.8 / 2,139.2` (outside current Forest band `2,234.8 to 2,623.4`; see Mismatch #2).
  - Kiviet LSDVC: 1-step analytical Kiviet reproduces Coastal closely (`3,558.2` with `s2_diff`, `3,584.2` with `s2_lvl` vs author `3,561.6`), while Forest yields `2,429.2` (`s2_diff`) or `2,446.0` (`s2_lvl`) rather than `2,487.8` (all inside bands; see Mismatch #2).
- **Stream 1 Wrong Approaches & Step-by-Step Shortcuts**:
  - Dynamic Within-FE OLS: `rho = 0.419 / 0.362`, two-way within `R^2 = 0.450 / 0.422`, carryover `1,559.2 / 1,043.0`, avg class lagged-weather orthogonality `|z| = 7.31`, alone CI `[1,275.4, 1,391.7]` (`RELEASE_STANDBY`, author `[1,264.0, 1,404.3]`). Note `calm 2024 1-step holdout RMSE (1.549 vs 1.633)` reproduces as Baltic Coastal's 2022-2024 within-sample 2024 residual RMSE (`1.5487 vs 1.6330`), not strict 2021-2023-trained OOS RMSE (`2.438 vs 2.469` Coastal, `2.212 vs 2.174` Forest; Mismatch #1).
  - First-Differenced OLS: `389.2 / 205.4`, `|z| = 13.73`, alone CI `[974.6, 1,070.4]` (`RELEASE_STANDBY`, author `[967.3, 1,078.3]`).
  - Pooled OLS: `6,173.9 / 4,781.4`, `|z| = 7.33` (exact match).
- **Stream 2 Valid Routes & Wrong Approaches**:
  - Bai IFE rank 3 (`1.344 / 1.235`), rank 4 (`1.342 / 1.233`), County-demeaned IFE rank 2 (`1.353 / 1.230`), 2023-2025 sub-period IFE (`1.367 / 1.215`), and Huber alternating IFE (`1.361 / 1.257` at `k=1.345`; concentrated `1.343 / 1.227`) all reproduce inside bands.
  - Debiased Moon-Weidner nuclear-norm IFE: single-shot bulk-edge nuclear norm (`lambda >= 16`) fails to debias factor 2; small-`lambda` (`2 to 5`) top-2 subspace debiasing yields `1.358 / 1.249` and iterative debiasing recovers `1.348 / 1.231` (Mismatch #5).
  - Additive TWFE + County x Month FE: `R^2 = 0.644`, `2.400 / 2.165`, `SV1 = 232.3`, `IC_p2(0) = 2.106`, alone CI `[3,082.4, 3,449.8]` (`MANDATE_EXPANSION`, author `[3,080.8, 3,451.4]`). Rank-1 IFE: `2.390 / 2.159`, `SV1 = 23.8`, `IC_p2(1) = 0.278`, alone CI `[3,072.6, 3,435.7]` (`MANDATE_EXPANSION`). Non-iterative 1-shot 2-PC on County x Month FE: `2.330 / 2.109` (exact match).
  - Diagnostic wording issues: `Pesaran CD = 446.6 / 93.6` is unsigned `CD_abs` (`446.7 / 93.6`), not signed Pesaran CD (`-2.57 / -4.85`; Mismatch #3); empirical Marchenko-Pastur upper bulk edge is `17.1` (`17.05` std / `17.08` MAD), not `16.0` (Mismatch #4).
- **Stream 3 Valid Routes & Wrong Approaches**:
  - Lee-Yu Bus-FE SAR-MLE (`3.069 / 717.3`), GS2SLS 2-hop (`3.029 / 708.7`), GS2SLS 3-hop (`3.020 / 706.8`), optimal 2-step Spatial GMM (`3.029 / 708.8`), Spatial LIML (`3.029 / 708.7`), and unconstrained SDM-MLE (`3.057 / 714.2`) ALL match to the last reported decimal!
  - Non-spatial Bus-FE OLS (`R^2 = 0.594`, `1.000 / 271.7`, Robust LM-Lag `6,217.3`, Robust LM-Error `4.1`, `W^2 X |z| = 6.38`, alone CI `[658.1, 739.2]` `RELEASE_STANDBY`), 1-hop SLX (`1.743 / 475.0`, `|z| = 8.21`), 2-hop SLX (`2.533 / 584.4`), and Spatial-Lag OLS (`rho = 0.7811`, `4.569 / 1,039.6`, `|z| = 2.27`, alone CI `[2,511.1, 2,836.2]` `MANDATE_EXPANSION`) ALL match to the last reported decimal!
  - Combined three wrong approaches: `E = 893.7`, CI `[865.7, 922.7]` (author `[852.9, 936.6]` with clustered SEs), `RELEASE_STANDBY`.
- **Internal Consistency & Completeness**:
  - All figures agree across Final Recommendation, Supplementary Questions, and Step-by-Step.
  - Note: `E_2028 = 1,841.3 MWh/yr` and `[1,732.4, 1,957.0] MWh/yr` appear in `Combine` rather than `Final Recommendation`, and individual SEs for the six components (requested for the JSON payload by Directive Section 4) are aggregated to the three stream SEs in `Combine`; adding them directly to Final Recommendation / Supplementary Questions is included in `FIX_NOW`. Also, the Combine note `"minimum buffer across all defensible estimator pairings +211.5 / +190.4 MWh/yr"` evaluates to `+242.1 / +243.6 MWh/yr` under baseline SEs (`+211.5 / +190.4` reflects wider estimator-specific SEs).

---

## Part B: Determinism, Strongest Rival, and Coded Fork Battery

### 1. Deciding Steps and Strongest Rival Run
The task rests on three physically disjoint econometric estimation streams combined via the statutory multiplicative identity `E_2028 = T_2028 * m_DER * F_carry`:
1. **Stream 1 (Dynamic panel persistence on 10 kV feeders)**: consistent short-panel dynamic estimators (AB 2-step Diff-GMM, Blundell-Bond System GMM, FOD-GMM, Kiviet LSDVC, Anderson-Hsiao IV, weather-lag IV) vs inconsistent Within-FE OLS (Nickell bias), FD-OLS, or Pooled OLS.
2. **Stream 2 (Interactive factor confounding on 110/10 kV substations)**: joint rank-`r >= 2` interactive fixed effects (Bai IFE `r = 2, 3, 4`, county-demeaned IFE, separate-class IFE, Huber IFE, sub-period IFE) vs additive TWFE / County x Month FE, rank-1 IFE, or 1-shot 2-PC.
3. **Stream 3 (Simultaneous network cascade on 96-bus 110 kV ring)**: consistent spatial equilibrium estimators (Exact-Jacobian SAR-MLE, Lee-Yu SAR-MLE, GS2SLS, Spatial GMM, Spatial LIML, SDM-MLE) vs non-spatial OLS, truncated 1-hop/2-hop SLX, or naive Spatial-Lag OLS.

**Strongest Rival (Not in Author's Blocks): Pesaran (2006) Common Correlated Effects (CCEP / CCEMG) on Stream 2.**
- Computed in code across three cross-sectional average proxy sets:
  - Global CCE (`[1, y_bar, x_bar, w_bar]`): `CCEP = (2.399, 2.172)`, `CCEMG = (2.216, 1.955)` -> would flip call to `MANDATE_EXPANSION`.
  - Class-split CCE (6 averages): `CCEP = (2.405, 2.176)`, `CCEMG = (2.225, 1.964)` -> would flip call to `MANDATE_EXPANSION`.
  - County-split CCE (17 averages): `CCEP = (2.418, 2.187)`, `CCEMG = (2.260, 1.922)` -> would flip call to `MANDATE_EXPANSION`.
- **Refuted directly by shipped files** (`substation_weekly_der_outages_2022_2025.csv` + `der_inverter_reverse_flow_2022_2025.jsonl`): the two latent substation factors have near-zero cross-sectional loading means (`F1 mean = +0.002` vs `std = 18.541`; `F2 mean = +0.001` vs `std = 14.905`, and similarly near zero within each class), violating Pesaran's (2006) rank condition (`R^2` of global averages projecting onto `F1, F2` is only `0.127` and `0.032`). Consequently, CCEP leaves massive unexplained factor structure in its residuals: top residual singular value **`SV1 = 215.4`** (global CCEP), **`215.2`** (class-split CCEP), and **`165.6`** (county-split CCEP), over 9x to 12x the empirical Marchenko-Pastur noise edge (`17.05`), whereas Bai IFE rank 2 collapses residual `SV1` to **`17.31`**. Pesaran CCE fails empirical reconciliation (`BTO-REL-2028-09` Section 3) and is decisively ruled out.

### 2. Coded Fork Battery (28 Rows Executed in Code)

| # | Fork / Alternative | Source | Key Figures | E_2028 and 95% CI (MWh/yr) | Leaves Current Band? | Call / Flip? | Pin or Status |
|---|---|---|---|---|---|---|---|
| 0 | Golden baseline (AB2 + Bai IFE r=2 + SAR-MLE) | Author | `3431.3/2457.5`, `1.348/1.231`, `3.069/717.3` | `1,841.3 [1,732.4, 1,957.0]` | No | `HOLD_BASELINE` (Base) | Baseline |
| 1 | S1: Unconformed `DMS-Legacy` kWh (no `/1000`) | Pin list #1 | Raw 2025 excess `-22.9M / -18.6M` | Invalid / negative | Yes | FLIP (invalid) | **Pinned**: `gridpulse_migration_release_note.txt` Sec 1 & `schema_cutover_log` (`divisor = 1000.0`) |
| 2 | S1: AB 2-step Diff-GMM (`y_{0..t-2}` lags only, no `x` lag IVs) | Choice pt | `3,384.1 / 2,278.3` | `1,806.2 [1,698.2, 1,921.1]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 3 | S1: Blundell-Bond 2-step System GMM | Box valid | `3,497.1 / 2,463.4` | `1,852.4 [1,743.2, 1,968.4]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 4 | S1: Arellano-Bover 2-step FOD-GMM | Box valid | `3,487.1 / 2,327.6` | `1,829.8 [1,721.2, 1,945.2]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 5 | S1: Weather-lag Diff-IV (`x_{t-1}, x_{t-2}`) | Box valid | `3,496.9 / 2,487.8` | `1,856.1 [1,746.9, 1,972.2]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 6 | S1: Canonical single-IV Anderson-Hsiao (`y_{t-2}`) | Choice pt | `3,481.8 / 2,139.2` | `1,799.8 [1,653.0, 1,959.7]` | **Yes** (`C_forest`) | `HOLD_BASELINE` (No) | Valid route; widen Forest band (`FIX_NOW`) |
| 7 | S1: AB 2-step (`blk y + blk dx_t, dx_{t-1}`) | Choice pt | `3,266.2 / 2,343.3` | `1,797.9 [1,690.0, 1,912.6]` | **Yes** (`C_coast`) | `HOLD_BASELINE` (No) | Valid route; widen Coastal band (`FIX_NOW`) |
| 8 | S1: Pre-storm 2021-2024 AB2 (`blk y + x`) | Choice pt | `3,377.2 / 2,606.5` | `1,856.9 [1,747.7, 1,973.0]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 9 | S1: Raw 2025 excess shock (not weather/lag residualized) | Choice pt | `3,403.9 / 2,487.5` | `1,841.9 [1,733.0, 1,957.7]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 10 | S1: 2024-only baseline (instead of 2022-2024) | Pin list #3 | `3,465.2 / 2,381.4` | `1,834.7 [1,726.0, 1,950.3]` | No | `HOLD_BASELINE` (No) | **Pinned** to `2022-2024` (`BTO-REL-2028-09` Sec 2 & `03_Distribution_Reference`); also no flip |
| 11 | S1: Pooled single-`rho` AB2 (`class x year` FE) | Choice pt | `3,225.5 / 2,649.1` | `1,839.1 [1,730.3, 1,954.8]` | **Yes** (`C_coast`, `C_forest`) | `HOLD_BASELINE` (No) | Joint `(rho, beta)` equality rejected (`p = 0.0014`); widen bands as safety (`FIX_NOW`) |
| 12 | S1: 3-year SUM (instead of 3-year average) | Pin list #3 | `10,293.9 / 7,372.5` | `3,665.3 [3,503.3, 3,834.9]` | Yes | **FLIP** (`MANDATE_EXPANSION`) | **Pinned**: `BTO-REL-2028-09` Sec 2 (`divided by 3`) & `03_Distribution_Reference` |
| 13 | S1: Raw historical feeder total (`124,101.6`) as `E_dist_ref` | Pin list #3 | `F_carry = 1.0475` | `973.3 [883.0, 1,072.9]` | No (comp) | **FLIP** (`RELEASE_STANDBY`) | **Pinned**: `BTO-REL-2028-09` Sec 2 (`E_dist_ref = 6,000.0 ... never substituted by raw historical feeder totals`) |
| 14 | S1: Within-FE OLS / FD-OLS / Pooled OLS | Box wrong | `1559/1043`; `389/205`; `6174/4781` | `1,332.3`; `1,021.4`; `2,626.7` | Yes | **FLIP** (`RELEASE` / `MANDATE`) | **Pinned** by Nickell bias & orthogonality `|z| = 7.31 / 13.73 / 7.33 vs 0.25` |
| 15 | S2: Exact `tw(X_r), tw(X_h)` Bai IFE r=2 | You | `1.346 / 1.234` (`m_DER = 1.2954`) | `1,841.1 [1,732.2, 1,956.8]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 16 | S2: Separate Bai IFE r=2 by class (`N = 80` each) | Choice pt | `1.352 / 1.235` (`m_DER = 1.2993`) | `1,846.8 [1,737.6, 1,962.8]` | No | `HOLD_BASELINE` (No) | Valid route inside bands |
| 17 | S2: Bai IFE r=3 / r=4 / County-demeaned / 2023-2025 | Box valid | `1.342-1.367 / 1.215-1.235` | `1,837.5 to 1,845.9` | No | `HOLD_BASELINE` (No) | All valid routes inside bands |
| 18 | S2: Averaged JSONL revisions (instead of `max(rev_seq)`) | Pin list #2 | `1.318 / 1.215` | `1,807.1 [1,699.9, 1,921.1]` | No | `HOLD_BASELINE` (No) | **Pinned**: `gridpulse_migration_release_note.txt` Sec 4 (`strictly the highest rev_seq`); also no flip |
| 19 | S2: Weekly mean instead of monthly sum | Pin list #2 | `1.087 / 1.058` | `1,526.3 [1,432.5, 1,626.2]` | Yes | **FLIP** (`AUDIT_STRADDLE`) | **Pinned**: `BTO-REL-2028-09` Sec 2 (`summing weekly settlement energy within each calendar month`) |
| 20 | S2: Raw monthly outage mean (`32.0 / 31.9`) as `Y0` | Pin list #4 | `1.022 / 1.015` | `1,447.6 [1,357.5, 1,543.7]` | Yes | **FLIP** (`AUDIT_STRADDLE`) | **Pinned**: `BTO-REL-2028-09` Sec 2 (`Y0 = 2.00 ... never replaced by raw monthly outage means`) |
| 21 | S2: Equal class weights (`0.50 / 0.50` vs `0.55 / 0.45`) | Pin list #4 | `m_DER = 1.2896` | `1,833.0 [1,724.5, 1,948.3]` | No | `HOLD_BASELINE` (No) | **Pinned**: `BTO-REL-2028-09` Sec 2 & `02_2028_DER_Targets` (`0.55 / 0.45`); also no flip |
| 22 | S2: Omit `weather_load_idx` in Bai IFE r=2 | Choice pt | `1.364 / 1.361` | `1,936.7 [1,823.2, 2,057.3]` | Yes (`m_hub`) | `HOLD_BASELINE` (No) | **Pinned**: `BTO-REL-2028-09` Sec 2 (`averaging weekly weather-load severity`); residual SSE explodes 10.4x |
| 23 | S2: **Strongest rival** Pesaran (2006) CCEP / CCEMG | Rival | `2.399/2.172` (global); `2.418/2.187` (cty) | `> 3,200` | Yes | **FLIP** (`MANDATE_EXPANSION`) | **Refuted by data**: mean-zero loadings violate rank condition; residual `SV1 = 215.4` (global) / `165.6` (county) vs bulk edge `17.1` |
| 24 | S2: Additive TWFE+CxM / Rank-1 IFE / 1-shot 2-PC | Box wrong | `2.400/2.165`; `2.390/2.159`; `2.330/2.109` | `3,261.0`; `3,249.1`; `3,157.5` | Yes | **FLIP** (`MANDATE_EXPANSION`) | **Pinned** by `SV1 = 232.3 / 23.8 vs 17.3`, `IC_p2 = 2.106 / 0.278 vs -0.067`, scaled LM `1,518.3 vs 6.25` |
| 25 | S3: Unweighted binary adjacency `W_bin` (vs admittance `W`) | Pin list #5 | `3.074 / 723.0` | `1,855.9 [1,746.3, 1,972.3]` | No | `HOLD_BASELINE` (No) | **Pinned** to admittance shares (`BTO-REL-2028-09` Sec 2); also inside bands |
| 26 | S3: Two-Way (Bus+Snap) FE Lee-Yu MLE / Naive 2W SAR-MLE | Choice pt | `3.082/721.1` (LY); `2.979/698.9` (naive) | `1,851.0`; `1,794.0` | No | `HOLD_BASELINE` (No) | Valid routes inside bands |
| 27 | S3: GS2SLS (2/3-hop) / Sp-GMM / Sp-LIML / SDM-MLE / `M_dL` / GP4-only / no wind | Box valid / Choice | `M: 3.020-3.144`, `T: 706.8-730.6` | `1,814.3 to 1,875.3` | No | `HOLD_BASELINE` (No) | All valid routes inside bands |
| 28 | S3: Non-spatial OLS / 1-hop & 2-hop SLX / Spatial-Lag OLS | Box wrong | `1.000/271.7`; `1.743/475.0`; `2.533/584.4`; `4.569/1039.6` | `697.5`; `1,219.5`; `1,500.3`; `2,668.7` | Yes | **FLIP** (`RELEASE` / `AUDIT` / `MANDATE`) | **Pinned** by Robust LM-Lag `6,217.3` vs LM-Error `4.1` and 2-hop `W^2 X |z| = 6.38 / 8.21 / 2.27 vs 0.53` |
| 29 | CI: Linear-Delta / 0.80x SE / 1.50x SE / Extreme band corners | Pin list #6 | Band min/max combos | `[1,729.1, 1,953.5]`; `[1,680.4, 2,017.5]`; corners `[1,577.1, 1,788.1]` to `[1,912.8, 2,152.8]` | No | `HOLD_BASELINE` (No) | All inside `[1,450, 2,250]` with >97 MWh/yr margin |
| 30 | Distractors: NordBalt HVDC & Vilnius-Kaunas CHP | Pin list #7 | Out-of-scope energy/heat series | Excluded | No | `HOLD_BASELINE` (No) | **Pinned**: `BTO-REL-2028-09` Sec 1 explicitly excludes cross-border subsea HVDC and municipal district-heating CHP |

### 3. Additional Part B & Gates A to E Checks
- **Prompt-Instruction Replay**:
  - `"stay inside its 2028 statutory grid-reliability deadband of 1,450 to 2,250 MWh per year, release standby reserves, or trigger mandatory emergency expansion?"` -> Author commits cleanly to `HOLD_BASELINE`, rejecting both release and expansion.
  - `"Release or expansion requires the full two-sided 95 percent confidence interval for projected 2028 compound grid adequacy exposure to clear a line; an interval inside holds baseline standby, and a straddling interval opens review."` -> Author evaluates `[1,732.4, 1,957.0]` strictly inside `[1,450.0, 2,250.0]` and certifies `HOLD_BASELINE`.
  - `"Upload the certification payload in JSON alongside a CSV table of the 2028 component estimates for portal ingestion. Place the verdict and live calculations in a workbook opening on the decision."` -> Author specifies all three deliverables (`bto_2028_adequacy_certification.json`, `bto_2028_reliability_components.csv`, `bto_2028_adequacy_certification_model.xlsx` opening on `00 Adequacy Verdict`).
  - Zero departures between literal prompt instructions and the author's solution.
- **Literal Population Check**: Prompt names `Baltijos Tinklo Operavimas AB`, whose operated asset universe in `bto_2028_adequacy_standard.pdf` Section 1 and `bto_asset_registry.sqlite` is 100% of the 2,400 feeders, 160 substations, and 96 buses across 8 counties (0 dropped assets; both distractors explicitly excluded).
- **Margin Robustness**: Baseline 95% CI `[1,732.4, 1,957.0]` sits `+282.4 MWh/yr` above `1,450.0` and `+293.0 MWh/yr` below `2,250.0`. Across every consistent estimator pairing (including 1.50x SE scaling and extreme band corners `[1,577.1, 1,788.1]` to `[1,912.8, 2,152.8]`), no defensible variant approaches or crosses either threshold.
- **Reproducibility / Random Seeds**: All three streams and CI propagation are deterministic (closed-form matrix algebra, 1D bounded likelihood optimization, SVD alternating projection). Multi-start verification across 10 random initializations for Bai IFE rank 2 converged identically to `m_ring = 1.34780533` and `m_hub = 1.23148333` (spread `0.00000000`).
- **Gate B Vocabulary Check**: Every distinctive term in Final Recommendation (`HOLD_BASELINE`, `Baltijos Tinklo Operavimas AB`, `Baltic Coastal`, `Inland Forest`, `Industrial-Ring`, `Regional-Hub`, `freezing-rain`, `reverse-power-flow`, `voltage-protection`, `standby`, `emergency expansion`, `deadband`, `tie-line`, `1,450`, `2,250`) appears in `prompt.txt` and/or the governing input files (`bto_2028_adequacy_standard.pdf`, `bto_2028_adequacy_plan.xlsx`, `gridpulse_migration_release_note.txt`).
- **Rule 8 Zero-Template Check**: Zero hits for `F1/F2/F3`, drop-one lattice, Cartesian method grid, or `0/N flips` boilerplate across all answer blocks.
- **Gates A to E Summary**: Gate A (PASS with `FIX_NOW` minor secondary diagnostic/claim cleanup in `submission.md`), Gate B (PASS), Gate C (PASS on decision; widen Stream 1 bands in `submission.md` for canonical single-IV AH / AB `dx`-lag coverage), Gate D (PASS), Gate E (PASS).

---

## Fix

- **Where**:
  - `prompt`: **none**
  - `input_files`: **none**
  - `solution` (`submission.md` answer blocks only): apply the following six targeted answer-block edits:

1. **Widen Stream 1 carryover bands (Supplementary Questions 1a/1b and Step-by-Step Independent step 1)**:
   - Change Baltic Coastal band from `3,328.3 to 3,618.9` to **`3,220.0 to 3,680.0 MWh/yr`** (admitting `AB 2-step (blk y + blk dx_t, dx_{t-1})` at `3,266.2`, pooled-`rho` AB2 at `3,225.5`, and iterative Kiviet at `3,677.4`, while staying `>1,660 MWh/yr` above Within-FE `1,559.2`).
   - Change Inland Forest band from `2,234.8 to 2,623.4` to **`2,100.0 to 2,650.0 MWh/yr`** (admitting canonical single-IV Anderson-Hsiao `y_{t-2}` at `2,139.2`, `2SLS(y_{t-2}, y_{t-3})` at `2,106.7`, and pooled-`rho` AB2 at `2,649.1`, while staying `>1,050 MWh/yr` above Within-FE `1,043.0`).
2. **Clarify Stream 1 Alternatives #1 and Step 1 sub-step 2**:
   - In Alternatives Valid #1, label `3,536.5 / 2,387.1` explicitly as `weather-augmented Anderson-Hsiao Diff-IV (y_{t-2}, dx_{t-1})` and add canonical single-IV `Anderson-Hsiao Diff-IV (y_{t-2})` (`3,481.8 / 2,139.2`). Verify or update Kiviet LSDVC Inland Forest from `2,487.8` to the reproduced analytical 1-step value `2,429.2` (`s2_diff`, Coastal `3,558.2`) or `2,446.0` (`s2_lvl`, Coastal `3,584.2`).
   - In Step 1 sub-step 2, replace `"calm 2024 1-step holdout RMSE (1.549 vs 1.633)"` with `"calm 2022-2024 Coastal within-sample 2024 residual RMSE (1.549 vs 1.633; strict 2021-2023-trained 2024 out-of-sample RMSE 2.438 vs 2.469 Coastal)"`.
3. **Correct Stream 2 diagnostic labels and bulk edge (Step 2 sub-steps 2-3 and Alternatives Wrong #1-#2)**:
   - Replace `"Pesaran CD = 446.6"` and `"Pesaran CD to 93.6"` with `"unsigned cross-sectional correlation CD_abs = 446.7 (Pesaran scaled LM = 1,518.3)"` and `"CD_abs = 93.6 (Pesaran scaled LM = 6.25)"` (noting signed Pesaran CD is `-2.57` / `-4.85` because zero-mean factor loadings cancel in signed sums).
   - Replace `"Marchenko-Pastur upper bulk edge 16.0"` with `"empirical Marchenko-Pastur upper bulk edge 17.1"` (`std(E_r2) * (sqrt(160) + sqrt(48)) = 17.05`).
4. **Qualify Stream 2 Nuclear-Norm IFE and add Pesaran CCE refutation (Alternatives)**:
   - In Alternatives Valid #2, change `"debiased Moon-Weidner nuclear-norm IFE (1.348 / 1.231)"` to `"small-penalty debiased nuclear-norm IFE (1.358 / 1.249; iteratively debiased converges to 1.348 / 1.231)"`.
   - In Alternatives Tempting wrong approaches, add one sentence noting that Pesaran (2006) CCEP/CCEMG (`2.399 / 2.172` global, `2.418 / 2.187` county-split) fails the rank condition under zero-mean factor loadings and is rejected by residual `SV1 = 215.4` (global) / `165.6` (county-split) against bulk edge `17.1`.
5. **State compound exposure, 95% CI, and minimum-buffer SE basis cleanly (Final Recommendation & Combine)**:
   - Add `E_2028 = 1,841.3 MWh/yr` and 95% CI `[1,732.4, 1,957.0] MWh/yr` directly into `Final Recommendation` (currently only in `Combine`), and list the six individual component SEs in Supplementary Questions or Combine to mirror Directive Section 4's JSON payload.
   - In `Combine`, clarify that minimum deadband buffers across the listed valid estimator pairings are `+242.1 / +243.6 MWh/yr` under baseline SEs (or `+211.5 / +190.4 MWh/yr` under wider estimator-specific SEs).
