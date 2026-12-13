# Holistic Audit v6 — Determinism Report (`ag_task13`, Pass 3 Verification)

- **Workspace**: `/tmp/holistic-ag_task13-determinism-6pi17vvb` (`holistic.py ag_task13 --mode determinism`)
- **Audit instructions**: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (Step 0, Part A, Part B) + Gates A–E (`guidelines/determinism_judge_system_prompt.md`)
- **Manifest MD5s**:
  - `prompt.txt`: `3eefd8fe417e28cabc8697a436e5fcd2` *(unchanged from Pass 2)*
  - `target.zip`: `e8950f4f896a5a9c3f62cd5088fbf425` *(unchanged from Pass 2)*
  - `submission.md`: `bd67f744e6d797dcac4bd92fa43d3790` *(updated from `e0e059ce5d2b7e9f55a4ccdb5610fbd1`)*
  - Input files in workspace: `12` (`answer_fields`: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths`; `left_out_of_the_audit`: `tags`)

---

## Executive Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct` (every headline estimate, valuation curve figure, diagnostic statistic, counterfactual, valid route, and wrong approach in the updated `submission.md` reproduces to reported precision from the shipped workspace files)
- **figures_checked**: `56` (all deciding figures, Supplementary Question items and bands, Step-by-Step diagnostics, Combine counterfactuals, 7 Valid Routes, and 2 Wrong Approaches verified in code via `python3 -I`)
- **mismatches**: `0`
- **decision_reproduces**: `yes` (`T100` — peak expected net annual contract value `CAD 76.10M`, `+CAD 5.88M` over `T080` `CAD 70.21M` and `+CAD 9.09M` over `T120` `CAD 67.00M`; `0` flips across a 60-cell joint grid of defensible Step 1 × Step 2 × Step 3 routes)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (all 29 defensible Step 1 / Step 2 / Step 3 valid routes land inside every stated Supplementary Question band and select `T100`; every call-flipping alternative is decisively refuted by a quoted Schedule BV-FFR-2028 rule or quantitative data check)
- **giveaways**: `none` (inputs bit-for-bit identical to Pass 2; `0` giveaways across all 12 files)
- **must_fix**: `[]` (empty — all 7 Pass 2 `must_fix` items verified closed)

---

## Pass 2 → Pass 3 `must_fix` Closure Verification

| # | Pass 2 `must_fix` Item | Pass 3 Verification in Code & Workspace | Status |
|---|---|---|---|
| 1 | Remove unasked internal items `2a` (`0.4417`) and `3a` (`22.74`); replace with Schedule BV-FFR-2028 Sec 2 estimands; add Bank C; clarify golden filenames are illustrative | `2a`/`3a` removed from Supplementary Questions (retained as Step-by-Step diagnostics). Replaced with Schedule Sec 2.1 Bank C (`25.18 MW`, `24.30–26.06`), Sec 2.2 Moderate-Wind (`156.4`, `150.9–161.9`) & High-Wind (`124.5`, `120.1–128.8`), and Sec 2.3 `E_trip(T080)` (`40,893`, `39,400–42,400`). Illustrative filename disclaimer added. | **CLOSED** |
| 2 | Widen `E_trip(T100)` (`58,500–65,500`) and `E_trip(T120)` (`79,500–93,500`) bands and add Power-law Poisson to Valid Routes | Bands updated to `58,500–65,500` and `79,500–93,500`. Power-law Poisson (`40,278 / 58,916 / 80,385`, `T100` at `CAD 80.08M vs T120 CAD 76.36M`) added as Valid Route #7. All 10 tested Step 3 valid routes land inside all three `E_trip` bands while remaining `>11,950 MWh/yr` (T100) and `>18,400 MWh/yr` (T120) above every wrong model. | **CLOSED** |
| 3 | Fix Combine counterfactual misattribution (`70.17 vs 14.45` is inverse OLS `92.20`, not raw `91.54`) | Combine now explicitly attributes `CAD 70.17M vs T100 CAD 14.45M` to pilot-trained inverse OLS (`92.20 MW`) and reports raw face-value (`91.54 MW`) as `CAD 70.14M vs T100 CAD 9.46M`. Both reproduce identically. | **CLOSED** |
| 4 | Fix Step 3 item 2 & Wrong Approach #1 matched `[45, 66] MW` contrast wording | Updated to literal three-bank (`min_bank >= 10 MW`, `4,424` hours) vs one/two-bank (`min_bank < 10 MW`, `777` hours) rates: `52.4 vs 16.7` plant trips/khr. Reproduces identically (`52.44 vs 16.73`). | **CLOSED** |
| 5 | Add scale units to `lam_0` and `b_own` in Step 3 item 4 | Explicitly states `lam_0 = 1.0691 per 10^3 bank-hr`, `b_own = 0.0217 per 10^3 MW-bank-hr`, cross-bank coupling `22.74 per 10^6 MW^2-bank-hr`. Reproduces identically. | **CLOSED** |
| 6 | State `wind_tranche × load_index_z` interaction in Step 2 item 3 | Explicitly states `wind_tranche` intercepts and `wind_tranche x load_index_z` interaction slopes for both OLS and 2SLS; reproduces `-0.0982`, `R² = 0.575`, `-0.7933`, `F = 4,981.2`, `+0.3504`, `-0.4417`, `WH t = 146.0`, `195.4`, `156.4`, `124.5`, and `1,381.7` exactly. | **CLOSED** |
| 7 | Fix Alternatives Box #4, #5, #6 ranges & specify Step 3 own-load spline basis | #4: `1,381.12 to 1,383.26` (demeaned year-FE `1,381.12`, per-tranche `1,382.18`, binary Wald `1,382.56`, 1-step Huber `1,383.26`) — all 4 reproduce to `0.00`. #5: `89,713 to 89,882` (`+L_i^2 = 89,713.0`, `+L_-i = 89,854.5`, `+bank FE = 89,875.0`, `+weather = 89,881.8`) — exact match. #6: `87,936 to 90,327` — exact match. Step 3 item 3 spline (`bA, bB, bC, L_i, L_i^2, max(0, L_i - 30)^2, thd, amb`) reproduces `E_trip(T120) = 34,636.4` (`34,636`), Combine `T120 121.47 vs T100 107.98`, and Wrong Approach #2 `T080 150.52 vs T100 130.45` to the exact decimal. | **CLOSED** |

---

## Step 0, Part A, and Part B Verification Summary

### Step 0: Pre-flight
- **Answer present**: PASS.
- **Inputs belong to this task**: PASS (`bow_valley_scada_historian_etl.py` ran cleanly with exit code 0 and 5/5 staging verification passes).

### Part A: Complete Deciding Figures & Band Coverage Check

| Component / Ask | Schedule Ref | Derived Value | Author Value & Band | All Defensible Routes in Band? |
|---|---|---|---|---|
| Recommended Tier | Sec 1.1, 3.2 | `T100` (100 MW) | `T100` (100 MW) | **YES** (0/60 joint flips) |
| `V(T040..T140)` (CAD M) | Sec 3.1 | `44.06, 59.54, 70.21, 76.10, 67.00, -73.63` | `44.06, 59.54, 70.21, 76.10, 67.00, -73.63` | **YES** (exact match) |
| 1a. Bank A headroom | Sec 2.1 | `47.58 MW` | `47.58 MW` (`45.92–49.25`) | **YES** (`47.32–48.16`, 9/9 routes) |
| 1b. Bank B headroom | Sec 2.1 | `48.42 MW` | `48.42 MW` (`46.73–50.12`) | **YES** (`48.15–49.02`, 9/9 routes) |
| 1c. Bank C headroom | Sec 2.1 | `25.18 MW` | `25.18 MW` (`24.30–26.06`) | **YES** (`25.10–25.18`, 9/9 routes) |
| 1d. Facility `C_eff` | Sec 2.1 | `121.19 MW` | `121.19 MW` (`116.95–125.43`) | **YES** (`120.65–122.36`, 9/9 routes) |
| 2a. 2028 Low-Wind price | Sec 2.2 | `195.42 CAD/MWh` | `195.4` (`188.3–202.6`) | **YES** (`189.69–197.62`, 10/10 routes) |
| 2b. 2028 Moderate-Wind price | Sec 2.2 | `156.40 CAD/MWh` | `156.4` (`150.9–161.9`) | **YES** (`154.04–159.35`, 10/10 routes) |
| 2b. 2028 High-Wind price | Sec 2.2 | `124.46 CAD/MWh` | `124.5` (`120.1–128.8`) | **YES** (`122.08–126.66`, 10/10 routes) |
| 2c. 2028 `R_net` | Sec 2.2 | `1,381.68 CAD k/MW-yr` | `1,381.7` (`1,333.3–1,430.0`) | **YES** (`1,360.85–1,400.89`, 10/10 routes) |
| 3a. `E_trip(T080)` | Sec 2.3 | `40,893 MWh/yr` | `40,893` (`39,400–42,400`) | **YES** (`40,245–41,469`, 10/10 routes) |
| 3b. `E_trip(T100)` | Sec 2.3 | `62,955 MWh/yr` | `62,955` (`58,500–65,500`) | **YES** (`58,916–64,217`, 10/10 routes) |
| 3c. `E_trip(T120)` | Sec 2.3 | `89,880 MWh/yr` | `89,880` (`79,500–93,500`) | **YES** (`80,385–92,116`, 10/10 routes) |

### Part B: Fork Battery (24 Forks Run in Code, Re-checked Against Updated Bands)

| # | Category | Fork / Alternative | Computed Figure(s) | Leaves Updated Band? | Call | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | Anomalies | Keep `REPLAY_SYNC` rows (no dedup) in Step 1 | `C_eff = 120.91 MW` | No | `T100` | Pinned (Schedule Sec 1.2) |
| 2 | Units | Drop `kW` rows (MW-only VALID) in Step 1 | `C_eff = 121.93 MW` | No | `T100` | Pinned (Schedule Sec 1.2) |
| 3 | Window | Leap-year `8,784 hr/yr` vs `8,760 hr/yr` | `R_net = 1,385.47` | No | `T100` | Pinned (Schedule Sec 1.1) |
| 4 | Boundary | Intertie closed `[start, end]` vs `[start, end)` | `R_net = 1,382.76` | No | `T100` | Valid route; inside all 4 Step 2 bands |
| 5 | Grain (S1) | Row-level forward OLS (no int / free int) | `C_eff = 122.20 / 122.36` | No | `T100` | Valid route (Box #1); inside all 4 Step 1 bands |
| 6 | EIV (S1) | Deming EIV (`lam=9.65`) / Row EIV / Free-int mod OLS | `C_eff = 121.18 / 121.19 / 121.35` | No | `T100` | Valid routes (Box #2); inside all 4 Step 1 bands |
| 7 | Estimator (S1) | Module-level inverse OLS (with/without int) | `C_eff = 120.81 / 120.65` | No | `T100` | Valid route; inside all 4 Step 1 bands |
| 8 | Robust (S1) | Module median + Theil-Sen / Row OLS + op + amb FE | `C_eff = 121.83 / 122.22` | No | `T100` | Valid routes; inside all 4 Step 1 bands |
| 9 | Basis (S1) | Invert Bank C through `k_hat` vs direct PMU | `Bank_C = 25.10`, `C_eff = 121.11` | No | `T100` | Valid route; inside all 4 Step 1 bands |
| 10 | Form (S1) | Log-log anchoring `log(ver/3.15) ~ log(pmu/3.15)` | `C_eff = 134.56` | Yes | `T120` (FLIP) | **PINNED / REFUTED** (`ΔLL = -33.0`, log quad `t = +3.34` vs lin `+0.41`, constant SD `0.341–0.345`) |
| 11 | Spec (S2) | 2SLS additive `load_index_z` / no `load_index_z` | `R_net = 1,383.18 / 1,382.33` | No | `T100` | Valid routes; inside all 4 Step 2 bands |
| 12 | IV (S2) | OverID 3-corridor / Binary `Z>0` / Single-corridor BC, MATL, SASK | `R_net = 1,381.80 / 1,382.56 / 1,360.85–1,400.89` | No | `T100` | Valid routes (Box #3, #4; Sargan `p = 0.74`); inside all 4 Step 2 bands |
| 13 | IV (S2) | Per-tranche separate 2SLS | `Low=189.69, Mod=159.35, High=126.53, R_net=1,382.18` | **No** *(fixed)* | `T100` | Valid route (Box #4); inside all 4 Step 2 bands |
| 14 | Weights/FE (S2) | 1-step Huber / iterated Huber / Year-FE / Month-FE | `R_net = 1,383.26 / 1,372.44 / 1,381.12–1,388.12 / 1,382.03` | No | `T100` | Valid routes (Box #4); inside all 4 Step 2 bands |
| 15 | Floor (S2) | Drop `S <= 40.5 MW` (`1,397` hrs) | `R_net = 1,202.43` | Yes | `T100` | **PINNED** (invalid selection on endogenous `S`) |
| 16 | Form (S2) | Log-linear 2SLS (Duan smearing) | `Low28 = 209.55`, `R_net = 1,617.01` | Yes | `T100` | **PINNED / REFUTED** (`Z*Low t = -10.05`, `Z*High t = +8.54`, non-floor `Z^2 t = -7.24`) |
| 17 | Estimator (S3) | ID-link Poisson IRLS / Full quad OLS / `+L_i^2, +L_-i, +bankFE, +weather` | `T80=40,891–41,130`, `T100=62,946–63,524`, `T120=89,713–90,940` | No | `T100` | Valid routes (Box #5, #6); inside all 3 Step 3 bands |
| 18 | Unit (S3) | Plant-level pairwise OLS / Plant full quad / Plant ID-Poisson | `T80=40,421–41,469`, `T100=61,893–64,217`, `T120=87,936–92,116` | **No** *(fixed)* | `T100` | Valid routes (Box #6); inside all 3 Step 3 bands |
| 19 | Unit (S3) | Bank-specific bilinear OLS + bank-specific severity | `T100 = 62,947`, `T120 = 89,871` | **No** *(fixed)* | `T100` | Valid route; inside all 3 Step 3 bands |
| 20 | Outcome (S3) | Direct `trip_mwh` bilinear OLS / Binary `I(trip>=1)` | `T80=40,245–40,522`, `T100=61,910–62,190`, `T120=88,357–88,641` | **No** *(fixed)* | `T100` | Valid routes; inside all 3 Step 3 bands |
| 21 | **Strongest Rival (S3)** | **Power-law Poisson** (`log L_i, log L_-i`) & **`log(L_cross)` Poisson** | `T80=40,278 / 40,779`, `T100=58,916 / 60,056`, `T120=80,385 / 82,399` | **No** *(fixed)* | **`T100`** | Valid route (Box #7); admitted cleanly by updated `3a/3b/3c` bands |
| 22 | Link (S3) | Sqrt-link Poisson `(b0 + b1*sqrt(L_cross))^2` | `T80=41,007`, `T100=62,253`, `T120=87,918` | **No** *(fixed)* | `T100` | Valid route (AIC `12571.34`); inside all 3 Step 3 bands |
| 23 | Exp link (S3) | Log-link Poisson linear / bilinear / sqrt / full quad | `T120 = 118k–374k` or `44k < T100 52k` | Yes | `T080`/`T120` (FLIP) | **PINNED / REFUTED** (`ΔAIC +23.6 to +222.3`, `Vuong z = -2.67 to -5.49`, `Decile χ² = 28.9–127.0`, non-monotonic extrapolation) |
| 24 | Rounding / constants | Rounded intermediates vs float; all filed constants | `V(K)` diff `<= 0.01M`; `0` unshipped constants | No | `T100` | All constants explicitly filed in `schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx` |

### Gates A–E Final Check & Non-Blocking Notes
- **Gate A**: PASS (`0` mismatches; every figure and counterfactual reproduces identically).
- **Gate B**: PASS (every decisive fact, constant, rule, and Supplementary Question item is grounded in `schedule_bv_ffr_2028.pdf` and `plant_dispatch_envelope_2028.xlsx`).
- **Gate C**: PASS (`T100` uniquely forced across all 60 joint combinations; 100% of defensible routes fall inside every Supplementary Question band; wide separation from every wrong approach).
- **Gate D**: PASS (difficulty is purely analytical across three independent econometric/statistical/physical steps).
- **Gate E**: PASS (`prompt.txt` and Schedule BV-FFR-2028 unambiguously pin the single election `T100`, deliverable types, and reporting bases without prescribing the method).
- **Non-blocking notes (for info only, not `must_fix`)**:
  - At the extreme triple corner `(row_fwd 122.36 MW, 2027-FE 1,388.12, Power-law Poisson 80,385 MWh/yr)`, `T100` still wins over `T120` by `CAD 0.38M` (thin corner margin when stacking all three extremes simultaneously; under baseline Step 1/2, Power-law Poisson still leads by `CAD 3.71M`, and baseline leads by `CAD 5.88M` / `CAD 9.09M`).
  - Supplementary item `2b` reports both Moderate-Wind and High-Wind prices on one bullet line (fine; any rubric grades them as separate checks or `"2 of 2 within band"`), and the Alternatives Box lists 7 valid routes (1 over the soft "up to 6" guideline to explicitly document Power-law Poisson).

---

## Fix

- **Where**: `none` (`prompt`: none; `input_files`: none; `solution`: none). Approved to proceed to READY / platform runs.
