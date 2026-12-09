In-house replay of the platform's Holistic Audit v6 (determinism mode, Pass 3), 2026-12-09; prompt.txt 688da6961046983ce3b5e53698aa820c, target.zip 9fc6f1c310df92c00840d880c4429af7, submission.md 898319fbbbea417021bf65c25822573e.

## Summary Verdict

- **Verdict:** DETERMINISTIC (Holistic Audit v6: correctness `correct`, determinism `pinned`; Gates A to E all PASS)
- **Disposition:** APPROVE (no must-fix items; no prompt, input-file, or solution-block edits required before platform runs)
- **Must-fix items:** None.
- **Improve (notes only, non-blocking):**
  1. Slatina's margin below the 1,710.0 thousand CZK/km-yr screen is 75.20 kCZK/km-yr at the point estimate (minimum 36.92 kCZK/km-yr across 343 independent Cartesian model combinations, 30.0 kCZK/km-yr across the author's 2,366 combinations, and 2.83 kCZK/km-yr even at the extreme upper corner of all three stated bands simultaneously). Zero defensible variants cross 1,710.0 (and Slatina stays at least 131.9 kCZK/km-yr below #4 Kamenice across all Cartesian combinations), so determinism passes cleanly; under Step 7 of the audit, because the point margin (75.20) is less than twice Slatina's full variant spread (143.85 kCZK/km-yr, spanning unpooled ceramic hazard ratio on the low end to Lognormal PM renewal on the high end), this is logged as a thin-margin note only.
  2. In `scada_hydraulic_halfday_2021_2026.csv`, leap year 2024 contains 730 half-days spanning `2024-01-01` through `2024-12-30` (including 29 February and omitting 31 December), matching the 730-half-day annual convention and reconciling to 2024 Financial Control totals in `historical_operating_summary_2021_2026.xlsx` within 0.0003 MWh. No graded 2027 figure is affected.
- **Isolation note:** Per Holistic Audit v6 and isolation Rule 3, this pass read only the isolated workspace created by `holistic.py` (`audit_prompt.md`, `manifest.json`, and the 15 unpacked files under `inputs/`) plus `guidelines/determinism_judge_system_prompt.md`. It did not read `task22/golden.zip`, `task22/golden/`, `task22/generator/`, `task22/DESIGN_NOTE.md`, `task22/figures.json`, `task22/effort.json`, `task22/pipeline.json`, `task22/metadata.json`, or any prior report (`determinism_check_report_pass2.md`). Deliverable wording alignment was therefore checked across `prompt.txt`, all 15 files in `target.zip`, and the written answer blocks in `submission.md` (Final Recommendation, Supplementary Questions, Step-by-Step, and Alternative Answers / Paths), not by opening `golden.zip`.

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. All four written answer blocks supplied in `audit_prompt.md` (Final Recommendation, Supplementary Questions 1 to 3, Step-by-Step Solution labeled with `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`, and Alternative Answers / Paths with 6 valid routes and 2 tempting wrong approaches) are populated with concrete computed values and bands for all eight loops.
2. **Inputs belong to this task:** PASS. All 15 files under `inputs/` belong to Moravske Teplarenske Site a.s. (MTS), the 2027 Schedule DH-7 thermal modernization allocation cycle closing 31 December 2026, and the eight Moravian secondary hot-water distribution loops (`Brezova`, `Bystrice`, `Dolina`, `Hradiste`, `Kamenice`, `Luhy`, `Skalka`, `Slatina`).

---

## Part A: Solution Correctness (Independent Derivation Before Comparison)

### A.1 Deciding Figures and Completeness

All deciding figures requested by the prompt and used in the recommendation have explicit values in the author's written answer:
- **Main decision (Final Recommendation & Combine):** Three awarded 2027 Schedule DH-7 thermal modernization slots clearing the 1,710.0 thousand CZK/km-yr screen (`Bystrice`, `Hradiste`, `Dolina`), official #4 runner-up (`Kamenice`), four deferred loops below screen (`Slatina`, `Luhy`, `Skalka`, `Brezova`), and the eight-loop combined burden `B_i` in kCZK/km-yr.
- **Supplementary Q1 / Prompt Ask 1 (Independent Step 1):** Projected 2027 normal-climate buried trunk conductive heat loss (`Q_cond_2027_i`) in GJ/yr for all 8 loops, with stated bands.
- **Supplementary Q2 / Prompt Ask 2 (Independent Step 2):** Projected 2027 low-temperature circulation pump electricity (`E_pump_2027_i`) in MWh/yr for all 8 loops, with stated bands.
- **Supplementary Q3 / Prompt Ask 3 (Independent Step 3):** Projected 2027 substation primary control-valve bypass thermal loss (`Q_bypass_2027_i`) in GJ/yr for all 8 loops, with stated bands.

### A.2 Data Cleaning and Financial Control Reconciliations

All cleaning rules in `mts_telemetry_and_dispatch_protocol.pdf` Section 2 and all control ties in `historical_operating_summary_2021_2026.xlsx`, `loop_asset_and_branch_register.xlsx`, and `schedule_dh7_tariffs_2027.xlsx` reproduced identically from raw inputs:

| Dataset | Raw Rows | Exact Dups Dropped | Non-Operating Exclusions | Legacy ERP Rows Mapped | Clean Rows | Control Tie Check |
|---|---:|---:|---:|---:|---:|---|
| `trunk_branch_thermal_telemetry_2019_2026.csv` | 26,950 | 184 (`VALID`) | 142 `TEST_FLUSH` | 13,312 (`JM-01..08`, `OLD-JM-*`) | 26,624 (64 branches x 416 wks) | Max loop-yr diff 0.0048 GJ (2-dec rounding); 2026 sum 152,307.444 GJ vs summary 152,307.44 GJ |
| `scada_hydraulic_halfday_2021_2026.csv` | 35,450 | 242 (`OK`) | 168 `CAL_CHECK` | 11,680 (`JM-01..08`, `DD.MM.YYYY`) | 35,040 (8 loops x 4,380 half-days) | Max loop-yr diff 0.0005 MWh (3-dec rounding); 2026 sum 11,511.151 MWh vs rounded summary sum 11,511.149 MWh; delivered GWh max diff 0.0049 |
| `substation_valve_visits_2021_2026.csv` | 11,523 | 138 (`COMPLETED`) | 94 `CANCELLED` | 3,796 (`JM-01..08`) | 11,291 (0 decommissioned) | Exact 0 diff on both `completed_valve_visits` and `bypassing_valve_visits` across all 48 loop-years |
| `substation_valve_register_2026.csv` | 2,514 | 0 | 114 `DECOMMISSIONED` | N/A | 2,400 (300/loop) | Active `connected_mw` sums match `Loop_Tariffs_2027` within 8e-6 MW; 100% match to last visit timestamp and valve series |
| `loop_asset_and_branch_register.xlsx` | 64 | 0 | 0 | 64 crosswalked | 64 (8/loop) | Branch length sums match `Loop_Tariffs_2027` `route_km` within 1e-6 km |
| `chmi_moravia_hydro_1997_2026.csv` | 4,680 | 0 | 0 | N/A | 4,680 (3 basins x 30 yrs x 52 wks) | Complete 1997 to 2026 panel, 0 NaNs |

Additionally, in `substation_valve_visits_2021_2026.csv`, the 1 July 2025 12:00 CET replacement mandate (`TD-2025-14`) holds with zero exceptions: before cutover, 7,528 `GEN1_BRASS -> GEN1_BRASS` and 1,254 `GEN2_CERAMIC -> GEN2_CERAMIC`; from cutover onward, 1,686 `GEN1_BRASS -> GEN2_CERAMIC`, 823 `GEN2_CERAMIC -> GEN2_CERAMIC`, and 0 `GEN1_BRASS -> GEN1_BRASS`. In clean SCADA, the hot-water mass-flow identity `mdot = Q_mw * (3600 / 4.186) / (T_sup - T_ret)` holds across all 35,040 rows (max rounding diff 0.033 tph) with minimum `T_sup - T_ret = 7.500` C.

### A.3 Independent Derivation vs Author Values (All 8 Loops)

1. **Independent Step 1 (`Q_cond_2027`, GJ/yr):**
   - From 2019 to 2026 telemetry merged to CHMI, `mean_water_temp_c` follows an exact basin-wide outdoor-reset curve `max(73.737001 - 0.945500 * air_temp_c, 60.5)` (max residual 0.00009 C; minimum `T_w - T_soil = 41.58` C, so the 20 C floor never binds).
   - Joint log-space NLS of `U_obs = Q_obs / (L_km * dT * 0.6048)` on exponentially weighted antecedent net recharge `P - PET` initialized to each basin's Year-1 (1997) mean recovers `tau = 19.531` weeks (author `19.53`), `s0 = 1.4707` mm/wk (`1.471`), `ws = 2.2569` mm/wk (`2.257`), and soil multipliers `ALLUVIAL_DUCT = 7.8154` (`7.815`), `ALLUVIAL_DIRECT = 2.1537` (`2.154`), `SANDY_LOAM = 0.6467` (`0.647`), `LIMESTONE_DRY = 0.0276` (`0.028`), with log-space RMSE 0.0458.
   - Chronological F1 holdout (fit 2019 to 2024, predict 2025 to 2026 annual loop conductive losses): reproduced loop-average rel MAE `0.0013` (author `0.0013`) vs 2019 to 2024 historical mean `1.5401` (`1.5401`), contemporaneous precipitation Q-space OLS `1.4120` (`1.4120`), U-space OLS `1.3703`, and scalar `P_test / P_train` precipitation ratio `0.2801` (`0.2801`).

2. **Independent Step 2 (`E_pump_2027`, MWh/yr):**
   - Joint NLS across all 35,040 clean SCADA half-days (including all 1,695 `plant_derate_flag = Y` winter boiler/CHP derate intervals) recovers `b0 = 42.490` C, `b1 = 11.007` C, `c0 = 63.334` C (author `63.33`), `c1 = 37.378` C (`37.38`), `s_pinch = 3.4626` C (`3.462`), `g_leg = 1.6297` (Dolina `gamma = 1.4342`, Brezova `1.5808`, Kamenice `0.0000`, matching author `1.434`, `1.581`, `0.000`), RMSE `0.7225` C. Fitting `dT_cap` freely yields `8.569` C (nearly identical to `8.5` C), and fitting the critical-load exponent freely yields `0.780`.
   - Per-loop log-space pumping power law `E_pump = 12 * (p0 + k_hyd * mdot^p)` with Duan smearing yields mean `p = 2.9420` (author `2.942`), log-RMSE `0.0416` to `0.0425`.
   - Chronological F2 holdout (fit 2021 to 2025, test on 288 cold derate rows in 2026): reproduced loop-average rel MAE `0.0280` (author `0.0281`) vs normal-regime cubic omitting derates `0.7063` (`0.7067`), constant delta-T scaling `0.8107` loop-avg / `0.8492` sum-ratio (`0.8428`), and flat return-temperature rule `0.7472` (`0.7019`).

3. **Independent Step 3 (`Q_bypass_2027`, GJ/yr):**
   - Competing-risk renewal MLE (Weibull PM `(k0, eta0)`, exponential fault onset `lam1` for `GEN1_BRASS` and `r_cer * lam1` for `GEN2_CERAMIC`, exponential reactive detection `nu1`) on the 8,891 completed spells originating on or after 1 January 2021 plus 2,400 right-censored open spells at 31 December 2026 converges cleanly (`L-BFGS-B`, `success = True`) to `r_cer = 0.1486` (author `0.149`), Hradiste `lam1 = 1.6793`, `nu1 = 0.0866`, `eta0 = 3.7431` (author `1.679`, `0.087`, `3.744`), Slatina `lam1 = 0.9350`, `nu1 = 1.1655`, `eta0 = 2.0456` (author `0.935`, `1.164`, `2.045`), and Skalka `nu1 = 15.5856` (author `15.577`).
   - Daily renewal propagation across the 365 days of 2027 with permanent `GEN1_BRASS -> GEN2_CERAMIC` conversion on service, weighted by `Seasonal_Schedule` and `bypass_intensity_gj_mw_day`, reproduces every loop within 0.003% to 0.30% depending on daily quadrature convention (exact Volterra midpoint, exact Volterra day-start, and daily Euler hazard stepping tightly bracket the author's figures).
   - Chronological F3 holdout (fit 2021 to 2025 visits and reconstructed 31 December 2025 open spells for all 2,400 active substations, predict 2026 bypassing visits and `GEN1 -> GEN2` conversions): reproduced combined rel MAE `0.0557` (`0.0883` bypassing visits, `0.0231` conversions, matching author's `0.0638` vs `0.7719` raw visit-rate scaling and `0.7210` static midpoint shares).

4. **Side-by-Side Comparison Table (Author vs Independent Reproduction):**

| Loop | Step 1 Author (GJ) | Step 1 Ours (GJ) | Step 2 Author (MWh) | Step 2 Ours (MWh) | Step 3 Author (GJ) | Step 3 Ours Volterra-Start / Euler (GJ) | Combine `B_i` Author | Combine `B_i` Ours | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Bystrice | 81,386.0 | 81,386.0 | 1,814.77 | 1,814.77 | 4,127.9 | 4,126.2 / 4,128.4 | 2,524.59 | 2,524.59 | Slot #1 (Agree) |
| Hradiste | 20,688.5 | 20,688.5 | 2,489.54 | 2,489.54 | 42,944.3 | 42,934.7 / 42,942.8 | 2,307.48 | 2,307.47 | Slot #2 (Agree) |
| Dolina | 34,672.0 | 34,672.0 | 7,648.73 | 7,648.74 | 3,999.5 | 3,996.0 / 4,000.1 | 2,223.13 | 2,223.13 | Slot #3 (Agree) |
| Kamenice | 52,604.9 | 52,604.8 | 2,543.01 | 2,543.01 | 1,879.6 | 1,874.7 / 1,887.7 | 1,808.48 | 1,808.48 | Runner-Up #4 (Agree) |
| Slatina | 26,063.8 | 26,063.7 | 1,615.19 | 1,615.18 | 23,648.1 | 23,620.2 / 23,650.2 | 1,634.80 | 1,634.80 | Deferred (Agree) |
| Luhy | 57,536.8 | 57,536.8 | 1,291.63 | 1,291.63 | 519.9 | 518.7 / 525.9 | 1,628.89 | 1,628.89 | Deferred (Agree) |
| Skalka | 30,126.4 | 30,126.4 | 2,648.40 | 2,648.39 | 1,560.8 | 1,556.1 / 1,589.0 | 1,368.13 | 1,368.13 | Deferred (Agree) |
| Brezova | 20,661.9 | 20,661.9 | 3,382.84 | 3,382.84 | 1,593.5 | 1,590.5 / 1,596.1 | 1,134.46 | 1,134.46 | Deferred (Agree) |

### A.4 Independent Verification of Pass 2's Alternative Answers / Paths Fix and Dolina Step 3 Band

Every updated figure in Alternative Answers / Paths Wrong Approach #2 and Dolina's Step 3 band verified cleanly from raw `target.zip` data:
1. **Slatina omitting 2027 ceramic conversions inside the renewal model (holding 2026-end `GEN1_BRASS` / `GEN2_CERAMIC` states fixed through 2027):**
   - Independent reproduction: `27,236.5 GJ/yr` (Volterra mid) / `27,245.7 GJ/yr` (Volterra start) / `27,303.2 GJ/yr` (Euler daily), tightly bracketing the author's **`27,273.2 GJ/yr`** within +/-0.11%.
   - Combined Schedule DH-7 burden for Slatina: `[718 * (26,063.8 + 27,273.2) + 3,610 * 1,615.19] / (1,000 * 25.4) = 1,737.28 kCZK/km-yr`, exact match to author's **`1,737.28 kCZK/km-yr`**, falsely clearing the 1,710.0 screen as #5 (behind #4 Kamenice `1,808.48`).
2. **Slatina ignoring the July 2025 ceramic replacement mandate altogether (holding the entire active fleet on pre-cutover `GEN1_BRASS` rates):**
   - Independent reproduction: `85,006.9 GJ/yr` (Volterra 365-step and 1,825-step) / `85,018.6 GJ/yr` (Volterra start), matching author's **`85,010.1 GJ/yr`** within 0.004%.
   - Combined Schedule DH-7 burden for Slatina: `[718 * (26,063.8 + 85,010.1) + 3,610 * 1,615.19] / (1,000 * 25.4) = 3,369.37 kCZK/km-yr`, exact match to author's **`3,369.37 kCZK/km-yr`**, lifting Slatina to #1 and flipping Top-3 to `Slatina, Bystrice, Hradiste`.
3. **Other Wrong Approach claims verified:**
   - Static 2026-end midpoint duration shares (2021 to 2026 spells originating >= 2021, split by `GEN1_BRASS` / `GEN2_CERAMIC`): reproduced Slatina **`37,154.8 GJ/yr`** (exact match) and burden **`2,016.61 kCZK/km-yr`** (exact match), flipping Top-3 to `Bystrice (2,520.70), Dolina (2,252.94), Slatina (2,016.61)`.
   - Raw 2024 to 2026 bypassing visit-rate scaling: reproduced Hradiste `6,151.0` to `6,631.1 GJ/yr` (author `6,158.2`), dropping Hradiste out of Top-3 and filing wrong slate `Bystrice, Dolina, Skalka`.
   - Step 1 dry 2024 to 2026 mean and contemporaneous precipitation OLS: reproduced Bystrice `33,580.4 GJ/yr` (exact), `68,557.3 GJ/yr` U-space OLS (exact), and `70,194.4 GJ/yr` Q-space OLS (exact); Step 2 omitting cold derates reproduced Dolina `2,424.54 MWh/yr` (within author's `2,421.67` to `2,425.71 MWh/yr`).
4. **Dolina Step 3 band `[3,800.0, 4,286.4]` verification:**
   - All 10 independent valid Step 3 variants land cleanly inside `[3,800.0, 4,286.4]`: Weibull 365-day (`3,993.5` mid / `3,996.0` start / `4,000.1` Euler), Weibull 1,825-step (`3,994.5`), Weibull 52-week (`3,978.8`), unpooled loop-specific `r_cer` (`4,231.4`), Weibull including left-truncated pre-2021 carry-in spells (`4,249.9`), Gamma PM (`4,191.1`), Lognormal PM (`4,251.7`), Piecewise 3-bin PM (`4,013.1`), and 3-seed Monte Carlo simulation (`4,000.6`, `3,991.8`, `4,018.3`).

### A.5 Internal Consistency

PASS. Every figure matches identically across Final Recommendation, Supplementary Questions, and Step-by-Step; the recommendation follows directly from the eight loop burdens and the 1,710.0 screen; every stated band exceeds +/-3% around its point estimate and contains every defensible variant computed. Minor observational note (not an error): in Alternative Answers / Paths Valid Route #3, unweighted raw-space OLS on `[1, m^3]` yields Dolina `7,314.47 MWh/yr` and `WLS(1/y)` yields `7,457.59 MWh/yr` versus the author's `7,393.39 MWh/yr` (all within ~1% and squarely inside Dolina's band `[7,262.23, 7,992.93]`).

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps

- **Committed answer:** Award the three 2027 Schedule DH-7 thermal modernization slots to **Bystrice (2,524.59)**, **Hradiste (2,307.48)**, and **Dolina (2,223.13)**; designate **Kamenice (1,808.48)** as official #4 runner-up clearing the 1,710.0 thousand CZK/km-yr screen; defer **Slatina (1,634.80)**, **Luhy (1,628.89)**, **Skalka (1,368.13)**, and **Brezova (1,134.46)** below screen; deliver the 8-loop 2027 projections for conductive heat loss (GJ), circulation pumping electricity (MWh), and substation control-valve bypass loss (GJ).
- **Deciding steps (three genuinely independent analytical steps):**
  - **Step 1 (Soil-moisture thermal conductivity under 30-year CHMI normal):** Separates Bystrice (#1) from dry-period 2024 to 2026 readings or contemporaneous precipitation OLS.
  - **Step 2 (Cold boiler-derate return-temperature pinch + Darcy-Weisbach pumping under 2027 low-T supply schedule):** Separates Dolina (#3) from normal-regime pumping extrapolation omitting winter derates.
  - **Step 3 (Competing-risk renewal inversion of inspection bias + staggered 2027 `GEN1 -> GEN2` ceramic conversions):** Separates Hradiste (#2) from raw visit-rate scaling and keeps Slatina (#5, deferred) below 1,710.0 against static midpoint shares, no-2027-conversion models, or pre-cutover `GEN1` models.

### B.2 Alternatives Table (Deciding Steps)

| Alternative | Source | Reproduced Figure and Call (Code) | Pin (Quoted or Data/Standard) | Class (Step 5) |
|---|---|---|---|---|
| **Step 1:** Untransformed raw-space NLS (`v02_untransformed_nls`) | Box valid route | Bystrice `81,475.4 GJ` (author `81,482.4`); all 8 loops in band; same slate (`Bystrice, Hradiste, Dolina`; #4 `Kamenice`) | Valid route (inside band, same call) | Valid variant |
| **Step 1:** Tanh saturation (`v03`) or 28-wk rolling MA (`v13`) | Box valid route | Tanh Bystrice `81,379.0 GJ`; MA-28wk Bystrice `80,292.5 GJ` (author `80,296.6`); all 8 loops in band; same slate | Valid route (inside band, same call) | Valid variant |
| **Step 1:** Nonparametric B-spline on EWMA(20) or HistGBR on multi-window MAs (8 to 52 wk) | Choice point (independent) | B-spline Bystrice `81,323.7 GJ`, Luhy `57,485.3`; HistGBR Bystrice `82,281.2 GJ`, Luhy `58,052.8`; all 8 loops in band; same slate | Valid route (inside band, same call) | Valid variant |
| **Step 1:** Recent 2024 to 2026 dry mean or contemporaneous precipitation OLS (U-space / Q-space) | Box wrong approach #1 | Dry mean Bystrice `33,580.4 GJ`; contemp OLS Bystrice `68,557.3` (U) / `70,194.4` (Q) GJ; flips slate when combined with Step 2/3 shortcuts | Stated pin: `schedule_dh7_capital_standard.pdf` Sec. 3.1 ("30-year CHMI archive spanning 1997 through 2026 (equal-year average across all 30 years)"); field physics (subsurface moisture diffusion lag `tau = 19.53` wk) + F1 check (`1.5401` / `1.4120` vs `0.0013`) | Stated / Standard |
| **Step 1:** Mean-climate-first (average 30-yr weekly CHMI weather before evaluating nonlinear `U(S)`, Jensen's inequality) | Choice point (independent) | Bystrice `86,937.7 GJ`, Dolina `36,786.0`, Luhy `61,792.3` (pushes Luhy `B` to `1,736.3` > `1,710`, though Top-3 and #4 unchanged) | Stated pin: `schedule_dh7_capital_standard.pdf` Sec. 3.1 ("equal-year average across all 30 years for each loop's river basin") means average of 30 annual losses; field standard practice (evaluating a nonlinear saturating response at mean climate violates Jensen's inequality) | Stated / Standard |
| **Step 1:** Hypothetically couple Step 2's 2027 low-T supply schedule into Step 1 `mean_water_temp_c` | Choice point (independent) | Shifts Bystrice `Q_cond` ~-4.9% (`~77,418 GJ`), yet Top-3 (`Bystrice 2,418.5`, `Hradiste 2,280.0`, `Dolina 2,190.6`), #4 (`Kamenice 1,797.6`), and deferred set (`Slatina 1,598.4`, `Luhy 1,552.4`) are unchanged | Stated & forced pin: `schedule_dh7_capital_standard.pdf` Sec. 3.1 pins Step 1 to the 52-week 30-yr CHMI archive whereas Sec. 3.2 attaches the 730-half-day 2027 low-T schedule exclusively to Step 2; in raw telemetry, `mean_water_temp_c` has 0.0000 C loop variance within each basin and zero response to SCADA winter derates | Stated / Forced |
| **Step 2:** Fixed cubic `p = 3.0` (raw OLS / log NLS), piecewise hinge (`v05`), unpooled loop `gamma_i` (`v08`), fitted `dT_cap = 8.57`, `dT_cap = 7.5`, free `crit_exp`, quadratic `T_ret_base`, 2023 to 2026 post-ERP only | Box valid routes + choice points | Dolina ranges `7,303.85` (hinge) and `7,314.47` (raw OLS `p=3`) to `7,950.67` (log NLS `p=3`), unpooled `7,594.48`, post-ERP `7,621.59`; all 8 loops in band; same slate | Valid routes (all inside bands, same call) | Valid variant |
| **Step 2:** Pooled nonparametric HistGBR for `T_ret(u, T_sup, f_leg)` + Darcy-Weisbach pump law | Choice point (independent) | Dolina `7,385.25 MWh`, Brezova `3,116.22 MWh`, Bystrice `1,893.09 MWh`; all 8 loops in band; same slate | Valid route (inside band, same call) | Valid variant |
| **Step 2:** Omit cold boiler-derate rows (`plant_derate_flag = Y`) or use constant delta-T / flat `T_ret` | Box wrong approach #1 | Omit-derates Dolina `2,424.54 MWh` (free `p`) / `2,475.31` (cubic); const-dT `1,613.89`; drops Dolina out of Top-3 | Stated & standard pin: `schedule_dh7_capital_standard.pdf` Sec. 3.2 ("under the filed 2027 low-temperature supply schedule") operates inside the historical derate temperature regime (`92.4` C winter vs `107.5` C historical normal, `90.4` C derate); standard practice forbids discarding the only observed overlap with the target regime + F2 check (`0.7063` to `0.8492` vs `0.0280`) | Stated / Standard |
| **Step 2:** Zero-intercept cubic pump fit (`p0 = 0`) or direct tree ML bypassing mass-flow balance | Choice point (independent) | `p0 = 0` gives Dolina `7,073.92 MWh`, Bystrice `1,574.17 MWh`; direct HistGBR over-extrapolates Dolina to `8,321.22` (Top-3 and #4 still unchanged) | Forced & stated pin: `p0 = 0` underpredicts low-flow summer SCADA pumping by 62% to 84% systematically (violates raw data intercept `p0 = 0.014` to `0.028` MW); `mts_telemetry_and_dispatch_protocol.pdf` Sec. 4 states the exact mass-flow energy balance (`3,600 / 4.186`) violated by direct tree regression | Stated / Forced |
| **Step 3:** Gamma PM (`v02`), Lognormal PM (`v03`), Piecewise 3-bin PM (`v04`), Weekly 52-step propagation (`v10`), Unpooled `r_cer`, Left-truncated carry-ins included via conditional likelihood | Box valid routes + choice points | Hradiste `40,513.5` (unpooled `r_cer`) to `43,575.0` (Lognormal); Slatina `20,348.1` to `24,791.0`; Dolina `3,978.8` to `4,251.7`; all 8 loops in band across all 6 variants; same slate | Valid routes (all inside bands, same call) | Valid variant |
| **Step 3:** Raw 2024 to 2026 bypassing visit-rate scaling | Box wrong approach #2 | Hradiste `6,151.0` to `6,631.1 GJ` (author `6,158.2`), dropping Hradiste to #8 and flipping Top-3 to `Bystrice, Dolina, Skalka` | Standard practice: length-biased / state-dependent inspection bias (unmanned Hradiste has `nu1 = 0.087/yr` vs manned Skalka `15.58/yr`, so raw visit counts severely invert true bypassing prevalence) + F3 check (`0.7719` vs `0.0557-0.0638`) | Standard |
| **Step 3:** Static 2026-end midpoint duration shares | Box wrong approach #2 | Slatina `37,154.8 GJ` (`B = 2,016.61`), flipping Top-3 to `Bystrice, Dolina, Slatina` | Stated pin: `schedule_dh7_capital_standard.pdf` Sec. 4 ("continued conversion of remaining GEN1_BRASS units serviced during 2027") + standard renewal theory (midpoint assumption fails under reactive detection) + F3 check (`0.7210` vs `0.0557-0.0638`) | Stated / Standard |
| **Step 3:** Renewal MLE omitting 2027 `GEN1 -> GEN2` conversions, or ignoring July 2025 mandate altogether (all-`GEN1`) | Box wrong approach #2 (Pass 2 fix) | No-2027-conv Slatina `27,236.5` to `27,303.2 GJ` (author `27,273.2`, `B = 1,737.28` falsely > `1,710.0` as #5); all-`GEN1` Slatina `85,006.9` to `85,018.6 GJ` (author `85,010.1`, `B = 3,369.37`, wrong Top-3 `Slatina, Bystrice, Hradiste`) | Stated pin: `schedule_dh7_capital_standard.pdf` Sec. 4 verbatim ("effective 12:00 CET on 1 July 2025, every legacy brass-seat primary control valve (GEN1_BRASS) serviced during any substation visit is permanently replaced with a ceramic-cartridge primary control valve (GEN2_CERAMIC)... Projections for 2027 must reflect active substation valve configurations as of 31 December 2026 and continued conversion of remaining GEN1_BRASS units serviced during 2027") | Stated |

**Result of Pinning & Convention Check (Steps 4 and 5):** Every answer-changing or band-escaping alternative has an explicit quoted regulatory pin in `schedule_dh7_capital_standard.pdf` / `mts_telemetry_and_dispatch_protocol.pdf`, a forced data identity, or textbook domain standard practice. Zero `NO PIN FOUND`, zero `unstated`, and zero `contradicted` deciding rules exist.

### B.3 Prompt-Instruction Replay, New Prompt Literal-Reading Audit, and Wording Alignment (Critical Questions 1, 2, 4)

The rewritten `prompt.txt` (537 characters, 91 words) contains five sentences. Replaying every sentence literally:

1. **"Where should Moravske Teplarenske Site place its three 2027 Schedule DH-7 modernization slots among loops clearing 1,710 thousand CZK per route kilometer, and which loop is runner-up?"**
   - *Literal solver behavior:* Consults the governing standard `schedule_dh7_capital_standard.pdf` (`Schedule DH-7: 2027 Thermal Modernization Allocation Standard`), applies the Section 1 scope exclusions (excluding CHP fuel mix, customer billing arrears, and service van mileage), computes the Section 2 identity `B_i = [p_heat_i * (Q_cond_2027_i + Q_bypass_2027_i) + p_elec_i * E_pump_2027_i] / (1,000 * L_km_i)` using `schedule_dh7_tariffs_2027.xlsx`, ranks all eight loops descending against the Section 2 and Section 5 inclusive screen `1,710.0 thousand CZK per route kilometer-year`, awards the Top-3 clearing loops (`Bystrice`, `Hradiste`, `Dolina`), names #4 clearing loop (`Kamenice`) as official runner-up, and defers loops below 1,710.0 (`Slatina`, `Luhy`, `Skalka`, `Brezova`).
   - *Did cutting the formula walkthrough and conditioning phrases open ANY fork?* **NO.** Naming "2027 Schedule DH-7 modernization slots" and "loops clearing 1,710 thousand CZK per route kilometer" directly invokes `schedule_dh7_capital_standard.pdf`, where Sections 1 to 5 explicitly pin 100% of the WHAT: the exact burden formula `B_i`, the inclusive 1,710.0 kCZK/km-yr screen, Top-3 + #4 runner-up + deferral, the 30-year 1997 to 2026 CHMI equal-year normal for `Q_cond_2027_i` (Sec. 3.1), the 730 half-days under `supply_temp_schedule_2027.xlsx` for `E_pump_2027_i` (Sec. 3.2), and the 365-day seasonal schedule plus July 2025 TD-2025-14 ceramic replacement mandate and ongoing 2027 conversions for `Q_bypass_2027_i` (Sec. 3.3 and Sec. 4). No competing regulatory document or alternative 2027 weather/tariff schedule exists in `target.zip`.
   - *Author alignment:* Exact match.

2. **"Our planning system takes a CSV with one row per loop."**
   - *Literal solver behavior:* Delivers a CSV table with 8 data rows (one row per active loop) containing the requested 2027 loop-level loss figures (and burden/allocation fields as appropriate), without requiring a brittle undocumented filename.
   - *Author alignment:* Written Final Recommendation names `schedule_dh7_conformed_loops_2027.csv` as the conformed loop-level loss schedule (consistent; `golden.zip` not inspected per isolation rule).

3. **"For each loop, I need 2027 buried trunk heat loss in GJ and circulation pump electricity in MWh."**
   - *Literal solver behavior:* Computes `Q_cond_2027_i` (Schedule DH-7 Sec. 3.1, "thermal energy dissipated through buried trunk pipe insulation across all active loop branches", GJ/yr) and `E_pump_2027_i` (Schedule DH-7 Sec. 3.2, "electrical energy drawn by secondary loop circulation pumps", MWh/yr) for all eight loops.
   - *Wording alignment:* "buried trunk heat loss in GJ" matches `schedule_dh7_capital_standard.pdf` Sec. 3.1 ("buried trunk pipe insulation", GJ/yr) and `mts_telemetry_and_dispatch_protocol.pdf` Sec. 3 ("buried trunk branches", GJ) and `submission.md` Supp Q1. "circulation pump electricity in MWh" matches Sec. 3.2 ("circulation pumps", MWh/yr), `mts_telemetry_and_dispatch_protocol.pdf` Sec. 4 ("circulation pump electrical draw in MWh"), and `submission.md` Supp Q2. Zero ambiguity.

4. **"I also need each loop's 2027 heat loss from bypassing substation control valves in GJ."**
   - *Literal solver behavior:* Computes `Q_bypass_2027_i` (Schedule DH-7 Sec. 3.3, "thermal energy lost through primary control valves operating in a bypassing state across all active building substations", GJ/yr, incorporating Sec. 4's July 2025 mandate and 2027 conversions) for all eight loops.
   - *Wording alignment:* Matches Sec. 3.3, Sec. 4, `mts_telemetry_and_dispatch_protocol.pdf` Sec. 5 ("substation primary control valves... found bypassing"), and `submission.md` Supp Q3. Zero ambiguity.

5. **"The slot decision and the numbers behind each loop go in a spreadsheet opening on the awarded loops and runner-up."**
   - *Literal solver behavior:* Delivers a workbook (`.xlsx`) whose opening tab presents the slot decision (awarded loops Bystrice, Hradiste, Dolina and runner-up Kamenice) alongside the supporting numbers behind each loop (`B_i`, `Q_cond_2027`, `E_pump_2027`, `Q_bypass_2027`, tariff inputs).
   - *Wording alignment:* Written Final Recommendation names `mts_2027_modernization_slate.xlsx` opening on the Modernization Slate tab linked to all three subsystem sheets (consistent; note "modernization slate" does not appear in `target.zip` and is strictly a workbook/tab label, not a graded action term in paragraph 1 of Final Recommendation).

6. **v6 Rubric Alignment Check (Critical Question 4):**
   - The 537-character prompt explicitly asks for the single main slot decision + runner-up (**15% REC**) AND explicitly requests all three independent loop-level 2027 figures with exact units (**25% S1** buried trunk heat loss in GJ; **25% S2** circulation pump electricity in MWh; **25% S3** bypassing substation control-valve heat loss in GJ) plus the two concrete deliverables with clear structural asks (**10% IF**).
   - Pairwise independence verified: Step 1 (trunk telemetry + branch register + 30-yr CHMI hydro), Step 2 (SCADA half-day hydraulics + 2027 low-T schedule + legacy radiator shares), and Step 3 (substation valve visits + active register + 365-day seasonal schedule + bypass intensity) share zero intermediate quantities; getting any one step wrong never invalidates either of the other two steps. The v6 rubric maps cleanly to **15 REC + 25 S1 + 25 S2 + 25 S3 + 10 IF = 100**.

### B.4 Margin Analysis (Step 7)

Across 343 independent Cartesian combinations (7 valid Step 1 x 7 valid Step 2 x 7 valid Step 3 variants, including nonparametric B-spline and HistGBR variants, raw/log NLS, tanh, MA-28wk, hinge, unpooled `gamma`, fixed cubic, unpooled `r_cer`, left-truncated carry-ins, Gamma, Lognormal, and Piecewise 3-bin PM):
- **Top-3 flips:** 0 / 343 (author: 0 / 2,366).
- **Runner-up (#4) flips:** 0 / 343 (author: 0 / 2,366).
- **Screen-clearing set flips (`>= 1,710.0`):** 0 / 343 (author: 0 / 2,366).
- **#3 Dolina vs #4 Kamenice cutoff:** Point gap `414.65 kCZK/km-yr` (`2,223.13` vs `1,808.48`); minimum Cartesian gap `347.65` (author `324.9`); even opposite extreme corners of all 24 stated bands leave a `+254.48` gap (`Dolina lo 2,126.74` vs `Kamenice hi 1,872.26`). Exceeds twice the combined variant spread -> robust margin.
- **#4 Kamenice vs 1,710.0 screen:** Point margin `+98.48 kCZK/km-yr`; minimum Cartesian margin `+95.01` (`[1,805.01, 1,821.45]`, spread `16.44`); worst-case band corner `+42.78` (`1,752.78`). Exceeds twice the spread -> robust margin.
- **#5 Slatina vs 1,710.0 screen:** Point margin `-75.20 kCZK/km-yr`; Cartesian range `[1,529.23, 1,673.08]` (spread `143.85`, minimum margin below screen `36.92`; author `30.0`); worst-case upper band corner `1,707.17` (still below `1,710.0`). Zero variants cross the line; because `75.20 < 2 * 143.85`, logged as a non-blocking thin-margin note under `improve`. (Luhy #6 stays in `[1,603.05, 1,647.00]`, at least `63.00` below `1,710.0`, worst-case band corner `1,683.66`.)

### B.5 Reproducibility, Data Anomalies, Giveaways, and Hygiene (Steps 9 to 11 + Gates A to E Supplement)

- **Reproducibility (Step 9):** Primary solution uses deterministic optimization (NLS, L-BFGS-B MLE) and deterministic daily renewal propagation with zero randomness. Testing an independent Monte Carlo implementation of Step 3 across three random seeds (`101`, `202`, `303`; 1,000 simulated paths per substation) kept all 8 loops within ~0.5% of the deterministic expectation and squarely inside every stated band (e.g., Hradiste `42,812.0`, `42,985.5`, `43,007.2`; Slatina `23,668.0`, `23,537.6`, `23,775.5`; Dolina `4,000.6`, `3,991.8`, `4,018.3`), preserving the exact call across all seeds.
- **Data anomalies (Step 10):** Every anomaly (exact duplicate rows `184/242/138`, non-operating statuses `TEST_FLUSH`/`CAL_CHECK`/`CANCELLED`/`DECOMMISSIONED`, pre-2023 `JM-01..08` legacy codes and Czech `DD.MM.YYYY` dates) is governed explicitly by `mts_telemetry_and_dispatch_protocol.pdf` Sec. 2 and reconciles cleanly to `historical_operating_summary_2021_2026.xlsx`. Zero negative/zero losses, zero broken valve visit chains (`prev_visit_timestamp` and `valve_series_before` match prior visit 100%), zero post-2026 timestamps, zero ID overlaps between operating and excluded records.
- **Giveaways & Distinctive Vocabulary (Step 11 + Gate B):** PASS. Zero giveaways, zero scripts, zero golden figures leaked in any input file (numeric hits in CSVs verified as unrelated floating-point decimal digits). Full grep across all 15 files (including XLSX XML and PDF text) confirms every decisive action term in Final Recommendation paragraph 1 (`Schedule DH-7`, `thermal modernization`, `modernization slots`, `efficiency screen`, `runner-up`, `defer`, all 8 loop names, `1,710`) appears verbatim in `schedule_dh7_capital_standard.pdf`.
- **Files / Hygiene:** PASS. 15 input files spanning 3 distinct formats (8 CSV, 5 XLSX, 2 PDF); realistic operational artifacts with 3 out-of-scope distractors explicitly excluded by Sec. 1; zero authoring/benchmark disclosures (`synthetic`, `benchmark`, `generated`, `golden`, `stump`, `rubric` all 0 hits); LibreOffice Writer 24.2 PDF metadata and Excel properties carry consistent in-fiction author names (`Antonin Kratochvil`, `Helena Petrova`, `Jan Kraus`) and temporally coherent timestamps (November 2026 to early January 2027).

---

## Final Decision

- **Verdict:** **DETERMINISTIC** (Audit correctness: `correct`; Audit determinism: `pinned`; Gates A to E: PASS)
- **Disposition:** **APPROVE** (zero must-fix items; ready to proceed without edits).
- **Fix location:** `none`.
