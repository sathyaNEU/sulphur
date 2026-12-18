# Determinism Audit Report (Pass 2): `dr_task2`

**Audit Mode:** Holistic Audit v6 (`determinism` mode, pre-platform Pass 2)  
**Workspace:** `/tmp/holistic-dr_task2-arch7-p2/`  
**Audit Date:** 2026-12-18  

## Verdict and Summary Metrics

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `157`
- **mismatches:** `0`
- **decision_reproduces:** `true`
- **determinism:** `pinned`
- **unpinned_forks:** `0`
- **giveaways:** `none`
- **Fix:** `none`

### Manifest Provenance (`/tmp/holistic-dr_task2-arch7-p2/manifest.json`)

| Field / File | Value / MD5 |
|---|---|
| `task` | `dr_task2` |
| `mode` | `determinism` |
| `created` | `2026-12-18T09:41:02` |
| `prompt_rewritten` | `false` |
| `client_text` | `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` |
| `prompt.txt` MD5 | `9d6966af4c9dc96bd9ffdcda4117bf74` |
| `target.zip` MD5 | `6bf650f5e7f4aa881fe98e241f813524` |
| `submission.md` MD5 | `6f1ce8717e3040e44ca11d8d9a271ed4` |
| `input_files` | `12` |

All Python verification scripts were authored independently inside `/tmp/holistic-dr_task2-arch7-p2/work/` and executed under `python3 -I` against `/tmp/holistic-dr_task2-arch7-p2/inputs/` only, in strict isolation from design notes, generators, and prior audit reports.

---

## Step 0: Pre-Flight and Giveaway Scan

1. **Answer present (`PASS`):** All four written answer blocks (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, `Alternatives the author considered and ruled out`) are populated with explicit computed figures, diagnostic statistics, sub-basin bands, statutory compliance margins, and the complete priority designation.
2. **Inputs belong to this task (`PASS`):** All 12 shipped input files belong coherently to the Ise-Mikawa Bay Calendar Year 2026 sulfur-equivalent compliance audit (`IMCABIB`, Memorandum `IMB-2026-09`, Tariff Circular `IMPA-2023-SP`, 3 thermal complexes `YOK-SM1`/`CHT-RF2`/`KNR-CL3`, 3 commercial ports `NGY-WP`/`YOK-CB`/`MKW-BW`, 23 brine-network nodes `NCS-01..04`, `CSF-01..04`, `SMT-01..04`, `EXT-01..05`, `HUB-01..06`, plus regional synoptic meteorology and two non-industrial distractors).
3. **Giveaway scan across all 12 files (`PASS`, 0 giveaways):**
   - **Scanned formats:** PDF full text, metadata, and annotations (`ise_mikawa_monitoring_notice_2026.pdf`, 2 pages, 0 annotations, LibreOffice 24.2 Writer, author `Satoshi Kobayashi`); HTML markup and comments (`basin_facility_and_monitor_registry.html`, 0 HTML comments); XML tree and comments (`feedstock_fuel_sulfur_assays_2022_2026.xml`, 0 XML comments); both TXT bulletins (`port_rebate_schedule_bulletin_2023.txt`, `prefectural_coastal_ferry_timetables_2026.txt`); both XLSX archives unzipped across all internal XML parts (`recovery_hub_tank_and_outfall_balances_2026.xlsx`, 11 parts, `xl/sharedStrings.xml` present, creator `Yumi Morimoto`; `ise_bay_fishery_catch_landings_2025_2026.xlsx`, 10 parts, `xl/sharedStrings.xml` present, creator `Keiko Sakamoto`); and all 5 tabular/NDJSON data files (`airshed_stack_and_corridor_hourly_2022_2026.csv`, `coastal_meteorology_synoptic_2021_2026.csv`, `port_vessel_berth_emissions_2021_2026.csv`, `industrial_waste_manifests_2026.tsv`, `secondary_reagent_supply_ledger_2026.ndjson`).
   - **Findings:** Zero occurrences of the recommendation, lead sector designation, reconciled sector totals, sub-basin burdens, causal/econometric method hints (`front-door`, `RKD`, `regression kink`, `DiK`, `Leontief`, `Markov`, `2SLS`, `h=46`, `confound`, `spectral radius`), or model-selection contest cues (`RMSE`, `MAPE`, `Brier`, `BIC`, `AIC`, `holdout`, `cross-validation`). The only regex hits in raw files were benign coincidental numeric substrings inside telemetry floats (e.g., `19.8344` wt% sulfur, `99.3941` ug/m3), spreadsheet cell coordinates (`F1`, `F2`, `F3`), entity ID `CHT-RF2`, and the statutory ranking rule sentence in Memorandum `IMB-2026-09` ("Rank 1 is designated the FY2027 Primary Enforcement Lead"). No deliverable copy or solver script exists in the bundle.

---

## Part A: Independent Solution Correctness

Every deciding figure, supplementary figure, intermediate Step-by-Step quantity, Combine total/gap/margin, and Alternatives route/wrong-approach figure was derived independently in Python from `/tmp/holistic-dr_task2-arch7-p2/inputs/` before comparison. Master verification script `verify_all_figures_master.py` checked **157 figures** across all blocks with **0 mismatches**.

### A.1 Headline Recommendation, Sector Totals, Gaps, and Compliance Margins

| Item | Derived (Unrounded) | Derived (2 dp) | Author Value | Status |
|---|---|---|---|---|
| Rank 1 (Lead): Maritime Port Auxiliary Operations (Sector B) | `172.6863` | `172.69` | `172.69` | MATCH |
| Rank 2: Off-Site Brine Recovery Network (Sector C) | `99.3935` | `99.39` | `99.39` | MATCH |
| Rank 3: Thermal Smelter and Refinery Stack Plumes (Sector A) | `61.7070` | `61.71` | `61.71` | MATCH |
| Grand Total CY2026 Regulated Basin Exceedance | `333.7868` | `333.79` | `333.79` | MATCH |
| Unrounded Gap: Sector B minus Sector C | `73.2927` | `73.29` | `73.29` | MATCH |
| Unrounded Gap: Sector C minus Sector A | `37.6866` | `37.69` | `37.69` | MATCH |
| Sector B Margin above `125.0` (Primary Enforcement Order floor) | `+47.6863` | `47.69` | `47.69` | MATCH |
| Sector B Margin below `195.0` (Emergency Operational Cap floor) | `22.3137` | `22.31` | `22.31` | MATCH |
| Sector C Margin above `45.0` (Mandatory Abatement Plan floor) | `+54.3935` | `54.39` | `54.39` | MATCH |
| Sector C Margin below `125.0` (Primary Enforcement Order floor) | `25.6065` | `25.61` | `25.61` | MATCH |
| Sector A Margin above `45.0` (Mandatory Abatement Plan floor) | `+16.7070` | `16.71` | `16.71` | MATCH |
| Sector A Margin below `125.0` (Primary Enforcement Order floor) | `63.2930` | `63.29` | `63.29` | MATCH |

Statutory Action Bands (lower-inclusive `>=` at `45.0`, `125.0`, `195.0 t S-eq/yr`, Memorandum `IMB-2026-09` p. 2):
- Maritime Port Auxiliary Operations (`172.69`): **Primary Enforcement Order** (Rank 1, FY2027 Primary Enforcement Lead).
- Off-Site Brine Recovery Network (`99.39`): **Mandatory Abatement Plan** (Rank 2).
- Thermal Smelter and Refinery Stack Plumes (`61.71`): **Mandatory Abatement Plan** (Rank 3).

### A.2 Independent Step 1: Thermal Smelter and Refinery Stack Plumes (50 Figures Checked, 0 Mismatches)

- **Cleaning & Alignment:** `33,905` raw rows minus `321` `CAL_ZERO` and `318` `SPAN_CHECK` (`639` excluded per Registry Table 4) = `33,266` valid operational blocks (`11,248` `YOK-SM1`, `11,087` `CHT-RF2`, `10,931` `KNR-CL3`). Shifting `CHT-RF2` `+9` hours UTC to JST, converting `mg/Nm3` readings via `cems_stack_value * stack_gas_flow_nm3 / 1,000,000` (`YOK-SM1`, `KNR-CL3`), joining all `783` weekly procurement assays from `feedstock_fuel_sulfur_assays_2022_2026.xml` (`0` unmatched rows), and flagging `+/-55.0` deg around station bearings (`115.0`, `132.0`, `146.0` deg) yields `1,050`, `1,055`, and `1,036` CY2026 downwind blocks.
- **Diagnostics & Identification:**
  - Off-plume active regression (`Y ~ M + A + 1 + temp + baro + precip + 1/u`, HC1): `t(M) = 0.74, 2.13, -0.59`; `t(A) = 22.96, 22.71, 21.52`.
  - Turnaround shutdown variance ratio `Var(Y | shut, dw) / Var(Y | shut, off)` (population variance `ddof=0`): `5.3340` (`5.33`), `4.5280` (`4.53`), `5.9876` (`5.99`). (Sample `ddof=1` gives `5.3352`, `4.5276`, `5.9901`, identical to 2 decimals.)
  - Stage 1 (active blocks, `S_c` centered on active blocks): `alpha_hat = 1.5027, 1.4089, 1.3692`; `gamma_hat = 0.8267, 0.7646, 0.7504`.
  - Stage 2 (downwind active blocks): `beta0_hat = 0.0473, 0.0230, 0.0362`; `beta1_hat = 0.2259, 0.3148, 0.2624`.
  - CY2026 downwind causal excess (`0.0` on shutdown blocks): `15.4254`, `13.5804`, `12.9101 ug/m3`.
  - Multiplied by `k_deposition` (`1.56`, `1.46`, `1.38`): **`24.06`** (`24.0636`), **`19.83`** (`19.8274`), **`17.82`** (`17.8159`), total **`61.71`** (`61.7070 t S-eq/yr`).
  - Exogenous fuel-sulfur 2SLS IV cross-check: `23.0048` (`23.00`), `20.2528` (`20.25`), `18.2824` (`18.28`), unrounded total `61.5400` (`61.54 t S-eq/yr`, `-0.2706%` vs `61.7070`).
  - Tempting wrong approaches reproduced identically: Active downwind direct OLS = `216.3442` (`216.34`); Active cross-wind DiD = `163.8520` (`163.85`); All-block shutdown-variance-ratio-scaled cross-wind shortcut = `9.3210, 9.7749, 3.5054` (`9.32`, `9.77`, `3.51`), total `22.6013` (`22.60`).

### A.3 Independent Step 2: Maritime Port Auxiliary Operations (69 Figures Checked, 0 Mismatches)

- **Cleaning & Counts:** `46,150` raw rows minus `645` `MAINTENANCE_HOLD` = `45,505` completed vessel calls (`15,797` `NGY-WP`, `15,133` `YOK-CB`, `14,575` `MKW-BW`). Pre-reform 2021-2022 calls: `5,114`, `4,892`, `4,687`. Post-reform 2023-2026 calls: `10,683`, `10,241`, `9,888`. CY2026 calls: `2,684`, `2,546`, `2,438`, summing to CY2026 auxiliary boiler loads of `194,676.85`, `179,596.41`, and `166,233.00 MWh`.
- **Diagnostics & Identification (annual harmonic phase `(date_jst - 2021-01-01).days / 365.25`, `h = 46` triangular local quadratic, HC1 SEs):**
  - Pre-reform 2021-2022 placebo kink (`h = 46`): `tA = 0.43, -0.43, -1.17`; `tY = -0.62, -0.87, 0.84`.
  - Post-reform continuity-at-the-kink level jump in `A` (`h = 46`, controlling for `max(V - 80, 0)`, `v`, `v^2`, covariates): `t = 0.58, -1.30, -0.43`.
  - Post-reform harbor wind-speed smoothness (`h = 46`): `t = 0.22, -0.37, -0.07`.
  - Smooth polynomial bin-density test across `80.0` (`[46, 114]`, `2.0`-pt bins, degree-4 polynomial, HC1): jump `t = 0.23, -0.33, 0.54`; slope kink `t = 0.75, -1.13, 0.11`.
  - Post-reform `h = 46` local quadratic fuzzy RKD 2SLS: `kink_A = -1.5531, -1.4284, -1.3760` (`t = -24.25, -23.29, -22.97`); `kink_Y = -0.8824, -0.7951, -0.7236` (`t = -30.17, -27.93, -24.77`); marginal intensities `beta_rkd = 0.5682, 0.5566, 0.5259 ug/m3 per MWh`.
  - Multiplied by CY2026 auxiliary load and `k_port` (`0.000595`, `0.000575`, `0.000565`): **`65.81`** (`65.8123`), **`57.48`** (`57.4826`), **`49.39`** (`49.3914`), unrounded sum **`172.69`** (`172.6863 t S-eq/yr`, verifying the exact one-hundredth display carry over `65.81 + 57.48 + 49.39 = 172.68`). (Note: using within-year `day_of_year / 365.25` gives `65.8118, 57.4782, 49.3960`, identical `172.69` total.)
  - Valid DiK routes (2021-2026 with `(post*kink, kink, post, post*v, post*v^2, 1, v, v^2, kink^2, covs)`): Global Quad DiK = `63.94, 54.59, 51.13` (`169.67` unrounded); Local Quad `h = 46` triangular DiK = `62.32, 56.62, 56.11` (`175.05` unrounded).
  - Tempting wrong approaches reproduced identically: Post-2023 Direct OLS (`Y ~ A + v + v^2 + covs`) = `70.1555` (`70.16`, `R^2 = 0.93-0.95`, rejected vs `kink_Y` at `Z = 17.25, 16.80, 15.21` sigma); Flexible piecewise-linear spline GAM (knots `40, 60, 80, 100, 120`) = `58.3967` (`58.40`, `R^2 = 0.94-0.95`); Global Unlocalized Linear RKD = `420.5847` (`420.58`).

### A.4 Independent Step 3: Off-Site Brine Recovery Network (29 Figures Checked, 0 Mismatches)

- **Cleaning & Assembly:** `17,219` raw manifests minus `180` `VOID_MANIFEST` = `17,039` completed manifests totaling `1,175.4351 t S-eq` (`1,175.44`). `3,858` accepted secondary-reagent deliveries totaling `381.9155 t S-eq` (`381.92`). `23` network nodes in `recovery_hub_tank_and_outfall_balances_2026.xlsx` (`Node_Tank_Balances`) with observed coastal outfall `o_bay = 304.3058 t S-eq` (`304.31`).
- **Mass Conservation & Coupled Inversion:**
  - Exact node mass conservation `v_i = (S_close - S_open) + q_abs + o_bay + Outflows - Inflows`: all 6 recovery hubs close to `max |v_hub| = 0.00000188 t <= 0.000002 t` (`v_hub = 0`); regulated clusters generate `187.7465 t S-eq` (`187.75`); off-basin external sources inject `485.0956 t S-eq` (`485.10`).
  - Coupled transition matrix `P_ij = F_ij / T_i` (`T_i = S_close + q_abs + o_bay + Outflows`): spectral radius `rho(P) = 0.544012` (`0.5440 < 1`).
  - Solving `(I - P) f_bay = d`: **`NCS = 37.42`** (`37.4220`), **`CSF = 32.62`** (`32.6233`), **`SMT = 29.35`** (`29.3482`), Sector C total **`99.39`** (`99.3935 t S-eq/yr`).
  - Global conservation: `99.3935` (regulated clusters) + `192.8840` (`192.88`, off-basin sources) + `12.0282` (`12.03`, opening tank carryover) = `304.3058 t S-eq` (`304.31`, exact unrounded reconciliation with one-hundredth display carry).
  - Valid alternatives reproduced identically: Steady-state net-outflow basis (excluding `S_close` from `T`) = `38.74, 33.77, 30.34` (`102.8436` -> `102.84`); Seeded stochastic absorbing-walk (`np.random.default_rng(2026)`, `60,000` trajectories/node) = `37.46, 32.57, 29.35` (`99.3786` -> `99.38`).
  - Tempting wrong approaches reproduced identically: Processor-only waste-manifest absorbing chain omitting `secondary_reagent_supply_ledger_2026.ndjson` (`T_hub = S_open + in_W`) = `246.5819` (`246.58`); Naive subtraction `(W_out - R_in) * avg_f_hub` without coupled loop inversion = `43.0943` (`43.09`).

### A.5 Internal Consistency

- All figures match identically across Final Recommendation, Supplementary Questions, Step-by-Step, Combine, and Alternatives.
- Display-rounding carries (`172.69` vs `65.81+57.48+49.39=172.68`; `73.29` vs `172.69-99.39=73.30`; `37.69` vs `99.39-61.71=37.68`; `61.54` vs `23.00+20.25+18.28=61.53`; `304.31` vs `99.39+192.88+12.03=304.30`) are accurately noted and mathematically exact.
- Every step rebuilds cleanly from the written Step-by-Step instructions without guesswork.

---

## Part B: Determinism, Fork Battery, Rivals, and Gates A to E

### B.1 Committed Answer and Deciding Steps

- **Committed Recommendation:** Designate **Maritime Port Auxiliary Operations** (`172.69 t S-eq/yr`, **Primary Enforcement Order**) as **FY2027 Primary Enforcement Lead** (Rank 1), ahead of **Off-Site Brine Recovery Network** (`99.39 t S-eq/yr`, **Mandatory Abatement Plan**, Rank 2) and **Thermal Smelter and Refinery Stack Plumes** (`61.71 t S-eq/yr`, **Mandatory Abatement Plan**, Rank 3).
- **Deciding Steps:** Three genuinely independent analytical steps feed Combine: (1) Step 1 causal stack-plume attribution separating sealed closed-duct stack dispersion from sea-breeze stagnation confounding; (2) Step 2 quasi-experimental port auxiliary marginal intensity via the continuous 2023 `IMPA-2023-SP` shore-power rebate kink controlling for smooth harbor curvature; and (3) Step 3 exact 23-node physical sulfur mass conservation and coupled closed-loop outfall attribution incorporating regenerated secondary-reagent circulation.

### B.2 Comprehensive 52-Row Adversarial Fork Battery (Run in Code)

All 52 forks below were computed in Python (`partB_fork_battery.py`, `deep_investigate_rivals.py`, `rule11_and_combine_checks.py`). Band references: Step 1 `YOK-SM1 [23.00, 24.84]`, `CHT-RF2 [19.19, 20.47]`, `KNR-CL3 [17.24, 18.39]`; Step 2 `NGY-WP [62.32, 67.92]`, `YOK-CB [54.59, 59.67]`, `MKW-BW [47.81, 56.11]`; Step 3 `NCS [36.22, 38.74]`, `CSF [31.57, 33.77]`, `SMT [28.40, 30.34]`.

| # | Fork Description & Category | Sub-Basin Figures (t S-eq/yr) | Sector Total | Statutory Band & Call Flip? | Sub-Basin Bands? | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | S1-01 Primary Front-Door (2022-2026) [Baseline] | `24.06, 19.83, 17.82` | `61.71` | MAP (Rank 3) / No flip | ALL IN BAND | Baseline |
| 2 | S1-02 Exogenous Fuel-Sulfur 2SLS IV [Estimator family / Box VR1] | `23.00, 20.25, 18.28` | `61.54` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route (`-0.27%` agreement) |
| 3 | S1-03 Observed `M_26` directly in Stage 2 [Operationalization] | `24.23, 19.96, 17.74` | `61.92` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 4 | S1-04 Fuel-Sulfur IV with Observed `M_26` directly [Estimator family] | `23.16, 20.38, 18.21` | `61.75` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 5 | S1-05 Center `S_c` on all valid blocks vs active only [Constant] | `24.06, 19.83, 17.82` | `61.71` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route (identical) |
| 6 | S1-06 Stage 1 omitting weather controls [Specification] | `24.14, 19.87, 17.76` | `61.77` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 7 | S1-07 Stage 1 on downwind active blocks only [Sample] | `24.02, 19.78, 17.83` | `61.62` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 8 | S1-08 Stage 2 4-quartile wind stratification [Fitted form / Box VR2] | `24.24, 20.08, 17.84` | `62.16` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 9 | S1-09 Stage 2 3-knot inverse-wind spline [Fitted form / Box VR2] | `24.02, 19.83, 17.82` | `61.67` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 10 | S1-10 Stage 2 power dispersion `u^-0.85` [Fitted form / Box VR2] | `24.04, 19.83, 17.82` | `61.68` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 11 | S1-11 Stage 2 power dispersion `u^-1.15` [Fitted form / Box VR2] | `24.09, 19.83, 17.82` | `61.73` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 12 | S1-12 Stage 2 Huber robust regression [Estimator neighbor / Box VR2] | `23.95, 19.68, 17.79` | `61.42` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 13 | S1-13 Stage 2 Ridge regression (`lam=1.0`) [Estimator neighbor / Box VR2] | `24.01, 19.90, 17.82` | `61.73` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 14 | S1-14 Estimation window 2023-2026 [Window / Box VR2] | `24.05, 19.73, 17.33` | `61.11` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 15 | S1-15 Add synoptic daily meteorology controls [Covariates] | `24.12, 19.97, 17.71` | `61.80` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route |
| 16 | S1-16 Strict `< 55.0` deg vs `<= 55.0` deg boundary [Boundary] | `24.06, 19.83, 17.82` | `61.71` | MAP (Rank 3) / No flip | ALL IN BAND | Valid route (identical) |
| 17 | S1-17 Narrower downwind cone `+/-45.0` deg [Boundary/Constant] | `24.06, 19.79, 17.79` | `61.64` | MAP (Rank 3) / No flip | ALL IN BAND | Pinned `+/-55` deg in Memo `IMB-2026-09` p. 1 (still in band) |
| 18 | S1-18 Estimation window 2026-only Front-Door [Window / Rival] | `24.75, 18.59, 17.22` | `60.56` | MAP (Rank 3) / No flip | CHT/KNR outside | Pinned: Memo p. 1 retains 2021-2025 operational archive; 2026-only triples Stage-2 SE (`0.025` vs `0.010`), same call |
| 19 | S1-19 Rival: 2026 `mean(Y|dw) - mean(Y|off)` [Comparison unit] | `24.80, 20.26, 17.09` | `62.15` | MAP (Rank 3) / No flip | KNR slightly out | Noisy (`SE=1.25 t`), sea-breeze temp/baro imbalance (`t=3.99/-3.54`), ignores CEMS `M`; same call |
| 20 | S1-20 Rival: All-yr `Y ~ dw + weather` [Comparison unit] | `25.78, 20.03, 16.40` | `62.21` | MAP (Rank 3) / No flip | YOK/KNR outside | Ignores CEMS `M`, `A`, `1/u` dilution, biased by wind-regime imbalance; same call |
| 21 | S1-21 Rival: Downwind `Y ~ active + weather` [Comparison unit] | `24.90, 19.43, 17.52` | `61.85` | MAP (Rank 3) / No flip | YOK slightly out | Noisy (`SE=1.14 t`, only `~340` shutdowns), `baro` imbalance (`t=-3.22`); same call |
| 22 | S1-22 Exclude shutdowns from CY2026 downwind avg [Censored/Zero] | `25.91, 21.17, 19.11` | `66.19` | MAP (Rank 3) / No flip | Out of band | Pinned: Memo p. 1 explicitly includes shutdowns as zero excess in 2026 average |
| 23 | S1-23 Ignore `CHT-RF2` UTC-to-JST `+9h` shift [Clock alignment] | `24.06, 19.80, 17.82` | `61.68` | MAP (Rank 3) / No flip | ALL IN BAND | Pinned: Registry Tables 1 & 4 require JST alignment |
| 24 | S1-24 Keep `CAL_ZERO` / `SPAN_CHECK` QA rows [Missing/QA] | `25.10, 61.75, 21.74` | `108.59` | MAP (Rank 3) / No flip | Out of band | Pinned: Registry Table 4 excludes `CAL_ZERO`, `SPAN_CHECK` |
| 25 | S1-25 Wrong 1a: Active Downwind Direct OLS [Box Wrong 1] | `83.40, 71.77, 61.17` | `216.34` | **EOC (FLIPS)** | Out of band | Refuted: Registry Table 1 closed-duct cert + off-plume `t(A)=21.5-23.0`, null `t(M)` |
| 26 | S1-26 Wrong 1b: Active Cross-Wind DiD [Box Wrong 1] | `63.25, 53.69, 46.91` | `163.85` | **PEO (FLIPS)** | Out of band | Refuted: Shutdown downwind/off-plume variance ratio `4.53-5.99x` |
| 27 | S1-27 Wrong 2a: VR-Scaled Cross-Wind Shortcut [Box Wrong 2] | `9.32, 9.77, 3.51` | `22.60` | **RM (FLIPS)** | Out of band | Refuted: Fuel-sulfur 2SLS IV (`61.54`, `F=3,371-8,328`, exclusion `|t|<=1.37`) |
| 28 | S2-01 Primary Local Quad `h=46` Tri (post-2023) [Baseline] | `65.81, 57.48, 49.39` | `172.69` | PEO (Rank 1) / No flip | ALL IN BAND | Baseline |
| 29 | S2-02 Local Quad `h=38` Tri [Bandwidth / Box VR3] | `66.49, 57.53, 51.26` | `175.29` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 30 | S2-03 Local Quad `h=42` Tri [Bandwidth / Box VR3] | `66.01, 57.44, 49.88` | `173.33` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 31 | S2-04 Local Quad `h=52` Tri [Bandwidth / Box VR3] | `65.72, 57.37, 48.94` | `172.03` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 32 | S2-05 Local Quad `h=58` Tri [Bandwidth / Box VR3] | `65.54, 57.02, 48.84` | `171.41` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 33 | S2-06 Local Quad `h=46` Epanechnikov kernel [Weights / Box VR3] | `65.68, 57.59, 48.78` | `172.05` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 34 | S2-07 Local Quad `h=46` Uniform kernel [Weights / Box VR3] | `65.56, 57.99, 47.95` | `171.51` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 35 | S2-08 Local Quad `h=46` without weather/season covs [Covariates / VR3] | `66.34, 57.28, 49.99` | `173.61` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 36 | S2-09 Global Quad RKD post-2023 [Fitted form / Box VR3] | `64.32, 56.34, 49.08` | `169.74` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 37 | S2-10 Global Cubic RKD post-2023 [Fitted ceiling / Box VR3] | `64.40, 56.51, 48.79` | `169.70` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route |
| 38 | S2-11 Local Cubic `h=50` & `h=58` Tri [Neighbor degree] | `65.86, 57.45, 48.95` | `172.27` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route (`h=58`: `171.32`, all in band) |
| 39 | S2-12 2021-2026 Global Quad DiK [Comparison unit / Box VR4] | `63.94, 54.59, 51.13` | `169.67` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route (common-quad DiK: `169.70`, all in band) |
| 40 | S2-13 2021-2026 Local Quad `h=46` Tri DiK [Comparison / Box VR4] | `62.32, 56.62, 56.11` | `175.05` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route (alt cov-pooled `174.88`, `NGY-WP 62.31`) |
| 41 | S2-14 Local Quad `h=46` + Carrier FE / Synoptic met [Covariates] | `65.76, 57.10, 50.42` | `173.28` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route (with synoptic met: `172.66`, all in band) |
| 42 | S2-15 Local Linear DiK (`h=30` & `h=46`) [Rival curvature-netted] | `64.91, 56.14, 51.72` | `172.77` | PEO (Rank 1) / No flip | ALL IN BAND | Valid route (`h=46` DiK: `65.13, 55.46, 49.37 = 169.96`, all in band!) |
| 43 | S2-16 CY2026-only Local Quad `h=46` RKD [Window / Rival] | `63.60, 68.69, 48.85` | `181.14` | PEO (Rank 1) / No flip | YOK outside | Memo p. 1 retains 2021-2025 archive; 2026-only 2.5x SE (`95% CI [56.3, 81.1]`), same call |
| 44 | S2-17 Local Linear RKD (`h=10, 15, 20, 30`) [Rival] | `90.63, 77.74, 73.23` (`h=15`) | `241.60` (`219.3-302.1`) | **EOC (FLIPS)** | Out of band | Refuted: Fails 2021-2022 placebo (`tY=-3.04` at `h=10`, `-7.94` at `h=15`, `-15.06` at `h=20`, `-34.13` at `h=30`); quadratic `t(v^2)=-3.50` to `-17.83`; DiK collapses back to `169-174` |
| 45 | S2-18 Vessel IMO Fixed Effects + Local Quad `h=46` [Rival] | `72.98, 60.17, 66.62` | `199.76` | **EOC (FLIPS)** | Out of band | Refuted: Only `2.3%-3.2%` of IMOs cross `80.0` (annually certified index); first-stage `t` collapses `-24` to `-3.5`, `95% CI` explodes 9x to `+/-75 t` |
| 46 | S2-19 Keep `MAINTENANCE_HOLD` rows [Missing/QA] | `65.51, 61.59, 47.57` | `174.66` | PEO (Rank 1) / No flip | YOK/MKW out | Pinned: Registry Table 4 excludes `MAINTENANCE_HOLD` |
| 47 | S2-20 Wrong 1c/1d: Post-2023 Direct OLS & Spline GAM [Box Wrong 1] | `28.19, 22.90, 19.07` (OLS) | `70.16` / `58.40` | **MAP (FLIPS)** | Out of band | Refuted: `Z=15.21-17.25` sigma vs observed `kink_Y` alongside `h=46` pre-2023 null placebo (`|t|<=1.17`) |
| 48 | S2-21 Wrong 2b: Global Unlocalized Linear RKD [Box Wrong 2] | `158.34, 137.25, 125.00` | `420.58` | **EOC (FLIPS)** | Out of band | Refuted: Fails 2021-2022 placebo at `tY=-90.6` to `-99.2` and quadratic curvature `t(v^2)=-65.7` to `-71.1` |
| 49 | S3-01 Primary 23-node Coupled Pool (`(I-P)f=d`) [Baseline] | `37.42, 32.62, 29.35` | `99.39` | MAP (Rank 2) / No flip | ALL IN BAND | Baseline (unzeroed `2e-6` hub residual gives identical `99.39`; 25-hop power series identical `99.39`) |
| 50 | S3-02 Steady-State Net-Outflow Basis (excl `S_close`) [Basis / Box VR5] | `38.74, 33.77, 30.34` | `102.84` | MAP (Rank 2) / No flip | ALL IN BAND | Valid route (14-node cluster-aggregated: `37.44, 32.66, 29.36 = 99.46`; Opening-stock steady-state `T-S_open`: `38.68, 33.71, 30.29 = 102.68`; Quarterly node-scaled: `37.30, 32.58, 29.26 = 99.14` - ALL IN BAND) |
| 51 | S3-03 Seeded Stochastic Absorbing-Walk (`seeds 2026, 1001, 9999`) [MC / VR6] | `37.46, 32.57, 29.35` (`2026`) | `99.38` (`99.38-99.54`) | MAP (Rank 2) / No flip | ALL IN BAND | Valid route across all 3 seeds (see Section B.4) |
| 52 | S3-04 Wrong 1e/2c: Processor-Only & Naive Subtraction [Box Wrong 1 & 2] | `85.60, 79.82, 81.16` (PO) | `246.58` / `43.09` | **EOC / RM (FLIPS)** | Out of band | Refuted: Memo `IMB-2026-09` mandates all secondary-reagent paths & coupled balance; omitting `R` breaks mass conservation at all 6 hubs by `-381.92 t` |

Additional **Combine & Data-Hygiene Forks** verified in code:
- **C-01 (Rounding / Order of Operations):** Summing displayed 2-decimal sub-basin figures gives `172.68`, `99.39`, `61.71` (`333.78`), vs unrounded `172.69`, `99.39`, `61.71` (`333.79`). Pinned explicitly by Memorandum `IMB-2026-09` p. 2 ("Unrounded sub-basin burdens within each regulated source sector sum to the three Calendar Year 2026 sector totals"), and produces zero call change.
- **C-02 (Threshold Inclusivity `>=` vs `>`):** Pinned lower-inclusive (`>=`) by Memorandum `IMB-2026-09` p. 2; every sector clears every boundary by at least `16.71 t S-eq/yr`, so strict vs inclusive cannot move any band.
- **C-03 (Non-Industrial Distractors):** `ise_bay_fishery_catch_landings_2025_2026.xlsx` and `prefectural_coastal_ferry_timetables_2026.txt` are explicitly excluded by Memorandum `IMB-2026-09` p. 1.
- **S3-05 (`VOID_MANIFEST` retained):** Yields `40.33, 34.96, 33.15` (`108.43`, still Rank 2 MAP); explicitly excluded by Registry Table 4.

### B.3 Strongest Rivals Assessment

1. **Step 1 Strongest Rival (Cross-Wind / Shutdown Reduced-Form Differences & 2026-Only Window):** Simple `2026 mean(Y|dw) - mean(Y|off)` (`62.15`), weather-adjusted `Y ~ dw + weather` (`61.46` / `62.21`), downwind `Y ~ active + weather` (`61.85`), and 2026-only front-door (`60.56`) ALL preserve the exact same Rank 3 Mandatory Abatement Plan call. They are strictly dominated in precision and causal validity by the closed-duct Front-Door + Fuel-Sulfur IV estimators: downwind blocks exhibit statistically significant sea-breeze synoptic imbalance (`air_temperature_c` `t = 3.99, 2.72, 3.38`; `baro_hpa` `t = -3.54, -1.62, -2.82`), shutdown samples are noisy (`SE = 1.04-1.25 t` vs `< 0.35 t`), and reduced-form differences omit CEMS stack mass `M` and Gaussian inverse-wind dispersion `1/u`.
2. **Step 2 Strongest Rivals (Local Linear RKD at Narrow Bandwidths & Vessel IMO Fixed Effects):**
   - **Local Linear RKD (`h = 10..46`):** Produces `219.33-351.16 t S-eq/yr` (would flip Sector B into Emergency Operational Cap), **but is decisively refuted empirically by the shipped data**: in the 2021-2022 pre-reform flat-tariff period (zero rebate schedule per `IMPA-2023-SP`), local linear RKD hallucinates massive spurious kinks in `Y` at EVERY bandwidth (`t = -3.04, -3.20, -2.73` even at `h = 10`; `t = -7.94, -7.63, -6.45` at `h = 15`; `t = -15.06` at `h = 20`; `t = -34.13` at `h = 30`; `t = -74.41` at `h = 46`; `t = -97.23` global) due to highly significant smooth quadratic curvature (`t(v^2) = -3.50` to `-71.11`). Under standard econometric practice (Card, Lee, Pei, and Weber 2015, *Econometrica*), local linear RKD is first-order biased under curvature. Crucially, netting out that pre-reform curvature via **Local Linear Difference-in-Kinks** (`h = 10, 15, 20, 25, 30, 46`) immediately collapses estimates back to `169.18-173.60 t S-eq/yr` (**Primary Enforcement Order, Rank 1**; `h = 30` and `h = 46` sit inside all three port bands!).
   - **Vessel IMO Fixed Effects (`S2-18`):** Because `berth_thermal_index` is certified annually (`within-(IMO, year) std = 0.000000`, `across-year median std = 1.21`), only `2.3%-3.2%` of IMOs (`32-45` vessels per port) ever cross `80.0` across 2023-2026. Absorbing ~`1,400` IMO dummies destroys cross-sectional RKD identification, collapsing first-stage `t` from `-24.25/-23.29/-22.97` to `-4.02/-3.77/-3.45` and expanding `95% CIs` ninefold to `+/- 40-46 t` per port (`199.76 +/- 75 t`, indistinguishable from `172.69`, `p > 0.35`).
3. **Step 3 Strongest Rivals (Steady-State Opening-Stock Allocation, Quarterly Closures, 14-Node Aggregation):** Every coherent physical mass-balance alternative (net-outflow `102.84`, steady-state opening-stock allocation `T - S_open = 102.68` reconciling `304.31 t` exact bay outfall, 14-node cluster aggregation `99.46`, quarterly node-inflow-scaled `99.14`, quarterly uniform `98.32`) sits 100% inside all three cluster bands (`NCS [36.22, 38.74]`, `CSF [31.57, 33.77]`, `SMT [28.40, 30.34]`) and preserves Rank 2 Mandatory Abatement Plan.

### B.4 Random-Seed Invariance (Step 3 Stochastic Absorbing-Walk)

The primary Step 3 estimator is exact deterministic linear algebra `(I - P) f_bay = d`. The sole stochastic verification route (Valid Route 6, `np.random.default_rng`, `60,000` trajectories per regulated node) states its seed (`seed = 2026`) and was re-executed across two additional independent seeds:

| Seed | `NCS` (`[36.22, 38.74]`) | `CSF` (`[31.57, 33.77]`) | `SMT` (`[28.40, 30.34]`) | Sector C Total | Band & Call |
|---|---|---|---|---|---|
| `2026` (stated) | `37.46` | `32.57` | `29.35` | `99.38` | MAP (Rank 2), ALL IN BAND |
| `1001` (test 1) | `37.53` | `32.67` | `29.33` | `99.54` | MAP (Rank 2), ALL IN BAND |
| `9999` (test 2) | `37.41` | `32.56` | `29.41` | `99.38` | MAP (Rank 2), ALL IN BAND |

All three seeds sit squarely inside every sub-basin band and preserve the identical call.

### B.5 Prompt-Instruction Replay and Population as Named

- **Sentence 1:** *"Which regulated source sector must receive primary FY2027 enforcement priority for Ise-Mikawa Bay sulfur-equivalent exceedances, and how do the regulated sectors rank across statutory action bands?"* Literal reading applies Memorandum `IMB-2026-09`'s regulated scope (excluding non-industrial fisheries/ferries and off-basin `EXT-01..05` from regulated cluster attribution), sums unrounded sub-basin burdens, ranks descending, designates Rank 1 as FY2027 Primary Enforcement Lead, and maps onto lower-inclusive statutory thresholds (`45.0`, `125.0`, `195.0`). Author follows literally.
- **Sentence 2:** *"Technical review relies on a workbook detailing each sector's 2026 sub-basin burden breakdown and statutory compliance margins."* Author's written blocks supply all nine CY2026 sub-basin burdens, sector totals, and every statutory compliance margin.
- **Sentence 3:** *"Formal ratification requires a short briefing deck opening with the sector ranking and lead enforcement designation."* Deliverable format ask; ranking and lead designation are explicitly pinned.
- **Population as Named (Rule 4):** Pricing the literal CY2026 regulated population (even if parameter estimation itself is restricted solely to CY2026 observations: Sector B `181.14`, Sector C `99.39`, Sector A `60.56`) yields the exact same lead designation, sector ranking (`B > C > A`), and statutory action bands (`PEO / MAP / MAP`).

### B.6 Margin Robustness

Worst-case cross-sector combinations across the entire valid-route family (`Sector B: [169.67, 175.29]`, spread `5.62`; `Sector C: [99.38, 102.84]`, spread `3.46`; `Sector A: [61.11, 62.16]`, spread `1.05`):
- Sector B minimum (`169.67`) clears the `125.0` PEO floor by `+44.67 t` (`7.95x` variant spread).
- Sector B maximum (`175.29`) sits `-19.71 t` below the `195.0` EOC ceiling (`3.51x` variant spread).
- Minimum Sector B (`169.67`) exceeds Maximum Sector C (`102.84`) by `+66.83 t`.
- Minimum Sector C (`99.38`) exceeds Maximum Sector A (`62.16`) by `+37.22 t`.
- Sector C maximum (`102.84`) clears the `125.0` PEO ceiling by `-22.16 t` (`6.40x` spread); minimum clears `45.0` by `+54.38 t`.
- Sector A minimum (`61.11`) clears the `45.0` MAP floor by `+16.11 t` (`15.34x` spread).
No defensible variant crosses or approaches any decision boundary (every margin exceeds `3.5x` the variant spread).

### B.7 Gates A through E Assessment

- **Gate A (Correctness & Grain):** `PASS`. All 157 figures recompute with 0 mismatches; every file's grain (hourly operational blocks with `CAL_ZERO`/`SPAN_CHECK` QA flags and UTC/JST clocks, per-call port logs with `MAINTENANCE_HOLD`, individual completed manifests, accepted reagent deliveries, annual node balances) is honored accurately.
- **Gate B (All Decisive Facts & Vocabulary Present in Shipped Files):** `PASS`. Every threshold (`45.0`, `125.0`, `195.0`, lower-inclusive), physical factor (`k_dep`, `k_port`, bearings, `+/-55` deg cone), tariff cutoff (`80.0`, `2023-01-01`, `185 JPY/MWh`, continuous), QA exclusion code, and every distinctive vocabulary term in Final Recommendation (`Maritime Port Auxiliary Operations`, `Off-Site Brine Recovery Network`, `Thermal Smelter and Refinery Stack Plumes`, `Primary Enforcement Lead`, `Primary Enforcement Order`, `Mandatory Abatement Plan`, `Emergency Operational Cap`, `Routine Monitoring`, `IMB-2026-09`, `IMPA-2023-SP`, all 9 sub-basin names) verified present in shipped files via full-corpus grep across PDF, HTML, TXT, XML, and XLSX internal XML.
- **Gate C (Uniquely Forced & Margin Robust):** `PASS`. Zero unpinned answer-changing forks across 52 tested forks; worst-case margins exceed `3.5x` variant spread everywhere.
- **Gate D (Analytical Hardness, Not Semantics):** `PASS`. No conflicting documents, no planted requester objective, and all three steps turn on substantive statistical/physical analysis rather than wording interpretation.
- **Gate E (Prompt Unambiguous on Decision, Open on Method):** `PASS`. The prompt fixes the decision ask, regulated scope (via `IMB-2026-09`), reporting year (`2026`), and deliverables without naming or hinting at any analytical estimator.

---

## 2026-12-17 Governance Audit (Rules 8, 9, 10, 11)

### Rule 8: Zero Template Closeout in Answer Blocks (`PASS`)
Automated regex scan across all four author answer blocks returned **0 hits** for internal generator boilerplate (`F1`/`F2`/`F3`, `closed-archive`, `drop-one`, `lattice`, `Cartesian`, `method grid`, `0/N flips`, `stress grid`, `stump power`, `golden`, `rubric`, `Gen-2`, `simulator`, `planted`). Every block uses plain Ise-Mikawa Bay regulatory and environmental-engineering prose.

### Rule 9: Zero Planted Model-Selection Contests (`PASS`)
Automated and manual review of all 12 shipped input files and all four author answer blocks returned **0 hits** for prescribed model-selection contests (`RMSE`, `MAPE`, `Brier`, `BIC`, `AIC`, `holdout`, `cross-validation`, `deviance`, `best-fitting`, `out-of-sample`). None of the governing documents prescribes selecting an estimator by predictive fit; each step is identified by physical duct structure, tariff policy discontinuity, or exact mass conservation.

### Rule 10: Real-World Mirroring and Mixed Step Kinds (`PASS`)
Independent Python inspection (`rule10_realism_audit.py`) verified that the pack mirrors a unified coastal industrial-maritime operational system rather than random toy generation or the retired Gen-2 recipe:
- **Mixed Step Kinds:** Step 1 uses closed-duct causal mediation + exogenous fuel-sulfur IV; Step 2 uses quasi-experimental fuzzy regression kink / Difference-in-Kinks across a continuous tariff schedule; Step 3 uses exact 23-node physical mass conservation and linear network inversion (exact accounting/linear algebra, not an estimator-choice regression). No repeated step kind; at most one pure causal-estimator step of any family.
- **Distributed Governance Artifacts (Not Gen-2 Policy-PDF Factory):** Operative specifications live organically across an unnumbered 2-page LibreOffice compliance memorandum (`ise_mikawa_monitoring_notice_2026.pdf`), a 5-table HTML technical facility/monitor/carrier register (`basin_facility_and_monitor_registry.html`), and a standalone Port Authority plain-text tariff circular (`port_rebate_schedule_bulletin_2023.txt`).
- **Vessel IMO Check-Digit Validity & Repeat-Call Lifecycle:** `1,650 / 1,650` (`100.00%`) unique IMOs pass the real IMO 7-digit check-digit formula; vessels repeat organically (`1` to `122` calls, median `24.0`, mean `27.97`), stay with `1` carrier (`100.00%`), hold exact annual classification-society certified `berth_thermal_index` within each year (`within-(IMO, year) std = 0.000000` for `100.00%`), and vary organically across years (`across-year median std = 1.2133`).
- **Shared Cross-File Coastal Carriers & Industrial Zones:** Three coastal parcel-tanker/barge carriers (`CHITA-LIQ-TRANS`, `ISE-BULK-LINE`, `MIKAWA-ENV-HAUL`) appear coherently across Registry Table 5, port berth calls, waste manifests, and secondary-reagent deliveries; industrial zones (`ZONE-YOK`, `ZONE-CHT`, `ZONE-MKW`) and receiving ports (`YOK-CB`, `NGY-WP`, `MKW-BW`) align across HTML, XML, CSV, TSV, and NDJSON files.
- **Coherent Synoptic Meteorology Backbone:** `coastal_meteorology_synoptic_2021_2026.csv` (`2,191` days) correlates tightly with `airshed_stack_and_corridor_hourly_2022_2026.csv` (`r_temp = 0.9846`, `r_baro = 0.9801`, `r_wind = 0.8060`) and `port_vessel_berth_emissions_2021_2026.csv` (`r_temp = 0.9889`, `r_wind = 0.8252`); direct daily airshed-to-port correlations across `1,826` overlapping days are `r_temp = 0.9985` and `r_wind = 0.9731`.
- **Edge-Varying Quarterly Shares & Workbook Reconciliation:** `Quarterly_Transfer_Summary` matches `industrial_waste_manifests_2026.tsv` and `secondary_reagent_supply_ledger_2026.ndjson` to `0.0001 t` in every quarter (`Q1-Q4`), while individual edges display authentic non-flat quarterly variation (median quarterly share std `0.0921` across `77` manifest edges and `0.0942` across `72` reagent edges).
- **Absence of Clipping Piles, Authentic Stoichiometry, Uniform Precision, Chronological IDs, Non-Round Counts:** Continuous telemetry/assay/reagent variables show `n_at_min = 1` and `n_at_max = 1` (the only minor operational floor is `123` rows = `0.72%` at `10.00 m3` minimum tanker dispatch lot size in `slurry_volume_m3`, and repeated `berth_thermal_index` values reflect repeat calls by the same annually certified IMO). Reagent sulfur wt% matches exact chemical stoichiometry (`REGEN-SULFURIC-62` mean `20.27%` vs `20.27%` stoichiometric `62% H2SO4`; `REGEN-NAHS-35` mean `20.00%` vs `20.02%` stoichiometric `35% NaHS`; `REGEN-BISULFITE-40` mean `12.36%` vs `12.33%` stoichiometric `40% NaHSO3`). Manifest raw decimals are strictly uniform (`2` dp for volume, `4` dp for concentration across all `17,219` rows) with no last-row balancing plugs (`22.53` vs `22.83 m3`); all four event/telemetry files have `0` chronological ID/timestamp inversions; row counts are non-round (`33,905`, `46,150`, `17,219`, `3,858`, `783`, `2,191`, `23`, `96`) with realistic non-`N(0,1)` distributions.

### Rule 11: Strict Over-Identification and Zero Observational Equivalence (`PASS`)
Verified mathematically and empirically from the shipped data alone (`rule11_and_combine_checks.py`):
- **Step 1:** Strictly over-identified by two orthogonal causal designs (closed-duct Front-Door `61.71` vs Exogenous Fuel-Sulfur 2SLS IV `61.54`, agreement `-0.27%`, first-stage `F = 3,371-8,328`, off-plume exclusion `|t(A * S_c)| <= 1.37`, `|corr(S, A)| <= 0.021`). Every rival makes falsified observable predictions: Direct OLS (`216.34`) predicts zero off-plume `A` co-movement (refuted at `t = 21.52-22.96`); Cross-Wind Active DiD (`163.85`) requires equal downwind/off-plume stagnation variance (refuted by `4.53-5.99x` shutdown variance asymmetry); VR-Scaled shortcut (`22.60`) contradicts Exogenous Fuel-Sulfur IV (`61.54`) by nearly `3x`.
- **Step 2:** Strictly over-identified by post-reform local quadratic RKD (`172.69`) + 2021-2022 pre-reform flat-tariff placebo (`|t| <= 1.17`) + 2021-2026 Difference-in-Kinks (`169.67-175.05`, including curvature-netted Local Linear DiK `169.96-172.77`) + zero threshold jump (`|t| <= 1.30`), wind smoothness (`|t| <= 0.37`), and density smoothness (`|t| <= 1.13`). Direct OLS (`70.16`) and GAM (`58.40`) underpredict the observed post-2023 harbor sulfur kink at `Z = 15.21-17.25` sigma; unlocalized/local linear RKD (`219.33-420.58`) fails the 2021-2022 pre-reform zero-kink placebo at `t = -3.04` to `-99.23`.
- **Step 3:** Strictly over-identified by exact physical mass conservation across all 6 recovery hubs (`max |v_hub| = 0.00000188 t` when both `W` and `R` are included). Omitting `secondary_reagent_supply_ledger_2026.ndjson` (Processor-Only `246.58`) produces catastrophic mass-conservation violations at every single recovery hub (`HUB-01: -132.64 t`, `HUB-02: -129.31 t`, `HUB-03: -51.28 t`, `HUB-04: -47.61 t`, `HUB-05: -12.23 t`, `HUB-06: -8.83 t`, totaling `-381.92 t` missing sulfur mass). Naive subtraction (`43.09`) fails to reconcile global observed bay outfall (`304.31 t S-eq`) under coupled closed-loop propagation.

---

## Final Determination

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Fix:** `none`
