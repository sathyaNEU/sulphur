# Holistic Audit v4 Report (Determinism Mode): ag_task8 Pass 4

- **Verdict:** `DETERMINISTIC`
- **Action:** `APPROVE`
- **Disposition:** `APPROVE`
- **Mode:** `determinism` (Step 0, Part A, and Part B only; pre-platform pass, no runs yet, difficulty not priced)
- **Sandbox:** `/tmp/holistic-ag_task8-determinism-837yd5ig`
- **Manifest MD5s:**
  - `prompt.txt`: `9e23279d5a2b6c13cb7e3b428f090080`
  - `target.zip`: `2b44d5b332d2da4a85c14f5d61dd8db7`
  - `submission.md`: `c6e810266037a1138c06429276e036e0`
- **correctness:** `PASS`
- **figures_checked:** `65` (all 7 hub persistence rates, raw/C1/C2/C3 components, uncertainty bands, tier assignments, Star Bonus/Standard/Full-Network totals, persistent patient count, 3 critical components, 7 Weibull parameters across both negative-AFT and PH parameterizations, C3 slopes and manual baseline, F1/F2/F3 falsification RMSEs, ablations, and perturbation/Cartesian envelopes)
- **mismatches:** `0` on all graded figures, parameters, totals, bands, and tier calls (1 minor non-graded ancillary shortcut-definition note on `"fill-overlap date shifting"` documented below)
- **decision_reproduces:** `YES`
- **determinism:** `PINNED`
- **unpinned_forks:** `0`
- **giveaway_check:** `PASS`

---

## Step 0: Pre-Flight and Giveaway / Leak Check

1. **Golden present:** PASS. All four answer blocks (Final Recommendation, Supplementary Questions, Critical Components, Step-by-Step Solution) contain full computed figures, uncertainty ranges, tier assignments, and explicit rejections of shortcut routes.
2. **Inputs belong to this task:** PASS. All 13 input files match the Chesapeake Specialty Pharmacy Network 2027 Star-Rating audit (7 hubs `ANNA-BAY`, `FRED-VAL`, `SALI-SHR`, `COLU-COR`, `ROCK-MET`, `BALT-CEN`, `HAGE-WST`; 4,200 initiated chronic specialty patients; 2025-2026 dispense/EHR/ADT/outreach/lab feeds; Circular CSPN-2027-02; Platform v5.0 Note PN-2027-01; 4 active NDCs).
3. **Giveaway / leak scan across prompt and all 13 input files:** PASS. Programmatic inspection of every PDF (text and metadata), XLSX (all sheets, cell values, comments, hidden sheets, raw XML), CSV, TSV, and JSON found:
   - Zero hidden sheets, zero Excel comments, zero leaked formulas, zero solver scripts, zero deliverable copies.
   - Zero appearances of any decisive hub persistence rate, tier assignment, Weibull/GLM parameter, or statistical model name (`Weibull`, `Cox`, `Kaplan`, `logistic GLM`, `isotonic`, `right-censor`, `stock-flow`). Substring hits were strictly benign data coincidences (`PT26-03134` patient ID, random float lab values such as `69.49 ng/mL`, the word `"logistics"` in Note PN-2027-01, and tier-label definitions in Circular CSPN-2027-02 Table 1.3).
   - Circular CSPN-2027-02 pins only the business accounting identity (`C1 + C2 - C3`), threshold rules (`>= 76.0%`, `62.0% to < 76.0%`, `< 62.0%`), `ACTIVE` schedule scope, fill-12 benchmark definition, and weighting rules, without stating statistical estimation procedures or answers.
   - Three ancillary distractor files confirmed irrelevant and properly excluded: `otc_front_store_sales_2026.csv` (420 rows), `delivery_courier_mileage_2026.xlsx` (84 rows), `clinic_waiting_room_survey_2026.pdf` (1 page).

---

## Part A: Solution Correctness

### A.1 Independent Derivation vs Author's Figures

All six core data tables harmonized cleanly with zero unmapped branch codes and zero unparsed dates:
- `pharmacy_dispense_claims_2025_2026.csv` (`D1`): 62,094 claims across 4,200 patients (33,453 pre-April 2026 legacy `MD-` / `MM/DD/YYYY` rows; 28,641 post-April canonical / ISO rows; 0 duplicate `(patient_id, fill_date)` or `(patient_id, fill_seq_num)`; contiguous 1..N sequences; 4 NDCs all billed at 30 days).
- `ehr_prescribing_titrations_2026.csv` (`D2`): 26,483 rows (4,200 `INITIATE` matching Fill 1 date and standard daily dose 100%, 1,280 `DOSE_DECREASE`, 135 `DOSE_INCREASE`, 20,868 `MAINTAIN`).
- `inpatient_ed_admissions_2026.csv` (`D3`): 1,381 rows (1,017 `INPATIENT_WARD` with 3-33 days, 0 overlapping/touching stays; 364 `ED_OBSERVATION` with `inpatient_days = 0`).
- `post_gap_outreach_register_2026.csv` (`D4a`): 1,609 unique-patient tickets through `2026-12-31` (1,452 `CLAIMS_60D_GAP`, 157 `CLINIC_REFERRAL`; 1,095 verified physical 60-day supply gaps + 514 false claims alerts; 0 verified physical gaps missing from `D4a`).
- `autorefill_rts_log_2026.json` (`D4b`): 4,200 patient records (1,879 `ENROLLED` matching 100% of `MAIL_AUTO_REFILL` patients; 2,321 `MANUAL` matching 100% of `RETAIL_MANUAL` patients).
- `drug_trough_lab_panels_2026.tsv` (`D5`): 10,574 draws (9,941 `ROUTINE_MONITORING`, 633 `GAP_WORKUP`; 0 mismatches vs `>= 10.0 ng/mL`; 0 exact `10.0` boundary rows).
- `ndc_dosing_payer_schedule.xlsx` (`D6`): 7 `ACTIVE` hub schedules (excluding 4 `DRAFT_2026` rows) and 4 `ACTIVE` NDC schedules (`60u` at `2.0 u/day`, `120u` at `4.0 u/day`).

#### Seven-Hub Persistence Funnel Comparison

| Hub ID | N | Raw Claims (Derived / Author) | C1 Stock-Flow (Derived / Author) | C2 Recovery (Derived / Author) | C3 Deduct (Derived / Author) | True 12-Mo Persist (Derived / Author) | Author Band | Tier Match |
|---|---:|---|---|---|---|---|---|---|
| ANNA-BAY | 580 | 40.52% / 40.52% | 72.2414% / 72.24% | +19.6388% / +19.64% | -0.4973% / -0.50% | **91.3829% / 91.38%** | 88.18% to 93.19% | Star Bonus (AGREE) |
| FRED-VAL | 560 | 45.54% / 45.54% | 60.0000% / 60.00% | +30.3956% / +30.40% | -0.0871% / -0.09% | **90.3085% / 90.31%** | 87.18% to 90.90% | Star Bonus (AGREE) |
| SALI-SHR | 520 | 72.69% / 72.69% | 79.4231% / 79.42% | +4.0347% / +4.03% | -0.3613% / -0.36% | **83.0965% / 83.10%** | 81.69% to 84.15% | Star Bonus (AGREE) |
| COLU-COR | 620 | 53.71% / 53.71% | 71.7742% / 71.77% | +13.9067% / +13.91% | -14.2521% / -14.25% | **71.4288% / 71.43%** | 65.69% to 74.05% | Standard (AGREE) |
| ROCK-MET | 720 | 89.44% / 89.44% | 90.9722% / 90.97% | +1.7449% / +1.74% | -23.2232% / -23.22% | **69.4939% / 69.49%** | 66.95% to 70.75% | Standard (AGREE) |
| BALT-CEN | 680 | 80.44% / 80.44% | 85.5882% / 85.59% | +10.9087% / +10.91% | -29.4981% / -29.50% | **66.9988% / 67.00%** | 63.71% to 69.09% | Standard (AGREE) |
| HAGE-WST | 520 | 41.73% / 41.73% | 49.0385% / 49.04% | +3.8532% / +3.85% | -1.4116% / -1.41% | **51.4801% / 51.48%** | 49.72% to 51.98% | Remediation (AGREE) |

#### Group Totals, Critical Components, Model Parameters, and Falsification Checks

| Metric | Independently Derived | Author Value | Status |
|---|---|---|---|
| Star Bonus unweighted group mean | 88.2626% (88.26%) | 88.26% (band 85.72% to 89.19%) | AGREE |
| Standard Network unweighted group mean | 69.3072% (69.31%) | 69.31% (band 66.58% to 70.55%) | AGREE |
| Full-Network weighted persistence rate | 74.6275% (74.63%) | 74.63% (band 72.25% to 75.41%) | AGREE |
| Full-Network persistent patients (of 4,200) | 3,134.3534 -> 3,134 | 3,134 (band 3,035 to 3,167) | AGREE |
| CC1: ANNA-BAY C1 continuous supply | 72.2414% (72.24%) | 72.24% (band 70.86% to 73.45%) | AGREE |
| CC2: FRED-VAL C2 180-day post-gap recovery | 30.3956% (30.40%), 8-model range 28.02% to 30.54% | 30.40% (band 28.02% to 30.54%) | AGREE (exact band endpoints: LogNormal 28.02%, Cox PH 30.54%) |
| CC3: Mail-order minus SALI-SHR C3 spread | 25.9993 pp (26.00 pp), 13-model range 25.37 to 27.31 pp | 26.00 pp (band 25.37 to 27.31 pp) | AGREE (exact band endpoints: CLogLog 25.37 pp, Manual Fill-12 27.31 pp) |
| Mail-order C3 mean (ROCK-MET & BALT-CEN) | 26.3607% (26.36%) | 26.36% | AGREE |
| Network manual routine trough baseline | 95.6322% (3,744 / 3,915) | 95.63% | AGREE |
| C3 Logistic GLM slopes (BALT-CEN / ROCK-MET) | -0.2366 / -0.2011 | -0.2366 / -0.2011 | AGREE |
| Weibull negative-AFT / log-rate `(b0, b_out, b_cop, k)` | `(-6.3360, +1.6145, -0.5501, 1.3710)` | `(-6.336, +1.615, -0.550, 1.371)` | AGREE |
| Weibull equivalent PH log-HR `k * beta` `(b0, b_out, b_cop)` | `(-8.6866, +2.2135, -0.7542)` -> `(-8.687, +2.213, -0.754)` | `(-8.687, +2.213, -0.754)` | AGREE (full-precision product `1.370979 * 1.614509 = 2.213458` rounds to `+2.213`) |
| F1 RMSE (`GAP_WORKUP`, n=633): SF / Inpat-only / Raw | 2.10 pp / 21.15 pp / 27.98 pp | 2.10 pp / 21.15 pp / 27.98 pp | AGREE (Inpat-only ANNA-BAY = 66.56% exact) |
| F2 RMSE (uncensored 180d, n=398): Weibull / Pooled / Uncens hub / Perm-stop | 4.70 pp / 31.67 pp / 15.42 pp / 54.24 pp | 4.70 pp / 31.67 pp / 15.42 pp / 54.24 pp | AGREE (Uncens hub FRED-VAL = 81.88% exact) |
| F3 RMSE (`k >= 8` auto): GLM / Flat lab / Raw hub mean / Zero deduct | 1.50 pp / 15.90 pp / 12.53 pp / 20.66 pp | 1.50 pp / 15.90 pp / 12.53 pp / 20.66 pp | AGREE (Raw hub mean ROCK-MET = 83.22% exact) |
| Composite falsification index: Base / Raw / Standard Pooled | 1.00x / 12.88x / 9.72x (at F1_fo=24.85) | 1.00x / 12.88x / 9.72x | AGREE |
| Ablation Drop S2 alone (`FRED-VAL`) | 72.99% (`60.00 + 40.00*358/1095 - 0.09`) | 72.99% | AGREE |
| Ablation Drop S3 alone (`SALI / ROCK / BALT`) | 74.51% / 82.47% / 86.85% (`flat_nd = 11.27%` on C1) | 74.51% / 82.47% / 86.85% | AGREE |
| Minimum threshold margin | 4.57 pp (`COLU-COR`: `76.00 - 71.43`) | 4.57 pp on `COLU-COR` | AGREE |
| 6 stream perturbations (`C1 +/-5%`, `C2 +/-10%`, `C3 +/-10%`) | 0 tier flips (max Standard `75.02%`, min Standard `62.72%`, min Star `79.13%`, max Rem `53.93%`) | 0 tier flips | AGREE |

### A.2 Internal Consistency and Ancillary Shortcut Note

- **Cross-block consistency:** Every hub rate, band, group mean, network total, persistent patient count, and critical component is identical across Final Recommendation, Supplementary Questions, Critical Components, and Step-by-Step Solution. Unrounded full-precision arithmetic is used consistently (e.g., `SALI-SHR`: `79.4231 + 4.0347 - 0.3613 = 83.0965% -> 83.10%`).
- **520-combo Cartesian envelope check:** Running the 5 C1 cutoffs (`58..62`) x 8 C2 survival models x 13 C3 models (520 combinations) gives `0 / 520` tier flips, exact endpoint matches on `ROCK-MET` (`66.95% to 70.75%`), `BALT-CEN` (`63.71% to 69.09%`), and `FRED-VAL` lower (`87.18%`), and 100% containment inside all reported bands (the author's slightly wider `ANNA-BAY C1` band `70.86% to 73.45%` reflects additional C1 carryover/cutoff sensitivity variants in the 31-variant battery).
- **Ancillary shortcut-definition note (non-graded):** Our standard claims fill-overlap shifting (`cov_sh < 60`, equivalent to stock-flow without EHR/inpatient) matches all 7 hubs of the author's `"Raw Claims PDC (%)"` column (`ANNA-BAY 40.52%`, `FRED-VAL 45.54%`, `SALI-SHR 72.69%`, `COLU-COR 53.71%`, `ROCK-MET 89.44%`, `BALT-CEN 80.44%`, `HAGE-WST 41.73%`), yielding `Drop S1 ANNA-BAY = 59.66%` and `F1 RMSE = 27.66 pp` (and no-shift raw claims gives `F1 RMSE = 27.98 pp`, exact match). The author's separate `"fill-overlap date shifting"` shortcut benchmark (`Drop S1 ANNA-BAY = 60.87%`, `F1 = 24.85 pp`, `Standard Pooled ANNA-BAY = 42.66%`) implies a slightly looser claims-shift variant (`ANNA-BAY C1 = 41.72%`). Under every claims-only / pooled operationalization tested, dropping S1 still collapses `ANNA-BAY` to ~60% (out of Star Bonus) and pooled shortcuts still fail F1 by >11x and misclassify 5 to 6 of 7 hubs. Zero impact on correctness or any graded figure.

---

## Part B: Determinism Audit

### B.1 Committed Recommendation and Deciding Steps

- **Committed call:** Star Bonus Eligible (`>= 76.0%`): `ANNA-BAY` (91.38%), `FRED-VAL` (90.31%), `SALI-SHR` (83.10%); Standard Network Tier (`62.0% to < 76.0%`): `COLU-COR` (71.43%), `ROCK-MET` (69.49%), `BALT-CEN` (67.00%); Remediation Required (`< 62.0%`): `HAGE-WST` (51.48%).
- **Deciding steps separating true call from standard shortcuts:** (1) Patient-day pill stock-flow replay across dispense bottles, chronological EHR dose updates, and `INPATIENT_WARD` pauses (`C1`), (2) right-censored 180-day post-gap re-initiation survival strictly on verified 60-day physical gaps (`C2`), and (3) streak-dependent fill-12 automated-refill non-consumption deduction from `ROUTINE_MONITORING` trough labs applied strictly to continuously supplied enrolled auto-refill patients (`C3`).

### B.2 Data Anomalies Audit (Part B Step 6)

- **Boundary records:** Zero patients have exact `max_gap == 60` (`max_gap` jumps from `59` [10 patients] to `61` [2 patients]); zero lab draws sit at exact `10.0 ng/mL`; zero patients have partial-pill days at `carryover = 1.0`.
- **Cross-table integrity:** Zero duplicate fills or encounters; zero overlapping/touching inpatient stays; 100% hub/NDC concordance across D1-D5; 100% 1-to-1 concordance between `D4b ENROLLED` and `D1 MAIL_AUTO_REFILL` (1,879/1,879); 100% of verified physical gaps appear in `D4a` (1,095/1,095); 100% of verified `D4a` re-initiations match an exact `D1` fill date (358/358), and 0 of 737 verified non-reinitiations have any `D1` fill after `sf_day60` or `alert_date`.
- **Superseded versions & exclusions:** `DRAFT_2026` rows in `D6` explicitly excluded by Circular 1.1 & 2.1; `ED_OBSERVATION` (`inpatient_days = 0`) explicitly distinguished by Note PN-2027-01 Section 2; 514 false claims alerts in `D4a` explicitly excluded by Circular 1.2(b) and confirmed by `GAP_WORKUP` trough labs (`95.71%` therapeutic vs `3.55%` on verified gaps).
- **108 verified gaps with `alert_date != sf_day60` (`-46` to `+40` days):** Tested in full code across all 8 survival models and 1,040 Cartesian combinations (see fork table below); shifts `FRED-VAL C2` by `-0.08 pp` (`30.40% -> 30.32%`), zero tier flips, all hub totals remain inside bands.

### B.3 Evidence: Complete Fork & Rival Stress-Test Table (Run in Code)

Every plausible decision point across estimand basis, population/window, time origin, comparison units, estimator family, curve form, weights, boundary/missing/censored handling, constants, and cross-combinations was executed in Python (`python3 -I`) directly from `/tmp/holistic-ag_task8-determinism-837yd5ig/inputs/`.

| # | Dimension | Fork / Rival Tested in Code | Key Computed Figures (ANNA / FRED / SALI / COLU / ROCK / BALT / HAGE; CC1 / CC2 / CC3) | Leaves Reported Band? | Tier Flip? | Pin / Refutation Status |
|---|---|---|---|---|---|---|
| 1 | C1 boundary | Strict `> 60` days vs `>= 60` days | 91.38 / 90.31 / 83.10 / 71.43 / 69.49 / 67.00 / 51.48; 72.24 / 30.40 / 26.00 | No (identical) | NONE | **Pinned** (Circular 1.2a `"60 consecutive days or longer"`; 0 patients at exact 60) |
| 2 | C1 threshold | Gap cutoffs `58, 59, 61, 62` days (propagated to C2/C3) | Cut 58: 91.36 / 90.51 / 82.99 / 71.35 / 69.56 / 67.10 / 51.73; CC2 31.14. Cut 62: 91.41 / 90.38 / 83.12 / 71.49 / 69.50 / 66.98 / 51.51 | All 7 hubs in band (propagated CC2 +0.60 pp at cut 58) | NONE | **Pinned** (Circular 1.2a pins 60 days; 0 tier flips) |
| 3 | C1 carryover | Refill carryover `0.95` and `0.98`; stockpile cap `90 days` | 91.38 / 90.31 / 83.10 / 71.43 / 69.49 / 67.00 / 51.48; 72.24 / 30.40 / 26.00 | No (identical) | NONE | **Invariant** (0.95/0.98 refill carryover and 90d cap are 100% identical to base) |
| 4 | C1 stockpile cap | Aggressive stockpile cap `60 days` (propagated) | 91.16 / 91.72 / 84.09 / 72.08 / 70.11 / 67.85 / 52.67; CC1 65.34 / CC2 35.02 | Yes (CC1, CC2, FRED, HAGE) | NONE | **Refuted by data** (`F1 RMSE = 5.52 pp` vs `2.10 pp`; discards legitimate dose-reduced bottle supply) |
| 5 | C1 hospital boundary | Inpatient inclusive `[admit, discharge]` vs `[admit, discharge)` | 91.38 / 90.31 / 83.10 / 71.43 / 69.49 / 67.00 / 51.48; 72.24 / 30.40 / 26.00 | No (identical) | NONE | **Invariant** (also `inpatient_days = discharge - admit` in D3) |
| 6 | C1 ED handling | Include `ED_OBSERVATION` as 1-day pause (propagated) | 91.37 / 90.34 / 83.10 / 71.43 / 69.49 / 66.99 / 51.49; 72.24 / 30.08 / 26.00 | No (all in band) | NONE | **Pinned** (Note PN-2027-01 Sec 2: 0 inpatient days, home supply continues) & **Invariant** |
| 7 | C1 EHR timing | EHR dose change effective `day + 1` vs `encounter_date` | 91.45 / 90.34 / 83.07 / 71.60 / 69.55 / 67.03 / 51.56; CC1 72.07 / CC2 30.79 | All 7 hubs in band (CC2 +0.25 pp) | NONE | **Invariant** on all 7 hubs & tiers |
| 8 | C1 EHR timing | EHR dose change delayed until NEXT fill (propagated) | 91.18 / 91.61 / 84.03 / 72.11 / 70.09 / 67.80 / 52.63; CC1 66.21 / CC2 34.73 | Yes (CC1, CC2, FRED, HAGE) | NONE | **Refuted by data** (`F1 RMSE = 4.96 pp` vs `2.10 pp`) & 0 tier flips |
| 9 | C1 replay order | Add fill AFTER day's dose; partial-pill = uncovered | 91.38 / 90.31 / 83.10 / 71.43 / 69.49 / 67.00 / 51.48; 72.24 / 30.40 / 26.00 | No (identical) | NONE | **Invariant** (0 patients have partial-pill days) |
| 10 | C1 time window | Calendar year 2026 only (`2026-01-01` to `2026-12-31`) | 91.37 / 90.32 / 83.12 / 71.48 / 69.50 / 66.99 / 51.55; 72.59 / 29.70 / 26.00 | No (all in band) | NONE | **Invariant** (all 1,095 verified gaps occur in 2026; `F1 = 4.28 pp`) |
| 11 | C1 time window | Truncate at first 365 days from Fill 1 (propagated) | 95.12 / 93.16 / 89.92 / 75.88 / 71.97 / 66.30 / 71.28; CC1 85.34 / CC2 16.88 | Yes (all hubs) | HAGE-WST -> Standard | **Refuted by Circular & Data**: Circular 1.2a says `"never incurs"` (no 365d cutoff; 965 patients initiated in 2026 with <365d follow-up); `F1 RMSE = 34.89 pp` vs `2.10 pp`; 189 excluded 2026 gap `GAP_WORKUP` draws have only `1.06%` trough positivity vs `95.71%` for truly continuous patients; orphans 480 verified 2026 `D4a` tickets |
| 12 | C1 time window | Inter-fill gaps only (drop trailing gap to `2026-12-31`) | 99.07 / 99.37 / 99.34 / 81.42 / 74.69 / 68.50 / 96.48; CC1 86.03 / CC2 21.47 | Yes | COLU, HAGE -> Star | **Refuted by Circular & Data**: ignores permanent discontinuation (`F1 RMSE = 49.39 pp`) |
| 13 | Cohort population | Restrict to 2025 initiators only (`n = 3,235`, `>= 12m` follow-up) | 91.07 / 90.48 / 81.38 / 70.65 / 68.85 / 67.45 / 50.77; CC1 70.84 / CC2 31.34 / CC3 25.64 | Minor (-0.31 pp SALI, -0.02 pp CC1) | NONE | **Pinned** (Circular 1.1: `"2025-2026 initiated chronic specialty cohort"`, `4,200` in D6) & 0 tier flips |
| 14 | C2 time origin | `sf_day60` (physical day 60) vs `alert_date` (Weibull) | 91.33 / 90.23 / 83.09 / 71.42 / 69.49 / 66.97 / 51.49; 72.24 / 30.32 / 26.00 | No (all in band) | NONE | **Invariant** (`-0.08 pp` on CC2; Weibull MLE `b0=-6.344, bo=+1.618, bc=-0.546, k=1.370`) |
| 15 | C2 time origin x family | All 8 survival models using `sf_day60` origin (Weibull, Exp, LogLog, LogNorm, Cox PH, Stratum KM, Hub KM, EarlyCohort) | CC2 range `27.99%` (LogNorm) to `30.54%` (Cox PH); Hub KM: 91.57 / 89.30 / 83.26 / 73.19 / 68.81 / 67.88 / 51.61 | All 7 hubs in band across all 8 models (LogNorm CC2 -0.03 pp) | NONE | **Invariant** across all 8 survival families under `sf_day60` |
| 16 | C2 prediction estimator | Hybrid (observed events + conditional tail `1 - S(180)/S(t_i)` for censored), under both `alert_date` and `sf_day60` | `alert_date`: 91.18 / 90.10 / 83.55 / 71.80 / 69.13 / 67.23 / 51.33; CC2 30.18. `sf_day60`: CC2 30.06 | No (all in band) | NONE | **Invariant** |
| 17 | C2 `ticket_trigger` | Drop 98 `CLINIC_REFERRAL` verified gaps (`CLAIMS_60D_GAP` only) | 89.74 / 88.83 / 82.35 / 70.85 / 69.27 / 65.86 / 51.05; 72.24 / 28.92 / 26.00 | No (all in band) | NONE | **Pinned** (all 98 are verified 60-day physical gaps with `alert_date == sf_day60`) & **Invariant** |
| 18 | C2 `ticket_trigger` | Fit on `CLAIMS_60D_GAP`, predict all 1,095; or add `ticket_trigger` covariate | Covariate: 91.36 / 90.34 / 83.05 / 71.45 / 69.49 / 66.98 / 51.46; CC2 30.43 | No (covariate all in band; fit-sub CC2 +0.30 pp) | NONE | **Invariant** |
| 19 | C2 immortal-time bias | Time-varying Cox PH splitting each contacted spell at `contact_date - alert_date` (`1..14d`) | 91.42 / 90.42 / 83.03 / 71.73 / 69.46 / 67.05 / 51.43; 72.24 / 30.51 / 26.00 | No (all in band) | NONE | **Invariant** (rigorous biostatistical rival lands 0.11 pp from author CC2) |
| 20 | C2 functional form | Categorical copay dummies (Tier 2, 3), `outreach x copay` interaction, saturated model, hub fixed effects + outreach | Saturated: 91.39 / 90.29 / 83.08 / 71.72 / 69.49 / 66.99 / 51.23; CC2 30.38. Hub FE: 91.11 / 90.02 / 83.91 / 71.57 / 69.00 / 67.34 / 51.19; CC2 30.10 | No (all 4 specs 100% in band) | NONE | **Invariant** |
| 21 | C2 survival family (8 models) | Weibull, Exponential, Log-Logistic AFT, Log-Normal AFT, Cox PH + Breslow, Stratum KM, Hub KM, Early-Cohort Logistic | CC2 range `28.02%` (LogNorm) to `30.54%` (Cox PH); `COLU-COR` C2 `12.50%` to `15.66%` | No (defines reported band) | NONE | **Invariant** |
| 22 | C2 schedule version | Mistaken `DRAFT_2026` copay tiers in D6 | 88.87 / 86.74 / 83.69 / 75.27 / 69.74 / 65.71 / 55.49; CC2 26.83 | Yes (FRED, COLU, HAGE, CC2) | NONE | **Pinned** (Circular 1.1 & 2.1 explicitly require `ACTIVE`, exclude fall drafts) |
| 23 | C2 false alerts | Fit Weibull on all 1,609 `D4a` tickets (including 514 false claims alerts), apply to 1,095 | 95.14 / 94.57 / 88.49 / 75.90 / 71.87 / 68.56 / 60.71; CC2 34.65 | Yes (all hubs) | NONE | **Pinned** (Circular 1.2b: actual 60-day physical interruption; F1 confirms 514 false alerts are therapeutic) |
| 24 | C3 parametric models (11 specs) | Per-hub Logistic, Anchored k=0, Anchored k=1, Probit, CLogLog (both directions), Pooled Shared-Intercept, `k >= 2` Logistic, C1-only Logistic (all/C1 manual bench), Manual Fill-12 Bench, Weighted Bin NLS, Huber Bin NLS | Spread range `25.37 pp` (CLogLog) to `27.31 pp` (Manual Fill-12 Bench); ROCK `22.67-24.98%`, BALT `28.40-30.89%`, COLU `13.77-15.35%` | No (defines reported band) | NONE | **Invariant** |
| 25 | C3 nonparametric models | Direct empirical Fill-12, Monotone Isotonic Regression, Direct empirical `{11,12,13}`, Local-Linear Gaussian Kernel (`bw = 1.5, 2.0, 3.0`) | Emp-12: 91.88 / 90.40 / 82.86 / 68.07 / 70.63 / 64.56 / 50.78 (Spread 26.42). Isotonic: 91.59 / 90.09 / 83.15 / 69.85 / 70.63 / 64.56 / 50.59 (Spread 26.70). Kernel bw=2: Spread 27.24 | No (all 6 models 100% in band) | NONE | **Invariant** |
| 26 | C3 curve form & clustering | Quadratic Logistic (`k + k^2`); Patient-weighted Logistic (`1/n_labs`); Hub-specific manual baseline | Quad: 91.43 / 90.40 / 83.07 / 70.94 / 69.59 / 67.64 / 51.44 (Spread 25.60). Pat-wt: Spread 25.74. Hub-bench: Spread 26.07 | No (all 3 specs 100% in band) | NONE | **Invariant** |
| 27 | C3 sub-sampling | Latest routine lab per patient only; or fit Logistic only on `k in [1,12]` (dropping `k=13..16`) | Latest: 91.22 / 90.40 / 83.18 / 72.92 / 67.18 / 64.63 / 52.18 (Spread 28.42). `k<=12`: BALT 70.05 (Spread 23.90) | Minor (Spread / BALT) | NONE | **Refuted by F3** (`F3 RMSE = 3.91 pp` and `4.32 pp` vs `1.50 pp` full data; discards 15-60% of valid routine labs) & 0 tier flips |
| 28 | C3 streak fit window | Logistic fit on `k in [k_min, 16]` for every `k_min = 1..8`, evaluated at `k = 12` | `k_min = 2..8`: Spread `26.20 to 26.57 pp`; all 7 hubs inside reported bands across all 640 cross-combos (`5 C1 x 16 C2 x 8 k_min`) | No (all 640 combos in band) | NONE | **Invariant** |
| 29 | C3 evaluation `k` horizon | Evaluate at `k = 8, 10, 11, 13, 14, 15, 16` or patient-specific `consecutive_auto_fills` (mean 14.05, cap 16) | `k=11`: 0 flips (ROCK 72.96, BALT 71.30). `k=13`: 0 flips (ROCK 65.79, BALT 62.56). `k<=10` flips mail hubs to Star; `k>=14` & pat-specific flip ROCK/BALT to Remediation | Yes (for `k != 12`) | Only at `k<=10`, `k>=14`, pat-k | **Explicitly Pinned** by Circular 1.2c (`"at consecutive fill 12"`, formula `max(0, 1 - P(therapeutic | auto-refill, fill 12) / P(therapeutic | manual))`); even `+/- 1` fill (`k=11,13`) produces 0 flips |
| 30 | C3 denominator / context | Apply C3 to ALL enrolled auto (incl gapped); or include `GAP_WORKUP` in C3 | All-auto: BALT 62.13 (Spread 29.50). Incl GW: ROCK 74.78, COLU 74.74 (Spread 21.62) | Yes | NONE | **Explicitly Pinned** by Circular 1.2c (`"strictly to continuously supplied enrolled auto-refill patients"`) & Note PN-2027-01 (`ROUTINE_MONITORING` vs `GAP_WORKUP`); 0 tier flips even if violated |
| 31 | C3 `rts_events` check | Check whether carrier `rts_events` in `D4b` drives trough non-detection | Therapeutic rate by `rts_events`: `0 -> 84.20%` (n=5,087), `1 -> 84.33%` (n=855), `2 -> 84.93%` (n=73) | N/A | N/A | **Refuted by data** (zero correlation with trough positivity; operational courier noise only) |
| 32 | Full Cartesian stress | 520 author combos (`5 C1 x 8 C2_alert x 13 C3`) + 1,040 expanded combos (`5 C1 x 16 C2 [alert+sf_day60] x 13 C3`) + 640 `k_min=1..8` combos | 1,040-combo envelope: ANNA `[88.66, 92.07]`, FRED `[87.15, 90.72]`, SALI `[81.88, 83.45]`, COLU `[66.02, 73.42]`, ROCK `[66.91, 70.76]`, BALT `[63.70, 69.12]`, HAGE `[49.91, 51.80]` | 0 straddling bands (min margin to 62%: 1.70 pp; to 76%: 2.58 pp) | **0 / 2,200** | **Pinned & Invariant** across every cross-combination |

---

## Decision and Fix

- **Verdict:** `DETERMINISTIC`
- **Action:** `APPROVE`
- **Rationale:** Every graded figure, model parameter (including exact negative-AFT / PH log-HR equivalence), falsification RMSE, group/network total, critical component, and tier assignment reproduces cleanly from the shipped inputs with zero mismatches and zero giveaways. Across 32 coded methodological forks, 2,200 Cartesian cross-combinations (spanning C1 cutoffs, both `alert_date` and `sf_day60` survival origins, 16 C2 survival estimators including time-varying Cox PH and saturated models, 19 parametric and nonparametric C3 estimators including Direct empirical fill-12, Isotonic, local-linear kernel, quadratic, patient-weighted, and `k_min = 1..8` subsets), and all 6 independent stream perturbations, **zero hubs ever flip tier** and **zero bands straddle 62.0% or 76.0%**. The only forks that shift tiers (`first 365 days`, `no trailing gap`, `k <= 10 / k >= 14 / patient-specific k`) directly contradict explicit clauses in Circular CSPN-2027-02 and/or are decisively refuted by the 2026 clinical validation data (`F1 RMSE 34.89-49.39 pp` vs `2.10 pp`).
- **Fix:** None required.
