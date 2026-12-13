# Holistic Audit v6 Determinism Check (Pass 2): task22

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, plus Gates A to E), 2026-12-13.
Workspace manifest md5s: `prompt.txt` `343c247db15f7be1c51b38bda4153f81`, `target.zip` `b13288ac0310b2397b4d327d299fe646`, `submission.md` `39890ea0267a996ec85f93e28d28e7df` (`input_files`: 12; `prompt_rewritten`: false).

## Summary Verdict

- **Verdict:** `DETERMINISTIC` (the 2028 mobilization call and all 12 monthly decisions are uniquely forced by `prompt.txt` and `target.zip`, with 0 flips across all defensible estimators and a `+6.68 pp` / `-6.23 pp` worst-case buffer around the 85.0% ceiling; 1 printed supplementary band in `submission.md` under-covers the strongest Step 1 rival and requires an answer-block band update only)
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`: widen the upper bound of `1d. July 2028 Urban Cable` from `332.2` to `340.0` to admit Joint ADMS+SCADA latent capture-probability Poisson MLE, add that route to `Alternatives` valid route #1, and add four brief rebuildability clarifications in `Step-by-Step`; zero edits to `prompt.txt`, zero edits to `target.zip`, zero changes to any primary golden figure)
- **correctness:** `correct`
- **figures_checked:** `64` (main call, all 12 monthly utilization load shares, 12 supplementary point estimates, 11 reconciliation counts, 14 Step-by-Step diagnostics and coefficients, 2 hurried shortcut combine paths, 12 listed alternative route figures)
- **mismatches:** `0` (all 64 checked primary, diagnostic, and shortcut figures reproduce from `inputs/` within reported rounding; see rebuildability notes for undocumented tuning parameters on Step 1 trimmed WLS and Step 3 seasonal-Ridge, both well inside bands)
- **decision_reproduces:** `yes` (first reach 85.0% in July 2028; mobilize mutual-aid crews in July, November, and December 2028; hold internal crews in all other nine months)
- **determinism:** `pinned` for the main call and 11 of 12 supplementary bands; 1 printed band (`1d. July 2028 Urban Cable`, `293.4 to 332.2`) under-covers the strongest Step 1 rival (Joint ADMS+SCADA Poisson MLE: `335.4 to 339.0` across three specifications, all preserving the exact call `Jul 93.97%, Oct 77.28%, Nov 106.66%, Dec 107.38%`), settled in the answer blocks by widening `1d` to `293.4 to 340.0`
- **unpinned_forks:** `1` graded-figure band fork only (`0` call-flipping forks):
  - Step 1 Joint ADMS+SCADA latent capture-probability Poisson MLE (`p_{c,m}` UTC: `Ann A 3,078.8, Ann U 1,811.9, Nov A 439.3, Jul U 339.0`; `p_{c,m}` Europe/Vienna local TZ: `Jul U 338.9`; constant `p_c`: `Ann A 3,098.9, Ann U 1,795.7, Nov A 440.0, Jul U 335.7`; era-specific `p_{c,era}`: `Ann A 3,101.1, Ann U 1,794.6, Nov A 440.9, Jul U 335.4`; call unchanged: `July, November, December 2028`). All three specifications land inside `1a`, `1b`, and `1c`, and exceed `1d`'s printed upper bound `332.2` by `3.2 to 6.8` faults with no refuting figure in the pack. Settled by widening `1d` band to `293.4 to 340.0` (still `221.4` faults below pro-rata ADMS `561.4`).
- **giveaways:** `none` (0 giveaways across all 12 files, PDF metadata, workbook XML/properties, SQLite schema/values; 0 unreachable Gate B action terms; 0 template-boilerplate markers)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (deliverables + 12 sub-items with bands), Step-by-Step (Independent steps 1 to 3 + Combine), and Alternatives (3 valid-route groups + 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task:** PASS. All 12 shipped files match Steiermark Netzbetrieb GmbH (32 Styrian 110/20 kV substations, 16 field depots, 2022-2026 closed operational archives, 2028 network and roster plan, and `STNB-OPS-2028-MA`).

---

## Part A: Solution Correctness (Independent Derivation vs Author)

Every figure below was derived directly from the 12 extracted files in `inputs/` via pure Python (`python3 -I`) before comparison against `submission.md`.

### 1. Independent Step 1: 2028 Sustained Physical Fault Arrivals (`stnb_grid_operations.sqlite`, `stnb_2028_network_and_roster_plan.xlsx`)
- **Archive reconciliation:** `substation_circuit_inventory` and `scada_monthly_trips` join 1-to-1 on 1,920 closed substation-months (32 substations x 60 months, `2022-01` to `2026-12`, 0 nulls). Exact identity `total_breaker_trips == momentary_reclose_trips + sustained_fault_trips` holds across all 1,920 rows: `55,836 = 22,069 + 33,767`. `oms_adms_fault_tickets` holds `15,764` tickets (`7,225` `OMS_LEGACY` in minutes before `2024-07-01` + `8,539` `ADMS_V4` in UTC ISO-8601 seconds from `2024-07-01` onward, matching `it_systems_changeover_bulletin_2025.txt` Sec 1), capturing `46.68%` of sustained physical faults (`0` rows exceed SCADA totals under UTC; `9` substation-months have `0` tickets).
- **2028 planned circuit-km:** Sheet `2028 Substation Circuit Plan` sums exactly to `10,800.0` km Alpine Overhead, `10,400.0` km Valley Overhead, `9,600.0` km Urban Cable (`30,800.0` km total), matching `STNB-OPS-2028-MA` Sec 2.
- **Primary Poisson-variance WLS / exact identity-link Poisson MLE (`E[Y] = X beta`):**
  - `1a. Annual Alpine Overhead`: derived `3,062.07` vs author `3,062.1` (AGREE).
  - `1b. Annual Urban Cable`: derived `1,812.846` vs author `1,812.8` (AGREE).
  - `1c. November 2028 Alpine Overhead`: derived `445.96` vs author `446.0` (AGREE).
  - `1d. July 2028 Urban Cable`: derived `322.46` vs author `322.5` (AGREE).
  - Annual Valley Overhead (supporting): derived `2,225.59` vs author `2,225.6` (AGREE).
- **Hurried pro-rata shortcut & diagnostics reproduced:**
  - Pro-rata substation-month gross-up: Annual Alpine `1,420.94` (`1,420.9`), Nov Alpine `219.72` (`219.7`), Annual Urban `3,061.70` (`3,061.7`), Jul Urban `561.35` (`561.4`) (ALL AGREE).
  - Top-half (16 substations) vs bottom-half (16 substations) ranked by Alpine overhead share: unweighted mean of substation 60-month Urban pro-rata rates is `4.2098` vs `2.4416`, gap `+1.7682` vs author `+1.768` (AGREE; km-weighted sum/sum gap is even larger at `+1.9658`).
  - Nov-Dec SCADA prediction RMSE: pro-rata `10.3634` (`10.363`), Poisson noise floor `sqrt(mean(mu)) = 5.0528` (`5.053`), primary PMLE `5.0517` (`5.052`) (ALL AGREE).

### 2. Independent Step 2: Mandatory 2028 100%-Deployment RFI-Kit Restoration Durations (`work_order_dispatch_archive_2022_2023.csv`, `work_order_dispatch_revisions_2024_2026.jsonl`, `stnb_2028_network_and_roster_plan.xlsx`)
- **Archive reconciliation:** `11,338` settled 2022-2023 work orders (0 RFI-Kit use) + `16,662` settled 2024-2026 closures after collapsing `20,841` JSONL rows to max `revision_seq` per `work_order_id` (dropping `4,179` preliminary/review rows; 0 ID overlap; 0 nulls) = `28,000` unique settled work orders (`10,606` Alpine, `10,562` Valley, `6,832` Urban). All 16 depots map cleanly to `Depot Procurement Waves` (`LOT_2024_1` through `LOT_2028_4`).
- **Urban Cable baseline:** `rfi_kit_used == 0` on all `6,832` rows; mean `8.4458` crew-hours/fault vs author `8.45` (AGREE).
- **Primary TWFE-2SLS (depot FE + year-month FE, instrument `Z = 1[dispatch_date >= lot_delivery_date]`):**
  - Rank of FE matrix `[1, 15 depot dummies, 59 year-month dummies]` is `75`, so `df2 = n - 76` (`10,530` Alpine, `10,486` Valley).
  - Alpine Overhead: active-lot use `1,859/3,127 = 59.44995%` (`59.4%`) vs 2024-2026 inactive-lot use `547/3,303 = 16.5607%` (`16.6%`); first-stage jump `0.429030` (`0.4290`), `F(df2=10,530) = 1,280.59` (`1,280.6`; depot-clustered `F = 1,095.94`); reduced-form ITT `-1.4053` (`1.405` saved); Wu-Hausman `t = -21.14`; causal saving `3.2755` (`3.28`), 0%-deployment baseline `E[Y - beta*D] = 16.7839` (`16.78`), 2028 100%-deployment duration `13.5083` (`13.51`) (ALL AGREE).
  - Valley Overhead: first-stage jump `0.448988` (`0.4490`), `F(df2=10,486) = 1,416.60` (`1,416.6`; depot-clustered `F = 1,680.97`); reduced-form ITT `-1.2419` (`1.242` saved); Wu-Hausman `t = -18.83`; causal saving `2.7661` (`2.77`), 0%-deployment baseline `11.6212` (`11.62`), 2028 100%-deployment duration `8.8552` (`8.86`) (ALL AGREE).
  - Covariate balance on `Z | FE`: `wind_gust_kmh`, `snow_load_mm`, and `customers_out` all show `|t| <= 0.85` on both overhead classes, confirming instrument exogeneity.
- **Hurried shortcuts reproduced:**
  - As-Treated OLS (`wind_gust_kmh`, `snow_load_mm`, `log1p(customers_out)`, depot + year-month FE): Alpine saving `7.8761` (`7.88`), duration `9.9514` (`9.95`), implied ITT `0.429030 * 7.8761 = 3.3791` (`3.379`) vs observed `1.4053` (`1.405`); Valley saving `5.6645` (`5.66`), duration `6.6428` (`6.64`) (ALL AGREE).
  - Unscaled Lot DiD ITT (off 2022-2023 pre-rollout baselines `16.8117` / `11.5548`): Alpine `1.4053` (`1.41`) saved -> `15.4064` (`15.41`) hrs; Valley `1.2419` (`1.24`) saved -> `10.3129` (`10.31`) hrs (ALL AGREE).

### 3. Independent Step 3: 2028 Monthly Net Available Emergency Crew-Hours (`field_crew_timesheets_2022_2026.csv`, `depot_roster_transfers_2022_2026.tsv`, `stnb_2028_network_and_roster_plan.xlsx`)
- **Archive & stock-flow reconciliation:**
  - `field_crew_timesheets_2022_2026.csv`: `35,797` rows collapse on max `entry_revision` per `timesheet_id` to `34,560` settled entries (`1,237` superseded dropped; 0 nulls; `total_paid_crew_hrs == emergency_restoration_available_hrs + planned_maintenance_and_overhead_hrs` exact to `1.4e-14`).
  - `depot_roster_transfers_2022_2026.tsv`: `976` rows (16 depots x 61 months, `2021-12` to `2026-12`), `0` stock-flow conservation errors (`closing_fte == opening_fte + external_hires - external_departures + internal_transfers_in - internal_transfers_out`), `2021-12` baseline intake = `4` hires, 2022-2026 internal transfers balance `212 in / 212 out = 0 net` in every single month (`max |tin - tout| = 0`), and `sum(depot_fte_allocated)` in timesheets matches `closing_fte` to `0.0016` FTE (vs `3.00` FTE discrepancy against `opening_fte` and `1.50` against `average_fte`).
  - `2028 Monthly Roster Plan` exact stock-flow check: starting from `2027-12` closing FTE `306` (and Dec 2027 intake `6` for Jan lag-1), `306 + cumsum(planned_external_hires - planned_external_departures)` equals `planned_fte` identically (`diff == 0.0`) in all 12 months (`308, 310, 312, 316, 318, 322, 324, 328, 334, 342, 346, 354`), confirming `planned_fte` is `closing_fte`.
- **Primary `N=60` turnover-flow OLS (`closing_fte`, `hires`, `lag1_hires`, `exits`, 12 month indicators):**
  - Coefficients: `FTE = 38.1672` (`38.167`), `hires = -62.1714` (`-62.171`), `lag1_hires = -44.6762` (`-44.676`), `exits = -38.0042` (`-38.004`), `R^2 = 0.9963`, high-turnover 13-month RMSE (`hires >= 16 | lag1_hires >= 16 | exits >= 12`, exactly 13 historical months) = `38.9` crew-hours (ALL AGREE).
  - `3a. October 2028 net available capacity`: derived `10,357.49` vs author `10,357.5` (AGREE).
  - `3b. November 2028 net available capacity`: derived `8,067.70` vs author `8,067.7` (AGREE).
  - `3c. December 2028 net available capacity`: derived `10,631.89` vs author `10,631.9` (AGREE).
  - `3d. Q4 2028 cumulative turnover capacity drag`: `-( -62.1714*76 - 44.6762*78 - 38.0042*56 ) = 10,337.98` vs author `10,338.0` (AGREE).
- **Hurried stock-only shortcut reproduced:** `closing_fte + month FE + linear trend` gives `R^2 = 0.6275`, 13-month high-turnover RMSE `673.2`, Nov 2028 capacity `11,856.2` crew-hours (ALL AGREE).

### 4. Combine: All 12 Monthly Utilization Load Shares (`U(m)`) and Wrong-Approach Verification

| Month | Alpine Faults | Valley Faults | Urban Faults | Req. Crew-Hrs | Avail. Crew-Hrs | Derived `U(m)` | Author `U(m)` | Margin vs 85.0% | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2028-01 | 194.45 | 130.23 | 149.93 | 5,046.17 | 10,620.38 | 47.51% | 47.51% | -37.49 pp | BASELINE |
| 2028-02 | 162.46 | 129.44 | 144.13 | 4,558.06 | 10,764.03 | 42.35% | 42.35% | -42.65 pp | BASELINE |
| 2028-03 | 126.43 | 142.51 | 118.59 | 3,971.45 | 11,140.58 | 35.65% | 35.65% | -49.35 pp | BASELINE |
| 2028-04 | 127.85 | 137.46 | 98.52 | 3,776.39 | 11,260.80 | 33.54% | 33.54% | -51.46 pp | BASELINE |
| 2028-05 | 136.26 | 150.59 | 99.94 | 4,018.25 | 11,433.97 | 35.14% | 35.14% | -49.86 pp | BASELINE |
| 2028-06 | 154.72 | 220.82 | 163.28 | 5,424.37 | 11,401.87 | 47.57% | 47.57% | -37.43 pp | BASELINE |
| 2028-07 | 411.71 | 228.59 | 322.46 | 10,309.17 | 10,962.55 | 94.04% | 94.04% | +9.04 pp | MOBILIZE (1st) |
| 2028-08 | 195.93 | 212.94 | 230.67 | 6,480.45 | 11,131.64 | 58.22% | 58.22% | -26.78 pp | BASELINE |
| 2028-09 | 165.25 | 166.19 | 122.35 | 4,737.20 | 11,490.97 | 41.23% | 41.23% | -43.77 pp | BASELINE |
| 2028-10 | 336.75 | 277.46 | 116.26 | 7,987.84 | 10,357.49 | 77.12% | 77.12% | -7.88 pp | BASELINE |
| 2028-11 | 445.96 | 183.65 | 116.98 | 8,638.36 | 8,067.70 | 107.07% | 107.07% | +22.07 pp | MOBILIZE |
| 2028-12 | 604.31 | 245.70 | 129.73 | 11,434.59 | 10,631.89 | 107.55% | 107.55% | +22.55 pp | MOBILIZE |

- **Internal consistency:** Every figure matches identically across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine. All 12 `U(m)` percentages match to `0.00%` (max raw difference `0.0047 pp`).
- **Wrong approaches reproduced:**
  - Wrong Approach 1 (Pro-rata ADMS + Cov/FE As-Treated OLS + Stock-only capacity): July `73.15%`, November `50.15%`, December `65.36%` (0 breaches) -> EXACT match to author's `73.15% / 50.15% / 65.36%`.
  - Wrong Approach 2 (Unscaled Lot DiD ITT with Steps 1 and 3 primary): October `87.20%` (using 2022-23 baseline `15.41 / 10.31`; `87.28%` using `E[Y - bD]` baseline) -> EXACT match to author's `87.20%` (false October activation).

---

## Part B: Determinism, Fork Battery, and Pin Verification

### 1. Deciding Steps and Strongest Rival Analysis
The recommendation rests on three independent deciding steps: (1) SCADA-conserved class fault decomposition against incomplete/imbalanced ADMS ticketing, (2) procurement-lot IV causal identification of mandatory 100%-deployment RFI-Kit durations against severity selection and partial compliance, and (3) turnover-flow emergency crew capacity modeling against Q4 retirement/onboarding churn.

**Strongest rival (Step 1): Joint ADMS+SCADA latent capture-probability Poisson MLE.**
In `stnb_grid_operations.sqlite`, `S_{s,t} >= sum_c A_{s,t,c}` holds in `1,920/1,920` rows under UTC. Under Poisson thinning, `A_{s,t,c} ~ Pois(L_{s,t,c} * r_{c,m} * p_{c,m})` and uncaptured counts `U_{s,t} = S_{s,t} - sum_c A_{s,t,c} ~ Pois(sum_c L_{s,t,c} * r_{c,m} * (1 - p_{c,m}))`. Data diagnostics confirm this model is well-specified and not refuted by any shipped check:
- Per-class ADMS counts follow exact unit-dispersion Poisson (`chi2/df`: Alpine `0.998`, Valley `1.037`, Urban `0.977`) and pass substation homogeneity across all 32 substations (`chi2/df`: `1.190, 1.215, 1.089`, all `p > 0.19`) and Alpine-share independence (`z = +0.79, -0.21, -1.70`).
- July uncaptured counts `U` follow unit-dispersion Poisson (`chi2/df = 1.052`), Nov-Dec SCADA RMSE is `5.057` (matching SCADA-only `5.052` and the `5.053` Poisson noise floor), and July estimation SE drops on all three classes (`Urban SE 10.30 vs 13.09`).
- Crucially, raw observed July ADMS `URBAN_CABLE` tickets alone (`3.3827/100 km`, projecting `324.74` faults in 2028) already exceed SCADA-only PMLE (`322.46`), giving an unphysical implied July Urban capture rate of `100.7%` under SCADA-only PMLE. Enforcing `p_{c,m} <= 1` in Joint ADMS+SCADA MLE yields:
  - Month-specific `p_{c,m}` (UTC): `Ann A 3,078.8, Ann U 1,811.9, Nov A 439.3, Jul U 339.0` (local Europe/Vienna TZ: `Jul U 338.9`).
  - Constant `p_c`: `Ann A 3,098.9, Ann U 1,795.7, Nov A 440.0, Jul U 335.7`.
  - Era-specific `p_{c,era}` (pre/post `2024-07`): `Ann A 3,101.1, Ann U 1,794.6, Nov A 440.9, Jul U 335.4`.
- **Impact:** Call is completely unchanged (`Jul 93.97%, Oct 77.28%, Nov 106.66%, Dec 107.38%` -> July, November, December), and `1a`, `1b`, `1c` stay inside their printed bands. However, `1d. July 2028 Urban Cable` (`335.4 to 339.0`) exceeds the printed upper bound `332.2` by `3.2 to 6.8` faults. Because a fair band (`293.4 to 340.0`) easily admits Joint ADMS+SCADA MLE while remaining `221.4` faults below pro-rata ADMS (`561.4`), this is a `FIX_NOW` answer-block band update, not a prompt or pack flaw.

### 2. Full Fork List (22 Rows, All Run in Code)

| # | Fork / Choice Point | Source | Derived Figures | Leaves Band? | Call Flips? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Exclude commercial PV settlements & transformer DGA lab assays | Scope / who counts | Excluded (`0` shift) | No | No | **Stated pin:** `STNB-OPS-2028-MA` Sec 1 explicitly excludes commercial energy-settlement records and preventive lab logs |
| 2 | Step 1: Momentary vs sustained breaker trips | Who counts | `33,767` sustained vs `55,836` total | Yes (if incl.) | Yes (if incl.) | **Stated pin:** `STNB-OPS-2028-MA` Sec 2 excludes momentary auto-reclose operations |
| 3 | Step 2 & 3: Superseded revisions vs settled max-revision rows | Data anomalies / versions | `28,000` WO (drop `4,179`), `34,560` TS (drop `1,237`) | Yes (if raw) | Possible | **Stated pin:** `it_systems_changeover_bulletin_2025.txt` Sec 3 & Sec 7 mandate latest settled revision |
| 4 | **Step 1 Strongest Rival:** Joint ADMS+SCADA latent capture-probability Poisson MLE (`p_{c,m}` UTC / Vienna TZ, const `p_c`, era `p_{c,e}`) | Strongest rival | `Ann A 3,078.8-3,101.1`, `Ann U 1,794.6-1,811.9`, `Nov A 439.3-440.9`, **`Jul U 335.4-339.0`**; `U(Jul)=93.97%`, `U(Oct)=77.28%` | **Yes (`1d > 332.2`)** | **No** (`Jul/Nov/Dec`) | **NO PIN FOUND against it** (passes all Poisson/homogeneity/RMSE checks, lower SE); **FIX_NOW:** widen `1d` band to `293.4 to 340.0` |
| 5 | Step 1: Alternative SCADA estimators (OLS, 1-step WLS `1/y_ols`, WLS `1/tot_km`, Ridge `alpha=1`, Huber IRLS, Trimmed WLS `|z|<=2.0` / top 5% `|y-mu|`, Constrained SCADA PMLE `r>=theta`) | Box valid routes / choice point | `Ann A 3,005.7-3,062.1`, `Ann U 1,767.5-1,823.8`, `Nov A 436.2-446.7`, `Jul U 297.7-324.7` (Trim `|z|<=1.96`: `293.1`) | No | No | Valid routes inside bands (all preserve `Jul/Nov/Dec`) |
| 6 | Step 1: Inverse observed count WLS (`1/max(y,1)`) | Weights choice point | `Ann A 2,935.6`, `Ann U 1,658.9`, `Nov A 436.0`, `Jul U 306.2` | Yes (`1a, 1b`) | No | **Standard-practice / data pin:** `1/y` correlates weights with Poisson noise, systematically biasing total predicted faults downward by ~6% vs observed SCADA totals; Poisson IRLS requires `1/mu_hat` |
| 7 | Step 1: Window (`2023-2026`), uptime adjustment (`y/(uptime/100)`), and leap-year/calendar-days scaling (`Feb 2028 = 29d`) | Window / adjustments | `2023-26`: `3,075.8 / 1,813.0 / 447.6 / 319.8`; Uptime: `3,067.2 / 1,816.1 / 446.7 / 323.1`; Days: `3,066.7 / 1,816.9 / 446.0 / 322.5` | No | No | Valid routes; all cleanly inside bands, `0` flips |
| 8 | Step 1: ADMS timestamp timezone (`ym_utc` vs `Europe/Vienna` local month) | Boundary cases | `18/8,539` ADMS rows shift month; SCADA PMLE `0.0` shift; Joint MLE `Jul U 339.04 vs 338.85` | No (once `1d` widened) | No | Negligible (`<0.2` faults); `STNB-OPS-2028-MA` SCADA totals unaffected |
| 9 | Step 1 Wrong Approach: Substation pro-rata ADMS gross-up (and system-wide pro-rata / raw ADMS) | Box wrong approach | Pro-rata: `Ann A 1,420.9, Ann U 3,061.7, Nov A 219.7, Jul U 561.4` (+Wrong 2 & 3 -> `0` breaches: `Jul 73.15%, Nov 50.15%, Dec 65.36%`) | Yes | Yes | **Data pin confirmed:** induces unphysical `+1.768` unweighted (`+1.966` km-weighted) Urban rate jump by Alpine share and `10.363` Nov-Dec SCADA RMSE vs `5.052` PMLE (`5.053` Poisson floor) |
| 10 | Step 2: Callaway-Sant'Anna / Sun-Abraham wave-vs-never-treated TWFE-IV (`N_post_tr`-wtd, equal-wtd, `N_lot`-wtd, ratio-of-wtd) | Box valid route / comparison units | `N_post_tr`: Alpine `13.62 / 3.13`, Valley `8.71 / 2.95`; Equal: Alpine `13.63 / 3.12`, Valley `8.72 / 2.95` | No | No | Valid routes; all 4 weightings inside `[13.10, 13.92]`, `[8.58, 9.13]`, `[2.99, 3.46]`, `[2.40, 2.96]` |
| 11 | Step 2: Covariate-2SLS, Log-2SLS, Post-2024 raw Wald, 3-wave 2SLS, 3-wave LIML, Winsorized 2SLS (`1%-5%`) | Box valid routes / model family | Alpine `13.28-13.57` (sav `3.20-3.39`), Valley `8.69-9.11` (sav `2.43-2.84`) | No | No | Valid routes; every variant inside all 4 Step 2 bands, `0` flips |
| 12 | Step 2: Alternative FE & aggregation (`Depot+Year FE`, `Lot+YM FE`, `Depot+CalMonth+Year FE`, depot-month aggregated panel unweighted & `N`-wtd) | Aggregation / FE choice point | Alpine `13.43-13.57` (sav `3.19-3.40`), Valley `8.82-8.87` (sav `2.74-2.82`) | No | No | Valid routes; all inside Step 2 bands, `0` flips |
| 13 | Step 2: 0%-deployment baseline choice (`E[Y-bD]`, `2022-23` pre-rollout mean, `Z=0` adjusted, `LOT_2028_4` never-treated) | Baseline convention | Alpine `13.51-13.54`, Valley `8.75-8.86` | No | No | All 4 baselines stay well inside `2a` & `2b` bands, `0` flips |
| 14 | Step 2: Estimation window (`2023-2026` TWFE-2SLS vs `Post-2024` TWFE-2SLS) | Window choice point | `2023-26`: Alpine `13.36 / 3.45`, Valley `8.94 / 2.67` (inside); `Post-2024 TWFE`: Alpine `13.30 / 3.55`, Valley `8.99 / 2.59` (`2c` `+0.09` above `3.46`) | `2023-26`: No; `Post-24 TWFE`: `2c` only | No | **Document + data pin against `Post-2024` TWFE:** `STNB-OPS-2028-MA` Sec 1 mandates `2022-2026` closed archive; in 2024-2026 alone `Var(Z|LOT_2024_1)=0`, so depot FEs drop 100% of Wave 1 (`1,564` Alpine treated orders = 50% of treated sample, `F` falls `1,280.6 -> 462.8`) |
| 15 | Step 2: Huber-2SLS (Huber M-estimation on reduced form / weighted 2SLS) | Robust estimator choice point | Full-matrix Huber RF/OLS-FS: Alpine `12.77 / sav 4.24`, Valley `8.32 / sav 3.47`; Huber W-2SLS: Alpine `13.09 / 3.82`, Valley `8.60 / 3.10` | Yes | No | **Standard-practice + data pin:** `STNB-OPS-2028-MA` Sec 3 requires **expected** (mean) hours/fault; `Y|Z=0` (`skew -0.54`, med `16.69 > mean 16.21`) and `Y|Z=1` (`skew +0.21`, med `13.88 < mean 14.84`) form an asymmetric bimodal complier mixture where median shift (`-2.81`) doubles mean ITT (`-1.37`), making Huber inconsistent for mean LATE (Winsorized 2SLS matches 2SLS cleanly) |
| 16 | Step 2 Wrong Approaches: Cov/FE As-Treated OLS & Unscaled Lot DiD ITT | Box wrong approaches | AsT-OLS: Alpine `9.95 / 7.88`, Valley `6.64 / 5.66`; Unscaled ITT: Alpine `15.41 / 1.41`, Valley `10.31 / 1.24` -> Oct `87.20%` (false breach) | Yes | Yes | **Pinned:** AsT-OLS fails Wu-Hausman (`t=-21.14 / -18.83`) and overshoots observed ITT (`3.379 vs 1.405`); Unscaled ITT violates `STNB-OPS-2028-MA` Sec 3 (`100%` mandatory 2028 deployment) |
| 17 | Step 3: `N=960` Depot-Month Panel FE (levels & per-FTE rate unweighted / FTE-wtd) & `N=60` System Rate OLS | Box valid routes / aggregation | Panel levels: `Oct 10,319.3, Nov 8,000.8, Dec 10,595.2, Q4 drag 10,453.6`; Panel rate (unw/FTE-wtd): `Nov 7,982.5-8,047.6, Q4 drag 10,463.5-10,485.8`; Sys rate: `Nov 8,030.1, Q4 drag 10,363.1` | No | No | Valid routes; all cleanly inside `3a-3d` bands, `0` flips |
| 18 | Step 3: Internal transfers (`tin`, `tout`) in `N=960` Panel FE | Variable inclusion | Levels: `tin=+0.19 (t=+0.22)`, `tout=-1.08 (t=-1.24)`; Rate: `tin=-0.45 (t=-0.43)`, `tout=-1.38 (t=-1.51)`; system net `0` every month | No | No | **Data pin:** zero net system transfers (`212 in / 212 out`, `0` monthly imbalance) and statistically insignificant at depot level |
| 19 | Step 3: Stock FTE basis (`closing_fte` vs `opening_fte` vs `average_fte`) | Stock-flow definition | Exact conservation `planned_fte == 306 + cumsum(hires-exits)` (`0` error); `Oct/Nov/Dec` capacity **identical** (`10,357.5 / 8,067.7 / 10,631.9`) in `N=60` OLS; `Q4 drag` shifts algebraically (`10,338.0` closing vs `9,956.3` avg / `9,574.7` opening; `N=960` avg `10,250.9` inside) | `3a-3c`: No; `3d`: only under opening/avg in `N=60` | No | **Forced data + document pin for `closing_fte`:** timesheet `sum(depot_fte_allocated) == closing_fte` (to `0.0016` FTE vs `3.00 / 1.50` error) AND `2028 Monthly Roster Plan` supplies only `planned_fte` explicitly labeled `"closing headcount"` |
| 20 | Step 3: Robust, regularized, seasonal, trend, lag, calendar, and `2023-2026` variants | Box valid routes / model family | Huber (`Nov 8,063.7`), Tukey (`8,074.4`), Seasonal-Ridge (`8,057.5-8,167.6`), 3-harmonic (`8,165.0`), `2023-26` (`8,117.8`), +trend (`t=+0.49`, `8,069.0`), +calendar covariates (`8,057.8`), extra lags (`lag2_h t=+1.02`, `lag1_e t=-1.22`) | No | No | Valid routes; all inside `3a-3d` bands, `0` flips |
| 21 | Step 3 Wrong Approach: Stock-only (`FTE + month FE + trend`) | Box wrong approach | `R^2=0.6275`, 13-month high-turnover `RMSE=673.2 vs 38.9`, `Nov 2028 = 11,856.2` | Yes | Yes (in combo) | **Data pin confirmed:** `STNB-OPS-2028-MA` Sec 5 empirical reconciliation fails by `17.3x` on historical high-turnover months |
| 22 | Combine constants, units, threshold inclusivity, rounding, weather, and randomness | Constants / units / seeds | All constants grounded (`85.0% >=`, `30,800 km`, `100%` rollout, `306` FTE, `4` / `6` intake); weather residual `|r|<=0.027`; rounded-input shift `<0.03 pp`; `0` random steps | No | No | Every constant grounded in shipped files; `0` stochastic seeds required |

### 3. Convention Check, Prompt-Instruction Replay, Population as Named, Margin, Reproducibility, Anomalies, and Giveaways
- **Convention check:** No unstated or contradicted rule drives the decision. Every core convention (2022-2026 closed archive window, sustained-only faults, 30,800 km 2028 basis, mandatory 100% overhead RFI-Kit deployment, Urban Cable exclusion from RFI-Kit, `>= 85.0%` inclusive ceiling, settled latest revision, closing headcount basis, distractor exclusion) is **stated** in `STNB-OPS-2028-MA`, `it_systems_changeover_bulletin_2025.txt`, or `stnb_2028_network_and_roster_plan.xlsx`, or **forced** by exact file identities (`depot_fte_allocated == closing_fte`, `planned_fte == 306 + cumsum(hires - exits)`).
- **Prompt-instruction replay:**
  1. `"When in 2028 does Steiermark Netzbetrieb GmbH first reach its 85% monthly restoration-capacity ceiling, and which calendar months call for mutual-aid crews?"` -> Followed literally (`July 2028` first reach; `July, November, December 2028` mobilize).
  2. `"Roster planners load the 2028 monthly schedule from a CSV table, while operations reviews a workbook opening on the mobilization call."` -> Followed literally (`stnb_2028_monthly_utilization_timeline.csv` + `stnb_2028_mobilization_schedule_model.xlsx`, matching `STNB-OPS-2028-MA` Sec 5).
  3. `"Include the monthly fault arrivals, post-rollout restoration hours per fault, and available emergency crew capacity behind each month's share of capacity against the 85% trigger."` -> Followed literally across all 12 calendar months.
- **Population as named:** Literally pricing Steiermark Netzbetrieb GmbH across all 32 substations, 16 depots, 3 feeder classes, and 12 months of 2028 under `STNB-OPS-2028-MA` reproduces the exact golden call and exact golden figures.
- **Margin:** Across all 175 combinations of valid box routes (`5 Step 1 x 7 Step 2 x 5 Step 3`), minimum July load share is `91.68%` (`+6.68 pp` above `85.0%`, via `Huber + Log-2SLS + 3-harmonic`, matching the author's `+6.68 pp` claim exactly) and maximum October load share is `78.77%` (`-6.23 pp` below `85.0%`; author cites `-5.65 pp`). Across 140 combinations including Joint ADMS+SCADA MLE (`UTC` & `Vienna TZ`) and `Post-2024 TWFE-2SLS`, minimum July is `92.37%` (`+7.37 pp`), maximum October is `78.77%` (`-6.23 pp`), minimum November is `103.75%`, minimum December is `105.12%`, and maximum of the other 8 months is `59.34%`. Zero variants cross `85.0%`; margin is wide and non-thin.
- **Reproducibility / seeds:** Zero stochastic steps exist anywhere in the solution; every estimator is deterministic closed-form or strictly convex optimization.
- **Data anomalies:** Zero nulls, zero unexpected entity keys (32 substations and 16 depots match 1-to-1 across all files), zero out-of-range values, exact conservation identities on SCADA trips, timesheet paid hours, historical transfers, and 2028 roster headcount. All platform cutovers (OMS->ADMS timestamp/unit change, JSONL revisions, kVA->MW load units, shift code relabelling, payroll restatements) are documented in `it_systems_changeover_bulletin_2025.txt`.
- **Giveaways, Gate B vocabulary, and boilerplate check:**
  - **Giveaways:** `0` hits across all 12 files (all 7 raw substring hits like `LATE` in `"latest"` or `8.45` in `958.4589` circuit-km were verified benign). PDF metadata and workbook XML/properties contain no solution leakage or hidden sheets/comments.
  - **Gate B vocabulary:** Every distinctive operational term in Final Recommendation (`Steiermark Netzbetrieb`, `mutual-aid`, `emergency restoration`, `standby`, `Styrian`, `Alpine Overhead`, `Valley Overhead`, `Urban Cable`, `RFI-Kit`, `crew-hours`, `sustained`, `retirement`, `onboarding`, `85.0%`, `MOBILIZE_MUTUAL_AID`, `BASELINE_CREWS_ONLY`) appears directly in the shipped input files.
  - **Template boilerplate:** `0` hits for `F1/F2/F3`, drop-one lattice, Cartesian grid, `0/N flips`, em dashes, or en dashes across all author answer fields.

### 4. Step-by-Step Rebuildability Check
All primary point estimates and diagnostics rebuild cleanly; four small wording clarifications will make every sub-step and shortcut figure 100% self-contained without guessing:
1. **Step 1 sub-step 2 (`+1.768` Urban gap):** Specify `"unweighted mean across the 16 substations"` (`4.210 vs 2.442`, `+1.768`; distinguishing from the km-weighted sum/sum gap `+1.966`).
2. **Step 2 sub-step 2 (`16.6%` inactive-lot use, As-Treated OLS covariates, unscaled ITT baseline):** Specify `"16.6% in 2024-2026 inactive lots"` (vs `7.3%` across all 2022-2026 `Z=0`), name the three covariates used in As-Treated OLS and Covariate-2SLS (`wind_gust_kmh`, `snow_load_mm`, `log1p(customers_out)`), and note that unscaled Lot DiD ITT durations (`15.41 / 10.31`) subtract the Lot ITT from the 2022-2023 pre-rollout baselines (`16.81 / 11.55`).
3. **Step 3 sub-step 3 (`3d` formula):** State explicitly that `Q4 2028 cumulative turnover capacity drag (10,338.0 crew-hours)` equals `-(b_h * hires + b_l1h * lag1_hires + b_e * exits)` summed over Oct-Dec 2028 on the closing-FTE (`planned_fte`) basis (`62.171*76 + 44.676*78 + 38.004*56 = 10,338.0`).
4. **Alternatives box #1 and #3 (minor):** Add Joint ADMS+SCADA Poisson MLE (`Alpine 3,078.8, Urban 1,811.9, Jul Urban 339.0`) to valid route #1, and optionally note the exact trim/penalty rule for `trimmed WLS` (`Alpine 3,020.7`) and `seasonal-Ridge` (`Nov 8,055.1`).

---

## Fix

- **prompt:** none
- **input_files:** none
- **solution (`submission.md` only):**
  1. **Required band update (Supplementary Questions `1d` & Step-by-Step Step 1.4):** Widen `July 2028 Urban Cable` from `322.5 faults (band 293.4 to 332.2)` to `322.5 faults (band 293.4 to 340.0)` so that the strongest Step 1 rival (Joint ADMS+SCADA latent capture-probability Poisson MLE: `335.4 to 339.0`, preserving `July, November, December`) lands inside the band while pro-rata ADMS (`561.4`) remains excluded by `221.4` faults.
  2. **Required Alternatives update (Valid route #1):** Add `joint ADMS+SCADA latent capture-probability Poisson MLE: Alpine 3,078.8, Urban 1,811.9, Nov Alpine 439.3, Jul Urban 339.0` to valid route #1.
  3. **Recommended Step-by-Step rebuildability wordings:** Apply the four brief clarifications listed in Section 4 above (`unweighted mean across 16 substations` for `+1.768`; `2024-2026 inactive lots` for `16.6%`, `wind_gust_kmh, snow_load_mm, log1p(customers_out)` covariates, and `2022-2023 pre-rollout baseline` for unscaled ITT `15.41 / 10.31`; explicit `-(b_h*H + b_l1h*L1H + b_e*E)` formula for `10,338.0` on closing FTE).
