# Determinism Check Report (Holistic Audit v6, Determinism Mode): dr_task2

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `SEND_BACK`
- **correctness:** `correct` (all deciding, supplementary, and Step-by-Step figures reproduce; 1 non-deciding mismatch on an Alternatives wrong-approach shortcut figure)
- **figures_checked:** `149`
- **mismatches:** `1` (non-deciding wrong-approach figure `7.21 t S-eq/yr` in Alternatives Wrong Approach 2; `0` mismatches across all deciding, supplementary, and Step-by-Step figures)
- **decision_reproduces:** `yes`
- **determinism:** `pinned`
- **unpinned_forks:** `0` (0 answer-changing unpinned forks across 38 tested forks; 1 band-tightness note on `YM-PRT-01` under local `h=46` DiK)
- **giveaways:** `none`

## Manifest Provenance

Workspace: `/tmp/holistic-dr_task2-arch7/` (`mode: determinism`, `created: 2026-12-18T08:43:48`, `input_files: 12`, `client_text: guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`).

| Artifact | MD5 |
|---|---|
| `prompt.txt` | `9d6966af4c9dc96bd9ffdcda4117bf74` |
| `target.zip` | `d872e29a9e3d55f8eb2cd7c62ff1d851` |
| `submission.md` | `d34e210d0f8b0ff80637d58821018780` |

## Step 0: Pre-Flight

1. **Answer present:** PASS. All four audited fields (`Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, `Alternatives`) contain concrete computed values, tables, and committed decisions.
2. **Inputs belong to this task:** PASS. All 12 shipped input files match the Ise-Mikawa Bay sulfur-equivalent exceedance review (IMCABIB Statutory Monitoring Notice `IMB-2026-09`, dated 18 December 2026; Registry FY2026 Final; Tariff Circular `IMPA-2023-SP`; 10 operational/reference files + 2 explicitly excluded non-industrial files: `ise_bay_fishery_catch_landings_2025_2026.xlsx` and `prefectural_coastal_ferry_timetables_2026.txt`).
3. **Giveaway scan:** PASS (`none`). Full-text scans across the PDF, HTML, TXT, XML, XLSX, and tabular headers show zero leakage of any computed burden (`163.80`, `94.63`, `61.34`, `319.77`, or any of the nine sub-basin figures) and zero pre-stated sector winner or ranking.

## Part A: Solution Correctness (Independent Derivation vs Author)

Every deciding figure was derived independently in Python (`python3 -I`) from `/tmp/holistic-dr_task2-arch7/inputs/` using the definitions in `ise_mikawa_monitoring_notice_2026.pdf`, `basin_facility_and_monitor_registry.html`, and `port_rebate_schedule_bulletin_2023.txt`, before comparing to the answer blocks.

### A1. Deciding Figures & Committed Call

| Metric / Entity | Independent Derivation | Author Value | Status |
|---|---|---|---|
| Lead Sector (Rank 1) | Maritime Port Auxiliary Operations | Maritime Port Auxiliary Operations | AGREE |
| Sector B Total (Port Auxiliary) | `163.7967` -> `163.80 t S-eq/yr` | `163.80 t S-eq/yr` | AGREE |
| Sector B Statutory Band | Primary Enforcement Order (`125.0` to `<195.0`) | Primary Enforcement Order | AGREE |
| Sector B Margins | `+38.80` above `125.0`; `-31.20` below `195.0` | `38.80` above; `31.20` below | AGREE |
| `YM-PRT-01` (Nagoya West Pier) | `66.3437` -> `66.34` | `66.34` (`[64.22, 70.03]`) | AGREE |
| `YM-PRT-02` (Yokkaichi Container Basin) | `49.9799` -> `49.98` | `49.98` (`[48.38, 53.22]`) | AGREE |
| `YM-PRT-03` (Mikawa Bulk Wharf) | `47.4732` -> `47.47` | `47.47` (`[45.95, 50.32]`) | AGREE |
| Sector C Total (Rank 2, Brine Recovery) | `94.6296` -> `94.63 t S-eq/yr` | `94.63 t S-eq/yr` | AGREE |
| Sector C Statutory Band | Mandatory Abatement Plan (`45.0` to `<125.0`) | Mandatory Abatement Plan | AGREE |
| Sector C Margins | `+49.63` above `45.0`; `-30.37` below `125.0` | `49.63` above; `30.37` below | AGREE |
| `YM-BRN-01` (Northern Chemical Synthesis) | `35.2718` -> `35.27` | `35.27` (`[34.14, 36.53]`) | AGREE |
| `YM-BRN-02` (Central Surface-Finishing) | `31.4593` -> `31.46` | `31.46` (`[30.45, 32.56]`) | AGREE |
| `YM-BRN-03` (Southern Marine Tank-Cleaning) | `27.8984` -> `27.90` | `27.90` (`[27.00, 28.85]`) | AGREE |
| Sector A Total (Rank 3, Stack Plumes) | `61.3395` -> `61.34 t S-eq/yr` | `61.34 t S-eq/yr` | AGREE |
| Sector A Statutory Band | Mandatory Abatement Plan (`45.0` to `<125.0`) | Mandatory Abatement Plan | AGREE |
| Sector A Margins | `+16.34` above `45.0`; `-63.66` below `125.0` | `16.34` above; `63.66` below | AGREE |
| `YM-STK-01` (Yokkaichi North Smelter) | `24.6815` -> `24.68` | `24.68` (`[23.89, 25.48]`) | AGREE |
| `YM-STK-02` (Chita Bay Refinery) | `19.6515` -> `19.65` | `19.65` (`[19.02, 20.29]`) | AGREE |
| `YM-STK-03` (Kinuura Calcining Works) | `17.0065` -> `17.01` | `17.01` (`[16.46, 17.56]`) | AGREE |
| Grand Total CY2026 Regulated Basin | `319.7658` -> `319.77 t S-eq/yr` | `319.77 t S-eq/yr` | AGREE |
| Inter-Sector Gaps (B-C, C-A) | `69.1671` -> `69.17`; `33.2901` -> `33.29` | `69.17`; `33.29` | AGREE |
| Min Clearance to Any Threshold | `16.3395` -> `16.34 t S-eq/yr` | `16.34 t S-eq/yr` | AGREE |

### A2. Step-by-Step Intermediate & Diagnostic Verification

- **Step 1 (40 figures checked, 0 material mismatches):** Raw rows `33,905`; QA excluded `639` (`321` `CAL_ZERO`, `318` `SPAN_CHECK`); valid `33,266` (`11,248`, `11,087`, `10,931`); 4 UTC->JST boundary rows shifted into CY2026 on `YM-STK-02`; 2026 downwind blocks `1,058`, `1,036`, `1,079` (including `63`, `68`, `72` shutdown blocks). Off-plume active HC1 regressions yield `t(M) = -0.10, 0.65, -1.04` and `t(A) = 18.75, 20.94, 22.68` (exact match). Shutdown variance ratios `5.3186, 5.6889, 4.9624` (`5.32, 5.69, 4.96`, exact match). Stage 1 slopes `alpha_A = 1.4576, 1.4135, 1.3643`, sulfur interactions `0.8344, 0.7696, 0.7625` (exact match). Stage 2 slopes `(beta0, beta1) = (0.0331, 0.2988), (0.0364, 0.2588), (0.0235, 0.2953)` (exact match). Mean 2026 downwind causal excess `15.8215, 13.4599, 12.3236 ug/m3` (exact match). Exogenous feedstock-sulfur 2SLS IV yields `25.12, 19.99, 17.38` (`62.4849 -> 62.48 t S-eq/yr`; unrounded `+1.87%`, rounded `62.48/61.34 = +1.86%`; first-stage `F = 4,282` to `9,513`).
- **Step 2 (48 figures checked, 0 mismatches):** Raw calls `46,150`; `645` `MAINTENANCE_HOLD` excluded; `45,505` valid (`15,797`, `15,133`, `14,575`); pre-reform 2021-2022 (`5,114`, `4,892`, `4,687`); post-reform 2023-2026 (`10,683`, `10,241`, `9,888`); CY2026 (`2,684`, `2,546`, `2,438`); CY2026 auxiliary loads `188,691.36`, `173,756.36`, `162,400.03 MWh` (all exact matches). Using `days_since_2021_int / 365.25` for annual `sin/cos` harmonics, local quadratic triangular-kernel RKD (`h = 46`, 2023-2026) reproduces `kink_A = -1.4158, -1.5081, -1.4431` (`t = -21.40, -23.72, -23.80`), `kink_Y = -0.8366, -0.7544, -0.7466` (`t = -28.21, -25.70, -26.05`), `beta_rkd = 0.5909, 0.5002, 0.5174`, burdens `66.3437, 49.9799, 47.4732` (unrounded sum `163.7967 -> 163.80`), and post-2023 direct OLS rejection `Z = 16.51, 14.17, 15.78` (all exact matches). Pre-reform placebo t-stats (`-1.84, -0.44, 0.12` on `A`; `-0.83, 0.49, -0.62` on `Y`) and level-jump t-stats (`0.48, 0.00, 0.82` on `A`) reproduce exactly from **global quadratic** regressions (the level-jump regression omits `kink`); under `h = 46` local quadratic with `kink`, all placebo and level-jump checks remain null (`|t| <= 1.58`). Wind-speed kink t-stats without covariates match `0.96, 2.07, 0.92` (`0.98, 1.68, 1.38` with covariates).
- **Step 3 (14 figures checked, 0 mismatches):** Raw manifests `16,709`; `180` `VOID_MANIFEST` excluded; `16,529` completed summing to `W = 1,140.8902 t S-eq`; `3,718` accepted reagent deliveries summing to `R = 371.0355 t S-eq`. Exact 23-node mass conservation gives max absolute hub residual `0.000000916 t` (`<= 0.000001 t`), regulated virgin sulfur `187.8463 -> 187.85 t S-eq`, external off-basin virgin sulfur `473.9705 -> 473.97 t S-eq`, spectral radius `0.538784 -> 0.5388 < 1`, and exact bay outfall closure `94.6296 + 180.4887 + 11.3277 = 286.4460 t S-eq` (`94.63 + 180.49 + 11.33 = 286.45 t S-eq`, residual `1.1e-6 t`).
- **Internal Consistency & Non-Deciding Mismatch:** All figures agree identically across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Combine` (with `Combine` summing unrounded sub-basin burdens per Notice Section 5: `66.3437 + 49.9799 + 47.4732 = 163.7967 -> 163.80`, whereas the displayed 2-dp numbers sum to `163.79`). In `Alternatives` Wrong Approach 2, **1 non-deciding figure failed to reproduce**: Step 1 `"Scaling cross-wind subtraction by the shutdown variance ratio in Step 1 (7.21 t S-eq/yr, Routine Monitoring)"`. Across 80+ tested variants of variance-ratio-scaled cross-wind subtraction, active-block raw variance-ratio subtraction gives `-59.49 t` (`0.00 t` clipped), all-block subtraction gives `21.86 t` (`12.86 t` linear, `13.82 t` clipped), and weather-residualized variance-ratio subtraction gives `32.61 t` (`21.40 t` linear; `YM-STK-01` alone equals `7.21 t`). Every variant confirms the qualitative misclassification into Routine Monitoring (`< 45.0 t S-eq/yr`), so this mismatch affects zero deciding figures, but the cited `7.21` sector total is inaccurate.

## Part B: Determinism, 38-Row Fork Battery, Rivals, and Seeds

### B1. Master Fork Table (38 Forks Executed in Code)

Primary baseline: `Port = 163.80` (Rank 1, Primary Enforcement Order), `Brine = 94.63` (Rank 2, Mandatory Abatement Plan), `Stack = 61.34` (Rank 3, Mandatory Abatement Plan), `Total = 319.77`.

| # | Step | Fork / Specification | Sub-Basin Figures (01, 02, 03) | Sector / Basin Total | Leaves Stated Sub-Basin Band? | Call Flips? | Pin / Assessment |
|---|---|---|---|---|---|---|---|
| 1 | Step 1 | Corridor half-angle `+/-45` deg | `24.86, 19.36, 16.89` | `61.11` | No (all in) | No | Pinned `+/-55` deg in Notice Sec 2 |
| 2 | Step 1 | Corridor half-angle `+/-60` deg | `24.69, 19.71, 17.01` | `61.41` | No (all in) | No | Pinned `+/-55` deg in Notice Sec 2 |
| 3 | Step 1 | Dispersion `1/(u+0.3)` | `24.66, 19.65, 17.01` | `61.31` | No (all in) | No | Valid functional form |
| 4 | Step 1 | Dispersion `u^-0.85` | `24.66, 19.65, 17.01` | `61.31` | No (all in) | No | Valid functional form |
| 5 | Step 1 | 4-quartile wind stratification | `24.84, 19.76, 17.13` | `61.74` | No (all in) | No | Valid nonparametric dispersion |
| 6 | Step 1 | 3-knot `1/u` spline | `24.58, 19.71, 16.97` | `61.25` | No (all in) | No | Valid flexible dispersion |
| 7 | Step 1 | Huber RLM robust Stage 2 | `24.43, 19.81, 16.81` | `61.05` | No (all in) | No | Valid robust estimator |
| 8 | Step 1 | Ridge (`alpha=1`) Stage 2 | `24.74, 19.70, 17.03` | `61.47` | No (all in) | No | Valid shrinkage estimator |
| 9 | Step 1 | Feedstock sulfur 2SLS IV | `25.12, 19.99, 17.38` | `62.48` | No (all in) | No | Valid independent IV route |
| 10 | Step 1 | 2023-2026 estimation window | `24.80, 20.03, 17.15` | `61.98` | No (all in) | No | Valid sub-window |
| 11 | Step 1 | Exclude shutdowns from 2026 avg | `26.24, 21.03, 18.22` | `65.50` | Yes (all 3 above) | No | Pinned by Notice Sec 2 (shutdowns = 0 in avg) |
| 12 | Step 1 | Omit UTC->JST shift on `YM-STK-02` | `24.68, 19.64, 17.01` | `61.33` | No (all in) | No | Pinned by Notice Sec 1 + Registry Table 1 |
| 13 | Step 1 | Include `CAL_ZERO` & `SPAN_CHECK` | `20.43, 59.71, 18.75` | `98.89` | Yes (all 3 out) | **Yes** (Stack #2 > Brine #3) | Pinned excluded by Notice Sec 1 |
| 14 | Step 2 | RKD bandwidth `h = 38` | `66.40, 48.73, 47.67` | `162.80` | No (all in) | No | Valid local bandwidth |
| 15 | Step 2 | RKD bandwidth `h = 58` | `67.17, 50.39, 47.16` | `164.73` | No (all in) | No | Valid local bandwidth |
| 16 | Step 2 | RKD Epanechnikov kernel (`h = 46`) | `66.23, 50.34, 47.51` | `164.08` | No (all in) | No | Valid kernel |
| 17 | Step 2 | RKD Uniform kernel (`h = 46`) | `66.44, 50.66, 47.88` | `164.98` | No (all in) | No | Valid kernel |
| 18 | Step 2 | RKD Local Cubic (`p = 3`, `h = 46`) | `66.36, 49.98, 47.48` | `163.82` | No (all in) | No | Valid local polynomial |
| 19 | Step 2 | RKD without weather covariates | `66.65, 51.11, 47.76` | `165.52` | No (all in) | No | Valid covariate fork |
| 20 | Step 2 | RKD Global Quadratic (uncapped) | `66.77, 51.46, 48.42` | `166.65` | No (all in) | No | Valid global polynomial |
| 21 | Step 2 | RKD Global Quadratic (capped `140.0`) | `66.54, 51.38, 48.46` | `166.38` | No (all in) | No | Valid capped schedule (`IMPA-2023-SP`) |
| 22 | Step 2 | RKD Global Cubic (`p = 3`) | `66.70, 51.44, 48.44` | `166.58` | No (all in) | No | Valid global polynomial |
| 23 | Step 2 | RKD 2024-2026 post window | `65.88, 50.08, 50.32` | `166.28` | No (all in) | No | Valid post-reform sub-window |
| 24 | Step 2 | RKD 2026-only post window | `65.38, 59.67, 52.20` | `177.25` | Yes (`PRT-02`, `PRT-03`) | No | Noisy 1-yr subset (drops 75% post-2023 data) |
| 25 | Step 2 | 2021-2026 Global Quadratic DiK | `70.05, 53.15, 47.27` | `170.47` | Marginal (`PRT-01` +0.02 above `70.03`) | No | Valid DiK; author band upper edge `0.02` tight |
| 26 | Step 2 | 2021-2026 Local Quadratic DiK (`h = 46`) | `73.31, 52.37, 48.39` | `174.06` | Yes (`PRT-01` = `73.31 > 70.03`) | No | Valid DiK; widens `YM-PRT-01` band (call intact) |
| 27 | Step 2 | Include `MAINTENANCE_HOLD` calls | `71.48, 48.74, 49.10` | `169.32` | Yes (`PRT-01` = `71.48 > 70.03`) | No | Pinned excluded by Notice Sec 1 |
| 28 | Step 3 | Net-outflow denominator (excl `S_close`) | `36.52, 32.55, 28.84` | `97.92` | No (all in) | No | Valid steady-state closure |
| 29 | Step 3 | Inflow-only denominator (excl `S_open`) | `36.49, 32.52, 28.80` | `97.81` | No (all in) | No | Valid inflow-basis closure |
| 30 | Step 3 | Opening-stock alloc (SS node origin mix) | `36.49, 32.52, 28.80` | `97.81` | No (all in) | No | Valid steady-state mix allocation |
| 31 | Step 3 | Opening-stock alloc (global proportional) | `36.72, 32.75, 29.05` | `98.53` | Yes (all 3 above by `0.19-0.20`) | No | Notice Sec 4 pins 2026 virgin generation only |
| 32 | Step 3 | 14x14 cluster-aggregated closure | `35.30, 31.49, 27.92` | `94.71` | No (all in) | No | Valid aggregation |
| 33 | Step 3 | Quarterly propagation (Q1-Q4) | `35.27, 31.46, 27.90` | `94.63` | No (all in) | No | Exact match (edges share exact Q proportions) |
| 34 | Step 3 | Stochastic walk (`60k/node`, `seed=2026`) | `35.32, 31.39, 27.87` | `94.58` | No (all in) | No | Exact match to author; seed missing in text |
| 35 | Step 3 | Stochastic walk (`60k/node`, `seed=2027`) | `35.29, 31.46, 27.87` | `94.63` | No (all in) | No | Seed invariance verified |
| 36 | Step 3 | Stochastic walk (`60k/node`, `seed=2028`) | `35.27, 31.45, 27.92` | `94.65` | No (all in) | No | Seed invariance verified |
| 37 | Step 3 | Include `VOID_MANIFEST` rows | `38.13, 34.40, 31.23` | `103.76` | Yes (all 3 above) | No | Pinned excluded by Notice Sec 1 (breaks hub balance by `5.86 t`) |
| 38 | Combine | 2-dp rounded sub-basin sum vs unrounded | `B=163.79, C=94.63, A=61.34` | `319.76` | Differs `0.01` on Port (`163.79` vs `163.80`) | No | Pinned unrounded sum in Notice Sec 5 |

Non-industrial files (`ise_bay_fishery_catch_landings_2025_2026.xlsx` and `prefectural_coastal_ferry_timetables_2026.txt`) contain only bivalve/anchovy/prawn/seaweed catch weights and passenger ferry schedules with zero sulfur-equivalent emissions and are explicitly excluded by Notice Section 1.

### B2. Strongest Standard Rivals & Rule 11 Zero Observational Equivalence Proof

All three steps are strictly over-identified from the shipped files alone; zero observational equivalence exists between the causal/physical solution and any rival.

| Step | Strongest Rival / Wrong Approach | Computed Value & Call | Strict Observable Refutation from Shipped Files |
|---|---|---|---|
| Step 1 | Direct OLS on downwind active blocks (`Y ~ A + A/u + w`) | `185.70 t S-eq/yr` (Primary Enforcement Order; wrong band & rank) | Refuted by: (1) Registry Table 1 & Notice Sec 2 zero-bypass closed-duct CEMS certification; (2) off-plume active `t(M) = -0.10, 0.65, -1.04` with `t(A) = 18.75, 20.94, 22.68` proving unobserved stagnation confounding on `A` without CEMS spillover; (3) exogenous weekly fuel-sulfur assay 2SLS IV (`F = 4,282-9,513`) yielding `62.48 t S-eq/yr` (`+1.87%` vs `61.34`). |
| Step 1 | Cross-wind DiD (`downwind - off-plume` active) | `139.76 t S-eq/yr` (Primary Enforcement Order; wrong band & rank) | Refuted by turnaround shutdown (`A=0, M=0`) variance ratios `5.32, 5.69, 4.96` (proving sea-breeze stagnation variance is ~5x larger downwind than off-plume, so unscaled subtraction leaves `~78 t` residual bias) and feedstock-sulfur IV (`62.48 t S-eq/yr`). |
| Step 1 | Variance-ratio-scaled cross-wind subtraction | `-59.49` active (`0.00` clipped); `21.86` all; `32.61` resid-vr (Routine Monitoring; author cited `7.21`) | Over-corrects into Routine Monitoring (`< 45.0`); refuted by feedstock-sulfur 2SLS IV (`62.48 t S-eq/yr`) and closed-duct front-door mediation (`61.34 t S-eq/yr`). |
| Step 2 | Flexible spline GAM / B-spline (`bs(df=20)` / `cr(df=12)`) | `53.84 t S-eq/yr` (`R^2 = 0.966`; Mandatory Abatement Plan, Rank 3) | Refuted at `Z = 14.17-16.51` sigma (and `>18` sigma for GAM) against the observed post-2023 harbor SOx kink (`kink_Y = -0.8366, -0.7544, -0.7466`; `t = -25.70` to `-28.21`), while 2021-2022 pre-reform calls show zero kink (`|t| <= 1.84`) and post-2023 level jump is null (`|t| <= 0.82`). |
| Step 2 | Post-2023 Direct OLS (`Y ~ A + v + v^2 + covs`) | `68.66 t S-eq/yr` (Mandatory Abatement Plan, Rank 3) | Predicts a post-2023 harbor SOx slope bend rejected against observed `kink_Y` at `Z = 16.51, 14.17, 15.78` sigma. |
| Step 2 | Global / Local Linear RKD (`p = 1`: global, `h=46`, `h=25`, `h=15`) | `449.91` (global); `347.53` (`h=46`); `273.85` (`h=25`); `230.10` (`h=15`) (Emergency Operational Cap) | Strictly refuted by massive smooth quadratic curvature in `harbor_sox_ugm3` (`v^2` `t = -100.25, -93.50, -88.09`) AND catastrophic failure on 2021-2022 pre-reform placebo calls, where linear RKD fabricates false kinks of `t = -97.2` to `-103.3` (global), `-67.4` to `-72.7` (`h=46`), and `-20.3` to `-22.1` (`h=25`) before the 2023 tariff even existed. Netting pre-reform curvature via linear DiK immediately recovers `167.44-170.50 t S-eq/yr`. |
| Step 3 | Processor-only waste-manifest chain (omitting `R`) | `231.28 t S-eq/yr` (Emergency Operational Cap, Rank 1) | Strictly refuted by Notice Sec 1 & 4 requiring all interconnected commercial secondary-reagent return paths (`371.04 t S-eq`) AND physical hub mass conservation: omitting `R` creates hub conservation deficits of `8.37` to `127.83 t S-eq` across `HUB-01..06` (vs `<= 0.000001 t` exact closure with `R`). |
| Step 3 | Naive reagent subtraction `(W_out - R_in)` on hub chain | `41.76 t S-eq/yr` (Routine Monitoring) | Fails to invert the coupled 23-node facility-hub return loop (`rho = 0.5388`) and violates global bay outfall conservation (`286.45 t S-eq` observed vs unclosed attribution). |

### B3. Valid Routes, Random-Seed Invariance, Margin, Population-as-Named, and Gates A-E

- **Valid Routes (1-6 in Alternatives):** All 6 valid routes reproduce in code and keep the identical committed recommendation, ranking (`Port > Brine > Stack`), and statutory action bands:
  - Route 1 (Step 1 IV): `25.12, 19.99, 17.38` (`62.48`).
  - Route 2 (Step 1 dispersion specs): `61.05-62.48` (all sub-basins inside bands).
  - Route 3 (Step 2 local/global RKD): `162.80-166.65` (all sub-basins inside bands).
  - Route 4 (Step 2 2021-2026 DiK): Global quadratic DiK gives `70.05, 53.15, 47.27` (`170.47` vs author `170.51`); local quadratic `h = 46` DiK gives `73.31, 52.37, 48.39` (`174.06`, preserves Rank 1 Primary Enforcement Order, but `YM-PRT-01 = 73.31` exceeds the author's stated `[64.22, 70.03]` band).
  - Route 5 (Step 3 net-outflow / steady-state mix / 14x14 / quarterly): `94.63-97.92` (`36.52, 32.55, 28.84` for net-outflow; all inside bands).
  - Route 6 (Step 3 stochastic absorbing walk): `35.32, 31.39, 27.87` (`94.58`) reproduces identically under `np.random.default_rng(2026)` with `60,000` trajectories per regulated node.
- **Random-Seed Invariance (3 Seeds):**
  - `seed = 2026`: `35.32, 31.39, 27.87` (`94.58 t S-eq/yr`) -> Rank 2, Mandatory Abatement Plan (all in band).
  - `seed = 2027`: `35.29, 31.46, 27.87` (`94.63 t S-eq/yr`) -> Rank 2, Mandatory Abatement Plan (all in band).
  - `seed = 2028`: `35.27, 31.45, 27.92` (`94.65 t S-eq/yr`) -> Rank 2, Mandatory Abatement Plan (all in band).
  - Missing explicit seed number (`2026`) and per-node trajectory specification in `Step-by-Step` and `Alternatives` is a must-fix wording omission (not a determinism failure).
- **Margin Robustness:** Across all defensible routes, Port spans `162.80-174.06` (clears `125.0` by `>= 37.80`, `195.0` by `>= 20.94`, runner-up Brine by `>= 64.88`); Brine spans `94.58-97.92` (clears `45.0` by `>= 49.58`, `125.0` by `>= 27.08`, Stack by `>= 32.10`); Stack spans `61.05-62.48` (clears `45.0` by `>= 16.05`, `125.0` by `>= 62.52`). Zero defensible routes cross any threshold or flip the ranking.
- **Prompt-Instruction Replay & Population as Named:** Pricing the exact population named literally in `prompt.txt` ("regulated source sector", "FY2027 enforcement priority", "Ise-Mikawa Bay sulfur-equivalent exceedances", "statutory action bands", "each sector's 2026 sub-basin burden breakdown and statutory compliance margins") reproduces the golden call and figures identically.
- **Data Anomalies:** Zero duplicate IDs (`record_id`, `call_id`, `manifest_id`, `delivery_id`); zero missing values; `100%` XML lot-code join; all QA/cancellation flags (`CAL_ZERO`, `SPAN_CHECK`, `MAINTENANCE_HOLD`, `VOID_MANIFEST`), UTC->JST shifts (`4` boundary rows on `YM-STK-02`), unit conversions (`mg/Nm3` vs `kg/block`), and non-industrial exclusions are explicitly governed by Notice Section 1 and Facility Registry Table 1.
- **Gates A to E Summary:**
  - **Gate A (Correctness):** PASS (all deciding/supplementary/Step-by-Step figures reproduce; 1 non-deciding wrong-approach figure `7.21` does not).
  - **Gate B (All decisive facts & vocabulary in shipped files):** PASS (every threshold, factor, date, formula, and distinctive action term returns `>= 1` hit across the 12 shipped files).
  - **Gate C (Uniquely forced & margin-robust):** PASS (0/38 defensible forks flip the call or any statutory band).
  - **Gate D (Analytical hardness, not semantics):** PASS (zero semantic ambiguity or requester-voice objective conflict).
  - **Gate E (Unambiguous prompt on decision, open on method):** PASS.

## 2026-12-17 Governance Audit (Rules 8, 9, 10, 11)

- **Rule 8 (Zero template closeout in answer blocks):** **PASS.** Zero generator boilerplate (`F1`/`F2`/`F3` closed-archive checklists, drop-one lattice, Cartesian method grid, `0/N flips`, Layer 1/2, or rubric language) appears in the author's answer blocks.
- **Rule 9 (Zero planted model-selection contests):** **PASS.** Zero governing documents (`ise_mikawa_monitoring_notice_2026.pdf`, `port_rebate_schedule_bulletin_2023.txt`, `basin_facility_and_monitor_registry.html`) and zero Step-by-Step sections prescribe or adjudicate streams by holdout RMSE, MAPE, Brier, deviance, BIC, AIC, or cross-validation score.
- **Rule 11 (Zero observational equivalence):** **PASS.** All three independent steps are strictly over-identified by observable empirical diagnostics and physical conservation identities inside `inputs/`.
- **Rule 10 (Real-world mirroring & mixed-step-kinds audit):** **FAIL -> `SEND_BACK`.**
  - *What passes:* No round toy-grid row counts (`33,905`, `46,150`, `16,709`, `3,718`, `2,191`, `783`); zero standard-normal `N(0,1)` latent indices; at most one pure model-choice step (`0` pure model-choice steps: Step 3 is physical network conservation, Step 2 is quasi-experimental fuzzy RKD, Step 1 is front-door mediation + IV).
  - *What fails and triggers `SEND_BACK`:*
    1. **Gen-2 macro-recipe repetition (`policy PDF + 3 disjoint simulated streams + ratified tier table`):** `ise_mikawa_monitoring_notice_2026.pdf` serves as a formal bureau policy PDF specifying archive exclusions, QA codes, three disjoint 3-entity sector streams (`YM-STK-01..03`, `YM-PRT-01..03`, `YM-BRN-01..03`), and a Section 5 ratified 4-tier threshold table (`<45.0`, `45.0-<125.0`, `125.0-<195.0`, `>=195.0`) into which the three summed sector totals are ranked and mapped, with naive methods symmetrically inverting all three sectors across tiers. The three streams share zero facilities, zero vessels/carriers, and zero cross-stream physical balance (only daily air temperature links Streams 1 and 2 via synoptic meteorology, while Stream 3 is completely isolated).
    2. **Non-organic synthetic-generation tells proven in code:**
       - **Random uniform `vessel_imo` IDs (no vessel fleet lifecycle):** Across `46,150` port calls over 6 years in `port_vessel_berth_emissions_2021_2026.csv`, there are `44,961` unique `vessel_imo` numbers (`{1 call: 43,792, 2 calls: 1,149, 3 calls: 20}`), uniformly distributed on `[9110013, 9989989]` (`mean = 9,550,102`, `std = 254,872` vs exact uniform `254,034`). That matches independent random birthday-paradox draws rather than a real commercial fleet calling repeatedly at regional Japanese ports.
       - **Exact 6-decimal constant quarterly multipliers across every network edge:** Across all `16,529` completed manifests in `industrial_waste_manifests_2026.tsv`, all `3,718` deliveries in `secondary_reagent_supply_ledger_2026.ndjson`, and all four columns (`W`, `R`, `ret`, `out`) of `Quarterly_Transfer_Summary` in `recovery_hub_tank_and_outfall_balances_2026.xlsx`, every single origin-destination pair has identical quarterly shares `Q1 = 0.235000`, `Q2 = 0.258000`, `Q3 = 0.264000`, `Q4 = 0.243000` (`min = mean = max` to 6 decimal places).
       - **Hard simulator truncation walls and decoupled wind meteorology:** `berth_thermal_index` piles up at exact clipping bounds `18.0` (`368` rows) and `142.0` (`307` rows); airshed `wind_speed_ms` piles up at exact `1.8000` (`757` rows); and block/call wind speeds correlate only `0.063` (airshed) and `0.064` (port) with `prevailing_wind_ms` in the shared synoptic meteorology file despite `0.985`/`0.989` daily temperature correlation.

## Fix

1. **SEND_BACK (Rule 10 structural & real-world-mirroring rebuild):** Move off the retired Gen-2 `policy PDF + 3 disjoint 3-entity simulated streams + ratified 4-tier threshold table` wrapper into either real public environmental/operational data or a genuinely unified operational system with organic cross-table entity lifecycles (e.g., realistic repeat-calling vessel fleet IMOs instead of 44,961 uniform singletons; organic edge-varying quarterly/seasonal waste and reagent shipment volumes instead of uniform 6-decimal `[0.235, 0.258, 0.264, 0.243]` scaling; physically coherent shared synoptic wind/weather fields without hard clipping piles; and non-disjoint operational structure rather than three symmetric 3-unit streams feeding a ratified 4-tier table).
2. **FIX_NOW items to resolve alongside any rebuild or submission revision:**
   - Replace the unreproduced `7.21 t S-eq/yr` Step 1 wrong-approach total in `Alternatives` Wrong Approach 2 with the exact computed 3-complex variance-ratio-scaled cross-wind subtraction figure and its explicit formula (e.g., `21.86 t S-eq/yr` on all blocks with `A/u`, or `-59.49 t` / `0.00 t` clipped on active blocks).
   - State the explicit RNG seed (`seed = 2026`, `np.random.default_rng(2026)`) and sampling design (`60,000` trajectories per regulated node) wherever the Step 3 stochastic absorbing-walk verification (`94.58 t S-eq/yr`) is cited in `Step-by-Step` and `Alternatives`.
   - Widen the `YM-PRT-01` sub-basin band in `Supplementary Questions` and `Step-by-Step` from `[64.22, 70.03]` to at least `[64.22, 73.35]` so both Global Quadratic DiK (`70.05`) and Local Quadratic DiK at `h = 46` (`73.31`) sit cleanly inside the band.
   - Specify explicitly in `Step-by-Step` Step 2 item 3 that the reported pre-reform placebo (`-1.84, -0.44, 0.12`; `-0.83, 0.49, -0.62`) and no-kink level-jump (`0.48, 0.00, 0.82`) t-statistics come from global quadratic regressions (or report the `h = 46` local quadratic values consistently with item 4), and note the `0.01 t` display-rounding carry on `Combine` (`66.34 + 49.98 + 47.47 = 163.79` rounded vs `163.7967 -> 163.80` unrounded) and `+1.87%` unrounded vs `+1.86%` rounded for Step 1 IV.
