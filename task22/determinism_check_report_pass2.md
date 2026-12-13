# Holistic Audit v6 -- Determinism Check Report (Pass 2): `task22`

- **Audit date:** 2026-12-13 (mode: `determinism`; Step 0, Part A, Part B + Gates A–E)
- **Workspace:** `/tmp/holistic-task22-determinism-rc996fq_` (`inputs/`: 16 files; isolated from author notes/generators/goldens)
- **Shipped MD5s (`manifest.json`):**
  - `prompt.txt`: `3f8388dd0d9cc0ee243b05a834c12f21`
  - `target.zip`: `261af3f065f1711ee6c3cedb45a09427`
  - `submission.md`: `9f6cea64f869531b6015018d6796beac`

---

## Verdict & Disposition

- **Verdict:** **`DETERMINISTIC`** (with `SOLUTION_WRONG` diagnostic-claim flag on two Step 1 strict 2022–2025 OOT sub-figures that do not reproduce under the stated substation fixed-effects model)
- **Disposition:** **`FIX_NOW`** (answer-block edits only in `submission.md`; **no changes** required to `prompt.txt` or `target.zip`)
- **Gates A–E:**
  - **Gate A (Solution correctness):** **FAIL (repairable in blocks)** -- All 6 district totals, all 24 stream-district figures, the committed recommendation (**Coimbra**), all supplementary descriptive figures, both tempting wrong approaches, the 2,401 Cartesian combinations, and all 8 +/-20% perturbations reproduce to `0.00` MWh/yr. However, two Step 1 strict 2022–2025 OOT diagnostic claims in `Step-by-Step` (`4.921 MWh/event` and `10.638 MWh/event gap`) and the `Alternatives Box` (`96.86 vs 85.22 MWh` 2026 OOT district-total RMSE) do **not** reproduce under Step 1's stated substation fixed-effects OLS (`0.671 MWh/event`, `12.029 MWh/event gap`, and `29.55 vs 25.15 MWh`). Forensic replay proved to 4 decimal places that both numbers came from accidentally passing `period_date` dummies (time FE) instead of `substation_id` dummies (substation FE) into the 2022–2025 OOT snippet.
  - **Gate B (Every decisive fact present in inputs):** **PASS** -- All rules, additive identity, stream definitions, conformance rules, empirical selection criterion (Directive RETN-GRP-2028-09 Sections 1–5), physical registers, telemetry, and 2028 plan schedules are in the 16 shipped files. All distinctive terms in the recommendation appear verbatim in the inputs; zero external dependencies.
  - **Gate C (Uniquely forced, no defensible alternative flips call):** **PASS** -- **Coimbra** wins 100% of 29 forks run in code (0 flips), 100% of 2,401 valid-route Cartesian combinations (min lead `+72.16 MWh/yr`), and the strongest non-baseline combined rival across all 4 streams simultaneously (`+88.83 MWh/yr`, or `+23.51 MWh/yr` even with dominated district-specific surge pooling). Every fork moving any district stream figure outside its stated band is cleanly pinned by Directive RETN-GRP-2028-09, cross-archive homogeneity/OOT checks, or standard statistical practice.
  - **Gate D (Analytical difficulty, not semantic ambiguity):** **PASS** -- Difficulty lives in four genuine power-systems modeling steps on honest archives, not prompt semantics.
  - **Gate E (Prompt unambiguous on decision, open on method):** **PASS** -- Single committed grant call across the 6 named mainland districts from closed archives through December 2026; both deliverables specified without leaking methods.

---

## Holistic Audit v6 Summary Lines

- **correctness:** `mostly_correct_with_diagnostic_mismatches` (100% of headline/graded figures exact; 2 non-reproducing Step 1 OOT diagnostic claims in Step-by-Step / Alternatives Box)
- **figures_checked:** 94 (6 totals + 24 stream-district values + 24 band bounds + 16 conformance counts + 24 validation/route/wrong-approach/sensitivity claims)
- **mismatches:** 2 load-bearing diagnostic mismatches (plus 3 minor self-rebuilding wording clarifications):
  1. Step 1.3 claims strict 2022–2025 OOT busbar training gives `4.921 MWh/event` RMSE and `10.638 MWh/event` quartile gap on the 2026 `72%–95%` band (`n = 154`). Actual strict 2022–2025 OOT substation-FE OLS (`substation_id` FE + `|outdoor_temp_c - 18.0|` + `industrial_activity_idx`) gives **`0.671 MWh/event`** (`0.6712`) RMSE and **`12.029 MWh/event`** (`12.0285`) gap. (`4.9212` and `10.6382` reproduce only when `period_date` time-FE replaces `substation_id` FE.)
  2. Alternatives Box item 1 claims district-specific vs network-wide surge pooling gives `worse 2026 OOT district-total RMSE (96.86 vs 85.22 MWh)`. Actual strict 2022–2025 substation-FE `phi_2225` evaluated on 2026 realized events gives **`29.55 vs 25.15 MWh`** (still favoring network-wide pooling; `96.86 vs 85.22 MWh` reproduces only under the same accidental `period_date` time-FE `phi`).
  3. Minor wording (Rule 6): Step 1.3 & Wrong Approach 1 booked-utilization OLS reproduces `7.384 MWh/event`, `-0.784` gap, and `1,280.19 / 1,118.63 / 560.61` specifically when fit **by district** (pooled-network OLS gives `7.734`, `-0.887`, and Aveiro `1,352.26`).
  4. Minor wording (Rule 6): Wrong Approach 2 totals `1,252.84 / 1,097.57 / 506.31` reproduce using the **circuit-level pilot post/pre MWh ratio** (`0.68661`), whereas circuit-level pilot DiD (`0.68572`) gives `1,252.45 / 1,096.95 / 506.07` (0.39 MWh difference, same ranking/call).
  5. Minor wording (Rule 6): Alternatives Box item 3 lists 5 non-baseline estimators (6 total with baseline), whereas Combine cites `2,401 = 7^4` combinations of 7 estimators per step (adding `raw-space NLS CLPU`, Coimbra `296.00`, Evora `294.82`, completes 7 per step); Alternatives Box item 1's parametric Gamma replay should state deterministic moments expectation (no unseeded MC).
- **decision_reproduces:** `yes` (**Coimbra** at `1,124.60 MWh/yr`, `+92.76 MWh/yr` over runner-up **Evora** at `1,031.84 MWh/yr`)
- **determinism:** `pinned` (decision forced across all 29 forks and strongest rival; all out-of-band forks pinned by Directive RETN-GRP-2028-09 or data/statistical checks)
- **unpinned_forks:** `none`
- **giveaways:** `none` (zero recommendation/figure hits in `retn_2028_priority_grant_directive.pdf`; numeric string hits in large CSVs are coincidental telemetry entries; distractors explicitly excluded by Directive Section 1)

---

## Step 0: Pre-flight

- **Answer present:** Pass. Final Recommendation, Supplementary Questions (1–4), Step-by-Step (Independent steps 1–4 + Combine), and Alternatives Box (Valid routes 1–4 + Tempting wrong approaches 1–2) are complete with computed values.
- **Inputs belong to this task:** Pass. All 16 shipped files match Redes Eletricas do Tejo e Norte, S.A. (RETN), the 6 mainland Portuguese districts (`Aveiro`, `Braga`, `Coimbra`, `Evora`, `Leiria`, `Setubal`), closed archives through 31 December 2026 (`2022–2026` and `2024–2026`), the 2028 operating plan/bookings, and Directive `RETN-GRP-2028-09` (issued 7 May 2027, effective 14 May 2027).

---

## Part A: Independent Derivation & Verification

### 1. Conformance & Active Record Counts
Applying Directive Section 5 (exact dedup, `record_status == 'ACTIVE'`, canonical district strings, mixed Portuguese `DD/MM/YYYY` & ISO date parsing, `kW -> MW` busbar conversion) reproduces every stated count exactly:
- `bay_occupant_bookings_2022_2026.csv`: 57,035 raw -> drop 612 exact dup, 263 TEST/CANCELLED -> **56,160** active (48 substations, 144 bays, 130 biweekly periods, 60 occupants = 10/district).
- `substation_busbar_metering_2022_2026.csv`: 6,347 raw -> drop 63 exact dup, 44 TEST/CANCELLED -> **6,240** active (**1,588** `kW` rows converted by `/ 1,000`).
- `tie_contingency_events_2022_2026.csv`: 1,356 raw -> drop 19 exact dup, 8 TEST/CANCELLED -> **1,329** active.
- `bay_thermal_register.csv`: **144** bays; `planned_bay_bookings_2028.csv`: **5,184** rows (1,728 bay-months).
- `grid_bus_voltage_hourly_2024_2026.csv`: 159,709 raw -> drop 1,247 exact dup, 638 TEST -> **157,824** active (6 districts x **26,304** hours, 2024-01-01 00:00 through 2026-12-31 23:00 incl. leap day).
- `subtransmission_outage_log_2024_2026.csv`: 825 raw -> drop 13 exact dup, 8 TEST/CANCELLED -> **804** active (**742** `CUSTOMER_OUTAGE`, **62** `BACKUP_RELAY_ALARM` with `0.0` MWh); `subtransmission_corridors.csv`: **7** directed 60 kV corridors.
- `mv_feeder_outage_reclose_2022_2026.csv`: 18,285 raw -> drop 176 exact dup, 109 TEST/CANCELLED -> **18,000** active (**6,832** `ghi_kwm2 == 0` night, **11,168** `ghi_kwm2 > 0` day); `grid_export_dg_registry_2022_2026.csv`: **30** rows.
- `segment_outage_panel_2022_2026.csv`: 48,683 raw -> drop 466 exact dup, 217 TEST/CANCELLED -> **48,000** active (1,920 `PILOT_2024` segments + 7,680 `ROLLOUT_2028` segments); `circuit_automation_panel_2022_2026.csv`: 6,099 raw -> **6,000** active (reconciles to `segment_outage_panel` to `1e-15`).
- Distractors (`regional_fleet_fuel_log_2026.csv`, 380 rows; `substation_vegetation_contracts_2026.csv`, 428 rows): non-outage EUR/liter/hectare records excluded per Directive Section 1.

### 2. Headline Figures: Independent Derivation vs Author

| District | E1 Derived (Author) | E2 Derived (Author) | E3 Derived (Author) | E4 Derived (Author) | E_tot Derived (Author) | Match |
|---|---:|---:|---:|---:|---:|:---:|
| **Coimbra (#1)** | 285.63 (285.63) | 255.70 (255.70) | 296.17 (296.17) | 287.11 (287.11) | **1,124.60 (1,124.60)** | Exact |
| **Evora (#2)** | 262.89 (262.89) | 232.30 (232.30) | 294.88 (294.88) | 241.77 (241.77) | **1,031.84 (1,031.84)** | Exact |
| **Setubal (#3)** | 208.17 (208.17) | 199.27 (199.27) | 238.24 (238.24) | 384.28 (384.28) | **1,029.96 (1,029.96)** | Exact |
| **Braga (#4)** | 322.00 (322.00) | 92.32 (92.32) | 328.68 (328.68) | 265.42 (265.42) | **1,008.43 (1,008.43)** | Exact |
| **Aveiro (#5)** | 53.31 (53.31) | 304.80 (304.80) | 345.31 (345.31) | 258.79 (258.79) | **962.22 (962.22)** | Exact |
| **Leiria (#6)** | 103.15 (103.15) | 222.44 (222.44) | 211.24 (211.24) | 163.86 (163.86) | **700.69 (700.69)** | Exact |

- **Grant margin:** `1,124.5982 - 1,031.8433 = +92.7549 -> +92.76 MWh/yr` (exact; exact unrounded sum matches Directive Section 1).

### 3. Sub-Step Parameters, Diagnostics, Valid Routes & Wrong Approaches Check

- **Step 1:**
  - Aveiro 2028 booked util `92.8%` (`92.77%`), effective live share `30.9%` (`30.91%`), live util `28.7%` (`28.67%`); Coimbra `79.0%` (`79.03%`), `82.0%` (`81.99%`), `64.8%` (`64.81%`) -- **exact**.
  - 2026 contingency `72%–95%` booked-util band (`n = 154`): observed quartile gap `11.4989` (`11.499`), FE model gap `11.9249` (`11.925`), cross-archive 2026 RMSE `0.5804` (`0.580`), raw booked RMSE `26.0084` (`26.008`), raw gap `-4.8832` (`-4.883`) -- **exact**.
  - **MISMATCH 1 (Step 1.3):** Claimed strict 2022–2025 OOT busbar training `4.921 MWh/event` RMSE and `10.638 MWh/event` gap **does NOT reproduce** under substation-FE OLS. True substation-FE 2022–2025 OOT gives **`0.6712 MWh/event`** (`0.671`) RMSE and **`12.0285 MWh/event`** (`12.029`) gap. Passing `period_date` dummies instead of `substation_id` dummies reproduces `4.9212` and `10.6382` identically.
  - **MISMATCH 2 (Alternatives Box item 1):** District vs network surge pooling homogeneity tests reproduce exact (ANOVA `p = 0.552 / 0.491`, KW `p = 0.687 / 0.559`, min dist-vs-rest KS `p = 0.235`, Coimbra SE `22.28 vs 8.15 MWh/yr`, district-pool totals Coimbra `1,091.32` vs Evora `1,069.24`, `+22.08 MWh/yr`). However, claimed `2026 OOT district-total RMSE (96.86 vs 85.22 MWh)` **does NOT reproduce** under substation-FE `phi_2225` (true value: **`29.55 vs 25.15 MWh`** on 2026 realized events; `96.86 vs 85.22 MWh` comes from the same accidental `period_date` time-FE `phi`).
  - Booked-utilization OLS (`unserved_mwh ~ 1 + booked_excess_mwh + booked_excess_mwh * booked_util + booked_mw * duration_hr`, clipped at 0): fit **by district** on 2022–2025 OOT reproduces `7.3836` (`7.384`) RMSE and `-0.7843` (`-0.784`) gap exact (pooled-network OLS gives `7.7338` and `-0.8869`).
  - Step 1 valid routes: `FE-Ridge(15)` (Coi `284.47`, Ave `52.96`), `FE-Huber` (`283.31`, `54.02`), `2023–2026` (`286.48`, `56.44`), `quad_temp` (`285.60`, `53.24`), `Joint WLS MSE+25` (`275.36`, `52.08`), `exact moments Gamma` (`287.97`, `55.13`) -- all 6 inside bands (`[272.79, 298.46]` and `[49.40, 57.22]`), exact match to stated endpoints `275.36–286.48` and `52.08–56.44`!
- **Step 2:**
  - Common-mode median SD `2.7749%` (`2.77%`); full-series MAD sigmas Coimbra `0.2989%`, Leiria `0.3036%`, Aveiro `0.3827%`, Evora `0.6164%`, Setubal `0.7416%`, Braga `0.9888%` -- **exact**.
  - Explicitly masking `+/-6h` around outage events (all 4 variants: customer-only or all log rows x all-district or per-district masking) gives Coimbra `255.70–257.40`, Braga `90.61–92.32`, Aveiro `303.80–304.80`, Evora `232.30`, Leiria `222.44–223.42`, Setubal `199.27` -- **all 6 strictly inside E2 bands**.
  - Re-attributions: **92** Braga and **20** Evora outages to Coimbra -- **exact**.
  - Braga lag-3 pre-minus-post asymmetry: observed `3.6069` (`3.607`), precursor model `(92/158) * 6.238 = 3.632` (direct `mean((z_post3 - z_pre3)*I_coi) = 3.617`), backup relay 6h `(6/158) * 6.238 = 0.237` -- **reproduces**.
  - Step 2 valid routes: `mean + quiet-SD` (Coi `255.70`, Bra `93.90`), `trimmed mean + IQR + lag 2–5h` (`255.70`, `93.90`), `LOO mean + MAD` (`249.76`, `97.93`), `PCA-1 + MAD` (`252.61`, `95.05`), `z < -3.8` (`255.70`, `93.90`), `soft Gaussian Bayes (mu=-8, sd=2, pi=0.2)` (`260.25`, `87.06`) -- all 6 inside bands (`[248.02, 263.37]` and `[85.32, 99.33]`), exact match to `LOO` boundary `249.76` and `97.93`.
- **Step 3:**
  - CLPU log-NLS: `c0 = 0.480003`, `tau = 1.356189 hr`, `ct = 0.065202 /deg C`; 2022–2025 -> 2026 OOT nighttime ratio RMSE `0.052335` (`0.0523`); mean CLPU multiplier Evora `1.6924x` (`1.692x`) vs Coimbra `1.3360x` (`1.336x`) -- **exact**.
  - 2026 BTM slopes: Coimbra `0.7558` vs Evora `0.0859 MW/(kW/m^2)`; 2026 `ghi > 0.4` Coimbra-minus-Evora contrast observed `669.61` (`669.6`) vs fitted `669.91` (`669.9`) vs export DG registry `11.00` (`11.0`) `kW/(kW/m^2)` -- **exact**.
  - Step 3 valid routes: `log-poly` (Coi `296.32`, Evo `294.98`), `Huber NLS` (`296.17`, `294.88`), `raw NLS` (`296.00`, `294.82`), `ratio-of-means` (`296.17`, `294.95`), `linear-trend` (`296.13`, `294.90`), `direct row inversion` (`296.14`, `295.05`) -- all 6 inside tight E3 bands (`[287.28, 305.06]` and `[286.03, 303.73]`).
- **Step 4:**
  - Global optimum verified by dense 2,601-point profile grid + Nelder-Mead (`tol=1e-12`): `h_floor = 4.162348` (`4.162 hr/yr`), `alpha = 0.872420` (`0.872` / `87.2%`), `R^2 = 0.978614` (`0.9786`), `RMSE = 0.201551` (`0.2016 hr/yr`) vs flat pilot MWh-ratio cut `1.328042` (`1.3280 hr/yr`) -- **exact**. (Note: single-start finite-difference `least_squares` can stall by `0.07 MWh` at the kink; global optimization reproduces `287.11` to `0.00`.)
  - Pilot `>8 hr` vs `2–4 hr` reduction gap: observed `52.50 pp`, hinge `52.82–52.83 pp`, circuit-hinge `43.41 pp`; ROLLOUT_2028 circuit-level outage hours Coimbra `4.425` (`4.4251`) vs Setubal `4.458` (`4.4582 hr/yr`) -- **exact**.
  - Step 4 valid routes: `load-weighted` (Coi `286.91`, Set `384.22`), `Huber` (`287.04`, `384.29`), `softplus 3.0` (`281.75`, `383.89`), `softplus 2.5` (`280.38`, `383.68`), `spline` (`281.62`, `385.72`), `dist-alpha` (`286.82`, `386.08`) -- all 6 inside bands (`[278.49, 295.72]` and `[372.75, 395.81]`).
- **Combine & Wrong Approaches:**
  - `7^4 = 2,401` Cartesian combinations: **0 flips**, worst corner (`Joint WLS MSE+25 + LOO MAD + raw NLS + spline`) gives Coimbra lead **`+72.16 MWh/yr`** -- **exact**.
  - 8 `+/-20%` adjustment perturbations: **0 flips**, min lead **`+40.42–40.43 MWh/yr`** (Stream E2 `x 0.8`) -- **exact**.
  - Wrong Approach 1 (Careful standard operational pipeline: by-district booked-util OLS + 6h pre-outage backup relay clustering + export DG registry + circuit-grain hinge): Aveiro **`1,280.19`** (#1), Setubal **`1,118.63`**, Coimbra **`560.61`** (#6); composite normalized validation error **`3.1592/3.1593` vs `0.0506/0.0507`** -- **exact**.
  - Wrong Approach 2 (Raw face-value archive pipeline: hist E1 scaled by booked-excess ratio + recorded victim E2 + SCADA net E3 + circuit pilot post/pre ratio E4): Aveiro **`1,252.84`** (#1), Setubal **`1,097.57`**, Coimbra **`506.31`** (#6); composite validation error **`4.4247`** -- **exact** (DiD factor `0.68572` vs post/pre `0.68661` shifts totals by `0.39 MWh`).

---

## Part B: Determinism & 29-Row Fork Battery

### 1. Prompt-Instruction Replay & Population as Named
Every literal instruction in `prompt.txt` ("single 2028 Priority Grid Hardening Grant to address the highest expected annual forced outage energy", "each mainland district's projected 2028 total outage energy and reliability-stream breakdown estimated from the closed records through December 2026", regional ranking CSV + workbook opening on grant recommendation) is followed literally. All 6 mainland districts named in Directive Section 1 are priced on closed 2022–2026 / 2024–2026 archives.

### 2. Strongest Combined Rival (All 4 Streams Non-Baseline Simultaneously)
Combining the strongest non-baseline standard design across all four streams simultaneously -- **E1** Joint busbar + contingency WLS/MLE (`Coimbra 275.36`), **E2** `+/-6h` masked-MAD voltage attribution (`Coimbra 257.40`), **E3** direct row-level `reclose / CLPU_hat` inversion (`Coimbra 296.14`), and **E4** load-weighted hinge (`Coimbra 286.91`) -- produces:
- **Coimbra `1,115.81`** (#1) vs Setubal `1,026.98` (#2) and Evora `1,015.40` (#3): **Coimbra wins by `+88.83 MWh/yr`**, with all 24 stream-district values inside their stated bands.
- Even replacing E1 with dominated district-specific surge pooling alongside those three non-baseline steps gives **Coimbra `1,092.80`** vs Evora `1,069.29`: **Coimbra still wins by `+23.51 MWh/yr`**.

### 3. Reproducibility / Seed Check
The baseline pipeline is **100% deterministic** (no bootstrap, Monte Carlo, or random split). Testing stochastic Monte Carlo (`n = 10,000`) on the optional Gamma surge-duration alternative across three seeds (`42, 101, 2026`) keeps **Coimbra #1** 3/3 times (leads `+86` to `+90 MWh/yr`), while exact analytical Gamma expectation (`E[max(0, L+S-R)] * E[D]`) is completely deterministic and lands 6/6 districts inside the E1 bands.

### 4. Fork Battery (29 Rows Run in Code)

| # | Stream | Fork / Alternative Tested | Winner (Lead MWh/yr) | Coimbra Stream Val | Band Status (6 Dists) | Pin / Ruling |
|---:|:---:|---|---:|---:|---|---|
| F01 | E1 | Two-way FE (substation + period FE) | Coimbra (+94.46 vs Evora) | 290.33 | All 6 in band | Valid alternative |
| F02 | E1 | Network-pooled 60-occ substation FE | Coimbra (+92.91 vs Evora) | 285.86 | All 6 in band | Valid alternative |
| F03 | E1 | Free temperature knot `T0` fitted on busbar | Coimbra (+92.76 vs Evora) | 285.63 | All 6 in band | Data pin `T0 = 18.0 C` |
| F04 | E1 | Hardcoded temp base `T0 = 20.0 C` | Coimbra (+94.59 vs Evora) | 281.13 | 1 OOB (Set 194.86) | Pinned by Dir. Sec. 5 OOT RMSE: `T0=18C` busbar `2.22 MW` & contingency `0.731 MWh` vs `T0=20C` `4.21 MW` & `0.774 MWh` |
| F05 | E1 | Shorter busbar window `2024–2026` | Coimbra (+111.55 vs Evora) | 300.69 | 2 OOB (Coi 300.69, Lei 111.51) | Pinned by Dir. Sec. 1 (full closed archive) & Sec. 5 OOT RMSE (`0.731` for 22–25 vs `1.055` for 24–25) |
| F06 | E1 | Factored indep `E[max(0,L+S-R)]*E[D]` | Coimbra (+89.50 vs Evora) | 287.26 | All 6 in band | Valid alternative (`Corr(S,D) = -0.0029`) |
| F07 | E1 | District-specific surge-duration pool | Coimbra (+22.07 vs Evora) | 252.35 | 5 OOB (Bra 311.29, Coi 252.35, Evo 300.29, Lei 114.25, Set 180.47) | Call unchanged; pinned by Dir. Sec. 5 (ANOVA `p=0.552/0.491`, KW `p=0.687/0.559`, KS `p>=0.235`, Coimbra SE `22.28 vs 8.15`, 2026 OOT RMSE `29.55 vs 25.15 MWh`) -- **fix OOT RMSE quote in box** |
| F08 | E1 | Strongest E1 rival: Joint busbar+contingency inv-var MLE | Coimbra (+86.90 vs Setubal) | 274.69 | All 6 in band | Valid alternative |
| F09 | E1 | Contingency-only censored NLS (no busbar) | Coimbra (+97.09 vs Setubal) | 284.58 | All 6 in band | Valid alternative |
| F10 | E2 | Precursor threshold `Z < -3.0` | Coimbra (+93.81 vs Evora) | 256.39 | All 6 in band | Valid alternative |
| F11 | E2 | Precursor threshold `Z < -3.5` | Coimbra (+94.46 vs Evora) | 257.40 | All 6 in band | Valid alternative |
| F12 | E2 | Precursor threshold `Z < -4.0` | Coimbra (+92.58 vs Setubal) | 255.70 | All 6 in band | Valid alternative |
| F13 | E2 | Precursor threshold `Z < -4.5` | Coimbra (+92.58 vs Setubal) | 255.70 | All 6 in band | Valid alternative |
| F14 | E2 | Lag window `[-4h, -1h]` (incl. `-1h`) | Coimbra (+92.76 vs Evora) | 255.70 | All 6 in band | Valid alternative |
| F15 | E2 | Wide lag window `[-6h, -1h]` | Coimbra (+97.10 vs Evora) | 258.94 | All 6 in band | Valid alternative |
| F16 | E2 | 2-hop transitive cascade tracing | Coimbra (+92.76 vs Evora) | 255.70 | All 6 in band | Zero `>=2`-hop cascades exist in data |
| F17 | E2 | Non-robust full-series SD (median-stripped) | Coimbra (+77.77 vs Setubal) | 245.92 | 3 OOB (Bra 103.07, Coi 245.92, Set 206.36) | Standard robust-scale practice + data check: Coimbra excess kurtosis `98.0` inflates full SD 84% (`0.551% vs 0.299%` MAD), masking 6 cascades (asym `3.395 vs 3.607`) |
| F18 | E3 | CLPU free temperature knot `T0` | Coimbra (+92.76 vs Evora) | 296.17 | All 6 in band | Data pin `T0 = 17.994 C` (`18.0 C`) |
| F19 | E3 | District-specific CLPU parameters | Coimbra (+92.68 vs Evora) | 296.12 | All 6 in band | Valid alternative |
| F20 | E3 | BTM OLS with free intercept | Coimbra (+92.70 vs Evora) | 296.17 | All 6 in band | Valid alternative |
| F21 | E3 | Pooled 5-year single BTM slope per district | Coimbra (+92.35 vs Evora) | 295.91 | All 6 in band | Valid alternative |
| F22 | E3 | Apply 2026 BTM slope retroactively to 2022–2026 | Coimbra (+121.50 vs Evora) | 338.94 | All 6 OOB (Coi 338.94) | Explicitly ruled out by Dir. Sec. 4 ("five-year closed 2022 to 2026 annual average gross interrupted demand"); Coimbra BTM grew from `0.461` (2022) to `0.756` (2026) |
| F23 | E4 | Hinge lower cap `0.0` (remove `0.2` cap) | Coimbra (+92.76 vs Evora) | 287.11 | All 6 in band | `0.2` cap never binds (`min_pred = 0.736 hr/yr`) |
| F24 | E4 | Jensen fork: score segment-years then avg | Coimbra (+92.43 vs Setubal) | 284.90 | All 6 in band | Valid alternative |
| F25 | E4 | Rollout baseline `2024–2026` (3yr) | Coimbra (+93.14 vs Evora) | 286.80 | All 6 in band | Valid alternative |
| F26 | E4 | Rollout baseline `2022–2023` (2yr) | Coimbra (+92.53 vs Evora) | 286.22 | All 6 in band | Valid alternative |
| F27 | E4 | District-specific `(alpha_d, h_floor_d)` | Coimbra (+93.16 vs Setubal) | 287.59 | All 6 in band | Valid alternative |
| F28 | E4 | Nonparametric: 60-bin / free softplus / free broken-stick vs coarse 24-bin | Coimbra (+83.52 to +92.76) | 279.69–287.46 (24-bin: 277.11) | 60-bin, free softplus (`280.97`), free broken-stick (`287.46`) all 6 in band; coarse 24-bin 3 OOB by ~1.3 MWh | Smooth/fine nonparametric rivals all land inside bands; coarse 24-bin oversmooths the `[3.5, 4.5]` elbow |
| F29 | All | Rounding order (sum 2dp vs unrounded) | Coimbra (+92.77 vs Evora) | 1,124.61 vs 1,124.60 | Max diff `0.01 MWh` | Explicitly pinned by Dir. Sec. 1 ("exact unrounded additive sum") |

*(Additional E2 masked-MAD check: all 4 `+/-6h` masking variants give Coimbra `255.70–257.40`, all 6 districts strictly inside E2 bands. Additional E2 `mean + full-series SD`: Coimbra still wins `+46.75 MWh/yr`, non-robust SD ruled out by kurtosis `98.0` masking effect.)*

---

## Fix

- **Where:** `solution` (`submission.md` answer blocks only). **Prompt:** `none`. **Input files:** `none`.
- **Required `FIX_NOW` edits (non-reproducing Step 1 OOT diagnostic figures):**
  1. **Step-by-Step, Independent step 1, item 3:** Replace
     > `while strict 2022 to 2025 OOT busbar training gives 4.921 MWh/event and 10.638 MWh/event gap`
     with
     > `while strict 2022 to 2025 OOT busbar training (same substation-FE specification) gives 0.671 MWh/event RMSE and 12.029 MWh/event gap`
  2. **Alternatives Box, Valid routes item 1:** Replace
     > `and worse 2026 OOT district-total RMSE (96.86 vs 85.22 MWh)`
     with
     > `and worse 2026 OOT district-total RMSE (29.55 vs 25.15 MWh across realized 2026 contingency events under strict 2022 to 2025 substation-FE training)`
- **Recommended Rule 6 self-rebuilding polish edits in the same pass:**
  3. **Step 1.3 & Alternatives Box Wrong Approach 1:** Insert `district-level` before `booked-utilization OLS regression` so `7.384 MWh/event`, `-0.784` gap, and `1,280.19 / 1,118.63 / 560.61` reproduce uniquely.
  4. **Alternatives Box Wrong Approach 2:** Clarify `circuit-level pilot post/pre MWh ratio` for E4 (matching `1,252.84 / 1,097.57 / 506.31`; circuit-level DiD yields `1,252.45 / 1,096.95 / 506.07`).
  5. **Alternatives Box Valid routes items 1 & 3:** In item 1, specify `exact moment-matched Gamma surge-duration expectation` (deterministic, no MC seed); in item 3, include `raw-space nonlinear least squares CLPU` (Coimbra `296.00`, Evora `294.82`) so all four steps list 7 estimators (`7^4 = 2,401`).
