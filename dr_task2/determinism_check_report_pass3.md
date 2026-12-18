# Determinism Audit Report (Pass 3): dr_task2 (Arch 7b)

- **Task:** `dr_task2` (Arch 7b)
- **Mode:** Holistic Audit v6 in `determinism` mode (Step 0, Part A, Part B, Gates A to E, plus Rules 1 to 11)
- **Workspace:** `/tmp/holistic-dr_task2-arch7b` (13 unpacked shipped input files; strict isolation observed)
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW`

## Summary Metrics

- `manifest_md5`:
  - `prompt.txt`: `2eb8e315b6ac4c0e9770791d3ba350d6`
  - `target.zip`: `63e58ad2409fb2284e05c0b939773a02`
  - `submission.md`: `0534be79711de4476eb56f9869ca7179`
- `correctness`: `pass_with_minor_supporting_text_fixes` (all deciding figures, all 10 sub-basin burdens, all statutory margins, all valid routes, and all shortcut totals reproduce exactly; 2 non-deciding supporting diagnostic wording/threshold slips and 1 IEEE-754 half-cent rounding note found in `submission.md`)
- `figures_checked`: `144`
- `mismatches`: `2` (0 deciding-figure mismatches; 2 supporting-text wording/threshold mismatches in Step 2 diagnostics, plus 1 IEEE-754 `.775` rounding boundary note)
- `decision_reproduces`: `true`
- `determinism`: `pinned`
- `unpinned_forks`: `0`
- `giveaways`: `none`
- `rules_8_to_11`: `PASS` (Rule 8 zero template boilerplate: PASS; Rule 9 zero planted model-selection contests: PASS; Rule 10 real-world mirroring and mixed step kinds: PASS; Rule 11 zero observational equivalence: PASS)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `submission.md` populates `Final Recommendation`, `Answers to the Supplementary Questions`, `Step-by-Step Solution` (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternatives / Paths` with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 13 shipped files in `/tmp/holistic-dr_task2-arch7b/inputs/` match the Ise-Mikawa Bay CY2026 sulfur-equivalent exceedance mandate (`IMB-2026-09`), regulated entities (`YOK-SM1`, `CHT-RF2`, `KNR-CL3`; `NGY-WP`, `YOK-CB`, `MKW-BW`, `TSU-MQ`; `NCS/CSF/SMT/EXT/HUB`), and dates (`2021-2026` historical archive, CY2026 accounting window).

---

## Part A: Solution Correctness & Gate A Verification

Every deciding figure was derived independently from the 13 shipped files via scripts under `/tmp/holistic-dr_task2-arch7b/work/` (`step1_audit.py`, `step1_variants.py`, `step1_probe.py`, `step2_audit.py`, `step2_probe.py`, `step3_audit.py`, `step3_probe.py`, `fork_battery.py`, `strongest_rivals_extra.py`, `realism_and_combine_audit.py`, `overid_and_crossstream.py`) run with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I`, before comparing against `submission.md`.

### A1. Headline Decision, Sector Totals, and Sub-Basin Burden Comparison

| Item | Independent Derivation | Author Value | Status |
|---|---:|---:|---|
| FY2027 Primary Enforcement Lead | Maritime Port Auxiliary Operations | Maritime Port Auxiliary Operations | MATCH |
| Sector Ranking (descending unrounded) | Maritime (165.3860) > Brine (97.6172) > Thermal (63.6660) | Maritime (165.39) > Brine (97.62) > Thermal (63.67) | MATCH |
| Grand Total (unrounded sum, t S-eq/yr) | 326.669206 -> 326.67 (vs 326.68 displayed sum) | 326.67 (0.01 below displayed sum) | MATCH |
| Maritime Port Auxiliary Operations (t S-eq/yr) | 165.386045 -> 165.39 (Primary Enforcement Order) | 165.39 (Primary Enforcement Order) | MATCH |
| - Nagoya West Pier (`NGY-WP`) | 63.203329 -> 63.20 | 63.20 `[60.53, 65.23]` | MATCH |
| - Yokkaichi Container Basin (`YOK-CB`) | 45.765244 -> 45.77 | 45.77 `[43.83, 47.23]` | MATCH |
| - Mikawa Bulk Wharf (`MKW-BW`) | 33.867795 -> 33.87 | 33.87 `[31.81, 34.96]` | MATCH |
| - Tsu-Matsusaka Coastal Quay (`TSU-MQ`) | 22.549678 -> 22.55 | 22.55 `[21.36, 23.28]` | MATCH |
| Off-Site Brine Recovery Network (t S-eq/yr) | 97.617172 -> 97.62 (Mandatory Abatement Plan) | 97.62 (Mandatory Abatement Plan) | MATCH |
| - Northern Chemical Synthesis (`NCS`) | 36.655147 -> 36.66 | 36.66 `[35.48, 37.97]` | MATCH |
| - Central Surface-Finishing (`CSF`) | 31.639952 -> 31.64 | 31.64 `[30.62, 32.76]` | MATCH |
| - Southern Marine Tank-Cleaning (`SMT`) | 29.322073 -> 29.32 | 29.32 `[28.38, 30.30]` | MATCH |
| Thermal Smelter & Refinery Stack Plumes (t S-eq/yr) | 63.665988 -> 63.67 (Mandatory Abatement Plan) | 63.67 (Mandatory Abatement Plan) | MATCH |
| - Yokkaichi North Smelter (`YOK-SM1`) | 26.144664 -> 26.14 | 26.14 `[25.18, 26.99]` | MATCH |
| - Chita Bay Refinery (`CHT-RF2`) | 20.095631 -> 20.10 | 20.10 `[19.45, 20.74]` | MATCH |
| - Kinuura Calcining Works (`KNR-CL3`) | 17.425693 -> 17.43 | 17.43 `[16.86, 17.99]` | MATCH |
| Pairwise margins (Maritime-Brine; Brine-Thermal) | 67.7689 -> 67.77; 33.9512 -> 33.95 | 67.77; 33.95 | MATCH |
| Statutory margins: Maritime (125.0 / 195.0) | +40.39 / -29.61 | +40.39 / -29.61 | MATCH |
| Statutory margins: Brine (45.0 / 125.0) | +52.62 / -27.38 | +52.62 / -27.38 | MATCH |
| Statutory margins: Thermal (45.0 / 125.0) | +18.67 / -61.33 | +18.67 / -61.33 | MATCH |

### A2. Step-by-Step Intermediate & Diagnostic Verification

- **Step 1 (48 figures checked, 48/48 MATCH):**
  - Raw rows `33,905`; QA exclusions `321` `CAL_ZERO` + `318` `SPAN_CHECK` = `639`; valid operational blocks `33,266` (`11,248` YOK-SM1, `11,087` CHT-RF2, `10,931` KNR-CL3).
  - Shifting `CHT-RF2` timestamps `+9h` UTC to JST aligns CY2026 to `2,200` valid blocks (vs `2,197` unshifted) and yields `1,000`, `1,099`, `1,064` CY2026 downwind blocks within `+/-55.0` deg of bearings `115.0`, `132.0`, `146.0` deg (0 rows on exact `55.0` deg boundary).
  - Off-plume active OLS with HC1 heteroskedasticity-robust SEs: `t(M) = 0.45, 1.16, -0.08`; `t(A) = 24.96, 21.97, 22.85` (exact match).
  - Turnaround shutdown blocks (`A = 0, M = 0`, 100% aligned): downwind/off-plume ambient variance ratio = `7.2190 (7.22)`, `4.6070 (4.61)`, `4.8871 (4.89)` (exact match).
  - Stage 1 active OLS: `alpha_hat = 1.4961, 1.4127, 1.4011`; `gamma_hat = 0.8243, 0.7738, 0.7565`. Stage 2 downwind active OLS: `(beta0_hat, beta1_hat) = (0.0509, 0.2306)`, `(0.0279, 0.3017)`, `(0.0601, 0.1597)`. CY2026 downwind mean causal excess: `16.7594`, `13.7641`, `12.6273 ug/m3`. Multiplied by `k_dep = 1.56, 1.46, 1.38` yields `26.1447, 20.0956, 17.4257` -> `63.6660` (`63.67 t S-eq/yr`).
  - Independent 2SLS IV using `feedstock_fuel_sulfur_assays_2022_2026.xml` (`783` lots, 0 missing joins; first-stage partial `F = 5,548` to `10,188`): `26.1826, 20.7336, 16.9847` -> `63.9009` (`63.90 t S-eq/yr`, `+0.369%` -> `+0.37%` vs `63.6660`).
- **Step 2 (54 figures checked: 51 exact matches, 1 IEEE-754 `.775` rounding note, 2 non-deciding supporting-text mismatches):**
  - `1,420` commercial vessels matched 1-to-1 across all 4 maritime sources; 0 berth calls or voyage legs cross calendar year boundaries.
  - Berths: `34,057` raw -> exclude `486` `MAINTENANCE_HOLD` and `16,789` 2025 calls -> `16,782` CY2026 completed calls (`5,863 / 4,728 / 3,603 / 2,588`) burning `54,930.474 t` (`20,206.568 / 15,484.307 / 11,458.407 / 7,781.192 t`). BDNs: `21,540` raw -> exclude `314` `VOID_BDN` and `9,274` 2025 -> `11,952` CY2026 completed. Voyage transits: `17,050` raw -> exclude `268` `VOID_LEG` -> `16,782` CY2026 completed.
  - Chronological two-tank well-mixed replay closes Dec 31 tank mass soundings to `0.000000000 t` on BOTH MGO and HF across all `1,420` vessels, and closes Dec 31 sulfur wt% soundings to `<= 0.000050 wt%` (exact 4-decimal rounding of the Excel sheet).
  - Backup heavy-fuel burn: `1,755.845 t` (`2.653%` eff. S) at `NGY-WP`, `1,232.896 t` (`2.672%`) at `YOK-CB`, `919.426 t` (`2.652%`) at `MKW-BW`, `608.608 t` (`2.646%`) at `TSU-MQ`, plus `898.587 t` (`898.59 t`) on outside-bay coastal passages; berth backup share `8.2227%` (`8.22%`).
  - Harbor perimeter SOx corroboration (`harbor_sox_ugm3 ~ (S_call / berth_hours) / wind_speed_ms + rival + wind_speed_ms + air_temperature_c`, HC1 robust SEs): two-tank vs pro-rata `t = 68.88` vs `0.44`; two-tank vs single-tank annual-mean HF `t = 10.81` vs `1.57` (exact match).
  - **Discrepancy 1 (Supporting wording mismatch, FIX_NOW in `submission.md`):** Supplementary Q2 states *"Although annual fleet MGO deliveries exceed berth burn by `2.80` times"*. In the shipped data, raw CY2026 completed fleet MGO deliveries (`160,771.699 t`) divided by CY2026 berth burn (`54,930.474 t`) equals **`2.93` times** (`2.9268x`). The figure **`2.80` times** (`2.7979x`) is actually **inventory-adjusted net annual fleet MGO supply/draw** (`mgo_open + mgo_del - mgo_close = 51,419.206 + 160,771.699 - 58,503.062 = 153,687.843 t`) divided by berth burn (`54,930.474 t`), reflecting the `+7,083.856 t` fleet MGO inventory build across CY2026.
  - **Discrepancy 2 (Supporting threshold omission / Rule 6 mismatch, FIX_NOW in `submission.md`):** Supplementary Q2, Step-by-Step Step 2, and Alternatives Box state that annual vessel pro-rata splits *"violate physical tank non-negativity on `336` vessels (implied MGO falling to `-8.84 t`)"*. Rebuilt literally (`min implied MGO < 0.0 t`), **`409` vessels** violate physical tank non-negativity (all `409` fall to `-0.1128 t` or below, down to `-8.8358 t` = `-8.84 t`), whereas **`336` vessels** is the subset falling strictly below an unstated **`-1.0 t`** cutoff.
  - **Minor IEEE-754 Rounding Note:** The exact decimal sum of the four terminal backup HF tonnages (`1,755.845 + 1,232.896 + 919.426 + 608.608`) is `4,516.775 t`, which formats as `4,516.77 t` under IEEE-754 binary float64 (`4516.7749999999996`) vs `4,516.78 t` under decimal half-up/half-even rounding.
- **Step 3 (30 figures checked, 30/30 MATCH):**
  - `23` network nodes (`12` regulated, `5` external, `6` recovery hubs). Waste manifests: `17,420` raw -> exclude `180` `VOID_MANIFEST` -> `17,240` completed (`1,188.0244 t S-eq`, exact match to `Quarterly_Transfer_Summary` across Q1-Q4). Secondary reagent deliveries: `3,924` `ACCEPTED` (`387.3903 t S-eq`, exact match across Q1-Q4).
  - Exact node conservation `v_i = (s_close - s_open) + q_abs + o_bay + Out_i - In_i`: max `|v_hub|` across all 6 hubs is `0.000003828 t` (`<= 0.000004 t`), regulated virgin generation `188.8909 t` (`188.89 t`), off-basin external virgin `492.5162 t` (`492.52 t`), observed coastal bay outfall `301.9040 t` (`301.90 t`).
  - Coupled 23-node well-mixed pool `P_ij = F_ij / T_i`, `d_i = o_bay_i / T_i`, `T_i = s_close_i + q_abs_i + o_bay_i + Out_i`: spectral radius `0.541510` (`0.5415 < 1`), exact `(I - P) f_bay = d` solution yields `NCS = 36.6551 (36.66)`, `CSF = 31.6400 (31.64)`, `SMT = 29.3221 (29.32)`, Sector C total `97.6172 (97.62)`, external `192.3585 (192.36)`, opening tank carryover `11.9283 (11.93)`, reconciling `301.903993 t` (`100.0000%` of observed bay outfall).

---

## Part B: Determinism, Gates B to E, and Rules 1 to 11

### B1. Gates A to E Assessment

- **Gate A (Solution Correctness):** PASS on all deciding figures, sub-basin burdens, statutory bands, margins, valid routes, and shortcuts; 2 non-deciding supporting-text wording/threshold defects in `submission.md` routed to `FIX_NOW` (per Rule 6).
- **Gate B (All Decisive Facts Present & Vocabulary Grounded):** PASS. All statutory definitions, `k_deposition` constants, bearings, UTC/JST clock settings, unit conversions, QA exclusion codes, dual-tank backup rules, 23-node pool conservation rules, and lower-inclusive statutory thresholds (`45.0 / 125.0 / 195.0 t S-eq/yr`) appear explicitly in `ise_mikawa_monitoring_notice_2026.pdf` and `basin_facility_and_monitor_registry.html`. All 20/20 distinctive recommendation terms (`Maritime Port Auxiliary Operations`, `Off-Site Brine Recovery Network`, `Thermal Smelter and Refinery Stack Plumes`, `FY2027 Primary Enforcement Lead`, `Primary Enforcement Order`, `Mandatory Abatement Plan`, `Emergency Operational Cap`, `Routine Monitoring`, `IMB-2026-09`, plus all 10 named sub-basin units) appear verbatim in the shipped documents.
- **Gate C (Uniquely Forced & Margin Robustness):** PASS. Zero unpinned answer-changing forks; all defensible variants preserve the exact ranking, lead designation, and statutory bands with wide margins:
  - Maritime defensible spread: `157.55 - 168.68 t S-eq/yr` (spread `11.13 t`); minimum margin to `125.0` is `32.55 t` (`2.9x` spread), to `195.0` is `26.32 t` (`2.4x` spread), to Brine runner-up (`<= 101.01`) is `>= 56.54 t`.
  - Brine defensible spread: `97.55 - 101.01 t S-eq/yr` (spread `3.46 t`); minimum margin to `45.0` is `52.55 t`, to `125.0` is `23.99 t`, to Thermal (`<= 64.08`) is `>= 33.47 t`.
  - Thermal defensible spread: `62.45 - 64.08 t S-eq/yr` (spread `1.63 t`); minimum margin to `45.0` is `17.45 t` (`10.7x` spread), to `125.0` is `60.92 t`.
- **Gate D (Analytical Hardness, Not Semantic Ambiguity):** PASS. Every shortcut fails on genuine physical/statistical identification (confounding, chronological two-tank stockout dynamics, closed-loop network mass conservation), not word interpretation.
- **Gate E (Prompt Unambiguous on Decision, Not Method) & Prompt-Instruction Replay:** PASS. Every prompt sentence pins the goal and deliverable (`workbook detailing each sector's 2026 sub-basin burden breakdown and statutory compliance margins`; `concise decision memorandum opening with the sector ranking and lead enforcement designation`) without dictating method; literal replay matches the author's answer with zero departures.
- **Rule 4 (Population as Named):** PASS. Pricing the exact population literally named in the prompt and `IMB-2026-09` (all 3 regulated thermal complexes, all 4 regulated commercial terminals across all `1,420` commercial vessels, all 3 regulated brine clusters across `12` regulated plants in the 23-node recovery network, excluding non-industrial fishery landings and passenger ferries) reproduces the exact golden figures and call.

### B2. Coded Fork Table (22 Forks, Exceeding Rule 1's >= 12-Row Minimum + Strongest Rivals)

| # | Fork / Choice Point (Category) | Source | Computed Figures (t S-eq/yr) | Any Graded Figure Leaves Band? | Call Flips? | Pin / Resolution |
|---|---|---|---|---|---|---|
| 1 | Step 1: Exogenous XML fuel-sulfur 2SLS IV (estimator family) | Box valid / Strong rival | YOK 26.18, CHT 20.73, KNR 16.98; Total 63.90 | No (all in bands) | No | Valid route; converges within +0.37% of primary FD (63.67). |
| 2 | Step 1: Flexible cubic B-spline nuisance Front-Door (strongest nonlinear rival) | Strongest rival (you) | YOK 25.99, CHT 20.08, KNR 17.42; Total 63.50 | No (all in bands) | No | Valid route; confirms zero parametric misspecification bias. |
| 3 | Step 1: Wind-dispersion variants (4-quartile / 3-knot inv-u spline / power -0.85, -1.15 / Huber / Ridge / synoptic met / month-year FE / 2023-2026 window) | Box valid / Choice point | YOK 25.19-26.27, CHT 19.63-20.21, KNR 17.42-17.89; Total 62.45-64.08 | No (all in bands) | No | Valid routes; all inside complex bands and preserve Rank 3 MAP. |
| 4 | Step 1: Stage 1 drops `A*S_c` or uses observed `M_26`, or Stage 2 includes shutdown blocks | Choice point | Total 63.87-64.39 (all complexes inside bands) | No (all in bands) | No | Valid minor operationalizations; identical call. |
| 5 | Step 1: Stage 2 linear without `M/u` and `A/u` (omitting wind dilution) | Choice point | YOK 26.98, CHT 20.77, KNR 17.86; Total 65.61 | Marginal: CHT +0.03 above 20.74 | No | Pinned by physics & data: `t(M/u) = 3.68 to 6.67` (`p < 1e-4`) and `t(A/u) = -4.26 to -6.26`; linear form misspecified. |
| 6 | Step 1: Restricting Stage 1 & 2 estimation strictly to 2026-only (time window) | Choice point (you) | YOK 26.89, CHT 22.54, KNR 19.32; Total 68.75 | Yes: CHT (+2.44), KNR (+1.89) | No (Rank 3 MAP) | Pinned by `IMB-2026-09` retaining 2021-2025 as historical operational record + statistical efficiency: Chow poolability `p = 0.25-0.91` shows zero break; dropping 80% of data inflates variance 4x-7x (`SE` 0.67-0.85 -> 1.65-1.77, destroying `KNR` `t(M/u)=0.22` and `CHT` `t(M)=0.004`). |
| 7 | Step 1: Excluding shutdown blocks from 2026 downwind average denominator (censored/zero rule) | Choice point | YOK 27.81, CHT 21.24, KNR 18.88; Total 67.93 | Yes (all 3 above bands) | No | Explicitly pinned by `IMB-2026-09` p.1: *"Scheduled turnaround shutdown blocks (zero throughput and zero stack discharge) contribute zero plume excess within the 2026 downwind operational average."* |
| 8 | Step 1: Including `CAL_ZERO` / `SPAN_CHECK` QA rows (QA filter) | Choice point | YOK 27.93, CHT 60.62, KNR 21.76; Total 110.31 | Yes (all 3 far above) | Yes (Thermal #2 > Brine #3) | Explicitly pinned by Registry Table 4 (`Excluded Non-Operational Statuses: CAL_ZERO, SPAN_CHECK`). |
| 9 | Step 1: Omitting `CHT-RF2` `+9h` UTC-to-JST clock shift (clock alignment) | Choice point | CHT 20.1038 (vs 20.0956); Total 63.6742 | No | No | Explicitly pinned by Registry Tables 1 & 4 (`CHT-RF2 logs in UTC; align to JST`). |
| 10 | Step 1: Downwind corridor width `+/-45` deg or `+/-65` deg (boundary rule) | Choice point | Total 63.76 (`45 deg`), 63.60 (`65 deg`) | No | No | Explicitly pinned by `IMB-2026-09` p.1 (`within +/-55 degrees`). |
| 11 | Step 1: Direct OLS (`217.49`), Cross-wind DiD (`165.44`), or shutdown-variance-scaled all-block OLS (`24.95`) | Box wrong | 217.49 / 165.44 / 24.95 | Yes | Yes (flips rank & bands) | Pinned by closed-duct Registry Table 1 cert + off-plume `t(A)=21.97-24.96` with null `t(M)` + shutdown var ratio `4.61-7.22x` + independent 2SLS IV (`63.90`). |
| 12 | Step 2: HF lot accounting & operational replay variants (FIFO `168.03`, LIFO `157.55`, latest-BDN `168.11`, arrival/mid booking `165.39`, 2/4-slice `165.39`, 0.3%/0.6% MGO heel `167.09`/`168.68`, fixed 0.09% MGO `165.38`, same-day BDN-last `165.39`, min-calls filter `165.39`) | Box valid / Strong rival | NGY 60.54-64.45, YOK 43.83-46.52, MKW 31.82-34.74, TSU 21.36-22.96; Total 157.55-168.68 | No (all in bands) | No | Valid operational envelope; moreover well-mixed is uniquely corroborated by Dec 31 closing HF sulfur (`<=0.00005 wt%` vs FIFO `0.844`, LIFO `2.336`), mass (`0.000000 t` vs heels `0.38-0.77 t`), and harbor SOx (`t=6.31` vs `-1.30` FIFO; `25.13` vs `-1.38` LIFO). |
| 13 | Step 2: Including `MAINTENANCE_HOLD`, `VOID_BDN`, `VOID_LEG` QA rows (QA filter) | Choice point | NGY 62.25, YOK 45.32, MKW 34.70, TSU 22.53; Total 164.80 | No (inside bands, but breaks closing mass by 93.86 t) | No | Explicitly pinned by Registry Table 4 (`retain COMPLETED records only`) and Dec 31 soundings (`93.86 t` error). |
| 14 | Step 2: Including CY2025 berth calls (window error) | Choice point | Declared 2025+2026 MGO = 95.65 (uncomparable to 2026 soundings) | Yes | Yes | Explicitly pinned by `IMB-2026-09` p.1-2 (CY2026 boundary + Jan 1 / Dec 31 2026 soundings). |
| 15 | Step 2: Declared berth MGO (`49.44`), fleet-mean/port-month (`49.45`), vessel annual pro-rata (`78.10`), single-tank annual-mean HF (`118.30`), all-deficit vessel-peak HSFO (`198.16`) | Box wrong | 49.44 / 49.45 / 78.10 / 118.30 / 198.16 | Yes | Yes (flips rank & bands) | Pinned by `IMB-2026-09` p.2 (physical elemental sulfur at concurrent tank sulfur wt%), exact Dec 31 closure (`0.000000 t`), `409` (`336 < -1 t`) pro-rata non-negativity violations (`-8.84 t` min), `898.59 t` coastal transit log backup, and harbor SOx (`t=68.88 vs 0.44`; `10.81 vs 1.57`). |
| 16 | Step 3: Steady-state net-outflow basis (`T_net = q_abs + o_bay + Out`) | Box valid | NCS 37.96, CSF 32.75, SMT 30.30; Total 101.01 | No (all in bands) | No | Valid route; preserves Rank 2 MAP. |
| 17 | Step 3: Exact steady-state opening-stock carryover (`A_back`), 14-node cluster aggregation, hub-exact quarterly closure | Box valid | 100.86 (`A_back`), 97.66 (14-node), 99.45 (quarterly) | No (all in bands) | No | Valid routes; preserve Rank 2 MAP. |
| 18 | Step 3: Proportional allocation of all 11.93 t opening carryover onto virgin outfall shares, or adding regulated nodes' own `s_open * f_bay` | Choice point (you) | 101.63 (prop: NCS 38.16, CSF 32.94, SMT 30.53); 101.16 (own `s_open`: CSF 32.79, SMT 30.49) | Slight (+0.03 to +0.23 above cluster upper bounds) | No (Rank 2 MAP) | Explicitly pinned by `IMB-2026-09` p.2: *"originating from that cluster's 2026 net virgin sulfur generation"* (excludes prior-year opening tank carryover). |
| 19 | Step 3: Monthly sequential coupled tank-mixing simulation (strongest time-varying rival) | Strongest rival (you) | NCS 36.63, CSF 32.70, SMT 30.41; Total 99.74 | Slight: SMT +0.11 above 30.30 | No (Rank 2 MAP) | Explicitly pinned by `IMB-2026-09` p.2 (*"defined on the annual well-mixed node throughput-pool basis"*); monthly stocks/outfalls are unmeasured at node grain. |
| 20 | Step 3: Including `VOID_MANIFEST` rows (QA filter) | Choice point | NCS 39.04, CSF 35.00, SMT 32.10; Total 106.14 | Yes (all 3 above bands) | No | Explicitly pinned by Registry Table 4 (`retain COMPLETED manifests only`) and breaks hub mass conservation by `5.08 t`. |
| 21 | Step 3: Processor-only waste chain (`244.01`) or naive reagent subtraction without loop (`42.36`) | Box wrong | 244.01 / 42.36 | Yes | Yes (flips rank & bands) | Pinned by `IMB-2026-09` p.2 requiring all interconnected commercial secondary-reagent return paths (`387.39 t`) and coupled 23-node conservation closing all 6 hubs (`<=0.000004 t`) and `301.90 t` bay outfall. |
| 22 | Combine: Rounding order (summing rounded 2-decimal sector totals vs unrounded) & threshold strictness (`>` vs `>=`) | Choice point (Rule 1) | Displayed sum 326.68 vs unrounded 326.67; thresholds identical (`>= 18.67 t` from any boundary) | No | No | Explicitly pinned by `IMB-2026-09` p.2 (unrounded sums, lower-inclusive `>=` thresholds). |

### B3. Valid Routes, Wrong Approaches & Random-Seed Invariance (Rule 3 & Part B Step 9)

- **All 5 valid routes in Alternatives Box:** Verified in code above; every listed route reaches the identical recommendation, ranking, and statutory bands, and every sub-basin burden lands inside its stated band.
- **All tempting wrong approaches in Alternatives Box:** Every claimed shortcut figure reproduced in code (`217.49`, `165.44`, `24.95`; `49.44`, `49.45`, `78.10`, `118.30`, `198.16`; `244.01`, `42.36`) and every stated pin verified directly against quoted clauses of `IMB-2026-09`, Registry Tables 1-4, and computed physical/empirical checks.
- **Random-seed invariance (Step 3 stochastic absorbing-walk verification, `60,000` trajectories per regulated node via `np.random.default_rng(seed)`):**
  - Stated seed `2026`: `NCS = 36.70 (36.6999)`, `CSF = 31.56 (31.5599)`, `SMT = 29.29 (29.2886)`, Total = `97.55 (97.5484)` -> Exact match to author's `36.70, 31.56, 29.29 (97.55)`; Rank 2 Mandatory Abatement Plan; all inside bands.
  - Other seed `2027`: `NCS = 36.69 (36.6885)`, `CSF = 31.65 (31.6536)`, `SMT = 29.33 (29.3295)`, Total = `97.67 (97.6717)` -> Rank 2 Mandatory Abatement Plan; all inside bands.
  - Other seed `2028`: `NCS = 36.68 (36.6759)`, `CSF = 31.66 (31.6639)`, `SMT = 29.37 (29.3699)`, Total = `97.71 (97.7097)` -> Rank 2 Mandatory Abatement Plan; all inside bands.
  - Primary solution is deterministic linear algebra; stochastic walk is seeded (`seed = 2026`) and invariant across seeds.

### B4. Data Anomalies & Giveaways (Part B Steps 10-11)

- **Duplicates & null keys:** 0 duplicate IDs or full-row duplicates across all CSV/TSV/NDJSON/XLSX tables; 0 missing join keys (`feedstock_lot_code`, `vessel_imo`, `node_code`).
- **Boundary records:** 0 airshed rows on exact `55.0` deg bearing boundary; 0 maritime berths or voyage legs crossing CY2025/CY2026 or CY2026/CY2027; 1 BDN (`BDN-013850`, `HSFO_RMK`, `IMO9853072`) falls inside berth stay `PRT-023612` (`2026-05-28 02:00` to `2026-05-30 00:02`) with zero impact across arrival/departure/mid/2-slice/4-slice/BDN-last tie-breaks (all yield `165.3860 t S-eq/yr`).
- **Giveaways:** Full text/XML/metadata scan across all 13 files (including unpacked XLSX XML, PDF text and metadata, HTML, remarks columns) finds **zero giveaways** (no answer values in prose, no method hints, no hidden sheets or scripts, clean domain-plausible document metadata).

---

## Rules 8, 9, 10, and 11 Compliance Audit

1. **Rule 8 (Zero template closeout boilerplate in answer blocks):** **PASS.** Automated regex scan and manual review of all four answer fields in `submission.md` confirm zero internal boilerplate (`F1`/`F2`/`F3`, closed-archive checklist, drop-one lattice, Cartesian method grid, `0/N flips`, generator/stump/rubric wording). Written entirely in plain domain reasoning.
2. **Rule 9 (Zero planted model-selection contests):** **PASS.** Neither `ise_mikawa_monitoring_notice_2026.pdf`, `basin_facility_and_monitor_registry.html`, nor `submission.md` prescribes or uses a holdout RMSE/MAPE/Brier/deviance/BIC/AIC/CV score contest. Every step is governed by statutory physical accounting definitions, conservation identities, and structural identification.
3. **Rule 10 (Real-world mirroring & mixed-step-kinds audit):** **PASS.**
   - **Mixed step kinds:** Only ONE step (`Step 1`) is a causal/econometric identification problem (closed-duct front-door mediation + independent XML fuel-sulfur IV); `Step 2` is vessel-level chronological two-tank operational inventory/switchover dispatch replay closing physical tank soundings; `Step 3` is a 23-node multi-ledger closed-loop mass-conservation balance. Does NOT repeat the retired Gen-2 three-disjoint-estimator-trick recipe.
   - **Production-mirroring data:** Organic non-round row counts (`33,905`, `34,057`, `21,540`, `17,050`, `17,420`, `3,924`), irregular airshed block spacing (`0.79-32.11 h`, median `3.43 h`), heterogeneous vessel call counts (`5-19` calls/vessel), realistic calibrated physical ranges (zero textbook `N(0,1)` latent indices), cross-stream meteorological coherence (`r = 0.979-0.9996` across airshed, berth, and synoptic CSV), shared multi-stream coastal carriers (`ISE-BULK-LINE`, `CHITA-LIQ-TRANS`, `MIKAWA-ENV-HAUL`), geographically faithful road-only carriers for landlocked Gifu (`EXT-02`), exact cross-table conservation (`0.000000 t` vessel soundings, `<= 0.000004 t` hub balances, exact quarterly summaries), and domain-native mess (UTC vs JST on `CHT-RF2`, mixed `mg/Nm3` vs `kg/block`, standard QA codes, 2 non-industrial distractors).
4. **Rule 11 (Zero observational equivalence):** **PASS.** All three independent steps are strictly over-identified by distinct observable implications in the shipped data alone:
   - Step 1: Off-plume active regressions (`t(M) = -0.08 to 1.16` vs `t(A) = 21.97 to 24.96`), shutdown variance asymmetry (`4.61-7.22x`), and exogenous XML fuel-sulfur 2SLS IV (partial `F = 5,548-10,188`, `63.90` vs `63.67`, `+0.37%`) refute direct OLS, cross-wind DiD, and variance-scaled subtraction.
   - Step 2: Exact Dec 31 mass (`0.000000 t`) and closing sulfur (`<= 0.00005 wt%`) soundings plus harbor perimeter SOx corroboration (`t = 68.88 vs 0.44` pro-rata; `t = 10.81 vs 1.57` annual-mean HF; `t = 6.31 vs -1.30` FIFO; `t = 25.13 vs -1.38` LIFO) uniquely separate well-mixed chronological two-tank replay from every rival.
   - Step 3: Exact 6-hub mass conservation (`<= 0.000004 t`) holds only when completed waste manifests (`1,188.02 t`) and commercial secondary-reagent returns (`387.39 t`) are jointly reconciled, and the contractive 23-node pool (`rho = 0.5415`) reconciles `100%` of the `301.90 t` observed bay outfall.

---

## Fix (Targeted `FIX_NOW` Items in `submission.md` Only)

No changes are needed to `prompt.txt` or any of the 13 shipped input files in `target/`. Apply the following small wording/precision fixes strictly inside `submission.md` so every supporting diagnostic figure rebuilds unambiguously on its own (Rule 6):

1. **Supplementary Q2 (`2.80` times ratio wording):** Change *"Although annual fleet MGO deliveries exceed berth burn by `2.80` times"* to either *"Although annual fleet MGO deliveries (`160,771.70 t`) exceed berth burn (`54,930.47 t`) by `2.93` times (and inventory-adjusted net annual MGO draw exceeds berth burn by `2.80` times)"* or *"Although inventory-adjusted net annual fleet MGO draw (`153,687.84 t`) exceeds berth burn (`54,930.47 t`) by `2.80` times (raw deliveries `2.93` times)"*.
2. **Supplementary Q2, Step-by-Step Step 2, and Alternatives Box (`336` vs `409` pro-rata non-negativity count):** In all three locations, replace *"violate physical tank non-negativity on `336` vessels (implied MGO falling to `-8.84 t`)"* with *"violate physical tank non-negativity on `409` vessels (`< 0 t`, including `336` vessels falling below `-1.0 t`, down to `-8.84 t`)"* (or simply `409` vessels `< 0 t`).
3. **Optional precision cleanups in the same `submission.md` pass:**
   - Note exact three-decimal berth backup heavy-fuel sum `4,516.775 t` (`4,516.78 t` decimal-rounded, vs `4,516.77 t` binary float display).
   - State explicitly that HC1 heteroskedasticity-robust standard errors are used for Step 1 off-plume `t`-statistics (`0.45, 1.16, -0.08`; `24.96, 21.97, 22.85`) and Step 2 harbor SOx corroboration (`harbor_sox_ugm3` on hourly sulfur rate divided by wind speed with wind speed and air temperature controls: `t = 68.88 vs 0.44` and `10.81 vs 1.57`).
