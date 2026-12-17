# Holistic Audit v6 (Determinism Mode) - `ag_task13` (Pass 4)

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Workspace:** `/tmp/holistic-ag_task13-determinism-bvc10nrq`
- **Client Spec:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (with Gates A–E of `guidelines/determinism_judge_system_prompt.md`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `3eefd8fe417e28cabc8697a436e5fcd2`
  - `target.zip`: `d06ec673a6726c65eec1d8b6b36ae345`
  - `submission.md`: `7fdfdefe0fc6106ee5c2201f6ab2618e`
- **Input files:** 12 files unpacked under `inputs/` (all scripts written under `work/` and executed via `python3 -I`)

## Audit Summary Lines

- `correctness`: `PASS` - every deciding figure, band, intermediate diagnostic, valid route, hurried shortcut, wrong approach, and six-tier valuation reproduces directly from the shipped files with zero discrepancies.
- `figures_checked`: `68` (11 headline/supplementary component figures, 6 tier valuations + 2 margins, 28 Step-by-Step intermediate & shortcut figures, 17 Alternatives valid-route figures + `C_flip`, and 4 wrong-approach combine valuations).
- `mismatches`: `0`
- `decision_reproduces`: `true` - **T100 (100 MW)** maximizes expected 2028 net annual contract value at **CAD 82.40M** (`+CAD 10.63M` over T075 at `CAD 71.77M`, `+CAD 16.05M` over T125 at `CAD 66.35M`).
- `determinism`: `pinned`
- `unpinned_forks`: `none` (0 unpinned forks across 28 tested forks and 1,287 combined S1 × S2 × S3 valid-route combinations; 0/1,287 flips away from T100).
- `giveaways`: `none` (0 hits for any golden recommendation, figure, or coefficient across PDF, workbooks, ETL script, and distractors; 3 unlabelled distractor files have zero cross-references to FFR/AESO/banks/tiers).

---

## Step 0: Pre-flight

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Questions (with explicit bands and deliverable mapping), Step-by-Step Solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes, 2 tempting wrong approaches) are all present and filled with computed numerical values.
2. **Inputs belong to this task:** **PASS.** All 12 files match Bow Valley Hydrogen and Storage Corp. (Strathmore, AB), AESO 2025–2027 historical archives, 2028 AESO outlook, `schedule_bv_ffr_2028.pdf`, `plant_dispatch_envelope_2028.xlsx`, `bow_valley_scada_historian_etl.py`, and 3 realistic Strathmore facility distractors (`lh2_cryo_trailer_boiloff_2027.csv`, `ro_feedwater_conductivity_2027.csv`, `strathmore_utility_water_tariff_2028.xlsx`).

---

## Part A: Solution Correctness (Independent Derivation vs. Author)

All four raw streams were conformed both via `bow_valley_scada_historian_etl.py` (`--verify-staging`, all 5 checks PASS) and audited directly from raw CSVs. Notably, across all four raw streams, 100% of superseded duplicates are `('REPLAY_SYNC', 'R0')` and 100% of retained rows are `('VALID'/'GOOD', 'R1')`, with zero raw `hour_index` vs. parsed UTC mismatches (`0/28,445` in AESO clearing, `0/82,446` in bank dispatch). Thus manual cleaning per Schedule BV-FFR-2028 Section 1.2 and running the shipped ETL script yield byte-identical staged tables.

### A.1 Headline & Supplementary Figures

| Figure | Independent Derivation | Author Value | Stated Band | Status |
|---|---:|---:|---|---|
| Recommended Tier | **T100 (100 MW)** | **T100 (100 MW)** | Discrete (`T025`–`T150`) | **AGREE** |
| Step 1 - Bank A headroom (MW) | `48.8874` | `48.89` | `47.18–50.60` | **AGREE** |
| Step 1 - Bank B headroom (MW) | `49.6823` | `49.68` | `47.94–51.42` | **AGREE** |
| Step 1 - Bank C headroom (MW, PMU) | `25.1761` | `25.18` | `24.30–26.06` | **AGREE** |
| Step 1 - Facility total `C_eff` (MW) | `123.7458` | `123.75` | `119.41–128.08` | **AGREE** |
| Step 2 - 2028 Low-Wind price (CAD/MWh) | `195.4161` | `195.4` | `188.3–202.6` | **AGREE** |
| Step 2 - 2028 Moderate-Wind price (CAD/MWh) | `156.4035` | `156.4` | `150.9–161.9` | **AGREE** |
| Step 2 - 2028 High-Wind price (CAD/MWh) | `124.4626` | `124.5` | `120.1–128.8` | **AGREE** |
| Step 2 - 2028 Annual `R_net` (CAD k/MW-yr) | `1,381.6843` | `1,381.7` | `1,333.3–1,430.0` | **AGREE** |
| Step 3 - `E_trip(T075)` (MWh/yr) | `32,310.6` | `32,311` | `30,857–33,765` | **AGREE** |
| Step 3 - `E_trip(T100)` (MWh/yr) | `56,563.9` | `56,564` | `54,018–59,109` | **AGREE** |
| Step 3 - `E_trip(T125)` (MWh/yr) | `87,808.9` | `87,809` | `83,857–91,760` | **AGREE** |
| Combine - `V(T025)` (CAD M) | `29.8295` | `29.83` | - | **AGREE** |
| Combine - `V(T050)` (CAD M) | `54.2457` | `54.25` | - | **AGREE** |
| Combine - `V(T075)` (CAD M) | `71.7680` | `71.77` | - | **AGREE** |
| Combine - `V(T100)` (CAD M) | `82.3965` | `82.40` | - | **AGREE** |
| Combine - `V(T125)` (CAD M) | `66.3462` | `66.35` | - | **AGREE** |
| Combine - `V(T150)` (CAD M) | `-122.3363` | `-122.34` | - | **AGREE** |
| Lead: `V(T100) - V(T075)` (CAD M) | `10.6284` | `10.63` | - | **AGREE** |
| Lead: `V(T100) - V(T125)` (CAD M) | `16.0503` | `16.05` | - | **AGREE** |

### A.2 Step-by-Step Intermediate, Hurried, Valid-Route & Wrong-Approach Reproduction

Every secondary number cited in `submission.md` was recomputed in code:

- **Step 1 ETL & diagnostics:** 6,720 valid tests across 24 modules (`8/bank`, legacy `3.15 MW` = `75.6 MW`), `455` excluded non-acceptance (`297 DRY_RUN_ABORT` + `158 BENCH_DIAG`), `684` deduplicated replays, `1,181` raw kW packets (`1,074` retained after dedup); `2,240` Bank C dual-measured tests; module-mean forward slope `0.300240` (`0.3002`), row-level forward slope `0.299631` (`0.2996`), reliability ratio `R² = 0.29407` (`0.294`), repowered shift vs. Bank C SE `104.12σ` (`104.1σ` Bank A) and `107.60σ` (`107.6σ` Bank B). Hurried baselines: raw face-value workbench sum `90.0301 MW` (`90.03 MW`: Bank A `32.3119`, Bank B `32.5506`, Bank C `25.1677`); pilot inverse OLS `pmu ~ verified` slope `0.98151` (`0.9815`, vs. `1/k_hat = 3.3307`), giving `89.7869 MW` (`89.79 MW`: Bank A `32.1883`, Bank B `32.4225`, Bank C `25.1761`). **0 mismatches.**
- **Step 2 ETL & diagnostics:** 26,280 continuous UTC hours (`Low_Wind` 8,400, `Moderate_Wind` 9,600, `High_Wind` 8,280); 205 maintenance blocks (`65` BC, `71` MATL, `69` Sask) spanning `13,325` active `[start, end)` derate hours; 2028 outlook 8,760 hours (`Low_Wind` 2,628, `Moderate_Wind` 3,285, `High_Wind` 2,847), mean competing supply `253.798 → 534.546 MW` (`253.8 → 534.5 MW`). Pooled 2SLS: first stage `-0.793281` (`-0.7933`), partial `F = 4,981.18` (`4,981.2`), reduced form `+0.350388` (`+0.3504`), structural slope `-0.441695` (`-0.4417`), Wu-Hausman `t = 146.01` (`146.0`). Hurried baselines: standard OLS slope `-0.098205` (`-0.0982`), `R² = 0.57484` (`0.575`), `R_net = 2,222.86` (`2,222.9`); historical tranche means `R_net = 2,463.31` (`2,463.3`). **0 mismatches.**
- **Step 3 ETL & diagnostics:** 1,857 valid `FAST_TRIP_CURTAIL` events (`mean severity = 46.0253` = `46.03 MWh/trip`), 78,840 bank-hours; `Corr(L_i, L_-i) = -0.170943` (`-0.171`); observed simultaneous 3-bank support `1,905` hr (`≥ T100` balanced `33.33 MW/bank`) and `556` hr (`≥ T125` balanced `41.67 MW/bank`); matched `45–66 MW` plant-load band: 3-bank active (`min ≥ 10 MW`, `3,174` hr) `51.67` (`51.7`) vs. 1/2-bank (`min < 10 MW`, `1,596` hr) `15.04` (`15.0`) plant trips per 1,000 hr. Bilinear count OLS: `λ_0 = 1.24154 × 10^-3`, `b_own = -0.02163 × 10^-3`, `b_int = 20.8098 × 10^-6` (`t = 24.78` = `24.8`). Hurried baselines at T125: pooled DCS `28,489.6` (`28,490`), linear own-load `47,750.7` (`47,751`), own-load spline `53,320.3` (`53,320`), plant-aggregate linear `67,013.9` (`67,014`), plant-aggregate quadratic `79,621.7` (`79,622`). **0 mismatches.**
- **Combine shortcut & Alternatives box valuations:**
  - S1 = inverse OLS (`89.79 MW`): **T075** `CAD 71.76M` vs. T100 `CAD 2.36M` (exact match).
  - S1 = raw face-value (`90.03 MW`): **T075** `CAD 71.76M` vs. T100 `CAD 4.24M` (exact match).
  - S2 = standard OLS (`2,222.9`): **T125** `CAD 171.49M` vs. T100 `CAD 166.51M` (exact match).
  - S3 = own-load spline (`53,320` at T125): **T125** `CAD 100.35M` vs. T100 `CAD 95.74M` (exact match).
  - S3 = linear own-load (`47,751` at T125): **T125** `CAD 105.84M` vs. T100 `CAD 100.17M` (exact match).
  - Alternatives Valid #1: row-level forward OLS `123.8436 MW` (`123.84`, diff `0.0978 = 0.10 MW` from `123.75`), Deming EIV `123.7454 MW` (`123.75`), row-level EIV `123.7877 MW` (`123.79`), free-intercept forward OLS `123.9165 MW` (`123.92`), module-mean inverse slope `123.1029 MW` (`123.10`), operator-specific forward `124.7814 MW` (author cites `123.10–124.79 MW`) - all select **T100**.
  - Alternatives Valid #2–#3: 3-corridor 2SLS `1,381.8000` (`1,381.80`, Sargan `J = 0.705, p = 0.703`), demeaned year-FE `1,381.1170` (`1,381.12`), per-tranche 2SLS `1,382.1810` (`1,382.18`), binary Wald IV `1,382.5567` (`1,382.56`), 1-step Huber 2SLS `1,383.2556` (`1,383.26`) - all select **T100**.
  - Alternatives Valid #4–#5: direct bilinear MWh `88,362.3` (`88,362`), full 2D quadratic direct MWh `87,736.5` (`87,736`), plant pairwise OLS `87,104.2` (`87,104`), identity-link Poisson IRLS (`ε=1e-4`) `90,775.4` (`90,775`; nonnegative MLE `88,948.1`) - all select **T100**.
  - Alternatives Valid #6: direct log-link MWh power-law GLM `33,161.5 / 57,703.3 / 88,674.4` (`33,162 / 57,703 / 88,674`), **T100** `CAD 81.27M` vs. T125 `CAD 65.49M`; log-product + THD Poisson GLM `86,062.2` (`86,062`); combined row-level Bank C (`123.84 MW`) + direct log-link MWh → **T100** `CAD 81.27M` vs. T125 `CAD 65.95M` (margin `CAD 15.32M`), headroom flip threshold `C_flip = 128.8787 MW` (`128.88 MW`, `+5.13 MW` above `C_eff = 123.75 MW`) - exact match.
  - Alternatives Wrong #1 (raw + hist-means + pooled): **T075** `CAD 156.65M` vs. T100 `CAD 140.08M` (exact match).
  - Alternatives Wrong #2 (invOLS + OLS + spline): **T075** `CAD 138.85M` vs. T100 `CAD 99.82M` (exact match).

### A.3 Internal Consistency & Independence Check

- **Internal consistency:** Every figure matches identically across Final Recommendation, Supplementary Questions, Step-by-Step, and Alternatives; Bank A (`48.8874`) + Bank B (`49.6823`) + Bank C (`25.1761`) = `123.7458 MW` (`123.75 MW`); 2028 tranche hours (`2,628 + 3,285 + 2,847 = 8,760`) weight the tranche prices to `R_net = (2628×195.4161 + 3285×156.4035 + 2847×124.4626)/1000 = 1,381.6843` (`1,381.7 CAD k/MW-yr`).
- **True step independence:** Step 1 uses `commissioning_ramp_tests_2025_2027.csv`; Step 2 uses `aeso_ffr_clearing_hourly_2025_2027.csv`, `aeso_intertie_maintenance_2025_2027.csv`, and `aeso_2028_wind_reserve_outlook.csv`; Step 3 uses `dcs_curtailment_trips_2025_2027.csv` and `bank_dispatch_telemetry_2025_2027.csv`. Zero input overlap or downstream dependency exists between any pair of steps prior to `Combine`.

---

## Part B: Determinism & Stress-Test Fork Table

### B.1 Comprehensive Fork Table (28 Forks Executed in Code)

| # | Step / Axis | Alternative Specification | Source | Computed Figure(s) | Leaves Stated Band? | Call (`V(T100)` vs. Runner-Up) | Pin / Verdict |
|---|---|---|---|---|---|---|---|
| 1 | S1 - Aggregation | Row-level forward OLS through origin | Box valid #1 / choice | `C_eff = 123.84 MW` (A `48.94`, B `49.73`, C `25.18`) | No | **T100** (`82.40` vs. `71.77`) | Valid route inside band |
| 2 | S1 - Intercept | Free-intercept forward OLS (module / row) | Box valid #1 / choice | `123.92 MW` (mod, `a=-0.0031, t=-0.31`) / `124.01 MW` (row) | No | **T100** (`82.40` vs. `71.77`) | Valid route inside band |
| 3 | S1 - EIV | Deming EIV (mod) / within-mod EIV / row EIV | Box valid #1 / choice | `123.74` / `123.75` / `123.79 MW` | No | **T100** (`82.40` vs. `71.77`) | Valid route inside band |
| 4 | S1 - Bank C basis | Bank C inverted via `k_hat` vs. direct PMU | Choice point | `C = 25.09 MW`, `C_eff = 123.66 MW` | No | **T100** (`82.40` vs. `71.77`) | Valid route inside band |
| 5 | S1 - Inverse mod | Module-mean inverse regression (`pmu_m ~ ver_m`) | Box valid #1 | `123.10 MW` (A `48.57`, B `49.36`, C `25.18`) | No | **T100** (`82.40` vs. `71.77`) | Valid route inside band |
| 6 | S1 - Operators / Year | Operator-specific `k_hat` / 2027-only / ambient ctrl | Choice point | `124.78` (`F=1.53, p=0.163`) / `123.90` / `123.86 MW` | No | **T100** (`82.40` vs. `71.77`) | Valid routes inside band |
| 7 | S1 - Wrong (Inv OLS) | Pilot-trained row inverse OLS `pmu ~ verified` | Box wrong #2 / notes | `89.79 MW` (slope `0.9815`, `R²=0.294`) | Yes | **T075** (`71.76` vs. `2.36`) | **PINNED (data + standard practice):** EIV reliability `0.294` attenuates inverse slope `3.39×` vs. `1/k_hat=3.33` and shrinks `104.1σ`/`107.6σ` repowered Banks A/B back to legacy `3.15 MW` prior |
| 8 | S1 - Wrong (Face val) | Raw face-value HMI workbench sums | Box wrong #1 / notes | `90.03 MW` (A `32.31`, B `32.55`, C `25.17`) | Yes | **T075** (`71.76` vs. `4.24`) | **PINNED (data + doc):** Schedule §2.1 flags legacy `3.15 MW` template; Bank C dual PMU audit proves `k=0.3002` anchoring compression |
| 9 | S2 - Overid IV | 3-corridor 2SLS (`BC`, `MATL`, `Sask` separate) | Box valid #2 | `R_net = 1,381.80` (Sargan `J=0.705, p=0.703`) | No | **T100** (`82.41` vs. `71.78`) | Valid route inside band |
| 10 | S2 - Heterogeneous | Per-tranche 2SLS (separate slopes per wind tranche) | Box valid #3 | `R_net = 1,382.18` (Low `189.69`, Mod `159.35`, High `126.53`) | No | **T100** (`82.45` vs. `71.81`) | Valid route inside all 4 bands |
| 11 | S2 - Robust / Binary | 1-step Huber 2SLS / Binary outage Wald IV | Box valid #3 | `1,383.26` / `1,382.56` | No | **T100** (`82.55` / `82.48`) | Valid routes inside band |
| 12 | S2 - Time / Window | Demeaned year-FE 2SLS / Month-FE / 2027-only 2SLS | Box valid #3 / choice | `1,381.12` / `1,382.03` / `1,406.15` (all tranche prices in band) | No | **T100** (`82.34`–`84.84`) | Valid routes inside all 4 bands |
| 13 | S2 - Boundary | Closed maintenance interval `[start, end]` vs. `[start, end)` | Choice point | `1,382.76` (boundary supply drops at `start`, recovers at `end`: `212.4 → 284.8 MW`) | No | **T100** (`82.50` vs. `71.85`) | `[start, end)` forced by boundary jump; both inside band & T100 |
| 14 | S2 - Functional form | Semi-log 2SLS `log(P) ~ S` (smearing retransform) | Strongest rival check | `R_net = 1,616.07` (Low `209.4`, Mod `183.6`, High `162.4`) | Yes (R_net) | **T100** (`105.84` vs. `95.64`) | **PINNED (data refutation):** Call does NOT flip; constant semi-elasticity rejected across tranches (`J=28.37, p=6.9e-7` vs. linear `J=4.50, p=0.106`); quadratic 2SLS `b_S2` null (`t=0.32`) |
| 15 | S2 - Censored floor | Truncating `S > 40.00 MW` (dropping 1,387 floor hr) | Choice point (censor) | `R_net = 1,202.99` | Yes (R_net) | **T100** (`64.53` vs. `58.37`) | **PINNED (standard practice + doc):** Call does NOT flip; conditioning on endogenous regressor `S > 40` causes severe collider bias in 2SLS; Schedule §1.2 pins full 26,280-hr archive |
| 16 | S2 - Wrong (OLS) | Standard OLS on `competing_ffr_supply_mw` (no IV) | Box wrong #2 / notes | `R_net = 2,222.86` (slope `-0.0982`, `R²=0.575`) | Yes | **T125** (`171.49` vs. `166.51`) | **PINNED (data + standard practice):** Wu-Hausman `t = 146.0`, first-stage `F = 4,981.2` decisively reject endogenous OLS |
| 17 | S2 - Wrong (OLS+Z) | OLS adding `Z_t` as a direct control covariate | Choice point | `R_net = 2,235.28` (`Z=0`) / `2,382.50` (`Z=mean`) | Yes | **T125** (`173.04` / `191.44`) | **PINNED (standard practice):** Controlling for the instrument blocks exogenous variation and worsens endogeneity bias (`b_S = -0.0331`, `t_Z = 146.0`) |
| 18 | S2 - Wrong (Means) | Historical 2025–2027 tranche means | Box wrong #1 / notes | `R_net = 2,463.31` | Yes | **T125** (`201.55` vs. `190.56`) | **PINNED (doc):** Schedule §2.2 requires reflecting scheduled 2028 battery additions (`253.8 → 534.5 MW` in outlook CSV) |
| 19 | S3 - Direct MWh | Direct bilinear MWh OLS (`y_mwh ~ 1 + L_i + L_i·L_-i`) | Box valid #4 | `32,344 / 56,831 / 88,362` | No | **T100** (`82.13` vs. `71.74`) | Valid route inside all 3 bands |
| 20 | S3 - Power-law GLM | Power-law Poisson count GLM / Direct log-link MWh power-law GLM | Box valid #6 / choice | Count: `33,338 / 57,770 / 88,492`; Direct MWh: `33,162 / 57,703 / 88,674` | No | **T100** (`81.21` / `81.27` vs. `70.75` / `70.93`) | Valid routes inside all 3 bands (best Poisson AIC `16,013.9`, `HL10 = 4.7`) |
| 21 | S3 - Log-prod + THD | Log-product + THD Poisson GLM (count & direct MWh) | Box valid #6 | Count: `33,184 / 56,757 / 86,062`; MWh: `33,043 / 56,969 / 86,922` | No | **T100** (`82.21` / `82.00`) | Valid routes inside all 3 bands |
| 22 | S3 - Hurdle / Quad | Binary logit hurdle (power-law) / Full 2D quad MWh / Identity-link Poisson (MLE & IRLS) | Box valid #4–#5 / choice | Logit: `33,751 / 57,772 / 86,842`; 2D quad MWh: `32,891 / 57,061 / 87,736`; ID-Pois: `32,374 / 57,125 / 88,948` (IRLS `90,775`) | No | **T100** (`81.20`–`81.91`) | Valid routes inside all 3 bands |
| 23 | S3 - Local / Plant | Empirical local cells (`\|L_b-K/3\|≤4` / `≤5 MW`) & Plant pairwise OLS | Box valid #5 / strongest nonparam rival | Local `±4`: `32,997 / 55,222 / 86,432` (`n=1,969/876/870`); Local `±5`: `32,354 / 54,160 / 91,194`; Plant pairwise: `32,239 / 56,291 / 87,104` | No | **T100** (`82.67`–`84.77`) | Nonparametric local support directly validates all 3 bands & T100 |
| 24 | S3 - Misspecified log | Log-link Poisson on linear terms `L_i + L_-i + L_i·L_-i` (and 2D quad in log-link) | Strongest rival check | Linear+int: `21,543 / 43,011 / 97,712`; 2D quad: `31,209 / 60,403 / 84,333` | Yes | **T100** (`95.76` / `78.61`) | **PINNED (data refutation):** Call does NOT flip; linear+int fails decile calibration (`HL10=170.9, p<1e-30`, `+245.9` AIC) & T075 local box (`Obs 167` vs. `Exp 99.4`, `z=+6.78`); 2D quad also fails calibration (`HL10=42.7, p=1e-6`, `+64.5` AIC) |
| 25 | S3 - Wrong (Own/Agg) | Pooled DCS / Linear own-load / Own-load spline / Plant-agg linear & quad | Box wrong #1–#2 / notes | T125: `28,490` / `47,751` / `53,320` / `67,014` / `79,622` | Yes | **T125** (`124.83`/`105.84`/`100.35` vs. T100 `110.08`/`100.17`/`95.74`) for pooled & own-load; **T100** (`90.26`/`90.43`) for plant-agg (misses all 3 bands) | **PINNED (data):** 3-bank vs. 1/2-bank matched `45–66 MW` load contrast `51.7 vs. 15.0` trips/1,000 hr and bilinear coupling `t = 24.8` refute omission of cross-bank interaction |
| 26 | Combined Interaction | Row-level Bank C (`123.84 MW`) × Direct log-link MWh power-law GLM | Box valid #6 / brief | `V(T100) = 81.27M` vs. `V(T125) = 65.95M` (`+15.32M`), `C_flip = 128.88 MW` | No | **T100** (`+15.32M`) | Robust (`+5.04 MW` headroom buffer to `C_flip`) |
| 27 | Combined Grid (All) | Full 13 S1 × 11 S2 × 9 S3 defensible Cartesian combinations (1,287 combos) | Robustness stress test | Min lead over T075: `+CAD 9.47M`; Min lead over T125: `+CAD 5.01M` | No (all 13 S1, 11 S2, 9 S3 in bands) | **T100** (`0/1,287` flips) | Completely forced across all defensible combinations |
| 28 | Valuation / Seeds | Monte Carlo shortfall integral (`N=50k` & `500k`, seeds `42, 123, 2028`) vs. closed-form Gaussian | Reproducibility / brief | Max `|V_MC - V_exact|` = `0.073M` (`N=500k`) across all 3 seeds; exact closed form is deterministic | No | **T100** (3/3 seeds) | Closed-form Gaussian Newsvendor pinned in Schedule §3.1; 0 seed flips |

*(Note on Fork #25: plant-aggregate linear `67,014` and quadratic `79,622` still select T100 `CAD 90.26M` / `CAD 90.43M`, but fall well below the Step 3 bands and are decisively refuted by the matched `45–66 MW` 3-bank vs. 1/2-bank trip contrast `51.7 vs. 15.0` trips/1,000 hr.)*

### B.2 Strongest Rival Analysis

The three strongest standard alternatives that are NOT the author's primary specification are:
1. **Direct log-link MWh power-law GLM (Step 3) combined with row-level Bank C forward calibration (Step 1) and 3-corridor or per-tranche 2SLS (Step 2):** Lands cleanly inside every stated band (`C_eff = 123.84 MW`, `R_net = 1,381.80–1,382.18`, `E_trip = 33,162 / 57,703 / 88,674`) and selects **T100** by `+CAD 15.32M` over T125 (`C_flip = 128.88 MW`, `+5.04 MW` above `123.84 MW`).
2. **Nonparametric empirical local cell averages around `(K/3, K/3, K/3)` (Step 3):** Thanks to strong historical 3-bank support (`1,905` hr at `≥ T100` balanced, `556` hr at `≥ T125` balanced), direct empirical averages within `±4 MW` (`n = 1,969 / 876 / 870` hr) give `32,997 / 55,222 / 86,432 MWh/yr` - every single value inside the author's bands - and select **T100** cleanly.
3. **Semi-log 2SLS (Step 2) and linear-predictor log-link Poisson GLM (Step 3):** Both are decisively refuted by formal data diagnostics (`J = 28.37, p = 6.9×10^-7` and `HL10 = 170.9, p < 10^-30` / local T075 box `z = +6.78`), and **neither flips the T100 call** (`V100` still wins by `+CAD 10.19M` and `+CAD 13.38M`, respectively).

### B.3 Convention Check, Prompt-Instruction Replay, Margin & Data Anomalies

- **Convention check (Part B step 5):** Every constant and convention (`3.15 MW` legacy template, `8,760` contract hours excluding Feb 29, excluded status tokens, symmetric `K/3` per-bank dispatch, `P_pen = 6,800`, `N_calls = 1,150`, `σ_op = 4.6`, `f_coinc = 0.145`, maximize `V(K)`) is **stated** explicitly in `schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx`. The half-open `[start_hour_idx, end_hour_idx)` outage window is **forced** by boundary supply/price discontinuities (`end-1: 212.4 MW` vs. `end: 284.8 MW`) and changes `R_net` by only `1.08` (`<0.08%`) even under closed `[start, end]`. Zero unstated or contradicted conventions.
- **Prompt-instruction replay (Part B step 6) & Literal Population:** The prompt asks one unambiguous decision ("Which 2028 firm Fast Frequency Response commitment tier should Bow Valley Hydrogen and Storage lock in with AESO?") and three deliverable types (JSON bid summary, Excel workbook, Python script). Pricing the literal population (all 24 active modules across Banks A–C, full 26,280-hr 2025–2027 archive, full 8,760-hr 2028 outlook, all 6 tiers `T025`–`T150`) reproduces the author's exact numbers and **T100** recommendation.
- **Margin (Part B step 7):** Baseline lead is `+CAD 10.63M` over T075 (`82.40` vs. `71.77`) and `+CAD 16.05M` over T125 (`82.40` vs. `66.35`). Across all 1,287 defensible S1 × S2 × S3 combinations, the minimum lead is `+CAD 9.47M` over T075 and `+CAD 5.01M` over T125; `C_flip = 129.06 MW` (baseline) / `128.88 MW` (direct log-link MWh), more than `5.0 MW` (`>5×` the `1.0 MW` estimation spread of valid Step 1 methods) above `C_eff = 123.75 MW`. Not thin.
- **Reproducibility (Part B step 9):** All primary estimators and the Schedule §3.1 closed-form Gaussian Newsvendor integral are completely deterministic (no randomness). Monte Carlo verification of the shortfall integral across 3 seeds (`42, 123, 2028`) confirms identical **T100** calls and exact agreement within sampling noise (`≤0.07M` at `N=500k`).
- **Data anomalies (Part B step 10):** Excluded statuses (`DRY_RUN_ABORT`, `BENCH_DIAG`, `SIM_TEST_DRILL`, `SENSOR_FAULT_DROP`), duplicate replays (`REPLAY_SYNC` `R0` vs. `VALID`/`GOOD` `R1`), kW packets (`1,181` raw / `1,074` retained), 16-bit gateway sequence wraparounds, and Alberta MST/MDT offsets all have an explicit policy in Schedule §1.2 and deterministic handling in `bow_valley_scada_historian_etl.py`.
- **Zero template closeout check (Rule 8):** **PASS.** `submission.md` uses plain domain reasoning throughout with zero internal generator boilerplate (`F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", "0/N flips").

---

## Gates A–E Verdicts

- **Gate A (Solution Correctness):** **PASS** - 68/68 figures reproduce from shipped inputs with 0 mismatches; proper panel grain honored on all 4 streams; all 3 steps are genuinely independent.
- **Gate B (Every Decisive Fact Present & Grounded):** **PASS** - every contract parameter, schedule, exclusion rule, and distinctive term (`T100`, `AESO`, `Firm Fast Frequency Response`, `C_eff`, `R_net`, `E_trip`, `Bank_A/B/C`, `Schedule BV-FFR-2028`, `Strathmore`, `rectifier bus`) is present in the shipped files; zero external dependencies or unfiled constants.
- **Gate C (Uniquely Forced, Margin Robust):** **PASS** - 0 unpinned forks across 28 tested variants and 1,287 combined routes; every defensible estimator stays inside every stated band and selects **T100** with `≥CAD 5.01M` margin (`+CAD 10.63M` / `+CAD 16.05M` baseline; `>5.0 MW` headroom cushion to `C_flip`).
- **Gate D (Analytical Hardness, Not Semantics):** **PASS** - every call-flipping wrong route fails due to genuine statistical/modeling errors (EIV attenuation under prior shift, omitted supply-stress endogeneity, omitted cross-bank shared-bus coupling), not semantic ambiguity or planted objectives.
- **Gate E (Prompt Unambiguous on Decision, Method-Open):** **PASS** - prompt commits to one binding discrete tier and three deliverable file types without leaking method; Schedule BV-FFR-2028 pins all definitions, units, contract hours, and the maximization rule.

---

## Fix

- **Where:** `none`
- **Exact change:** None required. Ready for `APPROVE`.
