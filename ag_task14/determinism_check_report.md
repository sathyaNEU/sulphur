# Holistic Audit v6 — Determinism Check Report (`ag_task14`)

- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A–E, and house rules 1–10)
- **Workspace:** `/tmp/holistic-ag_task14-determinism-x30gdkkz` (`created: 2026-12-18T07:07:56`, `input_files: 16`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `938a2327b8c8b65c2c14622f7d6e597d`
  - `target.zip`: `c6868ed5359a5ffce753f15194115b8a`
  - `submission.md`: `6206375aaae2fa7e781f5757eb6105e0`

---

## Executive Verdict & Audit Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (answer-block edits in `submission.md` only; **zero** edits required to `prompt.txt` or `target.zip`)
- **correctness:** `pass_with_minor_notes` (all 9 graded supplementary figures, all 9 accepted bands, all Combine LOLE/procurement figures, and the 900 MW main recommendation reproduce exactly from the shipped files; 3 factual/reproducibility wording defects found in auxiliary Step-by-Step/Alternatives-box prose)
- **figures_checked:** `47` (1 main decision, 9 supplementary figures + bands, 11 Combine/bootstrap figures, 15 Alternatives-box valid-route figures, 11 hurried/wrong-approach figures)
- **mismatches:** `3` auxiliary prose/box items (0 mismatches on the main recommendation or any graded supplementary figure):
  1. Step 1.3 & Wrong Approach #1 claim Ahuroa UGS pressure telemetry has tests `"below 8 PJ"` — `ugs_withdrawal_telemetry_2021_2026.tsv` has **0 rows below 8.0 PJ** (minimum observed `working_gas_pj` is `8.200 PJ`, where tested deliverability already falls to `39.54–42.61 TJ/day` vs 65.0 TJ/day nameplate).
  2. Wrong Approach #2 cites `"2026 minimum field gas without decline projection (1,104.5 MW thermal)"` without specifying the companion UGS/citygate assumptions (clean 2026 field-min + Kupe South-9 + Weymouth − cold-snap citygate gives `1,028.36 MW`; matching `1,104.45 MW` requires mixing 2026 field-min *including turnarounds* + Kupe South-9 + 65 TJ/d nameplate UGS − empirical P90 all-days citygate).
  3. Alternatives Valid Route #4 labels `152.18 m3/s` as a `"local elevation bin"` (actually a local linear boundary regression evaluated at `356.05 m` over `H <= 356.205 m`; a naive bin mean over `[356.00, 356.10]` is boundary-biased at `160.72 m3/s` because `min(H) = 356.050 m`), attributes a continuous required capacity span of `"805.38 to 857.16 MW"` to the Waikato bullet (verified Step 3 Waikato-only span is `831.77 to 837.75 MW`; all individual single-step valid routes span `809.03 to 856.24 MW`, and `805.38 MW` does not reproduce from any single listed route), and Valid Route #1 omits `(fixed b = 0.10)` for its `260.41 TJ/day / 856.87 MW` Arps hyperbolic figure (free-`b` NLS gives `257.59 TJ/day / 840.88 MW`).
- **decision_reproduces:** `yes` (600 MW fails at `LOLE_U90 = 0.9041 > 0.10 days/year`; continuous breakeven `832.05 MW`; 800 MW breaches at `0.1427 days/year`; minimum 100 MW procurement increment = **900 MW**, `LOLE_U90 = 0.0436 days/year`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 defensible forks flip the 900 MW call or exit a graded band; all 45 tested forks either stay inside bands & call 900 MW or are explicitly ruled out by quoted TOR/JSON/XML/XLSX clauses or shipped-data identities)
- **giveaways:** `none` (0 recommendation/figure giveaways across all 16 input files; coincidental float substrings inside 43,920-row telemetry CSVs are unrelated raw measurements)

### Rules 8, 9, and 10 Compliance Checks
- **Rule 8 — Zero template closeout in answer blocks (2026-12-13 audit):** `PASS`. Zero occurrences of `F1`/`F2`/`F3` checklists, `"drop-one lattice"`, `"Cartesian method grid"`, `"0/N flips"`, or internal generator boilerplate anywhere in `submission.md`. All four blocks read as domain-native North Island power-system engineering prose.
- **Rule 9 — Zero planted model-selection contests (2026-12-17 policy):** `PASS`. Zero holdout RMSE/MAPE/Brier, BIC/AIC, CV, or diagnostic-test contests appear in `ni_winter2028_adequacy_tor.pdf`, `ni_system_reliability_plan_2028.json`, `waikato_consent_rules.xml`, `thermal_unit_register.xlsx`, or `waikato_station_specs.xlsx`. Every step is governed by physical/operational conservation and empirical identification, not a planted estimator race.
- **Rule 10 — Real-world-mirroring operational generation + mixed step kinds:** `PASS`. Authentic GHCN-Daily station IDs and realistic TAVG/TMAX/TMIN/PRCP missingness across 31 winters (1996–2026), exact cross-table conservation (`noaa` -> `ni_hdd16_degc` in both `citygate` and `gxp` within `0.0005`; `gxp_zone_daily_peak` sum vs `hour_18` at `r = 0.9993`; exact headpond storage parity between `waikato_consent_rules.xml` and `waikato_station_specs.xlsx`), organic operational flags (`SENSOR_FREEZE` half-hour rows, `SCADA_MAINT`, `planned_turnaround`, `TESTED` vs `OPERATING`), and genuinely mixed analytical paradigms (Step 1: physical gas-to-power reservoir/storage balance; Step 2: sustained-scarcity causal 2SLS + 31-year weather replay; Step 3: hydraulic weir/backwater calibration + constrained hourly cascade LP; Combine: analytical LOLE convolution + small-sample UCB).

---

## Step 0: Pre-flight

1. **Answer present:** `PASS`. Final recommendation, supplementary questions (with all 9 numerical answers and accepted bands), Step-by-Step solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (5 valid routes, 2 tempting wrong approaches) are all populated with concrete values.
2. **Inputs belong to this task:** `PASS`. All 16 files under `inputs/` match the North Island Security of Supply Council Winter 2028/29 adequacy setting (New Zealand North Island, Taranaki gas fields, Ahuroa UGS, 6 NOAA North Island stations, 8 Waikato stations ARA–KPO, 1996–2026 winter weather, 2021–2026 GXP/HVDC/telemetry, plus 3 out-of-scope retail/EV/PV files explicitly excluded by `ni_winter2028_adequacy_tor.pdf` Section 1).

---

## Part A: Solution Correctness (Independent Derivation vs Author)

Every deciding figure was derived independently in isolated scripts (`python3 -I` inside `work/`) from the raw shipped files before comparison.

### A1. Primary & Supplementary Figures Comparison

| Item | Independent Derivation | Author Value | Author Band | Agreement | Notes |
|---|---|---|---|---|---|
| **Main call: Budgeted 600 MW compliant?** | **No** (`LOLE_U90 = 0.9041 > 0.10`) | **No** (`0.9041`) | — | **EXACT** | Exceeds 0.10 statutory bar by >9x |
| **Main call: Min 100 MW peaking blocks** | **900 MW** (9 blocks; `832.05 MW` cont.) | **900 MW** (`832.05 MW`) | — | **EXACT** | 800 MW = `0.1427` (fail); 900 MW = `0.0436` (pass) |
| **SQ 1a: July 2028 Taranaki wellhead (+KUP9)** | `256.3497 TJ/day` (`240.35 + 16.0`) | `256.35 TJ/day` | `254.6–261.9` | **EXACT** | 6-field log-OLS exp decline, excl. turnarounds |
| **SQ 1b: Net power-sector cold-snap gas** | `117.8337 TJ/day` (`256.35 + 36.47 - 174.99`) | `117.83 TJ/day` | `116.1–123.4` | **EXACT** | Weekday-only citygate OLS gives `118.06` (in band) |
| **SQ 1c: Deliverable gas-thermal + diesel** | `833.8761 MW` (`400 + 278.88 + 155`) | `833.88 MW` | `827.4–861.9` | **EXACT** | Ascending HR order; Whirinaki 72h >= 15h diesel |
| **SQ 2a: Sustained-scarcity slope (48h IV)** | `-0.7529 MW/(NZD/MWh)` (`F = 252.0`) | `-0.7529` (`F = 252.0`) | `-0.864 to -0.658` | **EXACT** | `hour_18`, Year+Month FE, HVDC maint IV |
| **SQ 2b: Mean 2024/2026 cold-snap curtailment** | `376.8856 MW` (`HDD16 >= 6.5`) | `376.88 MW` | `340.0–418.4` | **EXACT** | Exact match at reported precision (0.006 MW rounding) |
| **SQ 2c: 31-year Winter 2028/29 P90 peak** | `4,829.10 MW` | `4,829.10 MW` | `4,798–4,870` | **EXACT** | Identical across `linear`/`higher`/`lower`/`nearest` |
| **SQ 3a: Dry-year Lake Taupo sluice cap** | `152.7729 m3/s` (`p = 1.5` weir @ 356.05 m) | `152.77 m3/s` | `150.5–160.9` | **EXACT** | Full-open (`gate >= 99.5%`, `n = 1,916`) |
| **SQ 3b: Head-wtd tailwater loss @ 80% Qmax** | `13.0302%` (`sum h_tail / sum H_gross`) | `13.03%` | `12.64–13.42%` | **EXACT** | Direct OLS `h_tail = c_k Q^2` (`R2 = 0.980–0.999`) |
| **SQ 3c: Sustained 5-day Waikato peak** | `808.1912 MW` (10-seg periodic 5d LP) | `808.19 MW` | `793.3–827.7` | **EXACT** | Lags `[1,2,2,2,1,1,2,2]` = 13h; KPO >= 152 m3/s |
| **Combine: Committed base supply (X = 0)** | `4,107.07 MW` (`833.88+808.19+1705+760`) | `4,107.07 MW` | — | **EXACT** | Exact arithmetic consistency across blocks |
| **Combine: LOLE_U90 at X = 0 MW** | `23.9765 days/year` | `23.9764 days/year` | — | **EXACT** | With GHCN-Daily `(TMAX+TMIN)/2` TAVG fallback (`4,737` days) |
| **Combine: LOLE_U90 / Mean at X = 600 MW** | `0.9041` / `0.7629 days/year` | `0.9041` / `0.7629` | — | **EXACT** | Without TAVG fallback: `0.9037` / `0.7624` (`832.03 MW`) |
| **Combine: LOLE_U90 at X = 800 / 900 MW** | `0.1427` / `0.0436 days/year` | `0.1427` / `0.0436` | — | **EXACT** | Clean separation across the 0.10 threshold |
| **Combine: Normal UCB (600 MW / cont.)** | `0.8997` / `831.41 MW` | `0.8997` / `831.41 MW` | — | **EXACT** | Confirms 900 MW |
| **Combine: Bootstrap 4,000 (seed 20280915)** | `0.9006` / `832.17 MW` | `0.9006` / `832.17 MW` | — | **EXACT** | Confirms 900 MW (within 0.0005 / 0.04 MW across RNG draws) |

### A2. Verification of Every Valid Route, Wrong Approach, and Hurried Claim in `submission.md`

| Source in `submission.md` | Claimed Figure(s) | Independent Computation | Status |
|---|---|---|---|
| Step 1.2 hurried: nameplate thermal | `1,480.0 MW` | `1,480.00 MW` | **REPRODUCED** |
| Step 1.2 & Wrong #1 hurried: 2026 avg gas + 65 UGS − winter-avg citygate | `1,426.90 MW` | `1,426.90 MW` (`294.29 + 16 + 65 - 115.68`) | **REPRODUCED** |
| Step 1.3 & Wrong #1 claim: UGS tests `"below 8 PJ"` | Tests below 8 PJ | **0 rows < 8.0 PJ** (`min = 8.200 PJ`, `39.54–42.61 TJ/d` at `8.20–8.37 PJ`) | **FIX_NOW (factual wording)** |
| Step 2.2 hurried: Raw Weather-FE OLS | `4,519.35 MW` | `4,519.35 MW` | **REPRODUCED** |
| Step 2.2 hurried: Spot-price OLS | `-0.0486` | `-0.0486` (`exc_spot_150`, Year+Month FE) | **REPRODUCED** |
| Step 2.2 & Wrong #1: Hourly forced-trip 2SLS | `F = 140.2`, `-0.0237`, `4,530.48 MW` | `F = 140.2`, `-0.0237`, `4,530.48 MW` | **REPRODUCED** |
| Step 2.2–2.3 check: Mild-weather (`HDD <= 5.5`) HVDC drop | Obs `-180.1`, trip `-5.9`, 48h `-186.6` (`6.5` diff) | Obs `-180.14`, trip `-5.88`, 48h `-186.65` (`6.51` diff) | **REPRODUCED** |
| Step 3.2 hurried: Wet-winter empirical P95 | `853.41 MW` | `853.41 MW` (evening 17–20h wet-winter P95) | **REPRODUCED** |
| Step 3.2 & Wrong #1: Uncalibrated static-spec LP | `1,063.79 MW` | `1,063.79 MW` | **REPRODUCED** |
| Valid Route #1: Arps hyperbolic decline | `260.41 TJ/d`, `121.89 TJ/d`, `856.87 MW` | Exact at fixed `b = 0.10` (`260.41`, `121.89`, `856.87`); free-`b` NLS gives `257.59`, `119.07`, `840.88` | **FIX_NOW (state `b = 0.10`)** |
| Valid Route #2: UGS Quad / Power-law / Local-lin / Citygate Huber | `836.25` / `835.67` / `838.34` / `834.84 MW` | `836.25` / `835.67` / `838.34` / `834.84 MW` | **REPRODUCED (EXACT)** |
| Valid Route #3: 36h / 60h / Mild-only 2SLS | `-0.6982; 4812.50` / `-0.8243; 4854.57` / `-0.7267; 4818.22` | `-0.6982; 4812.50` / `-0.8243; 4854.57` / `-0.7267; 4818.22` | **REPRODUCED (EXACT)** |
| Valid Route #4: Quad weir / Local bin / Non-per 5d / 16-seg LP | `151.97; 806.78` / `152.18; 807.15` / `802.48` / `808.45` | `151.97; 806.77` / `152.18; 807.15` (loc-lin `H<=356.205`) / `802.47` / `808.45` | **FIX_NOW (bin label & range)** |
| Valid Route #4 claim: `CONT_REQ` in `805.38 to 857.16 MW` | `805.38 to 857.16 MW` | Step 3 alone: `831.77–837.75 MW`; all single-step valid routes: `809.03–856.24 MW` | **FIX_NOW (wrong range/attribution)** |
| Valid Route #5: Normal & Bootstrap (20280915) | `0.8997; 831.41` / `0.9006; 832.17` | `0.8994; 831.39` / `0.9001; 832.14` (within 0.0005/0.03) | **REPRODUCED** |
| Wrong Approach #1 combined | `LOLE_U90(600) = 0.0000`, `CONT_REQ = -298.1 MW` -> `0 MW` | `0.0000`, `-298.1 MW` -> `0 MW` | **REPRODUCED (EXACT)** |
| Wrong Approach #2: Price-cutoff `spot<=200` / P75 hydro | `4,608.2 MW` / `849.29 MW` | `4,608.18 MW` / `849.29 MW` | **REPRODUCED (EXACT)** |
| Wrong Approach #2: `"2026 minimum field gas"` (`1,104.5 MW`) + combined | `1,104.5 MW`, `LOLE(600)=0.0012`, `CONT_REQ=313.0` -> `400 MW` | Given `1,104.5`: `0.0012`, `312.9 MW` -> `400 MW`; **but `1,104.5 MW` requires unspecified inputs** (`min26_all+16+65-p90_cg = 1,104.45` vs clean `min26_noTA+16+Weym-OLS95 = 1,028.36`) | **FIX_NOW (specify exact components)** |

---

## Part B: Determinism & Adversarial Fork Battery

### B1. Deciding Steps & Independence Check
Three genuinely independent analytical steps feed `Combine`:
- **Independent Step 1 (Gas-to-power supply closure):** depends solely on `gas_field_production_2019_2026.csv`, `citygate_gas_deliveries_2021_2026.csv`, `ugs_withdrawal_telemetry_2021_2026.tsv`, and `thermal_unit_register.xlsx`. Outputs `P_gas_deliv = 833.88 MW`.
- **Independent Step 2 (Sustained-scarcity curtailment & 31-year NOAA demand):** depends solely on `gxp_hourly_demand_and_prices_2021_2026.csv`, `gxp_zone_daily_peak_2021_2026.csv`, `hvdc_outages_and_transfers_2021_2026.csv`, `noaa_nz_north_island_daily_1996_2026.csv`, and `ni_system_reliability_plan_2028.json`. Outputs `D_native(y, d)` and `P90 = 4,829.10 MW`.
- **Independent Step 3 (Dry-winter Waikato cascade dispatch):** depends solely on `waikato_hourly_telemetry_2021_2026.csv`, `waikato_station_specs.xlsx`, and `waikato_consent_rules.xml`. Outputs `P_waikato_sust = 808.19 MW`.

Getting any one step wrong never invalidates the inputs or computations of the other two steps.

### B2. Comprehensive Code-Executed Fork Table (45 Rows)

Every row below was executed end-to-end through the Combine LOLE solver (`work/fork_table_and_rivals.py`, `work/surgical_checks.py`).

| # | Step | Fork / Variant | Source | Key Figure(s) | In Band? | `LOLE_U90(600)` | `CONT_REQ` (MW) | Call | Pin / Status |
|---:|---|---|---|---|---|---:|---:|---|---|
| 0 | BASE | Author baseline (Exp log-OLS + Weymouth + All+WD OLS + 48h HVDC IV + Weir 1.5 + 10-seg periodic LP + `t_30`) | Author | `833.88 / 4829.10 / 808.19` | YES | `0.9041` | `832.05` | **900 MW** | Baseline |
| 1 | S1 | Field decline: Exponential NLS (excl. turnarounds) | Choice pt | `WH=256.62, MW=835.43` | YES | `0.8927` | `830.48` | **900 MW** | Valid — invariant |
| 2 | S1 | Field decline: Exponential WLS (36m half-life) | Choice pt | `WH=256.17, MW=832.85` | YES | `0.9111` | `833.06` | **900 MW** | Valid — invariant |
| 3 | S1 | Field decline: Arps hyperbolic (free `b`, NLS) | Choice pt | `WH=257.59, MW=840.88` | YES | `0.8547` | `825.02` | **900 MW** | Valid — invariant (`t^2` curvature `p=0.13–0.97` across all 6 fields) |
| 4 | S1 | Field decline: Arps hyperbolic (fixed `b=0.10`) | Box valid #1 | `WH=260.41, MW=856.87` | YES | `0.7510` | `809.03` | **900 MW** | Valid — invariant |
| 5 | S1 | Field decline: Arps hyperbolic (fixed `b=0.20` stress) | Stress test | `WH=264.05, MW=877.52` | NO | `0.6328` | `788.39` | 800 MW | **Ruled out by data**: `log(q) ~ t + t^2` shows zero positive curvature (`p=0.13–0.97`; 4/6 fields negative); free-`b` Arps estimates `b≈0` for 4/6 fields (`257.59 TJ/d`) |
| 6 | S1 | Field decline: Include planned turnaround months | Choice pt | `WH=251.39, MW=805.74` | NO | `1.1247` | `860.17` | **900 MW** | **Pinned out**: TOR Sec 2.1 `"excluding planned off-peak maintenance turnarounds"` |
| 7 | S1 | Citygate: Weekday-only OLS (`HDD16=9.50`) | You (first read) | `CG=174.76, MW=835.17` | YES | `0.8945` | `830.74` | **900 MW** | Valid — invariant |
| 8 | S1 | Citygate: Huber RLM (`all+WD`) | Box valid #2 | `CG=174.82, MW=834.84` | YES | `0.8969` | `831.07` | **900 MW** | Valid — invariant |
| 9 | S1 | Citygate: Cold-only weekday OLS (`HDD>=6.5`) | Choice pt | `CG=174.02, MW=839.38` | YES | `0.8650` | `826.52` | **900 MW** | Valid — invariant |
| 10 | S1 | UGS: Quadratic polynomial in working gas `V` | Box valid #2 | `MW=836.25` | YES | `0.8869` | `829.66` | **900 MW** | Valid — invariant |
| 11 | S1 | UGS: Power-law `a*(V - v0)^b` | Box valid #2 | `MW=835.67` | YES | `0.8910` | `830.23` | **900 MW** | Valid — invariant |
| 12 | S1 | UGS: Local linear (`V <= 10 PJ`) | Box valid #2 | `MW=838.34` | YES | `0.8723` | `827.57` | **900 MW** | Valid — invariant |
| 13 | S1 | UGS: Weymouth Day-5 min rate (vs 5-day mean) | Choice pt | `UGS=36.10, MW=831.74` | YES | `0.9192` | `834.17` | **900 MW** | Valid — invariant (`day1=36.85` to `end5=35.91` all in band) |
| 14 | S1 | UGS: Flat `65.0 TJ/d` nameplate | Box wrong #1 | `MW=973.65` | NO | `0.2646` | `692.25` | 700 MW | **Ruled out by data & TOR 2.1**: `ugs_withdrawal_telemetry` tested max drops to `39.54–42.61 TJ/d` at `8.20–8.37 PJ`; `thermal_unit_register.xlsx` notes 65 TJ/d is `"at full 14.0 PJ"` |
| 15 | S1 | Thermal: Apply `historical_eford` to gas+diesel | Choice pt | `MW=828.77` | YES | `0.9409` | `837.14` | **900 MW** | Valid/harmless — stays in band & calls 900 MW (TOR 2.1 converts gas at filed HR without EFORd derate) |
| 16 | S1 | Thermal: Fleet capacity-weighted avg heat rate | Choice pt | `MW=726.65` | NO | `1.9910` | `939.25` | 1000 MW | **Pinned out**: TOR Sec 2.1 `"at each unit's filed heat rate (GJ/MWh) in ascending heat-rate order"` |
| 17 | S1 | Thermal: Nameplate `1,480.0 MW` (no fuel limit) | Notes hurried | `MW=1480.00` | NO | `0.0001` | `185.91` | 200 MW | **Pinned out**: TOR Sec 2.1 physical gas closure |
| 18 | S2 | Rolling sustained price window: `24h` | Choice pt | `sl=-0.6557, P90=4802.47` | Sl edge | `0.7292` | `806.41` | **900 MW** | Calls 900 MW; HVDC spell diagnostic shows Day 2 (`-184.7 MW`) & post-Day 1 (`-110.2 MW`) inertia beyond 24h |
| 19 | S2 | Rolling sustained price window: `36h` | Box valid #3 | `sl=-0.6982, P90=4812.50` | YES | `0.7982` | `816.72` | **900 MW** | Valid — invariant |
| 20 | S2 | Rolling sustained price window: `54h` | Choice pt | `sl=-0.7920, P90=4841.96` | YES | `0.9976` | `844.46` | **900 MW** | Valid — invariant |
| 21 | S2 | Rolling sustained price window: `60h` | Box valid #3 | `sl=-0.8243, P90=4854.57` | YES | `1.0931` | `856.24` | **900 MW** | Valid — invariant |
| 22 | S2 | Rolling sustained price window: `72h` | Choice pt | `sl=-0.9122, P90=4882.18` | NO | `1.3711` | `886.83` | **900 MW** | Still calls 900 MW; over-smears 48h furnace ramp |
| 23 | S2 | Non-scarcity threshold: `NZD 140/MWh` | Choice pt | `sl=-0.7461, P90=4834.05` | YES | `0.9393` | `836.99` | **900 MW** | Pinned to 150 by TOR 2.2 & Plan JSON, yet invariant even at 140 |
| 24 | S2 | Non-scarcity threshold: `NZD 160/MWh` | Choice pt | `sl=-0.7605, P90=4824.28` | YES | `0.8705` | `827.25` | **900 MW** | Pinned to 150 by TOR 2.2 & Plan JSON, yet invariant even at 160 |
| 25 | S2 | IV: `hvdc_planned_derate_mw` (520 vs 0 MW) | Choice pt | `sl=-0.7529, P90=4829.10` | YES | `0.9038` | `832.03` | **900 MW** | Identical (derate is exact 520 MW on all 120 maint days) |
| 26 | S2 | IV: Mild-weather-only HVDC 2SLS (`HDD<=5.5`) | Box valid #3 | `sl=-0.7267, P90=4818.22` | YES | `0.8342` | `821.77` | **900 MW** | Valid — invariant |
| 27 | S2 | Controls: Linear `yr_t` instead of Year-FE in 2SLS | Choice pt | `sl=-0.7530, P90=4829.12` | YES | `0.9039` | `832.05` | **900 MW** | Valid — invariant |
| 28 | S2 | Controls: Year-FE extrapolated linearly to 2028 | Choice pt | `sl=-0.7529, P90=4829.47` | YES | `0.9057` | `832.36` | **900 MW** | Valid — invariant |
| 29 | S2 | Controls: Add `HDD^2` in 2SLS & projection | Choice pt | `sl=-0.7468, P90=4858.13` | YES | `0.9975` | `852.69` | **900 MW** | Valid — invariant (`HDD^2` insignificant, `p=0.132`) |
| 30 | S2 | Controls: Add `si_hydro_scarcity_index` in 2SLS | Choice pt | `sl=-0.7534, P90=4829.27` | YES | `0.9049` | `832.19` | **900 MW** | Valid — invariant (`corr(maint, si) = -0.030`) |
| 31 | S2 | Peak definition: `max(17..20)` vs `hour_18` | Choice pt | `sl=-0.7541, P90=4829.33` | YES | `0.9065` | `832.39` | **900 MW** | Valid — invariant (18:00 is max hour on 894/918 days) |
| 32 | S2 | Peak definition: `gxp_zone_daily_peak` 8-zone sum | Choice pt | `sl=-0.7575, P90=4829.44` | YES | `0.9062` | `832.26` | **900 MW** | Valid — invariant (`r = 0.9993` with `hour_18`) |
| 33 | S2 | Peak definition: `mean(17..20)` 4-hour average | Choice pt | `sl=-0.7564, P90=4687.51` | NO | `0.2720` | `693.67` | 700 MW | **Ruled out by standard practice & shipped control file**: daily-peak LOLE evaluates the peak hour (not 4h mean, which leaves 141 MW unserved at 18:00); `gxp_zone_daily_peak_2021_2026.csv` (`evening_peak_load_mw`) sums to `hour_18`/`max(17..20)` (`mean diff -0.61 MW`), NOT `mean(17..20)` (`median diff 109.05 MW`) |
| 34 | S2 | NOAA HDD: `weighted(station HDD)` vs `max(0,16-wTAVG)` | Choice pt | `P90=4829.10` | YES | `0.9038` | `832.03` | **900 MW** | Identical (on cold days all 6 stations < 16 C; `citygate` `ni_hdd16_degc` matches `max(0,16-wTAVG)` to `0.0005`) |
| 35 | S2 | Calendar DoW: 2028 calendar vs historical DoW | Choice pt | `P90=4829.10` | YES | `0.9045` | `833.65` | **900 MW** | Valid — invariant |
| 36 | S2 | Wrong: Raw Weather-FE OLS / Spot OLS / Forced-trip IV / Price-cutoff `<=200` | Box wrong #1–2 | `P90=4519–4608` | NO | `0.047–0.133` | `540–625` | 600–700 MW | **Ruled out by data check**: mild-weather (`HDD<=5.5`) HVDC maint shows `-180.1 MW` actual load drop vs `-5.9 MW` predicted by forced-trip IV (and collider truncation on `spot<=200`) |
| 37 | S3 | Taupo weir: Free-exp (`p=1.4965`) / Quad / Local-lin (`H<=356.205`) | Box valid #4 | `Q=151.97–152.70; WK=806.77–808.06` | YES | `0.905–0.914` | `832.16–833.45` | **900 MW** | Valid — invariant |
| 38 | S3 | Tailwater head loss: Power-inversion (`g=9.81`) | Choice pt | `TW=13.025%; WK=808.27` | YES | `0.9032` | `831.95` | **900 MW** | Valid — invariant (`g=9.80665` gives `807.91 MW`) |
| 39 | S3 | Cascade LP discretization: `6`, `16`, `32` segments | Box valid #4 | `WK=807.57 / 808.45 / 808.63` | YES | `0.901–0.908` | `831.59–832.65` | **900 MW** | Valid — invariant |
| 40 | S3 | Cascade horizon: Non-periodic 5d (`half/free`, `wrap/steady`) & Periodic 7d | Box valid #4 | `WK=796.91–816.78` (`7d=808.19`) | YES | `0.844–0.988` | `823.44–843.31` | **900 MW** | Valid — invariant (`NON_DEPLETING_PERIODIC` is also pinned in `waikato_station_specs.xlsx`) |
| 41 | S3 | Wrong: Infinite ponds (`854.9`) / Wet P95 (`853.4`) / Static LP (`1063.8`) | Box wrong #1–2 | `WK=853.4–1063.8` | NO | `0.076–0.624` | `576.4–786.8` | 600–800 MW | **Pinned out**: TOR Sec 2.3, `waikato_consent_rules.xml` live storage bounds, and dry-year 356.05 m sluice physics |
| 42 | CMB | Uncertainty bound: Normal (`z`), `ddof=0`, & Bootstrap 4,000 across 5 seeds (`20280915`, `42`, `20280101`, `999999`, `123456`) | Box valid #5 / Seeds | `U90(600)=0.8978–0.9019` | YES | `0.898–0.902` | `831.36–833.87` | **900 MW** | Valid — 100% seed-invariant across all 5 seeds |
| 43 | CMB | Propagate OLS demand `resid_sd=109.6 MW` into LOLE (`sigma=127.4 MW`) | Choice pt | `sigma=127.4 MW` | N/A | `1.1947` | `887.30` | **900 MW** | Pinned out by TOR Sec 3 (`sigma=65.0 MW`), yet STILL calls 900 MW! |
| 44 | **RIV** | **Strongest Rival A** (simultaneous rigorous non-author across all 3 steps + combine: free-`b` Arps + Huber CG + Quad UGS + `max(17..20)` + 2028 DoW + Free-exp Taupo + Power-inv TW + 32-seg LP + Bootstrap seed 42) | Strongest Rival | `Gas=844.2, P90=4829.3, WK=808.6` | YES | `0.8262` | `822.16` | **900 MW** | **Strongest Rival confirms 900 MW** |
| 45 | **RIV** | **Joint Extreme Defensible Combos** (Low-req: Arps-free + LocLin UGS + WD-OLS + 36h + 32-seg + Normal; High-req: WLS + Weym-D5 + 60h + 2028 DoW + Quad Taupo + `t_30`) | Joint stress | Low: `846.6 / 4812.5 / 808.6`; High: `830.7 / 4854.6 / 806.8` | YES | `0.7130` to `1.1337` | **`802.88` to `862.81`** | **900 MW** | **Even worst-case multi-step stacking stays strictly inside `(800, 900]` -> 900 MW** |

*(Scope exclusions check: `retail_icp_tariff_switches_2025_2026.csv` [828 rows], `commercial_ev_charger_sessions_2026.csv` [1,650 rows], and `residential_rooftop_pv_consents_2025.xlsx` [32 rows] were audited and confirmed to contain zero bulk-system parameters and to be explicitly pinned out of scope by `ni_winter2028_adequacy_tor.pdf` Section 1.)*

### B3. Convention Check, Prompt-Instruction Replay, Margin, Seeds, Anomalies, Giveaways
- **Convention check:** Every deciding convention is either **stated** (`ni_winter2028_adequacy_tor.pdf`, `ni_system_reliability_plan_2028.json`, `waikato_consent_rules.xml`, `thermal_unit_register.xlsx`, `waikato_station_specs.xlsx`) or **forced by data** (e.g., `max(0, 16 - wTAVG)` matches `citygate` `ni_hdd16_degc` to `0.0005`; `gxp_zone_daily_peak` forces single-hour evening peak; HVDC spell-day profile proves multi-day furnace inertia; `g = 9.81` matches station `gen_mw` with mean error `+0.004 MW`).
- **Prompt-instruction replay:**
  1. `"Does the budgeted 600 MW peaking program keep New Zealand's North Island grid within the 0.10 days per year Winter 2028/29 loss-of-load expectation bound across its 90 percent uncertainty interval?"` -> Literally answered (**No**, `0.9041 > 0.10`).
  2. `"Specify the minimum firm peaking capacity in 100 MW increments needed to clear that bar."` -> Literally answered (**900 MW**, continuous breakeven `832.05 MW`, 800 MW fails at `0.1427`, 900 MW clears at `0.0436`).
  3. `"Deliver a repeatable Python script, an Excel workbook, and a PowerPoint brief..."` -> Literally matched by the three named deliverables.
- **Population as named:** Pricing the literally named North Island bulk system across all 31 NOAA winters (1996–2026, 153 days/winter, 4,743 winter days) by the blocks' own steps yields the exact golden call (**900 MW**).
- **Margin robustness:** Continuous breakeven is **`832.05 MW`** against the `800 MW` lower block boundary (`+32.05 MW` cushion) and `900 MW` upper block boundary (`-67.95 MW` cushion). Across all single-step valid routes (`809.03` to `856.24 MW`, spread `47.21 MW`) and even across simultaneous worst-case multi-step defensible combinations (`802.88` to `862.81 MW`), **0 defensible variants cross 800 MW or 900 MW**. *(Note: margin to the 800 MW step boundary is `32.05 MW`, less than `2 × 47.21 MW`, so note under thin-margin awareness only — every defensible route stays strictly above 800 MW and strictly below 900 MW.)*
- **Reproducibility (random seeds):** Only the cross-check bootstrap uses randomness; seed `20280915` is explicitly stated in `submission.md`, and rerunning with 4 independent seeds (`42`, `20280101`, `999999`, `123456`) produces `LOLE_U90(600) ∈ [0.8978, 0.9019]` and `CONT_REQ ∈ [831.36, 833.87 MW]` -> **900 MW** on every seed.
- **Data anomalies:** `84 SENSOR_FREEZE` half-hour rows in GXP (`OK` = exact `22,032 = 6×153×24` grid), `96 SCADA_MAINT` rows in Waikato (`VALID` = exact `43,824` hourly grid), `33` planned gas turnaround months, `6` absent NOAA dates + `1` null-`TAVG` date (`2003-09-23` with valid `TMAX/TMIN`) — every anomaly has an explicit policy in TOR Sections 1–2.
- **Gates A–E Verdict:** Gate A (`PASS` on all graded outputs; 3 `FIX_NOW` prose/box accuracy edits), Gate B (`PASS` — every deciding fact & distinctive recommendation term grounded in inputs), Gate C (`PASS` — uniquely forced 900 MW across 45 forks & strongest rivals), Gate D (`PASS` — analytical difficulty only), Gate E (`PASS` — unambiguous decision and supplementary asks).

---

## Fix (Exact `FIX_NOW` Edits — `submission.md` Only)

- **`prompt.txt`:** None.
- **`input_files` (`target.zip`):** None.
- **`solution` (`submission.md` — 3 required `FIX_NOW` edits + 2 minor transparency notes):**
  1. **Fix factual `"below 8 PJ"` claim (Step 1.3 & Alternatives Wrong Approach #1):** Replace `"which test telemetry directly disproves below 8 PJ"` and `"Ahuroa UGS pressure tests below 8 PJ"` with `"which test telemetry directly disproves at low mid-winter inventory (8.20–9.00 PJ, where tested deliverability already drops to 39.5–45.4 TJ/day)"` (since `ugs_withdrawal_telemetry_2021_2026.tsv` has `min(working_gas_pj) = 8.200 PJ` and zero rows below `8.0 PJ`).
  2. **Make Wrong Approach #2's `1,104.5 MW thermal` shortcut uniquely reproducible (Alternatives Wrong Approach #2):** Replace `"paired with 2026 minimum field gas without decline projection (1,104.5 MW thermal)"` with the exact inputs that reproduce `1,104.5 MW` (`"paired with 2026 minimum field gas including turnarounds plus Kupe South-9 (258.42 TJ/day), 65.0 TJ/day nameplate UGS, and empirical P90 citygate demand (144.93 TJ/day) yielding 1,104.5 MW thermal"`), OR substitute the clean non-turnaround 2026 minimum (`1,028.4 MW`) and update the resulting Wrong Approach #2 LOLE/CONT_REQ accordingly.
  3. **Clarify Valid Routes #1 and #4 (Alternatives box):**
     - In Valid Route #1, specify `"Using Arps hyperbolic reservoir decline (fixed b = 0.10; free-b NLS yields 257.59 TJ/day and 840.88 MW)"` so `260.41 TJ/day` / `856.87 MW` is directly reproducible.
     - In Valid Route #4, replace `"local elevation bin (152.18 m3/s; 807.15 MW)"` with `"local linear boundary regression at 356.05 m (H <= 356.205 m; 152.18 m3/s; 807.15 MW)"`, and replace `"and keeps continuous required capacity in 805.38 to 857.16 MW (900 MW)"` with `"and keeps continuous required capacity in 831.8 to 837.8 MW (809.0 to 856.2 MW across all individual valid routes in Steps 1–3, all requiring 900 MW)"`.
  4. *(Optional clarity notes)*: In Step 1.3 note that `174.99 TJ/day` is the all-days OLS with weekday indicator (weekday-only OLS gives `174.76 TJ/day` -> `835.17 MW`, inside band); in Step 2.1 note the standard GHCN-Daily `(TMAX+TMIN)/2` fallback for missing `TAVG` yielding `4,737` observed days.
