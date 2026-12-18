# Holistic Audit v6 Report: ag_task14

## Audit Manifest & Provenance
- **Task:** `ag_task14`
- **Mode:** `holistic` (single-response mode: Run 1 evaluated; Run 2 omitted per v6 No-output rule)
- **Workspace:** `/tmp/holistic-ag_task14-holistic-bbh_bt5s`
- **MD5 Checksums (`manifest.json`):**
  - `prompt.txt`: `938a2327b8c8b65c2c14622f7d6e597d` (Note: `prompt_rewritten: false` in `pipeline.json`; confirm `prompt.txt` matches the uploaded prompt)
  - `target.zip`: `c6868ed5359a5ffce753f15194115b8a`
  - `submission.md`: `01eea9f01f861f0bb1874f8194cfe419`
  - `runs/v15_run1.md`: `ca422dc8940ba3ff9e68b0113151d9cf` (14,569 chars; 0 attached files, graded from final response alone)
  - `run2`: `null` (no output)

---

## Verdict & Score
- **verdict:** `failed`
- **score:** `1`
- **failed_checks:**
  - `alternative claim false when computed (alternatives box claims paired cross-step valid routes stay in 805.38 to 857.16 MW and all require 900 MW, whereas pairing Arps b = 0.10 with 36-hour or mild-weather-only 2SLS yields 793.33 to 798.74 MW and calls for 800 MW)`
  - `decision not robust: cross-step margin crosses 800 MW threshold and unstated Step 3 upstream spill convention moves Waikato output outside band and crosses 900 MW threshold`
  - `too easy (provisional, thin evidence on one usable run): Run 1 scored 0.60 on the provisional rubric admitting unpinned alternatives`

## summary
- correctness: failed
- determinism: not_pinned
- gate: Run 1 0.60, Run 2 n/a, mean 0.60, failed (0.50 or above; provisional until task is fixed, rests on one usable run)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: failed

---

## Step 0: Pre-flight
- **Answer present:** Passed. Final recommendation, supplementary questions, labelled step-by-step solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and alternatives box are all present with computed figures.
- **Inputs belong to this task:** Passed. All 16 shipped files match the North Island Security of Supply Council (NISSC) Winter 2028/29 adequacy filing (`ni_winter2028_adequacy_tor.pdf`, `ni_system_reliability_plan_2028.json`, `waikato_consent_rules.xml`, operational gas/GXP/HVDC/NOAA/Waikato datasets, plus the 3 explicitly excluded retail/EV/PV feeds). No giveaways were found in any input file.

---

## figures_checked
- **Main recommendation (600 MW compliance & minimum 100 MW peaking block):** Our value `600 MW fails; procure 900 MW` (under author baseline assumptions) | Author value `600 MW fails; procure 900 MW` | **agree** on baseline, **disagree on robustness** (paired valid routes give `800 MW` and unpinned no-spill + 60h gives `1,000 MW`; changes recommendation in Part B).
- **Committed base firm supply before peaking:** Our value `4,107.07 MW` (`833.88 + 808.19 + 1,705.0 + 760.0`) | Author value `4,107.07 MW` | **agree**.
- **Unexpanded LOLE_U90 (0 MW peaking):** Our value `23.9820 days/year` | Author value `23.9764 days/year` | **agree** (0.02% rounding/model-spec difference, does not change recommendation).
- **Budgeted 600 MW LOLE_U90 and expected LOLE:** Our value `0.9036 days/year` (expected `0.7625`) | Author value `0.9041 days/year` (expected `0.7629`) | **agree**.
- **Continuous breakeven peaking capacity X* (LOLE_U90 = 0.10):** Our value `831.96 MW` (`LOLE_U90(800) = 0.1425`, `LOLE_U90(900) = 0.0436`) | Author value `832.05 MW` (`0.1427`, `0.0436`) | **agree** on author baseline (note 2028 calendar without month FE gives `840.61 MW`, still 900 MW).
- **Normal & Bootstrap U90 checks (seed 20280915, 4,000 draws):** Our value Normal `831.32 MW / 0.8993`, Bootstrap `832.08 MW / 0.9002` | Author value Normal `831.41 MW / 0.8997`, Bootstrap `832.17 MW / 0.9006` | **agree**.
- **Step 1a: Projected July 2028 Taranaki wellhead supply (+ Kupe South-9 16.0 TJ/d):** Our value `256.35 TJ/day` (all clean months log-linear OLS; July-only gives `254.24 TJ/day`, Arps free-b gives `257.59 TJ/day`) | Author value `256.35 TJ/day` | **agree**.
- **Step 1b: Net power-sector cold-snap gas (wellhead + Ahuroa 5-day drawdown - weekday citygate at HDD16 = 9.50):** Our value `117.83 TJ/day` (`256.35 + 36.47 - 174.99` using sequential 5-day Weymouth mean; constant end-of-day-5 Weymouth rate gives `35.92 TJ/day` -> `117.28 TJ/day`, both defensible) | Author value `117.83 TJ/day` | **agree**.
- **Step 1c: Deliverable gas-thermal plus verified diesel capacity:** Our value `833.88 MW` (`400.0 HLY-U5 + 278.88 SPL-CC + 155.0 WHI diesel`; `830.75 MW` under constant end-of-day-5 Weymouth, `826.11 MW` under Run 1's July-only + linear UGS + weekday citygate) | Author value `833.88 MW` | **agree**.
- **Step 2a: Sustained-scarcity industrial curtailment slope (48h excess > NZD 150/MWh, HVDC maint 2SLS):** Our value `-0.7524 to -0.7541 MW/(NZD/MWh)` (`F = 252.0 to 252.2`) | Author value `-0.7529 MW/(NZD/MWh)` (`F = 252.0`) | **agree**.
- **Step 2b: Mean 2024/2026 dry-winter cold-snap curtailment (HDD16 >= 6.5):** Our value `376.87 MW` | Author value `376.88 MW` | **agree**.
- **Step 2c: Winter 2028/29 P90 unsuppressed native evening-peak demand (31 NOAA winters):** Our value `4,828.85 to 4,829.13 MW` | Author value `4,829.10 MW` | **agree**.
- **Step 3a: Dry-year Lake Taupo gravity-sluice max discharge at 356.05 m:** Our value `152.77 m3/s` (full-open `Q = c*(H - H0)^1.5`; all-valid gate*weir gives `152.98 m3/s`) | Author value `152.77 m3/s` | **agree**.
- **Step 3b: Reach transit lag & head-weighted 8-station tailwater head loss at 80% max flow:** Our value `13 hours` (`[1,2,2,2,1,1,2,2]`) and `13.0302%` | Author value `13 hours` and `13.03%` | **agree**.
- **Step 3c: Sustained 5-day dry-winter Waikato cascade evening-peak capability:** Our value `771.25 to 771.70 MW` (exact 13-hour lags, zero upstream dry-winter spill or KPO-only spill) and `786.27 MW` (off-peak-only spill), vs `808.19 MW` (10-segment periodic LP with unbounded upstream spill at all 8 stations and tailwater depending only on turbine flow) | Author value `808.19 MW` | **disagree (both defensible; carried to Part B)**. Author's `808.19 MW` reproduces only when allowing unbounded peak-hour upstream spillway releases (`552 m3/s` spilled at WKM while running turbines at `365 m3/s`, `244 m3/s` at WPA while running at `360 m3/s`, `722 m3/s` at ARI) with no tailwater head-loss impact from spilled water; standard dry-winter zero-upstream-spill dispatch gives `771.25 to 771.70 MW` (outside author's `793.3 to 827.7 MW` band, and crosses `900 MW` to `1,000 MW` when paired with 60h IV).
- **Alternatives Box cross-step valid-route claim:** Our value `793.33 to 861.84 MW` across the author's own listed valid routes (`Arps b = 0.10` + `36h IV` = `793.33 to 793.59 MW -> 800 MW`; `Arps b = 0.10` + `Mild-only IV` = `798.48 to 798.74 MW -> 800 MW`) | Author claim `805.38 to 857.16 MW across paired cross-step valid routes, all requiring 900 MW` | **disagree (author error; false claim when computed, flips the recommendation from 900 MW to 800 MW)**.
- **Other shortcut & wrong-approach claims:** All reproduced closely: nameplate thermal `1,480.0 MW`, 2026 clean avg + 65 UGS `1,426.90 MW`, low-inventory UGS tests `39.54 to 45.66 TJ/d`, raw weather OLS `4,519.16 MW` (author `4,519.35`), spot OLS `-0.0488` (`-0.0486`), forced-trip 2SLS `-0.0297 / 4,530.21 MW` (`-0.0237 / 4,530.48`), mild-weather HVDC check `-180.5 MW obs / -5.9 MW trip / -186.7 MW 48h`, price<=200 filter `4,609.1 MW` (`4,608.2`), Wrong Approach 1 `U90(600)=0.0000 / X*=-298.1 MW` (`0.0000 / -298.1`), Wrong Approach 2 `U90(600)=0.0013 / X*=314.2 MW` (`0.0012 / 313.0`), empirical hydro P75 `849.29 MW` / P95 `853.41 MW`, static-spec gross-head LP `1,063.79 MW`, non-periodic hydro `802.47 MW` (`init=0.5`, wrap), 16-seg LP `808.45 MW`.

---

## alternatives_table
| Alternative | Source | Computed Figure & Call | Pin (quoted) or NO PIN FOUND | Convention Class |
|---|---|---|---|---|
| Step 1: Arps hyperbolic decline (`b = 0.10`) alone | Box valid route #1 | `260.41 TJ/d`, `121.89 TJ/d`, `856.87 MW`; `X* = 808.97 MW` -> `900 MW` | Valid route (reaches 900 MW alone, leaves only 9.0 MW margin to 800 MW) | unstated (decline family) |
| Step 1 + Step 2 paired valid routes: `Arps b = 0.10` + `36h rolling IV` (+ baseline or 16-seg hydro) | Box valid routes #1 + #3 (+ #4) | `856.87 MW` gas, `4,812.2 MW` P90, `808.19–808.45 MW` hydro; `LOLE_U90(800) = 0.0926–0.0929`, `X* = 793.33–793.59 MW` -> **800 MW (FLIPS)** | **NO PIN FOUND** (neither `b = 0` over `b = 0.10` nor 48h over 36h is pinned in prompt or inputs) | unstated |
| Step 1 + Step 2 paired valid routes: `Arps b = 0.10` + `Mild-only 48h IV` | Box valid routes #1 + #3 | `856.87 MW` gas, `4,818.0 MW` P90; `LOLE_U90(800) = 0.0986`, `X* = 798.74 MW` -> **800 MW (FLIPS)** | **NO PIN FOUND** | unstated |
| Step 1: Arps hyperbolic decline (`b = 0.20`) alone | Choice point (model family) | `264.05 TJ/d`, `877.51 MW`; `X* = 788.34 MW` -> **800 MW (FLIPS)** (RMSE `1.85` vs `1.76` for exp) | **NO PIN FOUND** (no selection criterion in ToR; fit difference is tiny) | unstated |
| Step 1: July-only log-linear decline + linear UGS (`const_end5`) + weekday citygate | Run 1 | `254.24 TJ/d`, `116.46 TJ/d`, `826.11 MW`; `X* = 839.73 MW` -> `900 MW` | **NO PIN FOUND** for Step 1 band (`254.24 TJ/d` and `826.11 MW` sit just below author's `254.6` / `827.4` bands; same 900 MW call alone) | unstated (all months vs July-only; Weymouth vs linear UGS) |
| Step 1: Weymouth `const_end5` (`35.92 TJ/d`) / Quad / Power / LocalLin UGS / Huber CG | Box valid route #2 + choice point | `830.75 to 838.34 MW`; `X* = 827.5 to 835.1 MW` -> `900 MW` | Valid routes (all inside band and reach 900 MW) | n/a |
| Step 1: Apply `historical_eford` before gas allocation (vs after) | Choice point (unit derating) | Before: `828.77 MW` (`X* = 837.07 -> 900 MW`); After: `799.0 MW` (`X* = 866.84 -> 900 MW`) | ToR Sec 2.1 pins `"Net available gas energy converts to electric MW at each unit's filed heat rate (GJ/MWh) in ascending heat-rate order"` (no EFOR deduction); same 900 MW call | stated |
| Step 2: 36h / 60h / 24h / 72h / Spot HVDC IV / Mild-only 48h IV alone | Box valid route #3 + choice point | Slopes `-0.651 to -0.905`, P90 `4,798.8 to 4,884.9 MW`; `X* = 805.06 to 884.03 MW` -> `900 MW` alone | Valid routes alone (reach 900 MW alone, but `36h`, `24h`, `Mild-only`, `Spot HVDC` flip to 800 MW when paired with `Arps b = 0.10`) | unstated (rolling window length) |
| Step 2: 2028 calendar weekday alignment without month FE | Run 1 / choice point | `P90 = 4,828.65 MW`; `X* = 840.61 MW` -> `900 MW` | Valid route alone (shifts `X*` by `+8.6 MW`, keeps 900 MW alone) | unstated (calendar alignment) |
| Step 2: Price-cutoff filtering `price <= 150` (Run 1) or `price <= 200` (Box wrong #2) | Run 1 & Box wrong approach #2 | `price <= 150`: `P90 = 4,571.77 MW`, `X* = 608.1 MW` (`637.0 MW` with Run 1 supply) -> `700 MW`; `price <= 200`: `4,609.1 MW` | **PINNED (Ruled out):** ToR Sec 2.2 requires `"reconstituting temporary industrial load reductions taken during elevated wholesale price episodes"`; data collider check on normal-supply days (`si_scarc==0 & no maint`, n=588) shows `spot > 150` carries `+77.16 MW` higher load (`t = 9.33`), proving severe collider truncation bias (standard econometric error) | stated & forced |
| Step 2: Raw Weather-FE OLS or hourly forced-trip 2SLS (`F = 135–140`) | Box wrong approach #1 + notes | Raw OLS `4,519.2 MW` -> `600 MW`; trip 2SLS `-0.030 / 4,530.2 MW` -> `600 MW` | **PINNED (Ruled out):** Mild-weather (`HDD16 <= 5.5`) HVDC maintenance check shows `-180.5 MW` observed drop (`-66.3 MW AKL_STH, -59.1 MW BOP_IND, -53.2 MW WAI_STH`) vs `-5.9 MW` predicted by forced-trip 2SLS | forced (data check) |
| Step 3: Zero upstream dry-winter spill (`allow_spill = False` or KPO-only spill or `q_turb + spill <= q_max`, with exact 13h lags) | You + Run 1 (`771.99 MW` unlagged) | `771.25 to 771.70 MW` (unlagged `771.99 MW`); alone `X* = 868.90 MW -> 900 MW`, paired with `60h IV` + `2028 cal` or `Run 1 Gas`: **`X* = 900.84 to 910.89 MW -> 1,000 MW (FLIPS)`** | **NO PIN FOUND** (`waikato_station_specs.xlsx` lists no spillways; `waikato_consent_rules.xml` mentions `(turbine plus spill)` only under `<KarapiroMinimumFlow>`; dry telemetry shows no upstream bypass spilling; moves Step 3 figure outside author's `793.3–827.7 MW` band and flips to 1,000 MW in cross-step combos) | unstated (upstream spillway rule) |
| Step 3: Off-peak-only spill (forbidding peak-hour spill atop running turbines) | You (hydraulic consistency) | `786.27 MW`; alone `X* = 853.88 MW -> 900 MW` | **NO PIN FOUND** (moves Step 3 figure outside author's `793.3–827.7 MW` band) | unstated |
| Step 3: Quadratic / local-linear Taupo weir, non-periodic 5-day (`init = 0.5`), 16-seg LP | Box valid route #4 | `796.91 to 808.45 MW`; `X* = 831.7 to 843.2 MW` -> `900 MW` | Valid routes (all reach 900 MW; note `init = free` non-periodic gives `816.87 MW`) | n/a |
| Step 3: No-lag unbounded spill (`lags = 0`), empirical P95 (`853.4 MW`), no-tailwater LP (`973.6 MW`), static-spec LP (`1,063.8 MW`) | Box wrong approach #1 & #2 + notes | `836.8 MW` (`X*=803.2`), `853.4 MW` (`786.7->800`), `973.6 MW` (`666.6->700`), `1,063.8 MW` (`576.4->600`) | **PINNED (Ruled out):** Telemetry first-differenced cross-correlations (`r = 0.37–0.72`) establish exact 13h lags; telemetry quadratic tailwater (`13.03%`) and full-open dry-autumn sluice (`152.77 m3/s`) directly refute empirical wet P95 and gross-head static LP per ToR Sec 2.3 | stated & forced |
| Combine: Normal approximation & 4,000-draw bootstrap (`seed 20280915`, `42`, `77777`) | Box valid route #5 | Normal `831.32 MW`, Bootstrap `831.31–832.08 MW` -> `900 MW` | Valid routes (all reach 900 MW) | n/a |

**Alternatives box status:** Filled (`5` valid routes, `2` tempting wrong approaches), **missing** the Step 3 zero-upstream-spill alternative (which Run 1 used and which flips to 1,000 MW with 60h IV) and **erroneously claiming** paired cross-step valid routes stay in `805.38 to 857.16 MW` and all require `900 MW` (when pairing Valid Route #1 + #3 yields `793.33 to 798.74 MW` -> `800 MW`).

---

## prompt_instructions
1. `"Does the budgeted 600 MW peaking program keep New Zealand's North Island grid within the 0.10 days per year Winter 2028/29 loss-of-load expectation bound across its 90 percent uncertainty interval?"` -> A literal solver computes Winter 2028/29 `LOLE_U90` at `600 MW` using the ToR/plan JSON definitions and tests `<= 0.10`. Author matches literally (`0.9041 > 0.10`, fails).
2. `"Specify the minimum firm peaking capacity in 100 MW increments needed to clear that bar."` -> A literal solver solves `LOLE_U90(X*) = 0.10` and rounds up via `ceil(X*/100) * 100`. Author matches literally (`832.05 MW -> 900 MW`).
3. `"Deliver a repeatable Python script, an Excel workbook, and a PowerPoint brief for the North Island Security of Supply Council so planners can audit the filing and approve the final procurement volume."` -> A literal solver produces `.py`, `.xlsx`, and `.pptx` deliverables. Author matches literally.
- **Note on ToR/Supplementary alignment (non-blocking wording issue):** Neither the prompt nor the ToR asks for the specific summary diagnostics in Supplementary Questions 2b (`mean 2024/2026 HDD16 >= 6.5 curtailment`) or 3b (`head-weighted 8-station tailwater loss at 80% max flow`), so those specific diagnostic evaluation points are not graded in the rubric.

---

## margin
- **Deciding figure:** Continuous incremental firm peaking requirement `X* = 832.05 MW` (reproduced `831.96 MW`), compared against the **800 MW** lower block boundary (`LOLE_U90(800 MW) <= 0.10`) and **900 MW** upper block boundary (`LOLE_U90(900 MW) <= 0.10`).
- **Range across defensible variants:**
  - Across the author's own listed valid routes alone: **`793.33 to 861.84 MW`** (low end `Arps b = 0.10` + `36h IV` + `16-seg LP` gives `793.33 MW`, `LOLE_U90(800 MW) = 0.0926 <= 0.10` -> **800 MW**; `Arps b = 0.10` + `Mild-only IV` gives `798.74 MW` -> **800 MW**).
  - Across all defensible alternatives including `Arps b = 0.20` and Step 3 zero-upstream-spill (`771.25 MW`): **`788.34 to 910.89 MW`** (crossing **below 800 MW** to `800 MW` on the low side and **above 900 MW** to `1,000 MW` on the high side).
- **Verdict:** **`crosses (fail)`**.

---

## reproducibility
- **`seed stated`** (`4,000`-draw 31-year block bootstrap, `seed = 20280915`). Verified at two additional seeds (`42` and `77777`): `U90(600)` ranges `0.8991 to 0.9004` and `X*` ranges `831.31 to 832.08 MW`, preserving the `900 MW` call across all seeds.

---

## result_map
- **R1:** Coupled Taranaki gas-to-power winter fuel deliverability closure (July 2028 field decline + Kupe South-9 + Ahuroa 5-day storage drawdown - weekday citygate at HDD16 = 9.50 -> ascending heat-rate thermal + diesel MW) | Author label: `Independent step 1` | hard: `yes` | depends_on: `none` | share of weight: `25%`
- **R2:** Sustained-scarcity industrial curtailment reconstitution and 31-year NOAA Winter 2028/29 native peak demand projection (HVDC maintenance 2SLS curtailment slope + linear restoration + 31-winter replay) | Author label: `Independent step 2` | hard: `yes` | depends_on: `none` | share of weight: `25%`
- **R3:** Dry-winter Waikato 8-station cascade hydraulic conservation dispatch (Lake Taupo dry-year weir calibration + reach lags + quadratic tailwater backwater + 5-day headpond/consent dispatch) | Author label: `Independent step 3` | hard: `yes` | depends_on: `none` | share of weight: `25%`

**Pair tests:**
- **R1 vs R2:** A solver can fit Taranaki decline, Ahuroa 5-day drawdown, and weekday citygate OLS accurately (R1 right: ~834 MW) while failing to instrument sustained scarcity and instead filtering `price <= 150` (R2 wrong: ~4,572 MW) — Run 1 literally did this; conversely, a solver can recover HVDC 2SLS demand reconstitution (R2 right) while using 65 TJ/d nameplate UGS (R1 wrong: 995.6 MW).
- **R1 vs R3:** A solver can close Taranaki gas deliverability (R1 right) while taking empirical wet-winter P95 hydro or omitting tailwater head loss (R3 wrong: 853–974 MW); conversely, a solver can solve dry-year Taupo sluice + tailwater cascade dispatch (R3 right) while taking 2026 average gas (R1 wrong: 1,427 MW).
- **R2 vs R3:** A solver can calibrate Taupo sluice, quadratic tailwater, and 5-day cascade conservation (R3 right) while using collider-truncated `price <= 150` demand filtering (R2 wrong) — Run 1 literally did this under zero upstream spill; conversely, a solver can reconstitute native demand via HVDC 2SLS (R2 right) while running an uncalibrated gross-head hydro LP (R3 wrong: 1,064 MW).

**Counts & structure:**
- **Independent steps:** `3` independent steps, **`3` hard** (each single-step shortcut flips the call: R1 nameplate/2026-avg/UGS-nameplate -> `200/300/700 MW`; R2 raw OLS/trip-2SLS/price<=150 -> `600/600/700 MW`; R3 static LP/gross-head/empirical-P95 -> `600/700/800 MW`).
- **One main recommendation:** `yes` (whether budgeted 600 MW complies and minimum 100 MW firm peaking increment needed).
- **One-insight sentence:** `"Instrument 48-hour rolling excess wholesale price above NZD 150/MWh with scheduled multi-day Cook Strait HVDC maintenance outages to reconstitute industrial load curtailment before projecting 31-year NOAA Winter 2028/29 native peak demand."` Share behind it: `25%` (R2, plus `15%` recommendation = `40%` total; telling the solver this still leaves R1's 25% gas closure and R3's 25% Waikato hydraulic dispatch requiring full independent analysis).

---

## insight_type
- **`none`** (all three independent steps pass the shortcut, pair, and one-insight tests; no planted defect, rule application, shallow hidden factor, single-reading semantics, or replay decides the task).

---

## fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25, R2: 25, R3: 25 |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes (provisional bands also admit unpinned Part B readings) |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.00% (Item 5: 4,684 to 4,974 MW around 4,829.10 MW, -3.005% / +3.001%) |
| Linked bands agree by arithmetic | yes (verified: Item 2 [248.6, 264.1] -> Item 3 [786, 884]; Item 6 [148.1, 160.9] -> Item 7 [765, 833]; Item 4 [-0.93, -0.63] -> Item 5 [4,684, 4,974]) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes (unasked 80%-flow tailwater % and 2024/2026 subset mean are excluded) |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 method points) |
| Location of each criterion follows the prompt | yes (direct prompt questions graded in response or deliverable; deliverables graded as IF) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

---

## run_scores
- **Run 1 score:** `0.60` (`60 / 100`)
- **Run 2 score:** `n/a` (no output; left out of gate average per v6 No-output rule)
- **Mean of usable runs:** `0.60` (**fails < 0.50 gate**; provisional until Part A and Part B fixes are made; **gate rests on one run (thin evidence)**)
- **Usable runs:** `1`
- **Instruction-following points assumed:** `10` (10 items at 1 point each: repeatable Python script, Excel workbook, PowerPoint brief, exclusion of 3 out-of-scope feeds, exclusion of `SENSOR_FREEZE`/`SCADA_MAINT`, reporting continuous and 100 MW block capacity, 31-winter 153-day exact 12-state + sigma 65 MW analytical LOLP, 90% UCB with bootstrap/normal check, filed non-gas baselines & exclusion of Taranaki Deep-2, Karapiro 152 m3/s floor & 85% morning hydro duty)
- **Gate shape:** Weight neither run earned: `40` (Items 1, 4, 5); weight Run 1 earned: `60` (Items 2, 3, 6, 7, plus 10 IF); highest run score: `0.60`. Notice Run 1 passed all of Step 1 (`25/25`) and all of Step 3 (`25/25` under the unpinned no-spill band), failing only Step 2 (`0/25`) and the Final Recommendation (`0/15`).
- **Criteria graded from files:** `none` (Run 1's deliverable files were not provided; graded from its final response alone, with all direct prompt content criteria set to location `either` and deliverables treated as assumed IF).
- **Run 1 first-break label:** `method_shortcut` | Evidence: Run 1 stated `"From OK evening records I removed records priced above NZD 150/MWh before taking each day's maximum; 1,258 hourly records passed, representing 374 of 918 winter days"` and `"HVDC operating history was not used"`, inducing severe collider truncation (`P90 = 4,571.77 MW` vs `4,829.10 MW`) and landing at `X* = 637.01 MW -> 700 MW`. | Noticed deciding issue: `no`.

---

## lost_points
### Run 1 (lost 40 points: Items 1, 4, 5)
- **Item 1 (15 pts, REC):** Recommended `"PROCURE 700 MW OF FIRM PEAKING CAPACITY"` (`X* = 637.005 MW`, final response sections 1–2), failing the committed 900 MW call and even the wide provisional `[800, 1,000] MW` acceptance set.
- **Item 4 (10 pts, R2):** Did not estimate sustained-scarcity industrial curtailment response or reconstitute elevated-price episodes; instead dropped hourly records priced above NZD 150/MWh (final response section 3, Step 2).
- **Item 5 (15 pts, R2):** Did not state a compliant 31-year Winter 2028/29 P90 unsuppressed native peak demand; its filtered `price <= 150` regression yields `P90 = 4,571.77 MW` (max `4,730.934 MW` in 2011, final response section 3), well below the `4,684 to 4,974 MW` band.

---

## must_fix
1. **(blocking) Pin the Step 3 Waikato spillway physics and remove unphysical peak-hour bypass spilling:** Clarify in `ni_winter2028_adequacy_tor.pdf` Section 2.3 and `waikato_station_specs.xlsx` whether upstream stations may spill below full headpond during a dry-winter sequence (standard dry-winter practice is zero upstream turbine-bypass spill, or spill only at Karapiro for the 152 m3/s consent, giving `771.25 to 771.70 MW`). Do not rely on unstated unbounded spillway releases (`552 m3/s` at WKM during evening peak atop `365 m3/s` turbine flow) with zero tailwater penalty.
2. **(blocking) Widen the margin of continuous required peaking capacity `X*` inside one 100 MW procurement block so no cross-step valid route crosses 800 MW or 900 MW:** Currently `X* = 832.05 MW` sits only 32 MW above 800 MW, and pairing `Arps b = 0.10` with `36h` or `Mild-only` 2SLS drops `X*` to `793.33–798.74 MW` (`800 MW`), while zero-upstream-spill hydro + `60h IV` pushes `X*` to `900.84–910.89 MW` (`1,000 MW`). Note that switching Step 3 to physically realistic zero-upstream-spill dispatch (`771.7 MW`) moves baseline `X*` to `868.5 MW`, safely above 800 MW, and calibrating non-gas firm baseload or demand growth slightly so baseline `X*` sits near `850 MW` (with all cross-step valid routes in roughly `815 to 885 MW`) will make the `900 MW` call rock-solid on both sides.
3. **(blocking) Correct the false cross-step claim in the Alternatives box:** Replace `"805.38 to 857.16 MW across paired cross-step valid routes, all requiring 900 MW"` with the true full cross-step Cartesian range across every listed valid route after fixing items 1 and 2, and add the Step 3 spill convention and Run 1's July-only/linear-UGS Step 1 route to the alternatives box.
4. **(blocking) Strengthen at least one of Step 1 or Step 3 so two independent steps genuinely stump strong models (getting the mean score below 0.50):** Run 1 cracked all of Step 1 (`25/25`) and solved Step 3's Taupo weir, quadratic tailwater, and convex cascade dispatch (`25/25` under zero upstream spill, where omitting the 13-hour transit lags changed output by only `0.29 MW`), yielding a provisional score of `0.60`. To ensure a second step genuinely stumps without adding planted defects or single-insight catches, redesign Step 3 so the 13-hour reach transit lag genuinely constrains peak delivery even with zero upstream spill (e.g., via realistic non-uniform diurnal inflows, tighter headpond operating rules, or explicit ramp/lag coupling) or deepen Step 1's reservoir/deliverability physics beyond simple per-field log-linear OLS + linear UGS.
5. **(required, not blocking) Align Supplementary Questions with prompt asks:** Either ask for the 80%-flow tailwater loss diagnostic (`13.03%`) and 2024/2026 `HDD16 >= 6.5` mean curtailment (`376.88 MW`) in the prompt/ToR or remove those arbitrary evaluation points from the graded supplementary answers.
6. **(required, not blocking) Record `prompt_rewritten` status and verify Run 1/Run 2 deliverables:** Confirm `prompt.txt` is the final uploaded prompt and save both model runs with their deliverable files when re-running after fixes.

---

## improve
1. Pin whether the 31-year weather replay maps each historical date's weekday/weekend flag onto the 2028 calendar (`wknd_2028`, `X*` +1.7 to +8.6 MW) or retains historical day-of-week (`hist_wknd`) in `ni_winter2028_adequacy_tor.pdf` Section 2.2 so minor calendar-alignment spread is eliminated.
2. Specify in `ni_winter2028_adequacy_tor.pdf` Section 2.1 whether Ahuroa 5-day drawdown is evaluated as the 5-day mean sequential withdrawal (`36.47 TJ/d`) or constant end-of-day-5 sustainable rate (`35.92 TJ/d`), and clarify in `ni_system_reliability_plan_2028.json` that `TAVG` missing values fall back to `(TMAX + TMIN) / 2`.
3. Verify the Step 1 power-law UGS alternative figure (`835.67 MW` stated vs `837.72–838.02 MW` computed on `working_gas_pj`) so every single sensitivity row matches to 0.1 MW.

---

## reasoning
All baseline figures in Steps 1, 2, 3, and Combine reproduce from the 16 shipped files under the author's stated methods, and the three-step architecture is genuinely independent and free of giveaways, single-insight collapse, or rule-application defects. However, the audit fails on three grounds. In Part A, the alternatives box explicitly claims that paired cross-step valid routes stay in `805.38 to 857.16 MW` and all require `900 MW`, which is false when computed: pairing the author's own Valid Route #1 (`Arps b = 0.10`, `856.87 MW`) with Valid Route #3 (`36-hour rolling IV`, `4,812.2 MW` P90, or `mild-weather-only 2SLS`, `4,818.0 MW` P90) drops continuous required capacity to `793.33–798.74 MW` (`LOLE_U90(800 MW) = 0.0926–0.0986 <= 0.10`), flipping the call to `800 MW`. In Part B, determinism is `not_pinned` both because that unpinned cross-step combination crosses the `800 MW` threshold and because Step 3's `808.19 MW` relies on unstated unbounded peak-hour upstream spillway releases (`552 m3/s` at Whakamaru atop `365 m3/s` turbine flow) with zero tailwater penalty; standard dry-winter zero-upstream-spill dispatch yields `771.25–771.70 MW` (matching Run 1's `771.99 MW`), falling well outside the author's Step 3 band (`793.3–827.7 MW`) and crossing `900 MW` (`900.84–910.89 MW -> 1,000 MW`) when paired with `60-hour IV`. In Part C, the gate is provisional until Parts A and B are fixed and rests on one usable run (Run 2 omitted per v6 No-output rule): admitting the unpinned alternatives into the frozen rubric gives Run 1 a score of `0.60` (`>= 0.50`, fail), because Run 1 completely solved Step 1 (`25/25`) and matched the lagged no-spill Step 3 optimum within `0.29 MW` (`25/25`), losing points only on Step 2 (`0/25`, collider-truncated `price <= 150` filter) and the Final Recommendation (`0/15`, calling `700 MW`).

---

## feedback
Your three-pillar architecture for North Island Winter 2028/29 adequacy is well grounded in power-system physics, and the sustained-scarcity industrial curtailment problem genuinely stumped Run 1 into a 257 MW demand underestimate.

However, your task fails three checks. First, your alternatives box claims paired cross-step valid routes stay within 805.38 to 857.16 MW and all require 900 MW, yet pairing your Arps b = 0.10 gas route (856.87 MW) with your 36-hour window (4,812.50 MW P90) or mild-weather 2SLS (4,818.22 MW P90) gives 793.33 to 798.74 MW (LOLE_U90 at 800 MW = 0.0926 to 0.0986), flipping the call to 800 MW. Second, your 808.19 MW Waikato figure relies on unstated unbounded peak-hour upstream spilling (552 m3/s spilled at Whakamaru atop 365 m3/s turbine flow with no tailwater penalty), whereas zero upstream dry-winter spill yields 771.25 to 771.70 MW (matching Run 1's 771.99 MW) and reaches 900.84 to 910.89 MW (1,000 MW) with 60-hour IV. Third, Run 1 scored 60% provisionally by solving both Taranaki gas and no-spill Waikato hydro.

Pin the Waikato spill rules, center continuous peaking need safely inside one 100 MW block, fix the cross-step claim, and strengthen Step 1 or Step 3 so a second step stumps. For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends rejecting the budgeted 600 MW program and procuring 900 MW firm peaking (also accepting 800 or 1,000 MW, not 600 or 700 MW). | 15 | Rec | Fail | n/a |
| 2 | Reports projected July 2028 Taranaki peak-day wellhead supply including approved Kupe South-9 between 248.6 and 264.1 TJ/day. | 10 | 1 | Pass | n/a |
| 3 | Reports physically fuel-deliverable Winter 2028/29 gas-thermal plus verified backup diesel capacity between 786 and 884 MW. | 15 | 1 | Pass | n/a |
| 4 | Identifies sustained-scarcity industrial curtailment response slope between -0.93 and -0.63 MW per NZD/MWh (or equivalent curtailment restoration matching the mild-weather HVDC drop). | 10 | 2 | Fail | n/a |
| 5 | Projects 31-year NOAA Winter 2028/29 P90 unsuppressed native evening-peak demand between 4,684 and 4,974 MW. | 15 | 2 | Fail | n/a |
| 6 | Reports dry-year Lake Taupo gravity-sluice maximum discharge at 356.05 m between 148.1 and 160.9 m3/s. | 10 | 3 | Pass | n/a |
| 7 | Reports sustained 5-day dry-winter Waikato cascade evening-peak capability between 765 and 833 MW (provisional band admitting zero upstream spill). | 15 | 3 | Pass | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.60 | n/a |

Stumped both runs: items 1, 4, 5 (Rec, step 2; single usable run).
Both runs got right: items 2, 3, 6, 7, IF (step 1, step 3; single usable run).
Steps no run missed: step 1 and step 3 (under provisional unpinned spill band), so neither is currently stumping.
