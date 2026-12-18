# Holistic Audit v6 (Determinism Mode) — `ag_task14`

**Audit workspace:** `/tmp/holistic-ag_task14-determinism-ddg7tr_m` (built via `python3 .claude/skills/determinism-check/holistic.py ag_task14 --mode determinism`)  
**Isolation note:** Strictly isolated to the workspace (`audit_prompt.md`, `manifest.json`, `inputs/` [13 files], and `guidelines/determinism_judge_system_prompt.md`). Per Holistic Audit v6 and the determinism-judge isolation contract, `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, and `golden/` were not read.  
**Manifest MD5s:**
- `prompt.txt`: `204137beebfca75d52464af74a097a74`
- `target.zip`: `4259b3525bef1d15c13ed4a76a6071fe`
- `submission.md`: `2cab59313f92a09476feefdbc6f31272`

---

## Summary Verdict & Audit Lines

- **Verdict:** `DETERMINISTIC` (the committed call `SEVERE_DEFICIT` / `EMERGENCY_PROCUREMENT` is forced across every defensible single-step ERCO methodology and all refutable rivals; however, `submission.md` contains unreproducible shortcut claims, one Step-by-Step method contradiction, an overly narrow Step 2d band, and unstated rebuild rules that must be repaired in the answer blocks before runs).
- **Disposition:** `FIX_NOW` (answer-block edits only in `submission.md`; zero changes required to `prompt.txt` or `target/`).
- **Step 0 (Pre-flight & Anti-Template / Planted-Contest Gate):** `PASS` — All written answer fields present and complete; all 13 input files belong to the task (official federal EIA-860/860M/861/923/930, NOAA GHCN-Daily, and EPA eGRID archives plus the governing PDF and JSON weather-zone mapping); zero planted model-selection contests (`RMSE`/`MAPE`/`BIC`/`CV`/holdout = 0 hits across `prompt.txt`, `ercot_summer2028_adequacy_terms_of_reference.pdf`, and all shipped files).
- **correctness:** `PASS_WITH_BLOCK_FIXES` (all 17 deciding figures in `Final Recommendation` and `Supplementary Questions` reproduce from `inputs/`, with minor precision/labeling mismatches; however, Step-by-Step line 121 misstates the water-filling day set as `"10 per summer"` [gives `47.71%`, outside the stated `48.53%–56.20%` band] instead of Top-40 overall [`51.57%`], and line 120/145's claimed `209.76%` unfiltered EIA-923 ratio does not reproduce [actual ERCO unfiltered `Gross/Elec = 338.57%`]).
- **figures_checked:** `17` deciding figures + `5` Alternatives Valid Routes + `2` Tempting Wrong Approaches + `3` Combine single-step shortcuts + `42` independent code-verified fork/combo variants.
- **mismatches:**
  1. `Step 2d Step-by-Step`: states `"Top-40 summer net-load peak days (10 per summer, 2023-2026)"` -> reproduces `47.71%` (outside `[48.53%, 56.20%]`), not `51.57%`; author's `51.57%` (and `48.87%` / `48.53%`) comes from **Top-40 overall** net-load peak days across 2023–2026 (`7` in 2023, `6` in 2024, `4` in 2025, `23` in 2026).
  2. `Step 2c shortcut`: claimed raw unfiltered EIA-923 storage ratio `209.76%` (Step-by-Step line 120 & Wrong Approach 2 line 145) does not reproduce (`ERCO` unfiltered `Gross/Elec = 338.57%`, `Net/Elec = 250.64%`; plant-level `Elec > 0` `Gross/Elec = 301.60%`, `Net/Elec = 213.67%`; all-BA `Gross/Elec = 54.45%`).
  3. `Step 1d label`: labels `26,125.0 MW` as `"battery nameplate"`, whereas `19,151.5 + 6,973.5 = 26,125.0 MW` uses **Net Summer Capacity (MW)** (fallback Nameplate); actual `Nameplate Capacity (MW)` is `19,404.9 + 7,080.7 = 26,485.6–26,496.0 MW` (still inside `[23,738.4, 26,908.7]`).
  4. `Step 1 item 4 arithmetic clarity`: states `"75,045.5 MW dispatchable"` (which is *pre-retirement*, `80,137.7 - 5,092.2`) and adds queue additions (`1,653.8 MW`) to reach `76,279.3 MW` without noting the `-420.0 MW` retirement (`O W Sommers 1`, `75,045.5 - 420.0 = 74,625.5`, `+ 1,653.8 = 76,279.3 MW`) in that step.
  5. `Alternatives Valid Route 4`: prints `49.73%` for 2026 Top-20 battery dispatch vs `49.71%` in Step-by-Step / Wrong Approach 1 (`9,520.1 / 19,151.5 = 49.709%` -> `49.71%`).
  6. `Combine shortcuts`: `+17.40% PRM` actually omits `(OP)` status filtering (`OA/OS/SB`) and the `420 MW` retirement in addition to BTF and queue discounting (omitting BTF & queue discounting alone on `OP - 420` gives `+14.56%`); `+51.28% PRM` also substitutes midday wind (`7,524.9 MW`) alongside midday solar and 100% batteries (keeping evening wind gives `+53.56%`); Wrong Approach 1 reproduces at `+96.59% PRM / -75.46 GW` vs claimed `+96.67% / -75.53 GW` (0.08 pp / 0.07 GW minor gap).
  7. `Unstated rebuild rules (Rule 6)`: Step 1 omits `Current Year <= 2026` cohort filter on 2024 proposed units; Step 2 omits `Status in {TS, U, V}` filter for `1.7259 hr` blended duration and the 1-unit filter (`192 -> 191` ERCO `BA/MWH` units, e.g., `RTE >= 25%` dropping `56981` Pyron Hybrid -> `82.74%`, vs all 192 positive rows at `82.70%` `Gross/Elec` / `82.74%` `1 + Net/Elec`); Step 3 omits the San Antonio (`USW00012921`) proxy for Austin (`USW00013904`) missing 1996–1997 summers and the exact hot-weekday temperature threshold.
- **decision_reproduces:** `yes` (`+3.23%` PRM in `[0.0%, 7.5%)` -> `SEVERE_DEFICIT`; `10.39 GW` shortfall in `[6.0, 14.0) GW` -> `EMERGENCY_PROCUREMENT`).
- **determinism:** `pinned` on the main call across all defensible single-step ERCO variants and across bootstrap seeds (`20280701`, `42`, `123456`, `999999`), with **two material block-level caveats** that require `FIX_NOW`:
  - **Band defect (Step 2d):** The `[48.53%, 56.20%]` BESS effectiveness band excludes multiple defensible implementations that preserve the call (`10 days/yr`: `45.23%–47.71%`; actual `26,125 MW` on Top-40: `46.84%`; pooled 2.02h: `56.30%`; `2026-only` Top-10: `59.01%`; **Strongest Rival** 2028-scaled chronological net-load + SOC: `57.59%–58.26%` sqrt / `61.33%` lossless). Widening the band to `45.00%–61.50%` settles this in `submission.md` while cleanly excluding the `100.00%` nameplate shortcut.
  - **Margin thinness & Alternatives Box cleanup:** Single-step ERCO-only variants span `+1.35% to +5.89%` PRM (`4.54 pp` spread vs `3.23 pp` gap to `0.0%` and `4.27 pp` to `7.5%`; `gap/spread = 0.71 < 2.0`) and `7.76 to 12.48 GW` shortfall (`4.72 GW` spread vs `3.61 GW` to `14.0 GW`; `gap/spread = 0.76 < 2.0`) — **THIN margin note** per Audit v6 Part B step 7. In addition, the author's own Alternatives Valid Route 2 (`4-state regional MW completion rates`, `17,652.2 MW`) violates PDF Section 1's strict ERCO footprint pin and, when combined with Valid Routes 3–5 (`K=10 + Op 1.5512h + 2021–2026`), crosses to `-0.49% PRM / 14.20 GW` (`CRITICAL_EMERGENCY / SYSTEM_EMERGENCY_INTERVENTION`); removing `4-State` from Valid Route 2 keeps all ERCO-only combinations of the author's Valid Routes inside `SEVERE_DEFICIT / EMERGENCY_PROCUREMENT` (`+0.77% to +6.72%` PRM, `6.84 to 12.94 GW`).
- **unpinned_forks:** `none` that flip the main call on a single defensible step (see Part B fork table for `Log-Linear` data-check refutation at `t = -4.83, p < 10^-5`, Step 2d band expansion, and cross-step stacked extreme notes).
- **giveaways:** `none` (swept all 13 input files: zero hits for recommendation codes, decisive figures, or method terms in PDF, JSON, NOAA, or ERCOT records; single hit of `91088` in `eia930_balance_jul_sep_2023_2026.csv` is an unrelated MISO hourly load value).

---

## Step 0: Pre-flight & Anti-Template Check

1. **Answer present:** PASS. `Final recommendation`, `Answers to the supplementary questions` (3 numbered asks with sub-parts a–d and deliverable summaries), `Step-by-step solution` (properly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternatives` (5 valid routes, 2 tempting wrong approaches) are all populated with computed numbers.
2. **Inputs belong to this task:** PASS. All 13 shipped files match ERCOT (`ERCO`), Texas weather zones (`COAS`, `EAST`, `FWES`, `NCEN`, `NRTH`, `SCEN`, `SOUT`, `WEST`), 5 Texas NOAA GHCN stations (`DFW`, `IAH`, `AUS`, `SAT`, `MAF`), and the 3 explicit out-of-scope distractors named in PDF Section 1 (`eia861` distribution reliability, `eia861` retail bills/pricing, `epa_egrid2023` emissions).
3. **Zero planted model-selection contests & authentic archives:** PASS. `ercot_summer2028_adequacy_terms_of_reference.pdf` contains zero mentions of `RMSE`, `MAPE`, `BIC`, `CV`, or holdout model-selection contests; all 11 data files are official federal EIA/NOAA/EPA archives.
4. **Template closeout check (Rule 8):** No `F1/F2/F3`, `"drop-one lattice"`, `"Cartesian method grid"`, or `"0/N flips"` strings appear. However, Combine line 134 includes an internal-robustness-style sentence (`"All twelve cross-step methodological rebuilds stay tightly within +0.90% to +5.04% PRM and 8.60 to 12.80 GW shortfall, leaving clear margins inside both classification bands"`) that both reads like internal audit boilerplate and understates the actual defensible single-step spread (`+1.35% to +5.89%` PRM, `7.76 to 12.48 GW`). Flagged under `FIX_NOW`.

---

## Part A: Independent Derivation & Solution Correctness

All figures were independently derived in Python (`python3 -I` scripts in workspace `work/`) from `inputs/` before comparison.

| Item | Deciding Figure / Ask | Author Value (Band) | Independent Code Derivation | Status |
|---|---|---|---|---|
| Call | Adequacy Posture & Procurement Tier | `SEVERE_DEFICIT` / `EMERGENCY_PROCUREMENT` | `SEVERE_DEFICIT` (`0.0% <= +3.23% < 7.5%`) / `EMERGENCY_PROCUREMENT` (`6.0 <= 10.39 < 14.0 GW`) | Agree |
| Combine | Effective Grid-Deliverable Supply | `101,970.9 MW` | `76,279.34 + 2,173.32 + 10,045.22 + 13,473.00 = 101,970.9 MW` | Agree |
| Combine | Summer 2028 90/10 PRM | `+3.23%` | `(101,970.9 - 98,777) / 98,777 * 100 = +3.233%` | Agree |
| Combine | Firm Shortfall vs 13.75% RML | `10.39 GW` | `(1.1375 * 98,777 - 101,970.9) / 1,000 = 10.388 GW` | Agree |
| Combine | P10–P90 Weather PRM Band | `+3.23% to +10.87%` (50/50 `+7.30%`, `6.13 GW`; P10 `+10.87%`, `2.65 GW`) | Exact match (`+3.23%`, `+7.30% / 6.13 GW`, `+10.87% / 2.65 GW`) | Agree |
| Q1a | Net grid-deliverable dispatchable | `76,279.3 MW` (`73,991.0–78,567.7`) | `80,137.7 - 5,092.17 (BTF) - 420.0 (O W Sommers 1 ret) + 1,653.82 (queue) = 76,279.34 MW` | Agree (note Step 1 item 4 prose omits `-420.0` bridge) |
| Q1b | Non-storage BTF `Direct_Use` deduction | `5,334.6 MW` (`5,174.6–5,494.6`) | `5,092.17 Disp + 203.60 Sol + 38.83 Wnd = 5,334.60 MW` (battery `2,007.30 MW` excluded) | Agree |
| Q1c | Empirical status-weighted queue additions | `21,971.2 MW` (`15,648.4–25,497.6`) | `21,971.24 MW` (`ERCO` 2024 vintage `Current Year <= 2026`: `L 2.19%`, `P 27.05%`, `T 25.93%`, `TS 50.85%`, `U 83.22%`, `V 84.49%` on `47,185.0 MW` planned `<= Jun 2028`) | Agree (cohort filter `<= 2026` unstated in Step 1 prose) |
| Q1d | Projected grid-deliverable battery storage | `26,125.0 MW` (`23,738.4–26,908.7`) | `19,151.50 + 6,973.49 = 26,124.99 MW` (**Net Summer**; actual Nameplate = `26,485.6–26,496.0 MW`) | Value agrees; **label mismatch (`FIX_NOW`)** |
| Q2a | 2026 Top-20 evening net-load solar | `1,606.3 MW` (`1,558.1–2,200.2`) | `1,606.30 MW` (mean HE `20.9`; midday gross peak mean HE `17.4`, solar `29,000.00 MW`; evening wind `9,700.25 MW`) | Agree |
| Q2b | Evening net-load / midday gross solar ratio | `5.54%` (`5.37%–7.59%`) | `1,606.30 / 29,000.00 = 5.539% -> 5.54%` | Agree |
| Q2c | Empirical battery fleet RTE (`BA/MWH`) | `82.74%` (`80.25%–85.22%`, med `83.51%`, `191 units`) | `192` positive `BA/MWH` rows: `Gross/Elec = 82.70%` (`med 83.52%`), `1 + Net/Elec = 82.74%`; `RTE >= 25%` (`191` rows, excl. Pyron `56981`): `Gross/Elec = 82.74%`. **Raw unfiltered `209.76%` does NOT reproduce (`338.57%` ERCO `Gross/Elec`).** | Core value agrees; **shortcut `209.76%` & filter unstated (`FIX_NOW`)** |
| Q2d | Water-filling BESS peak-shaving eff. | `51.57%` (`48.53%–56.20%`) | **Top-40 overall** (2023–2026): **`51.57%`** (`1.7259 hr` = Operable + `TS/U/V` Proposed, `1.7259 * sqrt(0.8274) = 1.5698 hr`, 30% pen). **Literal Step-by-Step `"10 per summer"` gives `47.71%` (OUTSIDE band!)** | **Step-by-Step mismatch & band too narrow (`FIX_NOW`)** |
| Q3a | Summer 2028 90/10 coincident peak | `98,777 MW` (`95,814–101,740`; `P50 95,036`, `P10 91,973`, `P95 99,771`) | Det 31-yr replay = `97,322.0 MW` (exact); RMS = `1,753.55 MW` (exact); bootstrapped (`seed 20280701`, 250 draws/yr): `98,774–98,837 MW` (`P50 95,015–95,042`, `P10 91,896–92,008`, `P95 99,746–99,805`) depending on hot-weekday threshold | Agree (state AUS proxy & hot-weekday cutoff in Step 3) |
| Q3b | Weather-tail uplift (`90/10 - 50/50`) | `3,741 MW` (`3,445–4,026`) | `3,738–3,795 MW` | Agree |
| Q3c | 2024->2025 weather-norm structural growth | `3,618 MW` (`3,390–3,727`) | `+3,618.25 MW` (raw peak dip `-1,682.0 MW` exact) | Agree |
| Q3d | Cleaned 2026 coincident 8-zone peak | `91,088 MW` (exact) | `91,088.0 MW` (21 missing interpolated; `4,800 MW` 2021-07-12 HE14 `EAST` spike cleaned; non-coincident sum `95,308.0 MW` exact) | Agree |

### Verification of Alternatives Box & Step-by-Step Shortcuts (Rule 3)

| Claimed Route / Shortcut in `submission.md` | Author Claim | Code Reproduction | Status |
|---|---|---|---|
| Valid Route 1: Schedule 7 `Total_Disp` / `Net_Gen` BTF | `5,212.2` / `5,443.5 MW`; PRM `+3.13% to +3.36%` | `5,212.24` / `5,443.47 MW` (`Net_Gen <= 0 & DU > 0` capped at 1.0); PRM `+3.13% to +3.36%` | Exact match |
| Valid Route 2: ERCO unit-cnt / 4-State MW / `TS/U/V=100%` | `23,794.5` / `17,652.2` / `25,497.6 MW` | `23,794.50` / `17,652.16` / `25,497.60 MW` | Exact match (but remove `4-State` per PDF Sec 1!) |
| Valid Route 3: Net-load Top-10 / Top-50 solar | `1,581.8` / `2,016.2 MW` | `1,581.80` / `2,016.16 MW` | Exact match |
| Valid Route 4: Full RTE / Operable 1.5512h / Med RTE / 2026 disp | `48.87%` / `48.53%` / `83.51%` / `49.73%` | `48.87%` / `48.54%` (on Top-40 overall) / `83.51–83.52%` / **`49.71%`** | Minor typo (`49.73%` vs `49.71%`) |
| Valid Route 5: Agg reg / 8-zone quad / 2021–2026 / Det 31-yr | `98,689` / `99,059` / `99,694` / `97,322 MW` | `98,673` / `99,231` / `99,754` / `97,322.0 MW` | Match (exact on Det 31-yr; ~16–170 MW on exact bootstrap mask/quad basis) |
| Combine shortcut (a): Omit BTF & queue adj | `+17.40%` PRM | `+17.40%` requires ALSO omitting `(OP)` filter & `420 MW` retirement (`All ERCO Op + P28`); omitting BTF & queue only on `OP - 420` gives `+14.56%` (still `ADEQUATE`) | Clarify prose (`FIX_NOW`) |
| Combine shortcut (b): Midday solar + 100% batt | `+51.28%` PRM | `+51.28%` exact when also using midday gross-peak wind (`7,524.9 MW`); keeping evening wind gives `+53.56%` | Clarify prose (`FIX_NOW`) |
| Combine shortcut (c): Flat 2026 demand (`91,088 MW`) | `+11.95%` PRM, `1.64 GW` shortfall | `+11.95%` PRM, `1.64 GW` shortfall (`MODERATE_DEFICIT / TARGETED_RFP`) | Exact match |
| Wrong Approach 1 (Nameplate + midday + flat 2026) | `+96.67%` PRM, `-75.53 GW` (`ADEQUATE / NO_PROC`) | `+96.59%` PRM, `-75.46 GW` (`+96.64%` with Nameplate denom on solar/wind); pins verified (PDF Sec 2 + data checks) | Minor 0.08 pp gap; pins hold |
| Wrong Approach 2 (`TS/U/V`, no BTF, 100% batt, `209.76%` RTE, raw peak trend `94,504`) | `+26.87%` PRM, `-12.40 GW` (`ADEQUATE / NO_PROC`) | **`+26.87%` PRM, `-12.40 GW` exact**; pins hold — EXCEPT `209.76%` does NOT reproduce (`338.57%` actual ERCO unfiltered `Gross/Elec`) | PRM/SF exact; fix `209.76%` (`FIX_NOW`) |

---

## Part B: Determinism, Prompt Replay, Reproducibility & Fork Matrix

### 1. Prompt-Instruction Replay & Literal Population Check (Part B Step 6 & Rule 4)
- `prompt.txt`: *"Will ERCOT meet the 13.75% NERC Reference Margin Level in Summer 2028 under a 1-in-10 peak load year, and what firm capacity shortfall or surplus should the planning committee act on? Resource adequacy filings need a Python script that rebuilds a CSV schedule and a workbook directly from the federal archive. Ground the Summer 2028 reserve margin and its weather-uncertainty range in deliverable fleet and queue supply, peak-hour solar, wind, and storage contributions, and projected 50/50 versus 90/10 peak load."*
- `ercot_summer2028_adequacy_terms_of_reference.pdf`: Pins footprint strictly to `ERCO` Balancing Authority (excluding `SWPP`, `EPE`, `eia861`, `eGRID`), Summer 2028 (`Jul–Sep 2028`), active `(OP)` units net of retirements `<= June 30, 2028`, exclusion of `(SB)`, planned projects `<= June 30, 2028`, net grid-deliverable supply excluding behind-the-fence self-use, dispatchable at net summer capability (fallback nameplate), solar/wind/battery at peak adequacy risk hours, coincident 90/10 + 50/50 + P10–P90 weather range, 13.75% NERC RML formulas, and half-open Table 1 & Table 2 posture/procurement tiers.
- **Literal population replay:** Every population filter in the author's code follows the literal prompt and PDF wording. No prompt departure changes what a solver does.

### 2. Reproducibility / Multi-Seed Check (Part B Step 9)
- Seed stated in Step-by-Step line 129: `20280701` (`250` draws × `31` weather years = `7,750` summers).
- Rerun across 3 additional seeds (`42`, `123456`, `999999`):
  - `seed 20280701`: `P90 = 98,837 MW`, `PRM = +3.17%`, `Shortfall = 10.46 GW` (`SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`)
  - `seed 42`: `P90 = 98,799 MW`, `PRM = +3.21%`, `Shortfall = 10.41 GW` (`SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`)
  - `seed 123456`: `P90 = 98,858 MW`, `PRM = +3.15%`, `Shortfall = 10.48 GW` (`SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`)
  - `seed 999999`: `P90 = 98,811 MW`, `PRM = +3.20%`, `Shortfall = 10.43 GW` (`SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`)
- Total cross-seed range is `59 MW` (`0.06%`). Completely seed-invariant.

### 3. Complete Fork Battery (28+ Distinct Code-Run Forks + Strongest Rival + Cross-Step Extremes)

Baseline: `Eff = 101,970.9 MW`, `Peak_90_10 = 98,777 MW`, `PRM = +3.23%`, `Shortfall = 10.39 GW` (`SEVERE_DEFICIT / EMERGENCY_PROCUREMENT`).

| # | Fork / Alternative | Source | Key Figure | PRM (%) | Shortfall (GW) | Call Flip? | Leaves Band? | Pin / Ruling |
|---|---|---|---|---|---|---|---|---|
| 1 | Step 1: BTF denom = `Total_Disposition` | Box valid 1 | BTF `5,212.2 MW` | `+3.36%` | `10.27` | No | No | Admitted in band |
| 2 | Step 1: BTF denom = `Net_Gen` (`<=0 & DU>0 -> 1`) | Box valid 1 | BTF `5,443.5 MW` | `+3.13%` | `10.49` | No | No | Admitted in band |
| 3 | Step 1: Apply Schedule 7 `Direct_Use` to batteries too | Choice point | BTF `7,341.9 MW` (`+2,007.3` batt) | `+2.19%` | `11.42` | No | Yes (`BTF`) | Refuted by Schedule 7 (`Gross_Gen=0`, `Incoming=Total_Disp`, `Direct_Use=Incoming-Resale` = battery charging losses, not BTF load) |
| 4 | Step 1: Include `(OA)` out-of-service returning units (`+546.3 MW`) | Choice point | Disp `76,724 MW`, Batt `26,225 MW` | `+3.70%` | `9.92` | No | No | Ruled out by PDF Sec 2 (`"active operating (OP) units"`); call & bands unaffected anyway |
| 5 | Step 1: Subtract Coleto Creek Dec 2026 `28.0 MW` derate | Data anomaly | Disp `76,251.3 MW` | `+3.21%` | `10.42` | No | No | Negligible (`0.02 pp`); inside band |
| 6 | Step 1: Use `Nameplate Capacity (MW)` for Batteries | Choice point | Batt `26,485.6–26,496.0 MW` | `+3.47%` | `10.15` | No | No | Inside band (`FIX_NOW` label precision in `submission.md`) |
| 7 | Step 1: Queue cohort `ERCO Current <= Oct 2026` | Choice point | Queue `23,011.3 MW` | `+3.56%` | `10.07` | No | No | Admitted in band |
| 8 | Step 1: Queue cohort `ERCO EffectiveYear <= 2026` | Choice point | Queue `20,091.2 MW` | `+2.65%` | `10.97` | No | No | Admitted in band |
| 9 | Step 1: Queue cohort `ERCO ALL` (incl. 2027–2030) | Choice point | Queue `18,945.8 MW` | `+2.18%` | `11.43` | No | No | Admitted in band (right-censored 2027–2030 cohorts) |
| 10 | Step 1: Queue weighting `ERCO unit-count <= 2026` | Box valid 2 | Queue `23,794.5 MW` | `+3.40%` | `10.22` | No | No | Admitted in band |
| 11 | Step 1: Queue weighting `ERCO Status × Tech <= 2026` | Choice point | Queue `19,932.0 MW` | `+3.41%` | `10.21` | No | No | Admitted in band |
| 12 | Step 1: Queue cutoff `TS/U/V = 100%` | Box valid 2 | Queue `25,497.6 MW` | `+3.46%` | `10.16` | No | No | Admitted in band |
| 13 | Step 1: Queue `4-State <= 2026` (non-ERCO MISO/SWPP) | Box valid 2 | Queue `17,652.2 MW` | `+1.80%` | `11.80` | No | No | **Excluded by PDF Sec 1** (`ERCO` only); remove from Valid Route 2 (`FIX_NOW`) |
| 14 | Step 1: Queue `4-State ALL` | Choice point | Queue `14,566.2 MW`, Batt `23,387 MW` | `+0.80%` | `12.80` | No | Yes (`Q`, `Batt`) | Excluded by PDF Sec 1 (non-ERCO) + right-censoring of 2027–2030 cohorts |
| 15 | Step 2: Net-load risk window `K = 10` / `K = 30` / `K = 50` / `K = 100` | Box valid 3 / Choice | Sol `1,581.8` / `2,200.2` / `2,016.2` / `1,886.4 MW` | `+2.62%` to `+5.14%` | `8.51` to `10.99` | No | No (`Sol` inside band for all!) | Call holds across entire `K = 10..100` span |
| 16 | Step 2: Multi-year intermittent coincidence (`2025–26` / `2024–26` / `2023–26`) | Choice point | Sol `5.08%–15.59%`, Wnd `20.4%–21.4%` | `+2.26%` to `+6.79%` | `6.88` to `11.35` | No | n/a | Call holds even pooling 2023 pre-saturation solar |
| 17 | Step 2: Water-fill Top-40 `Full RTE` / `Lossless` / `Operable 1.5512h` | Box valid 4 | BESS `48.87%` / `54.37%` / `48.54%` | `+2.43%` to `+3.97%` | `9.66` to `11.18` | No | No | Admitted in band |
| 18 | Step 2: Water-fill **`10 days/summer`** (literal Step-by-Step text!) | Author notes / You | BESS `47.71%` (sqrt) / `45.23%` (full) | `+1.56%` to `+2.21%` | `11.40` to `12.04` | No | **Yes (`Beff`)** | **FIX_NOW:** fix Step-by-Step prose & widen band to `45.0%–61.5%` |
| 19 | Step 2: Water-fill Top-40 at actual `26,125 MW` fleet / `26.45%` pen / Pooled `2.02h` | Choice point | BESS `46.84%` / `54.45%` / `56.30%` | `+1.98%` to `+4.48%` | `9.15` to `11.62` | No | **Yes (`46.84%`, `56.30%`)** | **FIX_NOW:** widen Step 2d band to `45.0%–61.5%` |
| 20 | Step 2: Water-fill `2026-only` Top-10 days (30% pen) | Choice point | BESS `59.01%` | `+5.20%` | `8.45` | No | **Yes (`59.01%`)** | **FIX_NOW:** widen Step 2d band to `45.0%–61.5%` |
| 21 | **STRONGEST RIVAL (Step 2):** `2028-scaled 2026 chronological net-load + SOC` (`26,125 MW` fleet, Top-10/20/30d, sqrt/full/lossless) | Strongest rival | BESS `54.01%–61.63%` (sqrt Top-20d: `57.98%`; fully 2028-scaled `NL28` K=20: `Eff=102,731 MW`) | `+3.88%` to `+5.89%` (consistent K=20: `+4.00%`) | `7.76` to `9.75` (consistent K=20: `9.63`) | **No** | **Yes (`57.6%–61.6%`)** | Call holds solidly (`+4.00% / 9.63 GW`); **FIX_NOW:** widen Step 2d band to `45.0%–61.5%` |
| 22 | Step 2: Empirical 2026 Top-20 battery dispatch | Box valid 4 | BESS `49.71%` (`9,520.1 / 19,151.5`) | `+2.74%` | `10.87` | No | No | Admitted in band (fix `49.73%` typo in box) |
| 23 | Step 3: Aggregate reg / 8-zone Quadratic / Direct linear year | Box valid 5 / Choice | `98,673` / `99,231` / `99,139 MW` | `+2.76%` to `+3.34%` | `10.27` to `10.90` | No | No | Admitted in band |
| 24 | Step 3: Trend windows `2020–26` / `2021–26` / `2022–26` / `2023–26` | Box valid 5 / Choice | `99,654` / `99,754` / `100,523` / `100,138 MW` | `+1.44%` to `+2.33%` | `11.39` to `12.37` | No | No | Admitted in band |
| 25 | Step 3: Anchored at 2026 FE (`2019–26` / `2021–26` / `2022–26` slopes) | Choice point | `99,691` / `100,154` / `100,615 MW` | `+1.35%` to `+2.29%` | `11.43` to `12.48` | No | No | Admitted in band |
| 26 | Step 3: Weather-norm `2019–26` CAGR (`+2.72%/yr`, additive weather) | Choice point | `100,045–100,288 MW` | `+1.68%` to `+1.93%` | `11.83` to `12.11` | No | No | Admitted in band |
| 27 | Step 3: Deterministic 31-yr replay (no bootstrap) / 29-yr complete NOAA (`1998–2026`) | Box valid 5 / Data anomaly | `97,322` / `98,933 MW` | `+4.78%` / `+3.07%` | `8.73` / `10.57` | No | No | Admitted in band |
| 28 | Step 3: **Log-Linear** (`Aggregate` / `8-zone` mult. weather) | Choice point (rival) | `102,013` / `102,342–102,886 MW` | **`-0.04%` to `-0.89%`** | **`14.07` to `15.06`** | **YES** (`CRIT_EMERG / SYS_EMERG`) | **Yes** | **REFUTED BY DATA (`eia930_subregion` + `noaa_ghcn`):** proportional weather scaling (`+43.0 MW/°F·yr`) rejected by interaction test `lw_cdd75 × year = +8.57 ± 7.13` (`t = -4.83, p < 10^-5`); `FWES` (+60%) & `NRTH` (+42%) are flat industrial baseload with zero/declining weather slopes (`+5.9 -> -25.4`, `28.1 -> 13.6 MW/°F`); `-378.9 MW` extreme-heat bias (`>=100°F`, 2023–26) & `+2,520 MW` 2026 out-of-sample peak overshoot. Compound growth without falsified multiplicative weather (#26) does NOT flip! |

### 4. Margin Analysis & Cross-Step Extreme Check (Part B Step 7)
- **Single-step ERCO-only spread (rows 1–27 excl. non-ERCO `4-State` and falsified `Log-Linear`):**
  - PRM: **`+1.35%` to `+5.89%`** (spread `4.54 pp`; baseline `+3.23%` sits `3.23 pp` above `0.0%` and `4.27 pp` below `7.5%`).
  - Shortfall: **`7.76` to `12.48 GW`** (spread `4.72 GW`; baseline `10.39 GW` sits `3.61 GW` below `14.0 GW` and `4.39 GW` above `6.0 GW`).
  - Because `gap / spread = 0.71–0.76 < 2.0`, this is flagged as a **THIN margin note** (`improve` under Audit v6 Part B step 7).
- **Cross-step stacked combinations:**
  - *Author's own listed Valid Routes:* Combining `4-State <= 2026` (Valid Route 2) + `K = 10` (Valid Route 3) + `Operable 1.5512h` (Valid Route 4) + `2021–2026 trend` (Valid Route 5) yields **`PRM = -0.49%`, `SF = 14.20 GW`** (`CRITICAL_EMERGENCY / SYSTEM_EMERGENCY_INTERVENTION`). Removing non-ERCO `4-State` per PDF Section 1 keeps the ERCO-only valid-route worst-case (`Net_Gen + K=10 + Op 1.5512h + 2021–2026`) cleanly inside **`+0.77%` PRM / `12.94 GW`**, and high-case (`TS/U/V + K=50 + 51.57% + Det31`) cleanly inside **`+6.72%` PRM / `6.84 GW`**.
  - *Advisory note on extreme 3-step ERCO stacks:* Stacking 3 extreme choices simultaneously in the same direction can touch a boundary (`erco_2026 + K=50 + 2028-scaled 57.98% + Det31 97,322` gives `+7.85% / 5.74 GW`, whereas `K=20 + 2028-scaled + Det31` stays `+5.56% / 7.97 GW` and `K=50 + 2028-scaled + Boot 98,777` stays `+6.26% / 7.40 GW`; similarly `erco_2026 + 10d/yr full-RTE 45.23% + 2022–2026 5-yr trend 100,523` gives `-0.21% / 14.03 GW`, but combines double-counted charging losses, equal-weighted 2023 pre-solar plateaus, and a truncated 5-year trend).

---

## Fix (Exact `FIX_NOW` Changes — `submission.md` Only)

**Where:** `solution` (`submission.md` only; `prompt.txt` and `target/` require **zero** edits).

1. **Fix Step 2d day-selection wording & widen band (`Supplementary Q2d`, `Step 2 item 4–5`):**
   - Replace `"Top-40 summer net-load peak days (10 per summer, 2023-2026)"` with `"Top-40 overall summer net-load peak days across 2023-2026 (7 in 2023, 6 in 2024, 4 in 2025, 23 in 2026)"`.
   - Widen the Step 2d battery peak-shaving effectiveness band from `48.53% to 56.20%` to **`45.00% to 61.50%`** (covering `10 days/yr` [`45.23%–47.71%`], actual `26,125 MW` on Top-40 [`46.84%`], pooled Schedule 3.4 [`56.30%`], 2026-only [`59.01%`], and 2028-scaled chronological net-load + SOC [`54.0%–61.3%`], while still cleanly excluding the hurried `100.00%` nameplate shortcut).
2. **Fix unreproducible EIA-923 unfiltered shortcut (`Step 2 item 3`, `Alternatives Wrong Approach 2`):**
   - Replace `209.76%` with **`338.57%`** (the actual unfiltered ERCO `Gross Generation / Electric Fuel Consumption` ratio across all 236 ERCO rows in `eia923_2025_energy_storage_operations.xlsx`, or `301.60%` across `Elec > 0` ERCO plants).
3. **Fix battery capacity label (`Final Recommendation`, `Supplementary Q1d`, `Step 1 item 4–5`):**
   - Replace `"projected battery nameplate"` / `"battery storage nameplate"` with `"projected grid-deliverable battery storage net summer capability (fallback nameplate)"` (`26,125.0 MW`; note true Nameplate Capacity `26,496.0 MW` sits inside the `23,738.4 to 26,908.7 MW` band).
4. **Add the five missing rebuild rules to `Step-by-Step` (Rule 6):**
   - **Step 1 item 3:** Explicitly state that 2024 proposed ERCO units in `eia860_2024_proposed_generators_vintage.xlsx` are filtered to **`Current Year <= 2026`** to avoid right-censoring from 2027–2030 cohorts.
   - **Step 1 item 4:** Show the post-retirement dispatchable base explicitly (`75,045.5 - 420.0 = 74,625.5 MW`) before adding `1,653.8 MW` dispatchable queue additions to reach `76,279.3 MW`.
   - **Step 2 item 3:** Explicitly state (a) `1.7259 hr` blends 206 Operable ERCO units (`1.5512 hr`) with Proposed ERCO units in **`Status in {TS, U, V}`**, and (b) the exact `BA/MWH` filter (`191` units with `RTE >= 25%` giving `82.74%` `Gross/Elec`, or `192` positive rows giving `82.70%` `Gross/Elec` / `82.74%` `1 + Net/Elec`).
   - **Step 3 item 4:** State that Austin (`USW00013904`) missing 1996–1997 summers are proxied from San Antonio (`USW00012921`) with single-day 1998 gaps linearly interpolated, and state the exact hot-weekday residual pool threshold.
5. **Clean up `Alternatives` box & `Combine` shortcuts (Rule 3 & Rule 8):**
   - Remove `4-state regional MW completion rates (17,652.2 MW)` from Valid Route 2 (ruled out by PDF Section 1's strict ERCO footprint pin); replace with ERCO-only routes (`ERCO Current <= Oct 2026` `23,011.3 MW`, `ERCO Status × Tech <= 2026` `19,932.0 MW`, `ERCO EffectiveYear <= 2026` `20,091.2 MW`).
   - Add the data-check refutation of multiplicative `Log-Linear` demand scaling (`lw_cdd75 × year` interaction `+8.57 ± 7.13` vs required `+43.0 MW/(°F·yr)`, `t = -4.83, p < 10^-5`; `FWES`/`NRTH` weather-insensitive baseload growth; `-378.9 MW` 2023–2026 extreme-heat bias; `+2,520 MW` 2026 peak overshoot) to the Alternatives box.
   - Change `49.73%` in Valid Route 4 to **`49.71%`**.
   - Clarify Combine shortcuts: `+17.40%` omits `(OP)` status filtering, `420 MW` retirement, BTF deductions, and queue discounting (`+14.56%` omitting BTF & queue alone on `OP - 420`); `+51.28%` substitutes midday solar and midday wind (`7,524.9 MW`) plus 100% batteries (`+53.56%` keeping evening wind); verify Wrong Approach 1 (`+96.59% / -75.46 GW` vs `+96.67% / -75.53 GW`).
   - Replace the internal-audit-style sentence `"All twelve cross-step methodological rebuilds stay tightly within +0.90% to +5.04% PRM and 8.60 to 12.80 GW shortfall"` with plain domain sensitivity prose stating the verified ERCO-only single-step range (`+1.35% to +5.89%` PRM and `7.76 to 12.48 GW` shortfall).
