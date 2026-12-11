# Determinism Judge Report — `task22` (Pass 2, Pre-Platform Holistic Audit v6)

## Verdict & Audit Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `25` primary graded figures (18 zonal stream MWh figures, 6 zonal Net EUE totals, 1 mandatory 2027 standby reserve call across 6 transmission zones totaling 1,390 MWh), plus 47+ supporting record counts, partition additivity checks, fitted coefficients, historical validation statistics, hurried/wrong route schedules, valid-route envelopes, and 3,375 Cartesian combinations
- **mismatches:** `0`
- **decision_reproduces:** `yes`
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none`
- **Fix:** `none` (prompt: none; input_files: none; solution: none)

### Non-blocking `improve` notes (Holistic Audit v6 Part B.7 / Rule 6 polish)
1. **Unconstrained Cartesian spread note (Part B.7):** Every single one of the 3,375 Cartesian combinations (15 x 15 x 15) across valid routes and strongest defensible rivals stays strictly on the author's side of every zone's statutory ceiling (0 flips; worst valid-route corner margin `+79.2 MWh` on Biobio; worst rival+valid corner margin `+87.5 MWh` on Biobio; worst rubric-band corner margin `+48.3 MWh` on Biobio). Under aligned/single-stream family spread, Biobio's golden margin (`146.0 MWh`) is `2.19x` spread; under unconstrained worst-case Cartesian spread (`100.74 MWh` on Biobio, `163.79 MWh` on Los Lagos), the golden margin is `1.45x` spread on Biobio and `1.80x` on Los Lagos (`< 2.0x`, noted under `improve` only per Part B.7; not a determinism defect).
2. **Minor numerical precision notes (non-blocking):**
   - Stream 1 unpenalized logistic MLE (`l2 = 0.0`) reproduces all six zones within `0.02–0.04 MWh` (`<= 0.004%` relative), while a tiny `l2 = 0.0015` numerical ridge stabilizer matches within `0.015 MWh`.
   - Step 1's hurried baselines (raw ever-commissioned mean, 5-covariate static T-learner, post-commissioning flat 12-month scaling) are evaluated on complete 2021–2025 cohorts (as confirmed by exact reproduction to `0.01 MWh`), and Step 2's pooled no-flow shift slope `t = -1.11` matches the no-year-FE specification (`t = -1.07` with year FE; predictions match year-FE=2026 to `0.00 MWh`). None of these affects any graded figure, band, or decision.

---

## Manifest & Isolation Record

- **Audit workspace:** `/tmp/holistic-task22-determinism-qur0wl5e` (built via `python3 .claude/skills/determinism-check/holistic.py task22 --mode determinism`)
- **Audit mode:** `determinism` (Pre-Platform Holistic Audit v6 Step 0, Part A, Part B + Gates A–E; no model runs present yet)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `7b5cfd59aca365f399028a633d34fee3`
  - `target.zip`: `8f6a088f5c813d56754bdabc40441395`
  - `submission.md`: `ab682213376b20d88026af71aa8d37a4`
- **Input bundle:** 16 files under `inputs/` (13 operational/governing files + 3 unlabelled distractors: `crew_overtime_expenses_2026.xlsx`, `scada_comms_uptime_2026.csv`, `transformer_oil_vendor_invoices_2026.csv`)
- **Isolation:** Read ONLY the isolated workspace (`audit_prompt.md`, `manifest.json`, `inputs/*`) and the judge/audit guidelines. Never opened `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, or any prior report. All verification scripts were run inside `work/` with `python3 -I`.

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** `Final Recommendation`, `Supplementary Questions`, `Step-by-Step Solution`, and `Alternative Answers / Paths` are all present with concrete computed values.
2. **Inputs belong to this task:** **PASS.** All entities (`Red Austral de Transmision S.A.`, six zones `Atacama`, `Biobio`, `Coquimbo`, `Los Lagos`, `Maule`, `Valparaiso`), standard (`RS-2027`), archive window (`2021–2026`, closed 31 December 2026), target year (`2027`), and filenames match across `prompt.txt`, `submission.md`, and `inputs/`.

---

## Part A: Solution Correctness & Gate A (Derive, Then Compare)

### A.1 Independent First-Principles Derivation (Derived Before Matching Author Specification)

Working solely from `prompt.txt` and `inputs/` before reproducing the Step-by-Step specification, we built an independent first-principles pipeline using distinct field-standard estimators:
- **Stream 1 (Independent):** Per-zone **Multinomial Logit** competing-risks hazard (`trip` vs `clear` vs `continue`, which enforces $h_{\text{trip}} + h_{\text{clear}} < 1$ without capping) including `bay_class`, paired with a **Gamma log-link GLM** severity model including `bay_class`.
- **Stream 2 (Independent):** **Gamma log-link GLM** on `forced_outage_mwh` using year-specific sending-bus utilization `r_yr` in historical estimation and 2026 sending-bus utilization `r_2026` for 2027 scoring (no Duan smearing needed).
- **Stream 3 (Independent):** Discrete **Logit** monthly exit hazard on `zone + sector + log(tenure/12)` paired with MW-weighted WLS availability adding **zone fixed effects**.

| Zone | Stream 1 Indep (MWh) | Author E1 (Band) | Stream 2 Indep (MWh) | Author E2 (Band) | Stream 3 Indep (MWh) | Author E3 (Band) | Indep Net EUE | Ceiling $L_z$ | Indep Call | Author Call |
|---|---:|---|---:|---|---:|---|---:|---:|---|---|
| Atacama | 247.86 | 244.83 [212.24, 300.63] | 620.62 | 621.05 [601.80, 640.30] | 542.09 | 540.77 [524.00, 557.53] | 326.39 | 500 | Pass (0) | Pass (0) |
| Biobio | 1,107.57 | 1,107.54 [1,068.82, 1,141.88] | 1,099.88 | 1,100.38 [1,060.04, 1,134.49] | 599.52 | 601.95 [583.29, 620.61] | 1,607.94 | 1,460 | Breach (480) | Breach (480) |
| Coquimbo | 229.10 | 227.99 [204.68, 270.00] | 553.85 | 551.60 [532.10, 568.96] | 567.30 | 566.34 [548.78, 583.90] | 215.65 | 460 | Pass (0) | Pass (0) |
| Los Lagos | 854.29 | 856.42 [812.66, 882.97] | 1,357.06 | 1,347.26 [1,232.96, 1,398.43] | 526.82 | 528.79 [512.40, 545.18] | 1,684.52 | 1,380 | Breach (370) | Breach (370) |
| Maule | 280.26 | 279.61 [238.76, 332.86] | 581.42 | 579.91 [560.96, 599.04] | 500.94 | 499.99 [484.49, 515.49] | 360.75 | 580 | Pass (0) | Pass (0) |
| Valparaiso | 1,203.12 | 1,205.33 [1,163.53, 1,242.70] | 1,264.99 | 1,254.71 [1,154.36, 1,293.61] | 542.26 | 544.99 [528.10, 561.89] | 1,925.85 | 1,580 | Breach (540) | Breach (540) |

**Result:** All 18 independently derived stream figures fall deep inside every rubric band and reproduce the exact 1,390 MWh mandatory standby reserve schedule (`Biobio 480, Los Lagos 370, Valparaiso 540; Atacama, Coquimbo, Maule 0`).

### A.2 Exact Step-by-Step Reproduction & Internal Consistency

Rebuilding the author's exact Step-by-Step estimators directly from `inputs/`:

| Zone | Repro E1 (`l2=0` / `l2=1.5e-3`) | Author E1 | Repro E2 | Author E2 | Repro E3 | Author E3 | Repro Net EUE | Author Net EUE | Margin vs $L_z$ | Reserve (MWh) | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Atacama | 244.81 / 244.84 | 244.83 | 621.05 | 621.05 | 540.77 | 540.77 | 325.11 | 325.1 | -174.9 | 0 | Match |
| Biobio | 1,107.58 / 1,107.56 | 1,107.54 | 1,100.38 | 1,100.38 | 601.95 | 601.95 | 1,605.97 | 1,606.0 | +146.0 | 480 | Match |
| Coquimbo | 227.97 / 228.00 | 227.99 | 551.60 | 551.60 | 566.34 | 566.34 | 213.25 | 213.3 | -246.7 | 0 | Match |
| Los Lagos | 856.45 / 856.43 | 856.42 | 1,347.26 | 1,347.26 | 528.79 | 528.79 | 1,674.89 | 1,674.9 | +294.9 | 370 | Match |
| Maule | 279.58 / 279.61 | 279.61 | 579.91 | 579.91 | 499.99 | 499.99 | 359.53 | 359.5 | -220.5 | 0 | Match |
| Valparaiso | 1,205.37 / 1,205.34 | 1,205.33 | 1,254.71 | 1,254.71 | 544.99 | 544.99 | 1,915.05 | 1,915.1 | +335.1 | 540 | Match |
| **Total** | | | | | | | | | | **1,390** | **Exact** |

*(Coquimbo `213.25` and Valparaiso `1,915.05` round half-up to `213.3` and `1,915.1` to 1 decimal place, matching the Combine summary.)*

### A.3 Partition Additivity, Fitted Parameters, Validation Checks & Hurried/Wrong Routes

Every supporting count, partition identity, fitted coefficient, validation metric, and wrong-route figure in `Step-by-Step` and `Alternatives` was recomputed from the fresh unzip:
- **Step 1.1 Partition Additivity:** `38,400` raw spell rows − `780` `TEST_CANCELLED` − `1,620` superseded `2026-12-30` duplicates = `36,000` clean watch spells = `14,187` `FORCED_TRIP` + `15,449` `CLEARED_NO_TRIP` + `6,364` (`4,816` `CYCLE_END_ACTIVE` + `1,548` `OPEN_ACTIVE`). Crosswalk bridges exactly `18,453` legacy IDs (`18,453`-row 1-to-1 map). `acpu_commissioning_log`: `9,563` raw − `140` cancelled − `340` superseded = `9,083` records linked 1-to-1 to clean spells. Dec 2026 watch fleet: `390 + 450 + 390 + 440 + 400 + 460 = 2,530` bays (0 overlap with historical archive). **Exact.**
- **Step 1 Coefficients, Validation & Hurried Routes:**
  - ACPU trip log-odds: Ata `-1.165`, Bio `-0.440`, Coq `-1.053`, Lag `-0.603`/`-0.604`, Mau `-1.098`, Val `-0.457` (exact).
  - Raw ever-commissioned mean MWh × 2027 fleet (2021–2025 complete cohorts): `662.62, 466.84, 652.94, 312.32, 771.54, 479.59` (exact).
  - 5-covariate static T-learner (2021–2025, 2-part logit × sev): `523.03, 584.10, 493.10, 404.53, 572.64, 606.23` (within `0.01 MWh`).
  - Post-commissioning flat 12-month scaling (2021–2025): `489.85` (Los Lagos) to `1,019.56` (Maule) (exact).
  - Months 1–4 2021–2025 forced-trip rate gap: `0.1986` observed vs `0.1986` time-varying (`MAE 0.0000`) vs `0.1192` static `1 - (1 - p_12m)^(1/12)` (`MAE 0.0437`) (exact).
- **Step 2.1 Partition Additivity:** `6,272` raw rows − `90` `TEST_CANCELLED` − `290` superseded duplicates = `5,892` clean corridor-years = `982 × 6` across `150 + 170 + 160 + 170 + 166 + 166 = 982` corridors. `23,568` quarterly bus flow rows = `982 × 6 × 4`. Exact 50/50 split (`75/75, 85/85, 80/80, 85/85, 83/83, 83/83 = 491/491`). **Exact.**
- **Step 2 Coefficients, Validation & Hurried Routes:**
  - Directional `r * shift` slope: `4.418`; Duan smearing: `1.0362` (exact).
  - 2026-only bus flows: `621.10, 1,098.71, 551.41, 1,346.32, 579.32, 1,254.13` (exact).
  - 2021–2026 zone annual averages: `753.77, 844.11, 783.51, 825.37, 806.31, 787.48`; per-corridor averages: `4.744` (Valparaiso) to `5.025` (Atacama) (exact).
  - No-flow covariate + zone-FE + year-FE + quadratic shift panel: `776.41, 878.14, 836.08, 886.59, 853.53, 836.68` (exact; shift `t = -1.11` without year FE, `-1.07` with year FE); per-zone no-flow panels: `787.19` to `876.57` (exact).
  - 2025–2026 high-shift (`|shift| >= 10 pp`) out-of-time validation gap (`r*shift > +0.06` vs `< -0.06`): `+0.7898` observed vs `+0.7683` signed-flow vs `-0.0097` no-flow (exact).
- **Step 3.1 Partition Additivity:** `121,330` raw telemetry rows − `2,400` `TEST_CANCELLED` − `3,600` superseded duplicates = `115,330` clean active facility-month rows across `10,800` enrolled facilities (`1,800 × 6`, zero telemetry gaps, every facility starts at `enrollment_month`). Reconciliation partition: `8,534` unscheduled early exits + `324` contractual maturities (`314` prior to Dec 2026 + `10` maturing in Dec 2026) + `1,942` active Dec 2026 facilities with 2027 coverage (`482 + 184 + 494 + 173 + 445 + 164 = 1,942`, matching `active_ffr_roster_2026_12.csv` 1-to-1) = **`10,800`** exact! `peak_contingency_hours_2027.csv` sums to `4.00 h/yr`. **Exact.**
- **Step 3 Coefficients, Validation & Hurried Routes:**
  - Cloglog log-tenure slope `-0.338`; 12-month `MINING_SMELTER` baseline monthly exit rates: Ata `0.0355`, Bio `0.0862`, Coq `0.0323`, Lag `0.0818`, Mau `0.0353`, Val `0.0922` (exact).
  - Raw Dec 2026 MW × zone historical availability × 4.00 h/yr: `704.66, 1,084.82, 715.81, 926.04, 665.49, 1,015.78` (exact).
  - Zero ongoing 2027 exits (maturities + WLS avail): `676.99, 1,083.78, 691.48, 919.87, 628.24, 1,019.17` (exact); flat 10% haircut: `565.42` to `975.40` (exact); pooled national constant exit rate (`p = 0.07548`): `398.52` to `680.89` (exact).
  - Dec 2025 active roster 2026 realized contractual MW-month retention (Biobio/Los Lagos/Valparaiso): `0.5250` observed vs `0.5199` survival (`all-zone MAE 0.0157`) vs `1.0000` zero-exit (`MAE 0.3464`) vs `0.9000` flat 10% vs `0.6170` pooled national (`MAE 0.1264`) (exact).
- **Combine Drop-Step & Wrong-Pipeline Schedules:**
  - Drop Step 1 alone: `860 MWh` (`Atacama 260, Coquimbo 310, Maule 290`; all 6 zones flip) — exact.
  - Drop Step 2 alone: `600 MWh` (`Coquimbo 310, Maule 290`; 5 zones flip) — exact.
  - Drop Step 3 alone: `0 MWh` (all 3 breaching zones flip) — exact.
  - Drop pairs / all 3: `860, 0, 0, 860 MWh` — exact.
  - Strongest unadjusted pipeline Net EUE: `622.4, 378.5, 637.7, 371.2, 797.9, 423.7 MWh` (`860 MWh`) — exact to `0.1 MWh`.
  - Direct raw carries Net EUE: `711.7, 226.1, 720.6, 211.7, 912.4, 251.3 MWh` (`860 MWh`) — exact to `0.1 MWh`.
- **Internal Consistency across blocks:** All 18 stream figures, 6 Net EUE totals, bands, and reserve blocks match identically across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Alternatives`. **Gate A: PASS.**

---

## Part B: Determinism & Gates B–E

### B.1 Gate B — Grounded Facts, File Grain & Vocabulary Check

Every decisive rule, threshold, population, clock, unit, and action vocabulary term is explicitly grounded verbatim in the shipped input bundle:
- **Statutory ceiling rate (40 ppm), 2027 zone demand, ceiling table, N-1 standby blocks, `>=` breach rule, expected-value basis, Net EUE identity (`E1 + E2 - E3`):** `rs_2027_reliability_standard.pdf` Sections 2.1–2.3 and tables on Page 1.
- **Record conformation (2024 bay crosswalk, latest SCADA export date, exclude cancelled tests):** `rs_2027_reliability_standard.pdf` Section 1.3.
- **Stream 1 population (`watch_fleet_2026_12.csv`, distinct from `OPEN_ACTIVE`), fresh 12-month cycle starting month 1 on 1 Jan 2027 with no carried-forward watch time, Day-1 ACPU active on every roster bay:** `rs_2027_reliability_standard.pdf` Section 3.1.
- **Stream 1 historical 12-month calendar-month monitoring cycle, legacy protection through calendar month preceding commissioning date and ACPU from commissioning calendar month onward, right-censored `OPEN_ACTIVE`:** `rs_2027_reliability_standard.pdf` Section 3.2.
- **Stream 2 population (all 982 registered HV corridors), 2027 age (`conductor_age_yr + 1`), shift units in percentage points of corridor thermal rating (`+10.0 = +10%`):** `rs_2027_reliability_standard.pdf` Section 4.1 + `grid_transfer_plan_2027.xlsx`.
- **Stream 3 population (exclusively active Dec 2026 FFR roster with 2027 coverage, `1,942` sites), contract expiration with no automatic renewal (0 MWh after `contract_end_month`), immutable enrollment register vs binary monthly settlement telemetry grain, 2027 monthly N-1 contingency hours (`4.00 h/yr`):** `rs_2027_reliability_standard.pdf` Sections 5.1–5.3 + `peak_contingency_hours_2027.csv`.
- **Deliverables & 6-row compliance portal CSV (no portfolio total row):** `prompt.txt` + `rs_2027_reliability_standard.pdf` Section 6.1.
- **Distinctive vocabulary check:** All 25 key terms in `Final Recommendation` (`standby reserve`, `RS-2027`, all 6 zone names, `condition-watch`, `Day-1`, `automated`, `ACPU`, `corridor`, `transfer plan`, `FFR`, `firming relief`, `N-1`, `Net EUE`, `40 ppm`, and all six reserve block values `260/480/310/370/290/540`) confirmed present in `inputs/`. **Gate B: PASS.**

### B.2 Prompt-Instruction Replay & Rule 4 (Population as Named)

| Prompt Sentence | Literal Solver Action | Author Follows Literally? |
|---|---|---|
| *"How much 2027 mandatory standby reserve must Red Austral contract in each transmission zone under RS-2027?"* | Apply RS-2027 Sec 2 Net EUE identity and 40 ppm ceiling / N-1 standby block table to each of the 6 zones. | Yes (`Biobio 480, Los Lagos 370, Valparaiso 540; Ata/Coq/Mau 0; total 1,390 MWh`). |
| *"Committee members need a short slide deck opening on the standby reserve call for each zone."* | Produce `.pptx` briefing opening on the 6-zone standby reserve call. | Yes (`red_austral_2027_committee_briefing.pptx`, 6 slides opening on 1,390 MWh call). |
| *"A spreadsheet should hold the zone build-up for 2027 forced-outage MWh at condition-watch substation bays under Day-1 automated protection and across transmission corridors under the 2027 transfer plan."* | Produce `.xlsx` build-up for Stream 1 (`watch_fleet_2026_12.csv`, fresh 12m Day-1 ACPU per RS-2027 Sec 3.1) and Stream 2 (982 corridors at `age + 1` and 2027 plan shifts per RS-2027 Sec 4.1). | Yes (`red_austral_2027_reliability_conformation.xlsx` with live formulas). |
| *"We also need each zone's 2027 deliverable industrial firming relief in MWh."* | Compute Stream 3 per zone from `active_ffr_roster_2026_12.csv` under RS-2027 Sec 5 (`4.00 h/yr` contingency schedule, contract maturities, ongoing attrition). | Yes (reported per zone across all blocks and deliverables). |
| *"Our compliance portal loads a CSV with one row per zone carrying those outage and firming figures alongside the contracted standby reserve."* | Deliver 6-row CSV (one row per zone, no total row per RS-2027 Sec 6.1) carrying E1, E2, E3, Net EUE, ceiling, status, and standby reserve. | Yes (`red_austral_2027_standby_reserve.csv`, 6 rows, no total row). |

**Rule 4 (Population as named):** Every population named in `prompt.txt` maps 1-to-1 to the exact scoring population defined in RS-2027 Sections 3.1, 4.1, and 5.1. Zero departure.

### B.3 Comprehensive 39-Row Fork & Strongest-Rival Battery (Executed in Code)

Every convention on the Pinning list, every valid route and wrong approach in the Alternatives box, and the strongest rigorous rivals across all three streams were run in code against the fresh workspace unzip:

| # | Stream / Scope | Fork / Rival Specification | Source | Key Zone Figures (MWh: Ata / Bio / Coq / Lag / Mau / Val) | Band Status | Call (MWh) | Pin / Empirical Refutation |
|---:|---|---|---|---|---|---|---|
| 1 | Combine | Threshold `>` vs `>=` | Choice point | Same Net EUE (closest margin `+146.0` on Biobio) | IN_BAND | 1,390 (No flip) | Verbatim RS-2027 Sec 2.2 ("meets or exceeds"); no zone near boundary (`min |margin| = 146.0 MWh`). |
| 2 | S1 | **Strongest Rival: Multinomial Logit competing risks** (per zone) | You / Rival | 246.24 / 1,106.80 / 229.40 / 855.41 / 281.59 / 1,204.23 | **IN_BAND** | 1,390 (No flip) | Defensible rival; inside every band, preserves call. |
| 3 | S1 | **Strongest Rival: Cause-Specific Breslow Cox PH** (discrete CIF) | You / Rival | 242.32 / 1,094.87 / 225.33 / 832.79 / 277.81 / 1,188.32 | **IN_BAND** | 1,390 (No flip) | Defensible rival; inside every band, preserves call. |
| 4 | S1 | **Strongest Rival: Piecewise-Exp Poisson** (0.5m event exposure) | You / Rival | 246.83 / 1,098.73 / 227.13 / 843.97 / 279.97 / 1,194.89 | **IN_BAND** | 1,390 (No flip) | Defensible rival; inside every band, preserves call. |
| 5 | S1 | **Strongest Rival: Pooled covariates + `zone*m` + `zone*acpu`** | You / Rival | 245.55 / 1,103.42 / 229.15 / 858.78 / 275.50 / 1,204.26 | **IN_BAND** | 1,390 (No flip) | Defensible rival; inside every band, preserves call. |
| 6 | S1 | Valid Route 1 family (cloglog, 4-bin, 6-bin, cubic+early, 21–25, 22–26, 23–26, yrFE, cov×ACPU, per-zone/ACPU/linear sev) | Box valid | Ranges: Ata 226.94–269.40, Bio 1,080.31–1,126.31, Coq 215.55–251.87, Lag 827.50–863.63, Mau 254.43–304.04, Val 1,173.98–1,215.83 | **IN_BAND** | 1,390 (No flip) | All 13 tested valid variants stay inside every band and keep 1,390 MWh call. |
| 7 | S1 | Plain cubic baseline (no early-phase ind), Gamma sev, `bay_class`, 2024–2026 window, raw zone-mean sev | Choice point | Plain cubic: 258.73 / 1,090.97 / 247.80 / 843.84 / 294.86 / 1,188.33; Gamma sev: 245.37 / 1,107.93 / 227.55 / 855.27 / 279.31 / 1,205.28 | **IN_BAND** | 1,390 (No flip) | All five additional defensible specifications stay inside every band. |
| 8 | S1 | Pooled across zones with **shared** month baseline (`m` not `zone*m`) | Choice point | 594.65 / 773.66 / 545.70 / 567.17 / 630.97 / 839.54 | OUT_BAND | **1,230 (Flip)** | **REFUTED by data:** LR test vs `zone*m` gives $2\Delta\ell = 3,590.6$ (df=55, $p \approx 0$). Ata/Coq/Mau hazard rises (0.012→0.17) while Bio/Lag/Val falls (0.25→0.03); forcing shared baseline violates proportional hazards catastrophically. |
| 9 | S1 | Constant baseline (no month FE) / Linear month baseline | Choice point | Const: 640.92 / 800.77 / 593.76 / 574.44 / 692.89 / 851.47 (flip 1,230); Lin: 320.48 / 1,039.43 / 307.24 / 788.24 / 357.51 / 1,129.58 (1,390) | OUT_BAND | 1,230 / 1,390 | **REFUTED by data:** LR test of 12m vs const $2\Delta\ell = 4,063.0$ (df=66); vs linear $2\Delta\ell = 1,064.6$ (df=60). |
| 10 | S1 | Exact day-level `comm_dt <= end_dt` (609 same-month spells) | Choice point | 310.11 / 987.71 / 286.57 / 748.64 / 376.44 / 1,036.34 | OUT_BAND | 1,390 (No flip) | **PINNED verbatim by RS-2027 Sec 3.2:** *"Each bay operates under legacy relay protection through the calendar month preceding its recorded ACPU commissioning date and under ACPU protection from its commissioning calendar month onward."* |
| 11 | S1 | Rolling 30-day monitoring months instead of calendar months | Choice point | 296.83 / 1,042.94 / 279.73 / 789.65 / 337.22 / 1,103.36 | OUT_BAND | 1,390 (No flip) | **PINNED verbatim by RS-2027 Sec 3.2:** *"12-month monthly monitoring cycle (month 1 is the entry calendar month through month 12, or December 2026...)"*. |
| 12 | S1 | `OPEN_ACTIVE` spells treated as 12-month complete (uncensored) | Choice point | 226.02 / 1,147.44 / 204.08 / 897.67 / 255.68 / 1,245.08 | OUT_BAND | 1,390 (No flip) | **PINNED verbatim by RS-2027 Sec 3.2:** `OPEN_ACTIVE` spells are still open at 31 Dec 2026 (right-censored), distinct from `CYCLE_END_ACTIVE`. |
| 13 | S1 | Scoring population: `OPEN_ACTIVE` (carried-fwd) or Fleet + `OPEN_ACTIVE` | Choice point | `OPEN_ACTIVE` only: 285.86 / 273.23 / 254.41 / 218.88 / 280.01 / 281.28 (0 MWh); Combined (4,078): 420.12 / 1,663.15 / ... (1,650 MWh) | OUT_BAND | **0 / 1,650 (Flip)** | **PINNED verbatim by RS-2027 Sec 3.1:** fresh 12-month cycle starting month 1 on 1 Jan 2027 with no carried-forward elapsed time; `watch_fleet_2026_12.csv` is the *"sole Stream 1 scoring population, distinct from open 2026 records"*. |
| 14 | S1 | No Day-1 ACPU (legacy protection on 2027 fleet) | Choice point | 526.36 / 1,318.10 / 457.69 / 1,130.13 / 554.92 / 1,453.35 | OUT_BAND | **1,940 (Flip)** | **PINNED verbatim by `prompt.txt` & RS-2027 Sec 3.1:** *"ACPU protection is commissioned and active from Day 1 (1 January 2027) on every roster bay."* |
| 15 | S1 | Hygiene: Join ACPU on raw `bay_id` (omit 2024 crosswalk) / Keep dirty rows | Choice point | No crosswalk: 255.85 / 1,138.12 / 250.26 / 885.55 / 287.47 / 1,257.67 (Lag/Val out); Dirty: IN_BAND | OUT_BAND | 1,390 (No flip) | **PINNED verbatim by RS-2027 Sec 1.3:** conform via 2024 bay migration crosswalk, deduplicate on latest export, exclude cancelled tests. |
| 16 | S1 | Omit Duan smearing on log-OLS severity (`exp(X beta)`) | Choice point | 235.40 / 1,064.97 / 219.20 / 823.51 / 268.83 / 1,159.01 (Bio/Val 4 MWh low) | OUT_BAND | 1,390 (No flip) | **PINNED by RS-2027 Sec 2.2 ("expected annual MWh") & standard practice:** `exp(E[log Y])` estimates geometric median, biased ~4% below expected MWh; Duan smearing or Gamma GLM gives unbiased expected MWh. |
| 17 | S1 | Box Wrong Approaches: Static 5-cov T-learner / Raw ever-commissioned carry | Box wrong | T-learner: 523.03 / 584.10 / 493.10 / 404.53 / 572.64 / 606.23; Raw: 662.62 / 466.84 / 652.94 / 312.32 / 771.54 / 479.59 | OUT_BAND | **860 (Flip)** | **PINNED by RS-2027 Sec 3.2** (legacy protection until commissioning month, immortal-time bias) **and m1–4 validation** (0.1986 obs/tv vs 0.1192 static, MAE 0.0000 vs 0.0437). |
| 18 | S2 | **Strongest Rival: Within-Corridor Fixed Effects (Panel FE)** | You / Rival | 623.62 / 1,113.15 / 554.76 / 1,365.81 / 585.77 / 1,285.50 | **IN_BAND** | 1,390 (No flip) | Defensible rival; inside every band, preserves call. |
| 19 | S2 | **Strongest Rival: Event-Weighted 2-Part `Freq(Pois) * Sev(Gamma)`** | You / Rival | 621.45 / 1,102.07 / 551.98 / 1,344.07 / 581.49 / 1,258.76 | **IN_BAND** | 1,390 (No flip) | Defensible rival (exact in-sample MWh calibration: 28,803.57 vs 28,803.32); inside every band. |
| 20 | S2 | Unweighted 2-Part `Freq(Pois) * Unweighted Sev(Gamma)` | Choice point | 816.41 / 1,489.78 / 687.79 / 1,807.50 / 735.95 / 1,680.61 | OUT_BAND | **1,650 (Flip)** | **REFUTED by data identity:** `Corr(outage_events, mwh/event) = -0.5767`; unweighted product overstates sample mean by +29% (`6.304` vs `4.889 MWh`). Exposure-weighting (`w = outage_events`) eliminates bias completely (row 19). |
| 21 | S2 | Valid Routes 2 & 3 (length-WLS, Huber, Ridge, Gamma, Poisson, yrFE, no-quad, 22–26, 23–26, `u^2-r^2`, `|u|-|r|`, `sign(r)*s`, zone slopes, 2026-only `r`) | Box valid | Ranges: Ata 618.48–629.29, Bio 1,077.84–1,106.19, Coq 538.24–558.83, Lag 1,280.90–1,370.85, Mau 567.31–592.69, Val 1,195.85–1,270.27 | **IN_BAND** | 1,390 (No flip) | All 15 tested valid variants stay inside every band and preserve 1,390 MWh call. |
| 22 | S2 | **Rival:** Year-specific `r_yr` + 2026 `r`; `|r|+|u|+u^2`; thermal-WLS; 24–26 window; median/Q3 `r`; age +0 / un-backdated; dirty panel | You / Choice | `r_yr+2026`: 620.96 / 1,098.37 / 551.71 / 1,349.03 / 579.92 / 1,255.98; `|r|+|u|+u^2`: 622.34 / 1,103.23 / 560.89 / 1,371.58 / 588.25 / 1,274.25 | **IN_BAND** | 1,390 (No flip) | All 8 stay inside every band (`age + 1` is additionally pinned by RS-2027 Sec 4.1). |
| 23 | S2 | Direct post-shift `|u| + u^2` **dropping baseline `|r|`** | Choice point | 693.56 / 1,001.82 / 686.44 / 1,141.25 / 713.07 / 1,067.83 | OUT_BAND | 1,390 (No flip) | **REFUTED by fit & 2025–2026 validation:** collapses $R^2$ from `0.6434` to `0.5589` and attenuates 2025–2026 shift gap nearly 50% (`+0.4206` vs `+0.7898` obs) by conflating baseline `r^2` with shift `2rs`. Restoring `|r|` puts all 6 zones IN_BAND (row 22). |
| 24 | S2 | Linear OLS on raw MWh (no log transform) | Choice point | 626.97 / 1,096.64 / 571.20 / 1,327.44 / 601.20 / 1,257.15 (Coq/Mau +2 MWh) | OUT_BAND | 1,390 (No flip) | **REFUTED by data / standard practice:** worse raw-MWh $R^2$ (`0.5838` vs `0.6090`) and predicts physically impossible **negative** outage MWh (`-0.045 MWh`) on 2027 corridors. |
| 25 | S2 | Omit Duan smearing on log-OLS (`exp(X beta)`) | Choice point | 599.35 / 1,061.93 / 532.33 / 1,300.18 / 559.64 / 1,210.87 (Ata/Mau -2 MWh) | OUT_BAND | 1,390 (No flip) | **PINNED by RS-2027 Sec 2.2 ("expected annual MWh") & standard practice:** omits `1.0362` retransformation factor (estimates median, not expectation). |
| 26 | S2 | Box Wrong Approaches: No-flow panel (zone+yr FE+quad shift) / Raw zone average | Box wrong | No-flow: 776.41 / 878.14 / 836.08 / 886.59 / 853.53 / 836.68; Raw: 753.77 / 844.11 / 783.51 / 825.37 / 806.31 / 787.48 | OUT_BAND | **600 (Flip)** | **REFUTED by 2025–2026 out-of-time shift validation:** `+0.7898` obs and `+0.7683` signed-flow vs `-0.0097` (wrong sign) without bus flows. |
| 27 | S3 | **Strongest Rival: Continuous-Time Weibull MLE** (interval-censored) | You / Rival | 535.79 / 593.81 / 561.15 / 520.51 / 496.15 / 538.74 | **IN_BAND** | 1,390 (No flip) | Defensible rival (`shape k = 0.8017`); inside every band, preserves call. |
| 28 | S3 | **Strongest Rival: Nonparametric Exact 1-Month KM** (`zone × sector`) | You / Rival | 539.77 / 608.08 / 567.75 / 529.28 / 494.25 / 546.67 | **IN_BAND** | 1,390 (No flip) | Defensible nonparametric rival; inside every band, preserves call. |
| 29 | S3 | Valid Route 4 family (logit, 5-bin, quad log-t, KM 3m, per-zone t, MW-wt, yrFE, 22–26, 23–26, OLS/zone-FE/flat-season avail) | Box valid | Ranges: Ata 537.15–546.10, Bio 592.77–610.65, Coq 564.98–571.91, Lag 522.88–539.08, Mau 494.93–504.88, Val 535.71–552.68 | **IN_BAND** | 1,390 (No flip) | All 13 tested valid variants stay inside every band and preserve 1,390 MWh call. |
| 30 | S3 | **Rivals:** `zone*sector` hazard, `contracted_mw` cov, `cal_month` in hazard, 24–26 window, `season_band`/PASS-only/`available_mw`/2026-only/Dec26-carry/fac-mean×season avail, `t-1` shift, uniform 4/12 hrs | You / Choice | Dec26 carry: 544.14 / 601.34 / 568.72 / 532.99 / 500.39 / 543.53; Fac hist×seas: 533.88 / 593.15 / 557.45 / 523.55 / 493.10 / 537.50 | **IN_BAND** | 1,390 (No flip) | All 12 additional defensible variations stay inside every band (contingency hours additionally pinned by RS-2027 Sec 5.3). |
| 31 | S3 | Nonparametric KM `zone`-only (omitting `sector`) | Choice point | 529.87 / 589.42 / 555.13 / 522.73 / 487.43 / 523.63 (Val -4.5 MWh) | OUT_BAND | 1,390 (No flip) | **REFUTED by data:** LR test for sector in exit hazard gives $2\Delta\ell = 319.5$ (df=3, $p < 10^{-68}$). Stratifying KM by `zone × sector` lands IN_BAND (rows 28–29). |
| 32 | S3 | Linear tenure (`tenure/12`) instead of `log(tenure/12)` | Choice point | 541.25 / 582.07 / 568.64 / 515.49 / 499.79 / 524.62 (Bio/Val -1 to -3 MWh) | OUT_BAND | 1,390 (No flip) | **REFUTED by data:** `log(tenure)` beats `linear(tenure)` by $\Delta\text{LL} = +63.4$ ($\Delta\text{AIC} = -126.9$), capturing steep early-tenure decay. |
| 33 | S3 | Include `tenure = 1` (structural zero exits) in risk set | Choice point | 521.87 / 563.48 / 547.36 / 492.40 / 485.09 / 513.59 | OUT_BAND | 1,390 (No flip) | **REFUTED by data structure:** all 10,800 facilities post `enrollment_month` (`tenure = 1`) telemetry with 0 exits structurally possible; including structural zeros biases `log(tenure)`. |
| 34 | S3 | Mid-month `0.5*(S_{m-1}+S_m)` or Start-of-month `S_{m-1}` survival | Choice point | Mid: 550.60 / 632.79 / 575.44 / 554.20 / 509.25 / 575.09; Start: 560.43 / 663.63 / 584.55 / 579.60 / 518.51 / 605.18 | OUT_BAND | 1,390 (No flip) | **PINNED by RS-2027 Sec 5.2 monthly binary grain & REFUTED by Dec 2025 → 2026 validation:** observed Jan 2026 active fraction is `0.876–0.885` in high-churn zones (not `1.000` or `0.957`); 2026 retention is `0.5250` obs vs `0.5199` for `S_m` (MAE `0.0157`), vs `0.5495` mid (MAE `0.0229`) and `0.5791` start (MAE `0.0451`). |
| 35 | S3 | Ignore 2027 contract expirations (keep 225 expiring sites active) | Choice point | 570.89 / 613.34 / 596.93 / 542.33 / 537.62 / 553.25 | OUT_BAND | 1,390 (No flip) | **PINNED verbatim by RS-2027 Sec 5.1:** *"Individual FFR contracts expire at their stated contract end month with no automatic renewal and contribute 0 MWh in any month after contract expiration."* |
| 36 | S3 | Box Wrong Approaches: Zero ongoing 2027 exits / Raw active MW × avail × 4h / Pooled national constant rate | Box wrong | Zero-exit: 676.99 / 1,083.78 / 691.48 / 919.87 / 628.24 / 1,019.17; Raw: 704.66 / 1,084.82 / ...; Pooled nat: 398.52–680.89 | OUT_BAND | **0 (Flip)** | **REFUTED by Dec 2025 → 2026 retention check:** `0.5250` obs vs `0.5199` model (MAE `0.0157`) vs `1.0000` zero-exit (MAE `0.3464`) and `0.6170` pooled national (MAE `0.1264`). |
| 37 | All | **3,375 Cartesian combinations** (15 S1 × 15 S2 × 15 S3 valid + strongest rivals incl. MNLogit, Cox PH, Corridor FE, 2-Part W, Weibull, KM 1m) | Box + Rival | 0 call flips across all 3,375 combinations; worst corner margin `+87.50 MWh` on Biobio (`+79.17 MWh` across author's valid-route envelopes) | **IN_BAND** | **1,390 (0 flips)** | Full cross-stream robustness confirmed. |
| 38 | All | Strongest Standard Unadjusted Pipeline (All 3 wrong simultaneously) | Box wrong | Net EUE: 622.4 / 378.5 / 637.7 / 371.2 / 797.9 / 423.7 MWh | OUT_BAND | **860 (Inverted)** | Ruled out by RS-2027 Sec 3.2 & all three historical validation checks. |
| 39 | All | Direct Raw Historical Carries (All 3 raw simultaneously) | Box wrong | Net EUE: 711.7 / 226.1 / 720.6 / 211.7 / 912.4 / 251.3 MWh | OUT_BAND | **860 (Inverted)** | Ruled out by RS-2027 operating clauses & all three historical validation checks. |

### B.4 Margin Analysis (Part B.7)

| Zone | Ceiling $L_z$ (MWh) | Golden Net EUE (MWh) | Golden Margin | Author Valid-Route Envelope [Min, Max] | Worst Valid-Route Corner Margin | Worst Rubric-Band Corner Margin | Status |
|---|---:|---:|---:|---|---:|---:|---|
| Atacama | 500 | 325.11 | -174.89 | [299.35, 381.70] | +118.30 below | +83.07 below | Robust Pass |
| Biobio | 1,460 | 1,605.97 | +145.97 | [1,539.17, 1,639.91] | **+79.17 above** | **+48.25 above** | Robust Breach |
| Coquimbo | 460 | 213.25 | -246.75 | [181.90, 257.09] | +202.91 below | +169.82 below | Robust Pass |
| Los Lagos | 1,380 | 1,674.89 | +294.89 | [1,548.01, 1,711.80] | +168.01 above | +120.44 above | Robust Breach |
| Maule | 580 | 359.53 | -220.47 | [316.87, 415.30] | +164.70 below | +132.59 below | Robust Pass |
| Valparaiso | 1,580 | 1,915.05 | +335.05 | [1,797.39, 1,950.35] | +217.39 above | +176.00 above | Robust Breach |

No defensible variant, strongest rival, or Cartesian combination crosses any zone's statutory ceiling (0 flips out of 3,375). **Gate C: PASS.**

### B.5 Reproducibility (Part B.9), Data Anomalies (Part B.10), Giveaways (Part B.11) & Gates D–E

- **Reproducibility:** Zero Monte Carlo / stochastic steps. All estimators are deterministic convex MLE/OLS/WLS fits. Two independent reruns produced `max_diff = 0.0000000000` MWh. **PASS.**
- **Data anomalies:** Cancelled test rows (`780`, `140`, `90`, `2,400`), superseded re-export duplicates (`1,620`, `340`, `290`, `3,600`), mixed `DD/MM/YYYY` and `YYYY-MM-DD` dates, 2024 legacy bay ID migration (`18,453` rows), and `OPEN_ACTIVE` blank end dates (`1,548` rows) are all explicitly governed by RS-2027 Sections 1.2, 1.3, and 3.2. Zero unpinned anomalies. **PASS.**
- **Giveaways:** Full scan across all 16 files confirms zero answer statements, zero scripts, zero deliverable copies, and zero contradicting operational rules in the 3 unlabelled distractors (`crew_overtime_expenses_2026.xlsx`, `scada_comms_uptime_2026.csv`, `transformer_oil_vendor_invoices_2026.csv`). **PASS.**
- **Gates D & E:** Difficulty arises purely from three independent analytical/statistical challenges (time-varying treatment & competing risks; directional signed-flow interaction; tenure-dependent attrition survival), not from semantic ambiguity or planted stakeholder goals. Prompt cleanly specifies the decision, asks, and deliverable vehicles while leaving methodology open. **Gates D & E: PASS.**
- **Rule 6 (Blocks rebuild on their own):** All 25 primary graded figures, all partition sums, all validation checks, and all valid/wrong routes rebuild cleanly from the answer blocks and shipped files alone. **PASS.**

---

## Final Decision

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Fix:** `none`
