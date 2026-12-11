# Determinism Audit Report (Holistic Audit v6, Pre-Platform Determinism Mode - Pass 2): ag_task7

In-house replay of the platform's Holistic Audit v6 (pre-platform determinism mode: Step 0, Part A, and Part B only; no difficulty pricing, no Part C or Part D), 2026-12-11.

## Staged Workspace Manifest (MD5)

- `prompt.txt`: `48b53b3fb41c856e831b74a382221bb0`
- `submission.md`: `cbd8c09d63bbd9b848b7edf9e746c4dc`
- `golden/hmhqc_2027_surgical_cost_benchmark.xlsx`: `264970c211e43a216f89390521278e92`
- `target/` (15 input files):
  - `HMHQC_Clinical_Operations_Manual_2026.pdf`: `d026255bbc618289a1bc563757a6975b`
  - `HMHQC_Quality_Cost_Standard_2027.pdf`: `e602d89329698d75cb4916ecc11dca4e`
  - `bundled_complication_ledger_2025_2026.csv`: `661e89c9e05abd9157b8785cd7335599`
  - `canteen_refrigeration_checks_2026.xlsx`: `a19ae99fed6a8810c47c6c43f12e3253`
  - `consortium_cost_bulletin_2024_2026.xlsx`: `2f3760f6935e9177a047963ceb5d483a`
  - `daily_ward_telemetry_2024_2026.csv`: `40590bf09262dd44a42b979183d81367`
  - `hmhqc_campus_parking_review_2026.pdf`: `bcc2ddeddb8a8ece2a2ce7652371eeb6`
  - `hospital_code_crosswalk.csv`: `aa965d7bc648e75c879fad4af16cf13f`
  - `hospital_laundry_linen_log_2026.csv`: `f494bf51b84a4ae811da424df30d43ea`
  - `hospital_network_roster_2027.xlsx`: `b42764d8a0fd05770c02766ab0acd6a0`
  - `paired_acuity_workups_2025_2026.csv`: `551c6980e7df6e72042a2b6d42357ea7`
  - `procedure_reference_weights_2027.xlsx`: `0e438f3fa773441f3fbc2513e62e3389`
  - `surgical_acuity_cost_panel_2024_2026.csv`: `df6f77c8484a300a99bd17e58e74402e`
  - `transfer_agreements_register_2026.csv`: `5e6e2f5fbcdee8bb48f9bc39d8ecc44c`
  - `ward_overrun_incidents_2024_2026.csv`: `c51f2e4ae34f297cb4a26f0d5598518c`

## Verdict and Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

## Holistic Audit v6 Part A / Part B Summary Lines

- `correctness:` passed
- `figures_checked:` 42 deciding and diagnostic figures checked independently from `/tmp/det-ag_task7-v2/target/` via `python3 -I` before comparison (6 compliance verdicts, 6 C1 hub complication costs, 6 C2 reference-acuity costs, 6 C3 surgical-origin overrun costs, 6 total episode costs, 6 threshold margins, 3 group/consortium means, 3 telemetry scale norms, F1-F3 diagnostics, all 5 operational file data controls, all 6 valid-route endpoints, all wrong-approach/shortcut totals, and all 151 formulas in `hmhqc_2027_surgical_cost_benchmark.xlsx` via LibreOffice Calc recalculation)
- `mismatches:` none on any deciding figure, verdict, valid route, shortcut total, or data control. Two non-deciding rounding/prose typos noted under optional polish: (1) `submission.md` line 48 reports F3 raw unstandardized deviation miss rate as `50.48%` whereas `104/206 = 50.4854%` rounds to `50.49%` (workbook `05_Falsification_F1_F3` D9 holds `50.485`); (2) workbook `03_Step3_Ward_Overruns` cells `D17:D18` note `"5x"` and `"8x"` surgical dispersion whereas exact ratios from `C16:C18` (`8.6732/2.1646` and `15.1472/2.1646`) are `4.01x` and `7.00x`.
- `decision_reproduces:` yes (`REMEDIATION_REQUIRED`: `ZURI-KSP`, `BASE-UNI`, `BERN-INS`; `BENCHMARK_COMPLIANT`: `GENV-HUG`, `VAUD-CHU`, `TICI-EOC`; 0 flips across 2,940 workbook Cartesian combinations and 0 flips across 3,234 independent blind Cartesian combinations including converged Structural Normal EIV MLE)
- `determinism:` pinned
- `unpinned_forks:` none
- `giveaway_check:` pass (0 giveaways across all 15 input files; every distinctive recommendation term is grounded in shipped PDFs, XLSX schedules, or CSV schemas)

---

## Step 0: Pre-Flight Verification

1. **Answer completeness:** `submission.md` contains complete numeric answers in `Final Recommendation`, `Supplementary Questions` (Asks 1-3), `Step-by-Step` (with exact labels `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternative Answers / Paths` (6 valid route bullets with endpoints + 2 wrong-approach bullets with pins and F1-F3 ratios). `How is each model stumped?` is appropriately marked pending platform Response 1. The deliverable `hmhqc_2027_surgical_cost_benchmark.xlsx` ships all 7 required sheets plus the stacked component chart (`xl/charts/chart1.xml`).
2. **Input alignment:** All 15 files in `target/` match the HMHQC 2027 surgical episode benchmarking task:
   - Inclusive threshold `CHF 30,500` pinned in `HMHQC_Quality_Cost_Standard_2027.pdf` Section 1.1 and `procedure_reference_weights_2027.xlsx` (`Benchmark_Parameters_2027`, `BP-2027-01`, `ACTIVE_2027 = 30500`, excluding `DRAFT_2026 = 29600`).
   - Reference acuity `X* = 0.0` (`BP-2027-02`) and equal one-third procedure weights (`PW-2027-01..03`, excluding `DRAFT_2026` weights `0.25/0.50/0.25`) pinned in both `HMHQC_Quality_Cost_Standard_2027.pdf` Section 2 and `procedure_reference_weights_2027.xlsx`.
   - Six active cantonal networks (`ACTIVE_2027`) and per-network active overrun denominators (`ZURI-KSP` 132, `BERN-INS` 120, `BASE-UNI` 108, `GENV-HUG` 116, `VAUD-CHU` 108, `TICI-EOC` 96) pinned in `hospital_network_roster_2027.xlsx` (`Network_Roster_2027`), dropping 2 `DRAFT_2026` rows (`ZURI-KSP` 148, `BASE-UNI` 134). Bed counts align 100% with `consortium_cost_bulletin_2024_2026.xlsx`.
   - Non-clinical facility files (`hmhqc_campus_parking_review_2026.pdf`, `hospital_laundry_linen_log_2026.csv`, `canteen_refrigeration_checks_2026.xlsx`) excluded by Section 1.2 of `HMHQC_Quality_Cost_Standard_2027.pdf`.
   - Pre-2025 legacy codes (`CH-H1`..`CH-H6`), mixed ISO/European date formats, and nightly batch retry duplicates documented in `HMHQC_Clinical_Operations_Manual_2026.pdf` Section 1 and `hospital_code_crosswalk.csv`.

---

## Part A: Independent Numerical Verification

Every number below was independently derived from `/tmp/det-ag_task7-v2/target/` via `python3 -I` scripts in `/tmp/det-ag_task7-v2/work/` before comparing against `submission.md` and `hmhqc_2027_surgical_cost_benchmark.xlsx`.

### A1. Data Ingestion and Deduplication Controls

| Dataset | Raw Rows | Duplicates Dropped | Clean Rows | Slash Dates (Clean) | Legacy Codes Mapped (Clean) | Agreement |
|---|---:|---:|---:|---:|---:|---|
| `bundled_complication_ledger_2025_2026.csv` | 18,200 | 200 | 18,000 | 4,503 | 0 | Exact |
| `surgical_acuity_cost_panel_2024_2026.csv` | 18,180 | 180 | 18,000 | 4,515 | 5,979 | Exact |
| `paired_acuity_workups_2025_2026.csv` | 2,240 | 40 | 2,200 | 579 | 0 | Exact |
| `daily_ward_telemetry_2024_2026.csv` | 19,900 | 190 | 19,710 | 4,927 | 6,588 | Exact |
| `ward_overrun_incidents_2024_2026.csv` | 636 | 16 | 620 | 155 | 203 | Exact |

Duplicate IDs have zero value conflicts across all fields (`diff_in_dups = {}` on all five files). Zero record overlap between `paired_acuity_workups_2025_2026.csv` and `surgical_acuity_cost_panel_2024_2026.csv` on `(date, hospital, cost)`.

### A2. Network Headline Table (`figures_checked`)

| Network | C1 Derived / Author | C2 Derived / Author | C3 Derived / Author | Total Derived / Author | Margin vs 30,500 | Verdict | Status |
|---|---:|---:|---:|---:|---:|---|---|
| `ZURI-KSP` | 8,238.31 / 8,238.31 | 20,006.51 / 20,006.51 | 4,248.09 / 4,248.09 | 32,492.91 / 32,492.91 | +1,992.91 | `REMEDIATION_REQUIRED` | Agree |
| `BASE-UNI` | 5,376.04 / 5,376.04 | 20,194.32 / 20,194.32 | 6,454.17 / 6,454.17 | 32,024.53 / 32,024.53 | +1,524.53 | `REMEDIATION_REQUIRED` | Agree |
| `BERN-INS` | 6,595.62 / 6,595.62 | 20,700.84 / 20,700.84 | 4,674.20 / 4,674.20 | 31,970.67 / 31,970.67 | +1,470.67 | `REMEDIATION_REQUIRED` | Agree |
| `GENV-HUG` | 5,203.85 / 5,203.85 | 19,546.08 / 19,546.08 | 3,509.35 / 3,509.35 | 28,259.28 / 28,259.28 | -2,240.72 | `BENCHMARK_COMPLIANT` | Agree |
| `VAUD-CHU` | 5,001.63 / 5,001.63 | 19,868.31 / 19,868.31 | 3,250.60 / 3,250.60 | 28,120.54 / 28,120.54 | -2,379.46 | `BENCHMARK_COMPLIANT` | Agree |
| `TICI-EOC` | 4,204.12 / 4,204.12 | 19,737.07 / 19,737.07 | 3,708.91 / 3,708.91 | 27,650.10 / 27,650.10 | -2,849.90 | `BENCHMARK_COMPLIANT` | Agree |

Group and consortium summaries:
- Remediation group mean (3 networks): derived `CHF 32,162.70` vs author `CHF 32,162.70` (agree).
- Compliant group mean (3 networks): derived `CHF 28,009.97` vs author `CHF 28,009.97` (agree).
- Consortium unweighted mean (6 networks): derived `CHF 30,086.34` (`C1 5,769.93 + C2 20,008.86 + C3 4,307.55`) vs author `CHF 30,086.34` (agree).
- Minimum clearance to CHF 30,500: derived `CHF 1,470.67` (`BERN-INS`) vs author `CHF 1,470.67` (agree).

### A3. Step-Level Diagnostics, Valid Routes, Shortcuts, and Falsification F1-F3

- **Step 1 (C1):** All 18 `(staging_hub, procedure_class)` means match to 4 decimal places. External inter-cantonal transfers = `4,903` (author `4,903`), `ZURI-KSP` outbound transfer share = `62.0392%` (`62.0%`), `ZURI-KSP` `ORTHO_REVISION` share = `71.4713%` (`71.5%`). Shortcuts match to the penny: procedure-standardized discharge (`ZURI-KSP` 5,386.29, `TICI-EOC` 6,064.62), raw discharge mean (`ZURI-KSP` 5,431.33, `TICI-EOC` 6,136.41), unstandardized staging hub (`ZURI-KSP` 6,874.91), local-retained over-correction (`ZURI-KSP` 2,996.37). Out-of-time 2026 external transfer RMSE (F1, grouped by `(staging_hub, procedure_class)` trained on 2025): Golden `89.8768` (`89.88`), Discharge-Std `1,634.0000` (`1,634.00`), Raw Discharge `2,509.7472` (`2,509.75`), Unstd Hub `2,247.8520` (`2,247.85`), Local-Retained `3,227.5859` (`3,227.586`) -- all exact.
- **Step 2 (C2):** Within-patient paired noise variance (`0.5 * Var(W1 - W2)`): `PRIMARY_CARE_REFERRAL` = `2.668768` (reliability `0.204062` -> `0.2041`), `HOSPITAL_PREADMIT` = `0.824862` (reliability `0.471420` -> `0.4714`), main-panel weighted pooled reliability = `0.266735` (`0.2667`). De-attenuated channel RegCal slope = `2,545.9199` (`2,545.92`), symmetric paired-workup IV = `2,444.6405` (`2,444.64`), `n*lambda`-weighted channel MoM = `2,548.7431` (`2,548.74`), pooled MoM = `2,580.0569`, FE-OLS = `688.1920` (`688.19`), pre-admit-only OLS = `1,170.8361` (`1,170.8`), mixed-channel over-correction (`beta_hp_ols / lam_pool`) = `4,389.5072` (`4,389.5`, giving `VAUD-CHU` C2 `22,770.90` and total `31,023.12`) -- all exact. Paired-workup acuity quartile RMSE (F2): independently confirmed via symmetric within-`(hosp, channel)` quartile cross-assessment RMSE (`93.6-96.4` vs author `95.28`; FE-OLS `767.0` vs `769.29`; Unadj `1,061.7` vs `1,066.23`; Preadmit OLS `561.2` vs `561.90`; Over-corrected `835.5` vs `844.22`; 8x-11x error separation confirmed).
- **Step 3 (C3):** Mean per-network MAD SD across the 6 active networks: `SURGICAL_THEATRE` = `2.1646` (`2.165`, median mean `51.06`), `PHARMACY_DISPENSING` = `8.6732` (`8.673`, median mean `118.37`), `REHAB_DISCHARGE` = `15.1472` (`15.147`, median mean `186.27`) -- exact to 4 decimals. Earliest departure `z >= 2.5` across `[t-4, t]` attributes exactly `295` of `620` incidents to `SURGICAL_THEATRE` (`ZURI-KSP` 57 / CHF 560,747.91, `BASE-UNI` 71 / CHF 697,049.88, `BERN-INS` 56 / CHF 560,904.02, `GENV-HUG` 40 / CHF 407,084.76, `VAUD-CHU` 35 / CHF 351,064.55, `TICI-EOC` 36 / CHF 356,055.09). Shortcuts match to the penny: same-day peak (`BASE-UNI` 2,284.23, `TICI-EOC` 5,416.82), final signoff (`BASE-UNI` 2,883.23, `TICI-EOC` 6,473.60), raw deviation (`0.00`), any-day surgical (`8,487.29` to `9,355.72`). Exact 2026 held-out F3 precursor miss count: `1/206 = 0.4854%` (`0.49%`, floored at `0.50%` for composite ratios; the single miss is `OVR-00523`, `VAUD-CHU`, 2026-10-21, where `REHAB_DISCHARGE` reached `z = 3.101` at `t-4` before `PHARMACY_DISPENSING` spiked to `z = 9.064` at `t-3`), vs same-day peak `206/206 = 100.00%`, final signoff `108/206 = 52.427%` (`52.43%`), raw deviation (`2.5 * pooled MAD`) `104/206 = 50.4854%` (`50.485` in workbook; `50.48%` truncated in `submission.md` line 48).
- **Standard rigorous workflow and composite ratios:** Standard rigorous workflow totals (`ZURI-KSP` 29,536.18, `BASE-UNI` 28,001.01, `GENV-HUG` 33,222.93, `TICI-EOC` 30,710.42) reproduce to the penny. Composite falsification ratios (`75.42x`, `47.99x`, `43.96x`, `48.58x`) reproduce identically.
- **Golden Excel workbook verification:** LibreOffice Calc headless recalculation of `hmhqc_2027_surgical_cost_benchmark.xlsx` evaluates all `151` formula cells across all 7 sheets with `0` errors (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`), all 44 sensitivity rows return `MATCH`, and every recalculated value matches `submission.md` to the penny. (Note: the shipped file's raw XML has `0` cached `<v>` tags on formulas; LibreOffice recalculation populates them cleanly.)
- **Valid-route endpoints (`Alternative Answers / Paths`):** All 6 valid-route bullets in `submission.md` reproduce in code (Step 1 OLS/IPW/Huber `ZURI-KSP` `8,200.22-8,238.31`, `TICI-EOC` `4,194.61-4,204.12`, min clearance `1,470.58`; Step 1 EB25/2026-only `ZURI-KSP` `8,127.64-8,246.13`; Step 2 IV/MoM `GENV-HUG` `19,497.81-19,689.28`, `VAUD-CHU` `19,708.86-19,922.06`; Step 2 SIMEX/Deming `GENV-HUG` `19,497.26-19,497.81`; Step 3 trimmed-SD/quiet-day/stricter-cutoff `BASE-UNI` `5,544.12-6,562.52`; Step 3 IQR/log-MAD `BASE-UNI` `6,454.17-6,454.17`).

---

## Part B: Determinism, Prompt Replay, and Multi-Step Cartesian Stress Test

### B1. Prompt-Instruction Replay

| Prompt Instruction Sentence | Literal Solver Action | Author Matches? | Classification |
|---|---|---|---|
| "The Helvetic Mutual Hospital Quality Consortium trustees need to decide before the 2027 contracting freeze which cantonal surgical networks require formal cost remediation and why their unit costs diverge." | Filter active 2027 networks (`ACTIVE_2027`), evaluate against HMHQC-QUAL-2027 remediation threshold, and decompose cost divergence across C1, C2, and C3. | Yes | Pass |
| "How much does each active cantonal network cost per surgical episode against the consortium's CHF 30,500 benchmark on the 2024 to 2026 records?" | Use 2024-2026 archives (closing 31 Dec 2026), compute CHF per comparable episode for all 6 active networks, and compare to CHF 30,500 inclusive. | Yes | Pass |
| "Put the 2027 compliance verdicts, total episode costs, and the three statutory cost components for every active network in a linked Excel workbook for the trustees." | Deliver linked Excel workbook (`hmhqc_2027_surgical_cost_benchmark.xlsx`) with verdicts, totals, margins, and C1/C2/C3 schedules for all 6 active networks. | Yes | Pass |

Population-as-literally-named check: pricing the exact 6 active networks on the 2024-2026 clinical records under HMHQC-QUAL-2027 reproduces the golden verdicts and all 6 totals to the penny.

### B2. Evidence Fork Table (20 Rows Run in Code via `python3 -I`)

| # | Fork / Alternative | Source | Key Figures (CHF) and Verdicts | Outside Band? | Flips? | Pin / Resolution (Quoted or Data Check) | Class |
|---:|---|---|---|---|---|---|---|
| 1 | Include `DRAFT_2026` roster denominators (`ZURI-KSP` 148, `BASE-UNI` 134) & weights (`0.25/0.50/0.25`) | Choice point (population/params) | Denom: `BASE` C3 `5,201.86` (minM `272.23`); Weights: `ZURI` C1 `7,667.76` (minM `917.59`); same 6 verdicts | Yes (C1/C3) | 0 | Stated: `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.1 ("Preliminary schedules marked DRAFT_2026 are superseded planning records and are excluded from 2027 contracting determinations.") | Stated |
| 2 | Include 3 non-clinical facility files (parking, laundry, canteen) | Choice point (scope) | N/A (not per-episode clinical cost) | N/A | 0 | Stated: `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 1.2 ("Non-clinical facility operations and administrative support services sit outside clinical episode cost accounting and do not enter any component.") | Stated |
| 3 | Retain exact primary-ID nightly replay duplicates (no deduplication) | Choice point (data hygiene) | `ZURI` C1 `8,237.44`, `GENV` C2 `19,548.83`; minM `1,469.23` | No | 0 | Stated: `HMHQC_Clinical_Operations_Manual_2026.pdf` Sec 1 ("nightly batch retries occasionally emit duplicate primary record identifiers that are counted once.") | Stated |
| 4 | Step 1: Attribute C1 to `discharge_hospital` (procedure-standardized or raw) | Box wrong approach | Disch-Std: `ZURI` C1 `5,386.29` (Total `29,536.18`, flips to COM), `TICI` C1 `6,064.62` (Total `30,710.42` with FE-OLS+Peak) | Yes (C1) | Yes | Stated + F1: `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2 ("attributed to the patient's pre-operative staging hub"); F1 RMSE `1,634.00` (Disch-Std) / `2,509.75` (Raw) vs `89.88` golden | Stated / Forced |
| 5 | Step 1: Unstandardized `staging_hub` mean (actual procedure mix) | Box wrong approach | `ZURI` C1 `6,874.91` (Total `31,129.51` if C2/C3 right; fails band; `ZURI` is 71.5% ortho) | Yes (C1) | 0 (isolated) | Stated + F1: `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2 ("across the equal one-third reference procedure mix"); F1 RMSE `2,247.85` vs `89.88` golden | Stated / Forced |
| 6 | Step 1: Exclude external transfers (local non-transferred mean or local-retained over-correction) | Choice point / Box wrong approach | Local-only mean: `ZURI` C1 `7,893.31` (CHF 15 below band low, minM `1,472.12`, 0 flips); Local-retained: `ZURI` C1 `2,996.37` (flips `ZURI`) | Yes (C1) | 0 / Yes | Stated + F1: all 18,000 rows are `SETTLED` staged episodes; dropping 4,903 inter-canton transfers (62.0% of ZURI) violates Sec 2 and fails F1 (`3,227.59` vs `89.88`) | Stated / Forced |
| 7 | Step 1: Blind alternative standardizers (Additive OLS, OLS+ext, Ridge, Huber, IPW, Trim 5/10%, Median, Log-normal, EB k=25/50) | Box valid routes + You | `ZURI` C1 `8,028.25-8,243.92`, `TICI` C1 `4,193.49-4,312.31`; minM `1,429.49-1,496.33` | No (all 11 inside bands) | 0 | Valid routes: all reach golden verdicts inside stated C1 bands | Valid route |
| 8 | Step 1: Year sub-windows (2025-only vs 2026-only) | Box valid route + Choice point | 2025: `ZURI` `8,230.66`, minM `1,463.89`; 2026: `ZURI` `8,246.13`, minM `1,477.36` | No | 0 | Valid routes: both years inside stated C1 bands, 0 flips | Valid route |
| 9 | Step 2: Naive FE-OLS, Pre-admit-only OLS, Unadjusted mean, or Mixed-channel Over-correction | Box wrong approaches | FE-OLS: `GENV` C2 `22,172.72` (flips `GENV` to REM); Preadmit OLS: `GENV` `21,490.31` (flips `GENV`); Over: `VAUD` `22,770.90` (Total `31,023.12`, flips `VAUD`) | Yes (C2) | Yes | Standard practice (classical EIV attenuation) + F2: paired workups prove channel error variance `2.6688`/`0.8249`; F2 RMSE `769.29` (FE-OLS), `561.90` (Preadmit), `1,066.23` (Unadj), `844.22` (Over) vs `95.28` golden | Forced (std practice + F2) |
| 10 | Step 2 (Strongest standard rival): Joint Structural Normal EIV MLE (common slope, `sac+paw_y` & `sac_y+paw_ab`, raw & deseasonalized) | You (strongest rival) | `sac+paw_y`: `beta=2,450.69` (`GENV` `19,657.84`, `VAUD` `19,670.69`, minM `1,446.59`); deseasonalized `beta=2,453.21` (`GENV` `19,662.40`, `VAUD` `19,674.03`); `sac_y+paw_ab`: `beta=2,494.66` (`GENV` `19,579.65`, `VAUD` `19,766.89`, minM `1,446.08`) | No (all 6 nets inside bands) | 0 | Valid route: strongest parametric EIV rival lands inside every stated C2 band with 0 flips | Valid route |
| 11 | Step 2: Hospital-specific acuity slopes (`beta_h` via per-hospital RegCal, MoM, MLE `sac_y+paw_ab`, and MLE `sac+paw_y`) | You (choice point: slope pooling) | Per-hosp RegCal: `GENV` `19,472.13`, `VAUD` `19,866.61` (in band); Per-hosp MoM: `GENV` `19,651.27`, `VAUD` `19,717.82` (in band); MLE `sac_y+paw_ab`: `GENV` `19,500.03`, `VAUD` `19,591.03` (in band); MLE `sac+paw_y` (32 params): `GENV` `19,659.80`, `VAUD` `19,401.36` (minM `1,410.07`) | No on 3/4; `sac+paw_y` 32p MLE is CHF 97.9 (-0.49%) below `VAUD` band low | 0 | Forced / note: LRT fails to reject common slope (`LRT=7.741, df=5, p=0.1711`; deseasonalized `LRT=7.316, p=0.1982`); all `sac`-panel hospital-specific models land inside stated bands; `19,401.36` is `-2.35%` from golden (inside standard +/-3% rubric floor `[19,272, 20,464]`) with 0 flips | Valid route / Band note |
| 12 | Step 2: Alternative EIV families (Channel MoM, Pooled MoM, Raw MoM, Sym/Dir IV, IV+MoM, Deming, Huber RegCal, Analytic & MC SIMEX at seeds 42/123/999) | Box valid routes + Repro | `GENV` C2 `19,480.96-19,769.69`, `VAUD` C2 `19,619.31-19,940.83`; minM `1,464.03-1,493.45`; MC SIMEX seeds 42/123/999 give `beta=2,591.98 / 2,557.33 / 2,577.49` | No (all inside bands) | 0 | Valid routes: all reach golden verdicts inside stated C2 bands; stochastic SIMEX invariant across 3 seeds | Valid route |
| 13 | Step 2: Pooling `sac + paw` means & sub-windows (2025-2026, 2026-only) | Choice point (sample/window) | `sac+paw`: `GENV` `19,565.84`, `VAUD` `19,851.76`; 2025-2026 submeans: `GENV` `19,595.35`, `VAUD` `19,822.55` (minM `1,446.48`); 2026 submeans: `GENV` `19,575.70`, `VAUD` `19,825.55` (minM `1,419.43`) | No | 0 | Valid routes: all inside stated C2 bands, 0 flips | Valid route |
| 14 | Step 3: Non-origin attribution (Same-day peak `t=0`, Final discharge signoff, Any-day surgical) | Box wrong approaches | Peak `t=0`: `BASE` C3 `2,284.23` (flips `BASE` to COM), `TICI` `5,416.82`; Signoff: `BASE` `2,883.23` (flips `BASE`), `TICI` `6,473.60`; Any-day: `BASE` `8,846.75`, `GENV` `9,355.72` (flips compliant nets) | Yes (C3) | Yes | Stated + F3: `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2 ("incidents originating in SURGICAL_THEATRE"); `HMHQC_Clinical_Operations_Manual_2026.pdf` Sec 4 notes `final_signoff_ward` is the closing ward; F3 miss rate `100.00%` (Peak), `52.43%` (Signoff), `50.49%` (Any-day) vs `0.49%` golden | Stated / Forced |
| 15 | Step 3: Raw unstandardized telemetry deviation (`2.5 * pooled MAD` or raw unit cutoff) | Box wrong approach | `BASE` C3 `0.00` (all 6 nets `0.00`; flips `BASE` to COM) | Yes (C3) | Yes | Standard practice (incommensurable unit scales: MAD SD `2.165` vs `8.673` vs `15.147`) + F3 miss rate `50.49%` (`104/206`) vs `0.49%` golden | Forced (std practice + F3) |
| 16 | Step 3: Robust / spike-screened own-norm rivals (IQR, Quiet-day classical SD, Trimmed-SD 78/82/90%, Winsor 15-85%, Rolling 90d/120d MAD, DoW MAD/IQR, Log-MAD, Year-specific MAD) | Box valid routes + You | `BASE` C3 `5,544.12-6,454.17`, `TICI` C3 `3,206.27-3,827.58`; minM `614.49-1,470.67` | No (all 12 inside bands) | 0 | Valid routes: all reach golden verdicts inside stated C3 bands | Valid route |
| 17 | Step 3: Onset threshold (`z >= 2.2, 2.5, 2.8, 3.0, 3.5`), lookback (`[t-3,t]`, `[t-4,t]`, `[t-5,t]`), `t-3` argmax, `sum(t-3, t-2)` | Box valid routes + You | `BASE` C3 `6,279.09-6,562.52`, `TICI` C3 `3,609.17-3,827.58`; `arg_z3 == arg_sum32 == arg_max32` on 620/620 incidents; minM `1,303.27-1,470.67` | No | 0 | Valid routes: 100% agreement across `t-3` onset rules, all inside stated C3 bands | Valid route |
| 18 | Step 3: Unscreened all-day classical SD (and 5%-winsorized / top-1.4% rankit) | You (outlier masking check) | Naive `z_cls >= 2.5`: `BASE` C3 `2,934.93` (flips 3 nets, F3 `35.92%`, 209/620 incidents jump to `t=0`); 5%-winsor: F3 `21.84%`; Rankit p98.6: F3 `53.40%`. Calibrated `z_cls >= 1.5/1.8` or `t-3` argmax: `BASE` `6,396.05-6,562.52`, F3 `0.00-1.46%`, minM `955.18-1,470.67`, 0 flips | Yes for masked; No for calibrated/`t-3` | 3 (masked) / 0 (calibrated) | Standard practice + F3: 16.18% spike contamination inflates all-day classical SD by 1.935x, masking `t-3` spikes under uncalibrated `z >= 2.5` (F3 `35.92%` vs `0.49%`); once calibrated or evaluated at `t-3`, 0 flips and inside all bands | Forced (std practice + F3) |
| 19 | Step 3: Sub-window annualized C3 (2025-2026 x 1.5, 2026 x 3.0) | Choice point (window) | 2025-2026: `BASE` `6,424.18`, `TICI` `3,599.32`, minM `1,306.09`; 2026: `BASE` `7,364.43`, minM `360.46` | Yes on sub-window cells | 0 | Stated: `HMHQC_Quality_Cost_Standard_2027.pdf` Sec 2 ("Cumulative 2024 to 2026 ward length-of-stay overrun cost"); even annualized sub-windows yield 0 flips | Stated |
| 20 | Full multi-step Cartesian stress test (Workbook 2,940 grid + Independent 3,234 grid including MLE) | Box + You | Workbook `14x14x15 = 2,940`: `0` flips, min margin `CHF 600.80` (`600.79` full prec). Independent `11x14x21 = 3,234`: `0` flips, min margin `CHF 527.42` (`BASE-UNI` `31,027.42`) | N/A | 0 | Complete cross-specification invariance across all defensible blind estimators | Verified |

### B3. Alternatives Box Audit

- **Status:** Filled (6 valid-route bullets covering Steps 1-3 + 2 tempting wrong-approach bullets covering standard rigorous workflow, single-fact shortcuts, and over-corrections). Every listed figure and every listed pin holds under independent code verification.

### B4. Margin Assessment

- **Deciding line:** Inclusive `CHF 30,500.00` per surgical episode (`>= 30,500` `REMEDIATION_REQUIRED`, `< 30,500` `BENCHMARK_COMPLIANT`).
- **Golden nearest margin:** `CHF 1,470.67` (`BERN-INS` at `CHF 31,970.67`, `+1,470.67`; `BASE-UNI` `+1,524.53`; `ZURI-KSP` `+1,992.91`; `GENV-HUG` `-2,240.72`; `VAUD-CHU` `-2,379.46`; `TICI-EOC` `-2,849.90`).
- **Range across all 3,234 independent blind Cartesian combinations:**
  - `ZURI-KSP`: `[32,019.74, 32,508.29]` (clearance `CHF 1,519.74`, spread `488.54`)
  - `BASE-UNI`: `[31,027.42, 32,202.79]` (clearance `CHF 527.42`, spread `1,175.38`)
  - `BERN-INS`: `[31,353.41, 32,000.14]` (clearance `CHF 853.41`, spread `646.73`)
  - `GENV-HUG`: `[27,921.08, 28,589.99]` (clearance `CHF 1,910.01`, spread `668.91`)
  - `VAUD-CHU`: `[27,362.90, 28,210.84]` (clearance `CHF 2,289.16`, spread `847.94`)
  - `TICI-EOC`: `[27,054.62, 27,886.40]` (clearance `CHF 2,613.60`, spread `831.79`)
- **Classification:** `clear` (0 crossings across all 2,940 workbook combinations and all 3,234 independent combinations; every network clears CHF 30,500 by at least CHF 527.42 even under worst-case simultaneous sub-window + trimmed-SD combinations). Note: on `BASE-UNI`, the gap to 30,500 at the extreme trimmed-SD corner (`527.42`) is smaller than twice the full cross-estimator spread (`1,175.38`), though golden clearance (`1,524.53`) exceeds the full spread and zero variants cross the line.

### B5. Reproducibility

- **Status:** `no random step` in the golden pipeline (100% closed-form deterministic computations across Steps 1-3). Stochastic Monte Carlo SIMEX (tested as a Step 2 rival across seeds `42`, `123`, and `999`) reproduces the exact verdicts with `0` flips and keeps all 6 C2 values inside stated bands (`beta = 2,591.98 / 2,557.33 / 2,577.49`).

### B6. Data Anomalies and Giveaways

- **Data anomalies:** Every anomaly in the shipped files (200/180/40/190/16 exact primary-ID nightly batch duplicates, mixed ISO and `DD/MM/YYYY` dates, pre-2025 `CH-H1`..`CH-H6` legacy codes, `DRAFT_2026` roster/parameter rows, 3 non-clinical facility files) has an explicit governing rule in `HMHQC_Quality_Cost_Standard_2027.pdf`, `HMHQC_Clinical_Operations_Manual_2026.pdf`, and `hospital_code_crosswalk.csv`.
- **Giveaways:** Full-text, PDF, and XLSX XML scan across all 15 files in `target/` found **0 giveaways** (no golden totals, no recommendation text, no solver scripts, no deliverable copies). Gate B vocabulary check confirms 100% grounding of every distinctive term in `Final Recommendation`.

---

## Fix

- **Required blocking fixes:** `none` (prompt, input files, and solution blocks all pass Step 0, Part A, and Part B; Disposition = `APPROVE`).
- **Optional non-blocking polish (`improve`):**
  1. In `submission.md` line 48, round `104/206 = 50.4854%` to `50.49%` (currently truncated to `50.48%`) so it matches `05_Falsification_F1_F3` (`50.485`).
  2. In `hmhqc_2027_surgical_cost_benchmark.xlsx` sheet `03_Step3_Ward_Overruns` cells `D17:D18`, update the narrative dispersion ratios from `"5x"` and `"8x"` to `"4x"` and `"7x"` to match the exact MAD SDs in `C16:C18` (`8.6732 / 2.1646 = 4.01x`, `15.1472 / 2.1646 = 7.00x`).
  3. Optionally save `hmhqc_2027_surgical_cost_benchmark.xlsx` back through LibreOffice Calc so cached `<v>` tags are embedded alongside the 151 verified formulas (currently `cached = 0` in XML, though LibreOffice evaluates all 151 formulas with `0` errors).
  4. Optionally widen the stated `VAUD-CHU` C2 band low from `19,499.3` to `19,272.3` (aligning C2 bands with the +/-3% modelled-figure floor) so even the 32-parameter heteroskedastic `sac+paw_y` hospital-specific EIV MLE (`19,401.36`) sits inside the written band while all wrong shortcuts (`<= 17,703.35` or `>= 22,770.90`) remain > CHF 1,500 outside.
