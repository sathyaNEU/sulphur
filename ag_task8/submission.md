# ag_task8: Chesapeake Specialty Pharmacy Network 2027 Persistence Audit

## Final Recommendation

Under the 2027 Chesapeake Specialty Pharmacy Network Star-Rating audit (Circular CSPN-2027-02, thresholds 62.0% and 76.0% across 4,200 initiated chronic specialty patients, 520 to 720 patients per hub), assign **three hubs to Star Bonus Eligible (>= 76.0%)**, **three hubs to the Standard Network Tier (62.0% to < 76.0%)**, and **one hub to Remediation Required (< 62.0%)**:

- **Star Bonus Eligible (>= 76.0%):** `ANNA-BAY` (91.38%, band 88.18% to 93.19%), `FRED-VAL` (90.31%, band 87.18% to 90.90%), and `SALI-SHR` (83.10%, band 81.69% to 84.15%). Star Bonus unweighted group mean: **88.26%** (band 85.72% to 89.19%).
- **Standard Network Tier (62.0% to < 76.0%):** `COLU-COR` (71.43%, band 65.69% to 74.05%), `ROCK-MET` (69.49%, band 66.95% to 70.75%), and `BALT-CEN` (67.00%, band 63.71% to 69.09%). Standard unweighted group mean: **69.31%** (band 66.58% to 70.55%).
- **Remediation Required (< 62.0%):** `HAGE-WST` (51.48%, band 49.72% to 51.98%).
- **Full-Network Totals (Patient-Weighted):** Biologically confirmed twelve-month persistence of **74.63%** (band 72.25% to 75.41%), representing **3,134** persistent patients of 4,200 (band 3,035 to 3,167).

This call explicitly rejects both the raw claims face-value route (raw 60-day claims PDC, zero post-gap recovery, and zero auto-refill non-consumption deduction, which falsely awards Star Bonus to mail-order `ROCK-MET` at 89.44% and `BALT-CEN` at 80.44% while dropping `ANNA-BAY` to 40.52%, `FRED-VAL` to 45.54%, `SALI-SHR` to 72.69%, and `COLU-COR` to 53.71%) and the standard pooled-analytics route (fill-overlap date shifting, pooled network return rate, and flat system lab non-detection deduction, which misclassifies 6 of 7 hubs: `ROCK-MET` at 83.95%, `BALT-CEN` at 76.98%, `ANNA-BAY` at 42.66%, `FRED-VAL` at 54.00%, `SALI-SHR` at 72.39%, and `COLU-COR` at 58.08%; composite falsification error 9.72 times vs 1.00 times). All 31 specification variants (520 Cartesian combinations including Cox PH + Breslow, empirical fill-12 rates, and Isotonic Regression) and all 6 independent stream perturbations preserve the exact 7-hub classification with zero straddling bands (minimum threshold margin 4.57 pp on `COLU-COR`).

Deliverables produced: `chesapeake_persistence_funnel_2027.csv`, `chesapeake_adherence_briefing_2027.pptx`, and `chesapeake_adherence_reconciliation_2027.xlsx`.

## Supplementary Questions

### 1. Seven-Hub Twelve-Month Biologically Confirmed Persistence Funnel, Uncertainty Ranges, and Tier Assignments

| Hub ID | Hub Name | Patients | Raw Claims PDC (%) | C1 Stock-Flow (%) | C2 Post-Gap Recovery (%) | C3 Auto-Refill Deduct (%) | True 12-Mo Persist (%) | Uncertainty Range (%) | 2027 Star-Rating Tier |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| ANNA-BAY | Annapolis Bay Specialty | 580 | 40.52% | 72.24% | +19.64% | -0.50% | **91.38%** | 88.18% to 93.19% | Star Bonus Eligible |
| FRED-VAL | Frederick Valley Specialty | 560 | 45.54% | 60.00% | +30.40% | -0.09% | **90.31%** | 87.18% to 90.90% | Star Bonus Eligible |
| SALI-SHR | Salisbury Shore Specialty | 520 | 72.69% | 79.42% | +4.03% | -0.36% | **83.10%** | 81.69% to 84.15% | Star Bonus Eligible |
| COLU-COR | Columbia Corridor Specialty | 620 | 53.71% | 71.77% | +13.91% | -14.25% | **71.43%** | 65.69% to 74.05% | Standard Network Tier |
| ROCK-MET | Rockville Metro Specialty | 720 | 89.44% | 90.97% | +1.74% | -23.22% | **69.49%** | 66.95% to 70.75% | Standard Network Tier |
| BALT-CEN | Baltimore Central Specialty | 680 | 80.44% | 85.59% | +10.91% | -29.50% | **67.00%** | 63.71% to 69.09% | Standard Network Tier |
| HAGE-WST | Hagerstown West Specialty | 520 | 41.73% | 49.04% | +3.85% | -1.41% | **51.48%** | 49.72% to 51.98% | Remediation Required |

### 2. Star Bonus, Standard Network, and Full-Network Persistence Totals

- **Star Bonus Group (`ANNA-BAY`, `FRED-VAL`, `SALI-SHR`):** Unweighted mean twelve-month persistence of **88.26%** (band 85.72% to 89.19%).
- **Standard Network Group (`COLU-COR`, `ROCK-MET`, `BALT-CEN`):** Unweighted mean twelve-month persistence of **69.31%** (band 66.58% to 70.55%).
- **Full-Network Twelve-Month Persistence (4,200 patients, patient-weighted):** **74.63%** (band 72.25% to 75.41%), totaling **3,134** biologically persistent patients (band 3,035 to 3,167).

### 3. Three Decisive Clinical Breakouts and Native-Unit 2026 Validation

- **Annapolis Bay (`ANNA-BAY`) Continuous Stock-Flow Supply Rate (`C1`):** **72.24%** (band 70.86% to 73.45%), lifting continuous supply from 40.52% on raw 60-day claims by replaying daily pill carryovers across chronological EHR dose updates and inpatient ward supply pauses (F1 retail nominal-gap workup trough positivity RMSE 2.10 pp vs 24.85 pp fill-overlap shift and 27.98 pp raw claims).
- **Frederick Valley (`FRED-VAL`) 180-Day Post-Gap Recovery Rate (`C2`):** **30.40%** (band 28.02% to 30.54%), modeled via right-censored Weibull survival (`S(t) = exp(-(exp(b0 + b_out*outreach + b_cop*(copay_tier - 1)) * t)^k)`, shape `k = 1.371`, log-rate outreach `beta = +1.615` / PH log-HR `+2.213`, log-rate copay `beta = -0.550` / PH log-HR `-0.754`) strictly on verified 60-day physical supply interruptions (F2 uncensored 180-day follow-up spell recovery RMSE 4.70 pp vs 31.67 pp pooled return and 54.24 pp permanent-stop).
- **Mail-Order (`ROCK-MET`/`BALT-CEN` Mean) Minus Salisbury Shore (`SALI-SHR`) Non-Consumption Spread (`C3`):** **26.00 pp** (band 25.37 to 27.31 pp), contrasting mean mail-order Fill-12 excess non-consumption of 26.36% (`BALT-CEN` 29.50%, `ROCK-MET` 23.22%) against community-pickup `SALI-SHR` at 0.36% relative to network manual trough baseline 95.63% (F3 late-streak `k >= 8` trough RMSE 1.50 pp vs 15.90 pp flat lab deduction).

## Critical Components

1. **Annapolis Bay (`ANNA-BAY`) Continuous Stock-Flow Supply Rate (`C1`):** **72.24%** (band 70.86% to 73.45%, reported across `chesapeake_persistence_funnel_2027.csv`, `chesapeake_adherence_briefing_2027.pptx`, and `chesapeake_adherence_reconciliation_2027.xlsx`). Dropping S1 alone lowers `ANNA-BAY` to 60.87% (falsely dropping it out of Star Bonus).
2. **Frederick Valley (`FRED-VAL`) 180-Day Post-Gap Recovery Rate (`C2`):** **30.40%** (band 28.02% to 30.54%, reported across all three deliverables). Dropping S2 alone lowers `FRED-VAL` to 72.99% (falsely dropping it out of Star Bonus).
3. **Mail-Order Minus Salisbury Shore Fill-12 Non-Consumption Spread (`C3 Spread`):** **26.00 pp** (band 25.37 to 27.31 pp, reported across all three deliverables). Dropping S3 alone drops `SALI-SHR` to 74.51% (out of Star Bonus) while pushing `ROCK-MET` to 82.47% and `BALT-CEN` to 86.85%.

## Step-by-Step Solution

### Step 1: Six-Table Conformance and Layer 1 Harmonization

Load and harmonize all six specialty pharmacy datasets using `hub_code_crosswalk.csv`, excluding the three unrelated ancillary files (`otc_front_store_sales_2026.csv`, `delivery_courier_mileage_2026.xlsx`, `clinic_waiting_room_survey_2026.pdf`):
- `pharmacy_dispense_claims_2025_2026.csv` (`D1`): 62,094 dispense claims across all 4,200 initiated patients (33,453 pre-April legacy `MD-` branch codes resolved; mixed `MM/DD/YYYY` and `YYYY-MM-DD` dates normalized across 60-unit and 120-unit bottles).
- `ehr_prescribing_titrations_2026.csv` (`D2`): 26,483 chronologically consistent clinical encounters tracking initiation, `DOSE_DECREASE`, `DOSE_INCREASE`, and `MAINTAIN` daily unit schedules.
- `inpatient_ed_admissions_2026.csv` (`D3`): 1,017 `INPATIENT_WARD` stays pausing home pill consumption while hospital pharmacy supplies doses, distinct from 364 same-day `ED_OBSERVATION` visits (`inpatient_days = 0`, no home-supply pause).
- `post_gap_outreach_register_2026.csv` (`D4a`) & `autorefill_rts_log_2026.json` (`D4b`): 1,609 CareNav outreach tickets through `2026-12-31` (comprising 1,095 verified 60-day physical supply gaps and 514 false claims alerts excluded after stock-flow replay) plus 4,200 patient auto-refill enrollment records.
- `drug_trough_lab_panels_2026.tsv` (`D5`): 10,574 clinical trough lab draws (9,941 `ROUTINE_MONITORING` across all 4,200 patients + 633 `GAP_WORKUP`, therapeutic threshold `>= 10.0 ng/mL`).
- `ndc_dosing_payer_schedule.xlsx` (`D6`): retain strictly the 7 `ACTIVE` hub schedules (excluding 4 superseded `DRAFT_2026` rows) and the 4 active specialty NDC pack/dosing specifications (`60` units at `2.0` units/day and `120` units at `4.0` units/day).

### Step 2: Patient-Day Pill Stock-Flow Balance Replay (S1 / C1)

Replay each patient's exact daily pill balance from Fill 1 through `2026-12-31` across `D1` dispense fills, `D2` chronological EHR daily-dose records, `D3` `INPATIENT_WARD` stay dates (ignoring `ED_OBSERVATION`), and `D6` NDC pack dosing (`60` units at `2.0` units/day or `120` units at `4.0` units/day = `30` nominal days). Counting initiated patients whose physical zero-pill gap stays under 60 consecutive days lifts `ANNA-BAY` from 40.52% on raw claims to **`C1` = 72.24%** (band 70.86% to 73.45%). On F1 (`GAP_WORKUP` non-auto-ship trough draws on nominal claims-gap patients), exact stock-flow replay achieves RMSE **2.10 pp** vs 24.85 pp (fill-overlap date shifting), 21.15 pp (hospital pauses only without EHR titrations, leaving `ANNA-BAY` at 66.56%), and 27.98 pp (raw claims).

### Step 3: Right-Censored 180-Day Post-Gap Re-Initiation Survival Model (S2 / C2)

Filter `D4a` strictly to the 1,095 verified physical 60-day supply gaps from Step 2 (excluding the 514 false claims alerts where stock-flow remained continuous), derive each spell's available follow-up `min(180, (2026-12-31 - alert_date))` and observed duration directly from `alert_date` and `reinitiation_date`, and fit a right-censored Weibull survival model `S(t) = exp(-(exp(b0 + b_out*outreach + b_cop*(copay_tier - 1)) * t)^k)` across `D6` hub copay tiers (`Tier 1..3`) and nurse-navigator outreach (`YES`/`NO`), recovering log-rate / negative-AFT parameters baseline `-6.336`, outreach lift `+1.615`, copay penalty `-0.550`, and shape `k = 1.371` (equivalent PH log-hazard parameters `k * beta`: baseline `-8.687`, outreach `+2.213`, copay `-0.754`). Evaluating full 180-day recovery yields `FRED-VAL` **`C2` = 30.40%** (band 28.02% to 30.54%). On F2 (uncensored spells with full 180-day follow-up), right-censored survival achieves RMSE **4.70 pp** vs 31.67 pp (pooled network return), 15.42 pp (uncensored hub return ignoring late-year right-censoring, leaving `FRED-VAL` at 81.88%), and 54.24 pp (permanent-stop).

### Step 4: State-Dependent Fill-12 Automated-Refill Non-Consumption (S3 / C3)

From `ROUTINE_MONITORING` trough labs in `D5` joined to `D4b` auto-refill enrollment, network-wide manual-refill therapeutic trough confirmation holds steady at **95.63%** across fill streaks, whereas automated mail-order streaks decay sharply with consecutive fill number `k`. Fitting a per-hub Logistic GLM `logit(P(therapeutic | auto, k)) = b0_h + b1_h * k` and evaluating excess non-consumption at consecutive fill `12` (`max(0, 1 - P(therapeutic | auto, 12) / P(therapeutic | manual))`) applied strictly to continuously supplied enrolled auto-refill patients yields deductions of **29.50%** (`BALT-CEN`, slope `-0.2366`) and **23.22%** (`ROCK-MET`, slope `-0.2011`) versus **0.36%** (`SALI-SHR`), for a mail-order minus Salisbury Shore spread of **`C3 Spread` = 26.00 pp** (band 25.37 to 27.31 pp). On F3 (late-streak `k >= 8` auto-ship trough labs), Logistic GLM streak-decay achieves RMSE **1.50 pp** vs 15.90 pp (flat lab deduction), 12.53 pp (raw early-fill hub lab means ignoring Fill-12 support, leaving `ROCK-MET` at 83.22%), and 20.66 pp (zero deduction).

### Step 5: Persistence Funnel Assembly, 31-Variant Uncertainty Battery, and Stress Testing

Combining `TruePersist_h = C1_h + C2_h - C3_h` across all seven hubs achieves composite 2026 clinical falsification index **1.00 times** (vs 9.72 times standard pooled shortcuts, 12.88 times raw claims, and 24.23 times uniform over-correction). Across all 31 specification variants and all 520 Cartesian combinations (58-62d cutoffs, 0.95-1.00 carryover, 8 survival models including Weibull, Exponential, Log-Logistic AFT, Log-Normal AFT, Cox PH + Breslow, stratum Kaplan-Meier, hub Kaplan-Meier, and early-cohort logistic, plus 13 parametric and nonparametric binary models including per-hub Logistic, Anchored Logistic at k=0 and k=1, Probit, Complementary Log-Log, Pooled Logistic, `k >= 2` Logistic, C1-only Logistic, Manual Fill-12 Benchmark Logistic, Weighted Bin NLS, Huber Bin NLS, Direct Empirical Fill-12, and Monotone Isotonic Regression) and all 6 independent stream perturbations (`C1 +/-5%`, `C2 +/-10%`, `C3 +/-10%`), **zero hubs flip tiers** and **zero honest bands straddle 62.0% or 76.0%** (minimum threshold margin 4.57 pp on `COLU-COR`), confirming that no other Star-Rating classification survives the six-table clinical evidence.
